#!/usr/bin/env bash
# Render "All aboard the anti-hype train":
#   ./render_faith.sh            # render missing pieces, concat, mux
#   ./render_faith.sh --concat   # skip Manim (pieces already rendered)
set -euo pipefail
cd "$(dirname "$0")"
PY="${PY:-./.mamba/envs/.menv/bin/python}"
exec "$PY" -m typein render projects/faith-in-a-box "$@"
