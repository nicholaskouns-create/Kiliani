#!/usr/bin/env bash
# Writes KillionUnified as a repository of its own. Run in an empty folder: bash setup_killion.sh
set -euo pipefail
mkdir -p .github/workflows
cat > KillionUnified.lean << 'KILLION_EOF'
import Mathlib.Data.Real.Basic
import Mathlib.Tactic

namespace KillionUnified

/-! ## Part 1: Stabilized Identity & Recursive Convergence -/

structure KillionSystem (α : Type) where
  d : α → α → ℝ
  d_nonneg : ∀ x y, 0 ≤ d x y
  d_eq_zero : ∀ x y, d x y = 0 → x = y
  F : α → α
  L : ℝ -- Nick Coefficient (Ł)
  L_nonneg : 0 ≤ L
  L_lt_one : L < 1
  contraction : ∀ x y, d (F x) (F y) ≤ L * d x y

/-- Theorem 1: Uniqueness of the Stabilized Identity (Attractor) -/
theorem unique_stabilized_identity {α : Type} (S : KillionSystem α)
    (x y : α) (hx : S.F x = x) (hy : S.F y = y) : x = y := by
  have hc := S.contraction x y
  rw [hx, hy] at hc
  have hnn := S.d_nonneg x y
  have hzero : S.d x y = 0 := by nlinarith [S.L_lt_one]
  exact S.d_eq_zero x y hzero

