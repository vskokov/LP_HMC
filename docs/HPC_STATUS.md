# Hazel campaign status

Generated 2026-12-02 18:09 UTC by `scripts/hpc_status_report.py` on the cluster (branch `hazel-ops`). Run data are not in git; copy completed stages with rsync (docs/HPC.md §4).

## Operator notes

- **Hardware:** chains use `gpu_partners`/`short_gpu` with GPU types L40S, H100, H200 and RTX PRO 6000. They're picked per (re)submission. The `gpu` partition gave 2 four-hour H100 cycles, then nothing for 7 h. All rows are back on `short_gpu`. Throughput is about 8 sweeps/s at L=32 and 20–45 sweeps/s at L=24, per GPU.
- **`p9_mixed` (not yet in the run plan; approved by the user on Hazel 2026-11-20):** `p9_pilot` m²=−2.50/−2.65 cannot cross the gap between the uniform branch (P_shell≈0, |M|≈0.7) and the modulated branch (P_shell≳0.02) with the shell ladder. Both stopped with `exit=3` and 0 round trips; the checkpoint diagnostic is in the journal. `p9_mixed` redoes all four masses on s = M² − 2·P_shell over s∈[−0.95, 0.60] with 240 windows, MIN_SWAP 0.1. All four masses transport through the gap; see the round-trip counts below. Gate: −2.20/−2.35 need 30% round-trip walkers with a 1.5M cap; −2.50/−2.65 need 15% (36 walkers) with a 2.5M cap (user-approved 2026-11-21), because they transport more slowly across the uniform↔modulated switch.
- **`p9_pilot` m²=−2.20/−2.35** completed normally on the shell coordinate. The −2.50/−2.65 rows are superseded by `p9_mixed`, and their checkpoints are kept.
- **Run plan r5 (2026-11-22):** `s2_zm1172_prod` L32 rows are cancelled (checkpoints kept, not resubmitted). New stages `p8_mixed` (6), `p8_shift` (5) and `p9_L27` (2) were prepared and submitted on 2026-11-22 around 03:00 EST; the `p8_mixed` L16 rows run on Intel GPUs only.
- **Run plan r6 (2026-11-22):** `p8_shift` and `p8_mixed` are on HOLD. Their chains were cancelled around 13:30 EST, with no resubmit; all 11 checkpoints and data are kept. A one-off checkpoint push of `p9_mixed` and `s2_zm1172_prod` (115 MB) went to `checkpoints/` on the share. `uline`, `s2_zm2_ext` and `p9_L27` continue on the new `cv_umbrella.jl`.
- **Run plan r7 (2026-11-22):** new stage `zeff`, 171 unbiased S(k) runs (`sk_symmetric.jl`, plain HMC, 8 replicas, no umbrella), submitted around 14:00 EST. Their HMC columns show collect-phase acceptance; swap and round-trip columns don't apply.

- **ETA (2026-11-24 02:40 EST):** ~1–2 weeks for all stages except `b8_mixed`, 2–3 weeks with it; queue-limited (3–5 GPUs avg). Details: `ETA_2026-11-24.md` in the sync folder.

- **ANSWERED by run plan r10 (new stage `bline`) — was OPEN QUESTION (2026-11-25):** `b8` L=20 shows no coexistence (chi peak at m² −2.375, edge of range, above both simulated masses). Add an L=20 row near −2.40 to −2.45? See `QUESTION_b8_L20_2026-11-25.md` in the sync folder.

- **ANSWERED by run plan r11 (stage `bline2`) — was OPEN QUESTION (2026-11-26):** Z8 L20 line at m² −2.301(6) (bline L20), above the bline L28/L32 masses (−2.34, −2.40). Keep, add or move rows? See `QUESTION_bline_masses_2026-11-26.md` in the sync folder.

## Summary

| stage | complete | queued/running | idle |
|---|---|---|---|
| `b13` | 2/6 | 1 | 3 |
| `b15` | 2/5 | 3 | 0 |
| `b8` | 2/6 | 0 | 4 |
| `b8_mixed` | 0/4 | 1 | 3 |
| `bline` | 2/8 | 4 | 2 |
| `bline2` | 1/2 | 1 | 0 |
| `p8_mixed` | 0/6 | 0 | 6 |
| `p8_shift` | 2/5 | 3 | 0 |
| `p9_L27` | 0/2 | 0 | 2 |
| `p9_mixed` | 4/4 | 0 | 0 |
| `p9_pilot` | 2/4 | 0 | 2 |
| `s2_zm1172_prod` | 4/6 | 0 | 2 |
| `s2_zm2_ext` | 2/4 | 2 | 0 |
| `ulamL` | 12/12 | 0 | 0 |
| `uline` | 48/48 | 0 | 0 |
| `uline48` | 0/16 | 0 | 16 |
| `ulineJ` | 0/4 | 4 | 0 |
| `ulineM` | 0/12 | 10 | 2 |
| `uline_ext` | 16/24 | 5 | 3 |
| `validate` | 1/1 | 0 | 0 |
| `zeff` | 171/171 | 0 | 0 |
| `zeff2` | 11/11 | 0 | 0 |
| `zeffL` | 17/17 | 0 | 0 |

Running GPUs: N/A 1, l40s 4, rtx_6000_pro 3

During thermalization the HMC columns show the last check interval (ε adapts per window); for completed/collecting rows they show the whole collect phase. Round-trip walkers reset when collection starts.

## Runs

### `b13` (2/6 complete)

| run | state | phase | sweeps | collected | HMC acc (mean / min window) | min swap | round-trip walkers | ε median | cont |
|---|---|---|---|---|---|---|---|---|---|
| Zm1p3/L20/m2m2p39_s1320 | complete | collect | 223000 | 4000 | 0.800 / 0.727 | 0.383 | 0 | 0.02607 | 0 |
| Zm1p3/L20/m2m2p49_s1330 | complete | collect | 244000 | 4000 | 0.802 / 0.723 | 0.379 | 0 | 0.02556 | 1 |
| Zm1p3/L28/m2m2p44_s1328 | PD h100 | therm | 985305 | 0 | 0.802 / 0.754 | 0.401 | 27 | 0.02029 | 22 |
| Zm1p3/L28/m2m2p54_s1338 | IDLE | therm | 258000 | 0 | 0.800 / 0.787 | 0.399 | 0 | 0.02029 | 5 |
| Zm1p3/L32/m2m2p47_s1332 | IDLE | therm | 102293 | 0 | 0.801 / 0.741 | 0.395 | 0 | 0.01833 | 3 |
| Zm1p3/L32/m2m2p57_s1342 | IDLE | therm | 112394 | 0 | 0.800 / 0.754 | 0.397 | 0 | 0.01833 | 4 |

### `b15` (2/5 complete)

| run | state | phase | sweeps | collected | HMC acc (mean / min window) | min swap | round-trip walkers | ε median | cont |
|---|---|---|---|---|---|---|---|---|---|
| Zm1p5/L20/m2m2p17_s1920 | complete | collect | 231000 | 4000 | 0.799 / 0.710 | 0.397 | 0 | 0.02634 | 1 |
| Zm1p5/L20/m2m2p23_s1930 | complete | collect | 243000 | 4000 | 0.798 / 0.722 | 0.383 | 0 | 0.02607 | 1 |
| Zm1p5/L28/m2m2p2_s1948 | PD h100 | therm | 357895 | 0 | 0.800 / 0.785 | 0.403 | 0 | 0.0207 | 7 |
| Zm1p5/L32/m2m2p19_s1962 | PD l40s | therm | 392435 | 0 | 0.800 / 0.768 | 0.399 | 1 | 0.0187 | 12 |
| Zm1p5/L32/m2m2p23_s1972 | PD h200 | therm | 300305 | 0 | 0.799 / 0.754 | 0.399 | 1 | 0.0187 | 9 |

### `b8` (2/6 complete)

| run | state | phase | sweeps | collected | HMC acc (mean / min window) | min swap | round-trip walkers | ε median | cont |
|---|---|---|---|---|---|---|---|---|---|
| Zm1p1716/L20/m2m2p5_s1220 | complete | collect | 201000 | 4000 | 0.798 / 0.670 | 0.395 | 0 | 0.02582 | 0 |
| Zm1p1716/L20/m2m2p6_s1230 | complete | collect | 243000 | 4000 | 0.800 / 0.682 | 0.381 | 0 | 0.02556 | 1 |
| Zm1p1716/L28/m2m2p55_s1228 | IDLE | therm | 136046 | 0 | 0.801 / 0.630 | 0.397 | 0 | 0.02029 | 3 |
| Zm1p1716/L28/m2m2p65_s1238 | IDLE | therm | 88298 | 0 | 0.799 / 0.752 | 0.398 | 0 | 0.01989 | 2 |
| Zm1p1716/L32/m2m2p58_s1232 | IDLE | therm | 78583 | 0 | 0.799 / 0.767 | 0.395 | 0 | 0.01797 | 3 |
| Zm1p1716/L32/m2m2p68_s1242 | IDLE | therm | 90721 | 0 | 0.801 / 0.781 | 0.394 | 0 | 0.01797 | 3 |

### `b8_mixed` (0/4 complete)

| run | state | phase | sweeps | collected | HMC acc (mean / min window) | min swap | round-trip walkers | ε median | cont |
|---|---|---|---|---|---|---|---|---|---|
| Zm1p1716/L20/m2m2p7_s1420 | IDLE | therm | 2000000 | 0 | 0.800 / 0.785 | 0.164 | 0 | 0.02556 | 22 |
| Zm1p1716/L20/m2m2p9_s1430 | PD rtx_6000_pro | therm | 1934202 | 0 | 0.802 / 0.708 | 0.179 | 11 | 0.02556 | 20 |
| Zm1p1716/L28/m2m2p7_s1428 | IDLE | not started | | | | | | | 0 |
| Zm1p1716/L28/m2m2p9_s1438 | IDLE | not started | | | | | | | 0 |

### `bline` (2/8 complete)

| run | state | phase | sweeps | collected | HMC acc (mean / min window) | min swap | round-trip walkers | ε median | cont |
|---|---|---|---|---|---|---|---|---|---|
| Zm1p1716/L20/m2m2p36_s1620 | complete | collect | 180000 | 4000 | 0.802 / 0.704 | 0.393 | 0 | 0.02556 | 0 |
| Zm1p1716/L28/m2m2p34_s1638 | complete | collect | 815000 | 4000 | 0.801 / 0.710 | 0.381 | 0 | 0.01989 | 18 |
| Zm1p1716/L28/m2m2p4_s1648 | IDLE | therm | 164698 | 0 | 0.800 / 0.782 | 0.403 | 0 | 0.01989 | 4 |
| Zm1p1716/L32/m2m2p34_s1662 | PD h100 | therm | 788431 | 0 | 0.801 / 0.766 | 0.402 | 0 | 0.01833 | 25 |
| Zm1p1716/L32/m2m2p4_s1672 | IDLE | therm | 114000 | 0 | 0.800 / 0.785 | 0.401 | 0 | 0.01797 | 4 |
| Zm1p3/L28/m2m2p36_s1728 | PD h200 | therm | 1037241 | 0 | 0.799 / 0.747 | 0.403 | 15 | 0.02029 | 24 |
| Zm1p3/L32/m2m2p34_s1742 | PD rtx_6000_pro | therm | 786345 | 0 | 0.800 / 0.765 | 0.401 | 1 | 0.01833 | 26 |
| Zm1p3/L32/m2m2p4_s1752 | R l40s | therm | 878000 | 0 | 0.800 / 0.786 | 0.401 | 2 | 0.01833 | 27 |

