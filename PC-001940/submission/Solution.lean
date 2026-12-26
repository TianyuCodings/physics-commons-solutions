import Mathlib

open Matrix
open scoped BigOperators ComplexOrder

namespace ElectromagneticQCQP

noncomputable section

abbrev Polarization (n : ℕ) := Fin n → ℂ
abbrev ResponseMatrix (n : ℕ) := Matrix (Fin n) (Fin n) ℂ

/-- The residual of complex power balance in pixel `i`. Its real and imaginary parts both vanish. -/
def localPowerResidual {n : ℕ} (U : ResponseMatrix n) (b x : Polarization n)
    (i : Fin n) : ℂ :=
  star (x i) * (b i - (U *ᵥ x) i)

/-- Extinguished power with the common positive conversion factor absorbed into the units. -/
def extinction {n : ℕ} (b x : Polarization n) : ℝ :=
  (∑ i : Fin n, star (b i) * x i).im

def lagrangian {n : ℕ} (U : ResponseMatrix n) (b μ x : Polarization n) : ℝ :=
  extinction b x + (∑ i : Fin n, star (μ i) * localPowerResidual U b x i).re

/-- `none` indexes the constant coordinate of the homogenized polarization. -/
abbrev LiftedMatrix (n : ℕ) := Matrix (Option (Fin n)) (Option (Fin n)) ℂ

def LiftedFeasible {n : ℕ} (U : ResponseMatrix n) (b : Polarization n)
    (Y : LiftedMatrix n) : Prop :=
  Y.PosSemidef ∧ Y none none = 1 ∧
    ∀ i : Fin n, b i * Y none (some i) = ∑ j : Fin n, U i j * Y (some j) (some i)

def liftedExtinction {n : ℕ} (b : Polarization n) (Y : LiftedMatrix n) : ℝ :=
  (∑ i : Fin n, star (b i) * Y (some i) none).im

def offDiagonalRowSum {n : ℕ} (U : ResponseMatrix n) (i : Fin n) : ℝ :=
  ∑ j ∈ Finset.univ.erase i, ‖U i j‖

end

end ElectromagneticQCQP

namespace WeakCouplingProof

open ElectromagneticQCQP

noncomputable section

private lemma re_half_add_star (z : ℂ) : ((1 / 2 : ℂ) * (z + star z)).re = z.re := by
  simp [Complex.add_re, Complex.mul_re]
  ring

private lemma re_I_mul_star (z : ℂ) : (Complex.I * star z).re = z.im := by
  simp [Complex.mul_re]

private lemma re_star_mul_I_mul (b x : ℂ) : (star x * (Complex.I * b)).re = (star b * x).im := by
  have h : star x * (Complex.I * b) = Complex.I * star (star b * x) := by
    simp [star_mul]
    ring
  rw [h, re_I_mul_star]

private lemma re_I_mul_mul_star (b y : ℂ) : (Complex.I * b * star y).re = (star b * y).im := by
  have h : Complex.I * b * star y = Complex.I * star (star b * y) := by
    simp [star_mul]
    ring
  rw [h, re_I_mul_star]

private lemma diag_dom_linfty_bound {n : ℕ} (hn : 0 < n) {η : ℝ} (hη : η < 1)
    {W : ResponseMatrix n}
    (hdiag : ∀ i : Fin n, 1 ≤ ‖W i i‖)
    (hoff : ∀ i : Fin n, offDiagonalRowSum W i ≤ η)
    {v : Polarization n} {C : ℝ}
    (hv : ∀ i : Fin n, ‖(W *ᵥ v) i‖ ≤ C) :
    ∀ i : Fin n, ‖v i‖ ≤ C / (1 - η) := by
  have : Nonempty (Fin n) := ⟨⟨0, hn⟩⟩
  obtain ⟨i₀, -, hi₀⟩ :=
    Finset.exists_max_image Finset.univ (fun i : Fin n => ‖v i‖) Finset.univ_nonempty
  have hsplit : (W *ᵥ v) i₀ = W i₀ i₀ * v i₀ + ∑ j ∈ Finset.univ.erase i₀, W i₀ j * v j := by
    simp only [mulVec, dotProduct]
    rw [← Finset.add_sum_erase Finset.univ (fun j => W i₀ j * v j) (Finset.mem_univ i₀)]
  have h1 : ‖W i₀ i₀ * v i₀‖ ≤ C + η * ‖v i₀‖ := by
    have heq : W i₀ i₀ * v i₀ = (W *ᵥ v) i₀ - ∑ j ∈ Finset.univ.erase i₀, W i₀ j * v j := by
      rw [hsplit]
      ring
    calc ‖W i₀ i₀ * v i₀‖
        = ‖(W *ᵥ v) i₀ - ∑ j ∈ Finset.univ.erase i₀, W i₀ j * v j‖ := by rw [heq]
      _ ≤ ‖(W *ᵥ v) i₀‖ + ‖∑ j ∈ Finset.univ.erase i₀, W i₀ j * v j‖ := norm_sub_le _ _
      _ ≤ C + ∑ j ∈ Finset.univ.erase i₀, ‖W i₀ j * v j‖ :=
          add_le_add (hv i₀) (norm_sum_le _ _)
      _ = C + ∑ j ∈ Finset.univ.erase i₀, ‖W i₀ j‖ * ‖v j‖ := by
          simp_rw [norm_mul]
      _ ≤ C + ∑ j ∈ Finset.univ.erase i₀, ‖W i₀ j‖ * ‖v i₀‖ := by
          gcongr with j hj
          exact hi₀ j (Finset.mem_univ j)
      _ = C + offDiagonalRowSum W i₀ * ‖v i₀‖ := by
          rw [← Finset.sum_mul, offDiagonalRowSum]
      _ ≤ C + η * ‖v i₀‖ := by
          gcongr
          exact hoff i₀
  have h2 : ‖v i₀‖ ≤ ‖W i₀ i₀ * v i₀‖ := by
    rw [norm_mul]
    calc ‖v i₀‖ = 1 * ‖v i₀‖ := (one_mul _).symm
      _ ≤ ‖W i₀ i₀‖ * ‖v i₀‖ := by gcongr; exact hdiag i₀
  have h3 : (1 - η) * ‖v i₀‖ ≤ C := by linarith
  have h4 : ‖v i₀‖ ≤ C / (1 - η) := (le_div_iff₀ (by linarith)).2 (by linarith)
  intro i
  exact le_trans (hi₀ i (Finset.mem_univ i)) h4

