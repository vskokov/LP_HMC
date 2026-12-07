# Structure factor around the Bragg peak of lamellar configurations (final fields in checkpoints).
#
#   julia --project=. scripts/lamellar_spectrum.jl OUT.csv W ckpt1.jld2 [ckpt2.jld2 ...]
#
# For each replica: Bragg peak k0 = 2π n0/L (largest |φ̃_k|², k ≠ 0).  Only axis-aligned peaks
# (n0 along one lattice axis) are kept.  For the window q = 2π (dz, dx, dy)/L with |d| ≤ W
# (dz along k0, dx, dy the two in-plane axes) record
#   S(k0+q) = (|φ̃_{k0+q}|² + |φ̃_{-k0-q}|²)/(2V).
# Phase-mode theory: S(k0+q) = (A² q*²/4)/(B q̂z² + c q̂⊥² + K q̂⊥⁴) for small q (T = 1).
# Output rows: file,L,replica,n0,dz,dx,dy,S
using JLD2, FFTW, Printf

function field_of(path)
    f = jldopen(path); ϕ = nothing
    for k in keys(f)
        v = f[k]; (v isa AbstractArray && ndims(v) == 4) && (ϕ = Array(v))
    end
    close(f); ϕ
end
wrapk(n, L) = n <= L ÷ 2 ? n : n - L
idx(n, L) = mod(n, L) + 1

function main()
    out = ARGS[1]; W = parse(Int, ARGS[2])
    open(out, "w") do io
        println(io, "file,L,replica,n0,dz,dx,dy,S")
        for path in ARGS[3:end]
            ϕ = field_of(path); ϕ === nothing && continue
            L = size(ϕ, 1); V = L^3
            for rep in 1:size(ϕ, 4)
                φk = fft(Float64.(ϕ[:, :, :, rep]))
                P = abs2.(φk); P[1, 1, 1] = 0
                n0 = [wrapk(i - 1, L) for i in Tuple(argmax(P))]
                count(!=(0), n0) == 1 || (println("skip off-axis ", path, " ", rep, " ", n0); continue)
                a = findfirst(!=(0), n0); s = sign(n0[a]); p = abs(n0[a])
                o = [d for d in 1:3 if d != a]
                for dz in -W:W, dx in -W:W, dy in -W:W
                    v = zeros(Int, 3); v[a] = s * (p + dz); v[o[1]] = dx; v[o[2]] = dy
                    Sp = abs2(φk[idx(v[1], L), idx(v[2], L), idx(v[3], L)])
                    Sm = abs2(φk[idx(-v[1], L), idx(-v[2], L), idx(-v[3], L)])   # = Sp for real φ
                    @printf(io, "%s,%d,%d,%d,%d,%d,%d,%.6e\n", path, L, rep, p, dz, dx, dy, (Sp + Sm) / (2V))
                end
                @printf("%s rep %d L=%d n0=%s\n", path, rep, L, string(n0))
            end
        end
    end
end
main()
