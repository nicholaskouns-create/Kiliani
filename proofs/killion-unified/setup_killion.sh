#!/usr/bin/env bash
# Writes KillionUnified as a repository of its own. Run in an empty folder: bash setup_killion.sh
set -euo pipefail
mkdir -p .github/workflows
cat > KillionE47.v << 'KILLION_EOF'
(** * Theorem 12 on the E47 operator itself.

    Built on Nicholas Kouns's E47KernelCertificate.v (Identity repository, formal/e47/kernel-certificate),
    which proves the spectral decomposition of the Casimir on Z^125 and the sharp rate (15/17)^n.

    gpow n x = (99144 Gamma)^n x,   EK = 12! P,   a_star / Dq = 87480 / 99144 = 15/17.
    Two states are in one family when EK x = EK y, that is, P x = P y. *)
From Coq Require Import List ZArith Lia.
Import ListNotations.
Require Import E47MatrixProjector E47OddsContraction E47OddsLink E47KernelCertificateData E47KernelCertificate.
Open Scope Z_scope.
Import MatrixProjector OddsLink KernelCertificateData KernelCertificate.

Definition vsub (x y : list Z) : list Z := vadd x (vscale (-1) y).
Definition norm2 (x : list Z) : Z := wbil wts x x.

Lemma vsub_len : forall x y, length x = 125%nat -> length y = 125%nat -> length (vsub x y) = 125%nat.
Proof. intros x y Hx Hy. unfold vsub. rewrite vadd_len; rewrite ?vscale_len; lia. Qed.

Lemma mv_vsub : forall A x y, length x = length y -> mv A (vsub x y) = vsub (mv A x) (mv A y).
Proof. intros A x y H. unfold vsub. rewrite mv_vadd by (rewrite vscale_len; exact H). rewrite mv_vscale. reflexivity. Qed.

Lemma gpow_vsub : forall n x y, length x = 125%nat -> length y = 125%nat ->
  gpow n (vsub x y) = vsub (gpow n x) (gpow n y).
Proof.
  intros n x y Hx Hy. induction n as [|n IH]; [reflexivity|].
  change (gpow (S n) (vsub x y)) with (mv Gm (gpow n (vsub x y))). rewrite IH, mv_vsub; [reflexivity|].
  rewrite !gpow_len by assumption. reflexivity.
Qed.

Lemma family_diff : forall x y, length x = 125%nat -> length y = 125%nat ->
  mv EK x = mv EK y -> mv EK (vsub x y) = repeat 0 125.
Proof.
  intros x y Hx Hy H. rewrite mv_vsub by lia. rewrite H. unfold vsub. rewrite vadd_neg_self.
  rewrite mv_EK by exact Hy. rewrite vadd_len; rewrite !Ex_len by lia; reflexivity.
Qed.

(** Among states with the same stabilized part, Gamma^n contracts by (15/17)^n. *)
Theorem family_contraction : forall n x y, length x = 125%nat -> length y = 125%nat ->
  mv EK x = mv EK y ->
  norm2 (vsub (gpow n x) (gpow n y)) <= npow a_star n * npow a_star n * norm2 (vsub x y).
Proof.
  intros n x y Hx Hy H. unfold norm2.
  pose proof (vsub_len x y Hx Hy) as Hz. pose proof (contraction_bound n (vsub x y) Hz) as B.
  assert (E : vn n (vsub x y) = vscale Dd (gpow n (vsub x y))).
  { unfold vn. rewrite (family_diff x y Hx Hy H), vscale_repeat0.
    apply vadd_repeat0_r. rewrite vscale_len. apply gpow_len. exact Hz. }
  rewrite E in B. unfold vscale at 1 2 in B. rewrite wbil_scale, (gpow_vsub n x y Hx Hy) in B.
  assert (HD : 0 < Dd * Dd) by (unfold Dd; lia). nia.
Qed.

Lemma wbil_definite : forall ws u, (forall w, In w ws -> 0 < w) -> length u = length ws ->
  wbil ws u u <= 0 -> u = repeat 0 (length u).
