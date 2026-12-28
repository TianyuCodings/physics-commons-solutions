import Mathlib

noncomputable section

namespace PC001975

/-- A pair consisting of squared mass in external mass units and integer spin. -/
abbrev Pole := ℝ × ℕ

def symmetricPoint : ℝ := 4 / 3

def normalizationTransfer : ℝ := 21 / 10

/-- `P_J(1 + 2 t / (z - 4))`, written as the finite Legendre expansion at 1. -/
def legendreResidue (pole : Pole) (t : ℝ) : ℝ :=
  ∑ k ∈ Finset.range (pole.2 + 1),
    (pole.2.choose k : ℝ) * ((pole.2 + k).choose k : ℝ) * (t / (pole.1 - 4)) ^ k

/-- Twice-subtracted fixed-transfer kernel, with `s + t + u = 4`. -/
def dispersionKernel (z s t : ℝ) : ℝ :=
  1 / (z - s) + 1 / (z - (4 - s - t)) -
    1 / (z - symmetricPoint) - 1 / (z - (4 - t - symmetricPoint))

/-- The fixed-transfer reconstruction's defect under `t ↔ u`. -/
def crossingKernel (pole : Pole) (s t : ℝ) : ℝ :=
  let u := 4 - s - t
  legendreResidue pole t * dispersionKernel pole.1 s t -
    legendreResidue pole u * dispersionKernel pole.1 s u +
    legendreResidue pole symmetricPoint *
      (dispersionKernel pole.1 t symmetricPoint - dispersionKernel pole.1 u symmetricPoint)

/-- The contribution per unit squared coupling to the coefficient of `(s-u)^2/4`. -/
def normalizationKernel (pole : Pole) : ℝ :=
  let t := normalizationTransfer
  2 * legendreResidue pole t / (pole.1 - 2 + t / 2) ^ 3

/-- A real neighborhood of the symmetric point in all three channels. -/
def inCrossingPatch (s t : ℝ) : Prop :=
  s ∈ Set.Ioo 1 (5 / 3) ∧ t ∈ Set.Ioo 1 (5 / 3) ∧ 4 - s - t ∈ Set.Ioo 1 (5 / 3)

/-- Below `gap`, the tensor entries and the spin-four entry are the only positive-spin masses. -/
def permittedPole (tensor excitedTensor spinFour gap : ℝ) (pole : Pole) : Prop :=
  0 < pole.2 ∧ Even pole.2 ∧
    ((pole.2 = 2 ∧ (pole.1 = tensor ∨ pole.1 = excitedTensor ∨ pole.1 = spinFour)) ∨
      pole = (spinFour, 4) ∨ gap ≤ pole.1)

/-- Discrete positive-spin spectral weights obeying the dispersive crossing identities. -/
structure GlueballPoleData (tensor excitedTensor spinFour gap : ℝ) where
  weight : Pole → ℝ
  weight_nonneg : ∀ pole, 0 ≤ weight pole
  support_condition : ∀ pole, weight pole ≠ 0 → permittedPole tensor excitedTensor spinFour gap pole
  finite_below : ∀ upper : ℝ, {pole : Pole | weight pole ≠ 0 ∧ pole.1 ≤ upper}.Finite
  normalization : HasSum (fun pole => weight pole * normalizationKernel pole) 1
  crossing : ∀ s t, inCrossingPatch s t → HasSum (fun pole => weight pole * crossingKernel pole s t) 0

end PC001975

open PC001975

namespace PC001975Proof

private def omegaKernel (pole : Pole) : ℝ :=
  (-2) * crossingKernel pole (19 / 18) (3 / 2) +
  (-10) * crossingKernel pole (7 / 6) (13 / 9) +
  (-5) * crossingKernel pole (10 / 9) (25 / 18)

private def coeffA1 (z : ℝ) : ℝ :=
  (-2) * dispersionKernel z (19 / 18) (3 / 2) + 5 * dispersionKernel z (10 / 9) (3 / 2)

private def coeffA2 (z : ℝ) : ℝ :=
  (-10) * dispersionKernel z (7 / 6) (13 / 9) + 2 * dispersionKernel z (19 / 18) (13 / 9)

private def coeffA3 (z : ℝ) : ℝ :=
  (-5) * dispersionKernel z (10 / 9) (25 / 18) + 10 * dispersionKernel z (7 / 6) (25 / 18)

private def coeffA0 (z : ℝ) : ℝ :=
  3 * dispersionKernel z (3 / 2) symmetricPoint -
  8 * dispersionKernel z (13 / 9) symmetricPoint +
  5 * dispersionKernel z (25 / 18) symmetricPoint

private lemma patch_pt1 : inCrossingPatch (19 / 18) (3 / 2) := by
  unfold inCrossingPatch
  exact ⟨⟨by norm_num, by norm_num⟩, ⟨by norm_num, by norm_num⟩, ⟨by norm_num, by norm_num⟩⟩

private lemma patch_pt2 : inCrossingPatch (7 / 6) (13 / 9) := by
  unfold inCrossingPatch
  exact ⟨⟨by norm_num, by norm_num⟩, ⟨by norm_num, by norm_num⟩, ⟨by norm_num, by norm_num⟩⟩

