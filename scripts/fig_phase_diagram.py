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


def _slam_verdicts() -> pd.DataFrame:
    """Winner of every symmetric|lamellar (Z, m2) from reports/slam/replicas.csv.

    Within one box geometry (L, layer count n, i.e. one lamellar period) the vote is from the
    layers-perpendicular replicas (parallel interfaces pin, see analyze_slam.py); the parallel
    ones break a tie only if some perpendicular replica resolved.  Across periods the lamellar
    phase wins if it wins at any period (its free energy is the minimum over the period; a box
    with the wrong period squeezes the layers: n=6 boxes in L=48 near the junction, trip7/9/10),
    and the symmetric phase wins only if it wins at every period tested.  This is applied per box
    size; where L = 48 and 64 disagree (marginal masses, trip12/13) the largest box decides."""
    r = pd.read_csv(ROOT / "reports" / "slam" / "replicas.csv")
    r = r[r.complete.astype(bool)]
    r["Z"] = r.Z.round(4)
    r["n"] = r.n.fillna(-1)
    out = []
    for (Z, m2), g in r.groupby(["Z", "m2"]):
        perL = []
        for _, gl in g.groupby("L"):
            res = []
            for _, h in gl.groupby("n"):
                pe, pa = h[h.layers == "perp"], h[h.layers == "parallel"]
                lp, sp = (pe.state == "lamellar").sum(), (pe.state == "symmetric").sum()
                la, sa = (pa.state == "lamellar").sum(), (pa.state == "symmetric").sum()
                dec = lp + sp > 0
                if lp > sp or (dec and lp == sp and la > sa):
                    res.append("lamellar")
                elif sp > lp or (dec and lp == sp and sa > la):
                    res.append("symmetric")
                else:
                    res.append(None)
            perL.append("lamellar" if "lamellar" in res else
                        ("symmetric" if res and all(x == "symmetric" for x in res) else None))
        dec = {x for x in perL if x is not None}
        # sizes that disagree: the largest box decides (user, 2026-12-15)
        win = dec.pop() if len(dec) == 1 else perL[-1]
        out.append({"Z": Z, "m2": m2, "win": win})
    return pd.DataFrame(out)


