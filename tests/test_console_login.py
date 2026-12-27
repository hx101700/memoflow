"""验证登录权限边界及官方 BL 的 Windows 开页和回调合约。"""

import contextlib
import io
import json
import os
import subprocess
import unittest
from urllib.parse import parse_qs, urlsplit
from unittest.mock import Mock, patch

from asr_runtime import MODEL
from asr_runtime.utils.auth import bailian_environment
from asr_runtime.utils.bailian import (
    bl_command, explain_cli_error, login_console, prepare_command, recognition_arguments, run_recognition,
)
from asr_runtime.utils.environment import SetupError, check_login_execution_context
from scripts.probe_bl import SYNTHETIC_AUDIO_URL
from tests.support import RuntimeTestCase, CONTRACT_BL_ENTRY, contract_runtime


class LoginPermissionTests(RuntimeTestCase):
    def test_restricted_process_stops_before_login_side_effects(self):
        """验证受限权限在 BL、浏览器之前返回操作提示。"""
        with patch("asr_runtime.utils.bailian.check_login_execution_context",
                   side_effect=SetupError("需要桌面权限")), \
             patch("asr_runtime.utils.bailian._run_bl") as run, \
             contextlib.redirect_stdout(io.StringIO()) as output:
            with self.assertRaisesRegex(SetupError, "桌面权限"):
                login_console(self.runtime)
        run.assert_not_called()
        self.assertEqual(output.getvalue(), "")

    def test_windows_token_check_closes_handle_and_distinguishes_restrictions(self):
        """验证 Windows 令牌检查区分受限状态并关闭查询句柄。"""
        for restricted in (False, True):
            security, kernel = Mock(), Mock()
            security.OpenProcessToken.return_value = True
            security.IsTokenRestricted.return_value = restricted
            with self.subTest(restricted=restricted), \
                 patch("asr_runtime.utils.environment.ctypes.WinDLL", side_effect=[security, kernel]), \
                 patch("asr_runtime.utils.environment.ctypes.get_last_error", return_value=0):
                if restricted:
                    with self.assertRaisesRegex(SetupError, "require_escalated"):
                        check_login_execution_context()
                else:
                    check_login_execution_context()
            kernel.CloseHandle.assert_called_once()


@unittest.skipUnless(os.name == "nt" and CONTRACT_BL_ENTRY.is_file(),
                     "需要 Windows 及专用测试工作区中的官方 BL")
