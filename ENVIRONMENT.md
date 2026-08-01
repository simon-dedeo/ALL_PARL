# Environment

## Compute hosts
- **Local Mac** — repository, synthesis, validation, LaTeX build, and a partial,
  resumable copy of the corpus/result trees. It also ran the smaller comparative
  corpus jobs after theta transfer.
- **ORCHARD** (CMU cluster, Slurm) — primary heavy-compute workhorse. CPU jobs
  used the `preempt` partition with staging under
  `/project/community/sdedeo/ALL_PARL`; the high-replication focal grids and
  all-corpus jobs were frozen there before transfer to the Mac.
- **akdeniz.lan.cmu.edu** — 32 cores, 124 GB RAM, Ubuntu (kernel below).
  Acquisition source and light parsing only. Bulk data live on
  `/mnt/constantinople/simon/ALL_PARL/{corpora,results}` and are symlinked into
  `~/ALL_PARL/`. During the extension, every akdeniz job was niced and no more
  than four worker processes were used concurrently.

ORCHARD was reached from the Mac with authenticated `gcloud` IAP tunneling.
Large source trees were transferred directly from akdeniz to the Mac with
resumable rsync; that transfer was paused before a complete content comparison.

## Software
- Final Mac synthesis: Python 3.10.13; NumPy 2.2.5; pandas 2.2.3; SciPy
  1.15.2; statsmodels 0.14.6; Matplotlib 3.10.1; R 4.3.2; pdfTeX
  1.40.29 (TeX Live 2026/MacPorts).
- Python:
Python 3.12.3
- gcc:
gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
- host:
akdeniz
32
6.8.0-111-generic

## Python packages (akdeniz venv, pip freeze)
```
anyio==4.14.2
certifi==2026.7.22
click==8.4.2
contourpy==1.3.3
cycler==0.12.1
filelock==3.32.2
fonttools==4.63.0
fsspec==2026.7.0
fugashi==1.5.2
gensim==4.4.0
h11==0.16.0
hf-xet==1.5.2
httpcore==1.0.9
httpx==0.28.1
huggingface_hub==1.26.0
idna==3.18
kiwisolver==1.5.0
lxml==6.1.1
matplotlib==3.11.1
numpy==2.5.1
packaging==26.2
pandas==3.0.5
pillow==12.3.0
pyarrow==25.0.0
pyparsing==3.3.2
pyreadr==0.5.6
python-dateutil==2.9.0.post0
PyYAML==6.0.3
scipy==1.18.0
six==1.17.0
smart_open==8.0.1
stopwordsiso==0.7.1
tqdm==4.70.0
typing_extensions==4.16.0
unidic-lite==1.0.8
wrapt==2.3.0
```

## Topic model
`code/temporal-lda/` — clone of github.com/simon-dedeo/temporal-lda, unmodified.
Built with `make omp` (gcc -O3 -fopenmp). Collapsed Gibbs sampler for LDA with
inverse-temporal-density weighting of topic-word counts (each document weighted
1/density, normalised to mean 1), which prevents densely-sampled decades from
dominating sparse ones. Parameters used throughout: K=100, 1000 iterations,
seed 42, sigma=1.0 years, Minka hyperparameter optimisation every 25 iterations,
convergence threshold 1e-6.

## Reference implementations consulted
- `CogentMentat/FRevNCA_CuratedData` — original paper's 44,953-speech dataset,
  topic model and mixtures; used for validation.
- `CogentMentat/NTRexample_FRevNCA` — Barron's own NTR reference code; our
  `ntr.py` matches its definitions (KL in bits, base-2 logs, mean over window)
  but uses a cumulative-sum formulation that is O(nK) per window instead of O(nwK).
