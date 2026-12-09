#!/usr/bin/env bash
# Assemble the "All Aboard the Anti-Hype Train" type-in video, piece by piece.
#
#   ./render_faith.sh          # render missing type-in pieces, concat, add music
#   ./render_faith.sh --concat # skip the Manim step (pieces already rendered)
#
# Pieces, in order:
#   intro_noise | FaithA | coffee | FaithB | salesman | FaithC
#   salesman_rag | FaithD | image1..7 | FaithE | faith_fire_text
#
# Each type-in piece is its own Manim scene (own partial_movie_cache), so a text
# edit only rebuilds the piece it lands in.  All pieces end on a whole pulse of
# the 182 BPM grid (0.32967 s), which is the RetroFuture-Clean bed's measured
# pulse.  The closing fire card is reused untouched: nothing cuts after it, so
# it does not need to sit on the grid.
set -euo pipefail
cd "$(dirname "$0")"

MANIM=./.mamba/envs/.menv/bin/manim
SCENE=media/videos/faith_scene/1080p30
PIECES=media/videos/faith_pieces
FIT=$PIECES/fit
OUT=media/videos/faith
MASTER="$OUT/FaithInABox.mp4"
TRACK="media/audios/RetroFuture-Clean(chosic.com).mp3"
FPS=30

# 105 pulses of images over seven stills: 15 pulses is 148.35 frames, so the
# per-clip frame counts alternate to keep the block on the grid (148,149,148,
# 15 beats at 182 BPM is 4.95 s = 148.35 frames, so five clips round down and
# two round up, keeping the block within half a frame.
IMG_FRAMES=(0 148 149 148 148 149 148 148)

mkdir -p "$OUT" "$PIECES" "$FIT"

if [[ "${1:-}" != "--concat" ]]; then
  # per-segment stamps: editing one block of script_faith.txt rebuilds only the
  # piece it lands in, instead of all five (the file's mtime covers the rest)
  SCENES=(FaithA FaithB FaithC FaithD FaithE)
  mapfile -t STAMPS < <(./.mamba/envs/.menv/bin/python - <<'PY'
import hashlib
import faith_scene as F
for n in ("FaithA", "FaithB", "FaithC", "FaithD", "FaithE"):
    print(hashlib.sha1(F.piece_key(n).encode()).hexdigest()[:12])
PY
  )
  for i in "${!SCENES[@]}"; do
    s=${SCENES[$i]}
    stamp="$SCENE/.$s.stamp"
    if [[ -f "$SCENE/$s.mp4" && "$SCENE/$s.mp4" -nt faith_scene.py \
          && -f "$stamp" && "$(cat "$stamp")" == "${STAMPS[$i]}" ]]; then
      echo "keep    $s"
    else
      echo "render  $s"
      "$MANIM" faith_scene.py "$s" 2>&1 | tail -2
      echo "${STAMPS[$i]}" > "$stamp"
    fi
  done

  for n in 1 2 3 4 5 6 7; do
    F=${IMG_FRAMES[$n]}
    LAST=$((F - 1))
    FADE_ST=$(awk "BEGIN{printf \"%.4f\", ($F-4)/$FPS}")
    echo "render  image$n ($F frames)"
    # fit inside 1764x992 and pad on black, so the zoom to 1.088 ends exactly at
    # full frame and never crops the widest still; brief fades at both ends
    ffmpeg -y -loglevel error -loop 1 -i "media/images/$n.png" \
      -vf "scale=1764:992:force_original_aspect_ratio=decrease,format=rgb24,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=black,zoompan=z='1+0.088*on/$LAST':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=$F:s=1920x1080:fps=$FPS,fade=t=in:st=0:d=0.13,fade=t=out:st=$FADE_ST:d=0.13" \
      -frames:v "$F" -an -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p \
      -movflags +faststart "$PIECES/image$n.mp4"
  done
fi

