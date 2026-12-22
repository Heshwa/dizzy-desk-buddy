#!/bin/bash
set -eu
cd "$(dirname "$0")"
export PATH="/opt/homebrew/bin:/opt/homebrew/sbin:$PATH"
url=http://127.0.0.1:8875/studio
ready() { curl -fsSI --max-time 2 "$url" >/dev/null 2>&1; }
if ready; then
    open "$url"
    exit 0
fi
if nc -z 127.0.0.1 8875; then
    echo "Port 8875 is busy. Opening the offline player."
    open reports/M2/Dizzy-Studio.html
    exit 0
fi
(
    for attempt in {1..60}; do
        if ready; then open "$url"; exit 0; fi
        sleep .25
    done
    open reports/M2/Dizzy-Studio.html
) &
exec ./tools/start-demo.sh "$@"
