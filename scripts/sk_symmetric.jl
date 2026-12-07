#!/usr/bin/env julia
# Unbiased HMC measurement of the shell-resolved structure factor S(k̂²) in the
# symmetric phase: the fluctuation-renormalized dispersion G⁻¹(k) = 1/S(k), its peak
# k̂²*, and Z_eff.  Independent replicas run as one batch (the CV-HMC kernel of
# src/quadratic_cv.jl with zero bias, so no swaps and no umbrella).
#
# Configuration (environment):
#   SK_L, SK_Z, SK_M2            lattice and couplings
#   SK_REPS                      independent replicas (default 8)
#   SK_EPS, SK_NLF               initial HMC step / leapfrog steps (ε adapts in therm)
#   SK_THERM, SK_SAMPLES, SK_SKIP  thermalisation sweeps, samples, sweeps per sample
#   SK_BLOCK                     samples per written block (default 100)
#   SK_KMAX                      largest k̂² recorded (default 3.0)
#   SK_SEED, SK_OUT, SK_GPU, SK_RUNTIME (s, then checkpoint and exit 75)
#   SK_FA                        "c,Zfa,floor": Fourier-accelerated HMC with the mass matrix
#                                M_k = max(c + Zfa k̂² + k̂⁴, floor) (src/quadratic_cv.jl);
#                                unset = plain HMC.  SK_EPS is then in FA units (≈ 0.2-0.4).
#   SK_GCORR                     1: also record the layer correlation G(r) of the demodulated
#                                lamellar order parameter (gcorr.csv, see lamellar_gcorr below)
#   SK_SPEC                      W > 0: also record the Bragg-peak structure factor S(k0+q) in a
#                                window |dz|,|dx|,|dy| <= W around the peak (spec.csv, see
#                                bragg_window below); only replicas with an axis-aligned peak
#   SK_INIT                      random (default, small noise) | uniform | lamellar | slab |
#                                symslab (x <= L/2 disordered noise, x > L/2 lamellar)
#                                unisym  (x <= L/2 disordered noise, x > L/2 uniform)
#   SK_INIT_N                    lamellar start: n wavelengths across L, k = 2πn/L
#                                (default: nearest to the bare peak k̂² = -Z/2)
#     uniform  φ = +sqrt(-m²/λ);  lamellar  φ = A cos(kx), A² = 4|m² + Zk̂² + k̂⁴|/(3λ)
#     slab     x < L/2 uniform, x ≥ L/2 lamellar: odd replicas modulated along x (layers
#              parallel to the interfaces), even replicas along y (layers perpendicular).
#              Direct-coexistence test: the phase with lower free energy invades the box.
#
# Output in SK_OUT:
#   sk.csv     block,replica,q,deg,S       S = <|φ_k|²>/V averaged over the shell and block
#   obs.csv    sample,replica,M2,Q,P_max,q_max   per sample; P_max = largest shell power
#   gcorr.csv  block,replica,n0x,n0y,n0z,axis,r,G,Gabs,A2   (SK_GCORR=1) block means of
#              G(r ê_axis) = Re<ψ*(x)ψ(x+r ê_axis)>/<|ψ|²>, ψ = 2 e^{-ik0·x}(band-passed φ near k0),
#              k0 = 2π n0/L the Bragg peak of the sample (n0 at the block end); A2 = <|ψ|²>
#   spec.csv   block,replica,n0,nsamp,dz,p1,p2,S   (SK_SPEC=W) block means of S(k0+q) = |φ̃_{k0+q}|²/V,
#              q = 2π(dz ê_a + dx ê_b + dy ê_c)/L with ê_a the peak axis, folded over ±dx, ±dy,
#              dx↔dy (p1 = min(|dx|,|dy|) ≤ p2 = max); n0 = |peak index| at the block end, nsamp = samples
#              of the block with an axis-aligned peak (rows with nsamp = 0 carry S = 0)
#              Σ_shell|φ_k|²/V² for 0 < k̂² ≤ KMAX (an ordering detector), q_max its k̂²
#   checkpoint.jld2, diagnostics.json, complete.json

