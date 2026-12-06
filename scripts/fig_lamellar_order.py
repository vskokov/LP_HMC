#!/usr/bin/env python3
"""Order of the lamellar phase.

(a) Shell power P_* vs L in unbiased HMC from lamellar starts at (Z, m2) = (-2, -3)
    (runs lro L=12,18, lro2 L=24-36, lro3 L=48-72; four replicas each), normalized to L = 12, with the
    harmonic-smectic (Landau-Peierls) expectation P_* ~ L^{-eta}, eta = 0.030.
(b) Rank: d_eff - 1 vs L, in the ordered peak of the shell umbrella at coexistence (Z = -2,
    reweighted to m_eq; reports/cv_umbrella/combined/Zm2) and deep in the lamellar phase
    (unbiased runs at Z = -2 and -4).

Output: paper/figures/lamellar_order.{pdf,png}
"""
from __future__ import annotations

import glob
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paper_style import OKABE_ITO, figsize, save, use_prd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
ETA_SMECTIC = 0.030


def deep(Zd: str) -> pd.DataFrame:
    rows = []
    for f in sorted(glob.glob(str(ROOT / f"runs/cv_umbrella/lro*/{Zd}/L*/*/statistics.csv"))):
        L = int(f.split("/L")[-1].split("/")[0])
        stage = f.split("/cv_umbrella/")[1].split("/")[0]
        if stage == "lro" and L >= 24:          # superseded by lro2 (frozen HMC, fixed eps)
            continue
        d = pd.read_csv(f, comment="#")
        d = d[d["sample"] > d["sample"].max() * 0.2]
        g = d.groupby("slot").agg(P=("P_shell", "mean"), deff=("d_eff", "mean"))
        n = len(g)
        rows.append({"L": L, "P": g.P.mean(), "dP": g.P.std(ddof=1) / np.sqrt(n),
                     "d1": g.deff.mean() - 1, "dd1": g.deff.std(ddof=1) / np.sqrt(n)})
    return pd.DataFrame(rows).sort_values("L")


def main() -> int:
    import matplotlib.pyplot as plt

    use_prd()
    fig, (ax, bx) = plt.subplots(1, 2, figsize=figsize("double", 0.34))
    z2 = deep("Zm2")
    p0 = z2.P.iloc[0]
    ax.errorbar(z2.L, z2.P / p0, yerr=z2.dP / p0, fmt="o-", ms=3.5, lw=0.9, color=OKABE_ITO[0],
                label=r"simulation, $(Z,m^2)=(-2,-3)$")
    x = np.linspace(11, 76, 100)
    ax.plot(x, (x / 12) ** (-ETA_SMECTIC), "--", lw=0.9, color="0.35",
            label=rf"harmonic smectic, $L^{{-{ETA_SMECTIC:.3f}}}$")
    ax.set_xlabel(r"$L$")
    ax.set_ylabel(r"$P_*(L)/P_*(12)$")
    ax.set_xlim(10, 76)
    ax.set_ylim(0.955, 1.006)
    ax.legend(fontsize=6.5, frameon=False, loc="lower left")
    ax.text(0.97, 0.95, "(a)", transform=ax.transAxes, ha="right", va="top", fontsize=8)
    print(z2.round(5).to_string(index=False))

    co = []
    for L in (12, 18, 24, 30):
        a = json.loads((ROOT / "reports/cv_umbrella/combined/Zm2" / f"L{L}" / "analysis.json").read_text())
        co.append((L, a["summary"]["coexistence"]["deff_ordered"] - 1))
    co = np.array(co)
    bx.plot(co[:, 0], co[:, 1], "s-", ms=3.5, lw=0.9, color=OKABE_ITO[1],
            label=r"ordered peak at coexistence, $Z=-2$")
    z4 = deep("Zm4")
    for df, c, m, lab in ((z2, OKABE_ITO[0], "o", r"deep, $(Z,m^2)=(-2,-3)$"),
                          (z4, OKABE_ITO[2], "D", r"deep, $(Z,m^2)=(-4,0)$")):
        bx.errorbar(df.L, df.d1, yerr=df.dd1, fmt=m + "-", ms=3.2, lw=0.9, color=c, label=lab)
    bx.set_xscale("log")
    bx.set_yscale("log")
    bx.set_xticks([12, 18, 24, 36, 48, 72])
    bx.set_xticklabels(["12", "18", "24", "36", "48", "72"])
    bx.minorticks_off()
    bx.set_xlabel(r"$L$")
    bx.set_ylabel(r"$d_\mathrm{eff}-1$")
    bx.legend(fontsize=6.2, frameon=False, loc="lower left")
    bx.text(0.97, 0.95, "(b)", transform=bx.transAxes, ha="right", va="top", fontsize=8)
    print(co)
    print(z4.round(6).to_string(index=False))
    fig.tight_layout(pad=0.3)
    save(fig, ROOT / "paper" / "figures" / "lamellar_order")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
