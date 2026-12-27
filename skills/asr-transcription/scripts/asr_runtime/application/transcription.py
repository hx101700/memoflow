"""编排已确认转写任务的 BL 调用和本机校对稿导出。"""

import os
import re
from datetime import datetime, timezone
from pathlib import Path

from .. import MODEL
from ..models import AudioInfo, AudioRecord, ExecutionReport, JobConfig, Transcript
from ..utils.bailian import (
    BailianFailure, PreparedCommand, ensure_console_endpoint, login_console, prepare_command,
    recognition_arguments, run_recognition,
)
from ..utils.environment import Runtime, SetupError
from ..utils.files import FileError, file_fingerprint
from ..utils.job_files import (
    job_directory, read_config, read_execution, reserve_execution,
    result_path, prepare_result, save_record,
)
from ..utils.results import load_transcript
from ..utils.media import MediaError, convert_to_mono
from .delivery import export_documents
from .rules import ValidationError, check_audio_limits


def _save_status(directory: Path, report: ExecutionReport) -> bool:
    """保存执行记录，返回写入结果并将失败原因附入回执。"""
    report["updated_at"] = datetime.now(timezone.utc).isoformat()
    try:
        save_record(directory, report)
    except (OSError, KeyboardInterrupt) as exc:
        report["record_error"] = {
            "source": "local", "code": "LOCAL_RECORD_SAVE_FAILED", "phase": "save_status",
            "attempted_status": report["status"], "error_type": type(exc).__name__,
            "explanation": "执行记录未保存，磁盘状态可能滞后；请保留本次回执，检查目录权限、空间或中断原因。",
        }
        return False
    return True


def job_status(runtime: Runtime, job_id: str) -> ExecutionReport:
    """查询任务的ASR执行状态和持久校对稿版本。"""
    root = job_directory(runtime, job_id)
    report = read_execution(root)
    if report is None:
        config = read_config(runtime, job_id)
        return {"job_id": job_id, "status": "CONFIGURED", "execution_authorized": True,
                "auth_mode": config["auth_mode"], "review_enabled": config.get("review_enabled", False),
                "message": "转写任务已确认，等待开始执行。"}
    if report["status"] == "OUTCOME_UNKNOWN":
        return report
    if report["status"] in ("PREPARING", "RUNNING"):
        report["message"] = "这是最近保存的执行状态，不代表进程仍存活。请检查原执行进程，勿重新提交。"
    elif report["status"] == "JSON_READY":
        report["message"] = "转写JSON已保存并通过结构检查。"
    report.pop("documents_ready", None)
    from .review import read_review_status
    review = read_review_status(runtime, job_id)
    if review is not None:
        report["review"] = review
    return report


def list_jobs(runtime: Runtime, query: str = "") -> dict[str, object]:
    """按录音名或编号查询本工作区已确认任务，只返回元信息并逐项报告损坏记录。"""
    jobs: list[dict[str, str]] = []
    issues: list[dict[str, str]] = []
    directory = runtime.path(".state/jobs")
    if directory != runtime.root / ".state/jobs":
        raise SetupError("任务目录不能重定向。")
    if not directory.exists():
        return {"jobs": jobs, "issues": issues}
    search = query.strip().casefold()
    exact = re.fullmatch(r"[0-9a-f]{32}", search) and (directory / search).is_dir()
    entries = [directory / search] if exact else sorted(directory.iterdir())
    for entry in entries:
        try:
            if not entry.is_dir():
                continue
            config = read_config(runtime, entry.name)
            audio_name = config["audio"]["name"]
            confirmed_at = config["confirmed_at"]
            if not isinstance(audio_name, str) or not audio_name or not isinstance(confirmed_at, str):
                raise SetupError("任务配置缺少有效的录音名或确认时间。")
            if search and search not in audio_name.casefold() and search not in entry.name:
                continue
            execution = read_execution(job_directory(runtime, entry.name))
            status = execution["status"] if execution is not None else "CONFIGURED"
            jobs.append({"job_id": entry.name, "audio_name": audio_name,
                         "confirmed_at": confirmed_at, "status": status})
            if execution is not None and status == "OUTCOME_UNKNOWN":
                issues.append({"job_id": entry.name, "message": execution["message"]})
        except SetupError as exc:
            issues.append({"job_id": entry.name, "message": str(exc)})
        except OSError as exc:
            issues.append({"job_id": entry.name, "message": f"读取任务记录失败（{type(exc).__name__}）。"})
        except (KeyError, TypeError):
            issues.append({"job_id": entry.name, "message": "任务配置缺少有效的录音名或确认时间。"})
    jobs.sort(key=lambda job: job["confirmed_at"], reverse=True)
    return {"jobs": jobs, "issues": issues}


