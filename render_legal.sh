#!/usr/bin/env bash
# Render the legal-semantics essay, fit it to the grid and mux the music.
set -euo pipefail
cd "$(dirname "$0")"
PY="${PY:-./.mamba/envs/.menv/bin/python}"
exec "$PY" -m typein render projects/legal-semantics "$@"
