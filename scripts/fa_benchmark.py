#!/usr/bin/env python3
"""Compare plain vs Fourier-accelerated HMC: integrated autocorrelation times.

Reads runs/fa_bench/<run>/obs.csv (sk_symmetric.jl, SK_SKIP=1: one row per trajectory and
replica) and diagnostics.json.  For M^2 (k = 0 power), Q/V and P_max (largest shell
power) computes tau_int per replica with Sokal's automatic window (c = 6), averaged over
replicas, and the cost tau_int x (wall time per trajectory).
Usage: python3 scripts/fa_benchmark.py [runs/fa_bench]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def tau_int(x: np.ndarray, c: float = 6.0) -> float:
    x = np.asarray(x, float) - np.mean(x)
    n = len(x)
    f = np.fft.rfft(x, 2 * n)
    acf = np.fft.irfft(f * np.conj(f))[:n]
    acf /= acf[0]
    tau = 0.5
    for w in range(1, n):
        tau += acf[w]
        if w >= c * tau:
            break
    return tau


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else "runs/fa_bench")
    rows = []
    for run in sorted(root.iterdir()):
        f = run / "obs.csv"
        if not f.is_file():
            continue
        d = pd.read_csv(f, comment="#")
        dg = json.loads((run / "diagnostics.json").read_text())
        out = {"run": run.name, "fa": dg.get("fa"), "eps": dg["eps_median"], "nlf": dg["n_lf"],
               "acc": dg["hmc_acceptance_mean"], "s_per_traj": dg["elapsed_s"] / dg["sweeps"]}
        for col in ("M2", "Q", "P_max"):
            taus = [tau_int(g[col].values) for _, g in d.groupby("replica")]
            out[f"tau_{col}"] = float(np.mean(taus))
            out[f"mean_{col}"] = float(d[col].mean())
        rows.append(out)
    t = pd.DataFrame(rows)
    for col in ("M2", "Q", "P_max"):
        t[f"cost_{col}"] = t[f"tau_{col}"] * t["s_per_traj"]
    with pd.option_context("display.width", 200, "display.max_columns", 30):
        print(t.round(4).to_string(index=False))
    t.to_csv(root / "summary.csv", index=False)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
