#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
command -v blender >/dev/null
command -v ffmpeg >/dev/null
mkdir -p out/frames
export XDG_CACHE_HOME="${XDG_CACHE_HOME:-/tmp/python-video-cache}"
VIDEO_FRAMES=out/frames blender -b --factory-startup -t 4 --python park.py
python3 encode.py
python3 validate.py