private lemma patch_pt3 : inCrossingPatch (10 / 9) (25 / 18) := by
  unfold inCrossingPatch
  exact ⟨⟨by norm_num, by norm_num⟩, ⟨by norm_num, by norm_num⟩, ⟨by norm_num, by norm_num⟩⟩

private lemma legendreResidue_two (z t : ℝ) :
    legendreResidue (z, 2) t = 1 + 6 * (t / (z - 4)) + 6 * (t / (z - 4)) ^ 2 := by
  unfold legendreResidue
  simp only [Finset.sum_range_succ, Finset.range_zero, Finset.sum_empty]
  norm_num [Nat.choose]

private lemma legendreResidue_four (z t : ℝ) :
    legendreResidue (z, 4) t =
      1 + 20 * (t / (z - 4)) + 90 * (t / (z - 4)) ^ 2 +
        140 * (t / (z - 4)) ^ 3 + 70 * (t / (z - 4)) ^ 4 := by
  unfold legendreResidue
  simp only [Finset.sum_range_succ, Finset.range_zero, Finset.sum_empty]
  norm_num [Nat.choose]

private lemma legendreResidue_nonneg {z t : ℝ} {J : ℕ} (hz : 4 < z) (ht : 0 ≤ t) :
    0 ≤ legendreResidue (z, J) t := by
  unfold legendreResidue
  apply Finset.sum_nonneg
  intro k _
  have h1 : 0 ≤ (J.choose k : ℝ) := Nat.cast_nonneg _
  have h2 : 0 ≤ ((J + k).choose k : ℝ) := Nat.cast_nonneg _
  have h3 : 0 ≤ (t / (z - 4)) ^ k := pow_nonneg (div_nonneg ht (by linarith)) k
  exact mul_nonneg (mul_nonneg h1 h2) h3

private lemma legendreResidue_ge_one {z t : ℝ} {J : ℕ} (hz : 4 < z) (ht : 0 ≤ t) :
    1 ≤ legendreResidue (z, J) t := by
  unfold legendreResidue
  have hmem : (0 : ℕ) ∈ Finset.range (J + 1) := Finset.mem_range.mpr (Nat.succ_pos J)
  have hle := Finset.single_le_sum (f := fun k =>
      (J.choose k : ℝ) * ((J + k).choose k : ℝ) * (t / (z - 4)) ^ k)
    (fun k _ => by
      have h1 : 0 ≤ (J.choose k : ℝ) := Nat.cast_nonneg _
      have h2 : 0 ≤ ((J + k).choose k : ℝ) := Nat.cast_nonneg _
      have h3 : 0 ≤ (t / (z - 4)) ^ k := pow_nonneg (div_nonneg ht (by linarith)) k
      exact mul_nonneg (mul_nonneg h1 h2) h3)
    hmem
  simpa using hle

private lemma legendreResidue_mono {z t₁ t₂ : ℝ} {J : ℕ}
    (hz : 4 < z) (ht₁ : 0 ≤ t₁) (hle : t₁ ≤ t₂) :
    legendreResidue (z, J) t₁ ≤ legendreResidue (z, J) t₂ := by
  unfold legendreResidue
  apply Finset.sum_le_sum
  intro k _
  have hcoeff : 0 ≤ (J.choose k : ℝ) * ((J + k).choose k : ℝ) :=
    mul_nonneg (Nat.cast_nonneg _) (Nat.cast_nonneg _)
  have hdiv1 : 0 ≤ t₁ / (z - 4) := div_nonneg ht₁ (by linarith)
  have hdivle : t₁ / (z - 4) ≤ t₂ / (z - 4) := div_le_div_of_nonneg_right hle (by linarith)
  exact mul_le_mul_of_nonneg_left (pow_le_pow_left₀ hdiv1 hdivle k) hcoeff

private lemma normalizationKernel_pos_of_gt_four {z : ℝ} {J : ℕ} (hz : 4 < z) :
    0 < normalizationKernel (z, J) := by
  unfold normalizationKernel
  have hleg : 1 ≤ legendreResidue (z, J) normalizationTransfer :=
    legendreResidue_ge_one hz (by unfold normalizationTransfer; norm_num)
  have hden : 0 < (z - 2 + normalizationTransfer / 2) ^ 3 := by
    apply pow_pos
    unfold normalizationTransfer
    linarith
  exact div_pos (by linarith) hden

private lemma normalizationKernel_pos_tensor {z : ℝ}
    (h1 : normalizationTransfer < z) (h2 : z < 4) :
    0 < normalizationKernel (z, 2) := by
  unfold normalizationKernel
  dsimp only
  rw [legendreResidue_two]
  unfold normalizationTransfer at h1 ⊢
  set x : ℝ := (21 / 10 : ℝ) / (z - 4)
  have hx0 : x < 0 := div_neg_of_pos_of_neg (by norm_num) (by linarith)
  have hx1 : x + 1 < 0 := by
    have hEq : x + 1 = (z - 19 / 10) / (z - 4) := by
      dsimp [x]
      field_simp [show z - 4 ≠ 0 by linarith]
      ring
    rw [hEq]
    exact div_neg_of_pos_of_neg (by linarith) (by linarith)
  have hleg : 0 < 1 + 6 * x + 6 * x ^ 2 := by nlinarith
  have hden : 0 < (z - 2 + (21 / 10 : ℝ) / 2) ^ 3 := pow_pos (by linarith) 3
  exact div_pos (by linarith) hden