cd(@__DIR__)
using JLD2
using Printf
using Random
using Statistics

env(k, d=nothing) = haskey(ENV, k) ? ENV[k] : (d === nothing ? error("missing $k") : d)
truthy(x) = lowercase(x) in ("1", "true", "yes")

const L = parse(Int, env("SK_L"))
const cpu = !truthy(env("SK_GPU", "false"))
const FloatType = cpu ? Float64 : Float32
const λ = FloatType(4.0)
const T = FloatType(1.0)
const Z = FloatType(parse(Float64, env("SK_Z")))
const ε = FloatType(parse(Float64, env("SK_EPS")))
const n_lf = parse(Int, env("SK_NLF"))

include("../src/simulation.jl")
include("structure_factor_observables.jl")
include("../src/quadratic_cv.jl")
using FFTW
!cpu && using CUDA.CUFFT

const M2_VALUE = parse(Float64, env("SK_M2"))
const NR = parse(Int, env("SK_REPS", "8"))
const THERM = parse(Int, env("SK_THERM", "20000"))
const SAMPLES = parse(Int, env("SK_SAMPLES", "4000"))
const SKIP = parse(Int, env("SK_SKIP", "5"))
const BLOCK = parse(Int, env("SK_BLOCK", "100"))
const KMAX = parse(Float64, env("SK_KMAX", "3.0"))
const SEED = parse(Int, env("SK_SEED", "1"))
const OUT = abspath(env("SK_OUT"))
const RUNTIME = parse(Float64, env("SK_RUNTIME", env("CVU_RUNTIME", "1e12")))   # CVU_RUNTIME: Slurm backend
const ACC_TARGET, ADAPT_EVERY = 0.8, 50
const EPS_MIN, EPS_MAX = Float64(ε) / 50, 1.5 * Float64(ε)
const TAU = Float64(ε) * n_lf
const INIT = env("SK_INIT", "random")
const INIT_N = parse(Int, env("SK_INIT_N", "0"))
const FA = env("SK_FA", "")
const GCORR = env("SK_GCORR", "0") == "1"
const SPECW = parse(Int, env("SK_SPEC", "0"))
INIT in ("random", "uniform", "lamellar", "slab", "symslab", "unisym") || error("SK_INIT must be random|uniform|lamellar|slab|symslab|unisym")
SAMPLES % BLOCK == 0 || error("SK_SAMPLES must be a multiple of SK_BLOCK")

mkpath(OUT)
const CKPT, SKF, OBSF = joinpath(OUT, "checkpoint.jld2"), joinpath(OUT, "sk.csv"), joinpath(OUT, "obs.csv")
const DIAG, DONE = joinpath(OUT, "diagnostics.json"), joinpath(OUT, "complete.json")
const GCF = joinpath(OUT, "gcorr.csv")
const SPF = joinpath(OUT, "spec.csv")
const NPAIR = (SPECW + 1) * (SPECW + 2) ÷ 2
const PAIRS = [(p1, p2) for p2 in 0:SPECW for p1 in 0:p2]

# Shell map for 0 ≤ k̂² ≤ KMAX: linear site indices and their shell number.
function shell_map()
    s = [4sinpi(n / L)^2 for n in 0:L-1]
    keyed = Dict{Float64,Vector{Int}}()
    lin = LinearIndices((L, L, L))
    for I in CartesianIndices((L, L, L))
        q = round(s[I[1]] + s[I[2]] + s[I[3]]; digits=10)
        q <= KMAX + 1e-9 && push!(get!(keyed, q, Int[]), lin[I])
    end
    qs = sort!(collect(keys(keyed)))
    idx = Int[]; sid = Int[]
    for (j, q) in enumerate(qs)
        append!(idx, keyed[q]); append!(sid, fill(j, length(keyed[q])))
    end
    return qs, [length(keyed[q]) for q in qs], idx, sid