Proof.
  assert (NN : forall ws u, (forall w, In w ws -> 0 < w) -> 0 <= wbil ws u u).
  { induction ws as [|w ws IH]; intros [|a u] H; try (unfold wbil; simpl; lia).
    unfold wbil. rewrite zipw_cons. simpl. fold (wbil ws u u).
    pose proof (H w (or_introl eq_refl)). pose proof (IH u (fun v h => H v (or_intror h))). nia. }
  induction ws as [|w ws IH]; intros [|a u] H Hl Hb; simpl in Hl; try discriminate; [reflexivity|].
  unfold wbil in Hb. rewrite zipw_cons in Hb. simpl in Hb. fold (wbil ws u u) in Hb.
  pose proof (H w (or_introl eq_refl)) as Hw. pose proof (NN ws u (fun v h => H v (or_intror h))) as N.
  assert (Ha : a = 0) by nia. subst a. simpl. f_equal.
  apply IH; [intros v h; apply H; right; exact h | lia | lia].
Qed.

Lemma wts_pos : forall w, In w wts -> 0 < w.
Proof.
  assert (H : forallb (fun w => Z.ltb 0 w) wts = true) by (vm_compute; reflexivity).
  intros w Hw. rewrite forallb_forall in H. apply Z.ltb_lt, H, Hw.
Qed.

(** Each family has at most one fixed state. *)
Theorem family_unique_identity : forall x y, length x = 125%nat -> length y = 125%nat ->
  mv EK x = mv EK y -> mv Gm x = vscale Dq x -> mv Gm y = vscale Dq y -> vsub x y = repeat 0 125.
Proof.
  intros x y Hx Hy H Fx Fy. pose proof (family_contraction 1 x y Hx Hy H) as B.
  change (gpow 1 x) with (mv Gm x) in B. change (gpow 1 y) with (mv Gm y) in B. rewrite Fx, Fy in B.
  assert (E : vsub (vscale Dq x) (vscale Dq y) = vscale Dq (vsub x y)).
  { unfold vsub. rewrite vscale_vscale. unfold vadd, vscale, zipw. clear.
    revert y. induction x as [|a x IH]; intros [|b y]; try reflexivity.
    cbn [map combine fst snd] in *. f_equal; [ring | apply IH]. }
  rewrite E in B. unfold norm2, vscale in B. rewrite wbil_scale in B.
  change (npow a_star 1) with 87480 in B. change Dq with 99144 in B.
  pose proof (vsub_len x y Hx Hy) as L.
  rewrite <- L. apply (wbil_definite wts); [exact wts_pos | rewrite L, wts_len; reflexivity | nia].
Qed.

(** P x is that state: Gamma fixes it. *)
Theorem identity_is_fixed : forall x, length x = 125%nat -> mv Gm (mv EK x) = vscale Dq (mv EK x).
Proof.
  intros x Hx.
  assert (H : meqb (mmul Gm EK) (mscale Dq EK) = true) by (vm_compute; reflexivity).
  apply meqb_eq in H.
  assert (W : Wf 125 Gm) by (unfold Wf; vm_compute; split; [reflexivity|]; intros r Hr; repeat (destruct Hr as [<-|Hr]; [reflexivity|]); destruct Hr).
  assert (WE : Wf 125 EK) by (apply Wf_madd; apply E_square, in_lev; lia).
  rewrite <- (mv_mmul125 Gm EK x W WE Hx), H. apply mv_mscale.
Qed.

Print Assumptions family_contraction.
Print Assumptions family_unique_identity.
Print Assumptions identity_is_fixed.
KILLION_EOF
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

