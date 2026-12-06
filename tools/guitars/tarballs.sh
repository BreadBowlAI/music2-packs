#!/bin/bash
# Check each pack folder, write its listing (m2 pack build) and make <pack>-0.1.0.tar.gz in the work folder.
set -e
. /home/jerry/m2-runs/instruments/world/env.sh
W=/home/jerry/m2-runs/instruments/world
cd $W
for d in packs/classic-keys packs/world packs/orchestral-extras packs/acoustic-guitars grand-piano; do
  n=$(basename $d)
  m2 pack check $d
  m2 pack build $d | tail -1
  tar czf $W/$n-0.1.0.tar.gz -C $(dirname $d) $n
  ls -la $W/$n-0.1.0.tar.gz
done