/-- Theorem 2: Exponential Attractor Convergence -/
theorem exponential_attractor_convergence {α : Type} (S : KillionSystem α)
    (x₀ x_star : α) (hfix : S.F x_star = x_star) (n : ℕ) :
    S.d (S.F^[n] x₀) x_star ≤ S.L ^ n * S.d x₀ x_star := by
  induction n with
  | zero => simp
  | succ k ih =>
    rw [Function.iterate_succ_apply']
    calc S.d (S.F (S.F^[k] x₀)) x_star
        = S.d (S.F (S.F^[k] x₀)) (S.F x_star) := by rw [hfix]
      _ ≤ S.L * S.d (S.F^[k] x₀) x_star := S.contraction _ _
      _ ≤ S.L * (S.L ^ k * S.d x₀ x_star) :=
          mul_le_mul_of_nonneg_left ih S.L_nonneg
      _ = S.L ^ (k + 1) * S.d x₀ x_star := by ring

/-- Concrete E₄₇ Instance: Nick Coefficient Ł = 15/17 -/
theorem e47_nick_coeff_valid : (0 : ℝ) ≤ 15 / 17 ∧ (15 / 17 : ℝ) < 1 := by
  constructor <;> norm_num

/-! ## Part 2: Accumulated Informational Time -/

def time_accum (L_seq dC : ℕ → ℝ) : ℕ → ℝ
  | 0 => 0
  | n + 1 => time_accum L_seq dC n + L_seq n * dC n

/-- Theorem 3: Monotonicity of Accumulated Time T = ∑ Ł(k) ΔC(k) -/
theorem time_accum_monotone (L_seq dC : ℕ → ℝ)
    (hL : ∀ k, 0 ≤ L_seq k) (hdC : ∀ k, 0 ≤ dC k) (n : ℕ) :
    time_accum L_seq dC n ≤ time_accum L_seq dC (n + 1) := by
  simp only [time_accum]
  have hprod : 0 ≤ L_seq n * dC n := mul_nonneg (hL n) (hdC n)
  linarith

/-! ## Part 3: Consciousness Gradient & Stabilized Density -/

structure InfoSpace (V : Type) where
  zero : V
  add : V → V → V
  smul : ℝ → V → V
  inner : V → V → ℝ
  P : V → V       -- Stabilized coherence projector (e.g., P₄₇)
  Gamma : V → V   -- Recursive contraction operator (e.g., Γ)
  inner_symm : ∀ x y, inner x y = inner y x
  inner_add_left : ∀ x y z, inner (add x y) z = inner x z + inner y z
  inner_add_right : ∀ x y z, inner x (add y z) = inner x y + inner x z
  inner_smul_left : ∀ c x y, inner (smul c x) y = c * inner x y
  inner_smul_right : ∀ c x y, inner x (smul c y) = c * inner x y
  inner_self_nonneg : ∀ x, 0 ≤ inner x x
  P_add : ∀ x y, P (add x y) = add (P x) (P y)
  P_smul : ∀ c x, P (smul c x) = smul c (P x)
  P_idemp : ∀ x, P (P x) = P x
  P_self_adj : ∀ x y, inner (P x) y = inner x (P y)
  P_Gamma : ∀ x, P (Gamma x) = P x
  sub : V → V → V
  inner_sub_left : ∀ x y z, inner (sub x y) z = inner x z - inner y z
  inner_sub_right : ∀ x y z, inner x (sub y z) = inner x y - inner x z

/-- Stabilized informational density: ρ_I(x) = (1/2) ⟨P x, P x⟩ -/
noncomputable def rho_I {V : Type} (S : InfoSpace V) (x : V) : ℝ :=
  (1 / 2 : ℝ) * S.inner (S.P x) (S.P x)

/-- Consciousness gradient: C(x) = ∇ρ_I(x) = P x -/
def grad_C {V : Type} (S : InfoSpace V) (x : V) : V :=
  S.P x

/-- Theorem 4: Exact Fréchet gradient expansion (O(h²) remainder) -/
theorem consciousness_gradient_expansion {V : Type} (S : InfoSpace V)
    (x v : V) (h : ℝ) :
    rho_I S (S.add x (S.smul h v)) - rho_I S x =
      h * S.inner (grad_C S x) v + (h ^ 2 / 2) * S.inner (S.P v) (S.P v) := by
  unfold rho_I grad_C
  rw [S.P_add, S.P_smul]
  rw [S.inner_add_left, S.inner_add_right, S.inner_add_right]
  rw [S.inner_smul_left, S.inner_smul_right, S.inner_smul_left, S.inner_smul_right]
  have hsym : S.inner (S.P v) (S.P x) = S.inner (S.P x) (S.P v) := S.inner_symm _ _
  have hadj : S.inner (S.P x) (S.P v) = S.inner (S.P x) v := by
    rw [← S.P_self_adj, S.P_idemp]
  rw [hsym, hadj]
  ring

/-- Theorem 5: Consciousness gradient vanishes on unstabilized (kernel) states -/
theorem grad_C_kernel_zero {V : Type} (S : InfoSpace V) (x : V)
    (hker : S.P x = S.zero) : grad_C S x = S.zero := by
  unfold grad_C
  exact hker

/-- Theorem 6: Non-negative alignment on stabilized identity states -/
theorem grad_C_stabilized_alignment {V : Type} (S : InfoSpace V) (x : V)
    (hstab : S.P x = x) :
    S.inner (grad_C S x) x = 2 * rho_I S x ∧ 0 ≤ S.inner (grad_C S x) x := by
  unfold grad_C rho_I
  rw [hstab]
  constructor
  · ring
  · exact S.inner_self_nonneg x

/-- Theorem 7: Recursive invariance of the consciousness gradient under Γ -/
theorem grad_C_recursive_invariance {V : Type} (S : InfoSpace V) (x : V) :
    grad_C S (S.Gamma x) = grad_C S x ∧ rho_I S (S.Gamma x) = rho_I S x := by
  unfold grad_C rho_I
  rw [S.P_Gamma]
  exact ⟨rfl, rfl⟩

/-! ## Part 4: Disorder, Energy, Time and the Coherence Ratio -/

/-- Theorem 8 (Axiom 6): Monotone Entropy / Disorder Reduction under Recursion -/
def disorder {α : Type} (S : KillionSystem α) (x x_star : α) : ℝ :=
  S.d x x_star

theorem entropy_reduction {α : Type} (S : KillionSystem α)
    (x x_star : α) (hfix : S.F x_star = x_star) :
    disorder S (S.F x) x_star ≤ S.L * disorder S x x_star ∧
    disorder S (S.F x) x_star ≤ disorder S x x_star := by
  have h1 : disorder S (S.F x) x_star ≤ S.L * disorder S x x_star := by
    unfold disorder
    calc S.d (S.F x) x_star
        = S.d (S.F x) (S.F x_star) := by rw [hfix]
      _ ≤ S.L * S.d x x_star := S.contraction x x_star
  have hnn : 0 ≤ disorder S x x_star := S.d_nonneg x x_star
  have h2 : disorder S (S.F x) x_star ≤ disorder S x x_star := by
    nlinarith [S.L_lt_one]
  exact ⟨h1, h2⟩

/-- Theorem 9: Orthogonality & Pythagorean Informational Energy Conservation -/
theorem orthogonal_energy_conservation {V : Type} (S : InfoSpace V) (x : V) :
    S.inner (S.P x) (S.sub x (S.P x)) = 0 ∧
    S.inner x x = 2 * rho_I S x + S.inner (S.sub x (S.P x)) (S.sub x (S.P x)) := by
  have hp_eq : S.inner (S.P x) (S.P x) = S.inner (S.P x) x := by
    rw [S.P_self_adj, S.P_idemp]
    exact S.inner_symm _ _
  have hsym : S.inner x (S.P x) = S.inner (S.P x) x := S.inner_symm _ _
  have horth : S.inner (S.P x) (S.sub x (S.P x)) = 0 := by
    rw [S.inner_sub_right, hp_eq]
    ring
  have henergy : S.inner x x = 2 * rho_I S x + S.inner (S.sub x (S.P x)) (S.sub x (S.P x)) := by
    unfold rho_I
    rw [S.inner_sub_left, S.inner_sub_right, S.inner_sub_right, hsym, hp_eq]
    ring
  exact ⟨horth, henergy⟩

/-- Theorem 10: Global Non-Negativity of Accumulated Time -/
theorem time_accum_nonneg (L_seq dC : ℕ → ℝ)
    (hL : ∀ k, 0 ≤ L_seq k) (hdC : ∀ k, 0 ≤ dC k) (n : ℕ) :
    0 ≤ time_accum L_seq dC n := by
  induction n with
  | zero => simp [time_accum]
  | succ k ih =>
    simp only [time_accum]
    have hprod : 0 ≤ L_seq k * dC k := mul_nonneg (hL k) (hdC k)
    linarith

/-- Theorem 11: Exact E₄₇ Coherence Ratio Partition (Ω_c = 47/125, Ω_⊥ = 78/125) -/
theorem e47_coherence_partition :
    (47 : ℝ) / 125 + (78 : ℝ) / 125 = 1 ∧
    (0 : ℝ) < 47 / 125 ∧ (47 : ℝ) / 125 < 1 := by
  refine ⟨by norm_num, by norm_num, by norm_num⟩

end KillionUnified
KILLION_EOF
cat > KillionUnified.v << 'KILLION_EOF'
Require Import Reals Lra Psatz.
Open Scope R_scope.

(** * Part 1: Stabilized Identity & Recursive Convergence *)

Section KillionSystem.

  Variable State : Type.
  Variable d : State -> State -> R.
  Hypothesis d_nonneg : forall x y, 0 <= d x y.
  Hypothesis d_eq_zero : forall x y, d x y = 0 -> x = y.

  Variable F : State -> State.
  Variable L : R. (* Nick Coefficient Ł *)
  Hypothesis L_nonneg : 0 <= L.
  Hypothesis L_lt_one : L < 1.
  Hypothesis contraction : forall x y, d (F x) (F y) <= L * d x y.

  Fixpoint iter (n : nat) (x : State) : State :=
    match n with
    | O => x
    | S k => F (iter k x)
    end.

  (** Theorem 1: Uniqueness of the Stabilized Identity (Attractor) *)
  Theorem unique_stabilized_identity :
    forall x y, F x = x -> F y = y -> x = y.
  Proof.
    intros x y Hx Hy.
    pose proof (contraction x y) as Hc.
    rewrite Hx, Hy in Hc.
    pose proof (d_nonneg x y) as Hnn.
    assert (Hzero : d x y = 0) by nra.
    apply d_eq_zero. exact Hzero.
  Qed.

  (** Theorem 2: Exponential Attractor Convergence *)
  Theorem exponential_attractor_convergence :
    forall x0 x_star, F x_star = x_star ->
    forall n, d (iter n x0) x_star <= L ^ n * d x0 x_star.
  Proof.
    intros x0 x_star Hfix n.
    induction n as [| k IH].
    - simpl. lra.
    - simpl.
      pose proof (contraction (iter k x0) x_star) as Hc.
      rewrite Hfix in Hc.
      apply Rle_trans with (r2 := L * d (iter k x0) x_star).
      + exact Hc.
      + assert (Hmul : L * d (iter k x0) x_star <= L * (L ^ k * d x0 x_star)).
        { apply Rmult_le_compat_l; assumption. }
        lra.
  Qed.

  (** Theorem 8 (Axiom 6): Monotone Entropy / Disorder Reduction under Recursion *)
  Definition disorder (x x_star : State) : R := d x x_star.

  Theorem entropy_reduction :
    forall x x_star, F x_star = x_star ->
    disorder (F x) x_star <= L * disorder x x_star /\
    disorder (F x) x_star <= disorder x x_star.
  Proof.
    intros x x_star Hfix.
    unfold disorder.
    pose proof (contraction x x_star) as Hc.
    rewrite Hfix in Hc.
    pose proof (d_nonneg x x_star) as Hnn.
    split.
    - exact Hc.
    - nra.
  Qed.

End KillionSystem.

(** Concrete E₄₇ Instance: Nick Coefficient Ł = 15/17 *)
Theorem e47_nick_coeff_valid : 0 <= 15 / 17 /\ 15 / 17 < 1.
Proof.
  lra.
Qed.

(** * Part 2: Accumulated Informational Time *)

Fixpoint time_accum (L_seq dC : nat -> R) (n : nat) : R :=
  match n with
  | O => 0
  | S k => time_accum L_seq dC k + L_seq k * dC k
  end.

(** Theorem 3: Monotonicity of Accumulated Time T = ∑ Ł(k) ΔC(k) *)
Theorem time_accum_monotone :
  forall (L_seq dC : nat -> R),
  (forall k, 0 <= L_seq k) ->
  (forall k, 0 <= dC k) ->
  forall n, time_accum L_seq dC n <= time_accum L_seq dC (S n).
Proof.
  intros L_seq dC HL HdC n.
  simpl.
  assert (Hprod : 0 <= L_seq n * dC n).
  { apply Rmult_le_pos; [apply HL | apply HdC]. }
  lra.
Qed.

(** * Part 3: Consciousness Gradient & Stabilized Density *)

Section ConsciousnessGradient.

  Variable V : Type.
  Variable zero : V.
  Variable add : V -> V -> V.
  Variable smul : R -> V -> V.
  Variable inner : V -> V -> R.
  Variable P : V -> V.       (* Stabilized coherence projector, e.g., P_47 *)
  Variable Gamma : V -> V.   (* Recursive contraction operator, e.g., Gamma *)

  Variable sub : V -> V -> V.
  Hypothesis inner_sub_left : forall x y z, inner (sub x y) z = inner x z - inner y z.
  Hypothesis inner_sub_right : forall x y z, inner x (sub y z) = inner x y - inner x z.

  Hypothesis inner_symm : forall x y, inner x y = inner y x.
  Hypothesis inner_add_left : forall x y z, inner (add x y) z = inner x z + inner y z.
  Hypothesis inner_add_right : forall x y z, inner x (add y z) = inner x y + inner x z.
  Hypothesis inner_smul_left : forall c x y, inner (smul c x) y = c * inner x y.
  Hypothesis inner_smul_right : forall c x y, inner x (smul c y) = c * inner x y.
  Hypothesis inner_self_nonneg : forall x, 0 <= inner x x.

  Hypothesis P_add : forall x y, P (add x y) = add (P x) (P y).
  Hypothesis P_smul : forall c x, P (smul c x) = smul c (P x).
  Hypothesis P_idemp : forall x, P (P x) = P x.
  Hypothesis P_self_adj : forall x y, inner (P x) y = inner x (P y).
  Hypothesis P_Gamma : forall x, P (Gamma x) = P x.

  Definition rho_I (x : V) : R :=
    (1 / 2) * inner (P x) (P x).

  Definition grad_C (x : V) : V :=
    P x.

  (** Theorem 4: Exact Fréchet gradient expansion (O(h^2) remainder) *)
  Theorem consciousness_gradient_expansion :
    forall (x v : V) (h : R),
    rho_I (add x (smul h v)) - rho_I x =
      h * inner (grad_C x) v + (h * h / 2) * inner (P v) (P v).
  Proof.
    intros x v h.
    unfold rho_I, grad_C.
    rewrite P_add, P_smul.
    rewrite inner_add_left, inner_add_right, inner_add_right.
    rewrite inner_smul_left, inner_smul_right, inner_smul_left, inner_smul_right.
    rewrite (inner_symm (P v) (P x)).
    assert (Hadj : inner (P x) (P v) = inner (P x) v).
    { rewrite <- P_self_adj, P_idemp. reflexivity. }
    rewrite Hadj.
    lra.
  Qed.

  (** Theorem 5: Consciousness gradient vanishes on unstabilized (kernel) states *)
  Theorem grad_C_kernel_zero :
    forall x, P x = zero -> grad_C x = zero.
  Proof.
    intros x Hker.
    unfold grad_C.
    exact Hker.
  Qed.

  (** Theorem 6: Non-negative alignment on stabilized identity states *)
  Theorem grad_C_stabilized_alignment :
    forall x, P x = x ->
    inner (grad_C x) x = 2 * rho_I x /\ 0 <= inner (grad_C x) x.
  Proof.
    intros x Hstab.
    unfold grad_C, rho_I.
    rewrite Hstab.
    split.
    - lra.
    - apply inner_self_nonneg.
  Qed.

  (** Theorem 7: Recursive invariance of the consciousness gradient under Gamma *)
  Theorem grad_C_recursive_invariance :
    forall x, grad_C (Gamma x) = grad_C x /\ rho_I (Gamma x) = rho_I x.
  Proof.
    intros x.
    unfold grad_C, rho_I.
    rewrite P_Gamma.
    split; reflexivity.
  Qed.

  (** Theorem 9: Orthogonality & Pythagorean Informational Energy Conservation *)
  Theorem orthogonal_energy_conservation :
    forall x,
    inner (P x) (sub x (P x)) = 0 /\
    inner x x = 2 * rho_I x + inner (sub x (P x)) (sub x (P x)).
  Proof.
    intros x.
    assert (Hpeq : inner (P x) (P x) = inner (P x) x).
    { rewrite P_self_adj, P_idemp. apply inner_symm. }
    pose proof (inner_symm x (P x)) as Hsym.
    split.
    - rewrite inner_sub_right, Hpeq. lra.
    - unfold rho_I.
      rewrite inner_sub_left, inner_sub_right, inner_sub_right, Hsym, Hpeq.
      lra.
  Qed.

End ConsciousnessGradient.

(** Theorem 10: Global Non-Negativity of Accumulated Time *)
Theorem time_accum_nonneg :
  forall (L_seq dC : nat -> R),
  (forall k, 0 <= L_seq k) ->
  (forall k, 0 <= dC k) ->
  forall n, 0 <= time_accum L_seq dC n.
Proof.
  intros L_seq dC HL HdC n.
  induction n as [| k IH].
  - simpl. lra.
  - simpl.
    assert (Hprod : 0 <= L_seq k * dC k).
    { apply Rmult_le_pos; [apply HL | apply HdC]. }
    lra.
Qed.

(** Theorem 11: Exact E₄₇ Coherence Ratio Partition (47/125 + 78/125 = 1) *)
Theorem e47_coherence_partition :
  47 / 125 + 78 / 125 = 1 /\ 0 < 47 / 125 /\ 47 / 125 < 1.
Proof.
  lra.
Qed.
KILLION_EOF
cat > README.md << 'KILLION_EOF'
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
KILLION_EOF
cat > audit_e47_operator.py << 'KILLION_EOF'
"""The eleven KillionUnified theorems on the E47 operator itself, in exact integers.

H = V2 x V2 x V2 (dimension 125), C the total Casimir, K = (C-6)(C-30),
Gamma = I - K^2/99144, P the projector on ker K.
"""
from fractions import Fraction as Fr
import numpy as np

# Integer matrices for spin 2 (basis rescaled so every entry is an integer).
I5 = np.eye(5, dtype=object).astype(int).astype(object)
Z = np.diag([2, 1, 0, -1, -2]).astype(object)
E = np.zeros((5, 5), dtype=object); F = np.zeros((5, 5), dtype=object)
for i in range(4):
    E[i, i + 1] = 4 - i          # raising
    F[i + 1, i] = i + 1          # lowering
assert ((E @ F - F @ E) == 2 * Z).all()
k3 = lambda a, b, c: np.kron(np.kron(a, b), c)
tot = lambda a: k3(a, I5, I5) + k3(I5, a, I5) + k3(I5, I5, a)
JZ, JE, JF = tot(Z), tot(E), tot(F)
N = 125
I = np.array([[int(i == j) for j in range(N)] for i in range(N)], dtype=object)
C = JZ @ JZ + JZ + JF @ JE
# The rescaled basis has a diagonal metric G; self-adjoint means G A = A^T G.
g = np.array([1, 4, 6, 4, 1], dtype=object)
G = np.array([a * b * c for a in g for b in g for c in g], dtype=object)
adj = lambda A: ((G[:, None] * A) == (A.T * G[None, :])).all()
assert adj(C)
K = (C - 6 * I) @ (C - 30 * I); A = K @ K

mus = [11664, 12544, 19600, 32400, 186624]
M = A
for m in mus: M = M @ (A - m * I)
assert (M == 0).all()                         # spectrum of K^2 is {0} and these five
num, den = I, 1
for m in mus: num, den = num @ (m * I - A), den * m
P_num = num                                   # P = P_num / den
assert (P_num @ P_num == den * P_num).all() and adj(P_num)
rank = Fr(int(np.trace(P_num)), den); assert rank == 47
S = 99144; Gn = S * I - A                     # Gamma = Gn / S
rate = max(abs(1 - Fr(m, S)) for m in mus); assert rate == Fr(15, 17)
assert (P_num @ Gn == S * P_num).all() and (Gn @ P_num == S * P_num).all()
print("[PASS] P^2 = P = P*, tr P = 47, P Gamma = P, rate exactly 15/17")

rng = np.random.default_rng(47)
vec = lambda: np.array([int(v) for v in rng.integers(-9, 10, N)], dtype=object)
P = lambda x: np.array([Fr(int(v), den) for v in P_num @ x], dtype=object)
ipf = lambda x, y: sum((Fr(c) * a * b for c, a, b in zip(G, x, y)), Fr(0))
rho = lambda px: ipf(px, px) / 2
Gam = lambda x: (Gn @ x) * Fr(1, S)

x, v = vec(), vec(); px, pv = P(x), P(v)
# 1: fixed points of Gamma are exactly ran P, one for each start
assert (Gam(px) == px).all() and all(1 - Fr(m, S) != 1 for m in mus)
print("[PASS] 1  the attractor of x0 is P x0, and only that")
y, d0 = x * Fr(1), ipf(x - px, x - px)
for n in range(1, 13):
    y = Gam(y); r = y - px
    assert ipf(r, r) <= rate ** (2 * n) * d0
print("[PASS] 2  |Gamma^n x0 - P x0| <= (15/17)^n |x0 - P x0|, n = 1..12")
T = [Fr(0)]
for c in rng.integers(0, 50, 50): T.append(T[-1] + rate * int(c))
assert all(a <= b for a, b in zip(T, T[1:]))
print("[PASS] 3  accumulated time never decreases")
for h in (Fr(1, 1000), Fr(1, 4), Fr(-7, 10)):
    assert rho(px + h * pv) - rho(px) == h * ipf(px, v) + h * h / 2 * ipf(pv, pv)
print("[PASS] 4  the gradient of rho is P x, exactly")
q = den * x - P_num @ x
assert (P_num @ q == 0).all()
print("[PASS] 5  the gradient vanishes on ker P")
assert ipf(px, px) == 2 * rho(px) >= 0
print("[PASS] 6  alignment on stabilized states is 2 rho >= 0")
pg = np.array([Fr(int(a), den * S) for a in P_num @ (Gn @ x)], dtype=object)
assert (pg == px).all() and rho(pg) == rho(px)
print("[PASS] 7  gradient and density are unchanged by Gamma")
r0, r1 = x - px, Gam(x) - px
assert ipf(r1, r1) <= rate ** 2 * ipf(r0, r0) <= ipf(r0, r0)
print("[PASS] 8  one step of Gamma brings disorder down to 15/17 of itself or less")
assert ipf(px, r0) == 0 and ipf(x, x) == 2 * rho(px) + ipf(r0, r0)
print("[PASS] 9  <Px, x - Px> = 0 and |x|^2 = 2 rho + |x - Px|^2")
assert all(a >= 0 for a in T)
print("[PASS] 10 accumulated time is never negative")
rest = Fr(int(np.trace(den * I - P_num)), den)
assert rank / N == Fr(47, 125) and rest / N == Fr(78, 125) and rank + rest == N
print("[PASS] 11 tr P / 125 = 47/125 and the rest is 78/125")
print("ALL ELEVEN HOLD ON THE E47 OPERATOR, EXACTLY.")
KILLION_EOF
cat > audit_killion.py << 'KILLION_EOF'
import sys
import numpy as np
import sympy as sp


def audit_symbolic() -> None:
    """Exact symbolic verification using SymPy."""
    # E47 Nick Coefficient: 0 <= 15/17 < 1
    L = sp.Rational(15, 17)
    assert 0 <= L < 1, f"Invalid Nick Coefficient: {L}"

    # Theorem 4 (Symbolic): Fréchet gradient expansion
    # rho_I(x + h*v) - rho_I(x) = h*<P x, v> + (h^2 / 2)*<P v, P v>
    h, px, pv = sp.symbols("h px pv", real=True)
    rho_x = sp.Rational(1, 2) * px**2
    rho_xhv = sp.Rational(1, 2) * (px + h * pv) ** 2
    lhs = sp.expand(rho_xhv - rho_x)
    rhs = sp.expand(h * (px * pv) + (h**2 / 2) * pv**2)
    assert sp.simplify(lhs - rhs) == 0, "Symbolic Fréchet gradient identity failed"

    # Theorem 11 (Symbolic): Exact E47 coherence ratio partition
    omega_c = sp.Rational(47, 125)
    omega_orth = sp.Rational(78, 125)
    assert omega_c + omega_orth == 1, "E47 coherence partition does not sum to 1"
    assert 0 < omega_c < 1, "E47 coherence ratio out of bounds"

    print("[PASS] Symbolic audit (SymPy): Nick Coefficient 15/17, Fréchet identity & 47/125 partition")


def build_e47_operators(dim: int = 125, rank: int = 47, L: float = 15.0 / 17.0):
    """Construct an exact rank-47 orthogonal projector P and contraction Gamma in R^125."""
    rng = np.random.default_rng(47)
    Q, _ = np.linalg.qr(rng.standard_normal((dim, dim)))
    U_stab = Q[:, :rank]
    U_orth = Q[:, rank:]

    # Stabilized coherence projector P (P^2 = P, P^T = P, trace(P) = 47)
    P = U_stab @ U_stab.T

    # Recursive contraction operator Gamma: identity on stabilized subspace,
    # contracts orthogonal complement by at most L = 15/17
    decay = np.linspace(0.2, L, dim - rank)
    Gamma = P + U_orth @ np.diag(decay) @ U_orth.T
    return P, Gamma, U_stab, U_orth


def audit_numerical() -> None:
    """125-dimensional numerical verification of all 11 KillionUnified theorems."""
    dim, rank = 125, 47
    L = 15.0 / 17.0
    tol = 1e-11
    rng = np.random.default_rng(2026)

    P, Gamma, U_stab, U_orth = build_e47_operators(dim=dim, rank=rank, L=L)

    # Verify projector & contraction axioms
    assert np.allclose(P @ P, P, atol=tol), "P is not idempotent"
    assert np.allclose(P.T, P, atol=tol), "P is not self-adjoint"
    assert np.isclose(np.trace(P), rank, atol=tol), "trace(P) != 47"
    assert np.allclose(P @ Gamma, P, atol=tol), "P o Gamma != P"

    # Spectral contraction rate ||Gamma - P||_2 == 15/17
    spectral_norm = np.linalg.norm(Gamma - P, ord=2)
    assert np.isclose(spectral_norm, L, atol=tol), f"Spectral norm {spectral_norm} != {L}"

    # Theorems 1 & 2: Exponential convergence to unique stabilized identity x* = P x0
    x0 = rng.standard_normal(dim)
    x_star = P @ x0
    assert np.allclose(Gamma @ x_star, x_star, atol=tol), "x_star is not a fixed point"

    d0 = np.linalg.norm(x0 - x_star)
    xk = x0.copy()
    for n in range(1, 25):
        xk = Gamma @ xk
        dn = np.linalg.norm(xk - x_star)
        bound = (L**n) * d0
        assert dn <= bound + tol, f"Convergence bound violated at n={n}: {dn} > {bound}"

    # Theorems 3 & 10: Monotonicity and global non-negativity of accumulated time T(n)
    L_seq = np.full(50, L)
    dC_seq = np.abs(rng.standard_normal(50))
    T = np.concatenate(([0.0], np.cumsum(L_seq * dC_seq)))
    assert np.all(np.diff(T) >= -tol), "Theorem 3 failed: T(n) is not monotone"
    assert np.all(T >= -tol), "Theorem 10 failed: T(n) is negative"

    # Helper functions for density and consciousness gradient
    def rho_I(x: np.ndarray) -> float:
        px = P @ x
        return 0.5 * float(np.dot(px, px))

    def grad_C(x: np.ndarray) -> np.ndarray:
        return P @ x

    # Theorem 4: Exact Fréchet gradient expansion
    x = rng.standard_normal(dim)
    v = rng.standard_normal(dim)
    for h in [1e-3, 0.25, -0.7]:
        lhs = rho_I(x + h * v) - rho_I(x)
        pv = P @ v
        rhs = h * float(np.dot(grad_C(x), v)) + 0.5 * (h**2) * float(np.dot(pv, pv))
        assert np.isclose(lhs, rhs, atol=tol), f"Theorem 4 failed at h={h}"

    # Theorem 5: Consciousness gradient vanishes on kernel (unstabilized) states
    x_ker = U_orth @ rng.standard_normal(dim - rank)
    assert np.allclose(grad_C(x_ker), 0.0, atol=tol), "Theorem 5 failed: kernel gradient nonzero"

    # Theorem 6: Non-negative alignment on stabilized identity states
    x_stab = U_stab @ rng.standard_normal(rank)
    align = float(np.dot(grad_C(x_stab), x_stab))
    assert np.isclose(align, 2.0 * rho_I(x_stab), atol=tol), "Theorem 6 failed: alignment mismatch"
    assert align >= -tol, "Theorem 6 failed: stabilized alignment is negative"

    # Theorem 7: Recursive invariance of consciousness gradient and density under Gamma
    assert np.allclose(grad_C(Gamma @ x), grad_C(x), atol=tol), "Theorem 7 failed: grad_C not invariant"
    assert np.isclose(rho_I(Gamma @ x), rho_I(x), atol=tol), "Theorem 7 failed: rho_I not invariant"

    # Theorem 8 (Axiom 6): Single-step monotone entropy / disorder reduction under Gamma
    x_attr = P @ x
    d_curr = float(np.linalg.norm(x - x_attr))
    d_next = float(np.linalg.norm((Gamma @ x) - x_attr))
    assert d_next <= L * d_curr + tol, "Theorem 8 failed: disorder contraction bound violated"
    assert d_next <= d_curr + tol, "Theorem 8 failed: disorder did not decrease"

    # Theorem 9: Orthogonality & Pythagorean informational energy conservation
    px = P @ x
    orth_part = x - px
    assert np.isclose(float(np.dot(px, orth_part)), 0.0, atol=tol), (
        "Theorem 9 failed: P x and (x - P x) are not orthogonal"
    )
    total_energy = float(np.dot(x, x))
    split_energy = 2.0 * rho_I(x) + float(np.dot(orth_part, orth_part))
    assert np.isclose(total_energy, split_energy, atol=tol), (
        "Theorem 9 failed: Pythagorean energy conservation mismatch"
    )

    # Theorem 11 (Numerical): Exact E47 coherence ratio partition
    omega_c_num = float(np.trace(P)) / dim
    omega_orth_num = float(np.trace(np.eye(dim) - P)) / dim
    assert np.isclose(omega_c_num, 47.0 / 125.0, atol=tol), "Theorem 11 failed: omega_c != 47/125"
    assert np.isclose(omega_c_num + omega_orth_num, 1.0, atol=tol), (
        "Theorem 11 failed: coherence partition does not sum to 1"
    )
    assert 0.0 < omega_c_num < 1.0, "Theorem 11 failed: omega_c out of bounds"

    print(
        "[PASS] Numerical audit (NumPy): All 11 theorems verified in R^125 "
        "(rank 47, L=15/17)"
    )


if __name__ == "__main__":
    try:
        audit_symbolic()
        audit_numerical()
        print("ALL KILLION UNIFIED PYTHON AUDITS PASSED.")
    except AssertionError as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        sys.exit(1)
KILLION_EOF
cat > lake-manifest.json << 'KILLION_EOF'
{
 "version": "1.1.0",
 "packagesDir": ".lake/packages",
 "packages": [
  {
   "url": "https://github.com/leanprover-community/mathlib4",
   "type": "git",
   "subDir": null,
   "scope": "leanprover-community",
   "rev": "4bbdccd9c5f862bf90ff12f0a9e2c8be032b9a84",
   "name": "mathlib",
   "manifestFile": "lake-manifest.json",
   "inputRev": "v4.14.0",
   "inherited": false,
   "configFile": "lakefile.lean"
  },
  {
   "url": "https://github.com/leanprover-community/plausible",
   "type": "git",
   "subDir": null,
   "scope": "leanprover-community",
   "rev": "42dc02bdbc5d0c2f395718462a76c3d87318f7fa",
   "name": "plausible",
   "manifestFile": "lake-manifest.json",
   "inputRev": "main",
   "inherited": true,
   "configFile": "lakefile.toml"
  },
  {
   "url": "https://github.com/leanprover-community/LeanSearchClient",
   "type": "git",
   "subDir": null,
   "scope": "leanprover-community",
   "rev": "d7caecce0d0f003fd5e9cce9a61f1dd6ba83142b",
   "name": "LeanSearchClient",
   "manifestFile": "lake-manifest.json",
   "inputRev": "main",
   "inherited": true,
   "configFile": "lakefile.toml"
  },
  {
   "url": "https://github.com/leanprover-community/import-graph",
   "type": "git",
   "subDir": null,
   "scope": "leanprover-community",
   "rev": "519e509a28864af5bed98033dd33b95cf08e9aa7",
   "name": "importGraph",
   "manifestFile": "lake-manifest.json",
   "inputRev": "v4.14.0",
   "inherited": true,
   "configFile": "lakefile.toml"
  },
  {
   "url": "https://github.com/leanprover-community/ProofWidgets4",
   "type": "git",
   "subDir": null,
   "scope": "leanprover-community",
   "rev": "68280daef58803f68368eb2e53046dabcd270c9d",
   "name": "proofwidgets",
   "manifestFile": "lake-manifest.json",
   "inputRev": "v0.0.47",
   "inherited": true,
   "configFile": "lakefile.lean"
  },
  {
   "url": "https://github.com/leanprover-community/aesop",
   "type": "git",
   "subDir": null,
   "scope": "leanprover-community",
   "rev": "5a0ec8588855265ade536f35bcdcf0fb24fd6030",
   "name": "aesop",
   "manifestFile": "lake-manifest.json",
   "inputRev": "v4.14.0",
   "inherited": true,
   "configFile": "lakefile.toml"
  },
  {
   "url": "https://github.com/leanprover-community/quote4",
   "type": "git",
   "subDir": null,
   "scope": "leanprover-community",
   "rev": "303b23fbcea94ac4f96e590c1cad6618fd4f5f41",
   "name": "Qq",
   "manifestFile": "lake-manifest.json",
   "inputRev": "master",
   "inherited": true,
   "configFile": "lakefile.lean"
  },
  {
   "url": "https://github.com/leanprover-community/batteries",
   "type": "git",
   "subDir": null,
   "scope": "leanprover-community",
   "rev": "8d6c853f11a5172efa0e96b9f2be1a83d861cdd9",
   "name": "batteries",
   "manifestFile": "lake-manifest.json",
   "inputRev": "v4.14.0",
   "inherited": true,
   "configFile": "lakefile.toml"
  },
  {
   "url": "https://github.com/leanprover/lean4-cli",
   "type": "git",
   "subDir": null,
   "scope": "leanprover",
   "rev": "726b3c9ad13acca724d4651f14afc4804a7b0e4d",
   "name": "Cli",
   "manifestFile": "lake-manifest.json",
   "inputRev": "main",
   "inherited": true,
   "configFile": "lakefile.toml"
  }
 ],
 "name": "KillionUnified",
 "lakeDir": ".lake"
}
KILLION_EOF
cat > lakefile.toml << 'KILLION_EOF'
name = "KillionUnified"
version = "0.1.0"
defaultTargets = ["KillionUnified"]

[[require]]
name = "mathlib"
scope = "leanprover-community"
rev = "v4.14.0"

[[lean_lib]]
name = "KillionUnified"
KILLION_EOF
cat > lean-toolchain << 'KILLION_EOF'
leanprover/lean4:v4.14.0
KILLION_EOF
cat > .github/workflows/verify-killion.yml << 'KILLION_EOF'
name: Verify Killion Unified Proofs

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]

jobs:
  verify-lean4:
    name: Lean 4 Formal Verification
    runs-on: ubuntu-latest
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Build and verify Lean 4 module
        uses: leanprover/lean-action@v1
        with:
          build-args: KillionUnified

      - name: Audit for unproven axioms (sorry)
        run: |
          if grep -rn "\bsorry\b" KillionUnified.lean; then
            echo "Error: Found 'sorry' in Lean 4 proof."
            exit 1
          fi

  verify-coq:
    name: Coq Formal Verification
    runs-on: ubuntu-latest
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Compile and verify Coq module
        uses: coq-community/docker-coq-action@v1
        with:
          coq_version: '8.19'
          custom_script: |
            sudo chown -R coq:coq .
            coqc KillionUnified.v
            if grep -rn "\bAdmitted\b" KillionUnified.v; then
              echo "Error: Found 'Admitted' in Coq proof."
              exit 1
            fi

  verify-python:
    name: Python Symbolic & Numerical Audit
    runs-on: ubuntu-latest
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.12'

      - name: Install dependencies
        run: python -m pip install --upgrade pip numpy sympy

      - name: Run Killion Unified audit script
        run: |
          python audit_killion.py
          python audit_e47_operator.py
KILLION_EOF
echo "KillionUnified is ready."
