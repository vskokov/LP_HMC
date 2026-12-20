#!/usr/bin/env python3
"""Lamellar order near the junction (qlro0, qlro10): Bragg weight A^2(L) and layer strain c/B(L).

(a) A^2 = 4 S(k0)/V from the time-averaged Bragg window (spec.csv) versus L, normalized to the
    smallest box of each series, with the harmonic-smectic slope L^-eta of each series (eta from the
    phase-mode fit, mean over the series) and the flat deep-phase series at (Z, m2) = (-2, -3).
(b) c/B from the same fit: c/B > 0 means the box compresses the layers.
Also writes reports/qlro/junction_table.csv and prints LaTeX rows for the paper table.
The phase-mode fit is scripts/fit_lamellar_spec_online.py (parsed from its output).
"""
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paper_style import OKABE_ITO, figsize, save, use_prd  # noqa: E402
from fig_lamellar_order import deep  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "runs" / "cv_umbrella"
Z8 = -8 * np.sin(np.pi / 8) ** 2
SERIES = [  # (label, Z, m2, glob, nominal period)
    (r"$Z_8$, period 10", Z8, -2.50, "qlro0/Zm1p1716/L*/*", 10),
    (r"$Z=-1.1$, period 10", -1.1, -2.48, "qlro10/Zm1p1/L*/*", 10),
    (r"$Z=-1.1$, period 11", -1.1, -2.48, "qlro0/Zm1p1/L*/*", 11),
]
PAT = re.compile(r"L=\s*(\d+) n0=\s*(\d+) per=\s*([\d.]+) .*A2=([\d.]+) B/BMF=([\d.]+)\((\d+)\) "
                 r"K/KMF=([\d.]+)\((\d+)\) c/B=([+-][\d.]+)\((\d+)\) q_pref=([\d.]+) per_pref=([\d.]+) eta=([\d.]+)")


def err(val: str, e: str) -> float:
    dec = len(val.split(".")[1]) if "." in val else 0
    return int(e) * 10 ** (-dec)


def peak_sem(run: Path) -> float:
    """Relative error of S(k0): scatter of the block means (last 80 %, peak blocks only)."""
    d = pd.read_csv(run / "spec.csv", comment="#")
    nb = d.block.max()
    d = d[(d.block > 0.2 * nb) & (d.nsamp > 0)]
    d = d[d.n0 == d.n0.mode()[0]]
    pk = d[(d.dz == 0) & (d.p1 == 0) & (d.p2 == 0)].groupby(["block"]).S.mean()
    return pk.std(ddof=1) / np.sqrt(len(pk)) / pk.mean()


def table() -> pd.DataFrame:
    rows = []
    for lab, Z, m2, g, per in SERIES:
        runs = sorted(RUNS.glob(g))
        out = subprocess.run([sys.executable, str(ROOT / "scripts/fit_lamellar_spec_online.py"), *map(str, runs)],
                             capture_output=True, text=True, check=True).stdout
        for run, line in zip([r for r in runs if (r / "spec.csv").exists()], out.strip().splitlines()):
            m = PAT.search(line)
            L, n0 = int(m[1]), int(m[2])
            if abs(L / n0 - per) > 0.01:       # the box changed its layer count during the run
                print(f"skip {run.relative_to(RUNS)}: period {L / n0:.2f} != {per}")
                continue
            A2 = float(m[4])
            rows.append({"series": lab, "Z": Z, "m2": m2, "period": per, "L": L, "A2": A2,
                         "dA2": A2 * peak_sem(run), "B": float(m[5]), "dB": err(m[5], m[6]),
                         "K": float(m[7]), "dK": err(m[7], m[8]), "cB": float(m[9]), "dcB": err(m[9], m[10]),
                         "per_pref": float(m[12]), "eta": float(m[13])})
    return pd.DataFrame(rows).sort_values(["period", "Z", "L"], ascending=[True, False, True])


