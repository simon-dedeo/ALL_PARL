#!/bin/bash
D=~/ALL_PARL/corpora/secondary; mkdir -p $D; cd $D
# --- ParlSpeech V2 (Harvard Dataverse, CC0): all files
curl -s "https://dataverse.harvard.edu/api/datasets/:persistentId/?persistentId=doi:10.7910/DVN/L4OAKN" \
 | python3 -c "import json,sys; d=json.load(sys.stdin); [print(f[\"dataFile\"][\"id\"], f[\"dataFile\"][\"filename\"]) for f in d[\"data\"][\"latestVersion\"][\"files\"]]" > parlspeech_files.txt
mkdir -p parlspeech
while read id fn; do
  [ -s "parlspeech/$fn" ] && continue
  echo "=== parlspeech $fn"; wget -q -c -O "parlspeech/$fn" "https://dataverse.harvard.edu/api/access/datafile/$id" && echo OK $fn
done < parlspeech_files.txt
# --- Greek Parliament 1989-2020 (Zenodo 4311577, CC BY-NC)
mkdir -p greek
curl -s "https://zenodo.org/api/records/4311577" | python3 -c "import json,sys; d=json.load(sys.stdin); [print(f[\"links\"][\"self\"], f[\"key\"]) for f in d[\"files\"]]" > greek_files.txt
while read url fn; do
  [ -s "greek/$fn" ] && continue
  echo "=== greek $fn"; wget -q -c -O "greek/$fn" "$url" && echo OK $fn
done < greek_files.txt
# --- GermaParl2 TEI XML (Zenodo 10416536, CC BY-SA)
mkdir -p germaparl
curl -s "https://zenodo.org/api/records/10416536" | python3 -c "import json,sys; d=json.load(sys.stdin); [print(f[\"links\"][\"self\"], f[\"key\"]) for f in d[\"files\"] if \"XML\" in f[\"key\"]]" > germaparl_files.txt
while read url fn; do
  [ -s "germaparl/$fn" ] && continue
  echo "=== germaparl $fn"; wget -q -c -O "germaparl/$fn" "$url" && echo OK $fn
done < germaparl_files.txt
# --- SWERIK Swedish Riksdag 1867- (GitHub release)
mkdir -p sweden_swerik
URL=$(curl -s https://api.github.com/repos/swerik-project/riksdagen-records/releases/latest | python3 -c "import json,sys; d=json.load(sys.stdin); print([a[\"browser_download_url\"] for a in d[\"assets\"] if a[\"name\"]==\"records_speeches.ndjson.gz\"][0])")
[ -s sweden_swerik/records_speeches.ndjson.gz ] || { echo "=== swerik speeches"; wget -q -c -O sweden_swerik/records_speeches.ndjson.gz "$URL" && echo OK swerik; }
# --- US Congress (Stanford, ODC-By): bound + daily
mkdir -p us_congress
for F in hein-daily.zip hein-bound.zip; do
  [ -s us_congress/$F ] && continue
  echo "=== us $F"; wget -q -c -O us_congress/$F "https://stacks.stanford.edu/file/druid:md374tz9962/$F" && echo OK $F
done
# --- siParl 4.0 Slovenia 1990-2022 (TEI)
mkdir -p siparl
for F in siParl.TEI.tgz siParl-TEI.tgz; do
  wget -q -c -O siparl/$F "https://www.clarin.si/repository/xmlui/bitstream/handle/11356/1936/$F" && [ -s siparl/$F ] && echo OK $F && break
  rm -f siparl/$F
done
echo "SECONDARY DONE $(date)"
