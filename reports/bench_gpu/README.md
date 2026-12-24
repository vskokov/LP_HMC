# Cross-GPU benchmark (2026-12-20)

Scripts: `scripts/bench_gpu_types.{jl,sh}` (LP_HMC production umbrella sweeps) and
`Dynamics/bench/bench_engines.jl` (Model A engines). One GPU per job, run alone on the card.
Raw CSVs: `hazel/` (Hazel short_gpu, jobs 2953841-6), `ncshare/` (NCShare gpu, job 881765),
`*_quark_*` (local A6000, tsp 211). Figure: `dyn_gpu_compare.pdf` (`make_fig.py`).
No A100 exists on Hazel; A30 (GA100 die, about half an A100) and A10 ran instead.

## LP_HMC: production CV-umbrella sweep, Gsite-leapfrog/s (ratio to H200)

| GPU | L32 NW344 plain | L48 NW632 plain | L40 NW484 FA | L48 NW632 FA |
|---|---|---|---|---|
| H200 (SXM, NCShare) | 9.79 (1.00) | 9.56 (1.00) | 4.81 (1.00) | 4.95 (1.00) |
| H200 NVL | 8.95 (0.91) | 8.61 (0.90) | 4.41 (0.92) | 4.48 (0.90) |
| RTX PRO 6000 Blackwell | 14.94 (1.53) | 16.81 (1.76) | 4.85 (1.01) | 5.34 (1.08) |
| H100 PCIe | 6.84 (0.70) | 7.17 (0.75) | 3.19 (0.66) | 3.29 (0.66) |
| L40S | 9.61 (0.98) | 9.93 (1.04) | 2.50 (0.52) | 2.56 (0.52) |
| RTX A6000 | 5.06 (0.52) | 5.86 (0.61) | 1.98 (0.41) | 2.20 (0.45) |
| A30 | 3.25 (0.33) | 3.07 (0.32) | 1.44 (0.30) | 1.44 (0.29) |
| A10 | 3.32 (0.34) | 3.52 (0.37) | 1.26 (0.26) | 1.39 (0.28) |

## Dynamics engines, large working sets (L≥128 or L³B ≥ ~100 MiB), ratio to H200

| GPU | A1/A2 (spectral) | B (Heun stencil) | C (Metropolis) |
|---|---|---|---|
| H200 | 1.00 | 1.00 | 1.00 |
| H200 NVL | 0.92 | 0.91 | 0.92 |
| RTX PRO 6000 Blackwell | 0.58-0.72 | 1.05 | 0.47 |
| H100 PCIe | 0.60-0.64 | 0.73 | 0.56 |
| L40S | 0.26-0.31 | 0.53 | 0.26 |
| RTX A6000 | 0.27-0.30 | 0.46 | 0.24 |
| A30 | 0.27-0.30 | 0.33 | 0.27 |
| A10 | 0.18-0.20 | 0.29 | 0.15 |

Below ~60-100 MiB (the field fits the 96-128 MB L2 of L40S / RTX PRO 6000) the RTX PRO 6000
is 1.2-1.6x faster than H200 and L40S is roughly at par; above it they drop to the curves in
the table. L40S and A30/A10 ran out of memory at the largest sizes (L=192, B=64).

## Reading

- The H200 advantage is memory bandwidth (4.8 TB/s) and capacity (141 GB): it is the fastest
  card once the working set is larger than the L2 cache, by 2-4x over L40S/A6000/A30 and
  1.4-1.8x over H100 PCIe, and it is the only one that runs every size.
- It is not the fastest card for cache-resident or compute-bound kernels: the RTX PRO 6000
  Blackwell wins plain (stencil) HMC by 1.5-1.8x and ties on Fourier-accelerated HMC.
- A100: not measured. Scaling A30 by the bandwidth/SM ratio suggests roughly 0.5-0.6x H200;
  treat as an estimate only.
