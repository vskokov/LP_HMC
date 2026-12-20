#!/bin/bash
# Submit the cross-GPU benchmark on Hazel, one short_gpu job per GPU type (run plan r33).
#   bash scripts/bench_gpu_types_hazel.sh l40s h100 h200 rtx_6000_pro [a100 ...]
# Needs: $LP_HMC_RUNS; the Dynamics snapshot unpacked at $LP_HMC_RUNS/bench_gpu/Dynamics
# (see HPC_RUNPLAN r33). Results: $LP_HMC_RUNS/bench_gpu/*.csv, logs bench_gpu/slurm/.
set -eu
cd "$(dirname "$0")/.."
REPO=$(pwd); B=$LP_HMC_RUNS/bench_gpu; mkdir -p "$B/slurm"
DEPOT=/usr/local/usrapps/${GROUP:-$(id -gn)}/$USER/julia_depot
for t in "$@"; do
  sbatch --job-name=bench_$t --partition=gpu_partners --qos=short_gpu --gres=gpu:$t:1 \
    --time=01:00:00 --mem=32G --cpus-per-task=2 --output="$B/slurm/%j_$t.out" \
    --wrap="module load julia/1.12.6; export JULIA_DEPOT_PATH=$DEPOT JULIA_CPU_TARGET=x86-64-v3; \
            OUT_DIR=$B DYN_DIR=$B/Dynamics JULIA=julia bash $REPO/scripts/bench_gpu_types.sh"
done
