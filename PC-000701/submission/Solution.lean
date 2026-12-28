import Mathlib

open scoped BigOperators

set_option autoImplicit false

namespace PC000701

abbrev PhaseSpace := (Fin 2 → ℝ) × (Fin 2 → ℝ)

def Nonresonant (ω : Fin 2 → ℝ) : Prop :=
  ∀ k : Fin 2 → ℤ, k ≠ 0 → (∑ i : Fin 2, (k i : ℝ) * ω i) ≠ 0

/-- The Hessian at zero of the two quadratic oscillator terms. -/
def HasOscillatorHessian (H : PhaseSpace → ℝ) (ω : Fin 2 → ℝ) : Prop :=
  ∀ u v : PhaseSpace,
    fderiv ℝ (fderiv ℝ H) (0 : PhaseSpace) u v =
      ∑ i : Fin 2, ω i * (u.1 i * v.1 i + u.2 i * v.2 i)

/-- The canonical convention is `(q̇, ṗ) = (∂H/∂p, -∂H/∂q)`. -/
noncomputable def hamiltonianField (H : PhaseSpace → ℝ) (z : PhaseSpace) : PhaseSpace :=
  let dH := fderiv ℝ H z
  (fun i => dH (0, Pi.single i 1), fun i => -dH (Pi.single i 1, 0))

/-- A single escape radius works for arbitrarily small starting distances. -/
def UnstableOn (H : PhaseSpace → ℝ) (r : ℝ) : Prop :=
  ∃ ε ∈ Set.Ioo (0 : ℝ) r, ∀ δ > 0,
    ∃ T > 0, ∃ γ : ℝ → PhaseSpace,
      ‖γ 0‖ < δ ∧ ε ≤ ‖γ T‖ ∧
      ∀ t ∈ Set.Icc 0 T,
        γ t ∈ Metric.ball (0 : PhaseSpace) r ∧
          HasDerivWithinAt γ (hamiltonianField H (γ t)) (Set.Icc 0 T) t

end PC000701

namespace PC000701Proof

open PC000701

/-! ## Section 1: Coordinates, Basis Vectors, Norms, Actions, and Clamping -/

def eQ (i : Fin 2) : PhaseSpace := (Pi.single i 1, 0)
def eP (i : Fin 2) : PhaseSpace := (0, Pi.single i 1)

noncomputable def dQ (i : Fin 2) (F : PhaseSpace → ℝ) (z : PhaseSpace) : ℝ :=
  fderiv ℝ F z (eQ i)

noncomputable def dP (i : Fin 2) (F : PhaseSpace → ℝ) (z : PhaseSpace) : ℝ :=
  fderiv ℝ F z (eP i)

lemma phaseSpace_decomp (v : PhaseSpace) :
    v = v.1 0 • eQ 0 + v.1 1 • eQ 1 + v.2 0 • eP 0 + v.2 1 • eP 1 := by
  ext i <;> fin_cases i <;> simp [eQ, eP]

lemma norm_eQ (i : Fin 2) : ‖eQ i‖ = 1 := by
  simp [eQ, Prod.norm_def, Pi.norm_single]

lemma norm_eP (i : Fin 2) : ‖eP i‖ = 1 := by
  simp [eP, Prod.norm_def, Pi.norm_single]

lemma abs_fst_le_norm (z : PhaseSpace) (i : Fin 2) : |z.1 i| ≤ ‖z‖ := by
  calc |z.1 i| = ‖z.1 i‖ := (Real.norm_eq_abs _).symm
    _ ≤ ‖z.1‖ := norm_le_pi_norm z.1 i
    _ ≤ ‖z‖ := le_max_left _ _

lemma abs_snd_le_norm (z : PhaseSpace) (i : Fin 2) : |z.2 i| ≤ ‖z‖ := by
  calc |z.2 i| = ‖z.2 i‖ := (Real.norm_eq_abs _).symm
    _ ≤ ‖z.2‖ := norm_le_pi_norm z.2 i
    _ ≤ ‖z‖ := le_max_right _ _

lemma norm_le_iff_coords (z : PhaseSpace) {B : ℝ} (hB : 0 ≤ B) :
    ‖z‖ ≤ B ↔ (∀ i, |z.1 i| ≤ B) ∧ (∀ i, |z.2 i| ≤ B) := by
  simp only [Prod.norm_def, max_le_iff, pi_norm_le_iff_of_nonneg hB, Real.norm_eq_abs]

lemma clm_apply_decomp (L : PhaseSpace →L[ℝ] ℝ) (v : PhaseSpace) :
    L v = v.1 0 * L (eQ 0) + v.1 1 * L (eQ 1) + v.2 0 * L (eP 0) + v.2 1 * L (eP 1) := by
  conv_lhs => rw [phaseSpace_decomp v]
  simp only [map_add, map_smul, smul_eq_mul]

lemma clm_norm_le_four_mul (L : PhaseSpace →L[ℝ] ℝ) {M : ℝ} (hM : 0 ≤ M)
    (hQ : ∀ i, |L (eQ i)| ≤ M) (hP : ∀ i, |L (eP i)| ≤ M) :
    ‖L‖ ≤ 4 * M := by
  refine ContinuousLinearMap.opNorm_le_bound L (by linarith) fun v => ?_
  rw [clm_apply_decomp L v, Real.norm_eq_abs]
  have h1 := abs_fst_le_norm v 0
  have h2 := abs_fst_le_norm v 1
  have h3 := abs_snd_le_norm v 0
  have h4 := abs_snd_le_norm v 1
  calc |v.1 0 * L (eQ 0) + v.1 1 * L (eQ 1) + v.2 0 * L (eP 0) + v.2 1 * L (eP 1)|
      ≤ |v.1 0 * L (eQ 0)| + |v.1 1 * L (eQ 1)| + |v.2 0 * L (eP 0)| + |v.2 1 * L (eP 1)| := by
        linarith [abs_add_le (v.1 0 * L (eQ 0) + v.1 1 * L (eQ 1) + v.2 0 * L (eP 0)) (v.2 1 * L (eP 1)),
                  abs_add_le (v.1 0 * L (eQ 0) + v.1 1 * L (eQ 1)) (v.2 0 * L (eP 0)),
                  abs_add_le (v.1 0 * L (eQ 0)) (v.1 1 * L (eQ 1))]
    _ = |v.1 0| * |L (eQ 0)| + |v.1 1| * |L (eQ 1)| + |v.2 0| * |L (eP 0)| + |v.2 1| * |L (eP 1)| := by
        simp only [abs_mul]
    _ ≤ ‖v‖ * M + ‖v‖ * M + ‖v‖ * M + ‖v‖ * M := by
        gcongr
        · exact hQ 0
        · exact hQ 1
        · exact hP 0
        · exact hP 1
    _ = 4 * M * ‖v‖ := by ring

/-- Action coordinates `I₁ = (q₀² + p₀²)/2`, `I₂ = (q₁² + p₁²)/2`. -/
noncomputable def I1 (z : PhaseSpace) : ℝ := ((z.1 0) ^ 2 + (z.2 0) ^ 2) / 2
noncomputable def I2 (z : PhaseSpace) : ℝ := ((z.1 1) ^ 2 + (z.2 1) ^ 2) / 2

lemma I1_nonneg (z : PhaseSpace) : 0 ≤ I1 z := by
  unfold I1; positivity

lemma I2_nonneg (z : PhaseSpace) : 0 ≤ I2 z := by
  unfold I2; positivity

lemma I1_le_norm_sq (z : PhaseSpace) : I1 z ≤ ‖z‖ ^ 2 := by
  have h1 : (z.1 0) ^ 2 ≤ ‖z‖ ^ 2 := by
    rw [← sq_abs (z.1 0)]
    exact pow_le_pow_left₀ (abs_nonneg _) (abs_fst_le_norm z 0) 2
  have h2 : (z.2 0) ^ 2 ≤ ‖z‖ ^ 2 := by
    rw [← sq_abs (z.2 0)]
    exact pow_le_pow_left₀ (abs_nonneg _) (abs_snd_le_norm z 0) 2
  unfold I1; linarith

lemma I2_le_norm_sq (z : PhaseSpace) : I2 z ≤ ‖z‖ ^ 2 := by
  have h1 : (z.1 1) ^ 2 ≤ ‖z‖ ^ 2 := by
    rw [← sq_abs (z.1 1)]
    exact pow_le_pow_left₀ (abs_nonneg _) (abs_fst_le_norm z 1) 2
  have h2 : (z.2 1) ^ 2 ≤ ‖z‖ ^ 2 := by
    rw [← sq_abs (z.2 1)]
    exact pow_le_pow_left₀ (abs_nonneg _) (abs_snd_le_norm z 1) 2
  unfold I2; linarith

lemma abs_le_of_sq_le {x B : ℝ} (hB : 0 ≤ B) (h : x ^ 2 ≤ B ^ 2) : |x| ≤ B := by
  have h1 : |x| ^ 2 ≤ B ^ 2 := by simpa [sq_abs] using h
  nlinarith [abs_nonneg x]

lemma norm_le_of_I1_I2_le (z : PhaseSpace) {B : ℝ} (hB : 0 ≤ B)
    (h1 : I1 z ≤ B ^ 2 / 2) (h2 : I2 z ≤ B ^ 2 / 2) : ‖z‖ ≤ B := by
  rw [norm_le_iff_coords z hB]
  constructor
  · intro i; fin_cases i
    · exact abs_le_of_sq_le hB (by change (z.1 0) ^ 2 ≤ B ^ 2; unfold I1 at h1; nlinarith [sq_nonneg (z.2 0)])
    · exact abs_le_of_sq_le hB (by change (z.1 1) ^ 2 ≤ B ^ 2; unfold I2 at h2; nlinarith [sq_nonneg (z.2 1)])
  · intro i; fin_cases i
    · exact abs_le_of_sq_le hB (by change (z.2 0) ^ 2 ≤ B ^ 2; unfold I1 at h1; nlinarith [sq_nonneg (z.1 0)])
    · exact abs_le_of_sq_le hB (by change (z.2 1) ^ 2 ≤ B ^ 2; unfold I2 at h2; nlinarith [sq_nonneg (z.1 1)])

lemma le_norm_of_sq_le_I2 (z : PhaseSpace) {c : ℝ} (h : c ^ 2 ≤ I2 z) :
    c ≤ ‖z‖ := by
  have h2 : c ^ 2 ≤ ‖z‖ ^ 2 := h.trans (I2_le_norm_sq z)
  nlinarith [norm_nonneg z]

/-- Coordinatewise clamping to `[-R, R]` is 1-Lipschitz on `PhaseSpace`. -/
def clampCoord (R x : ℝ) : ℝ := max (-R) (min R x)

def clampBox (R : ℝ) (z : PhaseSpace) : PhaseSpace :=
  (fun i => clampCoord R (z.1 i), fun i => clampCoord R (z.2 i))

lemma abs_clampCoord_le {R : ℝ} (hR : 0 ≤ R) (x : ℝ) : |clampCoord R x| ≤ R := by
  rw [abs_le]
  unfold clampCoord
  exact ⟨le_max_left _ _, max_le (by linarith) (min_le_left _ _)⟩

lemma clampCoord_eq_self {R x : ℝ} (hx : |x| ≤ R) : clampCoord R x = x := by
  rw [abs_le] at hx
  unfold clampCoord
  rw [min_eq_right hx.2, max_eq_right hx.1]

lemma abs_clampCoord_sub_le (R x y : ℝ) : |clampCoord R x - clampCoord R y| ≤ |x - y| := by
  unfold clampCoord
  have h1 : |max (-R) (min R x) - max (-R) (min R y)| ≤ |min R x - min R y| := by
    rcases le_total (-R) (min R x) with hx | hx <;>
    rcases le_total (-R) (min R y) with hy | hy <;>
    simp only [max_eq_right, max_eq_left, hx, hy, sub_self, abs_zero]
    · exact le_rfl
    · rw [abs_of_nonneg (by linarith), abs_of_nonneg (by linarith)]; linarith
    · rw [abs_of_nonpos (by linarith), abs_of_nonpos (by linarith)]; linarith
    · exact abs_nonneg _
  have h2 : |min R x - min R y| ≤ |x - y| := by
    rcases le_total R x with hx | hx <;>
    rcases le_total R y with hy | hy <;>
    simp only [min_eq_left, min_eq_right, hx, hy, sub_self, abs_zero]
    · exact abs_nonneg _
    · rw [abs_of_nonneg (by linarith), abs_of_nonneg (by linarith)]; linarith
    · rw [abs_of_nonpos (by linarith), abs_of_nonpos (by linarith)]; linarith
    · exact le_rfl
  exact h1.trans h2

lemma norm_clampBox_le {R : ℝ} (hR : 0 ≤ R) (z : PhaseSpace) : ‖clampBox R z‖ ≤ R := by
  rw [norm_le_iff_coords _ hR]
  exact ⟨fun i => abs_clampCoord_le hR (z.1 i), fun i => abs_clampCoord_le hR (z.2 i)⟩

lemma clampBox_eq_self {R : ℝ} {z : PhaseSpace} (hz : ‖z‖ ≤ R) : clampBox R z = z := by
  ext i
  · exact clampCoord_eq_self ((abs_fst_le_norm z i).trans hz)
  · exact clampCoord_eq_self ((abs_snd_le_norm z i).trans hz)

lemma lipschitzWith_clampBox (R : ℝ) : LipschitzWith 1 (clampBox R) := by
  refine LipschitzWith.of_dist_le_mul fun x y => ?_
  simp only [NNReal.coe_one, one_mul, dist_eq_norm]
  rw [norm_le_iff_coords _ (norm_nonneg (x - y))]
  constructor
  · intro i
    calc |clampCoord R (x.1 i) - clampCoord R (y.1 i)| ≤ |x.1 i - y.1 i| :=
          abs_clampCoord_sub_le R (x.1 i) (y.1 i)
      _ = |(x - y).1 i| := rfl
      _ ≤ ‖x - y‖ := abs_fst_le_norm (x - y) i
  · intro i
    calc |clampCoord R (x.2 i) - clampCoord R (y.2 i)| ≤ |x.2 i - y.2 i| :=
          abs_clampCoord_sub_le R (x.2 i) (y.2 i)
      _ = |(x - y).2 i| := rfl
      _ ≤ ‖x - y‖ := abs_snd_le_norm (x - y) i

/-! ## Section 2: Poisson Bracket, Conservation of Energy, and Jacobi Identity -/

noncomputable def poisson (F G : PhaseSpace → ℝ) (z : PhaseSpace) : ℝ :=
  fderiv ℝ F z (hamiltonianField G z)

lemma hamiltonianField_eq_coords (G : PhaseSpace → ℝ) (z : PhaseSpace) :
    hamiltonianField G z = (fun i => dP i G z, fun i => -dQ i G z) := rfl

lemma poisson_eq_coords (F G : PhaseSpace → ℝ) (z : PhaseSpace) :
    poisson F G z =
      (dQ 0 F z * dP 0 G z - dP 0 F z * dQ 0 G z) +
      (dQ 1 F z * dP 1 G z - dP 1 F z * dQ 1 G z) := by
  unfold poisson
  rw [clm_apply_decomp (fderiv ℝ F z) (hamiltonianField G z)]
  simp only [hamiltonianField_eq_coords, dQ, dP]
  ring

lemma poisson_antisymm (F G : PhaseSpace → ℝ) (z : PhaseSpace) :
    poisson F G z = -poisson G F z := by
  rw [poisson_eq_coords F G z, poisson_eq_coords G F z]; ring

lemma poisson_self (F : PhaseSpace → ℝ) (z : PhaseSpace) :
    poisson F F z = 0 := by
  rw [poisson_eq_coords]; ring

lemma poisson_add_left {F₁ F₂ G : PhaseSpace → ℝ} {z : PhaseSpace}
    (h1 : DifferentiableAt ℝ F₁ z) (h2 : DifferentiableAt ℝ F₂ z) :
    poisson (fun w => F₁ w + F₂ w) G z = poisson F₁ G z + poisson F₂ G z := by
  unfold poisson
  rw [fderiv_fun_add h1 h2]
  rfl

lemma poisson_sub_left {F₁ F₂ G : PhaseSpace → ℝ} {z : PhaseSpace}
    (h1 : DifferentiableAt ℝ F₁ z) (h2 : DifferentiableAt ℝ F₂ z) :
    poisson (fun w => F₁ w - F₂ w) G z = poisson F₁ G z - poisson F₂ G z := by
  unfold poisson
  rw [fderiv_fun_sub h1 h2]
  rfl

lemma poisson_const_mul_left {c : ℝ} {F G : PhaseSpace → ℝ} {z : PhaseSpace}
    (hF : DifferentiableAt ℝ F z) :
    poisson (fun w => c * F w) G z = c * poisson F G z := by
  unfold poisson
  rw [fderiv_const_mul hF]
  rfl

lemma poisson_add_right {F G₁ G₂ : PhaseSpace → ℝ} {z : PhaseSpace}
    (h1 : DifferentiableAt ℝ G₁ z) (h2 : DifferentiableAt ℝ G₂ z) :
    poisson F (fun w => G₁ w + G₂ w) z = poisson F G₁ z + poisson F G₂ z := by
  rw [poisson_antisymm, poisson_add_left h1 h2, poisson_antisymm G₁, poisson_antisymm G₂]; ring

lemma poisson_sub_right {F G₁ G₂ : PhaseSpace → ℝ} {z : PhaseSpace}
    (h1 : DifferentiableAt ℝ G₁ z) (h2 : DifferentiableAt ℝ G₂ z) :
    poisson F (fun w => G₁ w - G₂ w) z = poisson F G₁ z - poisson F G₂ z := by
  rw [poisson_antisymm, poisson_sub_left h1 h2, poisson_antisymm G₁, poisson_antisymm G₂]; ring

lemma poisson_const_mul_right {c : ℝ} {F G : PhaseSpace → ℝ} {z : PhaseSpace}
    (hG : DifferentiableAt ℝ G z) :
    poisson F (fun w => c * G w) z = c * poisson F G z := by
  rw [poisson_antisymm, poisson_const_mul_left hG, poisson_antisymm G]; ring

lemma poisson_mul_left {F₁ F₂ G : PhaseSpace → ℝ} {z : PhaseSpace}
    (h1 : DifferentiableAt ℝ F₁ z) (h2 : DifferentiableAt ℝ F₂ z) :
    poisson (fun w => F₁ w * F₂ w) G z = F₁ z * poisson F₂ G z + F₂ z * poisson F₁ G z := by
  unfold poisson
  rw [fderiv_fun_mul h1 h2]
  simp only [add_apply, smul_apply, smul_eq_mul]

lemma hasFDerivAt_fun_inv {F : PhaseSpace → ℝ} {F' : PhaseSpace →L[ℝ] ℝ} {z : PhaseSpace}
    (hF : HasFDerivAt F F' z) (hne : F z ≠ 0) :
    HasFDerivAt (fun w => (F w)⁻¹) ((-(F z ^ 2)⁻¹) • F') z :=
  (hasDerivAt_inv hne).comp_hasFDerivAt z hF

lemma hasFDerivAt_fun_div {F₁ F₂ : PhaseSpace → ℝ} {F₁' F₂' : PhaseSpace →L[ℝ] ℝ} {z : PhaseSpace}
    (h1 : HasFDerivAt F₁ F₁' z) (h2 : HasFDerivAt F₂ F₂' z) (hne : F₂ z ≠ 0) :
    HasFDerivAt (fun w => F₁ w / F₂ w)
      ((1 / F₂ z) • F₁' - (F₁ z / (F₂ z) ^ 2) • F₂') z := by
  have hm := h1.fun_mul (hasFDerivAt_fun_inv h2 hne)
  have hf : (fun w => F₁ w * (F₂ w)⁻¹) = fun w => F₁ w / F₂ w := by ext w; rw [div_eq_mul_inv]
  have hd : F₁ z • (-(F₂ z ^ 2)⁻¹) • F₂' + (F₂ z)⁻¹ • F₁' =
      (1 / F₂ z) • F₁' - (F₁ z / (F₂ z) ^ 2) • F₂' := by
    refine ContinuousLinearMap.ext fun v => ?_
    simp only [add_apply, sub_apply,
      smul_apply, smul_eq_mul]
    field_simp [hne]
    ring
  rwa [hf, hd] at hm

lemma poisson_div_left {F₁ F₂ G : PhaseSpace → ℝ} {z : PhaseSpace}
    (h1 : DifferentiableAt ℝ F₁ z) (h2 : DifferentiableAt ℝ F₂ z) (hne : F₂ z ≠ 0) :
    poisson (fun w => F₁ w / F₂ w) G z =
      (poisson F₁ G z * F₂ z - F₁ z * poisson F₂ G z) / (F₂ z) ^ 2 := by
  unfold poisson
  rw [(hasFDerivAt_fun_div h1.hasFDerivAt h2.hasFDerivAt hne).fderiv]
  simp only [sub_apply, smul_apply, smul_eq_mul]
  field_simp [hne]

lemma poisson_finset_sum_left {ι : Type*} (s : Finset ι) {F : ι → PhaseSpace → ℝ}
    {G : PhaseSpace → ℝ} {z : PhaseSpace} (hF : ∀ i ∈ s, DifferentiableAt ℝ (F i) z) :
    poisson (fun w => ∑ i ∈ s, F i w) G z = ∑ i ∈ s, poisson (F i) G z := by
  unfold poisson
  rw [fderiv_fun_sum hF]
  simp

lemma poisson_finset_sum_right {ι : Type*} (s : Finset ι) {F : PhaseSpace → ℝ}
    {G : ι → PhaseSpace → ℝ} {z : PhaseSpace} (hG : ∀ i ∈ s, DifferentiableAt ℝ (G i) z) :
    poisson F (fun w => ∑ i ∈ s, G i w) z = ∑ i ∈ s, poisson F (G i) z := by
  rw [poisson_antisymm, poisson_finset_sum_left s hG, ← Finset.sum_neg_distrib]
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [poisson_antisymm F (G i) z]

lemma abs_poisson_le {F G : PhaseSpace → ℝ} {z : PhaseSpace} {MF MG : ℝ}
    (hMF : 0 ≤ MF)
    (hFQ : ∀ i, |dQ i F z| ≤ MF) (hFP : ∀ i, |dP i F z| ≤ MF)
    (hGQ : ∀ i, |dQ i G z| ≤ MG) (hGP : ∀ i, |dP i G z| ≤ MG) :
    |poisson F G z| ≤ 4 * MF * MG := by
  rw [poisson_eq_coords]
  have b1 : |dQ 0 F z * dP 0 G z - dP 0 F z * dQ 0 G z| ≤ 2 * MF * MG := by
    calc |dQ 0 F z * dP 0 G z - dP 0 F z * dQ 0 G z|
        ≤ |dQ 0 F z * dP 0 G z| + |dP 0 F z * dQ 0 G z| := abs_sub _ _
      _ = |dQ 0 F z| * |dP 0 G z| + |dP 0 F z| * |dQ 0 G z| := by simp [abs_mul]
      _ ≤ MF * MG + MF * MG := by gcongr; exact hFQ 0; exact hGP 0; exact hFP 0; exact hGQ 0
      _ = 2 * MF * MG := by ring
  have b2 : |dQ 1 F z * dP 1 G z - dP 1 F z * dQ 1 G z| ≤ 2 * MF * MG := by
    calc |dQ 1 F z * dP 1 G z - dP 1 F z * dQ 1 G z|
        ≤ |dQ 1 F z * dP 1 G z| + |dP 1 F z * dQ 1 G z| := abs_sub _ _
      _ = |dQ 1 F z| * |dP 1 G z| + |dP 1 F z| * |dQ 1 G z| := by simp [abs_mul]
      _ ≤ MF * MG + MF * MG := by gcongr; exact hFQ 1; exact hGP 1; exact hFP 1; exact hGQ 1
      _ = 2 * MF * MG := by ring
  linarith [abs_add_le (dQ 0 F z * dP 0 G z - dP 0 F z * dQ 0 G z)
                       (dQ 1 F z * dP 1 G z - dP 1 F z * dQ 1 G z)]

/-- Chain rule along a Hamiltonian trajectory. -/
lemma hasDerivWithinAt_comp_hamiltonian {H F : PhaseSpace → ℝ} {γ : ℝ → PhaseSpace}
    {s : Set ℝ} {t : ℝ}
    (hγ : HasDerivWithinAt γ (hamiltonianField H (γ t)) s t)
    (hF : DifferentiableAt ℝ F (γ t)) :
    HasDerivWithinAt (fun u => F (γ u)) (poisson F H (γ t)) s t :=
  hF.hasFDerivAt.comp_hasDerivWithinAt t hγ

/-- Conservation of energy along any Hamiltonian trajectory on an interval. -/
lemma hamiltonian_const_on_Icc {H : PhaseSpace → ℝ} {γ : ℝ → PhaseSpace} {a b : ℝ}
    (hγ : ∀ t ∈ Set.Icc a b, HasDerivWithinAt γ (hamiltonianField H (γ t)) (Set.Icc a b) t)
    (hH : ∀ t ∈ Set.Icc a b, DifferentiableAt ℝ H (γ t))
    {t : ℝ} (ht : t ∈ Set.Icc a b) :
    H (γ t) = H (γ a) := by
  rcases eq_or_lt_of_le (ht.1.trans ht.2) with rfl | hab
  · have : t = a := le_antisymm ht.2 ht.1
    rw [this]
  · have hderiv : ∀ u ∈ Set.Icc a b, HasDerivWithinAt (fun s => H (γ s)) 0 (Set.Icc a b) u := by
      intro u hu
      simpa only [poisson_self] using hasDerivWithinAt_comp_hamiltonian (hγ u hu) (hH u hu)
    exact (convex_Icc a b).is_const_of_fderivWithin_eq_zero
      (fun u hu => (hderiv u hu).differentiableWithinAt)
      (fun u hu => by
        rw [(hderiv u hu).hasFDerivWithinAt.fderivWithin (uniqueDiffOn_Icc hab u hu)]
        simp)
      ht (Set.left_mem_Icc.mpr hab.le)

/-- Quotient reduction for `H = L / D` on the level set `H z = E`. -/
lemma fderiv_div_on_level {L D : PhaseSpace → ℝ} {E : ℝ} {z : PhaseSpace}
    (hL : DifferentiableAt ℝ L z) (hD : DifferentiableAt ℝ D z)
    (hDne : D z ≠ 0) (hlevel : L z / D z = E) :
    fderiv ℝ (fun w => L w / D w) z =
      (1 / D z) • fderiv ℝ (fun w => L w - E * D w) z := by
  have hLz : L z = E * D z := (div_eq_iff hDne).mp hlevel
  rw [(hasFDerivAt_fun_div hL.hasFDerivAt hD.hasFDerivAt hDne).fderiv,
      fderiv_fun_sub hL (hD.const_mul E), fderiv_const_mul hD, hLz]
  refine ContinuousLinearMap.ext fun v => ?_
  simp only [smul_apply, sub_apply, smul_eq_mul]
  field_simp [hDne]

lemma poisson_div_on_level {F L D : PhaseSpace → ℝ} {E : ℝ} {z : PhaseSpace}
    (hL : DifferentiableAt ℝ L z) (hD : DifferentiableAt ℝ D z)
    (hDne : D z ≠ 0) (hlevel : L z / D z = E) :
    poisson F (fun w => L w / D w) z =
      (1 / D z) * poisson F (fun w => L w - E * D w) z := by
  have hf := fderiv_div_on_level hL hD hDne hlevel
  unfold poisson
  have hfield : hamiltonianField (fun w => L w / D w) z =
      (1 / D z) • hamiltonianField (fun w => L w - E * D w) z := by
    unfold hamiltonianField
    rw [hf]
    ext i <;> simp [smul_eq_mul]
  rw [hfield, map_smul, smul_eq_mul]

/-- Partial derivative of `dQ` / `dP` for `C^2` functions equals second `fderiv`. -/
lemma hasFDerivAt_dQ {F : PhaseSpace → ℝ} {z : PhaseSpace}
    (hF : ContDiffAt ℝ 2 F z) (i : Fin 2) :
    HasFDerivAt (dQ i F) ((fderiv ℝ (fderiv ℝ F) z).flip (eQ i)) z := by
  have h1 : DifferentiableAt ℝ (fderiv ℝ F) z :=
    (hF.fderiv_right (m := 1) (by norm_num)).differentiableAt (by norm_num)
  exact (ContinuousLinearMap.apply ℝ ℝ (eQ i)).hasFDerivAt.comp z h1.hasFDerivAt

lemma hasFDerivAt_dP {F : PhaseSpace → ℝ} {z : PhaseSpace}
    (hF : ContDiffAt ℝ 2 F z) (i : Fin 2) :
    HasFDerivAt (dP i F) ((fderiv ℝ (fderiv ℝ F) z).flip (eP i)) z := by
  have h1 : DifferentiableAt ℝ (fderiv ℝ F) z :=
    (hF.fderiv_right (m := 1) (by norm_num)).differentiableAt (by norm_num)
  exact (ContinuousLinearMap.apply ℝ ℝ (eP i)).hasFDerivAt.comp z h1.hasFDerivAt

lemma dQ_poisson_eq {A B : PhaseSpace → ℝ} {z : PhaseSpace}
    (hA : ContDiffAt ℝ 2 A z) (hB : ContDiffAt ℝ 2 B z) (i : Fin 2) :
    dQ i (poisson A B) z =
      ((fderiv ℝ (fderiv ℝ A) z (eQ i) (eQ 0) * dP 0 B z + dQ 0 A z * fderiv ℝ (fderiv ℝ B) z (eQ i) (eP 0)) -
       (fderiv ℝ (fderiv ℝ A) z (eQ i) (eP 0) * dQ 0 B z + dP 0 A z * fderiv ℝ (fderiv ℝ B) z (eQ i) (eQ 0))) +
      ((fderiv ℝ (fderiv ℝ A) z (eQ i) (eQ 1) * dP 1 B z + dQ 1 A z * fderiv ℝ (fderiv ℝ B) z (eQ i) (eP 1)) -
       (fderiv ℝ (fderiv ℝ A) z (eQ i) (eP 1) * dQ 1 B z + dP 1 A z * fderiv ℝ (fderiv ℝ B) z (eQ i) (eQ 1))) := by
  have hfun : poisson A B =
      (dQ 0 A * dP 0 B - dP 0 A * dQ 0 B) + (dQ 1 A * dP 1 B - dP 1 A * dQ 1 B) :=
    funext (poisson_eq_coords A B)
  have hA0Q := hasFDerivAt_dQ hA 0; have hA1Q := hasFDerivAt_dQ hA 1
  have hA0P := hasFDerivAt_dP hA 0; have hA1P := hasFDerivAt_dP hA 1
  have hB0Q := hasFDerivAt_dQ hB 0; have hB1Q := hasFDerivAt_dQ hB 1
  have hB0P := hasFDerivAt_dP hB 0; have hB1P := hasFDerivAt_dP hB 1
  have hd := ((hA0Q.mul hB0P).sub (hA0P.mul hB0Q)).add ((hA1Q.mul hB1P).sub (hA1P.mul hB1Q))
  unfold dQ
  rw [hfun, hd.fderiv]
  simp only [add_apply, sub_apply,
    smul_apply, ContinuousLinearMap.flip_apply, smul_eq_mul, dQ, dP]
  ring

lemma dP_poisson_eq {A B : PhaseSpace → ℝ} {z : PhaseSpace}
    (hA : ContDiffAt ℝ 2 A z) (hB : ContDiffAt ℝ 2 B z) (i : Fin 2) :
    dP i (poisson A B) z =
      ((fderiv ℝ (fderiv ℝ A) z (eP i) (eQ 0) * dP 0 B z + dQ 0 A z * fderiv ℝ (fderiv ℝ B) z (eP i) (eP 0)) -
       (fderiv ℝ (fderiv ℝ A) z (eP i) (eP 0) * dQ 0 B z + dP 0 A z * fderiv ℝ (fderiv ℝ B) z (eP i) (eQ 0))) +
      ((fderiv ℝ (fderiv ℝ A) z (eP i) (eQ 1) * dP 1 B z + dQ 1 A z * fderiv ℝ (fderiv ℝ B) z (eP i) (eP 1)) -
       (fderiv ℝ (fderiv ℝ A) z (eP i) (eP 1) * dQ 1 B z + dP 1 A z * fderiv ℝ (fderiv ℝ B) z (eP i) (eQ 1))) := by
  have hfun : poisson A B =
      (dQ 0 A * dP 0 B - dP 0 A * dQ 0 B) + (dQ 1 A * dP 1 B - dP 1 A * dQ 1 B) :=
    funext (poisson_eq_coords A B)
  have hA0Q := hasFDerivAt_dQ hA 0; have hA1Q := hasFDerivAt_dQ hA 1
  have hA0P := hasFDerivAt_dP hA 0; have hA1P := hasFDerivAt_dP hA 1
  have hB0Q := hasFDerivAt_dQ hB 0; have hB1Q := hasFDerivAt_dQ hB 1
  have hB0P := hasFDerivAt_dP hB 0; have hB1P := hasFDerivAt_dP hB 1
  have hd := ((hA0Q.mul hB0P).sub (hA0P.mul hB0Q)).add ((hA1Q.mul hB1P).sub (hA1P.mul hB1Q))
  unfold dP
  rw [hfun, hd.fderiv]
  simp only [add_apply, sub_apply,
    smul_apply, ContinuousLinearMap.flip_apply, smul_eq_mul, dQ, dP]
  ring

/-- The Jacobi identity for `C^2` functions on `PhaseSpace`. -/
lemma poisson_jacobi {F G K : PhaseSpace → ℝ} {z : PhaseSpace}
    (hF : ContDiffAt ℝ 2 F z) (hG : ContDiffAt ℝ 2 G z) (hK : ContDiffAt ℝ 2 K z) :
    poisson (poisson F G) K z + poisson (poisson G K) F z + poisson (poisson K F) G z = 0 := by
  have symF := hF.isSymmSndFDerivAt (by norm_num)
  have symG := hG.isSymmSndFDerivAt (by norm_num)
  have symK := hK.isSymmSndFDerivAt (by norm_num)
  rw [poisson_eq_coords (poisson F G) K z, poisson_eq_coords (poisson G K) F z,
      poisson_eq_coords (poisson K F) G z]
  simp only [dQ_poisson_eq hF hG, dP_poisson_eq hF hG,
             dQ_poisson_eq hG hK, dP_poisson_eq hG hK,
             dQ_poisson_eq hK hF, dP_poisson_eq hK hF]
  rw [symF (eQ 1) (eQ 0), symF (eP 0) (eQ 0), symF (eP 1) (eQ 0),
      symF (eP 0) (eQ 1), symF (eP 1) (eQ 1), symF (eP 1) (eP 0),
      symG (eQ 1) (eQ 0), symG (eP 0) (eQ 0), symG (eP 1) (eQ 0),
      symG (eP 0) (eQ 1), symG (eP 1) (eQ 1), symG (eP 1) (eP 0),
      symK (eQ 1) (eQ 0), symK (eP 0) (eQ 0), symK (eP 1) (eQ 0),
      symK (eP 0) (eQ 1), symK (eP 1) (eQ 1), symK (eP 1) (eP 0)]
  ring

/-! ## Section 3: Complex Monomials, Partial Derivatives, Poisson Brackets, and C² Bounds -/

noncomputable def z1CLM : PhaseSpace →L[ℝ] ℂ :=
  LinearMap.toContinuousLinearMap
    { toFun := fun z => (z.1 0 : ℂ) + Complex.I * (z.2 0 : ℂ)
      map_add' := fun x y => by simp; ring
      map_smul' := fun c x => by simp; ring }

noncomputable def z2CLM : PhaseSpace →L[ℝ] ℂ :=
  LinearMap.toContinuousLinearMap
    { toFun := fun z => (z.1 1 : ℂ) + Complex.I * (z.2 1 : ℂ)
      map_add' := fun x y => by simp; ring
      map_smul' := fun c x => by simp; ring }

lemma z1CLM_apply (z : PhaseSpace) : z1CLM z = (z.1 0 : ℂ) + Complex.I * (z.2 0 : ℂ) := rfl
lemma z2CLM_apply (z : PhaseSpace) : z2CLM z = (z.1 1 : ℂ) + Complex.I * (z.2 1 : ℂ) := rfl

@[simp] lemma z1CLM_eQ0 : z1CLM (eQ 0) = 1 := by simp [z1CLM_apply, eQ]
@[simp] lemma z1CLM_eQ1 : z1CLM (eQ 1) = 0 := by simp [z1CLM_apply, eQ]
@[simp] lemma z1CLM_eP0 : z1CLM (eP 0) = Complex.I := by simp [z1CLM_apply, eP]
@[simp] lemma z1CLM_eP1 : z1CLM (eP 1) = 0 := by simp [z1CLM_apply, eP]

@[simp] lemma z2CLM_eQ0 : z2CLM (eQ 0) = 0 := by simp [z2CLM_apply, eQ]
@[simp] lemma z2CLM_eQ1 : z2CLM (eQ 1) = 1 := by simp [z2CLM_apply, eQ]
@[simp] lemma z2CLM_eP0 : z2CLM (eP 0) = 0 := by simp [z2CLM_apply, eP]
@[simp] lemma z2CLM_eP1 : z2CLM (eP 1) = Complex.I := by simp [z2CLM_apply, eP]

lemma norm_z1CLM_le (z : PhaseSpace) : ‖z1CLM z‖ ≤ 2 * ‖z‖ := by
  calc ‖z1CLM z‖ = ‖(z.1 0 : ℂ) + Complex.I * (z.2 0 : ℂ)‖ := rfl
    _ ≤ ‖(z.1 0 : ℂ)‖ + ‖Complex.I * (z.2 0 : ℂ)‖ := norm_add_le _ _
    _ = |z.1 0| + |z.2 0| := by simp [Complex.norm_real]
    _ ≤ ‖z‖ + ‖z‖ := add_le_add (abs_fst_le_norm z 0) (abs_snd_le_norm z 0)
    _ = 2 * ‖z‖ := by ring

lemma norm_z2CLM_le (z : PhaseSpace) : ‖z2CLM z‖ ≤ 2 * ‖z‖ := by
  calc ‖z2CLM z‖ = ‖(z.1 1 : ℂ) + Complex.I * (z.2 1 : ℂ)‖ := rfl
    _ ≤ ‖(z.1 1 : ℂ)‖ + ‖Complex.I * (z.2 1 : ℂ)‖ := norm_add_le _ _
    _ = |z.1 1| + |z.2 1| := by simp [Complex.norm_real]
    _ ≤ ‖z‖ + ‖z‖ := add_le_add (abs_fst_le_norm z 1) (abs_snd_le_norm z 1)
    _ = 2 * ‖z‖ := by ring

lemma norm_z1CLM_op_le : ‖z1CLM‖ ≤ 2 :=
  ContinuousLinearMap.opNorm_le_bound _ (by norm_num) norm_z1CLM_le

lemma norm_z2CLM_op_le : ‖z2CLM‖ ≤ 2 :=
  ContinuousLinearMap.opNorm_le_bound _ (by norm_num) norm_z2CLM_le

lemma norm_z1CLM_sq (z : PhaseSpace) : ‖z1CLM z‖ ^ 2 = 2 * I1 z := by
  rw [Complex.sq_norm, Complex.normSq_apply]
  simp [I1, z1CLM_apply]
  ring

lemma norm_z2CLM_sq (z : PhaseSpace) : ‖z2CLM z‖ ^ 2 = 2 * I2 z := by
  rw [Complex.sq_norm, Complex.normSq_apply]
  simp [I2, z2CLM_apply]
  ring

lemma norm_z1CLM_le_one {z : PhaseSpace} (hz : ‖z‖ ≤ 1 / 2) : ‖z1CLM z‖ ≤ 1 := by
  linarith [norm_z1CLM_le z]

lemma norm_z2CLM_le_one {z : PhaseSpace} (hz : ‖z‖ ≤ 1 / 2) : ‖z2CLM z‖ ≤ 1 := by
  linarith [norm_z2CLM_le z]

noncomputable def Upq (p q : ℕ) (z : PhaseSpace) : ℂ := (z1CLM z) ^ p * (z2CLM z) ^ q
noncomputable def Xpq (p q : ℕ) (z : PhaseSpace) : ℝ := (Upq p q z).re
noncomputable def Ypq (p q : ℕ) (z : PhaseSpace) : ℝ := (Upq p q z).im
noncomputable def Rpq (hp hq : ℕ) (z : PhaseSpace) : ℝ := (2 * I1 z) ^ hp * (2 * I2 z) ^ hq
noncomputable def Cpq (hp hq : ℕ) (z : PhaseSpace) : ℝ := Xpq (2 * hp) (2 * hq) z / Rpq hp hq z

lemma Xpq_sq_add_Ypq_sq (hp hq : ℕ) (z : PhaseSpace) :
    (Xpq (2 * hp) (2 * hq) z) ^ 2 + (Ypq (2 * hp) (2 * hq) z) ^ 2 = (Rpq hp hq z) ^ 2 := by
  have h1 : (Xpq (2 * hp) (2 * hq) z) ^ 2 + (Ypq (2 * hp) (2 * hq) z) ^ 2 =
      ‖Upq (2 * hp) (2 * hq) z‖ ^ 2 := by
    rw [Complex.sq_norm, Complex.normSq_apply]; unfold Xpq Ypq; ring
  rw [h1]
  unfold Upq Rpq
  rw [norm_mul, mul_pow, norm_pow, norm_pow, ← pow_mul, ← pow_mul]
  have hA : ‖z1CLM z‖ ^ (2 * hp * 2) = ((2 * I1 z) ^ hp) ^ 2 := by
    rw [show 2 * hp * 2 = 2 * (hp * 2) by ring, pow_mul, norm_z1CLM_sq, pow_mul]
  have hB : ‖z2CLM z‖ ^ (2 * hq * 2) = ((2 * I2 z) ^ hq) ^ 2 := by
    rw [show 2 * hq * 2 = 2 * (hq * 2) by ring, pow_mul, norm_z2CLM_sq, pow_mul]
  rw [hA, hB, ← mul_pow]

lemma norm_Upq_le_one (p q : ℕ) {z : PhaseSpace} (hz : ‖z‖ ≤ 1 / 2) :
    ‖Upq p q z‖ ≤ 1 := by
  unfold Upq
  rw [norm_mul, norm_pow, norm_pow]
  have h1 := norm_z1CLM_le_one hz
  have h2 := norm_z2CLM_le_one hz
  calc ‖z1CLM z‖ ^ p * ‖z2CLM z‖ ^ q ≤ 1 ^ p * 1 ^ q := by gcongr
    _ = 1 := by simp

lemma abs_Xpq_le_one (p q : ℕ) {z : PhaseSpace} (hz : ‖z‖ ≤ 1 / 2) : |Xpq p q z| ≤ 1 :=
  (Complex.abs_re_le_norm _).trans (norm_Upq_le_one p q hz)

lemma abs_Ypq_le_one (p q : ℕ) {z : PhaseSpace} (hz : ‖z‖ ≤ 1 / 2) : |Ypq p q z| ≤ 1 :=
  (Complex.abs_im_le_norm _).trans (norm_Upq_le_one p q hz)

lemma abs_Xpq_le_Rpq (hp hq : ℕ) (z : PhaseSpace) : |Xpq (2 * hp) (2 * hq) z| ≤ Rpq hp hq z := by
  have hR : 0 ≤ Rpq hp hq z := by
    unfold Rpq; exact mul_nonneg (pow_nonneg (by linarith [I1_nonneg z]) _) (pow_nonneg (by linarith [I2_nonneg z]) _)
  exact abs_le_of_sq_le hR (by nlinarith [Xpq_sq_add_Ypq_sq hp hq z, sq_nonneg (Ypq (2 * hp) (2 * hq) z)])

lemma contDiff_I1 : ContDiff ℝ ⊤ I1 := by
  unfold I1
  fun_prop

lemma contDiff_I2 : ContDiff ℝ ⊤ I2 := by
  unfold I2
  fun_prop

lemma contDiff_Upq (p q : ℕ) : ContDiff ℝ ⊤ (Upq p q) := by
  unfold Upq
  exact (z1CLM.contDiff.pow p).mul (z2CLM.contDiff.pow q)

lemma contDiff_Xpq (p q : ℕ) : ContDiff ℝ ⊤ (Xpq p q) :=
  Complex.reCLM.contDiff.comp (contDiff_Upq p q)

lemma contDiff_Ypq (p q : ℕ) : ContDiff ℝ ⊤ (Ypq p q) :=
  Complex.imCLM.contDiff.comp (contDiff_Upq p q)

lemma contDiff_Rpq (hp hq : ℕ) : ContDiff ℝ ⊤ (Rpq hp hq) := by
  unfold Rpq
  exact ((contDiff_const.mul contDiff_I1).pow hp).mul ((contDiff_const.mul contDiff_I2).pow hq)

lemma contDiffAt_Cpq {hp hq : ℕ} {z : PhaseSpace} (hR : Rpq hp hq z ≠ 0) :
    ContDiffAt ℝ ⊤ (Cpq hp hq) z :=
  (contDiff_Xpq (2 * hp) (2 * hq)).contDiffAt.div (contDiff_Rpq hp hq).contDiffAt hR

/-- Coordinate projections as continuous linear maps. -/
noncomputable def projQ (i : Fin 2) : PhaseSpace →L[ℝ] ℝ :=
  (ContinuousLinearMap.proj (R := ℝ) i).comp (ContinuousLinearMap.fst ℝ _ _)

noncomputable def projP (i : Fin 2) : PhaseSpace →L[ℝ] ℝ :=
  (ContinuousLinearMap.proj (R := ℝ) i).comp (ContinuousLinearMap.snd ℝ _ _)

lemma hasFDerivAt_I1 (z : PhaseSpace) :
    HasFDerivAt I1 (z.1 0 • projQ 0 + z.2 0 • projP 0) z := by
  have h1 : HasFDerivAt (fun w : PhaseSpace => (w.1 0) ^ 2) ((2 * z.1 0) • projQ 0) z := by
    have hm := ((projQ 0).hasFDerivAt (x := z)).fun_mul ((projQ 0).hasFDerivAt (x := z))
    have hf : (fun w => projQ 0 w * projQ 0 w) = fun w => (w.1 0) ^ 2 := by ext w; simp [projQ, sq]
    have hd : projQ 0 z • projQ 0 + projQ 0 z • projQ 0 = (2 * z.1 0) • projQ 0 := by
      refine ContinuousLinearMap.ext fun v => ?_; simp [projQ]; ring
    rwa [hf, hd] at hm
  have h2 : HasFDerivAt (fun w : PhaseSpace => (w.2 0) ^ 2) ((2 * z.2 0) • projP 0) z := by
    have hm := ((projP 0).hasFDerivAt (x := z)).fun_mul ((projP 0).hasFDerivAt (x := z))
    have hf : (fun w => projP 0 w * projP 0 w) = fun w => (w.2 0) ^ 2 := by ext w; simp [projP, sq]
    have hd : projP 0 z • projP 0 + projP 0 z • projP 0 = (2 * z.2 0) • projP 0 := by
      refine ContinuousLinearMap.ext fun v => ?_; simp [projP]; ring
    rwa [hf, hd] at hm
  have h3 := (h1.fun_add h2).const_mul (1 / 2 : ℝ)
  have hf : (fun w => (1 / 2 : ℝ) * ((w.1 0) ^ 2 + (w.2 0) ^ 2)) = I1 := by ext w; unfold I1; ring
  have hd : (1 / 2 : ℝ) • ((2 * z.1 0) • projQ 0 + (2 * z.2 0) • projP 0) =
      z.1 0 • projQ 0 + z.2 0 • projP 0 := by
    refine ContinuousLinearMap.ext fun v => ?_; simp [projQ, projP]; ring
  rwa [hf, hd] at h3

lemma hasFDerivAt_I2 (z : PhaseSpace) :
    HasFDerivAt I2 (z.1 1 • projQ 1 + z.2 1 • projP 1) z := by
  have h1 : HasFDerivAt (fun w : PhaseSpace => (w.1 1) ^ 2) ((2 * z.1 1) • projQ 1) z := by
    have hm := ((projQ 1).hasFDerivAt (x := z)).fun_mul ((projQ 1).hasFDerivAt (x := z))
    have hf : (fun w => projQ 1 w * projQ 1 w) = fun w => (w.1 1) ^ 2 := by ext w; simp [projQ, sq]
    have hd : projQ 1 z • projQ 1 + projQ 1 z • projQ 1 = (2 * z.1 1) • projQ 1 := by
      refine ContinuousLinearMap.ext fun v => ?_; simp [projQ]; ring
    rwa [hf, hd] at hm
  have h2 : HasFDerivAt (fun w : PhaseSpace => (w.2 1) ^ 2) ((2 * z.2 1) • projP 1) z := by
    have hm := ((projP 1).hasFDerivAt (x := z)).fun_mul ((projP 1).hasFDerivAt (x := z))
    have hf : (fun w => projP 1 w * projP 1 w) = fun w => (w.2 1) ^ 2 := by ext w; simp [projP, sq]
    have hd : projP 1 z • projP 1 + projP 1 z • projP 1 = (2 * z.2 1) • projP 1 := by
      refine ContinuousLinearMap.ext fun v => ?_; simp [projP]; ring
    rwa [hf, hd] at hm
  have h3 := (h1.fun_add h2).const_mul (1 / 2 : ℝ)
  have hf : (fun w => (1 / 2 : ℝ) * ((w.1 1) ^ 2 + (w.2 1) ^ 2)) = I2 := by ext w; unfold I2; ring
  have hd : (1 / 2 : ℝ) • ((2 * z.1 1) • projQ 1 + (2 * z.2 1) • projP 1) =
      z.1 1 • projQ 1 + z.2 1 • projP 1 := by
    refine ContinuousLinearMap.ext fun v => ?_; simp [projQ, projP]; ring
  rwa [hf, hd] at h3

@[simp] lemma dQ0_I1 (z : PhaseSpace) : dQ 0 I1 z = z.1 0 := by
  unfold dQ; rw [(hasFDerivAt_I1 z).fderiv]; simp [projQ, projP, eQ]
@[simp] lemma dQ1_I1 (z : PhaseSpace) : dQ 1 I1 z = 0 := by
  unfold dQ; rw [(hasFDerivAt_I1 z).fderiv]; simp [projQ, projP, eQ]
@[simp] lemma dP0_I1 (z : PhaseSpace) : dP 0 I1 z = z.2 0 := by
  unfold dP; rw [(hasFDerivAt_I1 z).fderiv]; simp [projQ, projP, eP]
@[simp] lemma dP1_I1 (z : PhaseSpace) : dP 1 I1 z = 0 := by
  unfold dP; rw [(hasFDerivAt_I1 z).fderiv]; simp [projQ, projP, eP]

@[simp] lemma dQ0_I2 (z : PhaseSpace) : dQ 0 I2 z = 0 := by
  unfold dQ; rw [(hasFDerivAt_I2 z).fderiv]; simp [projQ, projP, eQ]
@[simp] lemma dQ1_I2 (z : PhaseSpace) : dQ 1 I2 z = z.1 1 := by
  unfold dQ; rw [(hasFDerivAt_I2 z).fderiv]; simp [projQ, projP, eQ]
@[simp] lemma dP0_I2 (z : PhaseSpace) : dP 0 I2 z = 0 := by
  unfold dP; rw [(hasFDerivAt_I2 z).fderiv]; simp [projQ, projP, eP]
@[simp] lemma dP1_I2 (z : PhaseSpace) : dP 1 I2 z = z.2 1 := by
  unfold dP; rw [(hasFDerivAt_I2 z).fderiv]; simp [projQ, projP, eP]

lemma poisson_I1_I2 (z : PhaseSpace) : poisson I1 I2 z = 0 := by
  rw [poisson_eq_coords]; simp

lemma hasFDerivAt_mul_C {f g : PhaseSpace → ℂ} {f' g' : PhaseSpace →L[ℝ] ℂ} {z : PhaseSpace}
    (hf : HasFDerivAt f f' z) (hg : HasFDerivAt g g' z) :
    HasFDerivAt (fun w => f w * g w)
      (((ContinuousLinearMap.mul ℝ ℂ) (f z)).comp g' +
       ((ContinuousLinearMap.mul ℝ ℂ) (g z)).comp f') z := by
  have h := ((ContinuousLinearMap.mul ℝ ℂ).isBoundedBilinearMap.hasFDerivAt (f z, g z)).comp z
    (hf.prodMk hg)
  have hfn : ((fun x : ℂ × ℂ => ((ContinuousLinearMap.mul ℝ ℂ) x.1) x.2) ∘ fun x => (f x, g x)) =
      fun w => f w * g w := by ext w; simp
  have hd : ((ContinuousLinearMap.mul ℝ ℂ).isBoundedBilinearMap.deriv (f z, g z)).comp (f'.prod g') =
      ((ContinuousLinearMap.mul ℝ ℂ) (f z)).comp g' +
      ((ContinuousLinearMap.mul ℝ ℂ) (g z)).comp f' := by
    refine ContinuousLinearMap.ext fun v => ?_
    simp only [ContinuousLinearMap.comp_apply, add_apply,
      ContinuousLinearMap.prod_apply, IsBoundedBilinearMap.deriv_apply,
      ContinuousLinearMap.mul_apply']
    ring
  rwa [hfn, hd] at h

lemma hasFDerivAt_clm_pow (L : PhaseSpace →L[ℝ] ℂ) : ∀ (n : ℕ) (z : PhaseSpace),
    HasFDerivAt (fun w => (L w) ^ n)
      (((ContinuousLinearMap.mul ℝ ℂ) ((n : ℂ) * (L z) ^ (n - 1))).comp L) z
  | 0, z => by
      have hc : HasFDerivAt (fun _ : PhaseSpace => (1 : ℂ)) (0 : PhaseSpace →L[ℝ] ℂ) z :=
        hasFDerivAt_const (1 : ℂ) z
      have hfn : (fun _ : PhaseSpace => (1 : ℂ)) = fun w => (L w) ^ 0 := by ext w; simp
      have hd : (0 : PhaseSpace →L[ℝ] ℂ) =
          ((ContinuousLinearMap.mul ℝ ℂ) (((0 : ℕ) : ℂ) * (L z) ^ (0 - 1))).comp L := by
        refine ContinuousLinearMap.ext fun v => ?_; simp
      rwa [hfn, hd] at hc
  | n + 1, z => by
      have ih := hasFDerivAt_clm_pow L n z
      have hm := hasFDerivAt_mul_C (L.hasFDerivAt (x := z)) ih
      have hfn : (fun w => L w * (L w) ^ n) = fun w => (L w) ^ (n + 1) := by
        ext w; rw [pow_succ']
      have hd : ((ContinuousLinearMap.mul ℝ ℂ) (L z)).comp
            (((ContinuousLinearMap.mul ℝ ℂ) ((n : ℂ) * (L z) ^ (n - 1))).comp L) +
            ((ContinuousLinearMap.mul ℝ ℂ) ((L z) ^ n)).comp L =
            ((ContinuousLinearMap.mul ℝ ℂ) (((n + 1 : ℕ) : ℂ) * (L z) ^ (n + 1 - 1))).comp L := by
        refine ContinuousLinearMap.ext fun v => ?_
        simp only [add_apply, ContinuousLinearMap.comp_apply,
          ContinuousLinearMap.mul_apply', Nat.add_sub_cancel]
        cases n with
        | zero => simp
        | succ k => simp [pow_succ']; ring
      rwa [hfn, hd] at hm

lemma hasFDerivAt_Upq (p q : ℕ) (z : PhaseSpace) :
    HasFDerivAt (Upq p q)
      (((ContinuousLinearMap.mul ℝ ℂ) ((p : ℂ) * (z1CLM z) ^ (p - 1) * (z2CLM z) ^ q)).comp z1CLM +
       ((ContinuousLinearMap.mul ℝ ℂ) ((q : ℂ) * (z1CLM z) ^ p * (z2CLM z) ^ (q - 1))).comp z2CLM) z := by
  have hm := hasFDerivAt_mul_C (hasFDerivAt_clm_pow z1CLM p z) (hasFDerivAt_clm_pow z2CLM q z)
  have hd : ((ContinuousLinearMap.mul ℝ ℂ) ((z1CLM z) ^ p)).comp
        (((ContinuousLinearMap.mul ℝ ℂ) ((q : ℂ) * (z2CLM z) ^ (q - 1))).comp z2CLM) +
        ((ContinuousLinearMap.mul ℝ ℂ) ((z2CLM z) ^ q)).comp
        (((ContinuousLinearMap.mul ℝ ℂ) ((p : ℂ) * (z1CLM z) ^ (p - 1))).comp z1CLM) =
      ((ContinuousLinearMap.mul ℝ ℂ) ((p : ℂ) * (z1CLM z) ^ (p - 1) * (z2CLM z) ^ q)).comp z1CLM +
      ((ContinuousLinearMap.mul ℝ ℂ) ((q : ℂ) * (z1CLM z) ^ p * (z2CLM z) ^ (q - 1))).comp z2CLM := by
    refine ContinuousLinearMap.ext fun v => ?_
    simp only [add_apply, ContinuousLinearMap.comp_apply,
      ContinuousLinearMap.mul_apply']
    ring
  rwa [hd] at hm

lemma fderiv_Xpq_apply (p q : ℕ) (z v : PhaseSpace) :
    fderiv ℝ (Xpq p q) z v =
      (((p : ℂ) * (z1CLM z) ^ (p - 1) * (z2CLM z) ^ q * z1CLM v) +
       ((q : ℂ) * (z1CLM z) ^ p * (z2CLM z) ^ (q - 1) * z2CLM v)).re := by
  have hd : HasFDerivAt (Xpq p q) _ z := Complex.reCLM.hasFDerivAt.comp z (hasFDerivAt_Upq p q z)
  rw [hd.fderiv]
  simp only [ContinuousLinearMap.comp_apply, add_apply,
    ContinuousLinearMap.mul_apply', Complex.reCLM_apply]

lemma fderiv_Ypq_apply (p q : ℕ) (z v : PhaseSpace) :
    fderiv ℝ (Ypq p q) z v =
      (((p : ℂ) * (z1CLM z) ^ (p - 1) * (z2CLM z) ^ q * z1CLM v) +
       ((q : ℂ) * (z1CLM z) ^ p * (z2CLM z) ^ (q - 1) * z2CLM v)).im := by
  have hd : HasFDerivAt (Ypq p q) _ z := Complex.imCLM.hasFDerivAt.comp z (hasFDerivAt_Upq p q z)
  rw [hd.fderiv]
  simp only [ContinuousLinearMap.comp_apply, add_apply,
    ContinuousLinearMap.mul_apply', Complex.imCLM_apply]

lemma dQ0_Xpq (p q : ℕ) (z : PhaseSpace) :
    dQ 0 (Xpq p q) z = (p : ℝ) * Xpq (p - 1) q z := by
  unfold dQ; rw [fderiv_Xpq_apply]; simp [Xpq, Upq, mul_assoc]

lemma dP0_Xpq (p q : ℕ) (z : PhaseSpace) :
    dP 0 (Xpq p q) z = -(p : ℝ) * Ypq (p - 1) q z := by
  unfold dP; rw [fderiv_Xpq_apply]
  simp only [z1CLM_eP0, z2CLM_eP0, mul_zero, add_zero]
  rw [show (p : ℂ) * z1CLM z ^ (p - 1) * z2CLM z ^ q * Complex.I =
      ((p : ℂ) * Complex.I) * Upq (p - 1) q z by unfold Upq; ring]
  rw [Complex.mul_re]
  simp [Ypq]

lemma dQ1_Xpq (p q : ℕ) (z : PhaseSpace) :
    dQ 1 (Xpq p q) z = (q : ℝ) * Xpq p (q - 1) z := by
  unfold dQ; rw [fderiv_Xpq_apply]; simp [Xpq, Upq, mul_assoc]

lemma dP1_Xpq (p q : ℕ) (z : PhaseSpace) :
    dP 1 (Xpq p q) z = -(q : ℝ) * Ypq p (q - 1) z := by
  unfold dP; rw [fderiv_Xpq_apply]
  simp only [z1CLM_eP1, z2CLM_eP1, mul_zero, zero_add]
  rw [show (q : ℂ) * z1CLM z ^ p * z2CLM z ^ (q - 1) * Complex.I =
      ((q : ℂ) * Complex.I) * Upq p (q - 1) z by unfold Upq; ring]
  rw [Complex.mul_re]
  simp [Ypq]

lemma dQ0_Ypq (p q : ℕ) (z : PhaseSpace) :
    dQ 0 (Ypq p q) z = (p : ℝ) * Ypq (p - 1) q z := by
  unfold dQ; rw [fderiv_Ypq_apply]; simp [Ypq, Upq, mul_assoc]

lemma dP0_Ypq (p q : ℕ) (z : PhaseSpace) :
    dP 0 (Ypq p q) z = (p : ℝ) * Xpq (p - 1) q z := by
  unfold dP; rw [fderiv_Ypq_apply]
  simp only [z1CLM_eP0, z2CLM_eP0, mul_zero, add_zero]
  rw [show (p : ℂ) * z1CLM z ^ (p - 1) * z2CLM z ^ q * Complex.I =
      ((p : ℂ) * Complex.I) * Upq (p - 1) q z by unfold Upq; ring]
  rw [Complex.mul_im]
  simp [Xpq]

lemma dQ1_Ypq (p q : ℕ) (z : PhaseSpace) :
    dQ 1 (Ypq p q) z = (q : ℝ) * Ypq p (q - 1) z := by
  unfold dQ; rw [fderiv_Ypq_apply]; simp [Ypq, Upq, mul_assoc]

lemma dP1_Ypq (p q : ℕ) (z : PhaseSpace) :
    dP 1 (Ypq p q) z = (q : ℝ) * Xpq p (q - 1) z := by
  unfold dP; rw [fderiv_Ypq_apply]
  simp only [z1CLM_eP1, z2CLM_eP1, mul_zero, zero_add]
  rw [show (q : ℂ) * z1CLM z ^ p * z2CLM z ^ (q - 1) * Complex.I =
      ((q : ℂ) * Complex.I) * Upq p (q - 1) z by unfold Upq; ring]
  rw [Complex.mul_im]
  simp [Xpq]

lemma abs_dQ_Xpq_le (p q : ℕ) {z : PhaseSpace} (hz : ‖z‖ ≤ 1 / 2) (i : Fin 2) :
    |dQ i (Xpq p q) z| ≤ (p + q : ℝ) := by
  fin_cases i
  · change |dQ 0 (Xpq p q) z| ≤ _
    rw [dQ0_Xpq, abs_mul, abs_of_nonneg (Nat.cast_nonneg p)]
    calc (p : ℝ) * |Xpq (p - 1) q z| ≤ (p : ℝ) * 1 := by gcongr; exact abs_Xpq_le_one _ _ hz
      _ ≤ (p : ℝ) + (q : ℝ) := by linarith [Nat.cast_nonneg (α := ℝ) q]
  · change |dQ 1 (Xpq p q) z| ≤ _
    rw [dQ1_Xpq, abs_mul, abs_of_nonneg (Nat.cast_nonneg q)]
    calc (q : ℝ) * |Xpq p (q - 1) z| ≤ (q : ℝ) * 1 := by gcongr; exact abs_Xpq_le_one _ _ hz
      _ ≤ (p : ℝ) + (q : ℝ) := by linarith [Nat.cast_nonneg (α := ℝ) p]

lemma abs_dP_Xpq_le (p q : ℕ) {z : PhaseSpace} (hz : ‖z‖ ≤ 1 / 2) (i : Fin 2) :
    |dP i (Xpq p q) z| ≤ (p + q : ℝ) := by
  fin_cases i
  · change |dP 0 (Xpq p q) z| ≤ _
    rw [dP0_Xpq, abs_mul, abs_neg, abs_of_nonneg (Nat.cast_nonneg p)]
    calc (p : ℝ) * |Ypq (p - 1) q z| ≤ (p : ℝ) * 1 := by gcongr; exact abs_Ypq_le_one _ _ hz
      _ ≤ (p : ℝ) + (q : ℝ) := by linarith [Nat.cast_nonneg (α := ℝ) q]
  · change |dP 1 (Xpq p q) z| ≤ _
    rw [dP1_Xpq, abs_mul, abs_neg, abs_of_nonneg (Nat.cast_nonneg q)]
    calc (q : ℝ) * |Ypq p (q - 1) z| ≤ (q : ℝ) * 1 := by gcongr; exact abs_Ypq_le_one _ _ hz
      _ ≤ (p : ℝ) + (q : ℝ) := by linarith [Nat.cast_nonneg (α := ℝ) p]

lemma abs_dQ_Ypq_le (p q : ℕ) {z : PhaseSpace} (hz : ‖z‖ ≤ 1 / 2) (i : Fin 2) :
    |dQ i (Ypq p q) z| ≤ (p + q : ℝ) := by
  fin_cases i
  · change |dQ 0 (Ypq p q) z| ≤ _
    rw [dQ0_Ypq, abs_mul, abs_of_nonneg (Nat.cast_nonneg p)]
    calc (p : ℝ) * |Ypq (p - 1) q z| ≤ (p : ℝ) * 1 := by gcongr; exact abs_Ypq_le_one _ _ hz
      _ ≤ (p : ℝ) + (q : ℝ) := by linarith [Nat.cast_nonneg (α := ℝ) q]
  · change |dQ 1 (Ypq p q) z| ≤ _
    rw [dQ1_Ypq, abs_mul, abs_of_nonneg (Nat.cast_nonneg q)]
    calc (q : ℝ) * |Ypq p (q - 1) z| ≤ (q : ℝ) * 1 := by gcongr; exact abs_Ypq_le_one _ _ hz
      _ ≤ (p : ℝ) + (q : ℝ) := by linarith [Nat.cast_nonneg (α := ℝ) p]

lemma abs_dP_Ypq_le (p q : ℕ) {z : PhaseSpace} (hz : ‖z‖ ≤ 1 / 2) (i : Fin 2) :
    |dP i (Ypq p q) z| ≤ (p + q : ℝ) := by
  fin_cases i
  · change |dP 0 (Ypq p q) z| ≤ _
    rw [dP0_Ypq, abs_mul, abs_of_nonneg (Nat.cast_nonneg p)]
    calc (p : ℝ) * |Xpq (p - 1) q z| ≤ (p : ℝ) * 1 := by gcongr; exact abs_Xpq_le_one _ _ hz
      _ ≤ (p : ℝ) + (q : ℝ) := by linarith [Nat.cast_nonneg (α := ℝ) q]
  · change |dP 1 (Ypq p q) z| ≤ _
    rw [dP1_Ypq, abs_mul, abs_of_nonneg (Nat.cast_nonneg q)]
    calc (q : ℝ) * |Xpq p (q - 1) z| ≤ (q : ℝ) * 1 := by gcongr; exact abs_Xpq_le_one _ _ hz
      _ ≤ (p : ℝ) + (q : ℝ) := by linarith [Nat.cast_nonneg (α := ℝ) p]

lemma norm_fderiv_Xpq_le (p q : ℕ) {z : PhaseSpace} (hz : ‖z‖ ≤ 1 / 2) :
    ‖fderiv ℝ (Xpq p q) z‖ ≤ 4 * (p + q : ℝ) :=
  clm_norm_le_four_mul _ (by positivity) (abs_dQ_Xpq_le p q hz) (abs_dP_Xpq_le p q hz)

lemma abs_fderiv_const_mul_le (c : ℝ) {M : ℝ} {F : PhaseSpace → ℝ} {z u : PhaseSpace}
    (hF : DifferentiableAt ℝ F z)
    (hu : u ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace))
    (hQ : ∀ i, |dQ i F z| ≤ M) (hP : ∀ i, |dP i F z| ≤ M) :
    |fderiv ℝ (fun w => c * F w) z u| ≤ |c| * M := by
  rw [fderiv_const_mul hF]
  simp only [smul_apply, smul_eq_mul, abs_mul]
  gcongr
  rcases hu with rfl | rfl | rfl | rfl
  · exact hQ 0
  · exact hQ 1
  · exact hP 0
  · exact hP 1

lemma abs_snd_fderiv_Xpq_le (p q : ℕ) {z : PhaseSpace} (hz : ‖z‖ ≤ 1 / 2)
    (u v : PhaseSpace) (hu : u ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace))
    (hv : v ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace)) :
    |fderiv ℝ (fderiv ℝ (Xpq p q)) z u v| ≤ (p + q : ℝ) ^ 2 := by
  have h2 : ContDiffAt ℝ 2 (Xpq p q) z := (contDiff_Xpq p q).contDiffAt.of_le (by simp)
  have hle_p : ((p - 1 : ℕ) : ℝ) ≤ (p : ℝ) := Nat.cast_le.mpr (Nat.sub_le p 1)
  have hle_q : ((q - 1 : ℕ) : ℝ) ≤ (q : ℝ) := Nat.cast_le.mpr (Nat.sub_le q 1)
  rcases hv with rfl | rfl | rfl | rfl
  · have : fderiv ℝ (fderiv ℝ (Xpq p q)) z u (eQ 0) = fderiv ℝ (dQ 0 (Xpq p q)) z u := by
      rw [(hasFDerivAt_dQ h2 0).fderiv]; rfl
    rw [this, show dQ 0 (Xpq p q) = fun w => (p : ℝ) * Xpq (p - 1) q w from funext (dQ0_Xpq p q)]
    have hb := abs_fderiv_const_mul_le (p : ℝ) ((contDiff_Xpq (p - 1) q).differentiable (by simp) z)
      hu (abs_dQ_Xpq_le (p - 1) q hz) (abs_dP_Xpq_le (p - 1) q hz)
    rw [Nat.abs_cast] at hb
    nlinarith [Nat.cast_nonneg (α := ℝ) p, Nat.cast_nonneg (α := ℝ) q]
  · have : fderiv ℝ (fderiv ℝ (Xpq p q)) z u (eQ 1) = fderiv ℝ (dQ 1 (Xpq p q)) z u := by
      rw [(hasFDerivAt_dQ h2 1).fderiv]; rfl
    rw [this, show dQ 1 (Xpq p q) = fun w => (q : ℝ) * Xpq p (q - 1) w from funext (dQ1_Xpq p q)]
    have hb := abs_fderiv_const_mul_le (q : ℝ) ((contDiff_Xpq p (q - 1)).differentiable (by simp) z)
      hu (abs_dQ_Xpq_le p (q - 1) hz) (abs_dP_Xpq_le p (q - 1) hz)
    rw [Nat.abs_cast] at hb
    nlinarith [Nat.cast_nonneg (α := ℝ) p, Nat.cast_nonneg (α := ℝ) q]
  · have : fderiv ℝ (fderiv ℝ (Xpq p q)) z u (eP 0) = fderiv ℝ (dP 0 (Xpq p q)) z u := by
      rw [(hasFDerivAt_dP h2 0).fderiv]; rfl
    rw [this, show dP 0 (Xpq p q) = fun w => -(p : ℝ) * Ypq (p - 1) q w from funext (dP0_Xpq p q)]
    have hb := abs_fderiv_const_mul_le (-(p : ℝ)) ((contDiff_Ypq (p - 1) q).differentiable (by simp) z)
      hu (abs_dQ_Ypq_le (p - 1) q hz) (abs_dP_Ypq_le (p - 1) q hz)
    rw [abs_neg, Nat.abs_cast] at hb
    nlinarith [Nat.cast_nonneg (α := ℝ) p, Nat.cast_nonneg (α := ℝ) q]
  · have : fderiv ℝ (fderiv ℝ (Xpq p q)) z u (eP 1) = fderiv ℝ (dP 1 (Xpq p q)) z u := by
      rw [(hasFDerivAt_dP h2 1).fderiv]; rfl
    rw [this, show dP 1 (Xpq p q) = fun w => -(q : ℝ) * Ypq p (q - 1) w from funext (dP1_Xpq p q)]
    have hb := abs_fderiv_const_mul_le (-(q : ℝ)) ((contDiff_Ypq p (q - 1)).differentiable (by simp) z)
      hu (abs_dQ_Ypq_le p (q - 1) hz) (abs_dP_Ypq_le p (q - 1) hz)
    rw [abs_neg, Nat.abs_cast] at hb
    nlinarith [Nat.cast_nonneg (α := ℝ) p, Nat.cast_nonneg (α := ℝ) q]

lemma abs_snd_fderiv_Ypq_le (p q : ℕ) {z : PhaseSpace} (hz : ‖z‖ ≤ 1 / 2)
    (u v : PhaseSpace) (hu : u ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace))
    (hv : v ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace)) :
    |fderiv ℝ (fderiv ℝ (Ypq p q)) z u v| ≤ (p + q : ℝ) ^ 2 := by
  have h2 : ContDiffAt ℝ 2 (Ypq p q) z := (contDiff_Ypq p q).contDiffAt.of_le (by simp)
  have hle_p : ((p - 1 : ℕ) : ℝ) ≤ (p : ℝ) := Nat.cast_le.mpr (Nat.sub_le p 1)
  have hle_q : ((q - 1 : ℕ) : ℝ) ≤ (q : ℝ) := Nat.cast_le.mpr (Nat.sub_le q 1)
  rcases hv with rfl | rfl | rfl | rfl
  · have : fderiv ℝ (fderiv ℝ (Ypq p q)) z u (eQ 0) = fderiv ℝ (dQ 0 (Ypq p q)) z u := by
      rw [(hasFDerivAt_dQ h2 0).fderiv]; rfl
    rw [this, show dQ 0 (Ypq p q) = fun w => (p : ℝ) * Ypq (p - 1) q w from funext (dQ0_Ypq p q)]
    have hb := abs_fderiv_const_mul_le (p : ℝ) ((contDiff_Ypq (p - 1) q).differentiable (by simp) z)
      hu (abs_dQ_Ypq_le (p - 1) q hz) (abs_dP_Ypq_le (p - 1) q hz)
    rw [Nat.abs_cast] at hb
    nlinarith [Nat.cast_nonneg (α := ℝ) p, Nat.cast_nonneg (α := ℝ) q]
  · have : fderiv ℝ (fderiv ℝ (Ypq p q)) z u (eQ 1) = fderiv ℝ (dQ 1 (Ypq p q)) z u := by
      rw [(hasFDerivAt_dQ h2 1).fderiv]; rfl
    rw [this, show dQ 1 (Ypq p q) = fun w => (q : ℝ) * Ypq p (q - 1) w from funext (dQ1_Ypq p q)]
    have hb := abs_fderiv_const_mul_le (q : ℝ) ((contDiff_Ypq p (q - 1)).differentiable (by simp) z)
      hu (abs_dQ_Ypq_le p (q - 1) hz) (abs_dP_Ypq_le p (q - 1) hz)
    rw [Nat.abs_cast] at hb
    nlinarith [Nat.cast_nonneg (α := ℝ) p, Nat.cast_nonneg (α := ℝ) q]
  · have : fderiv ℝ (fderiv ℝ (Ypq p q)) z u (eP 0) = fderiv ℝ (dP 0 (Ypq p q)) z u := by
      rw [(hasFDerivAt_dP h2 0).fderiv]; rfl
    rw [this, show dP 0 (Ypq p q) = fun w => (p : ℝ) * Xpq (p - 1) q w from funext (dP0_Ypq p q)]
    have hb := abs_fderiv_const_mul_le (p : ℝ) ((contDiff_Xpq (p - 1) q).differentiable (by simp) z)
      hu (abs_dQ_Xpq_le (p - 1) q hz) (abs_dP_Xpq_le (p - 1) q hz)
    rw [Nat.abs_cast] at hb
    nlinarith [Nat.cast_nonneg (α := ℝ) p, Nat.cast_nonneg (α := ℝ) q]
  · have : fderiv ℝ (fderiv ℝ (Ypq p q)) z u (eP 1) = fderiv ℝ (dP 1 (Ypq p q)) z u := by
      rw [(hasFDerivAt_dP h2 1).fderiv]; rfl
    rw [this, show dP 1 (Ypq p q) = fun w => (q : ℝ) * Xpq p (q - 1) w from funext (dP1_Ypq p q)]
    have hb := abs_fderiv_const_mul_le (q : ℝ) ((contDiff_Xpq p (q - 1)).differentiable (by simp) z)
      hu (abs_dQ_Xpq_le p (q - 1) hz) (abs_dP_Xpq_le p (q - 1) hz)
    rw [Nat.abs_cast] at hb
    nlinarith [Nat.cast_nonneg (α := ℝ) p, Nat.cast_nonneg (α := ℝ) q]

/-- Exact Poisson brackets of `I1, I2` with `Xpq, Ypq`. -/
lemma poisson_I1_Xpq (p q : ℕ) (z : PhaseSpace) :
    poisson I1 (Xpq p q) z = -(p : ℝ) * Ypq p q z := by
  rw [poisson_eq_coords]; simp only [dQ0_I1, dP0_I1, dQ1_I1, dP1_I1, zero_mul, sub_zero, add_zero]
  cases p with
  | zero => simp [dQ0_Xpq, dP0_Xpq]
  | succ p' =>
    rw [dP0_Xpq, dQ0_Xpq, Nat.succ_sub_one]
    have hmul : Upq (p' + 1) q z = z1CLM z * Upq p' q z := by
      unfold Upq; rw [pow_succ', mul_assoc]
    have him : Ypq (p' + 1) q z = z.1 0 * Ypq p' q z + z.2 0 * Xpq p' q z := by
      unfold Ypq Xpq; rw [hmul, Complex.mul_im, z1CLM_apply]; simp
    rw [him]; push_cast; ring

lemma poisson_I2_Xpq (p q : ℕ) (z : PhaseSpace) :
    poisson I2 (Xpq p q) z = -(q : ℝ) * Ypq p q z := by
  rw [poisson_eq_coords]; simp only [dQ0_I2, dP0_I2, dQ1_I2, dP1_I2, zero_mul, sub_zero, zero_add]
  cases q with
  | zero => simp [dQ1_Xpq, dP1_Xpq]
  | succ q' =>
    rw [dP1_Xpq, dQ1_Xpq, Nat.succ_sub_one]
    have hmul : Upq p (q' + 1) z = z2CLM z * Upq p q' z := by
      unfold Upq; rw [pow_succ']; ring
    have him : Ypq p (q' + 1) z = z.1 1 * Ypq p q' z + z.2 1 * Xpq p q' z := by
      unfold Ypq Xpq; rw [hmul, Complex.mul_im, z2CLM_apply]; simp
    rw [him]; push_cast; ring

lemma poisson_I1_Ypq (p q : ℕ) (z : PhaseSpace) :
    poisson I1 (Ypq p q) z = (p : ℝ) * Xpq p q z := by
  rw [poisson_eq_coords]; simp only [dQ0_I1, dP0_I1, dQ1_I1, dP1_I1, zero_mul, sub_zero, add_zero]
  cases p with
  | zero => simp [dQ0_Ypq, dP0_Ypq]
  | succ p' =>
    rw [dP0_Ypq, dQ0_Ypq, Nat.succ_sub_one]
    have hmul : Upq (p' + 1) q z = z1CLM z * Upq p' q z := by
      unfold Upq; rw [pow_succ', mul_assoc]
    have hre : Xpq (p' + 1) q z = z.1 0 * Xpq p' q z - z.2 0 * Ypq p' q z := by
      unfold Ypq Xpq; rw [hmul, Complex.mul_re, z1CLM_apply]; simp
    rw [hre]; push_cast; ring

lemma poisson_I2_Ypq (p q : ℕ) (z : PhaseSpace) :
    poisson I2 (Ypq p q) z = (q : ℝ) * Xpq p q z := by
  rw [poisson_eq_coords]; simp only [dQ0_I2, dP0_I2, dQ1_I2, dP1_I2, zero_mul, sub_zero, zero_add]
  cases q with
  | zero => simp [dQ1_Ypq, dP1_Ypq]
  | succ q' =>
    rw [dP1_Ypq, dQ1_Ypq, Nat.succ_sub_one]
    have hmul : Upq p (q' + 1) z = z2CLM z * Upq p q' z := by
      unfold Upq; rw [pow_succ']; ring
    have hre : Xpq p (q' + 1) z = z.1 1 * Xpq p q' z - z.2 1 * Ypq p q' z := by
      unfold Ypq Xpq; rw [hmul, Complex.mul_re, z2CLM_apply]; simp
    rw [hre]; push_cast; ring

/-- Derivatives and Poisson brackets of `Rpq` and `Cpq`. -/
lemma poisson_Rpq_eq {hp hq : ℕ} {G : PhaseSpace → ℝ} {z : PhaseSpace}
    (h1 : I1 z ≠ 0) (h2 : I2 z ≠ 0) :
    poisson (Rpq hp hq) G z =
      ((hp : ℝ) / I1 z * poisson I1 G z + (hq : ℝ) / I2 z * poisson I2 G z) * Rpq hp hq z := by
  have hpow : ∀ (F : PhaseSpace → ℝ) (k : ℕ), DifferentiableAt ℝ F z →
      poisson (fun w => (2 * F w) ^ k) G z = (k : ℝ) * (2 * F z) ^ (k - 1) * (2 * poisson F G z) := by
    intro F k hF
    induction k with
    | zero =>
      simp only [pow_zero, Nat.cast_zero, zero_mul]
      unfold poisson
      have : fderiv ℝ (fun _ : PhaseSpace => (1 : ℝ)) z = 0 := fderiv_const_apply (1 : ℝ)
      rw [this]; simp
    | succ k' ih =>
      have hfun : (fun w => (2 * F w) ^ (k' + 1)) = fun w => (2 * F w) * (2 * F w) ^ k' := by
        ext w; rw [pow_succ']
      have hd1 : DifferentiableAt ℝ (fun w => 2 * F w) z := hF.const_mul 2
      have hd2 : DifferentiableAt ℝ (fun w => (2 * F w) ^ k') z := hd1.pow k'
      rw [hfun, poisson_mul_left hd1 hd2, ih, poisson_const_mul_left hF]
      cases k' with
      | zero => simp
      | succ m =>
        simp only [Nat.add_sub_cancel, Nat.cast_add, Nat.cast_one]
        rw [pow_succ' (2 * F z) m]
        ring
  have h1d : DifferentiableAt ℝ I1 z := contDiff_I1.differentiable (by simp) z
  have h2d : DifferentiableAt ℝ I2 z := contDiff_I2.differentiable (by simp) z
  have hd1 : DifferentiableAt ℝ (fun w => (2 * I1 w) ^ hp) z := (h1d.const_mul 2).pow hp
  have hd2 : DifferentiableAt ℝ (fun w => (2 * I2 w) ^ hq) z := (h2d.const_mul 2).pow hq
  have hfun : Rpq hp hq = fun w => (2 * I1 w) ^ hp * (2 * I2 w) ^ hq := rfl
  rw [hfun, poisson_mul_left hd1 hd2, hpow I1 hp h1d, hpow I2 hq h2d]
  dsimp only
  have hA : (hp : ℝ) * (2 * I1 z) ^ (hp - 1) * (2 * poisson I1 G z) =
      ((hp : ℝ) / I1 z * poisson I1 G z) * (2 * I1 z) ^ hp := by
    cases hp with
    | zero => simp
    | succ m =>
      simp only [Nat.add_sub_cancel]
      rw [pow_succ']
      field_simp [h1]
  have hB : (hq : ℝ) * (2 * I2 z) ^ (hq - 1) * (2 * poisson I2 G z) =
      ((hq : ℝ) / I2 z * poisson I2 G z) * (2 * I2 z) ^ hq := by
    cases hq with
    | zero => simp
    | succ m =>
      simp only [Nat.add_sub_cancel]
      rw [pow_succ']
      field_simp [h2]
  rw [hA, hB]; ring

lemma poisson_Cpq_L {hp hq : ℕ} (hqpos : 0 < hq) {z : PhaseSpace}
    (h1 : I1 z ≠ 0) (h2 : I2 z ≠ 0) :
    poisson (Cpq hp hq) (fun w => I1 w - ((hp : ℝ) / (hq : ℝ)) * I2 w) z = 0 := by
  have hRne : Rpq hp hq z ≠ 0 := by
    unfold Rpq
    exact mul_ne_zero (pow_ne_zero _ (mul_ne_zero two_ne_zero h1))
                      (pow_ne_zero _ (mul_ne_zero two_ne_zero h2))
  have hX : DifferentiableAt ℝ (Xpq (2 * hp) (2 * hq)) z :=
    (contDiff_Xpq _ _).differentiable (by simp) z
  have hR : DifferentiableAt ℝ (Rpq hp hq) z :=
    (contDiff_Rpq _ _).differentiable (by simp) z
  have hI1d : DifferentiableAt ℝ I1 z := contDiff_I1.differentiable (by simp) z
  have hI2d : DifferentiableAt ℝ I2 z := contDiff_I2.differentiable (by simp) z
  have hXL : poisson (Xpq (2 * hp) (2 * hq)) (fun w => I1 w - ((hp : ℝ) / (hq : ℝ)) * I2 w) z = 0 := by
    rw [poisson_sub_right hI1d (hI2d.const_mul _), poisson_const_mul_right hI2d,
        poisson_antisymm _ I1, poisson_antisymm _ I2, poisson_I1_Xpq, poisson_I2_Xpq]
    have hqne : (hq : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr (Nat.ne_of_gt hqpos)
    push_cast
    field_simp [hqne]
    ring
  have hRL : poisson (Rpq hp hq) (fun w => I1 w - ((hp : ℝ) / (hq : ℝ)) * I2 w) z = 0 := by
    rw [poisson_Rpq_eq h1 h2, poisson_sub_right hI1d (hI2d.const_mul _),
        poisson_const_mul_right hI2d, poisson_self, poisson_I1_I2,
        poisson_sub_right hI1d (hI2d.const_mul _), poisson_const_mul_right hI2d,
        poisson_antisymm I2 I1, poisson_I1_I2, poisson_self]
    ring
  unfold Cpq
  rw [poisson_div_left hX hR hRne, hXL, hRL]
  simp

lemma poisson_Cpq_Xpq {hp hq : ℕ} {z : PhaseSpace} (h1 : I1 z ≠ 0) (h2 : I2 z ≠ 0) :
    poisson (Cpq hp hq) (Xpq (2 * hp) (2 * hq)) z =
      (((2 * hp : ℝ) ^ 2 / (2 * I1 z) + (2 * hq : ℝ) ^ 2 / (2 * I2 z)) *
       Xpq (2 * hp) (2 * hq) z * Ypq (2 * hp) (2 * hq) z) / Rpq hp hq z := by
  have hRne : Rpq hp hq z ≠ 0 := by
    unfold Rpq
    exact mul_ne_zero (pow_ne_zero _ (mul_ne_zero two_ne_zero h1))
                      (pow_ne_zero _ (mul_ne_zero two_ne_zero h2))
  have hX : DifferentiableAt ℝ (Xpq (2 * hp) (2 * hq)) z :=
    (contDiff_Xpq _ _).differentiable (by simp) z
  have hR : DifferentiableAt ℝ (Rpq hp hq) z :=
    (contDiff_Rpq _ _).differentiable (by simp) z
  unfold Cpq
  rw [poisson_div_left hX hR hRne, poisson_self, zero_mul, zero_sub,
      poisson_Rpq_eq h1 h2, poisson_I1_Xpq, poisson_I2_Xpq]
  push_cast
  field_simp [hRne, h1, h2]
  ring

/-! ## Section 3b: Explicit C² Bounds for `Cpq` on Annulus `A_n` -/

lemma nat_sq_le_four_pow (d : ℕ) : (d : ℝ) ^ 2 ≤ (4 : ℝ) ^ d := by
  induction d with
  | zero => norm_num
  | succ k ih =>
    cases k with
    | zero => norm_num
    | succ m =>
      push_cast at ih ⊢
      have h4 : (4 : ℝ) ^ (m + 1 + 1) = (4 : ℝ) ^ (m + 1) * 4 := pow_succ _ _
      have h1 : (1 : ℝ) ≤ (4 : ℝ) ^ (m + 1) := one_le_pow₀ (by norm_num)
      nlinarith [Nat.cast_nonneg (α := ℝ) m]

lemma nat_le_four_pow (d : ℕ) : (d : ℝ) ≤ (4 : ℝ) ^ d := by
  cases d with
  | zero => norm_num
  | succ k =>
    have h1 : (1 : ℝ) ≤ ((k + 1 : ℕ) : ℝ) := by exact_mod_cast Nat.succ_pos k
    have h2 := nat_sq_le_four_pow (k + 1)
    nlinarith

lemma Rpq_lower_bound {hp hq : ℕ} {δ : ℝ} {z : PhaseSpace} (hδ : 0 < δ)
    (h1 : δ ^ 2 / 8 ≤ I1 z) (h2 : δ ^ 2 / 8 ≤ I2 z) :
    (δ / 2) ^ (2 * hp + 2 * hq) ≤ Rpq hp hq z := by
  unfold Rpq
  have h1' : (δ / 2) ^ 2 ≤ 2 * I1 z := by linarith
  have h2' : (δ / 2) ^ 2 ≤ 2 * I2 z := by linarith
  have hsqnn : 0 ≤ (δ / 2) ^ 2 := by positivity
  calc (δ / 2) ^ (2 * hp + 2 * hq)
      = ((δ / 2) ^ 2) ^ hp * ((δ / 2) ^ 2) ^ hq := by rw [pow_add, pow_mul, pow_mul]
    _ ≤ (2 * I1 z) ^ hp * (2 * I2 z) ^ hq :=
        mul_le_mul (pow_le_pow_left₀ hsqnn h1' hp) (pow_le_pow_left₀ hsqnn h2' hq)
          (pow_nonneg hsqnn hq) (pow_nonneg (by linarith [I1_nonneg z]) hp)

lemma Rpq_le_one (hp hq : ℕ) {z : PhaseSpace} (hz : ‖z‖ ≤ 1 / 2) : Rpq hp hq z ≤ 1 := by
  unfold Rpq
  have h1 : 2 * I1 z ≤ 1 := by
    have := I1_le_norm_sq z
    have hsq : ‖z‖ ^ 2 ≤ (1 / 2 : ℝ) ^ 2 := pow_le_pow_left₀ (norm_nonneg z) hz 2
    linarith
  have h2 : 2 * I2 z ≤ 1 := by
    have := I2_le_norm_sq z
    have hsq : ‖z‖ ^ 2 ≤ (1 / 2 : ℝ) ^ 2 := pow_le_pow_left₀ (norm_nonneg z) hz 2
    linarith
  have h1nn : 0 ≤ 2 * I1 z := by linarith [I1_nonneg z]
  have h2nn : 0 ≤ 2 * I2 z := by linarith [I2_nonneg z]
  calc (2 * I1 z) ^ hp * (2 * I2 z) ^ hq
      ≤ 1 ^ hp * 1 ^ hq :=
        mul_le_mul (pow_le_pow_left₀ h1nn h1 hp) (pow_le_pow_left₀ h2nn h2 hq)
          (pow_nonneg h2nn hq) (by positivity)
    _ = 1 := by simp

lemma fderiv_Rpq_div_Rpq {hp hq : ℕ} {z : PhaseSpace} (h1 : I1 z ≠ 0) (h2 : I2 z ≠ 0)
    (u : PhaseSpace) :
    fderiv ℝ (Rpq hp hq) z u / Rpq hp hq z =
      (hp : ℝ) / I1 z * fderiv ℝ I1 z u + (hq : ℝ) / I2 z * fderiv ℝ I2 z u := by
  have hRne : Rpq hp hq z ≠ 0 := by
    unfold Rpq
    exact mul_ne_zero (pow_ne_zero _ (mul_ne_zero two_ne_zero h1))
                      (pow_ne_zero _ (mul_ne_zero two_ne_zero h2))
  have hpow : ∀ (F : PhaseSpace → ℝ) (k : ℕ), DifferentiableAt ℝ F z →
      fderiv ℝ (fun w => (2 * F w) ^ k) z u =
        (k : ℝ) * (2 * F z) ^ (k - 1) * (2 * fderiv ℝ F z u) := by
    intro F k hF
    induction k with
    | zero => simp [fderiv_const_apply]
    | succ k' ih =>
      have hfun : (fun w => (2 * F w) ^ (k' + 1)) = fun w => (2 * F w) * (2 * F w) ^ k' := by
        ext w; rw [pow_succ']
      have hd1 : DifferentiableAt ℝ (fun w => 2 * F w) z := hF.const_mul 2
      have hd2 : DifferentiableAt ℝ (fun w => (2 * F w) ^ k') z := hd1.pow k'
      rw [hfun, fderiv_fun_mul hd1 hd2]
      simp only [add_apply, smul_apply, smul_eq_mul]
      rw [ih, fderiv_const_mul hF]
      simp only [smul_apply, smul_eq_mul]
      cases k' with
      | zero => simp
      | succ m =>
        simp only [Nat.add_sub_cancel, Nat.cast_add, Nat.cast_one]
        rw [pow_succ' (2 * F z) m]
        ring
  have h1d : DifferentiableAt ℝ I1 z := contDiff_I1.differentiable (by simp) z
  have h2d : DifferentiableAt ℝ I2 z := contDiff_I2.differentiable (by simp) z
  have hd1 : DifferentiableAt ℝ (fun w => (2 * I1 w) ^ hp) z := (h1d.const_mul 2).pow hp
  have hd2 : DifferentiableAt ℝ (fun w => (2 * I2 w) ^ hq) z := (h2d.const_mul 2).pow hq
  have hfun : Rpq hp hq = fun w => (2 * I1 w) ^ hp * (2 * I2 w) ^ hq := rfl
  rw [hfun, fderiv_fun_mul hd1 hd2]
  simp only [add_apply, smul_apply, smul_eq_mul]
  rw [hpow I1 hp h1d, hpow I2 hq h2d]
  have hA : (hp : ℝ) * (2 * I1 z) ^ (hp - 1) * (2 * fderiv ℝ I1 z u) =
      ((hp : ℝ) / I1 z * fderiv ℝ I1 z u) * (2 * I1 z) ^ hp := by
    cases hp with
    | zero => simp
    | succ m => simp only [Nat.add_sub_cancel]; rw [pow_succ']; field_simp [h1]
  have hB : (hq : ℝ) * (2 * I2 z) ^ (hq - 1) * (2 * fderiv ℝ I2 z u) =
      ((hq : ℝ) / I2 z * fderiv ℝ I2 z u) * (2 * I2 z) ^ hq := by
    cases hq with
    | zero => simp
    | succ m => simp only [Nat.add_sub_cancel]; rw [pow_succ']; field_simp [h2]
  rw [hA, hB]
  have hRne' : (2 * I1 z) ^ hp * (2 * I2 z) ^ hq ≠ 0 := hRne
  field_simp [hRne']
  ring

lemma abs_fderiv_I1_basis_le {z : PhaseSpace} (hz : ‖z‖ ≤ 1 / 2)
    {u : PhaseSpace} (hu : u ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace)) :
    |fderiv ℝ I1 z u| ≤ 1 / 2 := by
  rcases hu with rfl | rfl | rfl | rfl
  · change |dQ 0 I1 z| ≤ _; rw [dQ0_I1]; exact (abs_fst_le_norm z 0).trans hz
  · change |dQ 1 I1 z| ≤ _; rw [dQ1_I1]; norm_num
  · change |dP 0 I1 z| ≤ _; rw [dP0_I1]; exact (abs_snd_le_norm z 0).trans hz
  · change |dP 1 I1 z| ≤ _; rw [dP1_I1]; norm_num

lemma abs_fderiv_I2_basis_le {z : PhaseSpace} (hz : ‖z‖ ≤ 1 / 2)
    {u : PhaseSpace} (hu : u ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace)) :
    |fderiv ℝ I2 z u| ≤ 1 / 2 := by
  rcases hu with rfl | rfl | rfl | rfl
  · change |dQ 0 I2 z| ≤ _; rw [dQ0_I2]; norm_num
  · change |dQ 1 I2 z| ≤ _; rw [dQ1_I2]; exact (abs_fst_le_norm z 1).trans hz
  · change |dP 0 I2 z| ≤ _; rw [dP0_I2]; norm_num
  · change |dP 1 I2 z| ≤ _; rw [dP1_I2]; exact (abs_snd_le_norm z 1).trans hz

lemma abs_fderiv_Rpq_div_Rpq_le {hp hq : ℕ} {δ : ℝ} {z : PhaseSpace}
    (hδ : 0 < δ) (hz : ‖z‖ ≤ 1 / 2)
    (h1 : δ ^ 2 / 8 ≤ I1 z) (h2 : δ ^ 2 / 8 ≤ I2 z)
    {u : PhaseSpace} (hu : u ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace)) :
    |fderiv ℝ (Rpq hp hq) z u / Rpq hp hq z| ≤ 4 * (2 * hp + 2 * hq : ℝ) / δ ^ 2 := by
  have h1pos : 0 < I1 z := lt_of_lt_of_le (by positivity) h1
  have h2pos : 0 < I2 z := lt_of_lt_of_le (by positivity) h2
  rw [fderiv_Rpq_div_Rpq h1pos.ne' h2pos.ne' u]
  have b1 : |(hp : ℝ) / I1 z * fderiv ℝ I1 z u| ≤ 4 * (hp : ℝ) / δ ^ 2 := by
    rw [abs_mul, abs_div, Nat.abs_cast, abs_of_pos h1pos]
    calc (hp : ℝ) / I1 z * |fderiv ℝ I1 z u|
        ≤ (hp : ℝ) / (δ ^ 2 / 8) * (1 / 2) := by
          gcongr
          exact abs_fderiv_I1_basis_le hz hu
      _ = 4 * (hp : ℝ) / δ ^ 2 := by ring
  have b2 : |(hq : ℝ) / I2 z * fderiv ℝ I2 z u| ≤ 4 * (hq : ℝ) / δ ^ 2 := by
    rw [abs_mul, abs_div, Nat.abs_cast, abs_of_pos h2pos]
    calc (hq : ℝ) / I2 z * |fderiv ℝ I2 z u|
        ≤ (hq : ℝ) / (δ ^ 2 / 8) * (1 / 2) := by
          gcongr
          exact abs_fderiv_I2_basis_le hz hu
      _ = 4 * (hq : ℝ) / δ ^ 2 := by ring
  have hadd := abs_add_le ((hp : ℝ) / I1 z * fderiv ℝ I1 z u) ((hq : ℝ) / I2 z * fderiv ℝ I2 z u)
  have hnonneg : (0 : ℝ) ≤ 4 * (hp : ℝ) / δ ^ 2 + 4 * (hq : ℝ) / δ ^ 2 := by positivity
  have h4eq : 4 * (2 * (hp : ℝ) + 2 * (hq : ℝ)) / δ ^ 2 =
      2 * (4 * (hp : ℝ) / δ ^ 2 + 4 * (hq : ℝ) / δ ^ 2) := by ring
  linarith

lemma abs_fderiv_Cpq_basis_le {hp hq : ℕ} {δ : ℝ} {z : PhaseSpace}
    (hδpos : 0 < δ) (hδle : δ ≤ 1 / 16) (hd2 : 2 ≤ 2 * hp + 2 * hq)
    (hz : ‖z‖ ≤ 1 / 2) (h1 : δ ^ 2 / 8 ≤ I1 z) (h2 : δ ^ 2 / 8 ≤ I2 z)
    {u : PhaseSpace} (hu : u ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace)) :
    |fderiv ℝ (Cpq hp hq) z u| ≤
      5 * (2 * hp + 2 * hq : ℝ) * (2 / δ) ^ (2 * hp + 2 * hq) := by
  have hRlb : (δ / 2) ^ (2 * hp + 2 * hq) ≤ Rpq hp hq z := Rpq_lower_bound hδpos h1 h2
  have hRpos : 0 < Rpq hp hq z := lt_of_lt_of_le (by positivity) hRlb
  have hX : DifferentiableAt ℝ (Xpq (2 * hp) (2 * hq)) z :=
    (contDiff_Xpq _ _).differentiable (by simp) z
  have hR : DifferentiableAt ℝ (Rpq hp hq) z :=
    (contDiff_Rpq _ _).differentiable (by simp) z
  have hf : fderiv ℝ (Cpq hp hq) z u =
      fderiv ℝ (Xpq (2 * hp) (2 * hq)) z u / Rpq hp hq z -
      Cpq hp hq z * (fderiv ℝ (Rpq hp hq) z u / Rpq hp hq z) := by
    unfold Cpq
    rw [(hasFDerivAt_fun_div hX.hasFDerivAt hR.hasFDerivAt hRpos.ne').fderiv]
    simp only [sub_apply, smul_apply, smul_eq_mul]
    field_simp [hRpos.ne']
  rw [hf]
  have hXu : |fderiv ℝ (Xpq (2 * hp) (2 * hq)) z u| ≤ (2 * hp + 2 * hq : ℝ) := by
    have hq' := abs_dQ_Xpq_le (2 * hp) (2 * hq) hz
    have hp' := abs_dP_Xpq_le (2 * hp) (2 * hq) hz
    push_cast at hq' hp'
    rcases hu with rfl | rfl | rfl | rfl
    · exact hq' 0
    · exact hq' 1
    · exact hp' 0
    · exact hp' 1
  have hC1 : |Cpq hp hq z| ≤ 1 := by
    unfold Cpq
    rw [abs_div, abs_of_pos hRpos, div_le_one hRpos]
    exact abs_Xpq_le_Rpq hp hq z
  have hinvR : 1 / Rpq hp hq z ≤ (2 / δ) ^ (2 * hp + 2 * hq) := by
    rw [div_le_iff₀ hRpos]
    have hprod : (2 / δ) ^ (2 * hp + 2 * hq) * (δ / 2) ^ (2 * hp + 2 * hq) = 1 := by
      rw [← mul_pow]; field_simp [hδpos.ne']; ring
    calc (1 : ℝ) = (2 / δ) ^ (2 * hp + 2 * hq) * (δ / 2) ^ (2 * hp + 2 * hq) := hprod.symm
      _ ≤ (2 / δ) ^ (2 * hp + 2 * hq) * Rpq hp hq z := by gcongr
  have ht1 : |fderiv ℝ (Xpq (2 * hp) (2 * hq)) z u / Rpq hp hq z| ≤
      (2 * hp + 2 * hq : ℝ) * (2 / δ) ^ (2 * hp + 2 * hq) := by
    rw [abs_div, abs_of_pos hRpos, div_eq_mul_one_div]
    exact mul_le_mul hXu hinvR (by positivity) (by positivity)
  have hpow2 : (2 / δ) ^ 2 ≤ (2 / δ) ^ (2 * hp + 2 * hq) :=
    pow_le_pow_right₀ (by rw [le_div_iff₀ hδpos]; linarith) hd2
  have h4inv : 4 / δ ^ 2 = (2 / δ) ^ 2 := by ring
  have ht2 : |Cpq hp hq z * (fderiv ℝ (Rpq hp hq) z u / Rpq hp hq z)| ≤
      4 * (2 * hp + 2 * hq : ℝ) * (2 / δ) ^ (2 * hp + 2 * hq) := by
    rw [abs_mul]
    have hLR := abs_fderiv_Rpq_div_Rpq_le (hp := hp) (hq := hq) hδpos hz h1 h2 hu
    calc |Cpq hp hq z| * |fderiv ℝ (Rpq hp hq) z u / Rpq hp hq z|
        ≤ 1 * (4 * (2 * hp + 2 * hq : ℝ) / δ ^ 2) :=
          mul_le_mul hC1 hLR (abs_nonneg _) zero_le_one
      _ = (2 * hp + 2 * hq : ℝ) * (2 / δ) ^ 2 := by ring
      _ ≤ (2 * hp + 2 * hq : ℝ) * (2 / δ) ^ (2 * hp + 2 * hq) := by gcongr
      _ ≤ 4 * (2 * hp + 2 * hq : ℝ) * (2 / δ) ^ (2 * hp + 2 * hq) := by
          have : 0 ≤ (2 * hp + 2 * hq : ℝ) * (2 / δ) ^ (2 * hp + 2 * hq) := by positivity
          linarith
  calc |fderiv ℝ (Xpq (2 * hp) (2 * hq)) z u / Rpq hp hq z -
        Cpq hp hq z * (fderiv ℝ (Rpq hp hq) z u / Rpq hp hq z)|
      ≤ |fderiv ℝ (Xpq (2 * hp) (2 * hq)) z u / Rpq hp hq z| +
        |Cpq hp hq z * (fderiv ℝ (Rpq hp hq) z u / Rpq hp hq z)| := abs_sub _ _
    _ ≤ 5 * (2 * hp + 2 * hq : ℝ) * (2 / δ) ^ (2 * hp + 2 * hq) := by linarith

private lemma abs_fderiv_dI1_basis_le (z : PhaseSpace) {u v : PhaseSpace}
    (hu : u ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace))
    (hv : v ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace)) :
    |fderiv ℝ (fun w => fderiv ℝ I1 w v) z u| ≤ 1 := by
  have hlin : (fun w => fderiv ℝ I1 w v) = fun w => w.1 0 * v.1 0 + w.2 0 * v.2 0 := by
    ext w; rw [(hasFDerivAt_I1 w).fderiv]; simp [projQ, projP]
  have hdL : HasFDerivAt (fun w => fderiv ℝ I1 w v) (v.1 0 • projQ 0 + v.2 0 • projP 0) z := by
    rw [hlin]
    have h' := ((projQ 0).hasFDerivAt (x := z)).const_mul (v.1 0) |>.fun_add
               (((projP 0).hasFDerivAt (x := z)).const_mul (v.2 0))
    have hfn : (fun w => v.1 0 * projQ 0 w + v.2 0 * projP 0 w) =
        fun w => w.1 0 * v.1 0 + w.2 0 * v.2 0 := by ext w; simp [projQ, projP]; ring
    rwa [hfn] at h'
  rw [hdL.fderiv]
  rcases hu with rfl | rfl | rfl | rfl <;> rcases hv with rfl | rfl | rfl | rfl <;>
    simp [projQ, projP, eQ, eP]

private lemma abs_fderiv_dI2_basis_le (z : PhaseSpace) {u v : PhaseSpace}
    (hu : u ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace))
    (hv : v ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace)) :
    |fderiv ℝ (fun w => fderiv ℝ I2 w v) z u| ≤ 1 := by
  have hlin : (fun w => fderiv ℝ I2 w v) = fun w => w.1 1 * v.1 1 + w.2 1 * v.2 1 := by
    ext w; rw [(hasFDerivAt_I2 w).fderiv]; simp [projQ, projP]
  have hdL : HasFDerivAt (fun w => fderiv ℝ I2 w v) (v.1 1 • projQ 1 + v.2 1 • projP 1) z := by
    rw [hlin]
    have h' := ((projQ 1).hasFDerivAt (x := z)).const_mul (v.1 1) |>.fun_add
               (((projP 1).hasFDerivAt (x := z)).const_mul (v.2 1))
    have hfn : (fun w => v.1 1 * projQ 1 w + v.2 1 * projP 1 w) =
        fun w => w.1 1 * v.1 1 + w.2 1 * v.2 1 := by ext w; simp [projQ, projP]; ring
    rwa [hfn] at h'
  rw [hdL.fderiv]
  rcases hu with rfl | rfl | rfl | rfl <;> rcases hv with rfl | rfl | rfl | rfl <;>
    simp [projQ, projP, eQ, eP]

private lemma abs_fderiv_LRv_basis_le {hp hq : ℕ} {δ : ℝ} {z : PhaseSpace}
    (hδpos : 0 < δ) (hδle : δ ≤ 1 / 16) (hz : ‖z‖ ≤ 1 / 2)
    (h1 : δ ^ 2 / 8 ≤ I1 z) (h2 : δ ^ 2 / 8 ≤ I2 z)
    {u v : PhaseSpace}
    (hu : u ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace))
    (hv : v ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace)) :
    |fderiv ℝ (fun w => (hp : ℝ) / I1 w * fderiv ℝ I1 w v + (hq : ℝ) / I2 w * fderiv ℝ I2 w v) z u| ≤
      2 * ((2 * hp + 2 * hq : ℕ) : ℝ) * (2 / δ) ^ 4 := by
  set d : ℕ := 2 * hp + 2 * hq
  have hd_cast : (d : ℝ) = 2 * (hp : ℝ) + 2 * (hq : ℝ) := by unfold d; push_cast; ring
  have h1pos : 0 < I1 z := lt_of_lt_of_le (by positivity) h1
  have h2pos : 0 < I2 z := lt_of_lt_of_le (by positivity) h2
  have hI1d : DifferentiableAt ℝ I1 z := contDiff_I1.differentiable (by simp) z
  have hI2d : DifferentiableAt ℝ I2 z := contDiff_I2.differentiable (by simp) z
  have hI1v : DifferentiableAt ℝ (fun w => fderiv ℝ I1 w v) z :=
    ((contDiff_I1.contDiffAt.of_le (by simp : (2 : WithTop ℕ∞) ≤ ⊤)).fderiv_right (m := 1) (by norm_num) |>.differentiableAt (by norm_num)).clm_apply (differentiableAt_const v)
  have hI2v : DifferentiableAt ℝ (fun w => fderiv ℝ I2 w v) z :=
    ((contDiff_I2.contDiffAt.of_le (by simp : (2 : WithTop ℕ∞) ≤ ⊤)).fderiv_right (m := 1) (by norm_num) |>.differentiableAt (by norm_num)).clm_apply (differentiableAt_const v)
  have hI1_der := abs_fderiv_dI1_basis_le z hu hv
  have hI2_der := abs_fderiv_dI2_basis_le z hu hv
  have hdT1 := (hasFDerivAt_fun_div (hasFDerivAt_const ((hp : ℝ)) z) hI1d.hasFDerivAt h1pos.ne').fun_mul
    hI1v.hasFDerivAt
  have hdT2 := (hasFDerivAt_fun_div (hasFDerivAt_const ((hq : ℝ)) z) hI2d.hasFDerivAt h2pos.ne').fun_mul
    hI2v.hasFDerivAt
  have hLRd : fderiv ℝ (fun w => (hp : ℝ) / I1 w * fderiv ℝ I1 w v + (hq : ℝ) / I2 w * fderiv ℝ I2 w v) z u =
      ((hp : ℝ) / I1 z * fderiv ℝ (fun w => fderiv ℝ I1 w v) z u -
       (hp : ℝ) / (I1 z) ^ 2 * fderiv ℝ I1 z u * fderiv ℝ I1 z v) +
      ((hq : ℝ) / I2 z * fderiv ℝ (fun w => fderiv ℝ I2 w v) z u -
       (hq : ℝ) / (I2 z) ^ 2 * fderiv ℝ I2 z u * fderiv ℝ I2 z v) := by
    rw [(hdT1.fun_add hdT2).fderiv]
    simp only [add_apply, sub_apply, smul_apply, zero_apply, smul_eq_mul, mul_zero, zero_sub]
    ring
  rw [hLRd]
  have b11 : |(hp : ℝ) / I1 z * fderiv ℝ (fun w => fderiv ℝ I1 w v) z u| ≤ 8 * (hp : ℝ) / δ ^ 2 := by
    rw [abs_mul, abs_div, Nat.abs_cast, abs_of_pos h1pos]
    calc (hp : ℝ) / I1 z * |fderiv ℝ (fun w => fderiv ℝ I1 w v) z u|
        ≤ (hp : ℝ) / (δ ^ 2 / 8) * 1 := by gcongr
      _ = 8 * (hp : ℝ) / δ ^ 2 := by ring
  have b12 : |(hp : ℝ) / (I1 z) ^ 2 * fderiv ℝ I1 z u * fderiv ℝ I1 z v| ≤ 16 * (hp : ℝ) / δ ^ 4 := by
    rw [abs_mul, abs_mul, abs_div, Nat.abs_cast, abs_of_pos (sq_pos_of_pos h1pos)]
    have hsq1 : (δ ^ 2 / 8) ^ 2 ≤ (I1 z) ^ 2 := pow_le_pow_left₀ (by positivity) h1 2
    calc (hp : ℝ) / (I1 z) ^ 2 * |fderiv ℝ I1 z u| * |fderiv ℝ I1 z v|
        ≤ (hp : ℝ) / (δ ^ 2 / 8) ^ 2 * (1 / 2) * (1 / 2) := by
          gcongr
          · exact abs_fderiv_I1_basis_le hz hu
          · exact abs_fderiv_I1_basis_le hz hv
      _ = 16 * (hp : ℝ) / δ ^ 4 := by ring
  have b21 : |(hq : ℝ) / I2 z * fderiv ℝ (fun w => fderiv ℝ I2 w v) z u| ≤ 8 * (hq : ℝ) / δ ^ 2 := by
    rw [abs_mul, abs_div, Nat.abs_cast, abs_of_pos h2pos]
    calc (hq : ℝ) / I2 z * |fderiv ℝ (fun w => fderiv ℝ I2 w v) z u|
        ≤ (hq : ℝ) / (δ ^ 2 / 8) * 1 := by gcongr
      _ = 8 * (hq : ℝ) / δ ^ 2 := by ring
  have b22 : |(hq : ℝ) / (I2 z) ^ 2 * fderiv ℝ I2 z u * fderiv ℝ I2 z v| ≤ 16 * (hq : ℝ) / δ ^ 4 := by
    rw [abs_mul, abs_mul, abs_div, Nat.abs_cast, abs_of_pos (sq_pos_of_pos h2pos)]
    have hsq2 : (δ ^ 2 / 8) ^ 2 ≤ (I2 z) ^ 2 := pow_le_pow_left₀ (by positivity) h2 2
    calc (hq : ℝ) / (I2 z) ^ 2 * |fderiv ℝ I2 z u| * |fderiv ℝ I2 z v|
        ≤ (hq : ℝ) / (δ ^ 2 / 8) ^ 2 * (1 / 2) * (1 / 2) := by
          gcongr
          · exact abs_fderiv_I2_basis_le hz hu
          · exact abs_fderiv_I2_basis_le hz hv
      _ = 16 * (hq : ℝ) / δ ^ 4 := by ring
  have hδsq : δ ^ 2 ≤ 1 := by nlinarith
  have h8_le : 8 / δ ^ 2 ≤ 16 / δ ^ 4 := by
    rw [div_le_div_iff₀ (by positivity) (by positivity)]
    nlinarith
  have hsum1 : |((hp : ℝ) / I1 z * fderiv ℝ (fun w => fderiv ℝ I1 w v) z u -
      (hp : ℝ) / (I1 z) ^ 2 * fderiv ℝ I1 z u * fderiv ℝ I1 z v)| ≤ 32 * (hp : ℝ) / δ ^ 4 := by
    have htri := abs_sub ((hp : ℝ) / I1 z * fderiv ℝ (fun w => fderiv ℝ I1 w v) z u)
                         ((hp : ℝ) / (I1 z) ^ 2 * fderiv ℝ I1 z u * fderiv ℝ I1 z v)
    have h1' : 8 * (hp : ℝ) / δ ^ 2 ≤ 16 * (hp : ℝ) / δ ^ 4 := by
      calc 8 * (hp : ℝ) / δ ^ 2 = (hp : ℝ) * (8 / δ ^ 2) := by ring
        _ ≤ (hp : ℝ) * (16 / δ ^ 4) := mul_le_mul_of_nonneg_left h8_le (Nat.cast_nonneg hp)
        _ = 16 * (hp : ℝ) / δ ^ 4 := by ring
    have h32' : 16 * (hp : ℝ) / δ ^ 4 + 16 * (hp : ℝ) / δ ^ 4 = 32 * (hp : ℝ) / δ ^ 4 := by ring
    linarith
  have hsum2 : |((hq : ℝ) / I2 z * fderiv ℝ (fun w => fderiv ℝ I2 w v) z u -
      (hq : ℝ) / (I2 z) ^ 2 * fderiv ℝ I2 z u * fderiv ℝ I2 z v)| ≤ 32 * (hq : ℝ) / δ ^ 4 := by
    have htri := abs_sub ((hq : ℝ) / I2 z * fderiv ℝ (fun w => fderiv ℝ I2 w v) z u)
                         ((hq : ℝ) / (I2 z) ^ 2 * fderiv ℝ I2 z u * fderiv ℝ I2 z v)
    have h2' : 8 * (hq : ℝ) / δ ^ 2 ≤ 16 * (hq : ℝ) / δ ^ 4 := by
      calc 8 * (hq : ℝ) / δ ^ 2 = (hq : ℝ) * (8 / δ ^ 2) := by ring
        _ ≤ (hq : ℝ) * (16 / δ ^ 4) := mul_le_mul_of_nonneg_left h8_le (Nat.cast_nonneg hq)
        _ = 16 * (hq : ℝ) / δ ^ 4 := by ring
    have h32' : 16 * (hq : ℝ) / δ ^ 4 + 16 * (hq : ℝ) / δ ^ 4 = 32 * (hq : ℝ) / δ ^ 4 := by ring
    linarith
  have hadd := abs_add_le
    ((hp : ℝ) / I1 z * fderiv ℝ (fun w => fderiv ℝ I1 w v) z u -
     (hp : ℝ) / (I1 z) ^ 2 * fderiv ℝ I1 z u * fderiv ℝ I1 z v)
    ((hq : ℝ) / I2 z * fderiv ℝ (fun w => fderiv ℝ I2 w v) z u -
     (hq : ℝ) / (I2 z) ^ 2 * fderiv ℝ I2 z u * fderiv ℝ I2 z v)
  have h32 : 32 * (hp : ℝ) / δ ^ 4 + 32 * (hq : ℝ) / δ ^ 4 = (d : ℝ) * (2 / δ) ^ 4 := by
    rw [hd_cast]; ring
  have hpos : 0 ≤ (d : ℝ) * (2 / δ) ^ 4 := by positivity
  linarith

lemma abs_snd_fderiv_Cpq_basis_le {hp hq : ℕ} {δ : ℝ} {z : PhaseSpace}
    (hδpos : 0 < δ) (hδle : δ ≤ 1 / 16) (hd2 : 2 ≤ 2 * hp + 2 * hq)
    (hz : ‖z‖ ≤ 1 / 2) (h1 : δ ^ 2 / 8 ≤ I1 z) (h2 : δ ^ 2 / 8 ≤ I2 z)
    {u v : PhaseSpace} (hu : u ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace))
    (hv : v ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace)) :
    |fderiv ℝ (fderiv ℝ (Cpq hp hq)) z u v| ≤
      100 * (2 * hp + 2 * hq : ℝ) ^ 2 * (2 / δ) ^ (2 * hp + 2 * hq + 4) := by
  set d : ℕ := 2 * hp + 2 * hq
  have hd_cast : (d : ℝ) = 2 * hp + 2 * hq := by simp [d]
  have h1pos : 0 < I1 z := lt_of_lt_of_le (by positivity) h1
  have h2pos : 0 < I2 z := lt_of_lt_of_le (by positivity) h2
  have hRlb : (δ / 2) ^ d ≤ Rpq hp hq z := Rpq_lower_bound hδpos h1 h2
  have hRpos : 0 < Rpq hp hq z := lt_of_lt_of_le (by positivity) hRlb
  have hinvR : 1 / Rpq hp hq z ≤ (2 / δ) ^ d := by
    rw [div_le_iff₀ hRpos]
    have hprod : (2 / δ) ^ d * (δ / 2) ^ d = 1 := by
      rw [← mul_pow]; field_simp [hδpos.ne']; ring
    calc (1 : ℝ) = (2 / δ) ^ d * (δ / 2) ^ d := hprod.symm
      _ ≤ (2 / δ) ^ d * Rpq hp hq z := by gcongr
  have h2d_ge : (2 : ℝ) ≤ 2 / δ := by rw [le_div_iff₀ hδpos]; linarith
  have h2d_ge1 : (1 : ℝ) ≤ 2 / δ := by linarith
  -- Express `w ↦ fderiv ℝ (Cpq hp hq) w v` near `z` as `dXv / R - C * LRv`
  have hopen : IsOpen {w : PhaseSpace | I1 w ≠ 0 ∧ I2 w ≠ 0} :=
    (contDiff_I1.continuous.isOpen_preimage _ isOpen_ne).inter
    (contDiff_I2.continuous.isOpen_preimage _ isOpen_ne)
  have hzmem : z ∈ {w : PhaseSpace | I1 w ≠ 0 ∧ I2 w ≠ 0} := ⟨h1pos.ne', h2pos.ne'⟩
  have hC2 : ContDiffAt ℝ 2 (Cpq hp hq) z := (contDiffAt_Cpq hRpos.ne').of_le (by simp)
  have hstep : fderiv ℝ (fderiv ℝ (Cpq hp hq)) z u v =
      fderiv ℝ (fun w => fderiv ℝ (Cpq hp hq) w v) z u := by
    have h1d : DifferentiableAt ℝ (fderiv ℝ (Cpq hp hq)) z :=
      (hC2.fderiv_right (m := 1) (by norm_num)).differentiableAt (by norm_num)
    have hcomp := (ContinuousLinearMap.apply ℝ ℝ v).hasFDerivAt.comp z h1d.hasFDerivAt
    change _ = fderiv ℝ ((ContinuousLinearMap.apply ℝ ℝ v) ∘ fderiv ℝ (Cpq hp hq)) z u
    rw [hcomp.fderiv]; rfl
  rw [hstep]
  let dXv : PhaseSpace → ℝ := fun w => fderiv ℝ (Xpq (2 * hp) (2 * hq)) w v
  let LRv : PhaseSpace → ℝ := fun w =>
    (hp : ℝ) / I1 w * fderiv ℝ I1 w v + (hq : ℝ) / I2 w * fderiv ℝ I2 w v
  have heq : (fun w => fderiv ℝ (Cpq hp hq) w v) =ᶠ[nhds z]
      fun w => dXv w / Rpq hp hq w - Cpq hp hq w * LRv w := by
    filter_upwards [hopen.mem_nhds hzmem] with w hw
    have hRw : Rpq hp hq w ≠ 0 := by
      unfold Rpq
      exact mul_ne_zero (pow_ne_zero _ (mul_ne_zero two_ne_zero hw.1))
                        (pow_ne_zero _ (mul_ne_zero two_ne_zero hw.2))
    have hXw : DifferentiableAt ℝ (Xpq (2 * hp) (2 * hq)) w :=
      (contDiff_Xpq _ _).differentiable (by simp) w
    have hRwd : DifferentiableAt ℝ (Rpq hp hq) w :=
      (contDiff_Rpq _ _).differentiable (by simp) w
    show fderiv ℝ (Cpq hp hq) w v = dXv w / Rpq hp hq w - Cpq hp hq w * LRv w
    unfold Cpq dXv LRv
    rw [(hasFDerivAt_fun_div hXw.hasFDerivAt hRwd.hasFDerivAt hRw).fderiv]
    simp only [sub_apply, smul_apply, smul_eq_mul]
    rw [← fderiv_Rpq_div_Rpq hw.1 hw.2 v]
    field_simp [hRw]
  rw [heq.fderiv_eq]
  -- Differentiate the 2 terms at z
  have hdXv : DifferentiableAt ℝ dXv z := by
    have h2X : ContDiffAt ℝ 2 (Xpq (2 * hp) (2 * hq)) z :=
      (contDiff_Xpq _ _).contDiffAt.of_le (by simp)
    have h1X : DifferentiableAt ℝ (fderiv ℝ (Xpq (2 * hp) (2 * hq))) z :=
      (h2X.fderiv_right (m := 1) (by norm_num)).differentiableAt (by norm_num)
    exact ((ContinuousLinearMap.apply ℝ ℝ v).hasFDerivAt.comp z h1X.hasFDerivAt).differentiableAt
  have hRd : DifferentiableAt ℝ (Rpq hp hq) z := (contDiff_Rpq _ _).differentiable (by simp) z
  have hCd : DifferentiableAt ℝ (Cpq hp hq) z := (contDiffAt_Cpq hRpos.ne').differentiableAt (by simp)
  have hI1v : DifferentiableAt ℝ (fun w => fderiv ℝ I1 w v) z := by
    have h2I : ContDiffAt ℝ 2 I1 z := contDiff_I1.contDiffAt.of_le (by simp)
    exact ((ContinuousLinearMap.apply ℝ ℝ v).hasFDerivAt.comp z
      ((h2I.fderiv_right (m := 1) (by norm_num)).differentiableAt (by norm_num)).hasFDerivAt).differentiableAt
  have hI2v : DifferentiableAt ℝ (fun w => fderiv ℝ I2 w v) z := by
    have h2I : ContDiffAt ℝ 2 I2 z := contDiff_I2.contDiffAt.of_le (by simp)
    exact ((ContinuousLinearMap.apply ℝ ℝ v).hasFDerivAt.comp z
      ((h2I.fderiv_right (m := 1) (by norm_num)).differentiableAt (by norm_num)).hasFDerivAt).differentiableAt
  have hI1d : DifferentiableAt ℝ I1 z := contDiff_I1.differentiable (by simp) z
  have hI2d : DifferentiableAt ℝ I2 z := contDiff_I2.differentiable (by simp) z
  have hLRv : DifferentiableAt ℝ LRv z := by
    unfold LRv
    exact ((hasFDerivAt_fun_div (hasFDerivAt_const _ z) hI1d.hasFDerivAt h1pos.ne').differentiableAt.fun_mul hI1v).fun_add
      ((hasFDerivAt_fun_div (hasFDerivAt_const _ z) hI2d.hasFDerivAt h2pos.ne').differentiableAt.fun_mul hI2v)
  have hdiv_d : DifferentiableAt ℝ (fun w => dXv w / Rpq hp hq w) z :=
    (hasFDerivAt_fun_div hdXv.hasFDerivAt hRd.hasFDerivAt hRpos.ne').differentiableAt
  rw [fderiv_fun_sub hdiv_d (hCd.fun_mul hLRv)]
  simp only [sub_apply]
  rw [(hasFDerivAt_fun_div hdXv.hasFDerivAt hRd.hasFDerivAt hRpos.ne').fderiv,
      fderiv_fun_mul hCd hLRv]
  simp only [sub_apply, add_apply,
    smul_apply, smul_eq_mul]
  -- Now bound each of the 4 pieces!
  -- Piece 1: |fderiv dXv z u| / R ≤ d^2 * (2/δ)^d
  have h_d2X : |fderiv ℝ dXv z u| ≤ (d : ℝ) ^ 2 := by
    have h2X : ContDiffAt ℝ 2 (Xpq (2 * hp) (2 * hq)) z :=
      (contDiff_Xpq _ _).contDiffAt.of_le (by simp)
    have h1X : DifferentiableAt ℝ (fderiv ℝ (Xpq (2 * hp) (2 * hq))) z :=
      (h2X.fderiv_right (m := 1) (by norm_num)).differentiableAt (by norm_num)
    have hcomp := (ContinuousLinearMap.apply ℝ ℝ v).hasFDerivAt.comp z h1X.hasFDerivAt
    have hdXv_eq : dXv = (ContinuousLinearMap.apply ℝ ℝ v) ∘ fderiv ℝ (Xpq (2 * hp) (2 * hq)) := rfl
    have heq' : fderiv ℝ dXv z u = fderiv ℝ (fderiv ℝ (Xpq (2 * hp) (2 * hq))) z u v := by
      rw [hdXv_eq, hcomp.fderiv]; rfl
    rw [heq']
    have hb := abs_snd_fderiv_Xpq_le (2 * hp) (2 * hq) hz u v hu hv
    simpa [d] using hb
  -- Piece 2: |dXv z| ≤ d
  have h_dX : |dXv z| ≤ (d : ℝ) := by
    have hq' := abs_dQ_Xpq_le (2 * hp) (2 * hq) hz
    have hp' := abs_dP_Xpq_le (2 * hp) (2 * hq) hz
    rw [hd_cast]
    push_cast at hq' hp'
    rcases hv with rfl | rfl | rfl | rfl
    · exact hq' 0
    · exact hq' 1
    · exact hp' 0
    · exact hp' 1
  -- Piece 3: |LRv z| and |fderiv R z u / R z| ≤ 4 d / δ^2 = d * (2/δ)^2
  have h_LRu : |fderiv ℝ (Rpq hp hq) z u / Rpq hp hq z| ≤ (d : ℝ) * (2 / δ) ^ 2 := by
    have hb := abs_fderiv_Rpq_div_Rpq_le (hp := hp) (hq := hq) hδpos hz h1 h2 hu
    have h4 : 4 * (2 * (hp : ℝ) + 2 * (hq : ℝ)) / δ ^ 2 = (d : ℝ) * (2 / δ) ^ 2 := by
      rw [hd_cast]; ring
    linarith
  have h_LRv : |LRv z| ≤ (d : ℝ) * (2 / δ) ^ 2 := by
    have heq' : LRv z = fderiv ℝ (Rpq hp hq) z v / Rpq hp hq z :=
      (fderiv_Rpq_div_Rpq h1pos.ne' h2pos.ne' v).symm
    rw [heq']
    have hb := abs_fderiv_Rpq_div_Rpq_le (hp := hp) (hq := hq) hδpos hz h1 h2 hv
    have h4 : 4 * (2 * (hp : ℝ) + 2 * (hq : ℝ)) / δ ^ 2 = (d : ℝ) * (2 / δ) ^ 2 := by
      rw [hd_cast]; ring
    linarith
  -- Piece 4: |fderiv LRv z u| ≤ 32 * d / δ^4 = 2 * d * (2/δ)^4
  have h_dLRv : |fderiv ℝ LRv z u| ≤ 2 * (d : ℝ) * (2 / δ) ^ 4 :=
    abs_fderiv_LRv_basis_le hδpos hδle hz h1 h2 hu hv
  -- Combine all 4 terms!
  have hC1 : |Cpq hp hq z| ≤ 1 := by
    unfold Cpq; rw [abs_div, abs_of_pos hRpos, div_le_one hRpos]; exact abs_Xpq_le_Rpq hp hq z
  have hdC : |fderiv ℝ (Cpq hp hq) z u| ≤ 5 * (d : ℝ) * (2 / δ) ^ d := by
    rw [hd_cast]; exact abs_fderiv_Cpq_basis_le hδpos hδle hd2 hz h1 h2 hu
  have hpow_le : ∀ k ≤ d + 4, (2 / δ) ^ k ≤ (2 / δ) ^ (d + 4) := fun k hk =>
    pow_le_pow_right₀ h2d_ge1 hk
  have hd_ge1 : (1 : ℝ) ≤ (d : ℝ) := by exact_mod_cast (by omega : 1 ≤ d)
  have hT1 : |1 / Rpq hp hq z * fderiv ℝ dXv z u| ≤ (d : ℝ) ^ 2 * (2 / δ) ^ (d + 4) := by
    rw [abs_mul, abs_of_pos (by positivity : 0 < 1 / Rpq hp hq z)]
    calc 1 / Rpq hp hq z * |fderiv ℝ dXv z u|
        ≤ (2 / δ) ^ d * (d : ℝ) ^ 2 := mul_le_mul hinvR h_d2X (abs_nonneg _) (by positivity)
      _ ≤ (2 / δ) ^ (d + 4) * (d : ℝ) ^ 2 :=
          mul_le_mul_of_nonneg_right (hpow_le d (by omega)) (sq_nonneg _)
      _ = (d : ℝ) ^ 2 * (2 / δ) ^ (d + 4) := mul_comm _ _
  have hT2 : |dXv z / (Rpq hp hq z) ^ 2 * fderiv ℝ (Rpq hp hq) z u| ≤
      (d : ℝ) ^ 2 * (2 / δ) ^ (d + 4) := by
    have hrew : dXv z / (Rpq hp hq z) ^ 2 * fderiv ℝ (Rpq hp hq) z u =
        (1 / Rpq hp hq z) * dXv z * (fderiv ℝ (Rpq hp hq) z u / Rpq hp hq z) := by
      field_simp [hRpos.ne']
    rw [hrew, abs_mul, abs_mul, abs_of_pos (by positivity : 0 < 1 / Rpq hp hq z)]
    have h12 : 1 / Rpq hp hq z * |dXv z| ≤ (2 / δ) ^ d * (d : ℝ) :=
      mul_le_mul hinvR h_dX (abs_nonneg _) (by positivity)
    calc 1 / Rpq hp hq z * |dXv z| * |fderiv ℝ (Rpq hp hq) z u / Rpq hp hq z|
        ≤ ((2 / δ) ^ d * (d : ℝ)) * ((d : ℝ) * (2 / δ) ^ 2) :=
          mul_le_mul h12 h_LRu (abs_nonneg _) (by positivity)
      _ = (d : ℝ) ^ 2 * (2 / δ) ^ (d + 2) := by rw [pow_add]; ring
      _ ≤ (d : ℝ) ^ 2 * (2 / δ) ^ (d + 4) :=
          mul_le_mul_of_nonneg_left (hpow_le (d + 2) (by omega)) (sq_nonneg _)
  have hT3 : |Cpq hp hq z * fderiv ℝ LRv z u| ≤ 2 * (d : ℝ) ^ 2 * (2 / δ) ^ (d + 4) := by
    rw [abs_mul]
    calc |Cpq hp hq z| * |fderiv ℝ LRv z u|
        ≤ 1 * (2 * (d : ℝ) * (2 / δ) ^ 4) := mul_le_mul hC1 h_dLRv (abs_nonneg _) zero_le_one
      _ ≤ 2 * (d : ℝ) ^ 2 * (2 / δ) ^ 4 := by
          have hd_sq : (d : ℝ) ≤ (d : ℝ) ^ 2 := by nlinarith
          have hpow4 : (0 : ℝ) ≤ (2 / δ) ^ 4 := by positivity
          have := mul_le_mul_of_nonneg_right hd_sq hpow4
          linarith
      _ ≤ 2 * (d : ℝ) ^ 2 * (2 / δ) ^ (d + 4) :=
          mul_le_mul_of_nonneg_left (hpow_le 4 (by omega)) (by positivity)
  have hT4 : |LRv z * fderiv ℝ (Cpq hp hq) z u| ≤ 5 * (d : ℝ) ^ 2 * (2 / δ) ^ (d + 4) := by
    rw [abs_mul]
    calc |LRv z| * |fderiv ℝ (Cpq hp hq) z u|
        ≤ ((d : ℝ) * (2 / δ) ^ 2) * (5 * (d : ℝ) * (2 / δ) ^ d) :=
          mul_le_mul h_LRv hdC (abs_nonneg _) (by positivity)
      _ = 5 * (d : ℝ) ^ 2 * (2 / δ) ^ (d + 2) := by rw [pow_add]; ring
      _ ≤ 5 * (d : ℝ) ^ 2 * (2 / δ) ^ (d + 4) :=
          mul_le_mul_of_nonneg_left (hpow_le (d + 2) (by omega)) (by positivity)
  have hA1 := abs_sub (1 / Rpq hp hq z * fderiv ℝ dXv z u -
      dXv z / (Rpq hp hq z) ^ 2 * fderiv ℝ (Rpq hp hq) z u)
      (Cpq hp hq z * fderiv ℝ LRv z u + LRv z * fderiv ℝ (Cpq hp hq) z u)
  have hA2 := abs_sub (1 / Rpq hp hq z * fderiv ℝ dXv z u)
      (dXv z / (Rpq hp hq z) ^ 2 * fderiv ℝ (Rpq hp hq) z u)
  have hA3 := abs_add_le (Cpq hp hq z * fderiv ℝ LRv z u)
      (LRv z * fderiv ℝ (Cpq hp hq) z u)
  have hfinal_nonneg : 0 ≤ (d : ℝ) ^ 2 * (2 / δ) ^ (d + 4) := by positivity
  rw [← hd_cast]
  linarith

/-! ## Section 4: Inductive Super-Liouville Parameter Sequence and Nonresonance -/

noncomputable def deltaSeq (n : ℕ) : ℝ := 1 / (8 * ((n : ℝ) + 2))

lemma deltaSeq_pos (n : ℕ) : 0 < deltaSeq n := by unfold deltaSeq; positivity

lemma deltaSeq_le (n : ℕ) : deltaSeq n ≤ 1 / 16 := by
  unfold deltaSeq
  rw [div_le_div_iff₀ (by positivity) (by norm_num)]
  linarith [Nat.cast_nonneg (α := ℝ) n]

noncomputable def KCVal (n : ℕ) (d : ℕ) : ℝ :=
  100 * (d : ℝ) ^ 2 * (2 / deltaSeq n) ^ (d + 4)

lemma KCVal_ge_100 {n d : ℕ} (hd : 1 ≤ d) : 100 ≤ KCVal n d := by
  unfold KCVal
  have hd1 : (1 : ℝ) ≤ (d : ℝ) := by exact_mod_cast hd
  have h2d : (1 : ℝ) ≤ 2 / deltaSeq n := by
    rw [le_div_iff₀ (deltaSeq_pos n)]; linarith [deltaSeq_le n]
  have hpow : (1 : ℝ) ≤ (2 / deltaSeq n) ^ (d + 4) := one_le_pow₀ h2d
  nlinarith

noncomputable def paramStep : ℕ → ℕ × ℕ × ℝ
  | 0 => (3, 4, 1 / 200)
  | n + 1 =>
      let st := paramStep n
      let hp := st.1
      let hq := st.2.1
      let B := st.2.2
      let d := 2 * hp + 2 * hq
      let a := B / (4 : ℝ) ^ d
      let M := a * (deltaSeq n / 2) ^ d
      let K := KCVal n d
      let m := max (4 * hq ^ 2)
        (max (Nat.ceil (2048 * K / M) + 1) (Nat.ceil (8 / (deltaSeq n) ^ 2) + 1))
      let B' := min (B / 2) (M / (256 * K))
      (hp * m - 1, hq * m, B')

noncomputable def hpSeq (n : ℕ) : ℕ := (paramStep n).1
noncomputable def hqSeq (n : ℕ) : ℕ := (paramStep n).2.1
noncomputable def BSeq (n : ℕ) : ℝ := (paramStep n).2.2
noncomputable def degSeq (n : ℕ) : ℕ := 2 * hpSeq n + 2 * hqSeq n
noncomputable def aSeq (n : ℕ) : ℝ := BSeq n / (4 : ℝ) ^ (degSeq n)
noncomputable def KCSeq (n : ℕ) : ℝ := KCVal n (degSeq n)
noncomputable def MSeq (n : ℕ) : ℝ := aSeq n * (deltaSeq n / 2) ^ (degSeq n)
noncomputable def mSeq (n : ℕ) : ℕ :=
  max (4 * (hqSeq n) ^ 2)
    (max (Nat.ceil (2048 * KCSeq n / MSeq n) + 1) (Nat.ceil (8 / (deltaSeq n) ^ 2) + 1))

lemma hpSeq_zero : hpSeq 0 = 3 := rfl
lemma hqSeq_zero : hqSeq 0 = 4 := rfl
lemma BSeq_zero : BSeq 0 = 1 / 200 := rfl
lemma hpSeq_succ (n : ℕ) : hpSeq (n + 1) = hpSeq n * mSeq n - 1 := rfl
lemma hqSeq_succ (n : ℕ) : hqSeq (n + 1) = hqSeq n * mSeq n := rfl
lemma BSeq_succ (n : ℕ) : BSeq (n + 1) = min (BSeq n / 2) (MSeq n / (256 * KCSeq n)) := rfl

lemma param_basic (n : ℕ) :
    3 ≤ hpSeq n ∧ 4 ≤ hqSeq n ∧ 0 < BSeq n ∧ BSeq n ≤ 1 / 200 := by
  induction n with
  | zero =>
    rw [hpSeq_zero, hqSeq_zero, BSeq_zero]
    norm_num
  | succ k ih =>
    rcases ih with ⟨hhp, hhq, hBpos, hBle⟩
    have hm64 : 64 ≤ mSeq k := by
      have h1 : 4 * (hqSeq k) ^ 2 ≤ mSeq k := le_max_left _ _
      nlinarith
    have hMpos : 0 < MSeq k := by
      unfold MSeq aSeq
      have := deltaSeq_pos k
      positivity
    have hKpos : 0 < KCSeq k := by
      unfold KCSeq
      have : 1 ≤ degSeq k := by unfold degSeq; omega
      linarith [KCVal_ge_100 (n := k) this]
    refine ⟨?_, ?_, ?_, ?_⟩
    · rw [hpSeq_succ]
      have hmul : 3 * 64 ≤ hpSeq k * mSeq k := Nat.mul_le_mul hhp hm64
      omega
    · rw [hqSeq_succ]
      have hmul : 4 * 64 ≤ hqSeq k * mSeq k := Nat.mul_le_mul hhq hm64
      omega
    · rw [BSeq_succ]; exact lt_min (by positivity) (by positivity)
    · rw [BSeq_succ]; exact (min_le_left _ _).trans (by linarith)

lemma hpSeq_ge (n : ℕ) : 3 ≤ hpSeq n := (param_basic n).1
lemma hqSeq_ge (n : ℕ) : 4 ≤ hqSeq n := (param_basic n).2.1
lemma BSeq_pos (n : ℕ) : 0 < BSeq n := (param_basic n).2.2.1
lemma BSeq_le (n : ℕ) : BSeq n ≤ 1 / 200 := (param_basic n).2.2.2
lemma degSeq_ge (n : ℕ) : 14 ≤ degSeq n := by
  unfold degSeq; have := hpSeq_ge n; have := hqSeq_ge n; omega
lemma aSeq_pos (n : ℕ) : 0 < aSeq n := by
  unfold aSeq; exact div_pos (BSeq_pos n) (by positivity)
lemma MSeq_pos (n : ℕ) : 0 < MSeq n := by
  unfold MSeq; exact mul_pos (aSeq_pos n) (pow_pos (by linarith [deltaSeq_pos n]) _)
lemma KCSeq_ge_100 (n : ℕ) : 100 ≤ KCSeq n :=
  KCVal_ge_100 (by have := degSeq_ge n; omega)
lemma mSeq_ge_four_hq_sq (n : ℕ) : 4 * (hqSeq n) ^ 2 ≤ mSeq n := le_max_left _ _
lemma mSeq_ge_64 (n : ℕ) : 64 ≤ mSeq n := by
  have := mSeq_ge_four_hq_sq n; have := hqSeq_ge n; nlinarith

lemma degSeq_strictMono : StrictMono degSeq := by
  refine strictMono_nat_of_lt_succ fun n => ?_
  unfold degSeq
  rw [hpSeq_succ, hqSeq_succ]
  have h1 := hpSeq_ge n
  have h2 := hqSeq_ge n
  have h3 := mSeq_ge_64 n
  have hm1 : hpSeq n * 64 ≤ hpSeq n * mSeq n := Nat.mul_le_mul_left _ h3
  have hm2 : hqSeq n * 64 ≤ hqSeq n * mSeq n := Nat.mul_le_mul_left _ h3
  omega

lemma BSeq_le_half_pow (n k : ℕ) : BSeq (n + k) ≤ BSeq n / (2 : ℝ) ^ k := by
  induction k with
  | zero => simp
  | succ j ih =>
    rw [show n + (j + 1) = (n + j) + 1 by omega, BSeq_succ]
    calc min (BSeq (n + j) / 2) (MSeq (n + j) / (256 * KCSeq (n + j)))
        ≤ BSeq (n + j) / 2 := min_le_left _ _
      _ ≤ (BSeq n / (2 : ℝ) ^ j) / 2 := by gcongr
      _ = BSeq n / (2 : ℝ) ^ (j + 1) := by rw [pow_succ]; ring

lemma summable_BSeq : Summable BSeq := by
  have hgeom : Summable (fun k : ℕ => (1 / 200 : ℝ) * (1 / 2 : ℝ) ^ k) :=
    (summable_geometric_of_lt_one (by norm_num) (by norm_num)).mul_left _
  refine Summable.of_nonneg_of_le (fun k => (BSeq_pos k).le) (fun k => ?_) hgeom
  have hb := BSeq_le_half_pow 0 k
  simp only [zero_add, BSeq_zero] at hb
  calc BSeq k ≤ (1 / 200 : ℝ) / (2 : ℝ) ^ k := hb
    _ = (1 / 200 : ℝ) * (1 / 2 : ℝ) ^ k := by rw [one_div_pow]; ring

lemma tsum_BSeq_le : (∑' k, BSeq k) ≤ 1 / 100 := by
  have hgeom : Summable (fun k : ℕ => (1 / 200 : ℝ) * (1 / 2 : ℝ) ^ k) :=
    (summable_geometric_of_lt_one (by norm_num) (by norm_num)).mul_left _
  have hle : (∑' k, BSeq k) ≤ ∑' k, (1 / 200 : ℝ) * (1 / 2 : ℝ) ^ k := by
    refine summable_BSeq.tsum_le_tsum (fun k => ?_) hgeom
    have hb := BSeq_le_half_pow 0 k
    simp only [zero_add, BSeq_zero] at hb
    calc BSeq k ≤ (1 / 200 : ℝ) / (2 : ℝ) ^ k := hb
      _ = (1 / 200 : ℝ) * (1 / 2 : ℝ) ^ k := by rw [one_div_pow]; ring
  rw [tsum_mul_left, tsum_geometric_of_lt_one (by norm_num) (by norm_num)] at hle
  linarith

lemma tsum_BSeq_tail_le (n : ℕ) : (∑' k, BSeq (n + 1 + k)) ≤ 2 * BSeq (n + 1) := by
  have hsum_tail : Summable (fun k => BSeq (n + 1 + k)) := by
    have := (summable_nat_add_iff (n + 1)).mpr summable_BSeq
    convert this using 1; ext k; congr 1; omega
  have hgeom : Summable (fun k : ℕ => BSeq (n + 1) * (1 / 2 : ℝ) ^ k) :=
    (summable_geometric_of_lt_one (by norm_num) (by norm_num)).mul_left _
  have hle : (∑' k, BSeq (n + 1 + k)) ≤ ∑' k, BSeq (n + 1) * (1 / 2 : ℝ) ^ k := by
    refine hsum_tail.tsum_le_tsum (fun k => ?_) hgeom
    calc BSeq (n + 1 + k) ≤ BSeq (n + 1) / (2 : ℝ) ^ k := BSeq_le_half_pow (n + 1) k
      _ = BSeq (n + 1) * (1 / 2 : ℝ) ^ k := by rw [one_div_pow]; ring
  rw [tsum_mul_left, tsum_geometric_of_lt_one (by norm_num) (by norm_num)] at hle
  linarith

lemma inv_hqSeq_le_half_pow (n k : ℕ) :
    (1 : ℝ) / (hqSeq (n + k) : ℝ) ≤ (1 / (hqSeq n : ℝ)) * (1 / 2 : ℝ) ^ k := by
  induction k with
  | zero => simp
  | succ j ih =>
    rw [show n + (j + 1) = (n + j) + 1 by omega, hqSeq_succ]
    have hqpos : (0 : ℝ) < (hqSeq (n + j) : ℝ) := by exact_mod_cast (by have := hqSeq_ge (n + j); omega : 0 < hqSeq (n + j))
    have hm2 : (2 : ℝ) ≤ (mSeq (n + j) : ℝ) := by exact_mod_cast (by have := mSeq_ge_64 (n + j); omega : 2 ≤ mSeq (n + j))
    push_cast
    calc (1 : ℝ) / ((hqSeq (n + j) : ℝ) * (mSeq (n + j) : ℝ))
        ≤ (1 : ℝ) / ((hqSeq (n + j) : ℝ) * 2) := by gcongr
      _ = ((1 : ℝ) / (hqSeq (n + j) : ℝ)) * (1 / 2) := by ring
      _ ≤ ((1 / (hqSeq n : ℝ)) * (1 / 2 : ℝ) ^ j) * (1 / 2) := by gcongr
      _ = (1 / (hqSeq n : ℝ)) * (1 / 2 : ℝ) ^ (j + 1) := by rw [pow_succ]; ring

lemma summable_inv_hqSeq : Summable (fun k : ℕ => (1 : ℝ) / (hqSeq (k + 1) : ℝ)) := by
  have hgeom : Summable (fun k : ℕ => (1 / (hqSeq 1 : ℝ)) * (1 / 2 : ℝ) ^ k) :=
    (summable_geometric_of_lt_one (by norm_num) (by norm_num)).mul_left _
  refine Summable.of_nonneg_of_le (fun k => by positivity) (fun k => ?_) hgeom
  have := inv_hqSeq_le_half_pow 1 k
  rwa [show 1 + k = k + 1 by omega] at this

lemma ratio_sub_succ (n : ℕ) :
    (hpSeq n : ℝ) / (hqSeq n : ℝ) - (hpSeq (n + 1) : ℝ) / (hqSeq (n + 1) : ℝ) =
      1 / (hqSeq (n + 1) : ℝ) := by
  rw [hpSeq_succ, hqSeq_succ]
  have h1 : 1 ≤ hpSeq n * mSeq n := by
    have := hpSeq_ge n; have := mSeq_ge_64 n; nlinarith
  have hqne : (hqSeq n : ℝ) ≠ 0 := by exact_mod_cast (by have := hqSeq_ge n; omega : hqSeq n ≠ 0)
  have hmne : (mSeq n : ℝ) ≠ 0 := by exact_mod_cast (by have := mSeq_ge_64 n; omega : mSeq n ≠ 0)
  rw [Nat.cast_sub h1, Nat.cast_mul, Nat.cast_mul, Nat.cast_one]
  field_simp [hqne, hmne]
  ring

lemma ratio_strictAnti : StrictAnti (fun n => (hpSeq n : ℝ) / (hqSeq n : ℝ)) := by
  refine strictAnti_nat_of_succ_lt fun n => ?_
  have hsub := ratio_sub_succ n
  have hpos : (0 : ℝ) < 1 / (hqSeq (n + 1) : ℝ) := by
    have : 0 < hqSeq (n + 1) := by have := hqSeq_ge (n + 1); omega
    positivity
  linarith

/-- The super-Liouville irrational frequency `α = lim p_n / q_n`. -/
noncomputable def alpha : ℝ :=
  (3 : ℝ) / 4 - ∑' k : ℕ, (1 : ℝ) / (hqSeq (k + 1) : ℝ)

noncomputable def ESeq (n : ℕ) : ℝ :=
  (hpSeq n : ℝ) / (hqSeq n : ℝ) - alpha

lemma ESeq_eq_tsum (n : ℕ) :
    ESeq n = ∑' k : ℕ, (1 : ℝ) / (hqSeq (n + 1 + k) : ℝ) := by
  have htele : (hpSeq n : ℝ) / (hqSeq n : ℝ) =
      (3 : ℝ) / 4 - ∑ k ∈ Finset.range n, (1 : ℝ) / (hqSeq (k + 1) : ℝ) := by
    induction n with
    | zero => simp [hpSeq_zero, hqSeq_zero]
    | succ j ih =>
      rw [Finset.sum_range_succ]
      have := ratio_sub_succ j
      linarith
  unfold ESeq alpha
  rw [htele]
  have hsplit := summable_inv_hqSeq.sum_add_tsum_nat_add n
  have hshift : (∑' k, (1 : ℝ) / (hqSeq (k + n + 1) : ℝ)) =
      ∑' k, (1 : ℝ) / (hqSeq (n + 1 + k) : ℝ) := by
    congr 1; ext k; congr 3; omega
  linarith

lemma ESeq_gt (n : ℕ) : (1 : ℝ) / (hqSeq (n + 1) : ℝ) < ESeq n := by
  rw [ESeq_eq_tsum]
  have hsum : Summable (fun k => (1 : ℝ) / (hqSeq (n + 1 + k) : ℝ)) := by
    have := (summable_nat_add_iff n).mpr summable_inv_hqSeq
    convert this using 1; ext k; congr 3; omega
  rw [hsum.tsum_eq_zero_add]
  simp only [add_zero]
  have hsum2 : Summable (fun k => (1 : ℝ) / (hqSeq (n + 1 + (k + 1)) : ℝ)) :=
    (summable_nat_add_iff 1).mpr hsum
  have hpos : (0 : ℝ) < (1 : ℝ) / (hqSeq (n + 1 + (0 + 1)) : ℝ) := by
    have : 0 < hqSeq (n + 1 + 1) := by have := hqSeq_ge (n + 1 + 1); omega
    positivity
  have hle : (1 : ℝ) / (hqSeq (n + 1 + (0 + 1)) : ℝ) ≤ ∑' k, (1 : ℝ) / (hqSeq (n + 1 + (k + 1)) : ℝ) :=
    hsum2.le_tsum 0 (fun k _ => by positivity)
  linarith

lemma ESeq_lt (n : ℕ) : ESeq n < (2 : ℝ) / (hqSeq (n + 1) : ℝ) := by
  rw [ESeq_eq_tsum]
  have hsum : Summable (fun k => (1 : ℝ) / (hqSeq (n + 1 + k) : ℝ)) := by
    have := (summable_nat_add_iff n).mpr summable_inv_hqSeq
    convert this using 1; ext k; congr 3; omega
  have hgeom : Summable (fun k : ℕ => (1 / (hqSeq (n + 1) : ℝ)) * (1 / 2 : ℝ) ^ k) :=
    (summable_geometric_of_lt_one (by norm_num) (by norm_num)).mul_left _
  have hstrict : (1 : ℝ) / (hqSeq (n + 1 + 1) : ℝ) < (1 / (hqSeq (n + 1) : ℝ)) * (1 / 2 : ℝ) ^ 1 := by
    rw [pow_one, hqSeq_succ]
    have hqpos : (0 : ℝ) < (hqSeq (n + 1) : ℝ) := by
      exact_mod_cast (by have := hqSeq_ge (n + 1); omega : 0 < hqSeq (n + 1))
    have hm2 : (2 : ℝ) < (mSeq (n + 1) : ℝ) := by
      exact_mod_cast (by have := mSeq_ge_64 (n + 1); omega : 2 < mSeq (n + 1))
    push_cast
    rw [one_div_mul_one_div, one_div_lt_one_div (by positivity) (by positivity)]
    nlinarith
  have hlt := hsum.tsum_lt_tsum (i := 1) (fun k => inv_hqSeq_le_half_pow (n + 1) k) hstrict hgeom
  rw [tsum_mul_left, tsum_geometric_of_lt_one (by norm_num) (by norm_num)] at hlt
  have hrhs : (1 / (hqSeq (n + 1) : ℝ)) * (1 - (1 / 2 : ℝ))⁻¹ = 2 / (hqSeq (n + 1) : ℝ) := by ring
  linarith

lemma ESeq_pos (n : ℕ) : 0 < ESeq n := by
  have hq : (0 : ℝ) < (hqSeq (n + 1) : ℝ) := by
    exact_mod_cast (by have := hqSeq_ge (n + 1); omega : 0 < hqSeq (n + 1))
  exact lt_trans (by positivity) (ESeq_gt n)

lemma alpha_gt_half : (1 / 2 : ℝ) < alpha := by
  have h0 : ESeq 0 = (3 : ℝ) / 4 - alpha := by
    unfold ESeq; rw [hpSeq_zero, hqSeq_zero]; norm_num
  have hlt := ESeq_lt 0
  have hq1 : (64 : ℝ) ≤ (hqSeq 1 : ℝ) := by
    rw [hqSeq_succ, hqSeq_zero]
    have hm0 := mSeq_ge_64 0
    exact_mod_cast (by nlinarith : 64 ≤ 4 * mSeq 0)
  have h2 : (2 : ℝ) / (hqSeq 1 : ℝ) ≤ 2 / 64 := by gcongr
  linarith

lemma alpha_lt_three_fourths : alpha < (3 / 4 : ℝ) := by
  have h0 : ESeq 0 = (3 : ℝ) / 4 - alpha := by
    unfold ESeq; rw [hpSeq_zero, hqSeq_zero]; norm_num
  linarith [ESeq_pos 0]

lemma ratio_gt_half (n : ℕ) : (1 / 2 : ℝ) < (hpSeq n : ℝ) / (hqSeq n : ℝ) := by
  have := ESeq_pos n; unfold ESeq at this; linarith [alpha_gt_half]

lemma ratio_le_three_fourths (n : ℕ) : (hpSeq n : ℝ) / (hqSeq n : ℝ) ≤ 3 / 4 := by
  rcases Nat.eq_zero_or_pos n with rfl | hn
  · rw [hpSeq_zero, hqSeq_zero]; norm_num
  · have := ratio_strictAnti hn
    have h0 : (hpSeq 0 : ℝ) / (hqSeq 0 : ℝ) = 3 / 4 := by rw [hpSeq_zero, hqSeq_zero]; norm_num
    linarith

lemma hqSeq_strictMono : StrictMono hqSeq := by
  refine strictMono_nat_of_lt_succ fun n => ?_
  rw [hqSeq_succ]
  have h1 := hqSeq_ge n; have h2 := mSeq_ge_64 n; nlinarith

lemma irrational_alpha : Irrational alpha := by
  rw [irrational_iff_ne_rational]
  intro a b hb0 heq
  set B : ℕ := b.natAbs
  have hBpos : 0 < B := Int.natAbs_pos.mpr hb0
  have hqn_ge : B < hqSeq B := by
    have hinc : ∀ k, k + 4 ≤ hqSeq k := by
      intro k; induction k with
      | zero => rw [hqSeq_zero]
      | succ j ih =>
        rw [hqSeq_succ]; have := mSeq_ge_64 j; nlinarith
    have := hinc B; omega
  have hm_gt : 2 * B < mSeq B := by
    have h1 := mSeq_ge_four_hq_sq B
    nlinarith
  have hEpos := ESeq_pos B
  have hElt := ESeq_lt B
  rw [hqSeq_succ] at hElt
  unfold ESeq at hEpos hElt
  rw [heq] at hEpos hElt
  have hB_posR : (0 : ℝ) < (B : ℝ) := by exact_mod_cast hBpos
  have hq_posR : (0 : ℝ) < (hqSeq B : ℝ) := by
    exact_mod_cast (by have := hqSeq_ge B; omega : 0 < hqSeq B)
  have hprod_pos : (0 : ℝ) < (B : ℝ) * (hqSeq B : ℝ) * ((hpSeq B : ℝ) / (hqSeq B : ℝ) - (a : ℝ) / (b : ℝ)) :=
    mul_pos (mul_pos hB_posR hq_posR) hEpos
  have hprod_lt : (B : ℝ) * (hqSeq B : ℝ) * ((hpSeq B : ℝ) / (hqSeq B : ℝ) - (a : ℝ) / (b : ℝ)) < 1 := by
    have hm_posR : (0 : ℝ) < (mSeq B : ℝ) := by
      exact_mod_cast (by have := mSeq_ge_64 B; omega : 0 < mSeq B)
    have h2B : (2 : ℝ) * (B : ℝ) < (mSeq B : ℝ) := by exact_mod_cast hm_gt
    have h1 : (B : ℝ) * (hqSeq B : ℝ) * ((hpSeq B : ℝ) / (hqSeq B : ℝ) - (a : ℝ) / (b : ℝ)) <
        (B : ℝ) * (hqSeq B : ℝ) * (2 / ((hqSeq B : ℝ) * (mSeq B : ℝ))) := by
      have hlt' : (hpSeq B : ℝ) / (hqSeq B : ℝ) - (a : ℝ) / (b : ℝ) <
          2 / ((hqSeq B : ℝ) * (mSeq B : ℝ)) := by simpa [Nat.cast_mul] using hElt
      exact mul_lt_mul_of_pos_left hlt' (mul_pos hB_posR hq_posR)
    have h2 : (B : ℝ) * (hqSeq B : ℝ) * (2 / ((hqSeq B : ℝ) * (mSeq B : ℝ))) =
        (2 * (B : ℝ)) / (mSeq B : ℝ) := by field_simp [hq_posR.ne', hm_posR.ne']
    rw [h2] at h1
    have h3 : (2 * (B : ℝ)) / (mSeq B : ℝ) < 1 := (div_lt_one hm_posR).mpr h2B
    linarith
  let sgn : ℤ := if 0 < b then 1 else -1
  have hB_eq : (B : ℤ) = sgn * b := by
    dsimp only [sgn, B]
    split_ifs with hb
    · rw [one_mul, Int.natAbs_of_nonneg hb.le]
    · push Not at hb
      have hlt : b < 0 := lt_of_le_of_ne hb hb0
      rw [neg_one_mul, Int.ofNat_natAbs_of_nonpos hlt.le]
  let Nint : ℤ := (B : ℤ) * (hpSeq B : ℤ) - sgn * a * (hqSeq B : ℤ)
  have hN_eq : (Nint : ℝ) =
      (B : ℝ) * (hqSeq B : ℝ) * ((hpSeq B : ℝ) / (hqSeq B : ℝ) - (a : ℝ) / (b : ℝ)) := by
    have hbR : (b : ℝ) ≠ 0 := Int.cast_ne_zero.mpr hb0
    have hBR : (B : ℝ) = (sgn : ℝ) * (b : ℝ) := by exact_mod_cast hB_eq
    dsimp only [Nint]
    push_cast
    rw [hBR]
    field_simp [hq_posR.ne', hbR]
  rw [← hN_eq] at hprod_pos hprod_lt
  have hN1 : (0 : ℤ) < Nint := by exact_mod_cast hprod_pos
  have hN2 : Nint < (1 : ℤ) := by exact_mod_cast hprod_lt
  omega

lemma nonresonant_omega : Nonresonant ![1, -alpha] := by
  intro k hk hsum
  simp only [Fin.sum_univ_two, Matrix.cons_val_zero, Matrix.cons_val_one,
    mul_one, mul_neg] at hsum
  by_cases hk1 : k 1 = 0
  · rw [hk1, Int.cast_zero, zero_mul, neg_zero, add_zero] at hsum
    have hk0 : k 0 = 0 := Int.cast_eq_zero.mp hsum
    apply hk
    ext i; fin_cases i
    · exact hk0
    · exact hk1
  · have hk1R : (k 1 : ℝ) ≠ 0 := Int.cast_ne_zero.mpr hk1
    have hα : alpha = (k 0 : ℝ) / (k 1 : ℝ) := by
      rw [eq_div_iff hk1R]; linarith
    exact irrational_alpha.ne_rational (k 0) (k 1) hα

/-- Lower bound on nonresonant denominators `Ω_{k, n}` for `k < n`. -/
noncomputable def Omega (k n : ℕ) : ℝ :=
  (2 * hpSeq k : ℝ) - ((hpSeq n : ℝ) / (hqSeq n : ℝ)) * (2 * hqSeq k : ℝ)

lemma Omega_ge {k n : ℕ} (hkn : k < n) : (2 : ℝ) / (hqSeq n : ℝ) ≤ Omega k n := by
  unfold Omega
  have hlt : (hpSeq n : ℝ) / (hqSeq n : ℝ) < (hpSeq k : ℝ) / (hqSeq k : ℝ) := ratio_strictAnti hkn
  have hqk_pos : (0 : ℝ) < (hqSeq k : ℝ) := by
    exact_mod_cast (by have := hqSeq_ge k; omega : 0 < hqSeq k)
  have hqn_pos : (0 : ℝ) < (hqSeq n : ℝ) := by
    exact_mod_cast (by have := hqSeq_ge n; omega : 0 < hqSeq n)
  have hcrossR : (hpSeq n : ℝ) * (hqSeq k : ℝ) < (hpSeq k : ℝ) * (hqSeq n : ℝ) := by
    have := (div_lt_div_iff₀ hqn_pos hqk_pos).mp hlt
    linarith
  have hcrossN : hpSeq n * hqSeq k < hpSeq k * hqSeq n := by exact_mod_cast hcrossR
  have hge1 : (1 : ℝ) ≤ (hpSeq k : ℝ) * (hqSeq n : ℝ) - (hpSeq n : ℝ) * (hqSeq k : ℝ) := by
    have hnat : hpSeq n * hqSeq k + 1 ≤ hpSeq k * hqSeq n := hcrossN
    have hR : (hpSeq n : ℝ) * (hqSeq k : ℝ) + 1 ≤ (hpSeq k : ℝ) * (hqSeq n : ℝ) := by
      exact_mod_cast hnat
    linarith
  have heq : (2 * (hpSeq k : ℝ)) - ((hpSeq n : ℝ) / (hqSeq n : ℝ)) * (2 * (hqSeq k : ℝ)) =
      2 * ((hpSeq k : ℝ) * (hqSeq n : ℝ) - (hpSeq n : ℝ) * (hqSeq k : ℝ)) / (hqSeq n : ℝ) := by
    field_simp [hqn_pos.ne']
  rw [heq]
  exact div_le_div_of_nonneg_right (by linarith) hqn_pos.le

lemma Omega_pos {k n : ℕ} (hkn : k < n) : 0 < Omega k n := by
  have hq : 0 < hqSeq n := by have := hqSeq_ge n; omega
  exact lt_of_lt_of_le (by positivity) (Omega_ge hkn)

/-! ## Section 5: The Real-Analytic Perturbation `P` and Hamiltonian `H` -/

noncomputable def monomialMLM (p q : ℕ) :
    ContinuousMultilinearMap ℝ (fun _ : Fin (p + q) => PhaseSpace) ℝ :=
  Complex.reCLM.compContinuousMultilinearMap
    ((ContinuousMultilinearMap.mkPiAlgebraFin ℝ (p + q) ℂ).compContinuousLinearMap
      (fun i : Fin (p + q) => if i.1 < p then z1CLM else z2CLM))

lemma monomialMLM_diag (p q : ℕ) (z : PhaseSpace) :
    monomialMLM p q (fun _ => z) = Xpq p q z := by
  unfold monomialMLM Xpq Upq
  simp only [ContinuousLinearMap.compContinuousMultilinearMap_coe, Function.comp_apply,
    ContinuousMultilinearMap.compContinuousLinearMap_apply,
    ContinuousMultilinearMap.mkPiAlgebraFin_apply, Complex.reCLM_apply]
  congr 1
  rw [List.prod_ofFn]
  rw [Fin.prod_univ_add]
  congr 1
  · simp
  · simp

lemma norm_monomialMLM_le {p q : ℕ} (hpq : 0 < p + q) :
    ‖monomialMLM p q‖ ≤ (2 : ℝ) ^ (p + q) := by
  unfold monomialMLM
  have hprod : ∏ i : Fin (p + q), ‖if i.1 < p then z1CLM else z2CLM‖ ≤
      ∏ _i : Fin (p + q), (2 : ℝ) := by
    gcongr with i _
    split_ifs
    · exact norm_z1CLM_op_le
    · exact norm_z2CLM_op_le
  have hmk : ‖ContinuousMultilinearMap.mkPiAlgebraFin ℝ (p + q) ℂ‖ ≤ 1 :=
    ContinuousMultilinearMap.norm_mkPiAlgebraFin_le_of_pos hpq
  have hcomp := ContinuousMultilinearMap.norm_compContinuousLinearMap_le
    (ContinuousMultilinearMap.mkPiAlgebraFin ℝ (p + q) ℂ)
    (fun i : Fin (p + q) => if i.1 < p then z1CLM else z2CLM)
  have hre : ‖Complex.reCLM‖ ≤ 1 := Complex.reCLM_norm.le
  calc ‖Complex.reCLM.compContinuousMultilinearMap
        ((ContinuousMultilinearMap.mkPiAlgebraFin ℝ (p + q) ℂ).compContinuousLinearMap
          (fun i : Fin (p + q) => if i.1 < p then z1CLM else z2CLM))‖
      ≤ ‖Complex.reCLM‖ *
        ‖(ContinuousMultilinearMap.mkPiAlgebraFin ℝ (p + q) ℂ).compContinuousLinearMap
          (fun i : Fin (p + q) => if i.1 < p then z1CLM else z2CLM)‖ :=
        Complex.reCLM.norm_compContinuousMultilinearMap_le _
    _ ≤ 1 * (1 * ∏ _i : Fin (p + q), (2 : ℝ)) := by
        refine mul_le_mul hre (hcomp.trans (mul_le_mul hmk hprod (Finset.prod_nonneg fun _ _ => norm_nonneg _) zero_le_one))
          (norm_nonneg _) zero_le_one
    _ = (2 : ℝ) ^ (p + q) := by simp

open Classical in
noncomputable def PSeries : FormalMultilinearSeries ℝ PhaseSpace ℝ := fun k =>
  if h : ∃ n : ℕ, degSeq n = k then
    let n := Classical.choose h
    let heq : 2 * hpSeq n + 2 * hqSeq n = k := Classical.choose_spec h
    aSeq n • (monomialMLM (2 * hpSeq n) (2 * hqSeq n)).domDomCongr (finCongr heq)
  else 0

lemma norm_PSeries_le (k : ℕ) : ‖PSeries k‖ ≤ 1 := by
  classical
  unfold PSeries
  split_ifs with h
  · set n := Classical.choose h
    rw [norm_smul, Real.norm_eq_abs, abs_of_pos (aSeq_pos n),
        ContinuousMultilinearMap.norm_domDomCongr]
    have hpos : 0 < 2 * hpSeq n + 2 * hqSeq n := by have := degSeq_ge n; unfold degSeq at this; omega
    have hm : ‖monomialMLM (2 * hpSeq n) (2 * hqSeq n)‖ ≤ (2 : ℝ) ^ (degSeq n) :=
      norm_monomialMLM_le hpos
    unfold aSeq
    have h24 : (2 : ℝ) ^ (degSeq n) ≤ (4 : ℝ) ^ (degSeq n) :=
      pow_le_pow_left₀ (by norm_num) (by norm_num) _
    have hBn := (BSeq_pos n).le
    calc BSeq n / (4 : ℝ) ^ (degSeq n) * ‖monomialMLM (2 * hpSeq n) (2 * hqSeq n)‖
        ≤ BSeq n / (4 : ℝ) ^ (degSeq n) * (2 : ℝ) ^ (degSeq n) := by gcongr
      _ ≤ BSeq n / (4 : ℝ) ^ (degSeq n) * (4 : ℝ) ^ (degSeq n) := by gcongr
      _ = BSeq n := by field_simp [show (4 : ℝ) ^ (degSeq n) ≠ 0 by positivity]
      _ ≤ 1 := by linarith [BSeq_le n]
  · simp

lemma one_le_PSeries_radius : (1 : ENNReal) ≤ PSeries.radius := by
  have h := PSeries.le_radius_of_bound (r := (1 : NNReal)) 1 (fun k => by
    simp only [NNReal.coe_one, one_pow, mul_one]; exact norm_PSeries_le k)
  simpa using h

noncomputable def P (z : PhaseSpace) : ℝ :=
  ∑' n : ℕ, aSeq n * Xpq (2 * hpSeq n) (2 * hqSeq n) z

lemma summable_P_terms {z : PhaseSpace} (hz : ‖z‖ ≤ 1 / 2) :
    Summable (fun n : ℕ => aSeq n * Xpq (2 * hpSeq n) (2 * hqSeq n) z) := by
  refine Summable.of_norm_bounded summable_BSeq fun n => ?_
  rw [Real.norm_eq_abs, abs_mul, abs_of_pos (aSeq_pos n)]
  have h1 := abs_Xpq_le_one (2 * hpSeq n) (2 * hqSeq n) hz
  have h4 : (1 : ℝ) ≤ (4 : ℝ) ^ (degSeq n) := one_le_pow₀ (by norm_num)
  have ha := (aSeq_pos n).le
  have hB := (BSeq_pos n).le
  calc aSeq n * |Xpq (2 * hpSeq n) (2 * hqSeq n) z|
      ≤ aSeq n * 1 := by gcongr
    _ = BSeq n / (4 : ℝ) ^ (degSeq n) := by unfold aSeq; ring
    _ ≤ BSeq n / 1 := by gcongr
    _ = BSeq n := div_one _

lemma PSeries_sum_eq_P {z : PhaseSpace} (_hz : ‖z‖ ≤ 1 / 2) : PSeries.sum z = P z := by
  classical
  unfold FormalMultilinearSeries.sum P
  have hbij : Function.Injective degSeq := degSeq_strictMono.injective
  refine tsum_eq_tsum_of_ne_zero_bij (fun n => degSeq n.1) ?_ ?_ ?_
  · rintro ⟨a, _⟩ ⟨b, _⟩ hab; exact Subtype.ext (hbij hab)
  · intro k hk
    simp only [Function.mem_support, ne_eq] at hk
    have hdef : PSeries k (fun _ => z) ≠ 0 := hk
    unfold PSeries at hdef
    split_ifs at hdef with hex
    · set n := Classical.choose hex
      have heq : degSeq n = k := Classical.choose_spec hex
      refine ⟨⟨n, ?_⟩, heq⟩
      simp only [Function.mem_support, ne_eq]
      intro hzero
      apply hdef
      simp only [smul_apply, ContinuousMultilinearMap.domDomCongr_apply, smul_eq_mul]
      have hdiag : monomialMLM (2 * hpSeq (Classical.choose hex)) (2 * hqSeq (Classical.choose hex)) (fun _ => z) =
          Xpq (2 * hpSeq (Classical.choose hex)) (2 * hqSeq (Classical.choose hex)) z := monomialMLM_diag _ _ z
      rw [hdiag]
      exact hzero
    · exact absurd (by simp) hdef
  · rintro ⟨n, _⟩
    have hex : ∃ m : ℕ, degSeq m = degSeq n := ⟨n, rfl⟩
    have hch : Classical.choose hex = n := hbij (Classical.choose_spec hex)
    unfold PSeries
    rw [dite_eq_left hex]
    simp only [smul_apply, ContinuousMultilinearMap.domDomCongr_apply,
      smul_eq_mul]
    rw [monomialMLM_diag]
    congr 1 <;> rw [hch]

lemma analyticOnNhd_P : AnalyticOnNhd ℝ P (Metric.ball (0 : PhaseSpace) (1 / 2)) := by
  have hpos : 0 < PSeries.radius := lt_of_lt_of_le (by norm_num) one_le_PSeries_radius
  have hps := PSeries.hasFPowerSeriesOnBall hpos
  have han : AnalyticOnNhd ℝ PSeries.sum (Metric.eball (0 : PhaseSpace) PSeries.radius) :=
    hps.analyticOnNhd
  have hsub : Metric.ball (0 : PhaseSpace) (1 / 2) ⊆ Metric.eball (0 : PhaseSpace) PSeries.radius := by
    intro z hz
    rw [Metric.mem_ball, dist_zero_right] at hz
    rw [Metric.mem_eball, edist_dist, dist_zero_right]
    have h1 : ENNReal.ofReal ‖z‖ < ENNReal.ofReal (1 / 2) :=
      ENNReal.ofReal_lt_ofReal_iff (by norm_num) |>.mpr hz
    have h2 : ENNReal.ofReal (1 / 2) ≤ (1 : ENNReal) := by
      rw [← ENNReal.ofReal_one]; exact ENNReal.ofReal_le_ofReal (by norm_num)
    exact lt_of_lt_of_le (lt_of_lt_of_le h1 h2) one_le_PSeries_radius
  refine (han.mono hsub).congr Metric.isOpen_ball fun z hz => ?_
  exact PSeries_sum_eq_P (by rw [Metric.mem_ball, dist_zero_right] at hz; exact hz.le)

lemma abs_P_le {z : PhaseSpace} (hz : ‖z‖ ≤ 1 / 2) : |P z| ≤ 1 / 100 := by
  unfold P
  calc |∑' n, aSeq n * Xpq (2 * hpSeq n) (2 * hqSeq n) z|
      ≤ ∑' n, |aSeq n * Xpq (2 * hpSeq n) (2 * hqSeq n) z| := by
        simpa only [Real.norm_eq_abs] using norm_tsum_le_tsum_norm (summable_P_terms hz).norm
    _ ≤ ∑' n, BSeq n := by
        refine (summable_P_terms hz).abs.tsum_le_tsum (fun n => ?_) summable_BSeq
        rw [abs_mul, abs_of_pos (aSeq_pos n)]
        have h1 := abs_Xpq_le_one (2 * hpSeq n) (2 * hqSeq n) hz
        have h4 : (1 : ℝ) ≤ (4 : ℝ) ^ (degSeq n) := one_le_pow₀ (by norm_num)
        have ha := (aSeq_pos n).le
        have hB := (BSeq_pos n).le
        calc aSeq n * |Xpq (2 * hpSeq n) (2 * hqSeq n) z|
            ≤ aSeq n * 1 := by gcongr
          _ = BSeq n / (4 : ℝ) ^ (degSeq n) := by unfold aSeq; ring
          _ ≤ BSeq n / 1 := by gcongr
          _ = BSeq n := div_one _
    _ ≤ 1 / 100 := tsum_BSeq_le

lemma norm_aSeq_fderiv_Xpq_le (n : ℕ) {w : PhaseSpace} (hw : ‖w‖ ≤ 1 / 2) :
    ‖aSeq n • fderiv ℝ (Xpq (2 * hpSeq n) (2 * hqSeq n)) w‖ ≤ 4 * BSeq n := by
  rw [norm_smul, Real.norm_eq_abs, abs_of_pos (aSeq_pos n)]
  have hfd := norm_fderiv_Xpq_le (2 * hpSeq n) (2 * hqSeq n) hw
  have hdeg : (2 * hpSeq n : ℝ) + (2 * hqSeq n : ℝ) = (degSeq n : ℝ) := by unfold degSeq; push_cast; ring
  have hfd' : ‖fderiv ℝ (Xpq (2 * hpSeq n) (2 * hqSeq n)) w‖ ≤ 4 * (degSeq n : ℝ) := by
    simpa [hdeg] using hfd
  have hle4 := nat_le_four_pow (degSeq n)
  have ha := (aSeq_pos n).le
  calc aSeq n * ‖fderiv ℝ (Xpq (2 * hpSeq n) (2 * hqSeq n)) w‖
      ≤ aSeq n * (4 * (degSeq n : ℝ)) := mul_le_mul_of_nonneg_left hfd' ha
    _ ≤ aSeq n * (4 * (4 : ℝ) ^ (degSeq n)) := mul_le_mul_of_nonneg_left (by linarith) ha
    _ = 4 * BSeq n := by unfold aSeq; field_simp [show (4 : ℝ) ^ (degSeq n) ≠ 0 by positivity]

lemma hasFDerivAt_P {z : PhaseSpace} (hz : z ∈ Metric.ball (0 : PhaseSpace) (1 / 2)) :
    HasFDerivAt P (∑' n : ℕ, aSeq n • fderiv ℝ (Xpq (2 * hpSeq n) (2 * hqSeq n)) z) z := by
  have hu : Summable (fun n : ℕ => 4 * BSeq n) := summable_BSeq.mul_left 4
  have hpre : IsPreconnected (Metric.ball (0 : PhaseSpace) (1 / 2)) :=
    (convex_ball (0 : PhaseSpace) (1 / 2)).isPreconnected
  refine hasFDerivAt_tsum_of_isPreconnected hu Metric.isOpen_ball hpre
    (fun n w _ => ((contDiff_Xpq (2 * hpSeq n) (2 * hqSeq n)).differentiable (by simp) w).hasFDerivAt.const_mul (aSeq n))
    (fun n w hw => norm_aSeq_fderiv_Xpq_le n (by rw [Metric.mem_ball, dist_zero_right] at hw; exact hw.le))
    (Metric.mem_ball_self (by norm_num))
    (summable_P_terms (by simp)) hz

lemma abs_dQ_P_le {z : PhaseSpace} (hz : z ∈ Metric.ball (0 : PhaseSpace) (1 / 2)) (i : Fin 2) :
    |dQ i P z| ≤ 1 / 100 := by
  have hzn : ‖z‖ ≤ 1 / 2 := by rw [Metric.mem_ball, dist_zero_right] at hz; exact hz.le
  unfold dQ
  rw [(hasFDerivAt_P hz).fderiv]
  have hsum_clm : Summable (fun n : ℕ => aSeq n • fderiv ℝ (Xpq (2 * hpSeq n) (2 * hqSeq n)) z) :=
    Summable.of_norm_bounded (summable_BSeq.mul_left 4) fun n => norm_aSeq_fderiv_Xpq_le n hzn
  have happly : (∑' n : ℕ, aSeq n • fderiv ℝ (Xpq (2 * hpSeq n) (2 * hqSeq n)) z) (eQ i) =
      ∑' n : ℕ, aSeq n * dQ i (Xpq (2 * hpSeq n) (2 * hqSeq n)) z := by
    simpa [dQ] using (ContinuousLinearMap.apply ℝ ℝ (eQ i)).map_tsum hsum_clm
  rw [happly]
  have hbound : ∀ n, |aSeq n * dQ i (Xpq (2 * hpSeq n) (2 * hqSeq n)) z| ≤ BSeq n := by
    intro n
    rw [abs_mul, abs_of_pos (aSeq_pos n)]
    have hq := abs_dQ_Xpq_le (2 * hpSeq n) (2 * hqSeq n) hzn i
    have hdeg : (2 * hpSeq n : ℝ) + (2 * hqSeq n : ℝ) = (degSeq n : ℝ) := by unfold degSeq; push_cast; ring
    have hq' : |dQ i (Xpq (2 * hpSeq n) (2 * hqSeq n)) z| ≤ (degSeq n : ℝ) := by simpa [hdeg] using hq
    have ha := (aSeq_pos n).le
    calc aSeq n * |dQ i (Xpq (2 * hpSeq n) (2 * hqSeq n)) z|
        ≤ aSeq n * (degSeq n : ℝ) := mul_le_mul_of_nonneg_left hq' ha
      _ ≤ aSeq n * (4 : ℝ) ^ (degSeq n) := mul_le_mul_of_nonneg_left (nat_le_four_pow _) ha
      _ = BSeq n := by unfold aSeq; field_simp [show (4 : ℝ) ^ (degSeq n) ≠ 0 by positivity]
  have hsum_r : Summable (fun n : ℕ => aSeq n * dQ i (Xpq (2 * hpSeq n) (2 * hqSeq n)) z) :=
    Summable.of_norm_bounded summable_BSeq fun n => by simpa [Real.norm_eq_abs] using hbound n
  calc |∑' n, aSeq n * dQ i (Xpq (2 * hpSeq n) (2 * hqSeq n)) z|
      ≤ ∑' n, |aSeq n * dQ i (Xpq (2 * hpSeq n) (2 * hqSeq n)) z| := by
        simpa only [Real.norm_eq_abs] using norm_tsum_le_tsum_norm hsum_r.norm
    _ ≤ ∑' n, BSeq n := hsum_r.abs.tsum_le_tsum hbound summable_BSeq
    _ ≤ 1 / 100 := tsum_BSeq_le

lemma abs_dP_P_le {z : PhaseSpace} (hz : z ∈ Metric.ball (0 : PhaseSpace) (1 / 2)) (i : Fin 2) :
    |dP i P z| ≤ 1 / 100 := by
  have hzn : ‖z‖ ≤ 1 / 2 := by rw [Metric.mem_ball, dist_zero_right] at hz; exact hz.le
  unfold dP
  rw [(hasFDerivAt_P hz).fderiv]
  have hsum_clm : Summable (fun n : ℕ => aSeq n • fderiv ℝ (Xpq (2 * hpSeq n) (2 * hqSeq n)) z) :=
    Summable.of_norm_bounded (summable_BSeq.mul_left 4) fun n => norm_aSeq_fderiv_Xpq_le n hzn
  have happly : (∑' n : ℕ, aSeq n • fderiv ℝ (Xpq (2 * hpSeq n) (2 * hqSeq n)) z) (eP i) =
      ∑' n : ℕ, aSeq n * dP i (Xpq (2 * hpSeq n) (2 * hqSeq n)) z := by
    simpa [dP] using (ContinuousLinearMap.apply ℝ ℝ (eP i)).map_tsum hsum_clm
  rw [happly]
  have hbound : ∀ n, |aSeq n * dP i (Xpq (2 * hpSeq n) (2 * hqSeq n)) z| ≤ BSeq n := by
    intro n
    rw [abs_mul, abs_of_pos (aSeq_pos n)]
    have hp := abs_dP_Xpq_le (2 * hpSeq n) (2 * hqSeq n) hzn i
    have hdeg : (2 * hpSeq n : ℝ) + (2 * hqSeq n : ℝ) = (degSeq n : ℝ) := by unfold degSeq; push_cast; ring
    have hp' : |dP i (Xpq (2 * hpSeq n) (2 * hqSeq n)) z| ≤ (degSeq n : ℝ) := by simpa [hdeg] using hp
    have ha := (aSeq_pos n).le
    calc aSeq n * |dP i (Xpq (2 * hpSeq n) (2 * hqSeq n)) z|
        ≤ aSeq n * (degSeq n : ℝ) := mul_le_mul_of_nonneg_left hp' ha
      _ ≤ aSeq n * (4 : ℝ) ^ (degSeq n) := mul_le_mul_of_nonneg_left (nat_le_four_pow _) ha
      _ = BSeq n := by unfold aSeq; field_simp [show (4 : ℝ) ^ (degSeq n) ≠ 0 by positivity]
  have hsum_r : Summable (fun n : ℕ => aSeq n * dP i (Xpq (2 * hpSeq n) (2 * hqSeq n)) z) :=
    Summable.of_norm_bounded summable_BSeq fun n => by simpa [Real.norm_eq_abs] using hbound n
  calc |∑' n, aSeq n * dP i (Xpq (2 * hpSeq n) (2 * hqSeq n)) z|
      ≤ ∑' n, |aSeq n * dP i (Xpq (2 * hpSeq n) (2 * hqSeq n)) z| := by
        simpa only [Real.norm_eq_abs] using norm_tsum_le_tsum_norm hsum_r.norm
    _ ≤ ∑' n, BSeq n := hsum_r.abs.tsum_le_tsum hbound summable_BSeq
    _ ≤ 1 / 100 := tsum_BSeq_le

/-- The denominator `D(z) = 1 + I2(z) + P(z)` and our Hamiltonian `H(z) = (I1(z) - α I2(z)) / D(z)`. -/
noncomputable def denomH (z : PhaseSpace) : ℝ := 1 + I2 z + P z
noncomputable def LAlpha (z : PhaseSpace) : ℝ := I1 z - alpha * I2 z
noncomputable def mainH (z : PhaseSpace) : ℝ := LAlpha z / denomH z

lemma denomH_bounds {z : PhaseSpace} (hz : ‖z‖ ≤ 1 / 2) :
    1 / 2 ≤ denomH z ∧ denomH z ≤ 3 / 2 := by
  unfold denomH
  have hI2nn := I2_nonneg z
  have hI2le : I2 z ≤ 1 / 4 := by
    have := I2_le_norm_sq z
    have hsq : ‖z‖ ^ 2 ≤ (1 / 2 : ℝ) ^ 2 := pow_le_pow_left₀ (norm_nonneg z) hz 2
    linarith
  have hP := abs_le.mp (abs_P_le hz)
  constructor <;> linarith

lemma analyticOnNhd_I1 : AnalyticOnNhd ℝ I1 Set.univ := by
  unfold I1
  have hq : AnalyticOnNhd ℝ (fun z : PhaseSpace => z.1 0) Set.univ :=
    (projQ 0).analyticOnNhd Set.univ
  have hp : AnalyticOnNhd ℝ (fun z : PhaseSpace => z.2 0) Set.univ :=
    (projP 0).analyticOnNhd Set.univ
  exact ((hq.pow 2).add (hp.pow 2)).div_const

lemma analyticOnNhd_I2 : AnalyticOnNhd ℝ I2 Set.univ := by
  unfold I2
  have hq : AnalyticOnNhd ℝ (fun z : PhaseSpace => z.1 1) Set.univ :=
    (projQ 1).analyticOnNhd Set.univ
  have hp : AnalyticOnNhd ℝ (fun z : PhaseSpace => z.2 1) Set.univ :=
    (projP 1).analyticOnNhd Set.univ
  exact ((hq.pow 2).add (hp.pow 2)).div_const

lemma analyticOnNhd_mainH : AnalyticOnNhd ℝ mainH (Metric.ball (0 : PhaseSpace) (1 / 2)) := by
  have hI1 : AnalyticOnNhd ℝ I1 (Metric.ball (0 : PhaseSpace) (1 / 2)) :=
    analyticOnNhd_I1.mono (Set.subset_univ _)
  have hI2 : AnalyticOnNhd ℝ I2 (Metric.ball (0 : PhaseSpace) (1 / 2)) :=
    analyticOnNhd_I2.mono (Set.subset_univ _)
  have hL : AnalyticOnNhd ℝ LAlpha (Metric.ball (0 : PhaseSpace) (1 / 2)) :=
    hI1.sub (analyticOnNhd_const.mul hI2)
  have hD : AnalyticOnNhd ℝ denomH (Metric.ball (0 : PhaseSpace) (1 / 2)) :=
    (analyticOnNhd_const.add hI2).add analyticOnNhd_P
  refine hL.div hD fun z hz => ?_
  have hzn : ‖z‖ ≤ 1 / 2 := by rw [Metric.mem_ball, dist_zero_right] at hz; exact hz.le
  linarith [(denomH_bounds hzn).1]

lemma P_zero : P 0 = 0 := by
  unfold P
  have : ∀ n : ℕ, aSeq n * Xpq (2 * hpSeq n) (2 * hqSeq n) 0 = 0 := by
    intro n
    have hp : 2 * hpSeq n ≠ 0 := by have := hpSeq_ge n; omega
    simp [Xpq, Upq, zero_pow hp]
  simp [this]

lemma denomH_zero : denomH 0 = 1 := by
  simp [denomH, I2, P_zero]

lemma LAlpha_zero : LAlpha 0 = 0 := by
  simp [LAlpha, I1, I2]

lemma fderiv_I1_eq (z : PhaseSpace) :
    fderiv ℝ I1 z = z.1 0 • projQ 0 + z.2 0 • projP 0 := (hasFDerivAt_I1 z).fderiv

lemma fderiv_I2_eq (z : PhaseSpace) :
    fderiv ℝ I2 z = z.1 1 • projQ 1 + z.2 1 • projP 1 := (hasFDerivAt_I2 z).fderiv

lemma fderiv_LAlpha_eq (z : PhaseSpace) :
    fderiv ℝ LAlpha z =
      (z.1 0 • projQ 0 + z.2 0 • projP 0) - alpha • (z.1 1 • projQ 1 + z.2 1 • projP 1) := by
  unfold LAlpha
  rw [fderiv_fun_sub (contDiff_I1.differentiable (by simp) z)
        ((contDiff_I2.differentiable (by simp) z).const_mul alpha),
      fderiv_const_mul (contDiff_I2.differentiable (by simp) z),
      fderiv_I1_eq, fderiv_I2_eq]

lemma fderiv_LAlpha_zero : fderiv ℝ LAlpha 0 = 0 := by
  rw [fderiv_LAlpha_eq]; simp

lemma fderiv_P_zero : fderiv ℝ P 0 = 0 := by
  rw [(hasFDerivAt_P (Metric.mem_ball_self (by norm_num))).fderiv]
  have h0 : ∀ n : ℕ, aSeq n • fderiv ℝ (Xpq (2 * hpSeq n) (2 * hqSeq n)) 0 = 0 := by
    intro n
    have hp : 2 * hpSeq n - 1 ≠ 0 := by have := hpSeq_ge n; omega
    have hq : 2 * hqSeq n - 1 ≠ 0 := by have := hqSeq_ge n; omega
    refine smul_eq_zero_of_right _ (ContinuousLinearMap.ext fun v => ?_)
    rw [fderiv_Xpq_apply]
    simp [zero_pow hp, zero_pow hq]
  simp [h0]

lemma fderiv_denomH_zero : fderiv ℝ denomH 0 = 0 := by
  unfold denomH
  have hI2 : DifferentiableAt ℝ I2 0 := contDiff_I2.differentiable (by simp) 0
  have hP : DifferentiableAt ℝ P 0 := (hasFDerivAt_P (Metric.mem_ball_self (by norm_num))).differentiableAt
  have h12 : DifferentiableAt ℝ (fun w => 1 + I2 w) 0 := (differentiableAt_const (1 : ℝ)).fun_add hI2
  rw [fderiv_fun_add h12 hP, fderiv_fun_add (differentiableAt_const (1 : ℝ)) hI2,
      fderiv_const_apply, fderiv_I2_eq, fderiv_P_zero]
  simp

lemma fderiv_mainH_zero : fderiv ℝ mainH 0 = 0 := by
  unfold mainH
  have hL : DifferentiableAt ℝ LAlpha 0 :=
    (contDiff_I1.differentiable (by simp) 0).fun_sub ((contDiff_I2.differentiable (by simp) 0).const_mul alpha)
  have hD : DifferentiableAt ℝ denomH 0 :=
    ((differentiableAt_const (1 : ℝ)).fun_add (contDiff_I2.differentiable (by simp) 0)).fun_add
      (hasFDerivAt_P (Metric.mem_ball_self (by norm_num))).differentiableAt
  rw [(hasFDerivAt_fun_div hL.hasFDerivAt hD.hasFDerivAt (by rw [denomH_zero]; norm_num)).fderiv]
  rw [LAlpha_zero, fderiv_LAlpha_zero, fderiv_denomH_zero]
  simp

lemma hasOscillatorHessian_mainH : HasOscillatorHessian mainH ![1, -alpha] := by
  intro u v
  have hD_an : AnalyticOnNhd ℝ denomH (Metric.ball (0 : PhaseSpace) (1 / 2)) :=
    (analyticOnNhd_const.add (analyticOnNhd_I2.mono (Set.subset_univ _))).add analyticOnNhd_P
  have hD_cd : ContDiffAt ℝ 2 denomH 0 :=
    (hD_an 0 (Metric.mem_ball_self (by norm_num))).contDiffAt
  have hL_cd : ContDiffAt ℝ 2 LAlpha 0 :=
    (contDiff_I1.sub (contDiff_const.mul contDiff_I2)).contDiffAt.of_le (by simp)
  have heq : fderiv ℝ mainH =ᶠ[nhds (0 : PhaseSpace)] fun w =>
      (1 / denomH w) • fderiv ℝ LAlpha w - (LAlpha w / (denomH w) ^ 2) • fderiv ℝ denomH w := by
    filter_upwards [Metric.ball_mem_nhds (0 : PhaseSpace) (by norm_num : (0 : ℝ) < 1 / 2)] with w hw
    have hwn : ‖w‖ ≤ 1 / 2 := by rw [Metric.mem_ball, dist_zero_right] at hw; exact hw.le
    have hDne : denomH w ≠ 0 := by linarith [(denomH_bounds hwn).1]
    have hLw : DifferentiableAt ℝ LAlpha w :=
      (contDiff_I1.differentiable (by simp) w).fun_sub ((contDiff_I2.differentiable (by simp) w).const_mul alpha)
    have hDw : DifferentiableAt ℝ denomH w := (hD_an w hw).differentiableAt
    unfold mainH
    exact (hasFDerivAt_fun_div hLw.hasFDerivAt hDw.hasFDerivAt hDne).fderiv
  rw [heq.fderiv_eq]
  have hd_invD : HasFDerivAt (fun w => 1 / denomH w) (0 : PhaseSpace →L[ℝ] ℝ) (0 : PhaseSpace) := by
    have h1 := hasFDerivAt_fun_div (hasFDerivAt_const (1 : ℝ) (0 : PhaseSpace))
      (hD_cd.differentiableAt (by norm_num)).hasFDerivAt (by rw [denomH_zero]; norm_num)
    simpa [denomH_zero, fderiv_denomH_zero] using h1
  let dL_lin : PhaseSpace →L[ℝ] (PhaseSpace →L[ℝ] ℝ) :=
    LinearMap.toContinuousLinearMap
      { toFun := fun x =>
          (x.1 0 • projQ 0 + x.2 0 • projP 0) - alpha • (x.1 1 • projQ 1 + x.2 1 • projP 1)
        map_add' := fun x y => by
          refine ContinuousLinearMap.ext fun w => ?_; simp [projQ, projP]; ring
        map_smul' := fun c x => by
          refine ContinuousLinearMap.ext fun w => ?_; simp [projQ, projP]; ring }
  have hd_L_lin : HasFDerivAt (fderiv ℝ LAlpha) dL_lin (0 : PhaseSpace) := by
    have hfun : fderiv ℝ LAlpha = dL_lin := funext fun x => fderiv_LAlpha_eq x
    rw [hfun]
    exact dL_lin.hasFDerivAt
  have hd_term1 := hd_invD.fun_smul hd_L_lin
  have hd_L_div : HasFDerivAt (fun w => LAlpha w / (denomH w) ^ 2) (0 : PhaseSpace →L[ℝ] ℝ) (0 : PhaseSpace) := by
    have hDsq : HasFDerivAt (fun w => (denomH w) ^ 2) (0 : PhaseSpace →L[ℝ] ℝ) (0 : PhaseSpace) := by
      have hm := (hD_cd.differentiableAt (by norm_num)).hasFDerivAt.fun_mul
        (hD_cd.differentiableAt (by norm_num)).hasFDerivAt
      have hfn : (fun w => denomH w * denomH w) = fun w => (denomH w) ^ 2 := by ext w; rw [sq]
      have hd0 : denomH 0 • fderiv ℝ denomH 0 + denomH 0 • fderiv ℝ denomH 0 = 0 := by
        rw [fderiv_denomH_zero]; simp
      rwa [hfn, hd0] at hm
    have h1 := hasFDerivAt_fun_div (hL_cd.differentiableAt (by norm_num)).hasFDerivAt hDsq
      (by rw [denomH_zero]; norm_num)
    simpa [LAlpha_zero, fderiv_LAlpha_zero, denomH_zero] using h1
  have hd_fD : DifferentiableAt ℝ (fderiv ℝ denomH) (0 : PhaseSpace) :=
    (hD_cd.fderiv_right (m := 1) (by norm_num)).differentiableAt (by norm_num)
  have hd_term2 := hd_L_div.fun_smul hd_fD.hasFDerivAt
  rw [(hd_term1.fun_sub hd_term2).fderiv]
  simp only [sub_apply, add_apply, ContinuousLinearMap.smulRight_apply,
    zero_apply, denomH_zero, LAlpha_zero, fderiv_LAlpha_zero,
    fderiv_denomH_zero, div_one, one_smul, zero_smul, zero_div, add_zero, sub_zero, zero_add]
  simp only [dL_lin, LinearMap.coe_toContinuousLinearMap', LinearMap.coe_mk, AddHom.coe_mk,
    sub_apply, add_apply, smul_apply, smul_eq_mul, projQ, projP,
    ContinuousLinearMap.comp_apply, ContinuousLinearMap.proj_apply,
    ContinuousLinearMap.coe_fst', ContinuousLinearMap.coe_snd',
    Fin.sum_univ_two, Matrix.cons_val_zero, Matrix.cons_val_one]
  ring

/-! ## Section 6: Modified Observables, Averaging Cancellation, and Box Drift/Trapping Bounds -/

lemma mSeq_ge_KC_div_M (n : ℕ) : 2048 * KCSeq n / MSeq n ≤ (mSeq n : ℝ) := by
  have h1 : Nat.ceil (2048 * KCSeq n / MSeq n) + 1 ≤ mSeq n :=
    (le_max_left _ _).trans (le_max_right _ _)
  have h2 : (Nat.ceil (2048 * KCSeq n / MSeq n) : ℝ) + 1 ≤ (mSeq n : ℝ) := by exact_mod_cast h1
  linarith [Nat.le_ceil (2048 * KCSeq n / MSeq n)]

lemma mSeq_ge_eight_div_delta_sq (n : ℕ) : 8 / (deltaSeq n) ^ 2 ≤ (mSeq n : ℝ) := by
  have h1 : Nat.ceil (8 / (deltaSeq n) ^ 2) + 1 ≤ mSeq n :=
    (le_max_right _ _).trans (le_max_right _ _)
  have h2 : (Nat.ceil (8 / (deltaSeq n) ^ 2) : ℝ) + 1 ≤ (mSeq n : ℝ) := by exact_mod_cast h1
  linarith [Nat.le_ceil (8 / (deltaSeq n) ^ 2)]

lemma BSeq_succ_le_M_div_KC (n : ℕ) : BSeq (n + 1) ≤ MSeq n / (256 * KCSeq n) := by
  rw [BSeq_succ]; exact min_le_right _ _

lemma ESeq_mul_hqSeq_lt (n : ℕ) : ESeq n * (hqSeq n : ℝ) < 2 / (mSeq n : ℝ) := by
  have hlt := ESeq_lt n
  rw [hqSeq_succ, Nat.cast_mul] at hlt
  have hqpos : (0 : ℝ) < (hqSeq n : ℝ) := by
    exact_mod_cast (by have := hqSeq_ge n; omega : 0 < hqSeq n)
  have hmpos : (0 : ℝ) < (mSeq n : ℝ) := by
    exact_mod_cast (by have := mSeq_ge_64 n; omega : 0 < mSeq n)
  calc ESeq n * (hqSeq n : ℝ)
      < (2 / ((hqSeq n : ℝ) * (mSeq n : ℝ))) * (hqSeq n : ℝ) :=
        mul_lt_mul_of_pos_right hlt hqpos
    _ = 2 / (mSeq n : ℝ) := by field_simp [hqpos.ne', hmpos.ne']

lemma ESeq_mul_hqSeq_lt_delta_sq_div_four (n : ℕ) :
    ESeq n * (hqSeq n : ℝ) < (deltaSeq n) ^ 2 / 4 := by
  have h1 := ESeq_mul_hqSeq_lt n
  have h2 := mSeq_ge_eight_div_delta_sq n
  have hδpos := deltaSeq_pos n
  have hmpos : (0 : ℝ) < (mSeq n : ℝ) := by
    exact_mod_cast (by have := mSeq_ge_64 n; omega : 0 < mSeq n)
  have h3 : 2 / (mSeq n : ℝ) ≤ (deltaSeq n) ^ 2 / 4 := by
    rw [div_le_div_iff₀ hmpos (by norm_num)]
    have h2' : 8 ≤ (mSeq n : ℝ) * (deltaSeq n) ^ 2 := (div_le_iff₀ (sq_pos_of_pos hδpos)).mp h2
    linarith
  linarith

lemma ESeq_lt_delta_sq_div_sixteen (n : ℕ) : ESeq n < (deltaSeq n) ^ 2 / 16 := by
  have h1 := ESeq_mul_hqSeq_lt_delta_sq_div_four n
  have hq4 : (4 : ℝ) ≤ (hqSeq n : ℝ) := by exact_mod_cast hqSeq_ge n
  have hEpos := ESeq_pos n
  nlinarith

lemma ESeq_mul_hqSeq_mul_KCSeq_lt (n : ℕ) :
    ESeq n * (hqSeq n : ℝ) * KCSeq n < MSeq n / 1024 := by
  have h1 := ESeq_mul_hqSeq_lt n
  have h2 := mSeq_ge_KC_div_M n
  have hKpos : 0 < KCSeq n := by linarith [KCSeq_ge_100 n]
  have hMpos := MSeq_pos n
  have hmpos : (0 : ℝ) < (mSeq n : ℝ) := by
    exact_mod_cast (by have := mSeq_ge_64 n; omega : 0 < mSeq n)
  have h3 : (2 / (mSeq n : ℝ)) * KCSeq n ≤ MSeq n / 1024 := by
    have h2' : 2048 * KCSeq n ≤ (mSeq n : ℝ) * MSeq n := (div_le_iff₀ hMpos).mp h2
    rw [div_mul_eq_mul_div, div_le_div_iff₀ hmpos (by norm_num)]
    linarith
  have hmul : ESeq n * (hqSeq n : ℝ) * KCSeq n < (2 / (mSeq n : ℝ)) * KCSeq n :=
    mul_lt_mul_of_pos_right h1 hKpos
  linarith

lemma MSeq_lt_one (n : ℕ) : MSeq n < 1 := by
  unfold MSeq aSeq
  have hB := BSeq_le n
  have hBpos := BSeq_pos n
  have h4 : (1 : ℝ) ≤ (4 : ℝ) ^ (degSeq n) := one_le_pow₀ (by norm_num)
  have ha : BSeq n / (4 : ℝ) ^ (degSeq n) ≤ 1 / 200 := by
    calc BSeq n / (4 : ℝ) ^ (degSeq n) ≤ BSeq n / 1 := by gcongr
      _ = BSeq n := div_one _
      _ ≤ 1 / 200 := hB
  have hδpos := deltaSeq_pos n
  have hδ1 : deltaSeq n / 2 ≤ 1 := by linarith [deltaSeq_le n]
  have hpow : (deltaSeq n / 2) ^ (degSeq n) ≤ 1 :=
    pow_le_one₀ (by linarith) hδ1
  have hnn : 0 ≤ BSeq n / (4 : ℝ) ^ (degSeq n) := by positivity
  calc BSeq n / (4 : ℝ) ^ (degSeq n) * (deltaSeq n / 2) ^ (degSeq n)
      ≤ (1 / 200) * 1 := mul_le_mul ha hpow (pow_nonneg (by linarith) _) (by norm_num)
    _ < 1 := by norm_num

/-- Decomposition `P = Vlt n + Vn n + Vtail n`. -/
noncomputable def Vlt (n : ℕ) (z : PhaseSpace) : ℝ :=
  ∑ k ∈ Finset.range n, aSeq k * Xpq (2 * hpSeq k) (2 * hqSeq k) z

noncomputable def Vn (n : ℕ) (z : PhaseSpace) : ℝ :=
  aSeq n * Xpq (2 * hpSeq n) (2 * hqSeq n) z

noncomputable def Vtail (n : ℕ) (z : PhaseSpace) : ℝ :=
  ∑' k : ℕ, aSeq (n + 1 + k) * Xpq (2 * hpSeq (n + 1 + k)) (2 * hqSeq (n + 1 + k)) z

lemma summable_Vtail_terms (n : ℕ) {z : PhaseSpace} (hz : ‖z‖ ≤ 1 / 2) :
    Summable (fun k : ℕ => aSeq (n + 1 + k) * Xpq (2 * hpSeq (n + 1 + k)) (2 * hqSeq (n + 1 + k)) z) := by
  have h := (summable_nat_add_iff (n + 1)).mpr (summable_P_terms hz)
  have heq : (fun k : ℕ => aSeq (k + (n + 1)) * Xpq (2 * hpSeq (k + (n + 1))) (2 * hqSeq (k + (n + 1))) z) =
      fun k : ℕ => aSeq (n + 1 + k) * Xpq (2 * hpSeq (n + 1 + k)) (2 * hqSeq (n + 1 + k)) z := by
    ext k; rw [add_comm k (n + 1)]
  rwa [heq] at h

lemma P_eq_split (n : ℕ) {z : PhaseSpace} (hz : ‖z‖ ≤ 1 / 2) :
    P z = Vlt n z + Vn n z + Vtail n z := by
  unfold P Vlt Vn Vtail
  have hsplit := (summable_P_terms hz).sum_add_tsum_nat_add (n + 1)
  rw [Finset.sum_range_succ] at hsplit
  have hshift : (∑' k : ℕ, aSeq (k + (n + 1)) * Xpq (2 * hpSeq (k + (n + 1))) (2 * hqSeq (k + (n + 1))) z) =
      ∑' k : ℕ, aSeq (n + 1 + k) * Xpq (2 * hpSeq (n + 1 + k)) (2 * hqSeq (n + 1 + k)) z := by
    congr 1; ext k; rw [add_comm k (n + 1)]
  linarith

lemma contDiff_Vlt (n : ℕ) : ContDiff ℝ ⊤ (Vlt n) := by
  unfold Vlt
  exact ContDiff.sum fun k _ => contDiff_const.mul (contDiff_Xpq _ _)

lemma contDiff_Vn (n : ℕ) : ContDiff ℝ ⊤ (Vn n) := by
  unfold Vn
  exact contDiff_const.mul (contDiff_Xpq _ _)

lemma summable_BSeq_tail (n : ℕ) : Summable (fun k : ℕ => BSeq (n + 1 + k)) := by
  have h := (summable_nat_add_iff (n + 1)).mpr summable_BSeq
  convert h using 1; ext k; congr 1; omega

lemma hasFDerivAt_Vtail (n : ℕ) {z : PhaseSpace} (hz : z ∈ Metric.ball (0 : PhaseSpace) (1 / 2)) :
    HasFDerivAt (Vtail n)
      (∑' k : ℕ, aSeq (n + 1 + k) • fderiv ℝ (Xpq (2 * hpSeq (n + 1 + k)) (2 * hqSeq (n + 1 + k))) z) z := by
  have hu : Summable (fun k : ℕ => 4 * BSeq (n + 1 + k)) := (summable_BSeq_tail n).mul_left 4
  have hpre : IsPreconnected (Metric.ball (0 : PhaseSpace) (1 / 2)) :=
    (convex_ball (0 : PhaseSpace) (1 / 2)).isPreconnected
  refine hasFDerivAt_tsum_of_isPreconnected hu Metric.isOpen_ball hpre
    (fun k w _ => ((contDiff_Xpq (2 * hpSeq (n + 1 + k)) (2 * hqSeq (n + 1 + k))).differentiable (by simp) w).hasFDerivAt.const_mul (aSeq (n + 1 + k)))
    (fun k w hw => norm_aSeq_fderiv_Xpq_le (n + 1 + k) (by rw [Metric.mem_ball, dist_zero_right] at hw; exact hw.le))
    (Metric.mem_ball_self (by norm_num))
    (summable_Vtail_terms n (by simp)) hz

lemma abs_dQ_Vtail_le (n : ℕ) {z : PhaseSpace} (hz : z ∈ Metric.ball (0 : PhaseSpace) (1 / 2)) (i : Fin 2) :
    |dQ i (Vtail n) z| ≤ 2 * BSeq (n + 1) := by
  have hzn : ‖z‖ ≤ 1 / 2 := by rw [Metric.mem_ball, dist_zero_right] at hz; exact hz.le
  unfold dQ
  rw [(hasFDerivAt_Vtail n hz).fderiv]
  have hsum_clm : Summable (fun k : ℕ => aSeq (n + 1 + k) • fderiv ℝ (Xpq (2 * hpSeq (n + 1 + k)) (2 * hqSeq (n + 1 + k))) z) :=
    Summable.of_norm_bounded ((summable_BSeq_tail n).mul_left 4) fun k => norm_aSeq_fderiv_Xpq_le (n + 1 + k) hzn
  have happly : (∑' k : ℕ, aSeq (n + 1 + k) • fderiv ℝ (Xpq (2 * hpSeq (n + 1 + k)) (2 * hqSeq (n + 1 + k))) z) (eQ i) =
      ∑' k : ℕ, aSeq (n + 1 + k) * dQ i (Xpq (2 * hpSeq (n + 1 + k)) (2 * hqSeq (n + 1 + k))) z := by
    simpa [dQ] using (ContinuousLinearMap.apply ℝ ℝ (eQ i)).map_tsum hsum_clm
  rw [happly]
  have hbound : ∀ k, |aSeq (n + 1 + k) * dQ i (Xpq (2 * hpSeq (n + 1 + k)) (2 * hqSeq (n + 1 + k))) z| ≤ BSeq (n + 1 + k) := by
    intro k
    rw [abs_mul, abs_of_pos (aSeq_pos (n + 1 + k))]
    have hq := abs_dQ_Xpq_le (2 * hpSeq (n + 1 + k)) (2 * hqSeq (n + 1 + k)) hzn i
    have hdeg : (2 * hpSeq (n + 1 + k) : ℝ) + (2 * hqSeq (n + 1 + k) : ℝ) = (degSeq (n + 1 + k) : ℝ) := by
      unfold degSeq; push_cast; ring
    have hq' : |dQ i (Xpq (2 * hpSeq (n + 1 + k)) (2 * hqSeq (n + 1 + k))) z| ≤ (degSeq (n + 1 + k) : ℝ) := by
      simpa [hdeg] using hq
    have ha := (aSeq_pos (n + 1 + k)).le
    calc aSeq (n + 1 + k) * |dQ i (Xpq (2 * hpSeq (n + 1 + k)) (2 * hqSeq (n + 1 + k))) z|
        ≤ aSeq (n + 1 + k) * (degSeq (n + 1 + k) : ℝ) := mul_le_mul_of_nonneg_left hq' ha
      _ ≤ aSeq (n + 1 + k) * (4 : ℝ) ^ (degSeq (n + 1 + k)) := mul_le_mul_of_nonneg_left (nat_le_four_pow _) ha
      _ = BSeq (n + 1 + k) := by unfold aSeq; field_simp [show (4 : ℝ) ^ (degSeq (n + 1 + k)) ≠ 0 by positivity]
  have hsum_r : Summable (fun k : ℕ => aSeq (n + 1 + k) * dQ i (Xpq (2 * hpSeq (n + 1 + k)) (2 * hqSeq (n + 1 + k))) z) :=
    Summable.of_norm_bounded (summable_BSeq_tail n) fun k => by simpa [Real.norm_eq_abs] using hbound k
  calc |∑' k, aSeq (n + 1 + k) * dQ i (Xpq (2 * hpSeq (n + 1 + k)) (2 * hqSeq (n + 1 + k))) z|
      ≤ ∑' k, |aSeq (n + 1 + k) * dQ i (Xpq (2 * hpSeq (n + 1 + k)) (2 * hqSeq (n + 1 + k))) z| := by
        simpa only [Real.norm_eq_abs] using norm_tsum_le_tsum_norm hsum_r.norm
    _ ≤ ∑' k, BSeq (n + 1 + k) := hsum_r.abs.tsum_le_tsum hbound (summable_BSeq_tail n)
    _ ≤ 2 * BSeq (n + 1) := tsum_BSeq_tail_le n

lemma abs_dP_Vtail_le (n : ℕ) {z : PhaseSpace} (hz : z ∈ Metric.ball (0 : PhaseSpace) (1 / 2)) (i : Fin 2) :
    |dP i (Vtail n) z| ≤ 2 * BSeq (n + 1) := by
  have hzn : ‖z‖ ≤ 1 / 2 := by rw [Metric.mem_ball, dist_zero_right] at hz; exact hz.le
  unfold dP
  rw [(hasFDerivAt_Vtail n hz).fderiv]
  have hsum_clm : Summable (fun k : ℕ => aSeq (n + 1 + k) • fderiv ℝ (Xpq (2 * hpSeq (n + 1 + k)) (2 * hqSeq (n + 1 + k))) z) :=
    Summable.of_norm_bounded ((summable_BSeq_tail n).mul_left 4) fun k => norm_aSeq_fderiv_Xpq_le (n + 1 + k) hzn
  have happly : (∑' k : ℕ, aSeq (n + 1 + k) • fderiv ℝ (Xpq (2 * hpSeq (n + 1 + k)) (2 * hqSeq (n + 1 + k))) z) (eP i) =
      ∑' k : ℕ, aSeq (n + 1 + k) * dP i (Xpq (2 * hpSeq (n + 1 + k)) (2 * hqSeq (n + 1 + k))) z := by
    simpa [dP] using (ContinuousLinearMap.apply ℝ ℝ (eP i)).map_tsum hsum_clm
  rw [happly]
  have hbound : ∀ k, |aSeq (n + 1 + k) * dP i (Xpq (2 * hpSeq (n + 1 + k)) (2 * hqSeq (n + 1 + k))) z| ≤ BSeq (n + 1 + k) := by
    intro k
    rw [abs_mul, abs_of_pos (aSeq_pos (n + 1 + k))]
    have hp := abs_dP_Xpq_le (2 * hpSeq (n + 1 + k)) (2 * hqSeq (n + 1 + k)) hzn i
    have hdeg : (2 * hpSeq (n + 1 + k) : ℝ) + (2 * hqSeq (n + 1 + k) : ℝ) = (degSeq (n + 1 + k) : ℝ) := by
      unfold degSeq; push_cast; ring
    have hp' : |dP i (Xpq (2 * hpSeq (n + 1 + k)) (2 * hqSeq (n + 1 + k))) z| ≤ (degSeq (n + 1 + k) : ℝ) := by
      simpa [hdeg] using hp
    have ha := (aSeq_pos (n + 1 + k)).le
    calc aSeq (n + 1 + k) * |dP i (Xpq (2 * hpSeq (n + 1 + k)) (2 * hqSeq (n + 1 + k))) z|
        ≤ aSeq (n + 1 + k) * (degSeq (n + 1 + k) : ℝ) := mul_le_mul_of_nonneg_left hp' ha
      _ ≤ aSeq (n + 1 + k) * (4 : ℝ) ^ (degSeq (n + 1 + k)) := mul_le_mul_of_nonneg_left (nat_le_four_pow _) ha
      _ = BSeq (n + 1 + k) := by unfold aSeq; field_simp [show (4 : ℝ) ^ (degSeq (n + 1 + k)) ≠ 0 by positivity]
  have hsum_r : Summable (fun k : ℕ => aSeq (n + 1 + k) * dP i (Xpq (2 * hpSeq (n + 1 + k)) (2 * hqSeq (n + 1 + k))) z) :=
    Summable.of_norm_bounded (summable_BSeq_tail n) fun k => by simpa [Real.norm_eq_abs] using hbound k
  calc |∑' k, aSeq (n + 1 + k) * dP i (Xpq (2 * hpSeq (n + 1 + k)) (2 * hqSeq (n + 1 + k))) z|
      ≤ ∑' k, |aSeq (n + 1 + k) * dP i (Xpq (2 * hpSeq (n + 1 + k)) (2 * hqSeq (n + 1 + k))) z| := by
        simpa only [Real.norm_eq_abs] using norm_tsum_le_tsum_norm hsum_r.norm
    _ ≤ ∑' k, BSeq (n + 1 + k) := hsum_r.abs.tsum_le_tsum hbound (summable_BSeq_tail n)
    _ ≤ 2 * BSeq (n + 1) := tsum_BSeq_tail_le n

/-- Resonant linear part `L_n` and polynomial averaging generator `S_n = E_n * Stilde_n`. -/
noncomputable def Ln (n : ℕ) (z : PhaseSpace) : ℝ :=
  I1 z - ((hpSeq n : ℝ) / (hqSeq n : ℝ)) * I2 z

noncomputable def Stilde (n : ℕ) (z : PhaseSpace) : ℝ :=
  ∑ k ∈ Finset.range n, (aSeq k / Omega k n) * Ypq (2 * hpSeq k) (2 * hqSeq k) z

noncomputable def Sn (n : ℕ) (z : PhaseSpace) : ℝ := ESeq n * Stilde n z

lemma contDiff_Ln (n : ℕ) : ContDiff ℝ ⊤ (Ln n) := by
  unfold Ln
  exact contDiff_I1.sub (contDiff_const.mul contDiff_I2)

lemma contDiff_Stilde (n : ℕ) : ContDiff ℝ ⊤ (Stilde n) := by
  unfold Stilde
  exact ContDiff.sum fun k _ => contDiff_const.mul (contDiff_Ypq _ _)

lemma contDiff_Sn (n : ℕ) : ContDiff ℝ ⊤ (Sn n) :=
  contDiff_const.mul (contDiff_Stilde n)

lemma poisson_Ln_Stilde (n : ℕ) (z : PhaseSpace) : poisson (Ln n) (Stilde n) z = Vlt n z := by
  unfold Stilde Vlt
  rw [poisson_finset_sum_right (Finset.range n)
    (fun k _ => ((contDiff_Ypq _ _).differentiable (by simp) z).const_mul _)]
  refine Finset.sum_congr rfl fun k hk => ?_
  have hkn : k < n := Finset.mem_range.mp hk
  have hOm_ne : Omega k n ≠ 0 := (Omega_pos hkn).ne'
  rw [poisson_const_mul_right ((contDiff_Ypq _ _).differentiable (by simp) z)]
  have hLY : poisson (Ln n) (Ypq (2 * hpSeq k) (2 * hqSeq k)) z =
      Omega k n * Xpq (2 * hpSeq k) (2 * hqSeq k) z := by
    unfold Ln Omega
    rw [poisson_sub_left (contDiff_I1.differentiable (by simp) z)
          ((contDiff_I2.differentiable (by simp) z).const_mul _),
        poisson_const_mul_left (contDiff_I2.differentiable (by simp) z),
        poisson_I1_Ypq, poisson_I2_Ypq]
    push_cast; ring
  rw [hLY]
  field_simp [hOm_ne]

lemma poisson_Ln_Sn (n : ℕ) (z : PhaseSpace) : poisson (Ln n) (Sn n) z = ESeq n * Vlt n z := by
  unfold Sn
  rw [poisson_const_mul_right ((contDiff_Stilde n).differentiable (by simp) z), poisson_Ln_Stilde]

lemma sum_BSeq_range_le (n : ℕ) : (∑ k ∈ Finset.range n, BSeq k) ≤ 1 / 100 :=
  (summable_BSeq.sum_le_tsum (Finset.range n) fun k _ => (BSeq_pos k).le).trans tsum_BSeq_le

lemma abs_fderiv_Stilde_basis_le (n : ℕ) {z : PhaseSpace} (hz : ‖z‖ ≤ 1 / 2)
    {u : PhaseSpace} (hu : u ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace)) :
    |fderiv ℝ (Stilde n) z u| ≤ (hqSeq n : ℝ) / 100 := by
  have hfd : fderiv ℝ (Stilde n) z u =
      ∑ k ∈ Finset.range n, (aSeq k / Omega k n) * fderiv ℝ (Ypq (2 * hpSeq k) (2 * hqSeq k)) z u := by
    unfold Stilde
    rw [fderiv_fun_sum fun k _ => ((contDiff_Ypq _ _).differentiable (by simp) z).const_mul _]
    simp only [FunLike.coe_sum, Finset.sum_apply]
    refine Finset.sum_congr rfl fun k _ => ?_
    rw [fderiv_const_mul ((contDiff_Ypq _ _).differentiable (by simp) z)]
    rfl
  rw [hfd]
  have hterm : ∀ k ∈ Finset.range n,
      |(aSeq k / Omega k n) * fderiv ℝ (Ypq (2 * hpSeq k) (2 * hqSeq k)) z u| ≤
        (hqSeq n : ℝ) * BSeq k := by
    intro k hk
    have hkn : k < n := Finset.mem_range.mp hk
    have hOm_ge := Omega_ge hkn
    have hOm_pos := Omega_pos hkn
    have hq_pos : (0 : ℝ) < (hqSeq n : ℝ) := by
      exact_mod_cast (by have := hqSeq_ge n; omega : 0 < hqSeq n)
    have hinvOm : 1 / Omega k n ≤ (hqSeq n : ℝ) / 2 := by
      rw [div_le_div_iff₀ hOm_pos (by norm_num)]
      have := (div_le_iff₀ hq_pos).mp hOm_ge
      linarith
    have hYu : |fderiv ℝ (Ypq (2 * hpSeq k) (2 * hqSeq k)) z u| ≤ (degSeq k : ℝ) := by
      have hq' := abs_dQ_Ypq_le (2 * hpSeq k) (2 * hqSeq k) hz
      have hp' := abs_dP_Ypq_le (2 * hpSeq k) (2 * hqSeq k) hz
      have hdeg : (2 * hpSeq k : ℝ) + (2 * hqSeq k : ℝ) = (degSeq k : ℝ) := by
        unfold degSeq; push_cast; ring
      rcases hu with rfl | rfl | rfl | rfl
      · simpa [dQ, hdeg] using hq' 0
      · simpa [dQ, hdeg] using hq' 1
      · simpa [dP, hdeg] using hp' 0
      · simpa [dP, hdeg] using hp' 1
    rw [abs_mul, abs_div, abs_of_pos (aSeq_pos k), abs_of_pos hOm_pos]
    have ha := (aSeq_pos k).le
    have hB := (BSeq_pos k).le
    calc aSeq k / Omega k n * |fderiv ℝ (Ypq (2 * hpSeq k) (2 * hqSeq k)) z u|
        = aSeq k * (1 / Omega k n) * |fderiv ℝ (Ypq (2 * hpSeq k) (2 * hqSeq k)) z u| := by ring
      _ ≤ aSeq k * ((hqSeq n : ℝ) / 2) * (degSeq k : ℝ) := by gcongr
      _ ≤ aSeq k * ((hqSeq n : ℝ) / 2) * (4 : ℝ) ^ (degSeq k) := by
          gcongr; exact nat_le_four_pow _
      _ = ((hqSeq n : ℝ) / 2) * BSeq k := by
          unfold aSeq; field_simp [show (4 : ℝ) ^ (degSeq k) ≠ 0 by positivity]
      _ ≤ (hqSeq n : ℝ) * BSeq k := by nlinarith
  calc |∑ k ∈ Finset.range n, (aSeq k / Omega k n) * fderiv ℝ (Ypq (2 * hpSeq k) (2 * hqSeq k)) z u|
      ≤ ∑ k ∈ Finset.range n, |(aSeq k / Omega k n) * fderiv ℝ (Ypq (2 * hpSeq k) (2 * hqSeq k)) z u| :=
        Finset.abs_sum_le_sum_abs _ _
    _ ≤ ∑ k ∈ Finset.range n, (hqSeq n : ℝ) * BSeq k := Finset.sum_le_sum hterm
    _ = (hqSeq n : ℝ) * ∑ k ∈ Finset.range n, BSeq k := (Finset.mul_sum _ _ _).symm
    _ ≤ (hqSeq n : ℝ) * (1 / 100) := by gcongr; exact sum_BSeq_range_le n
    _ = (hqSeq n : ℝ) / 100 := by ring

lemma abs_snd_fderiv_Stilde_basis_le (n : ℕ) {z : PhaseSpace} (hz : ‖z‖ ≤ 1 / 2)
    {u v : PhaseSpace}
    (hu : u ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace))
    (hv : v ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace)) :
    |fderiv ℝ (fderiv ℝ (Stilde n)) z u v| ≤ (hqSeq n : ℝ) / 100 := by
  have hf1 : fderiv ℝ (Stilde n) =
      fun w => ∑ k ∈ Finset.range n, (aSeq k / Omega k n) • fderiv ℝ (Ypq (2 * hpSeq k) (2 * hqSeq k)) w := by
    funext w
    unfold Stilde
    rw [fderiv_fun_sum fun k _ => ((contDiff_Ypq _ _).differentiable (by simp) w).const_mul _]
    refine Finset.sum_congr rfl fun k _ => ?_
    exact fderiv_const_mul ((contDiff_Ypq _ _).differentiable (by simp) w) _
  have hdiffY : ∀ k : ℕ, DifferentiableAt ℝ (fderiv ℝ (Ypq (2 * hpSeq k) (2 * hqSeq k))) z := fun k =>
    (((contDiff_Ypq (2 * hpSeq k) (2 * hqSeq k)).contDiffAt.of_le (by simp : (2 : WithTop ℕ∞) ≤ ⊤)).fderiv_right
      (m := 1) (by norm_num)).differentiableAt (by norm_num)
  have hf2 : fderiv ℝ (fderiv ℝ (Stilde n)) z u v =
      ∑ k ∈ Finset.range n, (aSeq k / Omega k n) *
        fderiv ℝ (fderiv ℝ (Ypq (2 * hpSeq k) (2 * hqSeq k))) z u v := by
    have hterm_d : ∀ k ∈ Finset.range n,
        HasFDerivAt (fun w => (aSeq k / Omega k n) • fderiv ℝ (Ypq (2 * hpSeq k) (2 * hqSeq k)) w)
          ((aSeq k / Omega k n) • fderiv ℝ (fderiv ℝ (Ypq (2 * hpSeq k) (2 * hqSeq k))) z) z :=
      fun k _ => (hdiffY k).hasFDerivAt.const_smul (aSeq k / Omega k n)
    have hsum_d := HasFDerivAt.fun_sum hterm_d
    rw [hf1, hsum_d.fderiv]
    simp only [FunLike.coe_sum, Finset.sum_apply, smul_apply, smul_eq_mul]
  rw [hf2]
  have hterm : ∀ k ∈ Finset.range n,
      |(aSeq k / Omega k n) * fderiv ℝ (fderiv ℝ (Ypq (2 * hpSeq k) (2 * hqSeq k))) z u v| ≤
        (hqSeq n : ℝ) * BSeq k := by
    intro k hk
    have hkn : k < n := Finset.mem_range.mp hk
    have hOm_ge := Omega_ge hkn
    have hOm_pos := Omega_pos hkn
    have hq_pos : (0 : ℝ) < (hqSeq n : ℝ) := by
      exact_mod_cast (by have := hqSeq_ge n; omega : 0 < hqSeq n)
    have hinvOm : 1 / Omega k n ≤ (hqSeq n : ℝ) / 2 := by
      rw [div_le_div_iff₀ hOm_pos (by norm_num)]
      have := (div_le_iff₀ hq_pos).mp hOm_ge
      linarith
    have hY2 : |fderiv ℝ (fderiv ℝ (Ypq (2 * hpSeq k) (2 * hqSeq k))) z u v| ≤ (degSeq k : ℝ) ^ 2 := by
      have hb := abs_snd_fderiv_Ypq_le (2 * hpSeq k) (2 * hqSeq k) hz u v hu hv
      have hdeg : (2 * hpSeq k : ℝ) + (2 * hqSeq k : ℝ) = (degSeq k : ℝ) := by
        unfold degSeq; push_cast; ring
      simpa [hdeg] using hb
    rw [abs_mul, abs_div, abs_of_pos (aSeq_pos k), abs_of_pos hOm_pos]
    have ha := (aSeq_pos k).le
    have hB := (BSeq_pos k).le
    calc aSeq k / Omega k n * |fderiv ℝ (fderiv ℝ (Ypq (2 * hpSeq k) (2 * hqSeq k))) z u v|
        = aSeq k * (1 / Omega k n) * |fderiv ℝ (fderiv ℝ (Ypq (2 * hpSeq k) (2 * hqSeq k))) z u v| := by ring
      _ ≤ aSeq k * ((hqSeq n : ℝ) / 2) * (degSeq k : ℝ) ^ 2 := by gcongr
      _ ≤ aSeq k * ((hqSeq n : ℝ) / 2) * (4 : ℝ) ^ (degSeq k) := by
          gcongr; exact nat_sq_le_four_pow _
      _ = ((hqSeq n : ℝ) / 2) * BSeq k := by
          unfold aSeq; field_simp [show (4 : ℝ) ^ (degSeq k) ≠ 0 by positivity]
      _ ≤ (hqSeq n : ℝ) * BSeq k := by nlinarith
  calc |∑ k ∈ Finset.range n, (aSeq k / Omega k n) * fderiv ℝ (fderiv ℝ (Ypq (2 * hpSeq k) (2 * hqSeq k))) z u v|
      ≤ ∑ k ∈ Finset.range n, |(aSeq k / Omega k n) * fderiv ℝ (fderiv ℝ (Ypq (2 * hpSeq k) (2 * hqSeq k))) z u v| :=
        Finset.abs_sum_le_sum_abs _ _
    _ ≤ ∑ k ∈ Finset.range n, (hqSeq n : ℝ) * BSeq k := Finset.sum_le_sum hterm
    _ = (hqSeq n : ℝ) * ∑ k ∈ Finset.range n, BSeq k := (Finset.mul_sum _ _ _).symm
    _ ≤ (hqSeq n : ℝ) * (1 / 100) := by gcongr; exact sum_BSeq_range_le n
    _ = (hqSeq n : ℝ) / 100 := by ring

/-- Differentiability and derivative bounds for Poisson brackets of `C^2` functions. -/
lemma differentiableAt_poisson {A B : PhaseSpace → ℝ} {z : PhaseSpace}
    (hA : ContDiffAt ℝ 2 A z) (hB : ContDiffAt ℝ 2 B z) :
    DifferentiableAt ℝ (poisson A B) z := by
  have hfun : poisson A B =
      (dQ 0 A * dP 0 B - dP 0 A * dQ 0 B) + (dQ 1 A * dP 1 B - dP 1 A * dQ 1 B) :=
    funext (poisson_eq_coords A B)
  rw [hfun]
  have hA0Q := (hasFDerivAt_dQ hA 0).differentiableAt
  have hA1Q := (hasFDerivAt_dQ hA 1).differentiableAt
  have hA0P := (hasFDerivAt_dP hA 0).differentiableAt
  have hA1P := (hasFDerivAt_dP hA 1).differentiableAt
  have hB0Q := (hasFDerivAt_dQ hB 0).differentiableAt
  have hB1Q := (hasFDerivAt_dQ hB 1).differentiableAt
  have hB0P := (hasFDerivAt_dP hB 0).differentiableAt
  have hB1P := (hasFDerivAt_dP hB 1).differentiableAt
  exact ((hA0Q.mul hB0P).sub (hA0P.mul hB0Q)).add ((hA1Q.mul hB1P).sub (hA1P.mul hB1Q))

private lemma abs_sum8_bound {a1 a2 a3 a4 a5 a6 a7 a8 M1 M2 : ℝ}
    (h1 : |a1| ≤ M1) (h2 : |a2| ≤ M2) (h3 : |a3| ≤ M1) (h4 : |a4| ≤ M2)
    (h5 : |a5| ≤ M1) (h6 : |a6| ≤ M2) (h7 : |a7| ≤ M1) (h8 : |a8| ≤ M2) :
    |((a1 + a2) - (a3 + a4)) + ((a5 + a6) - (a7 + a8))| ≤ 4 * (M1 + M2) := by
  have t1 : |(a1 + a2) - (a3 + a4)| ≤ |a1| + |a2| + |a3| + |a4| := by
    linarith [abs_sub (a1 + a2) (a3 + a4), abs_add_le a1 a2, abs_add_le a3 a4]
  have t2 : |(a5 + a6) - (a7 + a8)| ≤ |a5| + |a6| + |a7| + |a8| := by
    linarith [abs_sub (a5 + a6) (a7 + a8), abs_add_le a5 a6, abs_add_le a7 a8]
  linarith [abs_add_le ((a1 + a2) - (a3 + a4)) ((a5 + a6) - (a7 + a8))]

lemma abs_dQ_poisson_le {A B : PhaseSpace → ℝ} {z : PhaseSpace} {MA1 MA2 MB1 MB2 : ℝ}
    (hA : ContDiffAt ℝ 2 A z) (hB : ContDiffAt ℝ 2 B z)
    (hMA1 : 0 ≤ MA1) (hMA2 : 0 ≤ MA2)
    (hA1 : ∀ u ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace), |fderiv ℝ A z u| ≤ MA1)
    (hA2 : ∀ u ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace),
           ∀ v ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace), |fderiv ℝ (fderiv ℝ A) z u v| ≤ MA2)
    (hB1 : ∀ u ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace), |fderiv ℝ B z u| ≤ MB1)
    (hB2 : ∀ u ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace),
           ∀ v ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace), |fderiv ℝ (fderiv ℝ B) z u v| ≤ MB2)
    (i : Fin 2) :
    |dQ i (poisson A B) z| ≤ 4 * (MA2 * MB1 + MA1 * MB2) := by
  rw [dQ_poisson_eq hA hB i]
  have hi : eQ i ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace) := by fin_cases i <;> simp
  have hq0 : eQ 0 ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace) := by simp
  have hq1 : eQ 1 ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace) := by simp
  have hp0 : eP 0 ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace) := by simp
  have hp1 : eP 1 ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace) := by simp
  refine abs_sum8_bound ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ <;>
    (rw [abs_mul]; first
      | exact mul_le_mul (hA2 _ hi _ (by assumption)) (hB1 _ (by assumption)) (abs_nonneg _) hMA2
      | exact mul_le_mul (hA1 _ (by assumption)) (hB2 _ hi _ (by assumption)) (abs_nonneg _) hMA1)

lemma abs_dP_poisson_le {A B : PhaseSpace → ℝ} {z : PhaseSpace} {MA1 MA2 MB1 MB2 : ℝ}
    (hA : ContDiffAt ℝ 2 A z) (hB : ContDiffAt ℝ 2 B z)
    (hMA1 : 0 ≤ MA1) (hMA2 : 0 ≤ MA2)
    (hA1 : ∀ u ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace), |fderiv ℝ A z u| ≤ MA1)
    (hA2 : ∀ u ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace),
           ∀ v ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace), |fderiv ℝ (fderiv ℝ A) z u v| ≤ MA2)
    (hB1 : ∀ u ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace), |fderiv ℝ B z u| ≤ MB1)
    (hB2 : ∀ u ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace),
           ∀ v ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace), |fderiv ℝ (fderiv ℝ B) z u v| ≤ MB2)
    (i : Fin 2) :
    |dP i (poisson A B) z| ≤ 4 * (MA2 * MB1 + MA1 * MB2) := by
  rw [dP_poisson_eq hA hB i]
  have hi : eP i ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace) := by fin_cases i <;> simp
  have hq0 : eQ 0 ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace) := by simp
  have hq1 : eQ 1 ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace) := by simp
  have hp0 : eP 0 ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace) := by simp
  have hp1 : eP 1 ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace) := by simp
  refine abs_sum8_bound ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ <;>
    (rw [abs_mul]; first
      | exact mul_le_mul (hA2 _ hi _ (by assumption)) (hB1 _ (by assumption)) (abs_nonneg _) hMA2
      | exact mul_le_mul (hA1 _ (by assumption)) (hB2 _ hi _ (by assumption)) (abs_nonneg _) hMA1)

lemma abs_poisson_poisson_P_le {A B : PhaseSpace → ℝ} {z : PhaseSpace} {MA1 MA2 MB1 MB2 : ℝ}
    (hz : z ∈ Metric.ball (0 : PhaseSpace) (1 / 2))
    (hA : ContDiffAt ℝ 2 A z) (hB : ContDiffAt ℝ 2 B z)
    (hMA1 : 0 ≤ MA1) (hMA2 : 0 ≤ MA2) (hMB1 : 0 ≤ MB1) (hMB2 : 0 ≤ MB2)
    (hA1 : ∀ u ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace), |fderiv ℝ A z u| ≤ MA1)
    (hA2 : ∀ u ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace),
           ∀ v ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace), |fderiv ℝ (fderiv ℝ A) z u v| ≤ MA2)
    (hB1 : ∀ u ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace), |fderiv ℝ B z u| ≤ MB1)
    (hB2 : ∀ u ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace),
           ∀ v ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace), |fderiv ℝ (fderiv ℝ B) z u v| ≤ MB2) :
    |poisson (poisson A B) P z| ≤ MA2 * MB1 + MA1 * MB2 := by
  have h1 := abs_poisson_le (F := poisson A B) (G := P) (z := z)
    (MF := 4 * (MA2 * MB1 + MA1 * MB2)) (MG := 1 / 100) (by positivity)
    (abs_dQ_poisson_le hA hB hMA1 hMA2 hA1 hA2 hB1 hB2)
    (abs_dP_poisson_le hA hB hMA1 hMA2 hA1 hA2 hB1 hB2)
    (abs_dQ_P_le hz) (abs_dP_P_le hz)
  have hnn : 0 ≤ MA2 * MB1 + MA1 * MB2 := by positivity
  linarith

lemma abs_snd_fderiv_I2_basis_le (z : PhaseSpace) {u v : PhaseSpace}
    (hu : u ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace))
    (hv : v ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace)) :
    |fderiv ℝ (fderiv ℝ I2) z u v| ≤ 1 := by
  have h1 : DifferentiableAt ℝ (fderiv ℝ I2) z :=
    ((contDiff_I2.contDiffAt.of_le (by simp : (2 : WithTop ℕ∞) ≤ ⊤)).fderiv_right (m := 1) (by norm_num)).differentiableAt (by norm_num)
  have hcomp := (ContinuousLinearMap.apply ℝ ℝ v).hasFDerivAt.comp z h1.hasFDerivAt
  have heq : fderiv ℝ (fderiv ℝ I2) z u v = fderiv ℝ (fun w => fderiv ℝ I2 w v) z u := by
    have hfun : (fun w => fderiv ℝ I2 w v) = (ContinuousLinearMap.apply ℝ ℝ v) ∘ fderiv ℝ I2 := rfl
    rw [hfun, hcomp.fderiv]; rfl
  rw [heq]
  exact abs_fderiv_dI2_basis_le z hu hv

lemma abs_fderiv_Cpq_le_KCSeq (n : ℕ) {z : PhaseSpace}
    (hz : ‖z‖ ≤ 1 / 2) (h1 : (deltaSeq n) ^ 2 / 8 ≤ I1 z) (h2 : (deltaSeq n) ^ 2 / 8 ≤ I2 z)
    {u : PhaseSpace} (hu : u ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace)) :
    |fderiv ℝ (Cpq (hpSeq n) (hqSeq n)) z u| ≤ KCSeq n := by
  have hd2 : 2 ≤ 2 * hpSeq n + 2 * hqSeq n := by have := degSeq_ge n; unfold degSeq at this; omega
  have hb := abs_fderiv_Cpq_basis_le (deltaSeq_pos n) (deltaSeq_le n) hd2 hz h1 h2 hu
  set d : ℕ := degSeq n
  have hd_eq : (2 * hpSeq n + 2 * hqSeq n : ℝ) = (d : ℝ) := by unfold d degSeq; push_cast; ring
  have hd1 : (1 : ℝ) ≤ (d : ℝ) := by exact_mod_cast (by have := degSeq_ge n; omega : 1 ≤ d)
  have h2d1 : (1 : ℝ) ≤ 2 / deltaSeq n := by
    rw [le_div_iff₀ (deltaSeq_pos n)]; linarith [deltaSeq_le n]
  have hpow : (2 / deltaSeq n) ^ d ≤ (2 / deltaSeq n) ^ (d + 4) :=
    pow_le_pow_right₀ h2d1 (by omega)
  have hd_sq : (d : ℝ) ≤ (d : ℝ) ^ 2 := by nlinarith
  have h5 : 5 * (d : ℝ) * (2 / deltaSeq n) ^ d ≤ 100 * (d : ℝ) ^ 2 * (2 / deltaSeq n) ^ (d + 4) := by
    calc 5 * (d : ℝ) * (2 / deltaSeq n) ^ d
        ≤ 5 * (d : ℝ) ^ 2 * (2 / deltaSeq n) ^ (d + 4) := by
          have := mul_le_mul hd_sq hpow (by positivity) (by positivity)
          linarith
      _ ≤ 100 * (d : ℝ) ^ 2 * (2 / deltaSeq n) ^ (d + 4) := by
          have : 0 ≤ (d : ℝ) ^ 2 * (2 / deltaSeq n) ^ (d + 4) := by positivity
          linarith
  unfold KCSeq KCVal
  have hb' : |fderiv ℝ (Cpq (hpSeq n) (hqSeq n)) z u| ≤ 5 * (d : ℝ) * (2 / deltaSeq n) ^ d := by
    rw [← hd_eq]; exact hb
  exact hb'.trans h5

lemma abs_snd_fderiv_Cpq_le_KCSeq (n : ℕ) {z : PhaseSpace}
    (hz : ‖z‖ ≤ 1 / 2) (h1 : (deltaSeq n) ^ 2 / 8 ≤ I1 z) (h2 : (deltaSeq n) ^ 2 / 8 ≤ I2 z)
    {u v : PhaseSpace}
    (hu : u ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace))
    (hv : v ∈ ({eQ 0, eQ 1, eP 0, eP 1} : Set PhaseSpace)) :
    |fderiv ℝ (fderiv ℝ (Cpq (hpSeq n) (hqSeq n))) z u v| ≤ KCSeq n := by
  have hd2 : 2 ≤ 2 * hpSeq n + 2 * hqSeq n := by have := degSeq_ge n; unfold degSeq at this; omega
  have hb := abs_snd_fderiv_Cpq_basis_le (deltaSeq_pos n) (deltaSeq_le n) hd2 hz h1 h2 hu hv
  have hcast : (degSeq n : ℝ) = 2 * (hpSeq n : ℝ) + 2 * (hqSeq n : ℝ) := by
    unfold degSeq; push_cast; ring
  unfold KCSeq KCVal
  rw [hcast]
  exact hb

/-- Modified observables `I2tilde_n = I2 - {I2, S_n}` and `Ctilde_n = C_n - {C_n, S_n}`. -/
noncomputable def I2tilde (n : ℕ) (z : PhaseSpace) : ℝ :=
  I2 z - poisson I2 (Sn n) z

noncomputable def Ctilde (n : ℕ) (z : PhaseSpace) : ℝ :=
  Cpq (hpSeq n) (hqSeq n) z - poisson (Cpq (hpSeq n) (hqSeq n)) (Sn n) z

lemma contDiffAt_Cpq_of_actions {hp hq : ℕ} {z : PhaseSpace} (h1 : I1 z ≠ 0) (h2 : I2 z ≠ 0) :
    ContDiffAt ℝ 2 (Cpq hp hq) z := by
  have hRne : Rpq hp hq z ≠ 0 := by
    unfold Rpq
    exact mul_ne_zero (pow_ne_zero _ (mul_ne_zero two_ne_zero h1))
                      (pow_ne_zero _ (mul_ne_zero two_ne_zero h2))
  exact ((contDiff_Xpq _ _).contDiffAt.of_le (by simp)).div
    ((contDiff_Rpq _ _).contDiffAt.of_le (by simp)) hRne

lemma differentiableAt_I2tilde (n : ℕ) (z : PhaseSpace) : DifferentiableAt ℝ (I2tilde n) z :=
  (contDiff_I2.differentiable (by simp) z).fun_sub
    (differentiableAt_poisson (contDiff_I2.contDiffAt.of_le (by simp))
      ((contDiff_Sn n).contDiffAt.of_le (by simp)))

lemma differentiableAt_Ctilde (n : ℕ) {z : PhaseSpace} (h1 : I1 z ≠ 0) (h2 : I2 z ≠ 0) :
    DifferentiableAt ℝ (Ctilde n) z :=
  ((contDiffAt_Cpq_of_actions h1 h2).differentiableAt (by norm_num)).fun_sub
    (differentiableAt_poisson (contDiffAt_Cpq_of_actions h1 h2)
      ((contDiff_Sn n).contDiffAt.of_le (by simp)))

lemma abs_poisson_I2_Sn_le (n : ℕ) {z : PhaseSpace} (hz : ‖z‖ ≤ 1 / 2) :
    |poisson I2 (Sn n) z| ≤ (deltaSeq n) ^ 2 / 4 := by
  unfold Sn
  rw [poisson_const_mul_right ((contDiff_Stilde n).differentiable (by simp) z),
      abs_mul, abs_of_pos (ESeq_pos n)]
  have hStQ : ∀ i, |dQ i (Stilde n) z| ≤ (hqSeq n : ℝ) / 100 := fun i =>
    abs_fderiv_Stilde_basis_le n hz (by fin_cases i <;> simp)
  have hStP : ∀ i, |dP i (Stilde n) z| ≤ (hqSeq n : ℝ) / 100 := fun i =>
    abs_fderiv_Stilde_basis_le n hz (by fin_cases i <;> simp)
  have hI2Q : ∀ i, |dQ i I2 z| ≤ 1 / 2 := fun i =>
    abs_fderiv_I2_basis_le hz (by fin_cases i <;> simp)
  have hI2P : ∀ i, |dP i I2 z| ≤ 1 / 2 := fun i =>
    abs_fderiv_I2_basis_le hz (by fin_cases i <;> simp)
  have hp := abs_poisson_le (by norm_num) hI2Q hI2P hStQ hStP
  have hlt := ESeq_mul_hqSeq_lt_delta_sq_div_four n
  have hEpos := ESeq_pos n
  have hqnn : (0 : ℝ) ≤ (hqSeq n : ℝ) := Nat.cast_nonneg _
  nlinarith

lemma abs_poisson_Cpq_Sn_le (n : ℕ) {z : PhaseSpace}
    (hz : ‖z‖ ≤ 1 / 2) (h1 : (deltaSeq n) ^ 2 / 8 ≤ I1 z) (h2 : (deltaSeq n) ^ 2 / 8 ≤ I2 z) :
    |poisson (Cpq (hpSeq n) (hqSeq n)) (Sn n) z| ≤ 1 / 4 := by
  unfold Sn
  rw [poisson_const_mul_right ((contDiff_Stilde n).differentiable (by simp) z),
      abs_mul, abs_of_pos (ESeq_pos n)]
  have hStQ : ∀ i, |dQ i (Stilde n) z| ≤ (hqSeq n : ℝ) / 100 := fun i =>
    abs_fderiv_Stilde_basis_le n hz (by fin_cases i <;> simp)
  have hStP : ∀ i, |dP i (Stilde n) z| ≤ (hqSeq n : ℝ) / 100 := fun i =>
    abs_fderiv_Stilde_basis_le n hz (by fin_cases i <;> simp)
  have hCQ : ∀ i, |dQ i (Cpq (hpSeq n) (hqSeq n)) z| ≤ KCSeq n := fun i =>
    abs_fderiv_Cpq_le_KCSeq n hz h1 h2 (by fin_cases i <;> simp)
  have hCP : ∀ i, |dP i (Cpq (hpSeq n) (hqSeq n)) z| ≤ KCSeq n := fun i =>
    abs_fderiv_Cpq_le_KCSeq n hz h1 h2 (by fin_cases i <;> simp)
  have hKnn : 0 ≤ KCSeq n := by linarith [KCSeq_ge_100 n]
  have hp := abs_poisson_le hKnn hCQ hCP hStQ hStP
  have hlt := ESeq_mul_hqSeq_mul_KCSeq_lt n
  have hM1 := MSeq_lt_one n
  have hEpos := ESeq_pos n
  have h1' : ESeq n * |poisson (Cpq (hpSeq n) (hqSeq n)) (Stilde n) z| ≤
      ESeq n * (4 * KCSeq n * ((hqSeq n : ℝ) / 100)) :=
    mul_le_mul_of_nonneg_left hp hEpos.le
  have h2' : ESeq n * (4 * KCSeq n * ((hqSeq n : ℝ) / 100)) =
      (4 / 100) * (ESeq n * (hqSeq n : ℝ) * KCSeq n) := by ring
  linarith

/-- The trapping box predicate `BoxProp n z` on the energy surface `H = E_n`. -/
def BoxProp (n : ℕ) (z : PhaseSpace) : Prop :=
  ‖z‖ ≤ 1 / 2 ∧
  mainH z = ESeq n ∧
  (deltaSeq n) ^ 2 / 2 ≤ I2tilde n z ∧
  I2tilde n z ≤ 1 / 36 ∧
  |Ctilde n z| ≤ 1 / 2 ∧
  Rpq (hpSeq n) (hqSeq n) z / 2 ≤ Ypq (2 * hpSeq n) (2 * hqSeq n) z

lemma box_I2_bounds {n : ℕ} {z : PhaseSpace} (h : BoxProp n z) :
    (deltaSeq n) ^ 2 / 4 ≤ I2 z ∧ I2 z ≤ 1 / 32 := by
  have hS := abs_le.mp (abs_poisson_I2_Sn_le n h.1)
  have hI2t : I2tilde n z = I2 z - poisson I2 (Sn n) z := rfl
  have hδle := deltaSeq_le n
  have hδpos := deltaSeq_pos n
  have hδsq : (deltaSeq n) ^ 2 ≤ 1 / 256 := by nlinarith
  constructor <;> linarith [h.2.2.1, h.2.2.2.1]

lemma box_I1_bounds {n : ℕ} {z : PhaseSpace} (h : BoxProp n z) :
    (deltaSeq n) ^ 2 / 8 ≤ I1 z ∧ I1 z ≤ 1 / 32 := by
  have hI2 := box_I2_bounds h
  have hDne : denomH z ≠ 0 := by linarith [(denomH_bounds h.1).1]
  have hL : LAlpha z = ESeq n * denomH z := (div_eq_iff hDne).mp h.2.1
  have hI1_eq : I1 z = ((hpSeq n : ℝ) / (hqSeq n : ℝ)) * I2 z + ESeq n * (1 + P z) := by
    unfold LAlpha denomH at hL
    have hEdef : alpha + ESeq n = (hpSeq n : ℝ) / (hqSeq n : ℝ) := by unfold ESeq; ring
    linarith [show (alpha + ESeq n) * I2 z = ((hpSeq n : ℝ) / (hqSeq n : ℝ)) * I2 z by rw [hEdef]]
  have hP := abs_le.mp (abs_P_le h.1)
  have hEpos := ESeq_pos n
  have hElt := ESeq_lt_delta_sq_div_sixteen n
  have hδle := deltaSeq_le n
  have hδpos := deltaSeq_pos n
  have hδsq : (deltaSeq n) ^ 2 ≤ 1 / 256 := by nlinarith
  have hrat_lo := ratio_gt_half n
  have hrat_hi := ratio_le_three_fourths n
  rw [hI1_eq]
  constructor
  · have h1 : (1 / 2 : ℝ) * ((deltaSeq n) ^ 2 / 4) ≤ ((hpSeq n : ℝ) / (hqSeq n : ℝ)) * I2 z := by
      nlinarith
    have h2 : 0 ≤ ESeq n * (1 + P z) := mul_nonneg hEpos.le (by linarith)
    linarith
  · have h1 : ((hpSeq n : ℝ) / (hqSeq n : ℝ)) * I2 z ≤ (3 / 4 : ℝ) * (1 / 32) := by
      nlinarith [I2_nonneg z]
    have h2 : ESeq n * (1 + P z) ≤ (1 / 4096) * 2 := by nlinarith
    linarith

lemma box_norm_le_quarter {n : ℕ} {z : PhaseSpace} (h : BoxProp n z) : ‖z‖ ≤ 1 / 4 := by
  have h1 := (box_I1_bounds h).2
  have h2 := (box_I2_bounds h).2
  exact norm_le_of_I1_I2_le z (by norm_num) (by linarith) (by linarith)

lemma box_Rpq_ge {n : ℕ} {z : PhaseSpace} (h : BoxProp n z) :
    (deltaSeq n / 2) ^ (degSeq n) ≤ Rpq (hpSeq n) (hqSeq n) z := by
  have h1 := (box_I1_bounds h).1
  have h2 : (deltaSeq n) ^ 2 / 8 ≤ I2 z := by
    have := (box_I2_bounds h).1
    have : 0 ≤ (deltaSeq n) ^ 2 := sq_nonneg _
    linarith
  exact Rpq_lower_bound (deltaSeq_pos n) h1 h2

lemma box_Ypq_strict {n : ℕ} {z : PhaseSpace} (h : BoxProp n z) :
    Rpq (hpSeq n) (hqSeq n) z / 2 < Ypq (2 * hpSeq n) (2 * hqSeq n) z := by
  have h1 := (box_I1_bounds h).1
  have h2 : (deltaSeq n) ^ 2 / 8 ≤ I2 z := by
    have := (box_I2_bounds h).1
    have : 0 ≤ (deltaSeq n) ^ 2 := sq_nonneg _
    linarith
  have hCS := abs_poisson_Cpq_Sn_le n h.1 h1 h2
  have hC : |Cpq (hpSeq n) (hqSeq n) z| ≤ 3 / 4 := by
    have hCt := h.2.2.2.2.1
    unfold Ctilde at hCt
    have := abs_add_le (Cpq (hpSeq n) (hqSeq n) z - poisson (Cpq (hpSeq n) (hqSeq n)) (Sn n) z)
                       (poisson (Cpq (hpSeq n) (hqSeq n)) (Sn n) z)
    have hsimp : (Cpq (hpSeq n) (hqSeq n) z - poisson (Cpq (hpSeq n) (hqSeq n)) (Sn n) z) +
        poisson (Cpq (hpSeq n) (hqSeq n)) (Sn n) z = Cpq (hpSeq n) (hqSeq n) z := by ring
    rw [hsimp] at this
    linarith
  have hRpos : 0 < Rpq (hpSeq n) (hqSeq n) z :=
    lt_of_lt_of_le (pow_pos (by linarith [deltaSeq_pos n]) _) (box_Rpq_ge h)
  have hXle : |Xpq (2 * hpSeq n) (2 * hqSeq n) z| ≤ (3 / 4) * Rpq (hpSeq n) (hqSeq n) z := by
    unfold Cpq at hC
    rw [abs_div, abs_of_pos hRpos, div_le_iff₀ hRpos] at hC
    exact hC
  have hXsq : (Xpq (2 * hpSeq n) (2 * hqSeq n) z) ^ 2 ≤ ((3 / 4) * Rpq (hpSeq n) (hqSeq n) z) ^ 2 := by
    rw [← sq_abs]
    exact pow_le_pow_left₀ (abs_nonneg _) hXle 2
  have hXY := Xpq_sq_add_Ypq_sq (hpSeq n) (hqSeq n) z
  have hYge := h.2.2.2.2.2
  nlinarith

/-- Master Jacobi identity cancellation for `Ftilde = F - {F, S_n}` along `mainH` on `H = E_n`. -/
lemma poisson_tilde_mainH_eq {n : ℕ} {F : PhaseSpace → ℝ} {z : PhaseSpace}
    (hz : z ∈ Metric.ball (0 : PhaseSpace) (1 / 2))
    (hlevel : mainH z = ESeq n)
    (hF : ContDiffAt ℝ 2 F z)
    (hFL : poisson F (Ln n) =ᶠ[nhds z] 0) :
    poisson (fun w => F w - poisson F (Sn n) w) mainH z =
      (1 / denomH z) * (-(ESeq n * poisson F (Vn n) z) - ESeq n * poisson F (Vtail n) z +
        (ESeq n) ^ 2 * poisson (poisson F (Stilde n)) P z) := by
  have hzn : ‖z‖ ≤ 1 / 2 := by rw [Metric.mem_ball, dist_zero_right] at hz; exact hz.le
  have hDne : denomH z ≠ 0 := by linarith [(denomH_bounds hzn).1]
  have hLd : DifferentiableAt ℝ LAlpha z :=
    (contDiff_I1.differentiable (by simp) z).fun_sub ((contDiff_I2.differentiable (by simp) z).const_mul alpha)
  have hPd : DifferentiableAt ℝ P z := (hasFDerivAt_P hz).differentiableAt
  have hDd : DifferentiableAt ℝ denomH z :=
    ((differentiableAt_const (1 : ℝ)).fun_add (contDiff_I2.differentiable (by simp) z)).fun_add hPd
  have hmain : poisson (fun w => F w - poisson F (Sn n) w) mainH z =
      (1 / denomH z) * poisson (fun w => F w - poisson F (Sn n) w)
        (fun w => LAlpha w - ESeq n * denomH w) z :=
    poisson_div_on_level hLd hDd hDne hlevel
  rw [hmain]
  congr 1
  -- Replace `LAlpha - E_n * denomH` with `Ln n - E_n * P` (they differ by the constant `-E_n`).
  have hKe : (fun w => LAlpha w - ESeq n * denomH w) = fun w => (Ln n w - ESeq n * P w) - ESeq n := by
    ext w; unfold LAlpha denomH Ln ESeq; ring
  have hKdiff : fderiv ℝ (fun w => LAlpha w - ESeq n * denomH w) z =
      fderiv ℝ (fun w => Ln n w - ESeq n * P w) z := by
    rw [hKe, fderiv_sub_const]
  have hpre : poisson (fun w => F w - poisson F (Sn n) w) (fun w => LAlpha w - ESeq n * denomH w) z =
      poisson (fun w => F w - poisson F (Sn n) w) (fun w => Ln n w - ESeq n * P w) z := by
    unfold poisson hamiltonianField; rw [hKdiff]
  rw [hpre]
  have hFd : DifferentiableAt ℝ F z := hF.differentiableAt (by norm_num)
  have hSn2 : ContDiffAt ℝ 2 (Sn n) z := (contDiff_Sn n).contDiffAt.of_le (by simp)
  have hLn2 : ContDiffAt ℝ 2 (Ln n) z := (contDiff_Ln n).contDiffAt.of_le (by simp)
  have hFSd : DifferentiableAt ℝ (poisson F (Sn n)) z := differentiableAt_poisson hF hSn2
  have hLnd : DifferentiableAt ℝ (Ln n) z := (contDiff_Ln n).differentiable (by simp) z
  rw [poisson_sub_left hFd hFSd,
      poisson_sub_right hLnd (hPd.const_mul (ESeq n)),
      poisson_sub_right hLnd (hPd.const_mul (ESeq n)),
      poisson_const_mul_right hPd, poisson_const_mul_right hPd]
  -- Evaluate `{F, Ln n} z = 0` from `hFL`.
  have hFLz : poisson F (Ln n) z = 0 := hFL.self_of_nhds
  -- Evaluate `{{F, Sn n}, Ln n} z = - E_n * {F, Vlt n} z` via Jacobi identity!
  have hJac := poisson_jacobi hF hSn2 hLn2
  have hLF_zero : poisson (poisson (Ln n) F) (Sn n) z = 0 := by
    have hLF_ev : poisson (Ln n) F =ᶠ[nhds z] 0 := by
      filter_upwards [hFL] with w hw
      simp only [Pi.zero_apply] at hw ⊢
      rw [poisson_antisymm, hw, neg_zero]
    change fderiv ℝ (poisson (Ln n) F) z (hamiltonianField (Sn n) z) = 0
    rw [hLF_ev.fderiv_eq]
    simp
  have hSnLn : poisson (Sn n) (Ln n) = fun w => -(ESeq n * Vlt n w) := by
    ext w; rw [poisson_antisymm, poisson_Ln_Sn]
  have hJac2 : poisson (poisson (Sn n) (Ln n)) F z = ESeq n * poisson F (Vlt n) z := by
    rw [hSnLn]
    have hneg : (fun w => -(ESeq n * Vlt n w)) = fun w => (-ESeq n) * Vlt n w := by ext w; ring
    rw [hneg, poisson_const_mul_left ((contDiff_Vlt n).differentiable (by simp) z),
        poisson_antisymm (Vlt n) F z]
    ring
  have hFSn_Ln : poisson (poisson F (Sn n)) (Ln n) z = -(ESeq n * poisson F (Vlt n) z) := by
    linarith
  -- Split `{F, P} z = {F, Vlt n} z + {F, Vn n} z + {F, Vtail n} z`.
  have hP_ev : P =ᶠ[nhds z] fun w => Vlt n w + Vn n w + Vtail n w := by
    filter_upwards [Metric.isOpen_ball.mem_nhds hz] with w hw
    exact P_eq_split n (by rw [Metric.mem_ball, dist_zero_right] at hw; exact hw.le)
  have hFP : poisson F P z = poisson F (Vlt n) z + poisson F (Vn n) z + poisson F (Vtail n) z := by
    have hfdP : fderiv ℝ P z = fderiv ℝ (fun w => Vlt n w + Vn n w + Vtail n w) z := hP_ev.fderiv_eq
    have h1 : poisson F P z = poisson F (fun w => Vlt n w + Vn n w + Vtail n w) z := by
      unfold poisson hamiltonianField; rw [hfdP]
    rw [h1]
    have hVlt_d : DifferentiableAt ℝ (Vlt n) z := (contDiff_Vlt n).differentiable (by simp) z
    have hVn_d : DifferentiableAt ℝ (Vn n) z := (contDiff_Vn n).differentiable (by simp) z
    have hVt_d : DifferentiableAt ℝ (Vtail n) z := (hasFDerivAt_Vtail n hz).differentiableAt
    rw [poisson_add_right (hVlt_d.fun_add hVn_d) hVt_d, poisson_add_right hVlt_d hVn_d]
  -- Factor `E_n` out of `{{F, Sn n}, P}`.
  have hFS_eq : poisson F (Sn n) = fun w => ESeq n * poisson F (Stilde n) w := by
    ext w; unfold Sn; exact poisson_const_mul_right ((contDiff_Stilde n).differentiable (by simp) w)
  have hFS_P : poisson (poisson F (Sn n)) P z = ESeq n * poisson (poisson F (Stilde n)) P z := by
    rw [hFS_eq, poisson_const_mul_left
      (differentiableAt_poisson hF ((contDiff_Stilde n).contDiffAt.of_le (by simp)))]
  rw [hFLz, hFSn_Ln, hFP, hFS_P]
  ring

/-- Positive drift of `I2tilde_n` inside `BoxProp n`. -/
lemma poisson_I2tilde_mainH_ge {n : ℕ} {z : PhaseSpace} (h : BoxProp n z) :
    ESeq n * MSeq n ≤ poisson (I2tilde n) mainH z := by
  have hzball : z ∈ Metric.ball (0 : PhaseSpace) (1 / 2) := by
    rw [Metric.mem_ball, dist_zero_right]; linarith [box_norm_le_quarter h]
  have hI2L : poisson I2 (Ln n) =ᶠ[nhds z] 0 := by
    refine Filter.Eventually.of_forall fun w => ?_
    change poisson I2 (Ln n) w = 0
    unfold Ln
    rw [poisson_sub_right (contDiff_I1.differentiable (by simp) w)
          ((contDiff_I2.differentiable (by simp) w).const_mul _),
        poisson_const_mul_right (contDiff_I2.differentiable (by simp) w),
        poisson_antisymm I2 I1, poisson_I1_I2, poisson_self]
    ring
  have heq : poisson (I2tilde n) mainH z =
      (1 / denomH z) * (-(ESeq n * poisson I2 (Vn n) z) - ESeq n * poisson I2 (Vtail n) z +
        (ESeq n) ^ 2 * poisson (poisson I2 (Stilde n)) P z) :=
    poisson_tilde_mainH_eq hzball h.2.1 (contDiff_I2.contDiffAt.of_le (by simp)) hI2L
  rw [heq]
  -- Term 1: main drift `- poisson I2 (Vn n) z ≥ 4 * MSeq n`.
  have hmain : 4 * MSeq n ≤ -poisson I2 (Vn n) z := by
    unfold Vn
    rw [poisson_const_mul_right ((contDiff_Xpq _ _).differentiable (by simp) z), poisson_I2_Xpq]
    have hq4 : (4 : ℝ) ≤ (hqSeq n : ℝ) := by exact_mod_cast hqSeq_ge n
    have ha := (aSeq_pos n).le
    have hRge := box_Rpq_ge h
    have hYge := h.2.2.2.2.2
    have hRnn : 0 ≤ Rpq (hpSeq n) (hqSeq n) z :=
      (pow_nonneg (by linarith [deltaSeq_pos n]) _).trans hRge
    have hrew : -(aSeq n * (-((2 * hqSeq n : ℕ) : ℝ) * Ypq (2 * hpSeq n) (2 * hqSeq n) z)) =
        2 * (hqSeq n : ℝ) * aSeq n * Ypq (2 * hpSeq n) (2 * hqSeq n) z := by push_cast; ring
    rw [hrew]
    calc 4 * MSeq n = 4 * (aSeq n * (deltaSeq n / 2) ^ (degSeq n)) := rfl
      _ ≤ 4 * (aSeq n * Rpq (hpSeq n) (hqSeq n) z) := by gcongr
      _ = 2 * 4 * aSeq n * (Rpq (hpSeq n) (hqSeq n) z / 2) := by ring
      _ ≤ 2 * (hqSeq n : ℝ) * aSeq n * Ypq (2 * hpSeq n) (2 * hqSeq n) z := by
          have h1 : 2 * 4 * aSeq n ≤ 2 * (hqSeq n : ℝ) * aSeq n := by nlinarith
          exact mul_le_mul h1 hYge (by positivity) (by positivity)
  -- Term 2: tail `|poisson I2 (Vtail n) z| ≤ MSeq n / 16`.
  have htail : |poisson I2 (Vtail n) z| ≤ MSeq n / 16 := by
    have hp := abs_poisson_le (by norm_num)
      (fun i => abs_fderiv_I2_basis_le h.1 (by fin_cases i <;> simp))
      (fun i => abs_fderiv_I2_basis_le h.1 (by fin_cases i <;> simp))
      (abs_dQ_Vtail_le n hzball) (abs_dP_Vtail_le n hzball)
    have hB := BSeq_succ_le_M_div_KC n
    have hK := KCSeq_ge_100 n
    have hM := MSeq_pos n
    have hBK : BSeq (n + 1) ≤ MSeq n / 25600 := by
      calc BSeq (n + 1) ≤ MSeq n / (256 * KCSeq n) := hB
        _ ≤ MSeq n / (256 * 100) := by gcongr
        _ = MSeq n / 25600 := by norm_num
    linarith
  -- Term 3: quadratic `ESeq n * |poisson (poisson I2 (Stilde n)) P z| ≤ MSeq n / 16`.
  have hquad : ESeq n * |poisson (poisson I2 (Stilde n)) P z| ≤ MSeq n / 16 := by
    have hqnn : (0 : ℝ) ≤ (hqSeq n : ℝ) / 100 := by positivity
    have hpp := abs_poisson_poisson_P_le hzball
      (contDiff_I2.contDiffAt.of_le (by simp))
      ((contDiff_Stilde n).contDiffAt.of_le (by simp))
      (by norm_num : (0 : ℝ) ≤ 1 / 2) (by norm_num : (0 : ℝ) ≤ 1) hqnn hqnn
      (fun u hu => abs_fderiv_I2_basis_le h.1 hu)
      (fun u hu v hv => abs_snd_fderiv_I2_basis_le z hu hv)
      (fun u hu => abs_fderiv_Stilde_basis_le n h.1 hu)
      (fun u hu v hv => abs_snd_fderiv_Stilde_basis_le n h.1 hu hv)
    have hEpos := ESeq_pos n
    have hlt := ESeq_mul_hqSeq_mul_KCSeq_lt n
    have hK := KCSeq_ge_100 n
    have hqpos : (0 : ℝ) ≤ ESeq n * (hqSeq n : ℝ) := mul_nonneg hEpos.le (Nat.cast_nonneg _)
    have hEh : ESeq n * (hqSeq n : ℝ) ≤ MSeq n / 1024 := by nlinarith
    have h1 : ESeq n * |poisson (poisson I2 (Stilde n)) P z| ≤
        ESeq n * (1 * ((hqSeq n : ℝ) / 100) + (1 / 2) * ((hqSeq n : ℝ) / 100)) :=
      mul_le_mul_of_nonneg_left hpp hEpos.le
    have h2 : ESeq n * (1 * ((hqSeq n : ℝ) / 100) + (1 / 2) * ((hqSeq n : ℝ) / 100)) =
        (3 / 200) * (ESeq n * (hqSeq n : ℝ)) := by ring
    linarith
  -- Combine with `1 / denomH z ≥ 2 / 3`.
  have hEpos := ESeq_pos n
  have hMpos := MSeq_pos n
  have hD := denomH_bounds h.1
  have hinvD : 2 / 3 ≤ 1 / denomH z := by
    rw [div_le_div_iff₀ (by norm_num) (by linarith)]; linarith
  have hinner : 2 * (ESeq n * MSeq n) ≤
      -(ESeq n * poisson I2 (Vn n) z) - ESeq n * poisson I2 (Vtail n) z +
        (ESeq n) ^ 2 * poisson (poisson I2 (Stilde n)) P z := by
    have h2a : -poisson I2 (Vtail n) z ≥ -(MSeq n / 16) := by linarith [(abs_le.mp htail).2]
    have h3a : ESeq n * poisson (poisson I2 (Stilde n)) P z ≥ -(MSeq n / 16) := by
      have := (abs_le.mp (show |ESeq n * poisson (poisson I2 (Stilde n)) P z| ≤ MSeq n / 16 by
        rw [abs_mul, abs_of_pos hEpos]; exact hquad)).1
      linarith
    have hrew : -(ESeq n * poisson I2 (Vn n) z) - ESeq n * poisson I2 (Vtail n) z +
        (ESeq n) ^ 2 * poisson (poisson I2 (Stilde n)) P z =
        ESeq n * (-poisson I2 (Vn n) z + (-poisson I2 (Vtail n) z) +
          ESeq n * poisson (poisson I2 (Stilde n)) P z) := by ring
    rw [hrew]
    nlinarith
  calc ESeq n * MSeq n ≤ (2 / 3) * (2 * (ESeq n * MSeq n)) := by nlinarith
    _ ≤ (1 / denomH z) * (-(ESeq n * poisson I2 (Vn n) z) - ESeq n * poisson I2 (Vtail n) z +
          (ESeq n) ^ 2 * poisson (poisson I2 (Stilde n)) P z) :=
        mul_le_mul hinvD hinner (by positivity) (by positivity)

/-- Helper: error terms for `{Ctilde_n, mainH}` are bounded by `MSeq n / 16`. -/
private lemma Ctilde_error_bounds {n : ℕ} {z : PhaseSpace} (h : BoxProp n z) :
    |poisson (Cpq (hpSeq n) (hqSeq n)) (Vtail n) z| ≤ MSeq n / 32 ∧
    ESeq n * |poisson (poisson (Cpq (hpSeq n) (hqSeq n)) (Stilde n)) P z| ≤ MSeq n / 100 := by
  have hzball : z ∈ Metric.ball (0 : PhaseSpace) (1 / 2) := by
    rw [Metric.mem_ball, dist_zero_right]; linarith [box_norm_le_quarter h]
  have h1 := (box_I1_bounds h).1
  have h2 : (deltaSeq n) ^ 2 / 8 ≤ I2 z := by
    have := (box_I2_bounds h).1; have : 0 ≤ (deltaSeq n) ^ 2 := sq_nonneg _; linarith
  have hδpos := deltaSeq_pos n
  have h1pos : 0 < I1 z := lt_of_lt_of_le (by positivity) h1
  have h2pos : 0 < I2 z := lt_of_lt_of_le (by positivity) h2
  have hKnn : 0 ≤ KCSeq n := by linarith [KCSeq_ge_100 n]
  constructor
  · have hp := abs_poisson_le hKnn
      (fun i => abs_fderiv_Cpq_le_KCSeq n h.1 h1 h2 (by fin_cases i <;> simp))
      (fun i => abs_fderiv_Cpq_le_KCSeq n h.1 h1 h2 (by fin_cases i <;> simp))
      (abs_dQ_Vtail_le n hzball) (abs_dP_Vtail_le n hzball)
    have hB := BSeq_succ_le_M_div_KC n
    have hKpos : 0 < KCSeq n := by linarith [KCSeq_ge_100 n]
    have hKB : KCSeq n * BSeq (n + 1) ≤ MSeq n / 256 := by
      have := mul_le_mul_of_nonneg_left hB hKnn
      have hr : KCSeq n * (MSeq n / (256 * KCSeq n)) = MSeq n / 256 := by
        field_simp [hKpos.ne']
      linarith
    linarith
  · have hqnn : (0 : ℝ) ≤ (hqSeq n : ℝ) / 100 := by positivity
    have hpp := abs_poisson_poisson_P_le hzball
      (contDiffAt_Cpq_of_actions h1pos.ne' h2pos.ne')
      ((contDiff_Stilde n).contDiffAt.of_le (by simp))
      hKnn hKnn hqnn hqnn
      (fun u hu => abs_fderiv_Cpq_le_KCSeq n h.1 h1 h2 hu)
      (fun u hu v hv => abs_snd_fderiv_Cpq_le_KCSeq n h.1 h1 h2 hu hv)
      (fun u hu => abs_fderiv_Stilde_basis_le n h.1 hu)
      (fun u hu v hv => abs_snd_fderiv_Stilde_basis_le n h.1 hu hv)
    have hEpos := ESeq_pos n
    have hlt := ESeq_mul_hqSeq_mul_KCSeq_lt n
    have h1' : ESeq n * |poisson (poisson (Cpq (hpSeq n) (hqSeq n)) (Stilde n)) P z| ≤
        ESeq n * (KCSeq n * ((hqSeq n : ℝ) / 100) + KCSeq n * ((hqSeq n : ℝ) / 100)) :=
      mul_le_mul_of_nonneg_left hpp hEpos.le
    have h2' : ESeq n * (KCSeq n * ((hqSeq n : ℝ) / 100) + KCSeq n * ((hqSeq n : ℝ) / 100)) =
        (2 / 100) * (ESeq n * (hqSeq n : ℝ) * KCSeq n) := by ring
    have hMnn := (MSeq_pos n).le
    linarith

/-- Inward trapping of `Ctilde_n` at the right wall `Ctilde_n = 1/2`. -/
lemma poisson_Ctilde_mainH_neg {n : ℕ} {z : PhaseSpace} (h : BoxProp n z)
    (hCwall : Ctilde n z = 1 / 2) :
    poisson (Ctilde n) mainH z < 0 := by
  have hzball : z ∈ Metric.ball (0 : PhaseSpace) (1 / 2) := by
    rw [Metric.mem_ball, dist_zero_right]; linarith [box_norm_le_quarter h]
  have h1 := (box_I1_bounds h).1
  have h2 : (deltaSeq n) ^ 2 / 8 ≤ I2 z := by
    have := (box_I2_bounds h).1; have : 0 ≤ (deltaSeq n) ^ 2 := sq_nonneg _; linarith
  have hδpos := deltaSeq_pos n
  have h1pos : 0 < I1 z := lt_of_lt_of_le (by positivity) h1
  have h2pos : 0 < I2 z := lt_of_lt_of_le (by positivity) h2
  have hopen : IsOpen {w : PhaseSpace | I1 w ≠ 0 ∧ I2 w ≠ 0} :=
    (isOpen_ne.preimage contDiff_I1.continuous).inter (isOpen_ne.preimage contDiff_I2.continuous)
  have hCL : poisson (Cpq (hpSeq n) (hqSeq n)) (Ln n) =ᶠ[nhds z] 0 := by
    filter_upwards [hopen.mem_nhds ⟨h1pos.ne', h2pos.ne'⟩] with w hw
    exact poisson_Cpq_L (by have := hqSeq_ge n; omega) hw.1 hw.2
  have heq : poisson (Ctilde n) mainH z =
      (1 / denomH z) * (-(ESeq n * poisson (Cpq (hpSeq n) (hqSeq n)) (Vn n) z) -
        ESeq n * poisson (Cpq (hpSeq n) (hqSeq n)) (Vtail n) z +
        (ESeq n) ^ 2 * poisson (poisson (Cpq (hpSeq n) (hqSeq n)) (Stilde n)) P z) :=
    poisson_tilde_mainH_eq hzball h.2.1 (contDiffAt_Cpq_of_actions h1pos.ne' h2pos.ne') hCL
  rw [heq]
  have hCS := abs_le.mp (abs_poisson_Cpq_Sn_le n h.1 h1 h2)
  have hCge : (1 / 4 : ℝ) ≤ Cpq (hpSeq n) (hqSeq n) z := by unfold Ctilde at hCwall; linarith
  have hmain : 8 * MSeq n ≤ poisson (Cpq (hpSeq n) (hqSeq n)) (Vn n) z := by
    unfold Vn
    rw [poisson_const_mul_right ((contDiff_Xpq _ _).differentiable (by simp) z),
        poisson_Cpq_Xpq h1pos.ne' h2pos.ne']
    have hcoeff : (64 : ℝ) ≤ (2 * (hpSeq n : ℝ)) ^ 2 / (2 * I1 z) + (2 * (hqSeq n : ℝ)) ^ 2 / (2 * I2 z) := by
      have hq4 : (4 : ℝ) ≤ (hqSeq n : ℝ) := by exact_mod_cast hqSeq_ge n
      have h2I2 : 2 * I2 z ≤ 1 := by linarith [(box_I2_bounds h).2]
      have hterm1 : 0 ≤ (2 * (hpSeq n : ℝ)) ^ 2 / (2 * I1 z) := by positivity
      have hterm2 : (64 : ℝ) ≤ (2 * (hqSeq n : ℝ)) ^ 2 / (2 * I2 z) := by
        rw [le_div_iff₀ (by linarith)]
        nlinarith
      linarith
    have hRge := box_Rpq_ge h
    have hRpos : 0 < Rpq (hpSeq n) (hqSeq n) z :=
      lt_of_lt_of_le (pow_pos (by linarith [deltaSeq_pos n]) _) hRge
    have hYge := h.2.2.2.2.2
    have hX_eq : Xpq (2 * hpSeq n) (2 * hqSeq n) z / Rpq (hpSeq n) (hqSeq n) z =
        Cpq (hpSeq n) (hqSeq n) z := rfl
    have hrew : aSeq n * (((2 * (hpSeq n : ℝ)) ^ 2 / (2 * I1 z) + (2 * (hqSeq n : ℝ)) ^ 2 / (2 * I2 z)) *
        Xpq (2 * hpSeq n) (2 * hqSeq n) z * Ypq (2 * hpSeq n) (2 * hqSeq n) z / Rpq (hpSeq n) (hqSeq n) z) =
        aSeq n * ((2 * (hpSeq n : ℝ)) ^ 2 / (2 * I1 z) + (2 * (hqSeq n : ℝ)) ^ 2 / (2 * I2 z)) *
        Cpq (hpSeq n) (hqSeq n) z * Ypq (2 * hpSeq n) (2 * hqSeq n) z := by
      unfold Cpq; field_simp [hRpos.ne']
    rw [hrew]
    have ha := (aSeq_pos n).le
    have h1' : aSeq n * 64 * (1 / 4) ≤
        aSeq n * ((2 * (hpSeq n : ℝ)) ^ 2 / (2 * I1 z) + (2 * (hqSeq n : ℝ)) ^ 2 / (2 * I2 z)) *
          Cpq (hpSeq n) (hqSeq n) z := by
      have hA : aSeq n * 64 ≤ aSeq n * ((2 * (hpSeq n : ℝ)) ^ 2 / (2 * I1 z) + (2 * (hqSeq n : ℝ)) ^ 2 / (2 * I2 z)) :=
        mul_le_mul_of_nonneg_left hcoeff ha
      exact mul_le_mul hA hCge (by norm_num) (by positivity)
    calc 8 * MSeq n = 8 * (aSeq n * (deltaSeq n / 2) ^ (degSeq n)) := rfl
      _ ≤ 8 * (aSeq n * Rpq (hpSeq n) (hqSeq n) z) := by gcongr
      _ = (aSeq n * 64 * (1 / 4)) * (Rpq (hpSeq n) (hqSeq n) z / 2) := by ring
      _ ≤ aSeq n * ((2 * (hpSeq n : ℝ)) ^ 2 / (2 * I1 z) + (2 * (hqSeq n : ℝ)) ^ 2 / (2 * I2 z)) *
            Cpq (hpSeq n) (hqSeq n) z * Ypq (2 * hpSeq n) (2 * hqSeq n) z :=
          mul_le_mul h1' hYge (by positivity) (by positivity)
  rcases Ctilde_error_bounds h with ⟨herr1, herr2⟩
  have hEpos := ESeq_pos n
  have hMpos := MSeq_pos n
  have hDpos : 0 < denomH z := by linarith [(denomH_bounds h.1).1]
  have hinner : -(ESeq n * poisson (Cpq (hpSeq n) (hqSeq n)) (Vn n) z) -
      ESeq n * poisson (Cpq (hpSeq n) (hqSeq n)) (Vtail n) z +
      (ESeq n) ^ 2 * poisson (poisson (Cpq (hpSeq n) (hqSeq n)) (Stilde n)) P z < 0 := by
    have he1 : -poisson (Cpq (hpSeq n) (hqSeq n)) (Vtail n) z ≤ MSeq n / 32 := by
      linarith [(abs_le.mp herr1).1]
    have he2 : ESeq n * poisson (poisson (Cpq (hpSeq n) (hqSeq n)) (Stilde n)) P z ≤ MSeq n / 100 := by
      have := (abs_le.mp (show |ESeq n * poisson (poisson (Cpq (hpSeq n) (hqSeq n)) (Stilde n)) P z| ≤ MSeq n / 100 by
        rw [abs_mul, abs_of_pos hEpos]; exact herr2)).2
      linarith
    have hrew : -(ESeq n * poisson (Cpq (hpSeq n) (hqSeq n)) (Vn n) z) -
        ESeq n * poisson (Cpq (hpSeq n) (hqSeq n)) (Vtail n) z +
        (ESeq n) ^ 2 * poisson (poisson (Cpq (hpSeq n) (hqSeq n)) (Stilde n)) P z =
        ESeq n * (-poisson (Cpq (hpSeq n) (hqSeq n)) (Vn n) z +
          (-poisson (Cpq (hpSeq n) (hqSeq n)) (Vtail n) z) +
          ESeq n * poisson (poisson (Cpq (hpSeq n) (hqSeq n)) (Stilde n)) P z) := by ring
    rw [hrew]
    nlinarith
  exact mul_neg_of_pos_of_neg (by positivity) hinner

/-- Inward trapping of `Ctilde_n` at the left wall `Ctilde_n = -1/2`. -/
lemma poisson_Ctilde_mainH_pos {n : ℕ} {z : PhaseSpace} (h : BoxProp n z)
    (hCwall : Ctilde n z = -(1 / 2)) :
    0 < poisson (Ctilde n) mainH z := by
  have hzball : z ∈ Metric.ball (0 : PhaseSpace) (1 / 2) := by
    rw [Metric.mem_ball, dist_zero_right]; linarith [box_norm_le_quarter h]
  have h1 := (box_I1_bounds h).1
  have h2 : (deltaSeq n) ^ 2 / 8 ≤ I2 z := by
    have := (box_I2_bounds h).1; have : 0 ≤ (deltaSeq n) ^ 2 := sq_nonneg _; linarith
  have hδpos := deltaSeq_pos n
  have h1pos : 0 < I1 z := lt_of_lt_of_le (by positivity) h1
  have h2pos : 0 < I2 z := lt_of_lt_of_le (by positivity) h2
  have hopen : IsOpen {w : PhaseSpace | I1 w ≠ 0 ∧ I2 w ≠ 0} :=
    (isOpen_ne.preimage contDiff_I1.continuous).inter (isOpen_ne.preimage contDiff_I2.continuous)
  have hCL : poisson (Cpq (hpSeq n) (hqSeq n)) (Ln n) =ᶠ[nhds z] 0 := by
    filter_upwards [hopen.mem_nhds ⟨h1pos.ne', h2pos.ne'⟩] with w hw
    exact poisson_Cpq_L (by have := hqSeq_ge n; omega) hw.1 hw.2
  have heq : poisson (Ctilde n) mainH z =
      (1 / denomH z) * (-(ESeq n * poisson (Cpq (hpSeq n) (hqSeq n)) (Vn n) z) -
        ESeq n * poisson (Cpq (hpSeq n) (hqSeq n)) (Vtail n) z +
        (ESeq n) ^ 2 * poisson (poisson (Cpq (hpSeq n) (hqSeq n)) (Stilde n)) P z) :=
    poisson_tilde_mainH_eq hzball h.2.1 (contDiffAt_Cpq_of_actions h1pos.ne' h2pos.ne') hCL
  rw [heq]
  have hCS := abs_le.mp (abs_poisson_Cpq_Sn_le n h.1 h1 h2)
  have hCle : (1 / 4 : ℝ) ≤ -Cpq (hpSeq n) (hqSeq n) z := by unfold Ctilde at hCwall; linarith
  have hmain : 8 * MSeq n ≤ -poisson (Cpq (hpSeq n) (hqSeq n)) (Vn n) z := by
    unfold Vn
    rw [poisson_const_mul_right ((contDiff_Xpq _ _).differentiable (by simp) z),
        poisson_Cpq_Xpq h1pos.ne' h2pos.ne']
    have hcoeff : (64 : ℝ) ≤ (2 * (hpSeq n : ℝ)) ^ 2 / (2 * I1 z) + (2 * (hqSeq n : ℝ)) ^ 2 / (2 * I2 z) := by
      have hq4 : (4 : ℝ) ≤ (hqSeq n : ℝ) := by exact_mod_cast hqSeq_ge n
      have h2I2 : 2 * I2 z ≤ 1 := by linarith [(box_I2_bounds h).2]
      have hterm1 : 0 ≤ (2 * (hpSeq n : ℝ)) ^ 2 / (2 * I1 z) := by positivity
      have hterm2 : (64 : ℝ) ≤ (2 * (hqSeq n : ℝ)) ^ 2 / (2 * I2 z) := by
        rw [le_div_iff₀ (by linarith)]
        nlinarith
      linarith
    have hRge := box_Rpq_ge h
    have hRpos : 0 < Rpq (hpSeq n) (hqSeq n) z :=
      lt_of_lt_of_le (pow_pos (by linarith [deltaSeq_pos n]) _) hRge
    have hYge := h.2.2.2.2.2
    have hrew : -(aSeq n * (((2 * (hpSeq n : ℝ)) ^ 2 / (2 * I1 z) + (2 * (hqSeq n : ℝ)) ^ 2 / (2 * I2 z)) *
        Xpq (2 * hpSeq n) (2 * hqSeq n) z * Ypq (2 * hpSeq n) (2 * hqSeq n) z / Rpq (hpSeq n) (hqSeq n) z)) =
        aSeq n * ((2 * (hpSeq n : ℝ)) ^ 2 / (2 * I1 z) + (2 * (hqSeq n : ℝ)) ^ 2 / (2 * I2 z)) *
        (-Cpq (hpSeq n) (hqSeq n) z) * Ypq (2 * hpSeq n) (2 * hqSeq n) z := by
      unfold Cpq; field_simp [hRpos.ne']
    rw [hrew]
    have ha := (aSeq_pos n).le
    have h1' : aSeq n * 64 * (1 / 4) ≤
        aSeq n * ((2 * (hpSeq n : ℝ)) ^ 2 / (2 * I1 z) + (2 * (hqSeq n : ℝ)) ^ 2 / (2 * I2 z)) *
          (-Cpq (hpSeq n) (hqSeq n) z) := by
      have hA : aSeq n * 64 ≤ aSeq n * ((2 * (hpSeq n : ℝ)) ^ 2 / (2 * I1 z) + (2 * (hqSeq n : ℝ)) ^ 2 / (2 * I2 z)) :=
        mul_le_mul_of_nonneg_left hcoeff ha
      exact mul_le_mul hA hCle (by norm_num) (by positivity)
    calc 8 * MSeq n = 8 * (aSeq n * (deltaSeq n / 2) ^ (degSeq n)) := rfl
      _ ≤ 8 * (aSeq n * Rpq (hpSeq n) (hqSeq n) z) := by gcongr
      _ = (aSeq n * 64 * (1 / 4)) * (Rpq (hpSeq n) (hqSeq n) z / 2) := by ring
      _ ≤ aSeq n * ((2 * (hpSeq n : ℝ)) ^ 2 / (2 * I1 z) + (2 * (hqSeq n : ℝ)) ^ 2 / (2 * I2 z)) *
            (-Cpq (hpSeq n) (hqSeq n) z) * Ypq (2 * hpSeq n) (2 * hqSeq n) z :=
          mul_le_mul h1' hYge (by positivity) (by positivity)
  rcases Ctilde_error_bounds h with ⟨herr1, herr2⟩
  have hEpos := ESeq_pos n
  have hMpos := MSeq_pos n
  have hDpos : 0 < denomH z := by linarith [(denomH_bounds h.1).1]
  have hinner : 0 < -(ESeq n * poisson (Cpq (hpSeq n) (hqSeq n)) (Vn n) z) -
      ESeq n * poisson (Cpq (hpSeq n) (hqSeq n)) (Vtail n) z +
      (ESeq n) ^ 2 * poisson (poisson (Cpq (hpSeq n) (hqSeq n)) (Stilde n)) P z := by
    have he1 : -(MSeq n / 32) ≤ -poisson (Cpq (hpSeq n) (hqSeq n)) (Vtail n) z := by
      linarith [(abs_le.mp herr1).2]
    have he2 : -(MSeq n / 100) ≤ ESeq n * poisson (poisson (Cpq (hpSeq n) (hqSeq n)) (Stilde n)) P z := by
      have := (abs_le.mp (show |ESeq n * poisson (poisson (Cpq (hpSeq n) (hqSeq n)) (Stilde n)) P z| ≤ MSeq n / 100 by
        rw [abs_mul, abs_of_pos hEpos]; exact herr2)).1
      linarith
    have hrew : -(ESeq n * poisson (Cpq (hpSeq n) (hqSeq n)) (Vn n) z) -
        ESeq n * poisson (Cpq (hpSeq n) (hqSeq n)) (Vtail n) z +
        (ESeq n) ^ 2 * poisson (poisson (Cpq (hpSeq n) (hqSeq n)) (Stilde n)) P z =
        ESeq n * (-poisson (Cpq (hpSeq n) (hqSeq n)) (Vn n) z +
          (-poisson (Cpq (hpSeq n) (hqSeq n)) (Vtail n) z) +
          ESeq n * poisson (poisson (Cpq (hpSeq n) (hqSeq n)) (Stilde n)) P z) := by ring
    rw [hrew]
    nlinarith
  exact mul_pos (by positivity) hinner

/-! ## Section 7: Initial Point, Clamped Global ODE, Trapping, Escape, and Final Theorem -/

/-- 1D calculus helper: `f' ≥ c` on `[0, b]` implies `f 0 + c * b ≤ f b`. -/
lemma sub_ge_mul_of_hasDerivWithinAt_ge {f f' : ℝ → ℝ} {b c : ℝ}
    (hb : 0 ≤ b)
    (hf : ∀ t ∈ Set.Icc 0 b, HasDerivWithinAt f (f' t) (Set.Icc 0 b) t)
    (hc : ∀ t ∈ Set.Icc 0 b, c ≤ f' t) :
    f 0 + c * b ≤ f b := by
  let g : ℝ → ℝ := fun t => f t - c * t
  have hg_deriv : ∀ t ∈ Set.Icc 0 b, HasDerivWithinAt g (f' t - c) (Set.Icc 0 b) t := by
    intro t ht
    have hlin : HasDerivWithinAt (fun u : ℝ => c * u) c (Set.Icc 0 b) t := by
      simpa using (hasDerivWithinAt_id t (Set.Icc 0 b)).const_mul c
    exact (hf t ht).sub hlin
  have hmono : MonotoneOn g (Set.Icc 0 b) :=
    monotoneOn_of_hasDerivWithinAt_nonneg (convex_Icc 0 b)
      (fun t ht => (hg_deriv t ht).continuousWithinAt)
      (fun t ht => (hg_deriv t (interior_subset ht)).mono interior_subset)
      (fun t ht => by linarith [hc t (interior_subset ht)])
  have h0b := hmono (Set.left_mem_Icc.mpr hb) (Set.right_mem_Icc.mpr hb) hb
  dsimp only [g] at h0b
  linarith

/-- Closed upper bound passes from `[a, b)` to `b` by continuity within `[a, b]`. -/
lemma le_of_forall_Ico_le {g : ℝ → ℝ} {a b c : ℝ} (hab : a < b)
    (hg : ContinuousWithinAt g (Set.Icc a b) b)
    (hle : ∀ t ∈ Set.Ico a b, g t ≤ c) : g b ≤ c := by
  by_contra hlt
  push Not at hlt
  have hcont := Metric.continuousWithinAt_iff.mp hg (g b - c) (by linarith)
  rcases hcont with ⟨r, hr, hball⟩
  set t : ℝ := max a (b - r / 2)
  have ht_ge : a ≤ t := le_max_left _ _
  have ht_lt : t < b := max_lt hab (by linarith)
  have hdist : dist t b < r := by
    rw [Real.dist_eq, abs_of_neg (by linarith)]
    have : b - r / 2 ≤ t := le_max_right _ _
    linarith
  have hgb := hball ⟨ht_ge, ht_lt.le⟩ hdist
  rw [Real.dist_eq] at hgb
  have hgt : c < g t := by linarith [(abs_lt.mp hgb).1]
  linarith [hle t ⟨ht_ge, ht_lt⟩]

/-- Closed lower bound passes from `[a, b)` to `b` by continuity within `[a, b]`. -/
lemma ge_of_forall_Ico_ge {g : ℝ → ℝ} {a b c : ℝ} (hab : a < b)
    (hg : ContinuousWithinAt g (Set.Icc a b) b)
    (hge : ∀ t ∈ Set.Ico a b, c ≤ g t) : c ≤ g b := by
  have h := le_of_forall_Ico_le (g := fun t => -g t) hab hg.neg (c := -c)
    (fun t ht => by linarith [hge t ht])
  linarith

/-- Right-hand negative derivative on `[0, T]` forces strict decrease immediately to the right. -/
lemma exists_Ioo_lt_of_hasDerivWithinAt_neg {f : ℝ → ℝ} {d t₀ T : ℝ}
    (ht₀0 : 0 ≤ t₀) (ht₀T : t₀ < T)
    (hd : HasDerivWithinAt f d (Set.Icc 0 T) t₀) (hdneg : d < 0) :
    ∃ η > 0, t₀ + η ≤ T ∧ ∀ t ∈ Set.Ioo t₀ (t₀ + η), f t < f t₀ := by
  have htend := hasDerivWithinAt_iff_tendsto_slope.mp hd
  have hev := htend.eventually (Iio_mem_nhds hdneg)
  rw [eventually_nhdsWithin_iff, Metric.eventually_nhds_iff] at hev
  rcases hev with ⟨r, hr, hball⟩
  refine ⟨min (r / 2) (T - t₀), lt_min (by linarith) (by linarith), ?_, ?_⟩
  · linarith [min_le_right (r / 2) (T - t₀)]
  · intro t ht
    have ht_gt : t₀ < t := ht.1
    have ht_lt_r : t - t₀ < r / 2 := by linarith [ht.2, min_le_left (r / 2) (T - t₀)]
    have ht_le_T : t ≤ T := by linarith [ht.2, min_le_right (r / 2) (T - t₀)]
    have hdist : dist t t₀ < r := by
      rw [Real.dist_eq, abs_of_pos (by linarith)]; linarith
    have hsl := hball hdist ⟨⟨by linarith, ht_le_T⟩, ne_of_gt ht_gt⟩
    rw [slope_def_field] at hsl
    have hsub_pos : 0 < t - t₀ := by linarith
    have hnum : f t - f t₀ < 0 := (div_neg_iff.mp hsl).resolve_left (fun h => by linarith) |>.1
    linarith

/-- Right-hand positive derivative on `[0, T]` forces strict increase immediately to the right. -/
lemma exists_Ioo_gt_of_hasDerivWithinAt_pos {f : ℝ → ℝ} {d t₀ T : ℝ}
    (ht₀0 : 0 ≤ t₀) (ht₀T : t₀ < T)
    (hd : HasDerivWithinAt f d (Set.Icc 0 T) t₀) (hdpos : 0 < d) :
    ∃ η > 0, t₀ + η ≤ T ∧ ∀ t ∈ Set.Ioo t₀ (t₀ + η), f t₀ < f t := by
  obtain ⟨η, hη, hle, hlt⟩ :=
    exists_Ioo_lt_of_hasDerivWithinAt_neg (f := fun t => -f t) ht₀0 ht₀T hd.neg (neg_lt_zero.mpr hdpos)
  exact ⟨η, hη, hle, fun t ht => by linarith [hlt t ht]⟩

/-- Continuity of a function at `t₀` implies strict inequality holds on a right interval `[t₀, t₀ + η]`. -/
lemma exists_Icc_lt_of_continuousWithinAt {g : ℝ → ℝ} {t₀ T c : ℝ}
    (ht₀0 : 0 ≤ t₀) (ht₀T : t₀ < T)
    (hg : ContinuousWithinAt g (Set.Icc 0 T) t₀) (hlt : g t₀ < c) :
    ∃ η > 0, t₀ + η ≤ T ∧ ∀ t ∈ Set.Icc t₀ (t₀ + η), g t < c := by
  obtain ⟨r, hr, hball⟩ := Metric.continuousWithinAt_iff.mp hg (c - g t₀) (by linarith)
  refine ⟨min (r / 2) (T - t₀), lt_min (by linarith) (by linarith), ?_, ?_⟩
  · linarith [min_le_right (r / 2) (T - t₀)]
  · intro t ht
    have ht_le_T : t ≤ T := by linarith [ht.2, min_le_right (r / 2) (T - t₀)]
    have hdist : dist t t₀ < r := by
      rw [Real.dist_eq, abs_of_nonneg (by linarith [ht.1])]
      linarith [ht.2, min_le_left (r / 2) (T - t₀)]
    have hval := hball ⟨by linarith [ht.1], ht_le_T⟩ hdist
    rw [Real.dist_eq] at hval
    linarith [(abs_lt.mp hval).2]

lemma exists_Icc_gt_of_continuousWithinAt {g : ℝ → ℝ} {t₀ T c : ℝ}
    (ht₀0 : 0 ≤ t₀) (ht₀T : t₀ < T)
    (hg : ContinuousWithinAt g (Set.Icc 0 T) t₀) (hgt : c < g t₀) :
    ∃ η > 0, t₀ + η ≤ T ∧ ∀ t ∈ Set.Icc t₀ (t₀ + η), c < g t := by
  obtain ⟨η, hη, hle, hlt⟩ :=
    exists_Icc_lt_of_continuousWithinAt (g := fun t => -g t) ht₀0 ht₀T hg.neg (c := -c) (by linarith)
  exact ⟨η, hη, hle, fun t ht => by linarith [hlt t ht]⟩

/-- Initial curve `s ↦ initPt n s` at `I2 = δ_n^2`, `θ_1 = 0`, `θ_2 = π / (4 * hq_n)`. -/
noncomputable def initPt (n : ℕ) (s : ℝ) : PhaseSpace :=
  let θ : ℝ := Real.pi / (4 * (hqSeq n : ℝ))
  let r2 : ℝ := Real.sqrt (2 * (deltaSeq n) ^ 2)
  (fun i => if i = 0 then Real.sqrt (2 * s) else r2 * Real.cos θ,
   fun i => if i = 0 then 0 else r2 * Real.sin θ)

lemma continuous_initPt (n : ℕ) : Continuous (initPt n) := by
  unfold initPt
  refine Continuous.prodMk (continuous_pi fun i => ?_) (continuous_pi fun i => ?_)
  · fin_cases i
    · change Continuous (fun s : ℝ => Real.sqrt (2 * s))
      exact Real.continuous_sqrt.comp (continuous_const.mul continuous_id)
    · simpa using (continuous_const : Continuous fun _ : ℝ =>
        Real.sqrt (2 * (deltaSeq n) ^ 2) * Real.cos (Real.pi / (4 * (hqSeq n : ℝ))))
  · fin_cases i
    · simpa using (continuous_const : Continuous fun _ : ℝ => (0 : ℝ))
    · simpa using (continuous_const : Continuous fun _ : ℝ =>
        Real.sqrt (2 * (deltaSeq n) ^ 2) * Real.sin (Real.pi / (4 * (hqSeq n : ℝ))))

lemma I1_initPt (n : ℕ) {s : ℝ} (hs : 0 ≤ s) : I1 (initPt n s) = s := by
  unfold I1 initPt
  simp only [↓reduceIte, ne_eq, OfNat.ofNat_ne_zero, not_false_eq_true, zero_pow, add_zero]
  rw [Real.sq_sqrt (by linarith)]
  ring

lemma I2_initPt (n : ℕ) (s : ℝ) : I2 (initPt n s) = (deltaSeq n) ^ 2 := by
  unfold I2 initPt
  simp only [Fin.one_eq_zero_iff, Nat.succ_ne_self, ↓reduceIte]
  have hr2 : (Real.sqrt (2 * (deltaSeq n) ^ 2)) ^ 2 = 2 * (deltaSeq n) ^ 2 :=
    Real.sq_sqrt (by positivity)
  have htrig := Real.cos_sq_add_sin_sq (Real.pi / (4 * (hqSeq n : ℝ)))
  calc ((Real.sqrt (2 * (deltaSeq n) ^ 2) * Real.cos (Real.pi / (4 * (hqSeq n : ℝ)))) ^ 2 +
        (Real.sqrt (2 * (deltaSeq n) ^ 2) * Real.sin (Real.pi / (4 * (hqSeq n : ℝ)))) ^ 2) / 2
      = (Real.sqrt (2 * (deltaSeq n) ^ 2)) ^ 2 *
          ((Real.cos (Real.pi / (4 * (hqSeq n : ℝ)))) ^ 2 +
           (Real.sin (Real.pi / (4 * (hqSeq n : ℝ)))) ^ 2) / 2 := by ring
    _ = 2 * (deltaSeq n) ^ 2 * 1 / 2 := by rw [hr2, htrig]
    _ = (deltaSeq n) ^ 2 := by ring

lemma Upq_initPt (n : ℕ) {s : ℝ} (hs : 0 ≤ s) :
    Upq (2 * hpSeq n) (2 * hqSeq n) (initPt n s) =
      ((Rpq (hpSeq n) (hqSeq n) (initPt n s) : ℝ) : ℂ) * Complex.I := by
  set θ : ℝ := Real.pi / (4 * (hqSeq n : ℝ))
  set r2 : ℝ := Real.sqrt (2 * (deltaSeq n) ^ 2)
  have hz1 : z1CLM (initPt n s) = (Real.sqrt (2 * s) : ℂ) := by
    simp [z1CLM_apply, initPt]
  have hz2 : z2CLM (initPt n s) = (r2 : ℂ) * Complex.exp ((θ : ℂ) * Complex.I) := by
    rw [z2CLM_apply]
    simp only [initPt, Fin.one_eq_zero_iff, Nat.succ_ne_self, ↓reduceIte]
    rw [Complex.exp_mul_I, ← Complex.ofReal_cos, ← Complex.ofReal_sin]
    dsimp only [θ, r2]
    push_cast; ring
  have h1 : (z1CLM (initPt n s)) ^ (2 * hpSeq n) = (((2 * s) ^ (hpSeq n) : ℝ) : ℂ) := by
    rw [hz1, pow_mul, ← Complex.ofReal_pow, Real.sq_sqrt (by linarith), Complex.ofReal_pow]
  have h2 : (z2CLM (initPt n s)) ^ (2 * hqSeq n) =
      (((2 * (deltaSeq n) ^ 2) ^ (hqSeq n) : ℝ) : ℂ) * Complex.I := by
    rw [hz2, mul_pow, pow_mul, ← Complex.ofReal_pow, Real.sq_sqrt (by positivity),
        ← Complex.exp_nat_mul]
    have hqne : (hqSeq n : ℂ) ≠ 0 := by
      exact_mod_cast (by have := hqSeq_ge n; omega : hqSeq n ≠ 0)
    have hexp : ((2 * hqSeq n : ℕ) : ℂ) * ((θ : ℂ) * Complex.I) = (Real.pi : ℂ) / 2 * Complex.I := by
      simp only [θ, Nat.cast_mul, Nat.cast_ofNat, Complex.ofReal_div, Complex.ofReal_mul,
        Complex.ofReal_ofNat, Complex.ofReal_natCast]
      field_simp [hqne]
      ring
    rw [hexp, Complex.exp_pi_div_two_mul_I, Complex.ofReal_pow]
  unfold Upq Rpq
  rw [h1, h2, I1_initPt n hs, I2_initPt n s]
  push_cast; ring

lemma Xpq_initPt (n : ℕ) {s : ℝ} (hs : 0 ≤ s) :
    Xpq (2 * hpSeq n) (2 * hqSeq n) (initPt n s) = 0 := by
  unfold Xpq; rw [Upq_initPt n hs]; simp

lemma Ypq_initPt (n : ℕ) {s : ℝ} (hs : 0 ≤ s) :
    Ypq (2 * hpSeq n) (2 * hqSeq n) (initPt n s) = Rpq (hpSeq n) (hqSeq n) (initPt n s) := by
  unfold Ypq; rw [Upq_initPt n hs]; simp

lemma Cpq_initPt (n : ℕ) {s : ℝ} (hs : 0 ≤ s) :
    Cpq (hpSeq n) (hqSeq n) (initPt n s) = 0 := by
  unfold Cpq; rw [Xpq_initPt n hs, zero_div]

/-- Existence of an initial point `z₀` on `{H = E_n}` strictly inside `BoxProp n` with `‖z₀‖ < 2 δ_n`. -/
lemma exists_initial_point (n : ℕ) :
    ∃ z₀ : PhaseSpace,
      ‖z₀‖ < 2 * deltaSeq n ∧
      ‖z₀‖ ≤ 1 / 4 ∧
      mainH z₀ = ESeq n ∧
      3 * (deltaSeq n) ^ 2 / 4 ≤ I2tilde n z₀ ∧
      I2tilde n z₀ ≤ 5 * (deltaSeq n) ^ 2 / 4 ∧
      |Ctilde n z₀| ≤ 1 / 4 ∧
      Rpq (hpSeq n) (hqSeq n) z₀ = Ypq (2 * hpSeq n) (2 * hqSeq n) z₀ ∧
      BoxProp n z₀ := by
  set δ := deltaSeq n
  set s_lo := ((hpSeq n : ℝ) / (hqSeq n : ℝ)) * δ ^ 2
  set s_hi := ((hpSeq n : ℝ) / (hqSeq n : ℝ)) * δ ^ 2 + 2 * ESeq n
  have hδpos : 0 < δ := deltaSeq_pos n
  have hδle : δ ≤ 1 / 16 := deltaSeq_le n
  have hEpos : 0 < ESeq n := ESeq_pos n
  have hElt : ESeq n < δ ^ 2 / 16 := ESeq_lt_delta_sq_div_sixteen n
  have hrat_lo := ratio_gt_half n
  have hrat_hi := ratio_le_three_fourths n
  have hslo_pos : 0 < s_lo := mul_pos (by linarith) (sq_pos_of_pos hδpos)
  have hslo_le_hi : s_lo ≤ s_hi := by linarith
  have hshi_le : s_hi ≤ δ ^ 2 := by nlinarith
  have hnorm_Icc : ∀ s ∈ Set.Icc s_lo s_hi, ‖initPt n s‖ ≤ (3 / 2) * δ := by
    intro s hs
    have hs0 : 0 ≤ s := by linarith [hs.1]
    refine norm_le_of_I1_I2_le (initPt n s) (by positivity) ?_ ?_
    · rw [I1_initPt n hs0]; nlinarith [hs.2]
    · rw [I2_initPt n s]; nlinarith
  have hball_Icc : ∀ s ∈ Set.Icc s_lo s_hi, initPt n s ∈ Metric.ball (0 : PhaseSpace) (1 / 2) := by
    intro s hs
    rw [Metric.mem_ball, dist_zero_right]
    linarith [hnorm_Icc s hs]
  have hcont : ContinuousOn (fun s => mainH (initPt n s)) (Set.Icc s_lo s_hi) :=
    analyticOnNhd_mainH.continuousOn.comp (continuous_initPt n).continuousOn hball_Icc
  -- Evaluate signs at endpoints `s_lo` and `s_hi`.
  have hval_lo : mainH (initPt n s_lo) ≤ ESeq n := by
    have hn := hnorm_Icc s_lo (Set.left_mem_Icc.mpr hslo_le_hi)
    have hn2 : ‖initPt n s_lo‖ ≤ 1 / 2 := by linarith
    have hDpos : 0 < denomH (initPt n s_lo) := by linarith [(denomH_bounds hn2).1]
    have hP := abs_le.mp (abs_P_le hn2)
    unfold mainH
    rw [div_le_iff₀ hDpos]
    unfold LAlpha denomH
    rw [I1_initPt n hslo_pos.le, I2_initPt n s_lo]
    have hEdef : alpha + ESeq n = (hpSeq n : ℝ) / (hqSeq n : ℝ) := by unfold ESeq; ring
    have : s_lo - alpha * δ ^ 2 - ESeq n * (1 + δ ^ 2 + P (initPt n s_lo)) =
        -ESeq n * (1 + P (initPt n s_lo)) := by
      dsimp only [s_lo]; rw [← hEdef]; ring
    nlinarith
  have hval_hi : ESeq n ≤ mainH (initPt n s_hi) := by
    have hn := hnorm_Icc s_hi (Set.right_mem_Icc.mpr hslo_le_hi)
    have hn2 : ‖initPt n s_hi‖ ≤ 1 / 2 := by linarith
    have hDpos : 0 < denomH (initPt n s_hi) := by linarith [(denomH_bounds hn2).1]
    have hP := abs_le.mp (abs_P_le hn2)
    unfold mainH
    rw [le_div_iff₀ hDpos]
    unfold LAlpha denomH
    rw [I1_initPt n (by linarith), I2_initPt n s_hi]
    have hEdef : alpha + ESeq n = (hpSeq n : ℝ) / (hqSeq n : ℝ) := by unfold ESeq; ring
    have : s_hi - alpha * δ ^ 2 - ESeq n * (1 + δ ^ 2 + P (initPt n s_hi)) =
        ESeq n * (1 - P (initPt n s_hi)) := by
      dsimp only [s_hi]; rw [← hEdef]; ring
    nlinarith
  obtain ⟨s₀, hs₀_mem, hs₀_eq⟩ := intermediate_value_Icc hslo_le_hi hcont ⟨hval_lo, hval_hi⟩
  set z₀ := initPt n s₀
  have hs₀_nn : 0 ≤ s₀ := by linarith [hs₀_mem.1]
  have hnorm_z₀ : ‖z₀‖ ≤ (3 / 2) * δ := hnorm_Icc s₀ hs₀_mem
  have hnorm_half : ‖z₀‖ ≤ 1 / 2 := by linarith
  have hI1_z₀ : I1 z₀ = s₀ := I1_initPt n hs₀_nn
  have hI2_z₀ : I2 z₀ = δ ^ 2 := I2_initPt n s₀
  have hI1_ge : δ ^ 2 / 8 ≤ I1 z₀ := by rw [hI1_z₀]; nlinarith [hs₀_mem.1]
  have hI2_ge : δ ^ 2 / 8 ≤ I2 z₀ := by rw [hI2_z₀]; nlinarith
  have hI2S := abs_le.mp (abs_poisson_I2_Sn_le n hnorm_half)
  have hI2t_lo : 3 * δ ^ 2 / 4 ≤ I2tilde n z₀ := by unfold I2tilde; rw [hI2_z₀]; linarith
  have hI2t_hi : I2tilde n z₀ ≤ 5 * δ ^ 2 / 4 := by unfold I2tilde; rw [hI2_z₀]; linarith
  have hCS := abs_poisson_Cpq_Sn_le n hnorm_half hI1_ge hI2_ge
  have hCt_le : |Ctilde n z₀| ≤ 1 / 4 := by
    unfold Ctilde; rw [Cpq_initPt n hs₀_nn, zero_sub, abs_neg]; exact hCS
  have hY_eq : Rpq (hpSeq n) (hqSeq n) z₀ = Ypq (2 * hpSeq n) (2 * hqSeq n) z₀ :=
    (Ypq_initPt n hs₀_nn).symm
  have hR_nn : 0 ≤ Rpq (hpSeq n) (hqSeq n) z₀ :=
    (pow_nonneg (by linarith) _).trans (Rpq_lower_bound hδpos hI1_ge hI2_ge)
  have hBox : BoxProp n z₀ := by
    refine ⟨hnorm_half, hs₀_eq, ?_, ?_, ?_, ?_⟩
    · nlinarith
    · have hδsq : δ ^ 2 ≤ 1 / 256 := by nlinarith
      linarith
    · linarith
    · linarith
  exact ⟨z₀, by linarith, by linarith, hs₀_eq, hI2t_lo, hI2t_hi, hCt_le, hY_eq, hBox⟩

/-- Globally bounded, globally Lipschitz clamped Hamiltonian vector field on `PhaseSpace`. -/
noncomputable def X_clip (z : PhaseSpace) : PhaseSpace :=
  hamiltonianField mainH (clampBox (3 / 8) z)

lemma contDiffOn_hamiltonianField_mainH :
    ContDiffOn ℝ 1 (hamiltonianField mainH) (Metric.ball (0 : PhaseSpace) (1 / 2)) := by
  have h2 : ContDiffOn ℝ 2 mainH (Metric.ball (0 : PhaseSpace) (1 / 2)) :=
    analyticOnNhd_mainH.contDiffOn Metric.isOpen_ball.uniqueDiffOn
  have hfd : ContDiffOn ℝ 1 (fderiv ℝ mainH) (Metric.ball (0 : PhaseSpace) (1 / 2)) :=
    h2.fderiv_of_isOpen Metric.isOpen_ball (by norm_num)
  have happ : ∀ v : PhaseSpace,
      ContDiffOn ℝ 1 (fun z => fderiv ℝ mainH z v) (Metric.ball (0 : PhaseSpace) (1 / 2)) := fun v =>
    (ContinuousLinearMap.apply ℝ ℝ v).contDiff.comp_contDiffOn hfd
  unfold hamiltonianField
  refine ContDiffOn.prodMk ?_ ?_
  · exact contDiffOn_pi.mpr fun i => happ (0, Pi.single i 1)
  · exact contDiffOn_pi.mpr fun i => (happ (Pi.single i 1, 0)).neg

lemma exists_X_clip_bounds :
    ∃ (L K : NNReal), (∀ z : PhaseSpace, ‖X_clip z‖ ≤ (L : ℝ)) ∧ LipschitzWith K X_clip := by
  have hsub : Metric.closedBall (0 : PhaseSpace) (3 / 8) ⊆ Metric.ball (0 : PhaseSpace) (1 / 2) :=
    Metric.closedBall_subset_ball (by norm_num)
  have hcomp : IsCompact (Metric.closedBall (0 : PhaseSpace) (3 / 8)) :=
    isCompact_closedBall 0 (3 / 8)
  have hX1 := contDiffOn_hamiltonianField_mainH
  have hcontX : ContinuousOn (hamiltonianField mainH) (Metric.closedBall (0 : PhaseSpace) (3 / 8)) :=
    hX1.continuousOn.mono hsub
  obtain ⟨CL, hCL⟩ := hcomp.exists_bound_of_continuousOn hcontX
  have hcontDX : ContinuousOn (fderiv ℝ (hamiltonianField mainH))
      (Metric.closedBall (0 : PhaseSpace) (3 / 8)) :=
    (hX1.continuousOn_fderiv_of_isOpen Metric.isOpen_ball (by norm_num)).mono hsub
  obtain ⟨CK, hCK⟩ := hcomp.exists_bound_of_continuousOn hcontDX
  let L : NNReal := ⟨max CL 1, by positivity⟩
  let K : NNReal := ⟨max CK 1, by positivity⟩
  have hL_bound : ∀ z : PhaseSpace, ‖X_clip z‖ ≤ (L : ℝ) := by
    intro z
    have hmem : clampBox (3 / 8) z ∈ Metric.closedBall (0 : PhaseSpace) (3 / 8) := by
      rw [Metric.mem_closedBall, dist_zero_right]; exact norm_clampBox_le (by norm_num) z
    exact (hCL _ hmem).trans (le_max_left CL 1)
  have hLipOn : LipschitzOnWith K (hamiltonianField mainH) (Metric.closedBall (0 : PhaseSpace) (3 / 8)) := by
    refine (convex_closedBall (0 : PhaseSpace) (3 / 8)).lipschitzOnWith_of_nnnorm_fderiv_le (𝕜 := ℝ) ?_ ?_
    · intro z hz
      exact (hX1.differentiableOn (by norm_num)).differentiableAt (Metric.isOpen_ball.mem_nhds (hsub hz))
    · intro z hz
      exact NNReal.coe_le_coe.mp ((hCK z hz).trans (le_max_left CK 1))
  have hLip : LipschitzWith K X_clip := by
    refine LipschitzWith.of_dist_le_mul fun x y => ?_
    have hx : clampBox (3 / 8) x ∈ Metric.closedBall (0 : PhaseSpace) (3 / 8) := by
      rw [Metric.mem_closedBall, dist_zero_right]; exact norm_clampBox_le (by norm_num) x
    have hy : clampBox (3 / 8) y ∈ Metric.closedBall (0 : PhaseSpace) (3 / 8) := by
      rw [Metric.mem_closedBall, dist_zero_right]; exact norm_clampBox_le (by norm_num) y
    have h1 := hLipOn.dist_le_mul _ hx _ hy
    have h2 : dist (clampBox (3 / 8) x) (clampBox (3 / 8) y) ≤ dist x y := by
      simpa using (lipschitzWith_clampBox (3 / 8)).dist_le_mul x y
    calc dist (X_clip x) (X_clip y)
        ≤ (K : ℝ) * dist (clampBox (3 / 8) x) (clampBox (3 / 8) y) := h1
      _ ≤ (K : ℝ) * dist x y := mul_le_mul_of_nonneg_left h2 K.coe_nonneg
  exact ⟨L, K, hL_bound, hLip⟩

/-- For each `n`, there is a Hamiltonian trajectory starting within `2 δ_n` of `0` and reaching `‖γ T‖ ≥ 1/8`. -/
lemma exists_escaping_orbit (n : ℕ) :
    ∃ T > 0, ∃ γ : ℝ → PhaseSpace,
      ‖γ 0‖ < 2 * deltaSeq n ∧ (1 / 8 : ℝ) ≤ ‖γ T‖ ∧
      ∀ t ∈ Set.Icc 0 T,
        γ t ∈ Metric.ball (0 : PhaseSpace) (1 / 2) ∧
        HasDerivWithinAt γ (hamiltonianField mainH (γ t)) (Set.Icc 0 T) t := by
  obtain ⟨z₀, hz₀_small, hz₀_q, hz₀_H, hz₀_I2_lo, hz₀_I2_hi, hz₀_Ct, hz₀_Y, hz₀_Box⟩ :=
    exists_initial_point n
  obtain ⟨L, K, hL_bound, hLip⟩ := exists_X_clip_bounds
  set c : ℝ := ESeq n * MSeq n
  have hc_pos : 0 < c := mul_pos (ESeq_pos n) (MSeq_pos n)
  set Tmax : ℝ := 1 / c
  have hTmax_pos : 0 < Tmax := by positivity
  let a : NNReal := ⟨(L : ℝ) * Tmax + 1, by positivity⟩
  have hPL : IsPicardLindelof (fun _ => X_clip) (tmin := 0) (tmax := Tmax)
      ⟨0, ⟨le_rfl, hTmax_pos.le⟩⟩ z₀ a 0 L K := by
    refine IsPicardLindelof.of_time_independent (fun x _ => hL_bound x) hLip.lipschitzOnWith ?_
    simp only [sub_zero, max_eq_left hTmax_pos.le, NNReal.coe_zero]
    change (L : ℝ) * Tmax ≤ (L : ℝ) * Tmax + 1
    linarith
  obtain ⟨γ, hγ0, hγ_deriv⟩ := hPL.exists_eq_forall_mem_Icc_hasDerivWithinAt₀
  have hγ_cont : ContinuousOn γ (Set.Icc 0 Tmax) := fun t ht => (hγ_deriv t ht).continuousWithinAt
  -- Define the maximal trapping time `tstar` inside the safe box.
  let InSafe (t : ℝ) : Prop :=
    ‖γ t‖ ≤ 3 / 8 ∧
    (deltaSeq n) ^ 2 / 2 ≤ I2tilde n (γ t) ∧
    I2tilde n (γ t) ≤ 1 / 36 ∧
    |Ctilde n (γ t)| ≤ 1 / 2 ∧
    Rpq (hpSeq n) (hqSeq n) (γ t) / 2 ≤ Ypq (2 * hpSeq n) (2 * hqSeq n) (γ t)
  let S : Set ℝ := {s ∈ Set.Icc 0 Tmax | ∀ t ∈ Set.Icc 0 s, InSafe t}
  have h0_InSafe : InSafe 0 := by
    dsimp only [InSafe]; rw [hγ0]
    exact ⟨by linarith, hz₀_Box.2.2.1, hz₀_Box.2.2.2.1, hz₀_Box.2.2.2.2.1, hz₀_Box.2.2.2.2.2⟩
  have h0_mem : (0 : ℝ) ∈ S :=
    ⟨⟨le_rfl, hTmax_pos.le⟩, fun t ht => by
      have : t = 0 := le_antisymm ht.2 ht.1
      rw [this]; exact h0_InSafe⟩
  have hS_bdd : BddAbove S := ⟨Tmax, fun s hs => hs.1.2⟩
  set tstar : ℝ := sSup S
  have htstar_nonneg : 0 ≤ tstar := le_csSup hS_bdd h0_mem
  have htstar_le : tstar ≤ Tmax := csSup_le ⟨0, h0_mem⟩ fun s hs => hs.1.2
  have htstar_mem_Icc : tstar ∈ Set.Icc 0 Tmax := ⟨htstar_nonneg, htstar_le⟩
  -- Every `t ∈ [0, tstar)` satisfies `InSafe t`.
  have hIco_safe : ∀ t ∈ Set.Ico 0 tstar, InSafe t := by
    intro t ht
    obtain ⟨s, hs, hts⟩ := exists_lt_of_lt_csSup ⟨0, h0_mem⟩ ht.2
    exact hs.2 t ⟨ht.1, hts.le⟩
  -- Continuity of `I2tilde`, `Ypq`, `Rpq` everywhere on `PhaseSpace`.
  have hcont_I2t : Continuous (I2tilde n) :=
    continuous_iff_continuousAt.mpr fun w => (differentiableAt_I2tilde n w).continuousAt
  have hcont_YR : Continuous (fun w => Rpq (hpSeq n) (hqSeq n) w / 2 - Ypq (2 * hpSeq n) (2 * hqSeq n) w) :=
    ((contDiff_Rpq _ _).continuous.div_const 2).sub (contDiff_Ypq _ _).continuous
  -- Step 1: Pass `‖γ t‖ ≤ 3/8`, `I2tilde ∈ [δ^2/2, 1/36]`, `Y_n ≥ R_n/2` to `tstar`.
  have hsub_tstar : Set.Icc 0 tstar ⊆ Set.Icc 0 Tmax := Set.Icc_subset_Icc_right htstar_le
  have hnorm_tstar : ‖γ tstar‖ ≤ 3 / 8 := by
    rcases eq_or_lt_of_le htstar_nonneg with h0 | hpos
    · rw [← h0]; exact h0_InSafe.1
    · exact le_of_forall_Ico_le (g := fun t => ‖γ t‖) hpos
        ((continuous_norm.comp_continuousOn hγ_cont).mono hsub_tstar tstar (Set.right_mem_Icc.mpr htstar_nonneg))
        (fun t ht => (hIco_safe t ht).1)
  have hI2t_lo_tstar : (deltaSeq n) ^ 2 / 2 ≤ I2tilde n (γ tstar) := by
    rcases eq_or_lt_of_le htstar_nonneg with h0 | hpos
    · rw [← h0]; exact h0_InSafe.2.1
    · exact ge_of_forall_Ico_ge (g := fun t => I2tilde n (γ t)) hpos
        ((hcont_I2t.comp_continuousOn hγ_cont).mono hsub_tstar tstar (Set.right_mem_Icc.mpr htstar_nonneg))
        (fun t ht => (hIco_safe t ht).2.1)
  have hI2t_hi_tstar : I2tilde n (γ tstar) ≤ 1 / 36 := by
    rcases eq_or_lt_of_le htstar_nonneg with h0 | hpos
    · rw [← h0]; exact h0_InSafe.2.2.1
    · exact le_of_forall_Ico_le (g := fun t => I2tilde n (γ t)) hpos
        ((hcont_I2t.comp_continuousOn hγ_cont).mono hsub_tstar tstar (Set.right_mem_Icc.mpr htstar_nonneg))
        (fun t ht => (hIco_safe t ht).2.2.1)
  have hYR_tstar : Rpq (hpSeq n) (hqSeq n) (γ tstar) / 2 ≤ Ypq (2 * hpSeq n) (2 * hqSeq n) (γ tstar) := by
    rcases eq_or_lt_of_le htstar_nonneg with h0 | hpos
    · rw [← h0]; exact h0_InSafe.2.2.2.2
    · have hle := le_of_forall_Ico_le
        (g := fun t => Rpq (hpSeq n) (hqSeq n) (γ t) / 2 - Ypq (2 * hpSeq n) (2 * hqSeq n) (γ t)) hpos
        ((hcont_YR.comp_continuousOn hγ_cont).mono hsub_tstar tstar (Set.right_mem_Icc.mpr htstar_nonneg))
        (c := 0) (fun t ht => by linarith [(hIco_safe t ht).2.2.2.2])
      linarith
  -- Step 2: On `[0, tstar]`, `‖γ t‖ ≤ 3/8`, so `γ` solves the TRUE Hamiltonian ODE and preserves `H = E_n`.
  have hnorm_Icc_tstar : ∀ t ∈ Set.Icc 0 tstar, ‖γ t‖ ≤ 3 / 8 := by
    intro t ht
    rcases eq_or_lt_of_le ht.2 with rfl | hlt
    · exact hnorm_tstar
    · exact (hIco_safe t ⟨ht.1, hlt⟩).1
  have hγ_true : ∀ t ∈ Set.Icc 0 tstar,
      HasDerivWithinAt γ (hamiltonianField mainH (γ t)) (Set.Icc 0 tstar) t := by
    intro t ht
    have h1 := (hγ_deriv t (hsub_tstar ht)).mono hsub_tstar
    have hclip : X_clip (γ t) = hamiltonianField mainH (γ t) := by
      unfold X_clip; rw [clampBox_eq_self (hnorm_Icc_tstar t ht)]
    rwa [hclip] at h1
  have hH_const : ∀ t ∈ Set.Icc 0 tstar, mainH (γ t) = ESeq n := by
    intro t ht
    have hball : ∀ u ∈ Set.Icc 0 tstar, γ u ∈ Metric.ball (0 : PhaseSpace) (1 / 2) := fun u hu => by
      rw [Metric.mem_ball, dist_zero_right]; linarith [hnorm_Icc_tstar u hu]
    have hdiffH : ∀ u ∈ Set.Icc 0 tstar, DifferentiableAt ℝ mainH (γ u) := fun u hu =>
      (analyticOnNhd_mainH (γ u) (hball u hu)).differentiableAt
    rw [hamiltonian_const_on_Icc hγ_true hdiffH ht, hγ0, hz₀_H]
  -- Step 3: At `tstar`, `I1 (γ tstar) > 0` and `I2 (γ tstar) > 0`, so `Ctilde` is continuous at `γ tstar`,
  -- hence `|Ctilde n (γ tstar)| ≤ 1/2`!
  have hI12_tstar : (deltaSeq n) ^ 2 / 8 ≤ I1 (γ tstar) ∧ (deltaSeq n) ^ 2 / 4 ≤ I2 (γ tstar) := by
    have hzn : ‖γ tstar‖ ≤ 1 / 2 := by linarith
    have hS := abs_le.mp (abs_poisson_I2_Sn_le n hzn)
    have hI2_lo : (deltaSeq n) ^ 2 / 4 ≤ I2 (γ tstar) := by unfold I2tilde at hI2t_lo_tstar; linarith
    have hDne : denomH (γ tstar) ≠ 0 := by linarith [(denomH_bounds hzn).1]
    have hL : LAlpha (γ tstar) = ESeq n * denomH (γ tstar) :=
      (div_eq_iff hDne).mp (hH_const tstar (Set.right_mem_Icc.mpr htstar_nonneg))
    have hEdef : alpha + ESeq n = (hpSeq n : ℝ) / (hqSeq n : ℝ) := by unfold ESeq; ring
    have hI1_eq : I1 (γ tstar) = ((hpSeq n : ℝ) / (hqSeq n : ℝ)) * I2 (γ tstar) + ESeq n * (1 + P (γ tstar)) := by
      unfold LAlpha denomH at hL
      linarith [show (alpha + ESeq n) * I2 (γ tstar) = ((hpSeq n : ℝ) / (hqSeq n : ℝ)) * I2 (γ tstar) by rw [hEdef]]
    have hP := abs_le.mp (abs_P_le hzn)
    have hrat := ratio_gt_half n
    have hEpos := ESeq_pos n
    refine ⟨?_, hI2_lo⟩
    rw [hI1_eq]
    have : 0 ≤ ESeq n * (1 + P (γ tstar)) := mul_nonneg hEpos.le (by linarith)
    nlinarith
  have hI1_tstar_pos : 0 < I1 (γ tstar) := lt_of_lt_of_le (by have := deltaSeq_pos n; positivity) hI12_tstar.1
  have hI2_tstar_pos : 0 < I2 (γ tstar) := lt_of_lt_of_le (by have := deltaSeq_pos n; positivity) hI12_tstar.2
  have hCt_diff_tstar : DifferentiableAt ℝ (Ctilde n) (γ tstar) :=
    differentiableAt_Ctilde n hI1_tstar_pos.ne' hI2_tstar_pos.ne'
  have hCt_cont_tstar : ContinuousWithinAt (fun t => Ctilde n (γ t)) (Set.Icc 0 Tmax) tstar :=
    hCt_diff_tstar.continuousAt.comp_continuousWithinAt (hγ_cont tstar htstar_mem_Icc)
  have hCt_tstar : |Ctilde n (γ tstar)| ≤ 1 / 2 := by
    rcases eq_or_lt_of_le htstar_nonneg with h0 | hpos
    · rw [← h0]; exact h0_InSafe.2.2.2.1
    · exact le_of_forall_Ico_le (g := fun t => |Ctilde n (γ t)|) hpos
        ((continuous_abs.continuousAt.comp_continuousWithinAt hCt_cont_tstar).mono hsub_tstar)
        (fun t ht => (hIco_safe t ht).2.2.2.1)
  -- Therefore `BoxProp n (γ t)` holds for ALL `t ∈ [0, tstar]`!
  have hBox_Icc : ∀ t ∈ Set.Icc 0 tstar, BoxProp n (γ t) := by
    intro t ht
    have hs : InSafe t := by
      rcases eq_or_lt_of_le ht.2 with rfl | hlt
      · exact ⟨hnorm_tstar, hI2t_lo_tstar, hI2t_hi_tstar, hCt_tstar, hYR_tstar⟩
      · exact hIco_safe t ⟨ht.1, hlt⟩
    exact ⟨by linarith [hs.1], hH_const t ht, hs.2.1, hs.2.2.1, hs.2.2.2.1, hs.2.2.2.2⟩
  -- Step 4: Drift lower bound `I2tilde(γ tstar) ≥ I2tilde(γ 0) + c * tstar`.
  have hdrift : I2tilde n (γ 0) + c * tstar ≤ I2tilde n (γ tstar) := by
    refine sub_ge_mul_of_hasDerivWithinAt_ge htstar_nonneg
      (fun t ht => hasDerivWithinAt_comp_hamiltonian (hγ_true t ht) (differentiableAt_I2tilde n (γ t)))
      (fun t ht => poisson_I2tilde_mainH_ge (hBox_Icc t ht))
  have htstar_lt_Tmax : tstar < Tmax := by
    by_contra hge
    push Not at hge
    have heq : tstar = Tmax := le_antisymm htstar_le hge
    rw [heq] at hdrift hI2t_hi_tstar
    have hcT : c * Tmax = 1 := mul_one_div_cancel hc_pos.ne'
    have h0pos : 0 < I2tilde n (γ 0) := by
      rw [hγ0]; have := deltaSeq_pos n; nlinarith
    linarith
  -- Step 5: Prove `I2tilde n (γ tstar) = 1 / 36` by ruling out `< 1 / 36`!
  have hI2t_eq_top : I2tilde n (γ tstar) = 1 / 36 := by
    by_contra hne
    have hI2t_lt_top : I2tilde n (γ tstar) < 1 / 36 := lt_of_le_of_ne hI2t_hi_tstar hne
    have hBox_ts : BoxProp n (γ tstar) := hBox_Icc tstar (Set.right_mem_Icc.mpr htstar_nonneg)
    have hnorm_lt : ‖γ tstar‖ < 3 / 8 := lt_of_le_of_lt (box_norm_le_quarter hBox_ts) (by norm_num)
    have hI2t_gt_lo : (deltaSeq n) ^ 2 / 2 < I2tilde n (γ tstar) := by
      have h0gt : (deltaSeq n) ^ 2 / 2 < I2tilde n (γ 0) := by
        rw [hγ0]; have := deltaSeq_pos n; nlinarith
      have hct_nn : 0 ≤ c * tstar := mul_nonneg hc_pos.le htstar_nonneg
      linarith
    have hYR_lt : Rpq (hpSeq n) (hqSeq n) (γ tstar) / 2 - Ypq (2 * hpSeq n) (2 * hqSeq n) (γ tstar) < 0 := by
      linarith [box_Ypq_strict hBox_ts]
    -- Right intervals where each strict inequality persists by continuity:
    obtain ⟨η1, hη1, hη1T, h1_ok⟩ := exists_Icc_lt_of_continuousWithinAt htstar_nonneg htstar_lt_Tmax
      (continuous_norm.continuousAt.comp_continuousWithinAt (hγ_cont tstar htstar_mem_Icc)) hnorm_lt
    obtain ⟨η2, hη2, hη2T, h2_ok⟩ := exists_Icc_gt_of_continuousWithinAt htstar_nonneg htstar_lt_Tmax
      (hcont_I2t.continuousAt.comp_continuousWithinAt (hγ_cont tstar htstar_mem_Icc)) hI2t_gt_lo
    obtain ⟨η3, hη3, hη3T, h3_ok⟩ := exists_Icc_lt_of_continuousWithinAt htstar_nonneg htstar_lt_Tmax
      (hcont_I2t.continuousAt.comp_continuousWithinAt (hγ_cont tstar htstar_mem_Icc)) hI2t_lt_top
    obtain ⟨η4, hη4, hη4T, h4_ok⟩ := exists_Icc_lt_of_continuousWithinAt htstar_nonneg htstar_lt_Tmax
      (hcont_YR.continuousAt.comp_continuousWithinAt (hγ_cont tstar htstar_mem_Icc)) hYR_lt
    -- Right interval where `|Ctilde n (γ t)| ≤ 1 / 2` persists (using inward wall derivative if on boundary):
    have h5_exists : ∃ η5 > 0, tstar + η5 ≤ Tmax ∧
        ∀ t ∈ Set.Icc tstar (tstar + η5), |Ctilde n (γ t)| ≤ 1 / 2 := by
      by_cases hlt : |Ctilde n (γ tstar)| < 1 / 2
      · obtain ⟨η5, hη5, hη5T, hok⟩ := exists_Icc_lt_of_continuousWithinAt htstar_nonneg htstar_lt_Tmax
          (continuous_abs.continuousAt.comp_continuousWithinAt hCt_cont_tstar) hlt
        exact ⟨η5, hη5, hη5T, fun t ht => (hok t ht).le⟩
      · have habs_eq : |Ctilde n (γ tstar)| = 1 / 2 := le_antisymm hCt_tstar (not_lt.mp hlt)
        -- At `tstar`, `γ` has derivative `hamiltonianField mainH (γ tstar)` within `Icc 0 Tmax`!
        have hγ_ts_H : HasDerivWithinAt γ (hamiltonianField mainH (γ tstar)) (Set.Icc 0 Tmax) tstar := by
          have h1 := hγ_deriv tstar htstar_mem_Icc
          have hclip : X_clip (γ tstar) = hamiltonianField mainH (γ tstar) := by
            unfold X_clip; rw [clampBox_eq_self hnorm_tstar]
          rwa [hclip] at h1
        have hCt_deriv : HasDerivWithinAt (fun t => Ctilde n (γ t))
            (poisson (Ctilde n) mainH (γ tstar)) (Set.Icc 0 Tmax) tstar :=
          hasDerivWithinAt_comp_hamiltonian hγ_ts_H hCt_diff_tstar
        rcases eq_or_eq_neg_of_abs_eq habs_eq with hpos_wall | hneg_wall
        · have hd_neg : poisson (Ctilde n) mainH (γ tstar) < 0 :=
            poisson_Ctilde_mainH_neg hBox_ts hpos_wall
          obtain ⟨ηa, hηa, hηaT, ha_ok⟩ :=
            exists_Ioo_lt_of_hasDerivWithinAt_neg htstar_nonneg htstar_lt_Tmax hCt_deriv hd_neg
          obtain ⟨ηb, hηb, hηbT, hb_ok⟩ :=
            exists_Icc_gt_of_continuousWithinAt htstar_nonneg htstar_lt_Tmax hCt_cont_tstar
              (c := -(1 / 2)) (by linarith)
          refine ⟨min (ηa / 2) ηb, lt_min (by linarith) hηb,
            by linarith [min_le_right (ηa / 2) ηb], fun t ht => ?_⟩
          rw [abs_le]
          refine ⟨(hb_ok t ⟨ht.1, by linarith [ht.2, min_le_right (ηa / 2) ηb]⟩).le, ?_⟩
          rcases eq_or_lt_of_le ht.1 with rfl | hgt
          · linarith
          · have hlt_a : t < tstar + ηa := by linarith [ht.2, min_le_left (ηa / 2) ηb]
            have := ha_ok t ⟨hgt, hlt_a⟩
            linarith
        · have hd_pos : 0 < poisson (Ctilde n) mainH (γ tstar) :=
            poisson_Ctilde_mainH_pos hBox_ts hneg_wall
          obtain ⟨ηa, hηa, hηaT, ha_ok⟩ :=
            exists_Ioo_gt_of_hasDerivWithinAt_pos htstar_nonneg htstar_lt_Tmax hCt_deriv hd_pos
          obtain ⟨ηb, hηb, hηbT, hb_ok⟩ :=
            exists_Icc_lt_of_continuousWithinAt htstar_nonneg htstar_lt_Tmax hCt_cont_tstar
              (c := 1 / 2) (by linarith)
          refine ⟨min (ηa / 2) ηb, lt_min (by linarith) hηb,
            by linarith [min_le_right (ηa / 2) ηb], fun t ht => ?_⟩
          rw [abs_le]
          refine ⟨?_, (hb_ok t ⟨ht.1, by linarith [ht.2, min_le_right (ηa / 2) ηb]⟩).le⟩
          rcases eq_or_lt_of_le ht.1 with rfl | hgt
          · linarith
          · have hlt_a : t < tstar + ηa := by linarith [ht.2, min_le_left (ηa / 2) ηb]
            have := ha_ok t ⟨hgt, hlt_a⟩
            linarith
    obtain ⟨η5, hη5, hη5T, h5_ok⟩ := h5_exists
    set η := min η1 (min η2 (min η3 (min η4 η5)))
    have hη_pos : 0 < η := lt_min hη1 (lt_min hη2 (lt_min hη3 (lt_min hη4 hη5)))
    have hη_le1 : η ≤ η1 := min_le_left _ _
    have hη_le2 : η ≤ η2 := (min_le_right _ _).trans (min_le_left _ _)
    have hη_le3 : η ≤ η3 := (min_le_right _ _).trans ((min_le_right _ _).trans (min_le_left _ _))
    have hη_le4 : η ≤ η4 := (min_le_right _ _).trans ((min_le_right _ _).trans ((min_le_right _ _).trans (min_le_left _ _)))
    have hη_le5 : η ≤ η5 := (min_le_right _ _).trans ((min_le_right _ _).trans ((min_le_right _ _).trans (min_le_right _ _)))
    have hmem_S : tstar + η ∈ S := by
      refine ⟨⟨by linarith, by linarith⟩, fun t ht => ?_⟩
      rcases le_total t tstar with hle | hge
      · have hB := hBox_Icc t ⟨ht.1, hle⟩
        exact ⟨by linarith [box_norm_le_quarter hB], hB.2.2.1, hB.2.2.2.1, hB.2.2.2.2.1, hB.2.2.2.2.2⟩
      · refine ⟨(h1_ok t ⟨hge, by linarith [ht.2]⟩).le,
                (h2_ok t ⟨hge, by linarith [ht.2]⟩).le,
                (h3_ok t ⟨hge, by linarith [ht.2]⟩).le,
                h5_ok t ⟨hge, by linarith [ht.2]⟩, ?_⟩
        have := h4_ok t ⟨hge, by linarith [ht.2]⟩
        simp only [Function.comp_apply] at this
        linarith
    have hle_ts : tstar + η ≤ tstar := le_csSup hS_bdd hmem_S
    linarith
  -- Step 6: Conclude `0 < tstar`, `1/8 ≤ ‖γ tstar‖`, and the trajectory solves the ODE inside `ball 0 (1/2)`.
  have htstar_pos : 0 < tstar := by
    refine lt_of_le_of_ne htstar_nonneg fun h0 => ?_
    rw [← h0, hγ0] at hI2t_eq_top
    have hδsq : (deltaSeq n) ^ 2 ≤ 1 / 256 := by have := deltaSeq_pos n; have := deltaSeq_le n; nlinarith
    linarith
  have hnorm_escape : (1 / 8 : ℝ) ≤ ‖γ tstar‖ := by
    refine le_norm_of_sq_le_I2 (γ tstar) ?_
    have hS := abs_le.mp (abs_poisson_I2_Sn_le n (z := γ tstar) (by linarith))
    have hδsq : (deltaSeq n) ^ 2 ≤ 1 / 256 := by have := deltaSeq_pos n; have := deltaSeq_le n; nlinarith
    have hI2t : I2tilde n (γ tstar) = I2 (γ tstar) - poisson I2 (Sn n) (γ tstar) := rfl
    linarith
  refine ⟨tstar, htstar_pos, γ, by rw [hγ0]; exact hz₀_small, hnorm_escape, fun t ht => ⟨?_, hγ_true t ht⟩⟩
  rw [Metric.mem_ball, dist_zero_right]
  linarith [hnorm_Icc_tstar t ht]

lemma unstableOn_mainH : UnstableOn mainH (1 / 2) := by
  refine ⟨1 / 8, ⟨by norm_num, by norm_num⟩, fun δ hδ => ?_⟩
  set n : ℕ := Nat.ceil (1 / (4 * δ))
  have hsmall : 2 * deltaSeq n < δ := by
    unfold deltaSeq
    have hn : 1 / (4 * δ) ≤ (n : ℝ) := Nat.le_ceil _
    have hrew : 2 * (1 / (8 * ((n : ℝ) + 2))) = 1 / (4 * ((n : ℝ) + 2)) := by
      field_simp [show (4 : ℝ) * ((n : ℝ) + 2) ≠ 0 by positivity,
                  show (8 : ℝ) * ((n : ℝ) + 2) ≠ 0 by positivity]
      ring
    rw [hrew, div_lt_iff₀ (by positivity : (0 : ℝ) < 4 * ((n : ℝ) + 2))]
    have h1 : 1 ≤ (n : ℝ) * (4 * δ) := (div_le_iff₀ (by positivity : (0 : ℝ) < 4 * δ)).mp hn
    nlinarith
  obtain ⟨T, hTpos, γ, hγ0, hγT, hγ_ode⟩ := exists_escaping_orbit n
  exact ⟨T, hTpos, γ, hγ0.trans hsmall, hγT, hγ_ode⟩

end PC000701Proof

open PC000701 in
theorem unstable_nonresonant_elliptic_equilibrium :
    ∃ (r : ℝ) (H : PhaseSpace → ℝ) (ω : Fin 2 → ℝ),
      0 < r ∧ AnalyticOnNhd ℝ H (Metric.ball (0 : PhaseSpace) r) ∧
      fderiv ℝ H (0 : PhaseSpace) = 0 ∧ HasOscillatorHessian H ω ∧
      Nonresonant ω ∧ UnstableOn H r :=
  ⟨1 / 2, PC000701Proof.mainH, ![1, -PC000701Proof.alpha],
    by norm_num,
    PC000701Proof.analyticOnNhd_mainH,
    PC000701Proof.fderiv_mainH_zero,
    PC000701Proof.hasOscillatorHessian_mainH,
    PC000701Proof.nonresonant_omega,
    PC000701Proof.unstableOn_mainH⟩
