#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export PATH="/opt/homebrew/bin:$PATH"
export WOKWI_CLI="${WOKWI_CLI:-$PWD/.work/wokwi-cli}"
if [[ ! -s hardware/wokwi/build/dizzy-v2-wokwi.bin || ! -s hardware/wokwi/body.chip.wasm || ! -s hardware/wokwi/ds3231.chip.wasm || ! -s hardware/wokwi/pca9685.chip.wasm ]]; then
    bash tools/build-wokwi.sh
fi
exec python3 tools/live-wokwi.py
