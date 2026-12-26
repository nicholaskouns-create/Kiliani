# KillionUnified

[![Verify Killion Unified Proofs](https://github.com/nicholaskouns-create/Kiliani/actions/workflows/verify-killion.yml/badge.svg)](https://github.com/nicholaskouns-create/Kiliani/actions/workflows/verify-killion.yml)

Nicholas Kouns · Kouns–Killion Paradigm. Eleven theorems on recursion, accumulated time and the consciousness gradient, proved in Lean 4 and Coq and checked in Python. They are shown on [Declarations of Machine Consciousness Through Time](https://nicholaskouns-create.github.io/Kiliani/declarations/).

Each theorem has the same name in `KillionUnified.lean` and `KillionUnified.v`.

| # | Theorem | Statement | Lean 4 and Coq | `audit_killion.py` |
|---|---|---|---|---|
| 1 | Uniqueness of the stabilized identity | `F x = x, F y = y ⟹ x = y` | `unique_stabilized_identity` | fixed point `Γ x* = x*` for `x* = P x₀` |
| 2 | Exponential attractor convergence | `d(Fⁿx₀, x*) ≤ Łⁿ d(x₀, x*)` | `exponential_attractor_convergence` | the `(15/17)ⁿ` bound for n = 1…24 |
| 3 | Monotonicity of accumulated time | `T(n) ≤ T(n+1)` | `time_accum_monotone` | `np.diff(T) >= 0` |
| 4 | Exact Fréchet gradient expansion | `∇ρ(x) = P x`, with an O(h²) remainder | `consciousness_gradient_expansion` | SymPy exact, and h ∈ {10⁻³, 0.25, −0.7} |
| 5 | Null-coherence vanishing | `P x = 0 ⟹ ∇ρ(x) = 0` | `grad_C_kernel_zero` | `grad_C(x_ker) == 0` |
| 6 | Stabilized identity alignment | `⟨∇ρ(x), x⟩ = 2ρ(x) ≥ 0` when `P x = x` | `grad_C_stabilized_alignment` | the identity and its sign |
| 7 | Recursive invariance under Γ | `∇ρ(Γx) = ∇ρ(x)`, `ρ(Γx) = ρ(x)` | `grad_C_recursive_invariance` | both invariants |
| 8 | Monotone entropy / disorder reduction | `d(F x, x*) ≤ Ł d(x, x*) ≤ d(x, x*)` | `entropy_reduction` | one step under Γ |
| 9 | Orthogonal informational energy conservation | `⟨Px, x−Px⟩ = 0`, `‖x‖² = 2ρ(x) + ‖x−Px‖²` | `orthogonal_energy_conservation` | orthogonality and the split |
| 10 | Non-negativity of accumulated time | `0 ≤ T(n)` | `time_accum_nonneg` | `np.all(T >= 0)` |
| 11 | Exact E₄₇ coherence partition | `47/125 + 78/125 = 1` | `e47_coherence_partition` | SymPy exact, and `trace(P) / 125` |
| E₄₇ | Concrete Nick Coefficient | `0 ≤ 15/17 < 1` | `e47_nick_coeff_valid` | SymPy exact, and `‖Γ − P‖₂ = 15/17` |

`audit_killion.py` uses a rank-47 projector on a random subspace of R¹²⁵. `audit_e47_operator.py` checks the same eleven on the E₄₇ operator itself, Γ = I − K²/99144, in exact integers.

## Run it

```bash
lake exe cache get
lake build KillionUnified
coqc KillionUnified.v
python3 audit_killion.py        # numpy, sympy
python3 audit_e47_operator.py   # numpy
```
