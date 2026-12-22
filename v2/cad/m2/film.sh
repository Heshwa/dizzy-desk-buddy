#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
here=v2/cad/m2
art=v2/cad/original
work=v2/.work/m2-view
out=v2/reports/M2
mkdir -p "$work" "$out"
export PYTHONPATH="v2/.work/mesh-tools:${PYTHONPATH:-}"
clang++ -std=c++17 -O2 -fobjc-arc -framework Foundation -framework Metal "$art/studio.mm" -o "$work/studio"
function render_portrait {
  "$work/studio" "$art/studio.metal" "$work" portraits 1120 1120 |
     ffmpeg -loglevel error -y -f rawvideo -pixel_format bgra -video_size 1120x1120 -i - "$work/pose%d.png"
}
.venv/bin/python "$here/view.py" --detail
render_portrait
cp "$work/pose1.png" "$out/Head.png"
cp "$work/pose2.png" "$out/Front.png"
.venv/bin/python "$here/view.py" --open
render_portrait
cp "$work/pose1.png" "$out/Service.png"
.venv/bin/python "$here/replay.py" --film
render_portrait
cp "$work/pose1.png" "$out/Standing.png"
cp "$work/pose2.png" "$out/Wave.png"
"$work/studio" "$art/studio.metal" "$work" motion 1440 900 |
  ffmpeg -loglevel error -progress "$work/encoding.log" -y -f rawvideo -pixel_format bgra -video_size 1440x900 -framerate 30 -i - \
  -i "$here/chapters.txt" -map 0:v -map_metadata 1 -map_chapters 1 -c:v libx264 -threads 4 -preset fast -crf 16 \
  -pix_fmt yuv420p -force_key_frames chapters -movflags +faststart "$out/Dizzy-M2.mp4"