private lemma omegaKernel_eq (pole : Pole) :
    omegaKernel pole =
      coeffA1 pole.1 * legendreResidue pole (3 / 2) +
      coeffA2 pole.1 * legendreResidue pole (13 / 9) +
      coeffA3 pole.1 * legendreResidue pole (25 / 18) +
      coeffA0 pole.1 * legendreResidue pole (4 / 3) := by
  unfold omegaKernel crossingKernel coeffA1 coeffA2 coeffA3 coeffA0 symmetricPoint
  have h1 : (4 : ℝ) - 19 / 18 - 3 / 2 = 13 / 9 := by norm_num
  have h2 : (4 : ℝ) - 7 / 6 - 13 / 9 = 25 / 18 := by norm_num
  have h3 : (4 : ℝ) - 10 / 9 - 25 / 18 = 3 / 2 := by norm_num
  rw [h1, h2, h3]
  ring

private lemma coeffA1_eq {z : ℝ} (hz : 3 / 2 < z) :
    coeffA1 z = (-5 / 8748 * (4 * z - 5)) /
      ((z - 19 / 18) * (z - 13 / 9) * (z - 10 / 9) * (z - 25 / 18) * (z - 4 / 3) * (z - 7 / 6)) := by
  unfold coeffA1 dispersionKernel symmetricPoint
  obtain ⟨w, hw, rfl⟩ : ∃ w : ℝ, 0 < w ∧ z = w + 3 / 2 := ⟨z - 3 / 2, by linarith, by ring⟩
  ring_nf
  field_simp
  ring

private lemma coeffA2_eq {z : ℝ} (hz : 3 / 2 < z) :
    coeffA2 z = (5 / 13122 * (18 * z - 23)) /
      ((z - 7 / 6) * (z - 25 / 18) * (z - 19 / 18) * (z - 3 / 2) * (z - 4 / 3) * (z - 11 / 9)) := by
  unfold coeffA2 dispersionKernel symmetricPoint
  obtain ⟨w, hw, rfl⟩ : ∃ w : ℝ, 0 < w ∧ z = w + 3 / 2 := ⟨z - 3 / 2, by linarith, by ring⟩
  ring_nf
  field_simp
  ring

private lemma coeffA3_eq {z : ℝ} (hz : 3 / 2 < z) :
    coeffA3 z = (-5 / 26244 * (36 * z - 47)) /
      ((z - 10 / 9) * (z - 3 / 2) * (z - 7 / 6) * (z - 13 / 9) * (z - 4 / 3) * (z - 23 / 18)) := by
  unfold coeffA3 dispersionKernel symmetricPoint
  obtain ⟨w, hw, rfl⟩ : ∃ w : ℝ, 0 < w ∧ z = w + 3 / 2 := ⟨z - 3 / 2, by linarith, by ring⟩
  ring_nf
  field_simp
  ring

private lemma coeffA0_eq {z : ℝ} (hz : 3 / 2 < z) :
    coeffA0 z = (5 / 2187 * (z - 4 / 3)) /
      ((z - 3 / 2) * (z - 7 / 6) * (z - 13 / 9) * (z - 11 / 9) * (z - 25 / 18) * (z - 23 / 18)) := by
  unfold coeffA0 dispersionKernel symmetricPoint
  obtain ⟨w, hw, rfl⟩ : ∃ w : ℝ, 0 < w ∧ z = w + 3 / 2 := ⟨z - 3 / 2, by linarith, by ring⟩
  ring_nf
  field_simp
  ring

private lemma prod6_ge {z a b c d e f : ℝ} (hz : 4 < z)
    (ha : z / 2 ≤ a) (hb : z / 2 ≤ b) (hc : z / 2 ≤ c)
    (hd : z / 2 ≤ d) (he : z / 2 ≤ e) (hf : z / 2 ≤ f) :
    z ^ 6 / 64 ≤ a * b * c * d * e * f := by
  have hz2 : 0 ≤ z / 2 := by linarith
  have ha0 : 0 ≤ a := by linarith
  have hb0 : 0 ≤ b := by linarith
  have hc0 : 0 ≤ c := by linarith
  have hd0 : 0 ≤ d := by linarith
  have he0 : 0 ≤ e := by linarith
  have h1 : (z / 2) * (z / 2) ≤ a * b := mul_le_mul ha hb hz2 ha0
  have h2 : (z / 2) * (z / 2) * (z / 2) ≤ a * b * c :=
    mul_le_mul h1 hc hz2 (mul_nonneg ha0 hb0)
  have h3 : (z / 2) * (z / 2) * (z / 2) * (z / 2) ≤ a * b * c * d :=
    mul_le_mul h2 hd hz2 (mul_nonneg (mul_nonneg ha0 hb0) hc0)
  have h4 : (z / 2) * (z / 2) * (z / 2) * (z / 2) * (z / 2) ≤ a * b * c * d * e :=
    mul_le_mul h3 he hz2 (mul_nonneg (mul_nonneg (mul_nonneg ha0 hb0) hc0) hd0)
  have h5 : (z / 2) * (z / 2) * (z / 2) * (z / 2) * (z / 2) * (z / 2) ≤ a * b * c * d * e * f :=
    mul_le_mul h4 hf hz2 (mul_nonneg (mul_nonneg (mul_nonneg (mul_nonneg ha0 hb0) hc0) hd0) he0)
  linarith