end
const QS, DEG, IDX, SID = shell_map()
const NS = length(QS)
const IDX_DEV = cpu ? IDX : CuArray(IDX)

"""Per replica: shell sums Σ_shell |φ_k|²/V (length NS × NR)."""
function shell_sums(batch)
    V = L^3
    F = cpu ? fft(batch, (1, 2, 3)) : CUFFT.fft(batch, (1, 2, 3))
    flat = reshape(abs2.(F), V, NR)
    sub = Array(flat[IDX_DEV, :]) ./ V          # |φ_k|²/V = S(k) sample
    out = zeros(Float64, NS, NR)
    @inbounds for r in 1:NR, i in eachindex(SID)
        out[SID[i], r] += sub[i, r]
    end
    return out
end

# Layer correlation of the demodulated lamellar order parameter, one replica (scripts/
# lamellar_correlation.jl does the same offline): Gaussian band pass of width σ = |k0|/2
# around the Bragg peak k0, ψ(x) = 2 e^{-ik0·x} bp(x), G(r) = <ψ*(x)ψ(x+r)>/<|ψ|²> along
# the three lattice axes, r = 0..L/2.
const KN = FloatType[2π * (n <= L ÷ 2 ? n : n - L) / L for n in 0:L-1]
const XN = FloatType.(collect(0:L-1))
function lamellar_gcorr(F)                  # F: fft of one replica (L×L×L, complex, device)
    P = abs2.(F)
    P[1:1, 1:1, 1:1] .= 0
    I0 = Tuple(argmax(P))
    n0 = [i - 1 <= L ÷ 2 ? i - 1 : i - 1 - L for i in I0]
    k0 = FloatType.(2π .* n0 ./ L)
    σ2 = 2 * (sum(abs2, k0) / 4)
    T = cpu ? Array : CuArray
    kx, ky, kz = T(reshape(KN, L, 1, 1)), T(reshape(KN, 1, L, 1)), T(reshape(KN, 1, 1, L))
    W = exp.(-((kx .- k0[1]) .^ 2 .+ (ky .- k0[2]) .^ 2 .+ (kz .- k0[3]) .^ 2) ./ σ2)
    bp = cpu ? ifft(F .* W) : CUFFT.ifft(F .* W)
    x, y, z = T(reshape(XN, L, 1, 1)), T(reshape(XN, 1, L, 1)), T(reshape(XN, 1, 1, L))
    ψ = 2 .* bp .* cis.(-(k0[1] .* x .+ k0[2] .* y .+ k0[3] .* z))
    A2 = sum(abs2, ψ) / L^3
    Fψ = cpu ? fft(ψ) : CUFFT.fft(ψ)
    G = (cpu ? ifft(abs2.(Fψ)) : CUFFT.ifft(abs2.(Fψ))) ./ (L^3 * A2)
    h = L ÷ 2 + 1
    lines = Array(hcat(G[1:h, 1, 1], G[1, 1:h, 1], G[1, 1, 1:h]))   # (r+1, axis)
    return n0, A2, lines
end

