#!/usr/bin/env bash
# Render the cue-board demo and mux the existing music bed.
set -euo pipefail
cd "$(dirname "$0")"
./.mamba/envs/.menv/bin/manim demo_scene.py CueDemo --disable_caching
VIDEO="media/videos/demo_scene/1080p30/CueDemo.mp4"
FADE=1.0 ./build_audio.sh "$VIDEO" "media/audios/Kevin-MacLeod-Investigations(chosic.com).mp3"
echo "Output: media/videos/demo_scene/1080p30/CueDemo-music.mp4"