private lemma coeffA1_abs_le {z : ℝ} (hz : 4 < z) : |coeffA1 z| ≤ 1 / (4 * z ^ 4) := by
  rw [coeffA1_eq (by linarith)]
  have hden : z ^ 6 / 64 ≤
      (z - 19 / 18) * (z - 13 / 9) * (z - 10 / 9) * (z - 25 / 18) * (z - 4 / 3) * (z - 7 / 6) :=
    prod6_ge hz (by linarith) (by linarith) (by linarith) (by linarith) (by linarith) (by linarith)
  have hden_pos : 0 < (z - 19 / 18) * (z - 13 / 9) * (z - 10 / 9) * (z - 25 / 18) * (z - 4 / 3) * (z - 7 / 6) :=
    lt_of_lt_of_le (by positivity) hden
  rw [abs_div, abs_of_pos hden_pos, div_le_div_iff₀ hden_pos (by positivity)]
  have hnum : |-5 / 8748 * (4 * z - 5)| ≤ 20 / 8748 * z := by
    rw [abs_of_neg (by linarith)]
    linarith
  have hz5 : 0 ≤ z ^ 5 := by positivity
  have h1 : |-5 / 8748 * (4 * z - 5)| * (4 * z ^ 4) ≤ 80 / 8748 * z ^ 5 := by
    calc |-5 / 8748 * (4 * z - 5)| * (4 * z ^ 4)
        ≤ (20 / 8748 * z) * (4 * z ^ 4) := mul_le_mul_of_nonneg_right hnum (by positivity)
      _ = 80 / 8748 * z ^ 5 := by ring
  have h2 : 80 / 8748 * z ^ 5 ≤ z ^ 6 / 64 := by
    have : (80 / 8748 : ℝ) ≤ z / 64 := by linarith
    calc 80 / 8748 * z ^ 5 ≤ (z / 64) * z ^ 5 := mul_le_mul_of_nonneg_right this hz5
      _ = z ^ 6 / 64 := by ring
  linarith

private lemma coeffA2_abs_le {z : ℝ} (hz : 4 < z) : |coeffA2 z| ≤ 1 / (4 * z ^ 4) := by
  rw [coeffA2_eq (by linarith)]
  have hden : z ^ 6 / 64 ≤
      (z - 7 / 6) * (z - 25 / 18) * (z - 19 / 18) * (z - 3 / 2) * (z - 4 / 3) * (z - 11 / 9) :=
    prod6_ge hz (by linarith) (by linarith) (by linarith) (by linarith) (by linarith) (by linarith)
  have hden_pos : 0 < (z - 7 / 6) * (z - 25 / 18) * (z - 19 / 18) * (z - 3 / 2) * (z - 4 / 3) * (z - 11 / 9) :=
    lt_of_lt_of_le (by positivity) hden
  rw [abs_div, abs_of_pos hden_pos, div_le_div_iff₀ hden_pos (by positivity)]
  have hnum : |5 / 13122 * (18 * z - 23)| ≤ 90 / 13122 * z := by
    rw [abs_of_pos (by linarith)]
    linarith
  have hz5 : 0 ≤ z ^ 5 := by positivity
  have h1 : |5 / 13122 * (18 * z - 23)| * (4 * z ^ 4) ≤ 360 / 13122 * z ^ 5 := by
    calc |5 / 13122 * (18 * z - 23)| * (4 * z ^ 4)
        ≤ (90 / 13122 * z) * (4 * z ^ 4) := mul_le_mul_of_nonneg_right hnum (by positivity)
      _ = 360 / 13122 * z ^ 5 := by ring
  have h2 : 360 / 13122 * z ^ 5 ≤ z ^ 6 / 64 := by
    have : (360 / 13122 : ℝ) ≤ z / 64 := by linarith
    calc 360 / 13122 * z ^ 5 ≤ (z / 64) * z ^ 5 := mul_le_mul_of_nonneg_right this hz5
      _ = z ^ 6 / 64 := by ring
  linarith

private lemma coeffA3_abs_le {z : ℝ} (hz : 4 < z) : |coeffA3 z| ≤ 1 / (4 * z ^ 4) := by
  rw [coeffA3_eq (by linarith)]
  have hden : z ^ 6 / 64 ≤
      (z - 10 / 9) * (z - 3 / 2) * (z - 7 / 6) * (z - 13 / 9) * (z - 4 / 3) * (z - 23 / 18) :=
    prod6_ge hz (by linarith) (by linarith) (by linarith) (by linarith) (by linarith) (by linarith)
  have hden_pos : 0 < (z - 10 / 9) * (z - 3 / 2) * (z - 7 / 6) * (z - 13 / 9) * (z - 4 / 3) * (z - 23 / 18) :=
    lt_of_lt_of_le (by positivity) hden
  rw [abs_div, abs_of_pos hden_pos, div_le_div_iff₀ hden_pos (by positivity)]
  have hnum : |-5 / 26244 * (36 * z - 47)| ≤ 180 / 26244 * z := by
    rw [abs_of_neg (by linarith)]
    linarith
  have hz5 : 0 ≤ z ^ 5 := by positivity
  have h1 : |-5 / 26244 * (36 * z - 47)| * (4 * z ^ 4) ≤ 720 / 26244 * z ^ 5 := by
    calc |-5 / 26244 * (36 * z - 47)| * (4 * z ^ 4)
        ≤ (180 / 26244 * z) * (4 * z ^ 4) := mul_le_mul_of_nonneg_right hnum (by positivity)
      _ = 720 / 26244 * z ^ 5 := by ring
  have h2 : 720 / 26244 * z ^ 5 ≤ z ^ 6 / 64 := by
    have : (720 / 26244 : ℝ) ≤ z / 64 := by linarith
    calc 720 / 26244 * z ^ 5 ≤ (z / 64) * z ^ 5 := mul_le_mul_of_nonneg_right this hz5
      _ = z ^ 6 / 64 := by ring
  linarith

