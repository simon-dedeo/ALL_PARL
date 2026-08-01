#!/usr/bin/env python3
"""Corrected inference for era Gamma, addressing the Codex review.

Fixes four problems in the first-pass analysis:
1. CHAIRS. Era Gamma previously included chairperson speeches even though the prose
   said chairs were excluded. Here every quantity is reported both ways.
2. MECHANICAL Gamma. Because R = N - T, Gamma = 1 - beta(T|N) and a positive value
   can in principle arise from the covariance structure alone. We therefore compare
   the observed Gamma to a PERMUTATION NULL that shuffles speech order *within
   sitting day and chamber*, preserving the topic-mixture distribution, the speech
   lengths, the day composition and the era boundaries, but destroying sequential
   order. Gamma_obs - Gamma_null is the part attributable to actual sequence.
3. SEQUENCE-AWARE UNCERTAINTY. The earlier bootstrap resampled days while holding
   precomputed NTR fixed, which cannot recreate cross-day windows. Here we resample
   *contiguous blocks of speeches* and RECOMPUTE NTR on each reconstructed sequence.
4. ALL PAIRWISE CONTRASTS, not just first-vs-last era.

Usage: null_and_ci.py CC [--minlen 50] [--nperm 100] [--nboot 200] [--w 36]
"""
import argparse, csv, os, sys
import numpy as np
import pandas as pd

BASE = os.path.expanduser("~/ALL_PARL")
sys.path.insert(0, os.path.join(BASE, "code"))
from ntr import load_theta                      # noqa: E402
from era_harmonized import ERAS                 # noqa: E402


def ntr_seq(theta, w):
    """N and T for one contiguous sequence (bits)."""
    n, K = theta.shape
    logt = np.log2(theta)
    negH = np.einsum("ij,ij->i", theta, logt)
    csum = np.vstack([np.zeros((1, K)), np.cumsum(logt, axis=0)])
    N = np.full(n, np.nan)
    T = np.full(n, np.nan)
    if w < n:
        j = np.arange(w, n)
        S = csum[j] - csum[j - w]
        N[j] = negH[j] - np.einsum("ij,ij->i", theta[j], S) / w
        j = np.arange(0, n - w)
        S = csum[j + w + 1] - csum[j + 1]
        T[j] = negH[j] - np.einsum("ij,ij->i", theta[j], S) / w
    return N, T


def ntr_grouped(theta, groups, w):
    N = np.full(len(theta), np.nan)
    T = np.full(len(theta), np.nan)
    for g in np.unique(groups):
        m = np.nonzero(groups == g)[0]
        n_, t_ = ntr_seq(theta[m], w)
        N[m], T[m] = n_, t_
    return N, T


def slope(n, r, minn=300):
    m = np.isfinite(n) & np.isfinite(r)
    if m.sum() < minn:
        return np.nan
    return np.polyfit(n[m], r[m], 1)[0]