def main() -> int:
    import matplotlib.pyplot as plt

    t = table()
    out = ROOT / "reports" / "qlro"
    out.mkdir(parents=True, exist_ok=True)
    t.to_csv(out / "junction_table.csv", index=False)

    use_prd()
    fig, (ax, bx) = plt.subplots(1, 2, figsize=figsize("double", 0.34))
    cols, marks = [OKABE_ITO[0], OKABE_ITO[1], OKABE_ITO[2]], ["o", "s", "D"]
    for (lab, Z, m2, g, per), c, mk in zip(SERIES, cols, marks):
        s = t[t.series == lab]
        L, A, dA = s.L.values, s.A2.values, s.dA2.values
        p, cov = np.polyfit(np.log(L), np.log(A), 1, cov=True) if len(L) > 2 else (np.polyfit(np.log(L), np.log(A), 1), np.zeros((2, 2)))
        print(f"{lab}: eta_eff = {-p[0]:.3f}({np.sqrt(cov[0, 0]):.3f}), smectic eta = {s.eta.mean():.2f}")
        ax.errorbar(L, A / A[0], yerr=dA / A[0], fmt=mk + "-", ms=3.5, lw=0.9, color=c)
        x = np.linspace(L[0], L[-1], 50)
        ax.plot(x, (x / L[0]) ** (-s.eta.mean()), "--", lw=0.8, color=c)
        bx.errorbar(L, s.cB, yerr=s.dcB, fmt=mk + "-", ms=3.5, lw=0.9, color=c,
                    label=lab + fr" ($\eta_{{\rm eff}}={-p[0]:.2f}$, $\eta={s.eta.mean():.2f}$)")
    z2 = deep("Zm2")
    z2 = z2[z2.L >= 24]
    ax.errorbar(z2.L, z2.P / z2.P.iloc[0], yerr=z2.dP / z2.P.iloc[0], fmt="v:", ms=3.2, lw=0.8, color="0.45",
                label=r"deep phase, $(Z,m^2)=(-2,-3)$")
    ax.plot([], [], "--", color="0.3", lw=0.8, label=r"harmonic smectic $L^{-\eta}$")
    for a in (ax, bx):
        a.set_xscale("log")
        a.minorticks_off()
        a.set_xticks([24, 36, 48, 72, 100, 120])
        a.set_xticklabels(["24", "36", "48", "72", "100", "120"])
        a.set_xlabel(r"$L$")
    ax.set_yscale("log")
    ax.set_ylabel(r"$A^2(L)/A^2(L_{\min})$")
    ax.set_yticks([0.7, 0.8, 0.9, 1.0])
    ax.set_yticklabels(["0.7", "0.8", "0.9", "1.0"])
    ax.legend(fontsize=5.8, frameon=False, loc="lower left")
    bx.set_ylabel(r"layer strain $c/B$")
    bx.set_ylim(-0.02, 0.2)
    bx.axhline(0, color="0.6", lw=0.5)
    bx.set_xlim(40, 130)
    bx.legend(fontsize=5.6, frameon=False, loc="lower left")
    ax.text(0.97, 0.95, "(a)", transform=ax.transAxes, ha="right", va="top", fontsize=8)
    bx.text(0.03, 0.95, "(b)", transform=bx.transAxes, ha="left", va="top", fontsize=8)
    fig.tight_layout()
    save(fig, ROOT / "paper" / "figures" / "qlro_junction")

    for _, r in t.iterrows():
        z = r"$Z_8$" if abs(r.Z - Z8) < 1e-3 else f"${r.Z:g}$"
        print(f"{z} & ${r.period:.0f}$ & ${r.L:.0f}$ & ${r.A2:.3f}({max(1, round(r.dA2 * 1000))})$ & "
              f"${r.B:.3f}$ & ${r.K:.2f}$ & ${r.cB:.3f}({max(1, round(r.dcB * 1000))})$ & "
              f"${r.per_pref:.1f}$ & ${r.eta:.2f}$\\\\")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