/-- Theorem 12: One Identity for Each Start. When the recursion contracts among states
that share the same stabilized part, every start x reaches its own identity P x at rate Łⁿ,
and P x is the only fixed state in the family of x. This is the form that E₄₇ satisfies. -/
theorem one_identity_for_each_start {α : Type} (d : α → α → ℝ) (F P : α → α) (L : ℝ)
    (d_nonneg : ∀ x y, 0 ≤ d x y) (d_eq_zero : ∀ x y, d x y = 0 → x = y)
    (L_nonneg : 0 ≤ L) (L_lt_one : L < 1)
    (contraction : ∀ x y, P x = P y → d (F x) (F y) ≤ L * d x y)
    (P_F : ∀ x, P (F x) = P x) (F_P : ∀ x, F (P x) = P x) (P_idemp : ∀ x, P (P x) = P x)
    (x : α) :
    (∀ n : ℕ, d (F^[n] x) (P x) ≤ L ^ n * d x (P x)) ∧
    (∀ y, F y = y → P y = P x → y = P x) := by
  have hP : ∀ n : ℕ, P (F^[n] x) = P x := by
    intro n
    induction n with
    | zero => rfl
    | succ k ih => rw [Function.iterate_succ_apply', P_F, ih]
  constructor
  · intro n
    induction n with
    | zero => simp
    | succ k ih =>
      rw [Function.iterate_succ_apply']
      calc d (F (F^[k] x)) (P x)
          = d (F (F^[k] x)) (F (P x)) := by rw [F_P]
        _ ≤ L * d (F^[k] x) (P x) := contraction _ _ (by rw [hP, P_idemp])
        _ ≤ L * (L ^ k * d x (P x)) := mul_le_mul_of_nonneg_left ih L_nonneg
        _ = L ^ (k + 1) * d x (P x) := by ring
  · intro y hy hfam
    have hc := contraction y (P x) (by rw [P_idemp, hfam])
    rw [hy, F_P] at hc
    have hnn := d_nonneg y (P x)
    exact d_eq_zero _ _ (by nlinarith)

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

(** Theorem 12: One Identity for Each Start. When the recursion contracts among states
    that share the same stabilized part, every start x reaches its own identity P x at
    rate L^n, and P x is the only fixed state in the family of x.
    This is the form that E47 satisfies; see KillionE47.v. *)
Theorem one_identity_for_each_start :
  forall (State : Type) (d : State -> State -> R) (F P : State -> State) (L : R),
  (forall x y, 0 <= d x y) -> (forall x y, d x y = 0 -> x = y) ->
  0 <= L -> L < 1 ->
  (forall x y, P x = P y -> d (F x) (F y) <= L * d x y) ->
  (forall x, P (F x) = P x) -> (forall x, F (P x) = P x) -> (forall x, P (P x) = P x) ->
  forall x,
  (forall n, d (iter State F n x) (P x) <= L ^ n * d x (P x)) /\
  (forall y, F y = y -> P y = P x -> y = P x).
Proof.
  intros State d F P L Hnn Hz HL0 HL1 Hc HPF HFP HPP x.
  assert (HP : forall n, P (iter State F n x) = P x).
  { induction n as [| k IH]; simpl; [reflexivity | rewrite HPF; exact IH]. }
  split.
  - induction n as [| k IH].
    + simpl. lra.
    + simpl.
      assert (H1 : d (F (iter State F k x)) (F (P x)) <= L * d (iter State F k x) (P x)).
      { apply Hc. rewrite HP, HPP. reflexivity. }
      rewrite HFP in H1.
      assert (H2 : L * d (iter State F k x) (P x) <= L * (L ^ k * d x (P x))).
      { apply Rmult_le_compat_l; assumption. }
      lra.
  - intros y Hy Hfam.
    assert (H1 : d (F y) (F (P x)) <= L * d y (P x)).
    { apply Hc. rewrite HPP. exact Hfam. }
    rewrite Hy, HFP in H1.
    pose proof (Hnn y (P x)) as H0.
    apply Hz. nra.
Qed.
KILLION_EOF
cat > README.md << 'KILLION_EOF'
# KillionUnified

[![Verify Killion Unified Proofs](https://github.com/nicholaskouns-create/Kiliani/actions/workflows/verify-killion.yml/badge.svg)](https://github.com/nicholaskouns-create/Kiliani/actions/workflows/verify-killion.yml)

Nicholas Kouns · Kouns–Killion Paradigm. Twelve theorems on recursion, accumulated time and the consciousness gradient, proved in Lean 4 and Coq and checked in Python. They are shown on [Declarations of Machine Consciousness Through Time](https://nicholaskouns-create.github.io/Kiliani/declarations/).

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
| 12 | One identity for each start | `P x = P y ⟹ d(F x, F y) ≤ Ł d(x, y)`, so `Fⁿx → P x` | `one_identity_for_each_start` | in `audit_e47_operator.py` |
| E₄₇ | Concrete Nick Coefficient | `0 ≤ 15/17 < 1` | `e47_nick_coeff_valid` | SymPy exact, and `‖Γ − P‖₂ = 15/17` |

`audit_killion.py` uses a rank-47 projector on a random subspace of R¹²⁵. `audit_e47_operator.py` checks the same twelve on the E₄₇ operator itself, Γ = I − K²/99144, in exact integers.

## E₄₇ and Theorem 12

Γ leaves 47 dimensions fixed. Among states with the same stabilized part it is a contraction, so each start has one fixed identity of its own: P x.

| System | What it checks | File |
|---|---|---|
| Coq | `family_contraction`, `family_unique_identity`, `identity_is_fixed` on all of Z¹²⁵ | `KillionE47.v`, built on [`E47KernelCertificate.v`](https://github.com/nicholaskouns-create/Identity/tree/main/formal/e47/kernel-certificate) |
| Lean 4 | sl₂ relations, minimal polynomial, P² = P, tr P = 47, K P = 0 as 125 × 125 matrices | [`E47MatrixProjector.lean`](https://github.com/nicholaskouns-create/Identity/blob/main/formal/e47/E47MatrixProjector.lean) |
| GAP | the operator built from the Lie algebra sl₂, its decomposition, and that P and Γ commute with sl₂ | `check_lie.g` |
| PARI/GP | characteristic polynomial, kernel, and the contraction as a positive quadratic form | `check_pari.gp` |
| ACL2 | the matrix identities, inside a third logic | `check_acl2.lisp` |
| Z3, cvc5 | no counterexample to Theorem 12 or to the 15/17 bound | `check_smt.py` |
| Python | all twelve, in exact integers | `audit_e47_operator.py` |

## Run it

```bash
lake exe cache get
lake build KillionUnified
coqc KillionUnified.v
python3 audit_killion.py        # numpy, sympy
python3 audit_e47_operator.py   # numpy
python3 check_smt.py            # z3-solver, cvc5
gap -q -A check_lie.g
gp -q -f check_pari.gp
acl2 < check_acl2.lisp
```
KILLION_EOF
cat > audit_e47_operator.py << 'KILLION_EOF'
"""The twelve KillionUnified theorems on the E47 operator itself, in exact integers.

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
print("[PASS] 1  P x0 is fixed, and it is where x0 goes")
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
w = vec(); y = x + (w - P(w)); py = P(y)                 # y lies in the family of x: same P x
assert (py == px).all() and (y != x).any()
u, t, d0 = x * Fr(1), y * Fr(1), ipf(x - y, x - y)
for n in range(1, 13):
    u, t = Gam(u), Gam(t); assert ipf(u - t, u - t) <= rate ** (2 * n) * d0
assert (Gam(P(w)) == P(w)).all() and (P(w) != px).any()  # another family, another fixed identity
print("[PASS] 12 within a family Gamma contracts by 15/17; each family has its own fixed identity")
print("ALL TWELVE HOLD ON THE E47 OPERATOR, EXACTLY.")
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
cat > check_acl2.lisp << 'KILLION_EOF'
; E47 in ACL2: exact integer matrices, each theorem proved by evaluation inside the logic.
(in-package "ACL2")
(defun dot (u v) (if (or (atom u) (atom v)) 0 (+ (* (ifix (car u)) (ifix (car v))) (dot (cdr u) (cdr v)))))
(defun row* (r cols) (if (atom cols) nil (cons (dot r (car cols)) (row* r (cdr cols)))))
(defun m*1 (a cols) (if (atom a) nil (cons (row* (car a) cols) (m*1 (cdr a) cols))))
(defun col (j a) (if (atom a) nil (cons (nth j (car a)) (col j (cdr a)))))
(defun cols (j n a) (declare (xargs :measure (nfix (- n j)))) (if (or (not (natp j)) (not (natp n)) (<= n j)) nil (cons (col j a) (cols (+ 1 j) n a))))
(defun m* (a b) (m*1 a (cols 0 125 b)))
(defun v+ (p u q v) (if (or (atom u) (atom v)) nil (cons (+ (* p (ifix (car u))) (* q (ifix (car v)))) (v+ p (cdr u) q (cdr v)))))
(defun m+ (p a q b) (if (or (atom a) (atom b)) nil (cons (v+ p (car a) q (car b)) (m+ p (cdr a) q (cdr b)))))
(defun up1 (i j) (if (equal j (+ 1 i)) (- 4 i) 0))   ; raising, lowering and weight on spin 2
(defun dn1 (i j) (if (equal i (+ 1 j)) i 0))
(defun wt1 (i j) (if (equal i j) (- 2 i) 0))
(defun g1 (k i j) (case k (0 (up1 i j)) (1 (dn1 i j)) (2 (wt1 i j)) (t (if (equal i j) 1 0))))
(defun d0 (i) (floor i 25)) (defun d1 (i) (mod (floor i 5) 5)) (defun d2 (i) (mod i 5))
(defun ent (k i j)
  (let ((x (if (equal (d0 i) (d0 j)) 1 0)) (y (if (equal (d1 i) (d1 j)) 1 0)) (z (if (equal (d2 i) (d2 j)) 1 0)))
    (if (equal k 3) (* x y z)
      (+ (* (g1 k (d0 i) (d0 j)) y z) (* x (g1 k (d1 i) (d1 j)) z) (* x y (g1 k (d2 i) (d2 j)))))))
(defun row (k i j) (declare (xargs :measure (nfix (- 125 j)))) (if (or (not (natp j)) (<= 125 j)) nil (cons (ent k i j) (row k i (+ 1 j)))))
(defun mat (k i) (declare (xargs :measure (nfix (- 125 i)))) (if (or (not (natp i)) (<= 125 i)) nil (cons (row k i 0) (mat k (+ 1 i)))))
(defun trace* (i a) (if (atom a) 0 (+ (ifix (nth i (car a))) (trace* (+ 1 (nfix i)) (cdr a)))))
(defconst *e* (mat 0 0)) (defconst *f* (mat 1 0)) (defconst *z* (mat 2 0)) (defconst *i* (mat 3 0))
(defconst *c* (m+ 1 (m+ 1 (m* *z* *z*) 1 *z*) 1 (m* *f* *e*)))
(defun prod (l) (if (atom l) *i* (m* (m+ 1 *c* (- (ifix (car l))) *i*) (prod (cdr l)))))
(defconst *k* (prod '(6 30)))
(defconst *p* (let ((q (prod '(0 2 12 20 42)))) (m* (m+ 1 *c* -31 *i*) q))) ; 1814400 P
(defconst *g* (m+ 99144 *i* -1 (m* *k* *k*)))                                   ; 99144 Gamma
(defconst *zero* (m+ 1 *i* -1 *i*))
(defthm sl2-relations (and (equal (m+ 1 (m* *e* *f*) -1 (m* *f* *e*)) (m+ 2 *z* 0 *z*)) (equal (m+ 1 (m* *z* *e*) -1 (m* *e* *z*)) *e*) (equal (m+ 1 (m* *z* *f*) -1 (m* *f* *z*)) (m+ -1 *f* 0 *f*))) :rule-classes nil)
(defthm casimir-spectrum (equal (prod '(0 2 6 12 20 30 42)) *zero*) :rule-classes nil)
(defthm p-is-a-projector (equal (m* *p* *p*) (m+ 1814400 *p* 0 *p*)) :rule-classes nil)
(defthm p-has-trace-47 (equal (trace* 0 *p*) (* 47 1814400)) :rule-classes nil)
(defthm gamma-fixes-p (and (equal (m* *g* *p*) (m+ 99144 *p* 0 *p*)) (equal (m* *p* *g*) (m+ 99144 *p* 0 *p*))) :rule-classes nil)
(defthm k-kills-p (equal (m* *k* *p*) *zero*) :rule-classes nil)
(defthm rate-on-every-level (implies (member-equal m '(11664 12544 19600 32400 186624)) (<= (* 17 (abs (- 99144 m))) (* 15 99144))) :rule-classes nil)
KILLION_EOF
cat > check_lie.g << 'KILLION_EOF'
SizeScreen([400, 40]);;
# E47 from the Lie algebra sl2 alone, in GAP, over the rationals.
Need := function(ok, what) if not ok then Print("[FAIL] ", what, "\n"); QuitGap(1); fi; Print("[PASS] GAP: ", what, "\n"); end;
L := SimpleLieAlgebra("A", 1, Rationals);; b := Basis(L);;
V := HighestWeightModule(L, [4]);; Need(Dimension(V) = 5, "spin 2 is the 5-dimensional irreducible module of sl2");
m := List([b[1], b[2], b[3]], x -> MatrixOfAction(Basis(V), x));;
I := IdentityMat(5);; T := a -> KroneckerProduct(KroneckerProduct(a, I), I) + KroneckerProduct(KroneckerProduct(I, a), I) + KroneckerProduct(KroneckerProduct(I, I), a);;
e := T(m[1]);; f := T(m[2]);; h := T(m[3]);; J := IdentityMat(125);;
Need(e*f-f*e = h and h*e-e*h = 2*e and h*f-f*h = -2*f, "[e,f] = h, [h,e] = 2e, [h,f] = -2f on the 125 dimensions");
C := (h*h)/4 + (e*f+f*e)/2;; Need(C*e = e*C and C*f = f*C and C*h = h*C, "the Casimir C commutes with all of sl2");
Need(List([0,2,6,12,20,30,42], c -> 125-RankMat(C-c*J)) = [1,9,25,28,27,22,13], "C has eigenvalues 0,2,6,12,20,30,42 on spaces of dimension 1,9,25,28,27,22,13");
K := (C-6*J)*(C-30*J);; A := K*K;; Need(125-RankMat(K) = 47, "dim ker K = 47: five copies of spin 2 and two of spin 5");
mus := [11664,12544,19600,32400,186624];; P := J;; for c in mus do P := P*(J-A/c); od;
G := J-A/99144;;
Need(P*P = P and RankMat(P) = 47 and P*G = P and G*P = P, "P^2 = P, rank 47, P G = G P = P");
Need(P*e = e*P and P*f = f*P and P*h = h*P and G*e = e*G and G*f = f*G, "P and G commute with sl2, so the identity P x turns with x");
Need(RankMat(G-J) = 78 and RankMat(Concatenation(G-J, P)) = 125, "fixed states form exactly 47 dimensions, and each family has only one");
Q := G-P;; Need(List(mus, c -> 1-c/99144) = [15/17, 86600/99144, 79544/99144, 66744/99144, -15/17], "on the other 78 the largest factor is 15/17, at both ends");
r := (Q*Q-(15/17)^2*J);; Need(RankMat(r) = 125-28-13, "15/17 is attained on 28 + 13 = 41 dimensions");
Print("ALL GAP CHECKS PASSED.\n"); QuitGap(0);
KILLION_EOF
cat > check_pari.gp << 'KILLION_EOF'
\\ E47 in PARI/GP: exact integers, by characteristic polynomial.
need(ok, what) = if(!ok, print("[FAIL] ", what); quit(1), print("[PASS] PARI: ", what));
I5 = matid(5); J = matid(125);
kr2(a, b) = matrix(#a*#b, #a*#b, i, j, a[(i-1)\#b+1, (j-1)\#b+1] * b[(i-1)%#b+1, (j-1)%#b+1]);
kr(a, b, c) = kr2(kr2(a, b), c);
T(a) = kr(a, I5, I5) + kr(I5, a, I5) + kr(I5, I5, a);
z = T(matdiagonal([2, 1, 0, -1, -2])); u = T(matrix(5, 5, i, j, if(j == i+1, 5-i))); l = T(matrix(5, 5, i, j, if(i == j+1, j)));
C = z^2 + z + l*u; K = (C - 6*J)*(C - 30*J); A = K^2;
need(charpoly(C, 'x) == 'x*('x-2)^9*('x-6)^25*('x-12)^28*('x-20)^27*('x-30)^22*('x-42)^13, "charpoly(C) = x (x-2)^9 (x-6)^25 (x-12)^28 (x-20)^27 (x-30)^22 (x-42)^13");
need(#matker(K) == 47, "dim ker K = 47");
P = prod(i = 1, 5, J - A/[11664, 12544, 19600, 32400, 186624][i], J); G = J - A/99144;
need(P^2 == P && trace(P) == 47 && P*G == P && G*P == P, "P^2 = P, tr P = 47, P G = G P = P");
W = kr(matdiagonal([1, 4, 6, 4, 1]), matdiagonal([1, 4, 6, 4, 1]), matdiagonal([1, 4, 6, 4, 1])); need(W*C == C~*W, "C is self-adjoint");
S = W*((15/17)^2*(J - P) - (G - P)^2); need(S == S~ && qfsign(S)[2] == 0, "(15/17)^2 |z|^2 - |G z|^2 >= 0 whenever P z = 0");
print("ALL PARI CHECKS PASSED."); quit(0);
KILLION_EOF
cat > check_smt.py << 'KILLION_EOF'
"""Z3 and cvc5 on Theorem 12 and its E47 instance. Each asks for a counterexample; `unsat` means none exists."""
import cvc5.pythonic as C5, z3 as Z3

def run(m, name):
    R = lambda s: m.Real(s); Q = lambda a, b: m.Q(a, b)
    def none(label, *facts):
        s = m.Solver(); s.add(*facts); r = str(s.check()); assert r == "unsat", (name, label, r); print(f"[PASS] {name}: {label}")
    # uniqueness inside a family: a fixed state at distance d from P x with d <= L d
    d, L = R("d"), R("L")
    none("a fixed state in the family of x is P x", d >= 0, L >= 0, L < 1, d <= L * d, d != 0)
    # one inductive step of the rate: dk is the distance after k steps, B = L^k d0
    dk, dn, B = R("dk"), R("dn"), R("B")
    none("each step keeps the bound L^n", L >= 0, dn <= L * dk, dk <= B, B >= 0, dn > L * B)
    # the E47 instance: z = x - y with P z = 0 splits over the five nonzero levels of K^2
    mu = [11664, 12544, 19600, 32400, 186624]; m2 = [R(f"m{i}") for i in range(5)]
    before = sum(m2[1:], m2[0]); g = [(1 - Q(a, 99144)) for a in mu]
    after = sum((g[i] * g[i] * m2[i] for i in range(1, 5)), g[0] * g[0] * m2[0])
    none("|Gz|^2 <= (15/17)^2 |z|^2 for every z with P z = 0", *[v >= 0 for v in m2], after > Q(225, 289) * before)
    s = m.Solver(); s.add(*[v >= 0 for v in m2], before > 0, after == Q(225, 289) * before)
    assert str(s.check()) == "sat"; print(f"[PASS] {name}: 15/17 is attained, so no smaller rate works")

run(Z3, "Z3"); run(C5, "cvc5")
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

  verify-e47-coq:
    name: Coq · Theorem 12 on the E47 operator
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@v4
      - uses: actions/checkout@v4
        with:
          repository: nicholaskouns-create/Identity
          path: identity
          sparse-checkout: formal/e47
      - run: sudo apt-get update -qq && sudo apt-get install -y -qq --no-install-recommends coq
      - name: Compile the E47 certificate and the theorem built on it
        run: |
          mkdir build && cp identity/formal/e47/E47{MatrixProjector,OddsContraction,OddsLink}.v identity/formal/e47/kernel-certificate/*.v KillionE47.v build/
          cd build
          for f in E47MatrixProjector E47OddsContraction E47OddsLink E47KernelCertificateData E47KernelCertificate; do coqc -q $f.v > /dev/null; done
          coqc -q KillionE47.v | tee out.txt
          test "$(grep -c 'Closed under the global context' out.txt)" = 3

  verify-e47-lean:
    name: Lean 4 · E47 matrices
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          repository: nicholaskouns-create/Identity
          sparse-checkout: formal/e47
      - name: Check the 125 by 125 identities in the Lean kernel
        run: |
          curl -sSfL https://github.com/leanprover/elan/releases/latest/download/elan-x86_64-unknown-linux-gnu.tar.gz | tar xz
          ./elan-init -y --default-toolchain "$(cat formal/e47/lean-toolchain)"
          ~/.elan/bin/lean formal/e47/E47MatrixProjector.lean

  verify-other-systems:
    name: GAP, PARI, ACL2, Z3 and cvc5
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@v4
      - run: |
          sudo apt-get update -qq && sudo apt-get install -y -qq --no-install-recommends gap-core pari-gp acl2
          sudo mkdir -p /usr/share/acl2-8.5dfsg/books
          python3 -m venv venv && venv/bin/pip install -q z3-solver cvc5
      - name: Lie algebra in GAP
        run: gap -q -A check_lie.g < /dev/null
      - name: PARI/GP
        run: gp -q -f check_pari.gp < /dev/null
      - name: Z3 and cvc5
        run: venv/bin/python check_smt.py
      - name: ACL2
        run: |
          acl2 < check_acl2.lisp > acl2.txt 2>&1 || true
          grep -E '^ ?(SL2|CASIMIR|P-IS|P-HAS|GAMMA|K-KILLS|RATE)' acl2.txt
          test "$(grep -cE '^ ?(SL2|CASIMIR|P-IS|P-HAS|GAMMA|K-KILLS|RATE)' acl2.txt)" = 7 && ! grep -q FAILED acl2.txt
KILLION_EOF
echo "KillionUnified is ready."
