#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
here=v2/cad/original
work=v2/.work/original
out=v2/reports/original
mkdir -p "$work" "$out"
env PYTHONPATH="v2/.work/mesh-tools:${PYTHONPATH:-}" .venv/bin/python "$here/playback.py"
clang++ -std=c++17 -O2 -fobjc-arc -framework Foundation -framework Metal "$here/studio.mm" -o "$work/studio"
cat > "$work/chapters.txt" <<'CHAPTERS'
;FFMETADATA1
title=Dizzy • Walking, dancing and waving
[CHAPTER]
TIMEBASE=1/1000
START=0
END=22200
title=Walking
[CHAPTER]
TIMEBASE=1/1000
START=22200
END=25800
title=Dance • Sway
[CHAPTER]
TIMEBASE=1/1000
START=25800
END=29400
title=Dance • Heel tap
[CHAPTER]
TIMEBASE=1/1000
START=29400
END=33600
title=Dance • Bounce
[CHAPTER]
TIMEBASE=1/1000
START=33600
END=42800
title=Head-height wave
CHAPTERS
"$work/studio" "$here/studio.metal" "$work" portraits 1280 1280 |
  ffmpeg -loglevel error -y -f rawvideo -pixel_format bgra -video_size 1280x1280 -i - "$work/pose%d.png"
cp "$work/pose1.png" "$out/Front.png"
cp "$work/pose2.png" "$out/Standing.png"
cp "$work/pose3.png" "$out/Wave.png"
"$work/studio" "$here/studio.metal" "$work" motion 1728 1080 |
  ffmpeg -loglevel error -progress "$work/encoding.log" -y -f rawvideo -pixel_format bgra -video_size 1728x1080 -framerate 30 -i - \
  -i "$work/chapters.txt" -map 0:v -map_metadata 1 -map_chapters 1 -c:v libx264 -threads 4 -preset fast -crf 16 \
  -pix_fmt yuv420p -force_key_frames chapters -movflags +faststart "$out/Dizzy.mp4"
