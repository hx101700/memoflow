import json
import locale
import shutil
import subprocess
import sys
from pathlib import Path
from typing import TextIO
from unittest.mock import patch

from asr_runtime import BAILIAN_VERSION
from asr_runtime.application.bootstrap import _install_bailian, bootstrap
from asr_runtime.utils.environment import Runtime, SetupError, locked_python_versions, run_process
from asr_runtime.utils.installation import NPM_REGISTRIES, PIP_SHA256, PIP_VERSION, PYTHON_INDEXES
from tests.support import RuntimeTestCase


class BootstrapTests(RuntimeTestCase):
    def setUp(self):
        """准备依赖锁、安装目录和命令替身。"""
        super().setUp()
        python = self.runtime.path(".venv/Scripts/python.exe")
        python.parent.mkdir(parents=True)
        python.touch()
        self.runtime.path(".venv/pyvenv.cfg").touch()
        self.runtime.path(".venv/Lib/site-packages/pip").mkdir(parents=True)
        self.runtime.bl_entry.parent.mkdir(parents=True)
        self.runtime.bl_entry.touch()
        self.manifest = self.runtime.path(".tools/bailian/node_modules/bailian-cli/package.json")
        self.manifest.write_text(json.dumps({"version": BAILIAN_VERSION}), encoding="utf-8")
        for name, value in (
            ("check_python", None),
            ("check_node", (self.runtime.root / "node.exe", "v24.19.0")),
            ("npm_entry", self.runtime.root / "npm-cli.js"),
            ("verify_bl_installation", None),
            ("rank_python_indexes", list(PYTHON_INDEXES)),
            ("rank_npm_registries", list(NPM_REGISTRIES)),
        ):
            patcher = patch(f"asr_runtime.application.bootstrap.{name}", return_value=value)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.expected = locked_python_versions(self.runtime)
        installer = patch("asr_runtime.application.bootstrap.run_installer", return_value=0)
        self.install = installer.start()
        self.addCleanup(installer.stop)

    def test_complete_environment_skips_pip_and_npm_install(self):
        """验证完整环境跳过pip和npm安装。"""
        with patch("asr_runtime.application.bootstrap.installed_python_versions", return_value=self.expected) as inspect, \
             patch("asr_runtime.application.bootstrap.npm_entry", side_effect=AssertionError("已有BL不需要npm")), \
             patch("asr_runtime.application.bootstrap.run_process", return_value=subprocess.CompletedProcess([], 0, "", "")) as run:
            report = bootstrap(self.runtime)
        self.assertEqual(report["status"], "already_installed")
        inspect.assert_called_once_with(self.runtime, self.expected)
        run.assert_not_called()
        self.install.assert_not_called()

    def test_ready_environment_skips_cache_scan_until_requested(self):
        """验证普通环境复用不扫描缓存，显式升级清理才调用共享工具。"""
        with patch("asr_runtime.application.bootstrap.installed_python_versions", return_value=self.expected), \
             patch("asr_runtime.application.bootstrap.prune_download_cache", return_value={"python_wheels": 1, "npm_entries": 2}) as clean:
            bootstrap(self.runtime)
            clean.assert_not_called()
            report = bootstrap(self.runtime, cleanup_old_cache=True)
        clean.assert_called_once()
        self.assertEqual(report["cache_cleanup"], {"python_wheels": 1, "npm_entries": 2})

    def test_failed_dependency_preparation_preserves_download_cache(self):
        """验证依赖检查未通过时，即使请求清理也保留下载缓存。"""
        with patch("asr_runtime.application.bootstrap.installed_python_versions", return_value=None), \
             patch("asr_runtime.application.bootstrap._install_python_dependencies"), \
             patch("asr_runtime.application.bootstrap.prune_download_cache") as clean:
            with self.assertRaisesRegex(SetupError, "依赖校验失败"):
                bootstrap(self.runtime, cleanup_old_cache=True)
        clean.assert_not_called()

    def test_cache_cleanup_failure_keeps_successful_environment_result(self):
        """验证缓存清理失败单独报告，已完成的环境准备仍返回成功。"""
        with patch("asr_runtime.application.bootstrap.installed_python_versions", return_value=self.expected), \
             patch("asr_runtime.application.bootstrap.prune_download_cache", side_effect=SetupError("cache cleanup incomplete")):
            report = bootstrap(self.runtime, cleanup_old_cache=True)
        self.assertEqual(report["status"], "already_installed")
        self.assertIn("cache cleanup incomplete", report["cache_cleanup_warning"])

    def test_venv_bound_to_another_python_is_preserved(self):
        """验证旧系统解释器绑定被拒绝，保留venv并停止依赖安装。"""
        marker = self.runtime.path(".venv/existing-environment")
        marker.write_text("keep", encoding="utf-8")

        def execute_version(runtime, argv, **kwargs):
            """用真实测试解释器验证不同的工作区基础目录会被拒绝。"""
            self.assertEqual(argv[4], str(runtime.base_python.parent))
            return run_process(runtime, [sys.executable, *argv[1:]], **kwargs)

        with patch("asr_runtime.utils.environment.run_process", side_effect=execute_version):
            with self.assertRaisesRegex(SetupError, "未绑定本地.*CPython 3.12"):
                bootstrap(self.runtime)
        self.assertEqual(marker.read_text(encoding="utf-8"), "keep")
        self.install.assert_not_called()

    def test_ensurepip_and_pip_use_isolated_python(self):
        """验证ensurepip使用本地编码解码，pip使用显式UTF-8，均保持隔离。"""
        self.runtime.path(".venv/Lib/site-packages/pip").rmdir()
        with patch("asr_runtime.application.bootstrap.installed_python_versions", side_effect=[None, self.expected]), \
             patch("asr_runtime.application.bootstrap.run_process", return_value=subprocess.CompletedProcess([], 0, PIP_VERSION, "")):
            bootstrap(self.runtime)
        commands = [call.args[1] for call in self.install.call_args_list]
        self.assertEqual(commands[0][1:4], ["-I", "-m", "ensurepip"])
        self.assertEqual(self.install.call_args_list[0].kwargs["encoding"], locale.getencoding())
        self.assertTrue(all(command[1:6] == ["-I", "-X", "utf8", "-m", "pip"] for command in commands[1:]))

    def test_conflicting_bl_is_rejected_before_python_mutation(self):
        """验证BL版本冲突在修改Python环境前停止。"""
        self.manifest.write_text(json.dumps({"version": "0.0.0"}), encoding="utf-8")
        with patch("asr_runtime.application.bootstrap.run_process") as run:
            with self.assertRaisesRegex(SetupError, "BL安装不匹配"):
                bootstrap(self.runtime)
        run.assert_not_called()
        self.assertFalse(self.runtime.path(".runtime").exists())

    def prepare_old_bl(self, version: str = "2.14.0") -> None:
        """按旧版受管安装的结构准备清单、依赖锁和可辨认的入口。"""
        directory = self.runtime.bl_directory
        package = json.loads(self.runtime.resource("scripts/bailian/package.json").read_bytes())
        package["dependencies"]["bailian-cli"] = version
        lock = {"name": package["name"], "packages": {
            "": package, "node_modules/bailian-cli": {"version": version},
        }}
        (directory / "package.json").write_text(json.dumps(package), encoding="utf-8")
        (directory / "package-lock.json").write_text(json.dumps(lock), encoding="utf-8")
        self.manifest.write_text(json.dumps({"version": version}), encoding="utf-8")
        self.runtime.bl_entry.write_bytes(b"old")

    def install_upgrade(self, _runtime: Runtime, argv: list[str], _log: TextIO, **kwargs: object) -> int:
        """模拟 npm 在本次指定目录安装新版，旧入口此时仍须可读。"""
        directory = Path(argv[argv.index("--prefix") + 1])
        self.assertEqual(directory.parent, self.runtime.bl_directory.parent)
        self.assertNotEqual(directory, self.runtime.bl_directory)
        self.assertEqual(self.runtime.bl_entry.read_bytes(), b"old")
        entry = directory / "node_modules/bailian-cli/dist/bailian.mjs"
        entry.parent.mkdir(parents=True)
        entry.write_bytes(b"new")
        (entry.parents[1] / "package.json").write_text(json.dumps({"version": BAILIAN_VERSION}), encoding="utf-8")
        return 0

    def test_managed_bl_upgrade_verifies_before_switch_and_reuses_next_time(self) -> None:
        """验证普通准备也升级旧目录，新版在旁侧通过检查才接替原入口。"""
        self.prepare_old_bl()
        self.install.side_effect = self.install_upgrade
        with patch("asr_runtime.application.bootstrap.installed_python_versions", return_value=self.expected), \
             patch("asr_runtime.application.bootstrap.prune_download_cache") as clean, \
             patch("asr_runtime.application.bootstrap.verify_bl_installation") as verify:
            self.assertEqual(bootstrap(self.runtime)["status"], "installed")
            self.assertEqual(self.runtime.bl_entry.read_bytes(), b"new")
            self.assertEqual(bootstrap(self.runtime)["status"], "already_installed")
        self.install.assert_called_once()
        clean.assert_called_once()
        self.assertEqual(verify.call_count, 3)
        self.assertEqual(list(self.runtime.bl_directory.parent.iterdir()), [self.runtime.bl_directory])

    def test_failed_managed_bl_upgrade_preserves_old_installation_and_cache(self) -> None:
        """验证下载、检查或目录切换失败时保留旧版及缓存。"""
        self.prepare_old_bl()
        rename = Path.rename

        def fail_publish(path: Path, target: Path) -> Path:
            """模拟旧版让出原位置后无法发布新版，允许原件恢复。"""
            if target == self.runtime.bl_directory and path.suffix != ".previous":
                raise PermissionError("切换失败")
            return rename(path, target)

        with patch("asr_runtime.application.bootstrap.installed_python_versions", return_value=self.expected), \
             patch("asr_runtime.application.bootstrap.prune_download_cache") as clean, \
             patch("asr_runtime.application.bootstrap.verify_bl_installation") as verify:
            self.install.side_effect = SetupError("下载中断")
            with self.assertRaisesRegex(SetupError, "下载中断"):
                bootstrap(self.runtime, cleanup_old_cache=True)
            self.install.side_effect = self.install_upgrade
            verify.side_effect = [None, SetupError("新版不可用")]
            with self.assertRaisesRegex(SetupError, "新版不可用"):
                bootstrap(self.runtime, cleanup_old_cache=True)
            verify.side_effect = None
            with self.runtime.bl_entry.open("rb"), self.assertRaisesRegex(SetupError, "占用"):
                bootstrap(self.runtime, cleanup_old_cache=True)
            with patch.object(Path, "rename", fail_publish), self.assertRaisesRegex(SetupError, "旧版已恢复"):
                bootstrap(self.runtime, cleanup_old_cache=True)
        clean.assert_not_called()
        self.assertEqual(self.runtime.bl_entry.read_bytes(), b"old")
        self.assertEqual(list(self.runtime.bl_directory.parent.iterdir()), [self.runtime.bl_directory])

    def test_unknown_or_newer_bl_is_not_replaced(self) -> None:
        """验证其他应用目录、混入未知文件的旧安装和较新版本均保留。"""
        self.prepare_old_bl("99.0.0")
        with self.assertRaises(SetupError):
            bootstrap(self.runtime)
        self.prepare_old_bl()
        marker = self.runtime.bl_directory / "unmanaged"
        marker.touch()
        with self.assertRaises(SetupError):
            bootstrap(self.runtime)
        self.assertTrue(marker.exists())
        marker.unlink()
        (self.runtime.bl_directory / "package.json").write_text('{"name":"other"}', encoding="utf-8")
        with self.assertRaises(SetupError):
            bootstrap(self.runtime)
        self.assertEqual(self.runtime.bl_entry.read_bytes(), b"old")
        self.install.assert_not_called()

    def test_corrupt_lock_stops_before_install(self):
        """验证损坏依赖锁在安装前停止。"""
        self.runtime.resource("scripts/bailian/package-lock.json").write_text("[]", encoding="utf-8")
        with patch("asr_runtime.application.bootstrap.run_process") as run:
            with self.assertRaisesRegex(SetupError, "锁文件"):
                bootstrap(self.runtime)
        run.assert_not_called()

    def test_python_install_is_followed_by_dependency_check(self):
        """验证Python安装完成后检查实际依赖。"""
        with patch("asr_runtime.application.bootstrap.installed_python_versions", side_effect=[None, self.expected]) as inspect, \
             patch("asr_runtime.application.bootstrap.run_process", return_value=subprocess.CompletedProcess([], 0, PIP_VERSION, "")):
            bootstrap(self.runtime)
        self.assertEqual(inspect.call_count, 2)
        download_args = self.install.call_args_list[0].args[1]
        self.assertIn("--require-hashes", download_args)
        self.assertEqual(download_args[download_args.index("--resume-retries") + 1], "5")
        self.assertEqual(download_args[download_args.index("--timeout") + 1], "120")
        self.assertEqual(download_args[download_args.index("--index-url") + 1], PYTHON_INDEXES[0].index_url)
        install_args = self.install.call_args_list[1].args[1]
        self.assertIn("--no-index", install_args)
        self.assertIn("--require-hashes", install_args)
        self.assertEqual(self.install.call_count, 2)

    def test_pip_success_without_working_dependencies_is_not_success(self):
        """验证pip成功但依赖检查失败时返回安装错误。"""
        with patch("asr_runtime.application.bootstrap.installed_python_versions", return_value=None), \
             patch("asr_runtime.application.bootstrap.run_process", return_value=subprocess.CompletedProcess([], 0, PIP_VERSION, "")):
            with self.assertRaisesRegex(SetupError, "依赖校验失败"):
                bootstrap(self.runtime)
        self.assertEqual(self.install.call_count, 2)

    def test_both_download_sources_failing_stops_before_install(self):
        """验证两个来源均失败后停止下载，不开始本机安装或BL安装。"""
        self.install.return_value = 1
        with patch("asr_runtime.application.bootstrap.installed_python_versions", return_value=None), \
             patch("asr_runtime.application.bootstrap.run_process", return_value=subprocess.CompletedProcess([], 0, PIP_VERSION, "")):
            with self.assertRaisesRegex(SetupError, "已尝试两个来源"):
                bootstrap(self.runtime)
        commands = [call.args[1] for call in self.install.call_args_list]
        self.assertEqual(len(commands), 2)
        self.assertTrue(all("download" in command for command in commands))
        log = self.runtime.path(".runtime/python-install.log").read_text(encoding="utf-8")
        self.assertTrue(all(index.name in log for index in PYTHON_INDEXES))

    def test_failed_first_source_uses_second_then_installs_offline(self) -> None:
        """验证首选源失败后只切换一次，下载完成后使用本机文件安装。"""
        self.install.side_effect = [1, 0, 0]
        with patch("asr_runtime.application.bootstrap.installed_python_versions", side_effect=[None, self.expected]), \
             patch("asr_runtime.application.bootstrap.run_process", return_value=subprocess.CompletedProcess([], 0, PIP_VERSION, "")):
            bootstrap(self.runtime)
        commands = [call.args[1] for call in self.install.call_args_list]
        for command, index in zip(commands[:2], PYTHON_INDEXES):
            self.assertEqual(command[command.index("--index-url") + 1], index.index_url)
        self.assertIn("--no-index", commands[2])
        self.assertNotIn("--index-url", commands[2])

    def test_local_install_failure_does_not_download_again(self) -> None:
        """验证文件已下载但本机安装失败时直接报告，避免重复换源。"""
        self.install.side_effect = [0, 1]
        with patch("asr_runtime.application.bootstrap.installed_python_versions", return_value=None), \
             patch("asr_runtime.application.bootstrap.run_process", return_value=subprocess.CompletedProcess([], 0, PIP_VERSION, "")):
            with self.assertRaisesRegex(SetupError, "本机安装失败"):
                bootstrap(self.runtime)
        self.assertEqual(self.install.call_count, 2)

    def test_bundled_pip_is_upgraded_from_a_hash_locked_wheel(self) -> None:
        """验证旧pip先获取锁定工具包，再用新版公开参数下载业务依赖。"""
        with patch("asr_runtime.application.bootstrap.installed_python_versions", side_effect=[None, self.expected]), \
             patch("asr_runtime.application.bootstrap.run_process", return_value=subprocess.CompletedProcess([], 0, "23.2.1", "")):
            bootstrap(self.runtime)
        commands = [call.args[1] for call in self.install.call_args_list]
        self.assertEqual(len(commands), 4)
        self.assertTrue(commands[0][-1].endswith("#sha256=" + PIP_SHA256))
        self.assertNotIn("--resume-retries", commands[0])
        self.assertTrue(commands[1][-1].startswith("file:///"))
        self.assertTrue(commands[1][-1].endswith("#sha256=" + PIP_SHA256))
        self.assertIn("--resume-retries", commands[2])

    def test_installs_locked_python_wheels_and_native_npm_lock(self):
        """验证Python经锁定下载后在本机安装，npm复用现有依赖锁。"""
        shutil.rmtree(self.runtime.bl_directory)
        node = self.runtime.root / "node.exe"
        npm = self.runtime.root / "npm-cli.js"
        python = self.runtime.path(".venv/Scripts/python.exe")
        calls = []

        def run(_runtime, argv, _log, **kwargs):
            """记录安装命令并模拟对应依赖落盘。"""
            calls.append(argv)
            if "ci" in argv:
                entry = self.runtime.bl_entry
                entry.parent.mkdir(parents=True, exist_ok=True)
                entry.touch()
                manifest = entry.parents[1] / "package.json"
                manifest.write_text(json.dumps({"version": BAILIAN_VERSION}), encoding="utf-8")
            return 0

        with patch("asr_runtime.application.bootstrap.check_python"), \
             patch("asr_runtime.application.bootstrap.check_node", return_value=(node, "v24.0.0")), \
             patch("asr_runtime.application.bootstrap.npm_entry", return_value=npm), \
             patch("asr_runtime.application.bootstrap.venv.EnvBuilder.create", side_effect=lambda path: (
                 python.parent.mkdir(parents=True),
                 (path / "pyvenv.cfg").write_text("home = python\\n", encoding="utf-8"),
                 python.touch(),
             )), \
             patch("asr_runtime.application.bootstrap.installed_python_versions", side_effect=[None, self.expected]), \
             patch("asr_runtime.application.bootstrap.verify_bl_installation") as verify, \
             patch("asr_runtime.application.bootstrap.run_process", return_value=subprocess.CompletedProcess([], 0, PIP_VERSION, "")), \
             patch("asr_runtime.application.bootstrap.run_installer", side_effect=run):
            result = bootstrap(self.runtime)

        self.assertEqual(result["status"], "installed")
        self.assertEqual(result["version"], BAILIAN_VERSION)
        verify.assert_called_once_with(self.runtime, entry=self.runtime.bl_entry)
        pip = next(argv for argv in calls if "download" in argv)
        self.assertIn("--require-hashes", pip)
        self.assertIn("--retries", pip)
        self.assertEqual(pip[pip.index("--retries") + 1], "2")
        self.assertEqual(pip[pip.index("--index-url") + 1], PYTHON_INDEXES[0].index_url)
        npm_command = next(argv for argv in calls if "ci" in argv)
        self.assertEqual(npm_command[:3], [str(node), str(npm), "ci"])
        self.assertIn("--prefix", npm_command)
        self.assertIn("--fetch-retries=2", npm_command)
        self.assertIn("--prefer-offline", npm_command)
        self.assertEqual(npm_command[npm_command.index("--registry") + 1], NPM_REGISTRIES[0])

    def test_existing_nonempty_destination_stops_without_retry(self):
        """验证非空BL目标目录保留原内容并拒绝安装。"""
        destination = self.runtime.bl_directory
        shutil.rmtree(destination)
        destination.mkdir(parents=True)
        (destination / "partial").touch()
        with patch("asr_runtime.application.bootstrap.check_python"), \
             patch("asr_runtime.application.bootstrap.check_node", return_value=(self.runtime.root / "node.exe", "v24.0.0")), \
             patch("asr_runtime.application.bootstrap.npm_entry", return_value=self.runtime.root / "npm.js"), \
             patch("asr_runtime.application.bootstrap.run_process") as run:
            with self.assertRaisesRegex(SetupError, "非空"):
                bootstrap(self.runtime)
        run.assert_not_called()

    def test_npm_download_failure_switches_once_in_ranked_order(self):
        """验证下载错误切换到测速给出的第二来源，并保留同一个锁和缓存位置。"""
        self.runtime.prepare()
        registries = list(reversed(NPM_REGISTRIES))

        def install(_runtime, argv, _log, *, stdout_file):
            """模拟第一个来源返回结构化下载错误，第二个完成安装。"""
            if argv[argv.index("--registry") + 1] == registries[0]:
                json.dump({"error": {"code": "E503"}}, stdout_file)
                return 1
            return 0

        self.install.side_effect = install
        with patch("asr_runtime.application.bootstrap.rank_npm_registries", return_value=registries):
            _install_bailian(self.runtime, self.runtime.root / "node.exe", self.runtime.root / "npm-cli.js",
                             self.runtime.bl_directory)
        commands = [call.args[1] for call in self.install.call_args_list]
        self.assertEqual([command[command.index("--registry") + 1] for command in commands], registries)
        self.assertTrue(all("--fetch-retries=2" in command and "--json" in command for command in commands))
        self.assertEqual(len({command[command.index("--prefix") + 1] for command in commands}), 1)

    def test_npm_local_or_unknown_failure_stops_without_switching(self):
        """验证权限、磁盘、锁冲突和不明回执直接停止，避免无效换源。"""
        self.runtime.prepare()
        reports = [json.dumps({"error": {"code": code}}) for code in ("EPERM", "EACCES", "ENOSPC", "EUSAGE", "UNKNOWN")]
        for report in [*reports, "not json", "{}", '{"error":{"code":[]}}']:
            with self.subTest(report=report):
                self.install.reset_mock()

                def fail_install(_runtime, _argv, _log, *, stdout_file):
                    """提供本次安装失败的独立结构化结果。"""
                    stdout_file.write(report)
                    return 1

                self.install.side_effect = fail_install
                with self.assertRaisesRegex(SetupError, "npm安装失败"):
                    _install_bailian(self.runtime, self.runtime.root / "node.exe", self.runtime.root / "npm-cli.js",
                                     self.runtime.bl_directory)
                self.install.assert_called_once()