private lemma diag_dom_exists_mulVec_eq {n : ℕ} (hn : 0 < n) {η : ℝ} (hη : η < 1)
    {W : ResponseMatrix n}
    (hdiag : ∀ i : Fin n, 1 ≤ ‖W i i‖)
    (hoff : ∀ i : Fin n, offDiagonalRowSum W i ≤ η)
    (rhs : Polarization n) :
    ∃ v : Polarization n, W *ᵥ v = rhs := by
  have hinj : Function.Injective (Matrix.mulVecLin W) := by
    intro v₁ v₂ h
    have hzero : W *ᵥ (v₁ - v₂) = 0 := by
      simp only [Matrix.mulVecLin_apply] at h
      rw [Matrix.mulVec_sub, h, sub_self]
    have hbound := diag_dom_linfty_bound hn hη hdiag hoff (v := v₁ - v₂) (C := 0) (by
      intro i
      simp [hzero])
    ext i
    have hi := hbound i
    rw [zero_div] at hi
    have hnorm0 : ‖v₁ i - v₂ i‖ = 0 := le_antisymm hi (norm_nonneg _)
    exact sub_eq_zero.mp (norm_eq_zero.mp hnorm0)
  have hsurj : Function.Surjective (Matrix.mulVecLin W) :=
    LinearMap.injective_iff_surjective.mp hinj
  obtain ⟨v, hv⟩ := hsurj rhs
  exact ⟨v, hv⟩