class NativeLoginContractTests(RuntimeTestCase):
    def test_console_login_provisions_model_key_on_first_beijing_recognition_only(self):
        """验证完整URL只打开一次，回调仅存会话，首次北京识别才创建并保存可复用的模型Key。"""
        self.runtime.prepare()
        profile = self.runtime.path(".state/bailian/config.json")
        profile.write_text('{"base_url": "https://old-profile.invalid"}', encoding="utf-8")
        evidence = self.runtime.path("login-evidence.json")
        fixture = self.runtime.path("login-fixture.cjs")
        fixture.write_text(r'''
const fs = require("node:fs");
const http = require("node:http");
const cp = require("node:child_process");
const undici = require("node:module").createRequire(process.argv[1])("undici");
const dispatcher = new undici.MockAgent();
dispatcher.disableNetConnect();
undici.setGlobalDispatcher(dispatcher);
const evidencePath = require("node:path").join(__dirname, "login-evidence.json");
const evidence = fs.existsSync(evidencePath)
  ? JSON.parse(fs.readFileSync(evidencePath, "utf8")) : { invocations: [], requests: [] };
const save = () => fs.writeFileSync(evidencePath, JSON.stringify(evidence));
// 回调异常时避免测试一直等到官方15分钟时限。
setTimeout(() => process.exit(1), 20000).unref();

// 仅模拟北京控制台建Key和模型提交，两类接口各自检查凭据，其他请求一律阻断。
globalThis.fetch = undici.fetch = async (input, init) => {
  const url = new URL(input);
  const auth = new Headers(init.headers).get("authorization");
  if (url.origin === "https://bailian-cs.console.aliyun.com" &&
      url.searchParams.get("api")?.endsWith(".createApiKey4AgentV4") &&
      auth === "Bearer fixture-console-token") {
    evidence.requests.push("create-key");
    save();
    return Response.json({ data: { success: true, data: { key: "sk-fixture.model-key" } } });
  }
  if (url.href === "https://dashscope.aliyuncs.com/api/v1/services/audio/asr/transcription" &&
      init.method === "POST" && ["Bearer sk-fixture.model-key", "Bearer sk-fixture.explicit"].includes(auth)) {
    evidence.requests.push(auth === "Bearer sk-fixture.explicit" ? "explicit" : "account");
    save();
    return Response.json({ output: { task_id: "fixture-task" } });
  }
  evidence.requests.push("blocked");
  save();
  throw Error("External request blocked by the login contract fixture.");
};

// 记录原生 Windows 打开命令，用合成本机回调代替真实浏览器授权。
cp.execFile = (file, args, options, callback) => {
  evidence.invocations.push({ file, args, options });
  save();
  const quoted = args.at(-1).match(/^"start "" "(https:\/\/[^\"]+)""$/);
  if (!quoted) throw Error("Unexpected Windows browser invocation.");
  const loginUrl = new URL(quoted[1]);
  const target = new URL("http://" + loginUrl.searchParams.get("notice"));
  if (target.hostname !== "127.0.0.1") throw Error("Callback must use loopback.");
  queueMicrotask(() => {
    // 回调收到响应后才完成打开程序，覆盖2.5.1修正的快速回调顺序。
      const body = JSON.stringify({ access_token: "fixture-console-token" });
      const request = http.request(target, { method: "POST", headers: {
        "Content-Type": "application/json", "Content-Length": Buffer.byteLength(body)
      } }, response => {
        response.resume();
        response.on("end", () => {
          callback(null, "", "");
        });
      });
      request.on("error", error => { evidence.callback_error = error.message; save(); });
      // BL可在保存凭据后退出，独立浏览器的响应事件不属于CLI退出契约。
      evidence.callback_dispatched = true;
      save();
      request.end(body);
  });
  return {};
};
require("node:module").syncBuiltinESMExports();
''', encoding="utf-8")

        def installed_command(_runtime, arguments):
            """各子进程共用真实BL入口和同一离线夹具，凭据只读写本例工作区。"""
            command = bl_command(contract_runtime(), arguments)
            command[1:1] = ["--require", str(fixture)]
            return command

        def recognition(mode):
            """使用同一录音选项和合成 URL，仅验证身份与提交。"""
            config = {
                "model": MODEL, "auth_mode": mode, "diarization_enabled": True,
                "recognition_options": {"language_hints": [], "speaker_count": None},
                "enhancement": {"mode": "none", "hotwords": None, "context": None},
            }
            arguments = recognition_arguments(config, self.runtime.path("audio.wav"), self.runtime.path("result.json"))
            arguments[arguments.index("--url") + 1] = SYNTHETIC_AUDIO_URL
            arguments.append("--async")
            return prepare_command(self.runtime, arguments, mode)

        with patch("asr_runtime.utils.bailian.bl_command", side_effect=installed_command), \
                patch("asr_runtime.utils.bailian.check_login_execution_context"), \
                contextlib.redirect_stdout(io.StringIO()):
            status = login_console(self.runtime)
            command = recognition("console")

        recorded = json.loads(evidence.read_text(encoding="utf-8"))
        self.assertEqual(recorded["requests"], [])
        self.assertTrue(recorded["callback_dispatched"])
        self.assertEqual(len(recorded["invocations"]), 1)
        invocation = recorded["invocations"][0]
        self.assertEqual(invocation["file"], "cmd")
        self.assertEqual(invocation["args"][:4], ["/d", "/v:off", "/s", "/c"])
        self.assertTrue(invocation["options"]["windowsHide"])
        self.assertTrue(invocation["options"]["windowsVerbatimArguments"])
        target = invocation["args"][4].removeprefix('"start "" "').removesuffix('""')
        parsed = urlsplit(target)
        self.assertEqual((parsed.scheme, parsed.netloc, parsed.path),
                         ("https", "bailian.console.aliyun.com", "/console-login"))
        query = parse_qs(parsed.query)
        self.assertNotIn("needapikey", query)
        self.assertRegex(query["notice"][0], r"^127\.0\.0\.1:\d+\?state=[0-9a-f]{32}$")
        credentials = json.loads(profile.read_text(encoding="utf-8"))
        self.assertNotIn("api_key", credentials)
        self.assertEqual(credentials["base_url"], "https://dashscope.aliyuncs.com")
        self.assertEqual(credentials["access_token"], "fixture-console-token")
        self.assertTrue(status["configured"])
        self.assertTrue(status["console_configured"])
        self.assertFalse(status["verified_online"])

        self.assertNotIn("--base-url", command.argv)
        run_recognition(self.runtime, command, [])
        self.assertEqual(json.loads(profile.read_text(encoding="utf-8"))["api_key"], "sk-fixture.model-key")
        self.runtime.path(".env").write_text("DASHSCOPE_API_KEY=sk-fixture.explicit\n", encoding="utf-8")
        with patch("asr_runtime.utils.bailian.bl_command", side_effect=installed_command):
            run_recognition(self.runtime, recognition("api_key"), [])
            run_recognition(self.runtime, recognition("console"), [])
        recorded = json.loads(evidence.read_text(encoding="utf-8"))
        self.assertEqual(recorded["requests"], ["create-key", "account", "explicit", "account"])
        self.assertEqual(json.loads(profile.read_bytes())["api_key"], "sk-fixture.model-key")

    def test_official_text_login_timeout_uses_exit_code(self):
        """验证文本登录超时按退出码解释，授权链接保留在进程内部。"""
        self.runtime.prepare()
        fixture = self.runtime.path("login-timeout-fixture.cjs")
        fixture.write_text(r'''
const cp = require("node:child_process");
const undici = require("node:module").createRequire(process.argv[1])("undici");
const dispatcher = new undici.MockAgent();
dispatcher.disableNetConnect();
undici.setGlobalDispatcher(dispatcher);
const originalSetTimeout = globalThis.setTimeout;
// 仅缩短本机夹具中的官方15分钟登录计时器。
globalThis.setTimeout = (callback, delay, ...args) =>
  originalSetTimeout(callback, delay === 900000 ? 50 : delay, ...args);
undici.fetch = async () => { throw Error("External request blocked by login fixture."); };
cp.execFile = (_file, _args, _options, callback) => {
  queueMicrotask(() => callback(null, "", ""));
  return {};
};
require("node:module").syncBuiltinESMExports();
''', encoding="utf-8")
        argv = bl_command(contract_runtime(), ["auth", "login", "--console", "--console-site", "domestic",
                                               "--config", "default", "--output", "text"])
        argv[1:1] = ["--require", str(fixture)]
        result = subprocess.run(argv, cwd=self.runtime.workspace, env=bailian_environment(self.runtime, "console"),
                                stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8",
                                timeout=20, shell=False, creationflags=subprocess.CREATE_NO_WINDOW)
        self.assertEqual(result.returncode, 5, result.stderr)
        report = explain_cli_error(result.returncode, result.stderr, [])
        self.assertEqual(report["cli_exit_code"], 5)
        self.assertIn("超时", report["message"])
        self.assertNotIn("console-login?", json.dumps(report))
        self.assertFalse(self.runtime.path(".state/bailian/config.json").exists())
