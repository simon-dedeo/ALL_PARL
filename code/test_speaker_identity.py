#!/usr/bin/env python3
"""Deterministic invariants for speaker_identity.py."""

import numpy as np
import pandas as pd

import speaker_identity as si


def kl(p, q):
    return float(np.sum(p * np.log2(p / q)))


def test_directed_exact():
    rng = np.random.default_rng(4)
    theta = rng.dirichlet(np.ones(5), size=30)
    logt = np.log2(theta)
    negh = np.einsum("ij,ij->i", theta, logt)
    target = np.arange(30) % 2 == 0
    got = si.directed_resonance(theta, logt, negh, target, 6, 2)
    for i in range(6, 24):
        prior = [j for j in range(i - 6, i) if target[j]]
        future = [j for j in range(i + 1, i + 7) if target[j]]
        expected = np.mean([kl(theta[i], theta[j]) for j in prior]) - np.mean(
            [kl(theta[i], theta[j]) for j in future])
        assert np.isclose(got[i], expected)


def test_cell_residuals():
    rng = np.random.default_rng(5)
    theta = rng.dirichlet(np.ones(7), size=500)
    groups = np.repeat(["a", "b"], 250)
    years = np.tile(np.repeat([2020, 2021], 125), 2)
    power = np.where(np.arange(500) % 2, "Opposition", "Coalition")
    metrics = si.compute_metrics(theta, groups, years, power, 12, 2, 40)
    frame = pd.DataFrame({"g": groups, "y": years})
    for index in frame.groupby(["g", "y"]).indices.values():
        index = np.asarray(index)
        n = metrics["novelty_z"][index]
        r = metrics["resonance_z"][index]
        e = metrics["excess_resonance"][index]
        good = np.isfinite(n) & np.isfinite(r) & np.isfinite(e)
        assert abs(n[good].mean()) < 1e-12
        assert abs(r[good].mean()) < 1e-12
        assert abs(e[good].mean()) < 1e-12
        assert abs(np.dot(n[good], e[good])) < 1e-9


def test_shuffle_cells():
    groups = np.repeat(["a", "b"], 12)
    dates = np.tile(np.repeat(["2020-01-01", "2020-01-02"], 6), 2)
    order = si.within_day_order(groups, dates, np.random.default_rng(7))
    assert sorted(order.tolist()) == list(range(24))
    assert np.array_equal(groups[order], groups)
    assert np.array_equal(dates[order], dates)


def test_aggregation_uses_original_indices():
    n = 20
    meta = pd.DataFrame({
        "Party_status": np.where(np.arange(n) % 2, "Opposition", "Coalition"),
        "Speaker_party": np.where(np.arange(n) < 10, "p1", "p2"),
        "speaker_key": [f"s{i // 2}" for i in range(n)],
    })
    metrics = {name: np.arange(n, dtype=float) for name in si.METRICS}
    null = {name: np.zeros(n) for name in si.METRICS}
    out = si.aggregate_rows("X", metrics, null, meta, np.repeat("g", n),
                            np.repeat(2020, n), "power", 2)
    coalition = out.loc[out.Party_status == "Coalition", "novelty_z"].iloc[0]
    opposition = out.loc[out.Party_status == "Opposition", "novelty_z"].iloc[0]
    assert coalition == 9.0
    assert opposition == 10.0


def test_innovation_reward():
    metrics = {
        "novelty_z": np.array([-1.0, 0.0, 1.0, -2.0, 0.0, 2.0]),
        "resonance_z": np.array([-2.0, 0.0, 2.0, 2.0, 0.0, -2.0]),
    }
    power = np.array(["Coalition"] * 3 + ["Opposition"] * 3)
    cells = si.innovation_reward_cells(
        metrics, power, np.array(["g"] * 6), np.array([2000] * 6), 3)
    slopes = cells.set_index("Party_status")["innovation_reward_slope"]
    assert np.isclose(slopes["Coalition"], 2.0)
    assert np.isclose(slopes["Opposition"], -1.0)
    assert np.isclose(si.innovation_reward_gap(cells), -3.0)


if __name__ == "__main__":
    test_directed_exact()
    test_cell_residuals()
    test_shuffle_cells()
    test_aggregation_uses_original_indices()
    test_innovation_reward()
    print("PASS: directed uptake, residualization, shuffle cells, aggregation, and reward")