private lemma hermitian_diag_dom_posSemidef {n : ℕ} {A : ResponseMatrix n}
    (hH : A.IsHermitian)
    (hdom : ∀ i : Fin n, offDiagonalRowSum A i ≤ (A i i).re) :
    A.PosSemidef := by
  refine Matrix.PosSemidef.of_dotProduct_mulVec_nonneg hH fun v => ?_
  rw [Complex.nonneg_iff]
  have hstar_eq : star (star v ⬝ᵥ (A *ᵥ v)) = star v ⬝ᵥ (A *ᵥ v) := by
    simp only [dotProduct, mulVec, Finset.mul_sum, star_sum, star_mul, star_star, Pi.star_apply]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => ?_
    have hAij : star (A j i) = A i j := congr_fun (congr_fun hH i) j
    rw [hAij]
    ring
  have him : (star v ⬝ᵥ (A *ᵥ v)).im = 0 := by
    have h := congr_arg Complex.im hstar_eq
    simp only [Complex.star_def, Complex.conj_im] at h
    linarith
  refine ⟨?_, him.symm⟩
  have hsplit : star v ⬝ᵥ (A *ᵥ v) =
      (∑ i : Fin n, star (v i) * (A i i * v i)) +
      ∑ i : Fin n, ∑ j ∈ Finset.univ.erase i, star (v i) * (A i j * v j) := by
    simp only [dotProduct, mulVec, Pi.star_apply, Finset.mul_sum]
    rw [← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [← Finset.add_sum_erase Finset.univ (fun j => star (v i) * (A i j * v j))
      (Finset.mem_univ i)]
  have hdiag_re : (∑ i : Fin n, star (v i) * (A i i * v i)).re =
      ∑ i : Fin n, (A i i).re * ‖v i‖ ^ 2 := by
    rw [Complex.re_sum]
    refine Finset.sum_congr rfl fun i _ => ?_
    have hmul : star (v i) * (A i i * v i) = A i i * (star (v i) * v i) := by ring
    rw [hmul, Complex.star_def, Complex.conj_mul', ← Complex.ofReal_pow, Complex.mul_re,
      Complex.ofReal_re, Complex.ofReal_im]
    ring
  have hoff_bound : -(∑ i : Fin n, ∑ j ∈ Finset.univ.erase i, star (v i) * (A i j * v j)).re ≤
      ∑ i : Fin n, offDiagonalRowSum A i * ‖v i‖ ^ 2 := by
    have h1 : -(∑ i : Fin n, ∑ j ∈ Finset.univ.erase i, star (v i) * (A i j * v j)).re ≤
        ∑ i : Fin n, ∑ j ∈ Finset.univ.erase i,
          ‖A i j‖ * ((‖v i‖ ^ 2 + ‖v j‖ ^ 2) / 2) := by
      rw [Complex.re_sum, ← Finset.sum_neg_distrib]
      refine Finset.sum_le_sum fun i _ => ?_
      rw [Complex.re_sum, ← Finset.sum_neg_distrib]
      refine Finset.sum_le_sum fun j _ => ?_
      have hre : -(star (v i) * (A i j * v j)).re ≤ ‖star (v i) * (A i j * v j)‖ := by
        calc -(star (v i) * (A i j * v j)).re
            ≤ |(star (v i) * (A i j * v j)).re| := neg_le_abs _
          _ ≤ ‖star (v i) * (A i j * v j)‖ := Complex.abs_re_le_norm _
      have hnorm : ‖star (v i) * (A i j * v j)‖ = ‖A i j‖ * (‖v i‖ * ‖v j‖) := by
        simp
        ring
      have hamgm : ‖v i‖ * ‖v j‖ ≤ (‖v i‖ ^ 2 + ‖v j‖ ^ 2) / 2 := by
        nlinarith [sq_nonneg (‖v i‖ - ‖v j‖)]
      calc -(star (v i) * (A i j * v j)).re
          ≤ ‖A i j‖ * (‖v i‖ * ‖v j‖) := by rw [← hnorm]; exact hre
        _ ≤ ‖A i j‖ * ((‖v i‖ ^ 2 + ‖v j‖ ^ 2) / 2) := by gcongr
    have h2 : (∑ i : Fin n, ∑ j ∈ Finset.univ.erase i,
        ‖A i j‖ * ((‖v i‖ ^ 2 + ‖v j‖ ^ 2) / 2)) =
        ∑ i : Fin n, offDiagonalRowSum A i * ‖v i‖ ^ 2 := by
      have hsplit2 : (∑ i : Fin n, ∑ j ∈ Finset.univ.erase i,
          ‖A i j‖ * ((‖v i‖ ^ 2 + ‖v j‖ ^ 2) / 2)) =
          (∑ i : Fin n, ∑ j ∈ Finset.univ.erase i, (‖A i j‖ * ‖v i‖ ^ 2) / 2) +
          (∑ i : Fin n, ∑ j ∈ Finset.univ.erase i, (‖A i j‖ * ‖v j‖ ^ 2) / 2) := by
        rw [← Finset.sum_add_distrib]
        refine Finset.sum_congr rfl fun i _ => ?_
        rw [← Finset.sum_add_distrib]
        refine Finset.sum_congr rfl fun j _ => ?_
        ring
      have hswap : (∑ i : Fin n, ∑ j ∈ Finset.univ.erase i, (‖A i j‖ * ‖v j‖ ^ 2) / 2) =
          ∑ i : Fin n, ∑ j ∈ Finset.univ.erase i, (‖A i j‖ * ‖v i‖ ^ 2) / 2 := by
        have rewrite_filter : ∀ f : Fin n → Fin n → ℝ,
            (∑ i : Fin n, ∑ j ∈ Finset.univ.erase i, f i j) =
            ∑ i : Fin n, ∑ j : Fin n, if j ≠ i then f i j else 0 := by
          intro f
          refine Finset.sum_congr rfl fun i _ => ?_
          rw [← Finset.sum_filter]
          congr 1
          ext j
          simp
        rw [rewrite_filter, rewrite_filter, Finset.sum_comm]
        refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => ?_
        by_cases hji : j ≠ i
        · have hij : i ≠ j := hji.symm
          have hAji : ‖A j i‖ = ‖A i j‖ := by
            have h := congr_fun (congr_fun hH i) j
            simpa [Matrix.conjTranspose_apply] using congr_arg norm h
          simp [hji, hij, hAji]
        · have hij : ¬(i ≠ j) := fun h => hji h.symm
          simp [hji, hij]
      rw [hsplit2, hswap, ← Finset.sum_add_distrib]
      refine Finset.sum_congr rfl fun i _ => ?_
      rw [← Finset.sum_add_distrib]
      simp_rw [← add_div, ← two_mul, mul_div_cancel_left₀ _ (by norm_num : (2 : ℝ) ≠ 0)]
      rw [← Finset.sum_mul, offDiagonalRowSum]
    linarith
  rw [hsplit, Complex.add_re, hdiag_re]
  have hnonneg : 0 ≤ ∑ i : Fin n, ((A i i).re - offDiagonalRowSum A i) * ‖v i‖ ^ 2 := by
    refine Finset.sum_nonneg fun i _ => mul_nonneg (sub_nonneg.mpr (hdom i)) (sq_nonneg _)
  have hsub : (∑ i : Fin n, ((A i i).re - offDiagonalRowSum A i) * ‖v i‖ ^ 2) =
      (∑ i : Fin n, (A i i).re * ‖v i‖ ^ 2) - ∑ i : Fin n, offDiagonalRowSum A i * ‖v i‖ ^ 2 := by
    rw [← Finset.sum_sub_distrib]
    refine Finset.sum_congr rfl fun i _ => by ring
  linarith

private lemma posSemidef_trace_mul_re_nonneg {n : ℕ} {A Z : ResponseMatrix n}
    (hA : A.PosSemidef) (hZ : Z.PosSemidef) :
    0 ≤ (A * Z).trace.re := by
  open scoped MatrixOrder in
  obtain ⟨X, hX⟩ := CStarAlgebra.nonneg_iff_eq_star_mul_self.mp hA.nonneg
  have hAeq : A = Xᴴ * X := by simpa [Matrix.star_eq_conjTranspose] using hX
  rw [hAeq, Matrix.mul_assoc, Matrix.trace_mul_comm]
  have hpsd : (X * Z * Xᴴ).PosSemidef := hZ.mul_mul_conjTranspose_same X
  exact (Complex.nonneg_iff.mp hpsd.trace_nonneg).1

private def certMatrix {n : ℕ} (U : ResponseMatrix n) (μ : Polarization n) : ResponseMatrix n :=
  Matrix.of fun i j => (1 / 2 : ℂ) * (star (μ i) * U i j + star (U j i) * μ j)

private lemma certMatrix_isHermitian {n : ℕ} (U : ResponseMatrix n) (μ : Polarization n) :
    (certMatrix U μ).IsHermitian := by
  ext i j
  simp [certMatrix, Matrix.conjTranspose_apply, star_mul]
  ring

private lemma certMatrix_re_quad {n : ℕ} (U : ResponseMatrix n) (μ v : Polarization n) :
    (star v ⬝ᵥ (certMatrix U μ *ᵥ v)).re =
      (∑ i : Fin n, star (v i) * star (μ i) * (U *ᵥ v) i).re := by
  set S : ℂ := ∑ i : Fin n, ∑ j : Fin n, star (v i) * star (μ i) * U i j * v j
  have hS : S = ∑ i : Fin n, star (v i) * star (μ i) * (U *ᵥ v) i := by
    refine Finset.sum_congr rfl fun i _ => ?_
    simp only [mulVec, dotProduct, Finset.mul_sum]
    refine Finset.sum_congr rfl fun j _ => by ring
  have hquad : star v ⬝ᵥ (certMatrix U μ *ᵥ v) = (1 / 2 : ℂ) * (S + star S) := by
    have hstarS : star S =
        ∑ i : Fin n, ∑ j : Fin n, star (v i) * (star (U j i) * μ j) * v j := by
      simp only [S, star_sum, star_mul, star_star]
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => by ring
    rw [hstarS, ← Finset.sum_add_distrib, Finset.mul_sum]
    simp only [dotProduct, mulVec, Pi.star_apply, certMatrix, Matrix.of_apply, Finset.mul_sum]
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [← Finset.sum_add_distrib, Finset.mul_sum]
    refine Finset.sum_congr rfl fun j _ => by ring
  rw [hquad, re_half_add_star, hS]

private def liftB {n : ℕ} (x₀ : Polarization n) : Matrix (Fin n) (Option (Fin n)) ℂ :=
  Matrix.of fun i o =>
    match o with
    | none => -x₀ i
    | some j => if i = j then 1 else 0

private lemma liftB_mul_mul_conjTranspose_apply {n : ℕ} (x₀ : Polarization n)
    (Y : LiftedMatrix n) (hY1 : Y none none = 1) (j i : Fin n) :
    (liftB x₀ * Y * (liftB x₀)ᴴ) j i =
      x₀ j * star (x₀ i) - Y (some j) none * star (x₀ i) -
      x₀ j * Y none (some i) + Y (some j) (some i) := by
  have hBY : ∀ k : Option (Fin n),
      (liftB x₀ * Y) j k = -x₀ j * Y none k + Y (some j) k := by
    intro k
    simp only [Matrix.mul_apply, Fintype.sum_option, liftB, Matrix.of_apply]
    have hsum : (∑ m : Fin n, (if j = m then (1 : ℂ) else 0) * Y (some m) k) = Y (some j) k := by
      simp
    rw [hsum]
  rw [Matrix.mul_apply, Fintype.sum_option]
  simp_rw [hBY, Matrix.conjTranspose_apply, liftB, Matrix.of_apply, star_neg]
  have hsum2 : (∑ m : Fin n, (-x₀ j * Y none (some m) + Y (some j) (some m)) *
      star (if i = m then (1 : ℂ) else 0)) =
      -x₀ j * Y none (some i) + Y (some j) (some i) := by
    have : ∀ m : Fin n, star (if i = m then (1 : ℂ) else 0) = if i = m then (1 : ℂ) else 0 := by
      intro m; split_ifs <;> simp
    simp_rw [this]
    simp
  rw [hsum2, hY1]
  ring

end

end WeakCouplingProof

open ElectromagneticQCQP in
/-- For fixed normalized diagonal bound `M`, a coupling radius independent of the number
of pixels suffices for exact extinction bounds, attained by the full-material field. -/
theorem weak_coupling_extinction_exact (M : ℝ) (hM : 1 ≤ M) :
    ∃ η : ℝ, 0 < η ∧ η < 1 ∧
      ∀ (n : ℕ), 0 < n → ∀ (U : ResponseMatrix n) (b : Polarization n),
        Uᵀ = U →
        (∀ i : Fin n, 1 ≤ -(U i i).im ∧ ‖U i i‖ ≤ M) →
        (∀ i : Fin n, offDiagonalRowSum U i ≤ η) →
        (∀ i : Fin n, 1 ≤ ‖b i‖ ∧ ‖b i‖ ≤ 2) →
        ∃ x₀ μ : Polarization n, U *ᵥ x₀ = b ∧
          (∀ x : Polarization n, lagrangian U b μ x ≤ extinction b x₀) ∧
          (∀ Y : LiftedMatrix n, LiftedFeasible U b Y →
            liftedExtinction b Y ≤ extinction b x₀) := by
  let η : ℝ := 1 / (32 * M ^ 2)
  have hMpos : 0 < M := by linarith
  have hMsq : 1 ≤ M ^ 2 := by nlinarith
  have hη_pos : 0 < η := by
    dsimp [η]
    positivity
  have hη_le : η ≤ 1 / 32 := by
    dsimp [η]
    rw [div_le_div_iff₀ (by positivity) (by norm_num)]
    nlinarith
  have hη_lt : η < 1 := by linarith
  have h1mη_ge : 1 / 2 ≤ 1 - η := by linarith
  have h1mη_pos : 0 < 1 - η := by linarith
  refine ⟨η, hη_pos, hη_lt, ?_⟩
  intro n hn U b hUt hUdiag hUoff hb
  -- Basic diagonal lower bounds and reciprocity for Uᴴ
  have hUdiag_norm : ∀ i : Fin n, 1 ≤ ‖U i i‖ := by
    intro i
    calc (1 : ℝ) ≤ -(U i i).im := (hUdiag i).1
      _ ≤ |(U i i).im| := neg_le_abs _
      _ ≤ ‖U i i‖ := Complex.abs_im_le_norm _
  have hUdiag_ne : ∀ i : Fin n, U i i ≠ 0 := fun i h => by
    have := hUdiag_norm i
    rw [h, norm_zero] at this
    linarith
  have hUstar_ne : ∀ i : Fin n, star (U i i) ≠ 0 := fun i h =>
    hUdiag_ne i (star_eq_zero.mp h)
  have hUt_apply : ∀ i j : Fin n, U j i = U i j := fun i j =>
    congr_fun (congr_fun hUt i) j
  have hUH_apply : ∀ i j : Fin n, (Uᴴ) i j = star (U i j) := fun i j => by
    simp [Matrix.conjTranspose_apply, hUt_apply i j]
  have hUH_diag : ∀ i : Fin n, 1 ≤ ‖(Uᴴ) i i‖ := fun i => by
    rw [hUH_apply, norm_star]
    exact hUdiag_norm i
  have hUH_off : ∀ i : Fin n, offDiagonalRowSum Uᴴ i ≤ η := fun i => by
    unfold offDiagonalRowSum
    simp_rw [hUH_apply, norm_star]
    exact hUoff i
  -- Existence of x₀ and y
  obtain ⟨x₀, hx₀⟩ :=
    WeakCouplingProof.diag_dom_exists_mulVec_eq hn hη_lt hUdiag_norm hUoff b
  obtain ⟨y, hy⟩ :=
    WeakCouplingProof.diag_dom_exists_mulVec_eq hn hη_lt hUH_diag hUH_off
      (fun i => Complex.I * b i)
  -- Zeroth-order approximations
  let x00 : Polarization n := fun i => b i / U i i
  let y00 : Polarization n := fun i => Complex.I * b i / star (U i i)
  let μ00 : Polarization n := fun i => Complex.I * U i i / star (U i i)
  have hx00_lo : ∀ i : Fin n, 1 / M ≤ ‖x00 i‖ := by
    intro i
    dsimp [x00]
    rw [norm_div]
    rw [div_le_div_iff₀ hMpos (by linarith [hUdiag_norm i])]
    calc 1 * ‖U i i‖ = ‖U i i‖ := one_mul _
      _ ≤ M := (hUdiag i).2
      _ = M * 1 := (mul_one M).symm
      _ ≤ M * ‖b i‖ := by gcongr; exact (hb i).1
      _ = ‖b i‖ * M := mul_comm _ _
  have hx00_hi : ∀ i : Fin n, ‖x00 i‖ ≤ 2 := by
    intro i
    dsimp [x00]
    rw [norm_div, div_le_iff₀ (by linarith [hUdiag_norm i])]
    calc ‖b i‖ ≤ 2 := (hb i).2
      _ = 2 * 1 := by norm_num
      _ ≤ 2 * ‖U i i‖ := by gcongr; exact hUdiag_norm i
  have hy00_hi : ∀ i : Fin n, ‖y00 i‖ ≤ 2 := by
    intro i
    change ‖Complex.I * b i / star (U i i)‖ ≤ 2
    rw [norm_div, norm_mul, Complex.norm_I, one_mul, norm_star]
    rw [div_le_iff₀ (by linarith [hUdiag_norm i])]
    calc ‖b i‖ ≤ 2 := (hb i).2
      _ = 2 * 1 := by norm_num
      _ ≤ 2 * ‖U i i‖ := by gcongr; exact hUdiag_norm i
  have hμ00_norm : ∀ i : Fin n, ‖μ00 i‖ = 1 := by
    intro i
    change ‖Complex.I * U i i / star (U i i)‖ = 1
    rw [norm_div, norm_mul, Complex.norm_I, one_mul, norm_star]
    exact div_self (ne_of_gt (by linarith [hUdiag_norm i]))
  have hy00_eq : ∀ i : Fin n, y00 i = μ00 i * x00 i := by
    intro i
    dsimp [x00, y00, μ00]
    have h1 := hUdiag_ne i
    have h2 := hUstar_ne i
    field_simp
  -- Perturbation bounds for x₀ - x00 and y - y00
  have h2η_bound : 2 * η / (1 - η) ≤ 4 * η := by
    rw [div_le_iff₀ h1mη_pos]
    nlinarith
  have hx_diff : ∀ i : Fin n, ‖x₀ i - x00 i‖ ≤ 4 * η := by
    have hres : ∀ i : Fin n, ‖(U *ᵥ (x₀ - x00)) i‖ ≤ 2 * η := by
      intro i
      have hcalc : (U *ᵥ (x₀ - x00)) i = - ∑ j ∈ Finset.univ.erase i, U i j * x00 j := by
        rw [Matrix.mulVec_sub, Pi.sub_apply, hx₀]
        simp only [mulVec, dotProduct]
        rw [← Finset.add_sum_erase Finset.univ (fun j => U i j * x00 j) (Finset.mem_univ i)]
        have hdiag_cancel : U i i * x00 i = b i := by
          dsimp [x00]
          exact mul_div_cancel₀ _ (hUdiag_ne i)
        rw [hdiag_cancel]
        ring
      rw [hcalc, norm_neg]
      calc ‖∑ j ∈ Finset.univ.erase i, U i j * x00 j‖
          ≤ ∑ j ∈ Finset.univ.erase i, ‖U i j * x00 j‖ := norm_sum_le _ _
        _ = ∑ j ∈ Finset.univ.erase i, ‖U i j‖ * ‖x00 j‖ := by simp_rw [norm_mul]
        _ ≤ ∑ j ∈ Finset.univ.erase i, ‖U i j‖ * 2 := by
            gcongr with j _
            exact hx00_hi j
        _ = offDiagonalRowSum U i * 2 := by rw [← Finset.sum_mul, offDiagonalRowSum]
        _ ≤ η * 2 := by gcongr; exact hUoff i
        _ = 2 * η := mul_comm _ _
    intro i
    exact le_trans
      (WeakCouplingProof.diag_dom_linfty_bound hn hη_lt hUdiag_norm hUoff hres i)
      h2η_bound
  have hy_diff : ∀ i : Fin n, ‖y i - y00 i‖ ≤ 4 * η := by
    have hres : ∀ i : Fin n, ‖(Uᴴ *ᵥ (y - y00)) i‖ ≤ 2 * η := by
      intro i
      have hcalc : (Uᴴ *ᵥ (y - y00)) i = - ∑ j ∈ Finset.univ.erase i, (Uᴴ) i j * y00 j := by
        rw [Matrix.mulVec_sub, Pi.sub_apply, hy]
        simp only [mulVec, dotProduct]
        rw [← Finset.add_sum_erase Finset.univ (fun j => (Uᴴ) i j * y00 j) (Finset.mem_univ i)]
        have hdiag_cancel : (Uᴴ) i i * y00 i = Complex.I * b i := by
          rw [hUH_apply]
          dsimp [y00]
          exact mul_div_cancel₀ _ (hUstar_ne i)
        rw [hdiag_cancel]
        ring
      rw [hcalc, norm_neg]
      calc ‖∑ j ∈ Finset.univ.erase i, (Uᴴ) i j * y00 j‖
          ≤ ∑ j ∈ Finset.univ.erase i, ‖(Uᴴ) i j * y00 j‖ := norm_sum_le _ _
        _ = ∑ j ∈ Finset.univ.erase i, ‖(Uᴴ) i j‖ * ‖y00 j‖ := by simp_rw [norm_mul]
        _ ≤ ∑ j ∈ Finset.univ.erase i, ‖(Uᴴ) i j‖ * 2 := by
            gcongr with j _
            exact hy00_hi j
        _ = offDiagonalRowSum Uᴴ i * 2 := by rw [← Finset.sum_mul, offDiagonalRowSum]
        _ ≤ η * 2 := by gcongr; exact hUH_off i
        _ = 2 * η := mul_comm _ _
    intro i
    exact le_trans
      (WeakCouplingProof.diag_dom_linfty_bound hn hη_lt hUH_diag hUH_off hres i)
      h2η_bound
  -- Lower bound on ‖x₀ i‖
  have h4η_le : 4 * η ≤ 1 / (2 * M) := by
    dsimp [η]
    rw [show 4 * (1 / (32 * M ^ 2)) = 1 / (8 * M ^ 2) by ring]
    rw [div_le_div_iff₀ (by positivity) (by positivity)]
    nlinarith
  have hx₀_lo : ∀ i : Fin n, 1 / (2 * M) ≤ ‖x₀ i‖ := by
    intro i
    have htri : ‖x00 i‖ ≤ ‖x₀ i‖ + ‖x₀ i - x00 i‖ := by
      calc ‖x00 i‖ = ‖x₀ i - (x₀ i - x00 i)‖ := by ring_nf
        _ ≤ ‖x₀ i‖ + ‖x₀ i - x00 i‖ := norm_sub_le _ _
    have hhalf : 1 / M - 1 / (2 * M) = 1 / (2 * M) := by field_simp; ring
    linarith [hx00_lo i, hx_diff i]
  have hx₀_ne : ∀ i : Fin n, x₀ i ≠ 0 := fun i h => by
    have := hx₀_lo i
    rw [h, norm_zero] at this
    have hpos : (0 : ℝ) < 1 / (2 * M) := by positivity
    linarith
  -- Dual multipliers μ
  let μ : Polarization n := fun i => y i / x₀ i
  have hμx₀ : ∀ i : Fin n, μ i * x₀ i = y i := fun i => div_mul_cancel₀ _ (hx₀_ne i)
  have hμ_diff : ∀ i : Fin n, ‖μ i - μ00 i‖ ≤ 1 / (2 * M) := by
    intro i
    have hident : μ i - μ00 i = ((y i - y00 i) - μ00 i * (x₀ i - x00 i)) / x₀ i := by
      have hxne := hx₀_ne i
      dsimp [μ]
      rw [hy00_eq i]
      field_simp
      ring
    have hnum : ‖(y i - y00 i) - μ00 i * (x₀ i - x00 i)‖ ≤ 8 * η := by
      calc ‖(y i - y00 i) - μ00 i * (x₀ i - x00 i)‖
          ≤ ‖y i - y00 i‖ + ‖μ00 i * (x₀ i - x00 i)‖ := norm_sub_le _ _
        _ = ‖y i - y00 i‖ + ‖μ00 i‖ * ‖x₀ i - x00 i‖ := by rw [norm_mul]
        _ = ‖y i - y00 i‖ + ‖x₀ i - x00 i‖ := by rw [hμ00_norm i, one_mul]
        _ ≤ 4 * η + 4 * η := add_le_add (hy_diff i) (hx_diff i)
        _ = 8 * η := by ring
    have h16 : 16 * M * η = 1 / (2 * M) := by
      dsimp [η]
      field_simp
      ring
    rw [hident, norm_div]
    calc ‖(y i - y00 i) - μ00 i * (x₀ i - x00 i)‖ / ‖x₀ i‖
        ≤ (8 * η) / (1 / (2 * M)) := by
          exact div_le_div₀ (by positivity) hnum (by positivity) (hx₀_lo i)
      _ = 16 * M * η := by field_simp; ring
      _ = 1 / (2 * M) := h16
  have hμ_norm : ∀ i : Fin n, ‖μ i‖ ≤ 3 / 2 := by
    intro i
    have htri : ‖μ i‖ ≤ ‖μ00 i‖ + ‖μ i - μ00 i‖ := by
      calc ‖μ i‖ = ‖μ00 i + (μ i - μ00 i)‖ := by ring_nf
        _ ≤ ‖μ00 i‖ + ‖μ i - μ00 i‖ := norm_add_le _ _
    have hinv : 1 / (2 * M) ≤ 1 / 2 := by
      rw [div_le_div_iff₀ (by positivity) (by norm_num)]
      linarith
    linarith [hμ00_norm i, hμ_diff i]
  -- PSD certificate matrix A
  let A : ResponseMatrix n := WeakCouplingProof.certMatrix U μ
  have hA_herm : A.IsHermitian := WeakCouplingProof.certMatrix_isHermitian U μ
  have hA_diag : ∀ i : Fin n, (1 / 2 : ℝ) ≤ (A i i).re := by
    intro i
    have hAii : (A i i).re = (star (μ i) * U i i).re := by
      have h1 : A i i = (1 / 2 : ℂ) * (star (μ i) * U i i + star (star (μ i) * U i i)) := by
        dsimp [A, WeakCouplingProof.certMatrix]
        simp
        ring
      rw [h1, WeakCouplingProof.re_half_add_star]
    have hμ00_re : (star (μ00 i) * U i i).re = -(U i i).im := by
      have h1 : star (μ00 i) * U i i = -Complex.I * star (U i i) := by
        change star (Complex.I * U i i / star (U i i)) * U i i = -Complex.I * star (U i i)
        have hne := hUdiag_ne i
        rw [star_div₀, star_mul, star_star, Complex.star_def, Complex.conj_I]
        field_simp
      rw [h1]
      simp [Complex.mul_re]
    have hdiff_re : (star (μ00 i) * U i i).re - (star (μ i) * U i i).re ≤ 1 / 2 := by
      have hsub : star (μ00 i) * U i i - star (μ i) * U i i =
          star (μ00 i - μ i) * U i i := by
        rw [star_sub]
        ring
      rw [← Complex.sub_re, hsub]
      calc (star (μ00 i - μ i) * U i i).re
          ≤ |(star (μ00 i - μ i) * U i i).re| := le_abs_self _
        _ ≤ ‖star (μ00 i - μ i) * U i i‖ := Complex.abs_re_le_norm _
        _ = ‖μ00 i - μ i‖ * ‖U i i‖ := by rw [norm_mul, norm_star]
        _ = ‖μ i - μ00 i‖ * ‖U i i‖ := by rw [norm_sub_rev]
        _ ≤ (1 / (2 * M)) * M := by
            exact mul_le_mul (hμ_diff i) (hUdiag i).2 (norm_nonneg _) (by positivity)
        _ = 1 / 2 := by field_simp
    rw [hAii]
    linarith [(hUdiag i).1, hμ00_re, hdiff_re]
  have hA_off : ∀ i : Fin n, offDiagonalRowSum A i ≤ (A i i).re := by
    intro i
    have hrow : offDiagonalRowSum A i ≤ (3 / 2 : ℝ) * offDiagonalRowSum U i := by
      unfold offDiagonalRowSum
      rw [Finset.mul_sum]
      refine Finset.sum_le_sum fun j _ => ?_
      dsimp [A, WeakCouplingProof.certMatrix]
      rw [norm_mul]
      have hhalf : ‖(1 / 2 : ℂ)‖ = 1 / 2 := by norm_num
      rw [hhalf]
      calc (1 / 2 : ℝ) * ‖star (μ i) * U i j + star (U j i) * μ j‖
          ≤ (1 / 2 : ℝ) * (‖star (μ i) * U i j‖ + ‖star (U j i) * μ j‖) := by
            gcongr; exact norm_add_le _ _
        _ = (1 / 2 : ℝ) * (‖μ i‖ * ‖U i j‖ + ‖U i j‖ * ‖μ j‖) := by
            rw [norm_mul, norm_mul, norm_star, norm_star, hUt_apply i j]
        _ = ((‖μ i‖ + ‖μ j‖) / 2) * ‖U i j‖ := by ring
        _ ≤ ((3 / 2 + 3 / 2) / 2) * ‖U i j‖ := by
            gcongr
            · exact hμ_norm i
            · exact hμ_norm j
        _ = (3 / 2) * ‖U i j‖ := by ring
    calc offDiagonalRowSum A i
        ≤ (3 / 2) * offDiagonalRowSum U i := hrow
      _ ≤ (3 / 2) * η := by gcongr; exact hUoff i
      _ ≤ (3 / 2) * (1 / 32) := by gcongr
      _ ≤ 1 / 2 := by norm_num
      _ ≤ (A i i).re := hA_diag i
  have hA_psd : A.PosSemidef :=
    WeakCouplingProof.hermitian_diag_dom_posSemidef hA_herm hA_off
  -- Stationarity: 2 * (A *ᵥ x₀) i = (star (μ i) + I) * b i
  have hstat : ∀ i : Fin n, (2 : ℂ) * (A *ᵥ x₀) i = (star (μ i) + Complex.I) * b i := by
    intro i
    calc (2 : ℂ) * (A *ᵥ x₀) i
        = ∑ j : Fin n, (2 : ℂ) * (A i j * x₀ j) := by
          simp only [mulVec, dotProduct, Finset.mul_sum]
      _ = ∑ j : Fin n, (star (μ i) * (U i j * x₀ j) + (Uᴴ) i j * (μ j * x₀ j)) := by
          refine Finset.sum_congr rfl fun j _ => ?_
          rw [Matrix.conjTranspose_apply]
          change (2 : ℂ) * ((1 / 2 : ℂ) * (star (μ i) * U i j + star (U j i) * μ j) * x₀ j) =
            star (μ i) * (U i j * x₀ j) + star (U j i) * (μ j * x₀ j)
          ring
      _ = star (μ i) * (U *ᵥ x₀) i + (Uᴴ *ᵥ y) i := by
          rw [Finset.sum_add_distrib, ← Finset.mul_sum]
          simp only [mulVec, dotProduct, hμx₀]
      _ = star (μ i) * b i + Complex.I * b i := by rw [hx₀, hy]
      _ = (star (μ i) + Complex.I) * b i := by ring
  -- Formula for lagrangian and extinction b x₀
  have hlag_eq : ∀ v : Polarization n,
      lagrangian U b μ v = 2 * (star v ⬝ᵥ (A *ᵥ x₀)).re - (star v ⬝ᵥ (A *ᵥ v)).re := by
    intro v
    have hlin : 2 * (star v ⬝ᵥ (A *ᵥ x₀)).re =
        extinction b v + (∑ i : Fin n, star (v i) * star (μ i) * b i).re := by
      have h2 : (2 : ℂ) * (star v ⬝ᵥ (A *ᵥ x₀)) =
          (∑ i : Fin n, star (v i) * (Complex.I * b i)) +
          (∑ i : Fin n, star (v i) * star (μ i) * b i) := by
        simp only [dotProduct, Pi.star_apply, Finset.mul_sum]
        rw [← Finset.sum_add_distrib]
        refine Finset.sum_congr rfl fun i _ => ?_
        have hsi := hstat i
        calc (2 : ℂ) * (star (v i) * (A *ᵥ x₀) i)
            = star (v i) * ((2 : ℂ) * (A *ᵥ x₀) i) := by ring
          _ = star (v i) * ((star (μ i) + Complex.I) * b i) := by rw [hsi]
          _ = star (v i) * (Complex.I * b i) + star (v i) * star (μ i) * b i := by ring
      have hre := congr_arg Complex.re h2
      simp only [Complex.mul_re, Complex.re_ofNat, Complex.im_ofNat, zero_mul, sub_zero,
        Complex.add_re] at hre
      rw [hre]
      congr 1
      unfold extinction
      rw [Complex.re_sum, Complex.im_sum]
      refine Finset.sum_congr rfl fun i _ => WeakCouplingProof.re_star_mul_I_mul (b i) (v i)
    rw [hlin, WeakCouplingProof.certMatrix_re_quad]
    unfold lagrangian localPowerResidual
    have hsub : (∑ i : Fin n, star (v i) * star (μ i) * b i).re -
        (∑ i : Fin n, star (v i) * star (μ i) * (U *ᵥ v) i).re =
        (∑ i : Fin n, star (μ i) * (star (v i) * (b i - (U *ᵥ v) i))).re := by
      rw [← Complex.sub_re, ← Finset.sum_sub_distrib]
      congr 1
      refine Finset.sum_congr rfl fun i _ => by ring
    linarith
  have hext_x₀ : extinction b x₀ = (star x₀ ⬝ᵥ (A *ᵥ x₀)).re := by
    have hlag0 : lagrangian U b μ x₀ = extinction b x₀ := by
      unfold lagrangian localPowerResidual
      simp [hx₀]
    have h := hlag_eq x₀
    linarith
  -- Return witness (x₀, μ) and prove both bounds
  refine ⟨x₀, μ, hx₀, ?_, ?_⟩
  · -- Lagrangian bound
    intro x
    have hdiff : extinction b x₀ - lagrangian U b μ x =
        (star (x - x₀) ⬝ᵥ (A *ᵥ (x - x₀))).re := by
      have hexp : star (x - x₀) ⬝ᵥ (A *ᵥ (x - x₀)) =
          star x ⬝ᵥ (A *ᵥ x) - star x ⬝ᵥ (A *ᵥ x₀) -
          star x₀ ⬝ᵥ (A *ᵥ x) + star x₀ ⬝ᵥ (A *ᵥ x₀) := by
        simp only [Matrix.mulVec_sub, star_sub, sub_dotProduct, dotProduct_sub]
        ring
      have hsym : (star x₀ ⬝ᵥ (A *ᵥ x)).re = (star x ⬝ᵥ (A *ᵥ x₀)).re := by
        have hc : star (star x ⬝ᵥ (A *ᵥ x₀)) = star x₀ ⬝ᵥ (A *ᵥ x) := by
          simp only [dotProduct, mulVec, Pi.star_apply, Finset.mul_sum, star_sum, star_mul,
            star_star]
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => ?_
          have hAij : star (A j i) = A i j := congr_fun (congr_fun hA_herm i) j
          rw [hAij]
          ring
        rw [← hc]
        simp
      rw [hexp, Complex.add_re, Complex.sub_re, Complex.sub_re, hsym, hext_x₀, hlag_eq x]
      ring
    have hnn : 0 ≤ (star (x - x₀) ⬝ᵥ (A *ᵥ (x - x₀))).re :=
      (Complex.nonneg_iff.mp (hA_psd.dotProduct_mulVec_nonneg (x - x₀))).1
    linarith
  · -- SDP lifted bound
    intro Y hY
    rcases hY with ⟨hYpsd, hY00, hYcons⟩
    have hYherm : Y.IsHermitian := hYpsd.isHermitian
    let B : Matrix (Fin n) (Option (Fin n)) ℂ := WeakCouplingProof.liftB x₀
    let Z : ResponseMatrix n := B * Y * Bᴴ
    have hZpsd : Z.PosSemidef := hYpsd.mul_mul_conjTranspose_same B
    have htr_nn : 0 ≤ (A * Z).trace.re :=
      WeakCouplingProof.posSemidef_trace_mul_re_nonneg hA_psd hZpsd
    -- Compute (A * Z).trace.re = extinction b x₀ - liftedExtinction b Y
    have hT1 : (∑ i : Fin n, ∑ j : Fin n, A i j * (x₀ j * star (x₀ i))).re =
        extinction b x₀ := by
      rw [hext_x₀]
      congr 1
      simp only [dotProduct, mulVec, Pi.star_apply, Finset.mul_sum]
      refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => by ring
    have hT23 : (∑ i : Fin n, ∑ j : Fin n, A i j * (Y (some j) none * star (x₀ i))).re +
        (∑ i : Fin n, ∑ j : Fin n, A i j * (x₀ j * Y none (some i))).re =
        liftedExtinction b Y + (∑ i : Fin n, star (μ i) * (b i * Y none (some i))).re := by
      have hconj : star (∑ i : Fin n, ∑ j : Fin n, A i j * (x₀ j * Y none (some i))) =
          ∑ i : Fin n, ∑ j : Fin n, A i j * (Y (some j) none * star (x₀ i)) := by
        simp only [star_sum, star_mul]
        rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => ?_
        have hAij : star (A j i) = A i j := congr_fun (congr_fun hA_herm i) j
        have hYji : star (Y none (some j)) = Y (some j) none :=
          congr_fun (congr_fun hYherm (some j)) none
        rw [hAij, hYji]
        ring
      have hre_eq : (∑ i : Fin n, ∑ j : Fin n, A i j * (Y (some j) none * star (x₀ i))).re =
          (∑ i : Fin n, ∑ j : Fin n, A i j * (x₀ j * Y none (some i))).re := by
        rw [← hconj, Complex.star_def, Complex.conj_re]
      rw [hre_eq]
      have h2sum : (2 : ℂ) * (∑ i : Fin n, ∑ j : Fin n, A i j * (x₀ j * Y none (some i))) =
          (∑ i : Fin n, Complex.I * b i * Y none (some i)) +
          (∑ i : Fin n, star (μ i) * (b i * Y none (some i))) := by
        rw [← Finset.sum_add_distrib, Finset.mul_sum]
        refine Finset.sum_congr rfl fun i _ => ?_
        have hfactor : (∑ j : Fin n, A i j * (x₀ j * Y none (some i))) =
            (A *ᵥ x₀) i * Y none (some i) := by
          simp only [mulVec, dotProduct, Finset.sum_mul]
          refine Finset.sum_congr rfl fun j _ => by ring
        rw [hfactor]
        calc (2 : ℂ) * ((A *ᵥ x₀) i * Y none (some i))
            = ((2 : ℂ) * (A *ᵥ x₀) i) * Y none (some i) := by ring
          _ = ((star (μ i) + Complex.I) * b i) * Y none (some i) := by rw [hstat i]
          _ = Complex.I * b i * Y none (some i) +
              star (μ i) * (b i * Y none (some i)) := by ring
      have hre2 := congr_arg Complex.re h2sum
      simp only [Complex.mul_re, Complex.re_ofNat, Complex.im_ofNat, zero_mul, sub_zero,
        Complex.add_re] at hre2
      have hlif : (∑ i : Fin n, Complex.I * b i * Y none (some i)).re =
          liftedExtinction b Y := by
        unfold liftedExtinction
        rw [Complex.re_sum, Complex.im_sum]
        refine Finset.sum_congr rfl fun i _ => ?_
        have hYi : Y none (some i) = star (Y (some i) none) :=
          (congr_fun (congr_fun hYherm none) (some i)).symm
        rw [hYi]
        exact WeakCouplingProof.re_I_mul_mul_star (b i) (Y (some i) none)
      linarith
    have hT4 : (∑ i : Fin n, ∑ j : Fin n, A i j * Y (some j) (some i)).re =
        (∑ i : Fin n, star (μ i) * (b i * Y none (some i))).re := by
      set S : ℂ := ∑ i : Fin n, ∑ j : Fin n, star (μ i) * U i j * Y (some j) (some i)
      have hS_eq : S = ∑ i : Fin n, star (μ i) * (b i * Y none (some i)) := by
        refine Finset.sum_congr rfl fun i _ => ?_
        rw [hYcons i, Finset.mul_sum]
        refine Finset.sum_congr rfl fun j _ => by ring
      have hsum_eq : (∑ i : Fin n, ∑ j : Fin n, A i j * Y (some j) (some i)) =
          (1 / 2 : ℂ) * (S + star S) := by
        have hstarS : star S =
            ∑ i : Fin n, ∑ j : Fin n, star (U j i) * μ j * Y (some j) (some i) := by
          simp only [S, star_sum, star_mul, star_star]
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => ?_
          have hYij : star (Y (some i) (some j)) = Y (some j) (some i) :=
            congr_fun (congr_fun hYherm (some j)) (some i)
          rw [hYij]
          ring
        rw [hstarS, ← Finset.sum_add_distrib, Finset.mul_sum]
        refine Finset.sum_congr rfl fun i _ => ?_
        rw [← Finset.sum_add_distrib, Finset.mul_sum]
        refine Finset.sum_congr rfl fun j _ => ?_
        dsimp [A, WeakCouplingProof.certMatrix]
        ring
      rw [hsum_eq, WeakCouplingProof.re_half_add_star, hS_eq]
    have htr_eq : (A * Z).trace.re = extinction b x₀ - liftedExtinction b Y := by
      have htr_sum : (A * Z).trace =
          (∑ i : Fin n, ∑ j : Fin n, A i j * (x₀ j * star (x₀ i))) -
          (∑ i : Fin n, ∑ j : Fin n, A i j * (Y (some j) none * star (x₀ i))) -
          (∑ i : Fin n, ∑ j : Fin n, A i j * (x₀ j * Y none (some i))) +
          (∑ i : Fin n, ∑ j : Fin n, A i j * Y (some j) (some i)) := by
        simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply]
        simp_rw [← Finset.sum_sub_distrib, ← Finset.sum_add_distrib]
        refine Finset.sum_congr rfl fun i _ => ?_
        refine Finset.sum_congr rfl fun j _ => ?_
        have hZji := WeakCouplingProof.liftB_mul_mul_conjTranspose_apply x₀ Y hY00 j i
        change A i j * (WeakCouplingProof.liftB x₀ * Y * (WeakCouplingProof.liftB x₀)ᴴ) j i = _
        rw [hZji]
        ring
      rw [htr_sum, Complex.add_re, Complex.sub_re, Complex.sub_re, hT1, hT4]
      linarith [hT23]
    linarith
