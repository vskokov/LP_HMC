#!/usr/bin/env python3
"""Barrier scaling at the two transitions out of the symmetric phase.

(a) Equal-height barrier Delta F/T vs L: symmetric -> uniform (M^2 umbrella, P(|M|);
    reports/transition_order/*/L*/hist_all.npz) for Z = -0.6 ... -1.05, and symmetric ->
    lamellar at Z = -2 (shell umbrella; reports/cv_umbrella/combined/Zm2/L*/analysis.json),
    with the first-order L^2 law through the Z = -2 point at L = 30.
(b) F(|M|) = -ln P(|M|) at the equal-weight mass for Z = Z_B (= -0.6 since 2026-12-22, was
    -1.0), L = 12 ... 48 (minimum of the disordered peak set to 0).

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
Z_B = -0.7   # Z of panel (b)
REP = ROOT / "reports" / "transition_order"

# Z -> {L: campaign}; the largest-statistics campaign at each (Z, L)
SOURCES = {
    -0.6: {**{L: "umbrella_binder_Zm06" for L in (12, 16, 20, 24, 32)}, 40: "ulineC__Zm0p6", 48: "ulineC__Zm0p6"},
    -0.7: {**{L: "uline07__Zm0p7" for L in (12, 16, 20, 24)},    # local uline07
           **{L: "uline07L__Zm0p7" for L in (32, 40, 48)}},  # NCShare uline07L
    -0.8: {12: "umbrella_binder_termination__Zm0p8", 16: "umbrella_binder_termination__Zm0p8",
           20: "umbrella_binder_termination__Zm0p8", 24: "uline__Zm0p8", 32: "uline__Zm0p8",
           40: "ulineC__Zm0p8", 48: "ulineC__Zm0p8"},
    -0.9: {12: "umbrella_binder_termination__Zm0p9", 16: "umbrella_binder_termination__Zm0p9",
           20: "umbrella_binder_termination__Zm0p9", 24: "uline__Zm0p9", 32: "uline__Zm0p9",
           40: "ulineC__Zm0p9", 48: "uline48__Zm0p9"},
    -0.95: {12: "umbrella_binder_termination__Zm0p95", 16: "umbrella_binder_termination__Zm0p95",
            20: "umbrella_binder_termination__Zm0p95", 24: "uline__Zm0p95", 32: "uline__Zm0p95",
            40: "uline48__Zm0p95", 48: "uline48__Zm0p95"},
    -1.0: {12: "umbrella_binder_Zm1", 16: "umbrella_binder_Zm1", 20: "umbrella_binder_Zm1",
           24: "uline_ext__Zm1", 32: "uline_ext__Zm1", 40: "uline48__Zm1", 48: "ulineJ__Zm1"},
    # Z = -1.075 L = 32: ulineC (bracketed, m2 -2.758; ulineM gave 5.79). Z = -1.05 L = 32: all 6 runs; Z = -1.075 L = 40: ulineC (bracketed, m2 -2.76; 5.90, ulineM reweighted
    # with --pad 0.02 gave 6.66)
    -1.05: {12: "ulineS__Zm1p05", 16: "ulineS__Zm1p05", 20: "ulineS__Zm1p05", 24: "uline_ext__Zm1p05", 28: "uline28__Zm1p05", 32: "uline_ext__Zm1p05", 36: "uline36__Zm1p05", 40: "ulineM__Zm1p05", 48: "ulineC__Zm1p05"},
    -1.075: {12: "ulineS__Zm1p075", 16: "ulineS__Zm1p075", 20: "ulineS__Zm1p075", 24: "uline1075__Zm1p075", 28: "uline28__Zm1p075", 32: "ulineC__Zm1p075", 36: "uline36__Zm1p075", 40: "ulineC__Zm1p075", 48: "ulineC__Zm1p075"},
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
    zcol = {-0.6: OKABE_ITO[2], -0.7: "#999933", -0.8: OKABE_ITO[5 % len(OKABE_ITO)], -0.9: OKABE_ITO[3],
            -0.95: OKABE_ITO[4], -1.0: OKABE_ITO[0], -1.05: "0.3", -1.075: "0.0"}
    marks = {-0.6: "o", -0.7: "<", -0.8: "s", -0.9: "^", -0.95: "v", -1.0: "D", -1.05: "P", -1.075: "X"}
    for Z, src in SOURCES.items():
        Ls, bars, errs = [], [], []
        for L, camp in sorted(src.items()):
            f = REP / camp / f"L{L}" / "hist_all.npz"
            if f.is_file():
                Ls.append(L)
                bars.append(equal_weight(f)[2])
                a = REP / camp / f"L{L}" / "analysis.json"   # bootstrap error of the Fig.-6 barrier
                errs.append(json.loads(a.read_text()).get("errors", {}).get("ew_barrier", 0.0) if a.is_file() else 0.0)
        print(Z, {L: f"{b:.2f}({e:.2f})" for L, b, e in zip(Ls, bars, errs)})
        if not Ls:
            continue
        pos = [(L, b) for L, b in zip(Ls, bars) if b > 0.01]
        ax.plot(*zip(*pos), marker=marks[Z], ms=3.5, lw=0.9, color=zcol[Z], mfc="white" if Z < -0.97 else zcol[Z],
                label=fr"sym–uni, $Z={Z:g}$")
        pe = [(L, b, e) for L, b, e in zip(Ls, bars, errs) if b > 0.01]
        ax.errorbar([q[0] for q in pe], [q[1] for q in pe], yerr=[min(q[2], 0.95 * q[1]) for q in pe],
                    fmt="none", ecolor=zcol[Z], elinewidth=0.7, capsize=1.5, capthick=0.6)
        for L, b in zip(Ls, bars):              # no barrier left (single peak): arrow at the axis floor
            if b <= 0.01:
                ax.annotate("", xy=(L, 0.055), xytext=(L, 0.11),
                            arrowprops=dict(arrowstyle="-|>", color=zcol[Z], lw=0.9, mutation_scale=6))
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
    ax.set_xlim(10, 52)
    ax.set_ylim(0.02, 600)
    ax.set_xticks([12, 16, 20, 24, 32, 36, 40, 48])
    ax.set_xticklabels(["12", "16", "20", "24", "32", "36", "40", "48"])
    ax.minorticks_off()
    ax.set_xlabel(r"$L$")
    ax.set_ylabel(r"$\Delta F/T$")
    ax.legend(fontsize=5.6, frameon=False, loc="upper left", bbox_to_anchor=(0.06, 1.0), ncol=2, handlelength=1.6)
    ax.text(0.03, 0.04, "(a)", transform=ax.transAxes, ha="left", va="bottom", fontsize=8)

    for L, camp in sorted(SOURCES[Z_B].items()):
        if L == 40:                       # same palette slot as L = 24; omitted for clarity
            continue
        ew = equal_weight(REP / camp / f"L{L}" / "hist_all.npz")
        m, _, bar, c, F = ew
        print(f"panel b Z={Z_B} L={L}: m2_eq={m:.4f} barrier={bar:.2f} ordered peak |M|={c[np.argmin(np.where(c > 0.3, F, np.inf))]:.3f}")
        o = np.argsort(c)
        col = "0.0" if L == 48 else lstyle(L)["color"]
        bx.plot(c[o], F[o], "-", lw=1.0, color=col, label=fr"$L={L}$")
    bx.set_xlim(0, 0.7)
    bx.set_ylim(-0.3, 4.0)
    bx.set_xlabel(r"$|M|$")
    bx.set_ylabel(r"$-\ln P(|M|)$")
    bx.legend(fontsize=6.5, frameon=False, loc="upper center", bbox_to_anchor=(0.5, 0.99), ncol=2)
    bx.text(0.02, 0.97, fr"(b) $Z={Z_B:g}$", transform=bx.transAxes, va="top", fontsize=8)
    fig.tight_layout(pad=0.3)
    save(fig, ROOT / "paper" / "figures" / "barriers")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
