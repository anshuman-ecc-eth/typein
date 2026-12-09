#!/usr/bin/env bash
# Render the terminal type-in scene. Usage: ./render.sh [ql|qm|qh|qk]
set -euo pipefail
cd "$(dirname "$0")"
QUALITY="${1:-qh}"
./.mamba/envs/.menv/bin/manim "-$QUALITY" typein_scene.py TypeIn
echo "Output: media/videos/typein_scene/"
