# Hazel run plan — which stages to run

**Revision:** 36 (2026-12-24). Maintained from the workstation. Hazel agent: read this after every `git pull`. It is the only authority on *what* to run. `docs/HPC_AGENT.md` says *how*.

**GPU budget:** unlimited. Throughput is limited only by the queue, so keep every ACTIVE stage fully submitted. Escalation for failures, wrong-looking data, or a run hitting its caps still applies.

## Status keys

- **ACTIVE**: prepare (once) and keep submitted until every row is complete.
- **HOLD**: do not prepare or submit. It will be switched to ACTIVE here when its prerequisites are met.
- **LOCAL**: runs on the workstation GPU. Never submit it on Hazel; that would duplicate runs.
- **NCSHARE**: runs on the NCShare cluster (operated from the workstation). Never submit it on Hazel.
- **DONE**: finished. Nothing to do.

## Stages

Submit ACTIVE stages in the order listed. When the queue is congested, earlier rows have priority.

| # | stage | status | rows | what it decides | notes |
|---|---|---|---|---|---|
| 1 | `validate` | DONE | 1 | cluster reproduces the workstation | passed 2026-11-19 |
| 2 | `uline` | DONE (r13) | 48 | whether the symmetric→uniform line turns first order near its end (gate G1) | M² coordinate; Z = −0.80, −0.85, −0.90, −0.95; L = 24, 32; 3 masses × ordered/disordered starts. L=24 complete; L=32 rows are the long pole. |
| 2b | `uline48` | **NCSHARE (r14): CANCEL on Hazel** | 16 | G1 at larger L | Moved to NCShare H200s with a fixed warm-up (see r14 log). On Hazel: `scancel` all 16 `uline48` chains, do not resubmit, keep the (unstarted) directories; drop it from `submit`. |
| 3 | `s2_zm2_ext` | **ACTIVE** | 4 | barrier ∝ L² test at Z = −2 | L=36 (two masses) and second seeds at L=24/30. These complement, not duplicate, the LOCAL `s2_zm2` runs; seeds differ. |
| 5a | `zeff` | DONE (r9) | 171 | renormalized Z: G⁻¹(k) = 1/S(k) in the symmetric phase on a (Z, m²) grid | Plain HMC, 8 independent replicas per row, **no umbrella, no swaps, no transport gate**; script `scripts/sk_symmetric.jl` (env `SK_*`), selected by `cv_campaign.py` automatically. L=48 (115 rows), L=64 (42), L=32 (14). One job per row (L=64 may need one continuation, exit 75 as usual). Output `sk.csv`, `obs.csv` (no `statistics.csv`). Expected: some rows close to m²_c order from the disordered start; that is a result, not a failure. |
| 5b | `zeff2` | DONE (r9) | 11 | follow the S(k) peak down to the ordering onset at Z = −1.5, −1.3, −1.1716 | Same as `zeff` (plain HMC, `sk_symmetric.jl`, L=48). Rows that order from the disordered start are a result. |
| 5c | `b8` | **ACTIVE: L20 done; L28/L32 rows CANCELLED (r10)** | 6 | p=8-region symmetric→lamellar coexistence and barrier vs L, orientation-independent | **Band CV** `CVU_KIND=band`, k̂² ∈ [0.36, 0.62] (all modes, any orientation); Z = −1.1716; L = 20 (m² −2.50, −2.60), 28 (−2.55, −2.65), 32 (−2.58, −2.68); s ∈ [0, 0.5]; caps 0.4M / 0.9M / 1.3M. Gate and §3 rules as `s2_zm1172_prod`. |
| 5d | `b13` | **ACTIVE: L20 done; only L28 −2.44 continues (r10)** | 6 | same at Z = −1.3 (moat still well defined, closer to the meeting region) | Band k̂² ∈ [0.37, 0.70]; L = 20 (m² −2.39, −2.49), 28 (−2.44, −2.54), 32 (−2.47, −2.57). Otherwise as `b8`. |
| 5e | `uline_ext` | **ACTIVE (new, r8)** | 24 | does the uniform line continue to Z = −1.0, −1.05, where the renormalized moat closes? | M² CV, profile as `uline`; Z = −1.0 (m² −2.63, −2.60, −2.57), −1.05 (−2.71, −2.68, −2.65); L = 24, 32; ordered/disordered starts; cap 0.9M. |
| 5g | `bline` | **DONE (r23); Z8 −2.40 rows CANCELLED (r11); Z −1.3 rows STOPPED (r22); Z8 L32 excluded (r23)** | 8 | symmetric→lamellar coexistence and barrier vs L at the corrected masses (answers QUESTION_b8_L20_2026-11-25) | Band CV, same bands/caps/ladders as `b8`/`b13`. Z = −1.1716: L20 (m² −2.36), L28 (−2.34, −2.40), L32 (−2.34, −2.40). Z = −1.3: L28 (−2.36), L32 (−2.34, −2.40). Priority right after `uline`. |
| 5h | `bline2` | **DONE (r23: L32 excluded, incommensurate)** | 2 | Z8 symmetric→lamellar line at L28/L32 from above (answers QUESTION_bline_masses_2026-11-26) | Band CV as `bline`, Z = −1.1716, m² −2.30 at L28 (s1828) and L32 (s1832), caps 0.9M / 1.3M. Same priority as `bline`. |
| 5p | `ulineC` | **ACTIVE (r24) on Hazel for 24 rows; the 8 L48 rows at Z = −1.075 and −1.05 are NCSHARE (r25) — never submit those on Hazel** | 32 | symmetric→uniform barrier vs L to a common L = 48 on every curve; bracket the equal-height mass at Z = −1.075 L32/L40 | M² CV, **FA-HMC**, fixed warm-up exactly as `ulineM` (min_rt 0; warm-up 300k / 200k / 250k sweeps at L32/40/48, cap +200k; 8000 samples); ordered/disordered starts. Z = −1.075: L32 (m² −2.758), L40 (−2.760), L48 (−2.760, −2.768); Z = −1.05: L48 (−2.700, −2.708); Z = −0.9: L40 (−2.380, −2.388); Z = −0.8: L40 (−2.194, −2.202), L48 (−2.196, −2.204); Z = −0.6: L40 (−1.870, −1.878), L48 (−1.872, −1.880). Scavenger config allowed (r16 rule). |
| 5o | `bline3` | **ACTIVE (new, r23), priority right after `s2_zm2_ext` L36** | 5 | Z8 symmetric→lamellar barrier vs L in boxes that hold the preferred layer period (replaces the L32 point) | Band CV k̂² ∈ [0.36, 0.62] as `bline`, start shell k̂² = 0.382 (axis lamellae n = 3 at L30, n = 4 at L40, period 10); **Fourier-accelerated HMC** as `ulineM` (`CVU_FA=1,-1,0.5`, ε 0.12, n_lf 13). L30 (m² −2.28, −2.31), L40 (−2.285, −2.300, −2.315). Transport gate as `bline` (min_rt 0.3), caps 1.1M (L30) / 1.8M (L40); r21 fixed-warm-up rule if flat at the cap. Scavenger config allowed (r16 rule). |
| 5q | `uline64` | **CANCELLED (r28)**: `scancel` both chains, remove from auto_resubmit/heartbeat/priority, never resubmit; keep checkpoints and data | 2 | Ising regime of the symmetric→uniform line at Z = −0.6: a third large size where the barrier is already gone (0.08 at L40, none at L48) | M² CV, **FA-HMC**, fixed warm-up as `ulineC` (min_rt 0; warm-up 350k sweeps, cap 600k; 8000 samples); L = 64, m² = −1.874, ordered and disordered starts; 976 windows. Long rows (several hundred 2-h jobs each are possible): keep both chains submitted. Scavenger config allowed (r16 rule). |
| 5i | `zeffL` | **ACTIVE (new, r12)** | 17 | volume dependence of the symmetric→moat crossover next to the uniform line (where Z_eff = 0 on the curvature of 1/S at k=0) | Plain HMC like `zeff` (`sk_symmetric.jl`, 8 replicas, no umbrella, no transport gate). L=96: Z = −0.6 (m² −1.857, −1.862, −1.867), −0.8 (−2.189, −2.192), −0.9 (−2.378, −2.383), −0.95 (−2.480, −2.485); L=64: Z = −0.9 (−2.373, −2.378, −2.383), −0.95 (−2.475, −2.480, −2.485); L=128: Z = −0.6 (−1.857, −1.862). L=96/128 rows will need continuations (exit 75 as usual). Replicas that order from the disordered start are a result, not a failure. Submit right away: short jobs that fill idle GPUs; same priority as `bline`. |
| 5j | `ulamL` | **ACTIVE (new, r12)** | 12 | uniform↔lamellar boundary at a second box size (direct coexistence) | `sk_symmetric.jl` with `SK_INIT=slab` (half uniform, half lamellar start; needs the `SK_INIT` support merged with this revision), L=64, 4000 samples, skip 25, therm 2000, 8 replicas. Z = −1.0, −1.1 (7 wavelengths), −1.3, −1.45 (8 wavelengths), three masses each. No transport gate. Replicas that end uniform, lamellar or as a slab are all results. Priority right after `zeffL`. |
| 5f | `b8_mixed` | **ACTIVE, L=20 only (r9)**; L=28 rows **CANCELLED (r9)** | 4 | uniform vs lamellar deep in the ordered region at Z = −1.1716 (replaces `p8_mixed`) | `CVU_KIND=mixedband`, s = M² − 2 P_band, band [0.36, 0.62], s ∈ [−1.2, 0.75]; L = 20 (352 windows), 28 (584); m² = −2.7, −2.9. Gate 15% round-trip walkers, min swap 0.1; caps 2M / 3.5M. Lowest priority. r9: submit only with `--lmax 20`; `scancel` the two L=28 chains (m² −2.7, −2.9), do not resubmit them, keep their directories. |
| 6 | `p9_L27` | **CANCELLED (r9)** | 2 | second size for the p=9 symmetric→uniform coexistence (barrier vs L) | Mixed CV, L=27, m² = −2.42, −2.47, s ∈ [−0.6, 0.6], 340 windows. Gate 15%, min swap 0.1, cap 3M. r9: `scancel` both chains, do not resubmit, keep checkpoints and data. |
| — | `s2_zm1172_prod` | DONE (4 of 6); **L=32 rows CANCELLED (r5)** | 6 | — | L=16/24 complete. The two L=32 rows (m² = −2.51, −2.57) sit above the transition (r5 log): `scancel` their jobs, do not resubmit them, keep their checkpoints. Superseded by `p8_shift`. |
| — | `p9_pilot` | DONE (2 of 4) | 4 | — | m² = −2.20, −2.35 complete; −2.50/−2.65 superseded by `p9_mixed`. Keep checkpoints, do not resubmit. |
| — | `p9_mixed` | DONE | 4 | — | complete 2026-11-21; analysed on the workstation (r5 log). |
| 5l | `ulineJ` | **ACTIVE (new, r17; replaces `uline40`)** | 4 | G1 at Z = −1.0, L = 48: the symmetric side right next to the junction | M² CV like `uline48`: m² −2.588, −2.596 × disordered/ordered; 632 windows; fixed warm-up 200k sweeps, `min_rt` 0, cap 400k; 8000 samples. Long rows: submit with `--config configs/hpc/hazel_scavenger.json` once scavenger_gpu works (else short_gpu). Priority right after `uline_ext`. |
| 5n | `ulineM` | **ACTIVE (new, r18), first priority** | 12 | order of the symmetric→uniform line at the meeting point of the three phases (critical endpoint vs triple point) | M² CV, **Fourier-accelerated HMC** (`CVU_FA=1,-1,0.5`, ε 0.12, n_lf 13; adapts as usual). Z = −1.075: L32 (m² −2.77, −2.79), L40 (−2.775, −2.795); Z = −1.05: L40 (−2.700, −2.710); disordered/ordered starts. Fixed warm-up 300k (L32) / 200k (L40) sweeps, `min_rt` 0, cap +200k; 8000 samples. Submit on `short_gpu` until the r19 scavenger re-test passes, then the scavenger config. |
| 5r | `qlroS` | DONE (r35) | 5 | small boxes of the Z = −1.1 lamellar QLRO series (paper Fig. 8 starts at L = 44/50) | `sk_symmetric.jl` like `zeff` (selected automatically): unbiased **FA-HMC** from lamellar starts (`SK_INIT=lamellar`, `SK_FA=1,-1,0.5`, ε 0.12, n_lf 13), Z = −1.1, m² = −2.48, 8 replicas, therm 20000, 4000 samples, skip 25, `SK_GCORR=1`, `SK_SPEC=4`. L = 20, 30, 40 (period 10) and 22, 33 (period 11). No umbrella, no swaps, no transport gate. Short rows (L ≤ 40); continuations (exit 75) as usual. Priority right after `bline3`; `bline3` keeps its priority. Scavenger config allowed (r16 rule). |
| 5s | `ulineI` | DONE (r36) | 48 | L = 32 on the Ising side of the uniform line, so the Binder crossing L = 24/32 exists at every Z of paper Fig. 5(b) | M² CV, **plain HMC**, profile exactly as `uline` (min_rt 0.3, max_therm 600k, 8000 samples, windows ×1.1); L = 32 only; Z = 2, 1.25, 1, 0.5, 0, −0.25, −0.5, −0.75; 3 masses (L20/24 crossing mass + −0.02, 0, +0.02) × ordered/disordered starts; smax 0.4 (0.55 at Z = −0.75). Priority right after `bline3`; `bline3` keeps its priority. Scavenger config allowed (r16 rule). |
| — | `qlro10` | **NCSHARE (r27)** | 4 | — | Z = −1.1 lamellar QLRO series at period 10. Never submit on Hazel. |
| — | `ulineR` | **NCSHARE (r27)** | 10 | — | independent barrier repeats. Never submit on Hazel. |
| — | `bline11` | **NCSHARE (r27)** | 4 | — | Z = −1.1 symmetric→lamellar barrier, L20/L30. Never submit on Hazel. No L40 row (user, 2026-12-14: L20→L30 growth suffices). |
| — | `trip3` | **LOCAL (r27)** | 45 | — | junction grid. Never submit on Hazel. |
| — | `trip4` | **LOCAL (r28)** | 21 | — | symmetric–lamellar line in the Fig. 11b inset. Never submit on Hazel. |
| — | `trip5` | **NCSHARE (r28)** | 9 | — | uniform–lamellar line in the Fig. 11b inset. Never submit on Hazel. |
| — | `trip6` | **LOCAL (r28)** | 6 | — | symmetric–lamellar line gaps in the Fig. 11b inset. Never submit on Hazel. |
| — | `trip7` | **LOCAL (r28)** | 9 | — | n=5 commensurability check of the upper sym–lam line. Never submit on Hazel. |
| — | `trip8` | **NCSHARE (r28)** | 32 | — | Fig. 11b boxes on the sym–uni (Z>−0.95) and uni–lam (Z<−1.1) lines. Never submit on Hazel. |
| — | `trip9` | **LOCAL (r28)** | 8 | — | Fig. 11b boxes on the sym–lam line (Z<−1.1). Never submit on Hazel. |
| — | `trip10` | **LOCAL (r29)** | 11 | — | n=5/n=4 period checks of the sym–lam line near the junction. Never submit on Hazel. |
| — | `trip11` | **NCSHARE (r29)** | 8 | — | n=5 repeats of the uni–lam boxes. Never submit on Hazel. |
| — | `trip12` | **LOCAL (r30)** | 4 | — | L=64 sym–lam boxes near the junction. Never submit on Hazel. |
| — | `trip13` | **LOCAL (r30; NCShare group QOS cap hit)** | 4 | — | L=64 sym–lam boxes near the junction. Never submit on Hazel. |
| — | `trip14` | **NCSHARE (r31)** | 2 | — | close the sym–lam bracket at Z=−1.1125. Never submit on Hazel. |
| — | `trip15` | **NCSHARE (r32)** | 3 | — | L=64 boxes at the Fig. 11b split point (−1.0625, −2.74). Never submit on Hazel. |
| — | `bline11b` | **NCSHARE (r28)** | 3 | — | Z = −1.1 symmetric→lamellar barrier, rows at the L20/L30 transition masses. Never submit on Hazel. |
| — | `uline40` | **DROPPED (r17)** | 4 | — | Never prepared; replaced by `ulineJ`. Do not prepare or submit. |
| 5m | `b15` | **ACTIVE (new, r16)** | 5 | symmetric→lamellar barrier vs L at Z = −1.5 | Band CV k̂² ∈ [0.45, 0.85]; L20 (m² −2.17, −2.23), L28 (−2.20), L32 (−2.19, −2.23); caps as `bline`. Same submission rule as `uline40`. Priority after `bline2`. |
| 5k | `p8_shift` | **ACTIVE again (r15)** | 5 | shell-coordinate (bare q, p = 8) coexistence at Z = −1.1716 below the band-CV line: L24 (m² −2.75, −2.85), L32 (−2.78, −2.86, −2.94) | Already prepared (r5); **do not prepare again**. Resume the existing checkpoints: remove its 5 rows from `ops/cancelled_rows.txt` if listed, add it to `submit`/`status`. Same profile, gate and caps as when held. Priority: just before `b8_mixed`. |
| — | `p8_mixed` | **SUPERSEDED (r8)** | 6 | — | On hold since r6; replaced by `b8_mixed`. Do not resubmit; keep checkpoints and data. |
| — | `s2_zm2` | LOCAL / DONE | 3 | — | L=18/24/30 complete on the workstation |
| — | `lro` | LOCAL / DONE | 11 | — | L ≥ 24 rows invalid (frozen HMC with fixed ε); superseded by `lro2` |
| — | `lro2` | LOCAL / DONE | 6 | — | reruns of the L ≥ 24 `lro` points with ε adaptation; complete |
| — | `s2_zm1172` | LOCAL / DONE | 3 | — | pilots, superseded by `s2_zm1172_prod` |

