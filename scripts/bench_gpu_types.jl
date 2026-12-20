#!/usr/bin/env julia
# Cross-GPU benchmark of the production CV-umbrella sweep (one batched HMC trajectory per
# window + neighbour swaps + sufficient statistics), for the GPU-type comparison.
#
#   BENCH_L=48 julia --project=. scripts/bench_gpu_types.jl [out.csv] [seconds_per_workload]
#
# L is a module-level constant of src/simulation.jl, so each process runs the workloads of one
# L; scripts/bench_gpu_types.sh loops over L = 32, 40, 48.
#
# Workloads are the production configurations seen in the Hazel/NCShare logs:
#   plain HMC  (stencil only):         L32 NW344 nlf57,  L48 NW632 nlf78
#   Fourier-accelerated HMC (FFTs):    L40 NW484 nlf20,  L48 NW632 nlf22   (FA = 1,-1,0.5)
# Output: one CSV row per workload with ms/sweep and Gsite-leapfrog/s = NW L^3 nlf / t.
cd(@__DIR__)

using CUDA, Printf, Random, Dates

const cpu = false
const FloatType = Float32
const λ = FloatType(4.0)
const T = FloatType(1.0)
const L = parse(Int, get(ENV, "BENCH_L", "48"))
include("../src/simulation.jl")
include("structure_factor_observables.jl")
include("../src/quadratic_cv.jl")

const OUT = length(ARGS) >= 1 ? ARGS[1] : joinpath(@__DIR__, "..", "reports", "bench_gpu",
                                                  "bench_$(gethostname())_$(Dates.format(now(), "yyyymmddTHHMM")).csv")
const SECS = length(ARGS) >= 2 ? parse(Float64, ARGS[2]) : 40.0
const WORKLOADS = [  # (L, NW, nlf, fa)
    (32, 344, 57, ""),
    (48, 632, 78, ""),
    (40, 484, 20, "1,-1,0.5"),
    (48, 632, 22, "1,-1,0.5"),
]

function bench(Lw, NW, nlf, fa)
    Random.seed!(1)
    CV = make_cv(Lw, "M2")
    centers = collect(range(0.0, 0.5; length=NW)); kappas = fill(20000.0 * (Lw / 12)^3, NW)
    batch = CuArray(FloatType.(0.3 .* randn(Lw, Lw, Lw, NW)))
    ws = make_cv_workspace(batch, fill(-2.4, NW))
    if !isempty(fa)
        c, zf, fl = parse.(Float64, split(fa, ","))
        enable_fourier_acceleration!(ws, batch; c=c, Zfa=zf, floor=fl)
    end
    ε = FloatType(isempty(fa) ? 0.018 : 0.15)
    buf = similar(batch, Lw, Lw, Lw)
    sweep() = begin
        hmc_step_cv!(batch, FloatType(-1), ε, nlf, ws, CV, centers, kappas)
        foreach(i -> swap_slices!(batch, i, i + 1, buf), 1:2:NW-1)
        sufficient_statistics_batched(batch, ws.base)
    end
    sweep(); sweep(); CUDA.synchronize()                       # compile + warm up
    n = 0; t0 = time_ns()
    while (time_ns() - t0) / 1e9 < SECS || n < 3
        sweep(); n += 1
    end
    CUDA.synchronize()
    ms = (time_ns() - t0) / n / 1e6
    mem = CUDA.used_memory() / 2^30
    batch = ws = nothing; GC.gc(); CUDA.reclaim()
    return ms, n, mem
end

dev = CUDA.name(CUDA.device())
mkpath(dirname(OUT))
newfile = !isfile(OUT)
open(OUT, "a") do io
    newfile && println(io, "device,host,date,L,windows,nlf,fa,ms_per_sweep,sweeps_per_s,Gsite_lf_per_s,n_sweeps,gpu_mem_GB")
    for (Lw, NW, nlf, fa) in WORKLOADS
        Lw == L || continue
        ms, n, mem = bench(Lw, NW, nlf, fa)
        G = NW * Lw^3 * nlf / (ms / 1e3) / 1e9
        @printf("%-45s L=%d NW=%d nlf=%d fa=%-9s %9.2f ms/sweep  %6.3f sweeps/s  %6.2f Gsite-lf/s\n",
                dev, Lw, NW, nlf, isempty(fa) ? "none" : fa, ms, 1e3 / ms, G)
        @printf(io, "%s,%s,%s,%d,%d,%d,%s,%.3f,%.4f,%.4f,%d,%.2f\n", dev, gethostname(),
                Dates.format(now(), "yyyy-mm-ddTHH:MM"), Lw, NW, nlf, isempty(fa) ? "none" : replace(fa, "," => ";"),
                ms, 1e3 / ms, G, n, mem)
        flush(io)
    end
end
println("wrote ", OUT)
