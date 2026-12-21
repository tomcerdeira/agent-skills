#!/bin/sh
# Start Chrome on the desktop with a debug port on 127.0.0.1:9222. Prints ready or already-running.
up() { curl -s -m 2 http://127.0.0.1:9222/json/version >/dev/null; }
if up; then echo already-running; exit 0; fi
export DISPLAY="${DISPLAY:-:0}" XAUTHORITY="${XAUTHORITY:-$HOME/.Xauthority}"
setsid nohup google-chrome --remote-debugging-port=9222 --user-data-dir="$HOME/chrome-verify-profile" \
  --password-store=basic --no-first-run --no-default-browser-check >/dev/null 2>&1 </dev/null &
for _ in $(seq 1 30); do up && { echo ready; exit 0; }; sleep 1; done
echo "chrome did not start" >&2; exit 1
