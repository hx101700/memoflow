"""验证配置确认、媒体准备、BL执行和三格式交付流程。"""

import hashlib
import io
import json
import os
import threading
import wave
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from openpyxl import Workbook

from asr_runtime import MODEL
from asr_runtime.__main__ import main
from asr_runtime.utils.auth import read_api_key
from asr_runtime.utils.bailian import BailianFailure, explain_cli_error
from asr_runtime.utils.environment import SetupError
from asr_runtime.utils.media import convert_to_mono, probe_audio
from asr_runtime.application.session import Session
from asr_runtime.application.recovery import finish_session
from asr_runtime.application.review import ReviewSession
from asr_runtime.application.transcription import export_job, job_status, transcribe
from asr_runtime.utils.job_files import prepare_result, save_record
from asr_runtime.utils.files import file_fingerprint
from tests.support import RuntimeTestCase


def transcript_result(*texts):
    """构造带音轨和时间戳的合成转写结果。"""
    return {"transcripts": [
        {"channel_id": channel, "text": text, "sentences": [
            {"text": text, "begin_time": 100, "end_time": 900, "speaker_id": 0}
        ]}
        for channel, text in enumerate(texts or ("合成测试转写。",))
    ]}


class TranscriptionTests(RuntimeTestCase):
    def setUp(self):
        """准备独立项目、合成Key和BL进程替身。"""
        super().setUp()
        self.secret = "asr-transcription-synthetic-transcription-key"
        self.runtime.path(".env").write_text(
            f"DASHSCOPE_API_KEY={self.secret}\n", encoding="utf-8"
        )
        # 用例测试不安装或运行另一个CLI；参数长度检查仍走生产实现。
        command = patch("asr_runtime.utils.bailian.bl_command", side_effect=lambda runtime, args: [
            "node", str(runtime.bl_entry), *args, "--quiet"
        ])
        command.start()
        self.addCleanup(command.stop)
        execution = patch("asr_runtime.application.transcription.run_recognition", side_effect=self.write_result)
        self.cli = execution.start()
        self.addCleanup(execution.stop)

    def make_job(self, *, channels=1, diarization=True, enhancement="none", **options):
        """选择合成音频原文件、确认任务并关闭网页会话。"""
        session = Session(self.runtime)
        audio_bytes = io.BytesIO()
        with wave.open(audio_bytes, "wb") as audio:
            audio.setnchannels(channels)
            audio.setsampwidth(2)
            audio.setframerate(16000)
            audio.writeframes(b"\0" * 32000 * channels)
        content = audio_bytes.getvalue()
        source = self.runtime.workspace / session.session_id / "合成录音.wav"
        source.parent.mkdir()
        source.write_bytes(content)
        with patch("asr_runtime.utils.path_picker.PathPicker.select", return_value=source):
            selection = session.select_audio("fixture-audio")
        payload = {
            "auth_mode": "api_key", "audio_id": selection["audio_id"],
            "diarization_enabled": diarization, "enhancement_mode": enhancement,
            "hotword_rows": [], "context": "",
            "json_directory": "default", "document_directory": "default",
            **options,
        }
        if enhancement in ("hotwords", "both"):
            workbook = Workbook()
            workbook.active.append(["text", "weight"])
            workbook.active.append(["合成术语", 5])
            workbook.active.append(["Qwen", 50])
            stream = io.BytesIO()
            workbook.save(stream)
            workbook.close()
            data = stream.getvalue()
            words = session.receive_hotwords("合成热词.xlsx", io.BytesIO(data), len(data))
            payload["hotword_rows"] = words["rows"]
        if enhancement in ("context", "both"):
            payload["context"] = "讨论合成术语与Qwen的识别效果。"
        try:
            preview = session.validate(payload)
            session.preview_ready(preview["validation_id"])
            receipt = session.confirm(preview["validation_id"])
            config = json.loads(Path(receipt["config_path"]).read_text(encoding="utf-8"))
            return receipt["job_id"], config
        finally:
            session.cleanup()
            finish_session(self.runtime, session.session_id)

    @staticmethod
    def output_path(arguments):
        """从BL参数取得原始JSON保存路径。"""
        return Path(arguments[arguments.index("--out") + 1])

    def write_result(self, runtime, command, private):
        """保存合成BL结果供解析和文档导出。"""
        self.output_path(command.argv).write_text(
            json.dumps(transcript_result(), ensure_ascii=False), encoding="utf-8"
        )

    @staticmethod
    def invalid_model_key(request_id="first-auth-failure"):
        """构造只含合成证据的账号模型Key拒绝结果。"""
        return BailianFailure({"source": "cli", "code": "InvalidApiKey", "http_status": 401,
                               "request_id": request_id, "explanation": "合成模型Key已失效"}, started=True)

    def test_console_auth_recovery_preserves_evidence_and_resumes_same_job(self):
        """验证先保存原错误再恢复登录，同任务续转一次且stdout只有最终JSON。"""
        job_id, config = self.make_job(auth_mode="console", review_enabled=True, enhancement="both")
        config_path = self.runtime.path(f".state/jobs/{job_id}/config.json")
        config_bytes = config_path.read_bytes()
        failure = json.dumps({"error": {"api_code": "InvalidApiKey", "http_status": 401, "message": "Key"}})
        first_error = BailianFailure(explain_cli_error(1, failure, ["Key"]), started=True)
        status_path = config_path.parent / "execution/status.json"
        stdout, stderr = io.StringIO(), io.StringIO()

        def recognize(runtime, command, private):
            """首次返回鉴权拒绝，后续保存合成成功JSON。"""
            if self.cli.call_count == 1:
                raise first_error
            self.write_result(runtime, command, private)

        def restore_step(runtime, command, private, **options):
            """在每个登录步骤核对首次错误已持久保存，并返回合成凭据状态。"""
            saved = json.loads(status_path.read_bytes())
            self.assertEqual(saved["status"], "RUNNING")
            self.assertEqual(saved["auth_recovery_error"], {**first_error.report, "phase": "run_bl"})
            return json.dumps({"console": {"region": "cn-beijing", "site": "domestic"}}) if "status" in command.argv else ""

        self.cli.side_effect = recognize
        with patch("asr_runtime.utils.bailian.check_login_execution_context") as permission, \
                patch("asr_runtime.utils.bailian._run_bl", side_effect=restore_step) as recovery, \
                redirect_stdout(stdout), redirect_stderr(stderr):
            result = main(["--workspace", str(self.runtime.workspace), "transcribe", "--job", job_id])
        report = json.loads(stdout.getvalue())
        self.assertEqual(result, 0)
        self.assertEqual(report["status"], "JSON_READY")
        self.assertEqual(report["auth_recovery_error"], {**first_error.report, "phase": "run_bl"})
        self.assertNotIn("error", report)
        self.assertEqual(self.cli.call_count, 2)
        self.assertEqual(self.cli.call_args_list[0], self.cli.call_args_list[1])
        self.assertEqual(recovery.call_count, 3)
        self.assertNotIn("--base-url", self.cli.call_args.args[1].argv)
        permission.assert_called_once()
        self.assertTrue(stderr.getvalue().isascii())
        progress = json.loads(stderr.getvalue())
        self.assertEqual(progress["status"], "WAITING_FOR_LOGIN")
        self.assertIn("自动继续", progress["message"])
        self.assertNotIn("回到Codex", progress["message"])
        self.assertEqual(config_path.read_bytes(), config_bytes)
        self.assertEqual(read_api_key(self.runtime), self.secret)
        self.assertEqual(job_status(self.runtime, job_id)["auth_recovery_error"], report["auth_recovery_error"])
        self.assertEqual(transcribe(self.runtime, job_id)["status"], "JSON_READY")
        self.assertEqual(self.cli.call_count, 2)

    def test_second_recognition_failure_stops_without_another_auth_recovery(self):
        """验证二次鉴权或进程启动失败不再恢复，并保留首次调用事实。"""
        failures = [self.invalid_model_key("second-auth-failure"), BailianFailure(
            {"source": "local", "code": "LOCAL_PROCESS_START_FAILED", "explanation": "合成启动失败"}, started=False)]
        for failure in failures:
            with self.subTest(code=failure.report["code"]):
                job_id, _ = self.make_job(auth_mode="console")
                self.cli.reset_mock(side_effect=True)
                self.cli.side_effect = [self.invalid_model_key(), failure]
                with patch("asr_runtime.application.transcription.login_console", return_value={"configured": True}) as login:
                    report = transcribe(self.runtime, job_id)
                self.assertEqual(report["status"], "STOPPED")
                self.assertEqual(report["cloud_outcome"], "unknown")
                self.assertEqual(report["error"], {**failure.report, "phase": "retry_bl"})
                self.assertEqual(report["auth_recovery_error"]["request_id"], "first-auth-failure")
                self.assertEqual(job_status(self.runtime, job_id)["auth_recovery_error"], report["auth_recovery_error"])
                login.assert_called_once_with(self.runtime, mode="resume")
                transcribe(self.runtime, job_id)
                self.assertEqual(self.cli.call_count, 2)

    def test_other_errors_and_api_key_mode_do_not_recover_or_resubmit(self):
        """验证指定Key、网络、额度及其他鉴权结果都保持一次识别边界。"""
        for mode, status, code in (("api_key", 401, "InvalidApiKey"), ("console", 401, "AccessDenied"),
                                   ("console", 403, "InvalidApiKey"), ("console", 429, "Throttling.AllocationQuota"),
                                   ("console", None, "LOCAL_WAIT_INTERRUPTED")):
            with self.subTest(mode=mode, status=status, code=code):
                job_id, _ = self.make_job(auth_mode=mode)
                self.cli.reset_mock(side_effect=True)
                self.cli.side_effect = BailianFailure({"source": "cli", "http_status": status,
                                                       "code": code, "explanation": "合成请求失败"}, started=True)
                with patch("asr_runtime.application.transcription.login_console") as login:
                    report = transcribe(self.runtime, job_id)
                self.assertEqual(report["status"], "STOPPED")
                self.assertEqual(report["error"]["phase"], "run_bl")
                self.assertNotIn("auth_recovery_error", report)
                self.cli.assert_called_once()
                login.assert_not_called()

    def test_auth_error_record_failure_stops_before_credentials_change(self):
        """验证首次鉴权错误无法落盘时停止，不清凭据或继续提交。"""
        job_id, _ = self.make_job(auth_mode="console")
        self.cli.side_effect = self.invalid_model_key()

        def reject_auth_record(directory, report):
            """保存先前状态，仅拒绝新增鉴权错误记录。"""
            if "auth_recovery_error" in report:
                raise OSError("synthetic record failure")
            save_record(directory, report)

        with patch("asr_runtime.application.transcription.save_record", side_effect=reject_auth_record), \
                patch("asr_runtime.application.transcription.login_console") as login:
            report = transcribe(self.runtime, job_id)
        self.assertEqual(report["status"], "STOPPED")
        self.assertEqual(report["cloud_outcome"], "unknown")
        self.assertEqual(report["auth_recovery_error"]["code"], "InvalidApiKey")
        self.assertEqual(report["record_error"]["attempted_status"], "RUNNING")
        login.assert_not_called()
        transcribe(self.runtime, job_id)
        self.cli.assert_called_once()

    def test_auth_recovery_failure_or_missing_credentials_stops_resubmission(self):
        """验证恢复异常及缺少可用凭据时停止，且不误报最初BL尚未启动。"""
        for failure in (None, SetupError("合成桌面权限不足"), BailianFailure(
                {"source": "local", "code": "LOCAL_PROCESS_START_FAILED", "explanation": "合成登录启动失败"}, started=False)):
            with self.subTest(failure=type(failure).__name__):
                job_id, _ = self.make_job(auth_mode="console")
                self.cli.reset_mock(side_effect=True)
                self.cli.side_effect = self.invalid_model_key()
                with patch("asr_runtime.application.transcription.login_console", side_effect=failure,
                           return_value={"configured": False}) as login:
                    report = transcribe(self.runtime, job_id)
                self.assertEqual(report["status"], "STOPPED")
                self.assertEqual(report["cloud_outcome"], "unknown")
                self.assertEqual(report["error"]["phase"], "restore_console_auth")
                self.assertEqual(report["auth_recovery_error"]["phase"], "run_bl")
                self.assertEqual(job_status(self.runtime, job_id)["auth_recovery_error"], report["auth_recovery_error"])
                login.assert_called_once()
                self.cli.assert_called_once()

    def test_original_audio_changed_during_login_is_not_resubmitted(self):
        """验证恢复期间同大小同时间的录音替换仍被摘要检查拒绝。"""
        job_id, config = self.make_job(auth_mode="console")
        source = Path(config["audio"]["path"])
        self.cli.side_effect = self.invalid_model_key()

        def restore_auth(*args, **kwargs):
            """模拟授权成功前原录音内容改变而文件属性保持。"""
            before = source.stat()
            source.write_bytes(source.read_bytes()[:-1] + b"x")
            os.utime(source, ns=(before.st_atime_ns, before.st_mtime_ns))
            return {"configured": True}

        with patch("asr_runtime.application.transcription.login_console", side_effect=restore_auth):
            report = transcribe(self.runtime, job_id)
        self.assertEqual(report["status"], "STOPPED")
        self.assertEqual(report["error"]["phase"], "retry_input")
        self.assertEqual(report["cloud_outcome"], "unknown")
        self.assertIn("再次转写前", report["message"])
        self.cli.assert_called_once()

    def test_auth_recovery_reuses_mono_without_conversion_or_result_directory_creation(self):
        """验证恢复后复用已生成单声道副本与结果目录，不依赖原录音仍在。"""
        job_id, config = self.make_job(auth_mode="console", channels=2, review_enabled=True)
        source = Path(config["audio"]["path"])

        def recognize(runtime, command, private):
            """首次模拟Key拒绝，第二次使用原命令写出结果。"""
            if self.cli.call_count == 1:
                raise self.invalid_model_key()
            self.write_result(runtime, command, private)

        def restore_auth(*args, **kwargs):
            """模拟授权时原录音移走，保留已准备好的副本。"""
            source.unlink()
            return {"configured": True}

        self.cli.side_effect = recognize
        with patch("asr_runtime.application.transcription.login_console", side_effect=restore_auth), \
                patch("asr_runtime.application.transcription.convert_to_mono", wraps=convert_to_mono) as convert, \
                patch("asr_runtime.application.transcription.prepare_result", wraps=prepare_result) as prepare:
            report = transcribe(self.runtime, job_id)
        self.assertEqual(report["status"], "JSON_READY")
        convert.assert_called_once()
        prepare.assert_called_once()
        self.assertEqual(self.cli.call_count, 2)
        self.assertEqual(self.cli.call_args_list[0], self.cli.call_args_list[1])
        self.assertTrue(self.runtime.path(f".state/jobs/{job_id}/execution/mono.flac").is_file())

    def test_confirmation_checksum_matches_the_saved_utf8_bytes(self):
        """验证确认摘要对应实际保存的UTF-8配置字节。"""
        job_id, _ = self.make_job(enhancement="both")
        path = self.runtime.path(f".state/jobs/{job_id}/config.json")
        checksum = path.with_suffix(".sha256").read_text(encoding="ascii").strip()
        self.assertEqual(checksum, hashlib.sha256(path.read_bytes()).hexdigest())

    def test_review_option_returns_verified_json_before_document_export(self):
        """验证开启回听先交付有效JSON，成功退出且只执行一次识别。"""
        job_id, config = self.make_job(review_enabled=True)
        output = io.StringIO()
        with patch("asr_runtime.application.transcription.export_documents", side_effect=AssertionError("回听前不应导出原稿")), \
                redirect_stdout(output):
            exit_code = main(["--workspace", str(self.runtime.workspace), "transcribe", "--job", job_id])
        report = json.loads(output.getvalue())
        self.assertEqual(exit_code, 0)
        self.assertEqual(report["status"], "JSON_READY")
        self.assertNotIn("documents_ready", report)
        self.assertNotIn("delivery", report)
        self.assertTrue(Path(report["json_path"]).is_file())
        self.assertFalse(Path(config["document_directory"]).exists())
        self.assertTrue(report["review_enabled"])
        self.assertTrue(job_status(self.runtime, job_id)["review_enabled"])
        review = ReviewSession(self.runtime, job_id)
        try:
            with patch.object(review._picker, "select", return_value=None) as picker:
                self.assertTrue(review.export({"revision": 0, "picker_id": "review-first-export"})["cancelled"])
            picker.assert_called_once_with(Path(config["document_directory"]).parent,
                                           "review-first-export", mode="directory")
        finally:
            review.close()
        self.assertEqual(transcribe(self.runtime, job_id)["status"], "JSON_READY")
        self.cli.assert_called_once()
        self.assertFalse(any("review" in argument for argument in self.cli.call_args.args[1].argv))

    def test_modified_snapshot_is_rejected_before_execution_is_claimed(self):
        """验证确认后配置变化时拒绝执行。"""
        for changed in ("context", "vocabulary", "audio_metadata", "recognition_options"):
            with self.subTest(changed=changed):
                job_id, config = self.make_job(enhancement="both")
                if changed == "context":
                    config["enhancement"]["context"] = "保存后修改的上下文。"
                elif changed == "vocabulary":
                    config["enhancement"]["hotwords"]["vocabulary"] = {"替换后的词": 5}
                elif changed == "audio_metadata":
                    config["audio"]["metadata"]["sample_rate"] = 8000
                else:
                    config["recognition_options"]["language_hints"] = ["en"]
                path = self.runtime.path(f".state/jobs/{job_id}/config.json")
                path.write_text(json.dumps(config, ensure_ascii=False), encoding="utf-8")
                with self.assertRaisesRegex(SetupError, "配置发生变化"):
                    transcribe(self.runtime, job_id)
                self.assertFalse(path.parent.joinpath("execution").exists())
                self.cli.assert_not_called()

    def test_configuration_without_checksum_is_not_automatically_accepted(self):
        """验证缺少配置摘要时返回确认来源错误。"""
        job_id, _ = self.make_job()
        path = self.runtime.path(f".state/jobs/{job_id}/config.sha256")
        path.unlink()
        with self.assertRaisesRegex(SetupError, "缺少确认摘要"):
            transcribe(self.runtime, job_id)
        self.assertFalse(path.exists())
        self.assertFalse(path.parent.joinpath("execution").exists())
        self.cli.assert_not_called()

    def test_success_delivers_documents_and_never_reexecutes_the_saved_job(self):
        """验证成功任务交付三格式并复用执行记录。"""
        job_id, config = self.make_job()
        self.assertEqual(config["model"], "qwen-audio-3.1-asr-flash-filetrans")
        self.assertTrue(job_status(self.runtime, job_id)["execution_authorized"])
        report = transcribe(self.runtime, job_id)
        self.assertEqual(report["status"], "JSON_READY")
        self.assertEqual(report["authorization_source"], "session_handoff")
        self.assertEqual(report["cloud_outcome"], "result_received")
        self.assertTrue(report["documents_ready"])
        self.assertTrue(Path(report["json_path"]).is_file())
        observed = job_status(self.runtime, job_id)
        self.assertEqual(observed["status"], "JSON_READY")
        self.assertNotIn("delivery", observed)
        self.assertNotIn("documents_ready", observed)
        self.assertEqual(transcribe(self.runtime, job_id), observed)
        self.cli.assert_called_once()
        config_text = self.runtime.path(f".state/jobs/{job_id}/config.json").read_text(encoding="utf-8")
        self.assertTrue(json.loads(config_text)["execution_authorized"])
        self.assertNotIn(self.secret, config_text + json.dumps(report))

    def test_different_confirmed_model_is_not_uploaded_or_changed(self):
        """验证模型更新后旧任务需重新配置，原任务及结果保持不变。"""
        job_id, config = self.make_job()
        config["model"] = "qwen-audio-3.0-asr-flash-filetrans"
        path = self.runtime.path(f".state/jobs/{job_id}/config.json")
        content = json.dumps(config, ensure_ascii=False).encode("utf-8")
        checksum = hashlib.sha256(content).hexdigest().encode("ascii")
        path.write_bytes(content)
        path.with_suffix(".sha256").write_bytes(checksum)
        with self.assertRaisesRegex(SetupError, "重新配置并确认新任务"):
            transcribe(self.runtime, job_id)
        self.assertFalse(path.parent.joinpath("execution").exists())
        self.assertEqual(path.read_bytes(), content)
        self.assertEqual(path.with_suffix(".sha256").read_bytes(), checksum)
        self.assertEqual(job_status(self.runtime, job_id)["status"], "CONFIGURED")
        self.cli.assert_not_called()

    def test_saved_configuration_requires_a_model_name(self):
        """验证本地任务配置仍要求非空字符串模型名称。"""
        for model in (None, "", " \t", []):
            with self.subTest(model=model):
                job_id, config = self.make_job()
                config["model"] = model
                path = self.runtime.path(f".state/jobs/{job_id}/config.json")
                content = json.dumps(config, ensure_ascii=False).encode("utf-8")
                path.write_bytes(content)
                path.with_suffix(".sha256").write_text(hashlib.sha256(content).hexdigest(), encoding="ascii")
                with self.assertRaises(SetupError):
                    job_status(self.runtime, job_id)
                self.assertFalse(path.parent.joinpath("execution").exists())
        self.cli.assert_not_called()

    def test_unchanged_snapshot_avoids_excel_parsing_and_original_audio_probe(self):
        """验证执行复用确认信息并完成一次音频摘要核对。"""
        for channels in (1, 2):
            with self.subTest(channels=channels):
                job_id, config = self.make_job(channels=channels, enhancement="both",
                                               language_hint="zh", speaker_count=3)
                source = Path(config["audio"]["path"])
                converted = self.runtime.path(f".state/jobs/{job_id}/execution/mono.flac")

                def only_probe_new_copy(path):
                    """核对媒体探测对象为本次生成的FLAC。"""
                    self.assertEqual(path, converted, "不能重复探测已确认的源文件")
                    return probe_audio(path)

                # 多声道仍实际解码/混音；只允许探测新FLAC，源内容摘要只在执行前核对一次。
                with patch("asr_runtime.application.inputs.probe_audio", side_effect=AssertionError("重复探测原音频")), \
                        patch("asr_runtime.utils.media.probe_audio", side_effect=only_probe_new_copy) as probe, \
                        patch("asr_runtime.utils.hotwords.load_workbook", side_effect=AssertionError("重复解析Excel")), \
                        patch("asr_runtime.application.transcription.file_fingerprint", wraps=file_fingerprint) as fingerprint:
                    report = transcribe(self.runtime, job_id)
                self.assertEqual(report["status"], "JSON_READY")
                self.assertEqual(probe.call_count, 1 if channels == 2 else 0)
                fingerprint.assert_called_once_with(source)
                self.assertTrue(source.is_file())
                arguments = self.cli.call_args.args[1].argv
                self.assertIn("--context=" + config["enhancement"]["context"], arguments)
                self.assertEqual(json.loads(arguments[arguments.index("--vocabulary") + 1]),
                                 config["enhancement"]["hotwords"]["vocabulary"])

    def test_api_key_is_read_once_for_the_prepared_command(self):
        """验证命令准备读取一次Key并隐藏对象表示中的凭据。"""
        job_id, _ = self.make_job()
        with patch("asr_runtime.utils.auth.read_api_key", wraps=read_api_key) as read_key:
            report = transcribe(self.runtime, job_id)
        self.assertEqual(report["status"], "JSON_READY")
        read_key.assert_called_once_with(self.runtime)
        command = self.cli.call_args.args[1]
        self.assertEqual(command.env["DASHSCOPE_API_KEY"], self.secret)
        self.assertNotIn(self.secret, repr(command))

    def test_console_execution_does_not_run_auth_status_or_read_dotenv(self):
        """验证控制台模式使用独立凭据环境执行识别。"""
        job_id, _ = self.make_job(auth_mode="console")
        with patch("asr_runtime.utils.bailian.console_status", side_effect=AssertionError("重复查询鉴权状态")), \
                patch("asr_runtime.utils.bailian._run_bl", side_effect=AssertionError("执行识别前启动了额外BL命令")), \
                patch("asr_runtime.utils.auth.read_api_key", side_effect=AssertionError("控制台模式读取了.env")):
            report = transcribe(self.runtime, job_id)
        self.assertEqual(report["status"], "JSON_READY")
        self.assertNotIn("DASHSCOPE_API_KEY", self.cli.call_args.args[1].env)
        self.cli.assert_called_once()

    def test_account_endpoint_is_updated_only_until_pinned(self):
        """验证旧账号配置在识别前固定北京，正常复用时省去额外命令。"""
        self.runtime.prepare()
        profile = self.runtime.path(".state/bailian/config.json")
        profile.write_text('{"base_url":"https://old.invalid"}', encoding="utf-8")
        with patch("asr_runtime.utils.bailian._run_bl", side_effect=[SetupError("合成写入失败"), ""]) as pin:
            job_id, _ = self.make_job(auth_mode="console")
            failed = transcribe(self.runtime, job_id)
            self.assertEqual(failed["cloud_outcome"], "not_started")
            self.cli.assert_not_called()
            for _ in range(2):
                job_id, _ = self.make_job(auth_mode="console")
                self.assertEqual(transcribe(self.runtime, job_id)["status"], "JSON_READY")
                profile.write_text('{"base_url":"https://dashscope.aliyuncs.com"}', encoding="utf-8")
        self.assertEqual(pin.call_count, 2)

    def test_corrupt_account_profile_is_preserved_and_does_not_block_specified_key(self):
        """验证账号配置损坏时保留原文件，指定 Key 仍走独立的北京地址。"""
        self.runtime.prepare()
        profile = self.runtime.path(".state/bailian/config.json")
        profile.write_bytes(b'{"api_key":')
        job_id, _ = self.make_job(auth_mode="console")
        self.assertIn("配置损坏", transcribe(self.runtime, job_id)["message"])
        self.cli.assert_not_called()
        job_id, _ = self.make_job(auth_mode="api_key")
        self.assertEqual(transcribe(self.runtime, job_id)["status"], "JSON_READY")
        command = self.cli.call_args.args[1]
        self.assertEqual(command.env["DASHSCOPE_API_KEY"], self.secret)
        self.assertEqual(command.argv[command.argv.index("--base-url") + 1], "https://dashscope.aliyuncs.com")
        self.assertEqual(profile.read_bytes(), b'{"api_key":')

    def test_concurrent_execution_enters_bl_only_once(self):
        """验证并发执行通过任务占用产生一次BL调用。"""
        job_id, _ = self.make_job()
        entered, release = threading.Event(), threading.Event()

        def block_cli(*args):
            """暂停BL替身以模拟同一任务的并发调用。"""
            entered.set()
            if not release.wait(5):
                raise AssertionError("测试未释放BL边界")
            self.write_result(*args)

        self.cli.side_effect = block_cli
        with ThreadPoolExecutor(max_workers=2) as pool:
            first = pool.submit(transcribe, self.runtime, job_id)
            try:
                self.assertTrue(entered.wait(5))
                second = pool.submit(transcribe, self.runtime, job_id)
                observed = second.result(timeout=5)
                self.assertEqual(observed["status"], "RUNNING")
                self.assertEqual(self.cli.call_count, 1)
            finally:
                release.set()
            self.assertEqual(first.result(timeout=5)["status"], "JSON_READY")

    def test_crashed_execution_marker_prevents_resubmission(self):
        """验证执行记录缺失时返回云端结果未知状态。"""
        job_id, _ = self.make_job()
        self.runtime.path(f".state/jobs/{job_id}/execution").mkdir()
        report = transcribe(self.runtime, job_id)
        self.assertEqual(report["status"], "OUTCOME_UNKNOWN")
        self.assertEqual(report["cloud_outcome"], "unknown")
        self.cli.assert_not_called()

    def test_changed_audio_bytes_are_rejected_even_with_same_size_and_mtime(self):
        """验证音频摘要识别同大小和修改时间下的内容变化。"""
        job_id, config = self.make_job()
        path = Path(config["audio"]["path"])
        before = path.stat()
        content = bytearray(path.read_bytes())
        content[-1] ^= 1
        path.write_bytes(content)
        os.utime(path, ns=(before.st_atime_ns, before.st_mtime_ns))
        report = transcribe(self.runtime, job_id)
        self.assertEqual(report["status"], "STOPPED")
        self.assertEqual(report["cloud_outcome"], "not_started")
        self.cli.assert_not_called()

    def test_mtime_change_alone_does_not_reject_identical_audio(self):
        """验证音频内容相同时修改时间变化仍可执行。"""
        job_id, config = self.make_job()
        path = Path(config["audio"]["path"])
        before = path.stat()
        os.utime(path, ns=(before.st_atime_ns, before.st_mtime_ns + 1_000_000_000))
        report = transcribe(self.runtime, job_id)
        self.assertEqual(report["status"], "JSON_READY")
        self.cli.assert_called_once()

    def test_missing_key_after_confirmation_stops_without_cloud_request(self):
        """验证运行Key缺失时返回准备阶段的停止状态。"""
        job_id, _ = self.make_job()
        self.runtime.path(".env").write_text("DASHSCOPE_API_KEY=\n", encoding="utf-8")
        report = transcribe(self.runtime, job_id)
        self.assertEqual(report["status"], "STOPPED")
        self.assertEqual(report["cloud_outcome"], "not_started")
        self.cli.assert_not_called()

    def test_stereo_is_converted_once_and_original_file_is_preserved(self):
        """验证多声道生成单声道FLAC并保留源内容和采样率。"""
        job_id, config = self.make_job(channels=2)
        original = Path(config["audio"]["path"])
        original_bytes = original.read_bytes()
        report = transcribe(self.runtime, job_id)
        self.assertEqual(report["status"], "JSON_READY")
        arguments = self.cli.call_args.args[1].argv
        uploaded = Path(arguments[arguments.index("--url") + 1])
        self.assertNotEqual(uploaded, original)
        self.assertEqual(uploaded.suffix, ".flac")
        metadata = probe_audio(uploaded)
        self.assertEqual(metadata.channels, 1)
        self.assertEqual(metadata.sample_rate, 16000)
        self.assertAlmostEqual(metadata.duration_seconds, 1.0)
        self.assertEqual(original.read_bytes(), original_bytes)
        self.assertEqual(probe_audio(original).channels, 2)

    def test_mono_or_disabled_diarization_uses_existing_audio(self):
        """验证单声道或关闭说话人区分时使用既有音频。"""
        for channels, diarization in ((1, True), (2, False)):
            with self.subTest(channels=channels, diarization=diarization):
                self.cli.reset_mock()
                job_id, config = self.make_job(channels=channels, diarization=diarization)
                report = transcribe(self.runtime, job_id)
                self.assertEqual(report["status"], "JSON_READY")
                arguments = self.cli.call_args.args[1].argv
                self.assertEqual(arguments[arguments.index("--url") + 1], config["audio"]["path"])
                self.assertEqual("--diarization" in arguments, diarization)
                self.assertNotIn("--speaker-count", arguments)
                self.assertFalse(self.runtime.path(f".state/jobs/{job_id}/execution/mono.flac").exists())

    def test_actual_upload_size_limit_applies_after_mono_conversion(self):
        """验证转换副本超出上传大小限制时停止准备。"""
        job_id, _ = self.make_job(channels=2)
        # 降低阈值以覆盖超限，不创建1GB测试文件；探测和FLAC转换仍真实执行。
        with patch("asr_runtime.application.rules.MAX_UPLOAD_BYTES", 1):
            report = transcribe(self.runtime, job_id)
        self.assertEqual(report["status"], "STOPPED")
        self.assertEqual(report["cloud_outcome"], "not_started")
        converted = self.runtime.path(f".state/jobs/{job_id}/execution/mono.flac")
        self.assertEqual(probe_audio(converted).channels, 1)
        self.cli.assert_not_called()

    def test_dual_enhancement_and_recognition_options_reach_the_same_request(self):
        """验证热词、上下文、语言和人数共同进入转写命令。"""
        job_id, config = self.make_job(enhancement="both", language_hint="zh", speaker_count=3)
        report = transcribe(self.runtime, job_id)
        self.assertEqual(report["status"], "JSON_READY")
        _, command, private = self.cli.call_args.args
        arguments = command.argv
        self.assertEqual(command.env["DASHSCOPE_API_KEY"], self.secret)
        # 取出指定CLI选项之后的参数值。
        values = lambda flag: arguments[arguments.index(flag) + 1]
        self.assertEqual(values("--model"), MODEL)
        self.assertEqual(values("--language"), "zh")
        self.assertEqual(values("--speaker-count"), "3")
        self.assertIn("--context=" + config["enhancement"]["context"], arguments)
        self.assertEqual(json.loads(values("--vocabulary")), {"合成术语": 5, "Qwen": 50})
        self.assertIn("合成术语", private)
        self.assertIn(config["enhancement"]["context"], private)
        self.assertNotIn(self.secret, json.dumps(arguments))

    def test_existing_json_is_preserved_without_starting_bl(self):
        """验证结果文件已存在时保留原内容并停止准备。"""
        job_id, config = self.make_job()
        destination = Path(config["json_directory"]) / "transcription.json"
        destination.parent.mkdir(parents=True)
        destination.write_text("previous result", encoding="utf-8")
        report = transcribe(self.runtime, job_id)
        self.assertEqual(report["status"], "STOPPED")
        self.assertEqual(report["cloud_outcome"], "not_started")
        self.assertEqual(destination.read_text(encoding="utf-8"), "previous result")
        self.cli.assert_not_called()

    def test_final_json_destination_in_skill_stops_before_bl(self):
        """验证最终JSON目录在Skill中时停止执行并保留资源。"""
        job_id, config = self.make_job()
        destination = self.runtime.skill_root / job_id / "json"
        config["json_directory"] = str(destination)
        path = self.runtime.path(f".state/jobs/{job_id}/config.json")
        content = json.dumps(config, ensure_ascii=False).encode("utf-8")
        path.write_bytes(content)
        path.with_suffix(".sha256").write_text(hashlib.sha256(content).hexdigest(), encoding="ascii")
        report = transcribe(self.runtime, job_id)
        self.assertEqual(report["status"], "STOPPED")
        self.assertEqual(report["cloud_outcome"], "not_started")
        self.assertIn("Skill安装目录", report["message"])
        self.assertFalse(destination.parent.exists())
        self.cli.assert_not_called()

    def test_exit_zero_requires_usable_json_and_keeps_unusable_files(self):
        """验证BL退出成功后检查JSON并保留异常结果文件。"""
        empty_sentences = {"transcripts": [{"sentences": []}]}
        cases = [None, "", "not json", "[]", json.dumps([transcript_result()]),
                 json.dumps({"transcripts": []}), json.dumps(empty_sentences),
                 json.dumps(transcript_result("   "))]
        for content in cases:
            with self.subTest(content=content):
                self.cli.reset_mock()
                job_id, config = self.make_job()

                def save_unusable(runtime, command, private):
                    """模拟BL返回缺失或异常JSON结果。"""
                    if content is not None:
                        self.output_path(command.argv).write_text(content, encoding="utf-8")

                self.cli.side_effect = save_unusable
                report = transcribe(self.runtime, job_id)
                self.assertEqual(report["status"], "STOPPED")
                self.assertEqual(report["cloud_outcome"], "unknown")
                self.assertNotIn("documents_ready", report)
                self.cli.assert_called_once()
                path = Path(config["json_directory"]) / "transcription.json"
                self.assertEqual(path.exists(), content is not None)
                if content is not None:
                    self.assertEqual(path.read_text(encoding="utf-8"), content)

    def test_invalid_sentence_timestamps_do_not_become_success(self):
        """验证异常句子时间戳返回停止状态并保留结果位置。"""
        for begin, end in ((True, 900), (100, 99), (-1, 900), (0, 1.5)):
            with self.subTest(begin=begin, end=end):
                job_id, _ = self.make_job()
                result = transcript_result()
                result["transcripts"][0]["sentences"][0].update(begin_time=begin, end_time=end)

                def write_invalid(runtime, command, private):
                    """保存当前场景的异常时间戳结果。"""
                    self.output_path(command.argv).write_text(json.dumps(result), encoding="utf-8")

                self.cli.side_effect = write_invalid
                report = transcribe(self.runtime, job_id)
                self.assertEqual(report["status"], "STOPPED")
                self.assertTrue(Path(report["json_path"]).is_file())

    def test_multiple_result_tracks_are_kept_without_normalization(self):
        """验证原JSON保留多音轨和上游扩展字段。"""
        job_id, _ = self.make_job()
        result = transcript_result("第一音轨。", "第二音轨。")
        result["provider_extension"] = {"preserve": True}
        text = json.dumps(result, ensure_ascii=False, indent=4) + "\n"

        def write_tracks(runtime, command, private):
            """按既定字节保存含多个音轨的BL结果。"""
            self.output_path(command.argv).write_text(text, encoding="utf-8")

        self.cli.side_effect = write_tracks
        report = transcribe(self.runtime, job_id)
        self.assertEqual(report["status"], "JSON_READY")
        self.assertEqual(report["result"]["audio_tracks"], 2)
        self.assertEqual(report["result"]["sentences"], 2)
        self.assertEqual(Path(report["json_path"]).read_text(encoding="utf-8"), text)

    def test_bl_start_failure_and_interrupted_wait_have_distinct_outcomes(self):
        """验证进程启动失败和等待中断返回对应云端结果。"""
        for started, code in ((False, "LOCAL_PROCESS_START_FAILED"), (True, "LOCAL_WAIT_INTERRUPTED")):
            with self.subTest(started=started):
                self.cli.reset_mock()
                job_id, _ = self.make_job()
                self.cli.side_effect = BailianFailure(
                    {"source": "local", "code": code, "explanation": "合成的BL边界故障"},
                    started=started,
                )
                report = transcribe(self.runtime, job_id)
                self.assertEqual(report["status"], "STOPPED")
                self.assertEqual(report["cloud_outcome"], "unknown" if started else "not_started")
                self.assertEqual(report["error"]["code"], code)
                self.assertEqual(transcribe(self.runtime, job_id), report)
                self.cli.assert_called_once()

    def test_verified_result_does_not_need_another_existence_probe(self):
        """验证结果解析完成后返回JSON成功回执。"""
        job_id, config = self.make_job()
        destination = Path(config["json_directory"]) / "transcription.json"
        original_is_file = Path.is_file

        def reject_result_probe(path):
            """模拟结果JSON探测错误并保留其他真实文件检查。"""
            if path == destination:
                raise PermissionError("private synthetic result path")
            return original_is_file(path)

        with patch.object(Path, "is_file", reject_result_probe):
            report = transcribe(self.runtime, job_id)
        self.assertEqual(report["status"], "JSON_READY")
        self.assertTrue(report["documents_ready"])
        self.assertEqual(report["json_path"], str(destination))
        self.cli.assert_called_once()

    def test_record_failure_before_bl_reports_not_started_without_retry(self):
        """验证准备记录保存失败时说明故障阶段和云端状态。"""
        for failed_status in ("PREPARING", "RUNNING"):
            with self.subTest(failed_status=failed_status):
                self.cli.reset_mock()
                job_id, _ = self.make_job()
                attempts = []

                def save_until_failure(directory, report):
                    """保存前序状态并在指定阶段注入文件错误。"""
                    attempts.append(report["status"])
                    if report["status"] == failed_status:
                        raise PermissionError("private synthetic path")
                    save_record(directory, report)

                with patch("asr_runtime.application.transcription.save_record", side_effect=save_until_failure):
                    report = transcribe(self.runtime, job_id)
                self.assertEqual(report["status"], "STOPPED")
                self.assertEqual(report["cloud_outcome"], "not_started")
                self.assertNotIn("documents_ready", report)
                self.assertEqual(report["record_error"]["phase"], "save_status")
                self.assertEqual(report["record_error"]["attempted_status"], failed_status)
                self.assertEqual(report["record_error"]["error_type"], "PermissionError")
                self.assertNotIn("private synthetic", json.dumps(report))
                self.assertEqual(attempts, ["PREPARING"] if failed_status == "PREPARING" else ["PREPARING", "RUNNING"])
                transcribe(self.runtime, job_id)
                self.cli.assert_not_called()

    def test_success_record_failure_preserves_json_and_does_not_restart(self):
        """验证成功记录保存失败时保留JSON和执行占用。"""
        job_id, _ = self.make_job()
        attempts = []

        def fail_success_record(directory, report):
            """保存准备和运行记录并模拟成功记录写入失败。"""
            attempts.append(report["status"])
            if report["status"] == "JSON_READY":
                raise OSError("private synthetic disk failure")
            save_record(directory, report)

        with patch("asr_runtime.application.transcription.save_record", side_effect=fail_success_record), \
             patch("asr_runtime.application.transcription.export_documents") as export:
            report = transcribe(self.runtime, job_id)
        self.assertEqual(report["status"], "JSON_READY")
        self.assertEqual(report["cloud_outcome"], "result_received")
        self.assertEqual(report["record_error"]["attempted_status"], "JSON_READY")
        self.assertEqual(report["record_error"]["error_type"], "OSError")
        self.assertNotIn("private synthetic", json.dumps(report))
        self.assertNotIn("documents_ready", report)
        content = Path(report["json_path"]).read_bytes()
        self.assertEqual(report["result"]["sha256"], hashlib.sha256(content).hexdigest())
        self.assertEqual(attempts, ["PREPARING", "RUNNING", "JSON_READY"])
        export.assert_not_called()
        self.assertEqual(job_status(self.runtime, job_id)["status"], "RUNNING")
        with self.assertRaisesRegex(SetupError, "尚无"):
            export_job(self.runtime, job_id)
        transcribe(self.runtime, job_id)
        self.cli.assert_called_once()

    def test_local_failure_explains_phase_and_type_without_private_text(self):
        """验证本地故障报告阶段、异常类型和脱敏说明。"""
        cases = (
            ("prepare_input", SetupError("已知的输入问题"), "已知的输入问题", "not_started"),
            ("prepare_input", OSError("private synthetic path"), "文件操作失败", "not_started"),
            ("prepare_input", RuntimeError("private synthetic content"), "程序发生异常", "not_started"),
            ("prepare_input", KeyboardInterrupt("private synthetic content"), "操作已中断", "not_started"),
            ("load_transcript", TypeError("private synthetic transcript"), "程序发生异常", "unknown"),
        )
        for function, error, message, outcome in cases:
            with self.subTest(function=function, error=type(error).__name__):
                self.cli.reset_mock()
                job_id, _ = self.make_job()
                with patch(f"asr_runtime.application.transcription.{function}", side_effect=error):
                    report = transcribe(self.runtime, job_id)
                self.assertEqual(report["status"], "STOPPED")
                self.assertEqual(report["cloud_outcome"], outcome)
                self.assertEqual(report["error"]["phase"], "read_result" if function == "load_transcript" else "prepare_input")
                self.assertEqual(report["error"]["error_type"], type(error).__name__)
                self.assertIn(message, report["message"])
                self.assertNotIn("private synthetic", json.dumps(report))
                self.assertEqual(self.cli.call_count, 1 if function == "load_transcript" else 0)

    def test_stopped_record_failure_keeps_original_error(self):
        """验证停止记录保存失败时保留最初故障原因。"""
        job_id, _ = self.make_job()

        def fail_stopped_record(directory, report):
            """保存准备记录并模拟停止记录写入失败。"""
            if report["status"] == "STOPPED":
                raise OSError("private synthetic disk failure")
            save_record(directory, report)

        with patch("asr_runtime.application.transcription.prepare_input", side_effect=SetupError("已知输入错误")), \
             patch("asr_runtime.application.transcription.save_record", side_effect=fail_stopped_record):
            report = transcribe(self.runtime, job_id)
        self.assertEqual(report["status"], "STOPPED")
        self.assertEqual(report["cloud_outcome"], "not_started")
        self.assertEqual(report["error"]["explanation"], "已知输入错误")
        self.assertEqual(report["record_error"]["attempted_status"], "STOPPED")
        self.assertNotIn("private synthetic", json.dumps(report))
        self.cli.assert_not_called()
