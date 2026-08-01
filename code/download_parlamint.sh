#!/bin/bash
# Download ParlaMint 5.0 plain-text corpora, priority order
BASE="https://www.clarin.si/repository/xmlui/bitstream/handle/11356/2004"
DEST=~/ALL_PARL/corpora/parlamint50
mkdir -p $DEST
declare -A SEQ=( [AT]=1 [BA]=2 [BE]=3 [BG]=4 [CZ]=5 [DK]=6 [EE]=7 [ES]=8 [ES-CT]=9 [ES-GA]=10 [ES-PV]=11 [FI]=12 [FR]=13 [GB]=14 [GR]=15 [HR]=16 [HU]=17 [IS]=18 [IT]=19 [LV]=20 [NL]=21 [NO]=22 [PL]=23 [PT]=24 [RS]=25 [SE]=26 [SI]=27 [TR]=28 [UA]=29 )
ORDER="RS UA HU PL TR GB GR HR SI CZ BG EE LV AT BE DK ES ES-CT ES-GA ES-PV FI FR IS IT NL NO PT SE BA"
for CC in $ORDER; do
  F="ParlaMint-$CC.tgz"
  :
  echo "=== $(date +%T) downloading $F"
  wget -q -c -O "$DEST/$F" "$BASE/$F?sequence=${SEQ[$CC]}" && echo "OK $F $(du -h $DEST/$F | cut -f1)" || echo "FAIL $F"
done
# also samples/scripts bundle
wget -q -c -O "$DEST/ParlaMint-5.0.tgz" "$BASE/ParlaMint-5.0.tgz?sequence=31" || \
wget -q -c -O "$DEST/ParlaMint-5.0.tgz" "$BASE/ParlaMint-5.0.tgz?sequence=30" || echo "FAIL samples"
echo "ALL DONE $(date)"
