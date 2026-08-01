#!/usr/bin/env python3
"""Deterministic invariants for the inventory-wide sequence analysis."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comparative_cognition as cc  # noqa: E402


def main() -> None:
    rng = np.random.default_rng(17)
    dates = np.repeat(np.asarray(["2020-01-01", "2020-01-02", "2021-01-01",
                                  "2021-01-02"]), [340, 320, 330, 350])
    years = np.asarray([int(value[:4]) for value in dates])
    groups = np.repeat(np.asarray(["A", "A", "B", "B"]),
                       [340, 320, 330, 350])
    order = cc.within_day_order(groups, dates, rng)
    assert np.array_equal(dates[order], dates)
    assert np.array_equal(groups[order], groups)
    for group, date in zip(groups[::330], dates[::330]):
        original = np.flatnonzero((groups == group) & (dates == date))
        shuffled = order[(groups == group) & (dates == date)]
        assert np.array_equal(np.sort(original), np.sort(shuffled))

    order = cc.within_year_day_order(groups, dates, years, rng)
    assert np.array_equal(years[order], years)
    assert np.array_equal(groups[order], groups)
    for date in np.unique(dates):
        block = order[dates[order] == date]
        assert np.array_equal(block, np.flatnonzero(dates == date))

    theta = rng.dirichlet(np.ones(8), size=len(dates))
    observed = cc.statistics(theta, groups, years, 5, np.asarray([2020, 2021]))
    assert observed.shape == (3,) and np.all(np.isfinite(observed))
    draws = np.vstack((observed - .1, observed, observed + .1))
    summary = cc.permutation_summary(draws, observed)
    assert np.allclose(summary["mean"], observed)
    assert np.allclose(summary["p_greater"], .75)
    assert np.allclose(summary["p_less"], .75)
    print("PASS: within-day, intact-day, annual-statistic, and p-value invariants")


if __name__ == "__main__":
    main()