### `bline2` (1/2 complete)

| run | state | phase | sweeps | collected | HMC acc (mean / min window) | min swap | round-trip walkers | ε median | cont |
|---|---|---|---|---|---|---|---|---|---|
| Zm1p1716/L28/m2m2p3_s1828 | complete | collect | 840000 | 4000 | 0.799 / 0.692 | 0.376 | 0 | 0.01989 | 19 |
| Zm1p1716/L32/m2m2p3_s1832 | PD h200 | therm | 770215 | 0 | 0.799 / 0.707 | 0.400 | 0 | 0.01833 | 25 |

### `p8_mixed` (0/6 complete)

| run | state | phase | sweeps | collected | HMC acc (mean / min window) | min swap | round-trip walkers | ε median | cont |
|---|---|---|---|---|---|---|---|---|---|
| Zm1p1716/L16/m2m2p6_s1016 | IDLE | therm | 637205 | 0 | 0.802 / 0.732 | 0.159 | 21 | 0.03017 | 3 |
| Zm1p1716/L16/m2m2p8_s1026 | IDLE | therm | 543000 | 0 | 0.800 / 0.786 | 0.176 | 1 | 0.03017 | 2 |
| Zm1p1716/L16/m2m3_s1036 | IDLE | therm | 547000 | 0 | 0.800 / 0.783 | 0.173 | 0 | 0.03017 | 2 |
| Zm1p1716/L24/m2m2p6_s1024 | IDLE | therm | 94802 | 0 | 0.800 / 0.778 | 0.135 | 0 | 0.02229 | 2 |
| Zm1p1716/L24/m2m2p8_s1034 | IDLE | therm | 152250 | 0 | 0.800 / 0.740 | 0.201 | 0 | 0.02229 | 3 |
| Zm1p1716/L24/m2m3_s1044 | IDLE | therm | 188000 | 0 | 0.800 / 0.782 | 0.177 | 0 | 0.02229 | 3 |

### `p8_shift` (2/5 complete)

| run | state | phase | sweeps | collected | HMC acc (mean / min window) | min swap | round-trip walkers | ε median | cont |
|---|---|---|---|---|---|---|---|---|---|
| Zm1p1716/L24/m2m2p75_s884 | complete | collect | 381000 | 4000 | 0.802 / 0.738 | 0.386 | 0 | 0.02229 | 3 |
| Zm1p1716/L24/m2m2p85_s894 | complete | collect | 762000 | 4000 | 0.803 / 0.679 | 0.379 | 0 | 0.02229 | 8 |
| Zm1p1716/L32/m2m2p78_s892 | PD rtx_6000_pro | therm | 315226 | 0 | 0.803 / 0.739 | 0.392 | 0 | 0.01797 | 10 |
| Zm1p1716/L32/m2m2p86_s902 | R rtx_6000_pro | therm | 512000 | 0 | 0.800 / 0.785 | 0.386 | 0 | 0.01797 | 15 |
| Zm1p1716/L32/m2m2p94_s912 | PD h100 | therm | 684102 | 0 | 0.795 / 0.676 | 0.382 | 1 | 0.01797 | 20 |

### `p9_L27` (0/2 complete)

| run | state | phase | sweeps | collected | HMC acc (mean / min window) | min swap | round-trip walkers | ε median | cont |
|---|---|---|---|---|---|---|---|---|---|
| Zm0p9358/L27/m2m2p42_s1100 | IDLE | therm | 255449 | 0 | 0.800 / 0.762 | 0.213 | 0 | 0.02017 | 6 |
| Zm0p9358/L27/m2m2p47_s1101 | IDLE | therm | 266530 | 0 | 0.801 / 0.772 | 0.180 | 0 | 0.01997 | 6 |

### `p9_mixed` (4/4 complete)

| run | state | phase | sweeps | collected | HMC acc (mean / min window) | min swap | round-trip walkers | ε median | cont |
|---|---|---|---|---|---|---|---|---|---|
| Zm0p9358/L18/m2m2p2_s950 | complete | collect | 816000 | 4000 | 0.798 / 0.720 | 0.213 | 0 | 0.02767 | 3 |
| Zm0p9358/L18/m2m2p35_s951 | complete | collect | 783000 | 4000 | 0.803 / 0.728 | 0.193 | 0 | 0.02712 | 3 |
| Zm0p9358/L18/m2m2p5_s952 | complete | collect | 1088000 | 4000 | 0.797 / 0.721 | 0.178 | 0 | 0.02767 | 5 |
| Zm0p9358/L18/m2m2p65_s953 | complete | collect | 1340000 | 4000 | 0.802 / 0.697 | 0.099 | 0 | 0.02712 | 6 |

### `p9_pilot` (2/4 complete)

| run | state | phase | sweeps | collected | HMC acc (mean / min window) | min swap | round-trip walkers | ε median | cont |
|---|---|---|---|---|---|---|---|---|---|
| Zm0p9358/L18/m2m2p2_s900 | complete | collect | 201000 | 4000 | 0.777 / 0.763 | 0.438 | 0 | | 0 |
| Zm0p9358/L18/m2m2p35_s901 | complete | collect | 108000 | 4000 | 0.771 / 0.343 | 0.380 | 0 | | 1 |
| Zm0p9358/L18/m2m2p5_s902 | IDLE | therm | 450000 | 0 | 0.800 / 0.789 | 0.358 | 0 | 0.02767 | 0 |
| Zm0p9358/L18/m2m2p65_s903 | IDLE | therm | 300000 | 0 | 0.739 / 0.624 | 0.395 | 0 | | 0 |

### `s2_zm1172_prod` (4/6 complete)

| run | state | phase | sweeps | collected | HMC acc (mean / min window) | min swap | round-trip walkers | ε median | cont |
|---|---|---|---|---|---|---|---|---|---|
| Zm1p1716/L16/m2m2p47_s816 | complete | collect | 62000 | 4000 | 0.784 / 0.772 | 0.438 | 0 | | 0 |
| Zm1p1716/L16/m2m2p53_s826 | complete | collect | 75000 | 4000 | 0.784 / 0.767 | 0.444 | 0 | | 0 |
| Zm1p1716/L24/m2m2p49_s824 | complete | collect | 256000 | 4000 | 0.802 / 0.709 | 0.438 | 0 | 0.02229 | 4 |
| Zm1p1716/L24/m2m2p55_s834 | complete | collect | 350000 | 4000 | 0.794 / 0.713 | 0.430 | 0 | 0.02274 | 4 |
| Zm1p1716/L32/m2m2p51_s832 | IDLE | therm | 227220 | 0 | 0.798 / 0.732 | 0.443 | 4 | 0.01797 | 9 |
| Zm1p1716/L32/m2m2p57_s842 | IDLE | therm | 270723 | 0 | 0.800 / 0.775 | 0.442 | 8 | 0.01833 | 9 |

### `s2_zm2_ext` (2/4 complete)

| run | state | phase | sweeps | collected | HMC acc (mean / min window) | min swap | round-trip walkers | ε median | cont |
|---|---|---|---|---|---|---|---|---|---|
| Zm2/L24/m2m1p88_s132 | complete | collect | 160000 | 4000 | 0.796 / 0.713 | 0.388 | 0 | 0.02415 | 4 |
| Zm2/L30/m2m1p9_s133 | complete | collect | 355000 | 4000 | 0.799 / 0.710 | 0.372 | 0 | 0.02 | 11 |
| Zm2/L36/m2m1p92_s134 | PD l40s | therm | 772133 | 0 | 0.799 / 0.699 | 0.401 | 54 | 0.0178 | 42 |
| Zm2/L36/m2m1p96_s135 | R l40s | therm | 794000 | 0 | 0.800 / 0.786 | 0.401 | 21 | 0.0178 | 36 |

### `ulamL` (12/12 complete)

| run | state | phase | sweeps | collected | HMC acc (mean / min window) | min swap | round-trip walkers | ε median | cont |
|---|---|---|---|---|---|---|---|---|---|
| Zm1/L64/m2m2p6_s7901 | complete | collect | 102000 | 4000 | 0.788 / 0.740 | nan |  | 0.01121 | 0 |
| Zm1/L64/m2m2p7_s7902 | complete | collect | 102000 | 4000 | 0.806 / 0.741 | nan |  | 0.01046 | 0 |
| Zm1/L64/m2m2p85_s7903 | complete | collect | 102000 | 4000 | 0.790 / 0.741 | nan |  | 0.01088 | 0 |
| Zm1p1/L64/m2m2p8_s7904 | complete | collect | 102000 | 4000 | 0.788 / 0.721 | nan |  | 0.01088 | 0 |
| Zm1p1/L64/m2m2p9_s7905 | complete | collect | 102000 | 4000 | 0.778 / 0.719 | nan |  | 0.01167 | 0 |
| Zm1p1/L64/m2m3_s7906 | complete | collect | 102000 | 4000 | 0.803 / 0.751 | nan |  | 0.01056 | 0 |
| Zm1p3/L64/m2m3p4_s7907 | complete | collect | 102000 | 4000 | 0.766 / 0.710 | nan |  | 0.01179 | 0 |
| Zm1p3/L64/m2m3p5_s7908 | complete | collect | 102000 | 4000 | 0.806 / 0.784 | nan |  | 0.01056 | 0 |
| Zm1p3/L64/m2m3p6_s7909 | complete | collect | 102000 | 4000 | 0.788 / 0.725 | nan |  | 0.01067 | 0 |
| Zm1p45/L64/m2m3p7_s7910 | complete | collect | 102000 | 4000 | 0.789 / 0.733 | nan |  | 0.01102 | 0 |
| Zm1p45/L64/m2m4_s7911 | complete | collect | 102000 | 4000 | 0.820 / 0.780 | nan |  | 0.01025 | 0 |
| Zm1p45/L64/m2m4p3_s7912 | complete | collect | 102000 | 4000 | 0.799 / 0.748 | nan |  | 0.01077 | 0 |

### `uline` (48/48 complete)

