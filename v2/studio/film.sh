#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
mkdir -p v2/.work/m4
node v2/studio/reel.cjs
tmp=v2/.work/m4
sed 's/Webots simulation/Webots simulation and expression library/' v2/cad/m2/chapters.txt > "$tmp/chapters.txt"
start=54400
for group in Mint Pixel Starlight Status; do
    end=$((start+12800))
    if [ "$group" = Status ]; then end=102400; fi
    printf '\n[CHAPTER]\nTIMEBASE=1/1000\nSTART=%s\nEND=%s\ntitle=%s\n' "$start" "$end" "$group" >> "$tmp/chapters.txt"
    start=$end
done
ffmpeg -v error -y -i v2/reports/M2/Dizzy-M2.mp4 -i v2/reports/M2/Expressions.mp4 -i "$tmp/chapters.txt" -i "$tmp/hold.png" \
    -filter_complex '[0:v]setsar=1[motion];[motion][3:v]overlay=enable=between(t\,23\,33.55)[a];[1:v]setsar=1[b];[a][b]concat=n=2:v=1:a=0[v]' \
    -map '[v]' -map_metadata 2 -map_chapters 2 -c:v libx264 -preset fast -crf 16 -pix_fmt yuv420p -movflags +faststart v2/reports/M2/Complete.mp4
