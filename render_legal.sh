#!/usr/bin/env bash
# Render the 16:9 legal-semantics type-in video (1920x1080, 30fps).
# Resolution/frame/font are set inside the scene file, so no quality flags.
#
#   ./render_legal.sh              # full script
#   LIMIT=5 ./render_legal.sh      # first 5 screens only (fast preview)
set -euo pipefail
cd "$(dirname "$0")"
./.mamba/envs/.menv/bin/manim legal_semantics.py LegalSemantics
echo "Output: media/videos/legal_semantics/1080p30/LegalSemantics.mp4"