def era_gammas(N, T, era, mask=None):
    out = {}
    R = N - T
    for e in pd.unique(era[pd.notna(era)]):
        sel = (era == e)
        if mask is not None:
            sel = sel & mask
        out[e] = slope(N[sel], R[sel])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cc")
    ap.add_argument("--minlen", type=int, default=50)
    ap.add_argument("--nperm", type=int, default=100)
    ap.add_argument("--nboot", type=int, default=200)
    ap.add_argument("--w", type=int, default=36)
    ap.add_argument("--blocklen", type=int, default=720)  # 20 * w
    args = ap.parse_args()
    cc, w = args.cc, args.w
    rng = np.random.default_rng(11)

    cdir, rdir = f"{BASE}/corpora/{cc}", f"{BASE}/results/{cc}"
    lens = np.array([int(l.split(" ", 2)[1]) for l in open(f"{cdir}/documents.txt")])
    ids = np.array([l.strip() for l in open(f"{cdir}/speech_ids.txt")])
    theta = load_theta(f"{rdir}/lda/theta.txt")
    assert len(lens) == len(ids) == theta.shape[0]
    gfp = f"{cdir}/speech_groups.txt"
    groups = (np.array([l.strip() for l in open(gfp)]) if os.path.exists(gfp)
              else np.zeros(len(ids), dtype=int))

    meta = pd.read_csv(f"{cdir}/speeches.tsv.gz", sep="\t",
                       usecols=["ID", "Date", "Speaker_role"], dtype=str,
                       quoting=csv.QUOTE_NONE)
    ndup = meta["ID"].duplicated().sum()
    if ndup:
        print(f"WARNING: {ndup} duplicate speech IDs in {cc} metadata; keeping first")
        meta = meta.drop_duplicates("ID")
    meta = meta.set_index("ID").reindex(ids)
    dates = meta["Date"].fillna("").str.slice(0, 10).to_numpy()
    is_chair = (meta["Speaker_role"] == "Chairperson").to_numpy()

    keep = lens >= args.minlen
    theta, groups, dates, is_chair = theta[keep], groups[keep], dates[keep], is_chair[keep]
    # restrict to largest chamber, as elsewhere
    vals, cnts = np.unique(groups, return_counts=True)
    main_g = vals[np.argmax(cnts)]
    m = groups == main_g
    theta, groups, dates, is_chair = theta[m], groups[m], dates[m], is_chair[m]
    years = np.array([int(d[:4]) if d[:4].isdigit() else -1 for d in dates])

    def era_of(y):
        for a, b, nm in ERAS[cc]:
            if a <= y <= b:
                return nm
        return None
    era = np.array([era_of(y) for y in years], dtype=object)
    print(f"=== {cc}: {len(theta)} speeches >= {args.minlen} tokens, chamber {main_g!r}, "
          f"chairs {is_chair.mean()*100:.1f}%")

    N, T = ntr_grouped(theta, groups, w)
    obs_all = era_gammas(N, T, era)
    obs_nc = era_gammas(N, T, era, mask=~is_chair)

    # ---- permutation null: shuffle order within (chamber, day) ----
    day_key = np.char.add(groups.astype(str), dates.astype(str))
    order = np.arange(len(theta))
    _, day_start = np.unique(day_key, return_index=True)
    day_blocks = np.split(order, np.sort(day_start)[1:])
    null_all = {e: [] for e in obs_all}
    for _ in range(args.nperm):
        perm = np.concatenate([rng.permutation(b) for b in day_blocks])
        Np, Tp = ntr_grouped(theta[perm], groups[perm], w)
        g = era_gammas(Np, Tp, era[perm])
        for e in null_all:
            null_all[e].append(g.get(e, np.nan))

    # ---- moving-block bootstrap with NTR RECOMPUTED on each replicate ----
    boot = {e: [] for e in obs_nc}
    for e in obs_nc:
        idx = np.nonzero(era == e)[0]
        if len(idx) < 3 * args.blocklen:
            continue
        nblk = max(1, len(idx) // args.blocklen)
        starts_pool = idx[:len(idx) - args.blocklen] if len(idx) > args.blocklen else idx[:1]
        for _ in range(args.nboot):
            st = rng.choice(starts_pool, nblk)
            sel = np.concatenate([np.arange(s, min(s + args.blocklen, len(theta)))
                                  for s in st])
            Nb, Tb = ntr_seq(theta[sel], w)
            ok = ~is_chair[sel]
            boot[e].append(slope(Nb[ok], (Nb - Tb)[ok]))

    print(f"\n{'era':22s}{'G_all':>8s}{'G_nochair':>11s}{'G_null':>9s}"
          f"{'obs-null':>10s}{'p_perm':>8s}{'boot95_nochair':>24s}")
    for e in sorted(obs_all):
        nl = np.array(null_all[e], dtype=float)
        nl = nl[np.isfinite(nl)]
        nullmean = nl.mean() if len(nl) else np.nan
        pv = ((nl >= obs_all[e]).sum() + 1) / (len(nl) + 1) if len(nl) else np.nan
        bs = np.array(boot.get(e, []), dtype=float)
        bs = bs[np.isfinite(bs)]
        ci = (f"[{np.percentile(bs,2.5):.3f}, {np.percentile(bs,97.5):.3f}]"
              if len(bs) > 20 else "(too few)")
        print(f"{e:22s}{obs_all[e]:8.3f}{obs_nc.get(e, np.nan):11.3f}"
              f"{nullmean:9.3f}{obs_all[e]-nullmean:10.3f}{pv:8.3f}{ci:>24s}")

    # ---- ALL pairwise era contrasts (non-chair, bootstrap) ----
    print("\npairwise contrasts (non-chair, moving-block bootstrap, NTR recomputed):")
    es = [e for e in sorted(obs_nc) if len(boot.get(e, [])) > 20]
    for i in range(len(es)):
        for j in range(i + 1, len(es)):
            a, b = es[i], es[j]
            na = min(len(boot[a]), len(boot[b]))
            d = np.array(boot[b][:na]) - np.array(boot[a][:na])
            p = 2 * min((d <= 0).mean(), (d >= 0).mean())
            star = "*" if p < 0.05 else " "
            print(f"  {b:20s} - {a:20s} = {d.mean():+.3f} "
                  f"[{np.percentile(d,2.5):+.3f}, {np.percentile(d,97.5):+.3f}] "
                  f"p={max(p, 1/na):.3f} {star}")

if __name__ == "__main__":
    main()
