import Mathlib

namespace PC000273

abbrev Operator := Matrix (Fin 6) (Fin 6) ℂ
abbrev ErrorSpace := Submodule ℂ Operator

def Corrects (errors : ErrorSpace) (P : Operator) : Prop :=
  ∀ A ∈ errors, ∀ B ∈ errors, ∃ c : ℂ, P * A.conjTranspose * B * P = c • P

namespace Internal

open scoped BigOperators Matrix ComplexConjugate
open Classical

/-! ### Part 1: Basic matrix, trace, Frobenius inner product, and quaternion helpers -/

abbrev Mat2 := Matrix (Fin 2) (Fin 2) ℂ
abbrev Mat62 := Matrix (Fin 6) (Fin 2) ℂ

noncomputable def tr0 (X : Mat2) : Mat2 :=
  X - ((1 / 2 : ℂ) * X.trace) • (1 : Mat2)

lemma tr0_trace (X : Mat2) : (tr0 X).trace = 0 := by
  simp only [tr0, Matrix.trace_sub, Matrix.trace_smul, Matrix.trace_one, Fintype.card_fin,
    Nat.cast_ofNat, smul_eq_mul]
  ring

lemma tr0_isHermitian {X : Mat2} (hX : X.IsHermitian) : (tr0 X).IsHermitian := by
  have htr_im : X.trace.im = 0 := by
    have h00 : (X 0 0).im = 0 := by
      have := congrArg Complex.im (congrFun (congrFun hX 0) 0)
      simp only [Matrix.conjTranspose_apply, Complex.star_def, Complex.conj_im] at this
      linarith
    have h11 : (X 1 1).im = 0 := by
      have := congrArg Complex.im (congrFun (congrFun hX 1) 1)
      simp only [Matrix.conjTranspose_apply, Complex.star_def, Complex.conj_im] at this
      linarith
    simp [Matrix.trace, Fin.sum_univ_two, h00, h11]
  have hstar_tr : star ((1 / 2 : ℂ) * X.trace) = (1 / 2 : ℂ) * X.trace := by
    apply Complex.ext
    · simp
    · simp [htr_im]
  change (X - ((1 / 2 : ℂ) * X.trace) • (1 : Mat2))ᴴ = X - ((1 / 2 : ℂ) * X.trace) • (1 : Mat2)
  rw [Matrix.conjTranspose_sub, Matrix.conjTranspose_smul, Matrix.conjTranspose_one, hX.eq, hstar_tr]

lemma tr0_add (X Y : Mat2) : tr0 (X + Y) = tr0 X + tr0 Y := by
  simp only [tr0, Matrix.trace_add, mul_add, add_smul]
  abel

lemma tr0_smul (c : ℂ) (X : Mat2) : tr0 (c • X) = c • tr0 X := by
  simp only [tr0, Matrix.trace_smul, smul_eq_mul, smul_sub, smul_smul]
  congr 2; ring

lemma trace_mul_tr0_of_trace_zero {B X : Mat2} (hB : B.trace = 0) :
    (B * tr0 X).trace = (B * X).trace := by
  simp only [tr0, Matrix.mul_sub, Matrix.mul_smul, Matrix.mul_one, Matrix.trace_sub,
    Matrix.trace_smul, hB, smul_zero, sub_zero]

lemma trace_conjTranspose_mul_self_re {m n : Type*} [Fintype m] [Fintype n]
    (A : Matrix m n ℂ) :
    (Aᴴ * A).trace.re = ∑ i : m, ∑ j : n, Complex.normSq (A i j) := by
  simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, Matrix.conjTranspose_apply]
  rw [Complex.re_sum]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [Complex.re_sum]
  refine Finset.sum_congr rfl fun j _ => ?_
  rw [mul_comm, Complex.star_def, Complex.mul_conj, Complex.ofReal_re]

lemma trace_conjTranspose_mul_self_re_nonneg {m n : Type*} [Fintype m] [Fintype n]
    (A : Matrix m n ℂ) : 0 ≤ (Aᴴ * A).trace.re := by
  rw [trace_conjTranspose_mul_self_re]
  exact Finset.sum_nonneg fun _ _ => Finset.sum_nonneg fun _ _ => Complex.normSq_nonneg _

lemma eq_zero_of_trace_conjTranspose_mul_self_re_eq_zero {m n : Type*} [Fintype m] [Fintype n]
    {A : Matrix m n ℂ} (h : (Aᴴ * A).trace.re = 0) : A = 0 := by
  rw [trace_conjTranspose_mul_self_re] at h
  ext i j
  have h1 : ∑ l : n, Complex.normSq (A i l) = 0 := by
    have hle := Finset.single_le_sum (f := fun r : m => ∑ s : n, Complex.normSq (A r s))
      (fun r _ => Finset.sum_nonneg fun s _ => Complex.normSq_nonneg (A r s))
      (Finset.mem_univ i)
    have hge : 0 ≤ ∑ l : n, Complex.normSq (A i l) := Finset.sum_nonneg fun _ _ => Complex.normSq_nonneg _
    linarith
  have h2 : Complex.normSq (A i j) = 0 := by
    have hle := Finset.single_le_sum (fun s _ => Complex.normSq_nonneg (A i s)) (Finset.mem_univ j)
    linarith [Complex.normSq_nonneg (A i j)]
  exact Complex.normSq_eq_zero.mp h2

lemma trace_conjTranspose_re {m : Type*} [Fintype m] (A : Matrix m m ℂ) :
    (Aᴴ).trace.re = A.trace.re := by
  simp only [Matrix.trace, Matrix.diag, Matrix.conjTranspose_apply]
  rw [Complex.re_sum, Complex.re_sum]
  refine Finset.sum_congr rfl fun i _ => ?_
  simp

/-- Any `2 × 2` Hermitian traceless matrix squares to a scalar multiple of the identity. -/
lemma herm_traceless_sq {B : Mat2} (hB : B.IsHermitian) (htr : B.trace = 0) :
    B * B = ((1 / 2 : ℂ) * (B * B).trace) • (1 : Mat2) := by
  have h11 : B 1 1 = -B 0 0 := by
    have : B 0 0 + B 1 1 = 0 := by simpa [Matrix.trace, Fin.sum_univ_two] using htr
    exact eq_neg_of_add_eq_zero_right this
  have h10 : B 1 0 = star (B 0 1) := by
    have := congrFun (congrFun hB 1) 0
    simpa [Matrix.conjTranspose_apply] using this.symm
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [Matrix.mul_apply, Matrix.trace, Fin.sum_univ_two, h11, h10] <;> ring

/-! #### Quaternion basis `E_r` and orthogonal complement `i E_r` in `Mat2` -/

def quatBasis (r : Fin 4) : Mat2 :=
  match r with
  | 0 => !![1, 0; 0, 1]
  | 1 => !![0, Complex.I; Complex.I, 0]
  | 2 => !![0, 1; -1, 0]
  | 3 => !![Complex.I, 0; 0, -Complex.I]

def iQuatBasis (r : Fin 4) : Mat2 :=
  Complex.I • quatBasis r

lemma quatBasis_unitary (r : Fin 4) :
    (quatBasis r)ᴴ * quatBasis r = 1 ∧ quatBasis r * (quatBasis r)ᴴ = 1 := by
  fin_cases r <;> constructor <;>
    (ext i j; fin_cases i <;> fin_cases j <;>
      simp [quatBasis, Matrix.mul_apply, Matrix.conjTranspose_apply, Fin.sum_univ_two])

lemma quatBasis_sum_conj {B : Mat2} (htr : B.trace = 0) :
    ∑ r : Fin 4, quatBasis r * B * (quatBasis r)ᴴ = 0 := by
  have h11 : B 1 1 = -B 0 0 := by
    have : B 0 0 + B 1 1 = 0 := by simpa [Matrix.trace, Fin.sum_univ_two] using htr
    exact eq_neg_of_add_eq_zero_right this
  ext i j
  simp only [Matrix.sum_apply, Fin.sum_univ_four, Matrix.zero_apply]
  fin_cases i <;> fin_cases j <;>
    simp [quatBasis, Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.vecMul, dotProduct,
      Fin.sum_univ_two, h11] <;>
    (ring_nf; simp only [Complex.I_sq]; ring)

def isQuat (M : Mat2) : Prop :=
  M 1 1 = star (M 0 0) ∧ M 1 0 = -star (M 0 1)

def isIQuat (M : Mat2) : Prop :=
  M 1 1 = -star (M 0 0) ∧ M 1 0 = star (M 0 1)

lemma isQuat_iff_orth_iQuat (M : Mat2) :
    isQuat M ↔ ∀ r : Fin 4, ((iQuatBasis r)ᴴ * M).trace.re = 0 := by
  have h0 : ((iQuatBasis 0)ᴴ * M).trace.re = (M 0 0).im + (M 1 1).im := by
    simp [iQuatBasis, quatBasis, Matrix.trace, Matrix.mul_apply, Matrix.conjTranspose_apply,
      Fin.sum_univ_two]
  have h1 : ((iQuatBasis 1)ᴴ * M).trace.re = -((M 0 1).re + (M 1 0).re) := by
    simp [iQuatBasis, quatBasis, Matrix.trace, Matrix.mul_apply, Matrix.conjTranspose_apply,
      Fin.sum_univ_two]
  have h2 : ((iQuatBasis 2)ᴴ * M).trace.re = (M 0 1).im - (M 1 0).im := by
    simp [iQuatBasis, quatBasis, Matrix.trace, Matrix.mul_apply, Matrix.conjTranspose_apply,
      Fin.sum_univ_two]; ring
  have h3 : ((iQuatBasis 3)ᴴ * M).trace.re = (M 1 1).re - (M 0 0).re := by
    simp [iQuatBasis, quatBasis, Matrix.trace, Matrix.mul_apply, Matrix.conjTranspose_apply,
      Fin.sum_univ_two]; ring
  constructor
  · rintro ⟨hd, ho⟩ r
    have hd_re : (M 1 1).re = (M 0 0).re := by simpa [Complex.star_def] using congrArg Complex.re hd
    have hd_im : (M 1 1).im = -(M 0 0).im := by simpa [Complex.star_def] using congrArg Complex.im hd
    have ho_re : (M 1 0).re = -(M 0 1).re := by simpa [Complex.star_def] using congrArg Complex.re ho
    have ho_im : (M 1 0).im = (M 0 1).im := by simpa [Complex.star_def] using congrArg Complex.im ho
    fin_cases r
    · change ((iQuatBasis 0)ᴴ * M).trace.re = 0; rw [h0, hd_im]; ring
    · change ((iQuatBasis 1)ᴴ * M).trace.re = 0; rw [h1, ho_re]; ring
    · change ((iQuatBasis 2)ᴴ * M).trace.re = 0; rw [h2, ho_im]; ring
    · change ((iQuatBasis 3)ᴴ * M).trace.re = 0; rw [h3, hd_re]; ring
  · intro hall
    have h0' := hall 0; rw [h0] at h0'
    have h1' := hall 1; rw [h1] at h1'
    have h2' := hall 2; rw [h2] at h2'
    have h3' := hall 3; rw [h3] at h3'
    constructor
    · apply Complex.ext <;> simp <;> linarith
    · apply Complex.ext <;> simp <;> linarith

lemma isQuat_quatBasis_conj_mul (r : Fin 4) {M : Mat2} (hM : isQuat M) :
    isQuat ((quatBasis r)ᴴ * M) := by
  rcases hM with ⟨hd, ho⟩
  fin_cases r <;> constructor <;>
    simp [quatBasis, Matrix.mul_apply, Matrix.conjTranspose_apply, Fin.sum_univ_two, hd, ho]

lemma tr0_add_conjTranspose_eq_zero_of_isQuat {M : Mat2} (hM : isQuat M) :
    tr0 (M + Mᴴ) = 0 := by
  rcases hM with ⟨hd, ho⟩
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [tr0, Matrix.trace, Matrix.conjTranspose_apply, Fin.sum_univ_two, hd, ho] <;>
    (apply Complex.ext <;> simp; try ring)

lemma expand_iQuat {M : Mat2} (hM : isIQuat M) :
    M = ∑ r : Fin 4, (((1 / 2 : ℝ) * ((iQuatBasis r)ᴴ * M).trace.re : ℝ) : ℂ) • iQuatBasis r := by
  rcases hM with ⟨hd, ho⟩
  have hd_re : (M 1 1).re = -(M 0 0).re := by simpa [Complex.star_def] using congrArg Complex.re hd
  have hd_im : (M 1 1).im = (M 0 0).im := by simpa [Complex.star_def] using congrArg Complex.im hd
  have ho_re : (M 1 0).re = (M 0 1).re := by simpa [Complex.star_def] using congrArg Complex.re ho
  have ho_im : (M 1 0).im = -(M 0 1).im := by simpa [Complex.star_def] using congrArg Complex.im ho
  ext i j
  simp only [Matrix.sum_apply, Fin.sum_univ_four, Matrix.smul_apply, smul_eq_mul]
  fin_cases i <;> fin_cases j <;>
    (apply Complex.ext <;>
      simp [iQuatBasis, quatBasis, Matrix.trace, Matrix.mul_apply, Matrix.conjTranspose_apply,
        Fin.sum_univ_two, hd_re, hd_im, ho_re, ho_im] <;> ring)

