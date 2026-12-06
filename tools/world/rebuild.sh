#!/bin/bash
# Rebuild every instrument of the three VCSL packs, 10 at a time.
. /home/jerry/m2-runs/instruments/world/env.sh
cd /home/jerry/m2-runs/instruments/world
jobs=()
for sp in specs_keys specs_world specs_orch; do
  for id in $(venv/bin/python -I -c "import sys; sys.path.insert(0,'tools'); from build import load; print(' '.join(s['id'] for s in load('tools/$sp.py').INSTRUMENTS))"); do
    jobs+=("$sp $id")
  done
done
printf '%s\n' "${jobs[@]}" | xargs -P 10 -L 1 sh -c 'venv/bin/python -I tools/build.py tools/$0.py $1 > stage-$1.log 2>&1 || echo "FAILED $1"'
echo rebuilt ${#jobs[@]}
