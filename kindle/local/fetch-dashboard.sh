#!/usr/bin/env sh
# Download the latest dashboard PNG to "$1".
"$(dirname "$0")/../xh" -d -q -o "$1" get "https://raw.githubusercontent.com/kerwinwow/kindle-dash/output/dashboard.png"
