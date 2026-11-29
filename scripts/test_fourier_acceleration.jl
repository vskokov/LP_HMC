#!/usr/bin/env julia
# Tests for Fourier-accelerated HMC in src/quadratic_cv.jl (no ArgParse; L=6, Float64).
#   julia --project=. scripts/test_fourier_acceleration.jl            (CPU)
#   FA_GPU=true julia --project=. scripts/test_fourier_acceleration.jl  (GPU, Float64)
#
# 1. M_k ≡ 1 reproduces the plain HMC trajectory (same random numbers).
# 2. |ΔH| scales as ε² at fixed trajectory length.
# 3. Reversibility of the FA leapfrog (forward, flip π, backward).
# 4. Exactness: long FA and plain chains (with an umbrella bias) agree on ⟨M²⟩, ⟨Q/V⟩.

cd(@__DIR__)
using Printf
using Random
using Statistics

const L = 6
const FloatType = Float64
const cpu = !(lowercase(get(ENV, "FA_GPU", "false")) in ("1", "true", "yes"))
const λ = FloatType(4.0)
const T = FloatType(1.0)
const Z = FloatType(-0.8)

include("../src/simulation.jl")
include("structure_factor_observables.jl")
include("../src/quadratic_cv.jl")
cpu || using CUDA

failures = 0
function check(name, ok, detail)
    global failures
    @printf("%-4s  %-44s %s\n", ok ? "PASS" : "FAIL", name, detail)
    ok || (failures += 1)
end
dev(x) = cpu ? x : CuArray(x)
host(x) = Array(x)

const NR = 4
m2 = -1.9
masses = fill(m2, NR)
cv = make_cv(L, "M2")
centers = fill(0.02, NR)
kappas = fill(200.0, NR)
init() = dev(0.2 .* randn(MersenneTwister(3), L, L, L, NR))

# 1. identity mass matrix == plain HMC
b1, b2 = init(), init()
w1 = make_cv_workspace(b1, masses)
w2 = make_cv_workspace(b2, masses)
enable_fourier_acceleration!(w2, b2, ones(L, L, L))
Random.seed!(11); cpu || CUDA.seed!(11)
a1, d1 = hmc_step_cv!(b1, Z, 0.05, 10, w1, cv, centers, kappas; rng=MersenneTwister(5))
Random.seed!(11); cpu || CUDA.seed!(11)
a2, d2 = hmc_step_cv!(b2, Z, 0.05, 10, w2, cv, centers, kappas; rng=MersenneTwister(5))
dmax = maximum(abs.(host(b1) .- host(b2)))
check("M=1 reproduces plain HMC (fields)", dmax < 1e-10 && a1 == a2, @sprintf("max|Δφ|=%.1e", dmax))
check("M=1 reproduces plain HMC (ΔH)", maximum(abs.(d1 .- d2)) < 1e-8, @sprintf("max|ΔΔH|=%.1e", maximum(abs.(d1 .- d2))))

# Manual FA leapfrog (for the ΔH and reversibility tests).
function fa_traj!(ϕ, π, ws, e, n)
    fa = ws.fa; F = ws.force
    cv_force!(F, ϕ, ws, Z, cv, centers, kappas); π .+= (e / 2) .* F
    for i in 1:n
        _fourier_apply!(fa.tmp, π, fa.Minv, fa); ϕ .+= e .* fa.tmp
        cv_force!(F, ϕ, ws, Z, cv, centers, kappas)
        π .+= (i == n ? e / 2 : e) .* F
    end
end
function fa_H(ϕ, π, ws)
    H, _ = cv_hamiltonians(ϕ, zero(π), ws, Z, cv, centers, kappas)
    return H .+ _fa_kinetic(π, ws.fa)
end

b = init()
ws = make_cv_workspace(b, masses)
enable_fourier_acceleration!(ws, b; c=1.0, Zfa=Float64(Z), floor=0.5)
# 2. ΔH ∝ ε²
function dH(e, n)
    ϕ = copy(b)
    π = dev(randn(MersenneTwister(9), L, L, L, NR))
    _fourier_apply!(π, copy(π), ws.fa.sqrtM, ws.fa)
    H0 = fa_H(ϕ, π, ws)
    fa_traj!(ϕ, π, ws, e, n)
    return maximum(abs.(fa_H(ϕ, π, ws) .- H0))
end
r = dH(0.1, 10) / dH(0.05, 20)
check("ΔH scales as ε² (ratio ≈ 4)", 3.0 < r < 5.0, @sprintf("ratio=%.2f", r))
# 3. reversibility
ϕ = copy(b); π = dev(randn(MersenneTwister(4), L, L, L, NR))
ϕ0 = copy(ϕ)
fa_traj!(ϕ, π, ws, 0.1, 20); π .*= -1; fa_traj!(ϕ, π, ws, 0.1, 20)
rv = maximum(abs.(host(ϕ) .- host(ϕ0)))
check("FA leapfrog reversible", rv < 1e-9, @sprintf("max|Δφ|=%.1e", rv))

# 4. exactness: FA vs plain chains, same bias, compare ⟨M²⟩ and ⟨Q/V⟩
function chain(fa::Bool, ntraj, seed)
    Random.seed!(seed); cpu || CUDA.seed!(seed)
    bb = init()
    w = make_cv_workspace(bb, masses)
    fa && enable_fourier_acceleration!(w, bb; c=1.0, Zfa=Float64(Z), floor=0.5)
    e, n = fa ? (0.25, 6) : (0.05, 12)
    rng = MersenneTwister(seed)
    M2s, Qs, acc = Float64[], Float64[], 0
    for t in 1:ntraj
        a, _ = hmc_step_cv!(bb, Z, e, n, w, cv, centers, kappas; rng=rng)
        acc += count(a)
        t > ntraj ÷ 10 || continue
        hb = host(bb)
        for r in 1:NR
            push!(M2s, mean(hb[:, :, :, r])^2); push!(Qs, mean(abs2, hb[:, :, :, r]))
        end
    end
    return M2s, Qs, acc / (ntraj * NR)
end
function blockerr(x; nb=40)
    n = length(x) ÷ nb
    bm = [mean(x[(i - 1) * n + 1:i * n]) for i in 1:nb]
    return std(bm) / sqrt(nb)
end
N = parse(Int, get(ENV, "FA_NTRAJ", "20000"))
Mp, Qp, ap = chain(false, N, 21)
Mf, Qf, af = chain(true, N, 22)
for (name, x, y) in (("⟨M²⟩", Mp, Mf), ("⟨Q/V⟩", Qp, Qf))
    z = (mean(x) - mean(y)) / hypot(blockerr(x), blockerr(y))
    check("FA == plain: $name", abs(z) < 4, @sprintf("plain %.5f  FA %.5f  z=%.2f", mean(x), mean(y), z))
end
@printf("acceptance: plain %.3f (ε=0.05, n=12)   FA %.3f (ε=0.25, n=6)\n", ap, af)

println(failures == 0 ? "ALL PASS" : "$failures FAILURE(S)")
exit(failures == 0 ? 0 : 1)
