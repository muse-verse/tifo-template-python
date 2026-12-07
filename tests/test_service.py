# SPDX-FileCopyrightText: 2026 Kaio Cunha
# SPDX-License-Identifier: MIT-0

import pytest
from fastapi.testclient import TestClient

from tifo_service.__main__ import read_port
from tifo_service.app import app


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


@pytest.mark.parametrize(
    ("value", "expected"), [(None, 8080), ("", 8080), ("1", 1), ("65535", 65535)]
)
def test_port(value: str | None, expected: int) -> None:
    assert read_port(value) == expected


@pytest.mark.parametrize("value", ["0", "65536", "x", "+1", " 80", "１２", "1" * 5000])
def test_invalid_port(value: str) -> None:
    with pytest.raises(ValueError, match="PORT must"):
        read_port(value)
