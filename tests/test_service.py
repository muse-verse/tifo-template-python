# SPDX-FileCopyrightText: 2026 Kaio Cunha
# SPDX-License-Identifier: MIT-0

import signal

import pytest
import uvicorn
from fastapi.testclient import TestClient

from tifo_service.__main__ import DrainingServer, read_port
from tifo_service.app import app, readiness


def test_health() -> None:
    with TestClient(app) as client:
        response = client.get("/healthz")
        assert response.status_code == 200
        assert response.content == b"ok\n"
        assert response.headers["content-type"] == "text/plain; charset=utf-8"
        head = client.head("/healthz")
        assert head.status_code == 200
        assert head.content == b""
        assert client.post("/healthz").status_code == 405
        assert client.get("/missing").status_code == 404
        assert client.get("/openapi.json").status_code == 404


def test_ready_after_startup() -> None:
    with TestClient(app) as client:
        response = client.get("/readyz")
        assert response.status_code == 200
        assert response.content == b"ok\n"
        assert response.headers["content-type"] == "text/plain; charset=utf-8"
        assert response.headers["cache-control"] == "no-store"
        head = client.head("/readyz")
        assert head.status_code == 200
        assert head.content == b""
        assert client.post("/readyz").status_code == 405


def test_not_ready_while_draining() -> None:
    with TestClient(app) as client:
        readiness.withdraw()
        response = client.get("/readyz")
        assert response.status_code == 503
        assert response.content == b"not ready\n"
        assert response.headers["cache-control"] == "no-store"
        assert client.get("/healthz").status_code == 200
    assert not readiness.ready


def test_not_ready_before_startup() -> None:
    readiness.withdraw()
    client = TestClient(app)
    assert client.get("/readyz").status_code == 503


@pytest.mark.parametrize("stop_signal", [signal.SIGINT, signal.SIGTERM])
def test_stop_signal_withdraws_readiness(stop_signal: signal.Signals) -> None:
    with TestClient(app):
        server = DrainingServer(uvicorn.Config(app))
        assert readiness.ready
        server.handle_exit(stop_signal, None)
        assert not readiness.ready
        assert server.should_exit


@pytest.mark.parametrize(
    ("value", "expected"), [(None, 8080), ("", 8080), ("1", 1), ("65535", 65535)]
)
def test_port(value: str | None, expected: int) -> None:
    assert read_port(value) == expected


@pytest.mark.parametrize("value", ["0", "65536", "x", "+1", " 80", "１２", "1" * 5000])
def test_invalid_port(value: str) -> None:
    with pytest.raises(ValueError, match="PORT must"):
        read_port(value)
