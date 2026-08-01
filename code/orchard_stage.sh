#!/bin/bash
# Stage LDA inputs + code from akdeniz to ORCHARD (/project/community/sdedeo/ALL_PARL).
# Usage: orchard_stage.sh CC [CC ...]
export PATH=$PATH:~/google-cloud-sdk/bin
set -e
REMOTE=orchard-login-001
ZONE=us-central1-c
RBASE=/project/community/sdedeo/ALL_PARL
SSH="gcloud compute ssh $REMOTE --zone $ZONE --tunnel-through-iap --command"

$SSH "mkdir -p $RBASE/{corpora,results,logs,code}"

# code (sampler source + python)
cd ~/ALL_PARL
tar czf /tmp/allparl_code.tgz code/temporal-lda/temporal_lda.c code/temporal-lda/Makefile \
    code/ntr.py code/ntr_days.py
gcloud compute scp --zone $ZONE --tunnel-through-iap /tmp/allparl_code.tgz $REMOTE:$RBASE/
$SSH "cd $RBASE && tar xzf allparl_code.tgz && cd code/temporal-lda && make omp 2>&1 | tail -2"

for CC in "$@"; do
  echo "=== staging $CC $(date +%T)"
  D=~/ALL_PARL/corpora/$CC
  [ -s $D/documents.txt ] || { echo "SKIP $CC (no documents.txt)"; continue; }
  tar czf /tmp/stage_$CC.tgz -C ~/ALL_PARL/corpora $CC/documents.txt $CC/vocab.txt \
      $CC/metadata.txt $CC/speech_ids.txt $CC/speech_dates.txt 2>/dev/null || \
  tar czf /tmp/stage_$CC.tgz -C ~/ALL_PARL/corpora $CC/documents.txt $CC/vocab.txt \
      $CC/metadata.txt $CC/speech_ids.txt
  gcloud compute scp --zone $ZONE --tunnel-through-iap /tmp/stage_$CC.tgz $REMOTE:$RBASE/corpora/
  $SSH "cd $RBASE/corpora && tar xzf stage_$CC.tgz && rm stage_$CC.tgz && du -sh $CC"
  rm -f /tmp/stage_$CC.tgz
done
echo "STAGE DONE $(date)"
