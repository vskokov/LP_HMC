#!/usr/bin/env python3
"""GPU campaign driver for the quadratic-CV umbrella runs (scripts/cv_umbrella.jl).

Stages (each a manifest under runs/cv_umbrella/<stage>/manifest.csv):

  s2_zm2       symmetric->lamellar coexistence at Z=-2 (period p=6), L=18,24,30;
               shell CV on khat^2=1, ladder and kappa scaled from the L=12/18 pilots.
  s2_zm1172    Z=-8 sin^2(pi/8) (p=8): mass pilots at L=16, then production
               (add masses with --m2 once the pilot coexistence point is known).
  lro          unbiased lamellar-phase runs for S(q*) vs L (kappa=0, independent
               replicas, lamellar start, no transport gate): Z=-2 (p=6) and Z=-4 (p=4).
  s2_zm1172_prod  p=8 production, L=16/24/32, two masses per L around the pilot
               transition m2 ~ -2.5 (L=16).
  s2_zm2_ext   Z=-2: L=36 (two masses) + second seeds at L=24/30.
  p9_pilot     p=9 (Z=-0.9358) shell-CV pilots at L=18, four masses (meeting region).
  p9_mixed     p=9 pilots on the mixed coordinate s = M^2 - 2 P_shell (L=18, four
               masses): the shell ladder could not cross the uniform(P~0)/modulated gap
               at m2 <= -2.5 (checkpoint diagnostic 2026-11-20).
  p8_shift     r5: p=8 shell CV at L=24/32 at the corrected (lower) masses.
  p8_mixed     r5: p=8 mixed CV (L=16/24, m2=-2.6..-3.0): uniform vs lamellar vs symmetric.
  p9_L27       r5: p=9 mixed CV at L=27 (second size for the L=18 coexistence).
  b8, b13      r8: band-CV symmetric->lamellar umbrellas at Z=-1.1716 (band 0.36-0.62) and
               Z=-1.3 (band 0.37-0.70), L=20/28/32, bands from the measured S(k) peak.
  bline        r10: re-placed b8/b13 masses (L20/28/32 near m2 = -2.34..-2.40).
  b8_mixed     r8: mixedband s = M^2 - 2 P_band at Z=-1.1716, L=20/28: uniform vs lamellar.
  uline_ext    r8: M^2 CV at Z=-1.0, -1.05 (renormalized moat closes), L=24/32.
  zeff2        r8: deeper unbiased S(k) points at Z=-1.5, -1.3, -1.1716 (L=48).
  zeff         r7: unbiased symmetric-phase S(k) (scripts/sk_symmetric.jl) on a (Z, m2) grid
               approaching the transitions, L=48 (+32/64 near m2_c): Z_eff(Z, m2), k2*.
  uline        uniform-line gap fill near the termination (M^2 CV): Z=-0.80..-0.95,
               L=24/32, 3 masses x ordered/disordered starts (gate G1).
  validate     cluster acceptance run: the local reference s2 point (Z=-2, L=12,
               m2=-1.73) with a new seed; compare with reports/cv_umbrella/s2/Zm2/L12.

Backends: ``--backend tsp`` (local A6000, task-spooler) or ``--backend slurm``
(scripts/slurm_backend.py, config configs/hpc/hazel.json; default when ``sbatch``
is on PATH).  Slurm jobs run <=2 h, checkpoint (exit 75) and resubmit themselves.
Set LP_HMC_RUNS to put run directories on cluster scratch/project storage.

Scaling rules (reference: L=12, eps=0.039, nlf=26, kappa=2e4, 72 windows):
  eps ~ L^-3/4 (HMC volume scaling), nlf keeps tau ~ 1;  kappa ~ V (fixed relative
  stiffness of an intensive CV);  windows ~ L^{3/2} (window width ~ V^-1/2).

Usage:
  python3 scripts/cv_campaign.py prepare
  python3 scripts/cv_campaign.py submit [--stage s2_zm2 ...] [--dry-run]
  python3 scripts/cv_campaign.py status
"""

from __future__ import annotations

import argparse
import math
import os
import shutil
from pathlib import Path

import slurm_backend
from tsp_campaign import ROOT, julia_command, read_manifest, status_rows, submit_rows, tag, write_manifest

BASE = Path(os.environ.get("LP_HMC_RUNS", ROOT / "runs")) / "cv_umbrella"
SCRIPT = ROOT / "scripts" / "cv_umbrella.jl"
SK_SCRIPT = ROOT / "scripts" / "sk_symmetric.jl"
SCRIPT_OF = {"zeff": SK_SCRIPT, "zeff2": SK_SCRIPT, "ulam": SK_SCRIPT, "ulam2": SK_SCRIPT, "zeff3": SK_SCRIPT, "zeff4": SK_SCRIPT,
             "zeff5": SK_SCRIPT, "zeff6": SK_SCRIPT, "ulam3": SK_SCRIPT, "zeff8": SK_SCRIPT, "ulam4": SK_SCRIPT, "zeff9": SK_SCRIPT, "ulam5": SK_SCRIPT, "ulam6": SK_SCRIPT, "zeff10": SK_SCRIPT, "zeff11": SK_SCRIPT, "junc": SK_SCRIPT, "junc2": SK_SCRIPT, "junc3": SK_SCRIPT, "junc4": SK_SCRIPT, "junc5": SK_SCRIPT, "junc6": SK_SCRIPT, "trip": SK_SCRIPT, "snap": SK_SCRIPT, "trip2": SK_SCRIPT, "ulam7": SK_SCRIPT, "slam": SK_SCRIPT, "slam2": SK_SCRIPT, "slam3": SK_SCRIPT, "qlro": SK_SCRIPT, "qlro0": SK_SCRIPT, "qlro10": SK_SCRIPT, "qlroS": SK_SCRIPT, "trip3": SK_SCRIPT, "trip4": SK_SCRIPT, "trip5": SK_SCRIPT, "trip6": SK_SCRIPT, "trip7": SK_SCRIPT, "trip8": SK_SCRIPT, "trip9": SK_SCRIPT, "trip10": SK_SCRIPT, "trip11": SK_SCRIPT, "trip12": SK_SCRIPT, "trip13": SK_SCRIPT, "trip14": SK_SCRIPT, "trip15": SK_SCRIPT,
             "zeffL": SK_SCRIPT, "ulamL": SK_SCRIPT}          # stages not driven by cv_umbrella.jl
Z_P8 = -8 * math.sin(math.pi / 8) ** 2           # -1.171573
Q_P8 = 4 * math.sin(math.pi / 8) ** 2            # 0.585786
Z_P9 = -8 * math.sin(math.pi / 9) ** 2           # -0.935822 (meeting region)
Q_P9 = 4 * math.sin(math.pi / 9) ** 2            # 0.467911


def hmc(L: int) -> dict:
    eps = 0.039 * (12 / L) ** 0.75
    return {"CVU_EPS": f"{eps:.4f}", "CVU_NLF": str(max(10, round(1.0 / eps)))}


def sk_row(stage, Z, L, m2, seed, samples=4000, skip=5, therm=20000, reps=8, kmax=3.0, init=None,
           fa=None):
    """fa: None (plain HMC) or (c, Zfa, floor, eps, nlf) for Fourier-accelerated HMC (SK_FA)."""
    out = BASE / stage / f"Z{tag(round(Z, 4))}" / f"L{L}" / f"m2{tag(m2)}_s{seed}"
    eps = 0.039 * (12 / L) ** 0.75
    if fa is not None:
        row = sk_row(stage, Z, L, m2, seed, samples, skip, therm, reps, kmax, init)
        c, zf, fl, e, n = fa
        row.update({"SK_FA": f"{c:g},{zf:g},{fl:g}", "SK_EPS": f"{e:.4f}", "SK_NLF": int(n)})
        return row
    return {"stage": stage, "L": L, "Z": f"{Z:.6f}", "m2": m2, "seed": seed, "out": str(out),
            "SK_L": L, "SK_Z": f"{Z:.6f}", "SK_M2": m2, "SK_REPS": reps, "SK_EPS": f"{eps:.4f}",
            "SK_NLF": max(10, round(1.0 / eps)), "SK_THERM": therm, "SK_SAMPLES": samples,
            "SK_SKIP": skip, "SK_KMAX": kmax, "SK_SEED": seed, "SK_OUT": str(out), "SK_GPU": "true",
            **({"SK_INIT": init[0], "SK_INIT_N": init[1]} if init else {})}


def ladder(L: int) -> dict:
    return {"CVU_WINDOWS": str(int(round(72 * (L / 12) ** 1.5 / 4) * 4)),
            "CVU_KAPPA": f"{2e4 * (L / 12) ** 3:.0f}"}


def umbrella_row(stage, Z, q, L, m2, seed, smax=0.5, min_rt=0.3, max_therm=None, samples=4000,
                 kind="shell", init="umbrella", therm=16000, min_swap=0.2, fa=None):
    """fa: None (plain HMC) or (c, Zfa, floor, eps, nlf) for Fourier-accelerated HMC
    (CVU_FA; benchmark Z=-1.0 L24: (1, -1, 0.5) adapts to eps ~ 0.12, nlf ~ 13)."""
    suffix = "" if init == "umbrella" else f"_{init}"
    out = BASE / stage / f"Z{tag(round(Z, 4))}" / f"L{L}" / f"m2{tag(m2)}_s{seed}{suffix}"
    row = {"stage": stage, "L": L, "Z": f"{Z:.6f}", "m2": m2, "seed": seed, "out": str(out),
           "CVU_L": L, "CVU_Z": f"{Z:.6f}", "CVU_M2": m2, "CVU_KIND": kind, "CVU_INIT": init,
           "CVU_SHELL_Q": f"{q:.6f}", "CVU_SMIN": 0.0, "CVU_SMAX": smax, "CVU_POWER": 1.3,
           "CVU_THERM": therm, "CVU_MAX_THERM": max_therm or int(4000 * L ** 1.5 / 3),
           "CVU_MIN_RT": min_rt, "CVU_MIN_SWAP": min_swap, "CVU_SAMPLES": samples, "CVU_SKIP": 2,
           "CVU_CHECK_EVERY": 1000, "CVU_SEED": seed, "CVU_OUT": str(out)}
    row.update(hmc(L))
    row.update(ladder(L))
    if fa is not None:
        c, zf, fl, eps, nlf = fa
        row.update({"CVU_FA": f"{c:g},{zf:g},{fl:g}", "CVU_EPS": f"{eps:.4f}", "CVU_NLF": int(nlf)})
    return row


def lro_row(Z, q, L, m2, s0, seed, replicas=4, samples=3000, skip=5, stage="lro"):
    out = BASE / stage / f"Z{tag(round(Z, 4))}" / f"L{L}" / f"m2{tag(m2)}_s{seed}"
    row = {"stage": stage, "L": L, "Z": f"{Z:.6f}", "m2": m2, "seed": seed, "out": str(out),
           "CVU_L": L, "CVU_Z": f"{Z:.6f}", "CVU_M2": m2, "CVU_KIND": "shell",
           "CVU_SHELL_Q": f"{q:.6f}", "CVU_WINDOWS": replicas, "CVU_SMIN": s0, "CVU_SMAX": s0,
           "CVU_KAPPA": 0, "CVU_POWER": 1.0, "CVU_INIT": "umbrella",
           "CVU_THERM": 20000, "CVU_MAX_THERM": 20000, "CVU_MIN_RT": 0, "CVU_MIN_SWAP": 0,
           "CVU_SAMPLES": samples, "CVU_SKIP": skip, "CVU_CHECK_EVERY": 1000,
           "CVU_SEED": seed, "CVU_OUT": str(out)}
    row.update(hmc(L))
    return row


