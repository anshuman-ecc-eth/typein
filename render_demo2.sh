#!/usr/bin/env bash
# Render the extended Demo2 cut and mux the music bed.
set -euo pipefail
cd "$(dirname "$0")"
./.mamba/envs/.menv/bin/manim demo2_scene.py Demo2
VIDEO="media/videos/demo2_scene/1080p30/Demo2.mp4"
FADE=1.0 ./build_audio.sh "$VIDEO" "media/audios/Kevin-MacLeod-Investigations(chosic.com).mp3"
echo "Output: media/videos/demo2_scene/1080p30/Demo2-music.mp4"
