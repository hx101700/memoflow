"""提供隔离的 Skill 资源与用户工作区测试环境。"""

import os
import shutil
import tempfile
import unittest
from contextlib import ExitStack
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from asr_runtime import BAILIAN_VERSION
from asr_runtime.utils.environment import Runtime

ROOT = Path(__file__).resolve().parents[1]
SKILL_ROOT = ROOT / "skills/asr-transcription"
CONTRACT_WORKSPACE = Path(os.environ.get("MEMOFLOW_BL_CONTRACT_WORKSPACE", str(ROOT / f".runtime/bl-{BAILIAN_VERSION}-workspace")))
CONTRACT_BL_ENTRY = CONTRACT_WORKSPACE / ".asr-transcription/.tools/bailian/node_modules/bailian-cli/dist/bailian.mjs"

# Fetch在建立连接前拦截这些端口：https://fetch.spec.whatwg.org/#port-blocking
FETCH_BLOCKED_PORTS = frozenset((
    0, 1, 7, 9, 11, 13, 15, 17, 19, 20, 21, 22, 23, 25, 37, 42, 43, 53, 69, 77,
    79, 87, 95, 101, 102, 103, 104, 109, 110, 111, 113, 115, 117, 119, 123, 135,
    137, 139, 143, 161, 179, 389, 427, 465, 512, 513, 514, 515, 526, 530, 531,
    532, 540, 548, 554, 556, 563, 587, 601, 636, 989, 990, 993, 995, 1719, 1720,
    1723, 2049, 3659, 4045, 4190, 5060, 5061, 6000, 6566, 6665, 6666, 6667,
    6668, 6669, 6679, 6697, 10080,
))


def create_fetch_test_server(handler: type[BaseHTTPRequestHandler]) -> ThreadingHTTPServer:
    """为Fetch客户端建立可访问的本机模拟HTTP服务。"""
    with ExitStack() as rejected:
        while True:
            server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
            if server.server_port not in FETCH_BLOCKED_PORTS:
                return server
            # 暂时占住弃用端口，避免系统立即再次分配；选定或失败后统一释放。
            rejected.callback(server.server_close)


def contract_runtime() -> Runtime:
    """取得专用本机合约工作区的运行环境。"""
    return Runtime(CONTRACT_WORKSPACE, SKILL_ROOT)


class RuntimeTestCase(unittest.TestCase):
    def setUp(self):
        """创建本例独立工作区和可修改的最小 Skill 资源。"""
        temporary_root = ROOT / ".runtime/test-temp"
        temporary_root.mkdir(parents=True, exist_ok=True)
        self.temporary = tempfile.TemporaryDirectory(dir=temporary_root, prefix="case-")
        self.temporary_root = Path(self.temporary.name)
        workspace = self.temporary_root / "workspace"
        workspace.mkdir()
        skill_root = self.temporary_root / "skill"
        for relative in ("scripts/requirements.txt", "scripts/bailian/package.json",
                         "scripts/bailian/package-lock.json", "assets/env.example"):
            destination = skill_root / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(SKILL_ROOT / relative, destination)
        self.runtime = Runtime(workspace, skill_root)
        self.runtime.root.mkdir()

    def tearDown(self):
        """核对临时根范围并清理本例资源与工作区。"""
        if not self.temporary_root.resolve().is_relative_to(ROOT.resolve()):
            raise AssertionError("测试临时目录越过工作区边界")
        self.temporary.cleanup()