Commands, with `LP_HMC_RUNS` set as in HPC_AGENT.md §1:

```bash
git pull --ff-only
python3 scripts/cv_campaign.py prepare --stage zeff        # once (r7)
python3 scripts/cv_campaign.py prepare --stage zeff2 b8 b13 uline_ext b8_mixed   # once (r8)
python3 scripts/cv_campaign.py prepare --stage bline                                 # once (r10)
python3 scripts/cv_campaign.py prepare --stage bline2                                # once (r11)
python3 scripts/cv_campaign.py prepare --stage zeffL ulamL                           # once (r12)
python3 scripts/cv_campaign.py prepare --stage ulineJ b15                          # once (r16/r17)
python3 scripts/cv_campaign.py prepare --stage ulineM                              # once (r18)
python3 scripts/cv_campaign.py prepare --stage bline3                              # once (r23)
python3 scripts/cv_campaign.py prepare --stage ulineC                              # once (r24)
python3 scripts/cv_campaign.py --config configs/hpc/hazel_scavenger.json --lmax 40 submit --stage ulineC                    # r25: L32/L40 rows (Z=-1.075 first)
python3 scripts/cv_campaign.py --config configs/hpc/hazel_scavenger.json --lmin 48 --match Zm0p8/ submit --stage ulineC   # r25: Z=-0.8 L48
python3 scripts/cv_campaign.py --config configs/hpc/hazel_scavenger.json --lmin 48 --match Zm0p6/ submit --stage ulineC   # r25: Z=-0.6 L48
# r25: NEVER submit ulineC Zm1p075/L48 or Zm1p05/L48 on Hazel (they run on NCShare); do not run a plain `submit --stage ulineC`
python3 scripts/cv_campaign.py --config configs/hpc/hazel_scavenger.json submit --stage bline3   # r23 (short_gpu config if scavenger is blocked)
python3 scripts/cv_campaign.py prepare --stage ulineI                              # once (r35)
python3 scripts/cv_campaign.py --config configs/hpc/hazel_scavenger.json submit --stage ulineI   # r35 (short_gpu config if scavenger is blocked)
python3 scripts/cv_campaign.py prepare --stage uline64                             # once (r27)
# uline64: cancelled in r28, do not submit
python3 scripts/cv_campaign.py --config configs/hpc/hazel_scavenger.json submit --stage ulineM ulineJ b15   # r16-r18 (short_gpu config if scavenger is not granted)
python3 scripts/cv_campaign.py submit  --stage bline bline2 zeffL ulamL s2_zm2_ext b8 b13 uline_ext p8_shift   # p8_shift: r15
python3 scripts/cv_campaign.py --lmax 20 submit --stage b8_mixed          # r9: L=20 rows only
python3 scripts/cv_campaign.py status  --stage ulineC bline3 uline ulineM ulineJ b15 bline bline2 zeffL ulamL s2_zm2_ext b8 b13 uline_ext p8_shift b8_mixed
```

