#!/usr/bin/env python3
"""Deterministic unit checks for the corrected sequence estimators."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import research_robust as rr  # noqa: E402


def naive_ntr(theta, w):
    n = len(theta)
    novelty = np.full(n, np.nan)
    transience = np.full(n, np.nan)
    for j in range(n):
        if j >= w:
            novelty[j] = np.mean([
                np.sum(theta[j] * np.log2(theta[j] / theta[j - d]))
                for d in range(1, w + 1)])
        if j + w < n:
            transience[j] = np.mean([
                np.sum(theta[j] * np.log2(theta[j] / theta[j + d]))
                for d in range(1, w + 1)])
    return novelty, transience


def test_ntr_exact():
    rng = np.random.default_rng(9)
    theta = rng.dirichlet(np.ones(7), size=31)
    for w in (1, 3, 8):
        fast = rr.ntr_seq(theta, w)
        slow = naive_ntr(theta, w)
        assert np.allclose(fast[0], slow[0], equal_nan=True, atol=1e-12)
        assert np.allclose(fast[1], slow[1], equal_nan=True, atol=1e-12)


def test_within_day_permutation():
    rng = np.random.default_rng(12)
    dates = np.array(["2000-01-01"] * 4 + ["2000-01-02"] * 3 + ["2000-01-03"] * 5)
    theta = np.arange(len(dates))[:, None]
    p = rr.day_permutation(theta, dates, rng)
    assert sorted(p[:4]) == list(range(4))
    assert sorted(p[4:7]) == list(range(4, 7))
    assert sorted(p[7:]) == list(range(7, 12))


def test_dayblock_year_permutation():
    rng = np.random.default_rng(15)
    dates = np.array(["2000-01-01"] * 2 + ["2000-01-02"] * 3 +
                     ["2000-01-03"] * 2 + ["2001-02-01"] * 2 +
                     ["2001-02-02"] * 3)
    years = np.array([int(x[:4]) for x in dates])
    p = rr.dayblock_year_permutation(dates, years, rng)
    assert sorted(p) == list(range(len(dates)))
    assert np.all(years[p[:7]] == 2000) and np.all(years[p[7:]] == 2001)
    # Every original day remains a contiguous, internally ordered block.
    for date in np.unique(dates):
        loc = np.flatnonzero(dates[p] == date)
        assert np.all(np.diff(loc) == 1)
        assert np.all(np.diff(p[loc]) == 1)


def test_boundary_safe_bootstrap():
    rng = np.random.default_rng(21)
    theta = rng.dirichlet(np.ones(6), size=1800)
    era = np.array(["a"] * 900 + ["b"] * 900, dtype=object)
    chairs = np.zeros(1800, dtype=bool)
    draws = rr.bootstrap_local(theta, era, chairs, w=12, blocklen=180,
                                nboot=10, rng=rng)
    assert set(draws) == {"a", "b"}
    assert all(len(x) == 10 and np.isfinite(x).all()
               for x in map(np.asarray, draws.values()))


if __name__ == "__main__":
    test_ntr_exact()
    test_within_day_permutation()
    test_dayblock_year_permutation()
    test_boundary_safe_bootstrap()
    print("PASS: NTR exactness, within-day null, day-block null, boundary-safe bootstrap")
