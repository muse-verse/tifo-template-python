<!--
SPDX-FileCopyrightText: 2026 Kaio Cunha
SPDX-License-Identifier: MIT-0
-->

# tifo-template-python

A Python 3.14 HTTP service starter for Tifo. The template is public. Your GitHub credentials need permission to create the destination repository. For an existing Python application, run Tifo from its clone with `--on-existing adopt`.

## Start a service

```sh
tifo app init --owner YOUR_ORG --name orders-api --template python --dir ./orders-api
cd orders-api
```

## Run locally

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) 0.13.13, then run:

```sh
uv sync --locked
uv run --locked python -m tifo_service
```

From a second terminal, run `curl --fail http://localhost:8080/healthz`. The response is `ok` followed by a newline. `GET /readyz` returns the same response while the service accepts traffic. It returns `503` and `not ready` from the stop signal until the server stops, so a load balancer stops sending requests before the drain. Use `PORT=9000 uv run --locked python -m tifo_service` to change the port. The server logs lifecycle events as JSON and handles SIGINT and SIGTERM.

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

## Security and releases

Run `./scripts/security repo` for secret detection and workflow checks. Run `./scripts/security image <image>` to scan a local image for fixed HIGH and CRITICAL vulnerabilities. The Security workflow runs the repository checks on each pull request and adds the image scan on `main`, every week, and on demand. Dependabot proposes weekly reviewed updates. `pyproject.toml` pins Python 3.14, so Dependabot updates the `python` image only by digest or patch.

A valid `vMAJOR.MINOR.PATCH` tag on the default branch's history triggers a release in a generated repository. It runs the checks, scans the image, and publishes the OCI artifact to GHCR with both release and commit tags, SBOM, provenance, and a digest. Publishing requires that repository's Actions token to have permission to write packages. Deployment is separate. The template repository itself does not publish images.
