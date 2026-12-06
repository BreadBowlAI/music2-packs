#!/bin/bash
# Everything from the recordings: stage, assemble + publish locally + get, render and measure.
set -euo pipefail
rm -rf stage
JOBS=20 nice -n 10 venv/bin/python -I tools/build.py stage src/vsco stage > build/stage.log 2>&1
tools/publish-local.sh > build/publish.log 2>&1
tools/render-all.sh > build/render-all.log 2>&1
echo done