lemma isIQuat_quatBasis_conj_mul_herm_traceless (s : Fin 4) {B : Mat2}
    (hB : B.IsHermitian) (htr : B.trace = 0) :
    isIQuat ((quatBasis s)ᴴ * B) := by
  have h11 : B 1 1 = -B 0 0 := by
    have : B 0 0 + B 1 1 = 0 := by simpa [Matrix.trace, Fin.sum_univ_two] using htr
    exact eq_neg_of_add_eq_zero_right this
  have h00_star : star (B 0 0) = B 0 0 := by
    have := congrFun (congrFun hB 0) 0
    simpa [Matrix.conjTranspose_apply] using this
  have h10 : B 1 0 = star (B 0 1) := by
    have := congrFun (congrFun hB 1) 0
    simpa [Matrix.conjTranspose_apply] using this.symm
  fin_cases s <;> constructor <;>
    simp [quatBasis, Matrix.mul_apply, Matrix.conjTranspose_apply, Fin.sum_univ_two, h11, h00_star, h10]

lemma quatBasis_linear_indep (α : Fin 4 → ℝ)
    (h : ∑ s : Fin 4, (α s : ℂ) • quatBasis s = 0) : ∀ s, α s = 0 := by
  have h00 := congrFun (congrFun h 0) 0
  have h01 := congrFun (congrFun h 0) 1
  simp only [Matrix.sum_apply, Fin.sum_univ_four, Matrix.smul_apply, smul_eq_mul,
    Matrix.zero_apply, quatBasis, Matrix.of_apply, Matrix.cons_val', Matrix.cons_val_zero,
    Matrix.cons_val_one] at h00 h01
  have ha0 : α 0 = 0 := by have := congrArg Complex.re h00; simp at this; linarith
  have ha3 : α 3 = 0 := by have := congrArg Complex.im h00; simp at this; linarith
  have ha2 : α 2 = 0 := by have := congrArg Complex.re h01; simp at this; linarith
  have ha1 : α 1 = 0 := by have := congrArg Complex.im h01; simp at this; linarith
  intro s; fin_cases s <;> assumption

/-! ### Part 2: Cayley transform & exact cubic-remainder expansion -/

noncomputable def invMat6 (M : Operator) : Operator :=
  (M.det)⁻¹ • M.adjugate

lemma mul_invMat6 {M : Operator} (hdet : M.det ≠ 0) : M * invMat6 M = 1 := by
  unfold invMat6
  rw [Matrix.mul_smul, Matrix.mul_adjugate, smul_smul, inv_mul_cancel₀ hdet, one_smul]

lemma invMat6_mul {M : Operator} (hdet : M.det ≠ 0) : invMat6 M * M = 1 := by
  unfold invMat6
  rw [Matrix.smul_mul, Matrix.adjugate_mul, smul_smul, inv_mul_cancel₀ hdet, one_smul]

lemma skew_one_sub_det_ne_zero {W : Operator} (hW : Wᴴ = -W) (s : ℝ) :
    ((1 : Operator) - (s : ℂ) • W).det ≠ 0 := by
  let M : Operator := 1 - (s : ℂ) • W
  have hinj : Function.Injective M.mulVec := by
    rw [Matrix.mulVec_injective_iff]
    rw [← Matrix.mulVec_injective_iff]
    intro x y hxy
    have hker : M *ᵥ (x - y) = 0 := by rw [Matrix.mulVec_sub, hxy, sub_self]
    suffices h0 : x - y = 0 from sub_eq_zero.mp h0
    set v := x - y
    have hv_eq : v = (s : ℂ) • (W *ᵥ v) := by
      have : v - (s : ℂ) • (W *ᵥ v) = 0 := by
        simpa [M, Matrix.sub_mulVec, Matrix.one_mulVec, Matrix.smul_mulVec] using hker
      exact sub_eq_zero.mp this
    have hskew_re : (∑ i : Fin 6, star (v i) * (W *ᵥ v) i).re = 0 := by
      have hconj : star (∑ i : Fin 6, star (v i) * (W *ᵥ v) i) =
          -(∑ i : Fin 6, star (v i) * (W *ᵥ v) i) := by
        simp only [Matrix.mulVec, dotProduct, star_sum, star_mul, star_star, Finset.mul_sum]
        rw [Finset.sum_comm, ← Finset.sum_neg_distrib]
        refine Finset.sum_congr rfl fun j _ => ?_
        rw [← Finset.sum_neg_distrib]
        refine Finset.sum_congr rfl fun i _ => ?_
        have hij : star (W i j) = -W j i := by
          have := congrFun (congrFun hW j) i
          simpa [Matrix.conjTranspose_apply, Matrix.neg_apply] using this
        rw [hij]; ring
      have := congrArg Complex.re hconj
      simp only [Complex.star_def, Complex.conj_re, Complex.neg_re] at this ⊢
      linarith
    have hnorm : ∑ i : Fin 6, Complex.normSq (v i) = 0 := by
      have hsum : ∑ i : Fin 6, star (v i) * v i = (s : ℂ) * ∑ i : Fin 6, star (v i) * (W *ᵥ v) i := by
        rw [Finset.mul_sum]
        refine Finset.sum_congr rfl fun i _ => ?_
        conv_lhs => arg 2; rw [hv_eq]
        simp only [Pi.smul_apply, smul_eq_mul]; ring
      have hre := congrArg Complex.re hsum
      have hlhs : (∑ i : Fin 6, star (v i) * v i).re = ∑ i : Fin 6, Complex.normSq (v i) := by
        rw [Complex.re_sum]
        refine Finset.sum_congr rfl fun i _ => ?_
        rw [mul_comm, Complex.star_def, Complex.mul_conj, Complex.ofReal_re]
      rw [hlhs, Complex.mul_re, Complex.ofReal_re, Complex.ofReal_im, hskew_re] at hre
      linarith
    funext i
    have hle := Finset.single_le_sum (fun j _ => Complex.normSq_nonneg (v j)) (Finset.mem_univ i)
    exact Complex.normSq_eq_zero.mp (le_antisymm (by linarith) (Complex.normSq_nonneg (v i)))
  have hli : LinearIndependent ℂ M.col := Matrix.mulVec_injective_iff.mp hinj
  have hunit : IsUnit M := Matrix.linearIndependent_col_iff_isUnit.mp hli
  exact (Matrix.isUnit_iff_isUnit_det M).mp hunit |>.ne_zero

noncomputable def cayleyR (W : Operator) (t : ℝ) : Operator :=
  invMat6 ((1 : Operator) - ((t / 2 : ℝ) : ℂ) • W)

noncomputable def cayleyQ (W : Operator) (t : ℝ) : Operator :=
  ((1 : Operator) + ((t / 2 : ℝ) : ℂ) • W) * cayleyR W t

lemma cayleyQ_unitary {W : Operator} (hW : Wᴴ = -W) (t : ℝ) :
    (cayleyQ W t)ᴴ * cayleyQ W t = 1 := by
  set s : ℂ := ((t / 2 : ℝ) : ℂ)
  set M : Operator := 1 - s • W
  set P : Operator := 1 + s • W
  have hdet : M.det ≠ 0 := skew_one_sub_det_ne_zero hW (t / 2)
  have hMR : M * cayleyR W t = 1 := mul_invMat6 hdet
  have hRM : cayleyR W t * M = 1 := invMat6_mul hdet
  have hstar_s : star s = s := by simp [s]
  have hMH : Mᴴ = P := by
    simp only [M, P, Matrix.conjTranspose_sub, Matrix.conjTranspose_one,
      Matrix.conjTranspose_smul, hstar_s, hW, smul_neg, sub_neg_eq_add]
  have hPH : Pᴴ = M := by
    simp only [M, P, Matrix.conjTranspose_add, Matrix.conjTranspose_one,
      Matrix.conjTranspose_smul, hstar_s, hW, smul_neg, ← sub_eq_add_neg]
  have hRHP : (cayleyR W t)ᴴ * P = 1 := by
    rw [← hMH, ← Matrix.conjTranspose_mul, hMR, Matrix.conjTranspose_one]
  have hcomm : M * P = P * M := by
    simp only [M, P, Matrix.mul_add, Matrix.add_mul, Matrix.mul_sub, Matrix.sub_mul,
      Matrix.one_mul, Matrix.mul_one, Matrix.smul_mul, Matrix.mul_smul, smul_add, smul_sub]
    abel
  change (P * cayleyR W t)ᴴ * (P * cayleyR W t) = 1
  rw [Matrix.conjTranspose_mul, hPH]
  calc (cayleyR W t)ᴴ * M * (P * cayleyR W t)
      = (cayleyR W t)ᴴ * (M * P) * cayleyR W t := by simp only [Matrix.mul_assoc]
    _ = (cayleyR W t)ᴴ * (P * M) * cayleyR W t := by rw [hcomm]
    _ = ((cayleyR W t)ᴴ * P) * (M * cayleyR W t) := by simp only [Matrix.mul_assoc]
    _ = 1 := by rw [hRHP, hMR, Matrix.one_mul]

lemma cayleyQ_expand {W : Operator} (hW : Wᴴ = -W) (t : ℝ) :
    cayleyQ W t =
      1 + (t : ℂ) • W + ((t ^ 2 / 2 : ℝ) : ℂ) • (W * W) +
      ((t ^ 3 / 4 : ℝ) : ℂ) • (cayleyR W t * W * W * W) := by
  set s : ℂ := ((t / 2 : ℝ) : ℂ)
  set M : Operator := 1 - s • W
  set P : Operator := 1 + s • W
  have hdet : M.det ≠ 0 := skew_one_sub_det_ne_zero hW (t / 2)
  have hMR : M * cayleyR W t = 1 := mul_invMat6 hdet
  have hRM : cayleyR W t * M = 1 := invMat6_mul hdet
  have hcomm_MP : M * P = P * M := by
    simp only [M, P, Matrix.mul_add, Matrix.add_mul, Matrix.mul_sub, Matrix.sub_mul,
      Matrix.one_mul, Matrix.mul_one, Matrix.smul_mul, Matrix.mul_smul, smul_add, smul_sub]
    abel
  have hRP : cayleyR W t * P = cayleyQ W t := by
    change cayleyR W t * P = P * cayleyR W t
    calc cayleyR W t * P = cayleyR W t * P * (M * cayleyR W t) := by rw [hMR, Matrix.mul_one]
      _ = cayleyR W t * (P * M) * cayleyR W t := by simp only [Matrix.mul_assoc]
      _ = cayleyR W t * (M * P) * cayleyR W t := by rw [hcomm_MP]
      _ = (cayleyR W t * M) * P * cayleyR W t := by simp only [Matrix.mul_assoc]
      _ = P * cayleyR W t := by rw [hRM, Matrix.one_mul]
  have h2s : (t : ℂ) = 2 * s := by simp [s]; ring
  have h2s2 : ((t ^ 2 / 2 : ℝ) : ℂ) = 2 * s ^ 2 := by simp [s]; ring
  have h2s3 : ((t ^ 3 / 4 : ℝ) : ℂ) = 2 * s ^ 3 := by simp [s]; ring
  have hpoly : M * (1 + (2 * s) • W + (2 * s ^ 2) • (W * W)) = P - (2 * s ^ 3) • (W * W * W) := by
    simp only [M, P, Matrix.sub_mul, Matrix.mul_add, Matrix.one_mul, Matrix.mul_one,
      Matrix.smul_mul, Matrix.mul_smul, Matrix.mul_assoc]
    ext i j
    simp only [Matrix.add_apply, Matrix.sub_apply, Matrix.smul_apply, smul_eq_mul]
    ring
  have hmul := congrArg (fun X => cayleyR W t * X) hpoly
  rw [← Matrix.mul_assoc, hRM, Matrix.one_mul, Matrix.mul_sub, Matrix.mul_smul, hRP] at hmul
  rw [h2s, h2s2, h2s3]
  have hrew : cayleyR W t * (W * W * W) = cayleyR W t * W * W * W := by simp only [Matrix.mul_assoc]
  rw [hrew] at hmul
  exact eq_add_of_sub_eq hmul.symm

