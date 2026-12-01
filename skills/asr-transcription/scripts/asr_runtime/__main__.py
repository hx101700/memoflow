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
    for name in ("doctor", "api-key-status", "console-status", "login"):
        commands.add_parser(name)
    jobs_parser = commands.add_parser("jobs", help="查询当前工作区的已确认转写任务")
    jobs_parser.add_argument("--query", default="", help="按录音名或任务编号做不区分大小写的包含匹配；省略时列出全部任务")
    bootstrap_parser = commands.add_parser("bootstrap")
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
    for name in ("confirm", "cancel"):
        command = commands.add_parser(name)
        command.add_argument("--session", required=True, help="本次编辑会话编号（session_id）；交接使用用户从预览页复制的编号")
    for name in ("transcribe", "export", "job-status", "review-close"):
        command = commands.add_parser(name)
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
                report = control_session(runtime, args.session, args.command)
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
            else:
                actions: dict[str, Callable[[Runtime], Mapping[str, object]]] = {
                    "doctor": doctor, "api-key-status": api_key_status,
                    "console-status": console_status, "login": login_console,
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