private lemma coeffA0_abs_le {z : ℝ} (hz : 4 < z) : |coeffA0 z| ≤ 1 / (4 * z ^ 4) := by
  rw [coeffA0_eq (by linarith)]
  have hden : z ^ 6 / 64 ≤
      (z - 3 / 2) * (z - 7 / 6) * (z - 13 / 9) * (z - 11 / 9) * (z - 25 / 18) * (z - 23 / 18) :=
    prod6_ge hz (by linarith) (by linarith) (by linarith) (by linarith) (by linarith) (by linarith)
  have hden_pos : 0 < (z - 3 / 2) * (z - 7 / 6) * (z - 13 / 9) * (z - 11 / 9) * (z - 25 / 18) * (z - 23 / 18) :=
    lt_of_lt_of_le (by positivity) hden
  rw [abs_div, abs_of_pos hden_pos, div_le_div_iff₀ hden_pos (by positivity)]
  have hnum : |5 / 2187 * (z - 4 / 3)| ≤ 5 / 2187 * z := by
    rw [abs_of_pos (by linarith)]
    linarith
  have hz5 : 0 ≤ z ^ 5 := by positivity
  have h1 : |5 / 2187 * (z - 4 / 3)| * (4 * z ^ 4) ≤ 20 / 2187 * z ^ 5 := by
    calc |5 / 2187 * (z - 4 / 3)| * (4 * z ^ 4)
        ≤ (5 / 2187 * z) * (4 * z ^ 4) := mul_le_mul_of_nonneg_right hnum (by positivity)
      _ = 20 / 2187 * z ^ 5 := by ring
  have h2 : 20 / 2187 * z ^ 5 ≤ z ^ 6 / 64 := by
    have : (20 / 2187 : ℝ) ≤ z / 64 := by linarith
    calc 20 / 2187 * z ^ 5 ≤ (z / 64) * z ^ 5 := mul_le_mul_of_nonneg_right this hz5
      _ = z ^ 6 / 64 := by ring
  linarith

