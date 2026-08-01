#!/bin/bash
# Wait for staging, then submit the Slurm array job on ORCHARD.
export PATH=$PATH:~/google-cloud-sdk/bin
RBASE=/project/community/sdedeo/ALL_PARL
SSH="gcloud compute ssh orchard-login-001 --zone us-central1-c --tunnel-through-iap --command"
until grep -q "STAGE DONE" ~/ALL_PARL/logs/orchard_stage.log 2>/dev/null; do sleep 60; done
# build queue from what actually landed
$SSH "cd $RBASE && ls -d corpora/*/ | sed \"s|corpora/||;s|/||\" | while read c; do [ -s corpora/\$c/documents.txt ] && [ ! -s results/\$c/ntr.tsv.gz ] && echo \$c; done > corpora/QUEUE.txt; wc -l < corpora/QUEUE.txt; cat corpora/QUEUE.txt"
gcloud compute scp --zone us-central1-c --tunnel-through-iap ~/ALL_PARL/code/orchard_lda.sbatch orchard-login-001:$RBASE/code/
$SSH "cd $RBASE && N=\$(wc -l < corpora/QUEUE.txt); sbatch --array=0-\$((N-1))%8 code/orchard_lda.sbatch"
echo "SUBMITTED $(date)"
