#!/usr/bin/env bash
set -euo pipefail

APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [[ "${ACDSEE_USE_PYTHON:-0}" == "1" ]]; then
    exec "$APP_DIR/run_acdsee_classic.sh" "$@"
fi

if [[ -x "$APP_DIR/dist/ACDSee-Classic/ACDSee-Classic" ]]; then
    exec "$APP_DIR/dist/ACDSee-Classic/ACDSee-Classic" "$@"
fi

exec "$APP_DIR/run_acdsee_classic.sh" "$@"
