"""构造和执行百炼 CLI（BL）命令，解析登录状态与脱敏错误。"""

import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal, NotRequired, TypedDict, cast

from .. import BAILIAN_VERSION
from ..models import ErrorReport, JobConfig
from .auth import bailian_environment
from .environment import Runtime, SetupError, check_login_execution_context, find_node, run_process

BEIJING_BASE_URL = "https://dashscope.aliyuncs.com"
WAIT_SECONDS = 3600
# 上传和识别轮询各使用一个等待预算，另留提交及结果下载余量。
PROCESS_SECONDS = WAIT_SECONDS * 2 + 300


class _CodeExplanation(TypedDict):
    """描述已核对官方来源的错误含义。"""

    meaning: str
    source_url: NotRequired[str]


class _ErrorCatalog(TypedDict):
    """描述随Skill发布的错误说明字典。"""

    cli_exit_codes: dict[str, _CodeExplanation]
    api_codes: dict[str, _CodeExplanation]
    cli_source: str
    api_source: str


def installed_bl_version(runtime: Runtime) -> str | None:
    """读取工作区BL包的版本；未安装时返回None。"""
    path = runtime.path(".tools/bailian/node_modules/bailian-cli/package.json")
    if not path.is_file():
        return None
    try:
        version = json.loads(path.read_text(encoding="utf-8"))["version"]
        if not isinstance(version, str) or not version:
            raise ValueError("invalid version")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise SetupError("工作区BL包信息损坏，请检查安装目录。") from exc
    return version


def _node_command(runtime: Runtime, arguments: list[str], *, entry: Path | None = None) -> list[str]:
    """组合私有Node、官方BL入口与固定输出选项。"""
    return [str(runtime.node_entry), str(entry or runtime.bl_entry), *arguments, "--quiet"]


def bl_command(runtime: Runtime, arguments: list[str]) -> list[str]:
    """核对工作区BL版本并构造Node启动参数。"""
    if installed_bl_version(runtime) != BAILIAN_VERSION or not runtime.bl_entry.is_file():
        raise SetupError(f"需要工作区BL {BAILIAN_VERSION}，请按当前Skill准备工作目录依赖。")
    find_node(runtime)
    return _node_command(runtime, arguments)


def check_recognition_command(runtime: Runtime, arguments: list[str]) -> None:
    """按实际 Node 入口检查待交接转写命令的 Windows 长度。"""
    check_command_length(_node_command(runtime, arguments))


def verify_bl_installation(runtime: Runtime, *, version: str = BAILIAN_VERSION, entry: Path | None = None) -> None:
    """启动已安装或暂存的BL入口，确认运行版本与预期一致。"""
    # 包信息可能先于依赖写入；真正启动入口才能发现中断安装留下的缺依赖。
    result = run_process(runtime, _node_command(runtime, ["--version"], entry=entry), isolated_config=True)
    if result.returncode or result.stdout.strip() != f"bl {version}":
        raise SetupError("BL入口无法按锁定版本启动，安装可能不完整；未自动重装。")


def recognition_arguments(config: JobConfig, audio_path: Path, json_path: Path) -> list[str]:
    """将已确认的转写选项映射为 BL 命令参数。"""
    arguments = [
        "speech", "recognize", "--config", "default", "--model", config["model"], "--url", str(audio_path),
        "--out", str(json_path),
        "--timeout", str(WAIT_SECONDS), "--poll-interval", "5", "--output", "json",
    ]
    # 账号模式从工作区 Profile 取北京地址。显式覆盖地址会使 BL 跳过首次建 Key。
    if config["auth_mode"] == "api_key":
        arguments.extend(["--base-url", BEIJING_BASE_URL])
    if config["diarization_enabled"]:
        arguments.append("--diarization")
    options = config["recognition_options"]
    if options["language_hints"]:
        arguments.extend(["--language", options["language_hints"][0]])
    if options["speaker_count"] is not None:
        arguments.extend(["--speaker-count", str(options["speaker_count"])])
    enhancement = config["enhancement"]
    if enhancement["hotwords"] is not None:
        arguments.extend([
            "--vocabulary", json.dumps(enhancement["hotwords"]["vocabulary"],
                                       ensure_ascii=False, separators=(",", ":")),
        ])
    if enhancement["context"] is not None:
        # 绑定选项和值，使以--开头的原文也按上下文解析。
        arguments.append("--context=" + enhancement["context"])
    return arguments


@dataclass(frozen=True)
class PreparedCommand:
    """保存准备好的BL命令参数与子进程环境。"""

    argv: tuple[str, ...] = field(repr=False)
    env: dict[str, str] = field(repr=False)


