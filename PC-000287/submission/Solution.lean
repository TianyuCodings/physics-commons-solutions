import Mathlib

open scoped BigOperators ComplexOrder Kronecker Matrix

namespace PC000287

noncomputable section

abbrev Op (ι : Type) := Matrix ι ι ℂ

def IsDensity {ι : Type} [Fintype ι] (ρ : Op ι) : Prop :=
  ρ.PosSemidef ∧ ρ.trace = 1

def gibbsState {ι : Type} [Fintype ι] [DecidableEq ι] (β : ℝ) (H : Op ι) : Op ι :=
  let weight := NormedSpace.exp (-(β : ℂ) • H)
  weight.trace⁻¹ • weight

def krausChannel {ι κ : Type} [Fintype ι] [Fintype κ]
    (K : κ → Op ι) (ρ : Op ι) : Op ι :=
  ∑ k, K k * ρ * (K k)ᴴ

def IsTracePreserving {ι κ : Type} [Fintype ι] [DecidableEq ι] [Fintype κ]
    (K : κ → Op ι) : Prop :=
  (∑ k, (K k)ᴴ * K k) = 1

/-- The block action of a linear channel after adding an untouched reference. -/
def withReference {ι κ : Type} (channel : Op ι → Op ι) (ρ : Op (κ × ι)) : Op (κ × ι) :=
  Matrix.of fun (a, i) (b, j) => channel (Matrix.of fun p q => ρ (a, p) (b, q)) i j

/-- Purified distance for normalized states, using positive matrix square roots. -/
def PurifiedDistanceAtMost {ι : Type} [Fintype ι] (ρ σ : Op ι) (ε : ℝ) : Prop :=
  ∃ P Q : Op ι, P.PosSemidef ∧ Q.PosSemidef ∧ P * P = ρ ∧ Q * Q = P * σ * P ∧
    Real.sqrt (1 - Q.trace.re ^ 2) ≤ ε

def ChannelErrorAtMost {ι : Type} [Fintype ι] (actual target : Op ι → Op ι) (ε : ℝ) : Prop :=
  ∀ (r : ℕ) (ρ : Op (Fin (r + 1) × ι)), IsDensity ρ →
    PurifiedDistanceAtMost (withReference actual ρ) (withReference target ρ) ε

def partialTraceRight {ι κ : Type} [Fintype κ] (X : Op (ι × κ)) : Op ι :=
  Matrix.of fun i j => ∑ k, X (i, k) (j, k)

def totalHamiltonian {ι κ μ : Type} [DecidableEq ι] [DecidableEq κ] [DecidableEq μ]
    (H : Op ι) (Hbath : Op κ) (Hresource : Op μ) : Op (ι × (κ × μ)) :=
  H ⊗ₖ (1 : Op (κ × μ)) +
    (1 : Op ι) ⊗ₖ (Hbath ⊗ₖ (1 : Op μ) + (1 : Op κ) ⊗ₖ Hresource)

def assistedChannel {ι κ μ : Type} [Fintype ι] [Fintype κ] [Fintype μ]
    (U : Op (ι × (κ × μ))) (bath : Op κ) (resource : Op μ) (ρ : Op ι) : Op ι :=
  partialTraceRight (U * (ρ ⊗ₖ (bath ⊗ₖ resource)) * Uᴴ)

/-- A spectral expression for the SLD quantum Fisher information of a density matrix. -/
def HasQuantumFisherInformation {ι : Type} [Fintype ι] [DecidableEq ι]
    (ρ H : Op ι) (cost : ℝ) : Prop :=
  ∃ (Q : Op ι) (p : ι → ℝ),
    Q ∈ unitary (Op ι) ∧ (∀ i, 0 ≤ p i) ∧
    ρ = Q * Matrix.diagonal (fun i => (p i : ℂ)) * Qᴴ ∧
    cost = 2 * ∑ i, ∑ j,
      if 0 < p i + p j then
        (p i - p j) ^ 2 / (p i + p j) * Complex.normSq ((Qᴴ * H * Q) i j)
      else 0

def AchievableCoherence {ι : Type} [Fintype ι] [DecidableEq ι]
    (β : ℝ) (H : Op ι) (target : Op ι → Op ι) (ε cost : ℝ) : Prop :=
  ∃ (b r : ℕ) (Hbath : Op (Fin (b + 1))) (Hresource η : Op (Fin (r + 1)))
      (U : Op (ι × (Fin (b + 1) × Fin (r + 1)))),
    Hbath.IsHermitian ∧ Hresource.IsHermitian ∧ IsDensity η ∧
    U ∈ unitary (Op (ι × (Fin (b + 1) × Fin (r + 1)))) ∧
    Commute U (totalHamiltonian H Hbath Hresource) ∧
    ChannelErrorAtMost (assistedChannel U (gibbsState β Hbath) η) target ε ∧
    HasQuantumFisherInformation η Hresource cost

/-- The first Stinespring energy moment can be matched by a Hermitian environment operator. -/
def HasFirstMomentMatch {ι κ : Type} [Fintype ι] [Fintype κ]
    (H : Op ι) (K : κ → Op ι) : Prop :=
  ∃ X : Op κ, X.IsHermitian ∧
    (∑ i, (K i)ᴴ * H * K i) + (∑ i, ∑ j, X i j • ((K i)ᴴ * K j)) = H

def CoherenceUpperBound {ι : Type} [Fintype ι] [DecidableEq ι]
    (power : ℕ) (β : ℝ) (H : Op ι) (target : Op ι → Op ι) : Prop :=
  ∃ C δ : ℝ, 0 < C ∧ 0 < δ ∧
    ∀ ε : ℝ, 0 < ε → ε < δ →
      ∃ cost : ℝ, AchievableCoherence β H target ε cost ∧ ε ^ power * cost ≤ C

def QuadraticCoherenceLowerBound {ι : Type} [Fintype ι] [DecidableEq ι]
    (β : ℝ) (H : Op ι) (target : Op ι → Op ι) : Prop :=
  ∃ c δ : ℝ, 0 < c ∧ 0 < δ ∧
    ∀ ε : ℝ, 0 < ε → ε < δ →
      ∀ cost : ℝ, AchievableCoherence β H target ε cost → c ≤ ε ^ 2 * cost

end

end PC000287

namespace PC000287

noncomputable section

/-! ### Section 1: Frobenius norm, Spectral/PSD helpers, and Uhlmann's theorem -/

section Helpers

open scoped MatrixOrder

private def frobSq {α β : Type*} [Fintype α] [Fintype β] (A : Matrix α β ℂ) : ℝ :=
  ∑ i, ∑ j, Complex.normSq (A i j)

private def frobNorm {α β : Type*} [Fintype α] [Fintype β] (A : Matrix α β ℂ) : ℝ :=
  Real.sqrt (frobSq A)

private lemma frobSq_nonneg {α β : Type*} [Fintype α] [Fintype β] (A : Matrix α β ℂ) :
    0 ≤ frobSq A :=
  Finset.sum_nonneg fun _ _ => Finset.sum_nonneg fun _ _ => Complex.normSq_nonneg _

private lemma frobNorm_nonneg {α β : Type*} [Fintype α] [Fintype β] (A : Matrix α β ℂ) :
    0 ≤ frobNorm A :=
  Real.sqrt_nonneg _

private lemma frobNorm_sq {α β : Type*} [Fintype α] [Fintype β] (A : Matrix α β ℂ) :
    frobNorm A ^ 2 = frobSq A :=
  Real.sq_sqrt (frobSq_nonneg A)

private lemma frobSq_zero {α β : Type*} [Fintype α] [Fintype β] :
    frobSq (0 : Matrix α β ℂ) = 0 := by
  simp [frobSq]

private lemma frobNorm_zero {α β : Type*} [Fintype α] [Fintype β] :
    frobNorm (0 : Matrix α β ℂ) = 0 := by
  simp [frobNorm, frobSq]

private lemma frobSq_neg {α β : Type*} [Fintype α] [Fintype β] (A : Matrix α β ℂ) :
    frobSq (-A) = frobSq A := by
  simp [frobSq]

private lemma frobNorm_neg {α β : Type*} [Fintype α] [Fintype β] (A : Matrix α β ℂ) :
    frobNorm (-A) = frobNorm A := by
  simp [frobNorm, frobSq_neg]

private lemma frobSq_conjTranspose {α β : Type*} [Fintype α] [Fintype β] (A : Matrix α β ℂ) :
    frobSq Aᴴ = frobSq A := by
  unfold frobSq
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => ?_
  simp [Matrix.conjTranspose_apply]

private lemma frobNorm_conjTranspose {α β : Type*} [Fintype α] [Fintype β] (A : Matrix α β ℂ) :
    frobNorm Aᴴ = frobNorm A := by
  simp [frobNorm, frobSq_conjTranspose]

private lemma frobSq_eq_trace_conjTranspose_mul {α β : Type*} [Fintype α] [Fintype β]
    (A : Matrix α β ℂ) :
    frobSq A = (Aᴴ * A).trace.re := by
  simp only [frobSq, Matrix.trace, Matrix.diag, Matrix.mul_apply, Matrix.conjTranspose_apply,
    Complex.re_sum]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun j _ => Finset.sum_congr rfl fun i _ => ?_
  have h : (star (A i j) * A i j).re = Complex.normSq (A i j) := by
    simp [Complex.normSq_apply, Complex.mul_re]
  exact h.symm

private lemma frobSq_eq_trace_mul_conjTranspose {α β : Type*} [Fintype α] [Fintype β]
    (A : Matrix α β ℂ) :
    frobSq A = (A * Aᴴ).trace.re := by
  rw [← frobSq_conjTranspose A, frobSq_eq_trace_conjTranspose_mul]
  simp

private lemma frobSq_sub {α β : Type*} [Fintype α] [Fintype β] (A B : Matrix α β ℂ) :
    frobSq (A - B) = frobSq A + frobSq B - 2 * (Aᴴ * B).trace.re := by
  simp only [frobSq, Matrix.sub_apply, Matrix.trace, Matrix.diag, Matrix.mul_apply,
    Matrix.conjTranspose_apply, Complex.re_sum]
  have h1 : ∀ i j : _,
      Complex.normSq (A i j - B i j) =
        Complex.normSq (A i j) + Complex.normSq (B i j) - 2 * (star (A i j) * B i j).re := by
    intro i j
    simp [Complex.normSq_apply, Complex.sub_re, Complex.sub_im, Complex.mul_re]
    ring
  simp_rw [h1, Finset.sum_sub_distrib, Finset.sum_add_distrib]
  congr 1
  rw [Finset.sum_comm]
  simp only [← Finset.mul_sum]

private lemma frobSq_add {α β : Type*} [Fintype α] [Fintype β] (A B : Matrix α β ℂ) :
    frobSq (A + B) = frobSq A + frobSq B + 2 * (Aᴴ * B).trace.re := by
  have h := frobSq_sub A (-B)
  simp only [sub_neg_eq_add, frobSq_neg, Matrix.mul_neg, Matrix.trace_neg, Complex.neg_re] at h
  linarith

private lemma re_trace_conjTranspose_mul_le {α β : Type*} [Fintype α] [Fintype β]
    (A B : Matrix α β ℂ) :
    (Aᴴ * B).trace.re ≤ frobNorm A * frobNorm B := by
  have hre : (Aᴴ * B).trace.re ≤ ∑ i, ∑ j, ‖A i j‖ * ‖B i j‖ := by
    simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, Matrix.conjTranspose_apply,
      Complex.re_sum]
    rw [Finset.sum_comm]
    refine Finset.sum_le_sum fun i _ => Finset.sum_le_sum fun j _ => ?_
    calc (star (A i j) * B i j).re ≤ ‖star (A i j) * B i j‖ := Complex.re_le_norm _
      _ = ‖star (A i j)‖ * ‖B i j‖ := norm_mul _ _
      _ = ‖A i j‖ * ‖B i j‖ := by rw [norm_star]
  have hcs := Finset.sum_mul_sq_le_sq_mul_sq (Finset.univ : Finset (α × β))
    (fun p => ‖A p.1 p.2‖) (fun p => ‖B p.1 p.2‖)
  have hsum : ∑ p : α × β, ‖A p.1 p.2‖ * ‖B p.1 p.2‖ = ∑ i, ∑ j, ‖A i j‖ * ‖B i j‖ :=
    Fintype.sum_prod_type _
  have hA : ∑ p : α × β, ‖A p.1 p.2‖ ^ 2 = frobSq A := by
    rw [Fintype.sum_prod_type]
    simp only [frobSq, Complex.sq_norm]
  have hB : ∑ p : α × β, ‖B p.1 p.2‖ ^ 2 = frobSq B := by
    rw [Fintype.sum_prod_type]
    simp only [frobSq, Complex.sq_norm]
  rw [hsum, hA, hB] at hcs
  have hsq : ∑ i, ∑ j, ‖A i j‖ * ‖B i j‖ ≤ frobNorm A * frobNorm B := by
    unfold frobNorm
    rw [← Real.sqrt_mul (frobSq_nonneg A)]
    exact Real.le_sqrt_of_sq_le hcs
  exact hre.trans hsq

private lemma frobNorm_add_le {α β : Type*} [Fintype α] [Fintype β] (A B : Matrix α β ℂ) :
    frobNorm (A + B) ≤ frobNorm A + frobNorm B := by
  have h1 : frobSq (A + B) ≤ (frobNorm A + frobNorm B) ^ 2 := by
    rw [frobSq_add]
    have hcs := re_trace_conjTranspose_mul_le A B
    have hA := frobNorm_sq A
    have hB := frobNorm_sq B
    nlinarith
  have hnn : 0 ≤ frobNorm A + frobNorm B := add_nonneg (frobNorm_nonneg A) (frobNorm_nonneg B)
  exact Real.sqrt_le_iff.mpr ⟨hnn, h1⟩

private lemma frobNorm_sub_le {α β : Type*} [Fintype α] [Fintype β] (A B : Matrix α β ℂ) :
    frobNorm (A - B) ≤ frobNorm A + frobNorm B := by
  rw [sub_eq_add_neg]
  simpa [frobNorm_neg] using frobNorm_add_le A (-B)

private lemma frobNorm_sum_le {ι α β : Type*} [Fintype α] [Fintype β]
    (s : Finset ι) (f : ι → Matrix α β ℂ) :
    frobNorm (∑ i ∈ s, f i) ≤ ∑ i ∈ s, frobNorm (f i) := by
  classical
  induction s using Finset.induction_on with
  | empty => simp [frobNorm_zero]
  | insert a s ha ih =>
    rw [Finset.sum_insert ha, Finset.sum_insert ha]
    exact (frobNorm_add_le _ _).trans (add_le_add_right ih _)

private lemma frobSq_mul_le {α β γ : Type*} [Fintype α] [Fintype β] [Fintype γ]
    (A : Matrix α β ℂ) (B : Matrix β γ ℂ) :
    frobSq (A * B) ≤ frobSq A * frobSq B := by
  unfold frobSq
  calc ∑ i, ∑ k, Complex.normSq ((A * B) i k)
      = ∑ i, ∑ k, ‖∑ j, A i j * B j k‖ ^ 2 := by
        simp [Matrix.mul_apply, Complex.sq_norm]
    _ ≤ ∑ i, ∑ k, (∑ j, ‖A i j‖ * ‖B j k‖) ^ 2 := by
        refine Finset.sum_le_sum fun i _ => Finset.sum_le_sum fun k _ => ?_
        have h1 : ‖∑ j, A i j * B j k‖ ≤ ∑ j, ‖A i j‖ * ‖B j k‖ := by
          calc ‖∑ j, A i j * B j k‖ ≤ ∑ j, ‖A i j * B j k‖ := norm_sum_le _ _
            _ = ∑ j, ‖A i j‖ * ‖B j k‖ := by simp [norm_mul]
        exact pow_le_pow_left₀ (norm_nonneg _) h1 2
    _ ≤ ∑ i, ∑ k, (∑ j, ‖A i j‖ ^ 2) * (∑ j, ‖B j k‖ ^ 2) := by
        refine Finset.sum_le_sum fun i _ => Finset.sum_le_sum fun k _ => ?_
        exact Finset.sum_mul_sq_le_sq_mul_sq Finset.univ (fun j => ‖A i j‖) (fun j => ‖B j k‖)
    _ = (∑ i, ∑ j, Complex.normSq (A i j)) * (∑ j, ∑ k, Complex.normSq (B j k)) := by
        simp_rw [Complex.sq_norm, ← Finset.mul_sum, ← Finset.sum_mul]
        congr 1
        rw [Finset.sum_comm]

private lemma frobNorm_mul_le {α β γ : Type*} [Fintype α] [Fintype β] [Fintype γ]
    (A : Matrix α β ℂ) (B : Matrix β γ ℂ) :
    frobNorm (A * B) ≤ frobNorm A * frobNorm B := by
  unfold frobNorm
  rw [← Real.sqrt_mul (frobSq_nonneg A)]
  exact Real.sqrt_le_sqrt (frobSq_mul_le A B)

private lemma frobSq_mul_isometry_left {α β γ : Type*} [Fintype α] [Fintype β] [Fintype γ]
    [DecidableEq β] {V : Matrix α β ℂ} (hV : Vᴴ * V = 1) (A : Matrix β γ ℂ) :
    frobSq (V * A) = frobSq A := by
  rw [frobSq_eq_trace_conjTranspose_mul, frobSq_eq_trace_conjTranspose_mul]
  rw [Matrix.conjTranspose_mul, Matrix.mul_assoc, ← Matrix.mul_assoc Vᴴ V A, hV, Matrix.one_mul]

private lemma frobSq_mul_isometry_right {α β γ : Type*} [Fintype α] [Fintype β] [Fintype γ]
    [DecidableEq β] {W : Matrix β γ ℂ} (hW : W * Wᴴ = 1) (A : Matrix α β ℂ) :
    frobSq (A * W) = frobSq A := by
  rw [frobSq_eq_trace_mul_conjTranspose, frobSq_eq_trace_mul_conjTranspose]
  rw [Matrix.conjTranspose_mul, Matrix.mul_assoc, ← Matrix.mul_assoc W Wᴴ Aᴴ, hW, Matrix.one_mul]

private lemma frobNorm_eq_zero_iff {α β : Type*} [Fintype α] [Fintype β] (A : Matrix α β ℂ) :
    frobNorm A = 0 ↔ A = 0 := by
  rw [frobNorm, Real.sqrt_eq_zero (frobSq_nonneg A), frobSq]
  constructor
  · intro h
    have h' := (Finset.sum_eq_zero_iff_of_nonneg (s := (Finset.univ : Finset α))
      (f := fun i => ∑ j : β, Complex.normSq (A i j))
      (fun i _ => Finset.sum_nonneg fun j _ => Complex.normSq_nonneg _)).mp h
    ext i j
    have hi := h' i (Finset.mem_univ i)
    have hj := (Finset.sum_eq_zero_iff_of_nonneg (s := (Finset.univ : Finset β))
      (f := fun j => Complex.normSq (A i j))
      (fun j _ => Complex.normSq_nonneg _)).mp hi j (Finset.mem_univ j)
    exact Complex.normSq_eq_zero.mp hj
  · rintro rfl
    simp

private lemma unitary_mul_conjTranspose {ι : Type*} [Fintype ι] [DecidableEq ι]
    {U : Matrix ι ι ℂ} (hU : U ∈ unitary (Matrix ι ι ℂ)) :
    U * Uᴴ = 1 :=
  hU.2

private lemma unitary_conjTranspose_mul {ι : Type*} [Fintype ι] [DecidableEq ι]
    {U : Matrix ι ι ℂ} (hU : U ∈ unitary (Matrix ι ι ℂ)) :
    Uᴴ * U = 1 :=
  hU.1

private lemma exists_unitary_diagonal_of_isHermitian {ι : Type*} [Fintype ι] [DecidableEq ι]
    {A : Matrix ι ι ℂ} (hA : A.IsHermitian) :
    ∃ (U : Matrix ι ι ℂ) (d : ι → ℝ),
      U ∈ unitary (Matrix ι ι ℂ) ∧ A = U * Matrix.diagonal (fun i => (d i : ℂ)) * Uᴴ := by
  refine ⟨(hA.eigenvectorUnitary : Matrix ι ι ℂ), hA.eigenvalues, hA.eigenvectorUnitary.prop, ?_⟩
  have hspec := hA.spectral_theorem
  rw [Unitary.conjStarAlgAut_apply] at hspec
  simpa [Function.comp_def, Matrix.star_eq_conjTranspose] using hspec

private lemma exists_unitary_diagonal_of_posSemidef {ι : Type*} [Fintype ι] [DecidableEq ι]
    {A : Matrix ι ι ℂ} (hA : A.PosSemidef) :
    ∃ (U : Matrix ι ι ℂ) (d : ι → ℝ),
      U ∈ unitary (Matrix ι ι ℂ) ∧ (∀ i, 0 ≤ d i) ∧
      A = U * Matrix.diagonal (fun i => (d i : ℂ)) * Uᴴ := by
  refine ⟨(hA.isHermitian.eigenvectorUnitary : Matrix ι ι ℂ), hA.isHermitian.eigenvalues,
    hA.isHermitian.eigenvectorUnitary.prop, fun i => hA.eigenvalues_nonneg i, ?_⟩
  have hspec := hA.isHermitian.spectral_theorem
  rw [Unitary.conjStarAlgAut_apply] at hspec
  simpa [Function.comp_def, Matrix.star_eq_conjTranspose] using hspec

private lemma posSemidef_diagonal_ofReal {ι : Type*} [Fintype ι] [DecidableEq ι]
    (d : ι → ℝ) (hd : ∀ i, 0 ≤ d i) :
    (Matrix.diagonal (fun i => (d i : ℂ))).PosSemidef := by
  rw [Matrix.posSemidef_diagonal_iff]
  intro i
  exact_mod_cast hd i

private lemma posSemidef_conj_unitary {ι : Type*} [Fintype ι] [DecidableEq ι]
    {U A : Matrix ι ι ℂ} (hA : A.PosSemidef) :
    (U * A * Uᴴ).PosSemidef :=
  hA.mul_mul_conjTranspose_same U

private lemma exists_psd_sqrt {ι : Type*} [Fintype ι] [DecidableEq ι]
    {A : Matrix ι ι ℂ} (hA : A.PosSemidef) :
    ∃ P : Matrix ι ι ℂ, P.PosSemidef ∧ P * P = A := by
  obtain ⟨U, d, hU, hd, hAd⟩ := exists_unitary_diagonal_of_posSemidef hA
  refine ⟨U * Matrix.diagonal (fun i => ((Real.sqrt (d i) : ℝ) : ℂ)) * Uᴴ, ?_, ?_⟩
  · exact posSemidef_conj_unitary (posSemidef_diagonal_ofReal _ fun i => Real.sqrt_nonneg _)
  · calc (U * Matrix.diagonal (fun i => ((Real.sqrt (d i) : ℝ) : ℂ)) * Uᴴ) *
          (U * Matrix.diagonal (fun i => ((Real.sqrt (d i) : ℝ) : ℂ)) * Uᴴ)
        = U * Matrix.diagonal (fun i => ((Real.sqrt (d i) : ℝ) : ℂ)) *
          (Uᴴ * U) * Matrix.diagonal (fun i => ((Real.sqrt (d i) : ℝ) : ℂ)) * Uᴴ := by
          simp only [Matrix.mul_assoc]
      _ = U * (Matrix.diagonal (fun i => ((Real.sqrt (d i) : ℝ) : ℂ)) *
          Matrix.diagonal (fun i => ((Real.sqrt (d i) : ℝ) : ℂ))) * Uᴴ := by
          rw [unitary_conjTranspose_mul hU, Matrix.mul_one]
          simp only [Matrix.mul_assoc]
      _ = U * Matrix.diagonal (fun i => (d i : ℂ)) * Uᴴ := by
          rw [Matrix.diagonal_mul_diagonal]
          congr 2
          ext i j
          by_cases hij : i = j
          · subst hij
            simp only [Matrix.diagonal_apply_eq, ← Complex.ofReal_mul, Real.mul_self_sqrt (hd i)]
          · simp [hij]
      _ = A := hAd.symm

private lemma psd_sqrt_unique {ι : Type*} [Fintype ι] [DecidableEq ι]
    {P Q : Matrix ι ι ℂ} (hP : P.PosSemidef) (hQ : Q.PosSemidef) (h : P * P = Q * Q) :
    P = Q := by
  have hPP : (P * P).PosSemidef := by
    have : P * P = Pᴴ * P := by rw [hP.isHermitian.eq]
    rw [this]; exact Matrix.posSemidef_conjTranspose_mul_self P
  have hQQ : (Q * Q).PosSemidef := by
    have : Q * Q = Qᴴ * Q := by rw [hQ.isHermitian.eq]
    rw [this]; exact Matrix.posSemidef_conjTranspose_mul_self Q
  have h1 : CFC.sqrt (P * P) = P :=
    (CFC.sqrt_eq_iff (P * P) P hPP.nonneg hP.nonneg).mpr rfl
  have h2 : CFC.sqrt (Q * Q) = Q :=
    (CFC.sqrt_eq_iff (Q * Q) Q hQQ.nonneg hQ.nonneg).mpr rfl
  rw [← h1, h, h2]

private lemma posSemidef_diag_re_nonneg {ι : Type*} [Fintype ι]
    {A : Matrix ι ι ℂ} (hA : A.PosSemidef) (i : ι) :
    0 ≤ (A i i).re := by
  classical
  have h := hA.re_dotProduct_nonneg (Pi.single i (1 : ℂ))
  have h1 : star (Pi.single i (1 : ℂ)) ⬝ᵥ (A *ᵥ Pi.single i (1 : ℂ)) = A i i := by
    simp only [Matrix.mulVec_single, dotProduct, Pi.star_apply, mul_one]
    rw [Finset.sum_eq_single i]
    · simp
    · intro x _ hx; simp [hx]
    · intro h; exact absurd (Finset.mem_univ _) h
  simpa [h1] using h

private lemma posSemidef_trace_re_nonneg {ι : Type*} [Fintype ι]
    {A : Matrix ι ι ℂ} (hA : A.PosSemidef) :
    0 ≤ A.trace.re := by
  simp only [Matrix.trace, Matrix.diag, Complex.re_sum]
  exact Finset.sum_nonneg fun i _ => posSemidef_diag_re_nonneg hA i

private lemma posSemidef_trace_im_zero {ι : Type*} [Fintype ι]
    {A : Matrix ι ι ℂ} (hA : A.PosSemidef) :
    A.trace.im = 0 := by
  simp only [Matrix.trace, Matrix.diag, Complex.im_sum]
  refine Finset.sum_eq_zero fun i _ => ?_
  have h := hA.isHermitian.apply i i
  have him := congrArg Complex.im h
  simp at him
  linarith

private lemma posSemidef_trace_mul_le {ι : Type*} [Fintype ι] [DecidableEq ι]
    {A B : Matrix ι ι ℂ} (hA : A.PosSemidef) (hB : B.PosSemidef) :
    (A * B).trace.re ≤ A.trace.re * B.trace.re := by
  obtain ⟨U, d, hU, hd, hAd⟩ := exists_unitary_diagonal_of_posSemidef hA
  set Z : Matrix ι ι ℂ := Uᴴ * B * U
  have hZ : Z.PosSemidef := by
    have : Z = Uᴴ * B * (Uᴴ)ᴴ := by simp [Z]
    rw [this]
    exact posSemidef_conj_unitary hB
  have hAB : (A * B).trace = (Matrix.diagonal (fun i => (d i : ℂ)) * Z).trace := by
    rw [hAd]
    calc (U * Matrix.diagonal (fun i => (d i : ℂ)) * Uᴴ * B).trace
        = (Matrix.diagonal (fun i => (d i : ℂ)) * (Uᴴ * B * U)).trace := by
          rw [show U * Matrix.diagonal (fun i => (d i : ℂ)) * Uᴴ * B =
            U * (Matrix.diagonal (fun i => (d i : ℂ)) * (Uᴴ * B)) by simp [Matrix.mul_assoc]]
          rw [Matrix.trace_mul_comm]
          simp [Matrix.mul_assoc]
      _ = (Matrix.diagonal (fun i => (d i : ℂ)) * Z).trace := rfl
  have hAtr : A.trace.re = ∑ i, d i := by
    rw [hAd, Matrix.trace_mul_cycle, unitary_conjTranspose_mul hU, Matrix.one_mul,
      Matrix.trace_diagonal, Complex.re_sum]
    simp
  have hBtr : B.trace.re = ∑ i, (Z i i).re := by
    have : Z.trace = B.trace := by
      simp only [Z]
      rw [Matrix.trace_mul_cycle, unitary_mul_conjTranspose hU, Matrix.one_mul]
    rw [← this, Matrix.trace, Complex.re_sum]
    rfl
  rw [hAB, hAtr, hBtr]
  simp only [Matrix.trace, Matrix.diag, Matrix.diagonal_mul, Complex.re_sum, Complex.mul_re,
    Complex.ofReal_re, Complex.ofReal_im, zero_mul, sub_zero]
  rw [Finset.sum_mul]
  refine Finset.sum_le_sum fun i _ => ?_
  refine mul_le_mul_of_nonneg_left ?_ (hd i)
  exact Finset.single_le_sum (fun j _ => posSemidef_diag_re_nonneg hZ j) (Finset.mem_univ i)

/-- The PSD square roots of `M * Mᴴ` and `Mᴴ * M` have identical real trace. -/
private lemma trace_sqrt_mul_conjTranspose_eq {α β : Type*} [Fintype α] [Fintype β]
    [DecidableEq α] [DecidableEq β]
    (M : Matrix α β ℂ) {Q₁ : Matrix α α ℂ} {Q₂ : Matrix β β ℂ}
    (hQ₁ : Q₁.PosSemidef) (hM₁ : Q₁ * Q₁ = M * Mᴴ)
    (hQ₂ : Q₂.PosSemidef) (hM₂ : Q₂ * Q₂ = Mᴴ * M) :
    Q₁.trace.re = Q₂.trace.re := by
  obtain ⟨U₁, μ, hU₁, hμ, hMM₁⟩ :=
    exists_unitary_diagonal_of_posSemidef (Matrix.posSemidef_self_mul_conjTranspose M)
  obtain ⟨U₂, lam, hU₂, hlam, hMM₂⟩ :=
    exists_unitary_diagonal_of_posSemidef (Matrix.posSemidef_conjTranspose_mul_self M)
  have hQ₁_eq : Q₁ = U₁ * Matrix.diagonal (fun a => ((Real.sqrt (μ a) : ℝ) : ℂ)) * U₁ᴴ := by
    refine psd_sqrt_unique hQ₁
      (posSemidef_conj_unitary (posSemidef_diagonal_ofReal _ fun a => Real.sqrt_nonneg _)) ?_
    rw [hM₁, hMM₁]
    symm
    calc U₁ * Matrix.diagonal (fun a => ((Real.sqrt (μ a) : ℝ) : ℂ)) * U₁ᴴ *
          (U₁ * Matrix.diagonal (fun a => ((Real.sqrt (μ a) : ℝ) : ℂ)) * U₁ᴴ)
        = U₁ * Matrix.diagonal (fun a => ((Real.sqrt (μ a) : ℝ) : ℂ)) * (U₁ᴴ * U₁) *
          Matrix.diagonal (fun a => ((Real.sqrt (μ a) : ℝ) : ℂ)) * U₁ᴴ := by
          simp only [Matrix.mul_assoc]
      _ = U₁ * (Matrix.diagonal (fun a => ((Real.sqrt (μ a) : ℝ) : ℂ)) *
          Matrix.diagonal (fun a => ((Real.sqrt (μ a) : ℝ) : ℂ))) * U₁ᴴ := by
          rw [unitary_conjTranspose_mul hU₁, Matrix.mul_one]; simp only [Matrix.mul_assoc]
      _ = U₁ * Matrix.diagonal (fun a => (μ a : ℂ)) * U₁ᴴ := by
          rw [Matrix.diagonal_mul_diagonal]
          congr 2; ext a b; by_cases h : a = b
          · subst h; simp [← Complex.ofReal_mul, Real.mul_self_sqrt (hμ a)]
          · simp [h]
  have hQ₂_eq : Q₂ = U₂ * Matrix.diagonal (fun p => ((Real.sqrt (lam p) : ℝ) : ℂ)) * U₂ᴴ := by
    refine psd_sqrt_unique hQ₂
      (posSemidef_conj_unitary (posSemidef_diagonal_ofReal _ fun p => Real.sqrt_nonneg _)) ?_
    rw [hM₂, hMM₂]
    symm
    calc U₂ * Matrix.diagonal (fun p => ((Real.sqrt (lam p) : ℝ) : ℂ)) * U₂ᴴ *
          (U₂ * Matrix.diagonal (fun p => ((Real.sqrt (lam p) : ℝ) : ℂ)) * U₂ᴴ)
        = U₂ * Matrix.diagonal (fun p => ((Real.sqrt (lam p) : ℝ) : ℂ)) * (U₂ᴴ * U₂) *
          Matrix.diagonal (fun p => ((Real.sqrt (lam p) : ℝ) : ℂ)) * U₂ᴴ := by
          simp only [Matrix.mul_assoc]
      _ = U₂ * (Matrix.diagonal (fun p => ((Real.sqrt (lam p) : ℝ) : ℂ)) *
          Matrix.diagonal (fun p => ((Real.sqrt (lam p) : ℝ) : ℂ))) * U₂ᴴ := by
          rw [unitary_conjTranspose_mul hU₂, Matrix.mul_one]; simp only [Matrix.mul_assoc]
      _ = U₂ * Matrix.diagonal (fun p => (lam p : ℂ)) * U₂ᴴ := by
          rw [Matrix.diagonal_mul_diagonal]
          congr 2; ext a b; by_cases h : a = b
          · subst h; simp [← Complex.ofReal_mul, Real.mul_self_sqrt (hlam a)]
          · simp [h]
  have htr₁ : Q₁.trace.re = ∑ a, Real.sqrt (μ a) := by
    rw [hQ₁_eq, Matrix.trace_mul_cycle, unitary_conjTranspose_mul hU₁, Matrix.one_mul,
      Matrix.trace_diagonal, Complex.re_sum]
    simp
  have htr₂ : Q₂.trace.re = ∑ p, Real.sqrt (lam p) := by
    rw [hQ₂_eq, Matrix.trace_mul_cycle, unitary_conjTranspose_mul hU₂, Matrix.one_mul,
      Matrix.trace_diagonal, Complex.re_sum]
    simp
  rw [htr₁, htr₂]
  set N : Matrix α β ℂ := U₁ᴴ * M * U₂
  have hNN₁ : N * Nᴴ = Matrix.diagonal (fun a => (μ a : ℂ)) := by
    calc N * Nᴴ = U₁ᴴ * M * (U₂ * U₂ᴴ) * Mᴴ * U₁ := by
          simp only [N, Matrix.conjTranspose_mul, Matrix.conjTranspose_conjTranspose, Matrix.mul_assoc]
      _ = U₁ᴴ * (M * Mᴴ) * U₁ := by
          rw [unitary_mul_conjTranspose hU₂, Matrix.mul_one]; simp only [Matrix.mul_assoc]
      _ = (U₁ᴴ * U₁) * Matrix.diagonal (fun a => (μ a : ℂ)) * (U₁ᴴ * U₁) := by
          rw [hMM₁]; simp only [Matrix.mul_assoc]
      _ = Matrix.diagonal (fun a => (μ a : ℂ)) := by
          rw [unitary_conjTranspose_mul hU₁, Matrix.one_mul, Matrix.mul_one]
  have hNN₂ : Nᴴ * N = Matrix.diagonal (fun p => (lam p : ℂ)) := by
    calc Nᴴ * N = U₂ᴴ * Mᴴ * (U₁ * U₁ᴴ) * M * U₂ := by
          simp only [N, Matrix.conjTranspose_mul, Matrix.conjTranspose_conjTranspose, Matrix.mul_assoc]
      _ = U₂ᴴ * (Mᴴ * M) * U₂ := by
          rw [unitary_mul_conjTranspose hU₁, Matrix.mul_one]; simp only [Matrix.mul_assoc]
      _ = (U₂ᴴ * U₂) * Matrix.diagonal (fun p => (lam p : ℂ)) * (U₂ᴴ * U₂) := by
          rw [hMM₂]; simp only [Matrix.mul_assoc]
      _ = Matrix.diagonal (fun p => (lam p : ℂ)) := by
          rw [unitary_conjTranspose_mul hU₂, Matrix.one_mul, Matrix.mul_one]
  have hrow : ∀ a, ∑ p, Complex.normSq (N a p) = μ a := by
    intro a
    have h := congrArg (fun X => (X a a).re) hNN₁
    simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.diagonal_apply_eq,
      Complex.ofReal_re, Complex.re_sum] at h
    convert h using 1
    refine Finset.sum_congr rfl fun p _ => ?_
    simp [Complex.normSq_apply, Complex.mul_re]
  have hcol : ∀ p, ∑ a, Complex.normSq (N a p) = lam p := by
    intro p
    have h := congrArg (fun X => (X p p).re) hNN₂
    simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.diagonal_apply_eq,
      Complex.ofReal_re, Complex.re_sum] at h
    convert h using 1
    refine Finset.sum_congr rfl fun a _ => ?_
    simp [Complex.normSq_apply, Complex.mul_re]
  have heq : ∀ a p, N a p ≠ 0 → μ a = lam p := by
    intro a p hne
    have hcomm : (N * Nᴴ) * N = N * (Nᴴ * N) := Matrix.mul_assoc _ _ _
    rw [hNN₁, hNN₂] at hcomm
    have h := congrArg (fun X => X a p) hcomm
    simp only [Matrix.diagonal_mul, Matrix.mul_diagonal] at h
    have hc : (μ a : ℂ) = (lam p : ℂ) := mul_right_cancel₀ hne (by simpa [mul_comm] using h)
    exact_mod_cast hc
  have hsum₁ : ∑ a, Real.sqrt (μ a) =
      ∑ a, ∑ p, if μ a = 0 then 0 else Complex.normSq (N a p) / Real.sqrt (μ a) := by
    refine Finset.sum_congr rfl fun a _ => ?_
    by_cases h0 : μ a = 0
    · simp [h0]
    · simp only [h0, ↓reduceIte, ← Finset.sum_div, hrow a]
      have hpos : 0 < Real.sqrt (μ a) := Real.sqrt_pos.mpr (lt_of_le_of_ne (hμ a) (Ne.symm h0))
      rw [eq_div_iff hpos.ne', Real.mul_self_sqrt (hμ a)]
  have hsum₂ : ∑ p, Real.sqrt (lam p) =
      ∑ p, ∑ a, if lam p = 0 then 0 else Complex.normSq (N a p) / Real.sqrt (lam p) := by
    refine Finset.sum_congr rfl fun p _ => ?_
    by_cases h0 : lam p = 0
    · simp [h0]
    · simp only [h0, ↓reduceIte, ← Finset.sum_div, hcol p]
      have hpos : 0 < Real.sqrt (lam p) := Real.sqrt_pos.mpr (lt_of_le_of_ne (hlam p) (Ne.symm h0))
      rw [eq_div_iff hpos.ne', Real.mul_self_sqrt (hlam p)]
  rw [hsum₁, hsum₂, Finset.sum_comm]
  refine Finset.sum_congr rfl fun p _ => Finset.sum_congr rfl fun a _ => ?_
  by_cases hN : N a p = 0
  · simp [hN]
  · rw [heq a p hN]

/-- For any square matrix `X`, `Re Tr(X) ≤ Tr √(Xᴴ X)`. -/
private lemma re_trace_le_trace_sqrt {β : Type*} [Fintype β] [DecidableEq β]
    (X : Matrix β β ℂ) {Q : Matrix β β ℂ}
    (hQ : Q.PosSemidef) (hX : Q * Q = Xᴴ * X) :
    X.trace.re ≤ Q.trace.re := by
  obtain ⟨U, lam, hU, hlam, hXX⟩ :=
    exists_unitary_diagonal_of_posSemidef (Matrix.posSemidef_conjTranspose_mul_self X)
  have hQ_eq : Q = U * Matrix.diagonal (fun p => ((Real.sqrt (lam p) : ℝ) : ℂ)) * Uᴴ := by
    refine psd_sqrt_unique hQ
      (posSemidef_conj_unitary (posSemidef_diagonal_ofReal _ fun p => Real.sqrt_nonneg _)) ?_
    rw [hX, hXX]
    symm
    calc U * Matrix.diagonal (fun p => ((Real.sqrt (lam p) : ℝ) : ℂ)) * Uᴴ *
          (U * Matrix.diagonal (fun p => ((Real.sqrt (lam p) : ℝ) : ℂ)) * Uᴴ)
        = U * Matrix.diagonal (fun p => ((Real.sqrt (lam p) : ℝ) : ℂ)) * (Uᴴ * U) *
          Matrix.diagonal (fun p => ((Real.sqrt (lam p) : ℝ) : ℂ)) * Uᴴ := by
          simp only [Matrix.mul_assoc]
      _ = U * (Matrix.diagonal (fun p => ((Real.sqrt (lam p) : ℝ) : ℂ)) *
          Matrix.diagonal (fun p => ((Real.sqrt (lam p) : ℝ) : ℂ))) * Uᴴ := by
          rw [unitary_conjTranspose_mul hU, Matrix.mul_one]; simp only [Matrix.mul_assoc]
      _ = U * Matrix.diagonal (fun p => (lam p : ℂ)) * Uᴴ := by
          rw [Matrix.diagonal_mul_diagonal]
          congr 2; ext a b; by_cases h : a = b
          · subst h; simp [← Complex.ofReal_mul, Real.mul_self_sqrt (hlam a)]
          · simp [h]
  have hQtr : Q.trace.re = ∑ p, Real.sqrt (lam p) := by
    rw [hQ_eq, Matrix.trace_mul_cycle, unitary_conjTranspose_mul hU, Matrix.one_mul,
      Matrix.trace_diagonal, Complex.re_sum]
    simp
  set Y : Matrix β β ℂ := Uᴴ * X * U
  have hYtr : Y.trace = X.trace := by
    simp only [Y]
    rw [Matrix.trace_mul_cycle, unitary_mul_conjTranspose hU, Matrix.one_mul]
  have hYY : Yᴴ * Y = Matrix.diagonal (fun p => (lam p : ℂ)) := by
    calc Yᴴ * Y = Uᴴ * Xᴴ * (U * Uᴴ) * X * U := by
          simp only [Y, Matrix.conjTranspose_mul, Matrix.conjTranspose_conjTranspose, Matrix.mul_assoc]
      _ = Uᴴ * (Xᴴ * X) * U := by
          rw [unitary_mul_conjTranspose hU, Matrix.mul_one]; simp only [Matrix.mul_assoc]
      _ = (Uᴴ * U) * Matrix.diagonal (fun p => (lam p : ℂ)) * (Uᴴ * U) := by
          rw [hXX]; simp only [Matrix.mul_assoc]
      _ = Matrix.diagonal (fun p => (lam p : ℂ)) := by
          rw [unitary_conjTranspose_mul hU, Matrix.one_mul, Matrix.mul_one]
  rw [← hYtr, hQtr]
  simp only [Matrix.trace, Matrix.diag, Complex.re_sum]
  refine Finset.sum_le_sum fun p _ => ?_
  have hdiag : ∑ q, Complex.normSq (Y q p) = lam p := by
    have h := congrArg (fun M => (M p p).re) hYY
    simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.diagonal_apply_eq,
      Complex.ofReal_re, Complex.re_sum] at h
    convert h using 1
    refine Finset.sum_congr rfl fun q _ => ?_
    simp [Complex.normSq_apply, Complex.mul_re]
  have hle : Complex.normSq (Y p p) ≤ lam p := by
    rw [← hdiag]
    exact Finset.single_le_sum (f := fun q => Complex.normSq (Y q p))
      (fun q _ => Complex.normSq_nonneg _) (Finset.mem_univ p)
  have hnorm : ‖Y p p‖ ≤ Real.sqrt (lam p) := by
    rw [← Real.sqrt_sq (norm_nonneg (Y p p)), Complex.sq_norm]
    exact Real.sqrt_le_sqrt hle
  exact (Complex.re_le_norm _).trans hnorm

/-- Forward Uhlmann bound: close purifications imply small purified distance. -/
private lemma purifiedDistanceAtMost_of_purifications {α γ : Type} [Fintype α] [Fintype γ]
    [DecidableEq α] [DecidableEq γ]
    (A B : Matrix α γ ℂ)
    (hA : (A * Aᴴ).trace = 1) (hB : (B * Bᴴ).trace = 1)
    {ε : ℝ} (hε0 : 0 ≤ ε) (hε1 : ε ≤ 1)
    (hdist : frobNorm (A - B) ≤ ε) :
    PurifiedDistanceAtMost (A * Aᴴ) (B * Bᴴ) ε := by
  obtain ⟨P, hP, hPP⟩ := exists_psd_sqrt (Matrix.posSemidef_self_mul_conjTranspose A)
  have hPB : (P * (B * Bᴴ) * P).PosSemidef := by
    have : P * (B * Bᴴ) * P = (P * B) * (P * B)ᴴ := by
      rw [Matrix.conjTranspose_mul, hP.isHermitian.eq]; simp only [Matrix.mul_assoc]
    rw [this]
    exact Matrix.posSemidef_self_mul_conjTranspose (P * B)
  obtain ⟨Q, hQ, hQQ⟩ := exists_psd_sqrt hPB
  refine ⟨P, Q, hP, hQ, hPP, hQQ, ?_⟩
  have hQQ' : Q * Q = (P * B) * (P * B)ᴴ := by
    rw [hQQ, Matrix.conjTranspose_mul, hP.isHermitian.eq]; simp only [Matrix.mul_assoc]
  have hMM : (P * B)ᴴ * (P * B) = (Aᴴ * B)ᴴ * (Aᴴ * B) := by
    calc (P * B)ᴴ * (P * B) = Bᴴ * (P * P) * B := by
          rw [Matrix.conjTranspose_mul, hP.isHermitian.eq]; simp [Matrix.mul_assoc]
      _ = Bᴴ * (A * Aᴴ) * B := by rw [hPP]
      _ = (Aᴴ * B)ᴴ * (Aᴴ * B) := by simp [Matrix.conjTranspose_mul, Matrix.mul_assoc]
  obtain ⟨Q₂, hQ₂, hQ₂Q₂⟩ :=
    exists_psd_sqrt (Matrix.posSemidef_conjTranspose_mul_self (Aᴴ * B))
  have hQtr : Q.trace.re = Q₂.trace.re :=
    trace_sqrt_mul_conjTranspose_eq (P * B) hQ hQQ' hQ₂ (by rw [hQ₂Q₂, hMM])
  have hre : (Aᴴ * B).trace.re ≤ Q.trace.re := by
    rw [hQtr]
    exact re_trace_le_trace_sqrt (Aᴴ * B) hQ₂ hQ₂Q₂
  have hA1 : frobSq A = 1 := by
    rw [frobSq_eq_trace_mul_conjTranspose, hA]; simp
  have hB1 : frobSq B = 1 := by
    rw [frobSq_eq_trace_mul_conjTranspose, hB]; simp
  have hsub : frobSq (A - B) = 2 - 2 * (Aᴴ * B).trace.re := by
    rw [frobSq_sub, hA1, hB1]; ring
  have hsq : frobSq (A - B) ≤ ε ^ 2 := by
    rw [← frobNorm_sq]
    exact pow_le_pow_left₀ (frobNorm_nonneg _) hdist 2
  have hQge : 1 - ε ^ 2 / 2 ≤ Q.trace.re := by linarith
  have hnn : 0 ≤ 1 - ε ^ 2 / 2 := by nlinarith
  have hQsq : (1 - ε ^ 2 / 2) ^ 2 ≤ Q.trace.re ^ 2 :=
    pow_le_pow_left₀ hnn hQge 2
  have h1sub : 1 - Q.trace.re ^ 2 ≤ ε ^ 2 := by nlinarith
  exact Real.sqrt_le_iff.mpr ⟨hε0, h1sub⟩

/-- Extend an orthonormal family indexed by a subtype `S ⊆ β` in `EuclideanSpace ℂ γ`
to an orthonormal family indexed by `β`, provided `card β ≤ card γ`. -/
private lemma exists_orthonormal_extension {β γ : Type*} [Fintype β] [Fintype γ]
    [DecidableEq β] [DecidableEq γ]
    (hcard : Fintype.card β ≤ Fintype.card γ)
    (P : β → Prop) [DecidablePred P]
    (v : {p : β // P p} → EuclideanSpace ℂ γ)
    (hv : Orthonormal ℂ v) :
    ∃ w : β → EuclideanSpace ℂ γ,
      Orthonormal ℂ w ∧ ∀ p (hp : P p), w p = v ⟨p, hp⟩ := by
  classical
  have hinj : Function.Injective v := hv.linearIndependent.injective
  let S : Set (EuclideanSpace ℂ γ) := Set.range v
  have hS : Orthonormal ℂ ((↑) : S → EuclideanSpace ℂ γ) := by
    rw [orthonormal_iff_ite]
    rintro ⟨x, ⟨a, rfl⟩⟩ ⟨y, ⟨b, rfl⟩⟩
    have := (orthonormal_iff_ite.mp hv) a b
    simpa [Subtype.ext_iff, hinj.eq_iff] using this
  obtain ⟨Y, b, hSY, hb⟩ := hS.exists_orthonormalBasis_extension
  -- b is an OrthonormalBasis Y ℂ (EuclideanSpace ℂ γ), with S ⊆ Y and b y = y for y ∈ Y
  have hcardY : Fintype.card Y = Fintype.card γ := by
    have := Module.finrank_eq_card_basis b.toBasis
    simpa [finrank_euclideanSpace] using this.symm
  -- Build an embedding of `{p // ¬ P p}` into `{y : Y // (y : EuclideanSpace ℂ γ) ∉ S}`
  let Y_in : Finset Y := Finset.univ.filter (fun y : Y => (y : EuclideanSpace ℂ γ) ∈ S)
  let Y_out : Finset Y := Finset.univ.filter (fun y : Y => (y : EuclideanSpace ℂ γ) ∉ S)
  have hYin_card : Y_in.card = Fintype.card {p : β // P p} := by
    have hbij : Finset.card (Finset.univ : Finset {p : β // P p}) = Y_in.card := by
      refine Finset.card_bij (fun a _ => ⟨v a, hSY ⟨a, rfl⟩⟩) ?_ ?_ ?_
      · intro a _
        exact Finset.mem_filter.mpr ⟨Finset.mem_univ _, ⟨a, rfl⟩⟩
      · intro a₁ _ a₂ _ h
        exact hinj (congrArg Subtype.val h)
      · intro y hy
        simp only [Y_in, Finset.mem_filter, Finset.mem_univ, true_and, S, Set.mem_range] at hy
        obtain ⟨a, ha⟩ := hy
        exact ⟨a, Finset.mem_univ a, Subtype.ext ha⟩
    simpa using hbij.symm
  have hYsplit : Y_in.card + Y_out.card = Fintype.card Y := by
    simpa [Y_in, Y_out] using
      Finset.card_filter_add_card_filter_not (s := (Finset.univ : Finset Y))
        (p := fun y : Y => (y : EuclideanSpace ℂ γ) ∈ S)
  have hBsplit : Fintype.card {p : β // P p} + Fintype.card {p : β // ¬ P p} = Fintype.card β := by
    simpa [Fintype.card_subtype] using
      Finset.card_filter_add_card_filter_not (s := (Finset.univ : Finset β)) (p := P)
  have hle : Fintype.card {p : β // ¬ P p} ≤ Fintype.card Y_out := by
    rw [Fintype.card_coe]
    omega
  obtain ⟨f⟩ := Function.Embedding.nonempty_of_card_le hle
  let w : β → EuclideanSpace ℂ γ := fun p =>
    if hp : P p then v ⟨p, hp⟩ else b (f ⟨p, hp⟩).1
  refine ⟨w, ?_, fun p hp => by simp [w, hp]⟩
  -- Every w p is b (g p) for an injective g : β → Y
  let g : β → Y := fun p =>
    if hp : P p then ⟨v ⟨p, hp⟩, hSY ⟨⟨p, hp⟩, rfl⟩⟩ else (f ⟨p, hp⟩).1
  have hwg : ∀ p, w p = b (g p) := by
    intro p
    by_cases hp : P p
    · simp only [w, g, hp, ↓reduceDIte]
      exact (congrFun hb ⟨v ⟨p, hp⟩, hSY ⟨⟨p, hp⟩, rfl⟩⟩).symm
    · simp [w, g, hp]
  have hg_inj : Function.Injective g := by
    intro p₁ p₂ h
    by_cases h1 : P p₁ <;> by_cases h2 : P p₂
    · simp only [g, h1, h2, ↓reduceDIte, Subtype.mk.injEq] at h
      exact congrArg Subtype.val (hinj h)
    · exfalso
      simp only [g, h1, h2, ↓reduceDIte] at h
      have hmem : ((f ⟨p₂, h2⟩).1 : EuclideanSpace ℂ γ) ∉ S :=
        (Finset.mem_filter.mp (f ⟨p₂, h2⟩).2).2
      rw [← h] at hmem
      exact hmem ⟨⟨p₁, h1⟩, rfl⟩
    · exfalso
      simp only [g, h1, h2, ↓reduceDIte] at h
      have hmem : ((f ⟨p₁, h1⟩).1 : EuclideanSpace ℂ γ) ∉ S :=
        (Finset.mem_filter.mp (f ⟨p₁, h1⟩).2).2
      rw [h] at hmem
      exact hmem ⟨⟨p₂, h2⟩, rfl⟩
    · simp only [g, h1, h2, ↓reduceDIte] at h
      have hsub : f ⟨p₁, h1⟩ = f ⟨p₂, h2⟩ := Subtype.ext h
      exact congrArg Subtype.val (f.injective hsub)
  rw [show w = b ∘ g from funext hwg]
  exact b.orthonormal.comp g hg_inj

/-- Reverse Uhlmann theorem: small purified distance yields an environment isometry `W`
aligning the two purifications. -/
private lemma uhlmann_of_purifiedDistanceAtMost {α β γ : Type} [Fintype α] [Fintype β] [Fintype γ]
    [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    (hcard : Fintype.card β ≤ Fintype.card γ)
    (A : Matrix α β ℂ) (B : Matrix α γ ℂ)
    (hA : (A * Aᴴ).trace = 1) (hB : (B * Bᴴ).trace = 1)
    {ε : ℝ} (hε0 : 0 ≤ ε)
    (hPD : PurifiedDistanceAtMost (B * Bᴴ) (A * Aᴴ) ε) :
    ∃ W : Matrix β γ ℂ, W * Wᴴ = 1 ∧ frobSq (B - A * W) ≤ 2 * ε ^ 2 := by
  obtain ⟨P, Q, hP, hQ, hPP, hQQ, hsqrt⟩ := hPD
  -- Diagonalize S = (Aᴴ * B) * (Aᴴ * B)ᴴ
  obtain ⟨U, lam, hU, hlam, hS⟩ :=
    exists_unitary_diagonal_of_posSemidef (Matrix.posSemidef_self_mul_conjTranspose (Aᴴ * B))
  set X : Matrix β γ ℂ := Uᴴ * (Aᴴ * B)
  have hXX : X * Xᴴ = Matrix.diagonal (fun p => (lam p : ℂ)) := by
    calc X * Xᴴ = Uᴴ * ((Aᴴ * B) * (Aᴴ * B)ᴴ) * U := by
          simp [X, Matrix.conjTranspose_mul, Matrix.mul_assoc]
      _ = (Uᴴ * U) * Matrix.diagonal (fun p => (lam p : ℂ)) * (Uᴴ * U) := by
          rw [hS]; simp [Matrix.mul_assoc]
      _ = Matrix.diagonal (fun p => (lam p : ℂ)) := by
          rw [unitary_conjTranspose_mul hU, Matrix.one_mul, Matrix.mul_one]
  -- Orthonormal rows for indices with lam p > 0
  let v : {p : β // 0 < lam p} → EuclideanSpace ℂ γ := fun p =>
    WithLp.toLp 2 (fun c => ((Real.sqrt (lam p.1) : ℝ) : ℂ)⁻¹ * X p.1 c)
  have hv : Orthonormal ℂ v := by
    rw [orthonormal_iff_ite]
    intro p₁ p₂
    rw [EuclideanSpace.inner_eq_star_dotProduct]
    simp only [v, dotProduct, Pi.star_apply, star_mul', star_inv₀, Complex.star_def,
      Complex.conj_ofReal]
    have hdot : ∑ c : γ, X p₂.1 c * star (X p₁.1 c) = (X * Xᴴ) p₂.1 p₁.1 := by
      simp [Matrix.mul_apply, Matrix.conjTranspose_apply]
    have hsum : ∑ c : γ,
        ((Real.sqrt (lam p₂.1) : ℂ)⁻¹ * X p₂.1 c) *
          ((Real.sqrt (lam p₁.1) : ℂ)⁻¹ * (starRingEnd ℂ) (X p₁.1 c)) =
        (Real.sqrt (lam p₁.1) : ℂ)⁻¹ * (Real.sqrt (lam p₂.1) : ℂ)⁻¹ *
          (X * Xᴴ) p₂.1 p₁.1 := by
      rw [← hdot, Finset.mul_sum]
      refine Finset.sum_congr rfl fun c _ => ?_
      simp [Complex.star_def]; ring
    calc ∑ c : γ,
          (Real.sqrt (lam p₂.1) : ℂ)⁻¹ * X p₂.1 c *
            ((Real.sqrt (lam p₁.1) : ℂ)⁻¹ * (starRingEnd ℂ) (X p₁.1 c))
        = (Real.sqrt (lam p₁.1) : ℂ)⁻¹ * (Real.sqrt (lam p₂.1) : ℂ)⁻¹ *
            (X * Xᴴ) p₂.1 p₁.1 := hsum
      _ = (Real.sqrt (lam p₁.1) : ℂ)⁻¹ * (Real.sqrt (lam p₂.1) : ℂ)⁻¹ *
            Matrix.diagonal (fun p => (lam p : ℂ)) p₂.1 p₁.1 := by rw [hXX]
      _ = if p₁ = p₂ then 1 else 0 := by
          by_cases h : p₁ = p₂
          · subst h
            simp only [↓reduceIte, Matrix.diagonal_apply_eq]
            have hpos : (Real.sqrt (lam p₁.1) : ℂ) ≠ 0 := by
              exact_mod_cast (Real.sqrt_pos.mpr p₁.2).ne'
            have hsq : (Real.sqrt (lam p₁.1) : ℂ) * (Real.sqrt (lam p₁.1) : ℂ) = (lam p₁.1 : ℂ) := by
              exact_mod_cast Real.mul_self_sqrt (le_of_lt p₁.2)
            rw [← hsq]
            field_simp [hpos]
          · have hne : p₂.1 ≠ p₁.1 := fun heq => h (Subtype.ext heq.symm)
            simp [h, hne]
  obtain ⟨w, hw, hw_ext⟩ := exists_orthonormal_extension hcard (fun p => 0 < lam p) v hv
  let V₀ : Matrix β γ ℂ := Matrix.of fun p c => (w p).ofLp c
  have hV₀ : V₀ * V₀ᴴ = 1 := by
    ext p₁ p₂
    have horth := (orthonormal_iff_ite.mp hw) p₂ p₁
    rw [EuclideanSpace.inner_eq_star_dotProduct] at horth
    simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.one_apply, V₀,
      Matrix.of_apply]
    change ∑ x, (w p₁).ofLp x * star ((w p₂).ofLp x) = if p₁ = p₂ then 1 else 0
    simpa [dotProduct, Pi.star_apply, eq_comm] using horth
  set W : Matrix β γ ℂ := U * V₀
  have hW : W * Wᴴ = 1 := by
    calc W * Wᴴ = U * (V₀ * V₀ᴴ) * Uᴴ := by simp [W, Matrix.conjTranspose_mul, Matrix.mul_assoc]
      _ = U * Uᴴ := by rw [hV₀, Matrix.mul_one]
      _ = 1 := unitary_mul_conjTranspose hU
  -- Compute Re Tr((A * W)ᴴ * B) = ∑ p, √(lam p)
  have htr_re : ((A * W)ᴴ * B).trace.re = ∑ p, Real.sqrt (lam p) := by
    have htr_eq : ((A * W)ᴴ * B).trace = (V₀ᴴ * X).trace := by
      calc ((A * W)ᴴ * B).trace = (V₀ᴴ * (Uᴴ * (Aᴴ * B))).trace := by
            simp [W, Matrix.conjTranspose_mul, Matrix.mul_assoc]
        _ = (V₀ᴴ * X).trace := rfl
    have htr_eq' : (V₀ᴴ * X).trace = (X * V₀ᴴ).trace := Matrix.trace_mul_comm _ _
    rw [htr_eq, htr_eq', Matrix.trace, Complex.re_sum]
    refine Finset.sum_congr rfl fun p _ => ?_
    simp only [Matrix.diag, Matrix.mul_apply, Matrix.conjTranspose_apply, V₀, Matrix.of_apply]
    by_cases hp : 0 < lam p
    · have hw_p := hw_ext p hp
      simp_rw [hw_p]
      simp only [v, WithLp.ofLp_toLp, star_mul', star_inv₀, Complex.star_def, Complex.conj_ofReal]
      have hrow : ∑ c : γ, X p c * (starRingEnd ℂ) (X p c) = (lam p : ℂ) := by
        have h := congrArg (fun M => M p p) hXX
        simpa [Matrix.mul_apply, Matrix.conjTranspose_apply, Complex.star_def] using h
      have hcalc : ∑ c : γ, X p c * ((Real.sqrt (lam p) : ℂ)⁻¹ * (starRingEnd ℂ) (X p c)) =
          (Real.sqrt (lam p) : ℂ) := by
        have h1 : ∑ c : γ, X p c * ((Real.sqrt (lam p) : ℂ)⁻¹ * (starRingEnd ℂ) (X p c)) =
            (Real.sqrt (lam p) : ℂ)⁻¹ * ∑ c : γ, X p c * (starRingEnd ℂ) (X p c) := by
          rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun c _ => by ring
        rw [h1, hrow]
        have hpos : (Real.sqrt (lam p) : ℂ) ≠ 0 := by
          exact_mod_cast (Real.sqrt_pos.mpr hp).ne'
        have hsq : (Real.sqrt (lam p) : ℂ) * (Real.sqrt (lam p) : ℂ) = (lam p : ℂ) := by
          exact_mod_cast Real.mul_self_sqrt (le_of_lt hp)
        rw [← hsq]
        field_simp [hpos]
      rw [hcalc]
      simp
    · have h0 : lam p = 0 := le_antisymm (not_lt.mp hp) (hlam p)
      have hrow0 : ∀ c : γ, X p c = 0 := by
        have h := congrArg (fun M => (M p p).re) hXX
        simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.diagonal_apply_eq,
          h0, Complex.ofReal_zero, Complex.zero_re, Complex.re_sum] at h
        have hsum0 : ∑ c : γ, Complex.normSq (X p c) = 0 := by
          rw [← h]
          refine Finset.sum_congr rfl fun c _ => ?_
          simp [Complex.normSq_apply, Complex.mul_re]
        intro c
        exact Complex.normSq_eq_zero.mp
          ((Finset.sum_eq_zero_iff_of_nonneg fun _ _ => Complex.normSq_nonneg _).mp hsum0 c
            (Finset.mem_univ c))
      simp only [h0, Real.sqrt_zero, hrow0, zero_mul, Finset.sum_const_zero, Complex.zero_re]
  -- Relate ∑ p, √(lam p) to Q.trace.re
  have hQeq : Q.trace.re = ∑ p, Real.sqrt (lam p) := by
    have hQQ' : Q * Q = (P * A) * (P * A)ᴴ := by
      rw [hQQ, Matrix.conjTranspose_mul, hP.isHermitian.eq]; simp only [Matrix.mul_assoc]
    have hPA : (P * A)ᴴ * (P * A) = (Aᴴ * B) * (Aᴴ * B)ᴴ := by
      calc (P * A)ᴴ * (P * A) = Aᴴ * (P * P) * A := by
            rw [Matrix.conjTranspose_mul, hP.isHermitian.eq]; simp [Matrix.mul_assoc]
        _ = Aᴴ * (B * Bᴴ) * A := by rw [hPP]
        _ = (Aᴴ * B) * (Aᴴ * B)ᴴ := by simp [Matrix.conjTranspose_mul, Matrix.mul_assoc]
    let Q₂ : Matrix β β ℂ := U * Matrix.diagonal (fun p => ((Real.sqrt (lam p) : ℝ) : ℂ)) * Uᴴ
    have hQ₂ : Q₂.PosSemidef :=
      posSemidef_conj_unitary (posSemidef_diagonal_ofReal _ fun p => Real.sqrt_nonneg _)
    have hQ₂Q₂ : Q₂ * Q₂ = (P * A)ᴴ * (P * A) := by
      rw [hPA, hS]
      calc Q₂ * Q₂ = U * (Matrix.diagonal (fun p => ((Real.sqrt (lam p) : ℝ) : ℂ)) *
            Matrix.diagonal (fun p => ((Real.sqrt (lam p) : ℝ) : ℂ))) * Uᴴ := by
            simp only [Q₂, Matrix.mul_assoc]
            rw [← Matrix.mul_assoc Uᴴ U, unitary_conjTranspose_mul hU, Matrix.one_mul]
        _ = U * Matrix.diagonal (fun p => (lam p : ℂ)) * Uᴴ := by
            rw [Matrix.diagonal_mul_diagonal]
            congr 2; ext a b; by_cases h : a = b
            · subst h; simp [← Complex.ofReal_mul, Real.mul_self_sqrt (hlam a)]
            · simp [h]
    rw [trace_sqrt_mul_conjTranspose_eq (P * A) hQ hQQ' hQ₂ hQ₂Q₂]
    simp only [Q₂]
    rw [Matrix.trace_mul_cycle, unitary_conjTranspose_mul hU, Matrix.one_mul,
      Matrix.trace_diagonal, Complex.re_sum]
    simp
  refine ⟨W, hW, ?_⟩
  have hA1 : frobSq (A * W) = 1 := by
    rw [frobSq_mul_isometry_right hW, frobSq_eq_trace_mul_conjTranspose, hA]; simp
  have hB1 : frobSq B = 1 := by
    rw [frobSq_eq_trace_mul_conjTranspose, hB]; simp
  have hsub : frobSq (B - A * W) = 2 - 2 * Q.trace.re := by
    rw [← frobSq_neg, neg_sub, frobSq_sub, hA1, hB1, htr_re, ← hQeq]
    ring
  have hQ0 : 0 ≤ Q.trace.re := posSemidef_trace_re_nonneg hQ
  have hQ1 : Q.trace.re ≤ 1 := by
    have : 0 ≤ frobSq (B - A * W) := frobSq_nonneg _
    linarith
  have h1sub : 1 - Q.trace.re ^ 2 ≤ ε ^ 2 := by
    have hsq : Real.sqrt (1 - Q.trace.re ^ 2) ^ 2 ≤ ε ^ 2 :=
      pow_le_pow_left₀ (Real.sqrt_nonneg _) hsqrt 2
    rw [Real.sq_sqrt (by nlinarith)] at hsq
    exact hsq
  rw [hsub]
  nlinarith

/-- Spectral decomposition of a Gibbs state. -/
private lemma gibbsState_spectral {ι : Type} [Fintype ι] [DecidableEq ι] [Nonempty ι]
    (β : ℝ) {H : Op ι} (hH : H.IsHermitian) :
    ∃ (U : Op ι) (e p : ι → ℝ),
      U ∈ unitary (Op ι) ∧
      H = U * Matrix.diagonal (fun i => (e i : ℂ)) * Uᴴ ∧
      (∀ i, 0 < p i) ∧ (∑ i, p i = 1) ∧
      gibbsState β H = U * Matrix.diagonal (fun i => (p i : ℂ)) * Uᴴ := by
  obtain ⟨U, e, hU, hHe⟩ := exists_unitary_diagonal_of_isHermitian hH
  let u : (Op ι)ˣ :=
    ⟨U, Uᴴ, unitary_mul_conjTranspose hU, unitary_conjTranspose_mul hU⟩
  have hexp : NormedSpace.exp (-(β : ℂ) • H) =
      U * Matrix.diagonal (fun i => ((Real.exp (-β * e i) : ℝ) : ℂ)) * Uᴴ := by
    have hsmul : -(β : ℂ) • H =
        (u : Op ι) * Matrix.diagonal (fun i => ((-β * e i : ℝ) : ℂ)) * ↑u⁻¹ := by
      rw [hHe]
      change -(β : ℂ) • (U * Matrix.diagonal (fun i => (e i : ℂ)) * Uᴴ) =
        U * Matrix.diagonal (fun i => ((-β * e i : ℝ) : ℂ)) * Uᴴ
      rw [← Matrix.smul_mul, ← Matrix.mul_smul, ← Matrix.diagonal_smul]
      congr 2; ext i j
      by_cases h : i = j
      · subst h; simp [mul_comm]
      · simp [h]
    rw [hsmul, Matrix.exp_units_conj u, Matrix.exp_diagonal]
    change U * Matrix.diagonal (NormedSpace.exp (fun i => ((-β * e i : ℝ) : ℂ))) * Uᴴ = _
    have hpi : ∀ i : ι, NormedSpace.exp (fun j => ((-β * e j : ℝ) : ℂ)) i =
        ((Real.exp (-β * e i) : ℝ) : ℂ) := by
      intro i
      have h := NormedSpace.map_exp (Pi.evalRingHom (fun _ : ι => ℂ) i) (continuous_apply i)
        (fun j => ((-β * e j : ℝ) : ℂ))
      simpa [Complex.exp_eq_exp_ℂ, Complex.ofReal_exp] using h.symm
    congr 2; ext i j
    by_cases h : i = j
    · subst h
      simp only [Matrix.diagonal_apply_eq, hpi i]
    · simp [h]
  set Z : ℝ := ∑ i, Real.exp (-β * e i)
  have hZpos : 0 < Z :=
    Finset.sum_pos (fun i _ => Real.exp_pos _) Finset.univ_nonempty
  have htr : (NormedSpace.exp (-(β : ℂ) • H)).trace = (Z : ℂ) := by
    rw [hexp, Matrix.trace_mul_cycle, unitary_conjTranspose_mul hU, Matrix.one_mul,
      Matrix.trace_diagonal]
    simp [Z]
  refine ⟨U, e, fun i => Real.exp (-β * e i) / Z, hU, hHe,
    fun i => div_pos (Real.exp_pos _) hZpos, ?_, ?_⟩
  · rw [← Finset.sum_div, div_self hZpos.ne']
  · change (NormedSpace.exp (-(β : ℂ) • H)).trace⁻¹ • NormedSpace.exp (-(β : ℂ) • H) = _
    rw [htr, hexp, ← Matrix.smul_mul, ← Matrix.mul_smul, ← Matrix.diagonal_smul]
    congr 2; ext i j
    by_cases h : i = j
    · subst h
      simp only [Matrix.diagonal_apply_eq, Pi.smul_apply, smul_eq_mul, Complex.ofReal_div]
      ring
    · simp [h]

private lemma gibbsState_fin_one (β : ℝ) :
    gibbsState β (0 : Op (Fin 1)) = 1 := by
  unfold gibbsState
  simp [NormedSpace.exp_zero]

/-- Pure state density matrix and QFI upper bound `4 * ‖H_R v‖^2`. -/
private lemma isDensity_pure_state {ι : Type} [Fintype ι] [DecidableEq ι]
    (v : ι → ℂ) (hv : ∑ i, Complex.normSq (v i) = 1) :
    IsDensity (Matrix.of fun i j => v i * star (v j)) := by
  let M : Matrix ι (Fin 1) ℂ := Matrix.of fun i _ => v i
  have hM : (Matrix.of fun i j => v i * star (v j)) = M * Mᴴ := by
    ext i j; simp [M, Matrix.mul_apply, Matrix.conjTranspose_apply]
  refine ⟨hM ▸ Matrix.posSemidef_self_mul_conjTranspose M, ?_⟩
  simp only [Matrix.trace, Matrix.diag, Matrix.of_apply]
  have h1 : ∀ i, v i * star (v i) = (Complex.normSq (v i) : ℂ) := by
    intro i; rw [mul_comm, Complex.star_def, Complex.conj_mul']
    norm_cast; exact Complex.sq_norm (v i)
  simp_rw [h1]
  rw [← Complex.ofReal_sum, hv, Complex.ofReal_one]

private lemma hasQFI_pure_state {r : ℕ}
    (v : Fin (r + 1) → ℂ) (hv : ∑ i, Complex.normSq (v i) = 1)
    (H_R : Op (Fin (r + 1))) (hH_R : H_R.IsHermitian) :
    ∃ cost : ℝ,
      HasQuantumFisherInformation (Matrix.of fun i j => v i * star (v j)) H_R cost ∧
      cost ≤ 4 * ∑ i, Complex.normSq ((H_R *ᵥ v) i) := by
  let v₀ : {i : Fin (r + 1) // i = 0} → EuclideanSpace ℂ (Fin (r + 1)) :=
    fun _ => WithLp.toLp 2 v
  have hv₀ : Orthonormal ℂ v₀ := by
    rw [orthonormal_iff_ite]
    intro a b
    have hab : a = b := Subtype.ext (a.2.trans b.2.symm)
    subst hab
    simp only [↓reduceIte, EuclideanSpace.inner_eq_star_dotProduct, v₀, dotProduct, Pi.star_apply]
    have h1 : ∀ i, v i * star (v i) = (Complex.normSq (v i) : ℂ) := by
      intro i; rw [mul_comm, Complex.star_def, Complex.conj_mul']
      norm_cast; exact Complex.sq_norm (v i)
    simp_rw [h1]
    rw [← Complex.ofReal_sum, hv, Complex.ofReal_one]
  obtain ⟨w, hw, hw0⟩ := exists_orthonormal_extension (le_refl _) (fun i : Fin (r + 1) => i = 0) v₀ hv₀
  let Q : Op (Fin (r + 1)) := Matrix.of fun i j => (w j).ofLp i
  have hQ_unitary : Q ∈ unitary (Op (Fin (r + 1))) := by
    have hQQ : Qᴴ * Q = 1 := by
      ext i j
      have horth := (orthonormal_iff_ite.mp hw) i j
      rw [EuclideanSpace.inner_eq_star_dotProduct] at horth
      simp only [Q, Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.one_apply,
        Matrix.of_apply, dotProduct, Pi.star_apply] at horth ⊢
      convert horth using 1
      refine Finset.sum_congr rfl fun l _ => mul_comm _ _
    exact ⟨hQQ, mul_eq_one_comm.mp hQQ⟩
  let p : Fin (r + 1) → ℝ := fun i => if i = 0 then 1 else 0
  have hp_nn : ∀ i, 0 ≤ p i := fun i => by by_cases h : i = 0 <;> simp [p, h]
  have hcol0 : ∀ i, Q i 0 = v i := by
    intro i
    have := hw0 0 rfl
    simp [Q, this, v₀]
  have hρ : (Matrix.of fun i j => v i * star (v j)) = Q * Matrix.diagonal (fun i => (p i : ℂ)) * Qᴴ := by
    ext i j
    simp only [Matrix.of_apply]
    rw [Matrix.mul_apply]
    simp only [Matrix.mul_diagonal, Matrix.conjTranspose_apply]
    rw [Finset.sum_eq_single (0 : Fin (r + 1))]
    · simp [p, hcol0]
    · intro k _ hk; simp [p, hk]
    · intro h; exact absurd (Finset.mem_univ _) h
  set A : Op (Fin (r + 1)) := Qᴴ * H_R * Q
  have hA_herm : A.IsHermitian := by
    have h1 : Aᴴ = A := by
      simp [A, Matrix.conjTranspose_mul, hH_R.eq, Matrix.mul_assoc]
    exact h1
  let cost : ℝ := 2 * ∑ i, ∑ j,
    if 0 < p i + p j then
      (p i - p j) ^ 2 / (p i + p j) * Complex.normSq (A i j)
    else 0
  refine ⟨cost, ⟨Q, p, hQ_unitary, hp_nn, hρ, rfl⟩, ?_⟩
  have hcost_le : cost ≤ 4 * ∑ i, Complex.normSq (A i 0) := by
    have hterm : ∀ i j : Fin (r + 1),
        (if 0 < p i + p j then
          (p i - p j) ^ 2 / (p i + p j) * Complex.normSq (A i j)
        else 0) =
        (if i = 0 ∧ j ≠ 0 then Complex.normSq (A 0 j)
         else if i ≠ 0 ∧ j = 0 then Complex.normSq (A i 0)
         else 0) := by
      intro i j
      by_cases hi : i = 0 <;> by_cases hj : j = 0
      · subst hi; subst hj; simp [p]
      · subst hi; simp [p, hj]
      · subst hj; simp [p, hi]
      · simp [p, hi, hj]
    have hsym : ∀ j, Complex.normSq (A 0 j) = Complex.normSq (A j 0) := by
      intro j
      have hAj : (starRingEnd ℂ) (A 0 j) = A j 0 := hA_herm.apply j 0
      rw [← hAj, Complex.normSq_conj]
    calc cost = 2 * ∑ i, ∑ j,
            (if i = 0 ∧ j ≠ 0 then Complex.normSq (A 0 j)
             else if i ≠ 0 ∧ j = 0 then Complex.normSq (A i 0)
             else 0) := by simp_rw [cost, hterm]
      _ = 2 * ((∑ j, if j ≠ 0 then Complex.normSq (A 0 j) else 0) +
               (∑ i, if i ≠ 0 then Complex.normSq (A i 0) else 0)) := by
          congr 1
          have h1 : ∀ i : Fin (r + 1),
              (∑ j, if i = 0 ∧ j ≠ 0 then Complex.normSq (A 0 j)
                    else if i ≠ 0 ∧ j = 0 then Complex.normSq (A i 0) else 0) =
              (if i = 0 then ∑ j, if j ≠ 0 then Complex.normSq (A 0 j) else 0
               else Complex.normSq (A i 0)) := by
            intro i
            by_cases hi : i = 0
            · subst hi; simp
            · simp only [hi, false_and, ↓reduceIte, ne_eq, not_false_eq_true, true_and]
              rw [Finset.sum_eq_single (0 : Fin (r + 1))]
              · simp
              · intro j _ hj; simp [hj]
              · intro h; exact absurd (Finset.mem_univ _) h
          simp_rw [h1]
          rw [Finset.sum_ite]
          congr 1
          · simp [Finset.filter_eq']
          · symm; rw [Finset.sum_ite]; simp
      _ = 4 * ∑ i, if i ≠ 0 then Complex.normSq (A i 0) else 0 := by
          simp_rw [hsym]; ring
      _ ≤ 4 * ∑ i, Complex.normSq (A i 0) := by
          refine mul_le_mul_of_nonneg_left ?_ (by norm_num)
          refine Finset.sum_le_sum fun i _ => ?_
          by_cases h : i = 0
          · simp [h, Complex.normSq_nonneg]
          · simp [h]
  have hnorm_eq : ∑ i, Complex.normSq (A i 0) = ∑ i, Complex.normSq ((H_R *ᵥ v) i) := by
    have hcol : ∀ i, A i 0 = (Qᴴ *ᵥ (H_R *ᵥ v)) i := by
      intro i
      simp only [A, Matrix.mul_assoc, Matrix.mul_apply, Matrix.mulVec, dotProduct]
      refine Finset.sum_congr rfl fun j _ => ?_
      congr 1
      refine Finset.sum_congr rfl fun l _ => ?_
      rw [hcol0]
    simp_rw [hcol]
    have h1 : ∑ i, Complex.normSq ((Qᴴ *ᵥ (H_R *ᵥ v)) i) =
        frobSq (Qᴴ * Matrix.of (fun i (_ : Fin 1) => (H_R *ᵥ v) i)) := by
      simp [frobSq, Matrix.mul_apply, Matrix.mulVec, dotProduct]
    have h2 : ∑ i, Complex.normSq ((H_R *ᵥ v) i) =
        frobSq (Matrix.of (fun i (_ : Fin 1) => (H_R *ᵥ v) i)) := by
      simp [frobSq]
    rw [h1, h2]
    refine frobSq_mul_isometry_left ?_ _
    simpa using unitary_mul_conjTranspose hQ_unitary
  linarith

/-- Helper: purification of `withReference (X ↦ partialTraceRight (V * X * Vᴴ)) ρ`. -/
private lemma stinespring_purification_eq {ι γ : Type} [Fintype ι] [Fintype γ]
    [DecidableEq ι] [DecidableEq γ] {r : ℕ}
    (V : Matrix (ι × γ) ι ℂ) (ρ R : Op (Fin (r + 1) × ι))
    (hR : R.IsHermitian) (hRR : R * R = ρ) :
    let A : Matrix (Fin (r + 1) × ι) ((Fin (r + 1) × ι) × γ) ℂ :=
      Matrix.of fun (a, i) ((b, j), e) => ∑ p : ι, V (i, e) p * R (a, p) (b, j)
    A * Aᴴ = withReference (fun X => partialTraceRight (V * X * Vᴴ)) ρ := by
  intro A
  ext ⟨a₁, i₁⟩ ⟨a₂, i₂⟩
  simp only [A, withReference, partialTraceRight, Matrix.mul_apply,
    Matrix.conjTranspose_apply, Matrix.of_apply, Fintype.sum_prod_type]
  have hRmul : ∀ p₁ p₂ : ι,
      ∑ b : Fin (r + 1), ∑ j : ι, R (a₁, p₁) (b, j) * star (R (a₂, p₂) (b, j)) =
      ρ (a₁, p₁) (a₂, p₂) := by
    intro p₁ p₂
    have h := congrArg (fun M => M (a₁, p₁) (a₂, p₂)) hRR
    rw [← h, Matrix.mul_apply, Fintype.sum_prod_type]
    refine Finset.sum_congr rfl fun b _ => Finset.sum_congr rfl fun j _ => ?_
    rw [hR.apply (b, j) (a₂, p₂)]
  -- Expand LHS into a single sum over ((b, j), e, p₁, p₂) and RHS into (e, p₂, p₁, b, j)
  have hL : ∑ b : Fin (r + 1), ∑ j : ι, ∑ e : γ,
      (∑ p₁ : ι, V (i₁, e) p₁ * R (a₁, p₁) (b, j)) *
        star (∑ p₂ : ι, V (i₂, e) p₂ * R (a₂, p₂) (b, j)) =
      ∑ x : Fin (r + 1) × ι × γ × ι × ι,
        V (i₁, x.2.2.1) x.2.2.2.1 * (R (a₁, x.2.2.2.1) (x.1, x.2.1) *
          star (R (a₂, x.2.2.2.2) (x.1, x.2.1))) * star (V (i₂, x.2.2.1) x.2.2.2.2) := by
    simp only [Fintype.sum_prod_type]
    refine Finset.sum_congr rfl fun b _ => Finset.sum_congr rfl fun j _ =>
      Finset.sum_congr rfl fun e _ => ?_
    rw [star_sum, Finset.sum_mul]
    refine Finset.sum_congr rfl fun p₁ _ => ?_
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun p₂ _ => ?_
    rw [star_mul']; ring
  have hR' : ∑ e : γ, ∑ p₂ : ι,
      (∑ p₁ : ι, V (i₁, e) p₁ * ρ (a₁, p₁) (a₂, p₂)) * star (V (i₂, e) p₂) =
      ∑ y : γ × ι × ι × Fin (r + 1) × ι,
        V (i₁, y.1) y.2.2.1 * (R (a₁, y.2.2.1) (y.2.2.2.1, y.2.2.2.2) *
          star (R (a₂, y.2.1) (y.2.2.2.1, y.2.2.2.2))) * star (V (i₂, y.1) y.2.1) := by
    simp only [Fintype.sum_prod_type]
    refine Finset.sum_congr rfl fun e _ => Finset.sum_congr rfl fun p₂ _ => ?_
    rw [Finset.sum_mul]
    refine Finset.sum_congr rfl fun p₁ _ => ?_
    rw [← hRmul p₁ p₂, Finset.mul_sum, Finset.sum_mul]
    refine Finset.sum_congr rfl fun b _ => ?_
    rw [Finset.mul_sum, Finset.sum_mul]
  rw [hL, hR']
  let eqv : (Fin (r + 1) × ι × γ × ι × ι) ≃ (γ × ι × ι × Fin (r + 1) × ι) :=
    { toFun := fun (b, j, e, p₁, p₂) => (e, p₂, p₁, b, j)
      invFun := fun (e, p₂, p₁, b, j) => (b, j, e, p₁, p₂)
      left_inv := fun _ => rfl
      right_inv := fun _ => rfl }
  exact Fintype.sum_equiv eqv _ _ (fun _ => rfl)

private lemma stinespring_withReference_trace {ι γ : Type} [Fintype ι] [Fintype γ]
    [DecidableEq ι] [DecidableEq γ] {r : ℕ}
    (V : Matrix (ι × γ) ι ℂ) (hV : Vᴴ * V = 1) (ρ : Op (Fin (r + 1) × ι)) (hρ : ρ.trace = 1) :
    (withReference (fun X => partialTraceRight (V * X * Vᴴ)) ρ).trace = 1 := by
  rw [Matrix.trace]
  simp only [Matrix.diag, withReference, partialTraceRight, Matrix.of_apply,
    Fintype.sum_prod_type]
  have hblock : ∀ a : Fin (r + 1),
      ∑ i : ι, ∑ e : γ,
        (V * (Matrix.of fun p q => ρ (a, p) (a, q)) * Vᴴ) (i, e) (i, e) =
      ∑ p : ι, ρ (a, p) (a, p) := by
    intro a
    let ρa : Op ι := Matrix.of fun p q => ρ (a, p) (a, q)
    have htr : (V * ρa * Vᴴ).trace = ρa.trace := by
      rw [Matrix.trace_mul_cycle, hV, Matrix.one_mul]
    simpa [Matrix.trace, Matrix.diag, Fintype.sum_prod_type, ρa] using htr
  simp_rw [hblock]
  simpa [Matrix.trace, Matrix.diag, Fintype.sum_prod_type] using hρ

/-- If two channels have Stinespring isometries `V₁, V₂ : S → S × E` within Frobenius distance `ε`,
then their worst-case reference-assisted purified distance is at most `ε`. -/
private lemma channelErrorAtMost_of_stinespring_close {ι γ : Type} [Fintype ι] [Fintype γ]
    [DecidableEq ι] [DecidableEq γ]
    (actual target : Op ι → Op ι)
    (V₁ V₂ : Matrix (ι × γ) ι ℂ)
    (hV₁ : V₁ᴴ * V₁ = 1) (hV₂ : V₂ᴴ * V₂ = 1)
    (hact : ∀ X : Op ι, actual X = partialTraceRight (V₁ * X * V₁ᴴ))
    (htgt : ∀ X : Op ι, target X = partialTraceRight (V₂ * X * V₂ᴴ))
    {ε : ℝ} (hε0 : 0 ≤ ε) (hε1 : ε ≤ 1)
    (hdist : frobNorm (V₁ - V₂) ≤ ε) :
    ChannelErrorAtMost actual target ε := by
  intro r ρ hρ
  obtain ⟨R, hR, hRR⟩ := exists_psd_sqrt hρ.1
  let A : Matrix (Fin (r + 1) × ι) ((Fin (r + 1) × ι) × γ) ℂ :=
    Matrix.of fun (a, i) ((b, j), e) => ∑ p : ι, V₁ (i, e) p * R (a, p) (b, j)
  let B : Matrix (Fin (r + 1) × ι) ((Fin (r + 1) × ι) × γ) ℂ :=
    Matrix.of fun (a, i) ((b, j), e) => ∑ p : ι, V₂ (i, e) p * R (a, p) (b, j)
  have hact_fn : actual = fun X => partialTraceRight (V₁ * X * V₁ᴴ) := funext hact
  have htgt_fn : target = fun X => partialTraceRight (V₂ * X * V₂ᴴ) := funext htgt
  have hAA : A * Aᴴ = withReference actual ρ := by
    rw [hact_fn]; exact stinespring_purification_eq V₁ ρ R hR.isHermitian hRR
  have hBB : B * Bᴴ = withReference target ρ := by
    rw [htgt_fn]; exact stinespring_purification_eq V₂ ρ R hR.isHermitian hRR
  have htrA : (A * Aᴴ).trace = 1 := by
    rw [hAA, hact_fn]; exact stinespring_withReference_trace V₁ hV₁ ρ hρ.2
  have htrB : (B * Bᴴ).trace = 1 := by
    rw [hBB, htgt_fn]; exact stinespring_withReference_trace V₂ hV₂ ρ hρ.2
  set D : Matrix (ι × γ) ι ℂ := V₁ - V₂
  let ρS : Op ι := Matrix.of fun p₂ p₁ => ∑ a : Fin (r + 1), ρ (a, p₂) (a, p₁)
  have hρS_psd : ρS.PosSemidef := by
    rw [Matrix.posSemidef_iff_dotProduct_mulVec]
    refine ⟨?_, ?_⟩
    · ext p₂ p₁
      simp only [ρS, Matrix.conjTranspose_apply, Matrix.of_apply, star_sum]
      refine Finset.sum_congr rfl fun a _ => hρ.1.isHermitian.apply (a, p₂) (a, p₁)
    · intro x
      have h1 : star x ⬝ᵥ (ρS *ᵥ x) =
          ∑ a : Fin (r + 1),
            star (fun q : Fin (r + 1) × ι => if q.1 = a then x q.2 else 0) ⬝ᵥ
              (ρ *ᵥ fun q : Fin (r + 1) × ι => if q.1 = a then x q.2 else 0) := by
        simp only [ρS, dotProduct, Matrix.mulVec, Matrix.of_apply, Pi.star_apply,
          Fintype.sum_prod_type]
        have hRside : ∀ a : Fin (r + 1),
            ∑ b : Fin (r + 1), ∑ p₂ : ι,
              star (if b = a then x p₂ else 0) *
                ∑ c : Fin (r + 1), ∑ p₁ : ι, ρ (b, p₂) (c, p₁) * (if c = a then x p₁ else 0) =
            ∑ p₂ : ι, star (x p₂) * ∑ p₁ : ι, ρ (a, p₂) (a, p₁) * x p₁ := by
          intro a
          rw [Finset.sum_eq_single a]
          · simp only [↓reduceIte]
            refine Finset.sum_congr rfl fun p₂ _ => ?_
            congr 1
            rw [Finset.sum_eq_single a]
            · simp
            · intro c _ hc; simp [hc]
            · intro h; exact absurd (Finset.mem_univ _) h
          · intro b _ hb; simp [hb]
          · intro h; exact absurd (Finset.mem_univ _) h
        simp_rw [hRside]
        calc ∑ p₂ : ι, star (x p₂) * ∑ p₁ : ι, (∑ a : Fin (r + 1), ρ (a, p₂) (a, p₁)) * x p₁
            = ∑ p₂ : ι, ∑ p₁ : ι, ∑ a : Fin (r + 1),
                star (x p₂) * (ρ (a, p₂) (a, p₁) * x p₁) := by
              refine Finset.sum_congr rfl fun p₂ _ => ?_
              rw [Finset.mul_sum]
              refine Finset.sum_congr rfl fun p₁ _ => ?_
              rw [Finset.sum_mul, Finset.mul_sum]
          _ = ∑ a : Fin (r + 1), ∑ p₂ : ι, star (x p₂) * ∑ p₁ : ι, ρ (a, p₂) (a, p₁) * x p₁ := by
              conv_lhs => arg 2; ext p₂; rw [Finset.sum_comm]
              rw [Finset.sum_comm]
              refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun p₂ _ => ?_
              rw [Finset.mul_sum]
      rw [h1]
      exact Finset.sum_nonneg fun a _ => hρ.1.dotProduct_mulVec_nonneg _
  have hρS_tr : ρS.trace.re = 1 := by
    have h : ρS.trace = ρ.trace := by
      simp only [ρS, Matrix.trace, Matrix.diag, Matrix.of_apply, Fintype.sum_prod_type]
      exact Finset.sum_comm
    rw [h, hρ.2]; simp
  have hAB_frob : frobSq (A - B) = ((Dᴴ * D) * ρS).trace.re := by
    rw [frobSq_eq_trace_conjTranspose_mul]
    congr 1
    have hRmul : ∀ (a : Fin (r + 1)) (p₂ p₁ : ι),
        ∑ b : Fin (r + 1), ∑ j : ι,
          R (a, p₂) (b, j) * star (R (a, p₁) (b, j)) = ρ (a, p₂) (a, p₁) := by
      intro a p₂ p₁
      have h := congrArg (fun M => M (a, p₂) (a, p₁)) hRR
      rw [← h, Matrix.mul_apply, Fintype.sum_prod_type]
      refine Finset.sum_congr rfl fun b _ => Finset.sum_congr rfl fun j _ => ?_
      rw [hR.isHermitian.apply (b, j) (a, p₁)]
    let F : (Fin (r + 1) × ι × γ × Fin (r + 1) × ι × ι × ι) → ℂ :=
      fun (b, j, e, a, i, p₁, p₂) =>
        star (R (a, p₁) (b, j)) * star (D (i, e) p₁) * (D (i, e) p₂ * R (a, p₂) (b, j))
    have hLHS : ((A - B)ᴴ * (A - B)).trace = ∑ y, F y := by
      simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, Matrix.conjTranspose_apply,
        Matrix.sub_apply, A, B, Matrix.of_apply, Fintype.sum_prod_type, F]
      refine Finset.sum_congr rfl fun b _ => Finset.sum_congr rfl fun j _ =>
        Finset.sum_congr rfl fun e _ => Finset.sum_congr rfl fun a _ =>
        Finset.sum_congr rfl fun i _ => ?_
      have hdiff : ∀ (M₁ M₂ : Matrix (ι × γ) ι ℂ),
          (∑ p : ι, M₁ (i, e) p * R (a, p) (b, j)) - (∑ p : ι, M₂ (i, e) p * R (a, p) (b, j)) =
          ∑ p : ι, (M₁ - M₂) (i, e) p * R (a, p) (b, j) := by
        intro M₁ M₂
        rw [← Finset.sum_sub_distrib]
        refine Finset.sum_congr rfl fun p _ => by simp [sub_mul]
      rw [hdiff V₁ V₂, star_sum, Finset.sum_mul]
      refine Finset.sum_congr rfl fun p₁ _ => ?_
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun p₂ _ => ?_
      rw [star_mul']; change _ = star (R (a, p₁) (b, j)) * star ((V₁ - V₂) (i, e) p₁) * _
      ring
    have hRHS : ((Dᴴ * D) * ρS).trace =
        ∑ x : ι × ι × ι × γ × Fin (r + 1) × Fin (r + 1) × ι,
          F (x.2.2.2.2.2.1, x.2.2.2.2.2.2, x.2.2.2.1, x.2.2.2.2.1, x.2.2.1, x.1, x.2.1) := by
      simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, Matrix.conjTranspose_apply,
        ρS, Matrix.of_apply, Fintype.sum_prod_type, F]
      refine Finset.sum_congr rfl fun p₁ _ => Finset.sum_congr rfl fun p₂ _ => ?_
      rw [Finset.sum_mul]
      refine Finset.sum_congr rfl fun i _ => ?_
      rw [Finset.sum_mul]
      refine Finset.sum_congr rfl fun e _ => ?_
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun a _ => ?_
      rw [← hRmul a p₂ p₁, Finset.mul_sum]
      refine Finset.sum_congr rfl fun b _ => ?_
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun j _ => by ring
    rw [hLHS, hRHS]
    let eqv : (Fin (r + 1) × ι × γ × Fin (r + 1) × ι × ι × ι) ≃
        (ι × ι × ι × γ × Fin (r + 1) × Fin (r + 1) × ι) :=
      { toFun := fun (b, j, e, a, i, p₁, p₂) => (p₁, p₂, i, e, a, b, j)
        invFun := fun (p₁, p₂, i, e, a, b, j) => (b, j, e, a, i, p₁, p₂)
        left_inv := fun _ => rfl
        right_inv := fun _ => rfl }
    exact Fintype.sum_equiv eqv _ _ (fun _ => rfl)
  have hdistAB : frobNorm (A - B) ≤ ε := by
    have hle : frobSq (A - B) ≤ frobSq D := by
      rw [hAB_frob]
      calc ((Dᴴ * D) * ρS).trace.re ≤ (Dᴴ * D).trace.re * ρS.trace.re :=
            posSemidef_trace_mul_le (Matrix.posSemidef_conjTranspose_mul_self D) hρS_psd
        _ = frobSq D := by rw [hρS_tr, mul_one, frobSq_eq_trace_conjTranspose_mul]
    exact (Real.sqrt_le_sqrt hle).trans hdist
  rw [← hAA, ← hBB]
  exact purifiedDistanceAtMost_of_purifications A B htrA htrB hε0 hε1 hdistAB

end Helpers

/-! ### Section 2: Lower Bound (`¬ HasFirstMomentMatch → QuadraticCoherenceLowerBound`) -/

section LowerBound

/-- Reduce any trace-preserving Kraus family with `¬ HasFirstMomentMatch` to a minimal
Frobenius-orthogonal Kraus family `K' : Fin (m + 1) → Op (Fin (s + 1))` with positive
Frobenius norms `γ p > 0`, inducing the same channel and still failing `HasFirstMomentMatch`. -/
private lemma exists_minimal_kraus {s k : ℕ}
    (H : Op (Fin (s + 1))) (K : Fin (k + 1) → Op (Fin (s + 1)))
    (hTP : IsTracePreserving K) (hno : ¬ HasFirstMomentMatch H K) :
    ∃ (m : ℕ) (K' : Fin (m + 1) → Op (Fin (s + 1))) (γ : Fin (m + 1) → ℝ),
      (∀ p, 0 < γ p) ∧
      (∀ p q, ((K' p)ᴴ * K' q).trace = if p = q then (γ p : ℂ) else 0) ∧
      krausChannel K' = krausChannel K ∧
      IsTracePreserving K' ∧
      ¬ HasFirstMomentMatch H K' := by
  -- Build Gram matrix G i j = Tr((K i)ᴴ * K j) = (Mᴴ * M) i j
  let M : Matrix (Fin (s + 1) × Fin (s + 1)) (Fin (k + 1)) ℂ :=
    Matrix.of fun (a, c) i => K i a c
  let G : Op (Fin (k + 1)) := Mᴴ * M
  have hG_entry : ∀ i j, G i j = ((K i)ᴴ * K j).trace := by
    intro i j
    simp only [G, M, Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.of_apply,
      Matrix.trace, Matrix.diag, Fintype.sum_prod_type]
    rw [Finset.sum_comm]
  obtain ⟨Q, γ₀, hQ, hγ₀, hG_diag⟩ :=
    exists_unitary_diagonal_of_posSemidef (Matrix.posSemidef_conjTranspose_mul_self M)
  let Ktilde : Fin (k + 1) → Op (Fin (s + 1)) := fun r => ∑ i, Q i r • K i
  have hKtilde_orth : ∀ r₁ r₂,
      ((Ktilde r₁)ᴴ * Ktilde r₂).trace = if r₁ = r₂ then (γ₀ r₁ : ℂ) else 0 := by
    intro r₁ r₂
    have h1 : ((Ktilde r₁)ᴴ * Ktilde r₂).trace = (Qᴴ * G * Q) r₁ r₂ := by
      simp only [Ktilde, Matrix.conjTranspose_sum, Matrix.conjTranspose_smul,
        Finset.sum_mul, Finset.mul_sum, Matrix.smul_mul, Matrix.mul_smul,
        Matrix.trace_sum, Matrix.trace_smul, smul_eq_mul]
      calc ∑ j, ∑ i, Q j r₂ * (star (Q i r₁) * ((K i)ᴴ * K j).trace)
          = ∑ j, (∑ i, star (Q i r₁) * G i j) * Q j r₂ := by
            refine Finset.sum_congr rfl fun j _ => ?_
            rw [Finset.sum_mul]
            refine Finset.sum_congr rfl fun i _ => ?_
            rw [hG_entry]; ring
        _ = (Qᴴ * G * Q) r₁ r₂ := by
            simp [Matrix.mul_apply, Matrix.conjTranspose_apply]
    have h2 : Qᴴ * G * Q = Matrix.diagonal (fun r => (γ₀ r : ℂ)) := by
      simp only [G]
      rw [hG_diag]
      calc Qᴴ * (Q * Matrix.diagonal (fun r => (γ₀ r : ℂ)) * Qᴴ) * Q
          = (Qᴴ * Q) * Matrix.diagonal (fun r => (γ₀ r : ℂ)) * (Qᴴ * Q) := by
            simp only [Matrix.mul_assoc]
        _ = Matrix.diagonal (fun r => (γ₀ r : ℂ)) := by
            rw [unitary_conjTranspose_mul hQ, Matrix.one_mul, Matrix.mul_one]
    rw [h1, h2, Matrix.diagonal_apply]
  have hKtilde_zero : ∀ r, γ₀ r = 0 → Ktilde r = 0 := by
    intro r hr
    have hf : frobNorm (Ktilde r) = 0 := by
      rw [frobNorm, frobSq_eq_trace_conjTranspose_mul, hKtilde_orth r r]
      simp [hr]
    exact (frobNorm_eq_zero_iff _).mp hf
  have hKtilde_chan : krausChannel Ktilde = krausChannel K := by
    funext ρ
    unfold krausChannel
    ext a b
    simp only [Ktilde, Matrix.sum_apply, Matrix.conjTranspose_sum, Matrix.conjTranspose_smul,
      Finset.sum_mul, Finset.mul_sum, Matrix.smul_mul, Matrix.mul_smul, Matrix.smul_apply, smul_eq_mul]
    have hQQ : ∀ i j, ∑ r, Q i r * star (Q j r) = if i = j then 1 else 0 := by
      intro i j
      have h := congrArg (fun X => X i j) (unitary_mul_conjTranspose hQ)
      simpa [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.one_apply] using h
    let eqv : (Fin (k + 1) × Fin (k + 1) × Fin (k + 1)) ≃ (Fin (k + 1) × Fin (k + 1) × Fin (k + 1)) :=
      { toFun := fun (r, j, i) => (i, j, r)
        invFun := fun (i, j, r) => (r, j, i)
        left_inv := fun _ => rfl
        right_inv := fun _ => rfl }
    have hsw : ∑ r, ∑ j, ∑ i, star (Q j r) * (Q i r * (K i * ρ * (K j)ᴴ) a b) =
        ∑ i, ∑ j, ∑ r, Q i r * star (Q j r) * (K i * ρ * (K j)ᴴ) a b := by
      simpa only [Fintype.sum_prod_type] using Fintype.sum_equiv eqv
        (fun x : Fin (k + 1) × Fin (k + 1) × Fin (k + 1) =>
          star (Q x.2.1 x.1) * (Q x.2.2 x.1 * (K x.2.2 * ρ * (K x.2.1)ᴴ) a b))
        (fun y : Fin (k + 1) × Fin (k + 1) × Fin (k + 1) =>
          Q y.1 y.2.2 * star (Q y.2.1 y.2.2) * (K y.1 * ρ * (K y.2.1)ᴴ) a b)
        (fun (r, j, i) => by simp only [eqv, Equiv.coe_fn_mk]; ring)
    rw [hsw]
    refine Finset.sum_congr rfl fun i _ => ?_
    simp_rw [← Finset.sum_mul, hQQ]
    rw [Finset.sum_eq_single i]
    · simp
    · intro j _ hj; simp [Ne.symm hj]
    · intro h; exact absurd (Finset.mem_univ _) h
  have hKtilde_sum_conj : ∀ A : Op (Fin (s + 1)),
      ∑ r, (Ktilde r)ᴴ * A * Ktilde r = ∑ i, (K i)ᴴ * A * K i := by
    intro A
    ext a b
    simp only [Ktilde, Matrix.sum_apply, Matrix.conjTranspose_sum, Matrix.conjTranspose_smul,
      Finset.sum_mul, Finset.mul_sum, Matrix.smul_mul, Matrix.mul_smul, Matrix.smul_apply, smul_eq_mul]
    have hQQ' : ∀ i j, ∑ r, star (Q i r) * Q j r = if i = j then 1 else 0 := by
      intro i j
      have h := congrArg (fun X => star (X i j)) (unitary_mul_conjTranspose hQ)
      simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.one_apply, star_sum,
        star_mul', star_star] at h
      calc ∑ r, star (Q i r) * Q j r
          = star (if i = j then (1 : ℂ) else 0) := h
        _ = if i = j then 1 else 0 := by by_cases hij : i = j <;> simp [hij]
    let eqv : (Fin (k + 1) × Fin (k + 1) × Fin (k + 1)) ≃ (Fin (k + 1) × Fin (k + 1) × Fin (k + 1)) :=
      { toFun := fun (r, j, i) => (i, j, r)
        invFun := fun (i, j, r) => (r, j, i)
        left_inv := fun _ => rfl
        right_inv := fun _ => rfl }
    have hsw : ∑ r, ∑ j, ∑ i, Q j r * (star (Q i r) * ((K i)ᴴ * A * K j) a b) =
        ∑ i, ∑ j, ∑ r, star (Q i r) * Q j r * ((K i)ᴴ * A * K j) a b := by
      simpa only [Fintype.sum_prod_type] using Fintype.sum_equiv eqv
        (fun x : Fin (k + 1) × Fin (k + 1) × Fin (k + 1) =>
          Q x.2.1 x.1 * (star (Q x.2.2 x.1) * ((K x.2.2)ᴴ * A * K x.2.1) a b))
        (fun y : Fin (k + 1) × Fin (k + 1) × Fin (k + 1) =>
          star (Q y.1 y.2.2) * Q y.2.1 y.2.2 * ((K y.1)ᴴ * A * K y.2.1) a b)
        (fun (r, j, i) => by simp only [eqv, Equiv.coe_fn_mk]; ring)
    rw [hsw]
    refine Finset.sum_congr rfl fun i _ => ?_
    simp_rw [← Finset.sum_mul, hQQ']
    rw [Finset.sum_eq_single i]
    · simp
    · intro j _ hj; simp [Ne.symm hj]
    · intro h; exact absurd (Finset.mem_univ _) h
  have hKtilde_TP : IsTracePreserving Ktilde := by
    unfold IsTracePreserving
    have h := hKtilde_sum_conj 1
    simp only [Matrix.mul_one] at h
    exact h.trans hTP
  -- Show there exists at least one r with γ₀ r > 0
  have hsum_pos : 0 < ∑ r, γ₀ r := by
    have htr : ∑ r, γ₀ r = (s + 1 : ℝ) := by
      have h1 : G.trace = ∑ i, ((K i)ᴴ * K i).trace := by
        simp only [Matrix.trace, Matrix.diag, hG_entry]
      have h2 : ∑ i, ((K i)ᴴ * K i).trace = (∑ i, (K i)ᴴ * K i).trace :=
        (Matrix.trace_sum _ _).symm
      have h3 : G.trace = ∑ r, (γ₀ r : ℂ) := by
        simp only [G]
        rw [hG_diag, Matrix.trace_mul_cycle, unitary_conjTranspose_mul hQ, Matrix.one_mul,
          Matrix.trace_diagonal]
      have h4 : (∑ r, (γ₀ r : ℂ)).re = ((1 : Op (Fin (s + 1))).trace).re := by
        rw [← h3, h1, h2, hTP]
      simpa [Matrix.trace_one] using h4
    rw [htr]; positivity
  -- Filter to S = {r // 0 < γ₀ r}
  let S := {r : Fin (k + 1) // 0 < γ₀ r}
  have hS_ne : Nonempty S := by
    by_contra h
    have hall : ∀ r, γ₀ r = 0 := fun r =>
      le_antisymm (not_lt.mp fun hr => h ⟨⟨r, hr⟩⟩) (hγ₀ r)
    simp [hall] at hsum_pos
  have hScard_pos : 0 < Fintype.card S := Fintype.card_pos
  obtain ⟨m, hm⟩ := Nat.exists_eq_succ_of_ne_zero hScard_pos.ne'
  let eS : Fin (m + 1) ≃ S := (Fintype.equivFinOfCardEq hm).symm
  let K' : Fin (m + 1) → Op (Fin (s + 1)) := fun p => Ktilde (eS p).1
  let γ : Fin (m + 1) → ℝ := fun p => γ₀ (eS p).1
  have hsum_restrict : ∀ (f : Fin (k + 1) → Op (Fin (s + 1))),
      (∀ r, γ₀ r = 0 → f r = 0) →
      ∑ p : Fin (m + 1), f (eS p).1 = ∑ r : Fin (k + 1), f r := by
    intro f hf
    rw [Fintype.sum_equiv eS _ (fun x : S => f x.1) (fun _ => rfl)]
    have hsub : ∑ x : S, f x.1 = ∑ r ∈ Finset.univ.filter (fun r => 0 < γ₀ r), f r := by
      rw [← Finset.sum_subtype (Finset.univ.filter (fun r => 0 < γ₀ r))
        (fun r => by simp)]
    rw [hsub]
    refine Finset.sum_subset (Finset.filter_subset _ _) ?_
    intro r _ hr
    simp only [Finset.mem_filter, Finset.mem_univ, true_and, not_lt] at hr
    exact hf r (le_antisymm hr (hγ₀ r))
  refine ⟨m, K', γ, fun p => (eS p).2, ?_, ?_, ?_, ?_⟩
  · intro p q
    simp only [K', γ]
    rw [hKtilde_orth (eS p).1 (eS q).1]
    have hiff : (eS p).1 = (eS q).1 ↔ p = q := by
      constructor
      · intro h; exact eS.injective (Subtype.ext h)
      · rintro rfl; rfl
    simp [hiff]
  · funext ρ
    rw [← hKtilde_chan]
    unfold krausChannel
    exact hsum_restrict (fun r => Ktilde r * ρ * (Ktilde r)ᴴ)
      (fun r hr => by simp [hKtilde_zero r hr])
  · unfold IsTracePreserving
    rw [← hKtilde_TP]
    exact hsum_restrict (fun r => (Ktilde r)ᴴ * Ktilde r)
      (fun r hr => by simp [hKtilde_zero r hr])
  · intro ⟨X', hX'h, hX'eq⟩
    apply hno
    -- Extend X' to Xtilde on Fin (k + 1) by 0 outside S, then rotate back by Q
    let Xtilde : Op (Fin (k + 1)) := Matrix.of fun r₁ r₂ =>
      if h₁ : 0 < γ₀ r₁ then
        if h₂ : 0 < γ₀ r₂ then X' (eS.symm ⟨r₁, h₁⟩) (eS.symm ⟨r₂, h₂⟩) else 0
      else 0
    have hXtilde_h : Xtilde.IsHermitian := by
      ext r₁ r₂
      simp only [Xtilde, Matrix.conjTranspose_apply, Matrix.of_apply]
      by_cases h₁ : 0 < γ₀ r₁ <;> by_cases h₂ : 0 < γ₀ r₂
      · simp only [h₁, h₂, ↓reduceDIte]
        exact hX'h.apply _ _
      · simp [h₁, h₂]
      · simp [h₁, h₂]
      · simp [h₁, h₂]
    let X : Op (Fin (k + 1)) := Matrix.of fun i j =>
      ∑ r₁, ∑ r₂, star (Q i r₁) * Xtilde r₁ r₂ * Q j r₂
    refine ⟨X, ?_, ?_⟩
    · ext i j
      simp only [X, Matrix.conjTranspose_apply, Matrix.of_apply, star_sum, star_mul', star_star]
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun r₁ _ => Finset.sum_congr rfl fun r₂ _ => ?_
      have hXh := hXtilde_h.apply r₁ r₂
      rw [hXh]; ring
    · have hpart1 : ∑ i, (K i)ᴴ * H * K i = ∑ p, (K' p)ᴴ * H * K' p := by
        rw [← hKtilde_sum_conj H]
        exact (hsum_restrict (fun r => (Ktilde r)ᴴ * H * Ktilde r)
          (fun r hr => by simp [hKtilde_zero r hr])).symm
      have hpart2 : ∑ i, ∑ j, X i j • ((K i)ᴴ * K j) =
          ∑ p, ∑ q, X' p q • ((K' p)ᴴ * K' q) := by
        have hstep1 : ∑ i, ∑ j, X i j • ((K i)ᴴ * K j) =
            ∑ r₁, ∑ r₂, Xtilde r₁ r₂ • ((Ktilde r₁)ᴴ * Ktilde r₂) := by
          ext a b
          simp only [X, Ktilde, Matrix.sum_apply, Matrix.smul_apply, Matrix.of_apply, smul_eq_mul,
            Matrix.conjTranspose_sum, Matrix.conjTranspose_smul, Finset.sum_mul, Finset.mul_sum,
            Matrix.smul_mul, Matrix.mul_smul]
          let eqv : (Fin (k + 1) × Fin (k + 1) × Fin (k + 1) × Fin (k + 1)) ≃
              (Fin (k + 1) × Fin (k + 1) × Fin (k + 1) × Fin (k + 1)) :=
            { toFun := fun (i, j, r₁, r₂) => (r₁, r₂, j, i)
              invFun := fun (r₁, r₂, j, i) => (i, j, r₁, r₂)
              left_inv := fun _ => rfl
              right_inv := fun _ => rfl }
          simpa only [Fintype.sum_prod_type] using Fintype.sum_equiv eqv
            (fun x : Fin (k + 1) × Fin (k + 1) × Fin (k + 1) × Fin (k + 1) =>
              star (Q x.1 x.2.2.1) * Xtilde x.2.2.1 x.2.2.2 * Q x.2.1 x.2.2.2 * ((K x.1)ᴴ * K x.2.1) a b)
            (fun y : Fin (k + 1) × Fin (k + 1) × Fin (k + 1) × Fin (k + 1) =>
              Xtilde y.1 y.2.1 * (Q y.2.2.1 y.2.1 * (star (Q y.2.2.2 y.1) * ((K y.2.2.2)ᴴ * K y.2.2.1) a b)))
            (fun (i, j, r₁, r₂) => by simp only [eqv, Equiv.coe_fn_mk]; ring)
        rw [hstep1]
        symm
        calc ∑ p, ∑ q, X' p q • ((K' p)ᴴ * K' q)
            = ∑ p, ∑ r₂, Xtilde (eS p).1 r₂ • ((Ktilde (eS p).1)ᴴ * Ktilde r₂) := by
              refine Finset.sum_congr rfl fun p _ => ?_
              have hinner := hsum_restrict
                (fun r₂ => Xtilde (eS p).1 r₂ • ((Ktilde (eS p).1)ᴴ * Ktilde r₂))
                (fun r₂ hr₂ => by simp [hKtilde_zero r₂ hr₂])
              rw [← hinner]
              refine Finset.sum_congr rfl fun q _ => ?_
              simp [Xtilde, (eS p).2, (eS q).2, K']
          _ = ∑ r₁, ∑ r₂, Xtilde r₁ r₂ • ((Ktilde r₁)ᴴ * Ktilde r₂) := by
              exact hsum_restrict
                (fun r₁ => ∑ r₂, Xtilde r₁ r₂ • ((Ktilde r₁)ᴴ * Ktilde r₂))
                (fun r₁ hr₁ => by simp [hKtilde_zero r₁ hr₁])
      rw [hpart1, hpart2]
      exact hX'eq

/-- Positive Frobenius gap `d₀ > 0` when `¬ HasFirstMomentMatch H K'`. -/
private lemma exists_pos_firstMoment_gap {s m : ℕ}
    (H : Op (Fin (s + 1))) (K' : Fin (m + 1) → Op (Fin (s + 1)))
    (hno : ¬ HasFirstMomentMatch H K') :
    ∃ d₀ : ℝ, 0 < d₀ ∧
      ∀ X : Op (Fin (m + 1)), X.IsHermitian →
        d₀ ≤ frobNorm ((H - ∑ p, (K' p)ᴴ * H * K' p) - ∑ p, ∑ q, X p q • ((K' p)ᴴ * K' q)) := by
  let E := EuclideanSpace ℝ (Fin (s + 1) × Fin (s + 1) × Fin 2)
  let toEucl : Op (Fin (s + 1)) →ₗ[ℝ] E :=
    { toFun := fun A => WithLp.toLp 2 fun (a, b, t) => if t = 0 then (A a b).re else (A a b).im
      map_add' := fun A B => by
        ext ⟨a, b, t⟩
        change (if t = 0 then ((A + B) a b).re else ((A + B) a b).im) =
          (if t = 0 then (A a b).re else (A a b).im) + (if t = 0 then (B a b).re else (B a b).im)
        by_cases ht : t = 0 <;> simp [ht]
      map_smul' := fun r A => by
        ext ⟨a, b, t⟩
        change (if t = 0 then ((r • A) a b).re else ((r • A) a b).im) =
          r * (if t = 0 then (A a b).re else (A a b).im)
        by_cases ht : t = 0 <;> simp [ht] }
  have hnorm_eq : ∀ A : Op (Fin (s + 1)), ‖toEucl A‖ = frobNorm A := by
    intro A
    rw [EuclideanSpace.norm_eq, frobNorm, frobSq]
    congr 1
    simp only [toEucl, LinearMap.coe_mk, AddHom.coe_mk, Fintype.sum_prod_type, Fin.sum_univ_two]
    refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun b _ => ?_
    simp [Complex.normSq_apply, sq]
  let HermSub : Submodule ℝ (Op (Fin (m + 1))) :=
    { carrier := {X | X.IsHermitian}
      add_mem' := fun {X Y} hX hY => hX.add hY
      zero_mem' := Matrix.isHermitian_zero
      smul_mem' := fun r {X} hX => by
        change (r • X)ᴴ = r • X
        have h : (r • X : Op (Fin (m + 1))) = ((r : ℂ) • X) := by
          ext i j; simp [Complex.real_smul]
        rw [h, Matrix.conjTranspose_smul, hX.eq]
        simp }
  let Ψ : HermSub →ₗ[ℝ] E :=
    { toFun := fun X => toEucl (∑ p, ∑ q, X.1 p q • ((K' p)ᴴ * K' q))
      map_add' := fun X Y => by
        rw [← map_add]
        congr 1
        simp only [Submodule.coe_add, Matrix.add_apply, add_smul, Finset.sum_add_distrib]
      map_smul' := fun r X => by
        rw [← map_smul]
        congr 1
        simp only [SetLike.val_smul, Matrix.smul_apply, Finset.smul_sum, smul_assoc]
        rfl }
  let T : Op (Fin (s + 1)) := H - ∑ p, (K' p)ᴴ * H * K' p
  have hT_not_mem : toEucl T ∉ (LinearMap.range Ψ : Set E) := by
    rintro ⟨⟨X, hX⟩, hEq⟩
    apply hno
    refine ⟨X, hX, ?_⟩
    have hEq' : toEucl (∑ p, ∑ q, X p q • ((K' p)ᴴ * K' q)) = toEucl T := hEq
    have hdiff : toEucl (T - ∑ p, ∑ q, X p q • ((K' p)ᴴ * K' q)) = 0 := by
      rw [map_sub, hEq', sub_self]
    have hf0 : frobNorm (T - ∑ p, ∑ q, X p q • ((K' p)ᴴ * K' q)) = 0 := by
      rw [← hnorm_eq, hdiff, norm_zero]
    have hzero := (frobNorm_eq_zero_iff _).mp hf0
    have hTeq : T = ∑ p, ∑ q, X p q • ((K' p)ᴴ * K' q) := sub_eq_zero.mp hzero
    calc (∑ p, (K' p)ᴴ * H * K' p) + ∑ p, ∑ q, X p q • ((K' p)ᴴ * K' q)
        = (∑ p, (K' p)ᴴ * H * K' p) + T := by rw [hTeq]
      _ = H := by simp [T]
  have hclosed : IsClosed (LinearMap.range Ψ : Set E) :=
    (LinearMap.range Ψ).closed_of_finiteDimensional
  have hopen : IsOpen (LinearMap.range Ψ : Set E)ᶜ := hclosed.isOpen_compl
  obtain ⟨d₀, hd₀_pos, hball⟩ := Metric.isOpen_iff.mp hopen (toEucl T) hT_not_mem
  refine ⟨d₀, hd₀_pos, fun X hX => ?_⟩
  by_contra hlt
  push_neg at hlt
  have hdist : dist (Ψ ⟨X, hX⟩) (toEucl T) < d₀ := by
    change dist (toEucl (∑ p, ∑ q, X p q • ((K' p)ᴴ * K' q))) (toEucl T) < d₀
    rw [dist_eq_norm, norm_sub_rev, ← map_sub, hnorm_eq]
    exact hlt
  exact hball hdist ⟨⟨X, hX⟩, rfl⟩

/-- Exact QFI purification of the resource state `(η, Hresource)`. -/
private lemma qfi_resource_purify {r : ℕ} {cost : ℝ}
    {Hresource η : Op (Fin (r + 1))} (hHr : Hresource.IsHermitian)
    (hη : IsDensity η) (hQFI : HasQuantumFisherInformation η Hresource cost) :
    ∃ (ψ_R : Fin (r + 1) → Fin (r + 1) → ℂ) (H_R' : Op (Fin (r + 1))),
      0 ≤ cost ∧
      H_R'.IsHermitian ∧
      (∀ r₁ r₁', ∑ r₂, ψ_R r₁ r₂ * star (ψ_R r₁' r₂) = η r₁ r₁') ∧
      (∑ r₁, ∑ r₂, star (ψ_R r₁ r₂) * ψ_R r₁ r₂ = 1) ∧
      (let ηvec : Fin (r + 1) → Fin (r + 1) → ℂ := fun r₁ r₂ =>
        (∑ r', Hresource r₁ r' * ψ_R r' r₂) + (∑ r'', H_R' r₂ r'' * ψ_R r₁ r'')
       (∑ r₁, ∑ r₂, star (ψ_R r₁ r₂) * ηvec r₁ r₂ = 0) ∧
       (∑ r₁, ∑ r₂, Complex.normSq (ηvec r₁ r₂) = cost / 4)) := by
  let R := Fin (r + 1)
  obtain ⟨Q_η, q, hQη, hq_nn, hη_eq, hcost_eq⟩ := hQFI
  have hcost_nn : 0 ≤ cost := by
    rw [hcost_eq]
    refine mul_nonneg (by norm_num) (Finset.sum_nonneg fun i _ => Finset.sum_nonneg fun j _ => ?_)
    split_ifs with h
    · exact mul_nonneg (div_nonneg (sq_nonneg _) h.le) (Complex.normSq_nonneg _)
    · exact le_refl 0
  have hq_sum : ∑ i, q i = 1 := by
    have htr : η.trace = ∑ i, (q i : ℂ) := by
      rw [hη_eq, Matrix.trace_mul_cycle, unitary_conjTranspose_mul hQη, Matrix.one_mul,
        Matrix.trace_diagonal]
    have hre := congrArg Complex.re (hη.2.symm.trans htr)
    simpa using hre.symm
  let ψ_R : R → R → ℂ := fun r₁ r₂ => ((Real.sqrt (q r₂) : ℝ) : ℂ) * Q_η r₁ r₂
  have hψR_tr : ∀ r₁ r₁', ∑ r₂ : R, ψ_R r₁ r₂ * star (ψ_R r₁' r₂) = η r₁ r₁' := by
    intro r₁ r₁'
    rw [hη_eq, Matrix.mul_apply]
    simp only [ψ_R, Matrix.mul_diagonal, Matrix.conjTranspose_apply, star_mul',
      Complex.star_def, Complex.conj_ofReal]
    refine Finset.sum_congr rfl fun r₂ _ => ?_
    have hsq : ((Real.sqrt (q r₂) : ℝ) : ℂ) * ((Real.sqrt (q r₂) : ℝ) : ℂ) = (q r₂ : ℂ) := by
      exact_mod_cast Real.mul_self_sqrt (hq_nn r₂)
    calc (Real.sqrt (q r₂) : ℂ) * Q_η r₁ r₂ * ((Real.sqrt (q r₂) : ℂ) * (starRingEnd ℂ) (Q_η r₁' r₂))
        = Q_η r₁ r₂ * ((Real.sqrt (q r₂) : ℂ) * (Real.sqrt (q r₂) : ℂ)) * (starRingEnd ℂ) (Q_η r₁' r₂) := by ring
      _ = Q_η r₁ r₂ * (q r₂ : ℂ) * (starRingEnd ℂ) (Q_η r₁' r₂) := by rw [hsq]
  have hψR_norm : ∑ r₁ : R, ∑ r₂ : R, star (ψ_R r₁ r₂) * ψ_R r₁ r₂ = 1 := by
    have h1 : ∀ r₂ : R, ∑ r₁ : R, star (ψ_R r₁ r₂) * ψ_R r₁ r₂ = (q r₂ : ℂ) := by
      intro r₂
      have hcol : ∑ r₁ : R, star (Q_η r₁ r₂) * Q_η r₁ r₂ = 1 := by
        have h := congrArg (fun M => M r₂ r₂) (unitary_conjTranspose_mul hQη)
        simpa [Matrix.mul_apply, Matrix.conjTranspose_apply] using h
      have hsq : ((Real.sqrt (q r₂) : ℝ) : ℂ) * ((Real.sqrt (q r₂) : ℝ) : ℂ) = (q r₂ : ℂ) := by
        exact_mod_cast Real.mul_self_sqrt (hq_nn r₂)
      calc ∑ r₁ : R, star (ψ_R r₁ r₂) * ψ_R r₁ r₂
          = ((Real.sqrt (q r₂) : ℂ) * (Real.sqrt (q r₂) : ℂ)) *
              ∑ r₁ : R, star (Q_η r₁ r₂) * Q_η r₁ r₂ := by
            rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun r₁ _ => ?_
            simp only [ψ_R, star_mul', Complex.star_def, Complex.conj_ofReal]; ring
        _ = (q r₂ : ℂ) := by rw [hcol, hsq, mul_one]
    rw [Finset.sum_comm]
    simp_rw [h1]
    rw [← Complex.ofReal_sum, hq_sum, Complex.ofReal_one]
  let A : Op R := Q_ηᴴ * Hresource * Q_η
  have hA_herm : A.IsHermitian := by
    change Aᴴ = A
    simp [A, Matrix.conjTranspose_mul, hHr.eq, Matrix.mul_assoc]
  let H_R' : Op R := Matrix.of fun i j =>
    if 0 < q i + q j then
      ((-(2 * Real.sqrt (q i * q j) / (q i + q j)) : ℝ) : ℂ) * A j i
    else 0
  have hHR'_herm : H_R'.IsHermitian := by
    ext i j
    simp only [H_R', Matrix.conjTranspose_apply, Matrix.of_apply]
    by_cases h : 0 < q j + q i
    · have h' : 0 < q i + q j := by linarith
      simp only [h, h', ↓reduceIte, star_mul', Complex.star_def, Complex.conj_ofReal]
      have hAj : (starRingEnd ℂ) (A i j) = A j i := hA_herm.apply j i
      rw [hAj, add_comm (q j) (q i), mul_comm (q j) (q i)]
    · have h' : ¬ 0 < q i + q j := by linarith
      simp [h, h']
  let ηvec : R → R → ℂ := fun r₁ r₂ =>
    (∑ r' : R, Hresource r₁ r' * ψ_R r' r₂) + (∑ r'' : R, H_R' r₂ r'' * ψ_R r₁ r'')
  let φvec : R → R → ℂ := fun i j =>
    if 0 < q i + q j then
      ((Real.sqrt (q j) * ((q j - q i) / (q i + q j)) : ℝ) : ℂ) * A i j
    else 0
  have hηvec_eq : ∀ r₁ j : R, ηvec r₁ j = ∑ i : R, Q_η r₁ i * φvec i j := by
    intro r₁ j
    have hHmul : Hresource * Q_η = Q_η * A := by
      simp only [A, ← Matrix.mul_assoc]
      rw [unitary_mul_conjTranspose hQη, Matrix.one_mul]
    have hterm1 : ∑ r' : R, Hresource r₁ r' * ψ_R r' j =
        ∑ i : R, Q_η r₁ i * (((Real.sqrt (q j) : ℝ) : ℂ) * A i j) := by
      have h1 : ∑ r' : R, Hresource r₁ r' * Q_η r' j = ∑ i : R, Q_η r₁ i * A i j := by
        simpa [Matrix.mul_apply] using congrArg (fun M => M r₁ j) hHmul
      calc ∑ r' : R, Hresource r₁ r' * ψ_R r' j
          = ((Real.sqrt (q j) : ℝ) : ℂ) * ∑ r' : R, Hresource r₁ r' * Q_η r' j := by
            rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun r' _ => by simp only [ψ_R]; ring
        _ = ((Real.sqrt (q j) : ℝ) : ℂ) * ∑ i : R, Q_η r₁ i * A i j := by rw [h1]
        _ = ∑ i : R, Q_η r₁ i * (((Real.sqrt (q j) : ℝ) : ℂ) * A i j) := by
            rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun i _ => by ring
    have hterm2 : ∑ i : R, H_R' j i * ψ_R r₁ i =
        ∑ i : R, Q_η r₁ i * (H_R' j i * ((Real.sqrt (q i) : ℝ) : ℂ)) := by
      refine Finset.sum_congr rfl fun i _ => by simp only [ψ_R]; ring
    rw [show ηvec r₁ j = (∑ r' : R, Hresource r₁ r' * ψ_R r' j) + ∑ i : R, H_R' j i * ψ_R r₁ i from rfl]
    rw [hterm1, hterm2, ← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [← mul_add]
    congr 1
    simp only [H_R', φvec, Matrix.of_apply]
    by_cases h : 0 < q i + q j
    · have h' : 0 < q j + q i := by linarith
      simp only [h, h', ↓reduceIte]
      have hsq : Real.sqrt (q j * q i) * Real.sqrt (q i) = q i * Real.sqrt (q j) := by
        rw [Real.sqrt_mul (hq_nn j), mul_assoc, Real.mul_self_sqrt (hq_nn i), mul_comm]
      have hreal : Real.sqrt (q j) - 2 * Real.sqrt (q j * q i) / (q j + q i) * Real.sqrt (q i) =
          Real.sqrt (q j) * ((q j - q i) / (q i + q j)) := by
        have h1 : 2 * Real.sqrt (q j * q i) / (q j + q i) * Real.sqrt (q i) =
            2 * (q i * Real.sqrt (q j)) / (q i + q j) := by
          rw [add_comm (q j) (q i)]
          calc 2 * Real.sqrt (q j * q i) / (q i + q j) * Real.sqrt (q i)
              = 2 * (Real.sqrt (q j * q i) * Real.sqrt (q i)) / (q i + q j) := by ring
            _ = 2 * (q i * Real.sqrt (q j)) / (q i + q j) := by rw [hsq]
        rw [h1]
        have hne : q i + q j ≠ 0 := h.ne'
        field_simp [hne]
        ring
      have hcomplex : ((Real.sqrt (q j) : ℝ) : ℂ) +
          ((-(2 * Real.sqrt (q j * q i) / (q j + q i)) : ℝ) : ℂ) * ((Real.sqrt (q i) : ℝ) : ℂ) =
          ((Real.sqrt (q j) * ((q j - q i) / (q i + q j)) : ℝ) : ℂ) := by
        exact_mod_cast (by linarith : Real.sqrt (q j) + -(2 * Real.sqrt (q j * q i) / (q j + q i)) * Real.sqrt (q i) =
          Real.sqrt (q j) * ((q j - q i) / (q i + q j)))
      calc ((Real.sqrt (q j) : ℝ) : ℂ) * A i j +
            ((-(2 * Real.sqrt (q j * q i) / (q j + q i)) : ℝ) : ℂ) * A i j * ((Real.sqrt (q i) : ℝ) : ℂ)
          = (((Real.sqrt (q j) : ℝ) : ℂ) +
              ((-(2 * Real.sqrt (q j * q i) / (q j + q i)) : ℝ) : ℂ) * ((Real.sqrt (q i) : ℝ) : ℂ)) * A i j := by ring
        _ = ((Real.sqrt (q j) * ((q j - q i) / (q i + q j)) : ℝ) : ℂ) * A i j := by rw [hcomplex]
    · have h' : ¬ 0 < q j + q i := by linarith
      have hqi0 : q i = 0 := by linarith [hq_nn i, hq_nn j]
      have hqj0 : q j = 0 := by linarith [hq_nn i, hq_nn j]
      simp [h, h', hqi0, hqj0]
  have hηvec_orth : ∑ r₁ : R, ∑ j : R, star (ψ_R r₁ j) * ηvec r₁ j = 0 := by
    have hstep : ∀ j : R, ∑ r₁ : R, star (ψ_R r₁ j) * ηvec r₁ j =
        ((Real.sqrt (q j) : ℝ) : ℂ) * φvec j j := by
      intro j
      simp_rw [hηvec_eq]
      calc ∑ r₁ : R, star (ψ_R r₁ j) * ∑ i : R, Q_η r₁ i * φvec i j
          = ((Real.sqrt (q j) : ℝ) : ℂ) *
              ∑ i : R, (∑ r₁ : R, star (Q_η r₁ j) * Q_η r₁ i) * φvec i j := by
            rw [Finset.mul_sum]
            conv_rhs => arg 2; ext i; rw [Finset.sum_mul, Finset.mul_sum]
            rw [Finset.sum_comm]
            refine Finset.sum_congr rfl fun r₁ _ => ?_
            rw [Finset.mul_sum]
            refine Finset.sum_congr rfl fun i _ => ?_
            simp only [ψ_R, star_mul', Complex.star_def, Complex.conj_ofReal]; ring
        _ = ((Real.sqrt (q j) : ℝ) : ℂ) * φvec j j := by
            congr 1
            have hcol : ∀ i : R, ∑ r₁ : R, star (Q_η r₁ j) * Q_η r₁ i = if j = i then 1 else 0 := by
              intro i
              have h := congrArg (fun M => M j i) (unitary_conjTranspose_mul hQη)
              simpa [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.one_apply] using h
            simp_rw [hcol]
            rw [Finset.sum_eq_single j]
            · simp
            · intro i _ hi; simp [Ne.symm hi]
            · intro h; exact absurd (Finset.mem_univ _) h
    rw [Finset.sum_comm]
    simp_rw [hstep]
    refine Finset.sum_eq_zero fun j _ => ?_
    simp [φvec]
  have hηvec_norm : ∑ r₁ : R, ∑ j : R, Complex.normSq (ηvec r₁ j) = cost / 4 := by
    have hunit : ∑ r₁ : R, ∑ j : R, Complex.normSq (ηvec r₁ j) =
        ∑ i : R, ∑ j : R, Complex.normSq (φvec i j) := by
      have h1 : ∀ j : R, ∑ r₁ : R, Complex.normSq (ηvec r₁ j) = ∑ i : R, Complex.normSq (φvec i j) := by
        intro j
        let Mφ : Matrix R (Fin 1) ℂ := Matrix.of fun i _ => φvec i j
        have hM : Q_η * Mφ = Matrix.of (fun r₁ (_ : Fin 1) => ηvec r₁ j) := by
          ext r₁ c
          simp [Mφ, Matrix.mul_apply, Matrix.of_apply, hηvec_eq]
          rfl
        have hf := frobSq_mul_isometry_left (unitary_conjTranspose_mul hQη) Mφ
        rw [hM] at hf
        simpa [frobSq, Mφ] using hf
      rw [Finset.sum_comm]
      conv_rhs => rw [Finset.sum_comm]
      exact Finset.sum_congr rfl fun j _ => h1 j
    rw [hunit]
    have hφnorm : ∀ i j : R, Complex.normSq (φvec i j) =
        if 0 < q i + q j then q j * (q i - q j) ^ 2 / (q i + q j) ^ 2 * Complex.normSq (A i j) else 0 := by
      intro i j
      simp only [φvec]
      split_ifs with h
      · rw [Complex.normSq_mul, Complex.normSq_ofReal]
        have hsq : Real.sqrt (q j) ^ 2 = q j := Real.sq_sqrt (hq_nn j)
        have hreal : (Real.sqrt (q j) * ((q j - q i) / (q i + q j))) *
            (Real.sqrt (q j) * ((q j - q i) / (q i + q j))) =
            q j * (q i - q j) ^ 2 / (q i + q j) ^ 2 := by
          have hne : q i + q j ≠ 0 := h.ne'
          calc (Real.sqrt (q j) * ((q j - q i) / (q i + q j))) *
                (Real.sqrt (q j) * ((q j - q i) / (q i + q j)))
              = Real.sqrt (q j) ^ 2 * ((q j - q i) / (q i + q j)) ^ 2 := by ring
            _ = q j * (q i - q j) ^ 2 / (q i + q j) ^ 2 := by rw [hsq]; field_simp [hne]; ring
        rw [hreal]
      · simp
    simp_rw [hφnorm]
    have hsym : ∑ i : R, ∑ j : R,
          (if 0 < q i + q j then q j * (q i - q j) ^ 2 / (q i + q j) ^ 2 * Complex.normSq (A i j) else 0) =
        ∑ i : R, ∑ j : R,
          (if 0 < q i + q j then q i * (q i - q j) ^ 2 / (q i + q j) ^ 2 * Complex.normSq (A i j) else 0) := by
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => ?_
      have hAnorm : Complex.normSq (A j i) = Complex.normSq (A i j) := by
        have h : (starRingEnd ℂ) (A j i) = A i j := hA_herm.apply i j
        rw [← h, Complex.normSq_conj]
      by_cases h : 0 < q j + q i
      · have h' : 0 < q i + q j := by linarith
        simp only [h, h', ↓reduceIte, hAnorm]
        rw [add_comm (q j) (q i)]
        ring
      · have h' : ¬ 0 < q i + q j := by linarith
        simp [h, h']
    have hdouble : 2 * ∑ i : R, ∑ j : R,
          (if 0 < q i + q j then q j * (q i - q j) ^ 2 / (q i + q j) ^ 2 * Complex.normSq (A i j) else 0) =
        ∑ i : R, ∑ j : R,
          (if 0 < q i + q j then (q i - q j) ^ 2 / (q i + q j) * Complex.normSq (A i j) else 0) := by
      have hsum2 : 2 * ∑ i : R, ∑ j : R,
            (if 0 < q i + q j then q j * (q i - q j) ^ 2 / (q i + q j) ^ 2 * Complex.normSq (A i j) else 0) =
          (∑ i : R, ∑ j : R,
            if 0 < q i + q j then q j * (q i - q j) ^ 2 / (q i + q j) ^ 2 * Complex.normSq (A i j) else 0) +
          (∑ i : R, ∑ j : R,
            if 0 < q i + q j then q i * (q i - q j) ^ 2 / (q i + q j) ^ 2 * Complex.normSq (A i j) else 0) := by
        rw [← hsym]; ring
      rw [hsum2, ← Finset.sum_add_distrib]
      refine Finset.sum_congr rfl fun i _ => ?_
      rw [← Finset.sum_add_distrib]
      refine Finset.sum_congr rfl fun j _ => ?_
      split_ifs with h
      · have hne : q i + q j ≠ 0 := h.ne'
        field_simp [hne]
        ring
      · ring
    rw [hcost_eq]
    change _ = (2 * ∑ i, ∑ j,
      if 0 < q i + q j then (q i - q j) ^ 2 / (q i + q j) * Complex.normSq (A i j) else 0) / 4
    linarith
  exact ⟨ψ_R, H_R', hcost_nn, hHR'_herm, hψR_tr, hψR_norm, hηvec_orth, hηvec_norm⟩

private abbrev PurEnv (b r m : ℕ) : Type :=
  ((Fin (b + 1) × Fin (r + 1)) × (Fin (b + 1) × Fin (r + 1))) ⊕ Fin (m + 1)

set_option maxHeartbeats 800000 in
/-- Exact QFI purification of any feasible Thermal Operation implementation, padded by `Fin (m + 1)`
so that `card (Fin (m + 1)) ≤ card E`. -/
private lemma exists_qfi_purification {s m : ℕ} {β ε cost : ℝ}
    {H : Op (Fin (s + 1))} {target : Op (Fin (s + 1)) → Op (Fin (s + 1))}
    (hAch : AchievableCoherence β H target ε cost) :
    ∃ (E : Type) (_ : Fintype E) (_ : DecidableEq E)
      (H_E' : Op E) (Vtilde : Matrix (Fin (s + 1) × E) (Fin (s + 1)) ℂ),
      Fintype.card (Fin (m + 1)) ≤ Fintype.card E ∧
      H_E'.IsHermitian ∧
      Vtildeᴴ * Vtilde = 1 ∧
      ChannelErrorAtMost (fun ρ => partialTraceRight (Vtilde * ρ * Vtildeᴴ)) target ε ∧
      Vtildeᴴ * (H ⊗ₖ (1 : Op E) + (1 : Op (Fin (s + 1))) ⊗ₖ H_E') * Vtilde = H ∧
      0 ≤ cost ∧
      frobNorm (((1 : Op (Fin (s + 1))) ⊗ₖ H_E') * Vtilde) ≤
        (1 + Real.sqrt (s + 1)) * frobNorm H + (Real.sqrt (s + 1) / 2) * Real.sqrt cost := by
  obtain ⟨b, r, Hbath, Hresource, η, U, hHb, hHr, hη, hU, hComm, hErr, hQFI⟩ := hAch
  obtain ⟨Q_B, e_B, p_B, hQB, hHb_eq, hpB_pos, hpB_sum, hgibbs_eq⟩ := gibbsState_spectral β hHb
  obtain ⟨ψ_R, H_R', hcost_nn, hHR'_herm, hψR_tr, hψR_norm, hηvec_orth, hηvec_norm⟩ :=
    qfi_resource_purify hHr hη hQFI
  -- Use direct product/sum types (avoid let-bound type aliases blocking Fintype.sum_prod_type)
  let ψ_B : Fin (b + 1) → Fin (b + 1) → ℂ := fun b₁ b₂ => ((Real.sqrt (p_B b₂) : ℝ) : ℂ) * Q_B b₁ b₂
  let χ : ((Fin (b + 1) × Fin (r + 1)) × (Fin (b + 1) × Fin (r + 1))) → ℂ :=
    fun ((b₁, r₁), (b₂, r₂)) => ψ_B b₁ b₂ * ψ_R r₁ r₂
  let ηvec : Fin (r + 1) → Fin (r + 1) → ℂ := fun r₁ r₂ =>
    (∑ r' : Fin (r + 1), Hresource r₁ r' * ψ_R r' r₂) + (∑ r'' : Fin (r + 1), H_R' r₂ r'' * ψ_R r₁ r'')
  have hψB_tr : ∀ b₁ b₁', ∑ b₂ : Fin (b + 1), ψ_B b₁ b₂ * star (ψ_B b₁' b₂) = gibbsState β Hbath b₁ b₁' := by
    intro b₁ b₁'
    rw [hgibbs_eq, Matrix.mul_apply]
    simp only [ψ_B, Matrix.mul_diagonal, Matrix.conjTranspose_apply, star_mul',
      Complex.star_def, Complex.conj_ofReal]
    refine Finset.sum_congr rfl fun b₂ _ => ?_
    have hsq : ((Real.sqrt (p_B b₂) : ℝ) : ℂ) * ((Real.sqrt (p_B b₂) : ℝ) : ℂ) = (p_B b₂ : ℂ) := by
      exact_mod_cast Real.mul_self_sqrt (le_of_lt (hpB_pos b₂))
    calc (Real.sqrt (p_B b₂) : ℂ) * Q_B b₁ b₂ * ((Real.sqrt (p_B b₂) : ℂ) * (starRingEnd ℂ) (Q_B b₁' b₂))
        = Q_B b₁ b₂ * ((Real.sqrt (p_B b₂) : ℂ) * (Real.sqrt (p_B b₂) : ℂ)) * (starRingEnd ℂ) (Q_B b₁' b₂) := by ring
      _ = Q_B b₁ b₂ * (p_B b₂ : ℂ) * (starRingEnd ℂ) (Q_B b₁' b₂) := by rw [hsq]
  have hψB_norm : ∑ b₁ : Fin (b + 1), ∑ b₂ : Fin (b + 1), star (ψ_B b₁ b₂) * ψ_B b₁ b₂ = 1 := by
    have h1 : ∀ b₂ : Fin (b + 1), ∑ b₁ : Fin (b + 1), star (ψ_B b₁ b₂) * ψ_B b₁ b₂ = (p_B b₂ : ℂ) := by
      intro b₂
      have hcol : ∑ b₁ : Fin (b + 1), star (Q_B b₁ b₂) * Q_B b₁ b₂ = 1 := by
        have h := congrArg (fun M => M b₂ b₂) (unitary_conjTranspose_mul hQB)
        simpa [Matrix.mul_apply, Matrix.conjTranspose_apply] using h
      have hsq : ((Real.sqrt (p_B b₂) : ℝ) : ℂ) * ((Real.sqrt (p_B b₂) : ℝ) : ℂ) = (p_B b₂ : ℂ) := by
        exact_mod_cast Real.mul_self_sqrt (le_of_lt (hpB_pos b₂))
      calc ∑ b₁ : Fin (b + 1), star (ψ_B b₁ b₂) * ψ_B b₁ b₂
          = ((Real.sqrt (p_B b₂) : ℂ) * (Real.sqrt (p_B b₂) : ℂ)) *
              ∑ b₁ : Fin (b + 1), star (Q_B b₁ b₂) * Q_B b₁ b₂ := by
            rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun b₁ _ => ?_
            simp only [ψ_B, star_mul', Complex.star_def, Complex.conj_ofReal]; ring
        _ = (p_B b₂ : ℂ) := by rw [hcol, hsq, mul_one]
    rw [Finset.sum_comm]
    simp_rw [h1]
    rw [← Complex.ofReal_sum, hpB_sum, Complex.ofReal_one]
  let H_B' : Op (Fin (b + 1)) := Matrix.diagonal (fun j => (-e_B j : ℂ))
  have hHB'_herm : H_B'.IsHermitian := by
    ext i j; by_cases h : i = j
    · subst h; simp [H_B']
    · simp [H_B', h, Ne.symm h]
  have hHB_annih : ∀ b₁ b₂ : Fin (b + 1),
      (∑ b' : Fin (b + 1), Hbath b₁ b' * ψ_B b' b₂) + (∑ b'' : Fin (b + 1), H_B' b₂ b'' * ψ_B b₁ b'') = 0 := by
    intro b₁ b₂
    have h1 : ∑ b' : Fin (b + 1), Hbath b₁ b' * Q_B b' b₂ = (e_B b₂ : ℂ) * Q_B b₁ b₂ := by
      have hmul : Hbath * Q_B = Q_B * Matrix.diagonal (fun j => (e_B j : ℂ)) := by
        rw [hHb_eq, Matrix.mul_assoc, Matrix.mul_assoc, unitary_conjTranspose_mul hQB, Matrix.mul_one]
      have h := congrArg (fun M => M b₁ b₂) hmul
      rw [Matrix.mul_diagonal] at h
      simpa [Matrix.mul_apply, mul_comm] using h
    have hL : ∑ b' : Fin (b + 1), Hbath b₁ b' * ψ_B b' b₂ =
        ((Real.sqrt (p_B b₂) : ℝ) : ℂ) * ((e_B b₂ : ℂ) * Q_B b₁ b₂) := by
      rw [← h1, Finset.mul_sum]
      refine Finset.sum_congr rfl fun b' _ => by simp only [ψ_B]; ring
    have hR : ∑ b'' : Fin (b + 1), H_B' b₂ b'' * ψ_B b₁ b'' =
        (-e_B b₂ : ℂ) * (((Real.sqrt (p_B b₂) : ℝ) : ℂ) * Q_B b₁ b₂) := by
      rw [Finset.sum_eq_single b₂]
      · simp [H_B', ψ_B]
      · intro b'' _ hb; simp [H_B', Ne.symm hb]
      · intro h; exact absurd (Finset.mem_univ _) h
    rw [hL, hR]; ring
  -- Assemble H_E' on E = ((B × R) × (B × R)) ⊕ Fin (m + 1) and Vtilde : (S × E) × S
  let H_E0 : Op ((Fin (b + 1) × Fin (r + 1)) × (Fin (b + 1) × Fin (r + 1))) :=
    (Hbath ⊗ₖ (1 : Op (Fin (r + 1))) + (1 : Op (Fin (b + 1))) ⊗ₖ Hresource) ⊗ₖ (1 : Op (Fin (b + 1) × Fin (r + 1))) +
    (1 : Op (Fin (b + 1) × Fin (r + 1))) ⊗ₖ (H_B' ⊗ₖ (1 : Op (Fin (r + 1))) + (1 : Op (Fin (b + 1))) ⊗ₖ H_R')
  let H_E' : Op (((Fin (b + 1) × Fin (r + 1)) × (Fin (b + 1) × Fin (r + 1))) ⊕ Fin (m + 1)) :=
    Matrix.fromBlocks H_E0 0 0 0
  let Vtilde : Matrix (Fin (s + 1) × (((Fin (b + 1) × Fin (r + 1)) × (Fin (b + 1) × Fin (r + 1))) ⊕ Fin (m + 1))) (Fin (s + 1)) ℂ :=
    Matrix.of fun (a, e) c =>
      match e with
      | Sum.inl ((b₁, r₁), (b₂, r₂)) =>
          ∑ b' : Fin (b + 1), ∑ r' : Fin (r + 1), U (a, (b₁, r₁)) (c, (b', r')) * ψ_B b' b₂ * ψ_R r' r₂
      | Sum.inr _ => 0
  have hHE0_herm : H_E0.IsHermitian := by
    have h1 : (Hbath ⊗ₖ (1 : Op (Fin (r + 1)))).IsHermitian := by
      change (Hbath ⊗ₖ (1 : Op (Fin (r + 1))))ᴴ = Hbath ⊗ₖ (1 : Op (Fin (r + 1)))
      rw [Matrix.conjTranspose_kronecker, hHb.eq, Matrix.conjTranspose_one]
    have h2 : ((1 : Op (Fin (b + 1))) ⊗ₖ Hresource).IsHermitian := by
      change ((1 : Op (Fin (b + 1))) ⊗ₖ Hresource)ᴴ = (1 : Op (Fin (b + 1))) ⊗ₖ Hresource
      rw [Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one, hHr.eq]
    have h3 : (H_B' ⊗ₖ (1 : Op (Fin (r + 1)))).IsHermitian := by
      change (H_B' ⊗ₖ (1 : Op (Fin (r + 1))))ᴴ = H_B' ⊗ₖ (1 : Op (Fin (r + 1)))
      rw [Matrix.conjTranspose_kronecker, hHB'_herm.eq, Matrix.conjTranspose_one]
    have h4 : ((1 : Op (Fin (b + 1))) ⊗ₖ H_R').IsHermitian := by
      change ((1 : Op (Fin (b + 1))) ⊗ₖ H_R')ᴴ = (1 : Op (Fin (b + 1))) ⊗ₖ H_R'
      rw [Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one, hHR'_herm.eq]
    have h5 : ((Hbath ⊗ₖ (1 : Op (Fin (r + 1))) + (1 : Op (Fin (b + 1))) ⊗ₖ Hresource) ⊗ₖ (1 : Op (Fin (b + 1) × Fin (r + 1)))).IsHermitian := by
      change ((Hbath ⊗ₖ (1 : Op (Fin (r + 1))) + (1 : Op (Fin (b + 1))) ⊗ₖ Hresource) ⊗ₖ (1 : Op (Fin (b + 1) × Fin (r + 1))))ᴴ = _
      rw [Matrix.conjTranspose_kronecker, (h1.add h2).eq, Matrix.conjTranspose_one]
    have h6 : ((1 : Op (Fin (b + 1) × Fin (r + 1))) ⊗ₖ (H_B' ⊗ₖ (1 : Op (Fin (r + 1))) + (1 : Op (Fin (b + 1))) ⊗ₖ H_R')).IsHermitian := by
      change ((1 : Op (Fin (b + 1) × Fin (r + 1))) ⊗ₖ (H_B' ⊗ₖ (1 : Op (Fin (r + 1))) + (1 : Op (Fin (b + 1))) ⊗ₖ H_R'))ᴴ = _
      rw [Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one, (h3.add h4).eq]
    exact h5.add h6
  have hHE'_herm : H_E'.IsHermitian := by
    change (Matrix.fromBlocks H_E0 0 0 0)ᴴ = Matrix.fromBlocks H_E0 0 0 0
    simp [Matrix.fromBlocks_conjTranspose, hHE0_herm.eq]
  -- Compute H_E0 *ᵥ χ
  have hHE0_χ : ∀ b₁ r₁ b₂ r₂,
      (H_E0 *ᵥ χ) ((b₁, r₁), (b₂, r₂)) = ψ_B b₁ b₂ * ηvec r₁ r₂ := by
    intro b₁ r₁ b₂ r₂
    simp only [H_E0, Matrix.mulVec, dotProduct, Matrix.add_apply, Matrix.kroneckerMap_apply,
      Matrix.one_apply, Fintype.sum_prod_type, χ]
    have hS1 : ∑ x : Fin (b + 1), ∑ y : Fin (r + 1), ∑ z : Fin (b + 1), ∑ w : Fin (r + 1),
        ((Hbath b₁ x * (if r₁ = y then 1 else 0) + (if b₁ = x then 1 else 0) * Hresource r₁ y) *
          (if (b₂, r₂) = (z, w) then 1 else 0)) * (ψ_B x z * ψ_R y w) =
        (∑ x : Fin (b + 1), Hbath b₁ x * ψ_B x b₂) * ψ_R r₁ r₂ +
        ψ_B b₁ b₂ * (∑ y : Fin (r + 1), Hresource r₁ y * ψ_R y r₂) := by
      have hinner : ∀ x y, ∑ z : Fin (b + 1), ∑ w : Fin (r + 1),
          ((Hbath b₁ x * (if r₁ = y then 1 else 0) + (if b₁ = x then 1 else 0) * Hresource r₁ y) *
            (if (b₂, r₂) = (z, w) then 1 else 0)) * (ψ_B x z * ψ_R y w) =
          (Hbath b₁ x * (if r₁ = y then 1 else 0) + (if b₁ = x then 1 else 0) * Hresource r₁ y) *
            (ψ_B x b₂ * ψ_R y r₂) := by
        intro x y
        rw [Finset.sum_eq_single b₂]
        · rw [Finset.sum_eq_single r₂]
          · simp
          · intro w _ hw; simp [Ne.symm hw]
          · intro h; exact absurd (Finset.mem_univ _) h
        · intro z _ hz; refine Finset.sum_eq_zero fun w _ => ?_; simp [Ne.symm hz]
        · intro h; exact absurd (Finset.mem_univ _) h
      simp_rw [hinner, add_mul, Finset.sum_add_distrib]
      congr 1
      · rw [Finset.sum_mul]
        refine Finset.sum_congr rfl fun x _ => ?_
        rw [Finset.sum_eq_single r₁]
        · simp; ring
        · intro y _ hy; simp [Ne.symm hy]
        · intro h; exact absurd (Finset.mem_univ _) h
      · rw [Finset.sum_eq_single b₁]
        · rw [Finset.mul_sum]
          refine Finset.sum_congr rfl fun y _ => by simp; ring
        · intro x _ hx; refine Finset.sum_eq_zero fun y _ => ?_; simp [Ne.symm hx]
        · intro h; exact absurd (Finset.mem_univ _) h
    have hS2 : ∑ x : Fin (b + 1), ∑ y : Fin (r + 1), ∑ z : Fin (b + 1), ∑ w : Fin (r + 1),
        ((if (b₁, r₁) = (x, y) then 1 else 0) *
          (H_B' b₂ z * (if r₂ = w then 1 else 0) + (if b₂ = z then 1 else 0) * H_R' r₂ w)) *
          (ψ_B x z * ψ_R y w) =
        (∑ z : Fin (b + 1), H_B' b₂ z * ψ_B b₁ z) * ψ_R r₁ r₂ +
        ψ_B b₁ b₂ * (∑ w : Fin (r + 1), H_R' r₂ w * ψ_R r₁ w) := by
      rw [Finset.sum_eq_single b₁]
      · rw [Finset.sum_eq_single r₁]
        · simp only [↓reduceIte, one_mul, add_mul, Finset.sum_add_distrib]
          congr 1
          · rw [Finset.sum_mul]
            refine Finset.sum_congr rfl fun z _ => ?_
            rw [Finset.sum_eq_single r₂]
            · simp; ring
            · intro w _ hw; simp [Ne.symm hw]
            · intro h; exact absurd (Finset.mem_univ _) h
          · rw [Finset.sum_eq_single b₂]
            · rw [Finset.mul_sum]
              refine Finset.sum_congr rfl fun w _ => by simp; ring
            · intro z _ hz; refine Finset.sum_eq_zero fun w _ => ?_; simp [Ne.symm hz]
            · intro h; exact absurd (Finset.mem_univ _) h
        · intro y _ hy; refine Finset.sum_eq_zero fun z _ => Finset.sum_eq_zero fun w _ => ?_
          simp [Ne.symm hy]
        · intro h; exact absurd (Finset.mem_univ _) h
      · intro x _ hx; refine Finset.sum_eq_zero fun y _ => Finset.sum_eq_zero fun z _ =>
          Finset.sum_eq_zero fun w _ => ?_
        simp [Ne.symm hx]
      · intro h; exact absurd (Finset.mem_univ _) h
    have houter : ∑ x : Fin (b + 1), ∑ y : Fin (r + 1), ∑ z : Fin (b + 1), ∑ w : Fin (r + 1),
        ((Hbath b₁ x * (if r₁ = y then 1 else 0) + (if b₁ = x then 1 else 0) * Hresource r₁ y) *
          (if (b₂, r₂) = (z, w) then 1 else 0) +
        (if (b₁, r₁) = (x, y) then 1 else 0) *
          (H_B' b₂ z * (if r₂ = w then 1 else 0) + (if b₂ = z then 1 else 0) * H_R' r₂ w)) *
          (ψ_B x z * ψ_R y w) =
        (∑ x : Fin (b + 1), ∑ y : Fin (r + 1), ∑ z : Fin (b + 1), ∑ w : Fin (r + 1),
          ((Hbath b₁ x * (if r₁ = y then 1 else 0) + (if b₁ = x then 1 else 0) * Hresource r₁ y) *
            (if (b₂, r₂) = (z, w) then 1 else 0)) * (ψ_B x z * ψ_R y w)) +
        (∑ x : Fin (b + 1), ∑ y : Fin (r + 1), ∑ z : Fin (b + 1), ∑ w : Fin (r + 1),
          ((if (b₁, r₁) = (x, y) then 1 else 0) *
            (H_B' b₂ z * (if r₂ = w then 1 else 0) + (if b₂ = z then 1 else 0) * H_R' r₂ w)) *
            (ψ_B x z * ψ_R y w)) := by
      simp only [← Finset.sum_add_distrib]
      refine Finset.sum_congr rfl fun x _ => Finset.sum_congr rfl fun y _ =>
        Finset.sum_congr rfl fun z _ => Finset.sum_congr rfl fun w _ => add_mul _ _ _
    rw [houter, hS1, hS2]
    have h0 := hHB_annih b₁ b₂
    calc (∑ x : Fin (b + 1), Hbath b₁ x * ψ_B x b₂) * ψ_R r₁ r₂ +
          ψ_B b₁ b₂ * (∑ y : Fin (r + 1), Hresource r₁ y * ψ_R y r₂) +
          ((∑ z : Fin (b + 1), H_B' b₂ z * ψ_B b₁ z) * ψ_R r₁ r₂ +
          ψ_B b₁ b₂ * (∑ w : Fin (r + 1), H_R' r₂ w * ψ_R r₁ w))
        = ((∑ x : Fin (b + 1), Hbath b₁ x * ψ_B x b₂) + (∑ z : Fin (b + 1), H_B' b₂ z * ψ_B b₁ z)) * ψ_R r₁ r₂ +
          ψ_B b₁ b₂ * ηvec r₁ r₂ := by simp only [ηvec]; ring
      _ = ψ_B b₁ b₂ * ηvec r₁ r₂ := by rw [h0, zero_mul, zero_add]
  -- Helper: lifting any vector f : ((B × R) × (B × R)) → ℂ through U
  let liftVec (f : ((Fin (b + 1) × Fin (r + 1)) × (Fin (b + 1) × Fin (r + 1))) → ℂ) :
      Matrix (Fin (s + 1) × (((Fin (b + 1) × Fin (r + 1)) × (Fin (b + 1) × Fin (r + 1))) ⊕ Fin (m + 1))) (Fin (s + 1)) ℂ :=
    Matrix.of fun (a, e) c =>
      match e with
      | Sum.inl ((b₁, r₁), (b₂, r₂)) =>
          ∑ b' : Fin (b + 1), ∑ r' : Fin (r + 1), U (a, (b₁, r₁)) (c, (b', r')) * f ((b', r'), (b₂, r₂))
      | Sum.inr _ => 0
  have hlift_mul : ∀ (f₁ f₂ : ((Fin (b + 1) × Fin (r + 1)) × (Fin (b + 1) × Fin (r + 1))) → ℂ),
      (liftVec f₁)ᴴ * liftVec f₂ = (∑ e₀, star (f₁ e₀) * f₂ e₀) • (1 : Op (Fin (s + 1))) := by
    intro f₁ f₂
    ext c₁ c₂
    simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.smul_apply, Matrix.one_apply,
      smul_eq_mul, Fintype.sum_prod_type, Fintype.sum_sum_type, liftVec, Matrix.of_apply,
      star_zero, zero_mul, Finset.sum_const_zero, add_zero]
    have hUcontract : ∀ (b'₁ b'₂ : Fin (b + 1)) (r'₁ r'₂ : Fin (r + 1)),
        ∑ a : Fin (s + 1), ∑ b₁ : Fin (b + 1), ∑ r₁ : Fin (r + 1),
          star (U (a, (b₁, r₁)) (c₁, (b'₁, r'₁))) * U (a, (b₁, r₁)) (c₂, (b'₂, r'₂)) =
        if c₁ = c₂ ∧ b'₁ = b'₂ ∧ r'₁ = r'₂ then 1 else 0 := by
      intro b'₁ b'₂ r'₁ r'₂
      have h := congrArg (fun M => M (c₁, (b'₁, r'₁)) (c₂, (b'₂, r'₂)))
        (unitary_conjTranspose_mul hU)
      simpa [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.one_apply,
        Fintype.sum_prod_type] using h
    let F : (Fin (s + 1) × Fin (b + 1) × Fin (r + 1) × Fin (b + 1) × Fin (r + 1) ×
        Fin (b + 1) × Fin (r + 1) × Fin (b + 1) × Fin (r + 1)) → ℂ :=
      fun (a, b₁, r₁, b₂, r₂, b'₁, r'₁, b'₂, r'₂) =>
        (star (U (a, (b₁, r₁)) (c₁, (b'₁, r'₁))) * U (a, (b₁, r₁)) (c₂, (b'₂, r'₂))) *
        (star (f₁ ((b'₁, r'₁), (b₂, r₂))) * f₂ ((b'₂, r'₂), (b₂, r₂)))
    have hL : ∑ a : Fin (s + 1), ∑ b₁ : Fin (b + 1), ∑ r₁ : Fin (r + 1), ∑ b₂ : Fin (b + 1), ∑ r₂ : Fin (r + 1),
        star (∑ b' : Fin (b + 1), ∑ r' : Fin (r + 1), U (a, (b₁, r₁)) (c₁, (b', r')) * f₁ ((b', r'), (b₂, r₂))) *
          (∑ b' : Fin (b + 1), ∑ r' : Fin (r + 1), U (a, (b₁, r₁)) (c₂, (b', r')) * f₂ ((b', r'), (b₂, r₂))) =
        ∑ x, F x := by
      simp only [Fintype.sum_prod_type, F]
      refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun b₁ _ =>
        Finset.sum_congr rfl fun r₁ _ => Finset.sum_congr rfl fun b₂ _ =>
        Finset.sum_congr rfl fun r₂ _ => ?_
      rw [star_sum, Finset.sum_mul]
      refine Finset.sum_congr rfl fun b'₁ _ => ?_
      rw [star_sum, Finset.sum_mul]
      refine Finset.sum_congr rfl fun r'₁ _ => ?_
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun b'₂ _ => ?_
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun r'₂ _ => ?_
      simp only [star_mul']; ring
    have hR : ∑ x, F x = ∑ b'₁ : Fin (b + 1), ∑ r'₁ : Fin (r + 1), ∑ b'₂ : Fin (b + 1), ∑ r'₂ : Fin (r + 1),
        ∑ b₂ : Fin (b + 1), ∑ r₂ : Fin (r + 1),
        (if c₁ = c₂ ∧ b'₁ = b'₂ ∧ r'₁ = r'₂ then (1 : ℂ) else 0) *
        (star (f₁ ((b'₁, r'₁), (b₂, r₂))) * f₂ ((b'₂, r'₂), (b₂, r₂))) := by
      let eqv : (Fin (s + 1) × Fin (b + 1) × Fin (r + 1) × Fin (b + 1) × Fin (r + 1) ×
          Fin (b + 1) × Fin (r + 1) × Fin (b + 1) × Fin (r + 1)) ≃
          (Fin (b + 1) × Fin (r + 1) × Fin (b + 1) × Fin (r + 1) × Fin (b + 1) × Fin (r + 1) ×
          Fin (s + 1) × Fin (b + 1) × Fin (r + 1)) :=
        { toFun := fun (a, b₁, r₁, b₂, r₂, b'₁, r'₁, b'₂, r'₂) => (b'₁, r'₁, b'₂, r'₂, b₂, r₂, a, b₁, r₁)
          invFun := fun (b'₁, r'₁, b'₂, r'₂, b₂, r₂, a, b₁, r₁) => (a, b₁, r₁, b₂, r₂, b'₁, r'₁, b'₂, r'₂)
          left_inv := fun _ => rfl
          right_inv := fun _ => rfl }
      rw [Fintype.sum_equiv eqv _ (fun y => F (eqv.symm y)) (fun x => by simp)]
      simp only [Fintype.sum_prod_type, eqv, Equiv.coe_fn_symm_mk, F]
      refine Finset.sum_congr rfl fun b'₁ _ => Finset.sum_congr rfl fun r'₁ _ =>
        Finset.sum_congr rfl fun b'₂ _ => Finset.sum_congr rfl fun r'₂ _ =>
        Finset.sum_congr rfl fun b₂ _ => Finset.sum_congr rfl fun r₂ _ => ?_
      rw [← hUcontract b'₁ b'₂ r'₁ r'₂]
      simp_rw [Finset.sum_mul]
    rw [hL, hR]
    by_cases hc : c₁ = c₂
    · subst hc
      simp only [true_and, ↓reduceIte, mul_one]
      refine Finset.sum_congr rfl fun b'₁ _ => Finset.sum_congr rfl fun r'₁ _ => ?_
      rw [Finset.sum_eq_single b'₁]
      · rw [Finset.sum_eq_single r'₁]
        · simp
        · intro r'₂ _ hr; simp [Ne.symm hr]
        · intro h; exact absurd (Finset.mem_univ _) h
      · intro b'₂ _ hb; refine Finset.sum_eq_zero fun r'₂ _ =>
          Finset.sum_eq_zero fun b₂ _ => Finset.sum_eq_zero fun r₂ _ => by simp [Ne.symm hb]
      · intro h; exact absurd (Finset.mem_univ _) h
    · simp [hc]
  have hVt_eq_lift : Vtilde = liftVec χ := by
    ext ⟨a, e⟩ c
    cases e with
    | inl e0 =>
      rcases e0 with ⟨⟨b₁, r₁⟩, ⟨b₂, r₂⟩⟩
      simp only [Vtilde, liftVec, χ, Matrix.of_apply]
      refine Finset.sum_congr rfl fun b' _ => Finset.sum_congr rfl fun r' _ => by ring
    | inr k => rfl
  -- Verify Vtilde is an isometry: Vtildeᴴ * Vtilde = 1
  have hVt_iso : Vtildeᴴ * Vtilde = 1 := by
    rw [hVt_eq_lift, hlift_mul]
    have hχnorm : ∑ e₀ : (Fin (b + 1) × Fin (r + 1)) × (Fin (b + 1) × Fin (r + 1)),
        star (χ e₀) * χ e₀ = 1 := by
      simp only [Fintype.sum_prod_type, χ, star_mul']
      calc ∑ b₁ : Fin (b + 1), ∑ r₁ : Fin (r + 1), ∑ b₂ : Fin (b + 1), ∑ r₂ : Fin (r + 1),
            star (ψ_B b₁ b₂) * star (ψ_R r₁ r₂) * (ψ_B b₁ b₂ * ψ_R r₁ r₂)
          = (∑ b₁ : Fin (b + 1), ∑ b₂ : Fin (b + 1), star (ψ_B b₁ b₂) * ψ_B b₁ b₂) *
            (∑ r₁ : Fin (r + 1), ∑ r₂ : Fin (r + 1), star (ψ_R r₁ r₂) * ψ_R r₁ r₂) := by
            rw [Finset.sum_mul]
            refine Finset.sum_congr rfl fun b₁ _ => ?_
            rw [Finset.sum_comm]
            conv_rhs => rw [Finset.sum_mul]
            refine Finset.sum_congr rfl fun b₂ _ => ?_
            rw [Finset.mul_sum]
            refine Finset.sum_congr rfl fun r₁ _ => ?_
            rw [Finset.mul_sum]
            refine Finset.sum_congr rfl fun r₂ _ => by ring
        _ = 1 := by rw [hψB_norm, hψR_norm, mul_one]
    rw [hχnorm, one_smul]
  -- Verify Vtilde induces the exact same channel as assistedChannel U (gibbsState β Hbath) η
  have hVt_chan : (fun ρ => partialTraceRight (Vtilde * ρ * Vtildeᴴ)) =
      assistedChannel U (gibbsState β Hbath) η := by
    funext ρ
    ext a₁ a₂
    simp only [assistedChannel, partialTraceRight, Matrix.of_apply, Matrix.mul_apply,
      Matrix.conjTranspose_apply, Matrix.kroneckerMap_apply, Fintype.sum_prod_type,
      Fintype.sum_sum_type, Vtilde, zero_mul, mul_zero, star_zero, Finset.sum_const_zero, add_zero]
    refine Finset.sum_congr rfl fun b₁ _ => Finset.sum_congr rfl fun r₁ _ => ?_
    let G : (Fin (b + 1) × Fin (r + 1) × Fin (s + 1) × Fin (s + 1) × Fin (b + 1) × Fin (r + 1) × Fin (b + 1) × Fin (r + 1)) → ℂ :=
      fun (b₂, r₂, c₂, c₁, b'₁, r'₁, b'₂, r'₂) =>
        U (a₁, (b₁, r₁)) (c₁, (b'₁, r'₁)) * ρ c₁ c₂ * star (U (a₂, (b₁, r₁)) (c₂, (b'₂, r'₂))) *
          (ψ_B b'₁ b₂ * star (ψ_B b'₂ b₂)) * (ψ_R r'₁ r₂ * star (ψ_R r'₂ r₂))
    have hLHS : ∑ b₂ : Fin (b + 1), ∑ r₂ : Fin (r + 1),
        ∑ c₂ : Fin (s + 1),
          (∑ c₁ : Fin (s + 1),
            (∑ b'₁ : Fin (b + 1), ∑ r'₁ : Fin (r + 1), U (a₁, (b₁, r₁)) (c₁, (b'₁, r'₁)) * ψ_B b'₁ b₂ * ψ_R r'₁ r₂) *
            ρ c₁ c₂) *
          star (∑ b'₂ : Fin (b + 1), ∑ r'₂ : Fin (r + 1), U (a₂, (b₁, r₁)) (c₂, (b'₂, r'₂)) * ψ_B b'₂ b₂ * ψ_R r'₂ r₂) =
        ∑ x, G x := by
      simp only [Fintype.sum_prod_type, G]
      refine Finset.sum_congr rfl fun b₂ _ => Finset.sum_congr rfl fun r₂ _ =>
        Finset.sum_congr rfl fun c₂ _ => ?_
      rw [Finset.sum_mul]
      refine Finset.sum_congr rfl fun c₁ _ => ?_
      rw [Finset.sum_mul, Finset.sum_mul]
      refine Finset.sum_congr rfl fun b'₁ _ => ?_
      rw [Finset.sum_mul, Finset.sum_mul]
      refine Finset.sum_congr rfl fun r'₁ _ => ?_
      rw [star_sum, Finset.mul_sum]
      refine Finset.sum_congr rfl fun b'₂ _ => ?_
      rw [star_sum, Finset.mul_sum]
      refine Finset.sum_congr rfl fun r'₂ _ => ?_
      simp only [star_mul']; ring
    let eqv : (Fin (b + 1) × Fin (r + 1) × Fin (s + 1) × Fin (s + 1) × Fin (b + 1) × Fin (r + 1) × Fin (b + 1) × Fin (r + 1)) ≃
        (Fin (s + 1) × Fin (b + 1) × Fin (r + 1) × Fin (s + 1) × Fin (b + 1) × Fin (r + 1) × Fin (b + 1) × Fin (r + 1)) :=
      { toFun := fun (b₂, r₂, c₂, c₁, b'₁, r'₁, b'₂, r'₂) => (c₂, b'₂, r'₂, c₁, b'₁, r'₁, b₂, r₂)
        invFun := fun (c₂, b'₂, r'₂, c₁, b'₁, r'₁, b₂, r₂) => (b₂, r₂, c₂, c₁, b'₁, r'₁, b'₂, r'₂)
        left_inv := fun _ => rfl
        right_inv := fun _ => rfl }
    have hRHS : ∑ c₂ : Fin (s + 1), ∑ b'₂ : Fin (b + 1), ∑ r'₂ : Fin (r + 1),
        (∑ c₁ : Fin (s + 1), ∑ b'₁ : Fin (b + 1), ∑ r'₁ : Fin (r + 1),
          U (a₁, (b₁, r₁)) (c₁, (b'₁, r'₁)) * (ρ c₁ c₂ * (gibbsState β Hbath b'₁ b'₂ * η r'₁ r'₂))) *
        star (U (a₂, (b₁, r₁)) (c₂, (b'₂, r'₂))) =
        ∑ y, G (eqv.symm y) := by
      simp only [Fintype.sum_prod_type, eqv, Equiv.coe_fn_symm_mk, G]
      refine Finset.sum_congr rfl fun c₂ _ => Finset.sum_congr rfl fun b'₂ _ =>
        Finset.sum_congr rfl fun r'₂ _ => ?_
      rw [Finset.sum_mul]
      refine Finset.sum_congr rfl fun c₁ _ => ?_
      rw [Finset.sum_mul]
      refine Finset.sum_congr rfl fun b'₁ _ => ?_
      rw [Finset.sum_mul]
      refine Finset.sum_congr rfl fun r'₁ _ => ?_
      rw [← hψB_tr b'₁ b'₂, ← hψR_tr r'₁ r'₂]
      rw [Finset.sum_mul, Finset.mul_sum, Finset.mul_sum, Finset.sum_mul]
      refine Finset.sum_congr rfl fun b₂ _ => ?_
      rw [Finset.mul_sum, Finset.mul_sum, Finset.mul_sum, Finset.sum_mul]
      refine Finset.sum_congr rfl fun r₂ _ => by ring
    rw [hLHS, hRHS]
    exact Fintype.sum_equiv eqv _ _ (fun x => by simp)
  -- Energy action: (H ⊗ I + I ⊗ H_E') * Vtilde = Vtilde * H + Gerr
  let Gerr : Matrix (Fin (s + 1) × (((Fin (b + 1) × Fin (r + 1)) × (Fin (b + 1) × Fin (r + 1))) ⊕ Fin (m + 1))) (Fin (s + 1)) ℂ :=
    liftVec (H_E0 *ᵥ χ)
  have hEnergy_eq : (H ⊗ₖ (1 : Op (PurEnv b r m)) + (1 : Op (Fin (s + 1))) ⊗ₖ H_E') * Vtilde =
      Vtilde * H + Gerr := by
    ext ⟨a, e⟩ c
    cases e with
    | inr k =>
      simp only [Matrix.add_apply, Matrix.mul_apply, Matrix.kroneckerMap_apply, Matrix.one_apply,
        Fintype.sum_prod_type, Fintype.sum_sum_type, Vtilde, Gerr, liftVec, H_E',
        Matrix.fromBlocks_apply₂₁, Matrix.fromBlocks_apply₂₂, Matrix.zero_apply, Matrix.of_apply,
        Sum.inr.injEq, reduceCtorEq, ↓reduceIte, mul_zero, zero_mul, add_zero, Finset.sum_const_zero]
    | inl e0 =>
      rcases e0 with ⟨⟨b₁, r₁⟩, ⟨b₂, r₂⟩⟩
      simp only [Matrix.add_apply, Matrix.mul_apply, Matrix.kroneckerMap_apply, Matrix.one_apply,
        Fintype.sum_prod_type, Fintype.sum_sum_type, Vtilde, Gerr, liftVec, H_E',
        Matrix.fromBlocks_apply₁₁, Matrix.fromBlocks_apply₁₂, Matrix.zero_apply, Matrix.of_apply,
        Sum.inl.injEq, mul_zero, zero_mul, add_zero, Finset.sum_const_zero]
      -- Simplify LHS by splitting H_E0 = H_BR ⊗ 1 + 1 ⊗ H_B'R'
      let H_BR : Op (Fin (b + 1) × Fin (r + 1)) := Hbath ⊗ₖ (1 : Op (Fin (r + 1))) + (1 : Op (Fin (b + 1))) ⊗ₖ Hresource
      let H_BR' : Op (Fin (b + 1) × Fin (r + 1)) := H_B' ⊗ₖ (1 : Op (Fin (r + 1))) + (1 : Op (Fin (b + 1))) ⊗ₖ H_R'
      have hLHS_split :
          ∑ x : Fin (s + 1), ∑ x₁ : Fin (b + 1), ∑ x₂ : Fin (r + 1), ∑ y₁ : Fin (b + 1), ∑ y₂ : Fin (r + 1),
            (H a x * (if ((b₁, r₁), (b₂, r₂)) = ((x₁, x₂), (y₁, y₂)) then 1 else 0) +
              (if a = x then 1 else 0) * H_E0 ((b₁, r₁), (b₂, r₂)) ((x₁, x₂), (y₁, y₂))) *
            (∑ b' : Fin (b + 1), ∑ r' : Fin (r + 1), U (x, (x₁, x₂)) (c, (b', r')) * ψ_B b' y₁ * ψ_R r' y₂) =
          (∑ b' : Fin (b + 1), ∑ r' : Fin (r + 1),
            (∑ x : Fin (s + 1), ∑ x₁ : Fin (b + 1), ∑ x₂ : Fin (r + 1),
              totalHamiltonian H Hbath Hresource (a, (b₁, r₁)) (x, (x₁, x₂)) *
                U (x, (x₁, x₂)) (c, (b', r'))) * (ψ_B b' b₂ * ψ_R r' r₂)) +
          (∑ b' : Fin (b + 1), ∑ r' : Fin (r + 1), U (a, (b₁, r₁)) (c, (b', r')) *
            (∑ y₁ : Fin (b + 1), ∑ y₂ : Fin (r + 1), H_BR' (b₂, r₂) (y₁, y₂) * (ψ_B b' y₁ * ψ_R r' y₂))) := by
        have hHE0_apply : ∀ (x₁ : Fin (b + 1)) (x₂ : Fin (r + 1)) (y₁ : Fin (b + 1)) (y₂ : Fin (r + 1)),
            H_E0 ((b₁, r₁), (b₂, r₂)) ((x₁, x₂), (y₁, y₂)) =
            H_BR (b₁, r₁) (x₁, x₂) * (if (b₂, r₂) = (y₁, y₂) then 1 else 0) +
            (if (b₁, r₁) = (x₁, x₂) then 1 else 0) * H_BR' (b₂, r₂) (y₁, y₂) := by
          intro x₁ x₂ y₁ y₂
          simp [H_E0, H_BR, H_BR', Matrix.add_apply, Matrix.kroneckerMap_apply, Matrix.one_apply]
        simp_rw [hHE0_apply]
        have htot_apply : ∀ (x : Fin (s + 1)) (x₁ : Fin (b + 1)) (x₂ : Fin (r + 1)),
            totalHamiltonian H Hbath Hresource (a, (b₁, r₁)) (x, (x₁, x₂)) =
            H a x * (if (b₁, r₁) = (x₁, x₂) then 1 else 0) +
            (if a = x then 1 else 0) * H_BR (b₁, r₁) (x₁, x₂) := by
          intro x x₁ x₂
          simp [totalHamiltonian, H_BR, Matrix.add_apply, Matrix.kroneckerMap_apply, Matrix.one_apply]
        have hsplit1 : ∀ x x₁ x₂ y₁ y₂,
            (H a x * (if ((b₁, r₁), (b₂, r₂)) = ((x₁, x₂), (y₁, y₂)) then 1 else 0) +
              (if a = x then 1 else 0) *
                (H_BR (b₁, r₁) (x₁, x₂) * (if (b₂, r₂) = (y₁, y₂) then 1 else 0) +
                 (if (b₁, r₁) = (x₁, x₂) then 1 else 0) * H_BR' (b₂, r₂) (y₁, y₂))) =
            totalHamiltonian H Hbath Hresource (a, (b₁, r₁)) (x, (x₁, x₂)) *
              (if (b₂, r₂) = (y₁, y₂) then 1 else 0) +
            (if a = x ∧ (b₁, r₁) = (x₁, x₂) then 1 else 0) * H_BR' (b₂, r₂) (y₁, y₂) := by
          intro x x₁ x₂ y₁ y₂
          rw [htot_apply]
          by_cases h1 : a = x <;> by_cases h2 : (b₁, r₁) = (x₁, x₂) <;>
            by_cases h3 : (b₂, r₂) = (y₁, y₂) <;> simp [h1, h2, h3] <;> ring
        simp_rw [hsplit1, add_mul, Finset.sum_add_distrib]
        congr 1
        · have h1 : ∀ x x₁ x₂,
              ∑ y₁ : Fin (b + 1), ∑ y₂ : Fin (r + 1),
                totalHamiltonian H Hbath Hresource (a, (b₁, r₁)) (x, (x₁, x₂)) *
                  (if (b₂, r₂) = (y₁, y₂) then 1 else 0) *
                (∑ b' : Fin (b + 1), ∑ r' : Fin (r + 1), U (x, (x₁, x₂)) (c, (b', r')) * ψ_B b' y₁ * ψ_R r' y₂) =
              ∑ b' : Fin (b + 1), ∑ r' : Fin (r + 1),
                totalHamiltonian H Hbath Hresource (a, (b₁, r₁)) (x, (x₁, x₂)) *
                  U (x, (x₁, x₂)) (c, (b', r')) * (ψ_B b' b₂ * ψ_R r' r₂) := by
            intro x x₁ x₂
            rw [Finset.sum_eq_single b₂]
            · rw [Finset.sum_eq_single r₂]
              · simp only [↓reduceIte, mul_one, Finset.mul_sum]
                refine Finset.sum_congr rfl fun b' _ => Finset.sum_congr rfl fun r' _ => by ring
              · intro y₂ _ hy₂; simp [Ne.symm hy₂]
              · intro h; exact absurd (Finset.mem_univ _) h
            · intro y₁ _ hy₁; refine Finset.sum_eq_zero fun y₂ _ => by simp [Ne.symm hy₁]
            · intro h; exact absurd (Finset.mem_univ _) h
          simp_rw [h1]
          let eqv : (Fin (s + 1) × Fin (b + 1) × Fin (r + 1) × Fin (b + 1) × Fin (r + 1)) ≃
              (Fin (b + 1) × Fin (r + 1) × Fin (s + 1) × Fin (b + 1) × Fin (r + 1)) :=
            { toFun := fun (x, x₁, x₂, b', r') => (b', r', x, x₁, x₂)
              invFun := fun (b', r', x, x₁, x₂) => (x, x₁, x₂, b', r')
              left_inv := fun _ => rfl
              right_inv := fun _ => rfl }
          have hA : ∑ x : Fin (s + 1), ∑ x₁ : Fin (b + 1), ∑ x₂ : Fin (r + 1), ∑ b' : Fin (b + 1), ∑ r' : Fin (r + 1),
              totalHamiltonian H Hbath Hresource (a, (b₁, r₁)) (x, (x₁, x₂)) *
                U (x, (x₁, x₂)) (c, (b', r')) * (ψ_B b' b₂ * ψ_R r' r₂) =
              ∑ b' : Fin (b + 1), ∑ r' : Fin (r + 1), ∑ x : Fin (s + 1), ∑ x₁ : Fin (b + 1), ∑ x₂ : Fin (r + 1),
                totalHamiltonian H Hbath Hresource (a, (b₁, r₁)) (x, (x₁, x₂)) *
                  U (x, (x₁, x₂)) (c, (b', r')) * (ψ_B b' b₂ * ψ_R r' r₂) := by
            simpa only [Fintype.sum_prod_type] using Fintype.sum_equiv eqv
              (fun (z : Fin (s + 1) × Fin (b + 1) × Fin (r + 1) × Fin (b + 1) × Fin (r + 1)) =>
                totalHamiltonian H Hbath Hresource (a, (b₁, r₁)) (z.1, (z.2.1, z.2.2.1)) *
                  U (z.1, (z.2.1, z.2.2.1)) (c, (z.2.2.2.1, z.2.2.2.2)) *
                  (ψ_B z.2.2.2.1 b₂ * ψ_R z.2.2.2.2 r₂))
              (fun (w : Fin (b + 1) × Fin (r + 1) × Fin (s + 1) × Fin (b + 1) × Fin (r + 1)) =>
                totalHamiltonian H Hbath Hresource (a, (b₁, r₁)) (w.2.2.1, (w.2.2.2.1, w.2.2.2.2)) *
                  U (w.2.2.1, (w.2.2.2.1, w.2.2.2.2)) (c, (w.1, w.2.1)) *
                  (ψ_B w.1 b₂ * ψ_R w.2.1 r₂))
              (fun _ => rfl)
          rw [hA]
          refine Finset.sum_congr rfl fun b' _ => Finset.sum_congr rfl fun r' _ => ?_
          simp_rw [← Finset.sum_mul]
        · rw [Finset.sum_eq_single a]
          · rw [Finset.sum_eq_single b₁]
            · rw [Finset.sum_eq_single r₁]
              · simp only [true_and, ↓reduceIte, one_mul]
                simp_rw [Finset.mul_sum]
                let eqv : (Fin (b + 1) × Fin (r + 1) × Fin (b + 1) × Fin (r + 1)) ≃
                    (Fin (b + 1) × Fin (r + 1) × Fin (b + 1) × Fin (r + 1)) :=
                  { toFun := fun (y₁, y₂, b', r') => (b', r', y₁, y₂)
                    invFun := fun (b', r', y₁, y₂) => (y₁, y₂, b', r')
                    left_inv := fun _ => rfl
                    right_inv := fun _ => rfl }
                simpa only [Fintype.sum_prod_type] using Fintype.sum_equiv eqv
                  (fun (z : Fin (b + 1) × Fin (r + 1) × Fin (b + 1) × Fin (r + 1)) =>
                    H_BR' (b₂, r₂) (z.1, z.2.1) *
                      (U (a, (b₁, r₁)) (c, (z.2.2.1, z.2.2.2)) * ψ_B z.2.2.1 z.1 * ψ_R z.2.2.2 z.2.1))
                  (fun (w : Fin (b + 1) × Fin (r + 1) × Fin (b + 1) × Fin (r + 1)) =>
                    U (a, (b₁, r₁)) (c, (w.1, w.2.1)) *
                      (H_BR' (b₂, r₂) (w.2.2.1, w.2.2.2) * (ψ_B w.1 w.2.2.1 * ψ_R w.2.1 w.2.2.2)))
                  (fun (y₁, y₂, b', r') => by simp only [eqv, Equiv.coe_fn_mk]; ring)
              · intro x₂ _ hx₂
                refine Finset.sum_eq_zero fun y₁ _ => Finset.sum_eq_zero fun y₂ _ => by
                  simp [Ne.symm hx₂]
              · intro h; exact absurd (Finset.mem_univ _) h
            · intro x₁ _ hx₁
              refine Finset.sum_eq_zero fun x₂ _ => Finset.sum_eq_zero fun y₁ _ =>
                Finset.sum_eq_zero fun y₂ _ => by simp [Ne.symm hx₁]
            · intro h; exact absurd (Finset.mem_univ _) h
          · intro x _ hx
            refine Finset.sum_eq_zero fun x₁ _ => Finset.sum_eq_zero fun x₂ _ =>
              Finset.sum_eq_zero fun y₁ _ => Finset.sum_eq_zero fun y₂ _ => by simp [Ne.symm hx]
          · intro h; exact absurd (Finset.mem_univ _) h
      rw [hLHS_split]
      have hcomm_entry : ∀ b' r',
          ∑ x : Fin (s + 1), ∑ x₁ : Fin (b + 1), ∑ x₂ : Fin (r + 1),
            totalHamiltonian H Hbath Hresource (a, (b₁, r₁)) (x, (x₁, x₂)) *
              U (x, (x₁, x₂)) (c, (b', r')) =
          ∑ x : Fin (s + 1), ∑ x₁ : Fin (b + 1), ∑ x₂ : Fin (r + 1),
            U (a, (b₁, r₁)) (x, (x₁, x₂)) *
              totalHamiltonian H Hbath Hresource (x, (x₁, x₂)) (c, (b', r')) := by
        intro b' r'
        have h := congrArg (fun M => M (a, (b₁, r₁)) (c, (b', r'))) hComm.eq.symm
        simpa [Matrix.mul_apply, Fintype.sum_prod_type] using h
      simp_rw [hcomm_entry]
      have htot_split : ∀ x x₁ x₂ b' r',
          totalHamiltonian H Hbath Hresource (x, (x₁, x₂)) (c, (b', r')) =
          H x c * (if (x₁, x₂) = (b', r') then 1 else 0) +
          (if x = c then 1 else 0) * H_BR (x₁, x₂) (b', r') := by
        intro x x₁ x₂ b' r'
        simp [totalHamiltonian, H_BR, Matrix.add_apply, Matrix.kroneckerMap_apply, Matrix.one_apply]
      have hpart1 :
          ∑ b' : Fin (b + 1), ∑ r' : Fin (r + 1),
            (∑ x : Fin (s + 1), ∑ x₁ : Fin (b + 1), ∑ x₂ : Fin (r + 1),
              U (a, (b₁, r₁)) (x, (x₁, x₂)) *
                totalHamiltonian H Hbath Hresource (x, (x₁, x₂)) (c, (b', r'))) *
              (ψ_B b' b₂ * ψ_R r' r₂) =
          (∑ c' : Fin (s + 1),
            (∑ b' : Fin (b + 1), ∑ r' : Fin (r + 1), U (a, (b₁, r₁)) (c', (b', r')) * ψ_B b' b₂ * ψ_R r' r₂) * H c' c) +
          (∑ x₁ : Fin (b + 1), ∑ x₂ : Fin (r + 1), U (a, (b₁, r₁)) (c, (x₁, x₂)) *
            (∑ b' : Fin (b + 1), ∑ r' : Fin (r + 1), H_BR (x₁, x₂) (b', r') * (ψ_B b' b₂ * ψ_R r' r₂))) := by
        simp_rw [htot_split, mul_add, Finset.sum_add_distrib, add_mul, Finset.sum_add_distrib]
        congr 1
        · have h1 : ∀ b' r',
              (∑ x : Fin (s + 1), ∑ x₁ : Fin (b + 1), ∑ x₂ : Fin (r + 1),
                U (a, (b₁, r₁)) (x, (x₁, x₂)) * (H x c * (if (x₁, x₂) = (b', r') then 1 else 0))) *
                (ψ_B b' b₂ * ψ_R r' r₂) =
              ∑ c' : Fin (s + 1),
                U (a, (b₁, r₁)) (c', (b', r')) * ψ_B b' b₂ * ψ_R r' r₂ * H c' c := by
            intro b' r'
            rw [Finset.sum_mul]
            refine Finset.sum_congr rfl fun c' _ => ?_
            rw [Finset.sum_eq_single b']
            · rw [Finset.sum_eq_single r']
              · simp; ring
              · intro x₂ _ hx₂; simp [hx₂]
              · intro h; exact absurd (Finset.mem_univ _) h
            · intro x₁ _ hx₁; refine Finset.sum_eq_zero fun x₂ _ => by simp [hx₁]
            · intro h; exact absurd (Finset.mem_univ _) h
          simp_rw [h1]
          let eqv : (Fin (b + 1) × Fin (r + 1) × Fin (s + 1)) ≃ (Fin (s + 1) × Fin (b + 1) × Fin (r + 1)) :=
            { toFun := fun (b', r', c') => (c', b', r')
              invFun := fun (c', b', r') => (b', r', c')
              left_inv := fun _ => rfl
              right_inv := fun _ => rfl }
          have hsw := Fintype.sum_equiv eqv
            (fun (z : Fin (b + 1) × Fin (r + 1) × Fin (s + 1)) =>
              U (a, (b₁, r₁)) (z.2.2, (z.1, z.2.1)) * ψ_B z.1 b₂ * ψ_R z.2.1 r₂ * H z.2.2 c)
            (fun (w : Fin (s + 1) × Fin (b + 1) × Fin (r + 1)) =>
              U (a, (b₁, r₁)) (w.1, (w.2.1, w.2.2)) * ψ_B w.2.1 b₂ * ψ_R w.2.2 r₂ * H w.1 c)
            (fun _ => rfl)
          simp only [Fintype.sum_prod_type] at hsw
          rw [hsw]
          refine Finset.sum_congr rfl fun c' _ => ?_
          simp_rw [← Finset.sum_mul]
        · have h2 : ∀ b' r',
              (∑ x : Fin (s + 1), ∑ x₁ : Fin (b + 1), ∑ x₂ : Fin (r + 1),
                U (a, (b₁, r₁)) (x, (x₁, x₂)) * ((if x = c then 1 else 0) * H_BR (x₁, x₂) (b', r'))) *
                (ψ_B b' b₂ * ψ_R r' r₂) =
              ∑ x₁ : Fin (b + 1), ∑ x₂ : Fin (r + 1),
                U (a, (b₁, r₁)) (c, (x₁, x₂)) * (H_BR (x₁, x₂) (b', r') * (ψ_B b' b₂ * ψ_R r' r₂)) := by
            intro b' r'
            rw [Finset.sum_eq_single c]
            · simp only [↓reduceIte, one_mul, Finset.sum_mul]
              refine Finset.sum_congr rfl fun x₁ _ => Finset.sum_congr rfl fun x₂ _ => by ring
            · intro x _ hx
              refine Finset.sum_eq_zero fun x₁ _ => Finset.sum_eq_zero fun x₂ _ => by simp [hx]
            · intro h; exact absurd (Finset.mem_univ _) h
          simp_rw [h2]
          let eqv : (Fin (b + 1) × Fin (r + 1) × Fin (b + 1) × Fin (r + 1)) ≃
              (Fin (b + 1) × Fin (r + 1) × Fin (b + 1) × Fin (r + 1)) :=
            { toFun := fun (b', r', x₁, x₂) => (x₁, x₂, b', r')
              invFun := fun (x₁, x₂, b', r') => (b', r', x₁, x₂)
              left_inv := fun _ => rfl
              right_inv := fun _ => rfl }
          have hsw := Fintype.sum_equiv eqv
            (fun (z : Fin (b + 1) × Fin (r + 1) × Fin (b + 1) × Fin (r + 1)) =>
              U (a, (b₁, r₁)) (c, (z.2.2.1, z.2.2.2)) *
                (H_BR (z.2.2.1, z.2.2.2) (z.1, z.2.1) * (ψ_B z.1 b₂ * ψ_R z.2.1 r₂)))
            (fun (w : Fin (b + 1) × Fin (r + 1) × Fin (b + 1) × Fin (r + 1)) =>
              U (a, (b₁, r₁)) (c, (w.1, w.2.1)) *
                (H_BR (w.1, w.2.1) (w.2.2.1, w.2.2.2) * (ψ_B w.2.2.1 b₂ * ψ_R w.2.2.2 r₂)))
            (fun _ => rfl)
          simp only [Fintype.sum_prod_type] at hsw
          rw [hsw]
          refine Finset.sum_congr rfl fun x₁ _ => Finset.sum_congr rfl fun x₂ _ => ?_
          simp_rw [← Finset.mul_sum]
      rw [hpart1, add_assoc]
      congr 1
      rw [← Finset.sum_add_distrib]
      refine Finset.sum_congr rfl fun x₁ _ => ?_
      rw [← Finset.sum_add_distrib]
      refine Finset.sum_congr rfl fun x₂ _ => ?_
      rw [← mul_add]
      congr 1
      simp only [H_E0, Matrix.mulVec, dotProduct, Matrix.add_apply,
        Matrix.kroneckerMap_apply, Matrix.one_apply, Fintype.sum_prod_type, χ]
      symm
      have houter : ∑ b' : Fin (b + 1), ∑ r' : Fin (r + 1), ∑ y₁ : Fin (b + 1), ∑ y₂ : Fin (r + 1),
          (H_BR (x₁, x₂) (b', r') * (if (b₂, r₂) = (y₁, y₂) then 1 else 0) +
            (if (x₁, x₂) = (b', r') then 1 else 0) * H_BR' (b₂, r₂) (y₁, y₂)) *
            (ψ_B b' y₁ * ψ_R r' y₂) =
          (∑ b' : Fin (b + 1), ∑ r' : Fin (r + 1), ∑ y₁ : Fin (b + 1), ∑ y₂ : Fin (r + 1),
            (H_BR (x₁, x₂) (b', r') * (if (b₂, r₂) = (y₁, y₂) then 1 else 0)) * (ψ_B b' y₁ * ψ_R r' y₂)) +
          (∑ b' : Fin (b + 1), ∑ r' : Fin (r + 1), ∑ y₁ : Fin (b + 1), ∑ y₂ : Fin (r + 1),
            ((if (x₁, x₂) = (b', r') then 1 else 0) * H_BR' (b₂, r₂) (y₁, y₂)) * (ψ_B b' y₁ * ψ_R r' y₂)) := by
        simp only [← Finset.sum_add_distrib]
        refine Finset.sum_congr rfl fun b' _ => Finset.sum_congr rfl fun r' _ =>
          Finset.sum_congr rfl fun y₁ _ => Finset.sum_congr rfl fun y₂ _ => add_mul _ _ _
      change ∑ b' : Fin (b + 1), ∑ r' : Fin (r + 1), ∑ y₁ : Fin (b + 1), ∑ y₂ : Fin (r + 1),
          (H_BR (x₁, x₂) (b', r') * (if (b₂, r₂) = (y₁, y₂) then 1 else 0) +
            (if (x₁, x₂) = (b', r') then 1 else 0) * H_BR' (b₂, r₂) (y₁, y₂)) *
            (ψ_B b' y₁ * ψ_R r' y₂) = _
      rw [houter]
      congr 1
      · refine Finset.sum_congr rfl fun b' _ => Finset.sum_congr rfl fun r' _ => ?_
        rw [Finset.sum_eq_single b₂]
        · rw [Finset.sum_eq_single r₂]
          · simp
          · intro y₂ _ hy₂; simp [Ne.symm hy₂]
          · intro h; exact absurd (Finset.mem_univ _) h
        · intro y₁ _ hy₁; refine Finset.sum_eq_zero fun y₂ _ => by simp [Ne.symm hy₁]
        · intro h; exact absurd (Finset.mem_univ _) h
      · rw [Finset.sum_eq_single x₁]
        · rw [Finset.sum_eq_single x₂]
          · simp
          · intro r' _ hr'; refine Finset.sum_eq_zero fun y₁ _ => Finset.sum_eq_zero fun y₂ _ => by
              simp [Ne.symm hr']
          · intro h; exact absurd (Finset.mem_univ _) h
        · intro b' _ hb'; refine Finset.sum_eq_zero fun r' _ => Finset.sum_eq_zero fun y₁ _ =>
            Finset.sum_eq_zero fun y₂ _ => by simp [Ne.symm hb']
        · intro h; exact absurd (Finset.mem_univ _) h
  have hVt_Gerr : Vtildeᴴ * Gerr = 0 := by
    rw [hVt_eq_lift, hlift_mul]
    have hinner0 : ∑ e₀ : (Fin (b + 1) × Fin (r + 1)) × (Fin (b + 1) × Fin (r + 1)),
        star (χ e₀) * (H_E0 *ᵥ χ) e₀ = 0 := by
      simp only [Fintype.sum_prod_type, hHE0_χ, χ, star_mul']
      calc ∑ b₁ : Fin (b + 1), ∑ r₁ : Fin (r + 1), ∑ b₂ : Fin (b + 1), ∑ r₂ : Fin (r + 1),
            star (ψ_B b₁ b₂) * star (ψ_R r₁ r₂) * (ψ_B b₁ b₂ * ηvec r₁ r₂)
          = (∑ b₁ : Fin (b + 1), ∑ b₂ : Fin (b + 1), star (ψ_B b₁ b₂) * ψ_B b₁ b₂) *
            (∑ r₁ : Fin (r + 1), ∑ r₂ : Fin (r + 1), star (ψ_R r₁ r₂) * ηvec r₁ r₂) := by
            rw [Finset.sum_mul]
            refine Finset.sum_congr rfl fun b₁ _ => ?_
            rw [Finset.sum_comm]
            conv_rhs => rw [Finset.sum_mul]
            refine Finset.sum_congr rfl fun b₂ _ => ?_
            rw [Finset.mul_sum]
            refine Finset.sum_congr rfl fun r₁ _ => ?_
            rw [Finset.mul_sum]
            refine Finset.sum_congr rfl fun r₂ _ => by ring
        _ = 0 := by rw [hηvec_orth, mul_zero]
    rw [hinner0, zero_smul]
  have hFirstMom : Vtildeᴴ * (H ⊗ₖ (1 : Op (PurEnv b r m)) + (1 : Op (Fin (s + 1))) ⊗ₖ H_E') * Vtilde = H := by
    rw [Matrix.mul_assoc, hEnergy_eq, Matrix.mul_add, ← Matrix.mul_assoc, hVt_iso, Matrix.one_mul,
      hVt_Gerr, add_zero]
  have hGerr_frob : frobSq Gerr = (s + 1 : ℝ) * (cost / 4) := by
    rw [frobSq_eq_trace_conjTranspose_mul]
    change ((liftVec (H_E0 *ᵥ χ))ᴴ * liftVec (H_E0 *ᵥ χ)).trace.re = _
    rw [hlift_mul, Matrix.trace_smul, Matrix.trace_one]
    have hnorm_chi : (∑ e₀ : (Fin (b + 1) × Fin (r + 1)) × (Fin (b + 1) × Fin (r + 1)),
        star ((H_E0 *ᵥ χ) e₀) * (H_E0 *ᵥ χ) e₀) = ((cost / 4 : ℝ) : ℂ) := by
      simp only [Fintype.sum_prod_type, hHE0_χ, star_mul']
      calc ∑ b₁ : Fin (b + 1), ∑ r₁ : Fin (r + 1), ∑ b₂ : Fin (b + 1), ∑ r₂ : Fin (r + 1),
            star (ψ_B b₁ b₂) * star (ηvec r₁ r₂) * (ψ_B b₁ b₂ * ηvec r₁ r₂)
          = (∑ b₁ : Fin (b + 1), ∑ b₂ : Fin (b + 1), star (ψ_B b₁ b₂) * ψ_B b₁ b₂) *
            (∑ r₁ : Fin (r + 1), ∑ r₂ : Fin (r + 1), star (ηvec r₁ r₂) * ηvec r₁ r₂) := by
            rw [Finset.sum_mul]
            refine Finset.sum_congr rfl fun b₁ _ => ?_
            rw [Finset.sum_comm]
            conv_rhs => rw [Finset.sum_mul]
            refine Finset.sum_congr rfl fun b₂ _ => ?_
            rw [Finset.mul_sum]
            refine Finset.sum_congr rfl fun r₁ _ => ?_
            rw [Finset.mul_sum]
            refine Finset.sum_congr rfl fun r₂ _ => by ring
        _ = ∑ r₁ : Fin (r + 1), ∑ r₂ : Fin (r + 1), (Complex.normSq (ηvec r₁ r₂) : ℂ) := by
            rw [hψB_norm, one_mul]
            refine Finset.sum_congr rfl fun r₁ _ => Finset.sum_congr rfl fun r₂ _ => ?_
            rw [Complex.star_def, Complex.conj_mul']; norm_cast; exact Complex.sq_norm _
        _ = ((cost / 4 : ℝ) : ℂ) := by
            simp_rw [← Complex.ofReal_sum]
            rw [hηvec_norm]
    rw [hnorm_chi]
    simp only [Fintype.card_fin, Nat.cast_add, Nat.cast_one, smul_eq_mul]
    rw [← Complex.ofReal_one, ← Complex.ofReal_natCast, ← Complex.ofReal_add, ← Complex.ofReal_mul,
      Complex.ofReal_re]
    ring
  have hHE_Vtilde_bound : frobNorm (((1 : Op (Fin (s + 1))) ⊗ₖ H_E') * Vtilde) ≤
      (1 + Real.sqrt (s + 1)) * frobNorm H + (Real.sqrt (s + 1) / 2) * Real.sqrt cost := by
    have hsolve : ((1 : Op (Fin (s + 1))) ⊗ₖ H_E') * Vtilde =
        Vtilde * H - (H ⊗ₖ (1 : Op (PurEnv b r m))) * Vtilde + Gerr := by
      have h : (H ⊗ₖ (1 : Op (PurEnv b r m))) * Vtilde + ((1 : Op (Fin (s + 1))) ⊗ₖ H_E') * Vtilde =
          Vtilde * H + Gerr := by
        rw [← Matrix.add_mul]
        exact hEnergy_eq
      calc ((1 : Op (Fin (s + 1))) ⊗ₖ H_E') * Vtilde
          = (H ⊗ₖ (1 : Op (PurEnv b r m))) * Vtilde + ((1 : Op (Fin (s + 1))) ⊗ₖ H_E') * Vtilde -
              (H ⊗ₖ (1 : Op (PurEnv b r m))) * Vtilde := by abel
        _ = Vtilde * H + Gerr - (H ⊗ₖ (1 : Op (PurEnv b r m))) * Vtilde := by rw [h]
        _ = Vtilde * H - (H ⊗ₖ (1 : Op (PurEnv b r m))) * Vtilde + Gerr := by abel
    rw [hsolve]
    have h1 : frobNorm (Vtilde * H) = frobNorm H := by
      rw [frobNorm, frobSq_mul_isometry_left hVt_iso, ← frobNorm]
    have h2 : frobNorm ((H ⊗ₖ (1 : Op (PurEnv b r m))) * Vtilde) ≤ Real.sqrt (s + 1) * frobNorm H := by
      have hsq : frobSq ((H ⊗ₖ (1 : Op (PurEnv b r m))) * Vtilde) ≤ frobSq H * (s + 1 : ℝ) := by
        have hVt_sq : frobSq Vtilde = (s + 1 : ℝ) := by
          rw [frobSq_eq_trace_conjTranspose_mul, hVt_iso, Matrix.trace_one]
          simp
        let Vmat : Matrix (Fin (s + 1)) (PurEnv b r m × Fin (s + 1)) ℂ :=
          Matrix.of fun a (e, c) => Vtilde (a, e) c
        have hEq : frobSq ((H ⊗ₖ (1 : Op (PurEnv b r m))) * Vtilde) = frobSq (H * Vmat) := by
          unfold frobSq
          rw [Fintype.sum_prod_type]
          refine Finset.sum_congr rfl fun a _ => ?_
          rw [Fintype.sum_prod_type]
          refine Finset.sum_congr rfl fun e _ => Finset.sum_congr rfl fun c _ => ?_
          congr 1
          simp only [Matrix.mul_apply, Matrix.kroneckerMap_apply, Matrix.one_apply, Vmat, Matrix.of_apply]
          rw [Fintype.sum_prod_type]
          refine Finset.sum_congr rfl fun a' _ => ?_
          rw [Finset.sum_eq_single e]
          · simp
          · intro e' _ he'; simp [Ne.symm he']
          · intro h; exact absurd (Finset.mem_univ _) h
        have hVmat_sq : frobSq Vmat = frobSq Vtilde := by
          unfold frobSq
          rw [Fintype.sum_prod_type]
          refine Finset.sum_congr rfl fun a _ => ?_
          rw [Fintype.sum_prod_type]
          rfl
        rw [hEq]
        calc frobSq (H * Vmat) ≤ frobSq H * frobSq Vmat := frobSq_mul_le H Vmat
          _ = frobSq H * (s + 1 : ℝ) := by rw [hVmat_sq, hVt_sq]
      calc frobNorm ((H ⊗ₖ (1 : Op (PurEnv b r m))) * Vtilde)
          = Real.sqrt (frobSq ((H ⊗ₖ (1 : Op (PurEnv b r m))) * Vtilde)) := rfl
        _ ≤ Real.sqrt (frobSq H * (s + 1 : ℝ)) := Real.sqrt_le_sqrt hsq
        _ = Real.sqrt (s + 1) * frobNorm H := by
            rw [Real.sqrt_mul (frobSq_nonneg H), mul_comm]; rfl
    have h3 : frobNorm Gerr = (Real.sqrt (s + 1) / 2) * Real.sqrt cost := by
      rw [frobNorm, hGerr_frob, Real.sqrt_mul (by positivity), Real.sqrt_div hcost_nn,
        show Real.sqrt 4 = 2 by norm_num]
      ring
    calc frobNorm (Vtilde * H - (H ⊗ₖ (1 : Op (PurEnv b r m))) * Vtilde + Gerr)
        ≤ frobNorm (Vtilde * H - (H ⊗ₖ (1 : Op (PurEnv b r m))) * Vtilde) + frobNorm Gerr := frobNorm_add_le _ _
      _ ≤ frobNorm (Vtilde * H) + frobNorm ((H ⊗ₖ (1 : Op (PurEnv b r m))) * Vtilde) + frobNorm Gerr :=
          add_le_add (frobNorm_sub_le _ _) le_rfl
      _ ≤ frobNorm H + Real.sqrt (s + 1) * frobNorm H + (Real.sqrt (s + 1) / 2) * Real.sqrt cost := by
          rw [h1, h3]; linarith
      _ = (1 + Real.sqrt (s + 1)) * frobNorm H + (Real.sqrt (s + 1) / 2) * Real.sqrt cost := by ring
  refine ⟨PurEnv b r m, inferInstance, inferInstance, H_E', Vtilde, ?_, hHE'_herm, hVt_iso, ?_,
    hFirstMom, hcost_nn, hHE_Vtilde_bound⟩
  · rw [Fintype.card_sum]; exact Nat.le_add_left _ _
  · rwa [hVt_chan]

set_option maxHeartbeats 800000 in
/-- Complete lower bound: if `¬ HasFirstMomentMatch H K`, then the coherence cost
satisfies a quadratic lower bound `c ≤ ε^2 * cost` for all sufficiently small `ε > 0`. -/
private theorem quadraticCoherenceLowerBound_of_not_firstMomentMatch {s k : ℕ} {β : ℝ}
    (H : Op (Fin (s + 1))) (K : Fin (k + 1) → Op (Fin (s + 1)))
    (hTP : IsTracePreserving K) (hno : ¬ HasFirstMomentMatch H K) :
    QuadraticCoherenceLowerBound β H (krausChannel K) := by
  obtain ⟨m, K', γ, hγ_pos, hK'_orth, hK'_chan, hK'_TP, hK'_no⟩ :=
    exists_minimal_kraus H K hTP hno
  obtain ⟨d₀, hd₀_pos, hd₀_gap⟩ := exists_pos_firstMoment_gap H K' hK'_no
  -- Build Stinespring V, block rows L, and explicit right inverse Lplus
  let V : Matrix (Fin (s + 1) × Fin (m + 1)) (Fin (s + 1)) ℂ :=
    Matrix.of fun (a, p) c => K' p a c
  let L : Matrix (Fin (m + 1)) (Fin (s + 1) × Fin (s + 1)) ℂ :=
    Matrix.of fun p (a, c) => K' p a c
  let Lplus : Matrix (Fin (s + 1) × Fin (s + 1)) (Fin (m + 1)) ℂ :=
    Matrix.of fun (a, c) p => ((γ p : ℝ) : ℂ)⁻¹ * star (K' p a c)
  have hLLplus : L * Lplus = 1 := by
    ext q p
    simp only [L, Lplus, Matrix.mul_apply, Matrix.of_apply, Matrix.one_apply, Fintype.sum_prod_type]
    have htr : ((K' p)ᴴ * K' q).trace = ∑ a : Fin (s + 1), ∑ c : Fin (s + 1), star (K' p a c) * K' q a c := by
      simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, Matrix.conjTranspose_apply]
      rw [Finset.sum_comm]
    have hcalc : ∑ a : Fin (s + 1), ∑ c : Fin (s + 1), K' q a c * (((γ p : ℝ) : ℂ)⁻¹ * star (K' p a c)) =
        ((γ p : ℝ) : ℂ)⁻¹ * ((K' p)ᴴ * K' q).trace := by
      rw [htr, Finset.mul_sum]
      refine Finset.sum_congr rfl fun a _ => ?_
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun c _ => by ring
    rw [hcalc, hK'_orth p q]
    by_cases h : q = p
    · subst h
      have hne : ((γ q : ℝ) : ℂ) ≠ 0 := by exact_mod_cast (hγ_pos q).ne'
      simp [hne]
    · have h' : p ≠ q := Ne.symm h
      simp [h, h']
  have hV_iso : Vᴴ * V = 1 := by
    ext c₁ c₂
    have h := congrArg (fun M => M c₁ c₂) hK'_TP
    simp only [V, Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.of_apply,
      Fintype.sum_prod_type]
    rw [Finset.sum_comm]
    simpa [Matrix.sum_apply, Matrix.mul_apply, Matrix.conjTranspose_apply] using h
  have hV_chan : ∀ ρ : Op (Fin (s + 1)), krausChannel K' ρ = partialTraceRight (V * ρ * Vᴴ) := by
    intro ρ
    ext a₁ a₂
    simp only [krausChannel, partialTraceRight, V, Matrix.of_apply, Matrix.sum_apply,
      Matrix.mul_apply, Matrix.conjTranspose_apply]
  -- Define constants depending ONLY on s, m, H, K', γ
  let S_sqrt : ℝ := Real.sqrt (s + 1 : ℝ)
  let C_L : ℝ := frobNorm Lplus
  let C_V : ℝ := frobNorm V
  let C_F_err : ℝ := (C_V * C_L + 1) * Real.sqrt (2 * (s + 1 : ℝ))
  let C_E_coef : ℝ := (1 + C_V * C_L) * C_F_err
  let C_A : ℝ := 2 * Real.sqrt (2 * (s + 1 : ℝ)) * S_sqrt * frobNorm H +
      C_E_coef * (1 + S_sqrt) * frobNorm H
  let C_B : ℝ := C_E_coef * (S_sqrt / 2) + 1
  have hCA_nn : 0 ≤ C_A := by
    have h1 : 0 ≤ C_L := frobNorm_nonneg _
    have h2 : 0 ≤ C_V := frobNorm_nonneg _
    have h3 : 0 ≤ S_sqrt := Real.sqrt_nonneg _
    have h4 : 0 ≤ C_F_err := by positivity
    have h5 : 0 ≤ C_E_coef := by positivity
    have h6 : 0 ≤ frobNorm H := frobNorm_nonneg _
    positivity
  have hCB_pos : 0 < C_B := by
    have h1 : 0 ≤ C_L := frobNorm_nonneg _
    have h2 : 0 ≤ C_V := frobNorm_nonneg _
    have h3 : 0 ≤ S_sqrt := Real.sqrt_nonneg _
    have h4 : 0 ≤ C_F_err := by positivity
    have h5 : 0 ≤ C_E_coef := by positivity
    positivity
  let δ : ℝ := d₀ / (2 * (C_A + 1))
  let c : ℝ := (d₀ / (2 * C_B)) ^ 2
  have hδ_pos : 0 < δ := div_pos hd₀_pos (by linarith)
  have hc_pos : 0 < c := sq_pos_of_pos (div_pos hd₀_pos (by linarith))
  refine ⟨c, δ, hc_pos, hδ_pos, fun ε hε_pos hε_lt cost hAch => ?_⟩
  -- Apply QFI purification to hAch
  obtain ⟨E, _, _, H_E', Vtilde, hcard_mE, hHE'_herm, hVt_iso, hErr, hFirstMom, hcost_nn,
      hHE_Vt_bound⟩ := exists_qfi_purification (m := m) hAch
  -- Construct maximally entangled state Φ_S on Fin (s + 1) × Fin (s + 1)
  let N : ℝ := (s + 1 : ℝ)
  have hN_pos : 0 < N := by positivity
  let Φvec : (Fin (s + 1) × Fin (s + 1)) → ℂ := fun (c, a) =>
    if c = a then ((Real.sqrt N : ℝ) : ℂ)⁻¹ else 0
  let ρΦ : Op (Fin (s + 1) × Fin (s + 1)) := Matrix.of fun x y => Φvec x * star (Φvec y)
  have hρΦ_dens : IsDensity ρΦ := by
    refine isDensity_pure_state Φvec ?_
    simp only [Fintype.sum_prod_type, Φvec]
    have h1 : ∀ a : Fin (s + 1),
        ∑ b : Fin (s + 1), Complex.normSq (if a = b then ((Real.sqrt N : ℝ) : ℂ)⁻¹ else 0) = N⁻¹ := by
      intro a
      rw [Finset.sum_eq_single a]
      · simp only [↓reduceIte, map_inv₀, Complex.normSq_ofReal]
        rw [← sq, Real.sq_sqrt hN_pos.le]
      · intro b _ hb; simp [Ne.symm hb]
      · intro h; exact absurd (Finset.mem_univ _) h
    simp_rw [h1, Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
    have hN : ((s + 1 : ℕ) : ℝ) = N := by simp [N]
    rw [hN]
    exact mul_inv_cancel₀ hN_pos.ne'
  -- Evaluate ChannelErrorAtMost at r = s and ρ = ρΦ
  have hPD_raw := hErr s ρΦ hρΦ_dens
  rw [← hK'_chan] at hPD_raw
  -- Express withReference outputs as A * Aᴴ and B * Bᴴ
  let A : Matrix (Fin (s + 1) × Fin (s + 1)) (Fin (m + 1)) ℂ :=
    Matrix.of fun (c, a) p => ((Real.sqrt N : ℝ) : ℂ)⁻¹ * V (a, p) c
  let B : Matrix (Fin (s + 1) × Fin (s + 1)) E ℂ :=
    Matrix.of fun (c, a) e => ((Real.sqrt N : ℝ) : ℂ)⁻¹ * Vtilde (a, e) c
  have hAA : A * Aᴴ = withReference (krausChannel K') ρΦ := by
    ext ⟨c₁, a₁⟩ ⟨c₂, a₂⟩
    simp only [withReference, Matrix.of_apply]
    rw [hV_chan]
    simp only [A, ρΦ, Φvec, partialTraceRight, Matrix.mul_apply, Matrix.conjTranspose_apply,
      Matrix.of_apply, star_mul', star_inv₀, Complex.star_def, Complex.conj_ofReal]
    have hRblock : ∀ p : Fin (m + 1),
        (∑ q : Fin (s + 1),
          (∑ r : Fin (s + 1), V (a₁, p) r *
            ((if c₁ = r then ((Real.sqrt N : ℝ) : ℂ)⁻¹ else 0) *
              star (if c₂ = q then ((Real.sqrt N : ℝ) : ℂ)⁻¹ else 0))) *
          star (V (a₂, p) q)) =
        (((Real.sqrt N : ℝ) : ℂ)⁻¹ * V (a₁, p) c₁) *
          (((Real.sqrt N : ℝ) : ℂ)⁻¹ * (starRingEnd ℂ) (V (a₂, p) c₂)) := by
      intro p
      rw [Finset.sum_eq_single c₂]
      · rw [Finset.sum_eq_single c₁]
        · simp only [↓reduceIte, Complex.star_def, star_inv₀, Complex.conj_ofReal]; ring
        · intro r _ hr; simp [Ne.symm hr]
        · intro h; exact absurd (Finset.mem_univ _) h
      · intro q _ hq
        have h0 : (if c₂ = q then ((Real.sqrt N : ℝ) : ℂ)⁻¹ else 0) = 0 := by simp [Ne.symm hq]
        simp [h0]
      · intro h; exact absurd (Finset.mem_univ _) h
    exact (Finset.sum_congr rfl fun p _ => (hRblock p).symm)
  have hBB : B * Bᴴ = withReference (fun ρ => partialTraceRight (Vtilde * ρ * Vtildeᴴ)) ρΦ := by
    ext ⟨c₁, a₁⟩ ⟨c₂, a₂⟩
    simp only [B, ρΦ, Φvec, withReference, partialTraceRight, Matrix.mul_apply,
      Matrix.conjTranspose_apply, Matrix.of_apply, star_mul', star_inv₀, Complex.star_def,
      Complex.conj_ofReal]
    have hRblock : ∀ e : E,
        (∑ q : Fin (s + 1),
          (∑ r : Fin (s + 1), Vtilde (a₁, e) r *
            ((if c₁ = r then ((Real.sqrt N : ℝ) : ℂ)⁻¹ else 0) *
              star (if c₂ = q then ((Real.sqrt N : ℝ) : ℂ)⁻¹ else 0))) *
          star (Vtilde (a₂, e) q)) =
        (((Real.sqrt N : ℝ) : ℂ)⁻¹ * Vtilde (a₁, e) c₁) *
          (((Real.sqrt N : ℝ) : ℂ)⁻¹ * (starRingEnd ℂ) (Vtilde (a₂, e) c₂)) := by
      intro e
      rw [Finset.sum_eq_single c₂]
      · rw [Finset.sum_eq_single c₁]
        · simp only [↓reduceIte, Complex.star_def, star_inv₀, Complex.conj_ofReal]; ring
        · intro r _ hr; simp [Ne.symm hr]
        · intro h; exact absurd (Finset.mem_univ _) h
      · intro q _ hq
        have h0 : (if c₂ = q then ((Real.sqrt N : ℝ) : ℂ)⁻¹ else 0) = 0 := by simp [Ne.symm hq]
        simp [h0]
      · intro h; exact absurd (Finset.mem_univ _) h
    exact (Finset.sum_congr rfl fun e _ => (hRblock e).symm)
  have htrA : (A * Aᴴ).trace = 1 := by
    rw [hAA, show krausChannel K' = fun ρ => partialTraceRight (V * ρ * Vᴴ) from funext hV_chan]
    exact stinespring_withReference_trace V hV_iso ρΦ hρΦ_dens.2
  have htrB : (B * Bᴴ).trace = 1 := by
    rw [hBB]
    exact stinespring_withReference_trace Vtilde hVt_iso ρΦ hρΦ_dens.2
  rw [← hAA, ← hBB] at hPD_raw
  obtain ⟨W, hW_iso, hW_frob⟩ :=
    uhlmann_of_purifiedDistanceAtMost hcard_mE A B htrA htrB hε_pos.le hPD_raw
  -- Define W_iso = Wᵀ : E × Fin (m + 1) so W_isoᴴ * W_iso = 1 and ((1 ⊗ W_iso) * V) matches A * W!
  let Wiso : Matrix E (Fin (m + 1)) ℂ := Wᵀ
  have hWiso_iso : Wisoᴴ * Wiso = 1 := by
    ext p q
    have h := congrArg (fun M => M q p) hW_iso
    simpa [Wiso, Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.transpose_apply,
      Matrix.one_apply, mul_comm, eq_comm] using h
  -- Relate frobSq (Vtilde - (1 ⊗ Wiso) * V) = N * frobSq (B - A * W) ≤ 2 * N * ε^2
  let WV : Matrix (Fin (s + 1) × E) (Fin (s + 1)) ℂ := ((1 : Op (Fin (s + 1))) ⊗ₖ Wiso) * V
  have hWV_entry : ∀ a e c, WV (a, e) c = ∑ p : Fin (m + 1), Wiso e p * V (a, p) c := by
    intro a e c
    simp only [WV, Matrix.mul_apply, Matrix.kroneckerMap_apply, Matrix.one_apply, Fintype.sum_prod_type]
    rw [Finset.sum_eq_single a]
    · simp [mul_comm]
    · intro a' _ ha'; refine Finset.sum_eq_zero fun p _ => by simp [Ne.symm ha']
    · intro h; exact absurd (Finset.mem_univ _) h
  have hDiff_sq : frobSq (Vtilde - WV) ≤ 2 * N * ε ^ 2 := by
    have hscale : frobSq (B - A * W) = N⁻¹ * frobSq (Vtilde - WV) := by
      simp only [frobSq, Matrix.sub_apply, B, A, Matrix.mul_apply, Matrix.of_apply,
        Fintype.sum_prod_type]
      have hterm : ∀ c a e,
          Complex.normSq (((Real.sqrt N : ℝ) : ℂ)⁻¹ * Vtilde (a, e) c -
            ∑ p : Fin (m + 1), ((Real.sqrt N : ℝ) : ℂ)⁻¹ * V (a, p) c * W p e) =
          N⁻¹ * Complex.normSq (Vtilde (a, e) c - WV (a, e) c) := by
        intro c a e
        have h1 : ((Real.sqrt N : ℝ) : ℂ)⁻¹ * Vtilde (a, e) c -
            ∑ p : Fin (m + 1), ((Real.sqrt N : ℝ) : ℂ)⁻¹ * V (a, p) c * W p e =
            ((Real.sqrt N : ℝ) : ℂ)⁻¹ * (Vtilde (a, e) c - WV (a, e) c) := by
          rw [hWV_entry, mul_sub, Finset.mul_sum]
          congr 1
          refine Finset.sum_congr rfl fun p _ => by simp only [Wiso, Matrix.transpose_apply]; ring
        rw [h1, Complex.normSq_mul, map_inv₀, Complex.normSq_ofReal, ← sq, Real.sq_sqrt hN_pos.le]
      simp_rw [hterm, ← Finset.mul_sum]
      congr 1
      let eqv : (Fin (s + 1) × Fin (s + 1) × E) ≃ (Fin (s + 1) × E × Fin (s + 1)) :=
        { toFun := fun (c, a, e) => (a, e, c)
          invFun := fun (a, e, c) => (c, a, e)
          left_inv := fun _ => rfl
          right_inv := fun _ => rfl }
      simpa only [Fintype.sum_prod_type] using Fintype.sum_equiv eqv
        (fun (x : Fin (s + 1) × Fin (s + 1) × E) =>
          Complex.normSq (Vtilde (x.2.1, x.2.2) x.1 - WV (x.2.1, x.2.2) x.1))
        (fun (y : Fin (s + 1) × E × Fin (s + 1)) =>
          Complex.normSq (Vtilde (y.1, y.2.1) y.2.2 - WV (y.1, y.2.1) y.2.2))
        (fun _ => rfl)
    have hmul : N * frobSq (B - A * W) ≤ N * (2 * ε ^ 2) :=
      mul_le_mul_of_nonneg_left hW_frob hN_pos.le
    rw [hscale, ← mul_assoc, mul_inv_cancel₀ hN_pos.ne', one_mul] at hmul
    linarith
  have hDiff_norm : frobNorm (Vtilde - WV) ≤ Real.sqrt (2 * N) * ε := by
    calc frobNorm (Vtilde - WV) = Real.sqrt (frobSq (Vtilde - WV)) := rfl
      _ ≤ Real.sqrt (2 * N * ε ^ 2) := Real.sqrt_le_sqrt hDiff_sq
      _ = Real.sqrt (2 * N) * ε := by
          rw [Real.sqrt_mul (by positivity), Real.sqrt_sq hε_pos.le]
  -- Reshape Vtilde as F : E × (S × S), construct Y = F * Lplus, and Hermitian X = Yᴴ * H_E' * Y
  let F : Matrix E (Fin (s + 1) × Fin (s + 1)) ℂ := Matrix.of fun e (a, c) => Vtilde (a, e) c
  let Y : Matrix E (Fin (m + 1)) ℂ := F * Lplus
  let X : Op (Fin (m + 1)) := Yᴴ * H_E' * Y
  have hX_herm : X.IsHermitian := by
    change (Yᴴ * H_E' * Y)ᴴ = Yᴴ * H_E' * Y
    simp [Matrix.conjTranspose_mul, hHE'_herm.eq, Matrix.mul_assoc]
  -- Bound frobNorm (F - Wiso * L) = frobNorm (Vtilde - WV)
  have hF_WL_norm : frobNorm (F - Wiso * L) = frobNorm (Vtilde - WV) := by
    unfold frobNorm
    congr 1
    simp only [frobSq, Matrix.sub_apply, F, L, Matrix.mul_apply, Matrix.of_apply,
      Fintype.sum_prod_type]
    let eqv : (E × Fin (s + 1) × Fin (s + 1)) ≃ (Fin (s + 1) × E × Fin (s + 1)) :=
      { toFun := fun (e, a, c) => (a, e, c)
        invFun := fun (a, e, c) => (e, a, c)
        left_inv := fun _ => rfl
        right_inv := fun _ => rfl }
    simpa only [Fintype.sum_prod_type] using Fintype.sum_equiv eqv
      (fun (x : E × Fin (s + 1) × Fin (s + 1)) =>
        Complex.normSq (Vtilde (x.2.1, x.1) x.2.2 - ∑ p : Fin (m + 1), Wiso x.1 p * K' p x.2.1 x.2.2))
      (fun (y : Fin (s + 1) × E × Fin (s + 1)) =>
        Complex.normSq (Vtilde (y.1, y.2.1) y.2.2 - WV (y.1, y.2.1) y.2.2))
      (fun (e, a, c) => by rw [hWV_entry]; rfl)
  -- Bound frobNorm (Y - Wiso) ≤ C_L * frobNorm (Vtilde - WV)
  have hY_Wiso : frobNorm (Y - Wiso) ≤ C_L * frobNorm (Vtilde - WV) := by
    have heq : Y - Wiso = (F - Wiso * L) * Lplus := by
      rw [Matrix.sub_mul, Matrix.mul_assoc, hLLplus, Matrix.mul_one]
    rw [heq, mul_comm C_L, ← hF_WL_norm]
    exact frobNorm_mul_le (F - Wiso * L) Lplus
  -- Define YV = (1 ⊗ Y) * V : (S × E) × S and bound frobNorm (Vtilde - YV) ≤ C_F_err * ε
  let YV : Matrix (Fin (s + 1) × E) (Fin (s + 1)) ℂ := ((1 : Op (Fin (s + 1))) ⊗ₖ Y) * V
  have hYV_entry : ∀ a e c, YV (a, e) c = ∑ p : Fin (m + 1), Y e p * V (a, p) c := by
    intro a e c
    simp only [YV, Matrix.mul_apply, Matrix.kroneckerMap_apply, Matrix.one_apply, Fintype.sum_prod_type]
    rw [Finset.sum_eq_single a]
    · simp [mul_comm]
    · intro a' _ ha'; refine Finset.sum_eq_zero fun p _ => by simp [Ne.symm ha']
    · intro h; exact absurd (Finset.mem_univ _) h
  have hVt_YV_norm : frobNorm (Vtilde - YV) ≤ C_F_err * ε := by
    have hsplit : Vtilde - YV = (Vtilde - WV) - (YV - WV) := by abel
    have hYV_WV : frobNorm (YV - WV) ≤ frobNorm (Y - Wiso) * C_V := by
      -- YV - WV reshaped to E × (S × S) is (Y - Wiso) * L!
      have heq : frobSq (YV - WV) = frobSq ((Y - Wiso) * L) := by
        simp only [frobSq, Matrix.sub_apply, Matrix.mul_apply, L, Matrix.of_apply,
          Fintype.sum_prod_type]
        let eqv : (Fin (s + 1) × E × Fin (s + 1)) ≃ (E × Fin (s + 1) × Fin (s + 1)) :=
          { toFun := fun (a, e, c) => (e, a, c)
            invFun := fun (e, a, c) => (a, e, c)
            left_inv := fun _ => rfl
            right_inv := fun _ => rfl }
        simpa only [Fintype.sum_prod_type] using Fintype.sum_equiv eqv
          (fun (x : Fin (s + 1) × E × Fin (s + 1)) =>
            Complex.normSq (YV (x.1, x.2.1) x.2.2 - WV (x.1, x.2.1) x.2.2))
          (fun (y : E × Fin (s + 1) × Fin (s + 1)) =>
            Complex.normSq (∑ p : Fin (m + 1), (Y y.1 p - Wiso y.1 p) * K' p y.2.1 y.2.2))
          (fun (a, e, c) => by
            simp only [eqv, Equiv.coe_fn_mk]
            rw [hYV_entry, hWV_entry, ← Finset.sum_sub_distrib]
            congr 1; refine Finset.sum_congr rfl fun p _ => by simp only [V, Matrix.of_apply]; ring)
      have hL_frob : frobNorm L = C_V := by
        unfold frobNorm C_V
        congr 1
        simp only [frobSq, L, V, Matrix.of_apply, Fintype.sum_prod_type]
        let eqv : (Fin (m + 1) × Fin (s + 1) × Fin (s + 1)) ≃ (Fin (s + 1) × Fin (m + 1) × Fin (s + 1)) :=
          { toFun := fun (p, a, c) => (a, p, c)
            invFun := fun (a, p, c) => (p, a, c)
            left_inv := fun _ => rfl
            right_inv := fun _ => rfl }
        simpa only [Fintype.sum_prod_type] using Fintype.sum_equiv eqv
          (fun (x : Fin (m + 1) × Fin (s + 1) × Fin (s + 1)) => Complex.normSq (K' x.1 x.2.1 x.2.2))
          (fun (y : Fin (s + 1) × Fin (m + 1) × Fin (s + 1)) => Complex.normSq (K' y.2.1 y.1 y.2.2))
          (fun _ => rfl)
      rw [frobNorm, heq, ← frobNorm, ← hL_frob]
      exact frobNorm_mul_le (Y - Wiso) L
    calc frobNorm (Vtilde - YV)
        = frobNorm ((Vtilde - WV) - (YV - WV)) := by rw [hsplit]
      _ ≤ frobNorm (Vtilde - WV) + frobNorm (YV - WV) := frobNorm_sub_le _ _
      _ ≤ frobNorm (Vtilde - WV) + (C_L * frobNorm (Vtilde - WV)) * C_V := by
          linarith [mul_le_mul_of_nonneg_right hY_Wiso (frobNorm_nonneg V)]
      _ = (C_V * C_L + 1) * frobNorm (Vtilde - WV) := by ring
      _ ≤ (C_V * C_L + 1) * (Real.sqrt (2 * N) * ε) :=
          mul_le_mul_of_nonneg_left hDiff_norm
            (add_nonneg (mul_nonneg (frobNorm_nonneg V) (frobNorm_nonneg Lplus)) zero_le_one)
      _ = C_F_err * ε := by simp only [C_F_err, N]; ring
  -- Now decompose (H - ∑ K'ᴴ H K') - ∑ X p q • (K' p)ᴴ * K' q into Term1 + Term2!
  have hSumKHK : ∑ p : Fin (m + 1), (K' p)ᴴ * H * K' p = WVᴴ * (H ⊗ₖ (1 : Op E)) * WV := by
    have hVHV : ∑ p : Fin (m + 1), (K' p)ᴴ * H * K' p = Vᴴ * (H ⊗ₖ (1 : Op (Fin (m + 1)))) * V := by
      ext c₁ c₂
      simp only [Matrix.sum_apply, Matrix.mul_apply, Matrix.conjTranspose_apply,
        Matrix.kroneckerMap_apply, Matrix.one_apply, Fintype.sum_prod_type, V, Matrix.of_apply]
      symm
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun p _ => Finset.sum_congr rfl fun a₂ _ => ?_
      have hinner : ∑ a₁ : Fin (s + 1), ∑ p' : Fin (m + 1),
          star (K' p' a₁ c₁) * (H a₁ a₂ * if p' = p then 1 else 0) =
          ∑ a₁ : Fin (s + 1), star (K' p a₁ c₁) * H a₁ a₂ := by
        refine Finset.sum_congr rfl fun a₁ _ => ?_
        rw [Finset.sum_eq_single p]
        · simp
        · intro p' _ hp'; simp [hp']
        · intro h; exact absurd (Finset.mem_univ _) h
      rw [hinner]
    rw [hVHV]
    have hkron : ((1 : Op (Fin (s + 1))) ⊗ₖ Wiso)ᴴ * (H ⊗ₖ (1 : Op E)) * ((1 : Op (Fin (s + 1))) ⊗ₖ Wiso) =
        H ⊗ₖ (1 : Op (Fin (m + 1))) := by
      rw [Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one, ← Matrix.mul_kronecker_mul,
        ← Matrix.mul_kronecker_mul, Matrix.one_mul, Matrix.mul_one, Matrix.mul_one, hWiso_iso]
    calc Vᴴ * (H ⊗ₖ (1 : Op (Fin (m + 1)))) * V
        = Vᴴ * (((1 : Op (Fin (s + 1))) ⊗ₖ Wiso)ᴴ * (H ⊗ₖ (1 : Op E)) * ((1 : Op (Fin (s + 1))) ⊗ₖ Wiso)) * V := by
          rw [hkron]
      _ = WVᴴ * (H ⊗ₖ (1 : Op E)) * WV := by
          simp only [WV, Matrix.conjTranspose_mul, Matrix.mul_assoc]
  have hSumXKK : ∑ p : Fin (m + 1), ∑ q : Fin (m + 1), X p q • ((K' p)ᴴ * K' q) =
      YVᴴ * (((1 : Op (Fin (s + 1))) ⊗ₖ H_E') * YV) := by
    have hkron : ((1 : Op (Fin (s + 1))) ⊗ₖ Y)ᴴ * ((1 : Op (Fin (s + 1))) ⊗ₖ H_E') * ((1 : Op (Fin (s + 1))) ⊗ₖ Y) =
        (1 : Op (Fin (s + 1))) ⊗ₖ X := by
      rw [Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one, ← Matrix.mul_kronecker_mul,
        ← Matrix.mul_kronecker_mul, Matrix.one_mul, Matrix.one_mul]
    have hVYV : YVᴴ * (((1 : Op (Fin (s + 1))) ⊗ₖ H_E') * YV) = Vᴴ * ((1 : Op (Fin (s + 1))) ⊗ₖ X) * V := by
      calc YVᴴ * (((1 : Op (Fin (s + 1))) ⊗ₖ H_E') * YV)
          = Vᴴ * (((1 : Op (Fin (s + 1))) ⊗ₖ Y)ᴴ * ((1 : Op (Fin (s + 1))) ⊗ₖ H_E') *
              ((1 : Op (Fin (s + 1))) ⊗ₖ Y)) * V := by
            simp only [YV, Matrix.conjTranspose_mul, Matrix.mul_assoc]
        _ = Vᴴ * ((1 : Op (Fin (s + 1))) ⊗ₖ X) * V := by rw [hkron]
    rw [hVYV]
    ext c₁ c₂
    simp only [Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul, Matrix.mul_apply,
      Matrix.conjTranspose_apply, Matrix.kroneckerMap_apply, Matrix.one_apply,
      Fintype.sum_prod_type, V, Matrix.of_apply]
    symm
    calc ∑ a₂ : Fin (s + 1), ∑ q : Fin (m + 1),
          (∑ a₁ : Fin (s + 1), ∑ p : Fin (m + 1),
            star (K' p a₁ c₁) * ((if a₁ = a₂ then 1 else 0) * X p q)) * K' q a₂ c₂
        = ∑ a₂ : Fin (s + 1), ∑ q : Fin (m + 1), ∑ p : Fin (m + 1),
            X p q * (star (K' p a₂ c₁) * K' q a₂ c₂) := by
          refine Finset.sum_congr rfl fun a₂ _ => Finset.sum_congr rfl fun q _ => ?_
          rw [Finset.sum_eq_single a₂]
          · simp only [↓reduceIte, one_mul, Finset.sum_mul]
            refine Finset.sum_congr rfl fun p _ => by ring
          · intro a₁ _ ha₁; refine Finset.sum_eq_zero fun p _ => by simp [ha₁]
          · intro h; exact absurd (Finset.mem_univ _) h
      _ = ∑ p : Fin (m + 1), ∑ q : Fin (m + 1), X p q * ∑ a₂ : Fin (s + 1), star (K' p a₂ c₁) * K' q a₂ c₂ := by
          let eqv : (Fin (s + 1) × Fin (m + 1) × Fin (m + 1)) ≃ (Fin (m + 1) × Fin (m + 1) × Fin (s + 1)) :=
            { toFun := fun (a₂, q, p) => (p, q, a₂)
              invFun := fun (p, q, a₂) => (a₂, q, p)
              left_inv := fun _ => rfl
              right_inv := fun _ => rfl }
          have hsw := Fintype.sum_equiv eqv
            (fun (x : Fin (s + 1) × Fin (m + 1) × Fin (m + 1)) =>
              X x.2.2 x.2.1 * (star (K' x.2.2 x.1 c₁) * K' x.2.1 x.1 c₂))
            (fun (y : Fin (m + 1) × Fin (m + 1) × Fin (s + 1)) =>
              X y.1 y.2.1 * (star (K' y.1 y.2.2 c₁) * K' y.2.1 y.2.2 c₂))
            (fun _ => rfl)
          simp only [Fintype.sum_prod_type] at hsw
          rw [hsw]
          refine Finset.sum_congr rfl fun p _ => Finset.sum_congr rfl fun q _ => ?_
          rw [Finset.mul_sum]
  -- Write H = Vtildeᴴ * (H ⊗ 1) * Vtilde + Vtildeᴴ * ((1 ⊗ H_E') * Vtilde)
  have hH_split : H = Vtildeᴴ * (H ⊗ₖ (1 : Op E)) * Vtilde +
      Vtildeᴴ * (((1 : Op (Fin (s + 1))) ⊗ₖ H_E') * Vtilde) := by
    conv_lhs => rw [← hFirstMom]
    rw [Matrix.mul_add, Matrix.add_mul]
    simp only [Matrix.mul_assoc]
  -- Term 1: frobNorm (Vtildeᴴ * (H ⊗ 1) * Vtilde - WVᴴ * (H ⊗ 1) * WV)
  have hTerm1 : frobNorm (Vtildeᴴ * (H ⊗ₖ (1 : Op E)) * Vtilde - WVᴴ * (H ⊗ₖ (1 : Op E)) * WV) ≤
      2 * Real.sqrt (2 * N) * S_sqrt * frobNorm H * ε := by
    have hdecomp : Vtildeᴴ * (H ⊗ₖ (1 : Op E)) * Vtilde - WVᴴ * (H ⊗ₖ (1 : Op E)) * WV =
        (Vtilde - WV)ᴴ * ((H ⊗ₖ (1 : Op E)) * Vtilde) +
        (WVᴴ * (H ⊗ₖ (1 : Op E))) * (Vtilde - WV) := by
      simp only [Matrix.conjTranspose_sub, Matrix.sub_mul, Matrix.mul_sub, Matrix.mul_assoc]
      abel
    have hHVt : frobNorm ((H ⊗ₖ (1 : Op E)) * Vtilde) ≤ S_sqrt * frobNorm H := by
      let Vmat : Matrix (Fin (s + 1)) (E × Fin (s + 1)) ℂ := Matrix.of fun a (e, c) => Vtilde (a, e) c
      have hEq : frobSq ((H ⊗ₖ (1 : Op E)) * Vtilde) = frobSq (H * Vmat) := by
        simp only [frobSq, Matrix.mul_apply, Matrix.kroneckerMap_apply, Matrix.one_apply,
          Fintype.sum_prod_type, Vmat, Matrix.of_apply]
        refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun e _ =>
          Finset.sum_congr rfl fun c _ => ?_
        congr 1; refine Finset.sum_congr rfl fun a' _ => ?_
        rw [Finset.sum_eq_single e]
        · simp
        · intro e' _ he'; simp [Ne.symm he']
        · intro h; exact absurd (Finset.mem_univ _) h
      have hVt_sq : frobSq Vmat = N := by
        have h1 : frobSq Vmat = frobSq Vtilde := by simp [frobSq, Vmat, Fintype.sum_prod_type]
        rw [h1, frobSq_eq_trace_conjTranspose_mul, hVt_iso, Matrix.trace_one]; simp [N]
      calc frobNorm ((H ⊗ₖ (1 : Op E)) * Vtilde) = Real.sqrt (frobSq (H * Vmat)) := by rw [frobNorm, hEq]
        _ ≤ Real.sqrt (frobSq H * N) := Real.sqrt_le_sqrt (by rw [← hVt_sq]; exact frobSq_mul_le H Vmat)
        _ = S_sqrt * frobNorm H := by rw [Real.sqrt_mul (frobSq_nonneg H), mul_comm]; rfl
    have hHWV : frobNorm (WVᴴ * (H ⊗ₖ (1 : Op E))) ≤ S_sqrt * frobNorm H := by
      -- Since WV is also an isometry (WVᴴ * WV = 1), same bound on ((H ⊗ 1) * WV)ᴴ = WVᴴ * (Hᴴ ⊗ 1)
      have hWV_iso : WVᴴ * WV = 1 := by
        calc WVᴴ * WV = Vᴴ * (((1 : Op (Fin (s + 1))) ⊗ₖ Wiso)ᴴ * ((1 : Op (Fin (s + 1))) ⊗ₖ Wiso)) * V := by
              simp only [WV, Matrix.conjTranspose_mul, Matrix.mul_assoc]
          _ = Vᴴ * ((1 : Op (Fin (s + 1))) ⊗ₖ (1 : Op (Fin (m + 1)))) * V := by
              rw [Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one, ← Matrix.mul_kronecker_mul,
                Matrix.one_mul, hWiso_iso]
          _ = Vᴴ * V := by rw [Matrix.one_kronecker_one, Matrix.mul_one]
          _ = 1 := hV_iso
      let Wmat : Matrix (Fin (s + 1)) (E × Fin (s + 1)) ℂ := Matrix.of fun a (e, c) => WV (a, e) c
      have hEq : frobSq (WVᴴ * (H ⊗ₖ (1 : Op E))) = frobSq (Hᴴ * Wmat) := by
        rw [← frobSq_conjTranspose]
        simp only [Matrix.conjTranspose_mul, Matrix.conjTranspose_conjTranspose,
          Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one, frobSq, Matrix.mul_apply,
          Matrix.kroneckerMap_apply, Matrix.one_apply, Fintype.sum_prod_type, Wmat, Matrix.of_apply]
        refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun e _ =>
          Finset.sum_congr rfl fun c _ => ?_
        congr 1; refine Finset.sum_congr rfl fun a' _ => ?_
        rw [Finset.sum_eq_single e]
        · simp
        · intro e' _ he'; simp [Ne.symm he']
        · intro h; exact absurd (Finset.mem_univ _) h
      have hWmat_sq : frobSq Wmat = N := by
        have h1 : frobSq Wmat = frobSq WV := by simp [frobSq, Wmat, Fintype.sum_prod_type]
        rw [h1, frobSq_eq_trace_conjTranspose_mul, hWV_iso, Matrix.trace_one]; simp [N]
      calc frobNorm (WVᴴ * (H ⊗ₖ (1 : Op E))) = Real.sqrt (frobSq (Hᴴ * Wmat)) := by rw [frobNorm, hEq]
        _ ≤ Real.sqrt (frobSq Hᴴ * N) := Real.sqrt_le_sqrt (by rw [← hWmat_sq]; exact frobSq_mul_le Hᴴ Wmat)
        _ = S_sqrt * frobNorm H := by rw [frobSq_conjTranspose, Real.sqrt_mul (frobSq_nonneg H), mul_comm]; rfl
    rw [hdecomp]
    calc frobNorm ((Vtilde - WV)ᴴ * ((H ⊗ₖ (1 : Op E)) * Vtilde) + (WVᴴ * (H ⊗ₖ (1 : Op E))) * (Vtilde - WV))
        ≤ frobNorm ((Vtilde - WV)ᴴ * ((H ⊗ₖ (1 : Op E)) * Vtilde)) +
          frobNorm ((WVᴴ * (H ⊗ₖ (1 : Op E))) * (Vtilde - WV)) := frobNorm_add_le _ _
      _ ≤ frobNorm (Vtilde - WV)ᴴ * frobNorm ((H ⊗ₖ (1 : Op E)) * Vtilde) +
          frobNorm (WVᴴ * (H ⊗ₖ (1 : Op E))) * frobNorm (Vtilde - WV) :=
          add_le_add (frobNorm_mul_le _ _) (frobNorm_mul_le _ _)
      _ = frobNorm (Vtilde - WV) * (frobNorm ((H ⊗ₖ (1 : Op E)) * Vtilde) +
            frobNorm (WVᴴ * (H ⊗ₖ (1 : Op E)))) := by rw [frobNorm_conjTranspose]; ring
      _ ≤ (Real.sqrt (2 * N) * ε) * (S_sqrt * frobNorm H + S_sqrt * frobNorm H) :=
          mul_le_mul hDiff_norm (add_le_add hHVt hHWV)
            (add_nonneg (frobNorm_nonneg _) (frobNorm_nonneg _)) (by positivity)
      _ = 2 * Real.sqrt (2 * N) * S_sqrt * frobNorm H * ε := by ring
  -- Term 2: frobNorm (Vtildeᴴ * ((1 ⊗ H_E') * Vtilde) - YVᴴ * ((1 ⊗ H_E') * YV))
  have hTerm2 : frobNorm (Vtildeᴴ * (((1 : Op (Fin (s + 1))) ⊗ₖ H_E') * Vtilde) -
        YVᴴ * (((1 : Op (Fin (s + 1))) ⊗ₖ H_E') * YV)) ≤
      C_E_coef * frobNorm (((1 : Op (Fin (s + 1))) ⊗ₖ H_E') * Vtilde) * ε := by
    have hdecomp : Vtildeᴴ * (((1 : Op (Fin (s + 1))) ⊗ₖ H_E') * Vtilde) -
          YVᴴ * (((1 : Op (Fin (s + 1))) ⊗ₖ H_E') * YV) =
        (Vtilde - YV)ᴴ * (((1 : Op (Fin (s + 1))) ⊗ₖ H_E') * Vtilde) +
        (((1 : Op (Fin (s + 1))) ⊗ₖ H_E') * YV)ᴴ * (Vtilde - YV) := by
      have hHE_kron_herm : (((1 : Op (Fin (s + 1))) ⊗ₖ H_E') : Op (Fin (s + 1) × E))ᴴ =
          (1 : Op (Fin (s + 1))) ⊗ₖ H_E' := by
        rw [Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one, hHE'_herm.eq]
      simp only [Matrix.conjTranspose_sub, Matrix.conjTranspose_mul, hHE_kron_herm,
        Matrix.sub_mul, Matrix.mul_sub, Matrix.mul_assoc]
      abel
    have hHE_YV : frobNorm (((1 : Op (Fin (s + 1))) ⊗ₖ H_E') * YV) ≤
        C_V * C_L * frobNorm (((1 : Op (Fin (s + 1))) ⊗ₖ H_E') * Vtilde) := by
      -- Notice ((1 ⊗ H_E') * YV) reshaped as E × (S × S) equals (H_E' * F) * (Lplus * L)!
      have hHE_F_eq : frobSq (H_E' * F) = frobSq (((1 : Op (Fin (s + 1))) ⊗ₖ H_E') * Vtilde) := by
        simp only [frobSq, Matrix.mul_apply, Matrix.kroneckerMap_apply, Matrix.one_apply,
          Fintype.sum_prod_type, F, Matrix.of_apply]
        let eqv : (E × Fin (s + 1) × Fin (s + 1)) ≃ (Fin (s + 1) × E × Fin (s + 1)) :=
          { toFun := fun (e, a, c) => (a, e, c)
            invFun := fun (a, e, c) => (e, a, c)
            left_inv := fun _ => rfl
            right_inv := fun _ => rfl }
        simpa only [Fintype.sum_prod_type] using Fintype.sum_equiv eqv
          (fun (x : E × Fin (s + 1) × Fin (s + 1)) =>
            Complex.normSq (∑ e' : E, H_E' x.1 e' * Vtilde (x.2.1, e') x.2.2))
          (fun (y : Fin (s + 1) × E × Fin (s + 1)) =>
            Complex.normSq (∑ a' : Fin (s + 1), ∑ e' : E,
              (if y.1 = a' then 1 else 0) * H_E' y.2.1 e' * Vtilde (a', e') y.2.2))
          (fun (e, a, c) => by
            simp only [eqv, Equiv.coe_fn_mk]
            congr 1; symm
            rw [Finset.sum_eq_single a]
            · simp
            · intro a' _ ha'; refine Finset.sum_eq_zero fun e' _ => by simp [Ne.symm ha']
            · intro h; exact absurd (Finset.mem_univ _) h)
      have hHE_YV_eq : frobSq (((1 : Op (Fin (s + 1))) ⊗ₖ H_E') * YV) = frobSq ((H_E' * F) * (Lplus * L)) := by
        have h1 : (H_E' * F) * (Lplus * L) = (H_E' * Y) * L := by simp [Y, Matrix.mul_assoc]
        rw [h1]
        simp only [frobSq, Matrix.mul_apply, Matrix.kroneckerMap_apply, Matrix.one_apply,
          Fintype.sum_prod_type, L, Matrix.of_apply]
        let eqv : (Fin (s + 1) × E × Fin (s + 1)) ≃ (E × Fin (s + 1) × Fin (s + 1)) :=
          { toFun := fun (a, e, c) => (e, a, c)
            invFun := fun (e, a, c) => (a, e, c)
            left_inv := fun _ => rfl
            right_inv := fun _ => rfl }
        simpa only [Fintype.sum_prod_type] using Fintype.sum_equiv eqv
          (fun (x : Fin (s + 1) × E × Fin (s + 1)) =>
            Complex.normSq (∑ a' : Fin (s + 1), ∑ e' : E,
              (if x.1 = a' then 1 else 0) * H_E' x.2.1 e' * YV (a', e') x.2.2))
          (fun (y : E × Fin (s + 1) × Fin (s + 1)) =>
            Complex.normSq (∑ p : Fin (m + 1), (∑ e' : E, H_E' y.1 e' * Y e' p) * K' p y.2.1 y.2.2))
          (fun (a, e, c) => by
            simp only [eqv, Equiv.coe_fn_mk]
            congr 1
            rw [Finset.sum_eq_single a]
            · simp only [↓reduceIte, one_mul, hYV_entry]
              simp_rw [Finset.mul_sum, Finset.sum_mul]
              rw [Finset.sum_comm]
              refine Finset.sum_congr rfl fun p _ => Finset.sum_congr rfl fun e' _ => by
                simp only [V, Matrix.of_apply]; ring
            · intro a' _ ha'; refine Finset.sum_eq_zero fun e' _ => by simp [Ne.symm ha']
            · intro h; exact absurd (Finset.mem_univ _) h)
      have hL_frob : frobNorm L = C_V := by
        unfold frobNorm C_V
        congr 1
        simp only [frobSq, L, V, Matrix.of_apply, Fintype.sum_prod_type]
        let eqv : (Fin (m + 1) × Fin (s + 1) × Fin (s + 1)) ≃ (Fin (s + 1) × Fin (m + 1) × Fin (s + 1)) :=
          { toFun := fun (p, a, c) => (a, p, c)
            invFun := fun (a, p, c) => (p, a, c)
            left_inv := fun _ => rfl
            right_inv := fun _ => rfl }
        simpa only [Fintype.sum_prod_type] using Fintype.sum_equiv eqv
          (fun (x : Fin (m + 1) × Fin (s + 1) × Fin (s + 1)) => Complex.normSq (K' x.1 x.2.1 x.2.2))
          (fun (y : Fin (s + 1) × Fin (m + 1) × Fin (s + 1)) => Complex.normSq (K' y.2.1 y.1 y.2.2))
          (fun _ => rfl)
      calc frobNorm (((1 : Op (Fin (s + 1))) ⊗ₖ H_E') * YV)
          = frobNorm ((H_E' * F) * (Lplus * L)) := by rw [frobNorm, hHE_YV_eq, ← frobNorm]
        _ ≤ frobNorm (H_E' * F) * frobNorm (Lplus * L) := frobNorm_mul_le _ _
        _ ≤ frobNorm (H_E' * F) * (frobNorm Lplus * frobNorm L) :=
            mul_le_mul_of_nonneg_left (frobNorm_mul_le Lplus L) (frobNorm_nonneg _)
        _ = C_V * C_L * frobNorm (((1 : Op (Fin (s + 1))) ⊗ₖ H_E') * Vtilde) := by
            rw [frobNorm, hHE_F_eq, ← frobNorm, hL_frob]; simp only [C_L]; ring
    rw [hdecomp]
    calc frobNorm ((Vtilde - YV)ᴴ * (((1 : Op (Fin (s + 1))) ⊗ₖ H_E') * Vtilde) +
            (((1 : Op (Fin (s + 1))) ⊗ₖ H_E') * YV)ᴴ * (Vtilde - YV))
        ≤ frobNorm ((Vtilde - YV)ᴴ * (((1 : Op (Fin (s + 1))) ⊗ₖ H_E') * Vtilde)) +
          frobNorm ((((1 : Op (Fin (s + 1))) ⊗ₖ H_E') * YV)ᴴ * (Vtilde - YV)) := frobNorm_add_le _ _
      _ ≤ frobNorm (Vtilde - YV)ᴴ * frobNorm (((1 : Op (Fin (s + 1))) ⊗ₖ H_E') * Vtilde) +
          frobNorm (((1 : Op (Fin (s + 1))) ⊗ₖ H_E') * YV)ᴴ * frobNorm (Vtilde - YV) :=
          add_le_add (frobNorm_mul_le _ _) (frobNorm_mul_le _ _)
      _ = frobNorm (Vtilde - YV) * (frobNorm (((1 : Op (Fin (s + 1))) ⊗ₖ H_E') * Vtilde) +
            frobNorm (((1 : Op (Fin (s + 1))) ⊗ₖ H_E') * YV)) := by
          simp only [frobNorm_conjTranspose]; ring
      _ ≤ (C_F_err * ε) * (frobNorm (((1 : Op (Fin (s + 1))) ⊗ₖ H_E') * Vtilde) +
            C_V * C_L * frobNorm (((1 : Op (Fin (s + 1))) ⊗ₖ H_E') * Vtilde)) := by
          have hCF_nn : 0 ≤ C_F_err :=
            mul_nonneg (add_nonneg (mul_nonneg (frobNorm_nonneg V) (frobNorm_nonneg Lplus)) zero_le_one)
              (Real.sqrt_nonneg _)
          exact mul_le_mul hVt_YV_norm (add_le_add le_rfl hHE_YV)
            (add_nonneg (frobNorm_nonneg _) (frobNorm_nonneg _)) (mul_nonneg hCF_nn hε_pos.le)
      _ = C_E_coef * frobNorm (((1 : Op (Fin (s + 1))) ⊗ₖ H_E') * Vtilde) * ε := by
          simp only [C_E_coef]; ring
  -- Combine gap d₀ ≤ Term 1 + Term 2 ≤ C_A * ε + C_B * ε * √cost
  have hgap := hd₀_gap X hX_herm
  have htotal : (H - ∑ p, (K' p)ᴴ * H * K' p) - ∑ p, ∑ q, X p q • ((K' p)ᴴ * K' q) =
      (Vtildeᴴ * (H ⊗ₖ (1 : Op E)) * Vtilde - WVᴴ * (H ⊗ₖ (1 : Op E)) * WV) +
      (Vtildeᴴ * (((1 : Op (Fin (s + 1))) ⊗ₖ H_E') * Vtilde) -
        YVᴴ * (((1 : Op (Fin (s + 1))) ⊗ₖ H_E') * YV)) := by
    rw [hSumKHK, hSumXKK]
    have hH1 : H - WVᴴ * (H ⊗ₖ (1 : Op E)) * WV - YVᴴ * (((1 : Op (Fin (s + 1))) ⊗ₖ H_E') * YV) =
        (Vtildeᴴ * (H ⊗ₖ (1 : Op E)) * Vtilde + Vtildeᴴ * (((1 : Op (Fin (s + 1))) ⊗ₖ H_E') * Vtilde)) -
        WVᴴ * (H ⊗ₖ (1 : Op E)) * WV - YVᴴ * (((1 : Op (Fin (s + 1))) ⊗ₖ H_E') * YV) := by
      congr 2
    rw [hH1]
    abel
  have hbound : d₀ ≤ C_A * ε + C_B * ε * Real.sqrt cost := by
    have hCE_nn : 0 ≤ C_E_coef := by
      have h1 : 0 ≤ C_L := frobNorm_nonneg _
      have h2 : 0 ≤ C_V := frobNorm_nonneg _
      have h3 : 0 ≤ C_F_err := by positivity
      positivity
    calc d₀ ≤ frobNorm ((H - ∑ p, (K' p)ᴴ * H * K' p) - ∑ p, ∑ q, X p q • ((K' p)ᴴ * K' q)) := hgap
      _ ≤ frobNorm (Vtildeᴴ * (H ⊗ₖ (1 : Op E)) * Vtilde - WVᴴ * (H ⊗ₖ (1 : Op E)) * WV) +
          frobNorm (Vtildeᴴ * (((1 : Op (Fin (s + 1))) ⊗ₖ H_E') * Vtilde) -
            YVᴴ * (((1 : Op (Fin (s + 1))) ⊗ₖ H_E') * YV)) := by
          rw [htotal]; exact frobNorm_add_le _ _
      _ ≤ 2 * Real.sqrt (2 * N) * S_sqrt * frobNorm H * ε +
          C_E_coef * frobNorm (((1 : Op (Fin (s + 1))) ⊗ₖ H_E') * Vtilde) * ε :=
          add_le_add hTerm1 hTerm2
      _ ≤ 2 * Real.sqrt (2 * N) * S_sqrt * frobNorm H * ε +
          C_E_coef * ((1 + S_sqrt) * frobNorm H + (S_sqrt / 2) * Real.sqrt cost) * ε := by
          refine add_le_add le_rfl ?_
          refine mul_le_mul_of_nonneg_right ?_ hε_pos.le
          exact mul_le_mul_of_nonneg_left hHE_Vt_bound hCE_nn
      _ = C_A * ε + (C_E_coef * (S_sqrt / 2)) * ε * Real.sqrt cost := by
          simp only [C_A, N]; ring
      _ ≤ C_A * ε + C_B * ε * Real.sqrt cost := by
          have h1 : 0 ≤ ε * Real.sqrt cost := mul_nonneg hε_pos.le (Real.sqrt_nonneg _)
          simp only [C_B]
          nlinarith
  have hCA_small : C_A * ε ≤ d₀ / 2 := by
    have h1 : C_A * ε ≤ (C_A + 1) * ε := by nlinarith
    have h2 : (C_A + 1) * ε < (C_A + 1) * δ := mul_lt_mul_of_pos_left hε_lt (by linarith)
    have h3 : (C_A + 1) * δ = d₀ / 2 := by
      simp only [δ]
      have hne : C_A + 1 ≠ 0 := by linarith
      field_simp [hne]
    linarith
  have hhalf : d₀ / 2 ≤ C_B * (ε * Real.sqrt cost) := by linarith
  have hdiv : d₀ / (2 * C_B) ≤ ε * Real.sqrt cost := by
    rw [div_le_iff₀ (by linarith : 0 < 2 * C_B)]
    linarith
  have hsq : c ≤ (ε * Real.sqrt cost) ^ 2 :=
    pow_le_pow_left₀ (div_nonneg hd₀_pos.le (by linarith)) hdiv 2
  rw [mul_pow, Real.sq_sqrt hcost_nn] at hsq
  exact hsq

end LowerBound

/-! ### Section 3: Upper Bounds (`CoherenceUpperBound 1` and `CoherenceUpperBound 2`) -/

section UpperBounds

/-! #### Section 3A: Transport, unitary conjugation, Kraus diagonalization, and isometry extension -/

/-- Package any nonempty finite resource `R`, Hermitian `H_R`, pure resource state `v`,
energy-conserving unitary `U` on `Fin (s + 1) × R`, and target Stinespring isometry `V_ideal`
into `AchievableCoherence` with `cost ≤ 4 * ∑ x, normSq ((H_R *ᵥ v) x)`. -/
private lemma achievableCoherence_of_pure_resource {s : ℕ} {R : Type}
    [Fintype R] [DecidableEq R] [Nonempty R]
    (β : ℝ) (H : Op (Fin (s + 1))) (target : Op (Fin (s + 1)) → Op (Fin (s + 1)))
    (H_R : Op R) (hH_R : H_R.IsHermitian)
    (v : R → ℂ) (hv : ∑ x, Complex.normSq (v x) = 1)
    (U : Op (Fin (s + 1) × R)) (hU : U ∈ unitary (Op (Fin (s + 1) × R)))
    (hComm : Commute U (H ⊗ₖ (1 : Op R) + (1 : Op (Fin (s + 1))) ⊗ₖ H_R))
    (V_ideal : Matrix (Fin (s + 1) × R) (Fin (s + 1)) ℂ)
    (hV_ideal : V_idealᴴ * V_ideal = 1)
    (htgt : ∀ X : Op (Fin (s + 1)), target X = partialTraceRight (V_ideal * X * V_idealᴴ))
    {ε : ℝ} (hε0 : 0 ≤ ε) (hε1 : ε ≤ 1)
    (hdist : frobNorm ((Matrix.of fun (p : Fin (s + 1) × R) (a : Fin (s + 1)) =>
        ∑ y : R, U p (a, y) * v y) - V_ideal) ≤ ε) :
    ∃ cost : ℝ, AchievableCoherence β H target ε cost ∧
      cost ≤ 4 * ∑ x, Complex.normSq ((H_R *ᵥ v) x) := by
  have hcard_pos : 0 < Fintype.card R := Fintype.card_pos
  let r : ℕ := Fintype.card R - 1
  have hr : Fintype.card R = r + 1 := (Nat.sub_add_cancel hcard_pos).symm
  let e : R ≃ Fin (r + 1) := Fintype.equivFinOfCardEq hr
  let H_R' : Op (Fin (r + 1)) := Matrix.of fun i j => H_R (e.symm i) (e.symm j)
  have hH_R' : H_R'.IsHermitian := by
    ext i j
    simp only [H_R', Matrix.conjTranspose_apply, Matrix.of_apply]
    exact hH_R.apply (e.symm i) (e.symm j)
  let v' : Fin (r + 1) → ℂ := fun i => v (e.symm i)
  have hv' : ∑ i : Fin (r + 1), Complex.normSq (v' i) = 1 := by
    simpa [v'] using (Fintype.sum_equiv e.symm (fun i => Complex.normSq (v (e.symm i)))
      (fun x => Complex.normSq (v x)) (fun _ => rfl)).trans hv
  let η' : Op (Fin (r + 1)) := Matrix.of fun i j => v' i * star (v' j)
  have hη' : IsDensity η' := isDensity_pure_state v' hv'
  obtain ⟨cost, hQFI, hcost_le'⟩ := hasQFI_pure_state v' hv' H_R' hH_R'
  have hcost_le : cost ≤ 4 * ∑ x : R, Complex.normSq ((H_R *ᵥ v) x) := by
    have hsum : ∑ i : Fin (r + 1), Complex.normSq ((H_R' *ᵥ v') i) =
        ∑ x : R, Complex.normSq ((H_R *ᵥ v) x) := by
      refine Fintype.sum_equiv e.symm _ _ fun i => ?_
      congr 1
      simp only [H_R', v', Matrix.mulVec, dotProduct, Matrix.of_apply]
      exact Fintype.sum_equiv e.symm _ _ (fun _ => rfl)
    linarith
  let U' : Op (Fin (s + 1) × (Fin 1 × Fin (r + 1))) :=
    Matrix.of fun (a₁, (_, i₁)) (a₂, (_, i₂)) => U (a₁, e.symm i₁) (a₂, e.symm i₂)
  let eqvProd : (Fin (s + 1) × (Fin 1 × Fin (r + 1))) ≃ (Fin (s + 1) × R) :=
    { toFun := fun (a, (_, i)) => (a, e.symm i)
      invFun := fun (a, x) => (a, (0, e x))
      left_inv := fun (a, (b, i)) => by
        have hb : b = 0 := Subsingleton.elim b 0
        subst hb; simp
      right_inv := fun (a, x) => by simp }
  have hU'_entry : ∀ p q, U' p q = U (eqvProd p) (eqvProd q) := by
    intro ⟨a₁, b₁, i₁⟩ ⟨a₂, b₂, i₂⟩; rfl
  have hU' : U' ∈ unitary (Op (Fin (s + 1) × (Fin 1 × Fin (r + 1)))) := by
    have h1 : U'ᴴ * U' = 1 := by
      ext p q
      simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.one_apply, hU'_entry]
      rw [Fintype.sum_equiv eqvProd
        (fun x => star (U (eqvProd x) (eqvProd p)) * U (eqvProd x) (eqvProd q))
        (fun y => star (U y (eqvProd p)) * U y (eqvProd q)) (fun _ => rfl)]
      have hUU := congrArg (fun M => M (eqvProd p) (eqvProd q)) (unitary_conjTranspose_mul hU)
      simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.one_apply] at hUU
      rw [hUU]
      by_cases h : p = q
      · subst h; simp
      · have hne : eqvProd p ≠ eqvProd q := fun heq => h (eqvProd.injective heq)
        simp [h, hne]
    exact ⟨h1, mul_eq_one_comm.mp h1⟩
  have hHtot_entry : ∀ p q,
      totalHamiltonian H (0 : Op (Fin 1)) H_R' p q =
      (H ⊗ₖ (1 : Op R) + (1 : Op (Fin (s + 1))) ⊗ₖ H_R) (eqvProd p) (eqvProd q) := by
    intro ⟨a₁, b₁, i₁⟩ ⟨a₂, b₂, i₂⟩
    have hb1 : b₁ = 0 := Subsingleton.elim b₁ 0
    have hb2 : b₂ = 0 := Subsingleton.elim b₂ 0
    subst hb1; subst hb2
    simp only [totalHamiltonian, Matrix.add_apply, Matrix.kroneckerMap_apply, Matrix.one_apply,
      Matrix.zero_apply, H_R', Matrix.of_apply, eqvProd, Equiv.coe_fn_mk, Prod.mk.injEq,
      true_and, ↓reduceIte, zero_mul, zero_add, one_mul]
    congr 2
    by_cases hi : i₁ = i₂
    · subst hi; simp
    · have hne : e.symm i₁ ≠ e.symm i₂ := fun h => hi (e.symm.injective h)
      simp [hi, hne]
  have hComm' : Commute U' (totalHamiltonian H (0 : Op (Fin 1)) H_R') := by
    rw [Commute, SemiconjBy]
    ext p q
    simp only [Matrix.mul_apply, hU'_entry, hHtot_entry]
    rw [Fintype.sum_equiv eqvProd
      (fun x => U (eqvProd p) (eqvProd x) *
        (H ⊗ₖ (1 : Op R) + (1 : Op (Fin (s + 1))) ⊗ₖ H_R) (eqvProd x) (eqvProd q))
      (fun y => U (eqvProd p) y *
        (H ⊗ₖ (1 : Op R) + (1 : Op (Fin (s + 1))) ⊗ₖ H_R) y (eqvProd q)) (fun _ => rfl)]
    rw [Fintype.sum_equiv eqvProd
      (fun x => (H ⊗ₖ (1 : Op R) + (1 : Op (Fin (s + 1))) ⊗ₖ H_R) (eqvProd p) (eqvProd x) *
        U (eqvProd x) (eqvProd q))
      (fun y => (H ⊗ₖ (1 : Op R) + (1 : Op (Fin (s + 1))) ⊗ₖ H_R) (eqvProd p) y *
        U y (eqvProd q)) (fun _ => rfl)]
    have hc := congrArg (fun M => M (eqvProd p) (eqvProd q)) hComm.eq
    simpa [Matrix.mul_apply] using hc
  let V_out : Matrix (Fin (s + 1) × R) (Fin (s + 1)) ℂ :=
    Matrix.of fun p a => ∑ y : R, U p (a, y) * v y
  have hV_out_iso : V_outᴴ * V_out = 1 := by
    ext a₁ a₂
    simp only [V_out, Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.of_apply,
      Matrix.one_apply]
    have h1 : ∑ p : Fin (s + 1) × R,
        star (∑ y₁ : R, U p (a₁, y₁) * v y₁) * (∑ y₂ : R, U p (a₂, y₂) * v y₂) =
        ∑ y₁ : R, ∑ y₂ : R, star (v y₁) * v y₂ *
          (∑ p : Fin (s + 1) × R, star (U p (a₁, y₁)) * U p (a₂, y₂)) := by
      have hL : ∑ p : Fin (s + 1) × R,
          star (∑ y₁ : R, U p (a₁, y₁) * v y₁) * (∑ y₂ : R, U p (a₂, y₂) * v y₂) =
          ∑ p : Fin (s + 1) × R, ∑ y₁ : R, ∑ y₂ : R,
            star (v y₁) * v y₂ * (star (U p (a₁, y₁)) * U p (a₂, y₂)) := by
        refine Finset.sum_congr rfl fun p _ => ?_
        rw [star_sum, Finset.sum_mul]
        refine Finset.sum_congr rfl fun y₁ _ => ?_
        rw [Finset.mul_sum]
        refine Finset.sum_congr rfl fun y₂ _ => ?_
        rw [star_mul']; ring
      rw [hL, Finset.sum_comm]
      refine Finset.sum_congr rfl fun y₁ _ => ?_
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun y₂ _ => ?_
      rw [Finset.mul_sum]
    rw [h1]
    have hUU : ∀ y₁ y₂ : R,
        ∑ p : Fin (s + 1) × R, star (U p (a₁, y₁)) * U p (a₂, y₂) =
        if a₁ = a₂ ∧ y₁ = y₂ then 1 else 0 := by
      intro y₁ y₂
      have h := congrArg (fun M => M (a₁, y₁) (a₂, y₂)) (unitary_conjTranspose_mul hU)
      simpa [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.one_apply, Prod.mk.injEq] using h
    simp_rw [hUU]
    by_cases ha : a₁ = a₂
    · subst ha
      simp only [true_and, ↓reduceIte]
      have h2 : ∀ y₁ : R,
          ∑ y₂ : R, star (v y₁) * v y₂ * (if y₁ = y₂ then (1 : ℂ) else 0) =
          (Complex.normSq (v y₁) : ℂ) := by
        intro y₁
        rw [Finset.sum_eq_single y₁]
        · simp only [↓reduceIte, mul_one, Complex.star_def, Complex.conj_mul']
          norm_cast; exact Complex.sq_norm (v y₁)
        · intro y₂ _ hy; simp [Ne.symm hy]
        · intro h; exact absurd (Finset.mem_univ _) h
      simp_rw [h2]
      rw [← Complex.ofReal_sum, hv, Complex.ofReal_one]
    · simp [ha]
  have hact : ∀ X : Op (Fin (s + 1)),
      assistedChannel U' (gibbsState β (0 : Op (Fin 1))) η' X =
      partialTraceRight (V_out * X * V_outᴴ) := by
    intro X
    rw [gibbsState_fin_one]
    ext a₁ a₂
    simp only [assistedChannel, partialTraceRight, Matrix.of_apply, Matrix.mul_apply,
      Matrix.conjTranspose_apply, Matrix.kroneckerMap_apply, Fintype.sum_prod_type]
    have hLHS :
        ∑ b : Fin 1, ∑ i : Fin (r + 1),
          ∑ c₂ : Fin (s + 1), ∑ d₂ : Fin 1, ∑ j₂ : Fin (r + 1),
            (∑ c₁ : Fin (s + 1), ∑ d₁ : Fin 1, ∑ j₁ : Fin (r + 1),
              U' (a₁, (b, i)) (c₁, (d₁, j₁)) *
                (X c₁ c₂ * ((1 : Op (Fin 1)) d₁ d₂ * η' j₁ j₂))) *
            star (U' (a₂, (b, i)) (c₂, (d₂, j₂))) =
        ∑ x : R, ∑ c₂ : Fin (s + 1), ∑ c₁ : Fin (s + 1),
          (∑ y₁ : R, U (a₁, x) (c₁, y₁) * v y₁) * X c₁ c₂ *
            star (∑ y₂ : R, U (a₂, x) (c₂, y₂) * v y₂) := by
      rw [Finset.sum_eq_single (0 : Fin 1)]
      · refine Fintype.sum_equiv e.symm _ _ fun i => ?_
        refine Finset.sum_congr rfl fun c₂ _ => ?_
        rw [Finset.sum_eq_single (0 : Fin 1)]
        · have hinner : ∀ j₂ : Fin (r + 1),
              (∑ c₁ : Fin (s + 1), ∑ d₁ : Fin 1, ∑ j₁ : Fin (r + 1),
                U' (a₁, (0, i)) (c₁, (d₁, j₁)) *
                  (X c₁ c₂ * ((1 : Op (Fin 1)) d₁ 0 * η' j₁ j₂))) *
                star (U' (a₂, (0, i)) (c₂, (0, j₂))) =
              ∑ c₁ : Fin (s + 1),
                (∑ y₁ : R, U (a₁, e.symm i) (c₁, y₁) * v y₁) * X c₁ c₂ *
                  (star (U (a₂, e.symm i) (c₂, e.symm j₂)) * star (v (e.symm j₂))) := by
            intro j₂
            rw [Finset.sum_mul]
            refine Finset.sum_congr rfl fun c₁ _ => ?_
            rw [Finset.sum_eq_single (0 : Fin 1)]
            · simp only [Matrix.one_apply_eq, one_mul, U', η', v', Matrix.of_apply]
              rw [Finset.sum_mul, Finset.sum_mul, Finset.sum_mul]
              refine Fintype.sum_equiv e.symm _ _ fun j₁ => by ring
            · intro d₁ _ hd₁; exact absurd (Subsingleton.elim d₁ 0) hd₁
            · intro h; exact absurd (Finset.mem_univ _) h
          simp_rw [hinner]
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun c₁ _ => ?_
          rw [← Finset.mul_sum, star_sum]
          congr 1
          refine Fintype.sum_equiv e.symm _ _ fun j₂ => ?_
          rw [star_mul']
        · intro d₂ _ hd₂; exact absurd (Subsingleton.elim d₂ 0) hd₂
        · intro h; exact absurd (Finset.mem_univ _) h
      · intro b _ hb; exact absurd (Subsingleton.elim b 0) hb
      · intro h; exact absurd (Finset.mem_univ _) h
    rw [hLHS]
    refine Finset.sum_congr rfl fun x _ => Finset.sum_congr rfl fun c₂ _ => ?_
    rw [Finset.sum_mul]
    refine Finset.sum_congr rfl fun c₁ _ => ?_
    simp only [V_out, Matrix.of_apply]
  have hErr : ChannelErrorAtMost (assistedChannel U' (gibbsState β (0 : Op (Fin 1))) η') target ε :=
    channelErrorAtMost_of_stinespring_close _ _ V_out V_ideal hV_out_iso hV_ideal
      hact htgt hε0 hε1 hdist
  exact ⟨cost, ⟨0, r, 0, H_R', η', U', Matrix.isHermitian_zero, hH_R', hη', hU', hComm', hErr, hQFI⟩,
    hcost_le⟩

/-- Conjugating a system Hamiltonian and target channel by a unitary preserves `AchievableCoherence`. -/
private lemma achievableCoherence_conj_unitary {s : ℕ} (β : ℝ)
    (H : Op (Fin (s + 1))) (target : Op (Fin (s + 1)) → Op (Fin (s + 1)))
    (Q : Op (Fin (s + 1))) (hQ : Q ∈ unitary (Op (Fin (s + 1))))
    {ε cost : ℝ}
    (hAch : AchievableCoherence β (Qᴴ * H * Q)
      (fun ρ => Qᴴ * target (Q * ρ * Qᴴ) * Q) ε cost) :
    AchievableCoherence β H target ε cost := by
  obtain ⟨b, r, Hbath, Hresource, η, U, hHb, hHr, hη, hU, hComm, hErr, hQFI⟩ := hAch
  let Q₁ : Op (Fin (s + 1) × (Fin (b + 1) × Fin (r + 1))) :=
    Q ⊗ₖ (1 : Op (Fin (b + 1) × Fin (r + 1)))
  have hQ₁_h : Q₁ᴴ * Q₁ = 1 := by
    simp only [Q₁, Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one]
    rw [← Matrix.mul_kronecker_mul, unitary_conjTranspose_mul hQ, Matrix.one_mul,
      Matrix.one_kronecker_one]
  have hQ₁_r : Q₁ * Q₁ᴴ = 1 := mul_eq_one_comm.mp hQ₁_h
  let U' : Op (Fin (s + 1) × (Fin (b + 1) × Fin (r + 1))) := Q₁ * U * Q₁ᴴ
  have hU' : U' ∈ unitary (Op (Fin (s + 1) × (Fin (b + 1) × Fin (r + 1)))) := by
    have h1 : U'ᴴ * U' = 1 := by
      calc U'ᴴ * U' = Q₁ * Uᴴ * (Q₁ᴴ * Q₁) * U * Q₁ᴴ := by
            simp only [U', Matrix.conjTranspose_mul, Matrix.conjTranspose_conjTranspose,
              Matrix.mul_assoc]
        _ = Q₁ * (Uᴴ * U) * Q₁ᴴ := by rw [hQ₁_h, Matrix.mul_one]; simp only [Matrix.mul_assoc]
        _ = 1 := by rw [unitary_conjTranspose_mul hU, Matrix.mul_one, hQ₁_r]
    exact ⟨h1, mul_eq_one_comm.mp h1⟩
  have hHtot : Q₁ * totalHamiltonian (Qᴴ * H * Q) Hbath Hresource * Q₁ᴴ =
      totalHamiltonian H Hbath Hresource := by
    simp only [totalHamiltonian, Q₁, Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one,
      Matrix.mul_add, Matrix.add_mul]
    congr 1
    · rw [← Matrix.mul_kronecker_mul, ← Matrix.mul_kronecker_mul,
        Matrix.one_mul, Matrix.one_mul]
      congr 1
      calc Q * (Qᴴ * H * Q) * Qᴴ = (Q * Qᴴ) * H * (Q * Qᴴ) := by simp only [Matrix.mul_assoc]
        _ = H := by rw [unitary_mul_conjTranspose hQ, Matrix.one_mul, Matrix.mul_one]
    · rw [← Matrix.mul_kronecker_mul, ← Matrix.mul_kronecker_mul,
        Matrix.mul_one, unitary_mul_conjTranspose hQ, Matrix.one_mul, Matrix.mul_one]
  have hComm' : Commute U' (totalHamiltonian H Hbath Hresource) := by
    rw [Commute, SemiconjBy, ← hHtot]
    calc U' * (Q₁ * totalHamiltonian (Qᴴ * H * Q) Hbath Hresource * Q₁ᴴ)
        = Q₁ * (U * totalHamiltonian (Qᴴ * H * Q) Hbath Hresource) * Q₁ᴴ := by
          simp only [U', Matrix.mul_assoc]
          rw [← Matrix.mul_assoc Q₁ᴴ Q₁, hQ₁_h, Matrix.one_mul]
      _ = Q₁ * (totalHamiltonian (Qᴴ * H * Q) Hbath Hresource * U) * Q₁ᴴ := by
          rw [hComm.eq]
      _ = (Q₁ * totalHamiltonian (Qᴴ * H * Q) Hbath Hresource * Q₁ᴴ) * U' := by
          simp only [U', Matrix.mul_assoc]
          rw [← Matrix.mul_assoc Q₁ᴴ Q₁, hQ₁_h, Matrix.one_mul]
  have hpt_conj : ∀ X : Op (Fin (s + 1) × (Fin (b + 1) × Fin (r + 1))),
      partialTraceRight (Q₁ * X * Q₁ᴴ) = Q * partialTraceRight X * Qᴴ := by
    intro X
    ext i j
    simp only [partialTraceRight, Q₁, Matrix.of_apply, Matrix.mul_apply,
      Matrix.conjTranspose_apply, Matrix.kroneckerMap_apply, Matrix.one_apply,
      star_mul', Fintype.sum_prod_type]
    have hL : ∀ b' : Fin (b + 1), ∀ r' : Fin (r + 1),
        ∑ p₂ : Fin (s + 1), ∑ b₂ : Fin (b + 1), ∑ r₂ : Fin (r + 1),
          (∑ p₁ : Fin (s + 1), ∑ b₁ : Fin (b + 1), ∑ r₁ : Fin (r + 1),
            Q i p₁ * (if (b', r') = (b₁, r₁) then 1 else 0) * X (p₁, (b₁, r₁)) (p₂, (b₂, r₂))) *
          (star (Q j p₂) * star (if (b', r') = (b₂, r₂) then (1 : ℂ) else 0)) =
        ∑ p₂ : Fin (s + 1), ∑ p₁ : Fin (s + 1),
          Q i p₁ * X (p₁, (b', r')) (p₂, (b', r')) * star (Q j p₂) := by
      intro b' r'
      refine Finset.sum_congr rfl fun p₂ _ => ?_
      rw [Finset.sum_eq_single b']
      · rw [Finset.sum_eq_single r']
        · simp only [↓reduceIte, star_one, mul_one, Finset.sum_mul]
          refine Finset.sum_congr rfl fun p₁ _ => ?_
          rw [Finset.sum_eq_single b']
          · rw [Finset.sum_eq_single r']
            · simp
            · intro r₁ _ hr₁; simp [Ne.symm hr₁]
            · intro h; exact absurd (Finset.mem_univ _) h
          · intro b₁ _ hb₁; simp [Ne.symm hb₁]
          · intro h; exact absurd (Finset.mem_univ _) h
        · intro r₂ _ hr₂; simp [Ne.symm hr₂]
        · intro h; exact absurd (Finset.mem_univ _) h
      · intro b₂ _ hb₂; simp [Ne.symm hb₂]
      · intro h; exact absurd (Finset.mem_univ _) h
    simp_rw [hL]
    conv_lhs =>
      arg 2; ext b'
      rw [Finset.sum_comm]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun p₂ _ => ?_
    conv_lhs =>
      arg 2; ext b'
      rw [Finset.sum_comm]
    rw [Finset.sum_comm, Finset.sum_mul]
    refine Finset.sum_congr rfl fun p₁ _ => ?_
    rw [Finset.mul_sum, Finset.sum_mul]
    refine Finset.sum_congr rfl fun b' _ => ?_
    rw [Finset.mul_sum, Finset.sum_mul]
  have hassist : ∀ ρ : Op (Fin (s + 1)),
      assistedChannel U' (gibbsState β Hbath) η ρ =
      Q * assistedChannel U (gibbsState β Hbath) η (Qᴴ * ρ * Q) * Qᴴ := by
    intro ρ
    unfold assistedChannel
    rw [← hpt_conj]
    refine congrArg partialTraceRight ?_
    have hmid : Q₁ᴴ * (ρ ⊗ₖ (gibbsState β Hbath ⊗ₖ η)) * Q₁ =
        (Qᴴ * ρ * Q) ⊗ₖ (gibbsState β Hbath ⊗ₖ η) := by
      simp only [Q₁, Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one]
      rw [← Matrix.mul_kronecker_mul, ← Matrix.mul_kronecker_mul,
        Matrix.one_mul, Matrix.mul_one]
    calc U' * (ρ ⊗ₖ (gibbsState β Hbath ⊗ₖ η)) * U'ᴴ
        = Q₁ * (U * (Q₁ᴴ * (ρ ⊗ₖ (gibbsState β Hbath ⊗ₖ η)) * Q₁) * Uᴴ) * Q₁ᴴ := by
          simp only [U', Matrix.conjTranspose_mul, Matrix.conjTranspose_conjTranspose,
            Matrix.mul_assoc]
      _ = Q₁ * (U * ((Qᴴ * ρ * Q) ⊗ₖ (gibbsState β Hbath ⊗ₖ η)) * Uᴴ) * Q₁ᴴ := by
          rw [hmid]
  have hErr' : ChannelErrorAtMost (assistedChannel U' (gibbsState β Hbath) η) target ε := by
    intro r' ρ hρ
    let W : Op (Fin (r' + 1) × Fin (s + 1)) := (1 : Op (Fin (r' + 1))) ⊗ₖ Q
    have hW_h : Wᴴ * W = 1 := by
      simp only [W, Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one]
      rw [← Matrix.mul_kronecker_mul, Matrix.one_mul, unitary_conjTranspose_mul hQ,
        Matrix.one_kronecker_one]
    have hW_r : W * Wᴴ = 1 := mul_eq_one_comm.mp hW_h
    let ρ' : Op (Fin (r' + 1) × Fin (s + 1)) := Wᴴ * ρ * W
    have hρ' : IsDensity ρ' := by
      refine ⟨?_, ?_⟩
      · have : ρ' = Wᴴ * ρ * (Wᴴ)ᴴ := by simp [ρ']
        rw [this]
        exact posSemidef_conj_unitary hρ.1
      · calc ρ'.trace = (W * Wᴴ * ρ).trace := by
              change (Wᴴ * ρ * W).trace = (W * Wᴴ * ρ).trace
              rw [Matrix.trace_mul_cycle]
          _ = 1 := by rw [hW_r, Matrix.one_mul, hρ.2]
    have hwithRef_conj : ∀ (Φ : Op (Fin (s + 1)) → Op (Fin (s + 1))),
        withReference (fun X => Q * Φ (Qᴴ * X * Q) * Qᴴ) ρ =
        W * withReference Φ ρ' * Wᴴ := by
      intro Φ
      ext ⟨a₁, i₁⟩ ⟨a₂, i₂⟩
      have hblock : (Matrix.of fun p q => ρ' (a₁, p) (a₂, q)) =
          Qᴴ * (Matrix.of fun p q => ρ (a₁, p) (a₂, q)) * Q := by
        ext p q
        simp only [ρ', W, Matrix.of_apply, Matrix.mul_apply, Matrix.conjTranspose_apply,
          Matrix.kroneckerMap_apply, Matrix.one_apply, Fintype.sum_prod_type]
        rw [Finset.sum_eq_single a₂]
        · refine Finset.sum_congr rfl fun y _ => ?_
          simp only [↓reduceIte, one_mul]
          congr 1
          rw [Finset.sum_eq_single a₁]
          · simp
          · intro x _ hx; simp [hx]
          · intro h; exact absurd (Finset.mem_univ _) h
        · intro x _ hx; simp [hx]
        · intro h; exact absurd (Finset.mem_univ _) h
      simp only [withReference, W, Matrix.of_apply, Matrix.mul_apply,
        Matrix.conjTranspose_apply, Matrix.kroneckerMap_apply, Matrix.one_apply,
        Fintype.sum_prod_type]
      rw [Finset.sum_eq_single a₂]
      · refine Finset.sum_congr rfl fun q _ => ?_
        simp only [↓reduceIte, one_mul]
        congr 1
        rw [Finset.sum_eq_single a₁]
        · simp only [↓reduceIte, one_mul, hblock]
        · intro x _ hx; simp [Ne.symm hx]
        · intro h; exact absurd (Finset.mem_univ _) h
      · intro x _ hx; simp [Ne.symm hx]
      · intro h; exact absurd (Finset.mem_univ _) h
    have hact_eq : withReference (assistedChannel U' (gibbsState β Hbath) η) ρ =
        W * withReference (assistedChannel U (gibbsState β Hbath) η) ρ' * Wᴴ := by
      have hf : assistedChannel U' (gibbsState β Hbath) η =
          fun X => Q * assistedChannel U (gibbsState β Hbath) η (Qᴴ * X * Q) * Qᴴ :=
        funext hassist
      rw [hf]
      exact hwithRef_conj _
    have htgt_eq : withReference target ρ =
        W * withReference (fun X => Qᴴ * target (Q * X * Qᴴ) * Q) ρ' * Wᴴ := by
      have hf : target =
          fun X => Q * (Qᴴ * target (Q * (Qᴴ * X * Q) * Qᴴ) * Q) * Qᴴ := by
        funext X
        have hX : Q * (Qᴴ * X * Q) * Qᴴ = X := by
          calc Q * (Qᴴ * X * Q) * Qᴴ = (Q * Qᴴ) * X * (Q * Qᴴ) := by simp only [Matrix.mul_assoc]
            _ = X := by rw [unitary_mul_conjTranspose hQ, Matrix.one_mul, Matrix.mul_one]
        rw [hX]
        symm
        calc Q * (Qᴴ * target X * Q) * Qᴴ = (Q * Qᴴ) * target X * (Q * Qᴴ) := by
              simp only [Matrix.mul_assoc]
          _ = target X := by rw [unitary_mul_conjTranspose hQ, Matrix.one_mul, Matrix.mul_one]
      have h1 := hwithRef_conj (fun X => Qᴴ * target (Q * X * Qᴴ) * Q)
      rwa [← hf] at h1
    obtain ⟨P, Qs, hP, hQs, hPP, hQQ, hsqrt⟩ := hErr r' ρ' hρ'
    refine ⟨W * P * Wᴴ, W * Qs * Wᴴ, posSemidef_conj_unitary hP, posSemidef_conj_unitary hQs,
      ?_, ?_, ?_⟩
    · calc (W * P * Wᴴ) * (W * P * Wᴴ) = W * P * (Wᴴ * W) * P * Wᴴ := by
            simp only [Matrix.mul_assoc]
        _ = W * (P * P) * Wᴴ := by rw [hW_h, Matrix.mul_one]; simp only [Matrix.mul_assoc]
        _ = withReference (assistedChannel U' (gibbsState β Hbath) η) ρ := by rw [hPP, hact_eq]
    · calc (W * Qs * Wᴴ) * (W * Qs * Wᴴ) = W * Qs * (Wᴴ * W) * Qs * Wᴴ := by
            simp only [Matrix.mul_assoc]
        _ = W * (Qs * Qs) * Wᴴ := by rw [hW_h, Matrix.mul_one]; simp only [Matrix.mul_assoc]
        _ = W * (P * withReference (fun X => Qᴴ * target (Q * X * Qᴴ) * Q) ρ' * P) * Wᴴ := by
            rw [hQQ]
        _ = (W * P * Wᴴ) * withReference target ρ * (W * P * Wᴴ) := by
            rw [htgt_eq]
            simp only [Matrix.mul_assoc]
            rw [← Matrix.mul_assoc Wᴴ W, hW_h, Matrix.one_mul]
            rw [← Matrix.mul_assoc Wᴴ W, hW_h, Matrix.one_mul]
    · have htr : (W * Qs * Wᴴ).trace = Qs.trace := by
        rw [Matrix.trace_mul_cycle, hW_h, Matrix.one_mul]
      rw [htr]
      exact hsqrt
  exact ⟨b, r, Hbath, Hresource, η, U', hHb, hHr, hη, hU', hComm', hErr', hQFI⟩

/-- Under `HasFirstMomentMatch H K`, rotate the Kraus operators by the eigenbasis of `X` so
that `X` becomes diagonal with real eigenvalues `ν`. -/
private lemma kraus_diagonalize_X {s k : ℕ}
    (H : Op (Fin (s + 1))) (K : Fin (k + 1) → Op (Fin (s + 1)))
    (hTP : IsTracePreserving K) (hFMM : HasFirstMomentMatch H K) :
    ∃ (K' : Fin (k + 1) → Op (Fin (s + 1))) (ν : Fin (k + 1) → ℝ),
      krausChannel K' = krausChannel K ∧
      IsTracePreserving K' ∧
      (∑ r, (K' r)ᴴ * H * K' r) + (∑ r, (ν r : ℂ) • ((K' r)ᴴ * K' r)) = H := by
  obtain ⟨X, hX, hXeq⟩ := hFMM
  obtain ⟨Q, ν, hQ, hXdiag⟩ := exists_unitary_diagonal_of_isHermitian hX
  let K' : Fin (k + 1) → Op (Fin (s + 1)) := fun r => ∑ i, star (Q i r) • K i
  have hQ_orth : ∀ i j : Fin (k + 1), ∑ r, Q i r * star (Q j r) = if i = j then 1 else 0 := by
    intro i j
    have h := congrArg (fun M => M i j) (unitary_mul_conjTranspose hQ)
    simpa [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.one_apply] using h
  have hQ_X : ∀ i j : Fin (k + 1),
      ∑ r, (ν r : ℂ) * (Q i r * star (Q j r)) = X i j := by
    intro i j
    have h := congrArg (fun M => M i j) hXdiag
    rw [h, Matrix.mul_apply]
    simp only [Matrix.mul_diagonal, Matrix.conjTranspose_apply]
    refine Finset.sum_congr rfl fun r _ => by ring
  have hchan : krausChannel K' = krausChannel K := by
    funext ρ
    unfold krausChannel
    have hexp : ∀ r, K' r * ρ * (K' r)ᴴ =
        ∑ i, ∑ j, (star (Q i r) * Q j r) • (K i * ρ * (K j)ᴴ) := by
      intro r
      simp only [K', Matrix.conjTranspose_sum, Matrix.conjTranspose_smul, star_star,
        Finset.sum_mul, Finset.mul_sum, Matrix.smul_mul, Matrix.mul_smul, smul_smul]
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => ?_
      rw [mul_comm]
    simp_rw [hexp]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [Finset.sum_comm]
    have hinner : ∀ j, ∑ r, (star (Q i r) * Q j r) • (K i * ρ * (K j)ᴴ) =
        (if j = i then (1 : ℂ) else 0) • (K i * ρ * (K j)ᴴ) := by
      intro j
      rw [← Finset.sum_smul]
      congr 1
      calc ∑ r, star (Q i r) * Q j r = ∑ r, Q j r * star (Q i r) :=
            Finset.sum_congr rfl fun r _ => mul_comm _ _
        _ = if j = i then 1 else 0 := hQ_orth j i
    simp_rw [hinner]
    rw [Finset.sum_eq_single i]
    · simp
    · intro j _ hj; simp [hj]
    · intro h; exact absurd (Finset.mem_univ _) h
  have hQuad : ∀ A : Op (Fin (s + 1)),
      ∑ r, (K' r)ᴴ * A * K' r = ∑ i, (K i)ᴴ * A * K i := by
    intro A
    have hexp : ∀ r, (K' r)ᴴ * A * K' r =
        ∑ i, ∑ j, (Q i r * star (Q j r)) • ((K i)ᴴ * A * K j) := by
      intro r
      simp only [K', Matrix.conjTranspose_sum, Matrix.conjTranspose_smul, star_star,
        Finset.sum_mul, Finset.mul_sum, Matrix.smul_mul, Matrix.mul_smul, smul_smul]
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => ?_
      rw [mul_comm]
    simp_rw [hexp]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [Finset.sum_comm]
    have hinner : ∀ j, ∑ r, (Q i r * star (Q j r)) • ((K i)ᴴ * A * K j) =
        (if i = j then (1 : ℂ) else 0) • ((K i)ᴴ * A * K j) := by
      intro j
      rw [← Finset.sum_smul, hQ_orth i j]
    simp_rw [hinner]
    rw [Finset.sum_eq_single i]
    · simp
    · intro j _ hj; simp [Ne.symm hj]
    · intro h; exact absurd (Finset.mem_univ _) h
  have hTP' : IsTracePreserving K' := by
    unfold IsTracePreserving
    have h1 := hQuad 1
    simp only [Matrix.mul_one] at h1
    exact h1.trans hTP
  have hXterm : ∑ r, (ν r : ℂ) • ((K' r)ᴴ * K' r) =
      ∑ i, ∑ j, X i j • ((K i)ᴴ * K j) := by
    have hexp : ∀ r, (ν r : ℂ) • ((K' r)ᴴ * K' r) =
        ∑ i, ∑ j, ((ν r : ℂ) * (Q i r * star (Q j r))) • ((K i)ᴴ * K j) := by
      intro r
      simp only [K', Matrix.conjTranspose_sum, Matrix.conjTranspose_smul, star_star,
        Finset.sum_mul, Finset.mul_sum, Matrix.smul_mul, Matrix.mul_smul,
        Finset.smul_sum, smul_smul]
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => ?_
      congr 1; ring
    simp_rw [hexp]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun j _ => ?_
    rw [← Finset.sum_smul, hQ_X i j]
  refine ⟨K', ν, hchan, hTP', ?_⟩
  rw [hQuad H, hXterm, hXeq]

/-- Extend any Stinespring isometry `V : (Fin (s+1) × Fin (k+2)) → Fin (s+1)` to a unitary
`W` on `Fin (s+1) × Fin (k+2)` matching `V` on the columns `(a, Fin.last (k+1))`. -/
private lemma exists_unitary_extending_isometry {s k : ℕ}
    (V : Matrix (Fin (s + 1) × Fin (k + 2)) (Fin (s + 1)) ℂ) (hV : Vᴴ * V = 1) :
    ∃ W : Op (Fin (s + 1) × Fin (k + 2)),
      W ∈ unitary (Op (Fin (s + 1) × Fin (k + 2))) ∧
      ∀ p a, W p (a, Fin.last (k + 1)) = V p a := by
  let P : Fin (s + 1) × Fin (k + 2) → Prop := fun q => q.2 = Fin.last (k + 1)
  let v : {q : Fin (s + 1) × Fin (k + 2) // P q} →
      EuclideanSpace ℂ (Fin (s + 1) × Fin (k + 2)) :=
    fun q => WithLp.toLp 2 (fun p => V p q.1.1)
  have hv : Orthonormal ℂ v := by
    rw [orthonormal_iff_ite]
    intro q₁ q₂
    rw [EuclideanSpace.inner_eq_star_dotProduct]
    have hVV := congrArg (fun M => M q₁.1.1 q₂.1.1) hV
    simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.one_apply] at hVV
    have hdot : (v q₂).ofLp ⬝ᵥ star (v q₁).ofLp =
        ∑ p : Fin (s + 1) × Fin (k + 2), star (V p q₁.1.1) * V p q₂.1.1 := by
      simp only [v, dotProduct, Pi.star_apply]
      exact Finset.sum_congr rfl fun p _ => mul_comm _ _
    rw [hdot, hVV]
    have hiff : q₁.1.1 = q₂.1.1 ↔ q₁ = q₂ := by
      constructor
      · intro h
        apply Subtype.ext
        exact Prod.ext h (q₁.2.trans q₂.2.symm)
      · intro h; rw [h]
    by_cases h : q₁ = q₂
    · simp [h]
    · have hne : q₁.1.1 ≠ q₂.1.1 := fun heq => h (hiff.mp heq)
      simp [h, hne]
  obtain ⟨w, hw, hw_ext⟩ := exists_orthonormal_extension (le_refl _) P v hv
  let W : Op (Fin (s + 1) × Fin (k + 2)) := Matrix.of fun p q => (w q).ofLp p
  have hWW : Wᴴ * W = 1 := by
    ext q₁ q₂
    have horth := (orthonormal_iff_ite.mp hw) q₁ q₂
    rw [EuclideanSpace.inner_eq_star_dotProduct] at horth
    simp only [W, Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.one_apply,
      Matrix.of_apply, dotProduct, Pi.star_apply] at horth ⊢
    convert horth using 1
    exact Finset.sum_congr rfl fun p _ => mul_comm _ _
  refine ⟨W, ⟨hWW, mul_eq_one_comm.mp hWW⟩, ?_⟩
  intro p a
  have h := hw_ext (a, Fin.last (k + 1)) rfl
  simp [W, h, v]

/-- Canonical padded Stinespring isometry for `K` on `Fin (s + 1) × Fin (k + 2)`, leaving
index `Fin.last (k + 1)` unused (so it serves as a zero-energy initial ancilla state). -/
private def paddedStinespring {s k : ℕ}
    (K : Fin (k + 1) → Op (Fin (s + 1))) :
    Matrix (Fin (s + 1) × Fin (k + 2)) (Fin (s + 1)) ℂ :=
  Matrix.of fun (a', i') a => if h : i'.1 < k + 1 then K ⟨i'.1, h⟩ a' a else 0

private lemma paddedStinespring_isometry {s k : ℕ}
    (K : Fin (k + 1) → Op (Fin (s + 1))) (hTP : IsTracePreserving K) :
    (paddedStinespring K)ᴴ * paddedStinespring K = 1 := by
  ext a₁ a₂
  simp only [paddedStinespring, Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.of_apply,
    Fintype.sum_prod_type]
  have hsum : ∀ a' : Fin (s + 1),
      ∑ i' : Fin (k + 2),
        star (if h : i'.1 < k + 1 then K ⟨i'.1, h⟩ a' a₁ else 0) *
          (if h : i'.1 < k + 1 then K ⟨i'.1, h⟩ a' a₂ else 0) =
      ∑ r : Fin (k + 1), star (K r a' a₁) * K r a' a₂ := by
    intro a'
    rw [Fin.sum_univ_castSucc]
    simp only [Fin.val_castSucc, Fin.val_last, lt_self_iff_false, ↓reduceDIte,
      star_zero, mul_zero, add_zero]
    refine Finset.sum_congr rfl fun r _ => by simp [r.isLt]
  simp_rw [hsum]
  rw [Finset.sum_comm]
  have h := congrArg (fun M => M a₁ a₂) hTP
  simpa [Matrix.sum_apply, Matrix.mul_apply, Matrix.conjTranspose_apply] using h

private lemma paddedStinespring_channel {s k : ℕ}
    (K : Fin (k + 1) → Op (Fin (s + 1))) (ρ : Op (Fin (s + 1))) :
    krausChannel K ρ = partialTraceRight (paddedStinespring K * ρ * (paddedStinespring K)ᴴ) := by
  ext a₁ a₂
  simp only [krausChannel, partialTraceRight, paddedStinespring, Matrix.of_apply,
    Matrix.sum_apply, Matrix.mul_apply, Matrix.conjTranspose_apply]
  conv_rhs => rw [Fin.sum_univ_castSucc]
  simp only [Fin.val_castSucc, Fin.val_last, lt_self_iff_false, ↓reduceDIte,
    star_zero, mul_zero, Finset.sum_const_zero, add_zero]
  refine Finset.sum_congr rfl fun r _ => by simp [r.isLt]

/-! #### Section 3B: Stiefel-tangent isometry family and quartic bump 1D bounds -/

private lemma two_sub_two_div_sqrt_le (u₁ u₂ : ℝ) :
    2 - 2 * (1 + u₁ * u₂) / (Real.sqrt (1 + u₁ ^ 2) * Real.sqrt (1 + u₂ ^ 2)) ≤
      (u₁ - u₂) ^ 2 := by
  set P : ℝ := Real.sqrt (1 + u₁ ^ 2) * Real.sqrt (1 + u₂ ^ 2)
  set Q : ℝ := 1 + u₁ * u₂
  have h1 : 1 ≤ Real.sqrt (1 + u₁ ^ 2) := Real.one_le_sqrt.mpr (by nlinarith)
  have h2 : 1 ≤ Real.sqrt (1 + u₂ ^ 2) := Real.one_le_sqrt.mpr (by nlinarith)
  have hP1 : 1 ≤ P := by nlinarith
  have hPpos : 0 < P := by linarith
  have hPsq : P ^ 2 = (1 + u₁ ^ 2) * (1 + u₂ ^ 2) := by
    simp only [P, mul_pow, Real.sq_sqrt (by nlinarith : 0 ≤ 1 + u₁ ^ 2),
      Real.sq_sqrt (by nlinarith : 0 ≤ 1 + u₂ ^ 2)]
  have hPQ : P ^ 2 - Q ^ 2 = (u₁ - u₂) ^ 2 := by rw [hPsq]; simp only [Q]; ring
  have hPgeQ : Q ≤ P := by nlinarith [sq_nonneg (u₁ - u₂)]
  have hPgeR : 1 - u₁ * u₂ ≤ P := by
    have hR : P ^ 2 - (1 - u₁ * u₂) ^ 2 = (u₁ + u₂) ^ 2 := by rw [hPsq]; ring
    nlinarith [sq_nonneg (u₁ + u₂)]
  have hsum2 : 2 ≤ P + Q := by simp only [Q]; linarith
  have hnum : 2 * (P - Q) ≤ (u₁ - u₂) ^ 2 * P := by
    have hstep1 : 2 * (P - Q) ≤ (P + Q) * (P - Q) := by nlinarith
    have hstep2 : (P + Q) * (P - Q) = (u₁ - u₂) ^ 2 := by linarith
    have hstep3 : (u₁ - u₂) ^ 2 ≤ (u₁ - u₂) ^ 2 * P := by nlinarith [sq_nonneg (u₁ - u₂)]
    linarith
  have hrew : 2 - 2 * Q / P = 2 * (P - Q) / P := by field_simp [hPpos.ne']
  rw [hrew, div_le_iff₀ hPpos]
  exact hnum

private lemma sqrt_one_add_sub_one_sq_le {u : ℝ} (hu : 0 ≤ u) :
    (Real.sqrt (1 + u) - 1) ^ 2 ≤ u ^ 2 / 4 := by
  have hge1 : 1 ≤ Real.sqrt (1 + u) := Real.one_le_sqrt.mpr (by linarith)
  have hle : Real.sqrt (1 + u) ≤ 1 + u / 2 := by
    rw [Real.sqrt_le_left (by linarith)]
    nlinarith
  have hdiff_nn : 0 ≤ Real.sqrt (1 + u) - 1 := by linarith
  have hdiff_le : Real.sqrt (1 + u) - 1 ≤ u / 2 := by linarith
  nlinarith

/-- Given an isometry `V` and a tangent matrix `M` orthogonal to `V` (`Vᴴ * M = 0`), construct
a smooth exact isometry curve `V_fam : ℝ → ...` with `V_fam 0 = V`, global Lipschitz bound
`frobNorm M`, and quadratic Taylor remainder `(1/2) * frobSq M * t^2`. -/
private lemma stiefel_iso_family {s k : ℕ}
    (V M : Matrix (Fin (s + 1) × Fin (k + 2)) (Fin (s + 1)) ℂ)
    (hV : Vᴴ * V = 1) (hVM : Vᴴ * M = 0) :
    ∃ V_fam : ℝ → Matrix (Fin (s + 1) × Fin (k + 2)) (Fin (s + 1)) ℂ,
      (∀ t, (V_fam t)ᴴ * V_fam t = 1) ∧
      V_fam 0 = V ∧
      (∀ t₁ t₂, frobNorm (V_fam t₂ - V_fam t₁) ≤ frobNorm M * |t₂ - t₁|) ∧
      (∀ t, frobNorm (V_fam t - (V + (t : ℂ) • M)) ≤ (1 / 2) * frobSq M * t ^ 2) := by
  have hMV : Mᴴ * V = 0 := by
    have h := congrArg Matrix.conjTranspose hVM
    simpa [Matrix.conjTranspose_mul] using h
  obtain ⟨Q, α, hQ, hα_nn, hA_diag⟩ :=
    exists_unitary_diagonal_of_posSemidef (Matrix.posSemidef_conjTranspose_mul_self M)
  have hQQ_h : Qᴴ * Q = 1 := unitary_conjTranspose_mul hQ
  have hQQ_r : Q * Qᴴ = 1 := unitary_mul_conjTranspose hQ
  have hα_sum : ∑ c : Fin (s + 1), α c = frobSq M := by
    have htr : (Mᴴ * M).trace = ∑ c : Fin (s + 1), (α c : ℂ) := by
      rw [hA_diag, Matrix.trace_mul_cycle, hQQ_h, Matrix.one_mul, Matrix.trace_diagonal]
    rw [frobSq_eq_trace_conjTranspose_mul, htr, Complex.re_sum]
    simp
  let dFun : ℝ → Fin (s + 1) → ℝ := fun t c => (Real.sqrt (1 + t ^ 2 * α c))⁻¹
  let D : ℝ → Op (Fin (s + 1)) := fun t => Matrix.diagonal (fun c => (dFun t c : ℂ))
  let V_fam : ℝ → Matrix (Fin (s + 1) × Fin (k + 2)) (Fin (s + 1)) ℂ :=
    fun t => (V + (t : ℂ) • M) * Q * D t * Qᴴ
  have hD_herm : ∀ t, (D t)ᴴ = D t := by
    intro t
    ext a b
    by_cases h : a = b
    · subst h; simp [D]
    · simp [D, h, Ne.symm h]
  have hcross : ∀ t₁ t₂ : ℝ,
      Qᴴ * ((V + (t₂ : ℂ) • M)ᴴ * (V + (t₁ : ℂ) • M)) * Q =
      Matrix.diagonal (fun c => ((1 + t₁ * t₂ * α c : ℝ) : ℂ)) := by
    intro t₁ t₂
    have hinner : (V + (t₂ : ℂ) • M)ᴴ * (V + (t₁ : ℂ) • M) =
        1 + ((t₁ * t₂ : ℝ) : ℂ) • (Mᴴ * M) := by
      simp only [Matrix.conjTranspose_add, Matrix.conjTranspose_smul, Complex.star_def,
        Complex.conj_ofReal, Matrix.add_mul, Matrix.mul_add, Matrix.smul_mul, Matrix.mul_smul,
        smul_smul, hV, hVM, hMV, smul_zero, add_zero, zero_add]
      congr 1; congr 1
      push_cast; ring
    rw [hinner, Matrix.mul_add, Matrix.add_mul, Matrix.mul_one, hQQ_h,
      Matrix.mul_smul, Matrix.smul_mul, hA_diag]
    have hQMQ : Qᴴ * (Q * Matrix.diagonal (fun c => (α c : ℂ)) * Qᴴ) * Q =
        Matrix.diagonal (fun c => (α c : ℂ)) := by
      calc Qᴴ * (Q * Matrix.diagonal (fun c => (α c : ℂ)) * Qᴴ) * Q
          = (Qᴴ * Q) * Matrix.diagonal (fun c => (α c : ℂ)) * (Qᴴ * Q) := by
            simp only [Matrix.mul_assoc]
        _ = Matrix.diagonal (fun c => (α c : ℂ)) := by
            rw [hQQ_h, Matrix.one_mul, Matrix.mul_one]
    rw [hQMQ]
    ext a b
    by_cases h : a = b
    · subst h; simp [Complex.ofReal_add, Complex.ofReal_mul]
    · simp [h]
  have hV_gram : ∀ t₁ t₂ : ℝ,
      (V_fam t₂)ᴴ * V_fam t₁ =
      Q * Matrix.diagonal (fun c =>
        ((dFun t₂ c * (1 + t₁ * t₂ * α c) * dFun t₁ c : ℝ) : ℂ)) * Qᴴ := by
    intro t₁ t₂
    calc (V_fam t₂)ᴴ * V_fam t₁
        = Q * (D t₂)ᴴ * (Qᴴ * ((V + (t₂ : ℂ) • M)ᴴ * (V + (t₁ : ℂ) • M)) * Q) * D t₁ * Qᴴ := by
          simp only [V_fam, Matrix.conjTranspose_mul, Matrix.conjTranspose_conjTranspose,
            Matrix.mul_assoc]
      _ = Q * (D t₂ * Matrix.diagonal (fun c => ((1 + t₁ * t₂ * α c : ℝ) : ℂ)) * D t₁) * Qᴴ := by
          rw [hD_herm t₂, hcross t₁ t₂]; simp only [Matrix.mul_assoc]
      _ = Q * Matrix.diagonal (fun c =>
            ((dFun t₂ c * (1 + t₁ * t₂ * α c) * dFun t₁ c : ℝ) : ℂ)) * Qᴴ := by
          simp only [D, Matrix.diagonal_mul_diagonal]
          congr 2; ext a b
          by_cases h : a = b
          · subst h; simp [Complex.ofReal_mul]
          · simp [h]
  have hV_iso : ∀ t, (V_fam t)ᴴ * V_fam t = 1 := by
    intro t
    rw [hV_gram t t]
    have hdiag1 : Matrix.diagonal (fun c =>
        ((dFun t c * (1 + t * t * α c) * dFun t c : ℝ) : ℂ)) = 1 := by
      ext a b
      by_cases h : a = b
      · subst h
        simp only [Matrix.diagonal_apply_eq, Matrix.one_apply_eq, dFun]
        have hpos : 0 < 1 + t ^ 2 * α a := by nlinarith [hα_nn a]
        have hsq : Real.sqrt (1 + t ^ 2 * α a) * Real.sqrt (1 + t ^ 2 * α a) =
            1 + t ^ 2 * α a := Real.mul_self_sqrt hpos.le
        have hne : Real.sqrt (1 + t ^ 2 * α a) ≠ 0 := (Real.sqrt_pos.mpr hpos).ne'
        have hval : (Real.sqrt (1 + t ^ 2 * α a))⁻¹ * (1 + t * t * α a) *
            (Real.sqrt (1 + t ^ 2 * α a))⁻¹ = 1 := by
          have hsq' : 1 + t * t * α a = Real.sqrt (1 + t ^ 2 * α a) *
              Real.sqrt (1 + t ^ 2 * α a) := by rw [hsq]; ring
          rw [hsq']
          field_simp [hne]
        rw [hval, Complex.ofReal_one]
      · simp [h]
    rw [hdiag1, Matrix.mul_one, hQQ_r]
  have hV0 : V_fam 0 = V := by
    have hD0 : D 0 = 1 := by
      ext a b
      by_cases h : a = b
      · subst h; simp [D, dFun]
      · simp [D, h]
    simp only [V_fam, Complex.ofReal_zero, zero_smul, add_zero, hD0, Matrix.mul_one]
    rw [Matrix.mul_assoc, hQQ_r, Matrix.mul_one]
  have hLip : ∀ t₁ t₂ : ℝ, frobNorm (V_fam t₂ - V_fam t₁) ≤ frobNorm M * |t₂ - t₁| := by
    intro t₁ t₂
    have hsq : frobSq (V_fam t₂ - V_fam t₁) ≤ (frobNorm M * |t₂ - t₁|) ^ 2 := by
      rw [frobSq_sub]
      have hf1 : frobSq (V_fam t₁) = ∑ _c : Fin (s + 1), (1 : ℝ) := by
        rw [frobSq_eq_trace_conjTranspose_mul, hV_iso t₁, Matrix.trace_one]; simp
      have hf2 : frobSq (V_fam t₂) = ∑ _c : Fin (s + 1), (1 : ℝ) := by
        rw [frobSq_eq_trace_conjTranspose_mul, hV_iso t₂, Matrix.trace_one]; simp
      have htr : ((V_fam t₂)ᴴ * V_fam t₁).trace.re =
          ∑ c : Fin (s + 1),
            (1 + t₁ * t₂ * α c) /
              (Real.sqrt (1 + t₁ ^ 2 * α c) * Real.sqrt (1 + t₂ ^ 2 * α c)) := by
        rw [hV_gram t₁ t₂, Matrix.trace_mul_cycle, hQQ_h, Matrix.one_mul, Matrix.trace_diagonal,
          Complex.re_sum]
        refine Finset.sum_congr rfl fun c _ => ?_
        simp only [Complex.ofReal_re, dFun]
        ring
      rw [hf1, hf2, htr]
      have hcomb : (∑ _c : Fin (s + 1), (1 : ℝ)) + (∑ _c : Fin (s + 1), (1 : ℝ)) -
          2 * ∑ c : Fin (s + 1),
            (1 + t₁ * t₂ * α c) /
              (Real.sqrt (1 + t₁ ^ 2 * α c) * Real.sqrt (1 + t₂ ^ 2 * α c)) =
          ∑ c : Fin (s + 1),
            (2 - 2 * (1 + (t₁ * Real.sqrt (α c)) * (t₂ * Real.sqrt (α c))) /
              (Real.sqrt (1 + (t₁ * Real.sqrt (α c)) ^ 2) *
                Real.sqrt (1 + (t₂ * Real.sqrt (α c)) ^ 2))) := by
        rw [Finset.mul_sum, ← Finset.sum_add_distrib, ← Finset.sum_sub_distrib]
        refine Finset.sum_congr rfl fun c _ => ?_
        have hsqα : Real.sqrt (α c) ^ 2 = α c := Real.sq_sqrt (hα_nn c)
        have h1 : (t₁ * Real.sqrt (α c)) * (t₂ * Real.sqrt (α c)) = t₁ * t₂ * α c := by
          calc (t₁ * Real.sqrt (α c)) * (t₂ * Real.sqrt (α c))
              = t₁ * t₂ * Real.sqrt (α c) ^ 2 := by ring
            _ = t₁ * t₂ * α c := by rw [hsqα]
        have h2 : (t₁ * Real.sqrt (α c)) ^ 2 = t₁ ^ 2 * α c := by
          rw [mul_pow, hsqα]
        have h3 : (t₂ * Real.sqrt (α c)) ^ 2 = t₂ ^ 2 * α c := by
          rw [mul_pow, hsqα]
        rw [h1, h2, h3]; ring
      rw [hcomb]
      calc ∑ c : Fin (s + 1),
            (2 - 2 * (1 + (t₁ * Real.sqrt (α c)) * (t₂ * Real.sqrt (α c))) /
              (Real.sqrt (1 + (t₁ * Real.sqrt (α c)) ^ 2) *
                Real.sqrt (1 + (t₂ * Real.sqrt (α c)) ^ 2)))
          ≤ ∑ c : Fin (s + 1), (t₁ * Real.sqrt (α c) - t₂ * Real.sqrt (α c)) ^ 2 :=
            Finset.sum_le_sum fun c _ => two_sub_two_div_sqrt_le _ _
        _ = (t₂ - t₁) ^ 2 * ∑ c : Fin (s + 1), α c := by
            rw [Finset.mul_sum]
            refine Finset.sum_congr rfl fun c _ => ?_
            have hsqα : Real.sqrt (α c) ^ 2 = α c := Real.sq_sqrt (hα_nn c)
            calc (t₁ * Real.sqrt (α c) - t₂ * Real.sqrt (α c)) ^ 2
                = (t₂ - t₁) ^ 2 * Real.sqrt (α c) ^ 2 := by ring
              _ = (t₂ - t₁) ^ 2 * α c := by rw [hsqα]
        _ = (frobNorm M * |t₂ - t₁|) ^ 2 := by
            rw [hα_sum, mul_pow, frobNorm_sq, sq_abs]; ring
    calc frobNorm (V_fam t₂ - V_fam t₁)
        = Real.sqrt (frobSq (V_fam t₂ - V_fam t₁)) := rfl
      _ ≤ Real.sqrt ((frobNorm M * |t₂ - t₁|) ^ 2) := Real.sqrt_le_sqrt hsq
      _ = frobNorm M * |t₂ - t₁| :=
          Real.sqrt_sq (mul_nonneg (frobNorm_nonneg _) (abs_nonneg _))
  have hQuad : ∀ t : ℝ, frobNorm (V_fam t - (V + (t : ℂ) • M)) ≤ (1 / 2) * frobSq M * t ^ 2 := by
    intro t
    let E_t : Op (Fin (s + 1)) := Matrix.diagonal (fun c => ((dFun t c - 1 : ℝ) : ℂ))
    have hE_herm : E_tᴴ = E_t := by
      ext a b
      by_cases h : a = b
      · subst h; simp [E_t]
      · simp [E_t, h, Ne.symm h]
    have hdiff_eq : V_fam t - (V + (t : ℂ) • M) = (V + (t : ℂ) • M) * Q * E_t * Qᴴ := by
      have hE : E_t = D t - 1 := by
        ext a b
        by_cases h : a = b
        · subst h; simp [E_t, D]
        · simp [E_t, D, h]
      rw [hE, Matrix.mul_sub, Matrix.sub_mul, Matrix.mul_one]
      have h1 : (V + (t : ℂ) • M) * Q * Qᴴ = V + (t : ℂ) • M := by
        rw [Matrix.mul_assoc, hQQ_r, Matrix.mul_one]
      rw [h1]
    have hsq : frobSq (V_fam t - (V + (t : ℂ) • M)) ≤ ((1 / 2) * frobSq M * t ^ 2) ^ 2 := by
      rw [hdiff_eq]
      have hQiso : Qᴴ * (Qᴴ)ᴴ = 1 := by simpa using hQQ_h
      rw [frobSq_mul_isometry_right hQiso, frobSq_eq_trace_conjTranspose_mul]
      have hprod : ((V + (t : ℂ) • M) * Q * E_t)ᴴ * ((V + (t : ℂ) • M) * Q * E_t) =
          E_t * Matrix.diagonal (fun c => ((1 + t * t * α c : ℝ) : ℂ)) * E_t := by
        calc ((V + (t : ℂ) • M) * Q * E_t)ᴴ * ((V + (t : ℂ) • M) * Q * E_t)
            = E_tᴴ * (Qᴴ * ((V + (t : ℂ) • M)ᴴ * (V + (t : ℂ) • M)) * Q) * E_t := by
              simp only [Matrix.conjTranspose_mul, Matrix.mul_assoc]
          _ = E_t * Matrix.diagonal (fun c => ((1 + t * t * α c : ℝ) : ℂ)) * E_t := by
              rw [hE_herm, hcross t t]
      rw [hprod]
      have hdiag_tr :
          (E_t * Matrix.diagonal (fun c => ((1 + t * t * α c : ℝ) : ℂ)) * E_t).trace.re =
          ∑ c : Fin (s + 1), (Real.sqrt (1 + t ^ 2 * α c) - 1) ^ 2 := by
        simp only [E_t, Matrix.diagonal_mul_diagonal, Matrix.trace_diagonal, Complex.re_sum]
        refine Finset.sum_congr rfl fun c _ => ?_
        have hpos : 0 < 1 + t ^ 2 * α c := by nlinarith [hα_nn c]
        have hsq' : Real.sqrt (1 + t ^ 2 * α c) ^ 2 = 1 + t ^ 2 * α c :=
          Real.sq_sqrt hpos.le
        have hne : Real.sqrt (1 + t ^ 2 * α c) ≠ 0 := (Real.sqrt_pos.mpr hpos).ne'
        have hre : (((dFun t c - 1 : ℝ) : ℂ) * ((1 + t * t * α c : ℝ) : ℂ) *
            ((dFun t c - 1 : ℝ) : ℂ)).re =
            (dFun t c - 1) ^ 2 * (1 + t ^ 2 * α c) := by
          simp only [← Complex.ofReal_mul, Complex.ofReal_re]; ring
        rw [hre]
        simp only [dFun]
        set rc : ℝ := Real.sqrt (1 + t ^ 2 * α c)
        have hrc_sq : rc ^ 2 = 1 + t ^ 2 * α c := hsq'
        have hrc_ne : rc ≠ 0 := hne
        rw [← hrc_sq]
        field_simp [hrc_ne]
        ring
      rw [hdiag_tr]
      calc ∑ c : Fin (s + 1), (Real.sqrt (1 + t ^ 2 * α c) - 1) ^ 2
          ≤ ∑ c : Fin (s + 1), (t ^ 2 * α c) ^ 2 / 4 :=
            Finset.sum_le_sum fun c _ => sqrt_one_add_sub_one_sq_le (by nlinarith [hα_nn c])
        _ = (t ^ 4 / 4) * ∑ c : Fin (s + 1), α c ^ 2 := by
            rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun c _ => by ring
        _ ≤ (t ^ 4 / 4) * (∑ c : Fin (s + 1), α c) ^ 2 := by
            refine mul_le_mul_of_nonneg_left ?_ (by positivity)
            have hle : ∑ c : Fin (s + 1), α c ^ 2 ≤
                ∑ c : Fin (s + 1), α c * ∑ c' : Fin (s + 1), α c' := by
              refine Finset.sum_le_sum fun c _ => ?_
              have hmem : α c ≤ ∑ c' : Fin (s + 1), α c' :=
                Finset.single_le_sum (fun c' _ => hα_nn c') (Finset.mem_univ c)
              nlinarith [hα_nn c]
            rw [← Finset.sum_mul, ← sq] at hle
            exact hle
        _ = ((1 / 2) * frobSq M * t ^ 2) ^ 2 := by rw [hα_sum]; ring
    calc frobNorm (V_fam t - (V + (t : ℂ) • M))
        = Real.sqrt (frobSq (V_fam t - (V + (t : ℂ) • M))) := rfl
      _ ≤ Real.sqrt (((1 / 2) * frobSq M * t ^ 2) ^ 2) := Real.sqrt_le_sqrt hsq
      _ = (1 / 2) * frobSq M * t ^ 2 :=
          Real.sqrt_sq (by have := frobSq_nonneg M; positivity)
  exact ⟨V_fam, hV_iso, hV0, hLip, hQuad⟩

/-- Compactly supported quartic bump `(1 - x^2)^2` on `(-1, 1)`, zero outside. -/
private def bump (x : ℝ) : ℝ := if |x| < 1 then (1 - x ^ 2) ^ 2 else 0

/-- First-order matching tangent parameter `4 x / (σ (1 - x^2))` on `(-1, 1)`, zero outside. -/
private def tParam (σ x : ℝ) : ℝ := if |x| < 1 then 4 * x / (σ * (1 - x ^ 2)) else 0

private lemma bump_nonneg (x : ℝ) : 0 ≤ bump x := by
  unfold bump; split_ifs <;> positivity

private lemma bump_le_one (x : ℝ) : bump x ≤ 1 := by
  unfold bump
  split_ifs with h
  · have h1 : 0 ≤ 1 - x ^ 2 := by nlinarith [sq_abs x, abs_nonneg x]
    have h2 : 1 - x ^ 2 ≤ 1 := by nlinarith [sq_nonneg x]
    nlinarith
  · norm_num

private lemma bump_zero : bump 0 = 1 := by
  simp [bump]

private lemma bump_eq_zero_of_one_le {x : ℝ} (h : 1 ≤ |x|) : bump x = 0 := by
  simp [bump, not_lt.mpr h]

private lemma bump_ge_half_of_le_quarter {x : ℝ} (h : |x| ≤ 1 / 4) : 1 / 2 ≤ bump x := by
  have hlt : |x| < 1 := by linarith
  simp only [bump, hlt, ↓reduceIte]
  have hx2 : x ^ 2 ≤ 1 / 16 := by nlinarith [sq_abs x, abs_nonneg x]
  nlinarith

private lemma bump_lipschitz (x y : ℝ) : |bump x - bump y| ≤ 4 * |x - y| := by
  unfold bump
  by_cases hx : |x| < 1 <;> by_cases hy : |y| < 1
  · simp only [hx, hy, ↓reduceIte]
    have hfact : (1 - x ^ 2) ^ 2 - (1 - y ^ 2) ^ 2 = (y - x) * ((y + x) * (2 - x ^ 2 - y ^ 2)) := by
      ring
    rw [hfact, abs_mul, abs_mul, abs_sub_comm y x]
    have h1 : |y + x| ≤ 2 := by linarith [abs_add_le y x]
    have h2 : 0 ≤ 2 - x ^ 2 - y ^ 2 := by nlinarith [sq_abs x, sq_abs y, abs_nonneg x, abs_nonneg y]
    have h3 : 2 - x ^ 2 - y ^ 2 ≤ 2 := by nlinarith [sq_nonneg x, sq_nonneg y]
    have h4 : |2 - x ^ 2 - y ^ 2| ≤ 2 := by rw [abs_of_nonneg h2]; exact h3
    have h5 : |y + x| * |2 - x ^ 2 - y ^ 2| ≤ 4 := by nlinarith [abs_nonneg (y + x)]
    nlinarith [abs_nonneg (x - y)]
  · simp only [hx, hy, ↓reduceIte, sub_zero]
    have hy' : 1 ≤ |y| := not_lt.mp hy
    have hnn : 0 ≤ (1 - x ^ 2) ^ 2 := by positivity
    rw [abs_of_nonneg hnn]
    have h1 : 1 - x ^ 2 = (1 - |x|) * (1 + |x|) := by rw [← sq_abs x]; ring
    have h2 : 0 ≤ 1 - |x| := by linarith
    have h3 : 1 - |x| ≤ 1 := by linarith [abs_nonneg x]
    have h4 : 1 + |x| ≤ 2 := by linarith
    have h4a : 0 ≤ 1 - x ^ 2 := by rw [h1]; nlinarith [abs_nonneg x]
    have h4b : 1 - x ^ 2 ≤ 2 * (1 - |x|) := by rw [h1]; nlinarith
    have h4c : 1 - x ^ 2 ≤ 2 := by linarith
    have h5 : (1 - x ^ 2) ^ 2 ≤ 4 * (1 - |x|) := by nlinarith
    have h6 : 1 - |x| ≤ |y| - |x| := by linarith
    have h7 : |y| - |x| ≤ |x - y| := by
      calc |y| - |x| ≤ |(|y| - |x|)| := le_abs_self _
        _ ≤ |y - x| := abs_abs_sub_abs_le_abs_sub y x
        _ = |x - y| := abs_sub_comm y x
    linarith
  · simp only [hx, hy, ↓reduceIte, zero_sub, abs_neg]
    have hx' : 1 ≤ |x| := not_lt.mp hx
    have hnn : 0 ≤ (1 - y ^ 2) ^ 2 := by positivity
    rw [abs_of_nonneg hnn]
    have h1 : 1 - y ^ 2 = (1 - |y|) * (1 + |y|) := by rw [← sq_abs y]; ring
    have h2 : 0 ≤ 1 - |y| := by linarith
    have h3 : 1 - |y| ≤ 1 := by linarith [abs_nonneg y]
    have h4 : 1 + |y| ≤ 2 := by linarith
    have h4a : 0 ≤ 1 - y ^ 2 := by rw [h1]; nlinarith [abs_nonneg y]
    have h4b : 1 - y ^ 2 ≤ 2 * (1 - |y|) := by rw [h1]; nlinarith
    have h4c : 1 - y ^ 2 ≤ 2 := by linarith
    have h5 : (1 - y ^ 2) ^ 2 ≤ 4 * (1 - |y|) := by nlinarith
    have h6 : 1 - |y| ≤ |x| - |y| := by linarith
    have h7 : |x| - |y| ≤ |x - y| := by
      calc |x| - |y| ≤ |(|x| - |y|)| := le_abs_self _
        _ ≤ |x - y| := abs_abs_sub_abs_le_abs_sub x y
    linarith
  · simp only [hx, hy, ↓reduceIte, sub_self, abs_zero]
    positivity

/-- Every entry of a column-isometry has modulus at most `1`. -/
private lemma entry_norm_le_one_of_isometry {α β : Type} [Fintype α] [Fintype β] [DecidableEq β]
    {V : Matrix α β ℂ} (hV : Vᴴ * V = 1) (p : α) (a : β) : ‖V p a‖ ≤ 1 := by
  have h1 : Complex.normSq (V p a) ≤ 1 := by
    have hdiag := congrArg (fun M => (M a a).re) hV
    simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.one_apply_eq,
      Complex.one_re, Complex.re_sum] at hdiag
    have hsum : ∑ p' : α, Complex.normSq (V p' a) = 1 := by
      rw [← hdiag]
      refine Finset.sum_congr rfl fun p' _ => ?_
      simp [Complex.normSq_apply, Complex.mul_re]
    calc Complex.normSq (V p a) ≤ ∑ p' : α, Complex.normSq (V p' a) :=
          Finset.single_le_sum (f := fun p' => Complex.normSq (V p' a))
            (fun p' _ => Complex.normSq_nonneg _) (Finset.mem_univ p)
      _ = 1 := hsum
  have hsq : ‖V p a‖ ^ 2 ≤ 1 ^ 2 := by
    rw [one_pow, Complex.sq_norm]; exact h1
  nlinarith [norm_nonneg (V p a)]

/-- Entrywise Frobenius norm bound. -/
private lemma entry_norm_le_frobNorm {α β : Type} [Fintype α] [Fintype β]
    (A : Matrix α β ℂ) (p : α) (a : β) : ‖A p a‖ ≤ frobNorm A := by
  have h1 : Complex.normSq (A p a) ≤ frobSq A := by
    unfold frobSq
    calc Complex.normSq (A p a) ≤ ∑ a' : β, Complex.normSq (A p a') :=
          Finset.single_le_sum (fun a' _ => Complex.normSq_nonneg _) (Finset.mem_univ a)
      _ ≤ ∑ p' : α, ∑ a' : β, Complex.normSq (A p' a') :=
          Finset.single_le_sum (fun p' _ => Finset.sum_nonneg fun _ _ => Complex.normSq_nonneg _)
            (Finset.mem_univ p)
  have hsq : ‖A p a‖ ^ 2 ≤ frobNorm A ^ 2 := by
    rw [Complex.sq_norm, frobNorm_sq]; exact h1
  nlinarith [norm_nonneg (A p a), frobNorm_nonneg A]

/-- First-order 1D bump error bound (used for `CoherenceUpperBound 2` with constant `V`). -/
private lemma bump_first_order_bound {s k : ℕ}
    (lam : Fin (s + 1) → ℝ) (nu : Fin (k + 2) → ℝ)
    (V : Matrix (Fin (s + 1) × Fin (k + 2)) (Fin (s + 1)) ℂ) (hV : Vᴴ * V = 1)
    {Δ σ : ℝ} (hΔ : 0 ≤ Δ) (hσ : 0 < σ)
    (hΔ_bound : ∀ a' i' a, |lam a' + nu i' - lam a| ≤ Δ) (q : ℝ) :
    frobNorm (Matrix.of fun (p : Fin (s + 1) × Fin (k + 2)) (a : Fin (s + 1)) =>
      V p a * (bump ((q + lam p.1 + nu p.2 - lam a) / σ) : ℂ) -
      V p a * (bump (q / σ) : ℂ)) ≤
    4 * Real.sqrt (s + 1 : ℝ) * Δ / σ := by
  set D : Matrix (Fin (s + 1) × Fin (k + 2)) (Fin (s + 1)) ℂ :=
    Matrix.of fun p a =>
      V p a * (bump ((q + lam p.1 + nu p.2 - lam a) / σ) : ℂ) -
      V p a * (bump (q / σ) : ℂ)
  have hsq : frobSq D ≤ (4 * Real.sqrt (s + 1 : ℝ) * Δ / σ) ^ 2 := by
    have hVsq : frobSq V = (s + 1 : ℝ) := by
      rw [frobSq_eq_trace_conjTranspose_mul, hV, Matrix.trace_one]; simp
    have hle : frobSq D ≤ (4 * Δ / σ) ^ 2 * frobSq V := by
      unfold frobSq
      rw [Finset.mul_sum]
      refine Finset.sum_le_sum fun p _ => ?_
      rw [Finset.mul_sum]
      refine Finset.sum_le_sum fun a _ => ?_
      have hent : D p a = V p a *
          ((bump ((q + lam p.1 + nu p.2 - lam a) / σ) - bump (q / σ) : ℝ) : ℂ) := by
        simp only [D, Matrix.of_apply, Complex.ofReal_sub]; ring
      rw [hent, map_mul, Complex.normSq_ofReal]
      have hlip : |bump ((q + lam p.1 + nu p.2 - lam a) / σ) - bump (q / σ)| ≤ 4 * Δ / σ := by
        calc |bump ((q + lam p.1 + nu p.2 - lam a) / σ) - bump (q / σ)|
            ≤ 4 * |(q + lam p.1 + nu p.2 - lam a) / σ - q / σ| := bump_lipschitz _ _
          _ = 4 * |(lam p.1 + nu p.2 - lam a) / σ| := by congr 2; ring
          _ = 4 * (|lam p.1 + nu p.2 - lam a| / σ) := by
              rw [abs_div, abs_of_pos hσ]
          _ ≤ 4 * (Δ / σ) := by
              gcongr; exact hΔ_bound p.1 p.2 a
          _ = 4 * Δ / σ := by ring
      have hsq_b : (bump ((q + lam p.1 + nu p.2 - lam a) / σ) - bump (q / σ)) *
          (bump ((q + lam p.1 + nu p.2 - lam a) / σ) - bump (q / σ)) ≤ (4 * Δ / σ) ^ 2 := by
        rw [← sq, ← sq_abs]
        exact pow_le_pow_left₀ (abs_nonneg _) hlip 2
      have hnn := Complex.normSq_nonneg (V p a)
      nlinarith
    rw [hVsq] at hle
    have hrew : (4 * Real.sqrt (s + 1 : ℝ) * Δ / σ) ^ 2 = (4 * Δ / σ) ^ 2 * (s + 1 : ℝ) := by
      rw [div_pow, mul_pow, mul_pow, Real.sq_sqrt (by positivity : (0 : ℝ) ≤ s + 1)]
      ring
    linarith
  calc frobNorm D = Real.sqrt (frobSq D) := rfl
    _ ≤ Real.sqrt ((4 * Real.sqrt (s + 1 : ℝ) * Δ / σ) ^ 2) := Real.sqrt_le_sqrt hsq
    _ = 4 * Real.sqrt (s + 1 : ℝ) * Δ / σ :=
        Real.sqrt_sq (by positivity)

set_option maxHeartbeats 400000 in
/-- Second-order 1D bump + Stiefel-isometry error bound (used for `CoherenceUpperBound 1`). -/
private lemma bump_stiefel_second_order_bound {s k : ℕ}
    (lam : Fin (s + 1) → ℝ) (nu : Fin (k + 2) → ℝ)
    (V M : Matrix (Fin (s + 1) × Fin (k + 2)) (Fin (s + 1)) ℂ)
    (hV : Vᴴ * V = 1)
    (hM_def : ∀ a' i' a, M (a', i') a = ((lam a' + nu i' - lam a : ℝ) : ℂ) * V (a', i') a)
    (V_st : ℝ → Matrix (Fin (s + 1) × Fin (k + 2)) (Fin (s + 1)) ℂ)
    (hV_st_iso : ∀ t, (V_st t)ᴴ * V_st t = 1)
    (hV_st_lip : ∀ t₁ t₂, frobNorm (V_st t₂ - V_st t₁) ≤ frobNorm M * |t₂ - t₁|)
    (hV_st_quad : ∀ t, frobNorm (V_st t - (V + (t : ℂ) • M)) ≤ (1 / 2) * frobSq M * t ^ 2)
    {Δ σ : ℝ} (hΔ1 : 1 ≤ Δ) (hσ : 4 * Δ ≤ σ)
    (hΔ_diff : ∀ a' i' a, |lam a' + nu i' - lam a| ≤ Δ)
    (hΔ_sum : ∀ a' i', |lam a' + nu i'| ≤ Δ) (q : ℝ) :
    frobNorm (Matrix.of fun (p : Fin (s + 1) × Fin (k + 2)) (a : Fin (s + 1)) =>
      V_st (tParam σ ((q + lam p.1 + nu p.2) / σ)) p a *
        (bump ((q + lam p.1 + nu p.2 - lam a) / σ) : ℂ) -
      V p a * (bump (q / σ) : ℂ)) ≤
    Real.sqrt (((s + 1) * (k + 2) * (s + 1) : ℕ) : ℝ) *
      (432 * frobNorm M * Δ + 72 * frobSq M + 57 * Δ ^ 2) / σ ^ 2 := by
  have hΔ_pos : 0 < Δ := by linarith
  have hσ_pos : 0 < σ := by linarith
  set r0 : ℝ := Δ / σ
  have hr0_pos : 0 < r0 := div_pos hΔ_pos hσ_pos
  have hr0_sq : r0 ^ 2 = Δ ^ 2 / σ ^ 2 := by simp only [r0, div_pow]
  have hratio : r0 ≤ 1 / 4 := by
    simp only [r0]; rw [div_le_iff₀ hσ_pos]; linarith
  set C_ent : ℝ := 432 * frobNorm M * Δ + 72 * frobSq M + 57 * Δ ^ 2
  have hC_nn : 0 ≤ C_ent := by
    have h1 := frobNorm_nonneg M
    have h2 := frobSq_nonneg M
    positivity
  set D : Matrix (Fin (s + 1) × Fin (k + 2)) (Fin (s + 1)) ℂ :=
    Matrix.of fun p a =>
      V_st (tParam σ ((q + lam p.1 + nu p.2) / σ)) p a *
        (bump ((q + lam p.1 + nu p.2 - lam a) / σ) : ℂ) -
      V p a * (bump (q / σ) : ℂ)
  set x : ℝ := q / σ
  have hent_bound : ∀ (p : Fin (s + 1) × Fin (k + 2)) (a : Fin (s + 1)),
      ‖D p a‖ ≤ C_ent / σ ^ 2 := by
    intro ⟨a', i'⟩ a
    set δ₁ : ℝ := (lam a' + nu i' - lam a) / σ
    set δ₂ : ℝ := (lam a' + nu i') / σ
    have hδ₁ : |δ₁| ≤ r0 := by
      simp only [δ₁, r0, abs_div, abs_of_pos hσ_pos]
      exact div_le_div_of_nonneg_right (hΔ_diff a' i' a) hσ_pos.le
    have hδ₂ : |δ₂| ≤ r0 := by
      simp only [δ₂, r0, abs_div, abs_of_pos hσ_pos]
      exact div_le_div_of_nonneg_right (hΔ_sum a' i') hσ_pos.le
    have hq1 : (q + lam a' + nu i' - lam a) / σ = x + δ₁ := by
      simp only [x, δ₁]; ring
    have hq2 : (q + lam a' + nu i') / σ = x + δ₂ := by
      simp only [x, δ₂]; ring
    have hD_eq : D (a', i') a =
        V_st (tParam σ (x + δ₂)) (a', i') a * (bump (x + δ₁) : ℂ) -
        V (a', i') a * (bump x : ℂ) := by
      simp only [D, Matrix.of_apply, hq1, hq2, x]
    rw [hD_eq]
    by_cases hRegA : 1 + r0 ≤ |x|
    · -- Region A: both bumps vanish
      have hx1 : 1 ≤ |x| := by linarith
      have hxδ : 1 ≤ |x + δ₁| := by
        have htri : |x| - |δ₁| ≤ |x + δ₁| := by
          have := abs_add_le (x + δ₁) (-δ₁)
          simp only [add_neg_cancel_right, abs_neg] at this
          linarith
        linarith
      rw [bump_eq_zero_of_one_le hx1, bump_eq_zero_of_one_le hxδ]
      simp only [Complex.ofReal_zero, mul_zero, sub_zero, norm_zero]
      positivity
    · push Not at hRegA
      by_cases hRegB : 1 - 2 * r0 ≤ |x|
      · -- Region B: boundary collar where both bumps are O(Δ^2 / σ^2)
        have hbx : bump x ≤ 16 * Δ ^ 2 / σ ^ 2 := by
          unfold bump
          split_ifs with hxlt
          · have h1 : 1 - x ^ 2 = (1 - |x|) * (1 + |x|) := by rw [← sq_abs x]; ring
            have h2 : 0 ≤ 1 - |x| := by linarith
            have h3 : 1 - |x| ≤ 2 * r0 := by linarith
            have h4 : 1 + |x| ≤ 2 := by linarith
            have h5 : 1 - x ^ 2 ≤ 4 * r0 := by rw [h1]; nlinarith
            have h6 : 0 ≤ 1 - x ^ 2 := by rw [h1]; nlinarith [abs_nonneg x]
            calc (1 - x ^ 2) ^ 2 ≤ (4 * r0) ^ 2 := pow_le_pow_left₀ h6 h5 2
              _ = 16 * r0 ^ 2 := by ring
              _ = 16 * Δ ^ 2 / σ ^ 2 := by rw [hr0_sq]; ring
          · positivity
        have hbx1 : bump (x + δ₁) ≤ 36 * Δ ^ 2 / σ ^ 2 := by
          unfold bump
          split_ifs with hx1lt
          · have htri : |x| - |δ₁| ≤ |x + δ₁| := by
              have := abs_add_le (x + δ₁) (-δ₁)
              simp only [add_neg_cancel_right, abs_neg] at this
              linarith
            have h1 : 1 - (x + δ₁) ^ 2 = (1 - |x + δ₁|) * (1 + |x + δ₁|) := by
              rw [← sq_abs (x + δ₁)]; ring
            have h2 : 0 ≤ 1 - |x + δ₁| := by linarith
            have h3 : 1 - |x + δ₁| ≤ 3 * r0 := by linarith
            have h4 : 1 + |x + δ₁| ≤ 2 := by linarith
            have h5 : 1 - (x + δ₁) ^ 2 ≤ 6 * r0 := by rw [h1]; nlinarith
            have h6 : 0 ≤ 1 - (x + δ₁) ^ 2 := by rw [h1]; nlinarith [abs_nonneg (x + δ₁)]
            calc (1 - (x + δ₁) ^ 2) ^ 2 ≤ (6 * r0) ^ 2 := pow_le_pow_left₀ h6 h5 2
              _ = 36 * r0 ^ 2 := by ring
              _ = 36 * Δ ^ 2 / σ ^ 2 := by rw [hr0_sq]; ring
          · positivity
        have hnorm1 : ‖V_st (tParam σ (x + δ₂)) (a', i') a‖ ≤ 1 :=
          entry_norm_le_one_of_isometry (hV_st_iso _) _ _
        have hnorm2 : ‖V (a', i') a‖ ≤ 1 := entry_norm_le_one_of_isometry hV _ _
        calc ‖V_st (tParam σ (x + δ₂)) (a', i') a * (bump (x + δ₁) : ℂ) -
              V (a', i') a * (bump x : ℂ)‖
            ≤ ‖V_st (tParam σ (x + δ₂)) (a', i') a * (bump (x + δ₁) : ℂ)‖ +
              ‖V (a', i') a * (bump x : ℂ)‖ := norm_sub_le _ _
          _ = ‖V_st (tParam σ (x + δ₂)) (a', i') a‖ * |bump (x + δ₁)| +
              ‖V (a', i') a‖ * |bump x| := by
              simp only [norm_mul, Complex.norm_real, Real.norm_eq_abs]
          _ ≤ 1 * bump (x + δ₁) + 1 * bump x := by
              rw [abs_of_nonneg (bump_nonneg _), abs_of_nonneg (bump_nonneg _)]
              exact add_le_add
                (mul_le_mul_of_nonneg_right hnorm1 (bump_nonneg _))
                (mul_le_mul_of_nonneg_right hnorm2 (bump_nonneg _))
          _ ≤ 36 * Δ ^ 2 / σ ^ 2 + 16 * Δ ^ 2 / σ ^ 2 := by linarith
          _ = 52 * Δ ^ 2 / σ ^ 2 := by ring
          _ ≤ C_ent / σ ^ 2 := by
              refine div_le_div_of_nonneg_right ?_ (by positivity)
              have h1 := frobNorm_nonneg M
              have h2 := frobSq_nonneg M
              simp only [C_ent]
              nlinarith
      · -- Region C: interior `|x| < 1 - 2 * r0`, exact first-order cancellation
        push Not at hRegB
        have hxlt : |x| < 1 := by linarith
        have hx1lt : |x + δ₁| < 1 := by
          have := abs_add_le x δ₁; linarith
        have hx2lt : |x + δ₂| < 1 := by
          have := abs_add_le x δ₂; linarith
        set u : ℝ := 1 - x ^ 2
        set u₂ : ℝ := 1 - (x + δ₂) ^ 2
        have hu_eq : u = (1 - |x|) * (1 + |x|) := by simp only [u]; rw [← sq_abs x]; ring
        have hu_ge : 1 - |x| ≤ u := by rw [hu_eq]; nlinarith [abs_nonneg x]
        have hu_le1 : u ≤ 1 := by simp only [u]; nlinarith [sq_nonneg x]
        have hu_le2 : u ≤ 2 * (1 - |x|) := by rw [hu_eq]; nlinarith [abs_nonneg x]
        have hΔ_lt_u : 2 * r0 < u := by linarith
        have hu_pos : 0 < u := by linarith
        have hu₂_ge : u / 4 < u₂ := by
          have h1 : u₂ = (1 - |x + δ₂|) * (1 + |x + δ₂|) := by
            simp only [u₂]; rw [← sq_abs (x + δ₂)]; ring
          have h2 : 1 - |x + δ₂| ≤ u₂ := by rw [h1]; nlinarith [abs_nonneg (x + δ₂)]
          have h3 : |x + δ₂| ≤ |x| + r0 := by linarith [abs_add_le x δ₂]
          linarith
        have hu₂_pos : 0 < u₂ := by linarith
        set t₀ : ℝ := tParam σ x
        set t₂ : ℝ := tParam σ (x + δ₂)
        have ht₀_eq : t₀ = 4 * x / (σ * u) := by simp [t₀, tParam, hxlt, u]
        have ht₂_eq : t₂ = 4 * (x + δ₂) / (σ * u₂) := by simp [t₂, tParam, hx2lt, u₂]
        have hbx_eq : bump x = u ^ 2 := by simp [bump, hxlt, u]
        have hbx1_eq : bump (x + δ₁) = (1 - (x + δ₁) ^ 2) ^ 2 := by simp [bump, hx1lt]
        have hbx1_le : bump (x + δ₁) ≤ 9 * u ^ 2 := by
          rw [hbx1_eq]
          have h1 : 1 - (x + δ₁) ^ 2 = u - 2 * x * δ₁ - δ₁ ^ 2 := by simp only [u]; ring
          have h2 : |2 * x * δ₁| ≤ u := by
            rw [abs_mul, abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 2)]
            have hxd : |x| * |δ₁| ≤ r0 := by
              calc |x| * |δ₁| ≤ 1 * r0 := mul_le_mul hxlt.le hδ₁ (abs_nonneg _) zero_le_one
                _ = r0 := one_mul _
            linarith
          have h3 : δ₁ ^ 2 ≤ u := by
            have h3a : δ₁ ^ 2 ≤ r0 ^ 2 := by
              rw [← sq_abs δ₁]
              exact pow_le_pow_left₀ (abs_nonneg _) hδ₁ 2
            have h3b : r0 ^ 2 ≤ r0 := by nlinarith only [hr0_pos, hratio]
            linarith
          have h4 : 0 ≤ 1 - (x + δ₁) ^ 2 := by
            have h4a : (x + δ₁) ^ 2 ≤ 1 := by
              rw [← sq_abs (x + δ₁)]
              have := pow_le_pow_left₀ (abs_nonneg (x + δ₁)) hx1lt.le 2
              simpa using this
            linarith
          have h5 : 1 - (x + δ₁) ^ 2 ≤ 3 * u := by
            have := neg_abs_le (2 * x * δ₁)
            linarith [sq_nonneg δ₁]
          calc (1 - (x + δ₁) ^ 2) ^ 2 ≤ (3 * u) ^ 2 := pow_le_pow_left₀ h4 h5 2
            _ = 9 * u ^ 2 := by ring
        -- Exact 4-piece algebraic decomposition with first-order cancellation
        have hcancel : (t₀ : ℂ) * M (a', i') a * (bump x : ℂ) =
            V (a', i') a * ((4 * x * u * δ₁ : ℝ) : ℂ) := by
          rw [hM_def a' i' a, ht₀_eq, hbx_eq]
          have hlam : ((lam a' + nu i' - lam a : ℝ) : ℂ) = ((σ * δ₁ : ℝ) : ℂ) := by
            congr 1; simp only [δ₁]; field_simp [hσ_pos.ne']
          rw [hlam]
          have hscalar : (4 * x / (σ * u)) * (σ * δ₁) * u ^ 2 = 4 * x * u * δ₁ := by
            field_simp [hσ_pos.ne', hu_pos.ne']
          calc ((4 * x / (σ * u) : ℝ) : ℂ) * (((σ * δ₁ : ℝ) : ℂ) * V (a', i') a) *
                ((u ^ 2 : ℝ) : ℂ)
              = V (a', i') a * (((4 * x / (σ * u)) * (σ * δ₁) * u ^ 2 : ℝ) : ℂ) := by
                push_cast; ring
            _ = V (a', i') a * ((4 * x * u * δ₁ : ℝ) : ℂ) := by rw [hscalar]
        have hdecomp :
            V_st t₂ (a', i') a * (bump (x + δ₁) : ℂ) - V (a', i') a * (bump x : ℂ) =
            (V_st t₂ - V_st t₀) (a', i') a * (bump (x + δ₁) : ℂ) +
            (V_st t₀ - (V + (t₀ : ℂ) • M)) (a', i') a * (bump (x + δ₁) : ℂ) +
            (t₀ : ℂ) * M (a', i') a * ((bump (x + δ₁) - bump x : ℝ) : ℂ) +
            V (a', i') a * ((bump (x + δ₁) - bump x + 4 * x * u * δ₁ : ℝ) : ℂ) := by
          simp only [Matrix.sub_apply, Matrix.add_apply, Matrix.smul_apply, smul_eq_mul,
            Complex.ofReal_sub, Complex.ofReal_add]
          linear_combination hcancel
        rw [hdecomp]
        -- Piece 1 bound: 432 * frobNorm M * Δ / σ^2
        have hP1 : ‖(V_st t₂ - V_st t₀) (a', i') a * (bump (x + δ₁) : ℂ)‖ ≤
            432 * frobNorm M * Δ / σ ^ 2 := by
          rw [norm_mul, Complex.norm_real, Real.norm_eq_abs, abs_of_nonneg (bump_nonneg _)]
          have htdiff : |t₂ - t₀| ≤ 48 * Δ / (σ ^ 2 * u ^ 2) := by
            have hnum : t₂ - t₀ = 4 * δ₂ * (1 + x ^ 2 + x * δ₂) / (σ * u * u₂) := by
              rw [ht₂_eq, ht₀_eq]
              have hu2_exp : u₂ = u - 2 * x * δ₂ - δ₂ ^ 2 := by simp only [u, u₂]; ring
              field_simp [hσ_pos.ne', hu_pos.ne', hu₂_pos.ne']
              rw [hu2_exp]; simp only [u]; ring
            rw [hnum, abs_div, abs_of_pos (by positivity : 0 < σ * u * u₂)]
            have hfac : |1 + x ^ 2 + x * δ₂| ≤ 3 := by
              have h1 : |x * δ₂| ≤ 1 := by
                rw [abs_mul]
                calc |x| * |δ₂| ≤ 1 * r0 := mul_le_mul hxlt.le hδ₂ (abs_nonneg _) zero_le_one
                  _ ≤ 1 := by linarith
              have h2 : x ^ 2 ≤ 1 := by
                rw [← sq_abs x]
                have := pow_le_pow_left₀ (abs_nonneg x) hxlt.le 2
                simpa using this
              calc |1 + x ^ 2 + x * δ₂| ≤ |1 + x ^ 2| + |x * δ₂| := abs_add_le _ _
                _ = 1 + x ^ 2 + |x * δ₂| := by rw [abs_of_nonneg (by positivity)]
                _ ≤ 3 := by linarith
            have htop : |4 * δ₂ * (1 + x ^ 2 + x * δ₂)| ≤ 12 * r0 := by
              rw [abs_mul, abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 4)]
              have : |δ₂| * |1 + x ^ 2 + x * δ₂| ≤ r0 * 3 :=
                mul_le_mul hδ₂ hfac (abs_nonneg _) hr0_pos.le
              linarith
            have hbot : σ * u ^ 2 / 4 ≤ σ * u * u₂ := by
              have : σ * u * (u / 4) ≤ σ * u * u₂ :=
                mul_le_mul_of_nonneg_left hu₂_ge.le (by positivity)
              linarith
            calc |4 * δ₂ * (1 + x ^ 2 + x * δ₂)| / (σ * u * u₂)
                ≤ (12 * r0) / (σ * u ^ 2 / 4) := by
                  exact div_le_div₀ (by positivity) htop (by positivity) hbot
              _ = 48 * Δ / (σ ^ 2 * u ^ 2) := by
                  simp only [r0]; field_simp [hσ_pos.ne', hu_pos.ne']; ring
          have hvdiff : ‖(V_st t₂ - V_st t₀) (a', i') a‖ ≤ frobNorm M * (48 * Δ / (σ ^ 2 * u ^ 2)) := by
            calc ‖(V_st t₂ - V_st t₀) (a', i') a‖
                ≤ frobNorm (V_st t₂ - V_st t₀) := entry_norm_le_frobNorm _ _ _
              _ ≤ frobNorm M * |t₂ - t₀| := hV_st_lip t₀ t₂
              _ ≤ frobNorm M * (48 * Δ / (σ ^ 2 * u ^ 2)) :=
                  mul_le_mul_of_nonneg_left htdiff (frobNorm_nonneg _)
          calc ‖(V_st t₂ - V_st t₀) (a', i') a‖ * bump (x + δ₁)
              ≤ (frobNorm M * (48 * Δ / (σ ^ 2 * u ^ 2))) * (9 * u ^ 2) :=
                mul_le_mul hvdiff hbx1_le (bump_nonneg _) (by have := frobNorm_nonneg M; positivity)
            _ = 432 * frobNorm M * Δ / σ ^ 2 := by
                field_simp [hσ_pos.ne', hu_pos.ne']; ring
        -- Piece 2 bound: 72 * frobSq M / σ^2
        have hP2 : ‖(V_st t₀ - (V + (t₀ : ℂ) • M)) (a', i') a * (bump (x + δ₁) : ℂ)‖ ≤
            72 * frobSq M / σ ^ 2 := by
          rw [norm_mul, Complex.norm_real, Real.norm_eq_abs, abs_of_nonneg (bump_nonneg _)]
          have ht0_sq : t₀ ^ 2 ≤ 16 / (σ ^ 2 * u ^ 2) := by
            rw [ht₀_eq, div_pow, mul_pow, mul_pow]
            refine div_le_div_of_nonneg_right ?_ (by positivity)
            have hx2 : x ^ 2 ≤ 1 := by
              rw [← sq_abs x]
              have := pow_le_pow_left₀ (abs_nonneg x) hxlt.le 2
              simpa using this
            linarith
          have hqdiff : ‖(V_st t₀ - (V + (t₀ : ℂ) • M)) (a', i') a‖ ≤
              (1 / 2) * frobSq M * (16 / (σ ^ 2 * u ^ 2)) := by
            calc ‖(V_st t₀ - (V + (t₀ : ℂ) • M)) (a', i') a‖
                ≤ frobNorm (V_st t₀ - (V + (t₀ : ℂ) • M)) := entry_norm_le_frobNorm _ _ _
              _ ≤ (1 / 2) * frobSq M * t₀ ^ 2 := hV_st_quad t₀
              _ ≤ (1 / 2) * frobSq M * (16 / (σ ^ 2 * u ^ 2)) :=
                  mul_le_mul_of_nonneg_left ht0_sq (by have := frobSq_nonneg M; positivity)
          calc ‖(V_st t₀ - (V + (t₀ : ℂ) • M)) (a', i') a‖ * bump (x + δ₁)
              ≤ ((1 / 2) * frobSq M * (16 / (σ ^ 2 * u ^ 2))) * (9 * u ^ 2) :=
                mul_le_mul hqdiff hbx1_le (bump_nonneg _) (by have := frobSq_nonneg M; positivity)
            _ = 72 * frobSq M / σ ^ 2 := by
                field_simp [hσ_pos.ne', hu_pos.ne']; ring
        -- Piece 3 bound: 44 * Δ^2 / σ^2
        have hP3 : ‖(t₀ : ℂ) * M (a', i') a * ((bump (x + δ₁) - bump x : ℝ) : ℂ)‖ ≤
            44 * Δ ^ 2 / σ ^ 2 := by
          rw [norm_mul, norm_mul, Complex.norm_real, Complex.norm_real,
            Real.norm_eq_abs, Real.norm_eq_abs]
          have ht0_abs : |t₀| ≤ 4 / (σ * u) := by
            rw [ht₀_eq, abs_div, abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 4),
              abs_of_pos (by positivity : 0 < σ * u)]
            exact div_le_div_of_nonneg_right (by linarith) (by positivity)
          have hM_norm : ‖M (a', i') a‖ ≤ Δ := by
            rw [hM_def a' i' a, norm_mul, Complex.norm_real, Real.norm_eq_abs]
            have hv1 := entry_norm_le_one_of_isometry hV (a', i') a
            calc |lam a' + nu i' - lam a| * ‖V (a', i') a‖
                ≤ Δ * 1 := mul_le_mul (hΔ_diff a' i' a) hv1 (norm_nonneg _) hΔ_pos.le
              _ = Δ := mul_one _
          have hdb : |bump (x + δ₁) - bump x| ≤ 11 * u * r0 := by
            rw [hbx1_eq, hbx_eq]
            set h : ℝ := -2 * x * δ₁ - δ₁ ^ 2
            have heq : (1 - (x + δ₁) ^ 2) ^ 2 - u ^ 2 = 2 * u * h + h ^ 2 := by
              simp only [u, h]; ring
            rw [heq]
            have hh_le : |h| ≤ 3 * |δ₁| := by
              have h1 : h = δ₁ * (-2 * x - δ₁) := by simp only [h]; ring
              rw [h1, abs_mul]
              have h2 : |-2 * x - δ₁| ≤ 3 := by
                have := abs_add_le (-2 * x) (-δ₁)
                simp only [abs_neg, abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 2)] at this
                rw [sub_eq_add_neg]
                linarith
              calc |δ₁| * |-2 * x - δ₁| ≤ |δ₁| * 3 :=
                    mul_le_mul_of_nonneg_left h2 (abs_nonneg _)
                _ = 3 * |δ₁| := by ring
            have hh_le_u : |h| ≤ (3 / 2) * u := by linarith
            calc |2 * u * h + h ^ 2| ≤ |2 * u * h| + |h ^ 2| := abs_add_le _ _
              _ = 2 * u * |h| + |h| * |h| := by
                  rw [abs_mul, abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 2),
                    abs_of_pos hu_pos, sq, abs_mul]
              _ ≤ 2 * u * (3 * |δ₁|) + ((3 / 2) * u) * (3 * |δ₁|) := by
                  refine add_le_add ?_ ?_
                  · exact mul_le_mul_of_nonneg_left hh_le (by positivity)
                  · exact mul_le_mul hh_le_u hh_le (abs_nonneg _) (by positivity)
              _ = (21 / 2) * u * |δ₁| := by ring
              _ ≤ 11 * u * r0 := by
                  have hstep : (21 / 2) * u * |δ₁| ≤ (21 / 2) * u * r0 :=
                    mul_le_mul_of_nonneg_left hδ₁ (by positivity)
                  have hstep2 : (21 / 2) * u * r0 ≤ 11 * u * r0 := by
                    nlinarith only [hu_pos, hr0_pos]
                  linarith
          calc |t₀| * ‖M (a', i') a‖ * |bump (x + δ₁) - bump x|
              ≤ (4 / (σ * u)) * Δ * (11 * u * r0) := by
                refine mul_le_mul ?_ hdb (abs_nonneg _) (by positivity)
                exact mul_le_mul ht0_abs hM_norm (norm_nonneg _) (by positivity)
            _ = 44 * Δ ^ 2 / σ ^ 2 := by
                simp only [r0]; field_simp [hσ_pos.ne', hu_pos.ne']; ring
        -- Piece 4 bound: 13 * Δ^2 / σ^2
        have hP4 : ‖V (a', i') a * ((bump (x + δ₁) - bump x + 4 * x * u * δ₁ : ℝ) : ℂ)‖ ≤
            13 * Δ ^ 2 / σ ^ 2 := by
          rw [norm_mul, Complex.norm_real, Real.norm_eq_abs]
          have hpoly : bump (x + δ₁) - bump x + 4 * x * u * δ₁ =
              δ₁ ^ 2 * (-2 + 6 * x ^ 2 + 4 * x * δ₁ + δ₁ ^ 2) := by
            rw [hbx1_eq, hbx_eq]; simp only [u]; ring
          rw [hpoly, abs_mul, abs_of_nonneg (sq_nonneg δ₁)]
          have hfac : |-2 + 6 * x ^ 2 + 4 * x * δ₁ + δ₁ ^ 2| ≤ 13 := by
            have hx2 : x ^ 2 ≤ 1 := by
              rw [← sq_abs x]
              have := pow_le_pow_left₀ (abs_nonneg x) hxlt.le 2
              simpa using this
            have hδ2 : δ₁ ^ 2 ≤ 1 := by
              rw [← sq_abs δ₁]
              have hle1 : |δ₁| ≤ 1 := by linarith
              have := pow_le_pow_left₀ (abs_nonneg δ₁) hle1 2
              simpa using this
            have hxδ : |x * δ₁| ≤ 1 := by
              rw [abs_mul]
              calc |x| * |δ₁| ≤ 1 * r0 := mul_le_mul hxlt.le hδ₁ (abs_nonneg _) zero_le_one
                _ ≤ 1 := by linarith
            have h1 : |-2 + 6 * x ^ 2| ≤ 8 := by
              rw [abs_le]; constructor <;> linarith [sq_nonneg x]
            have h2 : |4 * x * δ₁ + δ₁ ^ 2| ≤ 5 := by
              calc |4 * x * δ₁ + δ₁ ^ 2| ≤ |4 * x * δ₁| + |δ₁ ^ 2| := abs_add_le _ _
                _ = 4 * |x * δ₁| + δ₁ ^ 2 := by
                    rw [mul_assoc, abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 4),
                      abs_of_nonneg (sq_nonneg δ₁)]
                _ ≤ 5 := by linarith
            calc |-2 + 6 * x ^ 2 + 4 * x * δ₁ + δ₁ ^ 2|
                = |(-2 + 6 * x ^ 2) + (4 * x * δ₁ + δ₁ ^ 2)| := by ring_nf
              _ ≤ |-2 + 6 * x ^ 2| + |4 * x * δ₁ + δ₁ ^ 2| := abs_add_le _ _
              _ ≤ 13 := by linarith
          have hδsq : δ₁ ^ 2 ≤ Δ ^ 2 / σ ^ 2 := by
            rw [← sq_abs δ₁, ← hr0_sq]
            exact pow_le_pow_left₀ (abs_nonneg _) hδ₁ 2
          have hv1 := entry_norm_le_one_of_isometry hV (a', i') a
          calc ‖V (a', i') a‖ * (δ₁ ^ 2 * |-2 + 6 * x ^ 2 + 4 * x * δ₁ + δ₁ ^ 2|)
              ≤ 1 * ((Δ ^ 2 / σ ^ 2) * 13) := by
                refine mul_le_mul hv1 ?_ (by positivity) zero_le_one
                exact mul_le_mul hδsq hfac (abs_nonneg _) (by positivity)
            _ = 13 * Δ ^ 2 / σ ^ 2 := by ring
        calc ‖(V_st t₂ - V_st t₀) (a', i') a * (bump (x + δ₁) : ℂ) +
              (V_st t₀ - (V + (t₀ : ℂ) • M)) (a', i') a * (bump (x + δ₁) : ℂ) +
              (t₀ : ℂ) * M (a', i') a * ((bump (x + δ₁) - bump x : ℝ) : ℂ) +
              V (a', i') a * ((bump (x + δ₁) - bump x + 4 * x * u * δ₁ : ℝ) : ℂ)‖
            ≤ ‖(V_st t₂ - V_st t₀) (a', i') a * (bump (x + δ₁) : ℂ)‖ +
              ‖(V_st t₀ - (V + (t₀ : ℂ) • M)) (a', i') a * (bump (x + δ₁) : ℂ)‖ +
              ‖(t₀ : ℂ) * M (a', i') a * ((bump (x + δ₁) - bump x : ℝ) : ℂ)‖ +
              ‖V (a', i') a * ((bump (x + δ₁) - bump x + 4 * x * u * δ₁ : ℝ) : ℂ)‖ := by
              have h1 := norm_add_le
                ((V_st t₂ - V_st t₀) (a', i') a * (bump (x + δ₁) : ℂ) +
                  (V_st t₀ - (V + (t₀ : ℂ) • M)) (a', i') a * (bump (x + δ₁) : ℂ) +
                  (t₀ : ℂ) * M (a', i') a * ((bump (x + δ₁) - bump x : ℝ) : ℂ))
                (V (a', i') a * ((bump (x + δ₁) - bump x + 4 * x * u * δ₁ : ℝ) : ℂ))
              have h2 := norm_add_le
                ((V_st t₂ - V_st t₀) (a', i') a * (bump (x + δ₁) : ℂ) +
                  (V_st t₀ - (V + (t₀ : ℂ) • M)) (a', i') a * (bump (x + δ₁) : ℂ))
                ((t₀ : ℂ) * M (a', i') a * ((bump (x + δ₁) - bump x : ℝ) : ℂ))
              have h3 := norm_add_le
                ((V_st t₂ - V_st t₀) (a', i') a * (bump (x + δ₁) : ℂ))
                ((V_st t₀ - (V + (t₀ : ℂ) • M)) (a', i') a * (bump (x + δ₁) : ℂ))
              linarith
          _ ≤ 432 * frobNorm M * Δ / σ ^ 2 + 72 * frobSq M / σ ^ 2 +
              44 * Δ ^ 2 / σ ^ 2 + 13 * Δ ^ 2 / σ ^ 2 := by linarith
          _ = C_ent / σ ^ 2 := by simp only [C_ent]; ring
  have hsq : frobSq D ≤
      (Real.sqrt (((s + 1) * (k + 2) * (s + 1) : ℕ) : ℝ) * C_ent / σ ^ 2) ^ 2 := by
    have hsum : frobSq D ≤ (((s + 1) * (k + 2) * (s + 1) : ℕ) : ℝ) * (C_ent / σ ^ 2) ^ 2 := by
      unfold frobSq
      calc ∑ p : Fin (s + 1) × Fin (k + 2), ∑ a : Fin (s + 1), Complex.normSq (D p a)
          ≤ ∑ _p : Fin (s + 1) × Fin (k + 2), ∑ _a : Fin (s + 1), (C_ent / σ ^ 2) ^ 2 := by
            refine Finset.sum_le_sum fun p _ => Finset.sum_le_sum fun a _ => ?_
            rw [← Complex.sq_norm]
            exact pow_le_pow_left₀ (norm_nonneg _) (hent_bound p a) 2
        _ = (((s + 1) * (k + 2) * (s + 1) : ℕ) : ℝ) * (C_ent / σ ^ 2) ^ 2 := by
            simp only [Finset.sum_const, Finset.card_univ, Fintype.card_prod, Fintype.card_fin,
              nsmul_eq_mul, Nat.cast_mul]
            ring
    have hrew : (Real.sqrt (((s + 1) * (k + 2) * (s + 1) : ℕ) : ℝ) * C_ent / σ ^ 2) ^ 2 =
        (((s + 1) * (k + 2) * (s + 1) : ℕ) : ℝ) * (C_ent / σ ^ 2) ^ 2 := by
      rw [div_pow, mul_pow, Real.sq_sqrt (Nat.cast_nonneg _), div_pow]
      ring
    linarith
  calc frobNorm D = Real.sqrt (frobSq D) := rfl
    _ ≤ Real.sqrt ((Real.sqrt (((s + 1) * (k + 2) * (s + 1) : ℕ) : ℝ) * C_ent / σ ^ 2) ^ 2) :=
        Real.sqrt_le_sqrt hsq
    _ = Real.sqrt (((s + 1) * (k + 2) * (s + 1) : ℕ) : ℝ) * C_ent / σ ^ 2 :=
        Real.sqrt_sq (by positivity)

/-! #### Section 3C: Discrete lattice clock construction and upper bounds -/

private abbrev ClockBox (d M : ℕ) := Fin d → Fin (2 * M + 1)

private def boxCoord {d M : ℕ} (n : ClockBox d M) (j : Fin d) : ℤ :=
  (n j : ℤ) - (M : ℤ)

private def zEnergy {d : ℕ} (ω : Fin d → ℝ) (N : Fin d → ℤ) : ℝ :=
  ∑ j : Fin d, (N j : ℝ) * ω j

private def boxEnergy {d M : ℕ} (ω : Fin d → ℝ) (n : ClockBox d M) : ℝ :=
  zEnergy ω (boxCoord n)

private def boxL1 {d M : ℕ} (n : ClockBox d M) : ℕ :=
  ∑ j : Fin d, (boxCoord n j).natAbs

private lemma boxCoord_injective {d M : ℕ} : Function.Injective (@boxCoord d M) := by
  intro n₁ n₂ h
  funext j
  have hj := congrFun h j
  simp only [boxCoord] at hj
  exact Fin.ext (by omega)

private lemma boxCoord_bounds {d M : ℕ} (n : ClockBox d M) (j : Fin d) :
    -(M : ℤ) ≤ boxCoord n j ∧ boxCoord n j ≤ (M : ℤ) := by
  have hlt : (n j).1 < 2 * M + 1 := (n j).isLt
  simp only [boxCoord]
  omega

private def ofBoxCoord {d M : ℕ} (N : Fin d → ℤ)
    (hN : ∀ j, -(M : ℤ) ≤ N j ∧ N j ≤ (M : ℤ)) : ClockBox d M :=
  fun j => ⟨(N j + (M : ℤ)).toNat, by have := hN j; omega⟩

private lemma boxCoord_ofBoxCoord {d M : ℕ} (N : Fin d → ℤ)
    (hN : ∀ j, -(M : ℤ) ≤ N j ∧ N j ≤ (M : ℤ)) :
    boxCoord (ofBoxCoord N hN) = N := by
  funext j
  have := hN j
  simp only [boxCoord, ofBoxCoord]
  omega

private def vecSE {s k : ℕ} (a : Fin (s + 1)) (i : Fin (k + 2)) :
    Fin ((s + 1) + (k + 1)) → ℤ :=
  fun j =>
    (if j = Fin.castAdd (k + 1) a then 1 else 0) +
    (if h : i.1 < k + 1 then (if j = Fin.natAdd (s + 1) ⟨i.1, h⟩ then 1 else 0) else 0)

private lemma vecSE_bounds {s k : ℕ} (a : Fin (s + 1)) (i : Fin (k + 2))
    (j : Fin ((s + 1) + (k + 1))) :
    0 ≤ vecSE a i j ∧ vecSE a i j ≤ 1 := by
  unfold vecSE
  by_cases h1 : j = Fin.castAdd (k + 1) a
  · subst h1
    by_cases h2 : i.1 < k + 1
    · have hne : Fin.castAdd (k + 1) a ≠ Fin.natAdd (s + 1) ⟨i.1, h2⟩ := by
        intro heq
        have hv := congrArg Fin.val heq
        simp only [Fin.val_castAdd, Fin.val_natAdd] at hv
        omega
      simp only [↓reduceIte, h2, ↓reduceDIte, hne, add_zero]
      omega
    · simp only [↓reduceIte, h2, ↓reduceDIte, add_zero]; omega
  · by_cases h2 : i.1 < k + 1
    · by_cases h3 : j = Fin.natAdd (s + 1) ⟨i.1, h2⟩
      · simp only [h1, ↓reduceIte, h2, ↓reduceDIte, h3, zero_add]; omega
      · simp only [h1, ↓reduceIte, h2, ↓reduceDIte, h3, add_zero]; omega
    · simp only [h1, ↓reduceIte, h2, ↓reduceDIte, add_zero]; omega

private lemma zEnergy_vecSE {s k : ℕ}
    (lam : Fin (s + 1) → ℝ) (nu : Fin (k + 2) → ℝ) (hnu_last : nu (Fin.last (k + 1)) = 0)
    (a : Fin (s + 1)) (i : Fin (k + 2)) :
    zEnergy (Fin.addCases lam (fun r : Fin (k + 1) => nu r.castSucc)) (vecSE a i) =
      lam a + nu i := by
  set ω : Fin ((s + 1) + (k + 1)) → ℝ :=
    Fin.addCases lam (fun r : Fin (k + 1) => nu r.castSucc)
  unfold zEnergy vecSE
  have hsplit : ∀ j : Fin ((s + 1) + (k + 1)),
      (((if j = Fin.castAdd (k + 1) a then (1 : ℤ) else 0) +
        (if h : i.1 < k + 1 then
          (if j = Fin.natAdd (s + 1) ⟨i.1, h⟩ then (1 : ℤ) else 0) else 0) : ℤ) : ℝ) * ω j =
      (if j = Fin.castAdd (k + 1) a then ω j else 0) +
      (if h : i.1 < k + 1 then (if j = Fin.natAdd (s + 1) ⟨i.1, h⟩ then ω j else 0) else 0) := by
    intro j
    push_cast
    rw [add_mul]
    congr 1
    · split_ifs <;> simp
    · split_ifs <;> simp
  simp_rw [hsplit]
  rw [Finset.sum_add_distrib]
  congr 1
  · rw [Finset.sum_ite_eq' Finset.univ (Fin.castAdd (k + 1) a)]
    simp [ω, Fin.addCases_left]
  · by_cases h : i.1 < k + 1
    · simp only [h, ↓reduceDIte]
      rw [Finset.sum_ite_eq' Finset.univ (Fin.natAdd (s + 1) ⟨i.1, h⟩)]
      simp only [Finset.mem_univ, ↓reduceIte, ω, Fin.addCases_right]
      rfl
    · simp only [h, ↓reduceDIte, Finset.sum_const_zero]
      have hi : i = Fin.last (k + 1) := by
        apply Fin.ext
        have hlt := i.isLt
        simp only [Fin.val_last]
        omega
      rw [hi, hnu_last]

private lemma vecSE_sub_l1_le_three {s k : ℕ} (a' a : Fin (s + 1)) (i' : Fin (k + 2)) :
    ∑ j : Fin ((s + 1) + (k + 1)), (vecSE a' i' j - vecSE a (Fin.last (k + 1)) j).natAbs ≤ 3 := by
  have h1 : ∑ j : Fin ((s + 1) + (k + 1)), (vecSE a' i' j).natAbs ≤ 2 := by
    have hpt : ∀ j : Fin ((s + 1) + (k + 1)),
        (vecSE a' i' j).natAbs ≤
        (if j = Fin.castAdd (k + 1) a' then 1 else 0) +
        (if h : i'.1 < k + 1 then (if j = Fin.natAdd (s + 1) ⟨i'.1, h⟩ then 1 else 0) else 0) := by
      intro j
      unfold vecSE
      split_ifs <;> omega
    calc ∑ j, (vecSE a' i' j).natAbs
        ≤ ∑ j : Fin ((s + 1) + (k + 1)),
            ((if j = Fin.castAdd (k + 1) a' then 1 else 0) +
             (if h : i'.1 < k + 1 then
               (if j = Fin.natAdd (s + 1) ⟨i'.1, h⟩ then 1 else 0) else 0)) :=
          Finset.sum_le_sum fun j _ => hpt j
      _ = (∑ j : Fin ((s + 1) + (k + 1)), if j = Fin.castAdd (k + 1) a' then 1 else 0) +
          (∑ j : Fin ((s + 1) + (k + 1)),
            if h : i'.1 < k + 1 then (if j = Fin.natAdd (s + 1) ⟨i'.1, h⟩ then 1 else 0) else 0) :=
          Finset.sum_add_distrib
      _ ≤ 1 + 1 := by
          refine Nat.add_le_add ?_ ?_
          · simp
          · by_cases h : i'.1 < k + 1 <;> simp [h]
      _ = 2 := rfl
  have h2 : ∑ j : Fin ((s + 1) + (k + 1)), (vecSE a (Fin.last (k + 1)) j).natAbs ≤ 1 := by
    have hpt : ∀ j : Fin ((s + 1) + (k + 1)),
        (vecSE a (Fin.last (k + 1)) j).natAbs =
        if j = Fin.castAdd (k + 1) a then 1 else 0 := by
      intro j; unfold vecSE; simp only [Fin.val_last, lt_self_iff_false, ↓reduceDIte, add_zero]
      split_ifs <;> simp
    simp_rw [hpt]; simp
  calc ∑ j, (vecSE a' i' j - vecSE a (Fin.last (k + 1)) j).natAbs
      ≤ ∑ j, ((vecSE a' i' j).natAbs + (vecSE a (Fin.last (k + 1)) j).natAbs) :=
        Finset.sum_le_sum fun j _ => by omega
    _ = (∑ j, (vecSE a' i' j).natAbs) + (∑ j, (vecSE a (Fin.last (k + 1)) j).natAbs) :=
        Finset.sum_add_distrib
    _ ≤ 2 + 1 := Nat.add_le_add h1 h2
    _ = 3 := rfl

/-- Choose geometric decay parameter `r ∈ (1/2, 1)` and box radius `M ≥ 6*t + 2` for the
discrete lattice clock. -/
private lemma exists_clock_r_M (d t : ℕ) {η_r η_M : ℝ} (hηr : 0 < η_r) (hηM : 0 < η_M) :
    ∃ (r : ℝ) (M : ℕ),
      1 / 2 < r ∧ r < 1 ∧
      1 / 2 ≤ r ^ (12 * t) ∧
      (r⁻¹ ^ 3 - 1) ^ 2 ≤ η_r ∧
      6 * t + 2 ≤ M ∧
      ((2 * M + 1 : ℝ) ^ d) * (r ^ 2) ^ (M - 6 * t) ≤ min 1 η_M := by
  have hc1 : ContinuousAt (fun x : ℝ => x ^ (12 * t)) 1 := (continuous_pow (12 * t)).continuousAt
  obtain ⟨δ₁, hδ₁_pos, hδ₁⟩ := Metric.continuousAt_iff.mp hc1 (1 / 2) (by norm_num)
  have hc2 : ContinuousAt (fun x : ℝ => (x⁻¹ ^ 3 - 1) ^ 2) 1 :=
    (((continuousAt_inv₀ one_ne_zero).pow 3).sub continuousAt_const).pow 2
  obtain ⟨δ₂, hδ₂_pos, hδ₂⟩ := Metric.continuousAt_iff.mp hc2 η_r hηr
  set δ : ℝ := min (1 / 4) (min (δ₁ / 2) (δ₂ / 2))
  have hδ_pos : 0 < δ := lt_min (by norm_num) (lt_min (by linarith) (by linarith))
  have hδ_le14 : δ ≤ 1 / 4 := min_le_left _ _
  have hδ_lt1 : δ < δ₁ := by
    have : δ ≤ δ₁ / 2 := (min_le_right _ _).trans (min_le_left _ _)
    linarith
  have hδ_lt2 : δ < δ₂ := by
    have : δ ≤ δ₂ / 2 := (min_le_right _ _).trans (min_le_right _ _)
    linarith
  set r : ℝ := 1 - δ
  have hr_lo : 1 / 2 < r := by linarith
  have hr_hi : r < 1 := by linarith
  have hr_dist : dist r 1 = δ := by
    rw [Real.dist_eq]
    have : r - 1 = -δ := by simp only [r]; ring
    rw [this, abs_neg, abs_of_pos hδ_pos]
  have hr_pow : 1 / 2 ≤ r ^ (12 * t) := by
    have h := hδ₁ (by rw [hr_dist]; exact hδ_lt1)
    rw [Real.dist_eq, one_pow] at h
    have := abs_lt.mp h
    linarith
  have hr_err : (r⁻¹ ^ 3 - 1) ^ 2 ≤ η_r := by
    have h := hδ₂ (by rw [hr_dist]; exact hδ_lt2)
    rw [Real.dist_eq] at h
    simp only [inv_one, one_pow, sub_self, sq, mul_zero, sub_zero] at h
    have := abs_lt.mp h
    linarith
  have hr2_nn : 0 ≤ r ^ 2 := by positivity
  have hr2_lt1 : r ^ 2 < 1 := by nlinarith
  have hr_pos : 0 < r := by linarith
  set C_r : ℝ := (3 : ℝ) ^ d * ((r ^ 2) ^ (6 * t))⁻¹
  have hCr_pos : 0 < C_r := by positivity
  set tgt : ℝ := min 1 η_M
  have htgt_pos : 0 < tgt := lt_min zero_lt_one hηM
  have htend := tendsto_pow_const_mul_const_pow_of_lt_one d hr2_nn hr2_lt1
  obtain ⟨N, hN⟩ := Metric.tendsto_atTop.mp htend (tgt / C_r) (div_pos htgt_pos hCr_pos)
  set M : ℕ := max N (6 * t + 2)
  have hM_ge : 6 * t + 2 ≤ M := le_max_right _ _
  have hM_N : N ≤ M := le_max_left _ _
  have hM_1 : 1 ≤ M := by omega
  have hM_small : (M : ℝ) ^ d * (r ^ 2) ^ M < tgt / C_r := by
    have h := hN M hM_N
    rw [Real.dist_eq, sub_zero, abs_of_nonneg (by positivity)] at h
    exact h
  have hM_tail : ((2 * M + 1 : ℝ) ^ d) * (r ^ 2) ^ (M - 6 * t) ≤ tgt := by
    have hbase : (2 * M + 1 : ℝ) ≤ 3 * (M : ℝ) := by
      have h1 : (1 : ℝ) ≤ (M : ℝ) := by exact_mod_cast hM_1
      linarith
    have hpow_le : (2 * M + 1 : ℝ) ^ d ≤ (3 : ℝ) ^ d * (M : ℝ) ^ d := by
      calc (2 * M + 1 : ℝ) ^ d ≤ (3 * (M : ℝ)) ^ d :=
            pow_le_pow_left₀ (by positivity) hbase d
        _ = (3 : ℝ) ^ d * (M : ℝ) ^ d := mul_pow _ _ _
    have hsplit : (r ^ 2) ^ (M - 6 * t) = ((r ^ 2) ^ (6 * t))⁻¹ * (r ^ 2) ^ M := by
      have hadd : (M - 6 * t) + 6 * t = M := Nat.sub_add_cancel (by omega)
      have hne : (r ^ 2) ^ (6 * t) ≠ 0 := by positivity
      calc (r ^ 2) ^ (M - 6 * t)
          = ((r ^ 2) ^ (6 * t))⁻¹ * ((r ^ 2) ^ (M - 6 * t) * (r ^ 2) ^ (6 * t)) := by
            field_simp [hne]
        _ = ((r ^ 2) ^ (6 * t))⁻¹ * (r ^ 2) ^ M := by rw [← pow_add, hadd]
    calc ((2 * M + 1 : ℝ) ^ d) * (r ^ 2) ^ (M - 6 * t)
        ≤ ((3 : ℝ) ^ d * (M : ℝ) ^ d) * (((r ^ 2) ^ (6 * t))⁻¹ * (r ^ 2) ^ M) := by
          rw [← hsplit]
          exact mul_le_mul_of_nonneg_right hpow_le (by positivity)
      _ = C_r * ((M : ℝ) ^ d * (r ^ 2) ^ M) := by simp only [C_r]; ring
      _ ≤ C_r * (tgt / C_r) := mul_le_mul_of_nonneg_left hM_small.le hCr_pos.le
      _ = tgt := mul_div_cancel₀ tgt hCr_pos.ne'
  exact ⟨r, M, hr_lo, hr_hi, hr_pow, hr_err, hM_ge, hM_tail⟩

/-- The 13-shift injective box bound: when some frequency `ω j₀ ≠ 0`, the total geometric
envelope weight on the energy shell `|boxEnergy ω n| ≤ 3 σ / 2` is at most `105 * Z`. -/
private lemma box_shift_sum_le_105_Z {d M t : ℕ}
    (ω : Fin d → ℝ) (j₀ : Fin d) (hω0 : ω j₀ ≠ 0)
    {σ r : ℝ} (hσ_pos : 0 < σ)
    (hσ_lo : σ / 4 ≤ (t : ℝ) * |ω j₀|) (hσ_hi : (t : ℝ) * |ω j₀| ≤ σ / 2)
    (hr_lo : 1 / 2 < r) (hr_hi : r < 1) (hr_pow : 1 / 2 ≤ r ^ (12 * t))
    (hM_lo : 6 * t + 2 ≤ M)
    (hM_tail : ((2 * M + 1 : ℝ) ^ d) * (r ^ 2) ^ (M - 6 * t) ≤ 1) :
    let S : ClockBox d M → ℝ := fun n => r ^ boxL1 n
    let Z : ℝ := ∑ n : ClockBox d M, (bump (boxEnergy ω n / σ) * S n) ^ 2
    1 ≤ Z ∧
    (∑ n : ClockBox d M, if |boxEnergy ω n| ≤ 3 * σ / 2 then S n ^ 2 else 0) ≤ 105 * Z := by
  intro S Z
  have hr_pos : 0 < r := by linarith
  have hS_nn : ∀ n : ClockBox d M, 0 ≤ S n := fun n => by positivity
  have hZ_ge1 : 1 ≤ Z := by
    let n₀ : ClockBox d M := fun _ => ⟨M, by omega⟩
    have hc0 : ∀ j, boxCoord n₀ j = 0 := fun j => by simp [n₀, boxCoord]
    have hg0 : boxEnergy ω n₀ = 0 := by simp [boxEnergy, zEnergy, hc0]
    have hl0 : boxL1 n₀ = 0 := by simp [boxL1, hc0]
    have hval : (bump (boxEnergy ω n₀ / σ) * S n₀) ^ 2 = 1 := by
      simp [hg0, bump_zero, S, hl0]
    calc (1 : ℝ) = (bump (boxEnergy ω n₀ / σ) * S n₀) ^ 2 := hval.symm
      _ ≤ Z := Finset.single_le_sum (f := fun n : ClockBox d M =>
            (bump (boxEnergy ω n / σ) * S n) ^ 2)
          (fun _ _ => sq_nonneg _) (Finset.mem_univ n₀)
  refine ⟨hZ_ge1, ?_⟩
  have hZ_nn : 0 ≤ Z := by linarith
  let isInner : ClockBox d M → Prop :=
    fun n => ∀ j : Fin d, -((M - 6 * t : ℕ) : ℤ) ≤ boxCoord n j ∧
      boxCoord n j ≤ ((M - 6 * t : ℕ) : ℤ)
  haveI : DecidablePred isInner := inferInstance
  -- Split into inner and outer points
  have hsplit : (∑ n : ClockBox d M, if |boxEnergy ω n| ≤ 3 * σ / 2 then S n ^ 2 else 0) ≤
      (∑ n ∈ Finset.univ.filter (fun n : ClockBox d M => isInner n ∧ |boxEnergy ω n| ≤ 3 * σ / 2),
        S n ^ 2) +
      (∑ n ∈ Finset.univ.filter (fun n : ClockBox d M => ¬ isInner n), S n ^ 2) := by
    have hpt : ∀ n : ClockBox d M,
        (if |boxEnergy ω n| ≤ 3 * σ / 2 then S n ^ 2 else 0) ≤
        (if isInner n ∧ |boxEnergy ω n| ≤ 3 * σ / 2 then S n ^ 2 else 0) +
        (if ¬ isInner n then S n ^ 2 else 0) := by
      intro n
      by_cases hi : isInner n <;> by_cases he : |boxEnergy ω n| ≤ 3 * σ / 2 <;>
        simp [hi, he, sq_nonneg]
    calc ∑ n : ClockBox d M, (if |boxEnergy ω n| ≤ 3 * σ / 2 then S n ^ 2 else 0)
        ≤ ∑ n : ClockBox d M,
            ((if isInner n ∧ |boxEnergy ω n| ≤ 3 * σ / 2 then S n ^ 2 else 0) +
             (if ¬ isInner n then S n ^ 2 else 0)) :=
          Finset.sum_le_sum fun n _ => hpt n
      _ = (∑ n : ClockBox d M, if isInner n ∧ |boxEnergy ω n| ≤ 3 * σ / 2 then S n ^ 2 else 0) +
          (∑ n : ClockBox d M, if ¬ isInner n then S n ^ 2 else 0) := Finset.sum_add_distrib
      _ = _ := by simp [Finset.sum_filter]
  -- Bound the outer sum by 1 ≤ Z
  have houter : (∑ n ∈ Finset.univ.filter (fun n : ClockBox d M => ¬ isInner n), S n ^ 2) ≤ Z := by
    have hout_pt : ∀ n : ClockBox d M, ¬ isInner n → S n ^ 2 ≤ (r ^ 2) ^ (M - 6 * t) := by
      intro n hn
      simp only [isInner, not_forall] at hn
      obtain ⟨j, hj⟩ := hn
      have hj_ge : M - 6 * t ≤ (boxCoord n j).natAbs := by omega
      have hl_ge : M - 6 * t ≤ boxL1 n :=
        hj_ge.trans (Finset.single_le_sum (f := fun j' : Fin d => (boxCoord n j').natAbs)
          (fun _ _ => Nat.zero_le _) (Finset.mem_univ j))
      have hr2_le1 : r ^ 2 ≤ 1 := by nlinarith
      calc S n ^ 2 = (r ^ 2) ^ boxL1 n := by simp only [S, ← pow_mul, mul_comm 2]
        _ ≤ (r ^ 2) ^ (M - 6 * t) := pow_le_pow_of_le_one (by positivity) hr2_le1 hl_ge
    calc ∑ n ∈ Finset.univ.filter (fun n : ClockBox d M => ¬ isInner n), S n ^ 2
        ≤ ∑ _n ∈ Finset.univ.filter (fun n : ClockBox d M => ¬ isInner n),
            (r ^ 2) ^ (M - 6 * t) :=
          Finset.sum_le_sum fun n hn => hout_pt n (Finset.mem_filter.mp hn).2
      _ ≤ ∑ _n : ClockBox d M, (r ^ 2) ^ (M - 6 * t) :=
          Finset.sum_le_sum_of_subset_of_nonneg (Finset.filter_subset _ _) fun _ _ _ => by positivity
      _ = ((2 * M + 1 : ℝ) ^ d) * (r ^ 2) ^ (M - 6 * t) := by
          simp only [Finset.sum_const, Finset.card_univ, Fintype.card_pi, Fintype.card_fin,
            Finset.prod_const, nsmul_eq_mul, Nat.cast_pow, Nat.cast_add, Nat.cast_mul,
            Nat.cast_ofNat, Nat.cast_one]
      _ ≤ 1 := hM_tail
      _ ≤ Z := hZ_ge1
  -- Bound the inner sum by 104 * Z via 13-shift fibers
  set step : ℝ := (t : ℝ) * |ω j₀|
  have hstep_pos : 0 < step := by linarith
  set sgn : ℤ := if 0 < ω j₀ then 1 else -1
  have hsgn_abs : |sgn| = 1 := by simp only [sgn]; split_ifs <;> norm_num
  have hsgn_mul : (sgn : ℝ) * ω j₀ = |ω j₀| := by
    simp only [sgn]
    split_ifs with h
    · simp [abs_of_pos h]
    · have hlt : ω j₀ < 0 := lt_of_le_of_ne (not_lt.mp h) hω0
      simp [abs_of_neg hlt]
  let cOf : ClockBox d M → ℤ := fun n => Int.floor (boxEnergy ω n / step + 1 / 2)
  set innerGood : Finset (ClockBox d M) :=
    Finset.univ.filter (fun n : ClockBox d M => isInner n ∧ |boxEnergy ω n| ≤ 3 * σ / 2)
  have hcOf_mem : ∀ n ∈ innerGood, cOf n ∈ Finset.Icc (-6 : ℤ) 6 := by
    intro n hn
    have hE : |boxEnergy ω n| ≤ 3 * σ / 2 := (Finset.mem_filter.mp hn).2.2
    have hy : |boxEnergy ω n / step| ≤ 6 := by
      rw [abs_div, abs_of_pos hstep_pos, div_le_iff₀ hstep_pos]
      linarith
    have hy_bounds := abs_le.mp hy
    have hle1 : (cOf n : ℝ) ≤ boxEnergy ω n / step + 1 / 2 := Int.floor_le _
    have hlt2 : boxEnergy ω n / step + 1 / 2 < (cOf n : ℝ) + 1 := Int.lt_floor_add_one _
    have hc_le : (cOf n : ℝ) < 7 := by linarith
    have hc_ge : (-7 : ℝ) < (cOf n : ℝ) := by linarith
    have hc_le_z : cOf n < 7 := by exact_mod_cast hc_le
    have hc_ge_z : (-7 : ℤ) < cOf n := by exact_mod_cast hc_ge
    rw [Finset.mem_Icc]; omega
  have hfiber : ∀ c ∈ Finset.Icc (-6 : ℤ) 6,
      (∑ n ∈ innerGood.filter (fun n => cOf n = c), S n ^ 2) ≤ 8 * Z := by
    intro c hc
    have hc_bounds : -6 ≤ c ∧ c ≤ 6 := Finset.mem_Icc.mp hc
    let shiftFun : ClockBox d M → ClockBox d M := fun n =>
      if h : isInner n then
        ofBoxCoord (fun j => boxCoord n j - if j = j₀ then c * sgn * (t : ℤ) else 0) (by
          intro j
          have hj := h j
          have ht_nn : (0 : ℤ) ≤ (t : ℤ) := Int.natCast_nonneg t
          have hcs : -(6 * (t : ℤ)) ≤ c * sgn * (t : ℤ) ∧ c * sgn * (t : ℤ) ≤ 6 * (t : ℤ) := by
            rcases hc_bounds with ⟨hc1, hc2⟩
            simp only [sgn]; split_ifs <;> constructor <;> nlinarith
          split_ifs <;> omega)
      else n
    have hshift_coord : ∀ n, isInner n → ∀ j,
        boxCoord (shiftFun n) j = boxCoord n j - if j = j₀ then c * sgn * (t : ℤ) else 0 := by
      intro n hn j
      simp only [shiftFun, hn, ↓reduceDIte]
      rw [boxCoord_ofBoxCoord]
    have hinj : Set.InjOn shiftFun (innerGood.filter (fun n => cOf n = c)) := by
      intro n₁ hn₁ n₂ hn₂ heq
      have hi1 : isInner n₁ := (Finset.mem_filter.mp (Finset.mem_filter.mp hn₁).1).2.1
      have hi2 : isInner n₂ := (Finset.mem_filter.mp (Finset.mem_filter.mp hn₂).1).2.1
      apply boxCoord_injective
      funext j
      have hc1 := hshift_coord n₁ hi1 j
      have hc2 := hshift_coord n₂ hi2 j
      rw [heq] at hc1
      omega
    have hpt : ∀ n ∈ innerGood.filter (fun n => cOf n = c),
        S n ^ 2 ≤ 8 * (bump (boxEnergy ω (shiftFun n) / σ) * S (shiftFun n)) ^ 2 := by
      intro n hn
      have hmem1 := Finset.mem_filter.mp hn
      have hmem2 := Finset.mem_filter.mp hmem1.1
      have hinner : isInner n := hmem2.2.1
      have hc_eq : cOf n = c := hmem1.2
      -- Energy of shiftFun n is ≤ σ / 4
      have hE_shift : boxEnergy ω (shiftFun n) = boxEnergy ω n - (c : ℝ) * step := by
        unfold boxEnergy zEnergy
        have hterm : ∀ j : Fin d,
            (boxCoord (shiftFun n) j : ℝ) * ω j =
            (boxCoord n j : ℝ) * ω j - (if j = j₀ then (c : ℝ) * step else 0) := by
          intro j
          rw [hshift_coord n hinner j]
          by_cases hj : j = j₀
          · simp only [hj, ↓reduceIte, Int.cast_sub, Int.cast_mul, Int.cast_natCast, sub_mul]
            congr 1
            calc (c : ℝ) * (sgn : ℝ) * (t : ℝ) * ω j₀
                = (c : ℝ) * ((t : ℝ) * ((sgn : ℝ) * ω j₀)) := by ring
              _ = (c : ℝ) * step := by rw [hsgn_mul]
          · simp [hj]
        simp_rw [hterm]
        rw [Finset.sum_sub_distrib, Finset.sum_ite_eq' Finset.univ j₀]
        simp
      have hE_abs : |boxEnergy ω (shiftFun n) / σ| ≤ 1 / 4 := by
        have hle1 : (c : ℝ) ≤ boxEnergy ω n / step + 1 / 2 := by
          rw [← hc_eq]; exact Int.floor_le _
        have hlt2 : boxEnergy ω n / step + 1 / 2 < (c : ℝ) + 1 := by
          rw [← hc_eq]; exact Int.lt_floor_add_one _
        have hdiff_abs : |boxEnergy ω n / step - (c : ℝ)| ≤ 1 / 2 := by
          rw [abs_le]; constructor <;> linarith
        have hE_small : |boxEnergy ω (shiftFun n)| ≤ σ / 4 := by
          rw [hE_shift]
          have hfac : boxEnergy ω n - (c : ℝ) * step = (boxEnergy ω n / step - (c : ℝ)) * step := by
            field_simp [hstep_pos.ne']
          rw [hfac, abs_mul, abs_of_pos hstep_pos]
          calc |boxEnergy ω n / step - (c : ℝ)| * step ≤ (1 / 2) * (σ / 2) :=
                mul_le_mul hdiff_abs hσ_hi hstep_pos.le (by norm_num)
            _ = σ / 4 := by ring
        rw [abs_div, abs_of_pos hσ_pos, div_le_iff₀ hσ_pos]
        linarith
      have hbump_ge : 1 / 2 ≤ bump (boxEnergy ω (shiftFun n) / σ) :=
        bump_ge_half_of_le_quarter hE_abs
      -- L1 norm of shiftFun n is ≤ boxL1 n + 6 * t
      have hl1_le : boxL1 (shiftFun n) ≤ boxL1 n + 6 * t := by
        unfold boxL1
        have hterm : ∀ j : Fin d,
            (boxCoord (shiftFun n) j).natAbs ≤
            (boxCoord n j).natAbs + (if j = j₀ then 6 * t else 0) := by
          intro j
          rw [hshift_coord n hinner j]
          by_cases hj : j = j₀
          · simp only [hj, ↓reduceIte]
            have ht_nn : (0 : ℤ) ≤ (t : ℤ) := Int.natCast_nonneg t
            have hcs : -(6 * (t : ℤ)) ≤ c * sgn * (t : ℤ) ∧ c * sgn * (t : ℤ) ≤ 6 * (t : ℤ) := by
              rcases hc_bounds with ⟨hc1, hc2⟩
              simp only [sgn]; split_ifs <;> constructor <;> nlinarith
            omega
          · simp [hj]
        calc ∑ j : Fin d, (boxCoord (shiftFun n) j).natAbs
            ≤ ∑ j : Fin d, ((boxCoord n j).natAbs + if j = j₀ then 6 * t else 0) :=
              Finset.sum_le_sum fun j _ => hterm j
          _ = (∑ j : Fin d, (boxCoord n j).natAbs) + (∑ j : Fin d, if j = j₀ then 6 * t else 0) :=
              Finset.sum_add_distrib
          _ = (∑ j : Fin d, (boxCoord n j).natAbs) + 6 * t := by simp
      have hS_ge : (1 / 2) * S n ^ 2 ≤ S (shiftFun n) ^ 2 := by
        have h1 : r ^ (boxL1 n + 6 * t) ≤ S (shiftFun n) :=
          pow_le_pow_of_le_one hr_pos.le hr_hi.le hl1_le
        have h2 : (r ^ (boxL1 n + 6 * t)) ^ 2 ≤ S (shiftFun n) ^ 2 :=
          pow_le_pow_left₀ (by positivity) h1 2
        have h3 : (r ^ (boxL1 n + 6 * t)) ^ 2 = r ^ (12 * t) * S n ^ 2 := by
          simp only [S, pow_add, mul_pow, ← pow_mul]
          have : 6 * t * 2 = 12 * t := by ring
          rw [this]; ring
        rw [h3] at h2
        have h4 : (1 / 2) * S n ^ 2 ≤ r ^ (12 * t) * S n ^ 2 :=
          mul_le_mul_of_nonneg_right hr_pow (sq_nonneg _)
        linarith
      have hb_sq : 1 / 4 ≤ bump (boxEnergy ω (shiftFun n) / σ) ^ 2 := by nlinarith
      have hprod : (1 / 8) * S n ^ 2 ≤
          bump (boxEnergy ω (shiftFun n) / σ) ^ 2 * S (shiftFun n) ^ 2 := by
        calc (1 / 8) * S n ^ 2 = (1 / 4) * ((1 / 2) * S n ^ 2) := by ring
          _ ≤ bump (boxEnergy ω (shiftFun n) / σ) ^ 2 * S (shiftFun n) ^ 2 :=
              mul_le_mul hb_sq hS_ge (by positivity) (sq_nonneg _)
      rw [mul_pow]
      linarith
    calc ∑ n ∈ innerGood.filter (fun n => cOf n = c), S n ^ 2
        ≤ ∑ n ∈ innerGood.filter (fun n => cOf n = c),
            8 * (bump (boxEnergy ω (shiftFun n) / σ) * S (shiftFun n)) ^ 2 :=
          Finset.sum_le_sum hpt
      _ = 8 * ∑ n ∈ innerGood.filter (fun n => cOf n = c),
            (bump (boxEnergy ω (shiftFun n) / σ) * S (shiftFun n)) ^ 2 :=
          (Finset.mul_sum _ _ _).symm
      _ = 8 * ∑ n' ∈ (innerGood.filter (fun n => cOf n = c)).image shiftFun,
            (bump (boxEnergy ω n' / σ) * S n') ^ 2 := by
          rw [Finset.sum_image (fun a ha b hb h => hinj ha hb h)]
      _ ≤ 8 * Z := by
          refine mul_le_mul_of_nonneg_left ?_ (by norm_num)
          exact Finset.sum_le_sum_of_subset_of_nonneg (Finset.subset_univ _)
            fun _ _ _ => sq_nonneg _
  have hinner_tot : (∑ n ∈ innerGood, S n ^ 2) ≤ 104 * Z := by
    rw [← Finset.sum_fiberwise_of_maps_to hcOf_mem]
    calc ∑ c ∈ Finset.Icc (-6 : ℤ) 6, ∑ n ∈ innerGood.filter (fun n => cOf n = c), S n ^ 2
        ≤ ∑ _c ∈ Finset.Icc (-6 : ℤ) 6, (8 * Z) := Finset.sum_le_sum hfiber
      _ = ((Finset.Icc (-6 : ℤ) 6).card : ℝ) * (8 * Z) := by simp
      _ = 104 * Z := by
          have hcard : (Finset.Icc (-6 : ℤ) 6).card = 13 := by decide
          rw [hcard]; norm_num; ring
  linarith

/-- Degenerate zero-Hamiltonian case: exact zero-cost implementation of any Kraus channel. -/
private lemma clock_degenerate_zero {s k : ℕ} (β : ℝ)
    (K : Fin (k + 1) → Op (Fin (s + 1))) (hTP : IsTracePreserving K)
    {ε : ℝ} (hε0 : 0 ≤ ε) (hε1 : ε ≤ 1) :
    ∃ cost : ℝ, AchievableCoherence β (0 : Op (Fin (s + 1))) (krausChannel K) ε cost ∧
      cost ≤ 0 := by
  let V : Matrix (Fin (s + 1) × Fin (k + 2)) (Fin (s + 1)) ℂ := paddedStinespring K
  have hV : Vᴴ * V = 1 := paddedStinespring_isometry K hTP
  obtain ⟨W, hW, hW_ext⟩ := exists_unitary_extending_isometry V hV
  let v : Fin (k + 2) → ℂ := fun i => if i = Fin.last (k + 1) then 1 else 0
  have hv : ∑ i : Fin (k + 2), Complex.normSq (v i) = 1 := by
    rw [Finset.sum_eq_single (Fin.last (k + 1))]
    · simp [v]
    · intro i _ hi; simp [v, hi]
    · intro h; exact absurd (Finset.mem_univ _) h
  have hComm : Commute W ((0 : Op (Fin (s + 1))) ⊗ₖ (1 : Op (Fin (k + 2))) +
      (1 : Op (Fin (s + 1))) ⊗ₖ (0 : Op (Fin (k + 2)))) := by
    have h0 : (0 : Op (Fin (s + 1))) ⊗ₖ (1 : Op (Fin (k + 2))) +
        (1 : Op (Fin (s + 1))) ⊗ₖ (0 : Op (Fin (k + 2))) = 0 := by
      ext p q; simp
    rw [h0]
    exact Commute.zero_right W
  have hVout_eq : (Matrix.of fun (p : Fin (s + 1) × Fin (k + 2)) (a : Fin (s + 1)) =>
      ∑ y : Fin (k + 2), W p (a, y) * v y) = V := by
    ext p a
    simp only [Matrix.of_apply]
    rw [Finset.sum_eq_single (Fin.last (k + 1))]
    · simp [v, hW_ext]
    · intro y _ hy; simp [v, hy]
    · intro h; exact absurd (Finset.mem_univ _) h
  have hdist : frobNorm ((Matrix.of fun (p : Fin (s + 1) × Fin (k + 2)) (a : Fin (s + 1)) =>
      ∑ y : Fin (k + 2), W p (a, y) * v y) - V) ≤ ε := by
    rw [hVout_eq, sub_self, frobNorm_zero]; exact hε0
  obtain ⟨cost, hAch, hcost⟩ := achievableCoherence_of_pure_resource β 0 (krausChannel K)
    (0 : Op (Fin (k + 2))) Matrix.isHermitian_zero v hv W hW hComm V hV
    (paddedStinespring_channel K) hε0 hε1 hdist
  refine ⟨cost, hAch, ?_⟩
  simpa using hcost

set_option maxHeartbeats 800000 in
/-- Unified discrete lattice clock construction: given a diagonal system Hamiltonian `diag lam`,
diagonal environment Hamiltonian `diag nu` (with `nu (Fin.last (k+1)) = 0`), and a family of
Stinespring isometries `V_fam` achieving 1D bump-shift error `≤ E₁`, achieves
`AchievableCoherence` at channel error `13 * E₁` with QFI cost `≤ 4 * σ ^ 2`. -/
private lemma clock_achievable_coherence {s k : ℕ} (β : ℝ)
    (lam : Fin (s + 1) → ℝ) (nu : Fin (k + 2) → ℝ) (hnu_last : nu (Fin.last (k + 1)) = 0)
    (K : Fin (k + 1) → Op (Fin (s + 1))) (hTP : IsTracePreserving K)
    (V_fam : ℝ → Matrix (Fin (s + 1) × Fin (k + 2)) (Fin (s + 1)) ℂ)
    (hV_fam : ∀ q, (V_fam q)ᴴ * V_fam q = 1)
    {σ E₁ : ℝ} (hσ_pos : 0 < σ) (hE₁_pos : 0 < E₁) (hE₁_le : 13 * E₁ ≤ 1)
    (hσ_ge : 8 * (∑ a, |lam a| + ∑ i, |nu i|) + 4 ≤ σ)
    (h1D : ∀ q : ℝ,
      frobNorm (Matrix.of fun (p : Fin (s + 1) × Fin (k + 2)) (a : Fin (s + 1)) =>
        V_fam (q + lam p.1 + nu p.2) p a *
          (bump ((q + lam p.1 + nu p.2 - lam a) / σ) : ℂ) -
        paddedStinespring K p a * (bump (q / σ) : ℂ)) ≤ E₁) :
    ∃ cost : ℝ,
      AchievableCoherence β (Matrix.diagonal (fun a => (lam a : ℂ))) (krausChannel K)
        (13 * E₁) cost ∧
      cost ≤ 4 * σ ^ 2 := by
  let ω : Fin ((s + 1) + (k + 1)) → ℝ :=
    Fin.addCases lam (fun r : Fin (k + 1) => nu r.castSucc)
  by_cases hall0 : ∀ j : Fin ((s + 1) + (k + 1)), ω j = 0
  · have hlam0 : Matrix.diagonal (fun a => (lam a : ℂ)) = 0 := by
      ext a b
      by_cases h : a = b
      · subst h
        have ha : lam a = 0 := by
          have := hall0 (Fin.castAdd (k + 1) a)
          simpa [ω] using this
        simp [ha]
      · simp [h]
    rw [hlam0]
    obtain ⟨cost, hAch, hcost⟩ := clock_degenerate_zero β K hTP (by linarith) hE₁_le
    exact ⟨cost, hAch, hcost.trans (by positivity)⟩
  · push Not at hall0
    obtain ⟨j₀, hω0⟩ := hall0
    set a₀ : ℝ := |ω j₀|
    have ha₀_pos : 0 < a₀ := abs_pos.mpr hω0
    have hSum_nn : 0 ≤ ∑ a, |lam a| + ∑ i, |nu i| :=
      add_nonneg (Finset.sum_nonneg fun _ _ => abs_nonneg _)
        (Finset.sum_nonneg fun _ _ => abs_nonneg _)
    have ha₀_le : a₀ ≤ ∑ a, |lam a| + ∑ i, |nu i| := by
      simp only [a₀, ω]
      refine Fin.addCases (fun a => ?_) (fun r => ?_) j₀
      · simp only [Fin.addCases_left]
        have h1 : |lam a| ≤ ∑ a', |lam a'| :=
          Finset.single_le_sum (f := fun a' => |lam a'|) (fun _ _ => abs_nonneg _) (Finset.mem_univ a)
        have h2 : 0 ≤ ∑ i, |nu i| := Finset.sum_nonneg fun _ _ => abs_nonneg _
        linarith
      · simp only [Fin.addCases_right]
        have h1 : |nu r.castSucc| ≤ ∑ i, |nu i| :=
          Finset.single_le_sum (f := fun i => |nu i|) (fun _ _ => abs_nonneg _)
            (Finset.mem_univ r.castSucc)
        have h2 : 0 ≤ ∑ a, |lam a| := Finset.sum_nonneg fun _ _ => abs_nonneg _
        linarith
    have hdiff_half : ∀ a' i' a, |lam a' + nu i' - lam a| ≤ σ / 2 := by
      intro a' i' a
      have h1 : |lam a'| ≤ ∑ b, |lam b| :=
        Finset.single_le_sum (f := fun b => |lam b|) (fun _ _ => abs_nonneg _) (Finset.mem_univ a')
      have h2 : |lam a| ≤ ∑ b, |lam b| :=
        Finset.single_le_sum (f := fun b => |lam b|) (fun _ _ => abs_nonneg _) (Finset.mem_univ a)
      have h3 : |nu i'| ≤ ∑ i, |nu i| :=
        Finset.single_le_sum (f := fun i => |nu i|) (fun _ _ => abs_nonneg _) (Finset.mem_univ i')
      have h4 : |lam a' + nu i' - lam a| ≤ |lam a'| + |nu i'| + |lam a| := by
        calc |lam a' + nu i' - lam a|
            = |(lam a' + nu i') + (-lam a)| := by ring_nf
          _ ≤ |lam a' + nu i'| + |-lam a| := abs_add_le _ _
          _ ≤ (|lam a'| + |nu i'|) + |lam a| := by rw [abs_neg]; linarith [abs_add_le (lam a') (nu i')]
          _ = |lam a'| + |nu i'| + |lam a| := by ring
      have hnu_nn : 0 ≤ ∑ i, |nu i| := Finset.sum_nonneg fun _ _ => abs_nonneg _
      have hlam_nn : 0 ≤ ∑ b, |lam b| := Finset.sum_nonneg fun _ _ => abs_nonneg _
      linarith
    set t : ℕ := Nat.floor (σ / (2 * a₀))
    have ht_ge2 : 2 ≤ t := by
      refine Nat.le_floor ?_
      rw [le_div_iff₀ (by positivity : 0 < 2 * a₀)]
      push_cast
      linarith
    have hσ_hi : (t : ℝ) * a₀ ≤ σ / 2 := by
      have h1 : (t : ℝ) ≤ σ / (2 * a₀) := Nat.floor_le (by positivity)
      have h2 : (t : ℝ) * (2 * a₀) ≤ σ := (le_div_iff₀ (by positivity : 0 < 2 * a₀)).mp h1
      linarith
    have hσ_lo : σ / 4 ≤ (t : ℝ) * a₀ := by
      have h1 : σ / (2 * a₀) < (t : ℝ) + 1 := Nat.lt_floor_add_one _
      have h2 : (1 : ℝ) ≤ (t : ℝ) := by exact_mod_cast (by omega : 1 ≤ t)
      have h3 : σ / (2 * a₀) < 2 * (t : ℝ) := by linarith
      have h4 : σ < 2 * (t : ℝ) * (2 * a₀) := (div_lt_iff₀ (by positivity : 0 < 2 * a₀)).mp h3
      linarith
    set N_ent : ℝ := (((s + 1) * (k + 2) * (s + 1) : ℕ) : ℝ)
    have hN_ent_pos : 0 < N_ent := by positivity
    set η_r : ℝ := E₁ ^ 2 / (105 * N_ent)
    set η_M : ℝ := E₁ ^ 2 / (4 * N_ent)
    have hηr_pos : 0 < η_r := by positivity
    have hηM_pos : 0 < η_M := by positivity
    obtain ⟨r, M, hr_lo, hr_hi, hr_pow, hr_err, hM_ge, hM_tail⟩ :=
      exists_clock_r_M ((s + 1) + (k + 1)) t hηr_pos hηM_pos
    have hr_pos : 0 < r := by linarith
    have hM_ge2 : 2 ≤ M := by omega
    have hM_tail1 : ((2 * M + 1 : ℝ) ^ ((s + 1) + (k + 1))) * (r ^ 2) ^ (M - 6 * t) ≤ 1 :=
      hM_tail.trans (min_le_left _ _)
    have hM_tail2 : ((2 * M + 1 : ℝ) ^ ((s + 1) + (k + 1))) * (r ^ 2) ^ (M - 6 * t) ≤ η_M :=
      hM_tail.trans (min_le_right _ _)
    let S : ClockBox ((s + 1) + (k + 1)) M → ℝ := fun n => r ^ boxL1 n
    set Z : ℝ := ∑ n : ClockBox ((s + 1) + (k + 1)) M, (bump (boxEnergy ω n / σ) * S n) ^ 2
    obtain ⟨hZ_ge1, hShift_105⟩ :=
      box_shift_sum_le_105_Z ω j₀ hω0 hσ_pos hσ_lo hσ_hi hr_lo hr_hi hr_pow hM_ge hM_tail1
    have hZ_pos : 0 < Z := by linarith
    have hsqrtZ_pos : 0 < Real.sqrt Z := Real.sqrt_pos.mpr hZ_pos
    let phi : ClockBox ((s + 1) + (k + 1)) M → ℝ :=
      fun n => (Real.sqrt Z)⁻¹ * (bump (boxEnergy ω n / σ) * S n)
    have hphi_norm : ∑ n : ClockBox ((s + 1) + (k + 1)) M, phi n ^ 2 = 1 := by
      have hterm : ∀ n, phi n ^ 2 = Z⁻¹ * (bump (boxEnergy ω n / σ) * S n) ^ 2 := by
        intro n
        simp only [phi, mul_pow, inv_pow, Real.sq_sqrt hZ_pos.le]
      simp_rw [hterm, ← Finset.mul_sum]
      exact inv_mul_cancel₀ hZ_pos.ne'
    -- Pure resource state and Hamiltonian on Fin (k + 2) × ClockBox
    let H_R : Op (Fin (k + 2) × ClockBox ((s + 1) + (k + 1)) M) :=
      Matrix.diagonal (fun i => (nu i : ℂ)) ⊗ₖ (1 : Op (ClockBox ((s + 1) + (k + 1)) M)) +
      (1 : Op (Fin (k + 2))) ⊗ₖ Matrix.diagonal (fun n => (boxEnergy ω n : ℂ))
    have hH_R_herm : H_R.IsHermitian := by
      ext ⟨i₁, n₁⟩ ⟨i₂, n₂⟩
      by_cases hi : i₁ = i₂ <;> by_cases hn : n₁ = n₂
      · subst hi; subst hn; simp [H_R]
      · subst hi; simp [H_R, hn, Ne.symm hn]
      · subst hn; simp [H_R, hi, Ne.symm hi]
      · simp [H_R, hi, hn, Ne.symm hi, Ne.symm hn]
    let v : Fin (k + 2) × ClockBox ((s + 1) + (k + 1)) M → ℂ :=
      fun (i, n) => if i = Fin.last (k + 1) then (phi n : ℂ) else 0
    have hv_norm : ∑ x : Fin (k + 2) × ClockBox ((s + 1) + (k + 1)) M, Complex.normSq (v x) = 1 := by
      rw [Fintype.sum_prod_type, Finset.sum_eq_single (Fin.last (k + 1))]
      · simp only [v, ↓reduceIte, Complex.normSq_ofReal]
        simpa [sq] using hphi_norm
      · intro i _ hi; simp [v, hi]
      · intro h; exact absurd (Finset.mem_univ _) h
    have hQFI_bound :
        4 * ∑ x : Fin (k + 2) × ClockBox ((s + 1) + (k + 1)) M,
          Complex.normSq ((H_R *ᵥ v) x) ≤ 4 * σ ^ 2 := by
      have hHRv : ∀ (i : Fin (k + 2)) (n : ClockBox ((s + 1) + (k + 1)) M),
          (H_R *ᵥ v) (i, n) =
          if i = Fin.last (k + 1) then ((boxEnergy ω n * phi n : ℝ) : ℂ) else 0 := by
        intro i n
        simp only [Matrix.mulVec, dotProduct, H_R, Matrix.add_apply, Matrix.kroneckerMap_apply,
          Matrix.diagonal_apply, Matrix.one_apply, Fintype.sum_prod_type]
        rw [Finset.sum_eq_single i]
        · rw [Finset.sum_eq_single n]
          · by_cases hi : i = Fin.last (k + 1)
            · subst hi; simp [v, hnu_last]
            · simp [v, hi]
          · intro n' _ hn'; simp [Ne.symm hn']
          · intro h; exact absurd (Finset.mem_univ _) h
        · intro i' _ hi'; simp [Ne.symm hi']
        · intro h; exact absurd (Finset.mem_univ _) h
      have hsum : ∑ x : Fin (k + 2) × ClockBox ((s + 1) + (k + 1)) M,
            Complex.normSq ((H_R *ᵥ v) x) =
          ∑ n : ClockBox ((s + 1) + (k + 1)) M, boxEnergy ω n ^ 2 * phi n ^ 2 := by
        rw [Fintype.sum_prod_type]
        simp_rw [hHRv]
        rw [Finset.sum_eq_single (Fin.last (k + 1))]
        · simp only [↓reduceIte, Complex.normSq_ofReal]
          refine Finset.sum_congr rfl fun n _ => by ring
        · intro i _ hi; simp [hi]
        · intro h; exact absurd (Finset.mem_univ _) h
      rw [hsum]
      refine mul_le_mul_of_nonneg_left ?_ (by norm_num)
      calc ∑ n : ClockBox ((s + 1) + (k + 1)) M, boxEnergy ω n ^ 2 * phi n ^ 2
          ≤ ∑ n : ClockBox ((s + 1) + (k + 1)) M, σ ^ 2 * phi n ^ 2 := by
            refine Finset.sum_le_sum fun n _ => ?_
            by_cases hlt : |boxEnergy ω n| < σ
            · have hsq : boxEnergy ω n ^ 2 ≤ σ ^ 2 := by
                rw [← sq_abs (boxEnergy ω n)]
                exact pow_le_pow_left₀ (abs_nonneg _) hlt.le 2
              exact mul_le_mul_of_nonneg_right hsq (sq_nonneg _)
            · have hge : 1 ≤ |boxEnergy ω n / σ| := by
                rw [abs_div, abs_of_pos hσ_pos, one_le_div hσ_pos]
                exact not_lt.mp hlt
              have hb0 : bump (boxEnergy ω n / σ) = 0 := bump_eq_zero_of_one_le hge
              simp only [phi, hb0, zero_mul, mul_zero, zero_pow (by norm_num : 2 ≠ 0), mul_zero,
                le_refl]
        _ = σ ^ 2 * ∑ n : ClockBox ((s + 1) + (k + 1)) M, phi n ^ 2 :=
            (Finset.mul_sum _ _ _).symm
        _ = σ ^ 2 := by rw [hphi_norm, mul_one]
    -- Unitary extension W q of V_fam q for every energy q
    let W : ℝ → Op (Fin (s + 1) × Fin (k + 2)) :=
      fun q => Classical.choose (exists_unitary_extending_isometry (V_fam q) (hV_fam q))
    have hW_u : ∀ q, W q ∈ unitary (Op (Fin (s + 1) × Fin (k + 2))) :=
      fun q => (Classical.choose_spec (exists_unitary_extending_isometry (V_fam q) (hV_fam q))).1
    have hW_ext : ∀ q p a, W q p (a, Fin.last (k + 1)) = V_fam q p a :=
      fun q => (Classical.choose_spec (exists_unitary_extending_isometry (V_fam q) (hV_fam q))).2
    -- Total lattice vector and interior predicate
    let tot : Fin (s + 1) → Fin (k + 2) → ClockBox ((s + 1) + (k + 1)) M →
        (Fin ((s + 1) + (k + 1)) → ℤ) :=
      fun a i n j => boxCoord n j + vecSE a i j
    let isInt : (Fin ((s + 1) + (k + 1)) → ℤ) → Prop :=
      fun N => ∀ j, -((M - 1 : ℕ) : ℤ) ≤ N j ∧ N j ≤ ((M - 1 : ℕ) : ℤ)
    haveI : DecidablePred isInt := inferInstance
    have htot_energy : ∀ a i n, zEnergy ω (tot a i n) = boxEnergy ω n + lam a + nu i := by
      intro a i n
      have hadd : zEnergy ω (tot a i n) = boxEnergy ω n + zEnergy ω (vecSE a i) := by
        unfold boxEnergy zEnergy
        simp only [tot, Int.cast_add, add_mul, Finset.sum_add_distrib]
      rw [hadd, zEnergy_vecSE lam nu hnu_last a i]; ring
    have hInt_shift_bounds : ∀ N, isInt N → ∀ a i j,
        -(M : ℤ) ≤ N j - vecSE a i j ∧ N j - vecSE a i j ≤ (M : ℤ) := by
      intro N hN a i j
      have h1 := hN j
      have h2 := vecSE_bounds a i j
      omega
    let nOf : ∀ (N : Fin ((s + 1) + (k + 1)) → ℤ), isInt N →
        Fin (s + 1) → Fin (k + 2) → ClockBox ((s + 1) + (k + 1)) M :=
      fun N hN a i => ofBoxCoord (fun j => N j - vecSE a i j) (hInt_shift_bounds N hN a i)
    have htot_nOf : ∀ N (hN : isInt N) a i, tot a i (nOf N hN a i) = N := by
      intro N hN a i
      funext j
      have hc := congrFun (boxCoord_ofBoxCoord (fun j => N j - vecSE a i j)
        (hInt_shift_bounds N hN a i)) j
      simp only [tot, nOf]
      omega
    have htot_eq_iff : ∀ N (hN : isInt N) a i n, tot a i n = N ↔ n = nOf N hN a i := by
      intro N hN a i n
      constructor
      · intro h
        apply boxCoord_injective
        funext j
        have h1 := congrFun h j
        have h2 := congrFun (htot_nOf N hN a i) j
        simp only [tot] at h1 h2
        omega
      · intro h; subst h; exact htot_nOf N hN a i
    -- Block-diagonal energy-conserving unitary U
    let U : Op (Fin (s + 1) × (Fin (k + 2) × ClockBox ((s + 1) + (k + 1)) M)) :=
      Matrix.of fun (a₁, (i₁, n₁)) (a₂, (i₂, n₂)) =>
        if tot a₁ i₁ n₁ = tot a₂ i₂ n₂ then
          if isInt (tot a₁ i₁ n₁) then W (zEnergy ω (tot a₁ i₁ n₁)) (a₁, i₁) (a₂, i₂)
          else if a₁ = a₂ ∧ i₁ = i₂ then 1 else 0
        else 0
    have hU_unitary : U ∈ unitary (Op (Fin (s + 1) × (Fin (k + 2) × ClockBox ((s + 1) + (k + 1)) M))) := by
      have h1 : Uᴴ * U = 1 := by
        ext ⟨a₁, i₁, n₁⟩ ⟨a₂, i₂, n₂⟩
        simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.one_apply,
          Fintype.sum_prod_type]
        by_cases htot : tot a₁ i₁ n₁ = tot a₂ i₂ n₂
        · set N := tot a₁ i₁ n₁
          have htot2 : tot a₂ i₂ n₂ = N := htot.symm
          by_cases hN : isInt N
          · have hinner : ∀ a' i',
                ∑ n' : ClockBox ((s + 1) + (k + 1)) M,
                  star (U (a', (i', n')) (a₁, (i₁, n₁))) * U (a', (i', n')) (a₂, (i₂, n₂)) =
                star (W (zEnergy ω N) (a', i') (a₁, i₁)) * W (zEnergy ω N) (a', i') (a₂, i₂) := by
              intro a' i'
              rw [Finset.sum_eq_single (nOf N hN a' i')]
              · simp only [U, Matrix.of_apply, htot_nOf N hN a' i', htot2, N, hN, ↓reduceIte]
              · intro n' _ hn'
                have hne : tot a' i' n' ≠ N := fun h => hn' ((htot_eq_iff N hN a' i' n').mp h)
                simp only [U, Matrix.of_apply, N, hne, ↓reduceIte, star_zero, zero_mul]
              · intro h; exact absurd (Finset.mem_univ _) h
            simp_rw [hinner]
            have hWW := congrArg (fun M => M (a₁, i₁) (a₂, i₂))
              (unitary_conjTranspose_mul (hW_u (zEnergy ω N)))
            simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.one_apply,
              Fintype.sum_prod_type, Prod.mk.injEq] at hWW
            rw [hWW]
            have hiff : (a₁ = a₂ ∧ i₁ = i₂) ↔ (a₁, (i₁, n₁)) = (a₂, (i₂, n₂)) := by
              constructor
              · rintro ⟨rfl, rfl⟩
                have hn : n₁ = n₂ := by
                  apply boxCoord_injective
                  funext j
                  have hj := congrFun htot j
                  simp only [N, tot] at hj; omega
                subst hn; rfl
              · intro h; cases h; exact ⟨rfl, rfl⟩
            by_cases h : a₁ = a₂ ∧ i₁ = i₂
            · rw [if_pos h, if_pos (hiff.mp h)]
            · have h' : (a₁, (i₁, n₁)) ≠ (a₂, (i₂, n₂)) := fun heq => h (hiff.mpr heq)
              rw [if_neg h, if_neg h']
          · -- Boundary sector: U acts as identity
            have hsingle : ∀ a' i' n',
                star (U (a', (i', n')) (a₁, (i₁, n₁))) * U (a', (i', n')) (a₂, (i₂, n₂)) =
                if a' = a₁ ∧ i' = i₁ ∧ n' = n₁ then
                  if a₁ = a₂ ∧ i₁ = i₂ then 1 else 0
                else 0 := by
              intro a' i' n'
              by_cases hp : a' = a₁ ∧ i' = i₁ ∧ n' = n₁
              · rcases hp with ⟨rfl, rfl, rfl⟩
                simp only [U, Matrix.of_apply, htot2, N, hN, ↓reduceIte, and_self, star_one, one_mul]
              · have hzero : U (a', (i', n')) (a₁, (i₁, n₁)) = 0 := by
                  simp only [U, Matrix.of_apply]
                  split_ifs with h1 h2 h3
                  · rw [h1] at h2; exact absurd h2 hN
                  · exfalso; apply hp
                    rcases h3 with ⟨rfl, rfl⟩
                    refine ⟨rfl, rfl, boxCoord_injective ?_⟩
                    funext j
                    have hj := congrFun h1 j
                    simp only [tot] at hj; omega
                  · rfl
                  · rfl
                simp [hp, hzero]
            simp_rw [hsingle]
            rw [Finset.sum_eq_single a₁]
            · rw [Finset.sum_eq_single i₁]
              · rw [Finset.sum_eq_single n₁]
                · simp only [and_self, ↓reduceIte]
                  have hiff : (a₁ = a₂ ∧ i₁ = i₂) ↔ (a₁, (i₁, n₁)) = (a₂, (i₂, n₂)) := by
                    constructor
                    · rintro ⟨rfl, rfl⟩
                      have hn : n₁ = n₂ := by
                        apply boxCoord_injective
                        funext j
                        have hj := congrFun htot j
                        simp only [N, tot] at hj; omega
                      subst hn; rfl
                    · intro h; cases h; exact ⟨rfl, rfl⟩
                  by_cases h : a₁ = a₂ ∧ i₁ = i₂
                  · rw [if_pos h, if_pos (hiff.mp h)]
                  · have h' : (a₁, (i₁, n₁)) ≠ (a₂, (i₂, n₂)) := fun heq => h (hiff.mpr heq)
                    rw [if_neg h, if_neg h']
                · intro n' _ hn'; simp [hn']
                · intro h; exact absurd (Finset.mem_univ _) h
              · intro i' _ hi'; simp [hi']
              · intro h; exact absurd (Finset.mem_univ _) h
            · intro a' _ ha'; simp [ha']
            · intro h; exact absurd (Finset.mem_univ _) h
        · have hne : (a₁, (i₁, n₁)) ≠ (a₂, (i₂, n₂)) := by
            intro h; cases h; exact htot rfl
          simp only [hne, ↓reduceIte]
          refine Finset.sum_eq_zero fun a' _ => Finset.sum_eq_zero fun i' _ =>
            Finset.sum_eq_zero fun n' _ => ?_
          by_cases h1 : tot a' i' n' = tot a₁ i₁ n₁
          · have h2 : tot a' i' n' ≠ tot a₂ i₂ n₂ := by rw [h1]; exact htot
            simp [U, h2]
          · simp [U, h1]
      exact ⟨h1, mul_eq_one_comm.mp h1⟩
    -- Exact energy conservation: Commute U (H_S ⊗ 1 + 1 ⊗ H_R)
    have hComm : Commute U
        (Matrix.diagonal (fun a => (lam a : ℂ)) ⊗ₖ
          (1 : Op (Fin (k + 2) × ClockBox ((s + 1) + (k + 1)) M)) +
        (1 : Op (Fin (s + 1))) ⊗ₖ H_R) := by
      set H_tot : Op (Fin (s + 1) × (Fin (k + 2) × ClockBox ((s + 1) + (k + 1)) M)) :=
        Matrix.diagonal (fun a => (lam a : ℂ)) ⊗ₖ
          (1 : Op (Fin (k + 2) × ClockBox ((s + 1) + (k + 1)) M)) +
        (1 : Op (Fin (s + 1))) ⊗ₖ H_R
      have hHtot_diag : H_tot = Matrix.diagonal (fun p : Fin (s + 1) × (Fin (k + 2) × ClockBox ((s + 1) + (k + 1)) M) =>
          ((zEnergy ω (tot p.1 p.2.1 p.2.2) : ℝ) : ℂ)) := by
        ext ⟨a₁, i₁, n₁⟩ ⟨a₂, i₂, n₂⟩
        by_cases ha : a₁ = a₂ <;> by_cases hi : i₁ = i₂ <;> by_cases hn : n₁ = n₂
        · subst ha; subst hi; subst hn
          simp only [H_tot, H_R, Matrix.add_apply, Matrix.kroneckerMap_apply, Matrix.diagonal_apply_eq,
            Matrix.one_apply_eq, mul_one, one_mul, htot_energy]
          push_cast; ring
        · subst ha; subst hi; simp [H_tot, H_R, hn]
        · subst ha; subst hn; simp [H_tot, H_R, hi]
        · subst ha; simp [H_tot, H_R, hi, hn]
        · subst hi; subst hn; simp [H_tot, H_R, ha]
        · subst hi; simp [H_tot, H_R, ha, hn]
        · subst hn; simp [H_tot, H_R, ha, hi]
        · simp [H_tot, H_R, ha, hi, hn]
      rw [Commute, SemiconjBy, hHtot_diag]
      ext ⟨a₁, i₁, n₁⟩ ⟨a₂, i₂, n₂⟩
      simp only [Matrix.mul_diagonal, Matrix.diagonal_mul]
      by_cases htot : tot a₁ i₁ n₁ = tot a₂ i₂ n₂
      · rw [htot]; ring
      · simp [U, htot]
    -- Ideal Stinespring isometry V_ideal = V ⊗ |phi⟩
    let V_ideal : Matrix (Fin (s + 1) × (Fin (k + 2) × ClockBox ((s + 1) + (k + 1)) M))
        (Fin (s + 1)) ℂ :=
      Matrix.of fun (a', (i', n)) a => paddedStinespring K (a', i') a * (phi n : ℂ)
    have hV_ideal_iso : V_idealᴴ * V_ideal = 1 := by
      ext a₁ a₂
      simp only [V_ideal, Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.of_apply,
        Matrix.one_apply, Fintype.sum_prod_type]
      have hterm : ∀ a' i',
          ∑ n : ClockBox ((s + 1) + (k + 1)) M,
            star (paddedStinespring K (a', i') a₁ * (phi n : ℂ)) *
              (paddedStinespring K (a', i') a₂ * (phi n : ℂ)) =
          star (paddedStinespring K (a', i') a₁) * paddedStinespring K (a', i') a₂ := by
        intro a' i'
        have h1 : ∀ n, star (paddedStinespring K (a', i') a₁ * (phi n : ℂ)) *
            (paddedStinespring K (a', i') a₂ * (phi n : ℂ)) =
            (star (paddedStinespring K (a', i') a₁) * paddedStinespring K (a', i') a₂) *
              ((phi n ^ 2 : ℝ) : ℂ) := by
          intro n
          rw [star_mul', Complex.star_def, Complex.conj_ofReal]
          push_cast; ring
        simp_rw [h1, ← Finset.mul_sum, ← Complex.ofReal_sum, hphi_norm, Complex.ofReal_one,
          mul_one]
      simp_rw [hterm]
      have hV := congrArg (fun M => M a₁ a₂) (paddedStinespring_isometry K hTP)
      simpa [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.one_apply,
        Fintype.sum_prod_type] using hV
    have htgt : ∀ X : Op (Fin (s + 1)),
        krausChannel K X = partialTraceRight (V_ideal * X * V_idealᴴ) := by
      intro X
      rw [paddedStinespring_channel K X]
      ext a₁ a₂
      simp only [partialTraceRight, V_ideal, Matrix.of_apply, Matrix.mul_apply,
        Matrix.conjTranspose_apply, Fintype.sum_prod_type]
      refine Finset.sum_congr rfl fun i' _ => ?_
      have hterm : ∀ n : ClockBox ((s + 1) + (k + 1)) M,
          ∑ b₂ : Fin (s + 1),
            (∑ b₁ : Fin (s + 1), paddedStinespring K (a₁, i') b₁ * (phi n : ℂ) * X b₁ b₂) *
            star (paddedStinespring K (a₂, i') b₂ * (phi n : ℂ)) =
          ((phi n ^ 2 : ℝ) : ℂ) *
            ∑ b₂ : Fin (s + 1),
              (∑ b₁ : Fin (s + 1), paddedStinespring K (a₁, i') b₁ * X b₁ b₂) *
              star (paddedStinespring K (a₂, i') b₂) := by
        intro n
        rw [Finset.mul_sum]
        refine Finset.sum_congr rfl fun b₂ _ => ?_
        rw [star_mul', Complex.star_def, Complex.conj_ofReal, Finset.sum_mul, Finset.sum_mul,
          Finset.mul_sum]
        refine Finset.sum_congr rfl fun b₁ _ => by push_cast; ring
      simp_rw [hterm, ← Finset.sum_mul, ← Complex.ofReal_sum, hphi_norm, Complex.ofReal_one,
        one_mul]
    -- Compute V_out and decompose V_out - V_ideal = D₁ + D₂ + D₃
    let V_out : Matrix (Fin (s + 1) × (Fin (k + 2) × ClockBox ((s + 1) + (k + 1)) M))
        (Fin (s + 1)) ℂ :=
      Matrix.of fun p a => ∑ y : Fin (k + 2) × ClockBox ((s + 1) + (k + 1)) M, U p (a, y) * v y
    have hV_out_int : ∀ a' i' n a (hN : isInt (tot a' i' n)),
        V_out (a', (i', n)) a =
        V_fam (boxEnergy ω n + lam a' + nu i') (a', i') a *
          (phi (nOf (tot a' i' n) hN a (Fin.last (k + 1))) : ℂ) := by
      intro a' i' n a hN
      simp only [V_out, Matrix.of_apply, Fintype.sum_prod_type]
      rw [Finset.sum_eq_single (Fin.last (k + 1))]
      · rw [Finset.sum_eq_single (nOf (tot a' i' n) hN a (Fin.last (k + 1)))]
        · simp only [U, v, Matrix.of_apply, htot_nOf _ hN, hN, ↓reduceIte, hW_ext, htot_energy]
        · intro n' _ hn'
          have hne : tot a' i' n ≠ tot a (Fin.last (k + 1)) n' :=
            fun h => hn' ((htot_eq_iff _ hN a (Fin.last (k + 1)) n').mp h.symm)
          simp [U, hne]
        · intro h; exact absurd (Finset.mem_univ _) h
      · intro i _ hi; simp [v, hi]
      · intro h; exact absurd (Finset.mem_univ _) h
    have hV_out_bdry : ∀ a' i' n a, ¬ isInt (tot a' i' n) →
        V_out (a', (i', n)) a =
        if a' = a ∧ i' = Fin.last (k + 1) then (phi n : ℂ) else 0 := by
      intro a' i' n a hN
      simp only [V_out, Matrix.of_apply, Fintype.sum_prod_type]
      rw [Finset.sum_eq_single (Fin.last (k + 1))]
      · by_cases hmatch : a' = a ∧ i' = Fin.last (k + 1)
        · rcases hmatch with ⟨rfl, rfl⟩
          rw [Finset.sum_eq_single n]
          · simp [U, v, hN]
          · intro n' _ hn'
            have hne : tot a' (Fin.last (k + 1)) n ≠ tot a' (Fin.last (k + 1)) n' := by
              intro h; apply hn'; apply boxCoord_injective; funext j
              have hj := congrFun h j; simp only [tot] at hj; omega
            simp [U, hne]
          · intro h; exact absurd (Finset.mem_univ _) h
        · simp only [hmatch, ↓reduceIte]
          refine Finset.sum_eq_zero fun n' _ => ?_
          simp [U, hN, hmatch]
      · intro i _ hi; simp [v, hi]
      · intro h; exact absurd (Finset.mem_univ _) h
    have hnOf_energy : ∀ a' i' n a (hN : isInt (tot a' i' n)),
        boxEnergy ω (nOf (tot a' i' n) hN a (Fin.last (k + 1))) =
        boxEnergy ω n + lam a' + nu i' - lam a := by
      intro a' i' n a hN
      have h1 := htot_energy a (Fin.last (k + 1)) (nOf (tot a' i' n) hN a (Fin.last (k + 1)))
      rw [htot_nOf _ hN, htot_energy, hnu_last, add_zero] at h1
      linarith
    let D₁ : Matrix (Fin (s + 1) × (Fin (k + 2) × ClockBox ((s + 1) + (k + 1)) M))
        (Fin (s + 1)) ℂ :=
      Matrix.of fun (a', (i', n)) a =>
        if isInt (tot a' i' n) then
          (((Real.sqrt Z)⁻¹ * S n : ℝ) : ℂ) *
            (V_fam (boxEnergy ω n + lam a' + nu i') (a', i') a *
              (bump ((boxEnergy ω n + lam a' + nu i' - lam a) / σ) : ℂ) -
             paddedStinespring K (a', i') a * (bump (boxEnergy ω n / σ) : ℂ))
        else 0
    let D₂ : Matrix (Fin (s + 1) × (Fin (k + 2) × ClockBox ((s + 1) + (k + 1)) M))
        (Fin (s + 1)) ℂ :=
      Matrix.of fun (a', (i', n)) a =>
        if hN : isInt (tot a' i' n) then
          (((Real.sqrt Z)⁻¹ * (S (nOf (tot a' i' n) hN a (Fin.last (k + 1))) - S n) : ℝ) : ℂ) *
            V_fam (boxEnergy ω n + lam a' + nu i') (a', i') a *
            (bump ((boxEnergy ω n + lam a' + nu i' - lam a) / σ) : ℂ)
        else 0
    let D₃ : Matrix (Fin (s + 1) × (Fin (k + 2) × ClockBox ((s + 1) + (k + 1)) M))
        (Fin (s + 1)) ℂ :=
      Matrix.of fun (a', (i', n)) a =>
        if isInt (tot a' i' n) then 0
        else (if a' = a ∧ i' = Fin.last (k + 1) then (phi n : ℂ) else 0) -
          paddedStinespring K (a', i') a * (phi n : ℂ)
    have hsplit_mat : V_out - V_ideal = D₁ + D₂ + D₃ := by
      ext ⟨a', i', n⟩ a
      simp only [Matrix.sub_apply, Matrix.add_apply, D₁, D₂, D₃, V_ideal, Matrix.of_apply]
      by_cases hN : isInt (tot a' i' n)
      · rw [hV_out_int a' i' n a hN]
        simp only [hN, ↓reduceIte, ↓reduceDIte, add_zero, phi, hnOf_energy a' i' n a hN]
        push_cast; ring
      · rw [hV_out_bdry a' i' n a hN]
        simp only [hN, ↓reduceIte, ↓reduceDIte, zero_add]
    -- Bound 1: frobNorm D₁ ≤ 11 * E₁
    have hD₁_bound : frobNorm D₁ ≤ 11 * E₁ := by
      have hsq : frobSq D₁ ≤ (11 * E₁) ^ 2 := by
        have hreord : frobSq D₁ =
            ∑ n : ClockBox ((s + 1) + (k + 1)) M,
              ∑ a' : Fin (s + 1), ∑ i' : Fin (k + 2), ∑ a : Fin (s + 1),
                Complex.normSq (D₁ (a', (i', n)) a) := by
          unfold frobSq
          simp only [Fintype.sum_prod_type]
          rw [Finset.sum_comm]
          conv_lhs => arg 2; ext i'; rw [Finset.sum_comm]
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun n _ => ?_
          rw [Finset.sum_comm]
        have hslice : ∀ n : ClockBox ((s + 1) + (k + 1)) M,
            ∑ a' : Fin (s + 1), ∑ i' : Fin (k + 2), ∑ a : Fin (s + 1),
              Complex.normSq (D₁ (a', (i', n)) a) ≤
            Z⁻¹ * E₁ ^ 2 * (if |boxEnergy ω n| ≤ 3 * σ / 2 then S n ^ 2 else 0) := by
          intro n
          by_cases hE : |boxEnergy ω n| ≤ 3 * σ / 2
          · simp only [hE, ↓reduceIte]
            have hle_1D :
                ∑ a' : Fin (s + 1), ∑ i' : Fin (k + 2), ∑ a : Fin (s + 1),
                  Complex.normSq (D₁ (a', (i', n)) a) ≤
                (Z⁻¹ * S n ^ 2) *
                  frobSq (Matrix.of fun (p : Fin (s + 1) × Fin (k + 2)) (a : Fin (s + 1)) =>
                    V_fam (boxEnergy ω n + lam p.1 + nu p.2) p a *
                      (bump ((boxEnergy ω n + lam p.1 + nu p.2 - lam a) / σ) : ℂ) -
                    paddedStinespring K p a * (bump (boxEnergy ω n / σ) : ℂ)) := by
              unfold frobSq
              simp only [Fintype.sum_prod_type]
              rw [Finset.mul_sum]
              refine Finset.sum_le_sum fun a' _ => ?_
              rw [Finset.mul_sum]
              refine Finset.sum_le_sum fun i' _ => ?_
              rw [Finset.mul_sum]
              refine Finset.sum_le_sum fun a _ => ?_
              simp only [D₁, Matrix.of_apply]
              split_ifs
              · rw [map_mul]
                have hcoeff : Complex.normSq (((Real.sqrt Z)⁻¹ * S n : ℝ) : ℂ) =
                    Z⁻¹ * S n ^ 2 := by
                  rw [Complex.normSq_ofReal]
                  have : ((Real.sqrt Z)⁻¹ * S n) * ((Real.sqrt Z)⁻¹ * S n) =
                      ((Real.sqrt Z) ^ 2)⁻¹ * S n ^ 2 := by ring
                  rw [this, Real.sq_sqrt hZ_pos.le]
                rw [hcoeff]
              · simp only [map_zero]
                exact mul_nonneg (by positivity) (Complex.normSq_nonneg _)
            have h1D_sq :
                frobSq (Matrix.of fun (p : Fin (s + 1) × Fin (k + 2)) (a : Fin (s + 1)) =>
                  V_fam (boxEnergy ω n + lam p.1 + nu p.2) p a *
                    (bump ((boxEnergy ω n + lam p.1 + nu p.2 - lam a) / σ) : ℂ) -
                  paddedStinespring K p a * (bump (boxEnergy ω n / σ) : ℂ)) ≤ E₁ ^ 2 := by
              rw [← frobNorm_sq]
              exact pow_le_pow_left₀ (frobNorm_nonneg _) (h1D (boxEnergy ω n)) 2
            calc ∑ a', ∑ i', ∑ a, Complex.normSq (D₁ (a', (i', n)) a)
                ≤ (Z⁻¹ * S n ^ 2) * E₁ ^ 2 :=
                  hle_1D.trans (mul_le_mul_of_nonneg_left h1D_sq (by positivity))
              _ = Z⁻¹ * E₁ ^ 2 * S n ^ 2 := by ring
          · simp only [hE, ↓reduceIte, mul_zero]
            have hgt : 3 * σ / 2 < |boxEnergy ω n| := not_le.mp hE
            have hzero : ∀ a' i' a, D₁ (a', (i', n)) a = 0 := by
              intro a' i' a
              have h1 : 1 ≤ |boxEnergy ω n / σ| := by
                rw [abs_div, abs_of_pos hσ_pos, one_le_div hσ_pos]; linarith
              have h2 : 1 ≤ |(boxEnergy ω n + lam a' + nu i' - lam a) / σ| := by
                rw [abs_div, abs_of_pos hσ_pos, one_le_div hσ_pos]
                have htri : |boxEnergy ω n| - |lam a' + nu i' - lam a| ≤
                    |boxEnergy ω n + lam a' + nu i' - lam a| := by
                  have h := abs_add_le (boxEnergy ω n + lam a' + nu i' - lam a)
                    (-(lam a' + nu i' - lam a))
                  have hrew : boxEnergy ω n + lam a' + nu i' - lam a +
                      -(lam a' + nu i' - lam a) = boxEnergy ω n := by ring
                  rw [hrew, abs_neg] at h
                  linarith
                linarith [hdiff_half a' i' a]
              simp only [D₁, Matrix.of_apply, bump_eq_zero_of_one_le h1,
                bump_eq_zero_of_one_le h2, Complex.ofReal_zero, mul_zero, sub_self, ite_self]
            simp [hzero]
        rw [hreord]
        calc ∑ n, ∑ a', ∑ i', ∑ a, Complex.normSq (D₁ (a', (i', n)) a)
            ≤ ∑ n, Z⁻¹ * E₁ ^ 2 * (if |boxEnergy ω n| ≤ 3 * σ / 2 then S n ^ 2 else 0) :=
              Finset.sum_le_sum fun n _ => hslice n
          _ = Z⁻¹ * E₁ ^ 2 * ∑ n, (if |boxEnergy ω n| ≤ 3 * σ / 2 then S n ^ 2 else 0) :=
              (Finset.mul_sum _ _ _).symm
          _ ≤ Z⁻¹ * E₁ ^ 2 * (105 * Z) :=
              mul_le_mul_of_nonneg_left hShift_105 (by positivity)
          _ = 105 * E₁ ^ 2 := by field_simp [hZ_pos.ne']
          _ ≤ (11 * E₁) ^ 2 := by nlinarith
      calc frobNorm D₁ = Real.sqrt (frobSq D₁) := rfl
        _ ≤ Real.sqrt ((11 * E₁) ^ 2) := Real.sqrt_le_sqrt hsq
        _ = 11 * E₁ := Real.sqrt_sq (by linarith)
    -- Bound 2: frobNorm D₂ ≤ E₁
    have hD₂_bound : frobNorm D₂ ≤ E₁ := by
      have hsq : frobSq D₂ ≤ E₁ ^ 2 := by
        have hreord : frobSq D₂ =
            ∑ n : ClockBox ((s + 1) + (k + 1)) M,
              ∑ a' : Fin (s + 1), ∑ i' : Fin (k + 2), ∑ a : Fin (s + 1),
                Complex.normSq (D₂ (a', (i', n)) a) := by
          unfold frobSq
          simp only [Fintype.sum_prod_type]
          rw [Finset.sum_comm]
          conv_lhs => arg 2; ext i'; rw [Finset.sum_comm]
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun n _ => ?_
          rw [Finset.sum_comm]
        have hS_shift : ∀ a' i' n a (hN : isInt (tot a' i' n)),
            |S (nOf (tot a' i' n) hN a (Fin.last (k + 1))) - S n| ≤ (r⁻¹ ^ 3 - 1) * S n := by
          intro a' i' n a hN
          set n_in := nOf (tot a' i' n) hN a (Fin.last (k + 1))
          have hcoord_diff : ∀ j, boxCoord n_in j - boxCoord n j =
              vecSE a' i' j - vecSE a (Fin.last (k + 1)) j := by
            intro j
            have hc := congrFun (htot_nOf (tot a' i' n) hN a (Fin.last (k + 1))) j
            change tot a (Fin.last (k + 1)) n_in j = tot a' i' n j at hc
            simp only [tot] at hc
            omega
          have hl1_le1 : boxL1 n_in ≤ boxL1 n + 3 := by
            calc boxL1 n_in
                ≤ ∑ j, ((boxCoord n j).natAbs + (vecSE a' i' j - vecSE a (Fin.last (k + 1)) j).natAbs) := by
                  refine Finset.sum_le_sum fun j _ => ?_
                  have := hcoord_diff j; omega
              _ = boxL1 n + ∑ j, (vecSE a' i' j - vecSE a (Fin.last (k + 1)) j).natAbs :=
                  Finset.sum_add_distrib
              _ ≤ boxL1 n + 3 := Nat.add_le_add_left (vecSE_sub_l1_le_three a' a i') _
          have hl1_le2 : boxL1 n ≤ boxL1 n_in + 3 := by
            calc boxL1 n
                ≤ ∑ j, ((boxCoord n_in j).natAbs + (vecSE a' i' j - vecSE a (Fin.last (k + 1)) j).natAbs) := by
                  refine Finset.sum_le_sum fun j _ => ?_
                  have := hcoord_diff j; omega
              _ = boxL1 n_in + ∑ j, (vecSE a' i' j - vecSE a (Fin.last (k + 1)) j).natAbs :=
                  Finset.sum_add_distrib
              _ ≤ boxL1 n_in + 3 := Nat.add_le_add_left (vecSE_sub_l1_le_three a' a i') _
          have hS_upper : S n_in ≤ r⁻¹ ^ 3 * S n := by
            have h1 : r ^ (boxL1 n_in + 3) ≤ r ^ boxL1 n :=
              pow_le_pow_of_le_one hr_pos.le hr_hi.le hl1_le2
            rw [pow_add] at h1
            have hr3_pos : 0 < r ^ 3 := by positivity
            calc S n_in = r⁻¹ ^ 3 * (r ^ boxL1 n_in * r ^ 3) := by
                  simp only [S]; field_simp [hr_pos.ne']
              _ ≤ r⁻¹ ^ 3 * S n := mul_le_mul_of_nonneg_left h1 (by positivity)
          have hS_lower : r ^ 3 * S n ≤ S n_in := by
            have h1 : r ^ (boxL1 n + 3) ≤ r ^ boxL1 n_in :=
              pow_le_pow_of_le_one hr_pos.le hr_hi.le hl1_le1
            rw [pow_add] at h1
            simpa [S, mul_comm] using h1
          have hr3_le1 : r ^ 3 ≤ 1 := pow_le_one₀ hr_pos.le hr_hi.le
          have hr3_sym : 1 - r ^ 3 ≤ r⁻¹ ^ 3 - 1 := by
            have hne : r ^ 3 ≠ 0 := by positivity
            have hsq_nn : 0 ≤ (1 - r ^ 3) ^ 2 := sq_nonneg _
            have hrew : (r⁻¹ ^ 3 - 1) - (1 - r ^ 3) = (1 - r ^ 3) ^ 2 / r ^ 3 := by
              field_simp [hr_pos.ne']
            have hge0 : 0 ≤ (1 - r ^ 3) ^ 2 / r ^ 3 := div_nonneg hsq_nn (by positivity)
            linarith
          rw [abs_le]
          constructor
          · have : (1 - r ^ 3) * S n ≤ (r⁻¹ ^ 3 - 1) * S n :=
              mul_le_mul_of_nonneg_right hr3_sym (by positivity)
            linarith
          · linarith
        have hslice : ∀ n : ClockBox ((s + 1) + (k + 1)) M,
            ∑ a' : Fin (s + 1), ∑ i' : Fin (k + 2), ∑ a : Fin (s + 1),
              Complex.normSq (D₂ (a', (i', n)) a) ≤
            Z⁻¹ * N_ent * (r⁻¹ ^ 3 - 1) ^ 2 *
              (if |boxEnergy ω n| ≤ 3 * σ / 2 then S n ^ 2 else 0) := by
          intro n
          by_cases hE : |boxEnergy ω n| ≤ 3 * σ / 2
          · simp only [hE, ↓reduceIte]
            have hent : ∀ a' i' a,
                Complex.normSq (D₂ (a', (i', n)) a) ≤ Z⁻¹ * (r⁻¹ ^ 3 - 1) ^ 2 * S n ^ 2 := by
              intro a' i' a
              simp only [D₂, Matrix.of_apply]
              split_ifs with hN
              · rw [← Complex.sq_norm, norm_mul, norm_mul]
                have h1 : ‖(((Real.sqrt Z)⁻¹ * (S (nOf (tot a' i' n) hN a (Fin.last (k + 1))) - S n) : ℝ) : ℂ)‖ ≤
                    (Real.sqrt Z)⁻¹ * ((r⁻¹ ^ 3 - 1) * S n) := by
                  rw [Complex.norm_real, Real.norm_eq_abs, abs_mul,
                    abs_of_pos (inv_pos.mpr hsqrtZ_pos)]
                  exact mul_le_mul_of_nonneg_left (hS_shift a' i' n a hN) (inv_nonneg.mpr hsqrtZ_pos.le)
                have h2 : ‖V_fam (boxEnergy ω n + lam a' + nu i') (a', i') a‖ ≤ 1 :=
                  entry_norm_le_one_of_isometry (hV_fam _) _ _
                have h3 : ‖(bump ((boxEnergy ω n + lam a' + nu i' - lam a) / σ) : ℂ)‖ ≤ 1 := by
                  rw [Complex.norm_real, Real.norm_eq_abs, abs_of_nonneg (bump_nonneg _)]
                  exact bump_le_one _
                have hr_inv_ge : 0 ≤ r⁻¹ ^ 3 - 1 := by
                  have h1 : 1 ≤ r⁻¹ := one_le_inv₀ hr_pos |>.mpr hr_hi.le
                  have h2 : 1 ≤ r⁻¹ ^ 3 := one_le_pow₀ h1
                  linarith
                have hprod : ‖(((Real.sqrt Z)⁻¹ * (S (nOf (tot a' i' n) hN a (Fin.last (k + 1))) - S n) : ℝ) : ℂ)‖ *
                    ‖V_fam (boxEnergy ω n + lam a' + nu i') (a', i') a‖ *
                    ‖(bump ((boxEnergy ω n + lam a' + nu i' - lam a) / σ) : ℂ)‖ ≤
                    (Real.sqrt Z)⁻¹ * ((r⁻¹ ^ 3 - 1) * S n) := by
                  calc _ ≤ ((Real.sqrt Z)⁻¹ * ((r⁻¹ ^ 3 - 1) * S n)) * 1 * 1 := by
                        refine mul_le_mul (mul_le_mul h1 h2 (norm_nonneg _) (by positivity)) h3
                          (norm_nonneg _) (by positivity)
                    _ = (Real.sqrt Z)⁻¹ * ((r⁻¹ ^ 3 - 1) * S n) := by ring
                calc _ ≤ ((Real.sqrt Z)⁻¹ * ((r⁻¹ ^ 3 - 1) * S n)) ^ 2 :=
                      pow_le_pow_left₀ (by positivity) hprod 2
                  _ = Z⁻¹ * (r⁻¹ ^ 3 - 1) ^ 2 * S n ^ 2 := by
                      rw [mul_pow, mul_pow, inv_pow, Real.sq_sqrt hZ_pos.le]; ring
              · simp only [map_zero]; positivity
            calc ∑ a', ∑ i', ∑ a, Complex.normSq (D₂ (a', (i', n)) a)
                ≤ ∑ _a' : Fin (s + 1), ∑ _i' : Fin (k + 2), ∑ _a : Fin (s + 1),
                    (Z⁻¹ * (r⁻¹ ^ 3 - 1) ^ 2 * S n ^ 2) :=
                  Finset.sum_le_sum fun a' _ => Finset.sum_le_sum fun i' _ =>
                    Finset.sum_le_sum fun a _ => hent a' i' a
              _ = Z⁻¹ * N_ent * (r⁻¹ ^ 3 - 1) ^ 2 * S n ^ 2 := by
                  simp only [Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul,
                    N_ent, Nat.cast_mul]
                  ring
          · simp only [hE, ↓reduceIte, mul_zero]
            have hgt : 3 * σ / 2 < |boxEnergy ω n| := not_le.mp hE
            have hzero : ∀ a' i' a, D₂ (a', (i', n)) a = 0 := by
              intro a' i' a
              have h2 : 1 ≤ |(boxEnergy ω n + lam a' + nu i' - lam a) / σ| := by
                rw [abs_div, abs_of_pos hσ_pos, one_le_div hσ_pos]
                have htri : |boxEnergy ω n| - |lam a' + nu i' - lam a| ≤
                    |boxEnergy ω n + lam a' + nu i' - lam a| := by
                  have h := abs_add_le (boxEnergy ω n + lam a' + nu i' - lam a)
                    (-(lam a' + nu i' - lam a))
                  have hrew : boxEnergy ω n + lam a' + nu i' - lam a +
                      -(lam a' + nu i' - lam a) = boxEnergy ω n := by ring
                  rw [hrew, abs_neg] at h
                  linarith
                linarith [hdiff_half a' i' a]
              simp only [D₂, Matrix.of_apply]
              split_ifs
              · simp [bump_eq_zero_of_one_le h2]
              · rfl
            simp [hzero]
        rw [hreord]
        calc ∑ n, ∑ a', ∑ i', ∑ a, Complex.normSq (D₂ (a', (i', n)) a)
            ≤ ∑ n, Z⁻¹ * N_ent * (r⁻¹ ^ 3 - 1) ^ 2 *
                (if |boxEnergy ω n| ≤ 3 * σ / 2 then S n ^ 2 else 0) :=
              Finset.sum_le_sum fun n _ => hslice n
          _ = Z⁻¹ * N_ent * (r⁻¹ ^ 3 - 1) ^ 2 *
                ∑ n, (if |boxEnergy ω n| ≤ 3 * σ / 2 then S n ^ 2 else 0) :=
              (Finset.mul_sum _ _ _).symm
          _ ≤ Z⁻¹ * N_ent * (r⁻¹ ^ 3 - 1) ^ 2 * (105 * Z) :=
              mul_le_mul_of_nonneg_left hShift_105 (by positivity)
          _ = 105 * N_ent * (r⁻¹ ^ 3 - 1) ^ 2 := by field_simp [hZ_pos.ne']
          _ ≤ 105 * N_ent * η_r := mul_le_mul_of_nonneg_left hr_err (by positivity)
          _ = E₁ ^ 2 := by simp only [η_r]; field_simp [hN_ent_pos.ne']
      calc frobNorm D₂ = Real.sqrt (frobSq D₂) := rfl
        _ ≤ Real.sqrt (E₁ ^ 2) := Real.sqrt_le_sqrt hsq
        _ = E₁ := Real.sqrt_sq hE₁_pos.le
    -- Bound 3: frobNorm D₃ ≤ E₁
    have hD₃_bound : frobNorm D₃ ≤ E₁ := by
      have hsq : frobSq D₃ ≤ E₁ ^ 2 := by
        have hent : ∀ a' i' n a,
            Complex.normSq (D₃ (a', (i', n)) a) ≤ 4 * (r ^ 2) ^ (M - 6 * t) := by
          intro a' i' n a
          simp only [D₃, Matrix.of_apply]
          by_cases hN : isInt (tot a' i' n)
          · simp only [hN, ↓reduceIte, map_zero]; positivity
          · simp only [hN, ↓reduceIte]
            simp only [isInt, not_forall] at hN
            obtain ⟨j, hj⟩ := hN
            have hv := vecSE_bounds a' i' j
            have hj_ge : M - 6 * t ≤ (boxCoord n j).natAbs := by
              simp only [tot] at hj; omega
            have hl_ge : M - 6 * t ≤ boxL1 n :=
              hj_ge.trans (Finset.single_le_sum (f := fun j' => (boxCoord n j').natAbs)
                (fun _ _ => Nat.zero_le _) (Finset.mem_univ j))
            have hS_le : S n ^ 2 ≤ (r ^ 2) ^ (M - 6 * t) := by
              have hr2_le1 : r ^ 2 ≤ 1 := by nlinarith
              calc S n ^ 2 = (r ^ 2) ^ boxL1 n := by simp only [S, ← pow_mul, mul_comm 2]
                _ ≤ (r ^ 2) ^ (M - 6 * t) := pow_le_pow_of_le_one (by positivity) hr2_le1 hl_ge
            have hphi_le : |phi n| ≤ S n := by
              have hinv_le1 : (Real.sqrt Z)⁻¹ ≤ 1 := by
                have h1 : 1 ≤ Real.sqrt Z := Real.one_le_sqrt.mpr hZ_ge1
                exact inv_le_one_of_one_le₀ h1
              have hphi_nn : 0 ≤ phi n := by
                simp only [phi]; exact mul_nonneg (inv_nonneg.mpr hsqrtZ_pos.le)
                  (mul_nonneg (bump_nonneg _) (by positivity))
              rw [abs_of_nonneg hphi_nn]
              calc phi n = (Real.sqrt Z)⁻¹ * (bump (boxEnergy ω n / σ) * S n) := rfl
                _ ≤ 1 * (1 * S n) := by
                    refine mul_le_mul hinv_le1 ?_ (mul_nonneg (bump_nonneg _) (by positivity)) zero_le_one
                    exact mul_le_mul_of_nonneg_right (bump_le_one _) (by positivity)
                _ = S n := by ring
            have hnorm_le : ‖(if a' = a ∧ i' = Fin.last (k + 1) then (phi n : ℂ) else 0) -
                paddedStinespring K (a', i') a * (phi n : ℂ)‖ ≤ 2 * S n := by
              have h1 : ‖if a' = a ∧ i' = Fin.last (k + 1) then (phi n : ℂ) else 0‖ ≤ S n := by
                split_ifs
                · rw [Complex.norm_real, Real.norm_eq_abs]; exact hphi_le
                · rw [norm_zero]; positivity
              have h2 : ‖paddedStinespring K (a', i') a * (phi n : ℂ)‖ ≤ S n := by
                rw [norm_mul, Complex.norm_real, Real.norm_eq_abs]
                have hv1 : ‖paddedStinespring K (a', i') a‖ ≤ 1 :=
                  entry_norm_le_one_of_isometry (paddedStinespring_isometry K hTP) _ _
                calc ‖paddedStinespring K (a', i') a‖ * |phi n|
                    ≤ 1 * S n := mul_le_mul hv1 hphi_le (abs_nonneg _) zero_le_one
                  _ = S n := one_mul _
              calc _ ≤ ‖if a' = a ∧ i' = Fin.last (k + 1) then (phi n : ℂ) else 0‖ +
                    ‖paddedStinespring K (a', i') a * (phi n : ℂ)‖ := norm_sub_le _ _
                _ ≤ 2 * S n := by linarith
            rw [← Complex.sq_norm]
            calc _ ≤ (2 * S n) ^ 2 := pow_le_pow_left₀ (norm_nonneg _) hnorm_le 2
              _ = 4 * S n ^ 2 := by ring
              _ ≤ 4 * (r ^ 2) ^ (M - 6 * t) := mul_le_mul_of_nonneg_left hS_le (by norm_num)
        unfold frobSq
        simp only [Fintype.sum_prod_type]
        calc ∑ a' : Fin (s + 1), ∑ i' : Fin (k + 2), ∑ n : ClockBox ((s + 1) + (k + 1)) M,
              ∑ a : Fin (s + 1), Complex.normSq (D₃ (a', (i', n)) a)
            ≤ ∑ _a' : Fin (s + 1), ∑ _i' : Fin (k + 2), ∑ _n : ClockBox ((s + 1) + (k + 1)) M,
              ∑ _a : Fin (s + 1), (4 * (r ^ 2) ^ (M - 6 * t)) :=
              Finset.sum_le_sum fun a' _ => Finset.sum_le_sum fun i' _ =>
                Finset.sum_le_sum fun n _ => Finset.sum_le_sum fun a _ => hent a' i' n a
          _ = 4 * N_ent * (((2 * M + 1 : ℝ) ^ ((s + 1) + (k + 1))) * (r ^ 2) ^ (M - 6 * t)) := by
              simp only [Finset.sum_const, Finset.card_univ, Fintype.card_pi, Fintype.card_fin,
                Finset.prod_const, nsmul_eq_mul, N_ent, Nat.cast_pow, Nat.cast_add, Nat.cast_mul,
                Nat.cast_ofNat, Nat.cast_one]
              ring
          _ ≤ 4 * N_ent * η_M := mul_le_mul_of_nonneg_left hM_tail2 (by positivity)
          _ = E₁ ^ 2 := by simp only [η_M]; field_simp [hN_ent_pos.ne']
      calc frobNorm D₃ = Real.sqrt (frobSq D₃) := rfl
        _ ≤ Real.sqrt (E₁ ^ 2) := Real.sqrt_le_sqrt hsq
        _ = E₁ := Real.sqrt_sq hE₁_pos.le
    have hdist : frobNorm (V_out - V_ideal) ≤ 13 * E₁ := by
      rw [hsplit_mat]
      calc frobNorm (D₁ + D₂ + D₃)
          ≤ frobNorm (D₁ + D₂) + frobNorm D₃ := frobNorm_add_le _ _
        _ ≤ frobNorm D₁ + frobNorm D₂ + frobNorm D₃ := by
            linarith [frobNorm_add_le D₁ D₂]
        _ ≤ 11 * E₁ + E₁ + E₁ := by linarith
        _ = 13 * E₁ := by ring
    obtain ⟨cost, hAch, hcost⟩ :=
      achievableCoherence_of_pure_resource β (Matrix.diagonal (fun a => (lam a : ℂ)))
        (krausChannel K) H_R hH_R_herm v hv_norm U hU_unitary hComm V_ideal hV_ideal_iso
        htgt (by linarith) hE₁_le hdist
    exact ⟨cost, hAch, hcost.trans hQFI_bound⟩

/-- Unconditional quadratic coherence upper bound (`CoherenceUpperBound 2`) for any
trace-preserving Kraus channel. -/
private lemma coherenceUpperBound_two {s k : ℕ} (β : ℝ)
    (H : Op (Fin (s + 1))) (hH : H.IsHermitian)
    (K : Fin (k + 1) → Op (Fin (s + 1))) (hTP : IsTracePreserving K) :
    CoherenceUpperBound 2 β H (krausChannel K) := by
  obtain ⟨Q, lam, hQ, hHdiag⟩ := exists_unitary_diagonal_of_isHermitian hH
  have hQHQ : Qᴴ * H * Q = Matrix.diagonal (fun a => (lam a : ℂ)) := by
    rw [hHdiag]
    calc Qᴴ * (Q * Matrix.diagonal (fun a => (lam a : ℂ)) * Qᴴ) * Q
        = (Qᴴ * Q) * Matrix.diagonal (fun a => (lam a : ℂ)) * (Qᴴ * Q) := by
          simp only [Matrix.mul_assoc]
      _ = Matrix.diagonal (fun a => (lam a : ℂ)) := by
          rw [unitary_conjTranspose_mul hQ, Matrix.one_mul, Matrix.mul_one]
  let K' : Fin (k + 1) → Op (Fin (s + 1)) := fun i => Qᴴ * K i * Q
  have hTP' : IsTracePreserving K' := by
    unfold IsTracePreserving at hTP ⊢
    have hterm : ∀ i, (K' i)ᴴ * K' i = Qᴴ * ((K i)ᴴ * K i) * Q := by
      intro i
      simp only [K', Matrix.conjTranspose_mul, Matrix.conjTranspose_conjTranspose,
        Matrix.mul_assoc]
      rw [← Matrix.mul_assoc Q Qᴴ, unitary_mul_conjTranspose hQ, Matrix.one_mul]
    simp_rw [hterm, ← Finset.sum_mul, ← Finset.mul_sum, hTP, Matrix.mul_one,
      unitary_conjTranspose_mul hQ]
  have hchan' : ∀ ρ, krausChannel K' ρ = Qᴴ * krausChannel K (Q * ρ * Qᴴ) * Q := by
    intro ρ
    unfold krausChannel
    have hterm : ∀ i, K' i * ρ * (K' i)ᴴ = Qᴴ * (K i * (Q * ρ * Qᴴ) * (K i)ᴴ) * Q := by
      intro i
      simp only [K', Matrix.conjTranspose_mul, Matrix.conjTranspose_conjTranspose,
        Matrix.mul_assoc]
    simp_rw [hterm, ← Finset.sum_mul, ← Finset.mul_sum]
  let nu : Fin (k + 2) → ℝ := fun _ => 0
  set Δ : ℝ := 1 + 2 * ∑ a : Fin (s + 1), |lam a|
  have hΔ_ge1 : 1 ≤ Δ := by
    have : 0 ≤ ∑ a : Fin (s + 1), |lam a| := Finset.sum_nonneg fun _ _ => abs_nonneg _
    linarith
  have hΔ_bound : ∀ a' i' a, |lam a' + nu i' - lam a| ≤ Δ := by
    intro a' i' a
    have h1 : |lam a'| ≤ ∑ b, |lam b| :=
      Finset.single_le_sum (f := fun b => |lam b|) (fun _ _ => abs_nonneg _) (Finset.mem_univ a')
    have h2 : |lam a| ≤ ∑ b, |lam b| :=
      Finset.single_le_sum (f := fun b => |lam b|) (fun _ _ => abs_nonneg _) (Finset.mem_univ a)
    have h3 : |lam a' + nu i' - lam a| ≤ |lam a'| + |lam a| := by
      simp only [nu, add_zero, sub_eq_add_neg]
      calc |lam a' + -lam a| ≤ |lam a'| + |-lam a| := abs_add_le _ _
        _ = |lam a'| + |lam a| := by rw [abs_neg]
    linarith
  set A : ℝ := 52 * Real.sqrt (s + 1 : ℝ) * Δ
  have hA_pos : 0 < A := by positivity
  set σ₀ : ℝ := 8 * (∑ a : Fin (s + 1), |lam a| + ∑ i : Fin (k + 2), |nu i|) + 4
  have hσ₀_pos : 0 < σ₀ := by
    have h1 : 0 ≤ ∑ a : Fin (s + 1), |lam a| := Finset.sum_nonneg fun _ _ => abs_nonneg _
    simp only [σ₀, nu, abs_zero, Finset.sum_const_zero, add_zero]
    linarith
  refine ⟨4 * A ^ 2, min 1 (A / σ₀), by positivity, lt_min zero_lt_one (div_pos hA_pos hσ₀_pos), ?_⟩
  intro ε hε_pos hε_lt
  have hε_le1 : ε ≤ 1 := (hε_lt.trans_le (min_le_left _ _)).le
  have hε_lt2 : ε < A / σ₀ := hε_lt.trans_le (min_le_right _ _)
  set σ : ℝ := A / ε
  have hσ_pos : 0 < σ := div_pos hA_pos hε_pos
  have hσ_ge : σ₀ ≤ σ := by
    have h1 : ε * σ₀ < A := (lt_div_iff₀ hσ₀_pos).mp hε_lt2
    exact (le_div_iff₀ hε_pos).mpr (by linarith)
  set E₁ : ℝ := ε / 13
  have hE₁_pos : 0 < E₁ := by positivity
  have h13E₁ : 13 * E₁ = ε := by simp only [E₁]; ring
  have h1D : ∀ q : ℝ,
      frobNorm (Matrix.of fun (p : Fin (s + 1) × Fin (k + 2)) (a : Fin (s + 1)) =>
        paddedStinespring K' p a * (bump ((q + lam p.1 + nu p.2 - lam a) / σ) : ℂ) -
        paddedStinespring K' p a * (bump (q / σ) : ℂ)) ≤ E₁ := by
    intro q
    have hb := bump_first_order_bound lam nu (paddedStinespring K')
      (paddedStinespring_isometry K' hTP') (by linarith) hσ_pos hΔ_bound q
    have heq : 4 * Real.sqrt (s + 1 : ℝ) * Δ / σ = E₁ := by
      simp only [σ, A, E₁]
      have hne1 : Real.sqrt (s + 1 : ℝ) ≠ 0 := by positivity
      have hne2 : Δ ≠ 0 := by linarith
      field_simp [hε_pos.ne', hne1, hne2]
      ring
    linarith
  obtain ⟨cost, hAch', hcost_le⟩ :=
    clock_achievable_coherence β lam nu rfl K' hTP' (fun _ => paddedStinespring K')
      (fun _ => paddedStinespring_isometry K' hTP') hσ_pos hE₁_pos (by linarith) hσ_ge h1D
  rw [h13E₁] at hAch'
  have hAch : AchievableCoherence β H (krausChannel K) ε cost := by
    apply achievableCoherence_conj_unitary β H (krausChannel K) Q hQ
    rw [hQHQ]
    have hfn : (fun ρ => Qᴴ * krausChannel K (Q * ρ * Qᴴ) * Q) = krausChannel K' :=
      funext fun ρ => (hchan' ρ).symm
    rw [hfn]
    exact hAch'
  refine ⟨cost, hAch, ?_⟩
  calc ε ^ 2 * cost ≤ ε ^ 2 * (4 * σ ^ 2) := mul_le_mul_of_nonneg_left hcost_le (sq_nonneg _)
    _ = 4 * A ^ 2 := by simp only [σ, div_pow]; field_simp [hε_pos.ne']

/-- Linear coherence upper bound (`CoherenceUpperBound 1`) under `HasFirstMomentMatch H K`. -/
private lemma coherenceUpperBound_one {s k : ℕ} (β : ℝ)
    (H : Op (Fin (s + 1))) (hH : H.IsHermitian)
    (K : Fin (k + 1) → Op (Fin (s + 1))) (hTP : IsTracePreserving K)
    (hFMM : HasFirstMomentMatch H K) :
    CoherenceUpperBound 1 β H (krausChannel K) := by
  obtain ⟨Q, lam, hQ, hHdiag⟩ := exists_unitary_diagonal_of_isHermitian hH
  have hQHQ : Qᴴ * H * Q = Matrix.diagonal (fun a => (lam a : ℂ)) := by
    rw [hHdiag]
    calc Qᴴ * (Q * Matrix.diagonal (fun a => (lam a : ℂ)) * Qᴴ) * Q
        = (Qᴴ * Q) * Matrix.diagonal (fun a => (lam a : ℂ)) * (Qᴴ * Q) := by
          simp only [Matrix.mul_assoc]
      _ = Matrix.diagonal (fun a => (lam a : ℂ)) := by
          rw [unitary_conjTranspose_mul hQ, Matrix.one_mul, Matrix.mul_one]
  set H' : Op (Fin (s + 1)) := Matrix.diagonal (fun a => (lam a : ℂ))
  let K₁ : Fin (k + 1) → Op (Fin (s + 1)) := fun i => Qᴴ * K i * Q
  have hTP₁ : IsTracePreserving K₁ := by
    unfold IsTracePreserving at hTP ⊢
    have hterm : ∀ i, (K₁ i)ᴴ * K₁ i = Qᴴ * ((K i)ᴴ * K i) * Q := by
      intro i
      simp only [K₁, Matrix.conjTranspose_mul, Matrix.conjTranspose_conjTranspose,
        Matrix.mul_assoc]
      rw [← Matrix.mul_assoc Q Qᴴ, unitary_mul_conjTranspose hQ, Matrix.one_mul]
    simp_rw [hterm, ← Finset.sum_mul, ← Finset.mul_sum, hTP, Matrix.mul_one,
      unitary_conjTranspose_mul hQ]
  have hchan₁ : ∀ ρ, krausChannel K₁ ρ = Qᴴ * krausChannel K (Q * ρ * Qᴴ) * Q := by
    intro ρ
    unfold krausChannel
    have hterm : ∀ i, K₁ i * ρ * (K₁ i)ᴴ = Qᴴ * (K i * (Q * ρ * Qᴴ) * (K i)ᴴ) * Q := by
      intro i
      simp only [K₁, Matrix.conjTranspose_mul, Matrix.conjTranspose_conjTranspose,
        Matrix.mul_assoc]
    simp_rw [hterm, ← Finset.sum_mul, ← Finset.mul_sum]
  have hFMM₁ : HasFirstMomentMatch H' K₁ := by
    obtain ⟨X, hX, hXeq⟩ := hFMM
    refine ⟨X, hX, ?_⟩
    have h1 : ∑ i, (K₁ i)ᴴ * H' * K₁ i = Qᴴ * (∑ i, (K i)ᴴ * H * K i) * Q := by
      have ht : ∀ i, (K₁ i)ᴴ * H' * K₁ i = Qᴴ * ((K i)ᴴ * H * K i) * Q := by
        intro i
        simp only [K₁, Matrix.conjTranspose_mul, Matrix.conjTranspose_conjTranspose,
          Matrix.mul_assoc]
        have hQH : Q * H' * Qᴴ = H := by
          rw [← hQHQ]
          calc Q * (Qᴴ * H * Q) * Qᴴ = (Q * Qᴴ) * H * (Q * Qᴴ) := by simp only [Matrix.mul_assoc]
            _ = H := by rw [unitary_mul_conjTranspose hQ, Matrix.one_mul, Matrix.mul_one]
        calc Qᴴ * ((K i)ᴴ * (Q * (H' * (Qᴴ * (K i * Q)))))
            = Qᴴ * ((K i)ᴴ * ((Q * H' * Qᴴ) * (K i * Q))) := by simp only [Matrix.mul_assoc]
          _ = Qᴴ * ((K i)ᴴ * (H * (K i * Q))) := by rw [hQH]
      simp_rw [ht, ← Finset.sum_mul, ← Finset.mul_sum]
    have h2 : ∑ i, ∑ j, X i j • ((K₁ i)ᴴ * K₁ j) =
        Qᴴ * (∑ i, ∑ j, X i j • ((K i)ᴴ * K j)) * Q := by
      have ht : ∀ i j, X i j • ((K₁ i)ᴴ * K₁ j) = Qᴴ * (X i j • ((K i)ᴴ * K j)) * Q := by
        intro i j
        simp only [K₁, Matrix.conjTranspose_mul, Matrix.conjTranspose_conjTranspose,
          Matrix.mul_assoc, Matrix.mul_smul, Matrix.smul_mul]
        rw [← Matrix.mul_assoc Q Qᴴ, unitary_mul_conjTranspose hQ, Matrix.one_mul]
      simp_rw [ht, ← Finset.sum_mul, ← Finset.mul_sum]
    rw [h1, h2, ← Matrix.add_mul, ← Matrix.mul_add, hXeq, hQHQ]
  obtain ⟨K', ν, hK'_chan, hTP', hFMM_diag⟩ := kraus_diagonalize_X H' K₁ hTP₁ hFMM₁
  let nu : Fin (k + 2) → ℝ := fun i => if h : i.1 < k + 1 then ν ⟨i.1, h⟩ else 0
  have hnu_last : nu (Fin.last (k + 1)) = 0 := by simp [nu]
  set V : Matrix (Fin (s + 1) × Fin (k + 2)) (Fin (s + 1)) ℂ := paddedStinespring K'
  have hV : Vᴴ * V = 1 := paddedStinespring_isometry K' hTP'
  set M : Matrix (Fin (s + 1) × Fin (k + 2)) (Fin (s + 1)) ℂ :=
    Matrix.of fun (a', i') a => ((lam a' + nu i' - lam a : ℝ) : ℂ) * V (a', i') a
  have hVM : Vᴴ * M = 0 := by
    ext a₁ a₂
    simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.zero_apply, M,
      Matrix.of_apply, Fintype.sum_prod_type]
    have hsum : ∑ a' : Fin (s + 1), ∑ i' : Fin (k + 2),
          star (V (a', i') a₁) * (((lam a' + nu i' - lam a₂ : ℝ) : ℂ) * V (a', i') a₂) =
        ((∑ r, (K' r)ᴴ * H' * K' r) + (∑ r, (ν r : ℂ) • ((K' r)ᴴ * K' r)) -
          (∑ r, (K' r)ᴴ * K' r) * H') a₁ a₂ := by
      have hLHS_r : ∀ a',
          ∑ i' : Fin (k + 2),
            star (V (a', i') a₁) * (((lam a' + nu i' - lam a₂ : ℝ) : ℂ) * V (a', i') a₂) =
          ∑ r : Fin (k + 1),
            (star (K' r a' a₁) * (lam a' : ℂ) * K' r a' a₂ +
             (ν r : ℂ) * (star (K' r a' a₁) * K' r a' a₂) -
             star (K' r a' a₁) * K' r a' a₂ * (lam a₂ : ℂ)) := by
        intro a'
        rw [Fin.sum_univ_castSucc]
        simp only [V, paddedStinespring, Matrix.of_apply, Fin.val_last, lt_self_iff_false,
          ↓reduceDIte, star_zero, zero_mul, add_zero]
        refine Finset.sum_congr rfl fun r _ => ?_
        simp only [Fin.val_castSucc, r.isLt, ↓reduceDIte, nu]
        push_cast; ring
      simp_rw [hLHS_r, Finset.sum_sub_distrib, Finset.sum_add_distrib]
      rw [Finset.sum_comm, Finset.sum_comm (f := fun a' r => (ν r : ℂ) * (star (K' r a' a₁) * K' r a' a₂)),
        Finset.sum_comm (f := fun a' r => star (K' r a' a₁) * K' r a' a₂ * (lam a₂ : ℂ))]
      simp only [Matrix.sub_apply, Matrix.add_apply, Matrix.sum_apply, Matrix.smul_apply,
        smul_eq_mul, H']
      congr 1
      · congr 1
        · refine Finset.sum_congr rfl fun r _ => ?_
          rw [Matrix.mul_apply]
          simp only [Matrix.mul_diagonal, Matrix.conjTranspose_apply]
        · refine Finset.sum_congr rfl fun r _ => ?_
          rw [Matrix.mul_apply, Finset.mul_sum]
          simp only [Matrix.conjTranspose_apply]
      · rw [Matrix.mul_diagonal, Matrix.sum_apply, Finset.sum_mul]
        refine Finset.sum_congr rfl fun r _ => ?_
        rw [Matrix.mul_apply, Finset.sum_mul]
        simp only [Matrix.conjTranspose_apply]
    rw [hsum, hFMM_diag, hTP', Matrix.one_mul, sub_self, Matrix.zero_apply]
  obtain ⟨V_st, hV_st_iso, _hV_st_0, hV_st_lip, hV_st_quad⟩ := stiefel_iso_family V M hV hVM
  set Δ : ℝ := 1 + 2 * (∑ a : Fin (s + 1), |lam a|) + ∑ i : Fin (k + 2), |nu i|
  have hΔ_ge1 : 1 ≤ Δ := by
    have h1 : 0 ≤ ∑ a : Fin (s + 1), |lam a| := Finset.sum_nonneg fun _ _ => abs_nonneg _
    have h2 : 0 ≤ ∑ i : Fin (k + 2), |nu i| := Finset.sum_nonneg fun _ _ => abs_nonneg _
    linarith
  have hΔ_diff : ∀ a' i' a, |lam a' + nu i' - lam a| ≤ Δ := by
    intro a' i' a
    have h1 : |lam a'| ≤ ∑ b, |lam b| :=
      Finset.single_le_sum (f := fun b => |lam b|) (fun _ _ => abs_nonneg _) (Finset.mem_univ a')
    have h2 : |lam a| ≤ ∑ b, |lam b| :=
      Finset.single_le_sum (f := fun b => |lam b|) (fun _ _ => abs_nonneg _) (Finset.mem_univ a)
    have h3 : |nu i'| ≤ ∑ i, |nu i| :=
      Finset.single_le_sum (f := fun i => |nu i|) (fun _ _ => abs_nonneg _) (Finset.mem_univ i')
    have h4 : |lam a' + nu i' - lam a| ≤ |lam a'| + |nu i'| + |lam a| := by
      calc |lam a' + nu i' - lam a| = |(lam a' + nu i') + (-lam a)| := by ring_nf
        _ ≤ |lam a' + nu i'| + |-lam a| := abs_add_le _ _
        _ ≤ (|lam a'| + |nu i'|) + |lam a| := by rw [abs_neg]; linarith [abs_add_le (lam a') (nu i')]
        _ = |lam a'| + |nu i'| + |lam a| := by ring
    linarith
  have hΔ_sum : ∀ a' i', |lam a' + nu i'| ≤ Δ := by
    intro a' i'
    have h1 : |lam a'| ≤ ∑ b, |lam b| :=
      Finset.single_le_sum (f := fun b => |lam b|) (fun _ _ => abs_nonneg _) (Finset.mem_univ a')
    have h2 : 0 ≤ ∑ b, |lam b| := Finset.sum_nonneg fun _ _ => abs_nonneg _
    have h3 : |nu i'| ≤ ∑ i, |nu i| :=
      Finset.single_le_sum (f := fun i => |nu i|) (fun _ _ => abs_nonneg _) (Finset.mem_univ i')
    linarith [abs_add_le (lam a') (nu i')]
  set B : ℝ := 13 * (Real.sqrt (((s + 1) * (k + 2) * (s + 1) : ℕ) : ℝ) *
    (432 * frobNorm M * Δ + 72 * frobSq M + 57 * Δ ^ 2))
  have hB_pos : 0 < B := by
    have h1 : 0 < Real.sqrt (((s + 1) * (k + 2) * (s + 1) : ℕ) : ℝ) := by positivity
    have h2 : 0 ≤ frobNorm M := frobNorm_nonneg M
    have h3 : 0 ≤ frobSq M := frobSq_nonneg M
    have h4 : 0 < 432 * frobNorm M * Δ + 72 * frobSq M + 57 * Δ ^ 2 := by nlinarith
    positivity
  set σ₀ : ℝ := 8 * (∑ a : Fin (s + 1), |lam a| + ∑ i : Fin (k + 2), |nu i|) + 4 * Δ + 4
  have hσ₀_pos : 0 < σ₀ := by
    have h1 : 0 ≤ ∑ a : Fin (s + 1), |lam a| := Finset.sum_nonneg fun _ _ => abs_nonneg _
    have h2 : 0 ≤ ∑ i : Fin (k + 2), |nu i| := Finset.sum_nonneg fun _ _ => abs_nonneg _
    linarith
  refine ⟨4 * B, min 1 (B / σ₀ ^ 2), by positivity,
    lt_min zero_lt_one (div_pos hB_pos (sq_pos_of_pos hσ₀_pos)), ?_⟩
  intro ε hε_pos hε_lt
  have hε_le1 : ε ≤ 1 := (hε_lt.trans_le (min_le_left _ _)).le
  have hε_lt2 : ε < B / σ₀ ^ 2 := hε_lt.trans_le (min_le_right _ _)
  set σ : ℝ := Real.sqrt (B / ε)
  have hσ_pos : 0 < σ := Real.sqrt_pos.mpr (div_pos hB_pos hε_pos)
  have hσ_sq : σ ^ 2 = B / ε := Real.sq_sqrt (div_nonneg hB_pos.le hε_pos.le)
  have hσ_ge_σ₀ : σ₀ ≤ σ := by
    have h1 : σ₀ ^ 2 ≤ B / ε := by
      have h2 : ε * σ₀ ^ 2 < B := (lt_div_iff₀ (sq_pos_of_pos hσ₀_pos)).mp hε_lt2
      exact (le_div_iff₀ hε_pos).mpr (by linarith)
    rw [← hσ_sq] at h1
    nlinarith
  have hσ_ge_4Δ : 4 * Δ ≤ σ := by
    have h1 : 0 ≤ ∑ a : Fin (s + 1), |lam a| := Finset.sum_nonneg fun _ _ => abs_nonneg _
    have h2 : 0 ≤ ∑ i : Fin (k + 2), |nu i| := Finset.sum_nonneg fun _ _ => abs_nonneg _
    linarith
  have hσ_ge_8 : 8 * (∑ a : Fin (s + 1), |lam a| + ∑ i : Fin (k + 2), |nu i|) + 4 ≤ σ := by
    linarith
  set E₁ : ℝ := ε / 13
  have hE₁_pos : 0 < E₁ := by positivity
  have h13E₁ : 13 * E₁ = ε := by simp only [E₁]; ring
  have h1D : ∀ q : ℝ,
      frobNorm (Matrix.of fun (p : Fin (s + 1) × Fin (k + 2)) (a : Fin (s + 1)) =>
        V_st (tParam σ ((q + lam p.1 + nu p.2) / σ)) p a *
          (bump ((q + lam p.1 + nu p.2 - lam a) / σ) : ℂ) -
        paddedStinespring K' p a * (bump (q / σ) : ℂ)) ≤ E₁ := by
    intro q
    have hb := bump_stiefel_second_order_bound lam nu V M hV
      (fun a' i' a => by simp [M]) V_st hV_st_iso hV_st_lip hV_st_quad
      hΔ_ge1 hσ_ge_4Δ hΔ_diff hΔ_sum q
    have heq : Real.sqrt (((s + 1) * (k + 2) * (s + 1) : ℕ) : ℝ) *
        (432 * frobNorm M * Δ + 72 * frobSq M + 57 * Δ ^ 2) / σ ^ 2 = E₁ := by
      rw [hσ_sq]
      set C_ent : ℝ := Real.sqrt (((s + 1) * (k + 2) * (s + 1) : ℕ) : ℝ) *
        (432 * frobNorm M * Δ + 72 * frobSq M + 57 * Δ ^ 2)
      have hC_ne : C_ent ≠ 0 := by
        have h1 : 0 < Real.sqrt (((s + 1) * (k + 2) * (s + 1) : ℕ) : ℝ) := by positivity
        have h2 : 0 ≤ frobNorm M := frobNorm_nonneg M
        have h3 : 0 ≤ frobSq M := frobSq_nonneg M
        have h4 : 0 < 432 * frobNorm M * Δ + 72 * frobSq M + 57 * Δ ^ 2 := by nlinarith
        exact (mul_pos h1 h4).ne'
      have hBeq : B = 13 * C_ent := rfl
      rw [hBeq]
      simp only [E₁]
      field_simp [hε_pos.ne', hC_ne]
    exact hb.trans_eq heq
  obtain ⟨cost, hAch', hcost_le⟩ :=
    clock_achievable_coherence β lam nu hnu_last K' hTP'
      (fun q => V_st (tParam σ (q / σ))) (fun q => hV_st_iso _)
      hσ_pos hE₁_pos (by linarith) hσ_ge_8 h1D
  rw [h13E₁] at hAch'
  have hAch : AchievableCoherence β H (krausChannel K) ε cost := by
    apply achievableCoherence_conj_unitary β H (krausChannel K) Q hQ
    rw [hQHQ]
    have hfn : (fun ρ => Qᴴ * krausChannel K (Q * ρ * Qᴴ) * Q) = krausChannel K' := by
      rw [hK'_chan]
      exact funext fun ρ => (hchan₁ ρ).symm
    rw [hfn]
    exact hAch'
  refine ⟨cost, hAch, ?_⟩
  calc ε ^ 1 * cost = ε * cost := by ring
    _ ≤ ε * (4 * σ ^ 2) := mul_le_mul_of_nonneg_left hcost_le hε_pos.le
    _ = 4 * B := by rw [hσ_sq]; field_simp [hε_pos.ne']

end UpperBounds

end

end PC000287

open PC000287 in
theorem firstMomentDeterminesQuadraticCoherenceCost
    (s k : ℕ) (β : ℝ) (hβ : 0 < β) (H : Op (Fin (s + 1))) (hH : H.IsHermitian)
    (K : Fin (k + 1) → Op (Fin (s + 1))) (hTP : IsTracePreserving K)
    (hGP : krausChannel K (gibbsState β H) = gibbsState β H) :
    (HasFirstMomentMatch H K → CoherenceUpperBound 1 β H (krausChannel K)) ∧
    (¬ HasFirstMomentMatch H K →
      QuadraticCoherenceLowerBound β H (krausChannel K) ∧
      CoherenceUpperBound 2 β H (krausChannel K)) :=
  ⟨fun hFMM => PC000287.coherenceUpperBound_one β H hH K hTP hFMM,
   fun hno =>
    ⟨PC000287.quadraticCoherenceLowerBound_of_not_firstMomentMatch H K hTP hno,
     PC000287.coherenceUpperBound_two β H hH K hTP⟩⟩
