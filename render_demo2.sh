#!/usr/bin/env bash
# Render the Demo2 cue-board essay and mux the music bed.
set -euo pipefail
cd "$(dirname "$0")"
PY="${PY:-./.mamba/envs/.menv/bin/python}"
exec "$PY" -m typein render projects/demo2 "$@"