def stage_rows(stage: str) -> list[dict]:
    if stage == "s2_zm2":
        # m_eq(L): -1.730 (L12), -1.835 (L18); reweighting covers +-0.3 around m2.
        return [umbrella_row(stage, -2.0, 1.0, 18, -1.83, 31, max_therm=250000),
                umbrella_row(stage, -2.0, 1.0, 24, -1.88, 32, max_therm=700000),
                umbrella_row(stage, -2.0, 1.0, 30, -1.90, 33, max_therm=900000)]
        # max_therm raised 400k/600k -> 700k/900k (2026-11-20): with the fixed step the
        # L24/L30 chains were frozen; they resume with eps adaptation and reset transport.
    if stage == "s2_zm1172":
        # Pilot masses bracket the expected line (Hartree -1.62 shifted by the
        # Z=-2 lattice offset ~ -0.4); uniform order competes here, M is recorded.
        return [umbrella_row(stage, Z_P8, Q_P8, 16, m2, 40 + i, smax=0.4, max_therm=150000)
                for i, m2 in enumerate((-1.8, -2.1, -2.4))]
    if stage == "lro":
        rows = []
        # Z=-2: m2=-3 (MF single-mode A^2/2 = 0.67); Z=-4: m2=0 (A^2/2 = 0.67).
        for L in (12, 18, 24, 30, 36):
            rows.append(lro_row(-2.0, 1.0, L, -3.0, 0.6, 50 + L))
        for L in (12, 16, 20, 24, 32, 40):
            rows.append(lro_row(-4.0, 2.0, L, 0.0, 0.6, 60 + L))
        return rows
    if stage == "qlro":
        # LOCAL (user, 2026-12-06): search for quasi-long-range order at short distances.  Long
        # period (the near-transition boxes of slam3 chose n=5 at L=48, period 9.6, k=0.654),
        # close to the symmetric-lamellar line (Z8: -2.38..-2.30, Z=-1.1: -2.45..-2.40), periods
        # not commensurate with the lattice where possible (n = 5, 7, 8, 10 for L = 48, 64, 80,
        # 96).  Unbiased FA-HMC from lamellar starts, layer correlation G(r) of the demodulated
        # order parameter recorded every sample (SK_GCORR).  A deeper Z8 point (-2.50) gives the
        # amplitude dependence of the smectic exponent.
        FA = (1.0, -1.0, 0.5, 0.12, 13)
        Z8 = -8 * math.sin(math.pi / 8) ** 2
        nL = {48: 5, 64: 7, 80: 8, 96: 10}
        rows, seed = [], 9600
        for Z, m2 in ((Z8, -2.40), (-1.1, -2.48), (Z8, -2.50)):
            for L, n in nL.items():
                seed += 1
                r = sk_row(stage, Z, L, m2, seed, samples=4000, skip=25, therm=20000,
                           reps=8 if L <= 64 else 4, init=("lamellar", n), fa=FA)
                r["SK_GCORR"] = 1
                rows.append(r)
        return rows
    if stage == "qlro0":
        # LOCAL (user, 2026-12-07): zero-strain QLRO test.  The Bragg-peak spectrum of the qlro
        # boxes (scripts/fit_lamellar_spectrum.py) gives c/B = (k0 - q_pref)/k0 > 0: all qlro boxes
        # compress the layers (preferred period ~10.1 at Z8 m2=-2.5, ~11.1 at Z=-1.1 m2=-2.48), and
        # the strain-induced c q_perp^2 suppresses the in-plane phase fluctuations.  Here the box
        # period matches q_pref (Z8: L = 60..120, n = L/10; Z=-1.1: L = 44..110, n = L/11).  Same
        # sampler as qlro; G(r) (SK_GCORR) and the time-averaged S(k0+q), |dz|,|dx|,|dy| <= 4
        # (SK_SPEC), recorded every sample.
        FA = (1.0, -1.0, 0.5, 0.12, 13)
        Z8 = -8 * math.sin(math.pi / 8) ** 2
        sets = {(Z8, -2.50): {60: 6, 80: 8, 100: 10, 120: 12}, (-1.1, -2.48): {44: 4, 66: 6, 88: 8, 110: 10}}
        rows, seed = [], 9700
        for k in range(4):                          # small sizes of both points first
            for (Z, m2), nL in sets.items():
                L, n = list(nL.items())[k]
                seed += 1
                r = sk_row(stage, Z, L, m2, seed, samples=4000, skip=25, therm=20000,
                           reps=8 if L <= 66 else 4, init=("lamellar", n), fa=FA)
                r["SK_GCORR"] = 1
                r["SK_SPEC"] = 4
                rows.append(r)
        return rows
    if stage == "qlro10":
        # NCSHARE (user, 2026-12-12): Z=-1.1 zero-strain QLRO series redone at period 10.  In qlro0
        # the larger Z=-1.1 boxes (n = L/11) switched layer number during the run, so the series
        # did not hold one period.  Here L = 50..110, n = L/10 (k-hat^2 at the band centre, as at
        # Z8).  Same point (m2 = -2.48), sampler and recording (SK_GCORR, SK_SPEC = 4) as qlro0.
        FA = (1.0, -1.0, 0.5, 0.12, 13)
        rows, seed = [], 9800
        for L in (50, 70, 90, 110):
            seed += 1
            r = sk_row(stage, -1.1, L, -2.48, seed, samples=4000, skip=25, therm=20000,
                       reps=8 if L <= 66 else 4, init=("lamellar", L // 10), fa=FA)
            r["SK_GCORR"] = 1
            r["SK_SPEC"] = 4
            rows.append(r)
        return rows
    if stage == "qlroS":
        # HAZEL (user, 2026-12-22): small boxes for the Z=-1.1 QLRO series (Fig. 8 of paper_v2),
        # which starts at L=50 (period 10, qlro10) and L=44 (period 11, qlro0).  Same point
        # (m2 = -2.48), sampler and recording (SK_GCORR, SK_SPEC = 4) as qlro0/qlro10; boxes hold an
        # integer number of layers: period 10 at L = 20, 30, 40 (n = 2, 3, 4), period 11 at
        # L = 22, 33 (n = 2, 3).
        FA = (1.0, -1.0, 0.5, 0.12, 13)
        rows, seed = [], 9900
        for L, n in ((20, 2), (30, 3), (40, 4), (22, 2), (33, 3)):
            seed += 1
            r = sk_row(stage, -1.1, L, -2.48, seed, samples=4000, skip=25, therm=20000,
                       reps=8, init=("lamellar", n), fa=FA)
            r["SK_GCORR"] = 1
            r["SK_SPEC"] = 4
            rows.append(r)
        return rows
    if stage == "ulineR":
        # NCSHARE (user, 2026-12-12): statistical errors of the symmetric->uniform barriers.  An
        # independent repeat (new seeds, ordered + disordered start) at the measured equal-height
        # mass of the largest sizes next to the meeting point, where the L-dependence carries the
        # CEP argument: Z=-1.075 L32/40/48 (m_eq -2.7597/-2.7612/-2.7612; tests the L32->40
        # uptick 5.73->5.90) and Z=-1.05 L40/48 (-2.7031/-2.7042).  Profile as ulineC.
        FA = (1.0, -1.0, 0.5, 0.12, 13)
        therm = {32: 300000, 40: 200000, 48: 250000}
        pts = ((-1.075, 32, -2.760), (-1.075, 40, -2.761), (-1.075, 48, -2.761),
               (-1.05, 40, -2.703), (-1.05, 48, -2.704))
        rows = []
        for i, (Z, L, m2) in enumerate(pts):
            for init in ("disordered", "ordered"):
                seed = 7900 + 20 * i + 1000 * (init == "ordered")
                r = umbrella_row(stage, Z, 0.0, L, m2, seed, smax=0.55, min_rt=0.0,
                                 max_therm=therm[L] + 200000, samples=8000, kind="M2",
                                 init=init, therm=therm[L], fa=FA)
                r.pop("CVU_SHELL_Q")
                r["CVU_WINDOWS"] = str(int(round(int(r["CVU_WINDOWS"]) * 1.1 / 4) * 4))
                rows.append(r)
        return rows
    if stage == "lro3":
        # LOCAL: long-range order of the lamellar phase on larger lattices (user, 2026-12-05):
        # same point and protocol as lro/lro2 at Z=-2, m2=-3 (p=6, L multiple of 6), L=48,60,72.
        return [lro_row(-2.0, 1.0, L, -3.0, 0.6, 170 + L, stage=stage) for L in (48, 60, 72)]
    if stage == "snap":
        # LOCAL: representative configurations for the overview figure (Fig. 1): symmetric
        # (Z=1, m2=-0.5), symmetric moat (Z=-2, m2=-1.6), lamellar (Z=-2, m2=-3, lamellar
        # start) and uniform (Z=1, m2=-1.2, uniform start).  L=48, 4 replicas, plain HMC.
        spec = [(1.0, -0.5, None, 9971), (-2.0, -1.6, None, 9972), (-2.0, -3.0, ("lamellar", 8), 9973),
                (1.0, -1.2, ("uniform", 1), 9974)]
        return [sk_row(stage, Z, 48, m2, seed, samples=200, skip=25, therm=5000, reps=4, init=init)
                for Z, m2, init, seed in spec]
    if stage == "lro2":
        # Reruns of the lro points with L >= 24: with the fixed CVU_EPS their HMC
        # acceptance was 0 (L >= 30) or 0.2 (L = 24), i.e. the fields never left the
        # initial lamellae.  New seeds; eps adapts during thermalisation.  L <= 20 lro
        # runs (acceptance 0.80-0.85) remain valid.
        return ([lro_row(-2.0, 1.0, L, -3.0, 0.6, 150 + L, stage=stage) for L in (24, 30, 36)] +
                [lro_row(-4.0, 2.0, L, 0.0, 0.6, 160 + L, stage=stage) for L in (24, 32, 40)])
    if stage == "s2_zm1172_prod":
        # From the L=16 pilots: chi_s peaks at m2 ~ -2.46..-2.52 (twopeak there, ordered
        # peak d_eff ~ 1.6, no uniform order).  The line moves down with L (Z=-2: -1.73 ->
        # -1.835 for L 12 -> 18), so two masses per L bracket the expected m_eq(L).
        rows = []
        for L, masses, mt in ((16, (-2.47, -2.53), 300000), (24, (-2.49, -2.55), 500000),
                              (32, (-2.51, -2.57), 800000)):
            for k, m2 in enumerate(masses):
                rows.append(umbrella_row(stage, Z_P8, Q_P8, L, m2, 800 + 10 * k + L,
                                         smax=0.45, max_therm=mt))
        return rows
    if stage == "s2_zm2_ext":
        # Z=-2 barrier scaling beyond the local L=18/24/30: L=36, plus independent second
        # seeds at L=24/30 (combined with the local runs in the analysis).
        return [umbrella_row(stage, -2.0, 1.0, 24, -1.88, 132, max_therm=500000),
                umbrella_row(stage, -2.0, 1.0, 30, -1.90, 133, max_therm=800000),
                umbrella_row(stage, -2.0, 1.0, 36, -1.92, 134, max_therm=1200000),
                umbrella_row(stage, -2.0, 1.0, 36, -1.96, 135, max_therm=1200000)]
    if stage == "p9_pilot":
        # Meeting region on the commensurate p=9 lattice (Z=-0.9358): shell-CV pilots
        # bracketing the region where the uniform line (m2 ~ -2.47 at L=24) and the
        # lamellar line meet; the M^2 coordinate (uniform order) is recorded as well.
        return [umbrella_row(stage, Z_P9, Q_P9, 18, m2, 900 + i, smax=0.45, max_therm=300000)
                for i, m2 in enumerate((-2.2, -2.35, -2.5, -2.65))]
    if stage == "p9_mixed":
        # Mixed CV s = M^2 - c P_shell, c = 2: monotone along the measured uniform ->
        # modulated(+offset) -> lamellar path at m2 = -2.65 (M^2 0.53 -> 0, P 0 -> 0.44),
        # so the ladder interpolates the gap the shell ladder skipped.  Uniform spacing,
        # kappa as p9_pilot (window width ~0.004), ~2 widths per window -> 240 windows.
        rows = []
        for i, m2 in enumerate((-2.2, -2.35, -2.5, -2.65)):
            r = umbrella_row(stage, Z_P9, Q_P9, 18, m2, 950 + i, smax=0.60, max_therm=600000,
                             kind="mixed", therm=50000)
            r.update({"CVU_MIX": 2.0, "CVU_SMIN": -0.95, "CVU_POWER": 1.0, "CVU_WINDOWS": 240})
            rows.append(r)
        return rows
    if stage == "p8_shift":
        # Run plan r5.  Workstation analysis of s2_zm1172(+_prod): m_eq = -2.65(2) at L=16
        # but < -2.70 at L=24 (disordered still ahead by ~9 kT at -2.70), so the L=24/32
        # prod masses (-2.49..-2.57) miss the transition.  Shell CV as s2_zm1172_prod.
        rows = []
        for L, masses, mt in ((24, (-2.75, -2.85), 750000), (32, (-2.78, -2.86, -2.94), 1200000)):
            for k, m2 in enumerate(masses):
                rows.append(umbrella_row(stage, Z_P8, Q_P8, L, m2, 860 + 10 * k + L,
                                         smax=0.5, max_therm=mt))
        return rows
    if stage == "p8_mixed":
        # Run plan r5.  Mixed CV s = M^2 - 2 P_shell at p=8: does uniform order (extrapolated
        # line m2 ~ -2.9..-3.0 at this Z) pre-empt the lamellar phase?  Window spacing as
        # p9_mixed in units of the window width (spacing ~ L^-1.5); gate as approved for
        # the deep p9_mixed rows (15% round-trip walkers, min swap 0.1).
        rows = []
        for L, mt in ((16, 1500000), (24, 3000000)):
            nwin = int(round(1.95 / (0.0065 * (18 / L) ** 1.5) / 4) * 4)
            for i, m2 in enumerate((-2.6, -2.8, -3.0)):
                r = umbrella_row(stage, Z_P8, Q_P8, L, m2, 1000 + 10 * i + L, smax=0.75,
                                 max_therm=mt, kind="mixed", therm=50000, min_rt=0.15,
                                 min_swap=0.1)
                r.update({"CVU_MIX": 2.0, "CVU_SMIN": -1.2, "CVU_POWER": 1.0, "CVU_WINDOWS": nwin})
                rows.append(r)
        return rows
    if stage == "p9_L27":
        # Run plan r5.  Second size for the p=9 symmetric->uniform coexistence
        # (L=18: m_eq = -2.449(2), barrier 5.1(2) kT, lamellar >= 15 kT higher).
        # Mixed CV on a reduced range (lamellar side down to s = -0.6).
        rows = []
        nwin = int(round(1.2 / (0.0065 * (18 / 27) ** 1.5) / 4) * 4)
        for i, m2 in enumerate((-2.42, -2.47)):
            r = umbrella_row(stage, Z_P9, Q_P9, 27, m2, 1100 + i, smax=0.60, max_therm=3000000,
                             kind="mixed", therm=50000, min_rt=0.15, min_swap=0.1)
            r.update({"CVU_MIX": 2.0, "CVU_SMIN": -0.6, "CVU_POWER": 1.0, "CVU_WINDOWS": nwin})
            rows.append(r)
        return rows
    if stage == "zeff":
        # Renormalized dispersion G^-1(k) = 1/S(k) in the symmetric phase, approached from
        # above.  m2_c estimates: uniform line (reports/transition_order, Z >= -0.95),
        # lamellar line (Z=-2: -1.861; p=8 symmetric windows order near -2.0..-2.1);
        # unknown in between, so the -1.1..-1.0 grid is wide.  Points that order (from the
        # disordered start) are flagged by the analysis and mark the ordering onset.
        mc = {-2.0: -1.86, -1.75: -1.90, -1.5: -1.95, -1.3: -2.0, -1.171573: -2.05,
              -0.95: -2.485, -0.9: -2.383, -0.8: -2.194, -0.6: -1.872, -0.4: -1.61, 0.0: -1.216}
        grid = {Z: [round(m + d, 3) for d in (0.75, 0.6, 0.45, 0.3, 0.2, 0.12, 0.06, 0.02)]
                for Z, m in mc.items()}
        for Z in (-1.1, -1.05, -1.0):
            grid[Z] = [round(-1.8 - 0.1 * i, 3) for i in range(9)]      # -1.8 .. -2.6
        rows, seed = [], 6000
        for Z in sorted(grid):
            ms = grid[Z]
            for i, m2 in enumerate(ms):
                Ls = [48]
                if i >= len(ms) - 3:
                    Ls += [64]
                if i == len(ms) - 3:
                    Ls += [32]
                for L in Ls:
                    seed += 1
                    rows.append(sk_row(stage, Z, L, m2, seed))
        return rows
    if stage in ("b8", "b13"):
        # Run plan r8.  Band CV: total power of all modes with khat^2 in [lo, hi] (any
        # orientation), so the (111)-vs-axis lamella ambiguity of the p=8 shell CV is gone.
        # Bands bracket the renormalized S(k) peak (reports/sk_symmetric: Z8 0.43-0.48,
        # Z=-1.3 0.51-0.58, drifting down toward the transition).  L chosen for dense
        # shells inside the band and an axis mode in it for the lamellar start fields.
        # Masses: two per L around the expected line (Z8 L16 chi_s peak -2.46..-2.52,
        # line moves down with L; Z=-1.3 interpolated towards Z=-2).
        Z, band, q0, base = ((Z_P8, (0.36, 0.62), 0.44, -2.50) if stage == "b8"
                             else (-1.3, (0.37, 0.70), 0.50, -2.39))
        rows = []
        for j, (L, dm, mt) in enumerate(((20, 0.0, 400000), (28, -0.05, 900000),
                                         (32, -0.08, 1300000))):
            for k, off in enumerate((0.0, -0.10)):
                m2 = round(base + dm + off, 3)
                r = umbrella_row(stage, Z, q0, L, m2, (1200 if stage == "b8" else 1300) + 10 * k + L,
                                 smax=0.5, max_therm=mt, kind="band")
                r.update({"CVU_BAND_LO": band[0], "CVU_BAND_HI": band[1]})
                rows.append(r)
        return rows
    if stage == "bline2":
        # Run plan r11 (answers QUESTION_bline_masses_2026-11-26).  bline Z8 L20 gives
        # m_eq = -2.301(6), above the r10 L28/L32 masses; at Z=-2 m_eq moved down by 0.024
        # from L18 to L30, so L28/32 is expected near -2.32..-2.34.  The Z8 -2.40 rows are
        # cancelled and replaced by -2.30, so -2.30/-2.34 bracket the line.  Same CV/caps.
        caps = {28: 900000, 32: 1300000}
        rows = []
        for L in (28, 32):
            r = umbrella_row(stage, Z_P8, 0.44, L, -2.30, 1800 + L, smax=0.5,
                             max_therm=caps[L], kind="band")
            r.update({"CVU_BAND_LO": 0.36, "CVU_BAND_HI": 0.62})
            rows.append(r)
        return rows
    if stage == "bline":
        # Run plan r10.  The r8 b8/b13 masses were placed from the p=8 axis-shell estimate
        # (L16 m_eq -2.65), which forced the wrong wave vector.  Band-CV L20 results put the
        # line near m2 = -2.34 at both Z (b13 L20 m_eq -2.342(3); b8 L20 chi_s peak ~-2.34,
        # at the edge of the reweighting range), and unbiased L48 chains at Z8 nucleate
        # lamellae between -2.35 (1/8) and -2.45 (8/8).  New rows bracket -2.34..-2.40;
        # same CV, band and caps as b8/b13.  Results combine with b8/b13 per (Z, L).
        spec = {"b8": (Z_P8, (0.36, 0.62), 0.44, 1600, ((20, -2.36), (28, -2.34), (28, -2.40),
                                                       (32, -2.34), (32, -2.40))),
                "b13": (-1.3, (0.37, 0.70), 0.50, 1700, ((28, -2.36), (32, -2.34), (32, -2.40)))}
        caps = {20: 400000, 28: 900000, 32: 1300000}
        rows = []
        for Z, band, q0, s0, pts in spec.values():
            for i, (L, m2) in enumerate(pts):
                r = umbrella_row(stage, Z, q0, L, m2, s0 + 10 * i + L, smax=0.5,
                                 max_therm=caps[L], kind="band")
                r.update({"CVU_BAND_LO": band[0], "CVU_BAND_HI": band[1]})
                rows.append(r)
        return rows
    if stage == "b8_mixed":
        # Run plan r8, replaces p8_mixed: s = M^2 - 2 P_band, uniform vs lamellar deep in
        # the ordered region at Z8.  Window spacing as p8_mixed.
        rows = []
        for L, mt in ((20, 2000000), (28, 3500000)):
            nwin = int(round(1.95 / (0.0065 * (18 / L) ** 1.5) / 4) * 4)
            for i, m2 in enumerate((-2.7, -2.9)):
                r = umbrella_row(stage, Z_P8, 0.44, L, m2, 1400 + 10 * i + L, smax=0.75,
                                 max_therm=mt, kind="mixedband", therm=50000, min_rt=0.15,
                                 min_swap=0.1)
                r.update({"CVU_MIX": 2.0, "CVU_SMIN": -1.2, "CVU_POWER": 1.0, "CVU_WINDOWS": nwin,
                          "CVU_BAND_LO": 0.36, "CVU_BAND_HI": 0.62})
                rows.append(r)
        return rows
    if stage == "ulineM":
        # Run plan r18 (Hazel, 2 h jobs, scavenger_gpu).  The three phases meet near
        # (Z,m2) ~ (-1.085,-2.77) (local direct coexistence, 2026-12-01); critical endpoint vs
        # triple point is decided by the order of the symmetric->uniform line as it arrives.
        # M^2 umbrella at Z=-1.075 (L=32, 40; sym|uni boxes bracket the line in (-2.82,-2.75))
        # and Z=-1.05 (L=40; L24 m_eq -2.700, uline_ext L32 on Hazel).  Fixed warm-up
        # (min_rt 0, as uline48/ulineJ), Fourier-accelerated HMC (2x cheaper, tested).
        FA = (1.0, -1.0, 0.5, 0.12, 13)
        therm = {32: 300000, 40: 200000}
        rows = []
        for Z, L, ms, s0 in ((-1.075, 32, (-2.77, -2.79), 3700), (-1.075, 40, (-2.775, -2.795), 3800),
                             (-1.05, 40, (-2.700, -2.710), 3900)):
            for k, m2 in enumerate(ms):
                for init in ("disordered", "ordered"):
                    seed = s0 + 10 * k + 1000 * (init == "ordered")
                    r = umbrella_row(stage, Z, 0.0, L, m2, seed, smax=0.55, min_rt=0.0,
                                     max_therm=therm[L] + 200000, samples=8000, kind="M2",
                                     init=init, therm=therm[L], fa=FA)
                    r.pop("CVU_SHELL_Q")
                    r["CVU_WINDOWS"] = str(int(round(int(r["CVU_WINDOWS"]) * 1.1 / 4) * 4))
                    rows.append(r)
        return rows
    if stage == "ulineC":
        # Run plan r24 (user, 2026-12-07): bring every symmetric->uniform barrier curve to a common
        # L = 48, and bracket the equal-height mass where it lies outside the simulated masses
        # (Z=-1.075 L32: m_eq -2.7607 vs runs -2.77/-2.79; L40: m_eq -2.763 vs -2.775/-2.795, so
        # the L40 barrier 6.66 is reweighted 0.012 beyond the nearest run).  Masses: m_eq(L)
        # extrapolated with the L^-1.59 drift of the two largest sizes, +-0.004 at L48.  Profile as
        # ulineM (M^2 CV, FA-HMC, fixed warm-up), ordered/disordered starts.  Listed in priority order.
        FA = (1.0, -1.0, 0.5, 0.12, 13)
        therm = {32: 300000, 40: 200000, 48: 250000}
        pts = ((-1.075, 32, (-2.758,)), (-1.075, 40, (-2.760,)), (-1.075, 48, (-2.760, -2.768)),
               (-1.05, 48, (-2.700, -2.708)), (-0.9, 40, (-2.380, -2.388)),
               (-0.8, 40, (-2.194, -2.202)), (-0.8, 48, (-2.196, -2.204)),
               (-0.6, 40, (-1.870, -1.878)), (-0.6, 48, (-1.872, -1.880)))
        rows = []
        for i, (Z, L, ms) in enumerate(pts):
            for k, m2 in enumerate(ms):
                for init in ("disordered", "ordered"):
                    seed = 5500 + 20 * i + 10 * k + 1000 * (init == "ordered")
                    r = umbrella_row(stage, Z, 0.0, L, m2, seed, smax=0.55, min_rt=0.0,
                                     max_therm=therm[L] + 200000, samples=8000, kind="M2",
                                     init=init, therm=therm[L], fa=FA)
                    r.pop("CVU_SHELL_Q")
                    r["CVU_WINDOWS"] = str(int(round(int(r["CVU_WINDOWS"]) * 1.1 / 4) * 4))
                    rows.append(r)
        return rows
    if stage == "uline64":
        # HAZEL (user, 2026-12-12): third large size at Z=-0.6, where the barrier is gone at L48
        # (0.08 at L40, none at L48): Ising regime directly (Binder crossing with L32-48, ordered-
        # peak drift L^-beta/nu).  m_eq(L) = -1.8702, -1.8726, -1.8736 at L32/40/48 (chi_max
        # -1.8723, -1.8733, -1.8734), so m2 = -1.874 at L64.  Profile as ulineC; warm-up 350k.
        FA = (1.0, -1.0, 0.5, 0.12, 13)
        rows = []
        for init in ("disordered", "ordered"):
            seed = 6400 + 1000 * (init == "ordered")
            r = umbrella_row(stage, -0.6, 0.0, 64, -1.874, seed, smax=0.55, min_rt=0.0,
                             max_therm=600000, samples=8000, kind="M2", init=init, therm=350000, fa=FA)
            r.pop("CVU_SHELL_Q")
            r["CVU_WINDOWS"] = str(int(round(int(r["CVU_WINDOWS"]) * 1.1 / 4) * 4))
            rows.append(r)
        return rows
    if stage == "uline07L":
        # NCSHARE (user, 2026-12-09): Z=-0.7 barrier curve of Fig. 6a to the common L=48.  No Z=-0.7
        # data yet (local uline07 L12-24 queued behind uline36), so m_eq(L) = quadratic interpolation
        # in Z of m_eq at Z=-0.6/-0.75/-0.8 (L24: -2.0167), plus the L24->L32/40/48 drift seen at
        # Z=-0.6/-0.8/-0.95 (-0.007, -0.002, -0.0015).  Two masses 0.008 apart at L40/48 cover the
        # interpolation uncertainty (quadratic vs linear differ by 0.007).  Profile as ulineC.
        FA = (1.0, -1.0, 0.5, 0.12, 13)
        therm = {32: 300000, 40: 200000, 48: 250000}
        pts = ((32, (-2.024,)), (40, (-2.022, -2.030)), (48, (-2.024, -2.032)))
        rows = []
        for i, (L, ms) in enumerate(pts):
            for k, m2 in enumerate(ms):
                for init in ("disordered", "ordered"):
                    seed = 7700 + 20 * i + 10 * k + 1000 * (init == "ordered")
                    r = umbrella_row(stage, -0.7, 0.0, L, m2, seed, smax=0.55, min_rt=0.0,
                                     max_therm=therm[L] + 200000, samples=8000, kind="M2",
                                     init=init, therm=therm[L], fa=FA)
                    r.pop("CVU_SHELL_Q")
                    r["CVU_WINDOWS"] = str(int(round(int(r["CVU_WINDOWS"]) * 1.1 / 4) * 4))
                    rows.append(r)
        return rows
    if stage == "ulineS":
        # LOCAL (user, 2026-12-07): the Z=-1.05/-1.075 barrier curves of Fig. 6 start at L=24;
        # add L=12/16/20 as for Z<=-1.0.  At Z=-1.0 m_eq(L<=20) stays within 0.007 of m_eq(24),
        # so one mass per point near m_eq(24) (-2.6995, -2.7597); small boxes reweight widely.
        # Profile as uline28 (M^2 CV, FA-HMC, fixed warm-up), ordered/disordered starts.
        FA = (1.0, -1.0, 0.5, 0.12, 13)
        therm = {12: 50000, 16: 75000, 20: 100000}
        rows = []
        for iz, (Z, m2) in enumerate(((-1.075, -2.755), (-1.05, -2.695))):
            for L in (12, 16, 20):
                for init in ("disordered", "ordered"):
                    seed = 4300 + 100 * iz + L + 1000 * (init == "ordered")
                    r = umbrella_row(stage, Z, 0.0, L, m2, seed, smax=0.55, min_rt=0.0,
                                     max_therm=therm[L] + 100000, samples=8000, kind="M2",
                                     init=init, therm=therm[L], fa=FA)
                    r.pop("CVU_SHELL_Q")
                    r["CVU_WINDOWS"] = str(int(round(int(r["CVU_WINDOWS"]) * 1.1 / 4) * 4))
                    rows.append(r)
        return rows
    if stage == "uline07":
        # LOCAL: Z=-0.7 symmetric->uniform barrier, small L (Fig. 6a, between Z=-0.6 and -0.8).
        # Mass = quadratic interpolation of the equal-height masses at Z=-0.6/-0.75/-0.8, same L.
        # Settings as ulineS.  L>=32 follow once these fix m2_eq(L) at Z=-0.7.
        FA = (1.0, -1.0, 0.5, 0.12, 13)
        therm = {12: 50000, 16: 75000, 20: 100000, 24: 125000}
        m2s = {12: -1.970, 16: -1.994, 20: -2.010, 24: -2.017}
        rows = []
        for L in (12, 16, 20, 24):
            for init in ("disordered", "ordered"):
                seed = 4700 + L + 1000 * (init == "ordered")
                r = umbrella_row(stage, -0.7, 0.0, L, m2s[L], seed, smax=0.55, min_rt=0.0,
                                 max_therm=therm[L] + 100000, samples=8000, kind="M2",
                                 init=init, therm=therm[L], fa=FA)
                r.pop("CVU_SHELL_Q")
                r["CVU_WINDOWS"] = str(int(round(int(r["CVU_WINDOWS"]) * 1.1 / 4) * 4))
                rows.append(r)
        return rows
    if stage == "uline36":
        # LOCAL: L=36 for the symmetric->uniform barrier next to the meeting point, between the
        # bracketed L32/L40 points (Z=-1.075: 5.73 -> 5.90; Z=-1.05: 5.47 -> 5.01).  One mass per Z
        # at the L32/L40 equal-height mass, both starts; same settings as uline28.
        FA = (1.0, -1.0, 0.5, 0.12, 13)
        rows = []
        for Z, m2, s0 in ((-1.075, -2.760, 4400), (-1.05, -2.702, 4500)):
            for init in ("disordered", "ordered"):
                seed = s0 + 36 + 1000 * (init == "ordered")
                r = umbrella_row(stage, Z, 0.0, 36, m2, seed, smax=0.55, min_rt=0.0,
                                 max_therm=500000, samples=8000, kind="M2", init=init,
                                 therm=300000, fa=FA)
                r.pop("CVU_SHELL_Q")
                r["CVU_WINDOWS"] = str(int(round(int(r["CVU_WINDOWS"]) * 1.1 / 4) * 4))
                rows.append(r)
        return rows
    if stage == "uline28":
        # LOCAL: intermediate size L=28 for the symmetric->uniform barrier next to the meeting
        # point (L24 local/Hazel, L32/L40 Hazel ulineM/uline_ext).  FA-HMC, fixed warm-up.
        FA = (1.0, -1.0, 0.5, 0.12, 13)
        rows = []
        for Z, ms, s0 in ((-1.05, (-2.700, -2.705), 4100), (-1.075, (-2.765, -2.78), 4200)):
            for k, m2 in enumerate(ms):
                for init in ("disordered", "ordered"):
                    seed = s0 + 10 * k + 1000 * (init == "ordered")
                    r = umbrella_row(stage, Z, 0.0, 28, m2, seed, smax=0.55, min_rt=0.0,
                                     max_therm=500000, samples=8000, kind="M2", init=init,
                                     therm=300000, fa=FA)
                    r.pop("CVU_SHELL_Q")
                    r["CVU_WINDOWS"] = str(int(round(int(r["CVU_WINDOWS"]) * 1.1 / 4) * 4))
                    rows.append(r)
        return rows
    if stage == "uline1075":
        # LOCAL: symmetric->uniform order next to the meeting point (~(-1.085,-2.77)): CEP vs
        # triple point.  M^2 umbrella at Z=-1.075, L=24 (barrier vs uline_ext Z=-1.0/-1.05 at
        # the same L); sym|uni boxes bracket the line in (-2.82,-2.75).  Fixed warm-up
        # (min_rt 0, as uline48) and FA-HMC.
        FA = (1.0, -1.0, 0.5, 0.12, 13)
        rows = []
        for k, m2 in enumerate((-2.76, -2.785, -2.81)):
            for init in ("disordered", "ordered"):
                seed = 1720 + 10 * k + 1000 * (init == "ordered")
                r = umbrella_row(stage, -1.075, 0.0, 24, m2, seed, smax=0.55, min_rt=0.0,
                                 max_therm=600000, samples=8000, kind="M2", init=init,
                                 therm=300000, fa=FA)
                r.pop("CVU_SHELL_Q")
                r["CVU_WINDOWS"] = str(int(round(int(r["CVU_WINDOWS"]) * 1.1 / 4) * 4))
                rows.append(r)
        return rows
    if stage == "uline_ext":
        # Run plan r8.  The renormalized S(k) peak slides to k -> 0 near the transition
        # for Z >= -1.05 (Z=-1.0, m2=-2.6: m2_eff ~ 0.002 at L=48), so the uniform
        # coordinate is the relevant one there.  Profile as uline; check the window
        # states for slabs/interfaces (scripts/cv_state_profiles.jl).
        rows = []
        for iz, (Z, mc) in enumerate(((-1.0, -2.60), (-1.05, -2.68))):
            for L in (24, 32):
                for k, dm in enumerate((-0.03, 0.0, 0.03)):
                    m2 = round(mc + dm, 4)
                    for init in ("disordered", "ordered"):
                        seed = 1500 + 100 * iz + L + 10 * k + 1000 * (init == "ordered")
                        r = umbrella_row(stage, Z, 0.0, L, m2, seed,
                                         smax=0.55, min_rt=0.3, max_therm=900000,
                                         samples=8000, kind="M2", init=init, therm=20000)
                        r.pop("CVU_SHELL_Q")
                        r["CVU_WINDOWS"] = str(int(round(int(r["CVU_WINDOWS"]) * 1.1 / 4) * 4))
                        rows.append(r)
        return rows
    if stage == "ulam":
        # LOCAL exploratory (not in the Hazel run plan): uniform <-> lamellar boundary by
        # direct coexistence.  Half-uniform / half-lamellar L = 48 boxes (sk_symmetric.jl
        # SK_INIT=slab, layers parallel to the interfaces in odd replicas, perpendicular in
        # even ones); the phase that invades the box has the lower free energy.  n = number
        # of wavelengths across L, near the renormalized peak (reports/sk_symmetric).
        nwave = {-1.1: 5, -1.3: 6, -1.6: 7, -2.0: 8}
        rows, seed = [], 7000
        for m2 in (-2.7, -3.1, -3.6, -4.2):
            for Z, n in nwave.items():
                seed += 1
                rows.append(sk_row(stage, Z, 48, m2, seed, samples=4000, skip=25, therm=2000,
                                   init=("slab", n)))
        return rows
    if stage == "zeff3":
        # LOCAL: symmetric -> moat crossover (Zeff = 0, curvature of 1/S at k = 0) for
        # -0.4 < Z < 0, where the line leaves the uniform transition (Z=-0.4: Zeff changes
        # sign ~0.03 above m_c; Z=0: Zeff > 0 everywhere).  m_c interpolated from
        # reports/transition_order (Z=0 -1.216, -0.25 -1.432, -0.4 -1.61); deep-symmetric
        # masses follow the line toward Z -> 0-.
        mc = {-0.05: -1.257, -0.1: -1.30, -0.2: -1.39, -0.3: -1.49}
        grid = {Z: [round(m + d, 3) for d in (1.5, 1.0, 0.6, 0.35, 0.2, 0.1, 0.05, 0.02)]
                for Z, m in mc.items()}
        grid[0.0] = [0.0, 0.5, 1.0]
        rows, seed = [], 7200
        for Z in sorted(grid):
            for m2 in grid[Z]:
                seed += 1
                rows.append(sk_row(stage, Z, 48, m2, seed))
        return rows
    if stage == "zeff4":
        # LOCAL: resolve the moat crossover next to the uniform line for Z <= -0.6, where the
        # zeff/zeff2 scans still have Zeff < 0 at m_c + 0.02.  L = 64 (lowest shell
        # khat^2 = 0.0096) at 0.005-0.015 above m_c (zeff grid: Z=-0.6 -1.872, Z=-0.8 -2.194).
        mc = {-0.6: -1.872, -0.8: -2.194}
        rows, seed = [], 7300
        for Z, m in mc.items():
            for d in (0.015, 0.01, 0.005):
                seed += 1
                rows.append(sk_row(stage, Z, 64, round(m + d, 3), seed))
        return rows
    if stage == "zeff5":
        # LOCAL: follow the moat line up to the top of the phase-diagram figures.  Near Z = 0
        # the crossover sits where Zeff(Z=0, m2) - 0 = -Z (the shift Zeff - Z is nearly
        # Z-independent: it reproduces the Z=-0.05/-0.1 crossings).  (a) direct crossings
        # for Z = -0.03, -0.02, -0.01 (expected m2 ~ -0.7, -0.55, -0.1); (b) high-statistics
        # Z = 0 shift at the figure borders m2 = 0.25 (prelim) and 2.5 (theory), plus 1.0.
        grid = {-0.03: ((-0.55, -0.7, -0.85), 4000), -0.02: ((-0.35, -0.5, -0.65), 4000),
                -0.01: ((0.25, -0.1, -0.35), 8000), 0.0: ((0.25, 1.0, 2.5), 16000)}
        rows, seed = [], 7400
        for Z, (ms, ns) in grid.items():
            for m2 in ms:
                seed += 1
                rows.append(sk_row(stage, Z, 48, m2, seed, samples=ns))
        return rows
    if stage == "zeff6":
        # LOCAL: volume dependence of the moat line away from the uniform line: L=64 at the
        # Z=-0.2/-0.3 crossings (L=48 only so far), L=32 at Z=-0.4 (L=48/64 exist).  The
        # large-L rows next to the transition run on Hazel (stage zeffL, r12).
        grid = [(-0.4, 32, (-1.59, -1.55)), (-0.3, 64, (-1.41, -1.44)), (-0.2, 64, (-1.25, -1.29))]
        rows, seed = [], 7500
        for Z, L, ms in grid:
            for m2 in ms:
                seed += 1
                rows.append(sk_row(stage, Z, L, m2, seed))
        return rows
    if stage == "zeffL":
        # HAZEL (run plan r12): moat crossover next to the uniform line at large L.  Near the
        # crossover xi ~ 25 at L=64 (m2_eff ~ 0.002), so L=96/128 test the volume dependence;
        # L=64 at Z=-0.9/-0.95 extends the Z=-0.6/-0.8 series toward Z*.  m_c: L=32 chi_max
        # (Z=-0.6 -1.872, -0.8 -2.194, -0.9 -2.388, -0.95 -2.490).
        grid = [(-0.6, 96, (-1.857, -1.862, -1.867)), (-0.8, 96, (-2.189, -2.192)),
                (-0.9, 64, (-2.373, -2.378, -2.383)), (-0.95, 64, (-2.475, -2.480, -2.485)),
                (-0.9, 96, (-2.378, -2.383)), (-0.95, 96, (-2.480, -2.485)),
                (-0.6, 128, (-1.857, -1.862))]
        rows, seed = [], 7800
        for Z, L, ms in grid:
            for m2 in ms:
                seed += 1
                rows.append(sk_row(stage, Z, L, m2, seed))
        return rows
    if stage == "ulamL":
        # HAZEL (run plan r12): second box size for the uniform <-> lamellar slab runs (local
        # ulam/ulam2 at L=48).  L=64 with the same wavevector where commensurate (n=8 for
        # khat^2=0.586 at Z=-1.3/-1.45; n=7, khat^2=0.462, for the L=48 n=5 at Z=-1.0/-1.1).
        # Masses bracket the L=48 line: Z=-1.0 above -2.7, -1.1 (-2.9,-2.8), -1.3 (-3.6,-3.4),
        # -1.45 below -4.0.
        grid = {-1.0: (7, (-2.6, -2.7, -2.85)), -1.1: (7, (-2.8, -2.9, -3.0)),
                -1.3: (8, (-3.4, -3.5, -3.6)), -1.45: (8, (-3.7, -4.0, -4.3))}
        rows, seed = [], 7900
        for Z, (n, ms) in grid.items():
            for m2 in ms:
                seed += 1
                rows.append(sk_row(stage, Z, 64, m2, seed, samples=4000, skip=25, therm=2000,
                                   init=("slab", n)))
        return rows
    if stage == "zeff8":
        # LOCAL: volume dependence of the moat line far from the uniform line: L=64 bracketing
        # the L=48 crossings at Z=-0.05 (m2=-0.872) and Z=-0.1 (-1.055).
        grid = [(-0.05, 64, (-0.85, -0.90)), (-0.1, 64, (-1.03, -1.08))]
        rows, seed = [], 8000
        for Z, L, ms in grid:
            for m2 in ms:
                seed += 1
                rows.append(sk_row(stage, Z, L, m2, seed))
        return rows
    if stage == "zeff9":
        # LOCAL: statistics for the moat zeros next to Z=0 (zeff5: Z_eff within +-0.003 of zero
        # over a wide m2 range, zero sensitive to the fit weights).  New masses interleaved
        # with zeff5, 16000 samples each.
        grid = [(-0.03, (-0.5, -0.65, -0.8)), (-0.02, (-0.45, -0.55, -0.75)), (-0.01, (0.05, -0.2, -0.45))]
        rows, seed = [], 8200
        for Z, ms in grid:
            for m2 in ms:
                seed += 1
                rows.append(sk_row(stage, Z, 48, m2, seed, samples=16000))
        return rows
    if stage == "ulam5":
        # LOCAL: follow the plunge of the uniform <-> lamellar line (ulam4: Z=-1.45 (-4.45,-4.15),
        # Z=-1.5 above -4.7, Z=-1.6 (-6.0,-5.5), Z=-2 below -7.0).  Close Z=-1.5; add Z=-1.7/-1.8.
        grid = {-1.5: (7, (-4.3, -4.5)), -1.7: (7, (-6.5, -7.5)), -1.8: (8, (-7.0, -8.0))}
        rows, seed = [], 8300
        for Z, (n, ms) in grid.items():
            for m2 in ms:
                seed += 1
                rows.append(sk_row(stage, Z, 48, m2, seed, samples=4000, skip=25, therm=2000,
                                   init=("slab", n)))
        return rows
    if stage == "ulam6":
        # LOCAL: second box size where the uniform <-> lamellar line plunges (L=64 at Z=-1.45 and
        # -1.6, bracketing the L=48 lines (-4.45,-4.15) and (-6.0,-5.5)), and a 3x longer L=48
        # run at Z=-2, m2=-8 (ulam4: perpendicular slabs drifting toward lamellae, unresolved).
        rows, seed = [], 8400
        for Z, n, ms in ((-1.45, 8, (-4.15, -4.45)), (-1.6, 9, (-5.5, -6.0))):
            for m2 in ms:
                seed += 1
                rows.append(sk_row(stage, Z, 64, m2, seed, samples=4000, skip=25, therm=2000,
                                   init=("slab", n)))
        seed += 1
        rows.append(sk_row(stage, -2.0, 48, -8.0, seed, samples=12000, skip=25, therm=2000,
                           init=("slab", 8)))
        return rows
    if stage == "ulam7":
        # LOCAL: more points on the uniform<->lamellar line (L=48 slab direct coexistence, as
        # ulam..ulam6).  Brackets so far: Z=-1.1 (-2.9,-2.8), -1.3 (-3.5,-3.4), -1.45
        # (-4.45,-4.3), -1.5 (-4.7,-4.5), -1.6 (-6.0,-5.5).  New Z between them, at m2 ~ -3.1,
        # -3.8 and -5.2, plus the midpoint of the wide Z=-1.6 bracket.  n: commensurate wave
        # number nearest the bare moat at L=48.  Fourier-accelerated HMC.
        FA = (1.0, -1.0, 0.5, 0.12, 13)
        grid = {-1.2: (6, (-3.05, -3.2)), -1.375: (6, (-3.7, -3.85, -4.0)),
                -1.55: (7, (-5.0, -5.25, -5.5)), -1.6: (7, (-5.75,))}
        rows, seed = [], 9200
        for Z, (n, ms) in grid.items():
            for m2 in ms:
                seed += 1
                rows.append(sk_row(stage, Z, 48, m2, seed, samples=4000, skip=25, therm=2000,
                                   init=("slab", n), fa=FA))
        return rows
    if stage == "trip15":
        # NCSHARE gpu (user, 2026-12-15): the split point of Fig. 11b, (Z, m2) = (-1.0625, -2.74), at L=64
        # (split points default to L=64).  Same three starts as trip3 there: symslab, unisym, slab;
        # n=7 (period 9.14), 8000 samples as trip12/13.
        FA = (1.0, -1.0, 0.5, 0.12, 13)
        return [sk_row(stage, -1.0625, 64, -2.74, 14500 + k + 1, samples=8000, skip=25, therm=2000,
                       init=(init, 7), fa=FA) for k, init in enumerate(("symslab", "unisym", "slab"))]
    if stage == "trip14":
        # NCSHARE gpu (user, 2026-12-15): close the open sym-lam bracket at Z=-1.1125 (lamellar at -2.36,
        # no symmetric box above).  symslab n=5, L=48, protocol as trip9.
        FA = (1.0, -1.0, 0.5, 0.12, 13)
        return [sk_row(stage, -1.1125, 48, m2, 14400 + k + 1, samples=4000, skip=25, therm=2000,
                       init=("symslab", 5), fa=FA) for k, m2 in enumerate((-2.32, -2.34))]
    if stage in ("trip12", "trip13"):
        # User, 2026-12-14: second box size for the period-checked sym-lam line near the junction.
        # L=64, n=7 (period 9.14, closest to the n=5 L=48 period 9.6), symslab, FA-HMC, 8000 samples
        # as junc5.  trip12 LOCAL (Z=-1.1, -1.0875), trip13 (Z=-1.125, -1.15) LOCAL after the NCShare group QOS cap (216000 billing-min) was hit 2026-12-14; masses = the
        # L=48 brackets.
        FA = (1.0, -1.0, 0.5, 0.12, 13)
        if stage == "trip12":
            pts, seed = ((-1.1, -2.38), (-1.1, -2.34), (-1.0875, -2.40), (-1.0875, -2.36)), 14200
        else:
            pts, seed = ((-1.125, -2.34), (-1.125, -2.30), (-1.15, -2.34), (-1.15, -2.30)), 14300
        return [sk_row(stage, Z, 64, m2, seed + k + 1, samples=8000, skip=25, therm=2000,
                       init=("symslab", 7), fa=FA) for k, (Z, m2) in enumerate(pts)]
    if stage in ("trip10", "trip11"):
        # 2026-12-14, after trip7/trip9: n=5 (period 9.6) lamellae beat the symmetric phase where the
        # n=6 (period 8) boxes lost (Z=-1.0875..-1.125), so near the junction the n=6 boxes were
        # period-frustrated.  trip10 (LOCAL): n=5 upper bounds still missing, plus n=4 (period 12)
        # checks at the same points (does a longer period move the line further?).
        # trip11 (NCSHARE): n=5 repeats of the trip8 uniform|lamellar boxes on the uniform side
        # (do the lamellae with the better period win there?).  L=48, FA-HMC, protocol as trip4.
        FA = (1.0, -1.0, 0.5, 0.12, 13)
        spec = []
        if stage == "trip10":
            for Z, ms in ((-1.0875, (-2.36, -2.32)), (-1.1, (-2.34, -2.30)), (-1.125, (-2.30,))):
                spec += [(Z, m2, "symslab", 5) for m2 in ms]
            for Z, ms in ((-1.0875, (-2.40, -2.36)), (-1.1, (-2.38, -2.34)), (-1.0625, (-2.42, -2.38))):
                spec += [(Z, m2, "symslab", 4) for m2 in ms]
            seed = 14000
        else:
            for Z, ms in ((-1.1075, (-2.87, -2.90)), (-1.1225, (-2.925, -2.955)), (-1.1375, (-2.97, -3.00)), (-1.16, (-3.02, -3.05))):
                spec += [(Z, m2, "slab", 5) for m2 in ms]
            seed = 14100
        rows = []
        for Z, m2, init, n in spec:
            seed += 1
            rows.append(sk_row(stage, Z, 48, m2, seed, samples=4000, skip=25, therm=2000, init=(init, n), fa=FA))
        return rows
    if stage in ("trip8", "trip9"):
        # User, 2026-12-14: more Fig. 11b boxes along three lines.  L=48, FA-HMC, protocol as trip4.
        # trip8 (NCSHARE): (i) symmetric-uniform line for Z > -0.95, unisym starts at the line
        #   m2_line = -2.488 + 2.02 (Z + 0.95) (U4 crossings) +-0.04, +-0.08;
        #   (ii) uniform-lamellar line below the junction, slab starts, n=6 as trip5 (consistent
        #   with the existing brackets), at the trip5 line (-2.85 .. -3.00) +-0.02, +-0.05.
        # trip9 (LOCAL): symmetric-lamellar line for Z < -1.1, symslab starts with n=5 as trip7.
        FA = (1.0, -1.0, 0.5, 0.12, 13)
        rows, spec = [], []
        if stage == "trip8":
            for Z in (-0.9375, -0.925, -0.9125, -0.9):
                ml = -2.488 + 2.02 * (Z + 0.95)
                spec += [(Z, round(ml + d, 3), "unisym", 5) for d in (0.08, 0.04, -0.04, -0.08)]
            for Z, ml in ((-1.1075, -2.85), (-1.1225, -2.905), (-1.1375, -2.95), (-1.16, -3.00)):
                spec += [(Z, round(ml + d, 3), "slab", 6) for d in (0.05, 0.02, -0.02, -0.05)]
            seed = 13800
        else:
            for Z, ms in ((-1.1125, (-2.36, -2.40, -2.44)), (-1.1375, (-2.32, -2.36, -2.40)), (-1.16, (-2.30, -2.34))):
                spec += [(Z, m2, "symslab", 5) for m2 in ms]
            seed = 13900
        for Z, m2, init, n in spec:
            seed += 1
            rows.append(sk_row(stage, Z, 48, m2, seed, samples=4000, skip=25, therm=2000, init=(init, n), fa=FA))
        return rows
    if stage == "trip7":
        # LOCAL (2026-12-14): commensurability check of the upper sym-lam line.  trip4/trip6 (and slam2/3)
        # at Z <= -1.0875 start with n=6 layers in L=48 (period 8), while the junc boxes at Z=-1.075 used
        # n=5 (period 9.6); the preferred period here is ~11-12 (qlro fits), so n=6 squeezes the layers and
        # can push the apparent line down (Z=-1.0875 symmetric to -2.48 next to lamellar -2.40 at -1.075).
        # Same points with n=5.  symslab, L=48, as trip4.
        FA = (1.0, -1.0, 0.5, 0.12, 13)
        grid = {-1.0875: (-2.40, -2.44, -2.48), -1.1: (-2.38, -2.42), -1.125: (-2.34, -2.38), -1.15: (-2.30, -2.34)}
        rows, seed = [], 13700
        for Z, ms in grid.items():
            for m2 in ms:
                seed += 1
                rows.append(sk_row(stage, Z, 48, m2, seed, samples=4000, skip=25, therm=2000,
                                   init=("symslab", 5), fa=FA))
        return rows
    if stage == "trip6":
        # LOCAL (2026-12-14, follow-up of trip4 in the user's Fig. 11b request): close the remaining
        # gaps on the symmetric-lamellar line.  Z=-1.0875 was symmetric up to -2.44 while its
        # neighbours are lamellar at -2.45: repeat -2.44 (new seed) and add -2.48/-2.52; Z=-1.15
        # split at -2.36: add -2.32; Z=-1.125: -2.38 between sym -2.36 and lam -2.40; Z=-1.0625:
        # -2.54 between lam -2.50 and slab -2.58.  symslab starts, L=48, as trip4.
        FA = (1.0, -1.0, 0.5, 0.12, 13)
        grid = {-1.0875: (-2.44, -2.48, -2.52), -1.15: (-2.32,), -1.125: (-2.38,), -1.0625: (-2.54,)}
        rows, seed = [], 13600
        for Z, ms in grid.items():
            n = 6 if Z <= -1.07 else 5
            for m2 in ms:
                seed += 1
                rows.append(sk_row(stage, Z, 48, m2, seed, samples=4000, skip=25, therm=2000,
                                   init=("symslab", n), fa=FA))
        return rows
    if stage in ("trip4", "trip5"):
        # User, 2026-12-13: more boxes along the two first-order lines inside the Fig. 11b inset.
        # trip4 (LOCAL): symmetric-lamellar line, symslab starts -- the upper boundary from Z=-1.0625
        # to -1.15 near m2=-2.4, and the right (pocket) boundary at Z=-1.0375/-1.0625.
        # trip5 (NCSHARE): uniform-lamellar line below the junction, slab (uniform/lamellar) starts,
        # Z=-1.115..-1.15.  L=48, FA-HMC, protocol as trip3.
        FA = (1.0, -1.0, 0.5, 0.12, 13)
        if stage == "trip4":
            grid, init, seed = {-1.0375: (-2.46, -2.52, -2.58, -2.64, -2.70), -1.0625: (-2.38, -2.42, -2.46, -2.50, -2.58),
                                -1.0875: (-2.36, -2.40, -2.44), -1.1: (-2.38, -2.42), -1.125: (-2.36, -2.40, -2.44),
                                -1.15: (-2.36, -2.40, -2.44)}, "symslab", 13000
        else:
            grid, init, seed = {-1.115: (-2.83, -2.87, -2.91), -1.13: (-2.86, -2.90, -2.94),
                                -1.15: (-2.92, -2.96, -3.00)}, "slab", 13500
        rows = []
        for Z, ms in grid.items():
            n = 6 if Z <= -1.07 else 5
            for m2 in ms:
                seed += 1
                rows.append(sk_row(stage, Z, 48, m2, seed, samples=4000, skip=25, therm=2000,
                                   init=(init, n), fa=FA))
        return rows
    if stage == "trip3":
        # LOCAL (user, 2026-12-12): denser grid where the symmetric, lamellar and uniform phases
        # meet (Fig. 11b): between Z = -1.09 (lam -2.82 / uni -2.86) and -1.08 (sym -2.76 / uni
        # -2.80), and the symmetric strip at Z = -1.075 .. -1.0625.  Every point gets all three
        # two-phase starts (symslab, unisym, slab) so each pair of phases is tested directly.
        # L=48, FA-HMC, protocol as trip/trip2.
        FA = (1.0, -1.0, 0.5, 0.12, 13)
        grid = {-1.09: (-2.74, -2.80, -2.84), -1.085: (-2.74, -2.77, -2.80, -2.83),
                -1.08: (-2.72, -2.78), -1.075: (-2.72, -2.78), -1.0625: (-2.66, -2.70, -2.74, -2.78)}
        rows, seed = [], 12000
        for Z, ms in grid.items():
            n = 6 if Z <= -1.07 else 5
            for m2 in ms:
                for init in ("symslab", "unisym", "slab"):
                    seed += 1
                    rows.append(sk_row(stage, Z, 48, m2, seed, samples=4000, skip=25, therm=2000,
                                       init=(init, n), fa=FA))
        return rows
    if stage == "trip2":
        # LOCAL: refine the triple point (~(-1.085,-2.77)) and the pocket tip (~Z=-1.02), with
        # L=64 checks of the re-entrant symmetric strip.  FA-HMC.
        FA = (1.0, -1.0, 0.5, 0.12, 13)
        spec = [(-1.09, 48, 6, "unisym", (-2.78, -2.82), 9901), (-1.08, 48, 6, "symslab", (-2.74, -2.78), 9911),
                (-1.08, 48, 6, "unisym", (-2.76, -2.80), 9921), (-1.0125, 48, 5, "symslab", (-2.50, -2.54), 9931),
                (-1.05, 64, 7, "unisym", (-2.69,), 9941), (-1.075, 64, 7, "symslab", (-2.73,), 9951)]
        rows = []
        for Z, L, n, init, ms, s0 in spec:
            for k, m2 in enumerate(ms):
                rows.append(sk_row(stage, Z, L, m2, s0 + k, samples=4000, skip=25, therm=2000,
                                   init=(init, n), fa=FA))
        return rows
    if stage == "trip":
        # LOCAL: with absolute shell-power classification (2026-12-01) the lamellar region near
        # the junction is a pocket: at Z=-1.075..-1.025 the symmetric phase reappears between
        # the lamellae and the uniform phase (e.g. Z=-1.075: lamellar to -2.70, symmetric at
        # -2.75, uniform at -2.85).  Locate the triple point (sym, lam, uni) near Z=-1.1..-1.08
        # and test the symmetric<->uniform line directly with a new half-symmetric/half-uniform
        # start (unisym).  L=48, FA-HMC.
        FA = (1.0, -1.0, 0.5, 0.12, 13)
        spec = [(-1.1, "symslab", 6, (-2.75, -2.85), 9801), (-1.1, "slab", 6, (-2.85,), 9811),
                (-1.09, "symslab", 6, (-2.70, -2.78), 9821), (-1.09, "slab", 6, (-2.78, -2.86), 9831),
                (-1.1, "unisym", 6, (-2.80, -2.88), 9841), (-1.075, "unisym", 6, (-2.75, -2.82), 9851),
                (-1.05, "unisym", 5, (-2.66, -2.72), 9861)]
        rows = []
        for Z, init, n, ms, s0 in spec:
            for k, m2 in enumerate(ms):
                rows.append(sk_row(stage, Z, 48, m2, s0 + k, samples=4000, skip=25, therm=2000,
                                   init=(init, n), fa=FA))
        return rows
    if stage == "junc6":
        # LOCAL: the band-CV umbrella (bJ, L=24) finds the lamellar peak dominant at Z=-1.0 for
        # -2.54 < m2 < -2.42 and at -1.025 down to -2.62, so the junction may lie at Z > -1.0.
        # Direct coexistence (L=48, FA) on both sides of the M^2-umbrella line at Z=-0.975
        # (L24 m_eq ~ -2.53) and -0.95 (-2.478).
        FA = (1.0, -1.0, 0.5, 0.12, 13)
        spec = [(-0.975, "symslab", (-2.47, -2.51), 9701), (-0.975, "slab", (-2.55, -2.59), 9711),
                (-0.95, "symslab", (-2.42, -2.46), 9721), (-0.95, "slab", (-2.50, -2.54), 9731)]
        rows = []
        for Z, init, ms, s0 in spec:
            for k, m2 in enumerate(ms):
                rows.append(sk_row(stage, Z, 48, m2, s0 + k, samples=4000, skip=25, therm=2000,
                                   init=(init, 5), fa=FA))
        return rows
    if stage == "junc5":
        # LOCAL: the symmetric|lamellar boxes at Z=-1.05 (-2.38/-2.42) and -1.025 (-2.42/-2.46)
        # did not resolve at L=48 (junc4).  Longer L=64 runs at the middle masses.  FA-HMC.
        FA = (1.0, -1.0, 0.5, 0.12, 13)
        return [sk_row(stage, Z, 64, m2, s0, samples=8000, skip=25, therm=2000, init=("symslab", 7), fa=FA)
                for Z, m2, s0 in ((-1.05, -2.42, 9601), (-1.025, -2.46, 9611))]
    if stage == "junc4":
        # LOCAL: symmetric edge of the lamellar window near the junction (junc3: lamellae win at
        # -2.45 (Z=-1.075) and -2.50 (Z=-1.05); Z=-1.05 at -2.45 unresolved).  FA-HMC.
        FA = (1.0, -1.0, 0.5, 0.12, 13)
        spec = [(-1.075, (-2.35, -2.40), 9401), (-1.05, (-2.38, -2.42), 9411),
                (-1.025, (-2.42, -2.46), 9421)]
        rows = []
        for Z, ms, s0 in spec:
            for k, m2 in enumerate(ms):
                rows.append(sk_row(stage, Z, 48, m2, s0 + k, samples=4000, skip=25, therm=2000,
                                   init=("symslab", 5), fa=FA))
        return rows
    if stage == "bJ":
        # LOCAL: at Z=-1.0 the symmetric|lamellar boxes never resolve (perpendicular boxes stay
        # at an intermediate shell power for 300k sweeps, L=48 and 64).  Band-CV umbrella (all
        # modes with 0.2 <= k2 <= 0.7: the lamellar wave numbers and the soft region) at L=24
        # gives P(P_band) directly: is there a lamellar minimum at Z=-1.0 / -1.025?  FA-HMC.
        FA = (1.0, -1.0, 0.5, 0.12, 13)
        rows = []
        for i, (Z, m2) in enumerate(((-1.0, -2.53), (-1.0, -2.57), (-1.025, -2.53), (-1.025, -2.57))):
            # 0 round trips after 440k sweeps with the 30% gate: fixed warm-up instead
            # (as uline48, r14); sampling parameters unchanged, the started row resumes.
            r = umbrella_row(stage, Z, 0.42, 24, m2, 9500 + i, smax=0.5, kind="band",
                             max_therm=600000, fa=FA, min_rt=0.0, therm=300000)
            r.update({"CVU_BAND_LO": 0.2, "CVU_BAND_HI": 0.7})
            rows.append(r)
        return rows
    if stage == "junc3":
        # LOCAL: junc/junc2 found the lamellar window still open at Z=-1.05 (lamellae beat the
        # symmetric phase at -2.55/-2.62 and the uniform phase at -2.66; uniform wins at -2.72)
        # and at -1.075 (lam-uni in (-2.85,-2.75)); at Z=-1.0 the perpendicular symmetric|lamellar
        # boxes stay unresolved at -2.50/-2.56 and uniform wins against lamellae at -2.70.
        # Upper (symmetric) edge at -1.05/-1.075, both pairs at -1.025, longer runs at -1.0.
        FA = (1.0, -1.0, 0.5, 0.12, 13)
        spec = [(-1.05, 48, 5, "symslab", (-2.45, -2.50), 4000, 9301),
                (-1.075, 48, 5, "symslab", (-2.45, -2.50), 4000, 9311),
                (-1.025, 48, 5, "symslab", (-2.50, -2.56, -2.62), 4000, 9321),
                (-1.025, 48, 5, "slab", (-2.60, -2.66), 4000, 9331),
                (-1.0, 48, 5, "symslab", (-2.53,), 12000, 9341),
                (-1.0, 64, 7, "symslab", (-2.53,), 6000, 9351)]
        rows = []
        for Z, L, n, init, ms, ns, s0 in spec:
            for k, m2 in enumerate(ms):
                rows.append(sk_row(stage, Z, L, m2, s0 + k, samples=ns, skip=25, therm=2000,
                                   init=(init, n), fa=FA))
        return rows
    if stage == "junc2":
        # LOCAL: brackets on both sides of the junc rows (Z=-1.05, L=48) and a box-size check.
        # Z=-1.0: symmetric|lamellar above the sym-uni m_eq -2.584; Z=-1.075: both pairs;
        # Z=-1.05 at L=64 (n=7).  Fourier-accelerated HMC (exact; benchmark fa71c58).
        FA = (1.0, -1.0, 0.5, 0.12, 13)
        rows = []
        spec = [(-1.0, 48, 5, "symslab", (-2.50, -2.56), 9101),
                (-1.075, 48, 5, "symslab", (-2.55, -2.62, -2.70), 9111),
                (-1.075, 48, 5, "slab", (-2.75, -2.85), 9121),
                (-1.05, 64, 7, "symslab", (-2.62,), 9131),
                (-1.05, 64, 7, "slab", (-2.72, -2.8), 9141)]
        for Z, L, n, init, ms, s0 in spec:
            for k, m2 in enumerate(ms):
                rows.append(sk_row(stage, Z, L, m2, s0 + k, samples=4000, skip=25, therm=2000,
                                   init=(init, n), fa=FA))
        return rows
    if stage == "junc":
        # LOCAL: the junction.  At Z=-1.0 the symmetric->uniform line (uline_ext L24 m_eq -2.584)
        # meets the uniform<->lamellar brackets (-2.6..-2.7); at Z=-1.1 the lamellar phase still
        # separates them (sym-lam above -2.5, u-l -2.85).  Direct coexistence at Z=-1.05:
        # symmetric|lamellar (symslab) above and uniform|lamellar (slab) below the M^2-umbrella
        # m_eq -2.700.  n=5: between the bare (5.6) and renormalized (~4) wave numbers at L=48.
        rows, seed = [], 9000
        for m2 in (-2.55, -2.62, -2.68):
            seed += 1
            rows.append(sk_row(stage, -1.05, 48, m2, seed, samples=4000, skip=25, therm=2000,
                               init=("symslab", 5)))
        for m2 in (-2.66, -2.72, -2.8, -2.9):
            seed += 1
            rows.append(sk_row(stage, -1.05, 48, m2, seed, samples=4000, skip=25, therm=2000,
                               init=("slab", 5)))
        return rows
    if stage == "zeff11":
        # LOCAL: follow the S(k) peak at Z=-1.05 down to the transition (uline_ext L24 m_eq
        # -2.700; zeff stopped at -2.6 with k2* ~ 0.15) to show it reaches k -> 0 (Fig. sk).
        rows, seed = [], 8900
        for m2 in (-2.63, -2.66, -2.68, -2.70):
            seed += 1
            rows.append(sk_row(stage, -1.05, 64, m2, seed, samples=8000))
        return rows
    if stage == "zeff10":
        # LOCAL: volume check of the moat zero next to Z=0: L=64 at Z=-0.03 around -0.68(2).
        rows, seed = [], 8500
        for m2 in (-0.6, -0.75):
            seed += 1
            rows.append(sk_row(stage, -0.03, 64, m2, seed, samples=8000))
        return rows
    if stage == "slam3":
        # LOCAL: narrow the widest symslab brackets (slam/slam2, L=48) at the cubic-fit crossing
        # (fig_phase_diagram.symlam_fit), and test the Z8 L=20 band-CV point (-2.301) at L=48
        # (p=8 lamellae are commensurate: n=6).
        Z8 = -8 * math.sin(math.pi / 8) ** 2
        grid = {-3.0: (10, (-0.7,)), -2.5: (9, (-1.40,)), -2.25: (9, (-1.68,)), -2.0: (8, (-1.91,)),
                -1.25: (6, (-2.33,)), -1.1: (6, (-2.45,)), Z8: (6, (-2.30, -2.38))}
        rows, seed = [], 8800
        for Z, (n, ms) in grid.items():
            for m2 in ms:
                seed += 1
                rows.append(sk_row(stage, Z, 48, m2, seed, samples=4000, skip=25, therm=2000,
                                   init=("symslab", n)))
        return rows
    if stage == "slam2":
        # LOCAL: second symslab pass (slam, L=48: Z=-2.5 line in (-1.45,-1.30), Z=-2 at -1.86,
        # Z=-1.75 near -2.05 (7:1 lamellar), Z=-1.5 in (-2.25,-2.10), Z=-3 lamellar up to -0.8).
        # Extends the line toward the meeting region (Z=-1.25, -1.1; uniform side from ulam at
        # Z=-1.1 below -2.85) and adds Z=-2.25.
        grid = {-3.0: (10, (-0.6, -0.45, -0.3)), -2.25: (9, (-1.5, -1.62, -1.75)),
                -1.75: (7, (-1.95, -2.0)), -1.5: (7, (-2.17, -2.2)),
                -1.25: (6, (-2.25, -2.4, -2.55)), -1.1: (6, (-2.5, -2.6, -2.7))}
        rows, seed = [], 8700
        for Z, (n, ms) in grid.items():
            for m2 in ms:
                seed += 1
                rows.append(sk_row(stage, Z, 48, m2, seed, samples=4000, skip=25, therm=2000,
                                   init=("symslab", n)))
        return rows
    if stage == "slam":
        # LOCAL: direct coexistence for the symmetric <-> lamellar line (half disordered, half
        # lamellar; scripts/analyze_slam.py).  Calibration at Z=-2 (umbrella m_eq -1.861, L=30);
        # new Z in the gaps, masses from Hartree shifted by the measured offset (-0.5 at Z=-2,
        # -0.7 at Z=-1.3).  n: commensurate wave number nearest the bare moat at L=48.
        grid = {-2.0: (8, (-1.75, -1.86, -1.97)), -3.0: (10, (-0.8, -1.0, -1.2)),
                -2.5: (9, (-1.3, -1.45, -1.6)), -1.75: (7, (-1.9, -2.05, -2.2)),
                -1.5: (7, (-2.1, -2.25, -2.4))}
        rows, seed = [], 8600
        for Z, (n, ms) in grid.items():
            for m2 in ms:
                seed += 1
                rows.append(sk_row(stage, Z, 48, m2, seed, samples=4000, skip=25, therm=2000,
                                   init=("symslab", n)))
        return rows
    if stage == "ulam4":
        # LOCAL: uniform <-> lamellar line where it steepens (ulam3, perpendicular slabs: Z=-1.45
        # between -4.6 and -4.0, mixed at -4.3; lamellar wins at Z=-1.6 down to -5.0 and at
        # Z=-2.0 down to -6.0; MF multi-harmonic line -5.09 at Z=-1.6, none at Z=-2).
        grid = {-1.45: (6, (-4.15, -4.45)), -1.5: (7, (-4.7, -5.1)), -1.6: (7, (-5.5, -6.0, -6.5)),
                -2.0: (8, (-7.0, -8.0))}
        rows, seed = [], 8100
        for Z, (n, ms) in grid.items():
            for m2 in ms:
                seed += 1
                rows.append(sk_row(stage, Z, 48, m2, seed, samples=4000, skip=25, therm=2000,
                                   init=("slab", n)))
        return rows
    if stage == "ulam3":
        # LOCAL: uniform <-> lamellar line deeper in m2 for Z <= -1.45 (ulam/ulam2: lamellar
        # wins at Z=-1.45 down to -4.0, Z=-1.6/-2.0 down to -4.2).  Same slab protocol.
        grid = {-1.45: (6, (-4.3, -4.6)), -1.6: (7, (-4.6, -5.0)), -2.0: (8, (-5.0, -5.5, -6.0))}
        rows, seed = [], 7700
        for Z, (n, ms) in grid.items():
            for m2 in ms:
                seed += 1
                rows.append(sk_row(stage, Z, 48, m2, seed, samples=4000, skip=25, therm=2000,
                                   init=("slab", n)))
        return rows
    if stage == "ulam2":
        # LOCAL refinement of ulam (first pass: Z=-1.1 line in (-3.1,-2.7), Z=-1.3 in
        # (-3.6,-3.1), Z<=-1.6 lamellar down to -3.6); same slab protocol.
        grid = {-1.0: (5, (-2.7, -2.85, -3.0)), -1.1: (5, (-2.8, -2.9, -3.0)),
                -1.3: (6, (-3.25, -3.4)), -1.45: (6, (-3.4, -3.7, -4.0))}
        rows, seed = [], 7100
        for Z, (n, ms) in grid.items():
            for m2 in ms:
                seed += 1
                rows.append(sk_row(stage, Z, 48, m2, seed, samples=4000, skip=25, therm=2000,
                                   init=("slab", n)))
        return rows
    if stage == "zeff2":
        # Run plan r8.  The zeff m2_c guesses for -1.5 <= Z <= -1.17 were too high (the
        # deepest points still have m2_eff 0.2-0.45); follow the peak down to ordering.
        grid = {-1.5: (-2.05, -2.15, -2.25), -1.3: (-2.1, -2.2, -2.3, -2.4),
                Z_P8: (-2.15, -2.25, -2.35, -2.45)}
        rows, seed = [], 6500
        for Z, ms in grid.items():
            for m2 in ms:
                seed += 1
                rows.append(sk_row(stage, Z, 48, m2, seed))
        return rows
    if stage == "ulineJ":
        # Run plan r17 (Hazel, 2 h jobs, scavenger_gpu when granted), replaces uline40.  Direct
        # coexistence (junc, junc2) puts the junction at -1.05 < Z_J < -1.0: at Z=-1.05 the M^2
        # umbrella m_eq sits on the uniform<->lamellar boundary, so G1 is decided just on the
        # symmetric side, at Z=-1.0 (L24 m_eq -2.584; L32 Hazel uline_ext, L40 NCShare uline48).
        # L=48 adds the fourth size there.  Profile as uline48 (fixed warm-up, no RT gate).
        rows = []
        for k, m2 in enumerate((-2.588, -2.596)):
            for init in ("disordered", "ordered"):
                seed = 2448 + 10 * k + 1000 * (init == "ordered")
                r = umbrella_row(stage, -1.0, 0.0, 48, m2, seed, smax=0.55, min_rt=0.0,
                                 max_therm=400000, samples=8000, kind="M2", init=init, therm=200000)
                r.pop("CVU_SHELL_Q")
                r["CVU_WINDOWS"] = str(int(round(int(r["CVU_WINDOWS"]) * 1.1 / 4) * 4))
                rows.append(r)
        return rows
    if stage == "uline40":
        # Run plan r16 (Hazel, 2 h jobs, scavenger_gpu when granted).  Gate G1 at the Z where
        # the L=24 data look most first order (uline_ext Z=-1.05 L24: barrier 6.1 T, U4_min
        # -3.6, m_eq -2.700); complements uline_ext L32 (Hazel) and uline48 L40/48 (NCShare).
        # Same profile as uline48: fixed warm-up, no round-trip gate.
        rows = []
        for k, m2 in enumerate((-2.700, -2.710)):
            for init in ("disordered", "ordered"):
                seed = 2340 + 10 * k + 1000 * (init == "ordered")
                r = umbrella_row(stage, -1.05, 0.0, 40, m2, seed, smax=0.55, min_rt=0.0,
                                 max_therm=350000, samples=8000, kind="M2", init=init, therm=150000)
                r.pop("CVU_SHELL_Q")
                r["CVU_WINDOWS"] = str(int(round(int(r["CVU_WINDOWS"]) * 1.1 / 4) * 4))
                rows.append(r)
        return rows
    if stage == "b15":
        # Run plan r16 (Hazel).  Symmetric->lamellar barrier vs L at Z=-1.5, between Z=-2
        # (first order, barrier ~ L^2) and the junction; band CV around the renormalized peak
        # (S(k): k2* 0.59-0.70 at Z=-1.5).  L=48 direct coexistence puts the line in
        # (-2.25,-2.20); small L sits higher (Z=-2: +0.024 from L30 to L18).
        pts = ((20, -2.17), (20, -2.23), (28, -2.20), (32, -2.19), (32, -2.23))
        caps = {20: 400000, 28: 900000, 32: 1300000}
        rows = []
        for i, (L, m2) in enumerate(pts):
            r = umbrella_row(stage, -1.5, 0.6, L, m2, 1900 + 10 * i + L, smax=0.5,
                             max_therm=caps[L], kind="band")
            r.update({"CVU_BAND_LO": 0.45, "CVU_BAND_HI": 0.85})
            rows.append(r)
        return rows
    if stage == "bline3":
        # Run plan r23 (user-approved 2026-12-07).  Z8 symmetric->lamellar barrier vs L in boxes
        # that hold the preferred layer period.  The Bragg-peak spectrum of the qlro boxes gives a
        # preferred period ~10 near the line (k2 = 0.382); L20 (n=2) and L28 (n=3, period 9.3) fit
        # it, L32 does not (n=3: k2 = 0.337 lies below the band and was the lamellar start field;
        # n=4: period 8, strongly compressed) -> no round trips and no stable coexistence at L32
        # (combined bline_Z8 L32: coexistence fraction 0.35, chi at the edge).  L30 and L40 hold
        # n = 3, 4 at period 10 (k2 = 0.382 inside the band, also the start shell).  Masses around
        # m_eq(L28) = -2.2912(16); Fourier-accelerated HMC as ulineM.
        FA = (1.0, -1.0, 0.5, 0.12, 13)
        pts = ((30, -2.28), (30, -2.31), (40, -2.285), (40, -2.30), (40, -2.315))
        caps = {30: 1100000, 40: 1800000}
        rows = []
        for i, (L, m2) in enumerate(pts):
            r = umbrella_row(stage, Z_P8, 0.382, L, m2, 2300 + 10 * i + L, smax=0.5,
                             max_therm=caps[L], kind="band", fa=FA)
            r.update({"CVU_BAND_LO": 0.36, "CVU_BAND_HI": 0.62})
            rows.append(r)
        return rows
    if stage == "bline11b":
        # NCSHARE (2026-12-13, follow-up of the user-approved bline11): the bline11 masses were below
        # the transition -- chi_s peaks at m2 = -2.299 (L20) and -2.344 (L30), at the edge of the
        # reweighting reach, with no equal-height point.  Rows at those masses, same protocol as
        # bline11, transport gate 0.1 as approved for the bline11 L30 rows.  Combined with bline11
        # per L in the analysis.
        FA = (1.0, -1.0, 0.5, 0.12, 13)
        pts = ((20, -2.30), (30, -2.33), (30, -2.35))
        caps = {20: 600000, 30: 1100000}
        rows = []
        for i, (L, m2) in enumerate(pts):
            r = umbrella_row(stage, -1.1, 0.382, L, m2, 11100 + 10 * i + L, smax=0.5, min_rt=0.1,
                             max_therm=caps[L], kind="band", fa=FA)
            r.update({"CVU_BAND_LO": 0.36, "CVU_BAND_HI": 0.62})
            rows.append(r)
        return rows
    if stage == "bline11":
        # 2026-12-13 (user): both L30 rows hit the 1.1M cap at 16% / 10% round-trip walkers; their gate
        # was lowered by hand in job.sh to CVU_MIN_RT=0.1 (m2=-2.40) and 0.09 (m2=-2.43) and they collected.
        # NCSHARE (user, 2026-12-12): symmetric->lamellar barrier vs L at Z = -1.1, right at the
        # junction, to contrast with the flat symmetric->uniform barriers of Fig. 6.  Protocol and
        # band exactly as bline3 (Z8): band CV k2 in [0.36, 0.62], start shell 0.382, boxes that
        # hold period-10 lamellae (L20 n=2, L30 n=3), FA-HMC, transport gate min_rt 0.3.  Masses:
        # the L=48 coexistence bracket moves from (-2.38, -2.30) at Z8 to (-2.45, -2.40) at -1.1,
        # and m_eq(Z8) = -2.301 (L20), -2.291 (L28), so m_eq(-1.1) ~ -2.42 +- 0.03.  L40 follows
        # (Hazel) once L20/L30 fix m_eq.  Decided 2026-12-14 (user): no L40 row.
        FA = (1.0, -1.0, 0.5, 0.12, 13)
        pts = ((20, -2.39), (20, -2.44), (30, -2.40), (30, -2.43))
        caps = {20: 600000, 30: 1100000}
        rows = []
        for i, (L, m2) in enumerate(pts):
            r = umbrella_row(stage, -1.1, 0.382, L, m2, 11000 + 10 * i + L, smax=0.5,
                             max_therm=caps[L], kind="band", fa=FA)
            r.update({"CVU_BAND_LO": 0.36, "CVU_BAND_HI": 0.62})
            rows.append(r)
        return rows
    if stage == "uline48":
        # Run plan r13 (user-approved 2026-11-28): G1 at larger L.  At L <= 32 the equal-weight
        # barrier stops shrinking for Z <= -0.9 (3.6-4.1 kT) with the ordered peak fixed at
        # |M| ~ 0.68, chi_max ~ L^2.9: weak first order with xi > 32, or crossover.  Profile as
        # uline (M^2 CV, smax 0.55, windows x1.1); masses bracket chi_max / equal weight
        # extrapolated from L=24/32 (Z=-0.95) and L=20/24 (Z=-1.0).
        grid = [(-0.95, 40, (-2.481, -2.491)), (-0.95, 48, (-2.482, -2.492)),
                (-1.0, 40, (-2.590, -2.600)), (-0.9, 48, (-2.382, -2.390))]
        # r14: runs on NCShare H200s (~1 sweep/s at L48).  The 30 % round-trip gate would
        # need millions of sweeps here (uline L32 needed ~0.74M, uline_ext L24 >0.9M), so
        # the warm-up is fixed instead (min_rt 0); each stiff window relaxes locally, and the
        # ordered/disordered starts plus first-/second-half comparisons check equilibration.
        therm = {40: 150000, 48: 200000}
        rows = []
        for Z, L, ms in grid:
            for k, m2 in enumerate(ms):
                for init in ("disordered", "ordered"):
                    seed = 2000 + L + 10 * k + 1000 * (init == "ordered") + 100 * (Z < -0.97) + 200 * (Z > -0.92)
                    r = umbrella_row(stage, Z, 0.0, L, m2, seed, smax=0.55, min_rt=0.0,
                                     max_therm=therm[L] + 200000, samples=8000, kind="M2",
                                     init=init, therm=therm[L])
                    r.pop("CVU_SHELL_Q")
                    r["CVU_WINDOWS"] = str(int(round(int(r["CVU_WINDOWS"]) * 1.1 / 4) * 4))
                    rows.append(r)
        return rows
    if stage == "ulineI":
        # HAZEL (user, 2026-12-22): L=32 on the Ising side of the uniform line, so that the
        # Binder crossing L=24/32 exists at every Z of Fig. 5(b) (L=24 is in umbrella_binder_Z*).
        # Same profile as "uline" (M^2 CV, plain HMC, min_rt 0.3, 8000 samples, windows x1.1),
        # 3 masses = L20/24 crossing mass + (-0.02, 0, +0.02), ordered/disordered starts;
        # smax 0.4 as in the umbrella_binder campaigns at these Z (0.55 at Z=-0.75).
        rows = []
        for Z, mc in ULINEI_CENTERS.items():
            for k, dm in enumerate((-0.02, 0.0, 0.02)):
                m2 = round(mc + dm, 4)
                for init in ("disordered", "ordered"):
                    r = umbrella_row(stage, Z, 0.0, 32, m2, 9950 + 10 * k + (init == "ordered"),
                                     smax=0.55 if Z == -0.75 else 0.4, min_rt=0.3, max_therm=600000,
                                     samples=8000, kind="M2", init=init, therm=20000)
                    r.pop("CVU_SHELL_Q")
                    r["CVU_WINDOWS"] = str(int(round(int(r["CVU_WINDOWS"]) * 1.1 / 4) * 4))
                    rows.append(r)
        return rows
    if stage == "uline":
        # Uniform-line gap fill (G1): M^2 umbrella, 3 masses around the extrapolated
        # chi_max location x 2 starts (ordered/disordered), L=24 and 32.  Profile from
        # the termination campaign (smax 0.55, kappa ~ V, windows ~ L^1.5), more samples.
        # Convert for analyze_transition_order.py with scripts/cv_to_schema3.py.
        rows = []
        for Z, mc in ULINE_CENTERS.items():
            for L in (24, 32):
                for k, dm in enumerate((-0.02, 0.0, 0.02)):
                    m2 = round(mc[L] + dm, 4)
                    for init in ("disordered", "ordered"):
                        r = umbrella_row(stage, Z, 0.0, L, m2, 700 + 10 * k + (init == "ordered"),
                                         smax=0.55, min_rt=0.3, max_therm=600000,
                                         samples=8000, kind="M2", init=init, therm=20000)
                        r.pop("CVU_SHELL_Q")
                        r["CVU_WINDOWS"] = str(int(round(int(r["CVU_WINDOWS"]) * 1.1 / 4) * 4))
                        rows.append(r)
        return rows
    if stage == "validate":
        # Same parameters as the local reference run s2/Zm2/L12/m2m1p73_s21, new seed.
        return [umbrella_row(stage, -2.0, 1.0, 12, -1.73, 121)]
    raise SystemExit(f"unknown stage {stage}")


# m2 at chi_max, extrapolated from L=12-24 (reports/transition_order/summary.csv).
# L20/L24 Binder crossing masses (binder_crossings.csv, 2026-12-22), centres of the ulineI rows.
ULINEI_CENTERS = {2.0: -0.596, 1.25: -0.728, 1.0: -0.788, 0.5: -0.951, 0.0: -1.228,
                  -0.25: -1.450, -0.5: -1.739, -0.75: -2.115}
ULINE_CENTERS = {-0.80: {24: -2.195, 32: -2.200}, -0.85: {24: -2.290, 32: -2.297},
                 -0.90: {24: -2.384, 32: -2.388}, -0.95: {24: -2.487, 32: -2.490}}

STAGES = ("s2_zm2", "s2_zm1172", "lro", "lro2")
ALL_STAGES = STAGES + ("validate", "uline", "s2_zm1172_prod", "s2_zm2_ext", "p9_pilot", "p9_mixed",
                       "p8_shift", "p8_mixed", "p9_L27", "zeff",
                       "b8", "b13", "b8_mixed", "uline_ext", "zeff2", "bline", "bline2", "ulam", "ulam2", "zeff3", "zeff4",
                       "zeff5", "zeff6", "ulam3", "zeffL", "ulamL", "zeff8", "ulam4", "zeff9", "ulam5", "ulam6", "zeff10", "slam", "slam2", "slam3", "zeff11", "junc", "junc2", "junc3", "junc4", "junc5", "junc6", "trip", "trip2", "uline1075", "uline28", "lro3", "snap", "bJ", "ulam7", "uline48", "uline40", "ulineJ", "ulineM", "b15", "qlro", "qlro0", "bline3", "ulineC", "ulineS", "uline36", "uline07", "uline07L", "qlro10", "qlroS", "ulineI", "ulineR", "trip3", "uline64", "bline11", "trip4", "trip5", "bline11b", "trip6", "trip7", "trip8", "trip9", "trip10", "trip11", "trip12", "trip13", "trip14", "trip15")


def manifest(stage: str) -> Path:
    return BASE / stage / "manifest.csv"


def env_of(row: dict) -> dict:
    env = {k: v for k, v in row.items() if k.startswith(("CVU_", "SK_")) and v != ""}
    env["CVU_GPU"] = "true"
    return env


def is_complete(row: dict) -> bool:
    return (Path(row["out"]) / "complete.json").is_file()


def label(row: dict) -> str:
    return f"cvu_{row['stage']}_Z{tag(round(float(row['Z']), 4))}_L{row['L']}_m2{tag(float(row['m2']))}_s{row['seed']}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", choices=("tsp", "slurm"),
                    default="slurm" if shutil.which("sbatch") else "tsp")
    ap.add_argument("--config", type=Path, help="Slurm JSON config (default configs/hpc/hazel.json)")
    ap.add_argument("--gpu", help="Slurm GPU type or comma list, e.g. l40s or l40s,h100,h200")
    ap.add_argument("--runtime-minutes", type=int, help="simulation budget per Slurm job")
    ap.add_argument("--lmin", type=int, default=0, help="only rows with L >= LMIN")
    ap.add_argument("--lmax", type=int, default=10**6, help="only rows with L <= LMAX")
    ap.add_argument("--match", default="", help="only rows whose run directory contains this text")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prepare"); p.add_argument("--stage", nargs="+", default=list(STAGES))
    s = sub.add_parser("submit"); s.add_argument("--stage", nargs="+", default=list(STAGES))
    s.add_argument("--dry-run", action="store_true")
    t = sub.add_parser("status"); t.add_argument("--stage", nargs="+", default=list(STAGES))
    f = sub.add_parser("refresh", help="slurm: rewrite job.sh of incomplete rows from the manifest (no submit)")
    f.add_argument("--stage", nargs="+", default=list(STAGES))
    args = ap.parse_args()
    cfg = slurm_backend.load_config(args.config, {"gpu_type": args.gpu,
                                                  "runtime_minutes": args.runtime_minutes})
    done_of = lambda r: Path(r["out"]) / "complete.json"
    for stage in args.stage:
        if stage not in ALL_STAGES:
            raise SystemExit(f"unknown stage {stage}")
        if args.cmd == "prepare":
            write_manifest(manifest(stage), stage_rows(stage))
            print(f"{stage}: wrote {manifest(stage)}")
            continue
        rows = [r for r in read_manifest(manifest(stage))
                if args.lmin <= int(r["L"]) <= args.lmax and args.match in r["out"]]
        print(stage, end=": ")
        if args.backend == "slurm":
            if args.cmd == "submit":
                n = slurm_backend.submit_rows_slurm(
                    rows, env_of=env_of, workdir_of=lambda r: Path(r["out"]), done_of=done_of,
                    command=[cfg["julia"], "--startup-file=no", f"--project={ROOT}", str(SCRIPT_OF.get(stage, SCRIPT))],
                    label=label, cfg=cfg, dry_run=args.dry_run)
                print(f"{n} job chains started")
            elif args.cmd == "refresh":
                n = slurm_backend.refresh_rows_slurm(
                    rows, env_of=env_of, workdir_of=lambda r: Path(r["out"]), done_of=done_of,
                    command=[cfg["julia"], "--startup-file=no", f"--project={ROOT}", str(SCRIPT_OF.get(stage, SCRIPT))],
                    label=label, cfg=cfg)
                print(f"{n} job scripts refreshed")
            else:
                slurm_backend.status_rows_slurm(rows, done_of=done_of, label=label)
        elif args.cmd == "submit":
            submit_rows(rows, command=lambda r: julia_command(SCRIPT_OF.get(stage, SCRIPT), env=env_of(r)),
                        is_complete=is_complete, label=label, dry_run=args.dry_run)
        else:
            status_rows(rows, is_complete=is_complete, label=label)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
