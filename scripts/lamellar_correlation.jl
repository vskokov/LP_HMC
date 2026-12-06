# Static correlations of lamellar configurations (final fields stored in checkpoints).
#
#   julia --project=. scripts/lamellar_correlation.jl OUT.csv ckpt1.jld2 [ckpt2.jld2 ...]
#
# For each replica: locate the Bragg peak k0 (largest |φ̃_k|², k ≠ 0, k0 and -k0 identified),
# demodulate ψ(x) = 2 Σ_{|k-k0|<σ} φ̃_k e^{i(k-k0)·x}/V (Gaussian window, σ = |k0|/2), i.e. the
# complex layer order parameter ψ = A e^{-i k0·u}.  Then
#   G(r) = <ψ*(x) ψ(x+r)> / <|ψ|²>         (QLRO: |G| ~ r_⊥^{-2η} in plane, r_∥^{-η} along k0)
#   C(r) = <φ(x) φ(x+r)> / <φ²>            (plain field correlation)
# along the lattice axes.  Lattice axis closest to k0 = "normal", the other two = "plane".
# Replicas with no clear peak (peak power < 20 × median shell power) are skipped.
# Output rows: file,L,replica,k0x,k0y,k0z,A2,dir,r,G,C
using JLD2, FFTW, Statistics, Printf

function field_of(path)
    f = jldopen(path); ϕ = nothing
    for k in keys(f)
        v = f[k]; (v isa AbstractArray && ndims(v) == 4) && (ϕ = Array(v))
    end
    close(f); ϕ
end

wrapk(n, L) = n <= L ÷ 2 ? n : n - L

function analyze(x::Array{Float64,3})
    L = size(x, 1); V = L^3
    φk = fft(x)
    P = abs2.(φk); P[1, 1, 1] = 0
    I0 = argmax(P)
    n0 = [wrapk(i - 1, L) for i in Tuple(I0)]
    P[I0] < 20 * median(P) && return nothing
    k0 = 2π .* n0 ./ L
    σ = norm3(k0) / 2
    W = zeros(Float64, L, L, L)
    for I in CartesianIndices(W)
        n = [wrapk(i - 1, L) for i in Tuple(I)]
        dk = 2π .* (n .- n0) ./ L
        W[I] = exp(-sum(abs2, dk) / (2σ^2))
    end
    # ψ(x) = 2 e^{-ik0·x} × (band-passed φ around +k0)
    bp = ifft(φk .* W)
    ψ = similar(bp)
    for I in CartesianIndices(ψ)
        r = Tuple(I) .- 1
        ψ[I] = 2 * bp[I] * cis(-sum(k0 .* r))
    end
    Gk = ifft(abs2.(fft(ψ))) ./ V          # <ψ*(x)ψ(x+r)>
    Ck = real.(ifft(abs2.(φk))) ./ V        # <φ(x)φ(x+r)>
    A2 = mean(abs2, ψ)
    a = argmax(abs.(n0))
    rows = Tuple{String,Int,Float64,Float64}[]
    for d in 1:3, r in 0:L÷2
        idx = [1, 1, 1]; idx[d] = r + 1
        push!(rows, (d == a ? "normal" : "plane", r, real(Gk[idx...] / A2) , Ck[idx...] / Ck[1, 1, 1]))
        d != a && push!(rows, (d == a ? "normal" : "plane_abs", r, abs(Gk[idx...] / A2), NaN))
    end
    (n0, A2, rows)
end
norm3(v) = sqrt(sum(abs2, v))

function main()
    out = ARGS[1]
    open(out, "w") do io
        println(io, "file,L,replica,k0x,k0y,k0z,A2,dir,r,G,C")
        for path in ARGS[2:end]
            ϕ = field_of(path); ϕ === nothing && continue
            L = size(ϕ, 1)
            for rep in 1:size(ϕ, 4)
                res = analyze(Float64.(ϕ[:, :, :, rep]))
                res === nothing && continue
                n0, A2, rows = res
                for (d, r, G, C) in rows
                    @printf(io, "%s,%d,%d,%d,%d,%d,%.6f,%s,%d,%.6e,%.6e\n", path, L, rep, n0..., A2, d, r, G, C)
                end
                @printf("%s rep %d L=%d k0=2π%s/L A²=%.4f\n", path, rep, L, string(n0), A2)
            end
        end
    end
end
main()