private lemma omegaKernel_abs_le {z : ℝ} {J : ℕ} (hz : 4 < z) :
    |omegaKernel (z, J)| ≤ (1 / (2 * z)) * normalizationKernel (z, J) := by
  rw [omegaKernel_eq]
  set L0 := legendreResidue (z, J) normalizationTransfer
  have hL1 : |legendreResidue (z, J) (3 / 2)| ≤ L0 := by
    rw [abs_of_nonneg (legendreResidue_nonneg hz (by norm_num))]
    exact legendreResidue_mono hz (by norm_num) (by unfold normalizationTransfer; norm_num)
  have hL2 : |legendreResidue (z, J) (13 / 9)| ≤ L0 := by
    rw [abs_of_nonneg (legendreResidue_nonneg hz (by norm_num))]
    exact legendreResidue_mono hz (by norm_num) (by unfold normalizationTransfer; norm_num)
  have hL3 : |legendreResidue (z, J) (25 / 18)| ≤ L0 := by
    rw [abs_of_nonneg (legendreResidue_nonneg hz (by norm_num))]
    exact legendreResidue_mono hz (by norm_num) (by unfold normalizationTransfer; norm_num)
  have hL4 : |legendreResidue (z, J) (4 / 3)| ≤ L0 := by
    rw [abs_of_nonneg (legendreResidue_nonneg hz (by norm_num))]
    exact legendreResidue_mono hz (by norm_num) (by unfold normalizationTransfer; norm_num)
  have hL0_nn : 0 ≤ L0 := legendreResidue_nonneg hz (by unfold normalizationTransfer; norm_num)
  have hA1 := coeffA1_abs_le hz
  have hA2 := coeffA2_abs_le hz
  have hA3 := coeffA3_abs_le hz
  have hA0 := coeffA0_abs_le hz
  have htri : |coeffA1 z * legendreResidue (z, J) (3 / 2) +
      coeffA2 z * legendreResidue (z, J) (13 / 9) +
      coeffA3 z * legendreResidue (z, J) (25 / 18) +
      coeffA0 z * legendreResidue (z, J) (4 / 3)| ≤
      |coeffA1 z| * |legendreResidue (z, J) (3 / 2)| +
      |coeffA2 z| * |legendreResidue (z, J) (13 / 9)| +
      |coeffA3 z| * |legendreResidue (z, J) (25 / 18)| +
      |coeffA0 z| * |legendreResidue (z, J) (4 / 3)| := by
    have t1 := abs_add_le
      (coeffA1 z * legendreResidue (z, J) (3 / 2) + coeffA2 z * legendreResidue (z, J) (13 / 9) +
        coeffA3 z * legendreResidue (z, J) (25 / 18))
      (coeffA0 z * legendreResidue (z, J) (4 / 3))
    have t2 := abs_add_le
      (coeffA1 z * legendreResidue (z, J) (3 / 2) + coeffA2 z * legendreResidue (z, J) (13 / 9))
      (coeffA3 z * legendreResidue (z, J) (25 / 18))
    have t3 := abs_add_le
      (coeffA1 z * legendreResidue (z, J) (3 / 2))
      (coeffA2 z * legendreResidue (z, J) (13 / 9))
    simp only [abs_mul] at t1 t2 t3 ⊢
    linarith
  have h1 : |coeffA1 z| * |legendreResidue (z, J) (3 / 2)| ≤ (1 / (4 * z ^ 4)) * L0 :=
    mul_le_mul hA1 hL1 (abs_nonneg _) (by positivity)
  have h2 : |coeffA2 z| * |legendreResidue (z, J) (13 / 9)| ≤ (1 / (4 * z ^ 4)) * L0 :=
    mul_le_mul hA2 hL2 (abs_nonneg _) (by positivity)
  have h3 : |coeffA3 z| * |legendreResidue (z, J) (25 / 18)| ≤ (1 / (4 * z ^ 4)) * L0 :=
    mul_le_mul hA3 hL3 (abs_nonneg _) (by positivity)
  have h4 : |coeffA0 z| * |legendreResidue (z, J) (4 / 3)| ≤ (1 / (4 * z ^ 4)) * L0 :=
    mul_le_mul hA0 hL4 (abs_nonneg _) (by positivity)
  have hsum : |coeffA1 z * legendreResidue (z, J) (3 / 2) +
      coeffA2 z * legendreResidue (z, J) (13 / 9) +
      coeffA3 z * legendreResidue (z, J) (25 / 18) +
      coeffA0 z * legendreResidue (z, J) (4 / 3)| ≤ (1 / z ^ 4) * L0 := by
    calc _ ≤ (1 / (4 * z ^ 4)) * L0 + (1 / (4 * z ^ 4)) * L0 +
             (1 / (4 * z ^ 4)) * L0 + (1 / (4 * z ^ 4)) * L0 := by linarith
      _ = (1 / z ^ 4) * L0 := by ring
  have hden_le : (z - 2 + normalizationTransfer / 2) ^ 3 ≤ z ^ 3 := by
    apply pow_le_pow_left₀
    · unfold normalizationTransfer; linarith
    · unfold normalizationTransfer; linarith
  have hden_pos : 0 < (z - 2 + normalizationTransfer / 2) ^ 3 := by
    apply pow_pos; unfold normalizationTransfer; linarith
  have hcoeff_le : 1 / z ^ 4 ≤ (1 / (2 * z)) * (2 / (z - 2 + normalizationTransfer / 2) ^ 3) := by
    rw [show (1 / (2 * z)) * (2 / (z - 2 + normalizationTransfer / 2) ^ 3) =
        1 / (z * (z - 2 + normalizationTransfer / 2) ^ 3) by
      field_simp [show z ≠ 0 by linarith]]
    rw [div_le_div_iff₀ (by positivity) (by positivity)]
    have : z * (z - 2 + normalizationTransfer / 2) ^ 3 ≤ z * z ^ 3 :=
      mul_le_mul_of_nonneg_left hden_le (by linarith)
    nlinarith
  have hnorm_eq : (1 / (2 * z)) * normalizationKernel (z, J) =
      ((1 / (2 * z)) * (2 / (z - 2 + normalizationTransfer / 2) ^ 3)) * L0 := by
    unfold normalizationKernel
    dsimp [L0]
    ring
  rw [hnorm_eq]
  exact le_trans hsum (mul_le_mul_of_nonneg_right hcoeff_le hL0_nn)

private lemma omegaKernel_two_eq_zero {z : ℝ} (hz : 3 / 2 < z) (hz4 : z ≠ 4) :
    omegaKernel (z, 2) = 0 := by
  rw [omegaKernel_eq]
  rw [coeffA1_eq hz, coeffA2_eq hz, coeffA3_eq hz, coeffA0_eq hz]
  rw [legendreResidue_two, legendreResidue_two, legendreResidue_two, legendreResidue_two]
  obtain ⟨w, hw, rfl⟩ : ∃ w : ℝ, 0 < w ∧ z = w + 3 / 2 := ⟨z - 3 / 2, by linarith, by ring⟩
  have hw5 : w - 5 / 2 ≠ 0 := by
    intro h
    apply hz4
    linarith
  have hw2 : w * 2 - 5 ≠ 0 := by
    intro h
    apply hz4
    linarith
  have hw2' : -5 + w * 2 ≠ 0 := by
    intro h
    apply hz4
    linarith
  ring_nf
  field_simp
  ring

