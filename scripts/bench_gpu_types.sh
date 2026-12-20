#!/bin/bash
# Cross-GPU benchmark job (2026-12-20): LP_HMC production sweep (scripts/bench_gpu_types.jl,
# L = 32, 40, 48) and, if DYN_DIR points at a Dynamics checkout, the Dynamics engine benchmark.
#   Env: OUT_DIR (results dir), DYN_DIR (optional), JULIA (default julia), SECS (default 40).
# Writes $OUT_DIR/lp_hmc_<gpu>_<host>_<jobid>.csv and dyn_<gpu>_<host>_<jobid>.csv.
set -u
cd "$(dirname "$0")/.."
J=${JULIA:-julia}; SECS=${SECS:-40}; ID=${SLURM_JOB_ID:-local$$}
GPU=$(nvidia-smi --query-gpu=name --format=csv,noheader | head -1 | tr ' ' '_' )
mkdir -p "$OUT_DIR"
nvidia-smi --query-gpu=name,clocks.max.sm,memory.total,power.limit --format=csv
echo "host=$(hostname) job=$ID start=$(date -Is) gpu=$GPU"
OUT=$OUT_DIR/lp_hmc_${GPU}_$(hostname -s)_${ID}.csv
for L in 32 40 48; do
  BENCH_L=$L $J --project=. scripts/bench_gpu_types.jl "$OUT" "$SECS"
done
if [ -n "${DYN_DIR:-}" ] && [ -d "$DYN_DIR" ]; then
  (cd "$DYN_DIR" && $J --project=. bench/bench_engines.jl --seconds 2 \
     --L 16,24,32,48,64,96,128,192 --B 1,4,16,64 \
     --out "$OUT_DIR/dyn_${GPU}_$(hostname -s)_${ID}.csv")
fi
echo "done $(date -Is)"
