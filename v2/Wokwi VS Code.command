#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export PATH="/opt/homebrew/bin:$PATH"
export WOKWI_CLI="${WOKWI_CLI:-$PWD/.work/wokwi-cli}"
code="/Applications/Visual Studio Code.app/Contents/Resources/app/bin/code"
work="$PWD/.work/m5"
mkdir -p "$work"
if [[ ! -s hardware/wokwi/build/dizzy-v2-wokwi.bin || ! -s hardware/wokwi/body.chip.wasm || ! -s hardware/wokwi/ds3231.chip.wasm || ! -s hardware/wokwi/pca9685.chip.wasm ]]; then
    bash tools/build-wokwi.sh
fi
profile=(--user-data-dir "$work/profile" --extensions-dir "$work/extensions")
if ! compgen -G "$work/extensions/wokwi.wokwi-vscode-*/package.json" >/dev/null; then
    "$code" "${profile[@]}" --install-extension wokwi.wokwi-vscode
fi
echo "In VS Code, press Shift-Command-P and choose Wokwi: Start Simulator."
echo "For first-use activation choose Wokwi: Request a New License."
exec "$code" "${profile[@]}" --new-window "$PWD/hardware/wokwi" "$PWD/hardware/wokwi/diagram.json"