lemma continuous_cayleyR_entry {W : Operator} (hW : Wᴴ = -W) (i j : Fin 6) :
    Continuous (fun t : ℝ => cayleyR W t i j) := by
  have hM_cont : ∀ r s : Fin 6, Continuous (fun t : ℝ => ((1 : Operator) - ((t / 2 : ℝ) : ℂ) • W) r s) := by
    intro r s
    simp only [Matrix.sub_apply, Matrix.smul_apply, smul_eq_mul]
    exact continuous_const.sub
      ((Complex.continuous_ofReal.comp (continuous_id.div_const 2)).mul continuous_const)
  have hdet_cont : Continuous (fun t : ℝ => ((1 : Operator) - ((t / 2 : ℝ) : ℂ) • W).det) := by
    have heq : (fun t : ℝ => ((1 : Operator) - ((t / 2 : ℝ) : ℂ) • W).det) =
        fun t => ∑ σ : Equiv.Perm (Fin 6), ((Equiv.Perm.sign σ : ℤ) : ℂ) *
          ∏ k : Fin 6, ((1 : Operator) - ((t / 2 : ℝ) : ℂ) • W) (σ k) k := by
      funext t; rw [Matrix.det_apply]
      refine Finset.sum_congr rfl fun σ _ => by rw [Units.smul_def, zsmul_eq_mul]
    rw [heq]
    exact continuous_finsetSum _ fun σ _ => continuous_const.mul
      (continuous_finsetProd _ fun k _ => hM_cont (σ k) k)
  have hadj_cont : Continuous (fun t : ℝ => ((1 : Operator) - ((t / 2 : ℝ) : ℂ) • W).adjugate i j) := by
    have heq : (fun t : ℝ => ((1 : Operator) - ((t / 2 : ℝ) : ℂ) • W).adjugate i j) =
        fun t => (((1 : Operator) - ((t / 2 : ℝ) : ℂ) • W).updateRow j (Pi.single i 1)).det := by
      funext t; exact Matrix.adjugate_apply _ i j
    rw [heq]
    have hupd_cont : ∀ r s : Fin 6,
        Continuous (fun t : ℝ => (((1 : Operator) - ((t / 2 : ℝ) : ℂ) • W).updateRow j (Pi.single i 1)) r s) := by
      intro r s
      by_cases hr : r = j
      · subst hr; simp only [Matrix.updateRow_self]; exact continuous_const
      · simp only [Matrix.updateRow_ne hr]; exact hM_cont r s
    have hdet2 : (fun t : ℝ => (((1 : Operator) - ((t / 2 : ℝ) : ℂ) • W).updateRow j (Pi.single i 1)).det) =
        fun t => ∑ σ : Equiv.Perm (Fin 6), ((Equiv.Perm.sign σ : ℤ) : ℂ) *
          ∏ k : Fin 6, (((1 : Operator) - ((t / 2 : ℝ) : ℂ) • W).updateRow j (Pi.single i 1)) (σ k) k := by
      funext t; rw [Matrix.det_apply]
      refine Finset.sum_congr rfl fun σ _ => by rw [Units.smul_def, zsmul_eq_mul]
    rw [hdet2]
    exact continuous_finsetSum _ fun σ _ => continuous_const.mul
      (continuous_finsetProd _ fun k _ => hupd_cont (σ k) k)
  simp only [cayleyR, invMat6, Matrix.smul_apply, smul_eq_mul]
  exact (hdet_cont.inv₀ (fun t => skew_one_sub_det_ne_zero hW (t / 2))).mul hadj_cont

