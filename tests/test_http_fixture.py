"""验证本机合约服务避开Fetch受限端口并释放未使用的监听资源。"""

import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest.mock import Mock, patch

from tests.support import create_fetch_test_server


class FetchFixtureTests(unittest.TestCase):
    def test_skips_blocked_ports_and_keeps_selected_server_open(self) -> None:
        """验证跳过连续受限端口，关闭弃用服务并保留可用服务。"""
        blocked = [Mock(spec=ThreadingHTTPServer, server_port=port) for port in (6000, 10080)]
        usable = Mock(spec=ThreadingHTTPServer, server_port=46218)
        with patch("tests.support.ThreadingHTTPServer", side_effect=[*blocked, usable]) as create:
            selected = create_fetch_test_server(BaseHTTPRequestHandler)
        self.assertIs(selected, usable)
        self.assertEqual(create.call_count, 3)
        for server in blocked:
            server.server_close.assert_called_once()
        usable.server_close.assert_not_called()

    def test_bind_failure_releases_rejected_server_and_propagates(self) -> None:
        """验证实际绑定错误直接返回，已弃用的服务同时关闭。"""
        blocked = Mock(spec=ThreadingHTTPServer, server_port=6000)
        error = PermissionError("synthetic bind refusal")
        with patch("tests.support.ThreadingHTTPServer", side_effect=[blocked, error]) as create:
            with self.assertRaises(PermissionError) as caught:
                create_fetch_test_server(BaseHTTPRequestHandler)
        self.assertIs(caught.exception, error)
        self.assertEqual(create.call_count, 2)
        blocked.server_close.assert_called_once()
