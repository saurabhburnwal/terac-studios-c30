#!/bin/sh
# Encode rendered frames to the deliverable MP4 (1920x1080, 30 fps, H.264, yuv420p)
cd "$(dirname "$0")" && ffmpeg -y -loglevel error -framerate 30 -i frames/f%04d.png -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -movflags +faststart ../terac-human-signal.mp4
