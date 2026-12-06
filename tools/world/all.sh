#!/bin/bash
# Finish, demo, prove and level-check every pack. Logs in renders/<pack>-prove.log.
. /home/jerry/m2-runs/instruments/world/env.sh
W=/home/jerry/m2-runs/instruments/world
cd $W
for P in ${PACKS:-classic-keys:specs_keys world:specs_world orchestral-extras:specs_orch hollow-body-guitars:guitars}; do
  pk=${P%%:*}; sp=tools/${P##*:}.py
  {
    venv/bin/python -I tools/pack.py $sp
    venv/bin/python -I tools/demo.py $sp
    timeout 1500 tools/prove.sh $pk
    echo "--- levels check"
    timeout 900 venv/bin/python -I tools/levels.py $sp
  } > renders/$pk-prove.log 2>&1
done
