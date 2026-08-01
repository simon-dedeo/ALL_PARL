#!/bin/bash
# Move bulk data to /mnt/constantinople/simon/ALL_PARL, symlink back, restart jobs.
set -x
DEST=/mnt/constantinople/simon/ALL_PARL
cd ~/ALL_PARL
mkdir -p $DEST

# 1. stop writers that append to corpora/ (resumable by design)
pkill -f download_parlamint.sh; pkill -f download_secondary.sh
pkill -f download_global; pkill -f harvest_kokkai.py; pkill -f master_loop.sh
pkill -f process_all_parlamint.sh; pkill -f run_pipeline.sh
pkill wget
sleep 3

# 2. bulk copy (LDA may still be running - fine, it only writes at completion)
rsync -a corpora/ $DEST/corpora/
rsync -a results/ $DEST/results/

# 3. freeze any running LDA during the swap so it cannot write mid-swap
pkill -STOP -f temporal_lda_omp || true
rsync -a --delete corpora/ $DEST/corpora/
rsync -a --delete results/ $DEST/results/
mv corpora corpora.old && ln -s $DEST/corpora corpora
mv results results.old && ln -s $DEST/results results
pkill -CONT -f temporal_lda_omp || true

# 4. verify then remove originals
NC_OLD=$(find corpora.old -type f | wc -l); NC_NEW=$(find $DEST/corpora -type f | wc -l)
NR_OLD=$(find results.old -type f | wc -l); NR_NEW=$(find $DEST/results -type f | wc -l)
echo "verify corpora $NC_OLD -> $NC_NEW ; results $NR_OLD -> $NR_NEW"
if [ "$NC_NEW" -ge "$NC_OLD" ] && [ "$NR_NEW" -ge "$NR_OLD" ]; then
  rm -rf corpora.old results.old
  echo "originals removed"
else
  echo "VERIFY FAILED - keeping .old dirs"
fi
cp ~/ALL_PARL/PROVENANCE.md $DEST/PROVENANCE.md

# 5. restart everything (all resumable)
(nohup ~/ALL_PARL/code/download_parlamint.sh >> logs/download_parlamint.log 2>&1 &)
(nohup ~/ALL_PARL/code/download_secondary.sh >> logs/download_secondary.log 2>&1 &)
(nohup ~/ALL_PARL/code/download_global.sh >> logs/download_global.log 2>&1 &)
(nohup ~/ALL_PARL/code/download_global3.sh >> logs/download_global3.log 2>&1 &)
(cd ~/ALL_PARL && nohup ./venv/bin/python code/harvest_kokkai.py >> logs/harvest_kokkai.log 2>&1 &)
(nohup ~/ALL_PARL/code/master_loop.sh >> logs/master_loop.log 2>&1 &)
echo "MIGRATION DONE $(date)"
