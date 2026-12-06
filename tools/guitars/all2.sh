#!/bin/bash
# Build every instrument, finish the packs, render and level their demos, check every key, scan for clicks, make
# the tarballs and prove them through a scratch registry. Logs in logs/.   all2.sh
set -e
W=/home/jerry/m2-runs/instruments/inst2/guitars
cd $W
WORK=$W . /home/jerry/m2-runs/instruments/inst2/env.sh
PY="/home/jerry/m2-runs/instruments/world/venv/bin/python -I"
mkdir -p logs
b() { JOBS=3 nice -n 10 timeout 2400 $PY tools/rec.py tools/$1.py $2 > logs/build-$2.log 2>&1 || { echo "build $2 failed"; tail -5 logs/build-$2.log; exit 1; }; }
for i in steel-guitar nylon-guitar electric-guitar banjo ukulele; do b specs_guitars $i & done; wait
for i in bass-guitar bright-bass pick-bass upright-bass; do b specs_basses $i & done; b specs_world2 sitar & wait
b specs_guitars twelve-string-guitar
$PY tools/world_readme.py
for p in guitars basses; do $PY tools/pack2.py tools/specs_$p.py; done
for p in guitars basses world; do
  s=$p; [ $p = world ] && s=world2
  $PY tools/demo2.py tools/specs_$s.py > /dev/null
  timeout 900 tools/prove2.sh $p > logs/prove-$p.log 2>&1
  timeout 900 $PY tools/levels2.py tools/specs_$s.py > logs/levels-$p.log 2>&1
  timeout 900 tools/prove2.sh $p > logs/prove-$p.log 2>&1
done
timeout 2400 $PY tools/keycheck.py tools/specs_guitars.py > logs/keycheck-guitars.log 2>&1 &
timeout 2400 $PY tools/keycheck.py tools/specs_basses.py > logs/keycheck-basses.log 2>&1 &
timeout 2400 $PY tools/keycheck.py tools/specs_world2.py > logs/keycheck-world.log 2>&1 &
timeout 1800 nice -n 10 $PY tools/survey/clickscan.py steel-guitar nylon-guitar electric-guitar banjo ukulele bass-guitar bright-bass pick-bass upright-bass sitar > logs/clickscan.log 2>&1 &
timeout 900 $PY tools/survey/latency.py steel-guitar nylon-guitar electric-guitar banjo ukulele bass-guitar bright-bass pick-bass upright-bass sitar > logs/latency.log 2>&1 &
wait
timeout 1800 tools/tarballs2.sh > logs/tarballs.log 2>&1
timeout 3300 tools/publish-local2.sh > logs/publish-local.log 2>&1
echo done