private lemma omegaKernel_four_eq {z : ℝ} (hz : 4 < z) :
    omegaKernel (z, 4) =
      (175 / 2125764) /
        ((z - 4) ^ 4 * (z - 4 / 3) * (z - 3 / 2) * (z - 13 / 9) * (z - 25 / 18)) := by
  rw [omegaKernel_eq]
  rw [coeffA1_eq (by linarith), coeffA2_eq (by linarith),
      coeffA3_eq (by linarith), coeffA0_eq (by linarith)]
  rw [legendreResidue_four, legendreResidue_four, legendreResidue_four, legendreResidue_four]
  obtain ⟨w, hw, rfl⟩ : ∃ w : ℝ, 0 < w ∧ z = w + 4 := ⟨z - 4, by linarith, by ring⟩
  ring_nf
  field_simp
  ring

private lemma omegaKernel_four_pos {z : ℝ} (hz : 4 < z) :
    0 < omegaKernel (z, 4) := by
  rw [omegaKernel_four_eq hz]
  have h1 : 0 < (z - 4) ^ 4 := by positivity
  have h2 : 0 < z - 4 / 3 := by linarith
  have h3 : 0 < z - 3 / 2 := by linarith
  have h4 : 0 < z - 13 / 9 := by linarith
  have h5 : 0 < z - 25 / 18 := by linarith
  positivity

end PC001975Proof

