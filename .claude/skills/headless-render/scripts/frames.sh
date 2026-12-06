#!/usr/bin/env bash
# Capture an HTML animation frame by frame and encode an MP4 (H.264, yuv420p, faststart).
# The page must render a deterministic frame for ?t=<seconds> (pause all animation,
# then seek: CSS -> el.getAnimations().forEach(a=>{a.pause();a.currentTime=t*1000}),
# JS/canvas -> draw(t)). Frames are rendered in parallel, each in its own Chrome profile.
#
# usage: frames.sh <page.html> <out.mp4> <width> <height> <seconds> [fps=30] [jobs=4]
set -euo pipefail
page="$(realpath "$1")"; out="$(realpath -m "$2")"; w="$3"; h="$4"; secs="$5"; fps="${6:-30}"; jobs="${7:-4}"
work="$(mktemp -d "${TMPDIR:-/tmp}/hf-XXXXXX")"; trap 'rm -rf "$work"' EXIT
n=$(node -e "console.log(Math.round($secs*$fps))")
export page w h fps work
seq 0 $((n-1)) | xargs -P "$jobs" -I{} bash -c '
  i={}; t=$(node -e "console.log(($i/$fps).toFixed(4))")
  google-chrome --headless=new --no-sandbox --disable-gpu --hide-scrollbars --user-data-dir="$work/p$i" \
    --use-angle=swiftshader --enable-unsafe-swiftshader --virtual-time-budget=3000 \
    --window-size="$w,$h" --screenshot="$work/f$(printf %05d $i).png" "file://$page?t=$t" >/dev/null 2>&1
  rm -rf "$work/p$i"'
ffmpeg -loglevel error -y -framerate "$fps" -i "$work/f%05d.png" -c:v libx264 -pix_fmt yuv420p -crf 18 -movflags +faststart "$out"
ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,pix_fmt,width,height,nb_frames -of csv=p=0 "$out"
