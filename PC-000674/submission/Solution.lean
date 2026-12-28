import Mathlib

open MeasureTheory

namespace PC000674

abbrev Plane := EuclideanSpace ℝ (Fin 2)

/-- The first coordinate is the center and the second is its velocity. -/
abbrev MarkedPoint := Plane × Plane

/-- Particle labels play no role in the law of a configuration. -/
structure Configuration where
  particles : Set MarkedPoint

/-- The counting σ-algebra of marked configurations. -/
instance : MeasurableSpace Configuration :=
  MeasurableSpace.generateFrom
    {E | ∃ (B : Set MarkedPoint) (n : ENat), MeasurableSet B ∧
      E = {C : Configuration | (C.particles ∩ B).encard = n}}

def Admissible (m M : ℝ) (C : Configuration) : Prop :=
  C.particles.Nonempty ∧
  (∀ K : Set Plane, IsCompact K → (C.particles ∩ Prod.fst ⁻¹' K).Finite) ∧
  (∀ p ∈ C.particles, m ≤ ‖p.2‖ ∧ ‖p.2‖ ≤ M) ∧
  (∀ p ∈ C.particles, ∀ q ∈ C.particles, p ≠ q →
    p.2 ≠ q.2 ∧ ∀ t : ℝ, 1 ≤ ‖(p.1 + t • p.2) - (q.1 + t • q.2)‖)

noncomputable def translate (a : Plane) (C : Configuration) : Configuration :=
  ⟨(fun p : MarkedPoint => (p.1 + a, p.2)) '' C.particles⟩

def rotate (R : Plane ≃ₗᵢ[ℝ] Plane) (C : Configuration) : Configuration :=
  ⟨(fun p : MarkedPoint => (R p.1, R p.2)) '' C.particles⟩

noncomputable def advance (t : ℝ) (C : Configuration) : Configuration :=
  ⟨(fun p : MarkedPoint => (p.1 + t • p.2, p.2)) '' C.particles⟩

def TranslationErgodic (μ : Measure Configuration) : Prop :=
  ∀ E : Set Configuration, MeasurableSet E →
    (∀ a : Plane, translate a ⁻¹' E = E) → μ E = 0 ∨ μ E = 1

end PC000674

section Part1_Section

open MeasureTheory Matrix
open scoped MatrixGroups commutatorElement

namespace PC674.Part1

abbrev SL4 := Matrix.SpecialLinearGroup (Fin 4) ℝ

/-! ### 1. Topology, Transvections, and Unimodularity of `SL4` -/

instance : LocallyCompactSpace (Matrix (Fin 4) (Fin 4) ℝ) :=
  inferInstanceAs (LocallyCompactSpace (Fin 4 → Fin 4 → ℝ))

instance : SigmaCompactSpace (Matrix (Fin 4) (Fin 4) ℝ) :=
  inferInstanceAs (SigmaCompactSpace (Fin 4 → Fin 4 → ℝ))

instance : PolishSpace (Matrix (Fin 4) (Fin 4) ℝ) :=
  inferInstanceAs (PolishSpace (Fin 4 → Fin 4 → ℝ))

instance : LocallyCompactSpace SL4 :=
  SpecialLinearGroup.isClosedEmbedding_val.locallyCompactSpace

instance : SigmaCompactSpace SL4 :=
  SpecialLinearGroup.isClosedEmbedding_val.sigmaCompactSpace

instance : PolishSpace SL4 :=
  SpecialLinearGroup.isClosedEmbedding_val.polishSpace

lemma diag2n_eq_transvections {i j : Fin 4} (hij : i ≠ j) {a : ℝ} (ha : a ≠ 0) :
    SpecialLinearGroup.diag2n hij a ha =
      SpecialLinearGroup.transvection hij (a - 1) *
      SpecialLinearGroup.transvection hij.symm 1 *
      SpecialLinearGroup.transvection hij (a⁻¹ - 1) *
      SpecialLinearGroup.transvection hij.symm (-a) := by
  apply Subtype.ext
  have hji : j ≠ i := hij.symm
  change (SpecialLinearGroup.diag2n hij a ha).1 =
    (SpecialLinearGroup.transvection hij (a - 1)).1 *
    (SpecialLinearGroup.transvection hij.symm 1).1 *
    (SpecialLinearGroup.transvection hij (a⁻¹ - 1)).1 *
    (SpecialLinearGroup.transvection hij.symm (-a)).1
  simp only [SpecialLinearGroup.transvection_coe, SpecialLinearGroup.diag2n_coe]
  simp only [mul_add, add_mul, Matrix.one_mul, Matrix.mul_one,
    Matrix.single_mul_single_same, Matrix.single_mul_single_of_ne _ _ _ _ hij,
    Matrix.single_mul_single_of_ne _ _ _ _ hji, add_zero]
  ext r c
  simp only [Matrix.add_apply, Matrix.one_apply, Matrix.diagonal_apply, Matrix.single_apply]
  split_ifs
  all_goals first | (exfalso; grind) | (field_simp; ring)

theorem sl4_transvection_induction (P : SL4 → Prop)
    (htransvec : ∀ (i j : Fin 4) (h : i ≠ j) (c : ℝ), P (SpecialLinearGroup.transvection h c))
    (hmul : ∀ A B, P A → P B → P (A * B)) (A : SL4) : P A := by
  refine SpecialLinearGroup.diagonal_transvection_induction' P A ?_ htransvec hmul
  intro i j hij c hc
  rw [diag2n_eq_transvections hij hc]
  repeat' apply hmul
  all_goals exact htransvec _ _ _ _

theorem sl4_subgroup_eq_top_of_transvections (S : Subgroup SL4)
    (h : ∀ (i j : Fin 4) (hij : i ≠ j) (c : ℝ), SpecialLinearGroup.transvection hij c ∈ S) :
    S = ⊤ := by
  ext A
  simp only [Subgroup.mem_top, iff_true]
  exact sl4_transvection_induction (· ∈ S) h (fun _ _ hA hB => S.mul_mem hA hB) A

lemma transvection_eq_commutator {i j k : Fin 4} (hik : i ≠ k) (hkj : k ≠ j) (hij : i ≠ j)
    (c : ℝ) :
    SpecialLinearGroup.transvection hij c =
      ⁅SpecialLinearGroup.transvection hik c, SpecialLinearGroup.transvection hkj 1⁆ := by
  rw [commutatorElement_def, SpecialLinearGroup.transvection_inv,
    SpecialLinearGroup.transvection_inv]
  apply Subtype.ext
  have hki : k ≠ i := hik.symm
  have hjk : j ≠ k := hkj.symm
  have hji : j ≠ i := hij.symm
  change (SpecialLinearGroup.transvection hij c).1 =
    (SpecialLinearGroup.transvection hik c).1 *
    (SpecialLinearGroup.transvection hkj 1).1 *
    (SpecialLinearGroup.transvection hik (-c)).1 *
    (SpecialLinearGroup.transvection hkj (-1)).1
  simp only [SpecialLinearGroup.transvection_coe,
    mul_add, add_mul, Matrix.one_mul, Matrix.mul_one,
    Matrix.single_mul_single_same,
    Matrix.single_mul_single_of_ne _ _ _ _ hik,
    Matrix.single_mul_single_of_ne _ _ _ _ hki,
    Matrix.single_mul_single_of_ne _ _ _ _ hkj,
    Matrix.single_mul_single_of_ne _ _ _ _ hjk,
    Matrix.single_mul_single_of_ne _ _ _ _ hij,
    Matrix.single_mul_single_of_ne _ _ _ _ hji,
    add_zero, zero_add]
  ext r s
  simp only [Matrix.add_apply, Matrix.one_apply, Matrix.single_apply]
  split_ifs <;> ring

lemma exists_third_fin4 {i j : Fin 4} (hij : i ≠ j) :
    ∃ k : Fin 4, i ≠ k ∧ k ≠ j := by
  by_cases h0 : i ≠ 0 ∧ (0 : Fin 4) ≠ j
  · exact ⟨0, h0⟩
  · by_cases h1 : i ≠ 1 ∧ (1 : Fin 4) ≠ j
    · exact ⟨1, h1⟩
    · exact ⟨2, by omega, by omega⟩

lemma modularCharacter_sl4_eq_one (A : SL4) :
    Measure.modularCharacter A = 1 := by
  have hker : (Measure.modularCharacter (G := SL4)).ker = ⊤ := by
    apply sl4_subgroup_eq_top_of_transvections
    intro i j hij c
    obtain ⟨k, hik, hkj⟩ := exists_third_fin4 hij
    rw [MonoidHom.mem_ker, transvection_eq_commutator hik hkj hij c]
    simp only [commutatorElement_def, map_mul, map_inv]
    have h1 := Measure.modularCharacterFun_pos (SpecialLinearGroup.transvection hik c)
    have h2 := Measure.modularCharacterFun_pos (SpecialLinearGroup.transvection hkj (1 : ℝ))
    have ha : (Measure.modularCharacter (SpecialLinearGroup.transvection hik c)) ≠ 0 := ne_of_gt h1
    have hb : (Measure.modularCharacter (SpecialLinearGroup.transvection hkj (1 : ℝ))) ≠ 0 := ne_of_gt h2
    calc _ = (Measure.modularCharacter (SpecialLinearGroup.transvection hik c) *
              (Measure.modularCharacter (SpecialLinearGroup.transvection hik c))⁻¹) *
             (Measure.modularCharacter (SpecialLinearGroup.transvection hkj (1 : ℝ)) *
              (Measure.modularCharacter (SpecialLinearGroup.transvection hkj (1 : ℝ)))⁻¹) := by ring
      _ = 1 := by rw [mul_inv_cancel₀ ha, mul_inv_cancel₀ hb, mul_one]
  have hA : A ∈ (Measure.modularCharacter (G := SL4)).ker := by rw [hker]; trivial
  exact hA

theorem sl4_isMulRightInvariant_haar [MeasurableSpace SL4] [BorelSpace SL4] :
    (Measure.haar : Measure SL4).IsMulRightInvariant := by
  constructor
  intro g
  rw [Measure.map_right_mul_eq_modularCharacterFun_smul]
  have : Measure.modularCharacterFun g = 1 := modularCharacter_sl4_eq_one g
  rw [this, one_smul]

/-! ### 2. Exterior Square Homomorphism `Φ : SL4 → O(3,3)` -/

def dot3 (u v : Fin 3 → ℝ) : ℝ := ∑ i : Fin 3, u i * v i

def cross3 (u v : Fin 3 → ℝ) : Fin 3 → ℝ :=
  ![u 1 * v 2 - u 2 * v 1, u 2 * v 0 - u 0 * v 2, u 0 * v 1 - u 1 * v 0]

def dPart (v : Fin 6 → ℝ) : Fin 3 → ℝ := fun i => v ⟨i.1, by omega⟩

def wPart (v : Fin 6 → ℝ) : Fin 3 → ℝ := fun i => v ⟨i.1 + 3, by omega⟩

def dwVec (d w : Fin 3 → ℝ) : Fin 6 → ℝ :=
  fun i => if h : i.1 < 3 then d ⟨i.1, h⟩ else w ⟨i.1 - 3, by omega⟩

@[simp] lemma dPart_dwVec (d w : Fin 3 → ℝ) : dPart (dwVec d w) = d := by
  ext i; fin_cases i <;> rfl

@[simp] lemma wPart_dwVec (d w : Fin 3 → ℝ) : wPart (dwVec d w) = w := by
  ext i; fin_cases i <;> rfl

@[simp] lemma dwVec_dPart_wPart (v : Fin 6 → ℝ) : dwVec (dPart v) (wPart v) = v := by
  ext i; fin_cases i <;> rfl

def dwForm (v : Fin 6 → ℝ) : ℝ := dot3 (dPart v) (wPart v)

noncomputable def B6 : Matrix (Fin 6) (Fin 6) ℝ :=
  Matrix.of fun i j =>
    if (i.1 + 3 = j.1) ∨ (j.1 + 3 = i.1) then (1 / 2 : ℝ) else 0

lemma B6_symm : B6ᵀ = B6 := by
  ext i j; fin_cases i <;> fin_cases j <;> simp [B6]

lemma dotProduct_B6_mulVec (v : Fin 6 → ℝ) :
    v ⬝ᵥ (B6 *ᵥ v) = dwForm v := by
  simp [dotProduct, Matrix.mulVec, B6, dwForm, dot3, dPart, wPart,
    Fin.sum_univ_six, Fin.sum_univ_three]
  ring

def skewMat (v : Fin 6 → ℝ) : Matrix (Fin 4) (Fin 4) ℝ :=
  let d := dPart v
  let w := wPart v
  !![0, -(w 2), w 1, d 0;
     w 2, 0, -(w 0), d 1;
     -(w 1), w 0, 0, d 2;
     -(d 0), -(d 1), -(d 2), 0]

def unskew (M : Matrix (Fin 4) (Fin 4) ℝ) : Fin 6 → ℝ :=
  dwVec ![M 0 3, M 1 3, M 2 3] ![M 2 1, M 0 2, M 1 0]

lemma unskew_skewMat (v : Fin 6 → ℝ) : unskew (skewMat v) = v := by
  ext i; fin_cases i <;> simp [unskew, skewMat, dwVec, dPart, wPart]

lemma skewMat_transpose (v : Fin 6 → ℝ) : (skewMat v)ᵀ = -skewMat v := by
  ext i j; fin_cases i <;> fin_cases j <;> simp [skewMat]

lemma skewMat_unskew_of_skew {M : Matrix (Fin 4) (Fin 4) ℝ} (hM : Mᵀ = -M) :
    skewMat (unskew M) = M := by
  have hanti : ∀ i j : Fin 4, M j i = -M i j := by
    intro i j
    have := congr_fun (congr_fun hM i) j
    simpa [Matrix.transpose_apply] using this
  have hdiag : ∀ i : Fin 4, M i i = 0 := by
    intro i; have := hanti i i; linarith
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [skewMat, unskew, dwVec, dPart, wPart] <;>
    linarith [hanti 0 1, hanti 0 2, hanti 0 3, hanti 1 2, hanti 1 3, hanti 2 3,
      hdiag 0, hdiag 1, hdiag 2, hdiag 3]

def phiMat (A : SL4) : Matrix (Fin 6) (Fin 6) ℝ :=
  Matrix.of fun i j => unskew (A.1 * skewMat (Pi.single j 1) * A.1ᵀ) i

lemma phiMat_mulVec (A : SL4) (v : Fin 6 → ℝ) :
    (phiMat A) *ᵥ v = unskew (A.1 * skewMat v * A.1ᵀ) := by
  have hskew : skewMat v = ∑ j : Fin 6, v j • skewMat (Pi.single j 1) := by
    ext r c
    fin_cases r <;> fin_cases c <;>
      simp [skewMat, dPart, wPart, Fin.sum_univ_six, Pi.single_apply]
  have hlin : A.1 * skewMat v * A.1ᵀ =
      ∑ j : Fin 6, v j • (A.1 * skewMat (Pi.single j 1) * A.1ᵀ) := by
    rw [hskew, Matrix.mul_sum, Matrix.sum_mul]
    congr 1; ext j; simp
  rw [hlin]
  ext i
  simp only [Matrix.mulVec, dotProduct, phiMat, Matrix.of_apply]
  fin_cases i <;> simp [unskew, dwVec, Fin.sum_univ_six, mul_comm]

lemma phiMat_one : phiMat 1 = 1 := by
  ext i j
  have h := congr_fun (phiMat_mulVec 1 (Pi.single j 1)) i
  simp [unskew_skewMat, Matrix.mulVec_single, Matrix.one_apply, Pi.single_apply] at h ⊢
  simpa [eq_comm] using h

lemma phiMat_mul (A B : SL4) : phiMat (A * B) = phiMat A * phiMat B := by
  ext i j
  have h1 := congr_fun (phiMat_mulVec (A * B) (Pi.single j 1)) i
  have h2 := congr_fun (phiMat_mulVec A ((phiMat B) *ᵥ Pi.single j 1)) i
  have h3 := phiMat_mulVec B (Pi.single j 1)
  have hskewB : (B.1 * skewMat (Pi.single j 1) * B.1ᵀ)ᵀ =
      -(B.1 * skewMat (Pi.single j 1) * B.1ᵀ) := by
    rw [Matrix.transpose_mul, Matrix.transpose_mul, Matrix.transpose_transpose,
      skewMat_transpose, Matrix.neg_mul, Matrix.mul_neg, Matrix.mul_assoc]
  rw [h3, skewMat_unskew_of_skew hskewB] at h2
  have hassoc : (A * B).1 * skewMat (Pi.single j 1) * (A * B).1ᵀ =
      A.1 * (B.1 * skewMat (Pi.single j 1) * B.1ᵀ) * A.1ᵀ := by
    change (A.1 * B.1) * skewMat (Pi.single j 1) * (A.1 * B.1)ᵀ = _
    rw [Matrix.transpose_mul]; simp only [Matrix.mul_assoc]
  rw [hassoc] at h1
  have hmul : (phiMat A * phiMat B) i j = ((phiMat A) *ᵥ ((phiMat B) *ᵥ Pi.single j 1)) i := by
    rw [Matrix.mulVec_mulVec]; simp [Matrix.mulVec_single]
  have hlhs : (phiMat (A * B) *ᵥ Pi.single j 1) i = phiMat (A * B) i j := by
    simp [Matrix.mulVec_single]
  rw [hmul, h3, h2, ← h1, hlhs]

lemma continuous_phiMat : Continuous phiMat := by
  refine continuous_pi fun i => continuous_pi fun j => ?_
  have hA : Continuous (fun A : SL4 => A.1 * skewMat (Pi.single j 1) * A.1ᵀ) :=
    (continuous_subtype_val.mul continuous_const).mul continuous_subtype_val.matrix_transpose
  have hentry : ∀ r c : Fin 4,
      Continuous (fun A : SL4 => (A.1 * skewMat (Pi.single j 1) * A.1ᵀ) r c) := fun r c =>
    (continuous_apply c).comp ((continuous_apply r).comp hA)
  fin_cases i
  · simpa [phiMat, unskew, dwVec] using hentry 0 3
  · simpa [phiMat, unskew, dwVec] using hentry 1 3
  · simpa [phiMat, unskew, dwVec] using hentry 2 3
  · simpa [phiMat, unskew, dwVec] using hentry 2 1
  · simpa [phiMat, unskew, dwVec] using hentry 0 2
  · simpa [phiMat, unskew, dwVec] using hentry 1 0

lemma phiMat_preserves_dwForm_transvec (i j : Fin 4) (hij : i ≠ j) (c : ℝ) (v : Fin 6 → ℝ) :
    dwForm ((phiMat (SpecialLinearGroup.transvection hij c)) *ᵥ v) = dwForm v := by
  rw [phiMat_mulVec]
  fin_cases i <;> fin_cases j <;> first | contradiction |
    (simp [dwForm, dot3, unskew, skewMat, dwVec, dPart, wPart,
      SpecialLinearGroup.transvection_coe, Matrix.mul_apply, Fin.sum_univ_four,
      Fin.sum_univ_three, Matrix.single]; ring)

lemma phiMat_preserves_dwForm (A : SL4) :
    ∀ v : Fin 6 → ℝ, dwForm ((phiMat A) *ᵥ v) = dwForm v := by
  induction A using sl4_transvection_induction with
  | htransvec i j hij c => exact phiMat_preserves_dwForm_transvec i j hij c
  | hmul A B hA hB =>
    intro v
    rw [phiMat_mul, ← Matrix.mulVec_mulVec, hA, hB]

lemma phiMat_preserves_B6 (A : SL4) : (phiMat A)ᵀ * B6 * phiMat A = B6 := by
  have hquad : ∀ v : Fin 6 → ℝ, v ⬝ᵥ (((phiMat A)ᵀ * B6 * phiMat A) *ᵥ v) = v ⬝ᵥ (B6 *ᵥ v) := by
    intro v
    rw [Matrix.mul_assoc, ← Matrix.mulVec_mulVec, Matrix.dotProduct_mulVec,
      Matrix.vecMul_transpose, ← Matrix.mulVec_mulVec, dotProduct_B6_mulVec,
      phiMat_preserves_dwForm, dotProduct_B6_mulVec]
  have hsymm : ((phiMat A)ᵀ * B6 * phiMat A)ᵀ = (phiMat A)ᵀ * B6 * phiMat A := by
    rw [Matrix.transpose_mul, Matrix.transpose_mul, Matrix.transpose_transpose, B6_symm,
      Matrix.mul_assoc]
  ext i j
  have h1 := hquad (Pi.single i 1 + Pi.single j 1)
  have h2 := hquad (Pi.single i 1)
  have h3 := hquad (Pi.single j 1)
  have expand : ∀ M : Matrix (Fin 6) (Fin 6) ℝ, Mᵀ = M →
      (Pi.single i (1 : ℝ) + Pi.single j 1) ⬝ᵥ (M *ᵥ (Pi.single i 1 + Pi.single j 1)) -
      Pi.single i 1 ⬝ᵥ (M *ᵥ Pi.single i 1) - Pi.single j 1 ⬝ᵥ (M *ᵥ Pi.single j 1) =
      2 * M i j := by
    intro M hM
    have hse : ∀ a b : Fin 6, Pi.single a (1 : ℝ) ⬝ᵥ (M *ᵥ Pi.single b 1) = M a b := by
      intro a b
      simp [dotProduct, Matrix.mulVec, Pi.single_apply]
    rw [Matrix.mulVec_add, dotProduct_add, add_dotProduct, add_dotProduct,
      hse i i, hse i j, hse j i, hse j j]
    have hji : M j i = M i j := by
      have := congr_fun (congr_fun hM i) j
      simpa using this
    rw [hji]; ring
  have e1 := expand ((phiMat A)ᵀ * B6 * phiMat A) hsymm
  have e2 := expand B6 B6_symm
  linarith

lemma phiMat_det (A : SL4) : (phiMat A).det = 1 := by
  have hunit : ∀ g : SL4, (phiMat g).det ≠ 0 := by
    intro g h0
    have h1 : (phiMat g * phiMat g⁻¹).det = 1 := by
      rw [← phiMat_mul, mul_inv_cancel, phiMat_one, Matrix.det_one]
    rw [Matrix.det_mul, h0, zero_mul] at h1
    exact zero_ne_one h1
  induction A using sl4_transvection_induction with
  | htransvec i j hij c =>
    obtain ⟨k, hik, hkj⟩ := exists_third_fin4 hij
    rw [transvection_eq_commutator hik hkj hij c, commutatorElement_def,
      phiMat_mul, phiMat_mul, phiMat_mul, Matrix.det_mul, Matrix.det_mul, Matrix.det_mul]
    have hi1 : (phiMat (SpecialLinearGroup.transvection hik c)⁻¹).det =
        ((phiMat (SpecialLinearGroup.transvection hik c)).det)⁻¹ := by
      have h := congr_arg Matrix.det (phiMat_mul (SpecialLinearGroup.transvection hik c)
        (SpecialLinearGroup.transvection hik c)⁻¹)
      rw [mul_inv_cancel, phiMat_one, Matrix.det_one, Matrix.det_mul] at h
      exact eq_inv_of_mul_eq_one_right h.symm
    have hi2 : (phiMat (SpecialLinearGroup.transvection hkj (1 : ℝ))⁻¹).det =
        ((phiMat (SpecialLinearGroup.transvection hkj (1 : ℝ))).det)⁻¹ := by
      have h := congr_arg Matrix.det (phiMat_mul (SpecialLinearGroup.transvection hkj (1 : ℝ))
        (SpecialLinearGroup.transvection hkj (1 : ℝ))⁻¹)
      rw [mul_inv_cancel, phiMat_one, Matrix.det_one, Matrix.det_mul] at h
      exact eq_inv_of_mul_eq_one_right h.symm
    rw [hi1, hi2]
    have h1 := hunit (SpecialLinearGroup.transvection hik c)
    have h2 := hunit (SpecialLinearGroup.transvection hkj (1 : ℝ))
    field_simp
  | hmul A B hA hB => rw [phiMat_mul, Matrix.det_mul, hA, hB, mul_one]

/-! ### 3. Explicit Special Elements: `shearN`, `shearS`, `rot3SL4` -/

def shearN (a : Fin 3 → ℝ) : SL4 :=
  ⟨!![1, 0, 0, a 0;
      0, 1, 0, a 1;
      0, 0, 1, a 2;
      0, 0, 0, 1], by
    have htri : (!![1, 0, 0, a 0; 0, 1, 0, a 1; 0, 0, 1, a 2; 0, 0, 0, 1] :
        Matrix (Fin 4) (Fin 4) ℝ).BlockTriangular id := by
      intro i j hij; fin_cases i <;> fin_cases j <;> simp_all
    rw [Matrix.det_of_isUpperTriangular htri]
    simp [Fin.prod_univ_four]⟩

lemma phiMat_shearN (a d w : Fin 3 → ℝ) :
    (phiMat (shearN a)) *ᵥ dwVec d w = dwVec d (w + cross3 a d) := by
  rw [phiMat_mulVec]
  ext i
  fin_cases i <;>
    simp [shearN, unskew, skewMat, dwVec, dPart, wPart, cross3,
      Matrix.mul_apply, Fin.sum_univ_four] <;> ring

lemma shearN_e0 (t : ℝ) :
    shearN ![t, 0, 0] = SpecialLinearGroup.transvection (by decide : (0 : Fin 4) ≠ 3) t := by
  apply Subtype.ext
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [shearN, SpecialLinearGroup.transvection_coe, Matrix.single]

def shearS (b : Fin 3 → ℝ) : SL4 :=
  ⟨!![1, 0, 0, 0;
      0, 1, 0, 0;
      0, 0, 1, 0;
      -(b 0), -(b 1), -(b 2), 1], by
    rw [← Matrix.det_transpose]
    have htri : (!![1, 0, 0, 0; 0, 1, 0, 0; 0, 0, 1, 0; -(b 0), -(b 1), -(b 2), 1] :
        Matrix (Fin 4) (Fin 4) ℝ)ᵀ.BlockTriangular id := by
      intro i j hij; fin_cases i <;> fin_cases j <;> simp_all
    rw [Matrix.det_of_isUpperTriangular htri]
    simp [Fin.prod_univ_four]⟩

lemma phiMat_shearS (b d w : Fin 3 → ℝ) :
    (phiMat (shearS b)) *ᵥ dwVec d w = dwVec (d + cross3 b w) w := by
  rw [phiMat_mulVec]
  ext i
  fin_cases i <;>
    simp [shearS, unskew, skewMat, dwVec, dPart, wPart, cross3,
      Matrix.mul_apply, Fin.sum_univ_four] <;> ring

lemma continuous_shearS : Continuous shearS := by
  refine Continuous.subtype_mk ?_ _
  refine continuous_pi fun i => continuous_pi fun j => ?_
  fin_cases i <;> fin_cases j <;>
    simp only [Matrix.of_apply, Matrix.cons_val', Matrix.cons_val_zero, Matrix.cons_val_one,
      Matrix.cons_val_fin_one, Matrix.head_cons, Matrix.empty_val', Fin.isValue]
  all_goals first | exact continuous_const | exact (continuous_apply _).neg

def rot3SL4 (R : Matrix (Fin 3) (Fin 3) ℝ) (hdet : R.det = 1) : SL4 :=
  ⟨!![R 0 0, R 0 1, R 0 2, 0;
      R 1 0, R 1 1, R 1 2, 0;
      R 2 0, R 2 1, R 2 2, 0;
      0, 0, 0, 1], by
    rw [Matrix.det_succ_row_zero]
    simp [Matrix.det_fin_three, Fin.sum_univ_four, Matrix.submatrix, Fin.succAbove] at hdet ⊢
    linear_combination hdet⟩

lemma phiMat_rot3SL4 (R : Matrix (Fin 3) (Fin 3) ℝ) (hR : R * Rᵀ = 1) (hdet : R.det = 1)
    (d w : Fin 3 → ℝ) :
    (phiMat (rot3SL4 R hdet)) *ᵥ dwVec d w = dwVec (R *ᵥ d) (R *ᵥ w) := by
  have hcof : R.adjugate = Rᵀ := by
    have h1 : R * R.adjugate = 1 := by rw [Matrix.mul_adjugate, hdet, one_smul]
    have h2 : Rᵀ * R = 1 := mul_eq_one_comm.mp hR
    calc R.adjugate = (Rᵀ * R) * R.adjugate := by rw [h2, Matrix.one_mul]
      _ = Rᵀ * (R * R.adjugate) := by rw [Matrix.mul_assoc]
      _ = Rᵀ := by rw [h1, Matrix.mul_one]
  have hentry : ∀ i j : Fin 3, (R.updateRow j (Pi.single i 1)).det = R j i := by
    intro i j
    have h := congr_fun (congr_fun hcof i) j
    simpa [Matrix.adjugate_apply] using h
  have hc00 : R 1 1 * R 2 2 - R 1 2 * R 2 1 = R 0 0 := by
    have := hentry 0 0; simp [Matrix.det_fin_three, Matrix.updateRow_apply] at this; linarith
  have hc01 : -(R 1 0 * R 2 2 - R 1 2 * R 2 0) = R 0 1 := by
    have := hentry 1 0; simp [Matrix.det_fin_three, Matrix.updateRow_apply] at this; linarith
  have hc02 : R 1 0 * R 2 1 - R 1 1 * R 2 0 = R 0 2 := by
    have := hentry 2 0; simp [Matrix.det_fin_three, Matrix.updateRow_apply] at this; linarith
  have hc10 : -(R 0 1 * R 2 2 - R 0 2 * R 2 1) = R 1 0 := by
    have := hentry 0 1; simp [Matrix.det_fin_three, Matrix.updateRow_apply] at this; linarith
  have hc11 : R 0 0 * R 2 2 - R 0 2 * R 2 0 = R 1 1 := by
    have := hentry 1 1; simp [Matrix.det_fin_three, Matrix.updateRow_apply] at this; linarith
  have hc12 : -(R 0 0 * R 2 1 - R 0 1 * R 2 0) = R 1 2 := by
    have := hentry 2 1; simp [Matrix.det_fin_three, Matrix.updateRow_apply] at this; linarith
  have hc20 : R 0 1 * R 1 2 - R 0 2 * R 1 1 = R 2 0 := by
    have := hentry 0 2; simp [Matrix.det_fin_three, Matrix.updateRow_apply] at this; linarith
  have hc21 : -(R 0 0 * R 1 2 - R 0 2 * R 1 0) = R 2 1 := by
    have := hentry 1 2; simp [Matrix.det_fin_three, Matrix.updateRow_apply] at this; linarith
  have hc22 : R 0 0 * R 1 1 - R 0 1 * R 1 0 = R 2 2 := by
    have := hentry 2 2; simp [Matrix.det_fin_three, Matrix.updateRow_apply] at this; linarith
  rw [phiMat_mulVec]
  ext i
  fin_cases i <;>
    simp [rot3SL4, unskew, skewMat, dwVec, dPart, wPart,
      Matrix.mul_apply, Matrix.mulVec, dotProduct, Fin.sum_univ_four, Fin.sum_univ_three]
  · ring
  · ring
  · ring
  · linear_combination w 0 * hc00 + w 1 * hc01 + w 2 * hc02
  · linear_combination w 0 * hc10 + w 1 * hc11 + w 2 * hc12
  · linear_combination w 0 * hc20 + w 1 * hc21 + w 2 * hc22

/-! ### 4. Properness of `phiMat` -/

lemma sum_sq_skewMat (v : Fin 6 → ℝ) :
    ∑ a : Fin 4, ∑ b : Fin 4, (skewMat v a b) ^ 2 = 2 * ∑ r : Fin 6, (v r) ^ 2 := by
  simp [skewMat, dPart, wPart, Fin.sum_univ_four, Fin.sum_univ_six]
  ring

lemma sum_trace_skewMat_conj (S : Matrix (Fin 4) (Fin 4) ℝ) (hS : Sᵀ = S) :
    ∑ c : Fin 6, (S * skewMat (Pi.single c 1) * S * (skewMat (Pi.single c 1))ᵀ).trace =
      (S.trace) ^ 2 - (S * S).trace := by
  have hsym : ∀ i j : Fin 4, S j i = S i j := fun i j => by
    have := congr_fun (congr_fun hS i) j; simpa using this
  have hK : ∀ (i j : Fin 4), i ≠ j →
      (S * (Matrix.single i j (1 : ℝ) - Matrix.single j i 1) * S *
        (Matrix.single i j (1 : ℝ) - Matrix.single j i 1)ᵀ).trace =
      2 * (S i i * S j j - S i j ^ 2) := by
    intro i j hij
    have htr : (Matrix.single i j (1 : ℝ) - Matrix.single j i 1)ᵀ =
        -(Matrix.single i j (1 : ℝ) - Matrix.single j i 1) := by
      ext a b; simp [Matrix.single_apply, and_comm]; try ring
    rw [htr, Matrix.mul_neg, Matrix.trace_neg]
    simp only [Matrix.mul_sub, Matrix.sub_mul, Matrix.trace_sub]
    have htr1 : ∀ a b c d : Fin 4,
        (S * Matrix.single a b (1 : ℝ) * S * Matrix.single c d (1 : ℝ)).trace = S d a * S b c := by
      intro a b c d
      have hmul1 : ∀ M : Matrix (Fin 4) (Fin 4) ℝ, ∀ p q : Fin 4,
          (M * Matrix.single p q (1 : ℝ)) = Matrix.of fun r s => if s = q then M r p else 0 := by
        intro M p q; ext r s
        by_cases hsq : q = s
        · subst hsq; simp [Matrix.mul_apply, Matrix.single_apply]
        · have hqs : s ≠ q := Ne.symm hsq
          simp [Matrix.mul_apply, Matrix.single_apply, hsq, hqs]
      rw [hmul1, hmul1]
      simp [Matrix.trace, Matrix.diag_apply, Matrix.mul_apply, mul_comm]
    rw [htr1, htr1, htr1, htr1, hsym j i]
    ring
  have h0 : skewMat (Pi.single (0 : Fin 6) 1) = Matrix.single 0 3 1 - Matrix.single 3 0 1 := by
    ext a b; fin_cases a <;> fin_cases b <;> simp [skewMat, dPart, wPart, Matrix.single_apply]
  have h1 : skewMat (Pi.single (1 : Fin 6) 1) = Matrix.single 1 3 1 - Matrix.single 3 1 1 := by
    ext a b; fin_cases a <;> fin_cases b <;> simp [skewMat, dPart, wPart, Matrix.single_apply]
  have h2 : skewMat (Pi.single (2 : Fin 6) 1) = Matrix.single 2 3 1 - Matrix.single 3 2 1 := by
    ext a b; fin_cases a <;> fin_cases b <;> simp [skewMat, dPart, wPart, Matrix.single_apply]
  have h3 : skewMat (Pi.single (3 : Fin 6) 1) = Matrix.single 2 1 1 - Matrix.single 1 2 1 := by
    ext a b; fin_cases a <;> fin_cases b <;> simp [skewMat, dPart, wPart, Matrix.single_apply]
  have h4 : skewMat (Pi.single (4 : Fin 6) 1) = Matrix.single 0 2 1 - Matrix.single 2 0 1 := by
    ext a b; fin_cases a <;> fin_cases b <;> simp [skewMat, dPart, wPart, Matrix.single_apply]
  have h5 : skewMat (Pi.single (5 : Fin 6) 1) = Matrix.single 1 0 1 - Matrix.single 0 1 1 := by
    ext a b; fin_cases a <;> fin_cases b <;> simp [skewMat, dPart, wPart, Matrix.single_apply]
  rw [Fin.sum_univ_six, h0, h1, h2, h3, h4, h5,
    hK 0 3 (by decide), hK 1 3 (by decide), hK 2 3 (by decide),
    hK 2 1 (by decide), hK 0 2 (by decide), hK 1 0 (by decide)]
  simp only [Matrix.trace, Matrix.diag_apply, Matrix.mul_apply, Fin.sum_univ_four]
  simp only [hsym 1 0, hsym 2 0, hsym 3 0, hsym 2 1, hsym 3 1, hsym 3 2]
  ring

theorem phiMat_proper_bound (C : ℝ) :
    ∃ B : ℝ, ∀ A : SL4, (∀ i j, |phiMat A i j| ≤ C) → ∀ i j, |A.1 i j| ≤ B := by
  refine ⟨Real.sqrt (4 * Real.sqrt ((72 * C ^ 2) ^ 3)), fun A hA => ?_⟩
  let S : Matrix (Fin 4) (Fin 4) ℝ := A.1ᵀ * A.1
  have hS_sym : Sᵀ = S := by
    simp [S, Matrix.transpose_mul, Matrix.transpose_transpose]
  have hS_herm : S.IsHermitian := by
    rw [Matrix.IsHermitian, Matrix.conjTranspose_eq_transpose_of_trivial]; exact hS_sym
  have hS_posDef : S.PosDef := by
    rw [Matrix.posDef_iff_dotProduct_mulVec]
    refine ⟨hS_herm, fun x hx => ?_⟩
    have hAx : A.1 *ᵥ x ≠ 0 := by
      intro h0
      have h1 : A.1⁻¹ *ᵥ (A.1 *ᵥ x) = 0 := by rw [h0, Matrix.mulVec_zero]
      rw [Matrix.mulVec_mulVec, Matrix.nonsing_inv_mul _ (by simp [A.2]), Matrix.one_mulVec] at h1
      exact hx h1
    have hdot : star x ⬝ᵥ (S *ᵥ x) = ∑ i : Fin 4, (A.1 *ᵥ x) i ^ 2 := by
      calc star x ⬝ᵥ (S *ᵥ x)
          = x ⬝ᵥ (A.1ᵀ *ᵥ (A.1 *ᵥ x)) := by simp [S, Matrix.mulVec_mulVec]
        _ = (A.1 *ᵥ x) ⬝ᵥ (A.1 *ᵥ x) := by
            rw [Matrix.dotProduct_mulVec, Matrix.vecMul_transpose]
        _ = ∑ i : Fin 4, (A.1 *ᵥ x) i ^ 2 := by simp [dotProduct, sq]
    rw [hdot]
    obtain ⟨i, hi⟩ : ∃ i, (A.1 *ᵥ x) i ≠ 0 := Function.ne_iff.mp hAx
    exact Finset.sum_pos' (fun k _ => sq_nonneg _) ⟨i, Finset.mem_univ i, sq_pos_of_ne_zero hi⟩
  let ev : Fin 4 → ℝ := hS_herm.eigenvalues
  have hlam_pos : ∀ k : Fin 4, 0 < ev k := hS_posDef.eigenvalues_pos
  have hspec := hS_herm.spectral_theorem
  let U : Matrix (Fin 4) (Fin 4) ℝ := hS_herm.eigenvectorUnitary
  have hU_mul : U * Uᵀ = 1 := by
    have := Unitary.coe_mul_star_self hS_herm.eigenvectorUnitary
    simpa [U, Matrix.star_eq_conjTranspose, Matrix.conjTranspose_eq_transpose_of_trivial] using this
  have hU_mul' : Uᵀ * U = 1 := by
    have := Unitary.coe_star_mul_self hS_herm.eigenvectorUnitary
    simpa [U, Matrix.star_eq_conjTranspose, Matrix.conjTranspose_eq_transpose_of_trivial] using this
  have hS_eq : S = U * Matrix.diagonal ev * Uᵀ := by
    simpa [U, ev, Unitary.conjStarAlgAut_apply, Matrix.star_eq_conjTranspose,
      Matrix.conjTranspose_eq_transpose_of_trivial] using hspec
  have hdetS : ∏ k : Fin 4, ev k = 1 := by
    have hd1 : S.det = 1 := by simp [S, Matrix.det_mul, Matrix.det_transpose, A.2]
    have hd2 : S.det = ∏ k : Fin 4, ev k := by
      rw [hS_eq, Matrix.det_mul, Matrix.det_mul, Matrix.det_diagonal, mul_right_comm,
        ← Matrix.det_mul, hU_mul, Matrix.det_one, one_mul]
    linarith
  have htrS : S.trace = ∑ k : Fin 4, ev k := by
    rw [hS_eq, Matrix.trace_mul_cycle, hU_mul', Matrix.one_mul, Matrix.trace_diagonal]
  have htrS2 : (S * S).trace = ∑ k : Fin 4, (ev k) ^ 2 := by
    have hSS : S * S = U * Matrix.diagonal (fun k => (ev k) ^ 2) * Uᵀ := by
      rw [hS_eq]
      calc U * Matrix.diagonal ev * Uᵀ * (U * Matrix.diagonal ev * Uᵀ)
          = U * Matrix.diagonal ev * (Uᵀ * U) * Matrix.diagonal ev * Uᵀ := by
              simp only [Matrix.mul_assoc]
        _ = U * (Matrix.diagonal ev * Matrix.diagonal ev) * Uᵀ := by
              rw [hU_mul', Matrix.mul_one]; simp only [Matrix.mul_assoc]
        _ = U * Matrix.diagonal (fun k => (ev k) ^ 2) * Uᵀ := by
              rw [Matrix.diagonal_mul_diagonal]; congr 2; ext k; ring
    rw [hSS, Matrix.trace_mul_cycle, hU_mul', Matrix.one_mul, Matrix.trace_diagonal]
  have hbound_tr : (S.trace) ^ 2 - (S * S).trace ≤ 72 * C ^ 2 := by
    rw [← sum_trace_skewMat_conj S hS_sym]
    have hterm : ∀ c : Fin 6,
        (S * skewMat (Pi.single c 1) * S * (skewMat (Pi.single c 1))ᵀ).trace =
          2 * ∑ r : Fin 6, (phiMat A r c) ^ 2 := by
      intro c
      let M := A.1 * skewMat (Pi.single c 1) * A.1ᵀ
      have hM_skew : Mᵀ = -M := by
        simp only [M, Matrix.transpose_mul, Matrix.transpose_transpose, skewMat_transpose,
          Matrix.neg_mul, Matrix.mul_neg, Matrix.mul_assoc]
      have hM_eq : M = skewMat (phiMat A *ᵥ Pi.single c 1) := by
        rw [phiMat_mulVec, skewMat_unskew_of_skew hM_skew]
      have htrM : (M * Mᵀ).trace = ∑ a : Fin 4, ∑ b : Fin 4, (M a b) ^ 2 := by
        simp [Matrix.trace, Matrix.diag_apply, Matrix.mul_apply, sq]
      have htrM2 : (M * Mᵀ).trace =
          (S * skewMat (Pi.single c 1) * S * (skewMat (Pi.single c 1))ᵀ).trace := by
        have h1 : M * Mᵀ = A.1 * (skewMat (Pi.single c 1) * S * (skewMat (Pi.single c 1))ᵀ) * A.1ᵀ := by
          simp only [M, S, Matrix.transpose_mul, Matrix.transpose_transpose, Matrix.mul_assoc]
        rw [h1, Matrix.trace_mul_cycle]
        simp only [S, Matrix.mul_assoc]
      rw [← htrM2, htrM, hM_eq, sum_sq_skewMat]
      congr 1; apply Finset.sum_congr rfl; intro r _; simp [Matrix.mulVec_single]
    simp_rw [hterm, ← Finset.mul_sum]
    have hsum : ∑ c : Fin 6, ∑ r : Fin 6, (phiMat A r c) ^ 2 ≤ 36 * C ^ 2 := by
      have hle : ∀ c r : Fin 6, (phiMat A r c) ^ 2 ≤ C ^ 2 := fun c r => by
        have h1 := hA r c
        nlinarith [sq_abs (phiMat A r c), abs_nonneg (phiMat A r c)]
      calc ∑ c : Fin 6, ∑ r : Fin 6, (phiMat A r c) ^ 2
          ≤ ∑ _c : Fin 6, ∑ _r : Fin 6, C ^ 2 :=
            Finset.sum_le_sum fun c _ => Finset.sum_le_sum fun r _ => hle c r
        _ = 36 * C ^ 2 := by simp; ring
    linarith
  set E := (S.trace) ^ 2 - (S * S).trace with hE_def
  have hpair_le : ∀ a b : Fin 4, a ≠ b → ev a * ev b ≤ E := by
    intro a b hab
    have hE_eq : E = ∑ i : Fin 4, ∑ j : Fin 4, if i ≠ j then ev i * ev j else 0 := by
      rw [hE_def, htrS, htrS2]
      simp [Fin.sum_univ_four]
      ring
    rw [hE_eq]
    have hnonneg : ∀ i j : Fin 4, 0 ≤ if i ≠ j then ev i * ev j else 0 := by
      intro i j; split_ifs
      · exact mul_nonneg (le_of_lt (hlam_pos i)) (le_of_lt (hlam_pos j))
      · exact le_refl 0
    have hinner : ev a * ev b ≤ ∑ j : Fin 4, if a ≠ j then ev a * ev j else 0 := by
      have h1 := Finset.single_le_sum (fun j _ => hnonneg a j) (Finset.mem_univ b)
      simpa [hab] using h1
    exact hinner.trans (Finset.single_le_sum
      (fun i _ => Finset.sum_nonneg fun j _ => hnonneg i j) (Finset.mem_univ a))
  have hlam_le : ∀ k : Fin 4, ev k ≤ Real.sqrt ((72 * C ^ 2) ^ 3) := by
    intro k
    have hE_nonneg : 0 ≤ E := le_trans (mul_nonneg (le_of_lt (hlam_pos 0)) (le_of_lt (hlam_pos 1)))
      (hpair_le 0 1 (by decide))
    have hsq : (ev k) ^ 2 ≤ E ^ 3 := by
      have hprod : (ev k) ^ 2 = ∏ j ∈ Finset.univ.erase k, (ev k * ev j) := by
        rw [Finset.prod_mul_distrib, Finset.prod_const, Finset.card_erase_of_mem (Finset.mem_univ k),
          Finset.card_fin]
        have hdet' : ev k * ∏ j ∈ Finset.univ.erase k, ev j = 1 := by
          rw [Finset.mul_prod_erase _ _ (Finset.mem_univ k), hdetS]
        calc (ev k) ^ 2
            = (ev k) ^ 2 * 1 := by ring
          _ = (ev k) ^ 2 * (ev k * ∏ j ∈ Finset.univ.erase k, ev j) := by rw [hdet']
          _ = (ev k) ^ (4 - 1) * ∏ j ∈ Finset.univ.erase k, ev j := by ring
      rw [hprod]
      calc ∏ j ∈ Finset.univ.erase k, (ev k * ev j)
          ≤ ∏ _j ∈ Finset.univ.erase k, E := by
            have hle_prod : ∀ s : Finset (Fin 4), (∀ j ∈ s, 0 ≤ ev k * ev j ∧ ev k * ev j ≤ E) →
                ∏ j ∈ s, (ev k * ev j) ≤ ∏ _j ∈ s, E := by
              intro s
              induction s using Finset.cons_induction with
              | empty => intro _; simp
              | cons a s ha ih =>
                intro hs
                rw [Finset.prod_cons, Finset.prod_cons]
                have ha' := hs a (Finset.mem_cons_self a s)
                have hs' := ih fun j hj => hs j (Finset.mem_cons_of_mem hj)
                have hprod_nn : 0 ≤ ∏ j ∈ s, (ev k * ev j) :=
                  Finset.prod_nonneg fun j hj => (hs j (Finset.mem_cons_of_mem hj)).1
                exact mul_le_mul ha'.2 hs' hprod_nn (le_trans ha'.1 ha'.2)
            exact hle_prod _ fun j hj =>
              ⟨mul_nonneg (le_of_lt (hlam_pos k)) (le_of_lt (hlam_pos j)),
               hpair_le k j (Finset.ne_of_mem_erase hj).symm⟩
        _ = E ^ 3 := by
            rw [Finset.prod_const, Finset.card_erase_of_mem (Finset.mem_univ k), Finset.card_fin]
    have hsq2 : (ev k) ^ 2 ≤ (72 * C ^ 2) ^ 3 :=
      hsq.trans (pow_le_pow_left₀ hE_nonneg hbound_tr 3)
    exact Real.le_sqrt_of_sq_le hsq2
  have htr_le : S.trace ≤ 4 * Real.sqrt ((72 * C ^ 2) ^ 3) := by
    rw [htrS]
    calc ∑ k : Fin 4, ev k
        ≤ ∑ _k : Fin 4, Real.sqrt ((72 * C ^ 2) ^ 3) :=
          Finset.sum_le_sum fun k _ => hlam_le k
      _ = 4 * Real.sqrt ((72 * C ^ 2) ^ 3) := by simp
  intro i j
  have hsqA : (A.1 i j) ^ 2 ≤ S.trace := by
    have htrA : S.trace = ∑ c : Fin 4, ∑ r : Fin 4, (A.1 r c) ^ 2 := by
      simp [S, Matrix.trace, Matrix.diag_apply, Matrix.mul_apply, sq]
    rw [htrA]
    have h1 : (A.1 i j) ^ 2 ≤ ∑ r : Fin 4, (A.1 r j) ^ 2 :=
      Finset.single_le_sum (f := fun r => (A.1 r j) ^ 2) (fun r _ => sq_nonneg _) (Finset.mem_univ i)
    exact h1.trans (Finset.single_le_sum (f := fun c => ∑ r : Fin 4, (A.1 r c) ^ 2)
      (fun c _ => Finset.sum_nonneg fun r _ => sq_nonneg _) (Finset.mem_univ j))
  exact Real.abs_le_sqrt (hsqA.trans htr_le)

/-! ### 5. Finite Index (`≤ 4`) of `phiMat '' SL4` in `O(B6)` -/

def block6 (A B C D : Matrix (Fin 3) (Fin 3) ℝ) : Matrix (Fin 6) (Fin 6) ℝ :=
  Matrix.of fun i j =>
    if hi : i.1 < 3 then
      if hj : j.1 < 3 then A ⟨i.1, hi⟩ ⟨j.1, hj⟩ else B ⟨i.1, hi⟩ ⟨j.1 - 3, by omega⟩
    else
      if hj : j.1 < 3 then C ⟨i.1 - 3, by omega⟩ ⟨j.1, hj⟩ else D ⟨i.1 - 3, by omega⟩ ⟨j.1 - 3, by omega⟩

lemma block6_mulVec (A B C D : Matrix (Fin 3) (Fin 3) ℝ) (x y : Fin 3 → ℝ) :
    block6 A B C D *ᵥ dwVec x y = dwVec (A *ᵥ x + B *ᵥ y) (C *ᵥ x + D *ᵥ y) := by
  ext i
  fin_cases i <;>
    simp [block6, dwVec, Matrix.mulVec, dotProduct, Fin.sum_univ_six, Fin.sum_univ_three] <;> ring

lemma block6_mul (A₁ B₁ C₁ D₁ A₂ B₂ C₂ D₂ : Matrix (Fin 3) (Fin 3) ℝ) :
    block6 A₁ B₁ C₁ D₁ * block6 A₂ B₂ C₂ D₂ =
      block6 (A₁ * A₂ + B₁ * C₂) (A₁ * B₂ + B₁ * D₂)
             (C₁ * A₂ + D₁ * C₂) (C₁ * B₂ + D₁ * D₂) := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [block6, Matrix.mul_apply, Fin.sum_univ_six, Fin.sum_univ_three] <;> ring

lemma block6_transpose (A B C D : Matrix (Fin 3) (Fin 3) ℝ) :
    (block6 A B C D)ᵀ = block6 Aᵀ Cᵀ Bᵀ Dᵀ := by
  ext i j; fin_cases i <;> fin_cases j <;> simp [block6]

lemma block6_one : block6 1 0 0 1 = 1 := by
  ext i j; fin_cases i <;> fin_cases j <;> simp [block6, Matrix.one_apply]

def Pxy : Matrix (Fin 6) (Fin 6) ℝ := block6 1 1 1 (-1)

def J0 : Matrix (Fin 6) (Fin 6) ℝ := block6 1 0 0 (-1)

lemma Pxy_transpose : Pxyᵀ = Pxy := by
  simp [Pxy, block6_transpose]

lemma Pxy_mul_Pxy : Pxy * Pxy = (2 : ℝ) • 1 := by
  rw [Pxy, block6_mul]
  ext i j; fin_cases i <;> fin_cases j <;> simp [block6, Matrix.one_apply] <;> norm_num

lemma Pxy_inv_mul : ((1 / 2 : ℝ) • Pxy) * Pxy = 1 := by
  rw [Matrix.smul_mul, Pxy_mul_Pxy, smul_smul]; norm_num

lemma Pxy_mul_inv : Pxy * ((1 / 2 : ℝ) • Pxy) = 1 := by
  rw [Matrix.mul_smul, Pxy_mul_Pxy, smul_smul]; norm_num

lemma Pxy_B6_Pxy : Pxyᵀ * B6 * Pxy = J0 := by
  have hB6 : B6 = block6 0 ((1 / 2 : ℝ) • 1) ((1 / 2 : ℝ) • 1) 0 := by
    ext i j; fin_cases i <;> fin_cases j <;> simp [B6, block6, Matrix.one_apply]
  rw [Pxy_transpose, Pxy, hB6, block6_mul, block6_mul]
  ext i j; fin_cases i <;> fin_cases j <;> simp [J0, block6, Matrix.one_apply] <;> norm_num

lemma J0_transpose : J0ᵀ = J0 := by simp [J0, block6_transpose]

lemma J0_mul_J0 : J0 * J0 = 1 := by
  rw [J0, block6_mul]; simpa using block6_one

def signFlip (s1 s2 : Bool) : Matrix (Fin 6) (Fin 6) ℝ :=
  match s1, s2 with
  | false, false => 1
  | true, true => -1
  | false, true => block6 0 1 1 0
  | true, false => block6 0 (-1) (-1) 0

lemma Pxy_signDiag_PxyInv (s1 s2 : Bool) :
    Pxy * block6 ((if s1 then (-1 : ℝ) else 1) • 1) 0 0 ((if s2 then (-1 : ℝ) else 1) • 1) *
      ((1 / 2 : ℝ) • Pxy) = signFlip s1 s2 := by
  rw [Matrix.mul_smul, Pxy, block6_mul, block6_mul]
  cases s1 <;> cases s2 <;>
    (ext i j; fin_cases i <;> fin_cases j <;>
      simp [signFlip, block6, Matrix.one_apply] <;> norm_num)

/-! #### 5a. Functional calculus uniqueness on orthogonal diagonalizations -/

lemma conj_diagonal_comp_eq {n : ℕ} (U Q : Matrix (Fin n) (Fin n) ℝ)
    (hU : U * Uᵀ = 1) (hU' : Uᵀ * U = 1) (hQ : Q * Qᵀ = 1) (hQ' : Qᵀ * Q = 1)
    (r s : Fin n → ℝ) (h : U * Matrix.diagonal r * Uᵀ = Q * Matrix.diagonal s * Qᵀ)
    (f : ℝ → ℝ) :
    U * Matrix.diagonal (f ∘ r) * Uᵀ = Q * Matrix.diagonal (f ∘ s) * Qᵀ := by
  let W := Uᵀ * Q
  have hW : Matrix.diagonal r * W = W * Matrix.diagonal s := by
    calc Matrix.diagonal r * (Uᵀ * Q)
        = (Uᵀ * U) * Matrix.diagonal r * (Uᵀ * Q) := by rw [hU', Matrix.one_mul]
      _ = Uᵀ * (U * Matrix.diagonal r * Uᵀ) * Q := by simp only [Matrix.mul_assoc]
      _ = Uᵀ * (Q * Matrix.diagonal s * Qᵀ) * Q := by rw [h]
      _ = Uᵀ * Q * Matrix.diagonal s * (Qᵀ * Q) := by simp only [Matrix.mul_assoc]
      _ = (Uᵀ * Q) * Matrix.diagonal s := by rw [hQ', Matrix.mul_one]
  have hWf : Matrix.diagonal (f ∘ r) * W = W * Matrix.diagonal (f ∘ s) := by
    ext i j
    have hij := congr_fun (congr_fun hW i) j
    simp only [Matrix.diagonal_mul, Matrix.mul_diagonal, Function.comp_apply] at hij ⊢
    by_cases hw : W i j = 0
    · simp [hw]
    · have hrs : r i = s j := mul_right_cancel₀ hw (by linarith)
      rw [hrs, mul_comm]
  calc U * Matrix.diagonal (f ∘ r) * Uᵀ
      = U * (Matrix.diagonal (f ∘ r) * W) * Qᵀ := by
          simp only [W, Matrix.mul_assoc, hQ, Matrix.mul_one]
    _ = U * (W * Matrix.diagonal (f ∘ s)) * Qᵀ := by rw [hWf]
    _ = Q * Matrix.diagonal (f ∘ s) * Qᵀ := by
          simp only [W, Matrix.mul_assoc]; rw [← Matrix.mul_assoc U Uᵀ, hU, Matrix.one_mul]

/-! #### 5b. Quaternion double cover `S³ → SO(3)` and `SO(3) × SO(3) ⊂ Φ(SL4)` -/

def quatRot (a b c e : ℝ) : Matrix (Fin 3) (Fin 3) ℝ :=
  !![a ^ 2 + b ^ 2 - c ^ 2 - e ^ 2, 2 * (b * c - a * e), 2 * (b * e + a * c);
     2 * (b * c + a * e), a ^ 2 - b ^ 2 + c ^ 2 - e ^ 2, 2 * (c * e - a * b);
     2 * (b * e - a * c), 2 * (c * e + a * b), a ^ 2 - b ^ 2 - c ^ 2 + e ^ 2]

lemma quatRot_mul (a₁ b₁ c₁ e₁ a₂ b₂ c₂ e₂ : ℝ) :
    quatRot a₁ b₁ c₁ e₁ * quatRot a₂ b₂ c₂ e₂ =
      quatRot (a₁ * a₂ - b₁ * b₂ - c₁ * c₂ - e₁ * e₂)
              (a₁ * b₂ + b₁ * a₂ + c₁ * e₂ - e₁ * c₂)
              (a₁ * c₂ - b₁ * e₂ + c₁ * a₂ + e₁ * b₂)
              (a₁ * e₂ + b₁ * c₂ - c₁ * b₂ + e₁ * a₂) := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [quatRot, Matrix.mul_apply, Fin.sum_univ_three] <;> ring

def quatLeft (a b c e : ℝ) (hq : a ^ 2 + b ^ 2 + c ^ 2 + e ^ 2 = 1) : SL4 :=
  ⟨!![a, -e, c, b;
      e, a, -b, c;
      -c, b, a, e;
      -b, -c, -e, a], by
    rw [Matrix.det_succ_row_zero]
    simp [Matrix.det_fin_three, Fin.sum_univ_four, Matrix.submatrix, Fin.succAbove]
    linear_combination (a ^ 2 + b ^ 2 + c ^ 2 + e ^ 2 + 1) * hq⟩

def quatRight (a b c e : ℝ) (hq : a ^ 2 + b ^ 2 + c ^ 2 + e ^ 2 = 1) : SL4 :=
  ⟨!![a, -e, c, -b;
      e, a, -b, -c;
      -c, b, a, -e;
      b, c, e, a], by
    rw [Matrix.det_succ_row_zero]
    simp [Matrix.det_fin_three, Fin.sum_univ_four, Matrix.submatrix, Fin.succAbove]
    linear_combination (a ^ 2 + b ^ 2 + c ^ 2 + e ^ 2 + 1) * hq⟩

lemma phiMat_quatLeft (a b c e : ℝ) (hq : a ^ 2 + b ^ 2 + c ^ 2 + e ^ 2 = 1) :
    phiMat (quatLeft a b c e hq) = Pxy * block6 (quatRot a b c e) 0 0 1 * ((1 / 2 : ℝ) • Pxy) := by
  suffices ∀ x y : Fin 3 → ℝ,
      phiMat (quatLeft a b c e hq) *ᵥ (Pxy *ᵥ dwVec x y) =
        Pxy *ᵥ dwVec (quatRot a b c e *ᵥ x) y by
    ext i j
    have h1 := congr_fun (this (dPart (((1 / 2 : ℝ) • Pxy) *ᵥ Pi.single j 1))
      (wPart (((1 / 2 : ℝ) • Pxy) *ᵥ Pi.single j 1))) i
    rw [dwVec_dPart_wPart, Matrix.mulVec_mulVec, Matrix.mulVec_mulVec, Matrix.mul_assoc,
      Pxy_mul_inv, Matrix.mul_one] at h1
    have h2 : (Pxy * block6 (quatRot a b c e) 0 0 1 * ((1 / 2 : ℝ) • Pxy)) *ᵥ Pi.single j 1 =
        Pxy *ᵥ dwVec (quatRot a b c e *ᵥ dPart (((1 / 2 : ℝ) • Pxy) *ᵥ Pi.single j 1))
          (wPart (((1 / 2 : ℝ) • Pxy) *ᵥ Pi.single j 1)) := by
      rw [Matrix.mul_assoc, ← Matrix.mulVec_mulVec, ← Matrix.mulVec_mulVec]
      conv_lhs => rw [← dwVec_dPart_wPart (((1 / 2 : ℝ) • Pxy) *ᵥ Pi.single j 1)]
      simp only [block6_mulVec, Matrix.zero_mulVec, add_zero, zero_add, Matrix.one_mulVec]
    have h2i := congr_fun h2 i
    simpa [Matrix.mulVec_single] using h1.trans h2i.symm
  intro x y
  simp only [Pxy, block6_mulVec, Matrix.one_mulVec, Matrix.neg_mulVec, phiMat_mulVec]
  ext i
  fin_cases i <;>
    simp [quatLeft, quatRot, unskew, skewMat, dwVec, dPart, wPart,
      Matrix.mul_apply, Matrix.mulVec, dotProduct, Fin.sum_univ_four, Fin.sum_univ_three]
  · linear_combination y 0 * hq
  · linear_combination y 1 * hq
  · linear_combination y 2 * hq
  · linear_combination -y 0 * hq
  · linear_combination -y 1 * hq
  · linear_combination -y 2 * hq

lemma phiMat_quatRight (a b c e : ℝ) (hq : a ^ 2 + b ^ 2 + c ^ 2 + e ^ 2 = 1) :
    phiMat (quatRight a b c e hq) = Pxy * block6 1 0 0 (quatRot a b c e) * ((1 / 2 : ℝ) • Pxy) := by
  suffices ∀ x y : Fin 3 → ℝ,
      phiMat (quatRight a b c e hq) *ᵥ (Pxy *ᵥ dwVec x y) =
        Pxy *ᵥ dwVec x (quatRot a b c e *ᵥ y) by
    ext i j
    have h1 := congr_fun (this (dPart (((1 / 2 : ℝ) • Pxy) *ᵥ Pi.single j 1))
      (wPart (((1 / 2 : ℝ) • Pxy) *ᵥ Pi.single j 1))) i
    rw [dwVec_dPart_wPart, Matrix.mulVec_mulVec, Matrix.mulVec_mulVec, Matrix.mul_assoc,
      Pxy_mul_inv, Matrix.mul_one] at h1
    have h2 : (Pxy * block6 1 0 0 (quatRot a b c e) * ((1 / 2 : ℝ) • Pxy)) *ᵥ Pi.single j 1 =
        Pxy *ᵥ dwVec (dPart (((1 / 2 : ℝ) • Pxy) *ᵥ Pi.single j 1))
          (quatRot a b c e *ᵥ wPart (((1 / 2 : ℝ) • Pxy) *ᵥ Pi.single j 1)) := by
      rw [Matrix.mul_assoc, ← Matrix.mulVec_mulVec, ← Matrix.mulVec_mulVec]
      conv_lhs => rw [← dwVec_dPart_wPart (((1 / 2 : ℝ) • Pxy) *ᵥ Pi.single j 1)]
      simp only [block6_mulVec, Matrix.zero_mulVec, add_zero, zero_add, Matrix.one_mulVec]
    have h2i := congr_fun h2 i
    simpa [Matrix.mulVec_single] using h1.trans h2i.symm
  intro x y
  simp only [Pxy, block6_mulVec, Matrix.one_mulVec, Matrix.neg_mulVec, phiMat_mulVec]
  ext i
  fin_cases i <;>
    simp [quatRight, quatRot, unskew, skewMat, dwVec, dPart, wPart,
      Matrix.mul_apply, Matrix.mulVec, dotProduct, Fin.sum_univ_four, Fin.sum_univ_three]
  · linear_combination x 0 * hq
  · linear_combination x 1 * hq
  · linear_combination x 2 * hq
  · linear_combination x 0 * hq
  · linear_combination x 1 * hq
  · linear_combination x 2 * hq

lemma exists_quat_of_SO3_trace_pos (R : Matrix (Fin 3) (Fin 3) ℝ)
    (hR : R * Rᵀ = 1) (hdet : R.det = 1) (htr : 0 < 1 + R 0 0 + R 1 1 + R 2 2) :
    ∃ a b c e : ℝ, a ^ 2 + b ^ 2 + c ^ 2 + e ^ 2 = 1 ∧ quatRot a b c e = R := by
  have hRT : Rᵀ * R = 1 := mul_eq_one_comm.mp hR
  have hcof : R.adjugate = Rᵀ := by
    have h1 : R * R.adjugate = 1 := by rw [Matrix.mul_adjugate, hdet, one_smul]
    calc R.adjugate = (Rᵀ * R) * R.adjugate := by rw [hRT, Matrix.one_mul]
      _ = Rᵀ * (R * R.adjugate) := by rw [Matrix.mul_assoc]
      _ = Rᵀ := by rw [h1, Matrix.mul_one]
  have hrr : ∀ i j : Fin 3, ∑ k : Fin 3, R i k * R j k = if i = j then 1 else 0 := fun i j => by
    have := congr_fun (congr_fun hR i) j
    simpa [Matrix.mul_apply, Matrix.one_apply] using this
  have hcc : ∀ i j : Fin 3, ∑ k : Fin 3, R k i * R k j = if i = j then 1 else 0 := fun i j => by
    have := congr_fun (congr_fun hRT i) j
    simpa [Matrix.mul_apply, Matrix.one_apply] using this
  have hentry : ∀ i j : Fin 3, (R.updateRow j (Pi.single i 1)).det = R j i := fun i j => by
    have h := congr_fun (congr_fun hcof i) j; simpa [Matrix.adjugate_apply] using h
  have r00 := hrr 0 0; have r11 := hrr 1 1; have r22 := hrr 2 2
  have r01 := hrr 0 1; have r02 := hrr 0 2; have r12 := hrr 1 2
  have c00 := hcc 0 0; have c11 := hcc 1 1; have c22 := hcc 2 2
  have c01 := hcc 0 1; have c02 := hcc 0 2; have c12 := hcc 1 2
  simp only [Fin.sum_univ_three, ↓reduceIte, Fin.reduceEq] at r00 r11 r22 r01 r02 r12 c00 c11 c22 c01 c02 c12
  have hc00 : R 1 1 * R 2 2 - R 1 2 * R 2 1 = R 0 0 := by
    have := hentry 0 0; simp [Matrix.det_fin_three, Matrix.updateRow_apply] at this; linarith
  have hc01 : -(R 1 0 * R 2 2 - R 1 2 * R 2 0) = R 0 1 := by
    have := hentry 1 0; simp [Matrix.det_fin_three, Matrix.updateRow_apply] at this; linarith
  have hc02 : R 1 0 * R 2 1 - R 1 1 * R 2 0 = R 0 2 := by
    have := hentry 2 0; simp [Matrix.det_fin_three, Matrix.updateRow_apply] at this; linarith
  have hc10 : -(R 0 1 * R 2 2 - R 0 2 * R 2 1) = R 1 0 := by
    have := hentry 0 1; simp [Matrix.det_fin_three, Matrix.updateRow_apply] at this; linarith
  have hc11 : R 0 0 * R 2 2 - R 0 2 * R 2 0 = R 1 1 := by
    have := hentry 1 1; simp [Matrix.det_fin_three, Matrix.updateRow_apply] at this; linarith
  have hc12 : -(R 0 0 * R 2 1 - R 0 1 * R 2 0) = R 1 2 := by
    have := hentry 2 1; simp [Matrix.det_fin_three, Matrix.updateRow_apply] at this; linarith
  have hc20 : R 0 1 * R 1 2 - R 0 2 * R 1 1 = R 2 0 := by
    have := hentry 0 2; simp [Matrix.det_fin_three, Matrix.updateRow_apply] at this; linarith
  have hc21 : -(R 0 0 * R 1 2 - R 0 2 * R 1 0) = R 2 1 := by
    have := hentry 1 2; simp [Matrix.det_fin_three, Matrix.updateRow_apply] at this; linarith
  have hc22 : R 0 0 * R 1 1 - R 0 1 * R 1 0 = R 2 2 := by
    have := hentry 2 2; simp [Matrix.det_fin_three, Matrix.updateRow_apply] at this; linarith
  obtain ⟨a, ha_pos, ha_sq⟩ : ∃ a : ℝ, 0 < a ∧ 4 * a ^ 2 = 1 + R 0 0 + R 1 1 + R 2 2 :=
    ⟨Real.sqrt (1 + R 0 0 + R 1 1 + R 2 2) / 2, by positivity, by
      rw [div_pow, Real.sq_sqrt (le_of_lt htr)]; ring⟩
  have h4a_ne : (4 * a : ℝ) ≠ 0 := by positivity
  let b := (R 2 1 - R 1 2) / (4 * a)
  let c := (R 0 2 - R 2 0) / (4 * a)
  let e := (R 1 0 - R 0 1) / (4 * a)
  have hb : 4 * a * b = R 2 1 - R 1 2 := mul_div_cancel₀ _ h4a_ne
  have hc : 4 * a * c = R 0 2 - R 2 0 := mul_div_cancel₀ _ h4a_ne
  have he : 4 * a * e = R 1 0 - R 0 1 := mul_div_cancel₀ _ h4a_ne
  have hnorm : a ^ 2 + b ^ 2 + c ^ 2 + e ^ 2 = 1 := by
    have hmul : 16 * a ^ 2 * (a ^ 2 + b ^ 2 + c ^ 2 + e ^ 2) = 16 * a ^ 2 := by
      have h1 : 16 * a ^ 2 * (a ^ 2 + b ^ 2 + c ^ 2 + e ^ 2) =
          (4 * a ^ 2) ^ 2 + (4 * a * b) ^ 2 + (4 * a * c) ^ 2 + (4 * a * e) ^ 2 := by ring
      rw [h1, ha_sq, hb, hc, he]
      linear_combination (r00 + r11 + r22) + 2 * hc00 + 2 * hc11 + 2 * hc22 - 4 * ha_sq
    exact mul_left_cancel₀ (by positivity : (16 * a ^ 2 : ℝ) ≠ 0) (by linarith)
  refine ⟨a, b, c, e, hnorm, ?_⟩
  ext i j
  have hclear : ∀ lhs rhs : ℝ, 16 * a ^ 2 * lhs = 16 * a ^ 2 * rhs → lhs = rhs :=
    fun _ _ h => mul_left_cancel₀ (by positivity : (16 * a ^ 2 : ℝ) ≠ 0) h
  fin_cases i <;> fin_cases j <;> apply hclear <;> simp only [quatRot, Matrix.of_apply,
    Matrix.cons_val', Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_fin_one,
    Matrix.head_cons, Matrix.empty_val', Fin.isValue]
  · calc 16 * a ^ 2 * (a ^ 2 + b ^ 2 - c ^ 2 - e ^ 2)
        = (4 * a ^ 2) ^ 2 + (4 * a * b) ^ 2 - (4 * a * c) ^ 2 - (4 * a * e) ^ 2 := by ring
      _ = 16 * a ^ 2 * R 0 0 := by
          rw [hb, hc, he]
          linear_combination (4 * a ^ 2 + (1 + R 0 0 + R 1 1 + R 2 2) - 4 * R 0 0) * ha_sq - r00 - 2 * c00 + r11 + r22 + 2 * hc00 - 2 * hc11 - 2 * hc22
  · calc 16 * a ^ 2 * (2 * (b * c - a * e))
        = 2 * ((4 * a * b) * (4 * a * c) - (4 * a ^ 2) * (4 * a * e)) := by ring
      _ = 16 * a ^ 2 * R 0 1 := by
          rw [hb, hc, he]
          linear_combination (-2 * (R 1 0 + R 0 1)) * ha_sq - 2 * r01 - 2 * c01 + 2 * hc01 + 2 * hc10
  · calc 16 * a ^ 2 * (2 * (b * e + a * c))
        = 2 * ((4 * a * b) * (4 * a * e) + (4 * a ^ 2) * (4 * a * c)) := by ring
      _ = 16 * a ^ 2 * R 0 2 := by
          rw [hb, hc, he]
          linear_combination (-2 * (R 0 2 + R 2 0)) * ha_sq - 2 * r02 - 2 * c02 + 2 * hc02 + 2 * hc20
  · calc 16 * a ^ 2 * (2 * (b * c + a * e))
        = 2 * ((4 * a * b) * (4 * a * c) + (4 * a ^ 2) * (4 * a * e)) := by ring
      _ = 16 * a ^ 2 * R 1 0 := by
          rw [hb, hc, he]
          linear_combination (-2 * (R 0 1 + R 1 0)) * ha_sq - 2 * r01 - 2 * c01 + 2 * hc01 + 2 * hc10
  · calc 16 * a ^ 2 * (a ^ 2 - b ^ 2 + c ^ 2 - e ^ 2)
        = (4 * a ^ 2) ^ 2 - (4 * a * b) ^ 2 + (4 * a * c) ^ 2 - (4 * a * e) ^ 2 := by ring
      _ = 16 * a ^ 2 * R 1 1 := by
          rw [hb, hc, he]
          linear_combination (4 * a ^ 2 + (1 + R 0 0 + R 1 1 + R 2 2) - 4 * R 1 1) * ha_sq + r00 - r11 - 2 * c11 + r22 - 2 * hc00 + 2 * hc11 - 2 * hc22
  · calc 16 * a ^ 2 * (2 * (c * e - a * b))
        = 2 * ((4 * a * c) * (4 * a * e) - (4 * a ^ 2) * (4 * a * b)) := by ring
      _ = 16 * a ^ 2 * R 1 2 := by
          rw [hb, hc, he]
          linear_combination (-2 * (R 2 1 + R 1 2)) * ha_sq - 2 * r12 - 2 * c12 + 2 * hc12 + 2 * hc21
  · calc 16 * a ^ 2 * (2 * (b * e - a * c))
        = 2 * ((4 * a * b) * (4 * a * e) - (4 * a ^ 2) * (4 * a * c)) := by ring
      _ = 16 * a ^ 2 * R 2 0 := by
          rw [hb, hc, he]
          linear_combination (-2 * (R 0 2 + R 2 0)) * ha_sq - 2 * r02 - 2 * c02 + 2 * hc02 + 2 * hc20
  · calc 16 * a ^ 2 * (2 * (c * e + a * b))
        = 2 * ((4 * a * c) * (4 * a * e) + (4 * a ^ 2) * (4 * a * b)) := by ring
      _ = 16 * a ^ 2 * R 2 1 := by
          rw [hb, hc, he]
          linear_combination (-2 * (R 1 2 + R 2 1)) * ha_sq - 2 * r12 - 2 * c12 + 2 * hc12 + 2 * hc21
  · calc 16 * a ^ 2 * (a ^ 2 - b ^ 2 - c ^ 2 + e ^ 2)
        = (4 * a ^ 2) ^ 2 - (4 * a * b) ^ 2 - (4 * a * c) ^ 2 + (4 * a * e) ^ 2 := by ring
      _ = 16 * a ^ 2 * R 2 2 := by
          rw [hb, hc, he]
          linear_combination (4 * a ^ 2 + (1 + R 0 0 + R 1 1 + R 2 2) - 4 * R 2 2) * ha_sq - r00 + 2 * c00 - r11 + 2 * c11 - 3 * r22 - 2 * hc00 - 2 * hc11 + 2 * hc22

lemma exists_quat_of_SO3 (R : Matrix (Fin 3) (Fin 3) ℝ) (hR : R * Rᵀ = 1) (hdet : R.det = 1) :
    ∃ a b c e : ℝ, a ^ 2 + b ^ 2 + c ^ 2 + e ^ 2 = 1 ∧ quatRot a b c e = R := by
  have hsum : (1 + R 0 0 + R 1 1 + R 2 2) + (1 + R 0 0 - R 1 1 - R 2 2) +
      (1 - R 0 0 + R 1 1 - R 2 2) + (1 - R 0 0 - R 1 1 + R 2 2) = 4 := by ring
  by_cases h0 : 0 < 1 + R 0 0 + R 1 1 + R 2 2
  · exact exists_quat_of_SO3_trace_pos R hR hdet h0
  · by_cases h1 : 0 < 1 + R 0 0 - R 1 1 - R 2 2
    · let D : Matrix (Fin 3) (Fin 3) ℝ := quatRot 0 1 0 0
      have hD_orth : D * Dᵀ = 1 := by
        ext i j; fin_cases i <;> fin_cases j <;> simp [D, quatRot, Matrix.mul_apply, Fin.sum_univ_three]
      have hD_det : D.det = 1 := by simp [D, quatRot, Matrix.det_fin_three]
      have hD_sq : D * D = 1 := by
        ext i j; fin_cases i <;> fin_cases j <;> simp [D, quatRot, Matrix.mul_apply, Fin.sum_univ_three]
      have hRD_orth : (R * D) * (R * D)ᵀ = 1 := by
        rw [Matrix.transpose_mul, Matrix.mul_assoc, ← Matrix.mul_assoc D, hD_orth, Matrix.one_mul, hR]
      have hRD_det : (R * D).det = 1 := by rw [Matrix.det_mul, hdet, hD_det, mul_one]
      have hRD_tr : 0 < 1 + (R * D) 0 0 + (R * D) 1 1 + (R * D) 2 2 := by
        simp [D, quatRot, Matrix.mul_apply, Fin.sum_univ_three]; linarith
      obtain ⟨a, b, c, e, hq, hRD⟩ := exists_quat_of_SO3_trace_pos (R * D) hRD_orth hRD_det hRD_tr
      refine ⟨-b, a, e, -c, by linarith, ?_⟩
      have hmul := quatRot_mul a b c e 0 1 0 0
      have hq' : quatRot (-b) a e (-c) = quatRot a b c e * D := by
        simpa [D] using hmul.symm
      rw [hq', hRD, Matrix.mul_assoc, hD_sq, Matrix.mul_one]
    · by_cases h2 : 0 < 1 - R 0 0 + R 1 1 - R 2 2
      · let D : Matrix (Fin 3) (Fin 3) ℝ := quatRot 0 0 1 0
        have hD_orth : D * Dᵀ = 1 := by
          ext i j; fin_cases i <;> fin_cases j <;> simp [D, quatRot, Matrix.mul_apply, Fin.sum_univ_three]
        have hD_det : D.det = 1 := by simp [D, quatRot, Matrix.det_fin_three]
        have hD_sq : D * D = 1 := by
          ext i j; fin_cases i <;> fin_cases j <;> simp [D, quatRot, Matrix.mul_apply, Fin.sum_univ_three]
        have hRD_orth : (R * D) * (R * D)ᵀ = 1 := by
          rw [Matrix.transpose_mul, Matrix.mul_assoc, ← Matrix.mul_assoc D, hD_orth, Matrix.one_mul, hR]
        have hRD_det : (R * D).det = 1 := by rw [Matrix.det_mul, hdet, hD_det, mul_one]
        have hRD_tr : 0 < 1 + (R * D) 0 0 + (R * D) 1 1 + (R * D) 2 2 := by
          simp [D, quatRot, Matrix.mul_apply, Fin.sum_univ_three]; linarith
        obtain ⟨a, b, c, e, hq, hRD⟩ := exists_quat_of_SO3_trace_pos (R * D) hRD_orth hRD_det hRD_tr
        refine ⟨-c, -e, a, b, by linarith, ?_⟩
        have hmul := quatRot_mul a b c e 0 0 1 0
        have hq' : quatRot (-c) (-e) a b = quatRot a b c e * D := by
          simpa [D] using hmul.symm
        rw [hq', hRD, Matrix.mul_assoc, hD_sq, Matrix.mul_one]
      · have h3 : 0 < 1 - R 0 0 - R 1 1 + R 2 2 := by linarith
        let D : Matrix (Fin 3) (Fin 3) ℝ := quatRot 0 0 0 1
        have hD_orth : D * Dᵀ = 1 := by
          ext i j; fin_cases i <;> fin_cases j <;> simp [D, quatRot, Matrix.mul_apply, Fin.sum_univ_three]
        have hD_det : D.det = 1 := by simp [D, quatRot, Matrix.det_fin_three]
        have hD_sq : D * D = 1 := by
          ext i j; fin_cases i <;> fin_cases j <;> simp [D, quatRot, Matrix.mul_apply, Fin.sum_univ_three]
        have hRD_orth : (R * D) * (R * D)ᵀ = 1 := by
          rw [Matrix.transpose_mul, Matrix.mul_assoc, ← Matrix.mul_assoc D, hD_orth, Matrix.one_mul, hR]
        have hRD_det : (R * D).det = 1 := by rw [Matrix.det_mul, hdet, hD_det, mul_one]
        have hRD_tr : 0 < 1 + (R * D) 0 0 + (R * D) 1 1 + (R * D) 2 2 := by
          simp [D, quatRot, Matrix.mul_apply, Fin.sum_univ_three]; linarith
        obtain ⟨a, b, c, e, hq, hRD⟩ := exists_quat_of_SO3_trace_pos (R * D) hRD_orth hRD_det hRD_tr
        refine ⟨-e, c, -b, a, by linarith, ?_⟩
        have hmul := quatRot_mul a b c e 0 0 0 1
        have hq' : quatRot (-e) c (-b) a = quatRot a b c e * D := by
          simpa [D] using hmul.symm
        rw [hq', hRD, Matrix.mul_assoc, hD_sq, Matrix.mul_one]

lemma exists_sl4_of_block6_SO3 (R₁ R₂ : Matrix (Fin 3) (Fin 3) ℝ)
    (hR₁ : R₁ * R₁ᵀ = 1) (hd₁ : R₁.det = 1)
    (hR₂ : R₂ * R₂ᵀ = 1) (hd₂ : R₂.det = 1) :
    ∃ A : SL4, Pxy * block6 R₁ 0 0 R₂ * ((1 / 2 : ℝ) • Pxy) = phiMat A := by
  obtain ⟨a₁, b₁, c₁, e₁, hq₁, hQ₁⟩ := exists_quat_of_SO3 R₁ hR₁ hd₁
  obtain ⟨a₂, b₂, c₂, e₂, hq₂, hQ₂⟩ := exists_quat_of_SO3 R₂ hR₂ hd₂
  refine ⟨quatLeft a₁ b₁ c₁ e₁ hq₁ * quatRight a₂ b₂ c₂ e₂ hq₂, ?_⟩
  rw [phiMat_mul, phiMat_quatLeft, phiMat_quatRight, hQ₁, hQ₂]
  have hmid : ((1 / 2 : ℝ) • Pxy) * Pxy = 1 := Pxy_inv_mul
  calc Pxy * block6 R₁ 0 0 R₂ * ((1 / 2 : ℝ) • Pxy)
      = Pxy * (block6 R₁ 0 0 1 * block6 1 0 0 R₂) * ((1 / 2 : ℝ) • Pxy) := by
          rw [block6_mul]; simp
    _ = (Pxy * block6 R₁ 0 0 1 * ((1 / 2 : ℝ) • Pxy)) *
        (Pxy * block6 1 0 0 R₂ * ((1 / 2 : ℝ) • Pxy)) := by
          simp only [Matrix.mul_assoc]
          rw [← Matrix.mul_assoc ((1 / 2 : ℝ) • Pxy) Pxy, hmid, Matrix.one_mul]

/-! #### 5c. 3×3 SVD with `u, v ∈ SO(3)` and diagonal hyperbolic boosts in `Φ(SL4)` -/

lemma exists_unit_perp3 (x : Fin 3 → ℝ) :
    ∃ y : Fin 3 → ℝ, dot3 y y = 1 ∧ dot3 x y = 0 := by
  by_cases h : x 0 = 0 ∧ x 1 = 0
  · refine ⟨![1, 0, 0], by simp [dot3, Fin.sum_univ_three], ?_⟩
    simp [dot3, Fin.sum_univ_three, h.1, h.2]
  · let r := Real.sqrt (x 0 ^ 2 + x 1 ^ 2)
    have hr2 : 0 < x 0 ^ 2 + x 1 ^ 2 := by
      rcases not_and_or.mp h with h0 | h1
      · linarith [sq_pos_of_ne_zero h0, sq_nonneg (x 1)]
      · linarith [sq_pos_of_ne_zero h1, sq_nonneg (x 0)]
    have hr : 0 < r := Real.sqrt_pos.mpr hr2
    refine ⟨![-x 1 / r, x 0 / r, 0], ?_, ?_⟩
    · simp [dot3, Fin.sum_univ_three]
      have hsq : r ^ 2 = x 0 ^ 2 + x 1 ^ 2 := Real.sq_sqrt (le_of_lt hr2)
      field_simp [ne_of_gt hr]; linarith
    · simp [dot3, Fin.sum_univ_three]; ring

lemma cross3_dot3_self_left (u v : Fin 3 → ℝ) : dot3 u (cross3 u v) = 0 := by
  simp [dot3, cross3, Fin.sum_univ_three]; ring

lemma cross3_dot3_self_right (u v : Fin 3 → ℝ) : dot3 v (cross3 u v) = 0 := by
  simp [dot3, cross3, Fin.sum_univ_three]; ring

lemma cross3_norm_sq (u v : Fin 3 → ℝ) :
    dot3 (cross3 u v) (cross3 u v) = dot3 u u * dot3 v v - (dot3 u v) ^ 2 := by
  simp [dot3, cross3, Fin.sum_univ_three]; ring

lemma so3_of_orthonormal_pair (e0 e1 : Fin 3 → ℝ)
    (h0 : dot3 e0 e0 = 1) (h1 : dot3 e1 e1 = 1) (h01 : dot3 e0 e1 = 0) :
    let e2 := cross3 e0 e1
    let U : Matrix (Fin 3) (Fin 3) ℝ := Matrix.of fun i j =>
      match j with | 0 => e0 i | 1 => e1 i | 2 => e2 i
    U * Uᵀ = 1 ∧ Uᵀ * U = 1 ∧ U.det = 1 ∧
      U.col 0 = e0 ∧ U.col 1 = e1 ∧ U.col 2 = e2 := by
  intro e2 U
  have h2 : dot3 e2 e2 = 1 := by rw [cross3_norm_sq, h0, h1, h01]; ring
  have h02 : dot3 e0 e2 = 0 := cross3_dot3_self_left e0 e1
  have h12 : dot3 e1 e2 = 0 := cross3_dot3_self_right e0 e1
  have hUTU : Uᵀ * U = 1 := by
    ext i j
    fin_cases i <;> fin_cases j <;>
      simp only [U, Matrix.mul_apply, Matrix.transpose_apply, Matrix.of_apply, Matrix.one_apply,
        Fin.isValue, ↓reduceIte, Fin.reduceEq]
    · exact h0
    · exact h01
    · exact h02
    · simpa [dot3, mul_comm] using h01
    · exact h1
    · exact h12
    · simpa [dot3, mul_comm] using h02
    · simpa [dot3, mul_comm] using h12
    · exact h2
  have hUUT : U * Uᵀ = 1 := mul_eq_one_comm.mp hUTU
  have hdet : U.det = 1 := by
    have hdet_eq : U.det = dot3 (cross3 e0 e1) e2 := by
      simp [U, Matrix.det_fin_three, dot3, cross3, Fin.sum_univ_three]; ring
    rw [hdet_eq]; exact h2
  refine ⟨hUUT, hUTU, hdet, ?_, ?_, ?_⟩
  · ext i; rfl
  · ext i; rfl
  · ext i; rfl

lemma vec_eq_dot_cross3 (e0 e1 w : Fin 3 → ℝ)
    (h0 : dot3 e0 e0 = 1) (h1 : dot3 e1 e1 = 1) (h01 : dot3 e0 e1 = 0)
    (hw0 : dot3 e0 w = 0) (hw1 : dot3 e1 w = 0) :
    w = dot3 w (cross3 e0 e1) • cross3 e0 e1 := by
  obtain ⟨hu1, _, _, hc0, hc1, hc2⟩ := so3_of_orthonormal_pair e0 e1 h0 h1 h01
  set U : Matrix (Fin 3) (Fin 3) ℝ := Matrix.of fun i j =>
    match j with | 0 => e0 i | 1 => e1 i | 2 => cross3 e0 e1 i
  have hproj : Uᵀ *ᵥ w = ![0, 0, dot3 w (cross3 e0 e1)] := by
    ext j; fin_cases j
    · simpa [U, Matrix.mulVec, dotProduct, dot3] using hw0
    · simpa [U, Matrix.mulVec, dotProduct, dot3] using hw1
    · simp [U, Matrix.mulVec, dotProduct, dot3, mul_comm]
  have hUeq : w = U *ᵥ (Uᵀ *ᵥ w) := by rw [Matrix.mulVec_mulVec, hu1, Matrix.one_mulVec]
  conv_lhs => rw [hUeq, hproj]
  ext k; simp [U, Matrix.mulVec, dotProduct, Fin.sum_univ_three, mul_comm]

lemma svd_SO3 (M : Matrix (Fin 3) (Fin 3) ℝ) :
    ∃ (u v : Matrix (Fin 3) (Fin 3) ℝ) (σ : Fin 3 → ℝ),
      u * uᵀ = 1 ∧ u.det = 1 ∧ v * vᵀ = 1 ∧ v.det = 1 ∧ M = u * Matrix.diagonal σ * vᵀ := by
  let S : Matrix (Fin 3) (Fin 3) ℝ := Mᵀ * M
  have hS_herm : S.IsHermitian := by
    rw [Matrix.IsHermitian, Matrix.conjTranspose_eq_transpose_of_trivial]
    simp [S, Matrix.transpose_mul, Matrix.transpose_transpose]
  let V0 : Matrix (Fin 3) (Fin 3) ℝ := hS_herm.eigenvectorUnitary
  have hV0_mul : V0 * V0ᵀ = 1 := by
    have := Unitary.coe_mul_star_self hS_herm.eigenvectorUnitary
    simpa [V0, Matrix.star_eq_conjTranspose, Matrix.conjTranspose_eq_transpose_of_trivial] using this
  have hV0_mul' : V0ᵀ * V0 = 1 := mul_eq_one_comm.mp hV0_mul
  let μ : Fin 3 → ℝ := hS_herm.eigenvalues
  have hS_eq : S = V0 * Matrix.diagonal μ * V0ᵀ := by
    simpa [V0, μ, Unitary.conjStarAlgAut_apply, Matrix.star_eq_conjTranspose,
      Matrix.conjTranspose_eq_transpose_of_trivial] using hS_herm.spectral_theorem
  have hV0_det_sq : V0.det ^ 2 = 1 := by
    have := congr_arg Matrix.det hV0_mul
    rw [Matrix.det_mul, Matrix.det_transpose, Matrix.det_one] at this; linarith
  let ε0 : ℝ := if V0.det = 1 then 1 else -1
  have hε0_sq : ε0 * ε0 = 1 := by simp only [ε0]; split_ifs <;> norm_num
  have hε0_det : V0.det * ε0 = 1 := by
    rcases sq_eq_one_iff.mp hV0_det_sq with h | h <;> simp [ε0, h]
  let Dε : Matrix (Fin 3) (Fin 3) ℝ := Matrix.diagonal ![ε0, 1, 1]
  let v : Matrix (Fin 3) (Fin 3) ℝ := V0 * Dε
  have hDε_sq : Dε * Dε = 1 := by
    ext i j; fin_cases i <;> fin_cases j <;> simp [Dε, Matrix.mul_apply, Fin.sum_univ_three, hε0_sq]
  have hDε_T : Dεᵀ = Dε := by ext i j; fin_cases i <;> fin_cases j <;> simp [Dε]
  have hv_mul : v * vᵀ = 1 := by
    rw [Matrix.transpose_mul, hDε_T, Matrix.mul_assoc, ← Matrix.mul_assoc Dε, hDε_sq,
      Matrix.one_mul, hV0_mul]
  have hv_mul' : vᵀ * v = 1 := mul_eq_one_comm.mp hv_mul
  have hv_det : v.det = 1 := by
    rw [Matrix.det_mul, Matrix.det_diagonal]; simp [Fin.prod_univ_three, hε0_det]
  have hvSv : vᵀ * S * v = Matrix.diagonal μ := by
    have hDcomm : Dε * Matrix.diagonal μ * Dε = Matrix.diagonal μ := by
      ext i j; fin_cases i <;> fin_cases j <;>
        simp [Dε, Matrix.mul_apply, Fin.sum_univ_three]
      linear_combination μ 0 * hε0_sq
    calc vᵀ * S * v = Dε * (V0ᵀ * (V0 * Matrix.diagonal μ * V0ᵀ) * V0) * Dε := by
          simp only [v, Matrix.transpose_mul, hDε_T, hS_eq, Matrix.mul_assoc]
      _ = Dε * Matrix.diagonal μ * Dε := by
          have : V0ᵀ * (V0 * Matrix.diagonal μ * V0ᵀ) * V0 = Matrix.diagonal μ := by
            calc V0ᵀ * (V0 * Matrix.diagonal μ * V0ᵀ) * V0
                = (V0ᵀ * V0) * Matrix.diagonal μ * (V0ᵀ * V0) := by simp only [Matrix.mul_assoc]
              _ = Matrix.diagonal μ := by rw [hV0_mul', Matrix.one_mul, Matrix.mul_one]
          rw [this]
      _ = Matrix.diagonal μ := hDcomm
  let C := M * v
  have hC_gram : ∀ i j : Fin 3, dot3 (C.col i) (C.col j) = if i = j then μ i else 0 := by
    intro i j
    have hij := congr_fun (congr_fun hvSv i) j
    have hgram : (vᵀ * S * v) i j = dot3 (C.col i) (C.col j) := by
      have : vᵀ * S * v = Cᵀ * C := by simp [C, S, Matrix.transpose_mul, Matrix.mul_assoc]
      rw [this]; simp [dot3, Matrix.mul_apply, Matrix.col_apply]
    rw [← hgram, hij]; simp [Matrix.diagonal_apply]
  have hμ_nn : ∀ i : Fin 3, 0 ≤ μ i := fun i => by
    have := hC_gram i i; simp only [↓reduceIte] at this
    rw [← this]; exact Finset.sum_nonneg fun k _ => mul_self_nonneg _
  let s : Fin 3 → ℝ := fun i => Real.sqrt (μ i)
  have hs_sq : ∀ i : Fin 3, s i ^ 2 = μ i := fun i => Real.sq_sqrt (hμ_nn i)
  have hC_zero : ∀ i : Fin 3, s i = 0 → C.col i = 0 := by
    intro i hsi
    have hdot : dot3 (C.col i) (C.col i) = 0 := by
      rw [hC_gram i i]; simp [← hs_sq i, hsi]
    ext k
    have hsum : ∑ r : Fin 3, (C.col i r) ^ 2 = 0 := by simpa [dot3, sq] using hdot
    have hk : (C.col i k) ^ 2 = 0 :=
      le_antisymm (hsum ▸ Finset.single_le_sum (f := fun r => (C.col i r) ^ 2)
        (fun _ _ => sq_nonneg _) (Finset.mem_univ k)) (sq_nonneg _)
    exact sq_eq_zero_iff.mp hk
  have finish : ∀ (u : Matrix (Fin 3) (Fin 3) ℝ) (σ : Fin 3 → ℝ),
      u * uᵀ = 1 → u.det = 1 → (∀ j : Fin 3, C.col j = σ j • u.col j) →
      ∃ (u' v' : Matrix (Fin 3) (Fin 3) ℝ) (σ' : Fin 3 → ℝ),
        u' * u'ᵀ = 1 ∧ u'.det = 1 ∧ v' * v'ᵀ = 1 ∧ v'.det = 1 ∧
        M = u' * Matrix.diagonal σ' * v'ᵀ := by
    intro u σ hu hdu hcols
    refine ⟨u, v, σ, hu, hdu, hv_mul, hv_det, ?_⟩
    have hCeq : C = u * Matrix.diagonal σ := by
      ext i j
      have hj := congr_fun (hcols j) i
      simpa [Matrix.col_apply, Matrix.mul_diagonal, mul_comm] using hj
    calc M = M * (v * vᵀ) := by rw [hv_mul, Matrix.mul_one]
      _ = C * vᵀ := by simp only [C, Matrix.mul_assoc]
      _ = u * Matrix.diagonal σ * vᵀ := by rw [hCeq]
  have hunit_dot : ∀ (i : Fin 3), s i ≠ 0 → dot3 ((s i)⁻¹ • C.col i) ((s i)⁻¹ • C.col i) = 1 := by
    intro i hsi
    have h1 : dot3 ((s i)⁻¹ • C.col i) ((s i)⁻¹ • C.col i) = (s i)⁻¹ ^ 2 * dot3 (C.col i) (C.col i) := by
      simp [dot3, Finset.mul_sum]; congr 1; ext k; ring
    rw [h1, hC_gram i i, if_pos rfl, ← hs_sq i]
    field_simp
  have horth_dot : ∀ (i j : Fin 3), i ≠ j →
      dot3 ((s i)⁻¹ • C.col i) ((s j)⁻¹ • C.col j) = 0 := by
    intro i j hij
    have h1 : dot3 ((s i)⁻¹ • C.col i) ((s j)⁻¹ • C.col j) =
        (s i)⁻¹ * (s j)⁻¹ * dot3 (C.col i) (C.col j) := by
      simp [dot3, Finset.mul_sum]; congr 1; ext k; ring
    rw [h1, hC_gram i j, if_neg hij, mul_zero]
  have hsmul_cancel : ∀ (i : Fin 3), s i ≠ 0 → C.col i = s i • ((s i)⁻¹ • C.col i) := fun i hsi => by
    rw [smul_smul, mul_inv_cancel₀ hsi, one_smul]
  by_cases hs0 : s 0 = 0
  · by_cases hs1 : s 1 = 0
    · by_cases hs2 : s 2 = 0
      · refine finish 1 0 (by simp) Matrix.det_one fun j => ?_
        fin_cases j <;> simp [hC_zero _ hs0, hC_zero _ hs1, hC_zero _ hs2]
      · let e2 := (s 2)⁻¹ • C.col 2
        have he2 : dot3 e2 e2 = 1 := hunit_dot 2 hs2
        obtain ⟨e0, he0, he20⟩ := exists_unit_perp3 e2
        let e1 := cross3 e2 e0
        have he1 : dot3 e1 e1 = 1 := by rw [cross3_norm_sq, he2, he0, he20]; ring
        have he01 : dot3 e0 e1 = 0 := cross3_dot3_self_right e2 e0
        have he2_eq : cross3 e0 e1 = e2 := by
          have : ∀ x y : Fin 3 → ℝ, dot3 x x = 1 → dot3 y y = 1 → dot3 x y = 0 →
              cross3 y (cross3 x y) = x := by
            intro x y hx hy hxy; ext r
            fin_cases r <;> simp [cross3, dot3, Fin.sum_univ_three] at hx hy hxy ⊢
            · linear_combination x 0 * hy - y 0 * hxy
            · linear_combination x 1 * hy - y 1 * hxy
            · linear_combination x 2 * hy - y 2 * hxy
          exact this e2 e0 he2 he0 he20
        obtain ⟨hu1, _, hdu, hc0, hc1, hc2⟩ := so3_of_orthonormal_pair e0 e1 he0 he1 he01
        refine finish _ ![0, 0, s 2] hu1 hdu fun j => ?_
        fin_cases j
        · simp [hC_zero 0 hs0]
        · simp [hC_zero 1 hs1]
        · change C.col 2 = s 2 • (Matrix.of _).col 2; rw [hc2, he2_eq]; exact hsmul_cancel 2 hs2
    · by_cases hs2 : s 2 = 0
      · let e1 := (s 1)⁻¹ • C.col 1
        have he1 : dot3 e1 e1 = 1 := hunit_dot 1 hs1
        obtain ⟨e0, he0, he10⟩ := exists_unit_perp3 e1
        have he01 : dot3 e0 e1 = 0 := by simpa [dot3, mul_comm] using he10
        obtain ⟨hu1, _, hdu, hc0, hc1, hc2⟩ := so3_of_orthonormal_pair e0 e1 he0 he1 he01
        refine finish _ ![0, s 1, 0] hu1 hdu fun j => ?_
        fin_cases j
        · simp [hC_zero 0 hs0]
        · change C.col 1 = s 1 • (Matrix.of _).col 1; rw [hc1]; exact hsmul_cancel 1 hs1
        · simp [hC_zero 2 hs2]
      · let e1 := (s 1)⁻¹ • C.col 1
        let e2 := (s 2)⁻¹ • C.col 2
        have he1 : dot3 e1 e1 = 1 := hunit_dot 1 hs1
        have he2 : dot3 e2 e2 = 1 := hunit_dot 2 hs2
        have he12 : dot3 e1 e2 = 0 := horth_dot 1 2 (by decide)
        let e0 := cross3 e1 e2
        have he0 : dot3 e0 e0 = 1 := by rw [cross3_norm_sq, he1, he2, he12]; ring
        have he01 : dot3 e0 e1 = 0 := by simpa [dot3, mul_comm] using cross3_dot3_self_left e1 e2
        have he2_eq : cross3 e0 e1 = e2 := by
          have : ∀ x y : Fin 3 → ℝ, dot3 x x = 1 → dot3 y y = 1 → dot3 x y = 0 →
              cross3 (cross3 x y) x = y := by
            intro x y hx hy hxy; ext r
            fin_cases r <;> simp [cross3, dot3, Fin.sum_univ_three] at hx hy hxy ⊢
            · linear_combination y 0 * hx - x 0 * hxy
            · linear_combination y 1 * hx - x 1 * hxy
            · linear_combination y 2 * hx - x 2 * hxy
          exact this e1 e2 he1 he2 he12
        obtain ⟨hu1, _, hdu, hc0, hc1, hc2⟩ := so3_of_orthonormal_pair e0 e1 he0 he1 he01
        refine finish _ ![0, s 1, s 2] hu1 hdu fun j => ?_
        fin_cases j
        · simp [hC_zero 0 hs0]
        · change C.col 1 = s 1 • (Matrix.of _).col 1; rw [hc1]; exact hsmul_cancel 1 hs1
        · change C.col 2 = s 2 • (Matrix.of _).col 2; rw [hc2, he2_eq]; exact hsmul_cancel 2 hs2
  · by_cases hs1 : s 1 = 0
    · by_cases hs2 : s 2 = 0
      · let e0 := (s 0)⁻¹ • C.col 0
        have he0 : dot3 e0 e0 = 1 := hunit_dot 0 hs0
        obtain ⟨e1, he1, he01⟩ := exists_unit_perp3 e0
        obtain ⟨hu1, _, hdu, hc0, hc1, hc2⟩ := so3_of_orthonormal_pair e0 e1 he0 he1 he01
        refine finish _ ![s 0, 0, 0] hu1 hdu fun j => ?_
        fin_cases j
        · change C.col 0 = s 0 • (Matrix.of _).col 0; rw [hc0]; exact hsmul_cancel 0 hs0
        · simp [hC_zero 1 hs1]
        · simp [hC_zero 2 hs2]
      · let e0 := (s 0)⁻¹ • C.col 0
        let e2 := (s 2)⁻¹ • C.col 2
        have he0 : dot3 e0 e0 = 1 := hunit_dot 0 hs0
        have he2 : dot3 e2 e2 = 1 := hunit_dot 2 hs2
        have he02 : dot3 e0 e2 = 0 := horth_dot 0 2 (by decide)
        have he20 : dot3 e2 e0 = 0 := by simpa [dot3, mul_comm] using he02
        let e1 := cross3 e2 e0
        have he1 : dot3 e1 e1 = 1 := by rw [cross3_norm_sq, he2, he0, he20]; ring
        have he01 : dot3 e0 e1 = 0 := cross3_dot3_self_right e2 e0
        have he2_eq : cross3 e0 e1 = e2 := by
          have : ∀ x y : Fin 3 → ℝ, dot3 x x = 1 → dot3 y y = 1 → dot3 x y = 0 →
              cross3 y (cross3 x y) = x := by
            intro x y hx hy hxy; ext r
            fin_cases r <;> simp [cross3, dot3, Fin.sum_univ_three] at hx hy hxy ⊢
            · linear_combination x 0 * hy - y 0 * hxy
            · linear_combination x 1 * hy - y 1 * hxy
            · linear_combination x 2 * hy - y 2 * hxy
          exact this e2 e0 he2 he0 he20
        obtain ⟨hu1, _, hdu, hc0, hc1, hc2⟩ := so3_of_orthonormal_pair e0 e1 he0 he1 he01
        refine finish _ ![s 0, 0, s 2] hu1 hdu fun j => ?_
        fin_cases j
        · change C.col 0 = s 0 • (Matrix.of _).col 0; rw [hc0]; exact hsmul_cancel 0 hs0
        · simp [hC_zero 1 hs1]
        · change C.col 2 = s 2 • (Matrix.of _).col 2; rw [hc2, he2_eq]; exact hsmul_cancel 2 hs2
    · let e0 := (s 0)⁻¹ • C.col 0
      let e1 := (s 1)⁻¹ • C.col 1
      have he0 : dot3 e0 e0 = 1 := hunit_dot 0 hs0
      have he1 : dot3 e1 e1 = 1 := hunit_dot 1 hs1
      have he01 : dot3 e0 e1 = 0 := horth_dot 0 1 (by decide)
      obtain ⟨hu1, _, hdu, hc0, hc1, hc2⟩ := so3_of_orthonormal_pair e0 e1 he0 he1 he01
      have hd0 : dot3 e0 (C.col 2) = 0 := by
        have h1 : dot3 e0 (C.col 2) = (s 0)⁻¹ * dot3 (C.col 0) (C.col 2) := by
          simp [e0, dot3, Finset.mul_sum]; congr 1; ext k; ring
        rw [h1, hC_gram 0 2, if_neg (by decide), mul_zero]
      have hd1 : dot3 e1 (C.col 2) = 0 := by
        have h1 : dot3 e1 (C.col 2) = (s 1)⁻¹ * dot3 (C.col 1) (C.col 2) := by
          simp [e1, dot3, Finset.mul_sum]; congr 1; ext k; ring
        rw [h1, hC_gram 1 2, if_neg (by decide), mul_zero]
      have hdecomp := vec_eq_dot_cross3 e0 e1 (C.col 2) he0 he1 he01 hd0 hd1
      refine finish _ ![s 0, s 1, dot3 (C.col 2) (cross3 e0 e1)] hu1 hdu fun j => ?_
      fin_cases j
      · change C.col 0 = s 0 • (Matrix.of _).col 0; rw [hc0]; exact hsmul_cancel 0 hs0
      · change C.col 1 = s 1 • (Matrix.of _).col 1; rw [hc1]; exact hsmul_cancel 1 hs1
      · change C.col 2 = dot3 (C.col 2) (cross3 e0 e1) • (Matrix.of _).col 2; rw [hc2]; exact hdecomp

noncomputable def diagSL4 (σ : Fin 3 → ℝ) : SL4 :=
  let a := Real.exp ((σ 0 + σ 1 + σ 2) / 2)
  ⟨Matrix.diagonal ![Real.exp (σ 0) / a, Real.exp (σ 1) / a, Real.exp (σ 2) / a, a], by
    rw [Matrix.det_diagonal, Fin.prod_univ_four]
    change (Real.exp (σ 0) / a) * (Real.exp (σ 1) / a) * (Real.exp (σ 2) / a) * a = 1
    have ha : a ≠ 0 := Real.exp_ne_zero _
    have hprod : Real.exp (σ 0) * Real.exp (σ 1) * Real.exp (σ 2) = a ^ 2 := by
      simp only [a, ← Real.exp_add, sq]; congr 1; ring
    field_simp; linarith⟩

lemma phiMat_diagSL4 (σ : Fin 3 → ℝ) :
    phiMat (diagSL4 σ) =
      Matrix.diagonal (dwVec (fun i => Real.exp (σ i)) (fun i => Real.exp (-σ i))) := by
  ext i j
  have h := congr_fun (phiMat_mulVec (diagSL4 σ) (Pi.single j 1)) i
  have ha : Real.exp ((σ 0 + σ 1 + σ 2) / 2) ≠ 0 := Real.exp_ne_zero _
  have hsum : Real.exp (σ 0) * Real.exp (σ 1) * Real.exp (σ 2) =
      Real.exp ((σ 0 + σ 1 + σ 2) / 2) ^ 2 := by
    simp only [← Real.exp_add, sq]; congr 1; ring
  have hneg : ∀ x : ℝ, Real.exp (-x) = (Real.exp x)⁻¹ := Real.exp_neg
  fin_cases i <;> fin_cases j <;>
    (simp [diagSL4, unskew, skewMat, dwVec, dPart, wPart, Matrix.mul_apply,
      Matrix.mulVec_single, Matrix.diagonal_apply, hneg] at h ⊢;
     try exact h
     try (rw [h]; field_simp [Real.exp_ne_zero]; try linarith [hsum]))

/-! #### 5d. Main Finite-Index Theorem: `O(B6) = ⋃_{s1, s2} signFlip s1 s2 * phiMat(SL4)` -/

lemma Pxy_unit_sq : ((Real.sqrt 2)⁻¹ • Pxy) * ((Real.sqrt 2)⁻¹ • Pxy) = 1 := by
  have hs2 : (Real.sqrt 2)⁻¹ * (Real.sqrt 2)⁻¹ = (1 / 2 : ℝ) := by
    rw [← mul_inv, Real.mul_self_sqrt (by norm_num : (0 : ℝ) ≤ 2)]; norm_num
  rw [Matrix.smul_mul, Matrix.mul_smul, smul_smul, hs2, Pxy_mul_Pxy, smul_smul]; norm_num

lemma factor_orth_O33 (k : Matrix (Fin 6) (Fin 6) ℝ) (hk_orth : kᵀ * k = 1)
    (hk_O33 : kᵀ * J0 * k = J0) :
    ∃ (s1 s2 : Bool) (A : SL4), Pxy * k * ((1 / 2 : ℝ) • Pxy) = signFlip s1 s2 * phiMat A := by
  have hk_orth' : k * kᵀ = 1 := mul_eq_one_comm.mp hk_orth
  have hk_comm : k * J0 = J0 * k := by
    calc k * J0 = k * (kᵀ * J0 * k) := by rw [hk_O33]
      _ = (k * kᵀ) * J0 * k := by simp only [Matrix.mul_assoc]
      _ = J0 * k := by rw [hk_orth', Matrix.one_mul]
  let k₁ : Matrix (Fin 3) (Fin 3) ℝ := Matrix.of fun i j => k ⟨i.1, by omega⟩ ⟨j.1, by omega⟩
  let k₂ : Matrix (Fin 3) (Fin 3) ℝ := Matrix.of fun i j => k ⟨i.1 + 3, by omega⟩ ⟨j.1 + 3, by omega⟩
  have hJ0_diag : J0 = Matrix.diagonal (fun r : Fin 6 => if r.1 < 3 then (1 : ℝ) else -1) := by
    ext a b; fin_cases a <;> fin_cases b <;> simp [J0, block6]
  have hk_block : k = block6 k₁ 0 0 k₂ := by
    ext i j
    have hij := congr_fun (congr_fun hk_comm i) j
    rw [hJ0_diag, Matrix.mul_diagonal, Matrix.diagonal_mul] at hij
    fin_cases i <;> fin_cases j <;> simp [block6, k₁, k₂] at hij ⊢ <;> linarith
  have hk₁_orth : k₁ * k₁ᵀ = 1 := by
    have hmul := hk_orth'
    rw [hk_block, block6_transpose, Matrix.transpose_zero, block6_mul] at hmul
    ext i j
    have hij := congr_fun (congr_fun hmul ⟨i.1, by omega⟩) ⟨j.1, by omega⟩
    fin_cases i <;> fin_cases j <;> simpa [block6, Matrix.one_apply] using hij
  have hk₂_orth : k₂ * k₂ᵀ = 1 := by
    have hmul := hk_orth'
    rw [hk_block, block6_transpose, Matrix.transpose_zero, block6_mul] at hmul
    ext i j
    have hij := congr_fun (congr_fun hmul ⟨i.1 + 3, by omega⟩) ⟨j.1 + 3, by omega⟩
    fin_cases i <;> fin_cases j <;> simpa [block6, Matrix.one_apply] using hij
  have hdet1_sq : k₁.det ^ 2 = 1 := by
    have := congr_arg Matrix.det hk₁_orth; rw [Matrix.det_mul, Matrix.det_transpose, Matrix.det_one] at this; linarith
  have hdet2_sq : k₂.det ^ 2 = 1 := by
    have := congr_arg Matrix.det hk₂_orth; rw [Matrix.det_mul, Matrix.det_transpose, Matrix.det_one] at this; linarith
  let s1 : Bool := decide (k₁.det = -1)
  let s2 : Bool := decide (k₂.det = -1)
  let ε1 : ℝ := if s1 then -1 else 1
  let ε2 : ℝ := if s2 then -1 else 1
  have hε1_sq : ε1 ^ 2 = 1 := by simp only [ε1]; split_ifs <;> norm_num
  have hε2_sq : ε2 ^ 2 = 1 := by simp only [ε2]; split_ifs <;> norm_num
  let k₁' : Matrix (Fin 3) (Fin 3) ℝ := ε1 • k₁
  let k₂' : Matrix (Fin 3) (Fin 3) ℝ := ε2 • k₂
  have hk₁'_orth : k₁' * k₁'ᵀ = 1 := by
    simp only [k₁', Matrix.transpose_smul, Matrix.smul_mul, Matrix.mul_smul, smul_smul,
      ← sq, hε1_sq, one_smul, hk₁_orth]
  have hk₂'_orth : k₂' * k₂'ᵀ = 1 := by
    simp only [k₂', Matrix.transpose_smul, Matrix.smul_mul, Matrix.mul_smul, smul_smul,
      ← sq, hε2_sq, one_smul, hk₂_orth]
  have hk₁'_det : k₁'.det = 1 := by
    rw [Matrix.det_smul, Fintype.card_fin]
    rcases sq_eq_one_iff.mp hdet1_sq with h1 | h1 <;> (simp [ε1, s1, h1]; try norm_num)
  have hk₂'_det : k₂'.det = 1 := by
    rw [Matrix.det_smul, Fintype.card_fin]
    rcases sq_eq_one_iff.mp hdet2_sq with h2 | h2 <;> (simp [ε2, s2, h2]; try norm_num)
  obtain ⟨Ak, hAk⟩ := exists_sl4_of_block6_SO3 k₁' k₂' hk₁'_orth hk₁'_det hk₂'_orth hk₂'_det
  refine ⟨s1, s2, Ak, ?_⟩
  have hk_fact : k = block6 (ε1 • 1) 0 0 (ε2 • 1) * block6 k₁' 0 0 k₂' := by
    rw [hk_block, block6_mul]
    have h1 : (ε1 • (1 : Matrix (Fin 3) (Fin 3) ℝ)) * k₁' = k₁ := by
      simp [k₁', Matrix.smul_mul, Matrix.mul_smul, smul_smul, ← sq, hε1_sq]
    have h2 : (ε2 • (1 : Matrix (Fin 3) (Fin 3) ℝ)) * k₂' = k₂ := by
      simp [k₂', Matrix.smul_mul, Matrix.mul_smul, smul_smul, ← sq, hε2_sq]
    simp [h1, h2]
  rw [← hAk, ← Pxy_signDiag_PxyInv s1 s2, hk_fact]
  simp only [Matrix.mul_assoc]
  rw [← Matrix.mul_assoc ((1 / 2 : ℝ) • Pxy) Pxy, Pxy_inv_mul, Matrix.one_mul]

lemma factor_posDef_O33 (U : Matrix (Fin 6) (Fin 6) ℝ) (ev : Fin 6 → ℝ)
    (hev_pos : ∀ i, 0 < ev i) (hU_mul : U * Uᵀ = 1) (hU_mul' : Uᵀ * U = 1)
    (hX_J0 : J0 * (U * Matrix.diagonal (fun i => Real.log (ev i) / 2) * Uᵀ) * J0 =
      -(U * Matrix.diagonal (fun i => Real.log (ev i) / 2) * Uᵀ)) :
    ∃ Ap : SL4,
      Pxy * (U * Matrix.diagonal (fun i => Real.sqrt (ev i)) * Uᵀ) * ((1 / 2 : ℝ) • Pxy) =
        phiMat Ap := by
  let p : Matrix (Fin 6) (Fin 6) ℝ := U * Matrix.diagonal (fun i => Real.sqrt (ev i)) * Uᵀ
  let X : Matrix (Fin 6) (Fin 6) ℝ := U * Matrix.diagonal (fun i => Real.log (ev i) / 2) * Uᵀ
  have hX_T : Xᵀ = X := by
    simp only [X, Matrix.transpose_mul, Matrix.transpose_transpose, Matrix.diagonal_transpose,
      Matrix.mul_assoc]
  let M : Matrix (Fin 3) (Fin 3) ℝ := Matrix.of fun i j => X ⟨i.1, by omega⟩ ⟨j.1 + 3, by omega⟩
  have hX_block : X = block6 0 M Mᵀ 0 := by
    have hJ0_diag : J0 = Matrix.diagonal (fun k : Fin 6 => if k.1 < 3 then (1 : ℝ) else -1) := by
      ext a b
      by_cases hab : a = b
      · subst hab; simp [J0, block6]; split_ifs <;> rfl
      · simp only [J0, block6, Matrix.of_apply, Matrix.diagonal_apply, hab, ↓reduceIte]
        split_ifs with h1 h2 h3
        · have : (⟨a.1, h1⟩ : Fin 3) ≠ ⟨b.1, h2⟩ := fun h =>
            hab (Fin.ext (by simpa using congrArg Fin.val h))
          simp [Matrix.one_apply_ne this]
        · rfl
        · rfl
        · have : (⟨a.1 - 3, by omega⟩ : Fin 3) ≠ ⟨b.1 - 3, by omega⟩ := fun h =>
            hab (Fin.ext (by have := congrArg Fin.val h; dsimp at this; omega))
          simp [Matrix.one_apply_ne this]
    ext i j
    have hJij := congr_fun (congr_fun hX_J0 i) j
    have hTij := congr_fun (congr_fun hX_T i) j
    change (J0 * X * J0) i j = (-X) i j at hJij
    rw [hJ0_diag, Matrix.mul_diagonal, Matrix.diagonal_mul, Matrix.neg_apply] at hJij
    by_cases hi : i.1 < 3 <;> by_cases hj : j.1 < 3
    · simp only [hi, hj, ↓reduceIte, one_mul, mul_one] at hJij
      simp only [block6, Matrix.of_apply, hi, hj, ↓reduceDIte, Matrix.zero_apply]
      linarith
    · simp only [block6, M, Matrix.of_apply, hi, hj, ↓reduceDIte]
      congr 1 <;> ext <;> simp <;> omega
    · simp only [block6, M, Matrix.of_apply, Matrix.transpose_apply, hi, hj, ↓reduceDIte]
      rw [← hTij, Matrix.transpose_apply]
      congr 1 <;> ext <;> simp <;> omega
    · simp only [hi, hj, ↓reduceIte, neg_mul, mul_neg, one_mul, mul_one, neg_neg] at hJij
      simp only [block6, Matrix.of_apply, hi, hj, ↓reduceDIte, Matrix.zero_apply]
      linarith
  obtain ⟨u, v, σ, hu_orth, hu_det, hv_orth, hv_det, hM_svd⟩ := svd_SO3 M
  have hu_orth' : uᵀ * u = 1 := mul_eq_one_comm.mp hu_orth
  have hv_orth' : vᵀ * v = 1 := mul_eq_one_comm.mp hv_orth
  let Q1 : Matrix (Fin 6) (Fin 6) ℝ := block6 u 0 0 v * ((Real.sqrt 2)⁻¹ • Pxy)
  have hQ1T : Q1ᵀ = ((Real.sqrt 2)⁻¹ • Pxy) * block6 uᵀ 0 0 vᵀ := by
    simp [Q1, Matrix.transpose_mul, Matrix.transpose_smul, Pxy_transpose, block6_transpose]
  have hQ1_orth : Q1 * Q1ᵀ = 1 := by
    rw [hQ1T]
    calc block6 u 0 0 v * ((Real.sqrt 2)⁻¹ • Pxy) *
          (((Real.sqrt 2)⁻¹ • Pxy) * block6 uᵀ 0 0 vᵀ)
        = block6 u 0 0 v * (((Real.sqrt 2)⁻¹ • Pxy) * ((Real.sqrt 2)⁻¹ • Pxy)) *
          block6 uᵀ 0 0 vᵀ := by simp only [Matrix.mul_assoc]
      _ = block6 u 0 0 v * block6 uᵀ 0 0 vᵀ := by rw [Pxy_unit_sq, Matrix.mul_one]
      _ = 1 := by rw [block6_mul]; simp [hu_orth, hv_orth, block6_one]
  have hQ1_orth' : Q1ᵀ * Q1 = 1 := mul_eq_one_comm.mp hQ1_orth
  have hX_Q1 : X = Q1 * Matrix.diagonal (dwVec σ (-σ)) * Q1ᵀ := by
    have hdiag_block : Matrix.diagonal (dwVec σ (-σ)) =
        block6 (Matrix.diagonal σ) 0 0 (-Matrix.diagonal σ) := by
      ext i j
      by_cases hij : i = j
      · subst hij
        by_cases hi : i.1 < 3
        · simp [dwVec, block6, hi]
        · simp [dwVec, block6, hi]
      · by_cases hi : i.1 < 3 <;> by_cases hj : j.1 < 3
        · have hne : (⟨i.1, hi⟩ : Fin 3) ≠ ⟨j.1, hj⟩ := fun h =>
            hij (Fin.ext (by simpa using congrArg Fin.val h))
          simp [block6, hi, hj, hij, hne]
        · simp [block6, hi, hj, hij]
        · simp [block6, hi, hj, hij]
        · have hne : (⟨i.1 - 3, by omega⟩ : Fin 3) ≠ ⟨j.1 - 3, by omega⟩ := fun h =>
            hij (Fin.ext (by have := congrArg Fin.val h; dsimp at this; omega))
          simp [block6, hi, hj, hij, hne]
    have hhs2 : (Real.sqrt 2)⁻¹ * (Real.sqrt 2)⁻¹ = (1 / 2 : ℝ) := by
      rw [← mul_inv, Real.mul_self_sqrt (by norm_num : (0 : ℝ) ≤ 2)]; norm_num
    have hPDP : ((Real.sqrt 2)⁻¹ • Pxy) * block6 (Matrix.diagonal σ) 0 0 (-Matrix.diagonal σ) *
        ((Real.sqrt 2)⁻¹ • Pxy) = block6 0 (Matrix.diagonal σ) (Matrix.diagonal σ) 0 := by
      calc ((Real.sqrt 2)⁻¹ • Pxy) * block6 (Matrix.diagonal σ) 0 0 (-Matrix.diagonal σ) *
            ((Real.sqrt 2)⁻¹ • Pxy)
          = (1 / 2 : ℝ) • (Pxy * block6 (Matrix.diagonal σ) 0 0 (-Matrix.diagonal σ) * Pxy) := by
              simp only [Matrix.smul_mul, Matrix.mul_smul, smul_smul, hhs2]
        _ = (1 / 2 : ℝ) • block6 0 (Matrix.diagonal σ + Matrix.diagonal σ)
              (Matrix.diagonal σ + Matrix.diagonal σ) 0 := by
              rw [Pxy, block6_mul, block6_mul]
              congr 1; simp [sub_self, add_neg_cancel, neg_neg]
        _ = block6 0 (Matrix.diagonal σ) (Matrix.diagonal σ) 0 := by
              ext i j
              by_cases hi : i.1 < 3 <;> by_cases hj : j.1 < 3 <;>
                simp [block6, hi, hj] <;> ring
    symm
    calc Q1 * Matrix.diagonal (dwVec σ (-σ)) * Q1ᵀ
        = block6 u 0 0 v * (((Real.sqrt 2)⁻¹ • Pxy) *
            block6 (Matrix.diagonal σ) 0 0 (-Matrix.diagonal σ) *
            ((Real.sqrt 2)⁻¹ • Pxy)) * block6 uᵀ 0 0 vᵀ := by
            rw [hdiag_block, hQ1T]; simp only [Q1, Matrix.mul_assoc]
      _ = block6 u 0 0 v * block6 0 (Matrix.diagonal σ) (Matrix.diagonal σ) 0 *
            block6 uᵀ 0 0 vᵀ := by rw [hPDP]
      _ = block6 0 (u * Matrix.diagonal σ * vᵀ) (v * Matrix.diagonal σ * uᵀ) 0 := by
            rw [block6_mul, block6_mul]; simp [Matrix.mul_assoc]
      _ = X := by
            rw [hX_block, hM_svd]
            congr 1
            simp [Matrix.transpose_mul, Matrix.diagonal_transpose, Matrix.mul_assoc]
  have hp_Q1 : p = Q1 * Matrix.diagonal (dwVec (fun i => Real.exp (σ i)) (fun i => Real.exp (-σ i))) * Q1ᵀ := by
    have h1 := conj_diagonal_comp_eq U Q1 hU_mul hU_mul' hQ1_orth hQ1_orth'
      (fun i => Real.log (ev i) / 2) (dwVec σ (-σ)) hX_Q1 Real.exp
    have hL : Real.exp ∘ (fun i => Real.log (ev i) / 2) = fun i => Real.sqrt (ev i) := by
      ext i; simp only [Function.comp_apply]
      rw [Real.sqrt_eq_rpow, Real.rpow_def_of_pos (hev_pos i)]; congr 1; ring
    have hR : Real.exp ∘ dwVec σ (-σ) = dwVec (fun i => Real.exp (σ i)) (fun i => Real.exp (-σ i)) := by
      ext i; simp only [Function.comp_apply, dwVec]; split_ifs <;> rfl
    rw [hL, hR] at h1
    exact h1
  obtain ⟨Auv, hAuv⟩ := exists_sl4_of_block6_SO3 u v hu_orth hu_det hv_orth hv_det
  obtain ⟨AuvT, hAuvT⟩ := exists_sl4_of_block6_SO3 uᵀ vᵀ
    (by rw [Matrix.transpose_transpose]; exact hu_orth') (by rw [Matrix.det_transpose]; exact hu_det)
    (by rw [Matrix.transpose_transpose]; exact hv_orth') (by rw [Matrix.det_transpose]; exact hv_det)
  refine ⟨Auv * diagSL4 σ * AuvT, ?_⟩
  rw [phiMat_mul, phiMat_mul, ← hAuv, ← hAuvT, phiMat_diagSL4]
  change Pxy * p * ((1 / 2 : ℝ) • Pxy) = _
  rw [hp_Q1, hQ1T]
  have hhs2 : (Real.sqrt 2)⁻¹ * (Real.sqrt 2)⁻¹ = (1 / 2 : ℝ) := by
    rw [← mul_inv, Real.mul_self_sqrt (by norm_num : (0 : ℝ) ≤ 2)]; norm_num
  set Dσ := Matrix.diagonal (dwVec (fun i => Real.exp (σ i)) (fun i => Real.exp (-σ i)))
  calc Pxy * (Q1 * Dσ * (((Real.sqrt 2)⁻¹ • Pxy) * block6 uᵀ 0 0 vᵀ)) * ((1 / 2 : ℝ) • Pxy)
      = Pxy * block6 u 0 0 v * (((Real.sqrt 2)⁻¹ • Pxy) * Dσ * ((Real.sqrt 2)⁻¹ • Pxy)) *
          block6 uᵀ 0 0 vᵀ * ((1 / 2 : ℝ) • Pxy) := by simp only [Q1, Matrix.mul_assoc]
    _ = Pxy * block6 u 0 0 v * ((1 / 2 : ℝ) • Pxy) * Dσ *
          (Pxy * block6 uᵀ 0 0 vᵀ * ((1 / 2 : ℝ) • Pxy)) := by
          simp only [Matrix.smul_mul, Matrix.mul_smul, smul_smul, hhs2, Matrix.mul_assoc]

theorem exists_signFlip_mul_phiMat (g : Matrix (Fin 6) (Fin 6) ℝ) (hg : gᵀ * B6 * g = B6) :
    ∃ (s1 s2 : Bool) (A : SL4), g = signFlip s1 s2 * phiMat A := by
  let h : Matrix (Fin 6) (Fin 6) ℝ := ((1 / 2 : ℝ) • Pxy) * g * Pxy
  have hh_O33 : hᵀ * J0 * h = J0 := by
    have hPT : ((1 / 2 : ℝ) • Pxy)ᵀ = (1 / 2 : ℝ) • Pxy := by
      rw [Matrix.transpose_smul, Pxy_transpose]
    have hB6_eq : ((1 / 2 : ℝ) • Pxy) * J0 * ((1 / 2 : ℝ) • Pxy) = B6 := by
      rw [← Pxy_B6_Pxy, Pxy_transpose]
      calc ((1 / 2 : ℝ) • Pxy) * (Pxy * B6 * Pxy) * ((1 / 2 : ℝ) • Pxy)
          = (((1 / 2 : ℝ) • Pxy) * Pxy) * B6 * (Pxy * ((1 / 2 : ℝ) • Pxy)) := by
              simp only [Matrix.mul_assoc]
        _ = B6 := by rw [Pxy_inv_mul, Pxy_mul_inv, Matrix.one_mul, Matrix.mul_one]
    calc hᵀ * J0 * h
        = Pxy * (gᵀ * (((1 / 2 : ℝ) • Pxy) * J0 * ((1 / 2 : ℝ) • Pxy)) * g) * Pxy := by
            simp only [h, Matrix.transpose_mul, Pxy_transpose, hPT, Matrix.mul_assoc]
      _ = Pxy * (gᵀ * B6 * g) * Pxy := by rw [hB6_eq]
      _ = Pxyᵀ * B6 * Pxy := by rw [hg, Pxy_transpose]
      _ = J0 := Pxy_B6_Pxy
  have hh_inv : h * (J0 * hᵀ * J0) = 1 := by
    have h1 : (J0 * hᵀ * J0) * h = 1 := by
      calc (J0 * hᵀ * J0) * h = J0 * (hᵀ * J0 * h) := by simp only [Matrix.mul_assoc]
        _ = J0 * J0 := by rw [hh_O33]
        _ = 1 := J0_mul_J0
    exact mul_eq_one_comm.mp h1
  let S : Matrix (Fin 6) (Fin 6) ℝ := hᵀ * h
  have hS_herm : S.IsHermitian := by
    rw [Matrix.IsHermitian, Matrix.conjTranspose_eq_transpose_of_trivial]
    simp [S, Matrix.transpose_mul, Matrix.transpose_transpose]
  have hS_posDef : S.PosDef := by
    rw [Matrix.posDef_iff_dotProduct_mulVec]
    refine ⟨hS_herm, fun x hx => ?_⟩
    have hhx : h *ᵥ x ≠ 0 := by
      intro h0
      have h1 : (J0 * hᵀ * J0) *ᵥ (h *ᵥ x) = 0 := by rw [h0, Matrix.mulVec_zero]
      rw [Matrix.mulVec_mulVec, mul_eq_one_comm.mp hh_inv, Matrix.one_mulVec] at h1
      exact hx h1
    have hdot : star x ⬝ᵥ (S *ᵥ x) = ∑ i : Fin 6, (h *ᵥ x) i ^ 2 := by
      simp only [S, star_trivial, ← Matrix.mulVec_mulVec]
      rw [Matrix.dotProduct_mulVec, Matrix.vecMul_transpose]
      simp [dotProduct, sq]
    rw [hdot]
    obtain ⟨i, hi⟩ := Function.ne_iff.mp hhx
    exact Finset.sum_pos' (fun _ _ => sq_nonneg _) ⟨i, Finset.mem_univ i, sq_pos_of_ne_zero hi⟩
  let U : Matrix (Fin 6) (Fin 6) ℝ := hS_herm.eigenvectorUnitary
  let ev : Fin 6 → ℝ := hS_herm.eigenvalues
  have hev_pos : ∀ i, 0 < ev i := hS_posDef.eigenvalues_pos
  have hU_mul : U * Uᵀ = 1 := by
    have := Unitary.coe_mul_star_self hS_herm.eigenvectorUnitary
    simpa [U, Matrix.star_eq_conjTranspose, Matrix.conjTranspose_eq_transpose_of_trivial] using this
  have hU_mul' : Uᵀ * U = 1 := mul_eq_one_comm.mp hU_mul
  have hS_eq : S = U * Matrix.diagonal ev * Uᵀ := by
    simpa [U, ev, Unitary.conjStarAlgAut_apply, Matrix.star_eq_conjTranspose,
      Matrix.conjTranspose_eq_transpose_of_trivial] using hS_herm.spectral_theorem
  have hS_inv : S * (J0 * S * J0) = 1 := by
    calc S * (J0 * S * J0) = hᵀ * (h * J0 * hᵀ) * (h * J0) := by simp only [S, Matrix.mul_assoc]
      _ = hᵀ * (h * (J0 * hᵀ * J0)) * (J0 * h * J0) := by
            simp only [Matrix.mul_assoc]; rw [← Matrix.mul_assoc J0 J0, J0_mul_J0, Matrix.one_mul]
      _ = hᵀ * J0 * h * J0 := by rw [hh_inv, Matrix.mul_one]; simp only [Matrix.mul_assoc]
      _ = 1 := by rw [hh_O33, J0_mul_J0]
  have hS_inv_diag : U * Matrix.diagonal (fun i => (ev i)⁻¹) * Uᵀ = J0 * S * J0 := by
    have hmul : S * (U * Matrix.diagonal (fun i => (ev i)⁻¹) * Uᵀ) = 1 := by
      rw [hS_eq]
      calc U * Matrix.diagonal ev * Uᵀ * (U * Matrix.diagonal (fun i => (ev i)⁻¹) * Uᵀ)
          = U * (Matrix.diagonal ev * Matrix.diagonal (fun i => (ev i)⁻¹)) * Uᵀ := by
              simp only [Matrix.mul_assoc]; rw [← Matrix.mul_assoc Uᵀ U, hU_mul', Matrix.one_mul]
        _ = U * 1 * Uᵀ := by
              rw [Matrix.diagonal_mul_diagonal]
              congr 2; ext i j
              by_cases hij : i = j
              · subst hij; simp [mul_inv_cancel₀ (ne_of_gt (hev_pos i))]
              · simp [hij]
        _ = 1 := by rw [Matrix.mul_one, hU_mul]
    calc U * Matrix.diagonal (fun i => (ev i)⁻¹) * Uᵀ
        = ((J0 * S * J0) * S) * (U * Matrix.diagonal (fun i => (ev i)⁻¹) * Uᵀ) := by
            rw [mul_eq_one_comm.mp hS_inv, Matrix.one_mul]
      _ = (J0 * S * J0) * (S * (U * Matrix.diagonal (fun i => (ev i)⁻¹) * Uᵀ)) := by
            simp only [Matrix.mul_assoc]
      _ = J0 * S * J0 := by rw [hmul, Matrix.mul_one]
  have hJ0U_mul : (J0 * U) * (J0 * U)ᵀ = 1 := by
    rw [Matrix.transpose_mul, J0_transpose, Matrix.mul_assoc, ← Matrix.mul_assoc U, hU_mul,
      Matrix.one_mul, J0_mul_J0]
  have hJ0U_mul' : (J0 * U)ᵀ * (J0 * U) = 1 := mul_eq_one_comm.mp hJ0U_mul
  have hconj_ev : (J0 * U) * Matrix.diagonal ev * (J0 * U)ᵀ =
      U * Matrix.diagonal (fun i => (ev i)⁻¹) * Uᵀ := by
    rw [hS_inv_diag, hS_eq, Matrix.transpose_mul, J0_transpose]; simp only [Matrix.mul_assoc]
  let p : Matrix (Fin 6) (Fin 6) ℝ := U * Matrix.diagonal (fun i => Real.sqrt (ev i)) * Uᵀ
  let pinv : Matrix (Fin 6) (Fin 6) ℝ := U * Matrix.diagonal (fun i => (Real.sqrt (ev i))⁻¹) * Uᵀ
  let X : Matrix (Fin 6) (Fin 6) ℝ := U * Matrix.diagonal (fun i => Real.log (ev i) / 2) * Uᵀ
  have hp_sq : p * p = S := by
    rw [hS_eq]
    calc U * Matrix.diagonal (fun i => Real.sqrt (ev i)) * Uᵀ *
          (U * Matrix.diagonal (fun i => Real.sqrt (ev i)) * Uᵀ)
        = U * (Matrix.diagonal (fun i => Real.sqrt (ev i)) *
            Matrix.diagonal (fun i => Real.sqrt (ev i))) * Uᵀ := by
            simp only [Matrix.mul_assoc]; rw [← Matrix.mul_assoc Uᵀ U, hU_mul', Matrix.one_mul]
      _ = U * Matrix.diagonal ev * Uᵀ := by
            rw [Matrix.diagonal_mul_diagonal]
            congr 2; congr 1; ext i; exact Real.mul_self_sqrt (le_of_lt (hev_pos i))
  have hp_pinv : p * pinv = 1 := by
    calc U * Matrix.diagonal (fun i => Real.sqrt (ev i)) * Uᵀ *
          (U * Matrix.diagonal (fun i => (Real.sqrt (ev i))⁻¹) * Uᵀ)
        = U * (Matrix.diagonal (fun i => Real.sqrt (ev i)) *
            Matrix.diagonal (fun i => (Real.sqrt (ev i))⁻¹)) * Uᵀ := by
            simp only [Matrix.mul_assoc]; rw [← Matrix.mul_assoc Uᵀ U, hU_mul', Matrix.one_mul]
      _ = U * 1 * Uᵀ := by
            rw [Matrix.diagonal_mul_diagonal]; congr 2; ext i j
            by_cases hij : i = j
            · subst hij; simp [mul_inv_cancel₀ (ne_of_gt (Real.sqrt_pos.mpr (hev_pos i)))]
            · simp [hij]
      _ = 1 := by rw [Matrix.mul_one, hU_mul]
  have hpinv_p : pinv * p = 1 := mul_eq_one_comm.mp hp_pinv
  have hp_J0 : J0 * p * J0 = pinv := by
    have h1 := conj_diagonal_comp_eq (J0 * U) U hJ0U_mul hJ0U_mul' hU_mul hU_mul'
      ev (fun i => (ev i)⁻¹) hconj_ev Real.sqrt
    have hcomp : Real.sqrt ∘ (fun i => (ev i)⁻¹) = fun i => (Real.sqrt (ev i))⁻¹ := by
      ext i; simp [Real.sqrt_inv]
    rw [hcomp, Matrix.transpose_mul, J0_transpose] at h1
    simpa only [p, pinv, Function.comp_def, Matrix.mul_assoc] using h1
  have hX_J0 : J0 * X * J0 = -X := by
    have h1 := conj_diagonal_comp_eq (J0 * U) U hJ0U_mul hJ0U_mul' hU_mul hU_mul'
      ev (fun i => (ev i)⁻¹) hconj_ev (fun t => Real.log t / 2)
    have hcomp : (fun t => Real.log t / 2) ∘ (fun i => (ev i)⁻¹) = fun i => -(Real.log (ev i) / 2) := by
      ext i; simp [Real.log_inv, neg_div]
    rw [hcomp, Matrix.transpose_mul, J0_transpose] at h1
    have hneg : U * Matrix.diagonal (fun i => -(Real.log (ev i) / 2)) * Uᵀ = -X := by
      have hd : Matrix.diagonal (fun i => -(Real.log (ev i) / 2)) =
          -Matrix.diagonal (fun i => Real.log (ev i) / 2) := by
        ext i j; by_cases hij : i = j <;> simp [hij]
      rw [hd, Matrix.mul_neg, Matrix.neg_mul]
    rw [hneg] at h1
    simpa only [X, Function.comp_def, Matrix.mul_assoc] using h1
  obtain ⟨Ap, hAp⟩ := factor_posDef_O33 U ev hev_pos hU_mul hU_mul' hX_J0
  let k : Matrix (Fin 6) (Fin 6) ℝ := h * pinv
  have hpinv_T : pinvᵀ = pinv := by
    simp only [pinv, Matrix.transpose_mul, Matrix.transpose_transpose, Matrix.diagonal_transpose,
      Matrix.mul_assoc]
  have hk_orth : kᵀ * k = 1 := by
    calc kᵀ * k = pinv * S * pinv := by simp only [k, S, Matrix.transpose_mul, hpinv_T, Matrix.mul_assoc]
      _ = pinv * (p * p) * pinv := by rw [hp_sq]
      _ = (pinv * p) * (p * pinv) := by simp only [Matrix.mul_assoc]
      _ = 1 := by rw [hpinv_p, hp_pinv, Matrix.mul_one]
  have hk_O33 : kᵀ * J0 * k = J0 := by
    have hpinv_J0 : J0 * pinv * J0 = p := by
      calc J0 * pinv * J0 = J0 * (J0 * p * J0) * J0 := by rw [hp_J0]
        _ = (J0 * J0) * p * (J0 * J0) := by simp only [Matrix.mul_assoc]
        _ = p := by rw [J0_mul_J0, Matrix.one_mul, Matrix.mul_one]
    calc kᵀ * J0 * k = pinv * (hᵀ * J0 * h) * pinv := by
          simp only [k, Matrix.transpose_mul, hpinv_T, Matrix.mul_assoc]
      _ = pinv * J0 * pinv := by rw [hh_O33]
      _ = J0 * (J0 * pinv * J0) * pinv := by
          simp only [Matrix.mul_assoc]; rw [← Matrix.mul_assoc J0 J0, J0_mul_J0, Matrix.one_mul]
      _ = J0 * (p * pinv) := by rw [hpinv_J0, Matrix.mul_assoc]
      _ = J0 := by rw [hp_pinv, Matrix.mul_one]
  obtain ⟨s1, s2, Ak, hAk⟩ := factor_orth_O33 k hk_orth hk_O33
  refine ⟨s1, s2, Ak * Ap, ?_⟩
  have hg_eq : g = Pxy * h * ((1 / 2 : ℝ) • Pxy) := by
    calc g = 1 * g * 1 := by simp
      _ = (Pxy * ((1 / 2 : ℝ) • Pxy)) * g * (Pxy * ((1 / 2 : ℝ) • Pxy)) := by
            rw [Pxy_mul_inv]
      _ = Pxy * (((1 / 2 : ℝ) • Pxy) * g * Pxy) * ((1 / 2 : ℝ) • Pxy) := by
            simp only [Matrix.mul_assoc]
  have hh_kp : h = k * p := by simp only [k, Matrix.mul_assoc, hpinv_p, Matrix.mul_one]
  rw [phiMat_mul, ← hAp, ← Matrix.mul_assoc, ← hAk, hg_eq, hh_kp]
  simp only [p, Matrix.mul_assoc]
  rw [← Matrix.mul_assoc ((1 / 2 : ℝ) • Pxy) Pxy, Pxy_inv_mul, Matrix.one_mul]

/-- The kernel of `phiMat : SL4 → O(B6)` is `{±I_4}`. -/
theorem phiMat_eq_one_iff (A : SL4) : phiMat A = 1 ↔ A.1 = 1 ∨ A.1 = -1 := by
  constructor
  · intro hA
    have hskew : ∀ v : Fin 6 → ℝ, A.1 * skewMat v * A.1ᵀ = skewMat v := by
      intro v
      have h1 : unskew (A.1 * skewMat v * A.1ᵀ) = v := by
        rw [← phiMat_mulVec, hA, Matrix.one_mulVec]
      have hT : (A.1 * skewMat v * A.1ᵀ)ᵀ = -(A.1 * skewMat v * A.1ᵀ) := by
        simp [Matrix.transpose_mul, skewMat_transpose, Matrix.mul_assoc]
      calc A.1 * skewMat v * A.1ᵀ
          = skewMat (unskew (A.1 * skewMat v * A.1ᵀ)) := (skewMat_unskew_of_skew hT).symm
        _ = skewMat v := by rw [h1]
    let B : Matrix (Fin 4) (Fin 4) ℝ := A.1
    let C : Matrix (Fin 4) (Fin 4) ℝ := (A⁻¹).1
    have hBC : B * C = 1 := by
      have h := congrArg (fun X : SL4 => X.1) (mul_inv_cancel A)
      exact h
    have hE_elem : ∀ p q : Fin 4,
        B * (Matrix.single p q (1 : ℝ) - Matrix.single q p 1) * Bᵀ =
          Matrix.single p q 1 - Matrix.single q p 1 := by
      intro p q
      have h_from_skew : ∀ (M : Matrix (Fin 4) (Fin 4) ℝ), Mᵀ = -M → B * M * Bᵀ = M := by
        intro M hM
        rw [← skewMat_unskew_of_skew hM]
        exact hskew (unskew M)
      apply h_from_skew
      rw [Matrix.transpose_sub, Matrix.transpose_single, Matrix.transpose_single, neg_sub]
    have hE_comm : ∀ p q : Fin 4,
        B * (Matrix.single p q (1 : ℝ) - Matrix.single q p 1) =
          (Matrix.single p q 1 - Matrix.single q p 1) * Cᵀ := by
      intro p q
      have hCT : Bᵀ * Cᵀ = 1 := by
        rw [← Matrix.transpose_mul, mul_eq_one_comm.mp hBC, Matrix.transpose_one]
      calc B * (Matrix.single p q 1 - Matrix.single q p 1)
          = (B * (Matrix.single p q 1 - Matrix.single q p 1) * Bᵀ) * Cᵀ := by
              rw [Matrix.mul_assoc, hCT, Matrix.mul_one]
        _ = (Matrix.single p q 1 - Matrix.single q p 1) * Cᵀ := by rw [hE_elem p q]
    have hB_diag : ∀ i p : Fin 4, i ≠ p → B i p = 0 := by
      intro i p hip
      have hq : ∃ q : Fin 4, q ≠ i ∧ q ≠ p := by
        fin_cases i <;> fin_cases p <;> first | exact absurd rfl hip | exact ⟨0, by decide, by decide⟩ | exact ⟨1, by decide, by decide⟩ | exact ⟨2, by decide, by decide⟩
      obtain ⟨q, hqi, hqp⟩ := hq
      have h := congr_fun (congr_fun (hE_comm p q) i) q
      simp only [Matrix.sub_apply, Matrix.mul_apply, Matrix.single_apply,
        hip.symm, hqi, hqp.symm, false_and, and_false, and_true, ↓reduceIte,
        sub_zero, zero_mul, Finset.sum_const_zero] at h
      simpa using h
    have hdiag_prod : ∀ p q : Fin 4, p ≠ q → B p p * B q q = 1 := by
      intro p q hpq
      have h := congr_fun (congr_fun (hE_elem p q) p) q
      have hB_eq : B = Matrix.diagonal (fun i => B i i) := by
        ext i j; by_cases hij : i = j
        · subst hij; simp
        · simp [hij, hB_diag i j hij]
      rw [hB_eq, Matrix.diagonal_transpose, Matrix.mul_diagonal, Matrix.diagonal_mul] at h
      simp only [Matrix.sub_apply, Matrix.single_apply, true_and, and_true, ↓reduceIte,
        hpq, hpq.symm, false_and, sub_zero] at h
      linarith
    have h01 := hdiag_prod 0 1 (by decide)
    have h02 := hdiag_prod 0 2 (by decide)
    have h12 := hdiag_prod 1 2 (by decide)
    have h03 := hdiag_prod 0 3 (by decide)
    have hB0_sq : B 0 0 * B 0 0 = 1 := by
      have hne : B 1 1 * B 2 2 ≠ 0 := by rw [h12]; norm_num
      have h1 : (B 0 0 * B 0 0) * (B 1 1 * B 2 2) = 1 * (B 1 1 * B 2 2) := by
        calc (B 0 0 * B 0 0) * (B 1 1 * B 2 2)
            = (B 0 0 * B 1 1) * (B 0 0 * B 2 2) := by ring
          _ = 1 * 1 := by rw [h01, h02]
          _ = 1 * (B 1 1 * B 2 2) := by rw [h12]
      exact mul_right_cancel₀ hne h1
    rcases mul_self_eq_one_iff.mp hB0_sq with h0 | h0
    · left
      ext i j
      by_cases hij : i = j
      · subst hij
        fin_cases i
        · simpa [B] using h0
        · simp only [Matrix.one_apply_eq]; change B 1 1 = 1; rw [h0, one_mul] at h01; exact h01
        · simp only [Matrix.one_apply_eq]; change B 2 2 = 1; rw [h0, one_mul] at h02; exact h02
        · simp only [Matrix.one_apply_eq]; change B 3 3 = 1; rw [h0, one_mul] at h03; exact h03
      · simp [Matrix.one_apply_ne hij]; exact hB_diag i j hij
    · right
      ext i j
      by_cases hij : i = j
      · subst hij
        fin_cases i
        · simpa [B] using h0
        · simp only [Matrix.neg_apply, Matrix.one_apply_eq]; change B 1 1 = -1; rw [h0] at h01; linarith
        · simp only [Matrix.neg_apply, Matrix.one_apply_eq]; change B 2 2 = -1; rw [h0] at h02; linarith
        · simp only [Matrix.neg_apply, Matrix.one_apply_eq]; change B 3 3 = -1; rw [h0] at h03; linarith
      · simp [Matrix.neg_apply, Matrix.one_apply_ne hij]; exact hB_diag i j hij
  · intro hA
    apply Matrix.ext_of_mulVec_single
    intro c
    rw [phiMat_mulVec, Matrix.one_mulVec]
    rcases hA with h1 | h1 <;> rw [h1]
    · simp [unskew_skewMat]
    · simp [unskew_skewMat]

lemma signFlip_mul_self (s1 s2 : Bool) : signFlip s1 s2 * signFlip s1 s2 = 1 := by
  cases s1 <;> cases s2 <;> simp [signFlip, block6_mul, block6_one]

lemma phiMat_transpose (A : SL4) :
    phiMat (⟨A.1ᵀ, by rw [Matrix.det_transpose, A.2]⟩ : SL4) = (phiMat A)ᵀ := by
  let AT : SL4 := ⟨A.1ᵀ, by rw [Matrix.det_transpose, A.2]⟩
  change phiMat AT = (phiMat A)ᵀ
  have htr : ∀ u v : Fin 6 → ℝ, -(Matrix.trace (skewMat u * skewMat v)) = 2 * (u ⬝ᵥ v) := by
    intro u v
    simp [Matrix.trace, Matrix.diag, Matrix.mul_apply, skewMat, dPart, wPart, dotProduct,
      Fin.sum_univ_four, Fin.sum_univ_six]
    ring
  have hdot : ∀ u v : Fin 6 → ℝ,
      u ⬝ᵥ (phiMat AT *ᵥ v) = u ⬝ᵥ ((phiMat A)ᵀ *ᵥ v) := by
    intro u v
    have h1 : 2 * (u ⬝ᵥ (phiMat AT *ᵥ v)) =
        -(Matrix.trace (skewMat u * (A.1ᵀ * skewMat v * A.1))) := by
      rw [← htr, phiMat_mulVec AT v]
      have hsk : (AT.1 * skewMat v * AT.1ᵀ)ᵀ = -(AT.1 * skewMat v * AT.1ᵀ) := by
        simp [Matrix.transpose_mul, skewMat_transpose, Matrix.mul_assoc]
      rw [skewMat_unskew_of_skew hsk]
      simp [AT]
    have h2 : 2 * (u ⬝ᵥ ((phiMat A)ᵀ *ᵥ v)) =
        -(Matrix.trace ((A.1 * skewMat u * A.1ᵀ) * skewMat v)) := by
      rw [Matrix.dotProduct_mulVec, Matrix.vecMul_transpose, dotProduct_comm, ← htr, phiMat_mulVec]
      have hsk : (A.1 * skewMat u * A.1ᵀ)ᵀ = -(A.1 * skewMat u * A.1ᵀ) := by
        simp [Matrix.transpose_mul, skewMat_transpose, Matrix.mul_assoc]
      rw [skewMat_unskew_of_skew hsk, Matrix.trace_mul_comm]
    have htr_eq : Matrix.trace (skewMat u * (A.1ᵀ * skewMat v * A.1)) =
        Matrix.trace ((A.1 * skewMat u * A.1ᵀ) * skewMat v) := by
      calc Matrix.trace (skewMat u * (A.1ᵀ * skewMat v * A.1))
          = Matrix.trace ((skewMat u * A.1ᵀ * skewMat v) * A.1) := by simp only [Matrix.mul_assoc]
        _ = Matrix.trace (A.1 * (skewMat u * A.1ᵀ * skewMat v)) := Matrix.trace_mul_comm _ _
        _ = Matrix.trace ((A.1 * skewMat u * A.1ᵀ) * skewMat v) := by simp only [Matrix.mul_assoc]
    linarith
  ext i j
  have h := hdot (Pi.single i 1) (Pi.single j 1)
  simpa [dotProduct, Matrix.mulVec_single, Pi.single_apply] using h

lemma exists_sl4_signFlip_conj (s1 s2 : Bool) (A : SL4) :
    ∃ A' : SL4, signFlip s1 s2 * phiMat A * signFlip s1 s2 = phiMat A' := by
  have hswap_B6 : block6 (0 : Matrix (Fin 3) (Fin 3) ℝ) 1 1 0 = (2 : ℝ) • B6 := by
    ext i j; fin_cases i <;> fin_cases j <;> simp [B6, block6, Matrix.one_apply] <;> norm_num
  have hswap_sq : ((2 : ℝ) • B6) * ((2 : ℝ) • B6) = 1 := by
    rw [← hswap_B6, block6_mul]; simpa using block6_one
  have hswap_conj : ((2 : ℝ) • B6) * phiMat A * ((2 : ℝ) • B6) =
      phiMat ⟨(A⁻¹).1ᵀ, by rw [Matrix.det_transpose, (A⁻¹).2]⟩ := by
    rw [phiMat_transpose]
    have hinv : phiMat A⁻¹ * phiMat A = 1 := by rw [← phiMat_mul, inv_mul_cancel, phiMat_one]
    have hB := phiMat_preserves_B6 A⁻¹
    have h1 : (phiMat A⁻¹)ᵀ * ((2 : ℝ) • B6) * phiMat A⁻¹ = (2 : ℝ) • B6 := by
      simp only [Matrix.mul_smul, Matrix.smul_mul, hB]
    have h2 : (phiMat A⁻¹)ᵀ * ((2 : ℝ) • B6) = ((2 : ℝ) • B6) * phiMat A := by
      calc (phiMat A⁻¹)ᵀ * ((2 : ℝ) • B6)
          = (phiMat A⁻¹)ᵀ * ((2 : ℝ) • B6) * (phiMat A⁻¹ * phiMat A) := by rw [hinv, Matrix.mul_one]
        _ = ((phiMat A⁻¹)ᵀ * ((2 : ℝ) • B6) * phiMat A⁻¹) * phiMat A := by simp only [Matrix.mul_assoc]
        _ = ((2 : ℝ) • B6) * phiMat A := by rw [h1]
    calc ((2 : ℝ) • B6) * phiMat A * ((2 : ℝ) • B6)
        = (phiMat A⁻¹)ᵀ * ((2 : ℝ) • B6) * ((2 : ℝ) • B6) := by rw [← h2]
      _ = (phiMat A⁻¹)ᵀ * (((2 : ℝ) • B6) * ((2 : ℝ) • B6)) := by simp only [Matrix.mul_assoc]
      _ = (phiMat A⁻¹)ᵀ := by rw [hswap_sq, Matrix.mul_one]
  cases s1 <;> cases s2
  · exact ⟨A, by simp [signFlip]⟩
  · refine ⟨⟨(A⁻¹).1ᵀ, by rw [Matrix.det_transpose, (A⁻¹).2]⟩, ?_⟩
    simpa [signFlip, hswap_B6] using hswap_conj
  · refine ⟨⟨(A⁻¹).1ᵀ, by rw [Matrix.det_transpose, (A⁻¹).2]⟩, ?_⟩
    have hneg : block6 (0 : Matrix (Fin 3) (Fin 3) ℝ) (-1) (-1) 0 = -((2 : ℝ) • B6) := by
      rw [← hswap_B6]; ext i j; by_cases hi : i.1 < 3 <;> by_cases hj : j.1 < 3 <;> simp [block6, hi, hj]
    simpa [signFlip, hneg] using hswap_conj
  · exact ⟨A, by simp [signFlip]⟩

end PC674.Part1

end Part1_Section

section Part2_Section

open MeasureTheory Matrix

namespace PC674.Part2

def eucNormSq {d : ℕ} (v : Fin d → ℝ) : ℝ := ∑ i : Fin d, (v i) ^ 2

noncomputable def eucNorm {d : ℕ} (v : Fin d → ℝ) : ℝ := Real.sqrt (eucNormSq v)

lemma eucNormSq_nonneg {d : ℕ} (v : Fin d → ℝ) : 0 ≤ eucNormSq v :=
  Finset.sum_nonneg fun _ _ => sq_nonneg _

lemma eucNorm_nonneg {d : ℕ} (v : Fin d → ℝ) : 0 ≤ eucNorm v :=
  Real.sqrt_nonneg _

lemma eucNorm_sq {d : ℕ} (v : Fin d → ℝ) : (eucNorm v) ^ 2 = eucNormSq v :=
  Real.sq_sqrt (eucNormSq_nonneg v)

lemma abs_le_eucNorm {d : ℕ} (v : Fin d → ℝ) (i : Fin d) : |v i| ≤ eucNorm v :=
  Real.abs_le_sqrt (Finset.single_le_sum (f := fun j => (v j) ^ 2)
    (fun _ _ => sq_nonneg _) (Finset.mem_univ i))

lemma eucNormSq_smul {d : ℕ} (c : ℝ) (v : Fin d → ℝ) :
    eucNormSq (c • v) = c ^ 2 * eucNormSq v := by
  simp [eucNormSq, Finset.mul_sum, mul_pow]

lemma eucNorm_smul {d : ℕ} (c : ℝ) (v : Fin d → ℝ) :
    eucNorm (c • v) = |c| * eucNorm v := by
  rw [eucNorm, eucNormSq_smul, Real.sqrt_mul (sq_nonneg c), Real.sqrt_sq_eq_abs]; rfl

/-! ### 1. Extending a primitive integer vector to `SL(d, ℤ)` -/

def IsPrimitive {d : ℕ} (z : Fin d → ℤ) : Prop :=
  z ≠ 0 ∧ ∀ k : ℤ, (∀ i : Fin d, k ∣ z i) → |k| = 1

lemma isPrimitive_mulVec_of_det_one {d : ℕ} {T : Matrix (Fin d) (Fin d) ℤ} (hT : T.det = 1)
    {z : Fin d → ℤ} (hz : IsPrimitive z) : IsPrimitive (T *ᵥ z) := by
  have hTinv : T.adjugate * T = 1 := by rw [Matrix.adjugate_mul, hT, one_smul]
  refine ⟨fun h0 => hz.1 ?_, fun k hk => hz.2 k fun i => ?_⟩
  · have := congr_arg (T.adjugate *ᵥ ·) h0
    simpa [Matrix.mulVec_mulVec, hTinv] using this
  · have hz_eq : z = T.adjugate *ᵥ (T *ᵥ z) := by rw [Matrix.mulVec_mulVec, hTinv, Matrix.one_mulVec]
    rw [hz_eq]
    simp only [Matrix.mulVec, dotProduct]
    exact Finset.dvd_sum fun j _ => dvd_mul_of_dvd_right (hk j) _

lemma exists_slZ_first_col_of_single {n : ℕ} (i₀ : Fin (n + 2)) (s : ℤ) (hs : |s| = 1) :
    ∃ M : Matrix (Fin (n + 2)) (Fin (n + 2)) ℤ, M.det = 1 ∧
      ∀ i, M i 0 = if i = i₀ then s else 0 := by
  have hs_cases : s = 1 ∨ s = -1 := abs_eq (by norm_num) |>.mp hs
  by_cases h0 : i₀ = 0
  · subst h0
    rcases hs_cases with rfl | rfl
    · refine ⟨1, Matrix.det_one, fun i => ?_⟩
      simp [Matrix.one_apply, eq_comm]
    · refine ⟨Matrix.diagonal (fun i : Fin (n + 2) => if i = 0 ∨ i = 1 then (-1 : ℤ) else 1), ?_, fun i => ?_⟩
      · rw [Matrix.det_diagonal]
        have h01 : (0 : Fin (n + 2)) ≠ 1 := Fin.zero_ne_one
        have hsplit : Finset.univ = ({0, 1} : Finset (Fin (n + 2))) ∪
            (Finset.univ.erase 0).erase 1 := by
          ext x; simp
        rw [hsplit, Finset.prod_union]
        · have h1 : (∏ x ∈ ({0, 1} : Finset (Fin (n + 2))),
              if x = 0 ∨ x = 1 then (-1 : ℤ) else 1) = 1 := by
            rw [Finset.prod_pair h01]; norm_num
          have h2 : (∏ x ∈ (Finset.univ.erase (0 : Fin (n + 2))).erase 1,
              if x = 0 ∨ x = 1 then (-1 : ℤ) else 1) = 1 := by
            apply Finset.prod_eq_one
            intro x hx
            simp only [Finset.mem_erase, Finset.mem_univ, and_true] at hx
            simp [hx.1, hx.2]
          rw [h1, h2, mul_one]
        · rw [Finset.disjoint_left]; intro x hx; simp only [Finset.mem_insert,
            Finset.mem_singleton, Finset.mem_erase, Finset.mem_univ, and_true] at hx ⊢
          tauto
      · by_cases hi : i = 0 <;> simp [hi]
  · let σ : Equiv.Perm (Fin (n + 2)) := Equiv.swap 0 i₀
    let P : Matrix (Fin (n + 2)) (Fin (n + 2)) ℤ := σ.permMatrix ℤ
    have hPdet : P.det = -1 := by
      rw [Matrix.det_permutation, Equiv.Perm.sign_swap (Ne.symm h0)]
      norm_num
    let D : Matrix (Fin (n + 2)) (Fin (n + 2)) ℤ :=
      Matrix.diagonal (fun j : Fin (n + 2) => if j = 0 then s else if j = i₀ then -s else 1)
    have hDdet : D.det = -1 := by
      rw [Matrix.det_diagonal]
      have hsplit : Finset.univ = ({0, i₀} : Finset (Fin (n + 2))) ∪
          (Finset.univ.erase 0).erase i₀ := by
        ext x; simp; tauto
      rw [hsplit, Finset.prod_union]
      · have h1 : (∏ x ∈ ({0, i₀} : Finset (Fin (n + 2))),
            if x = 0 then s else if x = i₀ then -s else 1) = -1 := by
          rw [Finset.prod_pair (Ne.symm h0)]
          simp only [↓reduceIte, h0]
          rcases hs_cases with rfl | rfl <;> norm_num
        have h2 : (∏ x ∈ (Finset.univ.erase (0 : Fin (n + 2))).erase i₀,
            if x = 0 then s else if x = i₀ then -s else 1) = 1 := by
          apply Finset.prod_eq_one; intro x hx
          simp only [Finset.mem_erase, Finset.mem_univ, and_true] at hx
          simp [hx.1, hx.2]
        rw [h1, h2, mul_one]
      · rw [Finset.disjoint_left]; intro x hx; simp only [Finset.mem_insert,
          Finset.mem_singleton, Finset.mem_erase, Finset.mem_univ, and_true] at hx ⊢
        tauto
    refine ⟨P * D, by rw [Matrix.det_mul, hPdet, hDdet]; norm_num, fun i => ?_⟩
    simp only [P, D, Matrix.mul_diagonal, Equiv.Perm.permMatrix, σ]
    simp only [↓reduceIte]
    by_cases hi : i = i₀
    · subst hi; simp [Equiv.swap_apply_right]
    · have hne : (Equiv.swap (0 : Fin (n + 2)) i₀) i ≠ 0 := by
        intro h
        have := congr_arg (Equiv.swap (0 : Fin (n + 2)) i₀) h
        simp at this
        exact hi this
      have hP0 : (Equiv.swap (0 : Fin (n + 2)) i₀).permMatrix ℤ i 0 = 0 := by
        simp [Equiv.Perm.permMatrix, Matrix.one_apply, hne]
      simpa [hi, P] using congr_arg (· * s) hP0

lemma exists_slZ_first_col {n : ℕ} (z : Fin (n + 2) → ℤ) (hz : IsPrimitive z) :
    ∃ M : Matrix (Fin (n + 2)) (Fin (n + 2)) ℤ, M.det = 1 ∧ ∀ i, M i 0 = z i := by
  suffices ∀ N : ℕ, ∀ z : Fin (n + 2) → ℤ, (∑ i, (z i).natAbs) = N → IsPrimitive z →
      ∃ M : Matrix (Fin (n + 2)) (Fin (n + 2)) ℤ, M.det = 1 ∧ ∀ i, M i 0 = z i by
    exact this _ z rfl hz
  intro N
  induction N using Nat.strong_induction_on with
  | h N ih =>
    intro z hsum hprim
    have hex1 : ∃ i, z i ≠ 0 := Function.ne_iff.mp hprim.1
    by_cases htwo : ∃ i j : Fin (n + 2), i ≠ j ∧ z i ≠ 0 ∧ z j ≠ 0
    · obtain ⟨i, j, hij, hzi, hzj⟩ := htwo
      wlog hle : (z i).natAbs ≤ (z j).natAbs generalizing i j
      · exact this j i hij.symm hzj hzi (le_of_not_ge hle)
      let sgn : ℤ := if (0 < z i ↔ 0 < z j) then -1 else 1
      let T : Matrix (Fin (n + 2)) (Fin (n + 2)) ℤ := Matrix.transvection j i sgn
      have hTdet : T.det = 1 := Matrix.det_transvection_of_ne j i hij.symm sgn
      let z' : Fin (n + 2) → ℤ := T *ᵥ z
      have hz'_j : z' j = z j + sgn * z i := by
        simp [z', T, Matrix.transvection, Matrix.add_mulVec, Matrix.single_mulVec_eq]
      have hz'_ne : ∀ k ≠ j, z' k = z k := by
        intro k hkj
        simp [z', T, Matrix.transvection, Matrix.add_mulVec, Matrix.mulVec, dotProduct,
          Matrix.single_apply, hkj.symm]
      have hdec : (z' j).natAbs < (z j).natAbs := by
        rw [hz'_j]
        simp only [sgn]
        split_ifs with hs <;> omega
      have hsum_lt : (∑ k, (z' k).natAbs) < N := by
        rw [← hsum]
        apply Finset.sum_lt_sum
        · intro k _
          by_cases hkj : k = j
          · subst hkj; exact le_of_lt hdec
          · rw [hz'_ne k hkj]
        · exact ⟨j, Finset.mem_univ j, hdec⟩
      obtain ⟨M', hM'det, hM'col⟩ := ih _ hsum_lt z' rfl (isPrimitive_mulVec_of_det_one hTdet hprim)
      let Tinv : Matrix (Fin (n + 2)) (Fin (n + 2)) ℤ := Matrix.transvection j i (-sgn)
      have hTinv_det : Tinv.det = 1 := Matrix.det_transvection_of_ne j i hij.symm (-sgn)
      have hTinv_mul : Tinv * T = 1 := by
        simp [Tinv, T, Matrix.transvection_mul_transvection_same j i hij.symm]
      refine ⟨Tinv * M', by rw [Matrix.det_mul, hTinv_det, hM'det, mul_one], fun k => ?_⟩
      have hcol : (Tinv * M') k 0 = (Tinv *ᵥ (M'.col 0)) k := by
        simp [Matrix.mul_apply, Matrix.mulVec, dotProduct, Matrix.col_apply]
      rw [hcol]
      have hM'c : M'.col 0 = z' := funext hM'col
      rw [hM'c]
      simp [z', Matrix.mulVec_mulVec, hTinv_mul]
    · push_neg at htwo
      obtain ⟨i₀, hi₀⟩ := hex1
      have hzero : ∀ j ≠ i₀, z j = 0 := fun j hj => htwo i₀ j hj.symm hi₀
      have hdiv : ∀ k, z i₀ ∣ z k := fun k => by
        by_cases hk : k = i₀
        · subst hk; exact dvd_refl _
        · rw [hzero k hk]; exact dvd_zero _
      have habs : |z i₀| = 1 := hprim.2 (z i₀) hdiv
      obtain ⟨M, hMdet, hMcol⟩ := exists_slZ_first_col_of_single i₀ (z i₀) habs
      refine ⟨M, hMdet, fun i => ?_⟩
      rw [hMcol i]
      by_cases hi : i = i₀
      · simp [hi]
      · simp [hi, hzero i hi]

/-! ### 2. Householder orthogonal matrix mapping `u` to `e_0` -/

noncomputable def householder {d : ℕ} (hd : 0 < d) (u : Fin d → ℝ) : Matrix (Fin d) (Fin d) ℝ :=
  let e0 : Fin d → ℝ := Pi.single ⟨0, hd⟩ 1
  if u = e0 then 1
  else
    let w := u - e0
    1 - (2 / eucNormSq w) • Matrix.vecMulVec w w

lemma householder_transpose {d : ℕ} (hd : 0 < d) (u : Fin d → ℝ) :
    (householder hd u)ᵀ = householder hd u := by
  unfold householder; dsimp only
  split_ifs
  · exact Matrix.transpose_one
  · ext i j
    simp [Matrix.vecMulVec_apply, Matrix.one_apply, eq_comm, mul_comm]

lemma householder_mul_self {d : ℕ} (hd : 0 < d) (u : Fin d → ℝ) :
    householder hd u * householder hd u = 1 := by
  unfold householder; dsimp only
  split_ifs with h
  · exact Matrix.mul_one 1
  · set e0 : Fin d → ℝ := Pi.single ⟨0, hd⟩ 1
    set w := u - e0
    have hw_ne : w ≠ 0 := sub_ne_zero.mpr h
    have hwn_pos : 0 < eucNormSq w := by
      obtain ⟨i, hi⟩ := Function.ne_iff.mp hw_ne
      exact Finset.sum_pos' (fun _ _ => sq_nonneg _) ⟨i, Finset.mem_univ i, sq_pos_of_ne_zero hi⟩
    have hwn_ne : eucNormSq w ≠ 0 := ne_of_gt hwn_pos
    have hvv : Matrix.vecMulVec w w * Matrix.vecMulVec w w = eucNormSq w • Matrix.vecMulVec w w := by
      ext i j
      simp only [Matrix.mul_apply, Matrix.vecMulVec_apply, Matrix.smul_apply, smul_eq_mul, eucNormSq]
      calc ∑ k : Fin d, w i * w k * (w k * w j)
          = (∑ k : Fin d, w k ^ 2) * (w i * w j) := by
            rw [Finset.sum_mul]; congr 1; ext k; ring
        _ = _ := rfl
    ext i j
    simp only [Matrix.sub_mul, Matrix.mul_sub, Matrix.one_mul, Matrix.mul_one,
      Matrix.smul_mul, Matrix.mul_smul, hvv, smul_smul, Matrix.sub_apply,
      Matrix.smul_apply, smul_eq_mul, Matrix.vecMulVec_apply]
    field_simp
    ring

lemma householder_mulVec_self {d : ℕ} (hd : 0 < d) (u : Fin d → ℝ) (hu : eucNormSq u = 1) :
    householder hd u *ᵥ u = Pi.single ⟨0, hd⟩ 1 := by
  unfold householder; dsimp only
  split_ifs with h
  · rw [Matrix.one_mulVec, h]
  · set e0 : Fin d → ℝ := Pi.single ⟨0, hd⟩ 1
    set w := u - e0
    have hw_ne : w ≠ 0 := sub_ne_zero.mpr h
    have hwn_pos : 0 < eucNormSq w := by
      obtain ⟨i, hi⟩ := Function.ne_iff.mp hw_ne
      exact Finset.sum_pos' (fun _ _ => sq_nonneg _) ⟨i, Finset.mem_univ i, sq_pos_of_ne_zero hi⟩
    have hwn_ne : eucNormSq w ≠ 0 := ne_of_gt hwn_pos
    have he0_sq : eucNormSq e0 = 1 := by
      simp [eucNormSq, e0, Pi.single_apply]
    have hwu : w ⬝ᵥ u = eucNormSq w / 2 := by
      have hdot_e0 : e0 ⬝ᵥ u = u ⟨0, hd⟩ := by simp [dotProduct, e0, Pi.single_apply]
      have h1 : eucNormSq w = eucNormSq u - 2 * u ⟨0, hd⟩ + eucNormSq e0 := by
        simp only [eucNormSq, w, Pi.sub_apply]
        calc ∑ i : Fin d, (u i - e0 i) ^ 2
            = ∑ i : Fin d, (u i ^ 2 - 2 * (e0 i * u i) + e0 i ^ 2) := by
              congr 1; ext i; ring
          _ = (∑ i, u i ^ 2) - 2 * (∑ i, e0 i * u i) + (∑ i, e0 i ^ 2) := by
              rw [Finset.sum_add_distrib, Finset.sum_sub_distrib, Finset.mul_sum]
          _ = eucNormSq u - 2 * (e0 ⬝ᵥ u) + eucNormSq e0 := rfl
          _ = eucNormSq u - 2 * u ⟨0, hd⟩ + eucNormSq e0 := by rw [hdot_e0]
      have h2 : w ⬝ᵥ u = eucNormSq u - u ⟨0, hd⟩ := by
        simp only [dotProduct, w, Pi.sub_apply, sub_mul, Finset.sum_sub_distrib]
        have : ∑ i : Fin d, u i * u i = eucNormSq u := by simp [eucNormSq, sq]
        rw [this]; congr 1
      linarith
    ext i
    simp only [Matrix.sub_mulVec, Matrix.one_mulVec, Matrix.smul_mulVec,
      Pi.sub_apply, Pi.smul_apply, smul_eq_mul]
    have hmv : (Matrix.vecMulVec w w *ᵥ u) i = w i * (w ⬝ᵥ u) := by
      simp only [Matrix.mulVec, dotProduct, Matrix.vecMulVec_apply, Finset.mul_sum]
      congr 1; ext j; ring
    rw [hmv, hwu]
    have hwi : w i = u i - e0 i := rfl
    rw [hwi]
    field_simp
    ring

lemma householder_eucNormSq {d : ℕ} (hd : 0 < d) (u x : Fin d → ℝ) :
    eucNormSq (householder hd u *ᵥ x) = eucNormSq x := by
  have hQQ : (householder hd u)ᵀ * householder hd u = 1 := by
    rw [householder_transpose, householder_mul_self]
  calc eucNormSq (householder hd u *ᵥ x)
      = (householder hd u *ᵥ x) ⬝ᵥ (householder hd u *ᵥ x) := by simp [eucNormSq, dotProduct, sq]
    _ = x ⬝ᵥ ((householder hd u)ᵀ *ᵥ (householder hd u *ᵥ x)) := by
        have hdot : ∀ (M : Matrix (Fin d) (Fin d) ℝ) (a b : Fin d → ℝ),
            (M *ᵥ a) ⬝ᵥ b = a ⬝ᵥ (Mᵀ *ᵥ b) := by
          intro M a b
          simp only [dotProduct, Matrix.mulVec, Matrix.transpose_apply, Finset.mul_sum, Finset.sum_mul]
          rw [Finset.sum_comm]
          congr 1; ext i; congr 1; ext j; ring
        exact hdot (householder hd u) x (householder hd u *ᵥ x)
    _ = x ⬝ᵥ (((householder hd u)ᵀ * householder hd u) *ᵥ x) := by
        rw [Matrix.mulVec_mulVec]
    _ = x ⬝ᵥ x := by rw [hQQ, Matrix.one_mulVec]
    _ = eucNormSq x := by simp [eucNormSq, dotProduct, sq]

lemma householder_abs_det {d : ℕ} (hd : 0 < d) (u : Fin d → ℝ) :
    |(householder hd u).det| = 1 := by
  have hsq : (householder hd u).det ^ 2 = 1 := by
    have := congr_arg Matrix.det (householder_mul_self hd u)
    rw [Matrix.det_mul, Matrix.det_one] at this
    linarith [sq (householder hd u).det]
  have hcases : (householder hd u).det = 1 ∨ (householder hd u).det = -1 :=
    sq_eq_one_iff.mp hsq
  rcases hcases with h | h <;> simp [h]

/-! ### 3. Minkowski first theorem → short nonzero lattice vector -/

lemma minkowski_short_vec (d : ℕ) (hd : 0 < d) (V : ℝ) (hV : 0 < V)
    (P : Matrix (Fin d) (Fin d) ℝ) (hdet : P.det ≠ 0) (hle : |P.det| ≤ V) :
    ∃ z : Fin d → ℤ, z ≠ 0 ∧
      eucNorm (P *ᵥ (fun j => (z j : ℝ))) ≤ Real.sqrt d * (V ^ ((1 : ℝ) / d) + 1) := by
  let b : Module.Basis (Fin d) ℝ (Fin d → ℝ) :=
    Module.Basis.mk (v := fun j => P.col j)
      (by
        rw [Fintype.linearIndependent_iff]
        intro g hg
        have hmul : P *ᵥ g = 0 := by
          ext i
          have hi := congr_fun hg i
          simpa [Matrix.mulVec, dotProduct, Matrix.col_apply, Finset.sum_apply, mul_comm] using hi
        have hinv : P⁻¹ *ᵥ (P *ᵥ g) = 0 := by rw [hmul, Matrix.mulVec_zero]
        rw [Matrix.mulVec_mulVec, Matrix.nonsing_inv_mul _ (isUnit_iff_ne_zero.mpr hdet),
          Matrix.one_mulVec] at hinv
        intro i; exact congr_fun hinv i)
      (by
        intro v _
        have hmul : P *ᵥ (P⁻¹ *ᵥ v) = v := by
          rw [Matrix.mulVec_mulVec, Matrix.mul_nonsing_inv _ (isUnit_iff_ne_zero.mpr hdet),
            Matrix.one_mulVec]
        rw [← hmul]
        have hsum : P *ᵥ (P⁻¹ *ᵥ v) = ∑ j : Fin d, (P⁻¹ *ᵥ v) j • P.col j := by
          ext i; simp [Matrix.mulVec, dotProduct, Matrix.col_apply, Finset.sum_apply, mul_comm]
        rw [hsum]
        exact Submodule.sum_mem _ fun j _ =>
          Submodule.smul_mem _ _ (Submodule.subset_span ⟨j, rfl⟩))
  have hb_apply : ∀ j : Fin d, b j = P.col j := fun j => by simp [b]
  have hvol_fund : volume (ZSpan.fundamentalDomain b) = ENNReal.ofReal |P.det| := by
    rw [ZSpan.volume_fundamentalDomain b]
    congr 2
    have hmat : Matrix.of b = Pᵀ := by ext i j; simp [hb_apply, Matrix.col_apply]
    rw [hmat, Matrix.det_transpose]
  let r : ℝ := V ^ ((1 : ℝ) / d) + 1
  have hr_pos : 0 < r := by positivity
  let s : Set (Fin d → ℝ) := Set.pi Set.univ (fun _ => Set.Icc (-r) r)
  have hs_symm : ∀ x ∈ s, -x ∈ s := by
    intro x hx i _
    have hi := hx i (Set.mem_univ i)
    simp only [Set.mem_Icc, Pi.neg_apply] at hi ⊢
    constructor <;> linarith
  have hs_conv : Convex ℝ s := convex_pi fun _ _ => convex_Icc (-r) r
  have hvol_s : volume s = ENNReal.ofReal ((2 * r) ^ d) := by
    rw [volume_pi, Measure.pi_pi]
    simp only [Real.volume_Icc, sub_neg_eq_add, ← two_mul, Finset.prod_const, Finset.card_univ,
      Fintype.card_fin, ENNReal.ofReal_pow (by positivity : (0 : ℝ) ≤ 2 * r)]
  have hlt : volume (ZSpan.fundamentalDomain b) * 2 ^ Module.finrank ℝ (Fin d → ℝ) < volume s := by
    rw [hvol_fund, hvol_s, Module.finrank_pi, Fintype.card_fin]
    have hd_pos : (0 : ℝ) < d := Nat.cast_pos.mpr hd
    have hrd : V < r ^ d := by
      have h1 : V ^ ((1 : ℝ) / d) < r := lt_add_one _
      have h2 : (V ^ ((1 : ℝ) / d)) ^ d = V := by
        rw [← Real.rpow_natCast, ← Real.rpow_mul (le_of_lt hV), one_div_mul_cancel (ne_of_gt hd_pos),
          Real.rpow_one]
      calc V = (V ^ ((1 : ℝ) / d)) ^ d := h2.symm
        _ < r ^ d := pow_lt_pow_left₀ h1 (by positivity) (ne_of_gt hd)
    have hmul_lt : |P.det| * 2 ^ d < (2 * r) ^ d := by
      rw [mul_pow, mul_comm (2 ^ d)]
      exact mul_lt_mul_of_pos_right (lt_of_le_of_lt hle hrd) (by positivity)
    have h2 : (2 : ENNReal) ^ d = ENNReal.ofReal ((2 : ℝ) ^ d) := by
      rw [ENNReal.ofReal_pow (by norm_num : (0 : ℝ) ≤ 2)]; norm_num
    rw [h2, ← ENNReal.ofReal_mul (abs_nonneg _)]
    exact ENNReal.ofReal_lt_ofReal_iff (by positivity) |>.mpr hmul_lt
  have hfund := ZSpan.isAddFundamentalDomain' b volume
  haveI : Countable (Submodule.span ℤ (Set.range b)).toAddSubgroup := by
    have hsurj : Function.Surjective
        (fun z : Fin d → ℤ => (⟨∑ j : Fin d, z j • b j,
          Submodule.sum_mem _ fun j _ => Submodule.smul_mem _ _ (Submodule.subset_span ⟨j, rfl⟩)⟩ :
          (Submodule.span ℤ (Set.range b)).toAddSubgroup)) := by
      rintro ⟨x, hx⟩
      rw [Submodule.mem_toAddSubgroup, Submodule.mem_span_range_iff_exists_fun] at hx
      obtain ⟨z, rfl⟩ := hx
      exact ⟨z, rfl⟩
    exact hsurj.countable
  obtain ⟨⟨x, hx_mem⟩, hx_ne, hx_s⟩ :=
    exists_ne_zero_mem_lattice_of_measure_mul_two_pow_lt_measure hfund hs_symm hs_conv hlt
  have hx_ne' : x ≠ 0 := fun h0 => hx_ne (Subtype.ext h0)
  rw [Submodule.mem_toAddSubgroup, Submodule.mem_span_range_iff_exists_fun] at hx_mem
  obtain ⟨z, hz⟩ := hx_mem
  have hx_eq : x = P *ᵥ (fun j => (z j : ℝ)) := by
    rw [← hz]
    ext i
    simp [Matrix.mulVec, dotProduct, hb_apply, Matrix.col_apply, Finset.sum_apply,
      zsmul_eq_mul, mul_comm]
  refine ⟨z, fun hz0 => hx_ne' (by rw [hx_eq, hz0]; ext i; simp [Matrix.mulVec, dotProduct]), ?_⟩
  rw [← hx_eq]
  have hsq : eucNormSq x ≤ (d : ℝ) * r ^ 2 := by
    calc eucNormSq x = ∑ i : Fin d, (x i) ^ 2 := rfl
      _ ≤ ∑ _i : Fin d, r ^ 2 := by
        apply Finset.sum_le_sum; intro i _
        have hi := hx_s i (Set.mem_univ i)
        simp only [Set.mem_Icc] at hi
        nlinarith [sq_abs (x i), abs_le.mpr hi]
      _ = (d : ℝ) * r ^ 2 := by simp
  calc eucNorm x = Real.sqrt (eucNormSq x) := rfl
    _ ≤ Real.sqrt ((d : ℝ) * r ^ 2) := Real.sqrt_le_sqrt hsq
    _ = Real.sqrt d * r := by
      rw [Real.sqrt_mul (Nat.cast_nonneg d), Real.sqrt_sq (le_of_lt hr_pos)]

/-! ### 4. Existence of a shortest nonzero lattice vector -/

lemma exists_shortest_lattice_vec (d : ℕ) (P : Matrix (Fin d) (Fin d) ℝ) (hdet : P.det ≠ 0)
    (z₀ : Fin d → ℤ) (hz₀ : z₀ ≠ 0) :
    ∃ z₁ : Fin d → ℤ, z₁ ≠ 0 ∧
      eucNorm (P *ᵥ (fun j => (z₁ j : ℝ))) ≤ eucNorm (P *ᵥ (fun j => (z₀ j : ℝ))) ∧
      ∀ z : Fin d → ℤ, z ≠ 0 →
        eucNorm (P *ᵥ (fun j => (z₁ j : ℝ))) ≤ eucNorm (P *ᵥ (fun j => (z j : ℝ))) := by
  set B := eucNorm (P *ᵥ (fun j => (z₀ j : ℝ)))
  -- Bound integer coordinates via P⁻¹
  let C : ℝ := ∑ i : Fin d, ∑ j : Fin d, |P⁻¹ i j|
  let N : ℤ := ⌈C * B⌉ + 1
  have hbound : ∀ z : Fin d → ℤ, eucNorm (P *ᵥ (fun j => (z j : ℝ))) ≤ B →
      ∀ j : Fin d, |z j| ≤ N := by
    intro z hz j
    have hv : (fun k => (z k : ℝ)) = P⁻¹ *ᵥ (P *ᵥ (fun k => (z k : ℝ))) := by
      rw [Matrix.mulVec_mulVec, Matrix.nonsing_inv_mul _ (isUnit_iff_ne_zero.mpr hdet),
        Matrix.one_mulVec]
    have hj : |(z j : ℝ)| ≤ C * B := by
      have h1 := congr_fun hv j
      rw [h1]
      simp only [Matrix.mulVec, dotProduct]
      calc |∑ k : Fin d, P⁻¹ j k * (P *ᵥ (fun l => (z l : ℝ))) k|
          ≤ ∑ k : Fin d, |P⁻¹ j k * (P *ᵥ (fun l => (z l : ℝ))) k| :=
            Finset.abs_sum_le_sum_abs _ _
        _ = ∑ k : Fin d, |P⁻¹ j k| * |(P *ᵥ (fun l => (z l : ℝ))) k| := by
            congr 1; ext k; exact abs_mul _ _
        _ ≤ ∑ k : Fin d, |P⁻¹ j k| * B := by
            apply Finset.sum_le_sum; intro k _
            exact mul_le_mul_of_nonneg_left ((abs_le_eucNorm _ k).trans hz) (abs_nonneg _)
        _ = (∑ k : Fin d, |P⁻¹ j k|) * B := by rw [← Finset.sum_mul]
        _ ≤ C * B := by
            apply mul_le_mul_of_nonneg_right _ (eucNorm_nonneg _)
            exact Finset.single_le_sum (f := fun i => ∑ k : Fin d, |P⁻¹ i k|)
              (fun i _ => Finset.sum_nonneg fun k _ => abs_nonneg _) (Finset.mem_univ j)
    have hN : C * B ≤ (N : ℝ) := by
      simp only [N, Int.cast_add, Int.cast_one]
      linarith [Int.le_ceil (C * B)]
    exact_mod_cast (hj.trans hN)
  let box : Finset (Fin d → ℤ) :=
    Fintype.piFinset fun _ : Fin d => Finset.Icc (-N) N
  let S : Finset (Fin d → ℤ) := box.filter (· ≠ 0)
  have hz₀_mem : z₀ ∈ S := by
    rw [Finset.mem_filter]
    refine ⟨Fintype.mem_piFinset.mpr fun j => Finset.mem_Icc.mpr ?_, hz₀⟩
    exact abs_le.mp (hbound z₀ (le_refl B) j)
  obtain ⟨z₁, hz₁_mem, hz₁_min⟩ :=
    S.exists_min_image (fun z => eucNorm (P *ᵥ (fun j => (z j : ℝ)))) ⟨z₀, hz₀_mem⟩
  have hz₁_ne : z₁ ≠ 0 := (Finset.mem_filter.mp hz₁_mem).2
  have hz₁_le_z₀ : eucNorm (P *ᵥ (fun j => (z₁ j : ℝ))) ≤ B := hz₁_min z₀ hz₀_mem
  refine ⟨z₁, hz₁_ne, hz₁_le_z₀, fun z hz => ?_⟩
  by_cases hle : eucNorm (P *ᵥ (fun j => (z j : ℝ))) ≤ B
  · apply hz₁_min z
    rw [Finset.mem_filter]
    refine ⟨Fintype.mem_piFinset.mpr fun j => Finset.mem_Icc.mpr ?_, hz⟩
    exact abs_le.mp (hbound z hle j)
  · exact hz₁_le_z₀.trans (le_of_not_ge hle)

/-! ### 5. Main Theorem: Mahler Bounded Basis (Korkine-Zolotarev induction) -/

theorem mahler_bounded_basis (d : ℕ) (hd : 0 < d) (ε V : ℝ) (hε : 0 < ε) (hV : 0 < V) :
    ∃ R : ℝ, 0 < R ∧
      ∀ P : Matrix (Fin d) (Fin d) ℝ,
        P.det ≠ 0 → |P.det| ≤ V →
        (∀ z : Fin d → ℤ, z ≠ 0 →
          ε ≤ Real.sqrt (∑ i : Fin d, (P.mulVec (fun j => (z j : ℝ)) i) ^ 2)) →
        ∃ M : Matrix (Fin d) (Fin d) ℤ, M.det = 1 ∧
          ∀ i j : Fin d, |(P * M.map (Int.cast : ℤ → ℝ)) i j| ≤ R := by
  induction d generalizing ε V with
  | zero => omega
  | succ m ih =>
    cases m with
    | zero =>
      refine ⟨V, hV, fun P _ hle _ => ⟨1, Matrix.det_one, fun i j => ?_⟩⟩
      fin_cases i; fin_cases j
      have hmap1 : ((1 : Matrix (Fin 1) (Fin 1) ℤ).map (Int.cast : ℤ → ℝ)) = 1 := by
        ext a b; fin_cases a; fin_cases b; simp
      rw [hmap1, Matrix.mul_one]
      simpa [Matrix.det_fin_one] using hle
    | succ n =>
      -- Dimension is n + 2 ≥ 2
      have hd_pos : 0 < n + 2 := by omega
      have hm_pos : 0 < n + 1 := by omega
      let ε' : ℝ := (Real.sqrt 3 / 2) * ε
      have hε' : 0 < ε' := by positivity
      let V' : ℝ := V / ε
      have hV' : 0 < V' := div_pos hV hε
      obtain ⟨R', hR'_pos, hIH⟩ := ih hm_pos ε' V' hε' hV'
      let r : ℝ := V ^ ((1 : ℝ) / (n + 2 : ℕ)) + 1
      let B1 : ℝ := Real.sqrt (n + 2 : ℕ) * r
      have hB1_pos : 0 < B1 := by positivity
      let R : ℝ := Real.sqrt (n + 2 : ℕ) * max B1 R'
      have hR_pos : 0 < R := by positivity
      refine ⟨R, hR_pos, fun P hPdet hPle hPmin => ?_⟩
      -- Step 1: Minkowski gives short nonzero vector, then pick shortest z₁
      obtain ⟨z₀, hz₀_ne, hz₀_le⟩ := minkowski_short_vec (n + 2) hd_pos V hV P hPdet hPle
      obtain ⟨z₁, hz₁_ne, hz₁_le_z₀, hz₁_min⟩ := exists_shortest_lattice_vec (n + 2) P hPdet z₀ hz₀_ne
      let v₁ : Fin (n + 2) → ℝ := P *ᵥ (fun j => (z₁ j : ℝ))
      have hv₁_ge : ε ≤ eucNorm v₁ := hPmin z₁ hz₁_ne
      have hv₁_pos : 0 < eucNorm v₁ := lt_of_lt_of_le hε hv₁_ge
      have hv₁_le : eucNorm v₁ ≤ B1 := hz₁_le_z₀.trans hz₀_le
      -- Step 2: z₁ is primitive
      have hz₁_prim : IsPrimitive z₁ := by
        refine ⟨hz₁_ne, fun k hk => ?_⟩
        by_contra hkne
        have hk_ne : k ≠ 0 := by
          intro hk0; subst hk0
          apply hz₁_ne; ext i; exact zero_dvd_iff.mp (hk i)
        have hk_ge2 : (2 : ℤ) ≤ |k| := by
          have habs_pos : 0 < |k| := abs_pos.mpr hk_ne
          omega
        choose q hq using hk
        have hq_ne : q ≠ 0 := by
          intro hq0; apply hz₁_ne; ext i
          have hqi : q i = 0 := congr_fun hq0 i
          simp [hq i, hqi]
        have hvq : P *ᵥ (fun j => (z₁ j : ℝ)) = (k : ℝ) • (P *ᵥ (fun j => (q j : ℝ))) := by
          have h1 : (fun j => (z₁ j : ℝ)) = (k : ℝ) • (fun j => (q j : ℝ)) := by
            ext j; simp [hq j]
          rw [h1, Matrix.mulVec_smul]
        have hnorm : eucNorm v₁ = |(k : ℝ)| * eucNorm (P *ᵥ (fun j => (q j : ℝ))) := by
          change eucNorm (P *ᵥ (fun j => (z₁ j : ℝ))) = _
          rw [hvq, eucNorm_smul]
        have hq_ge : eucNorm v₁ ≤ eucNorm (P *ᵥ (fun j => (q j : ℝ))) := hz₁_min q hq_ne
        have hk_real : (2 : ℝ) ≤ |(k : ℝ)| := by exact_mod_cast hk_ge2
        nlinarith
      -- Step 3: Extend z₁ to M₀ ∈ SL(n+2, ℤ)
      obtain ⟨M₀, hM₀_det, hM₀_col⟩ := exists_slZ_first_col z₁ hz₁_prim
      let P₁ : Matrix (Fin (n + 2)) (Fin (n + 2)) ℝ := P * M₀.map (Int.cast : ℤ → ℝ)
      have hP₁_det : P₁.det = P.det := by
        have hmdet : (M₀.map (Int.cast : ℤ → ℝ)).det = 1 := by
          have h := (Int.castRingHom ℝ).map_det M₀
          simpa [RingHom.mapMatrix_apply, hM₀_det] using h.symm
        rw [Matrix.det_mul, hmdet, mul_one]
      have hP₁_col0 : P₁.col 0 = v₁ := by
        ext i
        simp only [P₁, v₁, Matrix.col_apply, Matrix.mul_apply, Matrix.mulVec, dotProduct,
          Matrix.map_apply]
        congr 1; ext j; rw [hM₀_col j]
      have hP₁_min : ∀ z : Fin (n + 2) → ℤ, z ≠ 0 →
          eucNorm v₁ ≤ eucNorm (P₁ *ᵥ (fun j => (z j : ℝ))) := by
        intro z hz
        have h1 : P₁ *ᵥ (fun j => (z j : ℝ)) = P *ᵥ (fun j => ((M₀ *ᵥ z) j : ℝ)) := by
          change (P * M₀.map (Int.cast : ℤ → ℝ)) *ᵥ (fun j => (z j : ℝ)) = _
          rw [← Matrix.mulVec_mulVec]
          congr 1; ext i; simp [Matrix.mulVec, dotProduct]
        rw [h1]
        apply hz₁_min (M₀ *ᵥ z)
        intro h0
        have hinv : M₀.adjugate * M₀ = 1 := by rw [Matrix.adjugate_mul, hM₀_det, one_smul]
        have := congr_arg (M₀.adjugate *ᵥ ·) h0
        rw [Matrix.mulVec_mulVec, hinv, Matrix.one_mulVec, Matrix.mulVec_zero] at this
        exact hz this
      -- Step 4: Householder matrix Q mapping u = v₁ / ‖v₁‖ to e₀
      let u : Fin (n + 2) → ℝ := (eucNorm v₁)⁻¹ • v₁
      have hu_sq : eucNormSq u = 1 := by
        rw [eucNormSq_smul, ← eucNorm_sq v₁, inv_pow, inv_mul_cancel₀ (pow_ne_zero 2 (ne_of_gt hv₁_pos))]
      let Q : Matrix (Fin (n + 2)) (Fin (n + 2)) ℝ := householder hd_pos u
      let A : Matrix (Fin (n + 2)) (Fin (n + 2)) ℝ := Q * P₁
      have hA_col0 : A.col 0 = eucNorm v₁ • Pi.single (0 : Fin (n + 2)) 1 := by
        have h1 : A.col 0 = Q *ᵥ (P₁.col 0) := by
          ext i; simp [A, Matrix.col_apply, Matrix.mul_apply, Matrix.mulVec, dotProduct]
        rw [h1, hP₁_col0]
        have hv₁_u : v₁ = eucNorm v₁ • u := by
          simp [u, smul_smul, mul_inv_cancel₀ (ne_of_gt hv₁_pos)]
        calc Q *ᵥ v₁ = Q *ᵥ (eucNorm v₁ • u) := by conv_lhs => rw [hv₁_u]
          _ = eucNorm v₁ • (Q *ᵥ u) := Matrix.mulVec_smul _ _ _
          _ = eucNorm v₁ • Pi.single (0 : Fin (n + 2)) 1 := by
              congr 1; exact householder_mulVec_self hd_pos u hu_sq
      have hA_00 : A 0 0 = eucNorm v₁ := by
        have := congr_fun hA_col0 0; simpa [Matrix.col_apply] using this
      have hA_succ0 : ∀ i : Fin (n + 1), A i.succ 0 = 0 := by
        intro i
        have := congr_fun hA_col0 i.succ
        simpa [Matrix.col_apply, Pi.single_apply] using this
      -- Extract lower-right block P'
      let P' : Matrix (Fin (n + 1)) (Fin (n + 1)) ℝ := Matrix.of fun i j => A i.succ j.succ
      have hAdet : A.det = eucNorm v₁ * P'.det := by
        rw [Matrix.det_succ_column_zero, Fin.sum_univ_succ]
        have hrest : ∑ i : Fin (n + 1), (-1 : ℝ) ^ (i.succ : ℕ) * A i.succ 0 *
            (A.submatrix i.succ.succAbove Fin.succ).det = 0 := by
          apply Finset.sum_eq_zero; intro i _; rw [hA_succ0 i]; ring
        rw [hrest, add_zero, Fin.val_zero, pow_zero, one_mul, hA_00]
        rfl
      have hA_abs_det : |A.det| = |P.det| := by
        rw [Matrix.det_mul, abs_mul, householder_abs_det hd_pos u, one_mul, hP₁_det]
      have hP'_det : P'.det ≠ 0 := by
        intro h0; rw [h0, mul_zero] at hAdet
        have := hA_abs_det; rw [hAdet, abs_zero] at this
        exact hPdet (abs_eq_zero.mp this.symm)
      have hP'_le : |P'.det| ≤ V' := by
        have h1 : |P.det| = eucNorm v₁ * |P'.det| := by
          rw [← hA_abs_det, hAdet, abs_mul, abs_of_pos hv₁_pos]
        rw [le_div_iff₀ hε]
        calc |P'.det| * ε ≤ |P'.det| * eucNorm v₁ :=
              mul_le_mul_of_nonneg_left hv₁_ge (abs_nonneg _)
          _ = |P.det| := by linarith
          _ ≤ V := hPle
      -- Step 5: Shortest vector bound for P'
      have hP'_min : ∀ z' : Fin (n + 1) → ℤ, z' ≠ 0 →
          ε' ≤ Real.sqrt (∑ i : Fin (n + 1), ((P' *ᵥ (fun j => (z' j : ℝ))) i) ^ 2) := by
        intro z' hz'
        let t : ℝ := ∑ j : Fin (n + 1), A 0 j.succ * (z' j : ℝ)
        let k : ℤ := round (-t / eucNorm v₁)
        have hk_bound : |(k : ℝ) * eucNorm v₁ + t| ≤ eucNorm v₁ / 2 := by
          have h1 : |(k : ℝ) - (-t / eucNorm v₁)| ≤ 1 / 2 := by
            rw [abs_sub_comm]; exact abs_sub_round _
          have h2 : (k : ℝ) * eucNorm v₁ + t = ((k : ℝ) - (-t / eucNorm v₁)) * eucNorm v₁ := by
            field_simp [ne_of_gt hv₁_pos]; ring
          rw [h2, abs_mul, abs_of_pos hv₁_pos]
          nlinarith
        let z : Fin (n + 2) → ℤ := Fin.cons k z'
        have hz_ne : z ≠ 0 := by
          intro h0; apply hz'; ext j
          have := congr_fun h0 j.succ; simpa [z] using this
        have hAz_0 : (A *ᵥ (fun j => (z j : ℝ))) 0 = (k : ℝ) * eucNorm v₁ + t := by
          simp only [Matrix.mulVec, dotProduct, Fin.sum_univ_succ, z, Fin.cons_zero, Fin.cons_succ,
            hA_00, t]
          ring
        have hAz_succ : ∀ i : Fin (n + 1),
            (A *ᵥ (fun j => (z j : ℝ))) i.succ = (P' *ᵥ (fun j => (z' j : ℝ))) i := by
          intro i
          simp only [Matrix.mulVec, dotProduct, Fin.sum_univ_succ, z, Fin.cons_zero, Fin.cons_succ,
            hA_succ0 i, zero_mul, zero_add, P', Matrix.of_apply]
        have hsq_Az : eucNormSq (A *ᵥ (fun j => (z j : ℝ))) =
            ((k : ℝ) * eucNorm v₁ + t) ^ 2 +
            eucNormSq (P' *ᵥ (fun j => (z' j : ℝ))) := by
          simp only [eucNormSq, Fin.sum_univ_succ, hAz_0, hAz_succ]
        have hsq_eq : eucNormSq (A *ᵥ (fun j => (z j : ℝ))) =
            eucNormSq (P₁ *ᵥ (fun j => (z j : ℝ))) := by
          simp only [A, ← Matrix.mulVec_mulVec]
          exact householder_eucNormSq hd_pos u _
        have hv₁_le_z : eucNorm v₁ ≤ eucNorm (P₁ *ᵥ (fun j => (z j : ℝ))) := hP₁_min z hz_ne
        have hsq_ge : (eucNorm v₁) ^ 2 ≤ eucNormSq (P₁ *ᵥ (fun j => (z j : ℝ))) := by
          rw [← eucNorm_sq]; exact pow_le_pow_left₀ (le_of_lt hv₁_pos) hv₁_le_z 2
        have hsq_k : ((k : ℝ) * eucNorm v₁ + t) ^ 2 ≤ (eucNorm v₁) ^ 2 / 4 := by
          nlinarith [sq_abs ((k : ℝ) * eucNorm v₁ + t), abs_nonneg ((k : ℝ) * eucNorm v₁ + t),
            hk_bound]
        have hsq_P' : (3 / 4 : ℝ) * (eucNorm v₁) ^ 2 ≤ eucNormSq (P' *ᵥ (fun j => (z' j : ℝ))) := by
          linarith
        have hε'_sq : ε' ^ 2 ≤ eucNormSq (P' *ᵥ (fun j => (z' j : ℝ))) := by
          have h1 : ε' ^ 2 = (3 / 4 : ℝ) * ε ^ 2 := by
            simp only [ε', mul_pow, div_pow, Real.sq_sqrt (by norm_num : (0 : ℝ) ≤ 3)]; ring
          rw [h1]
          have h2 : ε ^ 2 ≤ (eucNorm v₁) ^ 2 := pow_le_pow_left₀ (le_of_lt hε) hv₁_ge 2
          linarith
        exact Real.le_sqrt_of_sq_le hε'_sq
      -- Step 6: Apply IH to P'
      obtain ⟨M', hM'_det, hM'_bound⟩ := hIH P' hP'_det hP'_le hP'_min
      -- Embed M' into M₁ = blockDiag(1, M')
      let M₁ : Matrix (Fin (n + 2)) (Fin (n + 2)) ℤ := Matrix.of fun i j =>
        Fin.cases (Fin.cases 1 (fun _ => 0) j)
          (fun i' => Fin.cases 0 (fun j' => M' i' j') j) i
      have hM₁_det : M₁.det = 1 := by
        rw [Matrix.det_succ_column_zero, Fin.sum_univ_succ]
        have hrestZ : ∑ i : Fin (n + 1), (-1 : ℤ) ^ (i.succ : ℕ) * M₁ i.succ 0 *
            (M₁.submatrix i.succ.succAbove Fin.succ).det = 0 := by
          apply Finset.sum_eq_zero; intro i _; simp [M₁]
        rw [hrestZ, add_zero, Fin.val_zero, pow_zero, one_mul]
        have h00 : M₁ 0 0 = 1 := rfl
        have hsub : M₁.submatrix (0 : Fin (n + 2)).succAbove Fin.succ = M' := by
          ext i j; simp [M₁, Matrix.submatrix_apply, Fin.succAbove_zero]
        rw [h00, one_mul, hsub, hM'_det]
      -- Step 7: Reduce top row of A₁ = A * M₁
      let A₁ : Matrix (Fin (n + 2)) (Fin (n + 2)) ℝ := A * M₁.map (Int.cast : ℤ → ℝ)
      let krow : Fin (n + 1) → ℤ := fun j => round (A₁ 0 j.succ / eucNorm v₁)
      let M₂ : Matrix (Fin (n + 2)) (Fin (n + 2)) ℤ := Matrix.of fun i j =>
        if i = j then 1
        else Fin.cases (Fin.cases 0 (fun j' => -krow j') j) (fun _ => 0) i
      have hM₂_det : M₂.det = 1 := by
        have htri : M₂.BlockTriangular id := by
          intro i j hij
          have hne : i ≠ j := ne_of_gt hij
          have hi0 : i ≠ 0 := fun h0 => by subst h0; exact absurd hij (not_lt_of_ge (Fin.zero_le j))
          obtain ⟨i', rfl⟩ := Fin.exists_succ_eq.mpr hi0
          simp [M₂, hne]
        rw [Matrix.det_of_isUpperTriangular htri]
        apply Finset.prod_eq_one; intro i _; simp [M₂]
      let M : Matrix (Fin (n + 2)) (Fin (n + 2)) ℤ := M₀ * M₁ * M₂
      have hM_det : M.det = 1 := by
        simp [M, Matrix.det_mul, hM₀_det, hM₁_det, hM₂_det]
      -- Step 8: Bound entries of A₂ = Q * (P * M) = A₁ * M₂
      let A₂ : Matrix (Fin (n + 2)) (Fin (n + 2)) ℝ := A₁ * M₂.map (Int.cast : ℤ → ℝ)
      have hA₂_eq : A₂ = Q * (P * M.map (Int.cast : ℤ → ℝ)) := by
        have hmap : M.map (Int.cast : ℤ → ℝ) =
            M₀.map (Int.cast : ℤ → ℝ) * M₁.map (Int.cast : ℤ → ℝ) * M₂.map (Int.cast : ℤ → ℝ) := by
          change M.map (Int.castRingHom ℝ) = _
          simp only [M, Matrix.map_mul]; rfl
        simp only [A₂, A₁, A, P₁, hmap, Matrix.mul_assoc]
      have hA₁_00 : A₁ 0 0 = eucNorm v₁ := by
        simp only [A₁, Matrix.mul_apply, Matrix.map_apply]
        rw [Fin.sum_univ_succ]
        have h0 : M₁ 0 0 = 1 := rfl
        have hs : ∀ i : Fin (n + 1), M₁ i.succ 0 = 0 := fun _ => rfl
        simp [h0, hs, hA_00]
      have hA₁_succ0 : ∀ i : Fin (n + 1), A₁ i.succ 0 = 0 := by
        intro i
        simp only [A₁, Matrix.mul_apply, Matrix.map_apply]
        rw [Fin.sum_univ_succ]
        have h0 : M₁ 0 0 = 1 := rfl
        have hs : ∀ k : Fin (n + 1), M₁ k.succ 0 = 0 := fun _ => rfl
        simp [h0, hs, hA_succ0 i]
      have hA₁_sub : ∀ i j : Fin (n + 1),
          A₁ i.succ j.succ = (P' * M'.map (Int.cast : ℤ → ℝ)) i j := by
        intro i j
        simp only [A₁, Matrix.mul_apply, Matrix.map_apply]
        rw [Fin.sum_univ_succ]
        have h0 : M₁ 0 j.succ = 0 := rfl
        have hs : ∀ k : Fin (n + 1), M₁ k.succ j.succ = M' k j := fun _ => rfl
        simp [h0, hs, P', Matrix.mul_apply]
      have hA₂_entry_bound : ∀ i j : Fin (n + 2), |A₂ i j| ≤ max B1 R' := by
        intro i j
        refine Fin.cases ?_ (fun j' => ?_) j
        · -- Column 0 of A₂
          have hM₂_col0 : ∀ l : Fin (n + 2), M₂ l 0 = if l = 0 then 1 else 0 := fun l => by
            refine Fin.cases (by simp [M₂]) (fun l' => by simp [M₂]) l
          have hA₂_i0 : A₂ i 0 = A₁ i 0 := by
            simp only [A₂, Matrix.mul_apply, Matrix.map_apply, hM₂_col0]
            simp
          rw [hA₂_i0]
          refine Fin.cases ?_ (fun i' => ?_) i
          · rw [hA₁_00, abs_of_pos hv₁_pos]; exact hv₁_le.trans (le_max_left _ _)
          · rw [hA₁_succ0 i', abs_zero]; exact le_trans (le_of_lt hB1_pos) (le_max_left _ _)
        · -- Column j'.succ of A₂
          have hM₂_colj : ∀ l : Fin (n + 2), M₂ l j'.succ =
              if l = 0 then -krow j' else if l = j'.succ then 1 else 0 := fun l => by
            refine Fin.cases (by simp [M₂, (Fin.succ_ne_zero j').symm]) (fun l' => ?_) l
            by_cases hlj : l'.succ = j'.succ
            · simp [M₂, hlj]
            · simp [M₂, hlj]
          have hA₂_ij : A₂ i j'.succ = A₁ i 0 * (-krow j' : ℤ) + A₁ i j'.succ := by
            simp only [A₂, Matrix.mul_apply, Matrix.map_apply, hM₂_colj]
            rw [Fin.sum_univ_succ]
            simp only [↓reduceIte, Int.cast_neg, Fin.succ_ne_zero, Fin.succ_inj]
            congr 1
            simp
          rw [hA₂_ij]
          refine Fin.cases ?_ (fun i' => ?_) i
          · rw [hA₁_00]
            have h1 : |(A₁ 0 j'.succ / eucNorm v₁) - (krow j' : ℝ)| ≤ 1 / 2 := by
              exact abs_sub_round _
            have h2 : eucNorm v₁ * (-(krow j' : ℝ)) + A₁ 0 j'.succ =
                ((A₁ 0 j'.succ / eucNorm v₁) - (krow j' : ℝ)) * eucNorm v₁ := by
              field_simp [ne_of_gt hv₁_pos]; ring
            simp only [Int.cast_neg]
            rw [h2, abs_mul, abs_of_pos hv₁_pos]
            have h3 : |(A₁ 0 j'.succ / eucNorm v₁) - (krow j' : ℝ)| * eucNorm v₁ ≤ eucNorm v₁ := by
              nlinarith
            exact (h3.trans hv₁_le).trans (le_max_left _ _)
          · rw [hA₁_succ0 i', zero_mul, zero_add, hA₁_sub i' j']
            exact (hM'_bound i' j').trans (le_max_right _ _)
      refine ⟨M, hM_det, fun i j => ?_⟩
      -- Convert bound on A₂ = Q * (P * M) back to P * M via orthogonality of Q
      have hcol_norm : eucNorm ((P * M.map (Int.cast : ℤ → ℝ)).col j) = eucNorm (A₂.col j) := by
        have hcol_eq : A₂.col j = Q *ᵥ ((P * M.map (Int.cast : ℤ → ℝ)).col j) := by
          rw [hA₂_eq]; ext r; simp [Matrix.col_apply, Matrix.mul_apply, Matrix.mulVec, dotProduct]
        rw [eucNorm, eucNorm, hcol_eq, householder_eucNormSq hd_pos u]
      have hA₂_col_le : eucNorm (A₂.col j) ≤ R := by
        have hsq : eucNormSq (A₂.col j) ≤ ((n + 2 : ℕ) : ℝ) * (max B1 R') ^ 2 := by
          calc eucNormSq (A₂.col j) = ∑ r : Fin (n + 2), (A₂ r j) ^ 2 := rfl
            _ ≤ ∑ _r : Fin (n + 2), (max B1 R') ^ 2 := by
              apply Finset.sum_le_sum; intro r _
              have hr := hA₂_entry_bound r j
              nlinarith [sq_abs (A₂ r j), abs_nonneg (A₂ r j)]
            _ = ((n + 2 : ℕ) : ℝ) * (max B1 R') ^ 2 := by simp
        calc eucNorm (A₂.col j) = Real.sqrt (eucNormSq (A₂.col j)) := rfl
          _ ≤ Real.sqrt (((n + 2 : ℕ) : ℝ) * (max B1 R') ^ 2) := Real.sqrt_le_sqrt hsq
          _ = R := by
            rw [Real.sqrt_mul (Nat.cast_nonneg (n + 2)),
              Real.sqrt_sq (le_trans (le_of_lt hB1_pos) (le_max_left _ _))]
      exact (abs_le_eucNorm ((P * M.map (Int.cast : ℤ → ℝ)).col j) i).trans
        (hcol_norm ▸ hA₂_col_le)

end PC674.Part2

end Part2_Section

section Part4_Section

open MeasureTheory Filter Topology
open scoped ENNReal commutatorElement

namespace PC674.Part4

abbrev SL4 := Matrix.SpecialLinearGroup (Fin 4) ℝ

/-! ### 1. Algebraic Matrix Identities in `SL4` -/

private def U03 (x : ℝ) : SL4 :=
  Matrix.SpecialLinearGroup.transvection (by decide : (0 : Fin 4) ≠ 3) x

private def L30 (c : ℝ) : SL4 :=
  Matrix.SpecialLinearGroup.transvection (by decide : (3 : Fin 4) ≠ 0) c

private noncomputable def diagD (s : ℝ) (hs : s ≠ 0) : SL4 :=
  Matrix.SpecialLinearGroup.diag2n (by decide : (0 : Fin 4) ≠ 3) s hs

private def wt : Fin 4 → ℤ := ![1, 0, 0, -1]

private lemma continuous_transvection {i j : Fin 4} (hij : i ≠ j) :
    Continuous (fun t : ℝ => Matrix.SpecialLinearGroup.transvection hij t) := by
  refine Continuous.subtype_mk ?_ _
  refine continuous_pi fun r => continuous_pi fun c => ?_
  have heq : (fun t : ℝ => ((Matrix.SpecialLinearGroup.transvection hij t : Matrix (Fin 4) (Fin 4) ℝ) r c)) =
      fun t => (1 : Matrix (Fin 4) (Fin 4) ℝ) r c + (if i = r ∧ j = c then t else 0) := by
    ext t
    simp [Matrix.SpecialLinearGroup.transvection_coe, Matrix.single_apply]
  change Continuous (fun t : ℝ =>
    ((Matrix.SpecialLinearGroup.transvection hij t : Matrix (Fin 4) (Fin 4) ℝ) r c))
  rw [heq]
  split_ifs
  · exact continuous_const.add continuous_id
  · exact continuous_const

private lemma transvection_zero {i j : Fin 4} (hij : i ≠ j) :
    Matrix.SpecialLinearGroup.transvection hij (0 : ℝ) = 1 := by
  apply Subtype.ext
  ext r c
  simp

private lemma mautner_sl2_identity {s c : ℝ} (hs : s ≠ 0) (hc : c ≠ 0) :
    U03 ((s - 1) / c) * L30 c * U03 ((s⁻¹ - 1) / c) = diagD s hs * L30 (s * c) := by
  apply Subtype.ext
  change (U03 ((s - 1) / c)).1 * (L30 c).1 * (U03 ((s⁻¹ - 1) / c)).1 =
    (diagD s hs).1 * (L30 (s * c)).1
  simp only [U03, L30, diagD, Matrix.SpecialLinearGroup.transvection_coe,
    Matrix.SpecialLinearGroup.diag2n_coe]
  ext r k
  fin_cases r <;> fin_cases k <;>
    simp [Matrix.mul_apply, Matrix.add_apply, Matrix.one_apply, Matrix.diagonal_apply,
      Matrix.single_apply, Fin.sum_univ_four] <;>
    field_simp <;> ring

private lemma diagD_val_apply (s : ℝ) (hs : s ≠ 0) (r k : Fin 4) :
    (diagD s hs).1 r k = if r = k then s ^ (wt r) else 0 := by
  simp only [diagD, Matrix.SpecialLinearGroup.diag2n_coe, Matrix.diagonal_apply]
  fin_cases r <;> fin_cases k <;> simp [wt]

private lemma diagD_inv {s : ℝ} (hs : s ≠ 0) :
    (diagD s hs)⁻¹ = diagD s⁻¹ (inv_ne_zero hs) := by
  apply inv_eq_of_mul_eq_one_right
  apply Subtype.ext
  change (diagD s hs).1 * (diagD s⁻¹ (inv_ne_zero hs)).1 = (1 : Matrix (Fin 4) (Fin 4) ℝ)
  ext r k
  simp only [Matrix.mul_apply, diagD_val_apply, Fin.sum_univ_four, Matrix.one_apply]
  fin_cases r <;> fin_cases k <;> simp [wt, mul_inv_cancel₀ hs, inv_mul_cancel₀ hs]

private lemma diagD_conj_transvection {i j : Fin 4} (hij : i ≠ j) {s : ℝ} (hs : s ≠ 0) (t : ℝ) :
    diagD s hs * Matrix.SpecialLinearGroup.transvection hij t * (diagD s hs)⁻¹ =
      Matrix.SpecialLinearGroup.transvection hij (s ^ (wt i - wt j) * t) := by
  rw [diagD_inv hs]
  apply Subtype.ext
  change (diagD s hs).1 * (Matrix.SpecialLinearGroup.transvection hij t).1 *
      (diagD s⁻¹ (inv_ne_zero hs)).1 =
    (Matrix.SpecialLinearGroup.transvection hij (s ^ (wt i - wt j) * t)).1
  have hDinv : (diagD s hs).1 * (diagD s⁻¹ (inv_ne_zero hs)).1 = 1 := by
    have h := congr_arg Subtype.val (mul_inv_cancel (diagD s hs))
    simpa [diagD_inv hs] using h
  rw [Matrix.SpecialLinearGroup.transvection_coe, Matrix.SpecialLinearGroup.transvection_coe,
    mul_add, add_mul, Matrix.mul_one, hDinv]
  congr 1
  ext r k
  simp only [Matrix.mul_apply, diagD_val_apply, Matrix.single_apply]
  rw [Finset.sum_eq_single j]
  · rw [Finset.sum_eq_single i]
    · by_cases hr : r = i <;> by_cases hk : j = k
      · subst hr; subst hk
        simp only [↓reduceIte, true_and]
        rw [inv_zpow, zpow_sub₀ hs]
        ring
      · simp [hr, hk]
      · simp [hr, hk, Ne.symm hr]
      · simp [hr, hk, Ne.symm hr]
    · intro b _ hbi
      simp [Ne.symm hbi]
    · intro hi; exact absurd (Finset.mem_univ i) hi
  · intro b _ hbj
    simp [Ne.symm hbj]
  · intro hj; exact absurd (Finset.mem_univ j) hj

private lemma transvection_eq_commutator' {i j k : Fin 4} (hik : i ≠ k) (hkj : k ≠ j) (hij : i ≠ j)
    (c : ℝ) :
    Matrix.SpecialLinearGroup.transvection hij c =
      ⁅Matrix.SpecialLinearGroup.transvection hik c,
        Matrix.SpecialLinearGroup.transvection hkj 1⁆ := by
  rw [commutatorElement_def, Matrix.SpecialLinearGroup.transvection_inv,
    Matrix.SpecialLinearGroup.transvection_inv]
  apply Subtype.ext
  have hki : k ≠ i := hik.symm
  have hjk : j ≠ k := hkj.symm
  have hji : j ≠ i := hij.symm
  change (Matrix.SpecialLinearGroup.transvection hij c).1 =
    (Matrix.SpecialLinearGroup.transvection hik c).1 *
    (Matrix.SpecialLinearGroup.transvection hkj 1).1 *
    (Matrix.SpecialLinearGroup.transvection hik (-c)).1 *
    (Matrix.SpecialLinearGroup.transvection hkj (-1)).1
  simp only [Matrix.SpecialLinearGroup.transvection_coe,
    mul_add, add_mul, Matrix.one_mul, Matrix.mul_one,
    Matrix.single_mul_single_same,
    Matrix.single_mul_single_of_ne _ _ _ _ hki,
    Matrix.single_mul_single_of_ne _ _ _ _ hjk,
    Matrix.single_mul_single_of_ne _ _ _ _ hji,
    add_zero]
  ext r s
  simp only [Matrix.add_apply, Matrix.one_apply, Matrix.single_apply]
  split_ifs <;> ring

/-! ### 2. Strong Continuity of Continuous Measure-Preserving Actions on `L²` -/

lemma continuous_compMeasurePreserving
    {G : Type*} [TopologicalSpace G]
    {X : Type*} [TopologicalSpace X] [CompactSpace X] [T2Space X] [SecondCountableTopology X]
    [MeasurableSpace X] [BorelSpace X] (ρ : Measure X) [IsFiniteMeasure ρ]
    (act : G → X → X)
    (hact_cont : Continuous (fun p : G × X => act p.1 p.2))
    (hact_mp : ∀ g : G, MeasurePreserving (act g) ρ ρ)
    (f : Lp ℝ 2 ρ) :
    Continuous (fun g => Lp.compMeasurePreserving (act g) (hact_mp g) f) := by
  rw [continuous_iff_continuousAt]
  intro g₀
  rw [ContinuousAt, Metric.tendsto_nhds]
  intro ε hε
  have : ρ.Regular := Measure.Regular.of_sigmaCompactSpace_of_isLocallyFiniteMeasure ρ
  have hε3 : (0 : ℝ) < ε / 3 := by linarith
  have hε3_ne : ENNReal.ofReal (ε / 3) ≠ 0 := (ENNReal.ofReal_pos.mpr hε3).ne'
  obtain ⟨ψ, -, hψ_dist, hψ_cont, hψ_mem⟩ :=
    (Lp.memLp f).exists_hasCompactSupport_eLpNorm_sub_le (by norm_num : (2 : ℝ≥0∞) ≠ ⊤) hε3_ne
  set ψLp : Lp ℝ 2 ρ := hψ_mem.toLp ψ
  have hfψ_norm : ‖f - ψLp‖ ≤ ε / 3 := by
    have hsub : ((f - ψLp : Lp ℝ 2 ρ) : X → ℝ) =ᵐ[ρ] ((f : X → ℝ) - ψ) := by
      filter_upwards [Lp.coeFn_sub f ψLp, hψ_mem.coeFn_toLp] with x hx1 hx2
      change ((f - ψLp : Lp ℝ 2 ρ) : X → ℝ) x = (f : X → ℝ) x - ψ x
      rw [hx1]
      simpa [Pi.sub_apply, ψLp] using hx2
    rw [Lp.norm_def, eLpNorm_congr_ae hsub]
    calc (eLpNorm ((f : X → ℝ) - ψ) 2 ρ).toReal
        ≤ (ENNReal.ofReal (ε / 3)).toReal :=
          ENNReal.toReal_mono ENNReal.ofReal_ne_top hψ_dist
      _ = ε / 3 := ENNReal.toReal_ofReal hε3.le
  set M : ℝ := (ρ Set.univ).toReal ^ (1 / 2 : ℝ) + 1
  have hM_pos : 0 < M := by positivity
  set δ : ℝ := ε / (3 * M)
  have hδ_pos : 0 < δ := by positivity
  let U : Set (G × X) := {p | |ψ (act p.1 p.2) - ψ (act g₀ p.2)| < δ}
  have hU_open : IsOpen U := by
    refine isOpen_lt ?_ continuous_const
    exact ((hψ_cont.comp hact_cont).sub
      (hψ_cont.comp (hact_cont.comp (continuous_const.prodMk continuous_snd)))).abs
  have hU_sub : ({g₀} : Set G) ×ˢ (Set.univ : Set X) ⊆ U := by
    rintro ⟨g, x⟩ ⟨hg, -⟩
    simp only [Set.mem_singleton_iff] at hg
    subst hg
    simpa [U] using hδ_pos
  obtain ⟨V, W, hV_open, -, hg₀V, hW_univ, hVW⟩ :=
    generalized_tube_lemma isCompact_singleton isCompact_univ hU_open hU_sub
  refine Filter.mem_of_superset (hV_open.mem_nhds (hg₀V rfl)) ?_
  intro g hgV
  let Tg : Lp ℝ 2 ρ →+ Lp ℝ 2 ρ := Lp.compMeasurePreserving (act g) (hact_mp g)
  let T0 : Lp ℝ 2 ρ →+ Lp ℝ 2 ρ := Lp.compMeasurePreserving (act g₀) (hact_mp g₀)
  have h1 : ‖Tg f - Tg ψLp‖ ≤ ε / 3 := by
    rw [← map_sub, Lp.norm_compMeasurePreserving]
    exact hfψ_norm
  have h3 : ‖T0 ψLp - T0 f‖ ≤ ε / 3 := by
    rw [← map_sub, Lp.norm_compMeasurePreserving, norm_sub_rev]
    exact hfψ_norm
  have h2 : ‖Tg ψLp - T0 ψLp‖ < ε / 3 := by
    have hdiff_ae : ((Tg ψLp - T0 ψLp : Lp ℝ 2 ρ) : X → ℝ) =ᵐ[ρ]
        fun x => ψ (act g x) - ψ (act g₀ x) := by
      have ha1 : (Tg ψLp : X → ℝ) =ᵐ[ρ] fun x => ψ (act g x) :=
        (Lp.coeFn_compMeasurePreserving ψLp (hact_mp g)).trans
          ((hact_mp g).quasiMeasurePreserving.ae_eq_comp hψ_mem.coeFn_toLp)
      have ha2 : (T0 ψLp : X → ℝ) =ᵐ[ρ] fun x => ψ (act g₀ x) :=
        (Lp.coeFn_compMeasurePreserving ψLp (hact_mp g₀)).trans
          ((hact_mp g₀).quasiMeasurePreserving.ae_eq_comp hψ_mem.coeFn_toLp)
      filter_upwards [Lp.coeFn_sub (Tg ψLp) (T0 ψLp), ha1, ha2] with x hx hx1 hx2
      simp only [Pi.sub_apply, hx, hx1, hx2]
    have hbound : ∀ᵐ x ∂ρ, ‖((Tg ψLp - T0 ψLp : Lp ℝ 2 ρ) : X → ℝ) x‖ ≤ δ := by
      filter_upwards [hdiff_ae] with x hx
      rw [hx, Real.norm_eq_abs]
      have hgx : (g, x) ∈ U := hVW ⟨hgV, hW_univ (Set.mem_univ x)⟩
      exact le_of_lt hgx
    have help : eLpNorm ((Tg ψLp - T0 ψLp : Lp ℝ 2 ρ) : X → ℝ) 2 ρ ≤
        ρ Set.univ ^ (2 : ℝ≥0∞).toReal⁻¹ * ENNReal.ofReal δ :=
      eLpNorm_le_of_ae_bound (Lp.aestronglyMeasurable _) hbound
    have hrhs_ne_top : ρ Set.univ ^ (2 : ℝ≥0∞).toReal⁻¹ * ENNReal.ofReal δ ≠ ⊤ :=
      ENNReal.mul_ne_top (ENNReal.rpow_ne_top_of_nonneg (by norm_num) (measure_ne_top ρ _))
        ENNReal.ofReal_ne_top
    rw [Lp.norm_def]
    calc (eLpNorm ((Tg ψLp - T0 ψLp : Lp ℝ 2 ρ) : X → ℝ) 2 ρ).toReal
        ≤ (ρ Set.univ ^ (2 : ℝ≥0∞).toReal⁻¹ * ENNReal.ofReal δ).toReal :=
          ENNReal.toReal_mono hrhs_ne_top help
      _ = (ρ Set.univ).toReal ^ (1 / 2 : ℝ) * δ := by
          rw [ENNReal.toReal_mul, ← ENNReal.toReal_rpow, ENNReal.toReal_ofReal hδ_pos.le]
          norm_num
      _ < M * δ := by
          gcongr
          linarith
      _ = ε / 3 := by
          dsimp [δ]
          field_simp [hM_pos.ne']
  have htri : ‖Tg f - T0 f‖ ≤ ‖Tg f - Tg ψLp‖ + ‖Tg ψLp - T0 ψLp‖ + ‖T0 ψLp - T0 f‖ := by
    calc ‖Tg f - T0 f‖
        = ‖(Tg f - Tg ψLp) + ((Tg ψLp - T0 ψLp) + (T0 ψLp - T0 f))‖ := by abel_nf
      _ ≤ ‖Tg f - Tg ψLp‖ + ‖(Tg ψLp - T0 ψLp) + (T0 ψLp - T0 f)‖ := norm_add_le _ _
      _ ≤ ‖Tg f - Tg ψLp‖ + (‖Tg ψLp - T0 ψLp‖ + ‖T0 ψLp - T0 f‖) := by
          gcongr; exact norm_add_le _ _
      _ = _ := by ring
  show dist (Tg f) (T0 f) < ε
  rw [dist_eq_norm]
  linarith

/-! ### 3. Unitary Action and Abstract Mautner Phenomenon for `SL4` -/

private noncomputable def unitRep
    {X : Type*} [MeasurableSpace X] (ρ : Measure X)
    (act : SL4 → X → X)
    (hact_mp : ∀ A : SL4, MeasurePreserving (act A) ρ ρ)
    (A : SL4) : Lp ℝ 2 ρ →+ Lp ℝ 2 ρ :=
  Lp.compMeasurePreserving (act A⁻¹) (hact_mp A⁻¹)

private lemma unitRep_one
    {X : Type*} [MeasurableSpace X] (ρ : Measure X)
    (act : SL4 → X → X) (hact_one : ∀ x, act 1 x = x)
    (hact_mp : ∀ A : SL4, MeasurePreserving (act A) ρ ρ)
    (f : Lp ℝ 2 ρ) :
    unitRep ρ act hact_mp 1 f = f := by
  have h1 : act (1 : SL4)⁻¹ = id := by ext x; rw [inv_one]; exact hact_one x
  dsimp [unitRep]
  simp_rw [h1]
  rw [Lp.compMeasurePreserving_id]
  rfl

private lemma unitRep_mul
    {X : Type*} [MeasurableSpace X] (ρ : Measure X)
    (act : SL4 → X → X) (hact_mul : ∀ A B x, act (A * B) x = act A (act B x))
    (hact_mp : ∀ A : SL4, MeasurePreserving (act A) ρ ρ)
    (A B : SL4) (f : Lp ℝ 2 ρ) :
    unitRep ρ act hact_mp (A * B) f =
      unitRep ρ act hact_mp A (unitRep ρ act hact_mp B f) := by
  have hcomp : act (A * B)⁻¹ = act B⁻¹ ∘ act A⁻¹ := by
    ext x
    rw [mul_inv_rev, hact_mul]
    rfl
  dsimp [unitRep]
  simp_rw [hcomp]
  rw [Lp.compMeasurePreserving_comp (hact_mp B⁻¹) (hact_mp A⁻¹)]
  rfl

private lemma unitRep_inner
    {X : Type*} [MeasurableSpace X] (ρ : Measure X)
    (act : SL4 → X → X) (hact_one : ∀ x, act 1 x = x)
    (hact_mul : ∀ A B x, act (A * B) x = act A (act B x))
    (hact_mp : ∀ A : SL4, MeasurePreserving (act A) ρ ρ)
    (A : SL4) (f g : Lp ℝ 2 ρ) :
    inner ℝ (unitRep ρ act hact_mp A f) (unitRep ρ act hact_mp A g) = inner ℝ f g := by
  rw [L2.inner_def, L2.inner_def]
  have hfg : (fun x => inner ℝ ((unitRep ρ act hact_mp A f : X → ℝ) x)
      ((unitRep ρ act hact_mp A g : X → ℝ) x)) =ᵐ[ρ]
      fun x => inner ℝ ((f : X → ℝ) (act A⁻¹ x)) ((g : X → ℝ) (act A⁻¹ x)) := by
    filter_upwards [Lp.coeFn_compMeasurePreserving f (hact_mp A⁻¹),
      Lp.coeFn_compMeasurePreserving g (hact_mp A⁻¹)] with x hx1 hx2
    simp only [unitRep, hx1, hx2, Function.comp_apply]
  rw [integral_congr_ae hfg]
  let e : X ≃ᵐ X :=
    { toFun := act A⁻¹
      invFun := act A
      left_inv := fun x => by rw [← hact_mul, mul_inv_cancel, hact_one]
      right_inv := fun x => by rw [← hact_mul, inv_mul_cancel, hact_one]
      measurable_toFun := (hact_mp A⁻¹).measurable
      measurable_invFun := (hact_mp A).measurable }
  exact (hact_mp A⁻¹).integral_comp' (f := e) (fun x => inner ℝ ((f : X → ℝ) x) ((g : X → ℝ) x))

private lemma unitRep_eq_self_of_inner_eq_norm_sq
    {X : Type*} [MeasurableSpace X] (ρ : Measure X)
    (act : SL4 → X → X)
    (hact_mp : ∀ A : SL4, MeasurePreserving (act A) ρ ρ)
    (A : SL4) (f : Lp ℝ 2 ρ)
    (h : inner ℝ (unitRep ρ act hact_mp A f) f = ‖f‖ ^ 2) :
    unitRep ρ act hact_mp A f = f := by
  have hnorm : ‖unitRep ρ act hact_mp A f‖ = ‖f‖ :=
    Lp.norm_compMeasurePreserving f (hact_mp A⁻¹)
  have hsq : ‖unitRep ρ act hact_mp A f - f‖ ^ 2 = 0 := by
    rw [norm_sub_sq_real, hnorm, h]
    ring
  exact sub_eq_zero.mp (norm_eq_zero.mp (sq_eq_zero_iff.mp hsq))

/-- Abstract Mautner phenomenon for `SL4`: any `f ∈ L²(X, ρ)` fixed by the 1-parameter
unipotent subgroup `I + t E_{03}` is fixed by all of `SL4`. -/
theorem mautner_invariant_of_transvection_03
    {X : Type*} [TopologicalSpace X] [CompactSpace X] [T2Space X] [SecondCountableTopology X]
    [MeasurableSpace X] [BorelSpace X] (ρ : Measure X) [IsFiniteMeasure ρ]
    (act : SL4 → X → X)
    (hact_one : ∀ x, act 1 x = x)
    (hact_mul : ∀ A B x, act (A * B) x = act A (act B x))
    (hact_cont : Continuous (fun p : SL4 × X => act p.1 p.2))
    (hact_mp : ∀ A : SL4, MeasurePreserving (act A) ρ ρ)
    (hSL4_gen : ∀ H : Subgroup SL4,
      (∀ (i j : Fin 4) (hij : i ≠ j) (c : ℝ),
        Matrix.SpecialLinearGroup.transvection hij c ∈ H) → H = ⊤)
    (f : Lp ℝ 2 ρ)
    (hf_U03 : ∀ t : ℝ, unitRep ρ act hact_mp (U03 t) f = f) :
    ∀ A : SL4, unitRep ρ act hact_mp A f = f := by
  let π := unitRep ρ act hact_mp
  have hπ_one : ∀ g, π 1 g = g := unitRep_one ρ act hact_one hact_mp
  have hπ_mul : ∀ A B g, π (A * B) g = π A (π B g) := unitRep_mul ρ act hact_mul hact_mp
  have hπ_inner : ∀ A g₁ g₂, inner ℝ (π A g₁) (π A g₂) = inner ℝ g₁ g₂ :=
    unitRep_inner ρ act hact_one hact_mul hact_mp
  have hπ_cont : Continuous (fun A : SL4 => π A f) := by
    have hcont_inv : Continuous (fun p : SL4 × X => act p.1⁻¹ p.2) :=
      hact_cont.comp (continuous_fst.inv.prodMk continuous_snd)
    exact continuous_compMeasurePreserving ρ (fun A x => act A⁻¹ x) hcont_inv
      (fun A => hact_mp A⁻¹) f
  have hinner_cont : Continuous (fun A : SL4 => inner ℝ (π A f) f) :=
    hπ_cont.inner continuous_const
  let H : Subgroup SL4 :=
    { carrier := {A | π A f = f}
      one_mem' := hπ_one f
      mul_mem' := fun {A B} hA hB => by
        show π (A * B) f = f
        rw [hπ_mul, hB, hA]
      inv_mem' := fun {A} hA => by
        show π A⁻¹ f = f
        calc π A⁻¹ f = π A⁻¹ (π A f) := by rw [hA]
          _ = π (A⁻¹ * A) f := by rw [← hπ_mul]
          _ = π 1 f := by rw [inv_mul_cancel]
          _ = f := hπ_one f }
  have hU03_mem : ∀ t : ℝ, U03 t ∈ H := hf_U03
  have hcoeff_conj : ∀ {A B C : SL4}, A ∈ H → C ∈ H →
      inner ℝ (π (A * B * C) f) f = inner ℝ (π B f) f := by
    intro A B C hA hC
    have hAinv : π A⁻¹ f = f := H.inv_mem hA
    calc inner ℝ (π (A * B * C) f) f
        = inner ℝ (π A (π B (π C f))) f := by rw [hπ_mul, hπ_mul]
      _ = inner ℝ (π A (π B f)) f := by rw [hC]
      _ = inner ℝ (π A⁻¹ (π A (π B f))) (π A⁻¹ f) := (hπ_inner A⁻¹ _ _).symm
      _ = inner ℝ (π (A⁻¹ * A) (π B f)) f := by rw [← hπ_mul, hAinv]
      _ = inner ℝ (π B f) f := by rw [inv_mul_cancel, hπ_one]
  -- Step A: `diagD s hs ∈ H` for all `s ≠ 0`
  have hdiagD_mem : ∀ (s : ℝ) (hs : s ≠ 0), diagD s hs ∈ H := by
    intro s hs
    have hseq_eq : ∀ n : ℕ,
        inner ℝ (π (diagD s hs * L30 (s * (1 / ((n : ℝ) + 1)))) f) f =
        inner ℝ (π (L30 (1 / ((n : ℝ) + 1))) f) f := by
      intro n
      have hc : (1 / ((n : ℝ) + 1)) ≠ 0 := by positivity
      rw [← mautner_sl2_identity hs hc]
      exact hcoeff_conj (hU03_mem _) (hU03_mem _)
    have hc_tend : Tendsto (fun n : ℕ => (1 : ℝ) / ((n : ℝ) + 1)) atTop (nhds 0) :=
      tendsto_one_div_add_atTop_nhds_zero_nat
    have hL30_cont : Continuous L30 := continuous_transvection _
    have hL30_zero : L30 0 = 1 := transvection_zero _
    have hlhs_tend : Tendsto
        (fun n : ℕ => inner ℝ (π (diagD s hs * L30 (s * (1 / ((n : ℝ) + 1)))) f) f)
        atTop (nhds (inner ℝ (π (diagD s hs) f) f)) := by
      have h1 : Tendsto (fun n : ℕ => diagD s hs * L30 (s * (1 / ((n : ℝ) + 1))))
          atTop (nhds (diagD s hs * L30 (s * 0))) :=
        tendsto_const_nhds.mul (hL30_cont.continuousAt.tendsto.comp (tendsto_const_nhds.mul hc_tend))
      rw [mul_zero, hL30_zero, mul_one] at h1
      exact hinner_cont.continuousAt.tendsto.comp h1
    have hrhs_tend : Tendsto
        (fun n : ℕ => inner ℝ (π (L30 (1 / ((n : ℝ) + 1))) f) f)
        atTop (nhds (inner ℝ (π 1 f) f)) := by
      have h1 : Tendsto (fun n : ℕ => L30 (1 / ((n : ℝ) + 1))) atTop (nhds (L30 0)) :=
        hL30_cont.continuousAt.tendsto.comp hc_tend
      rw [hL30_zero] at h1
      exact hinner_cont.continuousAt.tendsto.comp h1
    have heq : inner ℝ (π (diagD s hs) f) f = inner ℝ (π 1 f) f :=
      tendsto_nhds_unique hlhs_tend (by simpa only [hseq_eq] using hrhs_tend)
    rw [hπ_one, real_inner_self_eq_norm_sq] at heq
    exact unitRep_eq_self_of_inner_eq_norm_sq ρ act hact_mp (diagD s hs) f heq
  -- Step B: All transvections with `wt i ≠ wt j` lie in `H`
  have htrans_ne_wt : ∀ (i j : Fin 4) (hij : i ≠ j), wt i ≠ wt j →
      ∀ t : ℝ, Matrix.SpecialLinearGroup.transvection hij t ∈ H := by
    intro i j hij hwt t
    have hcoeff_s : ∀ (s : ℝ) (hs : s ≠ 0),
        inner ℝ (π (Matrix.SpecialLinearGroup.transvection hij t) f) f =
        inner ℝ (π (Matrix.SpecialLinearGroup.transvection hij (s ^ (wt i - wt j) * t)) f) f := by
      intro s hs
      rw [← diagD_conj_transvection hij hs t]
      exact (hcoeff_conj (hdiagD_mem s hs) (H.inv_mem (hdiagD_mem s hs))).symm
    have hlim : ∃ seq : ℕ → ℝ, (∀ n, seq n ≠ 0) ∧
        Tendsto (fun n => (seq n) ^ (wt i - wt j) * t) atTop (nhds 0) := by
      rcases lt_or_gt_of_ne hwt with hlt | hgt
      · refine ⟨fun n => (2 : ℝ) ^ n, fun n => by positivity, ?_⟩
        set k : ℕ := (wt j - wt i).toNat
        have hk_pos : 0 < k := by omega
        have hk_eq : wt i - wt j = -(k : ℤ) := by omega
        have hrew : ∀ n : ℕ, ((2 : ℝ) ^ n) ^ (wt i - wt j) * t = ((1 / 2 : ℝ) ^ k) ^ n * t := by
          intro n
          rw [hk_eq, zpow_neg, zpow_natCast, ← pow_mul, mul_comm n k, pow_mul, ← inv_pow,
            ← inv_pow]
          norm_num
        simp_rw [hrew]
        have hbase : (0 : ℝ) ≤ (1 / 2 : ℝ) ^ k ∧ (1 / 2 : ℝ) ^ k < 1 :=
          ⟨by positivity, pow_lt_one₀ (by norm_num) (by norm_num) hk_pos.ne'⟩
        simpa using (tendsto_pow_atTop_nhds_zero_of_lt_one hbase.1 hbase.2).mul_const t
      · refine ⟨fun n => (1 / 2 : ℝ) ^ n, fun n => by positivity, ?_⟩
        set k : ℕ := (wt i - wt j).toNat
        have hk_pos : 0 < k := by omega
        have hk_eq : wt i - wt j = (k : ℤ) := by omega
        have hrew : ∀ n : ℕ, ((1 / 2 : ℝ) ^ n) ^ (wt i - wt j) * t =
            ((1 / 2 : ℝ) ^ k) ^ n * t := by
          intro n
          rw [hk_eq, zpow_natCast, ← pow_mul, mul_comm n k, pow_mul]
        simp_rw [hrew]
        have hbase : (0 : ℝ) ≤ (1 / 2 : ℝ) ^ k ∧ (1 / 2 : ℝ) ^ k < 1 :=
          ⟨by positivity, pow_lt_one₀ (by norm_num) (by norm_num) hk_pos.ne'⟩
        simpa using (tendsto_pow_atTop_nhds_zero_of_lt_one hbase.1 hbase.2).mul_const t
    obtain ⟨seq, hseq_ne, hseq_tend⟩ := hlim
    have htend : Tendsto
        (fun n => inner ℝ
          (π (Matrix.SpecialLinearGroup.transvection hij ((seq n) ^ (wt i - wt j) * t)) f) f)
        atTop (nhds (inner ℝ (π 1 f) f)) := by
      have h1 : Tendsto
          (fun n => Matrix.SpecialLinearGroup.transvection hij ((seq n) ^ (wt i - wt j) * t))
          atTop (nhds (Matrix.SpecialLinearGroup.transvection hij 0)) :=
        (continuous_transvection hij).continuousAt.tendsto.comp hseq_tend
      rw [transvection_zero hij] at h1
      exact hinner_cont.continuousAt.tendsto.comp h1
    have hconst : Tendsto
        (fun n => inner ℝ
          (π (Matrix.SpecialLinearGroup.transvection hij ((seq n) ^ (wt i - wt j) * t)) f) f)
        atTop (nhds (inner ℝ (π (Matrix.SpecialLinearGroup.transvection hij t) f) f)) := by
      simp_rw [← hcoeff_s (seq _) (hseq_ne _)]
      exact tendsto_const_nhds
    have heq : inner ℝ (π (Matrix.SpecialLinearGroup.transvection hij t) f) f =
        inner ℝ (π 1 f) f :=
      tendsto_nhds_unique hconst htend
    rw [hπ_one, real_inner_self_eq_norm_sq] at heq
    exact unitRep_eq_self_of_inner_eq_norm_sq ρ act hact_mp _ f heq
  -- Step C & D: All transvections lie in `H`, so `H = ⊤`
  have hH_top : H = ⊤ := by
    apply hSL4_gen H
    intro i j hij c
    by_cases hwt : wt i ≠ wt j
    · exact htrans_ne_wt i j hij hwt c
    · push Not at hwt
      have h12 : (i = 1 ∧ j = 2) ∨ (i = 2 ∧ j = 1) := by
        fin_cases i <;> fin_cases j <;> simp [wt] at hij hwt ⊢
      rcases h12 with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
      · rw [transvection_eq_commutator' (by decide : (1 : Fin 4) ≠ 0)
            (by decide : (0 : Fin 4) ≠ 2) hij c, commutatorElement_def]
        refine H.mul_mem (H.mul_mem (H.mul_mem ?_ ?_) (H.inv_mem ?_)) (H.inv_mem ?_)
        · exact htrans_ne_wt 1 0 (by decide) (by decide) c
        · exact htrans_ne_wt 0 2 (by decide) (by decide) 1
        · exact htrans_ne_wt 1 0 (by decide) (by decide) c
        · exact htrans_ne_wt 0 2 (by decide) (by decide) 1
      · rw [transvection_eq_commutator' (by decide : (2 : Fin 4) ≠ 0)
            (by decide : (0 : Fin 4) ≠ 1) hij c, commutatorElement_def]
        refine H.mul_mem (H.mul_mem (H.mul_mem ?_ ?_) (H.inv_mem ?_)) (H.inv_mem ?_)
        · exact htrans_ne_wt 2 0 (by decide) (by decide) c
        · exact htrans_ne_wt 0 1 (by decide) (by decide) 1
        · exact htrans_ne_wt 2 0 (by decide) (by decide) c
        · exact htrans_ne_wt 0 1 (by decide) (by decide) 1
  intro A
  have hA : A ∈ H := by rw [hH_top]; trivial
  exact hA

/-! ### 4. Haar Unimodularity, Quotient Null Equivalence, and Left `SL4`-Ergodicity -/

private lemma compact_haar_isMulRightInvariant
    {C : Type*} [Group C] [TopologicalSpace C] [IsTopologicalGroup C]
    [CompactSpace C] [T2Space C] [SecondCountableTopology C]
    [MeasurableSpace C] [BorelSpace C] :
    (Measure.haar : Measure C).IsMulRightInvariant := by
  constructor
  intro g
  have h := Measure.map_right_mul_eq_modularCharacterFun_smul (μ := (Measure.haar : Measure C)) g
  have huniv := congr_arg (fun m : Measure C => m Set.univ) h
  rw [Measure.map_apply (measurable_mul_const g) MeasurableSet.univ, Set.preimage_univ,
    Measure.smul_apply, ENNReal.smul_def, smul_eq_mul] at huniv
  have hpos : (Measure.haar : Measure C) Set.univ ≠ 0 :=
    (isOpen_univ.measure_pos (Measure.haar : Measure C) ⟨1, trivial⟩).ne'
  have htop : (Measure.haar : Measure C) Set.univ ≠ ⊤ := measure_ne_top _ _
  have h1 : (Measure.modularCharacterFun g : ℝ≥0∞) = 1 := by
    have : (Measure.modularCharacterFun g : ℝ≥0∞) * (Measure.haar : Measure C) Set.univ =
        1 * (Measure.haar : Measure C) Set.univ := by simpa using huniv.symm
    exact (ENNReal.mul_left_inj hpos htop).mp this
  have h2 : Measure.modularCharacterFun g = 1 := by exact_mod_cast h1
  rw [h, h2, one_smul]

private lemma prod_isMulRightInvariant
    {G₁ G₂ : Type*} [Group G₁] [Group G₂]
    [MeasurableSpace G₁] [MeasurableSpace G₂]
    [MeasurableMul G₁] [MeasurableMul G₂]
    (μ₁ : Measure G₁) (μ₂ : Measure G₂) [SFinite μ₁] [SFinite μ₂]
    [μ₁.IsMulRightInvariant] [μ₂.IsMulRightInvariant] :
    (μ₁.prod μ₂).IsMulRightInvariant := by
  constructor
  rintro ⟨g₁, g₂⟩
  have h1 : Measure.map (· * g₁) μ₁ = μ₁ := Measure.IsMulRightInvariant.map_mul_right_eq_self g₁
  have h2 : Measure.map (· * g₂) μ₂ = μ₂ := Measure.IsMulRightInvariant.map_mul_right_eq_self g₂
  have hmap : (fun p : G₁ × G₂ => p * (g₁, g₂)) = Prod.map (· * g₁) (· * g₂) := rfl
  rw [hmap, ← Measure.map_prod_map μ₁ μ₂ (measurable_mul_const g₁) (measurable_mul_const g₂),
    h1, h2]

private lemma exists_equiv_finite_measure
    {H : Type*} [TopologicalSpace H] [SigmaCompactSpace H] [T2Space H]
    [MeasurableSpace H] [BorelSpace H]
    (μ : Measure H) [IsLocallyFiniteMeasure μ] (hμ_ne : μ ≠ 0) :
    ∃ ν : Measure H, IsFiniteMeasure ν ∧ ν ≠ 0 ∧ ν ≪ μ ∧ μ ≪ ν := by
  let K : ℕ → Set H := compactCovering H
  have hK_meas : ∀ n, MeasurableSet (K n) :=
    fun n => (isCompact_compactCovering H n).isClosed.measurableSet
  have hK_fin : ∀ n, μ (K n) < ⊤ := fun n => (isCompact_compactCovering H n).measure_lt_top
  let f : ℕ → H → ℝ≥0∞ := fun n x =>
    (2 : ℝ≥0∞)⁻¹ ^ (n + 1) * (μ (K n) + 1)⁻¹ * (K n).indicator 1 x
  have hf_meas : ∀ n, Measurable (f n) := fun n =>
    measurable_const.mul (measurable_const.indicator (hK_meas n))
  let w : H → ℝ≥0∞ := fun x => ∑' n : ℕ, f n x
  have hw_meas : Measurable w := Measurable.tsum hf_meas
  have hw_pos : ∀ x : H, 0 < w x := by
    intro x
    have hx : x ∈ ⋃ n, K n := by rw [iUnion_compactCovering]; trivial
    obtain ⟨n, hn⟩ := Set.mem_iUnion.mp hx
    have hterm_pos : 0 < f n x := by
      dsimp [f]
      rw [Set.indicator_of_mem hn, Pi.one_apply, mul_one]
      refine ENNReal.mul_pos (ENNReal.pow_pos (by norm_num : (0 : ℝ≥0∞) < 2⁻¹) (n + 1)).ne' ?_
      exact ENNReal.inv_ne_zero.mpr (ENNReal.add_ne_top.mpr ⟨(hK_fin n).ne, ENNReal.one_ne_top⟩)
    exact lt_of_lt_of_le hterm_pos (ENNReal.le_tsum (f := fun m => f m x) n)
  have hw_lintegral_lt_top : ∫⁻ x, w x ∂μ < ⊤ := by
    change ∫⁻ x, ∑' n : ℕ, f n x ∂μ < ⊤
    rw [lintegral_tsum (fun n => (hf_meas n).aemeasurable)]
    have hterm : ∀ n : ℕ, ∫⁻ x, f n x ∂μ ≤ (2 : ℝ≥0∞)⁻¹ ^ (n + 1) := by
      intro n
      dsimp [f]
      rw [lintegral_const_mul _ (measurable_one.indicator (hK_meas n)),
        lintegral_indicator_one (hK_meas n), mul_assoc]
      calc (2 : ℝ≥0∞)⁻¹ ^ (n + 1) * ((μ (K n) + 1)⁻¹ * μ (K n))
          ≤ (2 : ℝ≥0∞)⁻¹ ^ (n + 1) * 1 := by
            gcongr
            rw [mul_comm]
            calc μ (K n) * (μ (K n) + 1)⁻¹
                ≤ (μ (K n) + 1) * (μ (K n) + 1)⁻¹ := by gcongr; exact le_self_add
              _ ≤ 1 := ENNReal.mul_inv_le_one _
        _ = (2 : ℝ≥0∞)⁻¹ ^ (n + 1) := mul_one _
    calc ∑' n : ℕ, ∫⁻ x, f n x ∂μ
        ≤ ∑' n : ℕ, (2 : ℝ≥0∞)⁻¹ ^ (n + 1) := ENNReal.tsum_le_tsum hterm
      _ ≤ ∑' n : ℕ, (2 : ℝ≥0∞)⁻¹ ^ n := by
          refine ENNReal.tsum_le_tsum fun n => ?_
          rw [pow_succ]
          calc (2 : ℝ≥0∞)⁻¹ ^ n * (2 : ℝ≥0∞)⁻¹ ≤ (2 : ℝ≥0∞)⁻¹ ^ n * 1 := by
                gcongr; norm_num
            _ = (2 : ℝ≥0∞)⁻¹ ^ n := mul_one _
      _ < ⊤ := by
          rw [ENNReal.tsum_geometric]
          norm_num
  refine ⟨μ.withDensity w, ?_, ?_, withDensity_absolutelyContinuous μ w, ?_⟩
  · constructor
    rw [withDensity_apply _ MeasurableSet.univ, setLIntegral_univ]
    exact hw_lintegral_lt_top
  · intro hzero
    have huniv : ∫⁻ x, w x ∂μ = 0 := by
      have := congr_arg (fun m : Measure H => m Set.univ) hzero
      simpa [withDensity_apply _ MeasurableSet.univ] using this
    have hae : w =ᵐ[μ] 0 := (lintegral_eq_zero_iff hw_meas).mp huniv
    have hμ_univ : μ Set.univ = 0 := by
      have hfalse : ∀ᵐ x ∂μ, False := by
        filter_upwards [hae] with x hx
        exact (hw_pos x).ne' hx
      simpa using ae_iff.mp hfalse
    exact hμ_ne (Measure.measure_univ_eq_zero.mp hμ_univ)
  · refine Measure.AbsolutelyContinuous.mk fun s hs hνs => ?_
    rw [withDensity_apply _ hs] at hνs
    have hae : ∀ᵐ x ∂(μ.restrict s), w x = 0 := (lintegral_eq_zero_iff hw_meas).mp hνs
    have hfalse : ∀ᵐ x ∂(μ.restrict s), False := by
      filter_upwards [hae] with x hx
      exact (hw_pos x).ne' hx
    have hres : (μ.restrict s) Set.univ = 0 := by simpa using ae_iff.mp hfalse
    simpa [Measure.restrict_apply_univ] using hres

/-- For a unimodular σ-compact group `H` acting on `H ⧸ Γ` preserving a probability measure `ρ`,
a Borel set `S ⊆ H ⧸ Γ` is `ρ`-null iff its pullback to `H` is Haar-null. -/
private lemma measure_eq_zero_iff_quotient_preimage_eq_zero
    {H : Type*} [Group H] [TopologicalSpace H] [IsTopologicalGroup H]
    [LocallyCompactSpace H] [PolishSpace H]
    [MeasurableSpace H] [BorelSpace H]
    (μ : Measure H) [IsLocallyFiniteMeasure μ] [μ.IsMulRightInvariant] (hμ_ne : μ ≠ 0)
    (Γ : Subgroup H) [T2Space (H ⧸ Γ)] [SecondCountableTopology (H ⧸ Γ)]
    (ρ : Measure (H ⧸ Γ)) [IsProbabilityMeasure ρ] [SMulInvariantMeasure H (H ⧸ Γ) ρ]
    {S : Set (H ⧸ Γ)} (hS : MeasurableSet S) :
    ρ S = 0 ↔ μ ((QuotientGroup.mk : H → H ⧸ Γ) ⁻¹' S) = 0 := by
  have : BorelSpace (H ⧸ Γ) := CosetSpace.borelSpace
  obtain ⟨ν, hν_fin, hν_ne, hν_ac_μ, hμ_ac_ν⟩ := exists_equiv_finite_measure μ hμ_ne
  have hsmul_meas : Measurable (fun p : H × (H ⧸ Γ) => p.1 • p.2) := continuous_smul.measurable
  have hS_ind_meas : Measurable (fun p : H × (H ⧸ Γ) => S.indicator (1 : H ⧸ Γ → ℝ≥0∞) (p.1 • p.2)) :=
    (measurable_const.indicator hS).comp hsmul_meas
  have hFubini :
      ν Set.univ * ρ S =
      ∫⁻ x : H ⧸ Γ, ν {h : H | h • x ∈ S} ∂ρ := by
    have h1 : ν Set.univ * ρ S = ∫⁻ h : H, ρ ((fun x : H ⧸ Γ => h • x) ⁻¹' S) ∂ν := by
      simp_rw [measure_preimage_smul]
      rw [lintegral_const, mul_comm]
    have h2 : ∀ h : H, ρ ((fun x : H ⧸ Γ => h • x) ⁻¹' S) =
        ∫⁻ x : H ⧸ Γ, S.indicator (1 : H ⧸ Γ → ℝ≥0∞) (h • x) ∂ρ := by
      intro h
      have hpre : MeasurableSet ((fun x : H ⧸ Γ => h • x) ⁻¹' S) :=
        hS.preimage (continuous_const_smul h).measurable
      rw [← lintegral_indicator_one hpre]
      rfl
    have h3 : ∀ x : H ⧸ Γ, ∫⁻ h : H, S.indicator (1 : H ⧸ Γ → ℝ≥0∞) (h • x) ∂ν =
        ν {h : H | h • x ∈ S} := by
      intro x
      have hpre : MeasurableSet {h : H | h • x ∈ S} :=
        hS.preimage (continuous_smul.comp (continuous_id.prodMk continuous_const)).measurable
      rw [← lintegral_indicator_one hpre]
      rfl
    rw [h1]
    simp_rw [h2]
    rw [lintegral_lintegral_swap hS_ind_meas.aemeasurable]
    simp_rw [h3]
  have hfiber : ∀ h₀ : H,
      {h : H | h • (QuotientGroup.mk h₀ : H ⧸ Γ) ∈ S} =
        (fun h => h * h₀) ⁻¹' ((QuotientGroup.mk : H → H ⧸ Γ) ⁻¹' S) := fun _ => rfl
  have hmk_meas : Measurable (QuotientGroup.mk : H → H ⧸ Γ) :=
    QuotientGroup.continuous_mk.measurable
  have hpre_meas : MeasurableSet ((QuotientGroup.mk : H → H ⧸ Γ) ⁻¹' S) := hS.preimage hmk_meas
  have hν_univ_ne_zero : ν Set.univ ≠ 0 := by
    intro h0; exact hν_ne (Measure.measure_univ_eq_zero.mp h0)
  constructor
  · intro hρS
    rw [hρS, mul_zero] at hFubini
    have hmeas_fib : Measurable (fun x : H ⧸ Γ => ν {h : H | h • x ∈ S}) := by
      have h3 : (fun x : H ⧸ Γ => ν {h : H | h • x ∈ S}) =
          fun x => ∫⁻ h : H, S.indicator (1 : H ⧸ Γ → ℝ≥0∞) (h • x) ∂ν := by
        ext x
        have hpre : MeasurableSet {h : H | h • x ∈ S} :=
          hS.preimage (continuous_smul.comp (continuous_id.prodMk continuous_const)).measurable
        rw [← lintegral_indicator_one hpre]
        rfl
      rw [h3]
      exact hS_ind_meas.lintegral_prod_left'
    have hae : ∀ᵐ x ∂ρ, ν {h : H | h • x ∈ S} = 0 :=
      (lintegral_eq_zero_iff hmeas_fib).mp hFubini.symm
    obtain ⟨x, hx⟩ := hae.exists
    obtain ⟨h₀, rfl⟩ := QuotientGroup.mk_surjective x
    rw [hfiber h₀] at hx
    have hμ_shift : μ ((fun h => h * h₀) ⁻¹' ((QuotientGroup.mk : H → H ⧸ Γ) ⁻¹' S)) = 0 :=
      hμ_ac_ν hx
    have hright : μ ((fun h => h * h₀) ⁻¹' ((QuotientGroup.mk : H → H ⧸ Γ) ⁻¹' S)) =
        μ ((QuotientGroup.mk : H → H ⧸ Γ) ⁻¹' S) := by
      have hmap := Measure.IsMulRightInvariant.map_mul_right_eq_self (μ := μ) h₀
      rw [← Measure.map_apply (measurable_mul_const h₀) hpre_meas, hmap]
    exact hright.symm.trans hμ_shift
  · intro hμS
    have hall : ∀ x : H ⧸ Γ, ν {h : H | h • x ∈ S} = 0 := by
      intro x
      obtain ⟨h₀, rfl⟩ := QuotientGroup.mk_surjective x
      rw [hfiber h₀]
      apply hν_ac_μ
      have hmap := Measure.IsMulRightInvariant.map_mul_right_eq_self (μ := μ) h₀
      rw [← Measure.map_apply (measurable_mul_const h₀) hpre_meas, hmap]
      exact hμS
    simp_rw [hall, lintegral_zero] at hFubini
    exact (mul_eq_zero.mp hFubini).resolve_left hν_univ_ne_zero

/-- Strong continuity extension of right-translation invariance on a compact group `C`
from a dense subset to all of `C`. -/
private lemma right_inv_all_of_dense
    {C : Type*} [Group C] [TopologicalSpace C] [IsTopologicalGroup C]
    [CompactSpace C] [T2Space C] [SecondCountableTopology C]
    [MeasurableSpace C] [BorelSpace C]
    (μC : Measure C) [IsFiniteMeasure μC] [μC.IsMulRightInvariant]
    {S : Set C} (hS_dense : Dense S)
    {F : Set C} (hF_meas : MeasurableSet F)
    (hF_S : ∀ k ∈ S, μC (symmDiff ((· * k) ⁻¹' F) F) = 0) :
    ∀ k : C, μC (symmDiff ((· * k) ⁻¹' F) F) = 0 := by
  have hF_memLp : MemLp (F.indicator (1 : C → ℝ)) 2 μC :=
    (memLp_const (1 : ℝ)).indicator hF_meas.nullMeasurableSet
  let v : Lp ℝ 2 μC := hF_memLp.toLp (F.indicator (1 : C → ℝ))
  have hmp_right : ∀ k : C, MeasurePreserving (· * k) μC μC := fun k =>
    ⟨measurable_mul_const k, Measure.IsMulRightInvariant.map_mul_right_eq_self k⟩
  have hcont_right : Continuous (fun k : C => Lp.compMeasurePreserving (· * k) (hmp_right k) v) :=
    continuous_compMeasurePreserving μC (fun k c => c * k)
      (continuous_snd.mul continuous_fst) hmp_right v
  have hclosed : IsClosed {k : C | Lp.compMeasurePreserving (· * k) (hmp_right k) v = v} :=
    isClosed_eq hcont_right continuous_const
  have hsub_dense : S ⊆ {k : C | Lp.compMeasurePreserving (· * k) (hmp_right k) v = v} := by
    intro k hk
    show Lp.compMeasurePreserving (· * k) (hmp_right k) v = v
    apply Lp.ext
    have h1 : (Lp.compMeasurePreserving (· * k) (hmp_right k) v : C → ℝ) =ᵐ[μC]
        fun c => F.indicator (1 : C → ℝ) (c * k) :=
      (Lp.coeFn_compMeasurePreserving v (hmp_right k)).trans
        ((hmp_right k).quasiMeasurePreserving.ae_eq_comp hF_memLp.coeFn_toLp)
    have h2 : (v : C → ℝ) =ᵐ[μC] F.indicator (1 : C → ℝ) := hF_memLp.coeFn_toLp
    have h3 : (fun c => F.indicator (1 : C → ℝ) (c * k)) =ᵐ[μC] F.indicator (1 : C → ℝ) := by
      rw [Filter.EventuallyEq, ae_iff]
      refine measure_mono_null ?_ (hF_S k hk)
      intro c hc
      simp only [Set.mem_ofPred_eq] at hc
      simp only [Set.mem_symmDiff, Set.mem_preimage]
      by_contra h
      apply hc
      by_cases h1c : c * k ∈ F
      · have h2c : c ∈ F := by tauto
        simp [h1c, h2c]
      · have h2c : c ∉ F := by tauto
        simp [h1c, h2c]
    exact h1.trans (h3.trans h2.symm)
  have hall_v : ∀ k : C, Lp.compMeasurePreserving (· * k) (hmp_right k) v = v := by
    have htop : {k : C | Lp.compMeasurePreserving (· * k) (hmp_right k) v = v} = Set.univ :=
      Set.eq_univ_of_subset (hclosed.closure_subset_iff.mpr hsub_dense) hS_dense.closure_eq
    intro k
    have hk : k ∈ {k : C | Lp.compMeasurePreserving (· * k) (hmp_right k) v = v} := by
      rw [htop]; trivial
    exact hk
  intro k
  have hae : (fun c => F.indicator (1 : C → ℝ) (c * k)) =ᵐ[μC] F.indicator (1 : C → ℝ) := by
    have h1 : (Lp.compMeasurePreserving (· * k) (hmp_right k) v : C → ℝ) =ᵐ[μC]
        fun c => F.indicator (1 : C → ℝ) (c * k) :=
      (Lp.coeFn_compMeasurePreserving v (hmp_right k)).trans
        ((hmp_right k).quasiMeasurePreserving.ae_eq_comp hF_memLp.coeFn_toLp)
    have h2 : (Lp.compMeasurePreserving (· * k) (hmp_right k) v : C → ℝ) =ᵐ[μC]
        F.indicator (1 : C → ℝ) := by
      rw [hall_v k]
      exact hF_memLp.coeFn_toLp
    exact h1.symm.trans h2
  refine measure_mono_null ?_ (ae_iff.mp hae)
  intro c hc
  simp only [Set.mem_ofPred_eq]
  simp only [Set.mem_symmDiff, Set.mem_preimage] at hc
  rcases hc with ⟨h1, h2⟩ | ⟨h1, h2⟩
  · simp [h1, h2]
  · simp [h1, h2]

/-- Left `SL4`-ergodicity on `(SL4 × C) ⧸ Γ` when `Γ` projects densely into compact `C`. -/
theorem sl4_ergodic_of_cocompact
    {C : Type*} [Group C] [TopologicalSpace C] [IsTopologicalGroup C]
    [CompactSpace C] [T2Space C] [SecondCountableTopology C]
    [MeasurableSpace C] [BorelSpace C]
    [MeasurableSpace SL4] [BorelSpace SL4]
    [LocallyCompactSpace SL4] [PolishSpace SL4]
    (hSL4_right : (Measure.haar : Measure SL4).IsMulRightInvariant)
    (Γ : Subgroup (SL4 × C))
    [CompactSpace ((SL4 × C) ⧸ Γ)] [T2Space ((SL4 × C) ⧸ Γ)]
    [SecondCountableTopology ((SL4 × C) ⧸ Γ)]
    (hΓ_dense : Dense (Set.range (fun γ : Γ => γ.1.2)))
    (ρ : Measure ((SL4 × C) ⧸ Γ)) [IsProbabilityMeasure ρ]
    [SMulInvariantMeasure (SL4 × C) ((SL4 × C) ⧸ Γ) ρ]
    (E : Set ((SL4 × C) ⧸ Γ)) (hE_meas : MeasurableSet E)
    (hE_SL4 : ∀ A : SL4, ρ (symmDiff ((fun x : (SL4 × C) ⧸ Γ => (A, (1 : C)) • x) ⁻¹' E) E) = 0) :
    ρ E = 0 ∨ ρ E = 1 := by
  have : PolishSpace C := by
    let _ : MetricSpace C := TopologicalSpace.metrizableSpaceMetric C
    infer_instance
  have : BorelSpace ((SL4 × C) ⧸ Γ) := CosetSpace.borelSpace
  have : (Measure.haar : Measure SL4).IsMulRightInvariant := hSL4_right
  have : (Measure.haar : Measure C).IsMulRightInvariant := compact_haar_isMulRightInvariant
  let μG : Measure SL4 := Measure.haar
  let μC : Measure C := Measure.haar
  let μ : Measure (SL4 × C) := μG.prod μC
  have : μ.IsMulRightInvariant := prod_isMulRightInvariant μG μC
  have hμG_univ_ne : μG Set.univ ≠ 0 := (isOpen_univ.measure_pos μG ⟨1, trivial⟩).ne'
  have hμC_univ_ne : μC Set.univ ≠ 0 := (isOpen_univ.measure_pos μC ⟨1, trivial⟩).ne'
  have hμG_ne : μG ≠ 0 := fun h => hμG_univ_ne (by simp [h])
  have hμ_ne : μ ≠ 0 := by
    intro h0
    have := congr_arg (fun m : Measure (SL4 × C) => m (Set.univ ×ˢ Set.univ)) h0
    rw [Measure.prod_prod, Measure.coe_zero, Pi.zero_apply] at this
    rcases mul_eq_zero.mp this with h1 | h2
    · exact hμG_univ_ne h1
    · exact hμC_univ_ne h2
  let q : SL4 × C → (SL4 × C) ⧸ Γ := QuotientGroup.mk
  have hq_meas : Measurable q := QuotientGroup.continuous_mk.measurable
  let Etilde : Set (SL4 × C) := q ⁻¹' E
  have hEtilde_meas : MeasurableSet Etilde := hE_meas.preimage hq_meas
  -- Step 1: Every left `SL4`-translate of `Etilde` agrees `μ`-a.e. with `Etilde`
  have hEtilde_left : ∀ A : SL4,
      μ (symmDiff ((fun p : SL4 × C => (A * p.1, p.2)) ⁻¹' Etilde) Etilde) = 0 := by
    intro A
    have hsd_meas : MeasurableSet (symmDiff ((fun x : (SL4 × C) ⧸ Γ => (A, (1 : C)) • x) ⁻¹' E) E) :=
      (hE_meas.preimage (continuous_const_smul (A, (1 : C))).measurable).symmDiff hE_meas
    have hpre_eq : q ⁻¹' (symmDiff ((fun x : (SL4 × C) ⧸ Γ => (A, (1 : C)) • x) ⁻¹' E) E) =
        symmDiff ((fun p : SL4 × C => (A * p.1, p.2)) ⁻¹' Etilde) Etilde := by
      ext ⟨g, c⟩
      simp only [Set.mem_preimage, Set.mem_symmDiff, Etilde, q]
      have hsm : (A, (1 : C)) • (QuotientGroup.mk (g, c) : (SL4 × C) ⧸ Γ) =
          QuotientGroup.mk (A * g, c) := by
        change QuotientGroup.mk ((A, (1 : C)) * (g, c)) = QuotientGroup.mk (A * g, c)
        simp
      rw [hsm]
    rw [← hpre_eq]
    exact (measure_eq_zero_iff_quotient_preimage_eq_zero μ hμ_ne Γ ρ hsd_meas).mp (hE_SL4 A)
  -- Step 2: By Fubini + right-invariance of `μG`, `Etilde =ᵐ[μ] univ ×ˢ F` for a Borel set `F ⊆ C`
  let Bad : Set (SL4 × (SL4 × C)) := {p | ((p.1 * p.2.1, p.2.2) ∈ Etilde) ↔ (p.2 ∈ Etilde)}ᶜ
  have hBad_meas : MeasurableSet Bad := by
    have hm1 : MeasurableSet {p : SL4 × (SL4 × C) | (p.1 * p.2.1, p.2.2) ∈ Etilde} :=
      hEtilde_meas.preimage
        ((measurable_fst.mul (measurable_fst.comp measurable_snd)).prodMk
          (measurable_snd.comp measurable_snd))
    have hm2 : MeasurableSet {p : SL4 × (SL4 × C) | p.2 ∈ Etilde} :=
      hEtilde_meas.preimage measurable_snd
    have hsym : Bad = symmDiff {p : SL4 × (SL4 × C) | (p.1 * p.2.1, p.2.2) ∈ Etilde}
        {p : SL4 × (SL4 × C) | p.2 ∈ Etilde} := by
      ext p; simp [Bad, Set.mem_symmDiff]; tauto
    rw [hsym]
    exact hm1.symmDiff hm2
  have hBad_zero : (μG.prod μ) Bad = 0 := by
    rw [Measure.prod_apply hBad_meas]
    have hslice : ∀ A : SL4, μ (Prod.mk A ⁻¹' Bad) = 0 := by
      intro A
      have hslice_eq : Prod.mk A ⁻¹' Bad =
          symmDiff ((fun p : SL4 × C => (A * p.1, p.2)) ⁻¹' Etilde) Etilde := by
        ext p; simp [Bad, Set.mem_symmDiff]; tauto
      rw [hslice_eq]
      exact hEtilde_left A
    simp_rw [hslice, lintegral_zero]
  obtain ⟨K₀, hK₀_comp, hK₀_nhds⟩ := exists_compact_mem_nhds (1 : SL4)
  have hK₀_meas : MeasurableSet K₀ := hK₀_comp.isClosed.measurableSet
  have hK₀_pos : 0 < μG K₀ := by
    obtain ⟨U₀, hU₀_sub, hU₀_open, h1U₀⟩ := mem_nhds_iff.mp hK₀_nhds
    exact lt_of_lt_of_le (hU₀_open.measure_pos μG ⟨1, h1U₀⟩) (measure_mono hU₀_sub)
  let u : C → ℝ≥0∞ := fun c => ∫⁻ g : SL4, (K₀ ×ˢ Set.univ ∩ Etilde).indicator 1 (g, c) ∂μG
  have hu_meas : Measurable u :=
    (measurable_const.indicator
      ((hK₀_meas.prod MeasurableSet.univ).inter hEtilde_meas)).lintegral_prod_left'
  let F : Set C := {c : C | 0 < u c}
  have hF_meas : MeasurableSet F := measurableSet_lt measurable_const hu_meas
  have hEtilde_eq_F : μ (symmDiff Etilde (Set.univ ×ˢ F)) = 0 := by
    have hsd_meas : MeasurableSet (symmDiff Etilde (Set.univ ×ˢ F)) :=
      hEtilde_meas.symmDiff (MeasurableSet.univ.prod hF_meas)
    rw [Measure.prod_apply_symm hsd_meas]
    have hBad_ae_c : ∀ᵐ c ∂μC, ∀ᵐ g ∂μG,
        μG {a : SL4 | ((a, c) ∈ Etilde) ≠ ((g, c) ∈ Etilde)} = 0 := by
      have h0 : (μG.prod μC) {p : SL4 × C | μG {a : SL4 | (a, p) ∈ Bad} ≠ 0} = 0 := by
        rw [Measure.prod_apply_symm hBad_meas] at hBad_zero
        exact ae_iff.mp ((lintegral_eq_zero_iff (measurable_measure_prodMk_right hBad_meas)).mp hBad_zero)
      have hS_meas : MeasurableSet {p : SL4 × C | μG {a : SL4 | (a, p) ∈ Bad} ≠ 0} :=
        (measurableSet_eq_fun (measurable_measure_prodMk_right hBad_meas) measurable_const).compl
      rw [Measure.prod_apply_symm hS_meas] at h0
      have hc0 := (lintegral_eq_zero_iff (measurable_measure_prodMk_right hS_meas)).mp h0
      filter_upwards [hc0] with c hc
      have hgc_ae : ∀ᵐ g ∂μG, μG {a : SL4 | (a, (g, c)) ∈ Bad} = 0 := ae_iff.mpr hc
      filter_upwards [hgc_ae] with g hgc
      have hset : {a : SL4 | (a, (g, c)) ∈ Bad} =
          (fun a => a * g) ⁻¹' {a' : SL4 | ((a', c) ∈ Etilde) ≠ ((g, c) ∈ Etilde)} := by
        ext a; simp [Bad]
      have hmeas_a' : MeasurableSet {a' : SL4 | ((a', c) ∈ Etilde) ≠ ((g, c) ∈ Etilde)} := by
        have hm : MeasurableSet {a' : SL4 | (a', c) ∈ Etilde} :=
          hEtilde_meas.preimage (measurable_id.prodMk measurable_const)
        by_cases hgc_mem : (g, c) ∈ Etilde
        · convert hm.compl using 1; ext a'; simp [hgc_mem]
        · convert hm using 1; ext a'; simp [hgc_mem]
      have hmap := Measure.IsMulRightInvariant.map_mul_right_eq_self (μ := μG) g
      rw [hset, ← Measure.map_apply (measurable_mul_const g) hmeas_a', hmap] at hgc
      exact hgc
    refine (lintegral_eq_zero_iff (measurable_measure_prodMk_right hsd_meas)).mpr ?_
    filter_upwards [hBad_ae_c] with c hc
    have hex : ∃ g₀ : SL4, μG {a : SL4 | ((a, c) ∈ Etilde) ≠ ((g₀, c) ∈ Etilde)} = 0 := by
      have : NeZero μG := ⟨hμG_ne⟩
      exact hc.exists
    obtain ⟨g₀, hg₀⟩ := hex
    have hu_eq : u c = μG (K₀ ∩ {a : SL4 | (a, c) ∈ Etilde}) := by
      have hm : MeasurableSet (K₀ ∩ {a : SL4 | (a, c) ∈ Etilde}) :=
        hK₀_meas.inter (hEtilde_meas.preimage (measurable_id.prodMk measurable_const))
      rw [← lintegral_indicator_one hm]
      apply lintegral_congr
      intro g
      by_cases h1 : g ∈ K₀ ∧ (g, c) ∈ Etilde
      · simp [h1.1, h1.2]
      · simp [Set.indicator, h1]
    change μG {g : SL4 | (g, c) ∈ symmDiff Etilde (Set.univ ×ˢ F)} = 0
    by_cases hmem : (g₀, c) ∈ Etilde
    · have hcompl_zero : μG {a : SL4 | (a, c) ∉ Etilde} = 0 := by
        convert hg₀ using 2; ext a; simp [hmem]
      have huc : u c = μG K₀ := by
        rw [hu_eq]
        have hdiff : K₀ \ (K₀ ∩ {a : SL4 | (a, c) ∈ Etilde}) ⊆ {a : SL4 | (a, c) ∉ Etilde} := by
          intro a ha; exact fun h => ha.2 ⟨ha.1, h⟩
        have hle1 : μG (K₀ ∩ {a : SL4 | (a, c) ∈ Etilde}) ≤ μG K₀ :=
          measure_mono Set.inter_subset_left
        have hle2 : μG K₀ ≤ μG (K₀ ∩ {a : SL4 | (a, c) ∈ Etilde}) +
            μG (K₀ \ (K₀ ∩ {a : SL4 | (a, c) ∈ Etilde})) := by
          have : K₀ ⊆ (K₀ ∩ {a : SL4 | (a, c) ∈ Etilde}) ∪
              (K₀ \ (K₀ ∩ {a : SL4 | (a, c) ∈ Etilde})) := fun a ha => by
            by_cases h : a ∈ K₀ ∩ {a : SL4 | (a, c) ∈ Etilde}
            · exact Or.inl h
            · exact Or.inr ⟨ha, h⟩
          exact (measure_mono this).trans (measure_union_le _ _)
        have hdz : μG (K₀ \ (K₀ ∩ {a : SL4 | (a, c) ∈ Etilde})) = 0 :=
          measure_mono_null hdiff hcompl_zero
        rw [hdz, add_zero] at hle2
        exact le_antisymm hle1 hle2
      have hcF : c ∈ F := by show 0 < u c; rw [huc]; exact hK₀_pos
      have hset : {g : SL4 | (g, c) ∈ symmDiff Etilde (Set.univ ×ˢ F)} =
          {a : SL4 | (a, c) ∉ Etilde} := by
        ext g; simp [Set.mem_symmDiff, hcF]
      rw [hset]
      exact hcompl_zero
    · have hzero : μG {a : SL4 | (a, c) ∈ Etilde} = 0 := by
        convert hg₀ using 2; ext a; simp [hmem]
      have huc : u c = 0 := by
        rw [hu_eq]
        exact measure_mono_null Set.inter_subset_right hzero
      have hcF : c ∉ F := by show ¬ 0 < u c; rw [huc]; exact lt_irrefl 0
      have hset : {g : SL4 | (g, c) ∈ symmDiff Etilde (Set.univ ×ˢ F)} =
          {a : SL4 | (a, c) ∈ Etilde} := by
        ext g; simp [Set.mem_symmDiff, hcF]
      rw [hset]
      exact hzero
  -- Step 3: Right `Γ`-invariance of `Etilde` gives right `π_C(Γ)`-invariance of `F`
  have hF_gamma : ∀ k ∈ Set.range (fun γ : Γ => γ.1.2), μC (symmDiff ((· * k) ⁻¹' F) F) = 0 := by
    rintro _ ⟨γ, rfl⟩
    have hEtilde_right : (fun p : SL4 × C => p * γ.1) ⁻¹' Etilde = Etilde := by
      ext ⟨g, c⟩
      simp only [Set.mem_preimage, Etilde, q]
      have hqeq : (QuotientGroup.mk ((g, c) * γ.1) : (SL4 × C) ⧸ Γ) = QuotientGroup.mk (g, c) := by
        rw [QuotientGroup.eq]
        have : ((g, c) * γ.1)⁻¹ * (g, c) = γ.1⁻¹ := by group
        rw [this]
        exact Γ.inv_mem γ.2
      rw [hqeq]
    have hshift : μ (symmDiff Etilde (Set.univ ×ˢ ((· * γ.1.2) ⁻¹' F))) = 0 := by
      have hpre_sd : (fun p : SL4 × C => p * γ.1) ⁻¹' (symmDiff Etilde (Set.univ ×ˢ F)) =
          symmDiff Etilde (Set.univ ×ˢ ((· * γ.1.2) ⁻¹' F)) := by
        rw [Set.preimage_symmDiff, hEtilde_right]
        rfl
      have hsd_meas : MeasurableSet (symmDiff Etilde (Set.univ ×ˢ F)) :=
        hEtilde_meas.symmDiff (MeasurableSet.univ.prod hF_meas)
      have hmap := Measure.IsMulRightInvariant.map_mul_right_eq_self (μ := μ) γ.1
      rw [← hpre_sd, ← Measure.map_apply (measurable_mul_const γ.1) hsd_meas, hmap]
      exact hEtilde_eq_F
    have hprod_sd : μ (Set.univ ×ˢ symmDiff ((· * γ.1.2) ⁻¹' F) F) = 0 := by
      have hsub : Set.univ ×ˢ symmDiff ((· * γ.1.2) ⁻¹' F) F ⊆
          symmDiff Etilde (Set.univ ×ˢ ((· * γ.1.2) ⁻¹' F)) ∪
          symmDiff Etilde (Set.univ ×ˢ F) := by
        rintro ⟨g, c⟩ ⟨-, hc⟩
        simp only [Set.mem_symmDiff, Set.mem_union, Set.mem_prod, Set.mem_univ, true_and] at hc ⊢
        tauto
      exact measure_mono_null hsub (measure_union_null hshift hEtilde_eq_F)
    rw [Measure.prod_prod] at hprod_sd
    exact (mul_eq_zero.mp hprod_sd).resolve_left hμG_univ_ne
  -- Step 4: Strong continuity of right multiplication on `L²(C, μC)` + density of `π_C(Γ)`
  have hF_all : ∀ k : C, μC (symmDiff ((· * k) ⁻¹' F) F) = 0 :=
    right_inv_all_of_dense μC hΓ_dense hF_meas hF_gamma
  -- Step 5: Right `C`-invariance of `F` gives `μC F = 0 ∨ μC Fᶜ = 0` via Tonelli
  have hF_zero_or_compl : μC F = 0 ∨ μC Fᶜ = 0 := by
    let g : C × C → ℝ≥0∞ := fun p => F.indicator 1 p.1 * Fᶜ.indicator 1 (p.1 * p.2)
    have hg_meas : Measurable g :=
      ((measurable_const.indicator hF_meas).comp measurable_fst).mul
        ((measurable_const.indicator hF_meas.compl).comp (measurable_fst.mul measurable_snd))
    have hcalc1 : ∫⁻ c : C, ∫⁻ k : C, g (c, k) ∂μC ∂μC = μC F * μC Fᶜ := by
      have hinner : ∀ c : C, ∫⁻ k : C, g (c, k) ∂μC = F.indicator 1 c * μC Fᶜ := by
        intro c
        dsimp [g]
        have hm_c : Measurable (fun k : C => Fᶜ.indicator (1 : C → ℝ≥0∞) (c * k)) :=
          (measurable_one.indicator hF_meas.compl).comp (measurable_const_mul c)
        rw [lintegral_const_mul (F.indicator 1 c) hm_c]
        congr 1
        have hmap : Measure.map (c * ·) μC = μC :=
          Measure.IsMulLeftInvariant.map_mul_left_eq_self c
        have hpre : MeasurableSet ((c * ·) ⁻¹' Fᶜ) := hF_meas.compl.preimage (measurable_const_mul c)
        calc ∫⁻ k : C, Fᶜ.indicator (1 : C → ℝ≥0∞) (c * k) ∂μC
            = ∫⁻ k : C, ((c * ·) ⁻¹' Fᶜ).indicator 1 k ∂μC := rfl
          _ = μC ((c * ·) ⁻¹' Fᶜ) := lintegral_indicator_one hpre
          _ = (Measure.map (c * ·) μC) Fᶜ :=
              (Measure.map_apply (measurable_const_mul c) hF_meas.compl).symm
          _ = μC Fᶜ := by rw [hmap]
      simp_rw [hinner]
      rw [lintegral_mul_const _ (measurable_one.indicator hF_meas),
        lintegral_indicator_one hF_meas]
    have hcalc2 : ∫⁻ k : C, ∫⁻ c : C, g (c, k) ∂μC ∂μC = 0 := by
      have hinner : ∀ k : C, ∫⁻ c : C, g (c, k) ∂μC = 0 := by
        intro k
        have hpre : MeasurableSet (F ∩ (· * k) ⁻¹' Fᶜ) :=
          hF_meas.inter (hF_meas.compl.preimage (measurable_mul_const k))
        have hind : (fun c : C => g (c, k)) = (F ∩ (· * k) ⁻¹' Fᶜ).indicator 1 := by
          ext c
          dsimp [g]
          by_cases h1 : c ∈ F <;> by_cases h2 : c * k ∈ F <;> simp [h1, h2]
        rw [hind, lintegral_indicator_one hpre]
        refine measure_mono_null ?_ (hF_all k)
        intro c ⟨hc1, hc2⟩
        exact Or.inr ⟨hc1, hc2⟩
      simp_rw [hinner, lintegral_zero]
    have hmul0 : μC F * μC Fᶜ = 0 := by
      rw [← hcalc1, lintegral_lintegral_swap hg_meas.aemeasurable, hcalc2]
    exact mul_eq_zero.mp hmul0
  -- Step 6: Descend back to `ρ E = 0 ∨ ρ E = 1`
  rcases hF_zero_or_compl with hF0 | hFc0
  · left
    have hμE : μ Etilde = 0 := by
      have hsub : Etilde ⊆ symmDiff Etilde (Set.univ ×ˢ F) ∪ (Set.univ ×ˢ F) := by
        intro p hp
        by_cases h : p ∈ Set.univ ×ˢ F
        · exact Or.inr h
        · exact Or.inl (Or.inl ⟨hp, h⟩)
      have hprod0 : μ (Set.univ ×ˢ F) = 0 := by rw [Measure.prod_prod, hF0, mul_zero]
      exact measure_mono_null hsub (measure_union_null hEtilde_eq_F hprod0)
    exact (measure_eq_zero_iff_quotient_preimage_eq_zero μ hμ_ne Γ ρ hE_meas).mpr hμE
  · right
    have hμEc : μ (q ⁻¹' Eᶜ) = 0 := by
      have hsub : q ⁻¹' Eᶜ ⊆ symmDiff Etilde (Set.univ ×ˢ F) ∪ (Set.univ ×ˢ Fᶜ) := by
        rintro ⟨g, c⟩ hgc
        by_cases hc : c ∈ F
        · exact Or.inl (Or.inr ⟨⟨trivial, hc⟩, hgc⟩)
        · exact Or.inr ⟨trivial, hc⟩
      have hprod0 : μ (Set.univ ×ˢ Fᶜ) = 0 := by rw [Measure.prod_prod, hFc0, mul_zero]
      exact measure_mono_null hsub (measure_union_null hEtilde_eq_F hprod0)
    have hρEc : ρ Eᶜ = 0 :=
      (measure_eq_zero_iff_quotient_preimage_eq_zero μ hμ_ne Γ ρ hE_meas.compl).mpr hμEc
    have hsum : ρ E + ρ Eᶜ = 1 := by
      rw [measure_add_measure_compl hE_meas, measure_univ]
    simpa [hρEc] using hsum

/-! ### 5. Combined Mautner + Cocompact Ergodicity Theorem -/

/-- Core Mautner ergodicity on `(SL4 × C) ⧸ Γ` (does not require `hρ_ac` or `[Countable Γ]`). -/
theorem mautner_ergodic_of_cocompact_core
    {C : Type*} [Group C] [TopologicalSpace C] [IsTopologicalGroup C]
    [CompactSpace C] [T2Space C] [SecondCountableTopology C]
    [MeasurableSpace C] [BorelSpace C]
    [MeasurableSpace SL4] [BorelSpace SL4]
    [LocallyCompactSpace SL4] [PolishSpace SL4]
    (hSL4_gen : ∀ H : Subgroup SL4,
      (∀ (i j : Fin 4) (hij : i ≠ j) (c : ℝ),
        Matrix.SpecialLinearGroup.transvection hij c ∈ H) → H = ⊤)
    (hSL4_right : (Measure.haar : Measure SL4).IsMulRightInvariant)
    (Γ : Subgroup (SL4 × C))
    [CompactSpace ((SL4 × C) ⧸ Γ)] [T2Space ((SL4 × C) ⧸ Γ)]
    [SecondCountableTopology ((SL4 × C) ⧸ Γ)]
    (hΓ_dense : Dense (Set.range (fun γ : Γ => γ.1.2)))
    (ρ : Measure ((SL4 × C) ⧸ Γ)) [IsProbabilityMeasure ρ]
    [SMulInvariantMeasure (SL4 × C) ((SL4 × C) ⧸ Γ) ρ]
    (E : Set ((SL4 × C) ⧸ Γ)) (hE_meas : MeasurableSet E)
    (hE_inv : ∀ t : ℝ, (fun x : (SL4 × C) ⧸ Γ =>
      (Matrix.SpecialLinearGroup.transvection (by decide : (0 : Fin 4) ≠ 3) t, (1 : C)) • x) ⁻¹' E = E) :
    ρ E = 0 ∨ ρ E = 1 := by
  have : PolishSpace C := by
    let _ : MetricSpace C := TopologicalSpace.metrizableSpaceMetric C
    infer_instance
  have : BorelSpace ((SL4 × C) ⧸ Γ) := CosetSpace.borelSpace
  let act : SL4 → ((SL4 × C) ⧸ Γ) → ((SL4 × C) ⧸ Γ) := fun A x => (A, (1 : C)) • x
  have hact_one : ∀ x, act 1 x = x := fun x => one_smul (SL4 × C) x
  have hact_mul : ∀ A B x, act (A * B) x = act A (act B x) := by
    intro A B x
    change (A * B, (1 : C)) • x = (A, (1 : C)) • ((B, (1 : C)) • x)
    rw [← mul_smul]
    simp
  have hact_cont : Continuous (fun p : SL4 × ((SL4 × C) ⧸ Γ) => act p.1 p.2) :=
    continuous_smul.comp ((continuous_fst.prodMk continuous_const).prodMk continuous_snd)
  have hact_mp : ∀ A : SL4, MeasurePreserving (act A) ρ ρ := fun A =>
    MeasureTheory.measurePreserving_smul (A, (1 : C)) ρ
  have hE_memLp : MemLp (E.indicator (1 : ((SL4 × C) ⧸ Γ) → ℝ)) 2 ρ :=
    (memLp_const (1 : ℝ)).indicator hE_meas.nullMeasurableSet
  let f : Lp ℝ 2 ρ := hE_memLp.toLp (E.indicator (1 : ((SL4 × C) ⧸ Γ) → ℝ))
  have hf_U03 : ∀ t : ℝ, unitRep ρ act hact_mp (U03 t) f = f := by
    intro t
    apply Lp.ext
    have hinv : (U03 t)⁻¹ = U03 (-t) := Matrix.SpecialLinearGroup.transvection_inv _ t
    have h1 : (unitRep ρ act hact_mp (U03 t) f : ((SL4 × C) ⧸ Γ) → ℝ) =ᵐ[ρ]
        fun x => E.indicator (1 : ((SL4 × C) ⧸ Γ) → ℝ) (act (U03 (-t)) x) := by
      dsimp only [unitRep]
      have ha := Lp.coeFn_compMeasurePreserving f (hact_mp (U03 t)⁻¹)
      have hb := (hact_mp (U03 t)⁻¹).quasiMeasurePreserving.ae_eq_comp hE_memLp.coeFn_toLp
      filter_upwards [ha, hb] with x hxa hxb
      simpa only [hinv, Function.comp_apply] using hxa.trans hxb
    have h2 : (fun x => E.indicator (1 : ((SL4 × C) ⧸ Γ) → ℝ) (act (U03 (-t)) x)) =
        E.indicator (1 : ((SL4 × C) ⧸ Γ) → ℝ) := by
      ext x
      have hx : act (U03 (-t)) x ∈ E ↔ x ∈ E := by
        have := congr_fun (congr_arg Membership.mem (hE_inv (-t))) x
        simpa [act, U03] using this
      by_cases h : x ∈ E
      · simp [h, hx.mpr h]
      · simp [h, mt hx.mp h]
    exact h1.trans ((Filter.EventuallyEq.of_eq h2).trans hE_memLp.coeFn_toLp.symm)
  have hf_SL4 : ∀ A : SL4, unitRep ρ act hact_mp A f = f :=
    mautner_invariant_of_transvection_03 ρ act hact_one hact_mul hact_cont hact_mp hSL4_gen f hf_U03
  have hE_SL4 : ∀ A : SL4,
      ρ (symmDiff ((fun x : (SL4 × C) ⧸ Γ => (A, (1 : C)) • x) ⁻¹' E) E) = 0 := by
    intro A
    have hAinv := hf_SL4 A⁻¹
    have hae : (fun x => E.indicator (1 : ((SL4 × C) ⧸ Γ) → ℝ) (act A x)) =ᵐ[ρ]
        E.indicator (1 : ((SL4 × C) ⧸ Γ) → ℝ) := by
      have h1 : (unitRep ρ act hact_mp A⁻¹ f : ((SL4 × C) ⧸ Γ) → ℝ) =ᵐ[ρ]
          fun x => E.indicator (1 : ((SL4 × C) ⧸ Γ) → ℝ) (act A x) := by
        dsimp only [unitRep]
        have ha := Lp.coeFn_compMeasurePreserving f (hact_mp (A⁻¹)⁻¹)
        have hb := (hact_mp (A⁻¹)⁻¹).quasiMeasurePreserving.ae_eq_comp hE_memLp.coeFn_toLp
        filter_upwards [ha, hb] with x hxa hxb
        simpa only [inv_inv, Function.comp_apply] using hxa.trans hxb
      have h2 : (unitRep ρ act hact_mp A⁻¹ f : ((SL4 × C) ⧸ Γ) → ℝ) =ᵐ[ρ]
          E.indicator (1 : ((SL4 × C) ⧸ Γ) → ℝ) := by
        rw [hAinv]
        exact hE_memLp.coeFn_toLp
      exact h1.symm.trans h2
    refine measure_mono_null ?_ (ae_iff.mp hae)
    intro x hx
    simp only [Set.mem_ofPred_eq]
    simp only [Set.mem_symmDiff, Set.mem_preimage] at hx
    rcases hx with ⟨h1, h2⟩ | ⟨h1, h2⟩
    · simp [act, h1, h2]
    · simp [act, h1, h2]
  exact sl4_ergodic_of_cocompact hSL4_right Γ hΓ_dense ρ E hE_meas hE_SL4

/-- Wrapper matching the exact `Part3_LatticeQuotient` interface signature. -/
theorem mautner_ergodic_of_cocompact
    {C : Type*} [Group C] [TopologicalSpace C] [IsTopologicalGroup C]
    [CompactSpace C] [T2Space C] [SecondCountableTopology C]
    [MeasurableSpace C] [BorelSpace C]
    [MeasurableSpace SL4] [BorelSpace SL4]
    [LocallyCompactSpace SL4] [PolishSpace SL4]
    (hSL4_gen : ∀ H : Subgroup SL4,
      (∀ (i j : Fin 4) (hij : i ≠ j) (c : ℝ),
        Matrix.SpecialLinearGroup.transvection hij c ∈ H) → H = ⊤)
    (hSL4_right : (MeasureTheory.Measure.haar : MeasureTheory.Measure SL4).IsMulRightInvariant)
    (Γ : Subgroup (SL4 × C)) [Countable Γ]
    [CompactSpace ((SL4 × C) ⧸ Γ)] [T2Space ((SL4 × C) ⧸ Γ)]
    [SecondCountableTopology ((SL4 × C) ⧸ Γ)]
    (hΓ_dense : Dense (Set.range (fun γ : Γ => γ.1.2)))
    (ρ : MeasureTheory.Measure ((SL4 × C) ⧸ Γ)) [MeasureTheory.IsProbabilityMeasure ρ]
    [MeasureTheory.SMulInvariantMeasure (SL4 × C) ((SL4 × C) ⧸ Γ) ρ]
    (_hρ_ac : MeasureTheory.Measure.map (QuotientGroup.mk : SL4 × C → (SL4 × C) ⧸ Γ)
      ((MeasureTheory.Measure.haar : MeasureTheory.Measure SL4).prod
        (MeasureTheory.Measure.haar : MeasureTheory.Measure C)) ≪ ρ)
    (E : Set ((SL4 × C) ⧸ Γ)) (hE_meas : MeasurableSet E)
    (hE_inv : ∀ t : ℝ, (fun x : (SL4 × C) ⧸ Γ =>
      (Matrix.SpecialLinearGroup.transvection (by decide : (0 : Fin 4) ≠ 3) t, (1 : C)) • x) ⁻¹' E = E) :
    ρ E = 0 ∨ ρ E = 1 :=
  mautner_ergodic_of_cocompact_core hSL4_gen hSL4_right Γ hΓ_dense ρ E hE_meas hE_inv

end PC674.Part4

end Part4_Section

section Part3_Section

/-!
# Part 3: Arithmetic Lattice, Compact Quotient X = (SL4 × C) ⧸ Γ, and Invariant Measure ρ

This file constructs:
1. The arithmetic lattice `Λ = L0(ℤ¹²) ⊂ ℝ¹²` and proves the arithmetic lower bound
   `1 ≤ |dwForm p₁| * ‖p₂‖²` for every nonzero `v ∈ ℤ¹²`, plus the integral invariants `J_int`, `B_int`.
2. The compact group `SO6`, the 12D representation `act12 : SL4 × SO6 →* M₁₂(ℝ)`, the discrete
   lattice stabilizer `Γ_H`, the compact closure `C = closure (π₂(Γ_H))`, `L = SL4 × C`, `Γ`,
   and proves `Γ` is discrete, closed, countable, and has dense projection to `C`.
3. Cocompactness (`CompactSpace (L ⧸ Γ)`) via Mahler's theorem (`Part2.mahler_bounded_basis`),
   discreteness of integer conjugations of `J_int` and `B_int`, finite-index `SL4` surjectivity
   (`Part1.exists_signFlip_mul_phiMat`, `Part1.exists_sl4_signFlip_conj`), and properness of
   `phiMat` (`Part1.phiMat_proper_bound`).
4. Explicit Borel fundamental domain `𝓕 ⊂ L`, piecewise-continuous measurable section `s : X → L`,
   and the `L`-invariant probability measure `ρ` on `X = L ⧸ Γ` with full support (`IsOpenPosMeasure ρ`)
   and `Measure.map QuotientGroup.mk μ_L ≪ ρ`.
5. The coset lattice `latticeSet : X → Set ((Fin 6 → ℝ) × (Fin 6 → ℝ))` with equivariance,
   arithmetic separation, Borel enumeration `h_enum`, open window hit `h_open_hit`, and basepoint
   `(e₃, e₃, z₀) ∈ latticeSet x₀`.
-/

namespace PC674.Part3

open scoped Matrix BigOperators Pointwise NNReal ENNReal
open MeasureTheory Filter Topology PC674.Part1 PC674.Part2

/-! ### Section 1: 12D Block Matrices, `kron3`, `L0`, `J_int`, `B_int`, and Arithmetic Bound -/

def split6 (u : Fin 12 → ℝ) : (Fin 6 → ℝ) × (Fin 6 → ℝ) :=
  (fun i => u ⟨i.1, by omega⟩, fun i => u ⟨i.1 + 6, by omega⟩)

def join6 (p : (Fin 6 → ℝ) × (Fin 6 → ℝ)) : Fin 12 → ℝ :=
  fun i => if h : i.1 < 6 then p.1 ⟨i.1, h⟩ else p.2 ⟨i.1 - 6, by omega⟩

lemma split6_join6 (p : (Fin 6 → ℝ) × (Fin 6 → ℝ)) : split6 (join6 p) = p := by
  ext i <;> simp [split6, join6]

lemma join6_split6 (u : Fin 12 → ℝ) : join6 (split6 u) = u := by
  ext i
  by_cases h : i.1 < 6
  · simp [join6, split6, h]
  · simp [join6, split6, h]
    congr 1; ext; dsimp; omega

lemma continuous_split6 : Continuous split6 := by
  refine Continuous.prodMk ?_ ?_ <;> exact continuous_pi fun i => continuous_apply _

lemma continuous_join6 : Continuous join6 := by
  refine continuous_pi fun i => ?_
  dsimp only [join6]
  split_ifs
  · exact (continuous_apply _).comp continuous_fst
  · exact (continuous_apply _).comp continuous_snd

def block12 (A B C D : Matrix (Fin 6) (Fin 6) ℝ) : Matrix (Fin 12) (Fin 12) ℝ :=
  Matrix.of fun i j =>
    if hi : i.1 < 6 then
      if hj : j.1 < 6 then A ⟨i.1, hi⟩ ⟨j.1, hj⟩ else B ⟨i.1, hi⟩ ⟨j.1 - 6, by omega⟩
    else
      if hj : j.1 < 6 then C ⟨i.1 - 6, by omega⟩ ⟨j.1, hj⟩ else D ⟨i.1 - 6, by omega⟩ ⟨j.1 - 6, by omega⟩

lemma fin12_sum_split {α : Type*} [AddCommMonoid α] (f : Fin 12 → α) :
    ∑ k : Fin 12, f k =
      (∑ k : Fin 6, f ⟨k.1, by omega⟩) + (∑ k : Fin 6, f ⟨k.1 + 6, by omega⟩) := by
  let e : Fin 6 ⊕ Fin 6 ≃ Fin 12 := finSumFinEquiv
  rw [← Equiv.sum_comp e, Fintype.sum_sum_type]
  congr 1 <;> refine Finset.sum_congr rfl fun k _ => ?_ <;> simp [e, finSumFinEquiv]

lemma fin12_sum_4_3 {α : Type*} [AddCommMonoid α] (f : Fin 12 → α) :
    ∑ k : Fin 12, f k =
      ∑ q : Fin 4, ∑ r : Fin 3, f ⟨3 * q.1 + r.1, by omega⟩ := by
  let e : Fin 4 × Fin 3 ≃ Fin 12 :=
    { toFun := fun p => ⟨3 * p.1.1 + p.2.1, by omega⟩
      invFun := fun k => (⟨k.1 / 3, by omega⟩, ⟨k.1 % 3, by omega⟩)
      left_inv := fun p => by ext <;> dsimp <;> omega
      right_inv := fun k => by ext; dsimp; omega }
  rw [← Equiv.sum_comp e, Fintype.sum_prod_type]
  rfl

lemma block12_mul (A B C D A' B' C' D' : Matrix (Fin 6) (Fin 6) ℝ) :
    block12 A B C D * block12 A' B' C' D' =
      block12 (A * A' + B * C') (A * B' + B * D') (C * A' + D * C') (C * B' + D * D') := by
  ext i j
  simp only [Matrix.mul_apply, fin12_sum_split]
  by_cases hi : i.1 < 6 <;> by_cases hj : j.1 < 6 <;>
    simp [block12, hi, hj, Matrix.mul_apply]

lemma block12_one : block12 (1 : Matrix (Fin 6) (Fin 6) ℝ) 0 0 1 = 1 := by
  ext i j
  by_cases hij : i = j
  · subst hij; by_cases hi : i.1 < 6 <;> simp [block12, hi]
  · by_cases hi : i.1 < 6 <;> by_cases hj : j.1 < 6
    · have hne : (⟨i.1, hi⟩ : Fin 6) ≠ ⟨j.1, hj⟩ := fun h =>
        hij (Fin.ext (by simpa using congrArg Fin.val h))
      simp [block12, hi, hj, hij, Matrix.one_apply_ne hne]
    · simp [block12, hi, hj, hij]
    · simp [block12, hi, hj, hij]
    · have hne : (⟨i.1 - 6, by omega⟩ : Fin 6) ≠ ⟨j.1 - 6, by omega⟩ := fun h =>
        hij (Fin.ext (by have := congrArg Fin.val h; dsimp at this; omega))
      simp [block12, hi, hj, hij, Matrix.one_apply_ne hne]

lemma block12_transpose (A B C D : Matrix (Fin 6) (Fin 6) ℝ) :
    (block12 A B C D)ᵀ = block12 Aᵀ Cᵀ Bᵀ Dᵀ := by
  ext i j
  by_cases hi : i.1 < 6 <;> by_cases hj : j.1 < 6 <;> simp [block12, hi, hj]

lemma block12_mulVec (A B C D : Matrix (Fin 6) (Fin 6) ℝ) (p1 p2 : Fin 6 → ℝ) :
    block12 A B C D *ᵥ join6 (p1, p2) = join6 (A *ᵥ p1 + B *ᵥ p2, C *ᵥ p1 + D *ᵥ p2) := by
  ext i
  simp only [Matrix.mulVec, dotProduct, fin12_sum_split]
  by_cases hi : i.1 < 6 <;> simp [block12, join6, hi, Matrix.mulVec, dotProduct]

lemma block12_det_diag (A D : Matrix (Fin 6) (Fin 6) ℝ) :
    (block12 A 0 0 D).det = A.det * D.det := by
  let e : Fin 6 ⊕ Fin 6 ≃ Fin 12 := finSumFinEquiv
  have hre : block12 A 0 0 D = Matrix.reindex e e (Matrix.fromBlocks A 0 0 D) := by
    ext i j
    simp only [Matrix.reindex_apply, Matrix.submatrix_apply]
    have hL : ∀ (k : Fin 12) (hk : k.1 < 6), e.symm k = Sum.inl ⟨k.1, hk⟩ := fun k hk => by
      rw [Equiv.symm_apply_eq]; ext; simp [e, finSumFinEquiv]
    have hR : ∀ (k : Fin 12) (hk : ¬k.1 < 6), e.symm k = Sum.inr ⟨k.1 - 6, by omega⟩ := fun k hk => by
      rw [Equiv.symm_apply_eq]; ext; simp [e, finSumFinEquiv]; omega
    by_cases hi : i.1 < 6 <;> by_cases hj : j.1 < 6
    · simp [block12, hi, hj, hL i hi, hL j hj]
    · simp [block12, hi, hj, hL i hi, hR j hj]
    · simp [block12, hi, hj, hR i hi, hL j hj]
    · simp [block12, hi, hj, hR i hi, hR j hj]
  rw [hre, Matrix.det_reindex_self, Matrix.det_fromBlocks_zero₂₁]

/-- Kronecker product `M ⊗ I₃` as a `12 × 12` matrix. -/
def kron3 {R : Type*} [Zero R] (M : Matrix (Fin 4) (Fin 4) R) : Matrix (Fin 12) (Fin 12) R :=
  Matrix.of fun i j =>
    if i.1 % 3 = j.1 % 3 then M ⟨i.1 / 3, by omega⟩ ⟨j.1 / 3, by omega⟩ else 0

lemma kron3_mul {R : Type*} [CommRing R] (M N : Matrix (Fin 4) (Fin 4) R) :
    kron3 M * kron3 N = kron3 (M * N) := by
  ext i j
  simp only [Matrix.mul_apply, fin12_sum_4_3, kron3, Matrix.of_apply]
  have hrem : ∀ (q : Fin 4) (r : Fin 3), (3 * q.1 + r.1) % 3 = r.1 := fun q r => by omega
  have hdiv : ∀ (q : Fin 4) (r : Fin 3), (3 * q.1 + r.1) / 3 = q.1 := fun q r => by omega
  by_cases hij : i.1 % 3 = j.1 % 3
  · rw [if_pos hij]
    simp only [hrem, hdiv]
    trans ∑ q : Fin 4, M ⟨i.1 / 3, by omega⟩ q * N q ⟨j.1 / 3, by omega⟩
    · refine Finset.sum_congr rfl fun q _ => ?_
      rw [Finset.sum_eq_single (⟨i.1 % 3, by omega⟩ : Fin 3)]
      · simp [hij]
      · intro r _ hr
        have hne : i.1 % 3 ≠ r.1 := fun h => hr (Fin.ext h.symm)
        simp [hne]
      · intro h; exact absurd (Finset.mem_univ _) h
    · rfl
  · rw [if_neg hij]
    refine Finset.sum_eq_zero fun q _ => Finset.sum_eq_zero fun r _ => ?_
    simp only [hrem]
    by_cases h1 : i.1 % 3 = r.1
    · have h2 : r.1 ≠ j.1 % 3 := fun h => hij (h1.trans h)
      simp [h1, h2]
    · simp [h1]

lemma kron3_one {R : Type*} [Zero R] [One R] :
    kron3 (1 : Matrix (Fin 4) (Fin 4) R) = 1 := by
  ext i j
  by_cases hij : i = j
  · subst hij; simp [kron3]
  · simp only [kron3, Matrix.of_apply, Matrix.one_apply_ne hij]
    split_ifs with hrem
    · have hne : (⟨i.1 / 3, by omega⟩ : Fin 4) ≠ ⟨j.1 / 3, by omega⟩ := fun h =>
        hij (Fin.ext (by have := congrArg Fin.val h; dsimp at this; omega))
      exact Matrix.one_apply_ne hne
    · rfl

lemma kron3_transpose {R : Type*} [Zero R] (M : Matrix (Fin 4) (Fin 4) R) :
    (kron3 M)ᵀ = kron3 Mᵀ := by
  ext i j
  simp only [Matrix.transpose_apply, kron3, Matrix.of_apply]
  by_cases h : j.1 % 3 = i.1 % 3
  · rw [if_pos h, if_pos h.symm]
  · rw [if_neg h, if_neg (Ne.symm h)]

lemma kron3_map {R S : Type*} [Zero R] [Zero S] (f : R → S) (hf : f 0 = 0)
    (M : Matrix (Fin 4) (Fin 4) R) :
    (kron3 M).map f = kron3 (M.map f) := by
  ext i j
  simp only [Matrix.map_apply, kron3, Matrix.of_apply]
  split_ifs <;> simp [hf]

/-- `s2 = √2` and `β = 2^(1/4)`. -/
noncomputable def s2 : ℝ := Real.sqrt 2
noncomputable def β : ℝ := Real.sqrt (Real.sqrt 2)

lemma s2_pos : 0 < s2 := Real.sqrt_pos.mpr (by norm_num)
lemma s2_ne : s2 ≠ 0 := ne_of_gt s2_pos
lemma s2_sq : s2 ^ 2 = 2 := Real.sq_sqrt (by norm_num)
lemma s2_mul_self : s2 * s2 = 2 := Real.mul_self_sqrt (by norm_num)

lemma β_pos : 0 < β := Real.sqrt_pos.mpr s2_pos
lemma β_ne : β ≠ 0 := ne_of_gt β_pos
lemma β_sq : β ^ 2 = s2 := Real.sq_sqrt (le_of_lt s2_pos)
lemma β_mul_self : β * β = s2 := Real.mul_self_sqrt (le_of_lt s2_pos)

noncomputable def L4 : Matrix (Fin 4) (Fin 4) ℝ :=
  !![1, s2, β, β * s2;
     1, s2, -β, -(β * s2);
     1, -s2, 0, 0;
     0, 0, β, -(β * s2)]

noncomputable def L4_inv : Matrix (Fin 4) (Fin 4) ℝ :=
  !![1 / 4, 1 / 4, 1 / 2, 0;
     1 / (4 * s2), 1 / (4 * s2), -(1 / (2 * s2)), 0;
     1 / (4 * β), -(1 / (4 * β)), 0, 1 / (2 * β);
     1 / (4 * β * s2), -(1 / (4 * β * s2)), 0, -(1 / (2 * β * s2))]

def J4_int : Matrix (Fin 4) (Fin 4) ℤ :=
  !![0, 2, 0, 0;
     1, 0, 0, 0;
     0, 0, 0, 2;
     0, 0, 1, 0]

noncomputable def J4_real : Matrix (Fin 4) (Fin 4) ℝ :=
  !![s2, 0, 0, 0;
     0, s2, 0, 0;
     0, 0, -s2, 0;
     0, 0, 0, -s2]

def B4_int : Matrix (Fin 4) (Fin 4) ℤ :=
  !![2, 0, 0, 0;
     0, 4, 0, 0;
     0, 0, 0, -4;
     0, 0, -4, 0]

noncomputable def B4_real : Matrix (Fin 4) (Fin 4) ℝ :=
  !![0, 1 / 2, 0, 0;
     1 / 2, 0, 0, 0;
     0, 0, 1, 0;
     0, 0, 0, 1]

lemma L4_mul_L4_inv : L4 * L4_inv = 1 := by
  have hs := s2_ne
  have hb := β_ne
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [L4, L4_inv, Matrix.mul_apply, Fin.sum_univ_four] <;>
    field_simp [hs, hb] <;> ring

lemma L4_inv_mul_L4 : L4_inv * L4 = 1 := mul_eq_one_comm.mp L4_mul_L4_inv

lemma L4_J4_comm : L4 * J4_int.map (Int.cast : ℤ → ℝ) = J4_real * L4 := by
  have hs := s2_sq
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [L4, J4_int, J4_real, Matrix.mul_apply, Fin.sum_univ_four] <;>
    ring_nf <;> simp [hs] <;> ring

lemma L4_B4_rel : L4ᵀ * B4_real * L4 = B4_int.map (Int.cast : ℤ → ℝ) := by
  have hs2 := s2_mul_self
  have hb2 := β_mul_self
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [L4, B4_real, B4_int, Matrix.mul_apply, Fin.sum_univ_four] <;>
    nlinarith

noncomputable def L0 : Matrix (Fin 12) (Fin 12) ℝ := kron3 L4
noncomputable def L0_inv : Matrix (Fin 12) (Fin 12) ℝ := kron3 L4_inv
def J_int : Matrix (Fin 12) (Fin 12) ℤ := kron3 J4_int
noncomputable def J_real : Matrix (Fin 12) (Fin 12) ℝ := kron3 J4_real
def B_int : Matrix (Fin 12) (Fin 12) ℤ := kron3 B4_int
noncomputable def B_real : Matrix (Fin 12) (Fin 12) ℝ := kron3 B4_real

lemma L0_mul_inv : L0 * L0_inv = 1 := by
  rw [L0, L0_inv, kron3_mul, L4_mul_L4_inv, kron3_one]

lemma L0_inv_mul : L0_inv * L0 = 1 := by
  rw [L0, L0_inv, kron3_mul, L4_inv_mul_L4, kron3_one]

lemma L0_det_ne_zero : L0.det ≠ 0 := by
  intro h0
  have h1 : (L0 * L0_inv).det = 1 := by rw [L0_mul_inv, Matrix.det_one]
  rw [Matrix.det_mul, h0, zero_mul] at h1
  norm_num at h1

lemma L0_J_comm : L0 * J_int.map (Int.cast : ℤ → ℝ) = J_real * L0 := by
  rw [L0, J_int, J_real, kron3_map _ Int.cast_zero, kron3_mul, kron3_mul, L4_J4_comm]

lemma L0_B_rel : L0ᵀ * B_real * L0 = B_int.map (Int.cast : ℤ → ℝ) := by
  rw [L0, B_real, B_int, kron3_transpose, kron3_mul, kron3_mul, kron3_map _ Int.cast_zero, L4_B4_rel]

lemma J_real_eq_block12 :
    J_real = block12 (s2 • (1 : Matrix (Fin 6) (Fin 6) ℝ)) 0 0 (-(s2 • 1)) := by
  ext i j
  by_cases hij : i = j
  · subst hij
    by_cases hi : i.1 < 6
    · have hd : i.1 / 3 = 0 ∨ i.1 / 3 = 1 := by omega
      rcases hd with h | h <;> simp [J_real, kron3, J4_real, block12, hi, h]
    · have hd : i.1 / 3 = 2 ∨ i.1 / 3 = 3 := by omega
      rcases hd with h | h <;> simp [J_real, kron3, J4_real, block12, hi, h]
  · simp only [J_real, kron3, Matrix.of_apply]
    have hL : (if i.1 % 3 = j.1 % 3 then J4_real ⟨i.1 / 3, by omega⟩ ⟨j.1 / 3, by omega⟩ else 0) = 0 := by
      split_ifs with hrem
      · have hne : (⟨i.1 / 3, by omega⟩ : Fin 4) ≠ ⟨j.1 / 3, by omega⟩ := fun h =>
          hij (Fin.ext (by have := congrArg Fin.val h; dsimp at this; omega))
        generalize ha : (⟨i.1 / 3, by omega⟩ : Fin 4) = a at hne ⊢
        generalize hb : (⟨j.1 / 3, by omega⟩ : Fin 4) = b at hne ⊢
        fin_cases a <;> fin_cases b <;> simp_all [J4_real]
      · rfl
    rw [hL]
    by_cases hi : i.1 < 6 <;> by_cases hj : j.1 < 6
    · have hne : (⟨i.1, hi⟩ : Fin 6) ≠ ⟨j.1, hj⟩ := fun h =>
        hij (Fin.ext (by simpa using congrArg Fin.val h))
      simp [block12, hi, hj, Matrix.one_apply_ne hne]
    · simp [block12, hi, hj]
    · simp [block12, hi, hj]
    · have hne : (⟨i.1 - 6, by omega⟩ : Fin 6) ≠ ⟨j.1 - 6, by omega⟩ := fun h =>
        hij (Fin.ext (by have := congrArg Fin.val h; dsimp at this; omega))
      simp [block12, hi, hj, Matrix.one_apply_ne hne]

lemma B_real_eq_block12 : B_real = block12 B6 0 0 1 := by
  have h6 : ∀ a b : Fin 6,
      (if a.1 % 3 = b.1 % 3 then B4_real ⟨a.1 / 3, by omega⟩ ⟨b.1 / 3, by omega⟩ else 0) =
        B6 a b := by
    intro a b; fin_cases a <;> fin_cases b <;> simp [B4_real, B6]
  ext i j
  by_cases hi : i.1 < 6 <;> by_cases hj : j.1 < 6
  · simpa [B_real, kron3, block12, hi, hj] using h6 ⟨i.1, hi⟩ ⟨j.1, hj⟩
  · simp only [B_real, kron3, block12, Matrix.of_apply, hi, hj, ↓reduceDIte, Matrix.zero_apply]
    split_ifs with hrem
    · have h1 : i.1 / 3 = 0 ∨ i.1 / 3 = 1 := by omega
      have h2 : j.1 / 3 = 2 ∨ j.1 / 3 = 3 := by omega
      rcases h1 with h1 | h1 <;> rcases h2 with h2 | h2 <;> simp [B4_real, h1, h2]
    · rfl
  · simp only [B_real, kron3, block12, Matrix.of_apply, hi, hj, ↓reduceDIte, Matrix.zero_apply]
    split_ifs with hrem
    · have h1 : i.1 / 3 = 2 ∨ i.1 / 3 = 3 := by omega
      have h2 : j.1 / 3 = 0 ∨ j.1 / 3 = 1 := by omega
      rcases h1 with h1 | h1 <;> rcases h2 with h2 | h2 <;> simp [B4_real, h1, h2]
    · rfl
  · simp only [B_real, kron3, block12, Matrix.of_apply, hi, hj, ↓reduceDIte]
    by_cases hij : i = j
    · subst hij
      have h1 : i.1 / 3 = 2 ∨ i.1 / 3 = 3 := by omega
      rcases h1 with h1 | h1 <;> simp [B4_real, h1]
    · have hne : (⟨i.1 - 6, by omega⟩ : Fin 6) ≠ ⟨j.1 - 6, by omega⟩ := fun h =>
        hij (Fin.ext (by have := congrArg Fin.val h; dsimp at this; omega))
      rw [Matrix.one_apply_ne hne]
      split_ifs with hrem
      · have h1 : i.1 / 3 = 2 ∨ i.1 / 3 = 3 := by omega
        have h2 : j.1 / 3 = 2 ∨ j.1 / 3 = 3 := by omega
        have hdiv_ne : i.1 / 3 ≠ j.1 / 3 := fun heq => hij (Fin.ext (by omega))
        rcases h1 with h1 | h1 <;> rcases h2 with h2 | h2 <;>
          first | exact absurd (h1.trans h2.symm) hdiv_ne | simp [B4_real, h1, h2]
      · rfl

lemma L0_mulVec_coord (v : Fin 12 → ℝ) (k : Fin 3) :
    (L0 *ᵥ v) ⟨k.1, by omega⟩ = v ⟨k.1, by omega⟩ + s2 * v ⟨k.1 + 3, by omega⟩ +
        β * v ⟨k.1 + 6, by omega⟩ + β * s2 * v ⟨k.1 + 9, by omega⟩ ∧
    (L0 *ᵥ v) ⟨k.1 + 3, by omega⟩ = v ⟨k.1, by omega⟩ + s2 * v ⟨k.1 + 3, by omega⟩ -
        β * v ⟨k.1 + 6, by omega⟩ - β * s2 * v ⟨k.1 + 9, by omega⟩ ∧
    (L0 *ᵥ v) ⟨k.1 + 6, by omega⟩ = v ⟨k.1, by omega⟩ - s2 * v ⟨k.1 + 3, by omega⟩ ∧
    (L0 *ᵥ v) ⟨k.1 + 9, by omega⟩ = β * v ⟨k.1 + 6, by omega⟩ - β * s2 * v ⟨k.1 + 9, by omega⟩ := by
  have hk : ∀ (q : Fin 4), (L0 *ᵥ v) ⟨3 * q.1 + k.1, by omega⟩ =
      ∑ p : Fin 4, L4 q p * v ⟨3 * p.1 + k.1, by omega⟩ := by
    intro q
    simp only [Matrix.mulVec, dotProduct, fin12_sum_4_3, L0, kron3, Matrix.of_apply]
    refine Finset.sum_congr rfl fun p _ => ?_
    rw [Finset.sum_eq_single k]
    · have h1 : (3 * q.1 + k.1) % 3 = (3 * p.1 + k.1) % 3 := by omega
      have h2 : (3 * q.1 + k.1) / 3 = q.1 := by omega
      have h3 : (3 * p.1 + k.1) / 3 = p.1 := by omega
      simp [h1, h2, h3]
    · intro r _ hr
      have hne : (3 * q.1 + k.1) % 3 ≠ (3 * p.1 + r.1) % 3 := by
        intro heq; apply hr; ext; omega
      rw [if_neg hne, zero_mul]
    · intro h; exact absurd (Finset.mem_univ _) h
  have hk0 := hk 0; have hk1 := hk 1; have hk2 := hk 2; have hk3 := hk 3
  simp [Fin.sum_univ_four, L4] at hk0 hk1 hk2 hk3
  have hv0 : (⟨3 * 0 + k.1, by omega⟩ : Fin 12) = ⟨k.1, by omega⟩ := Fin.ext (by dsimp; omega)
  have hv1 : (⟨3 * 1 + k.1, by omega⟩ : Fin 12) = ⟨k.1 + 3, by omega⟩ := Fin.ext (by dsimp; omega)
  have hv2 : (⟨3 * 2 + k.1, by omega⟩ : Fin 12) = ⟨k.1 + 6, by omega⟩ := Fin.ext (by dsimp; omega)
  have hv3 : (⟨3 * 3 + k.1, by omega⟩ : Fin 12) = ⟨k.1 + 9, by omega⟩ := Fin.ext (by dsimp; omega)
  have hv1' : (⟨3 + k.1, by omega⟩ : Fin 12) = ⟨k.1 + 3, by omega⟩ := Fin.ext (by dsimp; omega)
  have hv2' : (⟨6 + k.1, by omega⟩ : Fin 12) = ⟨k.1 + 6, by omega⟩ := Fin.ext (by dsimp; omega)
  have hv3' : (⟨9 + k.1, by omega⟩ : Fin 12) = ⟨k.1 + 9, by omega⟩ := Fin.ext (by dsimp; omega)
  have hval2 : (2 : Fin 4).1 = 2 := rfl
  have hval3 : (3 : Fin 4).1 = 3 := rfl
  simp only [hval2, hval3, hv0, hv1, hv2, hv3, hv1', hv2', hv3'] at hk0 hk1 hk2 hk3
  refine ⟨by linarith, by linarith, by linarith, by linarith⟩

lemma int_add_mul_sqrt2_eq_zero {a b : ℤ} (h : (a : ℝ) + (b : ℝ) * s2 = 0) : a = 0 ∧ b = 0 := by
  by_cases hb : b = 0
  · subst hb; simp only [Int.cast_zero, zero_mul, add_zero, Int.cast_eq_zero] at h; exact ⟨h, rfl⟩
  · exfalso
    have hbr : (b : ℝ) ≠ 0 := Int.cast_ne_zero.mpr hb
    have hrat : (-(a : ℚ) / (b : ℚ) : ℝ) = Real.sqrt 2 := by
      push_cast
      rw [div_eq_iff hbr]
      change -(a : ℝ) = s2 * (b : ℝ)
      linarith
    exact irrational_sqrt_two ⟨-(a : ℚ) / (b : ℚ), by simpa using hrat⟩

/-- Arithmetic lower bound on `Λ = L0(ℤ¹²)`: for every nonzero `v ∈ ℤ¹²`,
`|dwForm p₁| * ‖p₂‖² ≥ 1`. -/
theorem arith_bound_L0 (v : Fin 12 → ℤ) (hv : v ≠ 0) :
    let u := L0 *ᵥ (fun i => (v i : ℝ))
    1 ≤ |dwForm (split6 u).1| * (∑ i : Fin 6, ((split6 u).2 i) ^ 2) := by
  intro u
  let a : Fin 3 → ℤ := fun k => v ⟨k.1, by omega⟩
  let b : Fin 3 → ℤ := fun k => v ⟨k.1 + 3, by omega⟩
  let c : Fin 3 → ℤ := fun k => v ⟨k.1 + 6, by omega⟩
  let e : Fin 3 → ℤ := fun k => v ⟨k.1 + 9, by omega⟩
  let r : ℤ := ∑ k : Fin 3, ((a k) ^ 2 + 2 * (b k) ^ 2 - 4 * (c k) * (e k))
  let s : ℤ := ∑ k : Fin 3, (2 * (a k) * (b k) - (c k) ^ 2 - 2 * (e k) ^ 2)
  have hcoord : ∀ k : Fin 3,
      u ⟨k.1, by omega⟩ = (a k : ℝ) + s2 * (b k : ℝ) + β * (c k : ℝ) + β * s2 * (e k : ℝ) ∧
      u ⟨k.1 + 3, by omega⟩ = (a k : ℝ) + s2 * (b k : ℝ) - β * (c k : ℝ) - β * s2 * (e k : ℝ) ∧
      u ⟨k.1 + 6, by omega⟩ = (a k : ℝ) - s2 * (b k : ℝ) ∧
      u ⟨k.1 + 9, by omega⟩ = β * (c k : ℝ) - β * s2 * (e k : ℝ) :=
    fun k => L0_mulVec_coord (fun i => (v i : ℝ)) k
  have hdw : dwForm (split6 u).1 = (r : ℝ) + (s : ℝ) * s2 := by
    have hterm : ∀ k : Fin 3,
        u ⟨k.1, by omega⟩ * u ⟨k.1 + 3, by omega⟩ =
          ((a k : ℝ) ^ 2 + 2 * (b k : ℝ) ^ 2 - 4 * (c k : ℝ) * (e k : ℝ)) +
            (2 * (a k : ℝ) * (b k : ℝ) - (c k : ℝ) ^ 2 - 2 * (e k : ℝ) ^ 2) * s2 := by
      intro k
      obtain ⟨h0, h1, _, _⟩ := hcoord k
      rw [h0, h1]
      ring_nf
      rw [s2_sq, β_sq]
      ring_nf
      rw [s2_sq]
      ring
    simp only [dwForm, dot3, dPart, wPart, split6, r, s]
    push_cast
    rw [Finset.sum_mul, ← Finset.sum_add_distrib]
    exact Finset.sum_congr rfl fun k _ => hterm k
  have hz : ∑ i : Fin 6, ((split6 u).2 i) ^ 2 = (r : ℝ) - (s : ℝ) * s2 := by
    have hsplit : ∑ i : Fin 6, ((split6 u).2 i) ^ 2 =
        ∑ k : Fin 3, (u ⟨k.1 + 6, by omega⟩ ^ 2 + u ⟨k.1 + 9, by omega⟩ ^ 2) := by
      rw [Fin.sum_univ_six, Fin.sum_univ_three]
      simp [split6]; ring
    have hterm : ∀ k : Fin 3,
        u ⟨k.1 + 6, by omega⟩ ^ 2 + u ⟨k.1 + 9, by omega⟩ ^ 2 =
          ((a k : ℝ) ^ 2 + 2 * (b k : ℝ) ^ 2 - 4 * (c k : ℝ) * (e k : ℝ)) -
            (2 * (a k : ℝ) * (b k : ℝ) - (c k : ℝ) ^ 2 - 2 * (e k : ℝ) ^ 2) * s2 := by
      intro k
      obtain ⟨_, _, h2, h3⟩ := hcoord k
      rw [h2, h3]
      ring_nf
      rw [s2_sq, β_sq]
      ring_nf
      rw [s2_sq]
      ring
    rw [hsplit]
    simp only [r, s]
    push_cast
    rw [Finset.sum_mul, ← Finset.sum_sub_distrib]
    exact Finset.sum_congr rfl fun k _ => hterm k
  have hz_pos : 0 < ∑ i : Fin 6, ((split6 u).2 i) ^ 2 := by
    by_contra hle
    have hzero : ∑ i : Fin 6, ((split6 u).2 i) ^ 2 = 0 :=
      le_antisymm (not_lt.mp hle) (Finset.sum_nonneg fun _ _ => sq_nonneg _)
    have hall : ∀ i : Fin 6, (split6 u).2 i = 0 := fun i => by
      have hi : ((split6 u).2 i) ^ 2 = 0 :=
        (Finset.sum_eq_zero_iff_of_nonneg fun _ _ => sq_nonneg _).mp hzero i (Finset.mem_univ i)
      exact sq_eq_zero_iff.mp hi
    apply hv; ext idx
    let k : Fin 3 := ⟨idx.1 % 3, by omega⟩
    obtain ⟨_, _, h2, h3⟩ := hcoord k
    have hz2 : u ⟨k.1 + 6, by omega⟩ = 0 := hall ⟨k.1, by omega⟩
    have hz3 : u ⟨k.1 + 9, by omega⟩ = 0 := hall ⟨k.1 + 3, by omega⟩
    rw [hz2] at h2
    rw [hz3] at h3
    have hab : a k = 0 ∧ b k = 0 := by
      have h' : ((a k : ℝ) + ((-b k : ℤ) : ℝ) * s2) = 0 := by push_cast; linarith
      obtain ⟨ha, hnb⟩ := int_add_mul_sqrt2_eq_zero h'
      exact ⟨ha, neg_eq_zero.mp hnb⟩
    have hce : c k = 0 ∧ e k = 0 := by
      have h' : β * ((c k : ℝ) + ((-e k : ℤ) : ℝ) * s2) = 0 := by push_cast; linarith
      have h'' := (mul_eq_zero.mp h').resolve_left β_ne
      obtain ⟨hc, hne⟩ := int_add_mul_sqrt2_eq_zero h''
      exact ⟨hc, neg_eq_zero.mp hne⟩
    have hq : idx.1 / 3 = 0 ∨ idx.1 / 3 = 1 ∨ idx.1 / 3 = 2 ∨ idx.1 / 3 = 3 := by omega
    rcases hq with hq | hq | hq | hq
    · have : idx = ⟨k.1, by omega⟩ := Fin.ext (by dsimp [k]; omega); rw [this]; exact hab.1
    · have : idx = ⟨k.1 + 3, by omega⟩ := Fin.ext (by dsimp [k]; omega); rw [this]; exact hab.2
    · have : idx = ⟨k.1 + 6, by omega⟩ := Fin.ext (by dsimp [k]; omega); rw [this]; exact hce.1
    · have : idx = ⟨k.1 + 9, by omega⟩ := Fin.ext (by dsimp [k]; omega); rw [this]; exact hce.2
  have hnorm_ne : r ^ 2 - 2 * s ^ 2 ≠ 0 := by
    intro h0
    have hmul : ((r : ℝ) + (s : ℝ) * s2) * ((r : ℝ) - (s : ℝ) * s2) = 0 := by
      have : ((r : ℝ) + (s : ℝ) * s2) * ((r : ℝ) - (s : ℝ) * s2) = (r : ℝ) ^ 2 - 2 * (s : ℝ) ^ 2 := by
        ring_nf; rw [s2_sq]
      rw [this]
      exact_mod_cast h0
    have hplus : (r : ℝ) + (s : ℝ) * s2 = 0 := by
      rcases mul_eq_zero.mp hmul with h | h
      · exact h
      · linarith
    obtain ⟨hr, hs⟩ := int_add_mul_sqrt2_eq_zero hplus
    rw [hr, hs] at hz
    simp at hz
    linarith
  have hnorm_ge : (1 : ℝ) ≤ |((r ^ 2 - 2 * s ^ 2 : ℤ) : ℝ)| := by
    have h1 : (1 : ℤ) ≤ |r ^ 2 - 2 * s ^ 2| := Int.one_le_abs hnorm_ne
    exact_mod_cast h1
  have hprod : ((r ^ 2 - 2 * s ^ 2 : ℤ) : ℝ) =
      dwForm (split6 u).1 * (∑ i : Fin 6, ((split6 u).2 i) ^ 2) := by
    rw [hdw, hz]
    push_cast
    have := s2_sq
    nlinarith
  rw [hprod, abs_mul, abs_of_pos hz_pos] at hnorm_ge
  exact hnorm_ge

/-! ### Section 2: `SO6`, `act12`, Discrete Lattice `Γ_H`, Compact Closure `C`, `L = SL4 × C`, `Γ` -/

abbrev SO6 := Matrix.specialOrthogonalGroup (Fin 6) ℝ

instance instSecondCountableMatrix6 : SecondCountableTopology (Matrix (Fin 6) (Fin 6) ℝ) :=
  inferInstanceAs (SecondCountableTopology (Fin 6 → Fin 6 → ℝ))

instance instPolishMatrix6 : PolishSpace (Matrix (Fin 6) (Fin 6) ℝ) :=
  inferInstanceAs (PolishSpace (Fin 6 → Fin 6 → ℝ))

lemma so6_mul_transpose (k : SO6) : k.1 * k.1ᵀ = 1 :=
  (Matrix.mem_orthogonalGroup_iff (Fin 6) ℝ).mp (Matrix.mem_specialOrthogonalGroup_iff.mp k.2).1

lemma so6_transpose_mul (k : SO6) : k.1ᵀ * k.1 = 1 :=
  (Matrix.mem_orthogonalGroup_iff' (Fin 6) ℝ).mp (Matrix.mem_specialOrthogonalGroup_iff.mp k.2).1

lemma so6_det (k : SO6) : k.1.det = 1 :=
  (Matrix.mem_specialOrthogonalGroup_iff.mp k.2).2

lemma isClosed_SO6 : IsClosed (SO6 : Set (Matrix (Fin 6) (Fin 6) ℝ)) := by
  have h1 : (SO6 : Set (Matrix (Fin 6) (Fin 6) ℝ)) =
      {k | k * kᵀ = 1} ∩ {k | k.det = 1} := by
    ext k
    simp [SO6, Matrix.mem_specialOrthogonalGroup_iff, Matrix.mem_orthogonalGroup_iff]
  rw [h1]
  exact (isClosed_eq (continuous_id.mul continuous_id.matrix_transpose) continuous_const).inter
    (isClosed_eq continuous_id.matrix_det continuous_const)

instance : CompactSpace SO6 := by
  have hbdd : (SO6 : Set (Matrix (Fin 6) (Fin 6) ℝ)) ⊆
      Set.pi Set.univ fun i => Set.pi Set.univ fun j => Set.Icc (-1 : ℝ) 1 := by
    intro k hk i _ j _
    have hmul : k * kᵀ = 1 := so6_mul_transpose ⟨k, hk⟩
    have hii : ∑ c : Fin 6, k i c ^ 2 = 1 := by
      have h := congr_fun (congr_fun hmul i) i
      simpa [Matrix.mul_apply, sq] using h
    have hsq : k i j ^ 2 ≤ 1 := by
      rw [← hii]
      exact Finset.single_le_sum (fun _ _ => sq_nonneg _) (Finset.mem_univ j)
    exact abs_le.mp (by nlinarith [abs_nonneg (k i j), sq_abs (k i j)])
  have hcomp_box : IsCompact (Set.pi Set.univ fun _ : Fin 6 => Set.pi Set.univ fun _ : Fin 6 => Set.Icc (-1 : ℝ) 1) :=
    isCompact_univ_pi fun _ => isCompact_univ_pi fun _ => isCompact_Icc
  exact isCompact_iff_compactSpace.mp (hcomp_box.of_isClosed_subset isClosed_SO6 hbdd)

instance : IsTopologicalGroup SO6 := by
  refine { continuous_mul := ?_, continuous_inv := ?_ }
  · exact Continuous.subtype_mk
      ((continuous_subtype_val.comp continuous_fst).mul (continuous_subtype_val.comp continuous_snd)) _
  · have hinv : (fun k : SO6 => (k⁻¹ : SO6).1) = fun k : SO6 => k.1ᵀ := by
      ext k i j
      have h1 : k.1 * (k⁻¹).1 = 1 := congrArg Subtype.val (mul_inv_cancel k)
      have h2 : k.1ᵀ * k.1 = 1 := so6_transpose_mul k
      have h3 : (k⁻¹).1 = k.1ᵀ := by
        calc (k⁻¹).1 = (k.1ᵀ * k.1) * (k⁻¹).1 := by rw [h2, Matrix.one_mul]
          _ = k.1ᵀ * (k.1 * (k⁻¹).1) := by rw [Matrix.mul_assoc]
          _ = k.1ᵀ := by rw [h1, Matrix.mul_one]
      rw [h3]
    exact Continuous.subtype_mk (hinv ▸ continuous_subtype_val.matrix_transpose) _

instance : SecondCountableTopology SO6 :=
  Topology.IsInducing.secondCountableTopology Topology.IsInducing.subtypeVal
instance : T2Space SO6 := inferInstance
instance : PolishSpace SO6 := isClosed_SO6.polishSpace

noncomputable def act12 : (SL4 × SO6) →* Matrix (Fin 12) (Fin 12) ℝ where
  toFun h := block12 (phiMat h.1) 0 0 h.2.1
  map_one' := by simp [phiMat_one, block12_one]
  map_mul' h₁ h₂ := by
    simp [phiMat_mul, block12_mul]

lemma continuous_act12 : Continuous act12 := by
  refine continuous_pi fun i => continuous_pi fun j => ?_
  change Continuous fun h : SL4 × SO6 => (block12 (phiMat h.1) 0 0 h.2.1) i j
  simp only [block12, Matrix.of_apply]
  split_ifs
  · exact ((continuous_apply _).comp ((continuous_apply _).comp (continuous_phiMat.comp continuous_fst)))
  · exact continuous_const
  · exact continuous_const
  · exact ((continuous_apply _).comp ((continuous_apply _).comp
      ((continuous_subtype_val (p := fun k : Matrix (Fin 6) (Fin 6) ℝ => k ∈ SO6)).comp continuous_snd)))

lemma act12_det (h : SL4 × SO6) : (act12 h).det = 1 := by
  simp only [act12, MonoidHom.coe_mk, OneHom.coe_mk, block12_det_diag, phiMat_det, so6_det, one_mul]

lemma act12_comm_J_real (h : SL4 × SO6) : act12 h * J_real = J_real * act12 h := by
  rw [J_real_eq_block12]
  simp only [act12, MonoidHom.coe_mk, OneHom.coe_mk, block12_mul]
  simp [Matrix.mul_smul]

lemma act12_preserves_B_real (h : SL4 × SO6) : (act12 h)ᵀ * B_real * act12 h = B_real := by
  rw [B_real_eq_block12]
  simp only [act12, MonoidHom.coe_mk, OneHom.coe_mk, block12_transpose, block12_mul]
  simp [phiMat_preserves_B6, so6_transpose_mul]

lemma act12_preserves_arith (h : SL4 × SO6) (v : Fin 12 → ℤ) (hv : v ≠ 0) :
    let u := act12 h *ᵥ (L0 *ᵥ (fun i => (v i : ℝ)))
    1 ≤ |dwForm (split6 u).1| * (∑ i : Fin 6, ((split6 u).2 i) ^ 2) := by
  intro u
  set u0 := L0 *ᵥ (fun i => (v i : ℝ))
  have hu : u = join6 (phiMat h.1 *ᵥ (split6 u0).1, h.2.1 *ᵥ (split6 u0).2) := by
    change block12 (phiMat h.1) 0 0 h.2.1 *ᵥ u0 = _
    conv_lhs => rw [← join6_split6 u0]
    rw [block12_mulVec]
    simp
  have hsp : split6 u = (phiMat h.1 *ᵥ (split6 u0).1, h.2.1 *ᵥ (split6 u0).2) := by
    rw [hu, split6_join6]
  rw [hsp]
  dsimp only
  rw [phiMat_preserves_dwForm]
  have hnorm : ∑ i : Fin 6, (h.2.1 *ᵥ (split6 u0).2) i ^ 2 = ∑ i : Fin 6, (split6 u0).2 i ^ 2 := by
    have hk : h.2.1ᵀ * h.2.1 = 1 := so6_transpose_mul h.2
    have hdot : (h.2.1 *ᵥ (split6 u0).2) ⬝ᵥ (h.2.1 *ᵥ (split6 u0).2) =
        (split6 u0).2 ⬝ᵥ (split6 u0).2 := by
      rw [Matrix.dotProduct_mulVec, ← Matrix.vecMul_transpose, Matrix.vecMul_vecMul, hk,
        Matrix.vecMul_one]
    simpa [dotProduct, sq] using hdot
  rw [hnorm]
  exact arith_bound_L0 v hv

lemma act12_lower_norm (h : SL4 × SO6) (v : Fin 12 → ℤ) (hv : v ≠ 0) :
    1 ≤ Real.sqrt (∑ i : Fin 12, ((act12 h * L0) *ᵥ (fun j => (v j : ℝ))) i ^ 2) := by
  set u := (act12 h * L0) *ᵥ (fun j => (v j : ℝ))
  have hu_eq : u = act12 h *ᵥ (L0 *ᵥ (fun j => (v j : ℝ))) := by
    simp [u, Matrix.mulVec_mulVec]
  have harith := act12_preserves_arith h v hv
  rw [← hu_eq] at harith
  set p1 := (split6 u).1
  set p2 := (split6 u).2
  have hsum : ∑ i : Fin 12, u i ^ 2 = (∑ i : Fin 6, p1 i ^ 2) + (∑ i : Fin 6, p2 i ^ 2) := by
    rw [fin12_sum_split]; rfl
  have hdw_le : |dwForm p1| ≤ (∑ i : Fin 6, p1 i ^ 2) := by
    have h3 : ∑ i : Fin 6, p1 i ^ 2 =
        ∑ k : Fin 3, (dPart p1 k ^ 2 + wPart p1 k ^ 2) := by
      rw [Fin.sum_univ_six, Fin.sum_univ_three]
      simp [dPart, wPart]; ring
    rw [h3, dwForm, dot3]
    calc |∑ k : Fin 3, dPart p1 k * wPart p1 k|
        ≤ ∑ k : Fin 3, |dPart p1 k * wPart p1 k| := Finset.abs_sum_le_sum_abs _ _
      _ ≤ ∑ k : Fin 3, (dPart p1 k ^ 2 + wPart p1 k ^ 2) := by
          refine Finset.sum_le_sum fun k _ => ?_
          rw [abs_mul]
          nlinarith [sq_nonneg (|dPart p1 k| - |wPart p1 k|), sq_abs (dPart p1 k), sq_abs (wPart p1 k)]
  have hp1_nn : 0 ≤ ∑ i : Fin 6, p1 i ^ 2 := Finset.sum_nonneg fun _ _ => sq_nonneg _
  have hp2_nn : 0 ≤ ∑ i : Fin 6, p2 i ^ 2 := Finset.sum_nonneg fun _ _ => sq_nonneg _
  have hge1 : 1 ≤ ∑ i : Fin 12, u i ^ 2 := by
    have hprod : 1 ≤ (∑ i : Fin 6, p1 i ^ 2) * (∑ i : Fin 6, p2 i ^ 2) :=
      le_trans harith (mul_le_mul_of_nonneg_right hdw_le hp2_nn)
    rw [hsum]
    nlinarith [sq_nonneg ((∑ i : Fin 6, p1 i ^ 2) - (∑ i : Fin 6, p2 i ^ 2))]
  calc (1 : ℝ) = Real.sqrt 1 := Real.sqrt_one.symm
    _ ≤ Real.sqrt (∑ i : Fin 12, u i ^ 2) := Real.sqrt_le_sqrt hge1

/-- The lattice stabilizer `Γ_H ≤ SL4 × SO6`. -/
def Γ_H : Subgroup (SL4 × SO6) where
  carrier := {h | ∃ M : Matrix (Fin 12) (Fin 12) ℤ, M.det = 1 ∧
    act12 h * L0 = L0 * M.map (Int.cast : ℤ → ℝ)}
  one_mem' := ⟨1, Matrix.det_one, by simp⟩
  mul_mem' := by
    rintro h₁ h₂ ⟨M₁, hM₁, heq₁⟩ ⟨M₂, hM₂, heq₂⟩
    refine ⟨M₁ * M₂, by rw [Matrix.det_mul, hM₁, hM₂, mul_one], ?_⟩
    rw [map_mul, Matrix.mul_assoc, heq₂, ← Matrix.mul_assoc, heq₁, Matrix.mul_assoc]
    congr 1
    exact (Matrix.map_mul (L := M₁) (M := M₂) (f := Int.castRingHom ℝ)).symm
  inv_mem' := by
    rintro h ⟨M, hM, heq⟩
    refine ⟨M.adjugate, by rw [Matrix.det_adjugate, hM, one_pow], ?_⟩
    have hMadj : M * M.adjugate = 1 := by rw [Matrix.mul_adjugate, hM, one_smul]
    have hMadj_r : M.map (Int.cast : ℤ → ℝ) * M.adjugate.map (Int.cast : ℤ → ℝ) = 1 := by
      change M.map (Int.castRingHom ℝ) * M.adjugate.map (Int.castRingHom ℝ) = 1
      rw [← Matrix.map_mul, hMadj]
      ext i j; by_cases hij : i = j
      · subst hij; simp
      · simp [hij]
    have hinv : act12 h⁻¹ * act12 h = 1 := by rw [← map_mul, inv_mul_cancel, map_one]
    calc act12 h⁻¹ * L0
        = act12 h⁻¹ * (L0 * (M.map (Int.cast : ℤ → ℝ) * M.adjugate.map (Int.cast : ℤ → ℝ))) := by
            rw [hMadj_r, Matrix.mul_one]
      _ = act12 h⁻¹ * ((act12 h * L0) * M.adjugate.map (Int.cast : ℤ → ℝ)) := by
            rw [← Matrix.mul_assoc L0, ← heq]
      _ = (act12 h⁻¹ * act12 h) * L0 * M.adjugate.map (Int.cast : ℤ → ℝ) := by
            simp only [Matrix.mul_assoc]
      _ = L0 * M.adjugate.map (Int.cast : ℤ → ℝ) := by
            rw [hinv, Matrix.one_mul]

/-- Discreteness of `Γ_H` at the identity. -/
lemma exists_open_nhds_one_Γ_H :
    ∃ U_H : Set (SL4 × SO6), IsOpen U_H ∧ (1 : SL4 × SO6) ∈ U_H ∧
      ∀ h ∈ U_H, h ∈ Γ_H → h = 1 := by
  let U_H : Set (SL4 × SO6) :=
    {h | (∀ i j : Fin 12, |(L0_inv * act12 h * L0 - 1) i j| < 1 / 2) ∧
         (∀ i j : Fin 4, |h.1.1 i j - (1 : Matrix (Fin 4) (Fin 4) ℝ) i j| < 1)}
  refine ⟨U_H, ?_, ?_, ?_⟩
  · have h1 : IsOpen {h : SL4 × SO6 | ∀ i j : Fin 12, |(L0_inv * act12 h * L0 - 1) i j| < 1 / 2} := by
      have : {h : SL4 × SO6 | ∀ i j : Fin 12, |(L0_inv * act12 h * L0 - 1) i j| < 1 / 2} =
          ⋂ i : Fin 12, ⋂ j : Fin 12, {h : SL4 × SO6 | |(L0_inv * act12 h * L0 - 1) i j| < 1 / 2} := by
        ext h; simp
      rw [this]
      refine isOpen_iInter_of_finite fun i => isOpen_iInter_of_finite fun j => ?_
      have hcont : Continuous fun h : SL4 × SO6 => |(L0_inv * act12 h * L0 - 1) i j| :=
        continuous_abs.comp (((continuous_apply j).comp ((continuous_apply i).comp
          (((continuous_const.mul continuous_act12).mul continuous_const).sub continuous_const))))
      exact isOpen_lt hcont continuous_const
    have h2 : IsOpen {h : SL4 × SO6 | ∀ i j : Fin 4, |h.1.1 i j - (1 : Matrix (Fin 4) (Fin 4) ℝ) i j| < 1} := by
      have : {h : SL4 × SO6 | ∀ i j : Fin 4, |h.1.1 i j - (1 : Matrix (Fin 4) (Fin 4) ℝ) i j| < 1} =
          ⋂ i : Fin 4, ⋂ j : Fin 4, {h : SL4 × SO6 | |h.1.1 i j - (1 : Matrix (Fin 4) (Fin 4) ℝ) i j| < 1} := by
        ext h; simp
      rw [this]
      refine isOpen_iInter_of_finite fun i => isOpen_iInter_of_finite fun j => ?_
      have hcont : Continuous fun h : SL4 × SO6 => |h.1.1 i j - (1 : Matrix (Fin 4) (Fin 4) ℝ) i j| := by
        have h1 : Continuous fun h : SL4 × SO6 => h.1.1 i j :=
          (continuous_apply j).comp ((continuous_apply i).comp
            (Matrix.SpecialLinearGroup.isClosedEmbedding_val.continuous.comp continuous_fst))
        exact continuous_abs.comp (h1.sub continuous_const)
      exact isOpen_lt hcont continuous_const
    exact h1.inter h2
  · refine ⟨fun i j => ?_, fun i j => ?_⟩
    · simp [L0_inv_mul]
    · simp
  · rintro h ⟨h1, h2⟩ ⟨M, _, hM⟩
    have hMeq : L0_inv * act12 h * L0 = M.map (Int.cast : ℤ → ℝ) := by
      rw [Matrix.mul_assoc, hM, ← Matrix.mul_assoc, L0_inv_mul, Matrix.one_mul]
    have hM1 : M = 1 := by
      ext i j
      have hij := h1 i j
      rw [hMeq] at hij
      simp only [Matrix.sub_apply, Matrix.map_apply] at hij
      have hcast : ((M i j - (1 : Matrix (Fin 12) (Fin 12) ℤ) i j : ℤ) : ℝ) =
          (M i j : ℝ) - (1 : Matrix (Fin 12) (Fin 12) ℝ) i j := by
        by_cases h' : i = j
        · subst h'; simp
        · simp [h']
      have hlt : |((M i j - (1 : Matrix (Fin 12) (Fin 12) ℤ) i j : ℤ) : ℝ)| < (1 : ℝ) := by
        rw [hcast]; linarith
      have hdiff : |(M i j - (1 : Matrix (Fin 12) (Fin 12) ℤ) i j : ℤ)| < 1 := by
        exact_mod_cast hlt
      have hzero : M i j - (1 : Matrix (Fin 12) (Fin 12) ℤ) i j = 0 := by
        rw [abs_lt] at hdiff; omega
      omega
    have hact1 : act12 h = 1 := by
      have hM1r : M.map (Int.cast : ℤ → ℝ) = 1 := by
        rw [hM1]; ext i j; by_cases hij : i = j
        · subst hij; simp
        · simp [hij]
      calc act12 h = (act12 h * L0) * L0_inv := by rw [Matrix.mul_assoc, L0_mul_inv, Matrix.mul_one]
        _ = (L0 * 1) * L0_inv := by rw [hM, hM1r]
        _ = 1 := by rw [Matrix.mul_one, L0_mul_inv]
    have hphi1 : phiMat h.1 = 1 := by
      ext i j
      have := congr_fun (congr_fun hact1 ⟨i.1, by omega⟩) ⟨j.1, by omega⟩
      by_cases hij : i = j
      · subst hij; simpa [act12, block12] using this
      · have hne : (⟨i.1, by omega⟩ : Fin 12) ≠ ⟨j.1, by omega⟩ := fun hc =>
          hij (Fin.ext (by simpa using congrArg Fin.val hc))
        simpa [act12, block12, Matrix.one_apply_ne hne, Matrix.one_apply_ne hij] using this
    have hk1 : h.2 = 1 := by
      apply Subtype.ext; ext i j
      have := congr_fun (congr_fun hact1 ⟨i.1 + 6, by omega⟩) ⟨j.1 + 6, by omega⟩
      by_cases hij : i = j
      · subst hij; simpa [act12, block12] using this
      · have hne : (⟨i.1 + 6, by omega⟩ : Fin 12) ≠ ⟨j.1 + 6, by omega⟩ := fun hc =>
          hij (Fin.ext (by have := congrArg Fin.val hc; dsimp at this; omega))
        simpa [act12, block12, Matrix.one_apply_ne hne, Matrix.one_apply_ne hij] using this
    have hA1 : h.1 = 1 := by
      rcases (phiMat_eq_one_iff h.1).mp hphi1 with hpos | hneg
      · exact Subtype.ext hpos
      · exfalso
        have h00 := h2 0 0
        rw [hneg] at h00
        simp at h00
        norm_num at h00
    exact Prod.ext hA1 hk1

/-- The compact closure `C = closure (π₂(Γ_H)) ≤ SO6`. -/
def C : Subgroup SO6 := (Γ_H.map (MonoidHom.snd SL4 SO6)).topologicalClosure

instance : IsClosed (C : Set SO6) := isClosed_closure
instance : CompactSpace C := isCompact_iff_compactSpace.mp (isClosed_closure.isCompact)
instance : IsTopologicalGroup C := inferInstance
instance : T2Space C := inferInstance
instance : SecondCountableTopology C :=
  Topology.IsInducing.secondCountableTopology Topology.IsInducing.subtypeVal
instance : PolishSpace C := (isClosed_closure : IsClosed (C : Set SO6)).polishSpace

abbrev L := SL4 × C

def embedL : L →* SL4 × SO6 := MonoidHom.prodMap (MonoidHom.id SL4) C.subtype

lemma continuous_embedL : Continuous embedL :=
  continuous_fst.prodMk (continuous_subtype_val.comp continuous_snd)

def Γ : Subgroup L := Γ_H.comap embedL

lemma hΓ_dense : Dense (Set.range (fun γ : Γ => γ.1.2)) := by
  rw [dense_iff_closure_eq]
  ext c
  simp only [Set.mem_univ, iff_true]
  have hc : c.1 ∈ closure ((Γ_H.map (MonoidHom.snd SL4 SO6) : Set SO6)) := c.2
  rw [mem_closure_iff] at hc ⊢
  intro U hU hcU
  rw [isOpen_induced_iff] at hU
  obtain ⟨V, hV, rfl⟩ := hU
  obtain ⟨k, hkV, hkΓ⟩ := hc V hV hcU
  obtain ⟨⟨A, k'⟩, hAkΓ, rfl⟩ := hkΓ
  have hkC : k' ∈ C := subset_closure ⟨(A, k'), hAkΓ, rfl⟩
  refine ⟨⟨k', hkC⟩, hkV, ⟨⟨(A, ⟨k', hkC⟩), hAkΓ⟩, rfl⟩⟩

lemma exists_open_nhds_one_disjoint_Γ :
    ∃ U0 : Set L, IsOpen U0 ∧ (1 : L) ∈ U0 ∧ IsCompact (closure U0) ∧
      ∀ a ∈ U0, ∀ b ∈ U0, a⁻¹ * b ∈ Γ → a = b := by
  obtain ⟨U_H, hU_H_open, h1U_H, hU_H_inj⟩ := exists_open_nhds_one_Γ_H
  obtain ⟨K, hK_comp, hK_nhds⟩ := exists_compact_mem_nhds (1 : L)
  have hcont : Continuous (fun p : L × L => embedL (p.1⁻¹ * p.2)) :=
    continuous_embedL.comp ((continuous_inv.comp continuous_fst).mul continuous_snd)
  have hpre : (fun p : L × L => embedL (p.1⁻¹ * p.2)) ⁻¹' U_H ∈ 𝓝 ((1 : L), (1 : L)) :=
    (hU_H_open.preimage hcont).mem_nhds (by
      show embedL ((1 : L)⁻¹ * (1 : L)) ∈ U_H
      rw [inv_one, mul_one, map_one]
      exact h1U_H)
  rw [nhds_prod_eq, Filter.mem_prod_iff] at hpre
  obtain ⟨V₁, hV₁, V₂, hV₂, hVsub⟩ := hpre
  have hW : V₁ ∩ V₂ ∩ K ∈ 𝓝 (1 : L) := Filter.inter_mem (Filter.inter_mem hV₁ hV₂) hK_nhds
  obtain ⟨U0, hU0_sub, hU0_open, h1U0⟩ := mem_nhds_iff.mp hW
  refine ⟨U0, hU0_open, h1U0, ?_, ?_⟩
  · exact hK_comp.of_isClosed_subset isClosed_closure
      (closure_minimal (hU0_sub.trans Set.inter_subset_right) hK_comp.isClosed)
  · intro a ha b hb hab
    have ha1 : a ∈ V₁ := (hU0_sub ha).1.1
    have hb2 : b ∈ V₂ := (hU0_sub hb).1.2
    have hmem : (a, b) ∈ (fun p : L × L => embedL (p.1⁻¹ * p.2)) ⁻¹' U_H :=
      hVsub ⟨ha1, hb2⟩
    have hmem' : embedL (a⁻¹ * b) ∈ U_H := hmem
    have h1 : embedL (a⁻¹ * b) = 1 := hU_H_inj _ hmem' hab
    have hab1 : a⁻¹ * b = 1 := by
      apply Prod.ext
      · simpa [embedL] using congrArg Prod.fst h1
      · exact Subtype.ext (by simpa [embedL] using congrArg Prod.snd h1)
    exact (inv_mul_eq_one.mp hab1)

instance isClosed_Γ : IsClosed (Γ : Set L) := by
  obtain ⟨U0, hU0_open, h1U0, _, hU0_disj⟩ := exists_open_nhds_one_disjoint_Γ
  rw [← isOpen_compl_iff, isOpen_iff_mem_nhds]
  intro x hx
  have hopen_xU : IsOpen ((fun y : L => x * y) '' U0) :=
    (Homeomorph.mulLeft x).isOpenMap _ hU0_open
  by_cases hhit : ∃ γ ∈ Γ, γ ∈ (fun y : L => x * y) '' U0
  · obtain ⟨γ, hγΓ, u, huU, hxu⟩ := hhit
    have hne : x ≠ γ := fun h => hx (h ▸ hγΓ)
    have hU_minus : IsOpen (((fun y : L => x * y) '' U0) \ {γ}) :=
      hopen_xU.sdiff isClosed_singleton
    refine Filter.mem_of_superset (hU_minus.mem_nhds ⟨⟨1, h1U0, mul_one x⟩, hne⟩) ?_
    rintro y ⟨⟨v, hvU, rfl⟩, hyγ⟩ hyΓ
    dsimp only at hxu hyγ hyΓ
    have hdiff : u⁻¹ * v ∈ Γ := by
      have : u⁻¹ * v = (x * u)⁻¹ * (x * v) := by group
      rw [this, hxu]
      exact Γ.mul_mem (Γ.inv_mem hγΓ) hyΓ
    have huv : u = v := hU0_disj u huU v hvU hdiff
    exact hyγ (Set.mem_singleton_iff.mpr (by rw [← huv, hxu]))
  · push Not at hhit
    refine Filter.mem_of_superset (hopen_xU.mem_nhds ⟨1, h1U0, mul_one x⟩) ?_
    intro y hy hyΓ
    exact hhit y hyΓ hy

instance discreteTopology_Γ : DiscreteTopology Γ := by
  obtain ⟨U0, hU0_open, h1U0, _, hU0_disj⟩ := exists_open_nhds_one_disjoint_Γ
  rw [discreteTopology_iff_isOpen_singleton]
  intro γ
  have hopen : IsOpen ((fun y : L => γ.1 * y) '' U0) :=
    (Homeomorph.mulLeft γ.1).isOpenMap _ hU0_open
  rw [isOpen_induced_iff]
  refine ⟨(fun y : L => γ.1 * y) '' U0, hopen, ?_⟩
  ext δ
  simp only [Set.mem_preimage, Set.mem_singleton_iff]
  constructor
  · rintro ⟨u, huU, hEq⟩
    dsimp only at hEq
    have huΓ : u ∈ Γ := by
      have : u = γ.1⁻¹ * δ.1 := by rw [← hEq]; group
      rw [this]; exact Γ.mul_mem (Γ.inv_mem γ.2) δ.2
    have hu1 : (1 : L) = u := hU0_disj 1 h1U0 u huU (by simpa using huΓ)
    exact Subtype.ext (by rw [← hEq, ← hu1, mul_one])
  · intro h; subst h; exact ⟨1, h1U0, mul_one _⟩

instance countable_Γ : Countable Γ :=
  countable_of_Lindelof_of_discrete

abbrev X := L ⧸ Γ

/-! ### Section 3: Cocompactness (`CompactSpace X`) -/

lemma int_mat_tendsto_eventually_const (F : ℕ → Matrix (Fin 12) (Fin 12) ℤ)
    (Q : Matrix (Fin 12) (Fin 12) ℝ)
    (hF : Tendsto (fun n => (F n).map (Int.cast : ℤ → ℝ)) atTop (𝓝 Q)) :
    ∃ N : ℕ, ∀ n ≥ N, F n = F N := by
  have hcoord : ∀ i j : Fin 12, ∃ N : ℕ, ∀ n ≥ N, |(F n i j : ℝ) - Q i j| < 1 / 4 := by
    intro i j
    have h1 : Tendsto (fun n => (F n i j : ℝ)) atTop (𝓝 (Q i j)) :=
      ((continuous_apply j).comp (continuous_apply i)).continuousAt.tendsto.comp hF
    rw [Metric.tendsto_atTop] at h1
    obtain ⟨N, hN⟩ := h1 (1 / 4) (by norm_num)
    exact ⟨N, fun n hn => by simpa [Real.dist_eq] using hN n hn⟩
  choose N_ij hN_ij using hcoord
  let N : ℕ := Finset.univ.sup fun p : Fin 12 × Fin 12 => N_ij p.1 p.2
  refine ⟨N, fun n hn => ?_⟩
  ext i j
  have hle : N_ij i j ≤ N := Finset.le_sup (f := fun p : Fin 12 × Fin 12 => N_ij p.1 p.2)
    (Finset.mem_univ (i, j))
  have h1 := hN_ij i j n (le_trans hle hn)
  have h2 := hN_ij i j N hle
  have hlt : |((F n i j - F N i j : ℤ) : ℝ)| < (1 : ℝ) := by
    push_cast
    have htri : |(F n i j : ℝ) - (F N i j : ℝ)| ≤ |(F n i j : ℝ) - Q i j| + |(F N i j : ℝ) - Q i j| := by
      have : (F n i j : ℝ) - (F N i j : ℝ) = ((F n i j : ℝ) - Q i j) - ((F N i j : ℝ) - Q i j) := by ring
      rw [this]; exact abs_sub _ _
    linarith
  have hltZ : |F n i j - F N i j| < 1 := by exact_mod_cast hlt
  rw [abs_lt] at hltZ
  omega

lemma comm_J_real_block12 (D : Matrix (Fin 12) (Fin 12) ℝ) (hD : D * J_real = J_real * D) :
    ∃ g k : Matrix (Fin 6) (Fin 6) ℝ, D = block12 g 0 0 k := by
  let g : Matrix (Fin 6) (Fin 6) ℝ := Matrix.of fun i j => D ⟨i.1, by omega⟩ ⟨j.1, by omega⟩
  let k : Matrix (Fin 6) (Fin 6) ℝ := Matrix.of fun i j => D ⟨i.1 + 6, by omega⟩ ⟨j.1 + 6, by omega⟩
  have hJdiag : J_real = Matrix.diagonal (fun i : Fin 12 => if i.1 < 6 then s2 else -s2) := by
    rw [J_real_eq_block12]
    ext i j
    by_cases hij : i = j
    · subst hij; by_cases hi : i.1 < 6 <;> simp [block12, hi]
    · by_cases hi : i.1 < 6 <;> by_cases hj : j.1 < 6
      · have hne : (⟨i.1, hi⟩ : Fin 6) ≠ ⟨j.1, hj⟩ := fun h =>
          hij (Fin.ext (by simpa using congrArg Fin.val h))
        simp [block12, hi, hj, hij, Matrix.one_apply_ne hne]
      · simp [block12, hi, hj, hij]
      · simp [block12, hi, hj, hij]
      · have hne : (⟨i.1 - 6, by omega⟩ : Fin 6) ≠ ⟨j.1 - 6, by omega⟩ := fun h =>
          hij (Fin.ext (by have := congrArg Fin.val h; dsimp at this; omega))
        simp [block12, hi, hj, hij, Matrix.one_apply_ne hne]
  refine ⟨g, k, ?_⟩
  ext i j
  have hij := congr_fun (congr_fun hD i) j
  rw [hJdiag, Matrix.mul_diagonal, Matrix.diagonal_mul] at hij
  by_cases hi : i.1 < 6 <;> by_cases hj : j.1 < 6
  · simp [block12, g, hi, hj]
  · simp only [hi, hj, ↓reduceIte] at hij
    have h0 : D i j = 0 := by
      have : (2 * s2) * D i j = 0 := by linarith
      exact (mul_eq_zero.mp this).resolve_left (mul_ne_zero (by norm_num) s2_ne)
    simp [block12, hi, hj, h0]
  · simp only [hi, hj, ↓reduceIte] at hij
    have h0 : D i j = 0 := by
      have : (2 * s2) * D i j = 0 := by linarith
      exact (mul_eq_zero.mp this).resolve_left (mul_ne_zero (by norm_num) s2_ne)
    simp [block12, hi, hj, h0]
  · simp only [block12, k, Matrix.of_apply, hi, hj, ↓reduceDIte]
    congr 1 <;> ext <;> dsimp <;> omega

lemma preserves_B_real_of_block12 (g k : Matrix (Fin 6) (Fin 6) ℝ)
    (h : (block12 g 0 0 k)ᵀ * B_real * block12 g 0 0 k = B_real) :
    gᵀ * B6 * g = B6 ∧ kᵀ * k = 1 := by
  rw [B_real_eq_block12, block12_transpose, block12_mul, block12_mul] at h
  simp only [Matrix.transpose_zero, Matrix.mul_zero, Matrix.zero_mul, add_zero, zero_add,
    Matrix.mul_one] at h
  constructor
  · ext i j
    have := congr_fun (congr_fun h ⟨i.1, by omega⟩) ⟨j.1, by omega⟩
    simpa [block12] using this
  · ext i j
    have h1 := congr_fun (congr_fun h ⟨i.1 + 6, by omega⟩) ⟨j.1 + 6, by omega⟩
    simp only [block12, Matrix.of_apply, show ¬(i.1 + 6 < 6) by omega,
      show ¬(j.1 + 6 < 6) by omega, ↓reduceDIte] at h1
    have hi : (⟨i.1 + 6 - 6, by omega⟩ : Fin 6) = i := Fin.ext (by dsimp; omega)
    have hj : (⟨j.1 + 6 - 6, by omega⟩ : Fin 6) = j := Fin.ext (by dsimp; omega)
    rwa [hi, hj] at h1

lemma exists_subseq_of_finite_color {α : Type*} [Finite α] (f : ℕ → α) :
    ∃ (c : α) (ψ : ℕ → ℕ), StrictMono ψ ∧ ∀ m, f (ψ m) = c := by
  obtain ⟨c, hc⟩ := Finite.exists_infinite_fiber f
  have hinf : (f ⁻¹' {c}).Infinite := Set.infinite_coe_iff.mp hc
  refine ⟨c, Nat.nth (fun n => n ∈ f ⁻¹' {c}), Nat.nth_strictMono hinf, fun m => ?_⟩
  exact Nat.nth_mem_of_infinite hinf m

lemma matrix_int_cast_mul {n : ℕ} (A B : Matrix (Fin n) (Fin n) ℤ) :
    (A * B).map (Int.cast : ℤ → ℝ) = A.map (Int.cast : ℤ → ℝ) * B.map (Int.cast : ℤ → ℝ) :=
  Matrix.map_mul (f := Int.castRingHom ℝ)

lemma matrix_int_cast_transpose {n : ℕ} (A : Matrix (Fin n) (Fin n) ℤ) :
    Aᵀ.map (Int.cast : ℤ → ℝ) = (A.map (Int.cast : ℤ → ℝ))ᵀ := by
  ext i j; simp

lemma matrix_int_cast_one {n : ℕ} :
    (1 : Matrix (Fin n) (Fin n) ℤ).map (Int.cast : ℤ → ℝ) = 1 := by
  ext i j; by_cases h : i = j
  · subst h; simp
  · simp [h]

lemma continuous_matrix_adjugate {n : ℕ} :
    Continuous (Matrix.adjugate : Matrix (Fin n) (Fin n) ℝ → Matrix (Fin n) (Fin n) ℝ) := by
  refine continuous_pi fun i => continuous_pi fun j => ?_
  have heq : (fun A : Matrix (Fin n) (Fin n) ℝ => A.adjugate i j) =
      fun A => (A.updateRow j (Pi.single i 1)).det := by
    ext A; exact Matrix.adjugate_apply A i j
  rw [heq]
  refine Continuous.matrix_det ?_
  refine continuous_pi fun r => continuous_pi fun c => ?_
  simp only [Matrix.updateRow_apply]
  split_ifs
  · exact continuous_const
  · exact (continuous_apply c).comp (continuous_apply r)

instance instFirstCountableMatrix12 : FirstCountableTopology (Matrix (Fin 12) (Fin 12) ℝ) :=
  inferInstanceAs (FirstCountableTopology (Fin 12 → Fin 12 → ℝ))

instance instFirstCountableMatrix4 : FirstCountableTopology (Matrix (Fin 4) (Fin 4) ℝ) :=
  inferInstanceAs (FirstCountableTopology (Fin 4 → Fin 4 → ℝ))

/-- Helper for cocompactness: given any sequence `h : ℕ → L`, extract a strictly increasing
subsequence `idx` and lattice elements `γ : ℕ → Γ` such that `act12 (embedL (h (idx r) * γ r))`
converges in `M₁₂(ℝ)`. -/
lemma exists_convergent_act12_coset (h : ℕ → L) :
    ∃ (idx : ℕ → ℕ) (γ : ℕ → Γ) (A_lim : Matrix (Fin 12) (Fin 12) ℝ),
      StrictMono idx ∧
      Tendsto (fun r => act12 (embedL (h (idx r) * (γ r).1))) atTop (𝓝 A_lim) := by
  obtain ⟨R, _, hMahler⟩ :=
    mahler_bounded_basis 12 (by omega) 1 |L0.det| one_pos (abs_pos.mpr L0_det_ne_zero)
  have hM_exists : ∀ n : ℕ, ∃ M : Matrix (Fin 12) (Fin 12) ℤ, M.det = 1 ∧
      ∀ i j : Fin 12, |(act12 (embedL (h n)) * L0 * M.map (Int.cast : ℤ → ℝ)) i j| ≤ R := by
    intro n
    have hPdet : (act12 (embedL (h n)) * L0).det = L0.det := by
      rw [Matrix.det_mul, act12_det, one_mul]
    exact hMahler (act12 (embedL (h n)) * L0)
      (by rw [hPdet]; exact L0_det_ne_zero)
      (by rw [hPdet])
      (fun z hz => act12_lower_norm (embedL (h n)) z hz)
  choose M hM_det hM_bdd using hM_exists
  let Q : ℕ → Matrix (Fin 12) (Fin 12) ℝ :=
    fun n => act12 (embedL (h n)) * L0 * (M n).map (Int.cast : ℤ → ℝ)
  have hQ_det : ∀ n, (Q n).det = L0.det := fun n => by
    have hMr : ((M n).map (Int.cast : ℤ → ℝ)).det = 1 := by
      have := (Int.castRingHom ℝ).map_det (M n)
      simpa [hM_det n] using this.symm
    simp only [Q, Matrix.det_mul, act12_det, one_mul, hMr, mul_one]
  let box12 : Set (Matrix (Fin 12) (Fin 12) ℝ) :=
    Set.pi Set.univ fun _ => Set.pi Set.univ fun _ => Set.Icc (-R) R
  have hbox12 : IsCompact box12 :=
    isCompact_univ_pi fun _ => isCompact_univ_pi fun _ => isCompact_Icc
  have hQ_mem : ∀ n, Q n ∈ box12 := fun n i _ j _ => abs_le.mp (hM_bdd n i j)
  obtain ⟨Q_lim, _, φ, hφ_mono, hQ_lim⟩ := hbox12.tendsto_subseq hQ_mem
  have hQ_inv_eq : ∀ n, ((L0.det)⁻¹ • (Q n).adjugate) * Q n = 1 := fun n => by
    rw [Matrix.smul_mul, Matrix.adjugate_mul, hQ_det n, smul_smul,
      inv_mul_cancel₀ L0_det_ne_zero, one_smul]
  have hM_adj_mul : ∀ n, (M n).adjugate * M n = 1 := fun n => by
    rw [Matrix.adjugate_mul, hM_det n, one_smul]
  have hM_mul_adj : ∀ n, M n * (M n).adjugate = 1 := fun n => by
    rw [Matrix.mul_adjugate, hM_det n, one_smul]
  let S_int : ℕ → Matrix (Fin 12) (Fin 12) ℤ := fun n => (M (φ n)).adjugate * J_int * M (φ n)
  let T_int : ℕ → Matrix (Fin 12) (Fin 12) ℤ := fun n => (M (φ n))ᵀ * B_int * M (φ n)
  have hS_eq : ∀ n, (S_int n).map (Int.cast : ℤ → ℝ) =
      ((L0.det)⁻¹ • (Q (φ n)).adjugate) * J_real * Q (φ n) := by
    intro n
    have hQJ : Q (φ n) * (S_int n).map (Int.cast : ℤ → ℝ) = J_real * Q (φ n) := by
      simp only [S_int, Q, matrix_int_cast_mul]
      calc act12 (embedL (h (φ n))) * L0 * (M (φ n)).map Int.cast *
            ((M (φ n)).adjugate.map Int.cast * J_int.map Int.cast * (M (φ n)).map Int.cast)
          = act12 (embedL (h (φ n))) * L0 *
              (((M (φ n)).map Int.cast * (M (φ n)).adjugate.map Int.cast) *
                J_int.map Int.cast) * (M (φ n)).map Int.cast := by simp only [Matrix.mul_assoc]
        _ = act12 (embedL (h (φ n))) * (L0 * J_int.map Int.cast) * (M (φ n)).map Int.cast := by
              rw [← matrix_int_cast_mul, hM_mul_adj, matrix_int_cast_one, Matrix.one_mul]
              simp only [Matrix.mul_assoc]
        _ = (act12 (embedL (h (φ n))) * J_real) * L0 * (M (φ n)).map Int.cast := by
              rw [L0_J_comm]; simp only [Matrix.mul_assoc]
        _ = J_real * (act12 (embedL (h (φ n))) * L0 * (M (φ n)).map Int.cast) := by
              rw [act12_comm_J_real]; simp only [Matrix.mul_assoc]
    calc (S_int n).map (Int.cast : ℤ → ℝ)
        = (((L0.det)⁻¹ • (Q (φ n)).adjugate) * Q (φ n)) * (S_int n).map Int.cast := by
            rw [hQ_inv_eq, Matrix.one_mul]
      _ = ((L0.det)⁻¹ • (Q (φ n)).adjugate) * (Q (φ n) * (S_int n).map Int.cast) := by
            rw [Matrix.mul_assoc]
      _ = ((L0.det)⁻¹ • (Q (φ n)).adjugate) * J_real * Q (φ n) := by
            rw [hQJ, Matrix.mul_assoc]
  have hT_eq : ∀ n, (T_int n).map (Int.cast : ℤ → ℝ) = (Q (φ n))ᵀ * B_real * Q (φ n) := by
    intro n
    simp only [T_int, Q, matrix_int_cast_mul, matrix_int_cast_transpose, Matrix.transpose_mul]
    calc ((M (φ n)).map (Int.cast : ℤ → ℝ))ᵀ * B_int.map Int.cast * (M (φ n)).map Int.cast
        = ((M (φ n)).map (Int.cast : ℤ → ℝ))ᵀ * (L0ᵀ * B_real * L0) * (M (φ n)).map Int.cast := by
            rw [← L0_B_rel]
      _ = ((M (φ n)).map (Int.cast : ℤ → ℝ))ᵀ * L0ᵀ * ((act12 (embedL (h (φ n))))ᵀ * B_real *
            act12 (embedL (h (φ n)))) * L0 * (M (φ n)).map Int.cast := by
            rw [act12_preserves_B_real]; simp only [Matrix.mul_assoc]
      _ = ((M (φ n)).map (Int.cast : ℤ → ℝ))ᵀ * (L0ᵀ * (act12 (embedL (h (φ n))))ᵀ) * B_real *
            (act12 (embedL (h (φ n))) * L0 * (M (φ n)).map Int.cast) := by
            simp only [Matrix.mul_assoc]
  have hS_lim : Tendsto (fun n => (S_int n).map (Int.cast : ℤ → ℝ)) atTop
      (𝓝 (((L0.det)⁻¹ • Q_lim.adjugate) * J_real * Q_lim)) := by
    simp_rw [hS_eq]
    have hcont : ∀ c : ℝ, Continuous fun M : Matrix (Fin 12) (Fin 12) ℝ => (c • M.adjugate) * J_real * M := by
      intro c
      have hsmul : Continuous fun M : Matrix (Fin 12) (Fin 12) ℝ => c • M.adjugate :=
        continuous_pi fun i => continuous_pi fun j =>
          continuous_const.mul (((continuous_apply j).comp (continuous_apply i)).comp
            continuous_matrix_adjugate)
      exact (hsmul.mul continuous_const).mul continuous_id
    exact (hcont (L0.det)⁻¹).continuousAt.tendsto.comp hQ_lim
  have hT_lim : Tendsto (fun n => (T_int n).map (Int.cast : ℤ → ℝ)) atTop
      (𝓝 (Q_limᵀ * B_real * Q_lim)) := by
    simp_rw [hT_eq]
    have hcont : Continuous fun M : Matrix (Fin 12) (Fin 12) ℝ => Mᵀ * B_real * M :=
      (continuous_id.matrix_transpose.mul continuous_const).mul continuous_id
    exact hcont.continuousAt.tendsto.comp hQ_lim
  obtain ⟨N1, hN1⟩ := int_mat_tendsto_eventually_const S_int _ hS_lim
  obtain ⟨N2, hN2⟩ := int_mat_tendsto_eventually_const T_int _ hT_lim
  let N := max N1 N2
  have hSN : ∀ m : ℕ, S_int (m + N) = S_int N := fun m => by
    rw [hN1 (m + N) (by omega), hN1 N (le_max_left _ _)]
  have hTN : ∀ m : ℕ, T_int (m + N) = T_int N := fun m => by
    rw [hN2 (m + N) (by omega), hN2 N (le_max_right _ _)]
  let K : ℕ → Matrix (Fin 12) (Fin 12) ℤ := fun m => M (φ (m + N)) * (M (φ N)).adjugate
  let D : ℕ → Matrix (Fin 12) (Fin 12) ℝ := fun m => L0 * (K m).map (Int.cast : ℤ → ℝ) * L0_inv
  have hK_det : ∀ m, (K m).det = 1 := fun m => by
    simp [K, Matrix.det_mul, Matrix.det_adjugate, hM_det]
  have hK_J : ∀ m, K m * J_int = J_int * K m := fun m => by
    have h1 := hSN m
    simp only [S_int] at h1
    calc K m * J_int
        = M (φ (m + N)) * ((M (φ N)).adjugate * J_int * M (φ N)) * (M (φ N)).adjugate := by
            simp only [K, Matrix.mul_assoc]; rw [hM_mul_adj, Matrix.mul_one]
      _ = M (φ (m + N)) * ((M (φ (m + N))).adjugate * J_int * M (φ (m + N))) *
            (M (φ N)).adjugate := by rw [← h1]
      _ = (M (φ (m + N)) * (M (φ (m + N))).adjugate) * J_int *
            (M (φ (m + N)) * (M (φ N)).adjugate) := by simp only [Matrix.mul_assoc]
      _ = J_int * K m := by rw [hM_mul_adj, Matrix.one_mul]
  have hK_B : ∀ m, (K m)ᵀ * B_int * K m = B_int := fun m => by
    have h1 := hTN m
    simp only [T_int] at h1
    have hMT : (M (φ N)).adjugateᵀ * (M (φ N))ᵀ = 1 := by
      rw [← Matrix.transpose_mul, hM_mul_adj, Matrix.transpose_one]
    calc (K m)ᵀ * B_int * K m
        = (M (φ N)).adjugateᵀ * ((M (φ (m + N)))ᵀ * B_int * M (φ (m + N))) *
            (M (φ N)).adjugate := by simp only [K, Matrix.transpose_mul, Matrix.mul_assoc]
      _ = (M (φ N)).adjugateᵀ * ((M (φ N))ᵀ * B_int * M (φ N)) *
            (M (φ N)).adjugate := by rw [h1]
      _ = ((M (φ N)).adjugateᵀ * (M (φ N))ᵀ) * B_int *
            (M (φ N) * (M (φ N)).adjugate) := by simp only [Matrix.mul_assoc]
      _ = B_int := by rw [hMT, hM_mul_adj, Matrix.one_mul, Matrix.mul_one]
  have hD_block : ∀ m, ∃ (s1 s2 : Bool) (A' : SL4) (k : Matrix (Fin 6) (Fin 6) ℝ),
      D m = block12 (signFlip s1 s2 * phiMat A') 0 0 k ∧ kᵀ * k = 1 := by
    intro m
    have hDJ : D m * J_real = J_real * D m := by
      calc D m * J_real
          = L0 * (K m).map Int.cast * (L0_inv * J_real) := by simp only [D, Matrix.mul_assoc]
        _ = L0 * ((K m).map Int.cast * J_int.map Int.cast) * L0_inv := by
              have hinvJ : L0_inv * J_real = J_int.map (Int.cast : ℤ → ℝ) * L0_inv := by
                calc L0_inv * J_real = L0_inv * (J_real * (L0 * L0_inv)) := by rw [L0_mul_inv, Matrix.mul_one]
                  _ = L0_inv * (L0 * J_int.map Int.cast) * L0_inv := by
                        rw [← Matrix.mul_assoc J_real, ← L0_J_comm]; simp only [Matrix.mul_assoc]
                  _ = J_int.map Int.cast * L0_inv := by rw [← Matrix.mul_assoc L0_inv, L0_inv_mul, Matrix.one_mul]
              rw [hinvJ]; simp only [Matrix.mul_assoc]
        _ = L0 * (J_int.map Int.cast * (K m).map Int.cast) * L0_inv := by
              rw [← matrix_int_cast_mul, hK_J m, matrix_int_cast_mul]
        _ = (L0 * J_int.map Int.cast) * (K m).map Int.cast * L0_inv := by simp only [Matrix.mul_assoc]
        _ = J_real * D m := by rw [L0_J_comm]; simp only [D, Matrix.mul_assoc]
    have hDB : (D m)ᵀ * B_real * D m = B_real := by
      have hL0T : L0_invᵀ * L0ᵀ = 1 := by rw [← Matrix.transpose_mul, L0_mul_inv, Matrix.transpose_one]
      calc (D m)ᵀ * B_real * D m
          = L0_invᵀ * ((K m)ᵀ * B_int * K m).map (Int.cast : ℤ → ℝ) * L0_inv := by
              simp only [D, Matrix.transpose_mul, matrix_int_cast_mul, matrix_int_cast_transpose,
                ← L0_B_rel, Matrix.mul_assoc]
        _ = L0_invᵀ * (L0ᵀ * B_real * L0) * L0_inv := by rw [hK_B m, L0_B_rel]
        _ = (L0_invᵀ * L0ᵀ) * B_real * (L0 * L0_inv) := by simp only [Matrix.mul_assoc]
        _ = B_real := by rw [hL0T, L0_mul_inv, Matrix.one_mul, Matrix.mul_one]
    obtain ⟨g, k, hDgk⟩ := comm_J_real_block12 (D m) hDJ
    rw [hDgk] at hDB
    obtain ⟨hgB6, hkO6⟩ := preserves_B_real_of_block12 g k hDB
    obtain ⟨s1, s2, A', hg_eq⟩ := exists_signFlip_mul_phiMat g hgB6
    exact ⟨s1, s2, A', k, by rw [hDgk, hg_eq], hkO6⟩
  choose s1 s2 A' k hD_eq hk_orth using hD_block
  have hk_det_pm : ∀ m, (k m).det = 1 ∨ (k m).det = -1 := fun m => by
    have hsq : (k m).det * (k m).det = 1 := by
      have := congrArg Matrix.det (hk_orth m)
      simpa [Matrix.det_mul, Matrix.det_transpose] using this
    exact mul_self_eq_one_iff.mp hsq
  let color : ℕ → Bool × Bool × Bool := fun m => (s1 m, s2 m, decide ((k m).det = 1))
  obtain ⟨⟨c1, c2, c3⟩, ψ, hψ_mono, hcolor⟩ := exists_subseq_of_finite_color color
  have hs1_eq : ∀ r, s1 (ψ r) = c1 := fun r => congrArg Prod.fst (hcolor r)
  have hs2_eq : ∀ r, s2 (ψ r) = c2 := fun r => congrArg (fun p => p.2.1) (hcolor r)
  have hkdet_eq : ∀ r, (k (ψ r)).det = (k (ψ 0)).det := fun r => by
    have hr := congrArg (fun p => p.2.2) (hcolor r)
    have h0 := congrArg (fun p => p.2.2) (hcolor 0)
    have hdec : decide ((k (ψ r)).det = 1) = decide ((k (ψ 0)).det = 1) := hr.trans h0.symm
    rcases hk_det_pm (ψ r) with h1 | h1 <;> rcases hk_det_pm (ψ 0) with h2 | h2
    · exact h1.trans h2.symm
    · simp [h1, h2] at hdec; norm_num at hdec
    · simp [h1, h2] at hdec; norm_num at hdec
    · exact h1.trans h2.symm
  have hγ_exists : ∀ r : ℕ, ∃ γ : Γ,
      act12 (embedL γ.1) = D (ψ r) * (L0 * (K (ψ 0)).adjugate.map (Int.cast : ℤ → ℝ) * L0_inv) := by
    intro r
    let m := ψ r
    let m0 := ψ 0
    have hD0_inv : D m0 * (L0 * (K m0).adjugate.map (Int.cast : ℤ → ℝ) * L0_inv) = 1 := by
      have hKa : K m0 * (K m0).adjugate = 1 := by rw [Matrix.mul_adjugate, hK_det m0, one_smul]
      calc D m0 * (L0 * (K m0).adjugate.map Int.cast * L0_inv)
          = L0 * ((K m0).map Int.cast * ((L0_inv * L0) * (K m0).adjugate.map Int.cast)) * L0_inv := by
              simp only [D, Matrix.mul_assoc]
        _ = L0 * (K m0 * (K m0).adjugate).map (Int.cast : ℤ → ℝ) * L0_inv := by
              rw [L0_inv_mul, Matrix.one_mul, ← matrix_int_cast_mul (K m0) (K m0).adjugate]
        _ = 1 := by rw [hKa, matrix_int_cast_one, Matrix.mul_one, L0_mul_inv]
    have hblock0_inv :
        block12 (phiMat (A' m0)⁻¹ * signFlip c1 c2) 0 0 (k m0)ᵀ * D m0 = 1 := by
      rw [hD_eq m0, hs1_eq 0, hs2_eq 0, block12_mul]
      have hphi_inv : phiMat (A' m0)⁻¹ * (signFlip c1 c2 * signFlip c1 c2) * phiMat (A' m0) = 1 := by
        rw [signFlip_mul_self, Matrix.mul_one, ← phiMat_mul, inv_mul_cancel, phiMat_one]
      have h1 : (phiMat (A' m0)⁻¹ * signFlip c1 c2) * (signFlip c1 c2 * phiMat (A' m0)) = 1 := by
        simpa only [Matrix.mul_assoc] using hphi_inv
      simp [h1, hk_orth m0, block12_one]
    have hD0_inv_eq :
        L0 * (K m0).adjugate.map (Int.cast : ℤ → ℝ) * L0_inv =
          block12 (phiMat (A' m0)⁻¹ * signFlip c1 c2) 0 0 (k m0)ᵀ := by
      calc L0 * (K m0).adjugate.map Int.cast * L0_inv
          = (block12 (phiMat (A' m0)⁻¹ * signFlip c1 c2) 0 0 (k m0)ᵀ * D m0) *
              (L0 * (K m0).adjugate.map Int.cast * L0_inv) := by rw [hblock0_inv, Matrix.one_mul]
        _ = block12 (phiMat (A' m0)⁻¹ * signFlip c1 c2) 0 0 (k m0)ᵀ *
              (D m0 * (L0 * (K m0).adjugate.map Int.cast * L0_inv)) := by rw [Matrix.mul_assoc]
        _ = block12 (phiMat (A' m0)⁻¹ * signFlip c1 c2) 0 0 (k m0)ᵀ := by rw [hD0_inv, Matrix.mul_one]
    obtain ⟨A_γ, hA_γ⟩ := exists_sl4_signFlip_conj c1 c2 (A' m * (A' m0)⁻¹)
    have hk_so6 : k m * (k m0)ᵀ ∈ SO6 := by
      rw [Matrix.mem_specialOrthogonalGroup_iff, Matrix.mem_orthogonalGroup_iff']
      refine ⟨?_, ?_⟩
      · have hk0_mul : k m0 * (k m0)ᵀ = 1 := mul_eq_one_comm.mp (hk_orth m0)
        calc (k m * (k m0)ᵀ)ᵀ * (k m * (k m0)ᵀ)
            = k m0 * ((k m)ᵀ * k m) * (k m0)ᵀ := by
                simp only [Matrix.transpose_mul, Matrix.transpose_transpose, Matrix.mul_assoc]
          _ = 1 := by rw [hk_orth m, Matrix.mul_one, hk0_mul]
      · rw [Matrix.det_mul, Matrix.det_transpose, hkdet_eq r]
        rcases hk_det_pm m0 with h1 | h1 <;> simp [m0, h1]
    let k_γ : SO6 := ⟨k m * (k m0)ᵀ, hk_so6⟩
    have hact_eq : act12 (A_γ, k_γ) =
        D m * (L0 * (K m0).adjugate.map (Int.cast : ℤ → ℝ) * L0_inv) := by
      rw [hD0_inv_eq, hD_eq m, hs1_eq r, hs2_eq r, block12_mul]
      simp only [act12, MonoidHom.coe_mk, OneHom.coe_mk, k_γ, Matrix.mul_zero, Matrix.zero_mul,
        add_zero, zero_add]
      congr 1
      rw [← hA_γ, phiMat_mul]
      simp only [Matrix.mul_assoc]
    have hγH : (A_γ, k_γ) ∈ Γ_H := by
      refine ⟨K m * (K m0).adjugate, by simp [Matrix.det_mul, Matrix.det_adjugate, hK_det], ?_⟩
      rw [hact_eq, matrix_int_cast_mul]
      calc D m * (L0 * (K m0).adjugate.map Int.cast * L0_inv) * L0
          = L0 * (K m).map Int.cast * (L0_inv * L0) * (K m0).adjugate.map Int.cast * (L0_inv * L0) := by
              simp only [D, Matrix.mul_assoc]
        _ = L0 * ((K m).map Int.cast * (K m0).adjugate.map Int.cast) := by
              rw [L0_inv_mul, Matrix.mul_one, Matrix.mul_one, Matrix.mul_assoc]
    have hk_C : k_γ ∈ C := subset_closure ⟨(A_γ, k_γ), hγH, rfl⟩
    exact ⟨⟨(A_γ, ⟨k_γ, hk_C⟩), hγH⟩, hact_eq⟩
  choose γ hγ_act using hγ_exists
  let idx : ℕ → ℕ := fun r => φ (ψ r + N)
  have hidx_mono : StrictMono idx := hφ_mono.comp (fun a b hab => Nat.add_lt_add_right (hψ_mono hab) N)
  have hprod_eq : ∀ r : ℕ,
      act12 (embedL (h (idx r) * (γ r).1)) =
        Q (idx r) * (M (φ (ψ 0 + N))).adjugate.map (Int.cast : ℤ → ℝ) * L0_inv := by
    intro r
    have hK0_adj : (K (ψ 0)).adjugate = M (φ N) * (M (φ (ψ 0 + N))).adjugate := by
      have h1 : K (ψ 0) * (M (φ N) * (M (φ (ψ 0 + N))).adjugate) = 1 := by
        calc M (φ (ψ 0 + N)) * (M (φ N)).adjugate * (M (φ N) * (M (φ (ψ 0 + N))).adjugate)
            = M (φ (ψ 0 + N)) * ((M (φ N)).adjugate * M (φ N)) * (M (φ (ψ 0 + N))).adjugate := by
                simp only [Matrix.mul_assoc]
          _ = 1 := by rw [hM_adj_mul, Matrix.mul_one, hM_mul_adj]
      have h2 : (K (ψ 0)).adjugate * K (ψ 0) = 1 := by rw [Matrix.adjugate_mul, hK_det, one_smul]
      calc (K (ψ 0)).adjugate
          = (K (ψ 0)).adjugate * (K (ψ 0) * (M (φ N) * (M (φ (ψ 0 + N))).adjugate)) := by
              rw [h1, Matrix.mul_one]
        _ = M (φ N) * (M (φ (ψ 0 + N))).adjugate := by
              rw [← Matrix.mul_assoc, h2, Matrix.one_mul]
    rw [map_mul, map_mul, hγ_act r, hK0_adj]
    calc act12 (embedL (h (idx r))) *
          (D (ψ r) * (L0 * (M (φ N) * (M (φ (ψ 0 + N))).adjugate).map Int.cast * L0_inv))
        = act12 (embedL (h (idx r))) * L0 * (M (idx r)).map Int.cast *
            ((M (φ N)).adjugate.map Int.cast * (M (φ N)).map Int.cast) *
            (M (φ (ψ 0 + N))).adjugate.map Int.cast * L0_inv := by
              simp only [D, K, idx, matrix_int_cast_mul, Matrix.mul_assoc]
              rw [← Matrix.mul_assoc L0_inv L0, L0_inv_mul, Matrix.one_mul]
      _ = Q (idx r) * (M (φ (ψ 0 + N))).adjugate.map Int.cast * L0_inv := by
              rw [← matrix_int_cast_mul, hM_adj_mul, matrix_int_cast_one, Matrix.mul_one]
  refine ⟨idx, γ, Q_lim * (M (φ (ψ 0 + N))).adjugate.map (Int.cast : ℤ → ℝ) * L0_inv, hidx_mono, ?_⟩
  simp_rw [hprod_eq]
  have hQ_sub : Tendsto (fun r => Q (idx r)) atTop (𝓝 Q_lim) :=
    hQ_lim.comp (StrictMono.tendsto_atTop fun a b hab => Nat.add_lt_add_right (hψ_mono hab) N)
  exact ((continuous_id.mul continuous_const).mul continuous_const).continuousAt.tendsto.comp hQ_sub

instance seqCompactSpace_X : SeqCompactSpace X := by
  rw [seqCompactSpace_iff]
  intro u _
  let h : ℕ → L := fun n => Quotient.out (u n)
  have hmk : ∀ n, QuotientGroup.mk (h n) = u n := fun n => Quotient.out_eq (u n)
  obtain ⟨idx, γ, A_lim12, hidx_mono, hact_lim⟩ := exists_convergent_act12_coset h
  have hphi_lim : Tendsto (fun r => phiMat (h (idx r) * (γ r).1).1) atTop
      (𝓝 (Matrix.of fun i j : Fin 6 => A_lim12 ⟨i.1, by omega⟩ ⟨j.1, by omega⟩)) := by
    refine tendsto_pi_nhds.mpr fun i => tendsto_pi_nhds.mpr fun j => ?_
    have h1 := tendsto_pi_nhds.mp (tendsto_pi_nhds.mp hact_lim ⟨i.1, by omega⟩) ⟨j.1, by omega⟩
    refine h1.congr fun r => ?_
    simp [act12, embedL, block12]
  have hphi_bdd : ∃ B : ℝ, ∀ r : ℕ, ∀ i j : Fin 6, |phiMat (h (idx r) * (γ r).1).1 i j| ≤ B := by
    have hcoord_bdd : ∀ i j : Fin 6, ∃ B : ℝ, ∀ r : ℕ, |phiMat (h (idx r) * (γ r).1).1 i j| ≤ B := by
      intro i j
      let f : ℕ → ℝ := fun r => phiMat (h (idx r) * (γ r).1).1 i j
      let Lij : ℝ := A_lim12 ⟨i.1, by omega⟩ ⟨j.1, by omega⟩
      have h1 : Tendsto f atTop (𝓝 Lij) :=
        tendsto_pi_nhds.mp (tendsto_pi_nhds.mp hphi_lim i) j
      rw [Metric.tendsto_atTop] at h1
      obtain ⟨N, hN⟩ := h1 1 one_pos
      refine ⟨max (|Lij| + 1) ((Finset.range (N + 1)).sup' ⟨0, Finset.mem_range.mpr (Nat.zero_lt_succ N)⟩
        fun r => |f r|), fun r => ?_⟩
      by_cases hr : r < N + 1
      · exact le_trans (Finset.le_sup' (fun r => |f r|) (Finset.mem_range.mpr hr)) (le_max_right _ _)
      · have hdist := hN r (by omega)
        rw [Real.dist_eq] at hdist
        have htri : |f r| ≤ |Lij| + 1 := by
          have : f r = (f r - Lij) + Lij := by ring
          rw [this]
          linarith [abs_add_le (f r - Lij) Lij]
        exact le_trans htri (le_max_left _ _)
    choose B_ij hB_ij using hcoord_bdd
    exact ⟨Finset.univ.sup' ⟨(0, 0), Finset.mem_univ _⟩ (fun p : Fin 6 × Fin 6 => B_ij p.1 p.2),
      fun r i j => le_trans (hB_ij i j r)
        (Finset.le_sup' (fun p : Fin 6 × Fin 6 => B_ij p.1 p.2) (Finset.mem_univ (i, j)))⟩
  obtain ⟨B, hB⟩ := hphi_bdd
  obtain ⟨R4, hR4⟩ := phiMat_proper_bound B
  have hA_bdd : ∀ r : ℕ, ∀ i j : Fin 4, |((h (idx r) * (γ r).1).1 : Matrix (Fin 4) (Fin 4) ℝ) i j| ≤ R4 :=
    fun r => hR4 (h (idx r) * (γ r).1).1 (hB r)
  let box4 : Set (Matrix (Fin 4) (Fin 4) ℝ) :=
    Set.pi Set.univ fun _ => Set.pi Set.univ fun _ => Set.Icc (-R4) R4
  have hbox4 : IsCompact box4 :=
    isCompact_univ_pi fun _ => isCompact_univ_pi fun _ => isCompact_Icc
  obtain ⟨A_lim_mat, _, τ₁, hτ₁_mono, hA_lim⟩ :=
    hbox4.tendsto_subseq (fun r i _ j _ => abs_le.mp (hA_bdd r i j))
  have hA_lim_det : A_lim_mat.det = 1 := by
    have hdet_lim : Tendsto (fun k => ((h (idx (τ₁ k)) * (γ (τ₁ k)).1).1 : Matrix (Fin 4) (Fin 4) ℝ).det)
        atTop (𝓝 A_lim_mat.det) :=
      continuous_id.matrix_det.continuousAt.tendsto.comp hA_lim
    have hconst : (fun k => ((h (idx (τ₁ k)) * (γ (τ₁ k)).1).1 : Matrix (Fin 4) (Fin 4) ℝ).det) =
        fun _ => (1 : ℝ) := funext fun k => (h (idx (τ₁ k)) * (γ (τ₁ k)).1).1.2
    rw [hconst] at hdet_lim
    exact tendsto_nhds_unique hdet_lim tendsto_const_nhds
  let A_lim : SL4 := ⟨A_lim_mat, hA_lim_det⟩
  have hA_lim_sl4 : Tendsto (fun k => (h (idx (τ₁ k)) * (γ (τ₁ k)).1).1) atTop (𝓝 A_lim) := by
    exact (Matrix.SpecialLinearGroup.isClosedEmbedding_val (n := Fin 4) (R := ℝ)).isInducing.tendsto_nhds_iff.mpr hA_lim
  obtain ⟨c_lim, _, τ₂, hτ₂_mono, hc_lim⟩ :=
    isCompact_univ.tendsto_subseq (x := fun k => (h (idx (τ₁ k)) * (γ (τ₁ k)).1).2) (fun _ => trivial)
  refine ⟨QuotientGroup.mk (A_lim, c_lim), trivial, idx ∘ τ₁ ∘ τ₂,
    hidx_mono.comp (hτ₁_mono.comp hτ₂_mono), ?_⟩
  have hL_lim : Tendsto (fun k => h (idx (τ₁ (τ₂ k))) * (γ (τ₁ (τ₂ k))).1) atTop (𝓝 (A_lim, c_lim)) :=
    (hA_lim_sl4.comp hτ₂_mono.tendsto_atTop).prodMk_nhds hc_lim
  have hX_lim : Tendsto (fun k => (QuotientGroup.mk (h (idx (τ₁ (τ₂ k))) * (γ (τ₁ (τ₂ k))).1) : X))
      atTop (𝓝 (QuotientGroup.mk (A_lim, c_lim))) :=
    QuotientGroup.continuous_mk.continuousAt.tendsto.comp hL_lim
  refine hX_lim.congr fun k => ?_
  dsimp only [Function.comp_apply]
  rw [QuotientGroup.mk_mul_of_mem _ (γ (τ₁ (τ₂ k))).2, hmk]

instance compactSpace_X : CompactSpace X := by
  classical
  rw [← isCompact_univ_iff, isCompact_iff_finite_subcover]
  intro ι U hU_open hU_cov
  obtain ⟨c, hc_count, hc_cov⟩ := isLindelof_univ.elim_countable_subcover U hU_open hU_cov
  by_cases hc_empty : c.Nonempty
  · obtain ⟨enum, henum_surj⟩ := hc_count.exists_surjective hc_empty
    by_contra hno
    have hnot_cov : ∀ n : ℕ, ∃ x : X, x ∉ ⋃ k ∈ Finset.range n, U (enum k).1 := by
      intro n
      by_contra hall
      push Not at hall
      apply hno
      refine ⟨(Finset.range n).image (fun k => (enum k).1), ?_⟩
      intro x _
      obtain ⟨k, hk, hxk⟩ := Set.mem_iUnion₂.mp (hall x)
      exact Set.mem_iUnion₂.mpr ⟨(enum k).1, Finset.mem_image_of_mem (fun k => (enum k).1) hk, hxk⟩
    choose x hx using hnot_cov
    obtain ⟨x_lim, φ, hφ_mono, hx_lim⟩ := SeqCompactSpace.tendsto_subseq x
    have hx_cov : x_lim ∈ ⋃ i ∈ c, U i := hc_cov trivial
    obtain ⟨i, hi_c, hx_Ui⟩ := Set.mem_iUnion₂.mp hx_cov
    obtain ⟨m, hm_eq⟩ := henum_surj ⟨i, hi_c⟩
    have hm_val : (enum m).1 = i := congrArg Subtype.val hm_eq
    have hev := (hU_open i).mem_nhds hx_Ui
    obtain ⟨N, hN⟩ := Filter.eventually_atTop.mp (hx_lim hev)
    let k := max N (m + 1)
    have hmem : x (φ k) ∈ U (enum m).1 := by rw [hm_val]; exact hN k (le_max_left _ _)
    have hlt : m < φ k := lt_of_lt_of_le (Nat.lt_of_succ_le (le_max_right N (m + 1))) (hφ_mono.id_le k)
    exact hx (φ k) (Set.mem_iUnion₂.mpr ⟨m, Finset.mem_range.mpr hlt, hmem⟩)
  · rw [Set.not_nonempty_iff_eq_empty] at hc_empty
    subst hc_empty
    refine ⟨∅, ?_⟩
    simp at hc_cov

/-! ### Section 4: Borel Fundamental Domain `𝓕`, Measurable Section, and Invariant Probability `ρ` -/

instance instMeasurableSpace_SL4 : MeasurableSpace SL4 := borel SL4
instance instBorelSpace_SL4 : BorelSpace SL4 := ⟨rfl⟩
instance instMeasurableSpace_C : MeasurableSpace C := borel C
instance instBorelSpace_C : BorelSpace C := ⟨rfl⟩
instance instBorelSpace_X : BorelSpace X := CosetSpace.borelSpace

instance haar_C_isMulRightInvariant : (Measure.haar : Measure C).IsMulRightInvariant := by
  refine ⟨fun c => ?_⟩
  have h := Measure.map_right_mul_eq_modularCharacterFun_smul (Measure.haar : Measure C) c
  have huniv := congrArg (fun ν : Measure C => ν Set.univ) h
  rw [Measure.map_apply (measurable_mul_const c) MeasurableSet.univ, Set.preimage_univ,
    Measure.smul_apply] at huniv
  have hpos : (Measure.haar : Measure C) Set.univ ≠ 0 :=
    ne_of_gt (IsOpen.measure_pos _ isOpen_univ Set.univ_nonempty)
  have htop : (Measure.haar : Measure C) Set.univ ≠ ⊤ :=
    ne_of_lt isCompact_univ.measure_lt_top
  have hmod : (Measure.modularCharacterFun c : ℝ≥0∞) = 1 := by
    have h1 : (1 : ℝ≥0∞) * (Measure.haar : Measure C) Set.univ =
        (Measure.modularCharacterFun c : ℝ≥0∞) * (Measure.haar : Measure C) Set.univ := by
      simpa [smul_eq_mul] using huniv
    exact (ENNReal.mul_left_inj hpos htop).mp h1.symm
  have hmod' : Measure.modularCharacterFun c = 1 := by
    exact_mod_cast hmod
  rw [h, hmod', one_smul]

/-- Product Haar measure `μ_L = μ_{SL4} × μ_C` on `L = SL4 × C`. -/
noncomputable def μ_L : Measure L :=
  (Measure.haar : Measure SL4).prod (Measure.haar : Measure C)

instance : μ_L.IsMulLeftInvariant := by
  unfold μ_L; infer_instance

instance : μ_L.IsMulRightInvariant := by
  haveI : (Measure.haar : Measure SL4).IsMulRightInvariant := sl4_isMulRightInvariant_haar
  unfold μ_L; infer_instance

instance : Measure.IsOpenPosMeasure μ_L := by
  unfold μ_L; infer_instance

instance : IsFiniteMeasureOnCompacts μ_L := by
  unfold μ_L; infer_instance

instance : SigmaFinite μ_L := by
  unfold μ_L; infer_instance

/-- Existence of a finite open cover of `X` by injective translates `q(x_i • U0)`,
giving a Borel fundamental domain `𝓕 ⊂ L`, a measurable section `s : X → L`,
and positive finite `μ_L 𝓕`. -/
lemma exists_fundamental_domain_and_section :
    ∃ (𝓕 : Set L) (s : X → L),
      MeasurableSet 𝓕 ∧
      IsFundamentalDomain Γ.op 𝓕 μ_L ∧
      0 < μ_L 𝓕 ∧ μ_L 𝓕 < ⊤ ∧
      Measurable s ∧
      ∀ x : X, QuotientGroup.mk (s x) = x := by
  obtain ⟨U0, hU0_open, h1U0, hU0_comp, hU0_disj⟩ := exists_open_nhds_one_disjoint_Γ
  let q : L → X := QuotientGroup.mk
  have hq_open : IsOpenMap q := QuotientGroup.isOpenMap_coe
  have hq_cont : Continuous q := QuotientGroup.continuous_mk
  have hq_meas : Measurable q := hq_cont.measurable
  let W_at : L → Set X := fun c => q '' ((fun y => c * y) '' U0)
  have hW_open : ∀ c : L, IsOpen (W_at c) := fun c =>
    hq_open _ ((Homeomorph.mulLeft c).isOpenMap _ hU0_open)
  have hcov : (Set.univ : Set X) ⊆ ⋃ c : L, W_at c := by
    intro x _
    obtain ⟨c, rfl⟩ := QuotientGroup.mk_surjective x
    exact Set.mem_iUnion.mpr ⟨c, ⟨c, ⟨1, h1U0, mul_one c⟩, rfl⟩⟩
  obtain ⟨t, ht_cov⟩ := isCompact_univ.elim_finite_subcover W_at hW_open hcov
  have ht_ne : t.Nonempty := by
    by_contra hemp
    rw [Finset.not_nonempty_iff_eq_empty] at hemp
    have hmem := ht_cov (Set.mem_univ (q 1))
    simp [hemp] at hmem
  let m : ℕ := t.card
  have hm_pos : 0 < m := Finset.card_pos.mpr ht_ne
  let eFin : Fin m ≃ t := (Fintype.equivFinOfCardEq (by simp [m])).symm
  let centers : Fin m → L := fun i => (eFin i).1
  let W : Fin m → Set X := fun i => W_at (centers i)
  have hW_cov : ∀ x : X, ∃ i : Fin m, x ∈ W i := by
    intro x
    obtain ⟨c, hc_t, hxc⟩ := Set.mem_iUnion₂.mp (ht_cov (Set.mem_univ x))
    refine ⟨eFin.symm ⟨c, hc_t⟩, ?_⟩
    simpa [W, centers] using hxc
  let V : Fin m → Set X := fun i => W i \ ⋃ (j : Fin m) (_ : j.1 < i.1), W j
  have hV_meas : ∀ i : Fin m, MeasurableSet (V i) := fun i =>
    (hW_open (centers i)).measurableSet.diff
      (MeasurableSet.iUnion fun j => MeasurableSet.iUnion fun _ =>
        (hW_open (centers j)).measurableSet)
  have hV_part : ∀ x : X, ∃! i : Fin m, x ∈ V i := by
    intro x
    have hex : ∃ n : ℕ, ∃ h : n < m, x ∈ W ⟨n, h⟩ := by
      obtain ⟨i, hi⟩ := hW_cov x
      exact ⟨i.1, i.2, hi⟩
    classical
    let n0 := Nat.find hex
    obtain ⟨hn0_lt, hn0_mem⟩ := Nat.find_spec hex
    let i0 : Fin m := ⟨n0, hn0_lt⟩
    refine ⟨i0, ⟨hn0_mem, ?_⟩, ?_⟩
    · intro hmem
      obtain ⟨j, hj_lt, hxj⟩ := Set.mem_iUnion₂.mp hmem
      exact Nat.find_min hex hj_lt ⟨j.2, hxj⟩
    · rintro i ⟨hiW, hiNot⟩
      ext
      by_contra hne
      rcases lt_or_gt_of_ne hne with hlt | hgt
      · exact Nat.find_min hex hlt ⟨i.2, hiW⟩
      · exact hiNot (Set.mem_iUnion₂.mpr ⟨i0, hgt, hn0_mem⟩)
  let F : Fin m → Set L := fun i => ((fun y => centers i * y) '' U0) ∩ q ⁻¹' V i
  let 𝓕 : Set L := ⋃ i : Fin m, F i
  have h𝓕_meas : MeasurableSet 𝓕 :=
    MeasurableSet.iUnion fun i =>
      ((Homeomorph.mulLeft (centers i)).isOpenMap _ hU0_open).measurableSet.inter
        (hq_meas (hV_meas i))
  have hq_inj_on : ∀ (c : L) (u₁ u₂ : L), u₁ ∈ U0 → u₂ ∈ U0 →
      q (c * u₁) = q (c * u₂) → u₁ = u₂ := by
    intro c u₁ u₂ hu₁ hu₂ hqeq
    have hrel : (c * u₁)⁻¹ * (c * u₂) ∈ Γ := QuotientGroup.eq.mp hqeq
    have hdiff : u₁⁻¹ * u₂ ∈ Γ := by
      have : u₁⁻¹ * u₂ = (c * u₁)⁻¹ * (c * u₂) := by group
      rw [this]; exact hrel
    exact hU0_disj u₁ hu₁ u₂ hu₂ hdiff
  have h𝓕_uniq : ∀ h : L, ∃! g : Γ.op, g • h ∈ 𝓕 := by
    intro h
    obtain ⟨i0, hi0_V, hi0_uniq⟩ := hV_part (q h)
    obtain ⟨y, ⟨u, huU, rfl⟩, hyq⟩ := hi0_V.1
    dsimp only at hyq
    have hγ_mem : h⁻¹ * (centers i0 * u) ∈ Γ := QuotientGroup.eq.mp hyq.symm
    let γ0 : Γ.op := ⟨MulOpposite.op (h⁻¹ * (centers i0 * u)), hγ_mem⟩
    have hact0 : γ0 • h = centers i0 * u := by
      change h * (h⁻¹ * (centers i0 * u)) = centers i0 * u
      group
    refine ⟨γ0, ?_, ?_⟩
    · refine Set.mem_iUnion.mpr ⟨i0, ⟨⟨u, huU, hact0.symm⟩, ?_⟩⟩
      rw [hact0]
      show q (centers i0 * u) ∈ V i0
      rw [hyq]; exact hi0_V
    · intro g hg
      obtain ⟨i, ⟨u', hu'U, hu'eq⟩, hqV⟩ := Set.mem_iUnion.mp hg
      dsimp only at hu'eq
      have hqg : q (g • h) = q h := by
        change q (h * MulOpposite.unop g.1) = q h
        exact QuotientGroup.mk_mul_of_mem h g.2
      have hi_eq : i = i0 := hi0_uniq i (by rwa [← hqg])
      subst hi_eq
      have hqu : q (centers i * u') = q (centers i * u) := by
        rw [hu'eq, hqg, ← hyq]
      have hu_eq : u' = u := hq_inj_on (centers i) u' u hu'U huU hqu
      have hg_eq : g • h = γ0 • h := by rw [← hu'eq, hu_eq, hact0]
      change h * MulOpposite.unop g.1 = h * MulOpposite.unop γ0.1 at hg_eq
      have hmul := mul_left_cancel hg_eq
      exact Subtype.ext (MulOpposite.unop_injective hmul)
  have h𝓕_fd : IsFundamentalDomain Γ.op 𝓕 μ_L :=
    IsFundamentalDomain.mk' h𝓕_meas.nullMeasurableSet h𝓕_uniq
  have h𝓕_pos : 0 < μ_L 𝓕 := by
    let i0 : Fin m := ⟨0, hm_pos⟩
    have hsub : (fun y => centers i0 * y) '' U0 ⊆ 𝓕 := by
      intro z hz
      refine Set.mem_iUnion.mpr ⟨i0, hz, ?_⟩
      refine ⟨⟨z, hz, rfl⟩, ?_⟩
      intro hmem
      obtain ⟨j, hj, _⟩ := Set.mem_iUnion₂.mp hmem
      exact Nat.not_lt_zero j.1 hj
    have hopen : IsOpen ((fun y => centers i0 * y) '' U0) :=
      (Homeomorph.mulLeft (centers i0)).isOpenMap _ hU0_open
    have hne : ((fun y => centers i0 * y) '' U0).Nonempty := ⟨centers i0, 1, h1U0, mul_one _⟩
    exact lt_of_lt_of_le (hopen.measure_pos μ_L hne) (measure_mono hsub)
  have h𝓕_lt_top : μ_L 𝓕 < ⊤ := by
    have hsub : 𝓕 ⊆ ⋃ i : Fin m, (fun y => centers i * y) '' closure U0 := by
      intro z hz
      obtain ⟨i, ⟨u, huU, rfl⟩, _⟩ := Set.mem_iUnion.mp hz
      exact Set.mem_iUnion.mpr ⟨i, u, subset_closure huU, rfl⟩
    have hcomp : IsCompact (⋃ i : Fin m, (fun y => centers i * y) '' closure U0) :=
      isCompact_iUnion fun i => hU0_comp.image (continuous_const.mul continuous_id)
    exact lt_of_le_of_lt (measure_mono hsub) hcomp.measure_lt_top
  -- Piecewise-continuous Borel measurable section `s : X → L`
  classical
  let localInv : Fin m → X → L := fun i x =>
    if hx : x ∈ W i then
      centers i * Classical.choose (show ∃ u ∈ U0, q (centers i * u) = x by
        obtain ⟨y, ⟨u, huU, rfl⟩, hyq⟩ := hx; exact ⟨u, huU, hyq⟩)
    else 1
  have hlocalInv_spec : ∀ (i : Fin m) (x : X), x ∈ W i →
      localInv i x ∈ (fun y => centers i * y) '' U0 ∧ q (localInv i x) = x := by
    intro i x hx
    have hex : ∃ u ∈ U0, q (centers i * u) = x := by
      obtain ⟨y, ⟨u, huU, rfl⟩, hyq⟩ := hx; exact ⟨u, huU, hyq⟩
    simp only [localInv, dif_pos hx]
    have hu := Classical.choose_spec hex
    exact ⟨⟨Classical.choose hex, hu.1, rfl⟩, hu.2⟩
  have hlocalInv_meas : ∀ i : Fin m, Measurable (localInv i) := by
    intro i
    refine measurable_of_isOpen fun O hO => ?_
    have hpre : localInv i ⁻¹' O =
        (q '' (((fun y => centers i * y) '' U0) ∩ O)) ∪
          (if (1 : L) ∈ O then (W i)ᶜ else ∅) := by
      ext x
      by_cases hx : x ∈ W i
      · have hnotc : x ∉ (if (1 : L) ∈ O then (W i)ᶜ else ∅) := by
          split_ifs <;> simp [hx]
        simp only [Set.mem_preimage, Set.mem_union, hnotc, or_false]
        obtain ⟨⟨u, huU, hu_eq⟩, hq_eq⟩ := hlocalInv_spec i x hx
        dsimp only at hu_eq
        constructor
        · intro hO_mem
          exact ⟨localInv i x, ⟨⟨u, huU, hu_eq⟩, hO_mem⟩, hq_eq⟩
        · rintro ⟨z, ⟨⟨u', hu'U, rfl⟩, hzO⟩, hzq⟩
          dsimp only at hzO hzq
          have hu_eq' : u = u' := hq_inj_on (centers i) u u' huU hu'U (by rw [hu_eq, hq_eq, hzq])
          rwa [← hu_eq, hu_eq']
      · have hnotW : x ∉ q '' (((fun y => centers i * y) '' U0) ∩ O) := by
          rintro ⟨z, ⟨hzU, _⟩, rfl⟩
          exact hx ⟨z, hzU, rfl⟩
        simp only [Set.mem_preimage, Set.mem_union, hnotW, false_or, localInv, dif_neg hx]
        split_ifs with h1O <;> simp [hx, h1O]
    rw [hpre]
    have h1 : IsOpen (q '' (((fun y => centers i * y) '' U0) ∩ O)) :=
      hq_open _ (((Homeomorph.mulLeft (centers i)).isOpenMap _ hU0_open).inter hO)
    refine h1.measurableSet.union ?_
    split_ifs
    · exact (hW_open (centers i)).measurableSet.compl
    · exact MeasurableSet.empty
  have hsection_ind : ∀ k : ℕ, k ≤ m →
      ∃ s : X → L, Measurable s ∧ ∀ (x : X) (i : Fin m), i.1 < k → x ∈ V i → q (s x) = x := by
    intro k
    induction k with
    | zero =>
      intro _
      exact ⟨fun _ => 1, measurable_const, fun _ i hi => absurd hi (Nat.not_lt_zero _)⟩
    | succ k ih =>
      intro hk
      obtain ⟨s', hs'_meas, hs'_eq⟩ := ih (by omega)
      refine ⟨fun x => if x ∈ V ⟨k, hk⟩ then localInv ⟨k, hk⟩ x else s' x,
        Measurable.ite (hV_meas ⟨k, hk⟩) (hlocalInv_meas ⟨k, hk⟩) hs'_meas, ?_⟩
      intro x i hi hxi
      dsimp only
      by_cases hxk : x ∈ V ⟨k, hk⟩
      · rw [if_pos hxk]
        exact (hlocalInv_spec ⟨k, hk⟩ x hxk.1).2
      · rw [if_neg hxk]
        have hne : i.1 ≠ k := fun heq => hxk (by rwa [show (⟨k, hk⟩ : Fin m) = i from Fin.ext heq.symm])
        exact hs'_eq x i (by omega) hxi
  obtain ⟨s, hs_meas, hs_eq⟩ := hsection_ind m le_rfl
  refine ⟨𝓕, s, h𝓕_meas, h𝓕_fd, h𝓕_pos, h𝓕_lt_top, hs_meas, fun x => ?_⟩
  obtain ⟨i, hiV, _⟩ := hV_part x
  exact hs_eq x i i.2 hiV

noncomputable def 𝓕_dom : Set L :=
  Classical.choose exists_fundamental_domain_and_section

noncomputable def sectionX : X → L :=
  Classical.choose (Classical.choose_spec exists_fundamental_domain_and_section)

lemma 𝓕_dom_spec :
    MeasurableSet 𝓕_dom ∧
    IsFundamentalDomain Γ.op 𝓕_dom μ_L ∧
    0 < μ_L 𝓕_dom ∧ μ_L 𝓕_dom < ⊤ ∧
    Measurable sectionX ∧
    ∀ x : X, QuotientGroup.mk (sectionX x) = x :=
  Classical.choose_spec (Classical.choose_spec exists_fundamental_domain_and_section)

lemma 𝓕_dom_measurable : MeasurableSet 𝓕_dom := 𝓕_dom_spec.1
lemma 𝓕_dom_fundamental : IsFundamentalDomain Γ.op 𝓕_dom μ_L := 𝓕_dom_spec.2.1
lemma 𝓕_dom_pos : 0 < μ_L 𝓕_dom := 𝓕_dom_spec.2.2.1
lemma 𝓕_dom_lt_top : μ_L 𝓕_dom < ⊤ := 𝓕_dom_spec.2.2.2.1
lemma measurable_sectionX : Measurable sectionX := 𝓕_dom_spec.2.2.2.2.1
lemma mk_sectionX (x : X) : QuotientGroup.mk (sectionX x) = x := 𝓕_dom_spec.2.2.2.2.2 x

/-- The normalized `L`-invariant probability measure `ρ` on `X = L ⧸ Γ`. -/
noncomputable def ρ : Measure X :=
  (μ_L 𝓕_dom)⁻¹ • Measure.map (QuotientGroup.mk : L → X) (μ_L.restrict 𝓕_dom)

instance isProbabilityMeasure_ρ : IsProbabilityMeasure ρ := by
  refine ⟨?_⟩
  rw [ρ, Measure.smul_apply, Measure.map_apply QuotientGroup.continuous_mk.measurable MeasurableSet.univ,
    Set.preimage_univ, Measure.restrict_apply MeasurableSet.univ, Set.univ_inter, smul_eq_mul,
    ENNReal.inv_mul_cancel (ne_of_gt 𝓕_dom_pos) (ne_of_lt 𝓕_dom_lt_top)]

instance smulInvariantMeasure_ρ : SMulInvariantMeasure L X ρ := by
  let c : ℝ≥0∞ := (μ_L 𝓕_dom)⁻¹
  have hc_ne0 : c ≠ 0 := ENNReal.inv_ne_zero.mpr (ne_of_lt 𝓕_dom_lt_top)
  have hc_top : c ≠ ⊤ := ENNReal.inv_ne_top.mpr (ne_of_gt 𝓕_dom_pos)
  let ν : Measure L := c • μ_L
  have hν_left : ν.IsMulLeftInvariant := by
    refine ⟨fun g => ?_⟩
    rw [Measure.map_smul, map_mul_left_eq_self]
    exact (measurable_const_mul g).aemeasurable
  have hν_fd : IsFundamentalDomain Γ.op 𝓕_dom ν :=
    𝓕_dom_fundamental.mono (Measure.AbsolutelyContinuous.smul_left Measure.AbsolutelyContinuous.rfl c)
  have hρ_eq : ρ = Measure.map (QuotientGroup.mk : L → X) (ν.restrict 𝓕_dom) := by
    rw [ρ, Measure.restrict_smul, Measure.map_smul]
    exact QuotientGroup.continuous_mk.measurable.aemeasurable
  have : ν.IsMulLeftInvariant := hν_left
  have : HasFundamentalDomain Γ.op L ν := hν_fd.hasFundamentalDomain ν
  have : QuotientMeasureEqMeasurePreimage ν ρ := hν_fd.quotientMeasureEqMeasurePreimage hρ_eq
  exact MeasureTheory.QuotientMeasureEqMeasurePreimage.smulInvariantMeasure_quotient ν

lemma map_mk_μ_L_ac_ρ :
    Measure.map (QuotientGroup.mk : L → X) μ_L ≪ ρ := by
  have h1 : Measure.map (QuotientGroup.mk : L → X) μ_L ≪
      Measure.map (QuotientGroup.mk : L → X) (μ_L.restrict 𝓕_dom) :=
    𝓕_dom_fundamental.absolutelyContinuous_map
  have hc_ne0 : (μ_L 𝓕_dom)⁻¹ ≠ 0 := ENNReal.inv_ne_zero.mpr (ne_of_lt 𝓕_dom_lt_top)
  refine h1.trans (Measure.AbsolutelyContinuous.mk fun s _ hs => ?_)
  rw [ρ, Measure.smul_apply, smul_eq_mul, mul_eq_zero] at hs
  exact hs.resolve_left hc_ne0

instance isOpenPosMeasure_ρ : Measure.IsOpenPosMeasure ρ := by
  refine ⟨fun U hU hUne => ?_⟩
  intro hρ0
  have hpre_open : IsOpen ((QuotientGroup.mk : L → X) ⁻¹' U) :=
    hU.preimage QuotientGroup.continuous_mk
  have hpre_ne : ((QuotientGroup.mk : L → X) ⁻¹' U).Nonempty := by
    obtain ⟨x, hx⟩ := hUne
    obtain ⟨h, rfl⟩ := QuotientGroup.mk_surjective x
    exact ⟨h, hx⟩
  have hpos : 0 < μ_L ((QuotientGroup.mk : L → X) ⁻¹' U) := hpre_open.measure_pos μ_L hpre_ne
  have hzero : Measure.map (QuotientGroup.mk : L → X) μ_L U = 0 := map_mk_μ_L_ac_ρ hρ0
  rw [Measure.map_apply QuotientGroup.continuous_mk.measurable hU.measurableSet] at hzero
  exact ne_of_gt hpos hzero

/-! ### Section 5: Coset Lattice `latticeSet`, Equivariance, Enumeration, Open Hit, Basepoint -/

noncomputable def latticePoint (h : L) (z : Fin 12 → ℤ) : (Fin 6 → ℝ) × (Fin 6 → ℝ) :=
  split6 (act12 (embedL h) *ᵥ (L0 *ᵥ (fun i => (z i : ℝ))))

noncomputable def latticeSetRaw (h : L) : Set ((Fin 6 → ℝ) × (Fin 6 → ℝ)) :=
  Set.range (latticePoint h)

lemma latticeSetRaw_mul_mem_Γ (h : L) (γ : L) (hγ : γ ∈ Γ) :
    latticeSetRaw (h * γ) = latticeSetRaw h := by
  obtain ⟨M, hM_det, hM_eq⟩ := hγ
  have hMadj : M * M.adjugate = 1 := by rw [Matrix.mul_adjugate, hM_det, one_smul]
  have hMadj' : M.adjugate * M = 1 := by rw [Matrix.adjugate_mul, hM_det, one_smul]
  have hpt : ∀ z : Fin 12 → ℤ,
      latticePoint (h * γ) z = latticePoint h (M *ᵥ z) := by
    intro z
    simp only [latticePoint, map_mul]
    congr 1
    have hcast : (fun i => ((M *ᵥ z) i : ℝ)) = M.map (Int.cast : ℤ → ℝ) *ᵥ (fun i => (z i : ℝ)) := by
      ext i; simp [Matrix.mulVec, dotProduct]
    calc (act12 (embedL h) * act12 (embedL γ)) *ᵥ (L0 *ᵥ fun i => (z i : ℝ))
        = (act12 (embedL h) * (act12 (embedL γ) * L0)) *ᵥ fun i => (z i : ℝ) := by
            rw [Matrix.mulVec_mulVec, Matrix.mul_assoc]
      _ = (act12 (embedL h) * (L0 * M.map (Int.cast : ℤ → ℝ))) *ᵥ fun i => (z i : ℝ) := by
            rw [hM_eq]
      _ = act12 (embedL h) *ᵥ (L0 *ᵥ fun i => ((M *ᵥ z) i : ℝ)) := by
            rw [hcast, Matrix.mulVec_mulVec, Matrix.mulVec_mulVec, Matrix.mul_assoc]
  ext p
  constructor
  · rintro ⟨z, rfl⟩
    exact ⟨M *ᵥ z, (hpt z).symm⟩
  · rintro ⟨z, rfl⟩
    refine ⟨M.adjugate *ᵥ z, ?_⟩
    rw [hpt, Matrix.mulVec_mulVec, hMadj, Matrix.one_mulVec]

/-- The 12D lattice `h Λ ⊂ ℝ⁶ × ℝ⁶` associated to a coset `x = h Γ ∈ X`. -/
noncomputable def latticeSet : X → Set ((Fin 6 → ℝ) × (Fin 6 → ℝ)) :=
  Quotient.lift latticeSetRaw fun h₁ h₂ hrel => by
    have hmem : h₁⁻¹ * h₂ ∈ Γ := QuotientGroup.leftRel_apply.mp hrel
    have heq : h₂ = h₁ * (h₁⁻¹ * h₂) := by group
    rw [heq, latticeSetRaw_mul_mem_Γ h₁ (h₁⁻¹ * h₂) hmem]

lemma latticeSet_mk (h : L) : latticeSet (QuotientGroup.mk h) = latticeSetRaw h := rfl

lemma latticeSet_smul_SL4 (A : SL4) (x : X) :
    latticeSet ((A, (1 : C)) • x) =
      (fun p : (Fin 6 → ℝ) × (Fin 6 → ℝ) => (phiMat A *ᵥ p.1, p.2)) '' latticeSet x := by
  obtain ⟨h, rfl⟩ := QuotientGroup.mk_surjective x
  change latticeSetRaw ((A, (1 : C)) * h) = _
  ext p
  constructor
  · rintro ⟨z, rfl⟩
    refine ⟨latticePoint h z, ⟨z, rfl⟩, ?_⟩
    simp only [latticePoint, map_mul]
    have h1 : act12 (embedL (A, (1 : C))) = block12 (phiMat A) 0 0 1 := by
      simp [act12, embedL]
    rw [h1, ← Matrix.mulVec_mulVec]
    set u := act12 (embedL h) *ᵥ (L0 *ᵥ fun i => (z i : ℝ))
    conv_rhs => rw [← join6_split6 u]
    rw [block12_mulVec, split6_join6]
    simp
  · rintro ⟨q, ⟨z, rfl⟩, rfl⟩
    refine ⟨z, ?_⟩
    simp only [latticePoint, map_mul]
    have h1 : act12 (embedL (A, (1 : C))) = block12 (phiMat A) 0 0 1 := by
      simp [act12, embedL]
    rw [h1, ← Matrix.mulVec_mulVec]
    set u := act12 (embedL h) *ᵥ (L0 *ᵥ fun i => (z i : ℝ))
    conv_lhs => rw [← join6_split6 u]
    rw [block12_mulVec, split6_join6]
    simp

lemma latticeSet_arith (x : X) :
    ∀ p ∈ latticeSet x, ∀ q ∈ latticeSet x, p ≠ q →
      1 ≤ |dwForm (p.1 - q.1)| * (∑ i : Fin 6, (p.2 i - q.2 i) ^ 2) := by
  obtain ⟨h, rfl⟩ := QuotientGroup.mk_surjective x
  rintro _ ⟨z₁, rfl⟩ _ ⟨z₂, rfl⟩ hne
  have hz_ne : z₁ - z₂ ≠ 0 := by
    intro h0
    apply hne
    have : z₁ = z₂ := sub_eq_zero.mp h0
    rw [this]
  have harith := act12_preserves_arith (embedL h) (z₁ - z₂) hz_ne
  have hsub :
      split6 (act12 (embedL h) *ᵥ (L0 *ᵥ fun i => ((z₁ - z₂) i : ℝ))) =
        (latticePoint h z₁ - latticePoint h z₂) := by
    have hlin : (fun i => ((z₁ - z₂) i : ℝ)) = (fun i => (z₁ i : ℝ)) - (fun i => (z₂ i : ℝ)) := by
      ext i; simp
    rw [hlin, Matrix.mulVec_sub, Matrix.mulVec_sub]
    ext i <;> simp [split6, latticePoint]
  dsimp only at harith
  rw [hsub] at harith
  exact harith

lemma latticePoint_injective (h : L) : Function.Injective (latticePoint h) := by
  intro z₁ z₂ heq
  have hu : act12 (embedL h) *ᵥ (L0 *ᵥ fun i => (z₁ i : ℝ)) =
      act12 (embedL h) *ᵥ (L0 *ᵥ fun i => (z₂ i : ℝ)) := by
    calc act12 (embedL h) *ᵥ (L0 *ᵥ fun i => (z₁ i : ℝ))
        = join6 (latticePoint h z₁) := (join6_split6 _).symm
      _ = join6 (latticePoint h z₂) := congrArg join6 heq
      _ = act12 (embedL h) *ᵥ (L0 *ᵥ fun i => (z₂ i : ℝ)) := join6_split6 _
  have hinv_act : act12 (embedL h)⁻¹ * act12 (embedL h) = 1 := by
    rw [← map_mul, inv_mul_cancel, map_one]
  have hcast : (fun i => (z₁ i : ℝ)) = fun i => (z₂ i : ℝ) := by
    have h1 := congrArg (fun v => (L0_inv * act12 (embedL h)⁻¹) *ᵥ v) hu
    simp only [Matrix.mulVec_mulVec, Matrix.mul_assoc] at h1
    rw [← Matrix.mul_assoc (act12 (embedL h)⁻¹), hinv_act, Matrix.one_mul, L0_inv_mul,
      Matrix.one_mulVec, Matrix.one_mulVec] at h1
    exact h1
  ext i
  exact_mod_cast congr_fun hcast i

lemma exists_measurable_enum :
    ∃ enum : X → ℕ → (Fin 6 → ℝ) × (Fin 6 → ℝ),
      (∀ n, Measurable (fun x => enum x n)) ∧
      (∀ x, Set.range (enum x) = latticeSet x) ∧
      (∀ x, Function.Injective (enum x)) := by
  haveI : Infinite (Fin 12 → ℤ) :=
    Infinite.of_surjective (fun f : Fin 12 → ℤ => f 0) (fun z => ⟨fun _ => z, rfl⟩)
  letI : Encodable (Fin 12 → ℤ) := Encodable.ofCountable (Fin 12 → ℤ)
  letI : Denumerable (Fin 12 → ℤ) := Denumerable.ofEncodableOfInfinite (Fin 12 → ℤ)
  let eZ : ℕ ≃ (Fin 12 → ℤ) := (Denumerable.eqv (Fin 12 → ℤ)).symm
  let enum : X → ℕ → (Fin 6 → ℝ) × (Fin 6 → ℝ) := fun x n => latticePoint (sectionX x) (eZ n)
  refine ⟨enum, ?_, ?_, ?_⟩
  · intro n
    have hcont : Continuous fun h : L => latticePoint h (eZ n) := by
      refine continuous_split6.comp ?_
      refine continuous_pi fun i => ?_
      simp only [Matrix.mulVec, dotProduct]
      refine continuous_finsetSum _ fun j _ => ?_
      exact (((continuous_apply j).comp ((continuous_apply i).comp
        (continuous_act12.comp continuous_embedL))).mul continuous_const)
    exact hcont.measurable.comp measurable_sectionX
  · intro x
    have hx : latticeSet x = latticeSetRaw (sectionX x) := by
      conv_lhs => rw [← mk_sectionX x]
      rfl
    rw [hx, latticeSetRaw]
    ext p
    simp only [Set.mem_range, enum]
    constructor
    · rintro ⟨n, rfl⟩; exact ⟨eZ n, rfl⟩
    · rintro ⟨z, rfl⟩; exact ⟨eZ.symm z, by simp⟩
  · intro x n₁ n₂ heq
    exact eZ.injective (latticePoint_injective (sectionX x) heq)

lemma isOpen_latticeSet_hit (U : Set ((Fin 6 → ℝ) × (Fin 6 → ℝ))) (hU : IsOpen U) :
    IsOpen {x : X | (latticeSet x ∩ U).Nonempty} := by
  rw [← (QuotientGroup.isQuotientMap_mk Γ).isOpen_preimage]
  have hpre : (QuotientGroup.mk : L → X) ⁻¹' {x : X | (latticeSet x ∩ U).Nonempty} =
      ⋃ z : Fin 12 → ℤ, (fun h : L => latticePoint h z) ⁻¹' U := by
    ext h
    simp only [Set.mem_preimage, Set.mem_ofPred_eq, Set.mem_iUnion, latticeSet_mk, latticeSetRaw]
    constructor
    · rintro ⟨p, ⟨z, rfl⟩, hpU⟩; exact ⟨z, hpU⟩
    · rintro ⟨z, hzU⟩; exact ⟨latticePoint h z, ⟨z, rfl⟩, hzU⟩
  rw [hpre]
  refine isOpen_iUnion fun z => hU.preimage ?_
  refine continuous_split6.comp (continuous_pi fun i => ?_)
  simp only [Matrix.mulVec, dotProduct]
  refine continuous_finsetSum _ fun j _ => ?_
  exact (((continuous_apply j).comp ((continuous_apply i).comp
    (continuous_act12.comp continuous_embedL))).mul continuous_const)

lemma exists_basepoint_e3 :
    ∃ x₀ : X, (dwVec ![0, 0, 1] ![0, 0, 1], ![0, 0, 1, 0, 0, 0]) ∈ latticeSet x₀ := by
  let z0 : Fin 12 → ℤ := Pi.single (2 : Fin 12) (1 : ℤ)
  refine ⟨QuotientGroup.mk (1 : L), ⟨z0, ?_⟩⟩
  simp only [latticePoint, map_one, Matrix.one_mulVec]
  ext i
  · fin_cases i
    · have := (L0_mulVec_coord (fun j : Fin 12 => (z0 j : ℝ)) 0).1
      simpa [split6, dwVec, z0] using this
    · have := (L0_mulVec_coord (fun j : Fin 12 => (z0 j : ℝ)) 1).1
      simpa [split6, dwVec, z0] using this
    · have := (L0_mulVec_coord (fun j : Fin 12 => (z0 j : ℝ)) 2).1
      simpa [split6, dwVec, z0] using this
    · have := (L0_mulVec_coord (fun j : Fin 12 => (z0 j : ℝ)) 0).2.1
      simpa [split6, dwVec, z0] using this
    · have := (L0_mulVec_coord (fun j : Fin 12 => (z0 j : ℝ)) 1).2.1
      simpa [split6, dwVec, z0] using this
    · have := (L0_mulVec_coord (fun j : Fin 12 => (z0 j : ℝ)) 2).2.1
      simpa [split6, dwVec, z0] using this
  · fin_cases i
    · have := (L0_mulVec_coord (fun j : Fin 12 => (z0 j : ℝ)) 0).2.2.1
      simpa [split6, z0] using this
    · have := (L0_mulVec_coord (fun j : Fin 12 => (z0 j : ℝ)) 1).2.2.1
      simpa [split6, z0] using this
    · have := (L0_mulVec_coord (fun j : Fin 12 => (z0 j : ℝ)) 2).2.2.1
      simpa [split6, z0] using this
    · have := (L0_mulVec_coord (fun j : Fin 12 => (z0 j : ℝ)) 0).2.2.2
      simpa [split6, z0] using this
    · have := (L0_mulVec_coord (fun j : Fin 12 => (z0 j : ℝ)) 1).2.2.2
      simpa [split6, z0] using this
    · have := (L0_mulVec_coord (fun j : Fin 12 => (z0 j : ℝ)) 2).2.2.2
      simpa [split6, z0] using this

end PC674.Part3

end Part3_Section

section Part5_Section

open MeasureTheory Matrix
open scoped MatrixGroups


namespace PC674.Part5

open PC674.Part1

structure QuotientInput where
  X : Type
  [topX : TopologicalSpace X]
  [measX : MeasurableSpace X]
  [borelX : BorelSpace X]
  ρ : MeasureTheory.Measure X
  [probρ : MeasureTheory.IsProbabilityMeasure ρ]
  [openPosρ : MeasureTheory.Measure.IsOpenPosMeasure ρ]
  act : PC674.Part1.SL4 → X → X
  act_one : ∀ x, act 1 x = x
  act_mul : ∀ A B x, act (A * B) x = act A (act B x)
  act_meas : ∀ A, MeasureTheory.MeasurePreserving (act A) ρ ρ
  act_continuous : Continuous (fun p : PC674.Part1.SL4 × X => act p.1 p.2)
  h_erg : ∀ E : Set X, MeasurableSet E →
    (∀ t : ℝ, act (PC674.Part1.shearN ![t, 0, 0]) ⁻¹' E = E) → ρ E = 0 ∨ ρ E = 1
  latticeSet : X → Set ((Fin 6 → ℝ) × (Fin 6 → ℝ))
  latticeSet_act : ∀ (A : PC674.Part1.SL4) (x : X),
    latticeSet (act A x) = (fun p => (PC674.Part1.phiMat A *ᵥ p.1, p.2)) '' latticeSet x
  latticeSet_arith : ∀ x, ∀ p ∈ latticeSet x, ∀ q ∈ latticeSet x, p ≠ q →
    1 ≤ |PC674.Part1.dwForm (p.1 - q.1)| * (∑ i : Fin 6, (p.2 i - q.2 i) ^ 2)
  h_enum : ∃ enum : X → ℕ → (Fin 6 → ℝ) × (Fin 6 → ℝ),
    (∀ n, Measurable (fun x => enum x n)) ∧
    (∀ x, Set.range (enum x) = latticeSet x) ∧
    (∀ x, Function.Injective (enum x))
  h_open_hit : ∀ U : Set ((Fin 6 → ℝ) × (Fin 6 → ℝ)), IsOpen U →
    IsOpen {x : X | (latticeSet x ∩ U).Nonempty}
  h_basepoint_e3 : ∃ x₀ : X,
    (PC674.Part1.dwVec ![0, 0, 1] ![0, 0, 1], ![0, 0, 1, 0, 0, 0]) ∈ latticeSet x₀

attribute [instance] QuotientInput.topX QuotientInput.measX QuotientInput.borelX
  QuotientInput.probρ QuotientInput.openPosρ

/-! ### 1. Basic 3D and 6D Euclidean Vector Algebra -/

def e3 : Fin 3 → ℝ := ![0, 0, 1]

def z0 : Fin 6 → ℝ := ![0, 0, 1, 0, 0, 0]

noncomputable def eta : ℝ := 1 / 16

def normSq3 (v : Fin 3 → ℝ) : ℝ := dot3 v v

def normSq6 (z : Fin 6 → ℝ) : ℝ := ∑ i : Fin 6, (z i) ^ 2

lemma normSq3_eq (v : Fin 3 → ℝ) :
    normSq3 v = (v 0) ^ 2 + (v 1) ^ 2 + (v 2) ^ 2 := by
  simp [normSq3, dot3, Fin.sum_univ_three]
  ring

lemma normSq3_nonneg (v : Fin 3 → ℝ) : 0 ≤ normSq3 v := by
  rw [normSq3_eq]; positivity

lemma normSq6_nonneg (z : Fin 6 → ℝ) : 0 ≤ normSq6 z :=
  Finset.sum_nonneg fun _ _ => sq_nonneg _

lemma normSq3_eq_zero_iff (v : Fin 3 → ℝ) : normSq3 v = 0 ↔ v = 0 := by
  constructor
  · intro h
    rw [normSq3_eq] at h
    ext i
    fin_cases i <;> simp <;> nlinarith [sq_nonneg (v 0), sq_nonneg (v 1), sq_nonneg (v 2)]
  · rintro rfl; simp [normSq3_eq]

lemma dot3_comm (u v : Fin 3 → ℝ) : dot3 u v = dot3 v u := by
  simp [dot3, Fin.sum_univ_three]; ring

lemma dot3_cross3_right (a b : Fin 3 → ℝ) : dot3 b (cross3 a b) = 0 := by
  simp [dot3, cross3, Fin.sum_univ_three]; ring

lemma cross3_self (a : Fin 3 → ℝ) : cross3 a a = 0 := by
  ext i; fin_cases i <;> simp [cross3] <;> ring

lemma cross3_neg_left (a b : Fin 3 → ℝ) : cross3 (-a) b = -cross3 a b := by
  ext i; fin_cases i <;> simp [cross3] <;> ring

lemma cross3_add_left (a b c : Fin 3 → ℝ) : cross3 (a + b) c = cross3 a c + cross3 b c := by
  ext i; fin_cases i <;> simp [cross3] <;> ring

lemma cross3_sub_left (a b c : Fin 3 → ℝ) : cross3 (a - b) c = cross3 a c - cross3 b c := by
  ext i; fin_cases i <;> simp [cross3] <;> ring

lemma lagrange_cross3 (a b : Fin 3 → ℝ) :
    normSq3 (cross3 a b) + (dot3 a b) ^ 2 = normSq3 a * normSq3 b := by
  simp [normSq3_eq, dot3, cross3, Fin.sum_univ_three]
  ring

lemma normSq3_cross3_le (a b : Fin 3 → ℝ) :
    normSq3 (cross3 a b) ≤ normSq3 a * normSq3 b := by
  nlinarith [lagrange_cross3 a b, sq_nonneg (dot3 a b)]

lemma cauchy_schwarz_dot3 (a b : Fin 3 → ℝ) :
    (dot3 a b) ^ 2 ≤ normSq3 a * normSq3 b := by
  nlinarith [lagrange_cross3 a b, normSq3_nonneg (cross3 a b)]

lemma normSq3_sub_le (a b : Fin 3 → ℝ) :
    normSq3 (a - b) ≤ 2 * normSq3 a + 2 * normSq3 b := by
  simp only [normSq3_eq, Pi.sub_apply]
  nlinarith [sq_nonneg (a 0 + b 0), sq_nonneg (a 1 + b 1), sq_nonneg (a 2 + b 2)]

lemma normSq3_add_le (a b : Fin 3 → ℝ) :
    normSq3 (a + b) ≤ 2 * normSq3 a + 2 * normSq3 b := by
  simp only [normSq3_eq, Pi.add_apply]
  nlinarith [sq_nonneg (a 0 - b 0), sq_nonneg (a 1 - b 1), sq_nonneg (a 2 - b 2)]

lemma normSq3_tri_three (a b c : Fin 3 → ℝ) :
    normSq3 (a - b - c) ≤ 3 * normSq3 a + 3 * normSq3 b + 3 * normSq3 c := by
  simp only [normSq3_eq, Pi.sub_apply]
  nlinarith [sq_nonneg (a 0 + b 0), sq_nonneg (a 0 + c 0), sq_nonneg (b 0 - c 0),
    sq_nonneg (a 1 + b 1), sq_nonneg (a 1 + c 1), sq_nonneg (b 1 - c 1),
    sq_nonneg (a 2 + b 2), sq_nonneg (a 2 + c 2), sq_nonneg (b 2 - c 2)]

lemma normSq6_sub_le (a b : Fin 6 → ℝ) :
    normSq6 (a - b) ≤ 2 * normSq6 a + 2 * normSq6 b := by
  simp only [normSq6, Pi.sub_apply, Finset.mul_sum, ← Finset.sum_add_distrib]
  refine Finset.sum_le_sum fun i _ => ?_
  nlinarith [sq_nonneg (a i + b i)]

lemma normSq3_smul (c : ℝ) (v : Fin 3 → ℝ) :
    normSq3 (c • v) = c ^ 2 * normSq3 v := by
  simp [normSq3_eq]; ring

lemma dPart_sub (u v : Fin 6 → ℝ) : dPart (u - v) = dPart u - dPart v := by
  ext i; rfl

lemma wPart_sub (u v : Fin 6 → ℝ) : wPart (u - v) = wPart u - wPart v := by
  ext i; rfl

lemma mulVec_phiMat_injective (A : SL4) :
    Function.Injective (fun v : Fin 6 → ℝ => phiMat A *ᵥ v) := by
  intro u v huv
  have h1 : phiMat A⁻¹ *ᵥ (phiMat A *ᵥ u) = phiMat A⁻¹ *ᵥ (phiMat A *ᵥ v) :=
    congr_arg (phiMat A⁻¹ *ᵥ ·) huv
  rw [Matrix.mulVec_mulVec, Matrix.mulVec_mulVec, ← phiMat_mul, inv_mul_cancel, phiMat_one,
    Matrix.one_mulVec, Matrix.one_mulVec] at h1
  exact h1

lemma mulVec_phiMat_eq_iff (A : SL4) (u v : Fin 6 → ℝ) :
    phiMat A *ᵥ u = v ↔ u = phiMat A⁻¹ *ᵥ v := by
  constructor
  · intro h
    rw [← h, Matrix.mulVec_mulVec, ← phiMat_mul, inv_mul_cancel, phiMat_one, Matrix.one_mulVec]
  · intro h
    rw [h, Matrix.mulVec_mulVec, ← phiMat_mul, mul_inv_cancel, phiMat_one, Matrix.one_mulVec]

lemma dot3_rot3 (R : Matrix (Fin 3) (Fin 3) ℝ) (hR : Rᵀ * R = 1) (u v : Fin 3 → ℝ) :
    dot3 (R *ᵥ u) (R *ᵥ v) = dot3 u v := by
  change (R *ᵥ u) ⬝ᵥ (R *ᵥ v) = u ⬝ᵥ v
  rw [Matrix.dotProduct_mulVec, ← Matrix.mulVec_transpose, Matrix.mulVec_mulVec, hR,
    Matrix.one_mulVec]

/-! ### 2. The Open Window `W` and Rational Line Extraction -/

def inWindow (p : (Fin 6 → ℝ) × (Fin 6 → ℝ)) : Prop :=
  let d := dPart p.1
  let w := wPart p.1
  normSq3 (d - e3) < eta ^ 2 ∧
  (eta / 4) ^ 2 < (d 0) ^ 2 + (d 1) ^ 2 ∧
  |dot3 d w - dot3 d d| < eta * dot3 d d ∧
  normSq6 (p.2 - z0) < eta ^ 2

def windowSet : Set ((Fin 6 → ℝ) × (Fin 6 → ℝ)) := {p | inWindow p}

lemma continuous_dPart : Continuous (fun p : (Fin 6 → ℝ) × (Fin 6 → ℝ) => dPart p.1) :=
  continuous_pi fun _ => (continuous_apply _).comp continuous_fst

lemma continuous_wPart : Continuous (fun p : (Fin 6 → ℝ) × (Fin 6 → ℝ) => wPart p.1) :=
  continuous_pi fun _ => (continuous_apply _).comp continuous_fst

lemma continuous_dot3 {α : Type*} [TopologicalSpace α] {f g : α → Fin 3 → ℝ}
    (hf : Continuous f) (hg : Continuous g) : Continuous (fun x => dot3 (f x) (g x)) := by
  unfold dot3
  exact continuous_finsetSum _ fun i _ =>
    ((continuous_apply i).comp hf).mul ((continuous_apply i).comp hg)

lemma isOpen_windowSet : IsOpen windowSet := by
  have h1 : IsOpen {p : (Fin 6 → ℝ) × (Fin 6 → ℝ) | normSq3 (dPart p.1 - e3) < eta ^ 2} :=
    isOpen_lt (continuous_dot3 (continuous_dPart.sub continuous_const)
      (continuous_dPart.sub continuous_const)) continuous_const
  have h2 : IsOpen {p : (Fin 6 → ℝ) × (Fin 6 → ℝ) |
      (eta / 4) ^ 2 < (dPart p.1 0) ^ 2 + (dPart p.1 1) ^ 2} :=
    isOpen_lt continuous_const
      ((((continuous_apply (0 : Fin 3)).comp continuous_dPart).pow 2).add
       (((continuous_apply (1 : Fin 3)).comp continuous_dPart).pow 2))
  have h3 : IsOpen {p : (Fin 6 → ℝ) × (Fin 6 → ℝ) |
      |dot3 (dPart p.1) (wPart p.1) - dot3 (dPart p.1) (dPart p.1)| <
        eta * dot3 (dPart p.1) (dPart p.1)} :=
    isOpen_lt
      (((continuous_dot3 continuous_dPart continuous_wPart).sub
        (continuous_dot3 continuous_dPart continuous_dPart)).abs)
      (continuous_const.mul (continuous_dot3 continuous_dPart continuous_dPart))
  have h4 : IsOpen {p : (Fin 6 → ℝ) × (Fin 6 → ℝ) | normSq6 (p.2 - z0) < eta ^ 2} :=
    isOpen_lt (continuous_finsetSum _ fun i _ =>
      (((continuous_apply i).comp (continuous_snd.sub continuous_const)).pow 2)) continuous_const
  exact h1.inter (h2.inter (h3.inter h4))

lemma d2_bounds_of_inWindow {p : (Fin 6 → ℝ) × (Fin 6 → ℝ)} (hp : inWindow p) :
    1 - eta < dPart p.1 2 ∧ dPart p.1 2 < 1 + eta := by
  have h := hp.1
  rw [normSq3_eq] at h
  simp only [Pi.sub_apply, e3, Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_two,
    Matrix.head_cons, Matrix.tail_cons, sub_zero] at h
  have hsq : (dPart p.1 2 - 1) ^ 2 < eta ^ 2 := by
    nlinarith [sq_nonneg (dPart p.1 0), sq_nonneg (dPart p.1 1)]
  have habs : |dPart p.1 2 - 1| < eta := by
    have hη : 0 < eta := by unfold eta; norm_num
    rw [← sq_abs] at hsq
    nlinarith [abs_nonneg (dPart p.1 2 - 1)]
  rw [abs_lt] at habs
  constructor <;> linarith

lemma d2_pos_of_inWindow {p : (Fin 6 → ℝ) × (Fin 6 → ℝ)} (hp : inWindow p) :
    0 < dPart p.1 2 := by
  have h := (d2_bounds_of_inWindow hp).1
  unfold eta at h
  linarith

lemma dot3_dd_pos_of_inWindow {p : (Fin 6 → ℝ) × (Fin 6 → ℝ)} (hp : inWindow p) :
    0 < normSq3 (dPart p.1) := by
  rw [normSq3_eq]
  have hd2 := d2_pos_of_inWindow hp
  nlinarith [sq_nonneg (dPart p.1 0), sq_nonneg (dPart p.1 1), sq_pos_of_pos hd2]

lemma normSq3_d_lt_two_of_inWindow {p : (Fin 6 → ℝ) × (Fin 6 → ℝ)} (hp : inWindow p) :
    normSq3 (dPart p.1) < 2 := by
  have h1 := hp.1
  have h2 := (d2_bounds_of_inWindow hp).2
  rw [normSq3_eq] at h1 ⊢
  simp only [Pi.sub_apply, e3, Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_two,
    Matrix.head_cons, Matrix.tail_cons, sub_zero] at h1
  unfold eta at h1 h2
  nlinarith

noncomputable def gammaVal (v : Fin 6 → ℝ) : ℝ :=
  dot3 (dPart v) (wPart v) / dot3 (dPart v) (dPart v)

noncomputable def uVec (v : Fin 6 → ℝ) : Fin 3 → ℝ :=
  wPart v - gammaVal v • dPart v

noncomputable def pos0 (v : Fin 6 → ℝ) : Fin 2 → ℝ :=
  ![-(uVec v 1) / dPart v 2, uVec v 0 / dPart v 2]

noncomputable def vel (v : Fin 6 → ℝ) : Fin 2 → ℝ :=
  ![dPart v 0 / dPart v 2, dPart v 1 / dPart v 2]

noncomputable def toPlane (x : Fin 2 → ℝ) : PC000674.Plane :=
  WithLp.toLp 2 x

noncomputable def extractScaled (p : (Fin 6 → ℝ) × (Fin 6 → ℝ)) : PC000674.MarkedPoint :=
  (toPlane ((16 : ℝ) • pos0 p.1), toPlane ((16 : ℝ) • vel p.1))

lemma norm_sq_toPlane (x : Fin 2 → ℝ) :
    ‖toPlane x‖ ^ 2 = (x 0) ^ 2 + (x 1) ^ 2 := by
  rw [toPlane, EuclideanSpace.norm_sq_eq]
  simp [Fin.sum_univ_two]

lemma gamma_sub_one_abs_lt_of_inWindow {p : (Fin 6 → ℝ) × (Fin 6 → ℝ)} (hp : inWindow p) :
    |gammaVal p.1 - 1| < eta := by
  have hdd : 0 < dot3 (dPart p.1) (dPart p.1) := dot3_dd_pos_of_inWindow hp
  have h3 := hp.2.2.1
  unfold gammaVal
  have heq : dot3 (dPart p.1) (wPart p.1) / dot3 (dPart p.1) (dPart p.1) - 1 =
      (dot3 (dPart p.1) (wPart p.1) - dot3 (dPart p.1) (dPart p.1)) /
        dot3 (dPart p.1) (dPart p.1) := by
    field_simp
  rw [heq, abs_div, abs_of_pos hdd, div_lt_iff₀ hdd]
  exact h3

lemma dot3_uVec_dPart {v : Fin 6 → ℝ} (hdd : dot3 (dPart v) (dPart v) ≠ 0) :
    dot3 (uVec v) (dPart v) = 0 := by
  unfold uVec gammaVal
  have h : dot3 (wPart v - (dot3 (dPart v) (wPart v) / dot3 (dPart v) (dPart v)) • dPart v)
      (dPart v) =
      dot3 (dPart v) (wPart v) -
        (dot3 (dPart v) (wPart v) / dot3 (dPart v) (dPart v)) * dot3 (dPart v) (dPart v) := by
    simp [dot3, Fin.sum_univ_three]; ring
  rw [h, div_mul_cancel₀ _ hdd, sub_self]

lemma cross3_line_eq {v : Fin 6 → ℝ} (hdd : dot3 (dPart v) (dPart v) ≠ 0)
    (hd2 : dPart v 2 ≠ 0) (t : ℝ) :
    cross3 ![pos0 v 0 + t * vel v 0, pos0 v 1 + t * vel v 1, t] (dPart v) = uVec v := by
  have hdot := dot3_uVec_dPart hdd
  simp only [dot3, Fin.sum_univ_three] at hdot
  ext i
  fin_cases i
  · simp [cross3, pos0, vel]; field_simp [hd2]; ring
  · simp [cross3, pos0, vel]; field_simp [hd2]; ring
  · simp [cross3, pos0, vel]; field_simp [hd2]; linarith

lemma speed_bounds_of_inWindow {p : (Fin 6 → ℝ) × (Fin 6 → ℝ)} (hp : inWindow p) :
    (1 / 8 : ℝ) ≤ ‖(extractScaled p).2‖ ∧ ‖(extractScaled p).2‖ ≤ 2 := by
  have hd2_bounds := d2_bounds_of_inWindow hp
  have hd2_pos : 0 < dPart p.1 2 := d2_pos_of_inWindow hp
  have hd2_ne : dPart p.1 2 ≠ 0 := ne_of_gt hd2_pos
  have hnorm_sq : ‖(extractScaled p).2‖ ^ 2 =
      256 * ((dPart p.1 0) ^ 2 + (dPart p.1 1) ^ 2) / (dPart p.1 2) ^ 2 := by
    simp only [extractScaled, norm_sq_toPlane, Pi.smul_apply, smul_eq_mul, vel,
      Matrix.cons_val_zero, Matrix.cons_val_one]
    field_simp [hd2_ne]
    ring
  have hlow_xy : (eta / 4) ^ 2 < (dPart p.1 0) ^ 2 + (dPart p.1 1) ^ 2 := hp.2.1
  have hhigh_xy : (dPart p.1 0) ^ 2 + (dPart p.1 1) ^ 2 < eta ^ 2 := by
    have h1 := hp.1
    rw [normSq3_eq] at h1
    simp only [Pi.sub_apply, e3, Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_two,
      Matrix.head_cons, Matrix.tail_cons, sub_zero] at h1
    nlinarith [sq_nonneg (dPart p.1 2 - 1)]
  have hsq_pos : 0 < (dPart p.1 2) ^ 2 := sq_pos_of_pos hd2_pos
  unfold eta at hd2_bounds hlow_xy hhigh_xy
  constructor
  · have hsq_le : (1 / 8 : ℝ) ^ 2 ≤ ‖(extractScaled p).2‖ ^ 2 := by
      rw [hnorm_sq, le_div_iff₀ hsq_pos]
      nlinarith
    nlinarith [norm_nonneg (extractScaled p).2]
  · have hsq_le : ‖(extractScaled p).2‖ ^ 2 ≤ (2 : ℝ) ^ 2 := by
      rw [hnorm_sq, div_le_iff₀ hsq_pos]
      nlinarith
    nlinarith [norm_nonneg (extractScaled p).2]

/-! ### 3. Equivariance Under `shearN` and `rot3SL4` -/

lemma dPart_shearN (a : Fin 3 → ℝ) (v : Fin 6 → ℝ) :
    dPart (phiMat (shearN a) *ᵥ v) = dPart v := by
  conv_lhs => rw [← dwVec_dPart_wPart v]
  rw [phiMat_shearN, dPart_dwVec]

lemma wPart_shearN (a : Fin 3 → ℝ) (v : Fin 6 → ℝ) :
    wPart (phiMat (shearN a) *ᵥ v) = wPart v + cross3 a (dPart v) := by
  conv_lhs => rw [← dwVec_dPart_wPart v]
  rw [phiMat_shearN, wPart_dwVec]

lemma dot3_dw_shearN (a : Fin 3 → ℝ) (v : Fin 6 → ℝ) :
    dot3 (dPart v) (wPart (phiMat (shearN a) *ᵥ v)) = dot3 (dPart v) (wPart v) := by
  rw [wPart_shearN]
  have h : dot3 (dPart v) (wPart v + cross3 a (dPart v)) =
      dot3 (dPart v) (wPart v) + dot3 (dPart v) (cross3 a (dPart v)) := by
    simp [dot3, Fin.sum_univ_three]; ring
  rw [h, dot3_cross3_right, add_zero]

lemma inWindow_shearN_iff (a : Fin 3 → ℝ) (p : (Fin 6 → ℝ) × (Fin 6 → ℝ)) :
    inWindow (phiMat (shearN a) *ᵥ p.1, p.2) ↔ inWindow p := by
  simp only [inWindow, dPart_shearN, dot3_dw_shearN]

lemma gammaVal_shearN (a : Fin 3 → ℝ) (v : Fin 6 → ℝ) :
    gammaVal (phiMat (shearN a) *ᵥ v) = gammaVal v := by
  simp only [gammaVal, dPart_shearN, dot3_dw_shearN]

lemma uVec_shearN (a : Fin 3 → ℝ) (v : Fin 6 → ℝ) :
    uVec (phiMat (shearN a) *ᵥ v) = uVec v + cross3 a (dPart v) := by
  simp only [uVec, wPart_shearN, dPart_shearN, gammaVal_shearN]
  ext i; simp; ring

lemma pos0_shearN (a : Fin 3 → ℝ) {v : Fin 6 → ℝ} (hd2 : dPart v 2 ≠ 0) :
    pos0 (phiMat (shearN a) *ᵥ v) =
      ![pos0 v 0 + a 0 - a 2 * vel v 0, pos0 v 1 + a 1 - a 2 * vel v 1] := by
  ext i
  fin_cases i
  · simp [pos0, vel, dPart_shearN, uVec_shearN, cross3]; field_simp [hd2]; ring
  · simp [pos0, vel, dPart_shearN, uVec_shearN, cross3]; field_simp [hd2]; ring

lemma vel_shearN (a : Fin 3 → ℝ) (v : Fin 6 → ℝ) :
    vel (phiMat (shearN a) *ᵥ v) = vel v := by
  simp only [vel, dPart_shearN]

lemma extractScaled_shearN_horiz (a : PC000674.Plane) {p : (Fin 6 → ℝ) × (Fin 6 → ℝ)}
    (hp : inWindow p) :
    extractScaled (phiMat (shearN ![a 0 / 16, a 1 / 16, 0]) *ᵥ p.1, p.2) =
      ((extractScaled p).1 + a, (extractScaled p).2) := by
  have hd2 : dPart p.1 2 ≠ 0 := ne_of_gt (d2_pos_of_inWindow hp)
  apply Prod.ext
  · ext i
    fin_cases i
    · simp [extractScaled, toPlane, pos0_shearN _ hd2, vel_shearN]; ring
    · simp [extractScaled, toPlane, pos0_shearN _ hd2, vel_shearN]; ring
  · simp only [extractScaled, vel_shearN]

lemma extractScaled_shearN_time (t : ℝ) {p : (Fin 6 → ℝ) × (Fin 6 → ℝ)} (hp : inWindow p) :
    extractScaled (phiMat (shearN ![0, 0, -t]) *ᵥ p.1, p.2) =
      ((extractScaled p).1 + t • (extractScaled p).2, (extractScaled p).2) := by
  have hd2 : dPart p.1 2 ≠ 0 := ne_of_gt (d2_pos_of_inWindow hp)
  apply Prod.ext
  · ext i
    fin_cases i
    · simp [extractScaled, toPlane, pos0_shearN _ hd2, vel_shearN]; ring
    · simp [extractScaled, toPlane, pos0_shearN _ hd2, vel_shearN]; ring
  · simp only [extractScaled, vel_shearN]

/-- Matrix representation of a 2D linear isometry `R : Plane ≃ₗᵢ[ℝ] Plane` in the standard basis. -/
noncomputable def planeRotMat2 (R : PC000674.Plane ≃ₗᵢ[ℝ] PC000674.Plane) :
    Matrix (Fin 2) (Fin 2) ℝ :=
  LinearMap.toMatrix (EuclideanSpace.basisFun (Fin 2) ℝ).toBasis
    (EuclideanSpace.basisFun (Fin 2) ℝ).toBasis R.toLinearEquiv.toLinearMap

lemma planeRotMat2_mulVec (R : PC000674.Plane ≃ₗᵢ[ℝ] PC000674.Plane) (x : Fin 2 → ℝ) :
    R (toPlane x) = toPlane (planeRotMat2 R *ᵥ x) := by
  have h := LinearMap.toMatrix_mulVec_repr (EuclideanSpace.basisFun (Fin 2) ℝ).toBasis
    (EuclideanSpace.basisFun (Fin 2) ℝ).toBasis R.toLinearEquiv.toLinearMap (toPlane x)
  ext i
  have hi := congr_fun h i
  simpa [planeRotMat2, toPlane, EuclideanSpace.basisFun_repr] using hi.symm

lemma planeRotMat2_det (R : PC000674.Plane ≃ₗᵢ[ℝ] PC000674.Plane)
    (hdet : R.toLinearEquiv.toLinearMap.det = 1) :
    (planeRotMat2 R).det = 1 := by
  unfold planeRotMat2
  rw [LinearMap.det_toMatrix]
  exact hdet

lemma planeRotMat2_transpose_mul (R : PC000674.Plane ≃ₗᵢ[ℝ] PC000674.Plane) :
    (planeRotMat2 R)ᵀ * planeRotMat2 R = 1 := by
  ext j k
  have hinner := R.inner_map_map (EuclideanSpace.basisFun (Fin 2) ℝ j)
    (EuclideanSpace.basisFun (Fin 2) ℝ k)
  have hbasis : ∀ m : Fin 2,
      R (EuclideanSpace.basisFun (Fin 2) ℝ m) = toPlane (fun i => planeRotMat2 R i m) := by
    intro m
    have hm : EuclideanSpace.basisFun (Fin 2) ℝ m = toPlane (Pi.single m 1) := by
      ext i; simp [toPlane, EuclideanSpace.basisFun_apply]
    rw [hm, planeRotMat2_mulVec]
    congr 1; ext i; simp [Matrix.mulVec_single]
  rw [hbasis j, hbasis k] at hinner
  have hlhs : inner ℝ (toPlane fun i => planeRotMat2 R i j) (toPlane fun i => planeRotMat2 R i k) =
      ((planeRotMat2 R)ᵀ * planeRotMat2 R) j k := by
    simp [toPlane, EuclideanSpace.inner_eq_star_dotProduct, dotProduct, Matrix.mul_apply, mul_comm]
  have hrhs : inner ℝ (EuclideanSpace.basisFun (Fin 2) ℝ j) (EuclideanSpace.basisFun (Fin 2) ℝ k) =
      (1 : Matrix (Fin 2) (Fin 2) ℝ) j k := by
    rw [OrthonormalBasis.inner_eq_ite]
    simp [Matrix.one_apply]
  linarith

lemma planeRotMat2_mul_transpose (R : PC000674.Plane ≃ₗᵢ[ℝ] PC000674.Plane) :
    planeRotMat2 R * (planeRotMat2 R)ᵀ = 1 :=
  mul_eq_one_comm.mp (planeRotMat2_transpose_mul R)

lemma planeRotMat2_entries (R : PC000674.Plane ≃ₗᵢ[ℝ] PC000674.Plane)
    (hdet : R.toLinearEquiv.toLinearMap.det = 1) :
    planeRotMat2 R 1 1 = planeRotMat2 R 0 0 ∧
    planeRotMat2 R 1 0 = -(planeRotMat2 R 0 1) := by
  let M := planeRotMat2 R
  have hMdet : M.det = 1 := planeRotMat2_det R hdet
  have hMtM : Mᵀ * M = 1 := planeRotMat2_transpose_mul R
  have hadj : M.adjugate = Mᵀ := by
    have h1 : M * M.adjugate = 1 := by rw [Matrix.mul_adjugate, hMdet, one_smul]
    calc M.adjugate = (Mᵀ * M) * M.adjugate := by rw [hMtM, Matrix.one_mul]
      _ = Mᵀ * (M * M.adjugate) := by rw [Matrix.mul_assoc]
      _ = Mᵀ := by rw [h1, Matrix.mul_one]
  have h00 := congr_fun (congr_fun hadj 0) 0
  have h01 := congr_fun (congr_fun hadj 0) 1
  simp [Matrix.adjugate_fin_two] at h00 h01
  exact ⟨h00, by linarith⟩

noncomputable def planeRotMat3 (R : PC000674.Plane ≃ₗᵢ[ℝ] PC000674.Plane) :
    Matrix (Fin 3) (Fin 3) ℝ :=
  let M := planeRotMat2 R
  !![M 0 0, M 0 1, 0;
     M 1 0, M 1 1, 0;
     0,     0,     1]

lemma planeRotMat3_det (R : PC000674.Plane ≃ₗᵢ[ℝ] PC000674.Plane)
    (hdet : R.toLinearEquiv.toLinearMap.det = 1) :
    (planeRotMat3 R).det = 1 := by
  have h2 := planeRotMat2_det R hdet
  simp only [planeRotMat3, Matrix.det_fin_three, Matrix.det_fin_two] at h2 ⊢
  simp only [Matrix.of_apply, Matrix.cons_val', Matrix.cons_val_zero, Matrix.cons_val_one,
    Matrix.cons_val_two, Matrix.head_cons, Matrix.tail_cons, Matrix.empty_val']
  linarith

lemma planeRotMat3_mul_transpose (R : PC000674.Plane ≃ₗᵢ[ℝ] PC000674.Plane) :
    planeRotMat3 R * (planeRotMat3 R)ᵀ = 1 := by
  have h2 := planeRotMat2_mul_transpose R
  have h00 := congr_fun (congr_fun h2 0) 0
  have h01 := congr_fun (congr_fun h2 0) 1
  have h10 := congr_fun (congr_fun h2 1) 0
  have h11 := congr_fun (congr_fun h2 1) 1
  simp only [Matrix.mul_apply, Matrix.transpose_apply, Matrix.one_apply, Fin.sum_univ_two,
    Fin.isValue, ↓reduceIte, zero_ne_one, one_ne_zero] at h00 h01 h10 h11
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [planeRotMat3, Matrix.mul_apply, Fin.sum_univ_three] <;> linarith

lemma planeRotMat3_transpose_mul (R : PC000674.Plane ≃ₗᵢ[ℝ] PC000674.Plane) :
    (planeRotMat3 R)ᵀ * planeRotMat3 R = 1 :=
  mul_eq_one_comm.mp (planeRotMat3_mul_transpose R)

noncomputable def rotPlaneSL4 (R : PC000674.Plane ≃ₗᵢ[ℝ] PC000674.Plane)
    (hdet : R.toLinearEquiv.toLinearMap.det = 1) : SL4 :=
  rot3SL4 (planeRotMat3 R) (planeRotMat3_det R hdet)

lemma dPart_rotPlaneSL4 (R : PC000674.Plane ≃ₗᵢ[ℝ] PC000674.Plane)
    (hdet : R.toLinearEquiv.toLinearMap.det = 1) (v : Fin 6 → ℝ) :
    dPart (phiMat (rotPlaneSL4 R hdet) *ᵥ v) = planeRotMat3 R *ᵥ dPart v := by
  conv_lhs => rw [← dwVec_dPart_wPart v]
  rw [rotPlaneSL4, phiMat_rot3SL4 _ (planeRotMat3_mul_transpose R), dPart_dwVec]

lemma wPart_rotPlaneSL4 (R : PC000674.Plane ≃ₗᵢ[ℝ] PC000674.Plane)
    (hdet : R.toLinearEquiv.toLinearMap.det = 1) (v : Fin 6 → ℝ) :
    wPart (phiMat (rotPlaneSL4 R hdet) *ᵥ v) = planeRotMat3 R *ᵥ wPart v := by
  conv_lhs => rw [← dwVec_dPart_wPart v]
  rw [rotPlaneSL4, phiMat_rot3SL4 _ (planeRotMat3_mul_transpose R), wPart_dwVec]

lemma planeRotMat3_mulVec_e3 (R : PC000674.Plane ≃ₗᵢ[ℝ] PC000674.Plane) :
    planeRotMat3 R *ᵥ e3 = e3 := by
  ext i; fin_cases i <;>
    simp [planeRotMat3, e3, Matrix.mulVec, dotProduct, Fin.sum_univ_three]

lemma inWindow_rotPlaneSL4_iff (R : PC000674.Plane ≃ₗᵢ[ℝ] PC000674.Plane)
    (hdet : R.toLinearEquiv.toLinearMap.det = 1) (p : (Fin 6 → ℝ) × (Fin 6 → ℝ)) :
    inWindow (phiMat (rotPlaneSL4 R hdet) *ᵥ p.1, p.2) ↔ inWindow p := by
  have hRtR := planeRotMat3_transpose_mul R
  have hd_eq : normSq3 (planeRotMat3 R *ᵥ dPart p.1 - e3) = normSq3 (dPart p.1 - e3) := by
    have hsub : planeRotMat3 R *ᵥ dPart p.1 - e3 = planeRotMat3 R *ᵥ (dPart p.1 - e3) := by
      rw [Matrix.mulVec_sub, planeRotMat3_mulVec_e3]
    rw [hsub, normSq3, dot3_rot3 _ hRtR]
    rfl
  have hdd_eq : dot3 (planeRotMat3 R *ᵥ dPart p.1) (planeRotMat3 R *ᵥ dPart p.1) =
      dot3 (dPart p.1) (dPart p.1) := dot3_rot3 _ hRtR _ _
  have hdw_eq : dot3 (planeRotMat3 R *ᵥ dPart p.1) (planeRotMat3 R *ᵥ wPart p.1) =
      dot3 (dPart p.1) (wPart p.1) := dot3_rot3 _ hRtR _ _
  have hd2_eq : (planeRotMat3 R *ᵥ dPart p.1) 2 = dPart p.1 2 := by
    simp [planeRotMat3, Matrix.mulVec, dotProduct, Fin.sum_univ_three]
  have hxy_eq : (planeRotMat3 R *ᵥ dPart p.1) 0 ^ 2 + (planeRotMat3 R *ᵥ dPart p.1) 1 ^ 2 =
      (dPart p.1 0) ^ 2 + (dPart p.1 1) ^ 2 := by
    have hnorm : normSq3 (planeRotMat3 R *ᵥ dPart p.1) = normSq3 (dPart p.1) := hdd_eq
    rw [normSq3_eq, normSq3_eq, hd2_eq] at hnorm
    linarith
  simp only [inWindow, dPart_rotPlaneSL4, wPart_rotPlaneSL4, hd_eq, hxy_eq, hdw_eq, hdd_eq]

lemma extractScaled_rotPlaneSL4 (R : PC000674.Plane ≃ₗᵢ[ℝ] PC000674.Plane)
    (hdet : R.toLinearEquiv.toLinearMap.det = 1) (p : (Fin 6 → ℝ) × (Fin 6 → ℝ)) :
    extractScaled (phiMat (rotPlaneSL4 R hdet) *ᵥ p.1, p.2) =
      (R (extractScaled p).1, R (extractScaled p).2) := by
  have hRtR := planeRotMat3_transpose_mul R
  have hent := planeRotMat2_entries R hdet
  have hgamma : gammaVal (phiMat (rotPlaneSL4 R hdet) *ᵥ p.1) = gammaVal p.1 := by
    simp only [gammaVal, dPart_rotPlaneSL4, wPart_rotPlaneSL4, dot3_rot3 _ hRtR]
  have hu : uVec (phiMat (rotPlaneSL4 R hdet) *ᵥ p.1) = planeRotMat3 R *ᵥ uVec p.1 := by
    simp only [uVec, dPart_rotPlaneSL4, wPart_rotPlaneSL4, hgamma, Matrix.mulVec_sub,
      Matrix.mulVec_smul]
  have hd2 : (planeRotMat3 R *ᵥ dPart p.1) 2 = dPart p.1 2 := by
    simp [planeRotMat3, Matrix.mulVec, dotProduct, Fin.sum_univ_three]
  apply Prod.ext
  · simp only [extractScaled]
    rw [planeRotMat2_mulVec]
    congr 1
    ext i
    fin_cases i
    · simp [pos0, dPart_rotPlaneSL4, hu, planeRotMat3, Matrix.mulVec, dotProduct,
        Fin.sum_univ_three, Fin.sum_univ_two]
      rw [hent.1, hent.2]; ring
    · simp [pos0, dPart_rotPlaneSL4, hu, planeRotMat3, Matrix.mulVec, dotProduct,
        Fin.sum_univ_three, Fin.sum_univ_two]
      rw [hent.1, hent.2]; ring
  · simp only [extractScaled]
    rw [planeRotMat2_mulVec]
    congr 1
    ext i
    fin_cases i
    · simp [vel, dPart_rotPlaneSL4, planeRotMat3, Matrix.mulVec, dotProduct,
        Fin.sum_univ_three, Fin.sum_univ_two]; ring
    · simp [vel, dPart_rotPlaneSL4, planeRotMat3, Matrix.mulVec, dotProduct,
        Fin.sum_univ_three, Fin.sum_univ_two]; ring

/-! ### 4. Deterministic Separation and Local Finiteness -/

lemma separation_of_inWindow (Q : QuotientInput) (x : Q.X)
    {p q : (Fin 6 → ℝ) × (Fin 6 → ℝ)}
    (hpL : p ∈ Q.latticeSet x) (hqL : q ∈ Q.latticeSet x)
    (hpW : inWindow p) (hqW : inWindow q) (hpq : p ≠ q) (t : ℝ) :
    1 ≤ ‖((extractScaled p).1 + t • (extractScaled p).2) -
          ((extractScaled q).1 + t • (extractScaled q).2)‖ := by
  by_contra hlt
  push Not at hlt
  set xp := pos0 p.1
  set vp := vel p.1
  set xq := pos0 q.1
  set vq := vel q.1
  set r : Fin 3 → ℝ := ![(xq 0 + t * vq 0) - (xp 0 + t * vp 0),
                         (xq 1 + t * vq 1) - (xp 1 + t * vp 1), 0]
  have hr_sq : normSq3 r < eta ^ 2 := by
    have hnorm : ‖((extractScaled p).1 + t • (extractScaled p).2) -
        ((extractScaled q).1 + t • (extractScaled q).2)‖ ^ 2 =
        256 * normSq3 r := by
      have hvec : ((extractScaled p).1 + t • (extractScaled p).2) -
          ((extractScaled q).1 + t • (extractScaled q).2) =
          toPlane ![(16 : ℝ) * ((xp 0 + t * vp 0) - (xq 0 + t * vq 0)),
                    (16 : ℝ) * ((xp 1 + t * vp 1) - (xq 1 + t * vq 1))] := by
        ext i; fin_cases i <;>
          simp [extractScaled, toPlane, xp, vp, xq, vq] <;> ring
      rw [hvec, norm_sq_toPlane, normSq3_eq]
      simp [r]; ring
    have hlt_sq : ‖((extractScaled p).1 + t • (extractScaled p).2) -
        ((extractScaled q).1 + t • (extractScaled q).2)‖ ^ 2 < 1 := by
      nlinarith [norm_nonneg (((extractScaled p).1 + t • (extractScaled p).2) -
        ((extractScaled q).1 + t • (extractScaled q).2))]
    unfold eta
    linarith
  set rp : Fin 3 → ℝ := ![xp 0 + t * vp 0, xp 1 + t * vp 1, t]
  set rq : Fin 3 → ℝ := ![xq 0 + t * vq 0, xq 1 + t * vq 1, t]
  have hr_eq : rq - rp = r := by
    ext i; fin_cases i <;> simp [rp, rq, r]
  set A : SL4 := shearN (-rp)
  set x' : Q.X := Q.act A x
  set p' : (Fin 6 → ℝ) × (Fin 6 → ℝ) := (phiMat A *ᵥ p.1, p.2)
  set q' : (Fin 6 → ℝ) × (Fin 6 → ℝ) := (phiMat A *ᵥ q.1, q.2)
  have hp'L : p' ∈ Q.latticeSet x' := by
    rw [Q.latticeSet_act]; exact ⟨p, hpL, rfl⟩
  have hq'L : q' ∈ Q.latticeSet x' := by
    rw [Q.latticeSet_act]; exact ⟨q, hqL, rfl⟩
  have hpq' : p' ≠ q' := by
    intro heq
    apply hpq
    apply Prod.ext
    · exact mulVec_phiMat_injective A (congr_arg Prod.fst heq)
    · simpa [p', q'] using congr_arg Prod.snd heq
  have harith := Q.latticeSet_arith x' p' hp'L q' hq'L hpq'
  have hdp_dd : dot3 (dPart p.1) (dPart p.1) ≠ 0 := ne_of_gt (dot3_dd_pos_of_inWindow hpW)
  have hdq_dd : dot3 (dPart q.1) (dPart q.1) ≠ 0 := ne_of_gt (dot3_dd_pos_of_inWindow hqW)
  have hdp2 : dPart p.1 2 ≠ 0 := ne_of_gt (d2_pos_of_inWindow hpW)
  have hdq2 : dPart q.1 2 ≠ 0 := ne_of_gt (d2_pos_of_inWindow hqW)
  have hwp' : wPart p'.1 = gammaVal p.1 • dPart p.1 := by
    change wPart (phiMat (shearN (-rp)) *ᵥ p.1) = _
    rw [wPart_shearN, cross3_neg_left, cross3_line_eq hdp_dd hdp2 t]
    unfold uVec; ext i; simp
  have hwq' : wPart q'.1 = gammaVal q.1 • dPart q.1 + cross3 r (dPart q.1) := by
    change wPart (phiMat (shearN (-rp)) *ᵥ q.1) = _
    rw [wPart_shearN, cross3_neg_left]
    have hline := cross3_line_eq hdq_dd hdq2 t
    have hsplit : cross3 r (dPart q.1) = cross3 rq (dPart q.1) - cross3 rp (dPart q.1) := by
      rw [← hr_eq, cross3_sub_left]
    rw [hline] at hsplit
    unfold uVec at hsplit
    ext i
    have hi := congr_fun hsplit i
    simp only [Pi.add_apply, Pi.sub_apply, Pi.neg_apply, Pi.smul_apply, smul_eq_mul] at hi ⊢
    linarith
  have hdp' : dPart p'.1 = dPart p.1 := dPart_shearN (-rp) p.1
  have hdq' : dPart q'.1 = dPart q.1 := dPart_shearN (-rp) q.1
  set D : Fin 3 → ℝ := dPart p.1 - dPart q.1
  set W : Fin 3 → ℝ := (gammaVal p.1 • dPart p.1 - e3) -
                       (gammaVal q.1 • dPart q.1 - e3) -
                       cross3 r (dPart q.1)
  have hdw_eq : dwForm (p'.1 - q'.1) = dot3 D W := by
    unfold dwForm
    rw [dPart_sub, wPart_sub, hdp', hdq', hwp', hwq']
    congr 1
    ext i; simp [W]; ring
  have hD_bound : normSq3 D < 4 * eta ^ 2 := by
    have hsub : D = (dPart p.1 - e3) - (dPart q.1 - e3) := by ext i; simp [D]
    rw [hsub]
    linarith [normSq3_sub_le (dPart p.1 - e3) (dPart q.1 - e3), hpW.1, hqW.1]
  have hZ_bound : normSq6 (p.2 - q.2) < 4 * eta ^ 2 := by
    have hsub : p.2 - q.2 = (p.2 - z0) - (q.2 - z0) := by ext i; simp
    rw [hsub]
    linarith [normSq6_sub_le (p.2 - z0) (q.2 - z0), hpW.2.2.2, hqW.2.2.2]
  have hgp_bound : normSq3 (gammaVal p.1 • dPart p.1 - e3) < 6 * eta ^ 2 := by
    have hsplit : gammaVal p.1 • dPart p.1 - e3 =
        (gammaVal p.1 - 1) • dPart p.1 + (dPart p.1 - e3) := by
      ext i; simp; ring
    rw [hsplit]
    have h1 := normSq3_add_le ((gammaVal p.1 - 1) • dPart p.1) (dPart p.1 - e3)
    rw [normSq3_smul] at h1
    have hg : (gammaVal p.1 - 1) ^ 2 < eta ^ 2 := by
      rw [← sq_abs]
      have hga := gamma_sub_one_abs_lt_of_inWindow hpW
      nlinarith [abs_nonneg (gammaVal p.1 - 1)]
    have hd : normSq3 (dPart p.1) < 2 := normSq3_d_lt_two_of_inWindow hpW
    nlinarith [normSq3_nonneg (dPart p.1), hpW.1]
  have hgq_bound : normSq3 (gammaVal q.1 • dPart q.1 - e3) < 6 * eta ^ 2 := by
    have hsplit : gammaVal q.1 • dPart q.1 - e3 =
        (gammaVal q.1 - 1) • dPart q.1 + (dPart q.1 - e3) := by
      ext i; simp; ring
    rw [hsplit]
    have h1 := normSq3_add_le ((gammaVal q.1 - 1) • dPart q.1) (dPart q.1 - e3)
    rw [normSq3_smul] at h1
    have hg : (gammaVal q.1 - 1) ^ 2 < eta ^ 2 := by
      rw [← sq_abs]
      have hga := gamma_sub_one_abs_lt_of_inWindow hqW
      nlinarith [abs_nonneg (gammaVal q.1 - 1)]
    have hd : normSq3 (dPart q.1) < 2 := normSq3_d_lt_two_of_inWindow hqW
    nlinarith [normSq3_nonneg (dPart q.1), hqW.1]
  have hcr_bound : normSq3 (cross3 r (dPart q.1)) < 2 * eta ^ 2 := by
    have h1 := normSq3_cross3_le r (dPart q.1)
    have hd : normSq3 (dPart q.1) < 2 := normSq3_d_lt_two_of_inWindow hqW
    nlinarith [normSq3_nonneg r, normSq3_nonneg (dPart q.1)]
  have hW_bound : normSq3 W < 42 * eta ^ 2 := by
    linarith [normSq3_tri_three (gammaVal p.1 • dPart p.1 - e3)
      (gammaVal q.1 • dPart q.1 - e3) (cross3 r (dPart q.1))]
  have hcs : (dot3 D W) ^ 2 < 168 * eta ^ 4 := by
    have h1 := cauchy_schwarz_dot3 D W
    nlinarith [normSq3_nonneg D, normSq3_nonneg W]
  have hprod_sq : (|dwForm (p'.1 - q'.1)| * normSq6 (p.2 - q.2)) ^ 2 < 1 := by
    rw [hdw_eq, mul_pow, sq_abs]
    have hZ_sq : (normSq6 (p.2 - q.2)) ^ 2 < (4 * eta ^ 2) ^ 2 := by
      nlinarith [normSq6_nonneg (p.2 - q.2)]
    have h1 : (dot3 D W) ^ 2 * (normSq6 (p.2 - q.2)) ^ 2 <
        (168 * eta ^ 4) * (4 * eta ^ 2) ^ 2 := by
      nlinarith [sq_nonneg (dot3 D W), sq_nonneg (normSq6 (p.2 - q.2))]
    have hnum : (168 * eta ^ 4) * (4 * eta ^ 2) ^ 2 < 1 := by
      unfold eta; norm_num
    linarith
  have harith' : 1 ≤ |dwForm (p'.1 - q'.1)| * normSq6 (p.2 - q.2) := by
    simpa [p', q', normSq6] using harith
  nlinarith [mul_nonneg (abs_nonneg (dwForm (p'.1 - q'.1))) (normSq6_nonneg (p.2 - q.2))]

lemma finite_inter_compact_of_separated {S : Set PC000674.MarkedPoint}
    (hsep : ∀ a ∈ S, ∀ b ∈ S, a ≠ b → 1 ≤ ‖a.1 - b.1‖)
    {K : Set PC000674.Plane} (hK : IsCompact K) :
    (S ∩ Prod.fst ⁻¹' K).Finite := by
  let S' := S ∩ Prod.fst ⁻¹' K
  have hinj : Set.InjOn Prod.fst S' := by
    intro a ha b hb hab
    by_contra hne
    have h1 := hsep a ha.1 b hb.1 hne
    rw [hab, sub_self, norm_zero] at h1
    linarith
  have hT_sub : Prod.fst '' S' ⊆ K := by
    rintro _ ⟨a, ha, rfl⟩; exact ha.2
  have hcover : K ⊆ ⋃ y ∈ K, Metric.ball y (1 / 2 : ℝ) := by
    intro y hy
    exact Set.mem_biUnion hy (Metric.mem_ball_self (by norm_num))
  obtain ⟨F, -, hFfin, hKF⟩ := hK.elim_finite_subcover_image (fun y _ => Metric.isOpen_ball) hcover
  have hfin_union : (⋃ y ∈ F, (Prod.fst '' S') ∩ Metric.ball y (1 / 2 : ℝ)).Finite := by
    refine hFfin.biUnion fun y _ => ?_
    have hsub : ((Prod.fst '' S') ∩ Metric.ball y (1 / 2 : ℝ)).Subsingleton := by
      rintro _ ⟨⟨a, ha, rfl⟩, haB⟩ _ ⟨⟨b, hb, rfl⟩, hbB⟩
      by_contra hne
      have hab : a ≠ b := fun h => hne (congr_arg Prod.fst h)
      have h1 : 1 ≤ dist a.1 b.1 := by rw [dist_eq_norm]; exact hsep a ha.1 b hb.1 hab
      have h2 : dist a.1 b.1 < 1 := by
        calc dist a.1 b.1 ≤ dist a.1 y + dist y b.1 := dist_triangle a.1 y b.1
          _ = dist a.1 y + dist b.1 y := by rw [dist_comm y b.1]
          _ < 1 / 2 + 1 / 2 := add_lt_add (Metric.mem_ball.mp haB) (Metric.mem_ball.mp hbB)
          _ = 1 := by norm_num
      linarith
    exact hsub.finite
  have hfin_img : (Prod.fst '' S').Finite := by
    refine hfin_union.subset fun x hx => ?_
    obtain ⟨y, hyF, hyB⟩ := Set.mem_iUnion₂.mp (hKF (hT_sub hx))
    exact Set.mem_biUnion hyF ⟨hx, hyB⟩
  exact hfin_img.of_finite_image hinj

/-! ### 5. The Extraction Map `gasMap`, Equivariance, and Measurability -/

def gasMap (Q : QuotientInput) (x : Q.X) : PC000674.Configuration :=
  ⟨extractScaled '' (Q.latticeSet x ∩ windowSet)⟩

lemma gasMap_shearN_horiz (Q : QuotientInput) (a : PC000674.Plane) (x : Q.X) :
    gasMap Q (Q.act (shearN ![a 0 / 16, a 1 / 16, 0]) x) =
      PC000674.translate a (gasMap Q x) := by
  simp only [gasMap, PC000674.translate]
  congr 1
  ext y
  simp only [Q.latticeSet_act, Set.mem_image, Set.mem_inter_iff, windowSet, Set.mem_ofPred_eq]
  constructor
  · rintro ⟨_, ⟨⟨p, hpL, rfl⟩, hpW⟩, rfl⟩
    have hpW' : inWindow p := (inWindow_shearN_iff _ p).mp hpW
    refine ⟨extractScaled p, ⟨p, ⟨hpL, hpW'⟩, rfl⟩, ?_⟩
    exact (extractScaled_shearN_horiz a hpW').symm
  · rintro ⟨_, ⟨p, ⟨hpL, hpW⟩, rfl⟩, rfl⟩
    refine ⟨(phiMat (shearN ![a 0 / 16, a 1 / 16, 0]) *ᵥ p.1, p.2),
      ⟨⟨p, hpL, rfl⟩, (inWindow_shearN_iff _ p).mpr hpW⟩, ?_⟩
    exact extractScaled_shearN_horiz a hpW

lemma gasMap_shearN_e0 (Q : QuotientInput) (t : ℝ) (x : Q.X) :
    gasMap Q (Q.act (shearN ![t, 0, 0]) x) =
      PC000674.translate (toPlane ![16 * t, 0]) (gasMap Q x) := by
  have hvec : ![(toPlane ![16 * t, 0]) 0 / 16, (toPlane ![16 * t, 0]) 1 / 16, 0] =
      (![t, 0, 0] : Fin 3 → ℝ) := by
    ext i; fin_cases i <;> simp [toPlane]
  rw [← hvec]
  exact gasMap_shearN_horiz Q (toPlane ![16 * t, 0]) x

lemma gasMap_shearN_time (Q : QuotientInput) (t : ℝ) (x : Q.X) :
    gasMap Q (Q.act (shearN ![0, 0, -t]) x) =
      PC000674.advance t (gasMap Q x) := by
  simp only [gasMap, PC000674.advance]
  congr 1
  ext y
  simp only [Q.latticeSet_act, Set.mem_image, Set.mem_inter_iff, windowSet, Set.mem_ofPred_eq]
  constructor
  · rintro ⟨_, ⟨⟨p, hpL, rfl⟩, hpW⟩, rfl⟩
    have hpW' : inWindow p := (inWindow_shearN_iff _ p).mp hpW
    refine ⟨extractScaled p, ⟨p, ⟨hpL, hpW'⟩, rfl⟩, ?_⟩
    exact (extractScaled_shearN_time t hpW').symm
  · rintro ⟨_, ⟨p, ⟨hpL, hpW⟩, rfl⟩, rfl⟩
    refine ⟨(phiMat (shearN ![0, 0, -t]) *ᵥ p.1, p.2),
      ⟨⟨p, hpL, rfl⟩, (inWindow_shearN_iff _ p).mpr hpW⟩, ?_⟩
    exact extractScaled_shearN_time t hpW

lemma gasMap_rotPlaneSL4 (Q : QuotientInput) (R : PC000674.Plane ≃ₗᵢ[ℝ] PC000674.Plane)
    (hdet : R.toLinearEquiv.toLinearMap.det = 1) (x : Q.X) :
    gasMap Q (Q.act (rotPlaneSL4 R hdet) x) =
      PC000674.rotate R (gasMap Q x) := by
  simp only [gasMap, PC000674.rotate]
  congr 1
  ext y
  simp only [Q.latticeSet_act, Set.mem_image, Set.mem_inter_iff, windowSet, Set.mem_ofPred_eq]
  constructor
  · rintro ⟨_, ⟨⟨p, hpL, rfl⟩, hpW⟩, rfl⟩
    have hpW' : inWindow p := (inWindow_rotPlaneSL4_iff R hdet p).mp hpW
    refine ⟨extractScaled p, ⟨p, ⟨hpL, hpW'⟩, rfl⟩, ?_⟩
    exact (extractScaled_rotPlaneSL4 R hdet p).symm
  · rintro ⟨_, ⟨p, ⟨hpL, hpW⟩, rfl⟩, rfl⟩
    refine ⟨(phiMat (rotPlaneSL4 R hdet) *ᵥ p.1, p.2),
      ⟨⟨p, hpL, rfl⟩, (inWindow_rotPlaneSL4_iff R hdet p).mpr hpW⟩, ?_⟩
    exact extractScaled_rotPlaneSL4 R hdet p

lemma measurable_toPlane : Measurable toPlane :=
  (EuclideanSpace.equiv (Fin 2) ℝ).symm.continuous.measurable

lemma measurable_dPart_vec : Measurable dPart :=
  (continuous_pi fun i => continuous_apply (⟨i.1, by omega⟩ : Fin 6)).measurable

lemma measurable_wPart_vec : Measurable wPart :=
  (continuous_pi fun i => continuous_apply (⟨i.1 + 3, by omega⟩ : Fin 6)).measurable

lemma measurable_dot3_vec {α : Type*} [MeasurableSpace α] {f g : α → Fin 3 → ℝ}
    (hf : Measurable f) (hg : Measurable g) : Measurable (fun x => dot3 (f x) (g x)) := by
  unfold dot3
  exact Finset.measurable_sum _ fun i _ =>
    ((measurable_pi_apply i).comp hf).mul ((measurable_pi_apply i).comp hg)

lemma measurable_gammaVal : Measurable gammaVal :=
  (measurable_dot3_vec measurable_dPart_vec measurable_wPart_vec).div
    (measurable_dot3_vec measurable_dPart_vec measurable_dPart_vec)

lemma measurable_uVec : Measurable uVec := by
  refine Measurable.of_eval fun i => ?_
  exact ((measurable_pi_apply i).comp measurable_wPart_vec).sub
    (measurable_gammaVal.mul ((measurable_pi_apply i).comp measurable_dPart_vec))

lemma measurable_pos0 : Measurable pos0 := by
  refine Measurable.of_eval fun i => ?_
  fin_cases i
  · exact (((measurable_pi_apply (1 : Fin 3)).comp measurable_uVec).neg).div
      ((measurable_pi_apply (2 : Fin 3)).comp measurable_dPart_vec)
  · exact ((measurable_pi_apply (0 : Fin 3)).comp measurable_uVec).div
      ((measurable_pi_apply (2 : Fin 3)).comp measurable_dPart_vec)

lemma measurable_vel : Measurable vel := by
  refine Measurable.of_eval fun i => ?_
  fin_cases i
  · exact ((measurable_pi_apply (0 : Fin 3)).comp measurable_dPart_vec).div
      ((measurable_pi_apply (2 : Fin 3)).comp measurable_dPart_vec)
  · exact ((measurable_pi_apply (1 : Fin 3)).comp measurable_dPart_vec).div
      ((measurable_pi_apply (2 : Fin 3)).comp measurable_dPart_vec)

lemma measurable_extractScaled : Measurable extractScaled := by
  refine Measurable.prodMk ?_ ?_
  · refine measurable_toPlane.comp ?_
    refine Measurable.of_eval fun i => ?_
    exact measurable_const.mul ((measurable_pi_apply i).comp (measurable_pos0.comp measurable_fst))
  · refine measurable_toPlane.comp ?_
    refine Measurable.of_eval fun i => ?_
    exact measurable_const.mul ((measurable_pi_apply i).comp (measurable_vel.comp measurable_fst))

lemma encard_toENNReal_eq_tsum (I : Set ℕ) :
    (I.encard : ENNReal) = ∑' k : ℕ, I.indicator (fun _ => (1 : ENNReal)) k := by
  by_cases hfin : I.Finite
  · let F := hfin.toFinset
    have hcard : I.encard = (F.card : ENat) := hfin.encard_eq_coe_toFinset_card
    rw [hcard]
    have htsum : (∑' k : ℕ, I.indicator (fun _ => (1 : ENNReal)) k) =
        ∑ k ∈ F, I.indicator (fun _ => (1 : ENNReal)) k := by
      refine tsum_eq_sum fun k hk => ?_
      have hkI : k ∉ I := by simpa [F] using hk
      exact Set.indicator_of_notMem hkI _
    rw [htsum]
    have hsum : (∑ k ∈ F, I.indicator (fun _ => (1 : ENNReal)) k) = (F.card : ENNReal) := by
      calc ∑ k ∈ F, I.indicator (fun _ => (1 : ENNReal)) k
          = ∑ _k ∈ F, (1 : ENNReal) := by
              refine Finset.sum_congr rfl fun k hk => ?_
              have hkI : k ∈ I := by simpa [F] using hk
              exact Set.indicator_of_mem hkI _
        _ = (F.card : ENNReal) := by simp
    rw [hsum]
    simp
  · have hinf : I.Infinite := hfin
    rw [hinf.encard_eq]
    change (⊤ : ENNReal) = ∑' k : ℕ, I.indicator (fun _ => (1 : ENNReal)) k
    symm
    refine ENNReal.eq_top_of_forall_nnreal_le fun r => ?_
    obtain ⟨N, hN⟩ := exists_nat_gt (r : ℝ)
    obtain ⟨F, hFI, hFcard⟩ := hinf.exists_subset_card_eq N
    have hle1 : (r : ENNReal) ≤ (N : ENNReal) := by
      exact_mod_cast le_of_lt hN
    have hle2 : (N : ENNReal) ≤ ∑ k ∈ F, I.indicator (fun _ => (1 : ENNReal)) k := by
      have hsum : (∑ k ∈ F, I.indicator (fun _ => (1 : ENNReal)) k) = (F.card : ENNReal) := by
        calc ∑ k ∈ F, I.indicator (fun _ => (1 : ENNReal)) k
            = ∑ _k ∈ F, (1 : ENNReal) := by
                refine Finset.sum_congr rfl fun k hk => ?_
                exact Set.indicator_of_mem (hFI hk) _
          _ = (F.card : ENNReal) := by simp
      rw [hsum, hFcard]
    exact hle1.trans (hle2.trans (ENNReal.sum_le_tsum F))

lemma measurable_gasMap (Q : QuotientInput) : Measurable (gasMap Q) := by
  obtain ⟨enum, henum_meas, henum_range, henum_inj⟩ := Q.h_enum
  apply measurable_generateFrom
  rintro _ ⟨B, n, hB, rfl⟩
  let A : ℕ → Set Q.X := fun k => {x : Q.X | inWindow (enum x k) ∧ extractScaled (enum x k) ∈ B}
  let g : Q.X → ENNReal := fun x => ∑' k : ℕ, (A k).indicator (fun _ => (1 : ENNReal)) x
  have hg_meas : Measurable g := by
    refine Measurable.tsum fun k => ?_
    have hAk : MeasurableSet (A k) := by
      have hW : MeasurableSet windowSet := isOpen_windowSet.measurableSet
      have hWB : MeasurableSet (windowSet ∩ extractScaled ⁻¹' B) :=
        hW.inter (hB.preimage measurable_extractScaled)
      exact hWB.preimage (henum_meas k)
    exact measurable_const.indicator hAk
  have hg_eq : ∀ x : Q.X, (((gasMap Q x).particles ∩ B).encard : ENNReal) = g x := by
    intro x
    let I : Set ℕ := {k : ℕ | inWindow (enum x k) ∧ extractScaled (enum x k) ∈ B}
    have himg : (fun k => extractScaled (enum x k)) '' I = (gasMap Q x).particles ∩ B := by
      ext y
      simp only [Set.mem_image, I, Set.mem_ofPred_eq, Set.mem_inter_iff, gasMap, windowSet]
      constructor
      · rintro ⟨k, ⟨hkW, hkB⟩, rfl⟩
        exact ⟨⟨enum x k, ⟨by rw [← henum_range x]; exact Set.mem_range_self k, hkW⟩, rfl⟩, hkB⟩
      · rintro ⟨⟨p, ⟨hpL, hpW⟩, rfl⟩, hpB⟩
        rw [← henum_range x] at hpL
        obtain ⟨k, rfl⟩ := hpL
        exact ⟨k, ⟨hpW, hpB⟩, rfl⟩
    have hinj : Set.InjOn (fun k => extractScaled (enum x k)) I := by
      intro k1 hk1 k2 hk2 heq
      change extractScaled (enum x k1) = extractScaled (enum x k2) at heq
      apply henum_inj x
      by_contra hne
      have hp1 : enum x k1 ∈ Q.latticeSet x := by
        rw [← henum_range x]; exact Set.mem_range_self k1
      have hp2 : enum x k2 ∈ Q.latticeSet x := by
        rw [← henum_range x]; exact Set.mem_range_self k2
      have hsep := separation_of_inWindow Q x hp1 hp2 hk1.1 hk2.1 hne 0
      simp only [zero_smul, add_zero] at hsep
      rw [heq, sub_self, norm_zero] at hsep
      linarith
    rw [← himg, hinj.encard_image, encard_toENNReal_eq_tsum I]
    dsimp only [g]
    refine tsum_congr fun k => ?_
    by_cases hk : k ∈ I
    · have hxA : x ∈ A k := hk
      rw [Set.indicator_of_mem hk, Set.indicator_of_mem hxA]
    · have hxA : x ∉ A k := hk
      rw [Set.indicator_of_notMem hk, Set.indicator_of_notMem hxA]
  have hpre : gasMap Q ⁻¹' {C : PC000674.Configuration | (C.particles ∩ B).encard = n} =
      g ⁻¹' {(n : ENNReal)} := by
    ext x
    simp only [Set.mem_preimage, Set.mem_ofPred_eq, Set.mem_singleton_iff]
    rw [← hg_eq x]
    exact ENat.toENNReal_inj.symm
  rw [hpre]
  exact (measurableSet_singleton _).preimage hg_meas

lemma measurable_map_configuration (φ : PC000674.MarkedPoint ≃ PC000674.MarkedPoint)
    (hφ : Measurable φ) :
    Measurable (fun C : PC000674.Configuration =>
      (⟨φ '' C.particles⟩ : PC000674.Configuration)) := by
  apply measurable_generateFrom
  rintro _ ⟨B, n, hB, rfl⟩
  have hpre : (fun C : PC000674.Configuration => (⟨φ '' C.particles⟩ : PC000674.Configuration)) ⁻¹'
      {C | (C.particles ∩ B).encard = n} =
      {C : PC000674.Configuration | (C.particles ∩ φ ⁻¹' B).encard = n} := by
    ext C
    simp only [Set.mem_preimage, Set.mem_ofPred_eq]
    have himg : φ '' (C.particles ∩ φ ⁻¹' B) = (φ '' C.particles) ∩ B := by
      ext y
      constructor
      · rintro ⟨x, ⟨hxC, hxB⟩, rfl⟩; exact ⟨⟨x, hxC, rfl⟩, hxB⟩
      · rintro ⟨⟨x, hxC, rfl⟩, hxB⟩; exact ⟨x, ⟨hxC, hxB⟩, rfl⟩
    rw [← himg, φ.injective.injOn.encard_image]
  rw [hpre]
  exact MeasurableSpace.measurableSet_generateFrom ⟨φ ⁻¹' B, n, hB.preimage hφ, rfl⟩

lemma measurable_translate (a : PC000674.Plane) : Measurable (PC000674.translate a) := by
  let φ : PC000674.MarkedPoint ≃ PC000674.MarkedPoint :=
    { toFun := fun p => (p.1 + a, p.2)
      invFun := fun p => (p.1 - a, p.2)
      left_inv := fun p => by simp
      right_inv := fun p => by simp }
  have hφ : Measurable φ :=
    ((continuous_fst.add continuous_const).prodMk continuous_snd).measurable
  exact measurable_map_configuration φ hφ

lemma measurable_rotate (R : PC000674.Plane ≃ₗᵢ[ℝ] PC000674.Plane) :
    Measurable (PC000674.rotate R) := by
  let φ : PC000674.MarkedPoint ≃ PC000674.MarkedPoint :=
    { toFun := fun p => (R p.1, R p.2)
      invFun := fun p => (R.symm p.1, R.symm p.2)
      left_inv := fun p => by simp
      right_inv := fun p => by simp }
  have hφ : Measurable φ :=
    ((R.continuous.comp continuous_fst).prodMk (R.continuous.comp continuous_snd)).measurable
  exact measurable_map_configuration φ hφ

lemma measurable_advance (t : ℝ) : Measurable (PC000674.advance t) := by
  let φ : PC000674.MarkedPoint ≃ PC000674.MarkedPoint :=
    { toFun := fun p => (p.1 + t • p.2, p.2)
      invFun := fun p => (p.1 - t • p.2, p.2)
      left_inv := fun p => by simp
      right_inv := fun p => by simp }
  have hφ : Measurable φ :=
    ((continuous_fst.add (continuous_snd.const_smul t)).prodMk continuous_snd).measurable
  exact measurable_map_configuration φ hφ

/-! ### 6. Measurability of `Admissible` in the Counting σ-Algebra -/

lemma measurableSet_encard_eq {B : Set PC000674.MarkedPoint} (hB : MeasurableSet B) (n : ENat) :
    MeasurableSet {C : PC000674.Configuration | (C.particles ∩ B).encard = n} :=
  MeasurableSpace.measurableSet_generateFrom ⟨B, n, hB, rfl⟩

lemma measurableSet_nonempty_inter {B : Set PC000674.MarkedPoint} (hB : MeasurableSet B) :
    MeasurableSet {C : PC000674.Configuration | (C.particles ∩ B).Nonempty} := by
  have heq : {C : PC000674.Configuration | (C.particles ∩ B).Nonempty} =
      {C : PC000674.Configuration | (C.particles ∩ B).encard = 0}ᶜ := by
    ext C
    simp only [Set.mem_ofPred_eq, Set.mem_compl_iff, Set.encard_eq_zero,
      Set.nonempty_iff_ne_empty]
  rw [heq]
  exact (measurableSet_encard_eq hB 0).compl

lemma measurableSet_empty_inter {B : Set PC000674.MarkedPoint} (hB : MeasurableSet B) :
    MeasurableSet {C : PC000674.Configuration | C.particles ∩ B = ∅} := by
  have heq : {C : PC000674.Configuration | C.particles ∩ B = ∅} =
      {C : PC000674.Configuration | (C.particles ∩ B).encard = 0} := by
    ext C
    simp only [Set.mem_ofPred_eq, Set.encard_eq_zero]
  rw [heq]
  exact measurableSet_encard_eq hB 0

lemma measurableSet_finite_inter {B : Set PC000674.MarkedPoint} (hB : MeasurableSet B) :
    MeasurableSet {C : PC000674.Configuration | (C.particles ∩ B).Finite} := by
  have heq : {C : PC000674.Configuration | (C.particles ∩ B).Finite} =
      {C : PC000674.Configuration | (C.particles ∩ B).encard = ⊤}ᶜ := by
    ext C
    simp only [Set.mem_ofPred_eq, Set.mem_compl_iff, Set.encard_eq_top_iff, Set.not_infinite]
  rw [heq]
  exact (measurableSet_encard_eq hB ⊤).compl

lemma measurableSet_encard_ge_two {B : Set PC000674.MarkedPoint} (hB : MeasurableSet B) :
    MeasurableSet {C : PC000674.Configuration | 2 ≤ (C.particles ∩ B).encard} := by
  have heq : {C : PC000674.Configuration | 2 ≤ (C.particles ∩ B).encard} =
      ({C : PC000674.Configuration | (C.particles ∩ B).encard = 0} ∪
       {C : PC000674.Configuration | (C.particles ∩ B).encard = 1})ᶜ := by
    ext C
    simp only [Set.mem_ofPred_eq, Set.mem_compl_iff, Set.mem_union, not_or]
    cases h : (C.particles ∩ B).encard with
    | top => simp
    | coe k =>
      constructor
      · intro h2
        have hk : 2 ≤ k := by exact_mod_cast h2
        constructor
        · intro h0; have hk0 : k = 0 := by exact_mod_cast h0
          omega
        · intro h1; have hk1 : k = 1 := by exact_mod_cast h1
          omega
      · intro ⟨h0, h1⟩
        have hk0 : k ≠ 0 := fun h' => h0 (by exact_mod_cast h')
        have hk1 : k ≠ 1 := fun h' => h1 (by exact_mod_cast h')
        have : 2 ≤ k := by omega
        exact_mod_cast this
  rw [heq]
  exact ((measurableSet_encard_eq hB 0).union (measurableSet_encard_eq hB 1)).compl

noncomputable def ratPt (c : ℚ × ℚ) : PC000674.Plane :=
  toPlane ![(c.1 : ℝ), (c.2 : ℝ)]

lemma exists_ratPt_dist_lt (x : PC000674.Plane) {δ : ℝ} (hδ : 0 < δ) :
    ∃ c : ℚ × ℚ, dist x (ratPt c) < δ := by
  obtain ⟨q0, hq0l, hq0u⟩ := exists_rat_btwn (show x 0 - δ / 2 < x 0 + δ / 2 by linarith)
  obtain ⟨q1, hq1l, hq1u⟩ := exists_rat_btwn (show x 1 - δ / 2 < x 1 + δ / 2 by linarith)
  refine ⟨(q0, q1), ?_⟩
  have hsq : dist x (ratPt (q0, q1)) ^ 2 < δ ^ 2 := by
    rw [dist_eq_norm]
    have hvec : x - ratPt (q0, q1) = toPlane ![x 0 - q0, x 1 - q1] := by
      ext i; fin_cases i <;> simp [ratPt, toPlane]
    rw [hvec, norm_sq_toPlane]
    simp only [Matrix.cons_val_zero, Matrix.cons_val_one]
    have h0 : (x 0 - (q0 : ℝ)) ^ 2 < (δ / 2) ^ 2 := by nlinarith
    have h1 : (x 1 - (q1 : ℝ)) ^ 2 < (δ / 2) ^ 2 := by nlinarith
    nlinarith
  nlinarith [dist_nonneg (x := x) (y := ratPt (q0, q1))]

lemma measurableSet_admissible (m M : ℝ) :
    MeasurableSet {C : PC000674.Configuration | PC000674.Admissible m M C} := by
  let E1 : Set PC000674.Configuration := {C | C.particles.Nonempty}
  let E2 : Set PC000674.Configuration :=
    {C | ∀ K : Set PC000674.Plane, IsCompact K → (C.particles ∩ Prod.fst ⁻¹' K).Finite}
  let E3 : Set PC000674.Configuration :=
    {C | ∀ p ∈ C.particles, m ≤ ‖p.2‖ ∧ ‖p.2‖ ≤ M}
  let E4b : Set PC000674.Configuration :=
    {C | ∀ p ∈ C.particles, ∀ q ∈ C.particles, p ≠ q →
      ∀ t : ℝ, 1 ≤ ‖(p.1 + t • p.2) - (q.1 + t • q.2)‖}
  let BadVelEq : Set PC000674.Configuration :=
    ⋃ (R : ℕ), ⋃ (u1 : ℚ × ℚ), ⋃ (u2 : ℚ × ℚ), ⋃ (r : ℚ),
      ⋃ (_ : Disjoint (Metric.ball (ratPt u1) (r : ℝ)) (Metric.ball (ratPt u2) (r : ℝ))),
      ⋂ (n : ℕ), ⋃ (v : ℚ × ℚ),
        ({C | (C.particles ∩ ((Metric.closedBall (0 : PC000674.Plane) (R : ℝ) ∩
            Metric.ball (ratPt u1) (r : ℝ)) ×ˢ
            Metric.ball (ratPt v) (1 / ((n : ℝ) + 1)))).Nonempty} ∩
         {C | (C.particles ∩ ((Metric.closedBall (0 : PC000674.Plane) (R : ℝ) ∩
            Metric.ball (ratPt u2) (r : ℝ)) ×ˢ
            Metric.ball (ratPt v) (1 / ((n : ℝ) + 1)))).Nonempty})
  have hE1 : MeasurableSet E1 := by
    have heq : E1 = {C : PC000674.Configuration | (C.particles ∩ Set.univ).Nonempty} := by
      ext C; simp [E1]
    rw [heq]; exact measurableSet_nonempty_inter MeasurableSet.univ
  have hE2 : MeasurableSet E2 := by
    have heq : E2 = ⋂ R : ℕ, {C : PC000674.Configuration |
        (C.particles ∩ Prod.fst ⁻¹' Metric.closedBall (0 : PC000674.Plane) (R : ℝ)).Finite} := by
      ext C
      simp only [E2, Set.mem_ofPred_eq, Set.mem_iInter]
      constructor
      · intro h R
        exact h _ (isCompact_closedBall 0 (R : ℝ))
      · intro h K hK
        obtain ⟨r, hr⟩ := hK.isBounded.subset_closedBall (0 : PC000674.Plane)
        obtain ⟨R, hR⟩ := exists_nat_ge r
        refine (h R).subset fun p hp => ⟨hp.1, ?_⟩
        exact Metric.closedBall_subset_closedBall hR (hr hp.2)
    rw [heq]
    refine MeasurableSet.iInter fun R => measurableSet_finite_inter ?_
    exact Metric.isClosed_closedBall.measurableSet.preimage measurable_fst
  have hE3 : MeasurableSet E3 := by
    let B : Set PC000674.MarkedPoint := {p | ¬ (m ≤ ‖p.2‖ ∧ ‖p.2‖ ≤ M)}
    have hB : MeasurableSet B := by
      have hclosed : IsClosed {p : PC000674.MarkedPoint | m ≤ ‖p.2‖ ∧ ‖p.2‖ ≤ M} :=
        (isClosed_le continuous_const continuous_snd.norm).inter
          (isClosed_le continuous_snd.norm continuous_const)
      exact hclosed.measurableSet.compl
    have heq : E3 = {C : PC000674.Configuration | C.particles ∩ B = ∅} := by
      ext C
      simp only [E3, B, Set.mem_ofPred_eq, Set.eq_empty_iff_forall_notMem, Set.mem_inter_iff]
      constructor
      · intro h p ⟨hpC, hpB⟩; exact hpB (h p hpC)
      · intro h p hpC; by_contra hbad; exact h p ⟨hpC, hbad⟩
    rw [heq]; exact measurableSet_empty_inter hB
  have hE4b : MeasurableSet E4b := by
    let Coll : Set PC000674.Configuration :=
      ⋃ (t : ℚ), ⋃ (c : ℚ × ℚ), ⋃ (r : ℚ), ⋃ (_ : (0 : ℝ) < r ∧ (r : ℝ) < 1 / 2),
        {C | 2 ≤ (C.particles ∩ (fun p : PC000674.MarkedPoint => p.1 + (t : ℝ) • p.2) ⁻¹'
          Metric.ball (ratPt c) (r : ℝ)).encard}
    have hColl_meas : MeasurableSet Coll := by
      refine MeasurableSet.iUnion fun t => MeasurableSet.iUnion fun c =>
        MeasurableSet.iUnion fun r => MeasurableSet.iUnion fun _ => ?_
      refine measurableSet_encard_ge_two ?_
      have hcont : Continuous (fun p : PC000674.MarkedPoint => p.1 + (t : ℝ) • p.2) :=
        continuous_fst.add (continuous_snd.const_smul (t : ℝ))
      exact Metric.isOpen_ball.measurableSet.preimage hcont.measurable
    have heq : E4b = Collᶜ := by
      ext C
      simp only [E4b, Coll, Set.mem_ofPred_eq, Set.mem_compl_iff, Set.mem_iUnion, exists_prop]
      constructor
      · intro h ⟨t, c, r, ⟨_, hr2⟩, hcard⟩
        have h1lt : 1 < (C.particles ∩ (fun p : PC000674.MarkedPoint => p.1 + (t : ℝ) • p.2) ⁻¹'
            Metric.ball (ratPt c) (r : ℝ)).encard := lt_of_lt_of_le (by norm_num) hcard
        rw [Set.one_lt_encard_iff] at h1lt
        obtain ⟨p, q, ⟨hpC, hpB⟩, ⟨hqC, hqB⟩, hpq⟩ := h1lt
        have hsep := h p hpC q hqC hpq (t : ℝ)
        have hdist : dist (p.1 + (t : ℝ) • p.2) (q.1 + (t : ℝ) • q.2) < 1 := by
          calc dist (p.1 + (t : ℝ) • p.2) (q.1 + (t : ℝ) • q.2)
              ≤ dist (p.1 + (t : ℝ) • p.2) (ratPt c) +
                dist (ratPt c) (q.1 + (t : ℝ) • q.2) := dist_triangle _ _ _
            _ = dist (p.1 + (t : ℝ) • p.2) (ratPt c) +
                dist (q.1 + (t : ℝ) • q.2) (ratPt c) := by rw [dist_comm (ratPt c)]
            _ < (r : ℝ) + (r : ℝ) := add_lt_add (Metric.mem_ball.mp hpB) (Metric.mem_ball.mp hqB)
            _ < 1 := by linarith
        rw [dist_eq_norm] at hdist
        linarith
      · intro hnot p hpC q hqC hpq t
        by_contra hlt
        push Not at hlt
        apply hnot
        have hcont : Continuous (fun s : ℝ => ‖(p.1 + s • p.2) - (q.1 + s • q.2)‖) :=
          ((continuous_const.add (continuous_id.smul continuous_const)).sub
            (continuous_const.add (continuous_id.smul continuous_const))).norm
        have hopen : IsOpen {s : ℝ | ‖(p.1 + s • p.2) - (q.1 + s • q.2)‖ < 1} :=
          isOpen_lt hcont continuous_const
        obtain ⟨tQ, htQ⟩ := Rat.denseRange_cast.exists_mem_open hopen ⟨t, hlt⟩
        let u := p.1 + (tQ : ℝ) • p.2
        let v := q.1 + (tQ : ℝ) • q.2
        let mid := (1 / 2 : ℝ) • (u + v)
        have hdu : dist u mid = (1 / 2 : ℝ) * ‖u - v‖ := by
          rw [dist_eq_norm]
          have hsub : u - mid = (1 / 2 : ℝ) • (u - v) := by
            simp only [mid]; module
          rw [hsub, norm_smul, Real.norm_of_nonneg (by norm_num)]
        have hdv : dist v mid = (1 / 2 : ℝ) * ‖u - v‖ := by
          rw [dist_eq_norm]
          have hsub : v - mid = (-(1 / 2 : ℝ)) • (u - v) := by
            simp only [mid]; module
          rw [hsub, norm_smul, Real.norm_eq_abs, abs_neg, abs_of_nonneg (by norm_num)]
        have hhalf : (1 / 2 : ℝ) * ‖u - v‖ < 1 / 2 := by
          have : ‖u - v‖ < 1 := htQ
          linarith
        set δ := (1 / 2 - (1 / 2 : ℝ) * ‖u - v‖) / 2
        have hδ : 0 < δ := by positivity
        obtain ⟨c, hc⟩ := exists_ratPt_dist_lt mid hδ
        obtain ⟨r, hrl, hru⟩ := exists_rat_btwn
          (show (1 / 2 : ℝ) * ‖u - v‖ + δ < 1 / 2 by simp [δ]; linarith)
        have hr0 : (0 : ℝ) < r := by
          have : 0 ≤ (1 / 2 : ℝ) * ‖u - v‖ := by positivity
          linarith
        refine ⟨tQ, c, r, ⟨hr0, hru⟩, ?_⟩
        have hpu : u ∈ Metric.ball (ratPt c) (r : ℝ) := by
          rw [Metric.mem_ball]
          calc dist u (ratPt c) ≤ dist u mid + dist mid (ratPt c) := dist_triangle _ _ _
            _ < (1 / 2 : ℝ) * ‖u - v‖ + δ := by linarith
            _ < (r : ℝ) := hrl
        have hqv : v ∈ Metric.ball (ratPt c) (r : ℝ) := by
          rw [Metric.mem_ball]
          calc dist v (ratPt c) ≤ dist v mid + dist mid (ratPt c) := dist_triangle _ _ _
            _ < (1 / 2 : ℝ) * ‖u - v‖ + δ := by linarith
            _ < (r : ℝ) := hrl
        have h1lt : 1 < (C.particles ∩ (fun x : PC000674.MarkedPoint => x.1 + (tQ : ℝ) • x.2) ⁻¹'
            Metric.ball (ratPt c) (r : ℝ)).encard := by
          rw [Set.one_lt_encard_iff]
          exact ⟨p, q, ⟨hpC, hpu⟩, ⟨hqC, hqv⟩, hpq⟩
        cases hcard : (C.particles ∩ (fun x : PC000674.MarkedPoint => x.1 + (tQ : ℝ) • x.2) ⁻¹'
            Metric.ball (ratPt c) (r : ℝ)).encard with
        | top => simp
        | coe k =>
          rw [hcard] at h1lt
          have hk : 1 < k := by exact_mod_cast h1lt
          have : 2 ≤ k := by omega
          exact_mod_cast this
    rw [heq]
    exact hColl_meas.compl
  have hBadVel_meas : MeasurableSet BadVelEq := by
    refine MeasurableSet.iUnion fun R => MeasurableSet.iUnion fun u1 =>
      MeasurableSet.iUnion fun u2 => MeasurableSet.iUnion fun r =>
      MeasurableSet.iUnion fun _ => MeasurableSet.iInter fun n =>
      MeasurableSet.iUnion fun v => ?_
    refine (measurableSet_nonempty_inter ?_).inter (measurableSet_nonempty_inter ?_)
    · exact (Metric.isClosed_closedBall.measurableSet.inter
        Metric.isOpen_ball.measurableSet).prod Metric.isOpen_ball.measurableSet
    · exact (Metric.isClosed_closedBall.measurableSet.inter
        Metric.isOpen_ball.measurableSet).prod Metric.isOpen_ball.measurableSet
  have hBadVel_iff : ∀ C ∈ E2,
      (C ∈ BadVelEq ↔ ∃ p ∈ C.particles, ∃ q ∈ C.particles, p ≠ q ∧ p.2 = q.2) := by
    intro C hCE2
    simp only [BadVelEq, Set.mem_iUnion, Set.mem_iInter, Set.mem_inter_iff, Set.mem_ofPred_eq,
      exists_prop]
    constructor
    · rintro ⟨R, u1, u2, r, hdisj, hn⟩
      let CR := C.particles ∩ Prod.fst ⁻¹' Metric.closedBall (0 : PC000674.Plane) (R : ℝ)
      have hCR_fin : CR.Finite := hCE2 _ (isCompact_closedBall 0 (R : ℝ))
      have hpair : ∀ n : ℕ, ∃ v : ℚ × ℚ, ∃ p ∈ CR, ∃ q ∈ CR,
          p.1 ∈ Metric.ball (ratPt u1) (r : ℝ) ∧ q.1 ∈ Metric.ball (ratPt u2) (r : ℝ) ∧
          p.2 ∈ Metric.ball (ratPt v) (1 / ((n : ℝ) + 1)) ∧
          q.2 ∈ Metric.ball (ratPt v) (1 / ((n : ℝ) + 1)) := by
        intro n
        obtain ⟨v, ⟨p, hpC, ⟨hpR, hpU1⟩, hpV⟩, ⟨q, hqC, ⟨hqR, hqU2⟩, hqV⟩⟩ := hn n
        exact ⟨v, p, ⟨hpC, hpR⟩, q, ⟨hqC, hqR⟩, hpU1, hqU2, hpV, hqV⟩
      choose vf pf hpCR qf hqCR hpU1 hqU2 hpV hqV using hpair
      have hfin_prod : (CR ×ˢ CR).Finite := hCR_fin.prod hCR_fin
      let f : ℕ → ↑(CR ×ˢ CR) := fun n => ⟨(pf n, qf n), ⟨hpCR n, hqCR n⟩⟩
      have : Finite ↑(CR ×ˢ CR) := hfin_prod.to_subtype
      obtain ⟨⟨⟨p, q⟩, hpqCR⟩, hinf⟩ := Finite.exists_infinite_fiber f
      have hinfS : (f ⁻¹' {⟨(p, q), hpqCR⟩}).Infinite := Set.infinite_coe_iff.mp hinf
      obtain ⟨n0, hn0⟩ := hinfS.nonempty
      have hp0 : pf n0 = p := congr_arg (fun z : ↑(CR ×ˢ CR) => z.1.1) hn0
      have hq0 : qf n0 = q := congr_arg (fun z : ↑(CR ×ˢ CR) => z.1.2) hn0
      refine ⟨p, hpqCR.1.1, q, hpqCR.2.1, ?_, ?_⟩
      · intro heq
        have h1 : p.1 ∈ Metric.ball (ratPt u1) (r : ℝ) := hp0 ▸ hpU1 n0
        have h2 : p.1 ∈ Metric.ball (ratPt u2) (r : ℝ) := heq ▸ hq0 ▸ hqU2 n0
        exact Set.disjoint_left.mp hdisj h1 h2
      · rw [← dist_eq_zero]
        refine le_antisymm ?_ dist_nonneg
        refine le_of_forall_pos_le_add fun ε hε => ?_
        rw [zero_add]
        obtain ⟨N, hN⟩ := exists_nat_gt (2 / ε)
        have hfin_lt : {n : ℕ | n < N}.Finite := Set.finite_lt_nat N
        obtain ⟨n, hn_mem, hn_not_lt⟩ := (hinfS.sdiff hfin_lt).nonempty
        have hn_ge : N ≤ n := Nat.le_of_not_lt hn_not_lt
        have hpn : pf n = p := congr_arg (fun z : ↑(CR ×ˢ CR) => z.1.1) hn_mem
        have hqn : qf n = q := congr_arg (fun z : ↑(CR ×ˢ CR) => z.1.2) hn_mem
        have hpVn : p.2 ∈ Metric.ball (ratPt (vf n)) (1 / ((n : ℝ) + 1)) := hpn ▸ hpV n
        have hqVn : q.2 ∈ Metric.ball (ratPt (vf n)) (1 / ((n : ℝ) + 1)) := hqn ▸ hqV n
        have hdist : dist p.2 q.2 < 2 / ((n : ℝ) + 1) := by
          calc dist p.2 q.2
              ≤ dist p.2 (ratPt (vf n)) + dist (ratPt (vf n)) q.2 := dist_triangle _ _ _
            _ = dist p.2 (ratPt (vf n)) + dist q.2 (ratPt (vf n)) := by rw [dist_comm (ratPt _)]
            _ < 1 / ((n : ℝ) + 1) + 1 / ((n : ℝ) + 1) :=
                add_lt_add (Metric.mem_ball.mp hpVn) (Metric.mem_ball.mp hqVn)
            _ = 2 / ((n : ℝ) + 1) := by ring
        have hbound : 2 / ((n : ℝ) + 1) < ε := by
          have hn1_pos : (0 : ℝ) < (n : ℝ) + 1 := by positivity
          rw [div_lt_iff₀ hn1_pos]
          have hN_le : (N : ℝ) ≤ (n : ℝ) := by exact_mod_cast hn_ge
          have h2lt : 2 < ε * (N : ℝ) := by
            have := (div_lt_iff₀ hε).mp hN
            linarith
          nlinarith
        linarith
    · rintro ⟨p, hpC, q, hqC, hpq, hvel⟩
      have hpos_ne : p.1 ≠ q.1 := fun h => hpq (Prod.ext h hvel)
      obtain ⟨R, hR⟩ := exists_nat_ge (max ‖p.1‖ ‖q.1‖)
      have hpR : p.1 ∈ Metric.closedBall (0 : PC000674.Plane) (R : ℝ) := by
        rw [Metric.mem_closedBall, dist_zero_right]
        exact (le_max_left _ _).trans hR
      have hqR : q.1 ∈ Metric.closedBall (0 : PC000674.Plane) (R : ℝ) := by
        rw [Metric.mem_closedBall, dist_zero_right]
        exact (le_max_right _ _).trans hR
      have hdpos : 0 < dist p.1 q.1 := dist_pos.mpr hpos_ne
      obtain ⟨r, hrl, hru⟩ := exists_rat_btwn (show (0 : ℝ) < dist p.1 q.1 / 4 by linarith)
      obtain ⟨u1, hu1⟩ := exists_ratPt_dist_lt p.1 hrl
      obtain ⟨u2, hu2⟩ := exists_ratPt_dist_lt q.1 hrl
      have hdisj : Disjoint (Metric.ball (ratPt u1) (r : ℝ)) (Metric.ball (ratPt u2) (r : ℝ)) := by
        rw [Set.disjoint_left]
        intro x hx1 hx2
        have h1 : dist p.1 x < 2 * (r : ℝ) := by
          calc dist p.1 x ≤ dist p.1 (ratPt u1) + dist (ratPt u1) x := dist_triangle _ _ _
            _ = dist p.1 (ratPt u1) + dist x (ratPt u1) := by rw [dist_comm (ratPt u1)]
            _ < (r : ℝ) + (r : ℝ) := add_lt_add hu1 (Metric.mem_ball.mp hx1)
            _ = 2 * (r : ℝ) := by ring
        have h2 : dist x q.1 < 2 * (r : ℝ) := by
          calc dist x q.1 ≤ dist x (ratPt u2) + dist (ratPt u2) q.1 := dist_triangle _ _ _
            _ = dist x (ratPt u2) + dist q.1 (ratPt u2) := by rw [dist_comm (ratPt u2)]
            _ < (r : ℝ) + (r : ℝ) := add_lt_add (Metric.mem_ball.mp hx2) hu2
            _ = 2 * (r : ℝ) := by ring
        have h3 : dist p.1 q.1 ≤ dist p.1 x + dist x q.1 := dist_triangle _ _ _
        linarith
      refine ⟨R, u1, u2, r, hdisj, fun n => ?_⟩
      obtain ⟨v, hv⟩ := exists_ratPt_dist_lt p.2 (show (0 : ℝ) < 1 / ((n : ℝ) + 1) by positivity)
      refine ⟨v, ⟨p, hpC, ⟨hpR, Metric.mem_ball.mpr hu1⟩, Metric.mem_ball.mpr hv⟩,
        ⟨q, hqC, ⟨hqR, Metric.mem_ball.mpr hu2⟩, Metric.mem_ball.mpr (hvel ▸ hv)⟩⟩
  have hAdm_eq : {C : PC000674.Configuration | PC000674.Admissible m M C} =
      E1 ∩ E2 ∩ E3 ∩ E4b ∩ BadVelEqᶜ := by
    ext C
    simp only [Set.mem_ofPred_eq, Set.mem_inter_iff, Set.mem_compl_iff]
    constructor
    · intro ⟨h1, h2, h3, h4⟩
      refine ⟨⟨⟨⟨h1, h2⟩, h3⟩, fun p hp q hq hpq t => (h4 p hp q hq hpq).2 t⟩, ?_⟩
      rw [hBadVel_iff C h2]
      rintro ⟨p, hp, q, hq, hpq, hvel⟩
      exact (h4 p hp q hq hpq).1 hvel
    · rintro ⟨⟨⟨⟨h1, h2⟩, h3⟩, h4b⟩, hnotbad⟩
      refine ⟨h1, h2, h3, fun p hp q hq hpq => ⟨?_, h4b p hp q hq hpq⟩⟩
      intro hvel
      apply hnotbad
      rw [hBadVel_iff C h2]
      exact ⟨p, hp, q, hq, hpq, hvel⟩
  rw [hAdm_eq]
  exact (((hE1.inter hE2).inter hE3).inter hE4b).inter hBadVel_meas.compl

/-! ### 7. Quadratic Polynomial Zero Sets Have Measure Zero -/

noncomputable def mu1 : Measure ℝ := volume.restrict (Set.Icc (0 : ℝ) 1)

instance instIsProbabilityMeasureMu1 : IsProbabilityMeasure mu1 := by
  constructor
  simp [mu1, Real.volume_Icc]

noncomputable def mu2 : Measure (ℝ × ℝ) := mu1.prod mu1

instance instIsProbabilityMeasureMu2 : IsProbabilityMeasure mu2 :=
  inferInstanceAs (IsProbabilityMeasure (mu1.prod mu1))

noncomputable def mu3 : Measure (ℝ × ℝ × ℝ) := mu1.prod mu2

instance instIsProbabilityMeasureMu3 : IsProbabilityMeasure mu3 :=
  inferInstanceAs (IsProbabilityMeasure (mu1.prod mu2))

lemma mu1_eq_zero_of_finite {S : Set ℝ} (hS : S.Finite) : mu1 S = 0 := by
  have hvol : volume S = 0 := hS.measure_zero volume
  exact Measure.restrict_le_self.absolutelyContinuous hvol

lemma mu1_quad_zero (a b c : ℝ) (h : ¬ (a = 0 ∧ b = 0 ∧ c = 0)) :
    mu1 {x : ℝ | a * x ^ 2 + b * x + c = 0} = 0 := by
  refine mu1_eq_zero_of_finite ?_
  by_cases ha : a = 0
  · subst ha
    by_cases hb : b = 0
    · subst hb
      have hc : c ≠ 0 := fun hc => h ⟨rfl, rfl, hc⟩
      have hemp : {x : ℝ | 0 * x ^ 2 + 0 * x + c = 0} = ∅ := by
        ext x; simp [hc]
      rw [hemp]; exact Set.finite_empty
    · refine (Set.finite_singleton (-c / b)).subset fun x hx => ?_
      simp only [Set.mem_ofPred_eq, Set.mem_singleton_iff] at hx ⊢
      field_simp [hb]; linarith
  · let D := b ^ 2 - 4 * a * c
    let roots : Set ℝ := {(-b + Real.sqrt D) / (2 * a), (-b - Real.sqrt D) / (2 * a)}
    refine (Set.toFinite roots).subset fun x hx => ?_
    simp only [Set.mem_ofPred_eq, roots, Set.mem_insert_iff, Set.mem_singleton_iff] at hx ⊢
    have hsq : (2 * a * x + b) ^ 2 = D := by
      dsimp only [D]; linear_combination 4 * a * hx
    have hD : 0 ≤ D := hsq ▸ sq_nonneg (2 * a * x + b)
    have hfac : (2 * a * x + b - Real.sqrt D) * (2 * a * x + b + Real.sqrt D) = 0 := by
      have hsr := Real.sq_sqrt hD
      linear_combination hsq - hsr
    rcases mul_eq_zero.mp hfac with h1 | h2
    · left; field_simp [ha]; linarith
    · right; field_simp [ha]; linarith

lemma prod_measure_eq_zero_of_ae {α β : Type*} [MeasurableSpace α] [MeasurableSpace β]
    (μ : Measure α) (ν : Measure β) [SFinite μ] [SFinite ν]
    {S : Set (α × β)} (hS : MeasurableSet S)
    (h : ∀ᵐ y ∂ν, μ {x | (x, y) ∈ S} = 0) :
    (μ.prod ν) S = 0 := by
  rw [Measure.prod_apply_symm hS]
  have h0 : (fun y => μ ((fun x => (x, y)) ⁻¹' S)) =ᵐ[ν] fun _ => 0 := h
  rw [lintegral_congr_ae h0, lintegral_zero]

def IsQuad2 (Q : ℝ × ℝ → ℝ) : Prop :=
  ∃ d0 d1 d2 d3 d4 d5 : ℝ, ∀ y z,
    Q (y, z) = d0 + d1 * y + d2 * z + d3 * y ^ 2 + d4 * y * z + d5 * z ^ 2

lemma IsQuad2.continuous {Q : ℝ × ℝ → ℝ} (hQ : IsQuad2 Q) : Continuous Q := by
  obtain ⟨d0, d1, d2, d3, d4, d5, hQ⟩ := hQ
  have heq : Q = fun p : ℝ × ℝ =>
      d0 + d1 * p.1 + d2 * p.2 + d3 * p.1 ^ 2 + d4 * p.1 * p.2 + d5 * p.2 ^ 2 := by
    ext ⟨y, z⟩; exact hQ y z
  rw [heq]
  fun_prop

lemma mu2_zero_of_isQuad2 {Q : ℝ × ℝ → ℝ} (hQ : IsQuad2 Q) (hne : ∃ p, Q p ≠ 0) :
    mu2 {p | Q p = 0} = 0 := by
  have hS : MeasurableSet {p : ℝ × ℝ | Q p = 0} :=
    (isClosed_eq hQ.continuous continuous_const).measurableSet
  obtain ⟨d0, d1, d2, d3, d4, d5, hQf⟩ := hQ
  obtain ⟨⟨y0, z0⟩, hp0⟩ := hne
  let Ez : Set ℝ := {z | d3 = 0 ∧ d1 + d4 * z = 0 ∧ d0 + d2 * z + d5 * z ^ 2 = 0}
  have hEz : mu1 Ez = 0 := by
    by_cases hd3 : d3 ≠ 0
    · have hemp : Ez = ∅ := by ext z; simp [Ez, hd3]
      rw [hemp]; simp
    · push Not at hd3
      by_cases h14 : ¬ (d4 = 0 ∧ d1 = 0)
      · refine measure_mono_null (fun z hz => ?_) (mu1_quad_zero 0 d4 d1 (by tauto))
        simp only [Ez, Set.mem_ofPred_eq] at hz ⊢
        linarith
      · push Not at h14
        have h025 : ¬ (d5 = 0 ∧ d2 = 0 ∧ d0 = 0) := by
          rintro ⟨hd5, hd2, hd0⟩
          apply hp0
          rw [hQf, hd0, h14.2, hd2, hd3, h14.1, hd5]
          ring
        refine measure_mono_null (fun z hz => ?_) (mu1_quad_zero d5 d2 d0 h025)
        simp only [Ez, Set.mem_ofPred_eq] at hz ⊢
        linarith
  refine prod_measure_eq_zero_of_ae mu1 mu1 hS ?_
  have hae : ∀ᵐ z ∂mu1, z ∉ Ez := by
    rw [ae_iff]; simpa using hEz
  filter_upwards [hae] with z hz
  have hslice : {y : ℝ | Q (y, z) = 0} =
      {y : ℝ | d3 * y ^ 2 + (d1 + d4 * z) * y + (d0 + d2 * z + d5 * z ^ 2) = 0} := by
    ext y; simp only [Set.mem_ofPred_eq, hQf]; constructor <;> intro h <;> linarith
  change mu1 {y : ℝ | Q (y, z) = 0} = 0
  rw [hslice]
  exact mu1_quad_zero d3 (d1 + d4 * z) (d0 + d2 * z + d5 * z ^ 2) hz

def IsQuad3 (P : ℝ × ℝ × ℝ → ℝ) : Prop :=
  ∃ c0 c1 c2 c3 c11 c12 c13 c22 c23 c33 : ℝ, ∀ x y z,
    P (x, y, z) = c0 + c1 * x + c2 * y + c3 * z +
      c11 * x ^ 2 + c12 * x * y + c13 * x * z +
      c22 * y ^ 2 + c23 * y * z + c33 * z ^ 2

lemma IsQuad3.continuous {P : ℝ × ℝ × ℝ → ℝ} (hP : IsQuad3 P) : Continuous P := by
  obtain ⟨c0, c1, c2, c3, c11, c12, c13, c22, c23, c33, hP⟩ := hP
  have heq : P = fun p : ℝ × ℝ × ℝ =>
      c0 + c1 * p.1 + c2 * p.2.1 + c3 * p.2.2 +
        c11 * p.1 ^ 2 + c12 * p.1 * p.2.1 + c13 * p.1 * p.2.2 +
        c22 * p.2.1 ^ 2 + c23 * p.2.1 * p.2.2 + c33 * p.2.2 ^ 2 := by
    ext ⟨x, y, z⟩; exact hP x y z
  rw [heq]
  fun_prop

lemma mu3_zero_of_isQuad3 {P : ℝ × ℝ × ℝ → ℝ} (hP : IsQuad3 P) (hne : ∃ b, P b ≠ 0) :
    mu3 {b | P b = 0} = 0 := by
  have hS : MeasurableSet {b : ℝ × ℝ × ℝ | P b = 0} :=
    (isClosed_eq hP.continuous continuous_const).measurableSet
  obtain ⟨c0, c1, c2, c3, c11, c12, c13, c22, c23, c33, hPf⟩ := hP
  obtain ⟨⟨x0, y0, z0⟩, hp0⟩ := hne
  let A1 : ℝ × ℝ → ℝ := fun p => c1 + c12 * p.1 + c13 * p.2
  let A0 : ℝ × ℝ → ℝ := fun p =>
    c0 + c2 * p.1 + c3 * p.2 + c22 * p.1 ^ 2 + c23 * p.1 * p.2 + c33 * p.2 ^ 2
  have hA1 : IsQuad2 A1 := ⟨c1, c12, c13, 0, 0, 0, fun y z => by simp [A1]⟩
  have hA0 : IsQuad2 A0 := ⟨c0, c2, c3, c22, c23, c33, fun y z => by simp [A0]⟩
  let Eyz : Set (ℝ × ℝ) := {p | c11 = 0 ∧ A1 p = 0 ∧ A0 p = 0}
  have hEyz : mu2 Eyz = 0 := by
    by_cases hc11 : c11 ≠ 0
    · have hemp : Eyz = ∅ := by ext p; simp [Eyz, hc11]
      rw [hemp]; simp
    · push Not at hc11
      by_cases h1 : ∃ p, A1 p ≠ 0
      · exact measure_mono_null (fun p hp => hp.2.1) (mu2_zero_of_isQuad2 hA1 h1)
      · push Not at h1
        have h0 : ∃ p, A0 p ≠ 0 := by
          refine ⟨(y0, z0), ?_⟩
          intro hz
          apply hp0
          have h10 := h1 (y0, z0)
          rw [hPf, hc11]
          dsimp only [A1, A0] at h10 hz
          linear_combination x0 * h10 + hz
        exact measure_mono_null (fun p hp => hp.2.2) (mu2_zero_of_isQuad2 hA0 h0)
  refine prod_measure_eq_zero_of_ae mu1 mu2 hS ?_
  have hae : ∀ᵐ p ∂mu2, p ∉ Eyz := by
    rw [ae_iff]; simpa using hEyz
  filter_upwards [hae] with p hp
  have hslice : {x : ℝ | P (x, p) = 0} =
      {x : ℝ | c11 * x ^ 2 + A1 p * x + A0 p = 0} := by
    ext x
    rcases p with ⟨y, z⟩
    simp only [Set.mem_ofPred_eq, hPf, A1, A0]
    constructor <;> intro h <;> linarith
  change mu1 {x : ℝ | P (x, p) = 0} = 0
  rw [hslice]
  exact mu1_quad_zero c11 (A1 p) (A0 p) hp

def IsAffine3 (f : ℝ × ℝ × ℝ → ℝ) : Prop :=
  ∃ a0 a1 a2 a3 : ℝ, ∀ x y z, f (x, y, z) = a0 + a1 * x + a2 * y + a3 * z

lemma IsAffine3.mul {f g : ℝ × ℝ × ℝ → ℝ} (hf : IsAffine3 f) (hg : IsAffine3 g) :
    IsQuad3 (fun b => f b * g b) := by
  obtain ⟨a0, a1, a2, a3, hf⟩ := hf
  obtain ⟨b0, b1, b2, b3, hg⟩ := hg
  refine ⟨a0 * b0, a0 * b1 + a1 * b0, a0 * b2 + a2 * b0, a0 * b3 + a3 * b0,
    a1 * b1, a1 * b2 + a2 * b1, a1 * b3 + a3 * b1, a2 * b2, a2 * b3 + a3 * b2, a3 * b3,
    fun x y z => ?_⟩
  dsimp only; rw [hf, hg]; ring

lemma IsQuad3.sub {P Q : ℝ × ℝ × ℝ → ℝ} (hP : IsQuad3 P) (hQ : IsQuad3 Q) :
    IsQuad3 (fun b => P b - Q b) := by
  obtain ⟨c0, c1, c2, c3, c11, c12, c13, c22, c23, c33, hP⟩ := hP
  obtain ⟨d0, d1, d2, d3, d11, d12, d13, d22, d23, d33, hQ⟩ := hQ
  refine ⟨c0 - d0, c1 - d1, c2 - d2, c3 - d3, c11 - d11, c12 - d12, c13 - d13,
    c22 - d22, c23 - d23, c33 - d33, fun x y z => ?_⟩
  dsimp only; rw [hP, hQ]; ring

/-! ### 8. Distinct Velocities Almost Surely via `shearS` and Fubini -/

lemma dPart_shearS (b : Fin 3 → ℝ) (v : Fin 6 → ℝ) :
    dPart (phiMat (shearS b) *ᵥ v) = dPart v + cross3 b (wPart v) := by
  conv_lhs => rw [← dwVec_dPart_wPart v]
  rw [phiMat_shearS, dPart_dwVec]

lemma isAffine3_shearS_dPart (u : Fin 6 → ℝ) (i : Fin 3) :
    IsAffine3 (fun b : ℝ × ℝ × ℝ =>
      dPart (phiMat (shearS ![b.1, b.2.1, b.2.2]) *ᵥ u) i) := by
  fin_cases i
  · refine ⟨dPart u 0, 0, wPart u 2, -(wPart u 1), fun x y z => ?_⟩
    simp [dPart_shearS, cross3]; ring
  · refine ⟨dPart u 1, -(wPart u 2), 0, wPart u 0, fun x y z => ?_⟩
    simp [dPart_shearS, cross3]; ring
  · refine ⟨dPart u 2, wPart u 1, -(wPart u 0), 0, fun x y z => ?_⟩
    simp [dPart_shearS, cross3]; ring

lemma isQuad3_shearS_cross3 (u v : Fin 6 → ℝ) (k : Fin 3) :
    IsQuad3 (fun b : ℝ × ℝ × ℝ =>
      (cross3 (dPart (phiMat (shearS ![b.1, b.2.1, b.2.2]) *ᵥ u))
              (dPart (phiMat (shearS ![b.1, b.2.1, b.2.2]) *ᵥ v))) k) := by
  fin_cases k
  · exact ((isAffine3_shearS_dPart u 1).mul (isAffine3_shearS_dPart v 2)).sub
      ((isAffine3_shearS_dPart u 2).mul (isAffine3_shearS_dPart v 1))
  · exact ((isAffine3_shearS_dPart u 2).mul (isAffine3_shearS_dPart v 0)).sub
      ((isAffine3_shearS_dPart u 0).mul (isAffine3_shearS_dPart v 2))
  · exact ((isAffine3_shearS_dPart u 0).mul (isAffine3_shearS_dPart v 1)).sub
      ((isAffine3_shearS_dPart u 1).mul (isAffine3_shearS_dPart v 0))

def NonProp6 (u v : Fin 6 → ℝ) : Prop :=
  ∃ i j : Fin 6, u i * v j ≠ u j * v i

lemma nonProp6_iff (u v : Fin 6 → ℝ) :
    NonProp6 u v ↔ u ≠ 0 ∧ ∀ τ : ℝ, v ≠ τ • u := by
  constructor
  · rintro ⟨i, j, hij⟩
    refine ⟨fun hu => by simp [hu] at hij, fun τ hτ => hij ?_⟩
    rw [hτ]; simp; ring
  · rintro ⟨hu, hτ⟩
    obtain ⟨i, hi⟩ : ∃ i, u i ≠ 0 := Function.ne_iff.mp hu
    have hne := hτ (v i / u i)
    obtain ⟨j, hj⟩ : ∃ j, v j ≠ (v i / u i) * u j := by
      by_contra hall
      push Not at hall
      apply hne; ext j; exact hall j
    refine ⟨i, j, fun heq => hj ?_⟩
    field_simp [hi]
    linarith

lemma nonProp6_symm {u v : Fin 6 → ℝ} (h : NonProp6 u v) : NonProp6 v u := by
  obtain ⟨i, j, hij⟩ := h
  exact ⟨j, i, fun heq => hij (by linarith)⟩

lemma nonProp6_mulVec_phiMat (A : SL4) (u v : Fin 6 → ℝ) :
    NonProp6 (phiMat A *ᵥ u) (phiMat A *ᵥ v) ↔ NonProp6 u v := by
  rw [nonProp6_iff, nonProp6_iff]
  have hinj := mulVec_phiMat_injective A
  constructor
  · rintro ⟨hAu, hAτ⟩
    refine ⟨fun hu => hAu (by rw [hu, Matrix.mulVec_zero]), fun τ hv => hAτ τ ?_⟩
    rw [hv, Matrix.mulVec_smul]
  · rintro ⟨hu, hτ⟩
    refine ⟨fun hAu => hu (hinj (by dsimp only; rw [hAu, Matrix.mulVec_zero])), fun τ hAv => hτ τ ?_⟩
    rw [← Matrix.mulVec_smul] at hAv
    exact hinj hAv

lemma exists_shearS_noncollinear_of_dPart_ne_zero {u v : Fin 6 → ℝ}
    (hnp : NonProp6 u v) (hdu : dPart u ≠ 0) :
    ∃ b : Fin 3 → ℝ,
      cross3 (dPart (phiMat (shearS b) *ᵥ u)) (dPart (phiMat (shearS b) *ᵥ v)) ≠ 0 := by
  by_cases hcr : cross3 (dPart u) (dPart v) ≠ 0
  · refine ⟨0, ?_⟩
    simpa [dPart_shearS, cross3] using hcr
  · push Not at hcr
    set du := dPart u
    set wu := wPart u
    set dv := dPart v
    set wv := wPart v
    have hdd : dot3 du du ≠ 0 := by
      intro h0
      exact hdu ((normSq3_eq_zero_iff du).mp h0)
    set τ : ℝ := dot3 du dv / dot3 du du
    have hdv_eq : dv = τ • du := by
      have hc0 : du 1 * dv 2 - du 2 * dv 1 = 0 := by
        have := congr_fun hcr 0; simpa [cross3] using this
      have hc1 : du 2 * dv 0 - du 0 * dv 2 = 0 := by
        have := congr_fun hcr 1; simpa [cross3] using this
      have hc2 : du 0 * dv 1 - du 1 * dv 0 = 0 := by
        have := congr_fun hcr 2; simpa [cross3] using this
      ext i
      simp only [Pi.smul_apply, smul_eq_mul, τ]
      field_simp [hdd]
      simp only [dot3, Fin.sum_univ_three]
      fin_cases i
      · change dv 0 * (du 0 * du 0 + du 1 * du 1 + du 2 * du 2) =
          (du 0 * dv 0 + du 1 * dv 1 + du 2 * dv 2) * du 0
        linear_combination -du 1 * hc2 + du 2 * hc1
      · change dv 1 * (du 0 * du 0 + du 1 * du 1 + du 2 * du 2) =
          (du 0 * dv 0 + du 1 * dv 1 + du 2 * dv 2) * du 1
        linear_combination -du 2 * hc0 + du 0 * hc2
      · change dv 2 * (du 0 * du 0 + du 1 * du 1 + du 2 * du 2) =
          (du 0 * dv 0 + du 1 * dv 1 + du 2 * dv 2) * du 2
        linear_combination -du 0 * hc1 + du 1 * hc0
    set wdiff := wv - τ • wu
    have hwdiff : wdiff ≠ 0 := by
      intro h0
      have hwv_eq : wv = τ • wu := sub_eq_zero.mp h0
      have hv_eq : v = τ • u := by
        ext i
        fin_cases i
        · exact congr_fun hdv_eq 0
        · exact congr_fun hdv_eq 1
        · exact congr_fun hdv_eq 2
        · exact congr_fun hwv_eq 0
        · exact congr_fun hwv_eq 1
        · exact congr_fun hwv_eq 2
      exact (nonProp6_iff u v).mp hnp |>.2 τ hv_eq
    have hb0 : ∃ b0 : Fin 3 → ℝ, cross3 du (cross3 b0 wdiff) ≠ 0 := by
      by_contra hall
      push Not at hall
      have htrace : ∑ i : Fin 3, (cross3 du (cross3 (Pi.single i 1) wdiff)) i =
          2 * dot3 du wdiff := by
        simp [Fin.sum_univ_three, cross3, dot3, Pi.single_apply]; ring
      have hzero_sum : ∑ i : Fin 3, (cross3 du (cross3 (Pi.single i 1) wdiff)) i = 0 := by
        refine Finset.sum_eq_zero fun i _ => ?_
        rw [hall (Pi.single i 1)]; rfl
      have hdot0 : dot3 du wdiff = 0 := by linarith
      have hdu_zero : cross3 du (cross3 du wdiff) = 0 := hall du
      have hwdiff0 : wdiff = 0 := by
        ext i
        have hi := congr_fun hdu_zero i
        have hbac : (cross3 du (cross3 du wdiff)) i =
            dot3 du wdiff * du i - dot3 du du * wdiff i := by
          fin_cases i <;> simp [cross3, dot3, Fin.sum_univ_three] <;> ring
        rw [hbac, hdot0, zero_mul, zero_sub] at hi
        simp only [Pi.zero_apply] at hi
        have hmul : dot3 du du * wdiff i = 0 := by linarith
        exact (mul_eq_zero.mp hmul).resolve_left hdd
      exact hwdiff hwdiff0
    obtain ⟨b0, hb0_ne⟩ := hb0
    let F : ℝ → Fin 3 → ℝ := fun t =>
      cross3 (du + cross3 (t • b0) wu) (dv + cross3 (t • b0) wv)
    have hF_diff : F 1 - F (-1) = (2 : ℝ) • cross3 du (cross3 b0 wdiff) := by
      have hwv_eq : wv = τ • wu + wdiff := by ext i; simp [wdiff]
      ext i
      fin_cases i <;>
        simp [F, hdv_eq, hwv_eq, cross3] <;> ring
    have hF_ne : F 1 ≠ 0 ∨ F (-1) ≠ 0 := by
      by_contra hboth
      push Not at hboth
      have h0 : F 1 - F (-1) = 0 := by rw [hboth.1, hboth.2, sub_zero]
      rw [hF_diff] at h0
      have : cross3 du (cross3 b0 wdiff) = 0 := by
        ext i
        have hi := congr_fun h0 i
        simp only [Pi.smul_apply, smul_eq_mul, Pi.zero_apply] at hi ⊢
        linarith
      exact hb0_ne this
    rcases hF_ne with h1 | hm1
    · refine ⟨b0, ?_⟩
      simpa [dPart_shearS, F, du, wu, dv, wv] using h1
    · refine ⟨-b0, ?_⟩
      simpa [dPart_shearS, F, du, wu, dv, wv] using hm1

lemma exists_shearS_noncollinear {u v : Fin 6 → ℝ} (hnp : NonProp6 u v) :
    ∃ b : Fin 3 → ℝ,
      cross3 (dPart (phiMat (shearS b) *ᵥ u)) (dPart (phiMat (shearS b) *ᵥ v)) ≠ 0 := by
  by_cases hdu : dPart u ≠ 0
  · exact exists_shearS_noncollinear_of_dPart_ne_zero hnp hdu
  · push Not at hdu
    by_cases hdv : dPart v ≠ 0
    · obtain ⟨b, hb⟩ := exists_shearS_noncollinear_of_dPart_ne_zero (nonProp6_symm hnp) hdv
      refine ⟨b, fun h0 => hb ?_⟩
      ext i
      have hi := congr_fun h0 i
      fin_cases i <;> simp [cross3] at hi ⊢ <;> linarith
    · push Not at hdv
      have hcrw : cross3 (wPart u) (wPart v) ≠ 0 := by
        intro h0
        obtain ⟨i, j, hij⟩ := hnp
        have hc0 : u 4 * v 5 - u 5 * v 4 = 0 := by
          have := congr_fun h0 0; simpa [cross3, wPart] using this
        have hc1 : u 5 * v 3 - u 3 * v 5 = 0 := by
          have := congr_fun h0 1; simpa [cross3, wPart] using this
        have hc2 : u 3 * v 4 - u 4 * v 3 = 0 := by
          have := congr_fun h0 2; simpa [cross3, wPart] using this
        have hu0 : u 0 = 0 := congr_fun hdu 0
        have hu1 : u 1 = 0 := congr_fun hdu 1
        have hu2 : u 2 = 0 := congr_fun hdu 2
        have hv0 : v 0 = 0 := congr_fun hdv 0
        have hv1 : v 1 = 0 := congr_fun hdv 1
        have hv2 : v 2 = 0 := congr_fun hdv 2
        fin_cases i <;> fin_cases j <;> simp_all <;> exact hij (by linarith)
      let b := cross3 (wPart u) (wPart v)
      refine ⟨b, ?_⟩
      rw [dPart_shearS, dPart_shearS, hdu, hdv, zero_add, zero_add]
      have hid : cross3 (cross3 b (wPart u)) (cross3 b (wPart v)) = normSq3 b • b := by
        ext i; fin_cases i <;> simp [b, cross3, normSq3_eq] <;> ring
      rw [hid]
      intro h0
      have hnb : normSq3 b ≠ 0 := fun hn => hcrw ((normSq3_eq_zero_iff b).mp hn)
      apply hcrw
      ext i
      have hi := congr_fun h0 i
      simp only [Pi.smul_apply, smul_eq_mul, Pi.zero_apply] at hi ⊢
      exact (mul_eq_zero.mp hi).resolve_left hnb

def BadPair (p q : (Fin 6 → ℝ) × (Fin 6 → ℝ)) : Prop :=
  NonProp6 p.1 q.1 ∧ cross3 (dPart p.1) (dPart q.1) = 0

lemma mu3_shearS_badPair_zero (p q : (Fin 6 → ℝ) × (Fin 6 → ℝ)) :
    mu3 {b : ℝ × ℝ × ℝ |
      BadPair (phiMat (shearS ![b.1, b.2.1, b.2.2]) *ᵥ p.1, p.2)
              (phiMat (shearS ![b.1, b.2.1, b.2.2]) *ᵥ q.1, q.2)} = 0 := by
  by_cases hnp : NonProp6 p.1 q.1
  · obtain ⟨b0, hb0⟩ := exists_shearS_noncollinear hnp
    obtain ⟨k, hk⟩ : ∃ k : Fin 3,
        (cross3 (dPart (phiMat (shearS b0) *ᵥ p.1))
                (dPart (phiMat (shearS b0) *ᵥ q.1))) k ≠ 0 := Function.ne_iff.mp hb0
    let P : ℝ × ℝ × ℝ → ℝ := fun b =>
      (cross3 (dPart (phiMat (shearS ![b.1, b.2.1, b.2.2]) *ᵥ p.1))
              (dPart (phiMat (shearS ![b.1, b.2.1, b.2.2]) *ᵥ q.1))) k
    have hP_ne : ∃ b, P b ≠ 0 := by
      refine ⟨(b0 0, b0 1, b0 2), ?_⟩
      have hb0_eq : ![b0 0, b0 1, b0 2] = b0 := by ext i; fin_cases i <;> rfl
      simpa [P, hb0_eq] using hk
    have hP_zero : mu3 {b | P b = 0} = 0 :=
      mu3_zero_of_isQuad3 (isQuad3_shearS_cross3 p.1 q.1 k) hP_ne
    refine measure_mono_null (fun b hb => ?_) hP_zero
    simp only [Set.mem_ofPred_eq, P]
    rw [hb.2]; rfl
  · have hemp : {b : ℝ × ℝ × ℝ |
        BadPair (phiMat (shearS ![b.1, b.2.1, b.2.2]) *ᵥ p.1, p.2)
                (phiMat (shearS ![b.1, b.2.1, b.2.2]) *ᵥ q.1, q.2)} = ∅ := by
      ext b
      simp only [BadPair, nonProp6_mulVec_phiMat, Set.mem_ofPred_eq, Set.mem_empty_iff_false,
        iff_false, not_and]
      intro h; exact absurd h hnp
    rw [hemp]; simp

def badSet (Q : QuotientInput) : Set Q.X :=
  {x | ∃ p ∈ Q.latticeSet x, ∃ q ∈ Q.latticeSet x, BadPair p q}

lemma measurableSet_badPair_vec :
    MeasurableSet {pq : (Fin 6 → ℝ) × (Fin 6 → ℝ) |
      NonProp6 pq.1 pq.2 ∧ cross3 (dPart pq.1) (dPart pq.2) = 0} := by
  have h1 : MeasurableSet {pq : (Fin 6 → ℝ) × (Fin 6 → ℝ) | NonProp6 pq.1 pq.2} := by
    have heq : {pq : (Fin 6 → ℝ) × (Fin 6 → ℝ) | NonProp6 pq.1 pq.2} =
        ⋃ (i : Fin 6), ⋃ (j : Fin 6),
          {pq : (Fin 6 → ℝ) × (Fin 6 → ℝ) | pq.1 i * pq.2 j ≠ pq.1 j * pq.2 i} := by
      ext pq; simp [NonProp6]
    rw [heq]
    refine MeasurableSet.iUnion fun i => MeasurableSet.iUnion fun j => ?_
    have hopen : IsOpen {pq : (Fin 6 → ℝ) × (Fin 6 → ℝ) |
        pq.1 i * pq.2 j ≠ pq.1 j * pq.2 i} :=
      isOpen_ne_fun
        (((continuous_apply i).comp continuous_fst).mul ((continuous_apply j).comp continuous_snd))
        (((continuous_apply j).comp continuous_fst).mul ((continuous_apply i).comp continuous_snd))
    exact hopen.measurableSet
  have h2 : MeasurableSet {pq : (Fin 6 → ℝ) × (Fin 6 → ℝ) |
      cross3 (dPart pq.1) (dPart pq.2) = 0} := by
    have hcont : Continuous (fun pq : (Fin 6 → ℝ) × (Fin 6 → ℝ) =>
        cross3 (dPart pq.1) (dPart pq.2)) := by
      refine continuous_pi fun k => ?_
      fin_cases k
      · exact (((continuous_apply (1 : Fin 3)).comp continuous_dPart).mul
            ((continuous_apply (2 : Fin 3)).comp (continuous_pi fun i =>
              (continuous_apply (⟨i.1, by omega⟩ : Fin 6)).comp continuous_snd))).sub
          (((continuous_apply (2 : Fin 3)).comp continuous_dPart).mul
            ((continuous_apply (1 : Fin 3)).comp (continuous_pi fun i =>
              (continuous_apply (⟨i.1, by omega⟩ : Fin 6)).comp continuous_snd)))
      · exact (((continuous_apply (2 : Fin 3)).comp continuous_dPart).mul
            ((continuous_apply (0 : Fin 3)).comp (continuous_pi fun i =>
              (continuous_apply (⟨i.1, by omega⟩ : Fin 6)).comp continuous_snd))).sub
          (((continuous_apply (0 : Fin 3)).comp continuous_dPart).mul
            ((continuous_apply (2 : Fin 3)).comp (continuous_pi fun i =>
              (continuous_apply (⟨i.1, by omega⟩ : Fin 6)).comp continuous_snd)))
      · exact (((continuous_apply (0 : Fin 3)).comp continuous_dPart).mul
            ((continuous_apply (1 : Fin 3)).comp (continuous_pi fun i =>
              (continuous_apply (⟨i.1, by omega⟩ : Fin 6)).comp continuous_snd))).sub
          (((continuous_apply (1 : Fin 3)).comp continuous_dPart).mul
            ((continuous_apply (0 : Fin 3)).comp (continuous_pi fun i =>
              (continuous_apply (⟨i.1, by omega⟩ : Fin 6)).comp continuous_snd)))
    exact (isClosed_eq hcont continuous_const).measurableSet
  exact h1.inter h2

lemma measurableSet_badSet (Q : QuotientInput) : MeasurableSet (badSet Q) := by
  obtain ⟨enum, henum_meas, henum_range, _⟩ := Q.h_enum
  have heq : badSet Q = ⋃ n : ℕ, ⋃ m : ℕ,
      (fun x : Q.X => ((enum x n).1, (enum x m).1)) ⁻¹'
        {pq : (Fin 6 → ℝ) × (Fin 6 → ℝ) |
          NonProp6 pq.1 pq.2 ∧ cross3 (dPart pq.1) (dPart pq.2) = 0} := by
    ext x
    simp only [badSet, BadPair, Set.mem_ofPred_eq, Set.mem_iUnion, Set.mem_preimage]
    constructor
    · rintro ⟨p, hp, q, hq, hbad⟩
      rw [← henum_range x] at hp hq
      obtain ⟨n, rfl⟩ := hp
      obtain ⟨m, rfl⟩ := hq
      exact ⟨n, m, hbad⟩
    · rintro ⟨n, m, hbad⟩
      exact ⟨enum x n, by rw [← henum_range x]; exact Set.mem_range_self n,
        enum x m, by rw [← henum_range x]; exact Set.mem_range_self m, hbad⟩
  rw [heq]
  refine MeasurableSet.iUnion fun n => MeasurableSet.iUnion fun m => ?_
  refine measurableSet_badPair_vec.preimage ?_
  exact (measurable_fst.comp (henum_meas n)).prodMk (measurable_fst.comp (henum_meas m))

def shearSMulVec (z : (ℝ × ℝ × ℝ) × (Fin 6 → ℝ)) : Fin 6 → ℝ :=
  phiMat (shearS ![z.1.1, z.1.2.1, z.1.2.2]) *ᵥ z.2

lemma measurable_shearSMulVec : Measurable shearSMulVec := by
  have heq : shearSMulVec =
      fun z => dwVec (dPart z.2 + cross3 ![z.1.1, z.1.2.1, z.1.2.2] (wPart z.2)) (wPart z.2) := by
    funext ⟨b, u⟩
    unfold shearSMulVec
    conv_lhs => rw [← dwVec_dPart_wPart u]
    rw [phiMat_shearS]
  rw [heq]
  refine Measurable.of_eval fun i => ?_
  fin_cases i
  · change Measurable (fun z : (ℝ × ℝ × ℝ) × (Fin 6 → ℝ) =>
      z.2 0 + (z.1.2.1 * z.2 5 - z.1.2.2 * z.2 4))
    fun_prop
  · change Measurable (fun z : (ℝ × ℝ × ℝ) × (Fin 6 → ℝ) =>
      z.2 1 + (z.1.2.2 * z.2 3 - z.1.1 * z.2 5))
    fun_prop
  · change Measurable (fun z : (ℝ × ℝ × ℝ) × (Fin 6 → ℝ) =>
      z.2 2 + (z.1.1 * z.2 4 - z.1.2.1 * z.2 3))
    fun_prop
  · change Measurable (fun z : (ℝ × ℝ × ℝ) × (Fin 6 → ℝ) => z.2 3)
    fun_prop
  · change Measurable (fun z : (ℝ × ℝ × ℝ) × (Fin 6 → ℝ) => z.2 4)
    fun_prop
  · change Measurable (fun z : (ℝ × ℝ × ℝ) × (Fin 6 → ℝ) => z.2 5)
    fun_prop

lemma measure_badSet_eq_zero (Q : QuotientInput) : Q.ρ (badSet Q) = 0 := by
  obtain ⟨enum, henum_meas, henum_range, _⟩ := Q.h_enum
  let S : Set ((ℝ × ℝ × ℝ) × Q.X) :=
    {bx | Q.act (shearS ![bx.1.1, bx.1.2.1, bx.1.2.2]) bx.2 ∈ badSet Q}
  have hS_eq : S = ⋃ n : ℕ, ⋃ m : ℕ,
      (fun bx : (ℝ × ℝ × ℝ) × Q.X =>
        (shearSMulVec (bx.1, (enum bx.2 n).1),
         shearSMulVec (bx.1, (enum bx.2 m).1))) ⁻¹'
        {pq : (Fin 6 → ℝ) × (Fin 6 → ℝ) |
          NonProp6 pq.1 pq.2 ∧ cross3 (dPart pq.1) (dPart pq.2) = 0} := by
    ext ⟨b, x⟩
    simp only [S, badSet, BadPair, shearSMulVec, Q.latticeSet_act, Set.mem_ofPred_eq,
      Set.mem_iUnion, Set.mem_preimage, Set.mem_image]
    constructor
    · rintro ⟨_, ⟨p, hp, rfl⟩, _, ⟨q, hq, rfl⟩, hbad⟩
      rw [← henum_range x] at hp hq
      obtain ⟨n, rfl⟩ := hp
      obtain ⟨m, rfl⟩ := hq
      exact ⟨n, m, hbad⟩
    · rintro ⟨n, m, hbad⟩
      exact ⟨_, ⟨enum x n, by rw [← henum_range x]; exact Set.mem_range_self n, rfl⟩,
        _, ⟨enum x m, by rw [← henum_range x]; exact Set.mem_range_self m, rfl⟩, hbad⟩
  have hS_meas : MeasurableSet S := by
    rw [hS_eq]
    refine MeasurableSet.iUnion fun n => MeasurableSet.iUnion fun m => ?_
    refine measurableSet_badPair_vec.preimage ?_
    have hm1 : Measurable (fun bx : (ℝ × ℝ × ℝ) × Q.X =>
        shearSMulVec (bx.1, (enum bx.2 n).1)) :=
      measurable_shearSMulVec.comp
        (measurable_fst.prodMk ((measurable_fst.comp (henum_meas n)).comp measurable_snd))
    have hm2 : Measurable (fun bx : (ℝ × ℝ × ℝ) × Q.X =>
        shearSMulVec (bx.1, (enum bx.2 m).1)) :=
      measurable_shearSMulVec.comp
        (measurable_fst.prodMk ((measurable_fst.comp (henum_meas m)).comp measurable_snd))
    exact hm1.prodMk hm2
  have hway1 : (mu3.prod Q.ρ) S = Q.ρ (badSet Q) := by
    rw [Measure.prod_apply hS_meas]
    have hslice : ∀ b : ℝ × ℝ × ℝ, Q.ρ (Prod.mk b ⁻¹' S) = Q.ρ (badSet Q) := fun b =>
      (Q.act_meas (shearS ![b.1, b.2.1, b.2.2])).measure_preimage
        (measurableSet_badSet Q).nullMeasurableSet
    simp_rw [hslice]
    simp [mu3, mu2]
  have hway2 : (mu3.prod Q.ρ) S = 0 := by
    refine prod_measure_eq_zero_of_ae mu3 Q.ρ hS_meas ?_
    refine Filter.Eventually.of_forall fun x => ?_
    have hslice_eq : {b : ℝ × ℝ × ℝ | (b, x) ∈ S} =
        ⋃ n : ℕ, ⋃ m : ℕ, {b : ℝ × ℝ × ℝ |
          BadPair (phiMat (shearS ![b.1, b.2.1, b.2.2]) *ᵥ (enum x n).1, (enum x n).2)
                  (phiMat (shearS ![b.1, b.2.1, b.2.2]) *ᵥ (enum x m).1, (enum x m).2)} := by
      ext b
      simp only [hS_eq, BadPair, shearSMulVec, Set.mem_ofPred_eq, Set.mem_iUnion, Set.mem_preimage]
    rw [hslice_eq]
    exact measure_iUnion_null fun n => measure_iUnion_null fun m =>
      mu3_shearS_badPair_zero (enum x n) (enum x m)
  exact hway1.symm.trans hway2

lemma distinct_vel_of_not_mem_badSet (Q : QuotientInput) {x : Q.X} (hx : x ∉ badSet Q)
    {p q : (Fin 6 → ℝ) × (Fin 6 → ℝ)}
    (hpL : p ∈ Q.latticeSet x) (hqL : q ∈ Q.latticeSet x)
    (hpW : inWindow p) (hqW : inWindow q) (hpq : p ≠ q) :
    (extractScaled p).2 ≠ (extractScaled q).2 := by
  intro hvel
  apply hx
  refine ⟨p, hpL, q, hqL, ?_, ?_⟩
  · rw [nonProp6_iff]
    refine ⟨?_, ?_⟩
    · intro hp0
      have hd2 : dPart p.1 2 = 0 := by rw [hp0]; rfl
      linarith [d2_pos_of_inWindow hpW]
    · intro τ hτ
      have hdp2 : dPart p.1 2 ≠ 0 := ne_of_gt (d2_pos_of_inWindow hpW)
      have hdq2 : dPart q.1 2 ≠ 0 := ne_of_gt (d2_pos_of_inWindow hqW)
      have hτ_ne : τ ≠ 0 := by
        intro h0
        have : dPart q.1 2 = 0 := by rw [hτ, h0, zero_smul]; rfl
        exact hdq2 this
      have hpos : pos0 q.1 = pos0 p.1 := by
        have hdq : dPart q.1 = τ • dPart p.1 := by ext i; rw [hτ]; rfl
        have hwq : wPart q.1 = τ • wPart p.1 := by ext i; rw [hτ]; rfl
        have hgamma : gammaVal q.1 = gammaVal p.1 := by
          unfold gammaVal
          rw [hdq, hwq]
          have h1 : dot3 (τ • dPart p.1) (τ • wPart p.1) =
              τ ^ 2 * dot3 (dPart p.1) (wPart p.1) := by
            simp [dot3, Fin.sum_univ_three]; ring
          have h2 : dot3 (τ • dPart p.1) (τ • dPart p.1) =
              τ ^ 2 * dot3 (dPart p.1) (dPart p.1) := by
            simp [dot3, Fin.sum_univ_three]; ring
          rw [h1, h2]
          have hτ2 : τ ^ 2 ≠ 0 := pow_ne_zero 2 hτ_ne
          field_simp [hτ2]
        have hu : uVec q.1 = τ • uVec p.1 := by
          unfold uVec; rw [hdq, hwq, hgamma]; ext i; simp; ring
        ext i
        fin_cases i <;> simp [pos0, hu, hdq] <;> field_simp [hτ_ne, hdp2]
      have hsep := separation_of_inWindow Q x hpL hqL hpW hqW hpq 0
      simp only [zero_smul, add_zero, extractScaled] at hsep
      rw [hpos, sub_self, norm_zero] at hsep
      linarith
  · have hdp2 : dPart p.1 2 ≠ 0 := ne_of_gt (d2_pos_of_inWindow hpW)
    have hdq2 : dPart q.1 2 ≠ 0 := ne_of_gt (d2_pos_of_inWindow hqW)
    have hv0 : dPart p.1 0 / dPart p.1 2 = dPart q.1 0 / dPart q.1 2 := by
      have h0 := congr_arg (fun z : PC000674.Plane => z 0) hvel
      simp only [extractScaled, toPlane, vel, Pi.smul_apply, smul_eq_mul,
        Matrix.cons_val_zero] at h0
      linarith
    have hv1 : dPart p.1 1 / dPart p.1 2 = dPart q.1 1 / dPart q.1 2 := by
      have h1 := congr_arg (fun z : PC000674.Plane => z 1) hvel
      simp [extractScaled, toPlane, vel] at h1
      linarith
    have h0' : dPart p.1 0 * dPart q.1 2 = dPart q.1 0 * dPart p.1 2 := by
      rwa [div_eq_div_iff hdp2 hdq2] at hv0
    have h1' : dPart p.1 1 * dPart q.1 2 = dPart q.1 1 * dPart p.1 2 := by
      rwa [div_eq_div_iff hdp2 hdq2] at hv1
    ext i
    fin_cases i
    · simp [cross3]; linarith
    · simp [cross3]; linarith
    · simp [cross3]
      have hmul : (dPart p.1 0 * dPart q.1 1 - dPart p.1 1 * dPart q.1 0) * dPart p.1 2 *
          dPart q.1 2 = 0 := by
        linear_combination dPart p.1 2 * dPart q.1 1 * h0' - dPart p.1 2 * dPart q.1 0 * h1'
      have h2ne : dPart p.1 2 * dPart q.1 2 ≠ 0 := mul_ne_zero hdp2 hdq2
      rw [mul_assoc] at hmul
      exact (mul_eq_zero.mp hmul).resolve_right h2ne

/-! ### 9. Almost Sure Nonemptiness -/

def nonemptySet (Q : QuotientInput) : Set Q.X :=
  {x | (Q.latticeSet x ∩ windowSet).Nonempty}

lemma measure_nonemptySet_eq_one (Q : QuotientInput) : Q.ρ (nonemptySet Q) = 1 := by
  have hopen : IsOpen (nonemptySet Q) := Q.h_open_hit windowSet isOpen_windowSet
  have hne : (nonemptySet Q).Nonempty := by
    obtain ⟨x0, hx0⟩ := Q.h_basepoint_e3
    let s : ℝ := 1 / 32
    let c : ℝ := Real.sqrt (1 - s ^ 2)
    have hcs_nonneg : 0 ≤ 1 - s ^ 2 := by norm_num [s]
    have hcs_sq : c ^ 2 + s ^ 2 = 1 := by
      have : c ^ 2 = 1 - s ^ 2 := Real.sq_sqrt hcs_nonneg
      linarith
    let R : Matrix (Fin 3) (Fin 3) ℝ :=
      !![c, 0, s;
         0, 1, 0;
        -s, 0, c]
    have hRdet : R.det = 1 := by
      simp [R, Matrix.det_fin_three]; linarith
    have hRorth : R * Rᵀ = 1 := by
      ext i j; fin_cases i <;> fin_cases j <;>
        simp [R, Matrix.mul_apply, Fin.sum_univ_three] <;> linarith
    have hRe3 : R *ᵥ ![0, 0, 1] = ![s, 0, c] := by
      ext i; fin_cases i <;> simp [R, Matrix.mulVec, dotProduct, Fin.sum_univ_three]
    refine ⟨Q.act (rot3SL4 R hRdet) x0, (dwVec ![s, 0, c] ![s, 0, c], z0), ?_, ?_⟩
    · rw [Q.latticeSet_act]
      refine ⟨(dwVec ![0, 0, 1] ![0, 0, 1], ![0, 0, 1, 0, 0, 0]), hx0, ?_⟩
      apply Prod.ext
      · dsimp only; rw [phiMat_rot3SL4 R hRorth hRdet, hRe3]
      · rfl
    · show inWindow (dwVec ![s, 0, c] ![s, 0, c], z0)
      simp only [inWindow, dPart_dwVec, wPart_dwVec]
      have hc_gt : 511 / 512 < c := by
        have hsq : (511 / 512 : ℝ) ^ 2 < 1 - s ^ 2 := by norm_num [s]
        have h0 : (0 : ℝ) ≤ 511 / 512 := by norm_num
        rw [← Real.sqrt_sq h0]
        exact Real.sqrt_lt_sqrt (by positivity) hsq
      refine ⟨?_, ?_, ?_, ?_⟩
      · rw [normSq3_eq]
        simp [e3, eta]
        nlinarith
      · simp only [Matrix.cons_val_zero, Matrix.cons_val_one, s, eta]
        norm_num
      · simp only [sub_self, abs_zero]
        have hdd : dot3 ![s, 0, c] ![s, 0, c] = 1 := by
          simp [dot3, Fin.sum_univ_three]; linarith
        rw [hdd]; unfold eta; norm_num
      · simp [normSq6, eta]
  have hpos : Q.ρ (nonemptySet Q) ≠ 0 := hopen.measure_ne_zero Q.ρ hne
  have hinv : ∀ t : ℝ, Q.act (shearN ![t, 0, 0]) ⁻¹' nonemptySet Q = nonemptySet Q := by
    intro t
    ext x
    simp only [Set.mem_preimage, nonemptySet, Set.mem_ofPred_eq, Set.Nonempty,
      Set.mem_inter_iff, windowSet, Q.latticeSet_act, Set.mem_image]
    constructor
    · rintro ⟨_, ⟨p, hpL, rfl⟩, hpW⟩
      exact ⟨p, hpL, (inWindow_shearN_iff _ p).mp hpW⟩
    · rintro ⟨p, hpL, hpW⟩
      exact ⟨(phiMat (shearN ![t, 0, 0]) *ᵥ p.1, p.2), ⟨p, hpL, rfl⟩,
        (inWindow_shearN_iff _ p).mpr hpW⟩
  rcases Q.h_erg (nonemptySet Q) hopen.measurableSet hinv with h0 | h1
  · exact absurd h0 hpos
  · exact h1

/-! ### 10. Final Assembly: Existence of the Stationary Isotropic Disk Gas -/

theorem exists_stationary_isotropic_disk_gas_of_quotient (Q : QuotientInput) :
    ∃ (m M : ℝ) (μ : MeasureTheory.Measure PC000674.Configuration),
      0 < m ∧ m < M ∧ MeasureTheory.IsProbabilityMeasure μ ∧
      (∀ᵐ C ∂μ, PC000674.Admissible m M C) ∧
      (∀ a : PC000674.Plane, MeasurePreserving (PC000674.translate a) μ μ) ∧
      (∀ R : PC000674.Plane ≃ₗᵢ[ℝ] PC000674.Plane, R.toLinearEquiv.toLinearMap.det = 1 →
        MeasurePreserving (PC000674.rotate R) μ μ) ∧
      (∀ t : ℝ, MeasurePreserving (PC000674.advance t) μ μ) ∧
      PC000674.TranslationErgodic μ := by
  have hΨ : Measurable (gasMap Q) := measurable_gasMap Q
  let μ : Measure PC000674.Configuration := Q.ρ.map (gasMap Q)
  have hprob : IsProbabilityMeasure μ := ⟨by
    dsimp only [μ]
    rw [Measure.map_apply hΨ MeasurableSet.univ, Set.preimage_univ, measure_univ]⟩
  refine ⟨1 / 8, 2, μ, by norm_num, by norm_num, hprob, ?_, ?_, ?_, ?_, ?_⟩
  · rw [ae_map_iff hΨ.aemeasurable (measurableSet_admissible (1 / 8) 2)]
    have hne_ae : ∀ᵐ x ∂Q.ρ, x ∈ nonemptySet Q := by
      rw [ae_iff]
      have hopen := Q.h_open_hit windowSet isOpen_windowSet
      have hcompl := prob_compl_eq_zero_iff (μ := Q.ρ) hopen.measurableSet
      exact hcompl.mpr (measure_nonemptySet_eq_one Q)
    have hbad_ae : ∀ᵐ x ∂Q.ρ, x ∉ badSet Q := by
      rw [ae_iff]
      simpa using measure_badSet_eq_zero Q
    filter_upwards [hne_ae, hbad_ae] with x hxne hxbad
    refine ⟨?_, ?_, ?_, ?_⟩
    · obtain ⟨p, hp⟩ := hxne
      exact ⟨extractScaled p, p, hp, rfl⟩
    · intro K hK
      refine finite_inter_compact_of_separated ?_ hK
      rintro _ ⟨p, ⟨hpL, hpW⟩, rfl⟩ _ ⟨q, ⟨hqL, hqW⟩, rfl⟩ hne
      have hpq : p ≠ q := fun h => hne (congr_arg extractScaled h)
      have hsep := separation_of_inWindow Q x hpL hqL hpW hqW hpq 0
      simpa using hsep
    · rintro _ ⟨p, ⟨_, hpW⟩, rfl⟩
      exact speed_bounds_of_inWindow hpW
    · rintro _ ⟨p, ⟨hpL, hpW⟩, rfl⟩ _ ⟨q, ⟨hqL, hqW⟩, rfl⟩ hne
      have hpq : p ≠ q := fun h => hne (congr_arg extractScaled h)
      exact ⟨distinct_vel_of_not_mem_badSet Q hxbad hpL hqL hpW hqW hpq,
        fun t => separation_of_inWindow Q x hpL hqL hpW hqW hpq t⟩
  · intro a
    refine ⟨measurable_translate a, ?_⟩
    dsimp only [μ]
    rw [Measure.map_map (measurable_translate a) hΨ]
    have hcomp : PC000674.translate a ∘ gasMap Q =
        gasMap Q ∘ Q.act (shearN ![a 0 / 16, a 1 / 16, 0]) := by
      funext x; exact (gasMap_shearN_horiz Q a x).symm
    rw [hcomp, ← Measure.map_map hΨ (Q.act_meas _).measurable, (Q.act_meas _).map_eq]
  · intro R hdet
    refine ⟨measurable_rotate R, ?_⟩
    dsimp only [μ]
    rw [Measure.map_map (measurable_rotate R) hΨ]
    have hcomp : PC000674.rotate R ∘ gasMap Q =
        gasMap Q ∘ Q.act (rotPlaneSL4 R hdet) := by
      funext x; exact (gasMap_rotPlaneSL4 Q R hdet x).symm
    rw [hcomp, ← Measure.map_map hΨ (Q.act_meas _).measurable, (Q.act_meas _).map_eq]
  · intro t
    refine ⟨measurable_advance t, ?_⟩
    dsimp only [μ]
    rw [Measure.map_map (measurable_advance t) hΨ]
    have hcomp : PC000674.advance t ∘ gasMap Q =
        gasMap Q ∘ Q.act (shearN ![0, 0, -t]) := by
      funext x; exact (gasMap_shearN_time Q t x).symm
    rw [hcomp, ← Measure.map_map hΨ (Q.act_meas _).measurable, (Q.act_meas _).map_eq]
  · intro E hE hinv
    have hμE : μ E = Q.ρ (gasMap Q ⁻¹' E) := Measure.map_apply hΨ hE
    rw [hμE]
    refine Q.h_erg (gasMap Q ⁻¹' E) (hE.preimage hΨ) fun t => ?_
    ext x
    simp only [Set.mem_preimage]
    rw [gasMap_shearN_e0 Q t x]
    have ht := congr_fun (congr_arg Set.Mem (hinv (toPlane ![16 * t, 0]))) (gasMap Q x)
    exact eq_iff_iff.mp ht

end PC674.Part5

end Part5_Section

open MeasureTheory in
open PC000674 in
theorem exists_stationary_isotropic_disk_gas :
    ∃ (m M : ℝ) (μ : Measure Configuration),
      0 < m ∧ m < M ∧ IsProbabilityMeasure μ ∧
      (∀ᵐ C ∂μ, Admissible m M C) ∧
      (∀ a : Plane, MeasurePreserving (PC000674.translate a) μ μ) ∧
      (∀ R : Plane ≃ₗᵢ[ℝ] Plane, R.toLinearEquiv.toLinearMap.det = 1 →
        MeasurePreserving (PC000674.rotate R) μ μ) ∧
      (∀ t : ℝ, MeasurePreserving (PC000674.advance t) μ μ) ∧
      TranslationErgodic μ :=
  PC674.Part5.exists_stationary_isotropic_disk_gas_of_quotient
    { X := PC674.Part3.X
      ρ := PC674.Part3.ρ
      act := fun A x => (A, (1 : PC674.Part3.C)) • x
      act_one := fun x => one_smul _ x
      act_mul := fun A B x => by
        show ((A * B, (1 : PC674.Part3.C)) : PC674.Part3.L) • x =
          ((A, (1 : PC674.Part3.C)) : PC674.Part3.L) •
            (((B, (1 : PC674.Part3.C)) : PC674.Part3.L) • x)
        rw [← mul_smul]
        simp
      act_meas := fun A =>
        MeasureTheory.measurePreserving_smul (A, (1 : PC674.Part3.C)) PC674.Part3.ρ
      act_continuous :=
        continuous_smul.comp ((continuous_fst.prodMk continuous_const).prodMk continuous_snd)
      h_erg := fun E hE_meas hE_inv =>
        PC674.Part4.mautner_ergodic_of_cocompact
          PC674.Part1.sl4_subgroup_eq_top_of_transvections
          PC674.Part1.sl4_isMulRightInvariant_haar
          PC674.Part3.Γ PC674.Part3.hΓ_dense PC674.Part3.ρ
          PC674.Part3.map_mk_μ_L_ac_ρ E hE_meas
          (fun t => by simpa [PC674.Part1.shearN_e0] using hE_inv t)
      latticeSet := PC674.Part3.latticeSet
      latticeSet_act := PC674.Part3.latticeSet_smul_SL4
      latticeSet_arith := PC674.Part3.latticeSet_arith
      h_enum := PC674.Part3.exists_measurable_enum
      h_open_hit := PC674.Part3.isOpen_latticeSet_hit
      h_basepoint_e3 := PC674.Part3.exists_basepoint_e3 }