def prepare_command(runtime: Runtime, arguments: list[str], auth_mode: str) -> PreparedCommand:
    """准备BL参数和凭据环境，并检查Windows命令长度。"""
    argv = bl_command(runtime, arguments)
    check_command_length(argv)
    return PreparedCommand(tuple(argv), bailian_environment(runtime, auth_mode))


class BailianFailure(Exception):
    def __init__(self, report: ErrorReport, *, started: bool) -> None:
        """保存脱敏错误报告与BL进程启动状态。"""
        super().__init__(report["explanation"])
        self.report = report
        self.started = started


def check_command_length(argv: list[str]) -> None:
    """检查完整命令的Windows长度是否在系统上限内。"""
    # CreateProcessW的32767限制包含终止NUL；按Python实际Windows引号规则计算。
    length = len(subprocess.list2cmdline(argv).encode("utf-16-le")) // 2 + 1
    if length > 32767:
        raise SetupError(
            "转写命令共{length}个UTF-16单元，超过Windows的32767上限。"
            "请减少热词或缩短路径后重新配置；未截断热词、未启动BL。", length=length,
        )


def _redact(value: str, private_values: list[str]) -> str:
    """屏蔽私有参数、URL 和凭据，保留协议字段的原始空白。"""
    for private in sorted(set(private_values), key=len, reverse=True):
        if private:
            value = value.replace(private, "[已隐藏]")
    value = re.sub(r"(?:https?|oss)://[^\s\"<>]+", "[URL已隐藏]", value)
    value = re.sub(r"\b(?:sk-[A-Za-z0-9._-]+|LTAI[A-Za-z0-9]+)\b", "[凭据已隐藏]", value)
    value = re.sub(r"(?i)\bBearer\s+\S+", "Bearer [已隐藏]", value)
    return value


def redact_message(value: str, private_values: list[str]) -> str:
    """将脱敏后的错误说明压缩为单行，限制显示长度。"""
    return " ".join(_redact(value, private_values).split())[:800]


def explain_cli_error(returncode: int, stderr: str, private_values: list[str]) -> ErrorReport:
    """解析BL结构化错误，并附上脱敏信息与官方错误说明。"""
    catalog = cast(_ErrorCatalog, json.loads((Path(__file__).parent.parent / "error_catalog.json").read_text(encoding="utf-8")))
    try:
        # JSON模式的诊断逐行输出，末尾根对象是本次命令的终结错误。
        error = json.loads(stderr[stderr.rfind("\n{") + 1:])["error"]
        if not isinstance(error, dict):
            error = {}
    except (ValueError, KeyError, TypeError):
        error = {}
    api_code = error.get("api_code")
    if not isinstance(api_code, str):
        api_code = None
    request_id = error.get("request_id")
    if not isinstance(request_id, str):
        request_id = None
    http_status = error.get("http_status")
    if type(http_status) is not int:
        http_status = None
    cli = catalog["cli_exit_codes"].get(str(returncode))
    api = catalog["api_codes"].get(api_code or "")
    explanation = cli["meaning"] if cli else "BL返回未收录的进程退出码。"
    source = catalog["cli_source"] if cli else None
    if api:
        explanation = api["meaning"]
        source = api.get("source_url", catalog["api_source"])
    elif api_code:
        explanation += " 当前官方字典未收录此API错误码，不能据此推断具体原因。"
    # 只保留精确命中的公开错误码。私有文本可能与 InvalidApiKey 等协议标识重合。
    if api_code and not api:
        api_code = _redact(api_code, private_values)[:800]
    message = error.get("message")
    return {
        "source": "cli", "cli_exit_code": returncode, "http_status": http_status,
        "code": api_code or None,
        "request_id": redact_message(request_id, private_values) if request_id else None,
        "message": redact_message(message, private_values) if isinstance(message, str) else explanation,
        "explanation": explanation, "source_url": source,
    }


def _run_bl(runtime: Runtime, command: PreparedCommand,
            private_values: list[str], *, timeout: float | None, capture_stdout: bool = False) -> str:
    """执行BL命令并管理进程回收与错误报告。"""
    private_values = [*private_values, command.env.get("DASHSCOPE_API_KEY", "")]
    try:
        process = subprocess.Popen(
            command.argv, cwd=runtime.workspace, env=command.env, stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE if capture_stdout else subprocess.DEVNULL, stderr=subprocess.PIPE,
            text=True, encoding="utf-8", errors="replace", shell=False,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
        )
    except OSError as exc:
        raise BailianFailure({"source": "local", "code": "LOCAL_PROCESS_START_FAILED",
                              "explanation": "无法启动BL进程，尚未执行云端操作。"}, started=False) from exc
    stdout: str | None
    stderr: str
    try:
        stdout, stderr = process.communicate(timeout=timeout)
    except (subprocess.TimeoutExpired, KeyboardInterrupt, OSError) as exc:
        process.kill()
        process.communicate()
        # 这里只说明进程中断；是否已提交转写，由调用用例解释。
        raise BailianFailure({"source": "local", "code": "LOCAL_WAIT_INTERRUPTED",
                              "explanation": "BL进程等待已中断。"},
                             started=True) from exc
    if process.returncode:
        raise BailianFailure(explain_cli_error(process.returncode, stderr, private_values), started=True)
    return stdout or ""


