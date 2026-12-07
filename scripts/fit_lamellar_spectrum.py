#!/usr/bin/env python3
"""Fit the Bragg-peak structure factor S(k0+q) (scripts/lamellar_spectrum.jl) to the phase-mode form
   1/S = (4/(A^2 q*^2)) (a + B qz^2 + c qp^2 + K qp^4),  lattice momenta qz^2 = 4 sin^2(qz/2), qp^2 = sum 4 sin^2(q_i/2),
binning symmetry-equivalent modes (+-dz, +-dx, +-dy, dx<->dy) over replicas.  Reports B, K, c, a against
mean-field B_MF = 2 A^2 q*^4, K_MF = A^2 q*^2 / 2.   usage: fit_lamellar_spectrum.py CSV [dzmax dpmax]"""
import sys, numpy as np, pandas as pd
f = sys.argv[1]; DZ = int(sys.argv[2]) if len(sys.argv) > 2 else 2; DP = int(sys.argv[3]) if len(sys.argv) > 3 else 4
d = pd.read_csv(f); d["run"] = d.file.str.extract(r"cv_umbrella/(.*)/checkpoint")[0]
d["az"] = d.dz.abs(); d["p1"] = np.minimum(d.dx.abs(), d.dy.abs()); d["p2"] = np.maximum(d.dx.abs(), d.dy.abs())
for run, g in d.groupby("run", sort=True):
    L = g.L.iloc[0]; V = L**3
    pk = g[(g.dz == 0) & (g.dx == 0) & (g.dy == 0)]
    A2 = 4 * pk.S.mean() / V; p = g.n0.iloc[0]; q = 2 * np.pi * p / L
    if p != g.n0.mean(): q = 2 * np.pi * g.n0.mean() / L
    b = g.groupby(["az", "p1", "p2"]).S.agg(["mean", "count"]).reset_index()
    b = b[~((b.az == 0) & (b.p1 == 0) & (b.p2 == 0))]
    b = b[(b.az <= DZ) & (b.p2 <= DP)]
    s = lambda n: 4 * np.sin(np.pi * n / L) ** 2
    qz2 = s(b.az); qp2 = s(b.p1) + s(b.p2)
    y = 1 / b["mean"]; w = np.sqrt(b["count"]) / y          # sigma(1/S) = (1/S)/sqrt(N)
    X = np.c_[np.ones_like(qz2), qz2, qp2, qp2**2]
    coef, *_ = np.linalg.lstsq(X * w.values[:, None], y.values * w.values, rcond=None)
    cov = np.linalg.inv((X * w.values[:, None]).T @ (X * w.values[:, None]))
    chi2 = np.sum(((X @ coef - y) * w) ** 2) / (len(y) - 4)
    pref = A2 * q**2 / 4
    a, B, c, K = coef * pref; ea, eB, ec, eK = np.sqrt(np.diag(cov) * max(chi2, 1)) * pref
    print(f"{run:34s} L={L:3d} nrep={g.replica.nunique()} A2={A2:.3f} q*={q:.3f}  B/BMF={B/(2*A2*q**4):.2f}({eB/(2*A2*q**4)*100:.0f})"
          f"  K/KMF={K/(A2*q**2/2):.2f}({eK/(A2*q**2/2)*100:.0f})  c={c:.4f}({ec*1e4:.0f})  a={a:.4f}({ea*1e4:.0f})  chi2/dof={chi2:.2f}")
