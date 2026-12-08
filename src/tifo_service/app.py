# SPDX-FileCopyrightText: 2026 Kaio Cunha
# SPDX-License-Identifier: MIT-0

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import PlainTextResponse


class Readiness:
    """Tells the readiness probe whether the service accepts traffic."""

    def __init__(self) -> None:
        self.ready = False

    def announce(self) -> None:
        self.ready = True

    def withdraw(self) -> None:
        self.ready = False


readiness = Readiness()


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    readiness.announce()
    try:
        yield
    finally:
        readiness.withdraw()


app = FastAPI(openapi_url=None, redirect_slashes=False, lifespan=lifespan)


@app.head("/healthz", response_class=PlainTextResponse, include_in_schema=False)
@app.get("/healthz", response_class=PlainTextResponse)
async def health() -> str:
    return "ok\n"


@app.head("/readyz", response_class=PlainTextResponse, include_in_schema=False)
@app.get("/readyz", response_class=PlainTextResponse)
async def ready() -> PlainTextResponse:
    headers = {"Cache-Control": "no-store"}
    if readiness.ready:
        return PlainTextResponse("ok\n", headers=headers)
    return PlainTextResponse("not ready\n", status_code=503, headers=headers)