| run | state | phase | sweeps | collected | HMC acc (mean / min window) | min swap | round-trip walkers | ε median | cont |
|---|---|---|---|---|---|---|---|---|---|
| Zm0p8/L24/m2m2p215_s700_disordered | complete | collect | 249000 | 8000 | 0.799 / 0.692 | 0.391 | 0 | 0.02185 | 2 |
| Zm0p8/L24/m2m2p215_s701_ordered | complete | collect | 247000 | 8000 | 0.800 / 0.720 | 0.379 | 0 | 0.02185 | 1 |
| Zm0p8/L24/m2m2p195_s710_disordered | complete | collect | 218000 | 8000 | 0.798 / 0.707 | 0.385 | 0 | 0.02185 | 0 |
| Zm0p8/L24/m2m2p195_s711_ordered | complete | collect | 237000 | 8000 | 0.798 / 0.687 | 0.380 | 0 | 0.02185 | 2 |
| Zm0p8/L24/m2m2p175_s720_disordered | complete | collect | 210000 | 8000 | 0.800 / 0.703 | 0.389 | 0 | 0.02185 | 1 |
| Zm0p8/L24/m2m2p175_s721_ordered | complete | collect | 272000 | 8000 | 0.807 / 0.708 | 0.387 | 0 | 0.02142 | 3 |
| Zm0p8/L32/m2m2p22_s700_disordered | complete | collect | 561000 | 8000 | 0.800 / 0.689 | 0.390 | 0 | 0.01761 | 11 |
| Zm0p8/L32/m2m2p22_s701_ordered | complete | collect | 635000 | 8000 | 0.800 / 0.703 | 0.384 | 0 | 0.01761 | 13 |
| Zm0p8/L32/m2m2p2_s710_disordered | complete | collect | 576000 | 8000 | 0.801 / 0.690 | 0.380 | 0 | 0.01761 | 13 |
| Zm0p8/L32/m2m2p2_s711_ordered | complete | collect | 549000 | 8000 | 0.801 / 0.713 | 0.386 | 0 | 0.01761 | 11 |
| Zm0p8/L32/m2m2p18_s720_disordered | complete | collect | 550000 | 8000 | 0.801 / 0.714 | 0.385 | 0 | 0.01761 | 12 |
| Zm0p8/L32/m2m2p18_s721_ordered | complete | collect | 544000 | 8000 | 0.801 / 0.719 | 0.385 | 0 | 0.01761 | 10 |
| Zm0p85/L24/m2m2p31_s700_disordered | complete | collect | 286000 | 8000 | 0.800 / 0.738 | 0.381 | 0 | 0.02185 | 1 |
| Zm0p85/L24/m2m2p31_s701_ordered | complete | collect | 267000 | 8000 | 0.802 / 0.700 | 0.374 | 0 | 0.02185 | 2 |
| Zm0p85/L24/m2m2p29_s710_disordered | complete | collect | 247000 | 8000 | 0.802 / 0.726 | 0.380 | 0 | 0.02185 | 1 |
| Zm0p85/L24/m2m2p29_s711_ordered | complete | collect | 272000 | 8000 | 0.800 / 0.708 | 0.377 | 0 | 0.02185 | 1 |
| Zm0p85/L24/m2m2p27_s720_disordered | complete | collect | 251000 | 8000 | 0.801 / 0.710 | 0.387 | 0 | 0.02185 | 1 |
| Zm0p85/L24/m2m2p27_s721_ordered | complete | collect | 235000 | 8000 | 0.799 / 0.695 | 0.382 | 0 | 0.02185 | 1 |
| Zm0p85/L32/m2m2p317_s700_disordered | complete | collect | 633000 | 8000 | 0.800 / 0.718 | 0.380 | 0 | 0.01761 | 14 |
| Zm0p85/L32/m2m2p317_s701_ordered | complete | collect | 677000 | 8000 | 0.803 / 0.705 | 0.384 | 0 | 0.01761 | 13 |
| Zm0p85/L32/m2m2p297_s710_disordered | complete | collect | 620000 | 8000 | 0.800 / 0.698 | 0.385 | 0 | 0.01761 | 12 |
| Zm0p85/L32/m2m2p297_s711_ordered | complete | collect | 609000 | 8000 | 0.799 / 0.713 | 0.378 | 0 | 0.01761 | 12 |
| Zm0p85/L32/m2m2p277_s720_disordered | complete | collect | 613000 | 8000 | 0.799 / 0.715 | 0.385 | 0 | 0.01797 | 12 |
| Zm0p85/L32/m2m2p277_s721_ordered | complete | collect | 575000 | 8000 | 0.801 / 0.698 | 0.385 | 0 | 0.01761 | 12 |
| Zm0p9/L24/m2m2p404_s700_disordered | complete | collect | 295000 | 8000 | 0.797 / 0.676 | 0.367 | 0 | 0.02229 | 1 |
| Zm0p9/L24/m2m2p404_s701_ordered | complete | collect | 300000 | 8000 | 0.800 / 0.700 | 0.366 | 0 | 0.02185 | 1 |
| Zm0p9/L24/m2m2p384_s710_disordered | complete | collect | 272000 | 8000 | 0.807 / 0.731 | 0.373 | 0 | 0.02142 | 1 |
| Zm0p9/L24/m2m2p384_s711_ordered | complete | collect | 297000 | 8000 | 0.798 / 0.691 | 0.374 | 0 | 0.02185 | 1 |
| Zm0p9/L24/m2m2p364_s720_disordered | complete | collect | 280000 | 8000 | 0.799 / 0.708 | 0.370 | 0 | 0.02207 | 1 |
| Zm0p9/L24/m2m2p364_s721_ordered | complete | collect | 265000 | 8000 | 0.798 / 0.719 | 0.377 | 0 | 0.02207 | 1 |
| Zm0p9/L32/m2m2p408_s700_disordered | complete | collect | 743000 | 8000 | 0.801 / 0.708 | 0.371 | 0 | 0.01761 | 15 |
| Zm0p9/L32/m2m2p408_s701_ordered | complete | collect | 719000 | 8000 | 0.802 / 0.671 | 0.367 | 0 | 0.01761 | 13 |
| Zm0p9/L32/m2m2p388_s710_disordered | complete | collect | 636000 | 8000 | 0.800 / 0.685 | 0.372 | 0 | 0.01761 | 13 |
| Zm0p9/L32/m2m2p388_s711_ordered | complete | collect | 715000 | 8000 | 0.800 / 0.694 | 0.383 | 0 | 0.01761 | 14 |
| Zm0p9/L32/m2m2p368_s720_disordered | complete | collect | 689000 | 8000 | 0.800 / 0.695 | 0.377 | 0 | 0.01797 | 14 |
| Zm0p9/L32/m2m2p368_s721_ordered | complete | collect | 662000 | 8000 | 0.800 / 0.681 | 0.378 | 0 | 0.01761 | 13 |
| Zm0p95/L24/m2m2p507_s700_disordered | complete | collect | 407000 | 8000 | 0.802 / 0.686 | 0.354 | 0 | 0.02185 | 2 |
| Zm0p95/L24/m2m2p507_s701_ordered | complete | collect | 365000 | 8000 | 0.802 / 0.719 | 0.353 | 0 | 0.02185 | 2 |
| Zm0p95/L24/m2m2p487_s710_disordered | complete | collect | 328000 | 8000 | 0.797 / 0.677 | 0.364 | 0 | 0.02185 | 1 |
| Zm0p95/L24/m2m2p487_s711_ordered | complete | collect | 342000 | 8000 | 0.801 / 0.724 | 0.355 | 0 | 0.02185 | 1 |
| Zm0p95/L24/m2m2p467_s720_disordered | complete | collect | 271000 | 8000 | 0.800 / 0.729 | 0.358 | 0 | 0.02229 | 1 |
| Zm0p95/L24/m2m2p467_s721_ordered | complete | collect | 311000 | 8000 | 0.803 / 0.703 | 0.368 | 0 | 0.02185 | 2 |
| Zm0p95/L32/m2m2p51_s700_disordered | complete | collect | 855000 | 8000 | 0.801 / 0.691 | 0.360 | 0 | 0.01761 | 17 |
| Zm0p95/L32/m2m2p51_s701_ordered | complete | collect | 846000 | 8000 | 0.801 / 0.720 | 0.359 | 0 | 0.01761 | 17 |
| Zm0p95/L32/m2m2p49_s710_disordered | complete | collect | 737000 | 8000 | 0.801 / 0.706 | 0.353 | 0 | 0.01761 | 16 |
| Zm0p95/L32/m2m2p49_s711_ordered | complete | collect | 757000 | 8000 | 0.799 / 0.690 | 0.364 | 0 | 0.01761 | 15 |
| Zm0p95/L32/m2m2p47_s720_disordered | complete | collect | 731000 | 8000 | 0.799 / 0.683 | 0.357 | 0 | 0.01797 | 14 |
| Zm0p95/L32/m2m2p47_s721_ordered | complete | collect | 697000 | 8000 | 0.799 / 0.710 | 0.358 | 0 | 0.01797 | 13 |

### `uline48` (0/16 complete)

| run | state | phase | sweeps | collected | HMC acc (mean / min window) | min swap | round-trip walkers | ε median | cont |
|---|---|---|---|---|---|---|---|---|---|
| Zm0p95/L40/m2m2p481_s2040_disordered | IDLE | therm | 13461 | 0 | 0.800 / 0.770 | 0.378 | 0 | 0.01488 | 1 |
| Zm0p95/L40/m2m2p481_s3040_ordered | IDLE | therm | 35244 | 0 | 0.801 / 0.742 | 0.380 | 0 | 0.01488 | 2 |
| Zm0p95/L40/m2m2p491_s2050_disordered | IDLE | therm | 49000 | 0 | 0.800 / 0.786 | 0.379 | 0 | 0.01488 | 2 |
| Zm0p95/L40/m2m2p491_s3050_ordered | IDLE | therm | 13766 | 0 | 0.800 / 0.774 | 0.377 | 0 | 0.01518 | 1 |
| Zm0p95/L48/m2m2p482_s2048_disordered | IDLE | therm | 11000 | 0 | 0.800 / 0.785 | 0.373 | 0 | 0.013 | 1 |
| Zm0p95/L48/m2m2p482_s3048_ordered | IDLE | therm | 26137 | 0 | 0.800 / 0.701 | 0.379 | 0 | 0.013 | 2 |
| Zm0p95/L48/m2m2p492_s2058_disordered | IDLE | therm | 25856 | 0 | 0.799 / 0.778 | 0.376 | 0 | 0.013 | 2 |
| Zm0p95/L48/m2m2p492_s3058_ordered | IDLE | therm | 25990 | 0 | 0.800 / 0.787 | 0.372 | 0 | 0.013 | 2 |
| Zm1/L40/m2m2p59_s2140_disordered | IDLE | therm | 43865 | 0 | 0.800 / 0.779 | 0.369 | 0 | 0.01518 | 2 |
| Zm1/L40/m2m2p59_s3140_ordered | IDLE | therm | 13854 | 0 | 0.800 / 0.778 | 0.362 | 0 | 0.01518 | 1 |
| Zm1/L40/m2m2p6_s2150_disordered | IDLE | therm | 15834 | 0 | 0.800 / 0.781 | 0.364 | 0 | 0.01518 | 1 |
| Zm1/L40/m2m2p6_s3150_ordered | IDLE | therm | 22000 | 0 | 0.797 / 0.644 | 0.370 | 0 | 0.01488 | 1 |
| Zm0p9/L48/m2m2p382_s2248_disordered | IDLE | therm | 19104 | 0 | 0.799 / 0.673 | 0.382 | 0 | 0.01326 | 2 |
| Zm0p9/L48/m2m2p382_s3248_ordered | IDLE | therm | 12774 | 0 | 0.800 / 0.780 | 0.380 | 0 | 0.013 | 1 |
| Zm0p9/L48/m2m2p39_s2258_disordered | IDLE | therm | 12554 | 0 | 0.800 / 0.765 | 0.383 | 0 | 0.013 | 1 |
| Zm0p9/L48/m2m2p39_s3258_ordered | IDLE | therm | 17062 | 0 | 0.803 / 0.629 | 0.377 | 0 | 0.013 | 2 |