`prepare` must not be rerun for a stage that already has runs (HPC_AGENT.md §3). When a later revision adds rows to an existing stage, the revision says explicitly how to add them.

## Reporting back

Report in `$LP_HMC_RUNS/OPS_JOURNAL.md`, and to the user when asked, in these cases:

- every completed row, giving its label, wall-clock time from first submission, number of continuations and final `diagnostics.json` (min_swap, round_trip_walkers, hmc_acceptance_mean);
- when a stage completes, stating it explicitly ("stage X complete"); the user then copies it to the workstation for analysis;
- for `b8`, `b13`, `bline`, `bline2` and `b8_mixed`, when a (Z, L) directory has all its rows complete, also run `analyze_cv_umbrella.py --dir <that dir> --bootstrap 20 --span 0.3` and report the `summary` block (the earlier `p9_pilot`/`p9_mixed` instruction is done);
- (done) for `p9_pilot` and `p9_mixed`, also run `python3 scripts/analyze_cv_umbrella.py --dir $LP_HMC_RUNS/cv_umbrella/p9_pilot/Zm0p9358/L18 --bootstrap 20 --span 0.3` and report the `summary` block. Do not interpret it beyond reporting.

## Revision log

- **r36 (2026-12-24):** `ulineI` is DONE (48/48 received and used in the paper). Take it out of auto_resubmit/heartbeat/priority. No other change.

