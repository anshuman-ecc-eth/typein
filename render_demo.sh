#!/usr/bin/env bash
# Render the short cue demo (the legacy CueDemo cut).
set -euo pipefail
cd "$(dirname "$0")"
PY="${PY:-./.mamba/envs/.menv/bin/python}"
exec "$PY" -m typein render projects/cue-demo "$@"
