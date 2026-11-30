#!/usr/bin/env python3
"""Direct-coexistence illustration: a slice phi(x, y, z=1) of L = 48 boxes, layers
perpendicular to the interfaces (x is the interface normal; the two halves meet at x = 24
and, periodically, at x = 0).

Top row, Z = -2, start half disordered / half lamellar (n = 8): start, end at m2 = -1.97
(lamellae invade), end at m2 = -1.75 (the symmetric phase invades).
Bottom row, Z = -1.45, start half uniform / half lamellar (n = 6): start, end at m2 = -4.15
(lamellae invade), end at m2 = -4.45 (the uniform phase invades).

Final fields: reports/coexistence_slices.csv (extracted from the run checkpoints).  Starts
are rebuilt with the initial-field rule of scripts/sk_symmetric.jl (noise drawn afresh).
Output: paper/figures/coexistence.{pdf,png}
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paper_style import figsize, save, use_prd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
L, LAM = 48, 4.0


def start(kind: str, Z: float, m2: float, n: int, seed: int = 1) -> np.ndarray:
    """z = 1 slice of the sk_symmetric.jl start for an even (layers-perpendicular) replica."""
    rng = np.random.default_rng(seed)
    f = 0.05 * rng.standard_normal((L, L))
    k = 2 * np.pi * n / L
    q = 4 * np.sin(k / 2) ** 2
    A = np.sqrt(max(-4 * (m2 + Z * q + q * q) / (3 * LAM), 0.09))
    u = np.sqrt(max(-m2 / LAM, 0.09))
    y = np.arange(L)
    for x in range(L):
        if x < L // 2:
            if kind == "slab":
                f[x, :] += u
        else:
            f[x, :] += A * np.cos(k * y)
    return f


def final(label: str) -> np.ndarray:
    t = pd.read_csv(ROOT / "reports" / "coexistence_slices.csv")
    t = t[t.label == label]
    f = np.zeros((L, L))
    f[t.x.values - 1, t.y.values - 1] = t.phi.values
    return f


def main() -> int:
    import matplotlib.pyplot as plt

    use_prd()
    fig, axs = plt.subplots(2, 3, figsize=figsize("double", 0.66))
    rows = [("symslab", -2.0, 8, (-1.97, "Zm2_lam", r"$m^2=-1.97$: lamellae invade"),
             (-1.75, "Zm2_sym", r"$m^2=-1.75$: symmetric invades"), r"$Z=-2$"),
            ("slab", -1.45, 6, (-4.15, "Zm145_lam", r"$m^2=-4.15$: lamellae invade"),
             (-4.45, "Zm145_uni", r"$m^2=-4.45$: uniform invades"), r"$Z=-1.45$")]
    for i, (kind, Z, n, c1, c2, zlab) in enumerate(rows):
        panels = [(start(kind, Z, c1[0], n), "start" + (" (sym | lam)" if kind == "symslab" else " (uni | lam)")),
                  (final(c1[1]), c1[2]), (final(c2[1]), c2[2])]
        vmax = max(np.abs(p).max() for p, _ in panels)
        for j, (f, title) in enumerate(panels):
            ax = axs[i, j]
            im = ax.imshow(f.T, origin="lower", cmap="RdBu_r", vmin=-vmax, vmax=vmax,
                           extent=(0.5, L + 0.5, 0.5, L + 0.5), interpolation="nearest")
            ax.set_title(title, fontsize=7, pad=2)
            ax.set_xticks([1, 24, 48])
            ax.set_yticks([1, 24, 48])
            ax.tick_params(labelsize=6)
            if j == 0:
                ax.set_ylabel(zlab + "\n" + r"$y$", fontsize=7)
            if i == 1:
                ax.set_xlabel(r"$x$", fontsize=7)
            ax.text(0.03, 0.97, "abcdef"[3 * i + j], transform=ax.transAxes, va="top",
                    fontsize=7, color="k", bbox=dict(fc="white", ec="none", pad=0.6, alpha=0.8))
        cb = fig.colorbar(im, ax=axs[i, :].tolist(), fraction=0.02, pad=0.01)
        cb.ax.tick_params(labelsize=6)
        cb.set_label(r"$\phi$", fontsize=7)
    save(fig, ROOT / "paper" / "figures" / "coexistence")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
