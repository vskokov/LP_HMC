#!/usr/bin/env python3
"""Binder-cumulant figure for the symmetric -> uniform line.

(a) U4(m^2) at Z = 1, L = 8-24 (Ising crossing).
(b) U4(m^2) at Z = -0.9, L = 12-32 (negative minima at small L, crossing above Ising).
(c) Crossing value U4* vs Z (all successive pairs, largest pair filled), with the 3D Ising
    value 0.465, mean-field tricritical 1/3 and the ordered-phase value 2/3.
(d) Effective exponents vs Z: y_eff from the slopes at the crossing (largest pair) and
    gamma/nu|_eff from chi_max of the two largest sizes; Ising 1/nu = 1.587,
    gamma/nu = 1.964, first order 3.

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
PANEL_B = {12: "umbrella_binder_termination__Zm0p9", 16: "umbrella_binder_termination__Zm0p9",
           20: "umbrella_binder_termination__Zm0p9", 24: "uline__Zm0p9", 32: "uline__Zm0p9"}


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


def chi_exponents() -> pd.DataFrame:
    t = pd.read_csv(REP / "summary.csv")
    t = t[~t.chi_max_at_edge.astype(bool)].copy()
    t["Z"] = t.Z.round(4)
    rows = []
    for Z, g in t.groupby("Z"):
        g = g.groupby("L").chi_max.mean().sort_index()
        if len(g) >= 2:
            L1, L2 = g.index[-2], g.index[-1]
            rows.append({"Z": Z, "gnu": np.log(g.iloc[-1] / g.iloc[-2]) / np.log(L2 / L1)})
    return pd.DataFrame(rows)


def main() -> int:
    import matplotlib.pyplot as plt

    use_prd()
    fig, axs = plt.subplots(2, 2, figsize=figsize("double", 0.62))
    (a, b), (c, d) = axs
    draw_curves(a, PANEL_A, (-0.86, -0.72), (-0.02, 0.68), r"(a) $Z=1$")
    a.legend(fontsize=6.5, frameon=False, loc="lower left")
    draw_curves(b, PANEL_B, (-2.42, -2.29), (-3.6, 0.75), r"(b) $Z=-0.9$",
                label_pos=(0.03, 0.66), ha="left")
    b.legend(fontsize=6.5, frameon=False, loc="lower center", bbox_to_anchor=(0.6, 0.0))
    ins = b.inset_axes([0.13, 0.12, 0.33, 0.36])
    for L, camp in sorted(PANEL_B.items()):
        cc = curve(camp, L)
        cc = cc[(cc.m2 >= -2.395) & (cc.m2 <= -2.375)]
        ins.plot(cc.m2, cc.U4, "-", lw=0.9, color=lstyle(L)["color"])
    ins.axhline(U_ISING, ls=":", lw=0.7, color="0.4")
    ins.set_xlim(-2.395, -2.375)
    ins.set_ylim(0.35, 0.68)
    ins.tick_params(labelsize=5, pad=1.5)
    ins.set_xticks([-2.39, -2.38])

    x = pd.read_csv(REP / "binder_crossings.csv")
    x = x[(x.U4_cross > 0.2) & np.isfinite(x.y_eff) & (x.y_eff > 0)]
    x = x[x.Z.isin([2.0, 1.25, 1.0, 0.5, 0.0, -0.25, -0.5, -0.6, -0.75, -0.8, -0.85, -0.9, -0.95])]
    last = x.loc[x.groupby("Z").L2.idxmax()]
    c.plot(x.Z, x.U4_cross, "o", ms=2.5, mfc="white", color=OKABE_ITO[0], label="successive pairs")
    c.plot(last.Z, last.U4_cross, "o-", ms=3.5, lw=0.9, color=OKABE_ITO[0], label="largest pair")
    for v, lab, y in ((U_ORD, r"ordered $2/3$", U_ORD), (U_ISING, r"3D Ising", U_ISING),
                      (U_TCP, r"MF tricritical $1/3$", U_TCP)):
        c.axhline(v, ls=":", lw=0.8, color="0.4")
        c.text(2.05, y + 0.008, lab, fontsize=6, ha="right", color="0.3")
    c.set_xlim(-1.05, 2.1)
    c.set_ylim(0.3, 0.72)
    c.set_xlabel(r"$Z$")
    c.set_ylabel(r"$U_4^*$")
    c.legend(fontsize=6, frameon=False, loc="lower center", bbox_to_anchor=(0.55, 0.08))
    c.text(0.03, 0.95, "(c)", transform=c.transAxes, va="top", fontsize=8)

    g = chi_exponents()
    g = g[g.Z.isin(last.Z)]
    d.plot(last.Z, last.y_eff, "s-", ms=3.2, lw=0.9, color=OKABE_ITO[1], label=r"$y_\mathrm{eff}$")
    d.plot(g.Z, g.gnu, "D-", ms=3.0, lw=0.9, color=OKABE_ITO[2], label=r"$\gamma/\nu|_\mathrm{eff}$")
    for v, lab in ((1.587, r"Ising $1/\nu$"), (1.964, r"Ising $\gamma/\nu$"), (3.0, "first order")):
        d.axhline(v, ls=":", lw=0.8, color="0.4")
        d.text(2.05, v + 0.04, lab, fontsize=6, ha="right", color="0.3")
    d.set_xlim(-1.05, 2.1)
    d.set_ylim(1.2, 3.3)
    d.set_xlabel(r"$Z$")
    d.set_ylabel("effective exponent")
    d.legend(fontsize=6.5, frameon=False, loc="center right", bbox_to_anchor=(1.0, 0.55))
    d.text(0.03, 0.95, "(d)", transform=d.transAxes, va="top", fontsize=8)

    fig.tight_layout(pad=0.3)
    save(fig, ROOT / "paper" / "figures" / "binder")
    print(last[["Z", "L1", "L2", "U4_cross", "y_eff"]].round(3).to_string(index=False))
    print(g.round(2).to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
