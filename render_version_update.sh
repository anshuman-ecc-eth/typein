#!/usr/bin/env bash
# Render "Version update (hyvmind.app, 0.22.0)":
#   ./render_version_update.sh            # prepare 30 fps clips, check, render
#   ./render_version_update.sh --concat   # skip Manim (pieces already rendered)
set -euo pipefail
cd "$(dirname "$0")"
PY="${PY:-./.mamba/envs/.menv/bin/python}"

# The recordings are 60 fps; the master grid counts frames at 30 fps.
mkdir -p media/clips30
for i in 1 2 3 4 5 6 7; do
  src="media/clips/$i.mp4"
  dst="media/clips30/$i.mp4"
  if [[ ! -f "$dst" || "$src" -nt "$dst" ]]; then
    echo "  clip    $i.mp4 -> 30 fps"
    ffmpeg -y -loglevel error -i "$src" -vf fps=30 -an \
      -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p "$dst"
  fi
done

"$PY" -m typein check projects/version-update-0220
exec "$PY" -m typein render projects/version-update-0220 "$@"