def slam_brackets() -> list[tuple[float, float | None, float | None]]:
    """Symmetric <-> lamellar direct coexistence (stages slam*, junc*, trip*; L = 48, 64).

    (Z, highest m2 where the lamellar phase wins, lowest m2 above it where the symmetric phase
    wins), with the votes of _slam_verdicts.  None marks an open end.
    """
    f = ROOT / "reports" / "slam" / "replicas.csv"
    if not f.is_file():
        return []
    v = _slam_verdicts()
    out = []
    for Z, g in v.groupby("Z"):
        lam, sym = g[g.win == "lamellar"].m2, g[g.win == "symmetric"].m2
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
    fitted (single small size).  Passes within 0.01 of every bracket (largest: Z = -1.125, 0.008),
    below the 0.02-0.04 mass step of the boxes.  Smaller
    smoothing (s <= N) follows the 0.02-0.03 scatter of neighbouring brackets near Z = -1.1 and
    puts a visible kink into the line (user, 2026-12-15: keep it smooth)."""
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
        if (lo is not None and v < lo - 0.03) or (hi is not None and v > hi + 0.03):
            print(f"WARNING: sym-lam fit {v:.3f} outside bracket at Z={Zb}: ({lo}, {hi})")
    return sp


def junction_points(zmin: float = -1.105, zmax: float = -0.94) -> pd.DataFrame:
    """Winning phase at every simulated (Z, m2) near the junction, from all direct-coexistence
    boxes: symmetric|lamellar (slam), uniform|lamellar and symmetric|uniform (ulam).  Votes
    come from boxes with the layers perpendicular to the interfaces; in symmetric|uniform
    boxes (no layers) every box votes.  A slam box that ends uniformly ordered (M2 > 0.2)
    votes uniform.  Unresolved (slab) boxes do not vote.  Winner: majority; else 'mixed'.
    Where box sizes disagree, the largest box decides (user, 2026-12-15: split -> L = 64)."""
    rows = []
    s = pd.read_csv(ROOT / "reports" / "slam" / "replicas.csv")
    v = _slam_verdicts()
    lamwin = {(Z, m2) for Z, m2 in v[v.win == "lamellar"][["Z", "m2"]].itertuples(index=False)}
    for r in s.itertuples():
        if r.layers != "perp":
            continue
        st = "uniform" if r.M2 > 0.2 else r.state
        if st == "symmetric" and (round(r.Z, 4), r.m2) in lamwin:
            continue            # lamellae with a better period win here (_slam_verdicts)
        rows.append((round(r.Z, 4), r.m2, st, r.L))
    u = pd.read_csv(ROOT / "reports" / "ulam" / "replicas.csv")
    for r in u.itertuples():
        unisym = r.run.startswith("trip") and any(k in r.run for k in ("s984", "s985", "s986", "s990", "s992", "s994"))
        if r.layers != "perp" and not unisym:
            continue
        rows.append((round(r.Z, 4), r.m2, r.state, r.L))
    t = pd.DataFrame(rows, columns=["Z", "m2", "state", "L"])
    t = t[(t.Z >= zmin) & (t.Z <= zmax) & t.state.isin(["symmetric", "lamellar", "uniform"])]
    out = []
    def majority(g):
        vc = g.state.value_counts()
        return vc.index[0] if (len(vc) == 1 or vc.iloc[0] > vc.iloc[1]) else "mixed"
    for (Z, m2), g in t.groupby(["Z", "m2"]):
        win = majority(g)
        if g.L.nunique() > 1:
            per = {L: majority(h) for L, h in g.groupby("L")}
            if len(set(per.values())) > 1 and per[max(per)] != "mixed":
                win = per[max(per)]
        out.append({"Z": Z, "m2": m2, "phase": win, "n": len(g)})
    return pd.DataFrame(out)


def phase_borders(zx, zy, n=300):
    """Smooth borders between the phases in the inset (Fig. 11b, light grey; guide to the eye).

    Gaussian-kernel ridge regression of the winning phase (one-hot, +-1) of every simulated
    (Z, m2) in the inset (junction_points over the whole window; split points left out), in
    units of the box grid (dZ = 0.0125, dm2 = 0.04), kernel width 2 grid steps, ridge 0.3.
    A border is where the two largest phase scores are equal; regions farther than 2 grid
    steps from any box are left blank.  Returns (Z, m2, scores[..., 3]) for symmetric,
    lamellar, uniform.  ~10 of ~170 points, all next to a border, fall on the other side."""
    J = junction_points(zx[0] - 0.01, zx[1] + 0.01)
    J = J[J.phase != "mixed"]
    P = ["symmetric", "lamellar", "uniform"]
    sx, sy, w, lam, dmax = 0.0125, 0.04, 2.0, 0.3, 2.0
    X = np.c_[J.Z / sx, J.m2 / sy]
    Y = np.stack([(J.phase == p).astype(float) * 2 - 1 for p in P], 1)
    K = lambda A, B: np.exp(-((A[:, None, :] - B[None, :, :]) ** 2).sum(-1) / (2 * w * w))
    a = np.linalg.solve(K(X, X) + lam * np.eye(len(X)), Y)
    zz, mm = np.meshgrid(np.linspace(*zx, n), np.linspace(*zy, n))
    G = np.c_[zz.ravel() / sx, mm.ravel() / sy]
    S = (K(G, X) @ a).reshape(*zz.shape, 3)
    d = np.sqrt(((G[:, None, :] - X[None, :, :]) ** 2).sum(-1)).min(1).reshape(zz.shape)
    S[d > dmax] = np.nan
    return zz, mm, S


def draw_borders(ax, zz, mm, S):
    for i in range(3):
        for j in range(i + 1, 3):
            k = 3 - i - j
            D = np.where((S[..., i] > S[..., k]) & (S[..., j] > S[..., k]), S[..., i] - S[..., j], np.nan)
            ax.contour(zz, mm, D, [0], colors="0.72", linewidths=1.6, zorder=1)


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
    ms = 3.2 if not inset else 2.9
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
        if hi is None or lo is None:
            continue    # open bracket (e.g. Z=-1.1125, no symmetric box above): not drawn (user, 2026-12-15)
        else:
            ax.plot([Z, Z], [lo, hi], "-", lw=1.4, color=C_MOD, solid_capstyle="butt", zorder=3)
            ax.plot([Z, Z], [lo, hi], "_", ms=5, mew=1.0, color=C_MOD, zorder=3)
            slmid.append((Z, 0.5 * (lo + hi)))
    if MO is not None and len(MO):
        cr, sh = MO[MO.kind == "crossing"], MO[MO.kind == "shift"]
        ax.plot(MO.Z, MO.m2_moat, "-.", lw=0.9, color=C_MOAT, zorder=4)
        ax.errorbar(cr.Z, cr.m2_moat, yerr=cr["sys"].fillna(0), fmt="^", ms=ms, color=C_MOAT, zorder=4)
        ax.errorbar(sh.Z, sh.m2_moat, xerr=sh["Z_err"], fmt="^", ms=ms, color=C_MOAT, zorder=4)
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
    # symmetric -> uniform
    ax.plot(U.Z, U.m_chi_max, "-", lw=1.0, color=C_UNI, zorder=2)
    ax.errorbar(U.Z, U.m_chi_max, yerr=U.m_chi_max_err, fmt="o", ms=ms, color=C_UNI, zorder=3)
    # symmetric -> lamellar
    # symmetric -> lamellar: L=48 direct-coexistence brackets (above) and the smooth fit; the
    # umbrella equal-height masses (L <= 30) enter the fit only and are discussed in the text.
    sp = symlam_fit(lam, SL)
    if sp is not None:
        zz = np.linspace(-3.0, -1.1, 200)
        ax.plot(zz, sp(zz), "--", lw=1.0, color=C_MOD, zorder=2)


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
    # (b) is an inset of (a), placed in the uniform phase above the legend (NM, 2026-12-22)
    fig, ax = plt.subplots(figsize=figsize("single", 1.08))
    bx = ax.inset_axes([0.485, 0.235, 0.505, 0.40])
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
    ax.text(-2.5, -3.7, "lamellar", ha="center", fontsize=8)
    ax.text(0.02, 0.98, "(a)", transform=ax.transAxes, va="top", fontsize=8)

    zx, zy = (-1.16, -0.90), (-3.03, -2.26)
    from matplotlib.patches import Rectangle
    draw(bx, U, lam, H, inset=True, UL=UL, MO=MO, SL=SL, JP=JP)
    draw_borders(bx, *phase_borders(zx, zy))
    for a, ms in ((ax, 3.2), (bx, 2.9)):
        if len(MB) and len(MO):
            x0 = MO[MO.kind == "crossing"].sort_values("Z").iloc[0]
            a.plot([x0.Z, *MB.Z[::-1]], [x0.m2_moat, *MB.m2_moat[::-1]], "-.", lw=0.9, color=C_MOAT, zorder=4)
    bx.set_xlim(*zx)
    bx.set_ylim(*zy)
    bx.tick_params(labelsize=5, pad=1.5, length=2)
    bx.set_xticks([-1.15, -1.1, -1.05, -1.0, -0.95])
    bx.set_xticklabels(["", "$-1.1$", "", "$-1.0$", ""])
    bx.set_yticks([-3.0, -2.8, -2.6, -2.4])
    bx.text(0.98, 0.98, "(b)", transform=bx.transAxes, va="top", ha="right", fontsize=6.5)
    ax.indicate_inset_zoom(bx, edgecolor="0.5", lw=0.5)
    from matplotlib.lines import Line2D as _L
    bx.legend(handles=[_L([], [], marker="o", ls="", mfc="white", mec="0.35", ms=3.2, label="symmetric"),
                       _L([], [], marker="s", ls="", mfc=C_MOD, mec=C_MOD, ms=3.2, label="lamellar"),
                       _L([], [], marker="D", ls="", mfc=C_UNI, mec=C_UNI, ms=3.2, label="uniform")]
              + ([_L([], [], marker="o", ls="", mfc="0.75", mec="0.5", ms=3.2, label="split")]
                 if (JP.phase == "mixed").any() else []),
              fontsize=4.6, frameon=False, loc="lower right", bbox_to_anchor=(1.0, 0.0),
              handletextpad=0.1, labelspacing=0.15, borderpad=0.2, markerscale=0.8)
    bx.text(-1.02, -2.31, "symmetric", fontsize=5.5, color="0.3", va="top")
    bx.text(-0.93, -2.66, "uniform", fontsize=5.5, ha="right")
    bx.text(-1.158, -2.655, "lamellar", fontsize=5, color=C_MOD)

    from matplotlib.lines import Line2D
    h = [Line2D([], [], marker="o", ls="-", color=C_UNI, ms=3, label="symmetric–uniform"),
         Line2D([], [], marker="_", ls="--", lw=1.0, color=C_MOD, ms=5, label="symmetric–lamellar"),
         Line2D([], [], marker="_", ls=":", lw=1.0, color=C_UM, ms=5, label="uniform–lamellar"),
         Line2D([], [], marker="^", ls="-.", color=C_MOAT, ms=3, label=r"moat crossover ($Z_{\rm eff}=0$)")]
    ax.legend(handles=h, loc="lower right", fontsize=5.5, frameon=False, handlelength=1.6)
    fig.tight_layout(pad=0.3)
    save(fig, ROOT / "paper" / "figures" / "phase_diagram_prelim")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
