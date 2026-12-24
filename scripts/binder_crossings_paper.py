#!/usr/bin/env python3
"""Binder-cumulant crossings of successive sizes from the reweighted curves of
analyze_transition_order.py (reports/transition_order/<campaign>/L*/curves.csv, group "all").

For each Z and consecutive pair (L1, L2) the crossing U4* and m2* (on the ordered side of
the U4 minimum) and the effective exponent y_eff = ln(S2/S1)/ln(L2/L1) from the slopes
S = dU4/dm2 at the crossing (y = 1/nu at a continuous transition: 1.59 for 3D Ising).
Errors of m2* and U4* propagate the bootstrap errors U4_err of the two (independent) curves
through the linear crossing: dm = sqrt(e1^2+e2^2)/|S2-S1|, dU = sqrt((S2 e1)^2+(S1 e2)^2)/|S2-S1|.
Output: reports/transition_order/binder_crossings.csv
"""
from __future__ import annotations
import re
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REP = ROOT / "reports" / "transition_order"


def zval(name: str) -> float:
    t = re.search(r"Z(m?)([0-9p]+)$", name)
    v = float(t.group(2).replace("p", ".")) if "p" in t.group(2) or len(t.group(2)) == 1 else float(t.group(2))
    if t.group(2) == "m06": v = 0.6
    return -v if t.group(1) else v


def campaign_z(name: str) -> float | None:
    m = re.search(r"Z(m?)(\d+)(?:p(\d+))?$", name)
    if not m:
        return None
    s = m.group(2) + ("." + m.group(3) if m.group(3) else "")
    if name.endswith("Zm06"):
        s = "0.6"
    v = float(s)
    return -v if m.group(1) else v


# Fixed size pairs formed across campaigns at the same Z (pooled curves), so that one pair can
# be shown at every Z (fig_binder panel b, user 2026-12-22).
POOLED_PAIRS = [(16, 20), (20, 24), (24, 32), (32, 48)]


def crossing(a: pd.DataFrame, b: pd.DataFrame, L1: int, L2: int):
    """Crossing of U4(L1) and U4(L2) on the ordered side; None if there is none.

    Takes the sign change closest to the ordered (most negative m2) end. Before 2026-12-22 the
    last one was taken, which on the Ising side, where U4 has no minimum, picked noise in the
    disordered tail (U4 ~ 0.01-0.07 at Z = 1.25, 0.5, 0, -0.5)."""
    lo, hi = max(a.m2.min(), b.m2.min()), min(a.m2.max(), b.m2.max())
    if hi <= lo:
        return None
    g = np.linspace(lo, hi, 4001)
    u1, u2 = np.interp(g, a.m2, a.U4), np.interp(g, b.m2, b.U4)
    # ordered side: below (more negative than) the U4 minimum of the larger L
    gmin = g[np.argmin(u2)]
    sel = g < gmin
    d = (u2 - u1)[sel]
    gs = g[sel]
    idx = np.where(np.sign(d[:-1]) != np.sign(d[1:]))[0]
    if len(idx) == 0:
        return None
    i = idx[0]
    t = d[i] / (d[i] - d[i + 1])
    m = gs[i] + t * (gs[i + 1] - gs[i])
    U = np.interp(m, g, u1)
    s1 = np.interp(m, g, np.gradient(u1, g))
    s2 = np.interp(m, g, np.gradient(u2, g))
    e1 = np.interp(m, a.m2, a.U4_err) if "U4_err" in a else np.nan
    e2 = np.interp(m, b.m2, b.U4_err) if "U4_err" in b else np.nan
    ds = abs(s2 - s1)
    m_err = np.hypot(e1, e2) / ds if ds > 0 else np.nan
    U_err = np.hypot(s2 * e1, s1 * e2) / ds if ds > 0 else np.nan
    y = np.log(s2 / s1) / np.log(L2 / L1) if s1 * s2 > 0 else np.nan
    return dict(L1=L1, L2=L2, m2_cross=m, U4_cross=U, y_eff=y, m2_cross_err=m_err, U4_cross_err=U_err)


def load(camp: Path) -> dict:
    curves = {}
    for d in camp.glob("L*"):
        f = d / "curves.csv"
        if f.is_file():
            c = pd.read_csv(f)
            curves[int(d.name[1:])] = c[c.group == "all"].sort_values("m2")
    return curves


def main() -> int:
    rows, byz = [], {}
    for camp in sorted(REP.iterdir()):
        if not camp.is_dir():
            continue
        Z = campaign_z(camp.name)
        if Z is None:
            continue
        curves = load(camp)
        for L, c in curves.items():
            byz.setdefault(round(Z, 5), {}).setdefault(L, []).append((camp.name, c))
        Ls = sorted(curves)
        for L1, L2 in zip(Ls, Ls[1:]):
            r = crossing(curves[L1], curves[L2], L1, L2)
            if r is not None:
                rows.append(dict(campaign=camp.name, Z=Z, pooled=False, **r))
    for Z, cz in byz.items():
        for L1, L2 in POOLED_PAIRS:
            for ca, a in cz.get(L1, []):
                for cb, b in cz.get(L2, []):
                    if ca == cb and not [l for l in cz if L1 < l < L2 and any(n == ca for n, _ in cz[l])]:
                        continue                      # same-campaign consecutive pair: already above
                    r = crossing(a, b, L1, L2)
                    if r is not None:
                        rows.append(dict(campaign=ca if ca == cb else f"{ca}|{cb}", Z=Z, pooled=True, **r))
    out = pd.DataFrame(rows).sort_values(["Z", "L1"], ascending=[False, True])
    out.to_csv(REP / "binder_crossings.csv", index=False)
    with pd.option_context("display.width", 160):
        print(out.round(4).to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
