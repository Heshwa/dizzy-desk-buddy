#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
./tools/build-shared.sh
world="$PWD/webots/worlds/dizzy_original.wbt"
if [[ ! -f "$world" ]]; then world="$PWD/webots/worlds/dizzy_m2.wbt"; fi
case "${1:-}" in
  --m2) world="$PWD/webots/worlds/dizzy_m2.wbt" ;;
  --show) export DIZZY_V2_SHOW=1 ;;
  --cad) world="$PWD/webots/worlds/dizzy_v2_cad.wbt" ;;
  --reference) world="$PWD/webots/worlds/dizzy_v2.wbt" ;;
esac
exec "${DIZZY_WEBOTS:-/Applications/Webots.app/Contents/MacOS/webots}" "$world"
