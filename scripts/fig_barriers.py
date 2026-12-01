#!/usr/bin/env python3
"""Barrier scaling at the two transitions out of the symmetric phase.

(a) Equal-height barrier Delta F/T vs L (with Z = 1, Ising, for reference): symmetric -> uniform (M^2 umbrella, P(|M|);
    reports/transition_order/*/L*/hist_all.npz) for Z = -0.6 ... -1.05, and symmetric ->
    lamellar at Z = -2 (shell umbrella; reports/cv_umbrella/combined/Zm2/L*/analysis.json),
    with the first-order L^2 law through the Z = -2 point at L = 30.
(b) F(|M|) = -ln P(|M|) at the equal-weight mass for Z = -0.95, L = 12 ... 32 (minimum of
    the disordered peak set to 0).

The equal-height mass is where min F(|M| < 0.2) = min F(|M| > 0.5); the barrier is the
maximum of F between the two minima, measured from them.
Output: paper/figures/barriers.{pdf,png}
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paper_style import OKABE_ITO, figsize, lstyle, save, use_prd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
REP = ROOT / "reports" / "transition_order"

# Z -> {L: campaign}; the largest-statistics campaign at each (Z, L)
SOURCES = {
    -0.6: {L: "umbrella_binder_Zm06" for L in (12, 16, 20, 24, 32)},
    -0.8: {12: "umbrella_binder_termination__Zm0p8", 16: "umbrella_binder_termination__Zm0p8",
           20: "umbrella_binder_termination__Zm0p8", 24: "uline__Zm0p8", 32: "uline__Zm0p8"},
    -0.9: {12: "umbrella_binder_termination__Zm0p9", 16: "umbrella_binder_termination__Zm0p9",
           20: "umbrella_binder_termination__Zm0p9", 24: "uline__Zm0p9", 32: "uline__Zm0p9"},
    -0.95: {12: "umbrella_binder_termination__Zm0p95", 16: "umbrella_binder_termination__Zm0p95",
            20: "umbrella_binder_termination__Zm0p95", 24: "uline__Zm0p95", 32: "uline__Zm0p95"},
    -1.0: {12: "umbrella_binder_Zm1", 16: "umbrella_binder_Zm1", 20: "umbrella_binder_Zm1",
           24: "uline_ext__Zm1"},
    -1.05: {24: "uline_ext__Zm1p05"},
}


def equal_weight(path: Path):
    d = np.load(path)
    m, c, H = d["m"], np.abs(d["centers"]), d["hist"]
    best = None
    for i in range(len(m)):
        if H[i].sum() <= 0:
            continue
        with np.errstate(divide="ignore"):
            F = -np.log(H[i] / H[i].sum())
        a, b = c < 0.2, c > 0.5
        fa, fb = np.min(np.where(a, F, np.inf)), np.min(np.where(b, F, np.inf))
        if not (np.isfinite(fa) and np.isfinite(fb)):
            continue
        if best is None or abs(fa - fb) < abs(best[1]):
            ia, ib = np.argmin(np.where(a, F, np.inf)), np.argmin(np.where(b, F, np.inf))
            seg = F[min(ia, ib):max(ia, ib) + 1]
            bar = np.max(seg[np.isfinite(seg)]) - max(fa, fb)
            best = (m[i], fa - fb, bar, c, F - fa)
    return best


def main() -> int:
    import matplotlib.pyplot as plt

    use_prd()
    fig, (ax, bx) = plt.subplots(1, 2, figsize=figsize("double", 0.36))
    zcol = {-0.6: OKABE_ITO[2], -0.8: OKABE_ITO[5 % len(OKABE_ITO)], -0.9: OKABE_ITO[3],
            -0.95: OKABE_ITO[4], -1.0: OKABE_ITO[0], -1.05: "0.3"}
    marks = {-0.6: "o", -0.8: "s", -0.9: "^", -0.95: "v", -1.0: "D", -1.05: "P"}
    for Z, src in SOURCES.items():
        Ls, bars = [], []
        for L, camp in sorted(src.items()):
            f = REP / camp / f"L{L}" / "hist_all.npz"
            if f.is_file():
                Ls.append(L)
                bars.append(equal_weight(f)[2])
        print(Z, dict(zip(Ls, np.round(bars, 2))))
        ax.plot(Ls, bars, marker=marks[Z], ms=3.5, lw=0.9, color=zcol[Z], mfc="white" if Z < -0.97 else zcol[Z],
                label=(r"uni–lam, $Z=-1.05$" if Z < -1.02 else fr"sym–uni, $Z={Z:g}$"))
    # Reference: Z = 1 (3D Ising).  P(|M|) has no disordered peak there; the only barrier is
    # the dip at M = 0 between the ordered peaks, F(0) - F(peak), taken at the Binder
    # crossing m2* = -0.7878.  It tends to a constant at a continuous transition.
    Lr, dip = [], []
    for L in (8, 12, 16, 20, 24):
        d = np.load(REP / "umbrella_binder_Z1" / f"L{L}" / "hist_all.npz")
        i = int(np.argmin(np.abs(d["m"] + 0.7878)))
        h, c = d["hist"][i], np.abs(d["centers"])
        F = -np.log(np.maximum(h, 1e-300) / h.max())
        Lr.append(L); dip.append(float(F[np.argmin(c)]))
    print(1.0, dict(zip(Lr, np.round(dip, 2))))
    ax.plot(Lr, dip, "o--", ms=3.2, lw=0.9, color="0.45", mfc="white",
            label=r"$Z=1$ (Ising), dip at $M=0$")
    Ls, bars = [], []
    for L in (12, 18, 24, 30, 36):
        f = ROOT / "reports" / "cv_umbrella" / "combined" / "Zm2" / f"L{L}" / "analysis.json"
        if f.is_file():
            c = json.loads(f.read_text())["summary"].get("coexistence") or {}
            if "barrier" in c:
                Ls.append(L)
                bars.append(c["barrier"])
    print(-2.0, dict(zip(Ls, np.round(bars, 2))))
    ax.plot(Ls, bars, marker="o", ms=3.5, lw=1.1, color=OKABE_ITO[1], label=r"sym–lam, $Z=-2$")
    x = np.array([10, 50.0])
    ax.plot(x, bars[-1] * (x / Ls[-1]) ** 2, ":", lw=0.8, color=OKABE_ITO[1], label=r"$\propto L^2$")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(7, 50)
    ax.set_ylim(0.15, 150)
    ax.set_xticks([8, 12, 16, 20, 24, 32, 48])
    ax.set_xticklabels(["8", "12", "16", "20", "24", "32", "48"])
    ax.minorticks_off()
    ax.set_xlabel(r"$L$")
    ax.set_ylabel(r"$\Delta F/T$")
    ax.legend(fontsize=5.6, frameon=False, loc="upper left", bbox_to_anchor=(0.06, 1.0), ncol=2, handlelength=1.6)
    ax.text(0.97, 0.04, "(a)", transform=ax.transAxes, ha="right", va="bottom", fontsize=8)

    for L, camp in sorted(SOURCES[-0.95].items()):
        ew = equal_weight(REP / camp / f"L{L}" / "hist_all.npz")
        m, _, bar, c, F = ew
        o = np.argsort(c)
        st = lstyle(L)
        bx.plot(c[o], F[o], "-", lw=1.0, color=st["color"], label=fr"$L={L}$")
    bx.set_xlim(0, 1.0)
    bx.set_ylim(-1, 9)
    bx.set_xlabel(r"$|M|$")
    bx.set_ylabel(r"$-\ln P(|M|)$")
    bx.legend(fontsize=6.5, frameon=False, loc="center right")
    bx.text(0.02, 0.97, r"(b) $Z=-0.95$", transform=bx.transAxes, va="top", fontsize=8)
    fig.tight_layout(pad=0.3)
    save(fig, ROOT / "paper" / "figures" / "barriers")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
