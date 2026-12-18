#!/bin/bash
# Record one terminal video for the setup guide. Real commands, real output, nothing staged.
#
# 1. asciinema runs the commands of <name>.cmds in its own terminal: each one is typed, then run.
# 2. Any @trajektsports.com address in the recording is replaced, so the page shows no personal detail.
# 3. agg draws the recording as a GIF. ffmpeg turns it into a small MP4 and saves the last frame as the still.
#
# Run: ./record.sh retool            (needs the retool CLI, signed in)
#      FILLOUT_API_KEY=... ./record.sh fillout
set -euo pipefail

NAME="$1"
HERE="$(cd "$(dirname "$0")" && pwd)"
WORK="$(mktemp -d)"
# wide enough for the longest command, short enough to read on a laptop
COLS=104
ROWS=30

mkdir -p "$HERE/casts" "$HERE/media"

# ! the commands run in an empty folder, so a clone or an install never lands in this repo
(cd "$WORK" && asciinema rec --overwrite -q --cols "$COLS" --rows "$ROWS" \
    -c "bash '$HERE/type_and_run.sh' '$HERE/$NAME.cmds'" "$HERE/casts/$NAME.cast")

sed -E -i '' 's/[A-Za-z0-9._%+-]+@trajektsports\.com/you@trajektsports.com/g' "$HERE/casts/$NAME.cast"

# a pause longer than 2 s (a slow download) is cut to 2 s, so the video stays short
agg --cols "$COLS" --rows "$ROWS" --font-size 16 --idle-time-limit 2 --theme monokai \
    "$HERE/casts/$NAME.cast" "$WORK/$NAME.gif" > /dev/null 2>&1

# H.264 needs even pixel sizes. 12 frames per second is enough for text.
ffmpeg -loglevel error -y -i "$WORK/$NAME.gif" -vf "fps=12,scale=trunc(iw/2)*2:trunc(ih/2)*2" \
    -c:v libx264 -crf 30 -preset veryslow -pix_fmt yuv420p -movflags +faststart "$HERE/media/$NAME.mp4"
ffmpeg -loglevel error -y -sseof -0.3 -i "$HERE/media/$NAME.mp4" -frames:v 1 -q:v 4 "$HERE/media/$NAME.jpg"

rm -rf "$WORK"
ls -la "$HERE/media/$NAME.mp4" "$HERE/media/$NAME.jpg"
