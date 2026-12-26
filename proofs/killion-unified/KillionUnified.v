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
