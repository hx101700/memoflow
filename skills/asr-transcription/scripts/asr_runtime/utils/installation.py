"""比较依赖下载来源并持续转发安装进程的输出。"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from collections.abc import Iterator, Mapping
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import dataclass
from http.client import HTTPException, HTTPResponse
from pathlib import Path
from typing import TextIO, cast
from urllib.parse import unquote, urlsplit
from urllib.request import Request, urlopen

from .. import BAILIAN_VERSION
from .environment import Runtime, SetupError, child_environment, npm_entry, run_process, stop_process_tree


@dataclass(frozen=True)
class PythonIndex:
    """保存Python包索引及其wheel下载根地址。"""

    name: str
    index_url: str
    wheel_base_url: str


PIP_VERSION = "26.2.1"
PIP_WHEEL_PATH = (
    "packages/f3/6e/1736e5b4ae2b778ef2f81c47d797de9f891d4d8acb047a24ca37a60294dd/"
    "pip-26.2.1-py3-none-any.whl"
)
PIP_SHA256 = "71138adf1f4ca900cdb7d289c21b7494329f2332b6d85f0e1c42108c0384ed3e"
PYTHON_INDEXES = (
    PythonIndex("PyPI", "https://pypi.org/simple/", "https://files.pythonhosted.org/"),
    PythonIndex("Aliyun", "https://mirrors.aliyun.com/pypi/simple/", "https://mirrors.aliyun.com/pypi/"),
)
NPM_REGISTRIES = ("https://registry.npmjs.org/", "https://registry.npmmirror.com/")
_SAMPLE_BYTES = 256 * 1024
_SAMPLE_SECONDS = 5.0
_SOCKET_TIMEOUT = 5.0


def is_managed_bl_upgrade(runtime: Runtime, version: str) -> bool:
    """只接受本工具生成、安装版本与清单及锁一致的旧版目录。"""
    if (not re.fullmatch(r"\d+\.\d+\.\d+", version)
            or tuple(map(int, version.split("."))) >= tuple(map(int, BAILIAN_VERSION.split(".")))):
        return False
    directory = runtime.bl_directory
    if directory != runtime.root / ".tools/bailian":
        return False
    try:
        entries = list(directory.iterdir())
        if ({entry.name for entry in entries} != {"node_modules", "package.json", "package-lock.json"}
                or any(entry.resolve() != entry for entry in entries)):
            return False
        package = json.loads((directory / "package.json").read_bytes())
        lock = json.loads((directory / "package-lock.json").read_bytes())
        return bool(package["name"] == lock["name"] == "asr-transcription-bailian-runtime"
                    and package["private"] is True
                    and package["dependencies"] == lock["packages"][""]["dependencies"] == {"bailian-cli": version}
                    and lock["packages"]["node_modules/bailian-cli"]["version"] == version)
    except (OSError, ValueError, KeyError, TypeError):
        return False


@contextmanager
def bl_install_directory(destination: Path, *, upgrade: bool) -> Iterator[Path]:
    """首次安装使用原目录，升级只在旁侧新版通过检查后切换，切换失败恢复旧版。"""
    if not upgrade:
        destination.mkdir(parents=True, exist_ok=True)
        yield destination
        return
    original = destination.stat()
    with tempfile.TemporaryDirectory(prefix="bailian-", dir=destination.parent) as temporary:
        staged = Path(temporary)
        yield staged
        if not os.path.samestat(original, destination.stat()):
            raise SetupError("准备期间BL目录已更换，请重新检查工作目录。")
        # 旧版放在暂存目录外，即使恢复时发生异常也不会随暂存清理。
        backup = staged.with_suffix(".previous")
        try:
            destination.rename(backup)
        except OSError as exc:
            raise SetupError("BL目录被占用或无法更名，已保留旧版，请结束使用它的任务后再准备。") from exc
        try:
            staged.rename(destination)
        except BaseException as exc:
            backup.rename(destination)
            if isinstance(exc, OSError):
                raise SetupError("新版 BL 目录切换失败，旧版已恢复。请检查目录占用及写入权限，再运行环境准备。") from exc
            raise
        try:
            shutil.rmtree(backup)
        except OSError:
            print(f"新版BL已安装，旧版目录未完全清理：{backup}", file=sys.stderr, flush=True)


def _npm_cached_package(key: str) -> tuple[str, str] | None:
    """识别固定npm来源及其镜像CDN下载键中的包名和版本。"""
    prefix = "make-fetch-happen:request-cache:"
    if not key.startswith(prefix):
        return None
    url = urlsplit(key[len(prefix):])
    parts = unquote(url.path).strip("/").split("/")
    if url.scheme != "https" or len(parts) < 3:
        return None
    filename = parts[-1]
    if url.hostname == "cdn.npmmirror.com" and parts[0] == "packages" and len(parts) >= 4:
        name, version = "/".join(parts[1:-2]), parts[-2]
    elif url.hostname in {"registry.npmjs.org", "registry.npmmirror.com"} and parts[-2] == "-":
        name = "/".join(parts[:-2])
        start = name.rsplit("/", 1)[-1] + "-"
        if not filename.startswith(start) or not filename.endswith(".tgz"):
            return None
        version = filename[len(start):-4]
    else:
        return None
    if (not re.fullmatch(r"(?:@[^/]+/)?[^/]+", name) or not version
            or filename != name.rsplit("/", 1)[-1] + "-" + version + ".tgz"):
        return None
    return name, version


def prune_download_cache(
    runtime: Runtime, python_versions: Mapping[str, str],
    npm_packages: Mapping[str, Mapping[str, object]],
) -> dict[str, int]:
    """清理本工作目录的旧依赖下载缓存，保留当前锁和pip所需版本。"""
    current_npm: set[tuple[str, str]] = set()
    for path, package in npm_packages.items():
        if not path:
            continue
        name = package.get("name", path.rsplit("node_modules/", 1)[-1])
        version = package.get("version")
        if not isinstance(name, str) or not isinstance(version, str):
            raise SetupError("BL依赖锁缺少包名或版本，无法清理旧缓存。")
        current_npm.add((name, version))
    kept_wheels = {(re.sub(r"[-_.]+", "-", name).lower(), version)
                   for name, version in {**python_versions, "pip": PIP_VERSION}.items()}
    removed = {"python_wheels": 0, "npm_entries": 0}
    for wheel in sorted(runtime.path(".runtime/wheels").glob("*.whl")):
        parts = wheel.name[:-4].split("-")
        if len(parts) < 5:
            continue
        wheel_version = re.sub(r"[-_.]+", "-", parts[0]).lower(), parts[1]
        if wheel_version not in kept_wheels:
            # 删除缓存条目本身，文件链接的目标保持原样。
            wheel.unlink()
            removed["python_wheels"] += 1
    cache = runtime.path(".runtime/npm-cache")
    if not cache.is_dir() or not any(cache.iterdir()):
        return removed
    command = [str(runtime.node_entry), str(npm_entry(runtime.node_entry)), "--cache", str(cache), "cache"]
    listed = run_process(runtime, [*command, "ls"])
    if listed.returncode:
        raise SetupError(f"npm缓存列表读取失败（退出码{listed.returncode}），旧npm缓存尚未清理。")
    obsolete = [key for key in listed.stdout.splitlines()
                if (identity := _npm_cached_package(key)) is not None and identity not in current_npm]
    if obsolete:
        # 镜像键可能共享内容；npm批量clean遇到已删内容会提前退出，逐键处理后由verify回收残留索引。
        for key in obsolete:
            cleaned = run_process(runtime, [*command, "clean", key])
            if cleaned.returncode:
                raise SetupError(f"npm旧缓存清理未完成（退出码{cleaned.returncode}）。")
        verified = run_process(runtime, [*command, "verify"])
        if verified.returncode:
            raise SetupError(f"npm缓存索引整理未完成（退出码{verified.returncode}）。")
        removed["npm_entries"] = len(obsolete)
    return removed


def _sample_download(url: str) -> float:
    """读取包文件的少量前缀并返回吞吐率，连接失败时返回负值。"""
    request = Request(url, headers={
        "Range": f"bytes=0-{_SAMPLE_BYTES - 1}", "Accept-Encoding": "identity",
    })
    started = time.perf_counter()
    received = 0
    try:
        with cast(HTTPResponse, urlopen(request, timeout=_SOCKET_TIMEOUT)) as response:
            # 正文采样从响应就绪开始；最终评分包含连接和响应头等待。
            sampling = time.perf_counter()
            while received < _SAMPLE_BYTES and time.perf_counter() - sampling < _SAMPLE_SECONDS:
                # read1只做一次底层读取，使慢速流能在每次收到数据后检查采样时间。
                chunk = response.read1(min(64 * 1024, _SAMPLE_BYTES - received))
                if not chunk:
                    break
                received += len(chunk)
    except (OSError, HTTPException):
        return -1.0
    return received / (time.perf_counter() - started)


def rank_python_indexes() -> list[PythonIndex]:
    """并行采样固定来源，按吞吐率排序并将失败来源留作最后候选。"""
    with ThreadPoolExecutor(max_workers=len(PYTHON_INDEXES)) as workers:
        speeds = list(workers.map(_sample_download, (index.wheel_base_url + PIP_WHEEL_PATH for index in PYTHON_INDEXES)))
    ranked = sorted(zip(speeds, PYTHON_INDEXES), key=lambda item: item[0], reverse=True)
    return [index for _, index in ranked]


def rank_npm_registries() -> list[str]:
    """采样固定版本BL包，按当前吞吐率排列两个npm来源。"""
    package = f"bailian-cli/-/bailian-cli-{BAILIAN_VERSION}.tgz"
    with ThreadPoolExecutor(max_workers=len(NPM_REGISTRIES)) as workers:
        speeds = list(workers.map(_sample_download, (registry + package for registry in NPM_REGISTRIES)))
    return [registry for _, registry in sorted(zip(speeds, NPM_REGISTRIES), key=lambda item: item[0], reverse=True)]


def run_installer(
    runtime: Runtime, argv: list[str], log: TextIO, *,
    stdout_file: TextIO | None = None, encoding: str = "utf-8",
) -> int:
    """执行安装命令，逐行保存并显示进度，结束或中断后回收子进程。"""
    try:
        process = subprocess.Popen(
            argv, cwd=runtime.workspace, env=child_environment(runtime),
            stdin=subprocess.DEVNULL, stdout=stdout_file if stdout_file is not None else subprocess.PIPE,
            stderr=subprocess.PIPE if stdout_file is not None else subprocess.STDOUT,
            text=True, encoding=encoding, errors="replace", bufsize=1, shell=False,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
        )
    except OSError as exc:
        raise SetupError(f"无法启动子进程：{type(exc).__name__}") from exc
    output = cast(TextIO, process.stderr if stdout_file is not None else process.stdout)
    try:
        for line in output:
            log.write(line)
            log.flush()
            sys.stderr.write(line)
            sys.stderr.flush()
        return process.wait()
    finally:
        try:
            stop_process_tree(process)
        finally:
            output.close()
