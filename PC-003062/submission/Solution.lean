import Mathlib

open scoped BigOperators Classical Matrix.Norms.L2Operator

noncomputable section

namespace PXP

abbrev Site (L : ℕ) := Fin L
abbrev Configuration (L : ℕ) := Site L → Bool

def next {L : ℕ} (j : Site L) : Site L :=
  ⟨(j.val + 1) % L, Nat.mod_lt _ (Nat.zero_lt_of_lt j.isLt)⟩

def previous {L : ℕ} (j : Site L) : Site L :=
  ⟨(j.val + L - 1) % L, Nat.mod_lt _ (Nat.zero_lt_of_lt j.isLt)⟩

def Blockaded {L : ℕ} (x : Configuration L) : Prop :=
  ∀ j, ¬ (x j = true ∧ x (next j) = true)

abbrev BlockadedConfiguration (L : ℕ) := {x : Configuration L // Blockaded x}
abbrev BlockadedMatrix (L : ℕ) := Matrix (BlockadedConfiguration L) (BlockadedConfiguration L) ℂ

/-- Rows index the output configuration and columns the input configuration. -/
def hPXP (L : ℕ) : BlockadedMatrix L := fun x y =>
  ∑ j : Site L,
    if y.val (previous j) = false ∧ y.val (next j) = false ∧ x.val j ≠ y.val j ∧
        (∀ k, k ≠ j → x.val k = y.val k) then 1 else 0

abbrev LocalConfiguration {L : ℕ} (B : Finset (Site L)) := (↥B) → Bool

abbrev Interaction (L : ℕ) :=
  (B : Finset (Site L)) → Matrix (LocalConfiguration B) (LocalConfiguration B) ℂ

def ringDistance {L : ℕ} (i j : Site L) : ℕ :=
  min (Nat.dist i.val j.val) (L - Nat.dist i.val j.val)

def HasDiameterAtMost {L : ℕ} (B : Finset (Site L)) (r : ℕ) : Prop :=
  ∀ i ∈ B, ∀ j ∈ B, ringDistance i j ≤ r

/-- Extend a local term by the identity on all other sites. -/
def onChain {L : ℕ} {B : Finset (Site L)}
    (term : Matrix (LocalConfiguration B) (LocalConfiguration B) ℂ) :
    Matrix (Configuration L) (Configuration L) ℂ := fun x y =>
  if ∀ j, j ∉ B → x j = y j then term (fun i => x i) (fun i => y i) else 0

def deformation {L : ℕ} (terms : Interaction L) : Matrix (Configuration L) (Configuration L) ℂ :=
  ∑ B : Finset (Site L), onChain (terms B)

def PreservesBlockade {L : ℕ} (A : Matrix (Configuration L) (Configuration L) ℂ) : Prop :=
  ∀ (x : Configuration L) (y : BlockadedConfiguration L), ¬ Blockaded x → A x y.val = 0

def IsAdmissible {L : ℕ} (r : ℕ) (terms : Interaction L) : Prop :=
  (∀ B, (terms B).IsHermitian) ∧
  (∀ B, (B = ∅ ∨ ¬ HasDiameterAtMost B r) → terms B = 0) ∧
  PreservesBlockade (deformation terms)

def parent {L : ℕ} (terms : Interaction L) : BlockadedMatrix L :=
  hPXP L + (deformation terms).submatrix
    (fun x : BlockadedConfiguration L => x.val) (fun y : BlockadedConfiguration L => y.val)

/-- The norm on each support is the operator norm induced by the Euclidean vector norm. -/
def interactionNorm {L : ℕ} (terms : Interaction L) : ℝ :=
  ⨆ j : Site L, ∑ B ∈ (Finset.univ : Finset (Finset (Site L))).filter (fun B => j ∈ B), ‖terms B‖

def neel (L : ℕ) (parity : Fin 2) : BlockadedConfiguration L → ℂ := fun x =>
  if ∀ j : Site L, x.val j = decide (j.val % 2 = parity.val) then 1 else 0

def cyclicSubspace {L : ℕ} (H : BlockadedMatrix L) (v : BlockadedConfiguration L → ℂ) :
    Submodule ℂ (BlockadedConfiguration L → ℂ) :=
  Submodule.span ℂ (Set.range fun k : ℕ => (H ^ k).mulVec v)

def HasExactNeelTower {L : ℕ} (H : BlockadedMatrix L) (minGap : ℝ) : Prop :=
  ∃ (baseEnergy gap : ℝ) (states : Fin (L + 1) → BlockadedConfiguration L → ℂ),
    0 < gap ∧ minGap ≤ gap ∧
    (∀ k, states k ≠ 0 ∧
      H.mulVec (states k) = Complex.ofReal (baseEnergy + (k.val : ℝ) * gap) • states k) ∧
    Submodule.span ℂ (Set.range states) = cyclicSubspace H (neel L 0) ∧
    neel L 1 ∈ cyclicSubspace H (neel L 0)

end PXP


attribute [local instance 10000] IsBoundedSMul.continuousSMul

open scoped BigOperators Classical Matrix.Norms.L2Operator

noncomputable section

namespace PXP

variable {L : ℕ}

private theorem next_value (j : Site L) :
    (next j).val = if j.val + 1 = L then 0 else j.val + 1 := by
  by_cases h : j.val + 1 = L
  · simp [next, h]
  · simp [next, h, Nat.mod_eq_of_lt (show j.val + 1 < L by omega)]

private theorem previous_value (j : Site L) :
    (previous j).val = if j.val = 0 then L - 1 else j.val - 1 := by
  have hp := j.isLt
  by_cases h : j.val = 0
  · simp [previous, h, Nat.mod_eq_of_lt (show L - 1 < L by omega)]
  · simp only [previous, h, ite_false]
    rw [show j.val + L - 1 = (j.val - 1) + L by omega,
      Nat.add_mod_right, Nat.mod_eq_of_lt (by omega)]

theorem previous_next_site (j : Site L) : previous (next j) = j := by
  apply Fin.ext
  have hp := j.isLt
  by_cases h : j.val + 1 = L
  · have he : (next j).val = 0 := by simp [next_value, h]
    simpa [previous_value, he] using (show L - 1 = j.val by omega)
  · have he : (next j).val = j.val + 1 := by simp [next_value, h]
    simp [previous_value, he]

theorem next_previous_site (j : Site L) : next (previous j) = j := by
  apply Fin.ext
  rw [next_value, previous_value]
  have hp := j.isLt
  split_ifs <;> omega

theorem next_ne_self (hL : 2 ≤ L) (j : Site L) : next j ≠ j := by
  intro h
  have he := congrArg Fin.val h
  rw [next_value] at he
  split_ifs at he <;> omega

theorem previous_ne_self (hL : 2 ≤ L) (j : Site L) : previous j ≠ j := by
  intro h
  have he : next (previous j) = next j := congrArg next h
  rw [next_previous_site] at he
  exact next_ne_self hL j he.symm

def canFlip (x : Configuration L) (j : Site L) : Prop :=
  x (previous j) = false ∧ x (next j) = false

def flipAt (x : Configuration L) (j : Site L) : Configuration L :=
  Function.update x j (!x j)

@[simp] theorem flipAt_same (x : Configuration L) (j : Site L) : flipAt x j j = !x j := by
  simp [flipAt]

theorem flipAt_other (x : Configuration L) {j k : Site L} (hk : k ≠ j) :
    flipAt x j k = x k := by
  simp [flipAt, hk]

theorem flipAt_ne (x : Configuration L) (j : Site L) : flipAt x j j ≠ x j := by
  rw [flipAt_same]
  cases x j <;> decide

theorem eq_flipAt_of_difference {x y : Configuration L} {j : Site L}
    (hne : y j ≠ x j) (other : ∀ k, k ≠ j → x k = y k) : y = flipAt x j := by
  funext k
  by_cases hk : k = j
  · subst k
    rw [flipAt_same]
    cases hx : x j <;> cases hy : y j <;> simp_all
  · rw [flipAt_other x hk, other k hk]

theorem flipAt_blockaded (hL : 2 ≤ L) {x : Configuration L} (hx : Blockaded x)
    {j : Site L} (hj : canFlip x j) : Blockaded (flipAt x j) := by
  intro k hk
  by_cases h : k = j
  · subst k
    rw [flipAt_other x (next_ne_self hL j), hj.2] at hk
    simp at hk
  · by_cases h' : next k = j
    · have he : k = previous j := by rw [← h', previous_next_site]
      rw [flipAt_other x h, he, hj.1] at hk
      simp at hk
    · exact hx k (by simpa only [flipAt_other x h, flipAt_other x h'] using hk)

theorem canFlip_congr (hL : 2 ≤ L) {x y : Configuration L} {j : Site L}
    (other : ∀ k, k ≠ j → x k = y k) : canFlip x j ↔ canFlip y j := by
  unfold canFlip
  rw [other _ (previous_ne_self hL j), other _ (next_ne_self hL j)]

@[simp] theorem flipAt_flipAt (x : Configuration L) (j : Site L) :
    flipAt (flipAt x j) j = x := by
  funext k
  by_cases h : k = j
  · subst k
    simp
  · simp [flipAt_other _ h]

theorem canFlip_flipAt (hL : 2 ≤ L) (x : Configuration L) (j : Site L) :
    canFlip (flipAt x j) j ↔ canFlip x j :=
  canFlip_congr hL (fun _ hk => flipAt_other _ hk)

theorem hPXP_from_flipping_row (hL : 2 ≤ L) (x y : BlockadedConfiguration L) :
    hPXP L x y = ∑ j : Site L, if canFlip x.val j ∧ y.val = flipAt x.val j then 1 else 0 := by
  unfold hPXP
  apply Finset.sum_congr rfl
  intro j _
  split_ifs with h hc hc
  · rfl
  · exfalso
    exact hc ⟨(canFlip_congr hL h.2.2.2).mpr ⟨h.1, h.2.1⟩,
      eq_flipAt_of_difference h.2.2.1.symm h.2.2.2⟩
  · exfalso
    have ho : ∀ k, k ≠ j → x.val k = y.val k := by
      intro k hk
      rw [hc.2, flipAt_other x.val hk]
    have hf := (canFlip_congr hL ho).mp hc.1
    have hn : x.val j ≠ y.val j := by
      rw [hc.2]
      exact (flipAt_ne x.val j).symm
    exact h ⟨hf.1, hf.2, hn, ho⟩
  · rfl

theorem hPXP_isHermitian (hL : 2 ≤ L) : (hPXP L).IsHermitian := by
  ext x y
  have hxy (j : Site L) :
      (canFlip y.val j ∧ x.val = flipAt y.val j) ↔
        (canFlip x.val j ∧ y.val = flipAt x.val j) := by
    constructor <;> rintro ⟨hcan, hflip⟩
    · rw [hflip]
      exact ⟨(canFlip_flipAt hL y.val j).mpr hcan, (flipAt_flipAt y.val j).symm⟩
    · rw [hflip]
      exact ⟨(canFlip_flipAt hL x.val j).mpr hcan, (flipAt_flipAt x.val j).symm⟩
  rw [Matrix.conjTranspose_apply, hPXP_from_flipping_row hL y x,
    hPXP_from_flipping_row hL x y, star_sum]
  apply Finset.sum_congr rfl
  intro j _
  simp only [hxy]
  split <;> simp

end PXP


open scoped BigOperators Classical Matrix.Norms.L2Operator
open Matrix

noncomputable section

namespace PXP

private theorem norm_identity_le {I : Type*} [Fintype I] :
    ‖(1 : Matrix I I ℂ)‖ ≤ 1 := by
  rw [← Matrix.l2_opNorm_toEuclideanCLM, map_one]
  exact ContinuousLinearMap.norm_id_le

theorem norm_compress_le {I J : Type*} [Fintype I] [Fintype J]
    (e : I ↪ J) (A : Matrix J J ℂ) : ‖A.submatrix e e‖ ≤ ‖A‖ := by
  classical
  let P : Matrix I J ℂ := fun i j => if e i = j then 1 else 0
  have hPadj (i : I) (j : J) : Pᴴ j i = if e i = j then 1 else 0 := by
    rw [Matrix.conjTranspose_apply]
    change star (if e i = j then (1 : ℂ) else 0) = _
    split <;> simp
  have hPP : P * Pᴴ = 1 := by
    ext i j
    rw [Matrix.mul_apply, Matrix.one_apply]
    simp_rw [hPadj]
    simp [P, e.injective.eq_iff, eq_comm]
  have hP : ‖P‖ ≤ 1 := by
    have h := Matrix.l2_opNorm_conjTranspose_mul_self Pᴴ
    rw [Matrix.conjTranspose_conjTranspose, hPP, Matrix.l2_opNorm_conjTranspose] at h
    have hb := norm_identity_le (I := I)
    nlinarith [norm_nonneg P]
  have hR : ‖Pᴴ‖ ≤ 1 := by simpa only [Matrix.l2_opNorm_conjTranspose] using hP
  have hPA (i : I) (j : J) : (P * A) i j = A (e i) j := by
    rw [Matrix.mul_apply]
    simp [P, ite_mul]
  have hEq : A.submatrix e e = (P * A) * Pᴴ := by
    ext i j
    rw [Matrix.submatrix_apply, Matrix.mul_apply]
    simp_rw [hPA, hPadj]
    simp [mul_ite]
  rw [hEq]
  calc
    _ ≤ ‖P * A‖ * ‖Pᴴ‖ := Matrix.l2_opNorm_mul _ _
    _ ≤ ‖P * A‖ := mul_le_of_le_one_right (norm_nonneg _) hR
    _ ≤ ‖P‖ * ‖A‖ := Matrix.l2_opNorm_mul _ _
    _ ≤ ‖A‖ := mul_le_of_le_one_left (norm_nonneg _) hP

private def copies {I J : Type*} (A : Matrix I I ℂ) :
    Matrix (I × J) (I × J) ℂ := fun x y => if x.2 = y.2 then A x.1 y.1 else 0

private theorem norm_copies_le {I J : Type*} [Fintype I] [Fintype J] (A : Matrix I I ℂ) :
    ‖(copies A : Matrix (I × J) (I × J) ℂ)‖ ≤ ‖A‖ := by
  classical
  rw [← Matrix.l2_opNorm_toEuclideanCLM]
  apply ContinuousLinearMap.opNorm_le_bound _ (norm_nonneg _)
  intro v
  let coordinates (j : J) : EuclideanSpace ℂ I := WithLp.toLp 2 fun i => v (i, j)
  have hentry (i : I) (j : J) :
      (copies A *ᵥ WithLp.ofLp v) (i, j) = (A *ᵥ WithLp.ofLp (coordinates j)) i := by
    simp [copies, Matrix.mulVec, dotProduct, Fintype.sum_prod_type, coordinates, ite_mul]
  have hn (j : J) :
      ∑ i, ‖(copies A *ᵥ WithLp.ofLp v) (i, j)‖ ^ 2 ≤
        ‖A‖ ^ 2 * ∑ i, ‖v (i, j)‖ ^ 2 := by
    have h := Matrix.l2_opNorm_mulVec A (coordinates j)
    have hsq := pow_le_pow_left₀ (norm_nonneg _) h 2
    change ‖WithLp.toLp 2 (A *ᵥ WithLp.ofLp (coordinates j))‖ ^ 2 ≤ _ at hsq
    simpa only [mul_pow, EuclideanSpace.norm_sq_eq, WithLp.ofLp_toLp, coordinates, hentry]
      using! hsq
  have hs : ‖Matrix.toEuclideanCLM (n := I × J) (𝕜 := ℂ) (copies A) v‖ ^ 2 ≤
      (‖A‖ * ‖v‖) ^ 2 := by
    change ‖WithLp.toLp 2 (copies A *ᵥ WithLp.ofLp v)‖ ^ 2 ≤ _
    simp only [mul_pow, EuclideanSpace.norm_sq_eq, Fintype.sum_prod_type]
    rw [Finset.sum_comm]
    calc
      _ ≤ ∑ j, ‖A‖ ^ 2 * ∑ i, ‖v (i, j)‖ ^ 2 := Finset.sum_le_sum fun j _ => hn j
      _ = _ := by rw [← Finset.mul_sum, Finset.sum_comm]
  exact le_of_pow_le_pow_left₀ two_ne_zero (mul_nonneg (norm_nonneg _) (norm_nonneg _)) hs

private def splitConfig {L : ℕ} (B : Finset (Site L)) :
    Configuration L ↪ LocalConfiguration B × ({j : Site L // j ∉ B} → Bool) where
  toFun x := (fun j => x j.val, fun j => x j.val)
  inj' x y h := by
    funext j
    by_cases hj : j ∈ B
    · exact congrFun (congrArg Prod.fst h) ⟨j, hj⟩
    · exact congrFun (congrArg Prod.snd h) ⟨j, hj⟩

theorem norm_onChain_le {L : ℕ} {B : Finset (Site L)}
    (T : Matrix (LocalConfiguration B) (LocalConfiguration B) ℂ) :
    ‖onChain T‖ ≤ ‖T‖ := by
  classical
  let e := splitConfig B
  have heq : onChain T = (copies T).submatrix e e := by
    ext x y
    have h : (∀ j ∉ B, x j = y j) ↔ (e x).2 = (e y).2 := by
      constructor
      · intro he
        funext j
        exact he j.val j.property
      · intro he j hj
        exact congrFun he ⟨j, hj⟩
    simp only [onChain, Matrix.submatrix_apply, copies, h]
    split_ifs <;> rfl
  rw [heq]
  exact (norm_compress_le e _).trans (norm_copies_le T)

theorem sum_local_norms_le {L : ℕ} (terms : Interaction L) (empty : terms ∅ = 0) :
    ∑ B, ‖terms B‖ ≤ (L : ℝ) * interactionNorm terms := by
  classical
  let atSite (i : Site L) := ∑ B : Finset (Site L), if i ∈ B then ‖terms B‖ else 0
  have heq : interactionNorm terms = ⨆ i, atSite i := by
    simp [interactionNorm, atSite, Finset.sum_filter]
  have hsite (i : Site L) : atSite i ≤ interactionNorm terms := by
    rw [heq]
    exact le_ciSup (Finite.bddAbove_range atSite) i
  calc
    _ ≤ ∑ B : Finset (Site L), ∑ i : Site L, if i ∈ B then ‖terms B‖ else 0 := by
      apply Finset.sum_le_sum
      intro B _
      by_cases hB : B = ∅
      · subst B
        simp [empty]
      · obtain ⟨i, hi⟩ := Finset.nonempty_iff_ne_empty.mpr hB
        have h := Finset.single_le_sum
          (f := fun j : Site L => if j ∈ B then ‖terms B‖ else 0)
          (fun j _ => by split <;> positivity) (Finset.mem_univ i)
        simpa [hi] using h
    _ = ∑ i, atSite i := Finset.sum_comm
    _ ≤ ∑ i : Site L, interactionNorm terms := Finset.sum_le_sum fun i _ => hsite i
    _ = _ := by simp [nsmul_eq_mul]

theorem deformation_norm_le {L : ℕ} (terms : Interaction L) (empty : terms ∅ = 0) :
    ‖deformation terms‖ ≤ (L : ℝ) * interactionNorm terms := calc
  _ ≤ ∑ B, ‖onChain (terms B)‖ := norm_sum_le _ _
  _ ≤ ∑ B, ‖terms B‖ := Finset.sum_le_sum fun B _ => norm_onChain_le (terms B)
  _ ≤ _ := sum_local_norms_le terms empty

theorem sum_overlapping_local_norms_le {L : ℕ} (terms : Interaction L) (S : Finset (Site L)) :
    ∑ B ∈ (Finset.univ : Finset (Finset (Site L))).filter (fun B => ¬ Disjoint B S), ‖terms B‖ ≤
      (S.card : ℝ) * interactionNorm terms := by
  let atSite (i : Site L) := ∑ B : Finset (Site L), if i ∈ B then ‖terms B‖ else 0
  have hsite (i : Site L) : atSite i ≤ interactionNorm terms := by
    rw [show interactionNorm terms = ⨆ j, atSite j from by
      simp [interactionNorm, atSite, Finset.sum_filter]]
    exact le_ciSup (Finite.bddAbove_range atSite) i
  rw [Finset.sum_filter]
  calc
    _ ≤ ∑ B : Finset (Site L), ∑ i ∈ S, if i ∈ B then ‖terms B‖ else 0 := by
      apply Finset.sum_le_sum
      intro B _
      by_cases hB : Disjoint B S
      · rw [ite_eq_right (not_not_intro hB)]
        exact Finset.sum_nonneg fun i _ => by split <;> positivity
      · rw [ite_eq_left hB]
        obtain ⟨i, hiB, hiS⟩ := Finset.not_disjoint_iff.mp hB
        have hi := Finset.single_le_sum
          (f := fun j : Site L => if j ∈ B then ‖terms B‖ else 0)
          (fun j _ => by split <;> positivity) hiS
        simpa only [ite_eq_left hiB] using hi
    _ = ∑ i ∈ S, atSite i := Finset.sum_comm
    _ ≤ ∑ _i ∈ S, interactionNorm terms := Finset.sum_le_sum fun i _ => hsite i
    _ = _ := by simp [nsmul_eq_mul]

end PXP


open scoped Nat

namespace PXPRevival

theorem eigenvalue_bound_of_weighted_rows {ι : Type*} [Fintype ι]
    (M : Matrix ι ι ℂ) (w : ι → ℝ) (hw : ∀ i, 0 < w i) (bound : ℝ)
    (row_bound : ∀ i, ∑ j, ‖M i j‖ * w j ≤ bound * w i)
    (v : ι → ℂ) (v_ne : v ≠ 0) (energy : ℂ)
    (eigen : M.mulVec v = energy • v) :
    ‖energy‖ ≤ bound := by
  classical
  obtain ⟨j, hj⟩ : ∃ j, v j ≠ 0 := by
    by_contra! hz
    exact v_ne (funext hz)
  obtain ⟨i, -, hi⟩ := Finset.exists_max_image (Finset.univ : Finset ι)
    (fun k => ‖v k‖ / w k) ⟨j, Finset.mem_univ j⟩
  let scale := ‖v i‖ / w i
  have hscale : 0 < scale :=
    (div_pos (norm_pos_iff.mpr hj) (hw j)).trans_le (hi j (Finset.mem_univ j))
  have hcoords (k : ι) : ‖v k‖ ≤ scale * w k :=
    (div_le_iff₀ (hw k)).mp (hi k (Finset.mem_univ k))
  have hcoord : scale * w i = ‖v i‖ := div_mul_cancel₀ _ (hw i).ne'
  have hrow : ∑ k, M i k * v k = energy * v i := by
    simpa [Matrix.mulVec, dotProduct] using congrFun eigen i
  have hestimate : ‖energy‖ * ‖v i‖ ≤ bound * ‖v i‖ := calc
    ‖energy‖ * ‖v i‖ = ‖∑ k, M i k * v k‖ := by rw [hrow, norm_mul]
    _ ≤ ∑ k, ‖M i k‖ * ‖v k‖ := by
      simpa only [norm_mul] using
        (norm_sum_le (Finset.univ : Finset ι) (fun k => M i k * v k))
    _ ≤ ∑ k, ‖M i k‖ * (scale * w k) :=
      Finset.sum_le_sum fun k _ => mul_le_mul_of_nonneg_left (hcoords k) (norm_nonneg _)
    _ = scale * ∑ k, ‖M i k‖ * w k := by
      rw [Finset.mul_sum]
      exact Finset.sum_congr rfl fun k _ => by ring
    _ ≤ scale * (bound * w i) := mul_le_mul_of_nonneg_left (row_bound i) hscale.le
    _ = bound * ‖v i‖ := by rw [← hcoord]; ring
  exact le_of_mul_le_mul_right hestimate (by rw [← hcoord]; exact mul_pos hscale (hw i))

end PXPRevival


open scoped InnerProductSpace Nat

namespace PXPRevival

section Revival

variable {E : Type*} [NormedAddCommGroup E] [NormedSpace ℂ E] [CompleteSpace E]

theorem exp_apply_of_eigenvector (A : E →L[ℂ] E) (v : E) (z : ℂ)
    (eigen : A v = z • v) :
    NormedSpace.exp A v = Complex.exp z • v := by
  have hpow (n : ℕ) : (A ^ n) v = z ^ n • v := by
    induction n with
    | zero => simp
    | succ n ih =>
      rw [pow_succ', pow_succ']
      change A ((A ^ n) v) = (z * z ^ n) • v
      rw [ih, map_smul, eigen, smul_smul, mul_comm]
  let eval := ContinuousLinearMap.apply ℂ E v
  let scale := (1 : ℂ →L[ℂ] ℂ).smulRight v
  have ha := (NormedSpace.exp_series_hasSum_exp' (𝕂 := ℂ) A).mapL eval
  have hz := (NormedSpace.exp_series_hasSum_exp' (𝕂 := ℂ) z).mapL scale
  have terms : (fun n : ℕ => eval ((↑n ! : ℂ)⁻¹ • A ^ n)) =
      fun n : ℕ => scale ((↑n ! : ℂ)⁻¹ • z ^ n) := by
    funext n
    simp [eval, scale, hpow, smul_smul, smul_eq_mul]
  rw [terms] at ha
  rw [Complex.exp_eq_exp_ℂ]
  exact HasSum.unique ha hz

theorem exp_affine_spacing_phase (base gap : ℝ) (hgap : gap ≠ 0) (k : ℕ) :
    Complex.exp (-Complex.I * ((2 * Real.pi / gap : ℝ) : ℂ) *
      ((base + (k : ℝ) * gap : ℝ) : ℂ)) =
    Complex.exp (-Complex.I * ((2 * Real.pi / gap : ℝ) : ℂ) * (base : ℂ)) := by
  have hphase : Complex.exp (-(k * (2 * Real.pi * Complex.I))) = 1 := by
    rw [Complex.exp_neg, Complex.exp_nat_mul_two_pi_mul_I, inv_one]
  have hgapC : (gap : ℂ) ≠ 0 := by exact_mod_cast hgap
  rw [show -Complex.I * ((2 * Real.pi / gap : ℝ) : ℂ) *
        ((base + (k : ℝ) * gap : ℝ) : ℂ) =
      -Complex.I * ((2 * Real.pi / gap : ℝ) : ℂ) * (base : ℂ) -
        (k * (2 * Real.pi * Complex.I)) by push_cast; field_simp; ring,
      sub_eq_add_neg, Complex.exp_add, hphase, mul_one]

theorem exact_revival_of_eigenspan (A : E →L[ℂ] E) (base gap : ℝ) (hgap : gap ≠ 0)
    {m : ℕ} (states : Fin m → E)
    (haveEnergy : ∀ k, A (states k) = ((base + (k.val : ℝ) * gap : ℝ) : ℂ) • states k)
    (x : E) (inSpan : x ∈ Submodule.span ℂ (Set.range states)) :
    (NormedSpace.exp ((-Complex.I * ((2 * Real.pi / gap : ℝ) : ℂ)) • A)) x =
      Complex.exp (-Complex.I * ((2 * Real.pi / gap : ℝ) : ℂ) * (base : ℂ)) • x := by
  let scalar := -Complex.I * ((2 * Real.pi / gap : ℝ) : ℂ)
  let U := NormedSpace.exp (scalar • A)
  let phase := Complex.exp (scalar * (base : ℂ))
  change U x = phase • x
  refine Submodule.span_induction ?_ ?_ ?_ ?_ inSpan
  · rintro _ ⟨k, rfl⟩
    have he : (scalar • A) (states k) =
        (scalar * ((base + (k.val : ℝ) * gap : ℝ) : ℂ)) • states k := by
      simp [haveEnergy, smul_smul]
    rw [show U (states k) = _ from exp_apply_of_eigenvector _ _ _ he]
    exact congrArg (fun z : ℂ => z • states k) (exp_affine_spacing_phase base gap hgap k.val)
  · simp
  · intro a b ha hb ihA ihB
    simp [map_add, smul_add, ihA, ihB]
  · intro a y hy ih
    rw [map_smul, ih, smul_comm]

end Revival

section NormBounds

variable {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℂ E] [CompleteSpace E]

omit [CompleteSpace E] in
private theorem norm_sq_sum_of_orthogonal {J : Type*} (w : J → E)
    (h : Pairwise fun i j => ⟪w i, w j⟫_ℂ = 0) (s : Finset J) :
    ‖∑ j ∈ s, w j‖ ^ 2 = ∑ j ∈ s, ‖w j‖ ^ 2 := by
  classical
  induction s using Finset.induction_on with
  | empty => simp
  | insert j s hj ih =>
    have ho : ⟪w j, ∑ i ∈ s, w i⟫_ℂ = 0 := by
      rw [inner_sum]
      exact Finset.sum_eq_zero fun i hi => h (fun e => hj (e.symm ▸ hi))
    rw [Finset.sum_insert hj, Finset.sum_insert hj]
    simpa only [← pow_two, ih] using
      norm_add_sq_eq_norm_sq_add_norm_sq_of_inner_eq_zero _ _ ho

theorem exp_norm_of_real_eigenspan {J : Type*} [Fintype J]
    (A : E →L[ℂ] E) (v : J → E) (energy : J → ℝ) (hSym : A.toLinearMap.IsSymmetric)
    (hInj : Function.Injective energy) (hEigen : ∀ j, A (v j) = (energy j : ℂ) • v j)
    (w : E) (hw : w ∈ Submodule.span ℂ (Set.range v)) (t upper : ℝ)
    (hUpper : ∀ j, t * energy j ≤ upper) :
    ‖NormedSpace.exp ((t : ℂ) • A) w‖ ≤ Real.exp upper * ‖w‖ := by
  classical
  have hOrth : Pairwise fun i j => ⟪v i, v j⟫_ℂ = 0 := by
    intro i j hij
    have h := hSym (v i) (v j)
    change ⟪A (v i), v j⟫_ℂ = ⟪v i, A (v j)⟫_ℂ at h
    rw [hEigen, hEigen, inner_smul_left, inner_smul_right, Complex.conj_ofReal] at h
    have hn : ((energy i : ℂ) - (energy j : ℂ)) ≠ 0 := by
      exact sub_ne_zero.mpr (fun he => hij (hInj (Complex.ofReal_injective he)))
    exact (mul_eq_zero.mp (by rw [sub_mul, sub_eq_zero]; exact h)).resolve_left hn
  obtain ⟨c, hc⟩ := (Submodule.mem_span_range_iff_exists_fun ℂ).mp hw
  let U := NormedSpace.exp ((t : ℂ) • A)
  let q (j : J) := Real.exp (t * energy j)
  have hU (j : J) : U (v j) = (q j : ℂ) • v j := by
    have hA : (((t : ℂ) • A) (v j)) = ((t * energy j : ℝ) : ℂ) • v j := by
      change (t : ℂ) • A (v j) = ((t * energy j : ℝ) : ℂ) • v j
      rw [hEigen, smul_smul, Complex.ofReal_mul]
    change NormedSpace.exp ((t : ℂ) • A) (v j) = (Real.exp (t * energy j) : ℂ) • v j
    rw [exp_apply_of_eigenvector _ _ _ hA, Complex.ofReal_exp]
  have hU' : U w = ∑ j, (q j : ℂ) • (c j • v j) := by
    rw [← hc, map_sum]
    apply Finset.sum_congr rfl
    intro j _
    rw [map_smul, hU, smul_comm]
  have hOrthC : Pairwise fun i j => ⟪c i • v i, c j • v j⟫_ℂ = 0 := by
    intro i j hij
    simp only [inner_smul_left, inner_smul_right, hOrth hij, mul_zero]
  have hOrthU : Pairwise fun i j => ⟪(q i : ℂ) • (c i • v i), (q j : ℂ) • (c j • v j)⟫_ℂ = 0 := by
    intro i j hij
    rw [inner_smul_left, inner_smul_right, hOrthC hij, mul_zero, mul_zero]
  apply le_of_pow_le_pow_left₀ two_ne_zero (by positivity)
  change ‖U w‖ ^ 2 ≤ (Real.exp upper * ‖w‖) ^ 2
  rw [hU', ← hc, norm_sq_sum_of_orthogonal _ hOrthU, mul_pow,
    norm_sq_sum_of_orthogonal _ hOrthC, Finset.mul_sum]
  apply Finset.sum_le_sum
  intro j _
  rw [norm_smul, Complex.norm_of_nonneg (Real.exp_nonneg _), mul_pow]
  exact mul_le_mul_of_nonneg_right (pow_le_pow_left₀ (Real.exp_nonneg _)
    (Real.exp_le_exp.mpr (hUpper j)) 2) (sq_nonneg _)

end NormBounds

end PXPRevival


open Matrix
open scoped BigOperators Classical Matrix.Norms.L2Operator

noncomputable section

namespace PXP

private theorem matrix_eigenvalue_norm_le {I : Type*} [Fintype I]
    (H : Matrix I I ℂ) (v : I → ℂ) (hv : v ≠ 0) (z : ℂ) (eigen : H.mulVec v = z • v) :
    ‖z‖ ≤ ‖H‖ := by
  classical
  let w : EuclideanSpace ℂ I := (EuclideanSpace.equiv I ℂ).symm v
  have hw : w ≠ 0 := by
    intro h
    exact hv ((EuclideanSpace.equiv I ℂ).symm.injective (by exact h))
  have hh := Matrix.l2_opNorm_mulVec H w
  change ‖(EuclideanSpace.equiv I ℂ).symm (H.mulVec v)‖ ≤ ‖H‖ * ‖w‖ at hh
  rw [eigen] at hh
  have hwz : (EuclideanSpace.equiv I ℂ).symm (z • v) = z • w := rfl
  rw [hwz, norm_smul] at hh
  exact le_of_mul_le_mul_right hh (norm_pos_iff.mpr hw)

theorem neel_mem_cyclicSubspace {L : ℕ} (H : BlockadedMatrix L) :
    neel L 0 ∈ cyclicSubspace H (neel L 0) := by
  apply Submodule.subset_span
  exact ⟨0, by simp⟩

theorem registered_tower_revives {L : ℕ} (H : BlockadedMatrix L)
    (base gap : ℝ) (hgap : 0 < gap)
    (states : Fin (L + 1) → BlockadedConfiguration L → ℂ)
    (energies : ∀ k,
      H.mulVec (states k) = ((base + (k.val : ℝ) * gap : ℝ) : ℂ) • states k)
    (span_eq : Submodule.span ℂ (Set.range states) = cyclicSubspace H (neel L 0)) :
    NormedSpace.exp ((-Complex.I * ((2 * Real.pi / gap : ℝ) : ℂ)) •
      Matrix.toEuclideanCLM (n := BlockadedConfiguration L) (𝕜 := ℂ) H)
      (WithLp.toLp 2 (neel L 0)) =
      Complex.exp (-Complex.I * ((2 * Real.pi / gap : ℝ) : ℂ) * (base : ℂ)) •
        (WithLp.toLp 2 (neel L 0)) := by
  let e := (WithLp.linearEquiv 2 ℂ (BlockadedConfiguration L → ℂ)).symm
  let A := Matrix.toEuclideanCLM (n := BlockadedConfiguration L) (𝕜 := ℂ) H
  let vectors (k : Fin (L + 1)) := e (states k)
  have he (k) : A (vectors k) =
      ((base + (k.val : ℝ) * gap : ℝ) : ℂ) • vectors k := by
    change e (H.mulVec (states k)) = _
    rw [energies k, map_smul]
  have hm : neel L 0 ∈ Submodule.span ℂ (Set.range states) := by
    rw [span_eq]
    exact neel_mem_cyclicSubspace H
  have hm' : e (neel L 0) ∈ (Submodule.span ℂ (Set.range states)).map e.toLinearMap :=
    Submodule.mem_map_of_mem hm
  have hin : e (neel L 0) ∈ Submodule.span ℂ (Set.range vectors) := by
    rw [Submodule.map_span, ← Set.range_comp'] at hm'
    exact hm'
  exact PXPRevival.exact_revival_of_eigenspan A base gap hgap.ne' vectors he _ hin

end PXP


open Matrix
open scoped BigOperators Classical Matrix.Norms.L2Operator

noncomputable section

namespace PXP

def fullFlipTerm {L : ℕ} (j : Site L) : Matrix (Configuration L) (Configuration L) ℂ :=
  fun x y => if canFlip y j ∧ x = flipAt y j then 1 else 0

def fullPXP (L : ℕ) : Matrix (Configuration L) (Configuration L) ℂ :=
  ∑ j : Site L, fullFlipTerm j

theorem fullFlipTerm_isHermitian {L : ℕ} (hL : 2 ≤ L) (j : Site L) :
    (fullFlipTerm j).IsHermitian := by
  ext x y
  have h (x y : Configuration L) (hx : canFlip x j ∧ y = flipAt x j) :
      canFlip y j ∧ x = flipAt y j := by
    rw [hx.2]
    exact ⟨(canFlip_flipAt hL x j).mpr hx.1, (flipAt_flipAt x j).symm⟩
  have hs : (canFlip x j ∧ y = flipAt x j) ↔ (canFlip y j ∧ x = flipAt y j) :=
    ⟨h x y, h y x⟩
  rw [Matrix.conjTranspose_apply]
  simp only [fullFlipTerm, hs]
  split <;> simp

theorem fullPXP_preservesBlockade {L : ℕ} (hL : 2 ≤ L) :
    PreservesBlockade (fullPXP L) := by
  intro x y hx
  rw [fullPXP, Matrix.sum_apply]
  apply Finset.sum_eq_zero
  intro j _
  unfold fullFlipTerm
  split
  · rename_i h
    exfalso
    apply hx
    rw [h.2]
    exact flipAt_blockaded hL y.property h.1
  · rfl

theorem fullPXP_restricts {L : ℕ} (hL : 2 ≤ L) :
    (fullPXP L).submatrix (fun x : BlockadedConfiguration L => x.val)
      (fun x : BlockadedConfiguration L => x.val) = hPXP L := by
  ext x y
  rw [Matrix.submatrix_apply, fullPXP, Matrix.sum_apply, hPXP_from_flipping_row hL x y]
  apply Finset.sum_congr rfl
  intro j _
  have tr (a b : Configuration L) (h : canFlip a j ∧ b = flipAt a j) :
      canFlip b j ∧ a = flipAt b j := by
    rw [h.2]
    exact ⟨(canFlip_flipAt hL a j).mpr h.1, (flipAt_flipAt a j).symm⟩
  simp only [fullFlipTerm, show (canFlip y.val j ∧ x.val = flipAt y.val j) ↔
    (canFlip x.val j ∧ y.val = flipAt x.val j) from ⟨tr _ _, tr _ _⟩]

theorem pow_entry_nonneg {I : Type*} [Fintype I] [DecidableEq I]
    (A : Matrix I I ℝ) (hA : ∀ x y, 0 ≤ A x y) (k : ℕ) (x y : I) :
    0 ≤ (A ^ k) x y := by
  classical
  induction k generalizing x y with
  | zero =>
    simp only [pow_zero, Matrix.one_apply]
    split <;> norm_num
  | succ k ih =>
    rw [pow_succ, Matrix.mul_apply]
    exact Finset.sum_nonneg fun j _ => mul_nonneg (ih x j) (hA j y)

theorem compress_pow_entry_le {I J : Type*} [Fintype I] [Fintype J]
    [DecidableEq I] [DecidableEq J]
    (A : Matrix J J ℝ) (e : I ↪ J) (hA : ∀ x y, 0 ≤ A x y) (k : ℕ) (x y : I) :
    (A.submatrix e e ^ k) x y ≤ (A ^ k) (e x) (e y) := by
  classical
  induction k generalizing x y with
  | zero =>
    simp [Matrix.one_apply, e.injective.eq_iff]
  | succ k ih =>
    rw [pow_succ, pow_succ, Matrix.mul_apply, Matrix.mul_apply]
    calc
      _ ≤ ∑ z : I, (A ^ k) (e x) (e z) * A (e z) (e y) := by
        apply Finset.sum_le_sum
        intro z _
        exact mul_le_mul_of_nonneg_right (ih x z) (hA _ _)
      _ = ∑ j ∈ Finset.univ.map e, (A ^ k) (e x) j * A j (e y) := by
        rw [Finset.sum_map]
      _ ≤ _ := Finset.sum_le_sum_of_subset_of_nonneg (Finset.subset_univ _)
        (fun j _ _ => mul_nonneg (pow_entry_nonneg A hA k _ _) (hA _ _))

abbrev EvenSite (L : ℕ) := {j : Site L // j.val % 2 = 0}

def evenSpinEmbed (L : ℕ) : (EvenSite L → Bool) ↪ Configuration L where
  toFun x j := if h : j.val % 2 = 0 then x ⟨j, h⟩ else false
  inj' x y he := by
    funext j
    simpa [j.property] using congrFun he j.val

@[simp] theorem evenSpinEmbed_at_even {L : ℕ} (x : EvenSite L → Bool)
    (j : EvenSite L) : evenSpinEmbed L x j.val = x j := by
  change (if h : j.val.val % 2 = 0 then x ⟨j.val, h⟩ else false) = x j
  simp [j.property]

@[simp] theorem evenSpinEmbed_at_odd {L : ℕ} (x : EvenSite L → Bool)
    (j : Site L) (hj : j.val % 2 ≠ 0) : evenSpinEmbed L x j = false := by
  change (if h : j.val % 2 = 0 then x ⟨j, h⟩ else false) = false
  simp [hj]

theorem even_neighbors_odd {L : ℕ} (hL : Even L) (j : EvenSite L) :
    (next j.val).val % 2 ≠ 0 ∧ (previous j.val).val % 2 ≠ 0 := by
  obtain ⟨m, hm⟩ := hL
  have hj := j.property
  constructor
  · rw [next_value]
    split_ifs <;> omega
  · rw [previous_value]
    split_ifs <;> omega

private def fullPXPReal (L : ℕ) : Matrix (Configuration L) (Configuration L) ℝ :=
  fun x y => ∑ j : Site L, if canFlip y j ∧ x = flipAt y j then 1 else 0

theorem fullPXPReal_cast (L : ℕ) :
    (fullPXPReal L).map Complex.ofReal = fullPXP L := by
  ext x y
  rw [Matrix.map_apply, fullPXP, Matrix.sum_apply, fullPXPReal, Complex.ofReal_sum]
  apply Finset.sum_congr rfl
  intro j _
  unfold fullFlipTerm
  split <;> simp

theorem fullPXPReal_nonneg (L : ℕ) (x y : Configuration L) :
    0 ≤ fullPXPReal L x y := by
  apply Finset.sum_nonneg
  intro j _
  split <;> norm_num

theorem compress_exp_entry_le {I J : Type*} [Fintype I] [Fintype J]
    [DecidableEq I] [DecidableEq J]
    (A : Matrix J J ℝ) (e : I ↪ J) (hA : ∀ x y, 0 ≤ A x y)
    (s : ℝ) (hs : 0 ≤ s) (x y : I) :
    (NormedSpace.exp (s • (A.submatrix e e))) x y ≤
      (NormedSpace.exp (s • A)) (e x) (e y) := by
  classical
  let entryI : Matrix I I ℝ →+ ℝ :=
    { toFun := fun B => B x y
      map_zero' := rfl
      map_add' := fun _ _ => rfl }
  let entryJ : Matrix J J ℝ →+ ℝ :=
    { toFun := fun B => B (e x) (e y)
      map_zero' := rfl
      map_add' := fun _ _ => rfl }
  have hi := (NormedSpace.exp_series_hasSum_exp' (𝕂 := ℝ) (s • (A.submatrix e e))).map
    entryI (continuous_id.matrix_elem x y)
  have hj := (NormedSpace.exp_series_hasSum_exp' (𝕂 := ℝ) (s • A)).map
    entryJ (continuous_id.matrix_elem (e x) (e y))
  change entryI (NormedSpace.exp (s • (A.submatrix e e))) ≤
    entryJ (NormedSpace.exp (s • A))
  rw [← hi.tsum_eq, ← hj.tsum_eq]
  refine hi.summable.tsum_le_tsum (fun k => ?_) hj.summable
  simp only [entryI, entryJ, smul_pow]
  exact mul_le_mul_of_nonneg_left (mul_le_mul_of_nonneg_left
    (compress_pow_entry_le A e hA k x y) (pow_nonneg hs k)) (by positivity)

end PXP


open Matrix Set
open scoped Matrix.Norms.L2Operator Classical

noncomputable section

namespace PXP

private def imaginaryFlow {I : Type*} [Fintype I] [DecidableEq I] (A : Matrix I I ℂ) (s : ℝ) :
    Matrix I I ℂ := NormedSpace.exp (s • A)

private theorem imaginaryFlow_inverse {I : Type*} [Fintype I] [DecidableEq I]
    (A : Matrix I I ℂ) (s : ℝ) :
    imaginaryFlow A (-s) * imaginaryFlow A s = 1 := by
  rw [imaginaryFlow, imaginaryFlow, neg_smul, ← Matrix.exp_add_of_commute _ _
    (Commute.refl (s • A)).neg_left, neg_add_cancel, NormedSpace.exp_zero]

theorem imaginary_transfer_norm {I : Type*} [Fintype I] [DecidableEq I]
    (H V : Matrix I I ℂ) (s K : ℝ) (hs : 0 ≤ s)
    (hK : ∀ u ∈ Icc (0 : ℝ) s, ‖imaginaryFlow H u * V * imaginaryFlow H (-u)‖ ≤ K) :
    ‖imaginaryFlow H s * imaginaryFlow (-(H + V)) s‖ ≤ Real.exp (K * s) := by
  let F (u : ℝ) := imaginaryFlow H u * imaginaryFlow (-(H + V)) u
  let D (u : ℝ) := -(imaginaryFlow H u * V * imaginaryFlow (-(H + V)) u)
  have hd (u : ℝ) : HasDerivAt F (D u) u := by
    have ha := hasDerivAt_exp_smul_const H u
    have hb := hasDerivAt_exp_smul_const' (-(H + V)) u
    convert! ha.mul hb using 1
    dsimp [imaginaryFlow, F, D]
    noncomm_ring
  have hder (u : ℝ) (hu : u ∈ Ico (0 : ℝ) s) : ‖D u‖ ≤ K * ‖F u‖ + 0 := by
    have he : -D u = (imaginaryFlow H u * V * imaginaryFlow H (-u)) * F u := by
      symm
      calc
        _ = ((imaginaryFlow H u * V) * (imaginaryFlow H (-u) * imaginaryFlow H u)) *
            imaginaryFlow (-(H + V)) u := by dsimp [F]; noncomm_ring
        _ = _ := by rw [imaginaryFlow_inverse, mul_one]; simp [D]
    rw [add_zero, ← norm_neg (D u), he]
    exact (norm_mul_le _ _).trans
      (mul_le_mul_of_nonneg_right (hK u ⟨hu.1, hu.2.le⟩) (norm_nonneg _))
  have hinit : ‖F 0‖ ≤ 1 := by
    simp only [F, imaginaryFlow, zero_smul, NormedSpace.exp_zero, one_mul]
    rw [← Matrix.l2_opNorm_toEuclideanCLM, map_one]
    exact ContinuousLinearMap.norm_id_le
  have hbound := norm_le_gronwallBound_of_norm_deriv_right_le
    (fun u _ => (hd u).continuousAt.continuousWithinAt)
    (fun u _ => (hd u).hasDerivWithinAt) hinit hder s ⟨hs, le_rfl⟩
  simpa only [gronwallBound_ε0, sub_zero, one_mul, F] using hbound

theorem imaginary_vector_norm_comparison {I : Type*} [Fintype I] [DecidableEq I]
    (H V : Matrix I I ℂ) (v : EuclideanSpace ℂ I) (s K : ℝ) (hs : 0 ≤ s)
    (hK : ∀ u ∈ Icc (0 : ℝ) s, ‖imaginaryFlow H u * V * imaginaryFlow H (-u)‖ ≤ K) :
    ‖(EuclideanSpace.equiv I ℂ).symm (imaginaryFlow H s *ᵥ v)‖ ≤
      Real.exp (K * s) * ‖(EuclideanSpace.equiv I ℂ).symm (imaginaryFlow (H + V) s *ᵥ v)‖ := by
  let w := (EuclideanSpace.equiv I ℂ).symm (imaginaryFlow (H + V) s *ᵥ v)
  let T := imaginaryFlow H s * imaginaryFlow (-(H + V)) s
  have h := Matrix.l2_opNorm_mulVec T w
  have hx : T *ᵥ w = imaginaryFlow H s *ᵥ v := by
    have hinv : imaginaryFlow (-(H + V)) s * imaginaryFlow (H + V) s = 1 := by
      simpa only [imaginaryFlow, smul_neg, neg_smul] using imaginaryFlow_inverse (H + V) s
    change (imaginaryFlow H s * imaginaryFlow (-(H + V)) s) *ᵥ
      (imaginaryFlow (H + V) s *ᵥ v) = _
    rw [mulVec_mulVec, mul_assoc, hinv, mul_one]
  rw [hx] at h
  exact h.trans (mul_le_mul_of_nonneg_right (imaginary_transfer_norm H V s K hs hK) (norm_nonneg _))

end PXP

/- Local tensor support lemmas reused from Jing-Hong Han's PC-1827 verification. -/

namespace PXPRegion

open scoped Matrix.Norms.L2Operator Kronecker Classical

/-- Compress a matrix to the basis vectors in the image of an embedding. -/
def compressMatrix (e : κ ↪ ι) : Matrix ι ι ℂ →ₗ[ℂ] Matrix κ κ ℂ where
  toFun A := A.submatrix e e
  map_add' _ _ := rfl
  map_smul' _ _ := rfl

variable {ι σ : Type*} [Fintype ι] [DecidableEq ι] [Fintype σ] [DecidableEq σ]

abbrev RegionStates (S : Finset ι) (σ : Type*) := ↥S → σ

abbrev ExteriorStates (S : Finset ι) (σ : Type*) := {i : ι // i ∉ S} → σ

/-- Split a product-basis state into its coordinates inside and outside a region. -/
def splitRegion (S : Finset ι) : (ι → σ) ≃ RegionStates S σ × ExteriorStates S σ :=
  Equiv.piEquivPiSubtypeProd (· ∈ S) (fun _ => σ)

/-- Extend a matrix on the region by the identity on the exterior. -/
def regionExtend (S : Finset ι) :
    Matrix (RegionStates S σ) (RegionStates S σ) ℂ →⋆ₐ[ℂ] Matrix (ι → σ) (ι → σ) ℂ where
  toFun A := Matrix.reindexAlgEquiv ℂ ℂ (splitRegion S).symm
    (A ⊗ₖ (1 : Matrix (ExteriorStates S σ) (ExteriorStates S σ) ℂ))
  map_zero' := by rw [Matrix.zero_kronecker, map_zero]
  map_one' := by rw [Matrix.one_kronecker_one, map_one]
  map_add' A B := by rw [Matrix.add_kronecker, map_add]
  map_mul' A B := by rw [← map_mul, ← Matrix.mul_kronecker_mul, one_mul]
  commutes' z := by
    rw [Algebra.algebraMap_eq_smul_one, Matrix.smul_kronecker, Matrix.one_kronecker_one, map_smul, map_one,
      Algebra.algebraMap_eq_smul_one]
  map_star' A := by
    change Matrix.reindex (splitRegion S).symm (splitRegion S).symm
        (A.conjTranspose ⊗ₖ (1 : Matrix (ExteriorStates S σ) (ExteriorStates S σ) ℂ)) =
      (Matrix.reindex (splitRegion S).symm (splitRegion S).symm
        (A ⊗ₖ (1 : Matrix (ExteriorStates S σ) (ExteriorStates S σ) ℂ))).conjTranspose
    rw [Matrix.conjTranspose_reindex, Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one]

theorem regionExtend_apply (S : Finset ι) (A : Matrix (RegionStates S σ) (RegionStates S σ) ℂ)
    (u v : ι → σ) :
    regionExtend S A u v = A (splitRegion S u).1 (splitRegion S v).1 *
      (if (splitRegion S u).2 = (splitRegion S v).2 then 1 else 0) := by
  change A _ _ * (1 : Matrix (ExteriorStates S σ) (ExteriorStates S σ) ℂ) _ _ = _
  rw [Matrix.one_apply, Equiv.symm_symm]

/-- Include a basis vector on the region with the exterior coordinates held fixed. -/
def regionBasisEmbedding (S : Finset ι) (z : ExteriorStates S σ) : RegionStates S σ ↪ (ι → σ) where
  toFun u := (splitRegion S).symm (u, z)
  inj' := fun _ _ h => congrArg Prod.fst ((splitRegion S).symm.injective h)

omit [Fintype ι] [Fintype σ] [DecidableEq σ] in
@[simp]
theorem splitRegion_regionBasisEmbedding (S : Finset ι) (z : ExteriorStates S σ)
    (u : RegionStates S σ) : splitRegion S (regionBasisEmbedding S z u) = (u, z) :=
  (splitRegion S).apply_symm_apply _

/-- Matrices supported in a region, acting as identity on its exterior. -/
def regionAlgebra (S : Finset ι) : Subalgebra ℂ (Matrix (ι → σ) (ι → σ) ℂ) :=
  (regionExtend (σ := σ) S).toAlgHom.range

theorem mem_regionAlgebra_iff (S : Finset ι) (A : Matrix (ι → σ) (ι → σ) ℂ) :
    A ∈ regionAlgebra S ↔ ∃ B, regionExtend S B = A := Iff.rfl

omit [Fintype ι] [Fintype σ] [DecidableEq σ] in
private theorem splitRegion_interior_eq_iff (S : Finset ι) (u v : ι → σ) :
    (splitRegion S u).1 = (splitRegion S v).1 ↔ ∀ i ∈ S, u i = v i :=
  ⟨fun h i hi => congrFun h ⟨i, hi⟩, fun h => funext fun i => h i.val i.property⟩

omit [Fintype ι] [Fintype σ] [DecidableEq σ] in
private theorem splitRegion_exterior_eq_iff (S : Finset ι) (u v : ι → σ) :
    (splitRegion S u).2 = (splitRegion S v).2 ↔ ∀ i ∉ S, u i = v i :=
  ⟨fun h i hi => congrFun h ⟨i, hi⟩, fun h => funext fun i => h i.val i.property⟩

private structure RegionEntries (S : Finset ι) (A : Matrix (ι → σ) (ι → σ) ℂ) : Prop where
  zero_of_exterior_ne :
    ∀ u v, (¬ ∀ i ∉ S, u i = v i) → A u v = 0
  eq_of_region_eq :
    ∀ u v u' v', (∀ i ∈ S, u i = u' i) → (∀ i ∈ S, v i = v' i) →
      (∀ i ∉ S, u i = v i) → (∀ i ∉ S, u' i = v' i) → A u v = A u' v'

private theorem regionEntries_of_mem {S : Finset ι} {A : Matrix (ι → σ) (ι → σ) ℂ}
    (hA : A ∈ regionAlgebra S) : RegionEntries S A := by
  obtain ⟨B, rfl⟩ := (mem_regionAlgebra_iff S A).1 hA
  constructor
  · intro u v h
    rw [regionExtend_apply, ite_eq_right (h ∘ (splitRegion_exterior_eq_iff S u v).1), mul_zero]
  · intro u v u' v' hu hv h h'
    rw [regionExtend_apply, regionExtend_apply,
      (splitRegion_interior_eq_iff S u u').2 hu, (splitRegion_interior_eq_iff S v v').2 hv,
      ite_eq_left ((splitRegion_exterior_eq_iff S u v).2 h),
      ite_eq_left ((splitRegion_exterior_eq_iff S u' v').2 h')]

private theorem mem_of_regionEntries [Nonempty σ] {S : Finset ι} {A : Matrix (ι → σ) (ι → σ) ℂ}
    (hA : RegionEntries S A) : A ∈ regionAlgebra S := by
  let z : ExteriorStates S σ := Classical.choice inferInstance
  refine (mem_regionAlgebra_iff S A).2 ⟨compressMatrix (regionBasisEmbedding S z) A, ?_⟩
  ext u v
  rw [regionExtend_apply]
  by_cases h : (splitRegion S u).2 = (splitRegion S v).2
  · rw [ite_eq_left h, mul_one]
    let u' := regionBasisEmbedding S z (splitRegion S u).1
    let v' := regionBasisEmbedding S z (splitRegion S v).1
    change A u' v' = A u v
    symm
    apply hA.eq_of_region_eq
    · exact (splitRegion_interior_eq_iff S u u').1 (by simp [u'])
    · exact (splitRegion_interior_eq_iff S v v').1 (by simp [v'])
    · exact (splitRegion_exterior_eq_iff S u v).1 h
    · exact (splitRegion_exterior_eq_iff S u' v').1 (by simp [u', v'])
  · rw [ite_eq_right h, mul_zero]
    exact (hA.zero_of_exterior_ne u v (h ∘ (splitRegion_exterior_eq_iff S u v).2)).symm

theorem regionAlgebra_mono [Nonempty σ] {S T : Finset ι} (hST : S ⊆ T) :
    regionAlgebra (σ := σ) S ≤ regionAlgebra T := by
  intro A hA
  have hS := regionEntries_of_mem hA
  apply mem_of_regionEntries
  constructor
  · intro u v h
    exact hS.zero_of_exterior_ne u v (fun hh => h fun i hi => hh i (fun hj => hi (hST hj)))
  · intro u v u' v' hu hv h h'
    have transfer {a b a' b' : ι → σ}
        (ha : ∀ i ∈ T, a i = a' i) (hb : ∀ i ∈ T, b i = b' i)
        (ho : ∀ i ∉ T, a' i = b' i) (hSout : ∀ i ∉ S, a i = b i) :
        ∀ i ∉ S, a' i = b' i := by
      intro i hi
      by_cases hiT : i ∈ T
      · exact (ha i hiT).symm.trans ((hSout i hi).trans (hb i hiT))
      · exact ho i hiT
    by_cases hSame : ∀ i ∉ S, u i = v i
    · exact hS.eq_of_region_eq u v u' v' (fun i hi => hu i (hST hi)) (fun i hi => hv i (hST hi))
        hSame (transfer hu hv h' hSame)
    · rw [hS.zero_of_exterior_ne u v hSame,
        hS.zero_of_exterior_ne u' v' (fun hOther =>
          hSame (transfer (fun i hi => (hu i hi).symm) (fun i hi => (hv i hi).symm) h hOther))]

theorem regionAlgebra_univ [Nonempty σ] (A : Matrix (ι → σ) (ι → σ) ℂ) :
    A ∈ regionAlgebra (Finset.univ : Finset ι) := by
  apply mem_of_regionEntries
  constructor
  · intro u v h
    exact (h fun i hi => (hi (Finset.mem_univ i)).elim).elim
  · intro u v u' v' hu hv _ _
    rw [funext fun i => hu i (Finset.mem_univ i), funext fun i => hv i (Finset.mem_univ i)]

private theorem commute_of_region_compl [Nonempty σ] {S : Finset ι}
    {A B : Matrix (ι → σ) (ι → σ) ℂ} (hA : A ∈ regionAlgebra S) (hB : B ∈ regionAlgebra Sᶜ) :
    Commute A B := by
  obtain ⟨U, rfl⟩ := (mem_regionAlgebra_iff S A).1 hA
  have hEntry := regionEntries_of_mem hB
  let a : RegionStates S σ := Classical.choice inferInstance
  let extend (z : ExteriorStates S σ) := (splitRegion S).symm (a, z)
  have hSplit (z : ExteriorStates S σ) : splitRegion S (extend z) = (a, z) :=
    (splitRegion S).apply_symm_apply _
  let V : Matrix (ExteriorStates S σ) (ExteriorStates S σ) ℂ :=
    fun z w => B (extend z) (extend w)
  let R := Matrix.reindexAlgEquiv ℂ ℂ (splitRegion (σ := σ) S).symm
  have hBForm : B = R ((1 : Matrix (RegionStates S σ) (RegionStates S σ) ℂ) ⊗ₖ V) := by
    symm
    ext u v
    change (1 : Matrix (RegionStates S σ) (RegionStates S σ) ℂ)
      ((splitRegion S).symm.symm u).1 ((splitRegion S).symm.symm v).1 *
      V ((splitRegion S).symm.symm u).2 ((splitRegion S).symm.symm v).2 = B u v
    simp only [Matrix.one_apply, Equiv.symm_symm]
    by_cases h : (splitRegion S u).1 = (splitRegion S v).1
    · rw [ite_eq_left h, one_mul]
      symm
      apply hEntry.eq_of_region_eq
      · intro i hi
        exact congrFun (congrArg Prod.snd (hSplit (splitRegion S u).2)).symm
          ⟨i, Finset.mem_compl.mp hi⟩
      · intro i hi
        exact congrFun (congrArg Prod.snd (hSplit (splitRegion S v).2)).symm
          ⟨i, Finset.mem_compl.mp hi⟩
      · intro i hi
        exact congrFun h ⟨i, Finset.notMem_compl.mp hi⟩
      · intro i hi
        have he : (splitRegion S (extend (splitRegion S u).2)).1 =
            (splitRegion S (extend (splitRegion S v).2)).1 := by rw [hSplit, hSplit]
        exact congrFun he ⟨i, Finset.notMem_compl.mp hi⟩
    · rw [ite_eq_right h, zero_mul]
      symm
      apply hEntry.zero_of_exterior_ne
      intro he
      exact h (funext fun i => he i.val (Finset.notMem_compl.mpr i.property))
  rw [hBForm]
  change Commute (R (U ⊗ₖ (1 : Matrix (ExteriorStates S σ) (ExteriorStates S σ) ℂ)))
    (R ((1 : Matrix (RegionStates S σ) (RegionStates S σ) ℂ) ⊗ₖ V))
  have h : Commute (U ⊗ₖ (1 : Matrix (ExteriorStates S σ) (ExteriorStates S σ) ℂ))
      ((1 : Matrix (RegionStates S σ) (RegionStates S σ) ℂ) ⊗ₖ V) := by
    unfold Commute SemiconjBy
    rw [← Matrix.mul_kronecker_mul, ← Matrix.mul_kronecker_mul, mul_one, one_mul, one_mul, mul_one]
  exact h.map R

theorem regionAlgebra_commute_of_disjoint [Nonempty σ] {S T : Finset ι}
    (hDisj : Disjoint S T) {A B : Matrix (ι → σ) (ι → σ) ℂ}
    (hA : A ∈ regionAlgebra S) (hB : B ∈ regionAlgebra T) : Commute A B := by
  refine commute_of_region_compl hA (regionAlgebra_mono ?_ hB)
  exact fun i hi => Finset.mem_compl.mpr (fun hiS => Finset.disjoint_left.mp hDisj hiS hi)

end PXPRegion

namespace PXP

variable {L : ℕ}

noncomputable section

theorem regionExtend_eq_onChain (B : Finset (Site L))
    (T : Matrix (LocalConfiguration B) (LocalConfiguration B) ℂ) :
    PXPRegion.regionExtend B T = onChain T := by
  ext x y
  rw [PXPRegion.regionExtend_apply, onChain]
  have h : (PXPRegion.splitRegion B x).2 = (PXPRegion.splitRegion B y).2 ↔
      ∀ site ∉ B, x site = y site :=
    ⟨fun he site hs => congrFun he ⟨site, hs⟩, fun he => funext fun site => he site site.property⟩
  by_cases he : ∀ site ∉ B, x site = y site
  · simp only [ite_eq_left (h.mpr he), ite_eq_left he, mul_one]
    rfl
  · simp only [ite_eq_right (fun hh => he (h.mp hh)), ite_eq_right he, mul_zero]

theorem onChain_in_region (B : Finset (Site L))
    (T : Matrix (LocalConfiguration B) (LocalConfiguration B) ℂ) :
    onChain T ∈ PXPRegion.regionAlgebra B :=
  (PXPRegion.mem_regionAlgebra_iff B _).mpr ⟨T, regionExtend_eq_onChain B T⟩

def flipSupport (j : Site L) : Finset (Site L) := {previous j, j, next j}

theorem fullFlipTerm_in_region (j : Site L) :
    fullFlipTerm j ∈ PXPRegion.regionAlgebra (flipSupport j) := by
  have hcenter : j ∈ flipSupport j := by simp [flipSupport]
  have hprev : previous j ∈ flipSupport j := by simp [flipSupport]
  have hnext : next j ∈ flipSupport j := by simp [flipSupport]
  apply PXPRegion.mem_of_regionEntries
  constructor
  · intro x y hn
    unfold fullFlipTerm
    split
    · rename_i hx
      exfalso
      apply hn
      intro k hk
      have hkj : k ≠ j := fun h => hk (h ▸ hcenter)
      rw [hx.2, flipAt_other _ hkj]
    · rfl
  · intro x y x' y' hx hy ho ho'
    have transfer {a b a' b' : Configuration L}
        (ha : ∀ k ∈ flipSupport j, a k = a' k)
        (hb : ∀ k ∈ flipSupport j, b k = b' k)
        (ho : ∀ k ∉ flipSupport j, a' k = b' k)
        (he : a = flipAt b j) : a' = flipAt b' j := by
      funext k
      by_cases hk : k = j
      · subst k
        rw [← ha j hcenter, he, flipAt_same, flipAt_same, hb j hcenter]
      · rw [flipAt_other _ hk]
        by_cases hs : k ∈ flipSupport j
        · rw [← ha k hs, ← hb k hs, he, flipAt_other _ hk]
        · exact ho k hs
    have hcan : canFlip y j ↔ canFlip y' j := by
      unfold canFlip
      rw [hy _ hprev, hy _ hnext]
    have hflip : x = flipAt y j ↔ x' = flipAt y' j :=
      ⟨transfer hx hy ho', transfer (fun k hk => (hx k hk).symm)
        (fun k hk => (hy k hk).symm) ho⟩
    simp [fullFlipTerm, hcan, hflip]

end

end PXP


open Matrix
open scoped BigOperators Classical Matrix.Norms.L2Operator

namespace PXP

end PXP


open Set
open scoped Classical Matrix.Norms.L2Operator

noncomputable section
namespace PXP

variable {I : Type*} [Fintype I] [DecidableEq I]

def matrixFlow (X : Matrix I I ℂ) (t : ℝ) : Matrix I I ℂ :=
  NormedSpace.exp (t • X)

def matrixConjugation (X : Matrix I I ℂ) (t : ℝ) (A : Matrix I I ℂ) : Matrix I I ℂ :=
  matrixFlow X t * A * matrixFlow X (-t)

def operatorCommutator (X A : Matrix I I ℂ) : Matrix I I ℂ :=
  X * A - A * X

omit [DecidableEq I] in
theorem operatorCommutator_sum_left {J : Type*}
    (S : Finset J) (F : J → Matrix I I ℂ) (A : Matrix I I ℂ) :
    operatorCommutator (∑ j ∈ S, F j) A = ∑ j ∈ S, operatorCommutator (F j) A := by
  simp only [operatorCommutator, Finset.sum_mul, Finset.mul_sum, Finset.sum_sub_distrib]

theorem operatorCommutator_add_left (A B Z : Matrix I I ℂ) :
    operatorCommutator (A + B) Z = operatorCommutator A Z + operatorCommutator B Z := by
  unfold operatorCommutator
  noncomm_ring

theorem operatorCommutator_sub_left (A B Z : Matrix I I ℂ) :
    operatorCommutator (A - B) Z = operatorCommutator A Z - operatorCommutator B Z := by
  unfold operatorCommutator
  noncomm_ring

omit [DecidableEq I] in
theorem operatorCommutator_neg_left (A Z : Matrix I I ℂ) :
    operatorCommutator (-A) Z = -operatorCommutator A Z := by
  unfold operatorCommutator
  noncomm_ring

omit [DecidableEq I] in
theorem operatorCommutator_smul_left (c : ℂ) (A B : Matrix I I ℂ) :
    operatorCommutator (c • A) B = c • operatorCommutator A B := by
  simp only [operatorCommutator, Matrix.smul_mul, Matrix.mul_smul, smul_sub]

@[simp] theorem matrixFlow_zero (X : Matrix I I ℂ) : matrixFlow X 0 = 1 := by
  simp [matrixFlow]

@[simp] theorem matrixConjugation_zero (X A : Matrix I I ℂ) :
    matrixConjugation X 0 A = A := by
  simp [matrixConjugation]

theorem operatorCommutator_conjugation_self (X A : Matrix I I ℂ) (t : ℝ) :
    operatorCommutator X (matrixConjugation X t A) =
      matrixConjugation X t (operatorCommutator X A) := by
  have h (u : ℝ) : Commute X (matrixFlow X u) := ((Commute.refl X).smul_right u).exp_right
  let E := matrixFlow X t
  let F := matrixFlow X (-t)
  change X * (E * A * F) - (E * A * F) * X = E * (X * A - A * X) * F
  calc
    _ = (X * E) * A * F - E * A * (F * X) := by noncomm_ring
    _ = _ := by
      rw [show X * E = E * X from (h t).eq, show F * X = X * F from (h (-t)).symm.eq]
      noncomm_ring

theorem matrixConjugation_deriv (X A : Matrix I I ℂ) (u : ℝ) :
    HasDerivAt (fun s => matrixConjugation X s A)
      (operatorCommutator X (matrixConjugation X u A)) u := by
  have hf : HasDerivAt (matrixFlow X) (X * matrixFlow X u) u :=
    hasDerivAt_exp_smul_const' X u
  have hb : HasDerivAt (fun s => matrixFlow X (-s)) (-(matrixFlow X (-u) * X)) u := by
    convert! (hasDerivAt_exp_smul_const (𝕂 := ℝ) X (-u)).scomp u
      (hasDerivAt_id u).neg using 1
    simp [matrixFlow]
  convert! (hf.mul_const A).mul hb using 1
  simp only [matrixConjugation, operatorCommutator]
  noncomm_ring

theorem matrixConjugation_bridge_deriv (X Y A : Matrix I I ℂ) (t u : ℝ) :
    HasDerivAt (fun s => matrixConjugation X (t - s) (matrixConjugation Y s A))
      (matrixConjugation X (t - u)
        (operatorCommutator (Y - X) (matrixConjugation Y u A))) u := by
  have hl : HasDerivAt (fun s => matrixFlow X (t - s))
      (-(matrixFlow X (t - u) * X)) u := by
    have hs : HasDerivAt (fun s : ℝ => t - s) (-1) u := by
      simpa using! (hasDerivAt_const u t).sub (hasDerivAt_id u)
    convert! (hasDerivAt_exp_smul_const X (t - u)).scomp u hs using 1
    simp [matrixFlow]
  have hr : HasDerivAt (fun s => matrixFlow X (s - t))
      (X * matrixFlow X (u - t)) u := by
    have hs : HasDerivAt (fun s : ℝ => s - t) 1 u :=
      (hasDerivAt_id u).sub_const t
    convert! (hasDerivAt_exp_smul_const' X (u - t)).scomp u hs using 1
    simp [matrixFlow]
  have he (s : ℝ) : matrixConjugation X (t - s) (matrixConjugation Y s A) =
      matrixFlow X (t - s) * matrixConjugation Y s A * matrixFlow X (s - t) := by
    simp only [matrixConjugation, neg_sub]
  simp_rw [he]
  convert (hl.mul (matrixConjugation_deriv Y A u)).mul hr using 1
  simp only [matrixConjugation, operatorCommutator, neg_sub, Pi.mul_apply]
  noncomm_ring

theorem matrixConjugation_diff_le (X Y A : Matrix I I ℂ) {t : ℝ} (ht : 0 ≤ t)
    (b b' : ℝ → ℝ) (h0 : b 0 = 0)
    (hb : ∀ u, HasDerivAt b (b' u) u)
    (h : ∀ u ∈ Ico (0 : ℝ) t, ‖matrixConjugation X (t - u)
      (operatorCommutator (Y - X) (matrixConjugation Y u A))‖ ≤ b' u) :
    ‖matrixConjugation Y t A - matrixConjugation X t A‖ ≤ b t := by
  let F (u : ℝ) := matrixConjugation X (t - u) (matrixConjugation Y u A) -
    matrixConjugation X t A
  have hf (u : ℝ) := (matrixConjugation_bridge_deriv X Y A t u).sub_const
    (matrixConjugation X t A)
  have ht' : t ∈ Icc (0 : ℝ) t := ⟨ht, le_rfl⟩
  have hbound := image_norm_le_of_norm_deriv_right_le_deriv_boundary
    (f := F) (B := b) (B' := b')
    (fun u _ => (hf u).continuousAt.continuousWithinAt)
    (fun u _ => (hf u).hasDerivWithinAt) (by simp [F, h0]) hb h ht'
  simpa only [F, sub_self, matrixConjugation_zero] using hbound

theorem matrixFlow_norm_le (X : Matrix I I ℂ) {t : ℝ} (ht : 0 ≤ t) :
    ‖matrixFlow X t‖ ≤ Real.exp (‖X‖ * t) := by
  have hf (u : ℝ) : HasDerivAt (matrixFlow X) (matrixFlow X u * X) u :=
    hasDerivAt_exp_smul_const X u
  have h0 : ‖matrixFlow X 0‖ ≤ 1 := by
    rw [matrixFlow_zero, ← Matrix.l2_opNorm_toEuclideanCLM, map_one]
    exact ContinuousLinearMap.norm_id_le
  have hder (u : ℝ) (_ : u ∈ Ico (0 : ℝ) t) :
      ‖matrixFlow X u * X‖ ≤ ‖X‖ * ‖matrixFlow X u‖ + 0 := by
    rw [add_zero, mul_comm]
    exact norm_mul_le _ _
  have h := norm_le_gronwallBound_of_norm_deriv_right_le
    (fun u _ => (hf u).continuousAt.continuousWithinAt)
    (fun u _ => (hf u).hasDerivWithinAt) h0 hder t ⟨ht, le_rfl⟩
  simpa only [gronwallBound_ε0, sub_zero, one_mul] using h

theorem matrixConjugation_norm_le (X A : Matrix I I ℂ) {t : ℝ} (ht : 0 ≤ t) :
    ‖matrixConjugation X t A‖ ≤ Real.exp (2 * ‖X‖ * t) * ‖A‖ := by
  have hneg : matrixFlow X (-t) = matrixFlow (-X) t := by
    simp only [matrixFlow, neg_smul, smul_neg]
  have hb : ‖matrixFlow X (-t)‖ ≤ Real.exp (‖X‖ * t) := by
    rw [hneg, ← norm_neg X]
    exact matrixFlow_norm_le (-X) ht
  calc
    _ ≤ (‖matrixFlow X t‖ * ‖A‖) * ‖matrixFlow X (-t)‖ :=
      (norm_mul_le _ _).trans (mul_le_mul_of_nonneg_right
        (norm_mul_le _ _) (norm_nonneg _))
    _ ≤ (Real.exp (‖X‖ * t) * ‖A‖) * Real.exp (‖X‖ * t) :=
      mul_le_mul (mul_le_mul_of_nonneg_right (matrixFlow_norm_le X ht) (norm_nonneg _))
        hb (norm_nonneg _) (mul_nonneg (Real.exp_nonneg _) (norm_nonneg _))
    _ = _ := by
      rw [mul_right_comm, ← Real.exp_add]
      congr 2
      ring

theorem operatorCommutator_norm_le (A B : Matrix I I ℂ) :
    ‖operatorCommutator A B‖ ≤ (2 * ‖A‖) * ‖B‖ := by
  calc
    _ ≤ ‖A * B‖ + ‖B * A‖ := norm_sub_le _ _
    _ ≤ ‖A‖ * ‖B‖ + ‖B‖ * ‖A‖ :=
      add_le_add (norm_mul_le _ _) (norm_mul_le _ _)
    _ = _ := by ring

theorem matrixFlow_unitary_of_skew (X : Matrix I I ℂ) (hX : star X = -X) (t : ℝ) :
    matrixFlow X t ∈ unitary (Matrix I I ℂ) := by
  have hs : star (t • X) = -(t • X) := by
    rw [star_smul, star_trivial, hX, smul_neg]
  rw [matrixFlow, Unitary.mem_iff, NormedSpace.star_exp, hs,
    ← Matrix.exp_add_of_commute _ _ (Commute.refl (t • X)).neg_left,
    ← Matrix.exp_add_of_commute _ _ (Commute.refl (t • X)).neg_right]
  simp

theorem matrixConjugation_contractive [Nonempty I] (X A : Matrix I I ℂ)
    (hX : star X = -X) (t : ℝ) : ‖matrixConjugation X t A‖ ≤ ‖A‖ := by
  calc
    _ ≤ (‖matrixFlow X t‖ * ‖A‖) * ‖matrixFlow X (-t)‖ :=
      (norm_mul_le _ _).trans (mul_le_mul_of_nonneg_right
        (norm_mul_le _ _) (norm_nonneg _))
    _ = _ := by
      rw [CStarRing.norm_of_mem_unitary (matrixFlow_unitary_of_skew X hX t),
        CStarRing.norm_of_mem_unitary (matrixFlow_unitary_of_skew X hX (-t))]
      simp

theorem matrixConjugation_exp_mem {S : Subalgebra ℂ (Matrix I I ℂ)}
    (X A : Matrix I I ℂ) (hx : X ∈ S) (ha : A ∈ S) (t : ℝ) :
    matrixConjugation X t A ∈ S := by
  have hc : IsClosed (S : Set (Matrix I I ℂ)) := S.toSubmodule.closed_of_finiteDimensional
  have he (u : ℝ) : matrixFlow X u ∈ S := by
    apply NormedSpace.exp_mem (R := ℂ) hc
    exact S.smul_mem hx (u : ℂ)
  exact S.mul_mem (S.mul_mem (he t) ha) (he (-t))

theorem commute_matrixConjugation {B X A : Matrix I I ℂ}
    (hx : Commute B X) (ha : Commute B A) (t : ℝ) :
    Commute B (matrixConjugation X t A) := by
  have he (u : ℝ) : Commute B (matrixFlow X u) := (hx.smul_right u).exp_right
  exact ((he t).mul_right ha).mul_right (he (-t))

end PXP


open Matrix
open scoped Classical Matrix.Norms.L2Operator

noncomputable section
namespace PXP

variable {L : ℕ}

private theorem mul_fullFlipTerm_entry
    (A : Matrix (Configuration L) (Configuration L) ℂ) (j : Site L)
    (x y : Configuration L) :
    (A * fullFlipTerm j) x y = if canFlip y j then A x (flipAt y j) else 0 := by
  rw [Matrix.mul_apply]
  by_cases h : canFlip y j
  · rw [ite_eq_left h, Finset.sum_eq_single (flipAt y j)]
    · simp [fullFlipTerm, h]
    · intro z _ hz
      simp [fullFlipTerm, hz]
    · simp
  · simp [fullFlipTerm, h]

theorem fullFlipTerm_commute {i j : Site L} (hij : i ≠ j)
    (hip : i ≠ previous j) (hin : i ≠ next j)
    (hjp : j ≠ previous i) (hjn : j ≠ next i) :
    Commute (fullFlipTerm i) (fullFlipTerm j) := by
  unfold Commute SemiconjBy
  ext x y
  have hc {a b : Site L} (hp : previous a ≠ b) (hn : next a ≠ b) :
      canFlip (flipAt y b) a ↔ canFlip y a := by
    simp only [canFlip, flipAt_other y hp, flipAt_other y hn]
  have hf : flipAt (flipAt y j) i = flipAt (flipAt y i) j := by
    funext k
    by_cases hi : k = i
    · subst k
      simp only [flipAt_same, flipAt_other _ hij]
    · by_cases hj : k = j
      · subst k
        simp only [flipAt_same, flipAt_other _ hij.symm]
      · simp only [flipAt_other _ hi, flipAt_other _ hj]
  simp only [mul_fullFlipTerm_entry, fullFlipTerm,
    hc hjp.symm hjn.symm, hc hip.symm hin.symm, hf]
  by_cases hi : canFlip y i <;> by_cases hj : canFlip y j <;> simp [hi, hj]

theorem fullFlipTerm_commute_of_nonNeighbor {i j : Site L} (hij : i ≠ j)
    (hip : i ≠ previous j) (hin : i ≠ next j) :
    Commute (fullFlipTerm i) (fullFlipTerm j) := by
  refine fullFlipTerm_commute hij hip hin ?_ ?_
  · intro h
    exact hin (by rw [h, next_previous_site])
  · intro h
    exact hip (by rw [h, previous_next_site])

def flippableDiagonal (j : Site L) : Matrix (Configuration L) (Configuration L) ℂ :=
  Matrix.diagonal fun y => if canFlip y j then 1 else 0

theorem fullFlipTerm_mul_self (hL : 2 ≤ L) (j : Site L) :
    fullFlipTerm j * fullFlipTerm j = flippableDiagonal j := by
  ext x y
  rw [mul_fullFlipTerm_entry, flippableDiagonal, Matrix.diagonal_apply]
  simp only [fullFlipTerm, (canFlip_flipAt hL y j), flipAt_flipAt]
  by_cases h : x = y
  · subst x
    by_cases hy : canFlip y j <;> simp [hy]
  · simp [h]

theorem fullFlipTerm_norm_le (hL : 2 ≤ L) (j : Site L) : ‖fullFlipTerm j‖ ≤ 1 := by
  have hn : ‖(fullFlipTerm j)ᴴ * fullFlipTerm j‖ ≤ 1 := by
    rw [(fullFlipTerm_isHermitian hL j).eq, fullFlipTerm_mul_self hL j, flippableDiagonal,
      Matrix.l2_opNorm_diagonal]
    exact (pi_norm_le_iff_of_nonneg zero_le_one).2 fun y => by
      split <;> simp
  rw [Matrix.l2_opNorm_conjTranspose_mul_self] at hn
  nlinarith [norm_nonneg (fullFlipTerm j)]

def siteVacancy (j : Site L) : Matrix (Configuration L) (Configuration L) ℂ :=
  Matrix.diagonal fun x => if x j = false then 1 else 0

theorem siteVacancy_norm_le (j : Site L) : ‖siteVacancy j‖ ≤ 1 := by
  rw [siteVacancy, Matrix.l2_opNorm_diagonal]
  exact (pi_norm_le_iff_of_nonneg zero_le_one).2 fun y => by
    split <;> simp

theorem fullFlipTerm_siteVacancy_commute {i j : Site L} (hij : i ≠ j) :
    Commute (fullFlipTerm i) (siteVacancy j) := by
  unfold Commute SemiconjBy
  ext x y
  rw [siteVacancy, Matrix.mul_diagonal, Matrix.diagonal_mul]
  unfold fullFlipTerm
  split
  · rename_i h
    simp only [h.2, flipAt_other y hij.symm, one_mul, mul_one]
  · simp

theorem fullFlipTerm_siteVacancy_commutator_norm_le (j : Site L) :
    ‖operatorCommutator (fullFlipTerm j) (siteVacancy j)‖ ≤ 1 := by
  let C := operatorCommutator (fullFlipTerm j) (siteVacancy j)
  let w (x : Configuration L) : ℂ := if x j = false then 1 else 0
  let d (x : Configuration L) : ℂ := if canFlip x j then 1 else 0
  have hC (x y : Configuration L) : C x y =
      if canFlip y j ∧ x = flipAt y j then w y - w x else 0 := by
    dsimp only [C, operatorCommutator, Matrix.sub_apply, siteVacancy]
    rw [Matrix.mul_diagonal, Matrix.diagonal_mul]
    unfold fullFlipTerm
    split <;> simp [w]
  have hd : Cᴴ * C = Matrix.diagonal d := by
    ext x y
    rw [Matrix.mul_apply, Matrix.diagonal_apply]
    by_cases hy : canFlip y j
    · rw [Finset.sum_eq_single (flipAt y j)]
      · rw [Matrix.conjTranspose_apply, hC (flipAt y j) x, hC (flipAt y j) y]
        by_cases heq : x = y
        · subst x
          simp only [d, hy, true_and, eq_self, ite_true, w, flipAt_same]
          cases y j <;> norm_num
        · have hz : flipAt y j ≠ flipAt x j := by
            intro he
            have hhh := congrArg (fun z => flipAt z j) he
            rw [flipAt_flipAt, flipAt_flipAt] at hhh
            exact heq hhh.symm
          simp [heq, hz]
      · intro z _ hz
        simp [hC, hz]
      · simp
    · have hzero (z : Configuration L) : C z y = 0 := by simp [hC, hy]
      simp_rw [hzero, mul_zero, Finset.sum_const_zero]
      by_cases hxy : x = y
      · subst x
        simp [d, hy]
      · simp [hxy]
  have hn : ‖Cᴴ * C‖ ≤ 1 := by
    rw [hd, Matrix.l2_opNorm_diagonal]
    exact (pi_norm_le_iff_of_nonneg zero_le_one).2 fun y => by
      dsimp [d]
      split <;> simp
  rw [Matrix.l2_opNorm_conjTranspose_mul_self] at hn
  nlinarith [norm_nonneg C]

end PXP


open Set
open scoped Classical Matrix.Norms.L2Operator

noncomputable section
namespace PXP

variable {I : Type*} [Fintype I] [DecidableEq I]

/-- A locality bound from a sequence of cut Hamiltonians. A boundary commutator increases
the support radius by at most two and has norm bounded by the total boundary strength. -/
theorem local_conjugation_bound (H : Matrix I I ℂ)
    (Y : ℕ → Matrix I I ℂ) (supported : ℕ → Matrix I I ℂ → Prop) (N : ℕ)
    (T C : ℝ) (hC : 0 ≤ C) (hH : ‖H‖ ≤ 2 * (N : ℝ) + 1)
    (hY : ∀ n ≤ N, ‖Y n‖ ≤ 2 * (n : ℝ) + 1)
    (hboundary : ∀ n < N, ∀ A, supported n A → ∀ u ∈ Icc (0 : ℝ) T,
      let B := matrixConjugation (Y n) u A
      let D := operatorCommutator (Y n - H) B
      supported (min N (n + 2)) D ∧ ‖D‖ ≤ C * ‖B‖) :
    ∀ n ≤ N, ∀ A, supported n A → ∀ t ∈ Icc (0 : ℝ) T,
      ‖matrixConjugation H t A‖ ≤ Real.exp ((4 * (n : ℝ) + 2 + C * Real.exp (8 * T)) * t) * ‖A‖ := by
  let K := C * Real.exp (8 * T)
  let R (n : ℕ) : ℝ := 4 * (n : ℝ) + 2
  have hK : 0 ≤ K := mul_nonneg hC (Real.exp_nonneg _)
  suffices h : ∀ (d n : ℕ), N - n = d → n ≤ N → ∀ A, supported n A →
      ∀ t ∈ Icc (0 : ℝ) T, ‖matrixConjugation H t A‖ ≤ Real.exp ((R n + K) * t) * ‖A‖ by
    intro n hn A ha t ht
    exact h (N - n) n rfl hn A ha t ht
  intro d
  induction d using Nat.strong_induction_on with
  | h d ih =>
    intro n hd hn A ha t ht
    have ht0 := ht.1
    by_cases heq : n = N
    · subst n
      refine (matrixConjugation_norm_le H A ht0).trans ?_
      apply mul_le_mul_of_nonneg_right _ (norm_nonneg _)
      rw [Real.exp_le_exp]
      exact mul_le_mul_of_nonneg_right (by dsimp [R]; linarith) ht0
    have hnN : n < N := lt_of_le_of_ne hn heq
    let m := min N (n + 2)
    have hmn : n < m := by dsimp [m]; omega
    have hmN : m ≤ N := min_le_left _ _
    have hmd : N - m < d := by omega
    have hR : R m ≤ R n + 8 := by
      have hm : m ≤ n + 2 := min_le_right _ _
      have hm' : (m : ℝ) ≤ (n : ℝ) + 2 := by exact_mod_cast hm
      dsimp [R]
      linarith
    have hcut (u : ℝ) (hu : 0 ≤ u) :
        ‖matrixConjugation (Y n) u A‖ ≤ Real.exp (R n * u) * ‖A‖ := by
      refine (matrixConjugation_norm_le (Y n) A hu).trans ?_
      apply mul_le_mul_of_nonneg_right _ (norm_nonneg _)
      rw [Real.exp_le_exp]
      have hy := hY n hn
      exact mul_le_mul_of_nonneg_right (by dsimp [R]; linarith) hu
    let b (u : ℝ) := Real.exp (R n * t) * (Real.exp (K * t) - Real.exp (K * (t - u))) * ‖A‖
    let b' (u : ℝ) := Real.exp (R n * t) * (K * Real.exp (K * (t - u))) * ‖A‖
    have hb (u : ℝ) : HasDerivAt b (b' u) u := by
      have hu : HasDerivAt (fun v : ℝ => t - v) (-1 : ℝ) u := by
        simpa using! (hasDerivAt_const u t).sub (hasDerivAt_id u)
      have he := (hu.const_mul K).exp
      have hd := ((hasDerivAt_const u (Real.exp (K * t))).sub he).const_mul (Real.exp (R n * t))
      convert hd.mul_const ‖A‖ using 1
      dsimp [b']
      ring
    have hdiff : ‖matrixConjugation (Y n) t A - matrixConjugation H t A‖ ≤ b t := by
      refine matrixConjugation_diff_le H (Y n) A ht0 b b' (by simp [b]) hb ?_
      intro u hu
      let D := operatorCommutator (Y n - H) (matrixConjugation (Y n) u A)
      let v := t - u
      have hv0 : 0 ≤ v := sub_nonneg.mpr hu.2.le
      have hvT : v ≤ T := by dsimp [v]; linarith [hu.1, ht.2]
      obtain ⟨hD, hDn⟩ := hboundary n hnN A ha u ⟨hu.1, hu.2.le.trans ht.2⟩
      have hfactor : Real.exp ((R m + K) * v) * Real.exp (R n * u) ≤
          Real.exp (8 * T) * (Real.exp (R n * t) * Real.exp (K * v)) := by
        rw [← Real.exp_add, ← Real.exp_add, ← Real.exp_add, Real.exp_le_exp]
        have hR' := mul_le_mul_of_nonneg_right hR hv0
        dsimp [v] at hR' ⊢
        dsimp [v] at hvT
        nlinarith
      calc
        ‖matrixConjugation H v D‖ ≤ Real.exp ((R m + K) * v) * ‖D‖ :=
          ih (N - m) hmd m rfl hmN D hD v ⟨hv0, hvT⟩
        _ ≤ Real.exp ((R m + K) * v) * (C * (Real.exp (R n * u) * ‖A‖)) :=
          mul_le_mul_of_nonneg_left
            (hDn.trans (mul_le_mul_of_nonneg_left (hcut u hu.1) hC))
            (Real.exp_nonneg _)
        _ = C * (Real.exp ((R m + K) * v) * Real.exp (R n * u)) * ‖A‖ := by ring
        _ ≤ C * (Real.exp (8 * T) * (Real.exp (R n * t) * Real.exp (K * v))) * ‖A‖ :=
          mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left hfactor hC) (norm_nonneg _)
        _ = b' u := by dsimp [b', K, v]; ring
    calc
      ‖matrixConjugation H t A‖ ≤
          ‖matrixConjugation (Y n) t A‖ +
            ‖matrixConjugation (Y n) t A - matrixConjugation H t A‖ := by
        rw [norm_sub_rev]
        exact norm_le_insert' _ _
      _ ≤ Real.exp (R n * t) * ‖A‖ + b t :=
        add_le_add (hcut t ht0) hdiff
      _ = _ := by
        simp only [b, sub_self, mul_zero, Real.exp_zero, add_mul, Real.exp_add]
        ring

end PXP


open scoped Classical

namespace PXP

variable {L : ℕ}

def shiftSite (j : Site L) (k : ℤ) : Site L :=
  ⟨(((j.val : ℤ) + k) % (L : ℤ)).toNat, by
    have hL : (0 : ℤ) < L := by exact_mod_cast Nat.zero_lt_of_lt j.isLt
    have hm := Int.emod_lt_of_pos ((j.val : ℤ) + k) hL
    have hz := Int.emod_nonneg ((j.val : ℤ) + k) (ne_of_gt hL)
    omega⟩

theorem shiftSite_value (j : Site L) (k : ℤ) :
    ((shiftSite j k).val : ℤ) = ((j.val : ℤ) + k) % (L : ℤ) := by
  apply Int.toNat_of_nonneg
  exact Int.emod_nonneg _ (by exact_mod_cast Nat.ne_zero_of_lt j.isLt)

@[simp] theorem shiftSite_zero (j : Site L) : shiftSite j 0 = j := by
  apply Fin.ext
  have hh := shiftSite_value j 0
  have hL : (j.val : ℤ) < L := by exact_mod_cast j.isLt
  rw [add_zero, Int.emod_eq_of_lt (by positivity) hL] at hh
  exact_mod_cast hh

theorem shiftSite_shiftSite (j : Site L) (a b : ℤ) :
    shiftSite (shiftSite j a) b = shiftSite j (a + b) := by
  apply Fin.ext
  have hh : ((shiftSite (shiftSite j a) b).val : ℤ) = (shiftSite j (a + b)).val := by
    simp only [shiftSite_value, Int.emod_add_emod, add_assoc]
  exact_mod_cast hh

theorem next_shiftSite (j : Site L) (a : ℤ) : next (shiftSite j a) = shiftSite j (a + 1) := by
  have hn (k : Site L) : next k = shiftSite k 1 := by
    apply Fin.ext
    have hh := shiftSite_value k 1
    have h : ((next k).val : ℤ) = (shiftSite k 1).val := by
      simpa only [next, Int.natCast_mod, Nat.cast_add, Nat.cast_one] using hh.symm
    exact_mod_cast h
  rw [hn, shiftSite_shiftSite]

theorem previous_shiftSite (j : Site L) (a : ℤ) :
    previous (shiftSite j a) = shiftSite j (a - 1) := by
  have hn : next (shiftSite j (a - 1)) = shiftSite j a := by
    rw [next_shiftSite, sub_add_cancel]
  rw [← hn, previous_next_site]

def ringWindow (j : Site L) (r : ℕ) : Finset (Site L) :=
  (Finset.Icc (-(r : ℤ)) (r : ℤ)).image (shiftSite j)

theorem mem_ringWindow {j i : Site L} {r : ℕ} :
    i ∈ ringWindow j r ↔ ∃ k : ℤ, -(r : ℤ) ≤ k ∧ k ≤ r ∧ shiftSite j k = i := by
  simp only [ringWindow, Finset.mem_image, Finset.mem_Icc, and_assoc]

theorem ringWindow_mono (j : Site L) {r s : ℕ} (h : r ≤ s) :
    ringWindow j r ⊆ ringWindow j s := by
  intro i hi
  obtain ⟨k, hklo, hkhi, hi⟩ := mem_ringWindow.mp hi
  have hs : (r : ℤ) ≤ s := by exact_mod_cast h
  exact mem_ringWindow.mpr ⟨k, by omega, by omega, hi⟩

theorem card_ringWindow_le (j : Site L) (r : ℕ) : (ringWindow j r).card ≤ 2 * r + 1 := by
  unfold ringWindow
  refine Finset.card_image_le.trans ?_
  rw [Int.card_Icc]
  omega

theorem mem_ringWindow_of_distance {j i : Site L} {r : ℕ} (h : ringDistance j i ≤ r) :
    i ∈ ringWindow j r := by
  have hi : (i.val : ℤ) < L := by exact_mod_cast i.isLt
  have hj : (j.val : ℤ) < L := by exact_mod_cast j.isLt
  have himod : (i.val : ℤ) % (L : ℤ) = i.val :=
    Int.emod_eq_of_lt (by positivity) hi
  have hpos : shiftSite j ((i.val : ℤ) - j.val) = i := by
    apply Fin.ext
    have he := shiftSite_value j ((i.val : ℤ) - j.val)
    rw [show (j.val : ℤ) + (i.val - j.val) = i.val by omega, himod] at he
    exact_mod_cast he
  by_cases hd : Nat.dist j.val i.val ≤ r
  · exact mem_ringWindow.mpr ⟨(i.val : ℤ) - j.val, by unfold Nat.dist at hd; omega,
      by unfold Nat.dist at hd; omega, hpos⟩
  · have hs : L - Nat.dist j.val i.val ≤ r := by
      unfold ringDistance at h
      omega
    by_cases hji : j.val ≤ i.val
    · rw [Nat.dist_eq_sub_of_le hji] at hs
      let k : ℤ := (i.val : ℤ) - j.val - L
      refine mem_ringWindow.mpr ⟨k, by dsimp [k]; omega, by dsimp [k]; omega, ?_⟩
      apply Fin.ext
      have he := shiftSite_value j k
      rw [show (j.val : ℤ) + k = (i.val : ℤ) - L by dsimp [k]; ring,
        Int.sub_emod, Int.emod_self, sub_zero, Int.emod_emod, himod] at he
      exact_mod_cast he
    · rw [Nat.dist_eq_sub_of_le_right (by omega : i.val ≤ j.val)] at hs
      let k : ℤ := (i.val : ℤ) - j.val + L
      refine mem_ringWindow.mpr ⟨k, by dsimp [k]; omega, by dsimp [k]; omega, ?_⟩
      apply Fin.ext
      have he := shiftSite_value j k
      rw [show (j.val : ℤ) + k = (i.val : ℤ) + L by dsimp [k]; ring,
        Int.add_emod_right, himod] at he
      exact_mod_cast he

theorem ringWindow_eq_univ (j : Site L) {r : ℕ} (hLr : L ≤ r) :
    ringWindow j r = Finset.univ := by
  apply Finset.eq_univ_of_forall
  intro i
  apply mem_ringWindow_of_distance
  have hi := i.isLt
  have hj := j.isLt
  unfold ringDistance Nat.dist
  omega

theorem flipSupport_subset_ringWindow_succ {j i : Site L} {r : ℕ}
    (hi : i ∈ ringWindow j r) : flipSupport i ⊆ ringWindow j (r + 1) := by
  obtain ⟨k, hlo, hhi, rfl⟩ := mem_ringWindow.mp hi
  intro a ha
  simp only [flipSupport, Finset.mem_insert, Finset.mem_singleton] at ha
  rcases ha with rfl | rfl | rfl
  · exact mem_ringWindow.mpr ⟨k - 1, by omega, by omega, (previous_shiftSite j k).symm⟩
  · exact mem_ringWindow.mpr ⟨k, by omega, by omega, rfl⟩
  · exact mem_ringWindow.mpr ⟨k + 1, by omega, by omega, (next_shiftSite j k).symm⟩

theorem flipSupport_disjoint_ringWindow {j i : Site L} {r : ℕ}
    (hi : i ∉ ringWindow j (r + 1)) : Disjoint (flipSupport i) (ringWindow j r) := by
  refine Finset.disjoint_left.mpr fun a ha hw => hi ?_
  have hs := flipSupport_subset_ringWindow_succ hw
  apply hs
  simp only [flipSupport, Finset.mem_insert, Finset.mem_singleton] at ha ⊢
  rcases ha with rfl | rfl | rfl
  · exact Or.inr (Or.inr (next_previous_site i).symm)
  · exact Or.inr (Or.inl rfl)
  · exact Or.inl (previous_next_site i).symm

def windowInterior (j : Site L) : ℕ → Finset (Site L)
  | 0 => ∅
  | r + 1 => ringWindow j r

def windowBoundary (j : Site L) (r : ℕ) : Finset (Site L) :=
  ringWindow j (r + 1) \ windowInterior j r

theorem windowInterior_subset (j : Site L) (r : ℕ) :
    windowInterior j r ⊆ ringWindow j (r + 1) := by
  cases r with
  | zero => exact Finset.empty_subset _
  | succ n => exact ringWindow_mono j (by omega : n ≤ n + 1 + 1)

theorem flipSupport_subset_of_mem_interior {j i : Site L} {r : ℕ}
    (hi : i ∈ windowInterior j r) : flipSupport i ⊆ ringWindow j r := by
  cases r with
  | zero => simp [windowInterior] at hi
  | succ n => exact flipSupport_subset_ringWindow_succ hi

theorem card_windowInterior_le (j : Site L) (r : ℕ) :
    (windowInterior j r).card ≤ 2 * r + 1 := by
  cases r with
  | zero => simp [windowInterior]
  | succ n => exact (card_ringWindow_le j n).trans (by omega)

private theorem card_ringWindow_shell_le (j : Site L) (r : ℕ) :
    (ringWindow j (r + 1) \ ringWindow j r).card ≤ 2 := by
  let edges : Finset (Site L) := {shiftSite j (-((r + 1 : ℕ) : ℤ)), shiftSite j (r + 1 : ℤ)}
  have hsub : ringWindow j (r + 1) \ ringWindow j r ⊆ edges := by
    intro i hi
    obtain ⟨hlarge, hsmall⟩ := Finset.mem_sdiff.mp hi
    obtain ⟨k, hklo, hkhi, rfl⟩ := mem_ringWindow.mp hlarge
    have hk : k = -((r + 1 : ℕ) : ℤ) ∨ k = (r + 1 : ℤ) := by
      by_contra h
      exact hsmall (mem_ringWindow.mpr ⟨k, by omega, by omega, rfl⟩)
    rcases hk with rfl | rfl <;> simp [edges]
  exact (Finset.card_le_card hsub).trans Finset.card_le_two

theorem card_windowBoundary_le (j : Site L) (r : ℕ) : (windowBoundary j r).card ≤ 4 := by
  cases r with
  | zero =>
    simpa [windowBoundary, windowInterior] using (card_ringWindow_le j 1).trans (by decide : 3 ≤ 4)
  | succ n =>
    let outer := ringWindow j (n + 2) \ ringWindow j (n + 1)
    let inner := ringWindow j (n + 1) \ ringWindow j n
    have hsub : windowBoundary j (n + 1) ⊆ outer ∪ inner := by
      intro i hi
      obtain ⟨hlarge, hsmall⟩ := Finset.mem_sdiff.mp hi
      by_cases hmid : i ∈ ringWindow j (n + 1)
      · exact Finset.mem_union_right _ (Finset.mem_sdiff.mpr ⟨hmid, hsmall⟩)
      · exact Finset.mem_union_left _ (Finset.mem_sdiff.mpr ⟨hlarge, hmid⟩)
    calc
      _ ≤ (outer ∪ inner).card := Finset.card_le_card hsub
      _ ≤ outer.card + inner.card := Finset.card_union_le _ _
      _ ≤ 2 + 2 := Nat.add_le_add (card_ringWindow_shell_le j (n + 1)) (card_ringWindow_shell_le j n)

end PXP


open Set
open scoped Classical Matrix.Norms.L2Operator

noncomputable section
namespace PXP

variable {L : ℕ}

private theorem conjugation_mem_ringWindow {j : Site L} {n : ℕ}
    {X A : Matrix (Configuration L) (Configuration L) ℂ}
    (hx : X ∈ PXPRegion.regionAlgebra (ringWindow j n))
    (ha : A ∈ PXPRegion.regionAlgebra (ringWindow j n)) (t : ℝ) :
    matrixConjugation X t A ∈ PXPRegion.regionAlgebra (ringWindow j n) :=
  matrixConjugation_exp_mem (I := Configuration L)
    (S := PXPRegion.regionAlgebra (ringWindow j n)) X A hx ha t

set_option maxHeartbeats 1500000 in
theorem fullPXP_local_conjugation_bound (hL : 2 ≤ L) (σ : ℝ) (hσ : ‖σ‖ ≤ 1)
    (j : Site L) (r : ℕ) (T : ℝ) (A : Matrix (Configuration L) (Configuration L) ℂ)
    (hA : A ∈ PXPRegion.regionAlgebra (ringWindow j r)) (t : ℝ) (ht : t ∈ Icc (0 : ℝ) T) :
    ‖matrixConjugation (σ • fullPXP L) t A‖ ≤
      Real.exp ((4 * (r : ℝ) + 2 + 8 * Real.exp (8 * T)) * t) * ‖A‖ := by
  let F (i : Site L) := σ • fullFlipTerm i
  let H := σ • fullPXP L
  let N := max L r
  let Y (n : ℕ) := ∑ i ∈ windowInterior j n, F i
  let supported (n : ℕ) (B : Matrix (Configuration L) (Configuration L) ℂ) : Prop :=
    B ∈ PXPRegion.regionAlgebra (ringWindow j n)
  have hN : L ≤ N := le_max_left _ _
  have hH : H = ∑ i : Site L, F i := by simp [H, F, fullPXP, Finset.smul_sum]
  have hFnorm (i : Site L) : ‖F i‖ ≤ 1 := by
    change ‖σ • fullFlipTerm i‖ ≤ 1
    rw [norm_smul]
    simpa using mul_le_mul hσ (fullFlipTerm_norm_le hL i) (norm_nonneg _) zero_le_one
  have hFregion (i : Site L) {S : Finset (Site L)} (hi : flipSupport i ⊆ S) :
      F i ∈ PXPRegion.regionAlgebra S :=
    (PXPRegion.regionAlgebra S).smul_mem
      (PXPRegion.regionAlgebra_mono hi (fullFlipTerm_in_region i)) (σ : ℂ)
  have hsum (S : Finset (Site L)) : ‖∑ i ∈ S, F i‖ ≤ S.card := calc
    _ ≤ ∑ i ∈ S, ‖F i‖ := norm_sum_le _ _
    _ ≤ ∑ _i ∈ S, (1 : ℝ) := Finset.sum_le_sum fun i _ => hFnorm i
    _ = _ := by simp
  have hglobal : ‖H‖ ≤ 2 * (N : ℝ) + 1 := by
    rw [hH]
    have h := hsum (Finset.univ : Finset (Site L))
    simp only [Finset.card_univ, Fintype.card_fin] at h
    have h' : (L : ℝ) ≤ N := by exact_mod_cast hN
    linarith
  have hlocal (n : ℕ) (_ : n ≤ N) : ‖Y n‖ ≤ 2 * (n : ℝ) + 1 := by
    have hcard := card_windowInterior_le j n
    have hcard' : ((windowInterior j n).card : ℝ) ≤ 2 * (n : ℝ) + 1 := by exact_mod_cast hcard
    exact (hsum _).trans hcard'
  have hboundary (n : ℕ) (_ : n < N) (Z : Matrix (Configuration L) (Configuration L) ℂ)
      (hZ : supported n Z) (u : ℝ) (_ : u ∈ Icc (0 : ℝ) T) :
      let B := matrixConjugation (Y n) u Z
      let D := operatorCommutator (Y n - H) B
      supported (min N (n + 2)) D ∧ ‖D‖ ≤ 8 * ‖B‖ := by
    let B := matrixConjugation (Y n) u Z
    let S := ringWindow j (n + 1)
    let W := windowBoundary j n
    let outside := Finset.univ \ S
    have hY : supported n (Y n) := by
      apply (PXPRegion.regionAlgebra (ringWindow j n)).sum_mem
      intro i hi
      exact hFregion i (flipSupport_subset_of_mem_interior hi)
    have hB : B ∈ PXPRegion.regionAlgebra (ringWindow j n) :=
      conjugation_mem_ringWindow (j := j) (n := n) hY hZ u
    have hsplit : H = (∑ i ∈ outside, F i) + (∑ i ∈ W, F i) + Y n := by
      rw [hH, add_assoc]
      have hs₁ := Finset.sum_sdiff (f := F) (windowInterior_subset j n)
      have hs₂ := Finset.sum_sdiff (f := F) (Finset.subset_univ S)
      rw [show (∑ i ∈ W, F i) + Y n = ∑ i ∈ S, F i from hs₁, ← hs₂]
    have hdiff : Y n - H = (∑ i ∈ outside, -F i) + ∑ i ∈ W, -F i := by
      rw [hsplit, Finset.sum_neg_distrib, Finset.sum_neg_distrib]
      abel
    have hOutside : ∑ i ∈ outside, operatorCommutator (-F i) B = 0 := by
      apply Finset.sum_eq_zero
      intro i hi
      have hi' : i ∉ S := (Finset.mem_sdiff.mp hi).2
      have hcomm := PXPRegion.regionAlgebra_commute_of_disjoint
        (flipSupport_disjoint_ringWindow hi') (hFregion i (by rfl)) hB
      exact sub_eq_zero.mpr hcomm.neg_left.eq
    have heq : operatorCommutator (Y n - H) B =
        ∑ i ∈ W, operatorCommutator (-F i) B := by
      rw [hdiff, operatorCommutator_add_left, operatorCommutator_sum_left,
        operatorCommutator_sum_left, hOutside, zero_add]
    change supported (min N (n + 2)) (operatorCommutator (Y n - H) B) ∧
      ‖operatorCommutator (Y n - H) B‖ ≤ 8 * ‖B‖
    rw [heq]
    constructor
    · by_cases hm : n + 2 ≤ N
      · rw [min_eq_right hm]
        let alg := PXPRegion.regionAlgebra (ringWindow j (n + 2)) (σ := Bool)
        have hBB : B ∈ alg := PXPRegion.regionAlgebra_mono (ringWindow_mono j (by omega)) hB
        apply alg.sum_mem
        intro i hi
        have hiS := (Finset.mem_sdiff.mp hi).1
        have hFi : F i ∈ alg := hFregion i (flipSupport_subset_ringWindow_succ hiS)
        exact alg.sub_mem (alg.mul_mem (alg.neg_mem hFi) hBB) (alg.mul_mem hBB (alg.neg_mem hFi))
      · rw [min_eq_left (by omega : N ≤ n + 2)]
        change _ ∈ PXPRegion.regionAlgebra (ringWindow j N)
        rw [ringWindow_eq_univ j hN]
        exact PXPRegion.regionAlgebra_univ _
    · have hc : (W.card : ℝ) ≤ 4 := by exact_mod_cast card_windowBoundary_le j n
      calc
        _ ≤ ∑ i ∈ W, ‖operatorCommutator (-F i) B‖ := norm_sum_le _ _
        _ ≤ ∑ _i ∈ W, 2 * ‖B‖ := by
          apply Finset.sum_le_sum
          intro i _
          have hi : ‖-F i‖ ≤ 1 := by simpa only [norm_neg] using hFnorm i
          calc
            _ ≤ (2 * ‖-F i‖) * ‖B‖ := operatorCommutator_norm_le (-F i) B
            _ ≤ 2 * ‖B‖ := by nlinarith [mul_le_mul_of_nonneg_right hi (norm_nonneg B)]
        _ = (W.card : ℝ) * (2 * ‖B‖) := by simp [nsmul_eq_mul]
        _ ≤ 4 * (2 * ‖B‖) := mul_le_mul_of_nonneg_right hc (by positivity)
        _ = _ := by ring
  exact local_conjugation_bound H Y supported N T 8 (by norm_num) hglobal hlocal hboundary
    r (le_max_right _ _) A hA t ht

theorem deformation_conjugation_bound (hL : 2 ≤ L) (σ : ℝ) (hσ : ‖σ‖ ≤ 1)
    (r : ℕ) (terms : Interaction L) (ha : IsAdmissible r terms) {t T : ℝ}
    (ht : t ∈ Icc (0 : ℝ) T) :
    ‖matrixConjugation (σ • fullPXP L) t (deformation terms)‖ ≤
      Real.exp ((4 * (r : ℝ) + 2 + 8 * Real.exp (8 * T)) * t) * ((L : ℝ) * interactionNorm terms) := by
  let H := σ • fullPXP L
  let K := Real.exp ((4 * (r : ℝ) + 2 + 8 * Real.exp (8 * T)) * t)
  have hl (S : Finset (Site L)) : ‖matrixConjugation H t (onChain (terms S))‖ ≤ K * ‖terms S‖ := by
    by_cases hs : S.Nonempty ∧ HasDiameterAtMost S r
    · obtain ⟨⟨i, hi⟩, hd⟩ := hs
      have hsub : S ⊆ ringWindow i r :=
        fun j hj => mem_ringWindow_of_distance (hd i hi j hj)
      have hregion := PXPRegion.regionAlgebra_mono hsub (onChain_in_region S (terms S))
      exact (fullPXP_local_conjugation_bound hL σ hσ i r T _ hregion t ht).trans
        (mul_le_mul_of_nonneg_left (norm_onChain_le _) (Real.exp_nonneg _))
    · have hz : terms S = 0 := ha.2.1 S (by
        simpa only [not_and_or, Finset.not_nonempty_iff_eq_empty] using hs)
      have hz' : onChain (0 : Matrix (LocalConfiguration S) (LocalConfiguration S) ℂ) = 0 := by
        ext x y
        simp [onChain]
      rw [hz, hz']
      simp [matrixConjugation]
  have he : matrixConjugation H t (deformation terms) =
      ∑ S, matrixConjugation H t (onChain (terms S)) := by
    simp only [matrixConjugation, deformation, Finset.mul_sum, Finset.sum_mul]
  calc
    _ ≤ ∑ S, ‖matrixConjugation H t (onChain (terms S))‖ := by
      change ‖matrixConjugation H t (deformation terms)‖ ≤ _
      rw [he]
      exact norm_sum_le _ _
    _ ≤ ∑ S, K * ‖terms S‖ := Finset.sum_le_sum fun S _ => hl S
    _ = K * ∑ S, ‖terms S‖ := by rw [Finset.mul_sum]
    _ ≤ _ := mul_le_mul_of_nonneg_left (sum_local_norms_le terms (ha.2.1 ∅ (Or.inl rfl)))
      (Real.exp_nonneg _)

end PXP


open Matrix
open scoped Classical Matrix.Norms.L2Operator

noncomputable section
namespace PXP

variable {L : ℕ}

abbrev FullMatrix (L : ℕ) := Matrix (Configuration L) (Configuration L) ℂ

def restrictBlockade (A : FullMatrix L) : BlockadedMatrix L :=
  A.submatrix Subtype.val Subtype.val

theorem preservesBlockade_add {A B : FullMatrix L} (hA : PreservesBlockade A)
    (hB : PreservesBlockade B) : PreservesBlockade (A + B) := by
  intro x y hx
  rw [Matrix.add_apply, hA x y hx, hB x y hx, add_zero]

theorem preservesBlockade_mul {A B : FullMatrix L} (hA : PreservesBlockade A)
    (hB : PreservesBlockade B) : PreservesBlockade (A * B) := by
  intro x y hx
  rw [Matrix.mul_apply]
  apply Finset.sum_eq_zero
  intro z _
  by_cases hz : Blockaded z
  · simpa only [zero_mul] using congrArg (· * B z y.val) (hA x ⟨z, hz⟩ hx)
  · rw [hB z y hz, mul_zero]

theorem preservesBlockade_smul {A : FullMatrix L} (hA : PreservesBlockade A)
    (c : ℂ) : PreservesBlockade (c • A) := by
  intro x y hx
  rw [Matrix.smul_apply, hA x y hx, smul_zero]

private theorem preservesBlockade_one : PreservesBlockade (1 : FullMatrix L) := by
  intro x y hx
  exact Matrix.one_apply_ne (fun h => hx (h.symm ▸ y.property))

theorem preservesBlockade_pow {A : FullMatrix L} (hA : PreservesBlockade A) (n : ℕ) :
    PreservesBlockade (A ^ n) := by
  induction n with
  | zero => simpa only [pow_zero] using preservesBlockade_one
  | succ n ih => rw [pow_succ]; exact preservesBlockade_mul ih hA

theorem restrictBlockade_mul (A : FullMatrix L) {B : FullMatrix L} (hB : PreservesBlockade B) :
    restrictBlockade (A * B) = restrictBlockade A * restrictBlockade B := by
  ext x y
  simp only [restrictBlockade, Matrix.submatrix_apply, Matrix.mul_apply]
  let f (z : Configuration L) := A x.val z * B z y.val
  change ∑ z : Configuration L, f z = ∑ z : BlockadedConfiguration L, f z.val
  have hsub := Finset.sum_subtype_eq_sum_filter (s := (Finset.univ : Finset (Configuration L)))
    (p := Blockaded) f
  simp only [Finset.subtype_univ] at hsub
  rw [hsub, Finset.sum_filter]
  apply Finset.sum_congr rfl
  intro z _
  by_cases hz : Blockaded z
  · rw [ite_eq_left hz]
  · simp [hz, f, hB z y hz]

@[simp] theorem restrictBlockade_smul (A : FullMatrix L) (c : ℂ) :
    restrictBlockade (c • A) = c • restrictBlockade A := rfl

@[simp] theorem restrictBlockade_one : restrictBlockade (1 : FullMatrix L) = 1 := by
  ext x y
  simp [restrictBlockade, Matrix.one_apply, Subtype.val_inj]

theorem restrictBlockade_pow {A : FullMatrix L} (hA : PreservesBlockade A) (n : ℕ) :
    restrictBlockade (A ^ n) = (restrictBlockade A) ^ n := by
  induction n with
  | zero => simp
  | succ n ih => simp only [pow_succ, restrictBlockade_mul _ hA, ih]

theorem preservesBlockade_exp {A : FullMatrix L} (hA : PreservesBlockade A) :
    PreservesBlockade (NormedSpace.exp A) := by
  intro x y hx
  let e : FullMatrix L →+ ℂ := ⟨⟨fun B => B x y.val, rfl⟩, fun _ _ => rfl⟩
  have hs := (NormedSpace.exp_series_hasSum_exp' (𝕂 := ℂ) A).map e
    (continuous_id.matrix_elem x y.val)
  change HasSum (fun n : ℕ => e ((↑n.factorial : ℂ)⁻¹ • A ^ n))
    (e (NormedSpace.exp A)) at hs
  have hz : (fun n : ℕ => e ((↑n.factorial : ℂ)⁻¹ • A ^ n)) = fun _ => 0 := by
    funext n
    change ((↑n.factorial : ℂ)⁻¹ • A ^ n) x y.val = 0
    exact preservesBlockade_smul (preservesBlockade_pow hA n) _ x y hx
  rw [hz] at hs
  exact hs.unique hasSum_zero

theorem restrictBlockade_exp {A : FullMatrix L} (hA : PreservesBlockade A) :
    restrictBlockade (NormedSpace.exp A) = NormedSpace.exp (restrictBlockade A) := by
  ext x y
  let ef : FullMatrix L →+ ℂ := ⟨⟨fun B => B x.val y.val, rfl⟩, fun _ _ => rfl⟩
  let eb : BlockadedMatrix L →+ ℂ := ⟨⟨fun B => B x y, rfl⟩, fun _ _ => rfl⟩
  have hf := (NormedSpace.exp_series_hasSum_exp' (𝕂 := ℂ) A).map ef
    (continuous_id.matrix_elem x.val y.val)
  have hb := (NormedSpace.exp_series_hasSum_exp' (𝕂 := ℂ) (restrictBlockade A)).map eb
    (continuous_id.matrix_elem x y)
  change HasSum (fun n : ℕ => ef ((↑n.factorial : ℂ)⁻¹ • A ^ n))
    (ef (NormedSpace.exp A)) at hf
  have he : (fun n : ℕ => ef ((↑n.factorial : ℂ)⁻¹ • A ^ n)) =
      fun n : ℕ => eb ((↑n.factorial : ℂ)⁻¹ • restrictBlockade A ^ n) := by
    funext n
    change (restrictBlockade ((↑n.factorial : ℂ)⁻¹ • A ^ n)) x y =
      ((↑n.factorial : ℂ)⁻¹ • restrictBlockade A ^ n) x y
    rw [restrictBlockade_smul, restrictBlockade_pow hA]
  rw [he] at hf
  exact hf.unique hb

theorem restrictBlockade_norm_le (A : FullMatrix L) : ‖restrictBlockade A‖ ≤ ‖A‖ := by
  let e : BlockadedConfiguration L ↪ Configuration L := ⟨Subtype.val, Subtype.val_injective⟩
  exact norm_compress_le e A

theorem restrictBlockade_conjugation {A B : FullMatrix L} (hA : PreservesBlockade A)
    (hB : PreservesBlockade B) (t : ℝ) :
    restrictBlockade (matrixConjugation A t B) =
      matrixConjugation (restrictBlockade A) t (restrictBlockade B) := by
  have h (u : ℝ) : PreservesBlockade (u • A) := preservesBlockade_smul hA (u : ℂ)
  unfold matrixConjugation matrixFlow
  rw [restrictBlockade_mul _ (preservesBlockade_exp (h (-t))), restrictBlockade_mul _ hB,
    restrictBlockade_exp (h t), restrictBlockade_exp (h (-t))]
  rfl

theorem hPXP_local_perturbation_bound (hL : 2 ≤ L) (σ : ℝ) (hσ : ‖σ‖ ≤ 1)
    (r : ℕ) (terms : Interaction L) (ha : IsAdmissible r terms) {t T : ℝ}
    (ht : t ∈ Set.Icc (0 : ℝ) T) :
    ‖matrixConjugation (σ • hPXP L) t (restrictBlockade (deformation terms))‖ ≤
      Real.exp ((4 * (r : ℝ) + 2 + 8 * Real.exp (8 * T)) * t) * ((L : ℝ) * interactionNorm terms) := by
  have hp : PreservesBlockade (σ • fullPXP L) :=
    preservesBlockade_smul (fullPXP_preservesBlockade hL) (σ : ℂ)
  have hr : restrictBlockade (σ • fullPXP L) = σ • hPXP L :=
    congrArg (σ • ·) (fullPXP_restricts hL)
  rw [← hr, ← restrictBlockade_conjugation hp ha.2.2 t]
  exact (restrictBlockade_norm_le _).trans (deformation_conjugation_bound hL σ hσ r terms ha ht)

def localImaginaryFactor (r : ℕ) (s : ℝ) : ℝ :=
  Real.exp ((4 * (r : ℝ) + 2 + 8 * Real.exp (8 * s)) * s)

theorem parent_neel_imaginary_comparison (hL : 2 ≤ L) (r : ℕ) (terms : Interaction L)
    (ha : IsAdmissible r terms) (σ : ℝ) (hσ : ‖σ‖ ≤ 1) (s : ℝ) (hs : 0 ≤ s) :
    ‖WithLp.toLp 2 ((matrixFlow (σ • hPXP L) s).mulVec (neel L 0))‖ ≤
      Real.exp (s * (L : ℝ) * (localImaginaryFactor r s * interactionNorm terms)) *
        ‖WithLp.toLp 2 ((matrixFlow (σ • parent terms) s).mulVec (neel L 0))‖ := by
  let X := σ • hPXP L
  let V := restrictBlockade (deformation terms)
  let K := localImaginaryFactor r s * ((L : ℝ) * interactionNorm terms)
  have hsum : 0 ≤ (L : ℝ) * interactionNorm terms :=
    (Finset.sum_nonneg fun B _ => norm_nonneg (terms B)).trans
      (sum_local_norms_le terms (ha.2.1 ∅ (Or.inl rfl)))
  have hK (u : ℝ) (hu : u ∈ Set.Icc (0 : ℝ) s) :
      ‖matrixConjugation X u (σ • V)‖ ≤ K := by
    have he : matrixConjugation X u (σ • V) = σ • matrixConjugation X u V := by
      simp only [matrixConjugation, Matrix.mul_smul, Matrix.smul_mul]
    rw [he, norm_smul, mul_comm]
    refine (mul_le_of_le_one_right (norm_nonneg _) hσ).trans ?_
    refine (hPXP_local_perturbation_bound hL σ hσ r terms ha hu).trans ?_
    apply mul_le_mul_of_nonneg_right _ hsum
    rw [localImaginaryFactor, Real.exp_le_exp]
    exact mul_le_mul_of_nonneg_left hu.2 (by positivity)
  let v : EuclideanSpace ℂ (BlockadedConfiguration L) := WithLp.toLp 2 (neel L 0)
  have h := imaginary_vector_norm_comparison X (σ • V) v s K hs hK
  have hX : X + σ • V = σ • parent terms := by
    simp only [parent, smul_add, X, V, restrictBlockade]
  have he : K * s = s * (L : ℝ) * (localImaginaryFactor r s * interactionNorm terms) := by
    dsimp [K]
    ring
  rw [hX, he] at h
  exact h

end PXP


open Matrix
open scoped Classical Matrix.Norms.L2Operator

noncomputable section
namespace PXP

variable {L : ℕ}

def evenNeel (hL : Even L) : BlockadedConfiguration L :=
  ⟨evenSpinEmbed L (fun _ => true), by
    intro j hj
    by_cases he : j.val % 2 = 0
    · have hn := (even_neighbors_odd hL ⟨j, he⟩).1
      rw [evenSpinEmbed_at_odd _ _ hn] at hj
      exact Bool.false_ne_true hj.2
    · rw [evenSpinEmbed_at_odd _ _ he] at hj
      exact Bool.false_ne_true hj.1⟩

theorem neel_eq_basis (hL : Even L) :
    neel L 0 = Pi.single (evenNeel hL) (1 : ℂ) := by
  funext x
  have hsite (j : Site L) :
      (evenNeel hL).val j = decide (j.val % 2 = ((0 : Fin 2).val)) := by
    change (if _h : j.val % 2 = 0 then true else false) = decide (j.val % 2 = 0)
    by_cases he : j.val % 2 = 0 <;> simp [he]
  have he : (∀ j : Site L, x.val j = decide (j.val % 2 = ((0 : Fin 2).val))) ↔
      x = evenNeel hL := by
    simp_rw [← hsite]
    exact ⟨fun h => Subtype.ext (funext h), fun h => by rw [h]; exact fun _ => rfl⟩
  rw [neel, if_congr he rfl rfl, Pi.single_apply]

private def paritySign (x : Configuration L) : ℂ :=
  ∏ j : Site L, if x j then -1 else 1

private theorem paritySign_sq (x : Configuration L) : paritySign x * paritySign x = 1 := by
  rw [paritySign, ← Finset.prod_mul_distrib]
  apply Finset.prod_eq_one
  intro j _
  cases x j <;> norm_num

private theorem paritySign_flip (x : Configuration L) (j : Site L) :
    paritySign (flipAt x j) = -paritySign x := by
  unfold paritySign
  rw [← Finset.mul_prod_erase _ _ (Finset.mem_univ j),
    ← Finset.mul_prod_erase _ _ (Finset.mem_univ j)]
  have h : (∏ i ∈ (Finset.univ : Finset (Site L)).erase j, (if flipAt x j i then (-1 : ℂ) else 1)) =
      ∏ i ∈ (Finset.univ : Finset (Site L)).erase j, (if x i then (-1 : ℂ) else 1) := by
    apply Finset.prod_congr rfl
    intro i hi
    rw [flipAt_other _ (Finset.mem_erase.mp hi).1]
  rw [h, flipAt_same]
  cases x j <;> simp

private theorem parity_conjugates_flipTerm (j : Site L) :
    Matrix.diagonal (paritySign (L := L)) * fullFlipTerm j * Matrix.diagonal paritySign =
      -fullFlipTerm j := by
  ext x y
  rw [Matrix.mul_diagonal, Matrix.diagonal_mul, Matrix.neg_apply]
  unfold fullFlipTerm
  split
  · rename_i h
    rw [h.2, paritySign_flip, mul_one, neg_mul, paritySign_sq]
  · simp

private theorem parity_conjugates_fullPXP (L : ℕ) :
    Matrix.diagonal (paritySign (L := L)) * fullPXP L * Matrix.diagonal paritySign = -fullPXP L := by
  unfold fullPXP
  rw [Finset.mul_sum, Finset.sum_mul, ← Finset.sum_neg_distrib]
  exact Finset.sum_congr rfl fun j _ => parity_conjugates_flipTerm j

theorem fullPXP_exp_diagonal_sign (s : ℝ) (x : Configuration L) :
    (NormedSpace.exp ((-s) • fullPXP L)) x x = (NormedSpace.exp (s • fullPXP L)) x x := by
  let P : FullMatrix L := Matrix.diagonal paritySign
  have hP : P * P = 1 := by
    dsimp only [P]
    rw [Matrix.diagonal_mul_diagonal]
    ext a b
    simp [Matrix.diagonal_apply, Matrix.one_apply, paritySign_sq]
  let U : (FullMatrix L)ˣ := ⟨P, P, hP, hP⟩
  have hc : P * (s • fullPXP L) * P = (-s) • fullPXP L := by
    rw [Matrix.mul_smul, Matrix.smul_mul, parity_conjugates_fullPXP, smul_neg, neg_smul]
  have h := Matrix.exp_units_conj U (s • fullPXP L)
  change NormedSpace.exp (P * (s • fullPXP L) * P) =
    P * NormedSpace.exp (s • fullPXP L) * P at h
  rw [hc] at h
  rw [h]
  dsimp only [P]
  rw [Matrix.mul_diagonal, Matrix.diagonal_mul, mul_right_comm, paritySign_sq, one_mul]

private theorem exp_fullPXP_cast (L : ℕ) (s : ℝ) :
    (NormedSpace.exp (s • fullPXPReal L)).map Complex.ofReal =
      NormedSpace.exp (s • fullPXP L) := by
  let f : Matrix (Configuration L) (Configuration L) ℝ →+* FullMatrix L :=
    Complex.ofRealHom.mapMatrix
  have hf : Continuous f :=
    continuous_matrix fun x y => Complex.continuous_ofReal.comp (continuous_id.matrix_elem x y)
  have hsmul (u : ℝ) (B : Matrix (Configuration L) (Configuration L) ℝ) :
      f (u • B) = u • f B := by
    ext x y
    exact Complex.ofReal_mul _ _
  have hcast : f (fullPXPReal L) = fullPXP L := fullPXPReal_cast L
  have hreal := (NormedSpace.exp_series_hasSum_exp' (𝕂 := ℝ) (s • fullPXPReal L)).map
    f.toAddMonoidHom hf
  change HasSum (fun n : ℕ => f ((↑n.factorial : ℝ)⁻¹ • (s • fullPXPReal L) ^ n))
    (f (NormedSpace.exp (s • fullPXPReal L))) at hreal
  simp only [hsmul, map_pow, hcast] at hreal
  exact hreal.unique (NormedSpace.exp_series_hasSum_exp' (𝕂 := ℝ) (s • fullPXP L))

private theorem norm_exp_mul_basis_sq {I : Type*} [Fintype I] [DecidableEq I]
    (A : Matrix I I ℂ) (hA : A.IsHermitian) (j : I) (s : ℝ) :
    ‖WithLp.toLp 2 ((matrixFlow A s).mulVec (Pi.single j 1))‖ ^ 2 =
      ((matrixFlow A (2 * s)) j j).re := by
  let E := matrixFlow A s
  have hE : Eᴴ = E := by
    dsimp [E, matrixFlow]
    rw [← Matrix.exp_conjTranspose, Matrix.conjTranspose_smul, star_trivial, hA.eq]
  have hh : matrixFlow A (2 * s) = Eᴴ * E := by
    rw [hE]
    simp only [matrixFlow, two_mul, add_smul]
    exact Matrix.exp_add_of_commute _ _ (Commute.refl _)
  rw [Matrix.mulVec_single_one, EuclideanSpace.norm_sq_eq, hh, Matrix.mul_apply, Complex.re_sum]
  apply Finset.sum_congr rfl
  intro i _
  change ‖E i j‖ ^ 2 = ((starRingEnd ℂ) (E i j) * E i j).re
  rw [Complex.conj_mul', ← Complex.ofReal_pow, Complex.ofReal_re]

end PXP


open Matrix
open scoped Classical InnerProductSpace Matrix.Norms.L2Operator

noncomputable section
namespace PXP

variable {L : ℕ}

theorem deformation_isHermitian (r : ℕ) (terms : Interaction L) (ha : IsAdmissible r terms) :
    (deformation terms).IsHermitian := by
  have hf (S : Finset (Site L)) : star (onChain (terms S)) = onChain (terms S) := by
    rw [← regionExtend_eq_onChain, ← map_star]
    exact congrArg (PXPRegion.regionExtend S) (ha.1 S).eq
  change star (∑ S, onChain (terms S)) = ∑ S, onChain (terms S)
  rw [star_sum]
  exact Finset.sum_congr rfl fun S _ => hf S

theorem parent_isHermitian (hL : 2 ≤ L) (r : ℕ) (terms : Interaction L)
    (ha : IsAdmissible r terms) : (parent terms).IsHermitian :=
  (hPXP_isHermitian hL).add ((deformation_isHermitian r terms ha).submatrix Subtype.val)

set_option synthInstance.maxHeartbeats 120000 in
private theorem toEuclideanCLM_exp {I : Type*} [Fintype I] [DecidableEq I] (A : Matrix I I ℂ) :
    Matrix.toEuclideanCLM (n := I) (𝕜 := ℂ) (NormedSpace.exp A) =
      NormedSpace.exp (Matrix.toEuclideanCLM (n := I) (𝕜 := ℂ) A) := by
  let f := Matrix.toEuclideanCLM (n := I) (𝕜 := ℂ)
  have hf : Continuous f := f.toAlgEquiv.toLinearEquiv.toLinearMap.continuous_of_finiteDimensional
  have hs := (NormedSpace.exp_series_hasSum_exp' (𝕂 := ℂ) A).map f.toAddMonoidHom hf
  change HasSum (fun n : ℕ => f ((↑n.factorial : ℂ)⁻¹ • A ^ n)) (f (NormedSpace.exp A)) at hs
  simp only [map_smul, map_pow] at hs
  exact hs.unique (NormedSpace.exp_series_hasSum_exp' (𝕂 := ℂ) (f A))

private theorem tower_neel_exp_upper (heven : Even L) (H : BlockadedMatrix L) (hH : H.IsHermitian)
    (base gap : ℝ) (hgap : 0 < gap)
    (states : Fin (L + 1) → BlockadedConfiguration L → ℂ)
    (energies : ∀ k,
      H.mulVec (states k) = ((base + (k.val : ℝ) * gap : ℝ) : ℂ) • states k)
    (span_eq : Submodule.span ℂ (Set.range states) = cyclicSubspace H (neel L 0))
    (t upper : ℝ) (hupper : ∀ k : Fin (L + 1), t * (base + (k.val : ℝ) * gap) ≤ upper) :
    ‖WithLp.toLp 2 ((matrixFlow H t).mulVec (neel L 0))‖ ≤ Real.exp upper := by
  let e := (WithLp.linearEquiv 2 ℂ (BlockadedConfiguration L → ℂ)).symm
  let A := Matrix.toEuclideanCLM (n := BlockadedConfiguration L) (𝕜 := ℂ) H
  let v (k : Fin (L + 1)) := e (states k)
  let w := e (neel L 0)
  have hstar : star A = A := by
    change star (Matrix.toEuclideanCLM (n := BlockadedConfiguration L) (𝕜 := ℂ) H) = A
    rw [← map_star]
    exact congrArg (fun M => Matrix.toEuclideanCLM (n := BlockadedConfiguration L) (𝕜 := ℂ) M) hH.eq
  have hSym : A.toLinearMap.IsSymmetric := by
    intro a b
    change ⟪A a, b⟫_ℂ = ⟪a, A b⟫_ℂ
    rw [← ContinuousLinearMap.adjoint_inner_right, ← ContinuousLinearMap.star_eq_adjoint, hstar]
  have hEnergy : ∀ k : Fin (L + 1), A (v k) = ((base + (k.val : ℝ) * gap : ℝ) : ℂ) • v k := by
    intro k
    change e (H.mulVec (states k)) = _
    rw [energies k, map_smul]
  have hInj : Function.Injective fun k : Fin (L + 1) => base + (k.val : ℝ) * gap := by
    intro k j h
    apply Fin.ext
    have hm : (k.val : ℝ) * gap = (j.val : ℝ) * gap := by linarith only [h]
    exact_mod_cast mul_right_cancel₀ hgap.ne' hm
  have hm : neel L 0 ∈ Submodule.span ℂ (Set.range states) := by
    rw [span_eq]
    exact neel_mem_cyclicSubspace H
  have hw : w ∈ Submodule.span ℂ (Set.range v) := by
    have hh := Submodule.mem_map_of_mem (f := e.toLinearMap) hm
    rwa [Submodule.map_span, ← Set.range_comp'] at hh
  have hn : ‖w‖ = 1 := by
    rw [show w = WithLp.toLp 2 (neel L 0) from rfl, neel_eq_basis heven]
    change ‖EuclideanSpace.single (evenNeel heven) (1 : ℂ)‖ = 1
    simp
  have hb := PXPRevival.exp_norm_of_real_eigenspan A v (fun k => base + (k.val : ℝ) * gap)
    hSym hInj hEnergy w hw t upper hupper
  have he : Matrix.toEuclideanCLM (n := BlockadedConfiguration L) (𝕜 := ℂ) (matrixFlow H t) =
      NormedSpace.exp ((t : ℂ) • A) := by
    change Matrix.toEuclideanCLM (n := BlockadedConfiguration L) (𝕜 := ℂ)
      (NormedSpace.exp ((t : ℂ) • H)) = _
    rw [toEuclideanCLM_exp, map_smul]
  rw [← he, hn, mul_one] at hb
  exact hb

end PXP


open Set Matrix
open scoped Classical Matrix.Norms.L2Operator

noncomputable section
namespace PXP

variable {L : ℕ}

def centersIn (L a b : ℕ) : Finset (Site L) :=
  Finset.univ.filter fun k => a ≤ k.val ∧ k.val ≤ b

@[simp] theorem mem_centersIn {a b : ℕ} {k : Site L} :
    k ∈ centersIn L a b ↔ a ≤ k.val ∧ k.val ≤ b := by simp [centersIn]

def cutSite (hL : 76 ≤ L) (i : ℕ) (hi : i ≤ 72) : Site L :=
  ⟨i, by omega⟩

def realtimeGenerator (A : FullMatrix L) : FullMatrix L := (-Complex.I) • A

theorem realtimeGenerator_skew {A : FullMatrix L} (hA : A.IsHermitian) :
    star (realtimeGenerator A) = -realtimeGenerator A := by
  change star ((-Complex.I) • A) = -((-Complex.I) • A)
  rw [star_smul, show star A = A from hA.eq]
  simp

def cutGenerator (S : Finset (Site L)) : FullMatrix L :=
  ∑ i ∈ S, realtimeGenerator (fullFlipTerm i)

theorem cutGenerator_skew (hL : 2 ≤ L) (S : Finset (Site L)) :
    star (cutGenerator S) = -cutGenerator S := by
  unfold cutGenerator
  rw [star_sum, ← Finset.sum_neg_distrib]
  exact Finset.sum_congr rfl fun i _ => realtimeGenerator_skew (fullFlipTerm_isHermitian hL i)

theorem cut_interior_flip_terms_commute_of_separation {i j : Site L}
    (hjlo : 1 ≤ j.val) (hjhi : j.val + 1 < L)
    (hd : i.val + 2 ≤ j.val ∨ j.val + 2 ≤ i.val) :
    Commute (fullFlipTerm i) (fullFlipTerm j) := by
  have hnext : (next j).val = j.val + 1 := by
    rw [next_value, ite_eq_right (by omega)]
  have hprev : (previous j).val = j.val - 1 := by
    rw [previous_value, ite_eq_right (by omega)]
  apply fullFlipTerm_commute_of_nonNeighbor
  · intro he
    have := congrArg Fin.val he
    omega
  · intro he
    have he' := congrArg Fin.val he
    rw [hprev] at he'
    omega
  · intro he
    have he' := congrArg Fin.val he
    rw [hnext] at he'
    omega

theorem cut_flip_terms_commute_of_separation (hL : 73 ≤ L) {i j : Site L}
    (hjlo : 1 ≤ j.val) (hjhi : j.val ≤ 71)
    (hd : i.val + 2 ≤ j.val ∨ j.val + 2 ≤ i.val) :
    Commute (fullFlipTerm i) (fullFlipTerm j) :=
  cut_interior_flip_terms_commute_of_separation hjlo (by omega) hd

private theorem commute_cut_terms_of_separation (hL : 76 ≤ L) {i j : Site L}
    (hjlo : 1 ≤ j.val) (hjhi : j.val ≤ 71)
    (hd : i.val + 2 ≤ j.val ∨ j.val + 2 ≤ i.val) :
    Commute (realtimeGenerator (fullFlipTerm i)) (realtimeGenerator (fullFlipTerm j)) :=
  ((cut_flip_terms_commute_of_separation (by omega) hjlo hjhi hd).smul_right
    (-Complex.I)).smul_left (-Complex.I)

theorem omitted_bare_commutator_of_adjacent (hL : 76 ≤ L) {m : ℕ} (hm : 2 ≤ m) (hm' : m ≤ 72)
    (j : Site L) (hj : j.val < m) (t a b : ℝ)
    (hleft : let W := matrixConjugation (cutGenerator (centersIn L 1 (m - 1))) t (siteVacancy j)
      ‖operatorCommutator (realtimeGenerator (fullFlipTerm (cutSite hL 0 (by decide)))) W‖ ≤ a)
    (hright : let W := matrixConjugation (cutGenerator (centersIn L 1 (m - 1))) t (siteVacancy j)
      ‖operatorCommutator (realtimeGenerator (fullFlipTerm (cutSite hL m hm'))) W‖ ≤ b) :
    let P := siteVacancy j
    let Y := cutGenerator (centersIn L 1 (m - 1))
    ‖operatorCommutator (realtimeGenerator (fullPXP L) - Y) (matrixConjugation Y t P)‖ ≤ a + b := by
  let P := siteVacancy j
  let Y := cutGenerator (centersIn L 1 (m - 1))
  let W := matrixConjugation Y t P
  let F (i : Site L) := realtimeGenerator (fullFlipTerm i)
  let i₀ := cutSite hL 0 (by decide)
  let im := cutSite hL m hm'
  let far := centersIn L (m + 1) (L - 1)
  have hrem : (Finset.univ : Finset (Site L)) \ centersIn L 1 (m - 1) = insert i₀ (insert im far) := by
    ext i
    simp only [Finset.mem_sdiff, Finset.mem_univ, true_and, mem_centersIn, Finset.mem_insert, far]
    have hi := i.isLt
    have hz : i = i₀ ↔ i.val = 0 := Fin.ext_iff
    have hs : i = im ↔ i.val = m := Fin.ext_iff
    rw [hz, hs]
    omega
  have h0 : i₀ ∉ insert im far := by
    simp only [Finset.mem_insert, mem_centersIn, i₀, im, far, cutSite, Fin.ext_iff]
    omega
  have hfar_mem : im ∉ far := by simp [im, far, cutSite]
  have hdecomp : realtimeGenerator (fullPXP L) - Y =
      F i₀ + F im + cutGenerator far := by
    have h := Finset.sum_sdiff (f := F) (Finset.subset_univ (centersIn L 1 (m - 1)))
    rw [hrem, Finset.sum_insert h0, Finset.sum_insert hfar_mem] at h
    have hsum : realtimeGenerator (fullPXP L) = ∑ i : Site L, F i := by
      simp only [realtimeGenerator, fullPXP, Finset.smul_sum, F]
    rw [hsum, ← h]
    change F i₀ + (F im + cutGenerator far) + Y - Y = _
    abel
  have hfar : Commute (cutGenerator far) W := by
    apply commute_matrixConjugation
    · unfold cutGenerator
      apply Commute.sum_left
      intro i hi
      change Commute (F i) (∑ j ∈ centersIn L 1 (m - 1), F j)
      apply Commute.sum_right
      intro j hj
      have hi' := mem_centersIn.mp hi
      have hj' := mem_centersIn.mp hj
      exact commute_cut_terms_of_separation hL hj'.1 (by omega) (Or.inr (by omega))
    · unfold cutGenerator
      apply Commute.sum_left
      intro i hi
      have hi' := mem_centersIn.mp hi
      have hne : i ≠ j := by
        intro he
        rw [he] at hi'
        omega
      exact (fullFlipTerm_siteVacancy_commute hne).smul_left (-Complex.I)
  change ‖operatorCommutator (F i₀) W‖ ≤ a at hleft
  change ‖operatorCommutator (F im) W‖ ≤ b at hright
  change ‖operatorCommutator (realtimeGenerator (fullPXP L) - Y) W‖ ≤ _
  rw [hdecomp, operatorCommutator_add_left, operatorCommutator_add_left,
    show operatorCommutator (cutGenerator far) W = 0 from sub_eq_zero.mpr hfar.eq, add_zero]
  exact (norm_add_le _ _).trans (add_le_add hleft hright)

end PXP


open Set Matrix
open scoped Classical Matrix.Norms.L2Operator

noncomputable section
namespace PXP

variable {L : ℕ}

theorem card_cut_sites {m : ℕ} (hm : m < L) : (centersIn L 0 m).card = m + 1 := by
  let e : Fin (m + 1) ↪ Site L :=
    ⟨fun i => ⟨i.val, by have := i.isLt; omega⟩,
      fun i j h => Fin.ext (congrArg (fun k : Site L => k.val) h)⟩
  have he : centersIn L 0 m = Finset.univ.map e := by
    ext i
    rw [mem_centersIn, Finset.mem_map]
    constructor
    · intro hi
      exact ⟨⟨i.val, by omega⟩, Finset.mem_univ _, Fin.ext rfl⟩
    · rintro ⟨j, _, rfl⟩
      exact ⟨Nat.zero_le _, by have := j.isLt; change j.val ≤ m; omega⟩
  rw [he, Finset.card_map, Finset.card_univ, Fintype.card_fin]

private theorem cut_support_contains_flip {m : ℕ} (hm : m < L) {i : Site L}
    (hi : i ∈ centersIn L 1 (m - 1)) : flipSupport i ⊆ centersIn L 0 m := by
  obtain ⟨hlo, hhi⟩ := mem_centersIn.mp hi
  intro j hj
  simp only [flipSupport, Finset.mem_insert, Finset.mem_singleton] at hj
  rcases hj with rfl | rfl | rfl
  · rw [mem_centersIn, previous_value, ite_eq_right (by omega)]
    omega
  · rw [mem_centersIn]
    omega
  · rw [mem_centersIn, next_value, ite_eq_right (by omega)]
    omega

theorem cutGenerator_supported {m : ℕ} (hm : m < L) :
    cutGenerator (centersIn L 1 (m - 1)) ∈ PXPRegion.regionAlgebra (centersIn L 0 m) := by
  let S := centersIn L 0 m
  apply (PXPRegion.regionAlgebra S).sum_mem
  intro i hi
  exact (PXPRegion.regionAlgebra S).smul_mem
    (PXPRegion.regionAlgebra_mono (cut_support_contains_flip hm hi) (fullFlipTerm_in_region i))
    (-Complex.I)

theorem siteVacancy_supported {S : Finset (Site L)} {i : Site L} (hi : i ∈ S) :
    siteVacancy i ∈ PXPRegion.regionAlgebra S := by
  apply PXPRegion.mem_of_regionEntries
  constructor
  · intro x y hx
    have hn : x ≠ y := fun e => hx (fun j _ => congrFun e j)
    simp [siteVacancy, hn]
  · intro x y x' y' hx hy hxy hxy'
    have he : x = y ↔ x' = y' := by
      constructor <;> intro h <;> funext j
      · by_cases hj : j ∈ S
        · rw [← hx j hj, ← hy j hj, h]
        · exact hxy' j hj
      · by_cases hj : j ∈ S
        · rw [hx j hj, hy j hj, h]
        · exact hxy j hj
    simp only [siteVacancy, Matrix.diagonal_apply, he, hx i hi]

private theorem cutVacancy_conjugation_supported {m : ℕ} (hm : m < L) {i : Site L}
    (hi : i.val ≤ m) (u : ℝ) :
    matrixConjugation (cutGenerator (centersIn L 1 (m - 1))) u
      (siteVacancy i) ∈ PXPRegion.regionAlgebra (centersIn L 0 m) := by
  have hmem : i ∈ centersIn L 0 m := mem_centersIn.mpr ⟨Nat.zero_le _, hi⟩
  exact matrixConjugation_exp_mem _ _ (cutGenerator_supported hm) (siteVacancy_supported hmem) u

private theorem local_deformation_commutator_bound (terms : Interaction L) (S : Finset (Site L))
    (A : FullMatrix L) (hA : A ∈ PXPRegion.regionAlgebra S) :
    ‖operatorCommutator (realtimeGenerator (deformation terms)) A‖ ≤
      (2 * ‖A‖) * ((S.card : ℝ) * interactionNorm terms) := by
  let F (B : Finset (Site L)) := realtimeGenerator (onChain (terms B))
  let overlap := (Finset.univ : Finset (Finset (Site L))).filter (fun B => ¬ Disjoint B S)
  have hsum : operatorCommutator (realtimeGenerator (deformation terms)) A =
      ∑ B : Finset (Site L), operatorCommutator (F B) A := by
    simp only [realtimeGenerator, deformation, Finset.smul_sum, operatorCommutator_sum_left, F]
  have htrim : (∑ B : Finset (Site L), operatorCommutator (F B) A) =
      ∑ B ∈ overlap, operatorCommutator (F B) A := by
    unfold overlap
    rw [Finset.sum_filter]
    apply Finset.sum_congr rfl
    intro B _
    by_cases hB : Disjoint B S
    · rw [ite_eq_right (not_not_intro hB)]
      exact sub_eq_zero.mpr ((PXPRegion.regionAlgebra_commute_of_disjoint hB
        (onChain_in_region B (terms B)) hA).smul_left (-Complex.I)).eq
    · rw [ite_eq_left hB]
  rw [hsum, htrim]
  calc
    _ ≤ ∑ B ∈ overlap, ‖operatorCommutator (F B) A‖ := norm_sum_le _ _
    _ ≤ ∑ B ∈ overlap, (2 * ‖A‖) * ‖terms B‖ := by
      apply Finset.sum_le_sum
      intro B _
      have hf : ‖F B‖ ≤ ‖terms B‖ := by
        simpa [F, realtimeGenerator, norm_smul] using norm_onChain_le (terms B)
      calc
        _ ≤ (2 * ‖F B‖) * ‖A‖ := operatorCommutator_norm_le _ _
        _ = (2 * ‖A‖) * ‖F B‖ := by ring
        _ ≤ _ := mul_le_mul_of_nonneg_left hf (by positivity)
    _ = (2 * ‖A‖) * ∑ B ∈ overlap, ‖terms B‖ := by rw [Finset.mul_sum]
    _ ≤ _ := mul_le_mul_of_nonneg_left (sum_overlapping_local_norms_le terms S) (by positivity)

theorem cut_deformation_commutator_bound {m : ℕ} (hm : m < L) (hL : 2 ≤ L) {i : Site L}
    (hi : i.val ≤ m) (terms : Interaction L) (u : ℝ) :
    let P := siteVacancy i
    let Y := cutGenerator (centersIn L 1 (m - 1))
    ‖operatorCommutator (realtimeGenerator (deformation terms)) (matrixConjugation Y u P)‖ ≤
      2 * ((m + 1 : ℕ) : ℝ) * interactionNorm terms := by
  let P := siteVacancy i
  let Y := cutGenerator (centersIn L 1 (m - 1))
  let A := matrixConjugation Y u P
  let S := centersIn L 0 m
  have hs := sum_overlapping_local_norms_le terms S
  have hε : 0 ≤ (S.card : ℝ) * interactionNorm terms :=
    (Finset.sum_nonneg fun B _ => norm_nonneg (terms B)).trans hs
  have hA : ‖A‖ ≤ 1 :=
    (matrixConjugation_contractive Y P (cutGenerator_skew hL _) u).trans
      (siteVacancy_norm_le _)
  have hc : (S.card : ℝ) = ((m + 1 : ℕ) : ℝ) := by exact_mod_cast card_cut_sites hm
  calc
    _ ≤ (2 * ‖A‖) * ((S.card : ℝ) * interactionNorm terms) :=
      local_deformation_commutator_bound terms S A (cutVacancy_conjugation_supported hm hi u)
    _ ≤ (2 * 1) * ((S.card : ℝ) * interactionNorm terms) := by gcongr
    _ = _ := by rw [hc]; ring

theorem cut_parent_conjugation_diff_of_bare {m : ℕ} (hm : m < L) (hL : 2 ≤ L) {i : Site L}
    (hi : i.val ≤ m) (r : ℕ) (terms : Interaction L) (ha : IsAdmissible r terms) (t : ℝ) (ht : 0 ≤ t)
    (bare speed : ℝ → ℝ) (hzero : bare 0 = 0) (hderiv : ∀ u, HasDerivAt bare (speed u) u)
    (hspeed : ∀ u, 0 ≤ u →
      let P := siteVacancy i
      let Y := cutGenerator (centersIn L 1 (m - 1))
      ‖operatorCommutator (realtimeGenerator (fullPXP L) - Y) (matrixConjugation Y u P)‖ ≤ speed u) :
    let P := siteVacancy i
    let Y := cutGenerator (centersIn L 1 (m - 1))
    let X := realtimeGenerator (fullPXP L + deformation terms)
    ‖matrixConjugation Y t P - matrixConjugation X t P‖ ≤
      bare t + 2 * t * ((m + 1 : ℕ) : ℝ) * interactionNorm terms := by
  let P := siteVacancy i
  let Y := cutGenerator (centersIn L 1 (m - 1))
  let X := realtimeGenerator (fullPXP L + deformation terms)
  have hSkew : star X = -X := by
    apply realtimeGenerator_skew
    apply Matrix.IsHermitian.add _ (deformation_isHermitian r terms ha)
    change star (∑ j : Site L, fullFlipTerm j) = ∑ j : Site L, fullFlipTerm j
    rw [star_sum]
    exact Finset.sum_congr rfl fun j _ => (fullFlipTerm_isHermitian hL j).eq
  let C := 2 * ((m + 1 : ℕ) : ℝ) * interactionNorm terms
  let b (u : ℝ) := bare u + C * u
  have hb (u : ℝ) : HasDerivAt b (speed u + C) u := by
    have hlinear : HasDerivAt (fun v : ℝ => C * v) C u := by
      simpa using (hasDerivAt_id u).const_mul C
    exact (hderiv u).add hlinear
  have hc (u : ℝ) (hu : 0 ≤ u) :
      ‖operatorCommutator (Y - X) (matrixConjugation Y u P)‖ ≤
        speed u + C := by
    let A := matrixConjugation Y u P
    have he : X - Y =
        (realtimeGenerator (fullPXP L) - Y) + realtimeGenerator (deformation terms) := by
      simp only [X, realtimeGenerator, smul_add]
      abel
    change ‖operatorCommutator (Y - X) A‖ ≤ _
    rw [operatorCommutator_sub_left, norm_sub_rev, ← operatorCommutator_sub_left,
      he, operatorCommutator_add_left]
    exact (norm_add_le _ _).trans (add_le_add (hspeed u hu) (cut_deformation_commutator_bound hm hL hi terms u))
  have h := matrixConjugation_diff_le X Y P ht b
    (fun u => speed u + C) (by simp [b, hzero]) hb
    (fun u hu => (matrixConjugation_contractive X _ hSkew _).trans (hc u hu.1))
  refine h.trans_eq ?_
  dsimp [b, C]
  ring

end PXP


open Matrix
open scoped Classical Matrix.Norms.L2Operator

noncomputable section
namespace PXP

variable {K L : ℕ}

private def cutIndex (hK : 2 ≤ K) (hKL : K ≤ L) : Site K ≃ ↥(centersIn L 0 (K - 1)) where
  toFun j := ⟨⟨j.val, by have := j.isLt; omega⟩, mem_centersIn.mpr ⟨Nat.zero_le _, by
    have := j.isLt
    change j.val ≤ (K - 1)
    omega⟩⟩
  invFun i := ⟨i.val.val, by have := (mem_centersIn.mp i.property).2; omega⟩
  left_inv j := Fin.ext rfl
  right_inv i := Subtype.ext (Fin.ext rfl)

private def cutConfigs (hK : 2 ≤ K) (hKL : K ≤ L) :
    Configuration K ≃ LocalConfiguration (centersIn L 0 (K - 1)) where
  toFun x i := x ((cutIndex hK hKL).symm i)
  invFun y j := y (cutIndex hK hKL j)
  left_inv x := by funext j; simp
  right_inv y := by funext i; simp

private def cutRestrict (hK : 2 ≤ K) (hKL : K ≤ L) (x : Configuration L) : Configuration K :=
  fun j => x (cutIndex hK hKL j).val

private def cutExtend (hK : 2 ≤ K) (hKL : K ≤ L) : FullMatrix K →ₐ[ℂ] FullMatrix L :=
  (PXPRegion.regionExtend (centersIn L 0 (K - 1)) (σ := Bool)).toAlgHom.comp
    (Matrix.reindexAlgEquiv ℂ ℂ (cutConfigs hK hKL)).toAlgHom

private theorem cutExtend_entry (hK : 2 ≤ K) (hKL : K ≤ L) (A : FullMatrix K) (x y : Configuration L) :
    cutExtend hK hKL A x y =
      if ∀ j ∉ centersIn L 0 (K - 1), x j = y j then A (cutRestrict hK hKL x) (cutRestrict hK hKL y) else 0 := by
  change PXPRegion.regionExtend (centersIn L 0 (K - 1))
    (Matrix.reindexAlgEquiv ℂ ℂ (cutConfigs hK hKL) A) x y = _
  rw [regionExtend_eq_onChain, onChain]
  rfl

private theorem cutRestrict_eq_iff (hK : 2 ≤ K) (hKL : K ≤ L) {x y : Configuration L}
    (he : ∀ j ∉ centersIn L 0 (K - 1), x j = y j) : cutRestrict hK hKL x = cutRestrict hK hKL y ↔ x = y := by
  refine ⟨fun h => ?_, fun h => congrArg (cutRestrict hK hKL) h⟩
  funext j
  by_cases hj : j ∈ centersIn L 0 (K - 1)
  · obtain ⟨k, hk⟩ := (cutIndex hK hKL).surjective ⟨j, hj⟩
    have heq := congrFun h k
    simp only [cutRestrict, hk] at heq
    exact heq
  · exact he j hj

private theorem cutRestrict_flipAt (hK : 2 ≤ K) (hKL : K ≤ L) (y : Configuration L) (i : Site K) :
    cutRestrict hK hKL (flipAt y (cutIndex hK hKL i).val) = flipAt (cutRestrict hK hKL y) i := by
  funext j
  by_cases hji : j = i
  · subst j
    simp only [cutRestrict, flipAt_same]
  · have hn : (cutIndex hK hKL j).val ≠ (cutIndex hK hKL i).val :=
      fun h => hji ((cutIndex hK hKL).injective (Subtype.ext h))
    change flipAt y (cutIndex hK hKL i).val (cutIndex hK hKL j).val = flipAt (cutRestrict hK hKL y) i j
    rw [flipAt_other y hn, flipAt_other _ hji]
    rfl

private theorem cutExtend_flipTerm (hK : 2 ≤ K) (hKL : K ≤ L) (i : Site K) (hi : i ∈ centersIn K 1 (K - 2)) :
    cutExtend hK hKL (fullFlipTerm i) = fullFlipTerm (cutIndex hK hKL i).val := by
  have h := mem_centersIn.mp hi
  let j := (cutIndex hK hKL i).val
  have hj : j.val = i.val := rfl
  have hp : (cutIndex hK hKL (previous i)).val = previous j := by
    apply Fin.ext
    change (previous i).val = (previous j).val
    rw [previous_value, previous_value, hj, ite_eq_right (by omega), ite_eq_right (by omega)]
  have hn : (cutIndex hK hKL (next i)).val = next j := by
    apply Fin.ext
    change (next i).val = (next j).val
    rw [next_value, next_value, hj, ite_eq_right (by omega), ite_eq_right (by omega)]
  ext x y
  rw [cutExtend_entry]
  have hcan : canFlip (cutRestrict hK hKL y) i ↔ canFlip y j := by
    simp only [canFlip, cutRestrict, hp, hn]
  change _ = fullFlipTerm j x y
  split
  · rename_i he
    have hxy : ∀ k ∉ centersIn L 0 (K - 1), x k = flipAt y j k := by
      intro k hk
      have hne : k ≠ j := fun e => hk (e.symm ▸ (cutIndex hK hKL i).property)
      rw [flipAt_other _ hne]
      exact he k hk
    have hf := cutRestrict_eq_iff hK hKL hxy
    rw [cutRestrict_flipAt hK hKL y i] at hf
    simp only [fullFlipTerm, hcan, hf]
  · rename_i he
    have hne : x ≠ flipAt y j := by
      intro hxy
      apply he
      intro k hk
      have hne : k ≠ j := fun e => hk (e.symm ▸ (cutIndex hK hKL i).property)
      rw [hxy, flipAt_other _ hne]
    simp only [fullFlipTerm, hne, and_false, ite_false]

private theorem cutExtend_cutGenerator (hK : 2 ≤ K) (hKL : K ≤ L) :
    cutExtend hK hKL (cutGenerator (centersIn K 1 (K - 2))) = cutGenerator (centersIn L 1 (K - 2)) := by
  let e : Site K ↪ Site L := (cutIndex hK hKL).toEmbedding.trans ⟨Subtype.val, Subtype.val_injective⟩
  have he : centersIn L 1 (K - 2) = (centersIn K 1 (K - 2)).map e := by
    ext i
    rw [mem_centersIn, Finset.mem_map]
    constructor
    · intro hi
      let j : Site K := ⟨i.val, by omega⟩
      exact ⟨j, mem_centersIn.mpr hi, Fin.ext rfl⟩
    · rintro ⟨j, hj, rfl⟩
      change 1 ≤ j.val ∧ j.val ≤ (K - 2)
      exact mem_centersIn.mp hj
  rw [he]
  simp only [cutGenerator, map_sum, Finset.sum_map]
  refine Finset.sum_congr rfl fun i hi => ?_
  rw [realtimeGenerator, map_smul, cutExtend_flipTerm hK hKL i hi]
  rfl

private theorem cutExtend_siteVacancy (hK : 2 ≤ K) (hKL : K ≤ L) (i : Site K) :
    cutExtend hK hKL (siteVacancy i) = siteVacancy (cutIndex hK hKL i).val := by
  ext x y
  rw [cutExtend_entry]
  split
  · rename_i he
    by_cases hxy : x = y
    · subst y
      by_cases hbit : x (cutIndex hK hKL i).val = false <;>
        simp [siteVacancy, cutRestrict, hbit]
    · have hn : cutRestrict hK hKL x ≠ cutRestrict hK hKL y :=
        fun h => hxy ((cutRestrict_eq_iff hK hKL he).mp h)
      simp [siteVacancy, hxy, hn]
  · rename_i he
    have hn : x ≠ y := fun e => he (fun k _ => congrFun e k)
    simp [siteVacancy, hn]

private theorem cutExtend_matrixFlow (hK : 2 ≤ K) (hKL : K ≤ L) (A : FullMatrix K) (t : ℝ) :
    cutExtend hK hKL (matrixFlow A t) = matrixFlow (cutExtend hK hKL A) t := by
  let f := cutExtend hK hKL
  have hf : Continuous f := f.toLinearMap.continuous_of_finiteDimensional
  have hs := (NormedSpace.exp_series_hasSum_exp' (𝕂 := ℂ) ((t : ℂ) • A)).map f.toAddMonoidHom hf
  change HasSum (fun n : ℕ => f ((↑n.factorial : ℂ)⁻¹ • ((t : ℂ) • A) ^ n))
    (f (NormedSpace.exp ((t : ℂ) • A))) at hs
  simp only [map_smul, map_pow] at hs
  exact hs.unique (NormedSpace.exp_series_hasSum_exp' (𝕂 := ℂ) ((t : ℂ) • f A))

theorem finite_cut_vacancy_independent_of_ring (hK : 2 ≤ K) (hKL : K ≤ L)
    (j : Site K) (t : ℝ) :
    let large := evenSpinEmbed L (fun _ => true)
    let small := evenSpinEmbed K (fun _ => true)
    matrixConjugation (cutGenerator (centersIn L 1 (K - 2))) t
        (siteVacancy ⟨j.val, j.isLt.trans_le hKL⟩) large large =
      matrixConjugation (cutGenerator (centersIn K 1 (K - 2))) t
        (siteVacancy j) small small := by
  let A := cutGenerator (centersIn K 1 (K - 2))
  let P := siteVacancy j
  have he : cutExtend hK hKL (matrixConjugation A t P) =
      matrixConjugation (cutGenerator (centersIn L 1 (K - 2))) t
        (siteVacancy (cutIndex hK hKL j).val) := by
    simp only [matrixConjugation, map_mul, cutExtend_matrixFlow, A, P,
      cutExtend_cutGenerator, cutExtend_siteVacancy]
  have hr : cutRestrict hK hKL (evenSpinEmbed L (fun _ => true)) = evenSpinEmbed K (fun _ => true) := by
    funext i
    rfl
  change matrixConjugation (cutGenerator (centersIn L 1 (K - 2))) t
      (siteVacancy (cutIndex hK hKL j).val) _ _ = _
  rw [← he, cutExtend_entry, hr]
  simp [A, P]

end PXP


open Matrix
open scoped Classical Matrix.Norms.L2Operator

noncomputable section
namespace PXP

variable {L : ℕ}

theorem matrix_entry_norm_le {I : Type*} [Fintype I] [DecidableEq I]
    (M : Matrix I I ℂ) (i j : I) : ‖M i j‖ ≤ ‖M‖ := by
  let v := EuclideanSpace.single j (1 : ℂ)
  have h := Matrix.l2_opNorm_mulVec M v
  change ‖WithLp.toLp 2 (M.mulVec (Pi.single j 1))‖ ≤ ‖M‖ * ‖v‖ at h
  rw [Matrix.mulVec_single_one, show ‖v‖ = 1 by simp [v], mul_one] at h
  exact (PiLp.norm_apply_le (WithLp.toLp 2 (M.col j)) i).trans h

private theorem vacancy_preservesBlockade (j : Site L) : PreservesBlockade (siteVacancy j) := by
  intro x y hx
  have hne : x ≠ y.val := fun e => hx (e.symm ▸ y.property)
  simp [siteVacancy, hne]

private theorem vacancy_annihilates_neel (he : Even L) (j : Site L) (hj : j.val % 2 = 0) :
    (restrictBlockade (siteVacancy j)).mulVec (neel L 0) = 0 := by
  rw [neel_eq_basis he, Matrix.mulVec_single_one]
  have hv : (evenNeel he).val j = true :=
    evenSpinEmbed_at_even (fun _ => true) ⟨j, hj⟩
  funext x
  change siteVacancy j x.val (evenNeel he).val = 0
  by_cases hx : x = evenNeel he
  · subst x
    simp [siteVacancy, hv]
  · have hn : x.val ≠ (evenNeel he).val := fun h => hx (Subtype.ext h)
    simp [siteVacancy, hn]

private theorem realtime_revival_annihilates_vacancy (he : Even L) (H : BlockadedMatrix L)
    (j : Site L) (hj : j.val % 2 = 0) (base gap : ℝ) (hgap : 0 < gap)
    (states : Fin (L + 1) → BlockadedConfiguration L → ℂ)
    (energies : ∀ k,
      H.mulVec (states k) = ((base + (k.val : ℝ) * gap : ℝ) : ℂ) • states k)
    (span_eq : Submodule.span ℂ (Set.range states) = cyclicSubspace H (neel L 0)) :
    let t := 2 * Real.pi / gap
    let X := (-Complex.I) • H
    let q := evenNeel he
    matrixConjugation X t (restrictBlockade (siteVacancy j)) q q = 0 := by
  let t := 2 * Real.pi / gap
  let X := (-Complex.I) • H
  let U := matrixFlow X t
  let V := matrixFlow X (-t)
  let P := restrictBlockade (siteVacancy j)
  let z := Complex.exp (-Complex.I * (t : ℂ) * base)
  have hz : z ≠ 0 := Complex.exp_ne_zero _
  have hv := registered_tower_revives H base gap hgap states energies span_eq
  have hU : Matrix.toEuclideanCLM (n := BlockadedConfiguration L) (𝕜 := ℂ) U =
      NormedSpace.exp ((-Complex.I * (t : ℂ)) •
        Matrix.toEuclideanCLM (n := BlockadedConfiguration L) (𝕜 := ℂ) H) := by
    change Matrix.toEuclideanCLM (n := BlockadedConfiguration L) (𝕜 := ℂ)
      (NormedSpace.exp ((t : ℂ) • ((-Complex.I) • H))) = _
    rw [smul_smul, mul_comm (t : ℂ), toEuclideanCLM_exp, map_smul]
  change NormedSpace.exp ((-Complex.I * (t : ℂ)) •
      Matrix.toEuclideanCLM (n := BlockadedConfiguration L) (𝕜 := ℂ) H)
      (WithLp.toLp 2 (neel L 0)) = z • WithLp.toLp 2 (neel L 0) at hv
  rw [← hU] at hv
  have hforward : U.mulVec (neel L 0) = z • neel L 0 := by
    exact congrArg WithLp.ofLp hv
  have hInv : V * U = 1 := imaginaryFlow_inverse X t
  have heq : neel L 0 = z • V.mulVec (neel L 0) := by
    calc
      _ = (V * U).mulVec (neel L 0) := by rw [hInv, Matrix.one_mulVec]
      _ = V.mulVec (U.mulVec (neel L 0)) := (Matrix.mulVec_mulVec _ _ _).symm
      _ = _ := by rw [hforward, Matrix.mulVec_smul]
  have hback : V.mulVec (neel L 0) = z⁻¹ • neel L 0 := by
    symm
    calc
      _ = z⁻¹ • (z • V.mulVec (neel L 0)) := congrArg (z⁻¹ • ·) heq
      _ = _ := by rw [smul_smul, inv_mul_cancel₀ hz, one_smul]
  have hzero : (U * P * V).mulVec (neel L 0) = 0 := by
    rw [← Matrix.mulVec_mulVec, ← Matrix.mulVec_mulVec, hback, Matrix.mulVec_smul,
      vacancy_annihilates_neel he j hj, smul_zero, Matrix.mulVec_zero]
  rw [neel_eq_basis he, Matrix.mulVec_single_one] at hzero
  exact congrFun hzero (evenNeel he)

theorem full_parent_vacancy_zero_at_revival (hL : 2 ≤ L) (he : Even L) (r : ℕ)
    (terms : Interaction L) (ha : IsAdmissible r terms)
    (j : Site L) (hj : j.val % 2 = 0) (base gap : ℝ) (hgap : 0 < gap)
    (states : Fin (L + 1) → BlockadedConfiguration L → ℂ)
    (energies : ∀ k, (parent terms).mulVec (states k) =
      ((base + (k.val : ℝ) * gap : ℝ) : ℂ) • states k)
    (span_eq : Submodule.span ℂ (Set.range states) = cyclicSubspace (parent terms) (neel L 0)) :
    let t := 2 * Real.pi / gap
    let X := realtimeGenerator (fullPXP L + deformation terms)
    let q := evenSpinEmbed L (fun _ => true)
    matrixConjugation X t (siteVacancy j) q q = 0 := by
  let t := 2 * Real.pi / gap
  let X := realtimeGenerator (fullPXP L + deformation terms)
  have hX : PreservesBlockade X :=
    preservesBlockade_smul (preservesBlockade_add (fullPXP_preservesBlockade hL) ha.2.2) (-Complex.I)
  have hr : restrictBlockade X = (-Complex.I) • parent terms := by
    have hg : restrictBlockade (fullPXP L) = hPXP L := fullPXP_restricts hL
    rw [show X = (-Complex.I) • (fullPXP L + deformation terms) from rfl, restrictBlockade_smul]
    change (-Complex.I) • (restrictBlockade (fullPXP L) + restrictBlockade (deformation terms)) = _
    rw [hg]
    rfl
  have h := realtime_revival_annihilates_vacancy he (parent terms) j hj base gap hgap
    states energies span_eq
  have hf := restrictBlockade_conjugation hX (vacancy_preservesBlockade j) t
  rw [hr] at hf
  change matrixConjugation ((-Complex.I) • parent terms) t (restrictBlockade (siteVacancy j))
    (evenNeel he) (evenNeel he) = 0 at h
  rw [← hf] at h
  exact h

private def conjugationDiagonalReal {I : Type*} [Fintype I] [DecidableEq I]
    (Y P : Matrix I I ℂ) (q : I) (t : ℝ) : ℝ :=
  (matrixConjugation Y t P q q).re

def cutVacancyAt {K : ℕ} (j : Site K) (t : ℝ) : ℝ :=
  conjugationDiagonalReal (cutGenerator (centersIn K 1 (K - 2))) (siteVacancy j)
    (evenSpinEmbed K (fun _ => true)) t

private theorem conjugation_diagonal_abs_sub_le {I : Type*} [Fintype I] [DecidableEq I] [Nonempty I]
    (Y P : Matrix I I ℂ) (q : I) (hskew : star Y = -Y)
    (hcom : ‖operatorCommutator Y P‖ ≤ 1) (t s : ℝ) :
    |conjugationDiagonalReal Y P q t - conjugationDiagonalReal Y P q s| ≤ |t - s| := by
  unfold conjugationDiagonalReal
  let f (u : ℝ) := matrixConjugation Y u P
  wlog hst : s ≤ t generalizing s t
  · rw [abs_sub_comm (f t q q).re, abs_sub_comm t]
    exact this s t (le_of_not_ge hst)
  have hd (u : ℝ) : HasDerivAt f (matrixConjugation Y u (operatorCommutator Y P)) u := by
    rw [← operatorCommutator_conjugation_self]
    exact matrixConjugation_deriv Y P u
  have hdif : ‖f t - f s‖ ≤ t - s := by
    have h := norm_image_sub_le_of_norm_deriv_le_segment'
      (a := s) (b := t)
      (fun u _ => (hd u).hasDerivWithinAt)
      (fun u _ => (matrixConjugation_contractive Y _ hskew u).trans hcom)
      t ⟨hst, le_rfl⟩
    simpa only [one_mul] using h
  have hentry := matrix_entry_norm_le (f t - f s) q q
  change |(f t q q).re - (f s q q).re| ≤ _
  rw [← Complex.sub_re, abs_of_nonneg (sub_nonneg.mpr hst)]
  exact (Complex.abs_re_le_norm _).trans (hentry.trans hdif)

private theorem cutCenter_commutator_norm_le (S : Finset (Site L)) {j : Site L} (hj : j ∈ S) :
    ‖operatorCommutator (cutGenerator S) (siteVacancy j)‖ ≤ 1 := by
  let P := siteVacancy j
  have hsingle : operatorCommutator (cutGenerator S) P =
      operatorCommutator (realtimeGenerator (fullFlipTerm j)) P := by
    change operatorCommutator (∑ j ∈ S, realtimeGenerator (fullFlipTerm j)) P = _
    rw [operatorCommutator_sum_left]
    apply Finset.sum_eq_single_of_mem _ hj
    intro j _ hne
    exact sub_eq_zero.mpr (((fullFlipTerm_siteVacancy_commute hne).smul_left (-Complex.I)).eq)
  change ‖operatorCommutator (cutGenerator S) P‖ ≤ 1
  rw [hsingle, realtimeGenerator, operatorCommutator_smul_left, norm_smul, norm_neg, Complex.norm_I,
    one_mul]
  exact fullFlipTerm_siteVacancy_commutator_norm_le _

theorem cutVacancyAt_abs_sub_le (hL : 2 ≤ L) {j : Site L} (hj : j ∈ centersIn L 1 (L - 2))
    (t s : ℝ) : |cutVacancyAt j t - cutVacancyAt j s| ≤ |t - s| := by
  unfold cutVacancyAt
  have hskew := cutGenerator_skew hL (centersIn L 1 (L - 2))
  exact conjugation_diagonal_abs_sub_le (I := Configuration L)
    (cutGenerator (centersIn L 1 (L - 2))) (siteVacancy j) (evenSpinEmbed L (fun _ => true))
    hskew (cutCenter_commutator_norm_le _ hj) t s

end PXP

open Matrix
open scoped Classical Matrix.Norms.L2Operator

noncomputable section
namespace PXPRevival

variable {I J K M : Type*} [Fintype I] [Fintype J] [Fintype K] [Fintype M]

/-- The action of a rectangular matrix on a vector with its Euclidean norm. -/
def tensorAction (A : Matrix I J ℂ) (v : EuclideanSpace ℂ J) : EuclideanSpace ℂ I :=
  WithLp.toLp 2 (A.mulVec v)

omit [Fintype I] in
theorem tensorAction_mul (A : Matrix I J ℂ) (B : Matrix J K ℂ) (v : EuclideanSpace ℂ K) :
    tensorAction (A * B) v = tensorAction A (tensorAction B v) := by
  simp only [tensorAction, WithLp.ofLp_toLp, Matrix.mulVec_mulVec]


end PXPRevival
end

open Matrix PXPRevival
open scoped Classical Matrix.Norms.L2Operator

noncomputable section
namespace PXP

variable {L : ℕ}

private theorem vacancy_action (j : Site L) (v : EuclideanSpace ℂ (Configuration L))
    (x : Configuration L) : tensorAction (siteVacancy j) v x = if x j = false then v x else 0 := by
  simp [tensorAction, siteVacancy, Matrix.mulVec, dotProduct, Matrix.diagonal_apply, ite_mul]

private theorem occupied_action (j : Site L) (v : EuclideanSpace ℂ (Configuration L))
    (x : Configuration L) : tensorAction (1 - siteVacancy j) v x = if x j = false then 0 else v x := by
  change ((1 - siteVacancy j).mulVec v) x = _
  rw [Matrix.sub_mulVec, Matrix.one_mulVec]
  change v x - tensorAction (siteVacancy j) v x = _
  rw [vacancy_action]
  split <;> simp

private theorem vacancy_split_sq (j : Site L) (v : EuclideanSpace ℂ (Configuration L)) :
    ‖tensorAction (siteVacancy j) v‖ ^ 2 + ‖tensorAction (1 - siteVacancy j) v‖ ^ 2 = ‖v‖ ^ 2 := by
  simp only [EuclideanSpace.norm_sq_eq, ← Finset.sum_add_distrib]
  apply Finset.sum_congr rfl
  intro x _
  rw [vacancy_action, occupied_action]
  split <;> simp

private theorem vacancy_disjoint_sq (j : Site L) (u v : EuclideanSpace ℂ (Configuration L)) :
    ‖tensorAction (1 - siteVacancy j) u - tensorAction (siteVacancy j) v‖ ^ 2 =
      ‖tensorAction (1 - siteVacancy j) u‖ ^ 2 + ‖tensorAction (siteVacancy j) v‖ ^ 2 := by
  simp only [EuclideanSpace.norm_sq_eq, ← Finset.sum_add_distrib]
  apply Finset.sum_congr rfl
  intro x _
  change ‖tensorAction (1 - siteVacancy j) u x - tensorAction (siteVacancy j) v x‖ ^ 2 = _
  rw [occupied_action, vacancy_action]
  split <;> simp

private theorem tensorAction_sub' (A B : FullMatrix L) (v : EuclideanSpace ℂ (Configuration L)) :
    tensorAction (A - B) v = tensorAction A v - tensorAction B v := by
  rw [WithLp.ext_iff]
  change (A - B).mulVec v = A.mulVec v - B.mulVec v
  exact Matrix.sub_mulVec _ _ _

/-- A term that flips the boundary bit takes a difference supported on the
vacant sector to two orthogonal blocks of its commutator. -/
theorem vacancy_supported_commutator_le (j : Site L) (X D : FullMatrix L)
    (hX : ‖X‖ ≤ 1) (hflip : X * siteVacancy j = (1 - siteVacancy j) * X)
    (hleft : siteVacancy j * D = D) (hright : D * siteVacancy j = D) :
    ‖operatorCommutator X D‖ ≤ ‖D‖ := by
  let P := siteVacancy j
  let Q : FullMatrix L := 1 - P
  change X * P = Q * X at hflip
  change P * D = D at hleft
  change D * P = D at hright
  have hflip' : P * X = X * Q := by
    show P * X = X * (1 - P)
    rw [mul_sub, mul_one, hflip]
    simp [Q, sub_mul]
  have hXDleft : Q * (X * D) = X * D := by
    rw [← mul_assoc, ← hflip, mul_assoc, hleft]
  have hXDright : (X * D) * P = X * D := by rw [mul_assoc, hright]
  have hDXleft : P * (D * X) = D * X := by rw [← mul_assoc, hleft]
  have hDXright : (D * X) * Q = D * X := by rw [mul_assoc, ← hflip', ← mul_assoc, hright]
  rw [Matrix.l2_opNorm_def]
  apply ContinuousLinearMap.opNorm_le_bound _ (norm_nonneg D)
  intro v
  change ‖tensorAction (operatorCommutator X D) v‖ ≤ ‖D‖ * ‖v‖
  have haction (A : FullMatrix L) (u : EuclideanSpace ℂ (Configuration L)) :
      ‖tensorAction A u‖ ≤ ‖A‖ * ‖u‖ := Matrix.l2_opNorm_mulVec A u
  have hXD : ‖tensorAction (X * D) v‖ ≤ ‖D‖ * ‖tensorAction P v‖ := by
    rw [← hXDright, tensorAction_mul, tensorAction_mul]
    refine (haction X _).trans ?_
    exact (mul_le_of_le_one_left (norm_nonneg _) hX).trans (haction D _)
  have hDX : ‖tensorAction (D * X) v‖ ≤ ‖D‖ * ‖tensorAction Q v‖ := by
    rw [← hDXright, tensorAction_mul, tensorAction_mul]
    refine (haction D _).trans (mul_le_mul_of_nonneg_left ?_ (norm_nonneg D))
    exact (haction X _).trans (mul_le_of_le_one_left (norm_nonneg _) hX)
  have hsplit : ‖tensorAction (operatorCommutator X D) v‖ ^ 2 =
      ‖tensorAction (X * D) v‖ ^ 2 + ‖tensorAction (D * X) v‖ ^ 2 := by
    rw [operatorCommutator, tensorAction_sub']
    have h₁ : tensorAction Q (tensorAction (X * D) v) = tensorAction (X * D) v := by
      rw [← tensorAction_mul, hXDleft]
    have h₂ : tensorAction P (tensorAction (D * X) v) = tensorAction (D * X) v := by
      rw [← tensorAction_mul, hDXleft]
    have h := vacancy_disjoint_sq j (tensorAction (X * D) v) (tensorAction (D * X) v)
    change ‖tensorAction Q (tensorAction (X * D) v) - tensorAction P (tensorAction (D * X) v)‖ ^ 2 =
      ‖tensorAction Q (tensorAction (X * D) v)‖ ^ 2 +
        ‖tensorAction P (tensorAction (D * X) v)‖ ^ 2 at h
    rwa [h₁, h₂] at h
  apply le_of_pow_le_pow_left₀ two_ne_zero (mul_nonneg (norm_nonneg _) (norm_nonneg _))
  rw [hsplit]
  calc
    _ ≤ (‖D‖ * ‖tensorAction P v‖) ^ 2 + (‖D‖ * ‖tensorAction Q v‖) ^ 2 :=
      add_le_add (pow_le_pow_left₀ (norm_nonneg _) hXD 2) (pow_le_pow_left₀ (norm_nonneg _) hDX 2)
    _ = ‖D‖ ^ 2 * (‖tensorAction P v‖ ^ 2 + ‖tensorAction Q v‖ ^ 2) := by ring
    _ = _ := by rw [show ‖tensorAction P v‖ ^ 2 + ‖tensorAction Q v‖ ^ 2 = ‖v‖ ^ 2 from
      vacancy_split_sq j v, mul_pow]

theorem fullFlipTerm_exchange_vacancy (j : Site L) :
    fullFlipTerm j * siteVacancy j = (1 - siteVacancy j) * fullFlipTerm j := by
  ext x y
  rw [sub_mul, one_mul, Matrix.sub_apply, siteVacancy, Matrix.mul_diagonal, Matrix.diagonal_mul]
  by_cases h : canFlip y j ∧ x = flipAt y j
  · simp only [fullFlipTerm, h]
    cases hy : y j <;> norm_num [hy]
  · simp [fullFlipTerm, h]

theorem neighbor_vacancy_mul_flip {j k : Site L} (h : j = previous k ∨ j = next k) :
    fullFlipTerm k * siteVacancy j = fullFlipTerm k := by
  ext x y
  rw [siteVacancy, Matrix.mul_diagonal, fullFlipTerm]
  split
  · rename_i hf
    have hv : y j = false := by
      rcases h with rfl | rfl
      · exact hf.1.1
      · exact hf.1.2
    simp [hv]
  · simp

private theorem matrixFlow_agrees_on_sector {I : Type*} [Fintype I] [DecidableEq I]
    (Q X Y : Matrix I I ℂ) (hX : Commute Q X)
    (hXY : Q * X = Q * Y) (t : ℝ) : Q * matrixFlow X t = Q * matrixFlow Y t := by
  have hQt : Q * (t • X) = Q * (t • Y) := by rw [mul_smul_comm, mul_smul_comm, hXY]
  have hp (n : ℕ) : Q * (t • X) ^ n = Q * (t • Y) ^ n := by
    induction n with
    | zero => simp
    | succ n ih =>
      simp only [pow_succ']
      calc
        _ = (t • X) * (Q * (t • X) ^ n) := by rw [← mul_assoc, ← mul_assoc, (hX.smul_right t).eq]
        _ = (t • X) * (Q * (t • Y) ^ n) := by rw [ih]
        _ = (Q * (t • X)) * (t • Y) ^ n := by rw [← mul_assoc, ← (hX.smul_right t).eq]
        _ = _ := by rw [hQt, mul_assoc]
  rw [matrixFlow, matrixFlow, NormedSpace.exp_eq_tsum (𝕂 := ℂ),
    ← (NormedSpace.expSeries_summable' (𝕂 := ℂ) (t • X)).tsum_mul_left Q,
    ← (NormedSpace.expSeries_summable' (𝕂 := ℂ) (t • Y)).tsum_mul_left Q]
  apply tsum_congr
  intro n
  rw [mul_smul_comm, mul_smul_comm, hp n]

/-- If the generators coincide on a common invariant sector, their conjugations
of any observable preserving that sector coincide there as well. -/
theorem matrixConjugation_agrees_on_sector {I : Type*} [Fintype I] [DecidableEq I]
    (Q X Y A : Matrix I I ℂ) (hX : Commute Q X) (hY : Commute Q Y) (hA : Commute Q A)
    (hXY : Q * X = Q * Y) (t : ℝ) :
    Q * (matrixConjugation X t A - matrixConjugation Y t A) = 0 := by
  rw [mul_sub, sub_eq_zero]
  have hu (u : ℝ) := matrixFlow_agrees_on_sector Q X Y hX hXY u
  have he (u : ℝ) := ((hY.smul_right u).exp_right).eq
  change Q * (matrixFlow X t * A * matrixFlow X (-t)) =
    Q * (matrixFlow Y t * A * matrixFlow Y (-t))
  calc
    _ = (Q * matrixFlow X t) * A * matrixFlow X (-t) := by noncomm_ring
    _ = matrixFlow Y t * A * (Q * matrixFlow X (-t)) := by
      rw [hu t]
      rw [show Q * matrixFlow Y t = matrixFlow Y t * Q from he t]
      calc
        _ = matrixFlow Y t * (Q * A) * matrixFlow X (-t) := by noncomm_ring
        _ = _ := by rw [hA.eq]; noncomm_ring
    _ = matrixFlow Y t * A * (Q * matrixFlow Y (-t)) := by rw [hu (-t)]
    _ = matrixFlow Y t * (A * Q) * matrixFlow Y (-t) := by noncomm_ring
    _ = matrixFlow Y t * (Q * A) * matrixFlow Y (-t) := by rw [hA.eq]
    _ = matrixFlow Y t * Q * A * matrixFlow Y (-t) := by noncomm_ring
    _ = _ := by rw [← show Q * matrixFlow Y t = matrixFlow Y t * Q from he t]; noncomm_ring

theorem projected_boundary_commutator_le (j : Site L) (B Y Z A : FullMatrix L)
    (hB : ‖B‖ ≤ 1) (hBflip : B * siteVacancy j = (1 - siteVacancy j) * B)
    (hBZ : Commute B Z) (hBA : Commute B A)
    (hY : Commute (siteVacancy j) Y) (hZ : Commute (siteVacancy j) Z)
    (hA : Commute (siteVacancy j) A) (hYZ : (1 - siteVacancy j) * (Y - Z) = 0) (t : ℝ) :
    ‖operatorCommutator B (matrixConjugation Y t A)‖ ≤
      ‖matrixConjugation Y t A - matrixConjugation Z t A‖ := by
  let P := siteVacancy j
  let Q : FullMatrix L := 1 - P
  let D := matrixConjugation Y t A - matrixConjugation Z t A
  have hQY : Commute Q Y := (Commute.one_left Y).sub_left hY
  have hQZ : Commute Q Z := (Commute.one_left Z).sub_left hZ
  have hQA : Commute Q A := (Commute.one_left A).sub_left hA
  have hsame : Q * Y = Q * Z := by
    change Q * (Y - Z) = 0 at hYZ
    rwa [mul_sub, sub_eq_zero] at hYZ
  have hQD : Q * D = 0 := matrixConjugation_agrees_on_sector Q Y Z A hQY hQZ hQA hsame t
  have hPD : P * D = D := by
    change (1 - P) * D = 0 at hQD
    rw [sub_mul, one_mul, sub_eq_zero] at hQD
    exact hQD.symm
  have hcomm : Commute P D :=
    (commute_matrixConjugation hY hA t).sub_right (commute_matrixConjugation hZ hA t)
  have heq : operatorCommutator B D = operatorCommutator B (matrixConjugation Y t A) := by
    simp only [D, operatorCommutator, mul_sub, sub_mul, (commute_matrixConjugation hBZ hBA t).eq]
    abel
  rw [← heq]
  exact vacancy_supported_commutator_le j B D hB hBflip hPD (hcomm.eq.symm.trans hPD)

theorem cut_boundary_flip_commutator_le (hL : 73 ≤ L) (S : Finset (Site L))
    {i j k : Site L} (hi : i ∉ S) (hji : j ≠ i) (hjk : j ≠ k)
    (hneighbor : j = previous i ∨ j = next i)
    (hS : ∀ a ∈ S, 1 ≤ a.val ∧ a.val ≤ 71 ∧ (j.val + 2 ≤ a.val ∨ a.val + 2 ≤ j.val))
    (t : ℝ) :
    let B := realtimeGenerator (fullFlipTerm j)
    let Y := cutGenerator (insert i S)
    let Z := cutGenerator S
    let A := siteVacancy k
    ‖operatorCommutator B (matrixConjugation Y t A)‖ ≤
      ‖matrixConjugation Y t A - matrixConjugation Z t A‖ := by
  let B := realtimeGenerator (fullFlipTerm j)
  let Y := cutGenerator (insert i S)
  let Z := cutGenerator S
  let A := siteVacancy k
  let P := siteVacancy j
  have hB : ‖B‖ ≤ 1 := by
    simpa [B, realtimeGenerator, norm_smul] using fullFlipTerm_norm_le (by omega : 2 ≤ L) j
  have hflip : B * P = (1 - P) * B := by
    simp only [B, P, realtimeGenerator, smul_mul_assoc, mul_smul_comm, fullFlipTerm_exchange_vacancy]
  have hBZ : Commute B Z := by
    unfold Z cutGenerator
    apply Commute.sum_right
    intro a ha
    obtain ⟨hlo, hhi, hsep⟩ := hS a ha
    exact ((cut_flip_terms_commute_of_separation hL hlo hhi hsep).smul_left
      (-Complex.I)).smul_right (-Complex.I)
  have hBA : Commute B A := (fullFlipTerm_siteVacancy_commute hjk).smul_left (-Complex.I)
  have hPterm (a : Site L) (ha : j ≠ a) : Commute P (realtimeGenerator (fullFlipTerm a)) :=
    ((fullFlipTerm_siteVacancy_commute ha.symm).smul_left (-Complex.I)).symm
  have hjS (a : Site L) (ha : a ∈ S) : j ≠ a := by
    intro he
    have hsep := (hS a ha).2.2
    rw [he] at hsep
    omega
  have hPZ : Commute P Z := by
    unfold Z cutGenerator
    apply Commute.sum_right
    intro a ha
    exact hPterm a (hjS a ha)
  have hdiff : Y - Z = realtimeGenerator (fullFlipTerm i) := by
    simp only [Y, Z, cutGenerator, Finset.sum_insert hi]
    abel
  have hY : Y = realtimeGenerator (fullFlipTerm i) + Z := by
    simp [Y, Z, cutGenerator, Finset.sum_insert hi]
  have hPY : Commute P Y := by rw [hY]; exact (hPterm i hji).add_right hPZ
  have hPA : Commute P A := by
    change P * A = A * P
    simp only [P, A, siteVacancy, Matrix.diagonal_mul_diagonal, mul_comm]
  have hPi : P * realtimeGenerator (fullFlipTerm i) = realtimeGenerator (fullFlipTerm i) := by
    rw [(hPterm i hji).eq]
    simp only [P, realtimeGenerator, smul_mul_assoc, neighbor_vacancy_mul_flip hneighbor]
  have hzero : (1 - P) * (Y - Z) = 0 := by rw [hdiff, sub_mul, one_mul, hPi, sub_self]
  exact projected_boundary_commutator_le j B Y Z A hB hflip hBZ hBA hPY hPZ hPA hzero t

private theorem hasDerivAt_power_over_factorial (n : ℕ) (C u : ℝ) :
    HasDerivAt (fun v => C * v ^ (n + 1) / ((n + 1)! : ℕ)) (C * u ^ n / (n ! : ℕ)) u := by
  convert (((hasDerivAt_id u).pow (n + 1)).const_mul C).div_const ((n + 1)! : ℕ) using 1
  · funext v
    rfl
  · simp only [id_eq, Nat.add_sub_cancel, mul_one, Nat.factorial_succ, Nat.cast_mul, Nat.cast_add,
      Nat.cast_one]
    have hn : (n : ℝ) + 1 ≠ 0 := by positivity
    have hf : ((n ! : ℕ) : ℝ) ≠ 0 := by exact_mod_cast Nat.factorial_ne_zero n
    field_simp

private theorem matrixConjugation_diff_le_power {I : Type*} [Fintype I] [DecidableEq I] [Nonempty I]
    (X Y A : Matrix I I ℂ) (hX : star X = -X) {t : ℝ} (ht : 0 ≤ t) (n : ℕ) (C : ℝ)
    (h : ∀ u ∈ Set.Ico (0 : ℝ) t,
      ‖operatorCommutator (Y - X) (matrixConjugation Y u A)‖ ≤ C * u ^ n / (n ! : ℕ)) :
    ‖matrixConjugation Y t A - matrixConjugation X t A‖ ≤ C * t ^ (n + 1) / ((n + 1)! : ℕ) := by
  refine matrixConjugation_diff_le X Y A ht (fun u => C * u ^ (n + 1) / ((n + 1)! : ℕ))
    (fun u => C * u ^ n / (n ! : ℕ)) (by simp) (hasDerivAt_power_over_factorial n C) ?_
  intro u hu
  exact (matrixConjugation_contractive X _ hX _).trans (h u hu)

end PXP

end

-- ============================================================================
-- PART 1: Tight Collatz-Wielandt Upper (d=5, 1513/2500) & Lower (d=4, 5999/10000)
--         Bounds + Single-Point Revival Time Window [519/100, 5238/1000]
-- ============================================================================

open Matrix PXPRevival
open scoped BigOperators Classical Matrix.Norms.L2Operator

noncomputable section
namespace PXP

section TightCollatzWielandt

private def cwShift {L : ℕ} (hL : 0 < L) (j : Site L) (m : ℕ) : Site L :=
  ⟨(j.val + m) % L, Nat.mod_lt _ hL⟩

private theorem cwShift_zero {L : ℕ} (hL : 0 < L) (j : Site L) :
    cwShift hL j 0 = j := by
  ext; simp [cwShift, Nat.mod_eq_of_lt j.isLt]

private theorem cwShift_add {L : ℕ} (hL : 0 < L) (j : Site L) (a b : ℕ) :
    cwShift hL (cwShift hL j a) b = cwShift hL j (a + b) := by
  ext; simp [cwShift, Nat.add_assoc]

private theorem cwShift_next {L : ℕ} (hL : 0 < L) (j : Site L) (m : ℕ) :
    cwShift hL (next j) m = cwShift hL j (m + 1) := by
  ext
  simp only [cwShift, next_value]
  by_cases h : j.val + 1 = L
  · rw [ite_eq_left h]
    have h1 : (j.val + (m + 1)) % L = (L + m) % L := by congr 1; omega
    rw [h1, Nat.add_mod_left]; simp
  · rw [ite_eq_right h]
    congr 1; omega

private theorem next_eq_cwShift_one {L : ℕ} (hL : 0 < L) (j : Site L) :
    next j = cwShift hL j 1 := by
  have := cwShift_next hL j 0
  rwa [cwShift_zero] at this

private theorem previous_cwShift_succ {L : ℕ} (hL : 0 < L) (j : Site L) (m : ℕ) :
    previous (cwShift hL j (m + 1)) = cwShift hL j m := by
  ext
  rw [previous_value]
  simp only [cwShift]
  set r := (j.val + m) % L
  have hr : r < L := Nat.mod_lt _ hL
  have hsucc : (j.val + (m + 1)) % L = (r + 1) % L := by
    dsimp only [r]
    rw [← Nat.add_assoc, Nat.add_mod, Nat.add_mod ((j.val + m) % L) 1, Nat.mod_mod]
  simp only [hsucc]
  by_cases h : r + 1 = L
  · have hmod : (r + 1) % L = 0 := by rw [h, Nat.mod_self]
    simp only [hmod, ite_true]; omega
  · have hmod : (r + 1) % L = r + 1 := Nat.mod_eq_of_lt (by omega)
    have hne : r + 1 ≠ 0 := by omega
    simp only [hmod, hne, ite_false]; omega

private theorem cwShift_inj_of_lt {L : ℕ} (hL : 0 < L) (j : Site L) {a b : ℕ}
    (ha : a < L) (hb : b < L) (heq : cwShift hL j a = cwShift hL j b) : a = b := by
  have hv : (j.val + a) % L = (j.val + b) % L := congrArg Fin.val heq
  have hj := j.isLt
  have h1 : (j.val + a) % L = if j.val + a < L then j.val + a else j.val + a - L := by
    split_ifs with h
    · exact Nat.mod_eq_of_lt h
    · rw [Nat.mod_eq_sub_mod (by omega), Nat.mod_eq_of_lt (by omega)]
  have h2 : (j.val + b) % L = if j.val + b < L then j.val + b else j.val + b - L := by
    split_ifs with h
    · exact Nat.mod_eq_of_lt h
    · rw [Nat.mod_eq_sub_mod (by omega), Nat.mod_eq_of_lt (by omega)]
  rw [h1, h2] at hv
  split_ifs at hv <;> omega

private def cwShiftEquiv {L : ℕ} (hL : 0 < L) (m : ℕ) : Site L ≃ Site L where
  toFun j := cwShift hL j m
  invFun j := cwShift hL j (L - m % L)
  left_inv j := by
    dsimp only
    rw [cwShift_add]
    ext
    simp only [cwShift]
    have hm : m % L < L := Nat.mod_lt m hL
    have hadd : (j.val + (m + (L - m % L))) % L = (j.val + ((m / L + 1) * L)) % L := by
      congr 1
      have hdiv := Nat.div_add_mod m L
      have hmul : (m / L + 1) * L = L * (m / L) + L := by ring
      omega
    rw [hadd, Nat.add_mul_mod_self_right, Nat.mod_eq_of_lt j.isLt]
  right_inv j := by
    dsimp only
    rw [cwShift_add]
    ext
    simp only [cwShift]
    have hm : m % L < L := Nat.mod_lt m hL
    have hadd : (j.val + (L - m % L + m)) % L = (j.val + ((m / L + 1) * L)) % L := by
      congr 1
      have hdiv := Nat.div_add_mod m L
      have hmul : (m / L + 1) * L = L * (m / L) + L := by ring
      omega
    rw [hadd, Nat.add_mul_mod_self_right, Nat.mod_eq_of_lt j.isLt]

private def maskBits (b : ℕ → Bool) : ℕ → ℕ
  | 0 => 0
  | n + 1 => (if b 0 then 1 else 0) + 2 * maskBits (fun r => b (r + 1)) n

private theorem maskBits_lt (b : ℕ → Bool) (n : ℕ) : maskBits b n < 2 ^ n := by
  induction n generalizing b with
  | zero => simp [maskBits]
  | succ n ih =>
    simp only [maskBits, pow_succ']
    have h := ih (fun r => b (r + 1))
    cases b 0 <;> simp <;> omega

private theorem maskBits_div_two (b : ℕ → Bool) (n : ℕ) :
    maskBits b (n + 1) / 2 = maskBits (fun r => b (r + 1)) n := by
  simp only [maskBits]
  cases b 0 with
  | false => simp
  | true => simp; omega

private theorem maskBits_mod_pow (b : ℕ → Bool) (n : ℕ) :
    maskBits b (n + 1) % 2 ^ n = maskBits b n := by
  induction n generalizing b with
  | zero => simp [maskBits, Nat.mod_one]
  | succ n ih =>
    have h1 := ih (fun r => b (r + 1))
    have hlt := maskBits_lt (fun r => b (r + 1)) n
    have h3 : (if b 0 then 1 else 0) + 2 * maskBits (fun r => b (r + 1)) (n + 1) =
        ((if b 0 then 1 else 0) + 2 * (maskBits (fun r => b (r + 1)) (n + 1) % 2 ^ n)) +
        (2 * 2 ^ n) * (maskBits (fun r => b (r + 1)) (n + 1) / 2 ^ n) := by
      have hd := Nat.div_add_mod (maskBits (fun r => b (r + 1)) (n + 1)) (2 ^ n)
      linarith
    conv_lhs => rw [maskBits, pow_succ']
    conv_rhs => rw [maskBits]
    rw [h3, Nat.add_mul_mod_self_left, h1, Nat.mod_eq_of_lt]
    cases b 0 <;> simp <;> omega

private def bitAt (m r : ℕ) : Bool := (m / 2 ^ r) % 2 == 1

private theorem bitAt_maskBits (b : ℕ → Bool) (n r : ℕ) (hr : r < n) :
    bitAt (maskBits b n) r = b r := by
  induction n generalizing b r with
  | zero => omega
  | succ n ih =>
    cases r with
    | zero =>
      simp only [bitAt, maskBits, pow_zero, Nat.div_one]
      cases b 0 <;> simp
    | succ r =>
      have hdiv : maskBits b (n + 1) / 2 ^ (r + 1) = maskBits (fun i => b (i + 1)) n / 2 ^ r := by
        rw [pow_succ', ← Nat.div_div_eq_div_mul, maskBits_div_two]
      unfold bitAt
      rw [hdiv]
      exact ih (fun i => b (i + 1)) r (by omega)

private def isBlockadedMask : ℕ → ℕ → Bool
  | 0, _ => true
  | 1, _ => true
  | n + 2, m => (!(bitAt m 0 && bitAt m 1)) && isBlockadedMask (n + 1) (m / 2)

private theorem isBlockadedMask_of_blockaded {L : ℕ} (hL : 0 < L)
    {x : Configuration L} (hx : Blockaded x) (k : Site L) (n : ℕ) :
    isBlockadedMask n (maskBits (fun r => x (cwShift hL k r)) n) = true := by
  induction n generalizing k with
  | zero => rfl
  | succ n ih =>
    cases n with
    | zero => rfl
    | succ n =>
      unfold isBlockadedMask
      have hb0 : bitAt (maskBits (fun r => x (cwShift hL k r)) (n + 2)) 0 = x k := by
        rw [bitAt_maskBits _ _ _ (by omega), cwShift_zero]
      have hb1 : bitAt (maskBits (fun r => x (cwShift hL k r)) (n + 2)) 1 = x (next k) := by
        rw [bitAt_maskBits _ _ _ (by omega), next_eq_cwShift_one]
      have hdiv : maskBits (fun r => x (cwShift hL k r)) (n + 2) / 2 =
          maskBits (fun r => x (cwShift hL (next k) r)) (n + 1) := by
        rw [maskBits_div_two]
        congr 1; funext r; rw [cwShift_next]
      rw [hb0, hb1, hdiv, ih (next k)]
      have hno : ¬(x k = true ∧ x (next k) = true) := hx k
      cases hxk : x k <;> cases hxnk : x (next k) <;> simp_all

-- ---- d = 5 Upper Collatz-Wielandt Potential (bound = 1513 / 2500) ----

private def sfHiNum (b0 b1 b2 b3 b4 : Bool) : ℕ :=
  if !b0 then 40000000
  else if !b1 && b2 && !b3 && b4 then 28364941
  else if !b1 && b2 then 28084100
  else if !b1 && !b2 && b3 then 23098900
  else if !b1 && !b2 && !b3 && b4 then 24587200
  else 24200000

private theorem sfHiNum_pos (b0 b1 b2 b3 b4 : Bool) : 0 < sfHiNum b0 b1 b2 b3 b4 := by
  cases b0 <;> cases b1 <;> cases b2 <;> cases b3 <;> cases b4 <;> decide

private def phiHi (m : Fin 256) : ℤ :=
  match m.val with
  | 0 => -12004
  | 1 => -11813
  | 2 => -12367
  | 4 => -10428
  | 5 => -10275
  | 8 => -22528
  | 9 => -22531
  | 10 => -22378
  | 16 => -1573
  | 17 => -1982
  | 20 => -5996
  | 21 => -6200
  | 32 => -13676
  | 33 => -13028
  | 34 => -14085
  | 36 => -12079
  | 37 => -11633
  | 40 => -18099
  | 41 => -17741
  | 42 => -18303
  | 64 => -11647
  | 65 => -11512
  | 66 => -11728
  | 68 => -9904
  | 69 => -9827
  | 72 => -24104
  | 73 => -24182
  | 74 => -23736
  | 80 => -1716
  | 81 => -2146
  | 84 => -5714
  | 85 => -5955
  | 128 => -12200
  | 129 => -11998
  | 130 => -12591
  | 132 => -10428
  | 133 => -10275
  | 136 => -22007
  | 137 => -21985
  | 138 => -21930
  | 144 => -1573
  | 145 => -1982
  | 148 => -5996
  | 149 => -6200
  | 160 => -13819
  | 161 => -13162
  | 162 => -14249
  | 164 => -12079
  | 165 => -11633
  | 168 => -17817
  | 169 => -17445
  | 170 => -18058
  | _ => 0

private def hiDen (m : ℕ) : ℤ :=
  (sfHiNum (bitAt m 0) (bitAt m 1) (bitAt m 2) (bitAt m 3) (bitAt m 4) : ℤ) *
  (sfHiNum (bitAt m 1) (bitAt m 2) (bitAt m 3) (bitAt m 4) (bitAt m 5) : ℤ) *
  (sfHiNum (bitAt m 2) (bitAt m 3) (bitAt m 4) (bitAt m 5) (bitAt m 6) : ℤ) *
  (sfHiNum (bitAt m 3) (bitAt m 4) (bitAt m 5) (bitAt m 6) (bitAt m 7) : ℤ) *
  (sfHiNum (bitAt m 4) (bitAt m 5) (bitAt m 6) (bitAt m 7) (bitAt m 8) : ℤ)

private def hiNum (m : ℕ) : ℤ :=
  if !bitAt m 3 && !bitAt m 5 then
    (sfHiNum (bitAt m 0) (bitAt m 1) (bitAt m 2) (bitAt m 3) (!bitAt m 4) : ℤ) *
    (sfHiNum (bitAt m 1) (bitAt m 2) (bitAt m 3) (!bitAt m 4) (bitAt m 5) : ℤ) *
    (sfHiNum (bitAt m 2) (bitAt m 3) (!bitAt m 4) (bitAt m 5) (bitAt m 6) : ℤ) *
    (sfHiNum (bitAt m 3) (!bitAt m 4) (bitAt m 5) (bitAt m 6) (bitAt m 7) : ℤ) *
    (sfHiNum (!bitAt m 4) (bitAt m 5) (bitAt m 6) (bitAt m 7) (bitAt m 8) : ℤ)
  else 0

private theorem hiDen_pos (m : ℕ) : (0 : ℤ) < hiDen m := by
  unfold hiDen
  have h0 : (0 : ℤ) < sfHiNum (bitAt m 0) (bitAt m 1) (bitAt m 2) (bitAt m 3) (bitAt m 4) := by exact_mod_cast sfHiNum_pos _ _ _ _ _
  have h1 : (0 : ℤ) < sfHiNum (bitAt m 1) (bitAt m 2) (bitAt m 3) (bitAt m 4) (bitAt m 5) := by exact_mod_cast sfHiNum_pos _ _ _ _ _
  have h2 : (0 : ℤ) < sfHiNum (bitAt m 2) (bitAt m 3) (bitAt m 4) (bitAt m 5) (bitAt m 6) := by exact_mod_cast sfHiNum_pos _ _ _ _ _
  have h3 : (0 : ℤ) < sfHiNum (bitAt m 3) (bitAt m 4) (bitAt m 5) (bitAt m 6) (bitAt m 7) := by exact_mod_cast sfHiNum_pos _ _ _ _ _
  have h4 : (0 : ℤ) < sfHiNum (bitAt m 4) (bitAt m 5) (bitAt m 6) (bitAt m 7) (bitAt m 8) := by exact_mod_cast sfHiNum_pos _ _ _ _ _
  positivity

private theorem hi_mask_ineq_split : ∀ (q : Fin 16) (r : Fin 32),
    let m := q.val * 32 + r.val
    isBlockadedMask 9 m = true →
      20000 * hiNum m + (phiHi ⟨m / 2, by omega⟩ - phiHi ⟨m % 256, by omega⟩) * hiDen m ≤
        12104 * hiDen m := by
  decide

private theorem hi_mask_ineq (m : Fin 512) (hblk : isBlockadedMask 9 m.val = true) :
    20000 * hiNum m.val + (phiHi ⟨m.val / 2, by omega⟩ - phiHi ⟨m.val % 256, by omega⟩) * hiDen m.val ≤
      12104 * hiDen m.val := by
  have h := hi_mask_ineq_split ⟨m.val / 32, by omega⟩ ⟨m.val % 32, by omega⟩
  have heq : m.val / 32 * 32 + m.val % 32 = m.val := by omega
  dsimp only at h
  simp only [heq] at h
  exact h hblk

private def wHiFactor {L : ℕ} (hL : 0 < L) (x : Configuration L) (k : Site L) : ℝ :=
  (sfHiNum (x k) (x (cwShift hL k 1)) (x (cwShift hL k 2))
           (x (cwShift hL k 3)) (x (cwShift hL k 4)) : ℝ)

private def wHi {L : ℕ} (hL : 0 < L) (x : Configuration L) : ℝ :=
  ∏ k : Site L, wHiFactor hL x k

private theorem wHiFactor_pos {L : ℕ} (hL : 0 < L) (x : Configuration L) (k : Site L) :
    0 < wHiFactor hL x k := by
  unfold wHiFactor
  exact_mod_cast sfHiNum_pos _ _ _ _ _

private theorem wHi_pos {L : ℕ} (hL : 0 < L) (x : Configuration L) : 0 < wHi hL x :=
  Finset.prod_pos fun k _ => wHiFactor_pos hL x k

private def mask9 {L : ℕ} (hL : 0 < L) (x : Configuration L) (k : Site L) : Fin 512 :=
  ⟨maskBits (fun r => x (cwShift hL k r)) 9, maskBits_lt _ 9⟩

private theorem bitAt_mask9 {L : ℕ} (hL : 0 < L) (x : Configuration L) (k : Site L) (r : ℕ) (hr : r < 9) :
    bitAt (mask9 hL x k).val r = x (cwShift hL k r) := by
  unfold mask9
  dsimp only
  exact bitAt_maskBits (fun i => x (cwShift hL k i)) 9 r hr

private def mask8 {L : ℕ} (hL : 0 < L) (x : Configuration L) (k : Site L) : Fin 256 :=
  ⟨maskBits (fun r => x (cwShift hL k r)) 8, maskBits_lt _ 8⟩

private theorem wHi_flip_ratio {L : ℕ} (hL : 9 ≤ L) (x : Configuration L) (k : Site L) :
    let hpos : 0 < L := by omega
    let j := cwShift hpos k 4
    (if canFlip x j then wHi hpos (flipAt x j) / wHi hpos x else 0) =
      (hiNum (mask9 hpos x k).val : ℝ) / (hiDen (mask9 hpos x k).val : ℝ) := by
  intro hpos j
  by_cases hc : canFlip x j
  · rw [ite_eq_left hc]
    let emb5 : Fin 5 ↪ Site L :=
      ⟨fun r => cwShift hpos k r.val, fun a b hab => Fin.ext (cwShift_inj_of_lt hpos k (by clear * - hL a; omega) (by clear * - hL b; omega) hab)⟩
    let S : Finset (Site L) := Finset.univ.map emb5
    have hsplit (y : Configuration L) :
        wHi hpos y = (∏ a ∈ S, wHiFactor hpos y a) * (∏ a ∈ Sᶜ, wHiFactor hpos y a) := by
      unfold wHi
      rw [← Finset.prod_mul_prod_compl S]
    have hout : ∏ a ∈ Sᶜ, wHiFactor hpos (flipAt x j) a = ∏ a ∈ Sᶜ, wHiFactor hpos x a := by
      refine Finset.prod_congr rfl fun a ha => ?_
      have hnotin : a ∉ S := Finset.mem_compl.mp ha
      have hne (t : ℕ) (ht : t < 5) : cwShift hpos a t ≠ j := by
        intro heq
        apply hnotin
        refine Finset.mem_map.mpr ⟨⟨4 - t, by clear * - ht; omega⟩, Finset.mem_univ _, ?_⟩
        have h1 : cwShift hpos (cwShift hpos k (4 - t)) t = cwShift hpos a t := by
          rw [cwShift_add, show 4 - t + t = 4 by clear * - ht; omega]; exact heq.symm
        exact (cwShiftEquiv hpos t).injective h1
      have h0 : flipAt x j a = x a := by
        have hne0 := hne 0 (by decide); rw [cwShift_zero] at hne0
        simp [flipAt, hne0]
      have h1 : flipAt x j (cwShift hpos a 1) = x (cwShift hpos a 1) := by simp [flipAt, hne 1 (by decide)]
      have h2 : flipAt x j (cwShift hpos a 2) = x (cwShift hpos a 2) := by simp [flipAt, hne 2 (by decide)]
      have h3 : flipAt x j (cwShift hpos a 3) = x (cwShift hpos a 3) := by simp [flipAt, hne 3 (by decide)]
      have h4 : flipAt x j (cwShift hpos a 4) = x (cwShift hpos a 4) := by simp [flipAt, hne 4 (by decide)]
      simp only [wHiFactor, h0, h1, h2, h3, h4]
    have hout_pos : 0 < ∏ a ∈ Sᶜ, wHiFactor hpos x a :=
      Finset.prod_pos fun a _ => wHiFactor_pos hpos x a
    rw [hsplit (flipAt x j), hsplit x, hout, mul_div_mul_right _ _ hout_pos.ne']
    have hprod_S (y : Configuration L) :
        ∏ a ∈ S, wHiFactor hpos y a =
          wHiFactor hpos y (cwShift hpos k 0) * wHiFactor hpos y (cwShift hpos k 1) *
          wHiFactor hpos y (cwShift hpos k 2) * wHiFactor hpos y (cwShift hpos k 3) *
          wHiFactor hpos y (cwShift hpos k 4) := by
      dsimp only [S]
      rw [Finset.prod_map, Fin.prod_univ_five]
      rfl
    have hfx_ne (r : ℕ) (hr : r < 9) (h4 : r ≠ 4) :
        flipAt x j (cwShift hpos k r) = x (cwShift hpos k r) := by
      have hne : cwShift hpos k r ≠ j := fun h => h4 (cwShift_inj_of_lt hpos k (by clear * - hL hr; omega) (by clear * - hL; omega) h)
      simp [flipAt, hne]
    have hfx0 : flipAt x j k = x k := by
      have h := hfx_ne 0 (by decide) (by decide); rwa [cwShift_zero] at h
    have hfx4 : flipAt x j (cwShift hpos k 4) = !x (cwShift hpos k 4) := by
      simp [flipAt, j]
    have hbit (r : ℕ) (hr : r < 9) : bitAt (mask9 hpos x k).val r = x (cwShift hpos k r) :=
      bitAt_mask9 hpos x k r hr
    have hbit0 : bitAt (mask9 hpos x k).val 0 = x k := by
      have h := hbit 0 (by decide); rwa [cwShift_zero] at h
    have hct : (!bitAt (mask9 hpos x k).val 3 && !bitAt (mask9 hpos x k).val 5) = true := by
      have hp : previous j = cwShift hpos k 3 := previous_cwShift_succ hpos k 3
      have hn : next j = cwShift hpos k 5 := by rw [next_eq_cwShift_one, cwShift_add]
      rw [canFlip, hp, hn] at hc
      rw [hbit 3 (by decide), hbit 5 (by decide), hc.1, hc.2]; rfl
    have hnum_eq : ∏ a ∈ S, wHiFactor hpos (flipAt x j) a = (hiNum (mask9 hpos x k).val : ℝ) := by
      rw [hprod_S, hiNum, ite_eq_left hct]
      dsimp only [wHiFactor]
      simp only [cwShift_zero, cwShift_add, Nat.reduceAdd]
      rw [hfx0, hfx_ne 1 (by decide) (by decide), hfx_ne 2 (by decide) (by decide),
          hfx_ne 3 (by decide) (by decide), hfx4, hfx_ne 5 (by decide) (by decide),
          hfx_ne 6 (by decide) (by decide), hfx_ne 7 (by decide) (by decide), hfx_ne 8 (by decide) (by decide),
          hbit0, hbit 1 (by decide), hbit 2 (by decide), hbit 3 (by decide),
          hbit 4 (by decide), hbit 5 (by decide), hbit 6 (by decide), hbit 7 (by decide), hbit 8 (by decide)]
      simp only [Int.cast_mul, Int.cast_natCast]
    have hden_eq : ∏ a ∈ S, wHiFactor hpos x a = (hiDen (mask9 hpos x k).val : ℝ) := by
      rw [hprod_S, hiDen]
      dsimp only [wHiFactor]
      simp only [cwShift_zero, cwShift_add, Nat.reduceAdd]
      rw [hbit0, hbit 1 (by decide), hbit 2 (by decide), hbit 3 (by decide),
          hbit 4 (by decide), hbit 5 (by decide), hbit 6 (by decide), hbit 7 (by decide), hbit 8 (by decide)]
      simp only [Int.cast_mul, Int.cast_natCast]
    rw [hnum_eq, hden_eq]
  · have hcf : ¬((!bitAt (mask9 hpos x k).val 3 && !bitAt (mask9 hpos x k).val 5) = true) := by
      intro hct
      apply hc
      have hp : previous j = cwShift hpos k 3 := previous_cwShift_succ hpos k 3
      have hn : next j = cwShift hpos k 5 := by rw [next_eq_cwShift_one, cwShift_add]
      rw [canFlip, hp, hn]
      rw [bitAt_mask9 hpos x k 3 (by decide), bitAt_mask9 hpos x k 5 (by decide)] at hct
      simpa [Bool.and_eq_true, Bool.not_eq_true'] using hct
    rw [ite_eq_right hc, hiNum, ite_eq_right hcf]
    simp

theorem hPXP_weighted_rows_hi {L : ℕ} (hL : 9 ≤ L) (x : BlockadedConfiguration L) :
    ∑ y, ‖hPXP L x y‖ * wHi (by omega) y.val ≤ ((1513 / 2500 : ℝ) * (L : ℝ)) * wHi (by omega) x.val := by
  have hpos : 0 < L := by omega
  have hL2 : 2 ≤ L := by omega
  have hf (j : Site L) :
      ∑ y : BlockadedConfiguration L,
        ‖(if canFlip x.val j ∧ y.val = flipAt x.val j then 1 else 0 : ℂ)‖ * wHi hpos y.val =
        if canFlip x.val j then wHi hpos (flipAt x.val j) else 0 := by
    by_cases h : canFlip x.val j
    · let y₀ : BlockadedConfiguration L := ⟨flipAt x.val j, flipAt_blockaded hL2 x.property h⟩
      have he (y : BlockadedConfiguration L) : y.val = flipAt x.val j ↔ y = y₀ :=
        ⟨fun hy => Subtype.ext hy, fun hy => congrArg Subtype.val hy⟩
      simp only [h, true_and, he, ite_true, apply_ite, norm_one, norm_zero, ite_mul, one_mul,
        zero_mul, Finset.sum_ite_eq', Finset.mem_univ, y₀]
    · simp [h]
  have hrow : ∑ y : BlockadedConfiguration L, ‖hPXP L x y‖ * wHi hpos y.val ≤
      ∑ j : Site L, if canFlip x.val j then wHi hpos (flipAt x.val j) else 0 := by
    calc
      _ ≤ ∑ y : BlockadedConfiguration L, ∑ j : Site L,
            ‖(if canFlip x.val j ∧ y.val = flipAt x.val j then 1 else 0 : ℂ)‖ * wHi hpos y.val := by
        refine Finset.sum_le_sum fun y _ => ?_
        rw [hPXP_from_flipping_row hL2 x y, ← Finset.sum_mul]
        exact mul_le_mul_of_nonneg_right (norm_sum_le _ _) (wHi_pos hpos y.val).le
      _ = _ := by rw [Finset.sum_comm]; exact Finset.sum_congr rfl fun j _ => hf j
  have hwx := wHi_pos hpos x.val
  have hdiv : (∑ j : Site L, if canFlip x.val j then wHi hpos (flipAt x.val j) else 0) / wHi hpos x.val ≤
      (1513 / 2500 : ℝ) * (L : ℝ) := by
    rw [Finset.sum_div]
    have hreindex : (∑ j : Site L, (if canFlip x.val j then wHi hpos (flipAt x.val j) else 0) / wHi hpos x.val) =
        ∑ k : Site L, (if canFlip x.val (cwShift hpos k 4) then wHi hpos (flipAt x.val (cwShift hpos k 4)) / wHi hpos x.val else 0) := by
      rw [← (cwShiftEquiv hpos 4).sum_comp]
      refine Finset.sum_congr rfl fun k _ => ?_
      change (if canFlip x.val (cwShift hpos k 4) then wHi hpos (flipAt x.val (cwShift hpos k 4)) else 0) / wHi hpos x.val = _
      split_ifs <;> simp
    rw [hreindex]
    have htele : ∑ k : Site L, ((phiHi (mask8 hpos x.val (next k)) : ℝ) - (phiHi (mask8 hpos x.val k) : ℝ)) / 20000 = 0 := by
      simp_rw [sub_div, Finset.sum_sub_distrib]
      have hbij : (∑ k : Site L, (phiHi (mask8 hpos x.val (next k)) : ℝ) / 20000) =
          ∑ k : Site L, (phiHi (mask8 hpos x.val k) : ℝ) / 20000 := by
        have h1 : ∀ k : Site L, next k = cwShiftEquiv hpos 1 k := fun k => next_eq_cwShift_one hpos k
        simp_rw [h1]
        exact (cwShiftEquiv hpos 1).sum_comp (fun k => (phiHi (mask8 hpos x.val k) : ℝ) / 20000)
      linarith
    have hedge (k : Site L) :
        (if canFlip x.val (cwShift hpos k 4) then wHi hpos (flipAt x.val (cwShift hpos k 4)) / wHi hpos x.val else 0) +
          ((phiHi (mask8 hpos x.val (next k)) : ℝ) - (phiHi (mask8 hpos x.val k) : ℝ)) / 20000 ≤ 1513 / 2500 := by
      rw [wHi_flip_ratio hL x.val k]
      have hblk : isBlockadedMask 9 (mask9 hpos x.val k).val = true :=
        isBlockadedMask_of_blockaded hpos x.property k 9
      have hineq := hi_mask_ineq (mask9 hpos x.val k) hblk
      have hcast : (20000 : ℝ) * (hiNum (mask9 hpos x.val k).val : ℝ) +
          ((phiHi ⟨(mask9 hpos x.val k).val / 2, by omega⟩ : ℝ) -
           (phiHi ⟨(mask9 hpos x.val k).val % 256, by omega⟩ : ℝ)) * (hiDen (mask9 hpos x.val k).val : ℝ) ≤
          (12104 : ℝ) * (hiDen (mask9 hpos x.val k).val : ℝ) := by
        exact_mod_cast hineq
      have hnext : (⟨(mask9 hpos x.val k).val / 2, by omega⟩ : Fin 256) = mask8 hpos x.val (next k) := by
        ext; dsimp [mask9, mask8]; rw [maskBits_div_two]
        congr 1; funext r; rw [cwShift_next]
      have hcur : (⟨(mask9 hpos x.val k).val % 256, by omega⟩ : Fin 256) = mask8 hpos x.val k := by
        ext; dsimp [mask9, mask8]; exact maskBits_mod_pow _ 8
      rw [hnext, hcur] at hcast
      have hden_pos : (0 : ℝ) < (hiDen (mask9 hpos x.val k).val : ℝ) := by exact_mod_cast hiDen_pos _
      rw [div_add_div _ _ hden_pos.ne' (by norm_num : (20000 : ℝ) ≠ 0)]
      rw [div_le_iff₀ (by positivity)]
      linarith
    have hsum := Finset.sum_le_sum fun k (_ : k ∈ (Finset.univ : Finset (Site L))) => hedge k
    rw [Finset.sum_add_distrib, htele, add_zero, Finset.sum_const, Finset.card_univ,
      Fintype.card_fin, nsmul_eq_mul, mul_comm] at hsum
    exact hsum
  exact hrow.trans ((div_le_iff₀ hwx).mp hdiv)

theorem hPXP_norm_le_hi {L : ℕ} (hL : 9 ≤ L) :
    ‖hPXP L‖ ≤ (1513 / 2500 : ℝ) * (L : ℝ) := by
  let H := hPXP L
  let hH := hPXP_isHermitian (by omega : 2 ≤ L)
  have he (i : BlockadedConfiguration L) : ‖(hH.eigenvalues i : ℂ)‖ ≤ (1513 / 2500 : ℝ) * (L : ℝ) := by
    let v : BlockadedConfiguration L → ℂ := ⇑(hH.eigenvectorBasis i)
    have hv : v ≠ 0 := by
      intro hz
      apply hH.eigenvectorBasis.toBasis.ne_zero i
      ext j
      exact congrFun hz j
    exact PXPRevival.eigenvalue_bound_of_weighted_rows H
      (fun x => wHi (by omega) x.val) (fun x => wHi_pos (by omega) x.val)
      _ (hPXP_weighted_rows_hi hL) v hv _ (hH.mulVec_eigenvectorBasis i)
  calc
    ‖hPXP L‖ = ‖Matrix.diagonal (fun i => (hH.eigenvalues i : ℂ))‖ := by
      calc
        _ = ‖Unitary.conjStarAlgAut ℂ _ hH.eigenvectorUnitary
            (Matrix.diagonal (fun i => (hH.eigenvalues i : ℂ)))‖ :=
          congrArg (fun B : BlockadedMatrix L => ‖B‖) hH.spectral_theorem
        _ = _ := by
          rw [Unitary.conjStarAlgAut_apply]
          change ‖(↑hH.eigenvectorUnitary : BlockadedMatrix L) *
              Matrix.diagonal (fun i => (hH.eigenvalues i : ℂ)) *
              (↑(star hH.eigenvectorUnitary) : BlockadedMatrix L)‖ = _
          rw [CStarRing.norm_mul_coe_unitary, CStarRing.norm_coe_unitary_mul]
    _ ≤ (1513 / 2500 : ℝ) * (L : ℝ) := by
      rw [Matrix.l2_opNorm_diagonal]
      exact (pi_norm_le_iff_of_nonneg (by positivity)).mpr he

theorem tower_spacing_upper_hi {L r : ℕ} (hL : 9 ≤ L) {terms : Interaction L}
    (ha : IsAdmissible r terms) (base gap : ℝ)
    (states : Fin (L + 1) → BlockadedConfiguration L → ℂ)
    (energies : ∀ k, states k ≠ 0 ∧
      (parent terms).mulVec (states k) = ((base + (k.val : ℝ) * gap : ℝ) : ℂ) • states k) :
    gap ≤ (1513 / 1250 : ℝ) + 2 * interactionNorm terms := by
  have hnorm : ‖parent terms‖ ≤ (1513 / 2500 : ℝ) * (L : ℝ) + (L : ℝ) * interactionNorm terms := by
    let e : BlockadedConfiguration L ↪ Configuration L := ⟨Subtype.val, Subtype.val_injective⟩
    calc
      ‖parent terms‖ = ‖hPXP L + (deformation terms).submatrix e e‖ := rfl
      _ ≤ ‖hPXP L‖ + ‖(deformation terms).submatrix e e‖ := norm_add_le _ _
      _ ≤ (1513 / 2500 : ℝ) * (L : ℝ) + (L : ℝ) * interactionNorm terms :=
        add_le_add (hPXP_norm_le_hi hL) ((norm_compress_le e _).trans (deformation_norm_le terms (ha.2.1 ∅ (Or.inl rfl))))
  have bound (k : Fin (L + 1)) :
      |base + (k.val : ℝ) * gap| ≤ (1513 / 2500 : ℝ) * (L : ℝ) + (L : ℝ) * interactionNorm terms := by
    simpa only [Complex.norm_real, Real.norm_eq_abs] using
      (matrix_eigenvalue_norm_le _ _ (energies k).1 _ (energies k).2).trans hnorm
  have hmin := (abs_le.mp (bound 0)).1
  have hmax := (abs_le.mp (bound (Fin.last L))).2
  simp only [Fin.val_zero, Nat.cast_zero, zero_mul, add_zero] at hmin
  simp only [Fin.val_last] at hmax
  have hLpos : (0 : ℝ) < (L : ℝ) := by exact_mod_cast (show 0 < L by omega)
  refine le_of_mul_le_mul_left ?_ hLpos
  linarith

-- ---- d = 4 Lower Collatz-Wielandt Potential (bound = 5999 / 10000) ----

private def sfLoNum (b0 b1 b2 b3 : Bool) : ℕ :=
  if !b0 then 10000
  else if !b1 && b2 then 6933
  else if !b1 && !b2 && b3 then 5769
  else 6000

private theorem sfLoNum_bounds (b0 b1 b2 b3 : Bool) :
    5000 ≤ sfLoNum b0 b1 b2 b3 ∧ sfLoNum b0 b1 b2 b3 ≤ 10000 := by
  cases b0 <;> cases b1 <;> cases b2 <;> cases b3 <;> decide

private def phiLo (m : Fin 64) : ℤ :=
  match m.val with
  | 0 => 11922
  | 1 => 11461
  | 2 => 13328
  | 4 => 1329
  | 5 => 1145
  | 8 => 22661
  | 9 => 23998
  | 10 => 17993
  | 16 => 10662
  | 17 => 9305
  | 18 => 11999
  | 20 => 5994
  | 21 => 5027
  | 32 => 12383
  | 33 => 11995
  | 34 => 13328
  | 40 => 22661
  | 41 => 23998
  | 42 => 17993
  | _ => 0

private def loDen (m : ℕ) : ℤ :=
  (sfLoNum (bitAt m 0) (bitAt m 1) (bitAt m 2) (bitAt m 3) : ℤ) *
  (sfLoNum (bitAt m 1) (bitAt m 2) (bitAt m 3) (bitAt m 4) : ℤ) *
  (sfLoNum (bitAt m 2) (bitAt m 3) (bitAt m 4) (bitAt m 5) : ℤ) *
  (sfLoNum (bitAt m 3) (bitAt m 4) (bitAt m 5) (bitAt m 6) : ℤ)

private def loNum (m : ℕ) : ℤ :=
  if !bitAt m 2 && !bitAt m 4 then
    (sfLoNum (bitAt m 0) (bitAt m 1) (bitAt m 2) (!bitAt m 3) : ℤ) *
    (sfLoNum (bitAt m 1) (bitAt m 2) (!bitAt m 3) (bitAt m 4) : ℤ) *
    (sfLoNum (bitAt m 2) (!bitAt m 3) (bitAt m 4) (bitAt m 5) : ℤ) *
    (sfLoNum (!bitAt m 3) (bitAt m 4) (bitAt m 5) (bitAt m 6) : ℤ)
  else 0

private theorem loDen_pos (m : ℕ) : (0 : ℤ) < loDen m := by
  unfold loDen
  have h0 : (0 : ℤ) < sfLoNum (bitAt m 0) (bitAt m 1) (bitAt m 2) (bitAt m 3) := by have := (sfLoNum_bounds (bitAt m 0) (bitAt m 1) (bitAt m 2) (bitAt m 3)).1; omega
  have h1 : (0 : ℤ) < sfLoNum (bitAt m 1) (bitAt m 2) (bitAt m 3) (bitAt m 4) := by have := (sfLoNum_bounds (bitAt m 1) (bitAt m 2) (bitAt m 3) (bitAt m 4)).1; omega
  have h2 : (0 : ℤ) < sfLoNum (bitAt m 2) (bitAt m 3) (bitAt m 4) (bitAt m 5) := by have := (sfLoNum_bounds (bitAt m 2) (bitAt m 3) (bitAt m 4) (bitAt m 5)).1; omega
  have h3 : (0 : ℤ) < sfLoNum (bitAt m 3) (bitAt m 4) (bitAt m 5) (bitAt m 6) := by have := (sfLoNum_bounds (bitAt m 3) (bitAt m 4) (bitAt m 5) (bitAt m 6)).1; omega
  positivity

private theorem lo_mask_ineq : ∀ m : Fin 128, isBlockadedMask 7 m.val = true →
    11998 * loDen m.val ≤
      20000 * loNum m.val + (phiLo ⟨m.val / 2, by omega⟩ - phiLo ⟨m.val % 64, by omega⟩) * loDen m.val := by
  decide

private def wLoFactor {L : ℕ} (hL : 0 < L) (x : Configuration L) (k : Site L) : ℝ :=
  (sfLoNum (x k) (x (cwShift hL k 1)) (x (cwShift hL k 2)) (x (cwShift hL k 3)) : ℝ) / 10000

private def wLo {L : ℕ} (hL : 0 < L) (x : Configuration L) : ℝ :=
  ∏ k : Site L, wLoFactor hL x k

private theorem wLoFactor_bounds {L : ℕ} (hL : 0 < L) (x : Configuration L) (k : Site L) :
    (1 / 2 : ℝ) ≤ wLoFactor hL x k ∧ wLoFactor hL x k ≤ 1 := by
  have hb := sfLoNum_bounds (x k) (x (cwShift hL k 1)) (x (cwShift hL k 2)) (x (cwShift hL k 3))
  have h1 : (5000 : ℝ) ≤ (sfLoNum (x k) (x (cwShift hL k 1)) (x (cwShift hL k 2)) (x (cwShift hL k 3)) : ℝ) := by exact_mod_cast hb.1
  have h2 : (sfLoNum (x k) (x (cwShift hL k 1)) (x (cwShift hL k 2)) (x (cwShift hL k 3)) : ℝ) ≤ 10000 := by exact_mod_cast hb.2
  unfold wLoFactor
  constructor <;> linarith

private theorem finset_prod_le_prod_real {α : Type*} (s : Finset α) (f g : α → ℝ)
    (hf : ∀ a ∈ s, 0 ≤ f a) (hfg : ∀ a ∈ s, f a ≤ g a) : ∏ a ∈ s, f a ≤ ∏ a ∈ s, g a := by
  induction s using Finset.cons_induction with
  | empty => simp
  | cons a s ha ih =>
    rw [Finset.prod_cons, Finset.prod_cons]
    refine mul_le_mul (hfg a (Finset.mem_cons_self a s))
      (ih (fun x hx => hf x (Finset.mem_cons_of_mem hx)) (fun x hx => hfg x (Finset.mem_cons_of_mem hx)))
      (Finset.prod_nonneg fun x hx => hf x (Finset.mem_cons_of_mem hx))
      ((hf a (Finset.mem_cons_self a s)).trans (hfg a (Finset.mem_cons_self a s)))

private theorem wLo_bounds {L : ℕ} (hL : 0 < L) (x : Configuration L) :
    (1 / 2 : ℝ) ^ L ≤ wLo hL x ∧ wLo hL x ≤ 1 := by
  unfold wLo
  constructor
  · calc
      (1 / 2 : ℝ) ^ L = ∏ _k : Site L, (1 / 2 : ℝ) := by simp
      _ ≤ ∏ k : Site L, wLoFactor hL x k :=
        finset_prod_le_prod_real Finset.univ _ _ (fun _ _ => by norm_num) (fun k _ => (wLoFactor_bounds hL x k).1)
  · calc
      ∏ k : Site L, wLoFactor hL x k ≤ ∏ _k : Site L, (1 : ℝ) :=
        finset_prod_le_prod_real Finset.univ _ _
          (fun k _ => by linarith [(wLoFactor_bounds hL x k).1]) (fun k _ => (wLoFactor_bounds hL x k).2)
      _ = 1 := by simp

private theorem wLo_pos {L : ℕ} (hL : 0 < L) (x : Configuration L) : 0 < wLo hL x :=
  lt_of_lt_of_le (by positivity) (wLo_bounds hL x).1

private def mask7 {L : ℕ} (hL : 0 < L) (x : Configuration L) (k : Site L) : Fin 128 :=
  ⟨maskBits (fun r => x (cwShift hL k r)) 7, maskBits_lt _ 7⟩

private theorem bitAt_mask7 {L : ℕ} (hL : 0 < L) (x : Configuration L) (k : Site L) (r : ℕ) (hr : r < 7) :
    bitAt (mask7 hL x k).val r = x (cwShift hL k r) := by
  unfold mask7
  dsimp only
  exact bitAt_maskBits (fun i => x (cwShift hL k i)) 7 r hr

private def mask6 {L : ℕ} (hL : 0 < L) (x : Configuration L) (k : Site L) : Fin 64 :=
  ⟨maskBits (fun r => x (cwShift hL k r)) 6, maskBits_lt _ 6⟩

private theorem wLo_flip_ratio {L : ℕ} (hL : 7 ≤ L) (x : Configuration L) (k : Site L) :
    let hpos : 0 < L := by omega
    let j := cwShift hpos k 3
    (if canFlip x j then wLo hpos (flipAt x j) / wLo hpos x else 0) =
      (loNum (mask7 hpos x k).val : ℝ) / (loDen (mask7 hpos x k).val : ℝ) := by
  intro hpos j
  by_cases hc : canFlip x j
  · rw [ite_eq_left hc]
    let emb4 : Fin 4 ↪ Site L :=
      ⟨fun r => cwShift hpos k r.val, fun a b hab => Fin.ext (cwShift_inj_of_lt hpos k (by clear * - hL a; omega) (by clear * - hL b; omega) hab)⟩
    let S : Finset (Site L) := Finset.univ.map emb4
    have hsplit (y : Configuration L) :
        wLo hpos y = (∏ a ∈ S, wLoFactor hpos y a) * (∏ a ∈ Sᶜ, wLoFactor hpos y a) := by
      unfold wLo; rw [← Finset.prod_mul_prod_compl S]
    have hout : ∏ a ∈ Sᶜ, wLoFactor hpos (flipAt x j) a = ∏ a ∈ Sᶜ, wLoFactor hpos x a := by
      refine Finset.prod_congr rfl fun a ha => ?_
      have hnotin : a ∉ S := Finset.mem_compl.mp ha
      have hne (t : ℕ) (ht : t < 4) : cwShift hpos a t ≠ j := by
        intro heq; apply hnotin
        refine Finset.mem_map.mpr ⟨⟨3 - t, by clear * - ht; omega⟩, Finset.mem_univ _, ?_⟩
        have h1 : cwShift hpos (cwShift hpos k (3 - t)) t = cwShift hpos a t := by
          rw [cwShift_add, show 3 - t + t = 3 by clear * - ht; omega]; exact heq.symm
        exact (cwShiftEquiv hpos t).injective h1
      have h0 : flipAt x j a = x a := by
        have hne0 := hne 0 (by decide); rw [cwShift_zero] at hne0; simp [flipAt, hne0]
      have h1 : flipAt x j (cwShift hpos a 1) = x (cwShift hpos a 1) := by simp [flipAt, hne 1 (by decide)]
      have h2 : flipAt x j (cwShift hpos a 2) = x (cwShift hpos a 2) := by simp [flipAt, hne 2 (by decide)]
      have h3 : flipAt x j (cwShift hpos a 3) = x (cwShift hpos a 3) := by simp [flipAt, hne 3 (by decide)]
      simp only [wLoFactor, h0, h1, h2, h3]
    have hout_pos : 0 < ∏ a ∈ Sᶜ, wLoFactor hpos x a :=
      Finset.prod_pos fun a _ => lt_of_lt_of_le (by norm_num) (wLoFactor_bounds hpos x a).1
    rw [hsplit (flipAt x j), hsplit x, hout, mul_div_mul_right _ _ hout_pos.ne']
    have hprod_S (y : Configuration L) :
        ∏ a ∈ S, wLoFactor hpos y a =
          wLoFactor hpos y (cwShift hpos k 0) * wLoFactor hpos y (cwShift hpos k 1) *
          wLoFactor hpos y (cwShift hpos k 2) * wLoFactor hpos y (cwShift hpos k 3) := by
      dsimp only [S]
      rw [Finset.prod_map, Fin.prod_univ_four]
      rfl
    have hfx_ne (r : ℕ) (hr : r < 7) (h3 : r ≠ 3) :
        flipAt x j (cwShift hpos k r) = x (cwShift hpos k r) := by
      have hne : cwShift hpos k r ≠ j := fun h => h3 (cwShift_inj_of_lt hpos k (by clear * - hL hr; omega) (by clear * - hL; omega) h)
      simp [flipAt, hne]
    have hfx0 : flipAt x j k = x k := by
      have h := hfx_ne 0 (by decide) (by decide); rwa [cwShift_zero] at h
    have hfx3 : flipAt x j (cwShift hpos k 3) = !x (cwShift hpos k 3) := by
      simp [flipAt, j]
    have hbit (r : ℕ) (hr : r < 7) : bitAt (mask7 hpos x k).val r = x (cwShift hpos k r) :=
      bitAt_mask7 hpos x k r hr
    have hbit0 : bitAt (mask7 hpos x k).val 0 = x k := by
      have h := hbit 0 (by decide); rwa [cwShift_zero] at h
    have hct : (!bitAt (mask7 hpos x k).val 2 && !bitAt (mask7 hpos x k).val 4) = true := by
      have hp : previous j = cwShift hpos k 2 := previous_cwShift_succ hpos k 2
      have hn : next j = cwShift hpos k 4 := by rw [next_eq_cwShift_one, cwShift_add]
      rw [canFlip, hp, hn] at hc
      rw [hbit 2 (by decide), hbit 4 (by decide), hc.1, hc.2]; rfl
    have hnum_eq : ∏ a ∈ S, wLoFactor hpos (flipAt x j) a = (loNum (mask7 hpos x k).val : ℝ) / 10000 ^ 4 := by
      rw [hprod_S, loNum, ite_eq_left hct]
      dsimp only [wLoFactor]
      simp only [cwShift_zero, cwShift_add, Nat.reduceAdd]
      rw [hfx0, hfx_ne 1 (by decide) (by decide), hfx_ne 2 (by decide) (by decide),
          hfx3, hfx_ne 4 (by decide) (by decide), hfx_ne 5 (by decide) (by decide),
          hfx_ne 6 (by decide) (by decide),
          hbit0, hbit 1 (by decide), hbit 2 (by decide), hbit 3 (by decide),
          hbit 4 (by decide), hbit 5 (by decide), hbit 6 (by decide)]
      simp only [Int.cast_mul, Int.cast_natCast]
      ring
    have hden_eq : ∏ a ∈ S, wLoFactor hpos x a = (loDen (mask7 hpos x k).val : ℝ) / 10000 ^ 4 := by
      rw [hprod_S, loDen]
      dsimp only [wLoFactor]
      simp only [cwShift_zero, cwShift_add, Nat.reduceAdd]
      rw [hbit0, hbit 1 (by decide), hbit 2 (by decide), hbit 3 (by decide),
          hbit 4 (by decide), hbit 5 (by decide), hbit 6 (by decide)]
      simp only [Int.cast_mul, Int.cast_natCast]
      ring
    rw [hnum_eq, hden_eq, div_div_div_cancel_right₀ (by norm_num : (10000 : ℝ) ^ 4 ≠ 0)]
  · have hcf : ¬((!bitAt (mask7 hpos x k).val 2 && !bitAt (mask7 hpos x k).val 4) = true) := by
      intro hct
      apply hc
      have hp : previous j = cwShift hpos k 2 := previous_cwShift_succ hpos k 2
      have hn : next j = cwShift hpos k 4 := by rw [next_eq_cwShift_one, cwShift_add]
      rw [canFlip, hp, hn]
      rw [bitAt_mask7 hpos x k 2 (by decide), bitAt_mask7 hpos x k 4 (by decide)] at hct
      simpa [Bool.and_eq_true, Bool.not_eq_true'] using hct
    rw [ite_eq_right hc, loNum, ite_eq_right hcf]
    simp

private theorem hPXPReal_submatrix_entry {L : ℕ} (hL : 2 ≤ L) (x y : BlockadedConfiguration L) :
    ((fullPXPReal L).submatrix Subtype.val Subtype.val) x y =
      ∑ j : Site L, if canFlip x.val j ∧ y.val = flipAt x.val j then (1 : ℝ) else 0 := by
  change fullPXPReal L x.val y.val = _
  have hcast := congrFun (congrFun (fullPXPReal_cast L) x.val) y.val
  have hre : fullPXPReal L x.val y.val = (fullPXP L x.val y.val).re := by
    have : ((fullPXPReal L x.val y.val : ℝ) : ℂ) = fullPXP L x.val y.val := by
      simpa using hcast
    rw [← this, Complex.ofReal_re]
  rw [hre]
  have hrest := congrFun (congrFun (fullPXP_restricts hL) x) y
  change fullPXP L x.val y.val = hPXP L x y at hrest
  rw [hrest, hPXP_from_flipping_row hL x y, Complex.re_sum]
  refine Finset.sum_congr rfl fun j _ => ?_
  split_ifs <;> simp

private theorem hPXPReal_weighted_rows_lo {L : ℕ} (hL : 7 ≤ L) (x : BlockadedConfiguration L) :
    ((5999 / 10000 : ℝ) * (L : ℝ)) * wLo (by omega) x.val ≤
      ∑ y : BlockadedConfiguration L, ((fullPXPReal L).submatrix Subtype.val Subtype.val) x y * wLo (by omega) y.val := by
  have hpos : 0 < L := by omega
  have hL2 : 2 ≤ L := by omega
  have hf (j : Site L) :
      ∑ y : BlockadedConfiguration L,
        (if canFlip x.val j ∧ y.val = flipAt x.val j then (1 : ℝ) else 0) * wLo hpos y.val =
        if canFlip x.val j then wLo hpos (flipAt x.val j) else 0 := by
    by_cases h : canFlip x.val j
    · let y₀ : BlockadedConfiguration L := ⟨flipAt x.val j, flipAt_blockaded hL2 x.property h⟩
      have he (y : BlockadedConfiguration L) : y.val = flipAt x.val j ↔ y = y₀ :=
        ⟨fun hy => Subtype.ext hy, fun hy => congrArg Subtype.val hy⟩
      simp only [h, true_and, he, ite_true, ite_mul, one_mul, zero_mul, Finset.sum_ite_eq', Finset.mem_univ, y₀]
    · simp [h]
  have hrow : ∑ y : BlockadedConfiguration L, ((fullPXPReal L).submatrix Subtype.val Subtype.val) x y * wLo hpos y.val =
      ∑ j : Site L, if canFlip x.val j then wLo hpos (flipAt x.val j) else 0 := by
    simp_rw [hPXPReal_submatrix_entry hL2 x, Finset.sum_mul]
    rw [Finset.sum_comm]
    exact Finset.sum_congr rfl fun j _ => hf j
  rw [hrow]
  have hwx := wLo_pos hpos x.val
  rw [← le_div_iff₀ hwx, Finset.sum_div]
  have hreindex : (∑ j : Site L, (if canFlip x.val j then wLo hpos (flipAt x.val j) else 0) / wLo hpos x.val) =
      ∑ k : Site L, (if canFlip x.val (cwShift hpos k 3) then wLo hpos (flipAt x.val (cwShift hpos k 3)) / wLo hpos x.val else 0) := by
    rw [← (cwShiftEquiv hpos 3).sum_comp]
    refine Finset.sum_congr rfl fun k _ => ?_
    change (if canFlip x.val (cwShift hpos k 3) then wLo hpos (flipAt x.val (cwShift hpos k 3)) else 0) / wLo hpos x.val = _
    split_ifs <;> simp
  rw [hreindex]
  have htele : ∑ k : Site L, ((phiLo (mask6 hpos x.val (next k)) : ℝ) - (phiLo (mask6 hpos x.val k) : ℝ)) / 20000 = 0 := by
    simp_rw [sub_div, Finset.sum_sub_distrib]
    have hbij : (∑ k : Site L, (phiLo (mask6 hpos x.val (next k)) : ℝ) / 20000) =
        ∑ k : Site L, (phiLo (mask6 hpos x.val k) : ℝ) / 20000 := by
      have h1 : ∀ k : Site L, next k = cwShiftEquiv hpos 1 k := fun k => next_eq_cwShift_one hpos k
      simp_rw [h1]
      exact (cwShiftEquiv hpos 1).sum_comp (fun k => (phiLo (mask6 hpos x.val k) : ℝ) / 20000)
    linarith
  have hedge (k : Site L) :
      (5999 / 10000 : ℝ) ≤
        (if canFlip x.val (cwShift hpos k 3) then wLo hpos (flipAt x.val (cwShift hpos k 3)) / wLo hpos x.val else 0) +
          ((phiLo (mask6 hpos x.val (next k)) : ℝ) - (phiLo (mask6 hpos x.val k) : ℝ)) / 20000 := by
    rw [wLo_flip_ratio hL x.val k]
    have hblk : isBlockadedMask 7 (mask7 hpos x.val k).val = true :=
      isBlockadedMask_of_blockaded hpos x.property k 7
    have hineq := lo_mask_ineq (mask7 hpos x.val k) hblk
    have hcast : (11998 : ℝ) * (loDen (mask7 hpos x.val k).val : ℝ) ≤
        (20000 : ℝ) * (loNum (mask7 hpos x.val k).val : ℝ) +
        ((phiLo ⟨(mask7 hpos x.val k).val / 2, by omega⟩ : ℝ) -
         (phiLo ⟨(mask7 hpos x.val k).val % 64, by omega⟩ : ℝ)) * (loDen (mask7 hpos x.val k).val : ℝ) := by
      exact_mod_cast hineq
    have hnext : (⟨(mask7 hpos x.val k).val / 2, by omega⟩ : Fin 64) = mask6 hpos x.val (next k) := by
      ext; dsimp [mask7, mask6]; rw [maskBits_div_two]
      congr 1; funext r; rw [cwShift_next]
    have hcur : (⟨(mask7 hpos x.val k).val % 64, by omega⟩ : Fin 64) = mask6 hpos x.val k := by
      ext; dsimp [mask7, mask6]; exact maskBits_mod_pow _ 6
    rw [hnext, hcur] at hcast
    have hden_pos : (0 : ℝ) < (loDen (mask7 hpos x.val k).val : ℝ) := by exact_mod_cast loDen_pos _
    rw [div_add_div _ _ hden_pos.ne' (by norm_num : (20000 : ℝ) ≠ 0)]
    rw [le_div_iff₀ (by positivity)]
    linarith
  have hsum := Finset.sum_le_sum fun k (_ : k ∈ (Finset.univ : Finset (Site L))) => hedge k
  rw [Finset.sum_add_distrib, htele, add_zero, Finset.sum_const, Finset.card_univ,
    Fintype.card_fin, nsmul_eq_mul, mul_comm] at hsum
  exact hsum

private theorem nonneg_pow_nonneg {I : Type*} [Fintype I] [DecidableEq I]
    (A : Matrix I I ℝ) (hnn : ∀ i j, 0 ≤ A i j) : ∀ k i j, 0 ≤ (A ^ k) i j
  | 0, i, j => by simp [Matrix.one_apply]; split_ifs <;> norm_num
  | k + 1, i, j => by
    rw [pow_succ, Matrix.mul_apply]
    exact Finset.sum_nonneg fun m _ => mul_nonneg (nonneg_pow_nonneg A hnn k i m) (hnn m j)

private theorem weighted_row_pow_lb {I : Type*} [Fintype I] [DecidableEq I]
    (A : Matrix I I ℝ) (v : I → ℝ) (d : ℝ) (hd : 0 ≤ d) (hnn : ∀ i j, 0 ≤ A i j)
    (hrow : ∀ i, d * v i ≤ ∑ j, A i j * v j) :
    ∀ k i, d ^ k * v i ≤ ∑ j, (A ^ k) i j * v j
  | 0, i => by simp [Matrix.one_apply]
  | k + 1, i => by
    calc
      d ^ (k + 1) * v i = d * (d ^ k * v i) := by rw [pow_succ']; ring
      _ ≤ d * ∑ m, (A ^ k) i m * v m := mul_le_mul_of_nonneg_left (weighted_row_pow_lb A v d hd hnn hrow k i) hd
      _ = ∑ m, (A ^ k) i m * (d * v m) := by rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun m _ => by ring
      _ ≤ ∑ m, (A ^ k) i m * (∑ j, A m j * v j) :=
        Finset.sum_le_sum fun m _ => mul_le_mul_of_nonneg_left (hrow m) (nonneg_pow_nonneg A hnn k i m)
      _ = ∑ j, (A ^ (k + 1)) i j * v j := by
        simp_rw [Finset.mul_sum]
        rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun j _ => ?_
        rw [pow_succ, Matrix.mul_apply, Finset.sum_mul]
        refine Finset.sum_congr rfl fun m _ => by ring

private theorem symmetric_weighted_row_exp_diagonal_lb {I : Type*} [Fintype I] [DecidableEq I] [Nonempty I]
    (A : Matrix I I ℝ) (v : I → ℝ) (s d : ℝ) (hs : 0 ≤ s) (hd : 0 ≤ d)
    (hsym : Aᵀ = A) (hnn : ∀ i j, 0 ≤ A i j) (hv : ∀ i, 0 < v i)
    (hrow : ∀ i, d * v i ≤ ∑ j, A i j * v j) (q : I) :
    Real.exp (2 * s * d) * (v q) ^ 2 / (∑ j, (v j) ^ 2) ≤ (NormedSpace.exp ((2 * s) • A)) q q := by
  let E := NormedSpace.exp (s • A)
  have hET : Eᵀ = E := by
    dsimp [E]; rw [← Matrix.exp_transpose, Matrix.transpose_smul, hsym]
  have hSym (j : I) : E j q = E q j := congrFun (congrFun hET q) j
  have hdiag : (NormedSpace.exp ((2 * s) • A)) q q = ∑ j, (E q j) ^ 2 := by
    rw [show (2 * s) • A = s • A + s • A by rw [two_mul, add_smul],
      Matrix.exp_add_of_commute _ _ (Commute.refl (s • A))]
    change (E * E) q q = _
    simp [Matrix.mul_apply, hSym, pow_two]
  let wMap : Matrix I I ℝ →+ ℝ :=
    { toFun := fun B => ∑ j, B q j * v j
      map_zero' := by simp
      map_add' := fun _ _ => by simp [add_mul, Finset.sum_add_distrib] }
  have hc : Continuous wMap := by
    change Continuous (fun B : Matrix I I ℝ => ∑ j, B q j * v j)
    exact continuous_finsetSum _ fun j _ => (continuous_id.matrix_elem q j).mul continuous_const
  have ha := (NormedSpace.exp_series_hasSum_exp' (𝕂 := ℝ) (s • A)).map wMap hc
  have hb := (NormedSpace.exp_series_hasSum_exp' (𝕂 := ℝ) (s * d)).mul_right (v q)
  have hterm : ∀ k : ℕ, ((↑k.factorial : ℝ)⁻¹ • (s * d) ^ k) * v q ≤
      wMap ((↑k.factorial : ℝ)⁻¹ • (s • A) ^ k) := by
    intro k
    change (↑k.factorial : ℝ)⁻¹ * (s * d) ^ k * v q ≤ ∑ j, (((↑k.factorial : ℝ)⁻¹ • (s • A) ^ k) : Matrix I I ℝ) q j * v j
    simp only [smul_pow, Matrix.smul_apply, smul_eq_mul, mul_assoc, ← Finset.mul_sum, mul_pow]
    have hcoeff : 0 ≤ (↑k.factorial : ℝ)⁻¹ * s ^ k := by positivity
    calc
      (↑k.factorial : ℝ)⁻¹ * (s ^ k * (d ^ k * v q)) = ((↑k.factorial : ℝ)⁻¹ * s ^ k) * (d ^ k * v q) := by ring
      _ ≤ ((↑k.factorial : ℝ)⁻¹ * s ^ k) * (∑ j, (A ^ k) q j * v j) :=
        mul_le_mul_of_nonneg_left (weighted_row_pow_lb A v d hd hnn hrow k q) hcoeff
      _ = (↑k.factorial : ℝ)⁻¹ * (s ^ k * ∑ j, (A ^ k) q j * v j) := by ring
  have hexp_lb : Real.exp (s * d) * v q ≤ ∑ j, E q j * v j := by
    rw [Real.exp_eq_exp_ℝ]
    exact hasSum_le hterm hb ha
  have hcs : (∑ j : I, E q j * v j) ^ 2 ≤ (∑ j : I, (E q j) ^ 2) * (∑ j : I, (v j) ^ 2) :=
    Finset.sum_mul_sq_le_sq_mul_sq Finset.univ (fun j => E q j) v
  have hsq : (Real.exp (s * d) * v q) ^ 2 ≤ (NormedSpace.exp ((2 * s) • A)) q q * (∑ j : I, (v j) ^ 2) := by
    rw [hdiag]
    exact (pow_le_pow_left₀ (mul_nonneg (Real.exp_nonneg _) (hv q).le) hexp_lb 2).trans hcs
  have hden : 0 < ∑ j : I, (v j) ^ 2 :=
    Finset.sum_pos (fun j _ => sq_pos_of_pos (hv j)) Finset.univ_nonempty
  rw [div_le_iff₀ hden]
  calc
    Real.exp (2 * s * d) * (v q) ^ 2 = (Real.exp (s * d) * v q) ^ 2 := by
      rw [mul_pow, pow_two (Real.exp _), ← Real.exp_add]; congr 2; ring
    _ ≤ _ := hsq

private theorem hPXP_neel_norm_pressure_tight {L : ℕ} (hL : 7 ≤ L) (he : Even L) (s : ℝ) (hs : 0 ≤ s) :
    let bound := Real.exp (2 * s * ((5999 / 10000 : ℝ) * (L : ℝ))) / (8 : ℝ) ^ L
    bound ≤ ‖WithLp.toLp 2 ((matrixFlow (hPXP L) s).mulVec (neel L 0))‖ ^ 2 ∧
    bound ≤ ‖WithLp.toLp 2 ((matrixFlow (hPXP L) (-s)).mulVec (neel L 0))‖ ^ 2 := by
  have hL2 : 2 ≤ L := by omega
  have hpos : 0 < L := by omega
  let q := evenNeel he
  have : Nonempty (BlockadedConfiguration L) := ⟨q⟩
  let e : BlockadedConfiguration L ↪ Configuration L := ⟨Subtype.val, Subtype.val_injective⟩
  let B : Matrix (BlockadedConfiguration L) (BlockadedConfiguration L) ℝ := (fullPXPReal L).submatrix e e
  have hBsym : Bᵀ = B := by
    ext x y
    rw [Matrix.transpose_apply]
    change fullPXPReal L y.val x.val = fullPXPReal L x.val y.val
    have h1 := hPXPReal_submatrix_entry hL2 y x
    have h2 := hPXPReal_submatrix_entry hL2 x y
    change fullPXPReal L y.val x.val = _ at h1
    change fullPXPReal L x.val y.val = _ at h2
    rw [h1, h2]
    refine Finset.sum_congr rfl fun j _ => ?_
    by_cases hc : canFlip x.val j ∧ y.val = flipAt x.val j
    · rcases hc with ⟨hcf, hy⟩
      have hcf' : canFlip y.val j := by rw [hy]; exact (canFlip_flipAt hL2 x.val j).mpr hcf
      have hx' : x.val = flipAt y.val j := by rw [hy, flipAt_flipAt]
      rw [ite_eq_left ⟨hcf', hx'⟩, ite_eq_left ⟨hcf, hy⟩]
    · have hc' : ¬(canFlip y.val j ∧ x.val = flipAt y.val j) := by
        rintro ⟨hcf', hx'⟩
        exact hc ⟨by rw [hx']; exact (canFlip_flipAt hL2 y.val j).mpr hcf', by rw [hx', flipAt_flipAt]⟩
      rw [ite_eq_right hc', ite_eq_right hc]
  have hBnn : ∀ x y, 0 ≤ B x y := fun x y => fullPXPReal_nonneg L x.val y.val
  have hlb := symmetric_weighted_row_exp_diagonal_lb B (fun x => wLo hpos x.val) s ((5999 / 10000 : ℝ) * (L : ℝ))
    hs (by positivity) hBsym hBnn (fun x => wLo_pos hpos x.val) (hPXPReal_weighted_rows_lo hL) q
  have hsum_v : ∑ y : BlockadedConfiguration L, (wLo hpos y.val) ^ 2 ≤ (2 : ℝ) ^ L := by
    calc
      ∑ y : BlockadedConfiguration L, (wLo hpos y.val) ^ 2 ≤ ∑ _y : BlockadedConfiguration L, (1 : ℝ) :=
        Finset.sum_le_sum fun y _ => by
          have hb := (wLo_bounds hpos y.val).2
          have hp := (wLo_pos hpos y.val).le
          nlinarith
      _ = (Fintype.card (BlockadedConfiguration L) : ℝ) := by simp
      _ ≤ (Fintype.card (Configuration L) : ℝ) := by exact_mod_cast Fintype.card_subtype_le _
      _ = (2 : ℝ) ^ L := by simp [Configuration, Site]
  have hvq : (1 / 4 : ℝ) ^ L ≤ (wLo hpos q.val) ^ 2 := by
    have h1 := (wLo_bounds hpos q.val).1
    calc
      (1 / 4 : ℝ) ^ L = ((1 / 2 : ℝ) ^ L) ^ 2 := by rw [← pow_mul, mul_comm L 2, pow_mul]; norm_num
      _ ≤ (wLo hpos q.val) ^ 2 := pow_le_pow_left₀ (by positivity) h1 2
  have hsum_pos : 0 < ∑ y : BlockadedConfiguration L, (wLo hpos y.val) ^ 2 :=
    Finset.sum_pos (fun y _ => sq_pos_of_pos (wLo_pos hpos y.val)) Finset.univ_nonempty
  have hbase_lb : Real.exp (2 * s * ((5999 / 10000 : ℝ) * (L : ℝ))) / (8 : ℝ) ^ L ≤
      (NormedSpace.exp ((2 * s) • fullPXPReal L)) q.val q.val := by
    have h1 : Real.exp (2 * s * ((5999 / 10000 : ℝ) * (L : ℝ))) / (8 : ℝ) ^ L ≤
        Real.exp (2 * s * ((5999 / 10000 : ℝ) * (L : ℝ))) * (wLo hpos q.val) ^ 2 /
          (∑ y : BlockadedConfiguration L, (wLo hpos y.val) ^ 2) := by
      rw [div_le_div_iff₀ (by positivity) hsum_pos]
      have h8 : (8 : ℝ) ^ L * (1 / 4 : ℝ) ^ L = (2 : ℝ) ^ L := by rw [← mul_pow]; norm_num
      calc
        Real.exp (2 * s * ((5999 / 10000 : ℝ) * (L : ℝ))) * (∑ y : BlockadedConfiguration L, (wLo hpos y.val) ^ 2)
            ≤ Real.exp (2 * s * ((5999 / 10000 : ℝ) * (L : ℝ))) * (2 : ℝ) ^ L :=
          mul_le_mul_of_nonneg_left hsum_v (Real.exp_nonneg _)
        _ = Real.exp (2 * s * ((5999 / 10000 : ℝ) * (L : ℝ))) * (1 / 4 : ℝ) ^ L * (8 : ℝ) ^ L := by
          rw [← h8]; ring
        _ ≤ Real.exp (2 * s * ((5999 / 10000 : ℝ) * (L : ℝ))) * (wLo hpos q.val) ^ 2 * (8 : ℝ) ^ L := by
          gcongr
    exact h1.trans (hlb.trans (compress_exp_entry_le (fullPXPReal L) e (fullPXPReal_nonneg L) (2 * s) (by positivity) q q))
  have hrestrict (u : ℝ) : matrixFlow (hPXP L) u q q = (matrixFlow (fullPXP L) u) q.val q.val := by
    have hu : PreservesBlockade (u • fullPXP L) := preservesBlockade_smul (fullPXP_preservesBlockade hL2) (u : ℂ)
    have hr : restrictBlockade (u • fullPXP L) = u • hPXP L := congrArg (u • ·) (fullPXP_restricts hL2)
    have h := (restrictBlockade_exp hu).trans (congrArg NormedSpace.exp hr)
    exact (congrArg (fun M : BlockadedMatrix L => M q q) h).symm
  have hdiag : ((NormedSpace.exp ((2 * s) • fullPXP L)) q.val q.val).re =
      (NormedSpace.exp ((2 * s) • fullPXPReal L)) q.val q.val := by
    rw [← exp_fullPXP_cast L (2 * s), Matrix.map_apply, Complex.ofReal_re]
  rw [neel_eq_basis he, norm_exp_mul_basis_sq _ (hPXP_isHermitian hL2),
    norm_exp_mul_basis_sq _ (hPXP_isHermitian hL2), mul_neg]
  refine ⟨?_, ?_⟩
  · rw [hrestrict, matrixFlow, hdiag]; exact hbase_lb
  · rw [hrestrict, matrixFlow, fullPXP_exp_diagonal_sign, hdiag]; exact hbase_lb

private theorem spacing_of_general_pressure (sites s base gap err rho logC : ℝ)
    (hSites : 0 < sites) (hs : 0 < s)
    (hPlus : Real.exp ((2 * s * rho - logC) * sites) ≤
      (Real.exp (s * sites * err) * Real.exp (s * (base + sites * gap))) ^ 2)
    (hMinus : Real.exp ((2 * s * rho - logC) * sites) ≤
      (Real.exp (s * sites * err) * Real.exp (-s * base)) ^ 2) :
    2 * rho - logC / s - 2 * err ≤ gap := by
  have hExp (x y : ℝ) : (Real.exp x * Real.exp y) ^ 2 = Real.exp (2 * (x + y)) := by
    rw [← Real.exp_add, pow_two, ← Real.exp_add, two_mul]
  rw [hExp, Real.exp_le_exp] at hPlus hMinus
  have hSum : (2 * s * rho - logC) * sites ≤ s * sites * (2 * err + gap) := by nlinarith only [hPlus, hMinus]
  have hDiv : 2 * s * rho - logC ≤ s * (2 * err + gap) := by
    apply le_of_mul_le_mul_right _ hSites
    convert hSum using 1; ring
  have hEq : (logC / s) * s = logC := div_mul_cancel₀ logC hs.ne'
  apply le_of_mul_le_mul_right _ hs
  calc
    (2 * rho - logC / s - 2 * err) * s = 2 * s * rho - logC - (2 * err) * s := by
      rw [sub_mul, sub_mul, hEq]; ring
    _ ≤ gap * s := by nlinarith only [hDiv]

private theorem tower_spacing_lower_tight {L : ℕ} (hL : 7 ≤ L) (he : Even L) (r : ℕ) (terms : Interaction L)
    (ha : IsAdmissible r terms) (base gap : ℝ) (hgap : 0 < gap)
    (states : Fin (L + 1) → BlockadedConfiguration L → ℂ)
    (energies : ∀ k, (parent terms).mulVec (states k) = ((base + (k.val : ℝ) * gap : ℝ) : ℂ) • states k)
    (span_eq : Submodule.span ℂ (Set.range states) = cyclicSubspace (parent terms) (neel L 0))
    (s : ℝ) (hs : 0 < s) :
    (11998 / 10000 : ℝ) - Real.log 8 / s - 2 * localImaginaryFactor r s * interactionNorm terms ≤ gap := by
  have hL2 : 2 ≤ L := by omega
  have hParent := parent_isHermitian hL2 r terms ha
  have hPlus := tower_neel_exp_upper he _ hParent base gap hgap states energies span_eq
    s (s * (base + L * gap)) (fun k => by
      have hk : (k.val : ℝ) ≤ L := by exact_mod_cast Nat.le_of_lt_succ k.isLt
      gcongr)
  have hMinus := tower_neel_exp_upper he _ hParent base gap hgap states energies span_eq
    (-s) (-s * base) (fun k => by
      have hk : 0 ≤ (k.val : ℝ) * gap := by positivity
      nlinarith [mul_nonneg hs.le hk])
  have hcPlus := parent_neel_imaginary_comparison hL2 r terms ha (1 : ℝ) (by simp) s hs.le
  simp only [one_smul] at hcPlus
  have hcMinus := parent_neel_imaginary_comparison hL2 r terms ha (-1 : ℝ) (by simp) s hs.le
  have hf (H : BlockadedMatrix L) : matrixFlow ((-1 : ℝ) • H) s = matrixFlow H (-s) := by
    simp only [matrixFlow, neg_smul, one_smul, smul_neg]
  simp only [hf] at hcMinus
  have hp := hPXP_neel_norm_pressure_tight hL he s hs.le
  have hform : Real.exp (2 * s * ((5999 / 10000 : ℝ) * (L : ℝ))) / (8 : ℝ) ^ L =
      Real.exp ((2 * s * (5999 / 10000 : ℝ) - Real.log 8) * (L : ℝ)) := by
    have hden : (8 : ℝ) ^ L = Real.exp ((L : ℝ) * Real.log 8) := by
      rw [Real.exp_nat_mul, Real.exp_log (by norm_num)]
    rw [hden, ← Real.exp_sub]; congr 1; ring
  dsimp only at hp
  rw [hform] at hp
  have hpositive : 0 < (L : ℝ) := by exact_mod_cast (show 0 < L by omega)
  have hb := spacing_of_general_pressure (L : ℝ) s base gap
    (localImaginaryFactor r s * interactionNorm terms) (5999 / 10000 : ℝ) (Real.log 8) hpositive hs
    (hp.1.trans (pow_le_pow_left₀ (norm_nonneg _)
      (hcPlus.trans (mul_le_mul_of_nonneg_left hPlus (Real.exp_nonneg _))) 2))
    (hp.2.trans (pow_le_pow_left₀ (norm_nonneg _)
      (hcMinus.trans (mul_le_mul_of_nonneg_left hMinus (Real.exp_nonneg _))) 2))
  linarith

def tightNormFloor (r : ℕ) : ℝ :=
  min (1 / 1000000) (1 / (100000 * localImaginaryFactor r 500000))

theorem tightNormFloor_pos (r : ℕ) : 0 < tightNormFloor r := by
  unfold tightNormFloor localImaginaryFactor
  exact lt_min (by norm_num) (by positivity)

theorem tight_revival_time_window {L : ℕ} (hL : 9 ≤ L) (he : Even L) (r : ℕ)
    (terms : Interaction L) (ha : IsAdmissible r terms)
    (base gap : ℝ) (hgap : 0 < gap)
    (states : Fin (L + 1) → BlockadedConfiguration L → ℂ)
    (energies : ∀ k, states k ≠ 0 ∧
      (parent terms).mulVec (states k) = ((base + (k.val : ℝ) * gap : ℝ) : ℂ) • states k)
    (span_eq : Submodule.span ℂ (Set.range states) = cyclicSubspace (parent terms) (neel L 0))
    (hsmall : interactionNorm terms ≤ tightNormFloor r) :
    519 / 100 ≤ 2 * Real.pi / gap ∧ 2 * Real.pi / gap ≤ 5238 / 1000 := by
  let eps := interactionNorm terms
  let M := localImaginaryFactor r 500000
  have hM : 0 < M := Real.exp_pos _
  have hsmall1 : eps ≤ 1 / 1000000 := hsmall.trans (min_le_left _ _)
  have hsmall2 : eps * (100000 * M) ≤ 1 :=
    (le_div_iff₀ (mul_pos (by norm_num) hM)).mp (hsmall.trans (min_le_right _ _))
  have herr : 2 * M * eps ≤ 1 / 50000 := by nlinarith only [hsmall2]
  have hup := tower_spacing_upper_hi hL ha base gap states energies
  have hlo := tower_spacing_lower_tight (by omega) he r terms ha base gap hgap states
    (fun k => (energies k).2) span_eq 500000 (by norm_num)
  have hlog8 : Real.log 8 ≤ 3 := by
    have h2 : Real.log 2 ≤ 1 := by linarith [Real.log_le_sub_one_of_pos (by norm_num : (0 : ℝ) < 2)]
    have h8 : (8 : ℝ) = 2 ^ 3 := by norm_num
    rw [h8, Real.log_pow]; push_cast; linarith
  have hgap_lo : (11997 / 10000 : ℝ) ≤ gap := by linarith
  have hgap_hi : gap ≤ (12105 / 10000 : ℝ) := by linarith
  have hpi_lo : (31415 / 10000 : ℝ) < Real.pi := by linarith [Real.pi_gt_d4]
  have hpi_hi : Real.pi < (31416 / 10000 : ℝ) := by linarith [Real.pi_lt_d4]
  constructor
  · rw [le_div_iff₀ hgap]; nlinarith
  · rw [div_le_iff₀ hgap]; nlinarith

end TightCollatzWielandt

-- ============================================================================
-- PART 2: Tight K=33 Cut (Factor-of-2 Improvement) + Single-Point Reduction
--         + Frozen-Boundary & Occupation-Phase Isomorphism to M=29 Open PXP
-- ============================================================================

section TightCut33

variable {L : ℕ}

private theorem matrixConjugation_projected_boundary_chain_tight {I : Type*} [Fintype I] [DecidableEq I]
    [Nonempty I] (G B : ℕ → Matrix I I ℂ) (A : Matrix I I ℂ)
    (hskew : ∀ n, star (G n) = -G n) (hdiff : ∀ n, G n - G (n + 1) = B n)
    (hbase : ∀ u, 0 ≤ u → ‖operatorCommutator (B 0) (matrixConjugation (G 0) u A)‖ ≤ 1)
    (hstep : ∀ n u, 0 ≤ u → ‖operatorCommutator (B (n + 1)) (matrixConjugation (G (n + 1)) u A)‖ ≤
      ‖matrixConjugation (G (n + 1)) u A - matrixConjugation (G n) u A‖) :
    ∀ n t, 0 ≤ t → ‖matrixConjugation (G n) t A - matrixConjugation (G (n + 1)) t A‖ ≤
      t ^ (n + 1) / ((n + 1)! : ℕ) := by
  intro n
  induction n with
  | zero =>
    intro t ht
    have h := matrixConjugation_diff_le_power (G 1) (G 0) A (hskew 1) ht 0 1 (fun u hu => by
      rw [hdiff 0]
      simp only [pow_zero, mul_one, Nat.factorial_zero, Nat.cast_one, div_one]
      exact hbase u hu.1)
    simpa only [one_mul] using h
  | succ n ih =>
    intro t ht
    have h := matrixConjugation_diff_le_power (G (n + 2)) (G (n + 1)) A (hskew (n + 2)) ht (n + 1) 1 (fun u hu => by
      rw [hdiff (n + 1), one_mul]
      refine (hstep n u hu.1).trans ?_
      rw [norm_sub_rev]
      exact ih u hu.1)
    simpa only [one_mul] using h

private def short33Sides (L : ℕ) (reverse : Bool) (n : ℕ) : Finset (Site L) :=
  if reverse then centersIn L 1 (min (15 + n) 32) else centersIn L (17 - n) 31

private def short33Edge (hL : 76 ≤ L) (reverse : Bool) (n : ℕ) : Site L :=
  cutSite hL (if reverse then 16 + min n 16 else 16 - n) (by split <;> omega)

private theorem short33Sides_step (hL : 76 ≤ L) (reverse : Bool) {n : ℕ} (hn : n ≤ 16) :
    short33Sides L reverse (n + 1) = insert (short33Edge hL reverse n) (short33Sides L reverse n) := by
  ext i
  cases reverse <;>
    simp only [short33Sides, short33Edge, cutSite, Bool.false_eq_true, ite_false, ite_true,
      mem_centersIn, Finset.mem_insert, Fin.ext_iff] <;> omega

private theorem short33Edge_notMem (hL : 76 ≤ L) (reverse : Bool) {n : ℕ} (hn : n ≤ 16) :
    short33Edge hL reverse n ∉ short33Sides L reverse n := by
  cases reverse <;>
    simp only [short33Sides, short33Edge, cutSite, Bool.false_eq_true, ite_false, ite_true,
      mem_centersIn] <;> omega

private theorem short33Sides_saturated (reverse : Bool) {n : ℕ} (hn : 16 < n) :
    short33Sides L reverse (n + 1) = short33Sides L reverse n := by
  ext i
  cases reverse <;>
    simp only [short33Sides, Bool.false_eq_true, ite_false, ite_true, mem_centersIn] <;> omega

private theorem short33Sides_sixteen (reverse : Bool) : short33Sides L reverse 16 = centersIn L 1 31 := by
  cases reverse <;> rfl

private def short33Increment (hL : 76 ≤ L) (reverse : Bool) (n : ℕ) : FullMatrix L :=
  if n ≤ 16 then -realtimeGenerator (fullFlipTerm (short33Edge hL reverse n)) else 0

private theorem short33Generator_step (hL : 76 ≤ L) (reverse : Bool) (n : ℕ) :
    cutGenerator (short33Sides L reverse n) - cutGenerator (short33Sides L reverse (n + 1)) =
      short33Increment hL reverse n := by
  by_cases hn : n ≤ 16
  · rw [short33Sides_step hL reverse hn]
    simp only [cutGenerator, Finset.sum_insert (short33Edge_notMem hL reverse hn), short33Increment, ite_eq_left hn]
    abel
  · rw [short33Sides_saturated reverse (by omega : 16 < n)]
    simp [short33Increment, hn]

private theorem short33_boundary_step (hL : 76 ≤ L) (reverse : Bool) {n : ℕ} (hn : n + 1 ≤ 16) (t : ℝ) :
    let B := realtimeGenerator (fullFlipTerm (short33Edge hL reverse (n + 1)))
    let P := siteVacancy (cutSite hL 16 (by decide))
    let Y := cutGenerator (short33Sides L reverse (n + 1))
    let Z := cutGenerator (short33Sides L reverse n)
    ‖operatorCommutator B (matrixConjugation Y t P)‖ ≤
      ‖matrixConjugation Y t P - matrixConjugation Z t P‖ := by
  let i := short33Edge hL reverse n
  let j := short33Edge hL reverse (n + 1)
  let k := cutSite hL 16 (by decide)
  have hji : j ≠ i := by
    rw [ne_eq, Fin.ext_iff]
    cases reverse <;> simp only [i, j, short33Edge, cutSite, Bool.false_eq_true, ite_false, ite_true] <;> omega
  have hjk : j ≠ k := by
    rw [ne_eq, Fin.ext_iff]
    cases reverse <;> simp only [j, k, short33Edge, cutSite, Bool.false_eq_true, ite_false, ite_true] <;> omega
  have hneighbor : j = previous i ∨ j = next i := by
    cases reverse
    · left
      apply Fin.ext; rw [previous_value]
      simp only [i, j, short33Edge, cutSite, Bool.false_eq_true, ite_false]
      rw [ite_eq_right (by omega)]; omega
    · right
      apply Fin.ext; rw [next_value]
      simp only [i, j, short33Edge, cutSite, ite_true]
      rw [ite_eq_right (by omega)]; omega
  have hS (a : Site L) (ha : a ∈ short33Sides L reverse n) :
      1 ≤ a.val ∧ a.val ≤ 71 ∧ (j.val + 2 ≤ a.val ∨ a.val + 2 ≤ j.val) := by
    cases reverse <;>
      simp only [short33Sides, j, short33Edge, cutSite, Bool.false_eq_true, ite_false, ite_true,
        mem_centersIn] at ha ⊢ <;> omega
  dsimp only
  rw [short33Sides_step hL reverse (by omega : n ≤ 16)]
  exact cut_boundary_flip_commutator_le (by omega) (short33Sides L reverse n)
    (short33Edge_notMem hL reverse (by omega)) hji hjk hneighbor hS t

private theorem short33_side_diff_bound (hL : 76 ≤ L) (reverse : Bool) (n : ℕ) (t : ℝ) (ht : 0 ≤ t) :
    let P := siteVacancy (cutSite hL 16 (by decide))
    ‖matrixConjugation (cutGenerator (short33Sides L reverse n)) t P -
      matrixConjugation (cutGenerator (short33Sides L reverse (n + 1))) t P‖ ≤
      t ^ (n + 1) / ((n + 1)! : ℕ) := by
  let P := siteVacancy (cutSite hL 16 (by decide))
  let G (k : ℕ) := cutGenerator (short33Sides L reverse k)
  let B := short33Increment hL reverse
  have hcomm0 : Commute (G 0) P := by
    unfold G cutGenerator
    apply Commute.sum_left
    intro a ha
    have hne : a ≠ cutSite hL 16 (by decide) := by
      intro heq
      cases reverse <;> simp only [short33Sides, cutSite, Bool.false_eq_true, ite_false, ite_true,
        mem_centersIn, Fin.ext_iff] at ha heq <;> omega
    exact (fullFlipTerm_siteVacancy_commute hne).smul_left (-Complex.I)
  have hbase (u : ℝ) (_hu : 0 ≤ u) : ‖operatorCommutator (B 0) (matrixConjugation (G 0) u P)‖ ≤ 1 := by
    have hfix : matrixConjugation (G 0) u P = P := by
      unfold matrixConjugation
      have hexp : Commute (matrixFlow (G 0) u) P := (hcomm0.smul_left (u : ℂ)).exp_left
      rw [hexp.eq, mul_assoc, matrixFlow, matrixFlow, ← Matrix.exp_add_of_commute _ _
        ((Commute.refl (G 0)).smul_left u |>.smul_right (-u)), ← add_smul, add_neg_cancel,
        zero_smul, NormedSpace.exp_zero, mul_one]
    rw [hfix]
    have hedge0 : short33Edge hL reverse 0 = cutSite hL 16 (by decide) := by
      cases reverse <;> ext <;> simp [short33Edge, cutSite]
    simp only [B, short33Increment, Nat.zero_le, ite_true, hedge0, operatorCommutator_neg_left, norm_neg,
      realtimeGenerator, operatorCommutator_smul_left, norm_smul, Complex.norm_I, one_mul]
    exact fullFlipTerm_siteVacancy_commutator_norm_le _
  have hstep (k : ℕ) (u : ℝ) (_hu : 0 ≤ u) :
      ‖operatorCommutator (B (k + 1)) (matrixConjugation (G (k + 1)) u P)‖ ≤
        ‖matrixConjugation (G (k + 1)) u P - matrixConjugation (G k) u P‖ := by
    by_cases hk : k + 1 ≤ 16
    · simpa only [B, G, P, short33Increment, ite_eq_left hk, operatorCommutator_neg_left, norm_neg]
        using short33_boundary_step hL reverse hk u
    · simp [B, short33Increment, hk, operatorCommutator]
  exact matrixConjugation_projected_boundary_chain_tight G B P
    (fun _ => cutGenerator_skew (by omega) _) (short33Generator_step hL reverse) hbase hstep n t ht

theorem short33_omitted_bare_commutator_bound (hL : 76 ≤ L) (t : ℝ) (ht : 0 ≤ t) :
    let P := siteVacancy (cutSite hL 16 (by decide))
    let Y := cutGenerator (centersIn L 1 31)
    ‖operatorCommutator (realtimeGenerator (fullPXP L) - Y) (matrixConjugation Y t P)‖ ≤
      2 * t ^ 16 / (16 ! : ℕ) := by
  have hside (reverse : Bool) :
      ‖operatorCommutator (realtimeGenerator (fullFlipTerm (short33Edge hL reverse 16)))
        (matrixConjugation (cutGenerator (centersIn L 1 31)) t (siteVacancy (cutSite hL 16 (by decide))))‖ ≤
          t ^ 16 / (16 ! : ℕ) := by
    have hstep := short33_boundary_step hL reverse (n := 15) (by decide) t
    dsimp only at hstep
    rw [norm_sub_rev] at hstep
    have h := hstep.trans (short33_side_diff_bound hL reverse 15 t ht)
    rwa [show 15 + 1 = 16 by decide, short33Sides_sixteen] at h
  have h := omitted_bare_commutator_of_adjacent hL (m := 32) (by decide) (by decide)
    (cutSite hL 16 (by decide)) (by change 16 < 32; decide) t _ _ (hside false) (hside true)
  exact h.trans_eq (by ring)

theorem short33_cut_parent_conjugation_diff_bound (hL : 76 ≤ L) (r : ℕ) (terms : Interaction L)
    (ha : IsAdmissible r terms) (t : ℝ) (ht : 0 ≤ t) :
    let P := siteVacancy (cutSite hL 16 (by decide))
    let Y := cutGenerator (centersIn L 1 31)
    let X := realtimeGenerator (fullPXP L + deformation terms)
    ‖matrixConjugation Y t P - matrixConjugation X t P‖ ≤
      2 * t ^ 17 / (17 ! : ℕ) + 2 * t * 33 * interactionNorm terms := by
  exact cut_parent_conjugation_diff_of_bare (m := 32) (by omega) (by omega)
    (i := cutSite hL 16 (by decide)) (by change 16 ≤ 32; decide) r terms ha t ht
    (fun u => 2 * u ^ 17 / (17 ! : ℕ)) (fun u => 2 * u ^ 16 / (16 ! : ℕ))
    (by simp) (hasDerivAt_power_over_factorial 16 2) (short33_omitted_bare_commutator_bound hL)

theorem pxp_fixed_range_obstruction_of_single_point
    (hcert : (36 / 1000 : ℝ) ≤ cutVacancyAt (16 : Site 33) (417 / 80))
    (r : ℕ) (minGap : ℝ) :
    ∃ (c : ℝ) (L₀ : ℕ), 0 < c ∧
      ∀ (L : ℕ), 2 ≤ L → L₀ ≤ L → Even L →
        ∀ (terms : Interaction L), IsAdmissible r terms →
          HasExactNeelTower (parent terms) minGap → c ≤ interactionNorm terms := by
  refine ⟨tightNormFloor r, 76, tightNormFloor_pos r, ?_⟩
  intro L hL h76 he terms ha htower
  by_contra! hsmall
  obtain ⟨base, gap, states, hg, _, energies, hspan, _⟩ := htower
  let t := 2 * Real.pi / gap
  obtain ⟨htlo, hthi⟩ := tight_revival_time_window (by omega) he r terms ha base gap hg
    states energies hspan hsmall.le
  have hp : 0 ≤ t := by linarith only [htlo]
  have hd : ‖matrixConjugation (cutGenerator (centersIn L 1 31)) t
      (siteVacancy (⟨16, by omega⟩ : Site L)) -
      matrixConjugation (realtimeGenerator (fullPXP L + deformation terms)) t
      (siteVacancy (⟨16, by omega⟩ : Site L))‖ < 1 / 100 := by
    refine (short33_cut_parent_conjugation_diff_bound h76 r terms ha t hp).trans_lt ?_
    have hBare : 2 * t ^ 17 / (17 ! : ℕ) < 95 / 10000 := by
      calc
        _ ≤ 2 * (5238 / 1000 : ℝ) ^ 17 / (17 ! : ℕ) := by gcongr
        _ < _ := by norm_num [Nat.factorial]
    have heps : interactionNorm terms ≤ 1 / 1000000 := hsmall.le.trans (min_le_left _ _)
    have hdef : 2 * t * 33 * interactionNorm terms < 5 / 10000 := calc
      _ ≤ 2 * t * 33 * (1 / 1000000) := by gcongr
      _ ≤ 2 * (5238 / 1000) * 33 * (1 / 1000000) := by gcongr
      _ < _ := by norm_num
    linarith only [hBare, hdef]
  let j : Site L := ⟨16, by omega⟩
  have hj : j.val % 2 = 0 := by change 16 % 2 = 0; decide
  have hzero := full_parent_vacancy_zero_at_revival hL he r terms ha j hj base gap hg
    states (fun k => (energies k).2) hspan
  let q := evenSpinEmbed L (fun _ => true)
  let A := matrixConjugation (cutGenerator (centersIn L 1 31)) t (siteVacancy j)
  let B := matrixConjugation (realtimeGenerator (fullPXP L + deformation terms)) t (siteVacancy j)
  have hentry := matrix_entry_norm_le (A - B) q q
  change B q q = 0 at hzero
  rw [Matrix.sub_apply, hzero, sub_zero] at hentry
  have hprob : (A q q).re = cutVacancyAt (16 : Site 33) t :=
    congrArg Complex.re (finite_cut_vacancy_independent_of_ring (by decide : 2 ≤ 33) (by omega) (16 : Site 33) t)
  have hlip := cutVacancyAt_abs_sub_le (by decide : 2 ≤ 33) (j := (16 : Site 33))
    (mem_centersIn.mpr (by decide)) t (417 / 80)
  have hdist : |t - 417 / 80| ≤ 255 / 10000 := abs_le.mpr ⟨by linarith, by linarith⟩
  have hvac : 1 / 100 ≤ cutVacancyAt (16 : Site 33) t := by
    have hl := (abs_le.mp (hlip.trans hdist)).1
    linarith
  rw [← hprob] at hvac
  exact (not_lt_of_ge hvac) ((Complex.re_le_norm _).trans_lt (hentry.trans_lt hd))

-- ---- Frozen-Boundary & Occupation-Phase Isomorphism (K=33 Cut -> M=29 Open Real Skew PXP) ----

def openCanFlip29 (y : Fin 29 → Bool) (j : Fin 29) : Prop :=
  (∀ h : 0 < j.val, y ⟨j.val - 1, by omega⟩ = false) ∧
  (∀ h : j.val + 1 < 29, y ⟨j.val + 1, h⟩ = false)

def openFlipAt29 (y : Fin 29 → Bool) (j : Fin 29) : Fin 29 → Bool :=
  fun k => if k = j then !y j else y k

def openRealAInt29 (x y : Fin 29 → Bool) : ℤ :=
  ∑ j : Fin 29,
    if openCanFlip29 y j ∧ x = openFlipAt29 y j then (if y j = true then 1 else -1) else 0

def openRealA29 : Matrix (Fin 29 → Bool) (Fin 29 → Bool) ℝ :=
  fun x y => (openRealAInt29 x y : ℝ)

def openNeel0_29 : Fin 29 → Bool := fun k => decide (k.val % 2 = 0)

private def embed29 (x : Fin 29 → Bool) : Configuration 33 := fun j =>
  if h1 : j.val < 2 then decide (j.val = 0)
  else if h2 : j.val < 31 then x ⟨j.val - 2, by omega⟩
  else decide (j.val = 32)

private theorem embed29_injective : Function.Injective embed29 := by
  intro x y h
  funext k
  have hk := congrFun h ⟨k.val + 2, by omega⟩
  simp only [embed29] at hk
  have h1 : ¬(k.val + 2 < 2) := by omega
  have h2 : k.val + 2 < 31 := by omega
  simp only [h1, h2, dite_false, dite_true] at hk
  convert hk using 2 <;> (ext; dsimp; omega)

private theorem embed29_neel : embed29 openNeel0_29 = evenSpinEmbed 33 (fun _ => true) := by
  funext j
  by_cases hp : j.val % 2 = 0
  · have hr : evenSpinEmbed 33 (fun _ => true) j = true :=
      evenSpinEmbed_at_even (fun _ => true) ⟨j, hp⟩
    rw [hr]
    simp only [embed29, openNeel0_29]
    by_cases h1 : j.val < 2
    · simp only [h1, dite_true]
      have hj0 : j.val = 0 := by omega
      simp [hj0]
    · by_cases h2 : j.val < 31
      · simp only [h1, h2, dite_false, dite_true]
        have hj2 : (j.val - 2) % 2 = 0 := by omega
        simp [hj2]
      · simp only [h1, h2, dite_false]
        have hj32 : j.val = 32 := by omega
        simp [hj32]
  · have hr : evenSpinEmbed 33 (fun _ => true) j = false := evenSpinEmbed_at_odd _ j hp
    rw [hr]
    simp only [embed29, openNeel0_29]
    by_cases h1 : j.val < 2
    · simp only [h1, dite_true]
      have hj1 : j.val = 1 := by omega
      simp [hj1]
    · by_cases h2 : j.val < 31
      · simp only [h1, h2, dite_false, dite_true]
        have hj2 : (j.val - 2) % 2 ≠ 0 := by omega
        simp [hj2]
      · simp only [h1, h2, dite_false]
        have hj31 : j.val = 31 := by omega
        simp [hj31]

private def pop29 (x : Fin 29 → Bool) : ℕ :=
  (Finset.univ.filter fun k : Fin 29 => x k = true).card

private theorem pop29_flip (y : Fin 29 → Bool) (k : Fin 29) :
    (if y k = true then pop29 (openFlipAt29 y k) + 1 = pop29 y
     else pop29 (openFlipAt29 y k) = pop29 y + 1) := by
  unfold pop29
  cases hy : y k
  · simp only [Bool.false_eq_true, ite_false]
    have hset : Finset.univ.filter (fun i : Fin 29 => openFlipAt29 y k i = true) =
        insert k (Finset.univ.filter fun i : Fin 29 => y i = true) := by
      ext i
      simp only [Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_insert, openFlipAt29]
      by_cases hik : i = k
      · subst hik; simp [hy]
      · simp [hik]
    rw [hset, Finset.card_insert_of_notMem (by simp [hy])]
  · simp only [ite_true]
    have hset : Finset.univ.filter (fun i : Fin 29 => openFlipAt29 y k i = true) =
        (Finset.univ.filter fun i : Fin 29 => y i = true).erase k := by
      ext i
      simp only [Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_erase, openFlipAt29]
      by_cases hik : i = k
      · subst hik; simp [hy]
      · simp [hik]
    rw [hset]
    exact Finset.card_erase_add_one (by simp [hy])

private def phaseJ : Matrix (Configuration 33) (Fin 29 → Bool) ℂ :=
  fun z x => if z = embed29 x then (-Complex.I) ^ pop29 x else 0

private theorem neg_cutY_mul_phaseJ :
    (-cutGenerator (centersIn 33 1 31)) * phaseJ =
      phaseJ * (openRealA29.map Complex.ofReal) := by
  ext z y
  rw [Matrix.mul_apply, Matrix.mul_apply]
  have hlhs : ∑ w : Configuration 33, (-cutGenerator (centersIn 33 1 31)) z w * phaseJ w y =
      (-cutGenerator (centersIn 33 1 31)) z (embed29 y) * (-Complex.I) ^ pop29 y := by
    rw [Finset.sum_eq_single (embed29 y)]
    · simp [phaseJ]
    · intro w _ hw; simp [phaseJ, hw]
    · intro h; exact absurd (Finset.mem_univ _) h
  rw [hlhs]
  have hY : (-cutGenerator (centersIn 33 1 31)) z (embed29 y) =
      Complex.I * ∑ j ∈ centersIn 33 1 31, fullFlipTerm j z (embed29 y) := by
    simp only [cutGenerator, realtimeGenerator, Matrix.neg_apply, Matrix.sum_apply,
      Matrix.smul_apply, neg_smul, smul_eq_mul, Finset.mul_sum]
    rw [← Finset.sum_neg_distrib]
    refine Finset.sum_congr rfl fun j _ => ?_
    ring
  rw [hY]
  have hsum_active : ∑ j ∈ centersIn 33 1 31, fullFlipTerm j z (embed29 y) =
      ∑ k : Fin 29, if openCanFlip29 y k ∧ z = embed29 (openFlipAt29 y k) then (1 : ℂ) else 0 := by
    have hsplit : centersIn 33 1 31 =
        insert (1 : Site 33) (insert (31 : Site 33) ((Finset.univ : Finset (Fin 29)).image (fun k : Fin 29 => (⟨k.val + 2, by omega⟩ : Site 33)))) := by
      ext j
      simp only [mem_centersIn, Finset.mem_insert, Finset.mem_image, Finset.mem_univ, true_and, Fin.ext_iff]
      constructor
      · intro ⟨h1, h2⟩
        by_cases hj1 : j.val = 1
        · left; exact hj1
        · by_cases hj31 : j.val = 31
          · right; left; exact hj31
          · right; right; exact ⟨⟨j.val - 2, by omega⟩, by dsimp; omega⟩
      · rintro (h | h | ⟨k, hk⟩) <;> omega
    rw [hsplit]
    have h1_not : (1 : Site 33) ∉ insert (31 : Site 33) ((Finset.univ : Finset (Fin 29)).image (fun k : Fin 29 => (⟨k.val + 2, by omega⟩ : Site 33))) := by
      simp only [Finset.mem_insert, Finset.mem_image, Finset.mem_univ, true_and, Fin.ext_iff]
      rintro (h | ⟨k, hk⟩)
      · exact absurd h (by decide)
      · dsimp at hk; omega
    have h31_not : (31 : Site 33) ∉ (Finset.univ : Finset (Fin 29)).image (fun k : Fin 29 => (⟨k.val + 2, by omega⟩ : Site 33)) := by
      simp only [Finset.mem_image, Finset.mem_univ, true_and, Fin.ext_iff]
      rintro ⟨k, hk⟩; dsimp at hk; omega
    rw [Finset.sum_insert h1_not, Finset.sum_insert h31_not]
    have h1_zero : fullFlipTerm (1 : Site 33) z (embed29 y) = 0 := by
      have hnc : ¬canFlip (embed29 y) (1 : Site 33) := by
        intro hc
        have hp : previous (1 : Site 33) = (0 : Site 33) := by decide
        have h0 := hc.1; rw [hp] at h0
        simp [embed29] at h0
      simp [fullFlipTerm, hnc]
    have h31_zero : fullFlipTerm (31 : Site 33) z (embed29 y) = 0 := by
      have hnc : ¬canFlip (embed29 y) (31 : Site 33) := by
        intro hc
        have hn : next (31 : Site 33) = (32 : Site 33) := by decide
        have h32 := hc.2; rw [hn] at h32
        simp [embed29] at h32
      simp [fullFlipTerm, hnc]
    rw [h1_zero, h31_zero, zero_add, zero_add]
    rw [Finset.sum_image (by intro a _ b _ h; ext; have := congrArg Fin.val h; dsimp at this; omega)]
    refine Finset.sum_congr rfl fun k _ => ?_
    let j : Site 33 := ⟨k.val + 2, by omega⟩
    have hcan : canFlip (embed29 y) j ↔ openCanFlip29 y k := by
      have hp : previous j = ⟨k.val + 1, by omega⟩ := by
        ext; rw [previous_value]; dsimp [j]
      have hn : next j = ⟨k.val + 3, by omega⟩ := by
        ext; rw [next_value]; dsimp [j]
        have hne33 : k.val + 2 + 1 ≠ 33 := by omega
        rw [ite_eq_right hne33]
      rw [canFlip, hp, hn, openCanFlip29]
      constructor
      · rintro ⟨h1, h2⟩
        refine ⟨fun hk0 => ?_, fun hk29 => ?_⟩
        · have ha : ¬(k.val + 1 < 2) := by omega
          have hb : k.val + 1 < 31 := by omega
          simp only [embed29, ha, hb, dite_false, dite_true] at h1
          convert h1 using 2; ext; dsimp; omega
        · have ha : ¬(k.val + 3 < 2) := by omega
          have hb : k.val + 3 < 31 := by omega
          simp only [embed29, ha, hb, dite_false, dite_true] at h2
          convert h2 using 2; ext; dsimp; omega
      · rintro ⟨h1, h2⟩
        constructor
        · by_cases hk0 : 0 < k.val
          · have ha : ¬(k.val + 1 < 2) := by omega
            have hb : k.val + 1 < 31 := by omega
            simp only [embed29, ha, hb, dite_false, dite_true]
            convert h1 hk0 using 2; ext; dsimp; omega
          · have hk0' : k.val = 0 := by omega
            simp [embed29, hk0']
        · by_cases hk29 : k.val + 1 < 29
          · have ha : ¬(k.val + 3 < 2) := by omega
            have hb : k.val + 3 < 31 := by omega
            simp only [embed29, ha, hb, dite_false, dite_true]
            convert h2 hk29 using 2; ext; dsimp; omega
          · have hk28 : k.val = 28 := by omega
            simp [embed29, hk28]
    have hflip : flipAt (embed29 y) j = embed29 (openFlipAt29 y k) := by
      funext i
      by_cases hij : i = j
      · subst hij
        rw [flipAt, Function.update_self]
        have ha : ¬(k.val + 2 < 2) := by omega
        have hb : k.val + 2 < 31 := by omega
        simp only [embed29, j, ha, hb, dite_false, dite_true, openFlipAt29]
        simp
      · rw [flipAt, Function.update_of_ne hij]
        simp only [embed29]
        by_cases h1 : i.val < 2
        · simp [h1]
        · by_cases h2 : i.val < 31
          · simp only [h1, h2, dite_false, dite_true, openFlipAt29]
            have hne : (⟨i.val - 2, by omega⟩ : Fin 29) ≠ k := by
              intro heq; apply hij; ext; dsimp [j]; have := congrArg Fin.val heq; dsimp at this; omega
            simp [hne]
          · simp [h1, h2]
    change (if canFlip (embed29 y) j ∧ z = flipAt (embed29 y) j then (1 : ℂ) else 0) = _
    simp only [hcan, hflip]
  rw [hsum_active]
  have hrhs : ∑ x : Fin 29 → Bool, phaseJ z x * (openRealA29.map Complex.ofReal) x y =
      ∑ k : Fin 29, if openCanFlip29 y k ∧ z = embed29 (openFlipAt29 y k) then
        (-Complex.I) ^ pop29 (openFlipAt29 y k) * (if y k = true then (1 : ℂ) else -1) else 0 := by
    have hstep : ∀ x : Fin 29 → Bool,
        phaseJ z x * (openRealA29.map Complex.ofReal) x y =
        ∑ k : Fin 29, phaseJ z x * ((if openCanFlip29 y k ∧ x = openFlipAt29 y k then (if y k = true then (1 : ℤ) else -1) else 0 : ℤ) : ℂ) := by
      intro x
      simp only [Matrix.map_apply, openRealA29, openRealAInt29, Int.cast_sum, Complex.ofReal_sum,
        Complex.ofReal_intCast, Finset.mul_sum]
    simp_rw [hstep]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun k _ => ?_
    rw [Finset.sum_eq_single (openFlipAt29 y k)]
    · by_cases hc : openCanFlip29 y k ∧ z = embed29 (openFlipAt29 y k)
      · rw [ite_eq_left hc, ite_eq_left ⟨hc.1, rfl⟩]
        simp only [phaseJ, hc.2, ite_true]
        cases y k <;> simp
      · rw [ite_eq_right hc]
        by_cases h1 : openCanFlip29 y k
        · have hz : z ≠ embed29 (openFlipAt29 y k) := fun heq => hc ⟨h1, heq⟩
          simp [phaseJ, hz]
        · simp [h1]
    · intro x _ hx
      simp [hx]
    · intro h; exact absurd (Finset.mem_univ _) h
  rw [hrhs, Finset.mul_sum, Finset.sum_mul]
  refine Finset.sum_congr rfl fun k _ => ?_
  by_cases hc : openCanFlip29 y k ∧ z = embed29 (openFlipAt29 y k)
  · rw [ite_eq_left hc, ite_eq_left hc]
    have hpop := pop29_flip y k
    cases hy : y k
    · simp only [hy, Bool.false_eq_true, ite_false] at hpop ⊢
      rw [hpop, pow_succ]
      ring
    · simp only [hy, ite_true] at hpop ⊢
      rw [← hpop, pow_succ]
      have hII : (-Complex.I) * Complex.I = 1 := by simp
      calc
        Complex.I * 1 * ((-Complex.I) ^ pop29 (openFlipAt29 y k) * -Complex.I)
            = (-Complex.I) ^ pop29 (openFlipAt29 y k) * ((-Complex.I) * Complex.I) := by ring
        _ = (-Complex.I) ^ pop29 (openFlipAt29 y k) * 1 := by rw [hII]
  · rw [ite_eq_right hc, ite_eq_right hc]; ring

private theorem matrix_exp_intertwine {I J : Type*} [Fintype I] [DecidableEq I]
    [Fintype J] [DecidableEq J]
    (X : Matrix I I ℂ) (A : Matrix J J ℂ) (P : Matrix I J ℂ)
    (h1 : X * P = P * A) (t : ℝ) :
    NormedSpace.exp (t • X) * P = P * NormedSpace.exp (t • A) := by
  have hpow (n : ℕ) : (t • X) ^ n * P = P * (t • A) ^ n := by
    induction n with
    | zero => simp
    | succ n ih =>
      rw [pow_succ', pow_succ', Matrix.mul_assoc, ih, ← Matrix.mul_assoc,
        Matrix.smul_mul, h1, ← Matrix.mul_smul, Matrix.mul_assoc]
  let mulR : Matrix I I ℂ →ₗ[ℂ] Matrix I J ℂ :=
    { toFun := fun M => M * P
      map_add' := fun M N => Matrix.add_mul M N P
      map_smul' := fun c M => Matrix.smul_mul c M P }
  let mulL : Matrix J J ℂ →ₗ[ℂ] Matrix I J ℂ :=
    { toFun := fun M => P * M
      map_add' := fun M N => Matrix.mul_add P M N
      map_smul' := fun c M => Matrix.mul_smul P c M }
  have hcR : Continuous mulR := mulR.continuous_of_finiteDimensional
  have hcL : Continuous mulL := mulL.continuous_of_finiteDimensional
  have hsR : HasSum (fun n : ℕ => mulR ((↑n.factorial : ℂ)⁻¹ • (t • X) ^ n))
      (mulR (NormedSpace.exp (t • X))) :=
    (NormedSpace.exp_series_hasSum_exp' (𝕂 := ℂ) (t • X)).map mulR.toAddMonoidHom hcR
  have hsL : HasSum (fun n : ℕ => mulL ((↑n.factorial : ℂ)⁻¹ • (t • A) ^ n))
      (mulL (NormedSpace.exp (t • A))) :=
    (NormedSpace.exp_series_hasSum_exp' (𝕂 := ℂ) (t • A)).map mulL.toAddMonoidHom hcL
  have hterm : (fun n : ℕ => mulR ((↑n.factorial : ℂ)⁻¹ • (t • X) ^ n)) =
      fun n : ℕ => mulL ((↑n.factorial : ℂ)⁻¹ • (t • A) ^ n) := by
    funext n
    change ((↑n.factorial : ℂ)⁻¹ • (t • X) ^ n) * P = P * ((↑n.factorial : ℂ)⁻¹ • (t • A) ^ n)
    rw [Matrix.smul_mul, Matrix.mul_smul, hpow n]
  rw [hterm] at hsR
  exact hsR.unique hsL

private theorem matrix_exp_map_ofReal {J : Type*} [Fintype J] [DecidableEq J]
    (M : Matrix J J ℝ) (t : ℝ) :
    (NormedSpace.exp (t • M)).map Complex.ofReal =
      NormedSpace.exp (t • (M.map Complex.ofReal)) := by
  let A := M.map Complex.ofReal
  let f : Matrix J J ℝ →ₗ[ℝ] Matrix J J ℂ :=
    { toFun := fun B => B.map Complex.ofReal
      map_add' := fun B C => by ext i j; simp
      map_smul' := fun c B => by ext i j; simp }
  have hf : Continuous f := f.continuous_of_finiteDimensional
  have hs : HasSum (fun n : ℕ => f ((↑n.factorial : ℝ)⁻¹ • (t • M) ^ n))
      (f (NormedSpace.exp (t • M))) :=
    (NormedSpace.exp_series_hasSum_exp' (𝕂 := ℝ) (t • M)).map f.toAddMonoidHom hf
  have hpm (B : Matrix J J ℝ) (m : ℕ) :
      (B ^ m).map Complex.ofReal = (B.map Complex.ofReal) ^ m := by
    induction m with
    | zero => ext i j; simp [Matrix.one_apply]; split_ifs <;> simp
    | succ m ihm =>
      rw [pow_succ, pow_succ, ← ihm]
      ext i j; simp [Matrix.mul_apply]
  have hsc : (t • M).map Complex.ofReal = t • A := by ext a b; simp [A]
  have hterms : (fun n : ℕ => f ((↑n.factorial : ℝ)⁻¹ • (t • M) ^ n)) =
      fun n : ℕ => (↑n.factorial : ℂ)⁻¹ • (t • A) ^ n := by
    funext n
    ext i j
    change (((↑n.factorial : ℝ)⁻¹ • (t • M) ^ n) i j : ℂ) = _
    simp only [Matrix.smul_apply, smul_eq_mul, Complex.ofReal_mul, Complex.ofReal_inv, Complex.ofReal_natCast]
    congr 1
    have := congrFun (congrFun (hpm (t • M) n) i) j
    simp only [Matrix.map_apply, hsc] at this
    exact this
  rw [hterms] at hs
  exact hs.unique (NormedSpace.exp_series_hasSum_exp' (𝕂 := ℂ) (t • A))

private theorem matrixFlow_phaseJ (t : ℝ) :
    matrixFlow (cutGenerator (centersIn 33 1 31)) (-t) * phaseJ =
      phaseJ * ((NormedSpace.exp (t • openRealA29)).map Complex.ofReal) := by
  have hexp_eq : matrixFlow (cutGenerator (centersIn 33 1 31)) (-t) =
      NormedSpace.exp (t • (-cutGenerator (centersIn 33 1 31))) := by
    simp [matrixFlow, smul_neg, neg_smul]
  rw [hexp_eq, matrix_exp_map_ofReal]
  exact matrix_exp_intertwine _ _ phaseJ neg_cutY_mul_phaseJ t

private theorem sum_eq_sum_comp_of_injective {I J : Type*} [Fintype I] [Fintype J]
    (e : J → I) (he : Function.Injective e) (f : I → ℝ)
    (hzero : ∀ z, (∀ x, z ≠ e x) → f z = 0) :
    ∑ z : I, f z = ∑ x : J, f (e x) := by
  classical
  have hsplit : ∑ z : I, f z =
      (∑ z ∈ Finset.univ.filter (fun z : I => ∃ x : J, e x = z), f z) +
      (∑ z ∈ Finset.univ.filter (fun z : I => ¬∃ x : J, e x = z), f z) :=
    (Finset.sum_filter_add_sum_filter_not Finset.univ (fun z : I => ∃ x : J, e x = z) f).symm
  have hout : ∑ z ∈ Finset.univ.filter (fun z : I => ¬∃ x : J, e x = z), f z = 0 := by
    refine Finset.sum_eq_zero fun z hz => hzero z fun x hx => ?_
    exact (Finset.mem_filter.mp hz).2 ⟨x, hx.symm⟩
  rw [hsplit, hout, add_zero]
  symm
  refine Finset.sum_bij (fun x _ => e x)
    (fun x _ => Finset.mem_filter.mpr ⟨Finset.mem_univ _, ⟨x, rfl⟩⟩)
    (fun a _ b _ h => he h)
    (fun z hz => let ⟨x, hx⟩ := (Finset.mem_filter.mp hz).2; ⟨x, Finset.mem_univ _, hx⟩)
    (fun _ _ => rfl)

theorem cutVacancyAt33_eq_open29 (t : ℝ) :
    cutVacancyAt (16 : Site 33) t =
      ∑ x : Fin 29 → Bool,
        if x 14 = false then (NormedSpace.exp (t • openRealA29) x openNeel0_29) ^ 2 else 0 := by
  let Y := cutGenerator (centersIn 33 1 31)
  let U := matrixFlow Y (-t)
  let q := evenSpinEmbed 33 (fun _ => true)
  have hskew : Yᴴ = -Y := cutGenerator_skew (by decide : 2 ≤ 33) _
  have hUH : Uᴴ = matrixFlow Y t := by
    dsimp [U, matrixFlow]
    rw [← Matrix.exp_conjTranspose, Matrix.conjTranspose_smul, star_trivial, hskew, smul_neg, neg_smul, neg_neg]
  have hcut : cutVacancyAt (16 : Site 33) t =
      ∑ z : Configuration 33, if z 16 = false then ‖U z q‖ ^ 2 else 0 := by
    unfold cutVacancyAt conjugationDiagonalReal matrixConjugation
    rw [← hUH]
    change ((Uᴴ * siteVacancy (16 : Site 33) * U) q q).re = _
    rw [Matrix.mul_assoc, Matrix.mul_apply, Complex.re_sum]
    refine Finset.sum_congr rfl fun z _ => ?_
    rw [Matrix.conjTranspose_apply, siteVacancy, Matrix.diagonal_mul]
    by_cases hz : z 16 = false
    · rw [ite_eq_left hz, ite_eq_left hz, one_mul]
      change ((starRingEnd ℂ) (U z q) * U z q).re = ‖U z q‖ ^ 2
      rw [Complex.conj_mul', ← Complex.ofReal_pow, Complex.ofReal_re]
    · rw [ite_eq_right hz, ite_eq_right hz, zero_mul, mul_zero, Complex.zero_re]
  rw [hcut]
  have hU_entry (z : Configuration 33) :
      U z q * (-Complex.I) ^ pop29 openNeel0_29 =
        ∑ x : Fin 29 → Bool, phaseJ z x * (NormedSpace.exp (t • openRealA29) x openNeel0_29 : ℂ) := by
    have h := congrFun (congrFun (matrixFlow_phaseJ t) z) openNeel0_29
    rw [Matrix.mul_apply, Matrix.mul_apply] at h
    have hl : ∑ w : Configuration 33, U z w * phaseJ w openNeel0_29 =
        U z q * (-Complex.I) ^ pop29 openNeel0_29 := by
      rw [Finset.sum_eq_single q]
      · simp [q, phaseJ, embed29_neel]
      · intro w _ hw
        have hne : w ≠ embed29 openNeel0_29 := by rw [embed29_neel]; exact hw
        simp [phaseJ, hne]
      · intro h'; exact absurd (Finset.mem_univ _) h'
    rw [← hl]; exact h
  have hnorm_phase (k : ℕ) : ‖(-Complex.I : ℂ) ^ k‖ = 1 := by simp
  have hU_norm (z : Configuration 33) :
      ‖U z q‖ = ‖∑ x : Fin 29 → Bool, phaseJ z x * (NormedSpace.exp (t • openRealA29) x openNeel0_29 : ℂ)‖ := by
    have h := congrArg norm (hU_entry z)
    rw [norm_mul, hnorm_phase, mul_one] at h
    exact h
  have hsum_eq := sum_eq_sum_comp_of_injective embed29 embed29_injective
    (fun z => if z 16 = false then ‖U z q‖ ^ 2 else 0) (fun z hno => by
      have hzero : U z q = 0 := by
        have hn : ‖U z q‖ = 0 := by
          rw [hU_norm z]
          have hs0 : ∑ x : Fin 29 → Bool, phaseJ z x * (NormedSpace.exp (t • openRealA29) x openNeel0_29 : ℂ) = 0 :=
            Finset.sum_eq_zero fun x _ => by simp [phaseJ, hno x]
          rw [hs0, norm_zero]
        exact norm_eq_zero.mp hn
      simp [hzero])
  rw [hsum_eq]
  refine Finset.sum_congr rfl fun x _ => ?_
  have h16 : embed29 x (16 : Site 33) = x 14 := by
    simp only [embed29]
    have h1 : ¬((16 : Site 33).val < 2) := by decide
    have h2 : (16 : Site 33).val < 31 := by decide
    simp only [h1, h2, dite_false, dite_true]
    rfl
  rw [h16, hU_norm]
  have hsingle : ∑ y : Fin 29 → Bool, phaseJ (embed29 x) y * (NormedSpace.exp (t • openRealA29) y openNeel0_29 : ℂ) =
      (-Complex.I) ^ pop29 x * (NormedSpace.exp (t • openRealA29) x openNeel0_29 : ℂ) := by
    rw [Finset.sum_eq_single x]
    · simp [phaseJ]
    · intro y _ hy
      have hne : embed29 x ≠ embed29 y := fun h => hy (embed29_injective h).symm
      simp [phaseJ, hne]
    · intro h'; exact absurd (Finset.mem_univ _) h'
  rw [hsingle, norm_mul, hnorm_phase, one_mul, Complex.norm_real, Real.norm_eq_abs, sq_abs]

end TightCut33

end PXP
end

end
end
end
end
end
end
end
end
end
end
end
end
end
end
end
end
end

section Part3ODE

open Matrix
open scoped BigOperators Classical InnerProductSpace Matrix.Norms.L2Operator


namespace PXPODE

section PolyHelpers

/-- Evaluate a rational polynomial given as `[c₀, c₁, ..., cₙ]` at `s : ℝ`. -/
noncomputable def evalPoly : List ℚ → ℝ → ℝ
  | [], _ => 0
  | c :: cs, s => (c : ℝ) + s * evalPoly cs s

def derivPolyAux (k : ℕ) : List ℚ → List ℚ
  | [] => []
  | c :: cs => ((k : ℚ) * c) :: derivPolyAux (k + 1) cs

def derivPoly : List ℚ → List ℚ
  | [] => []
  | _ :: cs => derivPolyAux 1 cs

def addPoly : List ℚ → List ℚ → List ℚ
  | [], q => q
  | p, [] => p
  | a :: ps, b :: qs => (a + b) :: addPoly ps qs

def scalePoly (a : ℚ) : List ℚ → List ℚ
  | [] => []
  | b :: bs => (a * b) :: scalePoly a bs

def mulPoly : List ℚ → List ℚ → List ℚ
  | [], _ => []
  | a :: ps, q => addPoly (scalePoly a q) (0 :: mulPoly ps q)

def antiderivAux (k : ℕ) : List ℚ → List ℚ
  | [] => []
  | c :: cs => (c / (k : ℚ)) :: antiderivAux (k + 1) cs

def antiderivPoly (p : List ℚ) : List ℚ := 0 :: antiderivAux 1 p

def evalPolyQ : List ℚ → ℚ → ℚ
  | [], _ => 0
  | c :: cs, s => c + s * evalPolyQ cs s

def intPoly01 (p : List ℚ) : ℚ := evalPolyQ (antiderivPoly p) 1

theorem evalPoly_eq_cast (p : List ℚ) (q : ℚ) : evalPoly p (q : ℝ) = (evalPolyQ p q : ℝ) := by
  induction p with
  | nil => simp [evalPoly, evalPolyQ]
  | cons c cs ih => simp [evalPoly, evalPolyQ, ih]

theorem evalPoly_add (p q : List ℚ) (s : ℝ) :
    evalPoly (addPoly p q) s = evalPoly p s + evalPoly q s := by
  induction p generalizing q with
  | nil => simp [addPoly, evalPoly]
  | cons a ps ih =>
    cases q with
    | nil => simp [addPoly, evalPoly]
    | cons b qs =>
      simp only [addPoly, evalPoly, Rat.cast_add, ih qs]
      ring

theorem evalPoly_scale (a : ℚ) (p : List ℚ) (s : ℝ) :
    evalPoly (scalePoly a p) s = (a : ℝ) * evalPoly p s := by
  induction p with
  | nil => simp [scalePoly, evalPoly]
  | cons b bs ih =>
    simp only [scalePoly, evalPoly, Rat.cast_mul, ih]
    ring

theorem evalPoly_mul (p q : List ℚ) (s : ℝ) :
    evalPoly (mulPoly p q) s = evalPoly p s * evalPoly q s := by
  induction p with
  | nil => simp [mulPoly, evalPoly]
  | cons a ps ih =>
    simp only [mulPoly, evalPoly_add, evalPoly_scale, evalPoly, Rat.cast_zero, zero_add, ih]
    ring

theorem evalPoly_continuous (p : List ℚ) : Continuous (evalPoly p) := by
  induction p with
  | nil => simpa [evalPoly] using continuous_const
  | cons c cs ih =>
    change Continuous (fun s : ℝ => (c : ℝ) + s * evalPoly cs s)
    exact continuous_const.add (continuous_id.mul ih)

theorem evalPoly_derivAux (p : List ℚ) (k : ℕ) (s : ℝ) :
    evalPoly (derivPolyAux (k + 1) p) s =
      (k : ℝ) * evalPoly p s + evalPoly (derivPolyAux 1 p) s := by
  induction p generalizing k with
  | nil => simp [derivPolyAux, evalPoly]
  | cons c cs ih =>
    simp only [derivPolyAux, evalPoly, Nat.cast_add, Nat.cast_one, Rat.cast_mul, Rat.cast_add,
      Rat.cast_natCast, Rat.cast_one, one_mul]
    have h1 := ih (k + 1)
    have h2 := ih 1
    simp only [Nat.cast_add, Nat.cast_one] at h1 h2
    rw [h1, h2]
    ring

theorem hasDerivAt_evalPoly (p : List ℚ) (s : ℝ) :
    HasDerivAt (evalPoly p) (evalPoly (derivPoly p) s) s := by
  induction p with
  | nil =>
    simpa [evalPoly, derivPoly] using hasDerivAt_const s (0 : ℝ)
  | cons c cs ih =>
    have h1 : HasDerivAt (fun u : ℝ => (c : ℝ) + u * evalPoly cs u)
        (0 + (1 * evalPoly cs s + s * evalPoly (derivPoly cs) s)) s :=
      (hasDerivAt_const s (c : ℝ)).add ((hasDerivAt_id s).mul ih)
    refine h1.congr_deriv ?_
    cases cs with
    | nil => simp [derivPoly, derivPolyAux, evalPoly]
    | cons d ds =>
      simp only [derivPoly, derivPolyAux, evalPoly, Rat.cast_mul, one_mul]
      have h2 := evalPoly_derivAux ds 1 s
      simp only [Nat.cast_one, one_mul] at h2
      rw [h2]
      ring

theorem derivPolyAux_antiderivAux (p : List ℚ) (k : ℕ) (hk : k ≠ 0) :
    derivPolyAux k (antiderivAux k p) = p := by
  induction p generalizing k with
  | nil => simp [antiderivAux, derivPolyAux]
  | cons c cs ih =>
    have hkQ : (k : ℚ) ≠ 0 := Nat.cast_ne_zero.mpr hk
    simp only [antiderivAux, derivPolyAux, mul_div_cancel₀ _ hkQ, ih (k + 1) (Nat.succ_ne_zero k)]

theorem derivPoly_antiderivPoly (p : List ℚ) : derivPoly (antiderivPoly p) = p :=
  derivPolyAux_antiderivAux p 1 one_ne_zero

theorem integral_evalPoly (p : List ℚ) :
    ∫ s in (0 : ℝ)..1, evalPoly p s = (intPoly01 p : ℝ) := by
  have hderiv : ∀ s ∈ Set.uIcc (0 : ℝ) 1,
      HasDerivAt (evalPoly (antiderivPoly p)) (evalPoly p s) s := by
    intro s _
    simpa [derivPoly_antiderivPoly] using hasDerivAt_evalPoly (antiderivPoly p) s
  rw [intervalIntegral.integral_eq_sub_of_hasDerivAt hderiv
    ((evalPoly_continuous p).intervalIntegrable 0 1)]
  have h0 : evalPoly (antiderivPoly p) 0 = 0 := by simp [antiderivPoly, evalPoly]
  have h1 : evalPoly (antiderivPoly p) 1 = (intPoly01 p : ℝ) := by
    simpa [intPoly01] using evalPoly_eq_cast (antiderivPoly p) 1
  rw [h0, h1, sub_zero]

/-- Exact Lagrange degree-5 basis polynomials at nodes `0, 1/5, 2/5, 3/5, 4/5, 1`. -/
def lag5Poly : Fin 6 → List ℚ
  | ⟨0, _⟩ => [1, -137/12, 375/8, -2125/24, 625/8, -625/24]
  | ⟨1, _⟩ => [0, 25, -1925/12, 8875/24, -4375/12, 3125/24]
  | ⟨2, _⟩ => [0, -25, 2675/12, -7375/12, 8125/12, -3125/12]
  | ⟨3, _⟩ => [0, 50/3, -325/2, 6125/12, -625, 3125/12]
  | ⟨4, _⟩ => [0, -25/4, 1525/24, -5125/24, 6875/24, -3125/24]
  | ⟨5, _⟩ => [0, 1, -125/12, 875/24, -625/12, 625/24]

def lag5DerivPoly (j : Fin 6) : List ℚ := derivPoly (lag5Poly j)

def lag5M1 (j k : Fin 6) : ℚ := intPoly01 (mulPoly (lag5DerivPoly j) (lag5DerivPoly k))
def lag5M2 (j k : Fin 6) : ℚ := intPoly01 (mulPoly (lag5DerivPoly j) (lag5Poly k))
def lag5M3 (j k : Fin 6) : ℚ := intPoly01 (mulPoly (lag5Poly j) (lag5Poly k))

theorem lag5Poly_at_zero (j : Fin 6) :
    evalPolyQ (lag5Poly j) 0 = if j.val = 0 then 1 else 0 := by
  fin_cases j <;> norm_num [lag5Poly, evalPolyQ]

theorem lag5Poly_at_one (j : Fin 6) :
    evalPolyQ (lag5Poly j) 1 = if j.val = 5 then 1 else 0 := by
  fin_cases j <;> norm_num [lag5Poly, evalPolyQ]

end PolyHelpers

section RealSkew
noncomputable section
attribute [local instance 10000] IsBoundedSMul.continuousSMul

variable {ι : Type*} [Fintype ι] [DecidableEq ι]

/-- Real Euclidean continuous linear map of a matrix. -/
def matCLM (A : Matrix ι ι ℝ) : EuclideanSpace ℝ ι →L[ℝ] EuclideanSpace ℝ ι :=
  LinearMap.toContinuousLinearMap
    ((WithLp.linearEquiv 2 ℝ (ι → ℝ)).symm.toLinearMap.comp
      (A.mulVecLin.comp (WithLp.linearEquiv 2 ℝ (ι → ℝ)).toLinearMap))

omit [DecidableEq ι] in
@[simp]
theorem matCLM_apply (A : Matrix ι ι ℝ) (v : EuclideanSpace ℝ ι) (i : ι) :
    matCLM A v i = A.mulVec v i := rfl

omit [DecidableEq ι] in
theorem matCLM_mul (A B : Matrix ι ι ℝ) (v : EuclideanSpace ℝ ι) :
    matCLM (A * B) v = matCLM A (matCLM B v) := by
  ext i
  change ((A * B) *ᵥ v.ofLp) i = (A *ᵥ (B *ᵥ v.ofLp)) i
  rw [Matrix.mulVec_mulVec]

theorem matCLM_one (v : EuclideanSpace ℝ ι) : matCLM (1 : Matrix ι ι ℝ) v = v := by
  ext i
  simp [matCLM_apply]

/-- Continuous linear map `M ↦ matCLM M`. -/
def matToCLM : Matrix ι ι ℝ →L[ℝ] (EuclideanSpace ℝ ι →L[ℝ] EuclideanSpace ℝ ι) :=
  LinearMap.toContinuousLinearMap
    { toFun := matCLM
      map_add' := fun M N => by ext v i; simp [matCLM_apply, Matrix.add_mulVec]
      map_smul' := fun c M => by ext v i; simp [matCLM_apply, Matrix.smul_mulVec] }

@[simp]
theorem matToCLM_apply (M : Matrix ι ι ℝ) : matToCLM M = matCLM M := rfl

omit [DecidableEq ι] in
theorem inner_matCLM_eq_neg_of_skew (A : Matrix ι ι ℝ) (hA : Aᵀ = -A)
    (u v : EuclideanSpace ℝ ι) :
    ⟪u, matCLM A v⟫_ℝ = -⟪matCLM A u, v⟫_ℝ := by
  simp only [EuclideanSpace.inner_eq_star_dotProduct, star_trivial, dotProduct, matCLM_apply,
    Matrix.mulVec]
  calc
    ∑ i, (∑ j, A i j * v j) * u i = ∑ i, ∑ j, A i j * (v j * u i) := by
      refine Finset.sum_congr rfl fun i _ => ?_
      rw [Finset.sum_mul]
      exact Finset.sum_congr rfl fun j _ => by ring
    _ = ∑ j, ∑ i, A i j * (v j * u i) := Finset.sum_comm
    _ = ∑ j, ∑ i, (-A j i) * (v j * u i) := by
      refine Finset.sum_congr rfl fun j _ => Finset.sum_congr rfl fun i _ => ?_
      have hji : A i j = -A j i := by
        have := congrFun (congrFun hA j) i
        simpa [Matrix.transpose_apply, Matrix.neg_apply] using this
      rw [hji]
    _ = -(∑ j, v j * ∑ i, A j i * u i) := by
      rw [← Finset.sum_neg_distrib]
      refine Finset.sum_congr rfl fun j _ => ?_
      rw [Finset.mul_sum, ← Finset.sum_neg_distrib]
      exact Finset.sum_congr rfl fun i _ => by ring

omit [DecidableEq ι] in
theorem inner_matCLM_self_zero (A : Matrix ι ι ℝ) (hA : Aᵀ = -A)
    (u : EuclideanSpace ℝ ι) :
    ⟪u, matCLM A u⟫_ℝ = 0 := by
  have h := inner_matCLM_eq_neg_of_skew A hA u u
  have hcomm : ⟪matCLM A u, u⟫_ℝ = ⟪u, matCLM A u⟫_ℝ := real_inner_comm _ _
  linarith

/-- Matrix exponential flow `t ↦ exp (t • A)` in `Matrix ι ι ℝ`. -/
def realMatFlow (A : Matrix ι ι ℝ) (t : ℝ) : Matrix ι ι ℝ :=
  NormedSpace.exp (t • A)

def realFlow (A : Matrix ι ι ℝ) (t : ℝ) (v : EuclideanSpace ℝ ι) : EuclideanSpace ℝ ι :=
  matCLM (realMatFlow A t) v

theorem realMatFlow_zero (A : Matrix ι ι ℝ) : realMatFlow A 0 = 1 := by
  simp [realMatFlow]

theorem realFlow_zero (A : Matrix ι ι ℝ) (v : EuclideanSpace ℝ ι) : realFlow A 0 v = v := by
  simp [realFlow, realMatFlow_zero, matCLM_one]

theorem realMatFlow_add (A : Matrix ι ι ℝ) (s t : ℝ) :
    realMatFlow A (s + t) = realMatFlow A s * realMatFlow A t := by
  simp only [realMatFlow, add_smul]
  exact Matrix.exp_add_of_commute _ _ (Commute.smul_left (Commute.smul_right (Commute.refl A) t) s)

theorem realFlow_add (A : Matrix ι ι ℝ) (s t : ℝ) (v : EuclideanSpace ℝ ι) :
    realFlow A (s + t) v = realFlow A s (realFlow A t v) := by
  simp only [realFlow, realMatFlow_add, matCLM_mul]

theorem realMatFlow_transpose (A : Matrix ι ι ℝ) (hA : Aᵀ = -A) (t : ℝ) :
    (realMatFlow A t)ᵀ = realMatFlow A (-t) := by
  unfold realMatFlow
  rw [← Matrix.exp_transpose, Matrix.transpose_smul, hA, smul_neg, neg_smul]

theorem realMatFlow_mul_transpose (A : Matrix ι ι ℝ) (hA : Aᵀ = -A) (t : ℝ) :
    (realMatFlow A t)ᵀ * realMatFlow A t = 1 := by
  rw [realMatFlow_transpose A hA, ← realMatFlow_add, neg_add_cancel, realMatFlow_zero]

theorem realFlow_inner_eq (A : Matrix ι ι ℝ) (hA : Aᵀ = -A) (t : ℝ)
    (u v : EuclideanSpace ℝ ι) :
    ⟪realFlow A t u, realFlow A t v⟫_ℝ = ⟪u, v⟫_ℝ := by
  have hT (M : Matrix ι ι ℝ) (x y : EuclideanSpace ℝ ι) :
      ⟪matCLM M x, y⟫_ℝ = ⟪x, matCLM Mᵀ y⟫_ℝ := by
    simp only [EuclideanSpace.inner_eq_star_dotProduct, star_trivial, dotProduct, matCLM_apply,
      Matrix.mulVec]
    calc
      ∑ i, y i * (∑ j, M i j * x j) = ∑ i, ∑ j, M i j * (y i * x j) := by
        refine Finset.sum_congr rfl fun i _ => ?_
        rw [Finset.mul_sum]; exact Finset.sum_congr rfl fun j _ => by ring
      _ = ∑ j, ∑ i, M i j * (y i * x j) := Finset.sum_comm
      _ = ∑ j, (∑ i, Mᵀ j i * y i) * x j := by
        refine Finset.sum_congr rfl fun j _ => ?_
        rw [Finset.sum_mul]; exact Finset.sum_congr rfl fun i _ => by
          simp [Matrix.transpose_apply]; ring
  unfold realFlow
  rw [hT, ← matCLM_mul, realMatFlow_mul_transpose A hA t, matCLM_one]

theorem realFlow_norm_eq (A : Matrix ι ι ℝ) (hA : Aᵀ = -A)
    (v : EuclideanSpace ℝ ι) (t : ℝ) :
    ‖realFlow A t v‖ = ‖v‖ := by
  have h := realFlow_inner_eq A hA t v v
  rw [real_inner_self_eq_norm_sq, real_inner_self_eq_norm_sq] at h
  nlinarith [norm_nonneg (realFlow A t v), norm_nonneg v]

theorem inner_realFlow_eq (A : Matrix ι ι ℝ) (hA : Aᵀ = -A) (t : ℝ)
    (u v : EuclideanSpace ℝ ι) :
    ⟪u, realFlow A t v⟫_ℝ = ⟪realFlow A (-t) u, v⟫_ℝ := by
  rw [← realFlow_inner_eq A hA (-t) u (realFlow A t v), ← realFlow_add, neg_add_cancel, realFlow_zero]

/-- Half-time split lower bound for `‖P (exp (2*T • A) u0)‖`. -/
theorem half_time_split_bound (A : Matrix ι ι ℝ) (hA : Aᵀ = -A)
    (P : EuclideanSpace ℝ ι →L[ℝ] EuclideanSpace ℝ ι)
    (hP_sym : ∀ x y, ⟪P x, y⟫_ℝ = ⟪x, P y⟫_ℝ)
    (T : ℝ) (u0 w phiEnd psiEnd : EuclideanSpace ℝ ι)
    (hu0 : ‖u0‖ = 1) (hwP : P w = w)
    (Ef Eb : ℝ)
    (hEf : ‖realFlow A T u0 - phiEnd‖ ≤ Ef)
    (hEb : ‖realFlow A (-T) w - psiEnd‖ ≤ Eb) :
    |⟪psiEnd, phiEnd⟫_ℝ| - Ef * ‖psiEnd‖ - Eb ≤ ‖P (realFlow A (2 * T) u0)‖ * ‖w‖ := by
  have hsplit : ⟪w, P (realFlow A (2 * T) u0)⟫_ℝ = ⟪realFlow A (-T) w, realFlow A T u0⟫_ℝ := by
    rw [← hP_sym, hwP, show (2 * T : ℝ) = T + T by ring, realFlow_add]
    exact inner_realFlow_eq A hA T w (realFlow A T u0)
  have hcs : |⟪realFlow A (-T) w, realFlow A T u0⟫_ℝ| ≤ ‖P (realFlow A (2 * T) u0)‖ * ‖w‖ := by
    rw [← hsplit, real_inner_comm]
    exact abs_real_inner_le_norm _ _
  have hdiff : |⟪realFlow A (-T) w, realFlow A T u0⟫_ℝ - ⟪psiEnd, phiEnd⟫_ℝ| ≤
      Eb + Ef * ‖psiEnd‖ := by
    have hdecomp : ⟪realFlow A (-T) w, realFlow A T u0⟫_ℝ - ⟪psiEnd, phiEnd⟫_ℝ =
        ⟪realFlow A (-T) w - psiEnd, realFlow A T u0⟫_ℝ +
          ⟪psiEnd, realFlow A T u0 - phiEnd⟫_ℝ := by
      rw [inner_sub_left, inner_sub_right]
      ring
    rw [hdecomp]
    have h1 : |⟪realFlow A (-T) w - psiEnd, realFlow A T u0⟫_ℝ| ≤ Eb := by
      calc
        _ ≤ ‖realFlow A (-T) w - psiEnd‖ * ‖realFlow A T u0‖ := abs_real_inner_le_norm _ _
        _ = ‖realFlow A (-T) w - psiEnd‖ * 1 := by rw [realFlow_norm_eq A hA, hu0]
        _ ≤ Eb := by linarith
    have h2 : |⟪psiEnd, realFlow A T u0 - phiEnd⟫_ℝ| ≤ Ef * ‖psiEnd‖ := by
      calc
        _ ≤ ‖psiEnd‖ * ‖realFlow A T u0 - phiEnd‖ := abs_real_inner_le_norm _ _
        _ ≤ ‖psiEnd‖ * Ef := mul_le_mul_of_nonneg_left hEf (norm_nonneg _)
        _ = Ef * ‖psiEnd‖ := mul_comm _ _
    exact (abs_add_le _ _).trans (add_le_add h1 h2)
  have htri := abs_sub_abs_le_abs_sub (⟪psiEnd, phiEnd⟫_ℝ) (⟪realFlow A (-T) w, realFlow A T u0⟫_ℝ)
  rw [abs_sub_comm] at hdiff
  linarith

theorem hasDerivAt_realFlow_apply (A : Matrix ι ι ℝ) (H : ℝ)
    (φ φ' : ℝ → EuclideanSpace ℝ ι) (s : ℝ) (hφ : HasDerivAt φ (φ' s) s) :
    HasDerivAt (fun u => realFlow A ((1 - u) * H) (φ u))
      (realFlow A ((1 - s) * H) (φ' s - H • matCLM A (φ s))) s := by
  have hα : HasDerivAt (fun u : ℝ => (1 - u) * H) (-H) s := by
    have := ((hasDerivAt_const s (1 : ℝ)).sub (hasDerivAt_id s)).mul_const H
    simpa using this
  have hmat : HasDerivAt (fun u : ℝ => realMatFlow A ((1 - u) * H))
      ((-H) • (realMatFlow A ((1 - s) * H) * A)) s := by
    have hexp : HasDerivAt (realMatFlow A) (realMatFlow A ((1 - s) * H) * A) ((1 - s) * H) :=
      hasDerivAt_exp_smul_const (𝕂 := ℝ) A ((1 - s) * H)
    exact hexp.scomp s hα
  have hclm := matToCLM.hasFDerivAt.comp_hasDerivAt s hmat
  have hprod := hclm.clm_apply hφ
  refine hprod.congr_deriv ?_
  ext i
  have hm : ((realMatFlow A ((1 - s) * H) * A) *ᵥ (φ s).ofLp) i =
      (realMatFlow A ((1 - s) * H) *ᵥ (A *ᵥ (φ s).ofLp)) i := by
    rw [Matrix.mulVec_mulVec]
  change (matCLM (-H • (realMatFlow A ((1 - s) * H) * A)) (φ s) +
      matCLM (realMatFlow A ((1 - s) * H)) (φ' s)) i =
      (matCLM (realMatFlow A ((1 - s) * H)) (φ' s - H • matCLM A (φ s))) i
  simp only [PiLp.add_apply, matCLM_apply, Matrix.smul_mulVec, Pi.smul_apply, smul_eq_mul,
    WithLp.ofLp_sub, WithLp.ofLp_smul, Matrix.mulVec_sub, Matrix.mulVec_smul, Pi.sub_apply]
  have hm' : ((matCLM A) (φ s)).ofLp = A *ᵥ (φ s).ofLp := rfl
  rw [hm, hm']; ring

/-- Fundamental ODE residual inequality on `[0, 1]` scaled by `H`. -/
theorem ode_residual_sq_bound (A : Matrix ι ι ℝ) (hA : Aᵀ = -A) (H : ℝ)
    (φ φ' : ℝ → EuclideanSpace ℝ ι)
    (hderiv : ∀ s, HasDerivAt φ (φ' s) s)
    (hcont : Continuous φ') :
    ‖realFlow A H (φ 0) - φ 1‖ ^ 2 ≤
      ∫ s in (0 : ℝ)..1, ‖φ' s - H • matCLM A (φ s)‖ ^ 2 := by
  let g (s : ℝ) : EuclideanSpace ℝ ι := realFlow A ((1 - s) * H) (φ s)
  let r (s : ℝ) : EuclideanSpace ℝ ι := φ' s - H • matCLM A (φ s)
  have hg_deriv (s : ℝ) : HasDerivAt g (realFlow A ((1 - s) * H) (r s)) s :=
    hasDerivAt_realFlow_apply A H φ φ' s (hderiv s)
  have hr_cont : Continuous r := by
    have hφ_cont : Continuous φ := continuous_iff_continuousAt.mpr fun s => (hderiv s).continuousAt
    exact hcont.sub ((ContinuousLinearMap.continuous (matCLM A)).comp hφ_cont |>.const_smul H)
  have hflow_cont : Continuous (fun s : ℝ => matCLM (realMatFlow A ((1 - s) * H))) :=
    continuous_iff_continuousAt.mpr fun s => by
      have hα : HasDerivAt (fun u : ℝ => (1 - u) * H) (-H) s := by
        simpa using ((hasDerivAt_const s (1 : ℝ)).sub (hasDerivAt_id s)).mul_const H
      have hexp : HasDerivAt (realMatFlow A) (realMatFlow A ((1 - s) * H) * A) ((1 - s) * H) :=
        hasDerivAt_exp_smul_const (𝕂 := ℝ) A ((1 - s) * H)
      have hmat := hexp.scomp s hα
      exact (matToCLM.hasFDerivAt.comp_hasDerivAt s hmat).continuousAt
  have hg'_cont : Continuous (fun s => realFlow A ((1 - s) * H) (r s)) :=
    hflow_cont.clm_apply hr_cont
  have hftc : g 1 - g 0 = ∫ s in (0 : ℝ)..1, realFlow A ((1 - s) * H) (r s) :=
    (intervalIntegral.integral_eq_sub_of_hasDerivAt (fun s _ => hg_deriv s)
      (hg'_cont.intervalIntegrable 0 1)).symm
  have hnorm_eq : ‖realFlow A H (φ 0) - φ 1‖ = ‖g 1 - g 0‖ := by
    rw [norm_sub_rev]
    simp [g, realFlow_zero]
  have hnorm_le : ‖g 1 - g 0‖ ≤ ∫ s in (0 : ℝ)..1, ‖r s‖ := by
    rw [hftc]
    calc
      ‖∫ s in (0 : ℝ)..1, realFlow A ((1 - s) * H) (r s)‖
          ≤ ∫ s in (0 : ℝ)..1, ‖realFlow A ((1 - s) * H) (r s)‖ :=
        intervalIntegral.norm_integral_le_integral_norm (by norm_num)
      _ = ∫ s in (0 : ℝ)..1, ‖r s‖ := by
        refine intervalIntegral.integral_congr fun s _ => ?_
        exact realFlow_norm_eq A hA (r s) _
  have hcs : (∫ s in (0 : ℝ)..1, ‖r s‖) ^ 2 ≤ ∫ s in (0 : ℝ)..1, ‖r s‖ ^ 2 := by
    let f2 : ℝ → ℝ := fun s => ‖r s‖
    have hint2 : IntervalIntegrable (fun s => f2 s ^ 2) MeasureTheory.volume 0 1 :=
      (hr_cont.norm.pow 2).intervalIntegrable 0 1
    have hmul : ∀ c : ℝ, 0 ≤ ∫ s in (0 : ℝ)..1, (f2 s - c) ^ 2 := fun c =>
      intervalIntegral.integral_nonneg (by norm_num) fun s _ => sq_nonneg _
    have hexp (c : ℝ) : ∫ s in (0 : ℝ)..1, (f2 s - c) ^ 2 =
        (∫ s in (0 : ℝ)..1, f2 s ^ 2) - 2 * c * (∫ s in (0 : ℝ)..1, f2 s) + c ^ 2 := by
      have h1 : ∀ s, (f2 s - c) ^ 2 = f2 s ^ 2 - (2 * c) * f2 s + c ^ 2 := fun s => by ring
      simp_rw [h1]
      rw [intervalIntegral.integral_add
            (hint2.sub ((hr_cont.norm.intervalIntegrable 0 1).const_mul _))
            intervalIntegrable_const,
          intervalIntegral.integral_sub hint2 ((hr_cont.norm.intervalIntegrable 0 1).const_mul _),
          intervalIntegral.integral_const_mul, intervalIntegral.integral_const]
      simp [f2]
    have h0 := hmul (∫ s in (0 : ℝ)..1, f2 s)
    rw [hexp] at h0
    nlinarith
  rw [hnorm_eq]
  exact (pow_le_pow_left₀ (norm_nonneg _) hnorm_le 2).trans hcs

theorem chain_segments (A : Matrix ι ι ℝ) (hA : Aᵀ = -A) (H : ℝ)
    (v : ℕ → EuclideanSpace ℝ ι) (e : ℕ → ℝ)
    (hstep : ∀ k, ‖realFlow A H (v k) - v (k + 1)‖ ≤ e k) :
    ∀ n : ℕ, ‖realFlow A ((n : ℝ) * H) (v 0) - v n‖ ≤ ∑ k ∈ Finset.range n, e k := by
  intro n
  induction n with
  | zero => simp [realFlow_zero]
  | succ n ih =>
    rw [Finset.sum_range_succ, Nat.cast_add, Nat.cast_one, add_mul, one_mul, add_comm,
      realFlow_add]
    calc
      _ = ‖(realFlow A H (realFlow A ((n : ℝ) * H) (v 0)) - realFlow A H (v n)) +
            (realFlow A H (v n) - v (n + 1))‖ := by congr 1; abel
      _ ≤ ‖realFlow A H (realFlow A ((n : ℝ) * H) (v 0) - v n)‖ +
            ‖realFlow A H (v n) - v (n + 1)‖ := by
        rw [show realFlow A H (realFlow A ((n : ℝ) * H) (v 0) - v n) =
          realFlow A H (realFlow A ((n : ℝ) * H) (v 0)) - realFlow A H (v n) from map_sub _ _ _]
        exact norm_add_le _ _
      _ = ‖realFlow A ((n : ℝ) * H) (v 0) - v n‖ + ‖realFlow A H (v n) - v (n + 1)‖ := by
        rw [realFlow_norm_eq A hA]
      _ ≤ _ := add_le_add ih (hstep n)

/-- Backward flow chaining: if `v` solves the forward ODE from `v 0` to `v n`, then
    `‖exp (-(n*H) • A) (v n) - v 0‖ ≤ ∑ e_k`. -/
theorem chain_segments_backward (A : Matrix ι ι ℝ) (hA : Aᵀ = -A) (H : ℝ)
    (v : ℕ → EuclideanSpace ℝ ι) (e : ℕ → ℝ)
    (hstep : ∀ k, ‖realFlow A H (v k) - v (k + 1)‖ ≤ e k) (n : ℕ) :
    ‖realFlow A (-((n : ℝ) * H)) (v n) - v 0‖ ≤ ∑ k ∈ Finset.range n, e k := by
  have hfwd := chain_segments A hA H v e hstep n
  have hinv : realFlow A ((n : ℝ) * H) (realFlow A (-((n : ℝ) * H)) (v n)) = v n := by
    rw [← realFlow_add, add_neg_cancel, realFlow_zero]
  have heq : ‖realFlow A (-((n : ℝ) * H)) (v n) - v 0‖ =
      ‖realFlow A ((n : ℝ) * H) (v 0) - v n‖ := by
    rw [← realFlow_norm_eq A hA (realFlow A (-((n : ℝ) * H)) (v n) - v 0) ((n : ℝ) * H),
      show realFlow A ((n : ℝ) * H) (realFlow A (-((n : ℝ) * H)) (v n) - v 0) =
        realFlow A ((n : ℝ) * H) (realFlow A (-((n : ℝ) * H)) (v n)) -
          realFlow A ((n : ℝ) * H) (v 0) from map_sub _ _ _,
      hinv, norm_sub_rev]
  rw [heq]
  exact hfwd

omit [DecidableEq ι] in
theorem poly_curve_residual_expand {d : ℕ} (A : Matrix ι ι ℝ) (H : ℝ)
    (v : Fin d → EuclideanSpace ℝ ι)
    (p p' : Fin d → ℝ → ℝ)
    (hp_cont : ∀ j, Continuous (p j))
    (hp'_cont : ∀ j, Continuous (p' j)) :
    ∫ s in (0 : ℝ)..1,
        ‖(∑ j : Fin d, p' j s • v j) - H • matCLM A (∑ j : Fin d, p j s • v j)‖ ^ 2 =
      ∑ j : Fin d, ∑ k : Fin d,
        ((∫ s in (0 : ℝ)..1, p' j s * p' k s) * ⟪v j, v k⟫_ℝ -
         2 * H * (∫ s in (0 : ℝ)..1, p' j s * p k s) * ⟪v j, matCLM A (v k)⟫_ℝ +
         H ^ 2 * (∫ s in (0 : ℝ)..1, p j s * p k s) * ⟪matCLM A (v j), matCLM A (v k)⟫_ℝ) := by
  have hint_term (j k : Fin d) :
      IntervalIntegrable
        (fun s => (p' j s * p' k s) * ⟪v j, v k⟫_ℝ -
          2 * H * (p' j s * p k s) * ⟪v j, matCLM A (v k)⟫_ℝ +
          H ^ 2 * (p j s * p k s) * ⟪matCLM A (v j), matCLM A (v k)⟫_ℝ)
        MeasureTheory.volume 0 1 := by
    refine Continuous.intervalIntegrable ?_ 0 1
    exact ((((hp'_cont j).mul (hp'_cont k)).mul continuous_const).sub
      ((continuous_const.mul ((hp'_cont j).mul (hp_cont k))).mul continuous_const)).add
      ((continuous_const.mul ((hp_cont j).mul (hp_cont k))).mul continuous_const)
  have hpoint (s : ℝ) :
      ‖(∑ j : Fin d, p' j s • v j) - H • matCLM A (∑ j : Fin d, p j s • v j)‖ ^ 2 =
      ∑ j : Fin d, ∑ k : Fin d,
        ((p' j s * p' k s) * ⟪v j, v k⟫_ℝ -
         2 * H * (p' j s * p k s) * ⟪v j, matCLM A (v k)⟫_ℝ +
         H ^ 2 * (p j s * p k s) * ⟪matCLM A (v j), matCLM A (v k)⟫_ℝ) := by
    rw [← real_inner_self_eq_norm_sq, map_sum]
    simp_rw [map_smul, Finset.smul_sum, smul_smul]
    rw [inner_sub_left, inner_sub_right, inner_sub_right]
    simp_rw [sum_inner, inner_sum, real_inner_smul_left, real_inner_smul_right]
    have hsym : ∑ j : Fin d, ∑ k : Fin d, H * p j s * (p' k s * ⟪matCLM A (v j), v k⟫_ℝ) =
        ∑ j : Fin d, ∑ k : Fin d, p' j s * (H * p k s * ⟪v j, matCLM A (v k)⟫_ℝ) := by
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun j _ => Finset.sum_congr rfl fun k _ => ?_
      rw [real_inner_comm]
      ring
    rw [hsym]
    simp only [← Finset.sum_sub_distrib]
    refine Finset.sum_congr rfl fun j _ => Finset.sum_congr rfl fun k _ => by ring
  simp_rw [hpoint]
  rw [intervalIntegral.integral_finsetSum]
  · refine Finset.sum_congr rfl fun j _ => ?_
    rw [intervalIntegral.integral_finsetSum]
    · refine Finset.sum_congr rfl fun k _ => ?_
      have h1 : IntervalIntegrable (fun s => (p' j s * p' k s) * ⟪v j, v k⟫_ℝ) MeasureTheory.volume 0 1 :=
        (((hp'_cont j).mul (hp'_cont k)).mul continuous_const).intervalIntegrable 0 1
      have h2 : IntervalIntegrable (fun s => 2 * H * (p' j s * p k s) * ⟪v j, matCLM A (v k)⟫_ℝ) MeasureTheory.volume 0 1 :=
        ((continuous_const.mul ((hp'_cont j).mul (hp_cont k))).mul continuous_const).intervalIntegrable 0 1
      have h3 : IntervalIntegrable (fun s => H ^ 2 * (p j s * p k s) * ⟪matCLM A (v j), matCLM A (v k)⟫_ℝ) MeasureTheory.volume 0 1 :=
        ((continuous_const.mul ((hp_cont j).mul (hp_cont k))).mul continuous_const).intervalIntegrable 0 1
      rw [intervalIntegral.integral_add (h1.sub h2) h3, intervalIntegral.integral_sub h1 h2,
        intervalIntegral.integral_mul_const,
        intervalIntegral.integral_mul_const, intervalIntegral.integral_const_mul,
        intervalIntegral.integral_mul_const, intervalIntegral.integral_const_mul]
    · intro k _; exact hint_term j k
  · intro j _
    refine Continuous.intervalIntegrable ?_ 0 1
    refine continuous_finsetSum Finset.univ fun k _ => ?_
    exact ((((hp'_cont j).mul (hp'_cont k)).mul continuous_const).sub
      ((continuous_const.mul ((hp'_cont j).mul (hp_cont k))).mul continuous_const)).add
      ((continuous_const.mul ((hp_cont j).mul (hp_cont k))).mul continuous_const)

/-- Complete degree-5 Lagrange segment ODE residual bound directly from the 6x6 Gram entries! -/
theorem lag5_segment_bound (A : Matrix ι ι ℝ) (hA : Aᵀ = -A) (H : ℝ)
    (v : Fin 6 → EuclideanSpace ℝ ι) :
    ‖realFlow A H (v 0) - v 5‖ ^ 2 ≤
      ∑ j : Fin 6, ∑ k : Fin 6,
        ((lag5M1 j k : ℝ) * ⟪v j, v k⟫_ℝ -
         2 * H * (lag5M2 j k : ℝ) * ⟪v j, matCLM A (v k)⟫_ℝ +
         H ^ 2 * (lag5M3 j k : ℝ) * ⟪matCLM A (v j), matCLM A (v k)⟫_ℝ) := by
  let φ (s : ℝ) : EuclideanSpace ℝ ι := ∑ j : Fin 6, evalPoly (lag5Poly j) s • v j
  let φ' (s : ℝ) : EuclideanSpace ℝ ι := ∑ j : Fin 6, evalPoly (lag5DerivPoly j) s • v j
  have hderiv (s : ℝ) : HasDerivAt φ (φ' s) s := by
    have hsum := HasDerivAt.fun_sum (u := Finset.univ)
      (A := fun (j : Fin 6) (u : ℝ) => evalPoly (lag5Poly j) u • v j)
      (A' := fun j => evalPoly (lag5DerivPoly j) s • v j) (x := s) fun j _ =>
        (hasDerivAt_evalPoly (lag5Poly j) s).smul_const (v j)
    simpa [φ, φ'] using hsum
  have hcont : Continuous φ' :=
    continuous_finsetSum Finset.univ fun j _ =>
      (evalPoly_continuous (lag5DerivPoly j)).smul continuous_const
  have h0 : φ 0 = v 0 := by
    simp only [φ]
    rw [Finset.sum_eq_single (0 : Fin 6)]
    · have := lag5Poly_at_zero 0
      rw [show (0 : ℝ) = ((0 : ℚ) : ℝ) by norm_num, evalPoly_eq_cast, this]
      simp
    · intro j _ hj
      have := lag5Poly_at_zero j
      have hjv : j.val ≠ 0 := fun h => hj (Fin.ext h)
      rw [show (0 : ℝ) = ((0 : ℚ) : ℝ) by norm_num, evalPoly_eq_cast, this, ite_eq_right hjv]
      simp
    · intro h; exact absurd (Finset.mem_univ _) h
  have h1 : φ 1 = v 5 := by
    simp only [φ]
    rw [Finset.sum_eq_single (5 : Fin 6)]
    · have := lag5Poly_at_one 5
      rw [show (1 : ℝ) = ((1 : ℚ) : ℝ) by norm_num, evalPoly_eq_cast, this]
      simp
    · intro j _ hj
      have := lag5Poly_at_one j
      have hjv : j.val ≠ 5 := fun h => hj (Fin.ext h)
      rw [show (1 : ℝ) = ((1 : ℚ) : ℝ) by norm_num, evalPoly_eq_cast, this, ite_eq_right hjv]
      simp
    · intro h; exact absurd (Finset.mem_univ _) h
  have hode := ode_residual_sq_bound A hA H φ φ' hderiv hcont
  rw [h0, h1] at hode
  have hexp := poly_curve_residual_expand A H v
    (fun j => evalPoly (lag5Poly j)) (fun j => evalPoly (lag5DerivPoly j))
    (fun j => evalPoly_continuous _) (fun j => evalPoly_continuous _)
  refine hode.trans_eq (hexp.trans ?_)
  refine Finset.sum_congr rfl fun j _ => Finset.sum_congr rfl fun k _ => ?_
  have hm1 : ∫ s in (0 : ℝ)..1, evalPoly (lag5DerivPoly j) s * evalPoly (lag5DerivPoly k) s =
      (lag5M1 j k : ℝ) := by
    simp_rw [← evalPoly_mul]; exact integral_evalPoly _
  have hm2 : ∫ s in (0 : ℝ)..1, evalPoly (lag5DerivPoly j) s * evalPoly (lag5Poly k) s =
      (lag5M2 j k : ℝ) := by
    simp_rw [← evalPoly_mul]; exact integral_evalPoly _
  have hm3 : ∫ s in (0 : ℝ)..1, evalPoly (lag5Poly j) s * evalPoly (lag5Poly k) s =
      (lag5M3 j k : ℝ) := by
    simp_rw [← evalPoly_mul]; exact integral_evalPoly _
  rw [hm1, hm2, hm3]

end
end RealSkew

end PXPODE

end Part3ODE

section Part4aMPO

open Matrix
open scoped BigOperators Classical InnerProductSpace

noncomputable section

namespace PXPMPO

/-- Open-boundary PXP flip condition on a chain of length `M` (with frozen 0s outside `0..M-1`). -/
def openCanFlip {M : ℕ} (x : Fin M → Bool) (j : Fin M) : Prop :=
  (∀ h : 0 < j.val, x ⟨j.val - 1, by omega⟩ = false) ∧
  (∀ h : j.val + 1 < M, x ⟨j.val + 1, h⟩ = false)

def openFlipAt {M : ℕ} (x : Fin M → Bool) (j : Fin M) : Fin M → Bool :=
  Function.update x j (!x j)

theorem openFlipAt_self {M : ℕ} (x : Fin M → Bool) (j : Fin M) :
    openFlipAt x j j = !x j := by
  simp [openFlipAt]

theorem openFlipAt_other {M : ℕ} (x : Fin M → Bool) {j k : Fin M} (h : k ≠ j) :
    openFlipAt x j k = x k := by
  simp [openFlipAt, h]

theorem openFlipAt_flipAt {M : ℕ} (x : Fin M → Bool) (j : Fin M) :
    openFlipAt (openFlipAt x j) j = x := by
  funext k
  by_cases h : k = j
  · subst h; simp [openFlipAt]
  · simp [openFlipAt, h]

theorem openCanFlip_flipAt {M : ℕ} (x : Fin M → Bool) (j : Fin M) :
    openCanFlip (openFlipAt x j) j ↔ openCanFlip x j := by
  unfold openCanFlip
  constructor <;> rintro ⟨h1, h2⟩ <;> refine ⟨fun h => ?_, fun h => ?_⟩
  · have hne : (⟨j.val - 1, by omega⟩ : Fin M) ≠ j := by intro e; have := congrArg Fin.val e; dsimp at this; omega
    simpa [openFlipAt_other _ hne] using h1 h
  · have hne : (⟨j.val + 1, h⟩ : Fin M) ≠ j := by intro e; have := congrArg Fin.val e; dsimp at this; omega
    simpa [openFlipAt_other _ hne] using h2 h
  · have hne : (⟨j.val - 1, by omega⟩ : Fin M) ≠ j := by intro e; have := congrArg Fin.val e; dsimp at this; omega
    simpa [openFlipAt_other _ hne] using h1 h
  · have hne : (⟨j.val + 1, h⟩ : Fin M) ≠ j := by intro e; have := congrArg Fin.val e; dsimp at this; omega
    simpa [openFlipAt_other _ hne] using h2 h

/-- Integer real-phase skew-symmetric PXP generator `A` on an open `M`-site chain. -/
def openRealAInt (M : ℕ) (x y : Fin M → Bool) : ℤ :=
  ∑ j : Fin M,
    if openCanFlip y j ∧ x = openFlipAt y j then (if y j = true then 1 else -1) else 0

def openRealA (M : ℕ) : Matrix (Fin M → Bool) (Fin M → Bool) ℝ :=
  fun x y => (openRealAInt M x y : ℝ)

theorem openRealAInt_skew (M : ℕ) (x y : Fin M → Bool) :
    openRealAInt M y x = -openRealAInt M x y := by
  unfold openRealAInt
  rw [← Finset.sum_neg_distrib]
  refine Finset.sum_congr rfl fun j _ => ?_
  by_cases h : openCanFlip y j ∧ x = openFlipAt y j
  · rcases h with ⟨hc, rfl⟩
    have hc' : openCanFlip (openFlipAt y j) j := (openCanFlip_flipAt y j).mpr hc
    have heq : y = openFlipAt (openFlipAt y j) j := (openFlipAt_flipAt y j).symm
    have h1 : openCanFlip (openFlipAt y j) j ∧ y = openFlipAt (openFlipAt y j) j := ⟨hc', heq⟩
    have h2 : openCanFlip y j ∧ openFlipAt y j = openFlipAt y j := ⟨hc, rfl⟩
    rw [ite_eq_left h1, ite_eq_left h2, openFlipAt_self]
    cases y j <;> decide
  · have h' : ¬(openCanFlip x j ∧ y = openFlipAt x j) := by
      rintro ⟨hc, rfl⟩
      exact h ⟨(openCanFlip_flipAt x j).mpr hc, (openFlipAt_flipAt x j).symm⟩
    rw [ite_eq_right h', ite_eq_right h, neg_zero]

theorem openRealA_skew (M : ℕ) : (openRealA M)ᵀ = -openRealA M := by
  ext x y
  change (openRealAInt M y x : ℝ) = -(openRealAInt M x y : ℝ)
  rw [openRealAInt_skew, Int.cast_neg]

/-- 4-state MPO tensor `W(st0, st1, s1, s2)` for `openRealAInt`. -/
def mpoW (st0 st1 : Fin 4) (s1 s2 : Bool) : ℤ :=
  match st0.val, st1.val with
  | 0, 0 => if s1 = s2 then 1 else 0
  | 0, 1 => if s1 = false ∧ s2 = false then 1 else 0
  | 1, 2 => if s1 = false ∧ s2 = true then 1 else if s1 = true ∧ s2 = false then -1 else 0
  | 2, 3 => if s1 = false ∧ s2 = false then 1 else 0
  | 3, 3 => if s1 = s2 then 1 else 0
  | _, _ => 0

def rev4 (st : Fin 4) : Fin 4 := ⟨3 - st.val, by omega⟩

theorem rev4_rev4 (st : Fin 4) : rev4 (rev4 st) = st := by
  ext; simp [rev4]; omega

theorem mpoW_rev (st0 st1 : Fin 4) (s1 s2 : Bool) :
    mpoW (rev4 st1) (rev4 st0) s1 s2 = mpoW st0 st1 s1 s2 := by
  fin_cases st0 <;> fin_cases st1 <;> cases s1 <;> cases s2 <;> rfl

/-- Left-to-right prefix contraction of the 4-state MPO over `0..n-1`. -/
def mpoPrefix : (n : ℕ) → Fin 4 → (ℕ → Bool) → (ℕ → Bool) → ℤ
  | 0, st, _, _ => if st.val < 2 then 1 else 0
  | n + 1, st, x, y => ∑ st0 : Fin 4, mpoPrefix n st0 x y * mpoW st0 st (x n) (y n)

/-- Right-to-left suffix contraction of the 4-state MPO over `n` sites. -/
def mpoSuffix : (n : ℕ) → Fin 4 → (ℕ → Bool) → (ℕ → Bool) → ℤ
  | 0, st, _, _ => if 2 ≤ st.val then 1 else 0
  | n + 1, st, x, y => ∑ st1 : Fin 4, mpoW st st1 (x 0) (y 0) *
      mpoSuffix n st1 (fun k => x (k + 1)) (fun k => y (k + 1))

theorem mpoPrefix_congr {n : ℕ} (st : Fin 4) {x x' y y' : ℕ → Bool}
    (hx : ∀ k < n, x k = x' k) (hy : ∀ k < n, y k = y' k) :
    mpoPrefix n st x y = mpoPrefix n st x' y' := by
  induction n generalizing st with
  | zero => rfl
  | succ n ih =>
    simp only [mpoPrefix]
    refine Finset.sum_congr rfl fun st0 _ => ?_
    rw [ih st0 (fun k hk => hx k (by omega)) (fun k hk => hy k (by omega)),
      hx n (by omega), hy n (by omega)]

theorem mpoPrefix_split (n m : ℕ) (x y : ℕ → Bool) :
    mpoPrefix (n + m) 2 x y + mpoPrefix (n + m) 3 x y =
      ∑ st : Fin 4, mpoPrefix n st x y * mpoSuffix m st (fun k => x (n + k)) (fun k => y (n + k)) := by
  induction m generalizing n with
  | zero =>
    simp only [Nat.add_zero, mpoSuffix, Fin.sum_univ_four]
    dsimp
    ring
  | succ m ih =>
    have hstep : n + (m + 1) = (n + 1) + m := by omega
    rw [hstep, ih (n + 1)]
    simp only [mpoPrefix, mpoSuffix]
    calc
      ∑ st1 : Fin 4, (∑ st0 : Fin 4, mpoPrefix n st0 x y * mpoW st0 st1 (x n) (y n)) *
          mpoSuffix m st1 (fun k => x (n + 1 + k)) (fun k => y (n + 1 + k))
        = ∑ st1 : Fin 4, ∑ st0 : Fin 4, mpoPrefix n st0 x y *
            (mpoW st0 st1 (x n) (y n) *
              mpoSuffix m st1 (fun k => x (n + (k + 1))) (fun k => y (n + (k + 1)))) := by
          refine Finset.sum_congr rfl fun st1 _ => ?_
          rw [Finset.sum_mul]
          refine Finset.sum_congr rfl fun st0 _ => ?_
          have hshift : (fun k => x (n + 1 + k)) = (fun k => x (n + (k + 1))) := by
            funext k; congr 1; omega
          have hshift' : (fun k => y (n + 1 + k)) = (fun k => y (n + (k + 1))) := by
            funext k; congr 1; omega
          rw [hshift, hshift', mul_assoc]
      _ = ∑ st0 : Fin 4, mpoPrefix n st0 x y *
            ∑ st1 : Fin 4, mpoW st0 st1 (x n) (y n) *
              mpoSuffix m st1 (fun k => x (n + (k + 1))) (fun k => y (n + (k + 1))) := by
          rw [Finset.sum_comm]
          exact Finset.sum_congr rfl fun st0 _ => (Finset.mul_sum _ _ _).symm

/-- Reversal identity: suffix on reversed bits equals prefix with reversed state `rev4 st`. -/
theorem mpoSuffix_eq_mpoPrefix_rev (n : ℕ) (st : Fin 4) (x y : ℕ → Bool) :
    mpoSuffix n st x y =
      mpoPrefix n (rev4 st) (fun k => x (n - 1 - k)) (fun k => y (n - 1 - k)) := by
  induction n generalizing st x y with
  | zero =>
    fin_cases st <;> rfl
  | succ n ih =>
    simp only [mpoSuffix, mpoPrefix]
    have hreidx : ∀ f : Fin 4 → ℤ, ∑ s : Fin 4, f s = ∑ s : Fin 4, f (rev4 s) := fun f =>
      (Equiv.sum_comp ⟨rev4, rev4, rev4_rev4, rev4_rev4⟩ f).symm
    rw [hreidx]
    refine Finset.sum_congr rfl fun st0 _ => ?_
    rw [ih (rev4 st0) (fun k => x (k + 1)) (fun k => y (k + 1)), rev4_rev4]
    have hw : mpoW st (rev4 st0) (x 0) (y 0) = mpoW st0 (rev4 st) (x 0) (y 0) := by
      have := mpoW_rev st0 (rev4 st) (x 0) (y 0)
      rw [rev4_rev4] at this
      exact this
    have h0 : n + 1 - 1 - n = 0 := by omega
    rw [hw, h0, mul_comm]
    congr 1
    apply mpoPrefix_congr
    · intro k hk; congr 1; omega
    · intro k hk; congr 1; omega

theorem mpoW_col0 (s1 s2 : Bool) :
    mpoW 0 0 s1 s2 = (if s1 = s2 then 1 else 0) ∧
    mpoW 1 0 s1 s2 = 0 ∧ mpoW 2 0 s1 s2 = 0 ∧ mpoW 3 0 s1 s2 = 0 := by
  cases s1 <;> cases s2 <;> decide

theorem mpoW_col1 (s1 s2 : Bool) :
    mpoW 0 1 s1 s2 = (if s1 = false ∧ s2 = false then 1 else 0) ∧
    mpoW 1 1 s1 s2 = 0 ∧ mpoW 2 1 s1 s2 = 0 ∧ mpoW 3 1 s1 s2 = 0 := by
  cases s1 <;> cases s2 <;> decide

theorem mpoW_col2 (s1 s2 : Bool) :
    mpoW 0 2 s1 s2 = 0 ∧
    mpoW 1 2 s1 s2 = (if s1 = false ∧ s2 = true then 1 else if s1 = true ∧ s2 = false then -1 else 0) ∧
    mpoW 2 2 s1 s2 = 0 ∧ mpoW 3 2 s1 s2 = 0 := by
  cases s1 <;> cases s2 <;> decide

theorem mpoW_col3 (s1 s2 : Bool) :
    mpoW 0 3 s1 s2 = 0 ∧ mpoW 1 3 s1 s2 = 0 ∧
    mpoW 2 3 s1 s2 = (if s1 = false ∧ s2 = false then 1 else 0) ∧
    mpoW 3 3 s1 s2 = (if s1 = s2 then 1 else 0) := by
  cases s1 <;> cases s2 <;> decide

theorem mpoPrefix_0 (n : ℕ) (x y : ℕ → Bool) :
    mpoPrefix n 0 x y = if ∀ k < n, x k = y k then 1 else 0 := by
  induction n with
  | zero => simp [mpoPrefix]
  | succ n ih =>
    obtain ⟨h0, h1, h2, h3⟩ := mpoW_col0 (x n) (y n)
    simp only [mpoPrefix, Fin.sum_univ_four, h0, h1, h2, h3, mul_zero, add_zero, ih]
    by_cases ha : ∀ k < n, x k = y k <;> by_cases hb : x n = y n
    · have hall : ∀ k < n + 1, x k = y k := fun k hk => by
        by_cases he : k = n
        · subst he; exact hb
        · exact ha k (by omega)
      rw [ite_eq_left ha, ite_eq_left hb, ite_eq_left hall, mul_one]
    · have hall : ¬(∀ k < n + 1, x k = y k) := fun h => hb (h n (by omega))
      rw [ite_eq_left ha, ite_eq_right hb, ite_eq_right hall, mul_zero]
    · have hall : ¬(∀ k < n + 1, x k = y k) := fun h => ha (fun k hk => h k (by omega))
      rw [ite_eq_right ha, ite_eq_left hb, ite_eq_right hall, zero_mul]
    · have hall : ¬(∀ k < n + 1, x k = y k) := fun h => hb (h n (by omega))
      rw [ite_eq_right ha, ite_eq_right hb, ite_eq_right hall, zero_mul]

theorem mpoPrefix_1 (n : ℕ) (x y : ℕ → Bool) :
    mpoPrefix n 1 x y =
      if (∀ k < n, x k = y k) ∧ (∀ _ : 0 < n, y (n - 1) = false) then 1 else 0 := by
  cases n with
  | zero => simp [mpoPrefix]
  | succ n =>
    obtain ⟨h0, h1, h2, h3⟩ := mpoW_col1 (x n) (y n)
    simp only [mpoPrefix, Fin.sum_univ_four, h0, h1, h2, h3, mul_zero, add_zero, mpoPrefix_0,
      Nat.add_sub_cancel]
    by_cases ha : ∀ k < n, x k = y k <;> by_cases hb : x n = false ∧ y n = false
    · have hall : (∀ k < n + 1, x k = y k) ∧ (∀ _ : 0 < n + 1, y n = false) := by
        refine ⟨fun k hk => ?_, fun _ => hb.2⟩
        by_cases he : k = n
        · subst he; rw [hb.1, hb.2]
        · exact ha k (by omega)
      rw [ite_eq_left ha, ite_eq_left hb, ite_eq_left hall, mul_one]
    · have hnot : ¬((∀ k < n + 1, x k = y k) ∧ (∀ _ : 0 < n + 1, y n = false)) := by
        rintro ⟨hA, hB⟩; have hy := hB (by omega); exact hb ⟨(hA n (by omega)).trans hy, hy⟩
      rw [ite_eq_left ha, ite_eq_right hb, ite_eq_right hnot, mul_zero]
    · have hnot : ¬((∀ k < n + 1, x k = y k) ∧ (∀ _ : 0 < n + 1, y n = false)) := by
        rintro ⟨hA, _⟩; exact ha (fun k hk => hA k (by omega))
      rw [ite_eq_right ha, ite_eq_left hb, ite_eq_right hnot, zero_mul]
    · have hnot : ¬((∀ k < n + 1, x k = y k) ∧ (∀ _ : 0 < n + 1, y n = false)) := by
        rintro ⟨hA, _⟩; exact ha (fun k hk => hA k (by omega))
      rw [ite_eq_right ha, ite_eq_right hb, ite_eq_right hnot, zero_mul]

theorem mpoPrefix_2 (n : ℕ) (x y : ℕ → Bool) :
    mpoPrefix n 2 x y =
      if 0 < n ∧ (∀ k < n - 1, x k = y k) ∧ (∀ _ : 1 < n, y (n - 2) = false) ∧ x (n - 1) ≠ y (n - 1)
      then (if y (n - 1) = true then 1 else -1) else 0 := by
  cases n with
  | zero => simp [mpoPrefix]
  | succ n =>
    obtain ⟨h0, h1, h2, h3⟩ := mpoW_col2 (x n) (y n)
    simp only [mpoPrefix, Fin.sum_univ_four, h0, h1, h2, h3, mul_zero, add_zero, zero_add,
      mpoPrefix_1, Nat.add_sub_cancel]
    have hgt : 0 < n + 1 := Nat.succ_pos n
    have hsub : n + 1 - 2 = n - 1 := by omega
    by_cases hpre : (∀ k < n, x k = y k) ∧ (∀ _ : 0 < n, y (n - 1) = false)
    · have hcond : (0 < n + 1 ∧ (∀ k < n, x k = y k) ∧ (∀ _ : 1 < n + 1, y (n + 1 - 2) = false) ∧ x n ≠ y n)
          ↔ x n ≠ y n :=
        ⟨fun h => h.2.2.2, fun h => ⟨hgt, hpre.1, fun h1 => by rw [hsub]; exact hpre.2 (by omega), h⟩⟩
      rw [ite_eq_left hpre, one_mul]
      rw [ite_congr (propext hcond) (fun _ => rfl) (fun _ => rfl)]
      cases x n <;> cases y n <;> decide
    · have hnot : ¬(0 < n + 1 ∧ (∀ k < n, x k = y k) ∧ (∀ _ : 1 < n + 1, y (n + 1 - 2) = false) ∧ x n ≠ y n) := by
        rintro ⟨_, hA, hB, _⟩; exact hpre ⟨hA, fun h0 => by rw [← hsub]; exact hB (by omega)⟩
      rw [ite_eq_right hpre, zero_mul, ite_eq_right hnot]

def flipTermAt (n : ℕ) (x y : ℕ → Bool) (j : ℕ) : ℤ :=
  if (∀ k < n, k ≠ j → x k = y k) ∧
     (∀ _ : 0 < j, y (j - 1) = false) ∧
     (∀ _ : j + 1 < n, y (j + 1) = false) ∧
     x j ≠ y j
  then (if y j = true then 1 else -1) else 0

theorem mpoPrefix_3 (n : ℕ) (x y : ℕ → Bool) :
    mpoPrefix n 3 x y = ∑ j ∈ Finset.range (n - 1), flipTermAt n x y j := by
  induction n with
  | zero => simp [mpoPrefix]
  | succ n ih =>
    cases n with
    | zero =>
      obtain ⟨h0, h1, _, _⟩ := mpoW_col3 (x 0) (y 0)
      simp [mpoPrefix, Fin.sum_univ_four, h0, h1]
    | succ n =>
      obtain ⟨h0, h1, h2, h3⟩ := mpoW_col3 (x (n + 1)) (y (n + 1))
      rw [mpoPrefix]
      simp only [Fin.sum_univ_four, h0, h1, h2, h3, mul_zero, zero_add, ih, mpoPrefix_2]
      rw [show n + 1 + 1 - 1 = (n + 1 - 1) + 1 by omega, Finset.sum_range_succ, add_comm]
      congr 1
      · rw [Finset.sum_mul]
        refine Finset.sum_congr rfl fun j hj => ?_
        have hjlt : j < n := by rw [Finset.mem_range] at hj; omega
        unfold flipTermAt
        by_cases hxy : x (n + 1) = y (n + 1)
        · rw [ite_eq_left hxy, mul_one]
          have heq : ((∀ k < n + 1, k ≠ j → x k = y k) ∧ (∀ _ : 0 < j, y (j - 1) = false) ∧
              (∀ _ : j + 1 < n + 1, y (j + 1) = false) ∧ x j ≠ y j) ↔
              ((∀ k < n + 2, k ≠ j → x k = y k) ∧ (∀ _ : 0 < j, y (j - 1) = false) ∧
              (∀ _ : j + 1 < n + 2, y (j + 1) = false) ∧ x j ≠ y j) := by
            constructor
            · rintro ⟨ha, hb, hc, hd⟩
              refine ⟨fun k hk hkj => ?_, hb, fun _ => hc (by omega), hd⟩
              by_cases hkn : k = n + 1
              · subst hkn; exact hxy
              · exact ha k (by omega) hkj
            · rintro ⟨ha, hb, hc, hd⟩
              exact ⟨fun k hk hkj => ha k (by omega) hkj, hb, fun _ => hc (by omega), hd⟩
          by_cases hcond : (∀ k < n + 1, k ≠ j → x k = y k) ∧ (∀ _ : 0 < j, y (j - 1) = false) ∧
              (∀ _ : j + 1 < n + 1, y (j + 1) = false) ∧ x j ≠ y j
          · rw [ite_eq_left hcond, ite_eq_left (heq.mp hcond)]
          · rw [ite_eq_right hcond, ite_eq_right (mt heq.mpr hcond)]
        · rw [ite_eq_right hxy, mul_zero]
          have hnot : ¬((∀ k < n + 2, k ≠ j → x k = y k) ∧ (∀ _ : 0 < j, y (j - 1) = false) ∧
              (∀ _ : j + 1 < n + 2, y (j + 1) = false) ∧ x j ≠ y j) := by
            rintro ⟨ha, _, _, _⟩; exact hxy (ha (n + 1) (by omega) (by omega))
          rw [ite_eq_right hnot]
      · have hidx : n + 1 - 1 = n := by omega
        rw [hidx]
        unfold flipTermAt
        have hsub : n + 1 - 2 = n - 1 := by omega
        by_cases hlast : x (n + 1) = false ∧ y (n + 1) = false
        · rw [ite_eq_left hlast, mul_one]
          have heq : (0 < n + 1 ∧ (∀ k < n, x k = y k) ∧ (∀ _ : 1 < n + 1, y (n + 1 - 2) = false) ∧ x n ≠ y n) ↔
              ((∀ k < n + 2, k ≠ n → x k = y k) ∧ (∀ _ : 0 < n, y (n - 1) = false) ∧
              (∀ _ : n + 1 < n + 2, y (n + 1) = false) ∧ x n ≠ y n) := by
            constructor
            · rintro ⟨_, ha, hb, hd⟩
              refine ⟨fun k hk hkn => ?_, fun h0 => by rw [← hsub]; exact hb (by omega),
                fun _ => hlast.2, hd⟩
              by_cases hke : k = n + 1
              · subst hke; rw [hlast.1, hlast.2]
              · exact ha k (by omega)
            · rintro ⟨ha, hb, _, hd⟩
              exact ⟨by omega, fun k hk => ha k (by omega) (by omega),
                fun h1 => by rw [hsub]; exact hb (by omega), hd⟩
          by_cases hcond : 0 < n + 1 ∧ (∀ k < n, x k = y k) ∧
              (∀ _ : 1 < n + 1, y (n + 1 - 2) = false) ∧ x n ≠ y n
          · rw [ite_eq_left hcond, ite_eq_left (heq.mp hcond)]
          · rw [ite_eq_right hcond, ite_eq_right (mt heq.mpr hcond)]
        · rw [ite_eq_right hlast, mul_zero]
          have hnot : ¬((∀ k < n + 2, k ≠ n → x k = y k) ∧ (∀ _ : 0 < n, y (n - 1) = false) ∧
              (∀ _ : n + 1 < n + 2, y (n + 1) = false) ∧ x n ≠ y n) := by
            rintro ⟨ha, _, hc, _⟩
            have hy := hc (by omega)
            exact hlast ⟨(ha (n + 1) (by omega) (by omega)).trans hy, hy⟩
          rw [ite_eq_right hnot]

def extBits {M : ℕ} (x : Fin M → Bool) (k : ℕ) : Bool :=
  if h : k < M then x ⟨k, h⟩ else false

theorem mpoPrefix_eq_openRealAInt {M : ℕ} (hM : 1 ≤ M) (x y : Fin M → Bool) :
    mpoPrefix M 2 (extBits x) (extBits y) + mpoPrefix M 3 (extBits x) (extBits y) =
      openRealAInt M x y := by
  rw [mpoPrefix_2, mpoPrefix_3, add_comm]
  have hsum : ∑ j ∈ Finset.range (M - 1), flipTermAt M (extBits x) (extBits y) j +
      flipTermAt M (extBits x) (extBits y) (M - 1) =
      ∑ j ∈ Finset.range M, flipTermAt M (extBits x) (extBits y) j := by
    rw [← Finset.sum_range_succ, Nat.sub_add_cancel hM]
  have hlast : (if 0 < M ∧ (∀ k < M - 1, extBits x k = extBits y k) ∧
      (∀ _ : 1 < M, extBits y (M - 2) = false) ∧ extBits x (M - 1) ≠ extBits y (M - 1)
      then (if extBits y (M - 1) = true then (1 : ℤ) else -1) else 0) =
      flipTermAt M (extBits x) (extBits y) (M - 1) := by
    unfold flipTermAt
    have heq : (0 < M ∧ (∀ k < M - 1, extBits x k = extBits y k) ∧
        (∀ _ : 1 < M, extBits y (M - 2) = false) ∧ extBits x (M - 1) ≠ extBits y (M - 1)) ↔
        ((∀ k < M, k ≠ M - 1 → extBits x k = extBits y k) ∧
         (∀ _ : 0 < M - 1, extBits y (M - 1 - 1) = false) ∧
         (∀ _ : M - 1 + 1 < M, extBits y (M - 1 + 1) = false) ∧
         extBits x (M - 1) ≠ extBits y (M - 1)) := by
      constructor
      · rintro ⟨_, ha, hb, hd⟩
        exact ⟨fun k hk hne => ha k (by omega),
          fun h0 => by rw [show M - 1 - 1 = M - 2 by omega]; exact hb (by omega),
          fun hlt => by omega, hd⟩
      · rintro ⟨ha, hb, _, hd⟩
        exact ⟨by omega, fun k hk => ha k (by omega) (by omega),
          fun h1 => by rw [show M - 2 = M - 1 - 1 by omega]; exact hb (by omega), hd⟩
    by_cases hc : 0 < M ∧ (∀ k < M - 1, extBits x k = extBits y k) ∧
        (∀ _ : 1 < M, extBits y (M - 2) = false) ∧ extBits x (M - 1) ≠ extBits y (M - 1)
    · rw [ite_eq_left hc, ite_eq_left (heq.mp hc)]
    · rw [ite_eq_right hc, ite_eq_right (mt heq.mpr hc)]
  rw [hlast, hsum, openRealAInt, ← Fin.sum_univ_eq_sum_range]
  refine Finset.sum_congr rfl fun j _ => ?_
  unfold flipTermAt
  have h1 : extBits y j.val = y j := by simp [extBits, j.isLt]
  have h2 : extBits x j.val = x j := by simp [extBits, j.isLt]
  have heq : ((∀ k < M, k ≠ j.val → extBits x k = extBits y k) ∧
      (∀ _ : 0 < j.val, extBits y (j.val - 1) = false) ∧
      (∀ _ : j.val + 1 < M, extBits y (j.val + 1) = false) ∧
      extBits x j.val ≠ extBits y j.val) ↔
      (openCanFlip y j ∧ x = openFlipAt y j) := by
    constructor
    · rintro ⟨ha, hb, hc, hd⟩
      refine ⟨⟨fun h0 => by simpa [extBits, show j.val - 1 < M by omega] using hb h0,
               fun hlt => by simpa [extBits, hlt] using hc hlt⟩, ?_⟩
      funext k
      by_cases hkj : k = j
      · subst hkj; rw [openFlipAt_self]; rw [h1, h2] at hd
        cases hx : x k <;> cases hy : y k <;> simp_all
      · rw [openFlipAt_other _ hkj]
        simpa [extBits, k.isLt] using ha k.val k.isLt (fun h => hkj (Fin.ext h))
    · rintro ⟨⟨hb, hc⟩, rfl⟩
      refine ⟨fun k hk hne => ?_, fun h0 => ?_, fun hlt => ?_, ?_⟩
      · have hkj : (⟨k, hk⟩ : Fin M) ≠ j := fun h => hne (congrArg Fin.val h)
        simp [extBits, hk, openFlipAt_other _ hkj]
      · simpa [extBits, show j.val - 1 < M by omega] using hb h0
      · simpa [extBits, hlt] using hc hlt
      · rw [h1, show extBits (openFlipAt y j) j.val = !y j by simp [extBits, j.isLt, openFlipAt_self]]
        cases y j <;> decide
  by_cases hc : openCanFlip y j ∧ x = openFlipAt y j
  · rw [ite_eq_left (heq.mpr hc), ite_eq_left hc, h1]
  · rw [ite_eq_right (mt heq.mp hc), ite_eq_right hc]

theorem openRealAInt_29_split (x y : Fin 29 → Bool) :
    openRealAInt 29 x y =
      ∑ st0 : Fin 4, ∑ st1 : Fin 4,
        mpoPrefix 14 st0 (extBits x) (extBits y) *
        mpoW st0 st1 (x 14) (y 14) *
        mpoPrefix 14 (rev4 st1)
          (fun k => extBits x (28 - k)) (fun k => extBits y (28 - k)) := by
  rw [← mpoPrefix_eq_openRealAInt (by decide : 1 ≤ 29)]
  have hsp := mpoPrefix_split 14 15 (extBits x) (extBits y)
  rw [hsp]
  refine Finset.sum_congr rfl fun st0 _ => ?_
  rw [mpoSuffix, Finset.mul_sum]
  refine Finset.sum_congr rfl fun st1 _ => ?_
  rw [← mul_assoc]
  have hx14 : extBits x (14 + 0) = x 14 := by simp [extBits]
  have hy14 : extBits y (14 + 0) = y 14 := by simp [extBits]
  have hrev : mpoPrefix 14 (rev4 st1)
      (fun k => extBits x (14 + (14 - 1 - k + 1))) (fun k => extBits y (14 + (14 - 1 - k + 1))) =
      mpoPrefix 14 (rev4 st1) (fun k => extBits x (28 - k)) (fun k => extBits y (28 - k)) := by
    apply mpoPrefix_congr
    · intro k hk; congr 1; omega
    · intro k hk; congr 1; omega
  rw [hx14, hy14, mpoSuffix_eq_mpoPrefix_rev, hrev]

def mpoW2 (l0 r0 l1 r1 : Fin 4) (s1 s2 : Bool) : ℤ :=
  mpoW l0 l1 false s1 * mpoW r0 r1 false s2 + mpoW l0 l1 true s1 * mpoW r0 r1 true s2

theorem mpoW2_eq_sum (l0 r0 l1 r1 : Fin 4) (s1 s2 : Bool) :
    mpoW2 l0 r0 l1 r1 s1 s2 = ∑ sz : Bool, mpoW l0 l1 sz s1 * mpoW r0 r1 sz s2 := by
  simp [mpoW2, add_comm]

/-- Reflection-symmetric MPS on `M = 29` with bond dimension `4`, using plain functions
    `Fin 4 → Fin 4 → ℤ` for zero transparency overhead. -/
structure SymMPS where
  left : Fin 14 → Bool → Fin 4 → Fin 4 → ℤ
  center : Bool → Fin 4 → Fin 4 → ℤ

def leftVecAux (phi : SymMPS) : (k : ℕ) → (k ≤ 14) → (Fin 14 → Bool) → (Fin 4 → ℤ)
  | 0, _, _ => fun a => if a = 0 then 1 else 0
  | k + 1, hk, xL => fun b =>
      ∑ a : Fin 4, leftVecAux phi k (by omega) xL a * phi.left ⟨k, by omega⟩ (xL ⟨k, by omega⟩) a b

def leftVec (phi : SymMPS) (xL : Fin 14 → Bool) : Fin 4 → ℤ :=
  leftVecAux phi 14 le_rfl xL

def evalSymMPSInt (phi : SymMPS) (x : Fin 29 → Bool) : ℤ :=
  ∑ a : Fin 4, ∑ b : Fin 4,
    leftVec phi (fun j => x ⟨j.val, by omega⟩) a *
    phi.center (x 14) a b *
    leftVec phi (fun j => x ⟨28 - j.val, by omega⟩) b

def split29 : (Fin 29 → Bool) ≃ (Fin 14 → Bool) × Bool × (Fin 14 → Bool) where
  toFun x := (fun j => x ⟨j.val, by omega⟩, x 14, fun j => x ⟨28 - j.val, by omega⟩)
  invFun p i :=
    if h1 : i.val < 14 then p.1 ⟨i.val, h1⟩
    else if h2 : i.val = 14 then p.2.1
    else p.2.2 ⟨28 - i.val, by omega⟩
  left_inv x := by
    funext i
    by_cases h1 : i.val < 14
    · simp [h1]
    · by_cases h2 : i.val = 14
      · simp [h2]; congr 1; ext; dsimp; exact h2.symm
      · simp [h1, h2]; congr 1; ext; dsimp; omega
  right_inv := by
    rintro ⟨xL, xC, xR⟩
    refine Prod.ext (funext fun j => ?_) (Prod.ext ?_ (funext fun j => ?_))
    · simp [j.isLt]
    · simp
    · have h1 : ¬(28 - j.val < 14) := by omega
      have h2 : ¬(28 - j.val = 14) := by omega
      simp only [h1, h2, dite_false]
      congr 1; ext; dsimp; omega

/-- Exact 16-state left environment after `k` sites (`0 ≤ k ≤ 14`). -/
def exactEnv (phi psi : SymMPS) : (k : ℕ) → (k ≤ 14) → Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℤ
  | 0, _, l, r, a, b =>
      if l.val < 2 ∧ r.val < 2 ∧ a = 0 ∧ b = 0 then 1 else 0
  | k + 1, hk, l1, r1, a1, b1 =>
      ∑ l0 : Fin 4, ∑ r0 : Fin 4, ∑ s1 : Bool, ∑ s2 : Bool,
        mpoW2 l0 r0 l1 r1 s1 s2 *
          ∑ b0 : Fin 4, (∑ a0 : Fin 4, phi.left ⟨k, by omega⟩ s1 a0 a1 *
            exactEnv phi psi k (by omega) l0 r0 a0 b0) * psi.left ⟨k, by omega⟩ s2 b0 b1

theorem leftVecAux_congr (phi : SymMPS) (k : ℕ) (hk : k ≤ 14) {x y : Fin 14 → Bool}
    (h : ∀ j : Fin 14, j.val < k → x j = y j) :
    leftVecAux phi k hk x = leftVecAux phi k hk y := by
  induction k with
  | zero => rfl
  | succ k ih =>
    funext b
    simp only [leftVecAux]
    rw [ih (by omega) (fun j hj => h j (by omega)), h ⟨k, by omega⟩ (by dsimp; omega)]

theorem exactEnv_eq_sum (phi psi : SymMPS) (k : ℕ) (hk : k ≤ 14) :
    ∀ (l r a b : Fin 4),
      exactEnv phi psi k hk l r a b =
        ∑ xL : Fin k → Bool, ∑ yL : Fin k → Bool, ∑ zL : Fin k → Bool,
          leftVecAux phi k hk (fun j => if h : j.val < k then xL ⟨j.val, h⟩ else false) a *
          leftVecAux psi k hk (fun j => if h : j.val < k then yL ⟨j.val, h⟩ else false) b *
          mpoPrefix k l (extBits zL) (extBits xL) *
          mpoPrefix k r (extBits zL) (extBits yL) := by
  induction k with
  | zero =>
    intro l r a b
    simp only [exactEnv, leftVecAux, mpoPrefix, Fintype.sum_unique]
    by_cases h1 : l.val < 2 <;> by_cases h2 : r.val < 2 <;> by_cases h3 : a = 0 <;> by_cases h4 : b = 0 <;>
      simp [h1, h2, h3, h4]
  | succ k ih =>
    intro l1 r1 a1 b1
    let splitK : (Fin (k + 1) → Bool) ≃ (Fin k → Bool) × Bool :=
      { toFun := fun f => (fun i => f i.castSucc, f (Fin.last k))
        invFun := fun p => Fin.snoc p.1 p.2
        left_inv := fun f => by
          funext i
          refine Fin.lastCases ?_ ?_ i
          · simp [Fin.snoc]
          · intro j; simp [Fin.snoc]
        right_inv := fun ⟨g, s⟩ => Prod.ext (funext fun i => by simp [Fin.snoc]) (by simp [Fin.snoc]) }
    have hsplit_sum (F : (Fin (k + 1) → Bool) → ℤ) :
        ∑ f : Fin (k + 1) → Bool, F f = ∑ p : Fin k → Bool, ∑ s : Bool, F (Fin.snoc p s) := by
      rw [← Equiv.sum_comp splitK.symm, Fintype.sum_prod_type]
      rfl
    have hpad (φ : SymMPS) (c1 : Fin 4) (p : Fin k → Bool) (s : Bool) :
        leftVecAux φ (k + 1) hk (fun j => if h : j.val < k + 1 then (Fin.snoc p s : Fin (k + 1) → Bool) ⟨j.val, h⟩ else false) c1 =
          ∑ c0 : Fin 4, leftVecAux φ k (by omega) (fun j => if h : j.val < k then p ⟨j.val, h⟩ else false) c0 *
            φ.left ⟨k, by omega⟩ s c0 c1 := by
      simp only [leftVecAux]
      have hlast : (if h : k < k + 1 then (Fin.snoc p s : Fin (k + 1) → Bool) ⟨k, h⟩ else false) = s := by
        simp [Fin.snoc]
      rw [hlast]
      refine Finset.sum_congr rfl fun c0 _ => ?_
      congr 1
      have hcongr := leftVecAux_congr φ k (by omega)
        (x := fun j => if h : j.val < k + 1 then (Fin.snoc p s : Fin (k + 1) → Bool) ⟨j.val, h⟩ else false)
        (y := fun j => if h : j.val < k then p ⟨j.val, h⟩ else false)
        (fun j hj => by
          have hlt : j.val < k + 1 := by omega
          simp only [hlt, hj, dite_true]
          have : (⟨j.val, hlt⟩ : Fin (k + 1)) = (⟨j.val, hj⟩ : Fin k).castSucc := rfl
          rw [this, Fin.snoc_castSucc])
      exact congrFun hcongr c0
    have hmpo_snoc (st : Fin 4) (zp xp : Fin k → Bool) (sz sx : Bool) :
        mpoPrefix (k + 1) st (extBits (Fin.snoc zp sz)) (extBits (Fin.snoc xp sx)) =
          ∑ st0 : Fin 4, mpoPrefix k st0 (extBits zp) (extBits xp) * mpoW st0 st sz sx := by
      simp only [mpoPrefix]
      refine Finset.sum_congr rfl fun st0 _ => ?_
      have hz : extBits (Fin.snoc zp sz) k = sz := by simp [extBits, Fin.snoc]
      have hx : extBits (Fin.snoc xp sx) k = sx := by simp [extBits, Fin.snoc]
      rw [hz, hx]
      congr 1
      apply mpoPrefix_congr
      · intro i hi
        have hi' : i < k + 1 := by omega
        simp only [extBits, hi, hi', dite_true]
        have : (⟨i, hi'⟩ : Fin (k + 1)) = (⟨i, hi⟩ : Fin k).castSucc := rfl
        rw [this, Fin.snoc_castSucc]
      · intro i hi
        have hi' : i < k + 1 := by omega
        simp only [extBits, hi, hi', dite_true]
        have : (⟨i, hi'⟩ : Fin (k + 1)) = (⟨i, hi⟩ : Fin k).castSucc := rfl
        rw [this, Fin.snoc_castSucc]
    -- Direct nested-sum proof (zero 10-tuple Fintype.sum_prod_type simp blowup!)
    let Pphi (xp : Fin k → Bool) (a0 : Fin 4) :=
      leftVecAux phi k (by omega) (fun j => if h : j.val < k then xp ⟨j.val, h⟩ else false) a0
    let Ppsi (yp : Fin k → Bool) (b0 : Fin 4) :=
      leftVecAux psi k (by omega) (fun j => if h : j.val < k then yp ⟨j.val, h⟩ else false) b0
    let M1 (zp xp : Fin k → Bool) (l0 : Fin 4) := mpoPrefix k l0 (extBits zp) (extBits xp)
    let M2 (zp yp : Fin k → Bool) (r0 : Fin 4) := mpoPrefix k r0 (extBits zp) (extBits yp)
    have hL : exactEnv phi psi (k + 1) hk l1 r1 a1 b1 =
        ∑ l0 : Fin 4, ∑ r0 : Fin 4, ∑ s1 : Bool, ∑ s2 : Bool, ∑ sz : Bool, ∑ a0 : Fin 4, ∑ b0 : Fin 4,
          (mpoW l0 l1 sz s1 * mpoW r0 r1 sz s2 * phi.left ⟨k, by omega⟩ s1 a0 a1 * psi.left ⟨k, by omega⟩ s2 b0 b1) *
          (∑ xp : Fin k → Bool, ∑ yp : Fin k → Bool, ∑ zp : Fin k → Bool,
            Pphi xp a0 * Ppsi yp b0 * M1 zp xp l0 * M2 zp yp r0) := by
      unfold exactEnv
      refine Finset.sum_congr rfl fun l0 _ => Finset.sum_congr rfl fun r0 _ =>
        Finset.sum_congr rfl fun s1 _ => Finset.sum_congr rfl fun s2 _ => ?_
      rw [mpoW2_eq_sum, Finset.mul_sum]
      conv_lhs =>
        arg 2; ext b0
        rw [Finset.sum_mul]
        arg 2; ext sz
        rw [Finset.sum_mul, Finset.mul_sum]
        arg 2; ext a0
        rw [ih (by omega) l0 r0 a0 b0]
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun sz _ => ?_
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun a0 _ => Finset.sum_congr rfl fun b0 _ => ?_
      dsimp only [Pphi, Ppsi, M1, M2]
      ring
    have hR : (∑ xL : Fin (k + 1) → Bool, ∑ yL : Fin (k + 1) → Bool, ∑ zL : Fin (k + 1) → Bool,
          leftVecAux phi (k + 1) hk (fun j => if h : j.val < k + 1 then xL ⟨j.val, h⟩ else false) a1 *
          leftVecAux psi (k + 1) hk (fun j => if h : j.val < k + 1 then yL ⟨j.val, h⟩ else false) b1 *
          mpoPrefix (k + 1) l1 (extBits zL) (extBits xL) *
          mpoPrefix (k + 1) r1 (extBits zL) (extBits yL)) =
        ∑ l0 : Fin 4, ∑ r0 : Fin 4, ∑ s1 : Bool, ∑ s2 : Bool, ∑ sz : Bool, ∑ a0 : Fin 4, ∑ b0 : Fin 4,
          (mpoW l0 l1 sz s1 * mpoW r0 r1 sz s2 * phi.left ⟨k, by omega⟩ s1 a0 a1 * psi.left ⟨k, by omega⟩ s2 b0 b1) *
          (∑ xp : Fin k → Bool, ∑ yp : Fin k → Bool, ∑ zp : Fin k → Bool,
            Pphi xp a0 * Ppsi yp b0 * M1 zp xp l0 * M2 zp yp r0) := by
      have hinner2 (xp yp zp : Fin k → Bool) (s1 s2 sz : Bool) :
          (∑ a0 : Fin 4, Pphi xp a0 * phi.left ⟨k, by omega⟩ s1 a0 a1) *
          (∑ b0 : Fin 4, Ppsi yp b0 * psi.left ⟨k, by omega⟩ s2 b0 b1) *
          (∑ l0 : Fin 4, M1 zp xp l0 * mpoW l0 l1 sz s1) *
          (∑ r0 : Fin 4, M2 zp yp r0 * mpoW r0 r1 sz s2) =
          ∑ l0 : Fin 4, ∑ r0 : Fin 4, ∑ a0 : Fin 4, ∑ b0 : Fin 4,
            (mpoW l0 l1 sz s1 * mpoW r0 r1 sz s2 * phi.left ⟨k, by omega⟩ s1 a0 a1 * psi.left ⟨k, by omega⟩ s2 b0 b1) *
            (Pphi xp a0 * Ppsi yp b0 * M1 zp xp l0 * M2 zp yp r0) := by
        have hre : ∀ A B C D : ℤ, A * B * C * D = C * (D * (A * B)) := fun _ _ _ _ => by ring
        rw [hre, Finset.sum_mul]
        refine Finset.sum_congr rfl fun l0 _ => ?_
        rw [Finset.sum_mul, Finset.mul_sum]
        refine Finset.sum_congr rfl fun r0 _ => ?_
        rw [Finset.sum_mul, Finset.mul_sum, Finset.mul_sum]
        refine Finset.sum_congr rfl fun a0 _ => ?_
        rw [Finset.mul_sum, Finset.mul_sum, Finset.mul_sum]
        refine Finset.sum_congr rfl fun b0 _ => by ring
      rw [hsplit_sum]
      conv_lhs =>
        arg 2; ext xp; arg 2; ext s1
        rw [hsplit_sum]
        arg 2; ext yp; arg 2; ext s2
        rw [hsplit_sum]
        arg 2; ext zp; arg 2; ext sz
        rw [hpad, hpad, hmpo_snoc, hmpo_snoc]
      trans (∑ xp : Fin k → Bool, ∑ s1 : Bool, ∑ yp : Fin k → Bool, ∑ s2 : Bool, ∑ zp : Fin k → Bool, ∑ sz : Bool,
          ∑ l0 : Fin 4, ∑ r0 : Fin 4, ∑ a0 : Fin 4, ∑ b0 : Fin 4,
            (mpoW l0 l1 sz s1 * mpoW r0 r1 sz s2 * phi.left ⟨k, by omega⟩ s1 a0 a1 * psi.left ⟨k, by omega⟩ s2 b0 b1) *
            (Pphi xp a0 * Ppsi yp b0 * M1 zp xp l0 * M2 zp yp r0))
      · exact Finset.sum_congr rfl fun xp _ => Finset.sum_congr rfl fun s1 _ =>
          Finset.sum_congr rfl fun yp _ => Finset.sum_congr rfl fun s2 _ =>
          Finset.sum_congr rfl fun zp _ => Finset.sum_congr rfl fun sz _ =>
            hinner2 xp yp zp s1 s2 sz
      -- Pull s1, s2, sz, l0, r0, a0, b0 outside xp, yp, zp using Finset.sum_comm
      have hswap (F : (Fin k → Bool) → (Fin k → Bool) → (Fin k → Bool) → Bool → Bool → Bool → Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℤ) :
          (∑ xp, ∑ s1, ∑ yp, ∑ s2, ∑ zp, ∑ sz, ∑ l0, ∑ r0, ∑ a0, ∑ b0, F xp yp zp s1 s2 sz l0 r0 a0 b0) =
          ∑ l0, ∑ r0, ∑ s1, ∑ s2, ∑ sz, ∑ a0, ∑ b0, ∑ xp, ∑ yp, ∑ zp, F xp yp zp s1 s2 sz l0 r0 a0 b0 := by
        -- 1. move zp right of (sz, l0, r0, a0, b0) -> (xp, s1, yp, s2, sz, l0, r0, a0, b0, zp)
        conv_lhs =>
          arg 2; ext xp; arg 2; ext s1; arg 2; ext yp; arg 2; ext s2
          rw [Finset.sum_comm]
          arg 2; ext sz; rw [Finset.sum_comm]
          arg 2; ext l0; rw [Finset.sum_comm]
          arg 2; ext r0; rw [Finset.sum_comm]
          arg 2; ext a0; rw [Finset.sum_comm]
        -- 2. move yp right of (s2, sz, l0, r0, a0, b0) -> (xp, s1, s2, sz, l0, r0, a0, b0, yp, zp)
        conv_lhs =>
          arg 2; ext xp; arg 2; ext s1
          rw [Finset.sum_comm]
          arg 2; ext s2; rw [Finset.sum_comm]
          arg 2; ext sz; rw [Finset.sum_comm]
          arg 2; ext l0; rw [Finset.sum_comm]
          arg 2; ext r0; rw [Finset.sum_comm]
          arg 2; ext a0; rw [Finset.sum_comm]
        -- 3. move xp right of (s1, s2, sz, l0, r0, a0, b0) -> (s1, s2, sz, l0, r0, a0, b0, xp, yp, zp)
        rw [Finset.sum_comm]
        conv_lhs =>
          arg 2; ext s1; rw [Finset.sum_comm]
          arg 2; ext s2; rw [Finset.sum_comm]
          arg 2; ext sz; rw [Finset.sum_comm]
          arg 2; ext l0; rw [Finset.sum_comm]
          arg 2; ext r0; rw [Finset.sum_comm]
          arg 2; ext a0; rw [Finset.sum_comm]
        -- 4. move (l0, r0) left of sz, then s2, then s1 -> (l0, r0, s1, s2, sz, a0, b0, xp, yp, zp)
        conv_lhs =>
          arg 2; ext s1; arg 2; ext s2
          rw [Finset.sum_comm]
          arg 2; ext l0; rw [Finset.sum_comm]
        conv_lhs =>
          arg 2; ext s1
          rw [Finset.sum_comm]
          arg 2; ext l0; rw [Finset.sum_comm]
        rw [Finset.sum_comm]
        conv_lhs => arg 2; ext l0; rw [Finset.sum_comm]
      rw [hswap]
      refine Finset.sum_congr rfl fun l0 _ => Finset.sum_congr rfl fun r0 _ =>
        Finset.sum_congr rfl fun s1 _ => Finset.sum_congr rfl fun s2 _ =>
        Finset.sum_congr rfl fun sz _ => Finset.sum_congr rfl fun a0 _ =>
        Finset.sum_congr rfl fun b0 _ => ?_
      rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun xp _ => ?_
      rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun yp _ => ?_
      rw [Finset.mul_sum]
    exact hL.trans hR.symm

def centerTrace (Cphi L Cpsi R : Fin 4 → Fin 4 → ℤ) : ℤ :=
  ∑ a : Fin 4, ∑ b : Fin 4, ∑ ap : Fin 4, ∑ bp : Fin 4,
    L a b * Cphi a ap * Cpsi b bp * R ap bp

def exactEvalFromEnv (phi psi : SymMPS) (L : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℤ) : ℤ × ℤ × ℤ :=
  let gpp := ∑ s : Bool, centerTrace (phi.center s) (L 0 0) (psi.center s) (L 0 0)
  let gpa := ∑ r0 : Fin 4, ∑ r1 : Fin 4, ∑ s1 : Bool, ∑ s2 : Bool,
    mpoW r0 r1 s1 s2 * centerTrace (phi.center s1) (L 0 r0) (psi.center s2) (L 0 (rev4 r1))
  let gaa := ∑ l0 : Fin 4, ∑ r0 : Fin 4, ∑ l1 : Fin 4, ∑ r1 : Fin 4, ∑ s1 : Bool, ∑ s2 : Bool,
    mpoW2 l0 r0 l1 r1 s1 s2 * centerTrace (phi.center s1) (L l0 r0) (psi.center s2) (L (rev4 l1) (rev4 r1))
  (gpp, gpa, gaa)

def exactEvalPair (phi psi : SymMPS) : ℤ × ℤ × ℤ :=
  exactEvalFromEnv phi psi (exactEnv phi psi 14 le_rfl)

theorem exactEnv14_eq (phi psi : SymMPS) (l r a b : Fin 4) :
    exactEnv phi psi 14 le_rfl l r a b =
      ∑ xL : Fin 14 → Bool, ∑ yL : Fin 14 → Bool, ∑ zL : Fin 14 → Bool,
        leftVec phi xL a * leftVec psi yL b *
        mpoPrefix 14 l (extBits zL) (extBits xL) *
        mpoPrefix 14 r (extBits zL) (extBits yL) := by
  have h := exactEnv_eq_sum phi psi 14 le_rfl l r a b
  simpa only [leftVec, Fin.is_lt, dite_true, Fin.eta] using h

theorem exactEnv14_00_eq (phi psi : SymMPS) (a b : Fin 4) :
    exactEnv phi psi 14 le_rfl 0 0 a b =
      ∑ xL : Fin 14 → Bool, leftVec phi xL a * leftVec psi xL b := by
  rw [exactEnv14_eq]
  refine Finset.sum_congr rfl fun xL _ => ?_
  rw [Finset.sum_eq_single xL]
  · rw [Finset.sum_eq_single xL]
    · simp [mpoPrefix_0]
    · intro zL _ hz
      have hne : ¬(∀ k < 14, extBits zL k = extBits xL k) := fun hall =>
        hz (funext fun j => by simpa [extBits, j.isLt] using hall j.val j.isLt)
      simp [mpoPrefix_0, hne]
    · intro h; exact absurd (Finset.mem_univ _) h
  · intro yL _ hy
    refine Finset.sum_eq_zero fun zL _ => ?_
    by_cases hzx : ∀ k < 14, extBits zL k = extBits xL k
    · have hzy : ¬(∀ k < 14, extBits zL k = extBits yL k) := fun h2 =>
        hy (funext fun j => by
          have h1 := hzx j.val j.isLt; have h2' := h2 j.val j.isLt
          simp only [extBits, j.isLt, dite_true] at h1 h2'; exact h2'.symm.trans h1)
      simp [mpoPrefix_0, hzy]
    · simp [mpoPrefix_0, hzx]
  · intro h; exact absurd (Finset.mem_univ _) h

theorem exactEnv14_0r_eq (phi psi : SymMPS) (r a b : Fin 4) :
    exactEnv phi psi 14 le_rfl 0 r a b =
      ∑ xL : Fin 14 → Bool, ∑ yL : Fin 14 → Bool,
        leftVec phi xL a * leftVec psi yL b * mpoPrefix 14 r (extBits xL) (extBits yL) := by
  rw [exactEnv14_eq]
  refine Finset.sum_congr rfl fun xL _ => Finset.sum_congr rfl fun yL _ => ?_
  rw [Finset.sum_eq_single xL]
  · simp [mpoPrefix_0]
  · intro zL _ hz
    have hne : ¬(∀ k < 14, extBits zL k = extBits xL k) := fun hall =>
      hz (funext fun j => by simpa [extBits, j.isLt] using hall j.val j.isLt)
    simp [mpoPrefix_0, hne]
  · intro h; exact absurd (Finset.mem_univ _) h

theorem evalSymMPSInt_split (φ : SymMPS) (xL xR : Fin 14 → Bool) (xC : Bool) :
    evalSymMPSInt φ (split29.symm (xL, xC, xR)) =
      ∑ a : Fin 4, ∑ b : Fin 4, leftVec φ xL a * φ.center xC a b * leftVec φ xR b := by
  unfold evalSymMPSInt
  have hL : (fun j : Fin 14 => split29.symm (xL, xC, xR) ⟨j.val, by omega⟩) = xL := by
    funext j; simp [split29, j.isLt]
  have hC : split29.symm (xL, xC, xR) 14 = xC := by simp [split29]
  have hR : (fun j : Fin 14 => split29.symm (xL, xC, xR) ⟨28 - j.val, by omega⟩) = xR := by
    funext j
    have h1 : ¬(28 - j.val < 14) := by omega
    have h2 : ¬(28 - j.val = 14) := by omega
    simp only [split29, Equiv.coe_fn_symm_mk, h1, h2, dite_false]
    congr 1; ext; dsimp; omega
  rw [hL, hC, hR]

theorem openRealAInt_split29 (xL xR yL yR : Fin 14 → Bool) (xC yC : Bool) :
    openRealAInt 29 (split29.symm (xL, xC, xR)) (split29.symm (yL, yC, yR)) =
      ∑ r0 : Fin 4, ∑ r1 : Fin 4,
        mpoPrefix 14 r0 (extBits xL) (extBits yL) *
        mpoW r0 r1 xC yC *
        mpoPrefix 14 (rev4 r1) (extBits xR) (extBits yR) := by
  rw [openRealAInt_29_split]
  refine Finset.sum_congr rfl fun r0 _ => Finset.sum_congr rfl fun r1 _ => ?_
  have hC1 : split29.symm (xL, xC, xR) 14 = xC := by simp [split29]
  have hC2 : split29.symm (yL, yC, yR) 14 = yC := by simp [split29]
  have hL : mpoPrefix 14 r0 (extBits (split29.symm (xL, xC, xR))) (extBits (split29.symm (yL, yC, yR))) =
      mpoPrefix 14 r0 (extBits xL) (extBits yL) := by
    apply mpoPrefix_congr
    · intro k hk; simp [extBits, split29, hk, show k < 29 by omega]
    · intro k hk; simp [extBits, split29, hk, show k < 29 by omega]
  have hR : mpoPrefix 14 (rev4 r1) (fun k => extBits (split29.symm (xL, xC, xR)) (28 - k))
      (fun k => extBits (split29.symm (yL, yC, yR)) (28 - k)) =
      mpoPrefix 14 (rev4 r1) (extBits xR) (extBits yR) := by
    apply mpoPrefix_congr
    · intro k hk
      have hlt29 : 28 - k < 29 := by omega
      have h1 : ¬(28 - k < 14) := by omega
      have h2 : ¬(28 - k = 14) := by omega
      simp only [extBits, hk, hlt29, dite_true, split29, Equiv.coe_fn_symm_mk, h1, h2, dite_false]
      congr 1; ext; dsimp; omega
    · intro k hk
      have hlt29 : 28 - k < 29 := by omega
      have h1 : ¬(28 - k < 14) := by omega
      have h2 : ¬(28 - k = 14) := by omega
      simp only [extBits, hk, hlt29, dite_true, split29, Equiv.coe_fn_symm_mk, h1, h2, dite_false]
      congr 1; ext; dsimp; omega
  rw [hC1, hC2, hL, hR]

def halfVecA (phi : SymMPS) (zL : Fin 14 → Bool) (st a : Fin 4) : ℤ :=
  ∑ xL : Fin 14 → Bool, leftVec phi xL a * mpoPrefix 14 st (extBits zL) (extBits xL)

theorem exactEnv14_eq_halfVecA (phi psi : SymMPS) (l r a b : Fin 4) :
    exactEnv phi psi 14 le_rfl l r a b =
      ∑ zL : Fin 14 → Bool, halfVecA phi zL l a * halfVecA psi zL r b := by
  rw [exactEnv14_eq]
  conv_lhs =>
    arg 2; ext xL
    rw [Finset.sum_comm]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun zL _ => ?_
  unfold halfVecA
  rw [Finset.sum_mul]
  refine Finset.sum_congr rfl fun xL _ => ?_
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun yL _ => by ring

theorem exactEnv14_0r_eq_halfVecA (phi psi : SymMPS) (r a b : Fin 4) :
    exactEnv phi psi 14 le_rfl 0 r a b =
      ∑ zL : Fin 14 → Bool, leftVec phi zL a * halfVecA psi zL r b := by
  rw [exactEnv14_0r_eq]
  refine Finset.sum_congr rfl fun zL _ => ?_
  unfold halfVecA
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun yL _ => by ring

theorem sum_A_mul_symMPS (phi : SymMPS) (zL zR : Fin 14 → Bool) (zC : Bool) :
    ∑ x : Fin 29 → Bool, openRealAInt 29 (split29.symm (zL, zC, zR)) x * evalSymMPSInt phi x =
      ∑ l0 : Fin 4, ∑ l1 : Fin 4, ∑ s1 : Bool, ∑ a : Fin 4, ∑ ap : Fin 4,
        mpoW l0 l1 zC s1 * phi.center s1 a ap * halfVecA phi zL l0 a * halfVecA phi zR (rev4 l1) ap := by
  rw [← Equiv.sum_comp split29.symm]
  simp only [Fintype.sum_prod_type, openRealAInt_split29, evalSymMPSInt_split]
  -- Move `∑ l0, ∑ l1` to front, then `∑ s1`, then `∑ a, ∑ ap`
  have hterm (xL xR : Fin 14 → Bool) (s1 : Bool) :
      (∑ l0 : Fin 4, ∑ l1 : Fin 4, mpoPrefix 14 l0 (extBits zL) (extBits xL) *
        mpoW l0 l1 zC s1 * mpoPrefix 14 (rev4 l1) (extBits zR) (extBits xR)) *
      (∑ a : Fin 4, ∑ ap : Fin 4, leftVec phi xL a * phi.center s1 a ap * leftVec phi xR ap) =
      ∑ l0 : Fin 4, ∑ l1 : Fin 4, ∑ a : Fin 4, ∑ ap : Fin 4,
        (mpoW l0 l1 zC s1 * phi.center s1 a ap) *
        (leftVec phi xL a * mpoPrefix 14 l0 (extBits zL) (extBits xL)) *
        (leftVec phi xR ap * mpoPrefix 14 (rev4 l1) (extBits zR) (extBits xR)) := by
    rw [Finset.sum_mul]
    refine Finset.sum_congr rfl fun l0 _ => ?_
    rw [Finset.sum_mul]
    refine Finset.sum_congr rfl fun l1 _ => ?_
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun a _ => ?_
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun ap _ => by ring
  simp_rw [hterm]
  -- Swap `xL, s1, xR` past `l0, l1, a, ap`
  rw [Finset.sum_comm] -- s1, xL, xR, l0, l1, a, ap
  conv_lhs =>
    arg 2; ext s1
    rw [Finset.sum_comm] -- xR, xL, l0, l1, a, ap
    arg 2; ext xR
    rw [Finset.sum_comm] -- l0, xL, l1, a, ap
    arg 2; ext l0
    rw [Finset.sum_comm] -- l1, xL, a, ap
    arg 2; ext l1
    rw [Finset.sum_comm] -- a, xL, ap
    arg 2; ext a
    rw [Finset.sum_comm] -- ap, xL
  conv_lhs =>
    arg 2; ext s1
    rw [Finset.sum_comm] -- l0, xR, l1, a, ap, xL
    arg 2; ext l0
    rw [Finset.sum_comm] -- l1, xR, a, ap, xL
    arg 2; ext l1
    rw [Finset.sum_comm] -- a, xR, ap, xL
    arg 2; ext a
    rw [Finset.sum_comm] -- ap, xR, xL
  rw [Finset.sum_comm] -- l0, s1, l1, a, ap, xR, xL
  conv_lhs =>
    arg 2; ext l0
    rw [Finset.sum_comm] -- l1, s1, a, ap, xR, xL
  refine Finset.sum_congr rfl fun l0 _ => Finset.sum_congr rfl fun l1 _ =>
    Finset.sum_congr rfl fun s1 _ => Finset.sum_congr rfl fun a _ =>
    Finset.sum_congr rfl fun ap _ => ?_
  unfold halfVecA
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun xR _ => ?_
  rw [Finset.mul_sum, Finset.sum_mul]

theorem pull_sum_2 {α₁ α₂ β : Type} [Fintype α₁] [Fintype α₂] [Fintype β]
    (f : α₁ → α₂ → β → ℤ) :
    (∑ a, ∑ b, ∑ z, f a b z) = ∑ z, ∑ a, ∑ b, f a b z := by
  conv_lhs => arg 2; ext a; rw [Finset.sum_comm]
  rw [Finset.sum_comm]

theorem pull_sum_4 {α₁ α₂ α₃ α₄ β : Type}
    [Fintype α₁] [Fintype α₂] [Fintype α₃] [Fintype α₄] [Fintype β]
    (f : α₁ → α₂ → α₃ → α₄ → β → ℤ) :
    (∑ a, ∑ b, ∑ c, ∑ d, ∑ z, f a b c d z) = ∑ z, ∑ a, ∑ b, ∑ c, ∑ d, f a b c d z := by
  conv_lhs => arg 2; ext a; arg 2; ext b; rw [pull_sum_2]
  rw [pull_sum_2]

theorem pull_sum_5 {α₁ α₂ α₃ α₄ α₅ β : Type}
    [Fintype α₁] [Fintype α₂] [Fintype α₃] [Fintype α₄] [Fintype α₅] [Fintype β]
    (f : α₁ → α₂ → α₃ → α₄ → α₅ → β → ℤ) :
    (∑ a, ∑ b, ∑ c, ∑ d, ∑ e, ∑ z, f a b c d e z) = ∑ z, ∑ a, ∑ b, ∑ c, ∑ d, ∑ e, f a b c d e z := by
  conv_lhs => arg 2; ext a; rw [pull_sum_4]
  rw [Finset.sum_comm]

theorem prod_sum5 {α₁ α₂ α₃ α₄ α₅ β₁ β₂ β₃ β₄ β₅ : Type}
    [Fintype α₁] [Fintype α₂] [Fintype α₃] [Fintype α₄] [Fintype α₅]
    [Fintype β₁] [Fintype β₂] [Fintype β₃] [Fintype β₄] [Fintype β₅]
    (F : α₁ → α₂ → α₃ → α₄ → α₅ → ℤ) (G : β₁ → β₂ → β₃ → β₄ → β₅ → ℤ) :
    (∑ a1, ∑ a2, ∑ a3, ∑ a4, ∑ a5, F a1 a2 a3 a4 a5) *
    (∑ b1, ∑ b2, ∑ b3, ∑ b4, ∑ b5, G b1 b2 b3 b4 b5) =
    ∑ a1, ∑ b1, ∑ a2, ∑ b2, ∑ a3, ∑ b3, ∑ a4, ∑ b4, ∑ a5, ∑ b5,
      F a1 a2 a3 a4 a5 * G b1 b2 b3 b4 b5 := by
  rw [Finset.sum_mul]
  refine Finset.sum_congr rfl fun a1 _ => ?_
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun b1 _ => ?_
  rw [Finset.sum_mul]
  refine Finset.sum_congr rfl fun a2 _ => ?_
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun b2 _ => ?_
  rw [Finset.sum_mul]
  refine Finset.sum_congr rfl fun a3 _ => ?_
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun b3 _ => ?_
  rw [Finset.sum_mul]
  refine Finset.sum_congr rfl fun a4 _ => ?_
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun b4 _ => ?_
  rw [Finset.sum_mul]
  refine Finset.sum_congr rfl fun a5 _ => ?_
  rw [Finset.mul_sum]

theorem exactEvalPair_Gpp (phi psi : SymMPS) :
    (exactEvalPair phi psi).1 =
      ∑ x : Fin 29 → Bool, evalSymMPSInt phi x * evalSymMPSInt psi x := by
  unfold exactEvalPair exactEvalFromEnv centerTrace
  dsimp only
  symm
  rw [← Equiv.sum_comp split29.symm]
  simp only [Fintype.sum_prod_type, evalSymMPSInt_split]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun s _ => ?_
  have hinner (xL xR : Fin 14 → Bool) :
      (∑ a : Fin 4, ∑ ap : Fin 4, leftVec phi xL a * phi.center s a ap * leftVec phi xR ap) *
      (∑ b : Fin 4, ∑ bp : Fin 4, leftVec psi xL b * psi.center s b bp * leftVec psi xR bp) =
      ∑ a : Fin 4, ∑ b : Fin 4, ∑ ap : Fin 4, ∑ bp : Fin 4,
        (leftVec phi xL a * leftVec psi xL b) * phi.center s a ap * psi.center s b bp *
        (leftVec phi xR ap * leftVec psi xR bp) := by
    rw [Finset.sum_mul]
    refine Finset.sum_congr rfl fun a _ => ?_
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun b _ => ?_
    rw [Finset.sum_mul]
    refine Finset.sum_congr rfl fun ap _ => ?_
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun bp _ => by ring
  simp_rw [hinner]
  conv_lhs => arg 2; ext xL; rw [← pull_sum_4]
  rw [← pull_sum_4]
  refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun b _ =>
    Finset.sum_congr rfl fun ap _ => Finset.sum_congr rfl fun bp _ => ?_
  rw [exactEnv14_00_eq, exactEnv14_00_eq]
  simp only [← Finset.sum_mul, ← Finset.mul_sum]

theorem exactEvalPair_GpA (phi psi : SymMPS) :
    (exactEvalPair phi psi).2.1 =
      ∑ x : Fin 29 → Bool, ∑ y : Fin 29 → Bool,
        evalSymMPSInt phi x * openRealAInt 29 x y * evalSymMPSInt psi y := by
  unfold exactEvalPair exactEvalFromEnv centerTrace
  dsimp only
  symm
  have hrw : (∑ x : Fin 29 → Bool, ∑ y : Fin 29 → Bool,
        evalSymMPSInt phi x * openRealAInt 29 x y * evalSymMPSInt psi y) =
      ∑ x : Fin 29 → Bool, evalSymMPSInt phi x *
        ∑ y : Fin 29 → Bool, openRealAInt 29 x y * evalSymMPSInt psi y := by
    refine Finset.sum_congr rfl fun x _ => ?_
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun y _ => by ring
  rw [hrw, ← Equiv.sum_comp split29.symm]
  simp only [Fintype.sum_prod_type, evalSymMPSInt_split, sum_A_mul_symMPS]
  have hinner (zL zR : Fin 14 → Bool) (s1 : Bool) :
      (∑ a : Fin 4, ∑ ap : Fin 4, leftVec phi zL a * phi.center s1 a ap * leftVec phi zR ap) *
      (∑ r0 : Fin 4, ∑ r1 : Fin 4, ∑ s2 : Bool, ∑ b : Fin 4, ∑ bp : Fin 4,
        mpoW r0 r1 s1 s2 * psi.center s2 b bp * halfVecA psi zL r0 b * halfVecA psi zR (rev4 r1) bp) =
      ∑ r0 : Fin 4, ∑ r1 : Fin 4, ∑ s2 : Bool, ∑ a : Fin 4, ∑ b : Fin 4, ∑ ap : Fin 4, ∑ bp : Fin 4,
        mpoW r0 r1 s1 s2 * ((leftVec phi zL a * halfVecA psi zL r0 b) *
          phi.center s1 a ap * psi.center s2 b bp * (leftVec phi zR ap * halfVecA psi zR (rev4 r1) bp)) := by
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun r0 _ => ?_
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun r1 _ => ?_
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun s2 _ => ?_
    rw [Finset.sum_mul]
    refine Finset.sum_congr rfl fun a _ => ?_
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun b _ => ?_
    rw [Finset.sum_mul]
    refine Finset.sum_congr rfl fun ap _ => ?_
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun bp _ => by ring
  rw [Finset.sum_comm] -- s1, zL, zR
  trans (∑ s1 : Bool, ∑ zL : Fin 14 → Bool, ∑ zR : Fin 14 → Bool,
      ∑ r0 : Fin 4, ∑ r1 : Fin 4, ∑ s2 : Bool, ∑ a : Fin 4, ∑ b : Fin 4, ∑ ap : Fin 4, ∑ bp : Fin 4,
        mpoW r0 r1 s1 s2 * ((leftVec phi zL a * halfVecA psi zL r0 b) *
          phi.center s1 a ap * psi.center s2 b bp * (leftVec phi zR ap * halfVecA psi zR (rev4 r1) bp)))
  · exact Finset.sum_congr rfl fun s1 _ => Finset.sum_congr rfl fun zL _ =>
      Finset.sum_congr rfl fun zR _ => hinner zL zR s1
  -- Move `zR` and `zL` inside `r0, r1, s2, a, b, ap, bp`
  conv_lhs =>
    arg 2; ext s1
    arg 2; ext zL
    rw [← pull_sum_2]
    arg 2; ext r0; arg 2; ext r1
    rw [← pull_sum_5]
  conv_lhs =>
    arg 2; ext s1
    rw [← pull_sum_2]
    arg 2; ext r0; arg 2; ext r1
    rw [← pull_sum_5]
  -- Now move `r0, r1` outside `s1`
  rw [← pull_sum_2]
  refine Finset.sum_congr rfl fun r0 _ => Finset.sum_congr rfl fun r1 _ =>
    Finset.sum_congr rfl fun s1 _ => Finset.sum_congr rfl fun s2 _ => ?_
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun a _ => ?_
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun b _ => ?_
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun ap _ => ?_
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun bp _ => ?_
  rw [exactEnv14_0r_eq_halfVecA, exactEnv14_0r_eq_halfVecA]
  conv_lhs => arg 2; ext zL; rw [← Finset.mul_sum, ← Finset.mul_sum]
  rw [← Finset.mul_sum, ← Finset.sum_mul, ← Finset.sum_mul, ← Finset.sum_mul]

theorem exactEvalPair_GAA (phi psi : SymMPS) :
    (exactEvalPair phi psi).2.2 =
      ∑ z : Fin 29 → Bool,
        (∑ x : Fin 29 → Bool, openRealAInt 29 z x * evalSymMPSInt phi x) *
        (∑ y : Fin 29 → Bool, openRealAInt 29 z y * evalSymMPSInt psi y) := by
  unfold exactEvalPair exactEvalFromEnv centerTrace
  dsimp only
  symm
  rw [← Equiv.sum_comp split29.symm]
  rw [Fintype.sum_prod_type]
  conv_lhs =>
    arg 2; ext zL
    rw [Fintype.sum_prod_type]
    arg 2; ext zC; arg 2; ext zR
    rw [sum_A_mul_symMPS, sum_A_mul_symMPS, prod_sum5]
  -- Pull `zR`, `zC`, `zL` inside the 10 sums `(l0, r0, l1, r1, s1, s2, a, b, ap, bp)`
  conv_lhs =>
    arg 2; ext zL; arg 2; ext zC
    rw [← pull_sum_5]
    arg 2; ext l0; arg 2; ext r0; arg 2; ext l1; arg 2; ext r1; arg 2; ext s1
    rw [← pull_sum_5]
  conv_lhs =>
    arg 2; ext zL
    rw [← pull_sum_5]
    arg 2; ext l0; arg 2; ext r0; arg 2; ext l1; arg 2; ext r1; arg 2; ext s1
    rw [← pull_sum_5]
  rw [← pull_sum_5]
  conv_lhs =>
    arg 2; ext l0; arg 2; ext r0; arg 2; ext l1; arg 2; ext r1; arg 2; ext s1
    rw [← pull_sum_5]
  refine Finset.sum_congr rfl fun l0 _ => Finset.sum_congr rfl fun r0 _ =>
    Finset.sum_congr rfl fun l1 _ => Finset.sum_congr rfl fun r1 _ =>
    Finset.sum_congr rfl fun s1 _ => Finset.sum_congr rfl fun s2 _ => ?_
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun a _ => ?_
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun b _ => ?_
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun ap _ => ?_
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun bp _ => ?_
  rw [mpoW2_eq_sum, exactEnv14_eq_halfVecA, exactEnv14_eq_halfVecA]
  have hbody (zL : Fin 14 → Bool) (zC : Bool) (zR : Fin 14 → Bool) :
      mpoW l0 l1 zC s1 * phi.center s1 a ap * halfVecA phi zL l0 a * halfVecA phi zR (rev4 l1) ap *
        (mpoW r0 r1 zC s2 * psi.center s2 b bp * halfVecA psi zL r0 b * halfVecA psi zR (rev4 r1) bp) =
      (halfVecA phi zL l0 a * halfVecA psi zL r0 b) *
        (mpoW l0 l1 zC s1 * mpoW r0 r1 zC s2) *
        (phi.center s1 a ap * psi.center s2 b bp) *
        (halfVecA phi zR (rev4 l1) ap * halfVecA psi zR (rev4 r1) bp) := by ring
  trans (∑ zL : Fin 14 → Bool, ∑ zC : Bool, ∑ zR : Fin 14 → Bool,
      (halfVecA phi zL l0 a * halfVecA psi zL r0 b) *
        (mpoW l0 l1 zC s1 * mpoW r0 r1 zC s2) *
        (phi.center s1 a ap * psi.center s2 b bp) *
        (halfVecA phi zR (rev4 l1) ap * halfVecA psi zR (rev4 r1) bp))
  · exact Finset.sum_congr rfl fun zL _ => Finset.sum_congr rfl fun zC _ =>
      Finset.sum_congr rfl fun zR _ => hbody zL zC zR
  conv_lhs =>
    arg 2; ext zL; arg 2; ext zC
    rw [← Finset.mul_sum]
  conv_lhs =>
    arg 2; ext zL
    rw [← Finset.sum_mul, ← Finset.sum_mul, ← Finset.mul_sum]
  rw [← Finset.sum_mul, ← Finset.sum_mul, ← Finset.sum_mul]
  ring

end PXPMPO

end
end Part4aMPO


section Part4bSIMD
namespace PXPMPO

/-!
## Part 4b: Linearity-Compressed, 6-Tier Adaptive-`W`, State-Batched Pure-`Nat` SIMD Engine
-/

structure SMat where
  p : ℕ
  n : ℕ

structure SiteRaw where
  p0 : ℕ
  n0 : ℕ
  p1 : ℕ
  n1 : ℕ

structure RawMPS where
  s0 : SiteRaw
  s1 : SiteRaw
  s2 : SiteRaw
  s3 : SiteRaw
  s4 : SiteRaw
  s5 : SiteRaw
  s6 : SiteRaw
  s7 : SiteRaw
  s8 : SiteRaw
  s9 : SiteRaw
  s10 : SiteRaw
  s11 : SiteRaw
  s12 : SiteRaw
  s13 : SiteRaw
  c0p : ℕ
  c0n : ℕ
  c1p : ℕ
  c1n : ℕ

def lane16 (x idx : ℕ) : ℕ := Nat.land (Nat.shiftRight x (16 * idx)) 65535

def decodeMat (p n : ℕ) (a b : Fin 4) : ℤ :=
  (lane16 p (a.val * 4 + b.val) : ℤ) - (lane16 n (a.val * 4 + b.val) : ℤ)

def RawMPS.getSite (r : RawMPS) (k : Fin 14) : SiteRaw :=
  match k.val with
  | 0 => r.s0  | 1 => r.s1  | 2 => r.s2  | 3 => r.s3  | 4 => r.s4  | 5 => r.s5  | 6 => r.s6
  | 7 => r.s7  | 8 => r.s8  | 9 => r.s9  | 10 => r.s10 | 11 => r.s11 | 12 => r.s12 | _ => r.s13

def RawMPS.toSymMPS (r : RawMPS) : SymMPS where
  left k s :=
    let sr := r.getSite k
    if s then decodeMat sr.p1 sr.n1 else decodeMat sr.p0 sr.n0
  center s :=
    if s then decodeMat r.c1p r.c1n else decodeMat r.c0p r.c0n

def matBoundCheck (p n : ℕ) : Bool :=
  Nat.ble (Nat.add (lane16 p 0) (lane16 n 0)) 32768 &&
  Nat.ble (Nat.add (lane16 p 1) (lane16 n 1)) 32768 &&
  Nat.ble (Nat.add (lane16 p 2) (lane16 n 2)) 32768 &&
  Nat.ble (Nat.add (lane16 p 3) (lane16 n 3)) 32768 &&
  Nat.ble (Nat.add (lane16 p 4) (lane16 n 4)) 32768 &&
  Nat.ble (Nat.add (lane16 p 5) (lane16 n 5)) 32768 &&
  Nat.ble (Nat.add (lane16 p 6) (lane16 n 6)) 32768 &&
  Nat.ble (Nat.add (lane16 p 7) (lane16 n 7)) 32768 &&
  Nat.ble (Nat.add (lane16 p 8) (lane16 n 8)) 32768 &&
  Nat.ble (Nat.add (lane16 p 9) (lane16 n 9)) 32768 &&
  Nat.ble (Nat.add (lane16 p 10) (lane16 n 10)) 32768 &&
  Nat.ble (Nat.add (lane16 p 11) (lane16 n 11)) 32768 &&
  Nat.ble (Nat.add (lane16 p 12) (lane16 n 12)) 32768 &&
  Nat.ble (Nat.add (lane16 p 13) (lane16 n 13)) 32768 &&
  Nat.ble (Nat.add (lane16 p 14) (lane16 n 14)) 32768 &&
  Nat.ble (Nat.add (lane16 p 15) (lane16 n 15)) 32768

def siteBoundCheck (sr : SiteRaw) : Bool :=
  matBoundCheck sr.p0 sr.n0 && matBoundCheck sr.p1 sr.n1

def rawMPSBoundCheck (r : RawMPS) : Bool :=
  siteBoundCheck r.s0 && siteBoundCheck r.s1 && siteBoundCheck r.s2 && siteBoundCheck r.s3 &&
  siteBoundCheck r.s4 && siteBoundCheck r.s5 && siteBoundCheck r.s6 && siteBoundCheck r.s7 &&
  siteBoundCheck r.s8 && siteBoundCheck r.s9 && siteBoundCheck r.s10 && siteBoundCheck r.s11 &&
  siteBoundCheck r.s12 && siteBoundCheck r.s13 &&
  matBoundCheck r.c0p r.c0n && matBoundCheck r.c1p r.c1n

def RawMatBounded (p n : ℕ) : Prop :=
  ∀ i < 16, lane16 p i + lane16 n i ≤ 32768

def RawMPSBounded (r : RawMPS) : Prop :=
  (∀ k : Fin 14, RawMatBounded (r.getSite k).p0 (r.getSite k).n0 ∧
                 RawMatBounded (r.getSite k).p1 (r.getSite k).n1) ∧
  RawMatBounded r.c0p r.c0n ∧ RawMatBounded r.c1p r.c1n

def packBPosW (W x : ℕ) : ℕ :=
  let g (r c : ℕ) := lane16 x (4 * r + c)
  Nat.lor (Nat.lor (Nat.lor
    (Nat.lor (Nat.lor (Nat.lor
      (g 3 0) (Nat.shiftLeft (g 2 0) W))
      (Nat.shiftLeft (g 1 0) (2 * W))) (Nat.shiftLeft (g 0 0) (3 * W)))
    (Nat.lor (Nat.lor (Nat.lor
      (Nat.shiftLeft (g 3 1) (16 * W)) (Nat.shiftLeft (g 2 1) (17 * W)))
      (Nat.shiftLeft (g 1 1) (18 * W))) (Nat.shiftLeft (g 0 1) (19 * W))))
    (Nat.lor (Nat.lor (Nat.lor
      (Nat.shiftLeft (g 3 2) (32 * W)) (Nat.shiftLeft (g 2 2) (33 * W)))
      (Nat.shiftLeft (g 1 2) (34 * W))) (Nat.shiftLeft (g 0 2) (35 * W))))
    (Nat.lor (Nat.lor (Nat.lor
      (Nat.shiftLeft (g 3 3) (48 * W)) (Nat.shiftLeft (g 2 3) (49 * W)))
      (Nat.shiftLeft (g 1 3) (50 * W))) (Nat.shiftLeft (g 0 3) (51 * W)))

def packAPosW (W x : ℕ) : ℕ :=
  let g (r c : ℕ) := lane16 x (4 * r + c)
  Nat.lor (Nat.lor (Nat.lor
    (Nat.lor (Nat.lor (Nat.lor
      (g 3 0) (Nat.shiftLeft (g 3 1) W))
      (Nat.shiftLeft (g 3 2) (2 * W))) (Nat.shiftLeft (g 3 3) (3 * W)))
    (Nat.lor (Nat.lor (Nat.lor
      (Nat.shiftLeft (g 2 0) (4 * W)) (Nat.shiftLeft (g 2 1) (5 * W)))
      (Nat.shiftLeft (g 2 2) (6 * W))) (Nat.shiftLeft (g 2 3) (7 * W))))
    (Nat.lor (Nat.lor (Nat.lor
      (Nat.shiftLeft (g 1 0) (8 * W)) (Nat.shiftLeft (g 1 1) (9 * W)))
      (Nat.shiftLeft (g 1 2) (10 * W))) (Nat.shiftLeft (g 1 3) (11 * W))))
    (Nat.lor (Nat.lor (Nat.lor
      (Nat.shiftLeft (g 0 0) (12 * W)) (Nat.shiftLeft (g 0 1) (13 * W)))
      (Nat.shiftLeft (g 0 2) (14 * W))) (Nat.shiftLeft (g 0 3) (15 * W)))

def packBW (W p n : ℕ) : SMat := ⟨packBPosW W p, packBPosW W n⟩
def packAW (W p n : ℕ) : SMat := ⟨packAPosW W p, packAPosW W n⟩

def smZero : SMat := ⟨0, 0⟩
def smOne : SMat := ⟨1, 0⟩
def smAdd (x y : SMat) : SMat := ⟨Nat.add x.p y.p, Nat.add x.n y.n⟩
def smNeg (x : SMat) : SMat := ⟨x.n, x.p⟩
def smScale (c : ℕ) (x : SMat) : SMat := ⟨Nat.mul c x.p, Nat.mul c x.n⟩
def smScaleSigned (c : ℤ) (x : SMat) : SMat :=
  match c with
  | Int.ofNat k => ⟨Nat.mul k x.p, Nat.mul k x.n⟩
  | Int.negSucc k => ⟨Nat.mul (k + 1) x.n, Nat.mul (k + 1) x.p⟩

structure TierCfg where
  W : ℕ
  laneM : ℕ
  rowM : ℕ
  maskT : ℕ

def mkTier (W : ℕ) : TierCfg :=
  let lM := Nat.sub (Nat.shiftLeft 1 W) 1
  let rM := Nat.sub (Nat.shiftLeft 1 (4 * W)) 1
  let mT :=
    Nat.lor (Nat.lor (Nat.lor (Nat.lor
      (Nat.lor (Nat.lor (Nat.lor (Nat.lor
        (Nat.lor (Nat.lor (Nat.lor (Nat.lor
          (Nat.lor (Nat.lor (Nat.lor
            lM (Nat.shiftLeft lM (4 * W)))
            (Nat.shiftLeft lM (8 * W))) (Nat.shiftLeft lM (12 * W)))
          (Nat.shiftLeft lM (16 * W))) (Nat.shiftLeft lM (20 * W)))
          (Nat.shiftLeft lM (24 * W))) (Nat.shiftLeft lM (28 * W)))
        (Nat.shiftLeft lM (32 * W))) (Nat.shiftLeft lM (36 * W)))
        (Nat.shiftLeft lM (40 * W))) (Nat.shiftLeft lM (44 * W)))
      (Nat.shiftLeft lM (48 * W))) (Nat.shiftLeft lM (52 * W)))
      (Nat.shiftLeft lM (56 * W))) (Nat.shiftLeft lM (60 * W))
  ⟨W, lM, rM, mT⟩

def tier1 : TierCfg := mkTier 128
def tier2 : TierCfg := mkTier 256
def tier3 : TierCfg := mkTier 352
def tier4 : TierCfg := mkTier 456
def tier5 : TierCfg := mkTier 528
def tier6 : TierCfg := mkTier 560

def compactUW (cfg : TierCfg) (u : ℕ) : ℕ :=
  let W := cfg.W; let rM := cfg.rowM
  Nat.lor (Nat.lor (Nat.lor
    (Nat.land u rM)
    (Nat.shiftLeft (Nat.land (Nat.shiftRight u (16 * W)) rM) (4 * W)))
    (Nat.shiftLeft (Nat.land (Nat.shiftRight u (32 * W)) rM) (8 * W)))
    (Nat.shiftLeft (Nat.land (Nat.shiftRight u (48 * W)) rM) (12 * W))

def mul1W (cfg : TierCfg) (e b : SMat) : SMat :=
  let pp := Nat.mul e.p b.p
  let nn := Nat.mul e.n b.n
  let mid := Nat.sub (Nat.sub (Nat.mul (Nat.add e.p e.n) (Nat.add b.p b.n)) pp) nn
  ⟨Nat.land (Nat.shiftRight (Nat.add pp nn) (3 * cfg.W)) cfg.maskT,
   Nat.land (Nat.shiftRight mid (3 * cfg.W)) cfg.maskT⟩

def mul2W (cfg : TierCfg) (t a : SMat) : SMat :=
  let pp := Nat.mul t.p a.p
  let nn := Nat.mul t.n a.n
  let mid := Nat.sub (Nat.sub (Nat.mul (Nat.add t.p t.n) (Nat.add a.p a.n)) pp) nn
  ⟨compactUW cfg (Nat.shiftRight (Nat.add pp nn) (12 * cfg.W)),
   compactUW cfg (Nat.shiftRight mid (12 * cfg.W))⟩

def repackNat (W1 lM1 W2 x : ℕ) : ℕ :=
  let g (i : ℕ) := Nat.land (Nat.shiftRight x (i * W1)) lM1
  Nat.lor (Nat.lor (Nat.lor
    (Nat.lor (Nat.lor (Nat.lor (g 0) (Nat.shiftLeft (g 1) W2)) (Nat.shiftLeft (g 2) (2 * W2))) (Nat.shiftLeft (g 3) (3 * W2)))
    (Nat.lor (Nat.lor (Nat.lor (Nat.shiftLeft (g 4) (4 * W2)) (Nat.shiftLeft (g 5) (5 * W2))) (Nat.shiftLeft (g 6) (6 * W2))) (Nat.shiftLeft (g 7) (7 * W2))))
    (Nat.lor (Nat.lor (Nat.lor (Nat.shiftLeft (g 8) (8 * W2)) (Nat.shiftLeft (g 9) (9 * W2))) (Nat.shiftLeft (g 10) (10 * W2))) (Nat.shiftLeft (g 11) (11 * W2))))
    (Nat.lor (Nat.lor (Nat.lor (Nat.shiftLeft (g 12) (12 * W2)) (Nat.shiftLeft (g 13) (13 * W2))) (Nat.shiftLeft (g 14) (14 * W2))) (Nat.shiftLeft (g 15) (15 * W2)))

def repackSMat (c1 c2 : TierCfg) (m : SMat) : SMat :=
  ⟨repackNat c1.W c1.laneM c2.W m.p, repackNat c1.W c1.laneM c2.W m.n⟩

structure Tup7 where
  a0 : SMat
  a1 : SMat
  a2 : SMat
  a3 : SMat
  a4 : SMat
  a5 : SMat
  a6 : SMat

def batchMul1_7 (cfg : TierCfg) (x0 x1 x2 x3 x4 x5 x6 b : SMat) : Tup7 :=
  let W := cfg.W
  let S := 68 * W
  let mT := cfg.maskT
  let ep := Nat.lor (Nat.lor (Nat.lor x0.p (Nat.shiftLeft x1.p S))
            (Nat.lor (Nat.shiftLeft x2.p (2 * S)) (Nat.shiftLeft x3.p (3 * S))))
            (Nat.lor (Nat.shiftLeft x4.p (4 * S))
            (Nat.lor (Nat.shiftLeft x5.p (5 * S)) (Nat.shiftLeft x6.p (6 * S))))
  let en := Nat.lor (Nat.lor (Nat.lor x0.n (Nat.shiftLeft x1.n S))
            (Nat.lor (Nat.shiftLeft x2.n (2 * S)) (Nat.shiftLeft x3.n (3 * S))))
            (Nat.lor (Nat.shiftLeft x4.n (4 * S))
            (Nat.lor (Nat.shiftLeft x5.n (5 * S)) (Nat.shiftLeft x6.n (6 * S))))
  let pp := Nat.mul ep b.p
  let nn := Nat.mul en b.n
  let pos := Nat.add pp nn
  let neg := Nat.sub (Nat.sub (Nat.mul (Nat.add ep en) (Nat.add b.p b.n)) pp) nn
  let sh0 := 3 * W
  let ext (k : ℕ) : SMat :=
    let sh := k * S + sh0
    ⟨Nat.land (Nat.shiftRight pos sh) mT, Nat.land (Nat.shiftRight neg sh) mT⟩
  ⟨ext 0, ext 1, ext 2, ext 3, ext 4, ext 5, ext 6⟩

structure Tup8 where
  a0 : SMat
  a1 : SMat
  a2 : SMat
  a3 : SMat
  a4 : SMat
  a5 : SMat
  a6 : SMat
  a7 : SMat

def batchMul2_8 (cfg : TierCfg) (x0 x1 x2 x3 x4 x5 x6 x7 a : SMat) : Tup8 :=
  let W := cfg.W
  let S := 76 * W
  let tp := Nat.lor (Nat.lor (Nat.lor x0.p (Nat.shiftLeft x1.p S))
            (Nat.lor (Nat.shiftLeft x2.p (2 * S)) (Nat.shiftLeft x3.p (3 * S))))
            (Nat.lor (Nat.lor (Nat.shiftLeft x4.p (4 * S)) (Nat.shiftLeft x5.p (5 * S)))
            (Nat.lor (Nat.shiftLeft x6.p (6 * S)) (Nat.shiftLeft x7.p (7 * S))))
  let tn := Nat.lor (Nat.lor (Nat.lor x0.n (Nat.shiftLeft x1.n S))
            (Nat.lor (Nat.shiftLeft x2.n (2 * S)) (Nat.shiftLeft x3.n (3 * S))))
            (Nat.lor (Nat.lor (Nat.shiftLeft x4.n (4 * S)) (Nat.shiftLeft x5.n (5 * S)))
            (Nat.lor (Nat.shiftLeft x6.n (6 * S)) (Nat.shiftLeft x7.n (7 * S))))
  let pp := Nat.mul tp a.p
  let nn := Nat.mul tn a.n
  let pos := Nat.add pp nn
  let neg := Nat.sub (Nat.sub (Nat.mul (Nat.add tp tn) (Nat.add a.p a.n)) pp) nn
  let sh0 := 12 * W
  let ext (k : ℕ) : SMat :=
    let sh := k * S + sh0
    ⟨compactUW cfg (Nat.shiftRight pos sh), compactUW cfg (Nat.shiftRight neg sh)⟩
  ⟨ext 0, ext 1, ext 2, ext 3, ext 4, ext 5, ext 6, ext 7⟩

structure Env14 where
  e0 : SMat
  e1 : SMat
  e2 : SMat
  e3 : SMat
  e6 : SMat
  e7 : SMat
  e8 : SMat
  e9 : SMat
  e10 : SMat
  e11 : SMat
  e12 : SMat
  e13 : SMat
  e14 : SMat
  e15 : SMat

def Env14.get (e : Env14) (l r : Fin 4) : SMat :=
  match l.val, r.val with
  | 0, 0 => e.e0  | 0, 1 => e.e1  | 0, 2 => e.e2  | 0, 3 => e.e3
  | 1, 0 => e.e1  | 1, 1 => e.e1  | 1, 2 => e.e6  | 1, 3 => e.e7
  | 2, 0 => e.e8  | 2, 1 => e.e9  | 2, 2 => e.e10 | 2, 3 => e.e11
  | _, 0 => e.e12 | _, 1 => e.e13 | _, 2 => e.e14 | _, _ => e.e15

def initEnv14 : Env14 :=
  ⟨smOne, smOne, smZero, smZero, smZero, smZero, smZero, smZero,
   smZero, smZero, smZero, smZero, smZero, smZero⟩

def repackEnv14 (c1 c2 : TierCfg) (e : Env14) : Env14 :=
  let r := repackSMat c1 c2
  ⟨r e.e0, r e.e1, r e.e2, r e.e3, r e.e6, r e.e7, r e.e8, r e.e9,
   r e.e10, r e.e11, r e.e12, r e.e13, r e.e14, r e.e15⟩

def stepEven14 (cfg : TierCfg) (e : Env14) (b0 b1 a0 a1 : SMat) : Env14 :=
  let e23 := smAdd e.e2 e.e3
  let e67 := smAdd e.e6 e.e7
  let e812 := smAdd e.e8 e.e12
  let eSum := smAdd (smAdd (smAdd e.e10 e.e11) e.e14) e.e15
  let e913 := smAdd e.e9 e.e13
  let r0 := batchMul1_7 cfg e.e0 e.e1 e23 e67 e812 e.e13 eSum b0
  let r1 := batchMul1_7 cfg e.e0 e.e1 e.e3 e.e7 e.e12 e913 e.e15 b1
  let m0 := batchMul2_8 cfg r0.a0 r1.a1 r0.a2 r0.a1 r1.a3 r0.a4 r1.a5 r0.a6 a0
  let m1 := batchMul2_8 cfg r1.a0 r0.a1 r1.a2 r1.a1 r0.a3 r1.a4 r0.a5 r1.a6 a1
  ⟨smAdd m0.a0 m1.a0,
   m0.a0,
   smAdd m0.a1 (smNeg m1.a1),
   smAdd m0.a2 m1.a2,
   m0.a1,
   m0.a2,
   smAdd (smNeg m0.a1) m1.a1,
   m1.a1,
   smAdd m0.a3 m1.a3,
   smAdd (smNeg m0.a4) m1.a4,
   smAdd m0.a5 m1.a5,
   m0.a5,
   smAdd m0.a6 (smNeg m1.a6),
   smAdd m0.a7 m1.a7⟩

def stepOdd14 (cfg : TierCfg) (e : Env14) (a0 a1 b0 b1 : SMat) : Env14 :=
  let e23 := smAdd e.e2 e.e3
  let e812 := smAdd e.e8 e.e12
  let e913 := smAdd e.e9 e.e13
  let eSum := smAdd (smAdd (smAdd e.e10 e.e11) e.e14) e.e15
  let e67 := smAdd e.e6 e.e7
  let r0 := batchMul1_7 cfg e.e0 e.e1 e23 e.e7 e812 e913 eSum a0
  let r1 := batchMul1_7 cfg e.e0 e.e1 e.e3 e67 e.e12 e.e13 e.e15 a1
  let m0 := batchMul2_8 cfg r0.a0 r1.a1 r0.a2 r0.a1 r1.a3 r0.a4 r1.a5 r0.a6 b0
  let m1 := batchMul2_8 cfg r1.a0 r0.a1 r1.a2 r1.a1 r0.a3 r1.a4 r0.a5 r1.a6 b1
  ⟨smAdd m0.a0 m1.a0,
   m0.a0,
   smAdd (smNeg m0.a1) m1.a1,
   smAdd m0.a2 m1.a2,
   m1.a1,
   m0.a2,
   smAdd m0.a1 (smNeg m1.a1),
   m0.a1,
   smAdd m0.a3 m1.a3,
   smAdd m0.a4 (smNeg m1.a4),
   smAdd m0.a5 m1.a5,
   m0.a5,
   smAdd (smNeg m0.a6) m1.a6,
   smAdd m0.a7 m1.a7⟩

structure SitePacked where
  a0 : SMat
  a1 : SMat
  b0 : SMat
  b1 : SMat

def packSite (W : ℕ) (sr : SiteRaw) : SitePacked :=
  ⟨packAW W sr.p0 sr.n0, packAW W sr.p1 sr.n1, packBW W sr.p0 sr.n0, packBW W sr.p1 sr.n1⟩

structure PackedSnap where
  k0 : SitePacked
  k1 : SitePacked
  k2 : SitePacked
  k3 : SitePacked
  k4 : SitePacked
  k5 : SitePacked
  k6 : SitePacked
  k7 : SitePacked
  k8 : SitePacked
  k9 : SitePacked
  k10 : SitePacked
  k11 : SitePacked
  k12 : SitePacked
  k13 : SitePacked
  kc : SitePacked

def packSnap (r : RawMPS) : PackedSnap :=
  ⟨packSite 128 r.s0, packSite 128 r.s1, packSite 128 r.s2,
   packSite 256 r.s3, packSite 256 r.s4, packSite 256 r.s5,
   packSite 352 r.s6, packSite 352 r.s7, packSite 352 r.s8,
   packSite 456 r.s9, packSite 456 r.s10, packSite 456 r.s11,
   packSite 528 r.s12, packSite 528 r.s13,
   packSite 560 ⟨r.c0p, r.c0n, r.c1p, r.c1n⟩⟩

def frobSMatT (cfg : TierCfg) (x y : SMat) : SMat :=
  let W := cfg.W; let lM := cfg.laneM
  let go (i : ℕ) (acc : SMat) : SMat :=
    let shx := i * W
    let shy := ((i % 4) * 4 + (i / 4)) * W
    let xp := Nat.land (Nat.shiftRight x.p shx) lM
    let xn := Nat.land (Nat.shiftRight x.n shx) lM
    let yp := Nat.land (Nat.shiftRight y.p shy) lM
    let yn := Nat.land (Nat.shiftRight y.n shy) lM
    let pp := Nat.mul xp yp
    let nn := Nat.mul xn yn
    let pn := Nat.sub (Nat.sub (Nat.mul (Nat.add xp xn) (Nat.add yp yn)) pp) nn
    ⟨Nat.add acc.p (Nat.add pp nn), Nat.add acc.n pn⟩
  go 15 (go 14 (go 13 (go 12 (go 11 (go 10 (go 9 (go 8
    (go 7 (go 6 (go 5 (go 4 (go 3 (go 2 (go 1 (go 0 smZero)))))))))))))))

def fastEvalEnv14 (phi psi : PackedSnap) : Env14 :=
  let e0 := initEnv14
  let e1 := stepEven14 tier1 e0 psi.k0.b0 psi.k0.b1 phi.k0.a0 phi.k0.a1
  let e2 := stepOdd14  tier1 e1 phi.k1.b0 phi.k1.b1 psi.k1.a0 psi.k1.a1
  let e3 := stepEven14 tier1 e2 psi.k2.b0 psi.k2.b1 phi.k2.a0 phi.k2.a1
  let e3' := repackEnv14 tier1 tier2 e3
  let e4 := stepOdd14  tier2 e3' phi.k3.b0 phi.k3.b1 psi.k3.a0 psi.k3.a1
  let e5 := stepEven14 tier2 e4  psi.k4.b0 psi.k4.b1 phi.k4.a0 phi.k4.a1
  let e6 := stepOdd14  tier2 e5  phi.k5.b0 phi.k5.b1 psi.k5.a0 psi.k5.a1
  let e6' := repackEnv14 tier2 tier3 e6
  let e7 := stepEven14 tier3 e6' psi.k6.b0 psi.k6.b1 phi.k6.a0 phi.k6.a1
  let e8 := stepOdd14  tier3 e7  phi.k7.b0 phi.k7.b1 psi.k7.a0 psi.k7.a1
  let e9 := stepEven14 tier3 e8  psi.k8.b0 psi.k8.b1 phi.k8.a0 phi.k8.a1
  let e9' := repackEnv14 tier3 tier4 e9
  let e10 := stepOdd14  tier4 e9' phi.k9.b0  phi.k9.b1  psi.k9.a0  psi.k9.a1
  let e11 := stepEven14 tier4 e10 psi.k10.b0 psi.k10.b1 phi.k10.a0 phi.k10.a1
  let e12 := stepOdd14  tier4 e11 phi.k11.b0 phi.k11.b1 psi.k11.a0 psi.k11.a1
  let e12' := repackEnv14 tier4 tier5 e12
  let e13 := stepEven14 tier5 e12' psi.k12.b0 psi.k12.b1 phi.k12.a0 phi.k12.a1
  let e14 := stepOdd14  tier5 e13  phi.k13.b0 phi.k13.b1 psi.k13.a0 psi.k13.a1
  repackEnv14 tier5 tier6 e14

def fastEvalCenter (e14' e15 : Env14) : SMat × SMat × SMat :=
  let f := frobSMatT tier6
  let gpp := f e15.e0 e14'.e0
  let gpa := smAdd (smAdd (f e15.e0 e14'.e3) (f e15.e1 e14'.e2))
                   (smAdd (f e15.e2 e14'.e1) (f e15.e3 e14'.e0))
  let gaa :=
    smAdd (smAdd (smAdd (f e15.e0 e14'.e15) (f e15.e1 (smAdd (smAdd e14'.e14 e14'.e11) e14'.e10)))
                 (smAdd (f e15.e2 e14'.e13) (f e15.e3 e14'.e12)))
          (smAdd (smAdd (smAdd (f e15.e6 e14'.e9) (f e15.e7 e14'.e8))
                        (smAdd (f e15.e8 e14'.e7) (f e15.e9 e14'.e6)))
                 (smAdd (smAdd (f (smAdd (smAdd e15.e10 e15.e11) e15.e14) e14'.e1) (f e15.e12 e14'.e3))
                        (smAdd (f e15.e13 e14'.e2) (f e15.e15 e14'.e0))))
  (gpp, gpa, gaa)

def fastEvalPairNat (phi psi : PackedSnap) : SMat × SMat × SMat :=
  let e14' := fastEvalEnv14 phi psi
  let e15 := stepEven14 tier6 e14' psi.kc.b0 psi.kc.b1 phi.kc.a0 phi.kc.a1
  fastEvalCenter e14' e15

/-! ### Generic Base-`2^W` Digit Algebra & Batching Correctness -/

def packDigitsW (W K : ℕ) (f : ℕ → ℕ) : ℕ :=
  ∑ i ∈ Finset.range K, f i * (2 ^ W) ^ i

private theorem two_pow_pos (W : ℕ) : 0 < 2 ^ W := pow_pos (by decide) W

private theorem testBit_nat_land (a b k : ℕ) :
    (Nat.land a b).testBit k = (a.testBit k && b.testBit k) := Nat.testBit_and a b k

private theorem testBit_nat_lor (a b k : ℕ) :
    (Nat.lor a b).testBit k = (a.testBit k || b.testBit k) := Nat.testBit_or a b k

private theorem testBit_nat_shiftLeft (a s k : ℕ) :
    (Nat.shiftLeft a s).testBit k = (decide (s ≤ k) && a.testBit (k - s)) := by
  change (a <<< s).testBit k = _; rw [Nat.testBit_shiftLeft]

private theorem testBit_nat_shiftRight (a s k : ℕ) :
    (Nat.shiftRight a s).testBit k = a.testBit (s + k) := by
  change (a >>> s).testBit k = _; rw [Nat.testBit_shiftRight]

private theorem testBit_add_mul_two_pow {a b w : ℕ} (ha : a < 2 ^ w) (k : ℕ) :
    (a + b * 2 ^ w).testBit k = if k < w then a.testBit k else b.testBit (k - w) := by
  rw [show a + b * 2 ^ w = 2 ^ w * b + a by ring, Nat.testBit_two_pow_mul_add _ ha]

private theorem packDigitsW_lt {W K : ℕ} {f : ℕ → ℕ} (hf : ∀ i < K, f i < 2 ^ W) :
    packDigitsW W K f < (2 ^ W) ^ K := by
  induction K with
  | zero => simp [packDigitsW]
  | succ K ih =>
    unfold packDigitsW
    rw [Finset.sum_range_succ]
    have hlt := ih (fun i hi => hf i (by omega))
    have hK := hf K (by omega)
    have hRpos : 0 < (2 ^ W) ^ K := pow_pos (two_pow_pos W) K
    calc
      packDigitsW W K f + f K * (2 ^ W) ^ K
        < (2 ^ W) ^ K + f K * (2 ^ W) ^ K := by omega
      _ = (f K + 1) * (2 ^ W) ^ K := by ring
      _ ≤ 2 ^ W * (2 ^ W) ^ K := Nat.mul_le_mul_right _ (by omega)
      _ = (2 ^ W) ^ (K + 1) := by ring

private theorem packDigitsW_lt_pow {W K : ℕ} {f : ℕ → ℕ} (hf : ∀ i < K, f i < 2 ^ W) :
    packDigitsW W K f < 2 ^ (K * W) := by
  have := packDigitsW_lt hf
  rwa [← pow_mul, mul_comm] at this

private theorem testBit_packDigitsW {W K : ℕ} (hW : 0 < W) {f : ℕ → ℕ}
    (hf : ∀ i < K, f i < 2 ^ W) (k : ℕ) :
    (packDigitsW W K f).testBit k =
      if k / W < K then (f (k / W)).testBit (k % W) else false := by
  induction K with
  | zero => simp [packDigitsW]
  | succ K ih =>
    have hlt : packDigitsW W K f < 2 ^ (K * W) := packDigitsW_lt_pow (fun i hi => hf i (by omega))
    have hstep : packDigitsW W (K + 1) f = packDigitsW W K f + f K * 2 ^ (K * W) := by
      unfold packDigitsW; rw [Finset.sum_range_succ, ← pow_mul, mul_comm K W]
    rw [hstep, testBit_add_mul_two_pow hlt]
    by_cases hltW : k < K * W
    · have hq : k / W < K := Nat.div_lt_of_lt_mul (by linarith)
      rw [ite_eq_left hltW, ih (fun i hi => hf i (by omega)), ite_eq_left hq, ite_eq_left (by omega : k / W < K + 1)]
    · rw [ite_eq_right hltW]
      by_cases hq : k / W < K + 1
      · have hqeq : k / W = K := by
          have hge : K ≤ k / W := by
            have := Nat.div_le_div_right (show K * W ≤ k by omega) (c := W)
            rwa [Nat.mul_div_cancel K hW] at this
          omega
        have hrem : k - K * W = k % W := by
          have hdm := Nat.div_add_mod k W
          rw [hqeq, mul_comm] at hdm; omega
        rw [ite_eq_left hq, hqeq, hrem]
      · rw [ite_eq_right hq]
        have hge : W ≤ k - K * W := by
          have hdiv : K + 1 ≤ k / W := by omega
          have h1 : (K + 1) * W ≤ (k / W) * W := Nat.mul_le_mul_right W hdiv
          have h2 : (k / W) * W ≤ k := Nat.div_mul_le_self k W
          have h3 : (K + 1) * W = K * W + W := by ring
          omega
        exact Nat.testBit_eq_false_of_lt (lt_of_lt_of_le (hf K (by omega))
          (Nat.pow_le_pow_right (by decide) hge))

private theorem packDigitsW_congr {W K : ℕ} {f g : ℕ → ℕ} (h : ∀ i < K, f i = g i) :
    packDigitsW W K f = packDigitsW W K g :=
  Finset.sum_congr rfl fun i hi => by rw [h i (Finset.mem_range.mp hi)]

private theorem packDigitsW_add (W K : ℕ) (f g : ℕ → ℕ) :
    packDigitsW W K f + packDigitsW W K g = packDigitsW W K (fun i => f i + g i) := by
  unfold packDigitsW; rw [← Finset.sum_add_distrib]
  exact Finset.sum_congr rfl fun i _ => by ring

private theorem packDigitsW_mul (W K1 K2 : ℕ) (f g : ℕ → ℕ) :
    packDigitsW W K1 f * packDigitsW W K2 g =
      packDigitsW W (K1 + K2) (fun s =>
        ∑ i ∈ Finset.range K1, if i ≤ s ∧ s - i < K2 then f i * g (s - i) else 0) := by
  unfold packDigitsW
  rw [Finset.sum_mul]
  have h1 : ∑ i ∈ Finset.range K1, f i * (2 ^ W) ^ i * ∑ j ∈ Finset.range K2, g j * (2 ^ W) ^ j =
      ∑ i ∈ Finset.range K1, ∑ j ∈ Finset.range K2, (f i * g j) * (2 ^ W) ^ (i + j) := by
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [Finset.mul_sum]
    exact Finset.sum_congr rfl fun j _ => by rw [pow_add]; ring
  rw [h1]
  have h2 : ∑ s ∈ Finset.range (K1 + K2),
        (∑ i ∈ Finset.range K1, if i ≤ s ∧ s - i < K2 then f i * g (s - i) else 0) * (2 ^ W) ^ s =
      ∑ i ∈ Finset.range K1, ∑ s ∈ Finset.range (K1 + K2),
        (if i ≤ s ∧ s - i < K2 then f i * g (s - i) * (2 ^ W) ^ s else 0) := by
    simp_rw [Finset.sum_mul]; rw [Finset.sum_comm]
    exact Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun s _ => by split_ifs <;> ring
  rw [h2]
  refine Finset.sum_congr rfl fun i hi => ?_
  have hi' : i < K1 := Finset.mem_range.mp hi
  rw [← Finset.sum_filter]; symm
  refine Finset.sum_nbij' (fun s => s - i) (fun j => i + j) ?_ ?_ ?_ ?_ ?_
  · intro s hs; simp only [Finset.mem_filter, Finset.mem_range] at hs ⊢; exact hs.2.2
  · intro j hj; simp only [Finset.mem_filter, Finset.mem_range] at hj ⊢; omega
  · intro s hs; simp only [Finset.mem_filter, Finset.mem_range] at hs; omega
  · intro j _; omega
  · intro s hs; simp only [Finset.mem_filter, Finset.mem_range] at hs; rw [show i + (s - i) = s by omega]

private theorem packDigitsW_shiftRight {W K m : ℕ} (hW : 0 < W) {f : ℕ → ℕ}
    (hf : ∀ i < K, f i < 2 ^ W) :
    Nat.shiftRight (packDigitsW W K f) (m * W) = packDigitsW W (K - m) (fun i => f (i + m)) := by
  apply Nat.eq_of_testBit_eq; intro k
  have hf' : ∀ i < K - m, f (i + m) < 2 ^ W := fun i hi => hf (i + m) (by omega)
  rw [testBit_nat_shiftRight, testBit_packDigitsW hW hf, testBit_packDigitsW hW hf']
  have hdiv : (m * W + k) / W = m + k / W := by rw [mul_comm, Nat.mul_add_div hW]
  have hmod : (m * W + k) % W = k % W := by rw [mul_comm, Nat.mul_add_mod]
  rw [hdiv, hmod]
  by_cases hlt : k / W < K - m
  · have hq0 := Nat.zero_le (k / W)
    rw [ite_eq_left hlt, ite_eq_left (by omega : m + k / W < K), add_comm]
  · have hq0 := Nat.zero_le (k / W)
    rw [ite_eq_right hlt, ite_eq_right (by omega : ¬(m + k / W < K))]

private theorem packDigitsW_digit {W K j : ℕ} (hW : 0 < W) {f : ℕ → ℕ}
    (hf : ∀ i < K, f i < 2 ^ W) (hj : j < K) :
    Nat.land (Nat.shiftRight (packDigitsW W K f) (j * W)) (2 ^ W - 1) = f j := by
  apply Nat.eq_of_testBit_eq; intro k
  rw [testBit_nat_land, Nat.testBit_two_pow_sub_one, testBit_nat_shiftRight, testBit_packDigitsW hW hf]
  by_cases hk : k < W
  · have hdiv : (j * W + k) / W = j := by
      rw [mul_comm, Nat.mul_add_div hW, Nat.div_eq_of_lt hk, add_zero]
    have hmod : (j * W + k) % W = k := by
      rw [mul_comm, Nat.mul_add_mod, Nat.mod_eq_of_lt hk]
    rw [hdiv, hmod, ite_eq_left hj, decide_eq_true hk, Bool.and_true]
  · rw [decide_eq_false hk, Bool.and_false]
    exact (Nat.testBit_eq_false_of_lt (lt_of_lt_of_le (hf j hj)
      (Nat.pow_le_pow_right (by decide) (by omega)))).symm

-- Key slot helper: `(decide (c * W ≤ k) && a.testBit (k - c * W))`
private theorem testBit_slot {W : ℕ} (hW : 0 < W) {a : ℕ} (ha : a < 2 ^ W) (c k : ℕ) :
    (Nat.shiftLeft a (c * W)).testBit k = if k / W = c then a.testBit (k % W) else false := by
  rw [testBit_nat_shiftLeft]
  by_cases h : k / W = c
  · rw [ite_eq_left h]
    have hdm := Nat.div_add_mod k W
    have hge : c * W ≤ k := by rw [← h, mul_comm]; omega
    have hrem : k - c * W = k % W := by rw [← h, mul_comm]; omega
    rw [decide_eq_true hge, Bool.true_and, hrem]
  · rw [ite_eq_right h]
    by_cases hge : c * W ≤ k
    · rw [decide_eq_true hge, Bool.true_and]
      have hdiv_ge : c ≤ k / W := by
        have := Nat.div_le_div_right hge (c := W); rwa [Nat.mul_div_cancel c hW] at this
      have hdiv_gt : c + 1 ≤ k / W := by omega
      have h1 : (c + 1) * W ≤ k := (Nat.mul_le_mul_right W hdiv_gt).trans (Nat.div_mul_le_self k W)
      have h2 : (c + 1) * W = c * W + W := by ring
      have hgt : W ≤ k - c * W := by omega
      exact Nat.testBit_eq_false_of_lt (lt_of_lt_of_le ha (Nat.pow_le_pow_right (by decide) hgt))
    · rw [decide_eq_false hge, Bool.false_and]

private theorem testBit_lor_slots {S : ℕ} (hS : 0 < S) {f : ℕ → ℕ} {N : ℕ}
    (hf : ∀ j < N, f j < 2 ^ S) (k : ℕ) :
    (∑ j ∈ Finset.range N, f j * 2 ^ (j * S)).testBit k =
      if k / S < N then (f (k / S)).testBit (k % S) else false := by
  have heq : ∑ j ∈ Finset.range N, f j * 2 ^ (j * S) = packDigitsW S N f := by
    unfold packDigitsW
    exact Finset.sum_congr rfl fun j _ => by rw [← pow_mul, mul_comm j S]
  rw [heq, testBit_packDigitsW hS hf]

-- Or-tree of `N` non-overlapping `S`-bit blocks equals their sum!
private theorem lor_shift_eq_add {S a b : ℕ} (ha : a < 2 ^ S) :
    Nat.lor a (Nat.shiftLeft b S) = a + b * 2 ^ S := by
  apply Nat.eq_of_testBit_eq; intro k
  rw [testBit_nat_lor, testBit_nat_shiftLeft, testBit_add_mul_two_pow ha]
  by_cases hk : k < S
  · rw [ite_eq_left hk, decide_eq_false (by omega), Bool.false_and, Bool.or_false]
  · rw [ite_eq_right hk, decide_eq_true (by omega), Bool.true_and,
      Nat.testBit_eq_false_of_lt (lt_of_lt_of_le ha (Nat.pow_le_pow_right (by decide) (by omega))),
      Bool.false_or]

private theorem lor_disjoint_blocks {S : ℕ} (hS : 0 < S) {x0 x1 x2 x3 x4 x5 x6 : ℕ}
    (h0 : x0 < 2 ^ S) (h1 : x1 < 2 ^ S) (h2 : x2 < 2 ^ S) (h3 : x3 < 2 ^ S)
    (h4 : x4 < 2 ^ S) (h5 : x5 < 2 ^ S) (h6 : x6 < 2 ^ S) :
    Nat.lor (Nat.lor (Nat.lor x0 (Nat.shiftLeft x1 S))
            (Nat.lor (Nat.shiftLeft x2 (2 * S)) (Nat.shiftLeft x3 (3 * S))))
            (Nat.lor (Nat.shiftLeft x4 (4 * S))
            (Nat.lor (Nat.shiftLeft x5 (5 * S)) (Nat.shiftLeft x6 (6 * S)))) =
      packDigitsW S 7 (fun j => match j with
        | 0 => x0 | 1 => x1 | 2 => x2 | 3 => x3 | 4 => x4 | 5 => x5 | _ => x6) := by
  apply Nat.eq_of_testBit_eq; intro k
  have hf : ∀ j < 7, (match j with | 0 => x0 | 1 => x1 | 2 => x2 | 3 => x3 | 4 => x4 | 5 => x5 | _ => x6) < 2 ^ S := by
    intro j hj; interval_cases j <;> assumption
  rw [testBit_packDigitsW hS hf]
  simp only [testBit_nat_lor]
  have hs0 : x0.testBit k = if k / S = 0 then x0.testBit (k % S) else false := by
    have := testBit_slot hS h0 0 k; simpa using this
  have hs1 : (Nat.shiftLeft x1 S).testBit k = if k / S = 1 then x1.testBit (k % S) else false := by
    have := testBit_slot hS h1 1 k; simpa using this
  rw [hs0, hs1, testBit_slot hS h2 2 k, testBit_slot hS h3 3 k,
      testBit_slot hS h4 4 k, testBit_slot hS h5 5 k, testBit_slot hS h6 6 k]
  by_cases hk : k / S < 7
  · rw [ite_eq_left hk]
    have hq0 := Nat.zero_le (k / S)
    have hcases : k / S = 0 ∨ k / S = 1 ∨ k / S = 2 ∨ k / S = 3 ∨ k / S = 4 ∨ k / S = 5 ∨ k / S = 6 := by omega
    rcases hcases with h | h | h | h | h | h | h <;> simp [h]
  · rw [ite_eq_right hk]
    simp [show k / S ≠ 0 by omega, show k / S ≠ 1 by omega, show k / S ≠ 2 by omega,
          show k / S ≠ 3 by omega, show k / S ≠ 4 by omega, show k / S ≠ 5 by omega,
          show k / S ≠ 6 by omega]

private theorem lor_disjoint_blocks8 {S : ℕ} (hS : 0 < S) {x0 x1 x2 x3 x4 x5 x6 x7 : ℕ}
    (h0 : x0 < 2 ^ S) (h1 : x1 < 2 ^ S) (h2 : x2 < 2 ^ S) (h3 : x3 < 2 ^ S)
    (h4 : x4 < 2 ^ S) (h5 : x5 < 2 ^ S) (h6 : x6 < 2 ^ S) (h7 : x7 < 2 ^ S) :
    Nat.lor (Nat.lor (Nat.lor x0 (Nat.shiftLeft x1 S))
            (Nat.lor (Nat.shiftLeft x2 (2 * S)) (Nat.shiftLeft x3 (3 * S))))
            (Nat.lor (Nat.lor (Nat.shiftLeft x4 (4 * S)) (Nat.shiftLeft x5 (5 * S)))
            (Nat.lor (Nat.shiftLeft x6 (6 * S)) (Nat.shiftLeft x7 (7 * S)))) =
      packDigitsW S 8 (fun j => match j with
        | 0 => x0 | 1 => x1 | 2 => x2 | 3 => x3 | 4 => x4 | 5 => x5 | 6 => x6 | _ => x7) := by
  apply Nat.eq_of_testBit_eq; intro k
  have hf : ∀ j < 8, (match j with | 0 => x0 | 1 => x1 | 2 => x2 | 3 => x3 | 4 => x4 | 5 => x5 | 6 => x6 | _ => x7) < 2 ^ S := by
    intro j hj; interval_cases j <;> assumption
  rw [testBit_packDigitsW hS hf]
  simp only [testBit_nat_lor]
  have hs0 : x0.testBit k = if k / S = 0 then x0.testBit (k % S) else false := by
    have := testBit_slot hS h0 0 k; simpa using this
  have hs1 : (Nat.shiftLeft x1 S).testBit k = if k / S = 1 then x1.testBit (k % S) else false := by
    have := testBit_slot hS h1 1 k; simpa using this
  rw [hs0, hs1, testBit_slot hS h2 2 k, testBit_slot hS h3 3 k,
      testBit_slot hS h4 4 k, testBit_slot hS h5 5 k, testBit_slot hS h6 6 k, testBit_slot hS h7 7 k]
  by_cases hk : k / S < 8
  · rw [ite_eq_left hk]
    have hq0 := Nat.zero_le (k / S)
    have hcases : k / S = 0 ∨ k / S = 1 ∨ k / S = 2 ∨ k / S = 3 ∨
                  k / S = 4 ∨ k / S = 5 ∨ k / S = 6 ∨ k / S = 7 := by omega
    rcases hcases with h | h | h | h | h | h | h | h <;> simp [h]
  · rw [ite_eq_right hk]
    simp [show k / S ≠ 0 by omega, show k / S ≠ 1 by omega, show k / S ≠ 2 by omega,
          show k / S ≠ 3 by omega, show k / S ≠ 4 by omega, show k / S ≠ 5 by omega,
          show k / S ≠ 6 by omega, show k / S ≠ 7 by omega]

private theorem packDigitsW_mul_scalar (S N : ℕ) (f : ℕ → ℕ) (y : ℕ) :
    packDigitsW S N f * y = packDigitsW S N (fun j => f j * y) := by
  unfold packDigitsW; rw [Finset.sum_mul]
  exact Finset.sum_congr rfl fun j _ => by ring

-- Extracting bits `[0 .. M-1]` from block `idx` shifted right by `sh0` (when `sh0 + M ≤ S`)!
private theorem testBit_packDigitsW_block_shift {S N idx sh0 r : ℕ} (hS : 0 < S) {f : ℕ → ℕ}
    (hf : ∀ j < N, f j < 2 ^ S) (hidx : idx < N) (hr : sh0 + r < S) :
    (Nat.shiftRight (packDigitsW S N f) (idx * S + sh0)).testBit r =
      (Nat.shiftRight (f idx) sh0).testBit r := by
  rw [testBit_nat_shiftRight, testBit_nat_shiftRight, testBit_packDigitsW hS hf]
  have hdiv : (idx * S + sh0 + r) / S = idx := by
    rw [add_assoc, mul_comm, Nat.mul_add_div hS, Nat.div_eq_of_lt hr, add_zero]
  have hmod : (idx * S + sh0 + r) % S = sh0 + r := by
    rw [add_assoc, mul_comm, Nat.mul_add_mod, Nat.mod_eq_of_lt hr]
  rw [hdiv, hmod, ite_eq_left hidx]

/-! ### Generic-`W` Packing, `mul1W`, `mul2W`, `batchMul1_7`, `batchMul2_8`, `repackSMat` -/

private theorem laneMask_eq_W (W : ℕ) : (mkTier W).laneM = 2 ^ W - 1 := by
  simp [mkTier, Nat.shiftLeft_eq]

private theorem rowMask_eq_W (W : ℕ) : (mkTier W).rowM = 2 ^ (4 * W) - 1 := by
  simp [mkTier, Nat.shiftLeft_eq]

private theorem testBit_laneM (W k : ℕ) : (mkTier W).laneM.testBit k = decide (k < W) := by
  rw [laneMask_eq_W, Nat.testBit_two_pow_sub_one]

private theorem testBit_rowM (W k : ℕ) : (mkTier W).rowM.testBit k = decide (k < 4 * W) := by
  rw [rowMask_eq_W, Nat.testBit_two_pow_sub_one]

private theorem maskT_eq_packDigitsW {W : ℕ} (hW : 0 < W) :
    (mkTier W).maskT = packDigitsW W 64 (fun i => if i % 4 = 0 then 2 ^ W - 1 else 0) := by
  apply Nat.eq_of_testBit_eq; intro k
  have hm : ∀ i < 64, (if i % 4 = 0 then 2 ^ W - 1 else 0) < 2 ^ W := fun i _ => by
    split_ifs
    · exact Nat.sub_lt (two_pow_pos W) (by decide)
    · exact two_pow_pos W
  rw [testBit_packDigitsW hW hm]
  have hlM_lt : (mkTier W).laneM < 2 ^ W := by rw [laneMask_eq_W]; exact Nat.sub_lt (two_pow_pos W) (by decide)
  have hslot (c : ℕ) : (Nat.shiftLeft (mkTier W).laneM (c * W)).testBit k = decide (k / W = c) := by
    rw [testBit_slot hW hlM_lt c k, testBit_laneM, decide_eq_true (Nat.mod_lt k hW)]
    by_cases h : k / W = c <;> simp [h]
  have hslot0 : (mkTier W).laneM.testBit k = decide (k / W = 0) := by
    have := hslot 0; simpa using this
  unfold mkTier; dsimp only
  simp only [testBit_nat_lor]
  have hL : (Nat.sub (Nat.shiftLeft 1 W) 1) = (mkTier W).laneM := rfl
  simp only [hL, hslot0, hslot 4, hslot 8, hslot 12, hslot 16, hslot 20, hslot 24, hslot 28,
    hslot 32, hslot 36, hslot 40, hslot 44, hslot 48, hslot 52, hslot 56, hslot 60]
  have hq0 := Nat.zero_le (k / W)
  by_cases h64 : k / W < 64
  · rw [ite_eq_left h64]
    by_cases hm0 : (k / W) % 4 = 0
    · rw [ite_eq_left hm0, Nat.testBit_two_pow_sub_one, decide_eq_true (Nat.mod_lt k hW)]
      have hcases : k / W = 0 ∨ k / W = 4 ∨ k / W = 8 ∨ k / W = 12 ∨ k / W = 16 ∨ k / W = 20 ∨
          k / W = 24 ∨ k / W = 28 ∨ k / W = 32 ∨ k / W = 36 ∨ k / W = 40 ∨ k / W = 44 ∨
          k / W = 48 ∨ k / W = 52 ∨ k / W = 56 ∨ k / W = 60 := by omega
      rcases hcases with h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h <;> simp [h]
    · rw [ite_eq_right hm0, Nat.zero_testBit]
      simp only [Bool.or_eq_false_iff, decide_eq_false_iff_not]
      refine ⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨?_, ?_⟩, ?_⟩, ?_⟩, ?_⟩, ?_⟩, ?_⟩, ?_⟩, ?_⟩, ?_⟩, ?_⟩, ?_⟩, ?_⟩, ?_⟩, ?_⟩, ?_⟩ <;>
        intro h <;> exact hm0 (by rw [h])
  · rw [ite_eq_right h64]
    simp only [Bool.or_eq_false_iff, decide_eq_false_iff_not]
    refine ⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨by omega, by omega⟩, by omega⟩, by omega⟩, by omega⟩, by omega⟩, by omega⟩, by omega⟩,
      by omega⟩, by omega⟩, by omega⟩, by omega⟩, by omega⟩, by omega⟩, by omega⟩, by omega⟩

private theorem compactUW_testBit {W : ℕ} (hW : 0 < W) (u k : ℕ) :
    (compactUW (mkTier W) u).testBit k =
      if k / W < 16 then u.testBit (((k / W) / 4 * 16 + (k / W) % 4) * W + k % W) else false := by
  unfold compactUW
  simp only [testBit_nat_lor, testBit_nat_shiftLeft, testBit_nat_land, testBit_rowM, testBit_nat_shiftRight]
  have hW4 : 0 < 4 * W := by omega
  have hmkW : (mkTier W).W = W := rfl
  simp only [hmkW]
  have hq0 := Nat.zero_le (k / W)
  have hmodW := Nat.mod_lt k hW
  have hdm := Nat.div_add_mod k W
  -- Helper for each row r in {0, 1, 2, 3}
  have hrow_term (r : ℕ) :
      (decide (r * (4 * W) ≤ k) &&
        (u.testBit (r * (16 * W) + (k - r * (4 * W))) && decide (k - r * (4 * W) < 4 * W))) =
      if (k / W) / 4 = r then u.testBit ((r * 16 + (k / W) % 4) * W + k % W) else false := by
    have hq4 : (k / W) / 4 = k / (4 * W) := by rw [Nat.div_div_eq_div_mul, mul_comm]
    by_cases hr : (k / W) / 4 = r
    · rw [ite_eq_left hr]
      have hkr : k / (4 * W) = r := hq4.symm.trans hr
      have hdm4 := Nat.div_add_mod k (4 * W)
      have hge : r * (4 * W) ≤ k := by rw [← hkr, mul_comm]; exact Nat.mul_div_le k (4 * W)
      have hlt : k - r * (4 * W) < 4 * W := by
        have hrem_lt := Nat.mod_lt k hW4
        have hsub : k - r * (4 * W) = k % (4 * W) := by
          rw [hkr, mul_comm] at hdm4; omega
        omega
      have hbit : r * (16 * W) + (k - r * (4 * W)) = (r * 16 + (k / W) % 4) * W + k % W := by
        have hdmq := Nat.div_add_mod (k / W) 4
        have hk_eq : k = (r * 4 + (k / W) % 4) * W + k % W := by
          have : k / W = 4 * r + (k / W) % 4 := by rw [← hr]; exact hdmq.symm
          nlinarith
        have hsub_add := Nat.sub_add_cancel hge
        nlinarith
      rw [decide_eq_true hge, decide_eq_true hlt, Bool.true_and, Bool.and_true, hbit]
    · rw [ite_eq_right hr]
      have hkr : k / (4 * W) ≠ r := fun h => hr (hq4.trans h)
      by_cases hge : r * (4 * W) ≤ k
      · have hdiv_ge : r ≤ k / (4 * W) := by
          have := Nat.div_le_div_right hge (c := 4 * W); rwa [Nat.mul_div_cancel r hW4] at this
        have hdiv_gt : r + 1 ≤ k / (4 * W) := by omega
        have h1 : (r + 1) * (4 * W) ≤ k := (Nat.mul_le_mul_right (4 * W) hdiv_gt).trans (Nat.div_mul_le_self k (4 * W))
        have hsub_add := Nat.sub_add_cancel hge
        have hlt : ¬(k - r * (4 * W) < 4 * W) := by nlinarith
        rw [decide_eq_false hlt, Bool.and_false, Bool.and_false]
      · rw [decide_eq_false hge, Bool.false_and]
  have h0 : (u.testBit k && decide (k < 4 * W)) =
      if (k / W) / 4 = 0 then u.testBit ((0 * 16 + (k / W) % 4) * W + k % W) else false := by
    have := hrow_term 0; simpa using this
  have h1 : (decide (4 * W ≤ k) && (u.testBit (16 * W + (k - 4 * W)) && decide (k - 4 * W < 4 * W))) =
      if (k / W) / 4 = 1 then u.testBit ((1 * 16 + (k / W) % 4) * W + k % W) else false := by
    have := hrow_term 1; simpa using this
  have h2 : (decide (8 * W ≤ k) && (u.testBit (32 * W + (k - 8 * W)) && decide (k - 8 * W < 4 * W))) =
      if (k / W) / 4 = 2 then u.testBit ((2 * 16 + (k / W) % 4) * W + k % W) else false := by
    have := hrow_term 2
    rw [show 2 * (4 * W) = 8 * W by ring, show 2 * (16 * W) = 32 * W by ring] at this
    exact this
  have h3 : (decide (12 * W ≤ k) && (u.testBit (48 * W + (k - 12 * W)) && decide (k - 12 * W < 4 * W))) =
      if (k / W) / 4 = 3 then u.testBit ((3 * 16 + (k / W) % 4) * W + k % W) else false := by
    have := hrow_term 3
    rw [show 3 * (4 * W) = 12 * W by ring, show 3 * (16 * W) = 48 * W by ring] at this
    exact this
  rw [h0, h1, h2, h3]
  by_cases h16 : k / W < 16
  · rw [ite_eq_left h16]
    have hq40 := Nat.zero_le ((k / W) / 4)
    have hcases : (k / W) / 4 = 0 ∨ (k / W) / 4 = 1 ∨ (k / W) / 4 = 2 ∨ (k / W) / 4 = 3 := by omega
    rcases hcases with h | h | h | h <;> simp [h]
  · rw [ite_eq_right h16]
    have hge4 : 4 ≤ (k / W) / 4 := by omega
    simp [show (k / W) / 4 ≠ 0 by omega, show (k / W) / 4 ≠ 1 by omega,
          show (k / W) / 4 ≠ 2 by omega, show (k / W) / 4 ≠ 3 by omega]

private theorem compactUW_packDigitsW {W K : ℕ} (hW : 0 < W) (hK : 64 ≤ K) {f : ℕ → ℕ}
    (hf : ∀ i < K, f i < 2 ^ W) :
    compactUW (mkTier W) (packDigitsW W K f) =
      packDigitsW W 16 (fun idx => f ((idx / 4) * 16 + idx % 4)) := by
  apply Nat.eq_of_testBit_eq; intro k
  have hf' : ∀ idx < 16, f ((idx / 4) * 16 + idx % 4) < 2 ^ W := fun idx hidx => hf _ (by omega)
  rw [compactUW_testBit hW, testBit_packDigitsW hW hf']
  by_cases h16 : k / W < 16
  · rw [ite_eq_left h16, ite_eq_left h16, testBit_packDigitsW hW hf]
    have hdiv : (((k / W) / 4 * 16 + (k / W) % 4) * W + k % W) / W = (k / W) / 4 * 16 + (k / W) % 4 := by
      rw [mul_comm, Nat.mul_add_div hW, Nat.div_eq_of_lt (Nat.mod_lt k hW), add_zero]
    have hmod : (((k / W) / 4 * 16 + (k / W) % 4) * W + k % W) % W = k % W := by
      rw [mul_comm, Nat.mul_add_mod, Nat.mod_eq_of_lt (Nat.mod_lt k hW)]
    have hltK : (k / W) / 4 * 16 + (k / W) % 4 < K := by
      have hq0 := Nat.zero_le (k / W); omega
    rw [hdiv, hmod, ite_eq_left hltK]
  · rw [ite_eq_right h16, ite_eq_right h16]

private theorem packBPosW_eq_packDigitsW {W x : ℕ} (hW : 0 < W)
    (hx : ∀ i < 16, lane16 x i < 2 ^ W) :
    packBPosW W x = packDigitsW W 64 (fun idx =>
      if idx < 64 ∧ idx % 16 < 4 then lane16 x (4 * (3 - idx % 16) + idx / 16) else 0) := by
  apply Nat.eq_of_testBit_eq; intro k
  have hf' : ∀ idx < 64, (if idx < 64 ∧ idx % 16 < 4 then
      lane16 x (4 * (3 - idx % 16) + idx / 16) else 0) < 2 ^ W := fun idx _ => by
    split_ifs with hc
    · exact hx _ (by omega)
    · exact two_pow_pos W
  rw [testBit_packDigitsW hW hf']
  unfold packBPosW; dsimp only
  simp only [testBit_nat_lor]
  have hs0 : (lane16 x (4 * 3 + 0)).testBit k = if k / W = 0 then (lane16 x 12).testBit (k % W) else false := by
    have := testBit_slot hW (hx 12 (by decide)) 0 k; simpa using this
  have hs1 : (Nat.shiftLeft (lane16 x (4 * 2 + 0)) W).testBit k =
      if k / W = 1 then (lane16 x 8).testBit (k % W) else false := by
    have := testBit_slot hW (hx 8 (by decide)) 1 k; simpa using this
  rw [hs0, hs1,
    testBit_slot hW (hx 4 (by decide)) 2 k, testBit_slot hW (hx 0 (by decide)) 3 k,
    testBit_slot hW (hx 13 (by decide)) 16 k, testBit_slot hW (hx 9 (by decide)) 17 k,
    testBit_slot hW (hx 5 (by decide)) 18 k, testBit_slot hW (hx 1 (by decide)) 19 k,
    testBit_slot hW (hx 14 (by decide)) 32 k, testBit_slot hW (hx 10 (by decide)) 33 k,
    testBit_slot hW (hx 6 (by decide)) 34 k, testBit_slot hW (hx 2 (by decide)) 35 k,
    testBit_slot hW (hx 15 (by decide)) 48 k, testBit_slot hW (hx 11 (by decide)) 49 k,
    testBit_slot hW (hx 7 (by decide)) 50 k, testBit_slot hW (hx 3 (by decide)) 51 k]
  have hq0 := Nat.zero_le (k / W)
  by_cases h64 : k / W < 64
  · rw [ite_eq_left h64]
    by_cases hmod : (k / W) % 16 < 4
    · simp only [h64, hmod, and_self, ite_true]
      have hcases : k / W = 0 ∨ k / W = 1 ∨ k / W = 2 ∨ k / W = 3 ∨
          k / W = 16 ∨ k / W = 17 ∨ k / W = 18 ∨ k / W = 19 ∨
          k / W = 32 ∨ k / W = 33 ∨ k / W = 34 ∨ k / W = 35 ∨
          k / W = 48 ∨ k / W = 49 ∨ k / W = 50 ∨ k / W = 51 := by omega
      rcases hcases with h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h <;> simp [h]
    · simp only [hmod, and_false, ite_false, Nat.zero_testBit]
      simp only [show k / W ≠ 0 by omega, show k / W ≠ 1 by omega, show k / W ≠ 2 by omega,
        show k / W ≠ 3 by omega, show k / W ≠ 16 by omega, show k / W ≠ 17 by omega,
        show k / W ≠ 18 by omega, show k / W ≠ 19 by omega, show k / W ≠ 32 by omega,
        show k / W ≠ 33 by omega, show k / W ≠ 34 by omega, show k / W ≠ 35 by omega,
        show k / W ≠ 48 by omega, show k / W ≠ 49 by omega, show k / W ≠ 50 by omega,
        show k / W ≠ 51 by omega, ite_false, Bool.or_false]
  · rw [ite_eq_right h64]
    simp only [show k / W ≠ 0 by omega, show k / W ≠ 1 by omega, show k / W ≠ 2 by omega,
      show k / W ≠ 3 by omega, show k / W ≠ 16 by omega, show k / W ≠ 17 by omega,
      show k / W ≠ 18 by omega, show k / W ≠ 19 by omega, show k / W ≠ 32 by omega,
      show k / W ≠ 33 by omega, show k / W ≠ 34 by omega, show k / W ≠ 35 by omega,
      show k / W ≠ 48 by omega, show k / W ≠ 49 by omega, show k / W ≠ 50 by omega,
      show k / W ≠ 51 by omega, ite_false, Bool.or_false]

private theorem packAPosW_eq_packDigitsW {W x : ℕ} (hW : 0 < W)
    (hx : ∀ i < 16, lane16 x i < 2 ^ W) :
    packAPosW W x = packDigitsW W 16 (fun idx =>
      if idx < 16 then lane16 x (4 * (3 - idx / 4) + idx % 4) else 0) := by
  apply Nat.eq_of_testBit_eq; intro k
  have hf' : ∀ idx < 16, (if idx < 16 then
      lane16 x (4 * (3 - idx / 4) + idx % 4) else 0) < 2 ^ W := fun idx h => by
    rw [ite_eq_left h]; exact hx _ (by omega)
  rw [testBit_packDigitsW hW hf']
  unfold packAPosW; dsimp only
  simp only [testBit_nat_lor]
  have hs0 : (lane16 x (4 * 3 + 0)).testBit k = if k / W = 0 then (lane16 x 12).testBit (k % W) else false := by
    have := testBit_slot hW (hx 12 (by decide)) 0 k; simpa using this
  have hs1 : (Nat.shiftLeft (lane16 x (4 * 3 + 1)) W).testBit k =
      if k / W = 1 then (lane16 x 13).testBit (k % W) else false := by
    have := testBit_slot hW (hx 13 (by decide)) 1 k; simpa using this
  rw [hs0, hs1,
    testBit_slot hW (hx 14 (by decide)) 2 k, testBit_slot hW (hx 15 (by decide)) 3 k,
    testBit_slot hW (hx 8 (by decide)) 4 k, testBit_slot hW (hx 9 (by decide)) 5 k,
    testBit_slot hW (hx 10 (by decide)) 6 k, testBit_slot hW (hx 11 (by decide)) 7 k,
    testBit_slot hW (hx 4 (by decide)) 8 k, testBit_slot hW (hx 5 (by decide)) 9 k,
    testBit_slot hW (hx 6 (by decide)) 10 k, testBit_slot hW (hx 7 (by decide)) 11 k,
    testBit_slot hW (hx 0 (by decide)) 12 k, testBit_slot hW (hx 1 (by decide)) 13 k,
    testBit_slot hW (hx 2 (by decide)) 14 k, testBit_slot hW (hx 3 (by decide)) 15 k]
  have hq0 := Nat.zero_le (k / W)
  by_cases h16 : k / W < 16
  · rw [ite_eq_left h16, ite_eq_left h16]
    have hcases : k / W = 0 ∨ k / W = 1 ∨ k / W = 2 ∨ k / W = 3 ∨
        k / W = 4 ∨ k / W = 5 ∨ k / W = 6 ∨ k / W = 7 ∨
        k / W = 8 ∨ k / W = 9 ∨ k / W = 10 ∨ k / W = 11 ∨
        k / W = 12 ∨ k / W = 13 ∨ k / W = 14 ∨ k / W = 15 := by omega
    rcases hcases with h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h <;> simp [h]
  · rw [ite_eq_right h16]
    simp only [show k / W ≠ 0 by omega, show k / W ≠ 1 by omega, show k / W ≠ 2 by omega,
      show k / W ≠ 3 by omega, show k / W ≠ 4 by omega, show k / W ≠ 5 by omega,
      show k / W ≠ 6 by omega, show k / W ≠ 7 by omega, show k / W ≠ 8 by omega,
      show k / W ≠ 9 by omega, show k / W ≠ 10 by omega, show k / W ≠ 11 by omega,
      show k / W ≠ 12 by omega, show k / W ≠ 13 by omega, show k / W ≠ 14 by omega,
      show k / W ≠ 15 by omega, ite_false, Bool.or_false]

private theorem repackNat_packDigitsW {W1 W2 : ℕ} (hW1 : 0 < W1) (hW2 : 0 < W2) {f : ℕ → ℕ}
    (hf1 : ∀ i < 16, f i < 2 ^ W1) (hf2 : ∀ i < 16, f i < 2 ^ W2) :
    repackNat W1 (2 ^ W1 - 1) W2 (packDigitsW W1 16 f) = packDigitsW W2 16 f := by
  unfold repackNat; dsimp only
  have hg : ∀ i < 16, Nat.land (Nat.shiftRight (packDigitsW W1 16 f) (i * W1)) (2 ^ W1 - 1) = f i :=
    fun i hi => packDigitsW_digit hW1 hf1 hi
  rw [hg 0 (by decide), hg 1 (by decide), hg 2 (by decide), hg 3 (by decide),
      hg 4 (by decide), hg 5 (by decide), hg 6 (by decide), hg 7 (by decide),
      hg 8 (by decide), hg 9 (by decide), hg 10 (by decide), hg 11 (by decide),
      hg 12 (by decide), hg 13 (by decide), hg 14 (by decide), hg 15 (by decide)]
  apply Nat.eq_of_testBit_eq; intro k
  rw [testBit_packDigitsW hW2 hf2]
  simp only [testBit_nat_lor]
  have hs0 : (f 0).testBit k = if k / W2 = 0 then (f 0).testBit (k % W2) else false := by
    have := testBit_slot hW2 (hf2 0 (by decide)) 0 k; simpa using this
  have hs1 : (Nat.shiftLeft (f 1) W2).testBit k = if k / W2 = 1 then (f 1).testBit (k % W2) else false := by
    have := testBit_slot hW2 (hf2 1 (by decide)) 1 k; simpa using this
  rw [hs0, hs1,
    testBit_slot hW2 (hf2 2 (by decide)) 2 k, testBit_slot hW2 (hf2 3 (by decide)) 3 k,
    testBit_slot hW2 (hf2 4 (by decide)) 4 k, testBit_slot hW2 (hf2 5 (by decide)) 5 k,
    testBit_slot hW2 (hf2 6 (by decide)) 6 k, testBit_slot hW2 (hf2 7 (by decide)) 7 k,
    testBit_slot hW2 (hf2 8 (by decide)) 8 k, testBit_slot hW2 (hf2 9 (by decide)) 9 k,
    testBit_slot hW2 (hf2 10 (by decide)) 10 k, testBit_slot hW2 (hf2 11 (by decide)) 11 k,
    testBit_slot hW2 (hf2 12 (by decide)) 12 k, testBit_slot hW2 (hf2 13 (by decide)) 13 k,
    testBit_slot hW2 (hf2 14 (by decide)) 14 k, testBit_slot hW2 (hf2 15 (by decide)) 15 k]
  have hq0 := Nat.zero_le (k / W2)
  by_cases h16 : k / W2 < 16
  · rw [ite_eq_left h16]
    have hcases : k / W2 = 0 ∨ k / W2 = 1 ∨ k / W2 = 2 ∨ k / W2 = 3 ∨
        k / W2 = 4 ∨ k / W2 = 5 ∨ k / W2 = 6 ∨ k / W2 = 7 ∨
        k / W2 = 8 ∨ k / W2 = 9 ∨ k / W2 = 10 ∨ k / W2 = 11 ∨
        k / W2 = 12 ∨ k / W2 = 13 ∨ k / W2 = 14 ∨ k / W2 = 15 := by omega
    rcases hcases with h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h <;> simp [h]
  · rw [ite_eq_right h16]
    simp only [show k / W2 ≠ 0 by omega, show k / W2 ≠ 1 by omega, show k / W2 ≠ 2 by omega,
      show k / W2 ≠ 3 by omega, show k / W2 ≠ 4 by omega, show k / W2 ≠ 5 by omega,
      show k / W2 ≠ 6 by omega, show k / W2 ≠ 7 by omega, show k / W2 ≠ 8 by omega,
      show k / W2 ≠ 9 by omega, show k / W2 ≠ 10 by omega, show k / W2 ≠ 11 by omega,
      show k / W2 ≠ 12 by omega, show k / W2 ≠ 13 by omega, show k / W2 ≠ 14 by omega,
      show k / W2 ≠ 15 by omega, ite_false, Bool.or_false]

/-! ### Signed Packed Predicates, `mul1W`, `mul2W`, Batching, Repacking, & Frobenius -/

def IsMatPackedW (W B : ℕ) (M : Fin 4 → Fin 4 → ℤ) (sm : SMat) : Prop :=
  ∃ p n : ℕ → ℕ,
    sm.p = packDigitsW W 16 p ∧
    sm.n = packDigitsW W 16 n ∧
    (∀ i < 16, p i + n i ≤ B) ∧
    (∀ a b : Fin 4, (p (a.val * 4 + b.val) : ℤ) - (n (a.val * 4 + b.val) : ℤ) = M a b)

def IsTPackedW (W B : ℕ) (T : Fin 4 → Fin 4 → ℤ) (sm : SMat) : Prop :=
  ∃ p n : ℕ → ℕ,
    sm.p = packDigitsW W 64 p ∧
    sm.n = packDigitsW W 64 n ∧
    (∀ i < 64, i % 4 ≠ 0 → p i = 0 ∧ n i = 0) ∧
    (∀ i < 64, p i + n i ≤ B) ∧
    (∀ bp a : Fin 4, (p (bp.val * 16 + a.val * 4) : ℤ) - (n (bp.val * 16 + a.val * 4) : ℤ) = T bp a)

private theorem karatsuba_mid (ep en bp bn : ℕ) :
    Nat.sub (Nat.sub (Nat.mul (Nat.add ep en) (Nat.add bp bn)) (Nat.mul ep bp)) (Nat.mul en bn) =
      ep * bn + en * bp := by
  change (ep + en) * (bp + bn) - ep * bp - en * bn = ep * bn + en * bp
  have h : (ep + en) * (bp + bn) = ep * bp + en * bn + (ep * bn + en * bp) := by ring
  omega

private theorem isMatPackedW_zero (W : ℕ) : IsMatPackedW W 0 (fun _ _ => 0) smZero :=
  ⟨fun _ => 0, fun _ => 0, by simp [smZero, packDigitsW], by simp [smZero, packDigitsW],
   fun _ _ => le_rfl, fun _ _ => rfl⟩

private theorem isMatPackedW_one (W : ℕ) :
    IsMatPackedW W 1 (fun a b => if a = 0 ∧ b = 0 then 1 else 0) smOne :=
  ⟨fun i => if i = 0 then 1 else 0, fun _ => 0,
   by simp [smOne, packDigitsW], by simp [smOne, packDigitsW],
   fun i _ => by dsimp only; split_ifs <;> omega,
   fun a b => by
     dsimp only; by_cases h : a = 0 ∧ b = 0
     · rcases h with ⟨rfl, rfl⟩; simp
     · simp [h]⟩

private theorem isMatPackedW_add {W B1 B2 : ℕ} {M1 M2 : Fin 4 → Fin 4 → ℤ} {x y : SMat}
    (hx : IsMatPackedW W B1 M1 x) (hy : IsMatPackedW W B2 M2 y) :
    IsMatPackedW W (B1 + B2) (fun a b => M1 a b + M2 a b) (smAdd x y) := by
  rcases hx with ⟨p1, n1, hp1, hn1, hb1, he1⟩
  rcases hy with ⟨p2, n2, hp2, hn2, hb2, he2⟩
  refine ⟨fun i => p1 i + p2 i, fun i => n1 i + n2 i, ?_, ?_, ?_, ?_⟩
  · change x.p + y.p = _; rw [hp1, hp2, packDigitsW_add]
  · change x.n + y.n = _; rw [hn1, hn2, packDigitsW_add]
  · intro i hi; dsimp only; have := hb1 i hi; have := hb2 i hi; omega
  · intro a b; dsimp only; have h1 := he1 a b; have h2 := he2 a b; push_cast; linarith

private theorem isMatPackedW_neg {W B : ℕ} {M : Fin 4 → Fin 4 → ℤ} {x : SMat}
    (hx : IsMatPackedW W B M x) : IsMatPackedW W B (fun a b => -M a b) (smNeg x) := by
  rcases hx with ⟨p, n, hp, hn, hb, he⟩
  exact ⟨n, p, hn, hp, fun i hi => by have := hb i hi; omega, fun a b => by have := he a b; linarith⟩

private theorem isMatPackedW_mono {W B1 B2 : ℕ} {M : Fin 4 → Fin 4 → ℤ} {x : SMat}
    (h : IsMatPackedW W B1 M x) (hle : B1 ≤ B2) : IsMatPackedW W B2 M x := by
  rcases h with ⟨p, n, hp, hn, hb, he⟩
  exact ⟨p, n, hp, hn, fun i hi => (hb i hi).trans hle, he⟩

private theorem isMatPackedW_congr {W B : ℕ} {M1 M2 : Fin 4 → Fin 4 → ℤ} {s1 s2 : SMat}
    (h : IsMatPackedW W B M1 s1) (hs : s1 = s2) (heq : ∀ a b, M2 a b = M1 a b) :
    IsMatPackedW W B M2 s2 := by
  subst hs; rcases h with ⟨p, n, hp, hn, hb, he⟩
  exact ⟨p, n, hp, hn, hb, fun a b => (he a b).trans (heq a b).symm⟩

private theorem isTPackedW_mono {W B1 B2 : ℕ} {T : Fin 4 → Fin 4 → ℤ} {x : SMat}
    (h : IsTPackedW W B1 T x) (hle : B1 ≤ B2) : IsTPackedW W B2 T x := by
  rcases h with ⟨p, n, hp, hn, hz, hb, he⟩
  exact ⟨p, n, hp, hn, hz, fun i hi => (hb i hi).trans hle, he⟩

private theorem isTPackedW_congr {W B : ℕ} {T1 T2 : Fin 4 → Fin 4 → ℤ} {s1 s2 : SMat}
    (h : IsTPackedW W B T1 s1) (hs : s1 = s2) (heq : ∀ bp a, T2 bp a = T1 bp a) :
    IsTPackedW W B T2 s2 := by
  subst hs; rcases h with ⟨p, n, hp, hn, hz, hb, he⟩
  exact ⟨p, n, hp, hn, hz, hb, fun bp a => (he bp a).trans (heq bp a).symm⟩

private theorem repackSMat_correct {W1 W2 B : ℕ} (hW1 : 0 < W1) (hW2 : 0 < W2)
    {M : Fin 4 → Fin 4 → ℤ} {m : SMat} (hm : IsMatPackedW W1 B M m)
    (hB1 : B < 2 ^ W1) (hB2 : B < 2 ^ W2) :
    IsMatPackedW W2 B M (repackSMat (mkTier W1) (mkTier W2) m) := by
  rcases hm with ⟨p, n, hp, hn, hb, he⟩
  have hp1 : ∀ i < 16, p i < 2 ^ W1 := fun i hi => by have := hb i hi; omega
  have hn1 : ∀ i < 16, n i < 2 ^ W1 := fun i hi => by have := hb i hi; omega
  have hp2 : ∀ i < 16, p i < 2 ^ W2 := fun i hi => by have := hb i hi; omega
  have hn2 : ∀ i < 16, n i < 2 ^ W2 := fun i hi => by have := hb i hi; omega
  refine ⟨p, n, ?_, ?_, hb, he⟩
  · unfold repackSMat; dsimp only; rw [show (mkTier W1).W = W1 from rfl,
      show (mkTier W2).W = W2 from rfl, laneMask_eq_W, hp, repackNat_packDigitsW hW1 hW2 hp1 hp2]
  · unfold repackSMat; dsimp only; rw [show (mkTier W1).W = W1 from rfl,
      show (mkTier W2).W = W2 from rfl, laneMask_eq_W, hn, repackNat_packDigitsW hW1 hW2 hn1 hn2]

private theorem card_filter_mod16_lt4 (s : ℕ) :
    ((Finset.range 16).filter (fun i => i ≤ s ∧ s - i < 64 ∧ (s - i) % 16 < 4)).card ≤ 4 := by
  have hsub : (Finset.range 16).filter (fun i => i ≤ s ∧ s - i < 64 ∧ (s - i) % 16 < 4) ⊆
      ({s % 16, (s + 15) % 16, (s + 14) % 16, (s + 13) % 16} : Finset ℕ) := by
    intro i hi; simp only [Finset.mem_filter, Finset.mem_range, Finset.mem_insert, Finset.mem_singleton] at hi ⊢; omega
  exact (Finset.card_le_card hsub).trans (by
    refine le_trans (Finset.card_insert_le _ _) ?_
    refine le_trans (Nat.add_le_add_right (Finset.card_insert_le _ _) 1) ?_
    refine le_trans (Nat.add_le_add_right (Nat.add_le_add_right (Finset.card_insert_le _ _) 1) 1) ?_
    simp)

private theorem card_filter_mod4_eq0 (s : ℕ) :
    ((Finset.range 64).filter (fun i => i ≤ s ∧ s - i < 16 ∧ i % 4 = 0)).card ≤ 4 := by
  have hsub : (Finset.range 64).filter (fun i => i ≤ s ∧ s - i < 16 ∧ i % 4 = 0) ⊆
      ({(s / 4) * 4, (s / 4 - 1) * 4, (s / 4 - 2) * 4, (s / 4 - 3) * 4} : Finset ℕ) := by
    intro i hi; simp only [Finset.mem_filter, Finset.mem_range, Finset.mem_insert, Finset.mem_singleton] at hi ⊢; omega
  exact (Finset.card_le_card hsub).trans (by
    refine le_trans (Finset.card_insert_le _ _) ?_
    refine le_trans (Nat.add_le_add_right (Finset.card_insert_le _ _) 1) ?_
    refine le_trans (Nat.add_le_add_right (Nat.add_le_add_right (Finset.card_insert_le _ _) 1) 1) ?_
    simp)

-- Core `mul1W` raw-product digit bound (used by BOTH `mul1W_correct` and `batchMul1_7_eq`!)
private theorem mul1W_raw_lt {W Be : ℕ} (hW : 0 < W) {E : Fin 4 → Fin 4 → ℤ} {e : SMat} {bp0 bn0 : ℕ}
    (he : IsMatPackedW W Be E e) (hB : RawMatBounded bp0 bn0) (hD : 32768 < 2 ^ W)
    (hfit : 4 * Be * 32768 < 2 ^ W) :
    e.p * (packBW W bp0 bn0).p + e.n * (packBW W bp0 bn0).n < 2 ^ (68 * W) ∧
    e.p * (packBW W bp0 bn0).n + e.n * (packBW W bp0 bn0).p < 2 ^ (68 * W) := by
  rcases he with ⟨ep, en, hep, hen, hbe, _⟩
  let bp : ℕ → ℕ := fun idx => if idx < 52 ∧ idx % 16 < 4 then lane16 bp0 (4 * (3 - idx % 16) + idx / 16) else 0
  let bn : ℕ → ℕ := fun idx => if idx < 52 ∧ idx % 16 < 4 then lane16 bn0 (4 * (3 - idx % 16) + idx / 16) else 0
  have hbp_lt : ∀ i < 16, lane16 bp0 i < 2 ^ W := fun i hi => by have := hB i hi; omega
  have hbn_lt : ∀ i < 16, lane16 bn0 i < 2 ^ W := fun i hi => by have := hB i hi; omega
  have hpackBp : (packBW W bp0 bn0).p = packDigitsW W 52 bp := by
    change packBPosW W bp0 = _; rw [packBPosW_eq_packDigitsW hW hbp_lt]
    unfold packDigitsW
    rw [show (64 : ℕ) = 52 + 12 by rfl, Finset.sum_range_add]
    have hzero : ∑ x ∈ Finset.range 12,
        (if 52 + x < 64 ∧ (52 + x) % 16 < 4 then lane16 bp0 (4 * (3 - (52 + x) % 16) + (52 + x) / 16) else 0) *
          (2 ^ W) ^ (52 + x) = 0 :=
      Finset.sum_eq_zero fun x hx => by
        have hx' := Finset.mem_range.mp hx
        have hnot : ¬((52 + x) % 16 < 4) := by omega
        simp [hnot]
    rw [hzero, add_zero]
    exact Finset.sum_congr rfl fun i hi => by
      have hi' := Finset.mem_range.mp hi
      simp [bp, hi', show i < 64 by omega]
  have hpackBn : (packBW W bp0 bn0).n = packDigitsW W 52 bn := by
    change packBPosW W bn0 = _; rw [packBPosW_eq_packDigitsW hW hbn_lt]
    unfold packDigitsW
    rw [show (64 : ℕ) = 52 + 12 by rfl, Finset.sum_range_add]
    have hzero : ∑ x ∈ Finset.range 12,
        (if 52 + x < 64 ∧ (52 + x) % 16 < 4 then lane16 bn0 (4 * (3 - (52 + x) % 16) + (52 + x) / 16) else 0) *
          (2 ^ W) ^ (52 + x) = 0 :=
      Finset.sum_eq_zero fun x hx => by
        have hx' := Finset.mem_range.mp hx
        have hnot : ¬((52 + x) % 16 < 4) := by omega
        simp [hnot]
    rw [hzero, add_zero]
    exact Finset.sum_congr rfl fun i hi => by
      have hi' := Finset.mem_range.mp hi
      simp [bn, hi', show i < 64 by omega]
  let convP : ℕ → ℕ := fun s => ∑ i ∈ Finset.range 16, if i ≤ s ∧ s - i < 52 then ep i * bp (s - i) + en i * bn (s - i) else 0
  let convN : ℕ → ℕ := fun s => ∑ i ∈ Finset.range 16, if i ≤ s ∧ s - i < 52 then ep i * bn (s - i) + en i * bp (s - i) else 0
  have hcb (s : ℕ) : convP s + convN s ≤ 4 * Be * 32768 := by
    have hsum : convP s + convN s =
        ∑ i ∈ Finset.range 16, if i ≤ s ∧ s - i < 64 ∧ (s - i) % 16 < 4 then
          (if s - i < 52 then (ep i + en i) * (bp (s - i) + bn (s - i)) else 0) else 0 := by
      simp only [convP, convN, ← Finset.sum_add_distrib]
      refine Finset.sum_congr rfl fun i _ => ?_
      by_cases h1 : i ≤ s ∧ s - i < 52
      · by_cases h2 : (s - i) % 16 < 4
        · simp only [h1.1, h1.2, h2, show s - i < 64 by omega, and_self, ite_true]; ring
        · simp [bp, bn, h1.1, h1.2, h2]
      · by_cases h1' : i ≤ s ∧ s - i < 64 ∧ (s - i) % 16 < 4
        · have h52 : ¬(s - i < 52) := fun h => h1 ⟨h1'.1, h⟩
          simp [h1', h52]
        · simp [h1, h1']
    rw [hsum, ← Finset.sum_filter]
    calc
      _ ≤ ∑ _i ∈ (Finset.range 16).filter (fun i => i ≤ s ∧ s - i < 64 ∧ (s - i) % 16 < 4), Be * 32768 := by
        refine Finset.sum_le_sum fun i hi => ?_
        simp only [Finset.mem_filter, Finset.mem_range] at hi
        split_ifs with h52
        · refine Nat.mul_le_mul (hbe i hi.1) ?_
          simp only [bp, bn, h52, hi.2.2.2, and_self, ite_true]
          exact hB _ (by omega)
        · exact Nat.zero_le _
      _ = ((Finset.range 16).filter (fun i => i ≤ s ∧ s - i < 64 ∧ (s - i) % 16 < 4)).card * (Be * 32768) := by simp
      _ ≤ 4 * (Be * 32768) := Nat.mul_le_mul_right _ (card_filter_mod16_lt4 s)
      _ = 4 * Be * 32768 := by ring
  have hP : e.p * (packBW W bp0 bn0).p + e.n * (packBW W bp0 bn0).n = packDigitsW W 68 convP := by
    rw [hep, hen, hpackBp, hpackBn, packDigitsW_mul, packDigitsW_mul, packDigitsW_add]
    refine packDigitsW_congr fun s _ => ?_
    simp only [convP, ← Finset.sum_add_distrib]
    exact Finset.sum_congr rfl fun i _ => by split_ifs <;> rfl
  have hN : e.p * (packBW W bp0 bn0).n + e.n * (packBW W bp0 bn0).p = packDigitsW W 68 convN := by
    rw [hep, hen, hpackBp, hpackBn, packDigitsW_mul, packDigitsW_mul, packDigitsW_add]
    refine packDigitsW_congr fun s _ => ?_
    simp only [convN, ← Finset.sum_add_distrib]
    exact Finset.sum_congr rfl fun i _ => by split_ifs <;> rfl
  rw [hP, hN]
  exact ⟨packDigitsW_lt_pow (fun s _ => by have := hcb s; omega),
         packDigitsW_lt_pow (fun s _ => by have := hcb s; omega)⟩

private theorem mul1W_correct {W Be : ℕ} (hW : 0 < W) {E : Fin 4 → Fin 4 → ℤ} {e : SMat} {bp0 bn0 : ℕ}
    (he : IsMatPackedW W Be E e) (hB : RawMatBounded bp0 bn0) (hD : 32768 < 2 ^ W)
    (hfit : 4 * Be * 32768 < 2 ^ W) :
    IsTPackedW W (4 * Be * 32768)
      (fun bp a => ∑ b : Fin 4, E a b * decodeMat bp0 bn0 b bp)
      (mul1W (mkTier W) e (packBW W bp0 bn0)) := by
  rcases he with ⟨ep, en, hep, hen, hbe, hee⟩
  let bp : ℕ → ℕ := fun idx => if idx < 64 ∧ idx % 16 < 4 then lane16 bp0 (4 * (3 - idx % 16) + idx / 16) else 0
  let bn : ℕ → ℕ := fun idx => if idx < 64 ∧ idx % 16 < 4 then lane16 bn0 (4 * (3 - idx % 16) + idx / 16) else 0
  have hbp_lt : ∀ i < 16, lane16 bp0 i < 2 ^ W := fun i hi => by have := hB i hi; omega
  have hbn_lt : ∀ i < 16, lane16 bn0 i < 2 ^ W := fun i hi => by have := hB i hi; omega
  have hpackBp : (packBW W bp0 bn0).p = packDigitsW W 64 bp := packBPosW_eq_packDigitsW hW hbp_lt
  have hpackBn : (packBW W bp0 bn0).n = packDigitsW W 64 bn := packBPosW_eq_packDigitsW hW hbn_lt
  let convP : ℕ → ℕ := fun s => ∑ i ∈ Finset.range 16, if i ≤ s ∧ s - i < 64 then ep i * bp (s - i) + en i * bn (s - i) else 0
  let convN : ℕ → ℕ := fun s => ∑ i ∈ Finset.range 16, if i ≤ s ∧ s - i < 64 then ep i * bn (s - i) + en i * bp (s - i) else 0
  have hconv_bound (s : ℕ) : convP s + convN s ≤ 4 * Be * 32768 := by
    have hsum : convP s + convN s =
        ∑ i ∈ Finset.range 16, if i ≤ s ∧ s - i < 64 ∧ (s - i) % 16 < 4 then (ep i + en i) * (bp (s - i) + bn (s - i)) else 0 := by
      simp only [convP, convN, ← Finset.sum_add_distrib]
      refine Finset.sum_congr rfl fun i _ => ?_
      by_cases h1 : i ≤ s ∧ s - i < 64
      · by_cases h2 : (s - i) % 16 < 4
        · simp only [h1, h2, and_self, ite_true]; ring
        · simp [bp, bn, h1, h2]
      · have hnot : ¬(i ≤ s ∧ s - i < 64 ∧ (s - i) % 16 < 4) := fun h => h1 ⟨h.1, h.2.1⟩
        simp [h1, hnot]
    rw [hsum, ← Finset.sum_filter]
    calc
      _ ≤ ∑ _i ∈ (Finset.range 16).filter (fun i => i ≤ s ∧ s - i < 64 ∧ (s - i) % 16 < 4), Be * 32768 := by
        refine Finset.sum_le_sum fun i hi => ?_
        simp only [Finset.mem_filter, Finset.mem_range] at hi
        refine Nat.mul_le_mul (hbe i hi.1) ?_
        simp only [bp, bn, hi.2.2.1, hi.2.2.2, and_self, ite_true]
        exact hB _ (by omega)
      _ = ((Finset.range 16).filter (fun i => i ≤ s ∧ s - i < 64 ∧ (s - i) % 16 < 4)).card * (Be * 32768) := by simp
      _ ≤ 4 * (Be * 32768) := Nat.mul_le_mul_right _ (card_filter_mod16_lt4 s)
      _ = 4 * Be * 32768 := by ring
  have hconvP_lt : ∀ s < 80, convP s < 2 ^ W := fun s _ => by have := hconv_bound s; omega
  have hconvN_lt : ∀ s < 80, convN s < 2 ^ W := fun s _ => by have := hconv_bound s; omega
  have hppnn : e.p * (packBW W bp0 bn0).p + e.n * (packBW W bp0 bn0).n = packDigitsW W 80 convP := by
    rw [hep, hen, hpackBp, hpackBn, packDigitsW_mul, packDigitsW_mul, packDigitsW_add]
    refine packDigitsW_congr fun s _ => ?_
    simp only [convP, ← Finset.sum_add_distrib]
    exact Finset.sum_congr rfl fun i _ => by split_ifs <;> rfl
  have hmid : Nat.sub (Nat.sub (Nat.mul (Nat.add e.p e.n) (Nat.add (packBW W bp0 bn0).p (packBW W bp0 bn0).n))
      (Nat.mul e.p (packBW W bp0 bn0).p)) (Nat.mul e.n (packBW W bp0 bn0).n) = packDigitsW W 80 convN := by
    rw [karatsuba_mid, hep, hen, hpackBp, hpackBn, packDigitsW_mul, packDigitsW_mul, packDigitsW_add]
    refine packDigitsW_congr fun s _ => ?_
    simp only [convN, ← Finset.sum_add_distrib]
    exact Finset.sum_congr rfl fun i _ => by split_ifs <;> rfl
  have hcut (conv : ℕ → ℕ) (hc : ∀ s < 80, conv s < 2 ^ W) :
      Nat.land (Nat.shiftRight (packDigitsW W 80 conv) (3 * W)) (mkTier W).maskT =
        packDigitsW W 64 (fun idx => if idx % 4 = 0 then conv (idx + 3) else 0) := by
    rw [packDigitsW_shiftRight hW hc, maskT_eq_packDigitsW hW]
    apply Nat.eq_of_testBit_eq; intro k
    have h77 : ∀ i < 77, conv (i + 3) < 2 ^ W := fun i hi => hc (i + 3) (by omega)
    have hm : ∀ i < 64, (if i % 4 = 0 then 2 ^ W - 1 else 0) < 2 ^ W := fun i _ => by
      split_ifs; exact Nat.sub_lt (two_pow_pos W) (by decide); exact two_pow_pos W
    have hout : ∀ i < 64, (if i % 4 = 0 then conv (i + 3) else 0) < 2 ^ W := fun i hi => by
      split_ifs; exact hc (i + 3) (by omega); exact two_pow_pos W
    rw [testBit_nat_land, testBit_packDigitsW hW h77, testBit_packDigitsW hW hm, testBit_packDigitsW hW hout]
    have hq0 := Nat.zero_le (k / W)
    by_cases h64 : k / W < 64
    · rw [ite_eq_left (by omega : k / W < 77), ite_eq_left h64, ite_eq_left h64]
      by_cases hmod : (k / W) % 4 = 0
      · rw [ite_eq_left hmod, ite_eq_left hmod, Nat.testBit_two_pow_sub_one,
            decide_eq_true (Nat.mod_lt k hW), Bool.and_true]
      · rw [ite_eq_right hmod, ite_eq_right hmod, Nat.zero_testBit, Bool.and_false]
    · rw [ite_eq_right h64, ite_eq_right h64, Bool.and_false]
  refine ⟨fun idx => if idx % 4 = 0 then convP (idx + 3) else 0,
          fun idx => if idx % 4 = 0 then convN (idx + 3) else 0, ?_, ?_, ?_, ?_, ?_⟩
  · unfold mul1W; dsimp only; rw [show (mkTier W).W = W from rfl,
      show Nat.add (Nat.mul e.p (packBW W bp0 bn0).p) (Nat.mul e.n (packBW W bp0 bn0).n) =
        e.p * (packBW W bp0 bn0).p + e.n * (packBW W bp0 bn0).n from rfl, hppnn, hcut convP hconvP_lt]
  · unfold mul1W; dsimp only; rw [show (mkTier W).W = W from rfl, hmid, hcut convN hconvN_lt]
  · intro i _ hm; dsimp only; simp [hm]
  · intro i _; dsimp only; split_ifs; exact hconv_bound (i + 3); omega
  · intro bp' a; dsimp only
    have hmod : (bp'.val * 16 + a.val * 4) % 4 = 0 := by omega
    rw [ite_eq_left hmod, ite_eq_left hmod]
    simp only [convP, convN, Nat.cast_sum, ← Finset.sum_sub_distrib]
    have h16 : ∀ F : ℕ → ℤ, ∑ i ∈ Finset.range 16, F i = ∑ a' : Fin 4, ∑ b : Fin 4, F (a'.val * 4 + b.val) := by
      intro F; simp only [Finset.sum_range_succ, Finset.sum_range_zero, Fin.sum_univ_four]; dsimp; ring
    rw [h16]
    have hsplit : (∑ a' : Fin 4, ∑ b : Fin 4,
        ((if a'.val * 4 + b.val ≤ bp'.val * 16 + a.val * 4 + 3 ∧ bp'.val * 16 + a.val * 4 + 3 - (a'.val * 4 + b.val) < 64
          then ep (a'.val * 4 + b.val) * bp (bp'.val * 16 + a.val * 4 + 3 - (a'.val * 4 + b.val)) +
               en (a'.val * 4 + b.val) * bn (bp'.val * 16 + a.val * 4 + 3 - (a'.val * 4 + b.val)) else 0 : ℕ) -
         (if a'.val * 4 + b.val ≤ bp'.val * 16 + a.val * 4 + 3 ∧ bp'.val * 16 + a.val * 4 + 3 - (a'.val * 4 + b.val) < 64
          then ep (a'.val * 4 + b.val) * bn (bp'.val * 16 + a.val * 4 + 3 - (a'.val * 4 + b.val)) +
               en (a'.val * 4 + b.val) * bp (bp'.val * 16 + a.val * 4 + 3 - (a'.val * 4 + b.val)) else 0 : ℕ) : ℤ)) =
        ∑ a' : Fin 4, ∑ b : Fin 4, (if a' = a then E a b * decodeMat bp0 bn0 b bp' else 0) := by
      refine Finset.sum_congr rfl fun a' _ => Finset.sum_congr rfl fun b _ => ?_
      set s := bp'.val * 16 + a.val * 4 + 3
      set i := a'.val * 4 + b.val
      by_cases ha' : a' = a
      · subst ha'
        have hcond1 : i ≤ s ∧ s - i < 64 := by omega
        have hsub : s - i = bp'.val * 16 + (3 - b.val) := by omega
        have hcond2 : s - i < 64 ∧ (s - i) % 16 < 4 := by omega
        have hidx : 4 * (3 - (s - i) % 16) + (s - i) / 16 = b.val * 4 + bp'.val := by omega
        simp only [ite_eq_left hcond1, bp, bn, ite_eq_left hcond2, hidx, ite_true]
        have hE := hee a' b
        unfold decodeMat; push_cast; rw [← hE]; ring
      · rw [ite_eq_right ha']
        by_cases hcond1 : i ≤ s ∧ s - i < 64
        · have hnot4 : ¬((s - i) % 16 < 4) := by have : a'.val ≠ a.val := fun h => ha' (Fin.ext h); omega
          simp [bp, bn, hcond1, hnot4]
        · simp [hcond1]
    rw [hsplit, Finset.sum_eq_single a]
    · simp
    · intro a' _ hne; simp [hne]
    · intro h; exact absurd (Finset.mem_univ _) h

-- Core `mul2W` raw-product digit bound (note max nonzero digit of `t` is 60, `a` is 15 -> 60+15=75 < 76!)
private theorem mul2W_raw_lt {W Bt : ℕ} (hW : 0 < W) {T : Fin 4 → Fin 4 → ℤ} {t : SMat} {ap0 an0 : ℕ}
    (ht : IsTPackedW W Bt T t) (hA : RawMatBounded ap0 an0) (hD : 32768 < 2 ^ W)
    (hfit : 4 * Bt * 32768 < 2 ^ W) :
    t.p * (packAW W ap0 an0).p + t.n * (packAW W ap0 an0).n < 2 ^ (76 * W) ∧
    t.p * (packAW W ap0 an0).n + t.n * (packAW W ap0 an0).p < 2 ^ (76 * W) := by
  rcases ht with ⟨tp, tn, htp, htn, htz, hbt, _⟩
  let ap' : ℕ → ℕ := fun idx => if idx < 16 then lane16 ap0 (4 * (3 - idx / 4) + idx % 4) else 0
  let an' : ℕ → ℕ := fun idx => if idx < 16 then lane16 an0 (4 * (3 - idx / 4) + idx % 4) else 0
  have hap_lt : ∀ i < 16, lane16 ap0 i < 2 ^ W := fun i hi => by have := hA i hi; omega
  have han_lt : ∀ i < 16, lane16 an0 i < 2 ^ W := fun i hi => by have := hA i hi; omega
  have hpackAp : (packAW W ap0 an0).p = packDigitsW W 16 ap' := packAPosW_eq_packDigitsW hW hap_lt
  have hpackAn : (packAW W ap0 an0).n = packDigitsW W 16 an' := packAPosW_eq_packDigitsW hW han_lt
  have htp61 : t.p = packDigitsW W 61 tp := by
    rw [htp]; unfold packDigitsW; rw [show (64 : ℕ) = 61 + 3 by rfl, Finset.sum_range_add]
    have hz : ∑ x ∈ Finset.range 3, tp (61 + x) * (2 ^ W) ^ (61 + x) = 0 :=
      Finset.sum_eq_zero fun x hx => by
        have hx' := Finset.mem_range.mp hx
        rw [(htz (61 + x) (by omega) (by omega)).1, zero_mul]
    rw [hz, add_zero]
  have htn61 : t.n = packDigitsW W 61 tn := by
    rw [htn]; unfold packDigitsW; rw [show (64 : ℕ) = 61 + 3 by rfl, Finset.sum_range_add]
    have hz : ∑ x ∈ Finset.range 3, tn (61 + x) * (2 ^ W) ^ (61 + x) = 0 :=
      Finset.sum_eq_zero fun x hx => by
        have hx' := Finset.mem_range.mp hx
        rw [(htz (61 + x) (by omega) (by omega)).2, zero_mul]
    rw [hz, add_zero]
  let convP : ℕ → ℕ := fun s => ∑ i ∈ Finset.range 61, if i ≤ s ∧ s - i < 16 then tp i * ap' (s - i) + tn i * an' (s - i) else 0
  let convN : ℕ → ℕ := fun s => ∑ i ∈ Finset.range 61, if i ≤ s ∧ s - i < 16 then tp i * an' (s - i) + tn i * ap' (s - i) else 0
  have hcb (s : ℕ) : convP s + convN s ≤ 4 * Bt * 32768 := by
    have hsum : convP s + convN s =
        ∑ i ∈ Finset.range 64, if i ≤ s ∧ s - i < 16 ∧ i % 4 = 0 then (tp i + tn i) * (ap' (s - i) + an' (s - i)) else 0 := by
      rw [show (64 : ℕ) = 61 + 3 by rfl, Finset.sum_range_add]
      have hz : ∑ x ∈ Finset.range 3, (if 61 + x ≤ s ∧ s - (61 + x) < 16 ∧ (61 + x) % 4 = 0 then
          (tp (61 + x) + tn (61 + x)) * (ap' (s - (61 + x)) + an' (s - (61 + x))) else 0) = 0 :=
        Finset.sum_eq_zero fun x hx => by
          have hx' := Finset.mem_range.mp hx
          have hne : ¬(61 + x ≤ s ∧ s - (61 + x) < 16 ∧ (61 + x) % 4 = 0) := by omega
          rw [ite_eq_right hne]
      rw [hz, add_zero]
      simp only [convP, convN, ← Finset.sum_add_distrib]
      refine Finset.sum_congr rfl fun i hi => ?_
      have hi61 := Finset.mem_range.mp hi
      by_cases h1 : i ≤ s ∧ s - i < 16
      · by_cases h2 : i % 4 = 0
        · simp only [h1, h2, and_self, ite_true]; ring
        · obtain ⟨h0p, h0n⟩ := htz i (by omega) h2; simp [h1, h2, h0p, h0n]
      · have hnot : ¬(i ≤ s ∧ s - i < 16 ∧ i % 4 = 0) := fun h => h1 ⟨h.1, h.2.1⟩
        simp [h1, hnot]
    rw [hsum, ← Finset.sum_filter]
    calc
      _ ≤ ∑ _i ∈ (Finset.range 64).filter (fun i => i ≤ s ∧ s - i < 16 ∧ i % 4 = 0), Bt * 32768 := by
        refine Finset.sum_le_sum fun i hi => ?_
        simp only [Finset.mem_filter, Finset.mem_range] at hi
        refine Nat.mul_le_mul (hbt i hi.1) ?_
        simp only [ap', an', hi.2.2.1, ite_true]; exact hA _ (by omega)
      _ = ((Finset.range 64).filter (fun i => i ≤ s ∧ s - i < 16 ∧ i % 4 = 0)).card * (Bt * 32768) := by simp
      _ ≤ 4 * (Bt * 32768) := Nat.mul_le_mul_right _ (card_filter_mod4_eq0 s)
      _ = 4 * Bt * 32768 := by ring
  -- Note 61 + 16 = 77, but s = 76 has max i = 60 -> s - i = 16 which is not < 16 -> conv(76) = 0!
  have hconv76P : convP 76 = 0 := Finset.sum_eq_zero fun i hi => by
    have := Finset.mem_range.mp hi; simp [show ¬(i ≤ 76 ∧ 76 - i < 16) by omega]
  have hconv76N : convN 76 = 0 := Finset.sum_eq_zero fun i hi => by
    have := Finset.mem_range.mp hi; simp [show ¬(i ≤ 76 ∧ 76 - i < 16) by omega]
  have hP : t.p * (packAW W ap0 an0).p + t.n * (packAW W ap0 an0).n = packDigitsW W 76 convP := by
    rw [htp61, htn61, hpackAp, hpackAn, packDigitsW_mul, packDigitsW_mul, packDigitsW_add]
    have heq : packDigitsW W (61 + 16) (fun s =>
        (∑ i ∈ Finset.range 61, if i ≤ s ∧ s - i < 16 then tp i * ap' (s - i) else 0) +
        (∑ i ∈ Finset.range 61, if i ≤ s ∧ s - i < 16 then tn i * an' (s - i) else 0)) =
        packDigitsW W 77 convP :=
      packDigitsW_congr fun s _ => by
        simp only [convP, ← Finset.sum_add_distrib]
        exact Finset.sum_congr rfl fun i _ => by split_ifs <;> rfl
    rw [heq]; unfold packDigitsW; rw [Finset.sum_range_succ, hconv76P, zero_mul, add_zero]
  have hN : t.p * (packAW W ap0 an0).n + t.n * (packAW W ap0 an0).p = packDigitsW W 76 convN := by
    rw [htp61, htn61, hpackAp, hpackAn, packDigitsW_mul, packDigitsW_mul, packDigitsW_add]
    have heq : packDigitsW W (61 + 16) (fun s =>
        (∑ i ∈ Finset.range 61, if i ≤ s ∧ s - i < 16 then tp i * an' (s - i) else 0) +
        (∑ i ∈ Finset.range 61, if i ≤ s ∧ s - i < 16 then tn i * ap' (s - i) else 0)) =
        packDigitsW W 77 convN :=
      packDigitsW_congr fun s _ => by
        simp only [convN, ← Finset.sum_add_distrib]
        exact Finset.sum_congr rfl fun i _ => by split_ifs <;> rfl
    rw [heq]; unfold packDigitsW; rw [Finset.sum_range_succ, hconv76N, zero_mul, add_zero]
  rw [hP, hN]
  exact ⟨packDigitsW_lt_pow (fun s _ => by have := hcb s; omega),
         packDigitsW_lt_pow (fun s _ => by have := hcb s; omega)⟩

private theorem mul2W_correct {W Bt : ℕ} (hW : 0 < W) {T : Fin 4 → Fin 4 → ℤ} {t : SMat} {ap0 an0 : ℕ}
    (ht : IsTPackedW W Bt T t) (hA : RawMatBounded ap0 an0) (hD : 32768 < 2 ^ W)
    (hfit : 4 * Bt * 32768 < 2 ^ W) :
    IsMatPackedW W (4 * Bt * 32768)
      (fun bp ap => ∑ a : Fin 4, T bp a * decodeMat ap0 an0 a ap)
      (mul2W (mkTier W) t (packAW W ap0 an0)) := by
  rcases ht with ⟨tp, tn, htp, htn, htz, hbt, het⟩
  let ap' : ℕ → ℕ := fun idx => if idx < 16 then lane16 ap0 (4 * (3 - idx / 4) + idx % 4) else 0
  let an' : ℕ → ℕ := fun idx => if idx < 16 then lane16 an0 (4 * (3 - idx / 4) + idx % 4) else 0
  have hap_lt : ∀ i < 16, lane16 ap0 i < 2 ^ W := fun i hi => by have := hA i hi; omega
  have han_lt : ∀ i < 16, lane16 an0 i < 2 ^ W := fun i hi => by have := hA i hi; omega
  have hpackAp : (packAW W ap0 an0).p = packDigitsW W 16 ap' := packAPosW_eq_packDigitsW hW hap_lt
  have hpackAn : (packAW W ap0 an0).n = packDigitsW W 16 an' := packAPosW_eq_packDigitsW hW han_lt
  let convP : ℕ → ℕ := fun s => ∑ i ∈ Finset.range 64, if i ≤ s ∧ s - i < 16 then tp i * ap' (s - i) + tn i * an' (s - i) else 0
  let convN : ℕ → ℕ := fun s => ∑ i ∈ Finset.range 64, if i ≤ s ∧ s - i < 16 then tp i * an' (s - i) + tn i * ap' (s - i) else 0
  have hconv_bound (s : ℕ) : convP s + convN s ≤ 4 * Bt * 32768 := by
    have hsum : convP s + convN s =
        ∑ i ∈ Finset.range 64, if i ≤ s ∧ s - i < 16 ∧ i % 4 = 0 then (tp i + tn i) * (ap' (s - i) + an' (s - i)) else 0 := by
      simp only [convP, convN, ← Finset.sum_add_distrib]
      refine Finset.sum_congr rfl fun i hi => ?_
      have hi64 := Finset.mem_range.mp hi
      by_cases h1 : i ≤ s ∧ s - i < 16
      · by_cases h2 : i % 4 = 0
        · simp only [h1, h2, and_self, ite_true]; ring
        · obtain ⟨h0p, h0n⟩ := htz i hi64 h2; simp [h1, h2, h0p, h0n]
      · have hnot : ¬(i ≤ s ∧ s - i < 16 ∧ i % 4 = 0) := fun h => h1 ⟨h.1, h.2.1⟩
        simp [h1, hnot]
    rw [hsum, ← Finset.sum_filter]
    calc
      _ ≤ ∑ _i ∈ (Finset.range 64).filter (fun i => i ≤ s ∧ s - i < 16 ∧ i % 4 = 0), Bt * 32768 := by
        refine Finset.sum_le_sum fun i hi => ?_
        simp only [Finset.mem_filter, Finset.mem_range] at hi
        refine Nat.mul_le_mul (hbt i hi.1) ?_
        simp only [ap', an', hi.2.2.1, ite_true]; exact hA _ (by omega)
      _ = ((Finset.range 64).filter (fun i => i ≤ s ∧ s - i < 16 ∧ i % 4 = 0)).card * (Bt * 32768) := by simp
      _ ≤ 4 * (Bt * 32768) := Nat.mul_le_mul_right _ (card_filter_mod4_eq0 s)
      _ = 4 * Bt * 32768 := by ring
  have hconvP_lt : ∀ s < 80, convP s < 2 ^ W := fun s _ => by have := hconv_bound s; omega
  have hconvN_lt : ∀ s < 80, convN s < 2 ^ W := fun s _ => by have := hconv_bound s; omega
  have hppnn : t.p * (packAW W ap0 an0).p + t.n * (packAW W ap0 an0).n = packDigitsW W 80 convP := by
    rw [htp, htn, hpackAp, hpackAn, packDigitsW_mul, packDigitsW_mul, packDigitsW_add]
    refine packDigitsW_congr fun s _ => ?_
    simp only [convP, ← Finset.sum_add_distrib]
    exact Finset.sum_congr rfl fun i _ => by split_ifs <;> rfl
  have hmid : Nat.sub (Nat.sub (Nat.mul (Nat.add t.p t.n) (Nat.add (packAW W ap0 an0).p (packAW W ap0 an0).n))
      (Nat.mul t.p (packAW W ap0 an0).p)) (Nat.mul t.n (packAW W ap0 an0).n) = packDigitsW W 80 convN := by
    rw [karatsuba_mid, htp, htn, hpackAp, hpackAn, packDigitsW_mul, packDigitsW_mul, packDigitsW_add]
    refine packDigitsW_congr fun s _ => ?_
    simp only [convN, ← Finset.sum_add_distrib]
    exact Finset.sum_congr rfl fun i _ => by split_ifs <;> rfl
  refine ⟨fun idx => convP ((idx / 4) * 16 + idx % 4 + 12),
          fun idx => convN ((idx / 4) * 16 + idx % 4 + 12), ?_, ?_, ?_, ?_⟩
  · unfold mul2W; dsimp only; rw [show (mkTier W).W = W from rfl,
      show Nat.add (Nat.mul t.p (packAW W ap0 an0).p) (Nat.mul t.n (packAW W ap0 an0).n) =
        t.p * (packAW W ap0 an0).p + t.n * (packAW W ap0 an0).n from rfl,
      hppnn, packDigitsW_shiftRight hW hconvP_lt,
      compactUW_packDigitsW hW (by decide) (fun i hi => hconvP_lt (i + 12) (by omega))]
  · unfold mul2W; dsimp only; rw [show (mkTier W).W = W from rfl,
      hmid, packDigitsW_shiftRight hW hconvN_lt,
      compactUW_packDigitsW hW (by decide) (fun i hi => hconvN_lt (i + 12) (by omega))]
  · intro i _; exact hconv_bound _
  · intro bp ap0'; dsimp only
    rw [show (bp.val * 4 + ap0'.val) / 4 = bp.val by omega,
        show (bp.val * 4 + ap0'.val) % 4 = ap0'.val by omega]
    simp only [convP, convN, Nat.cast_sum, ← Finset.sum_sub_distrib]
    have h64 : ∀ F : ℕ → ℤ, ∑ i ∈ Finset.range 64, F i =
        ∑ q : Fin 4, ∑ a : Fin 4, ∑ r : Fin 4, F (q.val * 16 + a.val * 4 + r.val) := by
      intro F
      have h1 : ∑ i ∈ Finset.range 64, F i = ∑ q : Fin 4, ∑ j ∈ Finset.range 16, F (q.val * 16 + j) := by
        simp only [Fin.sum_univ_four]
        rw [show (64 : ℕ) = 48 + 16 by rfl, Finset.sum_range_add,
            show (48 : ℕ) = 32 + 16 by rfl, Finset.sum_range_add,
            show (32 : ℕ) = 16 + 16 by rfl, Finset.sum_range_add]
        simp [add_assoc]
      rw [h1]; refine Finset.sum_congr rfl fun q _ => ?_
      simp only [Finset.sum_range_succ, Finset.sum_range_zero, Fin.sum_univ_four]; dsimp; ring
    rw [h64, Finset.sum_eq_single bp]
    · refine Finset.sum_congr rfl fun a _ => ?_
      rw [Finset.sum_eq_single (0 : Fin 4)]
      · set s := bp.val * 16 + ap0'.val + 12
        set i := bp.val * 16 + a.val * 4 + (0 : Fin 4).val
        have hcond : i ≤ s ∧ s - i < 16 := by simp [i, s]; omega
        have hidx : 4 * (3 - (s - i) / 4) + (s - i) % 4 = a.val * 4 + ap0'.val := by simp [i, s]; omega
        simp only [ite_eq_left hcond, ap', an', ite_eq_left hcond.2, hidx]
        have hi0 : i = bp.val * 16 + a.val * 4 := by simp [i]
        have hT := het bp a
        rw [hi0]; unfold decodeMat; push_cast; rw [← hT]; ring
      · intro r _ hr
        have hmod : (bp.val * 16 + a.val * 4 + r.val) % 4 ≠ 0 := by have : r.val ≠ 0 := fun h => hr (Fin.ext h); omega
        obtain ⟨h0p, h0n⟩ := htz (bp.val * 16 + a.val * 4 + r.val) (by omega) hmod; simp [h0p, h0n]
      · intro h; exact absurd (Finset.mem_univ _) h
    · intro q _ hq
      refine Finset.sum_eq_zero fun a _ => Finset.sum_eq_zero fun r _ => ?_
      by_cases hr : r = 0
      · subst hr
        have hqne : q.val ≠ bp.val := fun h => hq (Fin.ext h)
        simp [show ¬(q.val * 16 + a.val * 4 ≤ bp.val * 16 + ap0'.val + 12 ∧
            bp.val * 16 + ap0'.val + 12 - (q.val * 16 + a.val * 4) < 16) by omega]
      · have hmod : (q.val * 16 + a.val * 4 + r.val) % 4 ≠ 0 := by have : r.val ≠ 0 := fun h => hr (Fin.ext h); omega
        obtain ⟨h0p, h0n⟩ := htz (q.val * 16 + a.val * 4 + r.val) (by omega) hmod; simp [h0p, h0n]
    · intro h; exact absurd (Finset.mem_univ _) h

-- Batch extraction theorems: `batchMul1_7` = 7 × `mul1W`, `batchMul2_8` = 8 × `mul2W`!
private theorem batchMul1_7_eq {W : ℕ} (hW : 0 < W) {x0 x1 x2 x3 x4 x5 x6 b : SMat}
    (hx : ∀ x ∈ ([x0, x1, x2, x3, x4, x5, x6] : List SMat),
      x.p < 2 ^ (68 * W) ∧ x.n < 2 ^ (68 * W) ∧
      x.p * b.p + x.n * b.n < 2 ^ (68 * W) ∧ x.p * b.n + x.n * b.p < 2 ^ (68 * W)) :
    batchMul1_7 (mkTier W) x0 x1 x2 x3 x4 x5 x6 b =
      ⟨mul1W (mkTier W) x0 b, mul1W (mkTier W) x1 b, mul1W (mkTier W) x2 b,
       mul1W (mkTier W) x3 b, mul1W (mkTier W) x4 b, mul1W (mkTier W) x5 b,
       mul1W (mkTier W) x6 b⟩ := by
  have hS : 0 < 68 * W := by omega
  let xp : ℕ → ℕ := fun j => match j with | 0 => x0.p | 1 => x1.p | 2 => x2.p | 3 => x3.p | 4 => x4.p | 5 => x5.p | _ => x6.p
  let xn : ℕ → ℕ := fun j => match j with | 0 => x0.n | 1 => x1.n | 2 => x2.n | 3 => x3.n | 4 => x4.n | 5 => x5.n | _ => x6.n
  have h0 := hx x0 (by simp); have h1 := hx x1 (by simp); have h2 := hx x2 (by simp)
  have h3 := hx x3 (by simp); have h4 := hx x4 (by simp); have h5 := hx x5 (by simp)
  have h6 := hx x6 (by simp)
  have hep := lor_disjoint_blocks hS h0.1 h1.1 h2.1 h3.1 h4.1 h5.1 h6.1
  have hen := lor_disjoint_blocks hS h0.2.1 h1.2.1 h2.2.1 h3.2.1 h4.2.1 h5.2.1 h6.2.1
  let fpos : ℕ → ℕ := fun j => xp j * b.p + xn j * b.n
  let fneg : ℕ → ℕ := fun j => xp j * b.n + xn j * b.p
  have hfpos : ∀ j < 7, fpos j < 2 ^ (68 * W) := fun j hj => by
    interval_cases j <;> simp only [fpos, xp, xn] <;> [exact h0.2.2.1; exact h1.2.2.1; exact h2.2.2.1; exact h3.2.2.1; exact h4.2.2.1; exact h5.2.2.1; exact h6.2.2.1]
  have hfneg : ∀ j < 7, fneg j < 2 ^ (68 * W) := fun j hj => by
    interval_cases j <;> simp only [fneg, xp, xn] <;> [exact h0.2.2.2; exact h1.2.2.2; exact h2.2.2.2; exact h3.2.2.2; exact h4.2.2.2; exact h5.2.2.2; exact h6.2.2.2]
  have hmask_lt (r : ℕ) (h : (mkTier W).maskT.testBit r = true) : r < 64 * W := by
    rw [maskT_eq_packDigitsW hW] at h
    have hm : ∀ i < 64, (if i % 4 = 0 then 2 ^ W - 1 else 0) < 2 ^ W := fun i _ => by
      split_ifs; exact Nat.sub_lt (two_pow_pos W) (by decide); exact two_pow_pos W
    rw [testBit_packDigitsW hW hm] at h
    by_cases hlt : r / W < 64
    · have hdm := Nat.div_add_mod r W; have hmod := Nat.mod_lt r hW
      have h1 : (r / W + 1) * W ≤ 64 * W := Nat.mul_le_mul_right W (by omega)
      have h2 : W * (r / W) + W = (r / W + 1) * W := by ring
      omega
    · rw [ite_eq_right hlt] at h; contradiction
  have hext (f : ℕ → ℕ) (hf : ∀ j < 7, f j < 2 ^ (68 * W)) (idx : ℕ) (hidx : idx < 7) :
      Nat.land (Nat.shiftRight (packDigitsW (68 * W) 7 f) (idx * (68 * W) + 3 * W)) (mkTier W).maskT =
        Nat.land (Nat.shiftRight (f idx) (3 * W)) (mkTier W).maskT := by
    apply Nat.eq_of_testBit_eq; intro r
    rw [testBit_nat_land, testBit_nat_land]
    cases hm : (mkTier W).maskT.testBit r
    · simp
    · simp only [Bool.and_true]
      have hr : 3 * W + r < 68 * W := by have := hmask_lt r hm; omega
      exact testBit_packDigitsW_block_shift hS hf hidx hr
  unfold batchMul1_7; dsimp only
  rw [show (mkTier W).W = W from rfl, hep, hen]
  have hpos_eq : Nat.add (Nat.mul (packDigitsW (68 * W) 7 xp) b.p) (Nat.mul (packDigitsW (68 * W) 7 xn) b.n) =
      packDigitsW (68 * W) 7 fpos := by
    change packDigitsW (68 * W) 7 xp * b.p + packDigitsW (68 * W) 7 xn * b.n = _
    rw [packDigitsW_mul_scalar, packDigitsW_mul_scalar, packDigitsW_add]
  have hneg_eq : Nat.sub (Nat.sub (Nat.mul (Nat.add (packDigitsW (68 * W) 7 xp) (packDigitsW (68 * W) 7 xn))
        (Nat.add b.p b.n)) (Nat.mul (packDigitsW (68 * W) 7 xp) b.p)) (Nat.mul (packDigitsW (68 * W) 7 xn) b.n) =
      packDigitsW (68 * W) 7 fneg := by
    rw [karatsuba_mid, packDigitsW_mul_scalar, packDigitsW_mul_scalar, packDigitsW_add]
  rw [hpos_eq, hneg_eq]
  have hmk (idx : ℕ) (hidx : idx < 7) (x : SMat) (hxp : xp idx = x.p) (hxn : xn idx = x.n) :
      (⟨Nat.land (Nat.shiftRight (packDigitsW (68 * W) 7 fpos) (idx * (68 * W) + 3 * W)) (mkTier W).maskT,
        Nat.land (Nat.shiftRight (packDigitsW (68 * W) 7 fneg) (idx * (68 * W) + 3 * W)) (mkTier W).maskT⟩ : SMat) =
      mul1W (mkTier W) x b := by
    rw [hext fpos hfpos idx hidx, hext fneg hfneg idx hidx]
    unfold mul1W; dsimp only
    rw [show (mkTier W).W = W from rfl, karatsuba_mid]
    simp only [fpos, fneg, hxp, hxn]; rfl
  congr 1
  · exact hmk 0 (by decide) x0 rfl rfl
  · exact hmk 1 (by decide) x1 rfl rfl
  · exact hmk 2 (by decide) x2 rfl rfl
  · exact hmk 3 (by decide) x3 rfl rfl
  · exact hmk 4 (by decide) x4 rfl rfl
  · exact hmk 5 (by decide) x5 rfl rfl
  · exact hmk 6 (by decide) x6 rfl rfl

private theorem batchMul2_8_eq {W : ℕ} (hW : 0 < W) {x0 x1 x2 x3 x4 x5 x6 x7 a : SMat}
    (hx : ∀ x ∈ ([x0, x1, x2, x3, x4, x5, x6, x7] : List SMat),
      x.p < 2 ^ (76 * W) ∧ x.n < 2 ^ (76 * W) ∧
      x.p * a.p + x.n * a.n < 2 ^ (76 * W) ∧ x.p * a.n + x.n * a.p < 2 ^ (76 * W)) :
    batchMul2_8 (mkTier W) x0 x1 x2 x3 x4 x5 x6 x7 a =
      ⟨mul2W (mkTier W) x0 a, mul2W (mkTier W) x1 a, mul2W (mkTier W) x2 a,
       mul2W (mkTier W) x3 a, mul2W (mkTier W) x4 a, mul2W (mkTier W) x5 a,
       mul2W (mkTier W) x6 a, mul2W (mkTier W) x7 a⟩ := by
  have hS : 0 < 76 * W := by omega
  let xp : ℕ → ℕ := fun j => match j with
    | 0 => x0.p | 1 => x1.p | 2 => x2.p | 3 => x3.p | 4 => x4.p | 5 => x5.p | 6 => x6.p | _ => x7.p
  let xn : ℕ → ℕ := fun j => match j with
    | 0 => x0.n | 1 => x1.n | 2 => x2.n | 3 => x3.n | 4 => x4.n | 5 => x5.n | 6 => x6.n | _ => x7.n
  have h0 := hx x0 (by simp); have h1 := hx x1 (by simp); have h2 := hx x2 (by simp); have h3 := hx x3 (by simp)
  have h4 := hx x4 (by simp); have h5 := hx x5 (by simp); have h6 := hx x6 (by simp); have h7 := hx x7 (by simp)
  have htp := lor_disjoint_blocks8 hS h0.1 h1.1 h2.1 h3.1 h4.1 h5.1 h6.1 h7.1
  have htn := lor_disjoint_blocks8 hS h0.2.1 h1.2.1 h2.2.1 h3.2.1 h4.2.1 h5.2.1 h6.2.1 h7.2.1
  let fpos : ℕ → ℕ := fun j => xp j * a.p + xn j * a.n
  let fneg : ℕ → ℕ := fun j => xp j * a.n + xn j * a.p
  have hfpos : ∀ j < 8, fpos j < 2 ^ (76 * W) := fun j hj => by
    interval_cases j <;> simp only [fpos, xp, xn] <;> [exact h0.2.2.1; exact h1.2.2.1; exact h2.2.2.1; exact h3.2.2.1; exact h4.2.2.1; exact h5.2.2.1; exact h6.2.2.1; exact h7.2.2.1]
  have hfneg : ∀ j < 8, fneg j < 2 ^ (76 * W) := fun j hj => by
    interval_cases j <;> simp only [fneg, xp, xn] <;> [exact h0.2.2.2; exact h1.2.2.2; exact h2.2.2.2; exact h3.2.2.2; exact h4.2.2.2; exact h5.2.2.2; exact h6.2.2.2; exact h7.2.2.2]
  have hext (f : ℕ → ℕ) (hf : ∀ j < 8, f j < 2 ^ (76 * W)) (idx : ℕ) (hidx : idx < 8) :
      compactUW (mkTier W) (Nat.shiftRight (packDigitsW (76 * W) 8 f) (idx * (76 * W) + 12 * W)) =
        compactUW (mkTier W) (Nat.shiftRight (f idx) (12 * W)) := by
    apply Nat.eq_of_testBit_eq; intro r
    rw [compactUW_testBit hW, compactUW_testBit hW]
    by_cases h16 : r / W < 16
    · rw [ite_eq_left h16, ite_eq_left h16]
      have hq0 := Nat.zero_le (r / W)
      have hmod := Nat.mod_lt r hW
      have hr : 12 * W + (((r / W) / 4 * 16 + (r / W) % 4) * W + r % W) < 76 * W := by
        have h1 : (r / W) / 4 * 16 + (r / W) % 4 ≤ 51 := by omega
        have h2 : ((r / W) / 4 * 16 + (r / W) % 4) * W ≤ 51 * W := Nat.mul_le_mul_right W h1
        omega
      exact testBit_packDigitsW_block_shift hS hf hidx hr
    · rw [ite_eq_right h16, ite_eq_right h16]
  unfold batchMul2_8; dsimp only
  rw [show (mkTier W).W = W from rfl, htp, htn]
  have hpos_eq : Nat.add (Nat.mul (packDigitsW (76 * W) 8 xp) a.p) (Nat.mul (packDigitsW (76 * W) 8 xn) a.n) =
      packDigitsW (76 * W) 8 fpos := by
    change packDigitsW (76 * W) 8 xp * a.p + packDigitsW (76 * W) 8 xn * a.n = _
    rw [packDigitsW_mul_scalar, packDigitsW_mul_scalar, packDigitsW_add]
  have hneg_eq : Nat.sub (Nat.sub (Nat.mul (Nat.add (packDigitsW (76 * W) 8 xp) (packDigitsW (76 * W) 8 xn))
        (Nat.add a.p a.n)) (Nat.mul (packDigitsW (76 * W) 8 xp) a.p)) (Nat.mul (packDigitsW (76 * W) 8 xn) a.n) =
      packDigitsW (76 * W) 8 fneg := by
    rw [karatsuba_mid, packDigitsW_mul_scalar, packDigitsW_mul_scalar, packDigitsW_add]
  rw [hpos_eq, hneg_eq]
  have hmk (idx : ℕ) (hidx : idx < 8) (x : SMat) (hxp : xp idx = x.p) (hxn : xn idx = x.n) :
      (⟨compactUW (mkTier W) (Nat.shiftRight (packDigitsW (76 * W) 8 fpos) (idx * (76 * W) + 12 * W)),
        compactUW (mkTier W) (Nat.shiftRight (packDigitsW (76 * W) 8 fneg) (idx * (76 * W) + 12 * W))⟩ : SMat) =
      mul2W (mkTier W) x a := by
    rw [hext fpos hfpos idx hidx, hext fneg hfneg idx hidx]
    unfold mul2W; dsimp only
    rw [show (mkTier W).W = W from rfl, karatsuba_mid]
    simp only [fpos, fneg, hxp, hxn]; rfl
  congr 1
  · exact hmk 0 (by decide) x0 rfl rfl
  · exact hmk 1 (by decide) x1 rfl rfl
  · exact hmk 2 (by decide) x2 rfl rfl
  · exact hmk 3 (by decide) x3 rfl rfl
  · exact hmk 4 (by decide) x4 rfl rfl
  · exact hmk 5 (by decide) x5 rfl rfl
  · exact hmk 6 (by decide) x6 rfl rfl
  · exact hmk 7 (by decide) x7 rfl rfl

private theorem frobSMatT_correct {W Bx By : ℕ} (hW : 0 < W) {Mx My : Fin 4 → Fin 4 → ℤ} {x y : SMat}
    (hx : IsMatPackedW W Bx Mx x) (hy : IsMatPackedW W By My y)
    (hBx : Bx < 2 ^ W) (hBy : By < 2 ^ W) :
    ((frobSMatT (mkTier W) x y).p : ℤ) - ((frobSMatT (mkTier W) x y).n : ℤ) =
      ∑ a : Fin 4, ∑ b : Fin 4, Mx a b * My b a := by
  rcases hx with ⟨xp, xn, hxp, hxn, hbx, hex⟩
  rcases hy with ⟨yp, yn, hyp, hyn, hby, hey⟩
  have hxpl : ∀ i < 16, xp i < 2 ^ W := fun i hi => by have := hbx i hi; omega
  have hxnl : ∀ i < 16, xn i < 2 ^ W := fun i hi => by have := hbx i hi; omega
  have hypl : ∀ i < 16, yp i < 2 ^ W := fun i hi => by have := hby i hi; omega
  have hynl : ∀ i < 16, yn i < 2 ^ W := fun i hi => by have := hby i hi; omega
  have hterm (a b : Fin 4) :
      ((xp (a.val * 4 + b.val) * yp (b.val * 4 + a.val) + xn (a.val * 4 + b.val) * yn (b.val * 4 + a.val) : ℕ) : ℤ) -
      ((xp (a.val * 4 + b.val) * yn (b.val * 4 + a.val) + xn (a.val * 4 + b.val) * yp (b.val * 4 + a.val) : ℕ) : ℤ) =
      Mx a b * My b a := by
    have h1 := hex a b; have h2 := hey b a
    push_cast; rw [← h1, ← h2]; ring
  unfold frobSMatT; dsimp only
  rw [show (mkTier W).W = W from rfl, laneMask_eq_W, hxp, hxn, hyp, hyn]
  simp only [karatsuba_mid]
  have hd (f : ℕ → ℕ) (hf : ∀ i < 16, f i < 2 ^ W) (j : ℕ) (hj : j < 16) :
      Nat.land (Nat.shiftRight (packDigitsW W 16 f) (j * W)) (2 ^ W - 1) = f j :=
    packDigitsW_digit hW hf hj
  simp only [show ∀ a b : ℕ, Nat.add a b = a + b from fun _ _ => rfl,
             show ∀ a b : ℕ, Nat.mul a b = a * b from fun _ _ => rfl,
             smZero, Nat.zero_add,
             hd xp hxpl 0 (by decide), hd xp hxpl 1 (by decide), hd xp hxpl 2 (by decide), hd xp hxpl 3 (by decide),
             hd xp hxpl 4 (by decide), hd xp hxpl 5 (by decide), hd xp hxpl 6 (by decide), hd xp hxpl 7 (by decide),
             hd xp hxpl 8 (by decide), hd xp hxpl 9 (by decide), hd xp hxpl 10 (by decide), hd xp hxpl 11 (by decide),
             hd xp hxpl 12 (by decide), hd xp hxpl 13 (by decide), hd xp hxpl 14 (by decide), hd xp hxpl 15 (by decide),
             hd xn hxnl 0 (by decide), hd xn hxnl 1 (by decide), hd xn hxnl 2 (by decide), hd xn hxnl 3 (by decide),
             hd xn hxnl 4 (by decide), hd xn hxnl 5 (by decide), hd xn hxnl 6 (by decide), hd xn hxnl 7 (by decide),
             hd xn hxnl 8 (by decide), hd xn hxnl 9 (by decide), hd xn hxnl 10 (by decide), hd xn hxnl 11 (by decide),
             hd xn hxnl 12 (by decide), hd xn hxnl 13 (by decide), hd xn hxnl 14 (by decide), hd xn hxnl 15 (by decide),
             hd yp hypl 0 (by decide), hd yp hypl 1 (by decide), hd yp hypl 2 (by decide), hd yp hypl 3 (by decide),
             hd yp hypl 4 (by decide), hd yp hypl 5 (by decide), hd yp hypl 6 (by decide), hd yp hypl 7 (by decide),
             hd yp hypl 8 (by decide), hd yp hypl 9 (by decide), hd yp hypl 10 (by decide), hd yp hypl 11 (by decide),
             hd yp hypl 12 (by decide), hd yp hypl 13 (by decide), hd yp hypl 14 (by decide), hd yp hypl 15 (by decide),
             hd yn hynl 0 (by decide), hd yn hynl 1 (by decide), hd yn hynl 2 (by decide), hd yn hynl 3 (by decide),
             hd yn hynl 4 (by decide), hd yn hynl 5 (by decide), hd yn hynl 6 (by decide), hd yn hynl 7 (by decide),
             hd yn hynl 8 (by decide), hd yn hynl 9 (by decide), hd yn hynl 10 (by decide), hd yn hynl 11 (by decide),
             hd yn hynl 12 (by decide), hd yn hynl 13 (by decide), hd yn hynl 14 (by decide), hd yn hynl 15 (by decide)]
  simp only [Fin.sum_univ_four]
  rw [← hterm 0 0, ← hterm 0 1, ← hterm 0 2, ← hterm 0 3,
      ← hterm 1 0, ← hterm 1 1, ← hterm 1 2, ← hterm 1 3,
      ← hterm 2 0, ← hterm 2 1, ← hterm 2 2, ← hterm 2 3,
      ← hterm 3 0, ← hterm 3 1, ← hterm 3 2, ← hterm 3 3]
  change _ = _
  simp only [show (0 : Fin 4).val = 0 from rfl, show (1 : Fin 4).val = 1 from rfl,
             show (2 : Fin 4).val = 2 from rfl, show (3 : Fin 4).val = 3 from rfl]
  push_cast
  ring

/-! ### `Env14` Invariant, `stepEven14_packed`, `stepOdd14_packed`, and `fastEvalPairNat_eq` -/

def EnvPacked14 (W B : ℕ) (transposed : Bool) (E : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℤ) (env : Env14) : Prop :=
  ∀ l r : Fin 4, IsMatPackedW W B
    (if transposed then fun b a => E l r a b else fun a b => E l r a b)
    (env.get l r)

private theorem initEnv14_packed (W : ℕ) (phi psi : SymMPS) :
    EnvPacked14 W 1 false (exactEnv phi psi 0 (by omega)) initEnv14 := by
  intro l r
  simp only [Bool.false_eq_true, ite_false]
  fin_cases l <;> fin_cases r
  · exact isMatPackedW_congr (isMatPackedW_one W) rfl (fun a b => by simp [exactEnv])
  · exact isMatPackedW_congr (isMatPackedW_one W) rfl (fun a b => by simp [exactEnv])
  · exact isMatPackedW_congr (isMatPackedW_mono (isMatPackedW_zero W) (by omega : 0 ≤ 1)) rfl (fun a b => by simp [exactEnv])
  · exact isMatPackedW_congr (isMatPackedW_mono (isMatPackedW_zero W) (by omega : 0 ≤ 1)) rfl (fun a b => by simp [exactEnv])
  · exact isMatPackedW_congr (isMatPackedW_one W) rfl (fun a b => by simp [exactEnv])
  · exact isMatPackedW_congr (isMatPackedW_one W) rfl (fun a b => by simp [exactEnv])
  · exact isMatPackedW_congr (isMatPackedW_mono (isMatPackedW_zero W) (by omega : 0 ≤ 1)) rfl (fun a b => by simp [exactEnv])
  · exact isMatPackedW_congr (isMatPackedW_mono (isMatPackedW_zero W) (by omega : 0 ≤ 1)) rfl (fun a b => by simp [exactEnv])
  · exact isMatPackedW_congr (isMatPackedW_mono (isMatPackedW_zero W) (by omega : 0 ≤ 1)) rfl (fun a b => by simp [exactEnv])
  · exact isMatPackedW_congr (isMatPackedW_mono (isMatPackedW_zero W) (by omega : 0 ≤ 1)) rfl (fun a b => by simp [exactEnv])
  · exact isMatPackedW_congr (isMatPackedW_mono (isMatPackedW_zero W) (by omega : 0 ≤ 1)) rfl (fun a b => by simp [exactEnv])
  · exact isMatPackedW_congr (isMatPackedW_mono (isMatPackedW_zero W) (by omega : 0 ≤ 1)) rfl (fun a b => by simp [exactEnv])
  · exact isMatPackedW_congr (isMatPackedW_mono (isMatPackedW_zero W) (by omega : 0 ≤ 1)) rfl (fun a b => by simp [exactEnv])
  · exact isMatPackedW_congr (isMatPackedW_mono (isMatPackedW_zero W) (by omega : 0 ≤ 1)) rfl (fun a b => by simp [exactEnv])
  · exact isMatPackedW_congr (isMatPackedW_mono (isMatPackedW_zero W) (by omega : 0 ≤ 1)) rfl (fun a b => by simp [exactEnv])
  · exact isMatPackedW_congr (isMatPackedW_mono (isMatPackedW_zero W) (by omega : 0 ≤ 1)) rfl (fun a b => by simp [exactEnv])

private theorem repackEnv14_packed {W1 W2 B : ℕ} (hW1 : 0 < W1) (hW2 : 0 < W2)
    {tr : Bool} {E : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℤ} {env : Env14}
    (henv : EnvPacked14 W1 B tr E env) (hB1 : B < 2 ^ W1) (hB2 : B < 2 ^ W2) :
    EnvPacked14 W2 B tr E (repackEnv14 (mkTier W1) (mkTier W2) env) := by
  intro l r
  have h := repackSMat_correct hW1 hW2 (henv l r) hB1 hB2
  have hget : (repackEnv14 (mkTier W1) (mkTier W2) env).get l r =
      repackSMat (mkTier W1) (mkTier W2) (env.get l r) := by
    fin_cases l <;> fin_cases r <;> rfl
  rw [hget]; exact h

private def exactStepMat (E : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℤ)
    (A B : Bool → Fin 4 → Fin 4 → ℤ) (l1 r1 a1 b1 : Fin 4) : ℤ :=
  ∑ l0 : Fin 4, ∑ r0 : Fin 4, ∑ s1 : Bool, ∑ s2 : Bool,
    mpoW2 l0 r0 l1 r1 s1 s2 *
      ∑ b0 : Fin 4, (∑ a0 : Fin 4, A s1 a0 a1 * E l0 r0 a0 b0) * B s2 b0 b1

private theorem exactEnv_succ_eq_stepMat (phi psi : SymMPS) (k : ℕ) (hk : k + 1 ≤ 14) :
    exactEnv phi psi (k + 1) hk =
      exactStepMat (exactEnv phi psi k (by omega)) (phi.left ⟨k, by omega⟩) (psi.left ⟨k, by omega⟩) := by
  funext l1 r1 a1 b1; rfl

private theorem exactStepMat_even_eq (E : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℤ)
    (A B : Bool → Fin 4 → Fin 4 → ℤ) (l1 r1 a1 b1 : Fin 4) :
    exactStepMat E A B l1 r1 a1 b1 =
      ∑ s1 : Bool, ∑ a0 : Fin 4,
        (∑ l0 : Fin 4, ∑ r0 : Fin 4, ∑ s2 : Bool,
          mpoW2 l0 r0 l1 r1 s1 s2 * (∑ b0 : Fin 4, E l0 r0 a0 b0 * B s2 b0 b1)) * A s1 a0 a1 := by
  unfold exactStepMat
  have h1 (l0 r0 : Fin 4) (s1 s2 : Bool) :
      mpoW2 l0 r0 l1 r1 s1 s2 * ∑ b0 : Fin 4, (∑ a0 : Fin 4, A s1 a0 a1 * E l0 r0 a0 b0) * B s2 b0 b1 =
      ∑ a0 : Fin 4, (mpoW2 l0 r0 l1 r1 s1 s2 * (∑ b0 : Fin 4, E l0 r0 a0 b0 * B s2 b0 b1)) * A s1 a0 a1 := by
    rw [Finset.mul_sum]
    conv_lhs => arg 2; ext b0; rw [Finset.sum_mul, Finset.mul_sum]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun a0 _ => ?_
    rw [Finset.mul_sum, Finset.sum_mul]
    exact Finset.sum_congr rfl fun b0 _ => by ring
  simp_rw [h1]
  conv_lhs => arg 2; ext l0; arg 2; ext r0; arg 2; ext s1; rw [Finset.sum_comm]
  conv_lhs => arg 2; ext l0; rw [Finset.sum_comm]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun s1 _ => ?_
  conv_lhs => arg 2; ext l0; rw [Finset.sum_comm]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun a0 _ => ?_
  rw [Finset.sum_mul]; refine Finset.sum_congr rfl fun l0 _ => ?_
  rw [Finset.sum_mul]; refine Finset.sum_congr rfl fun r0 _ => ?_
  rw [Finset.sum_mul]

private theorem exactStepMat_odd_eq (E : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℤ)
    (A B : Bool → Fin 4 → Fin 4 → ℤ) (l1 r1 a1 b1 : Fin 4) :
    exactStepMat E A B l1 r1 a1 b1 =
      ∑ s2 : Bool, ∑ b0 : Fin 4,
        (∑ l0 : Fin 4, ∑ r0 : Fin 4, ∑ s1 : Bool,
          mpoW2 l0 r0 l1 r1 s1 s2 * (∑ a0 : Fin 4, E l0 r0 a0 b0 * A s1 a0 a1)) * B s2 b0 b1 := by
  unfold exactStepMat
  have h1 (l0 r0 : Fin 4) (s1 s2 : Bool) :
      mpoW2 l0 r0 l1 r1 s1 s2 * ∑ b0 : Fin 4, (∑ a0 : Fin 4, A s1 a0 a1 * E l0 r0 a0 b0) * B s2 b0 b1 =
      ∑ b0 : Fin 4, (mpoW2 l0 r0 l1 r1 s1 s2 * (∑ a0 : Fin 4, E l0 r0 a0 b0 * A s1 a0 a1)) * B s2 b0 b1 := by
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun b0 _ => ?_
    rw [Finset.mul_sum, Finset.sum_mul, Finset.sum_mul, Finset.mul_sum]
    exact Finset.sum_congr rfl fun a0 _ => by ring
  simp_rw [h1]
  conv_lhs => arg 2; ext l0; arg 2; ext r0; rw [Finset.sum_comm]
  conv_lhs => arg 2; ext l0; rw [Finset.sum_comm]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun s2 _ => ?_
  conv_lhs => arg 2; ext l0; arg 2; ext r0; rw [Finset.sum_comm]
  conv_lhs => arg 2; ext l0; rw [Finset.sum_comm]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun b0 _ => ?_
  rw [Finset.sum_mul]; refine Finset.sum_congr rfl fun l0 _ => ?_
  rw [Finset.sum_mul]; refine Finset.sum_congr rfl fun r0 _ => ?_
  rw [Finset.sum_mul]

private theorem mpoW_sum_left (l1 : Fin 4) (s1 s2 : Bool) (G : Fin 4 → ℤ) :
    ∑ l0 : Fin 4, mpoW l0 l1 s1 s2 * G l0 =
      match l1.val, s1, s2 with
      | 0, false, false => G 0 | 0, true, true => G 0
      | 1, false, false => G 0
      | 2, false, true => G 1  | 2, true, false => -G 1
      | 3, false, false => G 2 + G 3 | 3, true, true => G 3
      | _, _, _ => 0 := by
  fin_cases l1 <;> cases s1 <;> cases s2 <;> simp [Fin.sum_univ_four, mpoW]

private theorem mpoW2_even_sum (l1 r1 : Fin 4) (s1 : Bool) (F : Fin 4 → Fin 4 → Bool → ℤ) :
    ∑ l0 : Fin 4, ∑ r0 : Fin 4, ∑ s2 : Bool, mpoW2 l0 r0 l1 r1 s1 s2 * F l0 r0 s2 =
      match l1.val, r1.val, s1 with
      | 0, 0, false => F 0 0 false | 0, 0, true => F 0 0 true
      | 0, 1, false => F 0 0 false
      | 0, 2, false => F 0 1 true  | 0, 2, true => -F 0 1 false
      | 0, 3, false => F 0 2 false + F 0 3 false | 0, 3, true => F 0 3 true
      | 1, 0, false => F 0 0 false | 1, 1, false => F 0 0 false
      | 1, 2, false => F 0 1 true
      | 1, 3, false => F 0 2 false + F 0 3 false
      | 2, 0, false => -F 1 0 true | 2, 0, true => F 1 0 false
      | 2, 1, true  => F 1 0 false
      | 2, 2, false => F 1 1 false | 2, 2, true => F 1 1 true
      | 2, 3, false => -F 1 3 true | 2, 3, true => F 1 2 false + F 1 3 false
      | 3, 0, false => F 2 0 false + F 3 0 false | 3, 0, true => F 3 0 true
      | 3, 1, false => F 2 0 false + F 3 0 false
      | 3, 2, false => F 2 1 true + F 3 1 true | 3, 2, true => -F 3 1 false
      | 3, 3, false => ((F 2 2 false + F 2 3 false) + F 3 2 false) + F 3 3 false | 3, 3, true => F 3 3 true
      | _, _, _ => 0 := by
  have hfac : (∑ l0 : Fin 4, ∑ r0 : Fin 4, ∑ s2 : Bool, mpoW2 l0 r0 l1 r1 s1 s2 * F l0 r0 s2) =
      ∑ sz : Bool, ∑ s2 : Bool, ∑ r0 : Fin 4, mpoW r0 r1 sz s2 * (∑ l0 : Fin 4, mpoW l0 l1 sz s1 * F l0 r0 s2) := by
    simp_rw [mpoW2_eq_sum, Finset.sum_mul]
    have h1 (l0 r0 : Fin 4) : (∑ s2 : Bool, ∑ sz : Bool, mpoW l0 l1 sz s1 * mpoW r0 r1 sz s2 * F l0 r0 s2) =
        ∑ sz : Bool, ∑ s2 : Bool, mpoW r0 r1 sz s2 * (mpoW l0 l1 sz s1 * F l0 r0 s2) := by
      rw [Finset.sum_comm]; exact Finset.sum_congr rfl fun _ _ => Finset.sum_congr rfl fun _ _ => by ring
    simp_rw [h1]
    conv_lhs => arg 2; ext l0; rw [Finset.sum_comm]
    rw [Finset.sum_comm]; refine Finset.sum_congr rfl fun sz _ => ?_
    conv_lhs => arg 2; ext l0; rw [Finset.sum_comm]
    rw [Finset.sum_comm]; refine Finset.sum_congr rfl fun s2 _ => ?_
    rw [Finset.sum_comm]; refine Finset.sum_congr rfl fun r0 _ => by rw [Finset.mul_sum]
  rw [hfac]; simp_rw [mpoW_sum_left]; simp only [Fintype.sum_bool]
  fin_cases l1 <;> fin_cases r1 <;> cases s1 <;> (simp only [neg_zero, neg_neg, zero_add, add_zero, add_assoc]; try omega)

private theorem mpoW2_odd_sum (l1 r1 : Fin 4) (s2 : Bool) (F : Fin 4 → Fin 4 → Bool → ℤ) :
    ∑ l0 : Fin 4, ∑ r0 : Fin 4, ∑ s1 : Bool, mpoW2 l0 r0 l1 r1 s1 s2 * F l0 r0 s1 =
      match l1.val, r1.val, s2 with
      | 0, 0, false => F 0 0 false | 0, 0, true => F 0 0 true
      | 0, 1, false => F 0 0 false
      | 0, 2, false => -F 0 1 true | 0, 2, true => F 0 1 false
      | 0, 3, false => F 0 2 false + F 0 3 false | 0, 3, true => F 0 3 true
      | 1, 0, false => F 0 0 false | 1, 1, false => F 0 0 false
      | 1, 2, true  => F 0 1 false
      | 1, 3, false => F 0 2 false + F 0 3 false
      | 2, 0, false => F 1 0 true  | 2, 0, true => -F 1 0 false
      | 2, 1, false => F 1 0 true
      | 2, 2, false => F 1 1 false | 2, 2, true => F 1 1 true
      | 2, 3, false => F 1 2 true + F 1 3 true | 2, 3, true => -F 1 3 false
      | 3, 0, false => F 2 0 false + F 3 0 false | 3, 0, true => F 3 0 true
      | 3, 1, false => F 2 0 false + F 3 0 false
      | 3, 2, false => -F 3 1 true | 3, 2, true => F 2 1 false + F 3 1 false
      | 3, 3, false => ((F 2 2 false + F 2 3 false) + F 3 2 false) + F 3 3 false | 3, 3, true => F 3 3 true
      | _, _, _ => 0 := by
  have hfac : (∑ l0 : Fin 4, ∑ r0 : Fin 4, ∑ s1 : Bool, mpoW2 l0 r0 l1 r1 s1 s2 * F l0 r0 s1) =
      ∑ sz : Bool, ∑ s1 : Bool, ∑ r0 : Fin 4, mpoW r0 r1 sz s2 * (∑ l0 : Fin 4, mpoW l0 l1 sz s1 * F l0 r0 s1) := by
    simp_rw [mpoW2_eq_sum, Finset.sum_mul]
    have h1 (l0 r0 : Fin 4) : (∑ s1 : Bool, ∑ sz : Bool, mpoW l0 l1 sz s1 * mpoW r0 r1 sz s2 * F l0 r0 s1) =
        ∑ sz : Bool, ∑ s1 : Bool, mpoW r0 r1 sz s2 * (mpoW l0 l1 sz s1 * F l0 r0 s1) := by
      rw [Finset.sum_comm]; exact Finset.sum_congr rfl fun _ _ => Finset.sum_congr rfl fun _ _ => by ring
    simp_rw [h1]
    conv_lhs => arg 2; ext l0; rw [Finset.sum_comm]
    rw [Finset.sum_comm]; refine Finset.sum_congr rfl fun sz _ => ?_
    conv_lhs => arg 2; ext l0; rw [Finset.sum_comm]
    rw [Finset.sum_comm]; refine Finset.sum_congr rfl fun s1 _ => ?_
    rw [Finset.sum_comm]; refine Finset.sum_congr rfl fun r0 _ => by rw [Finset.mul_sum]
  rw [hfac]; simp_rw [mpoW_sum_left]; simp only [Fintype.sum_bool]
  fin_cases l1 <;> fin_cases r1 <;> cases s2 <;> (simp only [neg_zero, neg_neg, zero_add, add_zero, add_assoc]; try omega)

private theorem isMatPackedW_lt_68 {W B : ℕ} {M : Fin 4 → Fin 4 → ℤ} {x : SMat}
    (h : IsMatPackedW W B M x) (hB : B < 2 ^ W) : x.p < 2 ^ (68 * W) ∧ x.n < 2 ^ (68 * W) := by
  rcases h with ⟨p, n, hp, hn, hb, _⟩
  have h1 : 16 * W ≤ 68 * W := by omega
  rw [hp, hn]
  exact ⟨lt_of_lt_of_le (packDigitsW_lt_pow fun i hi => by have := hb i hi; omega) (Nat.pow_le_pow_right (by decide) h1),
         lt_of_lt_of_le (packDigitsW_lt_pow fun i hi => by have := hb i hi; omega) (Nat.pow_le_pow_right (by decide) h1)⟩

private theorem isTPackedW_lt_76 {W B : ℕ} {T : Fin 4 → Fin 4 → ℤ} {x : SMat}
    (h : IsTPackedW W B T x) (hB : B < 2 ^ W) : x.p < 2 ^ (76 * W) ∧ x.n < 2 ^ (76 * W) := by
  rcases h with ⟨p, n, hp, hn, _, hb, _⟩
  have h1 : 64 * W ≤ 76 * W := by omega
  rw [hp, hn]
  exact ⟨lt_of_lt_of_le (packDigitsW_lt_pow fun i hi => by have := hb i hi; omega) (Nat.pow_le_pow_right (by decide) h1),
         lt_of_lt_of_le (packDigitsW_lt_pow fun i hi => by have := hb i hi; omega) (Nat.pow_le_pow_right (by decide) h1)⟩

private theorem isMatPackedW_eq_of_same {W B : ℕ} (hW : 0 < W) {M1 M2 : Fin 4 → Fin 4 → ℤ} {s : SMat}
    (h1 : IsMatPackedW W B M1 s) (h2 : IsMatPackedW W B M2 s) (hB : B < 2 ^ W) : M1 = M2 := by
  rcases h1 with ⟨p1, n1, hp1, hn1, hb1, he1⟩
  rcases h2 with ⟨p2, n2, hp2, hn2, hb2, he2⟩
  funext a b
  have hlt : a.val * 4 + b.val < 16 := by omega
  have hp : p1 (a.val * 4 + b.val) = p2 (a.val * 4 + b.val) := by
    have := congrArg (fun x => Nat.land (Nat.shiftRight x ((a.val * 4 + b.val) * W)) (2 ^ W - 1)) (hp1.symm.trans hp2)
    rwa [packDigitsW_digit hW (fun i hi => by have := hb1 i hi; omega) hlt,
         packDigitsW_digit hW (fun i hi => by have := hb2 i hi; omega) hlt] at this
  have hn : n1 (a.val * 4 + b.val) = n2 (a.val * 4 + b.val) := by
    have := congrArg (fun x => Nat.land (Nat.shiftRight x ((a.val * 4 + b.val) * W)) (2 ^ W - 1)) (hn1.symm.trans hn2)
    rwa [packDigitsW_digit hW (fun i hi => by have := hb1 i hi; omega) hlt,
         packDigitsW_digit hW (fun i hi => by have := hb2 i hi; omega) hlt] at this
  rw [← he1 a b, ← he2 a b, hp, hn]

private theorem step_arith (Be W : ℕ) (hfit : 128 * Be * 32768 * 32768 < 2 ^ W) :
    4 * Be < 2 ^ W ∧
    4 * (4 * Be) * 32768 < 2 ^ W ∧
    4 * (16 * Be * 32768) * 32768 < 2 ^ W ∧
    16 * Be * 32768 < 2 ^ W ∧
    Be < 2 ^ W ∧
    4 * (16 * Be * 32768) * 32768 ≤ 64 * Be * 32768 * 32768 ∧
    64 * Be * 32768 * 32768 + 64 * Be * 32768 * 32768 ≤ 128 * Be * 32768 * 32768 ∧
    64 * Be * 32768 * 32768 ≤ 128 * Be * 32768 * 32768 := by
  have h0 : 128 * Be * 32768 * 32768 = (128 * 32768 * 32768) * Be := by ring
  have h1 : 4 * (4 * Be) * 32768 = (16 * 32768) * Be := by ring
  have h2 : 4 * (16 * Be * 32768) * 32768 = (64 * 32768 * 32768) * Be := by ring
  have h3 : 16 * Be * 32768 = (16 * 32768) * Be := by ring
  have h4 : 64 * Be * 32768 * 32768 = (64 * 32768 * 32768) * Be := by ring
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · calc 4 * Be ≤ (128 * 32768 * 32768) * Be := Nat.mul_le_mul_right Be (by norm_num)
      _ = 128 * Be * 32768 * 32768 := h0.symm
      _ < 2 ^ W := hfit
  · calc 4 * (4 * Be) * 32768 = (16 * 32768) * Be := h1
      _ ≤ (128 * 32768 * 32768) * Be := Nat.mul_le_mul_right Be (by norm_num)
      _ = 128 * Be * 32768 * 32768 := h0.symm
      _ < 2 ^ W := hfit
  · calc 4 * (16 * Be * 32768) * 32768 = (64 * 32768 * 32768) * Be := h2
      _ ≤ (128 * 32768 * 32768) * Be := Nat.mul_le_mul_right Be (by norm_num)
      _ = 128 * Be * 32768 * 32768 := h0.symm
      _ < 2 ^ W := hfit
  · calc 16 * Be * 32768 = (16 * 32768) * Be := h3
      _ ≤ (128 * 32768 * 32768) * Be := Nat.mul_le_mul_right Be (by norm_num)
      _ = 128 * Be * 32768 * 32768 := h0.symm
      _ < 2 ^ W := hfit
  · calc Be = 1 * Be := (one_mul Be).symm
      _ ≤ (128 * 32768 * 32768) * Be := Nat.mul_le_mul_right Be (by norm_num)
      _ = 128 * Be * 32768 * 32768 := h0.symm
      _ < 2 ^ W := hfit
  · rw [h2, h4]
  · calc 64 * Be * 32768 * 32768 + 64 * Be * 32768 * 32768
        = (64 * 32768 * 32768 + 64 * 32768 * 32768) * Be := by rw [h4, ← add_mul]
      _ ≤ (128 * 32768 * 32768) * Be := Nat.mul_le_mul_right Be (by norm_num)
      _ = 128 * Be * 32768 * 32768 := h0.symm
  · calc 64 * Be * 32768 * 32768 = (64 * 32768 * 32768) * Be := h4
      _ ≤ (128 * 32768 * 32768) * Be := Nat.mul_le_mul_right Be (by norm_num)
      _ = 128 * Be * 32768 * 32768 := h0.symm

private theorem stepEven14_packed {W Be : ℕ} (hW : 0 < W) (hD : 32768 < 2 ^ W)
    {E : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℤ} {env : Env14}
    (henv : EnvPacked14 W Be false E env)
    {sa sb : SiteRaw}
    (hA0 : RawMatBounded sa.p0 sa.n0) (hA1 : RawMatBounded sa.p1 sa.n1)
    (hB0 : RawMatBounded sb.p0 sb.n0) (hB1 : RawMatBounded sb.p1 sb.n1)
    (hfit : 128 * Be * 32768 * 32768 < 2 ^ W) :
    EnvPacked14 W (128 * Be * 32768 * 32768) true
      (exactStepMat E (fun s => if s then decodeMat sa.p1 sa.n1 else decodeMat sa.p0 sa.n0)
                      (fun s => if s then decodeMat sb.p1 sb.n1 else decodeMat sb.p0 sb.n0))
      (stepEven14 (mkTier W) env (packBW W sb.p0 sb.n0) (packBW W sb.p1 sb.n1)
                                 (packAW W sa.p0 sa.n0) (packAW W sa.p1 sa.n1)) := by
  obtain ⟨h4Be, hfit1, hfit2, hT_lt, hBe_lt, h64, h128, h64_128⟩ := step_arith Be W hfit
  -- Extract individual state packings & equalities E 1 0 = E 0 1, E 1 1 = E 0 1
  have hE (l r : Fin 4) : IsMatPackedW W Be (E l r) (env.get l r) := by simpa using henv l r
  have h10_eq : E 1 0 = E 0 1 := isMatPackedW_eq_of_same hW (hE 1 0) (hE 0 1) hBe_lt
  have h11_eq : E 1 1 = E 0 1 := isMatPackedW_eq_of_same hW (hE 1 1) (hE 0 1) hBe_lt
  -- Combined inputs to batchMul1_7 (all bounded by 4*Be!)
  have he0  : IsMatPackedW W (4 * Be) (E 0 0) env.e0 := isMatPackedW_mono (hE 0 0) (by omega)
  have he1  : IsMatPackedW W (4 * Be) (E 0 1) env.e1 := isMatPackedW_mono (hE 0 1) (by omega)
  have he3  : IsMatPackedW W (4 * Be) (E 0 3) env.e3 := isMatPackedW_mono (hE 0 3) (by omega)
  have he7  : IsMatPackedW W (4 * Be) (E 1 3) env.e7 := isMatPackedW_mono (hE 1 3) (by omega)
  have he12 : IsMatPackedW W (4 * Be) (E 3 0) env.e12 := isMatPackedW_mono (hE 3 0) (by omega)
  have he13 : IsMatPackedW W (4 * Be) (E 3 1) env.e13 := isMatPackedW_mono (hE 3 1) (by omega)
  have he15 : IsMatPackedW W (4 * Be) (E 3 3) env.e15 := isMatPackedW_mono (hE 3 3) (by omega)
  have he23  : IsMatPackedW W (4 * Be) (fun a b => E 0 2 a b + E 0 3 a b) (smAdd env.e2 env.e3) :=
    isMatPackedW_mono (isMatPackedW_add (hE 0 2) (hE 0 3)) (by omega)
  have he67  : IsMatPackedW W (4 * Be) (fun a b => E 1 2 a b + E 1 3 a b) (smAdd env.e6 env.e7) :=
    isMatPackedW_mono (isMatPackedW_add (hE 1 2) (hE 1 3)) (by omega)
  have he812 : IsMatPackedW W (4 * Be) (fun a b => E 2 0 a b + E 3 0 a b) (smAdd env.e8 env.e12) :=
    isMatPackedW_mono (isMatPackedW_add (hE 2 0) (hE 3 0)) (by omega)
  have he913 : IsMatPackedW W (4 * Be) (fun a b => E 2 1 a b + E 3 1 a b) (smAdd env.e9 env.e13) :=
    isMatPackedW_mono (isMatPackedW_add (hE 2 1) (hE 3 1)) (by omega)
  have heSum : IsMatPackedW W (4 * Be) (fun a b => ((E 2 2 a b + E 2 3 a b) + E 3 2 a b) + E 3 3 a b)
      (smAdd (smAdd (smAdd env.e10 env.e11) env.e14) env.e15) :=
    isMatPackedW_mono (isMatPackedW_add (isMatPackedW_add (isMatPackedW_add (hE 2 2) (hE 2 3)) (hE 3 2)) (hE 3 3)) (by omega)
  -- Helper for batchMul1_7 preconditions
  have mkB1 {M : Fin 4 → Fin 4 → ℤ} {x : SMat} (hx : IsMatPackedW W (4 * Be) M x) {bp bn : ℕ} (hB : RawMatBounded bp bn) :
      x.p < 2 ^ (68 * W) ∧ x.n < 2 ^ (68 * W) ∧
      x.p * (packBW W bp bn).p + x.n * (packBW W bp bn).n < 2 ^ (68 * W) ∧
      x.p * (packBW W bp bn).n + x.n * (packBW W bp bn).p < 2 ^ (68 * W) := by
    have h1 := isMatPackedW_lt_68 hx h4Be
    have h2 := mul1W_raw_lt hW hx hB hD hfit1
    exact ⟨h1.1, h1.2, h2.1, h2.2⟩
  have hr0_eq := batchMul1_7_eq hW (b := packBW W sb.p0 sb.n0)
    (x0 := env.e0) (x1 := env.e1) (x2 := smAdd env.e2 env.e3) (x3 := smAdd env.e6 env.e7)
    (x4 := smAdd env.e8 env.e12) (x5 := env.e13) (x6 := smAdd (smAdd (smAdd env.e10 env.e11) env.e14) env.e15)
    (by intro x hx; simp only [List.mem_cons, List.not_mem_nil, or_false] at hx
        rcases hx with rfl | rfl | rfl | rfl | rfl | rfl | rfl
        · exact mkB1 he0 hB0
        · exact mkB1 he1 hB0
        · exact mkB1 he23 hB0
        · exact mkB1 he67 hB0
        · exact mkB1 he812 hB0
        · exact mkB1 he13 hB0
        · exact mkB1 heSum hB0)
  have hr1_eq := batchMul1_7_eq hW (b := packBW W sb.p1 sb.n1)
    (x0 := env.e0) (x1 := env.e1) (x2 := env.e3) (x3 := env.e7)
    (x4 := env.e12) (x5 := smAdd env.e9 env.e13) (x6 := env.e15)
    (by intro x hx; simp only [List.mem_cons, List.not_mem_nil, or_false] at hx
        rcases hx with rfl | rfl | rfl | rfl | rfl | rfl | rfl
        · exact mkB1 he0 hB1
        · exact mkB1 he1 hB1
        · exact mkB1 he3 hB1
        · exact mkB1 he7 hB1
        · exact mkB1 he12 hB1
        · exact mkB1 he913 hB1
        · exact mkB1 he15 hB1)
  -- Define T(l,r,s2,bp,a)
  let Bfn (s : Bool) := if s then decodeMat sb.p1 sb.n1 else decodeMat sb.p0 sb.n0
  let Afn (s : Bool) := if s then decodeMat sa.p1 sa.n1 else decodeMat sa.p0 sa.n0
  let T (l0 r0 : Fin 4) (s2 : Bool) (bp a : Fin 4) : ℤ := ∑ b0 : Fin 4, E l0 r0 a b0 * Bfn s2 b0 bp
  have h16 : 4 * (4 * Be) * 32768 = 16 * Be * 32768 := by ring
  have m1 {M : Fin 4 → Fin 4 → ℤ} {x : SMat} (hx : IsMatPackedW W (4 * Be) M x) {bp bn : ℕ} (hB : RawMatBounded bp bn) :
      IsTPackedW W (16 * Be * 32768) (fun bp' a => ∑ b : Fin 4, M a b * decodeMat bp bn b bp') (mul1W (mkTier W) x (packBW W bp bn)) :=
    h16 ▸ mul1W_correct hW hx hB hD hfit1
  have ht_0_0 := m1 he0 hB0; have ht_1_0 := m1 he1 hB0; have ht_23_0 := m1 he23 hB0; have ht_67_0 := m1 he67 hB0
  have ht_812_0 := m1 he812 hB0; have ht_13_0 := m1 he13 hB0; have ht_sum_0 := m1 heSum hB0
  have ht_0_1 := m1 he0 hB1; have ht_1_1 := m1 he1 hB1; have ht_3_1 := m1 he3 hB1; have ht_7_1 := m1 he7 hB1
  have ht_12_1 := m1 he12 hB1; have ht_913_1 := m1 he913 hB1; have ht_15_1 := m1 he15 hB1
  -- Helper for batchMul2_8 preconditions
  have mkB2 {M : Fin 4 → Fin 4 → ℤ} {x : SMat} (hx : IsTPackedW W (16 * Be * 32768) M x) {ap an : ℕ} (hA : RawMatBounded ap an) :
      x.p < 2 ^ (76 * W) ∧ x.n < 2 ^ (76 * W) ∧
      x.p * (packAW W ap an).p + x.n * (packAW W ap an).n < 2 ^ (76 * W) ∧
      x.p * (packAW W ap an).n + x.n * (packAW W ap an).p < 2 ^ (76 * W) := by
    have h1 := isTPackedW_lt_76 hx hT_lt
    have h2 := mul2W_raw_lt hW hx hA hD hfit2
    exact ⟨h1.1, h1.2, h2.1, h2.2⟩
  have hm0_eq := batchMul2_8_eq hW (a := packAW W sa.p0 sa.n0)
    (x0 := mul1W (mkTier W) env.e0 (packBW W sb.p0 sb.n0))
    (x1 := mul1W (mkTier W) env.e1 (packBW W sb.p1 sb.n1))
    (x2 := mul1W (mkTier W) (smAdd env.e2 env.e3) (packBW W sb.p0 sb.n0))
    (x3 := mul1W (mkTier W) env.e1 (packBW W sb.p0 sb.n0))
    (x4 := mul1W (mkTier W) env.e7 (packBW W sb.p1 sb.n1))
    (x5 := mul1W (mkTier W) (smAdd env.e8 env.e12) (packBW W sb.p0 sb.n0))
    (x6 := mul1W (mkTier W) (smAdd env.e9 env.e13) (packBW W sb.p1 sb.n1))
    (x7 := mul1W (mkTier W) (smAdd (smAdd (smAdd env.e10 env.e11) env.e14) env.e15) (packBW W sb.p0 sb.n0))
    (by intro x hx; simp only [List.mem_cons, List.not_mem_nil, or_false] at hx
        rcases hx with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl
        · exact mkB2 ht_0_0 hA0
        · exact mkB2 ht_1_1 hA0
        · exact mkB2 ht_23_0 hA0
        · exact mkB2 ht_1_0 hA0
        · exact mkB2 ht_7_1 hA0
        · exact mkB2 ht_812_0 hA0
        · exact mkB2 ht_913_1 hA0
        · exact mkB2 ht_sum_0 hA0)
  have hm1_eq := batchMul2_8_eq hW (a := packAW W sa.p1 sa.n1)
    (x0 := mul1W (mkTier W) env.e0 (packBW W sb.p1 sb.n1))
    (x1 := mul1W (mkTier W) env.e1 (packBW W sb.p0 sb.n0))
    (x2 := mul1W (mkTier W) env.e3 (packBW W sb.p1 sb.n1))
    (x3 := mul1W (mkTier W) env.e1 (packBW W sb.p1 sb.n1))
    (x4 := mul1W (mkTier W) (smAdd env.e6 env.e7) (packBW W sb.p0 sb.n0))
    (x5 := mul1W (mkTier W) env.e12 (packBW W sb.p1 sb.n1))
    (x6 := mul1W (mkTier W) env.e13 (packBW W sb.p0 sb.n0))
    (x7 := mul1W (mkTier W) env.e15 (packBW W sb.p1 sb.n1))
    (by intro x hx; simp only [List.mem_cons, List.not_mem_nil, or_false] at hx
        rcases hx with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl
        · exact mkB2 ht_0_1 hA1
        · exact mkB2 ht_1_0 hA1
        · exact mkB2 ht_3_1 hA1
        · exact mkB2 ht_1_1 hA1
        · exact mkB2 ht_67_0 hA1
        · exact mkB2 ht_12_1 hA1
        · exact mkB2 ht_13_0 hA1
        · exact mkB2 ht_15_1 hA1)
  have m2 {M : Fin 4 → Fin 4 → ℤ} {x : SMat} (hx : IsTPackedW W (16 * Be * 32768) M x) {ap an : ℕ} (hA : RawMatBounded ap an) :
      IsMatPackedW W (64 * Be * 32768 * 32768) (fun bp ap' => ∑ a : Fin 4, M bp a * decodeMat ap an a ap')
        (mul2W (mkTier W) x (packAW W ap an)) :=
    isMatPackedW_mono (mul2W_correct hW hx hA hD hfit2) h64
  have p00 := m2 ht_0_0 hA0; have p01 := m2 ht_1_1 hA0; have p02 := m2 ht_23_0 hA0; have p03 := m2 ht_1_0 hA0
  have p04 := m2 ht_7_1 hA0; have p05 := m2 ht_812_0 hA0; have p06 := m2 ht_913_1 hA0; have p07 := m2 ht_sum_0 hA0
  have p10 := m2 ht_0_1 hA1; have p11 := m2 ht_1_0 hA1; have p12 := m2 ht_3_1 hA1; have p13 := m2 ht_1_1 hA1
  have p14 := m2 ht_67_0 hA1; have p15 := m2 ht_12_1 hA1; have p16 := m2 ht_13_0 hA1; have p17 := m2 ht_15_1 hA1
  have hstep_eq (l1 r1 b1 a1 : Fin 4) :
      exactStepMat E Afn Bfn l1 r1 a1 b1 =
        (∑ a0 : Fin 4, (∑ l0 : Fin 4, ∑ r0 : Fin 4, ∑ s2 : Bool, mpoW2 l0 r0 l1 r1 false s2 * T l0 r0 s2 b1 a0) *
          decodeMat sa.p0 sa.n0 a0 a1) +
        (∑ a0 : Fin 4, (∑ l0 : Fin 4, ∑ r0 : Fin 4, ∑ s2 : Bool, mpoW2 l0 r0 l1 r1 true s2 * T l0 r0 s2 b1 a0) *
          decodeMat sa.p1 sa.n1 a0 a1) := by
    rw [exactStepMat_even_eq, Fintype.sum_bool, add_comm]; rfl
  -- Linear sum helpers for the 5 pre-summed inputs
  have hsum2 (M1 M2 : Fin 4 → Fin 4 → ℤ) (B : Fin 4 → Fin 4 → ℤ) (b1 a0 : Fin 4) :
      (∑ b0 : Fin 4, (M1 a0 b0 + M2 a0 b0) * B b0 b1) =
        (∑ b0 : Fin 4, M1 a0 b0 * B b0 b1) + (∑ b0 : Fin 4, M2 a0 b0 * B b0 b1) := by
    rw [← Finset.sum_add_distrib]; exact Finset.sum_congr rfl fun _ _ => by ring
  have hsum4 (M1 M2 M3 M4 : Fin 4 → Fin 4 → ℤ) (B : Fin 4 → Fin 4 → ℤ) (b1 a0 : Fin 4) :
      (∑ b0 : Fin 4, (((M1 a0 b0 + M2 a0 b0) + M3 a0 b0) + M4 a0 b0) * B b0 b1) =
        (((∑ b0 : Fin 4, M1 a0 b0 * B b0 b1) + (∑ b0 : Fin 4, M2 a0 b0 * B b0 b1)) +
         (∑ b0 : Fin 4, M3 a0 b0 * B b0 b1)) + (∑ b0 : Fin 4, M4 a0 b0 * B b0 b1) := by
    simp only [← Finset.sum_add_distrib]; exact Finset.sum_congr rfl fun _ _ => by ring
  unfold stepEven14; dsimp only
  rw [hr0_eq, hr1_eq]; dsimp only
  rw [hm0_eq, hm1_eq]; dsimp only
  intro l1 r1; simp only [ite_true]
  fin_cases l1 <;> fin_cases r1 <;> dsimp only [Env14.get]
  · refine isMatPackedW_congr (isMatPackedW_mono (isMatPackedW_add p00 p10) h128) rfl fun b1 a1 => by
      rw [hstep_eq]; simp_rw [mpoW2_even_sum]; dsimp only [T, Bfn]
      simp only [Bool.false_eq_true, ite_false, ite_true]
  · refine isMatPackedW_congr (isMatPackedW_mono p00 h64_128) rfl fun b1 a1 => by
      rw [hstep_eq]; simp_rw [mpoW2_even_sum]; dsimp only [T, Bfn]
      simp only [Bool.false_eq_true, ite_false, zero_mul, Finset.sum_const_zero, add_zero]
  · refine isMatPackedW_congr (isMatPackedW_mono (isMatPackedW_add p01 (isMatPackedW_neg p11)) h128) rfl fun b1 a1 => by
      rw [hstep_eq]; simp_rw [mpoW2_even_sum]; dsimp only [T, Bfn]
      simp only [Bool.false_eq_true, ite_false, ite_true, neg_mul, Finset.sum_neg_distrib]
  · refine isMatPackedW_congr (isMatPackedW_mono (isMatPackedW_add p02 p12) h128) rfl fun b1 a1 => by
      rw [hstep_eq]; simp_rw [mpoW2_even_sum]; dsimp only [T, Bfn]
      simp only [Bool.false_eq_true, ite_false, ite_true, hsum2]
  · refine isMatPackedW_congr (isMatPackedW_mono p00 h64_128) rfl fun b1 a1 => by
      rw [hstep_eq]; simp_rw [mpoW2_even_sum]; dsimp only [T, Bfn]
      simp only [Bool.false_eq_true, ite_false, zero_mul, Finset.sum_const_zero, add_zero]
  · refine isMatPackedW_congr (isMatPackedW_mono p00 h64_128) rfl fun b1 a1 => by
      rw [hstep_eq]; simp_rw [mpoW2_even_sum]; dsimp only [T, Bfn]
      simp only [Bool.false_eq_true, ite_false, zero_mul, Finset.sum_const_zero, add_zero]
  · refine isMatPackedW_congr (isMatPackedW_mono p01 h64_128) rfl fun b1 a1 => by
      rw [hstep_eq]; simp_rw [mpoW2_even_sum]; dsimp only [T, Bfn]
      simp only [ite_true, zero_mul, Finset.sum_const_zero, add_zero]
  · refine isMatPackedW_congr (isMatPackedW_mono p02 h64_128) rfl fun b1 a1 => by
      rw [hstep_eq]; simp_rw [mpoW2_even_sum]; dsimp only [T, Bfn]
      simp only [Bool.false_eq_true, ite_false, zero_mul, Finset.sum_const_zero, add_zero, hsum2]
  · refine isMatPackedW_congr (isMatPackedW_mono (isMatPackedW_add (isMatPackedW_neg p01) p11) h128) rfl fun b1 a1 => by
      rw [hstep_eq]; simp_rw [mpoW2_even_sum]; dsimp only [T, Bfn]
      simp only [h10_eq, Bool.false_eq_true, ite_false, ite_true, neg_mul, Finset.sum_neg_distrib]
  · refine isMatPackedW_congr (isMatPackedW_mono p11 h64_128) rfl fun b1 a1 => by
      rw [hstep_eq]; simp_rw [mpoW2_even_sum]; dsimp only [T, Bfn]
      simp only [h10_eq, Bool.false_eq_true, ite_false, zero_mul, Finset.sum_const_zero, zero_add]
  · refine isMatPackedW_congr (isMatPackedW_mono (isMatPackedW_add p03 p13) h128) rfl fun b1 a1 => by
      rw [hstep_eq]; simp_rw [mpoW2_even_sum]; dsimp only [T, Bfn]
      simp only [h11_eq, Bool.false_eq_true, ite_false, ite_true]
  · refine isMatPackedW_congr (isMatPackedW_mono (isMatPackedW_add (isMatPackedW_neg p04) p14) h128) rfl fun b1 a1 => by
      rw [hstep_eq]; simp_rw [mpoW2_even_sum]; dsimp only [T, Bfn]
      simp only [Bool.false_eq_true, ite_false, ite_true, neg_mul, Finset.sum_neg_distrib, hsum2]
  · refine isMatPackedW_congr (isMatPackedW_mono (isMatPackedW_add p05 p15) h128) rfl fun b1 a1 => by
      rw [hstep_eq]; simp_rw [mpoW2_even_sum]; dsimp only [T, Bfn]
      simp only [Bool.false_eq_true, ite_false, ite_true, hsum2]
  · refine isMatPackedW_congr (isMatPackedW_mono p05 h64_128) rfl fun b1 a1 => by
      rw [hstep_eq]; simp_rw [mpoW2_even_sum]; dsimp only [T, Bfn]
      simp only [Bool.false_eq_true, ite_false, zero_mul, Finset.sum_const_zero, add_zero, hsum2]
  · refine isMatPackedW_congr (isMatPackedW_mono (isMatPackedW_add p06 (isMatPackedW_neg p16)) h128) rfl fun b1 a1 => by
      rw [hstep_eq]; simp_rw [mpoW2_even_sum]; dsimp only [T, Bfn]
      simp only [Bool.false_eq_true, ite_false, ite_true, neg_mul, Finset.sum_neg_distrib, hsum2]
  · refine isMatPackedW_congr (isMatPackedW_mono (isMatPackedW_add p07 p17) h128) rfl fun b1 a1 => by
      rw [hstep_eq]; simp_rw [mpoW2_even_sum]; dsimp only [T, Bfn]
      simp only [Bool.false_eq_true, ite_false, ite_true, hsum4]

private theorem stepOdd14_packed {W Be : ℕ} (hW : 0 < W) (hD : 32768 < 2 ^ W)
    {E : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℤ} {env : Env14}
    (henv : EnvPacked14 W Be true E env)
    {sa sb : SiteRaw}
    (hA0 : RawMatBounded sa.p0 sa.n0) (hA1 : RawMatBounded sa.p1 sa.n1)
    (hB0 : RawMatBounded sb.p0 sb.n0) (hB1 : RawMatBounded sb.p1 sb.n1)
    (hfit : 128 * Be * 32768 * 32768 < 2 ^ W) :
    EnvPacked14 W (128 * Be * 32768 * 32768) false
      (exactStepMat E (fun s => if s then decodeMat sa.p1 sa.n1 else decodeMat sa.p0 sa.n0)
                      (fun s => if s then decodeMat sb.p1 sb.n1 else decodeMat sb.p0 sb.n0))
      (stepOdd14 (mkTier W) env (packBW W sa.p0 sa.n0) (packBW W sa.p1 sa.n1)
                                (packAW W sb.p0 sb.n0) (packAW W sb.p1 sb.n1)) := by
  obtain ⟨h4Be, hfit1, hfit2, hT_lt, hBe_lt, h64, h128, h64_128⟩ := step_arith Be W hfit
  have hE (l r : Fin 4) : IsMatPackedW W Be (fun b a => E l r a b) (env.get l r) := by simpa using henv l r
  have h10_eq : (fun b a => E 1 0 a b) = (fun b a => E 0 1 a b) := isMatPackedW_eq_of_same hW (hE 1 0) (hE 0 1) hBe_lt
  have h11_eq : (fun b a => E 1 1 a b) = (fun b a => E 0 1 a b) := isMatPackedW_eq_of_same hW (hE 1 1) (hE 0 1) hBe_lt
  have h10' : ∀ a b, E 1 0 a b = E 0 1 a b := fun a b => congrFun (congrFun h10_eq b) a
  have h11' : ∀ a b, E 1 1 a b = E 0 1 a b := fun a b => congrFun (congrFun h11_eq b) a
  have he0  : IsMatPackedW W (4 * Be) (fun b a => E 0 0 a b) env.e0 := isMatPackedW_mono (hE 0 0) (by omega)
  have he1  : IsMatPackedW W (4 * Be) (fun b a => E 0 1 a b) env.e1 := isMatPackedW_mono (hE 0 1) (by omega)
  have he3  : IsMatPackedW W (4 * Be) (fun b a => E 0 3 a b) env.e3 := isMatPackedW_mono (hE 0 3) (by omega)
  have he7  : IsMatPackedW W (4 * Be) (fun b a => E 1 3 a b) env.e7 := isMatPackedW_mono (hE 1 3) (by omega)
  have he12 : IsMatPackedW W (4 * Be) (fun b a => E 3 0 a b) env.e12 := isMatPackedW_mono (hE 3 0) (by omega)
  have he13 : IsMatPackedW W (4 * Be) (fun b a => E 3 1 a b) env.e13 := isMatPackedW_mono (hE 3 1) (by omega)
  have he15 : IsMatPackedW W (4 * Be) (fun b a => E 3 3 a b) env.e15 := isMatPackedW_mono (hE 3 3) (by omega)
  have he23  : IsMatPackedW W (4 * Be) (fun b a => E 0 2 a b + E 0 3 a b) (smAdd env.e2 env.e3) :=
    isMatPackedW_mono (isMatPackedW_add (hE 0 2) (hE 0 3)) (by omega)
  have he67  : IsMatPackedW W (4 * Be) (fun b a => E 1 2 a b + E 1 3 a b) (smAdd env.e6 env.e7) :=
    isMatPackedW_mono (isMatPackedW_add (hE 1 2) (hE 1 3)) (by omega)
  have he812 : IsMatPackedW W (4 * Be) (fun b a => E 2 0 a b + E 3 0 a b) (smAdd env.e8 env.e12) :=
    isMatPackedW_mono (isMatPackedW_add (hE 2 0) (hE 3 0)) (by omega)
  have he913 : IsMatPackedW W (4 * Be) (fun b a => E 2 1 a b + E 3 1 a b) (smAdd env.e9 env.e13) :=
    isMatPackedW_mono (isMatPackedW_add (hE 2 1) (hE 3 1)) (by omega)
  have heSum : IsMatPackedW W (4 * Be) (fun b a => ((E 2 2 a b + E 2 3 a b) + E 3 2 a b) + E 3 3 a b)
      (smAdd (smAdd (smAdd env.e10 env.e11) env.e14) env.e15) :=
    isMatPackedW_mono (isMatPackedW_add (isMatPackedW_add (isMatPackedW_add (hE 2 2) (hE 2 3)) (hE 3 2)) (hE 3 3)) (by omega)
  have mkB1 {M : Fin 4 → Fin 4 → ℤ} {x : SMat} (hx : IsMatPackedW W (4 * Be) M x) {ap an : ℕ} (hA : RawMatBounded ap an) :
      x.p < 2 ^ (68 * W) ∧ x.n < 2 ^ (68 * W) ∧
      x.p * (packBW W ap an).p + x.n * (packBW W ap an).n < 2 ^ (68 * W) ∧
      x.p * (packBW W ap an).n + x.n * (packBW W ap an).p < 2 ^ (68 * W) := by
    have h1 := isMatPackedW_lt_68 hx h4Be
    have h2 := mul1W_raw_lt hW hx hA hD hfit1
    exact ⟨h1.1, h1.2, h2.1, h2.2⟩
  have hr0_eq := batchMul1_7_eq hW (b := packBW W sa.p0 sa.n0)
    (x0 := env.e0) (x1 := env.e1) (x2 := smAdd env.e2 env.e3) (x3 := env.e7)
    (x4 := smAdd env.e8 env.e12) (x5 := smAdd env.e9 env.e13) (x6 := smAdd (smAdd (smAdd env.e10 env.e11) env.e14) env.e15)
    (by intro x hx; simp only [List.mem_cons, List.not_mem_nil, or_false] at hx
        rcases hx with rfl | rfl | rfl | rfl | rfl | rfl | rfl
        · exact mkB1 he0 hA0
        · exact mkB1 he1 hA0
        · exact mkB1 he23 hA0
        · exact mkB1 he7 hA0
        · exact mkB1 he812 hA0
        · exact mkB1 he913 hA0
        · exact mkB1 heSum hA0)
  have hr1_eq := batchMul1_7_eq hW (b := packBW W sa.p1 sa.n1)
    (x0 := env.e0) (x1 := env.e1) (x2 := env.e3) (x3 := smAdd env.e6 env.e7)
    (x4 := env.e12) (x5 := env.e13) (x6 := env.e15)
    (by intro x hx; simp only [List.mem_cons, List.not_mem_nil, or_false] at hx
        rcases hx with rfl | rfl | rfl | rfl | rfl | rfl | rfl
        · exact mkB1 he0 hA1
        · exact mkB1 he1 hA1
        · exact mkB1 he3 hA1
        · exact mkB1 he67 hA1
        · exact mkB1 he12 hA1
        · exact mkB1 he13 hA1
        · exact mkB1 he15 hA1)
  let Bfn (s : Bool) := if s then decodeMat sb.p1 sb.n1 else decodeMat sb.p0 sb.n0
  let Afn (s : Bool) := if s then decodeMat sa.p1 sa.n1 else decodeMat sa.p0 sa.n0
  let T (l0 r0 : Fin 4) (s1 : Bool) (a1 b0 : Fin 4) : ℤ := ∑ a0 : Fin 4, E l0 r0 a0 b0 * Afn s1 a0 a1
  have h16 : 4 * (4 * Be) * 32768 = 16 * Be * 32768 := by ring
  have m1 {M : Fin 4 → Fin 4 → ℤ} {x : SMat} (hx : IsMatPackedW W (4 * Be) M x) {ap an : ℕ} (hA : RawMatBounded ap an) :
      IsTPackedW W (16 * Be * 32768) (fun a1 b0 => ∑ a0 : Fin 4, M b0 a0 * decodeMat ap an a0 a1) (mul1W (mkTier W) x (packBW W ap an)) :=
    h16 ▸ mul1W_correct hW hx hA hD hfit1
  have ht_0_0 := m1 he0 hA0; have ht_1_0 := m1 he1 hA0; have ht_23_0 := m1 he23 hA0; have ht_7_0 := m1 he7 hA0
  have ht_812_0 := m1 he812 hA0; have ht_913_0 := m1 he913 hA0; have ht_sum_0 := m1 heSum hA0
  have ht_0_1 := m1 he0 hA1; have ht_1_1 := m1 he1 hA1; have ht_3_1 := m1 he3 hA1; have ht_67_1 := m1 he67 hA1
  have ht_12_1 := m1 he12 hA1; have ht_13_1 := m1 he13 hA1; have ht_15_1 := m1 he15 hA1
  have mkB2 {M : Fin 4 → Fin 4 → ℤ} {x : SMat} (hx : IsTPackedW W (16 * Be * 32768) M x) {bp bn : ℕ} (hB : RawMatBounded bp bn) :
      x.p < 2 ^ (76 * W) ∧ x.n < 2 ^ (76 * W) ∧
      x.p * (packAW W bp bn).p + x.n * (packAW W bp bn).n < 2 ^ (76 * W) ∧
      x.p * (packAW W bp bn).n + x.n * (packAW W bp bn).p < 2 ^ (76 * W) := by
    have h1 := isTPackedW_lt_76 hx hT_lt
    have h2 := mul2W_raw_lt hW hx hB hD hfit2
    exact ⟨h1.1, h1.2, h2.1, h2.2⟩
  have hm0_eq := batchMul2_8_eq hW (a := packAW W sb.p0 sb.n0)
    (x0 := mul1W (mkTier W) env.e0 (packBW W sa.p0 sa.n0))
    (x1 := mul1W (mkTier W) env.e1 (packBW W sa.p1 sa.n1))
    (x2 := mul1W (mkTier W) (smAdd env.e2 env.e3) (packBW W sa.p0 sa.n0))
    (x3 := mul1W (mkTier W) env.e1 (packBW W sa.p0 sa.n0))
    (x4 := mul1W (mkTier W) (smAdd env.e6 env.e7) (packBW W sa.p1 sa.n1))
    (x5 := mul1W (mkTier W) (smAdd env.e8 env.e12) (packBW W sa.p0 sa.n0))
    (x6 := mul1W (mkTier W) env.e13 (packBW W sa.p1 sa.n1))
    (x7 := mul1W (mkTier W) (smAdd (smAdd (smAdd env.e10 env.e11) env.e14) env.e15) (packBW W sa.p0 sa.n0))
    (by intro x hx; simp only [List.mem_cons, List.not_mem_nil, or_false] at hx
        rcases hx with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl
        · exact mkB2 ht_0_0 hB0
        · exact mkB2 ht_1_1 hB0
        · exact mkB2 ht_23_0 hB0
        · exact mkB2 ht_1_0 hB0
        · exact mkB2 ht_67_1 hB0
        · exact mkB2 ht_812_0 hB0
        · exact mkB2 ht_13_1 hB0
        · exact mkB2 ht_sum_0 hB0)
  have hm1_eq := batchMul2_8_eq hW (a := packAW W sb.p1 sb.n1)
    (x0 := mul1W (mkTier W) env.e0 (packBW W sa.p1 sa.n1))
    (x1 := mul1W (mkTier W) env.e1 (packBW W sa.p0 sa.n0))
    (x2 := mul1W (mkTier W) env.e3 (packBW W sa.p1 sa.n1))
    (x3 := mul1W (mkTier W) env.e1 (packBW W sa.p1 sa.n1))
    (x4 := mul1W (mkTier W) env.e7 (packBW W sa.p0 sa.n0))
    (x5 := mul1W (mkTier W) env.e12 (packBW W sa.p1 sa.n1))
    (x6 := mul1W (mkTier W) (smAdd env.e9 env.e13) (packBW W sa.p0 sa.n0))
    (x7 := mul1W (mkTier W) env.e15 (packBW W sa.p1 sa.n1))
    (by intro x hx; simp only [List.mem_cons, List.not_mem_nil, or_false] at hx
        rcases hx with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl
        · exact mkB2 ht_0_1 hB1
        · exact mkB2 ht_1_0 hB1
        · exact mkB2 ht_3_1 hB1
        · exact mkB2 ht_1_1 hB1
        · exact mkB2 ht_7_0 hB1
        · exact mkB2 ht_12_1 hB1
        · exact mkB2 ht_913_0 hB1
        · exact mkB2 ht_15_1 hB1)
  have m2 {M : Fin 4 → Fin 4 → ℤ} {x : SMat} (hx : IsTPackedW W (16 * Be * 32768) M x) {bp bn : ℕ} (hB : RawMatBounded bp bn) :
      IsMatPackedW W (64 * Be * 32768 * 32768) (fun a1 b1 => ∑ b0 : Fin 4, M a1 b0 * decodeMat bp bn b0 b1)
        (mul2W (mkTier W) x (packAW W bp bn)) :=
    isMatPackedW_mono (mul2W_correct hW hx hB hD hfit2) h64
  have p00 := m2 ht_0_0 hB0; have p01 := m2 ht_1_1 hB0; have p02 := m2 ht_23_0 hB0; have p03 := m2 ht_1_0 hB0
  have p04 := m2 ht_67_1 hB0; have p05 := m2 ht_812_0 hB0; have p06 := m2 ht_13_1 hB0; have p07 := m2 ht_sum_0 hB0
  have p10 := m2 ht_0_1 hB1; have p11 := m2 ht_1_0 hB1; have p12 := m2 ht_3_1 hB1; have p13 := m2 ht_1_1 hB1
  have p14 := m2 ht_7_0 hB1; have p15 := m2 ht_12_1 hB1; have p16 := m2 ht_913_0 hB1; have p17 := m2 ht_15_1 hB1
  have hstep_eq (l1 r1 a1 b1 : Fin 4) :
      exactStepMat E Afn Bfn l1 r1 a1 b1 =
        (∑ b0 : Fin 4, (∑ l0 : Fin 4, ∑ r0 : Fin 4, ∑ s1 : Bool, mpoW2 l0 r0 l1 r1 s1 false * T l0 r0 s1 a1 b0) *
          decodeMat sb.p0 sb.n0 b0 b1) +
        (∑ b0 : Fin 4, (∑ l0 : Fin 4, ∑ r0 : Fin 4, ∑ s1 : Bool, mpoW2 l0 r0 l1 r1 s1 true * T l0 r0 s1 a1 b0) *
          decodeMat sb.p1 sb.n1 b0 b1) := by
    rw [exactStepMat_odd_eq, Fintype.sum_bool, add_comm]; rfl
  have hsum2 (M1 M2 : Fin 4 → Fin 4 → ℤ) (A : Fin 4 → Fin 4 → ℤ) (a1 b0 : Fin 4) :
      (∑ a0 : Fin 4, (M1 a0 b0 + M2 a0 b0) * A a0 a1) =
        (∑ a0 : Fin 4, M1 a0 b0 * A a0 a1) + (∑ a0 : Fin 4, M2 a0 b0 * A a0 a1) := by
    rw [← Finset.sum_add_distrib]; exact Finset.sum_congr rfl fun _ _ => by ring
  have hsum4 (M1 M2 M3 M4 : Fin 4 → Fin 4 → ℤ) (A : Fin 4 → Fin 4 → ℤ) (a1 b0 : Fin 4) :
      (∑ a0 : Fin 4, (((M1 a0 b0 + M2 a0 b0) + M3 a0 b0) + M4 a0 b0) * A a0 a1) =
        (((∑ a0 : Fin 4, M1 a0 b0 * A a0 a1) + (∑ a0 : Fin 4, M2 a0 b0 * A a0 a1)) +
         (∑ a0 : Fin 4, M3 a0 b0 * A a0 a1)) + (∑ a0 : Fin 4, M4 a0 b0 * A a0 a1) := by
    simp only [← Finset.sum_add_distrib]; exact Finset.sum_congr rfl fun _ _ => by ring
  unfold stepOdd14; dsimp only
  rw [hr0_eq, hr1_eq]; dsimp only
  rw [hm0_eq, hm1_eq]; dsimp only
  intro l1 r1; simp only [Bool.false_eq_true, ite_false]
  fin_cases l1 <;> fin_cases r1 <;> dsimp only [Env14.get]
  · refine isMatPackedW_congr (isMatPackedW_mono (isMatPackedW_add p00 p10) h128) rfl fun a1 b1 => by
      rw [hstep_eq]; simp_rw [mpoW2_odd_sum]; dsimp only [T, Afn]
      simp only [Bool.false_eq_true, ite_false, ite_true]
  · refine isMatPackedW_congr (isMatPackedW_mono p00 h64_128) rfl fun a1 b1 => by
      rw [hstep_eq]; simp_rw [mpoW2_odd_sum]; dsimp only [T, Afn]
      simp only [Bool.false_eq_true, ite_false, zero_mul, Finset.sum_const_zero, add_zero]
  · refine isMatPackedW_congr (isMatPackedW_mono (isMatPackedW_add (isMatPackedW_neg p01) p11) h128) rfl fun a1 b1 => by
      rw [hstep_eq]; simp_rw [mpoW2_odd_sum]; dsimp only [T, Afn]
      simp only [Bool.false_eq_true, ite_false, ite_true, neg_mul, Finset.sum_neg_distrib]
  · refine isMatPackedW_congr (isMatPackedW_mono (isMatPackedW_add p02 p12) h128) rfl fun a1 b1 => by
      rw [hstep_eq]; simp_rw [mpoW2_odd_sum]; dsimp only [T, Afn]
      simp only [Bool.false_eq_true, ite_false, ite_true, hsum2]
  · refine isMatPackedW_congr (isMatPackedW_mono p00 h64_128) rfl fun a1 b1 => by
      rw [hstep_eq]; simp_rw [mpoW2_odd_sum]; dsimp only [T, Afn]
      simp only [Bool.false_eq_true, ite_false, zero_mul, Finset.sum_const_zero, add_zero]
  · refine isMatPackedW_congr (isMatPackedW_mono p00 h64_128) rfl fun a1 b1 => by
      rw [hstep_eq]; simp_rw [mpoW2_odd_sum]; dsimp only [T, Afn]
      simp only [Bool.false_eq_true, ite_false, zero_mul, Finset.sum_const_zero, add_zero]
  · refine isMatPackedW_congr (isMatPackedW_mono p11 h64_128) rfl fun a1 b1 => by
      rw [hstep_eq]; simp_rw [mpoW2_odd_sum]; dsimp only [T, Afn]
      simp only [Bool.false_eq_true, ite_false, zero_mul, Finset.sum_const_zero, zero_add]
  · refine isMatPackedW_congr (isMatPackedW_mono p02 h64_128) rfl fun a1 b1 => by
      rw [hstep_eq]; simp_rw [mpoW2_odd_sum]; dsimp only [T, Afn]
      simp only [Bool.false_eq_true, ite_false, zero_mul, Finset.sum_const_zero, add_zero, hsum2]
  · refine isMatPackedW_congr (isMatPackedW_mono (isMatPackedW_add p01 (isMatPackedW_neg p11)) h128) rfl fun a1 b1 => by
      rw [hstep_eq]; simp_rw [mpoW2_odd_sum]; dsimp only [T, Afn]
      simp only [h10', Bool.false_eq_true, ite_false, ite_true, neg_mul, Finset.sum_neg_distrib]
  · refine isMatPackedW_congr (isMatPackedW_mono p01 h64_128) rfl fun a1 b1 => by
      rw [hstep_eq]; simp_rw [mpoW2_odd_sum]; dsimp only [T, Afn]
      simp only [h10', ite_true, zero_mul, Finset.sum_const_zero, add_zero]
  · refine isMatPackedW_congr (isMatPackedW_mono (isMatPackedW_add p03 p13) h128) rfl fun a1 b1 => by
      rw [hstep_eq]; simp_rw [mpoW2_odd_sum]; dsimp only [T, Afn]
      simp only [h11', Bool.false_eq_true, ite_false, ite_true]
  · refine isMatPackedW_congr (isMatPackedW_mono (isMatPackedW_add p04 (isMatPackedW_neg p14)) h128) rfl fun a1 b1 => by
      rw [hstep_eq]; simp_rw [mpoW2_odd_sum]; dsimp only [T, Afn]
      simp only [Bool.false_eq_true, ite_false, ite_true, neg_mul, Finset.sum_neg_distrib, hsum2]
  · refine isMatPackedW_congr (isMatPackedW_mono (isMatPackedW_add p05 p15) h128) rfl fun a1 b1 => by
      rw [hstep_eq]; simp_rw [mpoW2_odd_sum]; dsimp only [T, Afn]
      simp only [Bool.false_eq_true, ite_false, ite_true, hsum2]
  · refine isMatPackedW_congr (isMatPackedW_mono p05 h64_128) rfl fun a1 b1 => by
      rw [hstep_eq]; simp_rw [mpoW2_odd_sum]; dsimp only [T, Afn]
      simp only [Bool.false_eq_true, ite_false, zero_mul, Finset.sum_const_zero, add_zero, hsum2]
  · refine isMatPackedW_congr (isMatPackedW_mono (isMatPackedW_add (isMatPackedW_neg p06) p16) h128) rfl fun a1 b1 => by
      rw [hstep_eq]; simp_rw [mpoW2_odd_sum]; dsimp only [T, Afn]
      simp only [Bool.false_eq_true, ite_false, ite_true, neg_mul, Finset.sum_neg_distrib, hsum2]
  · refine isMatPackedW_congr (isMatPackedW_mono (isMatPackedW_add p07 p17) h128) rfl fun a1 b1 => by
      rw [hstep_eq]; simp_rw [mpoW2_odd_sum]; dsimp only [T, Afn]
      simp only [Bool.false_eq_true, ite_false, ite_true, hsum4]

-- Exact center-site trace identity: `exactStepMat` paired with `L` via `∑ a b, E15 a b * L a b` = `exactEvalFromEnv`!
private theorem frob_stepMat_eq_sum (L : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℤ)
    (A B : Bool → Fin 4 → Fin 4 → ℤ) (l1 r1 : Fin 4) (R : Fin 4 → Fin 4 → ℤ) :
    (∑ b1 : Fin 4, ∑ a1 : Fin 4, exactStepMat L A B l1 r1 a1 b1 * R a1 b1) =
      ∑ l0 : Fin 4, ∑ r0 : Fin 4, ∑ s1 : Bool, ∑ s2 : Bool,
        mpoW2 l0 r0 l1 r1 s1 s2 * centerTrace (A s1) (L l0 r0) (B s2) R := by
  unfold exactStepMat centerTrace
  have h1 (b1 a1 : Fin 4) :
      (∑ l0 : Fin 4, ∑ r0 : Fin 4, ∑ s1 : Bool, ∑ s2 : Bool,
        mpoW2 l0 r0 l1 r1 s1 s2 * ∑ b0 : Fin 4, (∑ a0 : Fin 4, A s1 a0 a1 * L l0 r0 a0 b0) * B s2 b0 b1) * R a1 b1 =
      ∑ l0 : Fin 4, ∑ r0 : Fin 4, ∑ s1 : Bool, ∑ s2 : Bool,
        mpoW2 l0 r0 l1 r1 s1 s2 * ∑ a0 : Fin 4, ∑ b0 : Fin 4,
          L l0 r0 a0 b0 * A s1 a0 a1 * B s2 b0 b1 * R a1 b1 := by
    rw [Finset.sum_mul]; refine Finset.sum_congr rfl fun l0 _ => ?_
    rw [Finset.sum_mul]; refine Finset.sum_congr rfl fun r0 _ => ?_
    rw [Finset.sum_mul]; refine Finset.sum_congr rfl fun s1 _ => ?_
    rw [Finset.sum_mul]; refine Finset.sum_congr rfl fun s2 _ => ?_
    rw [mul_assoc, Finset.sum_mul]
    congr 1
    conv_lhs => arg 2; ext b0; rw [Finset.sum_mul, Finset.sum_mul]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun a0 _ => Finset.sum_congr rfl fun b0 _ => by ring
  simp_rw [h1]
  -- Move b1, a1 inside l0, r0, s1, s2, a0, b0
  conv_lhs =>
    arg 2; ext b1
    rw [Finset.sum_comm]; arg 2; ext l0; rw [Finset.sum_comm]
    arg 2; ext r0; rw [Finset.sum_comm]; arg 2; ext s1; rw [Finset.sum_comm]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun l0 _ => ?_
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun r0 _ => ?_
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun s1 _ => ?_
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun s2 _ => ?_
  conv_lhs => arg 2; ext b1; rw [← Finset.mul_sum]
  rw [← Finset.mul_sum]; congr 1
  conv_lhs => arg 2; ext b1; rw [Finset.sum_comm]; arg 2; ext a0; rw [Finset.sum_comm]
  rw [Finset.sum_comm]; refine Finset.sum_congr rfl fun a0 _ => ?_
  rw [Finset.sum_comm]; refine Finset.sum_congr rfl fun b0 _ => ?_
  rw [Finset.sum_comm]

private theorem fastEvalEnv14_packed (phi psi : RawMPS)
    (hphi : RawMPSBounded phi) (hpsi : RawMPSBounded psi) :
    EnvPacked14 560 ((2 ^ 37) ^ 14) false (exactEnv phi.toSymMPS psi.toSymMPS 14 le_rfl)
      (fastEvalEnv14 (packSnap phi) (packSnap psi)) := by
  have hC : (128 * 32768 * 32768 : ℕ) = 2 ^ 37 := by norm_num
  have hrew (j : ℕ) : 128 * (2 ^ 37) ^ j * 32768 * 32768 = (2 ^ 37) ^ (j + 1) := by
    calc 128 * (2 ^ 37) ^ j * 32768 * 32768 = (2 ^ 37) ^ j * (128 * 32768 * 32768) := by ring
      _ = (2 ^ 37) ^ j * 2 ^ 37 := by rw [hC]
      _ = (2 ^ 37) ^ (j + 1) := by ring
  have hpow (a b : ℕ) (h : 37 * a < b) : (2 ^ 37) ^ a < 2 ^ b := by
    rw [← pow_mul]; exact Nat.pow_lt_pow_right (by decide) h
  have hD (W : ℕ) (h : 15 < W) : 32768 < 2 ^ W := by
    have : (32768 : ℕ) = 2 ^ 15 := by norm_num
    rw [this]; exact Nat.pow_lt_pow_right (by decide) h
  have hstep_b (j W : ℕ) (h : 37 * (j + 1) < W) : 128 * (2 ^ 37) ^ j * 32768 * 32768 < 2 ^ W := by
    rw [hrew j]; exact hpow (j + 1) W h
  let P := phi.toSymMPS
  let Q := psi.toSymMPS
  have hstE (k W : ℕ) (hk : k + 1 ≤ 14) (hW : 0 < W) (hDW : 32768 < 2 ^ W) (hfit : 37 * (k + 1) < W)
      {env : Env14} (henv : EnvPacked14 W ((2 ^ 37) ^ k) false (exactEnv P Q k (by omega)) env) :
      EnvPacked14 W ((2 ^ 37) ^ (k + 1)) true (exactEnv P Q (k + 1) hk)
        (stepEven14 (mkTier W) env
          (packBW W (psi.getSite ⟨k, by omega⟩).p0 (psi.getSite ⟨k, by omega⟩).n0)
          (packBW W (psi.getSite ⟨k, by omega⟩).p1 (psi.getSite ⟨k, by omega⟩).n1)
          (packAW W (phi.getSite ⟨k, by omega⟩).p0 (phi.getSite ⟨k, by omega⟩).n0)
          (packAW W (phi.getSite ⟨k, by omega⟩).p1 (phi.getSite ⟨k, by omega⟩).n1)) := by
    rw [exactEnv_succ_eq_stepMat]
    have h := stepEven14_packed hW hDW henv
      (hphi.1 ⟨k, by omega⟩).1 (hphi.1 ⟨k, by omega⟩).2
      (hpsi.1 ⟨k, by omega⟩).1 (hpsi.1 ⟨k, by omega⟩).2 (hstep_b k W hfit)
    rwa [hrew k] at h
  have hstO (k W : ℕ) (hk : k + 1 ≤ 14) (hW : 0 < W) (hDW : 32768 < 2 ^ W) (hfit : 37 * (k + 1) < W)
      {env : Env14} (henv : EnvPacked14 W ((2 ^ 37) ^ k) true (exactEnv P Q k (by omega)) env) :
      EnvPacked14 W ((2 ^ 37) ^ (k + 1)) false (exactEnv P Q (k + 1) hk)
        (stepOdd14 (mkTier W) env
          (packBW W (phi.getSite ⟨k, by omega⟩).p0 (phi.getSite ⟨k, by omega⟩).n0)
          (packBW W (phi.getSite ⟨k, by omega⟩).p1 (phi.getSite ⟨k, by omega⟩).n1)
          (packAW W (psi.getSite ⟨k, by omega⟩).p0 (psi.getSite ⟨k, by omega⟩).n0)
          (packAW W (psi.getSite ⟨k, by omega⟩).p1 (psi.getSite ⟨k, by omega⟩).n1)) := by
    rw [exactEnv_succ_eq_stepMat]
    have h := stepOdd14_packed hW hDW henv
      (hphi.1 ⟨k, by omega⟩).1 (hphi.1 ⟨k, by omega⟩).2
      (hpsi.1 ⟨k, by omega⟩).1 (hpsi.1 ⟨k, by omega⟩).2 (hstep_b k W hfit)
    rwa [hrew k] at h
  have h1 := hstE 0 128 (by decide) (by decide) (hD 128 (by decide)) (by decide) (initEnv14_packed 128 P Q)
  have h2 := hstO 1 128 (by decide) (by decide) (hD 128 (by decide)) (by decide) h1
  have h3 := hstE 2 128 (by decide) (by decide) (hD 128 (by decide)) (by decide) h2
  have h3' := repackEnv14_packed (W1 := 128) (W2 := 256) (by decide) (by decide) h3 (hpow 3 128 (by decide)) (hpow 3 256 (by decide))
  have h4 := hstO 3 256 (by decide) (by decide) (hD 256 (by decide)) (by decide) h3'
  have h5 := hstE 4 256 (by decide) (by decide) (hD 256 (by decide)) (by decide) h4
  have h6 := hstO 5 256 (by decide) (by decide) (hD 256 (by decide)) (by decide) h5
  have h6' := repackEnv14_packed (W1 := 256) (W2 := 352) (by decide) (by decide) h6 (hpow 6 256 (by decide)) (hpow 6 352 (by decide))
  have h7 := hstE 6 352 (by decide) (by decide) (hD 352 (by decide)) (by decide) h6'
  have h8 := hstO 7 352 (by decide) (by decide) (hD 352 (by decide)) (by decide) h7
  have h9 := hstE 8 352 (by decide) (by decide) (hD 352 (by decide)) (by decide) h8
  have h9' := repackEnv14_packed (W1 := 352) (W2 := 456) (by decide) (by decide) h9 (hpow 9 352 (by decide)) (hpow 9 456 (by decide))
  have h10 := hstO 9 456 (by decide) (by decide) (hD 456 (by decide)) (by decide) h9'
  have h11 := hstE 10 456 (by decide) (by decide) (hD 456 (by decide)) (by decide) h10
  have h12 := hstO 11 456 (by decide) (by decide) (hD 456 (by decide)) (by decide) h11
  have h12' := repackEnv14_packed (W1 := 456) (W2 := 528) (by decide) (by decide) h12 (hpow 12 456 (by decide)) (hpow 12 528 (by decide))
  have h13 := hstE 12 528 (by decide) (by decide) (hD 528 (by decide)) (by decide) h12'
  have h14 := hstO 13 528 (by decide) (by decide) (hD 528 (by decide)) (by decide) h13
  exact repackEnv14_packed (W1 := 528) (W2 := 560) (by decide) (by decide) h14 (hpow 14 528 (by decide)) (hpow 14 560 (by decide))

private theorem fastEvalCenter_eq (phi psi : RawMPS) (e14' e15 : Env14)
    (h14' : EnvPacked14 560 ((2 ^ 37) ^ 14) false (exactEnv phi.toSymMPS psi.toSymMPS 14 le_rfl) e14')
    (h15_raw : EnvPacked14 560 ((2 ^ 37) ^ 15) true
      (exactStepMat (exactEnv phi.toSymMPS psi.toSymMPS 14 le_rfl) phi.toSymMPS.center psi.toSymMPS.center) e15) :
    let r := fastEvalCenter e14' e15
    let ex := exactEvalPair phi.toSymMPS psi.toSymMPS
    ((r.1.p : ℤ) - (r.1.n : ℤ) = ex.1) ∧
    ((r.2.1.p : ℤ) - (r.2.1.n : ℤ) = ex.2.1) ∧
    ((r.2.2.p : ℤ) - (r.2.2.n : ℤ) = ex.2.2) := by
  have hpow (a b : ℕ) (h : 37 * a < b) : (2 ^ 37) ^ a < 2 ^ b := by
    rw [← pow_mul]; exact Nat.pow_lt_pow_right (by decide) h
  let P := phi.toSymMPS
  let Q := psi.toSymMPS
  let L := exactEnv P Q 14 le_rfl
  let E15 := exactStepMat L P.center Q.center
  have h14_get (l r : Fin 4) : IsMatPackedW 560 ((2 ^ 37) ^ 14) (L l r) (e14'.get l r) := by
    have := h14' l r; simpa only [Bool.false_eq_true, ite_false] using this
  have h15_get (l r : Fin 4) : IsMatPackedW 560 ((2 ^ 37) ^ 15) (fun b a => E15 l r a b) (e15.get l r) := by
    have := h15_raw l r; simpa only [ite_true] using this
  have hB14 : (2 ^ 37) ^ 14 < 2 ^ 560 := hpow 14 560 (by decide)
  have hB15 : (2 ^ 37) ^ 15 < 2 ^ 560 := hpow 15 560 (by decide)
  have hpow3 (a b : ℕ) (h : 2 + 37 * a ≤ b) : 3 * (2 ^ 37) ^ a < 2 ^ b := by
    rw [← pow_mul]
    calc 3 * 2 ^ (37 * a) < 2 ^ 2 * 2 ^ (37 * a) := Nat.mul_lt_mul_of_pos_right (by decide) (pow_pos (by decide) (37 * a))
      _ = 2 ^ (2 + 37 * a) := (pow_add 2 2 (37 * a)).symm
      _ ≤ 2 ^ b := Nat.pow_le_pow_right (by decide) h
  have hB14_3 : 3 * (2 ^ 37) ^ 14 < 2 ^ 560 := hpow3 14 560 (by decide)
  have hB15_3 : 3 * (2 ^ 37) ^ 15 < 2 ^ 560 := hpow3 15 560 (by decide)
  let fr (x y : SMat) : ℤ := ((frobSMatT tier6 x y).p : ℤ) - ((frobSMatT tier6 x y).n : ℤ)
  have hfrob (l1 r1 l2 r2 : Fin 4) :
      fr (e15.get l1 r1) (e14'.get l2 r2) =
        ∑ l0 : Fin 4, ∑ r0 : Fin 4, ∑ s1 : Bool, ∑ s2 : Bool,
          mpoW2 l0 r0 l1 r1 s1 s2 * centerTrace (P.center s1) (L l0 r0) (Q.center s2) (L l2 r2) := by
    dsimp only [fr, tier6]
    rw [frobSMatT_correct (by decide) (h15_get l1 r1) (h14_get l2 r2) hB15 hB14]
    exact frob_stepMat_eq_sum L P.center Q.center l1 r1 (L l2 r2)
  have hadd_sm (x y : SMat) : ((smAdd x y).p : ℤ) - ((smAdd x y).n : ℤ) = ((x.p : ℤ) - (x.n : ℤ)) + ((y.p : ℤ) - (y.n : ℤ)) := by
    unfold smAdd; dsimp only; change ((x.p + y.p : ℕ) : ℤ) - ((x.n + y.n : ℕ) : ℤ) = _; push_cast; ring
  have hE14_10 : L 1 0 = L 0 1 := isMatPackedW_eq_of_same (by decide)
    (show IsMatPackedW _ _ (L 1 0) e14'.e1 from h14_get 1 0)
    (show IsMatPackedW _ _ (L 0 1) e14'.e1 from h14_get 0 1) hB14
  have hE14_11 : L 1 1 = L 0 1 := isMatPackedW_eq_of_same (by decide)
    (show IsMatPackedW _ _ (L 1 1) e14'.e1 from h14_get 1 1)
    (show IsMatPackedW _ _ (L 0 1) e14'.e1 from h14_get 0 1) hB14
  have hE15_10 : (fun b a => E15 1 0 a b) = (fun b a => E15 0 1 a b) := isMatPackedW_eq_of_same (by decide)
    (show IsMatPackedW _ _ (fun b a => E15 1 0 a b) e15.e1 from h15_get 1 0)
    (show IsMatPackedW _ _ (fun b a => E15 0 1 a b) e15.e1 from h15_get 0 1) hB15
  have hE15_11 : (fun b a => E15 1 1 a b) = (fun b a => E15 0 1 a b) := isMatPackedW_eq_of_same (by decide)
    (show IsMatPackedW _ _ (fun b a => E15 1 1 a b) e15.e1 from h15_get 1 1)
    (show IsMatPackedW _ _ (fun b a => E15 0 1 a b) e15.e1 from h15_get 0 1) hB15
  have hfrob_e1_grp :
      fr e15.e1 (smAdd (smAdd e14'.e14 e14'.e11) e14'.e10) =
        (∑ b1 : Fin 4, ∑ a1 : Fin 4, E15 0 1 a1 b1 * L 3 2 a1 b1) +
        (∑ b1 : Fin 4, ∑ a1 : Fin 4, E15 1 0 a1 b1 * L 2 3 a1 b1) +
        (∑ b1 : Fin 4, ∑ a1 : Fin 4, E15 1 1 a1 b1 * L 2 2 a1 b1) := by
    have hsum : IsMatPackedW 560 (3 * (2 ^ 37) ^ 14)
        (fun a b => (L 3 2 a b + L 2 3 a b) + L 2 2 a b)
        (smAdd (smAdd e14'.e14 e14'.e11) e14'.e10) :=
      isMatPackedW_mono (isMatPackedW_add (isMatPackedW_add
        (show IsMatPackedW _ _ (L 3 2) e14'.e14 from h14_get 3 2)
        (show IsMatPackedW _ _ (L 2 3) e14'.e11 from h14_get 2 3))
        (show IsMatPackedW _ _ (L 2 2) e14'.e10 from h14_get 2 2))
        (by rw [show 3 * (2 ^ 37) ^ 14 = (2 ^ 37) ^ 14 + (2 ^ 37) ^ 14 + (2 ^ 37) ^ 14 by ring])
    dsimp only [fr, tier6]
    rw [frobSMatT_correct (by decide) (show IsMatPackedW _ _ (fun b a => E15 0 1 a b) e15.e1 from h15_get 0 1) hsum hB15 hB14_3]
    have h10 : ∀ a b, E15 1 0 a b = E15 0 1 a b := fun a b => congrFun (congrFun hE15_10 b) a
    have h11 : ∀ a b, E15 1 1 a b = E15 0 1 a b := fun a b => congrFun (congrFun hE15_11 b) a
    simp only [h10, h11, ← Finset.sum_add_distrib]
    exact Finset.sum_congr rfl fun b1 _ => Finset.sum_congr rfl fun a1 _ => by ring
  have hfrob_e14_grp :
      fr (smAdd (smAdd e15.e10 e15.e11) e15.e14) e14'.e1 =
        (∑ b1 : Fin 4, ∑ a1 : Fin 4, E15 2 2 a1 b1 * L 1 1 a1 b1) +
        (∑ b1 : Fin 4, ∑ a1 : Fin 4, E15 2 3 a1 b1 * L 1 0 a1 b1) +
        (∑ b1 : Fin 4, ∑ a1 : Fin 4, E15 3 2 a1 b1 * L 0 1 a1 b1) := by
    have hsum : IsMatPackedW 560 (3 * (2 ^ 37) ^ 15)
        (fun b a => (E15 2 2 a b + E15 2 3 a b) + E15 3 2 a b)
        (smAdd (smAdd e15.e10 e15.e11) e15.e14) :=
      isMatPackedW_mono (isMatPackedW_add (isMatPackedW_add
        (show IsMatPackedW _ _ (fun b a => E15 2 2 a b) e15.e10 from h15_get 2 2)
        (show IsMatPackedW _ _ (fun b a => E15 2 3 a b) e15.e11 from h15_get 2 3))
        (show IsMatPackedW _ _ (fun b a => E15 3 2 a b) e15.e14 from h15_get 3 2))
        (by rw [show 3 * (2 ^ 37) ^ 15 = (2 ^ 37) ^ 15 + (2 ^ 37) ^ 15 + (2 ^ 37) ^ 15 by ring])
    dsimp only [fr, tier6]
    rw [frobSMatT_correct (by decide) hsum (show IsMatPackedW _ _ (L 0 1) e14'.e1 from h14_get 0 1) hB15_3 hB14]
    simp only [hE14_10, hE14_11, ← Finset.sum_add_distrib]
    exact Finset.sum_congr rfl fun b1 _ => Finset.sum_congr rfl fun a1 _ => by ring
  have hstep_sum (l1 r1 l2 r2 : Fin 4) :
      (∑ b1 : Fin 4, ∑ a1 : Fin 4, E15 l1 r1 a1 b1 * L l2 r2 a1 b1) =
        ∑ l0 : Fin 4, ∑ r0 : Fin 4, ∑ s1 : Bool, ∑ s2 : Bool,
          mpoW2 l0 r0 l1 r1 s1 s2 * centerTrace (P.center s1) (L l0 r0) (Q.center s2) (L l2 r2) :=
    frob_stepMat_eq_sum L P.center Q.center l1 r1 (L l2 r2)
  have hmpoW2_00 (l0 r0 : Fin 4) (s1 s2 : Bool) :
      mpoW2 l0 r0 0 0 s1 s2 = if l0 = 0 ∧ r0 = 0 ∧ s1 = s2 then 1 else 0 := by
    fin_cases l0 <;> fin_cases r0 <;> cases s1 <;> cases s2 <;> decide
  have hmpoW2_0r (l0 r0 r1 : Fin 4) (s1 s2 : Bool) :
      mpoW2 l0 r0 0 r1 s1 s2 = if l0 = 0 then mpoW r0 r1 s1 s2 else 0 := by
    fin_cases l0 <;> fin_cases r0 <;> fin_cases r1 <;> cases s1 <;> cases s2 <;> decide
  dsimp only [fastEvalCenter, exactEvalPair, exactEvalFromEnv]
  refine ⟨?_, ?_, ?_⟩
  · -- gpp
    change fr (e15.get 0 0) (e14'.get 0 0) = _
    rw [hfrob 0 0 0 0]
    simp only [hmpoW2_00, Fin.sum_univ_four, Fintype.sum_bool, Fin.isValue, and_true,
      Fin.reduceEq, and_false, Bool.false_eq_true, Bool.true_eq_false, ite_true, ite_false,
      one_mul, zero_mul, add_zero, zero_add]
    rfl
  · -- gpa
    simp only [hadd_sm]
    change (fr (e15.get 0 0) (e14'.get 0 3) + fr (e15.get 0 1) (e14'.get 0 2)) +
           (fr (e15.get 0 2) (e14'.get 0 1) + fr (e15.get 0 3) (e14'.get 0 0)) = _
    rw [hfrob 0 0 0 3, hfrob 0 1 0 2, hfrob 0 2 0 1, hfrob 0 3 0 0]
    simp only [hmpoW2_0r]
    have hkill (r1 : Fin 4) (R : Fin 4 → Fin 4 → ℤ) :
        (∑ l0 : Fin 4, ∑ r0 : Fin 4, ∑ s1 : Bool, ∑ s2 : Bool,
          (if l0 = 0 then mpoW r0 r1 s1 s2 else 0) * centerTrace (P.center s1) (L l0 r0) (Q.center s2) R) =
        ∑ r0 : Fin 4, ∑ s1 : Bool, ∑ s2 : Bool, mpoW r0 r1 s1 s2 * centerTrace (P.center s1) (L 0 r0) (Q.center s2) R := by
      rw [Finset.sum_eq_single (0 : Fin 4)]
      · simp
      · intro l0 _ hl0; simp [hl0]
      · intro h; exact absurd (Finset.mem_univ _) h
    rw [hkill 0, hkill 1, hkill 2, hkill 3]
    conv_rhs => rw [Finset.sum_comm, Fin.sum_univ_four]
    have hr0 : rev4 0 = 3 := rfl; have hr1 : rev4 1 = 2 := rfl; have hr2 : rev4 2 = 1 := rfl; have hr3 : rev4 3 = 0 := rfl
    simp only [hr0, hr1, hr2, hr3]; ring
  · -- gaa
    simp only [hadd_sm]
    change ((fr (e15.get 0 0) (e14'.get 3 3) + fr e15.e1 (smAdd (smAdd e14'.e14 e14'.e11) e14'.e10)) +
            (fr (e15.get 0 2) (e14'.get 3 1) + fr (e15.get 0 3) (e14'.get 3 0))) +
           (((fr (e15.get 1 2) (e14'.get 2 1) + fr (e15.get 1 3) (e14'.get 2 0)) +
             (fr (e15.get 2 0) (e14'.get 1 3) + fr (e15.get 2 1) (e14'.get 1 2))) +
            ((fr (smAdd (smAdd e15.e10 e15.e11) e15.e14) e14'.e1 + fr (e15.get 3 0) (e14'.get 0 3)) +
             (fr (e15.get 3 1) (e14'.get 0 2) + fr (e15.get 3 3) (e14'.get 0 0)))) = _
    rw [hfrob 0 0 3 3, hfrob_e1_grp, hfrob 0 2 3 1, hfrob 0 3 3 0,
        hfrob 1 2 2 1, hfrob 1 3 2 0, hfrob 2 0 1 3, hfrob 2 1 1 2,
        hfrob_e14_grp, hfrob 3 0 0 3, hfrob 3 1 0 2, hfrob 3 3 0 0,
        hstep_sum 0 1 3 2, hstep_sum 1 0 2 3, hstep_sum 1 1 2 2,
        hstep_sum 2 2 1 1, hstep_sum 2 3 1 0, hstep_sum 3 2 0 1]
    have hrhs :
        (∑ l0 : Fin 4, ∑ r0 : Fin 4, ∑ l1 : Fin 4, ∑ r1 : Fin 4, ∑ s1 : Bool, ∑ s2 : Bool,
          mpoW2 l0 r0 l1 r1 s1 s2 * centerTrace (P.center s1) (L l0 r0) (Q.center s2) (L (rev4 l1) (rev4 r1))) =
        ∑ l1 : Fin 4, ∑ r1 : Fin 4, ∑ l0 : Fin 4, ∑ r0 : Fin 4, ∑ s1 : Bool, ∑ s2 : Bool,
          mpoW2 l0 r0 l1 r1 s1 s2 * centerTrace (P.center s1) (L l0 r0) (Q.center s2) (L (rev4 l1) (rev4 r1)) := by
      conv_lhs => arg 2; ext l0; rw [Finset.sum_comm]
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun l1 _ => ?_
      conv_lhs => arg 2; ext l0; rw [Finset.sum_comm]
      rw [Finset.sum_comm]
    rw [hrhs]
    simp only [Fin.sum_univ_four]
    have hr0 : rev4 0 = 3 := rfl; have hr1 : rev4 1 = 2 := rfl; have hr2 : rev4 2 = 1 := rfl; have hr3 : rev4 3 = 0 := rfl
    simp only [hr0, hr1, hr2, hr3]; ring

theorem fastEvalPairNat_eq (phi psi : RawMPS)
    (hphi : RawMPSBounded phi) (hpsi : RawMPSBounded psi) :
    let r := fastEvalPairNat (packSnap phi) (packSnap psi)
    let ex := exactEvalPair phi.toSymMPS psi.toSymMPS
    ((r.1.p : ℤ) - (r.1.n : ℤ) = ex.1) ∧
    ((r.2.1.p : ℤ) - (r.2.1.n : ℤ) = ex.2.1) ∧
    ((r.2.2.p : ℤ) - (r.2.2.n : ℤ) = ex.2.2) := by
  have h14' := fastEvalEnv14_packed phi psi hphi hpsi
  have hC : (128 * 32768 * 32768 : ℕ) = 2 ^ 37 := by norm_num
  have hrew : 128 * (2 ^ 37) ^ 14 * 32768 * 32768 = (2 ^ 37) ^ 15 := by
    calc 128 * (2 ^ 37) ^ 14 * 32768 * 32768 = (2 ^ 37) ^ 14 * (128 * 32768 * 32768) := by ring
      _ = (2 ^ 37) ^ 14 * 2 ^ 37 := by rw [hC]
      _ = (2 ^ 37) ^ 15 := by ring
  have hD_gen (W : ℕ) (h : 15 < W) : 32768 < 2 ^ W := by
    have : (32768 : ℕ) = 2 ^ 15 := by norm_num
    rw [this]; exact Nat.pow_lt_pow_right (by decide) h
  have hD : 32768 < 2 ^ 560 := hD_gen 560 (by decide)
  have hfit : 128 * (2 ^ 37) ^ 14 * 32768 * 32768 < 2 ^ 560 := by
    rw [hrew, ← pow_mul]; exact Nat.pow_lt_pow_right (by decide) (by decide)
  have h15 := stepEven14_packed (W := 560) (Be := (2 ^ 37) ^ 14) (by decide) hD h14'
    (sa := ⟨phi.c0p, phi.c0n, phi.c1p, phi.c1n⟩) (sb := ⟨psi.c0p, psi.c0n, psi.c1p, psi.c1n⟩)
    hphi.2.1 hphi.2.2 hpsi.2.1 hpsi.2.2 hfit
  rw [hrew] at h15
  exact fastEvalCenter_eq phi psi _ _ h14' h15

private theorem matBoundCheck_sound {p n : ℕ} (h : matBoundCheck p n = true) : RawMatBounded p n := by
  unfold matBoundCheck at h
  simp only [Bool.and_eq_true, Nat.ble_eq, show ∀ a b : ℕ, Nat.add a b = a + b from fun _ _ => rfl] at h
  rcases h with ⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨h0, h1⟩, h2⟩, h3⟩, h4⟩, h5⟩, h6⟩, h7⟩, h8⟩, h9⟩, h10⟩, h11⟩, h12⟩, h13⟩, h14⟩, h15⟩
  intro i hi
  match i with
  | 0 => exact h0 | 1 => exact h1 | 2 => exact h2 | 3 => exact h3
  | 4 => exact h4 | 5 => exact h5 | 6 => exact h6 | 7 => exact h7
  | 8 => exact h8 | 9 => exact h9 | 10 => exact h10 | 11 => exact h11
  | 12 => exact h12 | 13 => exact h13 | 14 => exact h14 | 15 => exact h15
  | n + 16 => omega

private theorem siteBoundCheck_sound {sr : SiteRaw} (h : siteBoundCheck sr = true) :
    RawMatBounded sr.p0 sr.n0 ∧ RawMatBounded sr.p1 sr.n1 := by
  unfold siteBoundCheck at h
  simp only [Bool.and_eq_true] at h
  exact ⟨matBoundCheck_sound h.1, matBoundCheck_sound h.2⟩

theorem rawMPSBoundCheck_sound {r : RawMPS} (h : rawMPSBoundCheck r = true) : RawMPSBounded r := by
  unfold rawMPSBoundCheck at h
  simp only [Bool.and_eq_true] at h
  rcases h with ⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨h0, h1⟩, h2⟩, h3⟩, h4⟩, h5⟩, h6⟩, h7⟩, h8⟩, h9⟩, h10⟩, h11⟩, h12⟩, h13⟩, hc0⟩, hc1⟩
  refine ⟨fun k => ?_, matBoundCheck_sound hc0, matBoundCheck_sound hc1⟩
  fin_cases k
  · exact siteBoundCheck_sound h0
  · exact siteBoundCheck_sound h1
  · exact siteBoundCheck_sound h2
  · exact siteBoundCheck_sound h3
  · exact siteBoundCheck_sound h4
  · exact siteBoundCheck_sound h5
  · exact siteBoundCheck_sound h6
  · exact siteBoundCheck_sound h7
  · exact siteBoundCheck_sound h8
  · exact siteBoundCheck_sound h9
  · exact siteBoundCheck_sound h10
  · exact siteBoundCheck_sound h11
  · exact siteBoundCheck_sound h12
  · exact siteBoundCheck_sound h13

end PXPMPO
end Part4bSIMD


section Part5Cert

open scoped BigOperators Classical InnerProductSpace

namespace PXPCert

open PXPMPO

private def fwd0Raw : RawMPS :=
  ⟨
    ⟨0, 0, 32768, 0⟩,
    ⟨32768, 0, 0, 0⟩,
    ⟨0, 0, 32768, 0⟩,
    ⟨32768, 0, 0, 0⟩,
    ⟨0, 0, 32768, 0⟩,
    ⟨32768, 0, 0, 0⟩,
    ⟨0, 0, 32768, 0⟩,
    ⟨32768, 0, 0, 0⟩,
    ⟨0, 0, 32768, 0⟩,
    ⟨32768, 0, 0, 0⟩,
    ⟨0, 0, 32768, 0⟩,
    ⟨32768, 0, 0, 0⟩,
    ⟨0, 0, 32768, 0⟩,
    ⟨32768, 0, 0, 0⟩,
    0, 0, 32768, 0⟩
private def fwd1Raw : RawMPS :=
  ⟨
    ⟨2142898262, 0, 32698, 139853824⟩,
    ⟨41644737647140728158618814425356861440, 0, 39524620755402035624827748352, 11423053088776620782767126447231336448⟩,
    ⟨146650544052179272890029070317007981130214069938544444944513051165944973398, 55340232223271550976, 514037388994947935224519136732676026, 26503110370875772208997544590408013389438025150429097938971921074377195520⟩,
    ⟨2516841691410577804233865011691520, 95780971304118095289617494646211904790751755481645056, 11423053128301241538169162071919296512, 139788288⟩,
    ⟨55355995060342622294, 970558080017423032621166057868854974294379328904898556484833337016320, 5172217756973132154955077906948805041379721961291546554, 24736074586470717819284522346521555378630163653414045738282617126250348544⟩,
    ⟨2516841691410577804233865011691520, 95780971304118095289617494646211904790751755481645056, 11423053128301241538169162071919296512, 139788288⟩,
    ⟨55355995060342622294, 215679573337205118360259123970988995005113491244748545876340722237440, 5172220679976406816760914314318470473945761273156632506, 24736074586470717819284522346521555378630163653414045738282617126250348544⟩,
    ⟨2516841691410577804233865011691520, 95780971304118095289617494646211904790751755481645056, 11423053128301241538169162071919296512, 139788288⟩,
    ⟨1294077440023230710163016245462244010271230835107314514343560757643350, 170143779608966198991399988199975157760, 3735506110414636012049963976365055614303193346109505466, 17668686327357180500951332343549881315320228065911569905796192321079869440⟩,
    ⟨2516841691410577804233865011691520, 95780971304118095289617494646211904790751755481645056, 11423053128301241538169162071919296512, 139788288⟩,
    ⟨55355995060342622294, 215679573337205118360259123970988995005113491244748545876340722237440, 5172220679976406816760914314318470473945761273156632506, 24736074586470717819284522346521555378630163653414045738282617126250348544⟩,
    ⟨2516841691410577804233865011691520, 95780971304118095289617494646211904790751755481645056, 11423053128301241538169162071919296512, 139788288⟩,
    ⟨1294077440023230710163016245462244010271230835107314514343560757643350, 170143779608966198991399988199975157760, 3735506110414636012049963976365055614303193346109505466, 17668686327357180500951332343549881315320228065911569905796192321079869440⟩,
    ⟨2516841691410577804233865011691520, 95780971304118095289617494646211904790751755481645056, 11423053128301241538169162071919296512, 139788288⟩,
    55340232221128853590, 0, 32698, 0⟩
private def fwd2Raw : RawMPS :=
  ⟨
    ⟨2129268898, 0, 32490, 279052288⟩,
    ⟨41068393805677159250128794475848499200, 0, 39257448149210907582014685184, 22783798615250823689332084387585458176⟩,
    ⟨346307308846110090199106839498720873506176699085110527017821744924234616994, 442721857771158437888, 55340232221407739626, 109546189532953191797585757736823678566925399552604457638457096084438122496⟩,
    ⟨26959946667150639819512565222390181331674453321971737562624016023552, 383123885216472255655462610939529009952380248347836416, 22783798654508271838542991969321222144, 278921216⟩,
    ⟨263266009040512702495467181018938568078889932620518071425986263002625609890, 57469861596425797643797404866692945346959020320254132224, 6130075699568344611230537896603925260373950648442584810, 28269984395600823683569474684128088567330520544320664034447036495932948480⟩,
    ⟨26959946667150639819512565222390181331674453321971737562624016023552, 383123885216472255655462610939529009952380248347836416, 22783798654508271838542991969321222144, 278921216⟩,
    ⟨263266009040512702495467181018938568078889932620518071425986263002625609890, 57469860134924160312894486663008112630676000664321589248, 6130075699568344611230537896603925260373950648442584810, 28269984395600823683569474684128088567330520544320664034447036495932948480⟩,
    ⟨26959946667150639819512565222390181331674453321971737562624016023552, 383123885216472255655462610939529009952380248347836416, 22783798654508271838542991969321222144, 278921216⟩,
    ⟨261499135015787651015244088851180562543431775086498029927292175697722740898, 57469860134924160312894486663008112630676000664321589248, 6130075699568344611230537896603925260373950648442584810, 28269984395600823683569474684128088567330520544320664034447036495932948480⟩,
    ⟨26959946667150639819512565222390181331674453321971737562624016023552, 383123885216472255655462610939529009952380248347836416, 22783798654508271838542991969321222144, 278921216⟩,
    ⟨263266009040512702495467181018938568078889932620518071425986263002625609890, 57469860134924160312894486663008112630676000664321589248, 6130075699568344611230537896603925260373950648442584810, 28269984395600823683569474684128088567330520544320664034447036495932948480⟩,
    ⟨26959946667150639819512565222390181331674453321971737562624016023552, 383123885216472255655462610939529009952380248347836416, 22783798654508271838542991969321222144, 278921216⟩,
    ⟨261499135015787651015244088851180562543431775086498029927292175697722740898, 57469860134924160312894486663008112630676000664321589248, 6130075699568344611230537896603925260373950648442584810, 28269984395600823683569474684128088567330520544320664034447036495932948480⟩,
    ⟨26959946667150639819512565222390181331674453321971737562624016023552, 383123885216472255655462610939529009952380248347836416, 22783798654508271838542991969321222144, 278921216⟩,
    442721857769030815906, 0, 32490, 55340232221128851456⟩
private def fwd3Raw : RawMPS :=
  ⟨
    ⟨2106595548, 0, 32144, 417071104⟩,
    ⟨2593060461583891429661891957391360, 4294967296, 38813772373595015934920359936, 33043901279018140642621912566066053123⟩,
    ⟨1958412238624900310047876893007269187230340900460763, 83425226005886824896945815298086166939486728874995023872, 3627054164508593211866512, 143227160458428485984357254418767057614317828440064⟩,
    ⟨61383113369388322218861507629411861784168430075904, 1048576, 57896044618658097711785492504343953926634992332859095792370040450681059409920, 124071302497337952671490242772995⟩,
    ⟨754878506680301818381538829851714841660584114469695260823935399237851, 49471717813794761228334305971059991314314615354400168177860334071105519616, 143227160458428485986021045831566613207313576394128, 3627054160005061886869504⟩,
    ⟨61383113369388322218861507629411861784168430075904, 1048576, 57896044618658097711785492504343953926634992332859095792370040450685354377216, 124071302497337952671490242772995⟩,
    ⟨754878506680301818381538829851714841660584114469695260823935399237851, 49471717813794761228334305971059991314314615354400168177860334071105519616, 143227160458428485986021045831566613207313576394128, 3627054160005061886869504⟩,
    ⟨61383113369388322218861507629411861784168430075904, 1048576, 57896044618658097711785492504343953926634992332859095792370040450698239279104, 123992074334823688333896698822659⟩,
    ⟨754878506680301818381538829851714841660584114469695260823935399237851, 49471717813794761228334305971059991314314615354400168177860334071105519616, 143227160458428485986021045831566613207313576394128, 3627054160005061886869504⟩,
    ⟨61383113369388322218861507629411861784168430075904, 1048576, 57896044618658097711785492504343953926634992332859095792370040450685354377216, 124071302497337952671490242772995⟩,
    ⟨754878506680301818381538829851714841660584114469695260823935399237851, 49471717813794761228334305971059991314314615354400168177860334071105519616, 143227160458428485986021045831566613207313576394128, 3627054160005061886869504⟩,
    ⟨61383113369388322218861507629411861784168430075904, 1048576, 57896044618658097711785492504343953926634992332859095792370040450698239279104, 123992074334823688333896698822659⟩,
    ⟨754878506680301818381538829851714841660584114469695260823935399237851, 49471717813794761228334305971059991314314615354400168177860334071105519616, 143227160458428485986021045831566613207313576394128, 3627054160005061886869504⟩,
    ⟨61383113369388322218861507629411861784168430075904, 1048576, 57896044618658097711785492504343953926634992332859095792370040450685354377216, 124071302497337952671490242772995⟩,
    1210364665652378524850395, 0, 32144, 276701161105644257280⟩
private def fwd4Raw : RawMPS :=
  ⟨
    ⟨2075009274, 0, 31662, 553254912⟩,
    ⟨2590684250185592977599773187080192, 12884901888, 38197220196543823404568412160, 162338504992594624702980955308045⟩,
    ⟨83715161623815307750232373377637111036959852182277988599, 3283520445122374533120, 15716902651961644173327278, 2171068597747924069205658915028434696118182969281202880512⟩,
    ⟨214840852191368724215146394847650613150590133370880, 383123885216472224683411849779282205767969644552978432, 3132711075448978701244288174379074006671494366307293331456, 162021592341670708301536518668301⟩,
    ⟨3283686800417833885943, 60072800202465067251522241271851131312112294793779437363076840830508728320, 2211967037418743182136825799191762608634120818223620914094, 2401145376713397641108819660845746959166596004951137261314501675071093866496⟩,
    ⟨225071363652685044642334504189121801275401029320704, 383123885216472224911872911554814621423311483038662656, 3132423796841138389643074385273615963216018717582915796992, 162021592341670711116286285774861⟩,
    ⟨3283686800417833885943, 61839647267243451581105538772594049827934586393796521493569916535472128000, 2211871256447439064083183594799424249137773177524813659054, 2455917635721527555325901883368777433157248005754281449016271467311165079552⟩,
    ⟨225071363652685044642334504189121801275401029320704, 383123885216472224911872911554814621423311483038662656, 3132423796841138389643074385273615963216018717582915796992, 161942364179156446778692741824525⟩,
    ⟨3283686800417833885943, 61839647267243451581105538772594049827939778690655056321198447031801348096, 2211775475476134946029531005813368819986168475833347963822, 2455917635721527555325901883368777433157248005754281449016271467311165079552⟩,
    ⟨225071363652685044642334504189121801275401029320704, 383123885216472224911872911554814621423311483038662656, 3132423796841138389643074385273615963216018717582915796992, 162021592341670711116286285774861⟩,
    ⟨3283686800417833885943, 61839647267243451581105538772594049827934586393796521493569916535472128000, 2211871256447439064083183594799424249137773177524813659054, 2455917635721527555325901883368777433157248005754281449016271467311165079552⟩,
    ⟨225071363652685044642334504189121801275401029320704, 383123885216472224911872911554814621423311483038662656, 3132423796841138389643074385273615963216018717582915796992, 161942364179156446778692741824525⟩,
    ⟨3283686800417833885943, 61839647267243451581105538772594049827939778690655056321198447031801348096, 2211775475476134946029531005813368819986168475833347963822, 2455917635721527555325901883368777433157248005754281449016271467311165079552⟩,
    ⟨225071363652685044642334504189121801275401029320704, 383123885216472224911872911554814621423311483038662656, 3132423796841138389643074385273615963216018717582915796992, 162021592341670711116286285774861⟩,
    6047912618518266185392375, 0, 31662, 866996971464352006144⟩
private def fwd5Raw : RawMPS :=
  ⟨
    ⟨2034641137, 0, 31046, 686882816⟩,
    ⟨2587753434396139757486724563173376, 18446744108069289984, 37410209487974699811967270912, 198149634450222696917260132417574⟩,
    ⟨3152459031722770297508837559522875748682542665902315, 1487478484353154079850857358837516359494375017084841099264, 2753702924993394042363267505440018926041123794995977943367, 2360325144289408212909171483740318323057508853219328⟩,
    ⟨12651015532607331342093994212130652160, 862418962874936540692506194896205646252649726817075200, 3129164332505559113405767789550836819469036109326862647296, 1779356480031942230021394499017353259665418300704070013444773535285286⟩,
    ⟨943598133350272395977496773573798680849260864287185202819862796183787, 21202164777340611976646069523645702326303164123381955403047647161955057664, 45941247184914289446123847, 674937654661236187619959757181620213796452125361064376243762938544880877568⟩,
    ⟨396067144423381480188954395491291799598492853239808, 862028741737062495677504927645747296398800646032392192, 3128880619961691588462356463985482769037988167128314806272, 2156795733372051183573361229262315772041779794463032188471643330183206⟩,
    ⟨754878506680239560750191153116686037411497776893869221328267673348331, 21202164777340611955002735621662187632439996927001758478933602659044622336, 3119875923999165277569694324898142231333515566127963470151, 683771539505821433189682991476475034881599380868153520636881083021825933312⟩,
    ⟨396067144423381480188954395491291799598492853239808, 862028741737062495677504927645747296398800646032392192, 3128880619961691588462356463985482769037988167128314806272, 2156795733372051183573361229262315772041779794463032188471643330183206⟩,
    ⟨754878506680239560750191153116686037411497776893869221328267673348331, 21202164777340611955002735621662187632439996927001758478933602659044622336, 3119875923999165277569694324898142231333515566127963470151, 683771539505821433189682991476475034881599380868153520636881083021825933312⟩,
    ⟨396067144423381480188954395491291799598492853239808, 862028741737062495677504927645747296398800646032392192, 3128880619961691588462356463985482769037988167128314806272, 2156795733372051183573361229262315772041779794463032188471643330183206⟩,
    ⟨754878506680239560750191153116686037411497776893869221328267673348331, 21202164777340611955002735621662187632439996927001758478933602659044622336, 3119875923999165277569694324898142231333515566127963470151, 683771539505821433189682991476475034881599380868153520636881083021825933312⟩,
    ⟨396067144423381480188954395491291799598492853239808, 862028741737062495677504927645747296398800646032392192, 3128880619961691588462356463985482769037988167128314806272, 2156795733372051183573361229262315772041779794463032188471643330183206⟩,
    ⟨754878506680239560750191153116686037411497776893869221328267673348331, 21202164777340611955002735621662187632439996927001758478933602659044622336, 3119875923999165277569694324898142231333515566127963470151, 683771539505821433189682991476475034881599380868153520636881083021825933312⟩,
    ⟨396067144423381480188954395491291799598492853239808, 862028741737062495677504927645747296398800646032392192, 3128880619961691588462356463985482769037988167128314806272, 2156795733372051183573361229262315772041779794463032188471643330183206⟩,
    15722141527278577154468074, 0, 31045, 2066035336255477121024⟩
private def fwd6Raw : RawMPS :=
  ⟨
    ⟨1985818810, 0, 30301, 817496064⟩,
    ⟨2584109559099429060262188173656063, 73786976376442585088, 36461202719577215909951963136, 230950093733157274530624386891867⟩,
    ⟨3675676617887237254710563134760718641558674274857131, 1203104780551383683788126302974458583908764866794471030784, 2882911455282649296733455062557731861112893200949586196061, 3472527890298225333670177749924418840377053930717184⟩,
    ⟨15112157430549833430927106564858740735, 26959946667152077083607077140792364967993501666465591686922638458880, 3125045750739482037099059539335884727460376526442209214464, 4825830453419964527520287989769404926556350974137791064570662486016091⟩,
    ⟨1752396533364791590346570975003390847154944951227378618045168296669355, 17668470647783843316330102866510448651123474011619126334564495650880290816, 110016344771404293467436637, 4199800137048992971587512364159097550548631265848838108415689087907128147968⟩,
    ⟨577293503557629831753918758817015581138907161460735, 1436714569561770819882841758592181190209241150997266432, 3124954262198464459161835145996690317491917418021550817280, 5365029386762977319138736024617651952044188078096842394491731310280795⟩,
    ⟨1698476640030510804191881031745729581074182961556809379284742349795499, 17668470647783843295836668222423532273128207499319951822658293869606666240, 3107808632356090774298832487195491217061482060598088201821, 4090255511192946471443459012945406070458209065944575313753029778683606335488⟩,
    ⟨577293503557629831753918758817015581138907161460735, 1436714569561770819882841758592181190209241150997266432, 3124954262198464459161835145996690317491917418021550817280, 5365029386762977319138736024617651952044188078096842394491731310280795⟩,
    ⟨1698476640030510804191881031745729581074182961556809379284742349795499, 17668470647783843295836668222423532273128207499319951822658293869606666240, 3107808632356090774298832487195491217061482060598088201821, 4090255511192946471443459012945406070458209065944575313753029778683606335488⟩,
    ⟨577293503557629831753918758817015581138907161460735, 1436714569561770819882841758592181190209241150997266432, 3124954262198464459161835145996690317491917418021550817280, 5365029386762977319138736024617651952044188078096842394491731310280795⟩,
    ⟨1698476640030510804191881031745729581074182961556809379284742349795499, 17668470647783843295836668222423532273128207499319951822658293869606666240, 3107808632356090774298832487195491217061482060598088201821, 4090255511192946471443459012945406070458209065944575313753029778683606335488⟩,
    ⟨577293503557629831753918758817015581138907161460735, 1436714569561770819882841758592181190209241150997266432, 3124954262198464459161835145996690317491917418021550817280, 5365029386762977319138736024617651952044188078096842394491731310280795⟩,
    ⟨1698476640030510804191881031745729581074182961556809379284742349795499, 17668470647783843295836668222423532273128207499319951822658293869606666240, 3107808632356090774298832487195491217061482060598088201821, 4090255511192946471443459012945406070458209065944575313753029778683606335488⟩,
    ⟨577293503557629831753918758817015581138907161460735, 1436714569561770819882841758592181190209241150997266432, 3124954262198464459161835145996690317491917418021550817280, 5365029386762977319138736024617651952044188078096842394491731310280795⟩,
    36277717383494604724842665, 0, 2417851639229258349442649, 4095177184363535007744⟩
private def fwd7Raw : RawMPS :=
  ⟨
    ⟨1928738889, 0, 29430, 944308224⟩,
    ⟨2579911078202637775372092758261757, 221360929043428409344, 35352617742990600956871049216, 260264513866515685702297490292926⟩,
    ⟨4137511135283806668382077037241295436600920865912877, 903118778427086646471266648018605821909576302284616237056, 2981757417668499128097386715418878087606803055415820055286, 4780571855709383445473567738850071115073149149904896⟩,
    ⟨17505798280901691491706570787104194557, 1767089704298388690801749695172496820434029495833495830348161830535299072, 3120256702174320735907304842589276587259383773188667604992, 8384543413483848981103239750801520547060708047798015473716519069810878⟩,
    ⟨1833276373366243510198252767217790658296492462653924144163796484634669, 31803247166010917966788942740246796507594804931931396828414225154931818496, 230912044242748767140344566, 5228108741382866049573580497460012968301291029280258687678831555348321533952⟩,
    ⟨26959946667150640580955475790420565028912816977838952772501338357757, 5459515364334729075420420884919484885304778637502775296, 3120261668356817484079358000123645422705035581849516113920, 9058542080162614971008117136140831969498713344024232983275891251871934⟩,
    ⟨1806316426699127060049445580975484307831787649671476542335446599874605, 31803247166010917932503517370615471071570117514087895127750420862002397184, 3090377791930693601048444165200358259289218870194959577846, 5191004872142679974110225635955281053468872474712703863339536602772799488000⟩,
    ⟨26959946667150640580955475790420565028912816977838952772501338357757, 5459515364334729075420420884919484885304778637502775296, 3120261668356817484079358000123645422705035581849516113920, 9058542080162614971008117136140831969498713344024232983275891251871934⟩,
    ⟨1806316426699127060049445580975484307831787649671476542335446599874605, 31803247166010917932503517370615471071570117514087895127750420862002397184, 3090377791930693601048444165200358259289218870194959577846, 5191004872142679974110225635955281053468872474712703863339536602772799488000⟩,
    ⟨26959946667150640580955475790420565028912816977838952772501338357757, 5459515364334729075420420884919484885304778637502775296, 3120261668356817484079358000123645422705035581849516113920, 9058542080162614971008117136140831969498713344024232983275891251871934⟩,
    ⟨1806316426699127060049445580975484307831787649671476542335446599874605, 31803247166010917932503517370615471071570117514087895127750420862002397184, 3090377791930693601048444165200358259289218870194959577846, 5191004872142679974110225635955281053468872474712703863339536602772799488000⟩,
    ⟨26959946667150640580955475790420565028912816977838952772501338357757, 5459515364334729075420420884919484885304778637502775296, 3120261668356817484079358000123645422705035581849516113920, 9058542080162614971008117136140831969498713344024232983275891251871934⟩,
    ⟨1806316426699127060049445580975484307831787649671476542335446599874605, 31803247166010917932503517370615471071570117514087895127750420862002397184, 3090377791930693601048444165200358259289218870194959577846, 5191004872142679974110225635955281053468872474712703863339536602772799488000⟩,
    ⟨26959946667150640580955475790420565028912816977838952772501338357757, 5459515364334729075420420884919484885304778637502775296, 3120261668356817484079358000123645422705035581849516113920, 9058542080162614971008117136140831969498713344024232983275891251871934⟩,
    22300745198530702438621687863302490863450152, 0, 6044629098073145873560299, 7212676932820460306432⟩
private def fwd8Raw : RawMPS :=
  ⟨
    ⟨1863663513, 0, 28437, 1066991616⟩,
    ⟨2575157990496840083201809143529464, 516508834338745352192, 34092917046956461269667872768, 84536070929787729063892277439219368292⟩,
    ⟨194248331691664742928096123751437930112281697751664705384, 23547066253455463476231059459246063616, 434015953828173886798524181, 3087697481233444353700361188495715783675136819324797321216⟩,
    ⟨92333882312166638327485707512082405354097447009783939064, 123680049412993583288745075728426732677630192792140127678300403118549696512, 3101106128848727397594941593297679980695071786014196367360, 5293487151249639690998257672398341151117119610208352737312864603760004104548⟩,
    ⟨566158880010240347807964523624513311141469092493452850534012514484072, 44171176619459608239586994481525588968532772212005166278192733208672141312, 3066434060297379388537892879006895605452506440830401539861, 6307657339472485629028430643157672089201670288595738431490736735267103703040⟩,
    ⟨92621226687580629819330815783357921042308980251125907448, 63606871771275175973955835364956284864661117081488632706522526327727915008, 3103500650208327074274325866417091208189538557077072379904, 4781101960783001576979977906522151260860870731945878422647330702671541895524⟩,
    ⟨566158880010240347807964523624513311141469092493452850534012514484072, 42404329554681223910003696980782670452705288315129547320071127007379521536, 3066529841268683506591540275696092499776482612025538014997, 6289988841864755118581957873483227817023764775989837819368948192150567256064⟩,
    ⟨92621226687580629819330815783357921042308980251125907448, 63606871771275175973955835364956284864661117081488632706522526327727915008, 3103500650208327074274325866417091208189538557077072379904, 4781101960783001576979977906522151260860870731945878422647330702671541895524⟩,
    ⟨566158880010240347807964523624513311141469092493452850534012514484072, 42404329554681223910003696980782670452705288315129547320071127007379521536, 3066529841268683506591540275696092499776482612025538014997, 6289988841864755118581957873483227817023764775989837819368948192150567256064⟩,
    ⟨92621226687580629819330815783357921042308980251125907448, 63606871771275175973955835364956284864661117081488632706522526327727915008, 3103500650208327074274325866417091208189538557077072379904, 4781101960783001576979977906522151260860870731945878422647330702671541895524⟩,
    ⟨566158880010240347807964523624513311141469092493452850534012514484072, 42404329554681223910003696980782670452705288315129547320071127007379521536, 3066529841268683506591540275696092499776482612025538014997, 6289988841864755118581957873483227817023764775989837819368948192150567256064⟩,
    ⟨92621226687580629819330815783357921042308980251125907448, 63606871771275175973955835364956284864661117081488632706522526327727915008, 3103500650208327074274325866417091208189538557077072379904, 4781101960783001576979977906522151260860870731945878422647330702671541895524⟩,
    ⟨566158880010240347807964523624513311141469092493452850534012514484072, 42404329554681223910003696980782670452705288315129547320071127007379521536, 3066529841268683506591540275696092499776482612025538014997, 6289988841864755118581957873483227817023764775989837819368948192150567256064⟩,
    ⟨92621226687580629819330815783357921042308980251125907448, 63606871771275175973955835364956284864661117081488632706522526327727915008, 3103500650208327074274325866417091208189538557077072379904, 4781101960783001576979977906522151260860870731945878422647330702671541895524⟩,
    22300745198530702488193125150492178782699356, 0, 16924961474604808445914880, 11566108534215929954304⟩
private def fwd9Raw : RawMPS :=
  ⟨
    ⟨1790985889, 0, 27328, 1184956416⟩,
    ⟨2569929526562401887318189224198125, 1069911156708945690624, 32684518459101114368528482304, 307088357922425597768064821101159⟩,
    ⟨35156429193503056380708432238096508820289646497339819605, 1204240240720653653233464573121324469215821824, 3065757329502232961913081904820664209186393721442635115197, 8079181051165231331893907631938632076936819733430272⟩,
    ⟨443478613259374466914766652954713939556076519860543884482711879587143778285, 1401917226691833270619037941077772404129449599521309445279600569483264, 8881940194640938027882239018363949379379242118139042726100143051967427969024, 19599881227018515136956224451479575473283926859885449191504627240010341⟩,
    ⟨4863878653277485634967173060490137691738314633135701, 250892633677837247887396296352904634364842886165437582233630172316552921088, 748342385453261744435391166, 7214056057531583570636578010413044327573187376818296530334331126251362713600⟩,
    ⟨189551840025507818250712612841192962581816700034103672813, 399308649837514880264615995183578500482858742872269098009899767945898622976, 3067200272991750736261853863654992191231461969330396200960, 8860757872384344435731125841148974207794199025446900621012297175225080414821⟩,
    ⟨128250720576214073862141415526222197152766447248694330965, 250892633677837247759150439655343837988336437812275875218555463382491725824, 3035498551599104230310240982908923721813951202978894211774, 7205221795247744978802618957614514535717825697477795527898628844101967020032⟩,
    ⟨189551840025507818250712612841192962581816700034103672813, 399308649837514880264615995183578500482858742872269098009899767945898622976, 3067200272991750736261853863654992191231461969330396200960, 8860757872384344435731125841148974207794199025446900621012297175225080414821⟩,
    ⟨128250720576214073862141415526222197152766447248694330965, 250892633677837247759150439655343837988336437812275875218555463382491725824, 3035498551599104230310240982908923721813951202978894211774, 7205221795247744978802618957614514535717825697477795527898628844101967020032⟩,
    ⟨189551840025507818250712612841192962581816700034103672813, 399308649837514880264615995183578500482858742872269098009899767945898622976, 3067200272991750736261853863654992191231461969330396200960, 8860757872384344435731125841148974207794199025446900621012297175225080414821⟩,
    ⟨128250720576214073862141415526222197152766447248694330965, 250892633677837247759150439655343837988336437812275875218555463382491725824, 3035498551599104230310240982908923721813951202978894211774, 7205221795247744978802618957614514535717825697477795527898628844101967020032⟩,
    ⟨189551840025507818250712612841192962581816700034103672813, 399308649837514880264615995183578500482858742872269098009899767945898622976, 3067200272991750736261853863654992191231461969330396200960, 8860757872384344435731125841148974207794199025446900621012297175225080414821⟩,
    ⟨128250720576214073862141415526222197152766447248694330965, 250892633677837247759150439655343837988336437812275875218555463382491725824, 3035498551599104230310240982908923721813951202978894211774, 7205221795247744978802618957614514535717825697477795527898628844101967020032⟩,
    ⟨189551840025507818250712612841192962581816700034103672813, 399308649837514880264615995183578500482858742872269098009899767945898622976, 3067200272991750736261853863654992191231461969330396200960, 8860757872384344435731125841148974207794199025446900621012297175225080414821⟩,
    66902235595592107295295320634242836033979965, 0, 38685626227668133590624921, 17284599197065911271424⟩
private def fwd10Raw : RawMPS :=
  ⟨
    ⟨1710837086, 0, 26105, 1298006016⟩,
    ⟨2564067230074294659046045913546711, 2029141848748000804864, 31129839855076701249964343296, 323963956544936770937662585439199⟩,
    ⟨147124565874220090473426268157450832627596415297487326448, 1627954399492735493378414231041438418588401664, 3029168998464104466913470539298903271510154955170745705969, 10109206825417855485304179337186851096916211684409344⟩,
    ⟨796848026215051332881328039152743148674104843399608612026453030522260258775, 2264635520040653744347990727830884853060679584000488742545283444899840, 11841409028144731779894513229017195803362203611256878981090170915296152977408, 27202586187154995559597462816743539768096931112327189418942942230348764⟩,
    ⟨5062643321969732684795083161731096517293962757688560, 471749541253520017002875669647099962095340899811487476387504564414567350272, 1208950224765969509723497969, 8007377884482251602456732368793642436065651074592171448255658957337912147968⟩,
    ⟨239454024221755655354370733696783512958032284229392433111, 761513241715217018101584796181404841916799206680995749225136524533633843200, 3027164372126740114265681687944608086573361278539626708992, 11848503753789765804934344832335510511751397172716356417768751898384067527644⟩,
    ⟨182175407420432538072599006225085981033212368357863476464, 471749541253520016820705324869989393755426688669563226450809490019461562368, 2994889416177439371069740058063181093975854187603297920497, 8002077316327969779322549047879764977813348206095309752129892630387918635008⟩,
    ⟨239454024221755655354370733696783512958032284229392433111, 761513241715217018101584796181404841916799206680995749225136524533633843200, 3027164372126740114265681687944608086573361278539626708992, 11848503753789765804934344832335510511751397172716356417768751898384067527644⟩,
    ⟨182175407420432538072599006225085981033212368357863476464, 471749541253520016820705324869989393755426688669563226450809490019461562368, 2994889416177439371069740058063181093975854187603297920497, 8002077316327969779322549047879764977813348206095309752129892630387918635008⟩,
    ⟨239454024221755655354370733696783512958032284229392433111, 761513241715217018101584796181404841916799206680995749225136524533633843200, 3027164372126740114265681687944608086573361278539626708992, 11848503753789765804934344832335510511751397172716356417768751898384067527644⟩,
    ⟨182175407420432538072599006225085981033212368357863476464, 471749541253520016820705324869989393755426688669563226450809490019461562368, 2994889416177439371069740058063181093975854187603297920497, 8002077316327969779322549047879764977813348206095309752129892630387918635008⟩,
    ⟨239454024221755655354370733696783512958032284229392433111, 761513241715217018101584796181404841916799206680995749225136524533633843200, 3027164372126740114265681687944608086573361278539626708992, 11848503753789765804934344832335510511751397172716356417768751898384067527644⟩,
    ⟨182175407420432538072599006225085981033212368357863476464, 471749541253520016820705324869989393755426688669563226450809490019461562368, 2994889416177439371069740058063181093975854187603297920497, 8002077316327969779322549047879764977813348206095309752129892630387918635008⟩,
    ⟨239454024221755655354370733696783512958032284229392433111, 761513241715217018101584796181404841916799206680995749225136524533633843200, 3027164372126740114265681687944608086573361278539626708992, 11848503753789765804934344832335510511751397172716356417768751898384067527644⟩,
    1461613141056895571715804155249215850178792541380, 340282366920938463463374607436063178752, 80998029914180154705339830, 1461501637330902918203684857065985196952627183616⟩
private def fwd11Raw : RawMPS :=
  ⟨
    ⟨1623413707, 0, 24771, 1405812736⟩,
    ⟨2557729556148621107445937125883822, 3560221607115001692160, 29427672301059303372079235072, 336085865417735781984363733845481⟩,
    ⟨224036731137977644818132183153392364225535738379682730806, 2140871539058939826033895842308479545176489984, 2981278512812090041582505789533079861747828443064096022703, 12422763917312674804852779700879277077002955088986112⟩,
    ⟨1213823933503161410837563948278526104449281769709709597301758091081166323630, 3396953280060980616046997780854468849542032536171960786133676875317248, 14829147414684979681170637883523243537032511105117237528437161976591619457024, 36288088213984761170846004900455422493691725210519796206005530793084387⟩,
    ⟨5131334411841424688118781731657857941064315406668599, 632533999105633015733138233588863456160287314521018164398591028995923116032, 1847271377066276926933459119, 8585145798407541481179661969632863090511456410154656098257343421724271575040⟩,
    ⟨411376413936263731823454767209915239218306066398693238295789486, 1197925652953131302136810244213569544191941595831022667130978011144651997184, 2977837616201617065233270485312554727283050721731191767040, 14845085407236039123371948607045643669492162029023215504854416208003352757731⟩,
    ⟨237728370776821009196080030824569794285957039329390908215, 632533999105633015495414994146454288388895402478180027970575053981938876416, 2942882617009889006992918451137091905451959818010946986159, 8578078383188481273767806369414488959766500267998449398525673994387409862656⟩,
    ⟨411376413936263731823454767209915239218306066398693238295789486, 1197925652953131302136810244213569544191941595831022667130978011144651997184, 2977837616201617065233270485312554727283050721731191767040, 14845085407236039123371948607045643669492162029023215504854416208003352757731⟩,
    ⟨237728370776821009196080030824569794285957039329390908215, 632533999105633015495414994146454288388895402478180027970575053981938876416, 2942882617009889006992918451137091905451959818010946986159, 8578078383188481273767806369414488959766500267998449398525673994387409862656⟩,
    ⟨411376413936263731823454767209915239218306066398693238295789486, 1197925652953131302136810244213569544191941595831022667130978011144651997184, 2977837616201617065233270485312554727283050721731191767040, 14845085407236039123371948607045643669492162029023215504854416208003352757731⟩,
    ⟨237728370776821009196080030824569794285957039329390908215, 632533999105633015495414994146454288388895402478180027970575053981938876416, 2942882617009889006992918451137091905451959818010946986159, 8578078383188481273767806369414488959766500267998449398525673994387409862656⟩,
    ⟨411376413936263731823454767209915239218306066398693238295789486, 1197925652953131302136810244213569544191941595831022667130978011144651997184, 2977837616201617065233270485312554727283050721731191767040, 14845085407236039123371948607045643669492162029023215504854416208003352757731⟩,
    ⟨237728370776821009196080030824569794285957039329390908215, 632533999105633015495414994146454288388895402478180027970575053981938876416, 2942882617009889006992918451137091905451959818010946986159, 8578078383188481273767806369414488959766500267998449398525673994387409862656⟩,
    ⟨411376413936263731823454767209915239218306066398693238295789486, 1197925652953131302136810244213569544191941595831022667130978011144651997184, 2977837616201617065233270485312554727283050721731191767040, 14845085407236039123371948607045643669492162029023215504854416208003352757731⟩,
    1461680043292491163823011178509132303267397915373, 340282366920938463463374607436063178752, 153533579091057905187709018, 2923003274661805836407369698046409561630468210688⟩
private def fwd12Raw : RawMPS :=
  ⟨
    ⟨1528781285, 0, 23327, 1508179968⟩,
    ⟨2550837277831792787794898492882792, 5810724384399624765440, 27578015797048920734872109056, 343374856378068558897595023362206⟩,
    ⟨289550801512866682051856391326661964388024814308561082662, 2742991659419266651199909001094078227369951232, 2917679947866222556198026514488819697457546023531228191480, 15040313349772321931395827992706237524202065560207360⟩,
    ⟨1701473723381995485832437721530456447557347769327502418135621971595720097640, 4933670240088567084685009692972375036717706265186182330324850351013888, 18073078625618093310221973529941396747450694260644891276423571863585770569728, 46829427360840661330864800140045267770476074585403434287222608407562385⟩,
    ⟨5043644938022776354202996846963332995343493648898343, 763282569095911532863120511857472147769684128404317831085696774011691859968, 2695946618127635173870885624, 8954427187565743991841112404934681775553546059752125911210559645494026436608⟩,
    ⟨304489967257322606120988130257939930922483686600306032488, 1694411241833175369626155234122642533451179456928486859833853071084415352832, 2914143572815596599724619618562008820113949689194881351680, 18096094520807466478554735928548207766923396590411406626146214952336416049298⟩,
    ⟨294430705788858896912099842937173519632214504668183681319, 763282569095911532568694849713551273633938488463991274786477612837157076992, 2875742721061142669328354963447489983846371351526557047544, 8947359772346683784496396699203552345142250487082684975609257023232559546368⟩,
    ⟨304489967257322606120988130257939930922483686600306032488, 1694411241833175369626155234122642533451179456928486859833853071084415352832, 2914143572815596599724619618562008820113949689194881351680, 18096094520807466478554735928548207766923396590411406626146214952336416049298⟩,
    ⟨294430705788858896912099842937173519632214504668183681319, 763282569095911532568694849713551273633938488463991274786477612837157076992, 2875742721061142669328354963447489983846371351526557047544, 8947359772346683784496396699203552345142250487082684975609257023232559546368⟩,
    ⟨304489967257322606120988130257939930922483686600306032488, 1694411241833175369626155234122642533451179456928486859833853071084415352832, 2914143572815596599724619618562008820113949689194881351680, 18096094520807466478554735928548207766923396590411406626146214952336416049298⟩,
    ⟨294430705788858896912099842937173519632214504668183681319, 763282569095911532568694849713551273633938488463991274786477612837157076992, 2875742721061142669328354963447489983846371351526557047544, 8947359772346683784496396699203552345142250487082684975609257023232559546368⟩,
    ⟨304489967257322606120988130257939930922483686600306032488, 1694411241833175369626155234122642533451179456928486859833853071084415352832, 2914143572815596599724619618562008820113949689194881351680, 18096094520807466478554735928548207766923396590411406626146214952336416049298⟩,
    ⟨294430705788858896912099842937173519632214504668183681319, 763282569095911532568694849713551273633938488463991274786477612837157076992, 2875742721061142669328354963447489983846371351526557047544, 8947359772346683784496396699203552345142250487082684975609257023232559546368⟩,
    ⟨304489967257322606120988130257939930922483686600306032488, 1694411241833175369626155234122642533451179456928486859833853071084415352832, 2914143572815596599724619618562008820113949689194881351680, 18096094520807466478554735928548207766923396590411406626146214952336416049298⟩,
    1461501637330902918204159940563391568921592092854, 267609622947102270313348070917439570006507520, 26959946667150735575638341505818476601028979438447808901030283532933, 5846006549323611672814739330865132078623730171904⟩
private def fwd13Raw : RawMPS :=
  ⟨
    ⟨24487, 1427046400, 1604801807, 0⟩,
    ⟨2543461701204356253898750435884790, 7920881970115050352674865152, 127143773174942374837608116845118685184, 345460364596832279002671707327506⟩,
    ⟨350754536722355915440891117691876435049400481705577438911, 3434315844109774371363010835571842999486382080, 2833009569233516001555761280174413645270943085330355082443, 17983777647356791089778478948870319543569059302866944⟩,
    ⟨2303968572471013166108117882656042552790494457393795548682965419493985844984, 6874787222875691810856274852222251518200920742655127706729837494272000, 21677446637766408718627613945018615089552695518370241867560825293951137677312, 58503084267716888362062307782865639333508908965430421598174054004558844⟩,
    ⟨860454520549130049555813009808275604630233674026131073676642161167901417151, 7225265706796371464970763544539340762245805852002318303726919015399424, 9074526524702604671807043765385112206544605186705770015809900980916374426827, 57721245814369519818108632660495581599008365524481620641536838266257408⟩,
    ⟨2302201725406234781778726147097907870381935805470249206748917840794864025336, 6847827276208541171060146335497900984609079913399870851229077951479808, 21707483037867641252229955316703419995999878364481946023905035572202293362688, 58557004161051189641642872803215693166962446656372064052294926515309564⟩,
    ⟨860454520549130049555813009808275604630233674026131073676642161167901417151, 7225265706796371464970763544539340762245805852002318303726919015399424, 9065692289378712750159223058852701732019115163910588815343269121105047803083, 57667325921035218538519298630321542337661091235636539496574631045758976⟩,
    ⟨2302201725406234781778726147097907870381935805470249206748917840794864025336, 6847827276208541171060146335497900984609079913399870851229077951479808, 21707483037867641252229955316703419995999878364481946023905035572202293362688, 58557004161051189641642872803215693166962446656372064052294926515309564⟩,
    ⟨860454520549130049555813009808275604630233674026131073676642161167901417151, 7225265706796371464970763544539340762245805852002318303726919015399424, 9065692289378712750159223058852701732019115163910588815343269121105047803083, 57667325921035218538519298630321542337661091235636539496574631045758976⟩,
    ⟨2302201725406234781778726147097907870381935805470249206748917840794864025336, 6847827276208541171060146335497900984609079913399870851229077951479808, 21707483037867641252229955316703419995999878364481946023905035572202293362688, 58557004161051189641642872803215693166962446656372064052294926515309564⟩,
    ⟨860454520549130049555813009808275604630233674026131073676642161167901417151, 7225265706796371464970763544539340762245805852002318303726919015399424, 9065692289378712750159223058852701732019115163910588815343269121105047803083, 57667325921035218538519298630321542337661091235636539496574631045758976⟩,
    ⟨2302201725406234781778726147097907870381935805470249206748917840794864025336, 6847827276208541171060146335497900984609079913399870851229077951479808, 21707483037867641252229955316703419995999878364481946023905035572202293362688, 58557004161051189641642872803215693166962446656372064052294926515309564⟩,
    ⟨860454520549130049555813009808275604630233674026131073676642161167901417151, 7225265706796371464970763544539340762245805852002318303726919015399424, 9065692289378712750159223058852701732019115163910588815343269121105047803083, 57667325921035218538519298630321542337661091235636539496574631045758976⟩,
    ⟨2302201725406234781778726147097907870381935805470249206748917840794864025336, 6847827276208541171060146335497900984609079913399870851229077951479808, 21707483037867641252229955316703419995999878364481946023905035572202293362688, 58557004161051189641642872803215693166962446656372064052294926515309564⟩,
    411376139330304433542016957450366331062631100755289182113390108, 401414434420653405470004563522545257163849728, 44601830679428326115542633798761125786637369, 26959946667150735585868830666389598497752135145878529789890274525184⟩
private def fwd14Raw : RawMPS :=
  ⟨
    ⟨25867, 1318322176, 1695239828, 0⟩,
    ⟨2535380428631959575160850333204041, 8478196772957394402214412288, 134309142839720446280118994808205410304, 342130629883274262783811884421207⟩,
    ⟨408988836750165340940748996786274378806327027213573055483, 4214842278007718893880119058875113526625370112, 2719796461152271469596523760306759198940325228671456333354, 21270694829713992277240548849666830536355380843249664⟩,
    ⟨3063712810325718427853838860515571742079177038398748134229182110853364612684, 9274223299004377413538343668685668433035171386550573003585067442765824, 25689956321878119531000559766378222569661085609305039619402254979353690767360, 70608100321267525629714339996521436686048497453880676781423156139135024⟩,
    ⟨902858850105456778080218313470453373666798120953858112880427944888932262908, 10595259040190201439304141255544718943378552465047693436573723770355712, 8876639653448248379058778816356499512444180028815199594022161488355249835563, 69583622347915801330996422422197507788200040034287852594362127403188224⟩,
    ⟨3065479657390496812183517938987618778648620765282897601059773042865362337356, 9274223299004377413535420665411006627198764016885140437545755577679872, 25735894345562357523568671910713193152482478827042639874749678857436502753280, 70662020214601826909290520511959497805555127230580416938339935348330545⟩,
    ⟨902858850105456778080218313470453373666798120953858112880427944888932262908, 10595259040190201439304141255544718943378552465047693436573723770355712, 8867805418124356457410958109824089037918690006020018393555529628543923211819, 69502742507914349411613882878573779799097332285852947159938472504983552⟩,
    ⟨3065479657390496812183517938987618778648620765282897601059773042865362337356, 9274223299004377413535420665411006627198764016885140437545755577679872, 25735894345562357523568671910713193152482478827042639874749678857436502753280, 70662020214601826909290520511959497805555127230580416938339935348330545⟩,
    ⟨902858850105456778080218313470453373666798120953858112880427944888932262908, 10595259040190201439304141255544718943378552465047693436573723770355712, 8867805418124356457410958109824089037918690006020018393555529628543923211819, 69502742507914349411613882878573779799097332285852947159938472504983552⟩,
    ⟨3065479657390496812183517938987618778648620765282897601059773042865362337356, 9274223299004377413535420665411006627198764016885140437545755577679872, 25735894345562357523568671910713193152482478827042639874749678857436502753280, 70662020214601826909290520511959497805555127230580416938339935348330545⟩,
    ⟨902858850105456778080218313470453373666798120953858112880427944888932262908, 10595259040190201439304141255544718943378552465047693436573723770355712, 8867805418124356457410958109824089037918690006020018393555529628543923211819, 69502742507914349411613882878573779799097332285852947159938472504983552⟩,
    ⟨3065479657390496812183517938987618778648620765282897601059773042865362337356, 9274223299004377413535420665411006627198764016885140437545755577679872, 25735894345562357523568671910713193152482478827042639874749678857436502753280, 70662020214601826909290520511959497805555127230580416938339935348330545⟩,
    ⟨902858850105456778080218313470453373666798120953858112880427944888932262908, 10595259040190201439304141255544718943378552465047693436573723770355712, 8867805418124356457410958109824089037918690006020018393555529628543923211819, 69502742507914349411613882878573779799097332285852947159938472504983552⟩,
    ⟨3065479657390496812183517938987618778648620765282897601059773042865362337356, 9274223299004377413535420665411006627198764016885140437545755577679872, 25735894345562357523568671910713193152482478827042639874749678857436502753280, 70662020214601826909290520511959497805555127230580416938339935348330545⟩,
    411376139330305895043654288353284534862311769901698609643021087, 557519991092735242996357794478366928892133376, 66902575877959028718573252508753282813480318, 53919893334301471170276159695448294077300585459040776560124616507392⟩
private def fwd15Raw : RawMPS :=
  ⟨
    ⟨27144, 1202978816, 1778927540, 0⟩,
    ⟨2526586102597838407844344668061005, 9029466946701665305880428544, 68455867284256831373312, 333334009302985292744754913613168⟩,
    ⟨462813653341498435224222959587926081113125286320258705621, 3295691232151389762237763693967607719725317366218752, 2568870544134682284750411498231514452211586403495339247389, 30723164520632212013768782848385351680⟩,
    ⟨378242358673662561694167146996166776336384944110617132370, 4021355943574284540152915342248820406635969866987076887063056357524395524096, 1234130990962131421711692323685587005326185829963040404083048448, 30130124792143976107425109299892763470687805952498781722119245048705504515378⟩,
    ⟨14747090826931863455304755802906181123074576281679834653063946333874391, 860454520553655186736350707035617269358448578268782148365770582312166490112, 80529360694781487098226578395484392243384709499168450596945241079498527, 8284745886748312378252088341812782896357951049701331097797008153307412168704⟩,
    ⟨4030178154759494656157740654880535928539521286911292904558758582120426667346, 12051098628473171973325289673444727536445490463494632533285935704440832, 30197183184128600707896985540502669261566478764481288992029868935538514067456, 81850398081469342423587728858371265517721570450725852817957922604586290⟩,
    ⟨860454520553655187199838327467469863050455736652955093492979420098495277271, 14720130880264249327888195433588138582324351279479450588725400462295040, 8272377957294863690471108044717211619687184258177427999808382664199470270239, 80421520908110358532043472010101427342491095892137894057437720668536832⟩,
    ⟨4030178154759494656157740654880535928539521286911292904558758582120426667346, 12051098628473171973325289673444727536445490463494632533285935704440832, 30197183184128600707896985540502669261566478764481288992029868935538514067456, 81850398081469342423587728858371265517721570450725852817957922604586290⟩,
    ⟨860454520553655187199838327467469863050455736652955093492979420098495277271, 14720130880264249327888195433588138582324351279479450588725400462295040, 8272377957294863690471108044717211619687184258177427999808382664199470270239, 80421520908110358532043472010101427342491095892137894057437720668536832⟩,
    ⟨4030178154759494656157740654880535928539521286911292904558758582120426667346, 12051098628473171973325289673444727536445490463494632533285935704440832, 30197183184128600707896985540502669261566478764481288992029868935538514067456, 81850398081469342423587728858371265517721570450725852817957922604586290⟩,
    ⟨860454520553655187199838327467469863050455736652955093492979420098495277271, 14720130880264249327888195433588138582324351279479450588725400462295040, 8272377957294863690471108044717211619687184258177427999808382664199470270239, 80421520908110358532043472010101427342491095892137894057437720668536832⟩,
    ⟨4030178154759494656157740654880535928539521286911292904558758582120426667346, 12051098628473171973325289673444727536445490463494632533285935704440832, 30197183184128600707896985540502669261566478764481288992029868935538514067456, 81850398081469342423587728858371265517721570450725852817957922604586290⟩,
    ⟨860454520553655187199838327467469863050455736652955093492979420098495277271, 14720130880264249327888195433588138582324351279479450588725400462295040, 8272377957294863690471108044717211619687184258177427999808382664199470270239, 80421520908110358532043472010101427342491095892137894057437720668536832⟩,
    ⟨4030178154759494656157740654880535928539521286911292904558758582120426667346, 12051098628473171973325289673444727536445490463494632533285935704440832, 30197183184128600707896985540502669261566478764481288992029868935538514067456, 81850398081469342423587728858371265517721570450725852817957922604586290⟩,
    822752278660607405582396583997814458082587442621628472581187515, 26959946667150735575639077432111439948811603422676403102101891842048, 411376139330301510650246361919550356864429023874648140178277983, 1766954904565052932525630745554122757901047479622373458259628170862919680⟩
private def fwd16Raw : RawMPS :=
  ⟨
    ⟨28307, 1081802752, 1855144059, 0⟩,
    ⟨2516999494939275573426906399734765, 9580737120445936209546444800, 146978347174545440966621661490375098368, 318991296454115857611232395664215⟩,
    ⟨508599164492339234531082907205623085705050736035335531844, 5887398875820191530186219913593081523171426304, 2368663420352155211347398591653269567196609134464611270583, 28804735770154794463277770387507526149836379636367360⟩,
    ⟨5229867311744017615961657108836063430390866616880874217881056810048642382838, 14935813744610569092267519712354570715859099166850022922669869359955968, 34950001788383277306561334639459183204780724674524419578618580266947071180800, 89803582348278781162162443010583359208093433991483052126832098224904953⟩,
    ⟨690837202340278187695743712905976490267387809442780146545926707356599610694, 19357241707014159372570922920585677669479589186439035489804655005859840, 7238772424400331609747859085429859205652403543134459350543832559533803388857, 88428625068260375656707402054844918726327305544970710840654180479139840⟩,
    ⟨5245768935327023074927715224400141460925972448061090511436070824190127930358, 14962773691277719732057802222529597637778125255565488826477375997870080, 35047178376946088444684488982176574882951693024595505954013798844939565334528, 89911422134947383721319188546371474150668928512683339396293584614333177⟩,
    ⟨689070355275499803366160413943731934420657407342219694871522081499374447942, 19330281760347008732776255905498658038805952042016494917323551395610624, 7226404494946882919440967564867267012148905949155495643989116064995193601977, 88266865388257471817940861465960131840011389504733356060256718420967424⟩,
    ⟨5245768935327023074927715224400141460925972448061090511436070824190127930358, 14962773691277719732057802222529597637778125255565488826477375997870080, 35047178376946088444684488982176574882951693024595505954013798844939565334528, 89911422134947383721319188546371474150668928512683339396293584614333177⟩,
    ⟨689070355275499803366160413943731934420657407342219694871522081499374447942, 19330281760347008732776255905498658038805952042016494917323551395610624, 7226404494946882919440967564867267012148905949155495643989116064995193601977, 88266865388257471817940861465960131840011389504733356060256718420967424⟩,
    ⟨5245768935327023074927715224400141460925972448061090511436070824190127930358, 14962773691277719732057802222529597637778125255565488826477375997870080, 35047178376946088444684488982176574882951693024595505954013798844939565334528, 89911422134947383721319188546371474150668928512683339396293584614333177⟩,
    ⟨689070355275499803366160413943731934420657407342219694871522081499374447942, 19330281760347008732776255905498658038805952042016494917323551395610624, 7226404494946882919440967564867267012148905949155495643989116064995193601977, 88266865388257471817940861465960131840011389504733356060256718420967424⟩,
    ⟨5245768935327023074927715224400141460925972448061090511436070824190127930358, 14962773691277719732057802222529597637778125255565488826477375997870080, 35047178376946088444684488982176574882951693024595505954013798844939565334528, 89911422134947383721319188546371474150668928512683339396293584614333177⟩,
    ⟨689070355275499803366160413943731934420657407342219694871522081499374447942, 19330281760347008732776255905498658038805952042016494917323551395610624, 7226404494946882919440967564867267012148905949155495643989116064995193601977, 88266865388257471817940861465960131840011389504733356060256718420967424⟩,
    ⟨5245768935327023074927715224400141460925972448061090511436070824190127930358, 14962773691277719732057802222529597637778125255565488826477375997870080, 35047178376946088444684488982176574882951693024595505954013798844939565334528, 89911422134947383721319188546371474150668928512683339396293584614333177⟩,
    1645510834422945813340645011076297512077124789193053624221068269, 26959946667150735575639278139158509092053869168941338497973731196928, 411376139330301510739449682996040087647997651479454846997118704, 1767008824458393511098534946892944711081629784189415885108894578558107648⟩
private def fwd17Raw : RawMPS :=
  ⟨
    ⟨29342, 955973632, 1922971899, 0⟩,
    ⟨2506382921168340897270335843105304, 10142887626566738775784816640, 152352374423128992007275617971980992512, 299181754558028990545083941003765⟩,
    ⟨540684395606656768821576831771710455788701279103622345020, 6667925313176084145258058758185229520520478720, 2107181368692626548396076334438262526044980868142737930258, 32870633325209362622497496012909022454439841615577088⟩,
    ⟨6735221010935201064775342647859711816163173426671066664147062456488829942311, 17470049965451147224135282543118196345388737024298183159575267281731584, 39992583311262020311352597360245619549676773630050551980500085735724400443392, 91663818668312175306749267812687003896607883453836670770565189438808430⟩,
    ⟨353369412975422927426993587543924975615905572330274797122947156500923052350, 23697793120425412379512313174723766049155462859107429311840816373891072, 5751087195857754756262031123329334192399051910408874748106881542173709580311, 90315821334967197548186529904061278460608045925255012879780791153852416⟩,
    ⟨6759956869842098445388838346070983849009174501513589883530910777571223042599, 17497009912118297863927026554930554170225966799055291166017059026894848, 40125096841120399136064352661896137820447574964004850116708945703572089405440, 91771658454980777865901628843563126114851955571887914749817708435480943⟩,
    ⟨351602565910644543097410290043182057100078088433399178164825550299630432574, 23670833173758261739717646159636746418481825714684888739359712763641856, 5738719266404306065955139602766741998895554316509140412973802255784108898327, 90127101708297143069625322300089471948810789599129945155432721814650880⟩,
    ⟨6759956869842098445388934127042287967062821898202786777854886948766359517735, 17497009912118297863927026554930554170225966799055291166017059026894848, 40123329994055620751734769364395394901931747480107974497750824097370796785664, 91771658454980777865901628843563126114851955571887914749817708435480943⟩,
    ⟨351602565910644543097410290043182057100078088433399178164825550299630432574, 23670833173758261739717646159636746418481825714684888739359712763641856, 5738719266404306065955139602766741998895554316509140412973802255784108898327, 90127101708297143069625322300089471948810789599129945155432721814650880⟩,
    ⟨6759956869842098445388934127042287967062821898202786777854886948766359517735, 17497009912118297863927026554930554170225966799055291166017059026894848, 40123329994055620751734769364395394901931747480107974497750824097370796785664, 91771658454980777865901628843563126114851955571887914749817708435480943⟩,
    ⟨351602565910644543097410290043182057100078088433399178164825550299630432574, 23670833173758261739717646159636746418481825714684888739359712763641856, 5738719266404306065955139602766741998895554316509140412973802255784108898327, 90127101708297143069625322300089471948810789599129945155432721814650880⟩,
    ⟨6759956869842098445388934127042287967062821898202786777854886948766359517735, 17497009912118297863927026554930554170225966799055291166017059026894848, 40123329994055620751734769364395394901931747480107974497750824097370796785664, 91771658454980777865901628843563126114851955571887914749817708435480943⟩,
    ⟨351602565910644543097410290043182057100078088433399178164825550299630432574, 23670833173758261739717646159636746418481825714684888739359712763641856, 5738719266404306065955139602766741998895554316509140412973802255784108898327, 90127101708297143069625322300089471948810789599129945155432721814650880⟩,
    ⟨6759956869842098445388934127042287967062821898202786777854886948766359517735, 17497009912118297863927026554930554170225966799055291166017059026894848, 40123329994055620751734769364395394901931747480107974497750824097370796785664, 91771658454980777865901628843563126114851955571887914749817708435480943⟩,
    3291015391744150393993976862751499000936104460117271880298164144, 53919893334301471151277775750533657774920106532196525337629111418880, 822752278660603021411996109549387304446609651982169260305430353, 1767062744351727812569712530560826813890298103199038507300552982837329920⟩
private def fwd18Raw : RawMPS :=
  ⟨
    ⟨30239, 827326464, 1981755728, 0⟩,
    ⟨2494340240471909655364617197877184, 10738888055636750958914961408, 81128780471777368276992, 274222350666443631554996587211046⟩,
    ⟨551603468718873709533566209766614847159361943658062443699, 7247745043613805126706130476058220706013970432, 1775816040745690230875476412982031526072302902510501441625, 359224476551550174601768029090417213440⟩,
    ⟨8562140875916050461160663801265790576882442745383717363617989115071701809111, 18871968014895659227303697086483399883155093905767501036695797771534336, 44907951845477542394829969885243309378725454625269854104979763893441690664960, 84330713174848990466262384117448408632306346699116570129019974681897070⟩,
    ⟨155482541731762420146636565639682771665208928444722092498513373240076825782, 26555547467143938505695193849126537983337450298767229596511201431977984, 4525137532633316619003668108673212330108280311415316923367043167, 3973722301001894538989015949029299982344205776875944101214855874095676915712⟩,
    ⟨8599263590163893385503008410499083522335894313479859055854862859163266545623, 398644516694848425793769334158939164826609719488922255360, 45065285645830485559004783156373117132029890692573604238914580449748962443264, 5347891589279449948882445922061580909781748124800582322650884207⟩,
    ⟨26501627573809078918157675830540429174024822630167914812046043508667574, 155482541731762420704944515285172821065659812081014841962700233440256131072, 3964887849998429278386792372236696964343357434978887209461851082917924319327, 4525139282013611975881270811536457148482155799203252718436089856⟩,
    ⟨8599263590163893385503008410499083522335894313479859055854862859163266545623, 398644516694848425793769334158939164826609719488922255360, 45063518798765707174675199858872374213514063208676728619956458843547669823488, 5347891589279449948882445922061580909781748124800582322650884207⟩,
    ⟨26501627573809078918157675830540429174024822630167914812046043508667574, 155482541731762420704944515285172821065659812081014841962700233440256131072, 3964887849998429278386792372236696964343357434978887209461851082917924319327, 4525139282013611975881270811536457148482155799203252718436089856⟩,
    ⟨8599263590163893385503008410499083522335894313479859055854862859163266545623, 398644516694848425793769334158939164826609719488922255360, 45063518798765707174675199858872374213514063208676728619956458843547669823488, 5347891589279449948882445922061580909781748124800582322650884207⟩,
    ⟨26501627573809078918157675830540429174024822630167914812046043508667574, 155482541731762420704944515285172821065659812081014841962700233440256131072, 3964887849998429278386792372236696964343357434978887209461851082917924319327, 4525139282013611975881270811536457148482155799203252718436089856⟩,
    ⟨8599263590163893385503008410499083522335894313479859055854862859163266545623, 398644516694848425793769334158939164826609719488922255360, 45063518798765707174675199858872374213514063208676728619956458843547669823488, 5347891589279449948882445922061580909781748124800582322650884207⟩,
    ⟨26501627573809078918157675830540429174024822630167914812046043508667574, 155482541731762420704944515285172821065659812081014841962700233440256131072, 3964887849998429278386792372236696964343357434978887209461851082917924319327, 4525139282013611975881270811536457148482155799203252718436089856⟩,
    ⟨8599263590163893385503008410499083522335894313479859055854862859163266545623, 398644516694848425793769334158939164826609719488922255360, 45063518798765707174675199858872374213514063208676728619956458843547669823488, 5347891589279449948882445922061580909781748124800582322650884207⟩,
    80879840001452206726914957615219834210980230458561621356812596966144, 5347902365497391873160260789634369724322754485497931447098081280, 242639520023187925386905450355051635639419136936063625212217004797865, 1766847065601136608244011595944840255738327223131342983704950976498630656⟩
private def fwd19Raw : RawMPS :=
  ⟨
    ⟨30987, 698286080, 2030774687, 0⟩,
    ⟨2480158399386652492396818055656670, 11408632959703255521702182912, 160893702755418782827912232258932375552, 244588522663217084700394556240055⟩,
    ⟨534266257934370503245178732348227644254688342553300858785, 2683324409989811117126745562209522004220952092999680, 1376659900558660437839732083565025625114335906093063284926, 40305292154313352173496324283602224595336667183710208⟩,
    ⟨10701792671362673884665229827408783559227178309522723382192761023101028496639, 18332769081552246358673327669903908215318854415498872337809671796555776, 49128949483236393574980818093937917199260446864987314110358745490425966690304, 66860667734533586692697535109287598596499119549554138578623797168975818⟩,
    ⟨46485516840168934189027000454852275597452195538403064287934314404, 773905516000506145436405004560292229376082644870066374213444948560378658816, 2229760995753612034401765858668438684673423024529919558242453248846037919940, 66294508854548531702220493350275147636170615633126804150205072774529024⟩,
    ⟨10745963847982133492902226178702212236909939749830854037913787512909128758527, 18386688974886547638274353713176594700011758181796757927314497302691840, 49284432024936891395968344413738114549801444994194881015162038356712480440320, 66860667734533586692671228079815642250510109760475867432011277350744012⟩,
    ⟨46485516840073153217722882401204878908255301214426893092797839268, 772138615015834426805542119187020774151891539684956370595544232457994043392, 2222693607494498497083528449636771128663760485552385814238125401716169517252, 66105789227878477223659285746303341124373359307001736425856999140360192⟩,
    ⟨10745963847982133492902226178702212236909939749830854037913787512909128758527, 18386688974886547638274353713176594700011758181796757927314497302691840, 49282665177872113011638856897208675749339264906987202290527892921706324295680, 66860667734533586692671228079815642250510109760475867432011277350744012⟩,
    ⟨46485516840073153217722882401204878908255301214426893092797839268, 772138615015834426805542119187020774151891539684956370595544232457994043392, 2222693607494498497083528449636771128663760485552385814238125401716169517252, 66105789227878477223659285746303341124373359307001736425856999140360192⟩,
    ⟨10745963847982133492902226178702212236909939749830854037913787512909128758527, 18386688974886547638274353713176594700011758181796757927314497302691840, 49282665177872113011638856897208675749339264906987202290527892921706324295680, 66860667734533586692671228079815642250510109760475867432011277350744012⟩,
    ⟨46485516840073153217722882401204878908255301214426893092797839268, 772138615015834426805542119187020774151891539684956370595544232457994043392, 2222693607494498497083528449636771128663760485552385814238125401716169517252, 66105789227878477223659285746303341124373359307001736425856999140360192⟩,
    ⟨10745963847982133492902226178702212236909939749830854037913787512909128758527, 18386688974886547638274353713176594700011758181796757927314497302691840, 49282665177872113011638856897208675749339264906987202290527892921706324295680, 66860667734533586692671228079815642250510109760475867432011277350744012⟩,
    ⟨46485516840073153217722882401204878908255301214426893092797839268, 772138615015834426805542119187020774151891539684956370595544232457994043392, 2222693607494498497083528449636771128663760485552385814238125401716169517252, 66105789227878477223659285746303341124373359307001736425856999140360192⟩,
    ⟨10745963847982133492902226178702212236909939749830854037913787512909128758527, 18386688974886547638274353713176594700011758181796757927314497302691840, 49282665177872113011638856897208675749339264906987202290527892921706324295680, 66860667734533586692671228079815642250510109760475867432011277350744012⟩,
    7816159201479199473597631288824914955679075467577566626601530841, 107839786668602942312785126329043603486240848732866610854373225070592, 411376139330301511341569122791635211034393687626124909764093991, 1767116664245080945346156195838132352216350080039904657661624841637199872⟩
private def fwd20Raw : RawMPS :=
  ⟨
    ⟨31586, 571539456, 2070028817, 0⟩,
    ⟨2462965888124193077634766684713331, 12200479371550837631134728192, 164003888573681139079727895888798416896, 211151856498332893416444838033522⟩,
    ⟨486088429368399122260538197683323771713472753565528259077, 4479509275547549722293202304631750867745247494930432, 929841669427001386134308897978080664093343777017642033525, 42871689029469470155723784021387933343101400582717440⟩,
    ⟨21163411617078770530956796005608125478949581216, 13104720289274921990610695160122885581725597235442472220761840868507934261248, 13575418875001685234459277659813712141491719792064248697938771968, 51996584758239019865642051815024403133109016472897034495848735862990689023824⟩,
    ⟨1358728470528924630889534205539385623222810732574063517448714050487730600456, 63763320427506317497998191405829308604332416982374299511158472704, 42542796252178418582496637141134634367850146272641482415921432927609211, 897558308907419239428357915837835472987245369379430688398420892597163655168⟩,
    ⟨21341817918949382278571220149741756476848566687, 13150658366879053317477596622152516927802160643735698129251756828075166269440, 13575418875001685234459277659699481610603953510447631150431010816, 52116730331684003332884111600551693783317833671886131586589386250172154001234⟩,
    ⟨1355194722479474527929088021203869612151894417506023434451325875877924862472, 63763320427506318959499828736732226887245412212921656760634966016, 42434956465509816214879911689022663139948817632414939549664221671596411, 895791461842640855098774618337092554471417885482555069440299286391576068096⟩,
    ⟨21341817918949382278571220149741756476848566687, 13150658366879053317477692403123821045855808040424895023575732999270302744576, 13575418875001685234459277659699481610603953510447631150431010816, 52116730331684003332884207381522997901371481068575328480913362421367290476370⟩,
    ⟨1355194722479474527929088021203869612151894417506023434451325875877924862472, 63763320427506318959499828736732226887245412212921656760634966016, 42434956465509816214879911689022663139948817632414939549664221671596411, 895791461842640855098774618337092554471417885482555069440299286391576068096⟩,
    ⟨21341817918949382278571220149741756476848566687, 13150658366879053317477692403123821045855808040424895023575732999270302744576, 13575418875001685234459277659699481610603953510447631150431010816, 52116730331684003332884207381522997901371481068575328480913362421367290476370⟩,
    ⟨1355194722479474527929088021203869612151894417506023434451325875877924862472, 63763320427506318959499828736732226887245412212921656760634966016, 42434956465509816214879911689022663139948817632414939549664221671596411, 895791461842640855098774618337092554471417885482555069440299286391576068096⟩,
    ⟨21341817918949382278571220149741756476848566687, 13150658366879053317477692403123821045855808040424895023575732999270302744576, 13575418875001685234459277659699481610603953510447631150431010816, 52116730331684003332884207381522997901371481068575328480913362421367290476370⟩,
    ⟨1355194722479474527929088021203869612151894417506023434451325875877924862472, 63763320427506318959499828736732226887245412212921656760634966016, 42434956465509816214879911689022663139948817632414939549664221671596411, 895791461842640855098774618337092554471417885482555069440299286391576068096⟩,
    ⟨21341817918949382278571220149741756476848566687, 13150658366879053317477692403123821045855808040424895023575732999270302744576, 13575418875001685234459277659699481610603953510447631150431010816, 52116730331684003332884207381522997901371481068575328480913362421367290476370⟩,
    1766981864511720083261175692338943882217835530129628329971593038650177595, 10695798453893068819280031111269965257199238137669755530098245632, 215679573374868495017427775561606086167680585489036588976962912329981, 227994255428044526009747033928764020962994298028032⟩
private def fwd21Raw : RawMPS :=
  ⟨
    ⟨32041, 449904640, 2099845841, 0⟩,
    ⟨2441019687108553512864992088124807, 13174873582160228745947906048, 166366383644314476924876910067398213632, 174783935703922961909056073121824⟩,
    ⟨413582234091181755649458903962743613334342933294484585445, 6012622508340668898549431566641911646285144606310400, 471242378825604836198408503703779921311301038537073236659, 44280576607862245369109792154005307542383223619190784⟩,
    ⟨15737306805981069223877153465640859823832375016714865655121494178415068999102, 11350140426503394671086096695691652912582101898255978303343773236592640, 53042515731731622026119011665231716945225055817349394737184567266141442670592, 18171004053659531221833564877156863203342378317865354083471619415621327⟩,
    ⟨80629742558128241968111085623564992722111057732287443399318993896, 1754496470570642617137608309676524935368104388501589472626851476144888545280, 181985247672173586397729112571896167010693411911357810905166700726210075319, 18710210391823268820943618057992786588256535653617050736969573820530688⟩,
    ⟨15774410594341415294794763036247350641870398891050541499305490527216623054270, 11377100373170545310950915789370555883329515911022123001924474084786176, 53104355378998865477635749788353416073158057766267585470896164243115992940544, 18144044106992380582033051900122010228249434327864453135301636968693457⟩,
    ⟨80218366418797940457572343327925655095865373765879048433481841640, 1749195902416360796998218622507281092800991263253046355726178795505921097728, 181985247672173586397920674514504403117988205052067112028772774409560726199, 18656290498488967541355745529456078229827465049604685875027018237607936⟩,
    ⟨15774410594341415294794858817218654759924046287739738393629466698411759529406, 11377100373170545310950915789370555883329515911022123001924474084786176, 53104355378998865477635845569324720191211705162956782365220140414311129415680, 18144044106992380582033051900122010228249434327864453135301636968693457⟩,
    ⟨80218366418797940457572343327925655095865373765879048433481841640, 1749195902416360796998218622507281092800991263253046355726178795505921097728, 181985247672173586397920674514504403117988205052067112028772774409560726199, 18656290498488967541355745529456078229827465049604685875027018237607936⟩,
    ⟨15774410594341415294794858817218654759924046287739738393629466698411759529406, 11377100373170545310950915789370555883329515911022123001924474084786176, 53104355378998865477635845569324720191211705162956782365220140414311129415680, 18144044106992380582033051900122010228249434327864453135301636968693457⟩,
    ⟨80218366418797940457572343327925655095865373765879048433481841640, 1749195902416360796998218622507281092800991263253046355726178795505921097728, 181985247672173586397920674514504403117988205052067112028772774409560726199, 18656290498488967541355745529456078229827465049604685875027018237607936⟩,
    ⟨15774410594341415294794858817218654759924046287739738393629466698411759529406, 11377100373170545310950915789370555883329515911022123001924474084786176, 53104355378998865477635845569324720191211705162956782365220140414311129415680, 18144044106992380582033051900122010228249434327864453135301636968693457⟩,
    ⟨80218366418797940457572343327925655095865373765879048433481841640, 1749195902416360796998218622507281092800991263253046355726178795505921097728, 181985247672173586397920674514504403117988205052067112028772774409560726199, 18656290498488967541355745529456078229827465049604685875027018237607936⟩,
    ⟨15774410594341415294794858817218654759924046287739738393629466698411759529406, 11377100373170545310950915789370555883329515911022123001924474084786176, 53104355378998865477635845569324720191211705162956782365220140414311129415680, 18144044106992380582033051900122010228249434327864453135301636968693457⟩,
    1766847077942439619458151998024963483820711060961602186991996481799485996, 134799733335753677920575968637236332450130937908092569185243671756800, 1583352909095679871550230631874697583923370584, 134800967514388482981501012036623140666686428340142070314155647172608⟩
private def fwd22Raw : RawMPS :=
  ⟨
    ⟨32365, 335937536, 2121077766, 0⟩,
    ⟨2412180635951313705394519976143139, 14385008327594472549828788224, 53532451348678908772352, 136673244372918055588219330774931⟩,
    ⟨334754494707892597497651428755538360873587890671893642572, 7102898648752130494259728680409804046144121655197696, 39557541161289880204309423990546627469940848810508555426, 44572876935338294141391236335989002009937834145742848⟩,
    ⟨39606138445016908144763472312711943096689518948, 18670279808300821462743299796411361910777943832538228054039877433968226729984, 27150837750003370468918555981261043778642289847156481299341639680, 52160859315986928849485578675213318274736797734496765244598207993367725360668⟩,
    ⟨1883470455991037901846933397500435527878312099816306841996277001801311485263, 92971026319960332058881080884754922232979343644146218112586547200, 17669360343301713638691124178076134018988506221828628929219882277884007586, 44315652647168395510154308743894399573087144636317696⟩,
    ⟨40475867848041968338255716011049727564046625124, 18691482000038108741846927890763551263311284279483262377025746632852243480576, 27150837750003370468918556661680393308480241434283330839622189056, 52173227245440377539779156643687730536425907147022684803734654329909059536415⟩,
    ⟨1879936734901534466037127007831934603827026458385411181539461308295115996495, 92559650180630032009843975920018502889646654908285180396225888256, 17669360343301713638691124178076134018988505904915978872162531903708206242, 44318575650443057315990716113559832139126443616501760⟩,
    ⟨40475867848041968338255716011049727564046625124, 18691482000038108741846927889302049625980381361279577544309463613196310937600, 27150837750003370468918556661680393308480241434283330839622189056, 52171460398375599155449669127158269435218528529191864543382236246541397411359⟩,
    ⟨1879936734901534466037127007831934603827026458385411181539461308295115996495, 92559650180630032009843975920018502889646654908285180396225888256, 17669360343301713638691124178076134018988505904915978872162531903708206242, 44318575650443057315990716113559832139126443616501760⟩,
    ⟨40475867848041968338255716011049727564046625124, 18691482000038108741846927889302049625980381361279577544309463613196310937600, 27150837750003370468918556661680393308480241434283330839622189056, 52171460398375599155449669127158269435218528529191864543382236246541397411359⟩,
    ⟨1879936734901534466037127007831934603827026458385411181539461308295115996495, 92559650180630032009843975920018502889646654908285180396225888256, 17669360343301713638691124178076134018988505904915978872162531903708206242, 44318575650443057315990716113559832139126443616501760⟩,
    ⟨40475867848041968338255716011049727564046625124, 18691482000038108741846927889302049625980381361279577544309463613196310937600, 27150837750003370468918556661680393308480241434283330839622189056, 52171460398375599155449669127158269435218528529191864543382236246541397411359⟩,
    ⟨1879936734901534466037127007831934603827026458385411181539461308295115996495, 92559650180630032009843975920018502889646654908285180396225888256, 17669360343301713638691124178076134018988505904915978872162531903708206242, 44318575650443057315990716113559832139126443616501760⟩,
    ⟨40475867848041968338255716011049727564046625124, 18691482000038108741846927889302049625980381361279577544309463613196310937600, 27150837750003370468918556661680393308480241434283330839622189056, 52171460398375599155449669127158269435218528529191864543382236246541397411359⟩,
    1766954904565052932525600054019738808939765204212644428107675580225321906, 14809559847196127768623835778662971577978865565936877741690060800, 2879689469227729055972039895079873654606706941908805166000706654, 428219979758371497048935963793673401205352025817088⟩
private def fwd23Raw : RawMPS :=
  ⟨
    ⟨32576, 231931904, 2134904275, 0⟩,
    ⟨2373596520801701884653053907395665, 15863524604983164030494441472, 169144262463630585171034926482927910912, 98008249673287465259117234376360⟩,
    ⟨280542464956184394090684353759307471790936689111266786894, 7680191104174051112911211977179147143789989808832512, 16279544040365790594093206397945951511625863006, 338533999325099116752261982815728534850518422635428184064⟩,
    ⟨22149194804061825955781020074977575205498319563396881109849044608830330004637, 3316073440059528702393542425493360446735470946428981009129067748786176, 49496462596478561044066217018252729038457372206891948612816339429587796295680, 342608730200197618899881137892556536113369895643216104729⟩,
    ⟨98318916417057685556846391337369955057046007952787065075356696144, 1763320757674214360199442162467988952495454996403239291128989606063746646016, 35345676318287843398959422144539025857001704234161726007921688201075822422, 28796392862576309659901990704009431632754298158737999629891141632⟩,
    ⟨22154495345256161108772356053706643103914683867450341803707888838360919925917, 3289113493392378062815177652731314447955979141532414668848337860427776, 49503529957777727914233910413588685627202463303446998983222212225615917940736, 346152631984590340679492287000550179951884557606446976285⟩,
    ⟨97907540277631603075003530988083220741603429662402498914383068752, 1759787036584710924389635774260989665775072273176028463388456932213483765760, 35345649358341176248319627477523938837365837904017956068398988633416601430, 28796392862672093554209383419462664729320857915280210119712833536⟩,
    ⟨22154495345256161108772356053706620803169485336827200267989616189999413945501, 3289113493392378062813716151093983545037775456699698385828681927884800, 49503529957777727914233910413588685627202463303446998983222212225615917940736, 346152631984590340679492287000550179951884557606446976285⟩,
    ⟨97907540277631603075003530988083220741603429662402498914383068752, 1759787036584710924389635774260989665775072273176028463388456932213483765760, 35345649358341176248319627477523938837365837904017956068398988633416601430, 28796392862672093554209383419462664729320857915280210119712833536⟩,
    ⟨22154495345256161108772356053706620803169485336827200267989616189999413945501, 3289113493392378062813716151093983545037775456699698385828681927884800, 49503529957777727914233910413588685627202463303446998983222212225615917940736, 346152631984590340679492287000550179951884557606446976285⟩,
    ⟨97907540277631603075003530988083220741603429662402498914383068752, 1759787036584710924389635774260989665775072273176028463388456932213483765760, 35345649358341176248319627477523938837365837904017956068398988633416601430, 28796392862672093554209383419462664729320857915280210119712833536⟩,
    ⟨22154495345256161108772356053706620803169485336827200267989616189999413945501, 3289113493392378062813716151093983545037775456699698385828681927884800, 49503529957777727914233910413588685627202463303446998983222212225615917940736, 346152631984590340679492287000550179951884557606446976285⟩,
    ⟨97907540277631603075003530988083220741603429662402498914383068752, 1759787036584710924389635774260989665775072273176028463388456932213483765760, 35345649358341176248319627477523938837365837904017956068398988633416601430, 28796392862672093554209383419462664729320857915280210119712833536⟩,
    ⟨22154495345256161108772356053706620803169485336827200267989616189999413945501, 3289113493392378062813716151093983545037775456699698385828681927884800, 49503529957777727914233910413588685627202463303446998983222212225615917940736, 346152631984590340679492287000550179951884557606446976285⟩,
    1766847079587944176779358041161165455134181658094919999663722405652626650, 107839786668602942400473886521463607800952249072343431033665489666048, 107839786668602942302555819105245744781379089350071630852873407696681, 4525194026549506543193272567448916204329334303351394663315537920⟩
private def fwd24Raw : RawMPS :=
  ⟨
    ⟨32699, 139395072, 2142963791, 0⟩,
    ⟨2322969724946693704385848651636503, 17588661749573239862800154624, 26194376635057517232128, 60452764778495495074539351594315⟩,
    ⟨299219754371280975908580515384756352939025512375049551612, 7810264749896493564763224378744451921968269761773568, 19067137205343492924754145389770138958000360180, 653652458093098007622909839256287068567553975524230430720⟩,
    ⟨822752278660603097279176533587622988850508246525181558248202097, 26654655924604519349313638752364043499510951702490992554089985721045958524928, 10972738608405128327987718097819822101268828699963492563641933563035648, 45190647375836735997752000505344713653149168546451195687878709211992118285236⟩,
    ⟨1425851242864956255915630662048067183836683845211265385217128585562039549694, 95439283155942754952042987608471222320397834567696829559529209856, 39080789730294262001244258876416201637105472395530978397286763235, 120157193181997009818781451148875457782699090220997441050835838383863889920⟩,
    ⟨411376139330301589639533155290502653384380367376740740495990641, 26645821608400787426225871617927477469409262513577781509678700494278346407936, 10945778661737967248067178933868017305466342359790260072362975193661440, 45263088105492649755264915707259856630252392385106216088244330512842143847351⟩,
    ⟨1424084341880284537284671994241989973227947617509360351882414521145477857022, 95439283155942757875046262270271866430908965172634619850041786368, 39080789730294262001244258876411008785648591042232751591951895267, 120157166222050342668429003780277636576436994341559736167666322375922679808⟩,
    ⟨411376139330301589617232410091972030242844649104092378990075761, 26645821608400787426225775834033170076693809280481216158847977898400519553024, 10945778661737967343848150237986070958055328415219411677064666659356672, 45263088105492649755264915707259856630252392385106216088244330512842143847351⟩,
    ⟨1424084341880284537284671994241989973227947617509360351882414521145477857022, 95439283155942757875046262270271866430908965172634619850041786368, 39080789730294262001244258876411008785648591042232751591951895267, 120157166222050342668429003780277636576436994341559736167666322375922679808⟩,
    ⟨411376139330301589617232410091972030242844649104092378990075761, 26645821608400787426225775834033170076693809280481216158847977898400519553024, 10945778661737967343848150237986070958055328415219411677064666659356672, 45263088105492649755264915707259856630252392385106216088244330512842143847351⟩,
    ⟨1424084341880284537284671994241989973227947617509360351882414521145477857022, 95439283155942757875046262270271866430908965172634619850041786368, 39080789730294262001244258876411008785648591042232751591951895267, 120157166222050342668429003780277636576436994341559736167666322375922679808⟩,
    ⟨411376139330301589617232410091972030242844649104092378990075761, 26645821608400787426225775834033170076693809280481216158847977898400519553024, 10945778661737967343848150237986070958055328415219411677064666659356672, 45263088105492649755264915707259856630252392385106216088244330512842143847351⟩,
    ⟨1424084341880284537284671994241989973227947617509360351882414521145477857022, 95439283155942757875046262270271866430908965172634619850041786368, 39080789730294262001244258876411008785648591042232751591951895267, 120157166222050342668429003780277636576436994341559736167666322375922679808⟩,
    ⟨411376139330301589617232410091972030242844649104092378990075761, 26645821608400787426225775834033170076693809280481216158847977898400519553024, 10945778661737967343848150237986070958055328415219411677064666659356672, 45263088105492649755264915707259856630252392385106216088244330512842143847351⟩,
    1766954904565052932525600056539724037220835335259700128905626007921262001, 13575431429205290465971421706706231824443087410334634384611082240, 5347946305209538119940418260498566371480400113465358502694685383, 215679573337205885357779896926571488749435465880282824464814479245312⟩
private def fwd25Raw : RawMPS :=
  ⟨
    ⟨32755, 59375616, 2146632586, 0⟩,
    ⟨2259904107556875965565300363886592, 19466140555332794931325458806, 50819338886001, 25908264391893712937791642402816⟩,
    ⟨7688960113998017770651884199836230915638363693285229, 463963025028748009175437611103234293101005463850968416256, 911110734136975268441690555448909618677330219092068861798, 18933332747678064398209006125620680116035125248⟩,
    ⟨32866889099008328051187160711944323248937721482392962029194426870612628232678, 161759680002932200768158245362651541068628421621418321783544350769152, 39199277956876612523785323597425650025943253440284569054697136957132707856384, 760022416524834815577653250316532597123622645089483905505⟩,
    ⟨84743497731702323531145668010022363604693427350262880293145837421, 841025107062831046871772075627260735943362134122367311282727264090599849984, 148425721740477806735796499552590644485272876436169287160765342305760577352, 46074172403711345184627049029001703812197227433544070114488352768⟩,
    ⟨32833319004777538748926035869148132844274775123394999730125754618184757959141, 11325176187677167995657696307669905861344504506744832, 39427201282153328812742178865866055435583852684775196917663601321606638272512, 733682653800930270269209375138080216728590300249405282788⟩,
    ⟨84743497731606542559841549956374967232409183083344059476480130925, 846325567377326198408602587051447505093748016715213496312683617702853607424, 148425721740477806735796499552590644485262491129396337025490576662810658633, 46074172404286035396956669343594838558433091526250156218745094144⟩,
    ⟨32833319004777538748925748526234175888623435872160354138231545145469880523237, 11320791682765175292095382111706584640816033038336000, 39423667588023772044083012270864569598552197716981445679747358109204052967424, 733969996714842624430151565205670899700518813834814708196⟩,
    ⟨84743497731606542559841549956374967232409183083344059476480130925, 846325567377326198408602587051447505093748016715213496312683617702853607424, 148425721740477806735796499552590644485262491129396337025490576662810658633, 46074172404286035396956669343594838558433091526250156218745094144⟩,
    ⟨32833319004777538748925748526234175888623435872160354138231545145469880523237, 11320791682765175292095382111706584640816033038336000, 39423667588023772044083012270864569598552197716981445679747358109204052967424, 733969996714842624430151565205670899700518813834814708196⟩,
    ⟨84743497731606542559841549956374967232409183083344059476480130925, 846325567377326198408602587051447505093748016715213496312683617702853607424, 148425721740477806735796499552590644485262491129396337025490576662810658633, 46074172404286035396956669343594838558433091526250156218745094144⟩,
    ⟨32833319004777538748925748526234175888623435872160354138231545145469880523237, 11320791682765175292095382111706584640816033038336000, 39423667588023772044083012270864569598552197716981445679747358109204052967424, 733969996714842624430151565205670899700518813834814708196⟩,
    ⟨84743497731606542559841549956374967232409183083344059476480130925, 846325567377326198408602587051447505093748016715213496312683617702853607424, 148425721740477806735796499552590644485262491129396337025490576662810658633, 46074172404286035396956669343594838558433091526250156218745094144⟩,
    ⟨32833319004777538748925748526234175888623435872160354138231545145469880523237, 11320791682765175292095382111706584640816033038336000, 39423667588023772044083012270864569598552197716981445679747358109204052967424, 733969996714842624430151565205670899700518813834814708196⟩,
    11107168316121611562278516733740272769065695452759088230398197318, 134799733335753678052110290867743837617870201683574061168579041427456, 242639520004356620180747548935083326317224853317489420191832912758584, 6170686029667648109441949236897092823458734248401158241819557888⟩
private def fwd26Raw : RawMPS :=
  ⟨
    ⟨7503872, 0, 2147483648, 114⟩,
    ⟨2188202620481466740053180446081024, 21316991762723111367736316776, 3169201455557809650852277805335, 0⟩,
    ⟨850829970873454051689278451772734954983740360568301911984, 1144128581431772280050567475777146716160, 41361970326651987828734294100953057689804411586479270, 1116901906377320623582292907288907742581342844836297179136⟩,
    ⟨41004986679376743521048008661830142349496292828813056068854657976524859113472, 134800144711892529274845614294453040191436222902914947719423881925630, 31587697647456435155879879687342115899726238057622675355803052463433706004382, 34555595703745326892078509894537534328175020394367427426354462720⟩,
    ⟨6277101735386680764176071790151595025751566412142389657520, 88349389854521911207498598805184142605358326989954998696076720894547853312, 8249790988405144097139629155756385494802876192928140996926773361902715, 134280376923157240433880260202563112370635203703804114344616335897333858304⟩,
    ⟨40906043405508834001436565511035071515479607238138425767004612594109711777792, 822752278660603021077607774606652159941594786930256959330341884, 32075347545175055899408446128201953896993170446224210843148857304088887582624, 35378347982405929913423610233814761537526552219648288097682063360⟩,
    ⟨6277101735386680764176071790151596234677385745296587653040, 72447658432141159778020047063957244096619344443992084708358898250489528320, 8276750935072295790524980516141995226070907066631083153939779807085691, 134280376923157240433880266048547360949048344944663959320304840889693044736⟩,
    ⟨40906043405508834001437140189555298834166182904921075569374131552525304594432, 822752278660603021077607774617036753658664442187317951988782076, 32070047003980720746420079359584941613660277581290371563570397170265555623840, 35378347982405929913423610233814761537526552219648288097682063360⟩,
    ⟨6277101735386680764176071790151596234677385745296587653040, 72447658432141159778020047063957244096619344443992084708358898250489528320, 8276750935072295694744009212023941578674217869736759177768584670610555, 134280376923157240433880266048547360949048344944663959320304840893988012032⟩,
    ⟨40906043405508834001437140189555298834166182904921075569374131552525304594432, 822752278660603021077607774617036753658664442187317951988782076, 32070047003980720746420079359584941613660277581290371563570397170265555623840, 35378347982405929913423610233814761537526552219648288097682063360⟩,
    ⟨6277101735386680764176071790151596234677385745296587653040, 72447658432141159778020047063957244096619344443992084708358898250489528320, 8276750935072295694744009212023941578674217869736759177768584670610555, 134280376923157240433880266048547360949048344944663959320304840893988012032⟩,
    ⟨40906043405508834001437140189555298834166182904921075569374131552525304594432, 822752278660603021077607774617036753658664442187317951988782076, 32070047003980720746420079359584941613660277581290371563570397170265555623840, 35378347982405929913423610233814761537526552219648288097682063360⟩,
    ⟨6277101735386680764176071790151596234677385745296587653040, 72447658432141159778020047063957244096619344443992084708358898250489528320, 8276750935072295694744009212023941578674217869736759177768584670610555, 134280376923157240433880266048547360949048344944663959320304840893988012032⟩,
    ⟨40906043405508834001437140189555298834166182904921075569374131552525304594432, 822752278660603021077607774617036753658664442187317951988782076, 32070047003980720746420079359584941613660277581290371563570397170265555623840, 35378347982405929913423610233814761537526552219648288097682063360⟩,
    6277101735386680764176071790131445859078747479267234315942, 215688212236131821160443906550568891834227953436757896699777227161600, 242645279270307244401892415237798526051863746657577629740763768161394, 31385509926519065631404008140209578707052790986673386881024⟩
private def fwd27Raw : RawMPS :=
  ⟨
    ⟨60784627, 0, 2146631680, 927⟩,
    ⟨2117531099532467328520109688356864, 22900681800959920456459111652, 24402835009642754572166416655936, 0⟩,
    ⟨7870246261430791464548866518212845446222803489226710, 1393996256360134152784212198534268069795120618316146671616, 1259656360207672616944406339020234408073451942591269438112, 4571652849040334620357366687365806242141569024⟩,
    ⟨48835653328793636211243233635841533963881311992698482525763060226690804613120, 822752382104052029525154032780027738122823367883884538592513466, 24122762975440672811045936878565054284641334930145203414919752786192480888042, 3316073440066468505019889620369955193731610223455340357119827054166016⟩,
    ⟨7899319497879228726730115507408387607405288994045502844771552281329620, 1272129886640436723577083490490313891834857625892111463912821701794045362176, 18831305206162874486147581688181095853266006814053661409896, 111317565912377529303368102172381187539007494066182353480643387421993467904⟩,
    ⟨48635999152154996816578775776493268105234661074754477835733355788099068428288, 53919893334304823485272282721693304759030082643730072404326730452406, 24949647401758602181848241326646908217878435205282906830667234060035467011307, 3450873173402181954890133799031729516075843590160290345840698630078464⟩,
    ⟨7764520175919614762277319666597531420016556028048304271937323284660180, 1236792945344869036985417543398391893944518193284825768170781047926684647424, 18831305206162896786892780220151110107097677098684377989736, 116618134067482101723046673259377433602087831489554028346698793813088337920⟩,
    ⟨48639532846284553585237942361264108676478825200808707075030928336765388128256, 26959946667155237281289612933263795448974104058753237524894644719030, 24940813166434710260200324839143193625299292593501670201030550754458965140715, 3450873173402182433794990319621657470692368636168446852089242544242688⟩,
    ⟨7764520175919614762277319666597531420016556028048304271937323284660180, 1236792945344869036985417543398391893944518193284825768170781047926684647424, 18831305206162896786892780220071881944583412761090834039400, 116618134067482101723046673259377433602087831489554028346698793813088337920⟩,
    ⟨48639532846284553585237942361264108676478825200808707075030928336765388128256, 26959946667155237281289612933263795448974104058753237524894644719030, 24940813166434710260200324839143193625299292593501670201030550754458965140715, 3450873173402182433794990319621657470692368636168446852089242544242688⟩,
    ⟨7764520175919614762277319666597531420016556028048304271937323284660180, 1236792945344869036985417543398391893944518193284825768170781047926684647424, 18831305206162896786892780220071881944583412761090834039400, 116618134067482101723046673259377433602087831489554028346698793813088337920⟩,
    ⟨48639532846284553585237942361264108676478825200808707075030928336765388128256, 26959946667155237281289612933263795448974104058753237524894644719030, 24940813166434710260200324839143193625299292593501670201030550754458965140715, 3450873173402182433794990319621657470692368636168446852089242544242688⟩,
    ⟨7764520175919614762277319666597531420016556028048304271937323284660180, 1236792945344869036985417543398391893944518193284825768170781047926684647424, 18831305206162896786892780220071881944583412761090834039400, 116618134067482101723046673259377433602087831489554028346698793813088337920⟩,
    ⟨48639532846284553585237942361264108676478825200808707075030928336765388128256, 26959946667155237281289612933263795448974104058753237524894644719030, 24940813166434710260200324839143193625299292593501670201030550754458965140715, 3450873173402182433794990319621657470692368636168446852089242544242688⟩,
    296565995356887376156190131132536371252362446720976485026310821805790, 1766847064778390606685323734010172572080515588109511303917000644634869760, 18831305206160376802685346230161507798978997423249987469924, 242644867894167915665650130258950973220785960515080193279110478561280⟩
private def fwd28Raw : RawMPS :=
  ⟨
    ⟨100433884, 0, 2145124352, 1532⟩,
    ⟨2062625982928270632232471472308224, 23964536522220794130200544733, 35891212353146491672730200926956, 0⟩,
    ⟨8710611018642050861408383789152242033888147906002921, 1807003804623491200111786652234352569656352384731312029696, 1362141400287407670191373405579890440385441386568861352252, 36171808789844008348149484513875475858931253248⟩,
    ⟨52858764418813377335512081337798123537191413307223478811650246192488672854016, 2468256975151560368116219497489489845285955874182486390476916505, 19979506608521374769435873964580566929656169532057201756556471740452333709765, 2021996000036837518811388606720568191125096628703581296680795386150912⟩,
    ⟨8088028840146277224335029564721440817381874718126040650285903261433831, 2252730007592440026495814429157927392662948606385545299481602300582555549696, 12554203470809823246071176718640509366984627558921806020855, 61844607936922317799713574164302387063807705632311295589028854504630517760⟩,
    ⟨52613171894970728566339112770923549030155146206935361555406385486218406068224, 26959946667150639794667015329640999826641137150547702925387114759953, 21191563694963048804783988776838572448151815905020465735480538737910064179652, 2183755680039709462515946849653146940958309879680880001907849844228096⟩,
    ⟨7845390554270338882401730220456829143798102825218035180904051545440231, 2183822972066083037642065829551823040736291388343567211466019209367380819968, 12554203470809845546816375251006662015535981428161799782648, 74212618271856514118335988562500242872673682070180193168672404988704260096⟩,
    ⟨52616705589100285334996746855768974199057825401076128728411971593087318163456, 26959946667150639794667015329640958288266268871926674399937209321233, 21179195765509600114476905694333372018541028710039193728657049666294460803524, 2183755680039709845639832043824616332014443525722457633944268884148224⟩,
    ⟨7845390554270338882401730220456829143798102825218035180904051545440231, 2183822972066083037642065829551823040736291388343567211466019209367380819968, 12554203470809845546816375251006662015535981428161799782648, 74212618271856514118335988562500242872673682070180193168672404988704260096⟩,
    ⟨52616705589100285334996746855768974199057825401076128728411971593087318163456, 26959946667150639794667015329640958288266268871926674399937209321233, 21179195765509600114476905694333372018541028710039193728657049666294460803524, 2183755680039709845639832043824616332014443525722457633944268884148224⟩,
    ⟨7845390554270338882401730220456829143798102825218035180904051545440231, 2183822972066083037642065829551823040736291388343567211466019209367380819968, 12554203470809845546816375251006662015535981428161799782648, 74212618271856514118335988562500242872673682070180193168672404988704260096⟩,
    ⟨52616705589100285334996746855768974199057825401076128728411971593087318163456, 26959946667150639794667015329640958288266268871926674399937209321233, 21179195765509600114476905694333372018541028710039193728657049666294460803524, 2183755680039709845639832043824616332014443525722457633944268884148224⟩,
    ⟨7845390554270338882401730220456829143798102825218035180904051545440231, 2183822972066083037642065829551823040736291388343567211466019209367380819968, 12554203470809845546816375251006662015535981428161799782648, 74212618271856514118335988562500242872673682070180193168672404988704260096⟩,
    ⟨52616705589100285334996746855768974199057825401076128728411971593087318163456, 26959946667150639794667015329640958288266268871926674399937209321233, 21179195765509600114476905694333372018541028710039193728657049666294460803524, 2183755680039709845639832043824616332014443525722457633944268884148224⟩,
    377444189853782261677062933778573627343649230298622863069458713116409, 1766847064778390606685427501005538797104032278463675283511624376262852608, 12554203470777397962552512903546921147281073854847335268598, 242644045141889255400235931043055813066475764068092941663776861454336⟩
private def fwd29Raw : RawMPS :=
  ⟨
    ⟨126320583, 0, 2143748096, 1927⟩,
    ⟨2037431427267863846487779146596352, 24322378564826724365913570887, 169845259619315033653774688446869237533, 542402280121434112⟩,
    ⟨10118018295866217350824010207525826274926062581940210, 1910064129746722225836385341257406148009034848904725659648, 1520466163498290241774625583023441059847408410750537957466, 83538591589508440719659829810880572674193096704⟩,
    ⟨53323445466449559085698888593758644221132954996248984323799135583907410345984, 5347890057834139773803816657934422192340021540631539272548106269, 19430017171367892472427522979583782613959869909986099547222206163688413556271, 1590640967123798363926478506054975849739372553782994335166501792776192⟩,
    ⟨8061061077332789830720630264260712335932739180314008806554871143432175, 2874660174394431304232034833139247411285319377941579027687829195367559200768, 35336941295567692868767685492548475307543195118724050424337108453726093324, 4367546738427610748027514387834407543022871016199883802958149474844672⟩,
    ⟨53148526555600224522752513304881064672186778416605317661858579166774403072000, 296559413338690752643236215813589998136557374078535811805453913964559, 21101454494654003314163946642280132471388523628471429304103844529000761814572, 1806316426699576847490696052972222200597836477836976909415327069110272⟩,
    ⟨7467945953040727812332124698665868262025277422588210014029401892356079, 2708576550305263177251204872453672674252778444213849562722689240534165225472, 14134776518227080913768115483588851627216329328311221557362806296418451469, 4556270890235201116452516251435626262096978505344354169876747947933696⟩,
    ⟨53153827096794559675741263175460501258828407420632057429880089263431809040384, 269599466671542220029937891323750610190082561331122715090643306168335, 21083786024006219470868113667272703286230300712471257253873094157321953111596, 1806316426699577134833609965326383142787904068519948838210387455246336⟩,
    ⟨7467945953040727812332124698665868262025277422588210014029401892356079, 2710343397370041561580788169954415592768605928110725181680810846735457845248, 14134776518227080913768115483588851627216329328311221557362806296418451469, 4556270890235201116452516251435626256904681646809526541346251618713600⟩,
    ⟨53153827096794559675741263175460501258828407420632057429880088981956832329728, 269599466671542220029937891323750610190082561331122715090643306168335, 21083786024006219470868113667272703286230300712471257253873094157321953111596, 1806316426699577134833609965326383142787904068519948838210387455246336⟩,
    ⟨7467945953040727812332124698665868262025277422588210014029401892356079, 2710343397370041561580788169954415592768605928110725181680810846735457845248, 14134776518227080913768115483588851627216329328311221557362806296418451469, 4556270890235201116452516251435626256904681646809526541346251618713600⟩,
    ⟨53153827096794559675741263175460501258828407420632057429880088981956832329728, 269599466671542220029937891323750610190082561331122715090643306168335, 21083786024006219470868113667272703286230300712471257253873094157321953111596, 1806316426699577134833609965326383142787904068519948838210387455246336⟩,
    ⟨7467945953040727812332124698665868262025277422588210014029401892356079, 2710343397370041561580788169954415592768605928110725181680810846735457845248, 14134776518227080913768115483588851627216329328311221557362806296418451469, 4556270890235201116452516251435626256904681646809526541346251618713600⟩,
    ⟨53153827096794559675741263175460501258828407420632057429880088981956832329728, 269599466671542220029937891323750610190082561331122715090643306168335, 21083786024006219470868113667272703286230300712471257253873094157321953111596, 1806316426699577134833609965326383142787904068519948838210387455246336⟩,
    431363260435805072225318494704128894424455880997398594680853802024704, 1766847064778384329583841185975335783018214215833814526629540195670687744, 6277101735396426189487547340145558979478694437232188588045, 242643633765749925408563739450981518089353321505627785427059628965888⟩
private def fwd30Raw : RawMPS :=
  ⟨
    ⟨138772412, 0, 2143027200, 2117⟩,
    ⟨2043135854988093939378209535229952, 24003222148448462263791138329, 29553132239871424354216722002639, 0⟩,
    ⟨11731473642862712583850039603253260683175970356166646, 1556153440779745475734739734152075415689862579946600267776, 1809243392194517683665147365985199448214671962890985013248, 141364423898036982138576055918781610561777500194⟩,
    ⟨50572465125788548027550492950090117738602131419265065627210098767454571986944, 11929914805109842158961416592334628100280760045529047869327161545, 21255170189283963484887069237929650310263462239509886887133527952917529391652, 1725455510000618026107041349839697187402350967679754520895985859690496⟩,
    ⟨8842887189396300778689095896765914568897005836983362966662443482316787, 3505424576520314509893273693823304225597958729431330999444121223749145985024, 127212988664043671729997420219630684868632961227814652581158522570852532224, 3909215715184322310742959405619524082403852118285037690902985990537333⟩,
    ⟨51982407492851838755038834431352833371023833834620982031411280099439193817088, 889678240016093712867280769321959976380820007995756496935579658762420, 23302945937376097711611341269264983910833782890292379597499776929331151467038, 1698476640031026297379446574736394911212119119926282088379206988726272⟩,
    ⟨7009622334561953732045468749730175370477660815192774257663978701357043, 3005406857188031744621200504035660146867013074103969569713031390746525040640, 128979835728822062336682453106875961258661626199422536373315549532442853376, 4610192017697959176597032225307043235733082708580038041634657028866164⟩,
    ⟨51991241728175319300547420586654140326180538060434317628653230810217896935424, 862718293348946521187580702484871651987993951768879066617505256585396, 23272909537274453801869094910241815553769076326419248391226854484869630226974, 1698476640031026201598475248317595784900776421824473719371902673223680⟩,
    ⟨7036581869852965137319596530192953009210360910825672397921311610929139, 3010707398382366897609950396537888902414495525794596426587396209350402899968, 128979835728822062336682453106875961258661626199423745299135164161617559552, 4610191606321819846295521686564747591203159604361244004709194862493812⟩,
    ⟨51991241728175319300547420586654140326180538060355089466138966191149376274432, 862718293348946521187580702484871651987993951768879066617505256585396, 23272909537274453801869094910241815553769076326419248391226854484869630226974, 1698476640031026201598475248317595784900776421824473719371902673223680⟩,
    ⟨7036581869852965137319596530192953009210360910825672397921311610929139, 3010707398382366897609950396537888902414495525794596426587396209350402899968, 128979835728822062336682453106875961258661626199423745299135164161617559552, 4610191606321819846295521686564747591203159604361244004709194862493812⟩,
    ⟨51991241728175319300547420586654140326180538060355089466138966191149376274432, 862718293348946521187580702484871651987993951768879066617505256585396, 23272909537274453801869094910241815553769076326419248391226854484869630226974, 1698476640031026201598475248317595784900776421824473719371902673223680⟩,
    ⟨7036581869852965137319596530192953009210360910825672397921311610929139, 3010707398382366897609950396537888902414495525794596426587396209350402899968, 128979835728822062336682453106875961258661626199423745299135164161617559552, 4610191606321819846295521686564747591203159604361244004709194862493812⟩,
    ⟨51991241728175319300547420586654140326180538060355089466138966191149376274432, 862718293348946521187580702484871651987993951768879066617505256585396, 23272909537274453801869094910241815553769076326419248391226854484869630226974, 1698476640031026201598475248317595784900776421824473719371902673223680⟩,
    485281919641688552472063516887388516975339411761621335537713097637629, 1766847064778384329584019484871049732681478717416281667265723255436083200, 17416882000052478552643213480557530360856969216, 296563115723912066455632560176539289104390090894898502806196410712179⟩
private def fwd31Raw : RawMPS :=
  ⟨
    ⟨138117052, 0, 2143027200, 2107⟩,
    ⟨2057872293234064723037125209161728, 23442280568147274326727470416, 169788124705223987850306049525098640893, 593067775929352192⟩,
    ⟨12941596998573382691198668546829650602816925659594744, 355634746517531516624478670109232823681011611928654512128, 2051182303881938249512939944686215989511487148753820844032, 196380362320398338888602129389764909192641314903⟩,
    ⟨36388218237745011987187773736708430129376553673408118742738360570056631058432, 32087352202102999867425361611391504641048798617532616383989297445, 23797663115500058541434535949734748370650255242695523031782272365972184855966, 2749968450323996150733487938593044552134281848632948179196051699269632⟩,
    ⟨12293735680223639405760090702572214845837957818205751393669433968656373, 4544330650615763761638877918127360755317390092710901843289141962373739839488, 17689173991202965203447182075602038354939325550312264613222154240, 3536363164276836406098343584285085356412559042409893811895653883179958440⟩,
    ⟨49583029178898013758897043809290178564332007570766157569246263164806573981696, 1968076106702206273775905512004644663426961903457060874021300827336965, 27135237220919082679574561695987298182443605078392608657176252956228971754902, 889678240022857765060786840913398443405291535544870945703972493590528⟩,
    ⟨6470419698834108591274262429688631134856774867394508954962233562726389, 2996572621864139822973285098021034841960786817909898722175162683662757003264, 100710282692367913063349693178862367697095916462228055102044981464781553664, 5203314958136415318150629870696298073028124516376467973117134542536871⟩,
    ⟨49628967202581840375326879203338076984335967410746541207154931773865689481216, 1914156213367912752445247115393631405945354439979148548140763197747462, 27036293785290670404839236434386118898298136374364815818898863069652437005718, 916638186690004382054659060741419684887359270079012069057372784427008⟩,
    ⟨6524339180792270540562085921120374751674126052020796062998978616918005, 3014241092511923666269118073028464027119061656878654911756378745675683201024, 98943435627589528733766395678119449181268432565352436143923375263488933888, 5176354188716986017752941778124687158486938022051166955315602928763047⟩,
    ⟨49628967202581840375326879203338076984335967410746541207154931773865689481216, 1914156213367912656664275811275577758548665243084824571969568061272326, 27036293785290670404839236434386118898298131182067957284071234539156107785622, 916638186690004477835630364859473332284048466973336045228567920902144⟩,
    ⟨6524339180792270540562085921120374751674126052020796062998978616918005, 3014241092511923666269118073028464027119061656878654911756378745675683201024, 98943435627589528733766395678119449181268432565352436143923375263488933888, 5176354188716986017752941778124687158486938022051166955315602928763047⟩,
    ⟨49628967202581840375326879203338076984335967410746541207154931773865689481216, 1914156213367912656664275811275577758548665243084824571969568061272326, 27036293785290670404839236434386118898298131182067957284071234539156107785622, 916638186690004477835630364859473332284048466973336045228567920902144⟩,
    ⟨6524339180792270540562085921120374751674126052020796062998978616918005, 3014241092511923666269118073028464027119061656878654911756378745675683201024, 98943435627589528733766395678119449181268432565352436143923375263488933888, 5176354188716986017752941778124687158486938022051166955315602928763047⟩,
    ⟨49628967202581840375326879203338076984335967410746541207154931773865689481216, 1914156213367912656664275811275577758548665243084824571969568061272326, 27036293785290670404839236434386118898298131182067957284071234539156107785622, 916638186690004477835630364859473332284048466973336045228567920902144⟩,
    485279451384852570663005302101284319203834064056243898404236297142003, 1766847064778384329584164171213870373399756282335348639060381920007290880, 26091871882280921773892466505504649679866953728, 350482186312211978733428795311162216064854476755789901567937696891046⟩
private def fwd32Raw : RawMPS :=
  ⟨
    ⟨125140936, 0, 2143813632, 1909⟩,
    ⟨2048840282723856190778806502817792, 23335895096021186959353324529, 169850420462347640701369148974429927582, 537335730540642304⟩,
    ⟨800345796217210463830751167654514802202949498838783459322, 13380179197965558738310608827810409617851573593964544, 1920025350762350704862875248843467733731150777725665411072, 28214523824016398990025095609745184820819207866351709⟩,
    ⟨20594374266807194500681114478988158031805196158663747613041377777074426806272, 76515993300972586612936314229160091786271632394772469389987948860, 23140396007402499570829549194701144810316418373415102046462529119546402896026, 5715621821874332404305557332334794570938070732059189931870618097025024⟩,
    ⟨5314694384496953727273538639941056642969618160942174106566291177207400398839, 55535781709276075105819376640573721486451821643644508544568393728, 153715694723753930894818666985636968554453334976469897464506025563293089792, 296559413382596779579449693929812795779813707100947162204042654908583⟩,
    ⟨45310796400154892860501933722803744037946111152778866192990735394988139085824, 55947173780226211593311574140906056515558528707558666427495885072, 32669002227752326267293113501686401571903350409775974429474669948296070068366, 2237805156857392148243034754182992139010573369594789424463739560656896⟩,
    ⟨5068469973424320293677071137143283794455535766824126702225231785787383, 2178522430906303476995236568884714096687229867631400971264809042181288361984, 59649540619474820339919325436831849095148372779250511787505483776, 259733123709355954632596161414586353584413337172351374340029409833965846694⟩,
    ⟨45641193377355224001795773712521675601956228766670394721845638630221052248064, 3370048457815557583034526426454195795441759927928081950178213053344016, 32372174131585184405531843442094780432958019609207241339996482772413071325326, 128349356191901969699725544810296563263026712659587060205365493760⟩,
    ⟨2915201922148893950061149149788289739236506281647710175223, 2231533153957914304225498715329460283620810343451512481540604145643986878464, 6551324632777111741972351315033907624257210137068557228017485671628800, 263260212651979271801468726546648478574175657053258292068760538803171492006⟩,
    ⟨45639429900283779011522112060003820929010480810682797393398645640720908156928, 55124421501565608572234090572058132567735673591588329324109900048, 32373938767934336084229906947891954082988040580012945118430152042620400531598, 2210843976061823517542374598931349771242230829586818529689379782262784⟩,
    ⟨5311109493428676051829074272926460470518270066626991854555164278030327, 2231527842848420878464648808404081307221488974969735593785255872127419023360, 57592659922727531815921495904987764274723058623232365763183312896, 263266763919019388990483167082042016576812149988672302002756190525659807910⟩,
    ⟨45639426530290445617466190415020932683440401282773519102887517024019759628288, 3370048457815557487253555122336142137660477013964102716946025258428688, 32373940978649962789861426739595523351473867862291551098265118500599680825486, 128349356191997750671029662863943959952223606983563231400501968896⟩,
    ⟨2915201922148893950061149149788289739236506281647710175223, 2231533153957914304225498715329460283620810343451512481540604145643986878464, 6551324632777111741972351315033907624257210137068557228017485671628800, 263260212651979271801468726546648478574175657053258292068760538803171492006⟩,
    ⟨45639429900283779011522112060003820929010480810682797393398645640720908156928, 55124421501565608572234090572058132567735673591588329324109900048, 32373938767934336084229906947891954082988040580012945118430152042620400531598, 2210843976061823517542374598931349771242230829586818529689379782262784⟩,
    3702391531074448995779620678451311333446573187315226785676689128, 215679573337205885506853063888725749238805564713251495073287132676096, 458322384356954248933355957509225263034504982725803605201675415912448, 2179098941506400402325532594663997823483269099815077⟩
private def fwd33Raw : RawMPS :=
  ⟨
    ⟨101220316, 0, 2145124352, 1544⟩,
    ⟨1996153554665318082712489063219200, 24109607620574549631165274638, 525910051160336855447468710, 2614529362970723143602017402880⟩,
    ⟨1373608182830227252803659831289907322756753904974994243579, 186456530604914540086380140477638285335220715520, 1732222741125722594032849282280145254428372968529631117312, 251329398486888184536625098501991660100047208522⟩,
    ⟨13293763866659603813390231666449245576063452640524428336213171610288499064832, 141924825267913369385606360609073918888546255439353641454882791708, 20914168705781735328592012722683244344143385210775645577556055346779537308432, 10595434286425556148338088304139617794996421248241130938492143848652800⟩,
    ⟨25477149600460020477734853114549889925291100831633291331411377154785273, 5892434961146160544500828779068125898534117735455972425171183447481547489280, 2291760839915815163754289468016056403295513544668704517229451098849280, 26502705971675827746973577199419766414786675341961159555520323251999867016⟩,
    ⟨37395318126141462175796118636183092336165299177587717721177319211699953139712, 4529271040081398764769711359420811816107601114049353305150122662830305, 36911210064566951817921056397865801320395116437781560405063507687440333437696, 19906064473160646447469254954909406949811968278686511136768⟩,
    ⟨1752444252999642569274273202792071543738260937959585001968852120076281, 1111346803745603743307905008846985688687893549328987838043192235021995868160, 18831305206515761478239622628451584707817252234478557200384, 697913379620989428127565469002665852442439649998408555088842102257062248583⟩,
    ⟨38564970883023518473562270642067137367090127621453287626777339111778771992576, 4475351146747128805557993775851334148274838215943414118643987973677281, 36955381160304925920151398245341174053049354163787034875510750075224760023809, 19858557108470733716296142150156704954926268695002015072256⟩,
    ⟨2318600253376830597070735422004615466593944912615129916487710432788473, 1222658168826641956071652751393789555185019842535293297577224895207101693952, 12554203471129080714403838397540776826542525320510851907584, 708514327204989884679806883035780540168834655193478678004295828184047288455⟩,
    ⟨38559670341829183320573520749564908611542624400575226630592460171189577252864, 4475351146747128613996051167615226853481459822154766166583072677437665, 36955381160304925920151398245341174053049354163787034875510750075224760023809, 19858844451384646070457120686302305381691596640586752327680⟩,
    ⟨2318600253376830597070735422004615466593944912615129916487710432788473, 1222658168826641956071652751393789555185019842535293297577224895207101693952, 12554203471129080714403838397540776826542525320510851907584, 708514327204989884679806883035780540168834655193478678004295828184047288455⟩,
    ⟨38559670341829183320573520749564908611542624400575226630592460171189577252864, 4475351146747128613996051167615226853481459822154766166583072677437665, 36955381160304925920151398245341174053049354163787034875510750075224760023809, 19858844451384646070457120686302305381691596640586752327680⟩,
    ⟨2318600253376830597070735422004615466593944912615129916487710432788473, 1222658168826641956071652751393789555185019842535293297577224895207101693952, 12554203471129080714403838397540776826542525320510851907584, 708514327204989884679806883035780540168834655193478678004295828184047288455⟩,
    ⟨38559670341829183320573520749564908611542624400575226630592460171189577252864, 4475351146747128613996051167615226853481459822154766166583072677437665, 36955381160304925920151398245341174053049354163787034875510750075224760023809, 19858844451384646070457120686302305381691596640586752327680⟩,
    23103572025677807658462479472625125898036674270, 404404547909626531853656581633847378088637646118162877709723665170432, 1766847064778390606685032925334949189119101133029034671444824899526918144, 647045713405986270794182895876115280361388266081009080764289511325830⟩
private def fwd34Raw : RawMPS :=
  ⟨
    ⟨68517871, 0, 2146369536, 1045⟩,
    ⟨1897064833594934554137391764865024, 1554780099, 170052914413874158348554031946063182858, 6100863491498634115893483143168⟩,
    ⟨13150591732707942777691164403866928764234559058116605, 1686224000034012853515593590338973534058694280853321678848, 20387947840877368042924554011391566935815159401152512, 1571095272551372885515444705336270225127079787249854513199⟩,
    ⟨224611472508005931180136475248486293684930204703781475571778912256, 9784806890087172558674104888771611907902343074177400542766176199986756196564, 16499714439925904046404702607702638366319248631501865861777355949505787, 18331038297075737444535119881203859984818341624773883594858162578511877898240⟩,
    ⟨33160734400597816522892848293619873160727713270330688997437707548590076, 6512598280931504452486209892832646639433163810302613878714220233196503564288, 136051214301108749420155537856275789164728065752861125506388542666972463104, 69048139250668575531723681720335631733228142512808990343261⟩,
    ⟨28015127059293903470044979446476602665285500529197131802092376478479446441984, 4852790400087115163040062715929318027846831649856187747871653994961033, 34874042866862919833808146296827450123733394939290885160309396799533399637224, 26559107497208116082844904425027354445383131125167857598464⟩,
    ⟨71168074660440504737412360706220095990860351791175493195892162556, 26506669083835836087808610250315938382167140608906715337010624924766699520, 25200260893390071588780328065499763896116244011367170965504, 1030082730720417095123889405965578359777464167591989796895028449696853000285⟩,
    ⟨29502812287836480323275263749369923225626513058242376249436977452907315855360, 4852790400087140257654544394860390899810737945458740639844686188517514, 35649688647419556424625303611120929864235850336229111563385373972270344994024, 26521944474496044826465070910123910754059174862719138398208⟩,
    ⟨66231560988381105639643335104900647786715249870298582410709860348, 187288862300428794108775458806423651674655945198822096687184912823256875008, 25200356674361398007579173992812102326158492830923813421056, 1053051580795451317996688078283448417043929339156082787786003719677752115293⟩,
    ⟨29493978052512588401627347261866208633047375638757998154627922677827143204864, 4852790400087140066092601786624283625786546985809403201905756209158282, 35646154953289999655966137016119444027204195368435360325469130759867759754472, 26522136036438653062572402049580314286500526918583715889152⟩,
    ⟨66231560988381105639643335104900647786715249870298582410709860348, 185522015235650409779192161305680733158828461301946477729063306621964255232, 25200356674361398007579173992812102326158492830923813421056, 1053051580795451317996688078283448417043929339156082787786003719677752115293⟩,
    ⟨29493978052512588401627347261866208633047375638757998154627922677827143204864, 4852790400087140066092601786624283625786546985809403201905756209158282, 35646154953289999655966137016119444027204195368435360325469130759867759754472, 26522136036438653062572402049580314286500526918583715889152⟩,
    ⟨66231560988381105639643335104900647786715249870298582410709860348, 185522015235650409779192161305680733158828461301946477729063306621964255232, 25200356674361398007579173992812102326158492830923813421056, 1053051580795451317996688078283448417043929339156082787786003719677752115293⟩,
    ⟨29493978052512588401627347261866208633047375638757998154627922677827143204864, 4852790400087140066092601786624283625786546985809403201905756209158282, 35646154953289999655966137016119444027204195368435360325469130759867759754472, 26522136036438653062572402049580314286500526918583715889152⟩,
    30106006018016448202347042747842455119584853718, 1240160014958324022484104089541833120431463366578842536197689933037568, 3533694129556787490471801200755139343238742885049682218042840980334116864, 808811975427119968782804106739703281318883407784867876814359220977756⟩
private def fwd35Raw : RawMPS :=
  ⟨
    ⟨30048253, 0, 2147287040, 458⟩,
    ⟨1757783834684319516696992070762496, 1474954553, 8245694600948169604286, 4436881068419289780575001837568⟩,
    ⟨1867441597766091138673500677301300590496875394701908279294, 13382970493039125780737646816527807535655716112760832, 1445430638187435637353388385406179120578972432066478080000, 17802551444327728446639092691700547833482203409416215⟩,
    ⟨34853891047449918142498658098331064104023993352257536, 7896048591359610152056531736700304010404816238596274331179406352564594151540, 22457635573781464279168293324868750240905969556932096120190410855579226, 15709037253212420941029126784174222815989503833613897556626033867467486396416⟩,
    ⟨7095657812343338253091772737728528752596162482650791756894120971318615179262, 41356558187411562651081155296293545845546651440810966585292754580930560, 69048136555659556242922370018677240200939905739256850612224, 67144044046597873027179885653795679797743694845009218686719730961075929139⟩,
    ⟨233250383988152232973975447835396000697940573484940363838845681664, 21619145106059564069487878601964299601874327862907172091628339131569426927641, 23617279816565809809435064186386261226701976950327292442240862026104385, 29592921487973159173853263469069453200219268500257351422249151417695701303296⟩,
    ⟨11377097493540079454797970104082551133073089579362408157046348374900734, 966465344529215492606702078216769477333533046322466045836027647524174036992, 1104291089330573225675190438461179898129645654847555833975606257014787538944, 25108424343646718853086091151188380957150024054301819666483⟩,
    ⟨232839007862231245523555575319951717782791394292600111902397628416, 22813533748809698543435103449650053481648531611189482043901277852967676940314, 23509439207144909433459114224942858778693252796159548697684727791451713, 30488712949815800028951995294638537798853692653006213300766294588519476101120⟩,
    ⟨10244779733519752679202926774545780292177018710510028089011191880908798, 782713249786504256379414919914966834210335022984190298921857642876215754752, 1139627895817357301448486562880436921642822464213507645730704443424357679104, 25108424343646718853086091151188379748224204439672644960307⟩,
    ⟨232839007862135464552251457266319897984170104451509813671225524224, 22806466360550585006116770259647081807585221675601979568068791428162506461210, 23509439207144909529240085529060912446859129427193183187977908244807233, 30483412408621464875963245402136309043306210201315586443891929769915598241792⟩,
    ⟨10244779733519752679202926774545780292177018710510028089011191880908798, 784480096851694016848328518926248495021801844507311601846387644043345526784, 1137861048752578917118903265379694003126994980316632026772582837223065059328, 25108424343646718853086091151188379748224204439672644960307⟩,
    ⟨232839007862135464552251457266325090281028639279138344167554744320, 22806466360550585006116770259647081807585221675601979568068791428162506461210, 23509439207144909529240085529060912446859129427193183187977908244807233, 30483412408621464875963245402136309043306210201315586443891929769915598241792⟩,
    ⟨10244779733519752679202926774545780292177018710510028089011191880908798, 784480096851694016848328518926248495021801844507311601846387644043345526784, 1137861048752578917118903265379694003126994980316632026772582837223065059328, 25108424343646718853086091151188379748224204439672644960307⟩,
    ⟨232839007862135464552251457266325090281028639279138344167554744320, 22806466360550585006116770259647081807585221675601979568068791428162506461210, 23509439207144909529240085529060912446859129427193183187977908244807233, 30483412408621464875963245402136309043306210201315586443891929769915598241792⟩,
    2048955946709733005483934108624583005685649685237877431606336994836178, 3533694132436401634479363250993839833974308095240151459476506836847296512, 5301376973250641628067812855574614559191650954887471358919146887464222720, 31385510040514431546572409106386744319804589907962727759922⟩
private def fwd36Raw : RawMPS :=
  ⟨
    ⟨32768, 10616832, 2147483810, 0⟩,
    ⟨1588792436821953006863413332149603, 1361838080, 170141185678885587424985491752360115391, 2914585587779839852544⟩,
    ⟨14052338242937692791314158165846746068014535384203263, 1949334328246343480790362492388821041144961398468509696000, 15868984778174333252015398389330265239801075102384128, 1380299577682192574157123034159504962629656097677604683784⟩,
    ⟨438527177947595723485348668953911417997869569725884074265595478016, 6848309845300004519234257903655539190536947654397364576574895375231962056714, 27688161829361377569856603495068049262939150293780317007211119049735978, 13152409550210293018466189414576138295006699115408480470527408839776484196352⟩,
    ⟨49606301867559658907154148695623001346764506435932177039593502347657215, 7556804896268185737104216233455465414114804056822525034261374482174214930432, 1132694580563953427560002565873460615819270313693987886726710346711040, 517686189980066658860977625568036342467536082668707575605263956586195320851⟩,
    ⟨299893362550137467547292800678005391781450470617479210996525105152, 18088983484394698824350575172647810444574270716566567794162633389092372481953, 31354841691321562059473008124536972000271790599167851530783762060771082, 24020285845662135010901748132241879943652832005111671335070266043344172875776⟩,
    ⟨19492041440352422320335686087349797696605749408027610624421484023283711, 1775681300214581937268394584414990151148643068683449201211978437654577414144, 696147853737579382903344378274385519213533109870196625329718477790564712448, 18913501110524711202621011484026664764352066736392775925779⟩,
    ⟨299481980143283511704078592995689357847941752872342870669584433152, 18998909776675460088387252974864443654945251004573655568938401696533748647842, 31273961439943961902157165257554626443717257121854445188606548764098314, 24758827918739499660667566478783365457792905703220372923922147308089898958848⟩,
    ⟨18224923946996342441548279008796727548268884382446158387523330489745407, 1584861817213168539862104537620754576257784831977633732086987464159944245248, 743852670556829398156886585207528931496666786107164310874865038154709139456, 18913309545659099691851910854240900101345728458582191505427⟩,
    ⟨299893356282518032243313217237691683378707612170032436907920261120, 18993609208521178268247863287695199812378137879245883080597644782197085833122, 31273961439943961902157165257554626454101850838924100445667541422538506, 24755294224609942892008399883781879620761250735426621686005904095687313719296⟩,
    ⟨18224923946996342441548279008796727548268884382446158387523330489745407, 1586628664277946924191687835121497494773612315874509351045109070361236865024, 742085823492051013827303287706786012980839302210288691916743431953416519680, 18913309545659099691851910854240900101345728458582191505427⟩,
    ⟨299481980143187730732774474942052345752461928203624041942083108864, 18993609208521178268247863287695199812378137879245883080597644782197085833122, 31273961439943961902157165257554626454101850838924100445667541422538506, 24755294224609942892008399883781879620761250735426621686005904095687313719296⟩,
    ⟨18224923946996342441548279008796727548268884382446158387523330489745407, 1586628664277946924191687835121497494773612315874509351045109070361236865024, 742085823492051013827303287706786012980839302210288691916743431953416519680, 18913309545659099691851910854240900101345728458582191505427⟩,
    ⟨299481980143187730732774474942052345752461928203624041942083108864, 18993609208521178268247863287695199812378137879245883080597644782197085833122, 31273961439943961902157165257554626454101850838924100445667541422538506, 24755294224609942892008399883781879620761250735426621686005904095687313719296⟩,
    2803834453389953601601810636786611755097868605156093305140453378522831, 8834235330885316016532262089600190949660880585415565342766387766161833984, 5301188259794613662873306043592652374633589922746278766093808886417129472, 25108408185284616476004743223071495135771944738311127433235⟩
private def fwd37Raw : RawMPS :=
  ⟨
    ⟨32759, 49610752, 2146894581, 0⟩,
    ⟨1404160724368419492876475200311262, 32244469460761389347763126272, 170094466099073720679652321521900026892, 95518679659737040614850560⟩,
    ⟨15014006320300365680108745960642673675577253361975296, 1935541868388697320843863158620076225862436778084405346304, 14292024511464445422223709358267321829852022289989632, 1404723725345251826434804185936341682082992458268058714116⟩,
    ⟨575104118976273060468427193623057325650352153923153860787598065757, 6327092387585581185472912709487086845325617639538479502033898239149400391680, 31489529941723034357319494540945393842296898365041399392289303752834923, 10710626906686565912644684240302237846964245687410807899907769786835148996608⟩,
    ⟨57020287201026099984081066530462252579389616386714972602549780668186624, 7835966732502347708899717215767919072324286612619518314719735779330304770048, 426597056485522666740685486739014694349902287463779393407072272384, 1957670996165649936176180774640965537116184482430740236258262489672888352770⟩,
    ⟨362833943336032618464919449344715290864244538805308341432915984592, 16239092639495623729280157678677873404028161699501331967149206332710072614912, 38013992535354761952024365687399237062617333309308260325015760820469572, 18756848439687328105627310112346494354102383656406537947027068850181811208192⟩,
    ⟨27175626240490368645837618691251543849575864226314987114157411876175872, 2348139749208537726004007768711879973061415646534501936532415335752766849024, 5769699272269916254452986548839397199695938273918741503128633882771456, 494717178137947618876421349705664547079624827224433888618081615565346045954⟩,
    ⟨363245319482450697237080358771183027749206553768314929985830912207, 16975867919428103329017672325821700599848048565614609084029057232420477075456, 37933112695353306201401512477416031236269482293302153854625378686631748, 19301037335639070479138965732344779494915729738040693665944772019035127676928⟩,
    ⟨25827628907132836943447181893856213655145479334058469672973097698295808, 2157320266207124328597717721917644398170567794422403537062681423250792120320, 5796648523157444306408379601228220615037291487024275788373528485298176, 432877530870704167340814370852549250925659342844337729361203819578610679810⟩,
    ⟨363245319482354916265776240717546015653726729099595819783352877263, 16970567378233768176028922433319471844300566113923981018228872799191719477248, 37960072642020456745415208188384997224738727099365198079465783489625924, 19299270488574292094809382434844036576399902254143818046986650412833835057152⟩,
    ⟨25854588853799987583241848908943233285819116478481010245454201308545024, 2159087113271902712927301019418387316686395278319279156020803029452084740096, 5796648523157444306408379601228220615037291487024275788373528485298176, 432877530870704167340814370852549250925659342844337729361203819578610679810⟩,
    ⟨363245319482354916265776240717546015653726729099595819783352877263, 16970567378233768176028922433319471844300566113923981018228872799191719477248, 37960072642020456745415208188384997224738727099365198079465783489625924, 19299270488574292094809382434844036576399902254143818046986650412833835057152⟩,
    ⟨25854588853799987583241848908943233285819116478481010245454201308545024, 2159087113271902712927301019418387316686395278319279156020803029452084740096, 5796648523157444306408379601228220615037291487024275788373528485298176, 432877530870704167340814370852549250925659342844337729361203819578610679810⟩,
    ⟨363245319482354916265776240717546015653726729099595819783352877263, 16970567378233768176028922433319471844300566113923981018228872799191719477248, 37960072642020456745415208188384997224738727099365198079465783489625924, 19299270488574292094809382434844036576399902254143818046986650412833835057152⟩,
    3477833120068721990992771248401377133478906634322825039199188323434191, 14134776528100101980594309010649259431201285559870764093508807358611980288, 269630731258096458671218435011317105197663929679740981901401482067968, 6277102904587990640808289195311003725328619726082035154946⟩
private def fwd38Raw : RawMPS :=
  ⟨
    ⟨32743, 83296256, 2145846519, 0⟩,
    ⟨1220034474675990460043898547411469, 34089290261493313468364750848, 170011403689634578519585616150040246957, 106407958707151801008783360⟩,
    ⟨16021264993012951475412966188827695248565441377697792, 1821849855175629500154002091347763641884996393283256057856, 12858473134010009966590770215894602791766090250911744, 1533070226693713586756891055620859894770388031278009024525⟩,
    ⟨6205166892242163161755649678332405582286448366288102622662925599880963426486, 16849966666969149871666884429763621470353091067576219225795798249766912, 8434961317896874417557715597612690074523954650724808146327886000408710119199, 158353729169344767099036475493818669865299396355073981349888⟩,
    ⟨7919008544530476729313059303342577520994871656268793379077442022346586095616, 62385316587786580494553613271779341954778493461830544432482471879245824, 4653887731961411216320549932073289948160525224231200997154661156838048792576, 452102396565828726975532524666959303751943073579454150973744152579⟩,
    ⟨1537134507022671219343864286200266876047297449478686754626535356827952, 15292061345656916372543439868929959990642835770593438771357911593273920585728, 43055530947065584271505674153820089098244813085274033417894764103106288, 13820277740696522307602884132930564303936372754913259923859014412342116352000⟩,
    ⟨33214654293932111193595278415028670516012146677213978742416739007496192, 2667939067926431895289970437720250594457616111360471368257020232292640096256, 284672300970772116352289779356064435659037058184420456433375510528, 2841091266401295357214362232558287338672980973911835306552991831695181348867⟩,
    ⟨1483214613688375878161597752714790993864385627226423715186255129938223, 15922825747782799578204677076695181901473812255619889905669321158699547361280, 42974651518440270054146671477294413310203531979934452403825476208983793, 14175414000716977557849126920349401765046575120511092417767108535094534864896⟩,
    ⟨31839697013907428947191145928965119536835436977756037157956248687116288, 2482420126120176403151090886449321259705539770785208263249724989318875971584, 273565145208853975567810639609423873262577197412883628067567697920, 2759816166621756342300044225429118748362209483587503499013655334079355355139⟩,
    ⟨1483214613688375878161597752714790999056603257598737079379157915207983, 15921058900718021193875093779194438982957984771723014286711199552502549708800, 42974651518440270054146671477294413310203531979934452403825476208983793, 14177180847781755942178710217850144683562402604407968036725230141295827484672⟩,
    ⟨31839697013907428947191145928965119536835436977756037157956248687116288, 2484186973184954787480674183950064178221367254682083882207846595520168591360, 273565145208853975567810639609423873262577197412883628067567697920, 2759816166621756342300044225429118748362209483587503499013655334079355355139⟩,
    ⟨1483214613688375878161597752714790999056603257598737079379157915207983, 15921058900718021193875093779194438982957984771723014286711199552502549708800, 42974651518440270054146671477294413310203531979934452403825476208983793, 14177180847781755942178710217850144683562402604407968036725230141295827484672⟩,
    ⟨31839697013907428947191145928965119536835436977756037157956248687116288, 2484186973184954787480674183950064178221367254682083882207846595520168591360, 273565145208853975567810639609423873262577197412883628067567697920, 2759816166621756342300044225429118748362209483587503499013655334079355355139⟩,
    ⟨1483214613688375878161597752714790999056603257598737079379157915207983, 15921058900718021193875093779194438982957984771723014286711199552502549708800, 42974651518440270054146671477294413310203531979934452403825476208983793, 14177180847781755942178710217850144683562402604407968036725230141295827484672⟩,
    3963112160077435231354263068063701013934705737431303077305499288370895, 17668470658479622918421578646792808907258837496633388934429124450519941120, 32910103700627591648038788642614564680163158119387084546140798976, 15901974062312131925813267161575392088571349505602638660762447104599392259⟩
private def fwd39Raw : RawMPS :=
  ⟨
    ⟨32726, 108658688, 2144732794, 0⟩,
    ⟨1053770094293290114277978960569296, 946208768, 169923150092602503354912622390659807404, 28869154521479179010048⟩,
    ⟨16770731288372129782501911351495658085609816580980735, 1610173908889058078299856494379644446807976158335187877888, 11461095839948940684553313687775193001778326381002752, 1742638992075650642845329312269182755364111911481248120869⟩,
    ⟨946988274472899459746559330452339353416790399976785244696972103926, 6457848614200301796963957658957246782941552844685194476794256177207428775936, 33295826622367605932198776553464280569636523824676024024971731208797769, 6413654845145535342363041685149249894102276778092836581899936519016191885312⟩,
    ⟨64434272534498754564178438135317337342756348690868924300050455429414911, 7844800967782633759778623660644675158335601564471824679165551886631229652992, 443463534691980647101988245468613720112073741176331331674830798848, 9049812934710831603505430115032107109634837696768867919367787559222140076056⟩,
    ⟨5284606997254819616297719202866821485240461168337616207354416158544243, 14735504520251725308724701156195940658157178343077873882897544326592543588352, 46209854991525704740764776618794843657070853895209587883912026329742866, 9258278619438733987450117524741269569050367784851517942708618957239912038400⟩,
    ⟨36234168320659215414181731519919198548127664040981106058616480689324031, 2775716738862692422239331354506171589439307066071217139206656261498539474944, 267805891812433225167181119915323568325114180452713581894048940032, 6752899429803305087215388747289516553945168745399045488763499616797752098840⟩,
    ⟨5230686281161968129654621173997289743221414853972964391741823710466418, 15286760804462581219554689976427731235775918052744923373019301227584882212864, 46021134953479510165652826541498981252498457731763933917273403854716434, 9436730172981350804738030563547361417399121739894842585974503811247252504576⟩,
    ⟨34886170987301684094915179983597573340345361445117983692522005263843327, 2595498338251594835367862295835545220164201592922278198056862179237450088448, 256287359911184782872140937127876291460418308962267737603803447296, 6641587876002640204396970871361989018217910241835366542746360983436002525208⟩,
    ⟨5230685869785828703572139331136940461679317041766987371368565522108786, 15284993957397802835225106678926988317260090568848046545135360006754414886912, 46021134953479510165652826541498981247306160873229106288742907525496338, 9438497020046129189067613862509605973245852141995403037648908437104477667328⟩,
    ⟨34886170987301684094915179983597573340345361445117983692522005263843327, 2597265185316373219697445593336288138680029076819153817014983785438742708224, 256287359911184782872140937127876291460418308962267737603803447296, 6643354723067418588726554168862731936733737725732242161704482589637295144984⟩,
    ⟨5230685869785828703572139331136940461679317041766987371368565522108786, 15284993957397802835225106678926988317260090568848046545135360006754414886912, 46021134953479510069871855237380927599909471676334782312571712389021202, 9438497020046129189067613862509605973245852141995403037648908437104477667328⟩,
    ⟨34886170987301684094915179983597573340345361445117983692522005263843327, 2597265185316373219697445593336288138680029076819153817014983785438742708224, 256287359911184782872140937127876291460418308962267737603803447296, 6643354723067418588726554168862731936733737725732242161704482589637295144984⟩,
    ⟨5230685869785828703572139331136940466871693128464329264236655395279218, 15284993957397802835225106678926988317260090568848046545135360006754414886912, 46021134953479510069871855237380927599909471676334782312571712389021202, 9438497020046129189067613862509605973245852141995403037648908437104477667328⟩,
    4178791733420918217694758220334932360496295309200815940365387728715470, 19435317722846631108674644789075577010781865247276759683012933485214040064, 31675987836840157886885021135169651376953494635646610510480146432, 44172255017326294269006494871497121444270162279062418408960207496207794200⟩
private def fwd40Raw : RawMPS :=
  ⟨
    ⟨32714, 123404288, 2143946587, 0⟩,
    ⟨922490050533847289016692976397584, 827654144, 57044281845973601525868343096852, 32097334741980370567168⟩,
    ⟨1326087548018327005647997973849776862485147848973091962878, 16919804455384300234016676264793956066007851833753600, 1972417542226000835348802378806239151480348394955038261248, 10074130786187588311993759670004247938788310355279951⟩,
    ⟨58173052878694167971860082204923885382781398467794704662, 7113356586984807232967914523687014343037986424004270490024007515757942407168, 31300498080877324634727431331640661897783285559876344940356205902068971, 4758119145706121838927931063540743234427865804168254338789570148813639909376⟩,
    ⟨61981055198788309362059578702368618915367441670203507267079368094023677, 7714054284822425995514891494624821764064828519572342814084242153185272463360, 0, 15504115103122546991170759161593393670739346264304217501106697419319608148036⟩,
    ⟨9948220320179144142794050128865956880558384627659612507416375823505808, 14147144448158953990436062748560563077449488297011728590653390748783973761024, 47719105600971618067297137691159608150622788756212029248131241196158124, 5387116701006236197210491836539619316929615408509772259628191121519605055488⟩,
    ⟨2777483585910193008717042448937303090740662074103047918642040415738866466813, 35128810507305914475775763222725481925145452824172663785289895474692096, 12585270945738245260809277038728750663885915197978918858195434412764007759872, 215561122117484933300572728815222957083556997619832084939943116868⟩,
    ⟨9894773920988360994987707165019344889465970336298406409773540624374159, 14595923602134232946687620653637250091323418712173629433924941258128537681920, 47234321034969393646390767990964884380253598749338012627840101657902253, 5410085712351412923894799978068619080151929404546653832890304372199513784320⟩,
    ⟨2604332573483338508082893438243850514613529588707093985655657038959834333181, 33807848402442754810211291163665801055455041229966968816203327398543360, 12436855549861383562985141502784948919563933007940839136421617776513077215232, 72791968391493238076881041592155242564⟩,
    ⟨9921260373511998100477236701622207472150448702095159608529211042437519, 14594156755542125953592911059714409809704268652604355068925204185358306115584, 47233826560956629353476773568515836552859577579259896953675665803082925, 5408318865781108552329509594562298610683924122294861594705964062344202813440⟩,
    ⟨2604332573558620335303236878857183863162648115108809937936068700831104401405, 33807773120615534466770677830317251936928639514014688404541456128475136, 12436855549657340972768809230808112255555359014927403933617664276513299628032, 204042590216236491005532546027718564794959709071122707990340304964⟩,
    ⟨9921733044903232974180814604259104149574776304558043812677271278197135, 14594156755069454562358037356136507172807591228276752606041000037298070355968, 47234321034969393646390767990964884375061301890803184999309605328682157, 5408318865286634539565216680567876161636101920570550051417918428404677214208⟩,
    ⟨2604332573483338508082893438243850514613529588707093985655657038959834333181, 33807848402442754810211291163665801055455041229966968816203327398543360, 12436855549861383562985045721813644801510285611251642242097641605317940740096, 72791968470721400591145379185699192900⟩,
    ⟨9921260373511998004696265397504153824753759505200835632358015905962383, 14594156755542125953592911059714409809704268652604355068925204185358306115584, 47233826560956629353476773568515836552859577579259896953675665803082925, 5408318865781108552329509594562298610683924122294861594705964062344202813440⟩,
    4070961819767104999157639129781160457337434413218987636225272696569547, 19435317712562240179620612922419233990358745209249355608257587083617173504, 0, 86577366436788969852985199728976455280007237151761421876862020669876535364⟩
private def bwd0Raw : RawMPS :=
  ⟨
    ⟨32761, 44761088, 2147025579, 0⟩,
    ⟨2382245004477330370996229071381831, 35920309667343937534174016035526541312, 163381485518528469749345776236247415182, 3863748594412642005807595520⟩,
    ⟨9148734102576795587145463057445392888525424876926243613620289534699797348352, 39253682347371828555022754661445671140159169463326698861170569575956472, 8306052792059612809965160387108477216805869248912012278257185363504974856252, 2253635524764252299870100370803642036114610823626752⟩,
    ⟨1823386170851292835274361520411349494392038942740701411072749526081287953396, 11808680428831914604932674936146727313834015158402388755172027562721280, 43213561498216807317498410082118402683459721518181373270415371751958301932516, 40364348908591182338328971883895265790456758272⟩,
    ⟨5102692768382702223041360785810863948335538650710480537523395077296439197691, 1435291520272251101391289991122110374449090956269117571072, 5065550535496306301130143837347736136291716646904389587206330806049540866093, 28604503413846828822141703007327947925825241155265249060639705223135232⟩,
    ⟨14127012053806633845203904141892212623749267792831902083905998570592938, 1719142194250276939915916527248134896897604944518679105547175081488062349312, 595672700685356990076396283792792330405472844046085109241933233217, 42584571733961579538480935259213128954880370837672786298699373893672028930048⟩,
    ⟨45535349920818947304873359123046325703770297899007205747743368717303804, 5275805335808778549570475158825485910763602810017044483051665970469409193984, 31103677845676275905210820609867935224317556383875108, 5252861289273017457754697276702047532309750987016838286525981527685294194688⟩,
    ⟨232698658115191870689969600831417413669031903998428665878973, 1595472281817545066511107646739662555001131500012776879676362766083315204096, 14370315123354247605925981747258807360874878943090754034004417740569716, 42660522379074089638571536033928602861568103923388823714621921435412444282880⟩,
    ⟨38768403307362620034030702613470764178633164602401531986004835938893818, 5337644983167347498954871154077772827440514156093719164156121854926276067328, 1254826505444755635537264537711675989854451090907959394358, 5417186855195180710410695197920964803537712376331771214192288122115062759424⟩,
    ⟨188665758280301762331617029679313754968359445599207657839376, 1717379337276117219739890260737451742879977938804096346998966006061388005376, 13022276241006643256108364992521584321568324607501192041027414828022829, 42088063930085893115315017921950721650341526624217479222920242417251034136576⟩,
    ⟨30599539467217344019226380470489721430585798925184219726405596621078516, 7585074449594660077159606881670563064310594507698500434644767598667111071744, 2361958752770398110768872900909010310139934616440787763277, 141381061343342271541003532934105336332825155906673869417503701925665701888⟩,
    ⟨21617373837621947684648826096168101908853701624914413079702764190047499658516, 16688206986978800236369655700968979436749208782908788512288557473202176, 2404704656038029607819118725709860419619699901888029300054355414005070199194, 12554203470773361527671578846415332854340803777380087431168⟩,
    ⟨141027637338804219382212547323046755827950933778665698277564280234409732, 18732112580780430665086254011720966984332163896032085209459410879389255073792, 7144456212114745065819573953668659936861565719006785892558302328390326, 720873602429580907454545293431290020414696294043935214739092873240392105984⟩,
    ⟨30216618501839929069509227803681447843374170698876419693342756378469231261287, 153132498714920191354914687849240684783609485302793397146548575983697920, 69880181761254458359660372918692454336248444873515618561583076154093293, 6374784209808034168065747583987603706556121677771934119372467199249207001088⟩,
    477059733318736339461186066041742322278535962981069454573568, 67149840180489480133073896577784097764286671286114244602757043071490287713, 477059731889387782653010393225190484288193961823220550089586, 561859766063575922976075972014402057076534604569970018729134685836811042816⟩
private def bwd1Raw : RawMPS :=
  ⟨
    ⟨32761, 45023232, 2147025583, 0⟩,
    ⟨2352772887213345278263376908004905, 40707607370913048607679135205845630976, 162805196581542001467422229337307379401, 2618554815788294561015201792⟩,
    ⟨8457896900235283284096925821704352757172690663273776442500213496946665848832, 39658081547378991407396080657274186557669349700090210952161151024136180, 5984402484667213037540994177876749948552524964961919299971809249544110997554, 8628705666801650829074566324916024623275236655104000⟩,
    ⟨2750980879859944539257470758889189056423052718704482059732730373138026538066, 11377231190783153668276506121995743947245333768319336652947633830100992, 43773662397166471535243182174075266794186258813691180375012790579227382544832, 35079072284020796927577070047815396421054496768⟩,
    ⟨33268979804157443529894274202925547903047467757252706182617908465663991, 4471889920954090738175340626099690250822569781483427788063275731394390196224, 707978624534160093024678115850689153979287475293914618759093420102, 3683901768972211788395993015851951626838330495548015376478366105948649291776⟩,
    ⟨2680306997416493061997469813453456913187805515684886192391322546327050265340, 14019172267082020361785188212454511510171350689853432637131324953460736, 44028093739069786346313222826881643185169802998169594603250882615525580503605, 444286268139336043701926439252052101959570931485760014419774078976⟩,
    ⟨38903203040699789632708258523952945793573934000653421060239034457030649, 4572600204022867825003019492892141846922151725966354453584711048319430361088, 34253213874124371693939761424371525131676091009728567, 3846449704595520891692256865686983187232156419150155655721926130883851386880⟩,
    ⟨2547793467410430379017994206819153607000269618021157450151642471118715691544, 11161603450839696112975893569215664070848723859568386220695112986394624, 44275445912196369362073963348225716359002427688499991340283154212165773195894, 20895798330693796882927378154396371534043480064⟩,
    ⟨4692778857388232068391904018336197759588869903901608960210414875875750215671, 1104653814061593167977438846011643305025150071760393535488, 3920633637416657876216765862971184475015463278630171836796518898670919286871, 29925540800537210172080386746591909756141306188085286707734105322160128⟩,
    ⟨7036546080264413261777657436209538546754602360439445998937775527109492, 2713877091669908052338858106820555093834384681316297274243362203862420160512, 486658011321070173844579876020241184383468497907057869634775579158, 44257777387103776191881506699102502591782238729185854674088373467624833286144⟩,
    ⟨26690347200479133396720620974790175615998397408498011830296029008265199, 8244108404692822755796236390868651203137924110731969074983041805379953229824, 1634333534920005504864574063277947064770494380005374793354157835062428303476, 26097818698883981295233000513013339905344121707435239886717503777275904⟩,
    ⟨21974276944718288475080047947603661638743284544834539098873693221798448410062, 16418607520313570940158372230918077681220852884420162889775931121991680, 445269320090868874021237673337657990819023778153197434060893956916631336615, 12554203470773361527671578846415332855982563999940329734144⟩,
    ⟨144559403104867549536396139681225751725912372908263579988150644405403422, 16825684597884553973461085327375176617765067478427681082869845035449956958208, 1159360804667622268432443660039108096227672567346396645404266714890954, 75974423785470627008468543052654133141034886679106236513129112970404954112⟩,
    ⟨29244852616211817713174223556687152525001845535053798010655647657284299946245, 148980686262857541350706962846727556708737798608862408966501395247136768, 77833366028063897097226650785041005970123623107292141376842834410874939, 7267041977565135576736194040941480698102456726991827250314132619929636044800⟩,
    527276547288058382166909441529160412541421265584688174465024, 102486592760132881923563530718788397579521481497237630845790623240489821307, 464505528418614844839497586462119537409574696580284231467701, 530056384095774788593247229795238170713630724073481094746600100990596939776⟩
private def bwd2Raw : RawMPS :=
  ⟨
    ⟨32764, 34734080, 2147222034, 0⟩,
    ⟨2168097597808907968243053275526800, 45178174966111535195843909330036326400, 162119868460018047539897626430166561654, 18520703031216021569536⟩,
    ⟨7579821169774689030224842194047511056344572868236286597984701182405066883072, 548545453636499941255917015566325570055158971253464793071, 3751016319753291057708036109429436614582970857416847072560198474726617514040, 73169295254646836402726278946171277650080271322582390137244076912672768⟩,
    ⟨10190859840277098401470112403023776472002613741123368174533996499053696, 3770451636296721699984587398513293542240406809324854407268357114044604219392, 269040021846349530765845489454457297290947303080761231630745499411, 43558115169753296162885330664927466645409140604759088513469449183352886263808⟩,
    ⟨3837591824698650763854937136008586529623617595594917387166087002023547404276, 29602410191009451061302991433123304361155147013274572474245433659031552, 2383498447063000852056612713408211931068440126846769673698838929637684281422, 640101567821766627304480078373675129844419351765359735349391654912⟩,
    ⟨3745729068667391040266060679402666726777565915655335618741790063273124113185, 113512640844165769732983685304927727117020899517926767329280, 44920319774925643196847044826141864014948984121763633981986363585733534447519, 38256440354101356911783975992963304927028468628148522660939207206699008⟩,
    ⟨33699933333938299758916299315996625256207173319579037012903744508035061, 3858793989841704783833963938800269511646715763519024444375986231055746596864, 756382330613010641087847422151593034789021509175792894010, 2519545105515291586774988319495017642295137564873455436236906802068389888000⟩,
    ⟨3607901706277460926551154831348985417773957292745298307206466519056345934406, 11943367856482007817058590150343916746289068697711838654157593426001920, 45307294249510138146095280905972994680162191879748688692597450003371119376363, 22835963139434471732963413206844124357686788096⟩,
    ⟨29251949807632405976586988428621307175166056768355505554788922112901107, 4051380319536835267734515057984209497472222559901348542799423382637859438592, 619532767132350226839717276001948634139270673641965433337331843179, 2514247960651001343456528511505394624600538348777430733513979523553996046336⟩,
    ⟨3883529848478739396888079408710194868416556974669256218314690644359439264680, 8788942613591988923277796217192001722973582743588305188811805753868288, 45544052618561533508241875278706846227835661531363656247434753489237446784884, 289608827196939204965997839385777690274210234537485600270971830272⟩,
    ⟨8920835120978009584186232989807288936148596069627245829344721533617565630441, 380522947711848000827448294529604772739331217310849532813238599680, 1710969403089453418671384509667456265157541863890469519494, 2977156176659729644017270451330194466077722485768695226400406555812932681728⟩,
    ⟨16553407253649910439935720766939598532803773143790157374780776601302546, 22354149063657982389614609979996615447098370820263684719179480028425058516992, 1454115134312610317637668128896323412642422010377129094871790229325323727668, 21028989182391663338987684002303165593845296478310708625156178906644480⟩,
    ⟨148549499894174204044097490238650221920360904669187586818689753460080445, 14845049038267985139914782227785894258849542090266441535690701507229053353984, 422276448579941375931051808090538370959159272438110522358895960078868808279, 4879750346861232171748713994820946473886347724142910398682260842348544⟩,
    ⟨28202412847992570989885577567176906952888229284995487188405800903501231979289, 142186790398515202710290149052098296401759520602160053997471389899161600, 82982715841489669295714954597689568750154148978946350831905835956642264, 8078024780356006725103761485203308971131597360013597634772775698957814726656⟩,
    583770463016151131828658817627231049591918833117199878586368, 134289516410897555440538993177138073566362848694179472227874813935418564669, 451951324947841728620023191453429683719979559264132851059158, 498253002128385030349748787625111387954338987612657700571797518550404104192⟩
private def bwd3Raw : RawMPS :=
  ⟨
    ⟨32767, 12845056, 2147418308, 0⟩,
    ⟨1762694838212614375742679927701106, 49415089202675954540724817016402214912, 161263132510336236924915874331426320286, 12765484387504890314752⟩,
    ⟨6526790617785357728166630784215043394002132276636311322488930592152882970624, 883304334094377443106851247480152227153161665043817857001, 1710307959942073309478588715692334078983454514247669294189908894647431856232, 55537490134330317977014051079260439188829203958025729762579448697192448⟩,
    ⟨8357583466873192278385198301407367882810987993669279934675574741349485, 4869430510533752350382472064389992383170320733671006877420166524178194759680, 82275242449770798854120489168332378954048445277565334629400998881, 42215316253312124159517187604425564320623236415750929131930867851599232499712⟩,
    ⟨1206950130204220733508271864551518518305154797201172496367, 3242191432030375510621778715601678379432288403250384559581265541194244030464, 18440603520331037619552238319521427381671879347468021933403100629958708, 1243860334172093305979370403683005499357387835677689996472347901218741747712⟩,
    ⟨75325220824969596272615836643415126114397186185937017254664, 4913613684357041041995650837492437819031554119675371501100439702010566017024, 42623781404447348521173820807180229234925123171698102180057188283741317, 44853179586464064590801593845387141288000717956890489326357514982182930612224⟩,
    ⟨11284177070456527668589943212149020967447855088, 3187421842036396832317191807355032356649230580043795831269762593470161879040, 18710202987003261169404526875988123587065946185354770284262207598362651, 1356938546295284214618632111332248840743398303661451274374024759480645189632⟩,
    ⟨4770487074901637778257848113873668281300988238588248223359438579375832314424, 11619784733174088088885910601806489428319368774251459078602649919029248, 45347938229150138590455783109470283083348148512204581905316101430351790896348, 1794651569852193078923116855920153179790831588562274091008⟩,
    ⟨3457746423457322728710164356718747481555371207232508021652812570295565058030, 1017974196387790111771828179503349092227482273156693622784, 1284497816651711735923366274071657105069644581939103986378208977107237732448, 19707721013687117689901588028611473972939375773923592865879853198868480⟩,
    ⟨5208665146966677066802961069431725305183772035937852184892107648572313252763, 8708093626700106451006190467682412907649294537705338834932225598816256, 45409778118978329197457767350101758336362957212519082073235262639320082707533, 1795800884509278661443377896987451784312758504359598292992⟩,
    ⟨21783984931296698796110413410040313755135031159890757146527848206467044, 9569243702839729530307863285699802415680170612582071434550828494401951367168, 3940068954935461884513994399030298781010284907049681743136452016048430907501, 14558371200262676653059372779700192082950535826336900686302185419964416⟩,
    ⟨18831321061991306331141436370504431733226217234629858115034, 22705769557902718747350606781696299484041705453952290752417950508912914464768, 3238646225628005440876652781230459015921650862827448212402263228804862340940, 274799262562801760614125005775727559281989796487899456432331423744⟩,
    ⟨12724832560755655693312144585427119882157790332053651515331987313657115148119, 153887375576098222346737487090179009518390321917371045465538651309998080, 11592893074946066277734566941190886417461524430761772422637674861429060, 759744237854705374881629596982537307040590993777803310075578363307699470336⟩,
    ⟨27011689113458750059278344738446003506452508000186357908114843424416442907824, 345240606135768492436537159522226074229224850451265947303936, 266572372273310652928463793436793168796161830235336619085697784801, 8802516110879672238537140883066273021837979451835203049176882601447754039296⟩,
    8681173583518501668979383924027756763742551407711456676675454949654528, 162549929959611992308938644166703607733987785620888422118781365805106355120, 1968099555141945524207698835408773382975428896687448910921939560714419, 461147083907158743141260411297399067021872490261176849076778468020796522496⟩
private def bwd4Raw : RawMPS :=
  ⟨
    ⟨21266430, 0, 2147352576, 324⟩,
    ⟨29798816550060114118366676429, 53502930026270247021655396485653594112, 160161588905049443886300974478073555785, 758371971590984448916520005664768⟩,
    ⟨5323575558034981151195867961850056894177712923055903241164201198287147171840, 88756965890152148399149406449434274515826802658, 1145271768220224267074531115567225547689930614857812699144022196444, 35382800164848510554485759250016916975723715447773235544389084978343837696⟩,
    ⟨31676000391043628967774272565399966181306247517831952544876411913, 6001985625920011678432478657359479741739946238637131987657504415785108373504, 41140878614074023640257569086974452153898117170470478472875440928223281, 39453694956581951809180877460493496022137386341842519901403411263083362451456⟩,
    ⟨48816331239583832224299571929340077133797556202, 2706834938119158299270782648751469161692923639751774914829927915907463839744, 16499487360296914071162902203635426215028849182557652017315823910649856, 307431389765090516736331934789712185414747684317324436023530340916114227234⟩,
    ⟨4936563888777501519120582068957654502333268904518159076629232292, 6141570776749130783104296696399758366677503329844927133566072201312783564800, 44726551520804888913286155298285435301850058089523373064916657955172589, 43356660122645315448085516079510556497378932231126551883776613874076769976320⟩,
    ⟨50466586384275085739717817664295470279897939946, 2584923973425124914593014716763288952518995795439123802060665643091268730880, 17038686293639888937915830903882326709278772893594150576264483558129664, 406374825367174718554517901177913599972917269725942141971434838697641836607⟩,
    ⟨56493915618774407949848942938676572196934354268257121155550, 5994922497333294303157686142131960078212925985474015879875967738626145517568, 44564791840801956627569673922235806770300827154681442459684132519702861, 43929118571616645549157962106357672000893611473311238473870641067596807077888⟩,
    ⟨42103806934826021011468620680279443837936500713, 2936524598213850149888505757729487217039015468743534109591104537771399577600, 16634287093632736327911119842482578157540494249812271343075009903984669, 293296613240692793732609296739006939021081780123505227177507914559787040768⟩,
    ⟨13164080398281796350261730258833838483492200696217803605621619520, 6602714868102209039271002314112499437261402181213913707370121329556645216256, 43378554187447377516461635442233127524651440760983350665867376384307368, 43312488946085094003909496879744861043224568295249790500190000941602338832384⟩,
    ⟨1216035211752035613719610168925994875896109897470504370142, 10134653770665250312212575256617377693300199597456244657811749556238312079360, 4590281857708162725986350733796884239238554064006468848799446628303368093707, 406439845356898630946104122446609596619407932810188226611243581440⟩,
    ⟨22947830598260269381524348601252733763759610204072462255591450468389199299880, 44428642421769770464790138836758586528874325030936474695660273664, 322107517095626660044981963325929844241672907321735860446281165562, 4858831989335490312013714921346612846742390322518933088486354713119754813440⟩,
    ⟨10367858576362271180753871096470665643044688816143378749485056470784921337695, 160222963042877089922142137163116711111232036881752810336739638244671488, 19600019038025190781728950447028270305310705630659419508209256604106752, 894024614777862590468647161554473662968522152949886818604124840009354772610⟩,
    ⟨25478048795558544081628693432552055844772650713645411510840619412538288799195, 2879990770121709805463166574790018918942200008733724768285229056, 364891351230745113448634827798216876041090266018453501364628362861, 9387337771330650700258338022204302098203436403658009587410598680751515893760⟩,
    8061100158063846044830335277502768928557885714472483180838195243778048, 183752094736952660757853832654920376873676765264595073934695347685454075606, 1806338229634483789547826765209151136433778012413826065029974791837490, 424043295546812653388705953237250591703536650239658265715548713048147230720⟩
private def bwd5Raw : RawMPS :=
  ⟨
    ⟨67928048, 0, 2146435072, 1036⟩,
    ⟨30074447615370901404199570597, 57516515442970494237102203278362411008, 158738899566799808542400673546638485115, 786973338254188458297743122628608⟩,
    ⟨123679932871051350556296115326297432851677741017, 4005512850945868994340954744638678918837352953098790700882583274317031669760, 1406454316116448051137994538385330479423744920407289917378108349375297093632, 998410467648001421652157824511909524545436354930869324947811860915⟩,
    ⟨52244788526253498289688437316844257320646833450081596154447938378, 7085060638953587898889416274512450243559318302247254532461673526239401345024, 40736479414066675158596195512377969586287212951471355997547383245270025, 35193826683525502797187501225016834321116437366339251532268691356099894116352⟩,
    ⟨2219159913361650718974294481112060405330346828198585499807010129315444588513, 23886878460520994117422736096623721346213468028224924469691898529841152, 16014208320287480079477508772998732009923413630076922974270097090150400, 404607978253853944194947787895702424018461204298757014513563667708529410254⟩,
    ⟨7341258235257013711924614998629837184043446445484600564050559106485774598635, 29207737679395051798665390206857819598694386835870112194058256384, 40054422958699162127106801081535113597792262347421651081007439525685613325532, 44861351254138664621114458229113237040889498803311018669319609055772672⟩,
    ⟨24452671627105630304953769830978898912075650259190066132774047396691937, 2053076289614336201458999020722041042645145059737396060271197191422962040832, 307431389271438874015087135160494920566130182613098366901049015141375410176, 16472921512234157657804913451764371885177323501844833480127876153802988⟩,
    ⟨7189300706583245874737064469769872761673020532971273914086389688555777573167, 8842892125907824854025727514703534203705407009428944203732491491540992, 40679932031463739229386885217442742220935592266145875810624117275398709407045, 12554203470773361527671578846415332861553480762177659863040⟩,
    ⟨2477142743413481943860875391940935328331702023868980128862386712311341678562, 352549352291574371270950762803438961003212592574734136193927086080, 251808023475461724212257738059906396576697965289577372975104, 441727295538132133469959724549645138554410922582808000952541032423591247992⟩,
    ⟨5553788094191376600367295340933244000045014964314212584058869177467530, 7915474850207161796775115536842477154433089945467801813453130021147951235072, 1973569456769414327903073134992367003238484191044152880268, 39003191848489997673632800902224822932181675829161231469569971945424761192448⟩,
    ⟨10423429677457951190209792081485438753627847864123348, 10556927523146446811057715621304468021394235840701568260433678276140136595456, 5007258358114688104016000191950140540886363636931759541079991934215325220864, 338151382030293595082229187107420963063460714110470299804399763644⟩,
    ⟨22960202949144971484536358009148408358762017801900496825205426260255707253761, 99553044999322261530382936527714286838064008460952617635758604288, 2858030380107458450548275095304593808594656060067067949986040743749185, 6267006538768929249489445589701112660202410017475269988373178211413100855296⟩,
    ⟨12554203470773361527671578846421544295777562243376615423818, 7761923584533813747574217719800889366797992302039543127930403292039419527168, 763307102646555888224597214144985046498010426258465806022470067880734556160, 163727828995516160849067453373280013992931204955807276703095456520⟩,
    ⟨23326005669481946509669120802889690396468385194001460933592600525363191250605, 81605387625414707052474588735829341020071463539894845440, 195889299918249302845858673562299222417965939036558, 9745995836614797562518370897606433436714874707446881671790069481854554079232⟩,
    7252225654197968775035398557901212110013823715613621799075526240894976, 199653718401821280969642618181159509462049501966671157073348320916179931570, 1617596800418224442132273359764640620901658892073788554059906791005504, 385172660142256590815673945304645649133198680889144306286106065302806396928⟩
private def bwd6Raw : RawMPS :=
  ⟨
    ⟨127500230, 0, 2143682560, 1945⟩,
    ⟨29283810129181360269332665088, 61514612070811855211236808111488499712, 156900826479133575232264605839938052408, 855426470666513135620679895875584⟩,
    ⟨2613166808807230424291876283601849807002793826000632101480159488574006263751, 74221618456255646408663304632646284722683563365990197881319063219994624, 47503426027519427360344218794419560390418719941016677348360135284621312, 2379942997089109544703102820124346030900187867290117123524850156364288099085⟩,
    ⟨1752396533365118774451578676466563541061478230750477438679619278293545, 8040920991868133517387351660292661469560660123667527470548661815235672276992, 286729213052932300591406534835779261980407469643024269371408148334, 29640665100165536210400845993559030364604673710266282827860069675110313623552⟩,
    ⟨22727598696959983785819725900962236851944817490295781882577872878600145, 1743878052936265333298724322989116088195698203512015336660763980158673027072, 901092003386234607740120245483558164566353268691002738016142860929959198720, 16688206986966921192965605602243196650987395132795142171102792203764205⟩,
    ⟨7036546080126630477527396650225276712776171724271253223266899570608341, 8394290404804887087171918304361334949495591743168961116223481793286187778048, 262046638416012474567762678247333684722069524977770241098690619480, 34872303896085158960165848667711534752199096168924582708481563962687808602112⟩,
    ⟨1565426499731388370340701290720370310097906044037065310536191922896529031121, 22646355200407444473318542671072467490562003162574679617328683690950656, 16850292477123243087647103005750435354854584846803114676021140826095616, 795081179150272948312525415595351188482630506315895474130369474287298216456⟩,
    ⟨8240574710126384538284921329715708531717805981280954536647325496784527050786, 7252272138967566319057271130225030373789553279810469841433534329061376, 35534872327491951196745458810045019364055272488645506622567887352710731819210, 31385508676933403819178947116038332114066404749370588135424⟩,
    ⟨21837556800430459543389304784845068917268531225001515520019331557982165, 2038941513102691106351900238973118372837798575768746264378747881136299442176, 943496332591657470527388296276065069295345689315736666695643489523583614976, 15987593106825782315602416191909452945656075256592216630132798126031228⟩,
    ⟨8996785253851533006238166235860675441721164967636133880845865497340022311285, 3477885364844825260950641600987185721146470030531340369343499022106624, 32769753759470804292914026481630970426403571874992348537305792972730402891774, 284816341112825493918844891508712321318912⟩,
    ⟨9492453134473402078239897817331019327212110317912002, 10793682387747040423153583591549897480129471623982747359183823592898569240576, 5266986790793323968160170345949868325370643610075208502860395504948970782720, 278090453041437241389303217212056943211727510754052554261264663048⟩,
    ⟨22585639917715047493417513848434692111780851913416133388486014172996548186736, 99553044881705431190187262352945809512692070268677608661057536000, 2076142561623370260321667008705551438409410579370178780107687920754975, 7420757672069214229143444637832299288853009357720012830421990657982180884480⟩,
    ⟨12554203470773361527671578846422634749080463926457528254216, 5180556679847277607519979881808196106171027183538741020844276438364810379264, 337507258734592116717854696785290475188526448052911095150091066584829460480, 190878654191318789168181341681224205056745373590922564164833510994⟩,
    ⟨65162309571113693099436646855718394350625954702191270306204848865967928, 20544897669243052984554920684677617286575997711116393526656985781669682675712, 9860773468528162943637801578760236652196429687450881177539549254296933895505, 50361727916569324960061625724055771211063688569279223183994944955088896⟩,
    87623117677356639108334029576262710391178752023311058927100100608, 206727334326751850464677232600391790081148915863260642295800164078827555903, 19746054687854472505859745206377455586583964367568343763372761812, 344536606508958667329629184134384863382564389621263358641591694735669198848⟩
private def bwd7Raw : RawMPS :=
  ⟨
    ⟨199786354, 0, 2138177536, 3048⟩,
    ⟨28013229092617476158408186089, 65554279081699148300242523640729436160, 154548716001945303528590405467593792387, 952877110559058599343763463602176⟩,
    ⟨1192621768725409423157390996781308953563375953223894573882607404176633790375, 76567098026586184537413168735382553145634856642188737336822251554865152, 54566932054312894986283906452446727305227602936292346358752883855327232, 2982437846013576731570834190692089135145909577453993833845117574725743674630⟩,
    ⟨236770561269928185714371016902560437910487641445545693349, 8813033482698115725781808792912386066957990945449367572216696048715187617792, 329512350374588863845827769969719881599986004762745647120812892770, 23253509698838130133439210541352450854909451711876567949756667237065420374016⟩,
    ⟨21406556785138196911298740877397716129820411981179554738420858048511925, 1243860333603982568026650466757126796243489360092978021514009904186966409216, 1206756545526663532048750305916520662622654152568607501204612622566308184064, 18090124213658742777009813272900438215031948055649934988281929044001691⟩,
    ⟨5553749013433258798603586338626335028709963379531371291720237397659488, 9201739513415190737743667019554796215674932601095453573920949879549502423040, 314702809358698009462218206476138553462727792483877360780680651619, 28168883220641728761184839793695453728108445157206849697972066285929621225472⟩,
    ⟨21002131668434181822349881265790471957862099578388376007977592525193139, 1077776709514814441045820804218131382231762841186614821386380399741688414208, 1086610945102398712811460398939757601538828157618483933769717491379633913856, 17928364533655821122981143777158633934025060174344053726446462099194801⟩,
    ⟨5688548746769004814004078444458568955060924685185733430398367684382389, 9046256971719629430412300011857884907904878901170067816640273276766573821952, 334860233908781048091668206183146814324408478694626787292784649182, 28857954896942685340096109090165938618650556766314364121698318468597810659328⟩,
    ⟨20543823270865854368208017054276557040668622981632852644853006876049340, 1586628664170989127965809934907476280071992793505988296729564822480453828608, 1256228263337990011332693962786953670226629037244525505243586197028253728768, 17523965333648591792848075335314783742713388749339236572008229134009101⟩,
    ⟨1105357813353239351241631985748847400829326127452356396325919388487678, 9765363727087311479250913052986496471113901874555958327705927168354236235776, 343087762972488813689859740531639285393015646653455100036404765441, 25352527139148664106371127399373412402834151398192340176794774636288609681408⟩,
    ⟨10830783291387333849434282039550668965527315726590028543600453543945142566815, 9227921338112200730548826489175479742952069476712448, 225022918446578043847390950736777596534126797228647352506003750912, 5420705397103283457103015052566783224039748096073267914301893177939271287797⟩,
    ⟨21661590927059789155908151898949246020770780976335425574008052639952433272957, 19032361439010300738224134637581496740307993850583353131008, 22501452050842236116844851192877378944949574545, 8309482959033815333030441658462427761208254218781788245751783230769841111040⟩,
    ⟨12554203470773361527813812293173687182572730635061668314764, 3009088615557777344994811094998510789583411137200459608517860585822822072320, 49309742454220017911494543823127985765667694879264017286304809778544640, 302130848290608055936126862042945132758346163138652296343694188788540508770⟩,
    ⟨43783116292604681091999898924681006116383298185549769154512520445198224, 17633133706488275609552405652291789873221652122874235054817423400403680034816, 9897877256888509014641039337710111306996618672481810586521968281839289371068, 33808337529209894227692016655467712458514056475431648494712790783623168⟩,
    92971007488650910964110220840111424762959267140764264101113233408, 204959193184533461731091510620369319555342325925036113358227203085010814580, 19334678548524170995321009716380264082087018781195206713059338216, 303898935299429126308555632292477802203244569644075561606480208846782464000⟩
private def bwd8Raw : RawMPS :=
  ⟨
    ⟨284589791, 0, 2128543744, 4342⟩,
    ⟨1597741639423730794320187081055847, 69680623841537431784934862454148562944, 151574600986779521982001885212942816605, 1773573829349801984⟩,
    ⟨6265457519237721080923063130857685540883808288538477, 229767548186499263375953079185962895120582959636045075069315430224818274304, 64164673067819180918142327221054375316775899059130128837083373649264640, 3268667070355877152954868774379783069682462293735762269452233555422133684151⟩,
    ⟨153632678138615121672713639051810915518471086081234392767, 9401395604223618900147246956189067732796333219070481886920527547071681527808, 340208155105583644663190712491755518144140036866667986361050488039, 16590725077007429415008925070680269253076539447379369065389051468461804617728⟩,
    ⟨19330631018746365216309113991408070111442071426152610728474781224566658, 704971978846575347503744540496825430167089020982124649616053649269451390976, 1349871157712417605430579069016131651908665276340442486476664740674113896448, 19653801120353449522532606220341279945049407831022511518876585094284787⟩,
    ⟨4259671573409952804616089186306157384609142923505459857672424368919947, 9721192550461269852782044378027220332503871743449953963060250489413231968256, 334860265294289725022485138941785917460462044548914339098132504062, 20620908381116737496529881683488040957368581019422894593407397798689892925440⟩,
    ⟨18980127852257349303609769038453829735945040812640241536289234627886975, 567157907793861369796247570740641395527350373977207511351172291446155182080, 1219124474904419000164854786085118973430742396008309500652932256943820505088, 19060682293676111597588073327303315721154433716616050835313151277336064⟩,
    ⟨4178791733408501459917920292091523526902184853759764698237544898712809, 9567476855831309682058921346850214569048021333577589095868291787731108888576, 357485946680354572715212193913260923755124284892669267757779410564, 21332949635418693081892905018201889058829680548962420831442305793913148997632⟩,
    ⟨1091911486369958624010817228450233020619117592282003320242134403086045708175, 18898922613673088894634654660438290659691071596621336280551315512623104, 19600102958977957713036396108247804391952484202589314470188107937349632, 1420545040081821000985012552588930217672044039427227129646071336366747223364⟩,
    ⟨10231813077624980257485417272080092629629466543877085212981058311330085688870, 5651077464564824852276053051597520876326193768507113472, 17606665913647533805496732622598660632145728994773992643266815011417806101908, 346790173334868468828086364630610783174429588155990437417124102144⟩,
    ⟨10692958436038782008243564960298930267878535533434761538903160409506184134496, 7090773682812837331527370233106117910953125950900474020585350503596032, 22295875893891192062204990495702318381410958146633946625576476687204352, 5498428065768457901993284356548268528187502156787327620425770597092585113246⟩,
    ⟨129032111718700166834813822648260651557251472941, 20078510084017246365978479079425504216919815488873233060692397697092135944192, 8973822173344130688695910170787484199272879669438119658392942275725752423824, 57278266702779345358659454543693194064076754976862589943808⟩,
    ⟨1378268878301594306981626135890347751917206238073652021127899418885709331912, 12554203470773361527811387513358462222178336111639272620032, 989434356499272574933751702353156901582781216208082683166101604730436190208, 57829085601039733682841218276083510238581582943520360840517247140106031⟩,
    ⟨29575238797105845259191783323959887606546702060123209965888108308234180, 15103008709725629249659522645150662895873348417632062889522005152752219848704, 10032157633811666223754884132139348073598935001609929209647699283782765774543, 22862555576300206610672875548722726943859006504780455254087593858433024⟩,
    97496145021284749328940108659982326247148322902258157177354059776, 194356412319223131534352195788482652679648415192154989590662040589569179718, 19334678548524170995320997466215054928200784330861710164109585533, 263261183210059577558173618148910061223102584777827701339930508948879179776⟩
private def bwd9Raw : RawMPS :=
  ⟨
    ⟨381058552, 0, 2113404928, 5814⟩,
    ⟨1657453159798410203665717828543359, 73959076477911484072250803833815564288, 147846663116515058211602515716653993675, 5685578131813550954431643648⟩,
    ⟨1632643093077565482228174821269773306805325076479468335075756925546816700172, 163204651774270654631414899987827631737458934732031562612736, 3286335540872842919438137755875357696723483413324010169693396480281265307648, 75541770561771017500622957177854870602582925115457155325956592024685364⟩,
    ⟨79881330198807439999687971908817397562701245511668620407, 9839575698280544488788584943098011752123139479057073754161950345248969785344, 327455406906920002418476722888426306429721034472936032181792757500, 10143494907401451675538816093630972333773251250128197651928051267902277419008⟩,
    ⟨15691022174954922798264062283685537850757529845689264611580460083937068, 144881459311827577796856719624776893737859845837968128135327083083469946880, 1356938545916406501548786249519920892686456590317550004433206693377025835008, 20381719680592427903087878386280144230127464289288508937287128328440076⟩,
    ⟨3181273706723866966598425934010377199397493390003600100145394947742552, 9977385374852078693597867954421092290652446198189104617039404142176400179200, 329512287603571509967892215634036217955194531894883042240485218347, 12965154819202344881887052886150113880082849368654630922777705400121176358912⟩,
    ⟨15771881857525570616088128836845302639452641584158962757890450607210281, 35336941295567749362692409036866580199624318970684362629837128898143322112, 1217357627789452488307109130826196195273985225399082062872350536585321316352, 19303321813906369075304152577740555579692140399264114064536737228523788⟩,
    ⟨2695994666715164932610582360551311902942572892530822560979932481084093, 9825436527286485531064998018616402038175361912634772972987968230306983313408, 351726599127407791536761284659636167942543389680533887543650375867, 13694864975511230972405869480054762805065955529520472421620903079181690077184⟩,
    ⟨16122372682730324535449756354071078418443008654439993870376942218870594, 567157907793861426290162817999352386298702124505565423227937386038646800384, 1464716216870767578628679533946039590180932146097886477411472244792996724736, 21433157600592484671866803071951059635933368853293442925392433745233978⟩,
    ⟨123746835106648463976158317288454547896853879790, 10459740015530024807125541519737051510798968434063336756206035372531436421120, 328689535324910906946391027775326603292061789660089517752174663609, 10212406148679488739764887973644774639243688403830770287685626061832037859328⟩,
    ⟨1779650613971563392028101459930476534085649363449186276966065367383797, 10420863988062910827985806127971414292479692740520822203684895051127021633536, 5512562842245547362696920908492199496868247827701033176902124738407344766976, 26339867893957435166921350261114894569051253709800045380484585519843861⟩,
    ⟨46932676035758478958452323689121455705016988816526828417, 17892934203167704711333832354219548708063740915325540425860033772309124153344, 9518016299495084655121243654633928690659971524636857376278932509049536728859, 63478073379934310794226465450586940515698584096955072249856⟩,
    ⟨199759805877934131857304976801443145872572638917619599819243685422851194029, 12636287763183689089958222500100924074352545735701954560000, 1521255322988104588102420337834357565478828985077203396513018302611708182528, 64272512854488705656512849059490578773543389064249980051532031826334896⟩,
    ⟨23886611888814093586310028453957541795615320789796948604744413107748832, 13097637291202163035602019300000255121610871066032796017908091794486662725632, 10298951540593202257575312055777333428955228806522012730884552670831377187973, 23994726886270558553706964511103228844047150839480125354181357790560256⟩,
    323617267526969442659990524315269507498081862856240581787588264722432, 176684706477839205041843202640374475921150284869355582291757068936794683819, 21391559245175678548170704589905270918062875505381298660037390481, 222623107601330022998964694883987937961358286215414219927196446099217186816⟩
private def bwd10Raw : RawMPS :=
  ⟨
    ⟨487947431, 0, 2091319296, 7445⟩,
    ⟨1702375527943997993009264700975155, 78512720821316030508064554974325243904, 143199695918954475238616961215690721240, 4043856869192341600805584896⟩,
    ⟨2996646007497992382404495196107101186219152580282278322945845091731288129137, 169481754167333072195177849703456288266278856160725451145216, 3074313892993713132080255086410831957303593870411885469420714147969238827008, 88185985548608124321503081804031070599086325099208659609945575442616199⟩,
    ⟨14079802882281714731542518948255407268813274940344132046, 10189413519977156733984686509593710872680961108404187670802641386718522245120, 299893205571789801207474783967893163482831804206345310299312246947, 4268722782384470363754040257456102009648577072409015794092526883860060831744⟩,
    ⟨386949132197603950217837933142394713684623926737716370058066541828118970020, 69048128337635849432147350048201952005765585321710355218432, 1250927721981983809611473988392483685157712385025536691356449826895611953152, 18871962667219328680808462140149004461494562762224462013668291365571828⟩,
    ⟨2318555413375000422521856183006720464181658107287958301352227751616709, 10039225022115619759879309304386234459087322997307325986927074711784365096960, 306475223801074625373106355738031621443275762603084268008692863466, 5791750155493144422152745172694710786247105173376109134099431928274593251328⟩,
    ⟨473525528034352505065148871946360919339530178758955349941923353188619812512, 69048128342020354344140058802813006503914449017376941801472, 1111346803858732181623769596447122404383970745967545890049269481748546322432, 17173486027188792782002097734613533938580167878289314608869020048297189⟩,
    ⟨1159277706687542354888352147025897377165823267894145500898279104208947, 9883742480418824324129951668381516378270520411532464818721963301940384038912, 326632654628259399389214813772222852459420079907216535214801769092, 6533828241255479209260631427181265661390936639709951486721177210262797680640⟩,
    ⟨11323484075427180702750292800497902435098413968106458116041949712514756, 56539106072908361317691908893703010506214051956319819745775073173629304832, 1402876569557449999488270925148340138715564321627635955079092006434416295936, 21756676960585628572500858568359401744263602158048827863488609887718400⟩,
    ⟨94733565603360206854731800364596050468024639832, 10525118263631359189081049242460196297709879058750826108987137099914511712256, 297013572596477690630001667258989571590967857791739049265775071598, 3607925970229461362660061139975405579559122303414124136459961921722019479552⟩,
    ⟨276444765629962615109553942352870892394282293755771287131127905870, 10062199938141218921571071195741863620265933224667469269090146300921825460224, 5468391665591120782614263235721773880845359166639171018082315501622863331328, 30195140267347336825899606749300042715051462739753741843915871078059620⟩,
    ⟨132081959500320999990222013731241769034486509919660959858, 15394623749780083906495185866271438977629393189205343201138073775136393986048, 10086946068879533307045579468813002095293526763131566106002966556222580344887, 63398862637970441062325010599526950025222111601642266689536⟩,
    ⟨86002382488758232526060276930578214138804355616715717570751002984807216, 637831790384996755787593442516111377182902336811843472360233833713427808256, 1759779676706447004708389086976288323061348281792078665876220619337010642944, 68073865334556814264506284313926521095623955085074712535522294057933520⟩,
    ⟨21217561536441500180022066441004613314219684260173647635460754005983214, 11532210791808514519584227755242469641842181140632034260787584585912027185152, 10627585094712327062750125280787474317331909780665379857613828604121290113748, 28874102880637600153060771941943528138358482498884798875356726183198720⟩,
    4717990666751378726505499922200862085134345799351414615274188945883136, 150182000553883015766493096867249654529618044723675288975339515654180975256, 673998666678768389402649993225479175103788026106557823416614720730149, 181985247689040221081081007655933627924587960045047876947937347735786618880⟩
private def bwd11Raw : RawMPS :=
  ⟨
    ⟨603355864, 0, 2060976128, 9206⟩,
    ⟨1726619345673362817262494366592126, 83575210256985133273767882802214993920, 137358504326110843302241013580865618071, 2051547118900904185024217088⟩,
    ⟨4318243028682717602548163583814251856579986361733725405339629428259263446409, 169481755006235012023456407119292320708888768774871007100928, 2673239609207567413677447437794671774693448831238921640803018975440893116416, 102178197868802741964521897747936597759290288550142133322763511581906094⟩,
    ⟨75711029949013637209448279521134626352482248386, 10525116565155541904591437538291248460500961641066623195546284567992312987648, 823350732452476083593191411174276011286862736172894163346964132760656824802, 14935810453746269241321143940871920229051939422482948109982429509320704⟩,
    ⟨812749892719369451419986025681542006523420244811146196391957388162838789590, 69048128618244163799680710343309439887292030367290693255168, 1070709321335096498618269342827208799076676686682902464876270190367717916672, 13318213653761031299591594988436791152734147446273844972107068736541107⟩,
    ⟨1617596800029048444682079646016350087878702264215667187615154493744593, 9986219610166508970318286575328608373229606921137759249387087940241150902272, 521219884384422638299714171776234777818332779443949690142087443637459766080, 20516519413846410397113355871116036740411119148539640428120502341468160⟩,
    ⟨885192752199551381950107601243752291331456316024767500530145773365826387411, 69048128448709973869295971831681999292203217257176097619968, 945263179732540202103213126797508584224989488990724878906121212154272153600, 10730058773720785010750513519833032781692785333473793710793152987664788⟩,
    ⟨40228008021857259571824578529663373192122489345761371464, 9820136525278742443186234236664223085022916448391953408803742880387266379776, 291254306645853469478244392423901796854578081673436541688833657829, 240313361886020805156953555062131748735527791298699570023765178986144989184⟩,
    ⟨360440414130670585279972614794742455472250373365956081716933440279978409476, 62872458785318380321567222193592801288652110386860237258752, 1261528804336098519885229152416977674234235712044447906796992061209668419584, 18871962667181517035204789636544747151153063343984058168957172839354524⟩,
    ⟨71228580164108998912826378200916876256834774623, 10488021377009955138220046699529373965105541195599688942770177779048659484672, 1970034477487888247542127268005141214129414438714672124594117951763093080761, 17631805120461234470410589684458231839389798099105004005178834518278144⟩,
    ⟨9632850197427215949728143317273188466586023345938834668575954843103523863895, 16472527413685534841599199660433955364148587529805758474629837899169792, 73636329379418423244202124241498621163732424822026078675610828800, 5376548994534597566678973064902285547295070924050602376906633603169172591499⟩,
    ⟨12989952443395598994202714646159274760851040149245138019145165721779530919159, 7376198763651971361346054987658303369161307090976768, 69048119089263189320084799130041293344979672702397321199862, 10784855323518845232431011264442657244602377133570596155428531466476099469312⟩,
    ⟨70149920684437197758471855303079689452528054944889973076554296842615110, 1213823933502750047374557855985431955352954816715609404896952269543865057280, 1727976429505469096101507506057521664115724060072427120837869374785826390016, 69314022881245576940389894871323508521799313557874531086130909221495160⟩,
    ⟨20813152874764204680961145021775222361343486441745734308694214528106485, 10267148293427191339582857780650538204570653087566998004495729588995908173824, 10927949095681869280334239406847158889659595051509922922755208523950839366059, 25719789120524481381466244917182781663423884792891694507842471037239296⟩,
    4717990666751378725736743459944228385071306972365197308656362059923456, 121912447486986944303293945964207597059307543849301334202640309929421843211, 754878506680220596117872937742051785969137565347822181347250378667831, 144881459324580344826816600251026690750841922164411207639511770455506681856⟩
private def bwd12Raw : RawMPS :=
  ⟨
    ⟨724859005, 0, 2021457920, 11060⟩,
    ⟨1722816393872678096969856911962202, 89629428392807261944628002323555155968, 129767514792704122601605042932010596647, 3459890413727383552⟩,
    ⟨5613337343896589810171755502589896604876942924524449635868016988073483271231, 163331947206224151921540671189889456120001850055281371774976, 2139651795585668558219058957397308916494531022981645632994272383216792305664, 119243844109052526509931561341536130601193578367797432656155943072963228⟩,
    ⟨56331682371490589795037214382052313380841089869, 10912058148252964936036646820318497008032342173962036476525765108507767472128, 5054949452561739581102113297053691698649938418418244916196702318523408532168, 10810938613684608896959726927526170629632766278527237675011687674019840⟩,
    ⟨1026538144885535235922058563318626407515138894917824734256352796605136141486, 13210373866979313530220631485152030243191425451735243707764956551184384, 892257767761215094741253899284310866967118296634156870002693964030205558784, 1806316426862397889820689538180549653544937112021625820010349494015812⟩,
    ⟨1024477973351724312197400429606400419314428511298302923669905562692212, 9903177798115342888617550180589419510516020692124989669403841635690787831808, 5774056207935180902168451711574496326330602405812132714650989116680153416762, 17416125547136510570156438387701311822538673918694934714247761425858560⟩,
    ⟨1088377792144551164670867945633340792856713446059438239704872066925207321774, 9328141546903330888315299595680253066395677208056766438073123632840704, 807451130645795802522588980638389862087598315341871373134730199969218428928, 169499178992236440465177121636401425283348634719924911085333⟩,
    ⟨22795871226154260509607740919821258873160766804765731318, 9710594029250255128263447227308248230104038435274699134180314231534223556608, 4978975028798071990314537484576999032828811507559572769703946027625084634343, 17550925280466006206792915412508717915909450806633022005871117982498816⟩,
    ⟨567157908048503200041695132765816354341506815421105934590193445411897834734, 7818384533543054439665880666295503679421107562630505812442160950149120, 1100745721410000959304046705804033487246049396489896997533992170882501771264, 10676138880348679460692297648461231020176428358310386386321197185897996⟩,
    ⟨53053472827306593184605702194629087382497946366, 10373186239051917521578499505192556857809400013703712417782209718271647219712, 6422489080691570153273649230903539016514561358998442526131838368396465226663, 10217819787000970307954798645547690192561669410711878662320611211083776⟩,
    ⟨9069225983739874284960501373429270642175234129134833603048025653980419947516, 29979460693928005379569199162132701176920511956551626684702518887317504, 51422017789301497614922934172052740887913882607628345475231318016, 5261706388679149277132974835884989503749321142607201051868680669660140542332⟩,
    ⟨10989885583093996201044550100851358832799988595177721579815196156370427605248, 5971695690159960826295886852262192122251447994155008, 62771017353874211553631415834498104252441683676466166184311, 11645314481162346985895702695275277106438217606842670043812985243029586575360⟩,
    ⟨1584920374235841517830328006343571000172586994967105397875193560642224092903, 12554203470814327996601280366470383834465974839449007161344, 118064984505260630467904176256121143790720562003803283628294209536, 1546059794745354186763662740773363016129250515403501340413614467979738622088⟩,
    ⟨9184071042718041745173980409003634688606082253426877757042378561215097307129, 21460171437339062481259525528994234896755603180272557595254510569127936, 23778672960465100926752292804045430310033424925085083025563575061577972, 11134670202251889971303804417698241997769497803498728914353405838346508304384⟩,
    4043992411448749666647290019659233673084134300361707768453352612102144, 93642894433254884190257624617819743557461147750537879820508011962715611910, 673998666678768389390958047029067547350265648072119152247147719457219, 109544518026132981320126399263117612040933227565850866581643476100483907584⟩
private def bwd13Raw : RawMPS :=
  ⟨
    ⟨849769870, 0, 1972240384, 12966⟩,
    ⟨97596088300167584453507025987554014140, 19735759679428801386000154624, 1795867344491856155954432391000494, 119241097356252316489202848200539504640⟩,
    ⟨156927543384682941828129135415414893185989984716527980542593, 6950839682180716274578270567642871940279289166745504829831621936265838985216, 144505314136109465293694614849666052703099311175967445581497129180594176, 1563659652427189029363039081777446594805609749390424488641722875513745187126⟩,
    ⟨41724694266453084561743878442045149081782742886, 11405010420438180437512780710033853941276457807695773675052201692679963148288, 8436694734514657096778120601398247648249807704602199600429405950217256647533, 8708062773653005544940283574755864212002127498151176739248601965789184⟩,
    ⟨909926238576017650605145902894365258815028437843561937638946543898259323675, 31408337867299902859964798836924851813484641713260002378589862094700544, 842803250370356911954431274918400978260895681820759054116027595413454782464, 138096238178521204697518713755182583741576848998287055789458⟩,
    ⟨404399200007259596920045456849632611659710769152448908126794429787815, 9878441939201452113661778046680914598268318664140771760375147056125529096192, 9894343562964228939192286592386960695602094260622012437483790793996905364718, 17281325813800691569454130157211693304932901423266813455719366913949696⟩,
    ⟨954097415189306616754773817754857087615706877717128615225348238068571208477, 24830110880515138512180534084727790152718353203905276582648346088308736, 848109183552379990623105149650677523486043386046303020456035319144268562432, 138096238178521115494197637254122869282392373287560012635476⟩,
    ⟨8620287459273725056307035298320291516505610432679013942, 9641689581870139293222283319733973265911044012456307332806949197393929961472, 9037422736556174190548984172039514956099398601830732603851768148869678382497, 15043650240420941439986370717294073452158218594597572200896292907384832⟩,
    ⟨413442213382341929057505938417457485349031101060481440156499801548991789934, 23616913280493552337617329296251261038250164180620943207396320970014720, 1042444486239532588000418233064781866939413598514215391795950365078859808768, 131819136443135728176986186277534740941785882644662181698623⟩,
    ⟨39427717511004417305518884606346664911914954539, 10141743751049081917769815660868624347321121364113064056676868212185021022208, 9733560480051295415069673355659783832746527386664709131390431983770387627087, 1455837120176961802234326554958152096821647259725710060035013311725568⟩,
    ⟨8153999204162045514700671157766106704336214239177888311478300965325729200686, 45751029494211129660615681294628897293614019917900040463907306436820992, 36201100606207190482495618433030544320149042031541724241781981184, 5166299693655089892526468362051446327529157672761966207374879750156789489693⟩,
    ⟨9511035964829711654885980614663194891148738872907601296025280846624291058818, 4802494380285031033223197511445972123516937249882112, 62771017353872405174212720624048566518268906899886215606757, 12663023512853867338661286853453962166046496714776362397507491357580926648320⟩,
    ⟨1798700430596321038782416154593891630821514342377251744907533152634780677132, 12554203470821441934319611637708606766537322868779488641024, 89268642079645468500528354774385527042194653196013675886956380160, 1295165624350556911418048868959440207170173495755888541203369709308907368414⟩,
    ⟨8189336145247811367618583916077120288468933071729441116967393799182293499900, 21999355149758605216824888691986259757501629813595865978004792745656320, 22835074827096049046276261804140418067804811092906294552395230700503187, 11217712014291537521122255782104486486692241592094327523337602277280986431488⟩,
    3181284402503409385764622010678413034836009714364063874401384261681152, 70673882591135768640741949910912231800202015950724745100862886510860442260, 566158880010165447088404814810264832130365017362969336189542754515909, 79508117922843529357948423339211303359314103199776532381082604294719406080⟩
private def bwd14Raw : RawMPS :=
  ⟨
    ⟨975270410, 0, 1913257984, 14881⟩,
    ⟨108909982490423464631488822521488242337, 18866535927753814850496757760, 1991087957198653051690823814294107, 103300746000550395669614224469833809920⟩,
    ⟨144373339913906926511779190992705202752353026068838468122689, 8440302676493658131542399903348836085289512063931693691020393104345166512128, 188530907043509966162342073383431288539540177643328349520461436252651520, 1153751133372687168119127418269961888219131509191930754702063420745761957971⟩,
    ⟨30931133590364306140589161072147330594341155588, 12002206238088230820738176279253565916997430468140180898797679003960095408128, 11026892531450560818054783593306957112758036486054564765406313772415721288694, 9058542080332125356373977381160202792378757390611267607655882613063680⟩,
    ⟨328633554230607738886486602796306941840334047530642752252852003990886316300, 55025251147724041760222410824163156678248060690014334570832752195665920, 1074287310586682076342486982929452865654240456817807088559351872550592118784, 106710729501583831337187369002602061812354753286046086079613⟩,
    ⟨30083705272820162030566944801078078462469632608, 10002121692048038963953124715335693505567138589301935857316395071322315227136, 12906817808380109634542706262725859693855059727094042482379257719070485919102, 20489559467191598069920387608366031638774436246212726752698694824361984⟩,
    ⟨342768330743486923711859063165246640462419130396721825591774715830447864082, 44214312534190355417795000144612610881499395727938356896013150601609216, 1250978918809221795448176773428812956655940700172501462154911347456924385280, 112987831236970601303663670169022108308426085936181691819060⟩,
    ⟨31577855201121697856189172558213662381036302845, 9694698417718490028459793025439984616228529320101631259411189754489276137472, 11950953546341585730467427087839512731226664974326281592106394432632055674418, 15124530080422386654702380474291377026410886245262515894852518659751936⟩,
    ⟨193346785485241709953208881150454478712382051110568578503237466485, 272138635328458710195270281035490249940261501718331570978322732113532551168, 1254489831788781335381501555348172683669380313535251923517930670552387158016, 106710729501584701068291805883932097058870013582852610859796⟩,
    ⟨1245152656345916869081808350141177705720877714377831131, 9638213501137559950415091208683279450013634017254240737791204393545302278144, 11950964222455783353760967774496271915748820652010583176188021945220007277779, 150825241921910353779965445114768326127716099635032996446208⟩,
    ⟨6399520068815306940112648516687586909865548574536485963279631706143582615520, 61333878667824199463935473258069575618499378935637815102632464643784704, 26328073294747924854169191815302465043558390269523635670551887872, 5169840208651153431466197801642956821102461316971241713287667885632743548740⟩,
    ⟨8526901583589682949258979686734899435543938441794126843034133051999214663541, 3941669915891004998910225105689185972872715715084288, 62771017353871022514056004920196603924403505124598991563380, 13843283310266225364387071169780171885203920142026350903135864520898598928384⟩,
    ⟨43567370898884315901626933399987079873343280007211318358235877324320949, 1895826900507206398912565544765596037825028566718312750346409975987847561216, 994734897537284700820452897715886226019249819576456663658738869185632796672, 64056833281150838308519788906950340604262633766561017454538373742999380⟩,
    ⟨21918465025353361045604024590788890008288858806675219350519717101993983, 7199901788971916143305378704012121863068970221635943318823862260973879427072, 11139970743437586226049059519617747965272525071140334576129616211379508609130, 22268915947078982673865766782807790675873315664670624999635144107098112⟩,
    2345530169583129885934934975692822558222542966206693389667481644105728, 53005411943351806079976075631630343479918770423824887005479572630797291980, 404399200007261033634574921880570362239109337947897474922324385627448, 53005411949110852332038774880468333473781109502475752763054335911373307904⟩
private def bwd15Raw : RawMPS :=
  ⟨
    ⟨1098739195, 0, 1845166080, 16765⟩,
    ⟨124232202694267396344434324583540095239, 18154471923937404778178871296, 2214196809362786148326806167429981, 78242721361261317534326049185017626624⟩,
    ⟨119264932972359623637060227700377068650679117341678495888759, 9991631819698948992182204138023765772476563196420771407666284336181153890304, 261376682938100778072019680376823683074765079896203403631112751046459392, 1447047746109855297498558683775072536065680979698978387479025413166301458373⟩,
    ⟨23036669790084499458139072908766300658034832927, 12562297350742628076651154146453793219272463286277330829377257690043474182144, 12859112937599417295014944640187117959094379366169147801452188895918003268750, 11781496693714311337124925973651144918806039105884996848608726988357632⟩,
    ⟨150975043134220654367718426060212941205723324374610727213170783863, 835803935951484042571191129305642216470480895037567372831412391735703109632, 1713920375879300880199356270004547050866938314978822413988741006680899846144, 822833880983163055108258494153177550796971847428444284224809945⟩,
    ⟨22546053395716842941536552702129294503940486550, 10367860247647771147619416107031400762223967914686327309798433585305889603584, 14928090850460253234668859694197094281405019139990116840954704244134955724308, 26528587520627068304991207080052846310906895200007319917908736578945024⟩,
    ⟨145215777183596433220176034258694010384174316949355632182352639617, 872890038586816462676468761801114609270989115203830688217655480420015276032, 2175075116411312661180642555396758987990843666151636954807057074870306144256, 2879714577634670607980375935584053876764417886689182621791955847⟩,
    ⟨23951000343224260077544438270862489466592851267, 9952662807158573369169828302665285842174954440798646420255630742304571719680, 13829111976171389190782691038896316028673429750470564656322011683360035516101, 17604845173793988336518390438088505917473648819739533560056224606584832⟩,
    ⟨163727703453460001194419436199024163779303722362145351594578573048, 1667973832851916124886345842461686382720202963126111922668511749535204114432, 1894120147164371833051305359390279059380720433687729775202503650547094650880, 81602322560034677496874465374711286158312564700852160309857⟩,
    ⟨45591742362771029047112822708997123991479580145267799557, 8486259005636127168338036772433430966960055691610853168720499487831413555200, 13129470517958039932394650747268183837872677444450275763706810447329972792673, 138300155866413444140602674861868849170000662703383563468800⟩,
    ⟨2970069916060305525545318661410678413848309344452148993892979917072393467149, 69826261867970373901549556343838224051964473529057823004558270046142464, 20980183617065471415561885113641730796549176167705795433283256320, 5494953845103123043255154410460708277712278674419810180095301582333040144067⟩,
    ⟨7959740737168216871947583516330017661500822395610157457217000521526665050586, 3500296421413330031959485256183959279981902906523648, 69048119089256722035231095593335851018433731995711204565850, 15201995604821390438337726103503617773195660851894204920154248720095870189568⟩,
    ⟨1908232843569376491621050020434689594091936889140006949341315075567157538018, 12554203470830719044322200458540493015031275487619469803520, 50187896105736524663107183502828873213045822338792328514336653312, 629058457580625914626950063081978785439815976565258380464648463267064200902⟩,
    ⟨6125658773586658470665292435199155419931093258111718811913729648178756550656, 21001819022523757722784675425926325028162911897767365617484991895175168, 21567957333727530763205080512289268141701156920743287315216076644941913, 10836073048293647239981639300795871575013638441013069554875794047328833241088⟩,
    1617611198193920695091186071888355052635810282050311350963407438282752, 40637482489903015339265237170049113999779109499026500460088781769705261258, 269599466671507355756383303554458773356775261661542165395691420941846, 31803247170124710711311054359671997123885509288224936784795304021681242112⟩
private def bwd16Raw : RawMPS :=
  ⟨
    ⟨1218144618, 0, 1768554496, 18587⟩,
    ⟨139232381571410234833640207963710847732, 17583852259470250591046139904, 2386995612704646116056118132350174, 45687020058247948303439852181653553152⟩,
    ⟨87879424295426442825330898396043324565866292578969946059299, 10465220487555277805253458336663823939012240706925119523278775296146393792512, 336136615046071839608886769395431642183301166490782207671959685891883008, 3337574105410385246233014863285293165702217398540865668598385003433346217815⟩,
    ⟨17372280509657745186322242289607907679332759733, 12622369018631446885095344356762764228162156345993501043842771513934559379456, 13788474493647342131909015776316497715700107837213513116539363048990691108200, 16095088160458413704271648387574285826587982213491488718616032037568512⟩,
    ⟨124646970217081357693238919134103036266674090353642399371617858393, 2660996342349635756006089081272912499559846590980672698546991726544721805312, 2781135526287259058309331128848573767205146442377440920121437276226920185856, 6582074723200442653608315073919824356013369307568490455083529074⟩,
    ⟨16903964861013039691010025106438378145116616775, 11037496956709712905959798419349278736543166553563061088326845558542280687616, 16164883795782907953853332089904962200510655114780031625736133696876324464352, 34104332534090124816796103803463672636643292992098077759384544077676544⟩,
    ⟨117653575848466232014080300443568404635525453741867864517008716648, 2811149603552651241452054960540045410993508761825831009938440784188480159744, 3678701033500438427183747832606789246409282165771352810203025606238277664768, 8227585557623384082689356291755796506263953963287552980791866140⟩,
    ⟨18242009572400448283168174385582666661444483075, 10475656224393166559595911071012891574714745143404068469810976527305301098496, 14876852285560699906005099154393565085674628304568392042409690526477288810376, 21109638240511042113625896804449281001942564257467513410235730552160256⟩,
    ⟨137399630536320704519939929269897534365411903916539733542999978994, 3892467124622942579265771995060013780470502659039127169327844447728902864896, 3009038011524790263735740040408348939811072171396622091243169695418816724992, 5759328721641575019702211732175892546184449568830249247151501811⟩,
    ⟨101048924742369398790116908286369514324527872250723989671, 6106351407783446803089430170161114444342964396749287467273570476390815105024, 13244344397329819162466999507336423702389054901256669888135708191762610398763, 125787042432329549257945829195118984002782278133373628055552⟩,
    ⟨146449907938547256603421730162274383211383169806264945002179621302, 2673290131949749774898245535738634099197684979917786743871456171269283643392, 17689174891192390688858490534366352439117306942430270347430395904, 6779458050704368553009639558807348041877459104169579267788270011735913543269⟩,
    ⟨7661132367909184452116721712017426797338609641003235363207207618973402168248, 3886132853666307261756605490480788398038568095973376, 106744349009801973022794628789255969371872707335642193468614, 16495334315337767030806852748080874797884090223135738185835421335659994939392⟩,
    ⟨32945127229458604004209502875745090407936709847324913625731269850523801, 1858723112146860328281819983222766352364185107252763688958067824299499061248, 167850471191793122405914446477940617066563564589973555347731427137242791936, 57316846614362996759131426225520977345765406261765383068970740783007250⟩,
    ⟨19330296569888024623630750929583148014393876325191735510177319974109184, 4848228345751886600396112303375310290993539393906320599445097235008263815168, 10141702151834096694693162137433789871089716482776141804183407007347689652290, 20489559467040763345682359291774707010481832753117175144734363518369792⟩,
    1051449438550779935892204609085890098335377538236419254865661841965137, 33570094230789408972812924299051352589993780109242144883960539536034889728, 107839786668602942302553366023273906404114844060388342553015186652765, 14134776520695350303953398152221393590838675814386358190085880131285614592⟩
private def bwd17Raw : RawMPS :=
  ⟨
    ⟨1332044903, 0, 1684471808, 20325⟩,
    ⟨147664357292321938301482162819969350769, 17146214970045634167213588480, 2438575085612248529661538768787198, 18936306643076516361250751904013615104⟩,
    ⟨63039395635473568646612610923024477965641363346976616902216, 7924582001206096657808086977736890786057492560256401158392743856158160191488, 339506608379446838273645557845035515719618557478308867431490164669874176, 6189265267948299389741328172560299780925874677608736570266003646655972261594⟩,
    ⟨13491950846790541242279616402212120465118362312, 11283095546581910768469365225257190809907241139664979314158855453266107629568, 13320260021454742211884188281397633046026034808880881017636944931872964484788, 19680761067176894593491588032620225127335307088857180395130388660355072⟩,
    ⟨103666787111235980655763061710939076798343198825537135764168863670, 5023324167772896555352471848746671461539109818418853469812821742526799020032, 4014435675741665387991102190957154688855546166545448333936447232490609442816, 9050319004978780941784383524504372859428612989398433887453985556⟩,
    ⟨12622221790533041165561413379159255022651341427, 11996897069675583831494375030114341437216064147755869799056471939897943195648, 16912260104166886727415194672649971019080714253347889079465102069239972241427, 41949677014218385817540716230404964803950352566368229132880184042586112⟩,
    ⟨95027888185299648934449473834399409548138656413494371875779801033, 5549798518528000918883122934009942586809970137717992334755702183082091085824, 5645241636440007567686053465542639046997963162699952242782052779873638678528, 10695823562299986984184660567197974038021393000240367772098378431⟩,
    ⟨4525137532633316629797228765521179367801350715134305255204878909, 11240711329100134988461013782088683355204772014818015903049488016241339072512, 15391004781391875067365315066177367571938241741857213035866564344425599475886, 22996834507199045626212940554950225968803790614946885875609497191317504⟩,
    ⟨116419447430475327482464072183184026736397803895656007349930651752, 6802506432629475654786427946259588036391576698968607419093456892712445804544, 4339511568268301007765743907288858407058000493445557245078475227348888584192, 9050319004978780942141196126262090229926063246826421453565475224⟩,
    ⟨2468256983388723912647051922366142855408360610944045266921093827, 2422503019503167717080621005427048729209417853713318113305152584198043598848, 12353884076203702878481311549511081630565443018856802669954710321152784932707, 113258412480894387250598105264719221955079676424132988239872⟩,
    ⟨44996272754812443362234553327024640816449502676610587510964698432302561, 6788226422878552631921684149662499495915253199601506213020430139935565021184, 11107157402375208051517327575714929461338729903309293735027867648, 8115129107726052587620186520416159197823987354764323645645509485557700378108⟩,
    ⟨6012618386376422122087298891697790329179994387699922021507717464537889275166, 19049787042875331356904805258086235036983736660128238993408, 176359397517004107399606913157221179725847439314320429946589, 13576494498880465202207164977394437713086727759747828474925157447206854197248⟩,
    ⟨1759807741886280470458032501501848651508894996720405137861617324166233220063, 12554203470837141658939377465617544135671856879211393318912, 425810142639975577668921628687790435334110634785446996995818749981703995392, 53299814560956814874056707113648878634285176692099363731916408959814938⟩,
    ⟨3220979318657128273714105096269262221850351650084212853027996350175210668030, 10695779622587839274007300707469879045203173516742091407092547584, 7089515933988210094873008141012238473984643601538446524427, 8673471193844943570635479135532633420349304051270643636032175742963126763520⟩,
    8227522786606030210774870413221016770726127322907327954564221284, 28270200075174217384902899729721349613687293186440843976169347945682960384, 26959946667150735577099820862140558269944460657234017747133867785740, 1234134695092639918341592213120074381718475535028108549943525376⟩
private def bwd18Raw : RawMPS :=
  ⟨
    ⟨1439457021, 0, 1593638912, 21964⟩,
    ⟨150649784186864500798114465927001046414, 16843978183998598082341896192, 2423681825519490239711156783223251, 5727103434963914874269179039298093056⟩,
    ⟨38324935828899947221313122892389236481155708268877718055410, 2731877843580968931963261602567960076980754364049921367863828608656919756800, 253504378511230020221950364466479324458375569937868966360910595448700928, 5533765006901120639102079786306185150970219106320707518377739237989405443624⟩,
    ⟨11306477821348186200653675368197017854827068516, 8203477796600569574974982711554272636260007411796080222856328548711230341120, 11251282108573337465411835974866790173483398070045991006056423985054058158232, 17389165600443981804003345027168213362383319147276822570289804318081024⟩,
    ⟨91325502931326935339600792159755947938836723349891671179881311125, 6875053627114777983582143151431999177158828605964725304466682297942420750336, 4427911427073461256447811822314876189764498011813345844547716060625241702400, 8638930311445008656657572231723196012725932984020130010348143252⟩,
    ⟨9388613744591663343988921632943262396334504996, 12963364975303882063035528062785841726142433278088947871783105354860010733568, 17486485400206697598071196910817867238634689898078779143580323352160670325207, 49525422027681354593975898381678650114319446003258224775645548672712704⟩,
    ⟨78572842612087588512899781319932726494898416287799560418531240877, 9021702067920460334575566741632894207092480501810484481159368505969375969280, 7671852747986575067477648325123419985346106329958176359786365714576085745664, 11107180870325082333454570372073220867433162040242052102960988737⟩,
    ⟨9050275065266633242333680747377249789389522193720037213745478652, 11991641093271855349968496611620608397536889720759211810394438377839587033088, 15710804100102364466143331705856585723559584036792716485627419335926222363233, 15987248373733594994291282142707262649483235631595936849266552233525248⟩,
    ⟨103255410971905679145224318036028386264269969643888667294704495711, 9143630907037742487580024245779452058416205726138871452905400767456428949504, 4883723703694070465081582629456342190522783337473039881006939778812940451840, 9050306450775310167486224552956698223944685172330265790407262497⟩,
    ⟨1332202686847426922207588827508347115949054809210163632309581721044743388260, 164860073869632439449852474614721110893641017052901857447914575236169728, 10989898443022289256294862119962512667813273267949909244500109638874952505649, 106955354102284290494223871338739197177180144784731669528576⟩,
    ⟨108379082686714453925717893658096673405780131479024811935672198158248342, 6585039010429038428170166574375766733089767804019983328734460095594405822464, 54081654248434192729630670234724973113397191992807844965627616696729600, 3989540672269591828753289227453101612651650993875725516577619783128837014880⟩,
    ⟨3779293878777429910755864682573741233266170758132052867009722072944009575969, 12869999038865430891788579330155989112886111316019198558208, 822903828010055754079778628550055229701822191555786826413904310, 8701748673100369972385615474172915449022139808345412641704585940009171812352⟩,
    ⟨1621988925875548303952292657204302775043428695404394716950680079371592228542, 12554203470840152259541179230468119606174806237713476354048, 1183787533422497684415817555516929509577721718072244392539308728085370765312, 48824463414209808668141978639670972179173709743261128521694113655968713⟩,
    ⟨1312782062301273154565836260349327997155728186955987653528050424634857783291, 7404770507945427189697363363202278798053092175598753975712546816, 7002355250101462666053877153841710645698137854477636468736, 5913654326263751130756121193231200911092739848784873444941867647522683551836⟩,
    5347889811293919637003662774108831996784187209183040370746593873, 24736263306097419260709091821709435957111553402177206391985294116420321280, 10601190228456974580442091942239259374057184581793351392576001157256740133, 6277101735386703064580987953910036124849536833908542930944⟩
private def bwd19Raw : RawMPS :=
  ⟨
    ⟨1539899392, 22839, 1496800201, 0⟩,
    ⟨150899022296344239225561888366115454555, 296681472, 2398315707469295763339843362950501, 3790376721113086831138397535942475776⟩,
    ⟨343227141903163416127802816658324810703178191872304597760164125285180714, 1694406335122470598180945547525274878443294559325974344711294838591832719360, 2468258894793787247078680412883940143489961239555017180069429248, 3130982918770286043509001189983458128013711306718032426039530549573656268067⟩,
    ⟨10771259930892679548005231966938928770403302806, 4736927575970614816683397355674588959909946130694640162519383842914814853120, 8666388007097809321769982424162579912028224135985317422832231413643718366002, 100433627766186892222393477872085478048032237972153562038272⟩,
    ⟨92559631349317839871217018038947794215919261952713273695054030594, 1735358817629232438279272403446563117454960853016974092653882954917301190656, 539058445060930274307562335020213119400803426216657598403145781014360948736, 5759284781929427308677420166935497481502093648998028686873610700⟩,
    ⟨6980133269214953308728529245381565111685119336, 12090542147881384655917929170856595687341107806136312133389693326915992944640, 17477651164868818887897821322216718096028951846130271753902135251402194555977, 56831567574485367823601188099477933037914461437453680247222699770773504⟩,
    ⟨69933943686151256791586192427213833357083532300731605178029270814, 12348746480836932635941377756593050939544926056878857620345510957753317720064, 8661316706283910823347555914378946640284150128916897951623014117363210977280, 9873046175232442414287850585922026374274857776806333821103393151⟩,
    ⟨11929908040578743813451088138227435664210140978847520073390783819, 11145379960167063641581348308764800393742307869175230370348397475391753289728, 15827456041889076899391326978077637988909540460393240498207240299283623777472, 100686968435286284473269995014248448144559534787682180792320⟩,
    ⟨104078163250566282166301801616164363582186072440172210118789130210, 3221160705178304902285616502241357460508764819532629779519889269859389800448, 1312860488786127895791965796079958315998641184903671349766794286489917194240, 4113780224608221266790060266554717923751477214540768497031465065⟩,
    ⟨3390579517309719528670434352986764973227907201554831254419361125163293769113, 151838424154536213063223284737891412083234225945805716075007550018486272, 9943933122569563066027493280389279440045035280617094529260293333454795379636, 106817908408462881087239857089741653822274671261171188760576⟩,
    ⟨7604618118908748771977951223199696339772472966669228672309167084895174354144, 18831349682577869547586669245685459251013499249526176743424, 74382492854668615194851337154354230190402915145831240130812574363615232, 4160924837562145384983865364016600985945036873687400571668822143753273756787⟩,
    ⟨431359146680687338450063070094756809246025180555716515697972318600916, 2530124996840807826775684291244962715383464904815155010691014003386409222144, 6182218153540694595949535886388792600920393376011501811041788783595553361240, 106710729501573572985208420194530329073745299945503588352000⟩,
    ⟨6277101735456370592581198939911555885749773620943603630080, 1445299609241070522527599117188416190621407961167298939718392986351951042878, 43890793174121241585717911734341303465554665670427804502740771562084877, 2144952336655356741313569577907133008749288180858151367517708237442568880128⟩,
    ⟨12320695626888729225473407226749606425469625209600345282556640773570552, 61839647272179965207379030652467059004457657114979505764903030953015115776, 531009704910030489421167244940304139702873131516763832320, 2696224068905368525654019447136530696148414276512153185060525552255164612860⟩,
    2879632975312110573771202194594314039120012137151106251178908418, 21202380456913961715088154500833196820927237773274932248195843934153342976, 19435506433423026098556212354051629754087285274004220196515050667571706796, 14056418984166728269824⟩
private def bwd20Raw : RawMPS :=
  ⟨
    ⟨1633222656, 21277, 1394434393, 0⟩,
    ⟨149055876546076470396714603654062046955, 231473152, 2375497996665187634112314283329967, 10093825108245994270736437442882043904⟩,
    ⟨316725492937795092032807622014781028853243431566548366296995395720667132, 2676773303139252273027059888624009276589854978504135480978832280437403942912, 2092239537168693516653561413610314473694626589844123942912, 18717992012162324711333454046507388949988881012386056960238403603628067673019⟩,
    ⟨11551786012840646847078998269651084877368426096, 1720934140836580793484634383238488553268163508961222326764284443707483029504, 4639810919363896864205814727913842575929132340880079344442631918362306940559, 75325220824640169167730884913096689310550667394320531718144⟩,
    ⟨130863673681980554881153563898958244046117780819684602335989801125831174, 4713947968828729423625428099128131835986705128875569918233947917662594007040, 931128403139031294545681361082504109589675898148832360056093163333145395200, 116197370135431811718485608944101252266002115395082957509934766048170150⟩,
    ⟨4083183566757147836058600323612837934819656792475397381802718749265548574290, 4906710293422237194574996113708964596415930551910401677569661574971392, 35694969387414947915732356351013788529476784291562464485611064642703229, 11419132579706715169005194008929127795127849386120105828067111760052046790656⟩,
    ⟨75281833497445176428589841613507554909550081336232032996787249704, 6362763173900728224380511382756884530359480825483934338996728387753358655488, 2795375662277061357433380352991169380438972428821189930742385549750453665792, 6582030783488294942717329002051992741917727029665905918336847967⟩,
    ⟨3821690201115645304890588113538880206900741713135042458683590946779813674558, 171465269030600855706591263486578996789848631918532633982105421220937728, 169847739284882579780043248197837527979653263508929387357210490292801503, 11943886157901878180970922341982382916119109629844352189129730824607623020544⟩,
    ⟨25747074458204812311743224900442630931808555956181502812924, 4159368709517856150499120746805693411945327438558616278207776657885150314496, 97541087041763568999857625047671301891494694728253817259121999264022528, 985900662148395337304290413201081140404236544723633704836877646252327587670⟩,
    ⟨268560753846314418405554852572763073044766566640990758554588149696755170934, 38903262690238576126147234161430768193908387450855166166485552182788096, 6339509869460084831893855461246331278180858310147423281157676220084899286779, 112987831236960253750065056718500810880238145695933895016448⟩,
    ⟨61295044760257317397424778425204360260255159326911489607049240518, 10131188015267257320480197442062532085986796801091312695628226106513361469440, 15352134145859381440305377272322513953903984613570100159626053166756232888320, 80017139397283367215272041004070161060166293917089336038413866079638308⟩,
    ⟨1632566687905415009883157150466886035388957778292698348366432608081009475403, 4421431253418982028060782351108723965918224501629209161068045960740864, 75325220824640169166141466696356157554037779923798644623808, 4517844417168621993914021959333377140006910954221794235253460626481086464000⟩,
    ⟨1196155462854966199322720750912496668850378890326370093707523167072402014208, 14342737701051745401497793278471687200237031385492716276072315269108582, 3376483239595333145069524827809768166667424954410182648022887160772011515869, 7404770507952363476468151481440951849438531282258380123842412544⟩,
    ⟨445255732067124045551567431482262576221097318392221406056663042790042664948, 2515244317851928440953356204423906629805743268036608, 894024614781153480268066110130483418104584134615587663244886558799309045760, 13938292426916880773842917158871919476693271456640009265681158666191318⟩,
    107841432173160263508603504659237558515255889804619072159784965579625, 17668470647783849572935100615047118386837624085903721711385680702305468416, 26502705973732645640400975909844038539246580883430976981729237829192546725, 215679573337205884605106575953241305935545946471596296429452017401856⟩
private def bwd21Raw : RawMPS :=
  ⟨
    ⟨1719271424, 19635, 1286825594, 0⟩,
    ⟨144403787564858583598067263278879375179, 175439872, 2345470523072281450159043948250791, 23380912769660942649628209333481242624⟩,
    ⟨270785728184677107269380059253244061910279890847306298545583980700916334, 424043295546812252692460599898359309092492403596648462996984116811151704064, 74625132374674690603197093167548679945844679734599777118732109286539264, 35269801107123385791270773304224850748307084376703600542235097980034785237478⟩,
    ⟨904625697166532776746648320393643223610411634966787506891132212375485185799, 13560879090273620714483740296262914339924533436403293826269866206363648, 71309088965071613385263121136402596970341923090401367554425660337425074, 2381709843321262139503878874677606082411767621574833206723514004634073038848⟩,
    ⟨18831305206163588109993936022903074213498368940139269676203, 1956144766686582274790380951496216538637385615956678871836401417180007104512, 68586107612247007882046340542730047242525967232376108456700173111001088, 7293544683405170512519852083067012941873319849795319530827217587827837523732⟩,
    ⟨44428623304844471094647306022102084320221970483273948607673302771, 1150221267483154933949590791980655824853639002547140173770460095463336837120, 6097389220550204396717191889190923840368254540588097862272665998249145731957, 59123192248767825283331316163118565112927701211808916876480073508585472⟩,
    ⟨621930166801991309121727661809947530294720135194903824434880337348641905874, 196996408046961467667591888371957674778499613652388296931522111122440192, 109241704306677574666758614790681543126990515677531019851567414257647616, 844552896964067709540816205355516464320701868852899083159289846303238936274⟩,
    ⟨7818444183013888434172465971784922936190694393126572732500409478840038, 1381674404656696545755988059983019982402849825650847654791205309685053128704, 5947207220044041734979712083045427279578445272817125647128829867159995026372, 66645016134774254098636317844222724106596341604205320568858465185824768⟩,
    ⟨18831305206163922621171913898902260955031073549193716981173, 1318325701393944169910537652887245686141835813541856131162941471147597758464, 29440265051544424868637761649131546957461412791563438525161243209498624, 5908336584618917198126546842484698629935763581691097803248507560474863228378⟩,
    ⟨823350786154751440484034235947717039318943291647200709305132531709072408332, 8498632021079610323306968370058178354901350138970112, 82009877581830336986086063191083852648192632474481044818697, 3231594878563486912274829775274959461418229359724124846591696118455260413952⟩,
    ⟨12793739596109646068541180131796071584028042257691138503267274493142648707663, 64353392694501131393340938374245911974779239823031505916343482780221440, 272499176917664569369339587168519164657685969764253433856, 27073474166832347031809444078892607942744946648458831549192308314267489163624⟩,
    ⟨6928706293458069684334082492853920690674144971177749231606951787397015, 978833273920957762014231539282510851844626847082108605781686015967440535552, 3388826905098426904235897396651038629008249290250107697800946836702040950496, 57760720558805674384756604479728506180621660353526813949952⟩,
    ⟨848086591093624486639052620090750728213436255882661400011302893489789861888, 10271784520183580798871380328848774028806077836375992629295879111462205, 4961339314235372042333231711578320463614058628302102344527077404477948454194, 117528904878486067834502997832891664975939830918745554944⟩,
    ⟨416984480550738856681522358762866554204044244023341248656966333514252124143, 2056880696653052496159631507747053033018200930455099826363170816, 282695530364541493059079977040785730211702119480440714442623565810098044928, 12859897439863830494166739967752086566490150461826673520315081244541665⟩,
    53919893334301471151276638410146556140652791437052862621223217015678, 15901623583828211244910553835237855267225165936631016137770474119713062912, 30036400101232533602916063358680765583075960466416253646148289796057364245, 215682452970181196715680324846523924912779675506912511312270970585088⟩
private def bwd22Raw : RawMPS :=
  ⟨
    ⟨1798045696, 17917, 1174235948, 0⟩,
    ⟨134357006728935348003649568019727810442, 58828270260649984, 2272739069884186788236380914058296, 45593558730428197260350718634631364608⟩,
    ⟨2733532051897657840404881995918237689328917533429393773476555686671277883392, 14398165590320351027143718169471146342786623692193019851907945606, 134691919054412529092719725887147921979375596154754516437243786208239521, 47496382795372527547858212903040701726386970330653480838253789578794746314752⟩,
    ⟨9112485010560954674043447509862125004130828317517190505265054814863210, 742075767206921418424984950327658599031713203523327883206067436420088791040, 1620198758401778480868624270266728897185191483393670809355017685276992538512, 66078856432011413954056966551181565490246056179197948777119120365715456⟩,
    ⟨41548990072360452564412972880421861160546794893231642287844360192, 238718600160818719381940878032814515117155586694062292650844499348959221494, 7054668403396634225021247873150770700983686622371087, 18242709747337327937184452084357527059015735996031491428178075185759865143296⟩,
    ⟨772125512481754191594612495204829972757333245837545691357396567284575666014, 32087338881747539638600441312381234092748595488998402253179715584, 47557371014798682705798452037540209902689755368570941377135883381311531, 3593766929759233782866356034661296619882647639493628033497482582898373558272⟩,
    ⟨50599265137627085796265303044204842471938214369568940326259785728, 3818400818022786269817103964259146662610256099391416507810475211477180372771, 49444542187554640522815808281372432195358646864478392282348597488409811, 9779498503552471031913956417104122171897306246874870633566238106437340102656⟩,
    ⟨1000047759360192418490273908287086040230084116141574145454148161572429659990, 42371742351021055589682996548175532666362478974906576943474212864, 36854269308306848895832401233625161963499459231817390089980092564899945, 3551362600204552558956354195249206500746153489971579034306901372876437323776⟩,
    ⟨530054119475064288947349702787288527628666940695408841211096464463979610112, 196699770883539202176742338398145465074629938783736826059607061375244307, 5742239999975714981261082026540014238958929370438637, 16758579942640910199740834919394183166577852136559797814138900365386231250944⟩,
    ⟨7198305760129220833247966571213158491649567251316781316648759883497327, 932895250235897017425301166675342224517345995485914621309344963212736856064, 1816340754971338506246229067460646983673742627553142429270943416472540415957, 56943710677074835457997223381731579572593992104777734946816⟩,
    ⟨6277138417616276134550109985939852006334237337690931462144, 13765552014596243300360313374265586502058056491415328936268271203528208766077, 34865193129302711192394086834840850885388381498704532957112234603974787882810, 67804265867884887579657407589348716022366390693770423283148228795367424⟩,
    ⟨8492383200152451535320118315897339900235886413439253043498992311238597, 567157907822657699908160428693860182467404418511610364053133969825070710784, 2717423969043075336950035873974997580610866919452995365005527789858700133541, 3291053054354559791075285215640663463630384453778272526593425408⟩,
    ⟨394013446712619831750735916285063698828920847710164487778986982365575774208, 46485503744324070690877916157742647515932090386128023926147335880, 6924273646887468370742792675724701697678801558536162511915330435268265142797, 26744267093813826228920370200948902539896131571685572632633301312077824⟩,
    ⟨341008735727881639131681561730627950864936539273409061332754973605482299369, 1234129381164351965827374365139683881667967658795092464122200064, 97176588562811138127081971987043359198304464022262388918673872362913726464, 12320697683768846877712263757704387550979070648621041561281545170322448⟩,
    13121, 14134776518638450775996853978871369100066402785061589770851102067035734016, 30036400101232533602916061897179128252173042262748348935052647110657537024, 188722917679169791441552544381364314803929869164598377333381947981824⟩
private def bwd23Raw : RawMPS :=
  ⟨
    ⟨1869414400, 16127, 1056927597, 0⟩,
    ⟨103219387330967597134902751269977358257, 250512729361416192, 1942278404037190236105731684696653, 91581732005977917117527484557648986112⟩,
    ⟨4733544426142521184604818654224135842061204004483301775831624890999608705024, 22625687952520897389371467349796068272920277427163001594696781385, 174619607884608256806215997037515930448998818941749181973515088594756842, 53152060249728135787061804133674479080377571161166253479367357031976885551104⟩,
    ⟨9328163349769821489712262301706597496387490966658549617115278379876265, 644899178644110280297903587789585673811017917088089290262653060654599241728, 1478850993219507728267385486079643067562365004482426659045116726809131156761, 64326458664518204377356981575050397427130699478107929843911195860402176⟩,
    ⟨3728047306710775889034548530794731288156236667178840137808349147397072355328, 130998380855693108605229483616400068273198314672835046223261662041231594, 2734469563446160046851947015012963508145008874119829, 26195332087981262883174927584660373154487845851486827637633164289483421908992⟩,
    ⟨685550141107346695289220711770180004032177556487237747609409312675902554018, 24682568359818090640352806009831281918464992794882309192500445184, 34400914572972310750511002021343211461076193747189788553421993830319505, 2132584407187509929746765874227072974000695456061381877476458097969945640960⟩,
    ⟨33732843425084723864176869263274595290052488862594886951074004992, 547903733962955735672214218447838623531625833613221178507427795077752901917, 5964388181947443465479167183878811443776061314196063, 20981330219568532400769402290126191518907034162341270675610611485957721423872⟩,
    ⟨832199741561392617930895179148341708770715027141983011791723184675499311005, 30030458171112010275014877607296955629566729237144180224052232192, 23050774557845027255541562026546741059134352699858934789344407162717631, 1917029065284547041537600735053403240825639026027885102179908032578472378368⟩,
    ⟨4358811708837481846974446341581030682897927011852463759069863737971171131392, 132508137869053496257469000646524333279157555015680671223526778153161240, 1831261551575657271704312344921865827205720683078028, 25499204292679311011909088609582701582443359126079679726024302361540783308800⟩,
    ⟨8519343146819602182834428415880372791386148775026926706316498113167277, 860454520570932984799133069291272743638841042804426599547153844102555762688, 1144935042040246092638413063888424394457286296365975886926024174839357179215, 44455022171115900231607386926450019985722925208832820903936⟩,
    ⟨6277134929011867825344561866823217849102995602973629874176, 12915685797415304061423233195497536530443024304413989638140266567294501670484, 37702749515342144309239054840360340203765391467536098783927800004500642620570, 56454128321014983815071124907316696087822742921018232351526158719057920⟩,
    ⟨9301181600166970729160130351860837916072657635593080145460763700527072, 341001483534726890978727328763634389730269783668916486782457745931457724416, 2328717156472737443016269549554535116744584862095619491656286407598488224502, 11929945703189156125708109588277330407123331646131978534146539520⟩,
    ⟨3073433920057686543244698755197499766516812047983147292252538302103552, 166083624141001520536447955397715909891661433182115885637413843711734595591, 9208806901691582060359658594422425476466425733455830964245001536725957242478, 20273879893697960116895175925034914052796300638878956055699453031546880⟩,
    ⟨293302867460838577659259747965692054517317972045074259985733089544080490464, 822753000179945976439633911686409161184736973207470370329722880, 14134776518227074636673890662857708704803766390599465277515321150951260160, 12374616754350830322281351594188651529652866471006148992474510037878097⟩,
    15028, 10601082389081682116830182977850842763837559666666364735102514404309467136, 30036400101232533602916061897179128252173042262771321827592514258998423659, 161762971012019055865914225174249342532077897066953581036466822184960⟩
private def bwd24Raw : RawMPS :=
  ⟨
    ⟨1933180928, 14269, 935162682, 0⟩,
    ⟨16944768226064363938138297847857053641, 57212928, 157742185189335900559447527698153341135, 14325805771439486740780285952⟩,
    ⟨69111191506922428402704664635252983176440614817165626870511697920, 1590215738994946861168862926745179727289541098864774115537649252111455438778, 29872083324208143860264816242387519558897934097276395711405565931769185724867, 134422319587736196674752926444026696973830779237424566638806093624049664⟩,
    ⟨10649199913707924848016684914048158965870059650695028395679181640335311, 572458448988196522784988390262114314518694180817588702213937932707831021568, 1869324194535530658977515032620267341020458494828603112554204971243590452023, 65081335937070004301941019583823301149352151910926956484634688566067200⟩,
    ⟨7067388259132871996881714173966994952566115989335658067175694589071720448000, 81688638401468002613363322095253794220660748997471346698705682038737547, 52333252973022127348975166605349644200, 30481718245585242377636029680276568798006491686969116088954993683038164418560⟩,
    ⟨637841549885690251653325941675692227213556377224183363464002652179196313547, 20157430827184774026612113787254569097955751254760339581218127872, 29251563114042003545489873844259439006012371614348940191596496894755730, 1254461415992652911666765694576927899275546019825283133443198092938131275776⟩,
    ⟨3934768413284087589645170117234110362028819319992921340423007737038984183808, 118138486295462260412528674390787555237163755424123760437811944643644100, 2141099898689815632441258094905336196737166496262007, 28380920451274181520615828176232131852291671264465704041012247919984799514624⟩,
    ⟨701450524532805465383696924780829314458590869175016979546963035634809208776, 22625687663166583087257681118061042570731241017219881810806767616, 18036223243626637770190732446688471662117485565368543995421193301656498, 1001802285729343946259249666036969398880845969648976617768514657890705866752⟩,
    ⟨7722973066560046272120864438567257908435300765684295657756325877691550007296, 1536805684584542603953112596569499649341383731428807101385, 75892249868029051022699398767340457774277293602336713384782422995920567, 31140679516732599222782290148323443486365865733540030686312121569892123344896⟩,
    ⟨7629664906803787280654970738154484629948264022480189594876308965326802, 717339908319358716359350364648745436070136558093748157749705729778361106432, 987685464552463584889674396521115805418782027277230948239136824619472520034, 31385508676933403820199794216801147470908634775602927239168⟩,
    ⟨11251282108508751411165473116134656568033596555852350300859137698268329279488, 25018855601060292877843161966506735349228094552373072855354318878558166, 41137615777008009150666172729003389196013372571812849628028627333, 37648021389730507420358247015735968359417009844684859652827387162273888272384⟩,
    ⟨220855883138435655130942338657488003228063181732175498598950221030854000623, 9651660906840295221730279182416877875806412674217434565166993065312256, 22214344587533296396969995185285464425611291029620545159289438650, 2012450884838686634882003864168943174322045947982031291483183298801504878592⟩,
    ⟨2564459891496048660218378619474232940541222017638122651648, 833952515581730381642266057024126278841794470264265564186883903487567739131, 11691227027782962133757617190262004282050002375846305730504793466235661611608, 11431017386872814332382292048654629498919938419168527671432745060794368⟩,
    ⟨273866794869769670059404453741298241361958983600625105576771879984082026450, 411376139334640735103353354677337679895506200592202798416789504, 26744018461660117664650461449623366503785355908153344, 70686931206145026377304199348230193727395082609980466331837091808574178959⟩,
    16859, 8834262284249964937982411423100317934555044056732756129195513547654037504, 26502705971675764943749466895693291220518074469047892802315532700806769754, 161762559635879725564403686429912003800629162067379296466388276740096⟩
private def bwd25Raw : RawMPS :=
  ⟨
    ⟨1989148672, 12348, 809268880, 0⟩,
    ⟨88130730324800295747259124687464071127, 3075228893184, 144942966805999713251025531982569144320, 1025859719325410609566993220632667⟩,
    ⟨3872928766030419550751246824440708632773905393750539246068480432824196792320, 40925199040734671208304528902096139644948107598438658688941819317928155, 2576063020446884352532455713961775936212599566138413546743545077856011841066, 44268239832234838904754498711722943273225397769083137897871038595923968⟩,
    ⟨20980183360526979735125762141043918822043592432711410541276463076, 556568795621511278702821126647607693077704467212337639399121082290425298944, 2666240456375596543882307709090214760284358757785510088653489157142803972562, 23037063802496884603862226178327446447154859269306639472073375744⟩,
    ⟨13164036458593577515835482990560460078816962140248995983047786496, 9081641605106549644728587773652395155864968907748738058527100886594079441881, 32479949591821039130729759829802794555539736584529641411026959556377720155207, 74867785881467764914311049046406351017000116069660703488083408341827584⟩,
    ⟨17689174126359875596934902930945211390468561655697668068037656547, 556562352194257829699896619484600588821122672103322070579733616301627342848, 1040672921154468402074987073622671106774811550239027984031970231528423358997, 29898601011300886732083980432388655856534468823525958704735271302201344⟩,
    ⟨7237005577347483131128407718932927706788878816876177405024913552535774560256, 72657056267972465102449334058507214243600221160209185430838162971640856, 53501509545378687592053038652462230555, 31930527042314161338389220966954167729665674551475753381512031805372590718976⟩,
    ⟨8411503360150999624335358616891164125567340418046317169414542448426977, 563624213683227903661681842653003133262453090176335807949057797460901036032, 782732094717233770293820230025824649728149327370915026782305805755426406954, 25680040133830986510326466977997210595943559331787587977216⟩,
    ⟨9678840604047584549409138473377499898673664147377870770583845714593030733824, 25485665551776285087635856112937534174717680694609190, 73115375361314233223977196271691963840302370362630006985126658611309422, 34080713032525476250487448784435482494571415982895542122651138572926951882752⟩,
    ⟨6012086618700960042807506199987634744808115449066219332271798914940903, 568924754858639754125828879148048052305702569559595543476503728958025695232, 1155538092485277071785636559531232247725853967580576428665169673300078952948, 13986788737230251364070830312958380090046144401217065079090970624⟩,
    ⟨19746054687879537292993093109709599565813937948813097963551195136, 9526858649646915317964073205935172701762372163693225612694869583942938083589, 36545464687876101473100927520779849047409479308415766590010478425647913922043, 31435342242522698560436215574731832764359851724253230460883047298301952⟩,
    ⟨51010641276961402051801792693590599232386817966370374495229738999, 146658011957406073957657284270327978431749348081223932039193494080741310464, 1621965605499055556530448243062401120535437339186224376560109327413007941850, 10595259040190201451431677515778434249498861156804863849901316823318528⟩,
    ⟨1659072278567524346036718913738605177022392253129447567063460951813580128256, 123813778856693069451874765756923946886148469153, 3882232320069692131165723994470991506450086422123391708107356271310285, 14242554189311841951059806602629748170535876406580492371766168091843556737024⟩,
    ⟨279166769905224813370519744690696927384905757556797279825480199353665879998, 411376139336900270691673291827171837764403256173524759238148096, 447238240397250238657787419893205242104246116899074080768, 219103351764611289997390159870117700681102755916768364712313190488505059253⟩,
    18615, 8834262284249964937982386576568949775271552987449342585902988111729983488, 22969011842118996284582871894207454188863106675332926386903062062805379026, 161761736883601064961382608943959585273099199775937724185719691280384⟩
private def bwd26Raw : RawMPS :=
  ⟨
    ⟨2037055488, 10372, 679770475, 0⟩,
    ⟨125679545479083029143884748139255594974, 1277554120542512443695896212930560, 111682872153889749158885774173701341184, 13024993566590614664527216966⟩,
    ⟨3702385253972713594848680660756478942844757553631223132016607232, 6134527382842551009569852640957034946186690218542942603319730950444010781107, 16656090788749195857683573725393578544951641805560711346147195447078499152413, 2856483692624343256808162774089246100292939074410629169152⟩,
    ⟨621943538935538190887835449011048205758336133989746301374928084368999088112, 20568806966527271784103310068307870852249063977723787077715230720, 20157432083472336412482147644588119794843607566561028680810168528, 3740490076947787661012317746267590995681166706819334464337643472749177339904⟩,
    ⟨19544661396026203223172100949068596011495076842700800, 10005679865799296472525316175557352184612831895769000963128040653193442507993, 33361606277160673828347047413384412038722994139198695435953410392944997527665, 73358014881318778820014324280961262609008904958583099679057936918773760⟩,
    ⟨1698476640030570858860903209249733240010538443483408640386218909401072, 473515013376239293622884317600302775697621153618315061070777986917534269440, 1429414026795890208119416447937657924686395746556445557423514629165264404738, 18170042912605204905984⟩,
    ⟨9021521112758430387905449355303127715556913772732126336644190582660582014976, 42704565805170096692290327721010006523502818691256343008561187134651678, 12752662173369242515894429256024858159999979226023301791989788746, 33093113004045646371146568240454206431020598769951149860711512153596046082048⟩,
    ⟨445245460341019272822703171602272993220664111635482518224617719675857436655, 4691030720084211332172938476552342756538460437666024721279747767664640, 786567470538866022531223330919530411231069995369247015183, 1099002221622835252275822530575972165309228889130443637713891690686481498112⟩,
    ⟨21033931564466354798787432112478902701984703172050944, 10177070528432003416311168123730311594633520243521004287235157994303318408755, 34801586634956291185375425760560483933438744454883393730088813091395635408817, 66186669067856783822695372089689067890593587205215728978840131572072448⟩,
    ⟨4367531106133125695015317873872522980135675046904835068090596783587314, 455846542712823157032497447419601214027513023246836166392985465105808556032, 1515978533292867534273379382018731417421529226296499483842962801535154061549, 10284403483257537769422856699273483983575569363047855043635052544⟩,
    ⟨8046221533015571777938248084131175032217920141592518966464544748126917885952, 15582849173613077272233296441505877627696225046992210577335927587355110, 2091857695021594922865247802474944027433995640689758597627, 35197378925937929852316720806344243791234258635649101854566400941648324919296⟩,
    ⟨9516918766164062439349362067330986050858098687348939599362875225571323, 75974423785470526172081792531945496226580365435411653695376000965207392256, 1072483771064108781634532021039847854478846041562171909742619489311918129212, 27178727547990588419248097430971783500356814620055085318144⟩,
    ⟨2421159993562631852462569517505283748087161751112968568832, 2825192419706783402884972771177566050276143324661139647755656314840153795062, 16891059314333250727544923089233600702464871092530782897909417469818116798667, 1264404602195519372652385336695314019135477447569986093056⟩,
    ⟨319803605356407641133482665747732863411658483518028194702185704569785122724, 411376139339123200075065490128593900326083805687505892889591808, 1128913451963442459181645807541723721958534708062170382336, 528302882178268570905177366470288661918652831333407392805031462311529810094⟩,
    20296, 7067415219882956747729377432181014880724047188471737728457704974281670656, 14134776518227074636666387313518437016730054300737720188019277346922062554, 161761325507461734659872070200643093642413280166753563437949335371776⟩
private def bwd27Raw : RawMPS :=
  ⟨
    ⟨2076639232, 8348, 547126215, 0⟩,
    ⟨141936626942988742611807066177910374370, 803215111569704088243717117378560, 82486916507504472743303176826622574592, 13501307591982421141538996741⟩,
    ⟨2404099787665799831931787616976896, 5710473923400370392454481888494275294051855020100917988704098071410410074695, 26379090113917588781518574517636826540185695886106470855719810661084917953945, 2620957576820679893241804843524340848935490146653974167552⟩,
    ⟨766826777603845737749000728119567519485218983382104533610294731381602811895, 19746054687865180954225218146667210076921754123944542684904816640, 15632294977163952205475246142763763175999457240299822030377648154, 5085072825220138347336013009101989946456910264405421368681777564447915638784⟩,
    ⟨10275982528751083261371774963864856647608341325696635502620240583770529464320, 9678627024149169640808133379038967630155281672092592350136926105253264, 16455047545728850140440637953355645721984004409932276492441515045, 33736251239853298373105003562801222737707413861553043735163576915244852707328⟩,
    ⟨448780987743658398555563552409049335514542757435011747452134137568708231159, 7191904868643277566810332250835523511861483068593274880, 1166344556467286706148438217187153403949442612907212800065, 2401189240563491535743613152171424266074565491805107786446660528971392679936⟩,
    ⟨9687622456179881279748405274711838355519235774788719072300175272688462725120, 23050761393808165639565991375099567836156312196498599148594328900744666, 13164038508859936386845946486555711489591730778053650756126602242, 32831617670382338788371535199652286942721548163844978403883362181996982829056⟩,
    ⟨394006895460800622652296498568784034380518136155315791555086618012751790071, 1294077440023259068706721028015250784278273529939353346587368133492736, 1133297328436956512548540765753099268881741815425374617671, 1899391895150064652181372783753129190751781043660054519074908043230114480128⟩,
    ⟨9643469073125221990542966965867673069227982815471338759814201000895990726656, 7816146647292079997993744844529591943610263497718157188047845109, 58017822094132019740849094749449932102145282878589083618735873764717437, 33700840913582902702471819636323912269992586075779042620920854063726391721984⟩,
    ⟨397540589575136474194464744919866842232257890068527268556939428794237747192, 3019536241032395493284274781830218691294079472240217304870000598777856, 5347889811293919642311228634098827601695453697751828927494029365, 2031902540278929169581960245977460287093012815786793592388558721917577592832⟩,
    ⟨6860680308988439921284163992888115063218453440336383541112348961193896509440, 11107155855990549480717228075094512034017070223713322122048713345, 5715549008299742587566528744332238614832961485818441702593713570936193, 33649602348704329556913901357639980867619170860903251256844362031165601742848⟩,
    ⟨10610302690430471496309561123617271858246914603058828227807404739012886525, 57181283758658909143139924675149988817769812457632430459759951872, 303900067617188816272220902330116116680847830364768088495209742557499817984, 37435247510362643626739296785526945030721903211217800337979080754⟩,
    ⟨9050277380584828797291397082127644518618255920217319036060631040, 4968378502387803489523459606201317364563414535284613795482176579870201487862, 20179166797221127544324391476074737462698902755768699483379552680991208995663, 66231559715069217758481141813853784310671625430577476822957555712⟩,
    ⟨2938634186719419737618704644489341299644422022041794436568242667880324, 337467789372671407056258166792877966600010687395615875947188229357082509312, 929361556073430157360850322872424151833502948992780726886245104691884982272, 14100052106921810859058802427134721234708319597025334956752413772482921⟩,
    26961180795568726480169935431960211660095653973246659428685245863307, 7067388259113537318333194387900300555073140464569314573318146970674135040, 5300675994891241021088383945480629057077882701690254984099270214825696634, 340282366920938463463374607436063178752⟩
private def bwd28Raw : RawMPS :=
  ⟨
    ⟨2107572224, 6286, 411991455, 0⟩,
    ⟨148821612576911473386948567095266148324, 504921079703591090924392691007488, 65077233638694724138105514872419516416, 15298978090913059450898088612⟩,
    ⟨2383343162402294479680809803448320, 4084971226850976748470251547947361092348583232363391293717257530082950130335, 29098292172328961969177547560743389367957703512190626775424596946113848703130, 2488013392809210828307318382807373190325477934266968702976⟩,
    ⟨954114507586514511480610469288741169082104934463226394699574163855697281018, 19334678581960705084871201521306513676754882902855094728976302080, 7404772555966498645583717291723933253977471328170780575147360256, 6624016029803711440586615557109551942009590764534701624962407509896632205413⟩,
    ⟨10457968153862510187196017589636926918157132262816256174245863836919387127808, 4936513671963618143881789574786719415171143762058084304520490502, 16866423705844150026064074348520860449861784186961882688042727262, 33981848993925600569509756126148919719020669936171264708603754614071679254528⟩,
    ⟨560096046334921754120981355273018647571284538049921508050106858049360658426, 117243374226603983979834599908447368207267062547711262720, 1731935212607480155836040913359630879069588431387400077312, 4228125416307549414860083489481122730249766355313319873804315687807240962117⟩,
    ⟨9675254526726432589092100178793679008607468766707468092144892685878860447744, 9813425934732644179178445347621631382858288824325527834604994484514387, 12752662505060548173574078380540104912857017592946206510349186880, 31324496450127710276470987564843311776958972915069557059754099097566068080640⟩,
    ⟨464682853965772485738241080405924162556585576267994837470929531638577135610, 136111557667266980317897760339473209894761240368601104384, 1701857070460406764083688038049804520674922973257151807488, 3459531009800471945463230428452036746582518006778194978819245628117493350467⟩,
    ⟨8641658133252997920058798468251728960583136303847949579640692551670889185280, 6170642093989021329398471979988974930204854610551892920324075380, 49067118566509733871600812038475481722084671081190362227201593354843854, 30889787233520493234104793353564086260304488361865107806662506546719612731392⟩,
    ⟨25916696777814600022719928690138698602304025226187650545283334139, 392242151256641359044401597152537910525805820889535955792198333586137415680, 2759815115185070452926064469684500986588947847786632692480359950260467924992, 33726893280618004606157027335157996360990157485222133525613581333692491⟩,
    ⟨5926016432372010725781032303124710126752010225778180947377458806238864146432, 29236276955276169800932268374776081301695900379, 1094468691547453157427705578563417176202, 31479920030456523003981673172050741407375861617291933812587716612215141302272⟩,
    ⟨102485891739813115073764521822992555297964869856062625065702051956847706110, 49776513259237637644379086637312533472953883968153478151601651712, 21422586258558532381210174336094889284735425593730236678144, 689076097761829073655543998132196725771998878816305857534767710023691862145⟩,
    ⟨10154070081281374748392314616179135456765885830177147522280501874531014803456, 4798877911525526515275418293135503540716449153275198416532883021765027, 11997224809267583582700140018847625894119675935016815417809564291333458, 26382560371270834809337798931465680430748982349593938471111579071900240838656⟩,
    ⟨1455837120026210607563277718528008652144887552596270389526957358808928, 128979835728822056059580717554233053356818159076612501259967592194535063552, 545955743016520759015130512039032294058378965160232645969338978200927862784, 8869822453492560519572379854138283322789559351606062844902182066588120⟩,
    26960769419429396178659396689664567130172549754452622503223079492473, 7067388259113537318333194387788796829080486952711148702109110968005361664, 5300649034533197731022503873597106281150915342548879129739106387602593724, 340282366920938463463374607436063178752⟩
private def bwd29Raw : RawMPS :=
  ⟨
    ⟨2129788928, 4194, 274890482, 0⟩,
    ⟨153068911406312864390367375111733215204, 293302657628027938700184218763264, 54863943647802423118422773305770508288, 18523181351780518045247603503⟩,
    ⟨3291009114642412143139304198840881667709078059305657164964298752, 2282788164370632945156304868350744885699486390977612062543498511374677451460, 29541786584089521184842744707096614242188271367738484068718406294511251061531, 27562203769219119086595436372739744968243320984650693563610300416⟩,
    ⟨16742151151492814349829409038579640337179444063384776169931776577339388, 1000035438664565530544153169711092370009702187154601958291585869416471986176, 6945475811651644946239252328725523233689168816528811635424894756638269898752, 121589359468857648402561673002833065273965849043922613099929363133104319⟩,
    ⟨4113761617054882036229626469678415126810423248880507187092717568, 11291925009947934347645453055335062494930894911278874923631006281180888704577, 35100278256540504789278887441149154059428099964752293319574307181638654917145, 16866421712542361932935862511210502192574830538442409325153484800⟩,
    ⟨803923987748312179625773207745391740588331315339058337988962414418283233276, 207372125329498679707635517093619296294763638994153504768, 2373959284072099360320326729686024496342644384552028471296, 6804209977742770539411358815890819361692138362814109849476204361295503425698⟩,
    ⟨9774197962354022111322238866416589708561496796929162512180036991306667851776, 2102880365175282537300656929414806316784860119622095758817387547207314, 11518534192237977343806203349232993136906996073084003023277685248, 29061168568380253341200919031766450814265474372849747612679517128474675380224⟩,
    ⟨696142973764678137259848426020949418512826703487600979195810616243349520380, 236680680174585615482333064952662500747239453981589635072, 2464373698823837327430616285482595715283992907987885752320, 6010876611936985847773414710697291223023974459582346116651404742638066401442⟩,
    ⟨7759997808335784074260360735333975873531835760135504726826785587321519538176, 4936513788249388727369096224000719540739847464399133935652579256, 39577214871416003423094789616534026585407428993937816374272279019616674, 27405564821777519336166530383952716931589491724671520034029640964080171745280⟩,
    ⟨29619082031786575559241757249830812059854879913027936151187718140, 431112382282565807133908498718491929058389486071063650168874794869051097088, 3530160435435439415702446960137553615571088574826904867833818555391909298176, 36746407307332599165835155096598428834532976146585517352111126237282468⟩,
    ⟨5146835528805352998236228058561612309030503797731899349210135143287270604800, 21208008683805180726511728644264159285669274367, 1095231983350159090270408579085197671186, 28675941772707460856580952916536673273797903216421293030988537722857792208896⟩,
    ⟨111311365081038212763750094102938331919926875232059835137740978380117344254, 7791462433411724056537663773513272783473171879320651113342391740792832, 15448049440298665893504973646666092155826034207554883347861957049843712, 1540690640506497190084516403340871329082760647358179126392590301235172409531⟩,
    ⟨22156262192320939501226847584946927406362758468777645766044057063389805543424, 5418957507620065205478801114551547358647041536434214615094707489870080, 18791122730489622849040514707853670634406504061493978174481977968000713, 37492494714597315473757572965764730908954035295855450020705057684490396106752⟩,
    ⟨14135126997533747824671421219268683362301809225979100673611999155020791611, 1020847100762815390390402485163653070848, 217322188967741272622458161513742742032437920475399401030414274487631609856, 3585672906731035108946995718609710083877988068454211954497291867392503⟩,
    53919893334301471151276638410146556140652682633729097304597493473548, 5300541194335152988749898348525214898957390557147033225970301700568907776, 7067469139364914909870221351493606985793043599694044613032043298848264618, 340282366920938463463374607436063178752⟩
private def bwd30Raw : RawMPS :=
  ⟨
    ⟨2143158272, 2082, 136478654, 0⟩,
    ⟨156594480971929402874359179326199529444, 123041336384873877211658269491200, 48113810367324870669665215918546485248, 22858387496020679763280528298⟩,
    ⟨2468256835981809130223892350224476045302056597617253860827201536, 2153808625201224227591026449977979582056860474294352265886726601147737447101, 31582480709056714829973641736270406971173758414834107041215798850384728915226, 23037066264169818998243400073153827690971385450965432636759080960⟩,
    ⟨10379620193090799215769599151651000829936774562791676759843942582091772, 821583885121948713256237609814743028089009921435712144028344534293064712192, 4026644460652974950922861270812197766652215586805746196381877827853866762240, 92337817334992271119740116772328968186077417295606658393587029069725953⟩,
    ⟨2879633289766254003032763221402388981686388536717343170610069504, 10198244978373474417143084838353513060339332326465225600540417097913740566093, 39960876526781893448852519053879088821012832320441106416314370954537431170130, 16043669433881758911613069721268164881521890121779906540633849856⟩,
    ⟨689076690870782723625692244551658652108521263235176501551183117118783127549, 145016874441458064548821585575022329145220186982678790144, 9461653221388773669941329656812758620313855766531039623651524608, 5297082125337970893061677545527015350562127222362248871042554387638936207589⟩,
    ⟨10298951540593202257250331788742589024395233591691564124717231242800817700864, 2102879542423003876697635071404133089555069413932133049418518718586528, 11107157948793330344209761453415502470244377997596994640778394686, 31976473019171147606974588164079934489854733682901995449427822211249932861440⟩,
    ⟨639603598096828304739418275939249397359116521583567697517296586920662761469, 160437359443139450265942454610696932889143801372787867648, 5347891934879184166504521770859628268543827175021562917749260288, 5180459057644677326944304918333000777120317953234030804478060394401366999270⟩,
    ⟨6847826453456346699319198151872482537732149698640594406347837337763840, 7277643059826278814946910449706830720732941873266068971508410712640079273930, 31123044934736541858143916417340636309254455525428791583958169469351256882164, 2287347249359634327178962696760650321880687079094891839488⟩,
    ⟨425811625408657316714767099041012321016589139838469736959181667589310349309, 31264586798575899046730220753203771704122791330276241794725314560, 29602021440540045290490013872963394436661990510931437246482793476653056, 2623767891207007885193140277672177905166289211367231453476705068348661956836⟩,
    ⟨4719248510027178305884133102506697047471597182495249605718932139364411965440, 10514379200188749523889589562337358884975299999343828222184818567289589, 20840038773707444562968560056658782594549646331892495639264632601017623, 30622993326754589495905241970295898792667741675610184068669335103094338355200⟩,
    ⟨37103788360346070921249247524811496726508890069926039319173043485472882687, 5418975608170461532425519410329070713329979265925528880802084308385792, 1351658089715731053535107415181521035401834126814515606630418154210566602752, 11929908040578743805623526573540791161124838217673143991789617383⟩,
    ⟨19377019335178193310795742335498018598439098178746891813620275120702152310784, 6884161531512180993978453827106781447019856682216455145495, 398991753351697577692705268244687673404637448732586, 12270779528310979588393708604395512110542523646133633669441505148398368456704⟩,
    ⟨234378516949455427972137218560253015212123728564117864218, 42404383474574558211278729362943689123073047429723904138886151041846083584, 2156795733372051183573361206961570455584344363547423282521439836569600, 236757506680303500412913436596792082906377066959758536741302370303442160073⟩,
    53919893334301471151276928319834137039783488743015433506931262973498, 1766847064778384329583304808251105170342074915334841388305528727021813760, 5300568154281820139485468140547960620760522017310299745864410959066450767, 411376139330301510538742635926896844042725367452433157604835328⟩
private def bwd31Raw : RawMPS :=
  ⟨
    ⟨2147483689, 0, 32768, 2686976⟩,
    ⟨159803332154491230727610789546581000164, 221364869534188568576, 42786268183164343303346400781527351296, 27610672900341064491249697815⟩,
    ⟨1645504557321206108990302542556151397913200333648755570706022400, 2938284974530240135716014263304352943623405989355694586897331941114940232341, 31510001723236480385702857906245182019249748018125268511499116473865529425554, 16455048141583110063797240910456936479229039814293459566357118976⟩,
    ⟨715573061284610790200874007471384411885307561219926029551250355075690430461, 4987590133422879855729954285265218287684088505248422132669542834372608, 44456973445691406770976787121600505013901081239424141650473050884276224, 1487685228543399605509156619049654675808354751459338035939141738058965123379⟩,
    ⟨7282944436774846888212185932757975227946555270314903463670617888464066510848, 1645504798501249080909492024690057486525301040797512854449165874, 13575412597899949848157608424473162259562037588313608361957096966, 45738431838995636251974423715356484220744656664785768098785289826867389399040⟩,
    ⟨432879633772872271414951168386414322489263370011790304107527309959889321981, 54597598735586545326093731190094290088586173362194087936, 11518532917791891395596561044158133439870689027542773223257014272, 1586662067544909727608506748104542639789956972433828019898961162172953067798⟩,
    ⟨7786495014478339740632208447791604703336169191393532544352513295427487465472, 2857756814974803800043780814245094168705969069551875917124020046141064, 10695781378829794208129479931111893203354259296949217517024083448, 41273607338224552347787453367462523601574048266479986077100127108440245927936⟩,
    ⟨394008836584365428006307141773576927266491335353985899689003417804237537277, 48371658759120754799650805512296992433389120741902909440, 9461652214625583913825155401456272372232523389505370341081350144, 1646733223190628098625311388441167936606828405994354427716957090194555732248⟩,
    ⟨5931188266773164125383741523949748997936393652954856318897434560364544, 6418955386342338526212105271339344051910050975262281587459544940444695664564, 40980277510828976527528977696381811732515999351999366080793930027252130086338, 1826448226007252968083237714480298514491382636768290406400⟩,
    ⟨360437232573937077645231575153906612038346864820770102275346893561067503613, 27973577571678188590314300555582598136077846654077373679017132032, 15771568800290565216197913223158144586124025746434902771308265750921216, 855153979362199666722932000621334077405096214915648265743117351789530906900⟩,
    ⟨4832326722170938022248630228643366454980901679856307201050462104037253054464, 11107498026866063597709072934699174577000948532651073112581909428310725, 30114260427207264652081173463335285281055443123055652800844409561841301, 39971381146494141350333912224356840745270269706325025371093186644778032300032⟩,
    ⟨151948847570941052344163585071896960037135219567532168837862564709224054783, 2399453353926707104873578136385135457683990345181276234878632643788800, 676717092021108141484841505672307144470819977987045752413618246729521430528, 7404770507945427189697361321508077272422312946645274430965350664⟩,
    ⟨3567273956334475444932260018883723493669442189938356907924115753373085597957, 6277101735386680768262012165807963638973928193786434813952, 25347187991310701592201985945658912561595017897796370536714096055649482866665, 29413337192211750711541496848868781167195415776776597670105534612373504⟩,
    ⟨195202831102649940813976154035707810149914965109297413890, 24736020666577383518004933019248507134523595197802268548624882222252818432, 2749914560049365259056035538876002558738977138349379248134850640609280, 245591742004195422154691069776205707480246933550559371620141697984824150364⟩,
    26959946667150735575638586814015660438754777722495005111006838876925, 1766847064778384329583304808251105170342074915333632462485914097847107584, 3533694129556768659166595001485837031654967794092154997374537829852398771, 41099345796225027014656⟩
private def bwd32Raw : RawMPS :=
  ⟨
    ⟨2142767223, 0, 32696, 142016512⟩,
    ⟨162695532286572582370427423888285728740, 11483586563444806340407459840, 37796147207818846448691370934019293184, 13855260921736675132533⟩,
    ⟨3175039272978124373160733358671582118681625291154885805639534946469107597312, 2056019748558328370207363305205835762259, 2709934628094456558064117628392550483458601007630223245187, 28002788758664284841602073966087564749995450783301424265445452512529001480192⟩,
    ⟨3477833120062471899491251853076134577037612897863738570772600491835389, 650199719881228551777006141028883711889586174505045417220630871416886001664, 735008378947807887383765541400659435872285145789743497402882240344984911872, 23320367853874538522127165173152936574802458978710313357121378596421979⟩,
    ⟨5908336584618917198126548675225168724556482304433501822711379250015736758272, 970558902769826591597614190559934752942744317704785133821055043898875, 36881216502313279836962888310216982294492038988316308120394775454646067, 47971664655797912933748428419469763501864415049946030724434904385405954555904⟩,
    ⟨22625687663166583080277548025547693283485895160388805850061897725, 335702128545546377294857826789892449820972576935059512515605893413959892992, 503564596883164541650881578661275123907605340038523388225605310692338958336, 4853713684527739306301⟩,
    ⟨1234128417992621810758582538121982117016980114921567680080642048, 5934840126348939644823938289564034289554823762324902176030776958685900967506, 46065236672902036240895733611493929992235484446811571907376410197456715415339, 38606651443507840978955203165811354630377661005714585746897562178158592⟩,
    ⟨20157430827184774016487575622387001774345110217648667243376246781, 305665593644580507928685672650619105855833119230933231278227605754772193280, 519465869986040575352758938708181492059367720072591795849593197877258092544, 4927323331587286303039⟩,
    ⟨5655677454356842367414128466829843505927385361636663580784122300846824751104, 2911674240052303770535649720134225708155315431651453628606634824568704, 1542170050336602018474486902045370158361346360905802153736, 45710120821569846922609750536371779385381964296459563755535393698171032961024⟩,
    ⟨458319093341627061160512788234140315388992604454154761677547471732734, 295063459838970366146257228862853114098260845921805063192441864833082589184, 302130848077103720358755139349204756849852117795092818138036962307436707840, 8061030224120690614000511641586657670344517576025604857498268225700153⟩,
    ⟨4864138839157345552036925624418495290978875639726006207059402258847775129600, 822752278660603021077486299954533162273909102004006534724455033, 8638898925936331721603497896006988252016253571290496620912410506, 45203044988191465222459307198167624354907562200204500801238805293867403837440⟩,
    ⟨539211686003332035240173023952914692301920570846062628066357514633215, 169617318218724895762214296886238710615647493198598386042540747687299317760, 4936514105862965460764020621367470459913903589148198249999368192, 342774908793993350972371349282488188696205666664775593880285056976628678942⟩,
    ⟨10837903496708330115530452974955894953226939296798654170927132478278206, 2441782643523727149761218881413394156114431087390961325477785489633315913728, 38840599025023222717229628958832291357281931506665843719200501179362851192703, 25908537954839492266708012914061430267011976199859047100956362650943488⟩,
    ⟨8834235323891921802028621318157814813812673179208896081788644066288762615, 215679573337205118357340112529547582370645007811336350519744216039424, 2992554080053721017208038674659186514265873805703111077952764768157696, 231456965485968347557675761177378134690490523629789394921930552177453500615⟩,
    26959946667150735575638542212525263377350038320477461172910144253773, 7307508186654514591018455595652725078638205075456, 1766847064778384329583297500742918515827483897193566448680253674240359900, 37649804654441328607232⟩
private def bwd33Raw : RawMPS :=
  ⟨
    ⟨2129006783, 0, 32486, 280952832⟩,
    ⟨165167108295214755510085903044007985124, 9245864852893916939107172352, 32582715368846020146529109097945497600, 11346082078196782597314⟩,
    ⟨2922378740797177345934450360140895698544000837038439596546906061071228207104, 23374684278828629276041641505819056029760905199495414271, 2843741024996489876853274157558651251969939581351234338793, 22552057341034710566359830486240133422087992421301449917671823691522661941248⟩,
    ⟨2857754346718026627751086713888756596238059652614096570703830806134781, 598961154992782378875162751113819820713517555126303024826132507585996128256, 600728002024650672058327860012719691866122822135271652792183620090504151040, 15448058079176634953315353930116289756814233483449751402473719608574330⟩,
    ⟨13696678911898696603764964125598108877146617254626918400, 5208666926323568411693118169021592163287106233011504435589979377159364412847, 47296756980603129886884072409950328116102179589267133100387192871730466160599, 3912715206656⟩,
    ⟨997518026684628746461181455468386654684932175676128236790213212536830, 270327600926725095720796673611921384485273092033527574297376103037468147712, 282695530364541492733334080422256063575270452714116009426379261424628137984, 6793910673883738229842237486274855989953021225307867894256250862895451⟩,
    ⟨13536552335510669345802326348152632293604786176, 5100888284814418326317286133092683927898325808262739578972601712478200530440, 46415101562395386710350518167787437388363762138708107669572055559425539145685, 3543348019200⟩,
    ⟨889678240016016992309267776072999209788985314245465838335150806499325, 247358589083371971018222822649558801024432127338346627719904423222139944960, 275628142105427955415000324818106140281569413894823150821068211131714109440, 6470390902501762104589446314600016534706294112440420421802766063501662⟩,
    ⟨512238986675862156266760158220373086449788187276681743525149853745152, 5107954864274720473054773270155491260720483945651393432551203077695947671350, 45973379740141095156965626578120555013760258510518877727567639710294302425030, 3582002724864⟩,
    ⟨727918560013130394116101653341523876335807585803118615425269112930302, 238524353759480049370306390682906427019818483765008347356239465856056164352, 185518941801730354606252394888530161200997629844670750769834180619064573952, 5041513729142778291253065819106030301591384801096367862879078239961430⟩,
    ⟨4648580154220995937171032395400343154379805384266872038968589669293019561984, 411376139331641707540176098737674373204421097775815579075084825, 4936513671963618126643313509260296500086538082866093569788772340, 45681850244046780524273451905656800445274283977951244588381878914144528236544⟩,
    ⟨9050275065266633235888765542549860774141519445014086704936550398, 167850632913626514309363233675439652564854825771299683874132304507123531776, 3291009466069312635633563325255387468952771566319337732634050560, 164317801502363100652660600302345492553711023828587035751812484848655532327⟩,
    ⟨12940780159498488942736845996081007837825726993547514574513616089125750, 4042546084212943352363686417086478330090893963377152646178046865909313699840, 41036789926542754438901667752255783673945891032713781494971875794843684863593, 19653823746042213596771947695646600405388500862688441357248139116150784⟩,
    ⟨65373341396800220313542181420435108871188732344469364755694846312055865083, 215679573337205118357338350770676898451415619981624791988871872249856, 2722954613382214619261368523788993312419631970693923533486577382588416, 229690118421189963253281638775639588913716648878215523017764102738471553065⟩,
    178405961588245618957601835176255472927929125, 5846006549323611672814765927233163600465573707776, 1766847064778384329583297500742918515827483897151254044993741653125641933, 33001225147866505084928⟩
private def bwd34Raw : RawMPS :=
  ⟨
    ⟨2106202362, 0, 32138, 419037184⟩,
    ⟨167129797062338057953520793776903978980, 7079469765696631484417310720, 26912355700776171602880321362734350336, 8597108228072610727165⟩,
    ⟨2424127410210579623431083955579803885652141438449168009606452501215929173598, 106901975713060094604206298361078134858492631699756679168, 2932052213202499548556872151067855220960446083617488142277, 16364555145785395610094239274682549400842374141859093383954863810226198413312⟩,
    ⟨2237675573373564402778999073249993136297611070879285581229571540025341, 551256284234304350771816465244013009853300317683352250697094165252081188864, 664334496356672507923323332810550475975002343396089140282822385169143431168, 11377102430051577190367171244817632539858202934814906569426999619420561⟩,
    ⟨11908597936017925221126389085169211617682784937, 4540799463755899148277329442820791499822861863568848130616259879100974366720, 43505100780150995482724820066160860065339035587285664634374140713477267816432, 313594652173689946112⟩,
    ⟨781838453347424394351615700814423192944506196330289835729516412698622, 217322188977614299882673232218760696032197787843850070805080677294779924480, 245591742004195421812081705290920811410230272237147626273947539938958376960, 4259673630290809218783622069371076329005800628308403804858104584077681⟩,
    ⟨10860462911686989894374585774930521200392929870, 4441855408049536281373573039008113764964342158843968276443201015778394505216, 43215338562485542422508890088287954092246186114757223969237192620867602907124, 258254419707741143040⟩,
    ⟨700958613345965578737680513745304504499289648798790659646814020141054, 199653718329007704308179608883703269025069193057112304810078543293819387904, 227923271356411578516248439444755000042786501721579769414045658297351012352, 3963114216952125553932262358594946550315913624944058047719211200282996⟩,
    ⟨4494858932796209734629536942080861954351691090885560918502850434324749549858, 1159278118063616844007897528253596603754337579079425479339221033418752, 20435642453333160277729447276278735134130784947039212172867841871085560, 42683491390916208635957983195298556447029912453359538982336082840897064075264⟩,
    ⟨192586330069894167047506205540139591544847470609575158306929714379905662974, 647038720011615355466613804167976331822440771562226490314090816208896, 3531755070277430467802314821651778978835874531509671457841898204430336, 174917859413060048902105344675501858211919444584093646640354717758812062059⟩,
    ⟨2264635520040653742752037630089098428144355038538187088631734302279250, 4139722672775754484408967240249506943347330755319431854532484792421669928960, 42503272990311693067309190361692522167444810152501921531265692761073742020560, 4367511360078403646736056444097520451497405985516039109201244489646080⟩,
    ⟨160783163774672975443999456571081627389805844851868156683981311330201141246, 6582018301791266439613952263901872173822305037687266866251366400, 318857848088263894372591991165075589903025031580051570688, 14136340197190650070425978245623610469388283376317557442515059804332884259⟩,
    ⟨17928371938426281850242648608520043945437777651886982090170820037909647, 3030142716094929131512456949160786019500773979254464345262769638979225518080, 35543662402146757558227195822446206113454633308995754064340950842640984734891, 13560868394495974453732641884952959546247658442844903703128712328314880⟩,
    ⟨183752094736951970365451941398226806810499500762589304071942936272367025934, 215679573337205118357337258034162170450880538669752391107166083284992, 2156795733372051183573361206961581665342706395491693434197241237602304, 330400401113557870048053468472319548733436505316290463878906793264784738216⟩,
    133804471191184214218200592395568472037226115, 4384504911992708754611075049887782507663767633920, 220024499169862509796536199, 27467201925753619939328⟩
private def bwd35Raw : RawMPS :=
  ⟨
    ⟨2074419485, 0, 31653, 555548672⟩,
    ⟨116940767871054171582521843023844, 168547148330001915681895743678924718080, 328677412011480701913645778468864, 20795148918431990462989021017293325604⟩,
    ⟨1855189418017303546177782665254597292741718833515585618034342258551967715005, 13075574956320338978254935207007792640335572015115595657718378381967360, 14073093394381051970692076792335935417239626573628986951759163889319700, 10406729211544683704202955549361739082677781212826877693412745864737448263680⟩,
    ⟨15220917155221155891338412049907630756198884526953283823304802301, 491185047685297538412507859611882987500764163029044174994481037943620239360, 805690646085236371401616419304644100267482439493719312454733954600744779776, 1348320589014591275422⟩,
    ⟨3073434331431528636107734713328164170318139622051735026403091987303171, 3683876130062931327181181285590203074535259681625472626056218501489740480512, 36063115439191602551124687475531794715387633598784908324314121159850076438398, 24641392899282463350037207746287315068601273021212104631942924298354688⟩,
    ⟨5759265950624221148858136269725443812388829680980475964089663486, 169617830457711571548798206610453010661432416794093682862822091496303362048, 261496223342781727426003913083020346798093553891339189364378946144412106752, 1311384598145766261118⟩,
    ⟨2588155291422830433358739112051147503124474883959874411145009312369318, 3632637565184358181623265504610986517831456237229172241060969226875348975616, 36246867533928554521401350433147055588259328407602727168139797947613645406087, 24937952312621144907707198766466260320919089401668529373967052915081216⟩,
    ⟨5347889811293919638185589503133751781785055537395049416076984318, 153716152954812778276671431224614343441104900311243161267166828868094918656, 234993301691121249116733845041773665079056943414375646597578202125671858176, 1477366451262394466691⟩,
    ⟨2291595878084207397862215175611917948332993001839378203890610939169149, 3666207659415147483885347993436918588571051592457107737041579291611743911936, 35685010167329028304593861629146607123968590177455399390779528554205845421983, 21729718659230255647815776056561576685600818956906631628000664864292864⟩,
    ⟨5347889811293919638386296209951692659293650535949018634167287806, 150182458825256009621814997469833466794417801975444432240009605008509108224, 196122531466263458100825559323123130405119011249776406299869210245739839488, 684166589192009286006⟩,
    ⟨3349942520098856697601448365420977777291860075094814583886702763582737878719, 239554847372036009820767935418841845847144833318905708544, 2277481324096008348505984949207547382277704832015447129886, 35635548343817305892207653141320615451111537291421344576233723098912296730624⟩,
    ⟨141347765182270746366663870212827817280946556348138291977205251302806814717, 404403313768701652449504409817557378801592995149295364236694516334592, 267516727840433858110851259036153777964246103002117177344, 187287271664809560639009146296663691293487664584099643573528751438030700818⟩,
    ⟨5251087620572869991948617693113306291072733356401565790323832429930565739884, 6277101735386680764176074362983954367785881981937667538944, 20880598611550946007015409863780881455818734163187033855802073330352153197135, 16229894064269006236426746287824036589511607415614963157811957662416896⟩,
    ⟨473515013360607000386462779780701820974225507764635895775970262517456863021, 269599466671506397970054645383139922656839465804365162331576436719616, 1509757013360435828707424575736767009916231591349960625362127906930688, 833951814575397403945099371968872101309095602464112923602416510825197209450⟩,
    89202980794122809478800142824876640660060513, 4384504911992708754611067796332864819888719396864, 160787134008745680235931658, 21564243822166542450688⟩
private def bwd36Raw : RawMPS :=
  ⟨
    ⟨2033658142, 0, 31031, 689831936⟩,
    ⟨169461065778823332492597750886633734116, 3355978204381922704578576384, 14408630793983875934851618661004738560, 3173101189456431482172⟩,
    ⟨12590295504935504876081000816974945782695550012388842419840443877299985, 1332202686842901784505831180087516471925552624455214160010330176789380333568, 5392417241703628973888233596256115149205167977859563309745236739749947932120, 8869822864871618268942594979466433705301219764844082186947867432255488⟩,
    ⟨9050275065266633232543653771887736257067194602962522441645981693, 404608894472436694631384088535568031582796933167923384841531456431773974528, 952336256465530051084581377393937853538325516270655788953936219754270490624, 31770493168258017074215525548449⟩,
    ⟨3343033798103150450124823449656881096107744026092701119586276683289431, 2650270597167576494374955863410646499089718870948573212175914877538799714304, 25615748745157016010298650518455700183284148612178621590508113766085401017984, 22700275916495713989844702421189554051357797775073583046456309547401216⟩,
    ⟨3291009114642412084978960887863081869182054535613424533541978110, 118379049899565088771013832328819236149651611846923918646997853240951832576, 277396849406937749491454445894099726358839560072839493203940635524594663424, 93358494375494025604⟩,
    ⟨2938634598095904070978857834831066649683281841423832078349799741395704, 2639669514778906188397455920564012156257238801569357565068611516635166015488, 26091030605582401394956557516925512517423683409313156345370180551401529179792, 22808115703164333023350434789842855123408294073871691483654942017454080⟩,
    ⟨2879632975312110574395617101935712436356491429517400409998262270, 104244219461444679830577548965928820603520570256426051696193202047787466752, 245593467441193495791101579245155229497730873735419121679477633692012118016, 296254946262790177161⟩,
    ⟨2938634598095921982020491883313059781880411699175792153757228033708500, 2650270597167576494374955690953453294043174522913762951654509549955957391360, 25628116674610464700605733415350192671870270375546090421449744125826462416571, 21136599009801015768828365018072189819779287310592013491121796299489280⟩,
    ⟨2879632975312110574462519337505353279605876329085255287656447998, 109544787615726499972170205782675565059038410454085991075559651026680020992, 206722805056122373384457105110193123384369557377939151583036234710768418816, 111503725992653115707678592493926788987421050⟩,
    ⟨2399435253376685089666035694112651647342650333102307202454248814483232, 2378176149191705307619128555437305201815881334429303308638749119898516979712, 25746495427950616450687814232441338863289381257674158617584641235886335360477, 18494524236420252590046141018953999526583442498949066194472537803587584⟩,
    ⟨2468256835981809063834574056248632130468301033706481689617793021, 107778183190468119994322277028315119437531346789121315704194073071353135104, 287996071559288022055364727241495828606664120507988485223002342284655591424, 296559413338657037741337723475845900675587127040903113635287716069626⟩,
    ⟨19431784018435139113593097827056170796707280383875505273978099645681904659957, 59770201761075814077434218018303874191360928655118704147514839915298816, 6940175270449493646776567755532149475957635719057402868253787437214575130465, 41518318278788124614088714843188300783574859568025427328603172026777600⟩,
    ⟨657267108097558970617246634603292798923679279412807229116521166348421726033, 539198933343012795921108944353405761712201203943524195692288714145792, 2102875840037749904248558973144433563360107186314202219213678700396544, 3150288316499859259903999789833572451656369105244496073558891173457130620818⟩,
    66902235595592107109098866575118523523300287, 2923003274661805836407378127913303341716088029184, 107594397945701996548857942, 15808859671169141899264⟩
private def bwd37Raw : RawMPS :=
  ⟨
    ⟨1984246003, 0, 30277, 821231616⟩,
    ⟨169949095335050535445042125326961377252, 1832731634769498197402320896, 8016906388913802177072030198849404928, 281576889576673181657057799963980⟩,
    ⟨11161418331576504205293664552494875035847748297605357701231250979561295, 929361556073430157605184958735291913950669865963984598862983109589535293440, 1754479135324935639276227491370287725302067146504585626931097640239028534289, 1914156213370512822692268703726480208647967123232085370582999672356864⟩,
    ⟨4525137532633316616193774363050694748369144259148792965720211453, 256193228792065735066894570918748988624980775793922377665424731433616080896, 1030075100919756165693493083163102926949458000452094706919668107483668480000, 401413413573839527831032337427774464262668704⟩,
    ⟨3127354224766054809417685750423024851915730324438876501175845629533081, 1583094970041432359306649216604074144475889318152057065363188079706066911232, 14465176919340632506298461894142273234732497274262369348498288391784193096951, 18359724091708517907812004591329021659380192357641983284234705381294080⟩,
    ⟨1645504557321206042422578293627250688739229114415803736281612286, 72440837495700426130990924241321515867289080251481135421600041790702813184, 242059099312558672189637947529177533187094027262604919096626379675572699136, 267608942382571014847927764965577376965591427⟩,
    ⟨2803834864760265713390114367574489650674730992348454053637737998850873, 1583094970041432359306648990071320358185936996580907994339310180729438076928, 14945759320960353043945118714962235732536174444636196192585719519571169279245, 18332764145041388435611995786331853217423523845591984741158865068818432⟩,
    ⟨1234128417990904531861535252825725427463415166825307760798760958, 65373422276640221660964345963986181532421271038308405458793848981976186880, 192587327578870576651022606641247082345409530212647839341110566927610675200, 200706706786955218518241302315145767384252809⟩,
    ⟨3073433920055635367121499280092819160944749400813236933339428233878042, 1579561275911875590647482523681978606273738830711422035455971572144714809344, 14680732261243595394507623959777152232711692134985525371942177727718486998346, 17550925691694033386683606229453846751785806171151259140453334202187776⟩,
    ⟨1645504557321206042422578293616872591731485628834425375572393982, 67140296301365273142241031739092760319806628560843398214859817424161603584, 153716665193799454252806837520247449772457062799143810013317550935107698688, 379112668375215494685892301542198661038997879⟩,
    ⟨3396953280061279642320458011316666098717848141353034651510258559360873, 1388741792915810083052486815975716595195313930713771842984620930885870419968, 14977562568126363961877618395890473390612419918480009103517311805439688604688, 19168522491723083938546982757667839130426964909929738642715784884649984⟩,
    ⟨188720860798472469497892479227592923005519058833550270244452848140285, 97176588562811138149877233711240615138592388908667559706386218890624106496, 181985328552013587516043373511198130437362289882283836524789028175278309376, 283531808258589534309669682061081941535298376696037⟩,
    ⟨2138053441019472381599543897699867, 5129260690047819032789980258352829141772134214866884045578566425336436752384, 63606494332021835864998710027815502339318890198579542798140933758907347952, 2372475718087678194374671318676207902404266767467781694266847578619904⟩,
    ⟨33614537658780025611679269466239464694378328522610, 3533694129556768688188229306700509522411912094121297494889220560579461120, 35339313770874396102936826323748286860991107776746602113624668978917933056, 220686747236966340648756409740158735968047294777407⟩,
    22300745198530702369700353912554431655935386, 1461501637330902918203689668419561478172631367680, 66490920078804604608845934, 10772898539046416416768⟩
private def bwd38Raw : RawMPS :=
  ⟨
    ⟨1926379666, 0, 29394, 949092352⟩,
    ⟨170125606569893627248805095733429960675, 12518553799357438128293215731712, 1947111360696633322137631949390741504, 539781471209682932024814933640545⟩,
    ⟨8222784144857084467674955314056234747822145869805518814921924862224233, 773879014372932337045423865131085421005555358267226320257124890214691504128, 4691030720084211341007716275630998627434952702220929454896433873320385, 344535177631784946919385612515032127275175230814635697228401648734591254528⟩,
    ⟨1645504557321206042221871587889210027937823203196600175078506493, 121912501389601853049040228779978128602992383840872947018921433952673595392, 556558119482631087148965285935722168198090079726486023424567717429492580352, 87690722660719734467108182343749198937597543448991⟩,
    ⟨2102875840038298058482802450768968935345338854177220620872183261176766, 528287272368736914545429015217969717880466939312470331424543849305396477952, 5017845663970611496016573621428768404842857088141578147041201792175331900133, 10999658240200217804140217281324141009127863392289812548036648000684032⟩,
    ⟨411376139330301510605644700945235664908097165828762667071864830, 45938050644184659725648174781888719027248125813777229189561638723881926656, 70674260030388713399276370314627825182234196509688479744337141773320978432, 21922859071141522169424939955200629196257797079426⟩,
    ⟨1941116160035432436322350591846529602832927626483310690025584430752606, 544188895951742373511678265966177883899262178908379748892985306237766729728, 5242235241197466305873652177490365270062995201270446406858093188199544290049, 10757018720195886949040753216234908040252413047549198073144050708905984⟩,
    ⟨411376139330301510605644700950428357907444564778981156890640382, 42404356514627891066194235404988890503748049748750475585106893079954259968, 81275423298899020824576957554053521029227101682669523634155299698070323200, 20461335133065420700078019495571616002486986342793⟩,
    ⟨2426395200044125275336952604993911330814698997818611468538491396497989, 542422048886963989182095235920234596938668726285828517014654326725817663488, 5175095052735887701349486730696475545363967741014259322537149056960383974225, 10541339146858697251419797058545387135347936299841084090374920061517824⟩,
    ⟨411376139330301510605644700898514421332622914628161801774202878, 42404356514627891066577360751707000049240554709228930226393515087238725632, 58306276657046688803173662802324332399151084111678531306245629335278125056, 13153893848646501707267272940286195693122888925558⟩,
    ⟨3558712960064155800387752007481059703613093753879502962810063199217547, 422276448482033854770431108174830751025604095556224718002179873628923887616, 5784657290084430295055725404657443300934618710625986908701706361570047588793, 12886854506900856359337815068990031637650200960434441269562824266678272⟩,
    ⟨26960358043289970097639122369051530667126295735692886419616598884349, 53005411943351529895352964669225235873911106507440404177080057457039310848, 353369547755410201770715836266895449102398519751024005247637844553039740928, 92074982264515259529535304700043534529716144832739⟩,
    ⟨1008869673988457453514989648576685029545588917934334684651325111952670473682, 27795705836584588313381943901648110121434141347696865494927870407999488, 2075915893373178457360481625606498246693112340801814488385144733331467, 1054807697673518197039889210964599838540286561687235892480009838271297093632⟩,
    ⟨21922613763113648311510942295068280625160192491393, 25860862252111874484797246713563382923097579778130051072, 1397576028239702004943767771171412520344451548903992171310389726096072572928, 1051437920018874952171778289785466655210922801871603404714138889357703⟩,
    32494, 22300745198530702372116969619930751460966400, 39901358895845961614037083, 0⟩
private def bwd39Raw : RawMPS :=
  ⟨
    ⟨1860452335, 0, 28388, 1072627712⟩,
    ⟨170099645086261026626619056407176773601, 37474920869247031681746288508928, 37812782634538079212325109760, 3438072598793757396057037655739729293⟩,
    ⟨4124871840074047888584055047772284119098392074191980929261960060546896, 2376409302126926923830070484322900617806332588468963210365160447788862930944, 6200787733444647171813857202574931847242615847254917963202864833656557, 729707837753472729199652157715534644953045933127698697076125529876911685632⟩,
    ⟨170115230215905459077035762813943119869, 24735858906897380615123974723442039758058741448896144631711370178050654208, 53919893334302812084874896063240809747501197182331396728279880105984, 87690878765936124387067254818292868750690752659884⟩,
    ⟨912792656528869472259949214625882431310834388413440076728, 139581052917225697790317111022428905929571259127023287398679030781286809600, 379872118927352630860424187122395060644600917577543103093951089691162867788, 1536716960029178348039094302011768630540049644636865748826478901657600⟩,
    ⟨170110039503610174534693984055347871742, 17668470647783843296886565691774483748396202550646173710903389510053134336, 2681867196515305505299600716437038207783774292579319808, 27768798718229538459928744529139908254712968774028⟩,
    ⟨673998666679817478369652564987941147158242164586585723140102001535832, 424043295546812239100028460936819880834795944290136569454156958390043017216, 310965083400995642006675222141015180463405296621299920680754261461162817647, 107839786670142429854324366296594885363930901956539878944510695899136⟩,
    ⟨170110039899750987106015672044542722045, 15901623583005458967303268191031565232568718653766927975322939421236396032, 3352333995644131880820992947165928574022077496825282560, 26307297080898635524215635780771206626883823206802⟩,
    ⟨808798400015467904360778344052217934711338530999977046467773010094663, 390473201316022936837946094877025345891045718171727021641314633936384557056, 296830306882768567370008573218770563450648465034796904399587977991819393232, 1675113407137720640268236598569665288668970548601343770624⟩,
    ⟨170110045604178688133047978728165965822, 15901623583005458967399049162335683286216115342978329409135049116422766592, 2298743311298833290850205974896392473067960163063103488, 24845817744312931136555864321258945428794734805377⟩,
    ⟨1455837120026339232847696227896949311812278700199590377861204489547640, 371037883603460709212529281613247429782863659942707108077220286431601098752, 651966566903223817616253007749930995743241144955960760538190133692827989726, 2938634186721761869710004243251019878813971214573685420841185872379904⟩,
    ⟨170042532593142758005997041429761785854, 15901623583005458967494830133639801339863512032235670024091951770302676992, 86777560001530956607833316658200639073318677221680152576, 30691779692146145953642174142689210417549578076422⟩,
    ⟨132513529858378826663579934885835968060341710433673649416321349826154808602, 2992554080053721052175928165182328939021851689079169229751381393408000, 350479306674965422440514337654350401966761192015953498936600820739004, 388706354251244552508325450163442073482046457312636174771250084206798962688⟩,
    ⟨10230556062976650980258204740368344603345712676723, 13600897925184763617930454333861695725354079877498667008, 7375568080496933402040308370397331456, 1767197544085057288092266112632427085272781159889000248603817531028802423⟩,
    32699, 1209165627287587399729152, 21764261868157698520057902, 0⟩
private def bwd40Raw : RawMPS :=
  ⟨
    ⟨18179, 0, 27263, 0⟩,
    ⟨32733, 0, 0, 1510⟩,
    ⟨14072, 0, 29593, 0⟩,
    ⟨32765, 0, 0, 470⟩,
    ⟨13178, 0, 30001, 0⟩,
    ⟨32765, 0, 0, 432⟩,
    ⟨13084, 0, 30042, 0⟩,
    ⟨32765, 0, 0, 436⟩,
    ⟨12818, 0, 30157, 0⟩,
    ⟨32765, 0, 0, 425⟩,
    ⟨14115, 0, 29572, 0⟩,
    ⟨32766, 0, 0, 361⟩,
    ⟨19442, 0, 26377, 0⟩,
    ⟨32570, 0, 0, 3599⟩,
    32767, 0, 0, 0⟩

private def fwdRawSnap : Fin 41 → RawMPS
  | ⟨0, _⟩ => fwd0Raw
  | ⟨1, _⟩ => fwd1Raw
  | ⟨2, _⟩ => fwd2Raw
  | ⟨3, _⟩ => fwd3Raw
  | ⟨4, _⟩ => fwd4Raw
  | ⟨5, _⟩ => fwd5Raw
  | ⟨6, _⟩ => fwd6Raw
  | ⟨7, _⟩ => fwd7Raw
  | ⟨8, _⟩ => fwd8Raw
  | ⟨9, _⟩ => fwd9Raw
  | ⟨10, _⟩ => fwd10Raw
  | ⟨11, _⟩ => fwd11Raw
  | ⟨12, _⟩ => fwd12Raw
  | ⟨13, _⟩ => fwd13Raw
  | ⟨14, _⟩ => fwd14Raw
  | ⟨15, _⟩ => fwd15Raw
  | ⟨16, _⟩ => fwd16Raw
  | ⟨17, _⟩ => fwd17Raw
  | ⟨18, _⟩ => fwd18Raw
  | ⟨19, _⟩ => fwd19Raw
  | ⟨20, _⟩ => fwd20Raw
  | ⟨21, _⟩ => fwd21Raw
  | ⟨22, _⟩ => fwd22Raw
  | ⟨23, _⟩ => fwd23Raw
  | ⟨24, _⟩ => fwd24Raw
  | ⟨25, _⟩ => fwd25Raw
  | ⟨26, _⟩ => fwd26Raw
  | ⟨27, _⟩ => fwd27Raw
  | ⟨28, _⟩ => fwd28Raw
  | ⟨29, _⟩ => fwd29Raw
  | ⟨30, _⟩ => fwd30Raw
  | ⟨31, _⟩ => fwd31Raw
  | ⟨32, _⟩ => fwd32Raw
  | ⟨33, _⟩ => fwd33Raw
  | ⟨34, _⟩ => fwd34Raw
  | ⟨35, _⟩ => fwd35Raw
  | ⟨36, _⟩ => fwd36Raw
  | ⟨37, _⟩ => fwd37Raw
  | ⟨38, _⟩ => fwd38Raw
  | ⟨39, _⟩ => fwd39Raw
  | ⟨_, _⟩ => fwd40Raw

private def bwdRawSnap : Fin 41 → RawMPS
  | ⟨0, _⟩ => bwd0Raw
  | ⟨1, _⟩ => bwd1Raw
  | ⟨2, _⟩ => bwd2Raw
  | ⟨3, _⟩ => bwd3Raw
  | ⟨4, _⟩ => bwd4Raw
  | ⟨5, _⟩ => bwd5Raw
  | ⟨6, _⟩ => bwd6Raw
  | ⟨7, _⟩ => bwd7Raw
  | ⟨8, _⟩ => bwd8Raw
  | ⟨9, _⟩ => bwd9Raw
  | ⟨10, _⟩ => bwd10Raw
  | ⟨11, _⟩ => bwd11Raw
  | ⟨12, _⟩ => bwd12Raw
  | ⟨13, _⟩ => bwd13Raw
  | ⟨14, _⟩ => bwd14Raw
  | ⟨15, _⟩ => bwd15Raw
  | ⟨16, _⟩ => bwd16Raw
  | ⟨17, _⟩ => bwd17Raw
  | ⟨18, _⟩ => bwd18Raw
  | ⟨19, _⟩ => bwd19Raw
  | ⟨20, _⟩ => bwd20Raw
  | ⟨21, _⟩ => bwd21Raw
  | ⟨22, _⟩ => bwd22Raw
  | ⟨23, _⟩ => bwd23Raw
  | ⟨24, _⟩ => bwd24Raw
  | ⟨25, _⟩ => bwd25Raw
  | ⟨26, _⟩ => bwd26Raw
  | ⟨27, _⟩ => bwd27Raw
  | ⟨28, _⟩ => bwd28Raw
  | ⟨29, _⟩ => bwd29Raw
  | ⟨30, _⟩ => bwd30Raw
  | ⟨31, _⟩ => bwd31Raw
  | ⟨32, _⟩ => bwd32Raw
  | ⟨33, _⟩ => bwd33Raw
  | ⟨34, _⟩ => bwd34Raw
  | ⟨35, _⟩ => bwd35Raw
  | ⟨36, _⟩ => bwd36Raw
  | ⟨37, _⟩ => bwd37Raw
  | ⟨38, _⟩ => bwd38Raw
  | ⟨39, _⟩ => bwd39Raw
  | ⟨_, _⟩ => bwd40Raw

private def allFwdBoundedCheck : Bool :=
  rawMPSBoundCheck fwd0Raw && rawMPSBoundCheck fwd1Raw && rawMPSBoundCheck fwd2Raw && rawMPSBoundCheck fwd3Raw && rawMPSBoundCheck fwd4Raw && rawMPSBoundCheck fwd5Raw && rawMPSBoundCheck fwd6Raw && rawMPSBoundCheck fwd7Raw && rawMPSBoundCheck fwd8Raw && rawMPSBoundCheck fwd9Raw && rawMPSBoundCheck fwd10Raw && rawMPSBoundCheck fwd11Raw && rawMPSBoundCheck fwd12Raw && rawMPSBoundCheck fwd13Raw && rawMPSBoundCheck fwd14Raw && rawMPSBoundCheck fwd15Raw && rawMPSBoundCheck fwd16Raw && rawMPSBoundCheck fwd17Raw && rawMPSBoundCheck fwd18Raw && rawMPSBoundCheck fwd19Raw && rawMPSBoundCheck fwd20Raw && rawMPSBoundCheck fwd21Raw && rawMPSBoundCheck fwd22Raw && rawMPSBoundCheck fwd23Raw && rawMPSBoundCheck fwd24Raw && rawMPSBoundCheck fwd25Raw && rawMPSBoundCheck fwd26Raw && rawMPSBoundCheck fwd27Raw && rawMPSBoundCheck fwd28Raw && rawMPSBoundCheck fwd29Raw && rawMPSBoundCheck fwd30Raw && rawMPSBoundCheck fwd31Raw && rawMPSBoundCheck fwd32Raw && rawMPSBoundCheck fwd33Raw && rawMPSBoundCheck fwd34Raw && rawMPSBoundCheck fwd35Raw && rawMPSBoundCheck fwd36Raw && rawMPSBoundCheck fwd37Raw && rawMPSBoundCheck fwd38Raw && rawMPSBoundCheck fwd39Raw && rawMPSBoundCheck fwd40Raw
private def allBwdBoundedCheck : Bool :=
  rawMPSBoundCheck bwd0Raw && rawMPSBoundCheck bwd1Raw && rawMPSBoundCheck bwd2Raw && rawMPSBoundCheck bwd3Raw && rawMPSBoundCheck bwd4Raw && rawMPSBoundCheck bwd5Raw && rawMPSBoundCheck bwd6Raw && rawMPSBoundCheck bwd7Raw && rawMPSBoundCheck bwd8Raw && rawMPSBoundCheck bwd9Raw && rawMPSBoundCheck bwd10Raw && rawMPSBoundCheck bwd11Raw && rawMPSBoundCheck bwd12Raw && rawMPSBoundCheck bwd13Raw && rawMPSBoundCheck bwd14Raw && rawMPSBoundCheck bwd15Raw && rawMPSBoundCheck bwd16Raw && rawMPSBoundCheck bwd17Raw && rawMPSBoundCheck bwd18Raw && rawMPSBoundCheck bwd19Raw && rawMPSBoundCheck bwd20Raw && rawMPSBoundCheck bwd21Raw && rawMPSBoundCheck bwd22Raw && rawMPSBoundCheck bwd23Raw && rawMPSBoundCheck bwd24Raw && rawMPSBoundCheck bwd25Raw && rawMPSBoundCheck bwd26Raw && rawMPSBoundCheck bwd27Raw && rawMPSBoundCheck bwd28Raw && rawMPSBoundCheck bwd29Raw && rawMPSBoundCheck bwd30Raw && rawMPSBoundCheck bwd31Raw && rawMPSBoundCheck bwd32Raw && rawMPSBoundCheck bwd33Raw && rawMPSBoundCheck bwd34Raw && rawMPSBoundCheck bwd35Raw && rawMPSBoundCheck bwd36Raw && rawMPSBoundCheck bwd37Raw && rawMPSBoundCheck bwd38Raw && rawMPSBoundCheck bwd39Raw && rawMPSBoundCheck bwd40Raw

private theorem allFwdBoundedCheck_true : allFwdBoundedCheck = true := by decide +kernel
private theorem allBwdBoundedCheck_true : allBwdBoundedCheck = true := by decide +kernel

private theorem fwd_raw_bounded (i : Fin 41) : RawMPSBounded (fwdRawSnap i) := by
  have h := allFwdBoundedCheck_true
  unfold allFwdBoundedCheck at h
  simp only [Bool.and_eq_true] at h
  rcases h with ⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨h0, h1⟩, h2⟩, h3⟩, h4⟩, h5⟩, h6⟩, h7⟩, h8⟩, h9⟩, h10⟩, h11⟩, h12⟩, h13⟩, h14⟩, h15⟩, h16⟩, h17⟩, h18⟩, h19⟩, h20⟩, h21⟩, h22⟩, h23⟩, h24⟩, h25⟩, h26⟩, h27⟩, h28⟩, h29⟩, h30⟩, h31⟩, h32⟩, h33⟩, h34⟩, h35⟩, h36⟩, h37⟩, h38⟩, h39⟩, h40⟩
  rcases i with ⟨n, hn⟩
  match n, hn with
  | 0, _ => exact rawMPSBoundCheck_sound h0   | 1, _ => exact rawMPSBoundCheck_sound h1
  | 2, _ => exact rawMPSBoundCheck_sound h2   | 3, _ => exact rawMPSBoundCheck_sound h3
  | 4, _ => exact rawMPSBoundCheck_sound h4   | 5, _ => exact rawMPSBoundCheck_sound h5
  | 6, _ => exact rawMPSBoundCheck_sound h6   | 7, _ => exact rawMPSBoundCheck_sound h7
  | 8, _ => exact rawMPSBoundCheck_sound h8   | 9, _ => exact rawMPSBoundCheck_sound h9
  | 10, _ => exact rawMPSBoundCheck_sound h10 | 11, _ => exact rawMPSBoundCheck_sound h11
  | 12, _ => exact rawMPSBoundCheck_sound h12 | 13, _ => exact rawMPSBoundCheck_sound h13
  | 14, _ => exact rawMPSBoundCheck_sound h14 | 15, _ => exact rawMPSBoundCheck_sound h15
  | 16, _ => exact rawMPSBoundCheck_sound h16 | 17, _ => exact rawMPSBoundCheck_sound h17
  | 18, _ => exact rawMPSBoundCheck_sound h18 | 19, _ => exact rawMPSBoundCheck_sound h19
  | 20, _ => exact rawMPSBoundCheck_sound h20 | 21, _ => exact rawMPSBoundCheck_sound h21
  | 22, _ => exact rawMPSBoundCheck_sound h22 | 23, _ => exact rawMPSBoundCheck_sound h23
  | 24, _ => exact rawMPSBoundCheck_sound h24 | 25, _ => exact rawMPSBoundCheck_sound h25
  | 26, _ => exact rawMPSBoundCheck_sound h26 | 27, _ => exact rawMPSBoundCheck_sound h27
  | 28, _ => exact rawMPSBoundCheck_sound h28 | 29, _ => exact rawMPSBoundCheck_sound h29
  | 30, _ => exact rawMPSBoundCheck_sound h30 | 31, _ => exact rawMPSBoundCheck_sound h31
  | 32, _ => exact rawMPSBoundCheck_sound h32 | 33, _ => exact rawMPSBoundCheck_sound h33
  | 34, _ => exact rawMPSBoundCheck_sound h34 | 35, _ => exact rawMPSBoundCheck_sound h35
  | 36, _ => exact rawMPSBoundCheck_sound h36 | 37, _ => exact rawMPSBoundCheck_sound h37
  | 38, _ => exact rawMPSBoundCheck_sound h38 | 39, _ => exact rawMPSBoundCheck_sound h39
  | 40, _ => exact rawMPSBoundCheck_sound h40
  | _ + 41, hn => omega

private theorem bwd_raw_bounded (i : Fin 41) : RawMPSBounded (bwdRawSnap i) := by
  have h := allBwdBoundedCheck_true
  unfold allBwdBoundedCheck at h
  simp only [Bool.and_eq_true] at h
  rcases h with ⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨h0, h1⟩, h2⟩, h3⟩, h4⟩, h5⟩, h6⟩, h7⟩, h8⟩, h9⟩, h10⟩, h11⟩, h12⟩, h13⟩, h14⟩, h15⟩, h16⟩, h17⟩, h18⟩, h19⟩, h20⟩, h21⟩, h22⟩, h23⟩, h24⟩, h25⟩, h26⟩, h27⟩, h28⟩, h29⟩, h30⟩, h31⟩, h32⟩, h33⟩, h34⟩, h35⟩, h36⟩, h37⟩, h38⟩, h39⟩, h40⟩
  rcases i with ⟨n, hn⟩
  match n, hn with
  | 0, _ => exact rawMPSBoundCheck_sound h0   | 1, _ => exact rawMPSBoundCheck_sound h1
  | 2, _ => exact rawMPSBoundCheck_sound h2   | 3, _ => exact rawMPSBoundCheck_sound h3
  | 4, _ => exact rawMPSBoundCheck_sound h4   | 5, _ => exact rawMPSBoundCheck_sound h5
  | 6, _ => exact rawMPSBoundCheck_sound h6   | 7, _ => exact rawMPSBoundCheck_sound h7
  | 8, _ => exact rawMPSBoundCheck_sound h8   | 9, _ => exact rawMPSBoundCheck_sound h9
  | 10, _ => exact rawMPSBoundCheck_sound h10 | 11, _ => exact rawMPSBoundCheck_sound h11
  | 12, _ => exact rawMPSBoundCheck_sound h12 | 13, _ => exact rawMPSBoundCheck_sound h13
  | 14, _ => exact rawMPSBoundCheck_sound h14 | 15, _ => exact rawMPSBoundCheck_sound h15
  | 16, _ => exact rawMPSBoundCheck_sound h16 | 17, _ => exact rawMPSBoundCheck_sound h17
  | 18, _ => exact rawMPSBoundCheck_sound h18 | 19, _ => exact rawMPSBoundCheck_sound h19
  | 20, _ => exact rawMPSBoundCheck_sound h20 | 21, _ => exact rawMPSBoundCheck_sound h21
  | 22, _ => exact rawMPSBoundCheck_sound h22 | 23, _ => exact rawMPSBoundCheck_sound h23
  | 24, _ => exact rawMPSBoundCheck_sound h24 | 25, _ => exact rawMPSBoundCheck_sound h25
  | 26, _ => exact rawMPSBoundCheck_sound h26 | 27, _ => exact rawMPSBoundCheck_sound h27
  | 28, _ => exact rawMPSBoundCheck_sound h28 | 29, _ => exact rawMPSBoundCheck_sound h29
  | 30, _ => exact rawMPSBoundCheck_sound h30 | 31, _ => exact rawMPSBoundCheck_sound h31
  | 32, _ => exact rawMPSBoundCheck_sound h32 | 33, _ => exact rawMPSBoundCheck_sound h33
  | 34, _ => exact rawMPSBoundCheck_sound h34 | 35, _ => exact rawMPSBoundCheck_sound h35
  | 36, _ => exact rawMPSBoundCheck_sound h36 | 37, _ => exact rawMPSBoundCheck_sound h37
  | 38, _ => exact rawMPSBoundCheck_sound h38 | 39, _ => exact rawMPSBoundCheck_sound h39
  | 40, _ => exact rawMPSBoundCheck_sound h40
  | _ + 41, hn => omega

/-! ### Exact Integer Lagrange-5 Gram Matrices (`LCM = 1596672`) -/

private def m1Int (j k : Fin 6) : ℤ :=
  match j.val, k.val with
  | 0, 0 => 10946672 | 0, 1 => -16637500 | 0, 2 => 10175000 | 0, 3 => -6875000 | 0, 4 => 3025000 | 0, _ => -634172
  | 1, 0 => -16637500 | 1, 1 => 43340000 | 1, 2 => -43615000 | 1, 3 => 26785000 | 1, 4 => -12897500 | 1, _ => 3025000
  | 2, 0 => 10175000 | 2, 1 => -43615000 | 2, 2 => 69740000 | 2, 3 => -56210000 | 2, 4 => 26785000 | 2, _ => -6875000
  | 3, 0 => -6875000 | 3, 1 => 26785000 | 3, 2 => -56210000 | 3, 3 => 69740000 | 3, 4 => -43615000 | 3, _ => 10175000
  | 4, 0 => 3025000 | 4, 1 => -12897500 | 4, 2 => 26785000 | 4, 3 => -43615000 | 4, 4 => 43340000 | 4, _ => -16637500
  | _, 0 => -634172 | _, 1 => 3025000 | _, 2 => -6875000 | _, 3 => 10175000 | _, 4 => -16637500 | _, _ => 10946672

private def m2Int (j k : Fin 6) : ℤ :=
  match j.val, k.val with
  | 0, 0 => -798336 | 0, 1 => -1357675 | 0, 2 => 974050 | 0, 3 => -607200 | 0, 4 => 257950 | 0, _ => -65461
  | 1, 0 => 1357675 | 1, 1 => 0 | 1, 2 => -2117500 | 1, 3 => 1141250 | 1, 4 => -639375 | 1, _ => 257950
  | 2, 0 => -974050 | 2, 1 => 2117500 | 2, 2 => 0 | 2, 3 => -1677500 | 2, 4 => 1141250 | 2, _ => -607200
  | 3, 0 => 607200 | 3, 1 => -1141250 | 3, 2 => 1677500 | 3, 3 => 0 | 3, 4 => -2117500 | 3, _ => 974050
  | 4, 0 => -257950 | 4, 1 => 639375 | 4, 2 => -1141250 | 4, 3 => 2117500 | 4, 4 => 0 | 4, _ => -1357675
  | _, 0 => 65461 | _, 1 => -257950 | _, 2 => 607200 | _, 3 => -974050 | _, 4 => 1357675 | _, _ => 798336

private def m3Int (j k : Fin 6) : ℤ :=
  match j.val, k.val with
  | 0, 0 => 61024 | 0, 1 => 74325 | 0, 2 => -59550 | 0, 3 => 34250 | 0, 4 => -9150 | 0, _ => 4437
  | 1, 0 => 74325 | 1, 1 => 446500 | 1, 2 => -147750 | 1, 3 => 114750 | 1, 4 => -62875 | 1, _ => -9150
  | 2, 0 => -59550 | 2, 1 => -147750 | 2, 2 => 499000 | 2, 3 => -163500 | 2, 4 => 114750 | 2, _ => 34250
  | 3, 0 => 34250 | 3, 1 => 114750 | 3, 2 => -163500 | 3, 3 => 499000 | 3, 4 => -147750 | 3, _ => -59550
  | 4, 0 => -9150 | 4, 1 => -62875 | 4, 2 => 114750 | 4, 3 => -147750 | 4, 4 => 446500 | 4, _ => 74325
  | _, 0 => 4437 | _, 1 => -9150 | _, 2 => 34250 | _, 3 => -59550 | _, 4 => 74325 | _, _ => 61024

private theorem m1Int_eq_all : ∀ j k : Fin 6, (m1Int j k : ℚ) = 1596672 * PXPODE.lag5M1 j k := by
  decide +kernel

private theorem m2Int_eq_all : ∀ j k : Fin 6, (m2Int j k : ℚ) = 1596672 * PXPODE.lag5M2 j k := by
  decide +kernel

private theorem m3Int_eq_all : ∀ j k : Fin 6, (m3Int j k : ℚ) = 1596672 * PXPODE.lag5M3 j k := by
  decide +kernel

private theorem m1Int_eq (j k : Fin 6) : (m1Int j k : ℚ) = 1596672 * PXPODE.lag5M1 j k := m1Int_eq_all j k
private theorem m2Int_eq (j k : Fin 6) : (m2Int j k : ℚ) = 1596672 * PXPODE.lag5M2 j k := m2Int_eq_all j k
private theorem m3Int_eq (j k : Fin 6) : (m3Int j k : ℚ) = 1596672 * PXPODE.lag5M3 j k := m3Int_eq_all j k

private theorem m1Int_symm (j k : Fin 6) : m1Int k j = m1Int j k := by
  fin_cases j <;> fin_cases k <;> rfl

private theorem m2Int_skew (j k : Fin 6) (h : j ≠ k) : m2Int k j = -m2Int j k := by
  fin_cases j <;> fin_cases k <;> first | exact absurd rfl h | rfl

private theorem m3Int_symm (j k : Fin 6) : m3Int k j = m3Int j k := by
  fin_cases j <;> fin_cases k <;> rfl

/-! ### Pure-`Nat` Segment & Endpoint Checkers + Soundness -/

private def diagNat (j : Fin 6) (r : SMat × SMat × SMat) : SMat :=
  smAdd (smScaleSigned (1638400 * m1Int j j) r.1)
        (smScaleSigned (173889 * m3Int j j) r.2.2)

private def offNat (j k : Fin 6) (r : SMat × SMat × SMat) : SMat :=
  smScale 2
    (smAdd (smAdd (smScaleSigned (1638400 * m1Int j k) r.1)
                  (smScaleSigned (-(1067520 * m2Int j k)) r.2.1))
           (smScaleSigned (173889 * m3Int j k) r.2.2))

private def segResNat (s0 s1 s2 s3 s4 s5 : RawMPS) : SMat :=
  let p0 := packSnap s0; let p1 := packSnap s1; let p2 := packSnap s2
  let p3 := packSnap s3; let p4 := packSnap s4; let p5 := packSnap s5
  let acc := diagNat 0 (fastEvalPairNat p0 p0)
  let acc := smAdd acc (diagNat 1 (fastEvalPairNat p1 p1))
  let acc := smAdd acc (diagNat 2 (fastEvalPairNat p2 p2))
  let acc := smAdd acc (diagNat 3 (fastEvalPairNat p3 p3))
  let acc := smAdd acc (diagNat 4 (fastEvalPairNat p4 p4))
  let acc := smAdd acc (diagNat 5 (fastEvalPairNat p5 p5))
  let acc := smAdd acc (offNat 0 1 (fastEvalPairNat p0 p1))
  let acc := smAdd acc (offNat 0 2 (fastEvalPairNat p0 p2))
  let acc := smAdd acc (offNat 0 3 (fastEvalPairNat p0 p3))
  let acc := smAdd acc (offNat 0 4 (fastEvalPairNat p0 p4))
  let acc := smAdd acc (offNat 0 5 (fastEvalPairNat p0 p5))
  let acc := smAdd acc (offNat 1 2 (fastEvalPairNat p1 p2))
  let acc := smAdd acc (offNat 1 3 (fastEvalPairNat p1 p3))
  let acc := smAdd acc (offNat 1 4 (fastEvalPairNat p1 p4))
  let acc := smAdd acc (offNat 1 5 (fastEvalPairNat p1 p5))
  let acc := smAdd acc (offNat 2 3 (fastEvalPairNat p2 p3))
  let acc := smAdd acc (offNat 2 4 (fastEvalPairNat p2 p4))
  let acc := smAdd acc (offNat 2 5 (fastEvalPairNat p2 p5))
  let acc := smAdd acc (offNat 3 4 (fastEvalPairNat p3 p4))
  let acc := smAdd acc (offNat 3 5 (fastEvalPairNat p3 p5))
  smAdd acc (offNat 4 5 (fastEvalPairNat p4 p5))

private def scale58Nat : ℕ := Nat.shiftLeft 1 870
private def segDenomNat : ℕ := 1596672 * 1280 * 1280 * scale58Nat
private def scale58 : ℤ := (scale58Nat : ℤ)
private def segDenom : ℤ := (segDenomNat : ℤ)

private def segCheckNat (s0 s1 s2 s3 s4 s5 : RawMPS) (b : ℕ) : Bool :=
  let res := segResNat s0 s1 s2 s3 s4 s5
  Nat.ble (Nat.mul res.p 100000000)
          (Nat.add (Nat.mul res.n 100000000) (Nat.mul (Nat.mul b b) segDenomNat))

private def ovCheckNat : Bool :=
  let r := (fastEvalPairNat (packSnap bwd0Raw) (packSnap fwd40Raw)).1
  Nat.ble (Nat.add (Nat.mul r.p 10000) (Nat.mul 3326 scale58Nat)) (Nat.mul r.n 10000)

private def bwd0NormCheckNat : Bool :=
  let r := (fastEvalPairNat (packSnap bwd0Raw) (packSnap bwd0Raw)).1
  Nat.ble (Nat.mul r.p 100000000)
          (Nat.add (Nat.mul r.n 100000000) (Nat.mul (Nat.mul 10001 10001) scale58Nat))

private def bwd40NormCheckNat : Bool :=
  let r := (fastEvalPairNat (packSnap bwd40Raw) (packSnap bwd40Raw)).1
  Nat.ble r.p (Nat.add r.n scale58Nat)

private theorem scale58Nat_eq : scale58Nat = 32768 ^ 58 := by
  unfold scale58Nat
  rw [show Nat.shiftLeft 1 870 = 1 <<< 870 from rfl, Nat.shiftLeft_eq, one_mul,
      show (32768 : ℕ) = 2 ^ 15 by norm_num, ← pow_mul]

private theorem scale58_cast : (scale58 : ℝ) = ((32768 : ℝ) ^ 29) ^ 2 := by
  unfold scale58
  rw [scale58Nat_eq, Int.cast_natCast, Nat.cast_pow, Nat.cast_ofNat, ← pow_mul]

private theorem scale58_pos : (0 : ℝ) < (scale58 : ℝ) := by
  rw [scale58_cast]; positivity

private theorem segDenom_cast : (segDenom : ℝ) = 1596672 * 1280 * 1280 * (scale58 : ℝ) := by
  unfold segDenom segDenomNat scale58
  push_cast
  ring

private theorem segDenom_pos : (0 : ℝ) < (segDenom : ℝ) := by
  rw [segDenom_cast]
  have := scale58_pos
  positivity

private theorem smAdd_val (x y : SMat) :
    ((smAdd x y).p : ℤ) - ((smAdd x y).n : ℤ) = ((x.p : ℤ) - (x.n : ℤ)) + ((y.p : ℤ) - (y.n : ℤ)) := by
  unfold smAdd; dsimp only; change ((x.p + y.p : ℕ) : ℤ) - ((x.n + y.n : ℕ) : ℤ) = _; push_cast; ring

private theorem smScale_val (c : ℕ) (x : SMat) :
    ((smScale c x).p : ℤ) - ((smScale c x).n : ℤ) = (c : ℤ) * ((x.p : ℤ) - (x.n : ℤ)) := by
  unfold smScale; dsimp only; change ((c * x.p : ℕ) : ℤ) - ((c * x.n : ℕ) : ℤ) = _; push_cast; ring

private theorem smScaleSigned_val (c : ℤ) (x : SMat) :
    ((smScaleSigned c x).p : ℤ) - ((smScaleSigned c x).n : ℤ) = c * ((x.p : ℤ) - (x.n : ℤ)) := by
  cases c with
  | ofNat k =>
    unfold smScaleSigned; dsimp only
    change ((k * x.p : ℕ) : ℤ) - ((k * x.n : ℕ) : ℤ) = (k : ℤ) * ((x.p : ℤ) - (x.n : ℤ))
    push_cast; ring
  | negSucc k =>
    unfold smScaleSigned; dsimp only
    change (((k + 1) * x.n : ℕ) : ℤ) - (((k + 1) * x.p : ℕ) : ℤ) = _
    rw [Int.negSucc_eq]
    push_cast; ring

private def diagContrib (j : Fin 6) : ℤ × ℤ × ℤ → ℤ
  | (gpp, _, gaa) => 1638400 * m1Int j j * gpp + 173889 * m3Int j j * gaa

private def offContrib (j k : Fin 6) : ℤ × ℤ × ℤ → ℤ
  | (gpp, gpa, gaa) =>
    2 * (1638400 * m1Int j k * gpp - 1067520 * m2Int j k * gpa + 173889 * m3Int j k * gaa)

private theorem diagNat_val (j : Fin 6) (phi psi : RawMPS)
    (hphi : RawMPSBounded phi) (hpsi : RawMPSBounded psi) :
    ((diagNat j (fastEvalPairNat (packSnap phi) (packSnap psi))).p : ℤ) -
    ((diagNat j (fastEvalPairNat (packSnap phi) (packSnap psi))).n : ℤ) =
      diagContrib j (exactEvalPair phi.toSymMPS psi.toSymMPS) := by
  have h := fastEvalPairNat_eq phi psi hphi hpsi
  unfold diagNat diagContrib
  rw [smAdd_val, smScaleSigned_val, smScaleSigned_val, h.1, h.2.2]

private theorem offNat_val (j k : Fin 6) (phi psi : RawMPS)
    (hphi : RawMPSBounded phi) (hpsi : RawMPSBounded psi) :
    ((offNat j k (fastEvalPairNat (packSnap phi) (packSnap psi))).p : ℤ) -
    ((offNat j k (fastEvalPairNat (packSnap phi) (packSnap psi))).n : ℤ) =
      offContrib j k (exactEvalPair phi.toSymMPS psi.toSymMPS) := by
  have h := fastEvalPairNat_eq phi psi hphi hpsi
  unfold offNat offContrib
  rw [smScale_val, smAdd_val, smAdd_val, smScaleSigned_val, smScaleSigned_val, smScaleSigned_val, h.1, h.2.1, h.2.2]
  push_cast; ring

/-! ### Bridge from `SymMPS` to `EuclideanSpace ℝ (Fin 29 → Bool)` -/

private noncomputable def mpsVec (phi : SymMPS) : EuclideanSpace ℝ (Fin 29 → Bool) :=
  WithLp.toLp 2 (fun x => (evalSymMPSInt phi x : ℝ) / (32768 : ℝ) ^ 29)

private theorem inner_mpsVec (phi psi : SymMPS) :
    ⟪mpsVec phi, mpsVec psi⟫_ℝ = ((exactEvalPair phi psi).1 : ℝ) / (scale58 : ℝ) := by
  rw [exactEvalPair_Gpp, scale58_cast, Int.cast_sum]
  rw [EuclideanSpace.inner_eq_star_dotProduct]
  simp only [star_trivial, dotProduct, mpsVec, WithLp.ofLp_toLp, Finset.sum_div]
  refine Finset.sum_congr rfl fun x _ => ?_
  push_cast
  ring

private theorem norm_mpsVec_sq (phi : SymMPS) :
    ‖mpsVec phi‖ ^ 2 = ((exactEvalPair phi phi).1 : ℝ) / (scale58 : ℝ) := by
  rw [← real_inner_self_eq_norm_sq]
  exact inner_mpsVec phi phi

private theorem inner_mpsVec_matCLM (phi psi : SymMPS) :
    ⟪mpsVec phi, PXPODE.matCLM (openRealA 29) (mpsVec psi)⟫_ℝ =
      ((exactEvalPair phi psi).2.1 : ℝ) / (scale58 : ℝ) := by
  rw [exactEvalPair_GpA, scale58_cast, Int.cast_sum]
  rw [EuclideanSpace.inner_eq_star_dotProduct]
  simp only [star_trivial, dotProduct, PXPODE.matCLM_apply, Matrix.mulVec, openRealA,
    mpsVec, WithLp.ofLp_toLp, Finset.sum_div]
  refine Finset.sum_congr rfl fun x _ => ?_
  rw [Int.cast_sum, Finset.sum_mul, Finset.sum_div]
  refine Finset.sum_congr rfl fun y _ => ?_
  push_cast
  ring

private theorem inner_matCLM_mpsVec (phi psi : SymMPS) :
    ⟪PXPODE.matCLM (openRealA 29) (mpsVec phi), PXPODE.matCLM (openRealA 29) (mpsVec psi)⟫_ℝ =
      ((exactEvalPair phi psi).2.2 : ℝ) / (scale58 : ℝ) := by
  rw [exactEvalPair_GAA, scale58_cast, Int.cast_sum]
  rw [EuclideanSpace.inner_eq_star_dotProduct]
  simp only [star_trivial, dotProduct, PXPODE.matCLM_apply, Matrix.mulVec, openRealA,
    mpsVec, WithLp.ofLp_toLp, Finset.sum_div]
  refine Finset.sum_congr rfl fun z _ => ?_
  simp only [Int.cast_mul, Int.cast_sum]
  have hf1 : ∑ x : Fin 29 → Bool, (openRealAInt 29 z x : ℝ) * ((evalSymMPSInt phi x : ℝ) / (32768 : ℝ) ^ 29) =
      (∑ x : Fin 29 → Bool, (openRealAInt 29 z x : ℝ) * (evalSymMPSInt phi x : ℝ)) / (32768 : ℝ) ^ 29 := by
    rw [Finset.sum_div]
    refine Finset.sum_congr rfl fun x _ => by ring
  have hf2 : ∑ y : Fin 29 → Bool, (openRealAInt 29 z y : ℝ) * ((evalSymMPSInt psi y : ℝ) / (32768 : ℝ) ^ 29) =
      (∑ y : Fin 29 → Bool, (openRealAInt 29 z y : ℝ) * (evalSymMPSInt psi y : ℝ)) / (32768 : ℝ) ^ 29 := by
    rw [Finset.sum_div]
    refine Finset.sum_congr rfl fun y _ => by ring
  rw [hf1, hf2]
  ring

private theorem lag5M1_cast (j k : Fin 6) : (PXPODE.lag5M1 j k : ℝ) = (m1Int j k : ℝ) / 1596672 := by
  have h := congrArg (Rat.cast (K := ℝ)) (m1Int_eq j k)
  push_cast at h
  linarith

private theorem lag5M2_cast (j k : Fin 6) : (PXPODE.lag5M2 j k : ℝ) = (m2Int j k : ℝ) / 1596672 := by
  have h := congrArg (Rat.cast (K := ℝ)) (m2Int_eq j k)
  push_cast at h
  linarith

private theorem lag5M3_cast (j k : Fin 6) : (PXPODE.lag5M3 j k : ℝ) = (m3Int j k : ℝ) / 1596672 := by
  have h := congrArg (Rat.cast (K := ℝ)) (m3Int_eq j k)
  push_cast at h
  linarith

private theorem segResNat_eq_sum (s0 s1 s2 s3 s4 s5 : RawMPS)
    (h0 : RawMPSBounded s0) (h1 : RawMPSBounded s1) (h2 : RawMPSBounded s2)
    (h3 : RawMPSBounded s3) (h4 : RawMPSBounded s4) (h5 : RawMPSBounded s5) :
    let sf : Fin 6 → SymMPS := fun i => match i.val with
      | 0 => s0.toSymMPS | 1 => s1.toSymMPS | 2 => s2.toSymMPS
      | 3 => s3.toSymMPS | 4 => s4.toSymMPS | _ => s5.toSymMPS
    let v : Fin 6 → EuclideanSpace ℝ (Fin 29 → Bool) := fun i => mpsVec (sf i)
    let res := segResNat s0 s1 s2 s3 s4 s5
    (((res.p : ℤ) - (res.n : ℤ) : ℤ) : ℝ) / (segDenom : ℝ) =
      ∑ j : Fin 6, ∑ k : Fin 6,
        ((PXPODE.lag5M1 j k : ℝ) * ⟪v j, v k⟫_ℝ -
         2 * (417 / 1280 : ℝ) * (PXPODE.lag5M2 j k : ℝ) * ⟪v j, PXPODE.matCLM (openRealA 29) (v k)⟫_ℝ +
         (417 / 1280 : ℝ) ^ 2 * (PXPODE.lag5M3 j k : ℝ) *
           ⟪PXPODE.matCLM (openRealA 29) (v j), PXPODE.matCLM (openRealA 29) (v k)⟫_ℝ) := by
  intro sf v res
  have hres_int : ((res.p : ℤ) - (res.n : ℤ)) =
      diagContrib 0 (exactEvalPair s0.toSymMPS s0.toSymMPS) +
      diagContrib 1 (exactEvalPair s1.toSymMPS s1.toSymMPS) +
      diagContrib 2 (exactEvalPair s2.toSymMPS s2.toSymMPS) +
      diagContrib 3 (exactEvalPair s3.toSymMPS s3.toSymMPS) +
      diagContrib 4 (exactEvalPair s4.toSymMPS s4.toSymMPS) +
      diagContrib 5 (exactEvalPair s5.toSymMPS s5.toSymMPS) +
      offContrib 0 1 (exactEvalPair s0.toSymMPS s1.toSymMPS) +
      offContrib 0 2 (exactEvalPair s0.toSymMPS s2.toSymMPS) +
      offContrib 0 3 (exactEvalPair s0.toSymMPS s3.toSymMPS) +
      offContrib 0 4 (exactEvalPair s0.toSymMPS s4.toSymMPS) +
      offContrib 0 5 (exactEvalPair s0.toSymMPS s5.toSymMPS) +
      offContrib 1 2 (exactEvalPair s1.toSymMPS s2.toSymMPS) +
      offContrib 1 3 (exactEvalPair s1.toSymMPS s3.toSymMPS) +
      offContrib 1 4 (exactEvalPair s1.toSymMPS s4.toSymMPS) +
      offContrib 1 5 (exactEvalPair s1.toSymMPS s5.toSymMPS) +
      offContrib 2 3 (exactEvalPair s2.toSymMPS s3.toSymMPS) +
      offContrib 2 4 (exactEvalPair s2.toSymMPS s4.toSymMPS) +
      offContrib 2 5 (exactEvalPair s2.toSymMPS s5.toSymMPS) +
      offContrib 3 4 (exactEvalPair s3.toSymMPS s4.toSymMPS) +
      offContrib 3 5 (exactEvalPair s3.toSymMPS s5.toSymMPS) +
      offContrib 4 5 (exactEvalPair s4.toSymMPS s5.toSymMPS) := by
    dsimp only [res, segResNat]
    simp only [smAdd_val]
    rw [diagNat_val 0 s0 s0 h0 h0, diagNat_val 1 s1 s1 h1 h1, diagNat_val 2 s2 s2 h2 h2,
        diagNat_val 3 s3 s3 h3 h3, diagNat_val 4 s4 s4 h4 h4, diagNat_val 5 s5 s5 h5 h5,
        offNat_val 0 1 s0 s1 h0 h1, offNat_val 0 2 s0 s2 h0 h2, offNat_val 0 3 s0 s3 h0 h3,
        offNat_val 0 4 s0 s4 h0 h4, offNat_val 0 5 s0 s5 h0 h5,
        offNat_val 1 2 s1 s2 h1 h2, offNat_val 1 3 s1 s3 h1 h3, offNat_val 1 4 s1 s4 h1 h4,
        offNat_val 1 5 s1 s5 h1 h5,
        offNat_val 2 3 s2 s3 h2 h3, offNat_val 2 4 s2 s4 h2 h4, offNat_val 2 5 s2 s5 h2 h5,
        offNat_val 3 4 s3 s4 h3 h4, offNat_val 3 5 s3 s5 h3 h5,
        offNat_val 4 5 s4 s5 h4 h5]
  have hsc_ne : (scale58 : ℝ) ≠ 0 := scale58_pos.ne'
  let T (j k : Fin 6) : ℝ :=
    (PXPODE.lag5M1 j k : ℝ) * ⟪v j, v k⟫_ℝ -
    2 * (417 / 1280 : ℝ) * (PXPODE.lag5M2 j k : ℝ) * ⟪v j, PXPODE.matCLM (openRealA 29) (v k)⟫_ℝ +
    (417 / 1280 : ℝ) ^ 2 * (PXPODE.lag5M3 j k : ℝ) *
      ⟪PXPODE.matCLM (openRealA 29) (v j), PXPODE.matCLM (openRealA 29) (v k)⟫_ℝ
  have hdiag (j : Fin 6) :
      T j j = (diagContrib j (exactEvalPair (sf j) (sf j)) : ℝ) / (segDenom : ℝ) := by
    dsimp only [T, v]
    rw [PXPODE.inner_matCLM_self_zero _ (openRealA_skew 29),
      inner_mpsVec, inner_matCLM_mpsVec, lag5M1_cast, lag5M3_cast, segDenom_cast]
    rcases exactEvalPair (sf j) (sf j) with ⟨gpp, gpa, gaa⟩
    dsimp only [diagContrib]
    push_cast
    field_simp [hsc_ne]
    ring
  have hoff (j k : Fin 6) (hne : j ≠ k) :
      T j k + T k j = (offContrib j k (exactEvalPair (sf j) (sf k)) : ℝ) / (segDenom : ℝ) := by
    dsimp only [T, v]
    have hc1 : ⟪mpsVec (sf k), mpsVec (sf j)⟫_ℝ = ⟪mpsVec (sf j), mpsVec (sf k)⟫_ℝ := real_inner_comm _ _
    have hc2 : ⟪mpsVec (sf k), PXPODE.matCLM (openRealA 29) (mpsVec (sf j))⟫_ℝ =
        -⟪mpsVec (sf j), PXPODE.matCLM (openRealA 29) (mpsVec (sf k))⟫_ℝ := by
      rw [PXPODE.inner_matCLM_eq_neg_of_skew _ (openRealA_skew 29), real_inner_comm]
    have hc3 : ⟪PXPODE.matCLM (openRealA 29) (mpsVec (sf k)), PXPODE.matCLM (openRealA 29) (mpsVec (sf j))⟫_ℝ =
        ⟪PXPODE.matCLM (openRealA 29) (mpsVec (sf j)), PXPODE.matCLM (openRealA 29) (mpsVec (sf k))⟫_ℝ :=
      real_inner_comm _ _
    rw [hc1, hc2, hc3, inner_mpsVec, inner_mpsVec_matCLM, inner_matCLM_mpsVec,
      lag5M1_cast j k, lag5M1_cast k j, lag5M2_cast j k, lag5M2_cast k j,
      lag5M3_cast j k, lag5M3_cast k j,
      m1Int_symm j k, m2Int_skew j k hne, m3Int_symm j k, segDenom_cast]
    rcases exactEvalPair (sf j) (sf k) with ⟨gpp, gpa, gaa⟩
    dsimp only [offContrib]
    push_cast
    field_simp [hsc_ne]
    ring
  change (((res.p : ℤ) - (res.n : ℤ) : ℤ) : ℝ) / (segDenom : ℝ) = ∑ j : Fin 6, ∑ k : Fin 6, T j k
  have hsum : ∑ j : Fin 6, ∑ k : Fin 6, T j k =
      T 0 0 + T 1 1 + T 2 2 + T 3 3 + T 4 4 + T 5 5 +
      (T 0 1 + T 1 0) + (T 0 2 + T 2 0) + (T 0 3 + T 3 0) + (T 0 4 + T 4 0) + (T 0 5 + T 5 0) +
      (T 1 2 + T 2 1) + (T 1 3 + T 3 1) + (T 1 4 + T 4 1) + (T 1 5 + T 5 1) +
      (T 2 3 + T 3 2) + (T 2 4 + T 4 2) + (T 2 5 + T 5 2) +
      (T 3 4 + T 4 3) + (T 3 5 + T 5 3) + (T 4 5 + T 5 4) := by
    simp only [Fin.sum_univ_six]
    ring
  rw [hres_int, hsum,
    hdiag 0, hdiag 1, hdiag 2, hdiag 3, hdiag 4, hdiag 5,
    hoff 0 1 (by decide), hoff 0 2 (by decide), hoff 0 3 (by decide), hoff 0 4 (by decide), hoff 0 5 (by decide),
    hoff 1 2 (by decide), hoff 1 3 (by decide), hoff 1 4 (by decide), hoff 1 5 (by decide),
    hoff 2 3 (by decide), hoff 2 4 (by decide), hoff 2 5 (by decide),
    hoff 3 4 (by decide), hoff 3 5 (by decide), hoff 4 5 (by decide)]
  push_cast
  dsimp only [sf]
  simp only [show (0 : Fin 6).val = 0 from rfl, show (1 : Fin 6).val = 1 from rfl,
             show (2 : Fin 6).val = 2 from rfl, show (3 : Fin 6).val = 3 from rfl,
             show (4 : Fin 6).val = 4 from rfl, show (5 : Fin 6).val = 5 from rfl]
  ring

private theorem norm_diff_le_of_seg (s0 s1 s2 s3 s4 s5 : RawMPS) (b : ℕ)
    (h0 : RawMPSBounded s0) (h1 : RawMPSBounded s1) (h2 : RawMPSBounded s2)
    (h3 : RawMPSBounded s3) (h4 : RawMPSBounded s4) (h5 : RawMPSBounded s5)
    (hchk : segCheckNat s0 s1 s2 s3 s4 s5 b = true) :
    ‖PXPODE.realFlow (openRealA 29) (417 / 1280) (mpsVec s0.toSymMPS) - mpsVec s5.toSymMPS‖ ≤ (b : ℝ) / 10000 := by
  let res := segResNat s0 s1 s2 s3 s4 s5
  have hnat : res.p * 100000000 ≤ res.n * 100000000 + b * b * segDenomNat := by
    unfold segCheckNat at hchk
    exact Nat.ble_eq.mp hchk
  have hint : ((res.p : ℤ) - (res.n : ℤ)) * 100000000 ≤ (b : ℤ) * (b : ℤ) * segDenom := by
    have hcast : ((res.p * 100000000 : ℕ) : ℤ) ≤ ((res.n * 100000000 + b * b * segDenomNat : ℕ) : ℤ) :=
      Int.ofNat_le.mpr hnat
    unfold segDenom
    push_cast at hcast ⊢
    linarith
  have hreal : (((res.p : ℤ) - (res.n : ℤ) : ℤ) : ℝ) * 100000000 ≤ (b : ℝ) * (b : ℝ) * (segDenom : ℝ) := by
    exact_mod_cast hint
  have hdiv : (((res.p : ℤ) - (res.n : ℤ) : ℤ) : ℝ) / (segDenom : ℝ) ≤ ((b : ℝ) / 10000) ^ 2 := by
    rw [div_le_iff₀ segDenom_pos]
    nlinarith
  let sf : Fin 6 → SymMPS := fun i => match i.val with
    | 0 => s0.toSymMPS | 1 => s1.toSymMPS | 2 => s2.toSymMPS
    | 3 => s3.toSymMPS | 4 => s4.toSymMPS | _ => s5.toSymMPS
  let v : Fin 6 → EuclideanSpace ℝ (Fin 29 → Bool) := fun i => mpsVec (sf i)
  have hode := PXPODE.lag5_segment_bound (openRealA 29) (openRealA_skew 29) (417 / 1280) v
  rw [← segResNat_eq_sum s0 s1 s2 s3 s4 s5 h0 h1 h2 h3 h4 h5] at hode
  have hsq : ‖PXPODE.realFlow (openRealA 29) (417 / 1280) (mpsVec s0.toSymMPS) - mpsVec s5.toSymMPS‖ ^ 2 ≤ ((b : ℝ) / 10000) ^ 2 :=
    hode.trans hdiv
  have hnn1 : 0 ≤ ‖PXPODE.realFlow (openRealA 29) (417 / 1280) (mpsVec s0.toSymMPS) - mpsVec s5.toSymMPS‖ := norm_nonneg _
  have hnn2 : 0 ≤ (b : ℝ) / 10000 := by positivity
  nlinarith

/-! ### 16 Independent Pure-Kernel Segment Verifications + 3 Endpoint Verifications -/

set_option maxRecDepth 4096 in
set_option maxHeartbeats 8000000 in
private theorem fwd_seg_0 : segCheckNat fwd0Raw fwd1Raw fwd2Raw fwd3Raw fwd4Raw fwd5Raw 35 = true := by decide +kernel
set_option maxRecDepth 4096 in
set_option maxHeartbeats 8000000 in
private theorem fwd_seg_1 : segCheckNat fwd5Raw fwd6Raw fwd7Raw fwd8Raw fwd9Raw fwd10Raw 36 = true := by decide +kernel
set_option maxRecDepth 4096 in
set_option maxHeartbeats 8000000 in
private theorem fwd_seg_2 : segCheckNat fwd10Raw fwd11Raw fwd12Raw fwd13Raw fwd14Raw fwd15Raw 36 = true := by decide +kernel
set_option maxRecDepth 4096 in
set_option maxHeartbeats 8000000 in
private theorem fwd_seg_3 : segCheckNat fwd15Raw fwd16Raw fwd17Raw fwd18Raw fwd19Raw fwd20Raw 40 = true := by decide +kernel
set_option maxRecDepth 4096 in
set_option maxHeartbeats 8000000 in
private theorem fwd_seg_4 : segCheckNat fwd20Raw fwd21Raw fwd22Raw fwd23Raw fwd24Raw fwd25Raw 42 = true := by decide +kernel
set_option maxRecDepth 4096 in
set_option maxHeartbeats 8000000 in
private theorem fwd_seg_5 : segCheckNat fwd25Raw fwd26Raw fwd27Raw fwd28Raw fwd29Raw fwd30Raw 136 = true := by decide +kernel
set_option maxRecDepth 4096 in
set_option maxHeartbeats 8000000 in
private theorem fwd_seg_6 : segCheckNat fwd30Raw fwd31Raw fwd32Raw fwd33Raw fwd34Raw fwd35Raw 169 = true := by decide +kernel
set_option maxRecDepth 4096 in
set_option maxHeartbeats 8000000 in
private theorem fwd_seg_7 : segCheckNat fwd35Raw fwd36Raw fwd37Raw fwd38Raw fwd39Raw fwd40Raw 160 = true := by decide +kernel

set_option maxRecDepth 4096 in
set_option maxHeartbeats 8000000 in
private theorem bwd_seg_0 : segCheckNat bwd0Raw bwd1Raw bwd2Raw bwd3Raw bwd4Raw bwd5Raw 139 = true := by decide +kernel
set_option maxRecDepth 4096 in
set_option maxHeartbeats 8000000 in
private theorem bwd_seg_1 : segCheckNat bwd5Raw bwd6Raw bwd7Raw bwd8Raw bwd9Raw bwd10Raw 110 = true := by decide +kernel
set_option maxRecDepth 4096 in
set_option maxHeartbeats 8000000 in
private theorem bwd_seg_2 : segCheckNat bwd10Raw bwd11Raw bwd12Raw bwd13Raw bwd14Raw bwd15Raw 74 = true := by decide +kernel
set_option maxRecDepth 4096 in
set_option maxHeartbeats 8000000 in
private theorem bwd_seg_3 : segCheckNat bwd15Raw bwd16Raw bwd17Raw bwd18Raw bwd19Raw bwd20Raw 54 = true := by decide +kernel
set_option maxRecDepth 4096 in
set_option maxHeartbeats 8000000 in
private theorem bwd_seg_4 : segCheckNat bwd20Raw bwd21Raw bwd22Raw bwd23Raw bwd24Raw bwd25Raw 46 = true := by decide +kernel
set_option maxRecDepth 4096 in
set_option maxHeartbeats 8000000 in
private theorem bwd_seg_5 : segCheckNat bwd25Raw bwd26Raw bwd27Raw bwd28Raw bwd29Raw bwd30Raw 42 = true := by decide +kernel
set_option maxRecDepth 4096 in
set_option maxHeartbeats 8000000 in
private theorem bwd_seg_6 : segCheckNat bwd30Raw bwd31Raw bwd32Raw bwd33Raw bwd34Raw bwd35Raw 41 = true := by decide +kernel
set_option maxRecDepth 4096 in
set_option maxHeartbeats 8000000 in
private theorem bwd_seg_7 : segCheckNat bwd35Raw bwd36Raw bwd37Raw bwd38Raw bwd39Raw bwd40Raw 40 = true := by decide +kernel

set_option maxRecDepth 4096 in
set_option maxHeartbeats 2000000 in
private theorem ov_check : ovCheckNat = true := by decide +kernel

set_option maxRecDepth 4096 in
set_option maxHeartbeats 2000000 in
private theorem bwd0_norm_check : bwd0NormCheckNat = true := by decide +kernel

set_option maxRecDepth 4096 in
set_option maxHeartbeats 2000000 in
private theorem bwd40_norm_check : bwd40NormCheckNat = true := by decide +kernel

/-! ### Structural Endpoint Properties & Open-Chain Equivalence -/

private theorem fwd0_left_eq (j : Fin 14) (s : Bool) (a b : Fin 4) :
    fwd0Raw.toSymMPS.left j s a b = if s = decide (j.val % 2 = 0) ∧ a = 0 ∧ b = 0 then 32768 else 0 := by
  fin_cases j <;> cases s <;> fin_cases a <;> fin_cases b <;> decide

private theorem fwd0_center_eq (s : Bool) (a b : Fin 4) :
    fwd0Raw.toSymMPS.center s a b = if s = true ∧ a = 0 ∧ b = 0 then 32768 else 0 := by
  cases s <;> fin_cases a <;> fin_cases b <;> decide

private theorem leftVecAux_fwd0 (k : ℕ) (hk : k ≤ 14) (xL : Fin 14 → Bool) (b : Fin 4) :
    leftVecAux fwd0Raw.toSymMPS k hk xL b =
      if (∀ j : Fin 14, j.val < k → xL j = decide (j.val % 2 = 0)) ∧ b = 0 then 32768 ^ k else 0 := by
  induction k generalizing b with
  | zero => simp [leftVecAux]
  | succ k ih =>
    simp only [leftVecAux]
    rw [Finset.sum_eq_single (0 : Fin 4)]
    · rw [ih (by omega) 0, fwd0_left_eq]
      have hstep_iff :
          ((∀ j : Fin 14, j.val < k → xL j = decide (j.val % 2 = 0)) ∧
            (xL ⟨k, by omega⟩ = decide (k % 2 = 0) ∧ b = 0)) ↔
          ((∀ j : Fin 14, j.val < k + 1 → xL j = decide (j.val % 2 = 0)) ∧ b = 0) := by
        constructor
        · rintro ⟨h1, h2, hb⟩
          refine ⟨fun j hj => ?_, hb⟩
          by_cases hlt : j.val < k
          · exact h1 j hlt
          · have heq : j = ⟨k, by omega⟩ := Fin.ext (by dsimp; omega)
            rw [heq]; exact h2
        · rintro ⟨hall, hb⟩
          exact ⟨fun j hj => hall j (by omega), hall ⟨k, by omega⟩ (by dsimp; omega), hb⟩
      simp only [and_true, true_and]
      split_ifs <;> first | (rw [pow_succ]; done) | (simp only [zero_mul, mul_zero]; done) | (exfalso; tauto)
    · intro a _ ha
      rw [ih (by omega) a, ite_eq_right (fun h => ha h.2), zero_mul]
    · intro h; exact absurd (Finset.mem_univ _) h

private theorem evalSymMPSInt_fwd0 (x : Fin 29 → Bool) :
    evalSymMPSInt fwd0Raw.toSymMPS x = if x = PXP.openNeel0_29 then 32768 ^ 29 else 0 := by
  unfold evalSymMPSInt leftVec
  rw [Finset.sum_eq_single (0 : Fin 4)]
  · rw [Finset.sum_eq_single (0 : Fin 4)]
    · rw [leftVecAux_fwd0 14 le_rfl, leftVecAux_fwd0 14 le_rfl, fwd0_center_eq]
      have hiff : ((∀ j : Fin 14, j.val < 14 → x ⟨j.val, by omega⟩ = decide (j.val % 2 = 0)) ∧
          x 14 = true ∧
          (∀ j : Fin 14, j.val < 14 → x ⟨28 - j.val, by omega⟩ = decide (j.val % 2 = 0))) ↔
          x = PXP.openNeel0_29 := by
        constructor
        · rintro ⟨hL, hC, hR⟩
          funext i
          by_cases h1 : i.val < 14
          · exact hL ⟨i.val, h1⟩ h1
          · by_cases h2 : i.val = 14
            · have hi : i = 14 := Fin.ext h2
              rw [hi, hC]; decide
            · have h3 : 28 - i.val < 14 := by omega
              have h := hR ⟨28 - i.val, h3⟩ h3
              have hi : (⟨28 - (28 - i.val), by omega⟩ : Fin 29) = i := Fin.ext (by dsimp; omega)
              rw [hi] at h
              rw [h]; dsimp only [PXP.openNeel0_29]
              have hmod : (28 - i.val) % 2 = i.val % 2 := by omega
              rw [hmod]
        · rintro rfl
          refine ⟨fun j _ => rfl, by decide, fun j _ => ?_⟩
          dsimp only [PXP.openNeel0_29]
          have hmod : (28 - j.val) % 2 = j.val % 2 := by omega
          rw [hmod]
      simp only [and_true]
      split_ifs <;> first | (rw [← pow_succ, ← pow_add]; done) | (simp only [zero_mul, mul_zero]; done) | (exfalso; tauto)
    · intro b _ hb
      rw [fwd0_center_eq, ite_eq_right (fun h => hb h.2.2), mul_zero, zero_mul]
    · intro h; exact absurd (Finset.mem_univ _) h
  · intro a _ ha
    refine Finset.sum_eq_zero fun b _ => ?_
    rw [fwd0_center_eq, ite_eq_right (fun h => ha h.2.1), mul_zero, zero_mul]
  · intro h; exact absurd (Finset.mem_univ _) h

private noncomputable def openNeel0Vec : EuclideanSpace ℝ (Fin 29 → Bool) :=
  WithLp.toLp 2 (fun x => if x = PXP.openNeel0_29 then 1 else 0)

private theorem mpsVec_fwd0 : mpsVec fwd0Raw.toSymMPS = openNeel0Vec := by
  ext x
  simp only [mpsVec, openNeel0Vec, WithLp.ofLp_toLp, evalSymMPSInt_fwd0]
  by_cases hx : x = PXP.openNeel0_29
  · simp only [hx, ite_true, Int.cast_pow, Int.cast_ofNat]
    exact div_self (by positivity)
  · simp [hx]

private theorem norm_openNeel0Vec : ‖openNeel0Vec‖ = 1 := by
  have hsq : ‖openNeel0Vec‖ ^ 2 = 1 := by
    rw [← real_inner_self_eq_norm_sq, EuclideanSpace.inner_eq_star_dotProduct]
    simp only [star_trivial, dotProduct, openNeel0Vec, WithLp.ofLp_toLp]
    rw [Finset.sum_eq_single PXP.openNeel0_29]
    · simp
    · intro x _ hx; simp [hx]
    · intro h; exact absurd (Finset.mem_univ _) h
  have hnn : 0 ≤ ‖openNeel0Vec‖ := norm_nonneg _
  nlinarith

private theorem bwd40_center_true (a b : Fin 4) : bwd40Raw.toSymMPS.center true a b = 0 := by
  fin_cases a <;> fin_cases b <;> decide

private noncomputable def openVacProj14 :
    EuclideanSpace ℝ (Fin 29 → Bool) →L[ℝ] EuclideanSpace ℝ (Fin 29 → Bool) :=
  LinearMap.toContinuousLinearMap
    {
      toFun := fun v => WithLp.toLp 2 (fun x => if x 14 = false then v x else 0)
      map_add' := fun u v => by ext x; dsimp; split_ifs <;> simp
      map_smul' := fun c u => by ext x; dsimp; split_ifs <;> simp
    }

private theorem openVacProj14_sym (u v : EuclideanSpace ℝ (Fin 29 → Bool)) :
    ⟪openVacProj14 u, v⟫_ℝ = ⟪u, openVacProj14 v⟫_ℝ := by
  rw [EuclideanSpace.inner_eq_star_dotProduct, EuclideanSpace.inner_eq_star_dotProduct]
  simp only [star_trivial, dotProduct, openVacProj14, LinearMap.coe_toContinuousLinearMap',
    LinearMap.coe_mk, AddHom.coe_mk]
  refine Finset.sum_congr rfl fun x _ => ?_
  change v x * (if x 14 = false then u x else 0) = (if x 14 = false then v x else 0) * u x
  split_ifs <;> ring

private theorem openVacProj14_bwd40 : openVacProj14 (mpsVec bwd40Raw.toSymMPS) = mpsVec bwd40Raw.toSymMPS := by
  ext x
  change (if x 14 = false then (mpsVec bwd40Raw.toSymMPS) x else 0) = (mpsVec bwd40Raw.toSymMPS) x
  cases hx14 : x 14
  · simp
  · simp only [Bool.true_eq_false, ite_false]
    simp only [mpsVec, WithLp.ofLp_toLp, evalSymMPSInt, hx14, bwd40_center_true,
      mul_zero, zero_mul, Finset.sum_const_zero, Int.cast_zero, zero_div]

private theorem openRealA29_eq : PXP.openRealA29 = openRealA 29 := by
  ext x y
  simp only [PXP.openRealA29, openRealA, PXP.openRealAInt29, openRealAInt]
  congr 1
  refine Finset.sum_congr rfl fun j _ => ?_
  have hflip : PXP.openFlipAt29 y j = openFlipAt y j := by
    funext k
    by_cases hkj : k = j
    · subst hkj; simp [PXP.openFlipAt29, openFlipAt]
    · simp [PXP.openFlipAt29, openFlipAt, hkj]
  have hcan : PXP.openCanFlip29 y j ↔ openCanFlip y j := Iff.rfl
  simp only [hflip, hcan]

private theorem norm_openVacProj14_realFlow_sq (t : ℝ) :
    ‖openVacProj14 (PXPODE.realFlow (openRealA 29) t openNeel0Vec)‖ ^ 2 =
      PXP.cutVacancyAt (16 : PXP.Site 33) t := by
  rw [PXP.cutVacancyAt33_eq_open29, openRealA29_eq]
  rw [← real_inner_self_eq_norm_sq, EuclideanSpace.inner_eq_star_dotProduct]
  simp only [star_trivial, dotProduct]
  refine Finset.sum_congr rfl fun x _ => ?_
  have hcoord : (PXPODE.realFlow (openRealA 29) t openNeel0Vec) x =
      NormedSpace.exp (t • openRealA 29) x PXP.openNeel0_29 := by
    simp only [PXPODE.realFlow, PXPODE.realMatFlow, PXPODE.matCLM_apply, Matrix.mulVec, dotProduct,
      openNeel0Vec]
    rw [Finset.sum_eq_single PXP.openNeel0_29]
    · simp
    · intro y _ hy; simp [hy]
    · intro h; exact absurd (Finset.mem_univ _) h
  change (if x 14 = false then (PXPODE.realFlow (openRealA 29) t openNeel0Vec) x else 0) *
      (if x 14 = false then (PXPODE.realFlow (openRealA 29) t openNeel0Vec) x else 0) = _
  rw [hcoord]
  split_ifs <;> ring

/-! ### Chaining Forward & Backward Segments and Closing the Single-Point Certificate -/

private theorem fwd_chain_bound :
    ‖PXPODE.realFlow (openRealA 29) (417 / 160) openNeel0Vec - mpsVec fwd40Raw.toSymMPS‖ ≤ (654 : ℝ) / 10000 := by
  let v : ℕ → EuclideanSpace ℝ (Fin 29 → Bool) := fun k =>
    match k with
    | 0 => mpsVec fwd0Raw.toSymMPS  | 1 => mpsVec fwd5Raw.toSymMPS  | 2 => mpsVec fwd10Raw.toSymMPS
    | 3 => mpsVec fwd15Raw.toSymMPS | 4 => mpsVec fwd20Raw.toSymMPS | 5 => mpsVec fwd25Raw.toSymMPS
    | 6 => mpsVec fwd30Raw.toSymMPS | 7 => mpsVec fwd35Raw.toSymMPS | _ => mpsVec fwd40Raw.toSymMPS
  let e : ℕ → ℝ := fun k =>
    match k with
    | 0 => 35 / 10000  | 1 => 36 / 10000  | 2 => 36 / 10000  | 3 => 40 / 10000
    | 4 => 42 / 10000  | 5 => 136 / 10000 | 6 => 169 / 10000 | 7 => 160 / 10000
    | _ => ‖PXPODE.realFlow (openRealA 29) (417 / 1280) (v k) - v (k + 1)‖
  have hstep (k : ℕ) : ‖PXPODE.realFlow (openRealA 29) (417 / 1280) (v k) - v (k + 1)‖ ≤ e k := by
    match k with
    | 0 => simpa [v, e] using norm_diff_le_of_seg fwd0Raw fwd1Raw fwd2Raw fwd3Raw fwd4Raw fwd5Raw 35 (fwd_raw_bounded 0) (fwd_raw_bounded 1) (fwd_raw_bounded 2) (fwd_raw_bounded 3) (fwd_raw_bounded 4) (fwd_raw_bounded 5) fwd_seg_0
    | 1 => simpa [v, e] using norm_diff_le_of_seg fwd5Raw fwd6Raw fwd7Raw fwd8Raw fwd9Raw fwd10Raw 36 (fwd_raw_bounded 5) (fwd_raw_bounded 6) (fwd_raw_bounded 7) (fwd_raw_bounded 8) (fwd_raw_bounded 9) (fwd_raw_bounded 10) fwd_seg_1
    | 2 => simpa [v, e] using norm_diff_le_of_seg fwd10Raw fwd11Raw fwd12Raw fwd13Raw fwd14Raw fwd15Raw 36 (fwd_raw_bounded 10) (fwd_raw_bounded 11) (fwd_raw_bounded 12) (fwd_raw_bounded 13) (fwd_raw_bounded 14) (fwd_raw_bounded 15) fwd_seg_2
    | 3 => simpa [v, e] using norm_diff_le_of_seg fwd15Raw fwd16Raw fwd17Raw fwd18Raw fwd19Raw fwd20Raw 40 (fwd_raw_bounded 15) (fwd_raw_bounded 16) (fwd_raw_bounded 17) (fwd_raw_bounded 18) (fwd_raw_bounded 19) (fwd_raw_bounded 20) fwd_seg_3
    | 4 => simpa [v, e] using norm_diff_le_of_seg fwd20Raw fwd21Raw fwd22Raw fwd23Raw fwd24Raw fwd25Raw 42 (fwd_raw_bounded 20) (fwd_raw_bounded 21) (fwd_raw_bounded 22) (fwd_raw_bounded 23) (fwd_raw_bounded 24) (fwd_raw_bounded 25) fwd_seg_4
    | 5 => simpa [v, e] using norm_diff_le_of_seg fwd25Raw fwd26Raw fwd27Raw fwd28Raw fwd29Raw fwd30Raw 136 (fwd_raw_bounded 25) (fwd_raw_bounded 26) (fwd_raw_bounded 27) (fwd_raw_bounded 28) (fwd_raw_bounded 29) (fwd_raw_bounded 30) fwd_seg_5
    | 6 => simpa [v, e] using norm_diff_le_of_seg fwd30Raw fwd31Raw fwd32Raw fwd33Raw fwd34Raw fwd35Raw 169 (fwd_raw_bounded 30) (fwd_raw_bounded 31) (fwd_raw_bounded 32) (fwd_raw_bounded 33) (fwd_raw_bounded 34) (fwd_raw_bounded 35) fwd_seg_6
    | 7 => simpa [v, e] using norm_diff_le_of_seg fwd35Raw fwd36Raw fwd37Raw fwd38Raw fwd39Raw fwd40Raw 160 (fwd_raw_bounded 35) (fwd_raw_bounded 36) (fwd_raw_bounded 37) (fwd_raw_bounded 38) (fwd_raw_bounded 39) (fwd_raw_bounded 40) fwd_seg_7
    | _ + 8 => exact le_rfl
  have hc := PXPODE.chain_segments (openRealA 29) (openRealA_skew 29) (417 / 1280) v e hstep 8
  have ht : ((8 : ℕ) : ℝ) * (417 / 1280 : ℝ) = 417 / 160 := by norm_num
  have hs : ∑ k ∈ Finset.range 8, e k = (654 : ℝ) / 10000 := by
    simp only [Finset.sum_range_succ, Finset.range_zero, Finset.sum_empty, e]
    norm_num
  rw [ht, hs] at hc
  simpa [v, mpsVec_fwd0] using hc

private theorem bwd_chain_bound :
    ‖PXPODE.realFlow (openRealA 29) (-(417 / 160)) (mpsVec bwd40Raw.toSymMPS) - mpsVec bwd0Raw.toSymMPS‖ ≤ (546 : ℝ) / 10000 := by
  let v : ℕ → EuclideanSpace ℝ (Fin 29 → Bool) := fun k =>
    match k with
    | 0 => mpsVec bwd0Raw.toSymMPS  | 1 => mpsVec bwd5Raw.toSymMPS  | 2 => mpsVec bwd10Raw.toSymMPS
    | 3 => mpsVec bwd15Raw.toSymMPS | 4 => mpsVec bwd20Raw.toSymMPS | 5 => mpsVec bwd25Raw.toSymMPS
    | 6 => mpsVec bwd30Raw.toSymMPS | 7 => mpsVec bwd35Raw.toSymMPS | _ => mpsVec bwd40Raw.toSymMPS
  let e : ℕ → ℝ := fun k =>
    match k with
    | 0 => 139 / 10000 | 1 => 110 / 10000 | 2 => 74 / 10000 | 3 => 54 / 10000
    | 4 => 46 / 10000  | 5 => 42 / 10000  | 6 => 41 / 10000 | 7 => 40 / 10000
    | _ => ‖PXPODE.realFlow (openRealA 29) (417 / 1280) (v k) - v (k + 1)‖
  have hstep (k : ℕ) : ‖PXPODE.realFlow (openRealA 29) (417 / 1280) (v k) - v (k + 1)‖ ≤ e k := by
    match k with
    | 0 => simpa [v, e] using norm_diff_le_of_seg bwd0Raw bwd1Raw bwd2Raw bwd3Raw bwd4Raw bwd5Raw 139 (bwd_raw_bounded 0) (bwd_raw_bounded 1) (bwd_raw_bounded 2) (bwd_raw_bounded 3) (bwd_raw_bounded 4) (bwd_raw_bounded 5) bwd_seg_0
    | 1 => simpa [v, e] using norm_diff_le_of_seg bwd5Raw bwd6Raw bwd7Raw bwd8Raw bwd9Raw bwd10Raw 110 (bwd_raw_bounded 5) (bwd_raw_bounded 6) (bwd_raw_bounded 7) (bwd_raw_bounded 8) (bwd_raw_bounded 9) (bwd_raw_bounded 10) bwd_seg_1
    | 2 => simpa [v, e] using norm_diff_le_of_seg bwd10Raw bwd11Raw bwd12Raw bwd13Raw bwd14Raw bwd15Raw 74 (bwd_raw_bounded 10) (bwd_raw_bounded 11) (bwd_raw_bounded 12) (bwd_raw_bounded 13) (bwd_raw_bounded 14) (bwd_raw_bounded 15) bwd_seg_2
    | 3 => simpa [v, e] using norm_diff_le_of_seg bwd15Raw bwd16Raw bwd17Raw bwd18Raw bwd19Raw bwd20Raw 54 (bwd_raw_bounded 15) (bwd_raw_bounded 16) (bwd_raw_bounded 17) (bwd_raw_bounded 18) (bwd_raw_bounded 19) (bwd_raw_bounded 20) bwd_seg_3
    | 4 => simpa [v, e] using norm_diff_le_of_seg bwd20Raw bwd21Raw bwd22Raw bwd23Raw bwd24Raw bwd25Raw 46 (bwd_raw_bounded 20) (bwd_raw_bounded 21) (bwd_raw_bounded 22) (bwd_raw_bounded 23) (bwd_raw_bounded 24) (bwd_raw_bounded 25) bwd_seg_4
    | 5 => simpa [v, e] using norm_diff_le_of_seg bwd25Raw bwd26Raw bwd27Raw bwd28Raw bwd29Raw bwd30Raw 42 (bwd_raw_bounded 25) (bwd_raw_bounded 26) (bwd_raw_bounded 27) (bwd_raw_bounded 28) (bwd_raw_bounded 29) (bwd_raw_bounded 30) bwd_seg_5
    | 6 => simpa [v, e] using norm_diff_le_of_seg bwd30Raw bwd31Raw bwd32Raw bwd33Raw bwd34Raw bwd35Raw 41 (bwd_raw_bounded 30) (bwd_raw_bounded 31) (bwd_raw_bounded 32) (bwd_raw_bounded 33) (bwd_raw_bounded 34) (bwd_raw_bounded 35) bwd_seg_6
    | 7 => simpa [v, e] using norm_diff_le_of_seg bwd35Raw bwd36Raw bwd37Raw bwd38Raw bwd39Raw bwd40Raw 40 (bwd_raw_bounded 35) (bwd_raw_bounded 36) (bwd_raw_bounded 37) (bwd_raw_bounded 38) (bwd_raw_bounded 39) (bwd_raw_bounded 40) bwd_seg_7
    | _ + 8 => exact le_rfl
  have hc := PXPODE.chain_segments_backward (openRealA 29) (openRealA_skew 29) (417 / 1280) v e hstep 8
  have ht : ((8 : ℕ) : ℝ) * (417 / 1280 : ℝ) = 417 / 160 := by norm_num
  have hs : ∑ k ∈ Finset.range 8, e k = (546 : ℝ) / 10000 := by
    simp only [Finset.sum_range_succ, Finset.range_zero, Finset.sum_empty, e]
    norm_num
  rw [ht, hs] at hc
  simpa [v] using hc

private theorem le_of_sq_le_sq' {x c : ℝ} (hc : 0 ≤ c) (h : x ^ 2 ≤ c ^ 2) : x ≤ c := by
  nlinarith

theorem cutVacancyAt_417_80_ge :
    (36 / 1000 : ℝ) ≤ PXP.cutVacancyAt (16 : PXP.Site 33) (417 / 80) := by
  have hov : (3326 : ℝ) / 10000 ≤ |⟪mpsVec bwd0Raw.toSymMPS, mpsVec fwd40Raw.toSymMPS⟫_ℝ| := by
    have h1 : (exactEvalPair bwd0Raw.toSymMPS fwd40Raw.toSymMPS).1 * 10000 ≤ (-3326 : ℤ) * scale58 := by
      let r := (fastEvalPairNat (packSnap bwd0Raw) (packSnap fwd40Raw)).1
      have hnat : r.p * 10000 + 3326 * scale58Nat ≤ r.n * 10000 := Nat.ble_eq.mp ov_check
      have hcast : ((r.p * 10000 + 3326 * scale58Nat : ℕ) : ℤ) ≤ ((r.n * 10000 : ℕ) : ℤ) :=
        Int.ofNat_le.mpr hnat
      have heq := (fastEvalPairNat_eq bwd0Raw fwd40Raw (bwd_raw_bounded 0) (fwd_raw_bounded 40)).1
      unfold scale58; rw [← heq]; push_cast at hcast ⊢; linarith
    have h2 : ((exactEvalPair bwd0Raw.toSymMPS fwd40Raw.toSymMPS).1 : ℝ) * 10000 ≤ (-3326 : ℝ) * (scale58 : ℝ) := by
      exact_mod_cast h1
    have h3 : ⟪mpsVec bwd0Raw.toSymMPS, mpsVec fwd40Raw.toSymMPS⟫_ℝ ≤ -(3326 : ℝ) / 10000 := by
      rw [inner_mpsVec, div_le_iff₀ scale58_pos]
      linarith
    have h4 := neg_le_abs (⟪mpsVec bwd0Raw.toSymMPS, mpsVec fwd40Raw.toSymMPS⟫_ℝ)
    linarith
  have hb0 : ‖mpsVec bwd0Raw.toSymMPS‖ ≤ 10001 / 10000 := by
    have h1 : (exactEvalPair bwd0Raw.toSymMPS bwd0Raw.toSymMPS).1 * 100000000 ≤ (10001 : ℤ) * 10001 * scale58 := by
      let r := (fastEvalPairNat (packSnap bwd0Raw) (packSnap bwd0Raw)).1
      have hnat : r.p * 100000000 ≤ r.n * 100000000 + 10001 * 10001 * scale58Nat := Nat.ble_eq.mp bwd0_norm_check
      have hcast : ((r.p * 100000000 : ℕ) : ℤ) ≤ ((r.n * 100000000 + 10001 * 10001 * scale58Nat : ℕ) : ℤ) :=
        Int.ofNat_le.mpr hnat
      have heq := (fastEvalPairNat_eq bwd0Raw bwd0Raw (bwd_raw_bounded 0) (bwd_raw_bounded 0)).1
      unfold scale58; rw [← heq]; push_cast at hcast ⊢; linarith
    have h2 : ((exactEvalPair bwd0Raw.toSymMPS bwd0Raw.toSymMPS).1 : ℝ) * 100000000 ≤ (10001 : ℝ) * 10001 * (scale58 : ℝ) := by
      exact_mod_cast h1
    have hsq : ‖mpsVec bwd0Raw.toSymMPS‖ ^ 2 ≤ (10001 / 10000 : ℝ) ^ 2 := by
      rw [norm_mpsVec_sq, div_le_iff₀ scale58_pos]
      linarith [h2]
    exact le_of_sq_le_sq' (by norm_num) hsq
  have hb40 : ‖mpsVec bwd40Raw.toSymMPS‖ ≤ 1 := by
    have h1 : (exactEvalPair bwd40Raw.toSymMPS bwd40Raw.toSymMPS).1 ≤ scale58 := by
      let r := (fastEvalPairNat (packSnap bwd40Raw) (packSnap bwd40Raw)).1
      have hnat : r.p ≤ r.n + scale58Nat := Nat.ble_eq.mp bwd40_norm_check
      have hcast : ((r.p : ℕ) : ℤ) ≤ ((r.n + scale58Nat : ℕ) : ℤ) := Int.ofNat_le.mpr hnat
      have heq := (fastEvalPairNat_eq bwd40Raw bwd40Raw (bwd_raw_bounded 40) (bwd_raw_bounded 40)).1
      unfold scale58; rw [← heq]; push_cast at hcast ⊢; linarith
    have h2 : ((exactEvalPair bwd40Raw.toSymMPS bwd40Raw.toSymMPS).1 : ℝ) ≤ (scale58 : ℝ) := by exact_mod_cast h1
    have hsq : ‖mpsVec bwd40Raw.toSymMPS‖ ^ 2 ≤ 1 ^ 2 := by
      rw [norm_mpsVec_sq, div_le_iff₀ scale58_pos]
      linarith [h2]
    exact le_of_sq_le_sq' (by norm_num) hsq
  have hsplit := PXPODE.half_time_split_bound (openRealA 29) (openRealA_skew 29)
    openVacProj14 openVacProj14_sym (417 / 160) openNeel0Vec (mpsVec bwd40Raw.toSymMPS)
    (mpsVec fwd40Raw.toSymMPS) (mpsVec bwd0Raw.toSymMPS) norm_openNeel0Vec openVacProj14_bwd40
    (654 / 10000) (546 / 10000) fwd_chain_bound bwd_chain_bound
  have h2t : (2 * (417 / 160 : ℝ)) = 417 / 80 := by norm_num
  rw [h2t] at hsplit
  have hvac_nn : 0 ≤ ‖openVacProj14 (PXPODE.realFlow (openRealA 29) (417 / 80) openNeel0Vec)‖ :=
    norm_nonneg _
  have hnorm_lb : (2 / 10 : ℝ) ≤ ‖openVacProj14 (PXPODE.realFlow (openRealA 29) (417 / 80) openNeel0Vec)‖ := by
    nlinarith
  rw [← norm_openVacProj14_realFlow_sq (417 / 80)]
  nlinarith

end PXPCert

end Part5Cert


open PXP in
theorem pxpFixedRangeNormObstruction (r : ℕ) (minGap : ℝ) (gap_pos : 0 < minGap) :
    ∃ (c : ℝ) (L₀ : ℕ), 0 < c ∧
      ∀ (L : ℕ), 2 ≤ L → L₀ ≤ L → Even L →
        ∀ (terms : Interaction L), IsAdmissible r terms →
          HasExactNeelTower (parent terms) minGap → c ≤ interactionNorm terms := by
  have _ := gap_pos
  exact PXP.pxp_fixed_range_obstruction_of_single_point PXPCert.cutVacancyAt_417_80_ge r minGap