# path|tempo.  Everything sits on the 182 BPM grid; the tempo field is kept so a
# piece can be cut on a different grid if a future bed needs it.
PIECE_LIST=(
  "media/ascii/intro_noise.mp4|182"
  "$SCENE/FaithA.mp4|182"
  "media/ascii/coffee.mp4|182"
  "$SCENE/FaithB.mp4|182"
  "media/ascii/salesman.mp4|182"
  "$SCENE/FaithC.mp4|182"
  "media/ascii/salesman_rag.mp4|182"
  "$SCENE/FaithD.mp4|182"
  "$PIECES/image1.mp4|182" "$PIECES/image2.mp4|182" "$PIECES/image3.mp4|182"
  "$PIECES/image4.mp4|182" "$PIECES/image5.mp4|182" "$PIECES/image6.mp4|182"
  "$PIECES/image7.mp4|182"
  "$SCENE/FaithE.mp4|182"
  "media/ascii/faith_fire_text.mp4|0"
)

# --- exact frame budget ------------------------------------------------------
# Manim advances its clock one animation frame at a time, so each piece lands
# within half a frame of its pulse count, and those halves pass into the next
# piece's start.  Snap every piece so the cumulative ideal time telescopes:
# a piece is fitted to round(ideal_up_to_here * fps) - round(ideal_before * fps),
# where ideal advances by whole beats at that piece's own tempo.
# A tempo of 0 marks the closing fire: the tail, reused at its own length.
cum=0
LIST=$(mktemp)
trap 'rm -f "$LIST"' EXIT
n=0
for spec in "${PIECE_LIST[@]}"; do
  f="${spec%|*}"
  bpm="${spec#*|}"
  [[ -f "$f" ]] || { echo "missing piece: $f" >&2; exit 1; }
  n=$((n + 1))
  last=${#PIECE_LIST[@]}
  cur=$(ffprobe -v error -show_entries stream=nb_frames -of csv=p=0 "$f")
  src="$f"
  if [[ "$n" -lt "$last" ]]; then
    read -r cum want <<< "$(awk -v cur="$cur" -v bpm="$bpm" -v cum="$cum" -v fps="$FPS" 'BEGIN{
      beat = 60.0 / bpm
      pulses = sprintf("%.0f", cur / (fps * beat))
      before = cum
      cum = before + pulses * beat
      a = sprintf("%.0f", cum * fps); b = sprintf("%.0f", before * fps)
      print cum, a - b }')"
    if [[ "$want" != "$cur" ]]; then
      fitted="$FIT/$(printf '%02d' "$n").mp4"
      if [[ "$cur" -gt "$want" ]]; then
        vf="trim=end_frame=$want,setpts=PTS-STARTPTS"
      else
        extra=$(awk "BEGIN{printf \"%.4f\", ($want-$cur)/$FPS}")
        vf="tpad=stop_mode=clone:stop_duration=$extra"
      fi
      echo "fit     $(basename "$f") $cur -> $want frames"
      ffmpeg -y -loglevel error -i "$f" -vf "$vf" -frames:v "$want" \
        -an -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p "$fitted"
      src="$fitted"
    fi
  fi
  echo "file '$(cd "$(dirname "$src")" && pwd)/$(basename "$src")'" >> "$LIST"
done

echo "concat"
# copy if the streams match; fall back to one re-encode if they do not
if ! ffmpeg -y -loglevel error -f concat -safe 0 -i "$LIST" -c copy "$MASTER" 2>/dev/null; then
  echo "  (stream mismatch, re-encoding)"
  ffmpeg -y -loglevel error -f concat -safe 0 -i "$LIST" \
    -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -an "$MASTER"
fi

DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$MASTER")
FRAMES=$(ffprobe -v error -show_entries stream=nb_frames -of csv=p=0 "$MASTER")
echo "master  $MASTER  ${DUR}s  ${FRAMES} frames"

BPM=182.0 BEATS=616 PADMS=69 OVERLAP=0.65934 TRACK="$TRACK" FADE=5.0 ./build_audio.sh "$MASTER"
echo "final   ${MASTER%.mp4}-music.mp4"
