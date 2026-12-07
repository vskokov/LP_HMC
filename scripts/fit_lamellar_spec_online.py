#!/usr/bin/env python3
"""Phase-mode fit of the time-averaged Bragg-window spectrum spec.csv (sk_symmetric.jl, SK_SPEC):
   1/S(k0+q) = (4/(A^2 q*^2)) (a + B qz^2 + c qp^2 + K qp^4),  qz^2 = 4 sin^2(qz/2), qp^2 = 4 sin^2(qx/2) + 4 sin^2(qy/2).
Block means over the last 80 % of blocks; errors from the scatter over (block, replica).
A^2 from the Bragg peak itself (S(k0) = A^2 V / 4, Debye-Waller-reduced amplitude); B/B_MF, K/K_MF use the same A^2.
Prints per run: B/B_MF, K/K_MF, c/B, the preferred wavenumber q_pref = k0 (1 - c/B), and eta = q*^2/(8 pi sqrt(B_u K_u)).
usage: fit_lamellar_spec_online.py RUN_DIR... [--dz 2 --dp 4]"""
import argparse, numpy as np, pandas as pd
from pathlib import Path
ap = argparse.ArgumentParser(); ap.add_argument("runs", nargs="+"); ap.add_argument("--dz", type=int, default=2); ap.add_argument("--dp", type=int, default=4)
a = ap.parse_args()
for run in a.runs:
    f = Path(run) / "spec.csv"
    if not f.exists(): continue
    hdr = open(f).readline(); L = int(hdr.split("L=")[1].split()[0])
    d = pd.read_csv(f, comment="#"); nb = d.block.max(); d = d[(d.block > 0.2 * nb) & (d.nsamp > 0)]
    n0 = d.n0.mode()[0]; d = d[d.n0 == n0]          # drop blocks where the peak moved
    q = 2 * np.pi * n0 / L; V = L**3
    g = d.groupby(["dz", "p1", "p2"]).S.agg(["mean", "sem", "count"]).reset_index()
    g["az"] = g.dz.abs(); g = g.groupby(["az", "p1", "p2"]).apply(
        lambda h: pd.Series({"mean": h["mean"].mean(), "sem": np.sqrt((h["sem"]**2).sum()) / len(h)})).reset_index()
    pk = g[(g.az == 0) & (g.p1 == 0) & (g.p2 == 0)]["mean"].iloc[0]; A2 = 4 * pk / V
    b = g[~((g.az == 0) & (g.p1 == 0) & (g.p2 == 0)) & (g.az <= a.dz) & (g.p2 <= a.dp)]
    s = lambda n: 4 * np.sin(np.pi * n / L) ** 2
    qz2 = s(b.az).values; qp2 = (s(b.p1) + s(b.p2)).values
    y = 1 / b["mean"].values; sy = y * b["sem"].values / b["mean"].values
    X = np.c_[np.ones_like(qz2), qz2, qp2, qp2**2]; Xw = X / sy[:, None]
    coef, *_ = np.linalg.lstsq(Xw, y / sy, rcond=None); cov = np.linalg.inv(Xw.T @ Xw)
    chi2 = np.sum(((X @ coef - y) / sy) ** 2) / (len(y) - 4); e = np.sqrt(np.diag(cov) * max(chi2, 1))
    pref = A2 * q**2 / 4
    a0, B, c, K = coef * pref; ea, eB, ec, eK = e * pref
    BM, KM = 2 * A2 * q**4, A2 * q**2 / 2
    r = c / B; er = abs(r) * np.hypot(ec / c if c else 0, eB / B)
    Bu, Ku = B / pref * A2 * q**2 / 4 * 0 + B * 4 / (A2) / 1, K * 4 / A2   # theta-units -> per-A^2 not needed below
    eta = q**2 / (8 * np.pi * np.sqrt((B / BM * BM) * (K / KM * KM))) * (A2 * q**2 / 4) / (A2 * q**2 / 4)
    eta = 1 / (8 * np.pi * A2 * q) / np.sqrt((B / BM) * (K / KM))
    print(f"{str(run).split('cv_umbrella/')[-1]:34s} L={L:3d} n0={n0:2d} per={2*np.pi/q:5.2f} blocks={d.block.nunique()} A2={A2:.3f} "
          f"B/BMF={B/BM:.3f}({eB/BM*1e3:.0f}) K/KMF={K/KM:.2f}({eK/KM*1e2:.0f}) c/B={r:+.3f}({er*1e3:.0f}) "
          f"q_pref={q*(1-r):.3f} per_pref={2*np.pi/(q*(1-r)):.2f} eta={eta:.3f} chi2={chi2:.2f}")
