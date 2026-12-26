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