def run_recognition(runtime: Runtime, command: PreparedCommand,
                    private_values: list[str]) -> None:
    """调用 BL 完成转写流程及 JSON 保存。"""
    _run_bl(runtime, command, private_values, timeout=PROCESS_SECONDS)


def _read_console_profile(runtime: Runtime) -> dict[str, object] | None:
    """在 BL 写入工作区默认配置前检查原文件，避免损坏的配置被当作空文件覆盖。"""
    profile = runtime.path(".state/bailian/config.json")
    try:
        saved = json.loads(profile.read_text(encoding="utf-8"))
        if not isinstance(saved, dict):
            raise ValueError
        return saved
    except FileNotFoundError:
        return None
    except ValueError as exc:
        raise SetupError("百炼工作区配置损坏，已保留原文件。请检查 .state/bailian/config.json。") from exc


def ensure_console_endpoint(runtime: Runtime) -> None:
    """复用已固定的北京端点，旧配置或登录回调指定其他地址时由 BL 更新。"""
    saved = _read_console_profile(runtime)
    if saved is None or saved.get("base_url") == BEIJING_BASE_URL:
        return
    command = prepare_command(runtime, [
        "config", "set", "--config", "default", "--key", "base_url",
        "--value", BEIJING_BASE_URL, "--output", "json",
    ], "console")
    _run_bl(runtime, command, [], timeout=60)


def console_status(runtime: Runtime) -> dict[str, str | bool]:
    """查询并解释BL本地模型与控制台凭据状态。"""
    command = prepare_command(runtime, ["auth", "status", "--config", "default", "--output", "json"], "console")
    output = _run_bl(runtime, command, [], timeout=60, capture_stdout=True)
    try:
        status = json.loads(output)
        if not isinstance(status, dict):
            raise ValueError("invalid status")
    except ValueError as exc:
        raise SetupError("BL未返回可解析的本地登录状态。") from exc
    # BL 可在首次识别时凭北京控制台会话创建 Key。仅有 OpenAPI 凭据不走本流程。
    has_key = isinstance(status.get("api_key"), dict)
    console = status.get("console")
    beijing_session = (isinstance(console, dict) and console.get("site") == "domestic"
                       and console.get("region") == "cn-beijing")
    if has_key:
        message = "已配置当前工作区的模型凭据。"
    elif beijing_session:
        message = "已登录百炼控制台，首次转写时由百炼 CLI 创建并保存模型 API Key。"
    elif isinstance(console, dict):
        message = "当前控制台会话未配置为北京地域，请重新登录中国站。"
    else:
        message = "请先登录百炼控制台。"
    return {"mode": "console", "configured": has_key or beijing_session, "console_configured": isinstance(console, dict),
            "verified_online": False, "message": message}


def login_console(runtime: Runtime, *, mode: Literal["login", "reset", "resume"] = "login") -> dict[str, str | bool]:
    """按需清除失效模型 Key，发起官方登录并确认北京转写配置。"""
    check_login_execution_context()
    _read_console_profile(runtime)
    if mode in ("reset", "resume"):
        reset = prepare_command(runtime, ["config", "set", "--config", "default", "--key", "api_key",
                                          "--value=", "--output", "json"], "console")
        _run_bl(runtime, reset, [], timeout=60)
    command = prepare_command(runtime, ["auth", "login", "--console", "--console-site", "domestic",
                                        "--config", "default", "--output", "text"], "console")
    message = ("账号模式的模型凭据被百炼拒绝，请在系统默认浏览器完成授权；授权成功后将自动继续本次转写一次。"
               if mode == "resume" else "请在系统默认浏览器完成百炼授权，授权后将自动检查登录结果。")
    print(json.dumps({"status": "WAITING_FOR_LOGIN", "message": message}, ensure_ascii=True),
          file=sys.stderr, flush=True)
    _run_bl(runtime, command, [], timeout=None)
    # 登录回调可以更新 base_url，完成授权后再固定工作区端点。
    ensure_console_endpoint(runtime)
    return console_status(runtime)
