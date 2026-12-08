# SPDX-FileCopyrightText: 2026 Kaio Cunha
# SPDX-License-Identifier: MIT-0

import json
import os
import signal
import socket
import subprocess
import sys
import time

import httpx2
import pytest


def test_invalid_port_exits_with_usage_error() -> None:
    proc = subprocess.run(
        [sys.executable, "-m", "tifo_service"],
        env={**os.environ, "PORT": "0"},
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )
    assert proc.returncode == 2
    assert "PORT must" in proc.stderr
    assert "Traceback" not in proc.stderr


def test_occupied_port_exits_with_startup_failure() -> None:
    with socket.socket() as listener:
        listener.bind(("0.0.0.0", 0))
        listener.listen()
        proc = subprocess.run(
            [sys.executable, "-m", "tifo_service"],
            env={**os.environ, "PORT": str(listener.getsockname()[1])},
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
    assert proc.returncode == 3, proc.stderr


@pytest.mark.skipif(sys.platform == "win32", reason="requires POSIX shutdown signals")
@pytest.mark.parametrize("stop_signal", [signal.SIGINT, signal.SIGTERM])
def test_process_shuts_down(stop_signal: signal.Signals) -> None:
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]

    with subprocess.Popen(
        [sys.executable, "-m", "tifo_service"],
        env={**os.environ, "PORT": str(port)},
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    ) as proc:
        try:
            deadline = time.monotonic() + 10
            with httpx2.Client(timeout=0.5, trust_env=False) as client:
                while proc.poll() is None and time.monotonic() < deadline:
                    try:
                        response = client.get(f"http://127.0.0.1:{port}/healthz")
                    except httpx2.TransportError:
                        time.sleep(0.05)
                        continue
                    assert response.status_code == 200
                    assert response.content == b"ok\n"
                    ready = client.get(f"http://127.0.0.1:{port}/readyz")
                    assert ready.status_code == 200
                    assert ready.content == b"ok\n"
                    break
                else:
                    pytest.fail("The service did not become ready")

            proc.send_signal(stop_signal)
            stdout, stderr = proc.communicate(timeout=15)
            assert proc.returncode in {0, -stop_signal, 128 + stop_signal}, stderr
            records = [json.loads(line) for line in stdout.splitlines()]
            assert any(
                "Finished server process" in record["message"] for record in records
            )
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.communicate(timeout=5)
