#!/bin/bash
# Check each pack folder, write its listing (m2 pack build) and make <pack>-0.1.0.tar.gz beside it in inst2/packs.
set -e
W=/home/jerry/m2-runs/instruments/inst2/guitars
WORK=$W . /home/jerry/m2-runs/instruments/inst2/env.sh
PK=/home/jerry/m2-runs/instruments/inst2/packs
for n in ${PACKS:-guitars basses world}; do
  m2 pack check $PK/$n
  m2 pack build $PK/$n | tail -1
  rm -f $PK/$n-0.1.0.tar.gz
  tar czf $PK/$n-0.1.0.tar.gz -C $PK $n
  ls -la $PK/$n-0.1.0.tar.gz
done