/-- For fixed low masses, the spin-four fraction falls at least as the inverse squared-mass gap. -/
theorem glueballSpinFourGapBound (tensor excitedTensor spinFour : ℝ)
    (hTransfer : normalizationTransfer < tensor) (hBoundState : tensor < 4)
    (hResonance : 4 < excitedTensor) (hOrder : excitedTensor < spinFour) :
    ∃ constant : ℕ, 0 < constant ∧
      ∀ gap : ℝ, spinFour < gap →
        ∀ spectrum : GlueballPoleData tensor excitedTensor spinFour gap,
          gap * (spectrum.weight (spinFour, 4) * normalizationKernel (spinFour, 4)) ≤
            (constant : ℝ) := by
  have hS4 : 4 < spinFour := lt_trans hResonance hOrder
  have hOmPos : 0 < PC001975Proof.omegaKernel (spinFour, 4) :=
    PC001975Proof.omegaKernel_four_pos hS4
  have hNormPos : 0 < normalizationKernel (spinFour, 4) :=
    PC001975Proof.normalizationKernel_pos_of_gt_four hS4
  let bound : ℝ := normalizationKernel (spinFour, 4) / (2 * PC001975Proof.omegaKernel (spinFour, 4))
  refine ⟨Nat.ceil bound + 1, Nat.succ_pos _, ?_⟩
  intro gap hGap spectrum
  have hGapPos : 0 < gap := by linarith
  have hC1 := (spectrum.crossing (19 / 18) (3 / 2) PC001975Proof.patch_pt1).mul_left (-2 : ℝ)
  have hC2 := (spectrum.crossing (7 / 6) (13 / 9) PC001975Proof.patch_pt2).mul_left (-10 : ℝ)
  have hC3 := (spectrum.crossing (10 / 9) (25 / 18) PC001975Proof.patch_pt3).mul_left (-5 : ℝ)
  have hOmegaSum : HasSum (fun pole => spectrum.weight pole * PC001975Proof.omegaKernel pole) 0 := by
    have hsum := (hC1.add hC2).add hC3
    convert hsum using 1
    · ext pole
      unfold PC001975Proof.omegaKernel
      ring
    · norm_num
  have hNormScaled :
      HasSum (fun pole => (1 / (2 * gap)) * (spectrum.weight pole * normalizationKernel pole))
        (1 / (2 * gap)) := by
    simpa using spectrum.normalization.mul_left (1 / (2 * gap))
  have hComb :
      HasSum (fun pole => spectrum.weight pole * PC001975Proof.omegaKernel pole +
        (1 / (2 * gap)) * (spectrum.weight pole * normalizationKernel pole))
        (1 / (2 * gap)) := by
    simpa using hOmegaSum.add hNormScaled
  have hNonneg : ∀ pole,
      0 ≤ spectrum.weight pole * PC001975Proof.omegaKernel pole +
        (1 / (2 * gap)) * (spectrum.weight pole * normalizationKernel pole) := by
    intro pole
    by_cases hw : spectrum.weight pole = 0
    · simp [hw]
    · have hperm := spectrum.support_condition pole hw
      have hw_nn : 0 ≤ spectrum.weight pole := spectrum.weight_nonneg pole
      rcases hperm with ⟨_, _, hcase⟩
      rcases hcase with ⟨hJ2, hmass⟩ | hS4pole | hgeGap
      · have hpole : pole = (pole.1, 2) := Prod.ext rfl hJ2
        rw [hpole]
        rcases hmass with hEq | hEq | hEq
        · rw [hEq]
          have hOm0 : PC001975Proof.omegaKernel (tensor, 2) = 0 :=
            PC001975Proof.omegaKernel_two_eq_zero
              (by unfold normalizationTransfer at hTransfer; linarith) (ne_of_lt hBoundState)
          have hNpos : 0 < normalizationKernel (tensor, 2) :=
            PC001975Proof.normalizationKernel_pos_tensor hTransfer hBoundState
          rw [hOm0]
          have : 0 ≤ (1 / (2 * gap)) * (spectrum.weight (tensor, 2) * normalizationKernel (tensor, 2)) :=
            mul_nonneg (by positivity) (mul_nonneg (spectrum.weight_nonneg _) (le_of_lt hNpos))
          linarith
        · rw [hEq]
          have hOm0 : PC001975Proof.omegaKernel (excitedTensor, 2) = 0 :=
            PC001975Proof.omegaKernel_two_eq_zero (by linarith) (ne_of_gt hResonance)
          have hNpos : 0 < normalizationKernel (excitedTensor, 2) :=
            PC001975Proof.normalizationKernel_pos_of_gt_four hResonance
          rw [hOm0]
          have : 0 ≤ (1 / (2 * gap)) * (spectrum.weight (excitedTensor, 2) * normalizationKernel (excitedTensor, 2)) :=
            mul_nonneg (by positivity) (mul_nonneg (spectrum.weight_nonneg _) (le_of_lt hNpos))
          linarith
        · rw [hEq]
          have hOm0 : PC001975Proof.omegaKernel (spinFour, 2) = 0 :=
            PC001975Proof.omegaKernel_two_eq_zero (by linarith) (ne_of_gt hS4)
          have hNpos : 0 < normalizationKernel (spinFour, 2) :=
            PC001975Proof.normalizationKernel_pos_of_gt_four hS4
          rw [hOm0]
          have : 0 ≤ (1 / (2 * gap)) * (spectrum.weight (spinFour, 2) * normalizationKernel (spinFour, 2)) :=
            mul_nonneg (by positivity) (mul_nonneg (spectrum.weight_nonneg _) (le_of_lt hNpos))
          linarith
      · rw [hS4pole]
        exact add_nonneg
          (mul_nonneg (spectrum.weight_nonneg _) (le_of_lt hOmPos))
          (mul_nonneg (by positivity) (mul_nonneg (spectrum.weight_nonneg _) (le_of_lt hNormPos)))
      · have hz4 : 4 < pole.1 := by linarith
        have hAbs : |PC001975Proof.omegaKernel pole| ≤
            (1 / (2 * pole.1)) * normalizationKernel pole := by
          simpa using PC001975Proof.omegaKernel_abs_le (z := pole.1) (J := pole.2) hz4
        have hNpos : 0 < normalizationKernel pole := by
          simpa using PC001975Proof.normalizationKernel_pos_of_gt_four (z := pole.1) (J := pole.2) hz4
        have hdiv : 1 / (2 * pole.1) ≤ 1 / (2 * gap) :=
          one_div_le_one_div_of_le (by positivity) (by linarith)
        have hneg : -(PC001975Proof.omegaKernel pole) ≤ (1 / (2 * gap)) * normalizationKernel pole := by
          have h1 : -(PC001975Proof.omegaKernel pole) ≤ |PC001975Proof.omegaKernel pole| :=
            neg_le_abs _
          have h2 : (1 / (2 * pole.1)) * normalizationKernel pole ≤
              (1 / (2 * gap)) * normalizationKernel pole :=
            mul_le_mul_of_nonneg_right hdiv (le_of_lt hNpos)
          linarith
        have hsum_nn : 0 ≤ PC001975Proof.omegaKernel pole + (1 / (2 * gap)) * normalizationKernel pole := by
          linarith
        have hmul := mul_nonneg hw_nn hsum_nn
        linarith
  have hSingle := le_hasSum hComb (spinFour, 4) (fun p _ => hNonneg p)
  have hS4_norm_nn : 0 ≤ (1 / (2 * gap)) * (spectrum.weight (spinFour, 4) * normalizationKernel (spinFour, 4)) :=
    mul_nonneg (by positivity) (mul_nonneg (spectrum.weight_nonneg _) (le_of_lt hNormPos))
  have hMain : spectrum.weight (spinFour, 4) * PC001975Proof.omegaKernel (spinFour, 4) ≤ 1 / (2 * gap) := by
    linarith
  have hStep : gap * (spectrum.weight (spinFour, 4) * normalizationKernel (spinFour, 4)) ≤ bound := by
    dsimp [bound]
    have hmul : (gap * normalizationKernel (spinFour, 4)) *
        (spectrum.weight (spinFour, 4) * PC001975Proof.omegaKernel (spinFour, 4)) ≤
        (gap * normalizationKernel (spinFour, 4)) * (1 / (2 * gap)) :=
      mul_le_mul_of_nonneg_left hMain (by positivity)
    have h2 : gap * (spectrum.weight (spinFour, 4) * normalizationKernel (spinFour, 4)) *
        PC001975Proof.omegaKernel (spinFour, 4) ≤
        normalizationKernel (spinFour, 4) / 2 := by
      have hEq1 : (gap * normalizationKernel (spinFour, 4)) *
          (spectrum.weight (spinFour, 4) * PC001975Proof.omegaKernel (spinFour, 4)) =
          gap * (spectrum.weight (spinFour, 4) * normalizationKernel (spinFour, 4)) *
            PC001975Proof.omegaKernel (spinFour, 4) := by ring
      have hEq2 : (gap * normalizationKernel (spinFour, 4)) * (1 / (2 * gap)) =
          normalizationKernel (spinFour, 4) / 2 := by
        field_simp [ne_of_gt hGapPos]
      linarith
    rw [le_div_iff₀ (by positivity)]
    linarith
  have hCeil : bound ≤ (Nat.ceil bound : ℝ) := Nat.le_ceil bound
  have hCast : ((Nat.ceil bound + 1 : ℕ) : ℝ) = (Nat.ceil bound : ℝ) + 1 := by push_cast; ring
  linarith