- **r35 (2026-12-22):** requested by the user. `qlroS` is DONE (all 5 rows received and used in the paper; thank you). **New stage `ulineI`** (48 rows, table row 5s): L = 32 umbrella rows on the Ising side of the symmetric→uniform line (Z = 2 … −0.5 and −0.75), so that the paper's Binder-crossing panel can use the same pair L = 24/32 at every Z. L = 24 already exists (`umbrella_binder_Z*`); only L = 32 runs here.
  1. `git pull`, then `python3 scripts/cv_campaign.py prepare --stage ulineI` once and submit it (scavenger config, or `short_gpu` if scavenger is blocked). Add the stage to auto_resubmit/heartbeat/priority below `bline3`; take `qlroS` out of them.
  2. These are ordinary `uline`-type rows (same profile, same transport gate min_rt 0.3, same caps). Handle caps and escalations exactly as for `uline`.
  3. Report every completed row as usual. When all 48 rows are complete, write "stage ulineI complete" in the journal and make sure `cv_umbrella/ulineI` (statistics/sample CSVs and `complete.json` as for `uline`; checkpoints not needed) is in the next push to `lp_hmc_sync`.

- **r34 (2026-12-22):** requested by the user. **New stage `qlroS`** (5 rows, table row 5r): small boxes for the Z = −1.1 lamellar QLRO series, so that the Bragg-weight series in the paper reaches small L, as the deep-phase series does.
  1. `git pull`, then `python3 scripts/cv_campaign.py prepare --stage qlroS` once and `python3 scripts/cv_campaign.py submit --stage qlroS` (add the stage to auto_resubmit/heartbeat/priority like the other ACTIVE stages, below `bline3`).
  2. Report every completed row as usual. When all 5 rows are complete, write "stage qlroS complete" in the journal and make sure `cv_umbrella/qlroS` (with `spec.csv`, `gcorr*`, `obs.csv`, `sk.csv`, `complete.json`; checkpoints not needed) is in the next push to `lp_hmc_sync`.
  3. A replica that changes its number of layers during the run is a result, not a failure: journal it, do not rerun.

