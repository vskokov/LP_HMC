#!/usr/bin/env python3
"""Symmetric <-> lamellar coexistence at Z = -2 (shell-power umbrella, p = 6 lamellae).

(a) -ln P(P_*) at the equal-weight mass m_eq(L) for L = 12, 18, 24, 30 (reweighted
    histograms of analyze_cv_umbrella.py), each shifted so that its minima are at 0.
(b) Barrier per area, Delta F / L^2, vs L: approaches 2 sigma for two flat interfaces.

Inputs: reports/cv_umbrella/combined/Zm2/L*/{hist.npz,analysis.json}
Output: paper/figures/symlam_profiles.{pdf,png}
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paper_style import OKABE_ITO, figsize, save, use_prd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "reports" / "cv_umbrella" / "combined" / "Zm2"
LS = (12, 18, 24, 30)


def main() -> int:
    import matplotlib.pyplot as plt

    use_prd()
    fig, (ax, bx) = plt.subplots(2, 1, figsize=figsize("single", 1.25),
                                 gridspec_kw={"height_ratios": [1.6, 1]})
    Ls, ratio, err = [], [], []
    for L in LS:
        a = json.loads((BASE / f"L{L}" / "analysis.json").read_text())
        co = a["summary"]["coexistence"]
        d = np.load(BASE / f"L{L}" / "hist.npz")
        i = int(np.argmin(np.abs(d["m"] - co["m_eq"])))
        h, s = d["hist"][i], d["centers"]
        ok = h > 0
        F = -np.log(h[ok] / h[ok].max())
        F = np.where(F <= 21.0, F, np.nan)           # keep the band above for the legend
        col = {12: OKABE_ITO[0], 18: OKABE_ITO[2], 24: OKABE_ITO[1], 30: "0.15"}[L]
        ax.plot(s[ok], F, "-", lw=1.1, color=col,
                label=fr"$L={L}$, $m^2_{{\rm eq}}={co['m_eq']:.3f}$")
        Ls.append(L)
        ratio.append(co["barrier"] / L**2)
        err.append(a["errors"]["barrier"] / L**2)
        print(L, round(co["m_eq"], 4), round(co["barrier"], 2), round(co["barrier"] / L**2, 4))
    ax.set_xlim(0, 0.45)
    ax.set_ylim(-0.5, 29)
    ax.set_xlabel(r"$P_*$")
    ax.set_ylabel(r"$-\ln P(P_*)$")
    ax.legend(fontsize=5.9, frameon=False, loc="upper left", bbox_to_anchor=(0.0, 0.92), ncol=2,
              columnspacing=0.6, handlelength=1.2)
    ax.text(0.03, 0.96, r"(a) $Z=-2$", transform=ax.transAxes, va="top", fontsize=8)

    bx.errorbar(Ls, ratio, yerr=err, fmt="o-", ms=3.5, lw=0.9, color="0.2")
    bx.set_xlabel(r"$L$")
    bx.set_ylabel(r"$\Delta F/(T L^2)$")
    bx.set_xlim(10, 32)
    bx.set_ylim(0, 0.025)
    bx.text(0.03, 0.92, "(b)", transform=bx.transAxes, va="top", fontsize=8)
    fig.tight_layout(pad=0.3)
    save(fig, ROOT / "paper" / "figures" / "symlam_profiles")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