# Bragg-peak window, one replica: peak n0 (largest |φ̃_k|², k ≠ 0); if it lies on a lattice axis a,
# return the folded window S(k0+q) (2W+1 × NPAIR, dz along +n0) and |n0|, else nothing.
function bragg_window(F)
    P = abs2.(F)
    P[1:1, 1:1, 1:1] .= 0
    I0 = Tuple(argmax(P))
    n0 = [i - 1 <= L ÷ 2 ? i - 1 : i - 1 - L for i in I0]
    count(!=(0), n0) == 1 || return nothing
    a = findfirst(!=(0), n0); sg = sign(n0[a]); p = abs(n0[a])
    o = [d for d in 1:3 if d != a]
    W = SPECW
    lin = LinearIndices((L, L, L))
    idx = Vector{Int}(undef, (2W + 1)^3); key = similar(idx); k = 0
    for dz in -W:W, dx in -W:W, dy in -W:W
        v = zeros(Int, 3); v[a] = sg * (p + dz); v[o[1]] = dx; v[o[2]] = dy
        k += 1
        idx[k] = lin[mod(v[1], L) + 1, mod(v[2], L) + 1, mod(v[3], L) + 1]
        p1, p2 = minmax(abs(dx), abs(dy))
        key[k] = (dz + W) * NPAIR + findfirst(==((p1, p2)), PAIRS)
    end
    vals = Array(P[cpu ? idx : CuArray(idx)])        # P(k0) was not zeroed (k0 ≠ 0)
    acc = zeros(Float64, (2W + 1) * NPAIR); cnt = zeros(Int, length(acc))
    @inbounds for i in eachindex(idx)
        acc[key[i]] += vals[i]; cnt[key[i]] += 1
    end
    return acc ./ (cnt .* L^3), p
end

function initial_fields(rng)
    host = 0.05 .* randn(rng, L, L, L, NR)
    INIT == "random" && return host
    z, m2 = Float64(Z), M2_VALUE
    n = INIT_N > 0 ? INIT_N : max(1, round(Int, L * 2asin(sqrt(clamp(-z / 8, 0, 1))) / 2π))
    k = 2π * n / L
    q = 4sin(k / 2)^2
    A = sqrt(max(-4 * (m2 + z * q + q^2) / (3 * Float64(λ)), 0.09))
    u = sqrt(max(-m2 / Float64(λ), 0.09))
    @printf("init %s: u=%.4f  lamellar n=%d khat2=%.4f A=%.4f\n", INIT, u, n, q, A)
    for r in 1:NR, x in 1:L, y in 1:L
        if INIT in ("symslab", "unisym") && x <= L ÷ 2
            continue                                   # disordered half: noise only
        elseif INIT == "unisym"
            host[x, y, :, r] .+= u                     # uniform half
        elseif INIT == "uniform" || (INIT == "slab" && x <= L ÷ 2)
            host[x, y, :, r] .+= u
        else
            c = (INIT in ("slab", "symslab") && iseven(r)) ? y : x
            host[x, y, :, r] .+= A * cos(k * (c - 1))
        end
    end
    return host
end