def _deliver(runtime: Runtime, config: JobConfig, transcript: Transcript, report: ExecutionReport) -> ExecutionReport:
    """生成本次校对稿，将一次性导出结果附入回执而不改写执行记录。"""
    delivery = export_documents(runtime, config, transcript)
    report.update({"delivery": delivery, "documents_ready": delivery["status"] == "COMPLETE",
                   "message": delivery["message"]})
    return report


def export_job(runtime: Runtime, job_id: str) -> ExecutionReport:
    """核对原始转写JSON并导出三格式原稿。"""
    config = read_config(runtime, job_id)
    report = read_execution(job_directory(runtime, job_id))
    if report is None or report["status"] != "JSON_READY":
        raise SetupError("转写任务尚无通过检查的JSON，不能导出；不会自动重新转写。")
    try:
        expected = report["result"]["sha256"]
    except (KeyError, TypeError) as exc:
        raise SetupError("转写任务记录缺少结果JSON摘要，无法核对导出来源；未导出，也未重新转写。") from exc
    transcript = load_transcript(result_path(config))
    if transcript.sha256 != expected:
        raise SetupError("转写JSON在验收后发生变化，未导出；请先检查原结果。")
    return _deliver(runtime, config, transcript, report)


def _check_input(record: AudioRecord) -> Path:
    """核对录音原文件的路径、大小和内容摘要，返回读取路径。"""
    path = Path(record["path"])
    if not path.is_absolute() or path.resolve() != path:
        raise SetupError("已确认的录音位置发生变化，请重新选择并确认新转写任务。")
    current = file_fingerprint(path)
    expected = record["fingerprint"]
    if (current["size_bytes"], current["sha256"]) != (expected["size_bytes"], expected["sha256"]):
        raise SetupError("交接后的输入文件已改变，请重新配置并确认新任务；未上传。")
    return path


def prepare_input(runtime: Runtime, config: JobConfig, execution: Path) -> tuple[PreparedCommand, list[str], Path]:
    """核对录音、准备 BL 转写命令与结果目录，并按需转换声道。"""
    audio_record = config["audio"]
    source = _check_input(audio_record)
    prepared = execution / "mono.flac" if audio_record["requires_mono"] else source
    destination = result_path(config)
    arguments = recognition_arguments(config, prepared, destination)
    enhancement = config["enhancement"]
    private = [str(source), audio_record["name"]]
    hotwords = enhancement["hotwords"]
    if hotwords is not None:
        private.extend(hotwords["vocabulary"])
    context = enhancement["context"]
    if context is not None:
        private.append(context)
    command = prepare_command(runtime, arguments, config["auth_mode"])
    if config["auth_mode"] == "console":
        ensure_console_endpoint(runtime)
    # 先拒绝不可启动的参数；通过后才做可能耗时的本地声道合并。
    if audio_record["requires_mono"]:
        converted = convert_to_mono(source, prepared, AudioInfo(**audio_record["metadata"]))
        check_audio_limits(converted, True)
    prepare_result(runtime, destination)
    return command, private, destination