lemma poly3_mul {m n p : Type*} [Fintype n]
    (A0 A1 A2 A3 : Matrix m n ℂ) (B0 B1 B2 B3 : Matrix n p ℂ) (t : ℝ) :
    (A0 + (t : ℂ) • A1 + ((t ^ 2 : ℝ) : ℂ) • A2 + ((t ^ 3 : ℝ) : ℂ) • A3) *
    (B0 + (t : ℂ) • B1 + ((t ^ 2 : ℝ) : ℂ) • B2 + ((t ^ 3 : ℝ) : ℂ) • B3) =
    A0 * B0 +
    (t : ℂ) • (A0 * B1 + A1 * B0) +
    ((t ^ 2 : ℝ) : ℂ) • (A0 * B2 + A1 * B1 + A2 * B0) +
    ((t ^ 3 : ℝ) : ℂ) • (
      (A0 * B3 + A1 * B2 + A2 * B1 + A3 * B0) +
      (t : ℂ) • (A1 * B3 + A2 * B2 + A3 * B1) +
      ((t ^ 2 : ℝ) : ℂ) • (A2 * B3 + A3 * B2) +
      ((t ^ 3 : ℝ) : ℂ) • (A3 * B3)) := by
  ext i j
  simp only [Matrix.add_apply, Matrix.mul_apply, Matrix.smul_apply, smul_eq_mul,
    Finset.mul_sum, ← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl fun k _ => by push_cast; ring

lemma first_second_order_of_isMin {f r : ℝ → ℝ} {a1 a2 : ℝ}
    (hmin : ∀ t : ℝ, f 0 ≤ f t)
    (hexp : ∀ t : ℝ, f t = f 0 + a1 * t + a2 * t ^ 2 + t ^ 3 * r t)
    (hr : ContinuousAt r 0) :
    a1 = 0 ∧ 0 ≤ a2 := by
  have hge : ∀ t : ℝ, 0 ≤ a1 * t + a2 * t ^ 2 + t ^ 3 * r t := fun t => by
    have := hmin t; rw [hexp t] at this; linarith
  have hcont1 : ContinuousAt (fun t : ℝ => a1 + a2 * t + t ^ 2 * r t) 0 :=
    (continuousAt_const.add (continuousAt_const.mul continuousAt_id)).add
      ((continuousAt_id.pow 2).mul hr)
  have ha1_ge : 0 ≤ a1 := by
    have hlim : Filter.Tendsto (fun t : ℝ => a1 + a2 * t + t ^ 2 * r t)
        (nhdsWithin 0 (Set.Ioi 0)) (nhds a1) := by
      simpa using hcont1.continuousWithinAt.tendsto
    refine ge_of_tendsto hlim ?_
    filter_upwards [self_mem_nhdsWithin] with t (ht : 0 < t)
    have h0 := hge t
    have hfac : a1 * t + a2 * t ^ 2 + t ^ 3 * r t = t * (a1 + a2 * t + t ^ 2 * r t) := by ring
    rw [hfac] at h0
    exact nonneg_of_mul_nonneg_right h0 ht
  have ha1_le : a1 ≤ 0 := by
    have hlim : Filter.Tendsto (fun t : ℝ => a1 + a2 * t + t ^ 2 * r t)
        (nhdsWithin 0 (Set.Iio 0)) (nhds a1) := by
      simpa using hcont1.continuousWithinAt.tendsto
    refine le_of_tendsto hlim ?_
    filter_upwards [self_mem_nhdsWithin] with t (ht : t < 0)
    have h0 := hge t
    have hfac : a1 * t + a2 * t ^ 2 + t ^ 3 * r t = t * (a1 + a2 * t + t ^ 2 * r t) := by ring
    rw [hfac] at h0
    nlinarith
  have ha1 : a1 = 0 := le_antisymm ha1_le ha1_ge
  have hcont2 : ContinuousAt (fun t : ℝ => a2 + t * r t) 0 :=
    continuousAt_const.add (continuousAt_id.mul hr)
  have ha2 : 0 ≤ a2 := by
    have hlim : Filter.Tendsto (fun t : ℝ => a2 + t * r t)
        (nhdsWithin 0 (Set.Ioi 0)) (nhds a2) := by
      simpa using hcont2.continuousWithinAt.tendsto
    refine ge_of_tendsto hlim ?_
    filter_upwards [self_mem_nhdsWithin] with t (ht : 0 < t)
    have h0 := hge t
    rw [ha1, zero_mul, zero_add] at h0
    have hfac : a2 * t ^ 2 + t ^ 3 * r t = t ^ 2 * (a2 + t * r t) := by ring
    rw [hfac] at h0
    exact nonneg_of_mul_nonneg_right h0 (sq_pos_of_pos ht)
  exact ⟨ha1, ha2⟩

/-! ### Part 3: Main theorem — rank-2 scalar compression for 4 Hermitian 6×6 matrices -/

lemma continuous_matrix_mul_entry {p q r' : Type} [Fintype q]
    (f : ℝ → Matrix p q ℂ) (g : ℝ → Matrix q r' ℂ)
    (hf : ∀ i j, Continuous (fun t => f t i j))
    (hg : ∀ i j, Continuous (fun t => g t i j))
    (i : p) (j : r') :
    Continuous (fun t => (f t * g t) i j) := by
  simp only [Matrix.mul_apply]
  exact continuous_finsetSum _ fun k _ => (hf i k).mul (hg k j)

set_option maxHeartbeats 800000 in
theorem exists_rankTwo_scalar_compression
    (H : Fin 4 → Operator) (hH : ∀ ℓ : Fin 4, (H ℓ).IsHermitian) :
    ∃ U : Mat62, Uᴴ * U = 1 ∧ ∀ ℓ : Fin 4, ∃ c : ℂ, Uᴴ * H ℓ * U = c • 1 := by
  let Stiefel : Set Mat62 := { U | Uᴴ * U = 1 }
  have hSt_ne : Stiefel.Nonempty := by
    let U0 : Mat62 := fun i j => if i.1 = j.1 then 1 else 0
    refine ⟨U0, ?_⟩
    ext a b
    rw [Matrix.mul_apply]
    simp only [Matrix.conjTranspose_apply, Fin.sum_univ_six]
    fin_cases a <;> fin_cases b <;> simp [U0]
  have hentry : ∀ i j, Continuous (fun U : Mat62 => U i j) := fun i j =>
    (continuous_apply j).comp (continuous_apply i)
  have hSt_compact : IsCompact Stiefel := by
    have hclosed : IsClosed Stiefel := by
      refine isClosed_eq ?_ continuous_const
      refine continuous_pi fun a => continuous_pi fun b => ?_
      simp only [Matrix.mul_apply, Matrix.conjTranspose_apply]
      exact continuous_finsetSum _ fun i _ =>
        (continuous_star.comp (hentry i a)).mul (hentry i b)
    let Box : Set Mat62 := { U | ∀ i j, U i j ∈ Metric.closedBall (0 : ℂ) 1 }
    have hBox_comp : IsCompact Box := by
      have heq : Box = Set.pi Set.univ (fun _ : Fin 6 =>
          Set.pi Set.univ (fun _ : Fin 2 => Metric.closedBall (0 : ℂ) 1)) := by
        ext U
        exact ⟨fun h i _ j _ => h i j, fun h i j => h i (Set.mem_univ i) j (Set.mem_univ j)⟩
      rw [heq]
      exact isCompact_univ_pi fun _ => isCompact_univ_pi fun _ => isCompact_closedBall (0 : ℂ) 1
    have hsub : Stiefel ⊆ Box := by
      intro U hU i j
      rw [Metric.mem_closedBall, dist_zero_right]
      have hjj : (Uᴴ * U) j j = 1 := by rw [hU]; simp
      have hsum : ∑ r : Fin 6, Complex.normSq (U r j) = 1 := by
        have hre := congrArg Complex.re hjj
        simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Complex.one_re] at hre
        rw [Complex.re_sum] at hre
        rw [← hre]
        refine Finset.sum_congr rfl fun r _ => ?_
        rw [mul_comm, Complex.star_def, Complex.mul_conj, Complex.ofReal_re]
      have hle : Complex.normSq (U i j) ≤ 1 := by
        rw [← hsum]
        exact Finset.single_le_sum (f := fun r : Fin 6 => Complex.normSq (U r j))
          (fun r _ => Complex.normSq_nonneg (U r j)) (Finset.mem_univ i)
      have hsq : ‖U i j‖ ^ 2 ≤ 1 := by simpa [Complex.normSq_eq_norm_sq] using hle
      nlinarith [norm_nonneg (U i j)]
    exact hBox_comp.of_isClosed_subset hclosed hsub
  -- Objective functional `F(U) = (1/2) ∑ ℓ, Re tr(tr0(Uᴴ H_ℓ U)^2)`
  let A_of (U : Mat62) (ℓ : Fin 4) : Mat2 := Uᴴ * H ℓ * U
  let B_of (U : Mat62) (ℓ : Fin 4) : Mat2 := tr0 (A_of U ℓ)
  let F (U : Mat62) : ℝ := (1 / 2 : ℝ) * ∑ ℓ : Fin 4, (B_of U ℓ * B_of U ℓ).trace.re
  have hF_cont : Continuous F := by
    have hA_cont : ∀ ℓ r s, Continuous (fun U : Mat62 => A_of U ℓ r s) := by
      intro ℓ r s
      simp only [A_of, Matrix.mul_apply, Matrix.conjTranspose_apply]
      exact continuous_finsetSum _ fun k _ =>
        (continuous_finsetSum _ fun i _ =>
          (continuous_star.comp ((continuous_apply r).comp (continuous_apply i))).mul continuous_const).mul
          ((continuous_apply s).comp (continuous_apply k))
    have hB_cont : ∀ ℓ r s, Continuous (fun U : Mat62 => B_of U ℓ r s) := by
      intro ℓ r s
      simp only [B_of, tr0, Matrix.sub_apply, Matrix.smul_apply, smul_eq_mul, Matrix.trace,
        Matrix.diag, Fin.sum_univ_two]
      exact (hA_cont ℓ r s).sub ((continuous_const.mul ((hA_cont ℓ 0 0).add (hA_cont ℓ 1 1))).mul continuous_const)
    refine continuous_const.mul (continuous_finsetSum _ fun ℓ _ => ?_)
    refine Complex.continuous_re.comp ?_
    simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, Fin.sum_univ_two]
    exact ((hB_cont ℓ 0 0).mul (hB_cont ℓ 0 0)).add ((hB_cont ℓ 0 1).mul (hB_cont ℓ 1 0)) |>.add
      (((hB_cont ℓ 1 0).mul (hB_cont ℓ 0 1)).add ((hB_cont ℓ 1 1).mul (hB_cont ℓ 1 1)))
  -- Take a global minimizer `U ∈ Stiefel`
  obtain ⟨U, hU_mem, hU_min⟩ := hSt_compact.exists_isMinOn hSt_ne hF_cont.continuousOn
  have hU : Uᴴ * U = 1 := hU_mem
  let A : Fin 4 → Mat2 := A_of U
  let c : Fin 4 → ℂ := fun ℓ => (1 / 2 : ℂ) * (A ℓ).trace
  let B : Fin 4 → Mat2 := B_of U
  have hA_herm : ∀ ℓ, (A ℓ).IsHermitian := fun ℓ => by
    change (Uᴴ * H ℓ * U)ᴴ = Uᴴ * H ℓ * U
    rw [Matrix.conjTranspose_mul, Matrix.conjTranspose_mul, Matrix.conjTranspose_conjTranspose,
      (hH ℓ).eq, Matrix.mul_assoc]
  have hB_herm : ∀ ℓ, (B ℓ).IsHermitian := fun ℓ => tr0_isHermitian (hA_herm ℓ)
  have hB_tr : ∀ ℓ, (B ℓ).trace = 0 := fun ℓ => tr0_trace (A ℓ)
  -- If `F U = 0`, then every `B ℓ = 0` and we are done!
  by_cases hF0 : F U = 0
  · refine ⟨U, hU, fun ℓ => ⟨c ℓ, ?_⟩⟩
    have hnonneg : ∀ r : Fin 4, 0 ≤ (B r * B r).trace.re := fun r => by
      have : B r * B r = (B r)ᴴ * B r := by rw [(hB_herm r).eq]
      rw [this]; exact trace_conjTranspose_mul_self_re_nonneg (B r)
    have hsum0 : ∑ r : Fin 4, (B r * B r).trace.re = 0 := by
      simp only [F] at hF0; linarith
    have hBℓ0 : (B ℓ * B ℓ).trace.re = 0 := by
      have hle := Finset.single_le_sum (fun r _ => hnonneg r) (Finset.mem_univ ℓ)
      linarith [hnonneg ℓ]
    have hB_eq0 : B ℓ = 0 := by
      apply eq_zero_of_trace_conjTranspose_mul_self_re_eq_zero
      rwa [(hB_herm ℓ).eq]
    exact sub_eq_zero.mp hB_eq0
  -- Otherwise `F U > 0`; derive a contradiction via 1st and 2nd order optimality!
  exfalso
  have hF_nonneg : 0 ≤ F U := by
    refine mul_nonneg (by norm_num) (Finset.sum_nonneg fun ℓ _ => ?_)
    have : B ℓ * B ℓ = (B ℓ)ᴴ * B ℓ := by rw [(hB_herm ℓ).eq]
    rw [this]; exact trace_conjTranspose_mul_self_re_nonneg (B ℓ)
  have hF_pos : 0 < F U := lt_of_le_of_ne hF_nonneg (Ne.symm hF0)
  have hB_ne_ex : ∃ ℓ₀ : Fin 4, B ℓ₀ ≠ 0 := by
    by_contra hall; push Not at hall
    apply hF0; simp [F, B, hall]
  rcases hB_ne_ex with ⟨ℓ₀, hBℓ₀_ne⟩
  -- Tangent space `SpaceY := ker (Y ↦ Uᴴ * Y)` (real dim ≥ 16)
  let Pperp : Operator := 1 - U * Uᴴ
  have hPperp_herm : Pperpᴴ = Pperp := by
    simp [Pperp, Matrix.conjTranspose_sub, Matrix.conjTranspose_mul]
  have hPperp_idem : Pperp * Pperp = Pperp := by
    simp only [Pperp, Matrix.mul_sub, Matrix.sub_mul, Matrix.one_mul, Matrix.mul_one, Matrix.mul_assoc]
    rw [← Matrix.mul_assoc Uᴴ U Uᴴ, hU, Matrix.one_mul]; abel
  have hU_Pperp : Uᴴ * Pperp = 0 := by
    simp only [Pperp, Matrix.mul_sub, Matrix.mul_one, ← Matrix.mul_assoc, hU, Matrix.one_mul, sub_self]
  let T : Fin 4 → Mat62 := fun ℓ => Pperp * H ℓ * U
  -- First and second order optimality along any `Y : Mat62` with `Uᴴ * Y = 0`!
  have hopt : ∀ Y : Mat62, Uᴴ * Y = 0 →
      (2 * ∑ ℓ : Fin 4, (Yᴴ * H ℓ * U * B ℓ).trace.re = 0) ∧
      0 ≤ (1 / 2 : ℝ) * ∑ ℓ : Fin 4, (tr0 (Yᴴ * H ℓ * U + Uᴴ * H ℓ * Y) * tr0 (Yᴴ * H ℓ * U + Uᴴ * H ℓ * Y)).trace.re +
          ∑ ℓ : Fin 4, (Y * B ℓ * Yᴴ * (H ℓ - c ℓ • 1)).trace.re -
          F U * (Yᴴ * Y).trace.re := by
    intro Y hUY
    have hYU : Yᴴ * U = 0 := by rw [← Matrix.conjTranspose_conjTranspose U, ← Matrix.conjTranspose_mul, hUY, Matrix.conjTranspose_zero]
    let W : Operator := Y * Uᴴ - U * Yᴴ
    have hW_skew : Wᴴ = -W := by
      simp [W, Matrix.conjTranspose_sub, Matrix.conjTranspose_mul]
    have hWU : W * U = Y := by
      simp only [W, Matrix.sub_mul, Matrix.mul_assoc, hU, hYU, Matrix.mul_one, Matrix.mul_zero, sub_zero]
    have hW2U : W * W * U = -(U * (Yᴴ * Y)) := by
      rw [Matrix.mul_assoc, hWU]
      simp only [W, Matrix.sub_mul, Matrix.mul_assoc, hUY, Matrix.mul_zero, zero_sub]
    let K : Mat62 := -((1 / 2 : ℂ) • (U * (Yᴴ * Y)))
    let E (t : ℝ) : Mat62 := (1 / 4 : ℂ) • (cayleyR W t * W * W * W * U)
    have hU_t_eq : ∀ t : ℝ,
        cayleyQ W t * U = U + (t : ℂ) • Y + ((t ^ 2 : ℝ) : ℂ) • K + ((t ^ 3 : ℝ) : ℂ) • E t := by
      intro t
      rw [cayleyQ_expand hW_skew t]
      simp only [Matrix.add_mul, Matrix.one_mul, Matrix.smul_mul, hWU, hW2U, K, E, smul_neg,
        smul_smul]
      congr 1
      · congr 1
        simp only [Complex.ofReal_div, Complex.ofReal_pow, Complex.ofReal_ofNat, ← neg_smul]
        congr 1; ring
      · simp only [Complex.ofReal_div, Complex.ofReal_pow, Complex.ofReal_ofNat, Matrix.mul_assoc]
        congr 1; ring
    have hE_cont : ∀ i j, Continuous (fun t : ℝ => E t i j) := by
      intro i j
      simp only [E, Matrix.smul_apply, smul_eq_mul, Matrix.mul_apply]
      refine continuous_const.mul (continuous_finsetSum _ fun k1 _ => ?_)
      refine (continuous_finsetSum _ fun k2 _ => ?_).mul continuous_const
      refine (continuous_finsetSum _ fun k3 _ => ?_).mul continuous_const
      exact (continuous_finsetSum _ fun k4 _ =>
        (continuous_cayleyR_entry hW_skew i k4).mul continuous_const).mul continuous_const
    -- Define `M ℓ`, `N ℓ`, and remainder `Rem ℓ t` for `A_of (cayleyQ W t * U) ℓ`
    let M (ℓ : Fin 4) : Mat2 := Yᴴ * H ℓ * U + Uᴴ * H ℓ * Y
    let N (ℓ : Fin 4) : Mat2 := Yᴴ * H ℓ * Y + Kᴴ * H ℓ * U + Uᴴ * H ℓ * K
    let Rem (ℓ : Fin 4) (t : ℝ) : Mat2 :=
      ((E t)ᴴ * (H ℓ * U) + Kᴴ * (H ℓ * Y) + Yᴴ * (H ℓ * K) + Uᴴ * (H ℓ * E t)) +
      (t : ℂ) • ((E t)ᴴ * (H ℓ * Y) + Kᴴ * (H ℓ * K) + Yᴴ * (H ℓ * E t)) +
      ((t ^ 2 : ℝ) : ℂ) • ((E t)ᴴ * (H ℓ * K) + Kᴴ * (H ℓ * E t)) +
      ((t ^ 3 : ℝ) : ℂ) • ((E t)ᴴ * (H ℓ * E t))
    have hA_exp : ∀ ℓ t,
        A_of (cayleyQ W t * U) ℓ =
          A ℓ + (t : ℂ) • M ℓ + ((t ^ 2 : ℝ) : ℂ) • N ℓ + ((t ^ 3 : ℝ) : ℂ) • Rem ℓ t := by
      intro ℓ t
      have hUt := hU_t_eq t
      have hUtH : (cayleyQ W t * U)ᴴ =
          Uᴴ + (t : ℂ) • Yᴴ + ((t ^ 2 : ℝ) : ℂ) • Kᴴ + ((t ^ 3 : ℝ) : ℂ) • (E t)ᴴ := by
        rw [hUt]
        simp only [Matrix.conjTranspose_add, Matrix.conjTranspose_smul, Complex.star_def,
          Complex.conj_ofReal]
      have hHUt : H ℓ * (cayleyQ W t * U) =
          H ℓ * U + (t : ℂ) • (H ℓ * Y) + ((t ^ 2 : ℝ) : ℂ) • (H ℓ * K) + ((t ^ 3 : ℝ) : ℂ) • (H ℓ * E t) := by
        rw [hUt]
        simp only [Matrix.mul_add, Matrix.mul_smul]
      change (cayleyQ W t * U)ᴴ * H ℓ * (cayleyQ W t * U) = _
      rw [Matrix.mul_assoc, hUtH, hHUt, poly3_mul]
      simp only [A, A_of, M, N, Rem, Matrix.mul_assoc, smul_add, smul_smul]
      abel
    let B0 (ℓ : Fin 4) : Mat2 := B ℓ
    let B1 (ℓ : Fin 4) : Mat2 := tr0 (M ℓ)
    let B2 (ℓ : Fin 4) : Mat2 := tr0 (N ℓ)
    let B3 (ℓ : Fin 4) (t : ℝ) : Mat2 := tr0 (Rem ℓ t)
    have hB_exp : ∀ ℓ t,
        B_of (cayleyQ W t * U) ℓ =
          B0 ℓ + (t : ℂ) • B1 ℓ + ((t ^ 2 : ℝ) : ℂ) • B2 ℓ + ((t ^ 3 : ℝ) : ℂ) • B3 ℓ t := by
      intro ℓ t
      simp only [B_of, hA_exp ℓ t, tr0_add, tr0_smul, B0, B1, B2, B3, B, A]
    let S_rem (ℓ : Fin 4) (t : ℝ) : Mat2 :=
      (B0 ℓ * B3 ℓ t + B1 ℓ * B2 ℓ + B2 ℓ * B1 ℓ + B3 ℓ t * B0 ℓ) +
      (t : ℂ) • (B1 ℓ * B3 ℓ t + B2 ℓ * B2 ℓ + B3 ℓ t * B1 ℓ) +
      ((t ^ 2 : ℝ) : ℂ) • (B2 ℓ * B3 ℓ t + B3 ℓ t * B2 ℓ) +
      ((t ^ 3 : ℝ) : ℂ) • (B3 ℓ t * B3 ℓ t)
    let r_fun (t : ℝ) : ℝ := (1 / 2 : ℝ) * ∑ ℓ : Fin 4, (S_rem ℓ t).trace.re
    let a1 : ℝ := (1 / 2 : ℝ) * ∑ ℓ : Fin 4, (B0 ℓ * B1 ℓ + B1 ℓ * B0 ℓ).trace.re
    let a2 : ℝ := (1 / 2 : ℝ) * ∑ ℓ : Fin 4, (B0 ℓ * B2 ℓ + B1 ℓ * B1 ℓ + B2 ℓ * B0 ℓ).trace.re
    have hF_exp : ∀ t : ℝ, F (cayleyQ W t * U) = F U + a1 * t + a2 * t ^ 2 + t ^ 3 * r_fun t := by
      intro t
      have hsq : ∀ ℓ,
          (B_of (cayleyQ W t * U) ℓ * B_of (cayleyQ W t * U) ℓ).trace.re =
            (B0 ℓ * B0 ℓ).trace.re +
            t * (B0 ℓ * B1 ℓ + B1 ℓ * B0 ℓ).trace.re +
            t ^ 2 * (B0 ℓ * B2 ℓ + B1 ℓ * B1 ℓ + B2 ℓ * B0 ℓ).trace.re +
            t ^ 3 * (S_rem ℓ t).trace.re := by
        intro ℓ
        rw [hB_exp ℓ t, poly3_mul]
        simp only [S_rem, Matrix.trace_add, Matrix.trace_smul, smul_eq_mul, Complex.add_re,
          Complex.mul_re, Complex.ofReal_re, Complex.ofReal_im, zero_mul, sub_zero]
      simp only [F, hsq, Finset.sum_add_distrib, ← Finset.mul_sum, a1, a2, r_fun, B0]
      ring
    have hr_cont : Continuous r_fun := by
      have hEH_cont : ∀ i j, Continuous (fun t : ℝ => (E t)ᴴ i j) := fun i j =>
        continuous_star.comp (hE_cont j i)
      have hRem_cont : ∀ ℓ i j, Continuous (fun t : ℝ => Rem ℓ t i j) := by
        intro ℓ i j
        have hc : ∀ (X : Mat62), ∀ a b, Continuous (fun _ : ℝ => X a b) := fun _ _ _ => continuous_const
        have hHU := hc (H ℓ * U); have hHY := hc (H ℓ * Y); have hHK := hc (H ℓ * K)
        have hHE : ∀ a b, Continuous (fun t : ℝ => (H ℓ * E t) a b) := fun a b =>
          continuous_matrix_mul_entry (fun _ => H ℓ) E (fun _ _ => continuous_const) hE_cont a b
        have hUH : ∀ a b, Continuous (fun _ : ℝ => Uᴴ a b) := fun _ _ => continuous_const
        have hYH : ∀ a b, Continuous (fun _ : ℝ => Yᴴ a b) := fun _ _ => continuous_const
        have hKH : ∀ a b, Continuous (fun _ : ℝ => Kᴴ a b) := fun _ _ => continuous_const
        simp only [Rem, Matrix.add_apply, Matrix.smul_apply, smul_eq_mul]
        refine ((((continuous_matrix_mul_entry (fun t => (E t)ᴴ) (fun _ => H ℓ * U) hEH_cont hHU i j).add
            (continuous_matrix_mul_entry (fun _ => Kᴴ) (fun _ => H ℓ * Y) hKH hHY i j)).add
            (continuous_matrix_mul_entry (fun _ => Yᴴ) (fun _ => H ℓ * K) hYH hHK i j)).add
            (continuous_matrix_mul_entry (fun _ => Uᴴ) (fun t => H ℓ * E t) hUH hHE i j)).add ?_ |>.add ?_ |>.add ?_
        · exact (Complex.continuous_ofReal.comp continuous_id).mul
            (((continuous_matrix_mul_entry (fun t => (E t)ᴴ) (fun _ => H ℓ * Y) hEH_cont hHY i j).add
              (continuous_matrix_mul_entry (fun _ => Kᴴ) (fun _ => H ℓ * K) hKH hHK i j)).add
              (continuous_matrix_mul_entry (fun _ => Yᴴ) (fun t => H ℓ * E t) hYH hHE i j))
        · exact (Complex.continuous_ofReal.comp (continuous_id.pow 2)).mul
            ((continuous_matrix_mul_entry (fun t => (E t)ᴴ) (fun _ => H ℓ * K) hEH_cont hHK i j).add
              (continuous_matrix_mul_entry (fun _ => Kᴴ) (fun t => H ℓ * E t) hKH hHE i j))
        · exact (Complex.continuous_ofReal.comp (continuous_id.pow 3)).mul
            (continuous_matrix_mul_entry (fun t => (E t)ᴴ) (fun t => H ℓ * E t) hEH_cont hHE i j)
      have hB3_cont : ∀ ℓ i j, Continuous (fun t : ℝ => B3 ℓ t i j) := by
        intro ℓ i j
        simp only [B3, tr0, Matrix.sub_apply, Matrix.smul_apply, smul_eq_mul, Matrix.trace,
          Matrix.diag, Fin.sum_univ_two]
        exact (hRem_cont ℓ i j).sub
          ((continuous_const.mul ((hRem_cont ℓ 0 0).add (hRem_cont ℓ 1 1))).mul continuous_const)
      have hS_cont : ∀ ℓ i j, Continuous (fun t : ℝ => S_rem ℓ t i j) := by
        intro ℓ i j
        have hB0c : ∀ a b, Continuous (fun _ : ℝ => B0 ℓ a b) := fun _ _ => continuous_const
        have hB1c : ∀ a b, Continuous (fun _ : ℝ => B1 ℓ a b) := fun _ _ => continuous_const
        have hB2c : ∀ a b, Continuous (fun _ : ℝ => B2 ℓ a b) := fun _ _ => continuous_const
        simp only [S_rem, Matrix.add_apply, Matrix.smul_apply, smul_eq_mul]
        refine ((((continuous_matrix_mul_entry (fun _ => B0 ℓ) (B3 ℓ) hB0c (hB3_cont ℓ) i j).add
            (continuous_matrix_mul_entry (fun _ => B1 ℓ) (fun _ => B2 ℓ) hB1c hB2c i j)).add
            (continuous_matrix_mul_entry (fun _ => B2 ℓ) (fun _ => B1 ℓ) hB2c hB1c i j)).add
            (continuous_matrix_mul_entry (B3 ℓ) (fun _ => B0 ℓ) (hB3_cont ℓ) hB0c i j)).add ?_ |>.add ?_ |>.add ?_
        · exact (Complex.continuous_ofReal.comp continuous_id).mul
            (((continuous_matrix_mul_entry (fun _ => B1 ℓ) (B3 ℓ) hB1c (hB3_cont ℓ) i j).add
              (continuous_matrix_mul_entry (fun _ => B2 ℓ) (fun _ => B2 ℓ) hB2c hB2c i j)).add
              (continuous_matrix_mul_entry (B3 ℓ) (fun _ => B1 ℓ) (hB3_cont ℓ) hB1c i j))
        · exact (Complex.continuous_ofReal.comp (continuous_id.pow 2)).mul
            ((continuous_matrix_mul_entry (fun _ => B2 ℓ) (B3 ℓ) hB2c (hB3_cont ℓ) i j).add
              (continuous_matrix_mul_entry (B3 ℓ) (fun _ => B2 ℓ) (hB3_cont ℓ) hB2c i j))
        · exact (Complex.continuous_ofReal.comp (continuous_id.pow 3)).mul
            (continuous_matrix_mul_entry (B3 ℓ) (B3 ℓ) (hB3_cont ℓ) (hB3_cont ℓ) i j)
      refine continuous_const.mul (continuous_finsetSum _ fun ℓ _ => Complex.continuous_re.comp ?_)
      simp only [Matrix.trace, Matrix.diag, Fin.sum_univ_two]
      exact (hS_cont ℓ 0 0).add (hS_cont ℓ 1 1)
    have hmin_t : ∀ t : ℝ, F (cayleyQ W 0 * U) ≤ F (cayleyQ W t * U) := by
      intro t
      have h0 : cayleyQ W 0 * U = U := by
        rw [hU_t_eq 0]; simp
      rw [h0]
      apply hU_min
      change (cayleyQ W t * U)ᴴ * (cayleyQ W t * U) = 1
      rw [Matrix.conjTranspose_mul, Matrix.mul_assoc, ← Matrix.mul_assoc (cayleyQ W t)ᴴ,
        cayleyQ_unitary hW_skew t, Matrix.one_mul, hU]
    have h0_eq : F (cayleyQ W 0 * U) = F U := by rw [hU_t_eq 0]; simp
    have hpair := first_second_order_of_isMin (f := fun t => F (cayleyQ W t * U))
      (a1 := a1) (a2 := a2) (r := r_fun) hmin_t
      (fun t => by rw [h0_eq]; exact hF_exp t) hr_cont.continuousAt
    -- Simplify `a1` and `a2`!
    have ha1_eq : a1 = 2 * ∑ ℓ : Fin 4, (Yᴴ * H ℓ * U * B ℓ).trace.re := by
      have hterm : ∀ ℓ, (B0 ℓ * B1 ℓ + B1 ℓ * B0 ℓ).trace.re = 4 * (Yᴴ * H ℓ * U * B ℓ).trace.re := by
        intro ℓ
        rw [Matrix.trace_add, Matrix.trace_mul_comm (B1 ℓ) (B0 ℓ)]
        have htrB : (B0 ℓ * B1 ℓ).trace = (B ℓ * M ℓ).trace := trace_mul_tr0_of_trace_zero (hB_tr ℓ)
        have hM_tr : (B ℓ * M ℓ).trace.re = 2 * (Yᴴ * H ℓ * U * B ℓ).trace.re := by
          simp only [M, Matrix.mul_add, Matrix.trace_add, Complex.add_re]
          have h1 : (B ℓ * (Yᴴ * H ℓ * U)).trace = (Yᴴ * H ℓ * U * B ℓ).trace :=
            Matrix.trace_mul_comm _ _
          have h2 : (B ℓ * (Uᴴ * H ℓ * Y)).trace.re = (Yᴴ * H ℓ * U * B ℓ).trace.re := by
            have hconj : (B ℓ * (Uᴴ * H ℓ * Y))ᴴ = Yᴴ * H ℓ * U * B ℓ := by
              rw [Matrix.conjTranspose_mul, Matrix.conjTranspose_mul, Matrix.conjTranspose_mul,
                Matrix.conjTranspose_conjTranspose, (hB_herm ℓ).eq, (hH ℓ).eq]
              simp only [Matrix.mul_assoc]
            rw [← trace_conjTranspose_re, hconj]
          rw [h1, h2]; ring
        rw [htrB]; simp only [Complex.add_re]; linarith
      simp only [a1, hterm, ← Finset.mul_sum]; ring
    have ha2_eq : a2 =
        (1 / 2 : ℝ) * ∑ ℓ : Fin 4, (tr0 (Yᴴ * H ℓ * U + Uᴴ * H ℓ * Y) * tr0 (Yᴴ * H ℓ * U + Uᴴ * H ℓ * Y)).trace.re +
        ∑ ℓ : Fin 4, (Y * B ℓ * Yᴴ * (H ℓ - c ℓ • 1)).trace.re -
        F U * (Yᴴ * Y).trace.re := by
      have hterm : ∀ ℓ,
          (B0 ℓ * B2 ℓ + B1 ℓ * B1 ℓ + B2 ℓ * B0 ℓ).trace.re =
            (B1 ℓ * B1 ℓ).trace.re +
            2 * (Y * B ℓ * Yᴴ * (H ℓ - c ℓ • 1)).trace.re -
            (B ℓ * B ℓ).trace.re * (Yᴴ * Y).trace.re := by
        intro ℓ
        have hcyc : (B0 ℓ * B2 ℓ + B1 ℓ * B1 ℓ + B2 ℓ * B0 ℓ).trace =
            (B1 ℓ * B1 ℓ).trace + 2 * (B ℓ * N ℓ).trace := by
          rw [Matrix.trace_add, Matrix.trace_add, Matrix.trace_mul_comm (B2 ℓ) (B0 ℓ),
            trace_mul_tr0_of_trace_zero (hB_tr ℓ)]
          ring
        have hKH : Kᴴ = -((1 / 2 : ℂ) • ((Yᴴ * Y) * Uᴴ)) := by
          simp only [K, Matrix.conjTranspose_neg, Matrix.conjTranspose_smul, Matrix.conjTranspose_mul,
            Matrix.conjTranspose_conjTranspose, Complex.star_def, map_div₀, map_one, map_ofNat]
        have hBN : (B ℓ * N ℓ).trace =
            (Y * B ℓ * Yᴴ * (H ℓ - c ℓ • 1)).trace - (1 / 2 : ℂ) * (B ℓ * B ℓ).trace * (Yᴴ * Y).trace := by
          have hA_eq : A ℓ = B ℓ + c ℓ • 1 := by
            simp only [B, B_of, tr0, c, A]; abel
          have h1 : (B ℓ * (Yᴴ * H ℓ * Y)).trace = (Y * B ℓ * Yᴴ * H ℓ).trace := by
            have := Matrix.trace_mul_comm (B ℓ * Yᴴ * H ℓ) Y
            simpa only [Matrix.mul_assoc] using this
          have h2 : (B ℓ * (Kᴴ * H ℓ * U)).trace = -(1 / 2 : ℂ) * ((A ℓ * B ℓ) * (Yᴴ * Y)).trace := by
            rw [hKH]
            simp only [Matrix.mul_neg, Matrix.neg_mul, Matrix.mul_smul, Matrix.smul_mul,
              Matrix.trace_neg, Matrix.trace_smul, smul_eq_mul]
            rw [← neg_mul]
            congr 1
            have : B ℓ * (Yᴴ * Y * Uᴴ * H ℓ * U) = B ℓ * (Yᴴ * Y) * A ℓ := by
              simp only [A, A_of, Matrix.mul_assoc]
            rw [this, Matrix.trace_mul_comm, ← Matrix.mul_assoc]
          have h3 : (B ℓ * (Uᴴ * H ℓ * K)).trace = -(1 / 2 : ℂ) * ((B ℓ * A ℓ) * (Yᴴ * Y)).trace := by
            simp only [K, Matrix.mul_neg, Matrix.mul_smul, Matrix.trace_neg, Matrix.trace_smul, smul_eq_mul]
            rw [← neg_mul]
            congr 1
            have : B ℓ * (Uᴴ * H ℓ * (U * (Yᴴ * Y))) = B ℓ * A ℓ * (Yᴴ * Y) := by
              simp only [A, A_of, Matrix.mul_assoc]
            rw [this]
          have hAB : (A ℓ * B ℓ + B ℓ * A ℓ) * (Yᴴ * Y) =
              ((B ℓ * B ℓ).trace) • (Yᴴ * Y) + (2 * c ℓ) • (B ℓ * (Yᴴ * Y)) := by
            rw [hA_eq]
            have hsqB := herm_traceless_sq (hB_herm ℓ) (hB_tr ℓ)
            have hsum : (B ℓ + c ℓ • 1) * B ℓ + B ℓ * (B ℓ + c ℓ • 1) =
                (B ℓ * B ℓ).trace • (1 : Mat2) + (2 * c ℓ) • B ℓ := by
              simp only [Matrix.add_mul, Matrix.mul_add, Matrix.smul_mul, Matrix.mul_smul,
                Matrix.one_mul, Matrix.mul_one]
              conv_lhs => rw [hsqB]
              ext i j
              simp only [Matrix.add_apply, Matrix.smul_apply, smul_eq_mul]
              ring
            rw [hsum, Matrix.add_mul, Matrix.smul_mul, Matrix.smul_mul, Matrix.one_mul]
          have h4 : (B ℓ * (Yᴴ * Y)).trace = (Y * B ℓ * Yᴴ).trace := by
            have := Matrix.trace_mul_comm (B ℓ * Yᴴ) Y
            simpa only [Matrix.mul_assoc] using this
          simp only [N, Matrix.mul_add, Matrix.trace_add, h1, h2, h3]
          have hcomb : -(1 / 2 : ℂ) * ((A ℓ * B ℓ) * (Yᴴ * Y)).trace +
              -(1 / 2 : ℂ) * ((B ℓ * A ℓ) * (Yᴴ * Y)).trace =
              -(1 / 2 : ℂ) * (((A ℓ * B ℓ + B ℓ * A ℓ) * (Yᴴ * Y))).trace := by
            rw [Matrix.add_mul, Matrix.trace_add]; ring
          rw [add_assoc, hcomb, hAB, Matrix.trace_add, Matrix.trace_smul, Matrix.trace_smul,
            smul_eq_mul, smul_eq_mul, h4]
          simp only [Matrix.mul_sub, Matrix.mul_smul, Matrix.mul_one, Matrix.trace_sub,
            Matrix.trace_smul, smul_eq_mul]
          ring
        have hBB_im : (B ℓ * B ℓ).trace.im = 0 := by
          have hre := congrArg Complex.im (show ((B ℓ * B ℓ)ᴴ).trace = (B ℓ * B ℓ).trace by
            rw [Matrix.conjTranspose_mul, (hB_herm ℓ).eq])
          have hconj : ((B ℓ * B ℓ)ᴴ).trace.im = -(B ℓ * B ℓ).trace.im := by
            simp only [Matrix.trace, Matrix.diag, Matrix.conjTranspose_apply, Complex.im_sum,
              Complex.star_def, Complex.conj_im, Finset.sum_neg_distrib]
          linarith
        have hYY_im : (Yᴴ * Y).trace.im = 0 := by
          have hre := congrArg Complex.im (show ((Yᴴ * Y)ᴴ).trace = (Yᴴ * Y).trace by
            rw [Matrix.conjTranspose_mul, Matrix.conjTranspose_conjTranspose])
          have hconj : ((Yᴴ * Y)ᴴ).trace.im = -(Yᴴ * Y).trace.im := by
            simp only [Matrix.trace, Matrix.diag, Matrix.conjTranspose_apply, Complex.im_sum,
              Complex.star_def, Complex.conj_im, Finset.sum_neg_distrib]
          linarith
        rw [hcyc, hBN]
        simp only [Complex.add_re, Complex.sub_re, Complex.mul_re,
          Complex.re_ofNat, Complex.im_ofNat, Complex.one_re, Complex.one_im,
          Complex.div_ofNat_re, Complex.div_ofNat_im, hBB_im, hYY_im]
        ring
      simp only [a2, hterm, Finset.sum_sub_distrib, Finset.sum_add_distrib, ← Finset.mul_sum,
        ← Finset.sum_mul, F, B, B1, M]
      ring
    exact ⟨ha1_eq ▸ hpair.1, ha2_eq ▸ hpair.2⟩
  -- Step 1 consequence: `∑ ℓ, T ℓ * B ℓ = 0`!
  have hsum_TB : ∑ ℓ : Fin 4, T ℓ * B ℓ = 0 := by
    let S : Mat62 := ∑ ℓ : Fin 4, H ℓ * U * B ℓ
    let Ys : Mat62 := Pperp * S
    have hUYs : Uᴴ * Ys = 0 := by
      simp only [Ys, ← Matrix.mul_assoc, hU_Pperp, Matrix.zero_mul]
    have h1 := (hopt Ys hUYs).1
    have hEq : ∑ ℓ : Fin 4, (Ysᴴ * H ℓ * U * B ℓ).trace.re = (Ysᴴ * Ys).trace.re := by
      have hsum_mat : ∑ ℓ : Fin 4, Ysᴴ * H ℓ * U * B ℓ = Ysᴴ * S := by
        simp only [S, Matrix.mul_sum, Matrix.mul_assoc]
      have hre_sum : ∑ ℓ : Fin 4, (Ysᴴ * H ℓ * U * B ℓ).trace.re = (Ysᴴ * S).trace.re := by
        rw [← hsum_mat, Matrix.trace_sum, Complex.re_sum]
      rw [hre_sum]
      congr 2
      calc Ysᴴ * S = (Pperp * S)ᴴ * S := rfl
        _ = Sᴴ * Pperpᴴ * S := by rw [Matrix.conjTranspose_mul]
        _ = Sᴴ * Pperp * S := by rw [hPperp_herm]
        _ = Sᴴ * (Pperp * Pperp) * S := by rw [hPperp_idem]
        _ = (Sᴴ * Pperpᴴ) * (Pperp * S) := by rw [hPperp_herm]; simp only [Matrix.mul_assoc]
        _ = Ysᴴ * Ys := by rw [← Matrix.conjTranspose_mul]
    rw [hEq] at h1
    have hYs0 : Ys = 0 := eq_zero_of_trace_conjTranspose_mul_self_re_eq_zero (by linarith)
    have hTS : ∑ ℓ : Fin 4, T ℓ * B ℓ = Ys := by
      simp only [Ys, S, T, Matrix.mul_sum, Matrix.mul_assoc]
    rw [hTS, hYs0]
  -- Step 3: Build real-linear map `Phi : SpaceY →ₗ[ℝ] (Fin 4 → Fin 4 → ℝ)` and show `ker Phi ≠ ⊥`!
  let projU : Mat62 →ₗ[ℝ] Mat2 :=
    { toFun := fun Y => Uᴴ * Y
      map_add' := fun X Y => Matrix.mul_add _ _ _
      map_smul' := fun r X => by
        change Uᴴ * ((r : ℂ) • X) = (r : ℂ) • (Uᴴ * X)
        exact Matrix.mul_smul _ _ _ }
  let SpaceY : Submodule ℝ Mat62 := LinearMap.ker projU
  have hdim_SpaceY : 16 ≤ Module.finrank ℝ SpaceY := by
    have hMat62 : Module.finrank ℝ Mat62 = 24 := by
      change Module.finrank ℝ (Fin 6 → Fin 2 → ℂ) = 24
      simp [Module.finrank_pi_fintype, Complex.finrank_real_complex]
    have hMat2 : Module.finrank ℝ Mat2 = 8 := by
      change Module.finrank ℝ (Fin 2 → Fin 2 → ℂ) = 8
      simp [Module.finrank_pi_fintype, Complex.finrank_real_complex]
    have hrn := LinearMap.finrank_range_add_finrank_ker projU
    change Module.finrank ℝ (LinearMap.range projU) + Module.finrank ℝ SpaceY = Module.finrank ℝ Mat62 at hrn
    have hle : Module.finrank ℝ (LinearMap.range projU) ≤ 8 := hMat2 ▸ Submodule.finrank_le _
    omega
  let Phi : SpaceY →ₗ[ℝ] (Fin 4 → Fin 4 → ℝ) :=
    { toFun := fun Y ℓ r => ((iQuatBasis r)ᴴ * (Y.1ᴴ * T ℓ)).trace.re
      map_add' := fun X Y => by
        funext ℓ r
        simp only [Submodule.coe_add, Matrix.conjTranspose_add, Matrix.add_mul, Matrix.mul_add,
          Matrix.trace_add, Complex.add_re, Pi.add_apply]
      map_smul' := fun a X => by
        funext ℓ r
        have hsm : (a • X).1ᴴ = (a : ℂ) • X.1ᴴ := by
          change ((a : ℂ) • X.1)ᴴ = (a : ℂ) • X.1ᴴ
          rw [Matrix.conjTranspose_smul]; simp
        simp only [hsm, Matrix.smul_mul, Matrix.mul_smul, Matrix.trace_smul, smul_eq_mul,
          Complex.mul_re, Complex.ofReal_re, Complex.ofReal_im, zero_mul, sub_zero,
          Pi.smul_apply, RingHom.id_apply] }
  let DualMap : (Fin 4 → ℝ) →ₗ[ℝ] (Fin 4 → Fin 4 → ℝ) :=
    { toFun := fun α ℓ r => ∑ s : Fin 4, ((1 / 2 : ℝ) * ((iQuatBasis r)ᴴ * ((quatBasis s)ᴴ * B ℓ)).trace.re) * α s
      map_add' := fun α β => by
        funext ℓ r; simp only [Pi.add_apply, mul_add, Finset.sum_add_distrib]
      map_smul' := fun a α => by
        funext ℓ r; simp only [Pi.smul_apply, smul_eq_mul, RingHom.id_apply, Finset.mul_sum]
        refine Finset.sum_congr rfl fun s _ => by ring }
  have hDual_inj : Function.Injective DualMap := by
    rw [injective_iff_map_eq_zero]
    intro α hα
    let X : Mat2 := ∑ s : Fin 4, (α s : ℂ) • quatBasis s
    have hXB_iQuat : isIQuat (Xᴴ * B ℓ₀) := by
      have hX_exp : Xᴴ * B ℓ₀ = ∑ s : Fin 4, (α s : ℂ) • ((quatBasis s)ᴴ * B ℓ₀) := by
        simp only [X, Matrix.conjTranspose_sum, Matrix.conjTranspose_smul, Complex.star_def,
          Complex.conj_ofReal, Matrix.sum_mul, Matrix.smul_mul]
      rw [hX_exp]
      constructor
      · simp only [Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul, star_sum, star_mul,
          Complex.star_def, Complex.conj_ofReal, ← Finset.sum_neg_distrib]
        refine Finset.sum_congr rfl fun s _ => ?_
        have hs := (isIQuat_quatBasis_conj_mul_herm_traceless s (hB_herm ℓ₀) (hB_tr ℓ₀)).1
        rw [hs, Complex.star_def]; ring
      · simp only [Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul, star_sum, star_mul,
          Complex.star_def, Complex.conj_ofReal]
        refine Finset.sum_congr rfl fun s _ => ?_
        have hs := (isIQuat_quatBasis_conj_mul_herm_traceless s (hB_herm ℓ₀) (hB_tr ℓ₀)).2
        rw [hs, Complex.star_def]; ring
    have hcoord0 : ∀ r : Fin 4, ((iQuatBasis r)ᴴ * (Xᴴ * B ℓ₀)).trace.re = 0 := by
      intro r
      have hαr := congrFun (congrFun hα ℓ₀) r
      simp only [DualMap, LinearMap.coe_mk, AddHom.coe_mk, Pi.zero_apply] at hαr
      have hsum : ((iQuatBasis r)ᴴ * (Xᴴ * B ℓ₀)).trace.re =
          ∑ s : Fin 4, ((iQuatBasis r)ᴴ * ((quatBasis s)ᴴ * B ℓ₀)).trace.re * α s := by
        have hX_exp : (iQuatBasis r)ᴴ * (Xᴴ * B ℓ₀) =
            ∑ s : Fin 4, (α s : ℂ) • ((iQuatBasis r)ᴴ * ((quatBasis s)ᴴ * B ℓ₀)) := by
          simp only [X, Matrix.conjTranspose_sum, Matrix.conjTranspose_smul, Complex.star_def,
            Complex.conj_ofReal, Matrix.sum_mul, Matrix.mul_sum, Matrix.smul_mul, Matrix.mul_smul]
        rw [hX_exp, Matrix.trace_sum, Complex.re_sum]
        refine Finset.sum_congr rfl fun s _ => ?_
        simp only [Matrix.trace_smul, smul_eq_mul, Complex.mul_re, Complex.ofReal_re,
          Complex.ofReal_im, zero_mul, sub_zero, mul_comm]
      rw [hsum]
      have hhalf : (1 / 2 : ℝ) * ∑ s : Fin 4, ((iQuatBasis r)ᴴ * ((quatBasis s)ᴴ * B ℓ₀)).trace.re * α s = 0 := by
        rw [Finset.mul_sum]
        convert hαr using 1
        refine Finset.sum_congr rfl fun s _ => by ring
      linarith
    have hXB0 : Xᴴ * B ℓ₀ = 0 := by
      rw [expand_iQuat hXB_iQuat]
      simp [hcoord0]
    have hX0 : X = 0 := by
      have hsq : Xᴴ * (B ℓ₀ * B ℓ₀) = 0 := by
        rw [← Matrix.mul_assoc, hXB0, Matrix.zero_mul]
      rw [herm_traceless_sq (hB_herm ℓ₀) (hB_tr ℓ₀), Matrix.mul_smul, Matrix.mul_one] at hsq
      have htr_ne : (1 / 2 : ℂ) * (B ℓ₀ * B ℓ₀).trace ≠ 0 := by
        intro h0
        have htr0 : (B ℓ₀ * B ℓ₀).trace = 0 := by
          rcases mul_eq_zero.mp h0 with h1 | h2
          · norm_num at h1
          · exact h2
        have hre0 : ((B ℓ₀)ᴴ * B ℓ₀).trace.re = 0 := by
          rw [(hB_herm ℓ₀).eq, htr0]; simp
        exact hBℓ₀_ne (eq_zero_of_trace_conjTranspose_mul_self_re_eq_zero hre0)
      have hXH0 : Xᴴ = 0 := (smul_eq_zero.mp hsq).resolve_left htr_ne
      simpa using congrArg Matrix.conjTranspose hXH0
    funext s
    exact quatBasis_linear_indep α hX0 s
  -- Orthogonality: `range DualMap` and `range Phi` are orthogonal in `Fin 4 → Fin 4 → ℝ`!
  have horth_ranges : LinearMap.range DualMap ⊓ LinearMap.range Phi = ⊥ := by
    rw [eq_bot_iff]
    rintro w ⟨⟨α, rfl⟩, ⟨Y, hY⟩⟩
    rw [Submodule.mem_bot]
    have hdot : ∑ ℓ : Fin 4, ∑ r : Fin 4, DualMap α ℓ r * Phi Y ℓ r = 0 := by
      have hstep : ∀ s : Fin 4,
          ∑ ℓ : Fin 4, ∑ r : Fin 4,
            ((1 / 2 : ℝ) * ((iQuatBasis r)ᴴ * ((quatBasis s)ᴴ * B ℓ)).trace.re) *
            ((iQuatBasis r)ᴴ * (Y.1ᴴ * T ℓ)).trace.re = 0 := by
        intro s
        have hℓ : ∀ ℓ : Fin 4,
            ∑ r : Fin 4,
              ((1 / 2 : ℝ) * ((iQuatBasis r)ᴴ * ((quatBasis s)ᴴ * B ℓ)).trace.re) *
              ((iQuatBasis r)ᴴ * (Y.1ᴴ * T ℓ)).trace.re =
            (quatBasis s * Y.1ᴴ * T ℓ * B ℓ).trace.re := by
          intro ℓ
          have hexp := expand_iQuat (isIQuat_quatBasis_conj_mul_herm_traceless s (hB_herm ℓ) (hB_tr ℓ))
          have h1 : (((quatBasis s)ᴴ * B ℓ)ᴴ * (Y.1ᴴ * T ℓ)).trace.re =
              ∑ r : Fin 4,
                ((1 / 2 : ℝ) * ((iQuatBasis r)ᴴ * ((quatBasis s)ᴴ * B ℓ)).trace.re) *
                ((iQuatBasis r)ᴴ * (Y.1ᴴ * T ℓ)).trace.re := by
            conv_lhs => rw [hexp]
            simp only [Matrix.conjTranspose_sum, Matrix.conjTranspose_smul, Complex.star_def,
              Complex.conj_ofReal, Matrix.sum_mul, Matrix.smul_mul, Matrix.trace_sum,
              Matrix.trace_smul, smul_eq_mul, Complex.re_sum, Complex.mul_re, Complex.ofReal_re,
              Complex.ofReal_im, zero_mul, sub_zero]
          rw [← h1]
          congr 1
          rw [Matrix.conjTranspose_mul, Matrix.conjTranspose_conjTranspose, (hB_herm ℓ).eq]
          have hcyc := Matrix.trace_mul_comm (B ℓ) (quatBasis s * (Y.1ᴴ * T ℓ))
          simpa only [Matrix.mul_assoc] using hcyc
        simp only [hℓ]
        have hsum_mat : ∑ ℓ : Fin 4, quatBasis s * Y.1ᴴ * T ℓ * B ℓ =
            quatBasis s * Y.1ᴴ * ∑ ℓ : Fin 4, T ℓ * B ℓ := by
          simp only [Matrix.mul_sum, Matrix.mul_assoc]
        rw [← Complex.re_sum, ← Matrix.trace_sum, hsum_mat, hsum_TB, Matrix.mul_zero,
          Matrix.trace_zero, Complex.zero_re]
      have hcomm : ∑ ℓ : Fin 4, ∑ r : Fin 4, DualMap α ℓ r * Phi Y ℓ r =
          ∑ s : Fin 4, α s * ∑ ℓ : Fin 4, ∑ r : Fin 4,
            ((1 / 2 : ℝ) * ((iQuatBasis r)ᴴ * ((quatBasis s)ᴴ * B ℓ)).trace.re) *
            ((iQuatBasis r)ᴴ * (Y.1ᴴ * T ℓ)).trace.re := by
        simp only [DualMap, Phi, LinearMap.coe_mk, AddHom.coe_mk, Finset.sum_mul, Finset.mul_sum]
        rw [Finset.sum_comm]
        trans ∑ ℓ : Fin 4, ∑ s : Fin 4, ∑ r : Fin 4,
            α s * (((1 / 2 : ℝ) * ((iQuatBasis r)ᴴ * ((quatBasis s)ᴴ * B ℓ)).trace.re) *
              ((iQuatBasis r)ᴴ * (Y.1ᴴ * T ℓ)).trace.re)
        · rw [Finset.sum_comm]; refine Finset.sum_congr rfl fun ℓ _ => ?_
          rw [Finset.sum_comm]; refine Finset.sum_congr rfl fun s _ =>
            Finset.sum_congr rfl fun r _ => by ring
        · rw [Finset.sum_comm]
      rw [hcomm]
      simp only [hstep, mul_zero, Finset.sum_const_zero]
    rw [hY] at hdot
    funext ℓ r
    have h1 : ∑ r' : Fin 4, DualMap α ℓ r' * DualMap α ℓ r' = 0 := by
      have hle := Finset.single_le_sum
        (f := fun l : Fin 4 => ∑ s : Fin 4, DualMap α l s * DualMap α l s)
        (fun l _ => Finset.sum_nonneg fun s _ => mul_self_nonneg (DualMap α l s))
        (Finset.mem_univ ℓ)
      have hge := Finset.sum_nonneg (s := Finset.univ) fun s _ => mul_self_nonneg (DualMap α ℓ s)
      linarith
    have h2 : DualMap α ℓ r * DualMap α ℓ r = 0 := by
      have hle := Finset.single_le_sum
        (f := fun s : Fin 4 => DualMap α ℓ s * DualMap α ℓ s)
        (fun s _ => mul_self_nonneg (DualMap α ℓ s)) (Finset.mem_univ r)
      linarith [mul_self_nonneg (DualMap α ℓ r)]
    exact mul_self_eq_zero.mp h2
  have hker_pos : 0 < Module.finrank ℝ (LinearMap.ker Phi) := by
    have hdim_dual : Module.finrank ℝ (LinearMap.range DualMap) = 4 := by
      rw [LinearMap.finrank_range_of_inj hDual_inj]; simp
    have hdim_cod : Module.finrank ℝ (Fin 4 → Fin 4 → ℝ) = 16 := by
      simp [Module.finrank_pi_fintype]
    have hsup := Submodule.finrank_sup_add_finrank_inf_eq (LinearMap.range DualMap) (LinearMap.range Phi)
    rw [horth_ranges, finrank_bot, add_zero] at hsup
    have hle_sup : Module.finrank ℝ ↥(LinearMap.range DualMap ⊔ LinearMap.range Phi) ≤ 16 :=
      hdim_cod ▸ Submodule.finrank_le _
    have hrange_le : Module.finrank ℝ (LinearMap.range Phi) ≤ 12 := by omega
    have hrn := LinearMap.finrank_range_add_finrank_ker Phi
    omega
  have hker_ne : LinearMap.ker Phi ≠ ⊥ := fun h => by
    rw [h, finrank_bot] at hker_pos; exact lt_irrefl 0 hker_pos
  obtain ⟨Y0_sub, hY0_ker, hY0_ne_sub⟩ := Submodule.exists_mem_ne_zero_of_ne_bot hker_ne
  let Y0 : Mat62 := Y0_sub.1
  have hUY0 : Uᴴ * Y0 = 0 := Y0_sub.2
  have hY0_ne : Y0 ≠ 0 := fun h => hY0_ne_sub (Subtype.ext h)
  have hY0_norm_pos : 0 < (Y0ᴴ * Y0).trace.re := by
    have hge := trace_conjTranspose_mul_self_re_nonneg Y0
    exact lt_of_le_of_ne hge (fun h => hY0_ne (eq_zero_of_trace_conjTranspose_mul_self_re_eq_zero h.symm))
  have hY0T_quat : ∀ ℓ : Fin 4, isQuat (Y0ᴴ * T ℓ) := by
    intro ℓ
    rw [isQuat_iff_orth_iQuat]
    intro r
    have h0 := congrFun (congrFun (LinearMap.mem_ker.mp hY0_ker) ℓ) r
    simpa [Phi, Y0] using h0
  -- Step 4: Evaluate the 2nd-order inequality at `Y0 * quatBasis r` for `r = 0,1,2,3` and sum!
  have hineq_r : ∀ r : Fin 4,
      0 ≤ ∑ ℓ : Fin 4, (Y0 * (quatBasis r * B ℓ * (quatBasis r)ᴴ) * Y0ᴴ * (H ℓ - c ℓ • 1)).trace.re -
          F U * (Y0ᴴ * Y0).trace.re := by
    intro r
    let Yr : Mat62 := Y0 * quatBasis r
    have hUYr : Uᴴ * Yr = 0 := by
      simp only [Yr, ← Matrix.mul_assoc, hUY0, Matrix.zero_mul]
    have h2 := (hopt Yr hUYr).2
    -- `Pperp * Yr = Yr` since `Uᴴ * Yr = 0`!
    have hPperp_Yr : Pperp * Yr = Yr := by
      simp only [Pperp, Matrix.sub_mul, Matrix.one_mul, Matrix.mul_assoc, hUYr, Matrix.mul_zero, sub_zero]
    -- Show `tr0 (Yrᴴ * H ℓ * U + Uᴴ * H ℓ * Yr) = 0`!
    have htr0_zero : ∀ ℓ : Fin 4, tr0 (Yrᴴ * H ℓ * U + Uᴴ * H ℓ * Yr) = 0 := by
      intro ℓ
      have hM_eq : Yrᴴ * H ℓ * U = (quatBasis r)ᴴ * (Y0ᴴ * T ℓ) := by
        calc Yrᴴ * H ℓ * U = (Pperp * Yr)ᴴ * H ℓ * U := by rw [hPperp_Yr]
          _ = Yrᴴ * Pperpᴴ * H ℓ * U := by rw [Matrix.conjTranspose_mul]
          _ = Yrᴴ * Pperp * H ℓ * U := by rw [hPperp_herm]
          _ = (quatBasis r)ᴴ * (Y0ᴴ * T ℓ) := by
              simp only [Yr, T, Matrix.conjTranspose_mul, Matrix.mul_assoc]
      have hMH_eq : Uᴴ * H ℓ * Yr = (Yrᴴ * H ℓ * U)ᴴ := by
        rw [Matrix.conjTranspose_mul, Matrix.conjTranspose_mul, Matrix.conjTranspose_conjTranspose,
          (hH ℓ).eq, Matrix.mul_assoc]
      rw [hMH_eq, hM_eq]
      exact tr0_add_conjTranspose_eq_zero_of_isQuat (isQuat_quatBasis_conj_mul r (hY0T_quat ℓ))
    have hnorm_Yr : (Yrᴴ * Yr).trace.re = (Y0ᴴ * Y0).trace.re := by
      congr 1
      calc (Yrᴴ * Yr).trace = ((quatBasis r)ᴴ * Y0ᴴ * (Y0 * quatBasis r)).trace := by
            simp only [Yr, Matrix.conjTranspose_mul]
        _ = (quatBasis r * ((quatBasis r)ᴴ * (Y0ᴴ * Y0))).trace := by
            have := Matrix.trace_mul_comm ((quatBasis r)ᴴ * (Y0ᴴ * Y0)) (quatBasis r)
            simpa only [Matrix.mul_assoc] using this
        _ = (Y0ᴴ * Y0).trace := by
            rw [← Matrix.mul_assoc, (quatBasis_unitary r).2, Matrix.one_mul]
    have hquad_Yr : ∀ ℓ : Fin 4,
        Yr * B ℓ * Yrᴴ * (H ℓ - c ℓ • 1) =
        Y0 * (quatBasis r * B ℓ * (quatBasis r)ᴴ) * Y0ᴴ * (H ℓ - c ℓ • 1) := by
      intro ℓ
      simp only [Yr, Matrix.conjTranspose_mul, Matrix.mul_assoc]
    simp only [htr0_zero, Matrix.trace_zero, Complex.zero_re, Finset.sum_const_zero,
      mul_zero, zero_add, hnorm_Yr, hquad_Yr] at h2
    exact h2
  have hsum_ineq : 0 ≤ ∑ r : Fin 4,
      (∑ ℓ : Fin 4, (Y0 * (quatBasis r * B ℓ * (quatBasis r)ᴴ) * Y0ᴴ * (H ℓ - c ℓ • 1)).trace.re -
        F U * (Y0ᴴ * Y0).trace.re) :=
    Finset.sum_nonneg fun r _ => hineq_r r
  rw [Finset.sum_sub_distrib, Finset.sum_comm] at hsum_ineq
  have hfirst_zero : ∑ ℓ : Fin 4, ∑ r : Fin 4,
      (Y0 * (quatBasis r * B ℓ * (quatBasis r)ᴴ) * Y0ᴴ * (H ℓ - c ℓ • 1)).trace.re = 0 := by
    refine Finset.sum_eq_zero fun ℓ _ => ?_
    rw [← Complex.re_sum, ← Matrix.trace_sum]
    have hsum_m : ∑ r : Fin 4, Y0 * (quatBasis r * B ℓ * (quatBasis r)ᴴ) * Y0ᴴ * (H ℓ - c ℓ • 1) =
        Y0 * (∑ r : Fin 4, quatBasis r * B ℓ * (quatBasis r)ᴴ) * Y0ᴴ * (H ℓ - c ℓ • 1) := by
      simp only [Matrix.mul_sum, Matrix.sum_mul]
    rw [hsum_m, quatBasis_sum_conj (hB_tr ℓ), Matrix.mul_zero, Matrix.zero_mul, Matrix.zero_mul,
      Matrix.trace_zero, Complex.zero_re]
  rw [hfirst_zero, Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul,
    Nat.cast_ofNat] at hsum_ineq
  have hpos_prod : 0 < (4 : ℝ) * (F U * (Y0ᴴ * Y0).trace.re) := by positivity
  linarith

end Internal

end PC000273

open PC000273 in
theorem twoErrorCodeInDimensionSix
    (errors : ErrorSpace) (h_dim : Module.finrank ℂ errors = 2) :
    ∃ P : Operator,
      P.conjTranspose = P ∧ P * P = P ∧ P.rank = 2 ∧ Corrects errors P := by
  open scoped Matrix in
  -- Extract a basis `{A, B}` of `errors`
  let b : Module.Basis (Fin 2) ℂ errors := Module.finBasisOfFinrankEq ℂ errors h_dim
  let A : Operator := (b 0).1
  let B : Operator := (b 1).1
  let H : Fin 4 → Operator := ![Aᴴ * A, Bᴴ * B, Aᴴ * B + Bᴴ * A, Complex.I • (Aᴴ * B - Bᴴ * A)]
  have hH : ∀ ℓ : Fin 4, (H ℓ).IsHermitian := by
    intro ℓ
    fin_cases ℓ
    · change (Aᴴ * A)ᴴ = Aᴴ * A; simp
    · change (Bᴴ * B)ᴴ = Bᴴ * B; simp
    · change (Aᴴ * B + Bᴴ * A)ᴴ = Aᴴ * B + Bᴴ * A
      simp [Matrix.conjTranspose_add, add_comm]
    · change (Complex.I • (Aᴴ * B - Bᴴ * A))ᴴ = Complex.I • (Aᴴ * B - Bᴴ * A)
      simp only [Matrix.conjTranspose_smul, Matrix.conjTranspose_sub, Matrix.conjTranspose_mul,
        Matrix.conjTranspose_conjTranspose, Complex.star_def, Complex.conj_I, neg_smul]
      rw [← smul_neg, neg_sub]
  obtain ⟨U, hU, hcomp⟩ := PC000273.Internal.exists_rankTwo_scalar_compression H hH
  let P : Operator := U * Uᴴ
  have hP_herm : P.conjTranspose = P := by
    simp [P]
  have hP_idem : P * P = P := by
    simp only [P, Matrix.mul_assoc]
    rw [← Matrix.mul_assoc Uᴴ U Uᴴ, hU, Matrix.one_mul]
  have hP_rank : P.rank = 2 := by
    unfold Matrix.rank
    have hrange : LinearMap.range P.mulVecLin = LinearMap.range U.mulVecLin := by
      ext x; simp only [LinearMap.mem_range, Matrix.mulVecLin_apply]
      constructor
      · rintro ⟨y, rfl⟩
        exact ⟨Uᴴ *ᵥ y, by simp only [P, Matrix.mulVec_mulVec]⟩
      · rintro ⟨y, rfl⟩
        refine ⟨U *ᵥ y, ?_⟩
        simp only [P, Matrix.mulVec_mulVec, Matrix.mul_assoc]
        rw [hU, Matrix.mul_one]
    have hinj : Function.Injective U.mulVecLin := by
      intro x y hxy
      have h1 : Uᴴ *ᵥ (U *ᵥ x) = Uᴴ *ᵥ (U *ᵥ y) := congrArg (fun v => Uᴴ *ᵥ v) hxy
      simpa only [Matrix.mulVec_mulVec, hU, Matrix.one_mulVec] using h1
    rw [hrange, LinearMap.finrank_range_of_inj hinj]
    simp
  have hPH : ∀ ℓ : Fin 4, ∃ c : ℂ, P * H ℓ * P = c • P := by
    intro ℓ
    rcases hcomp ℓ with ⟨c, hc⟩
    refine ⟨c, ?_⟩
    calc P * H ℓ * P = U * (Uᴴ * H ℓ * U) * Uᴴ := by simp only [P, Matrix.mul_assoc]
      _ = U * (c • (1 : PC000273.Internal.Mat2)) * Uᴴ := by rw [hc]
      _ = c • P := by simp only [P, Matrix.mul_smul, Matrix.smul_mul, Matrix.mul_one]
  rcases hPH 0 with ⟨c00, hc00⟩
  rcases hPH 1 with ⟨c11, hc11⟩
  rcases hPH 2 with ⟨c2, hc2⟩
  rcases hPH 3 with ⟨c3, hc3⟩
  have hPAA : P * Aᴴ * A * P = c00 • P := by simpa [H, Matrix.mul_assoc] using hc00
  have hPBB : P * Bᴴ * B * P = c11 • P := by simpa [H, Matrix.mul_assoc] using hc11
  have hPAB : P * Aᴴ * B * P = ((1 / 2 : ℂ) * (c2 - Complex.I * c3)) • P := by
    have hAB : Aᴴ * B = (1 / 2 : ℂ) • (H 2 - Complex.I • H 3) := by
      have hH2 : H 2 = Aᴴ * B + Bᴴ * A := rfl
      have hH3 : H 3 = Complex.I • (Aᴴ * B - Bᴴ * A) := rfl
      rw [hH2, hH3]
      ext i j; simp only [Matrix.add_apply, Matrix.sub_apply, Matrix.smul_apply, smul_eq_mul]
      ring_nf; rw [Complex.I_sq]; ring
    calc P * Aᴴ * B * P = P * (Aᴴ * B) * P := by simp only [Matrix.mul_assoc]
      _ = P * ((1 / 2 : ℂ) • (H 2 - Complex.I • H 3)) * P := by rw [hAB]
      _ = (1 / 2 : ℂ) • (P * H 2 * P - Complex.I • (P * H 3 * P)) := by
          simp only [Matrix.mul_smul, Matrix.smul_mul, Matrix.mul_sub, Matrix.sub_mul]
      _ = (1 / 2 : ℂ) • (c2 • P - Complex.I • (c3 • P)) := by rw [hc2, hc3]
      _ = ((1 / 2 : ℂ) * (c2 - Complex.I * c3)) • P := by
          rw [smul_smul, ← sub_smul, smul_smul]
  have hPBA : P * Bᴴ * A * P = ((1 / 2 : ℂ) * (c2 + Complex.I * c3)) • P := by
    have hBA : Bᴴ * A = (1 / 2 : ℂ) • (H 2 + Complex.I • H 3) := by
      have hH2 : H 2 = Aᴴ * B + Bᴴ * A := rfl
      have hH3 : H 3 = Complex.I • (Aᴴ * B - Bᴴ * A) := rfl
      rw [hH2, hH3]
      ext i j; simp only [Matrix.add_apply, Matrix.sub_apply, Matrix.smul_apply, smul_eq_mul]
      ring_nf; rw [Complex.I_sq]; ring
    calc P * Bᴴ * A * P = P * (Bᴴ * A) * P := by simp only [Matrix.mul_assoc]
      _ = P * ((1 / 2 : ℂ) • (H 2 + Complex.I • H 3)) * P := by rw [hBA]
      _ = (1 / 2 : ℂ) • (P * H 2 * P + Complex.I • (P * H 3 * P)) := by
          simp only [Matrix.mul_smul, Matrix.smul_mul, Matrix.mul_add, Matrix.add_mul]
      _ = (1 / 2 : ℂ) • (c2 • P + Complex.I • (c3 • P)) := by rw [hc2, hc3]
      _ = ((1 / 2 : ℂ) * (c2 + Complex.I * c3)) • P := by
          rw [smul_smul, ← add_smul, smul_smul]
  refine ⟨P, hP_herm, hP_idem, hP_rank, ?_⟩
  intro X hX Y hY
  have hX_eq : X = (b.repr ⟨X, hX⟩ 0) • A + (b.repr ⟨X, hX⟩ 1) • B := by
    have h := b.sum_repr ⟨X, hX⟩
    have hval := congrArg Subtype.val h
    simpa only [Fin.sum_univ_two, Submodule.coe_add, Submodule.coe_smul] using hval.symm
  have hY_eq : Y = (b.repr ⟨Y, hY⟩ 0) • A + (b.repr ⟨Y, hY⟩ 1) • B := by
    have h := b.sum_repr ⟨Y, hY⟩
    have hval := congrArg Subtype.val h
    simpa only [Fin.sum_univ_two, Submodule.coe_add, Submodule.coe_smul] using hval.symm
  set x0 := b.repr ⟨X, hX⟩ 0; set x1 := b.repr ⟨X, hX⟩ 1
  set y0 := b.repr ⟨Y, hY⟩ 0; set y1 := b.repr ⟨Y, hY⟩ 1
  refine ⟨star x0 * y0 * c00 + star x0 * y1 * ((1 / 2 : ℂ) * (c2 - Complex.I * c3)) +
          star x1 * y0 * ((1 / 2 : ℂ) * (c2 + Complex.I * c3)) + star x1 * y1 * c11, ?_⟩
  rw [hX_eq, hY_eq]
  simp only [Matrix.conjTranspose_add, Matrix.conjTranspose_smul, Matrix.mul_add, Matrix.add_mul,
    Matrix.mul_smul, Matrix.smul_mul, hPAA, hPAB, hPBA, hPBB, smul_smul]
  simp only [smul_smul, ← add_smul]
  congr 1; ring
