#!/usr/bin/env python3
"""PRELIMINARY lattice phase diagram (Z, m^2) from the data available on 2026-11-25.

Symbols
* symmetric -> uniform: chi_max of the M^2-umbrella runs at the largest L with an interior
  maximum (reports/transition_order/summary.csv; L = 24, L = 32 at Z = -0.6).  Filled for
  Z >= -0.75 (continuous: U4_min -> 0 and barrier -> 0 with L), open where the order is
  still undecided (gate G1, `uline` L = 32 pending).
* symmetric -> lamellar: equal-weight mass m_eq of the shell / band umbrellas.  Z = -2 at
  L = 30 (barrier 1.2 -> 19.3 kT for L = 12 -> 30, first order); Z = -1.3 band CV at L = 20
  (single size); Z8 band CV at L = 20 from the bline row at -2.36 (m_eq -2.301(6), barrier
  0.28(10) kT; the earlier b8 rows at -2.5/-2.6 only bounded it from below).
* Z9 = -0.936, L = 18 mixed CV: symmetric -> uniform m_eq.
* Vertical bars: unbiased L = 48 chains (reports/sk_symmetric), all symmetric at the upper
  end, ordered chains (lamellae, or slabs at Z = -1.0) at the lower end.  The symmetric
  phase can be metastable below m_c, so the bar marks where ordering sets in on the run
  time scale; it is not an error bar on m_c.
* Z8 L = 20: chi_s still rising at the upper edge of the reweighting range, so the point
  is a lower bound on m_c(L=20) (arrow).
* uniform <-> lamellar: brackets from the local direct-coexistence runs (stages ulam, ulam2;
  reports/ulam/summary.csv, scripts/analyze_ulam.py).  Half-uniform / half-lamellar L = 48
  boxes; the bar spans the lowest m2 where lamellae invade (all replicas) to the highest m2
  where the uniform phase invades (majority of replicas).  Arrows: open ends (line below the
  deepest lamellar win, or above the highest uniform win).
* symmetric -> moat crossover: Z_eff = 0 (curvature of 1/S at k = 0 changes sign), from
  reports/sk_symmetric/moat_line.csv (scripts/moat_line.py).  For -1.05 <= Z <= -0.6 the
  moat persists to within ~0.02 of the uniform transition (no separate line visible).
* symmetric <-> lamellar brackets: L = 48 direct coexistence (half disordered, half lamellar;
  stages slam, slam2; reports/slam/summary.csv, scripts/analyze_slam.py), voted by the
  layers-perpendicular replicas; arrow = open end (lamellar up to the highest m2 tried).
  Dashed orange: weighted cubic through the large-box data (symlam_fit), not a point-to-point
  connector.
* Open circle at the origin: mean-field Lifshitz point (theory lines: fig_theory.py).  Grey band (near the transition only): Z range where the
  renormalized S(k) peak moves to k -> 0 at the transition.

Output: paper/figures/phase_diagram_prelim.{pdf,png}
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paper_style import OKABE_ITO, figsize, save, use_prd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
C_UNI, C_MOD, C_UM, C_MOAT = OKABE_ITO[0], OKABE_ITO[1], "0.25", OKABE_ITO[2]
Z8 = -8 * np.sin(np.pi / 8) ** 2
M2_FLOOR = -6.0  # the diagram is only mapped down to m2 = -6


def uniform_line() -> pd.DataFrame:
    t = pd.read_csv(ROOT / "reports" / "transition_order" / "summary.csv")
    t = t[~t.chi_max_at_edge.astype(bool) & (t.L >= 16)].copy()
    t["Z"] = t.Z.round(4)
    t = t.loc[t.groupby("Z").L.idxmax()].sort_values("Z")
    return t[["Z", "L", "m_chi_max", "m_chi_max_err"]]


def lamellar_points() -> list[dict]:
    out = []
    for d, Z, kind in (("combined/Zm2/L30", -2.0, "filled"), ("b13/Zm1p3/L20", -1.3, "open"),
                       ("bline/Zm1p1716/L20", Z8, "open")):
        a = json.loads((ROOT / "reports" / "cv_umbrella" / d / "analysis.json").read_text())
        c = a["summary"].get("coexistence") or {}
        m = c.get("m_eq", a["summary"]["m_chi_s_max"])
        e = a.get("errors", {}).get("m_eq") or a.get("errors", {}).get("m_chi_s_max") or 0.0
        out.append({"Z": Z, "m2": m, "err": e, "kind": kind, "L": a["L"]})
    return out


def ulam_brackets() -> list[tuple[float, float | None, float | None]]:
    """(Z, lowest m2 where lamellae win, highest m2 below it where the uniform phase wins).

    Votes from the layers-perpendicular boxes (reports/ulam/replicas.csv); boxes with the
    layers parallel to the interfaces stay pinned and break a tie only if some perpendicular
    box resolved.  Runs at the same (Z, m2) and different L are pooled.  None marks an open
    end: the line lies below the deepest lamellar win (lo given, hi None) or above the highest
    uniform win (lo None).
    """
    f = ROOT / "reports" / "ulam" / "replicas.csv"
    if not f.is_file():
        return []
    r = pd.read_csv(f)
    r["Z"] = r.Z.round(4)
    out = []
    for Z, g in r.groupby("Z"):
        votes = []
        for m2, h in g.groupby("m2"):
            pe, pa = h[h.layers == "perp"], h[h.layers == "parallel"]
            lp, up = (pe.state == "lamellar").sum(), (pe.state == "uniform").sum()
            la, ua = (pa.state == "lamellar").sum(), (pa.state == "uniform").sum()
            decided = lp + up > 0
            lam = lp > up or (decided and lp == up and la > ua)
            uni = up > lp or (decided and lp == up and ua > la)
            votes.append((m2, lam, uni))
        lams = [m for m, a, _ in votes if a]
        lo = min(lams) if lams else None
        unis = [m for m, _, b in votes if b and (lo is None or m < lo)]
        hi = max(unis) if unis else None
        if lo is None and hi is None:
            continue
        if (lo if lo is not None else hi) < M2_FLOOR - 1e-9:
            continue  # diagram restricted to m2 >= M2_FLOOR
        out.append((round(Z, 4), lo, hi))
    return out


def slam_brackets() -> list[tuple[float, float | None, float | None]]:
    """Symmetric <-> lamellar direct coexistence (stages slam*, reports/slam/summary.csv).

    (Z, highest m2 where the lamellar phase wins, lowest m2 above it where the symmetric phase
    wins).  Votes from the layers-perpendicular replicas (parallel interfaces pin, see
    analyze_slam.py); a tie falls back to all replicas.  None marks an open end.
    """
    f = ROOT / "reports" / "slam" / "summary.csv"
    if not f.is_file():
        return []
    t = pd.read_csv(f)
    t = t[t.complete.astype(bool)]
    out = []
    for Z, g in t.groupby("Z"):
        lp, sp = g.lamellar_perp, g.symmetric_perp
        la, sa = lp + g.lamellar_parallel, sp + g.symmetric_parallel
        # parallel boxes break a perpendicular tie only if some perpendicular box resolved
        decided = (lp + sp) > 0
        lamwin = (lp > sp) | (decided & (lp == sp) & (la > sa))
        symwin = (sp > lp) | (decided & (lp == sp) & (sa > la))
        lam, sym = g[lamwin].m2, g[symwin].m2
        lo = lam.max() if not lam.empty else None
        cand = sym[sym > lo] if lo is not None else sym
        hi = cand.min() if not cand.empty else None
        if hi is None:
            # upper bound from the unbiased L=48 chains (last fully symmetric mass), if above lo
            for Zn, sym_hi, _, state in NUCLEATION:
                if abs(Zn - Z) < 1e-3 and state == "lamellae" and (lo is None or sym_hi > lo):
                    hi = sym_hi
        if lo is None and hi is None:
            continue
        out.append((round(Z, 4), lo, hi))
    return out


def symlam_fit(lam, SL):
    """Smooth curve through the large-box symmetric <-> lamellar data: a weighted cubic
    smoothing spline (scipy UnivariateSpline, smoothing s = 2N) through the L = 48 bracket
    midpoints (sigma = width/sqrt(12); open brackets closed by the unbiased L = 48 chains)
    and the L = 30 umbrella m_eq at Z = -2.  The L = 20 umbrella points are shown but not
    fitted (single small size).  A global polynomial cannot follow the upturn of the line
    next to the junction (Z = -1.1 -> -1.075).  Checked to pass through every L = 48 bracket
    to within 0.005 (the sharpness of a bracket edge: e.g. Z = -1.75, -2.05 splits 7:1)."""
    from scipy.interpolate import UnivariateSpline
    pts = [(p["Z"], p["m2"], max(p["err"], 0.02)) for p in lam if p["kind"] == "filled"]
    pts += [(Z, 0.5 * (lo + hi), (hi - lo) / np.sqrt(12)) for Z, lo, hi in SL
            if lo is not None and hi is not None and Z <= -1.1 + 1e-6]
    if len(pts) < 5:
        return None
    pts.sort()
    Z, m, s = map(np.array, zip(*pts))
    sp = UnivariateSpline(Z, m, w=1 / s, k=3, s=2 * len(Z))
    for Zb, lo, hi in SL:
        if Zb > -1.1 + 1e-6:
            continue
        v = float(sp(Zb))
        if (lo is not None and v < lo - 0.005) or (hi is not None and v > hi + 0.005):
            print(f"WARNING: sym-lam fit {v:.3f} outside bracket at Z={Zb}: ({lo}, {hi})")
    return sp


def junction_points(zmin: float = -1.105, zmax: float = -0.94) -> pd.DataFrame:
    """Winning phase at every simulated (Z, m2) near the junction, from all direct-coexistence
    boxes: symmetric|lamellar (slam), uniform|lamellar and symmetric|uniform (ulam).  Votes
    come from boxes with the layers perpendicular to the interfaces; in symmetric|uniform
    boxes (no layers) every box votes.  A slam box that ends uniformly ordered (M2 > 0.2)
    votes uniform.  Unresolved (slab) boxes do not vote.  Winner: majority; else 'mixed'."""
    rows = []
    s = pd.read_csv(ROOT / "reports" / "slam" / "replicas.csv")
    for r in s.itertuples():
        if r.layers != "perp":
            continue
        st = "uniform" if r.M2 > 0.2 else r.state
        rows.append((round(r.Z, 4), r.m2, st))
    u = pd.read_csv(ROOT / "reports" / "ulam" / "replicas.csv")
    for r in u.itertuples():
        unisym = r.run.startswith("trip") and any(k in r.run for k in ("s984", "s985", "s986", "s990", "s992", "s994"))
        if r.layers != "perp" and not unisym:
            continue
        rows.append((round(r.Z, 4), r.m2, r.state))
    t = pd.DataFrame(rows, columns=["Z", "m2", "state"])
    t = t[(t.Z >= zmin) & (t.Z <= zmax) & t.state.isin(["symmetric", "lamellar", "uniform"])]
    out = []
    for (Z, m2), g in t.groupby(["Z", "m2"]):
        vc = g.state.value_counts()
        win = vc.index[0] if (len(vc) == 1 or vc.iloc[0] > vc.iloc[1]) else "mixed"
        out.append({"Z": Z, "m2": m2, "phase": win, "n": int(vc.sum())})
    return pd.DataFrame(out)


# unbiased L=48 chains: (Z, last fully symmetric m2, first m2 with nucleated order, state)
NUCLEATION = [(-1.3, -2.30, -2.40, "lamellae"), (Z8, -2.25, -2.35, "lamellae"),
              (-1.1, -2.40, -2.50, "lamellae"), (-1.0, -2.50, -2.60, "slabs")]


def moat_points() -> pd.DataFrame:
    f = ROOT / "reports" / "sk_symmetric" / "moat_line.csv"
    if not f.is_file():
        return pd.DataFrame(columns=["Z", "m2_moat", "sys"])
    t = pd.read_csv(f)
    return t[t.kind.isin(["crossing", "shift"])].sort_values("m2_moat")


def moat_bounds() -> pd.DataFrame:
    """Z_eff < 0 down to the deepest symmetric mass next to the transition (L >= 64)."""
    f = ROOT / "reports" / "sk_symmetric" / "moat_line.csv"
    if not f.is_file():
        return pd.DataFrame(columns=["Z", "m2_moat"])
    t = pd.read_csv(f)
    return t[(t.kind == "below") & (t.Z >= -0.95) & (t.Z <= -0.6) & (t.L >= 64)].sort_values("Z")


def draw(ax, U, lam, H, inset=False, UL=(), MO=None, SL=(), JP=None):
    ms = 3.2 if not inset else 3.6
    ZJ = -1.1 + 1e-6            # brackets for Z <= -1.1; the junction region is drawn point by point
    UL = [b for b in UL if b[0] <= ZJ]
    SL = [b for b in SL if b[0] <= ZJ]
    if JP is not None and len(JP):
        sty = {"symmetric": dict(marker="o", mfc="white", mec="0.35"),
               "lamellar": dict(marker="s", mfc=C_MOD, mec=C_MOD),
               "uniform": dict(marker="D", mfc=C_UNI, mec=C_UNI),
               "mixed": dict(marker="o", mfc="0.75", mec="0.5")}
        for ph, g in JP.groupby("phase"):
            ax.plot(g.Z, g.m2, ls="", ms=ms - 0.6, mew=0.6, zorder=5, **sty[ph])
    slmid = []
    for Z, lo, hi in SL:
        if hi is None:
            ax.annotate("", (Z, lo + 0.25), (Z, lo), arrowprops=dict(arrowstyle="->", lw=0.8, color=C_MOD))
            ax.plot([Z], [lo], "_", ms=5, mew=1.0, color=C_MOD)
        elif lo is None:
            ax.annotate("", (Z, hi - 0.25), (Z, hi), arrowprops=dict(arrowstyle="->", lw=0.8, color=C_MOD))
            ax.plot([Z], [hi], "_", ms=5, mew=1.0, color=C_MOD)
        else:
            ax.plot([Z, Z], [lo, hi], "-", lw=1.4, color=C_MOD, solid_capstyle="butt", zorder=3)
            ax.plot([Z, Z], [lo, hi], "_", ms=5, mew=1.0, color=C_MOD, zorder=3)
            slmid.append((Z, 0.5 * (lo + hi)))
    if MO is not None and len(MO):
        cr, sh = MO[MO.kind == "crossing"], MO[MO.kind == "shift"]
        ax.plot(MO.Z, MO.m2_moat, "-.", lw=0.9, color=C_MOAT, zorder=4)
        ax.errorbar(cr.Z, cr.m2_moat, yerr=cr["sys"].fillna(0), fmt="^", ms=ms, color=C_MOAT, zorder=4)
        ax.errorbar(sh.Z, sh.m2_moat, xerr=sh["Z_err"], fmt="v", ms=ms - 0.4, color=C_MOAT, zorder=4)
    mid = []
    for Z, lo, hi in UL:
        if lo is None:
            ax.annotate("", (Z, hi + 0.25), (Z, hi), arrowprops=dict(arrowstyle="->", lw=0.8, color=C_UM))
            ax.plot([Z], [hi], "_", ms=5, mew=1.0, color=C_UM)
        elif hi is None:
            ax.annotate("", (Z, lo - 0.25), (Z, lo), arrowprops=dict(arrowstyle="->", lw=0.8, color=C_UM))
            ax.plot([Z], [lo], "_", ms=5, mew=1.0, color=C_UM)
        else:
            ax.plot([Z, Z], [hi, lo], "-", lw=1.4, color=C_UM, solid_capstyle="butt", zorder=3)
            ax.plot([Z, Z], [hi, lo], "_", ms=5, mew=1.0, color=C_UM, zorder=3)
            mid.append((Z, 0.5 * (hi + lo)))
    if mid:
        z, m = zip(*sorted(mid))
        ax.plot(z, m, ":", lw=1.0, color=C_UM, zorder=2)
    if not inset:
        ax.fill_betweenx([-2.62, -2.30], -1.10, -1.05, color="0.88", lw=0, zorder=0)  # peak -> k=0 at the transition
    # symmetric -> uniform
    cont = U.Z >= -0.75
    ax.plot(U.Z, U.m_chi_max, "-", lw=1.0, color=C_UNI, zorder=2)
    ax.errorbar(U.Z[cont], U.m_chi_max[cont], yerr=U.m_chi_max_err[cont], fmt="o", ms=ms, color=C_UNI, zorder=3)
    ax.errorbar(U.Z[~cont], U.m_chi_max[~cont], yerr=U.m_chi_max_err[~cont], fmt="o", ms=ms, mfc="white",
                color=C_UNI, zorder=3)
    ax.plot([-0.936], [-2.449], "s", ms=ms, mfc="white", mec=C_UNI, mew=0.9, zorder=4)
    # symmetric -> lamellar
    for p in lam:
        st = {"filled": dict(mfc=C_MOD), "open": dict(mfc="white"), "edge": dict(mfc="white", alpha=0.6)}[p["kind"]]
        ax.errorbar([p["Z"]], [p["m2"]], yerr=[p["err"]], fmt="D", ms=ms, color=C_MOD, zorder=4, **st)
        if p["kind"] == "edge":
            ax.annotate("", (p["Z"], p["m2"] + (0.06 if inset else 0.12)), (p["Z"], p["m2"] + 0.01),
                        arrowprops=dict(arrowstyle="->", lw=0.7, color=C_MOD))
    for Z, hi, lo, state in NUCLEATION:
        c = C_MOD if state == "lamellae" else C_UNI
        ax.plot([Z, Z], [lo, hi], "-", lw=2.2, color=c, alpha=0.35, solid_capstyle="butt", zorder=1)
    sp = symlam_fit(lam, SL)
    if sp is not None:
        zz = np.linspace(-3.0, -1.1, 200)
        ax.plot(zz, sp(zz), "--", lw=1.0, color=C_MOD, zorder=2)
    if not inset:
        ax.plot([0], [0], "o", ms=3.5, mfc="white", mec="k", mew=0.8)


def main() -> int:
    import matplotlib.pyplot as plt

    U = uniform_line()
    lam = lamellar_points()
    UL = ulam_brackets()
    SL = slam_brackets()
    print("symmetric-lamellar brackets", SL)
    MO = moat_points()
    print("uniform-lamellar brackets", UL)
    H = pd.read_csv(ROOT / "reports" / "hartree" / "hartree_lines.csv")
    H = H[H.L == 0].sort_values("Z")
    H = H[(H.Z >= -2.3) & (H.Z <= 2.1)]
    print(U.round(4).to_string(index=False))
    for p in lam:
        print(p)

    use_prd()
    fig, (ax, bx) = plt.subplots(2, 1, figsize=figsize("single", 1.75),
                                 gridspec_kw={"height_ratios": [1.45, 1]})
    JP = junction_points()
    print(JP.sort_values(["Z", "m2"]).to_string(index=False))
    draw(ax, U, lam, H, UL=UL, MO=MO, SL=SL)
    MB = moat_bounds()
    ax.set_xlim(-3.15, 2.1)
    ax.set_ylim(-6.3, 0.25)
    ax.set_xlabel(r"$Z$")
    ax.set_ylabel(r"$m^2$")
    ax.text(1.2, -0.4, "symmetric", ha="center", fontsize=8)
    ax.text(-2.2, -0.45, "symmetric\n(moat)", ha="center", fontsize=7, color="0.3")
    ax.text(0.9, -1.6, "uniform", ha="center", fontsize=8)
    ax.text(-0.75, -3.4, "uniform", ha="center", fontsize=8)
    ax.text(-2.5, -3.7, "lamellar", ha="center", fontsize=8)
    ax.annotate("MF LP", (0, 0), (0.2, -0.2), fontsize=6.5, arrowprops=dict(arrowstyle="-", lw=0.5))
    ax.text(0.98, 0.45, "PRELIMINARY", transform=ax.transAxes, ha="right", va="bottom", fontsize=6.5, color="0.5")
    ax.text(0.02, 0.98, "(a)", transform=ax.transAxes, va="top", fontsize=8)

    zx, zy = (-1.15, -0.90), (-2.95, -2.30)
    from matplotlib.patches import Rectangle
    ax.add_patch(Rectangle((zx[0], zy[0]), zx[1] - zx[0], zy[1] - zy[0], fill=False, ec="0.5", lw=0.5, ls="--"))
    draw(bx, U, lam, H, inset=True, UL=UL, MO=MO, SL=SL, JP=JP)
    for a, ms in ((ax, 3.2), (bx, 3.6)):
        if len(MB) and len(MO):
            x0 = MO[MO.kind == "crossing"].sort_values("Z").iloc[0]
            a.plot([x0.Z, *MB.Z[::-1]], [x0.m2_moat, *MB.m2_moat[::-1]], "-.", lw=0.9, color=C_MOAT, zorder=4)
            a.plot(MB.Z, MB.m2_moat, "^", ms=ms, mfc="white", mec=C_MOAT, mew=0.8, zorder=5)
    bx.set_xlim(*zx)
    bx.set_ylim(*zy)
    bx.set_xlabel(r"$Z$")
    bx.set_ylabel(r"$m^2$")
    bx.text(0.02, 0.98, "(b)", transform=bx.transAxes, va="top", fontsize=8)
    from matplotlib.lines import Line2D as _L
    bx.legend(handles=[_L([], [], marker="o", ls="", mfc="white", mec="0.35", ms=3.2, label="symmetric"),
                       _L([], [], marker="s", ls="", mfc=C_MOD, mec=C_MOD, ms=3.2, label="lamellar"),
                       _L([], [], marker="D", ls="", mfc=C_UNI, mec=C_UNI, ms=3.2, label="uniform"),
                       _L([], [], marker="o", ls="", mfc="0.75", mec="0.5", ms=3.2, label="split")],
              fontsize=5.6, frameon=False, loc="lower right", bbox_to_anchor=(1.0, 0.0),
              handletextpad=0.2, labelspacing=0.25)
    bx.text(-1.02, -2.33, "symmetric", fontsize=7, color="0.3", va="top")
    bx.text(-0.93, -2.62, "uniform", fontsize=7, ha="right")
    bx.text(-1.14, -2.62, "lamellar", fontsize=7, color=C_MOD)

    from matplotlib.lines import Line2D
    h = [Line2D([], [], marker="o", ls="-", color=C_UNI, ms=3, label="sym–uni, continuous"),
         Line2D([], [], marker="o", ls="-", color=C_UNI, mfc="white", ms=3, label="sym–uni, order open"),
         Line2D([], [], marker="D", ls="--", color=C_MOD, ms=3, label="sym–lam, 1st order (fit)"),
         Line2D([], [], marker="s", ls="", color=C_UNI, mfc="white", ms=3, label=r"sym–uni, mixed CV ($Z_9$)"),
         Line2D([], [], lw=2.2, color=C_MOD, alpha=0.35, label="ordering onset ($L=48$)"),
         Line2D([], [], marker="_", ls="-", lw=1.4, color=C_MOD, ms=5, label="sym–lam bracket ($L=48$)"),
         Line2D([], [], marker="_", ls="-", lw=1.4, color=C_UM, ms=5, label="uni–lam bracket ($L=48$, 64)"),
         Line2D([], [], marker="^", ls="-.", color=C_MOAT, ms=3, label=r"moat crossover ($Z_{\rm eff}=0$)"),
         Line2D([], [], marker="^", ls="", color=C_MOAT, mfc="white", ms=3, label=r"moat to within $0.005$ of $m^2_c$")]
    ax.legend(handles=h, loc="lower right", fontsize=5.5, frameon=False, handlelength=1.6)
    fig.tight_layout(pad=0.3)
    save(fig, ROOT / "paper" / "figures" / "phase_diagram_prelim")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
