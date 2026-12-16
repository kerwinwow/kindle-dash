#!/usr/bin/env sh
# Download the latest dashboard PNG to "$1" and stamp battery level on it via eips after display.
"$(dirname "$0")/../xh" -d -q -o "$1" get "https://raw.githubusercontent.com/kerwinwow/kindle-dash/output/dashboard.png"