### `ulineJ` (0/4 complete)

| run | state | phase | sweeps | collected | HMC acc (mean / min window) | min swap | round-trip walkers | ε median | cont |
|---|---|---|---|---|---|---|---|---|---|
| Zm1/L48/m2m2p588_s2448_disordered | PD l40s | therm | 165548 | 0 | 0.800 / 0.768 | 0.368 | 0 | 0.01326 | 14 |
| Zm1/L48/m2m2p588_s3448_ordered | R rtx_6000_pro | therm | 116000 | 0 | 0.800 / 0.786 | 0.367 | 0 | 0.01326 | 11 |
| Zm1/L48/m2m2p596_s2458_disordered | PD h100 | therm | 71509 | 0 | 0.800 / 0.768 | 0.367 | 0 | 0.013 | 8 |
| Zm1/L48/m2m2p596_s3458_ordered | PD h200 | therm | 67317 | 0 | 0.800 / 0.754 | 0.366 | 0 | 0.01326 | 6 |

### `ulineM` (0/12 complete)

| run | state | phase | sweeps | collected | HMC acc (mean / min window) | min swap | round-trip walkers | ε median | cont |
|---|---|---|---|---|---|---|---|---|---|
| Zm1p075/L32/m2m2p77_s3700_disordered | IDLE | therm | 256531 | 0 | 0.800 / 0.776 | 0.332 | 0 | 0.09253 | 5 |
| Zm1p075/L32/m2m2p77_s4700_ordered | PD h200 | therm | 103227 | 0 | 0.799 / 0.736 | 0.330 | 0 | 0.09253 | 2 |
| Zm1p075/L32/m2m2p79_s3710_disordered | PD rtx_6000_pro | therm | 95606 | 0 | 0.800 / 0.776 | 0.328 | 0 | 0.09253 | 2 |
| Zm1p075/L32/m2m2p79_s4710_ordered | R rtx_6000_pro | therm | 94000 | 0 | 0.800 / 0.787 | 0.329 | 0 | 0.0944 | 1 |
| Zm1p075/L40/m2m2p775_s3800_disordered | PD rtx_6000_pro | therm | 26702 | 0 | 0.800 / 0.779 | 0.344 | 0 | 0.07885 | 1 |
| Zm1p075/L40/m2m2p775_s4800_ordered | PD l40s | therm | 23370 | 0 | 0.799 / 0.759 | 0.338 | 0 | 0.07728 | 1 |
| Zm1p075/L40/m2m2p795_s3810_disordered | PD rtx_6000_pro | therm | 47735 | 0 | 0.800 / 0.781 | 0.343 | 0 | 0.07885 | 2 |
| Zm1p075/L40/m2m2p795_s4810_ordered | PD l40s | therm | 48306 | 0 | 0.799 / 0.745 | 0.344 | 0 | 0.07885 | 2 |
| Zm1p05/L40/m2m2p7_s3900_disordered | PD rtx_6000_pro | therm | 43096 | 0 | 0.804 / 0.667 | 0.356 | 0 | 0.07885 | 2 |
| Zm1p05/L40/m2m2p7_s4900_ordered | IDLE | therm | 32955 | 0 | 0.800 / 0.783 | 0.359 | 0 | 0.07885 | 2 |
| Zm1p05/L40/m2m2p71_s3910_disordered | PD rtx_6000_pro | therm | 43091 | 0 | 0.803 / 0.637 | 0.360 | 0 | 0.08044 | 2 |
| Zm1p05/L40/m2m2p71_s4910_ordered | PD h100 | therm | 26845 | 0 | 0.800 / 0.783 | 0.351 | 0 | 0.07885 | 1 |

### `uline_ext` (16/24 complete)

| run | state | phase | sweeps | collected | HMC acc (mean / min window) | min swap | round-trip walkers | ε median | cont |
|---|---|---|---|---|---|---|---|---|---|
| Zm1/L24/m2m2p63_s1524_disordered | complete | collect | 648000 | 8000 | 0.802 / 0.720 | 0.340 | 0 | 0.02185 | 3 |
| Zm1/L24/m2m2p63_s2524_ordered | complete | collect | 635000 | 8000 | 0.799 / 0.699 | 0.324 | 0 | 0.02229 | 2 |
| Zm1/L24/m2m2p6_s1534_disordered | complete | collect | 445000 | 8000 | 0.800 / 0.648 | 0.345 | 0 | 0.02185 | 1 |
| Zm1/L24/m2m2p6_s2534_ordered | complete | collect | 455000 | 8000 | 0.799 / 0.690 | 0.345 | 0 | 0.02229 | 2 |
| Zm1/L24/m2m2p57_s1544_disordered | complete | collect | 402000 | 8000 | 0.799 / 0.719 | 0.352 | 0 | 0.02229 | 1 |
| Zm1/L24/m2m2p57_s2544_ordered | complete | collect | 375000 | 8000 | 0.795 / 0.665 | 0.356 | 0 | 0.02229 | 1 |
| Zm1/L32/m2m2p63_s1532_disordered | IDLE | therm | 1096989 | 0 | 0.800 / 0.784 | 0.347 | 59 | 0.01761 | 23 |
| Zm1/L32/m2m2p63_s2532_ordered | R l40s | collect | 1490900 | 4950 | 0.799 / 0.684 | 0.347 | 0 | 0.01761 | 29 |
| Zm1/L32/m2m2p6_s1542_disordered | complete | collect | 990000 | 8000 | 0.801 / 0.718 | 0.354 | 0 | 0.01761 | 20 |
| Zm1/L32/m2m2p6_s2542_ordered | complete | collect | 942000 | 8000 | 0.803 / 0.707 | 0.348 | 0 | 0.01761 | 20 |
| Zm1/L32/m2m2p57_s1552_disordered | complete | collect | 866000 | 8000 | 0.799 / 0.662 | 0.365 | 0 | 0.01761 | 20 |
| Zm1/L32/m2m2p57_s2552_ordered | IDLE | therm | 807281 | 0 | 0.800 / 0.751 | 0.361 | 101 | 0.01761 | 17 |
| Zm1p05/L24/m2m2p71_s1624_disordered | complete | collect | 735000 | 8000 | 0.800 / 0.695 | 0.330 | 0 | 0.02229 | 3 |
| Zm1p05/L24/m2m2p71_s2624_ordered | complete | collect | 762000 | 8000 | 0.801 / 0.732 | 0.337 | 0 | 0.02185 | 3 |
| Zm1p05/L24/m2m2p68_s1634_disordered | complete | collect | 733000 | 8000 | 0.798 / 0.677 | 0.331 | 0 | 0.02229 | 3 |
| Zm1p05/L24/m2m2p68_s2634_ordered | complete | collect | 692000 | 8000 | 0.799 / 0.724 | 0.337 | 0 | 0.02229 | 2 |
| Zm1p05/L24/m2m2p65_s1644_disordered | complete | collect | 1164000 | 8000 | 0.801 / 0.715 | 0.342 | 0 | 0.02229 | 5 |
| Zm1p05/L24/m2m2p65_s2644_ordered | complete | collect | 1117000 | 8000 | 0.800 / 0.670 | 0.339 | 0 | 0.02185 | 5 |
| Zm1p05/L32/m2m2p71_s1632_disordered | R l40s | therm | 963000 | 0 | 0.800 / 0.785 | 0.341 | 30 | 0.01797 | 20 |
| Zm1p05/L32/m2m2p71_s2632_ordered | IDLE | therm | 1255432 | 0 | 0.800 / 0.762 | 0.344 | 48 | 0.01761 | 28 |
| Zm1p05/L32/m2m2p68_s1642_disordered | PD h200 | therm | 1292235 | 0 | 0.799 / 0.736 | 0.348 | 64 | 0.01761 | 26 |
| Zm1p05/L32/m2m2p68_s2642_ordered | PD l40s | therm | 1491844 | 0 | 0.800 / 0.782 | 0.347 | 73 | 0.01761 | 31 |
| Zm1p05/L32/m2m2p65_s1652_disordered | complete | collect | 1257000 | 8000 | 0.800 / 0.707 | 0.347 | 0 | 0.01797 | 26 |
| Zm1p05/L32/m2m2p65_s2652_ordered | PD h200 | therm | 1140047 | 0 | 0.795 / 0.553 | 0.354 | 84 | 0.01761 | 24 |

### `validate` (1/1 complete)

| run | state | phase | sweeps | collected | HMC acc (mean / min window) | min swap | round-trip walkers | ε median | cont |
|---|---|---|---|---|---|---|---|---|---|
| Zm2/L12/m2m1p73_s121 | complete | collect | 24000 | 4000 | 0.811 / 0.798 | 0.393 | 9 | | 0 |

### `zeff` (171/171 complete)

