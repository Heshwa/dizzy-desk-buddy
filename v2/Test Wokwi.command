#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export PATH="/opt/homebrew/bin:$PATH"
.venv/bin/python v2/tools/verify-wokwi.py
read -r -p "Press Return to close."
