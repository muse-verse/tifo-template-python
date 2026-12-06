# SPDX-FileCopyrightText: 2026 Kaio Cunha
# SPDX-License-Identifier: MIT-0

from fastapi import FastAPI
from fastapi.responses import PlainTextResponse

app = FastAPI(openapi_url=None, redirect_slashes=False)


@app.head("/healthz", response_class=PlainTextResponse, include_in_schema=False)
@app.get("/healthz", response_class=PlainTextResponse)
async def health() -> str:
    return "ok\n"