| run | state | phase | sweeps | collected | HMC acc (mean / min window) | min swap | round-trip walkers | ε median | cont |
|---|---|---|---|---|---|---|---|---|---|
| Zm2/L48/m2m1p11_s6001 | complete | collect | 40000 | 4000 | 0.783 / 0.709 | nan |  | 0.01495 | 0 |
| Zm2/L48/m2m1p26_s6002 | complete | collect | 40000 | 4000 | 0.799 / 0.760 | nan |  | 0.01465 | 0 |
| Zm2/L48/m2m1p41_s6003 | complete | collect | 40000 | 4000 | 0.783 / 0.681 | nan |  | 0.01451 | 0 |
| Zm2/L48/m2m1p56_s6004 | complete | collect | 40000 | 4000 | 0.810 / 0.744 | nan |  | 0.01394 | 0 |
| Zm2/L48/m2m1p66_s6005 | complete | collect | 40000 | 4000 | 0.787 / 0.744 | nan |  | 0.01451 | 0 |
| Zm2/L48/m2m1p74_s6006 | complete | collect | 40000 | 4000 | 0.782 / 0.717 | nan |  | 0.01514 | 0 |
| Zm2/L64/m2m1p74_s6007 | complete | collect | 40000 | 4000 | 0.822 / 0.782 | nan |  | 0.01088 | 0 |
| Zm2/L32/m2m1p74_s6008 | complete | collect | 40000 | 4000 | 0.799 / 0.771 | nan |  | 0.01946 | 0 |
| Zm2/L48/m2m1p8_s6009 | complete | collect | 40000 | 4000 | 0.786 / 0.738 | nan |  | 0.01465 | 0 |
| Zm2/L64/m2m1p8_s6010 | complete | collect | 40000 | 4000 | 0.787 / 0.717 | nan |  | 0.01192 | 0 |
| Zm2/L48/m2m1p84_s6011 | complete | collect | 40000 | 4000 | 0.799 / 0.696 | nan |  | 0.01422 | 0 |
| Zm2/L64/m2m1p84_s6012 | complete | collect | 40000 | 4000 | 0.794 / 0.736 | nan |  | 0.01202 | 0 |
| Zm1p75/L48/m2m1p15_s6013 | complete | collect | 40000 | 4000 | 0.789 / 0.751 | nan |  | 0.0148 | 0 |
| Zm1p75/L48/m2m1p3_s6014 | complete | collect | 40000 | 4000 | 0.800 / 0.750 | nan |  | 0.01408 | 0 |
| Zm1p75/L48/m2m1p45_s6015 | complete | collect | 40000 | 4000 | 0.793 / 0.754 | nan |  | 0.01436 | 0 |
| Zm1p75/L48/m2m1p6_s6016 | complete | collect | 40000 | 4000 | 0.801 / 0.752 | nan |  | 0.01422 | 0 |
| Zm1p75/L48/m2m1p7_s6017 | complete | collect | 40000 | 4000 | 0.778 / 0.727 | nan |  | 0.01466 | 0 |
| Zm1p75/L48/m2m1p78_s6018 | complete | collect | 40000 | 4000 | 0.797 / 0.757 | nan |  | 0.01423 | 0 |
| Zm1p75/L64/m2m1p78_s6019 | complete | collect | 40000 | 4000 | 0.800 / 0.743 | nan |  | 0.0111 | 0 |
| Zm1p75/L32/m2m1p78_s6020 | complete | collect | 40000 | 4000 | 0.828 / 0.777 | nan |  | 0.0178 | 0 |
| Zm1p75/L48/m2m1p84_s6021 | complete | collect | 40000 | 4000 | 0.787 / 0.730 | nan |  | 0.01451 | 0 |
| Zm1p75/L64/m2m1p84_s6022 | complete | collect | 40000 | 4000 | 0.789 / 0.754 | nan |  | 0.01179 | 0 |
| Zm1p75/L48/m2m1p88_s6023 | complete | collect | 40000 | 4000 | 0.792 / 0.752 | nan |  | 0.01436 | 0 |
| Zm1p75/L64/m2m1p88_s6024 | complete | collect | 40000 | 4000 | 0.786 / 0.730 | nan |  | 0.01167 | 0 |
| Zm1p5/L48/m2m1p2_s6025 | complete | collect | 40000 | 4000 | 0.811 / 0.748 | nan |  | 0.01339 | 0 |
| Zm1p5/L48/m2m1p35_s6026 | complete | collect | 40000 | 4000 | 0.810 / 0.758 | nan |  | 0.01366 | 0 |
| Zm1p5/L48/m2m1p5_s6027 | complete | collect | 40000 | 4000 | 0.805 / 0.767 | nan |  | 0.01366 | 0 |
| Zm1p5/L48/m2m1p65_s6028 | complete | collect | 40000 | 4000 | 0.797 / 0.758 | nan |  | 0.0138 | 0 |
| Zm1p5/L48/m2m1p75_s6029 | complete | collect | 40000 | 4000 | 0.807 / 0.719 | nan |  | 0.01326 | 0 |
| Zm1p5/L48/m2m1p83_s6030 | complete | collect | 40000 | 4000 | 0.792 / 0.742 | nan |  | 0.01423 | 0 |
| Zm1p5/L64/m2m1p83_s6031 | complete | collect | 40000 | 4000 | 0.796 / 0.750 | nan |  | 0.01156 | 0 |
| Zm1p5/L32/m2m1p83_s6032 | complete | collect | 40000 | 4000 | 0.794 / 0.744 | nan |  | 0.01908 | 0 |
| Zm1p5/L48/m2m1p89_s6033 | complete | collect | 40000 | 4000 | 0.781 / 0.733 | nan |  | 0.01437 | 0 |
| Zm1p5/L64/m2m1p89_s6034 | complete | collect | 40000 | 4000 | 0.802 / 0.774 | nan |  | 0.01121 | 0 |
| Zm1p5/L48/m2m1p93_s6035 | complete | collect | 40000 | 4000 | 0.781 / 0.739 | nan |  | 0.01408 | 0 |
| Zm1p5/L64/m2m1p93_s6036 | complete | collect | 40000 | 4000 | 0.784 / 0.744 | nan |  | 0.01144 | 0 |
| Zm1p3/L48/m2m1p25_s6037 | complete | collect | 40000 | 4000 | 0.794 / 0.759 | nan |  | 0.0138 | 0 |
| Zm1p3/L48/m2m1p4_s6038 | complete | collect | 40000 | 4000 | 0.797 / 0.745 | nan |  | 0.01394 | 0 |
| Zm1p3/L48/m2m1p55_s6039 | complete | collect | 40000 | 4000 | 0.810 / 0.781 | nan |  | 0.01394 | 0 |
| Zm1p3/L48/m2m1p7_s6040 | complete | collect | 40000 | 4000 | 0.771 / 0.728 | nan |  | 0.01525 | 0 |
| Zm1p3/L48/m2m1p8_s6041 | complete | collect | 40000 | 4000 | 0.781 / 0.758 | nan |  | 0.01408 | 0 |
| Zm1p3/L48/m2m1p88_s6042 | complete | collect | 40000 | 4000 | 0.814 / 0.782 | nan |  | 0.01326 | 0 |
| Zm1p3/L64/m2m1p88_s6043 | complete | collect | 40000 | 4000 | 0.817 / 0.778 | nan |  | 0.01046 | 0 |
| Zm1p3/L32/m2m1p88_s6044 | complete | collect | 40000 | 4000 | 0.786 / 0.748 | nan |  | 0.01851 | 0 |
| Zm1p3/L48/m2m1p94_s6045 | complete | collect | 40000 | 4000 | 0.798 / 0.748 | nan |  | 0.01366 | 0 |
| Zm1p3/L64/m2m1p94_s6046 | complete | collect | 40000 | 4000 | 0.797 / 0.754 | nan |  | 0.01133 | 0 |
| Zm1p3/L48/m2m1p98_s6047 | complete | collect | 40000 | 4000 | 0.811 / 0.775 | nan |  | 0.0134 | 0 |
| Zm1p3/L64/m2m1p98_s6048 | complete | collect | 40000 | 4000 | 0.793 / 0.720 | nan |  | 0.0111 | 0 |
| Zm1p1716/L48/m2m1p3_s6049 | complete | collect | 40000 | 4000 | 0.814 / 0.765 | nan |  | 0.01274 | 0 |
| Zm1p1716/L48/m2m1p45_s6050 | complete | collect | 40000 | 4000 | 0.830 / 0.785 | nan |  | 0.01262 | 0 |
| Zm1p1716/L48/m2m1p6_s6051 | complete | collect | 40000 | 4000 | 0.797 / 0.751 | nan |  | 0.01408 | 0 |
| Zm1p1716/L48/m2m1p75_s6052 | complete | collect | 40000 | 4000 | 0.816 / 0.776 | nan |  | 0.01313 | 0 |
| Zm1p1716/L48/m2m1p85_s6053 | complete | collect | 40000 | 4000 | 0.788 / 0.707 | nan |  | 0.01394 | 0 |
| Zm1p1716/L48/m2m1p93_s6054 | complete | collect | 40000 | 4000 | 0.769 / 0.730 | nan |  | 0.0151 | 0 |
| Zm1p1716/L64/m2m1p93_s6055 | complete | collect | 40000 | 4000 | 0.799 / 0.762 | nan |  | 0.01088 | 0 |
| Zm1p1716/L32/m2m1p93_s6056 | complete | collect | 40000 | 4000 | 0.835 / 0.789 | nan |  | 0.01675 | 0 |
| Zm1p1716/L48/m2m1p99_s6057 | complete | collect | 40000 | 4000 | 0.787 / 0.751 | nan |  | 0.01408 | 0 |
| Zm1p1716/L64/m2m1p99_s6058 | complete | collect | 40000 | 4000 | 0.803 / 0.756 | nan |  | 0.01056 | 0 |
| Zm1p1716/L48/m2m2p03_s6059 | complete | collect | 40000 | 4000 | 0.823 / 0.778 | nan |  | 0.01261 | 0 |
| Zm1p1716/L64/m2m2p03_s6060 | complete | collect | 40000 | 4000 | 0.807 / 0.760 | nan |  | 0.01066 | 0 |
| Zm1p1/L48/m2m1p8_s6061 | complete | collect | 40000 | 4000 | 0.823 / 0.788 | nan |  | 0.01262 | 0 |
| Zm1p1/L48/m2m1p9_s6062 | complete | collect | 40000 | 4000 | 0.776 / 0.733 | nan |  | 0.01423 | 0 |
| Zm1p1/L48/m2m2_s6063 | complete | collect | 40000 | 4000 | 0.778 / 0.715 | nan |  | 0.01424 | 0 |
| Zm1p1/L48/m2m2p1_s6064 | complete | collect | 40000 | 4000 | 0.813 / 0.709 | nan |  | 0.01212 | 0 |
| Zm1p1/L48/m2m2p2_s6065 | complete | collect | 40000 | 4000 | 0.785 / 0.739 | nan |  | 0.01366 | 0 |
| Zm1p1/L48/m2m2p3_s6066 | complete | collect | 40000 | 4000 | 0.807 / 0.758 | nan |  | 0.013 | 0 |
| Zm1p1/L48/m2m2p4_s6067 | complete | collect | 40000 | 4000 | 0.803 / 0.775 | nan |  | 0.01353 | 0 |
| Zm1p1/L64/m2m2p4_s6068 | complete | collect | 40000 | 4000 | 0.794 / 0.726 | nan |  | 0.01088 | 0 |
| Zm1p1/L32/m2m2p4_s6069 | complete | collect | 40000 | 4000 | 0.823 / 0.789 | nan |  | 0.01675 | 0 |
| Zm1p1/L48/m2m2p5_s6070 | complete | collect | 40000 | 4000 | 0.798 / 0.746 | nan |  | 0.01326 | 0 |
| Zm1p1/L64/m2m2p5_s6071 | complete | collect | 40000 | 4000 | 0.793 / 0.721 | nan |  | 0.01088 | 0 |
| Zm1p1/L48/m2m2p6_s6072 | complete | collect | 40000 | 4000 | 0.791 / 0.768 | nan |  | 0.0138 | 0 |
| Zm1p1/L64/m2m2p6_s6073 | complete | collect | 40000 | 4000 | 0.808 / 0.711 | nan |  | 0.009956 | 0 |
| Zm1p05/L48/m2m1p8_s6074 | complete | collect | 40000 | 4000 | 0.806 / 0.758 | nan |  | 0.01341 | 0 |
| Zm1p05/L48/m2m1p9_s6075 | complete | collect | 40000 | 4000 | 0.769 / 0.715 | nan |  | 0.01495 | 0 |
| Zm1p05/L48/m2m2_s6076 | complete | collect | 40000 | 4000 | 0.800 / 0.761 | nan |  | 0.01313 | 0 |
| Zm1p05/L48/m2m2p1_s6077 | complete | collect | 40000 | 4000 | 0.820 / 0.796 | nan |  | 0.01249 | 0 |
| Zm1p05/L48/m2m2p2_s6078 | complete | collect | 40000 | 4000 | 0.786 / 0.751 | nan |  | 0.01367 | 0 |
| Zm1p05/L48/m2m2p3_s6079 | complete | collect | 40000 | 4000 | 0.816 / 0.781 | nan |  | 0.01287 | 0 |
| Zm1p05/L48/m2m2p4_s6080 | complete | collect | 40000 | 4000 | 0.813 / 0.752 | nan |  | 0.01287 | 0 |
| Zm1p05/L64/m2m2p4_s6081 | complete | collect | 40000 | 4000 | 0.801 / 0.745 | nan |  | 0.01077 | 0 |
| Zm1p05/L32/m2m2p4_s6082 | complete | collect | 40000 | 4000 | 0.820 / 0.773 | nan |  | 0.01659 | 0 |
| Zm1p05/L48/m2m2p5_s6083 | complete | collect | 40000 | 4000 | 0.817 / 0.760 | nan |  | 0.01274 | 0 |
| Zm1p05/L64/m2m2p5_s6084 | complete | collect | 40000 | 4000 | 0.791 / 0.750 | nan |  | 0.01067 | 0 |
| Zm1p05/L48/m2m2p6_s6085 | complete | collect | 40000 | 4000 | 0.814 / 0.764 | nan |  | 0.01287 | 0 |
| Zm1p05/L64/m2m2p6_s6086 | complete | collect | 40000 | 4000 | 0.804 / 0.770 | nan |  | 0.01056 | 0 |
| Zm1/L48/m2m1p8_s6087 | complete | collect | 40000 | 4000 | 0.791 / 0.764 | nan |  | 0.01366 | 0 |
| Zm1/L48/m2m1p9_s6088 | complete | collect | 40000 | 4000 | 0.808 / 0.767 | nan |  | 0.01287 | 0 |
| Zm1/L48/m2m2_s6089 | complete | collect | 40000 | 4000 | 0.791 / 0.757 | nan |  | 0.01381 | 0 |
| Zm1/L48/m2m2p1_s6090 | complete | collect | 40000 | 4000 | 0.795 / 0.757 | nan |  | 0.01353 | 0 |
| Zm1/L48/m2m2p2_s6091 | complete | collect | 40000 | 4000 | 0.810 / 0.755 | nan |  | 0.013 | 0 |
| Zm1/L48/m2m2p3_s6092 | complete | collect | 40000 | 4000 | 0.815 / 0.795 | nan |  | 0.01287 | 0 |
| Zm1/L48/m2m2p4_s6093 | complete | collect | 40000 | 4000 | 0.796 / 0.749 | nan |  | 0.01366 | 0 |
| Zm1/L64/m2m2p4_s6094 | complete | collect | 40000 | 4000 | 0.785 / 0.736 | nan |  | 0.0111 | 0 |
| Zm1/L32/m2m2p4_s6095 | complete | collect | 40000 | 4000 | 0.792 / 0.741 | nan |  | 0.01833 | 0 |
| Zm1/L48/m2m2p5_s6096 | complete | collect | 40000 | 4000 | 0.815 / 0.760 | nan |  | 0.01262 | 0 |
| Zm1/L64/m2m2p5_s6097 | complete | collect | 40000 | 4000 | 0.811 / 0.783 | nan |  | 0.01046 | 0 |
| Zm1/L48/m2m2p6_s6098 | complete | collect | 40000 | 4000 | 0.796 / 0.747 | nan |  | 0.01339 | 0 |
| Zm1/L64/m2m2p6_s6099 | complete | collect | 40000 | 4000 | 0.810 / 0.760 | nan |  | 0.01025 | 0 |
| Zm0p95/L48/m2m1p735_s6100 | complete | collect | 40000 | 4000 | 0.788 / 0.731 | nan |  | 0.01353 | 0 |
| Zm0p95/L48/m2m1p885_s6101 | complete | collect | 40000 | 4000 | 0.825 / 0.782 | nan |  | 0.01249 | 0 |
| Zm0p95/L48/m2m2p035_s6102 | complete | collect | 40000 | 4000 | 0.787 / 0.728 | nan |  | 0.01394 | 0 |
| Zm0p95/L48/m2m2p185_s6103 | complete | collect | 40000 | 4000 | 0.779 / 0.734 | nan |  | 0.01394 | 0 |
| Zm0p95/L48/m2m2p285_s6104 | complete | collect | 40000 | 4000 | 0.812 / 0.764 | nan |  | 0.01261 | 0 |
| Zm0p95/L48/m2m2p365_s6105 | complete | collect | 40000 | 4000 | 0.811 / 0.788 | nan |  | 0.01261 | 0 |
| Zm0p95/L64/m2m2p365_s6106 | complete | collect | 40000 | 4000 | 0.793 / 0.748 | nan |  | 0.01067 | 0 |
| Zm0p95/L32/m2m2p365_s6107 | complete | collect | 40000 | 4000 | 0.813 / 0.783 | nan |  | 0.01726 | 0 |
| Zm0p95/L48/m2m2p425_s6108 | complete | collect | 40000 | 4000 | 0.791 / 0.748 | nan |  | 0.01366 | 0 |
| Zm0p95/L64/m2m2p425_s6109 | complete | collect | 40000 | 4000 | 0.792 / 0.675 | nan |  | 0.01046 | 0 |
| Zm0p95/L48/m2m2p465_s6110 | complete | collect | 40000 | 4000 | 0.795 / 0.765 | nan |  | 0.01326 | 0 |
| Zm0p95/L64/m2m2p465_s6111 | complete | collect | 40000 | 4000 | 0.787 / 0.739 | nan |  | 0.01099 | 0 |
| Zm0p9/L48/m2m1p633_s6112 | complete | collect | 40000 | 4000 | 0.792 / 0.761 | nan |  | 0.01339 | 0 |
| Zm0p9/L48/m2m1p783_s6113 | complete | collect | 40000 | 4000 | 0.803 / 0.761 | nan |  | 0.01326 | 0 |
| Zm0p9/L48/m2m1p933_s6114 | complete | collect | 40000 | 4000 | 0.795 / 0.762 | nan |  | 0.01353 | 0 |
| Zm0p9/L48/m2m2p083_s6115 | complete | collect | 40000 | 4000 | 0.790 / 0.737 | nan |  | 0.01339 | 0 |
| Zm0p9/L48/m2m2p183_s6116 | complete | collect | 40000 | 4000 | 0.783 / 0.740 | nan |  | 0.0138 | 0 |
| Zm0p9/L48/m2m2p263_s6117 | complete | collect | 40000 | 4000 | 0.784 / 0.736 | nan |  | 0.01353 | 0 |
| Zm0p9/L64/m2m2p263_s6118 | complete | collect | 40000 | 4000 | 0.786 / 0.753 | nan |  | 0.01099 | 0 |
| Zm0p9/L32/m2m2p263_s6119 | complete | collect | 40000 | 4000 | 0.793 / 0.758 | nan |  | 0.01833 | 0 |
| Zm0p9/L48/m2m2p323_s6120 | complete | collect | 40000 | 4000 | 0.808 / 0.771 | nan |  | 0.013 | 0 |
| Zm0p9/L64/m2m2p323_s6121 | complete | collect | 40000 | 4000 | 0.820 / 0.710 | nan |  | 0.009747 | 0 |
| Zm0p9/L48/m2m2p363_s6122 | complete | collect | 40000 | 4000 | 0.781 / 0.735 | nan |  | 0.01353 | 0 |
| Zm0p9/L64/m2m2p363_s6123 | complete | collect | 40000 | 4000 | 0.807 / 0.761 | nan |  | 0.01035 | 0 |
| Zm0p8/L48/m2m1p444_s6124 | complete | collect | 40000 | 4000 | 0.805 / 0.769 | nan |  | 0.01313 | 0 |
| Zm0p8/L48/m2m1p594_s6125 | complete | collect | 40000 | 4000 | 0.789 / 0.749 | nan |  | 0.01353 | 0 |
| Zm0p8/L48/m2m1p744_s6126 | complete | collect | 40000 | 4000 | 0.773 / 0.750 | nan |  | 0.01436 | 0 |
| Zm0p8/L48/m2m1p894_s6127 | complete | collect | 40000 | 4000 | 0.801 / 0.729 | nan |  | 0.01249 | 0 |
| Zm0p8/L48/m2m1p994_s6128 | complete | collect | 40000 | 4000 | 0.805 / 0.718 | nan |  | 0.01287 | 0 |
| Zm0p8/L48/m2m2p074_s6129 | complete | collect | 40000 | 4000 | 0.807 / 0.755 | nan |  | 0.013 | 0 |
| Zm0p8/L64/m2m2p074_s6130 | complete | collect | 40000 | 4000 | 0.794 / 0.751 | nan |  | 0.01066 | 0 |
| Zm0p8/L32/m2m2p074_s6131 | complete | collect | 40000 | 4000 | 0.783 / 0.752 | nan |  | 0.01851 | 0 |
| Zm0p8/L48/m2m2p134_s6132 | complete | collect | 40000 | 4000 | 0.817 / 0.749 | nan |  | 0.01238 | 0 |
| Zm0p8/L64/m2m2p134_s6133 | complete | collect | 40000 | 4000 | 0.796 / 0.751 | nan |  | 0.01088 | 0 |
| Zm0p8/L48/m2m2p174_s6134 | complete | collect | 40000 | 4000 | 0.797 / 0.703 | nan |  | 0.01274 | 0 |
| Zm0p8/L64/m2m2p174_s6135 | complete | collect | 40000 | 4000 | 0.801 / 0.760 | nan |  | 0.01045 | 0 |
| Zm0p6/L48/m2m1p122_s6136 | complete | collect | 40000 | 4000 | 0.800 / 0.752 | nan |  | 0.01339 | 0 |
| Zm0p6/L48/m2m1p272_s6137 | complete | collect | 40000 | 4000 | 0.813 / 0.760 | nan |  | 0.01236 | 0 |
| Zm0p6/L48/m2m1p422_s6138 | complete | collect | 40000 | 4000 | 0.804 / 0.772 | nan |  | 0.013 | 0 |
| Zm0p6/L48/m2m1p572_s6139 | complete | collect | 40000 | 4000 | 0.810 / 0.767 | nan |  | 0.01262 | 0 |
| Zm0p6/L48/m2m1p672_s6140 | complete | collect | 40000 | 4000 | 0.791 / 0.659 | nan |  | 0.01261 | 0 |
| Zm0p6/L48/m2m1p752_s6141 | complete | collect | 40000 | 4000 | 0.801 / 0.750 | nan |  | 0.01353 | 0 |
| Zm0p6/L64/m2m1p752_s6142 | complete | collect | 40000 | 4000 | 0.812 / 0.782 | nan |  | 0.01025 | 0 |
| Zm0p6/L32/m2m1p752_s6143 | complete | collect | 40000 | 4000 | 0.792 / 0.753 | nan |  | 0.01797 | 0 |
| Zm0p6/L48/m2m1p812_s6144 | complete | collect | 40000 | 4000 | 0.792 / 0.728 | nan |  | 0.01287 | 0 |
| Zm0p6/L64/m2m1p812_s6145 | complete | collect | 40000 | 4000 | 0.810 / 0.777 | nan |  | 0.01025 | 0 |
| Zm0p6/L48/m2m1p852_s6146 | complete | collect | 40000 | 4000 | 0.819 / 0.789 | nan |  | 0.01262 | 0 |
| Zm0p6/L64/m2m1p852_s6147 | complete | collect | 40000 | 4000 | 0.786 / 0.720 | nan |  | 0.01066 | 0 |
| Zm0p4/L48/m2m0p86_s6148 | complete | collect | 40000 | 4000 | 0.816 / 0.723 | nan |  | 0.01236 | 0 |
| Zm0p4/L48/m2m1p01_s6149 | complete | collect | 40000 | 4000 | 0.796 / 0.747 | nan |  | 0.01313 | 0 |
| Zm0p4/L48/m2m1p16_s6150 | complete | collect | 40000 | 4000 | 0.808 / 0.769 | nan |  | 0.013 | 0 |
| Zm0p4/L48/m2m1p31_s6151 | complete | collect | 40000 | 4000 | 0.812 / 0.788 | nan |  | 0.01274 | 0 |
| Zm0p4/L48/m2m1p41_s6152 | complete | collect | 40000 | 4000 | 0.817 / 0.762 | nan |  | 0.01249 | 0 |
| Zm0p4/L48/m2m1p49_s6153 | complete | collect | 40000 | 4000 | 0.766 / 0.736 | nan |  | 0.01408 | 0 |
| Zm0p4/L64/m2m1p49_s6154 | complete | collect | 40000 | 4000 | 0.779 / 0.720 | nan |  | 0.01102 | 0 |
| Zm0p4/L32/m2m1p49_s6155 | complete | collect | 40000 | 4000 | 0.790 / 0.747 | nan |  | 0.01761 | 0 |
| Zm0p4/L48/m2m1p55_s6156 | complete | collect | 40000 | 4000 | 0.802 / 0.749 | nan |  | 0.01261 | 0 |
| Zm0p4/L64/m2m1p55_s6157 | complete | collect | 40000 | 4000 | 0.811 / 0.771 | nan |  | 0.01015 | 0 |
| Zm0p4/L48/m2m1p59_s6158 | complete | collect | 40000 | 4000 | 0.798 / 0.694 | nan |  | 0.01261 | 0 |
| Zm0p4/L64/m2m1p59_s6159 | complete | collect | 40000 | 4000 | 0.787 / 0.736 | nan |  | 0.01088 | 0 |
| Z0/L48/m2m0p466_s6160 | complete | collect | 40000 | 4000 | 0.798 / 0.761 | nan |  | 0.01249 | 0 |
| Z0/L48/m2m0p616_s6161 | complete | collect | 40000 | 4000 | 0.805 / 0.779 | nan |  | 0.01224 | 0 |
| Z0/L48/m2m0p766_s6162 | complete | collect | 40000 | 4000 | 0.790 / 0.742 | nan |  | 0.01353 | 0 |
| Z0/L48/m2m0p916_s6163 | complete | collect | 40000 | 4000 | 0.793 / 0.712 | nan |  | 0.013 | 0 |
| Z0/L48/m2m1p016_s6164 | complete | collect | 40000 | 4000 | 0.786 / 0.754 | nan |  | 0.01274 | 0 |
| Z0/L48/m2m1p096_s6165 | complete | collect | 40000 | 4000 | 0.821 / 0.786 | nan |  | 0.012 | 0 |
| Z0/L64/m2m1p096_s6166 | complete | collect | 40000 | 4000 | 0.800 / 0.751 | nan |  | 0.009944 | 0 |
| Z0/L32/m2m1p096_s6167 | complete | collect | 40000 | 4000 | 0.808 / 0.770 | nan |  | 0.01709 | 0 |
| Z0/L48/m2m1p156_s6168 | complete | collect | 40000 | 4000 | 0.809 / 0.771 | nan |  | 0.01249 | 0 |
| Z0/L64/m2m1p156_s6169 | complete | collect | 40000 | 4000 | 0.811 / 0.782 | nan |  | 0.01005 | 0 |
| Z0/L48/m2m1p196_s6170 | complete | collect | 40000 | 4000 | 0.819 / 0.782 | nan |  | 0.012 | 0 |
| Z0/L64/m2m1p196_s6171 | complete | collect | 40000 | 4000 | 0.787 / 0.735 | nan |  | 0.01067 | 0 |

