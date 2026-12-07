<!--
SPDX-FileCopyrightText: 2026 Kaio Cunha
SPDX-License-Identifier: MIT-0
-->

# tifo-template-python

A Python 3.14 HTTP service starter for Tifo. Use GitHub's **Use this template** to copy the starter into a new repository.

## Run locally

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) 0.13.13, then run:

```sh
uv sync --locked
uv run --locked python -m tifo_service
```

From a second terminal, run `curl --fail http://localhost:8080/healthz`. The response is `ok` followed by a newline. Use `PORT=9000 uv run --locked python -m tifo_service` to change the port. The server logs lifecycle events as JSON and handles SIGINT and SIGTERM.

## Run the checks

```sh
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked mypy src tests
uv run --locked pytest
```

## Build and run the container

```sh
docker build -t tifo-template-python .
docker run --rm -p 127.0.0.1:8080:8080 tifo-template-python
```

Run `bash scripts/smoke-container.sh` to check the image on a custom port and verify graceful shutdown.

## Add a route

Add a FastAPI route to `src/tifo_service/app.py` and a test in `tests/`. Set `openapi_url="/openapi.json"` on the app to enable the OpenAPI schema and interactive documentation.

## License

The starter files use [MIT-0](LICENSES/MIT-0.txt). Choose a license for the code you add.
