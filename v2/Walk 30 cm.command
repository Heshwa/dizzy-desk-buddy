#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export DIZZY_STOP_ONLY=1
exec "./Play M2 Webots.command"