def transcribe(runtime: Runtime, job_id: str) -> ExecutionReport:
    """执行确认快照，仅对账号Key失效恢复一次授权后续转，并交付结果。"""
    config = read_config(runtime, job_id)
    if config["model"] != MODEL:
        raise SetupError(
            f"已确认任务的模型与当前固定模型{MODEL}不一致，请重新配置并确认新任务。"
            "未更改原配置、未占用执行，也未上传；已有结果仍可本地查看或重导。"
        )
    try:
        # 目录保留任务执行占用；凭据恢复只发生在本进程内，外部再次调用仍只查状态。
        execution = reserve_execution(runtime, job_id)
    except FileExistsError:
        return job_status(runtime, job_id)
    report: ExecutionReport = {"job_id": job_id, "status": "PREPARING", "execution_authorized": True,
              "auth_mode": config["auth_mode"], "review_enabled": config.get("review_enabled", False),
              "authorization_source": "session_handoff", "cloud_outcome": "not_started",
              "started_at": datetime.now(timezone.utc).isoformat(),
              "executor_pid": os.getpid()}
    if not _save_status(execution, report):
        report.update({"status": "STOPPED", "message": "执行记录未保存，BL尚未启动，录音未上传；未自动重试。"})
        return report
    phase = "prepare_input"
    try:
        command, private, destination = prepare_input(runtime, config, execution)
        report["json_path"] = str(destination)
        # 先记录保守的RUNNING，防止进程启动后崩溃却留下“尚未上传”的记录。
        report.update({"status": "RUNNING", "cloud_outcome": "unknown", "message": "BL正在执行录音上传、转写、等待及结果保存。"})
        if not _save_status(execution, report):
            report.update({"status": "STOPPED", "cloud_outcome": "not_started",
                           "message": "执行记录未保存，BL尚未启动，录音未上传；未自动重试。"})
            return report
        phase = "run_bl"
        try:
            run_recognition(runtime, command, private)
        except BailianFailure as exc:
            if (config["auth_mode"] != "console" or exc.report.get("http_status") != 401
                    or exc.report.get("code") != "InvalidApiKey"):
                raise
            report["auth_recovery_error"] = {**exc.report, "phase": phase}
            report["message"] = "账号模式的模型凭据被拒绝，正在恢复官方授权；成功后将自动继续本次转写一次。"
            if not _save_status(execution, report):
                report.update({"status": "STOPPED", "message": "首次鉴权错误未能保存，已停止；未清除凭据、未发起登录，也未再次转写。"})
                return report
            phase = "restore_console_auth"
            restored = login_console(runtime, mode="resume")
            if restored.get("configured") is not True:
                raise SetupError("授权后仍未取得可用于北京转写的凭据，已停止本次转写。")
            phase = "retry_input"
            if not config["audio"]["requires_mono"]:
                _check_input(config["audio"])
            # 复用已准备音频和结果目录；第二次调用不再进入上面的恢复分支。
            phase = "retry_bl"
            run_recognition(runtime, command, private)
        phase = "read_result"
        transcript = load_transcript(destination)
        result = transcript.summary()
        report.update({"status": "JSON_READY", "cloud_outcome": "result_received", "result": result,
                       "message": "BL已结束，转写JSON已保存并通过结构检查。"})
    except BailianFailure as exc:
        recovering = "auth_recovery_error" in report
        outcome = "unknown" if report["status"] == "RUNNING" and (exc.started or recovering) else "not_started"
        if recovering:
            message = "账号凭据恢复或再次转写已停止，首次鉴权错误已保留；未继续重试，也未取消云端任务。"
        elif outcome == "unknown":
            message = "BL执行已停止，云端结果未知；未自动重试，也未取消云端任务。"
        else:
            message = "BL转写尚未启动，录音未上传；未自动重试。"
        report.update({"status": "STOPPED", "cloud_outcome": outcome,
                       "error": {**exc.report, "phase": phase}, "message": message})
    except (Exception, KeyboardInterrupt) as exc:
        # 自有异常只含可公开说明；第三方或程序异常可能带正文，只报告类型和阶段。
        if isinstance(exc, (SetupError, ValidationError, MediaError, FileError)):
            message = str(exc)
        elif isinstance(exc, KeyboardInterrupt):
            message = "本机操作已中断；未继续重试。请依据cloud_outcome判断已知执行范围。"
        elif isinstance(exc, OSError):
            message = "本地文件操作失败，请检查文件是否存在、目录权限、磁盘空间及文件占用。"
        else:
            message = f"转写程序发生异常，类型：{type(exc).__name__}；未继续重试，请联系开发者检查。"
        if phase == "retry_input":
            message = "再次转写前检查失败：" + message
        report.update({"status": "STOPPED", "message": message,
                       "error": {"source": "local", "code": "LOCAL_EXECUTION_STOPPED", "phase": phase,
                                 "error_type": type(exc).__name__, "explanation": message}})
    if not _save_status(execution, report):
        if report["status"] == "JSON_READY":
            report["message"] = "转写JSON已保存并通过检查，但执行记录未保存；本次未生成校对稿，请保留本回执及JSON，勿重新转写。"
        else:
            report["message"] += " 执行记录也未保存，请保留本次回执。"
        return report
    if report["status"] == "JSON_READY" and not config.get("review_enabled", False):
        # 开启回听的任务直接使用已保存JSON，文档在用户校对后按需导出。
        return _deliver(runtime, config, transcript, report)
    return report
