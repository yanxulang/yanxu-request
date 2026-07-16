#!/usr/bin/env python3
"""Run deterministic loopback HTTP boundary tests for YanFang."""

from __future__ import annotations

import argparse
import json
import socket
import ssl
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from socketserver import TCPServer
from urllib.parse import parse_qs, urlsplit


SUCCESS_MARKER = "言访真实网络验证通过"


class FixtureHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, format: str, *args: object) -> None:
        return

    def _read_body(self) -> bytes:
        length = int(self.headers.get("Content-Length", "0"))
        return self.rfile.read(length)

    def _send(
        self,
        status: int,
        body: bytes = b"",
        *,
        content_type: str = "text/plain; charset=utf-8",
        headers: dict[str, str] | None = None,
    ) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        for name, value in (headers or {}).items():
            self.send_header(name, value)
        self.end_headers()
        if self.command != "HEAD" and body:
            try:
                self.wfile.write(body)
            except (BrokenPipeError, ConnectionResetError):
                pass

    def do_POST(self) -> None:
        parsed = urlsplit(self.path)
        body = self._read_body()
        if parsed.path == "/echo":
            payload = {
                "方法": self.command,
                "路径": parsed.path,
                "查询": parse_qs(parsed.query, keep_blank_values=True),
                "首部": {name.lower(): value for name, value in self.headers.items()},
                "正文": body.decode("utf-8"),
            }
            encoded = json.dumps(
                payload, ensure_ascii=False, separators=(",", ":")
            ).encode("utf-8")
            self._send(200, encoded, content_type="application/json; charset=utf-8")
            return
        if parsed.path == "/yanju":
            self._send(
                200,
                body,
                content_type="application/vnd.yanxu.yanju; version=1; charset=utf-8",
            )
            return
        self._send(404, b"not found")

    def do_GET(self) -> None:
        path = urlsplit(self.path).path
        if path == "/redirect":
            self._send(302, headers={"Location": "/final"})
            return
        if path == "/final":
            self._send(200, b"redirected")
            return
        if path == "/status":
            self._send(404, b"missing")
            return
        if path == "/slow":
            time.sleep(0.25)
            self._send(200, b"late")
            return
        if path == "/large":
            self._send(200, b"x" * 4096)
            return
        if path == "/disconnect":
            try:
                self.connection.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
            self.connection.close()
            return
        if path == "/tls":
            self._send(200, b"trusted only with a test certificate")
            return
        self._send(404, b"not found")

    def do_HEAD(self) -> None:
        if urlsplit(self.path).path == "/head":
            self._send(204)
            return
        self._send(404)

    def do_OPTIONS(self) -> None:
        if urlsplit(self.path).path == "/options":
            self._send(204, headers={"Allow": "GET, POST, HEAD, OPTIONS"})
            return
        self._send(404)


class LoopbackHTTPServer(ThreadingHTTPServer):
    daemon_threads = True

    def server_bind(self) -> None:
        TCPServer.server_bind(self)
        host, port = self.server_address
        self.server_name = host
        self.server_port = port

    def handle_error(self, request: object, client_address: object) -> None:
        return


def start_server(*, tls: bool, certificate_dir: Path | None = None) -> tuple[
    LoopbackHTTPServer, threading.Thread
]:
    server = LoopbackHTTPServer(("127.0.0.1", 0), FixtureHandler)
    if tls:
        if certificate_dir is None:
            raise ValueError("TLS fixture requires a certificate directory")
        key = certificate_dir / "test-key.pem"
        certificate = certificate_dir / "test-certificate.pem"
        subprocess.run(
            [
                "openssl",
                "req",
                "-x509",
                "-newkey",
                "rsa:2048",
                "-nodes",
                "-keyout",
                str(key),
                "-out",
                str(certificate),
                "-days",
                "1",
                "-subj",
                "/CN=127.0.0.1",
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True,
        )
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(certificate, key)
        server.socket = context.wrap_socket(server.socket, server_side=True)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, thread


def stop_server(server: LoopbackHTTPServer, thread: threading.Thread) -> None:
    server.shutdown()
    server.server_close()
    thread.join(timeout=5)


def run_fixture(yanxu: Path, backend: str) -> None:
    repository = Path(__file__).resolve().parents[1]
    fixture = repository / "integration" / "真实网络.yx"
    with tempfile.TemporaryDirectory(prefix="yanfang-tls-") as temporary:
        server, thread = start_server(tls=False)
        tls_server, tls_thread = start_server(
            tls=True, certificate_dir=Path(temporary)
        )
        host, port = server.server_address
        tls_host, tls_port = tls_server.server_address
        base = f"http://{host}:{port}"
        tls_base = f"https://{tls_host}:{tls_port}/tls"
        command = [str(yanxu)]
        if backend == "vm":
            command.append("字节")
        command.extend([str(fixture), "--", base, tls_base])
        try:
            completed = subprocess.run(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                timeout=30,
                check=False,
            )
        finally:
            stop_server(server, thread)
            stop_server(tls_server, tls_thread)
    if completed.returncode != 0:
        raise RuntimeError(
            f"fixture exited with {completed.returncode}\n"
            f"stdout:\n{completed.stdout}\nstderr:\n{completed.stderr}"
        )
    if completed.stdout.strip() != SUCCESS_MARKER:
        raise RuntimeError(
            f"unexpected fixture output: {completed.stdout!r}; "
            f"stderr: {completed.stderr!r}"
        )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--yanxu", type=Path, required=True)
    parser.add_argument("--backend", choices=("tree", "vm"), required=True)
    arguments = parser.parse_args()
    run_fixture(arguments.yanxu.resolve(), arguments.backend)
    print(f"{SUCCESS_MARKER}（{arguments.backend}）")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print(error, file=sys.stderr)
        raise