### `zeff2` (11/11 complete)

| run | state | phase | sweeps | collected | HMC acc (mean / min window) | min swap | round-trip walkers | ε median | cont |
|---|---|---|---|---|---|---|---|---|---|
| Zm1p5/L48/m2m2p05_s6501 | complete | collect | 40000 | 4000 | 0.788 / 0.732 | nan |  | 0.01437 | 0 |
| Zm1p5/L48/m2m2p15_s6502 | complete | collect | 40000 | 4000 | 0.806 / 0.777 | nan |  | 0.0138 | 0 |
| Zm1p5/L48/m2m2p25_s6503 | complete | collect | 40000 | 4000 | 0.807 / 0.768 | nan |  | 0.0134 | 0 |
| Zm1p3/L48/m2m2p1_s6504 | complete | collect | 40000 | 4000 | 0.784 / 0.753 | nan |  | 0.01422 | 0 |
| Zm1p3/L48/m2m2p2_s6505 | complete | collect | 40000 | 4000 | 0.804 / 0.786 | nan |  | 0.01339 | 0 |
| Zm1p3/L48/m2m2p3_s6506 | complete | collect | 40000 | 4000 | 0.791 / 0.677 | nan |  | 0.01339 | 0 |
| Zm1p3/L48/m2m2p4_s6507 | complete | collect | 40000 | 4000 | 0.812 / 0.754 | nan |  | 0.013 | 0 |
| Zm1p1716/L48/m2m2p15_s6508 | complete | collect | 40000 | 4000 | 0.786 / 0.727 | nan |  | 0.01436 | 0 |
| Zm1p1716/L48/m2m2p25_s6509 | complete | collect | 40000 | 4000 | 0.804 / 0.775 | nan |  | 0.01313 | 0 |
| Zm1p1716/L48/m2m2p35_s6510 | complete | collect | 40000 | 4000 | 0.796 / 0.744 | nan |  | 0.01366 | 0 |
| Zm1p1716/L48/m2m2p45_s6511 | complete | collect | 40000 | 4000 | 0.792 / 0.743 | nan |  | 0.01366 | 0 |

