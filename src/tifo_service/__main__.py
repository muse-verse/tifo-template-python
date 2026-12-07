# SPDX-FileCopyrightText: 2026 Kaio Cunha
# SPDX-License-Identifier: MIT-0

import json
import logging
import os
import sys

import uvicorn

PORT_ERROR = "PORT must contain only decimal digits and be between 1 and 65535"


def read_port(value: str | None) -> int:
    if not value:
        return 8080

    digits = value.lstrip("0")
    if not value.isascii() or not value.isdecimal() or not 1 <= len(digits) <= 5:
        raise ValueError(PORT_ERROR)

    port = int(digits)
    if port > 65535:
        raise ValueError(PORT_ERROR)
    return port


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        return json.dumps(
            {
                "level": record.levelname,
                "logger": record.name,
                "message": super().format(record),
            }
        )


def main() -> int:
    try:
        port = read_port(os.environ.get("PORT"))
    except ValueError as error:
        print(error, file=sys.stderr)
        return 2

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    logging.basicConfig(level=logging.INFO, handlers=[handler])

    uvicorn.run(
        "tifo_service.app:app",
        host="0.0.0.0",
        port=port,
        workers=1,
        log_config=None,
        access_log=False,
        timeout_graceful_shutdown=10,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
