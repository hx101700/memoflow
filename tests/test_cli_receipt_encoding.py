"""验证公共CLI回执在Windows代码页管道中保留完整中文路径。"""

import json
import os
import subprocess
import sys
import threading
import unittest
import wave
from pathlib import Path

from asr_runtime.utils.environment import Runtime
from asr_runtime.utils.session_files import read_receipt
from asr_runtime.web import create_server
from tests.support import RuntimeTestCase, SKILL_ROOT


class CliReceiptEncodingTests(RuntimeTestCase):
    def setUp(self) -> None:
        """准备中文工作目录、合成录音和已展示预览的真实HTTP会话。"""
        super().setUp()
        # 中文结尾覆盖错误代码页解码后破坏路径反斜杠、使JSON转义失效的现场模式。
        workspace = self.temporary_root / "中文 工作区(合成)制造"
        workspace.mkdir()
        self.runtime = Runtime(workspace, self.runtime.skill_root)
        audio_path = workspace / "录音 样例(合成).wav"
        with wave.open(str(audio_path), "wb") as audio:
            audio.setnchannels(1)
            audio.setsampwidth(2)
            audio.setframerate(16000)
            audio.writeframes(b"\0" * 32000)
        self.server = create_server(self.runtime, audio=audio_path)
        self.session = self.server.session
        assert self.session.selected_audio is not None
        preview = self.session.validate({
            "auth_mode": "console", "audio_id": self.session.selected_audio["audio_id"],
            "diarization_enabled": True, "enhancement_mode": "none",
            "hotword_rows": [], "context": "", "json_directory": "default",
            "document_directory": "default",
        })
        self.session.preview_ready(preview["validation_id"])
        self.code = self.session.session_id + "." + preview["validation_id"]
        self.thread = threading.Thread(target=self.run_server, daemon=True)
        self.thread.start()

    def run_server(self) -> None:
        """运行本例会话，并在交接后关闭服务和连接记录。"""
        try:
            self.server.serve_forever()
        finally:
            self.server.server_close()

    def tearDown(self) -> None:
        """等待本例服务关闭后清理独立测试目录。"""
        self.server.shutdown()
        self.thread.join(timeout=5)
        self.assertFalse(self.thread.is_alive())
        super().tearDown()

    def test_update_reply_is_readable_through_cp936(self) -> None:
        """验证更新命令的中文回执经 Windows 传统代码页管道仍可解析。"""
        script = self.temporary_root / "更新工具.py"
        script.write_bytes((SKILL_ROOT / "scripts/update.py").read_bytes())
        result = subprocess.run([sys.executable, "-B", "-X", "utf8", str(script)],
                                capture_output=True, check=True, timeout=20)
        reply = json.loads(result.stdout.decode("cp936"))
        self.assertEqual(reply["status"], "unmanaged")
        self.assertIn("发行清单", reply["message"])

    def test_confirm_receipt_survives_cp936_and_preserves_one_unstarted_job(self) -> None:
        """验证UTF-8子进程回执经CP936读取后仍与持久记录相同。"""
        command = [sys.executable, "-B", "-X", "utf8", str(SKILL_ROOT / "scripts/asr.py"),
                   "--workspace", str(self.runtime.workspace), "confirm", "--code", self.code]
        receipts = []
        for _ in range(2):
            result = subprocess.run(command, capture_output=True, shell=False, timeout=15,
                                    creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
            self.assertEqual(result.returncode, 0, result.stderr)
            # 模拟外层未指定UTF-8、按简体中文Windows代码页读取管道。
            receipt = json.loads(result.stdout.decode("cp936"))
            self.assertEqual(receipt, read_receipt(self.runtime, self.session.session_id))
            self.assertTrue(Path(receipt["config_path"]).is_file())
            receipts.append(receipt)
            self.thread.join(timeout=5)
            self.assertFalse(self.thread.is_alive())
        self.assertEqual(receipts[0], receipts[1])
        self.assertEqual(len(list(self.runtime.path(".state/jobs").iterdir())), 1)
        self.assertFalse(receipts[0]["execution_started"])
        self.assertFalse(self.runtime.path(f'.state/jobs/{receipts[0]["job_id"]}/execution').exists())

    @unittest.skipUnless(os.name == "nt", "验证Windows PowerShell 5.1代码页")
    def test_powershell_cp936_parses_original_receipt_paths(self) -> None:
        """验证PowerShell本机命令管道按CP936读取时仍还原三个输出路径。"""
        script = self.temporary_root / "read-receipt.ps1"
        script.write_text('''param($PythonPath, $ScriptPath, $WorkspaceDir, $Code)
$SessionId = $Code.Split(".")[0]
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.Encoding]::GetEncoding(936)
$raw = & $PythonPath -B -X utf8 $ScriptPath --workspace $WorkspaceDir confirm --code $Code
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
$actual = $raw | ConvertFrom-Json
$receiptPath = Join-Path $WorkspaceDir ".asr-transcription/.state/sessions/$SessionId/receipt.json"
$expected = Get-Content -LiteralPath $receiptPath -Raw -Encoding UTF8 | ConvertFrom-Json
foreach ($field in @('config_path', 'json_directory', 'document_directory')) {
    if ($actual.$field -cne $expected.$field) { throw "Receipt path mismatch: $field" }
}
'receipt-matches'
''', encoding="ascii")
        powershell = Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
        result = subprocess.run(
            [str(powershell), "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-File", str(script),
             sys.executable, str(SKILL_ROOT / "scripts/asr.py"), str(self.runtime.workspace), self.code],
            capture_output=True, shell=False, timeout=20, creationflags=subprocess.CREATE_NO_WINDOW,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.decode("ascii").strip(), "receipt-matches")