### `zeffL` (17/17 complete)

| run | state | phase | sweeps | collected | HMC acc (mean / min window) | min swap | round-trip walkers | ε median | cont |
|---|---|---|---|---|---|---|---|---|---|
| Zm0p6/L96/m2m1p857_s7801 | complete | collect | 40000 | 4000 | 0.809 / 0.783 | nan |  | 0.007346 | 0 |
| Zm0p6/L96/m2m1p862_s7802 | complete | collect | 40000 | 4000 | 0.795 / 0.754 | nan |  | 0.008039 | 0 |
| Zm0p6/L96/m2m1p867_s7803 | complete | collect | 40000 | 4000 | 0.783 / 0.727 | nan |  | 0.008119 | 0 |
| Zm0p8/L96/m2m2p189_s7804 | complete | collect | 40000 | 4000 | 0.796 / 0.729 | nan |  | 0.007722 | 1 |
| Zm0p8/L96/m2m2p192_s7805 | complete | collect | 40000 | 4000 | 0.803 / 0.744 | nan |  | 0.007495 | 1 |
| Zm0p9/L64/m2m2p373_s7806 | complete | collect | 40000 | 4000 | 0.811 / 0.748 | nan |  | 0.01025 | 0 |
| Zm0p9/L64/m2m2p378_s7807 | complete | collect | 40000 | 4000 | 0.797 / 0.758 | nan |  | 0.01056 | 0 |
| Zm0p9/L64/m2m2p383_s7808 | complete | collect | 40000 | 4000 | 0.801 / 0.782 | nan |  | 0.01066 | 0 |
| Zm0p95/L64/m2m2p475_s7809 | complete | collect | 40000 | 4000 | 0.799 / 0.766 | nan |  | 0.01067 | 0 |
| Zm0p95/L64/m2m2p48_s7810 | complete | collect | 40000 | 4000 | 0.808 / 0.762 | nan |  | 0.01046 | 0 |
| Zm0p95/L64/m2m2p485_s7811 | complete | collect | 40000 | 4000 | 0.803 / 0.759 | nan |  | 0.01067 | 0 |
| Zm0p9/L96/m2m2p378_s7812 | complete | collect | 40000 | 4000 | 0.795 / 0.751 | nan |  | 0.007958 | 1 |
| Zm0p9/L96/m2m2p383_s7813 | complete | collect | 40000 | 4000 | 0.800 / 0.740 | nan |  | 0.00757 | 1 |
| Zm0p95/L96/m2m2p48_s7814 | complete | collect | 40000 | 4000 | 0.803 / 0.750 | nan |  | 0.007646 | 1 |
| Zm0p95/L96/m2m2p485_s7815 | complete | collect | 40000 | 4000 | 0.785 / 0.721 | nan |  | 0.008039 | 1 |
| Zm0p6/L128/m2m1p857_s7816 | complete | collect | 40000 | 4000 | 0.826 / 0.773 | nan |  | 0.005738 | 2 |
| Zm0p6/L128/m2m1p862_s7817 | complete | collect | 40000 | 4000 | 0.813 / 0.767 | nan |  | 0.006032 | 2 |

