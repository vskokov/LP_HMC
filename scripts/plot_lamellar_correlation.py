#!/usr/bin/env python3
"""Quick-look plot of the in-plane layer correlation G(r_perp) (reports/lamellar_corr/corr.csv,
from scripts/lamellar_correlation.jl) against the finite-L harmonic smectic (single-mode B, K),
normalized at r = 4.  Output: reports/lamellar_corr/G_r.png"""
import numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
d = pd.read_csv(ROOT / "reports/lamellar_corr/corr.csv"); d["set"] = d.file.str.extract(r"cv_umbrella/(\w+/Z[^/]+/L\d+)")[0]
d = d[d.A2 > 0.3]
def hs(L, A2, q, rs):
    n = np.fft.fftfreq(L) * 2 * np.pi; kz, kx, ky = np.meshgrid(n, n, n, indexing="ij")
    den = 2 * A2 * q**4 * 4 * np.sin(kz / 2)**2 + A2 * q**2 / 2 * (4 * np.sin(kx / 2)**2 + 4 * np.sin(ky / 2)**2)**2
    den[0, 0, 0] = np.inf
    return np.array([np.exp(-np.sum(q**2 * (1 - np.cos(kx * r)) / den) / L**3) for r in rs])
lab = {"slam3/Zm1p1/L48": r"$Z=-1.1$, $m^2=-2.45$ (near trans.)", "slam3/Zm1p1716/L48": r"$Z_8$, $m^2=-2.38$ (near trans.)",
       "slam3/Zm2/L48": r"$Z=-2$, $m^2=-1.91$ (near trans.)", "lro3/Zm2/L72": r"$Z=-2$, $m^2=-3$ (deep), $L=72$"}
fig, ax = plt.subplots(figsize=(5, 3.6))
for i, (s, t) in enumerate(lab.items()):
    g = d[d.set == s]; L = g.L.iloc[0]; A2 = g.A2.mean(); q = 2 * np.pi * abs(g[["k0x", "k0y", "k0z"]]).max(axis=1).iloc[0] / L
    p = g[g.dir == "plane"].groupby("r").G.agg(["mean", "sem"]).loc[1:L // 2]
    c = f"C{i}"
    ax.errorbar(p.index, p["mean"], p["sem"], fmt="o", ms=3, color=c, label=t)
    rs = np.arange(1, L // 2 + 1); h = hs(L, A2, q, rs); ax.plot(rs, h / h[3] * p["mean"][4], "--", color=c, lw=0.8)
ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlabel(r"$r_\perp$"); ax.set_ylabel(r"$G(r_\perp)=\langle\psi^*(0)\psi(r_\perp)\rangle/\langle|\psi|^2\rangle$")
ax.set_title("in-plane layer correlation; dashed: harmonic smectic (same L), matched at r=4", fontsize=7)
ax.legend(fontsize=6.5, frameon=False); fig.tight_layout(); fig.savefig(ROOT / "reports/lamellar_corr/G_r.png", dpi=160)
