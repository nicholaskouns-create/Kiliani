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
