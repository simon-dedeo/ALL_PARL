#!/bin/bash
# Extract, parse, preprocess every downloaded ParlaMint corpus (skips ones already done)
cd ~/ALL_PARL
for TGZ in corpora/parlamint50/ParlaMint-*.tgz; do
  CC=$(basename $TGZ .tgz); CC=${CC#ParlaMint-}
  [ "$CC" = "5.0" ] && continue
  [ -f corpora/$CC/documents.txt ] && continue
  if [ ! -d corpora/parlamint50/ParlaMint-$CC.txt ]; then
    echo "=== extracting $CC"; tar xzf $TGZ -C corpora/parlamint50/ || { echo "EXTRACT FAIL $CC"; rm -rf corpora/parlamint50/ParlaMint-$CC.txt corpora/parlamint50/ParlaMint-$CC.TEI; continue; }
  fi
  echo "=== parsing $CC $(date +%T)"
  ./venv/bin/python code/parse_parlamint.py $CC || { echo "PARSE FAIL $CC"; continue; }
  echo "=== preprocessing $CC $(date +%T)"
  ./venv/bin/python code/preprocess.py $CC || echo "PREPROC FAIL $CC"
  # free disk: drop extracted TEI (keep txt + tgz)
  rm -rf corpora/parlamint50/ParlaMint-$CC.TEI
done
echo "PROCESS ALL DONE $(date)"