function main()
    t0 = time()
    isfile(DONE) && (println("already complete"); return 0)
    rng = MersenneTwister(SEED)
    Random.seed!(SEED); !cpu && CUDA.seed!(SEED)
    cv = make_cv(L, "M2")
    centers, kappas = zeros(NR), zeros(NR)          # zero bias: plain HMC per replica
    if isfile(CKPT)
        d = load(CKPT)
        d["m2"] == M2_VALUE && d["L"] == L && d["Z"] == Float64(Z) || error("checkpoint parameter mismatch")
        get(d, "fa", "") == FA || error("checkpoint sampler mismatch (SK_FA)")
        batch = cpu ? FloatType.(d["fields"]) : CuArray(FloatType.(d["fields"]))
        sweeps, collected, phase = d["sweeps"], d["collected"], d["phase"]
        eps, nlf, acc_all, att_all = Float64.(d["eps"]), d["nlf"], d["acc"], d["att"]
    else
        host = initial_fields(rng)
        batch = cpu ? FloatType.(host) : CuArray(FloatType.(host))
        sweeps, collected, phase = 0, 0, "therm"
        eps, nlf, acc_all, att_all = fill(Float64(ε), NR), n_lf, zeros(Int, NR), 0
    end
    rng = MersenneTwister(hash((SEED, sweeps, collected)))
    !cpu && CUDA.seed!(rand(rng, UInt32))
    ws = make_cv_workspace(batch, fill(M2_VALUE, NR))
    if !isempty(FA)
        c, zf, fl = parse.(Float64, split(FA, ","))
        enable_fourier_acceleration!(ws, batch; c=c, Zfa=zf, floor=fl)
        println("Fourier acceleration: ", ws.fa.label)
    end
    save(ph) = (jldsave(CKPT * ".tmp", true; fields=Array(batch), sweeps=sweeps, collected=collected,
                        phase=ph, eps=eps, nlf=nlf, acc=acc_all, att=att_all, m2=M2_VALUE, L=L,
                        Z=Float64(Z), seed=SEED, fa=FA);
                mv(CKPT * ".tmp", CKPT; force=true))
    diag() = Dict("sweeps" => sweeps, "collected" => collected, "phase" => phase, "L" => L,
                  "Z" => Float64(Z), "m2" => M2_VALUE, "replicas" => NR, "init" => INIT, "init_n" => INIT_N,
                  "hmc_acceptance_mean" => mean(acc_all) / max(att_all, 1),
                  "hmc_acceptance_min" => minimum(acc_all) / max(att_all, 1),
                  "eps_median" => median(eps), "n_lf" => nlf, "elapsed_s" => time() - t0,
                  "fa" => isempty(FA) ? "none" : FA)
    function write_json(path, d)
        open(path * ".tmp", "w") do io
            println(io, "{", join(("\"$k\": " * (v isa AbstractString ? "\"$v\"" : string(v)) for (k, v) in d), ", "), "}")
        end
        mv(path * ".tmp", path; force=true)
    end
    blk_acc, blk_att = zeros(Int, NR), 0
    while phase == "therm"
        acc, _ = hmc_step_cv!(batch, Z, eps, nlf, ws, cv, centers, kappas; rng=rng)
        sweeps += 1; blk_acc .+= acc; blk_att += 1
        if blk_att >= ADAPT_EVERY
            eps .= clamp.(eps .* exp.(blk_acc ./ blk_att .- ACC_TARGET), EPS_MIN, EPS_MAX)
            nlf = clamp(round(Int, TAU / median(eps)), 1, 8 * n_lf)
            blk_acc .= 0; blk_att = 0
        end
        if sweeps % 1000 == 0
            save("therm"); write_json(DIAG, diag())
            @printf("therm %d eps=%.4g nlf=%d\n", sweeps, median(eps), nlf)
            time() - t0 > RUNTIME && return 75
        end
        if sweeps >= THERM
            phase = "collect"
            for f in (SKF, OBSF); isfile(f) && rm(f); end
            open(io -> println(io, "# L=$L Z=$(Float64(Z)) m2=$M2_VALUE replicas=$NR kmax=$KMAX\nblock,replica,q,deg,S"), SKF, "w")
            open(io -> println(io, "# L=$L Z=$(Float64(Z)) m2=$M2_VALUE\nsample,replica,M2,Q,P_max,q_max"), OBSF, "w")
            GCORR && open(io -> println(io, "# L=$L Z=$(Float64(Z)) m2=$M2_VALUE\nblock,replica,n0x,n0y,n0z,axis,r,G,Gabs,A2"), GCF, "w")
            SPECW > 0 && open(io -> println(io, "# L=$L Z=$(Float64(Z)) m2=$M2_VALUE W=$SPECW\nblock,replica,n0,nsamp,dz,p1,p2,S"), SPF, "w")
            save("collect")
        end
    end
    # Truncate rows written after the last checkpoint (checkpoints sit at block ends).
    trunc = [(SKF, (collected ÷ BLOCK) * NR * NS), (OBSF, collected * NR)]
    GCORR && push!(trunc, (GCF, (collected ÷ BLOCK) * NR * 3 * (L ÷ 2 + 1)))
    SPECW > 0 && push!(trunc, (SPF, (collected ÷ BLOCK) * NR * (2SPECW + 1) * NPAIR))
    for (f, rows) in trunc
        lines = readlines(f)
        keep = 2 + rows
        length(lines) != keep && open(fh -> foreach(l -> println(fh, l), lines[1:min(keep, end)]), f, "w")
    end
    acc_all .= 0; att_all = 0
    sk, obs = open(SKF, "a"), open(OBSF, "a")
    blocksum = zeros(Float64, NS, NR)
    gsum = zeros(ComplexF64, L ÷ 2 + 1, 3, NR); a2sum = zeros(NR); n0last = [zeros(Int, 3) for _ in 1:NR]
    ssum = zeros(Float64, (2SPECW + 1) * NPAIR, NR); scnt = zeros(Int, NR); splast = zeros(Int, NR)
    try
        while collected < SAMPLES
            for _ in 1:SKIP
                acc, _ = hmc_step_cv!(batch, Z, eps, nlf, ws, cv, centers, kappas; rng=rng)
                sweeps += 1; acc_all .+= acc; att_all += 1
            end
            collected += 1
            ss = shell_sums(batch)
            blocksum .+= ss
            if GCORR || SPECW > 0
                Fb = cpu ? fft(batch, (1, 2, 3)) : CUFFT.fft(batch, (1, 2, 3))
                for r in 1:NR
                    Fr = Fb[:, :, :, r]
                    if GCORR
                        n0, A2, lines = lamellar_gcorr(Fr)
                        gsum[:, :, r] .+= lines; a2sum[r] += A2; n0last[r] = n0
                    end
                    if SPECW > 0
                        w = bragg_window(Fr)
                        w === nothing || (ssum[:, r] .+= w[1]; scnt[r] += 1; splast[r] = w[2])
                    end
                end
            end
            V = L^3
            Qv = vec(Array(sum(abs2.(batch); dims=(1, 2, 3)))) ./ V
            for r in 1:NR
                P = ss[:, r] ./ V                         # shell power Σ|φ_k|²/V²
                j = argmax(view(P, 2:NS)) + 1
                @printf(obs, "%d,%d,%.8g,%.8g,%.8g,%.10g\n", collected, r, P[1], Qv[r], P[j], QS[j])
            end
            if collected % BLOCK == 0
                b = collected ÷ BLOCK
                for r in 1:NR, j in 1:NS
                    @printf(sk, "%d,%d,%.10g,%d,%.8g\n", b, r, QS[j], DEG[j], blocksum[j, r] / (BLOCK * DEG[j]))
                end
                blocksum .= 0
                if GCORR
                    open(GCF, "a") do g
                        for r in 1:NR, ax in 1:3, i in 1:L÷2+1
                            v = gsum[i, ax, r] / BLOCK
                            @printf(g, "%d,%d,%d,%d,%d,%d,%d,%.7g,%.7g,%.7g\n", b, r, n0last[r]..., ax, i - 1,
                                    real(v), abs(v), a2sum[r] / BLOCK)
                        end
                    end
                    gsum .= 0; a2sum .= 0
                end
                if SPECW > 0
                    open(SPF, "a") do g
                        for r in 1:NR, dzi in 0:2SPECW, (j, (p1, p2)) in enumerate(PAIRS)
                            @printf(g, "%d,%d,%d,%d,%d,%d,%d,%.7g\n", b, r, splast[r], scnt[r], dzi - SPECW, p1, p2,
                                    scnt[r] > 0 ? ssum[dzi * NPAIR + j, r] / scnt[r] : 0.0)
                        end
                    end
                    ssum .= 0; scnt .= 0
                end
                flush(sk); flush(obs)
                save("collect"); write_json(DIAG, diag())
                @printf("collect %d/%d acc=%.3f\n", collected, SAMPLES, mean(acc_all) / att_all)
                time() - t0 > RUNTIME && collected < SAMPLES && return 75
            end
        end
    finally
        close(sk); close(obs)
    end
    write_json(DIAG, diag()); write_json(DONE, diag())
    println("complete")
    return 0
end

exit(main())
