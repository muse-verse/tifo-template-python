#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 Kaio Cunha
# SPDX-License-Identifier: MIT-0

set -euo pipefail

container=$(docker run -d -e PORT=18080 -p 127.0.0.1::18080 "${1:-tifo-template-python}")
cleanup() {
    local result=$?
    if (( result != 0 )); then
        docker logs "$container" >&2 || true
    fi
    docker rm -f "$container" >/dev/null || true
}
trap cleanup EXIT

endpoint=$(docker port "$container" 18080/tcp)
deadline=$((SECONDS + 15))
until curl --fail --silent --noproxy '*' --max-time 1 --write-out '%{http_code}' \
    "http://$endpoint/healthz" | cmp -s - <(printf 'ok\n200'); do
    if (( SECONDS >= deadline )); then
        printf 'The container did not return a healthy response.\n' >&2
        exit 1
    fi
    sleep 0.25
done
printf 'Health endpoint returned HTTP 200 and the expected body.\n'
curl --fail --silent --noproxy '*' --max-time 1 --write-out '%{http_code}' \
    "http://$endpoint/readyz" | cmp -s - <(printf 'ok\n200')
printf 'Readiness endpoint returned HTTP 200 and the expected body.\n'

test "$(docker exec "$container" id -u)" = 10001
printf 'Container runs as UID 10001.\n'

docker stop --time 15 "$container" >/dev/null
exit_code=$(docker inspect --format '{{.State.ExitCode}}' "$container")
[[ "$exit_code" == 0 || "$exit_code" == 143 ]]
logs=$(docker logs "$container")
[[ "$logs" == *'Finished server process'* ]]
printf 'Container completed graceful shutdown after SIGTERM.\n'
