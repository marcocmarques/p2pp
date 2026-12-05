#!/bin/sh
# PrusaSlicer post-processing entry point on macOS. Run directly (not via `open -a`)
# so P2PP still sees PrusaSlicer's SLIC3R_PP_OUTPUT_NAME / SLIC3R_PP_HOST environment.
DIRECTORY=$(cd "$(dirname "$0")" && pwd)
exec "$DIRECTORY/.venv/bin/python" "$DIRECTORY/P2PP.py" "$@"
