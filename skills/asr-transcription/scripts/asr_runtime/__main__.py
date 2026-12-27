"""提供本机配置、已授权转写和本机执行记录查询的命令入口。"""

import argparse
import json
import sys
from collections.abc import Callable, Mapping
from contextlib import nullcontext
from pathlib import Path

from .application.bootstrap import bootstrap
from .application.diagnostics import doctor
from .utils.auth import api_key_status
from .utils.environment import Runtime, SetupError, python_temporary_directory
from .utils.bailian import BailianFailure, console_status, login_console


def main(argv: list[str] | None = None) -> int:
    """在指定工作区分派Skill命令，输出JSON回执与进程退出码。"""
    # 标准流保持UTF-8；公共JSON使用ASCII转义，避免外层按Windows代码页解码时损坏中文。
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="asr-transcription 录音转写工具；转写须明确授权上传。")
    parser.add_argument("--workspace", type=Path, required=True, help="保存运行环境与结果的现有工作文件夹")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("doctor", help="检查工作目录的私有运行环境")
    commands.add_parser("api-key-status", help="查看指定 API Key 是否已配置")
    commands.add_parser("console-status", help="查询百炼控制台及模型凭据的本机配置")
    login_parser = commands.add_parser("login", help="登录百炼控制台")
    login_parser.add_argument("--reset-model-key", action="store_true", help="清空当前工作目录已失效的账号模型 Key 后重新登录")
    jobs_parser = commands.add_parser("jobs", help="查询当前工作区的已确认转写任务")
    jobs_parser.add_argument("--query", default="", help="完整任务编号优先直达，其他查询按录音名或编号包含匹配")
    bootstrap_parser = commands.add_parser("bootstrap", help="准备或升级当前工作目录的运行环境")
    bootstrap_parser.add_argument("--cleanup-old-cache", action="store_true", help="环境准备成功后清理旧版依赖下载缓存")
    serve_parser = commands.add_parser("serve", help="打开本机配置网页")
    serve_parser.add_argument("--port", type=int, default=0, help="本机网页端口，默认自动选择")
    serve_parser.add_argument("--no-browser", action="store_true", help="不自动打开系统浏览器")
    serve_parser.add_argument("--audio", type=Path, help="带入网页的录音绝对路径，可在页面更换")
    serve_parser.add_argument("--review", dest="review_enabled", action="store_true", help="默认勾选转写后回听校对，可在页面关闭")
    review_parser = commands.add_parser("review", help="打开已完成任务的人工回听校验页面")
    review_parser.add_argument("--job", required=True, help="已有转写任务编号")
    review_parser.add_argument("--port", type=int, default=0)
    review_parser.add_argument("--no-browser", action="store_true")
    commands.add_parser("confirm", help="交接用户确认的这版预览").add_argument(
        "--code", required=True, dest="identifier", help="用户从预览页复制的完整确认码")
    commands.add_parser("cancel", help="取消编辑会话").add_argument(
        "--session", required=True, dest="identifier", help="开页回执中的编辑会话编号")
    for name, help_text in (("transcribe", "执行已确认的转写"), ("export", "从原始 JSON 导出未校对的原稿"),
                            ("job-status", "查询本机任务状态"), ("review-close", "关闭回听页并保留校对稿")):
        command = commands.add_parser(name, help=help_text)
        command.add_argument("--job", required=True, help="编辑会话交接回执中的转写任务编号（job_id）")
    args = parser.parse_args(argv)
    report: Mapping[str, object]
    try:
        runtime = Runtime(args.workspace, Path(__file__).resolve().parents[2])
        with python_temporary_directory(runtime) if args.command in ("serve", "review", "transcribe", "export") else nullcontext():
            if args.command == "serve":
                from .web import serve
                serve(runtime, port=args.port, open_browser=not args.no_browser, audio=args.audio,
                      review_enabled=args.review_enabled)
                return 0
            if args.command == "review":
                from .review_web import serve_review
                serve_review(runtime, args.job, port=args.port, open_browser=not args.no_browser)
                return 0
            if args.command in ("confirm", "cancel"):
                from .web import control_session
                report = control_session(runtime, args.identifier, args.command)
            elif args.command == "transcribe":
                from .application.transcription import transcribe
                report = transcribe(runtime, args.job)
            elif args.command == "export":
                from .application.transcription import export_job
                report = export_job(runtime, args.job)
            elif args.command == "job-status":
                from .application.transcription import job_status
                report = job_status(runtime, args.job)
            elif args.command == "jobs":
                from .application.transcription import list_jobs
                report = list_jobs(runtime, args.query)
            elif args.command == "review-close":
                from .review_web import control_review
                report = control_review(runtime, args.job)
            elif args.command == "bootstrap":
                report = bootstrap(runtime, cleanup_old_cache=args.cleanup_old_cache)
            elif args.command == "login":
                report = login_console(runtime, mode="reset" if args.reset_model_key else "login")
            else:
                actions: dict[str, Callable[[Runtime], Mapping[str, object]]] = {
                    "doctor": doctor, "api-key-status": api_key_status,
                    "console-status": console_status,
                }
                report = actions[args.command](runtime)
    except BailianFailure as exc:
        print(json.dumps({"status": "STOPPED", "error": exc.report}, ensure_ascii=True))
        return 1
    except (SetupError, OSError, ValueError, KeyError) as exc:
        print(json.dumps({"status": "failed", "message": str(exc)}, ensure_ascii=True))
        return 1
    print(json.dumps(report, ensure_ascii=True, indent=2))
    return 1 if (report.get("issues") or report.get("record_error") or report.get("configured") is False
                 or report.get("status") in ("STOPPED", "OUTCOME_UNKNOWN")
                 or ("delivery" in report and report.get("documents_ready") is False)) else 0


if __name__ == "__main__":
    raise SystemExit(main())
