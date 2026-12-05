#!/usr/bin/env python3
"""Overview: equilibrium configurations of the four regimes, L = 48.

Top row: slice phi(x, y, z=1) of one replica after 5000 thermalization + 5000 sampling sweeps
(plain HMC, runs/cv_umbrella/snap):
  symmetric        (Z, m2) = (1, -0.5),  random start
  symmetric, moat  (Z, m2) = (-2, -1.6), random start
  lamellar         (Z, m2) = (-2, -3),   lamellar start (n = 8)
  uniform          (Z, m2) = (1, -1.2),  uniform start
Bottom row: power |phi~(k_x, k_y)|^2 of the same 2D slice, averaged over the 4 replicas
(only z = 1 is extracted), log scale; the Bragg spots of the lamellar panel lie above the
colour range, and the k = 0 mode of the uniform panel (M^2 L^2) is masked (grey).

Input: reports/overview_slices.csv (extracted from the checkpoints with a JLD2 reader).
Output: paper/figures/overview.{pdf,png}
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paper_style import figsize, save, use_prd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
L = 48
PANELS = [("sym", r"symmetric", r"$Z=1$, $m^2=-0.5$"),
          ("moat", r"symmetric, moat", r"$Z=-2$, $m^2=-1.6$"),
          ("lam", r"lamellar", r"$Z=-2$, $m^2=-3$"),
          ("uni", r"uniform", r"$Z=1$, $m^2=-1.2$")]


def field(t: pd.DataFrame, label: str, rep: int) -> np.ndarray:
    s = t[(t.label == label) & (t.replica == rep)]
    f = np.zeros((L, L))
    f[s.x.values - 1, s.y.values - 1] = s.phi.values
    return f


def stripe_contrast(f: np.ndarray) -> float:
    """Power in the strongest non-zero mode of the slice (to pick a replica with in-plane layers)."""
    p = np.abs(np.fft.fft2(f - f.mean())) ** 2
    return p.max()


def main() -> int:
    import matplotlib.pyplot as plt

    t = pd.read_csv(ROOT / "reports" / "overview_slices.csv")
    use_prd()
    fig, axs = plt.subplots(2, 4, figsize=figsize("double", 0.56),
                            gridspec_kw={"height_ratios": [1, 1]})
    vmax = 1.6
    kk = np.fft.fftshift(np.fft.fftfreq(L)) * 2 * np.pi
    for j, (lab, name, par) in enumerate(PANELS):
        reps = sorted(t[t.label == lab].replica.unique())
        rep = max(reps, key=lambda r: stripe_contrast(field(t, lab, r))) if lab == "lam" else reps[0]
        f = field(t, lab, rep)
        ax = axs[0, j]
        im = ax.imshow(f.T, origin="lower", cmap="RdBu_r", vmin=-vmax, vmax=vmax,
                       extent=(0.5, L + 0.5, 0.5, L + 0.5), interpolation="nearest")
        ax.set_title(name + "\n" + par, fontsize=7, pad=2)
        ax.set_xticks([1, 24, 48])
        ax.set_yticks([1, 24, 48])
        ax.tick_params(labelsize=6)
        ax.set_xlabel(r"$x$", fontsize=7, labelpad=1)
        if j == 0:
            ax.set_ylabel(r"$y$", fontsize=7)
        ax.text(0.03, 0.97, "abcd"[j], transform=ax.transAxes, va="top", fontsize=7,
                bbox=dict(fc="white", ec="none", pad=0.6, alpha=0.8))

        P = np.zeros((L, L))
        for r in reps:
            g = field(t, lab, r)
            P += np.abs(np.fft.fft2(g)) ** 2 / L**2
        P /= len(reps)
        P[0, 0] = np.nan if lab == "uni" else P[0, 0]     # uniform: the k = 0 peak is M^2 L^2
        P = np.fft.fftshift(P)
        bx = axs[1, j]
        cm = plt.get_cmap("magma").copy()
        cm.set_bad("0.55")                            # removed k = 0 point (uniform panel)
        dk = kk[1] - kk[0]
        im2 = bx.imshow(np.log10(P).T, origin="lower", cmap=cm, vmin=-2.5, vmax=1.5,
                        extent=(kk[0] - dk / 2, kk[-1] + dk / 2, kk[0] - dk / 2, kk[-1] + dk / 2),
                        interpolation="nearest")
        bx.set_xlim(-np.pi, np.pi)
        bx.set_ylim(-np.pi, np.pi)
        bx.set_xticks([-np.pi, 0, np.pi])
        bx.set_xticklabels([r"$-\pi$", "0", r"$\pi$"])
        bx.set_yticks([-np.pi, 0, np.pi])
        bx.set_yticklabels([r"$-\pi$", "0", r"$\pi$"])
        bx.tick_params(labelsize=6)
        bx.set_xlabel(r"$k_x$", fontsize=7, labelpad=1)
        if j == 0:
            bx.set_ylabel(r"$k_y$", fontsize=7)
        if lab in ("moat", "lam"):                  # bare moat radius: k^2 = -Z/2 = 1
            th = np.linspace(0, 2 * np.pi, 200)
            bx.plot(np.cos(th), np.sin(th), ":", lw=0.6, color="w")
        bx.text(0.03, 0.97, "efgh"[j], transform=bx.transAxes, va="top", fontsize=7,
                bbox=dict(fc="white", ec="none", pad=0.6, alpha=0.8))
        print(lab, "replica", rep, "mean", round(f.mean(), 3), "std", round(f.std(), 3))
    cb = fig.colorbar(im, ax=axs[0, :].tolist(), fraction=0.015, pad=0.01)
    cb.ax.tick_params(labelsize=6)
    cb.set_label(r"$\phi$", fontsize=7)
    cb2 = fig.colorbar(im2, ax=axs[1, :].tolist(), fraction=0.015, pad=0.01, extend="max")
    cb2.ax.tick_params(labelsize=6)
    cb2.set_label(r"$\log_{10}|\tilde\phi_{k}|^2/L^2$", fontsize=7)
    save(fig, ROOT / "paper" / "figures" / "overview")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