- **r33 (2026-12-20):** requested by the user. **One-off cross-GPU benchmark (`bench_gpu`)**, one short job per GPU type, to compare H200 with the other cards on our code. It is not a campaign stage: no `prepare`, no chains, no resubmission, and it does not change any running stage. `bline3` keeps its priority; the benchmark jobs are 1 h `short_gpu` jobs, about 20 min of GPU time each.
  1. `git pull`. New files: `scripts/bench_gpu_types.jl`, `scripts/bench_gpu_types.sh`, `scripts/bench_gpu_types_hazel.sh`.
  2. Unpack the Dynamics code snapshot from research storage and instantiate it once on the login node (package versions are the same as LP_HMC's, so this is mostly precompilation):
     ```
     mkdir -p $LP_HMC_RUNS/bench_gpu/Dynamics && cd $LP_HMC_RUNS/bench_gpu/Dynamics
     tar xzf /rsstu/users/v/vskokov/gluon/2026/lp_hmc_sync/dynamics_bench/Dynamics_eaa1ff5.tgz
     module load julia/1.12.6; JULIA_DEPOT_PATH=/usr/local/usrapps/$(id -gn)/$USER/julia_depot julia --project=. -e 'using Pkg; Pkg.instantiate(); Pkg.precompile()'
     ```
     If instantiate fails, skip the Dynamics part (submit anyway; `bench_gpu_types.sh` skips it when `$LP_HMC_RUNS/bench_gpu/Dynamics` has no usable project) and journal the error.
  3. Check the GPU types: `sinfo -p gpu_partners -o "%G" | tr ',' '\n' | sort -u`. Submit one job per type, including `a100` if it is listed:
     `bash scripts/bench_gpu_types_hazel.sh l40s h100 h200 rtx_6000_pro [a100]`
     If more than one H100 variant exists (PCIe and NVL), submit a second `h100` job and note in the journal which card each job got (the log's first line). Jobs waiting on group limits may simply wait; do not move them to scavenger.
  4. When all have finished: copy `$LP_HMC_RUNS/bench_gpu/` (CSV files and `slurm/` logs, no checkpoints exist) to `/rsstu/users/v/vskokov/gluon/2026/lp_hmc_sync/bench_gpu/`, and journal the job ids, GPU per job, and the per-workload `Gsite-lf/s` lines from each log.

- **r28 (2026-12-13):** requested by the user. **Cancel `uline64`** (row 5q): `scancel` both chains (Zm0p6/L64 s6400, s7400), remove it from auto_resubmit.sh, heartbeat.sh and priority.sh, do not resubmit. Keep all checkpoints and data; do not delete anything. Reason: about 3.5k sweeps per 2-h job, so the 350k warm-up would take weeks. Give the freed GPUs to `bline3` L40. New stages `trip4` (LOCAL) and `trip5` (NCSHARE) exist in `cv_campaign.py`: never prepare or submit them on Hazel.

- **r27 (2026-12-12):** requested by the user. **New stage `uline64`** (2 rows, table row 5q): Z = −0.6, L = 64, m² = −1.874, ordered and disordered starts, profile as `ulineC` with a 350k warm-up (cap 600k). Prepare once and submit after `bline3`; `bline3` keeps its priority. Expect long chains (L64 umbrella, 976 windows). Report progress in HPC_STATUS.md as for `ulineC`. The NCShare stages `qlro10` and `ulineR` and the LOCAL stage `trip3` are new in `cv_campaign.py` too: never prepare or submit them on Hazel.
- **r26 (2026-12-08):** answer to the 06:12 UTC duplicate report (bline3 L40). `slurm_backend.py` (aa8e83b): a job that finds a NEWER running job of its chain is a stale Slurm requeue and exits at once; `job.sh` is now written atomically (new inode), so `refresh` no longer shifts the script under a running job. After `git pull`, run `python3 scripts/cv_campaign.py refresh --stage <s>` (with the stage's usual `--config`) for every ACTIVE stage with incomplete rows; physics env lines are unchanged. Keep `ops/dedupe.sh` as a second line of defence.
- **r25 (2026-12-07):** the NCShare high-priority quota was reset (user), so the 8 `ulineC` L48 rows at Z = −1.075 (m² −2.760, −2.768) and Z = −1.05 (−2.700, −2.708), both starts, run on **NCShare** (submitted 2026-12-07, jobs 847524–847531). Hazel runs the other 24 `ulineC` rows only, with the three filtered submit commands above (`--lmax 40`; `--lmin 48 --match Zm0p8/`; `--lmin 48 --match Zm0p6/`). If `ulineC` is already prepared or submitted on Hazel, cancel any chain whose directory is under `ulineC/Zm1p075/L48/` or `ulineC/Zm1p05/L48/` and do not resubmit it (keep any checkpoint; report it in the journal). Priority among the Hazel rows is unchanged.
- **r24 (2026-12-07):** requested by the user ("continue all those curves to the same common L ... 48 or more").
  1. **New stage `ulineC`** (32 rows, table row 5p). Every symmetric→uniform barrier curve gets L = 48 (Z = −0.6, −0.8, −1.05, −1.075 here; Z = −0.9 / −0.95 L48 are the `uline48` rows on NCShare, Z = −1.0 L48 is `ulineJ`, done), plus the missing L40 at Z = −0.6, −0.8, −0.9.
  2. **Bracketing at Z = −1.075.** The equal-height mass lies above both simulated masses at L32 (m_eq −2.7607; runs −2.77/−2.79) and L40 (−2.763; runs −2.775/−2.795), so those barriers (5.79, 6.66 kT) are reweighted beyond the runs and have no bootstrap error. One new mass each (L32 −2.758, L40 −2.760) brackets them; they combine with the `ulineM` rows per (Z, L).
  3. **Priority:** `ulineC` rows in the listed order (Z = −1.075 L32/L40/L48, then Z = −1.05 L48, then the rest) go **ahead of `bline3` and `b15`**, after the remaining `s2_zm2_ext` L36 row. Submit them all; the order is a priority, not a gate.
  4. **Sync:** push each completed `ulineC` (Z, L) set at the next sync, as for `ulineM`.
- **r23 (2026-12-07):** approved by the user; answers the Z8 L32 analysis (commit 4e5546e: combined `bline_Z8` L32 coexistence fraction 0.35, χ at the edge, 0 round trips in both rows).
  1. **Diagnosis (workstation).** L32 cannot hold the preferred lamellar period near the Z8 line. The Bragg-peak spectrum of unbiased lamellar boxes (`qlro`, L48–96) gives a strain term c q⊥² with c/B = (k0 − q_pref)/k0, i.e. a preferred period ≈ 10 (k̂² ≈ 0.38) at Z8. In L32 the axis lamella n = 3 has k̂² = 0.337, **below the band** [0.36, 0.62] (it was also the lamellar start field, since the start shell 0.44 rounds to n = 3), and n = 4 is period 8, strongly compressed. The lamellar branch is frustrated, which explains the flat transport and the edge-pinned, shifted peak (−2.387 vs m_eq(L28) = −2.291). L20 (n = 2, period 10) and L28 (n = 3, period 9.3) fit the period; their results stand (barrier 0.28 → 2.31).
  2. **`bline` / `bline2` Z8 L32: no further runs.** Keep data, checkpoints and the analyses you pushed; they are documented as excluded (incommensurate box). No resubmission, no raises.
  3. **New stage `bline3`** (5 rows, table row 5o): Z8 band CV at L30 (n = 3) and L40 (n = 4), both period 10, with Fourier-accelerated HMC (band + FA smoke-tested on the workstation GPU: L30, acceptance 0.80, CV tracks the window centers). `prepare --stage bline3` once, then submit (scavenger config allowed, r16 rule). Gate as `bline`; at the cap with flat transport apply the r21 fixed-warm-up rule without asking.
  4. **Priority:** (1) the remaining `s2_zm2_ext` L36 row; (2) `bline3`; (3) `b15` L32; (4) everything else.
  5. **Analysis:** when an L30 or L40 (Z, L) set completes, run `analyze_cv_umbrella.py` on it as for `bline` and push the result with the next sync.
- **r22 (2026-12-06):** approved by the user; answers `QUESTION_bline_Zm1p3_flat_2026-12-06.md`.
  1. **Stop all three `bline` Z = −1.3 rows** (option a): Zm1p3/L28/m2m2p36_s1728, Zm1p3/L32/m2m2p34_s1742, Zm1p3/L32/m2m2p4_s1752. `scancel`, no resubmit, keep checkpoints and data, add to `ops/cancelled_rows.txt`, push their current data with the next sync. Reason: the Z = −1.3 line position is fixed by L = 48 direct coexistence, and the symmetric↔lamellar barrier scaling is covered by Z8 (L20→28→32), Z = −1.5 (`b15`) and Z = −2 (L12–36). No fixed warm-up for them.
  2. Freed GPUs go to the r21 priority order: (1) the last `uline_ext` Z−1.05 L32 rows; (2) `s2_zm2_ext` L36; (3) `bline` / `bline2` L32 (Z8, with the r21 fixed-warm-up rule); (4) `b15` L32; (5) everything else.
  3. Thanks for `ulineM` (12/12) and the scavenger re-test; keep the r16 pend → scavenger rule.
- **r21 (2026-12-05):** approved by the user.
  1. **Escalation `bline` Zm1p1716/L32/m2m2p34_s1662** (rt 0 at the 1.3M cap): continue it with a fixed warm-up, i.e. set `CVU_MIN_RT=0` in its `job.sh` (no other change; physics and sampling unchanged), take it out of `ops/escalated_rows.txt` and resubmit from the checkpoint; it goes straight to collection. Same rule for `bline2` Zm1p1716/L32/−2.30 if it hits its cap with flat transport. Together they give the Z8 L32 symmetric↔lamellar point (barrier scaling: L20 0.28, L28 2.31 kT).
  2. **Stop `p8_shift` and the remaining `b13` rows** (`scancel`, no resubmit, keep checkpoints and data, add to `ops/cancelled_rows.txt`, drop from submit/status). `p8_shift` measures a fixed-shell coexistence that is locked onto the wrong wavevector; `b13` L28/L32 transport too slowly and are not needed for the paper.
  3. **Priority order** (queue congestion, `Nice` as you see fit): (1) `ulineM`, remaining `uline_ext` L32; (2) `s2_zm2_ext` L36; (3) `bline` / `bline2` L32 (Z8); (4) `b15` L32; (5) everything else.
  4. **Sync:** push each completed `ulineM` / `uline_ext` (Z, L) set at the next sync (the critical-endpoint vs triple-point analysis waits on them).
- **r20 (2026-12-05):** answers `ISSUE_dead_chains_2026-12-05.md`.
  - **Guard race fixed** in `scripts/slurm_backend.py` (new test `test_parent_finishing_does_not_end_chain`): a job that finds an older job of its chain RUNNING now waits up to 6 min (36 x 10 s) for it to leave the queue and only then decides; a true duplicate still exits 0. `git pull`, refresh `job.sh` of all active chains through the normal submit path. Your `auto_resubmit` stopgap can stay.
  - Thanks for the gpu19 exclusion and the dedupe/keeper fixes; keep them.
  - **Escalations:** `b8_mixed` Zm1p1716/L20/−2.7 (rt 0 at 2.0M) and `b15` Zm1p5/L28/−2.20 (rt 0 at 0.9M): **stop both** (no raise, keep checkpoints, add to `ops/cancelled_rows.txt`). Neither is needed for the paper: the uniform↔lamellar line at Z8 is fixed by direct coexistence, and the symmetric↔lamellar first-order scaling rests on Z = −2.
  - `ulineM` and the remaining `uline_ext` L32 rows stay first priority. Continue the r19 scavenger re-test as you are doing.
- **r19 (2026-12-01):** answers `ISSUE_scavenger_duplicate_chains_2026-12-01.md`. Fixed in `scripts/slurm_backend.py` (workstation, tests in `tests/test_slurm_backend.py`, all pass):
  1. **No self-resubmit when signalled.** `job.sh` traps SIGTERM. A preempted (or `scancel`-ed) job exits 0 without `sbatch`; Slurm's requeue continues the chain. A SIGTERM in the last 6 min of the wall time (from `squeue -o %L`) is treated as the time limit and does resubmit, so a slow start cannot end a chain.
  2. **The per-chain `flock` is gone** (it does not lock across GPFS nodes). Instead, at start a job exits 0 if an **older** job with the same `--job-name` is RUNNING (`squeue --me -n`); comparing job ids makes two jobs that start together agree on which continues. Before resubmitting after exit 75, the job skips `sbatch` if any other job of the chain is already queued.
  - **Operator steps:** `git pull`; refresh `job.sh` of every active chain through the normal submit path (no `prepare`); keep `ops/dedupe.sh` running as a safety net. Then re-test scavenger with **one** chain (use an `ulineM` row once `ulineM` is prepared, else `ulineJ` −2.588 disordered) and watch for a preemption: expected log line "signalled (preempted or cancelled): no resubmit", the requeued job resumes from the checkpoint, and no second job of the chain appears. If that holds through one preemption (or 24 h without one), move `ulineM`, `ulineJ` and `b15` back to the scavenger config; otherwise keep everything on `short_gpu` and report.
  - The `b15` Z−1.5 L28 row that ran twice for 18 min: check that its checkpoint loads on the next job (it should resume at ~317k sweeps); if it does not, report before doing anything else with it.
  - `b15` masses: the L20 result (m_eq −2.312) lies below all planned L28/L32 masses. Keep the started rows unchanged; the workstation will decide on added rows after the L28 result.
- **r18 (2026-12-01):** under the user's standing approval ("send to hazel"). New first-priority stage `ulineM` (12 rows): the workstation found that the symmetric, lamellar and uniform phases meet near (Z, m²) ≈ (−1.085, −2.77) and that the symmetric→uniform line is direct for Z > −1.085; whether that point is a critical endpoint or a triple point depends on the order of the symmetric→uniform transition there. `ulineM` measures it at Z = −1.075 (L32, L40) and Z = −1.05 (L40; `uline_ext` has L24/L32).
  - **This stage uses Fourier-accelerated HMC** (`CVU_FA`, merged with r15; exact, ~2x cheaper per independent sample; the checkpoint records the sampler and a run refuses to resume with a different one). Before submitting: `FA_GPU=true julia --project=. scripts/test_fourier_acceleration.jl` on one GPU node; journal the output (must print ALL PASS). If it fails, escalate and do not submit.
  - Submit with the scavenger config (2 h jobs). Priority: ahead of everything else, including `ulineJ`. Same fixed-warm-up rules as `uline48`/`ulineJ` (no round-trip gate; exit-3 raise rule as usual).
  - When a (Z, L) of `ulineM` has all four rows complete, push it with the next sync; no analysis on the cluster.
- **r17 (2026-11-29):** under the user's standing approval. Replace the r16 stage `uline40` (never prepared) by `ulineJ` (4 rows, Z = −1.0, L = 48). Workstation direct coexistence put the junction at −1.05 < Z_J < −1.0, so at Z = −1.05 the M² umbrella measures uniform vs lamellar; the first-order test belongs at Z = −1.0. Everything else in r16 (scavenger config, test chain, `b15`, lock check) stands; use `ulineJ` disordered −2.588 as the scavenger test chain.
- **r16 (2026-11-29):** under the user's standing approval. Hazel **scavenger_gpu** (pilot, expected to be granted 2026-11-30): `--partition=gpu_partners --qos=scavenger_gpu`, one named GPU model per job, preemptable after 30 min with a 5 min grace, then requeued with the same job ID and the batch script re-run from line 1 (our `job.sh` resumes from the checkpoint and exits at once if the run is complete). Long jobs are not scheduled, so keep **2 h jobs with self-continuation**: new config `configs/hpc/hazel_scavenger.json` = `hazel.json` with `qos=scavenger_gpu`.
  - **First:** `sqos` to confirm access and read the per-model ceilings; submit one test chain (r17: `ulineJ` disordered −2.588) with the scavenger config; journal whether it starts, its GPU, and any preemption/requeue (check that the requeued run resumes from its checkpoint and that no duplicate chain appears).
  - **Then:** submit `ulineJ` and `b15` with the scavenger config. Rows of ACTIVE stages that are IDLE or have pended > 2 h on short_gpu may be regenerated with the scavenger config (`prepare` not rerun; re-write `job.sh` through the normal submit path) — a QOS change is an operations choice, not a physics change.
  - **Never** add `--no-requeue` (preemption would cancel instead of requeue). If a requeued job does not resume correctly, stop using scavenger and escalate.
  - If scavenger_gpu is not granted: submit `ulineJ` and `b15` with the default short_gpu config.
  - `job.sh` (regenerated by `submit` from this revision on) takes a per-chain `flock` on `slurm/chain.lock` and exits 0 if another job of the same chain holds it. Check the first scavenger logs: a line "warning: chain lock unavailable" means the filesystem does not support `flock`; journal it (the jobs still run, without the guard).
- **r15 (2026-11-29):** approved by the user. `p8_shift` comes off hold (it was superseded in r8, never cancelled for good): resume its 5 rows from their checkpoints (L24 at 194k–208k sweeps, L32 at 44k–100k). Nothing else changes. The uniform↔lamellar boundary is settled by direct coexistence (no thermodynamic integration stage will be added); `p8_mixed` stays superseded.
  - **Hazel:** `git pull`; do **not** run `prepare` for `p8_shift`; take its rows out of `ops/cancelled_rows.txt` if they are there and out of any hold list in the ops scripts; `submit --stage ... p8_shift` as in the command block; journal it.
- **r14 (2026-11-28):** approved by the user. `uline48` moves to NCShare: none of its Hazel chains had started (all pending, no GPUs free), and at L48 the 30 % round-trip gate would need millions of sweeps (~1 sweep/s on an H200). On NCShare it runs with a fixed warm-up (150k sweeps at L40, 200k at L48, min_rt 0) instead of the transport gate.
  - **Hazel:** `scancel` every `uline48` job, add the 16 rows to ops/cancelled_rows.txt, do not resubmit, keep the directories. Undo the Nice=1000 set on the other pending jobs for r13 if possible.
  - Nothing else changes; priority returns to `bline`, `bline2`, `s2_zm2_ext`, `b8`, `b13`, `uline_ext`, `b8_mixed`.

- **r13 (2026-11-28):** approved by the user. `uline` is complete (48/48) and analysed on the workstation. At L ≤ 32 the equal-weight barrier between the disordered and ordered peaks of P(|M|) shrinks with L at Z = −0.6 (1.67 → 0.21 kT from L12 to L32) but levels off at Z = −0.9 (3.7, 3.7, 3.6 kT at L20/24/32) and Z = −0.95 (4.3, 4.2, 4.1 kT), with the ordered peak fixed at |M| ≈ 0.66–0.68 and χ_max ∝ L^2.9. L ≤ 32 cannot tell a weak first-order transition (ξ > 32) from a crossover; L40/L48 can.
  - **New stage `uline48` (16 rows), ACTIVE, first priority:** `prepare --stage uline48` once, then submit it ahead of everything else.
  - Report each completed row as usual and "stage uline48 complete" at the end; analysis on the workstation (do not run `analyze_transition_order.py` on the cluster).
  - Nothing else changes.

- **r12 (2026-11-26):** approved by the user (the Hazel queue had only 23 jobs). Two new ACTIVE stages of short unbiased runs, analysed on the workstation (not on the cluster):
  - `zeffL` (17 rows): the symmetric→moat crossover runs alongside the uniform line, 0.012 above it at Z = −0.6 and < 0.005 at Z = −0.8 (workstation L=64 runs), where ξ ≈ 25. L=96/128 test whether this survives larger volume; L=64/96 at Z = −0.9/−0.95 follow it toward the end of the uniform line.
  - `ulamL` (12 rows): workstation slab runs at L=48 put the uniform↔lamellar line at Z = −1.1 in (−2.9, −2.8), Z = −1.3 in (−3.6, −3.4), below −4.0 at Z = −1.45; L=64 removes the single-box caveat.
  - Report each completed row as usual and "stage X complete" at the end; the regular `hpc_sync.py push` carries the data.
  - Nothing else changes: `uline` (G1) keeps first priority.

- **r11 (2026-11-26):** approved by the user; answers `QUESTION_bline_masses_2026-11-26.md`. `bline` Z8 L20 gives m_eq = −2.301(6) (χ_s peak −2.3125(4), not at edge), above the r10 L28/L32 masses. At Z = −2 m_eq moved down 0.024 from L18 to L30, so L28/32 is expected near −2.32 to −2.34; the pair −2.30/−2.34 brackets that, −2.40 would sit at the edge of its reach. Use the `bline` L20 analysis alone for Z8 L20 (the combined `b8`+`bline` one is unstable, m_eq bootstrap sd 0.20; keep it, but no further use).
  - **CANCEL (scancel, do not resubmit, keep dirs/checkpoints):** `bline` Zm1p1716/L28/m2m2p4_s1648 and Zm1p1716/L32/m2m2p4_s1672. Add them to ops/cancelled_rows.txt so `submit --stage bline` skips them.
  - **New stage `bline2` (2 rows), ACTIVE:** `prepare --stage bline2` once, then submit with `bline` (same priority).
  - **Unchanged:** all `bline` Z = −1.3 rows and the Z8 −2.34 rows.
  - **Analysis:** when both Z8 rows at a given L (`bline` −2.34 and `bline2` −2.30) are complete, make `cv_umbrella/combined/bline_Z8/Zm1p1716/L{28,32}` (symlinks to the two run dirs, as for `combined/b8_bline`), run `analyze_cv_umbrella.py --dir <it> --bootstrap 20 --span 0.3`, report the summary and commit the report to `hazel-ops`. Also analyze each row alone if the combined coexistence fraction is below 0.5.

- **r10 (2026-11-25):** approved by the user; answers `QUESTION_b8_L20_2026-11-25.md`. The band-CV L20 results put the symmetric→lamellar line near m² ≈ −2.34 at both Z: `b13` L20 m_eq = −2.342(3), and the `b8` L20 χ_s peak is ≈ −2.34 (edge of reach). Unbiased L48 chains at Z8 nucleate between −2.35 (1/8) and −2.45 (8/8). The r8 masses came from the old axis-shell estimate (L16 m_eq −2.65, wrong wave vector). Reweighting reaches only ~±0.07–0.09 in m² at L28/32, so most r8 L28/L32 rows cannot reach the line.
  - **New stage `bline` (8 rows), ACTIVE:** `prepare --stage bline` once, submit right after `uline`.
  - **CANCEL (scancel, do not resubmit, keep dirs/checkpoints):** `b8` Zm1p1716/L28/m2m2p55_s1228, L28/m2m2p65_s1238, L32/m2m2p58_s1232, L32/m2m2p68_s1242; `b13` Zm1p3/L28/m2m2p54_s1338, L32/m2m2p47_s1332, L32/m2m2p57_s1342. Mark them CANCELLED in the ops scripts so `submit --stage b8 b13` skips them.
  - **Keep:** `b13` Zm1p3/L28/m2m2p44_s1328 (third mass at L28); the completed L20 rows.
  - Reporting: also commit the cluster's `reports/cv_umbrella/{b8,b13,bline}/…/analysis.json` to `hazel-ops` when you run them.

- **r9 (2026-11-24):** approved by the user, after the ETA estimate of 2026-11-24 (~700 jobs left, GPU access 3–5 on average).
  - **`p9_L27` CANCELLED.** `scancel` both chains; keep checkpoints and data; drop it from `submit`. Reason: the full S(k) data show the renormalized moat closes between Z = −1.1 and −1.05, so at Z9 = −0.936 the relevant states are uniform slabs, not period-9 lamellae; `uline_ext` covers this region.
  - **`b8_mixed` trimmed to L=20.** `scancel` the two L=28 chains (if submitted); submit only with `--lmax 20` as in the commands above. Keep their directories.
  - **`zeff`, `zeff2` DONE** (analysed on the workstation); dropped from `submit`.
  - Priority otherwise unchanged: `uline`, `s2_zm2_ext`, `b8`, `b13`, `uline_ext`, then `b8_mixed` L=20.

- **r8 (2026-11-23):** approved by the user. From the S(k) analysis (local + first 93 `zeff` rows): for Z ≤ −1.17 the renormalized peak lies below the bare −Z/2 and drifts down toward the transition (Z8: 0.43–0.48 vs 0.586); for −1.1 ≤ Z ≤ −0.9 it slides to k → 0 as m² approaches the transition. `p9_mixed` s ≈ 0 states are uniform-phase slabs/domain walls. New ACTIVE stages `zeff2`, `b8`, `b13`, `uline_ext`, `b8_mixed` (band coordinates, `CVU_BAND_LO/HI`). `p8_shift`/`p8_mixed` are SUPERSEDED (keep their data). Submit order as in the table; `b8_mixed` last.
- **r7 (2026-11-22):** approved by the user. New ACTIVE stage `zeff`: 171 short unbiased runs measuring the fluctuation-renormalized dispersion (Z_eff, peak k̂²*) across Z = −2 … 0, which sets the momentum bands and box sizes of the coming modulated-phase stages.
  - `prepare --stage zeff` once, then `submit`. Priority after `s2_zm2_ext`, before `p9_L27`.
  - **Diagnostics differ from the umbrella stages:** `diagnostics.json` has `sweeps`, `collected`, `phase`, `hmc_acceptance_mean/min` (collect phase), `eps_median`; there are no swap or round-trip fields, and the §3 transport rules do not apply. HMC acceptance should be 0.7–0.9.
  - A row is complete when `complete.json` exists; `hpc_sync.py push` carries the stage like any other (sk.csv ≈ 0.5–1 MB per row).
  - When the stage completes, report it; no analysis on the cluster.

- **r6 (2026-11-22):** approved by the user.
  - **Why:** fluctuations renormalize Z, so the preferred modulation momentum is not the bare k̂² = −Z/2 that the "commensurate" Z_p and the single-shell coordinate assume. Measured in the disordered windows: k̂²* ≈ 0.88–0.91 at Z = −2 (bare 1.0), ≈ 0.41–0.46 at Z = −1.1716 (bare 0.586). At p = 8, L = 16, the low-shell-power windows hold an ordered (111) lamella on k̂² = 0.457, so the p = 8 shell coordinate mislabels the phases.
  - **HOLD `p8_shift` and `p8_mixed`:** `scancel` their chains, do not resubmit, keep all checkpoints and data. They will be replaced by band-coordinate stages (new CV kinds `band` / `mixedband`, `CVU_BAND_LO/HI`, added in this revision; existing kinds are unchanged).
  - **Checkpoints for inspection (one-off):** `python3 scripts/hpc_sync.py push --checkpoints p9_mixed s2_zm1172_prod` (about 6–60 MB per run). Record it in the journal.
  - **Unchanged:** `uline`, `s2_zm2_ext`, `p9_L27` continue. The new `cv_umbrella.jl` writes one extra header line (`band=`) and is otherwise identical for the existing kinds, so running chains may pick it up at their next continuation.

- **r5 (2026-11-22):** approved by the user. Workstation analysis (commit dc1372d):
  - **Z = −2:** first order. Barrier 1.16 / 5.18 / 11.8 / 19.3 kT at L = 12 / 18 / 24 / 30; m²_c ≈ −1.861.
  - **Z = −1.1716:** m_eq = −2.65(2) at L = 16, but below −2.70 at L = 24, so the `s2_zm1172_prod` L=32 masses miss the transition. Cancel those two rows; new stage `p8_shift` at lower masses; new stage `p8_mixed` for the uniform-vs-lamellar question at p = 8.
  - **Z = −0.9358, L = 18 (`p9_mixed`):** symmetric→uniform, m_eq = −2.449(2), barrier 5.1(2) kT, no lamellar minimum for m² ∈ [−2.2, −2.8]. New stage `p9_L27` gives the second size.
  - **Priority** (queue congestion only): table order, `uline` first (gate G1).
  - **Operator steps:** `git pull`; `scancel` the two `s2_zm1172_prod` L32 chains; `prepare` the three new stages (once); `submit`; journal it.

- **r1 (2026-11-19):** initial plan. ACTIVE: `uline`, `s2_zm1172_prod`, `s2_zm2_ext`, `p9_pilot`.
- **r4 (2026-11-21):** data exchange through research storage: run `python3 scripts/hpc_status_report.py && python3 scripts/hpc_sync.py push` at the end of every pass (HPC_AGENT.md §2). Push once right away after pulling this revision.
- **r3 (2026-11-21):** `p9_mixed` (approved on Hazel 2026-11-20) recorded as ACTIVE; `p9_pilot` rows −2.50/−2.65 superseded. The trial on the `gpu` partition (4 h jobs) for long-pole rows is approved; revert to `short_gpu` if those jobs do not start within a few hours. Validation re-check on the workstation: m_eq −1.7280(40) vs −1.7297(39), barrier 1.114(55) vs 1.261(56) (1.9σ), latent 0.0288(6) vs 0.0297(4). Passes.
- **r2 (2026-11-20):** the workstation reviewed and merged the `hazel-ops` commits up to 07a7441 (ε adaptation, device-side bias force, GPU-type list, x86-64-v3 target) into `phase-diagram-paper`; all CPU/GPU tests pass on the A6000 too. From now on, pull `phase-diagram-paper` and rebase `hazel-ops` on it. The workstation found the same frozen-HMC problem in its own L ≥ 24 runs: new LOCAL stage `lro2`; local `s2_zm2` L24/L30 resume with adaptation. No change to the ACTIVE list. The agent changed `cv_umbrella.jl` sampling code, which §4 of HPC_AGENT.md forbids; this time the change was correct and needed. Next time, stop and escalate first, and propose the change on `hazel-ops` without deploying it to production runs.
