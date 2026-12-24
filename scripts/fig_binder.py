#!/usr/bin/env python3
"""Binder-cumulant figure for the symmetric -> uniform line.

(a) U4(m^2) at Z = 1, L = 8-24 (Ising crossing).
(b) Crossing value U4* vs Z for fixed size pairs, L = 20/24 and 24/32 (clean crossings, y_eff > 0),
    with propagated bootstrap errors, the 3D Ising value 0.465, mean-field tricritical 1/3
    and the ordered-phase value 2/3.  (Panels with the Z = -0.9 curves and the effective
    exponents were dropped 2026-12-22 at the authors' request; see git history.)

Inputs: reports/transition_order/<campaign>/L*/curves.csv (analyze_transition_order.py),
binder_crossings.csv (binder_crossings_paper.py), summary.csv.
Output: paper/figures/binder.{pdf,png}
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paper_style import OKABE_ITO, figsize, lstyle, save, use_prd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
REP = ROOT / "reports" / "transition_order"
U_ISING, U_TCP, U_ORD = 0.46547, 1 / 3, 2 / 3

PANEL_A = {L: "umbrella_binder_Z1" for L in (8, 12, 16, 20, 24)}


def curve(camp: str, L: int) -> pd.DataFrame:
    c = pd.read_csv(REP / camp / f"L{L}" / "curves.csv")
    return c[c.group == "all"].sort_values("m2")


def draw_curves(ax, spec, xlim, ylim, label, label_pos=(0.97, 0.95), ha="right"):
    for L, camp in sorted(spec.items()):
        c = curve(camp, L)
        c = c[(c.m2 >= xlim[0]) & (c.m2 <= xlim[1])]
        st = lstyle(L)
        ax.plot(c.m2, c.U4, "-", lw=1.0, color=st["color"], label=fr"$L={L}$")
        ax.fill_between(c.m2, c.U4 - c.U4_err, c.U4 + c.U4_err, color=st["color"], alpha=0.25, lw=0)
    ax.axhline(U_ISING, ls=":", lw=0.8, color="0.4")
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_xlabel(r"$m^2$")
    ax.set_ylabel(r"$U_4$")
    ax.text(*label_pos, label, transform=ax.transAxes, fontsize=8, va="top", ha=ha)


def main() -> int:
    import matplotlib.pyplot as plt

    use_prd()
    fig, (a, c) = plt.subplots(1, 2, figsize=figsize("double", 0.34))
    draw_curves(a, PANEL_A, (-0.86, -0.72), (0.1, 0.68), r"(a) $Z=1$")
    a.legend(fontsize=6.5, frameon=False, loc="lower left")

    x = pd.read_csv(REP / "binder_crossings.csv")
    x = x[(x.U4_cross > 0.2) & np.isfinite(x.y_eff) & (x.y_eff > 0)]
    x = x[x.Z.isin([2.0, 1.25, 1.0, 0.5, 0.0, -0.25, -0.5, -0.6, -0.7, -0.75, -0.8, -0.85, -0.9, -0.95])]
    # Fixed size pairs at every Z (user 2026-12-22), pooled across campaigns; where one pair has
    # several campaign combinations at a Z, the one with the smallest error is shown.
    PAIRS = [((20, 24), "o", OKABE_ITO[0]), ((24, 32), "s", OKABE_ITO[1])]
    shown = []
    for (L1, L2), mk, col in PAIRS:
        g = x[(x.L1 == L1) & (x.L2 == L2)]
        g = g.loc[g.groupby("Z").U4_cross_err.idxmin()].sort_values("Z")
        shown.append(g)
        c.plot(g.Z, g.U4_cross, "-", lw=0.7, color=col, alpha=0.6, zorder=1)
        c.errorbar(g.Z, g.U4_cross, yerr=g.U4_cross_err, fmt=mk, ms=3.2, elinewidth=0.8, capsize=1.5,
                   color=col, label=fr"$L={L1}/{L2}$", zorder=3)
    last = pd.concat(shown)
    for v, lab, y in ((U_ORD, r"ordered $2/3$", U_ORD), (U_ISING, r"3D Ising", U_ISING),
                      (U_TCP, r"MF tricritical $1/3$", U_TCP)):
        c.axhline(v, ls=":", lw=0.8, color="0.4")
        c.text(2.05, y + 0.008, lab, fontsize=6, ha="right", color="0.3")
    c.set_xlim(-1.05, 2.1)
    c.set_ylim(0.3, 0.72)
    c.set_xlabel(r"$Z$")
    c.set_ylabel(r"$U_4^*$")
    c.legend(fontsize=6, frameon=False, loc="lower left", bbox_to_anchor=(0.02, 0.1))
    c.text(0.03, 0.95, "(b)", transform=c.transAxes, va="top", fontsize=8)

    fig.tight_layout(pad=0.3)
    save(fig, ROOT / "paper" / "figures" / "binder")
    print(last[["Z", "L1", "L2", "U4_cross", "U4_cross_err", "y_eff"]].round(3).to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
