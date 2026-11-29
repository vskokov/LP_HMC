#!/usr/bin/env python3
"""Binder-cumulant crossings of successive sizes from the reweighted curves of
analyze_transition_order.py (reports/transition_order/<campaign>/L*/curves.csv, group "all").

For each Z and consecutive pair (L1, L2) the crossing U4* and m2* (on the ordered side of
the U4 minimum) and the effective exponent y_eff = ln(S2/S1)/ln(L2/L1) from the slopes
S = dU4/dm2 at the crossing (y = 1/nu at a continuous transition: 1.59 for 3D Ising).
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


def main() -> int:
    rows = []
    for camp in sorted(REP.iterdir()):
        if not camp.is_dir():
            continue
        Z = campaign_z(camp.name)
        if Z is None:
            continue
        curves = {}
        for d in camp.glob("L*"):
            f = d / "curves.csv"
            if f.is_file():
                c = pd.read_csv(f)
                c = c[c.group == "all"].sort_values("m2")
                curves[int(d.name[1:])] = c
        Ls = sorted(curves)
        for L1, L2 in zip(Ls, Ls[1:]):
            a, b = curves[L1], curves[L2]
            lo, hi = max(a.m2.min(), b.m2.min()), min(a.m2.max(), b.m2.max())
            g = np.linspace(lo, hi, 4001)
            u1, u2 = np.interp(g, a.m2, a.U4), np.interp(g, b.m2, b.U4)
            # ordered side: below (more negative than) the U4 minimum of the larger L
            gmin = g[np.argmin(u2)]
            sel = g < gmin
            d = (u2 - u1)[sel]
            gs = g[sel]
            idx = np.where(np.sign(d[:-1]) != np.sign(d[1:]))[0]
            if len(idx) == 0:
                continue
            i = idx[-1]
            t = d[i] / (d[i] - d[i + 1])
            m = gs[i] + t * (gs[i + 1] - gs[i])
            U = np.interp(m, g, u1)
            s1 = np.interp(m, g, np.gradient(u1, g))
            s2 = np.interp(m, g, np.gradient(u2, g))
            y = np.log(s2 / s1) / np.log(L2 / L1) if s1 * s2 > 0 else np.nan
            rows.append(dict(campaign=camp.name, Z=Z, L1=L1, L2=L2, m2_cross=m, U4_cross=U, y_eff=y))
    out = pd.DataFrame(rows).sort_values(["Z", "L1"], ascending=[False, True])
    out.to_csv(REP / "binder_crossings.csv", index=False)
    with pd.option_context("display.width", 160):
        print(out.round(4).to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
