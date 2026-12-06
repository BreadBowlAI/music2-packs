#!/bin/bash
# Check each changed pack, write its listing (m2 pack build), make inst2/packs/<pack>-0.1.0.tar.gz (the pack's
# folder inside, as the first round's were), and prove the archive holds the very files listed: unpacked into a
# scratch folder, its listing's hash must be the one the scratch registry lists.
set -euo pipefail
W=/home/jerry/m2-runs/instruments/inst2/mallets
WORK=$W . /home/jerry/m2-runs/instruments/inst2/env.sh
PK=/home/jerry/m2-runs/instruments/inst2/packs
for p in mallets orchestral-percussion woodwinds; do
  m2 pack check $PK/$p
  h=$(m2 pack build $PK/$p | grep -o 'sha256:[0-9a-f]*')
  tar czf $PK/$p-0.1.0.tar.gz -C $PK $p
  rm -rf $W/build/untar && mkdir -p $W/build/untar && tar xzf $PK/$p-0.1.0.tar.gz -C $W/build/untar
  h2=$(m2 pack build $W/build/untar/$p | grep -o 'sha256:[0-9a-f]*')
  listed=$(grep -o 'sha256:[0-9a-f]*' $W/registry/packs/@m2/$p.toml | head -1)
  echo "$p-0.1.0.tar.gz $(stat -c %s $PK/$p-0.1.0.tar.gz) bytes; listing $h, unpacked $h2, registry $listed"
  [ "$h" = "$h2" ] && [ "$h" = "$listed" ] || { echo "MISMATCH for $p"; exit 1; }
done
rm -rf $W/build/untar