## Operations journal (last 60 lines of `$LP_HMC_RUNS/OPS_JOURNAL.md`)


## 2026-12-01 09:51 UTC
- r16 option: short_gpu starved (3 running, 19 pending, QOSGrpGRES); scavenger had 5 free per-user slots. Moved 5 rows that pended >2h, by run-plan priority:
- bline m2m2p36_s1728: cancelled pending short_gpu job 2174123 (pended >2h), resubmitted with hazel_scavenger.json: bline: submit cvu_bline_Zm1p3_L28_m2m2p36_s1728 gpu=h200 1 job chains started 
- bline m2m2p4_s1752: cancelled pending short_gpu job 2175804 (pended >2h), resubmitted with hazel_scavenger.json: bline: submit cvu_bline_Zm1p3_L32_m2m2p4_s1752 gpu=h200 1 job chains started 
- bline2 m2m2p3_s1832: cancelled pending short_gpu job 2175220 (pended >2h), resubmitted with hazel_scavenger.json: bline2: submit cvu_bline2_Zm1p1716_L32_m2m2p3_s1832 gpu=h200 1 job chains started 
- s2_zm2_ext m2m1p92_s134: cancelled pending short_gpu job 2172945 (pended >2h), resubmitted with hazel_scavenger.json: s2_zm2_ext: submit cvu_s2_zm2_ext_Zm2_L36_m2m1p92_s134 gpu=h200 1 job chains started 
- s2_zm2_ext m2m1p96_s135: cancelled pending short_gpu job 2172946 (pended >2h), resubmitted with hazel_scavenger.json: s2_zm2_ext: submit cvu_s2_zm2_ext_Zm2_L36_m2m1p96_s135 gpu=rtx_6000_pro 1 job chains started 

## 2026-12-01 10:39 UTC
- COMPLETE /share/gluonsaturation/vskokov/lp_hmc_runs/cv_umbrella/p8_shift/Zm1p1716/L24/m2m2p85_s894

## 2026-12-01 15:09 UTC
- exit3 rule bline/Zm1p3/L28/m2m2p36_s1728: rt 8->10 rising at 900000; CVU_MAX_THERM 900000 -> 1350000 (raise 1/2); resubmitted (bline: submit   cvu_bline_Zm1p3_L28_m2m2p36_s1728  gpu=h100)

## 2026-12-01 15:11 UTC
- exit3_raise.py resubmitted bline Zm1p3/L28/m2m2p36_s1728 (raise 1/2, 900k->1.35M) on short_gpu although the row was moved to scavenger; fixed exit3_raise.py to keep the scavenger config when job.sh has qos=scavenger_gpu; cancelled the short_gpu job 2183617 and resubmitted with hazel_scavenger.json. Transport on this row is slow: rt_walkers 10/256 at 900k (gate 30% = 77).

## 2026-12-01 17:41 UTC
- login02 maintenance reboot 12:00 EST: ops cycle ran in Slurm job lp_ops_keeper (ops/keeper.sh, 2183852 then 2188686, c207n06). Compute nodes cannot reach github.com:443, so its status commits (80c232e, 862942c) were pushed from login04 at 12:40.
- SCAVENGER PREEMPTION -> DUPLICATE CHAINS: 6 preemptions since 2026-11-30 (ulineJ m2m2p596_s3458 x3, b15 L28 s1948 x2, b15 L32 s1962 x1). On preemption the run checkpoints and exits 75, job.sh resubmits, and Slurm also requeues the job -> two jobs per chain. flock on slurm/chain.lock did not block across nodes: b15 Zm1p5/L28/m2m2p2_s1948 ran twice at once, 2178754 (gpu18, 08:18-09:49) and 2180522 (gpu41, 09:31-11:01), both on the same checkpoint (therm phase, no statistics yet; the later lineage from 266k sweeps survives). Cancelled duplicate pending jobs 2178509 and 2183504. Added ops/dedupe.sh (called from auto_resubmit each cycle). Escalated to the user: job.sh needs to skip the exit-75 resubmit when the job is being preempted/requeued, and the lock needs a cross-node mechanism.

## 2026-12-01 17:58 UTC
- User decision: move all scavenger_gpu rows back to short_gpu (duplicate chains on preemption).
- b15/Zm1p5/L28/m2m2p2_s1948: cancelled pending 2185457 ; resubmitted short_gpu: b15: submit cvu_b15_Zm1p5_L28_m2m2p2_s1948 gpu=rtx_6000_pro
- b15/Zm1p5/L32/m2m2p19_s1962: cancelled pending 2182016 ; resubmitted short_gpu: b15: submit cvu_b15_Zm1p5_L32_m2m2p19_s1962 gpu=rtx_6000_pro
- b15/Zm1p5/L32/m2m2p23_s1972: cancelled pending 2188817 ; resubmitted short_gpu: b15: submit cvu_b15_Zm1p5_L32_m2m2p23_s1972 gpu=rtx_6000_pro
- bline2/Zm1p1716/L32/m2m2p3_s1832: running 2182354 left to finish; job.sh refreshed to short_gpu (1 job scripts refreshed)
- bline/Zm1p3/L28/m2m2p36_s1728: cancelled pending 2183624 ; resubmitted short_gpu: bline: submit cvu_bline_Zm1p3_L28_m2m2p36_s1728 gpu=rtx_6000_pro
- bline/Zm1p3/L32/m2m2p4_s1752: cancelled pending 2183865 ; resubmitted short_gpu: bline: submit cvu_bline_Zm1p3_L32_m2m2p4_s1752 gpu=h100
- s2_zm2_ext/Zm2/L36/m2m1p92_s134: cancelled pending 2184565 ; resubmitted short_gpu: s2_zm2_ext: submit cvu_s2_zm2_ext_Zm2_L36_m2m1p92_s134 gpu=h200
- s2_zm2_ext/Zm2/L36/m2m1p96_s135: cancelled pending 2184001 ; resubmitted short_gpu: s2_zm2_ext: submit cvu_s2_zm2_ext_Zm2_L36_m2m1p96_s135 gpu=rtx_6000_pro
- ulineJ/Zm1/L48/m2m2p588_s2448_disordered: cancelled pending 2186980 ; resubmitted short_gpu: ulineJ: submit cvu_ulineJ_Zm1_L48_m2m2p588_s2448 gpu=rtx_6000_pro
- ulineJ/Zm1/L48/m2m2p588_s3448_ordered: cancelled pending 2182545 ; resubmitted short_gpu: ulineJ: submit cvu_ulineJ_Zm1_L48_m2m2p588_s3448 gpu=l40s
- ulineJ/Zm1/L48/m2m2p596_s2458_disordered: running 2182284 left to finish; job.sh refreshed to short_gpu (1 job scripts refreshed)
- ulineJ/Zm1/L48/m2m2p596_s3458_ordered: cancelled pending 2182546 ; resubmitted short_gpu: ulineJ: submit cvu_ulineJ_Zm1_L48_m2m2p596_s3458 gpu=l40s

## 2026-12-01 20:19 UTC
- exit3 rule b13/Zm1p3/L28/m2m2p44_s1328: rt 18->23 rising at 900000; CVU_MAX_THERM 900000 -> 1350000 (raise 1/2); resubmitted (b13: submit   cvu_b13_Zm1p3_L28_m2m2p44_s1328  gpu=rtx_6000_pro)

## 2026-12-01 20:26 UTC
- r18/r19 applied (merged origin/phase-diagram-paper into hazel-ops). refresh of job.sh (new slurm_backend: SIGTERM trap, no resubmit when signalled; squeue guard instead of flock) for ulineJ b15 bline bline2 s2_zm2_ext b8 b13 uline_ext p8_shift b8_mixed (short_gpu config). Pending jobs keep their old spooled script for one run; their continuations use the new job.sh. ops/dedupe.sh stays as a safety net.
- prepare --stage ulineM (once), manifest.orig.csv copied; ulineM added to auto_resubmit/heartbeat. FA GPU test (FA_GPU=true scripts/test_fourier_acceleration.jl) submitted as job 2199196 (ops/fa_test.sh, l40s short_gpu); ulineM is not submitted until it prints ALL PASS.

## 2026-12-01 20:41 UTC
- exit3 rule uline_ext/Zm1/L32/m2m2p63_s2532_ordered: rt 75->88 rising at 1350000; CVU_MAX_THERM 1350000 -> 2025000 (raise 2/2); resubmitted (uline_ext: submit   cvu_uline_ext_Zm1_L32_m2m2p63_s2532  gpu=rtx_6000_pro)

## 2026-12-02 01:27 UTC
- exit3 rule uline_ext/Zm1p05/L32/m2m2p71_s1632_disordered: rt 18->26 rising at 900000; CVU_MAX_THERM 900000 -> 1350000 (raise 1/2); resubmitted (uline_ext: submit   cvu_uline_ext_Zm1p05_L32_m2m2p71_s1632  gpu=rtx_6000_pro)

## 2026-12-02 02:33 UTC
- exit3 rule uline_ext/Zm1p05/L32/m2m2p68_s2642_ordered: rt 48->59 rising at 1350000; CVU_MAX_THERM 1350000 -> 2025000 (raise 2/2); resubmitted (uline_ext: submit   cvu_uline_ext_Zm1p05_L32_m2m2p68_s2642  gpu=rtx_6000_pro)

## 2026-12-02 07:08 UTC
- Login node rebooted again (session lost ~16:00 EST 2026-12-01); keeper kept the cycle running (jobs 2202398 ... 2232308). Status commits f3f8a87..5e95cad pushed from login04 at 02:08 EST. Transfer node is back: syncs ran from 18:10 EST, LAST_PUSH 2026-12-02 02:04.
- r18 FA GPU test: job 2199196 (moved to scavenger_gpu to start; L40S gpu18, 21:28-21:30 EST): ALL PASS (M=1 reproduces plain HMC fields/dH, dH ~ eps^2 ratio 3.99, FA leapfrog reversible, FA==plain <M2> z=0.13 and <Q/V> z=-0.20).
- ulineM submitted: 11 rows short_gpu; r19 scavenger re-test chain = ulineM Zm1p075/L32/m2m2p77_s3700_disordered on scavenger_gpu (l40s). Other pending short_gpu jobs set Nice=500 so ulineM goes first (r18).
- r19 b15 Zm1p5/L28/m2m2p2_s1948 check: job 2189796 (gpu35, 00:37 EST) loaded the checkpoint at 317,482 sweeps and ran normally to exit 75 at 02:07 -> checkpoint OK.
- exit3 while away: uline_ext Zm1p05/L32/m2m2p71_s1632_disordered raise 1/2 (900k->1.35M, rt 18->26); uline_ext Zm1p05/L32/m2m2p68_s2642_ordered raise 2/2 (1.35M->2.025M, rt 48->59).

