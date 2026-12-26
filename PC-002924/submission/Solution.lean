import Mathlib

open scoped BigOperators ComplexOrder Kronecker Matrix

namespace PC002924

noncomputable section

abbrev Qubit := Fin 2
abbrev Qubits (n : ℕ) := Fin n → Qubit
abbrev Register {n : ℕ} (dims : Fin n → ℕ+) := (i : Fin n) → Fin (dims i : ℕ)
abbrev Square (ι : Type) := Matrix ι ι ℂ

structure Density (ι : Type) [Fintype ι] where
  matrix : Square ι
  positive : matrix.PosSemidef
  normalized : matrix.trace = 1

structure POVM (ι outcomes : Type) [DecidableEq ι] [Fintype outcomes] where
  effect : outcomes → Square ι
  positive : ∀ a, (effect a).PosSemidef
  complete : ∑ a, effect a = 1

/-- A finite-dimensional CPTP map in Kraus form. -/
structure Channel (ι κ : Type) [DecidableEq ι] [Fintype κ] where
  count : ℕ
  kraus : Fin count → Matrix κ ι ℂ
  complete : ∑ k, (kraus k)ᴴ * kraus k = 1

def tensorMatrices {n : ℕ} {ι κ : Fin n → Type}
    (m : (i : Fin n) → Matrix (κ i) (ι i) ℂ) :
    Matrix ((i : Fin n) → κ i) ((i : Fin n) → ι i) ℂ :=
  Matrix.of fun row col => ∏ i, m i (row i) (col i)

def productKraus {n : ℕ} {ι κ : Fin n → Type}
    [∀ i, DecidableEq (ι i)] [∀ i, Fintype (κ i)]
    (maps : (i : Fin n) → Channel (ι i) (κ i))
    (k : (i : Fin n) → Fin (maps i).count) :
    Matrix ((i : Fin n) → κ i) ((i : Fin n) → ι i) ℂ :=
  tensorMatrices fun i => (maps i).kraus (k i)

def applyKraus {ι κ keys : Type} [Fintype ι] [Fintype keys]
    (ks : keys → Matrix κ ι ℂ) (x : Square ι) : Square κ :=
  ∑ k, ks k * x * (ks k)ᴴ

def applyRight {ref ι κ keys : Type} [Fintype ref] [DecidableEq ref] [Fintype ι]
    [Fintype keys] (ks : keys → Matrix κ ι ℂ) (x : Square (ref × ι)) :
    Square (ref × κ) :=
  applyKraus (fun k => (1 : Square ref) ⊗ₖ ks k) x

def applyLeft {ι κ other keys : Type} [Fintype other] [DecidableEq other] [Fintype ι]
    [Fintype keys] (ks : keys → Matrix κ ι ℂ) (x : Square (ι × other)) :
    Square (κ × other) :=
  applyKraus (fun k => ks k ⊗ₖ (1 : Square other)) x

def bellVector (ι : Type) [Fintype ι] [DecidableEq ι] : ι × ι → ℂ :=
  fun ab => if ab.1 = ab.2 then Complex.ofReal (Real.sqrt (Fintype.card ι : ℝ))⁻¹ else 0

def bellState (ι : Type) [Fintype ι] [DecidableEq ι] : Square (ι × ι) :=
  Matrix.vecMulVec (bellVector ι) (star ∘ bellVector ι)

def qubitPair : Density (Qubit × Qubit) where
  matrix := bellState Qubit
  positive := Matrix.posSemidef_vecMulVec_self_star _
  normalized := by
    simp [bellState, Matrix.trace_vecMulVec, dotProduct, Fintype.sum_prod_type, bellVector, Qubit]
    have h : (2 : ℝ) * ((Real.sqrt 2)⁻¹ * (Real.sqrt 2)⁻¹) = 1 := by
      rw [← mul_inv_rev, Real.mul_self_sqrt (by norm_num : (0 : ℝ) ≤ 2)]
      norm_num
    simpa only [Complex.ofReal_mul, Complex.ofReal_inv, Complex.ofReal_ofNat, Complex.ofReal_one]
      using congrArg Complex.ofReal h

/-- Ports A and Q share one source per site, as do ports R and B. -/
structure Dimensions (n : ℕ) where
  a : Fin n → ℕ+
  q : Fin n → ℕ+
  r : Fin n → ℕ+
  b : Fin n → ℕ+

def idealDimensions (n : ℕ) : Dimensions n :=
  ⟨fun _ => 2, fun _ => 2, fun _ => 2, fun _ => 2⟩

structure Sources {n : ℕ} (d : Dimensions n) where
  input : (i : Fin n) → Density (Fin (d.a i : ℕ) × Fin (d.q i : ℕ))
  auxiliary : (i : Fin n) → Density (Fin (d.r i : ℕ) × Fin (d.b i : ℕ))

def idealSources (n : ℕ) : Sources (idealDimensions n) :=
  ⟨fun _ => qubitPair, fun _ => qubitPair⟩

def inputState {n : ℕ} {d : Dimensions n} (src : Sources d) :
    Square (Register d.a × Register d.q) :=
  Matrix.of fun x y => ∏ i, (src.input i).matrix (x.1 i, x.2 i) (y.1 i, y.2 i)

def auxiliaryState {n : ℕ} {d : Dimensions n} (src : Sources d) :
    Square (Register d.r × Register d.b) :=
  Matrix.of fun x y => ∏ i, (src.auxiliary i).matrix (x.1 i, x.2 i) (y.1 i, y.2 i)

structure TestSize where
  referenceSettings : ℕ+
  repeaterSettings : ℕ+
  receiverSettings : ℕ+
  referenceOutcomes : ℕ+
  repeaterOutcomes : ℕ+
  receiverOutcomes : ℕ+

abbrev Settings (n : ℕ) (s : TestSize) :=
  (Fin n → Fin (s.referenceSettings : ℕ)) ×
    (Fin n → Fin (s.repeaterSettings : ℕ)) × Fin (s.receiverSettings : ℕ)

abbrev Outcomes (n : ℕ) (s : TestSize) :=
  (Fin n → Fin (s.referenceOutcomes : ℕ)) ×
    (Fin n → Fin (s.repeaterOutcomes : ℕ)) × Fin (s.receiverOutcomes : ℕ)

structure Measurements {n : ℕ} (d : Dimensions n) (s : TestSize) where
  reference : (i : Fin n) → Fin (s.referenceSettings : ℕ) →
    POVM (Fin (d.a i : ℕ)) (Fin (s.referenceOutcomes : ℕ))
  repeater : (i : Fin n) → Fin (s.repeaterSettings : ℕ) →
    POVM (Fin (d.q i : ℕ) × Fin (d.r i : ℕ)) (Fin (s.repeaterOutcomes : ℕ))
  receiver : Fin (s.receiverSettings : ℕ) →
    POVM (Register d.b) (Fin (s.receiverOutcomes : ℕ))

def jointEffect {n : ℕ} {d : Dimensions n} {s : TestSize}
    (m : Measurements d s) (x : Settings n s) (o : Outcomes n s) :
    Square ((Register d.a × Register d.q) × (Register d.r × Register d.b)) :=
  Matrix.of fun ((a, q), (r, b)) ((a', q'), (r', b')) =>
    (∏ i, ((m.reference i (x.1 i)).effect (o.1 i)) (a i) (a' i)) *
    (∏ i, ((m.repeater i (x.2.1 i)).effect (o.2.1 i)) (q i, r i) (q' i, r' i)) *
    ((m.receiver x.2.2).effect o.2.2) b b'

def correlations {n : ℕ} {d : Dimensions n} {s : TestSize}
    (src : Sources d) (m : Measurements d s)
    (routed : Square (Register d.a × Register d.q)) :
    Settings n s → Outcomes n s → ℝ :=
  fun x o => ((jointEffect m x o * (routed ⊗ₖ auxiliaryState src)).trace).re

def unitaryOutput {n : ℕ} (u : Square (Qubits n)) :
    Square (Qubits n × Qubits n) :=
  applyRight (fun _ : Unit => u) (inputState (idealSources n))

def IsUnitary {ι : Type} [Fintype ι] [DecidableEq ι] (u : Square ι) : Prop :=
  uᴴ * u = 1

/-- With fixed ideal apparatus, the gate route distinguishes all relative phases. -/
def ResolvesPhases {n : ℕ} {s : TestSize} (m : Measurements (idealDimensions n) s)
    (u : Square (Qubits n)) : Prop :=
  ∀ v : Square (Qubits n), IsUnitary v →
    correlations (idealSources n) m (unitaryOutput v) =
      correlations (idealSources n) m (unitaryOutput u) →
    ∃ phase : ℂ, ‖phase‖ = 1 ∧ v = phase • u

def maxTV {n : ℕ} {s : TestSize} (p q : Settings n s → Outcomes n s → ℝ) : ℝ :=
  Finset.univ.sup'
    ⟨(fun _ => ⟨0, s.referenceSettings.pos⟩,
      fun _ => ⟨0, s.repeaterSettings.pos⟩, ⟨0, s.receiverSettings.pos⟩),
     Finset.mem_univ _⟩
    (fun x => (∑ o, |p x o - q x o|) / 2)

structure Interfaces {n : ℕ} (d : Dimensions n) where
  reference : (i : Fin n) → Channel (Fin (d.a i : ℕ)) Qubit
  encode : (i : Fin n) → Channel Qubit (Fin (d.q i : ℕ))
  decode : (i : Fin n) → Channel (Fin (d.q i : ℕ)) Qubit

def encodedChoi {n : ℕ} {d : Dimensions n} (maps : Interfaces d) :
    Square (Qubits n × Register d.q) :=
  applyRight (productKraus maps.encode) (bellState (Qubits n))

def effectiveChoi {n : ℕ} {d : Dimensions n} {keys : Type} [Fintype keys]
    (maps : Interfaces d) (ks : keys → Square (Register d.q)) :
    Square (Qubits n × Qubits n) :=
  applyRight (productKraus maps.decode) (applyRight ks (encodedChoi maps))

def choiVector {n : ℕ} (u : Square (Qubits n)) : Qubits n × Qubits n → ℂ :=
  fun ab => u ab.2 ab.1 * Complex.ofReal (Real.sqrt (Fintype.card (Qubits n) : ℝ))⁻¹

/-- Root fidelity to the pure normalized Choi state of the target unitary. -/
def choiFidelity {n : ℕ} (state : Square (Qubits n × Qubits n)) (u : Square (Qubits n)) : ℝ :=
  let v := choiVector u
  Real.sqrt ((∑ i, star (v i) * (state *ᵥ v) i).re)

/-- The variational bound for trace distance between two density matrices. -/
def TraceDistanceAtMost {ι : Type} [Fintype ι] [DecidableEq ι]
    (p q : Square ι) (bound : ℝ) : Prop :=
  ∀ effect : Square ι, effect.PosSemidef → (1 - effect).PosSemidef →
    |(effect * (p - q)).trace.re| ≤ bound

def dyadic (k : ℕ) : ℝ := (1 / 2 : ℝ) ^ k

end

end PC002924

/-! ============================================================================
    Module: CoreMatrix.lean
    ============================================================================ -/

namespace PC002924

noncomputable section

/-! ### Section 1: Functional calculus (`IsHermitian.cfc`), PosSemidef, Trace, Contractions -/

section FunctionalCalculus

variable {ι : Type} [Fintype ι] [DecidableEq ι]

lemma complex_ofReal_nonneg {x : ℝ} (hx : 0 ≤ x) : (0 : ℂ) ≤ (x : ℂ) :=
  Complex.nonneg_iff.mpr ⟨by simpa using hx, by simp⟩

lemma cfc_isHermitian {A : Square ι} (hA : A.IsHermitian) (f : ℝ → ℝ) :
    (hA.cfc f).IsHermitian := by
  unfold Matrix.IsHermitian.cfc
  rw [Matrix.IsHermitian, Unitary.conjStarAlgAut_apply]
  simp only [Matrix.star_eq_conjTranspose, Matrix.conjTranspose_mul,
    Matrix.conjTranspose_conjTranspose]
  have hdiag : (Matrix.diagonal (RCLike.ofReal ∘ f ∘ hA.eigenvalues) : Square ι)ᴴ =
      Matrix.diagonal (RCLike.ofReal ∘ f ∘ hA.eigenvalues) := by
    ext i j
    by_cases hij : i = j
    · subst hij; simp
    · simp [Matrix.diagonal_apply_ne _ hij, Matrix.diagonal_apply_ne _ (Ne.symm hij)]
  rw [hdiag, Matrix.mul_assoc]

lemma cfc_posSemidef {A : Square ι} (hA : A.IsHermitian) (f : ℝ → ℝ)
    (hf : ∀ i, 0 ≤ f (hA.eigenvalues i)) : (hA.cfc f).PosSemidef := by
  unfold Matrix.IsHermitian.cfc
  rw [Unitary.conjStarAlgAut_apply, Matrix.star_eq_conjTranspose]
  have hdiag : (Matrix.diagonal (RCLike.ofReal ∘ f ∘ hA.eigenvalues) : Square ι).PosSemidef := by
    apply Matrix.PosSemidef.diagonal
    intro i
    exact complex_ofReal_nonneg (hf i)
  exact hdiag.mul_mul_conjTranspose_same (hA.eigenvectorUnitary : Square ι)

lemma cfc_mul {A : Square ι} (hA : A.IsHermitian) (f g : ℝ → ℝ) :
    hA.cfc f * hA.cfc g = hA.cfc (fun x => f x * g x) := by
  unfold Matrix.IsHermitian.cfc
  rw [← map_mul, Matrix.diagonal_mul_diagonal]
  congr 1; ext i; simp [Function.comp_def]

lemma cfc_add {A : Square ι} (hA : A.IsHermitian) (f g : ℝ → ℝ) :
    hA.cfc f + hA.cfc g = hA.cfc (fun x => f x + g x) := by
  unfold Matrix.IsHermitian.cfc
  rw [← map_add]
  congr 1; ext i j
  by_cases hij : i = j
  · subst hij; simp [Function.comp_def]
  · simp [hij]

lemma cfc_sub {A : Square ι} (hA : A.IsHermitian) (f g : ℝ → ℝ) :
    hA.cfc f - hA.cfc g = hA.cfc (fun x => f x - g x) := by
  unfold Matrix.IsHermitian.cfc
  rw [← map_sub]
  congr 1; ext i j
  by_cases hij : i = j
  · subst hij; simp [Function.comp_def]
  · simp [hij]

lemma cfc_const {A : Square ι} (hA : A.IsHermitian) (c : ℝ) :
    hA.cfc (fun _ => c) = (c : ℂ) • (1 : Square ι) := by
  unfold Matrix.IsHermitian.cfc
  have h1 : Matrix.diagonal (RCLike.ofReal ∘ (fun _ => c) ∘ hA.eigenvalues : ι → ℂ) =
      (c : ℂ) • (1 : Square ι) := by
    ext i j
    by_cases hij : i = j <;> simp [hij]
  rw [h1, map_smul, map_one]

lemma cfc_id {A : Square ι} (hA : A.IsHermitian) : hA.cfc (fun x => x) = A := by
  unfold Matrix.IsHermitian.cfc
  exact hA.spectral_theorem.symm

lemma cfc_posSemidef_iff {A : Square ι} (hA : A.IsHermitian) (f : ℝ → ℝ) :
    (hA.cfc f).PosSemidef ↔ ∀ i, 0 ≤ f (hA.eigenvalues i) := by
  unfold Matrix.IsHermitian.cfc
  rw [Unitary.conjStarAlgAut_apply, Matrix.star_eq_conjTranspose]
  constructor
  · intro h i
    let U : Square ι := hA.eigenvectorUnitary.1
    have hU1 : Uᴴ * U = 1 := by
      simpa [U, Matrix.star_eq_conjTranspose] using Unitary.coe_star_mul_self hA.eigenvectorUnitary
    have h1 := h.mul_mul_conjTranspose_same Uᴴ
    have hdiag : (Matrix.diagonal (RCLike.ofReal ∘ f ∘ hA.eigenvalues) : Square ι).PosSemidef := by
      have heq : Uᴴ * (U * Matrix.diagonal (RCLike.ofReal ∘ f ∘ hA.eigenvalues) * Uᴴ) * Uᴴᴴ =
          Matrix.diagonal (RCLike.ofReal ∘ f ∘ hA.eigenvalues) := by
        rw [Matrix.conjTranspose_conjTranspose]
        calc
          Uᴴ * (U * Matrix.diagonal (RCLike.ofReal ∘ f ∘ hA.eigenvalues) * Uᴴ) * U
              = (Uᴴ * U) * Matrix.diagonal (RCLike.ofReal ∘ f ∘ hA.eigenvalues) * (Uᴴ * U) := by
                simp only [Matrix.mul_assoc]
          _ = Matrix.diagonal (RCLike.ofReal ∘ f ∘ hA.eigenvalues) := by rw [hU1]; simp
      rwa [heq] at h1
    have hdi := hdiag.diag_nonneg (i := i)
    simpa [Function.comp_def, Complex.nonneg_iff] using hdi
  · intro hf
    have hdiag : (Matrix.diagonal (RCLike.ofReal ∘ f ∘ hA.eigenvalues) : Square ι).PosSemidef := by
      apply Matrix.PosSemidef.diagonal
      intro i
      exact complex_ofReal_nonneg (hf i)
    exact hdiag.mul_mul_conjTranspose_same (hA.eigenvectorUnitary : Square ι)

def psdSqrt {A : Square ι} (hA : A.PosSemidef) : Square ι :=
  hA.isHermitian.cfc Real.sqrt

lemma psdSqrt_posSemidef {A : Square ι} (hA : A.PosSemidef) : (psdSqrt hA).PosSemidef :=
  cfc_posSemidef hA.isHermitian Real.sqrt (fun _ => Real.sqrt_nonneg _)

lemma psdSqrt_herm {A : Square ι} (hA : A.PosSemidef) : (psdSqrt hA).IsHermitian :=
  (psdSqrt_posSemidef hA).isHermitian

lemma psdSqrt_mul_self {A : Square ι} (hA : A.PosSemidef) : psdSqrt hA * psdSqrt hA = A := by
  unfold psdSqrt
  rw [cfc_mul]
  have hfun : hA.isHermitian.cfc (fun x => Real.sqrt x * Real.sqrt x) =
      hA.isHermitian.cfc (fun x => x) := by
    unfold Matrix.IsHermitian.cfc
    congr 1; ext i j
    by_cases hij : i = j
    · subst hij
      simp only [Matrix.diagonal_apply_eq, Function.comp_def, RCLike.ofReal_real_eq_id]
      exact_mod_cast Real.mul_self_sqrt (hA.eigenvalues_nonneg i)
    · simp [hij]
  rw [hfun, cfc_id]

lemma exists_psdSqrt {A : Square ι} (hA : A.PosSemidef) :
    ∃ S : Square ι, S.PosSemidef ∧ S * S = A :=
  ⟨psdSqrt hA, psdSqrt_posSemidef hA, psdSqrt_mul_self hA⟩

/-- Sign matrix `sgn(A)` of a Hermitian matrix `A`: Hermitian and unitary (`sgn(A)² = 1`). -/
def signMat {A : Square ι} (hA : A.IsHermitian) : Square ι :=
  hA.cfc (fun x => if 0 ≤ x then 1 else -1)

lemma signMat_herm {A : Square ι} (hA : A.IsHermitian) : (signMat hA).IsHermitian :=
  cfc_isHermitian hA _

lemma signMat_sq {A : Square ι} (hA : A.IsHermitian) : signMat hA * signMat hA = 1 := by
  unfold signMat
  rw [cfc_mul]
  have h1 : (fun x : ℝ => (if 0 ≤ x then (1 : ℝ) else -1) * (if 0 ≤ x then 1 else -1)) =
      fun _ => 1 := by
    ext x; split_ifs <;> norm_num
  rw [h1, cfc_const]; simp

lemma eigenvalues_abs_le_one_of_sq_le_one {A : Square ι} (hA : A.IsHermitian)
    (hsq : (1 - A * A).PosSemidef) (i : ι) : |hA.eigenvalues i| ≤ 1 := by
  have h1 : 1 - A * A = hA.cfc (fun x => 1 - x * x) := by
    rw [← cfc_sub, cfc_const, ← cfc_mul, cfc_id]; simp
  rw [h1, cfc_posSemidef_iff] at hsq
  have hi := hsq i
  have hsqle : (hA.eigenvalues i) ^ 2 ≤ 1 := by nlinarith
  nlinarith [sq_abs (hA.eigenvalues i), abs_nonneg (hA.eigenvalues i)]

lemma sq_le_one_of_pm_posSemidef {A : Square ι} (hA : A.IsHermitian)
    (h1 : (1 - A).PosSemidef) (h2 : (1 + A).PosSemidef) : (1 - A * A).PosSemidef := by
  have he1 : 1 - A = hA.cfc (fun x => 1 - x) := by
    rw [← cfc_sub, cfc_const, cfc_id]; simp
  have he2 : 1 + A = hA.cfc (fun x => 1 + x) := by
    rw [← cfc_add, cfc_const, cfc_id]; simp
  rw [he1, cfc_posSemidef_iff] at h1
  rw [he2, cfc_posSemidef_iff] at h2
  have he3 : 1 - A * A = hA.cfc (fun x => 1 - x * x) := by
    rw [← cfc_sub, cfc_const, ← cfc_mul, cfc_id]; simp
  rw [he3, cfc_posSemidef_iff]
  intro i
  nlinarith [h1 i, h2 i]

lemma signMat_sub_sq_le {A : Square ι} (hA : A.IsHermitian) (hsq : (1 - A * A).PosSemidef) :
    ((1 - A * A) - (signMat hA - A) * (signMat hA - A)).PosSemidef := by
  have h1 : 1 - A * A = hA.cfc (fun x => 1 - x * x) := by
    rw [← cfc_sub, cfc_const, ← cfc_mul, cfc_id]; simp
  have h2 : signMat hA - A = hA.cfc (fun x => (if 0 ≤ x then 1 else -1) - x) := by
    unfold signMat
    rw [← cfc_sub, cfc_id]
  have heq : (1 - A * A) - (signMat hA - A) * (signMat hA - A) =
      hA.cfc (fun x => (1 - x * x) - ((if 0 ≤ x then 1 else -1) - x) *
        ((if 0 ≤ x then 1 else -1) - x)) := by
    rw [h1, h2, cfc_mul, cfc_sub]
  rw [heq, cfc_posSemidef_iff]
  intro i
  have habs := eigenvalues_abs_le_one_of_sq_le_one hA hsq i
  set x := hA.eigenvalues i
  split_ifs with hx
  · have hle : x ≤ 1 := le_trans (le_abs_self x) habs
    nlinarith
  · have hlt : x < 0 := lt_of_not_ge hx
    have hge : -1 ≤ x := by linarith [neg_le_abs x]
    nlinarith

lemma posSemidef_trace_real_nonneg {A : Square ι} (hA : A.PosSemidef) :
    0 ≤ A.trace.re ∧ A.trace.im = 0 := by
  have h := Complex.nonneg_iff.mp hA.trace_nonneg
  exact ⟨h.1, h.2.symm⟩

lemma posSemidef_trace_mul_nonneg {A B : Square ι} (hA : A.PosSemidef) (hB : B.PosSemidef) :
    0 ≤ (A * B).trace.re ∧ (A * B).trace.im = 0 := by
  set S := psdSqrt hB
  have hS : S * S = B := psdSqrt_mul_self hB
  have hSh : S.IsHermitian := psdSqrt_herm hB
  have htr : (A * B).trace = (S * A * Sᴴ).trace := by
    calc
      (A * B).trace = (A * (S * S)).trace := by rw [hS]
      _ = ((A * S) * S).trace := by rw [Matrix.mul_assoc]
      _ = (S * (A * S)).trace := Matrix.trace_mul_comm _ _
      _ = (S * A * Sᴴ).trace := by rw [hSh.eq, Matrix.mul_assoc]
  rw [htr]
  exact posSemidef_trace_real_nonneg (hA.mul_mul_conjTranspose_same S)

lemma trace_mul_le_of_posSemidef {A B C : Square ι} (hB : B.PosSemidef)
    (hCA : (C - A).PosSemidef) : (A * B).trace.re ≤ (C * B).trace.re := by
  have h := (posSemidef_trace_mul_nonneg hCA hB).1
  rw [Matrix.sub_mul, Matrix.trace_sub, Complex.sub_re] at h
  linarith

omit [DecidableEq ι] in
lemma isHermitian_trace_mul_im {A B : Square ι} (hA : A.IsHermitian) (hB : B.IsHermitian) :
    (A * B).trace.im = 0 := by
  have hconj : star (A * B).trace = (A * B).trace := by
    rw [← Matrix.trace_conjTranspose, Matrix.conjTranspose_mul, hA.eq, hB.eq, Matrix.trace_mul_comm]
  have := congrArg Complex.im hconj
  simp at this
  linarith

lemma trace_conjTranspose_mul_self_nonneg {A B : Square ι} (hB : B.PosSemidef) :
    0 ≤ (Aᴴ * A * B).trace.re ∧ (Aᴴ * A * B).trace.im = 0 :=
  posSemidef_trace_mul_nonneg (Matrix.posSemidef_conjTranspose_mul_self A) hB

lemma trace_mul_conjTranspose_self_le {M A B : Square ι} (hB : B.PosSemidef) {c : ℝ}
    (hc : ((c ^ 2 : ℂ) • (1 : Square ι) - Mᴴ * M).PosSemidef) :
    ((M * A)ᴴ * (M * A) * B).trace.re ≤ c ^ 2 * (Aᴴ * A * B).trace.re := by
  have hdiff : ((c ^ 2 : ℂ) • (Aᴴ * A) - (M * A)ᴴ * (M * A)).PosSemidef := by
    have heq : (c ^ 2 : ℂ) • (Aᴴ * A) - (M * A)ᴴ * (M * A) =
        Aᴴ * ((c ^ 2 : ℂ) • (1 : Square ι) - Mᴴ * M) * A := by
      simp [Matrix.mul_sub, Matrix.sub_mul, Matrix.mul_assoc]
    rw [heq]
    simpa [Matrix.conjTranspose_conjTranspose] using hc.mul_mul_conjTranspose_same Aᴴ
  have hle := trace_mul_le_of_posSemidef hB hdiff
  have hre : (((c ^ 2 : ℂ) • (Aᴴ * A)) * B).trace.re = c ^ 2 * (Aᴴ * A * B).trace.re := by
    rw [Matrix.smul_mul, Matrix.trace_smul]
    have hnorm : ((c ^ 2 : ℂ) : ℂ) = ((c ^ 2 : ℝ) : ℂ) := by push_cast; rfl
    rw [hnorm, smul_eq_mul, Complex.mul_re, Complex.ofReal_re, Complex.ofReal_im]
    ring
  linarith

/-- POVM observable `∑ a, w a • effect a`. -/
def povmObs {α : Type} [Fintype α] (p : POVM ι α) (w : α → ℝ) : Square ι :=
  ∑ a, (w a : ℂ) • p.effect a

omit [Fintype ι] in
lemma povmObs_herm {α : Type} [Fintype α] (p : POVM ι α) (w : α → ℝ) :
    (povmObs p w).IsHermitian := by
  unfold povmObs
  rw [Matrix.IsHermitian, Matrix.conjTranspose_sum]
  refine Finset.sum_congr rfl fun a _ => ?_
  rw [Matrix.conjTranspose_smul, Complex.star_def, Complex.conj_ofReal, (p.positive a).isHermitian.eq]

omit [Fintype ι] in
lemma povmObs_one_sub_posSemidef {α : Type} [Fintype α] (p : POVM ι α) (w : α → ℝ)
    (hw : ∀ a, w a ≤ 1) : (1 - povmObs p w).PosSemidef := by
  have heq : 1 - povmObs p w = ∑ a, ((1 - w a : ℝ) : ℂ) • p.effect a := by
    unfold povmObs
    rw [← p.complete, ← Finset.sum_sub_distrib]
    refine Finset.sum_congr rfl fun a _ => ?_
    simp [sub_smul]
  rw [heq]
  apply Matrix.posSemidef_sum
  intro a _
  exact (p.positive a).smul (complex_ofReal_nonneg (by linarith [hw a]))

omit [Fintype ι] in
lemma povmObs_one_add_posSemidef {α : Type} [Fintype α] (p : POVM ι α) (w : α → ℝ)
    (hw : ∀ a, -1 ≤ w a) : (1 + povmObs p w).PosSemidef := by
  have heq : 1 + povmObs p w = ∑ a, ((1 + w a : ℝ) : ℂ) • p.effect a := by
    unfold povmObs
    rw [← p.complete, ← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl fun a _ => ?_
    simp [add_smul]
  rw [heq]
  apply Matrix.posSemidef_sum
  intro a _
  exact (p.positive a).smul (complex_ofReal_nonneg (by linarith [hw a]))

lemma povmObs_sq_le_one {α : Type} [Fintype α] (p : POVM ι α) (w : α → ℝ)
    (hw : ∀ a, |w a| ≤ 1) : (1 - povmObs p w * povmObs p w).PosSemidef :=
  sq_le_one_of_pm_posSemidef (povmObs_herm p w)
    (povmObs_one_sub_posSemidef p w fun a => (abs_le.mp (hw a)).2)
    (povmObs_one_add_posSemidef p w fun a => (abs_le.mp (hw a)).1)

end FunctionalCalculus

/-! ### Section 2: Weighted Inner Product, Seminorm, Cauchy-Schwarz, Exact POVM Parity Lemma -/

section WeightedSeminorm

variable {ι κ : Type} [Fintype ι] [DecidableEq ι] [Fintype κ]

def wInner (ω : κ → Square ι) (F G : κ → Square ι) : ℂ :=
  ∑ k, ((F k)ᴴ * G k * ω k).trace

def wNormSq (ω : κ → Square ι) (F : κ → Square ι) : ℝ :=
  (wInner ω F F).re

def wNorm (ω : κ → Square ι) (F : κ → Square ι) : ℝ :=
  Real.sqrt (wNormSq ω F)

lemma wNormSq_nonneg {ω : κ → Square ι} (hω : ∀ k, (ω k).PosSemidef) (F : κ → Square ι) :
    0 ≤ wNormSq ω F := by
  unfold wNormSq wInner
  rw [Complex.re_sum]
  exact Finset.sum_nonneg fun k _ => (trace_conjTranspose_mul_self_nonneg (hω k)).1

omit [DecidableEq ι] in
lemma wNorm_nonneg (ω : κ → Square ι) (F : κ → Square ι) : 0 ≤ wNorm ω F :=
  Real.sqrt_nonneg _

lemma wNorm_sq {ω : κ → Square ι} (hω : ∀ k, (ω k).PosSemidef) (F : κ → Square ι) :
    wNorm ω F ^ 2 = wNormSq ω F :=
  Real.sq_sqrt (wNormSq_nonneg hω F)

omit [DecidableEq ι] in
lemma wInner_conj_symm {ω : κ → Square ι} (hω : ∀ k, (ω k).PosSemidef) (F G : κ → Square ι) :
    star (wInner ω F G) = wInner ω G F := by
  unfold wInner
  rw [star_sum]
  refine Finset.sum_congr rfl fun k _ => ?_
  rw [← Matrix.trace_conjTranspose, Matrix.conjTranspose_mul, Matrix.conjTranspose_mul,
    Matrix.conjTranspose_conjTranspose, (hω k).isHermitian.eq, Matrix.trace_mul_cycle,
    Matrix.mul_assoc]

omit [DecidableEq ι] in
lemma wInner_add_left (ω F₁ F₂ G : κ → Square ι) :
    wInner ω (fun k => F₁ k + F₂ k) G = wInner ω F₁ G + wInner ω F₂ G := by
  unfold wInner
  rw [← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl fun k _ => ?_
  simp [Matrix.add_mul]

omit [DecidableEq ι] in
lemma wInner_add_right (ω F G₁ G₂ : κ → Square ι) :
    wInner ω F (fun k => G₁ k + G₂ k) = wInner ω F G₁ + wInner ω F G₂ := by
  unfold wInner
  rw [← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl fun k _ => ?_
  simp [Matrix.add_mul, Matrix.mul_add]

omit [DecidableEq ι] in
lemma wInner_smul_left (ω : κ → Square ι) (c : ℂ) (F G : κ → Square ι) :
    wInner ω (fun k => c • F k) G = star c * wInner ω F G := by
  unfold wInner
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun k _ => ?_
  simp [Matrix.conjTranspose_smul, Matrix.trace_smul]

omit [DecidableEq ι] in
lemma wInner_smul_right (ω : κ → Square ι) (c : ℂ) (F G : κ → Square ι) :
    wInner ω F (fun k => c • G k) = c * wInner ω F G := by
  unfold wInner
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun k _ => ?_
  simp [Matrix.mul_smul, Matrix.trace_smul]

lemma wInner_cauchy_schwarz {ω : κ → Square ι} (hω : ∀ k, (ω k).PosSemidef) (F G : κ → Square ι) :
    ‖wInner ω F G‖ ≤ wNorm ω F * wNorm ω G := by
  set z := wInner ω F G
  set a := wNormSq ω F
  set b := wNormSq ω G
  have ha : 0 ≤ a := wNormSq_nonneg hω F
  have hb : 0 ≤ b := wNormSq_nonneg hω G
  suffices hsq : ‖z‖ ^ 2 ≤ a * b by
    have h1 : ‖z‖ ^ 2 ≤ (wNorm ω F * wNorm ω G) ^ 2 := by
      rw [mul_pow, wNorm_sq hω F, wNorm_sq hω G]; exact hsq
    nlinarith [norm_nonneg z, mul_nonneg (wNorm_nonneg ω F) (wNorm_nonneg ω G)]
  by_cases hz : z = 0
  · simp [hz, mul_nonneg ha hb]
  · set u : ℂ := star z / (‖z‖ : ℂ)
    have hpos : (‖z‖ : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr (norm_ne_zero_iff.mpr hz)
    have hmul : star z * z = ((‖z‖ : ℂ) ^ 2) := by
      rw [Complex.star_def, mul_comm, Complex.mul_conj, Complex.normSq_eq_norm_sq]
      push_cast; rfl
    have hu_norm : star u * u = 1 := by
      have hstar_u : star u = z / (‖z‖ : ℂ) := by
        simp [u]
      rw [hstar_u, div_mul_div_comm, mul_comm z (star z), hmul]
      field_simp [hpos]
    have huz : (u * z).re = ‖z‖ := by
      have heq : u * z = (‖z‖ : ℂ) := by
        have h1 : u * z = (star z * z) / (‖z‖ : ℂ) := by
          dsimp [u]; rw [div_mul_eq_mul_div]
        rw [h1, hmul]
        field_simp [hpos]
      rw [heq]; simp
    have hquad : ∀ t : ℝ, 0 ≤ a + 2 * t * ‖z‖ + t ^ 2 * b := by
      intro t
      have hnn := wNormSq_nonneg hω (fun k => F k + ((t : ℂ) * u) • G k)
      unfold wNormSq at hnn
      rw [wInner_add_left, wInner_add_right, wInner_add_right,
        wInner_smul_right, wInner_smul_left, wInner_smul_left, wInner_smul_right] at hnn
      have h1 : (star ((t : ℂ) * u) * (((t : ℂ) * u) * wInner ω G G)).re = t ^ 2 * b := by
        rw [← mul_assoc]
        have htu : star ((t : ℂ) * u) * ((t : ℂ) * u) = ((t ^ 2 : ℝ) : ℂ) := by
          rw [star_mul, Complex.star_def, Complex.conj_ofReal]
          have hsu : (starRingEnd ℂ) u = star u := rfl
          rw [hsu]
          calc
            star u * (t : ℂ) * ((t : ℂ) * u) = ((t : ℂ) * (t : ℂ)) * (star u * u) := by ring
            _ = ((t ^ 2 : ℝ) : ℂ) := by rw [hu_norm]; push_cast; ring
        rw [htu, Complex.mul_re, Complex.ofReal_re, Complex.ofReal_im]
        simp [b, wNormSq]
      have h2 : (star ((t : ℂ) * u) * wInner ω G F).re = ((t : ℂ) * u * z).re := by
        have hsym : wInner ω G F = star z := (wInner_conj_symm hω F G).symm
        rw [hsym, ← star_mul, mul_comm z, Complex.star_def, Complex.conj_re]
      have h3 : ((t : ℂ) * u * z).re = t * ‖z‖ := by
        rw [mul_assoc, Complex.mul_re, Complex.ofReal_re, Complex.ofReal_im, huz]
        ring
      simp only [Complex.add_re] at hnn
      have h5 : (wInner ω F F).re = a := rfl
      rw [h1, h2, h3, h5] at hnn
      linarith
    by_cases hb0 : b = 0
    · have hlin : ∀ t : ℝ, 0 ≤ a + 2 * t * ‖z‖ := fun t => by simpa [hb0] using hquad t
      have hpos' : 0 < ‖z‖ := norm_pos_iff.mpr hz
      have hbad := hlin (-(a + 1) / (2 * ‖z‖))
      have hcalc : a + 2 * (-(a + 1) / (2 * ‖z‖)) * ‖z‖ = -1 := by field_simp [ne_of_gt hpos']; ring
      linarith
    · have hbpos : 0 < b := lt_of_le_of_ne hb (Ne.symm hb0)
      have hmin := hquad (-‖z‖ / b)
      have hcalc : a + 2 * (-‖z‖ / b) * ‖z‖ + (-‖z‖ / b) ^ 2 * b = a - ‖z‖ ^ 2 / b := by
        field_simp [ne_of_gt hbpos]; ring
      rw [hcalc] at hmin
      have hmul := mul_le_mul_of_nonneg_right (show ‖z‖ ^ 2 / b ≤ a by linarith) hb
      rw [div_mul_cancel₀ _ (ne_of_gt hbpos)] at hmul
      exact hmul

lemma wInner_re_abs_le {ω : κ → Square ι} (hω : ∀ k, (ω k).PosSemidef) (F G : κ → Square ι) :
    |(wInner ω F G).re| ≤ wNorm ω F * wNorm ω G :=
  le_trans (Complex.abs_re_le_norm _) (wInner_cauchy_schwarz hω F G)

lemma wNorm_add_le {ω : κ → Square ι} (hω : ∀ k, (ω k).PosSemidef) (F G : κ → Square ι) :
    wNorm ω (fun k => F k + G k) ≤ wNorm ω F + wNorm ω G := by
  have h1 : wNormSq ω (fun k => F k + G k) ≤ (wNorm ω F + wNorm ω G) ^ 2 := by
    unfold wNormSq
    rw [wInner_add_left, wInner_add_right, wInner_add_right]
    simp only [Complex.add_re]
    have hsym : (wInner ω G F).re = (wInner ω F G).re := by
      rw [← wInner_conj_symm hω F G, Complex.star_def, Complex.conj_re]
    have hcs := (abs_le.mp (wInner_re_abs_le hω F G)).2
    have hsqF := wNorm_sq hω F
    have hsqG := wNorm_sq hω G
    unfold wNormSq at hsqF hsqG
    nlinarith
  have hnn : 0 ≤ wNorm ω F + wNorm ω G := add_nonneg (wNorm_nonneg ω F) (wNorm_nonneg ω G)
  have hsq : wNorm ω (fun k => F k + G k) ^ 2 ≤ (wNorm ω F + wNorm ω G) ^ 2 := by
    rw [wNorm_sq hω]; exact h1
  nlinarith [wNorm_nonneg ω (fun k => F k + G k)]

omit [DecidableEq ι] in
lemma wNorm_neg (ω : κ → Square ι) (F : κ → Square ι) :
    wNorm ω (fun k => -F k) = wNorm ω F := by
  unfold wNorm wNormSq wInner
  congr 2; refine Finset.sum_congr rfl fun k _ => ?_; simp

lemma wNorm_sub_le {ω : κ → Square ι} (hω : ∀ k, (ω k).PosSemidef) (F G : κ → Square ι) :
    wNorm ω (fun k => F k - G k) ≤ wNorm ω F + wNorm ω G := by
  simpa [sub_eq_add_neg, wNorm_neg] using wNorm_add_le hω F (fun k => -G k)

lemma wNorm_smul {ω : κ → Square ι} (hω : ∀ k, (ω k).PosSemidef) (c : ℂ) (F : κ → Square ι) :
    wNorm ω (fun k => c • F k) = ‖c‖ * wNorm ω F := by
  unfold wNorm wNormSq
  rw [wInner_smul_left, wInner_smul_right, ← mul_assoc]
  have hcc : star c * c = ((‖c‖ ^ 2 : ℝ) : ℂ) := by
    rw [Complex.star_def, mul_comm, Complex.mul_conj, Complex.normSq_eq_norm_sq]
  rw [hcc, Complex.mul_re, Complex.ofReal_re, Complex.ofReal_im]
  simp only [zero_mul, sub_zero]
  rw [Real.sqrt_mul (sq_nonneg ‖c‖), Real.sqrt_sq (norm_nonneg c)]

lemma wNorm_sum_le {α : Type} (s : Finset α) {ω : κ → Square ι} (hω : ∀ k, (ω k).PosSemidef)
    (F : α → κ → Square ι) :
    wNorm ω (fun k => ∑ a ∈ s, F a k) ≤ ∑ a ∈ s, wNorm ω (F a) := by
  classical
  induction s using Finset.induction_on with
  | empty =>
    simp [wNorm, wNormSq, wInner]
  | @insert a s ha ih =>
    have hfun : (fun k => ∑ x ∈ insert a s, F x k) = fun k => F a k + ∑ x ∈ s, F x k :=
      funext fun k => Finset.sum_insert (f := fun x => F x k) ha
    rw [hfun, Finset.sum_insert (f := fun x => wNorm ω (F x)) ha]
    have hadd := wNorm_add_le hω (F a) (fun k => ∑ x ∈ s, F x k)
    linarith

lemma wNorm_mul_left_le {ω : κ → Square ι} (hω : ∀ k, (ω k).PosSemidef) (M F : κ → Square ι)
    {c : ℝ} (hc0 : 0 ≤ c) (hc : ∀ k, ((c ^ 2 : ℂ) • (1 : Square ι) - (M k)ᴴ * M k).PosSemidef) :
    wNorm ω (fun k => M k * F k) ≤ c * wNorm ω F := by
  have hsq : wNormSq ω (fun k => M k * F k) ≤ c ^ 2 * wNormSq ω F := by
    unfold wNormSq wInner
    rw [Complex.re_sum, Complex.re_sum, Finset.mul_sum]
    exact Finset.sum_le_sum fun k _ => trace_mul_conjTranspose_self_le (hω k) (hc k)
  have h2 : wNorm ω (fun k => M k * F k) ^ 2 ≤ (c * wNorm ω F) ^ 2 := by
    rw [wNorm_sq hω, mul_pow, wNorm_sq hω]; exact hsq
  nlinarith [wNorm_nonneg ω (fun k => M k * F k), mul_nonneg hc0 (wNorm_nonneg ω F)]

lemma wNorm_mul_left_le_one {ω : κ → Square ι} (hω : ∀ k, (ω k).PosSemidef) (M F : κ → Square ι)
    (hM : ∀ k, (1 - (M k)ᴴ * M k).PosSemidef) :
    wNorm ω (fun k => M k * F k) ≤ wNorm ω F := by
  have h := wNorm_mul_left_le hω M F (c := 1) (by norm_num) (by simpa using hM)
  simpa using h

lemma wNorm_le_one_of_sq_le_one {ω : κ → Square ι} (hω : ∀ k, (ω k).PosSemidef)
    (htr : ∑ k, (ω k).trace.re = 1) (F : κ → Square ι)
    (hF : ∀ k, (1 - (F k)ᴴ * F k).PosSemidef) : wNorm ω F ≤ 1 := by
  have hsq : wNormSq ω F ≤ 1 := by
    unfold wNormSq wInner
    rw [Complex.re_sum, ← htr]
    refine Finset.sum_le_sum fun k _ => ?_
    simpa using trace_mul_le_of_posSemidef (hω k) (hF k)
  have h2 : wNorm ω F ^ 2 ≤ 1 ^ 2 := by rw [wNorm_sq hω]; linarith
  nlinarith [wNorm_nonneg ω F]

lemma wNorm_sub_sq_le_of_corr {ω : κ → Square ι} (hω : ∀ k, (ω k).PosSemidef)
    (htr : ∑ k, (ω k).trace.re = 1) (A B : κ → Square ι)
    (hAh : ∀ k, (A k).IsHermitian) (hBh : ∀ k, (B k).IsHermitian)
    (hAsq : ∀ k, (1 - A k * A k).PosSemidef) (hBsq : ∀ k, (1 - B k * B k).PosSemidef) :
    wNormSq ω (fun k => A k - B k) ≤ 2 - 2 * (wInner ω A B).re ∧
    (∑ k, ((1 - A k * A k) * ω k).trace.re) ≤ 2 - 2 * (wInner ω A B).re ∧
    (∑ k, ((1 - B k * B k) * ω k).trace.re) ≤ 2 - 2 * (wInner ω A B).re := by
  have hA1 : wNormSq ω A ≤ 1 := by
    have := wNorm_le_one_of_sq_le_one hω htr A (fun k => by rw [(hAh k).eq]; exact hAsq k)
    rw [← wNorm_sq hω A]; nlinarith [wNorm_nonneg ω A]
  have hB1 : wNormSq ω B ≤ 1 := by
    have := wNorm_le_one_of_sq_le_one hω htr B (fun k => by rw [(hBh k).eq]; exact hBsq k)
    rw [← wNorm_sq hω B]; nlinarith [wNorm_nonneg ω B]
  have hexp : wNormSq ω (fun k => A k - B k) =
      wNormSq ω A + wNormSq ω B - 2 * (wInner ω A B).re := by
    have hfun : (fun k => A k - B k) = fun k => A k + (-1 : ℂ) • B k := by
      ext k; simp [sub_eq_add_neg]
    unfold wNormSq
    rw [hfun, wInner_add_left, wInner_add_right, wInner_add_right,
      wInner_smul_left, wInner_smul_right, wInner_smul_left, wInner_smul_right]
    have hsym : (wInner ω B A).re = (wInner ω A B).re := by
      rw [← wInner_conj_symm hω A B, Complex.star_def, Complex.conj_re]
    have hst : star (-1 : ℂ) = (-1 : ℂ) := by simp
    rw [hst]
    simp only [neg_mul, one_mul, mul_neg, neg_neg, Complex.add_re, Complex.neg_re]
    linarith
  have htrA : ∑ k, ((1 - A k * A k) * ω k).trace.re = 1 - wNormSq ω A := by
    rw [← htr]
    unfold wNormSq wInner
    rw [Complex.re_sum, ← Finset.sum_sub_distrib]
    refine Finset.sum_congr rfl fun k _ => ?_
    rw [Matrix.sub_mul, Matrix.one_mul, Matrix.trace_sub, Complex.sub_re, (hAh k).eq]
  have htrB : ∑ k, ((1 - B k * B k) * ω k).trace.re = 1 - wNormSq ω B := by
    rw [← htr]
    unfold wNormSq wInner
    rw [Complex.re_sum, ← Finset.sum_sub_distrib]
    refine Finset.sum_congr rfl fun k _ => ?_
    rw [Matrix.sub_mul, Matrix.one_mul, Matrix.trace_sub, Complex.sub_re, (hBh k).eq]
  have hnn := wNormSq_nonneg hω (fun k => A k - B k)
  refine ⟨by linarith, by linarith, by linarith⟩

/-- Exact POVM parity lemma: for any POVM `p` and `±1` parity maps `χX, χZ` with `χY = -χX*χZ`,
    `Tr((MX*MZ + MY)ᴴ (MX*MZ + MY) σ) ≤ Tr((1 - MZ²) σ)`. -/
lemma povm_parity_product_bound {β : Type} [Fintype β] (p : POVM ι β)
    (χX χZ : β → ℝ) (hχX : ∀ b, (χX b) ^ 2 = 1) (hχZ : ∀ b, (χZ b) ^ 2 = 1)
    {σ : Square ι} (hσ : σ.PosSemidef) :
    let MX := povmObs p χX
    let MZ := povmObs p χZ
    let MY := povmObs p (fun b => -(χX b * χZ b))
    (((MX * MZ + MY)ᴴ * (MX * MZ + MY)) * σ).trace.re ≤ ((1 - MZ * MZ) * σ).trace.re := by
  intro MX MZ MY
  set F : Square ι := MX * MZ + MY
  have hMZ_h : MZ.IsHermitian := povmObs_herm p χZ
  have hF_eq : F = ∑ b, (χX b : ℂ) • (p.effect b * (MZ - (χZ b : ℂ) • 1)) := by
    dsimp [F, MX, MY, povmObs]
    rw [Finset.sum_mul, ← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl fun b _ => ?_
    rw [Matrix.mul_sub, Matrix.mul_smul, Matrix.mul_one, smul_sub, Matrix.smul_mul, smul_smul]
    push_cast
    rw [sub_eq_add_neg, neg_smul]
  have hSum_eq : ∑ b, (MZ - (χZ b : ℂ) • 1) * p.effect b * (MZ - (χZ b : ℂ) • 1) = 1 - MZ * MZ := by
    have hterm : ∀ b, (MZ - (χZ b : ℂ) • 1) * p.effect b * (MZ - (χZ b : ℂ) • 1) =
        MZ * p.effect b * MZ - MZ * ((χZ b : ℂ) • p.effect b) -
        ((χZ b : ℂ) • p.effect b) * MZ + p.effect b := by
      intro b
      have hsq : (χZ b : ℂ) * (χZ b : ℂ) = 1 := by
        exact_mod_cast (by simpa [sq] using hχZ b : χZ b * χZ b = 1)
      calc
        (MZ - (χZ b : ℂ) • 1) * p.effect b * (MZ - (χZ b : ℂ) • 1)
            = (MZ * p.effect b - (χZ b : ℂ) • p.effect b) * (MZ - (χZ b : ℂ) • 1) := by
              rw [Matrix.sub_mul, Matrix.smul_mul, Matrix.one_mul]
        _ = (MZ * p.effect b - (χZ b : ℂ) • p.effect b) * MZ -
              (MZ * p.effect b - (χZ b : ℂ) • p.effect b) * ((χZ b : ℂ) • 1) := by
              rw [Matrix.mul_sub]
        _ = (MZ * p.effect b * MZ - ((χZ b : ℂ) • p.effect b) * MZ) -
              (MZ * ((χZ b : ℂ) • p.effect b) - p.effect b) := by
              rw [Matrix.sub_mul, Matrix.sub_mul, Matrix.mul_smul, Matrix.mul_one,
                Matrix.mul_smul, Matrix.mul_one, Matrix.mul_smul, smul_smul, hsq, one_smul]
        _ = MZ * p.effect b * MZ - MZ * ((χZ b : ℂ) • p.effect b) -
              ((χZ b : ℂ) • p.effect b) * MZ + p.effect b := by abel
    simp_rw [hterm, Finset.sum_add_distrib, Finset.sum_sub_distrib,
      ← Finset.mul_sum, ← Finset.sum_mul, p.complete]
    have hMZ : ∑ b, (χZ b : ℂ) • p.effect b = MZ := rfl
    have h1 : (∑ x, MZ * p.effect x) * MZ = MZ * MZ := by
      rw [← Finset.mul_sum, p.complete, Matrix.mul_one]
    rw [hMZ, h1]
    abel
  obtain ⟨Sσ, hSσ_pos, hSσ_sq⟩ := exists_psdSqrt hσ
  have hSσ_h : Sσ.IsHermitian := hSσ_pos.isHermitian
  have hSb_ex : ∀ b, ∃ S : Square ι, S.PosSemidef ∧ S * S = p.effect b :=
    fun b => exists_psdSqrt (p.positive b)
  choose Sb hSb_pos hSb_sq using hSb_ex
  have hSb_h : ∀ b, (Sb b)ᴴ = Sb b := fun b => (hSb_pos b).isHermitian.eq
  let U : β → Square ι := fun b => (χX b : ℂ) • (Sb b * F * Sσ)
  let V : β → Square ι := fun b => Sb b * (MZ - (χZ b : ℂ) • 1) * Sσ
  have h1 : (1 : Square ι).PosSemidef := Matrix.PosSemidef.one
  have hUV : wInner (fun _ : β => (1 : Square ι)) U V = (Fᴴ * F * σ).trace := by
    unfold wInner
    have htr : (Fᴴ * F * σ).trace = (Sσ * Fᴴ * F * Sσ).trace := by
      calc
        (Fᴴ * F * σ).trace = (Fᴴ * F * (Sσ * Sσ)).trace := by rw [hSσ_sq]
        _ = ((Fᴴ * F * Sσ) * Sσ).trace := by simp only [Matrix.mul_assoc]
        _ = (Sσ * (Fᴴ * F * Sσ)).trace := Matrix.trace_mul_comm _ _
        _ = (Sσ * Fᴴ * F * Sσ).trace := by simp only [Matrix.mul_assoc]
    rw [htr]
    have hrhs : (Sσ * Fᴴ * F * Sσ).trace =
        ∑ b, (χX b : ℂ) * (Sσ * Fᴴ * (p.effect b * (MZ - (χZ b : ℂ) • 1)) * Sσ).trace := by
      have hF' : Sσ * Fᴴ * F * Sσ = (Sσ * Fᴴ) * (∑ b, (χX b : ℂ) • (p.effect b * (MZ - (χZ b : ℂ) • 1))) * Sσ := by
        rw [← hF_eq]
      rw [hF', Matrix.mul_sum, Matrix.sum_mul, Matrix.trace_sum]
      refine Finset.sum_congr rfl fun b _ => ?_
      rw [Matrix.mul_smul, Matrix.smul_mul, Matrix.trace_smul, smul_eq_mul]
    rw [hrhs]
    refine Finset.sum_congr rfl fun b _ => ?_
    dsimp only [U, V]
    have hstx : star (χX b : ℂ) = (χX b : ℂ) := by rw [Complex.star_def, Complex.conj_ofReal]
    rw [Matrix.mul_one, Matrix.conjTranspose_smul, hstx, Matrix.smul_mul, Matrix.trace_smul, smul_eq_mul]
    congr 2
    rw [Matrix.conjTranspose_mul, Matrix.conjTranspose_mul, hSσ_h.eq, hSb_h b]
    calc
      Sσ * (Fᴴ * Sb b) * (Sb b * (MZ - (χZ b : ℂ) • 1) * Sσ)
          = Sσ * Fᴴ * (Sb b * Sb b) * (MZ - (χZ b : ℂ) • 1) * Sσ := by simp only [Matrix.mul_assoc]
      _ = Sσ * Fᴴ * (p.effect b * (MZ - (χZ b : ℂ) • 1)) * Sσ := by
            rw [hSb_sq b]; simp only [Matrix.mul_assoc]
  have hUU : wNormSq (fun _ : β => (1 : Square ι)) U = (Fᴴ * F * σ).trace.re := by
    unfold wNormSq wInner
    have hsum : ∑ b, ((U b)ᴴ * U b * 1).trace = (Fᴴ * F * σ).trace := by
      have hterm : ∀ b, ((U b)ᴴ * U b * 1).trace = (Sσ * Fᴴ * p.effect b * F * Sσ).trace := by
        intro b
        dsimp only [U]
        have hstx : star (χX b : ℂ) = (χX b : ℂ) := by rw [Complex.star_def, Complex.conj_ofReal]
        have hsq : (χX b : ℂ) * (χX b : ℂ) = 1 := by
          exact_mod_cast (by simpa [sq] using hχX b : χX b * χX b = 1)
        rw [Matrix.mul_one, Matrix.conjTranspose_smul, hstx,
          Matrix.smul_mul, Matrix.mul_smul, smul_smul, hsq, one_smul]
        congr 1
        rw [Matrix.conjTranspose_mul, Matrix.conjTranspose_mul, hSσ_h.eq, hSb_h b]
        calc
          Sσ * (Fᴴ * Sb b) * (Sb b * F * Sσ)
              = Sσ * Fᴴ * (Sb b * Sb b) * F * Sσ := by simp only [Matrix.mul_assoc]
          _ = Sσ * Fᴴ * p.effect b * F * Sσ := by rw [hSb_sq b]
      simp_rw [hterm]
      rw [← Matrix.trace_sum]
      have hfactor : ∑ b, Sσ * Fᴴ * p.effect b * F * Sσ = Sσ * Fᴴ * (∑ b, p.effect b) * F * Sσ := by
        rw [Matrix.mul_sum, Matrix.sum_mul, Matrix.sum_mul]
      rw [hfactor, p.complete, Matrix.mul_one]
      calc
        (Sσ * Fᴴ * F * Sσ).trace = (Sσ * (Fᴴ * F * Sσ)).trace := by simp only [Matrix.mul_assoc]
        _ = ((Fᴴ * F * Sσ) * Sσ).trace := Matrix.trace_mul_comm _ _
        _ = (Fᴴ * F * (Sσ * Sσ)).trace := by simp only [Matrix.mul_assoc]
        _ = (Fᴴ * F * σ).trace := by rw [hSσ_sq]
    rw [hsum]
  have hVV : wNormSq (fun _ : β => (1 : Square ι)) V = ((1 - MZ * MZ) * σ).trace.re := by
    unfold wNormSq wInner
    have hsum : ∑ b, ((V b)ᴴ * V b * 1).trace = ((1 - MZ * MZ) * σ).trace := by
      have hterm : ∀ b, ((V b)ᴴ * V b * 1).trace =
          (Sσ * ((MZ - (χZ b : ℂ) • 1) * p.effect b * (MZ - (χZ b : ℂ) • 1)) * Sσ).trace := by
        intro b
        dsimp only [V]
        have hsub_h : (MZ - (χZ b : ℂ) • 1)ᴴ = MZ - (χZ b : ℂ) • 1 := by
          rw [Matrix.conjTranspose_sub, Matrix.conjTranspose_smul, Matrix.conjTranspose_one,
            hMZ_h.eq, Complex.star_def, Complex.conj_ofReal]
        rw [Matrix.mul_one]
        congr 1
        rw [Matrix.conjTranspose_mul, Matrix.conjTranspose_mul, hSσ_h.eq, hSb_h b, hsub_h]
        calc
          Sσ * ((MZ - (χZ b : ℂ) • 1) * Sb b) * (Sb b * (MZ - (χZ b : ℂ) • 1) * Sσ)
              = Sσ * ((MZ - (χZ b : ℂ) • 1) * (Sb b * Sb b) * (MZ - (χZ b : ℂ) • 1)) * Sσ := by
                simp only [Matrix.mul_assoc]
          _ = Sσ * ((MZ - (χZ b : ℂ) • 1) * p.effect b * (MZ - (χZ b : ℂ) • 1)) * Sσ := by
                rw [hSb_sq b]
      simp_rw [hterm]
      rw [← Matrix.trace_sum]
      have hfactor : ∑ b, Sσ * ((MZ - (χZ b : ℂ) • 1) * p.effect b * (MZ - (χZ b : ℂ) • 1)) * Sσ =
          Sσ * (∑ b, (MZ - (χZ b : ℂ) • 1) * p.effect b * (MZ - (χZ b : ℂ) • 1)) * Sσ := by
        rw [Matrix.mul_sum, Matrix.sum_mul]
      rw [hfactor, hSum_eq]
      calc
        (Sσ * (1 - MZ * MZ) * Sσ).trace = (Sσ * ((1 - MZ * MZ) * Sσ)).trace := by
          rw [Matrix.mul_assoc]
        _ = (((1 - MZ * MZ) * Sσ) * Sσ).trace := Matrix.trace_mul_comm _ _
        _ = ((1 - MZ * MZ) * (Sσ * Sσ)).trace := by rw [Matrix.mul_assoc]
        _ = ((1 - MZ * MZ) * σ).trace := by rw [hSσ_sq]
    rw [hsum]
  have hcs := wInner_re_abs_le (fun _ : β => h1) U V
  rw [hUV] at hcs
  set a := (Fᴴ * F * σ).trace.re
  set b := ((1 - MZ * MZ) * σ).trace.re
  have ha : 0 ≤ a := (trace_conjTranspose_mul_self_nonneg hσ).1
  have hb : 0 ≤ b := by rw [← hVV]; exact wNormSq_nonneg (fun _ : β => h1) V
  have hle : a ≤ Real.sqrt a * Real.sqrt b := by
    have h1' : a ≤ |a| := le_abs_self a
    have h2' : wNorm (fun _ : β => (1 : Square ι)) U = Real.sqrt a := by
      unfold wNorm; rw [hUU]
    have h3' : wNorm (fun _ : β => (1 : Square ι)) V = Real.sqrt b := by
      unfold wNorm; rw [hVV]
    rw [h2', h3'] at hcs
    linarith
  have hsq : a ^ 2 ≤ a * b := by
    have hmul : (Real.sqrt a * Real.sqrt b) ^ 2 = a * b := by
      rw [mul_pow, Real.sq_sqrt ha, Real.sq_sqrt hb]
    nlinarith [Real.sqrt_nonneg a, Real.sqrt_nonneg b]
  by_cases ha0 : a = 0
  · rw [ha0]; exact hb
  · have hapos : 0 < a := lt_of_le_of_ne ha (Ne.symm ha0)
    nlinarith

end WeightedSeminorm

/-! ### Section 3: Tensor Matrices, Product Channels, Heisenberg Dual, Trace Distance -/

section TensorAndChannels

def piProdEquiv {ι : Type} (α β : ι → Type) :
    ((i : ι) → α i) × ((i : ι) → β i) ≃ ((i : ι) → α i × β i) where
  toFun p i := (p.1 i, p.2 i)
  invFun f := (fun i => (f i).1, fun i => (f i).2)
  left_inv p := by cases p; rfl
  right_inv f := by ext i <;> rfl

lemma tensorMatrices_mul {n : ℕ} {α β γ : Fin n → Type}
    [∀ i, Fintype (β i)]
    (A : (i : Fin n) → Matrix (α i) (β i) ℂ)
    (B : (i : Fin n) → Matrix (β i) (γ i) ℂ) :
    tensorMatrices A * tensorMatrices B = tensorMatrices (fun i => A i * B i) := by
  ext row col
  simp only [Matrix.mul_apply, tensorMatrices, Matrix.of_apply]
  have h := (Fintype.prod_sum (fun i (k : β i) => A i (row i) k * B i k (col i))).symm
  convert h using 1
  refine Finset.sum_congr rfl fun f _ => ?_
  rw [← Finset.prod_mul_distrib]

lemma tensorMatrices_conjTranspose {n : ℕ} {α β : Fin n → Type}
    (A : (i : Fin n) → Matrix (α i) (β i) ℂ) :
    (tensorMatrices A)ᴴ = tensorMatrices (fun i => (A i)ᴴ) := by
  ext row col
  simp [tensorMatrices]

lemma tensorMatrices_one {n : ℕ} {α : Fin n → Type} [∀ i, DecidableEq (α i)] :
    tensorMatrices (fun i => (1 : Square (α i))) = 1 := by
  ext row col
  by_cases h : row = col
  · subst h; simp [tensorMatrices]
  · have ⟨i, hi⟩ : ∃ i, row i ≠ col i := by
      by_contra hall
      exact h (funext fun i => Classical.byContradiction fun hne => hall ⟨i, hne⟩)
    simp only [tensorMatrices, Matrix.of_apply, Matrix.one_apply_ne h]
    exact Finset.prod_eq_zero (Finset.mem_univ i) (Matrix.one_apply_ne hi)

lemma tensorMatrices_trace {n : ℕ} {α : Fin n → Type} [∀ i, Fintype (α i)]
    (A : (i : Fin n) → Square (α i)) :
    (tensorMatrices A).trace = ∏ i, (A i).trace := by
  simp only [Matrix.trace, Matrix.diag, tensorMatrices, Matrix.of_apply]
  exact (Fintype.prod_sum (fun i (x : α i) => A i x x)).symm

lemma tensorMatrices_posSemidef {n : ℕ} {α : Fin n → Type}
    [∀ i, Fintype (α i)] [∀ i, DecidableEq (α i)]
    {A : (i : Fin n) → Square (α i)} (hA : ∀ i, (A i).PosSemidef) :
    (tensorMatrices A).PosSemidef := by
  have heq : tensorMatrices A =
      (tensorMatrices (fun i => psdSqrt (hA i)))ᴴ * tensorMatrices (fun i => psdSqrt (hA i)) := by
    rw [tensorMatrices_conjTranspose, tensorMatrices_mul]
    congr 1; ext i
    rw [(psdSqrt_herm (hA i)).eq, psdSqrt_mul_self (hA i)]
  rw [heq]
  exact Matrix.posSemidef_conjTranspose_mul_self _

/-- Tensor product of bipartite matrices over `n` sites, regrouped as `(Π i, α i) × (Π i, β i)`. -/
def tensorBipartite {n : ℕ} {α β : Fin n → Type}
    (M : (i : Fin n) → Square (α i × β i)) :
    Square (((i : Fin n) → α i) × ((i : Fin n) → β i)) :=
  Matrix.of fun x y => ∏ i, M i (x.1 i, x.2 i) (y.1 i, y.2 i)

lemma tensorBipartite_posSemidef {n : ℕ} {α β : Fin n → Type}
    [∀ i, Fintype (α i)] [∀ i, DecidableEq (α i)]
    [∀ i, Fintype (β i)] [∀ i, DecidableEq (β i)]
    {M : (i : Fin n) → Square (α i × β i)} (hM : ∀ i, (M i).PosSemidef) :
    (tensorBipartite M).PosSemidef := by
  let e := piProdEquiv α β
  have heq : tensorBipartite M = (tensorMatrices M).submatrix e e := by
    ext ⟨a, b⟩ ⟨a', b'⟩
    simp [tensorBipartite, tensorMatrices, e, piProdEquiv]
  rw [heq]
  exact (tensorMatrices_posSemidef hM).submatrix e

lemma tensorBipartite_trace {n : ℕ} {α β : Fin n → Type}
    [∀ i, Fintype (α i)] [∀ i, Fintype (β i)]
    (M : (i : Fin n) → Square (α i × β i)) :
    (tensorBipartite M).trace = ∏ i, (M i).trace := by
  let e := piProdEquiv α β
  have h1 : (tensorBipartite M).trace = (tensorMatrices M).trace := by
    simp only [Matrix.trace, Matrix.diag]
    exact Fintype.sum_equiv e _ _ (fun ⟨a, b⟩ => by
      simp [tensorBipartite, tensorMatrices, e, piProdEquiv])
  rw [h1, tensorMatrices_trace]

lemma tensorBipartite_mul_kronecker {n : ℕ} {α β : Fin n → Type}
    [∀ i, Fintype (α i)] [∀ i, Fintype (β i)]
    (A : (i : Fin n) → Square (α i)) (B : (i : Fin n) → Square (β i))
    (M : (i : Fin n) → Square (α i × β i)) :
    ((tensorMatrices A ⊗ₖ tensorMatrices B) * tensorBipartite M).trace =
      ∏ i, ((A i ⊗ₖ B i) * M i).trace := by
  let e := piProdEquiv α β
  have hkron : (tensorMatrices A ⊗ₖ tensorMatrices B) =
      (tensorMatrices (fun i => A i ⊗ₖ B i)).submatrix e e := by
    ext ⟨a, b⟩ ⟨a', b'⟩
    simp [tensorMatrices, Matrix.kroneckerMap_apply, e, piProdEquiv, Finset.prod_mul_distrib]
  have hM : tensorBipartite M = (tensorMatrices M).submatrix e e := by
    ext ⟨a, b⟩ ⟨a', b'⟩
    simp [tensorBipartite, tensorMatrices, e, piProdEquiv]
  rw [hkron, hM]
  have hmul : (tensorMatrices (fun i => A i ⊗ₖ B i)).submatrix e e * (tensorMatrices M).submatrix e e =
      (tensorMatrices (fun i => (A i ⊗ₖ B i) * M i)).submatrix e e := by
    rw [← tensorMatrices_mul]
    ext x y
    simp only [Matrix.mul_apply, Matrix.submatrix_apply]
    exact Fintype.sum_equiv e _ _ (fun _ => rfl)
  rw [hmul]
  have htr : ((tensorMatrices (fun i => (A i ⊗ₖ B i) * M i)).submatrix e e).trace =
      (tensorMatrices (fun i => (A i ⊗ₖ B i) * M i)).trace := by
    simp only [Matrix.trace, Matrix.diag, Matrix.submatrix_apply]
    exact Fintype.sum_equiv e _ _ (fun _ => rfl)
  rw [htr, tensorMatrices_trace]

/-- Heisenberg (adjoint) action of a Kraus family. -/
def krausDual {ι κ keys : Type} [Fintype κ] [Fintype keys]
    (ks : keys → Matrix κ ι ℂ) (M : Square κ) : Square ι :=
  ∑ k, (ks k)ᴴ * M * ks k

def channelDual {ι κ : Type} [DecidableEq ι] [Fintype κ]
    (Φ : Channel ι κ) (M : Square κ) : Square ι :=
  krausDual Φ.kraus M

lemma applyKraus_posSemidef {ι κ keys : Type} [Fintype ι] [Fintype κ] [Fintype keys]
    (ks : keys → Matrix κ ι ℂ) {ρ : Square ι} (hρ : ρ.PosSemidef) :
    (applyKraus ks ρ).PosSemidef := by
  unfold applyKraus
  exact Matrix.posSemidef_sum _ fun k _ => hρ.mul_mul_conjTranspose_same (ks k)

lemma krausDual_posSemidef {ι κ keys : Type} [Fintype ι] [Fintype κ] [Fintype keys]
    (ks : keys → Matrix κ ι ℂ) {M : Square κ} (hM : M.PosSemidef) :
    (krausDual ks M).PosSemidef := by
  unfold krausDual
  apply Matrix.posSemidef_sum
  intro k _
  simpa [Matrix.conjTranspose_conjTranspose] using hM.mul_mul_conjTranspose_same (ks k)ᴴ

lemma channelDual_one {ι κ : Type} [DecidableEq ι] [Fintype κ] [DecidableEq κ]
    (Φ : Channel ι κ) : channelDual Φ 1 = 1 := by
  unfold channelDual krausDual
  simpa using Φ.complete

lemma channelDual_posSemidef {ι κ : Type} [Fintype ι] [DecidableEq ι] [Fintype κ]
    (Φ : Channel ι κ) {M : Square κ} (hM : M.PosSemidef) :
    (channelDual Φ M).PosSemidef :=
  krausDual_posSemidef Φ.kraus hM

lemma channelDual_herm {ι κ : Type} [DecidableEq ι] [Fintype κ]
    (Φ : Channel ι κ) {M : Square κ} (hM : M.IsHermitian) :
    (channelDual Φ M).IsHermitian := by
  unfold channelDual krausDual
  rw [Matrix.IsHermitian, Matrix.conjTranspose_sum]
  refine Finset.sum_congr rfl fun k _ => ?_
  rw [Matrix.conjTranspose_mul, Matrix.conjTranspose_mul, Matrix.conjTranspose_conjTranspose,
    hM.eq, Matrix.mul_assoc]

lemma channelDual_sub {ι κ : Type} [DecidableEq ι] [Fintype κ]
    (Φ : Channel ι κ) (M N : Square κ) :
    channelDual Φ (M - N) = channelDual Φ M - channelDual Φ N := by
  unfold channelDual krausDual
  rw [← Finset.sum_sub_distrib]
  refine Finset.sum_congr rfl fun k _ => ?_
  simp [Matrix.mul_sub, Matrix.sub_mul]

lemma channelDual_add {ι κ : Type} [DecidableEq ι] [Fintype κ]
    (Φ : Channel ι κ) (M N : Square κ) :
    channelDual Φ (M + N) = channelDual Φ M + channelDual Φ N := by
  unfold channelDual krausDual
  rw [← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl fun k _ => ?_
  simp [Matrix.mul_add, Matrix.add_mul]

lemma channelDual_sq_le_one {ι κ : Type} [Fintype ι] [DecidableEq ι] [Fintype κ] [DecidableEq κ]
    (Φ : Channel ι κ) {M : Square κ} (hM : M.IsHermitian)
    (h1 : (1 - M).PosSemidef) (h2 : (1 + M).PosSemidef) :
    (1 - channelDual Φ M * channelDual Φ M).PosSemidef := by
  have hp1 : (1 - channelDual Φ M).PosSemidef := by
    rw [← channelDual_one Φ, ← channelDual_sub]
    exact channelDual_posSemidef Φ h1
  have hp2 : (1 + channelDual Φ M).PosSemidef := by
    rw [← channelDual_one Φ, ← channelDual_add]
    exact channelDual_posSemidef Φ h2
  exact sq_le_one_of_pm_posSemidef (channelDual_herm Φ hM) hp1 hp2

lemma trace_mul_applyKraus {ι κ keys : Type} [Fintype ι] [Fintype κ] [Fintype keys]
    (ks : keys → Matrix κ ι ℂ) (M : Square κ) (ρ : Square ι) :
    (M * applyKraus ks ρ).trace = (krausDual ks M * ρ).trace := by
  unfold applyKraus krausDual
  rw [Matrix.mul_sum, Matrix.sum_mul, Matrix.trace_sum, Matrix.trace_sum]
  refine Finset.sum_congr rfl fun k _ => ?_
  calc
    (M * (ks k * ρ * (ks k)ᴴ)).trace = (((M * ks k) * ρ) * (ks k)ᴴ).trace := by
      simp only [Matrix.mul_assoc]
    _ = ((ks k)ᴴ * ((M * ks k) * ρ)).trace := Matrix.trace_mul_comm _ _
    _ = ((ks k)ᴴ * M * ks k * ρ).trace := by simp only [Matrix.mul_assoc]

lemma applyKraus_trace {ι κ keys : Type} [Fintype ι] [DecidableEq ι] [Fintype κ] [DecidableEq κ]
    [Fintype keys] (ks : keys → Matrix κ ι ℂ) (hcomp : ∑ k, (ks k)ᴴ * ks k = 1) (ρ : Square ι) :
    (applyKraus ks ρ).trace = ρ.trace := by
  have h := trace_mul_applyKraus ks 1 ρ
  simp only [Matrix.one_mul, krausDual, Matrix.mul_one, hcomp] at h
  exact h

lemma productKraus_complete {n : ℕ} {ι κ : Fin n → Type}
    [∀ i, Fintype (ι i)] [∀ i, DecidableEq (ι i)]
    [∀ i, Fintype (κ i)] [∀ i, DecidableEq (κ i)]
    (maps : (i : Fin n) → Channel (ι i) (κ i)) :
    ∑ k, (productKraus maps k)ᴴ * productKraus maps k = 1 := by
  simp only [productKraus, tensorMatrices_conjTranspose, tensorMatrices_mul]
  rw [← tensorMatrices_one]
  ext row col
  simp only [Matrix.sum_apply, tensorMatrices, Matrix.of_apply]
  have h := (Fintype.prod_sum (fun i (ki : Fin (maps i).count) =>
    (((maps i).kraus ki)ᴴ * (maps i).kraus ki) (row i) (col i))).symm
  rw [h]
  refine Finset.prod_congr rfl fun i _ => ?_
  have hc := congrFun (congrFun (maps i).complete (row i)) (col i)
  simpa [Matrix.sum_apply] using hc

lemma applyLeft_applyRight_comm {α β γ δ k1 k2 : Type}
    [Fintype α] [DecidableEq α] [Fintype β] [DecidableEq β]
    [Fintype γ] [DecidableEq γ] [Fintype δ] [DecidableEq δ]
    [Fintype k1] [Fintype k2]
    (ks1 : k1 → Matrix γ α ℂ) (ks2 : k2 → Matrix δ β ℂ) (x : Square (α × β)) :
    applyLeft ks1 (applyRight ks2 x) = applyRight ks2 (applyLeft ks1 x) := by
  unfold applyLeft applyRight applyKraus
  simp only [Matrix.mul_sum, Matrix.sum_mul]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun b _ => Finset.sum_congr rfl fun a _ => ?_
  have h1 : (ks1 a ⊗ₖ (1 : Square δ)) * ((1 : Square α) ⊗ₖ ks2 b) =
      ((1 : Square γ) ⊗ₖ ks2 b) * (ks1 a ⊗ₖ (1 : Square β)) := by
    rw [← Matrix.mul_kronecker_mul, ← Matrix.mul_kronecker_mul]
    simp
  have h2 : ((1 : Square α) ⊗ₖ ks2 b)ᴴ * (ks1 a ⊗ₖ (1 : Square δ))ᴴ =
      (ks1 a ⊗ₖ (1 : Square β))ᴴ * ((1 : Square γ) ⊗ₖ ks2 b)ᴴ := by
    rw [← Matrix.conjTranspose_mul, ← Matrix.conjTranspose_mul, h1]
  calc
    (ks1 a ⊗ₖ (1 : Square δ)) * ((1 : Square α) ⊗ₖ ks2 b * x * ((1 : Square α) ⊗ₖ ks2 b)ᴴ) *
        (ks1 a ⊗ₖ (1 : Square δ))ᴴ
      = ((ks1 a ⊗ₖ (1 : Square δ)) * ((1 : Square α) ⊗ₖ ks2 b)) * x *
          (((1 : Square α) ⊗ₖ ks2 b)ᴴ * (ks1 a ⊗ₖ (1 : Square δ))ᴴ) := by
            simp only [Matrix.mul_assoc]
    _ = (((1 : Square γ) ⊗ₖ ks2 b) * (ks1 a ⊗ₖ (1 : Square β))) * x *
          ((ks1 a ⊗ₖ (1 : Square β))ᴴ * ((1 : Square γ) ⊗ₖ ks2 b)ᴴ) := by rw [h1, h2]
    _ = ((1 : Square γ) ⊗ₖ ks2 b) * (ks1 a ⊗ₖ (1 : Square β) * x * (ks1 a ⊗ₖ (1 : Square β))ᴴ) *
          ((1 : Square γ) ⊗ₖ ks2 b)ᴴ := by
            simp only [Matrix.mul_assoc]

lemma applyRight_comp {ref α β γ k1 k2 : Type}
    [Fintype ref] [DecidableEq ref] [Fintype α] [Fintype β] [Fintype k1] [Fintype k2]
    (ks1 : k1 → Matrix β α ℂ) (ks2 : k2 → Matrix γ β ℂ) (x : Square (ref × α)) :
    applyRight ks2 (applyRight ks1 x) =
      applyRight (fun p : k2 × k1 => ks2 p.1 * ks1 p.2) x := by
  unfold applyRight applyKraus
  simp only [Matrix.mul_sum, Matrix.sum_mul, Fintype.sum_prod_type]
  refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun b _ => ?_
  have h : ((1 : Square ref) ⊗ₖ ks2 a) * ((1 : Square ref) ⊗ₖ ks1 b) =
      (1 : Square ref) ⊗ₖ (ks2 a * ks1 b) := by
    rw [← Matrix.mul_kronecker_mul, Matrix.one_mul]
  have h' : ((1 : Square ref) ⊗ₖ ks1 b)ᴴ * ((1 : Square ref) ⊗ₖ ks2 a)ᴴ =
      ((1 : Square ref) ⊗ₖ (ks2 a * ks1 b))ᴴ := by
    rw [← Matrix.conjTranspose_mul, h]
  calc
    ((1 : Square ref) ⊗ₖ ks2 a) *
        (((1 : Square ref) ⊗ₖ ks1 b) * x * ((1 : Square ref) ⊗ₖ ks1 b)ᴴ) *
        ((1 : Square ref) ⊗ₖ ks2 a)ᴴ
      = (((1 : Square ref) ⊗ₖ ks2 a) * ((1 : Square ref) ⊗ₖ ks1 b)) * x *
          (((1 : Square ref) ⊗ₖ ks1 b)ᴴ * ((1 : Square ref) ⊗ₖ ks2 a)ᴴ) := by
          simp only [Matrix.mul_assoc]
    _ = ((1 : Square ref) ⊗ₖ (ks2 a * ks1 b)) * x * ((1 : Square ref) ⊗ₖ (ks2 a * ks1 b))ᴴ := by
          rw [h, h']

lemma applyLeft_entry {α β γ keys : Type}
    [Fintype α] [Fintype β] [DecidableEq β] [Fintype keys]
    (ks : keys → Matrix γ α ℂ) (x : Square (α × β)) (g g' : γ) (b b' : β) :
    applyLeft ks x (g, b) (g', b') =
      ∑ k : keys, ∑ a1 : α, ∑ a2 : α,
        ks k g a1 * x (a1, b) (a2, b') * star (ks k g' a2) := by
  simp only [applyLeft, applyKraus, Matrix.sum_apply, Matrix.mul_apply,
    Matrix.conjTranspose_apply, Matrix.kroneckerMap_apply, Matrix.one_apply]
  refine Finset.sum_congr rfl fun k _ => ?_
  rw [Fintype.sum_prod_type]
  have h1 : ∀ a2 b2,
      (∑ y : α × β, (ks k g y.1 * (if b = y.2 then (1 : ℂ) else 0)) * x y (a2, b2)) *
        star (ks k g' a2 * (if b' = b2 then (1 : ℂ) else 0)) =
      if b' = b2 then
        (∑ a1 : α, ks k g a1 * x (a1, b) (a2, b')) * star (ks k g' a2)
      else 0 := by
    intro a2 b2
    by_cases hb : b' = b2
    · subst hb
      simp only [ite_true, mul_one]
      congr 1
      rw [Fintype.sum_prod_type]
      refine Finset.sum_congr rfl fun a1 _ => ?_
      simp
    · simp [hb]
  simp_rw [h1, Finset.sum_ite_eq, Finset.mem_univ, ite_true, Finset.sum_mul]
  exact Finset.sum_comm

lemma applyRight_entry {α β γ keys : Type}
    [Fintype α] [DecidableEq α] [Fintype β] [Fintype keys]
    (ks : keys → Matrix γ β ℂ) (x : Square (α × β)) (a a' : α) (g g' : γ) :
    applyRight ks x (a, g) (a', g') =
      ∑ k : keys, ∑ b1 : β, ∑ b2 : β,
        ks k g b1 * x (a, b1) (a', b2) * star (ks k g' b2) := by
  simp only [applyRight, applyKraus, Matrix.sum_apply, Matrix.mul_apply,
    Matrix.conjTranspose_apply, Matrix.kroneckerMap_apply, Matrix.one_apply]
  refine Finset.sum_congr rfl fun k _ => ?_
  rw [Fintype.sum_prod_type]
  have h1 : ∀ a2 b2,
      (∑ y : α × β, ((if a = y.1 then (1 : ℂ) else 0) * ks k g y.2) * x y (a2, b2)) *
        star ((if a' = a2 then (1 : ℂ) else 0) * ks k g' b2) =
      if a' = a2 then
        (∑ b1 : β, ks k g b1 * x (a, b1) (a', b2)) * star (ks k g' b2)
      else 0 := by
    intro a2 b2
    by_cases ha : a' = a2
    · subst ha
      simp only [ite_true, one_mul]
      congr 1
      rw [Fintype.sum_prod_type]
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun b1 _ => ?_
      simp
    · simp [ha]
  simp_rw [h1]
  rw [Finset.sum_comm]
  simp_rw [Finset.sum_ite_eq, Finset.mem_univ, ite_true, Finset.sum_mul]
  exact Finset.sum_comm

lemma applyLeft_productKraus_tensorBipartite {n : ℕ} {α β γ : Fin n → Type}
    [∀ i, Fintype (α i)] [∀ i, DecidableEq (α i)]
    [∀ i, Fintype (β i)] [∀ i, DecidableEq (β i)]
    [∀ i, Fintype (γ i)] [∀ i, DecidableEq (γ i)]
    (maps : (i : Fin n) → Channel (α i) (γ i))
    (M : (i : Fin n) → Square (α i × β i)) :
    applyLeft (productKraus maps) (tensorBipartite M) =
      tensorBipartite (fun i => applyLeft (maps i).kraus (M i)) := by
  ext ⟨g, b⟩ ⟨g', b'⟩
  rw [applyLeft_entry]
  simp only [tensorBipartite, Matrix.of_apply, applyLeft_entry, productKraus, tensorMatrices]
  have hdist1 := (Fintype.prod_sum (fun i (ki : Fin (maps i).count) =>
    ∑ a1 : α i, ∑ a2 : α i,
      (maps i).kraus ki (g i) a1 * M i (a1, b i) (a2, b' i) * star ((maps i).kraus ki (g' i) a2))).symm
  rw [← hdist1]
  refine Finset.sum_congr rfl fun k _ => ?_
  have hdist2 := (Fintype.prod_sum (fun i (a1 : α i) =>
    ∑ a2 : α i,
      (maps i).kraus (k i) (g i) a1 * M i (a1, b i) (a2, b' i) * star ((maps i).kraus (k i) (g' i) a2))).symm
  rw [← hdist2]
  refine Finset.sum_congr rfl fun a1 _ => ?_
  have hdist3 := (Fintype.prod_sum (fun i (a2 : α i) =>
    (maps i).kraus (k i) (g i) (a1 i) * M i (a1 i, b i) (a2, b' i) *
      star ((maps i).kraus (k i) (g' i) a2))).symm
  rw [← hdist3]
  refine Finset.sum_congr rfl fun a2 _ => ?_
  simp only [star_prod, ← Finset.prod_mul_distrib]

lemma applyRight_productKraus_tensorBipartite {n : ℕ} {α β γ : Fin n → Type}
    [∀ i, Fintype (α i)] [∀ i, DecidableEq (α i)]
    [∀ i, Fintype (β i)] [∀ i, DecidableEq (β i)]
    [∀ i, Fintype (γ i)] [∀ i, DecidableEq (γ i)]
    (maps : (i : Fin n) → Channel (β i) (γ i))
    (M : (i : Fin n) → Square (α i × β i)) :
    applyRight (productKraus maps) (tensorBipartite M) =
      tensorBipartite (fun i => applyRight (maps i).kraus (M i)) := by
  ext ⟨a, g⟩ ⟨a', g'⟩
  rw [applyRight_entry]
  simp only [tensorBipartite, Matrix.of_apply, applyRight_entry, productKraus, tensorMatrices]
  have hdist1 := (Fintype.prod_sum (fun i (ki : Fin (maps i).count) =>
    ∑ b1 : β i, ∑ b2 : β i,
      (maps i).kraus ki (g i) b1 * M i (a i, b1) (a' i, b2) * star ((maps i).kraus ki (g' i) b2))).symm
  rw [← hdist1]
  refine Finset.sum_congr rfl fun k _ => ?_
  have hdist2 := (Fintype.prod_sum (fun i (b1 : β i) =>
    ∑ b2 : β i,
      (maps i).kraus (k i) (g i) b1 * M i (a i, b1) (a' i, b2) * star ((maps i).kraus (k i) (g' i) b2))).symm
  rw [← hdist2]
  refine Finset.sum_congr rfl fun b1 _ => ?_
  have hdist3 := (Fintype.prod_sum (fun i (b2 : β i) =>
    (maps i).kraus (k i) (g i) (b1 i) * M i (a i, b1 i) (a' i, b2) *
      star ((maps i).kraus (k i) (g' i) b2))).symm
  rw [← hdist3]
  refine Finset.sum_congr rfl fun b2 _ => ?_
  simp only [star_prod, ← Finset.prod_mul_distrib]

/-! ### Partial Trace & TraceDistanceAtMost Utilities -/

def partialTraceRight {α β : Type} [Fintype β] (X : Square (α × β)) : Square α :=
  Matrix.of fun a a' => ∑ b : β, X (a, b) (a', b)

def partialTraceLeft {α β : Type} [Fintype α] (X : Square (α × β)) : Square β :=
  Matrix.of fun b b' => ∑ a : α, X (a, b) (a, b')

lemma partialTraceRight_posSemidef {α β : Type} [Fintype α] [DecidableEq α]
    [Fintype β] [DecidableEq β] {X : Square (α × β)} (hX : X.PosSemidef) :
    (partialTraceRight X).PosSemidef := by
  have heq : partialTraceRight X =
      applyKraus (fun b : β => Matrix.of fun a (p : α × β) => if p = (a, b) then (1 : ℂ) else 0) X := by
    ext a a'
    simp [partialTraceRight, applyKraus, Matrix.sum_apply, Matrix.mul_apply, Fintype.sum_prod_type]
  rw [heq]
  exact applyKraus_posSemidef _ hX

lemma partialTraceLeft_posSemidef {α β : Type} [Fintype α] [DecidableEq α]
    [Fintype β] [DecidableEq β] {X : Square (α × β)} (hX : X.PosSemidef) :
    (partialTraceLeft X).PosSemidef := by
  have heq : partialTraceLeft X =
      applyKraus (fun a : α => Matrix.of fun b (p : α × β) => if p = (a, b) then (1 : ℂ) else 0) X := by
    ext b b'
    simp [partialTraceLeft, applyKraus, Matrix.sum_apply, Matrix.mul_apply, Fintype.sum_prod_type]
  rw [heq]
  exact applyKraus_posSemidef _ hX

lemma trace_partialTraceRight {α β : Type} [Fintype α] [Fintype β] (X : Square (α × β)) :
    (partialTraceRight X).trace = X.trace := by
  simp [partialTraceRight, Matrix.trace, Matrix.diag, Fintype.sum_prod_type]

lemma trace_partialTraceLeft {α β : Type} [Fintype α] [Fintype β] (X : Square (α × β)) :
    (partialTraceLeft X).trace = X.trace := by
  simp only [partialTraceLeft, Matrix.trace, Matrix.diag, Matrix.of_apply, Fintype.sum_prod_type]
  exact Finset.sum_comm

lemma trace_mul_kronecker_one_right {α β : Type} [Fintype α] [Fintype β] [DecidableEq β]
    (M : Square α) (X : Square (α × β)) :
    ((M ⊗ₖ (1 : Square β)) * X).trace = (M * partialTraceRight X).trace := by
  simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, Fintype.sum_prod_type, partialTraceRight,
    Matrix.of_apply, Matrix.kroneckerMap_apply, Matrix.one_apply, mul_ite, mul_one, mul_zero,
    ite_mul, zero_mul, Finset.sum_ite_eq, Finset.mem_univ, ite_true, Finset.mul_sum]
  refine Finset.sum_congr rfl fun a _ => ?_
  rw [Finset.sum_comm]

lemma trace_mul_kronecker_one_left {α β : Type} [Fintype α] [DecidableEq α] [Fintype β]
    (N : Square β) (X : Square (α × β)) :
    (((1 : Square α) ⊗ₖ N) * X).trace = (N * partialTraceLeft X).trace := by
  simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, Fintype.sum_prod_type, partialTraceLeft,
    Matrix.of_apply, Matrix.kroneckerMap_apply, Matrix.one_apply, ite_mul, one_mul, zero_mul,
    Finset.mul_sum]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun b _ => ?_
  conv_lhs =>
    arg 2; ext a
    rw [Finset.sum_comm]
    simp only [Finset.sum_ite_eq, Finset.mem_univ, ite_true]
  rw [Finset.sum_comm]

lemma traceDistanceAtMost_applyRight {ref α β keys : Type}
    [Fintype ref] [DecidableEq ref] [Fintype α] [DecidableEq α]
    [Fintype β] [DecidableEq β] [Fintype keys]
    (ks : keys → Matrix β α ℂ) (hcomp : ∑ k, (ks k)ᴴ * ks k = 1)
    {p q : Square (ref × α)} {bound : ℝ}
    (h : TraceDistanceAtMost p q bound) :
    TraceDistanceAtMost (applyRight ks p) (applyRight ks q) bound := by
  intro E hE h1E
  have hlin : applyRight ks p - applyRight ks q = applyRight ks (p - q) := by
    unfold applyRight applyKraus
    rw [← Finset.sum_sub_distrib]
    refine Finset.sum_congr rfl fun k _ => ?_
    simp [Matrix.mul_sub, Matrix.sub_mul]
  rw [hlin, applyRight, trace_mul_applyKraus]
  have hE' : (krausDual (fun k => (1 : Square ref) ⊗ₖ ks k) E).PosSemidef :=
    krausDual_posSemidef _ hE
  have hcomp' : ∑ k, ((1 : Square ref) ⊗ₖ ks k)ᴴ * ((1 : Square ref) ⊗ₖ ks k) = 1 := by
    have hterm : ∀ k, ((1 : Square ref) ⊗ₖ ks k)ᴴ * ((1 : Square ref) ⊗ₖ ks k) =
        (1 : Square ref) ⊗ₖ ((ks k)ᴴ * ks k) := by
      intro k
      rw [Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one, ← Matrix.mul_kronecker_mul,
        Matrix.one_mul]
    simp_rw [hterm]
    have hsum : ∑ k, (1 : Square ref) ⊗ₖ ((ks k)ᴴ * ks k) =
        (1 : Square ref) ⊗ₖ (∑ k, (ks k)ᴴ * ks k) := by
      ext ⟨r, a⟩ ⟨r', a'⟩
      simp [Matrix.sum_apply, Matrix.kroneckerMap_apply, Finset.mul_sum]
    rw [hsum, hcomp, Matrix.one_kronecker_one]
  have h1E' : (1 - krausDual (fun k => (1 : Square ref) ⊗ₖ ks k) E).PosSemidef := by
    have heq : 1 - krausDual (fun k => (1 : Square ref) ⊗ₖ ks k) E =
        krausDual (fun k => (1 : Square ref) ⊗ₖ ks k) (1 - E) := by
      unfold krausDual
      rw [← hcomp', ← Finset.sum_sub_distrib]
      refine Finset.sum_congr rfl fun k _ => ?_
      simp [Matrix.mul_sub, Matrix.sub_mul]
    rw [heq]
    exact krausDual_posSemidef _ h1E
  exact h _ hE' h1E'

lemma traceDistanceAtMost_of_convex {ι : Type} [Fintype ι] [DecidableEq ι]
    {η τ : Square ι} (hη : η.PosSemidef) (hη_tr : η.trace = 1)
    (hτ : τ.PosSemidef) (hτ_tr : τ.trace = 1)
    {p : ℝ} (_hp0 : 0 ≤ p) (hp1 : p ≤ 1) :
    TraceDistanceAtMost ((p : ℂ) • η + ((1 - p : ℝ) : ℂ) • τ) η (1 - p) := by
  intro E hE h1E
  have hdiff : ((p : ℂ) • η + ((1 - p : ℝ) : ℂ) • τ) - η = ((1 - p : ℝ) : ℂ) • (τ - η) := by
    ext i j; simp; ring
  rw [hdiff, Matrix.mul_smul, Matrix.trace_smul, smul_eq_mul, Complex.mul_re,
    Complex.ofReal_re, Complex.ofReal_im, zero_mul, sub_zero, abs_mul,
    abs_of_nonneg (by linarith : 0 ≤ 1 - p)]
  have h1 : 0 ≤ (E * τ).trace.re := (posSemidef_trace_mul_nonneg hE hτ).1
  have h2 : (E * τ).trace.re ≤ 1 := by
    have := trace_mul_le_of_posSemidef hτ h1E
    simpa [hτ_tr] using this
  have h3 : 0 ≤ (E * η).trace.re := (posSemidef_trace_mul_nonneg hE hη).1
  have h4 : (E * η).trace.re ≤ 1 := by
    have := trace_mul_le_of_posSemidef hη h1E
    simpa [hη_tr] using this
  have habs : |(E * (τ - η)).trace.re| ≤ 1 := by
    rw [Matrix.mul_sub, Matrix.trace_sub, Complex.sub_re, abs_le]
    constructor <;> linarith
  nlinarith

lemma traceDistanceAtMost_kronecker_right {α β : Type} [Fintype α] [DecidableEq α]
    [Fintype β] [DecidableEq β] {p q : Square α} {σ : Square β}
    (hσ : σ.PosSemidef) (hσ_tr : σ.trace = 1) {bound : ℝ}
    (h : TraceDistanceAtMost p q bound) :
    TraceDistanceAtMost (p ⊗ₖ σ) (q ⊗ₖ σ) bound := by
  intro E hE h1E
  obtain ⟨Sσ, hSσ_pos, hSσ_sq⟩ := exists_psdSqrt hσ
  have hSσ_h := hSσ_pos.isHermitian
  let K : β → Matrix (α × β) α ℂ := fun b =>
    Matrix.of fun p' a => if p'.1 = a then Sσ p'.2 b else 0
  set E' : Square α := krausDual K E
  have hE'_pos : E'.PosSemidef := krausDual_posSemidef K hE
  have hK_comp : ∑ b, (K b)ᴴ * K b = 1 := by
    ext a a'
    simp only [Matrix.sum_apply, Matrix.mul_apply, Matrix.conjTranspose_apply, K, Matrix.of_apply,
      Fintype.sum_prod_type, Matrix.one_apply]
    have hinner : ∀ b x b',
        star (if x = a then Sσ b' b else 0) * (if x = a' then Sσ b' b else 0) =
        if x = a then (if a = a' then star (Sσ b' b) * Sσ b' b else 0) else 0 := by
      intro b x b'
      by_cases hx : x = a
      · subst hx; by_cases haa : x = a' <;> simp [haa]
      · simp [hx]
    simp_rw [hinner]
    have hswap : ∀ b : β,
        (∑ x : α, ∑ b' : β, if x = a then (if a = a' then star (Sσ b' b) * Sσ b' b else 0) else 0) =
        if a = a' then ∑ b' : β, star (Sσ b' b) * Sσ b' b else 0 := by
      intro b
      rw [Finset.sum_comm]
      simp only [Finset.sum_ite_eq', Finset.mem_univ, ite_true]
      by_cases haa : a = a' <;> simp [haa]
    simp_rw [hswap]
    by_cases haa : a = a'
    · subst haa
      simp only [ite_true]
      calc
        ∑ b : β, ∑ b' : β, star (Sσ b' b) * Sσ b' b
            = ∑ b : β, (Sσᴴ * Sσ) b b := by
              refine Finset.sum_congr rfl fun b _ => ?_
              simp [Matrix.mul_apply, Matrix.conjTranspose_apply]
        _ = (Sσᴴ * Sσ).trace := rfl
        _ = σ.trace := by rw [hSσ_h.eq, hSσ_sq]
        _ = 1 := hσ_tr
    · simp [haa]
  have h1E'_pos : (1 - E').PosSemidef := by
    have heq : 1 - E' = krausDual K (1 - E) := by
      dsimp [E', krausDual]
      rw [← hK_comp, ← Finset.sum_sub_distrib]
      refine Finset.sum_congr rfl fun b _ => ?_
      simp [Matrix.mul_sub, Matrix.sub_mul]
    rw [heq]
    exact krausDual_posSemidef K h1E
  have htr : (E * ((p ⊗ₖ σ) - (q ⊗ₖ σ))).trace = (E' * (p - q)).trace := by
    have hsub : (p ⊗ₖ σ) - (q ⊗ₖ σ) = (p - q) ⊗ₖ σ := by
      ext ⟨a1, b1⟩ ⟨a2, b2⟩; simp [Matrix.kroneckerMap_apply]; ring
    rw [hsub]
    have hE'_entry : ∀ a1 a2, E' a1 a2 = ∑ b1 : β, ∑ b2 : β, E (a1, b1) (a2, b2) * σ b2 b1 := by
      intro a1 a2
      dsimp [E', krausDual]
      simp only [Matrix.sum_apply, Matrix.mul_apply, Matrix.conjTranspose_apply, K, Matrix.of_apply,
        Fintype.sum_prod_type]
      have hterm1 : ∀ b a' b2,
          (∑ x1 : α, ∑ b1 : β, star (if x1 = a1 then Sσ b1 b else 0) * E (x1, b1) (a', b2)) *
            (if a' = a2 then Sσ b2 b else 0) =
          if a' = a2 then
            (∑ b1 : β, star (Sσ b1 b) * E (a1, b1) (a2, b2)) * Sσ b2 b
          else 0 := by
        intro b a' b2
        by_cases ha : a' = a2
        · subst ha
          simp only [ite_true]
          congr 1
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun b1 _ => ?_
          have : ∑ x1 : α, star (if x1 = a1 then Sσ b1 b else 0) * E (x1, b1) (a', b2) =
              star (Sσ b1 b) * E (a1, b1) (a', b2) := by
            rw [Finset.sum_eq_single a1]
            · simp
            · intro x1 _ hx1; simp [hx1]
            · intro h; exact (h (Finset.mem_univ a1)).elim
          exact this
        · simp [ha]
      simp_rw [hterm1]
      have hterm2 : ∀ b : β,
          (∑ a' : α, ∑ b2 : β,
            if a' = a2 then (∑ b1 : β, star (Sσ b1 b) * E (a1, b1) (a2, b2)) * Sσ b2 b else 0) =
          ∑ b2 : β, (∑ b1 : β, star (Sσ b1 b) * E (a1, b1) (a2, b2)) * Sσ b2 b := by
        intro b
        rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun b2 _ => ?_
        simp
      simp_rw [hterm2]
      calc
        ∑ b : β, ∑ b2 : β, (∑ b1 : β, star (Sσ b1 b) * E (a1, b1) (a2, b2)) * Sσ b2 b
            = ∑ b1 : β, ∑ b2 : β, E (a1, b1) (a2, b2) * (∑ b : β, Sσ b2 b * star (Sσ b1 b)) := by
              simp only [Finset.sum_mul, Finset.mul_sum]
              rw [Finset.sum_comm]
              conv_lhs =>
                arg 2; ext b2
                rw [Finset.sum_comm]
              rw [Finset.sum_comm]
              refine Finset.sum_congr rfl fun b1 _ => Finset.sum_congr rfl fun b2 _ =>
                Finset.sum_congr rfl fun b _ => by ring
        _ = ∑ b1 : β, ∑ b2 : β, E (a1, b1) (a2, b2) * σ b2 b1 := by
              refine Finset.sum_congr rfl fun b1 _ => Finset.sum_congr rfl fun b2 _ => ?_
              congr 1
              have he : (Sσ * Sσᴴ) b2 b1 = σ b2 b1 := by rw [hSσ_h.eq, hSσ_sq]
              simpa [Matrix.mul_apply, Matrix.conjTranspose_apply] using he
    simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, Fintype.sum_prod_type,
      Matrix.kroneckerMap_apply, hE'_entry, Finset.sum_mul]
    refine Finset.sum_congr rfl fun a1 _ => ?_
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun a2 _ => ?_
    refine Finset.sum_congr rfl fun b1 _ => ?_
    refine Finset.sum_congr rfl fun b2 _ => by ring
  rw [htr]
  exact h E' hE'_pos h1E'_pos

lemma traceDistanceAtMost_submatrix_equiv {α β : Type} [Fintype α] [DecidableEq α]
    [Fintype β] [DecidableEq β] (e : β ≃ α) {p q : Square α} {bound : ℝ}
    (h : TraceDistanceAtMost p q bound) :
    TraceDistanceAtMost (p.submatrix e e) (q.submatrix e e) bound := by
  intro E hE h1E
  set E' : Square α := E.submatrix e.symm e.symm
  have hE' : E'.PosSemidef := hE.submatrix e.symm
  have h1E' : (1 - E').PosSemidef := by
    have heq : 1 - E' = (1 - E).submatrix e.symm e.symm := by
      ext x y
      by_cases hxy : x = y
      · subst hxy; simp [E']
      · have hne : e.symm x ≠ e.symm y := fun h => hxy (e.symm.injective h)
        simp [E', hxy, hne]
    rw [heq]
    exact h1E.submatrix e.symm
  have htr : (E * (p.submatrix e e - q.submatrix e e)).trace = (E' * (p - q)).trace := by
    simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, Matrix.sub_apply, Matrix.submatrix_apply, E']
    refine Fintype.sum_equiv e _ _ fun b => ?_
    refine Fintype.sum_equiv e _ _ fun b' => ?_
    simp
  rw [htr]
  exact h E' hE' h1E'

lemma traceDistanceAtMost_trans {ι : Type} [Fintype ι] [DecidableEq ι]
    {p q r : Square ι} {b1 b2 : ℝ}
    (h1 : TraceDistanceAtMost p q b1) (h2 : TraceDistanceAtMost q r b2) :
    TraceDistanceAtMost p r (b1 + b2) := by
  intro E hE h1E
  have hsub : p - r = (p - q) + (q - r) := by abel
  rw [hsub, Matrix.mul_add, Matrix.trace_add, Complex.add_re]
  exact le_trans (abs_add_le _ _) (add_le_add (h1 E hE h1E) (h2 E hE h1E))

def tensorMatricesGen {J : Type} [Fintype J] {α β : J → Type}
    (m : (j : J) → Matrix (β j) (α j) ℂ) :
    Matrix ((j : J) → β j) ((j : J) → α j) ℂ :=
  Matrix.of fun row col => ∏ j, m j (row j) (col j)

lemma tensorMatricesGen_mul {J : Type} [Fintype J] {α β γ : J → Type}
    [∀ j, Fintype (β j)] [DecidableEq J]
    (A : (j : J) → Matrix (α j) (β j) ℂ)
    (B : (j : J) → Matrix (β j) (γ j) ℂ) :
    tensorMatricesGen A * tensorMatricesGen B = tensorMatricesGen (fun j => A j * B j) := by
  ext row col
  simp only [Matrix.mul_apply, tensorMatricesGen, Matrix.of_apply]
  have h := (Fintype.prod_sum (fun j (k : β j) => A j (row j) k * B j k (col j))).symm
  convert h using 1
  refine Finset.sum_congr rfl fun f _ => ?_
  rw [← Finset.prod_mul_distrib]

lemma tensorMatricesGen_conjTranspose {J : Type} [Fintype J] {α β : J → Type}
    (A : (j : J) → Matrix (α j) (β j) ℂ) :
    (tensorMatricesGen A)ᴴ = tensorMatricesGen (fun j => (A j)ᴴ) := by
  ext row col
  simp [tensorMatricesGen]

lemma tensorMatricesGen_trace {J : Type} [Fintype J] [DecidableEq J] {α : J → Type}
    [∀ j, Fintype (α j)] (A : (j : J) → Square (α j)) :
    (tensorMatricesGen A).trace = ∏ j, (A j).trace := by
  simp only [Matrix.trace, Matrix.diag, tensorMatricesGen, Matrix.of_apply]
  exact (Fintype.prod_sum (fun j (x : α j) => A j x x)).symm

lemma tensorMatricesGen_posSemidef {J : Type} [Fintype J] [DecidableEq J] {α : J → Type}
    [∀ j, Fintype (α j)] [∀ j, DecidableEq (α j)]
    {A : (j : J) → Square (α j)} (hA : ∀ j, (A j).PosSemidef) :
    (tensorMatricesGen A).PosSemidef := by
  have heq : tensorMatricesGen A =
      (tensorMatricesGen (fun j => psdSqrt (hA j)))ᴴ * tensorMatricesGen (fun j => psdSqrt (hA j)) := by
    rw [tensorMatricesGen_conjTranspose, tensorMatricesGen_mul]
    congr 1; ext j
    rw [(psdSqrt_herm (hA j)).eq, psdSqrt_mul_self (hA j)]
  rw [heq]
  exact Matrix.posSemidef_conjTranspose_mul_self _

lemma traceDistanceAtMost_product {n : ℕ} {α : Fin n → Type}
    [∀ i, Fintype (α i)] [∀ i, DecidableEq (α i)]
    {P Q : (i : Fin n) → Square (α i)}
    (hP : ∀ i, (P i).PosSemidef) (hP_tr : ∀ i, (P i).trace = 1)
    (hQ : ∀ i, (Q i).PosSemidef) (hQ_tr : ∀ i, (Q i).trace = 1)
    {δ : Fin n → ℝ} (hδ : ∀ i, TraceDistanceAtMost (P i) (Q i) (δ i)) :
    TraceDistanceAtMost (tensorMatrices P) (tensorMatrices Q) (∑ i, δ i) := by
  let M : ℕ → Square ((i : Fin n) → α i) :=
    fun k => tensorMatrices (fun i => if i.val < k then P i else Q i)
  have hstep : ∀ k : Fin n, TraceDistanceAtMost (M (k.val + 1)) (M k.val) (δ k) := by
    intro k
    let e : ((i : Fin n) → α i) ≃ α k × ((j : {j : Fin n // j ≠ k}) → α j.1) :=
      { toFun := fun f => (f k, fun j => f j.1)
        invFun := fun ⟨x, g⟩ i => if h : i = k then h ▸ x else g ⟨i, h⟩
        left_inv := fun f => by
          ext i
          by_cases h : i = k
          · subst h; simp
          · simp [h]
        right_inv := fun ⟨x, g⟩ => by
          ext
          · simp
          · rename_i j; simp [j.2] }
    let fR : (j : {j : Fin n // j ≠ k}) → Square (α j.1) :=
      fun j => if j.1.val < k.val then P j.1 else Q j.1
    let R : Square ((j : {j : Fin n // j ≠ k}) → α j.1) := tensorMatricesGen fR
    have hfR : ∀ j, (fR j).PosSemidef := fun j => by
      dsimp [fR]; split_ifs
      · exact hP j.1
      · exact hQ j.1
    have hR_pos : R.PosSemidef := tensorMatricesGen_posSemidef hfR
    have hR_tr : R.trace = 1 := by
      dsimp only [R]
      rw [tensorMatricesGen_trace]
      refine Finset.prod_eq_one fun j _ => ?_
      dsimp [fR]; split_ifs
      · exact hP_tr j.1
      · exact hQ_tr j.1
    have hM1 : M (k.val + 1) = (P k ⊗ₖ R).submatrix e e := by
      ext x y
      simp only [M, tensorMatrices, tensorMatricesGen, Matrix.of_apply, Matrix.submatrix_apply,
        Matrix.kroneckerMap_apply, e, R, fR]
      rw [← Finset.mul_prod_erase Finset.univ _ (Finset.mem_univ k)]
      have hk : k.val < k.val + 1 := Nat.lt_succ_self _
      simp only [hk, ite_true]
      congr 1
      refine Finset.prod_bij (fun j hj => ⟨j, (Finset.mem_erase.mp hj).1⟩)
        (fun _ _ => Finset.mem_univ _)
        (fun _ _ _ _ h => congrArg Subtype.val h)
        (fun j _ => ⟨j.1, Finset.mem_erase.mpr ⟨j.2, Finset.mem_univ _⟩, by ext; rfl⟩)
        (fun j hj => ?_)
      have hne : j ≠ k := (Finset.mem_erase.mp hj).1
      have hiff : j.val < k.val + 1 ↔ j.val < k.val := by
        constructor
        · intro hlt; exact lt_of_le_of_ne (Nat.lt_succ_iff.mp hlt) (fun h => hne (Fin.ext h))
        · intro hlt; exact Nat.lt_succ_of_lt hlt
      simp [hiff]
    have hM0 : M k.val = (Q k ⊗ₖ R).submatrix e e := by
      ext x y
      simp only [M, tensorMatrices, tensorMatricesGen, Matrix.of_apply, Matrix.submatrix_apply,
        Matrix.kroneckerMap_apply, e, R, fR]
      rw [← Finset.mul_prod_erase Finset.univ _ (Finset.mem_univ k)]
      simp only [lt_irrefl, ite_false]
      congr 1
      refine Finset.prod_bij (fun j hj => ⟨j, (Finset.mem_erase.mp hj).1⟩)
        (fun _ _ => Finset.mem_univ _)
        (fun _ _ _ _ h => congrArg Subtype.val h)
        (fun j _ => ⟨j.1, Finset.mem_erase.mpr ⟨j.2, Finset.mem_univ _⟩, by ext; rfl⟩)
        (fun j _ => rfl)
    rw [hM1, hM0]
    exact traceDistanceAtMost_submatrix_equiv e (traceDistanceAtMost_kronecker_right hR_pos hR_tr (hδ k))
  have hind : ∀ m : ℕ, m ≤ n →
      TraceDistanceAtMost (M m) (M 0) (∑ i : Fin n, if i.val < m then δ i else 0) := by
    intro m
    induction m with
    | zero =>
      intro _
      intro E _ _
      simp
    | succ m ih =>
      intro hm
      have hprev := ih (Nat.le_of_succ_le hm)
      let km : Fin n := ⟨m, hm⟩
      have hs := hstep km
      have hsum : (∑ i : Fin n, if i.val < m + 1 then δ i else 0) =
          δ km + (∑ i : Fin n, if i.val < m then δ i else 0) := by
        rw [← Finset.add_sum_erase Finset.univ _ (Finset.mem_univ km)]
        have h1 : (if km.val < m + 1 then δ km else 0) = δ km := by simp [km]
        rw [h1]
        congr 1
        rw [← Finset.add_sum_erase Finset.univ (fun i : Fin n => if i.val < m then δ i else 0)
          (Finset.mem_univ km)]
        simp only [km, lt_irrefl, ite_false, zero_add]
        refine Finset.sum_congr rfl fun i hi => ?_
        have hne : i ≠ km := (Finset.mem_erase.mp hi).1
        have hiff : i.val < m + 1 ↔ i.val < m := by
          constructor
          · intro hlt; exact lt_of_le_of_ne (Nat.lt_succ_iff.mp hlt) (fun h => hne (Fin.ext h))
          · intro hlt; exact Nat.lt_succ_of_lt hlt
        simp [hiff]
      rw [hsum]
      exact traceDistanceAtMost_trans hs hprev
  have hfinal := hind n (le_refl n)
  have hMn : M n = tensorMatrices P := by
    dsimp [M]; congr 1; ext i; simp [i.isLt]
  have hM0 : M 0 = tensorMatrices Q := by
    simp [M]
  have hsum : (∑ i : Fin n, if i.val < n then δ i else 0) = ∑ i, δ i := by
    refine Finset.sum_congr rfl fun i _ => by simp [i.isLt]
  rwa [hMn, hM0, hsum] at hfinal

lemma traceDistanceAtMost_tensorBipartite {n : ℕ} {α β : Fin n → Type}
    [∀ i, Fintype (α i)] [∀ i, DecidableEq (α i)]
    [∀ i, Fintype (β i)] [∀ i, DecidableEq (β i)]
    {P Q : (i : Fin n) → Square (α i × β i)}
    (hP : ∀ i, (P i).PosSemidef) (hP_tr : ∀ i, (P i).trace = 1)
    (hQ : ∀ i, (Q i).PosSemidef) (hQ_tr : ∀ i, (Q i).trace = 1)
    {δ : Fin n → ℝ} (hδ : ∀ i, TraceDistanceAtMost (P i) (Q i) (δ i)) :
    TraceDistanceAtMost (tensorBipartite P) (tensorBipartite Q) (∑ i, δ i) := by
  let e := piProdEquiv α β
  have h1 : tensorBipartite P = (tensorMatrices P).submatrix e e := by
    ext ⟨a, b⟩ ⟨a', b'⟩; simp [tensorBipartite, tensorMatrices, e, piProdEquiv]
  have h2 : tensorBipartite Q = (tensorMatrices Q).submatrix e e := by
    ext ⟨a, b⟩ ⟨a', b'⟩; simp [tensorBipartite, tensorMatrices, e, piProdEquiv]
  rw [h1, h2]
  exact traceDistanceAtMost_submatrix_equiv e (traceDistanceAtMost_product hP hP_tr hQ hQ_tr hδ)

end TensorAndChannels

end

end PC002924

/-! ============================================================================
    Module: PauliAndIdeal.lean
    ============================================================================ -/

namespace PC002924

noncomputable section

/-! ### Section 1: Single-Qubit and Multi-Qubit Pauli Matrices -/

def pauli : Fin 4 → Square Qubit
  | ⟨0, _⟩ => 1
  | ⟨1, _⟩ => !![0, 1; 1, 0]
  | ⟨2, _⟩ => !![1, 0; 0, -1]
  | ⟨3, _⟩ => !![0, -Complex.I; Complex.I, 0]

def pauliSign (c q : Fin 4) : ℝ :=
  if c = 0 ∨ q = 0 ∨ c = q then 1 else -1

def pauliYSign1 (q : Fin 4) : ℝ :=
  if q = 3 then -1 else 1

def pauliYSign {n : ℕ} (P : Fin n → Fin 4) : ℝ :=
  ∏ i, pauliYSign1 (P i)

def pauliString {n : ℕ} (P : Fin n → Fin 4) : Square (Qubits n) :=
  tensorMatrices (fun i => pauli (P i))

lemma pauli_herm (a : Fin 4) : (pauli a).IsHermitian := by
  fin_cases a <;> ext i j <;> fin_cases i <;> fin_cases j <;> simp [pauli]

lemma pauli_sq (a : Fin 4) : pauli a * pauli a = 1 := by
  fin_cases a <;> ext i j <;> fin_cases i <;> fin_cases j <;>
    simp [pauli, Matrix.mul_apply, Fin.sum_univ_two]

lemma pauli_one_sub_posSemidef (a : Fin 4) : (1 - pauli a).PosSemidef := by
  have hsq : (1 / 2 : ℂ) • (1 - pauli a) =
      ((1 / 2 : ℂ) • (1 - pauli a))ᴴ * ((1 / 2 : ℂ) • (1 - pauli a)) := by
    simp only [Matrix.conjTranspose_smul, Matrix.conjTranspose_sub, Matrix.conjTranspose_one,
      (pauli_herm a).eq, Matrix.smul_mul, Matrix.mul_smul, smul_smul, Matrix.sub_mul,
      Matrix.mul_sub, Matrix.one_mul, Matrix.mul_one, pauli_sq a]
    have hst : star (1 / 2 : ℂ) = (1 / 2 : ℂ) := by simp
    rw [hst]
    ext i j; simp; ring
  have hpos : ((1 / 2 : ℂ) • (1 - pauli a)).PosSemidef := by
    rw [hsq]; exact Matrix.posSemidef_conjTranspose_mul_self _
  have h2 : (1 - pauli a) = (2 : ℂ) • ((1 / 2 : ℂ) • (1 - pauli a)) := by
    rw [smul_smul]; norm_num
  rw [h2]
  exact hpos.smul (complex_ofReal_nonneg (by norm_num : (0 : ℝ) ≤ 2))

lemma pauli_one_add_posSemidef (a : Fin 4) : (1 + pauli a).PosSemidef := by
  have hsq : (1 / 2 : ℂ) • (1 + pauli a) =
      ((1 / 2 : ℂ) • (1 + pauli a))ᴴ * ((1 / 2 : ℂ) • (1 + pauli a)) := by
    simp only [Matrix.conjTranspose_smul, Matrix.conjTranspose_add, Matrix.conjTranspose_one,
      (pauli_herm a).eq, Matrix.smul_mul, Matrix.mul_smul, smul_smul, Matrix.add_mul,
      Matrix.mul_add, Matrix.one_mul, Matrix.mul_one, pauli_sq a]
    have hst : star (1 / 2 : ℂ) = (1 / 2 : ℂ) := by simp
    rw [hst]
    ext i j; simp; ring
  have hpos : ((1 / 2 : ℂ) • (1 + pauli a)).PosSemidef := by
    rw [hsq]; exact Matrix.posSemidef_conjTranspose_mul_self _
  have h2 : (1 + pauli a) = (2 : ℂ) • ((1 / 2 : ℂ) • (1 + pauli a)) := by
    rw [smul_smul]; norm_num
  rw [h2]
  exact hpos.smul (complex_ofReal_nonneg (by norm_num : (0 : ℝ) ≤ 2))

lemma pauli_conj_pauli (c q : Fin 4) :
    pauli c * pauli q * pauli c = (pauliSign c q : ℂ) • pauli q := by
  fin_cases c <;> fin_cases q <;> ext i j <;> fin_cases i <;> fin_cases j <;>
    simp [pauli, pauliSign, Matrix.mul_apply, Fin.sum_univ_two]

lemma pauliSign_sq (c q : Fin 4) : pauliSign c q ^ 2 = 1 := by
  fin_cases c <;> fin_cases q <;> simp [pauliSign]

lemma pauliSign_mul_self (c q : Fin 4) : pauliSign c q * pauliSign c q = 1 := by
  simpa [sq] using pauliSign_sq c q

lemma pauliSign_zero_right (c : Fin 4) : pauliSign c 0 = 1 := by
  fin_cases c <;> simp [pauliSign]

lemma pauliSign_three (c : Fin 4) : pauliSign c 3 = pauliSign c 1 * pauliSign c 2 := by
  fin_cases c <;> simp [pauliSign]

lemma pauliYSign1_sq (q : Fin 4) : pauliYSign1 q ^ 2 = 1 := by
  fin_cases q <;> simp [pauliYSign1]

lemma pauli_map_star (a : Fin 4) :
    (pauli a).map star = (pauliYSign1 a : ℂ) • pauli a := by
  fin_cases a <;> ext i j <;> fin_cases i <;> fin_cases j <;> simp [pauli, pauliYSign1]

lemma pauli_transpose (a : Fin 4) :
    (pauli a)ᵀ = (pauliYSign1 a : ℂ) • pauli a := by
  fin_cases a <;> ext i j <;> fin_cases i <;> fin_cases j <;> simp [pauli, pauliYSign1]

lemma pauli_completeness (i j k l : Qubit) :
    ∑ a : Fin 4, pauli a i j * pauli a k l = if i = l ∧ j = k then (2 : ℂ) else 0 := by
  fin_cases i <;> fin_cases j <;> fin_cases k <;> fin_cases l <;>
    simp [Fin.sum_univ_four, pauli] <;> ring

lemma pauliString_herm {n : ℕ} (P : Fin n → Fin 4) : (pauliString P).IsHermitian := by
  unfold pauliString
  rw [Matrix.IsHermitian, tensorMatrices_conjTranspose]
  congr 1; funext i; exact (pauli_herm (P i)).eq

lemma pauliString_sq {n : ℕ} (P : Fin n → Fin 4) : pauliString P * pauliString P = 1 := by
  unfold pauliString
  rw [tensorMatrices_mul, ← tensorMatrices_one]
  congr 1; funext i; exact pauli_sq (P i)

lemma pauliString_map_star {n : ℕ} (P : Fin n → Fin 4) :
    (pauliString P).map star = (pauliYSign P : ℂ) • pauliString P := by
  ext x y
  simp only [Matrix.map_apply, pauliString, tensorMatrices, Matrix.of_apply, Matrix.smul_apply,
    smul_eq_mul, pauliYSign, star_prod, Complex.ofReal_prod]
  rw [← Finset.prod_mul_distrib]
  refine Finset.prod_congr rfl fun i _ => ?_
  have h := congrFun (congrFun (pauli_map_star (P i)) (x i)) (y i)
  simpa using h

lemma pauliString_completeness {n : ℕ} (x y z w : Qubits n) :
    ∑ P : Fin n → Fin 4, pauliString P x y * pauliString P z w =
      if x = w ∧ y = z then (2 : ℂ) ^ n else 0 := by
  simp only [pauliString, tensorMatrices, Matrix.of_apply]
  have h1 : ∀ P : Fin n → Fin 4,
      (∏ i, pauli (P i) (x i) (y i)) * (∏ i, pauli (P i) (z i) (w i)) =
      ∏ i, pauli (P i) (x i) (y i) * pauli (P i) (z i) (w i) := fun P =>
    (Finset.prod_mul_distrib).symm
  simp_rw [h1]
  rw [(Fintype.prod_sum (fun i (a : Fin 4) => pauli a (x i) (y i) * pauli a (z i) (w i))).symm]
  simp_rw [pauli_completeness]
  by_cases h : x = w ∧ y = z
  · rcases h with ⟨rfl, rfl⟩
    simp
  · rw [if_neg h]
    have hex : ∃ i : Fin n, ¬(x i = w i ∧ y i = z i) := by
      by_contra hall
      apply h
      constructor
      · funext i
        by_contra hne
        exact hall ⟨i, fun h1 => hne h1.1⟩
      · funext i
        by_contra hne
        exact hall ⟨i, fun h1 => hne h1.2⟩
    rcases hex with ⟨i, hi⟩
    exact Finset.prod_eq_zero (Finset.mem_univ i) (if_neg hi)

lemma sum_swap_2x2 {α β γ δ : Type} [Fintype α] [Fintype β] [Fintype γ] [Fintype δ]
    (f : α → β → γ → δ → ℂ) :
    (∑ a, ∑ b, ∑ c, ∑ d, f a b c d) = ∑ c, ∑ d, ∑ a, ∑ b, f a b c d := by
  let g : (α × β) → (γ × δ) → ℂ := fun p q => f p.1 p.2 q.1 q.2
  have hL : (∑ a, ∑ b, ∑ c, ∑ d, f a b c d) = ∑ p : α × β, ∑ q : γ × δ, g p q := by
    simp only [Fintype.sum_prod_type, g]
  have hR : (∑ c, ∑ d, ∑ a, ∑ b, f a b c d) = ∑ q : γ × δ, ∑ p : α × β, g p q := by
    simp only [Fintype.sum_prod_type, g]
  exact hL.trans ((Finset.sum_comm).trans hR.symm)

/-- Exact Pauli basis expansion of any matrix on `Qubits n × Qubits n`. -/
lemma pauli_expansion_bipartite {n : ℕ} (M : Square (Qubits n × Qubits n)) :
    M = ((1 / (4 : ℂ) ^ n)) • ∑ P : Fin n → Fin 4, ∑ Q : Fin n → Fin 4,
      ((pauliString P ⊗ₖ pauliString Q) * M).trace • (pauliString P ⊗ₖ pauliString Q) := by
  ext ⟨a, b⟩ ⟨a', b'⟩
  simp only [Matrix.smul_apply, Matrix.sum_apply, smul_eq_mul, Matrix.kroneckerMap_apply,
    Matrix.trace, Matrix.diag, Matrix.mul_apply, Fintype.sum_prod_type]
  have hsum :
      (∑ P : Fin n → Fin 4, ∑ Q : Fin n → Fin 4,
        (∑ x1 : Qubits n, ∑ x2 : Qubits n, ∑ y1 : Qubits n, ∑ y2 : Qubits n,
          (pauliString P x1 y1 * pauliString Q x2 y2) * M (y1, y2) (x1, x2)) *
          (pauliString P a a' * pauliString Q b b')) =
      ∑ x1 : Qubits n, ∑ x2 : Qubits n, ∑ y1 : Qubits n, ∑ y2 : Qubits n,
        M (y1, y2) (x1, x2) *
          (∑ P : Fin n → Fin 4, pauliString P x1 y1 * pauliString P a a') *
          (∑ Q : Fin n → Fin 4, pauliString Q x2 y2 * pauliString Q b b') := by
    let F : (Fin n → Fin 4) × (Fin n → Fin 4) →
        ((Qubits n × Qubits n) × (Qubits n × Qubits n)) → ℂ :=
      fun pq xy =>
        M (xy.2.1, xy.2.2) (xy.1.1, xy.1.2) *
          (pauliString pq.1 xy.1.1 xy.2.1 * pauliString pq.1 a a') *
          (pauliString pq.2 xy.1.2 xy.2.2 * pauliString pq.2 b b')
    have hL :
        (∑ P : Fin n → Fin 4, ∑ Q : Fin n → Fin 4,
          (∑ x1 : Qubits n, ∑ x2 : Qubits n, ∑ y1 : Qubits n, ∑ y2 : Qubits n,
            (pauliString P x1 y1 * pauliString Q x2 y2) * M (y1, y2) (x1, x2)) *
            (pauliString P a a' * pauliString Q b b')) =
        ∑ pq : (Fin n → Fin 4) × (Fin n → Fin 4),
          ∑ xy : (Qubits n × Qubits n) × (Qubits n × Qubits n), F pq xy := by
      rw [Fintype.sum_prod_type]
      refine Finset.sum_congr rfl fun P _ => Finset.sum_congr rfl fun Q _ => ?_
      rw [Fintype.sum_prod_type]
      simp_rw [Fintype.sum_prod_type, Finset.sum_mul]
      refine Finset.sum_congr rfl fun x1 _ => Finset.sum_congr rfl fun x2 _ =>
        Finset.sum_congr rfl fun y1 _ => Finset.sum_congr rfl fun y2 _ => by dsimp [F]; ring
    have hR :
        (∑ x1 : Qubits n, ∑ x2 : Qubits n, ∑ y1 : Qubits n, ∑ y2 : Qubits n,
          M (y1, y2) (x1, x2) *
            (∑ P : Fin n → Fin 4, pauliString P x1 y1 * pauliString P a a') *
            (∑ Q : Fin n → Fin 4, pauliString Q x2 y2 * pauliString Q b b')) =
        ∑ xy : (Qubits n × Qubits n) × (Qubits n × Qubits n),
          ∑ pq : (Fin n → Fin 4) × (Fin n → Fin 4), F pq xy := by
      simp only [Fintype.sum_prod_type]
      refine Finset.sum_congr rfl fun x1 _ => Finset.sum_congr rfl fun x2 _ =>
        Finset.sum_congr rfl fun y1 _ => Finset.sum_congr rfl fun y2 _ => ?_
      simp_rw [Finset.mul_sum, Finset.sum_mul]
      rw [Finset.sum_comm]
    rw [hL, hR, Finset.sum_comm]
  rw [hsum]
  simp_rw [pauliString_completeness]
  have hcollapse :
      (∑ x1 : Qubits n, ∑ x2 : Qubits n, ∑ y1 : Qubits n, ∑ y2 : Qubits n,
        M (y1, y2) (x1, x2) * (if x1 = a' ∧ y1 = a then (2 : ℂ) ^ n else 0) *
          (if x2 = b' ∧ y2 = b then (2 : ℂ) ^ n else 0)) =
      M (a, b) (a', b') * ((4 : ℂ) ^ n) := by
    have h4 : (2 : ℂ) ^ n * (2 : ℂ) ^ n = (4 : ℂ) ^ n := by
      rw [← mul_pow]; norm_num
    rw [Finset.sum_eq_single a']
    · rw [Finset.sum_eq_single b']
      · rw [Finset.sum_eq_single a]
        · rw [Finset.sum_eq_single b]
          · simp [mul_assoc, h4]
          · intro y2 _ hy2; simp [hy2]
          · intro h; exact (h (Finset.mem_univ _)).elim
        · intro y1 _ hy1
          exact Finset.sum_eq_zero fun y2 _ => by simp [hy1]
        · intro h; exact (h (Finset.mem_univ _)).elim
      · intro x2 _ hx2
        exact Finset.sum_eq_zero fun y1 _ => Finset.sum_eq_zero fun y2 _ => by simp [hx2]
      · intro h; exact (h (Finset.mem_univ _)).elim
    · intro x1 _ hx1
      exact Finset.sum_eq_zero fun x2 _ => Finset.sum_eq_zero fun y1 _ =>
        Finset.sum_eq_zero fun y2 _ => by simp [hx1]
    · intro h; exact (h (Finset.mem_univ _)).elim
  rw [hcollapse]
  have hne : (4 : ℂ) ^ n ≠ 0 := pow_ne_zero n (by norm_num)
  field_simp [hne]

/-! ### Section 2: Ideal Bell State, `unitaryOutput`, `choiFidelity`, and Pauli Fidelity Bound -/

lemma inputState_idealSources (n : ℕ) :
    (inputState (idealSources n) : Square (Qubits n × Qubits n)) = bellState (Qubits n) := by
  refine Matrix.ext fun (p : Qubits n × Qubits n) (p' : Qubits n × Qubits n) => ?_
  rcases p with ⟨a, q⟩; rcases p' with ⟨a', q'⟩
  change (∏ i : Fin n, qubitPair.matrix (a i, q i) (a' i, q' i)) =
    bellState (Qubits n) (a, q) (a', q')
  unfold qubitPair bellState bellVector
  simp only [Matrix.vecMulVec_apply, Function.comp_apply]
  have hcard1 : (Fintype.card Qubit : ℝ) = 2 := by simp [Qubit]
  have hcardn : (Fintype.card (Qubits n) : ℝ) = (2 : ℝ) ^ n := by simp [Qubits, Qubit]
  rw [hcard1, hcardn]
  have hsqrt : (Real.sqrt ((2 : ℝ) ^ n))⁻¹ = ((Real.sqrt 2)⁻¹) ^ n := by
    rw [inv_pow]; congr 1
    clear a q a' q' hcardn
    induction n with
    | zero => simp
    | succ m ih => rw [pow_succ, Real.sqrt_mul (by positivity), ih, pow_succ]
  by_cases h1 : a = q <;> by_cases h2 : a' = q'
  · subst h1 h2
    simp only [ite_true, hsqrt, Complex.ofReal_pow, Complex.ofReal_inv]
    have hstar : star ((Real.sqrt 2 : ℂ)⁻¹) = (Real.sqrt 2 : ℂ)⁻¹ := by simp
    simp only [Finset.prod_const, Finset.card_univ, Fintype.card_fin, star_pow, hstar, ← mul_pow]
  · have ⟨i, hi⟩ : ∃ i, a' i ≠ q' i := by
      by_contra hall; exact h2 (funext fun i => Classical.byContradiction fun hn => hall ⟨i, hn⟩)
    simp only [h1, h2, ite_false, star_zero, mul_zero]
    exact Finset.prod_eq_zero (Finset.mem_univ i) (by simp only [hi, ite_false, star_zero, mul_zero])
  · have ⟨i, hi⟩ : ∃ i, a i ≠ q i := by
      by_contra hall; exact h1 (funext fun i => Classical.byContradiction fun hn => hall ⟨i, hn⟩)
    simp only [h1, ite_false, zero_mul]
    exact Finset.prod_eq_zero (Finset.mem_univ i) (by simp only [hi, ite_false, zero_mul])
  · have ⟨i, hi⟩ : ∃ i, a i ≠ q i := by
      by_contra hall; exact h1 (funext fun i => Classical.byContradiction fun hn => hall ⟨i, hn⟩)
    simp only [h1, ite_false, zero_mul]
    exact Finset.prod_eq_zero (Finset.mem_univ i) (by simp only [hi, ite_false, zero_mul])

lemma unitaryOutput_eq_vecMulVec {n : ℕ} (u : Square (Qubits n)) :
    unitaryOutput u = Matrix.vecMulVec (choiVector u) (star ∘ choiVector u) := by
  ext ⟨a, b⟩ ⟨a', b'⟩
  unfold unitaryOutput
  change applyRight (fun _ : Unit => u) (inputState (idealSources n) : Square (Qubits n × Qubits n)) (a, b) (a', b') = _
  rw [inputState_idealSources]
  erw [applyRight_entry]
  have hbell : ∀ p p' : Qubits n × Qubits n,
      bellState (Qubits n) p p' = bellVector (Qubits n) p * star (bellVector (Qubits n) p') :=
    fun _ _ => rfl
  change (∑ _ : Unit, ∑ b1 : Qubits n, ∑ b2 : Qubits n,
    u b b1 * bellState (Qubits n) (a, b1) (a', b2) * star (u b' b2)) =
    choiVector u (a, b) * star (choiVector u (a', b'))
  rw [Finset.univ_unique, Finset.sum_singleton]
  simp_rw [hbell]
  rw [Finset.sum_eq_single a]
  · rw [Finset.sum_eq_single a']
    · simp only [bellVector, choiVector, ite_true, star_mul']
      ring
    · intro b2 _ hb2; simp [bellVector, Ne.symm hb2]
    · intro h; exact (h (Finset.mem_univ _)).elim
  · intro b1 _ hb1
    exact Finset.sum_eq_zero fun b2 _ => by simp [bellVector, Ne.symm hb1]
  · intro h; exact (h (Finset.mem_univ _)).elim

lemma unitaryOutput_posSemidef {n : ℕ} (u : Square (Qubits n)) :
    (unitaryOutput u).PosSemidef := by
  rw [unitaryOutput_eq_vecMulVec]
  exact Matrix.posSemidef_vecMulVec_self_star _

lemma choiVector_norm_sq {n : ℕ} {u : Square (Qubits n)} (hu : IsUnitary u) :
    ∑ p : Qubits n × Qubits n, star (choiVector u p) * choiVector u p = 1 := by
  rw [Fintype.sum_prod_type]
  have hst : star (Complex.ofReal (Real.sqrt (Fintype.card (Qubits n) : ℝ))⁻¹) =
      ((Real.sqrt (Fintype.card (Qubits n) : ℝ) : ℂ)⁻¹) := by simp
  have hof : Complex.ofReal (Real.sqrt (Fintype.card (Qubits n) : ℝ))⁻¹ =
      ((Real.sqrt (Fintype.card (Qubits n) : ℝ) : ℂ)⁻¹) := by simp
  have h1 : ∀ a : Qubits n,
      (∑ b : Qubits n, star (choiVector u (a, b)) * choiVector u (a, b)) =
      ((Fintype.card (Qubits n) : ℝ) : ℂ)⁻¹ := by
    intro a
    have hfactor : ∀ b : Qubits n,
        star (choiVector u (a, b)) * choiVector u (a, b) =
        ((Real.sqrt (Fintype.card (Qubits n) : ℝ) : ℂ)⁻¹ *
          (Real.sqrt (Fintype.card (Qubits n) : ℝ) : ℂ)⁻¹) * (star (u b a) * u b a) := by
      intro b
      change star (u b a * Complex.ofReal (Real.sqrt (Fintype.card (Qubits n) : ℝ))⁻¹) *
        (u b a * Complex.ofReal (Real.sqrt (Fintype.card (Qubits n) : ℝ))⁻¹) = _
      rw [star_mul', hst, hof]
      ring
    simp_rw [hfactor, ← Finset.mul_sum]
    have hu_aa : ∑ b : Qubits n, star (u b a) * u b a = 1 := by
      have h := congrFun (congrFun hu a) a
      rw [Matrix.mul_apply, Matrix.one_apply_eq] at h
      simpa [Matrix.conjTranspose_apply] using h
    rw [hu_aa, mul_one]
    have hsq : ((Real.sqrt (Fintype.card (Qubits n) : ℝ))⁻¹ *
        (Real.sqrt (Fintype.card (Qubits n) : ℝ))⁻¹ : ℝ) = (Fintype.card (Qubits n) : ℝ)⁻¹ := by
      rw [← mul_inv_rev, Real.mul_self_sqrt (Nat.cast_nonneg _)]
    have hsqC : ((Real.sqrt (Fintype.card (Qubits n) : ℝ) : ℂ)⁻¹ *
        (Real.sqrt (Fintype.card (Qubits n) : ℝ) : ℂ)⁻¹) = ((Fintype.card (Qubits n) : ℝ) : ℂ)⁻¹ := by
      have := congrArg Complex.ofReal hsq
      simpa using this
    exact hsqC
  simp_rw [h1, Finset.sum_const, Finset.card_univ, nsmul_eq_mul, Complex.ofReal_natCast]
  have hpos : (Fintype.card (Qubits n) : ℂ) ≠ 0 :=
    Nat.cast_ne_zero.mpr (ne_of_gt Fintype.card_pos)
  field_simp [hpos]

lemma unitaryOutput_sq {n : ℕ} {u : Square (Qubits n)} (hu : IsUnitary u) :
    unitaryOutput u * unitaryOutput u = unitaryOutput u := by
  rw [unitaryOutput_eq_vecMulVec]
  ext p q
  simp only [Matrix.mul_apply, Matrix.vecMulVec_apply, Function.comp_apply]
  calc
    ∑ r, choiVector u p * star (choiVector u r) * (choiVector u r * star (choiVector u q))
        = choiVector u p * (∑ r, star (choiVector u r) * choiVector u r) * star (choiVector u q) := by
          rw [Finset.mul_sum, Finset.sum_mul]
          refine Finset.sum_congr rfl fun r _ => by ring
    _ = choiVector u p * star (choiVector u q) := by rw [choiVector_norm_sq hu, mul_one]

lemma unitaryOutput_trace {n : ℕ} {u : Square (Qubits n)} (hu : IsUnitary u) :
    (unitaryOutput u).trace = 1 := by
  rw [unitaryOutput_eq_vecMulVec, Matrix.trace_vecMulVec, dotProduct]
  have h := choiVector_norm_sq hu
  simpa [mul_comm] using h

lemma unitaryOutput_one_sub_posSemidef {n : ℕ} {u : Square (Qubits n)} (hu : IsUnitary u) :
    (1 - unitaryOutput u).PosSemidef := by
  have heq : 1 - unitaryOutput u = (1 - unitaryOutput u)ᴴ * (1 - unitaryOutput u) := by
    rw [Matrix.conjTranspose_sub, Matrix.conjTranspose_one, (unitaryOutput_posSemidef u).isHermitian.eq,
      Matrix.sub_mul, Matrix.mul_sub, Matrix.mul_sub, Matrix.one_mul, Matrix.mul_one,
      Matrix.one_mul, unitaryOutput_sq hu]
    abel
  rw [heq]
  exact Matrix.posSemidef_conjTranspose_mul_self _

lemma unitaryOutput_map_star {n : ℕ} (u : Square (Qubits n)) :
    (unitaryOutput u).map star = unitaryOutput (u.map star) := by
  rw [unitaryOutput_eq_vecMulVec, unitaryOutput_eq_vecMulVec]
  ext p q
  simp [Matrix.vecMulVec_apply, choiVector, star_mul']

lemma isUnitary_map_star {ι : Type} [Fintype ι] [DecidableEq ι] {u : Square ι} (hu : IsUnitary u) :
    IsUnitary (u.map star) := by
  unfold IsUnitary at *
  ext i j
  have h := congrArg star (congrFun (congrFun hu i) j)
  simpa [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.one_apply, apply_ite star] using h

lemma choiFidelity_eq_sqrt_trace {n : ℕ} (state : Square (Qubits n × Qubits n))
    (u : Square (Qubits n)) :
    choiFidelity state u = Real.sqrt ((unitaryOutput u * state).trace.re) := by
  unfold choiFidelity
  apply congrArg Real.sqrt
  apply congrArg Complex.re
  rw [unitaryOutput_eq_vecMulVec]
  simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, Matrix.vecMulVec_apply,
    Function.comp_apply, Matrix.mulVec, dotProduct]
  simp_rw [Finset.mul_sum]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun j _ => Finset.sum_congr rfl fun i _ => by ring

lemma choiFidelity_ge_of_pauli_error {n : ℕ} {w : Square (Qubits n)} (hw : IsUnitary w)
    {state : Square (Qubits n × Qubits n)} {δ : ℝ} (hδ : 0 ≤ δ)
    (hpauli : ∀ P Q : Fin n → Fin 4,
      |((pauliString P ⊗ₖ pauliString Q) * (state - unitaryOutput w)).trace.re| ≤ δ) :
    1 - (4 : ℝ) ^ n * δ ≤ choiFidelity state w := by
  set JW := unitaryOutput w
  have hdiff : |(JW * (state - JW)).trace.re| ≤ (4 : ℝ) ^ n * δ := by
    have htr_eq : (JW * (state - JW)).trace.re =
        (1 / (4 : ℝ) ^ n) *
          ∑ P : Fin n → Fin 4, ∑ Q : Fin n → Fin 4,
            ((pauliString P ⊗ₖ pauliString Q) * JW).trace.re *
              ((pauliString P ⊗ₖ pauliString Q) * (state - JW)).trace.re := by
      have hJW_exp := pauli_expansion_bipartite JW
      have hmul : (JW * (state - JW)).trace =
          (1 / (4 : ℂ) ^ n) *
            ∑ P : Fin n → Fin 4, ∑ Q : Fin n → Fin 4,
              ((pauliString P ⊗ₖ pauliString Q) * JW).trace *
                ((pauliString P ⊗ₖ pauliString Q) * (state - JW)).trace := by
        conv_lhs => arg 1; arg 1; rw [hJW_exp]
        rw [Matrix.smul_mul, Matrix.trace_smul, smul_eq_mul, Finset.sum_mul, Matrix.trace_sum]
        congr 1
        refine Finset.sum_congr rfl fun P _ => ?_
        rw [Finset.sum_mul, Matrix.trace_sum]
        refine Finset.sum_congr rfl fun Q _ => ?_
        rw [Matrix.smul_mul, Matrix.trace_smul, smul_eq_mul]
      rw [hmul]
      have hreal_c : (1 / (4 : ℂ) ^ n) = ((1 / (4 : ℝ) ^ n : ℝ) : ℂ) := by push_cast; rfl
      rw [hreal_c, Complex.mul_re, Complex.ofReal_re, Complex.ofReal_im, zero_mul, sub_zero]
      congr 1
      rw [Complex.re_sum]
      refine Finset.sum_congr rfl fun P _ => ?_
      rw [Complex.re_sum]
      refine Finset.sum_congr rfl fun Q _ => ?_
      rw [Complex.mul_re]
      have hPQ_h : (pauliString P ⊗ₖ pauliString Q).IsHermitian := by
        rw [Matrix.IsHermitian, Matrix.conjTranspose_kronecker,
          (pauliString_herm P).eq, (pauliString_herm Q).eq]
      have him : ((pauliString P ⊗ₖ pauliString Q) * JW).trace.im = 0 :=
        isHermitian_trace_mul_im hPQ_h (unitaryOutput_posSemidef w).isHermitian
      rw [him, zero_mul, sub_zero]
    rw [htr_eq, abs_mul, abs_of_nonneg (by positivity)]
    have hterm : ∀ P Q : Fin n → Fin 4,
        |((pauliString P ⊗ₖ pauliString Q) * JW).trace.re *
          ((pauliString P ⊗ₖ pauliString Q) * (state - JW)).trace.re| ≤ δ := by
      intro P Q
      rw [abs_mul]
      have hc : |((pauliString P ⊗ₖ pauliString Q) * JW).trace.re| ≤ 1 := by
        have hPQ_h : (pauliString P ⊗ₖ pauliString Q).IsHermitian := by
          rw [Matrix.IsHermitian, Matrix.conjTranspose_kronecker,
            (pauliString_herm P).eq, (pauliString_herm Q).eq]
        have hPQ_sq : (pauliString P ⊗ₖ pauliString Q) * (pauliString P ⊗ₖ pauliString Q) = 1 := by
          rw [← Matrix.mul_kronecker_mul, pauliString_sq, pauliString_sq, Matrix.one_kronecker_one]
        have h1m : (1 - pauliString P ⊗ₖ pauliString Q).PosSemidef := by
          have heq : 1 - pauliString P ⊗ₖ pauliString Q =
              (2 : ℂ) • (((1 / 2 : ℂ) • (1 - pauliString P ⊗ₖ pauliString Q))ᴴ *
                ((1 / 2 : ℂ) • (1 - pauliString P ⊗ₖ pauliString Q))) := by
            simp only [Matrix.conjTranspose_smul, Matrix.conjTranspose_sub, Matrix.conjTranspose_one,
              hPQ_h.eq, Matrix.smul_mul, Matrix.mul_smul, smul_smul, Matrix.sub_mul,
              Matrix.mul_sub, Matrix.one_mul, Matrix.mul_one, hPQ_sq]
            have hst : star (1 / 2 : ℂ) = (1 / 2 : ℂ) := by simp
            rw [hst]
            ext i j; simp; ring
          rw [heq]
          exact (Matrix.posSemidef_conjTranspose_mul_self _).smul (complex_ofReal_nonneg (by norm_num))
        have h1p : (1 + pauliString P ⊗ₖ pauliString Q).PosSemidef := by
          have heq : 1 + pauliString P ⊗ₖ pauliString Q =
              (2 : ℂ) • (((1 / 2 : ℂ) • (1 + pauliString P ⊗ₖ pauliString Q))ᴴ *
                ((1 / 2 : ℂ) • (1 + pauliString P ⊗ₖ pauliString Q))) := by
            simp only [Matrix.conjTranspose_smul, Matrix.conjTranspose_add, Matrix.conjTranspose_one,
              hPQ_h.eq, Matrix.smul_mul, Matrix.mul_smul, smul_smul, Matrix.add_mul,
              Matrix.mul_add, Matrix.one_mul, Matrix.mul_one, hPQ_sq]
            have hst : star (1 / 2 : ℂ) = (1 / 2 : ℂ) := by simp
            rw [hst]
            ext i j; simp; ring
          rw [heq]
          exact (Matrix.posSemidef_conjTranspose_mul_self _).smul (complex_ofReal_nonneg (by norm_num))
        have hJW_pos := unitaryOutput_posSemidef w
        have hJW_tr : JW.trace.re = 1 := by rw [unitaryOutput_trace hw]; simp
        have hle1 : ((pauliString P ⊗ₖ pauliString Q) * JW).trace.re ≤ 1 := by
          have h1 := trace_mul_le_of_posSemidef hJW_pos h1m
          rw [Matrix.one_mul, hJW_tr] at h1
          exact h1
        have hge1 : -1 ≤ ((pauliString P ⊗ₖ pauliString Q) * JW).trace.re := by
          have hnn := (posSemidef_trace_mul_nonneg h1p hJW_pos).1
          rw [Matrix.add_mul, Matrix.one_mul, Matrix.trace_add, Complex.add_re, hJW_tr] at hnn
          linarith
        exact abs_le.mpr ⟨hge1, hle1⟩
      calc
        |((pauliString P ⊗ₖ pauliString Q) * JW).trace.re| *
            |((pauliString P ⊗ₖ pauliString Q) * (state - JW)).trace.re|
            ≤ 1 * δ := mul_le_mul hc (hpauli P Q) (abs_nonneg _) zero_le_one
        _ = δ := one_mul δ
    have hsum_le :
        |∑ P : Fin n → Fin 4, ∑ Q : Fin n → Fin 4,
          ((pauliString P ⊗ₖ pauliString Q) * JW).trace.re *
            ((pauliString P ⊗ₖ pauliString Q) * (state - JW)).trace.re| ≤
        (4 : ℝ) ^ n * (4 : ℝ) ^ n * δ := by
      calc
        |∑ P : Fin n → Fin 4, ∑ Q : Fin n → Fin 4,
            ((pauliString P ⊗ₖ pauliString Q) * JW).trace.re *
              ((pauliString P ⊗ₖ pauliString Q) * (state - JW)).trace.re|
            ≤ ∑ P : Fin n → Fin 4, ∑ Q : Fin n → Fin 4,
                |((pauliString P ⊗ₖ pauliString Q) * JW).trace.re *
                  ((pauliString P ⊗ₖ pauliString Q) * (state - JW)).trace.re| := by
              refine le_trans (Finset.abs_sum_le_sum_abs _ _) ?_
              exact Finset.sum_le_sum fun P _ => Finset.abs_sum_le_sum_abs _ _
        _ ≤ ∑ P : Fin n → Fin 4, ∑ Q : Fin n → Fin 4, δ :=
              Finset.sum_le_sum fun P _ => Finset.sum_le_sum fun Q _ => hterm P Q
        _ = (4 : ℝ) ^ n * (4 : ℝ) ^ n * δ := by
              simp [Finset.sum_const, nsmul_eq_mul, mul_assoc]
    have h4pos : (0 : ℝ) < (4 : ℝ) ^ n := by positivity
    calc
      1 / (4 : ℝ) ^ n *
          |∑ P : Fin n → Fin 4, ∑ Q : Fin n → Fin 4,
            ((pauliString P ⊗ₖ pauliString Q) * JW).trace.re *
              ((pauliString P ⊗ₖ pauliString Q) * (state - JW)).trace.re|
          ≤ 1 / (4 : ℝ) ^ n * ((4 : ℝ) ^ n * (4 : ℝ) ^ n * δ) :=
            mul_le_mul_of_nonneg_left hsum_le (by positivity)
      _ = (4 : ℝ) ^ n * δ := by field_simp [ne_of_gt h4pos]
  have htr_ge : 1 - (4 : ℝ) ^ n * δ ≤ (JW * state).trace.re := by
    have hJW2 : (JW * JW).trace.re = 1 := by
      rw [unitaryOutput_sq hw, unitaryOutput_trace hw]; simp
    have hsub : (JW * (state - JW)).trace.re = (JW * state).trace.re - 1 := by
      rw [Matrix.mul_sub, Matrix.trace_sub, Complex.sub_re, hJW2]
    rw [hsub] at hdiff
    linarith [(abs_le.mp hdiff).1]
  rw [choiFidelity_eq_sqrt_trace]
  by_cases hneg : 1 - (4 : ℝ) ^ n * δ ≤ 0
  · exact le_trans hneg (Real.sqrt_nonneg _)
  · push Not at hneg
    have hle1 : 1 - (4 : ℝ) ^ n * δ ≤ 1 := by
      have : 0 ≤ (4 : ℝ) ^ n * δ := mul_nonneg (by positivity) hδ
      linarith
    have hsq : (1 - (4 : ℝ) ^ n * δ) ^ 2 ≤ (JW * state).trace.re := by nlinarith
    calc
      1 - (4 : ℝ) ^ n * δ = Real.sqrt ((1 - (4 : ℝ) ^ n * δ) ^ 2) :=
        (Real.sqrt_sq (le_of_lt hneg)).symm
      _ ≤ Real.sqrt ((JW * state).trace.re) := Real.sqrt_le_sqrt hsq

/-! ### Section 3: Ideal Test Protocol `(idealSize n, idealMeasurements n)` -/

def signBit (b : Fin 2) : ℝ := if b = 0 then 1 else -1

lemma signBit_sq (b : Fin 2) : signBit b ^ 2 = 1 := by
  fin_cases b <;> norm_num [signBit]

lemma signBit_abs (b : Fin 2) : |signBit b| ≤ 1 := by
  fin_cases b <;> norm_num [signBit]

def projPOVM (H : Square Qubit) (hH : H.IsHermitian) (hsq : H * H = 1) : POVM Qubit (Fin 2) where
  effect
    | ⟨0, _⟩ => (1 / 2 : ℂ) • (1 + H)
    | ⟨1, _⟩ => (1 / 2 : ℂ) • (1 - H)
  positive a := by
    fin_cases a
    · have h1 : (1 / 2 : ℂ) • (1 + H) =
          ((1 / 2 : ℂ) • (1 + H))ᴴ * ((1 / 2 : ℂ) • (1 + H)) := by
        simp only [Matrix.conjTranspose_smul, Matrix.conjTranspose_add, Matrix.conjTranspose_one,
          hH.eq, Matrix.smul_mul, Matrix.mul_smul, smul_smul, Matrix.add_mul, Matrix.mul_add,
          Matrix.one_mul, Matrix.mul_one, hsq]
        have hst : star (1 / 2 : ℂ) = (1 / 2 : ℂ) := by simp
        rw [hst]; ext i j; simp; ring
      rw [h1]; exact Matrix.posSemidef_conjTranspose_mul_self _
    · have h1 : (1 / 2 : ℂ) • (1 - H) =
          ((1 / 2 : ℂ) • (1 - H))ᴴ * ((1 / 2 : ℂ) • (1 - H)) := by
        simp only [Matrix.conjTranspose_smul, Matrix.conjTranspose_sub, Matrix.conjTranspose_one,
          hH.eq, Matrix.smul_mul, Matrix.mul_smul, smul_smul, Matrix.sub_mul, Matrix.mul_sub,
          Matrix.one_mul, Matrix.mul_one, hsq]
        have hst : star (1 / 2 : ℂ) = (1 / 2 : ℂ) := by simp
        rw [hst]; ext i j; simp; ring
      rw [h1]; exact Matrix.posSemidef_conjTranspose_mul_self _
  complete := by
    rw [Fin.sum_univ_two]
    ext i j; simp; ring

lemma povmObs_projPOVM (H : Square Qubit) (hH : H.IsHermitian) (hsq : H * H = 1) :
    povmObs (projPOVM H hH hsq) signBit = H := by
  unfold povmObs
  rw [Fin.sum_univ_two]
  ext i j
  simp [projPOVM, signBit]
  ring

def invSqrt2 : ℂ := ((Real.sqrt 2 : ℝ)⁻¹ : ℂ)

lemma invSqrt2_conj : star invSqrt2 = invSqrt2 := by
  simp [invSqrt2]

lemma invSqrt2_sq : invSqrt2 * invSqrt2 = (1 / 2 : ℂ) := by
  unfold invSqrt2
  have h : (Real.sqrt 2)⁻¹ * (Real.sqrt 2)⁻¹ = (1 / 2 : ℝ) := by
    rw [← mul_inv_rev, Real.mul_self_sqrt (by norm_num : (0 : ℝ) ≤ 2)]; norm_num
  have hC := congrArg Complex.ofReal h
  simpa using hC

lemma invSqrt2_pow_two : invSqrt2 ^ 2 = (1 / 2 : ℂ) := by
  rw [sq]; exact invSqrt2_sq

def idealRefObs : Fin 9 → Square Qubit
  | ⟨0, _⟩ => pauli 2
  | ⟨1, _⟩ => pauli 1
  | ⟨2, _⟩ => pauli 3
  | ⟨3, _⟩ => invSqrt2 • (pauli 1 + pauli 2)
  | ⟨4, _⟩ => invSqrt2 • (pauli 1 - pauli 2)
  | ⟨5, _⟩ => invSqrt2 • (pauli 1 + pauli 3)
  | ⟨6, _⟩ => invSqrt2 • (pauli 1 - pauli 3)
  | ⟨7, _⟩ => invSqrt2 • (pauli 2 + pauli 3)
  | ⟨8, _⟩ => invSqrt2 • (pauli 2 - pauli 3)

lemma idealRefObs_herm (s : Fin 9) : (idealRefObs s).IsHermitian := by
  fin_cases s <;>
    simp [idealRefObs, Matrix.IsHermitian, Matrix.conjTranspose_smul,
      Matrix.conjTranspose_add, Matrix.conjTranspose_sub, invSqrt2_conj, (pauli_herm _).eq]

lemma idealRefObs_sq (s : Fin 9) : idealRefObs s * idealRefObs s = 1 := by
  fin_cases s
  · exact pauli_sq 2
  · exact pauli_sq 1
  · exact pauli_sq 3
  all_goals
    simp only [idealRefObs, Matrix.smul_mul, Matrix.mul_smul, smul_smul, invSqrt2_sq]
    ext i j; fin_cases i <;> fin_cases j <;>
      (simp [pauli, Matrix.mul_apply, Fin.sum_univ_two]; try ring_nf; try simp [Complex.I_sq]; try norm_num)

def bsmVec (c : Fin 4) : Qubit × Qubit → ℂ :=
  fun qr => pauli c qr.2 qr.1 * invSqrt2

def bsmPOVM : POVM (Qubit × Qubit) (Fin 4) where
  effect c := Matrix.vecMulVec (bsmVec c) (star ∘ bsmVec c)
  positive c := Matrix.posSemidef_vecMulVec_self_star _
  complete := by
    ext ⟨q, r⟩ ⟨q', r'⟩
    simp only [Matrix.sum_apply, Fin.sum_univ_four, Matrix.vecMulVec_apply, Function.comp_apply,
      bsmVec, star_mul', invSqrt2_conj, Matrix.one_apply]
    fin_cases q <;> fin_cases r <;> fin_cases q' <;> fin_cases r' <;>
      (simp [pauli]; try ring_nf; try simp [invSqrt2_pow_two]; try norm_num)

def pauliOf3 : Fin 3 → Fin 4
  | ⟨0, _⟩ => 2
  | ⟨1, _⟩ => 1
  | ⟨2, _⟩ => 3

def pauli3Of4 : Fin 4 → Fin 3
  | ⟨0, _⟩ => 0
  | ⟨1, _⟩ => 1
  | ⟨2, _⟩ => 0
  | ⟨3, _⟩ => 2

def refSettingOf4 : Fin 4 → Fin 9
  | ⟨0, _⟩ => 0
  | ⟨1, _⟩ => 1
  | ⟨2, _⟩ => 0
  | ⟨3, _⟩ => 2

lemma idealRefObs_of4_ne_zero (q : Fin 4) (hq : q ≠ 0) :
    idealRefObs (refSettingOf4 q) = pauli q := by
  fin_cases q
  · contradiction
  · rfl
  · rfl
  · rfl

lemma pauliOf3_pauli3Of4 (q : Fin 4) (hq : q ≠ 0) :
    pauliOf3 (pauli3Of4 q) = q := by
  fin_cases q
  · contradiction
  · rfl
  · rfl
  · rfl

def pauliIdx3Equiv (n : ℕ) : (Fin n → Fin 3) ≃ Fin (3 ^ n) :=
  Fintype.equivFinOfCardEq (by simp)

def qubitsEquiv (n : ℕ) : Qubits n ≃ Fin (2 ^ n) :=
  Fintype.equivFinOfCardEq (by simp [Qubits, Qubit])

def idealSize (n : ℕ) : TestSize where
  referenceSettings := ⟨9, by norm_num⟩
  repeaterSettings := ⟨1, by norm_num⟩
  receiverSettings := ⟨3 ^ n + n, Nat.add_pos_left (pow_pos (by norm_num) n) n⟩
  referenceOutcomes := ⟨2, by norm_num⟩
  repeaterOutcomes := ⟨4, by norm_num⟩
  receiverOutcomes := ⟨2 ^ n, pow_pos (by norm_num) n⟩

def prodSetting {n : ℕ} (q : Fin n → Fin 3) : Fin (idealSize n).receiverSettings :=
  ⟨(pauliIdx3Equiv n q).val, Nat.lt_of_lt_of_le (pauliIdx3Equiv n q).isLt (Nat.le_add_right _ _)⟩

def bellSetting {n : ℕ} (k : Fin n) : Fin (idealSize n).receiverSettings :=
  ⟨3 ^ n + k.val, Nat.add_lt_add_left k.isLt _⟩

/-- Product Pauli POVM on `Qubits n` indexed by `b : Fin (2 ^ n)`. -/
def prodPauliPOVM {n : ℕ} (q : Fin n → Fin 3) : POVM (Qubits n) (Fin (2 ^ n)) where
  effect b := tensorMatrices (fun i =>
    (projPOVM (pauli (pauliOf3 (q i))) (pauli_herm _) (pauli_sq _)).effect
      ((qubitsEquiv n).symm b i))
  positive b := tensorMatrices_posSemidef fun i =>
    (projPOVM (pauli (pauliOf3 (q i))) (pauli_herm _) (pauli_sq _)).positive _
  complete := by
    rw [← tensorMatrices_one]
    ext x y
    simp only [Matrix.sum_apply, tensorMatrices, Matrix.of_apply]
    have hsum :
        (∑ c : Fin (2 ^ n), ∏ i : Fin n,
          (projPOVM (pauli (pauliOf3 (q i))) (pauli_herm _) (pauli_sq _)).effect
            ((qubitsEquiv n).symm c i) (x i) (y i)) =
        ∑ b : Qubits n, ∏ i : Fin n,
          (projPOVM (pauli (pauliOf3 (q i))) (pauli_herm _) (pauli_sq _)).effect
            (b i) (x i) (y i) :=
      Fintype.sum_equiv (qubitsEquiv n).symm _ _ (fun _ => rfl)
    rw [hsum, (Fintype.prod_sum (fun i (bi : Qubit) =>
      ((projPOVM (pauli (pauliOf3 (q i))) (pauli_herm _) (pauli_sq _)).effect bi) (x i) (y i))).symm]
    refine Finset.prod_congr rfl fun i _ => ?_
    have hc := congrFun (congrFun
      (projPOVM (pauli (pauliOf3 (q i))) (pauli_herm _) (pauli_sq _)).complete (x i)) (y i)
    simpa [Matrix.sum_apply] using hc

lemma povmObs_prodPauliPOVM {n : ℕ} (Q : Fin n → Fin 4) :
    povmObs (prodPauliPOVM (fun i => pauli3Of4 (Q i)))
      (fun b => ∏ i, if Q i = 0 then (1 : ℝ) else signBit ((qubitsEquiv n).symm b i)) =
    pauliString Q := by
  ext x y
  unfold povmObs pauliString prodPauliPOVM
  simp only [Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul, tensorMatrices, Matrix.of_apply]
  have hsum :
      (∑ c : Fin (2 ^ n),
        ((∏ i, if Q i = 0 then (1 : ℝ) else signBit ((qubitsEquiv n).symm c i) : ℝ) : ℂ) *
          ∏ i, (projPOVM (pauli (pauliOf3 (pauli3Of4 (Q i)))) (pauli_herm _) (pauli_sq _)).effect
            ((qubitsEquiv n).symm c i) (x i) (y i)) =
      ∑ b : Qubits n,
        ((∏ i, if Q i = 0 then (1 : ℝ) else signBit (b i) : ℝ) : ℂ) *
          ∏ i, (projPOVM (pauli (pauliOf3 (pauli3Of4 (Q i)))) (pauli_herm _) (pauli_sq _)).effect
            (b i) (x i) (y i) :=
    Fintype.sum_equiv (qubitsEquiv n).symm _ _ (fun _ => rfl)
  rw [hsum]
  have h1 : ∀ b : Qubits n,
      ((∏ i, if Q i = 0 then (1 : ℝ) else signBit (b i) : ℝ) : ℂ) *
        (∏ i, (projPOVM (pauli (pauliOf3 (pauli3Of4 (Q i)))) (pauli_herm _) (pauli_sq _)).effect
          (b i) (x i) (y i)) =
      ∏ i, ((if Q i = 0 then (1 : ℝ) else signBit (b i) : ℝ) : ℂ) *
        (projPOVM (pauli (pauliOf3 (pauli3Of4 (Q i)))) (pauli_herm _) (pauli_sq _)).effect
          (b i) (x i) (y i) := fun b => by
    rw [Complex.ofReal_prod, ← Finset.prod_mul_distrib]
  simp_rw [h1]
  rw [(Fintype.prod_sum (fun i (bi : Qubit) =>
    ((if Q i = 0 then (1 : ℝ) else signBit bi : ℝ) : ℂ) *
      (projPOVM (pauli (pauliOf3 (pauli3Of4 (Q i)))) (pauli_herm _) (pauli_sq _)).effect
        bi (x i) (y i))).symm]
  refine Finset.prod_congr rfl fun i _ => ?_
  by_cases hQ : Q i = 0
  · simp only [hQ, ite_true, Complex.ofReal_one, one_mul]
    have hc := congrFun (congrFun
      (projPOVM (pauli (pauliOf3 (pauli3Of4 0))) (pauli_herm _) (pauli_sq _)).complete (x i)) (y i)
    simpa [Matrix.sum_apply, pauli] using hc
  · simp only [hQ, ite_false]
    have ho : (∑ bi : Qubit, (signBit bi : ℂ) *
        (projPOVM (pauli (pauliOf3 (pauli3Of4 (Q i)))) (pauli_herm _) (pauli_sq _)).effect bi (x i) (y i)) =
        pauli (pauliOf3 (pauli3Of4 (Q i))) (x i) (y i) := by
      have h0 := congrFun (congrFun
        (povmObs_projPOVM (pauli (pauliOf3 (pauli3Of4 (Q i)))) (pauli_herm _) (pauli_sq _))
        (x i)) (y i)
      simpa [povmObs, Matrix.sum_apply] using h0
    rw [ho, pauliOf3_pauli3Of4 (Q i) hQ]

lemma povmObs_prodPauliPOVM_single {n : ℕ} (i : Fin n) (q : Fin 4) (hq : q ≠ 0) :
    povmObs (prodPauliPOVM (fun _ : Fin n => pauli3Of4 q))
      (fun b => signBit ((qubitsEquiv n).symm b i)) =
    tensorMatrices (fun j => if j = i then pauli q else 1) := by
  ext a b
  unfold povmObs prodPauliPOVM
  simp only [Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul, tensorMatrices, Matrix.of_apply]
  have hsum :
      (∑ c : Fin (2 ^ n), (signBit ((qubitsEquiv n).symm c i) : ℂ) *
        ∏ j, (projPOVM (pauli (pauliOf3 (pauli3Of4 q))) (pauli_herm _) (pauli_sq _)).effect
          ((qubitsEquiv n).symm c j) (a j) (b j)) =
      ∑ v : Qubits n, (signBit (v i) : ℂ) *
        ∏ j, (projPOVM (pauli (pauliOf3 (pauli3Of4 q))) (pauli_herm _) (pauli_sq _)).effect
          (v j) (a j) (b j) :=
    Fintype.sum_equiv (qubitsEquiv n).symm _ _ (fun _ => rfl)
  rw [hsum]
  have h1' : ∀ v : Qubits n,
      (signBit (v i) : ℂ) *
        (∏ j, (projPOVM (pauli (pauliOf3 (pauli3Of4 q))) (pauli_herm _) (pauli_sq _)).effect
          (v j) (a j) (b j)) =
      ∏ j, ((if j = i then signBit (v j) else (1 : ℝ) : ℝ) : ℂ) *
        (projPOVM (pauli (pauliOf3 (pauli3Of4 q))) (pauli_herm _) (pauli_sq _)).effect
          (v j) (a j) (b j) := fun v => by
    rw [Finset.prod_mul_distrib]
    congr 1
    rw [Finset.prod_eq_single i]
    · simp
    · intro j _ hj; simp [hj]
    · intro hm; exact (hm (Finset.mem_univ _)).elim
  simp_rw [h1']
  rw [(Fintype.prod_sum (fun j (vj : Qubit) =>
    ((if j = i then signBit vj else (1 : ℝ) : ℝ) : ℂ) *
      (projPOVM (pauli (pauliOf3 (pauli3Of4 q))) (pauli_herm _) (pauli_sq _)).effect
        vj (a j) (b j))).symm]
  refine Finset.prod_congr rfl fun j _ => ?_
  by_cases hj : j = i
  · subst hj
    simp only [ite_true]
    have ho : (∑ vj : Qubit, (signBit vj : ℂ) *
        (projPOVM (pauli (pauliOf3 (pauli3Of4 q))) (pauli_herm _) (pauli_sq _)).effect vj (a j) (b j)) =
        pauli (pauliOf3 (pauli3Of4 q)) (a j) (b j) := by
      have h0 := congrFun (congrFun
        (povmObs_projPOVM (pauli (pauliOf3 (pauli3Of4 q))) (pauli_herm _) (pauli_sq _))
        (a j)) (b j)
      simpa [povmObs, Matrix.sum_apply] using h0
    rw [ho, pauliOf3_pauli3Of4 q hq]
  · simp only [hj, ite_false, Complex.ofReal_one, one_mul]
    have hc := congrFun (congrFun
      (projPOVM (pauli (pauliOf3 (pauli3Of4 q))) (pauli_herm _) (pauli_sq _)).complete
      (a j)) (b j)
    simpa [Matrix.sum_apply] using hc

/-- Bell basis on sites `(0, k)` and computational `Z` basis on all `j ∉ {0, k}`. -/
def bellPairVec {n : ℕ} (k : Fin n) (hk : k.val ≠ 0) (b : Qubits n) : Qubits n → ℂ :=
  let z0 : Fin n := ⟨0, Nat.pos_of_ne_zero (fun h => by subst h; exact Fin.elim0 k)⟩
  fun x =>
    if (∀ j : Fin n, j ≠ z0 → j ≠ k → x j = b j) ∧ x k = x z0 + b z0 then
      (if b k = 1 ∧ x z0 = 1 then (-1 : ℂ) else 1) * invSqrt2
    else 0

lemma bellPair_weighted_sum {n : ℕ} (k : Fin n) (hk : k.val ≠ 0)
    (w : Fin 2 → Fin 2 → ℂ) (x y : Qubits n) :
    let z0 : Fin n := ⟨0, Nat.pos_of_ne_zero (fun h => by subst h; exact Fin.elim0 k)⟩
    (∑ b : Qubits n, w (b z0) (b k) *
      (bellPairVec k hk b x * star (bellPairVec k hk b y))) =
    if (∀ j : Fin n, j ≠ z0 → j ≠ k → x j = y j) ∧ x k + x z0 = y k + y z0 then
      (1 / 2 : ℂ) * (w (x k + x z0) 0 +
        (if x z0 = y z0 then (1 : ℂ) else -1) * w (x k + x z0) 1)
    else 0 := by
  intro z0
  have hzk : z0 ≠ k := fun h => hk (congrArg Fin.val h).symm
  have hfin2 : ∀ a c d : Fin 2, a = c + d ↔ d = a + c := by
    intro a c d; fin_cases a <;> fin_cases c <;> fin_cases d <;> decide
  by_cases hcond : (∀ j : Fin n, j ≠ z0 → j ≠ k → x j = y j) ∧ x k + x z0 = y k + y z0
  · rw [if_pos hcond]
    rcases hcond with ⟨hother, hpar⟩
    let b0 : Qubits n := fun j => if j = z0 then x k + x z0 else if j = k then 0 else x j
    let b1 : Qubits n := fun j => if j = z0 then x k + x z0 else if j = k then 1 else x j
    have hb01 : b0 ≠ b1 := fun h => by
      have := congrFun h k
      simp [b0, b1, hzk.symm] at this
    have hzero : ∀ b : Qubits n, b ≠ b0 → b ≠ b1 →
        w (b z0) (b k) * (bellPairVec k hk b x * star (bellPairVec k hk b y)) = 0 := by
      intro b hne0 hne1
      suffices hbell : bellPairVec k hk b x = 0 by simp [hbell]
      unfold bellPairVec
      simp only [ite_eq_right_iff]
      rintro ⟨hxo, hxk⟩
      exfalso
      have hbz0 : b z0 = x k + x z0 := (hfin2 (x k) (x z0) (b z0)).mp hxk
      have hbk : b k = 0 ∨ b k = 1 := by
        generalize hb : b k = bk
        fin_cases bk <;> simp
      rcases hbk with hbk0 | hbk1
      · apply hne0; funext j
        by_cases hj0 : j = z0
        · subst hj0; simp [b0, hbz0]
        · by_cases hjk : j = k
          · subst hjk; simp [b0, hj0, hbk0]
          · simp [b0, hj0, hjk, (hxo j hj0 hjk).symm]
      · apply hne1; funext j
        by_cases hj0 : j = z0
        · subst hj0; simp [b1, hbz0]
        · by_cases hjk : j = k
          · subst hjk; simp [b1, hj0, hbk1]
          · simp [b1, hj0, hjk, (hxo j hj0 hjk).symm]
    rw [Finset.sum_eq_add b0 b1 hb01 (fun b _ h0 => hzero b h0.1 h0.2)
      (fun h => (h (Finset.mem_univ _)).elim) (fun h => (h (Finset.mem_univ _)).elim)]
    have hb0z : b0 z0 = x k + x z0 := by simp [b0]
    have hb1z : b1 z0 = x k + x z0 := by simp [b1]
    have hb0k : b0 k = 0 := by simp [b0, hzk.symm]
    have hb1k : b1 k = 1 := by simp [b1, hzk.symm]
    have hbx0 : bellPairVec k hk b0 x = invSqrt2 := by
      unfold bellPairVec
      have hc : (∀ j, j ≠ z0 → j ≠ k → x j = b0 j) ∧ x k = x z0 + b0 z0 :=
        ⟨fun j hj0 hjk => by simp [b0, hj0, hjk], (hfin2 _ _ _).mpr hb0z⟩
      rw [if_pos hc]
      simp [hb0k]
    have hby0 : bellPairVec k hk b0 y = invSqrt2 := by
      unfold bellPairVec
      have hc : (∀ j, j ≠ z0 → j ≠ k → y j = b0 j) ∧ y k = y z0 + b0 z0 :=
        ⟨fun j hj0 hjk => by simp [b0, hj0, hjk, hother j hj0 hjk],
         (hfin2 _ _ _).mpr (by rw [hb0z, hpar])⟩
      rw [if_pos hc]
      simp [hb0k]
    have hbx1 : bellPairVec k hk b1 x = (if x z0 = 1 then (-1 : ℂ) else 1) * invSqrt2 := by
      unfold bellPairVec
      have hc : (∀ j, j ≠ z0 → j ≠ k → x j = b1 j) ∧ x k = x z0 + b1 z0 :=
        ⟨fun j hj0 hjk => by simp [b1, hj0, hjk], (hfin2 _ _ _).mpr hb1z⟩
      rw [if_pos hc]
      simp only [hb1k, ite_true, true_and, ite_mul, neg_mul, one_mul]
      rfl
    have hby1 : bellPairVec k hk b1 y = (if y z0 = 1 then (-1 : ℂ) else 1) * invSqrt2 := by
      unfold bellPairVec
      have hc : (∀ j, j ≠ z0 → j ≠ k → y j = b1 j) ∧ y k = y z0 + b1 z0 :=
        ⟨fun j hj0 hjk => by simp [b1, hj0, hjk, hother j hj0 hjk],
         (hfin2 _ _ _).mpr (by rw [hb1z, hpar])⟩
      rw [if_pos hc]
      simp only [hb1k, ite_true, true_and, ite_mul, neg_mul, one_mul]
      rfl
    rw [hb0z, hb1z, hb0k, hb1k, hbx0, hby0, hbx1, hby1]
    have hsign : (if x z0 = 1 then (-1 : ℂ) else 1) * star (if y z0 = 1 then (-1 : ℂ) else 1) =
        if x z0 = y z0 then 1 else -1 := by
      generalize hxz : x z0 = x0; generalize hyz : y z0 = y0
      fin_cases x0 <;> fin_cases y0 <;> simp
    rw [star_mul, invSqrt2_conj]
    calc
      w (x k + x z0) 0 * (invSqrt2 * invSqrt2) +
          w (x k + x z0) 1 *
            ((if x z0 = 1 then (-1 : ℂ) else 1) * invSqrt2 *
              (invSqrt2 * star (if y z0 = 1 then (-1 : ℂ) else 1)))
        = (invSqrt2 * invSqrt2) * (w (x k + x z0) 0 +
            ((if x z0 = 1 then (-1 : ℂ) else 1) * star (if y z0 = 1 then (-1 : ℂ) else 1)) *
              w (x k + x z0) 1) := by ring
      _ = (1 / 2 : ℂ) * (w (x k + x z0) 0 + (if x z0 = y z0 then 1 else -1) * w (x k + x z0) 1) := by
          rw [invSqrt2_sq, hsign]
  · rw [if_neg hcond]
    refine Finset.sum_eq_zero fun b _ => ?_
    by_cases hx : (∀ j : Fin n, j ≠ z0 → j ≠ k → x j = b j) ∧ x k = x z0 + b z0
    · by_cases hy : (∀ j : Fin n, j ≠ z0 → j ≠ k → y j = b j) ∧ y k = y z0 + b z0
      · exfalso; apply hcond
        refine ⟨fun j hj0 hjk => by rw [hx.1 j hj0 hjk, hy.1 j hj0 hjk], ?_⟩
        rw [← (hfin2 _ _ _).mp hx.2, ← (hfin2 _ _ _).mp hy.2]
      · have h0 : bellPairVec k hk b y = 0 := by unfold bellPairVec; exact if_neg hy
        simp [h0]
    · have h0 : bellPairVec k hk b x = 0 := by unfold bellPairVec; exact if_neg hx
      simp [h0]

def bellPairPOVM {n : ℕ} (k : Fin n) (hk : k.val ≠ 0) : POVM (Qubits n) (Fin (2 ^ n)) where
  effect b := Matrix.vecMulVec (bellPairVec k hk ((qubitsEquiv n).symm b))
    (star ∘ bellPairVec k hk ((qubitsEquiv n).symm b))
  positive b := Matrix.posSemidef_vecMulVec_self_star _
  complete := by
    let z0 : Fin n := ⟨0, Nat.pos_of_ne_zero (fun h => by subst h; exact Fin.elim0 k)⟩
    ext x y
    simp only [Matrix.sum_apply, Matrix.vecMulVec_apply, Function.comp_apply, Matrix.one_apply]
    have hsum :
        (∑ c : Fin (2 ^ n),
          bellPairVec k hk ((qubitsEquiv n).symm c) x *
            star (bellPairVec k hk ((qubitsEquiv n).symm c) y)) =
        ∑ b : Qubits n, bellPairVec k hk b x * star (bellPairVec k hk b y) :=
      Fintype.sum_equiv (qubitsEquiv n).symm _ _ (fun _ => rfl)
    rw [hsum]
    have h := bellPair_weighted_sum k hk (fun _ _ => (1 : ℂ)) x y
    simp only [one_mul, mul_one] at h
    rw [h]
    by_cases hxy : x = y
    · subst hxy; simp; ring
    · rw [if_neg hxy]
      by_cases hc : (∀ j : Fin n, j ≠ z0 → j ≠ k → x j = y j) ∧ x k + x z0 = y k + y z0
      · rw [if_pos hc]
        rcases hc with ⟨hother, hpar⟩
        have hxz : x z0 ≠ y z0 := by
          intro heq
          apply hxy; funext j
          by_cases hj0 : j = z0
          · rw [hj0]; exact heq
          · by_cases hjk : j = k
            · rw [hjk]
              rw [heq] at hpar
              generalize h1 : x k = xk at hpar ⊢
              generalize h2 : y k = yk at hpar ⊢
              generalize h3 : y z0 = y0 at hpar
              fin_cases xk <;> fin_cases yk <;> fin_cases y0 <;> simp_all
            · exact hother j hj0 hjk
        rw [if_neg hxz]; ring
      · rw [if_neg hc]

lemma bellPairPOVM_obs_XX {n : ℕ} (k : Fin n) (hk : k.val ≠ 0) :
    let z0 : Fin n := ⟨0, Nat.pos_of_ne_zero (fun h => by subst h; exact Fin.elim0 k)⟩
    povmObs (bellPairPOVM k hk) (fun b => signBit ((qubitsEquiv n).symm b k)) =
      tensorMatrices (fun j => if j = z0 ∨ j = k then pauli 1 else 1) := by
  intro z0
  ext x y
  unfold povmObs bellPairPOVM
  simp only [Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul, Matrix.vecMulVec_apply,
    Function.comp_apply, tensorMatrices, Matrix.of_apply]
  have hsum :
      (∑ c : Fin (2 ^ n), (signBit ((qubitsEquiv n).symm c k) : ℂ) *
        (bellPairVec k hk ((qubitsEquiv n).symm c) x *
          star (bellPairVec k hk ((qubitsEquiv n).symm c) y))) =
      ∑ b : Qubits n, (signBit (b k) : ℂ) * (bellPairVec k hk b x * star (bellPairVec k hk b y)) :=
    Fintype.sum_equiv (qubitsEquiv n).symm _ _ (fun _ => rfl)
  rw [hsum, bellPair_weighted_sum k hk (fun _ bk => (signBit bk : ℂ)) x y]
  simp only [signBit, ite_true, ite_false, Complex.ofReal_one, Complex.ofReal_neg,
    show (1 : Fin 2) ≠ 0 by decide]
  by_cases hcond : (∀ j : Fin n, j ≠ z0 → j ≠ k → x j = y j) ∧ x k + x z0 = y k + y z0
  · rw [if_pos hcond]
    rcases hcond with ⟨hother, hpar⟩
    by_cases hxz : x z0 = y z0
    · rw [if_pos hxz]
      have hlhs : (1 / 2 : ℂ) * (1 + 1 * -1) = 0 := by ring
      rw [hlhs]
      symm
      refine Finset.prod_eq_zero (Finset.mem_univ z0) ?_
      simp [hxz, pauli]
      generalize ha : y z0 = a; fin_cases a <;> simp
    · rw [if_neg hxz]
      have hlhs : (1 / 2 : ℂ) * (1 + -1 * -1) = 1 := by ring
      rw [hlhs]
      symm
      refine Finset.prod_eq_one fun j _ => ?_
      by_cases hj0 : j = z0
      · rw [hj0]; simp only [true_or, ite_true]
        generalize hx0 : x z0 = a0 at hxz ⊢; generalize hy0 : y z0 = b0 at hxz ⊢
        fin_cases a0 <;> fin_cases b0 <;> simp_all [pauli]
      · by_cases hjk : j = k
        · rw [hjk]; simp only [or_true, ite_true]
          generalize hx0 : x z0 = a0 at hxz hpar; generalize hy0 : y z0 = b0 at hxz hpar
          generalize hxk : x k = ak at hpar ⊢; generalize hyk : y k = bk at hpar ⊢
          fin_cases a0 <;> fin_cases b0 <;> fin_cases ak <;> fin_cases bk <;> simp_all [pauli]
        · simp only [hj0, hjk, or_self, ite_false, hother j hj0 hjk, Matrix.one_apply_eq]
  · rw [if_neg hcond]
    symm
    by_cases hother : ∀ j : Fin n, j ≠ z0 → j ≠ k → x j = y j
    · have hne : x k + x z0 ≠ y k + y z0 := fun hp => hcond ⟨hother, hp⟩
      have hor : x z0 = y z0 ∨ x k = y k := by
        generalize hx0 : x z0 = a0 at hne ⊢; generalize hy0 : y z0 = b0 at hne ⊢
        generalize hxk : x k = ak at hne ⊢; generalize hyk : y k = bk at hne ⊢
        fin_cases a0 <;> fin_cases b0 <;> fin_cases ak <;> fin_cases bk <;> simp_all
      rcases hor with heq0 | heqk
      · refine Finset.prod_eq_zero (Finset.mem_univ z0) ?_
        simp only [true_or, ite_true, heq0]
        generalize ha : y z0 = a; fin_cases a <;> simp [pauli]
      · refine Finset.prod_eq_zero (Finset.mem_univ k) ?_
        simp only [or_true, ite_true, heqk]
        generalize ha : y k = a; fin_cases a <;> simp [pauli]
    · have ⟨j, hj0, hjk, hjne⟩ : ∃ j, j ≠ z0 ∧ j ≠ k ∧ x j ≠ y j := by
        by_contra hall
        apply hother
        intro j hj0 hjk
        exact Classical.byContradiction fun hne => hall ⟨j, hj0, hjk, hne⟩
      refine Finset.prod_eq_zero (Finset.mem_univ j) ?_
      simp [hj0, hjk, hjne]

lemma bellPairPOVM_obs_ZZ {n : ℕ} (k : Fin n) (hk : k.val ≠ 0) :
    let z0 : Fin n := ⟨0, Nat.pos_of_ne_zero (fun h => by subst h; exact Fin.elim0 k)⟩
    povmObs (bellPairPOVM k hk) (fun b => signBit ((qubitsEquiv n).symm b z0)) =
      tensorMatrices (fun j => if j = z0 ∨ j = k then pauli 2 else 1) := by
  intro z0
  have hzk : z0 ≠ k := fun h => hk (congrArg Fin.val h).symm
  ext x y
  unfold povmObs bellPairPOVM
  simp only [Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul, Matrix.vecMulVec_apply,
    Function.comp_apply, tensorMatrices, Matrix.of_apply]
  have hsum :
      (∑ c : Fin (2 ^ n), (signBit ((qubitsEquiv n).symm c z0) : ℂ) *
        (bellPairVec k hk ((qubitsEquiv n).symm c) x *
          star (bellPairVec k hk ((qubitsEquiv n).symm c) y))) =
      ∑ b : Qubits n, (signBit (b z0) : ℂ) * (bellPairVec k hk b x * star (bellPairVec k hk b y)) :=
    Fintype.sum_equiv (qubitsEquiv n).symm _ _ (fun _ => rfl)
  rw [hsum, bellPair_weighted_sum k hk (fun bz _ => (signBit bz : ℂ)) x y]
  by_cases hxy : x = y
  · subst hxy
    have hc : (∀ j : Fin n, j ≠ z0 → j ≠ k → x j = x j) ∧ x k + x z0 = x k + x z0 :=
      ⟨fun _ _ _ => rfl, rfl⟩
    rw [if_pos hc]
    simp only [ite_true]
    have hlhs : (1 / 2 : ℂ) * ((signBit (x k + x z0) : ℂ) + 1 * (signBit (x k + x z0) : ℂ)) =
        (signBit (x k + x z0) : ℂ) := by ring
    rw [hlhs]
    have hrhs : (∏ j : Fin n, (if j = z0 ∨ j = k then pauli 2 else 1) (x j) (x j)) =
        pauli 2 (x z0) (x z0) * pauli 2 (x k) (x k) := by
      rw [← Finset.mul_prod_erase Finset.univ _ (Finset.mem_univ z0)]
      have hkm : k ∈ Finset.univ.erase z0 := Finset.mem_erase.mpr ⟨hzk.symm, Finset.mem_univ k⟩
      rw [← Finset.mul_prod_erase _ _ hkm]
      have hrest : ∏ j ∈ (Finset.univ.erase z0).erase k,
          (if j = z0 ∨ j = k then pauli 2 else 1) (x j) (x j) = 1 := by
        refine Finset.prod_eq_one fun j hj => ?_
        have hjk : j ≠ k := (Finset.mem_erase.mp hj).1
        have hj0 : j ≠ z0 := (Finset.mem_erase.mp (Finset.mem_erase.mp hj).2).1
        simp [hj0, hjk]
      rw [hrest, mul_one]
      simp
    rw [hrhs]
    generalize hx0 : x z0 = a0; generalize hxk : x k = ak
    fin_cases a0 <;> fin_cases ak <;> simp [signBit, pauli]
  · have hzero_rhs : (∏ j : Fin n, (if j = z0 ∨ j = k then pauli 2 else 1) (x j) (y j)) = 0 := by
      have ⟨j, hj⟩ : ∃ j, x j ≠ y j := by
        by_contra hall; exact hxy (funext fun j => Classical.byContradiction fun hn => hall ⟨j, hn⟩)
      refine Finset.prod_eq_zero (Finset.mem_univ j) ?_
      split_ifs
      · generalize hxj : x j = aj at hj ⊢; generalize hyj : y j = bj at hj ⊢
        fin_cases aj <;> fin_cases bj <;> simp_all [pauli]
      · simp [hj]
    rw [hzero_rhs]
    by_cases hc : (∀ j : Fin n, j ≠ z0 → j ≠ k → x j = y j) ∧ x k + x z0 = y k + y z0
    · rw [if_pos hc]
      rcases hc with ⟨hother, hpar⟩
      have hxz : x z0 ≠ y z0 := by
        intro heq
        apply hxy; funext j
        by_cases hj0 : j = z0
        · rw [hj0]; exact heq
        · by_cases hjk : j = k
          · rw [hjk]
            rw [heq] at hpar
            generalize h1 : x k = xk at hpar ⊢
            generalize h2 : y k = yk at hpar ⊢
            generalize h3 : y z0 = y0 at hpar
            fin_cases xk <;> fin_cases yk <;> fin_cases y0 <;> simp_all
          · exact hother j hj0 hjk
      rw [if_neg hxz]; ring
    · rw [if_neg hc]

lemma bellPairPOVM_obs_YY {n : ℕ} (k : Fin n) (hk : k.val ≠ 0) :
    let z0 : Fin n := ⟨0, Nat.pos_of_ne_zero (fun h => by subst h; exact Fin.elim0 k)⟩
    povmObs (bellPairPOVM k hk)
      (fun b => -(signBit ((qubitsEquiv n).symm b k) * signBit ((qubitsEquiv n).symm b z0))) =
      tensorMatrices (fun j => if j = z0 ∨ j = k then pauli 3 else 1) := by
  intro z0
  have hzk : z0 ≠ k := fun h => hk (congrArg Fin.val h).symm
  ext x y
  unfold povmObs bellPairPOVM
  simp only [Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul, Matrix.vecMulVec_apply,
    Function.comp_apply, tensorMatrices, Matrix.of_apply]
  have hsum :
      (∑ c : Fin (2 ^ n),
        ((-(signBit ((qubitsEquiv n).symm c k) * signBit ((qubitsEquiv n).symm c z0)) : ℝ) : ℂ) *
          (bellPairVec k hk ((qubitsEquiv n).symm c) x *
            star (bellPairVec k hk ((qubitsEquiv n).symm c) y))) =
      ∑ b : Qubits n, (-(signBit (b k) * signBit (b z0)) : ℂ) *
        (bellPairVec k hk b x * star (bellPairVec k hk b y)) := by
    refine Fintype.sum_equiv (qubitsEquiv n).symm _ _ fun c => ?_
    push_cast; rfl
  rw [hsum, bellPair_weighted_sum k hk (fun bz bk => (-(signBit bk * signBit bz) : ℂ)) x y]
  by_cases hcond : (∀ j : Fin n, j ≠ z0 → j ≠ k → x j = y j) ∧ x k + x z0 = y k + y z0
  · rw [if_pos hcond]
    rcases hcond with ⟨hother, hpar⟩
    have hs0 : (signBit (0 : Fin 2) : ℂ) = 1 := by simp [signBit]
    have hs1 : (signBit (1 : Fin 2) : ℂ) = -1 := by simp [signBit]
    rw [hs0, hs1]
    by_cases hxz : x z0 = y z0
    · rw [if_pos hxz]
      have hlhs : (1 / 2 : ℂ) *
          (-(1 * (signBit (x k + x z0) : ℂ)) + 1 * -(-1 * (signBit (x k + x z0) : ℂ))) = 0 := by
        ring
      rw [hlhs]
      symm
      refine Finset.prod_eq_zero (Finset.mem_univ z0) ?_
      simp only [true_or, ite_true, hxz]
      generalize ha : y z0 = a; fin_cases a <;> simp [pauli]
    · rw [if_neg hxz]
      have hlhs : (1 / 2 : ℂ) *
          (-(1 * (signBit (x k + x z0) : ℂ)) + -1 * -(-1 * (signBit (x k + x z0) : ℂ))) =
          -(signBit (x k + x z0) : ℂ) := by ring
      rw [hlhs]
      have hrhs : (∏ j : Fin n, (if j = z0 ∨ j = k then pauli 3 else 1) (x j) (y j)) =
          pauli 3 (x z0) (y z0) * pauli 3 (x k) (y k) := by
        rw [← Finset.mul_prod_erase Finset.univ _ (Finset.mem_univ z0)]
        have hkm : k ∈ Finset.univ.erase z0 := Finset.mem_erase.mpr ⟨hzk.symm, Finset.mem_univ k⟩
        rw [← Finset.mul_prod_erase _ _ hkm]
        have hrest : ∏ j ∈ (Finset.univ.erase z0).erase k,
            (if j = z0 ∨ j = k then pauli 3 else 1) (x j) (y j) = 1 := by
          refine Finset.prod_eq_one fun j hj => ?_
          have hjk : j ≠ k := (Finset.mem_erase.mp hj).1
          have hj0 : j ≠ z0 := (Finset.mem_erase.mp (Finset.mem_erase.mp hj).2).1
          simp only [hj0, hjk, or_self, ite_false, hother j hj0 hjk, Matrix.one_apply_eq]
        rw [hrest, mul_one]
        simp
      rw [hrhs]
      generalize hx0 : x z0 = a0 at hxz hpar ⊢; generalize hy0 : y z0 = b0 at hxz hpar ⊢
      generalize hxk : x k = ak at hpar ⊢; generalize hyk : y k = bk at hpar ⊢
      fin_cases a0 <;> fin_cases b0 <;> fin_cases ak <;> fin_cases bk <;>
        simp_all [pauli, signBit]
  · rw [if_neg hcond]
    symm
    by_cases hother : ∀ j : Fin n, j ≠ z0 → j ≠ k → x j = y j
    · have hne : x k + x z0 ≠ y k + y z0 := fun hp => hcond ⟨hother, hp⟩
      have hor : x z0 = y z0 ∨ x k = y k := by
        generalize hx0 : x z0 = a0 at hne ⊢; generalize hy0 : y z0 = b0 at hne ⊢
        generalize hxk : x k = ak at hne ⊢; generalize hyk : y k = bk at hne ⊢
        fin_cases a0 <;> fin_cases b0 <;> fin_cases ak <;> fin_cases bk <;> simp_all
      rcases hor with heq0 | heqk
      · refine Finset.prod_eq_zero (Finset.mem_univ z0) ?_
        simp only [true_or, ite_true, heq0]
        generalize ha : y z0 = a; fin_cases a <;> simp [pauli]
      · refine Finset.prod_eq_zero (Finset.mem_univ k) ?_
        simp only [or_true, ite_true, heqk]
        generalize ha : y k = a; fin_cases a <;> simp [pauli]
    · have ⟨j, hj0, hjk, hjne⟩ : ∃ j, j ≠ z0 ∧ j ≠ k ∧ x j ≠ y j := by
        by_contra hall
        apply hother
        intro j hj0 hjk
        exact Classical.byContradiction fun hne => hall ⟨j, hj0, hjk, hne⟩
      refine Finset.prod_eq_zero (Finset.mem_univ j) ?_
      simp [hj0, hjk, hjne]

/-- The complete ideal measurement apparatus (uniform in the target unitary `u`). -/
def idealMeasurements (n : ℕ) : Measurements (idealDimensions n) (idealSize n) where
  reference _ s := projPOVM (idealRefObs s) (idealRefObs_herm s) (idealRefObs_sq s)
  repeater _ _ := bsmPOVM
  receiver z :=
    if hz : z.val < 3 ^ n then
      prodPauliPOVM ((pauliIdx3Equiv n).symm ⟨z.val, hz⟩)
    else
      let k : Fin n := ⟨z.val - 3 ^ n, by
        have hlt : z.val < 3 ^ n + n := z.isLt
        omega⟩
      if hk : k.val = 0 then
        prodPauliPOVM (fun _ => 0)
      else
        bellPairPOVM k hk

lemma idealMeasurements_receiver_prod {n : ℕ} (q : Fin n → Fin 3) :
    (idealMeasurements n).receiver (prodSetting q) = prodPauliPOVM q := by
  have hlt : (pauliIdx3Equiv n q).val < 3 ^ n := (pauliIdx3Equiv n q).isLt
  have h1 : (idealMeasurements n).receiver (prodSetting q) =
      prodPauliPOVM ((pauliIdx3Equiv n).symm ⟨(pauliIdx3Equiv n q).val, hlt⟩) :=
    dif_pos hlt
  rw [h1]
  congr 1
  exact (pauliIdx3Equiv n).symm_apply_apply q

lemma idealMeasurements_receiver_bell {n : ℕ} (k : Fin n) (hk : k.val ≠ 0) :
    (idealMeasurements n).receiver (bellSetting k) = bellPairPOVM k hk := by
  have hnotlt : ¬ (3 ^ n + k.val < 3 ^ n) := by omega
  have hsub : 3 ^ n + k.val - 3 ^ n = k.val := Nat.add_sub_cancel_left _ _
  have hne : 3 ^ n + k.val - 3 ^ n ≠ 0 := by omega
  have h1 : (idealMeasurements n).receiver (bellSetting k) =
      bellPairPOVM ⟨3 ^ n + k.val - 3 ^ n, by omega⟩ hne := by
    have h1a : (idealMeasurements n).receiver (bellSetting k) =
        (if h0 : 3 ^ n + k.val - 3 ^ n = 0 then prodPauliPOVM (fun _ => 0)
         else bellPairPOVM ⟨3 ^ n + k.val - 3 ^ n, by omega⟩ h0) :=
      dif_neg hnotlt
    rw [h1a]
    exact dif_neg hne
  rw [h1]
  have hbell : ∀ (k1 k2 : Fin n) (h1 : k1.val ≠ 0) (h2 : k2.val ≠ 0),
      k1 = k2 → bellPairPOVM k1 h1 = bellPairPOVM k2 h2 := by
    intro k1 k2 h1 h2 heq; subst heq; rfl
  exact hbell _ _ hne hk (Fin.ext hsub)

/-! ### Section 4: Ideal Teleportation Contraction & `ResolvesPhases` -/

lemma kronecker_smul_right' {α β : Type} (c : ℂ) (A : Square α) (B : Square β) :
    A ⊗ₖ (c • B) = c • (A ⊗ₖ B) := by
  ext ⟨a, b⟩ ⟨a', b'⟩
  simp only [Matrix.kroneckerMap_apply, Matrix.smul_apply, smul_eq_mul]
  ring

lemma ideal_tele_entry (c : Fin 4) (q1 q2 b1 b2 : Qubit) :
    (∑ r1 : Qubit, ∑ r2 : Qubit,
      (bsmPOVM.effect c) (q2, r2) (q1, r1) * (qubitPair.matrix) (r1, b1) (r2, b2)) =
    (1 / 4 : ℂ) * (pauli c b1 q1 * star (pauli c b2 q2)) := by
  unfold bsmPOVM qubitPair bellState bsmVec bellVector
  simp only [Matrix.vecMulVec_apply, Function.comp_apply, star_mul', invSqrt2_conj]
  have hcard : (Fintype.card Qubit : ℝ) = 2 := by simp [Qubit]
  rw [hcard]
  have hst : star (Complex.ofReal (Real.sqrt 2 : ℝ)⁻¹) = invSqrt2 := by simp [invSqrt2]
  have hsq : Complex.ofReal (Real.sqrt 2 : ℝ)⁻¹ = invSqrt2 := by simp [invSqrt2]
  have hst2 : (starRingEnd ℂ) invSqrt2 = invSqrt2 := invSqrt2_conj
  have h4 : invSqrt2 ^ 4 = 1 / 4 := by
    calc
      invSqrt2 ^ 4 = (invSqrt2 * invSqrt2) * (invSqrt2 * invSqrt2) := by ring
      _ = (1 / 2 : ℂ) * (1 / 2 : ℂ) := by rw [invSqrt2_sq]
      _ = 1 / 4 := by norm_num
  dsimp only [Square, Qubit] at *
  fin_cases c <;> fin_cases q1 <;> fin_cases q2 <;> fin_cases b1 <;> fin_cases b2 <;>
    (simp [Fin.sum_univ_two, pauli, Matrix.one_apply, hst, hsq, hst2];
      try ring_nf; try simp [h4, invSqrt2_pow_two]; try norm_num)

/-- Exact ideal correlation identity for any routed matrix `routed : Square (Qubits n × Qubits n)`. -/
lemma ideal_weighted_correlation {n : ℕ} (routed : Square (Qubits n × Qubits n))
    (x : Fin n → Fin 9) (z : Fin (idealSize n).receiverSettings)
    (f : (i : Fin n) → Fin 2 → ℝ)
    (s : (Fin n → Fin 4) → ℝ)
    (g : Fin (2 ^ n) → ℝ)
    (A_i : Fin n → Square Qubit)
    (Bobs : Square (Qubits n))
    (hA : ∀ i a a',
      (∑ o : Fin 2, (f i o : ℂ) * ((idealMeasurements n).reference i (x i)).effect o a a') =
        A_i i a a')
    (hB : ∀ b b',
      (∑ o : Fin (2 ^ n), (g o : ℂ) * ((idealMeasurements n).receiver z).effect o b b') =
        Bobs b b') :
    (∑ o : Outcomes n (idealSize n),
      ((∏ i, f i (o.1 i)) * s o.2.1 * g o.2.2) *
        correlations (idealSources n) (idealMeasurements n) routed (x, fun _ => 0, z) o) =
    (∑ c : Fin n → Fin 4, s c *
      (((1 / (4 : ℂ) ^ n) •
        (tensorMatrices A_i ⊗ₖ (pauliString c * Bobs * pauliString c)) * routed).trace).re) := by
  let Aobs : Square (Qubits n) := tensorMatrices A_i
  let aux : Square (Qubits n × Qubits n) := auxiliaryState (idealSources n)
  let je : (Fin n → Fin 2) → (Fin n → Fin 4) → Fin (2 ^ n) →
      Square ((Qubits n × Qubits n) × (Qubits n × Qubits n)) :=
    fun a c b => jointEffect (idealMeasurements n) (x, fun _ => 0, z) (a, c, b)
  have hlhs :
      (∑ o : Outcomes n (idealSize n),
        ((∏ i, f i (o.1 i)) * s o.2.1 * g o.2.2) *
          correlations (idealSources n) (idealMeasurements n) routed (x, fun _ => 0, z) o) =
      ∑ c : Fin n → Fin 4, s c *
        (((Matrix.of fun (p p' : (Qubits n × Qubits n) × (Qubits n × Qubits n)) =>
            Aobs p.1.1 p'.1.1 *
            (∏ i, (bsmPOVM.effect (c i)) (p.1.2 i, p.2.1 i) (p'.1.2 i, p'.2.1 i)) *
            Bobs p.2.2 p'.2.2) * (routed ⊗ₖ aux)).trace).re := by
    unfold correlations
    rw [Fintype.sum_prod_type]
    conv_lhs =>
      arg 2; ext a
      rw [Fintype.sum_prod_type]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun c _ => ?_
    have hre_pull :
        (∑ a : Fin n → Fin 2, ∑ b : Fin (2 ^ n),
          ((∏ i, f i (a i)) * s c * g b) * ((je a c b * (routed ⊗ₖ aux)).trace).re) =
        s c *
          ((∑ a : Fin n → Fin 2, ∑ b : Fin (2 ^ n),
            (((∏ i, f i (a i)) * g b : ℝ) : ℂ) • je a c b) *
            (routed ⊗ₖ aux)).trace.re := by
      rw [Matrix.sum_mul, Matrix.trace_sum, Complex.re_sum, Finset.mul_sum]
      refine Finset.sum_congr rfl fun a _ => ?_
      rw [Matrix.sum_mul, Matrix.trace_sum, Complex.re_sum, Finset.mul_sum]
      refine Finset.sum_congr rfl fun b _ => ?_
      rw [Matrix.smul_mul, Matrix.trace_smul, smul_eq_mul, Complex.mul_re,
        Complex.ofReal_re, Complex.ofReal_im, zero_mul, sub_zero]
      ring
    change (∑ a : Fin n → Fin 2, ∑ b : Fin (2 ^ n),
        ((∏ i, f i (a i)) * s c * g b) * ((je a c b * (routed ⊗ₖ aux)).trace).re) = _
    rw [hre_pull]
    congr 1
    apply congrArg Complex.re
    apply congrArg Matrix.trace
    congr 1
    ext ⟨⟨a, q⟩, ⟨r, b⟩⟩ ⟨⟨a', q'⟩, ⟨r', b'⟩⟩
    rw [Matrix.sum_apply]
    simp_rw [Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul]
    change (∑ aa : Fin n → Fin 2, ∑ bb : Fin (2 ^ n),
        (((∏ i, f i (aa i)) * g bb : ℝ) : ℂ) *
          ((∏ i, ((idealMeasurements n).reference i (x i)).effect (aa i) (a i) (a' i)) *
            (∏ i, (bsmPOVM.effect (c i)) (q i, r i) (q' i, r' i)) *
            ((idealMeasurements n).receiver z).effect bb b b')) =
      Aobs a a' * (∏ i, (bsmPOVM.effect (c i)) (q i, r i) (q' i, r' i)) * Bobs b b'
    have hA_prod : Aobs a a' = ∑ aa : Fin n → Fin 2,
        ((∏ i, f i (aa i) : ℝ) : ℂ) *
          ∏ i, ((idealMeasurements n).reference i (x i)).effect (aa i) (a i) (a' i) := by
      dsimp only [Aobs, tensorMatrices]
      simp only [Matrix.of_apply]
      calc
        ∏ i, A_i i (a i) (a' i)
            = ∏ i, ∑ o : Fin 2, (f i o : ℂ) * ((idealMeasurements n).reference i (x i)).effect o (a i) (a' i) :=
              Finset.prod_congr rfl fun i _ => (hA i (a i) (a' i)).symm
        _ = ∑ aa : Fin n → Fin 2, ∏ i, (f i (aa i) : ℂ) *
              ((idealMeasurements n).reference i (x i)).effect (aa i) (a i) (a' i) :=
              Fintype.prod_sum _
        _ = ∑ aa : Fin n → Fin 2, ((∏ i, f i (aa i) : ℝ) : ℂ) *
              ∏ i, ((idealMeasurements n).reference i (x i)).effect (aa i) (a i) (a' i) := by
              refine Finset.sum_congr rfl fun aa _ => ?_
              rw [Complex.ofReal_prod, Finset.prod_mul_distrib]
    rw [hA_prod, ← hB b b']
    simp_rw [Finset.sum_mul, Finset.mul_sum, Complex.ofReal_mul]
    refine Finset.sum_congr rfl fun aa _ => Finset.sum_congr rfl fun bb _ => by ring
  rw [hlhs]
  refine Finset.sum_congr rfl fun c _ => ?_
  congr 2
  have hcontract :
      ∀ a a' q q' : Qubits n,
        (∑ r : Qubits n, ∑ b : Qubits n, ∑ r' : Qubits n, ∑ b' : Qubits n,
          (Aobs a a' * (∏ i, (bsmPOVM.effect (c i)) (q i, r i) (q' i, r' i)) * Bobs b b') *
            (routed (a', q') (a, q) * ∏ i, qubitPair.matrix (r' i, b' i) (r i, b i))) =
        (1 / (4 : ℂ) ^ n) * (Aobs a a' * (pauliString c * Bobs * pauliString c) q q') *
          routed (a', q') (a, q) := by
    intro a a' q q'
    have hrearr :
        (∑ r : Qubits n, ∑ b : Qubits n, ∑ r' : Qubits n, ∑ b' : Qubits n,
          (Aobs a a' * (∏ i, (bsmPOVM.effect (c i)) (q i, r i) (q' i, r' i)) * Bobs b b') *
            (routed (a', q') (a, q) * ∏ i, qubitPair.matrix (r' i, b' i) (r i, b i))) =
        Aobs a a' * routed (a', q') (a, q) *
          ∑ b : Qubits n, ∑ b' : Qubits n, Bobs b b' *
            ∏ i, ∑ r1 : Qubit, ∑ r2 : Qubit,
              (bsmPOVM.effect (c i)) (q i, r2) (q' i, r1) *
                qubitPair.matrix (r1, b' i) (r2, b i) := by
      have hrhs_exp :
          Aobs a a' * routed (a', q') (a, q) *
            ∑ b : Qubits n, ∑ b' : Qubits n, Bobs b b' *
              ∏ i, ∑ r1 : Qubit, ∑ r2 : Qubit,
                (bsmPOVM.effect (c i)) (q i, r2) (q' i, r1) *
                  qubitPair.matrix (r1, b' i) (r2, b i) =
          ∑ b : Qubits n, ∑ b' : Qubits n, ∑ r' : Qubits n, ∑ r : Qubits n,
            (Aobs a a' * (∏ i, (bsmPOVM.effect (c i)) (q i, r i) (q' i, r' i)) * Bobs b b') *
              (routed (a', q') (a, q) * ∏ i, qubitPair.matrix (r' i, b' i) (r i, b i)) := by
        rw [Finset.mul_sum]
        refine Finset.sum_congr rfl fun b _ => ?_
        rw [Finset.mul_sum]
        refine Finset.sum_congr rfl fun b' _ => ?_
        rw [Fintype.prod_sum, Finset.mul_sum, Finset.mul_sum]
        refine Finset.sum_congr rfl fun r' _ => ?_
        rw [Fintype.prod_sum, Finset.mul_sum, Finset.mul_sum]
        refine Finset.sum_congr rfl fun r _ => ?_
        rw [Finset.prod_mul_distrib]; ring
      rw [hrhs_exp]
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun b _ => ?_
      rw [Finset.sum_comm]
      conv_lhs =>
        arg 2; ext r'
        rw [Finset.sum_comm]
      rw [Finset.sum_comm]
    rw [hrearr]
    simp_rw [ideal_tele_entry]
    have hprod : ∀ b b' : Qubits n,
        (∏ i : Fin n, (1 / 4 : ℂ) * (pauli (c i) (b' i) (q' i) * star (pauli (c i) (b i) (q i)))) =
        (1 / (4 : ℂ) ^ n) * (pauliString c q b * pauliString c b' q') := by
      intro b b'
      rw [Finset.prod_mul_distrib, Finset.prod_const, Finset.card_univ, Fintype.card_fin,
        one_div_pow, Finset.prod_mul_distrib]
      congr 1
      rw [mul_comm]
      congr 1
      simp only [pauliString, tensorMatrices, Matrix.of_apply]
      refine Finset.prod_congr rfl fun i _ => ?_
      have hh := congrFun (congrFun (pauli_herm (c i)).eq (q i)) (b i)
      simpa [Matrix.conjTranspose_apply] using hh
    simp_rw [hprod]
    have hmat :
        (∑ b : Qubits n, ∑ b' : Qubits n,
          Bobs b b' * ((1 / (4 : ℂ) ^ n) * (pauliString c q b * pauliString c b' q'))) =
        (1 / (4 : ℂ) ^ n) * (pauliString c * Bobs * pauliString c) q q' := by
      simp only [Matrix.mul_apply, Finset.sum_mul, Finset.mul_sum]
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun b' _ => Finset.sum_congr rfl fun b _ => by ring
    rw [hmat]; ring
  have htr_lhs :
      ((Matrix.of fun (p p' : (Qubits n × Qubits n) × (Qubits n × Qubits n)) =>
          Aobs p.1.1 p'.1.1 *
          (∏ i, (bsmPOVM.effect (c i)) (p.1.2 i, p.2.1 i) (p'.1.2 i, p'.2.1 i)) *
          Bobs p.2.2 p'.2.2) * (routed ⊗ₖ aux)).trace =
      ∑ a : Qubits n, ∑ q : Qubits n, ∑ a' : Qubits n, ∑ q' : Qubits n,
        ∑ r : Qubits n, ∑ b : Qubits n, ∑ r' : Qubits n, ∑ b' : Qubits n,
          (Aobs a a' * (∏ i, (bsmPOVM.effect (c i)) (q i, r i) (q' i, r' i)) * Bobs b b') *
            (routed (a', q') (a, q) * ∏ i, qubitPair.matrix (r' i, b' i) (r i, b i)) := by
    simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, Fintype.sum_prod_type, Matrix.of_apply,
      Matrix.kroneckerMap_apply]
    refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun q _ => ?_
    rw [sum_swap_2x2]
    refine Finset.sum_congr rfl fun a' _ => Finset.sum_congr rfl fun q' _ =>
      Finset.sum_congr rfl fun r _ => Finset.sum_congr rfl fun b _ =>
      Finset.sum_congr rfl fun r' _ => Finset.sum_congr rfl fun b' _ => rfl
  have htr_rhs :
      ((1 / (4 : ℂ) ^ n) •
        (tensorMatrices A_i ⊗ₖ (pauliString c * Bobs * pauliString c)) * routed).trace =
      ∑ a : Qubits n, ∑ q : Qubits n, ∑ a' : Qubits n, ∑ q' : Qubits n,
        (1 / (4 : ℂ) ^ n) * (Aobs a a' * (pauliString c * Bobs * pauliString c) q q') *
          routed (a', q') (a, q) := by
    simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, Fintype.sum_prod_type,
      Matrix.smul_apply, smul_eq_mul, Matrix.kroneckerMap_apply, Aobs]
  rw [htr_lhs, htr_rhs]
  refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun q _ =>
    Finset.sum_congr rfl fun a' _ => Finset.sum_congr rfl fun q' _ => hcontract a a' q q'

/-- Exact ideal Pauli correlation: for ANY routed matrix `routed` on `Qubits n × Qubits n` and
    ANY Pauli strings `P, Q : Fin n → Fin 4`, the weighted ideal correlation equals
    `Re Tr[(P ⊗ Q) * routed]`. -/
lemma ideal_pauli_correlation {n : ℕ} (routed : Square (Qubits n × Qubits n))
    (P Q : Fin n → Fin 4) :
    (∑ o : Outcomes n (idealSize n),
      ((∏ i, if P i = 0 then (1 : ℝ) else signBit (o.1 i)) *
        (∏ i, pauliSign (o.2.1 i) (Q i)) *
        (∏ i, if Q i = 0 then (1 : ℝ) else signBit ((qubitsEquiv n).symm o.2.2 i))) *
        correlations (idealSources n) (idealMeasurements n) routed
          (fun i => refSettingOf4 (P i), fun _ => 0, prodSetting (fun i => pauli3Of4 (Q i))) o) =
    ((pauliString P ⊗ₖ pauliString Q) * routed).trace.re := by
  have hA : ∀ i (a a' : Qubit),
      (∑ o : Fin 2, ((if P i = 0 then (1 : ℝ) else signBit o : ℝ) : ℂ) *
        ((idealMeasurements n).reference i (refSettingOf4 (P i))).effect o a a') =
      pauli (P i) a a' := by
    intro i a a'
    by_cases hP : P i = 0
    · simp only [hP, ite_true, Complex.ofReal_one, one_mul]
      have hc := congrFun (congrFun
        (projPOVM (idealRefObs (refSettingOf4 0)) (idealRefObs_herm _) (idealRefObs_sq _)).complete a) a'
      simpa [idealMeasurements, Matrix.sum_apply, pauli] using hc
    · simp only [hP, ite_false]
      have ho : (∑ o : Fin 2, (signBit o : ℂ) *
          (projPOVM (idealRefObs (refSettingOf4 (P i))) (idealRefObs_herm _) (idealRefObs_sq _)).effect o a a') =
          idealRefObs (refSettingOf4 (P i)) a a' := by
        have h0 := congrFun (congrFun
          (povmObs_projPOVM (idealRefObs (refSettingOf4 (P i))) (idealRefObs_herm _) (idealRefObs_sq _))
          a) a'
        simpa [povmObs, Matrix.sum_apply] using h0
      exact ho.trans (congrFun (congrFun (idealRefObs_of4_ne_zero (P i) hP) a) a')
  have hB : ∀ b b' : Qubits n,
      (∑ o : Fin (2 ^ n),
        ((∏ i, if Q i = 0 then (1 : ℝ) else signBit ((qubitsEquiv n).symm o i) : ℝ) : ℂ) *
          ((idealMeasurements n).receiver (prodSetting (fun i => pauli3Of4 (Q i)))).effect o b b') =
      pauliString Q b b' := by
    intro b b'
    rw [idealMeasurements_receiver_prod]
    have ho := congrFun (congrFun (povmObs_prodPauliPOVM Q) b) b'
    simpa [povmObs, Matrix.sum_apply] using ho
  have h := ideal_weighted_correlation routed
    (fun i => refSettingOf4 (P i))
    (prodSetting (fun i => pauli3Of4 (Q i)))
    (fun i a => if P i = 0 then (1 : ℝ) else signBit a)
    (fun c => ∏ i, pauliSign (c i) (Q i))
    (fun b => ∏ i, if Q i = 0 then (1 : ℝ) else signBit ((qubitsEquiv n).symm b i))
    (fun i => pauli (P i))
    (pauliString Q)
    hA hB
  rw [h]
  change (∑ c : Fin n → Fin 4, (∏ i, pauliSign (c i) (Q i)) *
    (((1 / (4 : ℂ) ^ n) • (pauliString P ⊗ₖ (pauliString c * pauliString Q * pauliString c)) *
      routed).trace).re) = _
  have hterm : ∀ c : Fin n → Fin 4,
      (∏ i, pauliSign (c i) (Q i)) *
        (((1 / (4 : ℂ) ^ n) •
          (pauliString P ⊗ₖ (pauliString c * pauliString Q * pauliString c)) * routed).trace).re =
      (1 / (4 : ℝ) ^ n) * ((pauliString P ⊗ₖ pauliString Q) * routed).trace.re := by
    intro c
    have hconj : pauliString c * pauliString Q * pauliString c =
        ((∏ i, pauliSign (c i) (Q i) : ℝ) : ℂ) • pauliString Q := by
      unfold pauliString
      rw [tensorMatrices_mul, tensorMatrices_mul]
      ext x y
      simp only [tensorMatrices, Matrix.of_apply, Matrix.smul_apply, smul_eq_mul,
        Complex.ofReal_prod, ← Finset.prod_mul_distrib]
      refine Finset.prod_congr rfl fun i _ => ?_
      have hc := congrFun (congrFun (pauli_conj_pauli (c i) (Q i)) (x i)) (y i)
      simpa using hc
    rw [hconj, kronecker_smul_right', smul_smul, Matrix.smul_mul, Matrix.trace_smul,
      smul_eq_mul]
    have hsc : (1 / (4 : ℂ) ^ n) * ((∏ i, pauliSign (c i) (Q i) : ℝ) : ℂ) =
        (((1 / (4 : ℝ) ^ n) * (∏ i, pauliSign (c i) (Q i)) : ℝ) : ℂ) := by
      push_cast; rfl
    rw [hsc, Complex.mul_re, Complex.ofReal_re, Complex.ofReal_im, zero_mul, sub_zero]
    have hpsq : (∏ i, pauliSign (c i) (Q i)) * (∏ i, pauliSign (c i) (Q i)) = 1 := by
      rw [← Finset.prod_mul_distrib]
      exact Finset.prod_eq_one fun i _ => pauliSign_mul_self (c i) (Q i)
    calc
      (∏ i, pauliSign (c i) (Q i)) * ((1 / (4 : ℝ) ^ n * ∏ i, pauliSign (c i) (Q i)) *
          ((pauliString P ⊗ₖ pauliString Q) * routed).trace.re)
        = (1 / (4 : ℝ) ^ n) * ((∏ i, pauliSign (c i) (Q i)) * (∏ i, pauliSign (c i) (Q i))) *
            ((pauliString P ⊗ₖ pauliString Q) * routed).trace.re := by ring
      _ = (1 / (4 : ℝ) ^ n) * ((pauliString P ⊗ₖ pauliString Q) * routed).trace.re := by
          rw [hpsq, mul_one]
  rw [Finset.sum_congr rfl fun c _ => hterm c, Finset.sum_const, Finset.card_univ,
    Fintype.card_fun, Fintype.card_fin, nsmul_eq_mul, Nat.cast_pow, Nat.cast_ofNat]
  rw [Fintype.card_fin]
  have h4 : (4 : ℝ) ^ n ≠ 0 := by positivity
  field_simp [h4]

/-- The ideal apparatus resolves all relative phases of any target unitary `u`. -/
theorem ideal_resolvesPhases {n : ℕ} (u : Square (Qubits n)) (hu : IsUnitary u) :
    ResolvesPhases (idealMeasurements n) u := by
  intro v hv hcorr
  have hJ : unitaryOutput v = unitaryOutput u := by
    have hcoeff : ∀ P Q : Fin n → Fin 4,
        ((pauliString P ⊗ₖ pauliString Q) * unitaryOutput v).trace =
        ((pauliString P ⊗ₖ pauliString Q) * unitaryOutput u).trace := by
      intro P Q
      have hPQ_h : (pauliString P ⊗ₖ pauliString Q).IsHermitian := by
        rw [Matrix.IsHermitian, Matrix.conjTranspose_kronecker,
          (pauliString_herm P).eq, (pauliString_herm Q).eq]
      have himV := isHermitian_trace_mul_im hPQ_h (unitaryOutput_posSemidef v).isHermitian
      have himU := isHermitian_trace_mul_im hPQ_h (unitaryOutput_posSemidef u).isHermitian
      have hre : ((pauliString P ⊗ₖ pauliString Q) * unitaryOutput v).trace.re =
          ((pauliString P ⊗ₖ pauliString Q) * unitaryOutput u).trace.re := by
        rw [← ideal_pauli_correlation (unitaryOutput v) P Q,
          ← ideal_pauli_correlation (unitaryOutput u) P Q, hcorr]
      exact Complex.ext hre (by rw [himV, himU])
    rw [pauli_expansion_bipartite (unitaryOutput v), pauli_expansion_bipartite (unitaryOutput u)]
    simp_rw [hcoeff]
  set α : ℂ := ∑ p : Qubits n × Qubits n, star (choiVector u p) * choiVector v p
  have hvec : choiVector v = α • choiVector u := by
    have h1 : unitaryOutput v *ᵥ choiVector v = unitaryOutput u *ᵥ choiVector v := by rw [hJ]
    funext p
    have hp := congrFun h1 p
    simp only [unitaryOutput_eq_vecMulVec, Matrix.mulVec, dotProduct, Matrix.vecMulVec_apply,
      Function.comp_apply] at hp
    have hlhs : ∑ q, choiVector v p * star (choiVector v q) * choiVector v q = choiVector v p := by
      calc
        ∑ q, choiVector v p * star (choiVector v q) * choiVector v q
            = choiVector v p * ∑ q, star (choiVector v q) * choiVector v q := by
              rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun q _ => by ring
        _ = choiVector v p := by rw [choiVector_norm_sq hv, mul_one]
    have hrhs : ∑ q, choiVector u p * star (choiVector u q) * choiVector v q =
        α * choiVector u p := by
      calc
        ∑ q, choiVector u p * star (choiVector u q) * choiVector v q
            = choiVector u p * ∑ q, star (choiVector u q) * choiVector v q := by
              rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun q _ => by ring
        _ = α * choiVector u p := by rw [mul_comm]
    rw [hlhs, hrhs] at hp
    simpa [Pi.smul_apply, smul_eq_mul] using hp
  have hnorm : ‖α‖ = 1 := by
    have h1 := choiVector_norm_sq hv
    rw [hvec] at h1
    simp only [Pi.smul_apply, smul_eq_mul, star_mul'] at h1
    have hfactor : (∑ p, star α * star (choiVector u p) * (α * choiVector u p)) =
        (star α * α) * ∑ p, star (choiVector u p) * choiVector u p := by
      rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun p _ => by ring
    rw [hfactor, choiVector_norm_sq hu, mul_one] at h1
    have hsq : ‖α‖ ^ 2 = 1 := by
      have h2 : star α * α = ((‖α‖ ^ 2 : ℝ) : ℂ) := by
        rw [Complex.star_def, mul_comm, Complex.mul_conj, Complex.normSq_eq_norm_sq]
      rw [h2] at h1
      exact_mod_cast h1
    nlinarith [norm_nonneg α]
  refine ⟨α, hnorm, ?_⟩
  ext b a
  have hp := congrFun hvec (a, b)
  simp only [choiVector, Pi.smul_apply, smul_eq_mul, Matrix.smul_apply] at hp
  have hpos : Complex.ofReal (Real.sqrt (Fintype.card (Qubits n) : ℝ))⁻¹ ≠ 0 :=
    Complex.ofReal_ne_zero.mpr (inv_ne_zero (ne_of_gt (Real.sqrt_pos.mpr
      (Nat.cast_pos.mpr Fintype.card_pos))))
  have hp' : v b a * Complex.ofReal (Real.sqrt (Fintype.card (Qubits n) : ℝ))⁻¹ =
      (α * u b a) * Complex.ofReal (Real.sqrt (Fintype.card (Qubits n) : ℝ))⁻¹ := by
    rw [hp]; ring
  exact mul_right_cancel₀ hpos hp'

/-! ### Section 5: Ideal Reference-Route Correlation Values -/

lemma trace_pauli_bell (A B : Square Qubit) :
    ((A ⊗ₖ B) * qubitPair.matrix).trace = (1 / 2 : ℂ) * (Aᵀ * B).trace := by
  unfold qubitPair bellState bellVector
  simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, Fintype.sum_prod_type,
    Matrix.kroneckerMap_apply, Matrix.vecMulVec_apply,
    Function.comp_apply, Matrix.transpose_apply]
  have hcard : (Fintype.card Qubit : ℝ) = 2 := by simp [Qubit]
  rw [hcard]
  have hst : star (Complex.ofReal (Real.sqrt 2 : ℝ)⁻¹) = invSqrt2 := by simp [invSqrt2]
  have hsq : Complex.ofReal (Real.sqrt 2 : ℝ)⁻¹ = invSqrt2 := by simp [invSqrt2]
  have hmul : invSqrt2 * invSqrt2 = 1 / 2 := invSqrt2_sq
  dsimp only [Square, Qubit] at *
  simp only [Fin.sum_univ_two, ite_true, ite_false,
    show (0 : Fin 2) ≠ 1 by decide, show (1 : Fin 2) ≠ 0 by decide,
    star_zero, mul_zero, zero_mul, add_zero, zero_add, hsq, invSqrt2_conj]
  calc
    A 0 0 * B 0 0 * (invSqrt2 * invSqrt2) + A 0 1 * B 0 1 * (invSqrt2 * invSqrt2) +
        (A 1 0 * B 1 0 * (invSqrt2 * invSqrt2) + A 1 1 * B 1 1 * (invSqrt2 * invSqrt2))
      = (invSqrt2 * invSqrt2) * (A 0 0 * B 0 0 + A 1 0 * B 1 0 + (A 0 1 * B 0 1 + A 1 1 * B 1 1)) := by
          ring
    _ = 1 / 2 * (A 0 0 * B 0 0 + A 1 0 * B 1 0 + (A 0 1 * B 0 1 + A 1 1 * B 1 1)) := by
          rw [hmul]

lemma ideal_single_site_exp {n : ℕ} (i : Fin n) (x : Fin n → Fin 9) (s_i : Fin 9)
    (hx : x i = s_i) (q : Fin 4) (hq : q ≠ 0) :
    (∑ o : Outcomes n (idealSize n),
      (signBit (o.1 i) * pauliSign (o.2.1 i) q * signBit ((qubitsEquiv n).symm o.2.2 i)) *
        correlations (idealSources n) (idealMeasurements n) (inputState (idealSources n))
          (x, fun _ => 0, prodSetting (fun _ => pauli3Of4 q)) o) =
    ((1 / 2 : ℂ) * ((idealRefObs s_i)ᵀ * pauli q).trace).re := by
  let inp : Square (Qubits n × Qubits n) := inputState (idealSources n)
  have hA : ∀ j (a a' : Qubit),
      (∑ o : Fin 2, ((if j = i then signBit o else (1 : ℝ) : ℝ) : ℂ) *
        ((idealMeasurements n).reference j (x j)).effect o a a') =
      (if j = i then idealRefObs s_i else 1) a a' := by
    intro j a a'
    by_cases hj : j = i
    · subst hj
      simp only [ite_true]
      have ho : (∑ o : Fin 2, (signBit o : ℂ) *
          (projPOVM (idealRefObs (x j)) (idealRefObs_herm _) (idealRefObs_sq _)).effect o a a') =
          idealRefObs (x j) a a' := by
        have h0 := congrFun (congrFun
          (povmObs_projPOVM (idealRefObs (x j)) (idealRefObs_herm _) (idealRefObs_sq _)) a) a'
        simpa [povmObs, Matrix.sum_apply] using h0
      exact ho.trans (congrFun (congrFun (congrArg idealRefObs hx) a) a')
    · simp only [hj, ite_false, Complex.ofReal_one, one_mul]
      have hc := congrFun (congrFun
        (projPOVM (idealRefObs (x j)) (idealRefObs_herm _) (idealRefObs_sq _)).complete a) a'
      simpa [idealMeasurements, Matrix.sum_apply] using hc
  have hB : ∀ b b' : Qubits n,
      (∑ o : Fin (2 ^ n), (signBit ((qubitsEquiv n).symm o i) : ℂ) *
        ((idealMeasurements n).receiver (prodSetting (fun _ => pauli3Of4 q))).effect o b b') =
      (tensorMatrices (fun j => if j = i then pauli q else 1)) b b' := by
    intro b b'
    rw [idealMeasurements_receiver_prod]
    have ho := congrFun (congrFun (povmObs_prodPauliPOVM_single i q hq) b) b'
    simpa [povmObs, Matrix.sum_apply] using ho
  have h := ideal_weighted_correlation inp
    x (prodSetting (fun _ => pauli3Of4 q))
    (fun j a => if j = i then signBit a else 1)
    (fun c => pauliSign (c i) q)
    (fun b => signBit ((qubitsEquiv n).symm b i))
    (fun j => if j = i then idealRefObs s_i else 1)
    (tensorMatrices (fun j => if j = i then pauli q else 1))
    hA hB
  have hlhs_eq :
      (∑ o : Outcomes n (idealSize n),
        (signBit (o.1 i) * pauliSign (o.2.1 i) q * signBit ((qubitsEquiv n).symm o.2.2 i)) *
          correlations (idealSources n) (idealMeasurements n) inp
            (x, fun _ => 0, prodSetting (fun _ => pauli3Of4 q)) o) =
      (∑ o : Outcomes n (idealSize n),
        ((∏ j, if j = i then signBit (o.1 j) else 1) * pauliSign (o.2.1 i) q *
          signBit ((qubitsEquiv n).symm o.2.2 i)) *
          correlations (idealSources n) (idealMeasurements n) inp
            (x, fun _ => 0, prodSetting (fun _ => pauli3Of4 q)) o) := by
    refine Finset.sum_congr rfl fun o _ => ?_
    have hp : (∏ j : Fin n, if j = i then signBit (o.1 j) else (1 : ℝ)) = signBit (o.1 i) := by
      rw [Finset.prod_eq_single i]
      · simp
      · intro j _ hj; simp [hj]
      · intro hm; exact (hm (Finset.mem_univ _)).elim
    rw [hp]
  change (∑ o : Outcomes n (idealSize n),
      (signBit (o.1 i) * pauliSign (o.2.1 i) q * signBit ((qubitsEquiv n).symm o.2.2 i)) *
        correlations (idealSources n) (idealMeasurements n) inp
          (x, fun _ => 0, prodSetting (fun _ => pauli3Of4 q)) o) = _
  rw [hlhs_eq, h]
  have hterm : ∀ c : Fin n → Fin 4,
      pauliSign (c i) q *
        (((1 / (4 : ℂ) ^ n) •
          (tensorMatrices (fun j => if j = i then idealRefObs s_i else 1) ⊗ₖ
            (pauliString c * tensorMatrices (fun j => if j = i then pauli q else 1) * pauliString c)) *
          inp).trace).re =
      (1 / (4 : ℝ) ^ n) * ((1 / 2 : ℂ) * ((idealRefObs s_i)ᵀ * pauli q).trace).re := by
    intro c
    have hconj : pauliString c * tensorMatrices (fun j => if j = i then pauli q else 1) * pauliString c =
        (pauliSign (c i) q : ℂ) • tensorMatrices (fun j => if j = i then pauli q else 1) := by
      unfold pauliString
      rw [tensorMatrices_mul, tensorMatrices_mul]
      ext a b
      simp only [tensorMatrices, Matrix.of_apply, Matrix.smul_apply, smul_eq_mul]
      rw [← Finset.mul_prod_erase Finset.univ _ (Finset.mem_univ i),
        ← Finset.mul_prod_erase Finset.univ (fun j => (if j = i then pauli q else 1) (a j) (b j))
          (Finset.mem_univ i)]
      have hi : (pauli (c i) * pauli q * pauli (c i)) (a i) (b i) =
          (pauliSign (c i) q : ℂ) * pauli q (a i) (b i) := by
        simpa using congrFun (congrFun (pauli_conj_pauli (c i) q) (a i)) (b i)
      simp only [ite_true, hi]
      have hrest : ∏ j ∈ Finset.univ.erase i,
          (pauli (c j) * (if j = i then pauli q else 1) * pauli (c j)) (a j) (b j) =
          ∏ j ∈ Finset.univ.erase i, (if j = i then pauli q else 1) (a j) (b j) := by
        refine Finset.prod_congr rfl fun j hj => ?_
        have hji : j ≠ i := (Finset.mem_erase.mp hj).1
        simp [hji, pauli_sq]
      rw [hrest]; ring
    rw [hconj, kronecker_smul_right', smul_smul, Matrix.smul_mul, Matrix.trace_smul,
      smul_eq_mul]
    have htr : ((tensorMatrices (fun j => if j = i then idealRefObs s_i else 1) ⊗ₖ
          tensorMatrices (fun j => if j = i then pauli q else 1)) * inp).trace =
        (1 / 2 : ℂ) * ((idealRefObs s_i)ᵀ * pauli q).trace := by
      have hinp : inp = tensorBipartite (fun _ => qubitPair.matrix) := rfl
      rw [hinp, tensorBipartite_mul_kronecker]
      rw [Finset.prod_eq_single i]
      · simp only [ite_true]; exact trace_pauli_bell _ _
      · intro j _ hj
        simp only [hj, ite_false, Matrix.one_kronecker_one, Matrix.one_mul, qubitPair.normalized]
      · intro hm; exact (hm (Finset.mem_univ _)).elim
    rw [htr]
    have hsc : (1 / (4 : ℂ) ^ n) * (pauliSign (c i) q : ℂ) =
        (((1 / (4 : ℝ) ^ n) * pauliSign (c i) q : ℝ) : ℂ) := by push_cast; rfl
    rw [hsc, Complex.mul_re, Complex.ofReal_re, Complex.ofReal_im, zero_mul, sub_zero]
    have hpsq := pauliSign_mul_self (c i) q
    calc
      pauliSign (c i) q * (1 / (4 : ℝ) ^ n * pauliSign (c i) q *
          ((1 / 2 : ℂ) * ((idealRefObs s_i)ᵀ * pauli q).trace).re)
        = (1 / (4 : ℝ) ^ n) * (pauliSign (c i) q * pauliSign (c i) q) *
            ((1 / 2 : ℂ) * ((idealRefObs s_i)ᵀ * pauli q).trace).re := by ring
      _ = (1 / (4 : ℝ) ^ n) * ((1 / 2 : ℂ) * ((idealRefObs s_i)ᵀ * pauli q).trace).re := by
          rw [hpsq, mul_one]
  rw [Finset.sum_congr rfl fun c _ => hterm c, Finset.sum_const, Finset.card_univ,
    Fintype.card_fun, Fintype.card_fin, nsmul_eq_mul, Nat.cast_pow, Nat.cast_ofNat]
  rw [Fintype.card_fin]
  have h4 : (4 : ℝ) ^ n ≠ 0 := by positivity
  field_simp [h4]

/-- Exact ideal Bell-pair correlation on `(0, k)` for `k ≠ 0` and `q ∈ {1 (X), 2 (Z), 3 (Y)}`. -/
lemma ideal_bell_pair_exp {n : ℕ} (k : Fin n) (hk : k.val ≠ 0) (q : Fin 4) (hq : q ≠ 0) :
    let z0 : Fin n := ⟨0, Nat.pos_of_ne_zero (fun h => by subst h; exact Fin.elim0 k)⟩
    let wB : Fin (2 ^ n) → ℝ :=
      if q = 1 then fun b => signBit ((qubitsEquiv n).symm b k)
      else if q = 2 then fun b => signBit ((qubitsEquiv n).symm b z0)
      else fun b => -(signBit ((qubitsEquiv n).symm b k) * signBit ((qubitsEquiv n).symm b z0))
    (∑ o : Outcomes n (idealSize n),
      ((signBit (o.1 z0) * signBit (o.1 k)) *
        (pauliSign (o.2.1 z0) q * pauliSign (o.2.1 k) q) * wB o.2.2) *
        correlations (idealSources n) (idealMeasurements n) (inputState (idealSources n))
          (fun _ => refSettingOf4 q, fun _ => 0, bellSetting k) o) = 1 := by
  intro z0 wB
  let inp : Square (Qubits n × Qubits n) := inputState (idealSources n)
  have hzk : z0 ≠ k := fun h => hk (congrArg Fin.val h).symm
  have hA : ∀ j (a a' : Qubit),
      (∑ o : Fin 2, ((if j = z0 ∨ j = k then signBit o else (1 : ℝ) : ℝ) : ℂ) *
        ((idealMeasurements n).reference j (refSettingOf4 q)).effect o a a') =
      (if j = z0 ∨ j = k then pauli q else 1) a a' := by
    intro j a a'
    by_cases hj : j = z0 ∨ j = k
    · simp only [hj, ite_true]
      have ho : (∑ o : Fin 2, (signBit o : ℂ) *
          (projPOVM (idealRefObs (refSettingOf4 q)) (idealRefObs_herm _) (idealRefObs_sq _)).effect o a a') =
          idealRefObs (refSettingOf4 q) a a' := by
        have h0 := congrFun (congrFun
          (povmObs_projPOVM (idealRefObs (refSettingOf4 q)) (idealRefObs_herm _) (idealRefObs_sq _))
          a) a'
        simpa [povmObs, Matrix.sum_apply] using h0
      exact ho.trans (congrFun (congrFun (idealRefObs_of4_ne_zero q hq) a) a')
    · simp only [hj, ite_false, Complex.ofReal_one, one_mul]
      have hc := congrFun (congrFun
        (projPOVM (idealRefObs (refSettingOf4 q)) (idealRefObs_herm _) (idealRefObs_sq _)).complete a) a'
      simpa [idealMeasurements, Matrix.sum_apply] using hc
  have hB : ∀ b b' : Qubits n,
      (∑ o : Fin (2 ^ n), (wB o : ℂ) *
        ((idealMeasurements n).receiver (bellSetting k)).effect o b b') =
      (tensorMatrices (fun j => if j = z0 ∨ j = k then pauli q else 1)) b b' := by
    intro b b'
    rw [idealMeasurements_receiver_bell k hk]
    fin_cases q
    · contradiction
    · have ho := congrFun (congrFun (bellPairPOVM_obs_XX k hk) b) b'
      simpa [wB, povmObs, Matrix.sum_apply] using ho
    · have ho := congrFun (congrFun (bellPairPOVM_obs_ZZ k hk) b) b'
      simpa [wB, povmObs, Matrix.sum_apply] using ho
    · have ho := congrFun (congrFun (bellPairPOVM_obs_YY k hk) b) b'
      simpa [wB, povmObs, Matrix.sum_apply] using ho
  have h := ideal_weighted_correlation inp
    (fun _ => refSettingOf4 q) (bellSetting k)
    (fun j a => if j = z0 ∨ j = k then signBit a else 1)
    (fun c => pauliSign (c z0) q * pauliSign (c k) q)
    wB
    (fun j => if j = z0 ∨ j = k then pauli q else 1)
    (tensorMatrices (fun j => if j = z0 ∨ j = k then pauli q else 1))
    hA hB
  have hprod_f : ∀ a : Fin n → Fin 2,
      (∏ j : Fin n, if j = z0 ∨ j = k then signBit (a j) else (1 : ℝ)) =
      signBit (a z0) * signBit (a k) := by
    intro a
    rw [← Finset.mul_prod_erase Finset.univ _ (Finset.mem_univ z0)]
    have hkm : k ∈ Finset.univ.erase z0 := Finset.mem_erase.mpr ⟨hzk.symm, Finset.mem_univ k⟩
    rw [← Finset.mul_prod_erase _ _ hkm]
    have hrest : ∏ j ∈ (Finset.univ.erase z0).erase k,
        (if j = z0 ∨ j = k then signBit (a j) else (1 : ℝ)) = 1 := by
      refine Finset.prod_eq_one fun j hj => ?_
      have hjk : j ≠ k := (Finset.mem_erase.mp hj).1
      have hj0 : j ≠ z0 := (Finset.mem_erase.mp (Finset.mem_erase.mp hj).2).1
      simp [hj0, hjk]
    rw [hrest, mul_one]; simp
  have hlhs_eq :
      (∑ o : Outcomes n (idealSize n),
        ((signBit (o.1 z0) * signBit (o.1 k)) *
          (pauliSign (o.2.1 z0) q * pauliSign (o.2.1 k) q) * wB o.2.2) *
          correlations (idealSources n) (idealMeasurements n) inp
            (fun _ => refSettingOf4 q, fun _ => 0, bellSetting k) o) =
      (∑ o : Outcomes n (idealSize n),
        ((∏ j, if j = z0 ∨ j = k then signBit (o.1 j) else (1 : ℝ)) *
          (pauliSign (o.2.1 z0) q * pauliSign (o.2.1 k) q) * wB o.2.2) *
          correlations (idealSources n) (idealMeasurements n) inp
            (fun _ => refSettingOf4 q, fun _ => 0, bellSetting k) o) := by
    refine Finset.sum_congr rfl fun o _ => by rw [hprod_f o.1]
  change (∑ o : Outcomes n (idealSize n),
      ((signBit (o.1 z0) * signBit (o.1 k)) *
        (pauliSign (o.2.1 z0) q * pauliSign (o.2.1 k) q) * wB o.2.2) *
        correlations (idealSources n) (idealMeasurements n) inp
          (fun _ => refSettingOf4 q, fun _ => 0, bellSetting k) o) = 1
  rw [hlhs_eq, h]
  have hterm : ∀ c : Fin n → Fin 4,
      (pauliSign (c z0) q * pauliSign (c k) q) *
        (((1 / (4 : ℂ) ^ n) •
          (tensorMatrices (fun j => if j = z0 ∨ j = k then pauli q else 1) ⊗ₖ
            (pauliString c * tensorMatrices (fun j => if j = z0 ∨ j = k then pauli q else 1) *
              pauliString c)) * inp).trace).re =
      (1 / (4 : ℝ) ^ n) := by
    intro c
    have hconj : pauliString c * tensorMatrices (fun j => if j = z0 ∨ j = k then pauli q else 1) *
          pauliString c =
        ((pauliSign (c z0) q * pauliSign (c k) q : ℝ) : ℂ) •
          tensorMatrices (fun j => if j = z0 ∨ j = k then pauli q else 1) := by
      unfold pauliString
      rw [tensorMatrices_mul, tensorMatrices_mul]
      ext a b
      simp only [tensorMatrices, Matrix.of_apply, Matrix.smul_apply, smul_eq_mul, Complex.ofReal_mul]
      rw [← Finset.mul_prod_erase Finset.univ _ (Finset.mem_univ z0),
        ← Finset.mul_prod_erase Finset.univ
          (fun j => (if j = z0 ∨ j = k then pauli q else 1) (a j) (b j)) (Finset.mem_univ z0)]
      have hkm : k ∈ Finset.univ.erase z0 := Finset.mem_erase.mpr ⟨hzk.symm, Finset.mem_univ k⟩
      rw [← Finset.mul_prod_erase _ _ hkm,
        ← Finset.mul_prod_erase (Finset.univ.erase z0)
          (fun j => (if j = z0 ∨ j = k then pauli q else 1) (a j) (b j)) hkm]
      have hz0' : (pauli (c z0) * pauli q * pauli (c z0)) (a z0) (b z0) =
          (pauliSign (c z0) q : ℂ) * pauli q (a z0) (b z0) := by
        simpa using congrFun (congrFun (pauli_conj_pauli (c z0) q) (a z0)) (b z0)
      have hk' : (pauli (c k) * pauli q * pauli (c k)) (a k) (b k) =
          (pauliSign (c k) q : ℂ) * pauli q (a k) (b k) := by
        simpa using congrFun (congrFun (pauli_conj_pauli (c k) q) (a k)) (b k)
      have hrest : ∏ j ∈ (Finset.univ.erase z0).erase k,
          (pauli (c j) * (if j = z0 ∨ j = k then pauli q else 1) * pauli (c j)) (a j) (b j) =
          ∏ j ∈ (Finset.univ.erase z0).erase k,
            (if j = z0 ∨ j = k then pauli q else 1) (a j) (b j) := by
        refine Finset.prod_congr rfl fun j hj => ?_
        have hjk : j ≠ k := (Finset.mem_erase.mp hj).1
        have hj0 : j ≠ z0 := (Finset.mem_erase.mp (Finset.mem_erase.mp hj).2).1
        simp [hj0, hjk, pauli_sq]
      simp only [true_or, or_true, ite_true, hz0', hk', hrest]
      ring
    rw [hconj, kronecker_smul_right', smul_smul, Matrix.smul_mul, Matrix.trace_smul,
      smul_eq_mul]
    have htr : ((tensorMatrices (fun j => if j = z0 ∨ j = k then pauli q else 1) ⊗ₖ
          tensorMatrices (fun j => if j = z0 ∨ j = k then pauli q else 1)) * inp).trace = 1 := by
      have hinp : inp = tensorBipartite (fun _ => qubitPair.matrix) := rfl
      rw [hinp, tensorBipartite_mul_kronecker]
      rw [← Finset.mul_prod_erase Finset.univ _ (Finset.mem_univ z0)]
      have hkm : k ∈ Finset.univ.erase z0 := Finset.mem_erase.mpr ⟨hzk.symm, Finset.mem_univ k⟩
      rw [← Finset.mul_prod_erase _ _ hkm]
      have hrest : ∏ j ∈ (Finset.univ.erase z0).erase k,
          (((if j = z0 ∨ j = k then pauli q else 1) ⊗ₖ
            (if j = z0 ∨ j = k then pauli q else 1)) * qubitPair.matrix).trace = 1 := by
        refine Finset.prod_eq_one fun j hj => ?_
        have hjk : j ≠ k := (Finset.mem_erase.mp hj).1
        have hj0 : j ≠ z0 := (Finset.mem_erase.mp (Finset.mem_erase.mp hj).2).1
        simp [hj0, hjk, Matrix.one_kronecker_one, qubitPair.normalized]
      rw [hrest, mul_one]
      simp only [true_or, or_true, ite_true, trace_pauli_bell, pauli_transpose, Matrix.smul_mul,
        pauli_sq, Matrix.trace_smul, smul_eq_mul]
      have htr1 : (1 : Square Qubit).trace = 2 := by simp [Matrix.trace, Qubit]
      rw [htr1]
      have hsq : (pauliYSign1 q : ℂ) * (pauliYSign1 q : ℂ) = 1 := by
        exact_mod_cast (by simpa [sq] using pauliYSign1_sq q : pauliYSign1 q * pauliYSign1 q = 1)
      calc
        1 / 2 * ((pauliYSign1 q : ℂ) * 2) * (1 / 2 * ((pauliYSign1 q : ℂ) * 2))
            = (pauliYSign1 q : ℂ) * (pauliYSign1 q : ℂ) := by ring
        _ = 1 := hsq
    rw [htr, mul_one]
    have hsc : (1 / (4 : ℂ) ^ n) * ((pauliSign (c z0) q * pauliSign (c k) q : ℝ) : ℂ) =
        (((1 / (4 : ℝ) ^ n) * (pauliSign (c z0) q * pauliSign (c k) q) : ℝ) : ℂ) := by
      push_cast; rfl
    rw [hsc, Complex.ofReal_re]
    have h1 := pauliSign_mul_self (c z0) q
    have h2 := pauliSign_mul_self (c k) q
    calc
      pauliSign (c z0) q * pauliSign (c k) q *
          (1 / (4 : ℝ) ^ n * (pauliSign (c z0) q * pauliSign (c k) q))
        = (1 / (4 : ℝ) ^ n) * (pauliSign (c z0) q * pauliSign (c z0) q) *
            (pauliSign (c k) q * pauliSign (c k) q) := by ring
      _ = 1 / (4 : ℝ) ^ n := by rw [h1, h2]; ring
  rw [Finset.sum_congr rfl fun c _ => hterm c, Finset.sum_const, Finset.card_univ,
    Fintype.card_fun, Fintype.card_fin, nsmul_eq_mul, Nat.cast_pow, Nat.cast_ofNat]
  rw [Fintype.card_fin]
  have h4 : (4 : ℝ) ^ n ≠ 0 := by positivity
  field_simp [h4]

end

end PC002924

/-! ============================================================================
    Module: SwapChannel.lean
    ============================================================================ -/

namespace PC002924

noncomputable section

/-! ### Section 1: Exact Two-Line SWAP Extraction Channel `swapChannel` -/

section SwapChannel

variable {ι : Type} [Fintype ι] [DecidableEq ι]

def swapK0 (Zh : Square ι) : Square ι := (1 / 2 : ℂ) • (1 + Zh)
def swapK1 (Xh Zh : Square ι) : Square ι := Xh * ((1 / 2 : ℂ) • (1 - Zh))

lemma swapK0_herm {Zh : Square ι} (hZh : Zh.IsHermitian) : (swapK0 Zh).IsHermitian := by
  unfold swapK0
  rw [Matrix.IsHermitian, Matrix.conjTranspose_smul, Matrix.conjTranspose_add,
    Matrix.conjTranspose_one, hZh.eq]
  have hst : star (1 / 2 : ℂ) = (1 / 2 : ℂ) := by simp
  rw [hst]

lemma swapK0_mul_K0 {Zh : Square ι} (hZh : Zh.IsHermitian) (hZsq : Zh * Zh = 1) :
    (swapK0 Zh)ᴴ * swapK0 Zh = swapK0 Zh := by
  rw [(swapK0_herm hZh).eq]
  unfold swapK0
  rw [Matrix.smul_mul, Matrix.mul_smul, smul_smul, Matrix.add_mul, Matrix.mul_add,
    Matrix.mul_add, Matrix.one_mul, Matrix.mul_one, hZsq]
  ext i j; simp; ring

lemma swapK1_mul_K1 {Xh Zh : Square ι} (hXh : Xh.IsHermitian) (hXsq : Xh * Xh = 1)
    (hZh : Zh.IsHermitian) (hZsq : Zh * Zh = 1) :
    (swapK1 Xh Zh)ᴴ * swapK1 Xh Zh = (1 / 2 : ℂ) • (1 - Zh) := by
  unfold swapK1
  have hPm_h : ((1 / 2 : ℂ) • (1 - Zh))ᴴ = (1 / 2 : ℂ) • (1 - Zh) := by
    rw [Matrix.conjTranspose_smul, Matrix.conjTranspose_sub, Matrix.conjTranspose_one, hZh.eq]
    have hst : star (1 / 2 : ℂ) = (1 / 2 : ℂ) := by simp
    rw [hst]
  rw [Matrix.conjTranspose_mul, hPm_h, hXh.eq]
  calc
    (1 / 2 : ℂ) • (1 - Zh) * Xh * (Xh * (1 / 2 : ℂ) • (1 - Zh))
        = (1 / 2 : ℂ) • (1 - Zh) * (Xh * Xh) * ((1 / 2 : ℂ) • (1 - Zh)) := by
          simp only [Matrix.mul_assoc]
    _ = (1 / 2 : ℂ) • (1 - Zh) * ((1 / 2 : ℂ) • (1 - Zh)) := by rw [hXsq, Matrix.mul_one]
    _ = (1 / 2 : ℂ) • (1 - Zh) := by
          rw [Matrix.smul_mul, Matrix.mul_smul, smul_smul, Matrix.sub_mul, Matrix.mul_sub,
            Matrix.mul_sub, Matrix.one_mul, Matrix.mul_one, hZsq]
          ext i j; simp; ring

def swapChannel (Xh Zh : Square ι) (hXh : Xh.IsHermitian) (hXsq : Xh * Xh = 1)
    (hZh : Zh.IsHermitian) (hZsq : Zh * Zh = 1) : Channel ι Qubit where
  count := Fintype.card ι
  kraus j := Matrix.of fun q a =>
    if q = 0 then swapK0 Zh ((Fintype.equivFin ι).symm j) a
    else swapK1 Xh Zh ((Fintype.equivFin ι).symm j) a
  complete := by
    have hsum :
        (∑ j : Fin (Fintype.card ι),
          (Matrix.of fun (q : Qubit) (a : ι) =>
            if q = 0 then swapK0 Zh ((Fintype.equivFin ι).symm j) a
            else swapK1 Xh Zh ((Fintype.equivFin ι).symm j) a)ᴴ *
          Matrix.of fun (q : Qubit) (a : ι) =>
            if q = 0 then swapK0 Zh ((Fintype.equivFin ι).symm j) a
            else swapK1 Xh Zh ((Fintype.equivFin ι).symm j) a) =
        (swapK0 Zh)ᴴ * swapK0 Zh + (swapK1 Xh Zh)ᴴ * swapK1 Xh Zh := by
      ext a b
      simp only [Matrix.sum_apply, Matrix.add_apply, Matrix.mul_apply, Matrix.conjTranspose_apply,
        Matrix.of_apply, Fin.sum_univ_two, ite_true, show (1 : Qubit) ≠ 0 by decide, ite_false]
      rw [Finset.sum_add_distrib]
      congr 1 <;> exact Fintype.sum_equiv (Fintype.equivFin ι).symm _ _ (fun _ => rfl)
    rw [hsum, swapK0_mul_K0 hZh hZsq, swapK1_mul_K1 hXh hXsq hZh hZsq]
    unfold swapK0
    ext i j; simp; ring

lemma channelDual_swap_apply (Xh Zh : Square ι) (hXh : Xh.IsHermitian) (hXsq : Xh * Xh = 1)
    (hZh : Zh.IsHermitian) (hZsq : Zh * Zh = 1) (M : Square Qubit) :
    channelDual (swapChannel Xh Zh hXh hXsq hZh hZsq) M =
      M 0 0 • ((swapK0 Zh)ᴴ * swapK0 Zh) +
      M 0 1 • ((swapK0 Zh)ᴴ * swapK1 Xh Zh) +
      M 1 0 • ((swapK1 Xh Zh)ᴴ * swapK0 Zh) +
      M 1 1 • ((swapK1 Xh Zh)ᴴ * swapK1 Xh Zh) := by
  ext a b
  unfold channelDual krausDual swapChannel
  simp only [Matrix.sum_apply, Matrix.add_apply, Matrix.smul_apply, smul_eq_mul, Matrix.mul_apply,
    Matrix.conjTranspose_apply, Matrix.of_apply, Fin.sum_univ_two, ite_true,
    show (1 : Qubit) ≠ 0 by decide, ite_false]
  have hsum :
      (∑ j : Fin (Fintype.card ι),
        ((star (swapK0 Zh ((Fintype.equivFin ι).symm j) a) * M 0 0 +
            star (swapK1 Xh Zh ((Fintype.equivFin ι).symm j) a) * M 1 0) *
          swapK0 Zh ((Fintype.equivFin ι).symm j) b +
        (star (swapK0 Zh ((Fintype.equivFin ι).symm j) a) * M 0 1 +
            star (swapK1 Xh Zh ((Fintype.equivFin ι).symm j) a) * M 1 1) *
          swapK1 Xh Zh ((Fintype.equivFin ι).symm j) b)) =
      ∑ r : ι,
        ((star (swapK0 Zh r a) * M 0 0 + star (swapK1 Xh Zh r a) * M 1 0) * swapK0 Zh r b +
        (star (swapK0 Zh r a) * M 0 1 + star (swapK1 Xh Zh r a) * M 1 1) * swapK1 Xh Zh r b) :=
    Fintype.sum_equiv (Fintype.equivFin ι).symm _ _ (fun _ => rfl)
  rw [hsum]
  have hexp : ∀ r : ι,
      ((star (swapK0 Zh r a) * M 0 0 + star (swapK1 Xh Zh r a) * M 1 0) * swapK0 Zh r b +
        (star (swapK0 Zh r a) * M 0 1 + star (swapK1 Xh Zh r a) * M 1 1) * swapK1 Xh Zh r b) =
      M 0 0 * (star (swapK0 Zh r a) * swapK0 Zh r b) +
      M 0 1 * (star (swapK0 Zh r a) * swapK1 Xh Zh r b) +
      M 1 0 * (star (swapK1 Xh Zh r a) * swapK0 Zh r b) +
      M 1 1 * (star (swapK1 Xh Zh r a) * swapK1 Xh Zh r b) := fun r => by ring
  simp_rw [hexp, Finset.sum_add_distrib, ← Finset.mul_sum]

lemma channelDual_swap_I (Xh Zh : Square ι) (hXh : Xh.IsHermitian) (hXsq : Xh * Xh = 1)
    (hZh : Zh.IsHermitian) (hZsq : Zh * Zh = 1) :
    channelDual (swapChannel Xh Zh hXh hXsq hZh hZsq) (pauli 0) = 1 :=
  channelDual_one _

lemma channelDual_swap_Z (Xh Zh : Square ι) (hXh : Xh.IsHermitian) (hXsq : Xh * Xh = 1)
    (hZh : Zh.IsHermitian) (hZsq : Zh * Zh = 1) :
    channelDual (swapChannel Xh Zh hXh hXsq hZh hZsq) (pauli 2) = Zh := by
  rw [channelDual_swap_apply, swapK0_mul_K0 hZh hZsq, swapK1_mul_K1 hXh hXsq hZh hZsq]
  simp only [pauli, Matrix.of_apply, Matrix.cons_val', Matrix.cons_val_zero, Matrix.cons_val_one,
    Matrix.head_cons, one_smul, zero_smul, neg_smul, add_zero, zero_add]
  unfold swapK0
  ext i j; simp; ring

lemma channelDual_swap_X (Xh Zh : Square ι) (hXh : Xh.IsHermitian) (hXsq : Xh * Xh = 1)
    (hZh : Zh.IsHermitian) (hZsq : Zh * Zh = 1) :
    channelDual (swapChannel Xh Zh hXh hXsq hZh hZsq) (pauli 1) =
      Xh - (1 / 2 : ℂ) • ((Xh * Zh + Zh * Xh) * Zh) := by
  rw [channelDual_swap_apply]
  simp only [pauli, Matrix.of_apply, Matrix.cons_val', Matrix.cons_val_zero, Matrix.cons_val_one,
    Matrix.head_cons, one_smul, zero_smul, add_zero, zero_add]
  have h01 : (swapK0 Zh)ᴴ * swapK1 Xh Zh = (1 / 4 : ℂ) • ((1 + Zh) * Xh * (1 - Zh)) := by
    rw [(swapK0_herm hZh).eq]
    unfold swapK0 swapK1
    rw [Matrix.mul_smul, Matrix.smul_mul, Matrix.mul_smul, smul_smul, Matrix.mul_assoc]
    norm_num
  have h10 : (swapK1 Xh Zh)ᴴ * swapK0 Zh = (1 / 4 : ℂ) • ((1 - Zh) * Xh * (1 + Zh)) := by
    unfold swapK0 swapK1
    have hPm_h : ((1 / 2 : ℂ) • (1 - Zh))ᴴ = (1 / 2 : ℂ) • (1 - Zh) := by
      rw [Matrix.conjTranspose_smul, Matrix.conjTranspose_sub, Matrix.conjTranspose_one, hZh.eq]
      have hst : star (1 / 2 : ℂ) = (1 / 2 : ℂ) := by simp
      rw [hst]
    rw [Matrix.conjTranspose_mul, hPm_h, hXh.eq, Matrix.smul_mul, Matrix.mul_smul,
      Matrix.smul_mul, smul_smul, Matrix.mul_assoc]
    norm_num
  rw [h01, h10]
  have h1 : (1 + Zh) * Xh * (1 - Zh) = Xh - Xh * Zh + Zh * Xh - Zh * Xh * Zh := by
    simp only [Matrix.add_mul, Matrix.mul_sub, Matrix.one_mul, Matrix.mul_one, Matrix.mul_assoc]
    abel
  have h2 : (1 - Zh) * Xh * (1 + Zh) = Xh + Xh * Zh - Zh * Xh - Zh * Xh * Zh := by
    simp only [Matrix.sub_mul, Matrix.mul_add, Matrix.one_mul, Matrix.mul_one, Matrix.mul_assoc]
    abel
  have h3 : (Xh * Zh + Zh * Xh) * Zh = Xh + Zh * Xh * Zh := by
    rw [Matrix.add_mul, Matrix.mul_assoc, hZsq, Matrix.mul_one]
  rw [h1, h2, h3]
  ext i j; simp; ring

lemma channelDual_swap_X_sub_sq (Xh Zh : Square ι) (hXh : Xh.IsHermitian) (hXsq : Xh * Xh = 1)
    (hZh : Zh.IsHermitian) (hZsq : Zh * Zh = 1) :
    (channelDual (swapChannel Xh Zh hXh hXsq hZh hZsq) (pauli 1) - Xh) *
      (channelDual (swapChannel Xh Zh hXh hXsq hZh hZsq) (pauli 1) - Xh) =
    (1 / 4 : ℂ) • ((Xh * Zh + Zh * Xh) * (Xh * Zh + Zh * Xh)) := by
  rw [channelDual_swap_X]
  have hsub : Xh - (1 / 2 : ℂ) • ((Xh * Zh + Zh * Xh) * Zh) - Xh =
      (-(1 / 2 : ℂ)) • ((Xh * Zh + Zh * Xh) * Zh) := by
    ext i j; simp
  rw [hsub, Matrix.smul_mul, Matrix.mul_smul, smul_smul]
  have hcomm : Zh * (Xh * Zh + Zh * Xh) = (Xh * Zh + Zh * Xh) * Zh := by
    rw [Matrix.mul_add, Matrix.add_mul, ← Matrix.mul_assoc Zh Zh Xh, hZsq, Matrix.one_mul,
      Matrix.mul_assoc Xh Zh Zh, hZsq, Matrix.mul_one, add_comm, Matrix.mul_assoc]
  have hmul : (Xh * Zh + Zh * Xh) * Zh * ((Xh * Zh + Zh * Xh) * Zh) =
      (Xh * Zh + Zh * Xh) * (Xh * Zh + Zh * Xh) := by
    calc
      (Xh * Zh + Zh * Xh) * Zh * ((Xh * Zh + Zh * Xh) * Zh)
          = (Xh * Zh + Zh * Xh) * (Zh * (Xh * Zh + Zh * Xh)) * Zh := by simp only [Matrix.mul_assoc]
      _ = (Xh * Zh + Zh * Xh) * ((Xh * Zh + Zh * Xh) * Zh) * Zh := by rw [hcomm]
      _ = (Xh * Zh + Zh * Xh) * (Xh * Zh + Zh * Xh) * (Zh * Zh) := by simp only [Matrix.mul_assoc]
      _ = (Xh * Zh + Zh * Xh) * (Xh * Zh + Zh * Xh) := by rw [hZsq, Matrix.mul_one]
  rw [hmul]
  congr 1; ring

lemma channelDual_swap_Y (Xh Zh : Square ι) (hXh : Xh.IsHermitian) (hXsq : Xh * Xh = 1)
    (hZh : Zh.IsHermitian) (hZsq : Zh * Zh = 1) :
    channelDual (swapChannel Xh Zh hXh hXsq hZh hZsq) (pauli 3) =
      (Complex.I / 2) • (Xh * Zh - Zh * Xh) := by
  rw [channelDual_swap_apply]
  simp only [pauli, Matrix.of_apply, Matrix.cons_val', Matrix.cons_val_zero, Matrix.cons_val_one,
    Matrix.head_cons, zero_smul, add_zero, zero_add]
  have h01 : (swapK0 Zh)ᴴ * swapK1 Xh Zh = (1 / 4 : ℂ) • ((1 + Zh) * Xh * (1 - Zh)) := by
    rw [(swapK0_herm hZh).eq]
    unfold swapK0 swapK1
    rw [Matrix.mul_smul, Matrix.smul_mul, Matrix.mul_smul, smul_smul, Matrix.mul_assoc]
    norm_num
  have h10 : (swapK1 Xh Zh)ᴴ * swapK0 Zh = (1 / 4 : ℂ) • ((1 - Zh) * Xh * (1 + Zh)) := by
    unfold swapK0 swapK1
    have hPm_h : ((1 / 2 : ℂ) • (1 - Zh))ᴴ = (1 / 2 : ℂ) • (1 - Zh) := by
      rw [Matrix.conjTranspose_smul, Matrix.conjTranspose_sub, Matrix.conjTranspose_one, hZh.eq]
      have hst : star (1 / 2 : ℂ) = (1 / 2 : ℂ) := by simp
      rw [hst]
    rw [Matrix.conjTranspose_mul, hPm_h, hXh.eq, Matrix.smul_mul, Matrix.mul_smul,
      Matrix.smul_mul, smul_smul, Matrix.mul_assoc]
    norm_num
  rw [h01, h10]
  have h1 : (1 + Zh) * Xh * (1 - Zh) = Xh - Xh * Zh + Zh * Xh - Zh * Xh * Zh := by
    simp only [Matrix.add_mul, Matrix.mul_sub, Matrix.one_mul, Matrix.mul_one, Matrix.mul_assoc]
    abel
  have h2 : (1 - Zh) * Xh * (1 + Zh) = Xh + Xh * Zh - Zh * Xh - Zh * Xh * Zh := by
    simp only [Matrix.sub_mul, Matrix.mul_add, Matrix.one_mul, Matrix.mul_one, Matrix.mul_assoc]
    abel
  rw [h1, h2]
  ext i j; simp; ring

lemma swap_ZX_eq (Xh Zh : Square ι) (hXh : Xh.IsHermitian) (hXsq : Xh * Xh = 1)
    (hZh : Zh.IsHermitian) (hZsq : Zh * Zh = 1) :
    Zh * Xh =
      Complex.I • channelDual (swapChannel Xh Zh hXh hXsq hZh hZsq) (pauli 3) +
        (1 / 2 : ℂ) • (Xh * Zh + Zh * Xh) := by
  rw [channelDual_swap_Y, smul_smul]
  have hI : Complex.I * (Complex.I / 2) = -(1 / 2 : ℂ) := by
    have : Complex.I * Complex.I = -1 := Complex.I_mul_I
    calc
      Complex.I * (Complex.I / 2) = (Complex.I * Complex.I) / 2 := by ring
      _ = -(1 / 2 : ℂ) := by rw [this]; ring
  rw [hI]
  ext i j; simp; ring

end SwapChannel

/-! ### Section 2: Convex Marginal Repair & Choi-to-Channel for `maps.encode` -/

section ChoiRepair

variable {α : Type} [Fintype α] [DecidableEq α]

lemma qubit_bloch_decomp (μ : Square Qubit) (hμ : μ.IsHermitian) (htr : μ.trace = 1) :
    μ = (1 / 2 : ℂ) • (1 +
      ((pauli 1 * μ).trace.re : ℂ) • pauli 1 +
      ((pauli 2 * μ).trace.re : ℂ) • pauli 2 +
      ((pauli 3 * μ).trace.re : ℂ) • pauli 3) := by
  have h00_im : (μ 0 0).im = 0 := by
    have h := congrFun (congrFun hμ.eq 0) 0
    have := congrArg Complex.im h
    simp [Matrix.conjTranspose_apply] at this; linarith
  have h11_im : (μ 1 1).im = 0 := by
    have h := congrFun (congrFun hμ.eq 1) 1
    have := congrArg Complex.im h
    simp [Matrix.conjTranspose_apply] at this; linarith
  have h10 : μ 1 0 = star (μ 0 1) := by
    have h := congrFun (congrFun hμ.eq 1) 0
    simpa [Matrix.conjTranspose_apply] using h.symm
  have htr_re : (μ 0 0).re + (μ 1 1).re = 1 := by
    have := congrArg Complex.re htr
    simpa [Matrix.trace, Matrix.diag, Fin.sum_univ_two] using this
  have hX : (pauli 1 * μ).trace.re = 2 * (μ 0 1).re := by
    simp [Matrix.trace, Matrix.diag, Matrix.mul_apply, Fin.sum_univ_two, pauli, h10]
    ring
  have hZ : (pauli 2 * μ).trace.re = (μ 0 0).re - (μ 1 1).re := by
    simp [Matrix.trace, Matrix.diag, Matrix.mul_apply, Fin.sum_univ_two, pauli]
    ring
  have hY : (pauli 3 * μ).trace.re = -2 * (μ 0 1).im := by
    simp [Matrix.trace, Matrix.diag, Matrix.mul_apply, Fin.sum_univ_two, pauli, h10]
    ring
  rw [hX, hZ, hY]
  ext i j
  fin_cases i <;> fin_cases j
  · apply Complex.ext
    · simp [pauli]; linarith
    · simp [pauli, h00_im]
  · apply Complex.ext
    · simp [pauli]
    · simp [pauli]
  · change μ 1 0 = _
    rw [h10]
    apply Complex.ext
    · simp [pauli]
    · simp [pauli]
  · apply Complex.ext
    · simp [pauli]; linarith
    · simp [pauli, h11_im]

def blochRadius (μ : Square Qubit) : ℝ :=
  Real.sqrt (((pauli 1 * μ).trace.re) ^ 2 + ((pauli 2 * μ).trace.re) ^ 2 +
    ((pauli 3 * μ).trace.re) ^ 2)

lemma blochRadius_nonneg (μ : Square Qubit) : 0 ≤ blochRadius μ :=
  Real.sqrt_nonneg _

lemma blochRadius_le_sum_abs (μ : Square Qubit) :
    blochRadius μ ≤
      |(pauli 1 * μ).trace.re| + |(pauli 2 * μ).trace.re| + |(pauli 3 * μ).trace.re| := by
  set a := (pauli 1 * μ).trace.re
  set b := (pauli 2 * μ).trace.re
  set c := (pauli 3 * μ).trace.re
  have hsq : a ^ 2 + b ^ 2 + c ^ 2 ≤ (|a| + |b| + |c|) ^ 2 := by
    have ha := sq_abs a; have hb := sq_abs b; have hc := sq_abs c
    have ha0 := abs_nonneg a; have hb0 := abs_nonneg b; have hc0 := abs_nonneg c
    nlinarith
  have hnn : 0 ≤ |a| + |b| + |c| := by positivity
  calc
    Real.sqrt (a ^ 2 + b ^ 2 + c ^ 2) ≤ Real.sqrt ((|a| + |b| + |c|) ^ 2) :=
      Real.sqrt_le_sqrt hsq
    _ = |a| + |b| + |c| := Real.sqrt_sq hnn

lemma qubit_repair_diff_posSemidef (μ : Square Qubit) (hμ : μ.IsHermitian) (htr : μ.trace = 1) :
    let r := blochRadius μ
    let p : ℝ := 1 / (1 + r)
    ((1 / 2 : ℂ) • (1 : Square Qubit) - (p : ℂ) • μ).PosSemidef := by
  intro r p
  set aX := (pauli 1 * μ).trace.re
  set aZ := (pauli 2 * μ).trace.re
  set aY := (pauli 3 * μ).trace.re
  set H : Square Qubit := (aX : ℂ) • pauli 1 + (aZ : ℂ) • pauli 2 + (aY : ℂ) • pauli 3
  have hr0 : 0 ≤ r := blochRadius_nonneg μ
  have h1r : 0 < 1 + r := by linarith
  have hH_herm : H.IsHermitian := by
    dsimp only [H]
    rw [Matrix.IsHermitian, Matrix.conjTranspose_add, Matrix.conjTranspose_add,
      Matrix.conjTranspose_smul, Matrix.conjTranspose_smul, Matrix.conjTranspose_smul,
      (pauli_herm 1).eq, (pauli_herm 2).eq, (pauli_herm 3).eq]
    simp
  have hH_sq : H * H = ((r ^ 2 : ℝ) : ℂ) • (1 : Square Qubit) := by
    have hr2 : r ^ 2 = aX ^ 2 + aZ ^ 2 + aY ^ 2 := by
      dsimp only [r, blochRadius]
      exact Real.sq_sqrt (by positivity)
    rw [hr2]
    ext i j
    fin_cases i <;> fin_cases j <;>
      (simp [H, pauli, Matrix.mul_apply, Fin.sum_univ_two]; ring_nf; try simp [Complex.I_sq])
  have hdiff : (1 / 2 : ℂ) • (1 : Square Qubit) - (p : ℂ) • μ =
      ((1 / (2 * (1 + r)) : ℝ) : ℂ) • ((r : ℂ) • (1 : Square Qubit) - H) := by
    conv_lhs => rw [qubit_bloch_decomp μ hμ htr]
    have h1r' : (1 : ℂ) + (r : ℂ) ≠ 0 := by exact_mod_cast (ne_of_gt h1r)
    ext i j
    simp only [H, p, Matrix.sub_apply, Matrix.smul_apply, Matrix.add_apply, smul_eq_mul,
      Complex.ofReal_div, Complex.ofReal_one, Complex.ofReal_mul, Complex.ofReal_add,
      Complex.ofReal_ofNat]
    field_simp [h1r']
    ring
  rw [hdiff]
  apply Matrix.PosSemidef.smul _ (complex_ofReal_nonneg (by positivity : (0 : ℝ) ≤ 1 / (2 * (1 + r))))
  by_cases hr_zero : r = 0
  · have hH0 : H = 0 := by
      have hr2 : aX ^ 2 + aZ ^ 2 + aY ^ 2 = 0 := by
        have : r ^ 2 = aX ^ 2 + aZ ^ 2 + aY ^ 2 := by
          dsimp only [r, blochRadius]; exact Real.sq_sqrt (by positivity)
        rw [hr_zero] at this; linarith
      have haX : aX = 0 := by nlinarith
      have haZ : aZ = 0 := by nlinarith
      have haY : aY = 0 := by nlinarith
      simp [H, haX, haZ, haY]
    rw [hr_zero, hH0]; simp [Matrix.PosSemidef.zero]
  · have hr_pos : 0 < r := lt_of_le_of_ne hr0 (Ne.symm hr_zero)
    set M : Square Qubit := (r : ℂ) • (1 : Square Qubit) - H
    have hM_h : Mᴴ = M := by
      dsimp only [M]
      rw [Matrix.conjTranspose_sub, Matrix.conjTranspose_smul, Matrix.conjTranspose_one, hH_herm.eq]
      simp
    have hM_sq : Mᴴ * M = ((2 * r : ℝ) : ℂ) • M := by
      rw [hM_h]
      dsimp only [M]
      rw [Matrix.sub_mul, Matrix.mul_sub, Matrix.mul_sub, Matrix.smul_mul, Matrix.mul_smul,
        Matrix.smul_mul, Matrix.mul_smul, Matrix.one_mul, Matrix.mul_one, smul_smul, hH_sq]
      ext i j; simp; ring
    have hMeq : M = ((1 / (2 * r) : ℝ) : ℂ) • (Mᴴ * M) := by
      rw [hM_sq, smul_smul]
      have h1 : ((1 / (2 * r) : ℝ) : ℂ) * ((2 * r : ℝ) : ℂ) = 1 := by
        exact_mod_cast (by field_simp [show (2 * r : ℝ) ≠ 0 by linarith] : (1 / (2 * r)) * (2 * r) = 1)
      rw [h1, one_smul]
    rw [hMeq]
    exact (Matrix.posSemidef_conjTranspose_mul_self M).smul
      (complex_ofReal_nonneg (by positivity : (0 : ℝ) ≤ 1 / (2 * r)))

def pureBasisState (q0 : α) : Square α :=
  Matrix.vecMulVec (fun q => if q = q0 then (1 : ℂ) else 0)
    (star ∘ fun q => if q = q0 then (1 : ℂ) else 0)

lemma pureBasisState_posSemidef (q0 : α) : (pureBasisState q0).PosSemidef :=
  Matrix.posSemidef_vecMulVec_self_star _

lemma pureBasisState_trace (q0 : α) : (pureBasisState q0).trace = 1 := by
  simp [pureBasisState, Matrix.trace_vecMulVec, dotProduct]

/-- Convexly repaired Choi matrix with EXACT left marginal `(1/2) • 1`. -/
def repairedChoi (q0 : α) (η : Square (Qubit × α)) : Square (Qubit × α) :=
  let μ := partialTraceRight η
  let p : ℝ := 1 / (1 + blochRadius μ)
  (p : ℂ) • η + (((1 / 2 : ℂ) • (1 : Square Qubit) - (p : ℂ) • μ) ⊗ₖ pureBasisState q0)

lemma repairedChoi_posSemidef (q0 : α) {η : Square (Qubit × α)} (hη : η.PosSemidef)
    (hη_tr : η.trace = 1) : (repairedChoi q0 η).PosSemidef := by
  unfold repairedChoi
  set μ := partialTraceRight η
  have hμ_pos : μ.PosSemidef := partialTraceRight_posSemidef hη
  have hμ_tr : μ.trace = 1 := by rw [trace_partialTraceRight, hη_tr]
  have hp0 : 0 ≤ 1 / (1 + blochRadius μ) := by
    have := blochRadius_nonneg μ; positivity
  exact (hη.smul (complex_ofReal_nonneg hp0)).add
    ((qubit_repair_diff_posSemidef μ hμ_pos.isHermitian hμ_tr).kronecker (pureBasisState_posSemidef q0))

lemma repairedChoi_marginal (q0 : α) (η : Square (Qubit × α)) :
    partialTraceRight (repairedChoi q0 η) = (1 / 2 : ℂ) • (1 : Square Qubit) := by
  ext a a'
  unfold repairedChoi partialTraceRight
  simp only [Matrix.of_apply, Matrix.add_apply, Matrix.smul_apply, Matrix.kroneckerMap_apply,
    smul_eq_mul, Finset.sum_add_distrib, ← Finset.mul_sum]
  have htr : ∑ b : α, pureBasisState q0 b b = 1 := by
    simpa [Matrix.trace, Matrix.diag] using pureBasisState_trace q0
  rw [htr, mul_one]
  simp only [Matrix.sub_apply, Matrix.smul_apply, smul_eq_mul, Matrix.of_apply]
  ring

lemma repairedChoi_trace (q0 : α) (η : Square (Qubit × α)) :
    (repairedChoi q0 η).trace = 1 := by
  rw [← trace_partialTraceRight, repairedChoi_marginal]
  simp [Matrix.trace, Matrix.diag]

lemma repairedChoi_traceDistance (q0 : α) {η : Square (Qubit × α)} (hη : η.PosSemidef)
    (hη_tr : η.trace = 1) :
    TraceDistanceAtMost (repairedChoi q0 η) η (blochRadius (partialTraceRight η)) := by
  set μ := partialTraceRight η
  set r := blochRadius μ
  set p : ℝ := 1 / (1 + r)
  have hr0 : 0 ≤ r := blochRadius_nonneg μ
  have h1r : 0 < 1 + r := by linarith
  have hp0 : 0 ≤ p := by positivity
  have hp1 : p ≤ 1 := by
    dsimp only [p]
    rw [div_le_one h1r]; linarith
  by_cases hr_zero : r = 0
  · have hp_one : p = 1 := by simp [p, hr_zero]
    have hΔ0 : (1 / 2 : ℂ) • (1 : Square Qubit) - (p : ℂ) • μ = 0 := by
      have hμ_pos := partialTraceRight_posSemidef hη
      have hμ_tr : μ.trace = 1 := by rw [trace_partialTraceRight, hη_tr]
      have htrΔ : ((1 / 2 : ℂ) • (1 : Square Qubit) - (p : ℂ) • μ).trace = 0 := by
        rw [Matrix.trace_sub, Matrix.trace_smul, Matrix.trace_smul, hμ_tr, hp_one]
        simp [Matrix.trace, Matrix.diag, Fin.sum_univ_two]
      exact (qubit_repair_diff_posSemidef μ hμ_pos.isHermitian hμ_tr).trace_eq_zero_iff.mp htrΔ
    have heq : repairedChoi q0 η = η := by
      unfold repairedChoi
      change (p : ℂ) • η + (((1 / 2 : ℂ) • (1 : Square Qubit) - (p : ℂ) • μ) ⊗ₖ pureBasisState q0) = η
      rw [hΔ0, hp_one, Complex.ofReal_one, one_smul, Matrix.zero_kronecker, add_zero]
    rw [heq, hr_zero]
    intro E _ _; simp
  · have hr_pos : 0 < r := lt_of_le_of_ne hr0 (Ne.symm hr_zero)
    have h1mp : 0 < 1 - p := by
      have : 1 - p = r / (1 + r) := by dsimp only [p]; field_simp [ne_of_gt h1r]; ring
      rw [this]; positivity
    have hμ_pos := partialTraceRight_posSemidef hη
    have hμ_tr : μ.trace = 1 := by rw [trace_partialTraceRight, hη_tr]
    set Δ := (1 / 2 : ℂ) • (1 : Square Qubit) - (p : ℂ) • μ
    have hΔ_pos : Δ.PosSemidef := qubit_repair_diff_posSemidef μ hμ_pos.isHermitian hμ_tr
    have hΔ_tr : Δ.trace = ((1 - p : ℝ) : ℂ) := by
      dsimp only [Δ]
      rw [Matrix.trace_sub, Matrix.trace_smul, Matrix.trace_smul, hμ_tr]
      simp [Matrix.trace, Matrix.diag]
    set τ : Square (Qubit × α) := (((1 - p)⁻¹ : ℝ) : ℂ) • (Δ ⊗ₖ pureBasisState q0)
    have hτ_pos : τ.PosSemidef :=
      (hΔ_pos.kronecker (pureBasisState_posSemidef q0)).smul
        (complex_ofReal_nonneg (by positivity))
    have hτ_tr : τ.trace = 1 := by
      dsimp only [τ]
      rw [Matrix.trace_smul, Matrix.trace_kronecker, hΔ_tr, pureBasisState_trace, mul_one, smul_eq_mul]
      exact_mod_cast (inv_mul_cancel₀ (ne_of_gt h1mp))
    have hconv : repairedChoi q0 η = (p : ℂ) • η + ((1 - p : ℝ) : ℂ) • τ := by
      unfold repairedChoi
      change (p : ℂ) • η + (Δ ⊗ₖ pureBasisState q0) = (p : ℂ) • η + ((1 - p : ℝ) : ℂ) • τ
      congr 1
      dsimp only [τ]
      rw [smul_smul]
      have h1 : ((1 - p : ℝ) : ℂ) * (((1 - p)⁻¹ : ℝ) : ℂ) = 1 := by
        exact_mod_cast (mul_inv_cancel₀ (ne_of_gt h1mp))
      rw [h1, one_smul]
    have htd := traceDistanceAtMost_of_convex hη hη_tr hτ_pos hτ_tr hp0 hp1
    rw [← hconv] at htd
    intro E hE h1E
    have hle : 1 - p ≤ r := by
      have : 1 - p = r / (1 + r) := by dsimp only [p]; field_simp [ne_of_gt h1r]; ring
      rw [this, div_le_iff₀ h1r]
      nlinarith
    exact le_trans (htd E hE h1E) hle

/-- Convert any Choi state `C` on `Qubit × α` with `C ≥ 0` and `Tr_α(C) = (1/2) • 1`
    into a CPTP `Channel Qubit α` whose Choi state is identically `C`. -/
def choiToChannel (C : Square (Qubit × α)) (hC : C.PosSemidef)
    (hmarg : partialTraceRight C = (1 / 2 : ℂ) • (1 : Square Qubit)) : Channel Qubit α where
  count := Fintype.card (Qubit × α)
  kraus k := Matrix.of fun q a =>
    (Real.sqrt 2 : ℂ) * psdSqrt hC (a, q) ((Fintype.equivFin (Qubit × α)).symm k)
  complete := by
    ext a a'
    simp only [Matrix.sum_apply, Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.of_apply]
    have hsum :
        (∑ k : Fin (Fintype.card (Qubit × α)), ∑ q : α,
          star ((Real.sqrt 2 : ℂ) * psdSqrt hC (a, q) ((Fintype.equivFin (Qubit × α)).symm k)) *
            ((Real.sqrt 2 : ℂ) * psdSqrt hC (a', q) ((Fintype.equivFin (Qubit × α)).symm k))) =
        ∑ k : Qubit × α, ∑ q : α,
          star ((Real.sqrt 2 : ℂ) * psdSqrt hC (a, q) k) *
            ((Real.sqrt 2 : ℂ) * psdSqrt hC (a', q) k) :=
      Fintype.sum_equiv (Fintype.equivFin (Qubit × α)).symm _ _ (fun _ => rfl)
    rw [hsum]
    have hsqrt2 : star (Real.sqrt 2 : ℂ) * (Real.sqrt 2 : ℂ) = 2 := by
      have h : Real.sqrt 2 * Real.sqrt 2 = 2 := Real.mul_self_sqrt (by norm_num)
      have hst : star (Real.sqrt 2 : ℂ) = (Real.sqrt 2 : ℂ) := by simp
      rw [hst]; exact_mod_cast h
    have hrearr :
        (∑ k : Qubit × α, ∑ q : α,
          star ((Real.sqrt 2 : ℂ) * psdSqrt hC (a, q) k) *
            ((Real.sqrt 2 : ℂ) * psdSqrt hC (a', q) k)) =
        (2 : ℂ) * ∑ q : α, C (a', q) (a, q) := by
      rw [Finset.sum_comm, Finset.mul_sum]
      refine Finset.sum_congr rfl fun q _ => ?_
      have hC_entry : C (a', q) (a, q) = ∑ k : Qubit × α, psdSqrt hC (a', q) k * star (psdSqrt hC (a, q) k) := by
        have hsq : (psdSqrt hC * (psdSqrt hC)ᴴ) (a', q) (a, q) = C (a', q) (a, q) := by
          rw [(psdSqrt_herm hC).eq, psdSqrt_mul_self hC]
        simpa [Matrix.mul_apply, Matrix.conjTranspose_apply] using hsq.symm
      rw [hC_entry, Finset.mul_sum]
      refine Finset.sum_congr rfl fun k _ => ?_
      rw [star_mul']
      calc
        star (Real.sqrt 2 : ℂ) * star (psdSqrt hC (a, q) k) *
            ((Real.sqrt 2 : ℂ) * psdSqrt hC (a', q) k)
          = (star (Real.sqrt 2 : ℂ) * (Real.sqrt 2 : ℂ)) *
              (psdSqrt hC (a', q) k * star (psdSqrt hC (a, q) k)) := by ring
        _ = 2 * (psdSqrt hC (a', q) k * star (psdSqrt hC (a, q) k)) := by rw [hsqrt2]
    rw [hrearr]
    have hm := congrFun (congrFun hmarg a') a
    simp only [partialTraceRight, Matrix.of_apply, Matrix.smul_apply, smul_eq_mul,
      Matrix.one_apply] at hm
    rw [hm]
    by_cases haa : a = a'
    · subst haa; simp
    · simp [haa, Ne.symm haa]

lemma applyRight_choiToChannel (C : Square (Qubit × α)) (hC : C.PosSemidef)
    (hmarg : partialTraceRight C = (1 / 2 : ℂ) • (1 : Square Qubit)) :
    applyRight (choiToChannel C hC hmarg).kraus (bellState Qubit) = C := by
  ext ⟨a, q⟩ ⟨a', q'⟩
  rw [applyRight_entry]
  have hcard : (Fintype.card Qubit : ℝ) = 2 := by simp [Qubit]
  have hsum :
      (∑ k : Fin (Fintype.card (Qubit × α)),
        ∑ b1 : Qubit, ∑ b2 : Qubit,
          ((Real.sqrt 2 : ℂ) * psdSqrt hC (b1, q) ((Fintype.equivFin (Qubit × α)).symm k)) *
            bellState Qubit (a, b1) (a', b2) *
            star ((Real.sqrt 2 : ℂ) * psdSqrt hC (b2, q') ((Fintype.equivFin (Qubit × α)).symm k))) =
      ∑ k : Qubit × α,
        ∑ b1 : Qubit, ∑ b2 : Qubit,
          ((Real.sqrt 2 : ℂ) * psdSqrt hC (b1, q) k) *
            bellState Qubit (a, b1) (a', b2) *
            star ((Real.sqrt 2 : ℂ) * psdSqrt hC (b2, q') k) :=
    Fintype.sum_equiv (Fintype.equivFin (Qubit × α)).symm _ _ (fun _ => rfl)
  change (∑ k : Fin (Fintype.card (Qubit × α)),
        ∑ b1 : Qubit, ∑ b2 : Qubit,
          ((Real.sqrt 2 : ℂ) * psdSqrt hC (b1, q) ((Fintype.equivFin (Qubit × α)).symm k)) *
            bellState Qubit (a, b1) (a', b2) *
            star ((Real.sqrt 2 : ℂ) * psdSqrt hC (b2, q') ((Fintype.equivFin (Qubit × α)).symm k))) =
      C (a, q) (a', q')
  rw [hsum]
  have hterm : ∀ k : Qubit × α,
      (∑ b1 : Qubit, ∑ b2 : Qubit,
        ((Real.sqrt 2 : ℂ) * psdSqrt hC (b1, q) k) *
          bellState Qubit (a, b1) (a', b2) *
          star ((Real.sqrt 2 : ℂ) * psdSqrt hC (b2, q') k)) =
      psdSqrt hC (a, q) k * star (psdSqrt hC (a', q') k) := by
    intro k
    rw [Finset.sum_eq_single a]
    · rw [Finset.sum_eq_single a']
      · unfold bellState bellVector
        simp only [Matrix.vecMulVec_apply, Function.comp_apply, ite_true, hcard, star_mul']
        have hof : Complex.ofReal (Real.sqrt 2)⁻¹ = ((Real.sqrt 2 : ℝ)⁻¹ : ℂ) := by simp
        have hst1 : star ((Real.sqrt 2 : ℝ)⁻¹ : ℂ) = ((Real.sqrt 2 : ℝ)⁻¹ : ℂ) := by simp
        have hst2 : star (Real.sqrt 2 : ℂ) = (Real.sqrt 2 : ℂ) := by simp
        have hinv : (Real.sqrt 2 : ℂ) * ((Real.sqrt 2 : ℝ)⁻¹ : ℂ) = 1 := by
          exact_mod_cast (mul_inv_cancel₀ (ne_of_gt (Real.sqrt_pos.mpr (by norm_num : (0 : ℝ) < 2))))
        rw [hof, hst1, hst2]
        calc
          (Real.sqrt 2 : ℂ) * psdSqrt hC (a, q) k *
              (((Real.sqrt 2 : ℝ)⁻¹ : ℂ) * ((Real.sqrt 2 : ℝ)⁻¹ : ℂ)) *
              ((Real.sqrt 2 : ℂ) * star (psdSqrt hC (a', q') k))
            = ((Real.sqrt 2 : ℂ) * ((Real.sqrt 2 : ℝ)⁻¹ : ℂ)) *
                ((Real.sqrt 2 : ℂ) * ((Real.sqrt 2 : ℝ)⁻¹ : ℂ)) *
                (psdSqrt hC (a, q) k * star (psdSqrt hC (a', q') k)) := by ring
          _ = psdSqrt hC (a, q) k * star (psdSqrt hC (a', q') k) := by rw [hinv]; ring
      · intro b2 _ hb2; simp [bellState, bellVector, Matrix.vecMulVec_apply, Ne.symm hb2]
      · intro h; exact (h (Finset.mem_univ _)).elim
    · intro b1 _ hb1
      exact Finset.sum_eq_zero fun b2 _ => by simp [bellState, bellVector, Matrix.vecMulVec_apply, Ne.symm hb1]
    · intro h; exact (h (Finset.mem_univ _)).elim
  simp_rw [hterm]
  have hsq : (psdSqrt hC * (psdSqrt hC)ᴴ) (a, q) (a', q') = C (a, q) (a', q') := by
    rw [(psdSqrt_herm hC).eq, psdSqrt_mul_self hC]
  simpa [Matrix.mul_apply, Matrix.conjTranspose_apply] using hsq

end ChoiRepair

end

end PC002924

/-! ============================================================================
    Module: NetworkReduction.lean
    ============================================================================ -/

namespace PC002924

noncomputable section

/-! ### Section 1: Marginals, `maxTV` Correlation Bound, and Repeater-Shielded Post-States -/

section NetworkPostStates

variable {n : ℕ} {d : Dimensions n}

def rhoA_i (src : Sources d) (i : Fin n) : Square (Fin (d.a i : ℕ)) :=
  partialTraceRight (src.input i).matrix

def sigmaB_i (src : Sources d) (i : Fin n) : Square (Fin (d.b i : ℕ)) :=
  partialTraceLeft (src.auxiliary i).matrix

def rhoA (src : Sources d) : Square (Register d.a) :=
  tensorMatrices (rhoA_i src)

def sigmaB (src : Sources d) : Square (Register d.b) :=
  tensorMatrices (sigmaB_i src)

lemma rhoA_i_posSemidef (src : Sources d) (i : Fin n) : (rhoA_i src i).PosSemidef :=
  partialTraceRight_posSemidef (src.input i).positive

lemma sigmaB_i_posSemidef (src : Sources d) (i : Fin n) : (sigmaB_i src i).PosSemidef :=
  partialTraceLeft_posSemidef (src.auxiliary i).positive

lemma rhoA_i_trace (src : Sources d) (i : Fin n) : (rhoA_i src i).trace = 1 := by
  rw [rhoA_i, trace_partialTraceRight, (src.input i).normalized]

lemma sigmaB_i_trace (src : Sources d) (i : Fin n) : (sigmaB_i src i).trace = 1 := by
  rw [sigmaB_i, trace_partialTraceLeft, (src.auxiliary i).normalized]

lemma rhoA_posSemidef (src : Sources d) : (rhoA src).PosSemidef :=
  tensorMatrices_posSemidef (rhoA_i_posSemidef src)

lemma sigmaB_posSemidef (src : Sources d) : (sigmaB src).PosSemidef :=
  tensorMatrices_posSemidef (sigmaB_i_posSemidef src)

lemma rhoA_trace (src : Sources d) : (rhoA src).trace = 1 := by
  rw [rhoA, tensorMatrices_trace]
  exact Finset.prod_eq_one fun i _ => rhoA_i_trace src i

lemma sigmaB_trace (src : Sources d) : (sigmaB src).trace = 1 := by
  rw [sigmaB, tensorMatrices_trace]
  exact Finset.prod_eq_one fun i _ => sigmaB_i_trace src i

lemma inputState_posSemidef (src : Sources d) : (inputState src).PosSemidef :=
  tensorBipartite_posSemidef (fun i => (src.input i).positive)

lemma inputState_trace (src : Sources d) : (inputState src).trace = 1 := by
  change (tensorBipartite (fun i => (src.input i).matrix)).trace = 1
  rw [tensorBipartite_trace]
  exact Finset.prod_eq_one fun i _ => (src.input i).normalized

lemma sum_kronecker' {α β γ : Type} [Fintype γ] (f : γ → Square α) (B : Square β) :
    (∑ k : γ, f k) ⊗ₖ B = ∑ k : γ, f k ⊗ₖ B := by
  ext ⟨a, b⟩ ⟨a', b'⟩
  simp [Matrix.kroneckerMap_apply, Matrix.sum_apply, Finset.sum_mul]

lemma kronecker_sum' {α β γ : Type} [Fintype γ] (A : Square α) (g : γ → Square β) :
    A ⊗ₖ (∑ k : γ, g k) = ∑ k : γ, A ⊗ₖ g k := by
  ext ⟨a, b⟩ ⟨a', b'⟩
  simp [Matrix.kroneckerMap_apply, Matrix.sum_apply, Finset.mul_sum]

lemma repeater_complete_fin4 (observed : Measurements d (idealSize n)) (i : Fin n)
    (q2 q1 : Fin (d.q i : ℕ)) (r2 r1 : Fin (d.r i : ℕ)) :
    (∑ c : Fin 4, ((observed.repeater i 0).effect c) (q2, r2) (q1, r1)) =
      if q2 = q1 ∧ r2 = r1 then 1 else 0 := by
  have hc := congrFun (congrFun (observed.repeater i 0).complete (q2, r2)) (q1, r1)
  change (∑ c : Fin 4, ((observed.repeater i 0).effect c) (q2, r2) (q1, r1)) =
      (1 : Square (Fin (d.q i : ℕ) × Fin (d.r i : ℕ))) (q2, r2) (q1, r1) at hc
  simpa [Matrix.one_apply, Prod.mk.injEq] using hc

lemma partialTraceRight_inputState (src : Sources d) :
    partialTraceRight (inputState src) = rhoA src := by
  ext a a'
  simp only [partialTraceRight, inputState, rhoA, rhoA_i, tensorMatrices, Matrix.of_apply]
  exact (Fintype.prod_sum (fun i (q : Fin (d.q i : ℕ)) => (src.input i).matrix (a i, q) (a' i, q))).symm

lemma partialTraceRight_applyRight_channel {ref α β : Type} [Fintype ref] [DecidableEq ref]
    [Fintype α] [DecidableEq α] [Fintype β] [DecidableEq β]
    (ch : Channel α β) (X : Square (ref × α)) :
    partialTraceRight (applyRight ch.kraus X) = partialTraceRight X := by
  ext a a'
  simp only [partialTraceRight, Matrix.of_apply]
  simp_rw [applyRight_entry]
  have hrearr :
      (∑ b : β, ∑ k : Fin ch.count, ∑ q1 : α, ∑ q2 : α,
        ch.kraus k b q1 * X (a, q1) (a', q2) * star (ch.kraus k b q2)) =
      ∑ q1 : α, ∑ q2 : α, X (a, q1) (a', q2) *
        (∑ k : Fin ch.count, ((ch.kraus k)ᴴ * ch.kraus k) q2 q1) := by
    calc
      (∑ b : β, ∑ k : Fin ch.count, ∑ q1 : α, ∑ q2 : α,
          ch.kraus k b q1 * X (a, q1) (a', q2) * star (ch.kraus k b q2))
          = ∑ k : Fin ch.count, ∑ b : β, ∑ q1 : α, ∑ q2 : α,
              ch.kraus k b q1 * X (a, q1) (a', q2) * star (ch.kraus k b q2) := Finset.sum_comm
      _ = ∑ k : Fin ch.count, ∑ q1 : α, ∑ q2 : α, ∑ b : β,
            ch.kraus k b q1 * X (a, q1) (a', q2) * star (ch.kraus k b q2) := by
          refine Finset.sum_congr rfl fun k _ => ?_
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun q1 _ => Finset.sum_comm
      _ = ∑ q1 : α, ∑ k : Fin ch.count, ∑ q2 : α, ∑ b : β,
            ch.kraus k b q1 * X (a, q1) (a', q2) * star (ch.kraus k b q2) := Finset.sum_comm
      _ = ∑ q1 : α, ∑ q2 : α, ∑ k : Fin ch.count, ∑ b : β,
            ch.kraus k b q1 * X (a, q1) (a', q2) * star (ch.kraus k b q2) := by
          refine Finset.sum_congr rfl fun q1 _ => Finset.sum_comm
      _ = ∑ q1 : α, ∑ q2 : α, X (a, q1) (a', q2) *
            (∑ k : Fin ch.count, ((ch.kraus k)ᴴ * ch.kraus k) q2 q1) := by
          refine Finset.sum_congr rfl fun q1 _ => Finset.sum_congr rfl fun q2 _ => ?_
          simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Finset.mul_sum]
          refine Finset.sum_congr rfl fun k _ => Finset.sum_congr rfl fun b _ => by ring
  rw [hrearr]
  have hcomp : ∀ q1 q2 : α,
      (∑ k : Fin ch.count, ((ch.kraus k)ᴴ * ch.kraus k) q2 q1) = (if q2 = q1 then 1 else 0) := by
    intro q1 q2
    have h := congrFun (congrFun ch.complete q2) q1
    simpa [Matrix.sum_apply, Matrix.one_apply] using h
  simp_rw [hcomp]
  refine Finset.sum_congr rfl fun q1 _ => ?_
  rw [Finset.sum_eq_single q1]
  · simp
  · intro q2 _ hq2; simp [hq2]
  · intro h; exact (h (Finset.mem_univ _)).elim

lemma abs_weighted_correlation_sub_le {s : TestSize}
    (p q : Settings n s → Outcomes n s → ℝ) (x : Settings n s)
    (w : Outcomes n s → ℝ) (hw : ∀ o, |w o| ≤ 1) :
    |(∑ o, w o * p x o) - (∑ o, w o * q x o)| ≤ 2 * maxTV p q := by
  have h1 : (∑ o, w o * p x o) - (∑ o, w o * q x o) = ∑ o, w o * (p x o - q x o) := by
    rw [← Finset.sum_sub_distrib]
    refine Finset.sum_congr rfl fun o _ => by ring
  rw [h1]
  have h2 : |∑ o, w o * (p x o - q x o)| ≤ ∑ o, |p x o - q x o| := by
    calc
      |∑ o, w o * (p x o - q x o)| ≤ ∑ o, |w o * (p x o - q x o)| := Finset.abs_sum_le_sum_abs _ _
      _ = ∑ o, |w o| * |p x o - q x o| := by simp_rw [abs_mul]
      _ ≤ ∑ o, 1 * |p x o - q x o| :=
          Finset.sum_le_sum fun o _ => mul_le_mul_of_nonneg_right (hw o) (abs_nonneg _)
      _ = ∑ o, |p x o - q x o| := by simp
  have h3 : (∑ o, |p x o - q x o|) / 2 ≤ maxTV p q :=
    Finset.le_sup' (f := fun y => (∑ o, |p y o - q y o|) / 2) (Finset.mem_univ x)
  linarith

/-! #### Single-Site & Full Repeater-Shielded Teleportation Kraus Operators -/

abbrev TeleKey (d : Dimensions n) (i : Fin n) :=
  (Fin (d.q i : ℕ) × Fin (d.r i : ℕ)) × (Fin (d.r i : ℕ) × Fin (d.b i : ℕ))

def teleKraus (src : Sources d) (observed : Measurements d (idealSize n))
    (i : Fin n) (c : Fin 4) (k : TeleKey d i) :
    Matrix (Fin (d.b i : ℕ)) (Fin (d.q i : ℕ)) ℂ :=
  Matrix.of fun b q =>
    ∑ r : Fin (d.r i : ℕ),
      psdSqrt ((observed.repeater i 0).positive c) k.1 (q, r) *
        psdSqrt (src.auxiliary i).positive (r, b) k.2

private lemma teleKraus_outer_sum_aux {Q R B : Type} [Fintype Q] [Fintype R] [Fintype B]
    (T E : Square (Q × R)) (hTh : T.IsHermitian) (hTsq : T * T = E)
    (S σ : Square (R × B)) (hSh : S.IsHermitian) (hSsq : S * S = σ)
    (b1 b2 : B) (q1 q2 : Q) :
    (∑ k : (Q × R) × (R × B),
      (∑ r1 : R, T k.1 (q1, r1) * S (r1, b1) k.2) *
        star (∑ r2 : R, T k.1 (q2, r2) * S (r2, b2) k.2)) =
    ∑ r1 : R, ∑ r2 : R, E (q2, r2) (q1, r1) * σ (r1, b1) (r2, b2) := by
  rw [Fintype.sum_prod_type]
  have hexp : ∀ t : Q × R, ∀ s : R × B,
      (∑ r1 : R, T t (q1, r1) * S (r1, b1) s) *
        star (∑ r2 : R, T t (q2, r2) * S (r2, b2) s) =
      ∑ r1 : R, ∑ r2 : R,
        (T t (q1, r1) * star (T t (q2, r2))) * (S (r1, b1) s * star (S (r2, b2) s)) := by
    intro t s
    rw [star_sum, Finset.sum_mul]
    refine Finset.sum_congr rfl fun r1 _ => ?_
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun r2 _ => by rw [star_mul']; ring
  simp_rw [hexp]
  -- Swap sums (t, s) inside (r1, r2)
  have hswap :
      (∑ t : Q × R, ∑ s : R × B, ∑ r1 : R, ∑ r2 : R,
        (T t (q1, r1) * star (T t (q2, r2))) * (S (r1, b1) s * star (S (r2, b2) s))) =
      ∑ r1 : R, ∑ r2 : R,
        (∑ t : Q × R, T t (q1, r1) * star (T t (q2, r2))) *
          (∑ s : R × B, S (r1, b1) s * star (S (r2, b2) s)) := by
    calc
      (∑ t : Q × R, ∑ s : R × B, ∑ r1 : R, ∑ r2 : R,
          (T t (q1, r1) * star (T t (q2, r2))) * (S (r1, b1) s * star (S (r2, b2) s)))
          = ∑ t : Q × R, ∑ r1 : R, ∑ r2 : R, ∑ s : R × B,
              (T t (q1, r1) * star (T t (q2, r2))) * (S (r1, b1) s * star (S (r2, b2) s)) := by
            refine Finset.sum_congr rfl fun t _ => ?_
            rw [Finset.sum_comm]
            refine Finset.sum_congr rfl fun r1 _ => Finset.sum_comm
      _ = ∑ r1 : R, ∑ r2 : R, ∑ t : Q × R, ∑ s : R × B,
            (T t (q1, r1) * star (T t (q2, r2))) * (S (r1, b1) s * star (S (r2, b2) s)) := by
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun r1 _ => Finset.sum_comm
      _ = ∑ r1 : R, ∑ r2 : R,
            (∑ t : Q × R, T t (q1, r1) * star (T t (q2, r2))) *
              (∑ s : R × B, S (r1, b1) s * star (S (r2, b2) s)) := by
          refine Finset.sum_congr rfl fun r1 _ => Finset.sum_congr rfl fun r2 _ => ?_
          rw [Finset.sum_mul]
          refine Finset.sum_congr rfl fun t _ => (Finset.mul_sum _ _ _).symm
  rw [hswap]
  refine Finset.sum_congr rfl fun r1 _ => Finset.sum_congr rfl fun r2 _ => ?_
  have hE : (∑ t : Q × R, T t (q1, r1) * star (T t (q2, r2))) = E (q2, r2) (q1, r1) := by
    have h := congrFun (congrFun hTsq (q2, r2)) (q1, r1)
    rw [← h, Matrix.mul_apply]
    refine Finset.sum_congr rfl fun t _ => ?_
    have ht := congrFun (congrFun hTh.eq (q2, r2)) t
    rw [Matrix.conjTranspose_apply] at ht
    rw [← ht, mul_comm]
  have hσ : (∑ s : R × B, S (r1, b1) s * star (S (r2, b2) s)) = σ (r1, b1) (r2, b2) := by
    have h := congrFun (congrFun hSsq (r1, b1)) (r2, b2)
    rw [← h, Matrix.mul_apply]
    refine Finset.sum_congr rfl fun s _ => ?_
    have hs := congrFun (congrFun hSh.eq s) (r2, b2)
    rw [Matrix.conjTranspose_apply] at hs
    rw [← hs]
  rw [hE, hσ]

lemma teleKraus_outer_sum (src : Sources d) (observed : Measurements d (idealSize n))
    (i : Fin n) (c : Fin 4) (b1 b2 : Fin (d.b i : ℕ)) (q1 q2 : Fin (d.q i : ℕ)) :
    (∑ k : TeleKey d i, teleKraus src observed i c k b1 q1 *
      star (teleKraus src observed i c k b2 q2)) =
    ∑ r1 : Fin (d.r i : ℕ), ∑ r2 : Fin (d.r i : ℕ),
      ((observed.repeater i 0).effect c) (q2, r2) (q1, r1) *
        (src.auxiliary i).matrix (r1, b1) (r2, b2) := by
  exact teleKraus_outer_sum_aux
    (psdSqrt ((observed.repeater i 0).positive c)) ((observed.repeater i 0).effect c)
    (psdSqrt_herm _) (psdSqrt_mul_self _)
    (psdSqrt (src.auxiliary i).positive) (src.auxiliary i).matrix
    (psdSqrt_herm _) (psdSqrt_mul_self _) b1 b2 q1 q2

lemma teleKraus_complete (src : Sources d) (observed : Measurements d (idealSize n)) (i : Fin n) :
    ∑ c : Fin 4, ∑ k : TeleKey d i,
      (teleKraus src observed i c k)ᴴ * teleKraus src observed i c k = 1 := by
  ext q2 q1
  simp only [Matrix.sum_apply, Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.one_apply]
  have h1 : ∀ c : Fin 4,
      (∑ k : TeleKey d i, ∑ b : Fin (d.b i : ℕ),
        star (teleKraus src observed i c k b q2) * teleKraus src observed i c k b q1) =
      ∑ b : Fin (d.b i : ℕ), ∑ r1 : Fin (d.r i : ℕ), ∑ r2 : Fin (d.r i : ℕ),
        ((observed.repeater i 0).effect c) (q2, r2) (q1, r1) *
          (src.auxiliary i).matrix (r1, b) (r2, b) := by
    intro c
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun b _ => ?_
    simpa [mul_comm] using teleKraus_outer_sum src observed i c b b q1 q2
  simp_rw [h1]
  -- Move ∑ c inside ∑ b, ∑ r1, ∑ r2
  calc
    (∑ c : Fin 4, ∑ b : Fin (d.b i : ℕ), ∑ r1 : Fin (d.r i : ℕ), ∑ r2 : Fin (d.r i : ℕ),
        ((observed.repeater i 0).effect c) (q2, r2) (q1, r1) *
          (src.auxiliary i).matrix (r1, b) (r2, b))
        = ∑ b : Fin (d.b i : ℕ), ∑ r1 : Fin (d.r i : ℕ), ∑ r2 : Fin (d.r i : ℕ),
            (∑ c : Fin 4, ((observed.repeater i 0).effect c) (q2, r2) (q1, r1)) *
              (src.auxiliary i).matrix (r1, b) (r2, b) := by
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun b _ => ?_
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun r1 _ => ?_
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun r2 _ => (Finset.sum_mul _ _ _).symm
    _ = ∑ b : Fin (d.b i : ℕ), ∑ r1 : Fin (d.r i : ℕ), ∑ r2 : Fin (d.r i : ℕ),
          (if q2 = q1 ∧ r2 = r1 then (1 : ℂ) else 0) *
            (src.auxiliary i).matrix (r1, b) (r2, b) := by
          refine Finset.sum_congr rfl fun b _ => Finset.sum_congr rfl fun r1 _ =>
            Finset.sum_congr rfl fun r2 _ => by
              rw [repeater_complete_fin4 observed i q2 q1 r2 r1]
    _ = if q2 = q1 then 1 else 0 := by
          by_cases hq : q2 = q1
          · subst hq
            simp only [ite_true, true_and]
            have htr : ∑ b : Fin (d.b i : ℕ), ∑ r1 : Fin (d.r i : ℕ),
                (src.auxiliary i).matrix (r1, b) (r1, b) = 1 := by
              rw [Finset.sum_comm]
              simpa [Matrix.trace, Matrix.diag, Fintype.sum_prod_type] using (src.auxiliary i).normalized
            have hcollapse :
                (∑ b : Fin (d.b i : ℕ), ∑ r1 : Fin (d.r i : ℕ), ∑ r2 : Fin (d.r i : ℕ),
                  (if r2 = r1 then (1 : ℂ) else 0) * (src.auxiliary i).matrix (r1, b) (r2, b)) =
                ∑ b : Fin (d.b i : ℕ), ∑ r1 : Fin (d.r i : ℕ),
                  (src.auxiliary i).matrix (r1, b) (r1, b) := by
              refine Finset.sum_congr rfl fun b _ => Finset.sum_congr rfl fun r1 _ => ?_
              rw [Finset.sum_eq_single r1]
              · simp
              · intro r2 _ hr2; simp [hr2]
              · intro h; exact (h (Finset.mem_univ _)).elim
            rw [hcollapse, htr]
          · simp [hq]

/-- Single-site post-repeater state on `A_i × B_i` for repeater outcome `c : Fin 4`. -/
def sitePostState (src : Sources d) (observed : Measurements d (idealSize n))
    (i : Fin n) (c : Fin 4) : Square (Fin (d.a i : ℕ) × Fin (d.b i : ℕ)) :=
  applyRight (teleKraus src observed i c) (src.input i).matrix

/-- Full network post-repeater state on `Register d.a × Register d.b` for any `routed` state
    and repeater outcome vector `c : Fin n → Fin 4`. -/
def postState (src : Sources d) (observed : Measurements d (idealSize n))
    (routed : Square (Register d.a × Register d.q)) (c : Fin n → Fin 4) :
    Square (Register d.a × Register d.b) :=
  applyRight (fun k : (i : Fin n) → TeleKey d i =>
    tensorMatrices (fun i => teleKraus src observed i (c i) (k i))) routed

lemma sitePostState_posSemidef (src : Sources d) (observed : Measurements d (idealSize n))
    (i : Fin n) (c : Fin 4) : (sitePostState src observed i c).PosSemidef :=
  applyKraus_posSemidef _ (src.input i).positive

lemma postState_posSemidef (src : Sources d) (observed : Measurements d (idealSize n))
    {routed : Square (Register d.a × Register d.q)} (hrouted : routed.PosSemidef)
    (c : Fin n → Fin 4) : (postState src observed routed c).PosSemidef :=
  applyKraus_posSemidef _ hrouted

lemma sitePostState_entry (src : Sources d) (observed : Measurements d (idealSize n))
    (i : Fin n) (c : Fin 4) (a a' : Fin (d.a i : ℕ)) (b b' : Fin (d.b i : ℕ)) :
    sitePostState src observed i c (a, b) (a', b') =
      ∑ q : Fin (d.q i : ℕ), ∑ q' : Fin (d.q i : ℕ),
        (src.input i).matrix (a, q) (a', q') *
          ∑ r : Fin (d.r i : ℕ), ∑ r' : Fin (d.r i : ℕ),
            ((observed.repeater i 0).effect c) (q', r') (q, r) *
              (src.auxiliary i).matrix (r, b) (r', b') := by
  unfold sitePostState
  rw [applyRight_entry]
  calc
    (∑ k : TeleKey d i, ∑ q : Fin (d.q i : ℕ), ∑ q' : Fin (d.q i : ℕ),
        teleKraus src observed i c k b q * (src.input i).matrix (a, q) (a', q') *
          star (teleKraus src observed i c k b' q'))
        = ∑ q : Fin (d.q i : ℕ), ∑ q' : Fin (d.q i : ℕ),
            (src.input i).matrix (a, q) (a', q') *
              (∑ k : TeleKey d i, teleKraus src observed i c k b q *
                star (teleKraus src observed i c k b' q')) := by
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun q _ => ?_
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun q' _ => ?_
          rw [Finset.mul_sum]
          refine Finset.sum_congr rfl fun k _ => by ring
    _ = _ := by
          refine Finset.sum_congr rfl fun q _ => Finset.sum_congr rfl fun q' _ => ?_
          rw [teleKraus_outer_sum]

lemma postState_entry (src : Sources d) (observed : Measurements d (idealSize n))
    (routed : Square (Register d.a × Register d.q)) (c : Fin n → Fin 4)
    (a a' : Register d.a) (b b' : Register d.b) :
    postState src observed routed c (a, b) (a', b') =
      ∑ q : Register d.q, ∑ q' : Register d.q,
        routed (a, q) (a', q') *
          ∏ i, ∑ r : Fin (d.r i : ℕ), ∑ r' : Fin (d.r i : ℕ),
            ((observed.repeater i 0).effect (c i)) (q' i, r') (q i, r) *
              (src.auxiliary i).matrix (r, b i) (r', b' i) := by
  unfold postState
  rw [applyRight_entry]
  calc
    (∑ k : (i : Fin n) → TeleKey d i, ∑ q : Register d.q, ∑ q' : Register d.q,
        tensorMatrices (fun i => teleKraus src observed i (c i) (k i)) b q *
          routed (a, q) (a', q') *
          star (tensorMatrices (fun i => teleKraus src observed i (c i) (k i)) b' q'))
        = ∑ q : Register d.q, ∑ q' : Register d.q, routed (a, q) (a', q') *
            (∑ k : (i : Fin n) → TeleKey d i,
              tensorMatrices (fun i => teleKraus src observed i (c i) (k i)) b q *
                star (tensorMatrices (fun i => teleKraus src observed i (c i) (k i)) b' q')) := by
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun q _ => ?_
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun q' _ => ?_
          rw [Finset.mul_sum]
          refine Finset.sum_congr rfl fun k _ => by ring
    _ = _ := by
          refine Finset.sum_congr rfl fun q _ => Finset.sum_congr rfl fun q' _ => ?_
          congr 1
          have hprod :
              (∑ k : (i : Fin n) → TeleKey d i,
                (∏ i, teleKraus src observed i (c i) (k i) (b i) (q i)) *
                  star (∏ i, teleKraus src observed i (c i) (k i) (b' i) (q' i))) =
              ∏ i, ∑ ki : TeleKey d i,
                teleKraus src observed i (c i) ki (b i) (q i) *
                  star (teleKraus src observed i (c i) ki (b' i) (q' i)) := by
            rw [Fintype.prod_sum]
            refine Finset.sum_congr rfl fun k _ => ?_
            rw [star_prod, ← Finset.prod_mul_distrib]
          simpa [tensorMatrices] using hprod.trans (Finset.prod_congr rfl fun i _ =>
            teleKraus_outer_sum src observed i (c i) (b i) (b' i) (q i) (q' i))

lemma postState_inputState (src : Sources d) (observed : Measurements d (idealSize n))
    (c : Fin n → Fin 4) :
    postState src observed (inputState src) c =
      tensorBipartite (fun i => sitePostState src observed i (c i)) := by
  ext ⟨a, b⟩ ⟨a', b'⟩
  rw [postState_entry]
  simp only [tensorBipartite, Matrix.of_apply, inputState]
  have hrhs : (∏ i : Fin n, sitePostState src observed i (c i) (a i, b i) (a' i, b' i)) =
      ∏ i : Fin n, ∑ qi : Fin (d.q i : ℕ), ∑ q'i : Fin (d.q i : ℕ),
        (src.input i).matrix (a i, qi) (a' i, q'i) *
          ∑ r : Fin (d.r i : ℕ), ∑ r' : Fin (d.r i : ℕ),
            ((observed.repeater i 0).effect (c i)) (q'i, r') (qi, r) *
              (src.auxiliary i).matrix (r, b i) (r', b' i) :=
    Finset.prod_congr rfl fun i _ => sitePostState_entry src observed i (c i) (a i) (a' i) (b i) (b' i)
  rw [hrhs]
  let G : (i : Fin n) → Fin (d.q i : ℕ) → Fin (d.q i : ℕ) → ℂ := fun i qi q'i =>
    ∑ r : Fin (d.r i : ℕ), ∑ r' : Fin (d.r i : ℕ),
      ((observed.repeater i 0).effect (c i)) (q'i, r') (qi, r) *
        (src.auxiliary i).matrix (r, b i) (r', b' i)
  change (∑ q : Register d.q, ∑ q' : Register d.q,
      (∏ i, (src.input i).matrix (a i, q i) (a' i, q' i)) * (∏ i, G i (q i) (q' i))) =
    ∏ i, ∑ qi : Fin (d.q i : ℕ), ∑ q'i : Fin (d.q i : ℕ),
      (src.input i).matrix (a i, qi) (a' i, q'i) * G i qi q'i
  rw [Fintype.prod_sum (fun i qi => ∑ q'i : Fin (d.q i : ℕ),
    (src.input i).matrix (a i, qi) (a' i, q'i) * G i qi q'i)]
  refine Finset.sum_congr rfl fun q _ => ?_
  rw [Fintype.prod_sum (fun i q'i => (src.input i).matrix (a i, q i) (a' i, q'i) * G i (q i) q'i)]
  refine Finset.sum_congr rfl fun q' _ => (Finset.prod_mul_distrib).symm

lemma sum_sitePostState_partialTraceRight (src : Sources d)
    (observed : Measurements d (idealSize n)) (i : Fin n) :
    ∑ c : Fin 4, partialTraceRight (sitePostState src observed i c) = rhoA_i src i := by
  ext a a'
  simp only [Matrix.sum_apply, partialTraceRight, rhoA_i, Matrix.of_apply]
  simp_rw [sitePostState_entry]
  calc
    (∑ c : Fin 4, ∑ b : Fin (d.b i : ℕ), ∑ q : Fin (d.q i : ℕ), ∑ q' : Fin (d.q i : ℕ),
        (src.input i).matrix (a, q) (a', q') *
          ∑ r : Fin (d.r i : ℕ), ∑ r' : Fin (d.r i : ℕ),
            ((observed.repeater i 0).effect c) (q', r') (q, r) *
              (src.auxiliary i).matrix (r, b) (r', b))
        = ∑ q : Fin (d.q i : ℕ), ∑ q' : Fin (d.q i : ℕ),
            (src.input i).matrix (a, q) (a', q') *
              ∑ b : Fin (d.b i : ℕ), ∑ r : Fin (d.r i : ℕ), ∑ r' : Fin (d.r i : ℕ),
                (∑ c : Fin 4, ((observed.repeater i 0).effect c) (q', r') (q, r)) *
                  (src.auxiliary i).matrix (r, b) (r', b) := by
          rw [Finset.sum_comm]
          have h1 : ∀ b : Fin (d.b i : ℕ),
              (∑ c : Fin 4, ∑ q : Fin (d.q i : ℕ), ∑ q' : Fin (d.q i : ℕ),
                (src.input i).matrix (a, q) (a', q') *
                  ∑ r : Fin (d.r i : ℕ), ∑ r' : Fin (d.r i : ℕ),
                    ((observed.repeater i 0).effect c) (q', r') (q, r) *
                      (src.auxiliary i).matrix (r, b) (r', b)) =
              ∑ q : Fin (d.q i : ℕ), ∑ q' : Fin (d.q i : ℕ),
                (src.input i).matrix (a, q) (a', q') *
                  ∑ r : Fin (d.r i : ℕ), ∑ r' : Fin (d.r i : ℕ),
                    (∑ c : Fin 4, ((observed.repeater i 0).effect c) (q', r') (q, r)) *
                      (src.auxiliary i).matrix (r, b) (r', b) := by
            intro b
            rw [Finset.sum_comm]
            refine Finset.sum_congr rfl fun q _ => ?_
            rw [Finset.sum_comm]
            refine Finset.sum_congr rfl fun q' _ => ?_
            rw [← Finset.mul_sum]
            congr 1
            rw [Finset.sum_comm]
            refine Finset.sum_congr rfl fun r _ => ?_
            rw [Finset.sum_comm]
            refine Finset.sum_congr rfl fun r' _ => (Finset.sum_mul _ _ _).symm
          simp_rw [h1]
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun q _ => ?_
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun q' _ => (Finset.mul_sum _ _ _).symm
    _ = ∑ q : Fin (d.q i : ℕ), ∑ q' : Fin (d.q i : ℕ),
          (src.input i).matrix (a, q) (a', q') * (if q' = q then (1 : ℂ) else 0) := by
          refine Finset.sum_congr rfl fun q _ => Finset.sum_congr rfl fun q' _ => ?_
          congr 1
          have hcomp : ∀ r r' : Fin (d.r i : ℕ),
              (∑ c : Fin 4, ((observed.repeater i 0).effect c) (q', r') (q, r)) =
                if q' = q ∧ r' = r then 1 else 0 :=
            fun r r' => repeater_complete_fin4 observed i q' q r' r
          simp_rw [hcomp]
          by_cases hq : q' = q
          · subst hq
            simp only [ite_true, true_and]
            have htr : ∑ b : Fin (d.b i : ℕ), ∑ r : Fin (d.r i : ℕ),
                (src.auxiliary i).matrix (r, b) (r, b) = 1 := by
              rw [Finset.sum_comm]
              simpa [Matrix.trace, Matrix.diag, Fintype.sum_prod_type] using (src.auxiliary i).normalized
            have hcollapse :
                (∑ b : Fin (d.b i : ℕ), ∑ r : Fin (d.r i : ℕ), ∑ r' : Fin (d.r i : ℕ),
                  (if r' = r then (1 : ℂ) else 0) * (src.auxiliary i).matrix (r, b) (r', b)) =
                ∑ b : Fin (d.b i : ℕ), ∑ r : Fin (d.r i : ℕ),
                  (src.auxiliary i).matrix (r, b) (r, b) := by
              refine Finset.sum_congr rfl fun b _ => Finset.sum_congr rfl fun r _ => ?_
              rw [Finset.sum_eq_single r]
              · simp
              · intro r' _ hr'; simp [hr']
              · intro h; exact (h (Finset.mem_univ _)).elim
            rw [hcollapse, htr]
          · simp [hq]
    _ = ∑ q : Fin (d.q i : ℕ), (src.input i).matrix (a, q) (a', q) := by
          refine Finset.sum_congr rfl fun q _ => ?_
          rw [Finset.sum_eq_single q]
          · simp
          · intro q' _ hq'; simp [hq']
          · intro h; exact (h (Finset.mem_univ _)).elim

lemma sum_sitePostState_partialTraceLeft (src : Sources d)
    (observed : Measurements d (idealSize n)) (i : Fin n) :
    ∑ c : Fin 4, partialTraceLeft (sitePostState src observed i c) = sigmaB_i src i := by
  ext b b'
  simp only [Matrix.sum_apply, partialTraceLeft, sigmaB_i, Matrix.of_apply]
  simp_rw [sitePostState_entry]
  calc
    (∑ c : Fin 4, ∑ a : Fin (d.a i : ℕ), ∑ q : Fin (d.q i : ℕ), ∑ q' : Fin (d.q i : ℕ),
        (src.input i).matrix (a, q) (a, q') *
          ∑ r : Fin (d.r i : ℕ), ∑ r' : Fin (d.r i : ℕ),
            ((observed.repeater i 0).effect c) (q', r') (q, r) *
              (src.auxiliary i).matrix (r, b) (r', b'))
        = ∑ a : Fin (d.a i : ℕ), ∑ q : Fin (d.q i : ℕ), ∑ q' : Fin (d.q i : ℕ),
            (src.input i).matrix (a, q) (a, q') *
              ∑ r : Fin (d.r i : ℕ), ∑ r' : Fin (d.r i : ℕ),
                (∑ c : Fin 4, ((observed.repeater i 0).effect c) (q', r') (q, r)) *
                  (src.auxiliary i).matrix (r, b) (r', b') := by
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun a _ => ?_
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun q _ => ?_
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun q' _ => ?_
          rw [← Finset.mul_sum]
          congr 1
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun r _ => ?_
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun r' _ => (Finset.sum_mul _ _ _).symm
    _ = ∑ a : Fin (d.a i : ℕ), ∑ q : Fin (d.q i : ℕ), ∑ q' : Fin (d.q i : ℕ),
          (src.input i).matrix (a, q) (a, q') *
            (if q' = q then ∑ r : Fin (d.r i : ℕ), (src.auxiliary i).matrix (r, b) (r, b') else 0) := by
          refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun q _ =>
            Finset.sum_congr rfl fun q' _ => ?_
          congr 1
          have hcomp : ∀ r r' : Fin (d.r i : ℕ),
              (∑ c : Fin 4, ((observed.repeater i 0).effect c) (q', r') (q, r)) =
                if q' = q ∧ r' = r then 1 else 0 :=
            fun r r' => repeater_complete_fin4 observed i q' q r' r
          simp_rw [hcomp]
          by_cases hq : q' = q
          · subst hq
            simp only [ite_true, true_and]
            refine Finset.sum_congr rfl fun r _ => ?_
            rw [Finset.sum_eq_single r]
            · simp
            · intro r' _ hr'; simp [hr']
            · intro h; exact (h (Finset.mem_univ _)).elim
          · simp [hq]
    _ = (∑ a : Fin (d.a i : ℕ), ∑ q : Fin (d.q i : ℕ), (src.input i).matrix (a, q) (a, q)) *
          ∑ r : Fin (d.r i : ℕ), (src.auxiliary i).matrix (r, b) (r, b') := by
          rw [Finset.sum_mul]
          refine Finset.sum_congr rfl fun a _ => ?_
          rw [Finset.sum_mul]
          refine Finset.sum_congr rfl fun q _ => ?_
          rw [Finset.sum_eq_single q]
          · simp
          · intro q' _ hq'; simp [hq']
          · intro h; exact (h (Finset.mem_univ _)).elim
    _ = ∑ r : Fin (d.r i : ℕ), (src.auxiliary i).matrix (r, b) (r, b') := by
          have htr : (∑ a : Fin (d.a i : ℕ), ∑ q : Fin (d.q i : ℕ),
              (src.input i).matrix (a, q) (a, q)) = 1 := by
            simpa [Matrix.trace, Matrix.diag, Fintype.sum_prod_type] using (src.input i).normalized
          rw [htr, one_mul]

lemma sum_sitePostState_trace (src : Sources d) (observed : Measurements d (idealSize n))
    (i : Fin n) : ∑ c : Fin 4, (sitePostState src observed i c).trace = 1 := by
  have h := congrArg Matrix.trace (sum_sitePostState_partialTraceRight src observed i)
  rw [Matrix.trace_sum, rhoA_i_trace] at h
  simpa [trace_partialTraceRight] using h

lemma sum_postState_partialTraceRight (src : Sources d)
    (observed : Measurements d (idealSize n))
    (routed : Square (Register d.a × Register d.q)) :
    ∑ c : Fin n → Fin 4, partialTraceRight (postState src observed routed c) =
      partialTraceRight routed := by
  ext a a'
  simp only [Matrix.sum_apply, partialTraceRight, Matrix.of_apply]
  simp_rw [postState_entry]
  calc
    (∑ c : Fin n → Fin 4, ∑ b : Register d.b, ∑ q : Register d.q, ∑ q' : Register d.q,
        routed (a, q) (a', q') *
          ∏ i, ∑ r : Fin (d.r i : ℕ), ∑ r' : Fin (d.r i : ℕ),
            ((observed.repeater i 0).effect (c i)) (q' i, r') (q i, r) *
              (src.auxiliary i).matrix (r, b i) (r', b i))
        = ∑ q : Register d.q, ∑ q' : Register d.q, routed (a, q) (a', q') *
            ∏ i, ∑ ci : Fin 4, ∑ bi : Fin (d.b i : ℕ),
              ∑ r : Fin (d.r i : ℕ), ∑ r' : Fin (d.r i : ℕ),
                ((observed.repeater i 0).effect ci) (q' i, r') (q i, r) *
                  (src.auxiliary i).matrix (r, bi) (r', bi) := by
          have h1 :
              (∑ c : Fin n → Fin 4, ∑ b : Register d.b, ∑ q : Register d.q, ∑ q' : Register d.q,
                routed (a, q) (a', q') *
                  ∏ i, ∑ r : Fin (d.r i : ℕ), ∑ r' : Fin (d.r i : ℕ),
                    ((observed.repeater i 0).effect (c i)) (q' i, r') (q i, r) *
                      (src.auxiliary i).matrix (r, b i) (r', b i)) =
              ∑ q : Register d.q, ∑ q' : Register d.q, routed (a, q) (a', q') *
                ∑ c : Fin n → Fin 4, ∑ b : Register d.b,
                  ∏ i, ∑ r : Fin (d.r i : ℕ), ∑ r' : Fin (d.r i : ℕ),
                    ((observed.repeater i 0).effect (c i)) (q' i, r') (q i, r) *
                      (src.auxiliary i).matrix (r, b i) (r', b i) := by
            have ha : ∀ c : Fin n → Fin 4,
                (∑ b : Register d.b, ∑ q : Register d.q, ∑ q' : Register d.q,
                  routed (a, q) (a', q') *
                    ∏ i, ∑ r : Fin (d.r i : ℕ), ∑ r' : Fin (d.r i : ℕ),
                      ((observed.repeater i 0).effect (c i)) (q' i, r') (q i, r) *
                        (src.auxiliary i).matrix (r, b i) (r', b i)) =
                ∑ q : Register d.q, ∑ q' : Register d.q, routed (a, q) (a', q') *
                  ∑ b : Register d.b,
                    ∏ i, ∑ r : Fin (d.r i : ℕ), ∑ r' : Fin (d.r i : ℕ),
                      ((observed.repeater i 0).effect (c i)) (q' i, r') (q i, r) *
                        (src.auxiliary i).matrix (r, b i) (r', b i) := by
              intro c
              rw [Finset.sum_comm]
              refine Finset.sum_congr rfl fun q _ => ?_
              rw [Finset.sum_comm]
              refine Finset.sum_congr rfl fun q' _ => (Finset.mul_sum _ _ _).symm
            simp_rw [ha]
            rw [Finset.sum_comm]
            refine Finset.sum_congr rfl fun q _ => ?_
            rw [Finset.sum_comm]
            refine Finset.sum_congr rfl fun q' _ => (Finset.mul_sum _ _ _).symm
          rw [h1]
          refine Finset.sum_congr rfl fun q _ => Finset.sum_congr rfl fun q' _ => ?_
          congr 1
          have hb_sum : ∀ c : Fin n → Fin 4,
              (∑ b : Register d.b, ∏ i, ∑ r : Fin (d.r i : ℕ), ∑ r' : Fin (d.r i : ℕ),
                ((observed.repeater i 0).effect (c i)) (q' i, r') (q i, r) *
                  (src.auxiliary i).matrix (r, b i) (r', b i)) =
              ∏ i, ∑ bi : Fin (d.b i : ℕ), ∑ r : Fin (d.r i : ℕ), ∑ r' : Fin (d.r i : ℕ),
                ((observed.repeater i 0).effect (c i)) (q' i, r') (q i, r) *
                  (src.auxiliary i).matrix (r, bi) (r', bi) :=
            fun c => (Fintype.prod_sum (fun i (bi : Fin (d.b i : ℕ)) =>
              ∑ r : Fin (d.r i : ℕ), ∑ r' : Fin (d.r i : ℕ),
                ((observed.repeater i 0).effect (c i)) (q' i, r') (q i, r) *
                  (src.auxiliary i).matrix (r, bi) (r', bi))).symm
          simp_rw [hb_sum]
          exact (Fintype.prod_sum (fun i (ci : Fin 4) =>
            ∑ bi : Fin (d.b i : ℕ), ∑ r : Fin (d.r i : ℕ), ∑ r' : Fin (d.r i : ℕ),
              ((observed.repeater i 0).effect ci) (q' i, r') (q i, r) *
                (src.auxiliary i).matrix (r, bi) (r', bi))).symm
    _ = ∑ q : Register d.q, ∑ q' : Register d.q,
          routed (a, q) (a', q') * ∏ i, (if q' i = q i then (1 : ℂ) else 0) := by
          refine Finset.sum_congr rfl fun q _ => Finset.sum_congr rfl fun q' _ => ?_
          congr 1
          refine Finset.prod_congr rfl fun i _ => ?_
          have hcomp : ∀ r r' : Fin (d.r i : ℕ),
              (∑ ci : Fin 4, ((observed.repeater i 0).effect ci) (q' i, r') (q i, r)) =
                if q' i = q i ∧ r' = r then 1 else 0 :=
            fun r r' => repeater_complete_fin4 observed i (q' i) (q i) r' r
          calc
            (∑ ci : Fin 4, ∑ bi : Fin (d.b i : ℕ), ∑ r : Fin (d.r i : ℕ), ∑ r' : Fin (d.r i : ℕ),
                ((observed.repeater i 0).effect ci) (q' i, r') (q i, r) *
                  (src.auxiliary i).matrix (r, bi) (r', bi))
                = ∑ bi : Fin (d.b i : ℕ), ∑ r : Fin (d.r i : ℕ), ∑ r' : Fin (d.r i : ℕ),
                    (∑ ci : Fin 4, ((observed.repeater i 0).effect ci) (q' i, r') (q i, r)) *
                      (src.auxiliary i).matrix (r, bi) (r', bi) := by
                  rw [Finset.sum_comm]
                  refine Finset.sum_congr rfl fun bi _ => ?_
                  rw [Finset.sum_comm]
                  refine Finset.sum_congr rfl fun r _ => ?_
                  rw [Finset.sum_comm]
                  refine Finset.sum_congr rfl fun r' _ => (Finset.sum_mul _ _ _).symm
            _ = if q' i = q i then 1 else 0 := by
                  simp_rw [hcomp]
                  by_cases hqi : q' i = q i
                  · rw [hqi]; simp only [ite_true, true_and]
                    have htr : ∑ bi : Fin (d.b i : ℕ), ∑ r : Fin (d.r i : ℕ),
                        (src.auxiliary i).matrix (r, bi) (r, bi) = 1 := by
                      rw [Finset.sum_comm]
                      simpa [Matrix.trace, Matrix.diag, Fintype.sum_prod_type] using
                        (src.auxiliary i).normalized
                    have hcollapse :
                        (∑ bi : Fin (d.b i : ℕ), ∑ r : Fin (d.r i : ℕ), ∑ r' : Fin (d.r i : ℕ),
                          (if r' = r then (1 : ℂ) else 0) * (src.auxiliary i).matrix (r, bi) (r', bi)) =
                        ∑ bi : Fin (d.b i : ℕ), ∑ r : Fin (d.r i : ℕ),
                          (src.auxiliary i).matrix (r, bi) (r, bi) := by
                      refine Finset.sum_congr rfl fun bi _ => Finset.sum_congr rfl fun r _ => ?_
                      rw [Finset.sum_eq_single r]
                      · simp
                      · intro r' _ hr'; simp [hr']
                      · intro h; exact (h (Finset.mem_univ _)).elim
                    rw [hcollapse, htr]
                  · simp [hqi]
    _ = ∑ q : Register d.q, routed (a, q) (a', q) := by
          refine Finset.sum_congr rfl fun q _ => ?_
          rw [Finset.sum_eq_single q]
          · simp
          · intro q' _ hq'
            have ⟨i, hi⟩ : ∃ i, q' i ≠ q i := by
              by_contra hall; exact hq' (funext fun i => Classical.byContradiction fun h => hall ⟨i, h⟩)
            have h0 : ∏ j, (if q' j = q j then (1 : ℂ) else 0) = 0 :=
              Finset.prod_eq_zero (Finset.mem_univ i) (by simp [hi])
            rw [h0, mul_zero]
          · intro h; exact (h (Finset.mem_univ _)).elim

lemma sum_postState_partialTraceLeft (src : Sources d)
    (observed : Measurements d (idealSize n))
    {routed : Square (Register d.a × Register d.q)} (htr : routed.trace = 1) :
    ∑ c : Fin n → Fin 4, partialTraceLeft (postState src observed routed c) = sigmaB src := by
  ext b b'
  simp only [Matrix.sum_apply, partialTraceLeft, sigmaB, sigmaB_i, tensorMatrices, Matrix.of_apply]
  simp_rw [postState_entry]
  calc
    (∑ c : Fin n → Fin 4, ∑ a : Register d.a, ∑ q : Register d.q, ∑ q' : Register d.q,
        routed (a, q) (a, q') *
          ∏ i, ∑ r : Fin (d.r i : ℕ), ∑ r' : Fin (d.r i : ℕ),
            ((observed.repeater i 0).effect (c i)) (q' i, r') (q i, r) *
              (src.auxiliary i).matrix (r, b i) (r', b' i))
        = ∑ a : Register d.a, ∑ q : Register d.q, ∑ q' : Register d.q,
            routed (a, q) (a, q') *
              ∏ i, ∑ ci : Fin 4, ∑ r : Fin (d.r i : ℕ), ∑ r' : Fin (d.r i : ℕ),
                ((observed.repeater i 0).effect ci) (q' i, r') (q i, r) *
                  (src.auxiliary i).matrix (r, b i) (r', b' i) := by
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun a _ => ?_
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun q _ => ?_
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun q' _ => ?_
          rw [← Finset.mul_sum]
          congr 1
          exact (Fintype.prod_sum (fun i (ci : Fin 4) =>
            ∑ r : Fin (d.r i : ℕ), ∑ r' : Fin (d.r i : ℕ),
              ((observed.repeater i 0).effect ci) (q' i, r') (q i, r) *
                (src.auxiliary i).matrix (r, b i) (r', b' i))).symm
    _ = ∑ a : Register d.a, ∑ q : Register d.q, ∑ q' : Register d.q,
          routed (a, q) (a, q') *
            ∏ i, (if q' i = q i then ∑ r : Fin (d.r i : ℕ), (src.auxiliary i).matrix (r, b i) (r, b' i) else 0) := by
          refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun q _ =>
            Finset.sum_congr rfl fun q' _ => ?_
          congr 1
          refine Finset.prod_congr rfl fun i _ => ?_
          have hcomp : ∀ r r' : Fin (d.r i : ℕ),
              (∑ ci : Fin 4, ((observed.repeater i 0).effect ci) (q' i, r') (q i, r)) =
                if q' i = q i ∧ r' = r then 1 else 0 :=
            fun r r' => repeater_complete_fin4 observed i (q' i) (q i) r' r
          calc
            (∑ ci : Fin 4, ∑ r : Fin (d.r i : ℕ), ∑ r' : Fin (d.r i : ℕ),
                ((observed.repeater i 0).effect ci) (q' i, r') (q i, r) *
                  (src.auxiliary i).matrix (r, b i) (r', b' i))
                = ∑ r : Fin (d.r i : ℕ), ∑ r' : Fin (d.r i : ℕ),
                    (∑ ci : Fin 4, ((observed.repeater i 0).effect ci) (q' i, r') (q i, r)) *
                      (src.auxiliary i).matrix (r, b i) (r', b' i) := by
                  rw [Finset.sum_comm]
                  refine Finset.sum_congr rfl fun r _ => ?_
                  rw [Finset.sum_comm]
                  refine Finset.sum_congr rfl fun r' _ => (Finset.sum_mul _ _ _).symm
            _ = if q' i = q i then ∑ r : Fin (d.r i : ℕ), (src.auxiliary i).matrix (r, b i) (r, b' i) else 0 := by
                  simp_rw [hcomp]
                  by_cases hqi : q' i = q i
                  · rw [hqi]; simp only [ite_true, true_and]
                    refine Finset.sum_congr rfl fun r _ => ?_
                    rw [Finset.sum_eq_single r]
                    · simp
                    · intro r' _ hr'; simp [hr']
                    · intro h; exact (h (Finset.mem_univ _)).elim
                  · simp [hqi]
    _ = (∑ a : Register d.a, ∑ q : Register d.q, routed (a, q) (a, q)) *
          ∏ i, ∑ r : Fin (d.r i : ℕ), (src.auxiliary i).matrix (r, b i) (r, b' i) := by
          rw [Finset.sum_mul]
          refine Finset.sum_congr rfl fun a _ => ?_
          rw [Finset.sum_mul]
          refine Finset.sum_congr rfl fun q _ => ?_
          rw [Finset.sum_eq_single q]
          · simp
          · intro q' _ hq'
            have ⟨i, hi⟩ : ∃ i, q' i ≠ q i := by
              by_contra hall; exact hq' (funext fun i => Classical.byContradiction fun h => hall ⟨i, h⟩)
            have h0 : ∏ j, (if q' j = q j then ∑ r, (src.auxiliary j).matrix (r, b j) (r, b' j) else 0) = 0 :=
              Finset.prod_eq_zero (Finset.mem_univ i) (by simp [hi])
            rw [h0, mul_zero]
          · intro h; exact (h (Finset.mem_univ _)).elim
    _ = ∏ i, ∑ r : Fin (d.r i : ℕ), (src.auxiliary i).matrix (r, b i) (r, b' i) := by
          have htr' : (∑ a : Register d.a, ∑ q : Register d.q, routed (a, q) (a, q)) = 1 := by
            simpa [Matrix.trace, Matrix.diag, Fintype.sum_prod_type] using htr
          rw [htr', one_mul]

lemma sum_postState_trace (src : Sources d) (observed : Measurements d (idealSize n))
    {routed : Square (Register d.a × Register d.q)} (htr : routed.trace = 1) :
    ∑ c : Fin n → Fin 4, (postState src observed routed c).trace = 1 := by
  have h := congrArg Matrix.trace (sum_postState_partialTraceRight src observed routed)
  rw [Matrix.trace_sum, trace_partialTraceRight, htr] at h
  simpa [trace_partialTraceRight] using h

/-! ### Section 2: General Weighted Correlation Formula & Single-Site Receiver Reduction -/

lemma weighted_correlation_eq_postState (src : Sources d)
    (observed : Measurements d (idealSize n))
    (routed : Square (Register d.a × Register d.q))
    (x : Fin n → Fin 9) (z : Fin (idealSize n).receiverSettings)
    (f : (i : Fin n) → Fin 2 → ℝ) (s : (Fin n → Fin 4) → ℝ) (g : Fin (2 ^ n) → ℝ) :
    (∑ o : Outcomes n (idealSize n),
      ((∏ i, f i (o.1 i)) * s o.2.1 * g o.2.2) *
        correlations src observed routed (x, fun _ => 0, z) o) =
    ∑ c : Fin n → Fin 4, s c *
      ((tensorMatrices (fun i => povmObs (observed.reference i (x i)) (f i)) ⊗ₖ
        povmObs (observed.receiver z) g) * postState src observed routed c).trace.re := by
  set Aobs : Square (Register d.a) :=
    tensorMatrices (fun i => povmObs (observed.reference i (x i)) (f i))
  set Bobs : Square (Register d.b) := povmObs (observed.receiver z) g
  unfold correlations
  rw [Fintype.sum_prod_type]
  conv_lhs =>
    arg 2; ext a
    rw [Fintype.sum_prod_type]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun c _ => ?_
  -- Pull s c out and assemble Aobs and Bobs
  have hre_pull :
      (∑ a : Fin n → Fin 2, ∑ b : Fin (2 ^ n),
        ((∏ i, f i (a i)) * s c * g b) *
          ((jointEffect observed (x, fun _ => 0, z) (a, c, b) *
            (routed ⊗ₖ auxiliaryState src)).trace).re) =
      s c *
        ((∑ a : Fin n → Fin 2, ∑ b : Fin (2 ^ n),
          (((∏ i, f i (a i)) * g b : ℝ) : ℂ) •
            jointEffect observed (x, fun _ => 0, z) (a, c, b)) *
          (routed ⊗ₖ auxiliaryState src)).trace.re := by
    rw [Matrix.sum_mul, Matrix.trace_sum, Complex.re_sum, Finset.mul_sum]
    refine Finset.sum_congr rfl fun a _ => ?_
    rw [Matrix.sum_mul, Matrix.trace_sum, Complex.re_sum, Finset.mul_sum]
    refine Finset.sum_congr rfl fun b _ => ?_
    rw [Matrix.smul_mul, Matrix.trace_smul, smul_eq_mul, Complex.mul_re,
      Complex.ofReal_re, Complex.ofReal_im, zero_mul, sub_zero]
    ring
  change (∑ a : Fin n → Fin 2, ∑ b : Fin (2 ^ n),
      ((∏ i, f i (a i)) * s c * g b) *
        ((jointEffect observed (x, fun _ => 0, z) (a, c, b) *
          (routed ⊗ₖ auxiliaryState src)).trace).re) = _
  rw [hre_pull]
  congr 1
  apply congrArg Complex.re
  -- Show the summed joint effect matrix equals Aobs * E_c * Bobs
  have hmat :
      (∑ a : Fin n → Fin 2, ∑ b : Fin (2 ^ n),
        (((∏ i, f i (a i)) * g b : ℝ) : ℂ) •
          jointEffect observed (x, fun _ => 0, z) (a, c, b)) =
      Matrix.of fun (p p' : (Register d.a × Register d.q) × (Register d.r × Register d.b)) =>
        Aobs p.1.1 p'.1.1 *
        (∏ i, ((observed.repeater i 0).effect (c i)) (p.1.2 i, p.2.1 i) (p'.1.2 i, p'.2.1 i)) *
        Bobs p.2.2 p'.2.2 := by
    ext ⟨⟨a, q⟩, ⟨r, b⟩⟩ ⟨⟨a', q'⟩, ⟨r', b'⟩⟩
    rw [Matrix.sum_apply]
    simp_rw [Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul]
    change (∑ aa : Fin n → Fin 2, ∑ bb : Fin (2 ^ n),
        (((∏ i, f i (aa i)) * g bb : ℝ) : ℂ) *
          ((∏ i, ((observed.reference i (x i)).effect (aa i)) (a i) (a' i)) *
            (∏ i, ((observed.repeater i 0).effect (c i)) (q i, r i) (q' i, r' i)) *
            ((observed.receiver z).effect bb) b b')) =
      Aobs a a' * (∏ i, ((observed.repeater i 0).effect (c i)) (q i, r i) (q' i, r' i)) * Bobs b b'
    have hA_prod : Aobs a a' = ∑ aa : Fin n → Fin 2,
        ((∏ i, f i (aa i) : ℝ) : ℂ) *
          ∏ i, ((observed.reference i (x i)).effect (aa i)) (a i) (a' i) := by
      dsimp only [Aobs, tensorMatrices, povmObs]
      simp only [Matrix.of_apply, Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul]
      rw [Fintype.prod_sum]
      refine Finset.sum_congr rfl fun aa _ => ?_
      rw [Complex.ofReal_prod, Finset.prod_mul_distrib]
    have hB_sum : Bobs b b' = ∑ bb : Fin (2 ^ n),
        (g bb : ℂ) * ((observed.receiver z).effect bb) b b' := by
      dsimp only [Bobs, povmObs]
      rw [Matrix.sum_apply]
      refine Finset.sum_congr rfl fun bb _ => rfl
    rw [hA_prod, hB_sum]
    simp_rw [Finset.sum_mul, Finset.mul_sum, Complex.ofReal_mul]
    refine Finset.sum_congr rfl fun aa _ => Finset.sum_congr rfl fun bb _ => by ring
  rw [hmat]
  -- Contract (r, r', q, q') directly into postState_entry
  simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, Fintype.sum_prod_type, Matrix.of_apply,
    Matrix.kroneckerMap_apply, auxiliaryState]
  have hR_entry :
      (∑ a : Register d.a, ∑ b : Register d.b, ∑ a' : Register d.a, ∑ b' : Register d.b,
        Aobs a a' * Bobs b b' * postState src observed routed c (a', b') (a, b)) =
      ∑ a : Register d.a, ∑ b : Register d.b, ∑ a' : Register d.a, ∑ b' : Register d.b,
        Aobs a a' * Bobs b b' *
          ∑ q' : Register d.q, ∑ q : Register d.q,
            routed (a', q') (a, q) *
              ∏ i, ∑ r' : Fin (d.r i : ℕ), ∑ r : Fin (d.r i : ℕ),
                ((observed.repeater i 0).effect (c i)) (q i, r) (q' i, r') *
                  (src.auxiliary i).matrix (r', b' i) (r, b i) :=
    Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun b _ =>
      Finset.sum_congr rfl fun a' _ => Finset.sum_congr rfl fun b' _ =>
        congrArg (Aobs a a' * Bobs b b' * ·) (postState_entry src observed routed c a' a b' b)
  rw [hR_entry]
  -- LHS: ∑ a q r b a' q' r' b', (A a a' * ∏ E_c(q,r;q',r') * B b b') * (routed(a',q';a,q) * ∏ σ(r',b';r,b))
  -- RHS: ∑ a b a' b', (A a a' * B b b') * ∑ q' q, routed(a',q';a,q) * ∏ ∑ r' r, E_c(q,r;q',r') * σ(r',b';r,b)
  have hL :
      (∑ a : Register d.a, ∑ q : Register d.q, ∑ r : Register d.r, ∑ b : Register d.b,
        ∑ a' : Register d.a, ∑ q' : Register d.q, ∑ r' : Register d.r, ∑ b' : Register d.b,
          (Aobs a a' *
            (∏ i, ((observed.repeater i 0).effect (c i)) (q i, r i) (q' i, r' i)) * Bobs b b') *
            (routed (a', q') (a, q) * ∏ i, (src.auxiliary i).matrix (r' i, b' i) (r i, b i))) =
      ∑ a : Register d.a, ∑ b : Register d.b, ∑ a' : Register d.a, ∑ b' : Register d.b,
        (Aobs a a' * Bobs b b') *
          ∑ q' : Register d.q, ∑ q : Register d.q, routed (a', q') (a, q) *
            ∑ r' : Register d.r, ∑ r : Register d.r,
              (∏ i, ((observed.repeater i 0).effect (c i)) (q i, r i) (q' i, r' i)) *
                (∏ i, (src.auxiliary i).matrix (r' i, b' i) (r i, b i)) := by
    have hpull_b : ∀ F : Register d.q → Register d.r → Register d.b → ℂ,
        (∑ q, ∑ r, ∑ b, F q r b) = ∑ b, ∑ q, ∑ r, F q r b := by
      intro F
      rw [Finset.sum_comm]
      conv_lhs => arg 2; ext r; rw [Finset.sum_comm]
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun b _ => Finset.sum_comm
    have hpull_a' : ∀ F : Register d.q → Register d.r → Register d.a → ℂ,
        (∑ q, ∑ r, ∑ a', F q r a') = ∑ a', ∑ q, ∑ r, F q r a' := by
      intro F
      rw [Finset.sum_comm]
      conv_lhs => arg 2; ext r; rw [Finset.sum_comm]
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun a' _ => Finset.sum_comm
    refine Finset.sum_congr rfl fun a _ => ?_
    rw [hpull_b]
    refine Finset.sum_congr rfl fun b _ => ?_
    rw [hpull_a']
    refine Finset.sum_congr rfl fun a' _ => ?_
    have hinner : ∀ q : Register d.q, ∀ r : Register d.r,
        (∑ q' : Register d.q, ∑ r' : Register d.r, ∑ b' : Register d.b,
          (Aobs a a' * (∏ i, ((observed.repeater i 0).effect (c i)) (q i, r i) (q' i, r' i)) *
              Bobs b b') *
            (routed (a', q') (a, q) * ∏ i, (src.auxiliary i).matrix (r' i, b' i) (r i, b i))) =
        ∑ b' : Register d.b, ∑ q' : Register d.q, ∑ r' : Register d.r,
          (Aobs a a' * (∏ i, ((observed.repeater i 0).effect (c i)) (q i, r i) (q' i, r' i)) *
              Bobs b b') *
            (routed (a', q') (a, q) * ∏ i, (src.auxiliary i).matrix (r' i, b' i) (r i, b i)) :=
      fun q r => hpull_b _
    simp_rw [hinner]
    rw [hpull_b]
    refine Finset.sum_congr rfl fun b' _ => ?_
    rw [Finset.mul_sum]
    calc
      (∑ q : Register d.q, ∑ r : Register d.r, ∑ q' : Register d.q, ∑ r' : Register d.r,
          (Aobs a a' * (∏ i, ((observed.repeater i 0).effect (c i)) (q i, r i) (q' i, r' i)) *
              Bobs b b') *
            (routed (a', q') (a, q) * ∏ i, (src.auxiliary i).matrix (r' i, b' i) (r i, b i)))
          = ∑ q : Register d.q, ∑ q' : Register d.q, ∑ r : Register d.r, ∑ r' : Register d.r,
              (Aobs a a' * (∏ i, ((observed.repeater i 0).effect (c i)) (q i, r i) (q' i, r' i)) *
                  Bobs b b') *
                (routed (a', q') (a, q) * ∏ i, (src.auxiliary i).matrix (r' i, b' i) (r i, b i)) :=
            Finset.sum_congr rfl fun q _ => Finset.sum_comm
      _ = ∑ q' : Register d.q, ∑ q : Register d.q, ∑ r' : Register d.r, ∑ r : Register d.r,
            (Aobs a a' * (∏ i, ((observed.repeater i 0).effect (c i)) (q i, r i) (q' i, r' i)) *
                Bobs b b') *
              (routed (a', q') (a, q) * ∏ i, (src.auxiliary i).matrix (r' i, b' i) (r i, b i)) := by
            rw [Finset.sum_comm]
            refine Finset.sum_congr rfl fun q' _ => Finset.sum_congr rfl fun q _ => Finset.sum_comm
      _ = _ := by
            refine Finset.sum_congr rfl fun q' _ => ?_
            rw [Finset.mul_sum]
            refine Finset.sum_congr rfl fun q _ => ?_
            rw [Finset.mul_sum, Finset.mul_sum]
            refine Finset.sum_congr rfl fun r' _ => ?_
            rw [Finset.mul_sum, Finset.mul_sum]
            refine Finset.sum_congr rfl fun r _ => by ring
  rw [hL]
  refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun b _ =>
    Finset.sum_congr rfl fun a' _ => Finset.sum_congr rfl fun b' _ => ?_
  congr 1
  refine Finset.sum_congr rfl fun q' _ => Finset.sum_congr rfl fun q _ => ?_
  congr 1
  calc
    (∑ r' : Register d.r, ∑ r : Register d.r,
        (∏ i, ((observed.repeater i 0).effect (c i)) (q i, r i) (q' i, r' i)) *
          (∏ i, (src.auxiliary i).matrix (r' i, b' i) (r i, b i)))
        = ∑ r' : Register d.r, ∏ i, ∑ ri : Fin (d.r i : ℕ),
            ((observed.repeater i 0).effect (c i)) (q i, ri) (q' i, r' i) *
              (src.auxiliary i).matrix (r' i, b' i) (ri, b i) := by
          refine Finset.sum_congr rfl fun r' _ => ?_
          rw [Fintype.prod_sum (fun i (ri : Fin (d.r i : ℕ)) =>
            ((observed.repeater i 0).effect (c i)) (q i, ri) (q' i, r' i) *
              (src.auxiliary i).matrix (r' i, b' i) (ri, b i))]
          refine Finset.sum_congr rfl fun r _ => (Finset.prod_mul_distrib).symm
    _ = ∏ i, ∑ r'i : Fin (d.r i : ℕ), ∑ ri : Fin (d.r i : ℕ),
          ((observed.repeater i 0).effect (c i)) (q i, ri) (q' i, r'i) *
            (src.auxiliary i).matrix (r'i, b' i) (ri, b i) :=
          (Fintype.prod_sum (fun i (r'i : Fin (d.r i : ℕ)) =>
            ∑ ri : Fin (d.r i : ℕ),
              ((observed.repeater i 0).effect (c i)) (q i, ri) (q' i, r'i) *
                (src.auxiliary i).matrix (r'i, b' i) (ri, b i))).symm

def eraseSubtypeEquiv {n : ℕ} (i : Fin n) : ↥(Finset.univ.erase i) ≃ {j : Fin n // j ≠ i} where
  toFun x := ⟨x.1, (Finset.mem_erase.mp x.2).1⟩
  invFun x := ⟨x.1, Finset.mem_erase.mpr ⟨x.2, Finset.mem_univ _⟩⟩
  left_inv _ := rfl
  right_inv _ := rfl

/-! #### Single-Site Reduced Receiver POVM `siteReduceBPOVM` -/

abbrev OtherKey (d : Dimensions n) (i : Fin n) :=
  (j : {j : Fin n // j ≠ i}) → Fin (d.b j.1 : ℕ)

def siteReduceKraus (src : Sources d) (i : Fin n) (t : OtherKey d i) :
    Matrix (Register d.b) (Fin (d.b i : ℕ)) ℂ :=
  Matrix.of fun b bi =>
    (if b i = bi then (1 : ℂ) else 0) *
      ∏ j : {j : Fin n // j ≠ i}, psdSqrt (sigmaB_i_posSemidef src j.1) (b j.1) (t j)

def splitRegEquiv (dims : Fin n → ℕ+) (i : Fin n) :
    Register dims ≃ Fin (dims i : ℕ) × ((j : {j : Fin n // j ≠ i}) → Fin (dims j.1 : ℕ)) where
  toFun b := (b i, fun j => b j.1)
  invFun p j := if h : j = i then h ▸ p.1 else p.2 ⟨j, h⟩
  left_inv b := by
    funext j
    by_cases h : j = i
    · subst h; simp
    · simp [h]
  right_inv p := by
    apply Prod.ext
    · simp
    · funext j; simp [j.2]

lemma siteReduceKraus_dual_entry (src : Sources d) (i : Fin n)
    (M : Square (Register d.b)) (bi bi' : Fin (d.b i : ℕ)) :
    krausDual (siteReduceKraus src i) M bi bi' =
      ∑ b : Register d.b, ∑ b' : Register d.b,
        (if b i = bi ∧ b' i = bi' then (1 : ℂ) else 0) * M b b' *
          ∏ j : {j : Fin n // j ≠ i}, sigmaB_i src j.1 (b' j.1) (b j.1) := by
  unfold krausDual
  simp only [Matrix.sum_apply, Matrix.mul_apply, Matrix.conjTranspose_apply, siteReduceKraus,
    Matrix.of_apply]
  have h1 :
      (∑ t : OtherKey d i, ∑ b' : Register d.b,
        (∑ b : Register d.b,
          star ((if b i = bi then (1 : ℂ) else 0) *
            ∏ j : {j : Fin n // j ≠ i}, psdSqrt (sigmaB_i_posSemidef src j.1) (b j.1) (t j)) *
            M b b') *
          ((if b' i = bi' then (1 : ℂ) else 0) *
            ∏ j : {j : Fin n // j ≠ i}, psdSqrt (sigmaB_i_posSemidef src j.1) (b' j.1) (t j))) =
      ∑ b : Register d.b, ∑ b' : Register d.b,
        (if b i = bi ∧ b' i = bi' then (1 : ℂ) else 0) * M b b' *
          ∑ t : OtherKey d i,
            (∏ j : {j : Fin n // j ≠ i},
              star (psdSqrt (sigmaB_i_posSemidef src j.1) (b j.1) (t j))) *
              (∏ j : {j : Fin n // j ≠ i},
                psdSqrt (sigmaB_i_posSemidef src j.1) (b' j.1) (t j)) := by
    have hinner : ∀ t : OtherKey d i,
        (∑ b' : Register d.b,
          (∑ b : Register d.b,
            star ((if b i = bi then (1 : ℂ) else 0) *
              ∏ j : {j : Fin n // j ≠ i}, psdSqrt (sigmaB_i_posSemidef src j.1) (b j.1) (t j)) *
              M b b') *
            ((if b' i = bi' then (1 : ℂ) else 0) *
              ∏ j : {j : Fin n // j ≠ i}, psdSqrt (sigmaB_i_posSemidef src j.1) (b' j.1) (t j))) =
        ∑ b : Register d.b, ∑ b' : Register d.b,
          ((if b i = bi ∧ b' i = bi' then (1 : ℂ) else 0) * M b b') *
            ((∏ j : {j : Fin n // j ≠ i},
                star (psdSqrt (sigmaB_i_posSemidef src j.1) (b j.1) (t j))) *
              (∏ j : {j : Fin n // j ≠ i},
                psdSqrt (sigmaB_i_posSemidef src j.1) (b' j.1) (t j))) := by
      intro t
      simp_rw [Finset.sum_mul]
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun b _ => Finset.sum_congr rfl fun b' _ => ?_
      rw [star_mul', star_prod]
      by_cases hbi : b i = bi <;> by_cases hbi' : b' i = bi' <;> simp [hbi, hbi'] <;> ring
    simp_rw [hinner]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun b _ => ?_
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun b' _ => (Finset.mul_sum _ _ _).symm
  rw [h1]
  refine Finset.sum_congr rfl fun b _ => Finset.sum_congr rfl fun b' _ => ?_
  congr 1
  have hprod :
      (∑ t : OtherKey d i,
        (∏ j : {j : Fin n // j ≠ i},
          star (psdSqrt (sigmaB_i_posSemidef src j.1) (b j.1) (t j))) *
          (∏ j : {j : Fin n // j ≠ i},
            psdSqrt (sigmaB_i_posSemidef src j.1) (b' j.1) (t j))) =
      ∏ j : {j : Fin n // j ≠ i},
        ∑ tj : Fin (d.b j.1 : ℕ),
          psdSqrt (sigmaB_i_posSemidef src j.1) (b' j.1) tj *
            star (psdSqrt (sigmaB_i_posSemidef src j.1) (b j.1) tj) := by
    rw [Fintype.prod_sum]
    refine Finset.sum_congr rfl fun t _ => ?_
    rw [← Finset.prod_mul_distrib]
    exact Finset.prod_congr rfl fun j _ => mul_comm _ _
  rw [hprod]
  refine Finset.prod_congr rfl fun j _ => ?_
  have hsq := congrFun (congrFun (psdSqrt_mul_self (sigmaB_i_posSemidef src j.1)) (b' j.1)) (b j.1)
  rw [← hsq, Matrix.mul_apply]
  refine Finset.sum_congr rfl fun tj _ => ?_
  have hh := congrFun (congrFun (psdSqrt_herm (sigmaB_i_posSemidef src j.1)).eq tj) (b j.1)
  rw [Matrix.conjTranspose_apply] at hh
  rw [← hh]

lemma siteReduceKraus_complete (src : Sources d) (i : Fin n) :
    krausDual (siteReduceKraus src i) 1 = 1 := by
  ext bi bi'
  rw [siteReduceKraus_dual_entry]
  simp only [Matrix.one_apply]
  have hdiag :
      (∑ b : Register d.b, ∑ b' : Register d.b,
        (if b i = bi ∧ b' i = bi' then (1 : ℂ) else 0) * (if b = b' then 1 else 0) *
          ∏ j : {j : Fin n // j ≠ i}, sigmaB_i src j.1 (b' j.1) (b j.1)) =
      ∑ b : Register d.b,
        (if b i = bi ∧ b i = bi' then (1 : ℂ) else 0) *
          ∏ j : {j : Fin n // j ≠ i}, sigmaB_i src j.1 (b j.1) (b j.1) := by
    refine Finset.sum_congr rfl fun b _ => ?_
    rw [Finset.sum_eq_single b]
    · simp
    · intro b' _ hb'; simp [Ne.symm hb']
    · intro h; exact (h (Finset.mem_univ _)).elim
  rw [hdiag]
  by_cases hbb : bi = bi'
  · subst hbb
    simp only [and_self, ite_true]
    have hsum :
        (∑ b : Register d.b, (if b i = bi then (1 : ℂ) else 0) *
          ∏ j : {j : Fin n // j ≠ i}, sigmaB_i src j.1 (b j.1) (b j.1)) =
        ∑ p : Fin (d.b i : ℕ) × OtherKey d i,
          (if p.1 = bi then (1 : ℂ) else 0) *
            ∏ j : {j : Fin n // j ≠ i}, sigmaB_i src j.1 (p.2 j) (p.2 j) :=
      Fintype.sum_equiv (splitRegEquiv d.b i) _ _ (fun _ => rfl)
    rw [hsum, Fintype.sum_prod_type, Finset.sum_eq_single bi]
    · simp only [ite_true, one_mul]
      rw [← Fintype.prod_sum (fun (j : {j : Fin n // j ≠ i}) (bj : Fin (d.b j.1 : ℕ)) =>
        sigmaB_i src j.1 bj bj)]
      exact Finset.prod_eq_one fun j _ => by
        simpa [Matrix.trace, Matrix.diag] using sigmaB_i_trace src j.1
    · intro b0 _ hb0; simp [hb0]
    · intro h; exact (h (Finset.mem_univ _)).elim
  · simp only [hbb, ite_false]
    refine Finset.sum_eq_zero fun b _ => ?_
    have hnot : ¬ (b i = bi ∧ b i = bi') := fun ⟨h1, h2⟩ => hbb (h1.symm.trans h2)
    simp [hnot]

def siteReduceBPOVM {α : Type} [Fintype α] (src : Sources d) (i : Fin n)
    (p : POVM (Register d.b) α) : POVM (Fin (d.b i : ℕ)) α where
  effect a := krausDual (siteReduceKraus src i) (p.effect a)
  positive a := krausDual_posSemidef _ (p.positive a)
  complete := by
    have hsum : (∑ a : α, krausDual (siteReduceKraus src i) (p.effect a)) =
        krausDual (siteReduceKraus src i) (∑ a : α, p.effect a) := by
      unfold krausDual
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun t _ => ?_
      rw [Matrix.mul_sum, Matrix.sum_mul]
    rw [hsum, p.complete, siteReduceKraus_complete]

lemma povmObs_siteReduceBPOVM {α : Type} [Fintype α] (src : Sources d) (i : Fin n)
    (p : POVM (Register d.b) α) (w : α → ℝ) :
    povmObs (siteReduceBPOVM src i p) w = krausDual (siteReduceKraus src i) (povmObs p w) := by
  unfold povmObs siteReduceBPOVM krausDual
  simp only
  simp_rw [Finset.smul_sum]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun t _ => ?_
  rw [Matrix.mul_sum, Matrix.sum_mul]
  refine Finset.sum_congr rfl fun a _ => by simp [Matrix.mul_smul, Matrix.smul_mul]

lemma trace_siteReduce_bipartite (src : Sources d) (i : Fin n)
    (A : (j : Fin n) → Square (Fin (d.a j : ℕ)))
    (hA_other : ∀ j, j ≠ i → A j = 1)
    (M : Square (Register d.b))
    (Y : (j : Fin n) → Square (Fin (d.a j : ℕ) × Fin (d.b j : ℕ)))
    (hY_other : ∀ j, j ≠ i → partialTraceLeft (Y j) = sigmaB_i src j) :
    ((tensorMatrices A ⊗ₖ M) * tensorBipartite Y).trace =
      ((A i ⊗ₖ krausDual (siteReduceKraus src i) M) * Y i).trace := by
  simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, Fintype.sum_prod_type,
    Matrix.kroneckerMap_apply, tensorMatrices, tensorBipartite, Matrix.of_apply]
  have hRHS_entry :
      (∑ ai : Fin (d.a i : ℕ), ∑ bi : Fin (d.b i : ℕ), ∑ a'i : Fin (d.a i : ℕ), ∑ bi' : Fin (d.b i : ℕ),
        A i ai a'i * krausDual (siteReduceKraus src i) M bi bi' * Y i (a'i, bi') (ai, bi)) =
      ∑ ai : Fin (d.a i : ℕ), ∑ bi : Fin (d.b i : ℕ), ∑ a'i : Fin (d.a i : ℕ), ∑ bi' : Fin (d.b i : ℕ),
        A i ai a'i *
          (∑ b : Register d.b, ∑ b' : Register d.b,
            (if b i = bi ∧ b' i = bi' then (1 : ℂ) else 0) * M b b' *
              ∏ j : {j : Fin n // j ≠ i}, sigmaB_i src j.1 (b' j.1) (b j.1)) *
          Y i (a'i, bi') (ai, bi) :=
    Finset.sum_congr rfl fun ai _ => Finset.sum_congr rfl fun bi _ =>
      Finset.sum_congr rfl fun a'i _ => Finset.sum_congr rfl fun bi' _ => by
        rw [siteReduceKraus_dual_entry]
  rw [hRHS_entry]
  -- On LHS, sum over (a, a') first for fixed (b, b')
  have hA_collapse : ∀ b b' : Register d.b,
      (∑ a : Register d.a, ∑ a' : Register d.a,
        (∏ j, A j (a j) (a' j)) * (∏ j, Y j (a' j, b' j) (a j, b j))) =
      (∑ ai : Fin (d.a i : ℕ), ∑ a'i : Fin (d.a i : ℕ),
        A i ai a'i * Y i (a'i, b' i) (ai, b i)) *
        ∏ j : {j : Fin n // j ≠ i}, sigmaB_i src j.1 (b' j.1) (b j.1) := by
    intro b b'
    calc
      (∑ a : Register d.a, ∑ a' : Register d.a,
          (∏ j, A j (a j) (a' j)) * (∏ j, Y j (a' j, b' j) (a j, b j)))
          = ∑ a : Register d.a, ∏ j, ∑ a'j : Fin (d.a j : ℕ),
              A j (a j) a'j * Y j (a'j, b' j) (a j, b j) := by
            refine Finset.sum_congr rfl fun a _ => ?_
            rw [Fintype.prod_sum (fun j (a'j : Fin (d.a j : ℕ)) =>
              A j (a j) a'j * Y j (a'j, b' j) (a j, b j))]
            refine Finset.sum_congr rfl fun a' _ => (Finset.prod_mul_distrib).symm
      _ = ∏ j, ∑ aj : Fin (d.a j : ℕ), ∑ a'j : Fin (d.a j : ℕ),
            A j aj a'j * Y j (a'j, b' j) (aj, b j) :=
          (Fintype.prod_sum (fun j (aj : Fin (d.a j : ℕ)) =>
            ∑ a'j : Fin (d.a j : ℕ), A j aj a'j * Y j (a'j, b' j) (aj, b j))).symm
      _ = (∑ ai : Fin (d.a i : ℕ), ∑ a'i : Fin (d.a i : ℕ),
            A i ai a'i * Y i (a'i, b' i) (ai, b i)) *
          ∏ j ∈ Finset.univ.erase i, ∑ aj : Fin (d.a j : ℕ), ∑ a'j : Fin (d.a j : ℕ),
            A j aj a'j * Y j (a'j, b' j) (aj, b j) :=
          (Finset.mul_prod_erase Finset.univ _ (Finset.mem_univ i)).symm
      _ = (∑ ai : Fin (d.a i : ℕ), ∑ a'i : Fin (d.a i : ℕ),
            A i ai a'i * Y i (a'i, b' i) (ai, b i)) *
          ∏ j : {j : Fin n // j ≠ i}, sigmaB_i src j.1 (b' j.1) (b j.1) := by
          congr 1
          rw [← Finset.prod_attach (s := Finset.univ.erase i)]
          refine Finset.prod_equiv (eraseSubtypeEquiv i) (fun _ => by simp) fun x _ => ?_
          have hne : x.1 ≠ i := (Finset.mem_erase.mp x.2).1
          change (∑ aj : Fin (d.a x.1 : ℕ), ∑ a'j : Fin (d.a x.1 : ℕ),
              A x.1 aj a'j * Y x.1 (a'j, b' x.1) (aj, b x.1)) =
            sigmaB_i src x.1 (b' x.1) (b x.1)
          rw [hA_other x.1 hne, ← hY_other x.1 hne]
          simp only [partialTraceLeft, Matrix.of_apply, Matrix.one_apply]
          refine Finset.sum_congr rfl fun aj _ => ?_
          rw [Finset.sum_eq_single aj]
          · simp
          · intro a'j _ ha'; simp [Ne.symm ha']
          · intro h; exact (h (Finset.mem_univ _)).elim
  -- Rearrange LHS sums to ∑ b, ∑ b', M b b' * (∑ a, ∑ a', ...)
  have hLHS :
      (∑ a : Register d.a, ∑ b : Register d.b, ∑ a' : Register d.a, ∑ b' : Register d.b,
        ((∏ j, A j (a j) (a' j)) * M b b') * ∏ j, Y j (a' j, b' j) (a j, b j)) =
      ∑ b : Register d.b, ∑ b' : Register d.b, M b b' *
        ((∑ ai : Fin (d.a i : ℕ), ∑ a'i : Fin (d.a i : ℕ),
          A i ai a'i * Y i (a'i, b' i) (ai, b i)) *
          ∏ j : {j : Fin n // j ≠ i}, sigmaB_i src j.1 (b' j.1) (b j.1)) := by
    calc
      (∑ a : Register d.a, ∑ b : Register d.b, ∑ a' : Register d.a, ∑ b' : Register d.b,
          ((∏ j, A j (a j) (a' j)) * M b b') * ∏ j, Y j (a' j, b' j) (a j, b j))
          = ∑ b : Register d.b, ∑ a : Register d.a, ∑ b' : Register d.b, ∑ a' : Register d.a,
              ((∏ j, A j (a j) (a' j)) * M b b') * ∏ j, Y j (a' j, b' j) (a j, b j) := by
            rw [Finset.sum_comm]
            refine Finset.sum_congr rfl fun b _ => Finset.sum_congr rfl fun a _ => Finset.sum_comm
      _ = ∑ b : Register d.b, ∑ b' : Register d.b, M b b' *
            (∑ a : Register d.a, ∑ a' : Register d.a,
              (∏ j, A j (a j) (a' j)) * ∏ j, Y j (a' j, b' j) (a j, b j)) := by
            refine Finset.sum_congr rfl fun b _ => ?_
            rw [Finset.sum_comm]
            refine Finset.sum_congr rfl fun b' _ => ?_
            rw [Finset.mul_sum]
            refine Finset.sum_congr rfl fun a _ => ?_
            rw [Finset.mul_sum]
            refine Finset.sum_congr rfl fun a' _ => by ring
      _ = _ := by
            refine Finset.sum_congr rfl fun b _ => Finset.sum_congr rfl fun b' _ => ?_
            rw [hA_collapse b b']
  rw [hLHS]
  -- Simplify RHS by collapsing bi = b i and bi' = b' i
  symm
  calc
    (∑ ai : Fin (d.a i : ℕ), ∑ bi : Fin (d.b i : ℕ), ∑ a'i : Fin (d.a i : ℕ), ∑ bi' : Fin (d.b i : ℕ),
        A i ai a'i *
          (∑ b : Register d.b, ∑ b' : Register d.b,
            (if b i = bi ∧ b' i = bi' then (1 : ℂ) else 0) * M b b' *
              ∏ j : {j : Fin n // j ≠ i}, sigmaB_i src j.1 (b' j.1) (b j.1)) *
          Y i (a'i, bi') (ai, bi))
        = ∑ bi : Fin (d.b i : ℕ), ∑ bi' : Fin (d.b i : ℕ),
            (∑ ai : Fin (d.a i : ℕ), ∑ a'i : Fin (d.a i : ℕ), A i ai a'i * Y i (a'i, bi') (ai, bi)) *
              (∑ b : Register d.b, ∑ b' : Register d.b,
                (if b i = bi ∧ b' i = bi' then (1 : ℂ) else 0) * M b b' *
                  ∏ j : {j : Fin n // j ≠ i}, sigmaB_i src j.1 (b' j.1) (b j.1)) := by
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun bi _ => ?_
          conv_lhs => arg 2; ext ai; rw [Finset.sum_comm]
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun bi' _ => ?_
          rw [Finset.sum_mul]
          refine Finset.sum_congr rfl fun ai _ => ?_
          rw [Finset.sum_mul]
          refine Finset.sum_congr rfl fun a'i _ => by ring
    _ = ∑ b : Register d.b, ∑ b' : Register d.b,
          ∑ bi : Fin (d.b i : ℕ), ∑ bi' : Fin (d.b i : ℕ),
            (if b i = bi ∧ b' i = bi' then (1 : ℂ) else 0) *
              (M b b' *
                ((∑ ai : Fin (d.a i : ℕ), ∑ a'i : Fin (d.a i : ℕ),
                  A i ai a'i * Y i (a'i, bi') (ai, bi)) *
                  ∏ j : {j : Fin n // j ≠ i}, sigmaB_i src j.1 (b' j.1) (b j.1))) := by
          have h1 :
              (∑ bi : Fin (d.b i : ℕ), ∑ bi' : Fin (d.b i : ℕ),
                (∑ ai : Fin (d.a i : ℕ), ∑ a'i : Fin (d.a i : ℕ), A i ai a'i * Y i (a'i, bi') (ai, bi)) *
                  (∑ b : Register d.b, ∑ b' : Register d.b,
                    (if b i = bi ∧ b' i = bi' then (1 : ℂ) else 0) * M b b' *
                      ∏ j : {j : Fin n // j ≠ i}, sigmaB_i src j.1 (b' j.1) (b j.1))) =
              ∑ bi : Fin (d.b i : ℕ), ∑ bi' : Fin (d.b i : ℕ), ∑ b : Register d.b, ∑ b' : Register d.b,
                (if b i = bi ∧ b' i = bi' then (1 : ℂ) else 0) *
                  (M b b' *
                    ((∑ ai : Fin (d.a i : ℕ), ∑ a'i : Fin (d.a i : ℕ),
                      A i ai a'i * Y i (a'i, bi') (ai, bi)) *
                      ∏ j : {j : Fin n // j ≠ i}, sigmaB_i src j.1 (b' j.1) (b j.1))) := by
            refine Finset.sum_congr rfl fun bi _ => Finset.sum_congr rfl fun bi' _ => ?_
            rw [Finset.mul_sum]
            refine Finset.sum_congr rfl fun b _ => ?_
            rw [Finset.mul_sum]
            refine Finset.sum_congr rfl fun b' _ => by ring
          rw [h1, sum_swap_2x2]
    _ = ∑ b : Register d.b, ∑ b' : Register d.b, M b b' *
          ((∑ ai : Fin (d.a i : ℕ), ∑ a'i : Fin (d.a i : ℕ),
            A i ai a'i * Y i (a'i, b' i) (ai, b i)) *
            ∏ j : {j : Fin n // j ≠ i}, sigmaB_i src j.1 (b' j.1) (b j.1)) := by
          refine Finset.sum_congr rfl fun b _ => Finset.sum_congr rfl fun b' _ => ?_
          rw [Finset.sum_eq_single (b i)]
          · rw [Finset.sum_eq_single (b' i)]
            · simp
            · intro bi' _ hbi'; simp [Ne.symm hbi']
            · intro h; exact (h (Finset.mem_univ _)).elim
          · intro bi _ hbi
            exact Finset.sum_eq_zero fun bi' _ => by simp [Ne.symm hbi]
          · intro h; exact (h (Finset.mem_univ _)).elim

lemma weighted_correlation_single_site (src : Sources d)
    (observed : Measurements d (idealSize n)) (i : Fin n)
    (x : Fin n → Fin 9) (z : Fin (idealSize n).receiverSettings)
    (f_i : Fin 2 → ℝ) (s_i : Fin 4 → ℝ) (g : Fin (2 ^ n) → ℝ) :
    (∑ o : Outcomes n (idealSize n),
      (f_i (o.1 i) * s_i (o.2.1 i) * g o.2.2) *
        correlations src observed (inputState src) (x, fun _ => 0, z) o) =
    ∑ c_i : Fin 4, s_i c_i *
      ((povmObs (observed.reference i (x i)) f_i ⊗ₖ
        povmObs (siteReduceBPOVM src i (observed.receiver z)) g) *
        sitePostState src observed i c_i).trace.re := by
  let f : (j : Fin n) → Fin 2 → ℝ := fun j o => if j = i then f_i o else 1
  have hprod_f : ∀ a : Fin n → Fin 2, (∏ j : Fin n, f j (a j)) = f_i (a i) := by
    intro a
    rw [Finset.prod_eq_single i]
    · simp [f]
    · intro j _ hj; simp [f, hj]
    · intro h; exact (h (Finset.mem_univ _)).elim
  have hlhs_eq :
      (∑ o : Outcomes n (idealSize n),
        (f_i (o.1 i) * s_i (o.2.1 i) * g o.2.2) *
          correlations src observed (inputState src) (x, fun _ => 0, z) o) =
      ∑ o : Outcomes n (idealSize n),
        ((∏ j, f j (o.1 j)) * s_i (o.2.1 i) * g o.2.2) *
          correlations src observed (inputState src) (x, fun _ => 0, z) o := by
    refine Finset.sum_congr rfl fun o _ => by rw [hprod_f o.1]
  rw [hlhs_eq, weighted_correlation_eq_postState src observed (inputState src) x z f (fun c => s_i (c i)) g]
  -- Split ∑ c : Fin n → Fin 4 into ∑ c_i : Fin 4, ∑ c_other
  let e : (Fin n → Fin 4) ≃ Fin 4 × ({j : Fin n // j ≠ i} → Fin 4) :=
    { toFun := fun c => (c i, fun j => c j.1)
      invFun := fun p j => if h : j = i then p.1 else p.2 ⟨j, h⟩
      left_inv := fun c => by funext j; by_cases h : j = i <;> simp [h]
      right_inv := fun p => Prod.ext (by simp) (funext fun j => by simp [j.2]) }
  let A_full : Square (Register d.a) :=
    tensorMatrices (fun j => povmObs (observed.reference j (x j)) (f j))
  let B_full : Square (Register d.b) := povmObs (observed.receiver z) g
  have hsum_e :
      (∑ c : Fin n → Fin 4, s_i (c i) *
        ((A_full ⊗ₖ B_full) * postState src observed (inputState src) c).trace.re) =
      ∑ p : Fin 4 × ({j : Fin n // j ≠ i} → Fin 4), s_i p.1 *
        ((A_full ⊗ₖ B_full) * postState src observed (inputState src) (e.symm p)).trace.re :=
    Fintype.sum_equiv e _ _ fun c => by
      have he : e.symm (e c) = c := e.symm_apply_apply c
      rw [he]; rfl
  change (∑ c : Fin n → Fin 4, s_i (c i) *
      ((A_full ⊗ₖ B_full) * postState src observed (inputState src) c).trace.re) = _
  rw [hsum_e, Fintype.sum_prod_type]
  refine Finset.sum_congr rfl fun c_i _ => ?_
  dsimp only
  rw [← Finset.mul_sum, ← Complex.re_sum, ← Matrix.trace_sum, ← Matrix.mul_sum]
  congr 1
  apply congrArg Complex.re
  -- Sum of tensorBipartite over c_other equals tensorBipartite with sitePostState i c_i and sigmaB_i on j ≠ i
  have hsum_post :
      (∑ c_other : {j : Fin n // j ≠ i} → Fin 4,
        postState src observed (inputState src) (e.symm (c_i, c_other))) =
      tensorBipartite (fun j =>
        if h : j = i then h ▸ sitePostState src observed i c_i
        else ∑ cj : Fin 4, sitePostState src observed j cj) := by
    ext ⟨a, b⟩ ⟨a', b'⟩
    simp only [Matrix.sum_apply, postState_inputState, tensorBipartite, Matrix.of_apply]
    have hfactor : ∀ c_other : {j : Fin n // j ≠ i} → Fin 4,
        (∏ j : Fin n, sitePostState src observed j (e.symm (c_i, c_other) j) (a j, b j) (a' j, b' j)) =
        sitePostState src observed i c_i (a i, b i) (a' i, b' i) *
          ∏ j : {j : Fin n // j ≠ i},
            sitePostState src observed j.1 (c_other j) (a j.1, b j.1) (a' j.1, b' j.1) := by
      intro c_other
      rw [← Finset.mul_prod_erase Finset.univ _ (Finset.mem_univ i)]
      have hi : e.symm (c_i, c_other) i = c_i := by simp [e]
      rw [hi]
      congr 1
      rw [← Finset.prod_attach (s := Finset.univ.erase i)]
      refine Finset.prod_equiv (eraseSubtypeEquiv i) (fun _ => by simp) fun x _ => ?_
      have hne : x.1 ≠ i := (Finset.mem_erase.mp x.2).1
      have hj : e.symm (c_i, c_other) x.1 = c_other ⟨x.1, hne⟩ := by simp [e, hne]
      rw [hj]; rfl
    simp_rw [hfactor, ← Finset.mul_sum]
    have hprod_other :
        (∑ c_other : {j : Fin n // j ≠ i} → Fin 4,
          ∏ j : {j : Fin n // j ≠ i},
            sitePostState src observed j.1 (c_other j) (a j.1, b j.1) (a' j.1, b' j.1)) =
        ∏ j : {j : Fin n // j ≠ i}, ∑ cj : Fin 4,
          sitePostState src observed j.1 cj (a j.1, b j.1) (a' j.1, b' j.1) :=
      (Fintype.prod_sum (fun (j : {j : Fin n // j ≠ i}) (cj : Fin 4) =>
        sitePostState src observed j.1 cj (a j.1, b j.1) (a' j.1, b' j.1))).symm
    rw [hprod_other]
    rw [← Finset.mul_prod_erase Finset.univ _ (Finset.mem_univ i)]
    simp only [dite_true]
    congr 1
    rw [← Finset.prod_attach (s := Finset.univ.erase i)]
    refine Finset.prod_equiv (eraseSubtypeEquiv i).symm (fun _ => by simp) fun x _ => ?_
    have hne : ((eraseSubtypeEquiv i).symm x).1 ≠ i := x.2
    simp only [hne, dite_false]
    exact (Matrix.sum_apply _ _ _ _).symm
  rw [hsum_post]
  -- Now apply trace_siteReduce_bipartite
  let A : (j : Fin n) → Square (Fin (d.a j : ℕ)) :=
    fun j => povmObs (observed.reference j (x j)) (f j)
  have hA_other : ∀ j, j ≠ i → A j = 1 := by
    intro j hj
    dsimp only [A, f, povmObs]
    simp only [hj, ite_false, Complex.ofReal_one, one_smul, (observed.reference j (x j)).complete]
  have hA_i : A i = povmObs (observed.reference i (x i)) f_i := by
    dsimp only [A, f, povmObs]; simp
  let Y : (j : Fin n) → Square (Fin (d.a j : ℕ) × Fin (d.b j : ℕ)) :=
    fun j =>
      if h : j = i then h ▸ sitePostState src observed i c_i
      else ∑ cj : Fin 4, sitePostState src observed j cj
  have hY_i : Y i = sitePostState src observed i c_i := by simp [Y]
  have hY_other : ∀ j, j ≠ i → partialTraceLeft (Y j) = sigmaB_i src j := by
    intro j hj
    simp only [Y, hj, dite_false]
    have hpt : partialTraceLeft (∑ cj : Fin 4, sitePostState src observed j cj) =
        ∑ cj : Fin 4, partialTraceLeft (sitePostState src observed j cj) := by
      ext b1 b2
      simp only [partialTraceLeft, Matrix.of_apply, Matrix.sum_apply]
      exact Finset.sum_comm
    rw [hpt, sum_sitePostState_partialTraceLeft]
  have htr := trace_siteReduce_bipartite src i A hA_other (povmObs (observed.receiver z) g) Y hY_other
  rw [hA_i, hY_i, ← povmObs_siteReduceBPOVM src i (observed.receiver z) g] at htr
  exact htr

/-! ### Section 3: Canonical Physical Observables & Product Interfaces `canonicalInterfaces` -/

def refObs (observed : Measurements d (idealSize n)) (i : Fin n) (s : Fin 9) :
    Square (Fin (d.a i : ℕ)) :=
  povmObs (observed.reference i s) signBit

lemma refObs_herm (observed : Measurements d (idealSize n)) (i : Fin n) (s : Fin 9) :
    (refObs observed i s).IsHermitian :=
  povmObs_herm _ _

lemma refObs_sq_le_one (observed : Measurements d (idealSize n)) (i : Fin n) (s : Fin 9) :
    (1 - refObs observed i s * refObs observed i s).PosSemidef :=
  povmObs_sq_le_one _ _ (fun b => by
    change |if (b : Fin 2) = 0 then (1 : ℝ) else -1| ≤ 1
    split_ifs <;> norm_num)

def refHat (observed : Measurements d (idealSize n)) (i : Fin n) (s : Fin 9) :
    Square (Fin (d.a i : ℕ)) :=
  signMat (refObs_herm observed i s)

lemma refHat_herm (observed : Measurements d (idealSize n)) (i : Fin n) (s : Fin 9) :
    (refHat observed i s).IsHermitian :=
  signMat_herm _

lemma refHat_sq (observed : Measurements d (idealSize n)) (i : Fin n) (s : Fin 9) :
    refHat observed i s * refHat observed i s = 1 :=
  signMat_sq _

/-- Reference observable indexed by `q : Fin 4` (`0 → 1`, `1 → X`, `2 → Z`, `3 → Y`). -/
def refObs4 (observed : Measurements d (idealSize n)) (i : Fin n) (q : Fin 4) :
    Square (Fin (d.a i : ℕ)) :=
  if q = 0 then 1 else refObs observed i (refSettingOf4 q)

def refHat4 (observed : Measurements d (idealSize n)) (i : Fin n) (q : Fin 4) :
    Square (Fin (d.a i : ℕ)) :=
  if q = 0 then 1 else refHat observed i (refSettingOf4 q)

lemma refObs4_eq_povmObs (observed : Measurements d (idealSize n)) (i : Fin n) (q : Fin 4) :
    refObs4 observed i q =
      povmObs (observed.reference i (refSettingOf4 q))
        (fun a => if q = 0 then 1 else signBit a) := by
  by_cases hq : q = 0
  · subst hq
    simp only [refObs4, povmObs, ite_true, Complex.ofReal_one, one_smul]
    exact ((observed.reference i (refSettingOf4 0)).complete).symm
  · simp [refObs4, refObs, hq]

lemma refObs4_herm (observed : Measurements d (idealSize n)) (i : Fin n) (q : Fin 4) :
    (refObs4 observed i q).IsHermitian := by
  unfold refObs4; split_ifs
  · exact Matrix.isHermitian_one
  · exact refObs_herm _ _ _

lemma refObs4_sq_le_one (observed : Measurements d (idealSize n)) (i : Fin n) (q : Fin 4) :
    (1 - refObs4 observed i q * refObs4 observed i q).PosSemidef := by
  unfold refObs4; split_ifs
  · simp [Matrix.PosSemidef.zero]
  · exact refObs_sq_le_one _ _ _

lemma refHat4_herm (observed : Measurements d (idealSize n)) (i : Fin n) (q : Fin 4) :
    (refHat4 observed i q).IsHermitian := by
  unfold refHat4; split_ifs
  · exact Matrix.isHermitian_one
  · exact refHat_herm _ _ _

lemma refHat4_sq (observed : Measurements d (idealSize n)) (i : Fin n) (q : Fin 4) :
    refHat4 observed i q * refHat4 observed i q = 1 := by
  unfold refHat4; split_ifs
  · simp
  · exact refHat_sq _ _ _

/-- Reduced single-site receiver observable on `B_i` for `q3 : Fin 3` (`0 → Z, 1 → X, 2 → Y`). -/
def bobPOVM (src : Sources d) (observed : Measurements d (idealSize n))
    (i : Fin n) (q3 : Fin 3) : POVM (Fin (d.b i : ℕ)) (Fin (2 ^ n)) :=
  siteReduceBPOVM src i (observed.receiver (prodSetting (fun _ => q3)))

def bobObs (src : Sources d) (observed : Measurements d (idealSize n))
    (i : Fin n) (q3 : Fin 3) : Square (Fin (d.b i : ℕ)) :=
  povmObs (bobPOVM src observed i q3) (fun b => signBit ((qubitsEquiv n).symm b i))

lemma bobObs_herm (src : Sources d) (observed : Measurements d (idealSize n))
    (i : Fin n) (q3 : Fin 3) : (bobObs src observed i q3).IsHermitian :=
  povmObs_herm _ _

lemma bobObs_sq_le_one (src : Sources d) (observed : Measurements d (idealSize n))
    (i : Fin n) (q3 : Fin 3) :
    (1 - bobObs src observed i q3 * bobObs src observed i q3).PosSemidef :=
  povmObs_sq_le_one _ _ (fun b => by
    generalize hx : (qubitsEquiv n).symm b i = bit; fin_cases bit <;> simp [signBit])

def bobHat (src : Sources d) (observed : Measurements d (idealSize n))
    (i : Fin n) (q3 : Fin 3) : Square (Fin (d.b i : ℕ)) :=
  signMat (bobObs_herm src observed i q3)

lemma bobHat_herm (src : Sources d) (observed : Measurements d (idealSize n))
    (i : Fin n) (q3 : Fin 3) : (bobHat src observed i q3).IsHermitian :=
  signMat_herm _

lemma bobHat_sq (src : Sources d) (observed : Measurements d (idealSize n))
    (i : Fin n) (q3 : Fin 3) : bobHat src observed i q3 * bobHat src observed i q3 = 1 :=
  signMat_sq _

/-- Full-register receiver product-Pauli observable for `Q : Fin n → Fin 4`. -/
def fullBobObs (observed : Measurements d (idealSize n)) (Q : Fin n → Fin 4) :
    Square (Register d.b) :=
  povmObs (observed.receiver (prodSetting (fun i => pauli3Of4 (Q i))))
    (fun b => ∏ i, if Q i = 0 then (1 : ℝ) else signBit ((qubitsEquiv n).symm b i))

lemma fullBobObs_herm (observed : Measurements d (idealSize n)) (Q : Fin n → Fin 4) :
    (fullBobObs observed Q).IsHermitian :=
  povmObs_herm _ _

lemma fullBobObs_sq_le_one (observed : Measurements d (idealSize n)) (Q : Fin n → Fin 4) :
    (1 - fullBobObs observed Q * fullBobObs observed Q).PosSemidef := by
  refine povmObs_sq_le_one _ _ fun b => ?_
  rw [Finset.abs_prod]
  refine le_of_eq (Finset.prod_eq_one fun i _ => ?_)
  by_cases hq : Q i = 0
  · simp [hq]
  · simp only [hq, ite_false]
    generalize hx : (qubitsEquiv n).symm b i = bit
    fin_cases bit <;> simp [signBit]

/-! #### Canonical Channels and Interfaces -/

def refChannel (observed : Measurements d (idealSize n)) (i : Fin n) :
    Channel (Fin (d.a i : ℕ)) Qubit :=
  swapChannel (refHat observed i 1) (refHat observed i 0)
    (refHat_herm observed i 1) (refHat_sq observed i 1)
    (refHat_herm observed i 0) (refHat_sq observed i 0)

def bobChannel (src : Sources d) (observed : Measurements d (idealSize n)) (i : Fin n) :
    Channel (Fin (d.b i : ℕ)) Qubit :=
  swapChannel (bobHat src observed i 1) (bobHat src observed i 0)
    (bobHat_herm src observed i 1) (bobHat_sq src observed i 1)
    (bobHat_herm src observed i 0) (bobHat_sq src observed i 0)

def rawEncodedSite (src : Sources d) (observed : Measurements d (idealSize n)) (i : Fin n) :
    Square (Qubit × Fin (d.q i : ℕ)) :=
  applyLeft (refChannel observed i).kraus (src.input i).matrix

lemma rawEncodedSite_posSemidef (src : Sources d) (observed : Measurements d (idealSize n))
    (i : Fin n) : (rawEncodedSite src observed i).PosSemidef :=
  applyKraus_posSemidef _ (src.input i).positive

lemma rawEncodedSite_trace (src : Sources d) (observed : Measurements d (idealSize n))
    (i : Fin n) : (rawEncodedSite src observed i).trace = 1 := by
  unfold rawEncodedSite applyLeft
  have hcomp : ∑ k : Fin (refChannel observed i).count,
      ((refChannel observed i).kraus k ⊗ₖ (1 : Square (Fin (d.q i : ℕ))))ᴴ *
      ((refChannel observed i).kraus k ⊗ₖ (1 : Square (Fin (d.q i : ℕ)))) = 1 := by
    simp_rw [Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one, ← Matrix.mul_kronecker_mul,
      Matrix.one_mul]
    rw [← sum_kronecker', (refChannel observed i).complete, Matrix.one_kronecker_one]
  rw [applyKraus_trace _ hcomp, (src.input i).normalized]

def encChannel (src : Sources d) (observed : Measurements d (idealSize n)) (i : Fin n) :
    Channel Qubit (Fin (d.q i : ℕ)) :=
  let q0 : Fin (d.q i : ℕ) := ⟨0, (d.q i).pos⟩
  let η := rawEncodedSite src observed i
  choiToChannel (repairedChoi q0 η)
    (repairedChoi_posSemidef q0 (rawEncodedSite_posSemidef src observed i)
      (rawEncodedSite_trace src observed i))
    (repairedChoi_marginal q0 η)

abbrev DecKey (src : Sources d) (observed : Measurements d (idealSize n)) (i : Fin n) :=
  Fin 4 × Fin (bobChannel src observed i).count × TeleKey d i

def decChannel (src : Sources d) (observed : Measurements d (idealSize n)) (i : Fin n) :
    Channel (Fin (d.q i : ℕ)) Qubit where
  count := Fintype.card (DecKey src observed i)
  kraus k :=
    let p := (Fintype.equivFin (DecKey src observed i)).symm k
    pauli p.1 * (bobChannel src observed i).kraus p.2.1 * teleKraus src observed i p.1 p.2.2
  complete := by
    rw [Fintype.sum_equiv (Fintype.equivFin (DecKey src observed i)).symm _
      (fun p : DecKey src observed i =>
        (pauli p.1 * (bobChannel src observed i).kraus p.2.1 * teleKraus src observed i p.1 p.2.2)ᴴ *
        (pauli p.1 * (bobChannel src observed i).kraus p.2.1 * teleKraus src observed i p.1 p.2.2))
      (fun _ => rfl)]
    rw [Fintype.sum_prod_type]
    have h1 : ∀ c : Fin 4,
        (∑ p : Fin (bobChannel src observed i).count × TeleKey d i,
          (pauli c * (bobChannel src observed i).kraus p.1 * teleKraus src observed i c p.2)ᴴ *
          (pauli c * (bobChannel src observed i).kraus p.1 * teleKraus src observed i c p.2)) =
        ∑ tk : TeleKey d i,
          (teleKraus src observed i c tk)ᴴ * teleKraus src observed i c tk := by
      intro c
      rw [Fintype.sum_prod_type, Finset.sum_comm]
      refine Finset.sum_congr rfl fun tk _ => ?_
      have hterm : ∀ j : Fin (bobChannel src observed i).count,
          (pauli c * (bobChannel src observed i).kraus j * teleKraus src observed i c tk)ᴴ *
          (pauli c * (bobChannel src observed i).kraus j * teleKraus src observed i c tk) =
          (teleKraus src observed i c tk)ᴴ *
            (((bobChannel src observed i).kraus j)ᴴ * (bobChannel src observed i).kraus j) *
            teleKraus src observed i c tk := by
        intro j
        simp only [Matrix.conjTranspose_mul, (pauli_herm c).eq, Matrix.mul_assoc]
        have hp : pauli c * (pauli c * ((bobChannel src observed i).kraus j *
            teleKraus src observed i c tk)) =
            (bobChannel src observed i).kraus j * teleKraus src observed i c tk := by
          rw [← Matrix.mul_assoc, pauli_sq c, Matrix.one_mul]
        rw [hp]
      simp_rw [hterm]
      rw [← Matrix.sum_mul, ← Matrix.mul_sum, (bobChannel src observed i).complete, Matrix.mul_one]
    simp_rw [h1]
    exact teleKraus_complete src observed i

def canonicalInterfaces (src : Sources d) (observed : Measurements d (idealSize n)) :
    Interfaces d where
  reference := refChannel observed
  encode := encChannel src observed
  decode := decChannel src observed

/-! ### Section 4: Exact Structural & Heisenberg Identities for `canonicalInterfaces` -/

lemma encodedChoi_canonical (src : Sources d) (observed : Measurements d (idealSize n)) :
    encodedChoi (canonicalInterfaces src observed) =
      tensorBipartite (fun i =>
        repairedChoi ⟨0, (d.q i).pos⟩ (rawEncodedSite src observed i)) := by
  unfold encodedChoi canonicalInterfaces
  have hbell : bellState (Qubits n) = tensorBipartite (fun _ : Fin n => bellState Qubit) :=
    (inputState_idealSources n).symm
  rw [hbell, applyRight_productKraus_tensorBipartite]
  congr 1
  funext i
  dsimp only [encChannel]
  exact applyRight_choiToChannel _ _ _

lemma applyLeft_reference_inputState (src : Sources d)
    (observed : Measurements d (idealSize n)) :
    applyLeft (productKraus (canonicalInterfaces src observed).reference) (inputState src) =
      tensorBipartite (fun i => rawEncodedSite src observed i) := by
  change applyLeft (productKraus (refChannel observed))
      (tensorBipartite (fun i => (src.input i).matrix)) = _
  rw [applyLeft_productKraus_tensorBipartite]
  rfl

lemma channelDual_decChannel_pauli (src : Sources d) (observed : Measurements d (idealSize n))
    (i : Fin n) (q : Fin 4) :
    channelDual (decChannel src observed i) (pauli q) =
      ∑ c : Fin 4, (pauliSign c q : ℂ) •
        krausDual (teleKraus src observed i c)
          (channelDual (bobChannel src observed i) (pauli q)) := by
  unfold channelDual krausDual decChannel
  simp only
  rw [Fintype.sum_equiv (Fintype.equivFin (DecKey src observed i)).symm _
    (fun p : DecKey src observed i =>
      (pauli p.1 * (bobChannel src observed i).kraus p.2.1 * teleKraus src observed i p.1 p.2.2)ᴴ *
        pauli q *
        (pauli p.1 * (bobChannel src observed i).kraus p.2.1 * teleKraus src observed i p.1 p.2.2))
    (fun _ => rfl)]
  rw [Fintype.sum_prod_type]
  refine Finset.sum_congr rfl fun c _ => ?_
  rw [Fintype.sum_prod_type, Finset.sum_comm, Finset.smul_sum]
  refine Finset.sum_congr rfl fun tk _ => ?_
  have hterm : ∀ j : Fin (bobChannel src observed i).count,
      (pauli c * (bobChannel src observed i).kraus j * teleKraus src observed i c tk)ᴴ *
        pauli q *
        (pauli c * (bobChannel src observed i).kraus j * teleKraus src observed i c tk) =
      (pauliSign c q : ℂ) •
        ((teleKraus src observed i c tk)ᴴ *
          (((bobChannel src observed i).kraus j)ᴴ * pauli q * (bobChannel src observed i).kraus j) *
          teleKraus src observed i c tk) := by
    intro j
    have hp : pauli c * pauli q * pauli c = (pauliSign c q : ℂ) • pauli q := pauli_conj_pauli c q
    simp only [Matrix.conjTranspose_mul, (pauli_herm c).eq]
    calc
      (teleKraus src observed i c tk)ᴴ * (((bobChannel src observed i).kraus j)ᴴ * pauli c) *
          pauli q * (pauli c * (bobChannel src observed i).kraus j * teleKraus src observed i c tk)
          = (teleKraus src observed i c tk)ᴴ * ((bobChannel src observed i).kraus j)ᴴ *
              (pauli c * pauli q * pauli c) *
              (bobChannel src observed i).kraus j * teleKraus src observed i c tk := by
            simp only [Matrix.mul_assoc]
      _ = (teleKraus src observed i c tk)ᴴ * ((bobChannel src observed i).kraus j)ᴴ *
            ((pauliSign c q : ℂ) • pauli q) *
            (bobChannel src observed i).kraus j * teleKraus src observed i c tk := by rw [hp]
      _ = (pauliSign c q : ℂ) •
            ((teleKraus src observed i c tk)ᴴ *
              (((bobChannel src observed i).kraus j)ᴴ * pauli q *
                (bobChannel src observed i).kraus j) *
              teleKraus src observed i c tk) := by
            simp only [Matrix.mul_smul, Matrix.smul_mul, Matrix.mul_assoc]
  simp_rw [hterm, ← Finset.smul_sum]
  congr 1
  rw [← Matrix.sum_mul, ← Matrix.mul_sum]

lemma krausDual_productKraus_tensor {ι κ : Fin n → Type}
    [∀ i, Fintype (ι i)] [∀ i, DecidableEq (ι i)] [∀ i, Fintype (κ i)]
    (maps : (i : Fin n) → Channel (ι i) (κ i))
    (M : (i : Fin n) → Square (κ i)) :
    krausDual (productKraus maps) (tensorMatrices M) =
      tensorMatrices (fun i => channelDual (maps i) (M i)) := by
  ext x y
  have hL : krausDual (productKraus maps) (tensorMatrices M) x y =
      ∑ k : (i : Fin n) → Fin (maps i).count,
        ((tensorMatrices (fun i => (maps i).kraus (k i)))ᴴ * tensorMatrices M *
          tensorMatrices (fun i => (maps i).kraus (k i))) x y := by
    unfold krausDual productKraus
    rw [Matrix.sum_apply]
  have hR : tensorMatrices (fun i => channelDual (maps i) (M i)) x y =
      ∏ i : Fin n, ∑ ki : Fin (maps i).count,
        (((maps i).kraus ki)ᴴ * M i * (maps i).kraus ki) (x i) (y i) := by
    change ∏ i : Fin n, (∑ ki : Fin (maps i).count, ((maps i).kraus ki)ᴴ * M i * (maps i).kraus ki) (x i) (y i) = _
    refine Finset.prod_congr rfl fun i _ => Matrix.sum_apply _ _ _ _
  rw [hL, hR]
  have hterm : ∀ k : (i : Fin n) → Fin (maps i).count,
      ((tensorMatrices (fun i => (maps i).kraus (k i)))ᴴ * tensorMatrices M *
        tensorMatrices (fun i => (maps i).kraus (k i))) x y =
      ∏ i, (((maps i).kraus (k i))ᴴ * M i * (maps i).kraus (k i)) (x i) (y i) := by
    intro k
    rw [tensorMatrices_conjTranspose, tensorMatrices_mul, tensorMatrices_mul]
    rfl
  rw [Finset.sum_congr rfl fun k _ => hterm k]
  exact (Fintype.prod_sum (fun i (ki : Fin (maps i).count) =>
    (((maps i).kraus ki)ᴴ * M i * (maps i).kraus ki) (x i) (y i))).symm

/-- Exact Heisenberg identity expressing Pauli expectations of `(L ⊗ O)(routed)` in terms of
    the repeater-shielded post-states `postState src observed routed c`. -/
lemma effective_pauli_trace_eq (src : Sources d) (observed : Measurements d (idealSize n))
    (routed : Square (Register d.a × Register d.q)) (P Q : Fin n → Fin 4) :
    ((pauliString P ⊗ₖ pauliString Q) *
      applyLeft (productKraus (canonicalInterfaces src observed).reference)
        (applyRight (productKraus (canonicalInterfaces src observed).decode) routed)).trace =
    ∑ c : Fin n → Fin 4, ((∏ i, pauliSign (c i) (Q i) : ℝ) : ℂ) *
      ((tensorMatrices (fun i => channelDual (refChannel observed i) (pauli (P i))) ⊗ₖ
        tensorMatrices (fun i => channelDual (bobChannel src observed i) (pauli (Q i)))) *
        postState src observed routed c).trace := by
  let L_P : Square (Register d.a) :=
    tensorMatrices (fun i => channelDual (refChannel observed i) (pauli (P i)))
  let B_Q : Square (Register d.b) :=
    tensorMatrices (fun i => channelDual (bobChannel src observed i) (pauli (Q i)))
  -- Step 1: Move applyLeft (productKraus ref) to the left via trace_mul_applyKraus
  have hstep1 :
      ((pauliString P ⊗ₖ pauliString Q) *
        applyLeft (productKraus (canonicalInterfaces src observed).reference)
          (applyRight (productKraus (canonicalInterfaces src observed).decode) routed)).trace =
      ((L_P ⊗ₖ pauliString Q) *
        applyRight (productKraus (canonicalInterfaces src observed).decode) routed).trace := by
    unfold applyLeft
    rw [trace_mul_applyKraus]
    congr 2
    unfold krausDual
    simp_rw [Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one, ← Matrix.mul_kronecker_mul,
      Matrix.one_mul, Matrix.mul_one]
    rw [← sum_kronecker']
    congr 1
    exact krausDual_productKraus_tensor (refChannel observed) (fun i => pauli (P i))
  -- Step 2: Move applyRight (productKraus dec) to the left via trace_mul_applyKraus
  have hstep2 :
      ((L_P ⊗ₖ pauliString Q) *
        applyRight (productKraus (canonicalInterfaces src observed).decode) routed).trace =
      ((L_P ⊗ₖ tensorMatrices (fun i => channelDual (decChannel src observed i) (pauli (Q i)))) *
        routed).trace := by
    unfold applyRight
    rw [trace_mul_applyKraus]
    congr 2
    unfold krausDual
    simp_rw [Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one, ← Matrix.mul_kronecker_mul,
      Matrix.one_mul, Matrix.mul_one]
    rw [← kronecker_sum']
    congr 1
    exact krausDual_productKraus_tensor (decChannel src observed) (fun i => pauli (Q i))
  -- Step 3: Expand tensorMatrices (channelDual dec) over c : Fin n → Fin 4
  have hdec_exp :
      tensorMatrices (fun i => channelDual (decChannel src observed i) (pauli (Q i))) =
      ∑ c : Fin n → Fin 4, ((∏ i, pauliSign (c i) (Q i) : ℝ) : ℂ) •
        krausDual (fun k : (i : Fin n) → TeleKey d i =>
          tensorMatrices (fun i => teleKraus src observed i (c i) (k i))) B_Q := by
    ext q1 q2
    simp only [Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul, tensorMatrices, Matrix.of_apply]
    simp_rw [channelDual_decChannel_pauli]
    have hprod :
        (∏ i : Fin n, (∑ c_i : Fin 4, (pauliSign c_i (Q i) : ℂ) •
          krausDual (teleKraus src observed i c_i)
            (channelDual (bobChannel src observed i) (pauli (Q i)))) (q1 i) (q2 i)) =
        ∑ c : Fin n → Fin 4, ((∏ i, pauliSign (c i) (Q i) : ℝ) : ℂ) *
          ∏ i : Fin n, krausDual (teleKraus src observed i (c i))
            (channelDual (bobChannel src observed i) (pauli (Q i))) (q1 i) (q2 i) := by
      have h1 : ∀ i, (∑ c_i : Fin 4, (pauliSign c_i (Q i) : ℂ) •
          krausDual (teleKraus src observed i c_i)
            (channelDual (bobChannel src observed i) (pauli (Q i)))) (q1 i) (q2 i) =
          ∑ c_i : Fin 4, (pauliSign c_i (Q i) : ℂ) *
            krausDual (teleKraus src observed i c_i)
              (channelDual (bobChannel src observed i) (pauli (Q i))) (q1 i) (q2 i) := by
        intro i; simp [Matrix.sum_apply]
      simp_rw [h1]
      rw [Fintype.prod_sum]
      refine Finset.sum_congr rfl fun c _ => ?_
      rw [Complex.ofReal_prod, Finset.prod_mul_distrib]
    rw [hprod]
    refine Finset.sum_congr rfl fun c _ => ?_
    congr 1
    -- Match product of krausDuals to krausDual of tensorMatrices
    have hL2 :
        (∏ i : Fin n, krausDual (teleKraus src observed i (c i))
            (channelDual (bobChannel src observed i) (pauli (Q i))) (q1 i) (q2 i)) =
        ∏ i : Fin n, ∑ ki : TeleKey d i,
          ((teleKraus src observed i (c i) ki)ᴴ *
            channelDual (bobChannel src observed i) (pauli (Q i)) *
            teleKraus src observed i (c i) ki) (q1 i) (q2 i) :=
      Finset.prod_congr rfl fun i _ => Matrix.sum_apply _ _ _ _
    have hR2 :
        krausDual (fun k : (i : Fin n) → TeleKey d i =>
          tensorMatrices (fun i => teleKraus src observed i (c i) (k i))) B_Q q1 q2 =
        ∑ k : (i : Fin n) → TeleKey d i,
          ((tensorMatrices (fun i => teleKraus src observed i (c i) (k i)))ᴴ *
            tensorMatrices (fun i => channelDual (bobChannel src observed i) (pauli (Q i))) *
            tensorMatrices (fun i => teleKraus src observed i (c i) (k i))) q1 q2 :=
      Matrix.sum_apply _ _ _ _
    rw [hL2]
    refine Eq.trans ?_ hR2.symm
    have hterm : ∀ k : (i : Fin n) → TeleKey d i,
        ((tensorMatrices (fun i => teleKraus src observed i (c i) (k i)))ᴴ *
          tensorMatrices (fun i => channelDual (bobChannel src observed i) (pauli (Q i))) *
          tensorMatrices (fun i => teleKraus src observed i (c i) (k i))) q1 q2 =
        ∏ i, ((teleKraus src observed i (c i) (k i))ᴴ *
          channelDual (bobChannel src observed i) (pauli (Q i)) *
          teleKraus src observed i (c i) (k i)) (q1 i) (q2 i) := by
      intro k
      rw [tensorMatrices_conjTranspose, tensorMatrices_mul, tensorMatrices_mul]
      rfl
    rw [Finset.sum_congr rfl fun k _ => hterm k]
    exact Fintype.prod_sum (fun i (ki : TeleKey d i) =>
      ((teleKraus src observed i (c i) ki)ᴴ *
        channelDual (bobChannel src observed i) (pauli (Q i)) *
        teleKraus src observed i (c i) ki) (q1 i) (q2 i))
  rw [hstep1, hstep2, hdec_exp, kronecker_sum', Matrix.sum_mul, Matrix.trace_sum]
  refine Finset.sum_congr rfl fun c _ => ?_
  rw [kronecker_smul_right', Matrix.smul_mul, Matrix.trace_smul, smul_eq_mul]
  congr 1
  unfold postState applyRight
  rw [trace_mul_applyKraus]
  congr 2
  unfold krausDual
  simp_rw [Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one, ← Matrix.mul_kronecker_mul,
    Matrix.one_mul, Matrix.mul_one]
  rw [← kronecker_sum']

end NetworkPostStates

end

end PC002924

/-! ============================================================================
    Module: SingleSiteSelfTest.lean
    ============================================================================ -/

namespace PC002924

noncomputable section

/-! ### Section 1: Single-State Weighted Norm Helpers & Contraction Identities -/

lemma sub_kronecker' {α β : Type} (A B : Square α) (C : Square β) :
    (A - B) ⊗ₖ C = A ⊗ₖ C - B ⊗ₖ C := by
  ext ⟨a1, b1⟩ ⟨a2, b2⟩
  simp only [Matrix.kroneckerMap_apply, Matrix.sub_apply]
  ring

lemma kronecker_sub' {α β : Type} (A : Square α) (B C : Square β) :
    A ⊗ₖ (B - C) = A ⊗ₖ B - A ⊗ₖ C := by
  ext ⟨a1, b1⟩ ⟨a2, b2⟩
  simp only [Matrix.kroneckerMap_apply, Matrix.sub_apply]
  ring

section WNormHelpers

variable {ι α β κ : Type} [Fintype ι] [DecidableEq ι] [Fintype α] [DecidableEq α]
  [Fintype β] [DecidableEq β] [Fintype κ]

/-- Weighted seminorm on a single state `σ`. -/
def wNorm1 (σ : Square ι) (F : Square ι) : ℝ :=
  wNorm (fun _ : Unit => σ) (fun _ => F)

lemma wNorm1_nonneg (σ F : Square ι) : 0 ≤ wNorm1 σ F :=
  wNorm_nonneg _ _

lemma wNorm1_sq {σ : Square ι} (hσ : σ.PosSemidef) (F : Square ι) :
    wNorm1 σ F ^ 2 = ((Fᴴ * F) * σ).trace.re := by
  unfold wNorm1
  rw [wNorm_sq (fun _ => hσ)]
  simp [wNormSq, wInner]

lemma wNorm1_add_le {σ : Square ι} (hσ : σ.PosSemidef) (F G : Square ι) :
    wNorm1 σ (F + G) ≤ wNorm1 σ F + wNorm1 σ G :=
  wNorm_add_le (fun _ => hσ) (fun _ => F) (fun _ => G)

lemma wNorm1_sub_le {σ : Square ι} (hσ : σ.PosSemidef) (F G : Square ι) :
    wNorm1 σ (F - G) ≤ wNorm1 σ F + wNorm1 σ G :=
  wNorm_sub_le (fun _ => hσ) (fun _ => F) (fun _ => G)

lemma wNorm1_neg (σ F : Square ι) : wNorm1 σ (-F) = wNorm1 σ F :=
  wNorm_neg (fun _ : Unit => σ) (fun _ => F)

lemma wNorm1_smul {σ : Square ι} (hσ : σ.PosSemidef) (c : ℂ) (F : Square ι) :
    wNorm1 σ (c • F) = ‖c‖ * wNorm1 σ F :=
  wNorm_smul (fun _ => hσ) c (fun _ => F)

lemma wNorm1_mul_left_le {σ : Square ι} (hσ : σ.PosSemidef) (M F : Square ι)
    {c : ℝ} (hc0 : 0 ≤ c) (hc : ((c ^ 2 : ℂ) • (1 : Square ι) - Mᴴ * M).PosSemidef) :
    wNorm1 σ (M * F) ≤ c * wNorm1 σ F :=
  wNorm_mul_left_le (fun _ => hσ) (fun _ => M) (fun _ => F) hc0 (fun _ => hc)

lemma wNorm1_mul_left_le_one {σ : Square ι} (hσ : σ.PosSemidef) (M F : Square ι)
    (hM : (1 - Mᴴ * M).PosSemidef) : wNorm1 σ (M * F) ≤ wNorm1 σ F :=
  wNorm_mul_left_le_one (fun _ => hσ) (fun _ => M) (fun _ => F) (fun _ => hM)

lemma wNorm1_le_sqrt_of_sq_le {σ : Square ι} (hσ : σ.PosSemidef) (F : Square ι) {B : ℝ}
    (hB : ((Fᴴ * F) * σ).trace.re ≤ B) : wNorm1 σ F ≤ Real.sqrt B := by
  have h1 : wNorm1 σ F = Real.sqrt (((Fᴴ * F) * σ).trace.re) := by
    unfold wNorm1 wNorm wNormSq wInner; simp
  rw [h1]
  exact Real.sqrt_le_sqrt hB

lemma trace_mul_sq_le_of_posSemidef_le_one {M σ : Square ι}
    (hM : M.PosSemidef) (h1M : (1 - M).PosSemidef) (hσ : σ.PosSemidef) :
    ((M * M) * σ).trace.re ≤ (M * σ).trace.re := by
  obtain ⟨S, hS_pos, hS_sq⟩ := exists_psdSqrt hM
  have hdiff : M - M * M = Sᴴ * (1 - M) * S := by
    rw [hS_pos.isHermitian.eq, Matrix.mul_sub, Matrix.sub_mul, Matrix.mul_one, hS_sq]
    congr 1
    calc
      M * M = (S * S) * (S * S) := by rw [hS_sq]
      _ = S * (S * S) * S := by simp only [Matrix.mul_assoc]
      _ = S * M * S := by rw [hS_sq]
  have hpos : (M - M * M).PosSemidef := by
    rw [hdiff]
    exact h1M.conjTranspose_mul_mul_same S
  exact trace_mul_le_of_posSemidef hσ hpos

lemma wNorm_const_kronecker_one (ω : κ → Square (α × β)) (F : Square α)
    (s : κ → ℝ) (hs : ∀ k, s k * s k = 1) :
    wNorm ω (fun k => (s k : ℂ) • (F ⊗ₖ (1 : Square β))) =
      wNorm1 (∑ k, partialTraceRight (ω k)) F := by
  unfold wNorm1 wNorm wNormSq wInner
  congr 1
  simp only [Finset.univ_unique, Finset.sum_singleton, Matrix.mul_sum, Matrix.trace_sum,
    Complex.re_sum]
  refine Finset.sum_congr rfl fun k _ => ?_
  have hsq : (s k : ℂ) * (s k : ℂ) = 1 := by exact_mod_cast hs k
  have hst : star (s k : ℂ) = (s k : ℂ) := by simp
  have hmul : ((s k : ℂ) • (F ⊗ₖ (1 : Square β)))ᴴ * ((s k : ℂ) • (F ⊗ₖ (1 : Square β))) =
      (Fᴴ * F) ⊗ₖ (1 : Square β) := by
    rw [Matrix.conjTranspose_smul, hst, Matrix.smul_mul, Matrix.mul_smul, smul_smul, hsq, one_smul,
      Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one, ← Matrix.mul_kronecker_mul,
      Matrix.one_mul]
  rw [hmul, trace_mul_kronecker_one_right]

lemma wNorm_const_one_kronecker (ω : κ → Square (α × β)) (G : Square β)
    (s : κ → ℝ) (hs : ∀ k, s k * s k = 1) :
    wNorm ω (fun k => (s k : ℂ) • ((1 : Square α) ⊗ₖ G)) =
      wNorm1 (∑ k, partialTraceLeft (ω k)) G := by
  unfold wNorm1 wNorm wNormSq wInner
  congr 1
  simp only [Finset.univ_unique, Finset.sum_singleton, Matrix.mul_sum, Matrix.trace_sum,
    Complex.re_sum]
  refine Finset.sum_congr rfl fun k _ => ?_
  have hsq : (s k : ℂ) * (s k : ℂ) = 1 := by exact_mod_cast hs k
  have hst : star (s k : ℂ) = (s k : ℂ) := by simp
  have hmul : ((s k : ℂ) • ((1 : Square α) ⊗ₖ G))ᴴ * ((s k : ℂ) • ((1 : Square α) ⊗ₖ G)) =
      (1 : Square α) ⊗ₖ (Gᴴ * G) := by
    rw [Matrix.conjTranspose_smul, hst, Matrix.smul_mul, Matrix.mul_smul, smul_smul, hsq, one_smul,
      Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one, ← Matrix.mul_kronecker_mul,
      Matrix.one_mul]
  rw [hmul, trace_mul_kronecker_one_left]

lemma one_sub_signMat_sub_sq_posSemidef {A : Square ι} (hA : A.IsHermitian)
    (hsq : (1 - A * A).PosSemidef) :
    (1 - (signMat hA - A)ᴴ * (signMat hA - A)).PosSemidef := by
  have hD_h : (signMat hA - A).IsHermitian := (signMat_herm hA).sub hA
  rw [hD_h.eq]
  have h1 : 1 - (signMat hA - A) * (signMat hA - A) =
      ((1 - A * A) - (signMat hA - A) * (signMat hA - A)) + A * A := by abel
  rw [h1]
  have hA2 : (A * A).PosSemidef := by
    nth_rw 1 [← hA.eq]; exact Matrix.posSemidef_conjTranspose_mul_self A
  exact (signMat_sub_sq_le hA hsq).add hA2

/-- Product-on-the-right bound via commuting bipartite partner:
    `(1 ⊗ D) (1 ⊗ B) = (1 ⊗ D) (1 ⊗ B - A ⊗ 1) + (A ⊗ 1) (1 ⊗ D)`. -/
lemma wNorm_mul_right_via_partner_B {ω : κ → Square (α × β)} (hω : ∀ k, (ω k).PosSemidef)
    (D B : Square β) (A : Square α) (s : κ → ℝ) (hs : ∀ k, s k * s k = 1)
    (hD : (1 - Dᴴ * D).PosSemidef) (hA : (1 - Aᴴ * A).PosSemidef) :
    wNorm1 (∑ k, partialTraceLeft (ω k)) (D * B) ≤
      wNorm ω (fun k => (1 : Square α) ⊗ₖ B - (s k : ℂ) • (A ⊗ₖ (1 : Square β))) +
      wNorm1 (∑ k, partialTraceLeft (ω k)) D := by
  have hL : wNorm1 (∑ k, partialTraceLeft (ω k)) (D * B) =
      wNorm ω (fun k => (1 : Square α) ⊗ₖ (D * B)) := by
    simpa using (wNorm_const_one_kronecker ω (D * B) (fun _ => 1) (fun _ => by norm_num)).symm
  have hR : wNorm1 (∑ k, partialTraceLeft (ω k)) D =
      wNorm ω (fun k => (s k : ℂ) • ((1 : Square α) ⊗ₖ D)) :=
    (wNorm_const_one_kronecker ω D s hs).symm
  rw [hL, hR]
  have hdecomp : (fun k => (1 : Square α) ⊗ₖ (D * B)) =
      fun k =>
        ((1 : Square α) ⊗ₖ D) * ((1 : Square α) ⊗ₖ B - (s k : ℂ) • (A ⊗ₖ (1 : Square β))) +
        (A ⊗ₖ (1 : Square β)) * ((s k : ℂ) • ((1 : Square α) ⊗ₖ D)) := by
    funext k
    rw [Matrix.mul_sub, Matrix.mul_smul, Matrix.mul_smul, ← Matrix.mul_kronecker_mul,
      ← Matrix.mul_kronecker_mul, ← Matrix.mul_kronecker_mul]
    simp only [Matrix.one_mul, Matrix.mul_one]
    abel
  rw [hdecomp]
  have htri := wNorm_add_le hω
    (fun k => ((1 : Square α) ⊗ₖ D) * ((1 : Square α) ⊗ₖ B - (s k : ℂ) • (A ⊗ₖ (1 : Square β))))
    (fun k => (A ⊗ₖ (1 : Square β)) * ((s k : ℂ) • ((1 : Square α) ⊗ₖ D)))
  have h1 : wNorm ω (fun k => ((1 : Square α) ⊗ₖ D) *
        ((1 : Square α) ⊗ₖ B - (s k : ℂ) • (A ⊗ₖ (1 : Square β)))) ≤
      wNorm ω (fun k => (1 : Square α) ⊗ₖ B - (s k : ℂ) • (A ⊗ₖ (1 : Square β))) := by
    refine wNorm_mul_left_le_one hω _ _ fun k => ?_
    rw [Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one, ← Matrix.mul_kronecker_mul,
      Matrix.one_mul, ← Matrix.one_kronecker_one, ← kronecker_sub']
    exact Matrix.PosSemidef.one.kronecker hD
  have h2 : wNorm ω (fun k => (A ⊗ₖ (1 : Square β)) * ((s k : ℂ) • ((1 : Square α) ⊗ₖ D))) ≤
      wNorm ω (fun k => (s k : ℂ) • ((1 : Square α) ⊗ₖ D)) := by
    refine wNorm_mul_left_le_one hω _ _ fun k => ?_
    rw [Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one, ← Matrix.mul_kronecker_mul,
      Matrix.one_mul, ← Matrix.one_kronecker_one, ← sub_kronecker']
    exact hA.kronecker Matrix.PosSemidef.one
  linarith

end WNormHelpers

/-! ### Section 2: Sharp Abstract CHSH Sum-of-Squares Anticommutator Bound -/

section CHSHSOS

variable {α β : Type} [Fintype α] [DecidableEq α] [Fintype β] [DecidableEq β]

/-- Sharp CHSH sum-of-squares theorem: if `2√2 - ⟨CHSH⟩ ≤ Δ` on a 4-outcome bipartite family
    `ω : Fin 4 → Square (α × β)` with total trace 1, then `‖{B0, B1}‖_{σB} ≤ 20 √Δ`. -/
lemma chsh_sos_anticomm (ω : Fin 4 → Square (α × β))
    (hω : ∀ c, (ω c).PosSemidef) (hω_tr : ∑ c, (ω c).trace = 1)
    (Ap Am : Square α) (B0 B1 : Square β)
    (hAp_h : Ap.IsHermitian) (hAm_h : Am.IsHermitian)
    (hB0_h : B0.IsHermitian) (hB1_h : B1.IsHermitian)
    (hAp_sq : (1 - Ap * Ap).PosSemidef) (hAm_sq : (1 - Am * Am).PosSemidef)
    (hB0_sq : (1 - B0 * B0).PosSemidef) (hB1_sq : (1 - B1 * B1).PosSemidef)
    (s0 s1 : Fin 4 → ℝ) (hs0 : ∀ c, s0 c * s0 c = 1) (hs1 : ∀ c, s1 c * s1 c = 1)
    {Δ : ℝ} (hΔ0 : 0 ≤ Δ)
    (hchsh : 2 * Real.sqrt 2 -
      (∑ c : Fin 4,
        ((Ap ⊗ₖ ((s0 c : ℂ) • B0 + (s1 c : ℂ) • B1) +
          Am ⊗ₖ ((s0 c : ℂ) • B0 - (s1 c : ℂ) • B1)) * ω c).trace.re) ≤ Δ) :
    wNorm1 (∑ c, partialTraceLeft (ω c)) (B0 * B1 + B1 * B0) ≤ 20 * Real.sqrt Δ := by
  let invS2 : ℂ := ((Real.sqrt 2 : ℝ)⁻¹ : ℂ)
  have hinvS2_conj : star invS2 = invS2 := by simp [invS2]
  have hinvS2_sq : invS2 * invS2 = (1 / 2 : ℂ) := by
    have h : (Real.sqrt 2)⁻¹ * (Real.sqrt 2)⁻¹ = (1 / 2 : ℝ) := by
      rw [← mul_inv_rev, Real.mul_self_sqrt (by norm_num : (0 : ℝ) ≤ 2)]; norm_num
    dsimp only [invS2]
    rw [← Complex.ofReal_inv, ← Complex.ofReal_mul, h]
    norm_num
  have hS2_mul_inv : (Real.sqrt 2 : ℂ) * invS2 = 1 := by
    dsimp only [invS2]
    exact_mod_cast mul_inv_cancel₀ (ne_of_gt (Real.sqrt_pos.mpr (by norm_num : (0 : ℝ) < 2)))
  have hS2_pos : (0 : ℝ) < Real.sqrt 2 := Real.sqrt_pos.mpr (by norm_num)
  let P : Fin 4 → Square (α × β) := fun c =>
    (1 : Square α) ⊗ₖ (invS2 • ((s0 c : ℂ) • B0 + (s1 c : ℂ) • B1))
  let Q : Fin 4 → Square (α × β) := fun c =>
    (1 : Square α) ⊗ₖ (invS2 • ((s0 c : ℂ) • B0 - (s1 c : ℂ) • B1))
  let ApL : Square (α × β) := Ap ⊗ₖ (1 : Square β)
  let AmL : Square (α × β) := Am ⊗ₖ (1 : Square β)
  let Rp : Fin 4 → Square (α × β) := fun c => ApL - P c
  let Rm : Fin 4 → Square (α × β) := fun c => AmL - Q c
  have hP_herm : ∀ c, (P c).IsHermitian := by
    intro c
    dsimp only [P]
    rw [Matrix.IsHermitian, Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one,
      Matrix.conjTranspose_smul, hinvS2_conj, Matrix.conjTranspose_add,
      Matrix.conjTranspose_smul, Matrix.conjTranspose_smul, hB0_h.eq, hB1_h.eq]
    simp
  have hQ_herm : ∀ c, (Q c).IsHermitian := by
    intro c
    dsimp only [Q]
    rw [Matrix.IsHermitian, Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one,
      Matrix.conjTranspose_smul, hinvS2_conj, Matrix.conjTranspose_sub,
      Matrix.conjTranspose_smul, Matrix.conjTranspose_smul, hB0_h.eq, hB1_h.eq]
    simp
  have hApL_herm : ApL.IsHermitian := by
    dsimp only [ApL]; rw [Matrix.IsHermitian, Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one, hAp_h.eq]
  have hAmL_herm : AmL.IsHermitian := by
    dsimp only [AmL]; rw [Matrix.IsHermitian, Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one, hAm_h.eq]
  have hRp_herm : ∀ c, (Rp c).IsHermitian := fun c => hApL_herm.sub (hP_herm c)
  have hRm_herm : ∀ c, (Rm c).IsHermitian := fun c => hAmL_herm.sub (hQ_herm c)
  have hP_comm : ∀ c, ApL * P c = P c * ApL := by
    intro c; dsimp only [ApL, P]
    rw [← Matrix.mul_kronecker_mul, ← Matrix.mul_kronecker_mul]
    simp only [Matrix.mul_one, Matrix.one_mul]
  have hQ_comm : ∀ c, AmL * Q c = Q c * AmL := by
    intro c; dsimp only [AmL, Q]
    rw [← Matrix.mul_kronecker_mul, ← Matrix.mul_kronecker_mul]
    simp only [Matrix.mul_one, Matrix.one_mul]
  have hP_sq : ∀ c, P c * P c =
      (1 / 2 : ℂ) • ((1 : Square α) ⊗ₖ (B0 * B0 + B1 * B1 +
        ((s0 c * s1 c : ℝ) : ℂ) • (B0 * B1 + B1 * B0))) := by
    intro c
    have hs0C : (s0 c : ℂ) * (s0 c : ℂ) = 1 := by exact_mod_cast hs0 c
    have hs1C : (s1 c : ℂ) * (s1 c : ℂ) = 1 := by exact_mod_cast hs1 c
    dsimp only [P]
    rw [← Matrix.mul_kronecker_mul, Matrix.one_mul, Matrix.smul_mul, Matrix.mul_smul, smul_smul,
      hinvS2_sq, kronecker_smul_right']
    congr 2
    rw [Matrix.add_mul, Matrix.mul_add, Matrix.mul_add,
      Matrix.smul_mul, Matrix.mul_smul, smul_smul, hs0C, one_smul,
      Matrix.smul_mul, Matrix.mul_smul, smul_smul,
      Matrix.smul_mul, Matrix.mul_smul, smul_smul,
      Matrix.smul_mul, Matrix.mul_smul, smul_smul, hs1C, one_smul]
    ext x y; simp; ring
  have hQ_sq : ∀ c, Q c * Q c =
      (1 / 2 : ℂ) • ((1 : Square α) ⊗ₖ (B0 * B0 + B1 * B1 -
        ((s0 c * s1 c : ℝ) : ℂ) • (B0 * B1 + B1 * B0))) := by
    intro c
    have hs0C : (s0 c : ℂ) * (s0 c : ℂ) = 1 := by exact_mod_cast hs0 c
    have hs1C : (s1 c : ℂ) * (s1 c : ℂ) = 1 := by exact_mod_cast hs1 c
    dsimp only [Q]
    rw [← Matrix.mul_kronecker_mul, Matrix.one_mul, Matrix.smul_mul, Matrix.mul_smul, smul_smul,
      hinvS2_sq, kronecker_smul_right']
    congr 2
    rw [Matrix.sub_mul, Matrix.mul_sub, Matrix.mul_sub,
      Matrix.smul_mul, Matrix.mul_smul, smul_smul, hs0C, one_smul,
      Matrix.smul_mul, Matrix.mul_smul, smul_smul,
      Matrix.smul_mul, Matrix.mul_smul, smul_smul,
      Matrix.smul_mul, Matrix.mul_smul, smul_smul, hs1C, one_smul]
    ext x y; simp; ring
  -- Exact SOS identity for each c:
  have hsos : ∀ c : Fin 4,
      ((2 * Real.sqrt 2 : ℝ) : ℂ) • (1 : Square (α × β)) -
        (Ap ⊗ₖ ((s0 c : ℂ) • B0 + (s1 c : ℂ) • B1) +
          Am ⊗ₖ ((s0 c : ℂ) • B0 - (s1 c : ℂ) • B1)) =
      invS2 • ((Rp c)ᴴ * Rp c + (Rm c)ᴴ * Rm c +
        ((1 - Ap * Ap) ⊗ₖ (1 : Square β)) + ((1 - Am * Am) ⊗ₖ (1 : Square β)) +
        ((1 : Square α) ⊗ₖ (1 - B0 * B0)) + ((1 : Square α) ⊗ₖ (1 - B1 * B1))) := by
    intro c
    rw [(hRp_herm c).eq, (hRm_herm c).eq]
    have hRp2 : Rp c * Rp c = ApL * ApL - (2 : ℂ) • (ApL * P c) + P c * P c := by
      dsimp only [Rp]
      rw [Matrix.sub_mul, Matrix.mul_sub, Matrix.mul_sub, hP_comm c]
      ext x y; simp; ring
    have hRm2 : Rm c * Rm c = AmL * AmL - (2 : ℂ) • (AmL * Q c) + Q c * Q c := by
      dsimp only [Rm]
      rw [Matrix.sub_mul, Matrix.mul_sub, Matrix.mul_sub, hQ_comm c]
      ext x y; simp; ring
    have hApP : ApL * P c = invS2 • (Ap ⊗ₖ ((s0 c : ℂ) • B0 + (s1 c : ℂ) • B1)) := by
      dsimp only [ApL, P]
      rw [← Matrix.mul_kronecker_mul, Matrix.mul_one, Matrix.one_mul, kronecker_smul_right']
    have hAmQ : AmL * Q c = invS2 • (Am ⊗ₖ ((s0 c : ℂ) • B0 - (s1 c : ℂ) • B1)) := by
      dsimp only [AmL, Q]
      rw [← Matrix.mul_kronecker_mul, Matrix.mul_one, Matrix.one_mul, kronecker_smul_right']
    have hApL2 : ApL * ApL = (Ap * Ap) ⊗ₖ (1 : Square β) := by
      dsimp only [ApL]; rw [← Matrix.mul_kronecker_mul, Matrix.one_mul]
    have hAmL2 : AmL * AmL = (Am * Am) ⊗ₖ (1 : Square β) := by
      dsimp only [AmL]; rw [← Matrix.mul_kronecker_mul, Matrix.one_mul]
    have hPQ_add : P c * P c + Q c * Q c = (1 : Square α) ⊗ₖ (B0 * B0 + B1 * B1) := by
      rw [hP_sq c, hQ_sq c]
      ext ⟨a1, b1⟩ ⟨a2, b2⟩
      simp only [Matrix.add_apply, Matrix.sub_apply, Matrix.smul_apply, Matrix.kroneckerMap_apply,
        smul_eq_mul]
      ring
    have hsum_terms :
        Rp c * Rp c + Rm c * Rm c +
          ((1 - Ap * Ap) ⊗ₖ (1 : Square β)) + ((1 - Am * Am) ⊗ₖ (1 : Square β)) +
          ((1 : Square α) ⊗ₖ (1 - B0 * B0)) + ((1 : Square α) ⊗ₖ (1 - B1 * B1)) =
        (4 : ℂ) • (1 : Square (α × β)) -
          (2 * invS2) • (Ap ⊗ₖ ((s0 c : ℂ) • B0 + (s1 c : ℂ) • B1) +
            Am ⊗ₖ ((s0 c : ℂ) • B0 - (s1 c : ℂ) • B1)) := by
      rw [hRp2, hRm2, hApP, hAmQ, hApL2, hAmL2]
      have hre :
          ((Ap * Ap) ⊗ₖ (1 : Square β) - (2 : ℂ) • (invS2 • (Ap ⊗ₖ ((s0 c : ℂ) • B0 + (s1 c : ℂ) • B1))) +
              P c * P c) +
            ((Am * Am) ⊗ₖ (1 : Square β) - (2 : ℂ) • (invS2 • (Am ⊗ₖ ((s0 c : ℂ) • B0 - (s1 c : ℂ) • B1))) +
              Q c * Q c) +
            ((1 - Ap * Ap) ⊗ₖ (1 : Square β)) + ((1 - Am * Am) ⊗ₖ (1 : Square β)) +
            ((1 : Square α) ⊗ₖ (1 - B0 * B0)) + ((1 : Square α) ⊗ₖ (1 - B1 * B1)) =
          ((Ap * Ap) ⊗ₖ (1 : Square β) + (1 - Ap * Ap) ⊗ₖ (1 : Square β)) +
            ((Am * Am) ⊗ₖ (1 : Square β) + (1 - Am * Am) ⊗ₖ (1 : Square β)) +
            ((P c * P c + Q c * Q c) + (1 : Square α) ⊗ₖ (1 - B0 * B0) + (1 : Square α) ⊗ₖ (1 - B1 * B1)) -
            ((2 : ℂ) • (invS2 • (Ap ⊗ₖ ((s0 c : ℂ) • B0 + (s1 c : ℂ) • B1))) +
              (2 : ℂ) • (invS2 • (Am ⊗ₖ ((s0 c : ℂ) • B0 - (s1 c : ℂ) • B1)))) := by abel
      rw [hre, hPQ_add]
      ext ⟨a1, b1⟩ ⟨a2, b2⟩
      simp only [Matrix.add_apply, Matrix.sub_apply, Matrix.smul_apply, Matrix.kroneckerMap_apply,
        Matrix.one_apply, Prod.mk.injEq, smul_eq_mul]
      by_cases ha : a1 = a2 <;> by_cases hb : b1 = b2 <;> simp [ha, hb] <;> ring
    rw [hsum_terms, smul_sub, smul_smul, smul_smul]
    have h4 : invS2 * (4 : ℂ) = ((2 * Real.sqrt 2 : ℝ) : ℂ) := by
      have h : (Real.sqrt 2)⁻¹ * 4 = 2 * Real.sqrt 2 := by
        have hsq : Real.sqrt 2 * Real.sqrt 2 = 2 := Real.mul_self_sqrt (by norm_num)
        field_simp [ne_of_gt hS2_pos]; nlinarith
      dsimp only [invS2]; exact_mod_cast h
    have h2 : invS2 * (2 * invS2) = 1 := by
      calc
        invS2 * (2 * invS2) = 2 * (invS2 * invS2) := by ring
        _ = 2 * (1 / 2 : ℂ) := by rw [hinvS2_sq]
        _ = 1 := by norm_num
    rw [h4, h2, one_smul]
  -- Sum SOS over c against ω c to bound all 6 nonnegative terms by √2 * Δ
  have hsum_sos :
      wNormSq ω Rp + wNormSq ω Rm +
        (∑ c : Fin 4, (((1 - Ap * Ap) ⊗ₖ (1 : Square β)) * ω c).trace.re) +
        (∑ c : Fin 4, (((1 - Am * Am) ⊗ₖ (1 : Square β)) * ω c).trace.re) +
        (∑ c : Fin 4, (((1 : Square α) ⊗ₖ (1 - B0 * B0)) * ω c).trace.re) +
        (∑ c : Fin 4, (((1 : Square α) ⊗ₖ (1 - B1 * B1)) * ω c).trace.re) ≤
      Real.sqrt 2 * Δ := by
    have hlhs :
        (∑ c : Fin 4,
          ((((2 * Real.sqrt 2 : ℝ) : ℂ) • (1 : Square (α × β)) -
            (Ap ⊗ₖ ((s0 c : ℂ) • B0 + (s1 c : ℂ) • B1) +
              Am ⊗ₖ ((s0 c : ℂ) • B0 - (s1 c : ℂ) • B1))) * ω c).trace.re) =
        2 * Real.sqrt 2 -
          ∑ c : Fin 4,
            ((Ap ⊗ₖ ((s0 c : ℂ) • B0 + (s1 c : ℂ) • B1) +
              Am ⊗ₖ ((s0 c : ℂ) • B0 - (s1 c : ℂ) • B1)) * ω c).trace.re := by
      have htr1 : ∑ c : Fin 4, (ω c).trace.re = 1 := by
        rw [← Complex.re_sum, hω_tr]; simp
      have hstep : ∀ c : Fin 4,
          ((((2 * Real.sqrt 2 : ℝ) : ℂ) • (1 : Square (α × β)) -
            (Ap ⊗ₖ ((s0 c : ℂ) • B0 + (s1 c : ℂ) • B1) +
              Am ⊗ₖ ((s0 c : ℂ) • B0 - (s1 c : ℂ) • B1))) * ω c).trace.re =
          (2 * Real.sqrt 2) * (ω c).trace.re -
            ((Ap ⊗ₖ ((s0 c : ℂ) • B0 + (s1 c : ℂ) • B1) +
              Am ⊗ₖ ((s0 c : ℂ) • B0 - (s1 c : ℂ) • B1)) * ω c).trace.re := by
        intro c
        rw [Matrix.sub_mul, Matrix.smul_mul, Matrix.one_mul, Matrix.trace_sub, Matrix.trace_smul,
          smul_eq_mul, Complex.sub_re, Complex.mul_re, Complex.ofReal_re, Complex.ofReal_im,
          zero_mul, sub_zero]
      simp_rw [hstep, Finset.sum_sub_distrib, ← Finset.mul_sum, htr1, mul_one]
    have hrhs :
        (∑ c : Fin 4,
          ((invS2 • ((Rp c)ᴴ * Rp c + (Rm c)ᴴ * Rm c +
            ((1 - Ap * Ap) ⊗ₖ (1 : Square β)) + ((1 - Am * Am) ⊗ₖ (1 : Square β)) +
            ((1 : Square α) ⊗ₖ (1 - B0 * B0)) + ((1 : Square α) ⊗ₖ (1 - B1 * B1)))) * ω c).trace.re) =
        (Real.sqrt 2)⁻¹ *
          (wNormSq ω Rp + wNormSq ω Rm +
            (∑ c : Fin 4, (((1 - Ap * Ap) ⊗ₖ (1 : Square β)) * ω c).trace.re) +
            (∑ c : Fin 4, (((1 - Am * Am) ⊗ₖ (1 : Square β)) * ω c).trace.re) +
            (∑ c : Fin 4, (((1 : Square α) ⊗ₖ (1 - B0 * B0)) * ω c).trace.re) +
            (∑ c : Fin 4, (((1 : Square α) ⊗ₖ (1 - B1 * B1)) * ω c).trace.re)) := by
      unfold wNormSq wInner
      have hinvR : invS2 = (((Real.sqrt 2)⁻¹ : ℝ) : ℂ) := by
        dsimp only [invS2]; exact (Complex.ofReal_inv _).symm
      simp_rw [Matrix.smul_mul, Matrix.trace_smul, smul_eq_mul, hinvR, Complex.mul_re,
        Complex.ofReal_re, Complex.ofReal_im, zero_mul, sub_zero, ← Finset.mul_sum]
      congr 1
      simp only [Matrix.add_mul, Matrix.trace_add, Complex.add_re, Finset.sum_add_distrib,
        Complex.re_sum]
    have heq : (Real.sqrt 2)⁻¹ *
        (wNormSq ω Rp + wNormSq ω Rm +
          (∑ c : Fin 4, (((1 - Ap * Ap) ⊗ₖ (1 : Square β)) * ω c).trace.re) +
          (∑ c : Fin 4, (((1 - Am * Am) ⊗ₖ (1 : Square β)) * ω c).trace.re) +
          (∑ c : Fin 4, (((1 : Square α) ⊗ₖ (1 - B0 * B0)) * ω c).trace.re) +
          (∑ c : Fin 4, (((1 : Square α) ⊗ₖ (1 - B1 * B1)) * ω c).trace.re)) ≤ Δ := by
      rw [← hrhs]
      have hcongr : (∑ c : Fin 4,
          ((invS2 • ((Rp c)ᴴ * Rp c + (Rm c)ᴴ * Rm c +
            ((1 - Ap * Ap) ⊗ₖ (1 : Square β)) + ((1 - Am * Am) ⊗ₖ (1 : Square β)) +
            ((1 : Square α) ⊗ₖ (1 - B0 * B0)) + ((1 : Square α) ⊗ₖ (1 - B1 * B1)))) * ω c).trace.re) =
          (∑ c : Fin 4,
            ((((2 * Real.sqrt 2 : ℝ) : ℂ) • (1 : Square (α × β)) -
              (Ap ⊗ₖ ((s0 c : ℂ) • B0 + (s1 c : ℂ) • B1) +
                Am ⊗ₖ ((s0 c : ℂ) • B0 - (s1 c : ℂ) • B1))) * ω c).trace.re) :=
        Finset.sum_congr rfl fun c _ => by rw [hsos c]
      rw [hcongr, hlhs]
      exact hchsh
    have hmul := mul_le_mul_of_nonneg_left heq (le_of_lt hS2_pos)
    rwa [← mul_assoc, mul_inv_cancel₀ (ne_of_gt hS2_pos), one_mul] at hmul
  have hnn_Rm : 0 ≤ wNormSq ω Rm := wNormSq_nonneg hω Rm
  have hnn_Ap : 0 ≤ ∑ c : Fin 4, (((1 - Ap * Ap) ⊗ₖ (1 : Square β)) * ω c).trace.re :=
    Finset.sum_nonneg fun c _ =>
      (posSemidef_trace_mul_nonneg (hAp_sq.kronecker Matrix.PosSemidef.one) (hω c)).1
  have hnn_Am : 0 ≤ ∑ c : Fin 4, (((1 - Am * Am) ⊗ₖ (1 : Square β)) * ω c).trace.re :=
    Finset.sum_nonneg fun c _ =>
      (posSemidef_trace_mul_nonneg (hAm_sq.kronecker Matrix.PosSemidef.one) (hω c)).1
  have hnn_B0 : 0 ≤ ∑ c : Fin 4, (((1 : Square α) ⊗ₖ (1 - B0 * B0)) * ω c).trace.re :=
    Finset.sum_nonneg fun c _ =>
      (posSemidef_trace_mul_nonneg (Matrix.PosSemidef.one.kronecker hB0_sq) (hω c)).1
  have hnn_B1 : 0 ≤ ∑ c : Fin 4, (((1 : Square α) ⊗ₖ (1 - B1 * B1)) * ω c).trace.re :=
    Finset.sum_nonneg fun c _ =>
      (posSemidef_trace_mul_nonneg (Matrix.PosSemidef.one.kronecker hB1_sq) (hω c)).1
  have hnn_Rp : 0 ≤ wNormSq ω Rp := wNormSq_nonneg hω Rp
  have hRp_le : wNorm ω Rp ≤ Real.sqrt (Real.sqrt 2 * Δ) := by
    unfold wNorm; exact Real.sqrt_le_sqrt (by linarith)
  have hAp_le : (∑ c : Fin 4, (((1 - Ap * Ap) ⊗ₖ (1 : Square β)) * ω c).trace.re) ≤
      Real.sqrt 2 * Δ := by linarith
  have hB0_le : (∑ c : Fin 4, (((1 : Square α) ⊗ₖ (1 - B0 * B0)) * ω c).trace.re) ≤
      Real.sqrt 2 * Δ := by linarith
  have hB1_le : (∑ c : Fin 4, (((1 : Square α) ⊗ₖ (1 - B1 * B1)) * ω c).trace.re) ≤
      Real.sqrt 2 * Δ := by linarith
  -- Now express 1 ⊗ {B0, B1} via P² - ApL² = (P + ApL)(P - ApL)
  let s01 : Fin 4 → ℝ := fun c => s0 c * s1 c
  have hs01 : ∀ c, s01 c * s01 c = 1 := fun c => by
    dsimp only [s01]
    calc (s0 c * s1 c) * (s0 c * s1 c) = (s0 c * s0 c) * (s1 c * s1 c) := by ring
      _ = 1 := by rw [hs0 c, hs1 c, mul_one]
  have hanti_eq : ∀ c : Fin 4,
      (1 : Square α) ⊗ₖ (B0 * B1 + B1 * B0) =
      ((2 * s01 c : ℝ) : ℂ) • ((P c + ApL) * (-Rp c)) +
      ((-2 * s01 c : ℝ) : ℂ) • ((1 - Ap * Ap) ⊗ₖ (1 : Square β)) +
      (s01 c : ℂ) • ((1 : Square α) ⊗ₖ (1 - B0 * B0)) +
      (s01 c : ℂ) • ((1 : Square α) ⊗ₖ (1 - B1 * B1)) := by
    intro c
    have hs01C : (s01 c : ℂ) * (s01 c : ℂ) = 1 := by exact_mod_cast hs01 c
    have hprod : (P c + ApL) * (-Rp c) = P c * P c - ApL * ApL := by
      have hneg : -Rp c = P c - ApL := by dsimp only [Rp]; abel
      rw [hneg, Matrix.add_mul, Matrix.mul_sub, Matrix.mul_sub, hP_comm c]
      abel
    rw [hprod, hP_sq c]
    have hApL2 : ApL * ApL = (Ap * Ap) ⊗ₖ (1 : Square β) := by
      dsimp only [ApL]; rw [← Matrix.mul_kronecker_mul, Matrix.one_mul]
    rw [hApL2]
    ext ⟨a1, b1⟩ ⟨a2, b2⟩
    simp only [Matrix.add_apply, Matrix.sub_apply, Matrix.smul_apply, Matrix.kroneckerMap_apply,
      Matrix.one_apply, Prod.mk.injEq, smul_eq_mul, Complex.ofReal_mul, Complex.ofReal_ofNat,
      Complex.ofReal_neg, s01]
    have hs01' : (s0 c : ℂ) * (s1 c : ℂ) * ((s0 c : ℂ) * (s1 c : ℂ)) = 1 := by
      simpa [s01] using hs01C
    by_cases ha : a1 = a2 <;> by_cases hb : b1 = b2
    · simp only [ha, hb, ite_true, one_mul, mul_one]
      have : (2 * ((s0 c : ℂ) * (s1 c : ℂ))) *
            (1 / 2 * ((B0 * B0) b2 b2 + (B1 * B1) b2 b2 +
              (s0 c : ℂ) * (s1 c : ℂ) * ((B0 * B1) b2 b2 + (B1 * B0) b2 b2)) - (Ap * Ap) a2 a2) +
          -2 * ((s0 c : ℂ) * (s1 c : ℂ)) * (1 - (Ap * Ap) a2 a2) +
          (s0 c : ℂ) * (s1 c : ℂ) * (1 - (B0 * B0) b2 b2) +
          (s0 c : ℂ) * (s1 c : ℂ) * (1 - (B1 * B1) b2 b2) =
          ((s0 c : ℂ) * (s1 c : ℂ) * ((s0 c : ℂ) * (s1 c : ℂ))) *
            ((B0 * B1) b2 b2 + (B1 * B0) b2 b2) := by ring
      rw [this, hs01', one_mul]
    · simp only [ha, hb, ite_true, ite_false, one_mul, mul_one, mul_zero, zero_mul, zero_sub]
      have : (2 * ((s0 c : ℂ) * (s1 c : ℂ))) *
            (1 / 2 * ((B0 * B0) b1 b2 + (B1 * B1) b1 b2 +
              (s0 c : ℂ) * (s1 c : ℂ) * ((B0 * B1) b1 b2 + (B1 * B0) b1 b2)) - 0) +
          0 +
          (s0 c : ℂ) * (s1 c : ℂ) * -((B0 * B0) b1 b2) +
          (s0 c : ℂ) * (s1 c : ℂ) * -((B1 * B1) b1 b2) =
          ((s0 c : ℂ) * (s1 c : ℂ) * ((s0 c : ℂ) * (s1 c : ℂ))) *
            ((B0 * B1) b1 b2 + (B1 * B0) b1 b2) := by ring
      rw [this, hs01', one_mul]
    · simp only [ha, hb, ite_true, ite_false, one_mul, mul_one, mul_zero, zero_mul, zero_sub]
      ring
    · simp [ha, hb]
  -- Take wNorm ω of both sides
  have hLHS : wNorm1 (∑ c, partialTraceLeft (ω c)) (B0 * B1 + B1 * B0) =
      wNorm ω (fun _ => (1 : Square α) ⊗ₖ (B0 * B1 + B1 * B0)) := by
    simpa using (wNorm_const_one_kronecker ω (B0 * B1 + B1 * B0) (fun _ => 1) (fun _ => by norm_num)).symm
  rw [hLHS]
  -- Bound the 4 terms
  have hT1 : wNorm ω (fun c => ((2 * s01 c : ℝ) : ℂ) • ((P c + ApL) * (-Rp c))) ≤
      (2 + 2 * Real.sqrt 2) * Real.sqrt (Real.sqrt 2 * Δ) := by
    have hsplit' : (fun c => ((2 * s01 c : ℝ) : ℂ) • ((P c + ApL) * (-Rp c))) =
        fun c =>
          (2 * invS2) • ((((s01 c * s0 c : ℝ) : ℂ) • ((1 : Square α) ⊗ₖ B0)) * (-Rp c)) +
          (2 * invS2) • ((((s01 c * s1 c : ℝ) : ℂ) • ((1 : Square α) ⊗ₖ B1)) * (-Rp c)) +
          (2 : ℂ) • ((((s01 c : ℝ) : ℂ) • ApL) * (-Rp c)) := by
      funext c
      have hP_exp : P c = invS2 • ((s0 c : ℂ) • ((1 : Square α) ⊗ₖ B0) +
          (s1 c : ℂ) • ((1 : Square α) ⊗ₖ B1)) := by
        dsimp only [P]
        rw [kronecker_smul_right', Matrix.kronecker_add, kronecker_smul_right', kronecker_smul_right']
      rw [hP_exp, Matrix.add_mul, Matrix.smul_mul, Matrix.add_mul, Matrix.smul_mul, Matrix.smul_mul]
      ext x y
      simp only [Matrix.add_apply, Matrix.smul_apply, Matrix.mul_apply, smul_eq_mul,
        Complex.ofReal_mul, Complex.ofReal_ofNat, mul_add, Finset.mul_sum, ← Finset.sum_add_distrib]
      refine Finset.sum_congr rfl fun z _ => by ring
    rw [hsplit']
    have htri1 := wNorm_add_le hω
      (fun c => (2 * invS2) • ((((s01 c * s0 c : ℝ) : ℂ) • ((1 : Square α) ⊗ₖ B0)) * (-Rp c)) +
        (2 * invS2) • ((((s01 c * s1 c : ℝ) : ℂ) • ((1 : Square α) ⊗ₖ B1)) * (-Rp c)))
      (fun c => (2 : ℂ) • ((((s01 c : ℝ) : ℂ) • ApL) * (-Rp c)))
    have htri2 := wNorm_add_le hω
      (fun c => (2 * invS2) • ((((s01 c * s0 c : ℝ) : ℂ) • ((1 : Square α) ⊗ₖ B0)) * (-Rp c)))
      (fun c => (2 * invS2) • ((((s01 c * s1 c : ℝ) : ℂ) • ((1 : Square α) ⊗ₖ B1)) * (-Rp c)))
    have hnorm_2inv : ‖(2 : ℂ) * invS2‖ = Real.sqrt 2 := by
      rw [norm_mul, Complex.norm_ofNat]
      have h1 : ‖invS2‖ = (Real.sqrt 2)⁻¹ := by
        dsimp only [invS2]; rw [norm_inv, Complex.norm_real, Real.norm_of_nonneg (by positivity)]
      rw [h1]
      have hsq : Real.sqrt 2 * Real.sqrt 2 = 2 := Real.mul_self_sqrt (by norm_num)
      field_simp [ne_of_gt hS2_pos]; linarith
    have hb0 : wNorm ω (fun c => (2 * invS2) •
        ((((s01 c * s0 c : ℝ) : ℂ) • ((1 : Square α) ⊗ₖ B0)) * (-Rp c))) ≤
        Real.sqrt 2 * wNorm ω Rp := by
      rw [wNorm_smul hω, hnorm_2inv]
      refine mul_le_mul_of_nonneg_left ?_ (le_of_lt hS2_pos)
      calc
        wNorm ω (fun c => (((s01 c * s0 c : ℝ) : ℂ) • ((1 : Square α) ⊗ₖ B0)) * (-Rp c))
            ≤ wNorm ω (fun c => -Rp c) := by
              refine wNorm_mul_left_le_one hω _ _ fun c => ?_
              have hsq : ((s01 c * s0 c : ℝ) : ℂ) * ((s01 c * s0 c : ℝ) : ℂ) = 1 := by
                exact_mod_cast (by
                  calc (s01 c * s0 c) * (s01 c * s0 c) = (s01 c * s01 c) * (s0 c * s0 c) := by ring
                    _ = 1 := by rw [hs01 c, hs0 c, mul_one])
              rw [Matrix.conjTranspose_smul, Complex.star_def, Complex.conj_ofReal,
                Matrix.smul_mul, Matrix.mul_smul, smul_smul, hsq, one_smul,
                Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one, hB0_h.eq,
                ← Matrix.mul_kronecker_mul, Matrix.one_mul,
                ← Matrix.one_kronecker_one, ← kronecker_sub']
              exact Matrix.PosSemidef.one.kronecker hB0_sq
        _ = wNorm ω Rp := wNorm_neg ω Rp
    have hb1 : wNorm ω (fun c => (2 * invS2) •
        ((((s01 c * s1 c : ℝ) : ℂ) • ((1 : Square α) ⊗ₖ B1)) * (-Rp c))) ≤
        Real.sqrt 2 * wNorm ω Rp := by
      rw [wNorm_smul hω, hnorm_2inv]
      refine mul_le_mul_of_nonneg_left ?_ (le_of_lt hS2_pos)
      calc
        wNorm ω (fun c => (((s01 c * s1 c : ℝ) : ℂ) • ((1 : Square α) ⊗ₖ B1)) * (-Rp c))
            ≤ wNorm ω (fun c => -Rp c) := by
              refine wNorm_mul_left_le_one hω _ _ fun c => ?_
              have hsq : ((s01 c * s1 c : ℝ) : ℂ) * ((s01 c * s1 c : ℝ) : ℂ) = 1 := by
                exact_mod_cast (by
                  calc (s01 c * s1 c) * (s01 c * s1 c) = (s01 c * s01 c) * (s1 c * s1 c) := by ring
                    _ = 1 := by rw [hs01 c, hs1 c, mul_one])
              rw [Matrix.conjTranspose_smul, Complex.star_def, Complex.conj_ofReal,
                Matrix.smul_mul, Matrix.mul_smul, smul_smul, hsq, one_smul,
                Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one, hB1_h.eq,
                ← Matrix.mul_kronecker_mul, Matrix.one_mul,
                ← Matrix.one_kronecker_one, ← kronecker_sub']
              exact Matrix.PosSemidef.one.kronecker hB1_sq
        _ = wNorm ω Rp := wNorm_neg ω Rp
    have hap : wNorm ω (fun c => (2 : ℂ) • ((((s01 c : ℝ) : ℂ) • ApL) * (-Rp c))) ≤
        2 * wNorm ω Rp := by
      rw [wNorm_smul hω, Complex.norm_ofNat]
      refine mul_le_mul_of_nonneg_left ?_ (by norm_num)
      calc
        wNorm ω (fun c => (((s01 c : ℝ) : ℂ) • ApL) * (-Rp c))
            ≤ wNorm ω (fun c => -Rp c) := by
              refine wNorm_mul_left_le_one hω _ _ fun c => ?_
              have hsq : (s01 c : ℂ) * (s01 c : ℂ) = 1 := by exact_mod_cast hs01 c
              rw [Matrix.conjTranspose_smul, Complex.star_def, Complex.conj_ofReal,
                Matrix.smul_mul, Matrix.mul_smul, smul_smul, hsq, one_smul, hApL_herm.eq]
              dsimp only [ApL]
              rw [← Matrix.mul_kronecker_mul, Matrix.one_mul,
                ← Matrix.one_kronecker_one, ← sub_kronecker']
              exact hAp_sq.kronecker Matrix.PosSemidef.one
        _ = wNorm ω Rp := wNorm_neg ω Rp
    have hcoeff : 0 ≤ 2 + 2 * Real.sqrt 2 := by positivity
    nlinarith
  have hT2 : wNorm ω (fun c => ((-2 * s01 c : ℝ) : ℂ) • ((1 - Ap * Ap) ⊗ₖ (1 : Square β))) ≤
      2 * Real.sqrt (Real.sqrt 2 * Δ) := by
    have hfac : (fun c => ((-2 * s01 c : ℝ) : ℂ) • ((1 - Ap * Ap) ⊗ₖ (1 : Square β))) =
        fun c => (-2 : ℂ) • ((s01 c : ℂ) • ((1 - Ap * Ap) ⊗ₖ (1 : Square β))) := by
      funext c; rw [smul_smul]; congr 1; push_cast; ring
    rw [hfac, wNorm_smul hω, norm_neg, Complex.norm_ofNat]
    refine mul_le_mul_of_nonneg_left ?_ (by norm_num)
    unfold wNorm
    refine Real.sqrt_le_sqrt ?_
    unfold wNormSq wInner
    rw [Complex.re_sum]
    calc
      (∑ c : Fin 4,
          ((((s01 c : ℂ) • ((1 - Ap * Ap) ⊗ₖ (1 : Square β)))ᴴ *
            ((s01 c : ℂ) • ((1 - Ap * Ap) ⊗ₖ (1 : Square β)))) * ω c).trace.re)
          ≤ ∑ c : Fin 4, (((1 - Ap * Ap) ⊗ₖ (1 : Square β)) * ω c).trace.re := by
            refine Finset.sum_le_sum fun c _ => ?_
            have hsq : (s01 c : ℂ) * (s01 c : ℂ) = 1 := by exact_mod_cast hs01 c
            have hM_pos : ((1 - Ap * Ap) ⊗ₖ (1 : Square β)).PosSemidef :=
              hAp_sq.kronecker Matrix.PosSemidef.one
            have h1M_pos : (1 - ((1 - Ap * Ap) ⊗ₖ (1 : Square β))).PosSemidef := by
              have : 1 - ((1 - Ap * Ap) ⊗ₖ (1 : Square β)) = (Ap * Ap) ⊗ₖ (1 : Square β) := by
                rw [← Matrix.one_kronecker_one, ← sub_kronecker']; simp
              rw [this]; nth_rw 1 [← hAp_h.eq]
              exact (Matrix.posSemidef_conjTranspose_mul_self Ap).kronecker Matrix.PosSemidef.one
            rw [Matrix.conjTranspose_smul, Complex.star_def, Complex.conj_ofReal,
              Matrix.smul_mul, Matrix.mul_smul, smul_smul, hsq, one_smul, hM_pos.isHermitian.eq]
            exact trace_mul_sq_le_of_posSemidef_le_one hM_pos h1M_pos (hω c)
      _ ≤ Real.sqrt 2 * Δ := hAp_le
  have hT3 : wNorm ω (fun c => (s01 c : ℂ) • ((1 : Square α) ⊗ₖ (1 - B0 * B0))) ≤
      Real.sqrt (Real.sqrt 2 * Δ) := by
    unfold wNorm
    refine Real.sqrt_le_sqrt ?_
    unfold wNormSq wInner
    rw [Complex.re_sum]
    calc
      (∑ c : Fin 4,
          ((((s01 c : ℂ) • ((1 : Square α) ⊗ₖ (1 - B0 * B0)))ᴴ *
            ((s01 c : ℂ) • ((1 : Square α) ⊗ₖ (1 - B0 * B0)))) * ω c).trace.re)
          ≤ ∑ c : Fin 4, (((1 : Square α) ⊗ₖ (1 - B0 * B0)) * ω c).trace.re := by
            refine Finset.sum_le_sum fun c _ => ?_
            have hsq : (s01 c : ℂ) * (s01 c : ℂ) = 1 := by exact_mod_cast hs01 c
            have hM_pos : ((1 : Square α) ⊗ₖ (1 - B0 * B0)).PosSemidef :=
              Matrix.PosSemidef.one.kronecker hB0_sq
            have h1M_pos : (1 - ((1 : Square α) ⊗ₖ (1 - B0 * B0))).PosSemidef := by
              have : 1 - ((1 : Square α) ⊗ₖ (1 - B0 * B0)) = (1 : Square α) ⊗ₖ (B0 * B0) := by
                rw [← Matrix.one_kronecker_one, ← kronecker_sub']; simp
              rw [this]; nth_rw 1 [← hB0_h.eq]
              exact Matrix.PosSemidef.one.kronecker (Matrix.posSemidef_conjTranspose_mul_self B0)
            rw [Matrix.conjTranspose_smul, Complex.star_def, Complex.conj_ofReal,
              Matrix.smul_mul, Matrix.mul_smul, smul_smul, hsq, one_smul, hM_pos.isHermitian.eq]
            exact trace_mul_sq_le_of_posSemidef_le_one hM_pos h1M_pos (hω c)
      _ ≤ Real.sqrt 2 * Δ := hB0_le
  have hT4 : wNorm ω (fun c => (s01 c : ℂ) • ((1 : Square α) ⊗ₖ (1 - B1 * B1))) ≤
      Real.sqrt (Real.sqrt 2 * Δ) := by
    unfold wNorm
    refine Real.sqrt_le_sqrt ?_
    unfold wNormSq wInner
    rw [Complex.re_sum]
    calc
      (∑ c : Fin 4,
          ((((s01 c : ℂ) • ((1 : Square α) ⊗ₖ (1 - B1 * B1)))ᴴ *
            ((s01 c : ℂ) • ((1 : Square α) ⊗ₖ (1 - B1 * B1)))) * ω c).trace.re)
          ≤ ∑ c : Fin 4, (((1 : Square α) ⊗ₖ (1 - B1 * B1)) * ω c).trace.re := by
            refine Finset.sum_le_sum fun c _ => ?_
            have hsq : (s01 c : ℂ) * (s01 c : ℂ) = 1 := by exact_mod_cast hs01 c
            have hM_pos : ((1 : Square α) ⊗ₖ (1 - B1 * B1)).PosSemidef :=
              Matrix.PosSemidef.one.kronecker hB1_sq
            have h1M_pos : (1 - ((1 : Square α) ⊗ₖ (1 - B1 * B1))).PosSemidef := by
              have : 1 - ((1 : Square α) ⊗ₖ (1 - B1 * B1)) = (1 : Square α) ⊗ₖ (B1 * B1) := by
                rw [← Matrix.one_kronecker_one, ← kronecker_sub']; simp
              rw [this]; nth_rw 1 [← hB1_h.eq]
              exact Matrix.PosSemidef.one.kronecker (Matrix.posSemidef_conjTranspose_mul_self B1)
            rw [Matrix.conjTranspose_smul, Complex.star_def, Complex.conj_ofReal,
              Matrix.smul_mul, Matrix.mul_smul, smul_smul, hsq, one_smul, hM_pos.isHermitian.eq]
            exact trace_mul_sq_le_of_posSemidef_le_one hM_pos h1M_pos (hω c)
      _ ≤ Real.sqrt 2 * Δ := hB1_le
  have hfun : (fun _ : Fin 4 => (1 : Square α) ⊗ₖ (B0 * B1 + B1 * B0)) =
      fun c =>
        (((2 * s01 c : ℝ) : ℂ) • ((P c + ApL) * (-Rp c)) +
          ((-2 * s01 c : ℝ) : ℂ) • ((1 - Ap * Ap) ⊗ₖ (1 : Square β)) +
          (s01 c : ℂ) • ((1 : Square α) ⊗ₖ (1 - B0 * B0))) +
        (s01 c : ℂ) • ((1 : Square α) ⊗ₖ (1 - B1 * B1)) := funext hanti_eq
  rw [hfun]
  have ha1 := wNorm_add_le hω
    (fun c => ((2 * s01 c : ℝ) : ℂ) • ((P c + ApL) * (-Rp c)) +
      ((-2 * s01 c : ℝ) : ℂ) • ((1 - Ap * Ap) ⊗ₖ (1 : Square β)) +
      (s01 c : ℂ) • ((1 : Square α) ⊗ₖ (1 - B0 * B0)))
    (fun c => (s01 c : ℂ) • ((1 : Square α) ⊗ₖ (1 - B1 * B1)))
  have ha2 := wNorm_add_le hω
    (fun c => ((2 * s01 c : ℝ) : ℂ) • ((P c + ApL) * (-Rp c)) +
      ((-2 * s01 c : ℝ) : ℂ) • ((1 - Ap * Ap) ⊗ₖ (1 : Square β)))
    (fun c => (s01 c : ℂ) • ((1 : Square α) ⊗ₖ (1 - B0 * B0)))
  have ha3 := wNorm_add_le hω
    (fun c => ((2 * s01 c : ℝ) : ℂ) • ((P c + ApL) * (-Rp c)))
    (fun c => ((-2 * s01 c : ℝ) : ℂ) • ((1 - Ap * Ap) ⊗ₖ (1 : Square β)))
  have hs2_le : Real.sqrt 2 ≤ 2 := Real.sqrt_le_iff.mpr ⟨by norm_num, by norm_num⟩
  have hsr_le : Real.sqrt (Real.sqrt 2 * Δ) ≤ 2 * Real.sqrt Δ := by
    rw [Real.sqrt_mul (le_of_lt hS2_pos)]
    have hss : Real.sqrt (Real.sqrt 2) ≤ 2 :=
      Real.sqrt_le_iff.mpr ⟨by norm_num, by linarith⟩
    nlinarith [Real.sqrt_nonneg Δ]
  have hsr_nn : 0 ≤ Real.sqrt (Real.sqrt 2 * Δ) := Real.sqrt_nonneg _
  nlinarith

end CHSHSOS

/-! ### Section 3: Ideal Single-Site Values & Concrete Single-Site Self-Testing Bounds -/

section ConcreteSingleSite

variable {n : ℕ} {d : Dimensions n}

lemma ideal_single_site_corr_val (s_i : Fin 9) (q : Fin 4) (hq : q ≠ 0) :
    ((1 / 2 : ℂ) * ((idealRefObs s_i)ᵀ * pauli q).trace).re =
      match s_i.val, q.val with
      | 0, 2 => 1
      | 1, 1 => 1
      | 2, 3 => -1
      | 3, 1 => (Real.sqrt 2)⁻¹
      | 3, 2 => (Real.sqrt 2)⁻¹
      | 4, 1 => (Real.sqrt 2)⁻¹
      | 4, 2 => -(Real.sqrt 2)⁻¹
      | 5, 1 => (Real.sqrt 2)⁻¹
      | 5, 3 => -(Real.sqrt 2)⁻¹
      | 6, 1 => (Real.sqrt 2)⁻¹
      | 6, 3 => (Real.sqrt 2)⁻¹
      | 7, 2 => (Real.sqrt 2)⁻¹
      | 7, 3 => -(Real.sqrt 2)⁻¹
      | 8, 2 => (Real.sqrt 2)⁻¹
      | 8, 3 => (Real.sqrt 2)⁻¹
      | _, _ => 0 := by
  have hsq2 : Real.sqrt 2 * Real.sqrt 2 = 2 := Real.mul_self_sqrt (by norm_num)
  have hpos2 : (0 : ℝ) < Real.sqrt 2 := Real.sqrt_pos.mpr (by norm_num)
  fin_cases s_i <;> fin_cases q
  all_goals first
    | contradiction
    | (simp [idealRefObs, pauli, invSqrt2, Matrix.trace, Matrix.diag, Matrix.mul_apply,
        Matrix.transpose_apply, Fin.sum_univ_two];
       try (field_simp [ne_of_gt hpos2]; linarith))

/-- Single-site correlation discrepancy from `maxTV ≤ ε`. -/
lemma site_single_corr_abs_sub_le (src : Sources d) (observed : Measurements d (idealSize n))
    {ε : ℝ}
    (href : maxTV (correlations src observed (inputState src))
      (correlations (idealSources n) (idealMeasurements n) (inputState (idealSources n))) ≤ ε)
    (i : Fin n) (s_i : Fin 9) (q : Fin 4) (hq : q ≠ 0) :
    |(∑ c : Fin 4, pauliSign c q *
        ((refObs observed i s_i ⊗ₖ bobObs src observed i (pauli3Of4 q)) *
          sitePostState src observed i c).trace.re) -
      ((1 / 2 : ℂ) * ((idealRefObs s_i)ᵀ * pauli q).trace).re| ≤ 2 * ε := by
  let x : Fin n → Fin 9 := fun _ => s_i
  let z : Fin (idealSize n).receiverSettings := prodSetting (fun _ => pauli3Of4 q)
  have hphys :
      (∑ o : Outcomes n (idealSize n),
        (signBit (o.1 i) * pauliSign (o.2.1 i) q * signBit ((qubitsEquiv n).symm o.2.2 i)) *
          correlations src observed (inputState src) (x, fun _ => 0, z) o) =
      ∑ c : Fin 4, pauliSign c q *
        ((refObs observed i s_i ⊗ₖ bobObs src observed i (pauli3Of4 q)) *
          sitePostState src observed i c).trace.re :=
    weighted_correlation_single_site src observed i x z
      signBit (fun c => pauliSign c q) (fun b => signBit ((qubitsEquiv n).symm b i))
  have hideal := ideal_single_site_exp i x s_i rfl q hq
  rw [← hphys, ← hideal]
  have hw : ∀ o : Outcomes n (idealSize n),
      |signBit (o.1 i) * pauliSign (o.2.1 i) q * signBit ((qubitsEquiv n).symm o.2.2 i)| ≤ 1 := by
    intro o
    rw [abs_mul, abs_mul]
    have h1 : |signBit (o.1 i)| = 1 := by
      change |if (o.1 i : Fin 2) = 0 then (1 : ℝ) else -1| = 1; split_ifs <;> norm_num
    have h2 : |pauliSign (o.2.1 i) q| = 1 := by
      have := pauliSign_mul_self (o.2.1 i) q
      have hsq : |pauliSign (o.2.1 i) q| ^ 2 = 1 := by rw [sq_abs, sq, this]
      nlinarith [abs_nonneg (pauliSign (o.2.1 i) q)]
    have h3 : |signBit ((qubitsEquiv n).symm o.2.2 i)| = 1 := by
      generalize hb : (qubitsEquiv n).symm o.2.2 i = b; fin_cases b <;> simp [signBit]
    rw [h1, h2, h3]; norm_num
  have htv := abs_weighted_correlation_sub_le
    (correlations src observed (inputState src))
    (correlations (idealSources n) (idealMeasurements n) (inputState (idealSources n)))
    (x, fun _ => 0, z)
    (fun o => signBit (o.1 i) * pauliSign (o.2.1 i) q * signBit ((qubitsEquiv n).symm o.2.2 i))
    hw
  linarith

/-- Direct single-site correlation bounds for `q ∈ {1 (X), 2 (Z), 3 (Y)}`. -/
lemma site_direct_bounds (src : Sources d) (observed : Measurements d (idealSize n))
    {ε : ℝ} (hε : 0 ≤ ε)
    (href : maxTV (correlations src observed (inputState src))
      (correlations (idealSources n) (idealMeasurements n) (inputState (idealSources n))) ≤ ε)
    (i : Fin n) (q : Fin 4) (hq : q ≠ 0) :
    let ω := sitePostState src observed i
    let A := refObs observed i (refSettingOf4 q)
    let Ah := refHat observed i (refSettingOf4 q)
    let B := bobObs src observed i (pauli3Of4 q)
    let Bh := bobHat src observed i (pauli3Of4 q)
    let sgn : Fin 4 → ℝ := fun c => pauliYSign1 q * pauliSign c q
    wNorm ω (fun c => A ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
        (sgn c : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ B)) ≤ 2 * Real.sqrt ε ∧
    wNorm1 (rhoA_i src i) (Ah - A) ≤ 2 * Real.sqrt ε ∧
    wNorm1 (sigmaB_i src i) (Bh - B) ≤ 2 * Real.sqrt ε ∧
    wNorm ω (fun c => Ah ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
        (sgn c : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ Bh)) ≤ 6 * Real.sqrt ε := by
  intro ω A Ah B Bh sgn
  have hω : ∀ c, (ω c).PosSemidef := fun c => sitePostState_posSemidef src observed i c
  have hω_tr : ∑ c : Fin 4, (ω c).trace.re = 1 := by
    rw [← Complex.re_sum, sum_sitePostState_trace]; simp
  have hsgn : ∀ c, sgn c * sgn c = 1 := fun c => by
    dsimp only [sgn]
    have h1 : pauliYSign1 q * pauliYSign1 q = 1 := by simpa [sq] using pauliYSign1_sq q
    have h2 : pauliSign c q * pauliSign c q = 1 := pauliSign_mul_self c q
    calc (pauliYSign1 q * pauliSign c q) * (pauliYSign1 q * pauliSign c q)
        = (pauliYSign1 q * pauliYSign1 q) * (pauliSign c q * pauliSign c q) := by ring
      _ = 1 := by rw [h1, h2, mul_one]
  -- Evaluate ideal direct correlation = pauliYSign1 q
  have hideal_val : ((1 / 2 : ℂ) * ((idealRefObs (refSettingOf4 q))ᵀ * pauli q).trace).re =
      pauliYSign1 q := by
    fin_cases q
    · contradiction
    · simpa [refSettingOf4, pauliYSign1] using ideal_single_site_corr_val 1 1 (by decide)
    · simpa [refSettingOf4, pauliYSign1] using ideal_single_site_corr_val 0 2 (by decide)
    · simpa [refSettingOf4, pauliYSign1] using ideal_single_site_corr_val 2 3 (by decide)
  have hcorr_abs := site_single_corr_abs_sub_le src observed href i (refSettingOf4 q) q hq
  rw [hideal_val] at hcorr_abs
  have hcorr_ge : 1 - 2 * ε ≤
      (wInner ω (fun _ => A ⊗ₖ (1 : Square (Fin (d.b i : ℕ))))
        (fun c => (sgn c : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ B))).re := by
    have hwin : (wInner ω (fun _ => A ⊗ₖ (1 : Square (Fin (d.b i : ℕ))))
        (fun c => (sgn c : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ B))).re =
        pauliYSign1 q * ∑ c : Fin 4, pauliSign c q * ((A ⊗ₖ B) * ω c).trace.re := by
      unfold wInner
      rw [Complex.re_sum, Finset.mul_sum]
      refine Finset.sum_congr rfl fun c _ => ?_
      rw [Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one, (refObs_herm _ _ _).eq,
        Matrix.mul_smul, ← Matrix.mul_kronecker_mul, Matrix.mul_one, Matrix.one_mul,
        Matrix.smul_mul, Matrix.trace_smul, smul_eq_mul, Complex.mul_re,
        Complex.ofReal_re, Complex.ofReal_im, zero_mul, sub_zero]
      dsimp only [sgn]; ring
    rw [hwin]
    have hy_sq : pauliYSign1 q * pauliYSign1 q = 1 := by simpa [sq] using pauliYSign1_sq q
    have hprod_abs : |pauliYSign1 q * (∑ c : Fin 4, pauliSign c q * ((A ⊗ₖ B) * ω c).trace.re) - 1| ≤
        2 * ε := by
      have heq : pauliYSign1 q * (∑ c : Fin 4, pauliSign c q * ((A ⊗ₖ B) * ω c).trace.re) - 1 =
          pauliYSign1 q * ((∑ c : Fin 4, pauliSign c q * ((A ⊗ₖ B) * ω c).trace.re) - pauliYSign1 q) := by
        calc pauliYSign1 q * (∑ c, pauliSign c q * ((A ⊗ₖ B) * ω c).trace.re) - 1
            = pauliYSign1 q * (∑ c, pauliSign c q * ((A ⊗ₖ B) * ω c).trace.re) -
                pauliYSign1 q * pauliYSign1 q := by rw [hy_sq]
          _ = _ := by ring
      rw [heq, abs_mul]
      have hy_abs : |pauliYSign1 q| = 1 := by
        have h : |pauliYSign1 q| ^ 2 = 1 := by rw [sq_abs, sq, hy_sq]
        nlinarith [abs_nonneg (pauliYSign1 q)]
      rw [hy_abs, one_mul]
      exact hcorr_abs
    linarith [(abs_le.mp hprod_abs).1]
  have hsub := wNorm_sub_sq_le_of_corr hω hω_tr
    (fun _ => A ⊗ₖ (1 : Square (Fin (d.b i : ℕ))))
    (fun c => (sgn c : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ B))
    (fun _ => by rw [Matrix.IsHermitian, Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one, (refObs_herm _ _ _).eq])
    (fun c => by rw [Matrix.IsHermitian, Matrix.conjTranspose_smul, Complex.star_def, Complex.conj_ofReal, Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one, (bobObs_herm _ _ _ _).eq])
    (fun _ => by
      rw [← Matrix.mul_kronecker_mul, Matrix.one_mul, ← Matrix.one_kronecker_one, ← sub_kronecker']
      exact (refObs_sq_le_one _ _ _).kronecker Matrix.PosSemidef.one)
    (fun c => by
      have hsq : (sgn c : ℂ) * (sgn c : ℂ) = 1 := by exact_mod_cast hsgn c
      rw [Matrix.smul_mul, Matrix.mul_smul, smul_smul, hsq, one_smul,
        ← Matrix.mul_kronecker_mul, Matrix.one_mul, ← Matrix.one_kronecker_one, ← kronecker_sub']
      exact Matrix.PosSemidef.one.kronecker (bobObs_sq_le_one _ _ _ _))
  have h4ε : 2 - 2 * (wInner ω (fun _ => A ⊗ₖ (1 : Square (Fin (d.b i : ℕ))))
      (fun c => (sgn c : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ B))).re ≤ 4 * ε := by linarith
  have hsqrt4 : Real.sqrt (4 * ε) = 2 * Real.sqrt ε := by
    rw [Real.sqrt_mul (by norm_num : (0 : ℝ) ≤ 4)]
    have : Real.sqrt 4 = 2 := by
      rw [show (4 : ℝ) = 2 ^ 2 by norm_num, Real.sqrt_sq (by norm_num)]
    rw [this]
  have hbound1 : wNorm ω (fun c => A ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
      (sgn c : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ B)) ≤ 2 * Real.sqrt ε := by
    rw [← hsqrt4]
    exact Real.sqrt_le_sqrt (le_trans hsub.1 h4ε)
  have hboundA : wNorm1 (rhoA_i src i) (Ah - A) ≤ 2 * Real.sqrt ε := by
    rw [← hsqrt4]
    refine wNorm1_le_sqrt_of_sq_le (rhoA_i_posSemidef src i) (Ah - A) ?_
    have hAh_h : (Ah - A).IsHermitian := (refHat_herm _ _ _).sub (refObs_herm _ _ _)
    rw [hAh_h.eq]
    have hle := trace_mul_le_of_posSemidef (rhoA_i_posSemidef src i)
      (signMat_sub_sq_le (refObs_herm observed i (refSettingOf4 q)) (refObs_sq_le_one observed i (refSettingOf4 q)))
    have htr_eq : ((1 - A * A) * rhoA_i src i).trace.re =
        ∑ c : Fin 4, ((1 - (A ⊗ₖ (1 : Square (Fin (d.b i : ℕ)))) *
          (A ⊗ₖ (1 : Square (Fin (d.b i : ℕ))))) * ω c).trace.re := by
      rw [← sum_sitePostState_partialTraceRight src observed i, Matrix.mul_sum, Matrix.trace_sum,
        Complex.re_sum]
      refine Finset.sum_congr rfl fun c _ => ?_
      rw [← Matrix.mul_kronecker_mul, Matrix.one_mul, ← Matrix.one_kronecker_one,
        ← sub_kronecker', trace_mul_kronecker_one_right]
    change ((Ah - A) * (Ah - A) * rhoA_i src i).trace.re ≤
        ((1 - A * A) * rhoA_i src i).trace.re at hle
    linarith [hsub.2.1]
  have hboundB : wNorm1 (sigmaB_i src i) (Bh - B) ≤ 2 * Real.sqrt ε := by
    rw [← hsqrt4]
    refine wNorm1_le_sqrt_of_sq_le (sigmaB_i_posSemidef src i) (Bh - B) ?_
    have hBh_h : (Bh - B).IsHermitian := (bobHat_herm _ _ _ _).sub (bobObs_herm _ _ _ _)
    rw [hBh_h.eq]
    have hle := trace_mul_le_of_posSemidef (sigmaB_i_posSemidef src i)
      (signMat_sub_sq_le (bobObs_herm src observed i (pauli3Of4 q)) (bobObs_sq_le_one src observed i (pauli3Of4 q)))
    have htr_eq : ((1 - B * B) * sigmaB_i src i).trace.re =
        ∑ c : Fin 4, ((1 - ((sgn c : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ B)) *
          ((sgn c : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ B))) * ω c).trace.re := by
      rw [← sum_sitePostState_partialTraceLeft src observed i, Matrix.mul_sum, Matrix.trace_sum,
        Complex.re_sum]
      refine Finset.sum_congr rfl fun c _ => ?_
      have hsq : (sgn c : ℂ) * (sgn c : ℂ) = 1 := by exact_mod_cast hsgn c
      rw [Matrix.smul_mul, Matrix.mul_smul, smul_smul, hsq, one_smul,
        ← Matrix.mul_kronecker_mul, Matrix.one_mul, ← Matrix.one_kronecker_one,
        ← kronecker_sub', trace_mul_kronecker_one_left]
    change ((Bh - B) * (Bh - B) * sigmaB_i src i).trace.re ≤
        ((1 - B * B) * sigmaB_i src i).trace.re at hle
    linarith [hsub.2.2]
  have hbound_hat : wNorm ω (fun c => Ah ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
      (sgn c : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ Bh)) ≤ 6 * Real.sqrt ε := by
    have hdecomp : (fun c => Ah ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
        (sgn c : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ Bh)) =
        fun c =>
          ((Ah - A) ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) +
            (A ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
              (sgn c : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ B))) +
          ((-sgn c : ℝ) : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ (Bh - B)) := by
      funext c
      rw [sub_kronecker', kronecker_sub', Complex.ofReal_neg, neg_smul, smul_sub]
      abel
    rw [hdecomp]
    have htri1 := wNorm_add_le hω
      (fun c => (Ah - A) ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) +
        (A ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
          (sgn c : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ B)))
      (fun c => ((-sgn c : ℝ) : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ (Bh - B)))
    have htri2 := wNorm_add_le hω
      (fun _ => (Ah - A) ⊗ₖ (1 : Square (Fin (d.b i : ℕ))))
      (fun c => A ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
        (sgn c : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ B))
    have hA_eq : wNorm ω (fun _ => (Ah - A) ⊗ₖ (1 : Square (Fin (d.b i : ℕ)))) =
        wNorm1 (rhoA_i src i) (Ah - A) := by
      have h := wNorm_const_kronecker_one ω (Ah - A) (fun _ => 1) (fun _ => by norm_num)
      simp only [Complex.ofReal_one, one_smul] at h
      rw [h, show ∑ k : Fin 4, partialTraceRight (ω k) = rhoA_i src i from
        sum_sitePostState_partialTraceRight src observed i]
    have hB_eq : wNorm ω (fun c => ((-sgn c : ℝ) : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ (Bh - B))) =
        wNorm1 (sigmaB_i src i) (Bh - B) := by
      have h := wNorm_const_one_kronecker ω (Bh - B) (fun c => -sgn c)
        (fun c => by rw [neg_mul_neg]; exact hsgn c)
      rw [h, show ∑ k : Fin 4, partialTraceLeft (ω k) = sigmaB_i src i from
        sum_sitePostState_partialTraceLeft src observed i]
    linarith
  exact ⟨hbound1, hboundA, hboundB, hbound_hat⟩

/-- Generic single-site anticommutator lifting: given `‖{B0, B1}‖_{σB} ≤ 60 √ε` and direct bounds
    for `(q0, q1)`, deduce `‖{B̂0, B̂1}‖_{σB} ≤ 72 √ε` and `‖{Â0, Â1}‖_{ρA} ≤ 96 √ε`. -/
private lemma lift_and_push_anticomm (src : Sources d) (observed : Measurements d (idealSize n))
    {ε : ℝ} (hε : 0 ≤ ε)
    (href : maxTV (correlations src observed (inputState src))
      (correlations (idealSources n) (idealMeasurements n) (inputState (idealSources n))) ≤ ε)
    (i : Fin n) (q0 q1 : Fin 4) (hq0 : q0 ≠ 0) (hq1 : q1 ≠ 0)
    (hraw : wNorm1 (sigmaB_i src i)
      (bobObs src observed i (pauli3Of4 q0) * bobObs src observed i (pauli3Of4 q1) +
        bobObs src observed i (pauli3Of4 q1) * bobObs src observed i (pauli3Of4 q0)) ≤
      60 * Real.sqrt ε) :
    wNorm1 (sigmaB_i src i)
      (bobHat src observed i (pauli3Of4 q0) * bobHat src observed i (pauli3Of4 q1) +
        bobHat src observed i (pauli3Of4 q1) * bobHat src observed i (pauli3Of4 q0)) ≤
      72 * Real.sqrt ε ∧
    wNorm1 (rhoA_i src i)
      (refHat observed i (refSettingOf4 q0) * refHat observed i (refSettingOf4 q1) +
        refHat observed i (refSettingOf4 q1) * refHat observed i (refSettingOf4 q0)) ≤
      96 * Real.sqrt ε := by
  let ω := sitePostState src observed i
  have hω : ∀ c, (ω c).PosSemidef := fun c => sitePostState_posSemidef src observed i c
  have hσB : (sigmaB_i src i).PosSemidef := sigmaB_i_posSemidef src i
  have hρA : (rhoA_i src i).PosSemidef := rhoA_i_posSemidef src i
  have hptL : ∑ c : Fin 4, partialTraceLeft (ω c) = sigmaB_i src i :=
    sum_sitePostState_partialTraceLeft src observed i
  have hptR : ∑ c : Fin 4, partialTraceRight (ω c) = rhoA_i src i :=
    sum_sitePostState_partialTraceRight src observed i
  let A0 := refObs observed i (refSettingOf4 q0)
  let A1 := refObs observed i (refSettingOf4 q1)
  let Ah0 := refHat observed i (refSettingOf4 q0)
  let Ah1 := refHat observed i (refSettingOf4 q1)
  let B0 := bobObs src observed i (pauli3Of4 q0)
  let B1 := bobObs src observed i (pauli3Of4 q1)
  let Bh0 := bobHat src observed i (pauli3Of4 q0)
  let Bh1 := bobHat src observed i (pauli3Of4 q1)
  let s0 : Fin 4 → ℝ := fun c => pauliYSign1 q0 * pauliSign c q0
  let s1 : Fin 4 → ℝ := fun c => pauliYSign1 q1 * pauliSign c q1
  have hs0 : ∀ c, s0 c * s0 c = 1 := fun c => by
    dsimp only [s0]
    have h1 : pauliYSign1 q0 * pauliYSign1 q0 = 1 := by simpa [sq] using pauliYSign1_sq q0
    have h2 : pauliSign c q0 * pauliSign c q0 = 1 := pauliSign_mul_self c q0
    calc (pauliYSign1 q0 * pauliSign c q0) * (pauliYSign1 q0 * pauliSign c q0)
        = (pauliYSign1 q0 * pauliYSign1 q0) * (pauliSign c q0 * pauliSign c q0) := by ring
      _ = 1 := by rw [h1, h2, mul_one]
  have hs1 : ∀ c, s1 c * s1 c = 1 := fun c => by
    dsimp only [s1]
    have h1 : pauliYSign1 q1 * pauliYSign1 q1 = 1 := by simpa [sq] using pauliYSign1_sq q1
    have h2 : pauliSign c q1 * pauliSign c q1 = 1 := pauliSign_mul_self c q1
    calc (pauliYSign1 q1 * pauliSign c q1) * (pauliYSign1 q1 * pauliSign c q1)
        = (pauliYSign1 q1 * pauliYSign1 q1) * (pauliSign c q1 * pauliSign c q1) := by ring
      _ = 1 := by rw [h1, h2, mul_one]
  obtain ⟨hd0, _, hB0_d, hhat0⟩ := site_direct_bounds src observed hε href i q0 hq0
  obtain ⟨hd1, _, hB1_d, hhat1⟩ := site_direct_bounds src observed hε href i q1 hq1
  -- Step 1: Lift {B0, B1} -> {Bh0, Bh1}
  have hBhat_anti : wNorm1 (sigmaB_i src i) (Bh0 * Bh1 + Bh1 * Bh0) ≤ 72 * Real.sqrt ε := by
    have hdecomp : Bh0 * Bh1 + Bh1 * Bh0 =
        (B0 * B1 + B1 * B0) +
          (Bh0 * (Bh1 - B1) + (Bh0 - B0) * B1) +
          (Bh1 * (Bh0 - B0) + (Bh1 - B1) * B0) := by
      simp only [Matrix.mul_sub, Matrix.sub_mul]; abel
    rw [hdecomp]
    have ht1 := wNorm1_add_le hσB
      ((B0 * B1 + B1 * B0) + (Bh0 * (Bh1 - B1) + (Bh0 - B0) * B1))
      (Bh1 * (Bh0 - B0) + (Bh1 - B1) * B0)
    have ht2 := wNorm1_add_le hσB (B0 * B1 + B1 * B0) (Bh0 * (Bh1 - B1) + (Bh0 - B0) * B1)
    have ht3 := wNorm1_add_le hσB (Bh0 * (Bh1 - B1)) ((Bh0 - B0) * B1)
    have ht4 := wNorm1_add_le hσB (Bh1 * (Bh0 - B0)) ((Bh1 - B1) * B0)
    have h1 : wNorm1 (sigmaB_i src i) (Bh0 * (Bh1 - B1)) ≤ 2 * Real.sqrt ε := by
      have hle := wNorm1_mul_left_le_one hσB Bh0 (Bh1 - B1) (by
        rw [(bobHat_herm _ _ _ _).eq, bobHat_sq, sub_self]; exact Matrix.PosSemidef.zero)
      linarith
    have h2 : wNorm1 (sigmaB_i src i) (Bh1 * (Bh0 - B0)) ≤ 2 * Real.sqrt ε := by
      have hle := wNorm1_mul_left_le_one hσB Bh1 (Bh0 - B0) (by
        rw [(bobHat_herm _ _ _ _).eq, bobHat_sq, sub_self]; exact Matrix.PosSemidef.zero)
      linarith
    have h3 : wNorm1 (sigmaB_i src i) ((Bh0 - B0) * B1) ≤ 4 * Real.sqrt ε := by
      have hle := wNorm_mul_right_via_partner_B hω (Bh0 - B0) B1 A1 s1 hs1
        (one_sub_signMat_sub_sq_posSemidef (bobObs_herm _ _ _ _) (bobObs_sq_le_one _ _ _ _))
        (by rw [(refObs_herm _ _ _).eq]; exact refObs_sq_le_one _ _ _)
      rw [hptL] at hle
      have hneg : wNorm ω (fun c => (1 : Square (Fin (d.a i : ℕ))) ⊗ₖ B1 -
            (s1 c : ℂ) • (A1 ⊗ₖ (1 : Square (Fin (d.b i : ℕ))))) =
          wNorm ω (fun c => A1 ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
            (s1 c : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ B1)) := by
        have h1' : (fun c => (1 : Square (Fin (d.a i : ℕ))) ⊗ₖ B1 -
              (s1 c : ℂ) • (A1 ⊗ₖ (1 : Square (Fin (d.b i : ℕ))))) =
            fun c => ((-s1 c : ℝ) : ℂ) • (A1 ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
              (s1 c : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ B1)) := by
          funext c
          have hsq : (s1 c : ℂ) * (s1 c : ℂ) = 1 := by exact_mod_cast hs1 c
          rw [smul_sub, smul_smul, Complex.ofReal_neg, neg_mul, hsq, neg_smul, neg_smul, one_smul]
          abel
        rw [h1']
        unfold wNorm wNormSq wInner
        apply congrArg Real.sqrt
        apply congrArg Complex.re
        refine Finset.sum_congr rfl fun c _ => ?_
        have hsq : ((-s1 c : ℝ) : ℂ) * ((-s1 c : ℝ) : ℂ) = 1 := by
          exact_mod_cast (by rw [neg_mul_neg]; exact hs1 c)
        rw [Matrix.conjTranspose_smul, Complex.star_def, Complex.conj_ofReal,
          Matrix.smul_mul, Matrix.mul_smul, smul_smul, hsq, one_smul]
      rw [hneg] at hle
      linarith
    have h4 : wNorm1 (sigmaB_i src i) ((Bh1 - B1) * B0) ≤ 4 * Real.sqrt ε := by
      have hle := wNorm_mul_right_via_partner_B hω (Bh1 - B1) B0 A0 s0 hs0
        (one_sub_signMat_sub_sq_posSemidef (bobObs_herm _ _ _ _) (bobObs_sq_le_one _ _ _ _))
        (by rw [(refObs_herm _ _ _).eq]; exact refObs_sq_le_one _ _ _)
      rw [hptL] at hle
      have hneg : wNorm ω (fun c => (1 : Square (Fin (d.a i : ℕ))) ⊗ₖ B0 -
            (s0 c : ℂ) • (A0 ⊗ₖ (1 : Square (Fin (d.b i : ℕ))))) =
          wNorm ω (fun c => A0 ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
            (s0 c : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ B0)) := by
        have h1' : (fun c => (1 : Square (Fin (d.a i : ℕ))) ⊗ₖ B0 -
              (s0 c : ℂ) • (A0 ⊗ₖ (1 : Square (Fin (d.b i : ℕ))))) =
            fun c => ((-s0 c : ℝ) : ℂ) • (A0 ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
              (s0 c : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ B0)) := by
          funext c
          have hsq : (s0 c : ℂ) * (s0 c : ℂ) = 1 := by exact_mod_cast hs0 c
          rw [smul_sub, smul_smul, Complex.ofReal_neg, neg_mul, hsq, neg_smul, neg_smul, one_smul]
          abel
        rw [h1']
        unfold wNorm wNormSq wInner
        apply congrArg Real.sqrt
        apply congrArg Complex.re
        refine Finset.sum_congr rfl fun c _ => ?_
        have hsq : ((-s0 c : ℝ) : ℂ) * ((-s0 c : ℝ) : ℂ) = 1 := by
          exact_mod_cast (by rw [neg_mul_neg]; exact hs0 c)
        rw [Matrix.conjTranspose_smul, Complex.star_def, Complex.conj_ofReal,
          Matrix.smul_mul, Matrix.mul_smul, smul_smul, hsq, one_smul]
      rw [hneg] at hle
      linarith
    linarith
  -- Step 2: Push {Bh0, Bh1} across ω to {Ah0, Ah1}
  have hAhat_anti : wNorm1 (rhoA_i src i) (Ah0 * Ah1 + Ah1 * Ah0) ≤ 96 * Real.sqrt ε := by
    let s01 : Fin 4 → ℝ := fun c => s0 c * s1 c
    have hs01 : ∀ c, s01 c * s01 c = 1 := fun c => by
      dsimp only [s01]
      calc (s0 c * s1 c) * (s0 c * s1 c) = (s0 c * s0 c) * (s1 c * s1 c) := by ring
        _ = 1 := by rw [hs0 c, hs1 c, mul_one]
    have hL : wNorm1 (rhoA_i src i) (Ah0 * Ah1 + Ah1 * Ah0) =
        wNorm ω (fun _ => (Ah0 * Ah1 + Ah1 * Ah0) ⊗ₖ (1 : Square (Fin (d.b i : ℕ)))) := by
      simpa [hptR] using (wNorm_const_kronecker_one ω (Ah0 * Ah1 + Ah1 * Ah0)
        (fun _ => 1) (fun _ => by norm_num)).symm
    have hR : wNorm1 (sigmaB_i src i) (Bh0 * Bh1 + Bh1 * Bh0) =
        wNorm ω (fun c => (s01 c : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ (Bh0 * Bh1 + Bh1 * Bh0))) := by
      simpa [hptL] using (wNorm_const_one_kronecker ω (Bh0 * Bh1 + Bh1 * Bh0) s01 hs01).symm
    rw [hL]
    have hpush_pair : ∀ (X : Square (Fin (d.a i : ℕ))) (Y : Square (Fin (d.a i : ℕ)))
        (U : Square (Fin (d.b i : ℕ))) (V : Square (Fin (d.b i : ℕ)))
        (sx sy : Fin 4 → ℝ),
        (1 - Xᴴ * X).PosSemidef → (1 - Vᴴ * V).PosSemidef →
        (∀ c, sy c * sy c = 1) →
        wNorm ω (fun c => (X * Y) ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
            ((sx c * sy c : ℝ) : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ (V * U))) ≤
          wNorm ω (fun c => Y ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
            (sy c : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ V)) +
          wNorm ω (fun c => X ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
            (sx c : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ U)) := by
      intro X Y U V sx sy hX hV hsy
      have hdecomp : (fun c => (X * Y) ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
            ((sx c * sy c : ℝ) : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ (V * U))) =
          fun c =>
            (X ⊗ₖ (1 : Square (Fin (d.b i : ℕ)))) *
              (Y ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
                (sy c : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ V)) +
            ((sy c : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ V)) *
              (X ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
                (sx c : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ U)) := by
        funext c
        rw [Matrix.mul_sub, Matrix.mul_sub, Matrix.mul_smul, Matrix.smul_mul, Matrix.mul_smul,
          Matrix.smul_mul, smul_smul,
          ← Matrix.mul_kronecker_mul, ← Matrix.mul_kronecker_mul, ← Matrix.mul_kronecker_mul,
          ← Matrix.mul_kronecker_mul]
        simp only [Matrix.one_mul, Matrix.mul_one, Complex.ofReal_mul]
        have hsc : (sy c : ℂ) * (sx c : ℂ) = (sx c : ℂ) * (sy c : ℂ) := mul_comm _ _
        try rw [hsc]
        abel
      rw [hdecomp]
      have ht := wNorm_add_le hω
        (fun c => (X ⊗ₖ (1 : Square (Fin (d.b i : ℕ)))) *
          (Y ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
            (sy c : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ V)))
        (fun c => ((sy c : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ V)) *
          (X ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
            (sx c : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ U)))
      have hb1 := wNorm_mul_left_le_one hω
        (fun _ => X ⊗ₖ (1 : Square (Fin (d.b i : ℕ))))
        (fun c => Y ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
          (sy c : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ V))
        (fun _ => by
          rw [Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one, ← Matrix.mul_kronecker_mul,
            Matrix.one_mul, ← Matrix.one_kronecker_one, ← sub_kronecker']
          exact hX.kronecker Matrix.PosSemidef.one)
      have hb2 := wNorm_mul_left_le_one hω
        (fun c => (sy c : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ V))
        (fun c => X ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
          (sx c : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ U))
        (fun c => by
          have hsq : (sy c : ℂ) * (sy c : ℂ) = 1 := by exact_mod_cast hsy c
          rw [Matrix.conjTranspose_smul, Complex.star_def, Complex.conj_ofReal,
            Matrix.smul_mul, Matrix.mul_smul, smul_smul, hsq, one_smul,
            Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one, ← Matrix.mul_kronecker_mul,
            Matrix.one_mul, ← Matrix.one_kronecker_one, ← kronecker_sub']
          exact Matrix.PosSemidef.one.kronecker hV)
      linarith
    have hp01 := hpush_pair Ah0 Ah1 Bh0 Bh1 s0 s1
      (by rw [(refHat_herm _ _ _).eq, refHat_sq, sub_self]; exact Matrix.PosSemidef.zero)
      (by rw [(bobHat_herm _ _ _ _).eq, bobHat_sq, sub_self]; exact Matrix.PosSemidef.zero) hs1
    have hp10 := hpush_pair Ah1 Ah0 Bh1 Bh0 s1 s0
      (by rw [(refHat_herm _ _ _).eq, refHat_sq, sub_self]; exact Matrix.PosSemidef.zero)
      (by rw [(bobHat_herm _ _ _ _).eq, bobHat_sq, sub_self]; exact Matrix.PosSemidef.zero) hs0
    have hdecomp : (fun _ : Fin 4 => (Ah0 * Ah1 + Ah1 * Ah0) ⊗ₖ (1 : Square (Fin (d.b i : ℕ)))) =
        fun c =>
          ((Ah0 * Ah1) ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
            ((s0 c * s1 c : ℝ) : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ (Bh1 * Bh0))) +
          ((Ah1 * Ah0) ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
            ((s1 c * s0 c : ℝ) : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ (Bh0 * Bh1))) +
          (s01 c : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ (Bh0 * Bh1 + Bh1 * Bh0)) := by
      funext c
      have hsc : ((s1 c * s0 c : ℝ) : ℂ) = (s01 c : ℂ) := by dsimp only [s01]; push_cast; ring
      rw [hsc, Matrix.add_kronecker, Matrix.kronecker_add, smul_add]
      dsimp only [s01]; abel
    rw [hdecomp]
    have ht1 := wNorm_add_le hω
      (fun c => ((Ah0 * Ah1) ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
        ((s0 c * s1 c : ℝ) : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ (Bh1 * Bh0))) +
        ((Ah1 * Ah0) ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
        ((s1 c * s0 c : ℝ) : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ (Bh0 * Bh1))))
      (fun c => (s01 c : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ (Bh0 * Bh1 + Bh1 * Bh0)))
    have ht2 := wNorm_add_le hω
      (fun c => (Ah0 * Ah1) ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
        ((s0 c * s1 c : ℝ) : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ (Bh1 * Bh0)))
      (fun c => (Ah1 * Ah0) ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
        ((s1 c * s0 c : ℝ) : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ (Bh0 * Bh1)))
    linarith
  exact ⟨hBhat_anti, hAhat_anti⟩

/-- Helper applying CHSH SOS to a concrete pair `(sp, sm, q0, q1)` with `s1` sign multiplier `flip1 ∈ {±1}`. -/
private lemma concrete_chsh_pair (src : Sources d) (observed : Measurements d (idealSize n))
    {ε : ℝ} (hε : 0 ≤ ε)
    (href : maxTV (correlations src observed (inputState src))
      (correlations (idealSources n) (idealMeasurements n) (inputState (idealSources n))) ≤ ε)
    (i : Fin n) (sp sm : Fin 9) (q0 q1 : Fin 4) (hq0 : q0 ≠ 0) (hq1 : q1 ≠ 0)
    (flip1 : ℝ) (hflip1 : flip1 * flip1 = 1)
    (h1 : ((1 / 2 : ℂ) * ((idealRefObs sp)ᵀ * pauli q0).trace).re = (Real.sqrt 2)⁻¹)
    (h2 : flip1 * ((1 / 2 : ℂ) * ((idealRefObs sp)ᵀ * pauli q1).trace).re = (Real.sqrt 2)⁻¹)
    (h3 : ((1 / 2 : ℂ) * ((idealRefObs sm)ᵀ * pauli q0).trace).re = (Real.sqrt 2)⁻¹)
    (h4 : flip1 * ((1 / 2 : ℂ) * ((idealRefObs sm)ᵀ * pauli q1).trace).re = -(Real.sqrt 2)⁻¹) :
    wNorm1 (sigmaB_i src i)
      (bobObs src observed i (pauli3Of4 q0) * bobObs src observed i (pauli3Of4 q1) +
        bobObs src observed i (pauli3Of4 q1) * bobObs src observed i (pauli3Of4 q0)) ≤
      60 * Real.sqrt ε := by
  let ω := sitePostState src observed i
  let Ap := refObs observed i sp
  let Am := refObs observed i sm
  let B0 := bobObs src observed i (pauli3Of4 q0)
  let B1 := bobObs src observed i (pauli3Of4 q1)
  let s0 : Fin 4 → ℝ := fun c => pauliSign c q0
  let s1 : Fin 4 → ℝ := fun c => flip1 * pauliSign c q1
  have hs0 : ∀ c, s0 c * s0 c = 1 := fun c => pauliSign_mul_self c q0
  have hs1 : ∀ c, s1 c * s1 c = 1 := fun c => by
    dsimp only [s1]
    calc (flip1 * pauliSign c q1) * (flip1 * pauliSign c q1)
        = (flip1 * flip1) * (pauliSign c q1 * pauliSign c q1) := by ring
      _ = 1 := by rw [hflip1, pauliSign_mul_self, mul_one]
  have hf_abs : |flip1| = 1 := by
    have hsq : |flip1| ^ 2 = 1 := by rw [sq_abs, sq, hflip1]
    nlinarith [abs_nonneg flip1]
  have hc1 := site_single_corr_abs_sub_le src observed href i sp q0 hq0
  have hc2 := site_single_corr_abs_sub_le src observed href i sp q1 hq1
  have hc3 := site_single_corr_abs_sub_le src observed href i sm q0 hq0
  have hc4 := site_single_corr_abs_sub_le src observed href i sm q1 hq1
  have hchsh_val :
      (∑ c : Fin 4,
        ((Ap ⊗ₖ ((s0 c : ℂ) • B0 + (s1 c : ℂ) • B1) +
          Am ⊗ₖ ((s0 c : ℂ) • B0 - (s1 c : ℂ) • B1)) * ω c).trace.re) =
      (∑ c : Fin 4, pauliSign c q0 * ((Ap ⊗ₖ B0) * ω c).trace.re) +
      flip1 * (∑ c : Fin 4, pauliSign c q1 * ((Ap ⊗ₖ B1) * ω c).trace.re) +
      (∑ c : Fin 4, pauliSign c q0 * ((Am ⊗ₖ B0) * ω c).trace.re) -
      flip1 * (∑ c : Fin 4, pauliSign c q1 * ((Am ⊗ₖ B1) * ω c).trace.re) := by
    simp only [Matrix.kronecker_add, kronecker_sub', kronecker_smul_right',
      Matrix.add_mul, Matrix.sub_mul, Matrix.smul_mul, Matrix.trace_add, Matrix.trace_sub,
      Matrix.trace_smul, smul_eq_mul, Complex.add_re, Complex.sub_re, Complex.mul_re,
      Complex.ofReal_re, Complex.ofReal_im, zero_mul, sub_zero,
      Finset.sum_add_distrib, Finset.sum_sub_distrib, Finset.mul_sum]
    dsimp only [s0, s1]
    simp only [mul_assoc]
    ring
  have hd1 : (Real.sqrt 2)⁻¹ - 2 * ε ≤ ∑ c : Fin 4, pauliSign c q0 * ((Ap ⊗ₖ B0) * ω c).trace.re := by
    rw [h1] at hc1; linarith [(abs_le.mp hc1).1]
  have hd3 : (Real.sqrt 2)⁻¹ - 2 * ε ≤ ∑ c : Fin 4, pauliSign c q0 * ((Am ⊗ₖ B0) * ω c).trace.re := by
    rw [h3] at hc3; linarith [(abs_le.mp hc3).1]
  have hd2 : (Real.sqrt 2)⁻¹ - 2 * ε ≤
      flip1 * ∑ c : Fin 4, pauliSign c q1 * ((Ap ⊗ₖ B1) * ω c).trace.re := by
    have hmul : |flip1 * ((∑ c : Fin 4, pauliSign c q1 * ((Ap ⊗ₖ B1) * ω c).trace.re) -
        ((1 / 2 : ℂ) * ((idealRefObs sp)ᵀ * pauli q1).trace).re)| ≤ 2 * ε := by
      rw [abs_mul, hf_abs, one_mul]; exact hc2
    have hdiff : flip1 * ((∑ c : Fin 4, pauliSign c q1 * ((Ap ⊗ₖ B1) * ω c).trace.re) -
        ((1 / 2 : ℂ) * ((idealRefObs sp)ᵀ * pauli q1).trace).re) =
        flip1 * (∑ c : Fin 4, pauliSign c q1 * ((Ap ⊗ₖ B1) * ω c).trace.re) - (Real.sqrt 2)⁻¹ := by
      rw [mul_sub, h2]
    rw [hdiff] at hmul; linarith [(abs_le.mp hmul).1]
  have hd4 : (Real.sqrt 2)⁻¹ - 2 * ε ≤
      -(flip1 * ∑ c : Fin 4, pauliSign c q1 * ((Am ⊗ₖ B1) * ω c).trace.re) := by
    have hmul : |flip1 * ((∑ c : Fin 4, pauliSign c q1 * ((Am ⊗ₖ B1) * ω c).trace.re) -
        ((1 / 2 : ℂ) * ((idealRefObs sm)ᵀ * pauli q1).trace).re)| ≤ 2 * ε := by
      rw [abs_mul, hf_abs, one_mul]; exact hc4
    have hdiff : flip1 * ((∑ c : Fin 4, pauliSign c q1 * ((Am ⊗ₖ B1) * ω c).trace.re) -
        ((1 / 2 : ℂ) * ((idealRefObs sm)ᵀ * pauli q1).trace).re) =
        flip1 * (∑ c : Fin 4, pauliSign c q1 * ((Am ⊗ₖ B1) * ω c).trace.re) + (Real.sqrt 2)⁻¹ := by
      rw [mul_sub, h4]; ring
    rw [hdiff] at hmul; linarith [(abs_le.mp hmul).2]
  have h4inv : 4 * (Real.sqrt 2)⁻¹ = 2 * Real.sqrt 2 := by
    have hpos : (0 : ℝ) < Real.sqrt 2 := Real.sqrt_pos.mpr (by norm_num)
    have hsq : Real.sqrt 2 * Real.sqrt 2 = 2 := Real.mul_self_sqrt (by norm_num)
    field_simp [ne_of_gt hpos]; linarith
  have hchsh : 2 * Real.sqrt 2 -
      (∑ c : Fin 4,
        ((Ap ⊗ₖ ((s0 c : ℂ) • B0 + (s1 c : ℂ) • B1) +
          Am ⊗ₖ ((s0 c : ℂ) • B0 - (s1 c : ℂ) • B1)) * ω c).trace.re) ≤ 8 * ε := by
    rw [hchsh_val]; linarith
  have hsos := chsh_sos_anticomm ω (fun c => sitePostState_posSemidef src observed i c)
    (sum_sitePostState_trace src observed i) Ap Am B0 B1
    (refObs_herm _ _ _) (refObs_herm _ _ _) (bobObs_herm _ _ _ _) (bobObs_herm _ _ _ _)
    (refObs_sq_le_one _ _ _) (refObs_sq_le_one _ _ _) (bobObs_sq_le_one _ _ _ _) (bobObs_sq_le_one _ _ _ _)
    s0 s1 hs0 hs1 (by linarith : 0 ≤ 8 * ε) hchsh
  rw [sum_sitePostState_partialTraceLeft] at hsos
  have hsqrt8 : Real.sqrt (8 * ε) ≤ 3 * Real.sqrt ε := by
    rw [Real.sqrt_mul (by norm_num : (0 : ℝ) ≤ 8)]
    have h8 : Real.sqrt 8 ≤ 3 := Real.sqrt_le_iff.mpr ⟨by norm_num, by norm_num⟩
    nlinarith [Real.sqrt_nonneg ε]
  linarith

/-- All six single-site anticommutators `(XZ, XY, ZY)` on both `B_i` and `A_i` are `O(√ε)`. -/
lemma site_anticomm_bounds (src : Sources d) (observed : Measurements d (idealSize n))
    {ε : ℝ} (hε : 0 ≤ ε)
    (href : maxTV (correlations src observed (inputState src))
      (correlations (idealSources n) (idealMeasurements n) (inputState (idealSources n))) ≤ ε)
    (i : Fin n) :
    (wNorm1 (sigmaB_i src i) (bobHat src observed i 1 * bobHat src observed i 0 +
        bobHat src observed i 0 * bobHat src observed i 1) ≤ 72 * Real.sqrt ε ∧
      wNorm1 (rhoA_i src i) (refHat observed i 1 * refHat observed i 0 +
        refHat observed i 0 * refHat observed i 1) ≤ 96 * Real.sqrt ε) ∧
    (wNorm1 (sigmaB_i src i) (bobHat src observed i 1 * bobHat src observed i 2 +
        bobHat src observed i 2 * bobHat src observed i 1) ≤ 72 * Real.sqrt ε ∧
      wNorm1 (rhoA_i src i) (refHat observed i 1 * refHat observed i 2 +
        refHat observed i 2 * refHat observed i 1) ≤ 96 * Real.sqrt ε) ∧
    (wNorm1 (sigmaB_i src i) (bobHat src observed i 0 * bobHat src observed i 2 +
        bobHat src observed i 2 * bobHat src observed i 0) ≤ 72 * Real.sqrt ε ∧
      wNorm1 (rhoA_i src i) (refHat observed i 0 * refHat observed i 2 +
        refHat observed i 2 * refHat observed i 0) ≤ 96 * Real.sqrt ε) := by
  refine ⟨?_, ?_, ?_⟩
  · have hraw := concrete_chsh_pair src observed hε href i 3 4 1 2 (by decide) (by decide) 1 (by norm_num)
      (by simpa using ideal_single_site_corr_val 3 1 (by decide))
      (by simpa using ideal_single_site_corr_val 3 2 (by decide))
      (by simpa using ideal_single_site_corr_val 4 1 (by decide))
      (by simpa using ideal_single_site_corr_val 4 2 (by decide))
    simpa [pauli3Of4, refSettingOf4] using
      lift_and_push_anticomm src observed hε href i 1 2 (by decide) (by decide) hraw
  · have hraw := concrete_chsh_pair src observed hε href i 5 6 1 3 (by decide) (by decide) (-1) (by norm_num)
      (by simpa using ideal_single_site_corr_val 5 1 (by decide))
      (by have h := ideal_single_site_corr_val 5 3 (by decide); change _ = -(Real.sqrt 2)⁻¹ at h; linarith)
      (by simpa using ideal_single_site_corr_val 6 1 (by decide))
      (by have h := ideal_single_site_corr_val 6 3 (by decide); change _ = (Real.sqrt 2)⁻¹ at h; linarith)
    simpa [pauli3Of4, refSettingOf4] using
      lift_and_push_anticomm src observed hε href i 1 3 (by decide) (by decide) hraw
  · have hraw := concrete_chsh_pair src observed hε href i 7 8 2 3 (by decide) (by decide) (-1) (by norm_num)
      (by simpa using ideal_single_site_corr_val 7 2 (by decide))
      (by have h := ideal_single_site_corr_val 7 3 (by decide); change _ = -(Real.sqrt 2)⁻¹ at h; linarith)
      (by simpa using ideal_single_site_corr_val 8 2 (by decide))
      (by have h := ideal_single_site_corr_val 8 3 (by decide); change _ = (Real.sqrt 2)⁻¹ at h; linarith)
    simpa [pauli3Of4, refSettingOf4] using
      lift_and_push_anticomm src observed hε href i 2 3 (by decide) (by decide) hraw

/-- SWAP channel `X` and `Z` approximation bounds on `A_i` and `B_i`. -/
lemma swap_X_bounds (src : Sources d) (observed : Measurements d (idealSize n))
    {ε : ℝ} (hε : 0 ≤ ε)
    (href : maxTV (correlations src observed (inputState src))
      (correlations (idealSources n) (idealMeasurements n) (inputState (idealSources n))) ≤ ε)
    (i : Fin n) :
    wNorm1 (rhoA_i src i) (channelDual (refChannel observed i) (pauli 1) - refHat observed i 1) ≤
      48 * Real.sqrt ε ∧
    wNorm1 (sigmaB_i src i) (channelDual (bobChannel src observed i) (pauli 1) - bobHat src observed i 1) ≤
      36 * Real.sqrt ε := by
  have ⟨⟨hB_XZ, hA_XZ⟩, _, _⟩ := site_anticomm_bounds src observed hε href i
  constructor
  · have hsq : wNorm1 (rhoA_i src i) (channelDual (refChannel observed i) (pauli 1) - refHat observed i 1) =
        (1 / 2 : ℝ) * wNorm1 (rhoA_i src i) (refHat observed i 1 * refHat observed i 0 +
          refHat observed i 0 * refHat observed i 1) := by
      have hsq1 : wNorm1 (rhoA_i src i) (channelDual (refChannel observed i) (pauli 1) - refHat observed i 1) ^ 2 =
          ((1 / 2 : ℝ) * wNorm1 (rhoA_i src i) (refHat observed i 1 * refHat observed i 0 +
            refHat observed i 0 * refHat observed i 1)) ^ 2 := by
        rw [wNorm1_sq (rhoA_i_posSemidef src i), mul_pow, wNorm1_sq (rhoA_i_posSemidef src i)]
        have hD_h : (channelDual (refChannel observed i) (pauli 1) - refHat observed i 1).IsHermitian :=
          (channelDual_herm _ (pauli_herm 1)).sub (refHat_herm _ _ _)
        have hAC_h : (refHat observed i 1 * refHat observed i 0 +
            refHat observed i 0 * refHat observed i 1).IsHermitian := by
          rw [Matrix.IsHermitian, Matrix.conjTranspose_add, Matrix.conjTranspose_mul,
            Matrix.conjTranspose_mul, (refHat_herm _ _ 1).eq, (refHat_herm _ _ 0).eq, add_comm]
        rw [hD_h.eq, hAC_h.eq]
        unfold refChannel
        rw [channelDual_swap_X_sub_sq, Matrix.smul_mul, Matrix.trace_smul, smul_eq_mul]
        have h14 : (1 / 4 : ℂ) = ((1 / 4 : ℝ) : ℂ) := by norm_num
        rw [h14, Complex.mul_re, Complex.ofReal_re, Complex.ofReal_im, zero_mul, sub_zero]
        ring
      nlinarith [wNorm1_nonneg (rhoA_i src i) (channelDual (refChannel observed i) (pauli 1) - refHat observed i 1),
        wNorm1_nonneg (rhoA_i src i) (refHat observed i 1 * refHat observed i 0 + refHat observed i 0 * refHat observed i 1)]
    rw [hsq]; linarith
  · have hsq : wNorm1 (sigmaB_i src i) (channelDual (bobChannel src observed i) (pauli 1) - bobHat src observed i 1) =
        (1 / 2 : ℝ) * wNorm1 (sigmaB_i src i) (bobHat src observed i 1 * bobHat src observed i 0 +
          bobHat src observed i 0 * bobHat src observed i 1) := by
      have hsq1 : wNorm1 (sigmaB_i src i) (channelDual (bobChannel src observed i) (pauli 1) - bobHat src observed i 1) ^ 2 =
          ((1 / 2 : ℝ) * wNorm1 (sigmaB_i src i) (bobHat src observed i 1 * bobHat src observed i 0 +
            bobHat src observed i 0 * bobHat src observed i 1)) ^ 2 := by
        rw [wNorm1_sq (sigmaB_i_posSemidef src i), mul_pow, wNorm1_sq (sigmaB_i_posSemidef src i)]
        have hD_h : (channelDual (bobChannel src observed i) (pauli 1) - bobHat src observed i 1).IsHermitian :=
          (channelDual_herm _ (pauli_herm 1)).sub (bobHat_herm _ _ _ _)
        have hAC_h : (bobHat src observed i 1 * bobHat src observed i 0 +
            bobHat src observed i 0 * bobHat src observed i 1).IsHermitian := by
          rw [Matrix.IsHermitian, Matrix.conjTranspose_add, Matrix.conjTranspose_mul,
            Matrix.conjTranspose_mul, (bobHat_herm _ _ _ 1).eq, (bobHat_herm _ _ _ 0).eq, add_comm]
        rw [hD_h.eq, hAC_h.eq]
        unfold bobChannel
        rw [channelDual_swap_X_sub_sq, Matrix.smul_mul, Matrix.trace_smul, smul_eq_mul]
        have h14 : (1 / 4 : ℂ) = ((1 / 4 : ℝ) : ℂ) := by norm_num
        rw [h14, Complex.mul_re, Complex.ofReal_re, Complex.ofReal_im, zero_mul, sub_zero]
        ring
      nlinarith [wNorm1_nonneg (sigmaB_i src i) (channelDual (bobChannel src observed i) (pauli 1) - bobHat src observed i 1),
        wNorm1_nonneg (sigmaB_i src i) (bobHat src observed i 1 * bobHat src observed i 0 + bobHat src observed i 0 * bobHat src observed i 1)]
    rw [hsq]; linarith

/-- Single-site marginal bound `|Tr(A_{i, q} ρ_{A_i})| ≤ 2 ε` for `q ∈ {1, 2, 3}`. -/
lemma site_ref_marginal_bound (src : Sources d) (observed : Measurements d (idealSize n))
    {ε : ℝ}
    (href : maxTV (correlations src observed (inputState src))
      (correlations (idealSources n) (idealMeasurements n) (inputState (idealSources n))) ≤ ε)
    (i : Fin n) (q : Fin 4) (hq : q ≠ 0) :
    |((refObs observed i (refSettingOf4 q)) * rhoA_i src i).trace.re| ≤ 2 * ε := by
  let P : Fin n → Fin 4 := fun j => if j = i then q else 0
  let Q : Fin n → Fin 4 := fun _ => 0
  let ρ_id : Square (Qubits n × Qubits n) := inputState (idealSources n)
  have hideal := ideal_pauli_correlation ρ_id P Q
  have hideal_zero : ((pauliString P ⊗ₖ pauliString Q) * ρ_id).trace.re = 0 := by
    have hinp : ρ_id = tensorBipartite (fun _ : Fin n => qubitPair.matrix) := rfl
    rw [hinp]
    unfold pauliString
    rw [tensorBipartite_mul_kronecker]
    have hprod : (∏ j : Fin n, ((pauli (P j) ⊗ₖ pauli (Q j)) * qubitPair.matrix).trace) = 0 := by
      refine Finset.prod_eq_zero (Finset.mem_univ i) ?_
      simp only [P, Q, ite_true, trace_pauli_bell, pauli_transpose, Matrix.smul_mul]
      have hp0 : pauli 0 = 1 := rfl
      rw [hp0, Matrix.mul_one, Matrix.trace_smul, smul_eq_mul]
      have htr0 : (pauli q).trace = 0 := by
        fin_cases q <;> first | contradiction | simp [pauli, Matrix.trace, Matrix.diag, Fin.sum_univ_two]
      rw [htr0, mul_zero, mul_zero]
    rw [hprod]; simp
  let f : (j : Fin n) → Fin 2 → ℝ := fun j a => if P j = 0 then (1 : ℝ) else signBit a
  let s : (Fin n → Fin 4) → ℝ := fun c => ∏ j, pauliSign (c j) (Q j)
  let g : Fin (2 ^ n) → ℝ := fun b => ∏ j, if Q j = 0 then (1 : ℝ) else signBit ((qubitsEquiv n).symm b j)
  have hphys_eq :
      (∑ o : Outcomes n (idealSize n),
        ((∏ j, f j (o.1 j)) * s o.2.1 * g o.2.2) *
          correlations src observed (inputState src)
            (fun j => refSettingOf4 (P j), fun _ => 0, prodSetting (fun j => pauli3Of4 (Q j))) o) =
      ((refObs observed i (refSettingOf4 q)) * rhoA_i src i).trace.re := by
    rw [weighted_correlation_eq_postState src observed (inputState src)
      (fun j => refSettingOf4 (P j)) (prodSetting (fun j => pauli3Of4 (Q j))) f s g]
    have hs1 : ∀ c : Fin n → Fin 4, s c = 1 := fun c =>
      Finset.prod_eq_one fun j _ => by simp [Q, pauliSign]
    have hB1 : povmObs (observed.receiver (prodSetting (fun j => pauli3Of4 (Q j)))) g = 1 := by
      have h1 : povmObs (observed.receiver (prodSetting (fun j => pauli3Of4 (Q j)))) g =
          ∑ b : Fin (idealSize n).receiverOutcomes,
            (observed.receiver (prodSetting (fun j => pauli3Of4 (Q j)))).effect b := by
        unfold povmObs
        refine Finset.sum_congr rfl fun b _ => ?_
        have hgb : g b = 1 := Finset.prod_eq_one fun j _ => by simp [Q]
        rw [hgb, Complex.ofReal_one, one_smul]
      rw [h1]
      exact (observed.receiver _).complete
    simp_rw [hs1, one_mul, hB1]
    rw [← Complex.re_sum, ← Matrix.trace_sum, ← Matrix.mul_sum]
    have hsum_tr :
        ((tensorMatrices (fun j => povmObs (observed.reference j (refSettingOf4 (P j))) (f j)) ⊗ₖ
            (1 : Square (Register d.b))) *
          ∑ c : Fin n → Fin 4, postState src observed (inputState src) c).trace =
        (tensorMatrices (fun j => povmObs (observed.reference j (refSettingOf4 (P j))) (f j)) *
          rhoA src).trace := by
      rw [trace_mul_kronecker_one_right]
      have hpt : partialTraceRight (∑ c : Fin n → Fin 4, postState src observed (inputState src) c) =
          rhoA src := by
        have h1 : partialTraceRight (∑ c : Fin n → Fin 4, postState src observed (inputState src) c) =
            ∑ c : Fin n → Fin 4, partialTraceRight (postState src observed (inputState src) c) := by
          ext a1 a2; simp only [partialTraceRight, Matrix.sum_apply]; exact Finset.sum_comm
        rw [h1, sum_postState_partialTraceRight, partialTraceRight_inputState]
      rw [hpt]
    rw [hsum_tr, rhoA, tensorMatrices_mul, tensorMatrices_trace]
    have hprod_eq :
        (∏ j : Fin n, (povmObs (observed.reference j (refSettingOf4 (P j))) (f j) *
          rhoA_i src j).trace) =
        ((refObs observed i (refSettingOf4 q)) * rhoA_i src i).trace := by
      rw [Finset.prod_eq_single i]
      · simp [f, P, hq, refObs]
      · intro j _ hj
        have h1 : povmObs (observed.reference j (refSettingOf4 (P j))) (f j) = 1 := by
          simp only [f, P, hj, ite_false, ite_true, povmObs, Complex.ofReal_one, one_smul]
          exact (observed.reference j (refSettingOf4 0)).complete
        rw [h1, Matrix.one_mul, rhoA_i_trace]
      · intro h; exact (h (Finset.mem_univ _)).elim
    rw [hprod_eq]
  have hw : ∀ o : Outcomes n (idealSize n),
      |(∏ j, f j (o.1 j)) * s o.2.1 * g o.2.2| ≤ 1 := by
    intro o
    rw [abs_mul, abs_mul, Finset.abs_prod]
    have h1 : ∏ j : Fin n, |f j (o.1 j)| = 1 :=
      Finset.prod_eq_one fun j _ => by
        dsimp only [f]; split_ifs
        · norm_num
        · change |if (o.1 j : Fin 2) = 0 then (1 : ℝ) else -1| = 1; split_ifs <;> norm_num
    have h2 : |s o.2.1| = 1 := by
      have : s o.2.1 = 1 := Finset.prod_eq_one fun j _ => by simp [Q, pauliSign]
      rw [this]; norm_num
    have h3 : |g o.2.2| = 1 := by
      have : g o.2.2 = 1 := Finset.prod_eq_one fun j _ => by simp [Q]
      rw [this]; norm_num
    rw [h1, h2, h3]; norm_num
  have htv := abs_weighted_correlation_sub_le
    (correlations src observed (inputState src))
    (correlations (idealSources n) (idealMeasurements n) (inputState (idealSources n)))
    (fun j => refSettingOf4 (P j), fun _ => 0, prodSetting (fun j => pauli3Of4 (Q j)))
    (fun o => (∏ j, f j (o.1 j)) * s o.2.1 * g o.2.2)
    hw
  rw [hphys_eq] at htv
  change |((refObs observed i (refSettingOf4 q)) * rhoA_i src i).trace.re -
      (∑ o : Outcomes n (idealSize n),
        ((∏ j, if P j = 0 then (1 : ℝ) else signBit (o.1 j)) *
          (∏ j, pauliSign (o.2.1 j) (Q j)) *
          (∏ j, if Q j = 0 then (1 : ℝ) else signBit ((qubitsEquiv n).symm o.2.2 j))) *
          correlations (idealSources n) (idealMeasurements n) ρ_id
            (fun j => refSettingOf4 (P j), fun _ => 0, prodSetting (fun j => pauli3Of4 (Q j))) o)| ≤ _ at htv
  rw [hideal, hideal_zero, sub_zero] at htv
  linarith

end ConcreteSingleSite

end

end PC002924

/-! ============================================================================
    Module: ChiralityAndTelescope.lean
    ============================================================================ -/

namespace PC002924

noncomputable section

/-! ### Section 1: General Product & Bipartite Telescope Lemmas -/

section ProductTelescope

lemma tensorMatrices_sq_le_one {n : ℕ} {α : Fin n → Type}
    [∀ i, Fintype (α i)] [∀ i, DecidableEq (α i)]
    (A : (i : Fin n) → Square (α i))
    (hA_h : ∀ i, (A i).IsHermitian)
    (hA_sq : ∀ i, (1 - A i * A i).PosSemidef) :
    (1 - tensorMatrices A * tensorMatrices A).PosSemidef := by
  rw [tensorMatrices_mul]
  have hstep_pos : ∀ (U V : (j : Fin n) → Square (α j)),
      (∀ j, (U j).PosSemidef) → (∀ j, (V j).PosSemidef) → (∀ j, (U j - V j).PosSemidef) →
      (tensorMatrices U - tensorMatrices V).PosSemidef := by
    intro U V hU hV hUV
    let H : ℕ → Square ((j : Fin n) → α j) := fun m =>
      tensorMatrices (fun j => if j.val < m then U j else V j)
    have hH0 : H 0 = tensorMatrices V := by dsimp only [H]; simp
    have hHn : H n = tensorMatrices U := by
      dsimp only [H]; congr 1; funext j; simp [j.isLt]
    suffices ∀ m, m ≤ n → (H m - H 0).PosSemidef by simpa [hHn, hH0] using this n le_rfl
    intro m hm
    induction m with
    | zero => simp [Matrix.PosSemidef.zero]
    | succ m ihm =>
      have hlt : m < n := hm
      let i0 : Fin n := ⟨m, hlt⟩
      have hsplit : H (m + 1) - H 0 = (H (m + 1) - H m) + (H m - H 0) := by abel
      rw [hsplit]
      refine Matrix.PosSemidef.add ?_ (ihm (Nat.le_of_lt hlt))
      have hdiff : H (m + 1) - H m =
          tensorMatrices (fun j => if j.val < m then U j else if j = i0 then U j - V j else V j) := by
        ext x y
        simp only [H, tensorMatrices, Matrix.sub_apply, Matrix.of_apply]
        rw [← Finset.mul_prod_erase Finset.univ _ (Finset.mem_univ i0),
          ← Finset.mul_prod_erase Finset.univ (fun j => (if j.val < m then U j else V j) (x j) (y j))
            (Finset.mem_univ i0),
          ← Finset.mul_prod_erase Finset.univ
            (fun j => (if j.val < m then U j else if j = i0 then U j - V j else V j) (x j) (y j))
            (Finset.mem_univ i0)]
        have hr1 : ∏ j ∈ Finset.univ.erase i0, (if j.val < m + 1 then U j else V j) (x j) (y j) =
            ∏ j ∈ Finset.univ.erase i0, (if j.val < m then U j else V j) (x j) (y j) := by
          refine Finset.prod_congr rfl fun j hj => ?_
          have hne : j.val ≠ m := fun h => (Finset.mem_erase.mp hj).1 (Fin.ext h)
          have hiff : j.val < m + 1 ↔ j.val < m := by omega
          simp [hiff]
        have hr2 : ∏ j ∈ Finset.univ.erase i0,
              (if j.val < m then U j else if j = i0 then U j - V j else V j) (x j) (y j) =
            ∏ j ∈ Finset.univ.erase i0, (if j.val < m then U j else V j) (x j) (y j) := by
          refine Finset.prod_congr rfl fun j hj => ?_
          have hne : j ≠ i0 := (Finset.mem_erase.mp hj).1; simp [hne]
        rw [hr1, hr2]
        have hlt1 : i0.val < m + 1 := by simp [i0]
        have hlt0 : ¬ i0.val < m := by simp [i0]
        simp only [hlt1, hlt0, ite_true, ite_false, Matrix.sub_apply]; ring
      rw [hdiff]
      refine tensorMatrices_posSemidef fun j => ?_
      split_ifs
      · exact hU j
      · exact hUV j
      · exact hV j
  simpa [tensorMatrices_one] using hstep_pos (fun _ => 1) (fun j => A j * A j)
    (fun _ => Matrix.PosSemidef.one)
    (fun j => by nth_rw 1 [← (hA_h j).eq]; exact Matrix.posSemidef_conjTranspose_mul_self (A j))
    hA_sq

lemma prod_le_one_of_nonneg_le_one {ι : Type*} [DecidableEq ι] (s : Finset ι) (f : ι → ℝ)
    (h0 : ∀ i ∈ s, 0 ≤ f i) (h1 : ∀ i ∈ s, f i ≤ 1) : ∏ i ∈ s, f i ≤ 1 := by
  induction s using Finset.induction_on with
  | empty => simp
  | insert a s ha ih =>
    rw [Finset.prod_insert ha]
    have ha0 : 0 ≤ f a := h0 a (Finset.mem_insert_self a s)
    have ha1 : f a ≤ 1 := h1 a (Finset.mem_insert_self a s)
    have hs0 : 0 ≤ ∏ i ∈ s, f i := Finset.prod_nonneg fun i hi => h0 i (Finset.mem_insert_of_mem hi)
    have hs1 : ∏ i ∈ s, f i ≤ 1 := ih (fun i hi => h0 i (Finset.mem_insert_of_mem hi))
      (fun i hi => h1 i (Finset.mem_insert_of_mem hi))
    nlinarith

lemma complex_prod_re_of_im_zero {ι : Type*} (s : Finset ι) (f : ι → ℂ)
    (him : ∀ i ∈ s, (f i).im = 0) : (∏ i ∈ s, f i).re = ∏ i ∈ s, (f i).re := by
  classical
  induction s using Finset.induction_on with
  | empty => simp
  | insert a s ha ih =>
    rw [Finset.prod_insert ha, Finset.prod_insert ha, Complex.mul_re]
    have ha_im : (f a).im = 0 := him a (Finset.mem_insert_self a s)
    have hs_im : (∏ i ∈ s, f i).im = 0 := by
      have him_s : ∀ i ∈ s, (f i).im = 0 := fun i hi => him i (Finset.mem_insert_of_mem hi)
      clear ih ha_im ha him a
      induction s using Finset.induction_on with
      | empty => simp
      | insert b t hb iht =>
        rw [Finset.prod_insert hb, Complex.mul_im]
        have hb0 : (f b).im = 0 := him_s b (Finset.mem_insert_self b t)
        have ht0 : (∏ i ∈ t, f i).im = 0 :=
          iht (fun i hi => him_s i (Finset.mem_insert_of_mem hi))
        rw [hb0, ht0]; ring
    rw [ha_im, hs_im, zero_mul, sub_zero, ih (fun i hi => him i (Finset.mem_insert_of_mem hi))]

lemma tensorBipartite_mul {n : ℕ} {α β : Fin n → Type}
    [∀ i, Fintype (α i)] [∀ i, Fintype (β i)]
    (X Y : (i : Fin n) → Square (α i × β i)) :
    tensorBipartite X * tensorBipartite Y = tensorBipartite (fun i => X i * Y i) := by
  ext ⟨a, b⟩ ⟨a', b'⟩
  simp only [tensorBipartite, Matrix.mul_apply, Matrix.of_apply, Fintype.sum_prod_type]
  have h1 :
      (∑ x : (i : Fin n) → α i, ∑ y : (i : Fin n) → β i,
        (∏ i, X i (a i, b i) (x i, y i)) * (∏ i, Y i (x i, y i) (a' i, b' i))) =
      ∑ p : (i : Fin n) → α i × β i,
        ∏ i, X i (a i, b i) (p i) * Y i (p i) (a' i, b' i) := by
    rw [← Fintype.sum_prod_type (fun xy : ((i : Fin n) → α i) × ((i : Fin n) → β i) =>
      (∏ i, X i (a i, b i) (xy.1 i, xy.2 i)) * (∏ i, Y i (xy.1 i, xy.2 i) (a' i, b' i)))]
    refine Fintype.sum_equiv (piProdEquiv α β) _ _ fun p => ?_
    rw [← Finset.prod_mul_distrib]; rfl
  rw [h1]
  rw [← Fintype.prod_sum (fun i (pi : α i × β i) => X i (a i, b i) pi * Y i pi (a' i, b' i))]
  refine Finset.prod_congr rfl fun i _ => Fintype.sum_prod_type _

lemma tensorBipartite_conjTranspose {n : ℕ} {α β : Fin n → Type}
    (X : (i : Fin n) → Square (α i × β i)) :
    (tensorBipartite X)ᴴ = tensorBipartite (fun i => (X i)ᴴ) := by
  ext ⟨a, b⟩ ⟨a', b'⟩
  simp [tensorBipartite, Matrix.conjTranspose_apply, star_prod]

lemma tensorBipartite_kronecker {n : ℕ} {α β : Fin n → Type}
    (A : (i : Fin n) → Square (α i)) (B : (i : Fin n) → Square (β i)) :
    tensorBipartite (fun i => A i ⊗ₖ B i) = tensorMatrices A ⊗ₖ tensorMatrices B := by
  ext ⟨a, b⟩ ⟨a', b'⟩
  simp [tensorBipartite, tensorMatrices, Matrix.kroneckerMap_apply, Finset.prod_mul_distrib]

lemma wNorm1_tensorMatrices_product {n : ℕ} {α : Fin n → Type}
    [∀ i, Fintype (α i)] [∀ i, DecidableEq (α i)]
    (σ : (i : Fin n) → Square (α i)) (hσ : ∀ i, (σ i).PosSemidef)
    (F : (i : Fin n) → Square (α i)) :
    wNorm1 (tensorMatrices σ) (tensorMatrices F) = ∏ i : Fin n, wNorm1 (σ i) (F i) := by
  have hsq : wNorm1 (tensorMatrices σ) (tensorMatrices F) ^ 2 =
      (∏ i : Fin n, wNorm1 (σ i) (F i)) ^ 2 := by
    rw [wNorm1_sq (tensorMatrices_posSemidef hσ)]
    rw [show (∏ i : Fin n, wNorm1 (σ i) (F i)) ^ 2 = ∏ i : Fin n, wNorm1 (σ i) (F i) ^ 2 by
      rw [sq, ← Finset.prod_mul_distrib]; simp_rw [← sq]]
    rw [tensorMatrices_conjTranspose, tensorMatrices_mul, tensorMatrices_mul, tensorMatrices_trace]
    rw [complex_prod_re_of_im_zero Finset.univ _ (fun i _ =>
      isHermitian_trace_mul_im (Matrix.posSemidef_conjTranspose_mul_self (F i)).isHermitian (hσ i).isHermitian)]
    refine Finset.prod_congr rfl fun i _ => (wNorm1_sq (hσ i) (F i)).symm
  have h1 : 0 ≤ wNorm1 (tensorMatrices σ) (tensorMatrices F) := wNorm1_nonneg _ _
  have h2 : 0 ≤ ∏ i : Fin n, wNorm1 (σ i) (F i) := Finset.prod_nonneg fun i _ => wNorm1_nonneg _ _
  nlinarith

lemma wNorm1_tensorMatrices_telescope {n : ℕ} {α : Fin n → Type}
    [∀ i, Fintype (α i)] [∀ i, DecidableEq (α i)]
    (σ : (i : Fin n) → Square (α i)) (hσ : ∀ i, (σ i).PosSemidef)
    (F G : (i : Fin n) → Square (α i))
    (hF : ∀ i, wNorm1 (σ i) (F i) ≤ 1) (hG : ∀ i, wNorm1 (σ i) (G i) ≤ 1) :
    wNorm1 (tensorMatrices σ) (tensorMatrices F - tensorMatrices G) ≤
      ∑ i : Fin n, wNorm1 (σ i) (F i - G i) := by
  let H : ℕ → Square ((i : Fin n) → α i) := fun k =>
    tensorMatrices (fun i => if i.val < k then F i else G i)
  have hH0 : H 0 = tensorMatrices G := by
    dsimp only [H]; simp
  have hHn : H n = tensorMatrices F := by
    dsimp only [H]; congr 1; funext i; simp [i.isLt]
  have hstep : ∀ k (hk : k < n),
      wNorm1 (tensorMatrices σ) (H (k + 1) - H k) ≤ wNorm1 (σ ⟨k, hk⟩) (F ⟨k, hk⟩ - G ⟨k, hk⟩) := by
    intro k hk
    let i0 : Fin n := ⟨k, hk⟩
    have hdiff : H (k + 1) - H k =
        tensorMatrices (fun i =>
          if i.val < k then F i else if i = i0 then F i - G i else G i) := by
      ext x y
      simp only [H, tensorMatrices, Matrix.sub_apply, Matrix.of_apply]
      rw [← Finset.mul_prod_erase Finset.univ _ (Finset.mem_univ i0),
        ← Finset.mul_prod_erase Finset.univ (fun i => (if i.val < k then F i else G i) (x i) (y i))
          (Finset.mem_univ i0),
        ← Finset.mul_prod_erase Finset.univ
          (fun i => (if i.val < k then F i else if i = i0 then F i - G i else G i) (x i) (y i))
          (Finset.mem_univ i0)]
      have hrest1 : ∏ i ∈ Finset.univ.erase i0, (if i.val < k + 1 then F i else G i) (x i) (y i) =
          ∏ i ∈ Finset.univ.erase i0, (if i.val < k then F i else G i) (x i) (y i) := by
        refine Finset.prod_congr rfl fun i hi => ?_
        have hne : i.val ≠ k := fun h => (Finset.mem_erase.mp hi).1 (Fin.ext h)
        have hiff : i.val < k + 1 ↔ i.val < k := by omega
        simp [hiff]
      have hrest2 : ∏ i ∈ Finset.univ.erase i0,
            (if i.val < k then F i else if i = i0 then F i - G i else G i) (x i) (y i) =
          ∏ i ∈ Finset.univ.erase i0, (if i.val < k then F i else G i) (x i) (y i) := by
        refine Finset.prod_congr rfl fun i hi => ?_
        have hne : i ≠ i0 := (Finset.mem_erase.mp hi).1
        simp [hne]
      rw [hrest1, hrest2]
      have hlt1 : i0.val < k + 1 := by simp [i0]
      have hlt0 : ¬ i0.val < k := by simp [i0]
      simp only [hlt1, hlt0, ite_true, ite_false, Matrix.sub_apply]
      ring
    rw [hdiff, wNorm1_tensorMatrices_product σ hσ]
    rw [← Finset.mul_prod_erase Finset.univ _ (Finset.mem_univ i0)]
    have hi0_eq : (if i0.val < k then F i0 else if i0 = i0 then F i0 - G i0 else G i0) =
        F i0 - G i0 := by simp [i0]
    rw [hi0_eq]
    have hprod_le : ∏ i ∈ Finset.univ.erase i0,
        wNorm1 (σ i) (if i.val < k then F i else if i = i0 then F i - G i else G i) ≤ 1 := by
      refine prod_le_one_of_nonneg_le_one _ _ (fun i _ => wNorm1_nonneg _ _) fun i hi => ?_
      have hne : i ≠ i0 := (Finset.mem_erase.mp hi).1
      by_cases h1 : i.val < k
      · simp only [h1, ite_true]; exact hF i
      · simp only [h1, hne, ite_false]; exact hG i
    nlinarith [wNorm1_nonneg (σ i0) (F i0 - G i0)]
  -- Telescope induction for k ≤ n
  have hind : ∀ k (hk : k ≤ n),
      wNorm1 (tensorMatrices σ) (H k - H 0) ≤
        ∑ i : Fin n, if i.val < k then wNorm1 (σ i) (F i - G i) else 0 := by
    intro k hk
    induction k with
    | zero =>
      simp only [sub_self, Nat.not_lt_zero, ite_false, Finset.sum_const_zero]
      have h0 : wNorm1 (tensorMatrices σ) 0 = 0 := by
        unfold wNorm1 wNorm wNormSq wInner; simp
      rw [h0]
    | succ m ihm =>
      have hm : m < n := hk
      have hsplit : H (m + 1) - H 0 = (H (m + 1) - H m) + (H m - H 0) := by abel
      rw [hsplit]
      have htri := wNorm1_add_le (tensorMatrices_posSemidef hσ) (H (m + 1) - H m) (H m - H 0)
      have hsum_step :
          (∑ i : Fin n, if i.val < m + 1 then wNorm1 (σ i) (F i - G i) else 0) =
          wNorm1 (σ ⟨m, hm⟩) (F ⟨m, hm⟩ - G ⟨m, hm⟩) +
            ∑ i : Fin n, if i.val < m then wNorm1 (σ i) (F i - G i) else 0 := by
        let i0 : Fin n := ⟨m, hm⟩
        rw [← Finset.add_sum_erase Finset.univ _ (Finset.mem_univ i0),
          ← Finset.add_sum_erase Finset.univ (fun i : Fin n => if i.val < m then wNorm1 (σ i) (F i - G i) else 0)
            (Finset.mem_univ i0)]
        have h1 : (if i0.val < m + 1 then wNorm1 (σ i0) (F i0 - G i0) else 0) =
            wNorm1 (σ i0) (F i0 - G i0) := by simp [i0]
        have h2 : (if i0.val < m then wNorm1 (σ i0) (F i0 - G i0) else 0) = 0 := by simp [i0]
        have hrest : ∑ i ∈ Finset.univ.erase i0, (if i.val < m + 1 then wNorm1 (σ i) (F i - G i) else 0) =
            ∑ i ∈ Finset.univ.erase i0, (if i.val < m then wNorm1 (σ i) (F i - G i) else 0) := by
          refine Finset.sum_congr rfl fun i hi => ?_
          have hne : i.val ≠ m := fun h => (Finset.mem_erase.mp hi).1 (Fin.ext h)
          have hiff : i.val < m + 1 ↔ i.val < m := by omega
          simp [hiff]
        rw [h1, h2, zero_add, hrest]
      rw [hsum_step]
      have hle1 := hstep m hm
      have hle2 := ihm (Nat.le_of_lt hm)
      linarith
  have hfinal := hind n le_rfl
  rw [hHn, hH0] at hfinal
  simpa [Fin.is_lt] using hfinal

lemma wNorm_tensorBipartite_product {n : ℕ} {α β : Fin n → Type}
    [∀ i, Fintype (α i)] [∀ i, DecidableEq (α i)]
    [∀ i, Fintype (β i)] [∀ i, DecidableEq (β i)]
    (ω : (i : Fin n) → Fin 4 → Square (α i × β i))
    (hω : ∀ i c, (ω i c).PosSemidef)
    (F : (i : Fin n) → Fin 4 → Square (α i × β i)) :
    wNorm (fun c : Fin n → Fin 4 => tensorBipartite (fun i => ω i (c i)))
      (fun c => tensorBipartite (fun i => F i (c i))) =
      ∏ i : Fin n, wNorm (ω i) (F i) := by
  have hΩ : ∀ c : Fin n → Fin 4, (tensorBipartite (fun i => ω i (c i))).PosSemidef :=
    fun c => tensorBipartite_posSemidef fun i => hω i (c i)
  have hsq : wNorm (fun c : Fin n → Fin 4 => tensorBipartite (fun i => ω i (c i)))
        (fun c => tensorBipartite (fun i => F i (c i))) ^ 2 =
      (∏ i : Fin n, wNorm (ω i) (F i)) ^ 2 := by
    rw [wNorm_sq hΩ]
    rw [show (∏ i : Fin n, wNorm (ω i) (F i)) ^ 2 = ∏ i : Fin n, wNorm (ω i) (F i) ^ 2 by
      rw [sq, ← Finset.prod_mul_distrib]; simp_rw [← sq]]
    unfold wNormSq wInner
    rw [Complex.re_sum]
    have hterm : ∀ c : Fin n → Fin 4,
        (((tensorBipartite (fun i => F i (c i)))ᴴ * tensorBipartite (fun i => F i (c i))) *
          tensorBipartite (fun i => ω i (c i))).trace.re =
        ∏ i : Fin n, (((F i (c i))ᴴ * F i (c i)) * ω i (c i)).trace.re := by
      intro c
      rw [tensorBipartite_conjTranspose, tensorBipartite_mul, tensorBipartite_mul,
        tensorBipartite_trace]
      exact complex_prod_re_of_im_zero Finset.univ _ fun i _ =>
        isHermitian_trace_mul_im (Matrix.posSemidef_conjTranspose_mul_self (F i (c i))).isHermitian
          (hω i (c i)).isHermitian
    simp_rw [hterm]
    rw [← Fintype.prod_sum (fun i (ci : Fin 4) => (((F i ci)ᴴ * F i ci) * ω i ci).trace.re)]
    refine Finset.prod_congr rfl fun i _ => ?_
    rw [wNorm_sq (hω i)]
    unfold wNormSq wInner
    rw [Complex.re_sum]
  have h1 : 0 ≤ wNorm (fun c : Fin n → Fin 4 => tensorBipartite (fun i => ω i (c i)))
      (fun c => tensorBipartite (fun i => F i (c i))) := wNorm_nonneg _ _
  have h2 : 0 ≤ ∏ i : Fin n, wNorm (ω i) (F i) := Finset.prod_nonneg fun i _ => wNorm_nonneg _ _
  nlinarith

lemma wNorm_tensorBipartite_telescope {n : ℕ} {α β : Fin n → Type}
    [∀ i, Fintype (α i)] [∀ i, DecidableEq (α i)]
    [∀ i, Fintype (β i)] [∀ i, DecidableEq (β i)]
    (ω : (i : Fin n) → Fin 4 → Square (α i × β i))
    (hω : ∀ i c, (ω i c).PosSemidef)
    (F G : (i : Fin n) → Fin 4 → Square (α i × β i))
    (hF : ∀ i, wNorm (ω i) (F i) ≤ 1) (hG : ∀ i, wNorm (ω i) (G i) ≤ 1) :
    wNorm (fun c : Fin n → Fin 4 => tensorBipartite (fun i => ω i (c i)))
      (fun c => tensorBipartite (fun i => F i (c i)) - tensorBipartite (fun i => G i (c i))) ≤
      ∑ i : Fin n, wNorm (ω i) (fun ci => F i ci - G i ci) := by
  let Ω : (Fin n → Fin 4) → Square (((i : Fin n) → α i) × ((i : Fin n) → β i)) :=
    fun c => tensorBipartite (fun i => ω i (c i))
  have hΩ : ∀ c, (Ω c).PosSemidef := fun c => tensorBipartite_posSemidef fun i => hω i (c i)
  let H : ℕ → (Fin n → Fin 4) → Square (((i : Fin n) → α i) × ((i : Fin n) → β i)) := fun k c =>
    tensorBipartite (fun i => if i.val < k then F i (c i) else G i (c i))
  have hH0 : H 0 = fun c => tensorBipartite (fun i => G i (c i)) := by
    funext c; dsimp only [H]; simp
  have hHn : H n = fun c => tensorBipartite (fun i => F i (c i)) := by
    funext c; dsimp only [H]; congr 1; funext i; simp [i.isLt]
  have hstep : ∀ k (hk : k < n),
      wNorm Ω (fun c => H (k + 1) c - H k c) ≤
        wNorm (ω ⟨k, hk⟩) (fun ci => F ⟨k, hk⟩ ci - G ⟨k, hk⟩ ci) := by
    intro k hk
    let i0 : Fin n := ⟨k, hk⟩
    have hdiff : (fun c => H (k + 1) c - H k c) = fun c =>
        tensorBipartite (fun i =>
          if i.val < k then F i (c i) else if i = i0 then F i (c i) - G i (c i) else G i (c i)) := by
      funext c; ext ⟨a, b⟩ ⟨a', b'⟩
      simp only [H, tensorBipartite, Matrix.sub_apply, Matrix.of_apply]
      rw [← Finset.mul_prod_erase Finset.univ _ (Finset.mem_univ i0),
        ← Finset.mul_prod_erase Finset.univ
          (fun i => (if i.val < k then F i (c i) else G i (c i)) (a i, b i) (a' i, b' i))
          (Finset.mem_univ i0),
        ← Finset.mul_prod_erase Finset.univ
          (fun i => (if i.val < k then F i (c i) else if i = i0 then F i (c i) - G i (c i) else G i (c i))
            (a i, b i) (a' i, b' i))
          (Finset.mem_univ i0)]
      have hrest1 : ∏ i ∈ Finset.univ.erase i0,
            (if i.val < k + 1 then F i (c i) else G i (c i)) (a i, b i) (a' i, b' i) =
          ∏ i ∈ Finset.univ.erase i0,
            (if i.val < k then F i (c i) else G i (c i)) (a i, b i) (a' i, b' i) := by
        refine Finset.prod_congr rfl fun i hi => ?_
        have hne : i.val ≠ k := fun h => (Finset.mem_erase.mp hi).1 (Fin.ext h)
        have hiff : i.val < k + 1 ↔ i.val < k := by omega
        simp [hiff]
      have hrest2 : ∏ i ∈ Finset.univ.erase i0,
            (if i.val < k then F i (c i) else if i = i0 then F i (c i) - G i (c i) else G i (c i))
              (a i, b i) (a' i, b' i) =
          ∏ i ∈ Finset.univ.erase i0,
            (if i.val < k then F i (c i) else G i (c i)) (a i, b i) (a' i, b' i) := by
        refine Finset.prod_congr rfl fun i hi => ?_
        have hne : i ≠ i0 := (Finset.mem_erase.mp hi).1
        simp [hne]
      rw [hrest1, hrest2]
      have hlt1 : i0.val < k + 1 := by simp [i0]
      have hlt0 : ¬ i0.val < k := by simp [i0]
      simp only [hlt1, hlt0, ite_true, ite_false, Matrix.sub_apply]
      ring
    rw [hdiff]
    have hprod := wNorm_tensorBipartite_product ω hω
      (fun i ci => if i.val < k then F i ci else if i = i0 then F i ci - G i ci else G i ci)
    rw [hprod, ← Finset.mul_prod_erase Finset.univ _ (Finset.mem_univ i0)]
    have hi0_eq : (fun ci => if i0.val < k then F i0 ci else if i0 = i0 then F i0 ci - G i0 ci else G i0 ci) =
        fun ci => F i0 ci - G i0 ci := by funext ci; simp [i0]
    rw [hi0_eq]
    have hprod_le : ∏ i ∈ Finset.univ.erase i0,
        wNorm (ω i) (fun ci => if i.val < k then F i ci else if i = i0 then F i ci - G i ci else G i ci) ≤ 1 := by
      refine prod_le_one_of_nonneg_le_one _ _ (fun i _ => wNorm_nonneg _ _) fun i hi => ?_
      have hne : i ≠ i0 := (Finset.mem_erase.mp hi).1
      by_cases hlt : i.val < k
      · have : (fun ci => if i.val < k then F i ci else if i = i0 then F i ci - G i ci else G i ci) = F i := by
          funext ci; simp [hlt]
        rw [this]; exact hF i
      · have : (fun ci => if i.val < k then F i ci else if i = i0 then F i ci - G i ci else G i ci) = G i := by
          funext ci; simp [hlt, hne]
        rw [this]; exact hG i
    nlinarith [wNorm_nonneg (ω i0) (fun ci => F i0 ci - G i0 ci)]
  have hind : ∀ k (hk : k ≤ n),
      wNorm Ω (fun c => H k c - H 0 c) ≤
        ∑ i : Fin n, if i.val < k then wNorm (ω i) (fun ci => F i ci - G i ci) else 0 := by
    intro k hk
    induction k with
    | zero =>
      simp only [sub_self, Nat.not_lt_zero, ite_false, Finset.sum_const_zero]
      have h0 : wNorm Ω (fun _ => 0) = 0 := by unfold wNorm wNormSq wInner; simp
      rw [h0]
    | succ m ihm =>
      have hm : m < n := hk
      have hsplit : (fun c => H (m + 1) c - H 0 c) =
          fun c => (H (m + 1) c - H m c) + (H m c - H 0 c) := by funext c; abel
      rw [hsplit]
      have htri := wNorm_add_le hΩ (fun c => H (m + 1) c - H m c) (fun c => H m c - H 0 c)
      have hsum_step :
          (∑ i : Fin n, if i.val < m + 1 then wNorm (ω i) (fun ci => F i ci - G i ci) else 0) =
          wNorm (ω ⟨m, hm⟩) (fun ci => F ⟨m, hm⟩ ci - G ⟨m, hm⟩ ci) +
            ∑ i : Fin n, if i.val < m then wNorm (ω i) (fun ci => F i ci - G i ci) else 0 := by
        let i0 : Fin n := ⟨m, hm⟩
        rw [← Finset.add_sum_erase Finset.univ _ (Finset.mem_univ i0),
          ← Finset.add_sum_erase Finset.univ
            (fun i : Fin n => if i.val < m then wNorm (ω i) (fun ci => F i ci - G i ci) else 0)
            (Finset.mem_univ i0)]
        have h1 : (if i0.val < m + 1 then wNorm (ω i0) (fun ci => F i0 ci - G i0 ci) else 0) =
            wNorm (ω i0) (fun ci => F i0 ci - G i0 ci) := by simp [i0]
        have h2 : (if i0.val < m then wNorm (ω i0) (fun ci => F i0 ci - G i0 ci) else 0) = 0 := by simp [i0]
        have hrest : ∑ i ∈ Finset.univ.erase i0,
              (if i.val < m + 1 then wNorm (ω i) (fun ci => F i ci - G i ci) else 0) =
            ∑ i ∈ Finset.univ.erase i0,
              (if i.val < m then wNorm (ω i) (fun ci => F i ci - G i ci) else 0) := by
          refine Finset.sum_congr rfl fun i hi => ?_
          have hne : i.val ≠ m := fun h => (Finset.mem_erase.mp hi).1 (Fin.ext h)
          have hiff : i.val < m + 1 ↔ i.val < m := by omega
          simp [hiff]
        rw [h1, h2, zero_add, hrest]
      rw [hsum_step]
      have hle1 := hstep m hm
      have hle2 := ihm (Nat.le_of_lt hm)
      linarith
  have hfinal := hind n le_rfl
  rw [hHn, hH0] at hfinal
  simpa [Fin.is_lt] using hfinal

end ProductTelescope

/-! ### Section 2: 2-Site Bell Chirality Locking (`globalSign`) -/

section ChiralityLocking

variable {n : ℕ} {d : Dimensions n}

lemma pauliSign_one_mul_two (c : Fin 4) : pauliSign c 1 * pauliSign c 2 = pauliSign c 3 := by
  fin_cases c <;> simp [pauliSign]

def chiralityComplex (src : Sources d) (observed : Measurements d (idealSize n)) (j : Fin n) : ℂ :=
  (refHat observed j 2 * channelDual (refChannel observed j) (pauli 3) * rhoA_i src j).trace

def globalSign (src : Sources d) (observed : Measurements d (idealSize n)) (hn : 2 ≤ n) : ℝ :=
  if 0 ≤ (chiralityComplex src observed ⟨0, by omega⟩).re then 1 else -1

lemma globalSign_mul_self (src : Sources d) (observed : Measurements d (idealSize n)) (hn : 2 ≤ n) :
    globalSign src observed hn * globalSign src observed hn = 1 := by
  unfold globalSign; split_ifs <;> norm_num

def chiralSign1 (s : ℝ) (q : Fin 4) : ℝ := if q = 3 then s else 1
def chiralSign (s : ℝ) (P : Fin n → Fin 4) : ℝ := ∏ i : Fin n, chiralSign1 s (P i)

lemma chiralSign1_mul_self {s : ℝ} (hs : s * s = 1) (q : Fin 4) :
    chiralSign1 s q * chiralSign1 s q = 1 := by
  unfold chiralSign1; split_ifs
  · exact hs
  · norm_num

lemma chiralSign_mul_self {s : ℝ} (hs : s * s = 1) (P : Fin n → Fin 4) :
    chiralSign s P * chiralSign s P = 1 := by
  unfold chiralSign
  rw [← Finset.prod_mul_distrib]
  exact Finset.prod_eq_one fun i _ => chiralSign1_mul_self hs (P i)

lemma chiralityComplex_norm_le_one (src : Sources d) (observed : Measurements d (idealSize n))
    (j : Fin n) : ‖chiralityComplex src observed j‖ ≤ 1 := by
  have hcs := wInner_cauchy_schwarz (fun _ : Unit => rhoA_i_posSemidef src j)
    (fun _ => refHat observed j 2) (fun _ => channelDual (refChannel observed j) (pauli 3))
  have hwin : wInner (fun _ : Unit => rhoA_i src j)
      (fun _ => refHat observed j 2) (fun _ => channelDual (refChannel observed j) (pauli 3)) =
      chiralityComplex src observed j := by
    unfold wInner chiralityComplex
    simp [(refHat_herm observed j 2).eq]
  rw [hwin] at hcs
  have h1 : wNorm1 (rhoA_i src j) (refHat observed j 2) ≤ 1 :=
    wNorm_le_one_of_sq_le_one (fun _ : Unit => rhoA_i_posSemidef src j)
      (by simp [rhoA_i_trace]) (fun _ => refHat observed j 2)
      (fun _ => by rw [(refHat_herm observed j 2).eq, refHat_sq, sub_self]; exact Matrix.PosSemidef.zero)
  have h2 : wNorm1 (rhoA_i src j) (channelDual (refChannel observed j) (pauli 3)) ≤ 1 :=
    wNorm_le_one_of_sq_le_one (fun _ : Unit => rhoA_i_posSemidef src j)
      (by simp [rhoA_i_trace]) (fun _ => channelDual (refChannel observed j) (pauli 3))
      (fun _ => by
        rw [(channelDual_herm _ (pauli_herm 3)).eq]
        exact channelDual_sq_le_one _ (pauli_herm 3)
          (pauli_one_sub_posSemidef 3) (pauli_one_add_posSemidef 3))
  have hcs' : ‖chiralityComplex src observed j‖ ≤
      wNorm1 (rhoA_i src j) (refHat observed j 2) *
      wNorm1 (rhoA_i src j) (channelDual (refChannel observed j) (pauli 3)) := hcs
  have h1nn := wNorm1_nonneg (rhoA_i src j) (refHat observed j 2)
  have h2nn := wNorm1_nonneg (rhoA_i src j) (channelDual (refChannel observed j) (pauli 3))
  nlinarith

lemma chiralityComplex_im_abs_le (src : Sources d) (observed : Measurements d (idealSize n))
    {ε : ℝ} (hε : 0 ≤ ε)
    (href : maxTV (correlations src observed (inputState src))
      (correlations (idealSources n) (idealMeasurements n) (inputState (idealSources n))) ≤ ε)
    (j : Fin n) :
    |(chiralityComplex src observed j).im| ≤ 96 * Real.sqrt ε := by
  let Xh := refHat observed j 1
  let Zh := refHat observed j 0
  let Yh := refHat observed j 2
  let EY := channelDual (refChannel observed j) (pauli 3)
  let ρ := rhoA_i src j
  have hρ : ρ.PosSemidef := rhoA_i_posSemidef src j
  have hρ_tr : ∑ _ : Unit, ρ.trace.re = 1 := by simp [ρ, rhoA_i_trace]
  have ⟨_, ⟨_, hXY⟩, ⟨_, hZY⟩⟩ := site_anticomm_bounds src observed hε href j
  -- Compute 2 * I * z.im = z - star z = Tr([Yh, EY] * ρ)
  have hstar : star (chiralityComplex src observed j) = (EY * Yh * ρ).trace := by
    have h := wInner_conj_symm (fun _ : Unit => hρ) (fun _ => Yh) (fun _ => EY)
    unfold wInner at h
    have hYh : Yhᴴ = Yh := (refHat_herm observed j 2).eq
    have hEY : EYᴴ = EY := (channelDual_herm (refChannel observed j) (pauli_herm 3)).eq
    simp only [Finset.univ_unique, Finset.sum_singleton, hYh, hEY] at h
    exact h
  have h2im : (2 : ℂ) * Complex.I * ((chiralityComplex src observed j).im : ℂ) =
      ((Yh * EY - EY * Yh) * ρ).trace := by
    have hsub : chiralityComplex src observed j - star (chiralityComplex src observed j) =
        (2 : ℂ) * Complex.I * ((chiralityComplex src observed j).im : ℂ) := by
      apply Complex.ext <;> simp [Complex.star_def] <;> ring
    rw [← hsub, hstar, Matrix.sub_mul, Matrix.trace_sub]
    rfl
  -- Expand [Yh, EY] = (I/2) * ([Yh, Xh*Zh] - [Yh, Zh*Xh])
  have hcomm_eq : Yh * EY - EY * Yh =
      (Complex.I / 2) • (((Yh * Xh + Xh * Yh) * Zh - Xh * (Yh * Zh + Zh * Yh)) -
        ((Yh * Zh + Zh * Yh) * Xh - Zh * (Yh * Xh + Xh * Yh))) := by
    have hEY : EY = (Complex.I / 2) • (Xh * Zh - Zh * Xh) := channelDual_swap_Y _ _ _ _ _ _
    rw [hEY, Matrix.mul_smul, Matrix.smul_mul, ← smul_sub]
    congr 1
    simp only [Matrix.mul_sub, Matrix.sub_mul, Matrix.mul_add, Matrix.add_mul, Matrix.mul_assoc]
    abel
  -- Bound norm of each of the 4 trace terms by 96 √ε via Cauchy-Schwarz
  have hbound_tr : ∀ (A B : Square (Fin (d.a j : ℕ))), A.IsHermitian →
      ‖(A * B * ρ).trace‖ ≤ wNorm1 ρ A * wNorm1 ρ B := by
    intro A B hA
    have hcs := wInner_cauchy_schwarz (fun _ : Unit => hρ) (fun _ => A) (fun _ => B)
    unfold wInner at hcs
    simpa [hA.eq, wNorm1] using hcs
  have hXh1 : wNorm1 ρ Xh ≤ 1 :=
    wNorm_le_one_of_sq_le_one (fun _ : Unit => hρ) hρ_tr (fun _ => Xh)
      (fun _ => by rw [(refHat_herm _ _ 1).eq, refHat_sq, sub_self]; exact Matrix.PosSemidef.zero)
  have hZh1 : wNorm1 ρ Zh ≤ 1 :=
    wNorm_le_one_of_sq_le_one (fun _ : Unit => hρ) hρ_tr (fun _ => Zh)
      (fun _ => by rw [(refHat_herm _ _ 0).eq, refHat_sq, sub_self]; exact Matrix.PosSemidef.zero)
  have hXY_h : (Yh * Xh + Xh * Yh).IsHermitian := by
    rw [Matrix.IsHermitian, Matrix.conjTranspose_add, Matrix.conjTranspose_mul,
      Matrix.conjTranspose_mul, (refHat_herm _ _ 1).eq, (refHat_herm _ _ 2).eq, add_comm]
  have hZY_h : (Yh * Zh + Zh * Yh).IsHermitian := by
    rw [Matrix.IsHermitian, Matrix.conjTranspose_add, Matrix.conjTranspose_mul,
      Matrix.conjTranspose_mul, (refHat_herm _ _ 0).eq, (refHat_herm _ _ 2).eq, add_comm]
  have hXY' : wNorm1 ρ (Yh * Xh + Xh * Yh) ≤ 96 * Real.sqrt ε := by
    rw [add_comm]; exact hXY
  have hZY' : wNorm1 ρ (Yh * Zh + Zh * Yh) ≤ 96 * Real.sqrt ε := by
    rw [add_comm]; exact hZY
  have ht1 : ‖((Yh * Xh + Xh * Yh) * Zh * ρ).trace‖ ≤ 96 * Real.sqrt ε := by
    have := hbound_tr (Yh * Xh + Xh * Yh) Zh hXY_h
    nlinarith [wNorm1_nonneg ρ (Yh * Xh + Xh * Yh), wNorm1_nonneg ρ Zh]
  have ht2 : ‖(Xh * (Yh * Zh + Zh * Yh) * ρ).trace‖ ≤ 96 * Real.sqrt ε := by
    have := hbound_tr Xh (Yh * Zh + Zh * Yh) (refHat_herm _ _ 1)
    nlinarith [wNorm1_nonneg ρ Xh, wNorm1_nonneg ρ (Yh * Zh + Zh * Yh)]
  have ht3 : ‖((Yh * Zh + Zh * Yh) * Xh * ρ).trace‖ ≤ 96 * Real.sqrt ε := by
    have := hbound_tr (Yh * Zh + Zh * Yh) Xh hZY_h
    nlinarith [wNorm1_nonneg ρ (Yh * Zh + Zh * Yh), wNorm1_nonneg ρ Xh]
  have ht4 : ‖(Zh * (Yh * Xh + Xh * Yh) * ρ).trace‖ ≤ 96 * Real.sqrt ε := by
    have := hbound_tr Zh (Yh * Xh + Xh * Yh) (refHat_herm _ _ 0)
    nlinarith [wNorm1_nonneg ρ Zh, wNorm1_nonneg ρ (Yh * Xh + Xh * Yh)]
  have hnorm_lhs : ‖(2 : ℂ) * Complex.I * ((chiralityComplex src observed j).im : ℂ)‖ =
      2 * |(chiralityComplex src observed j).im| := by
    rw [norm_mul, norm_mul, Complex.norm_ofNat, Complex.norm_I, mul_one, Complex.norm_real,
      Real.norm_eq_abs]
  have hnorm_rhs : ‖((Yh * EY - EY * Yh) * ρ).trace‖ ≤ 192 * Real.sqrt ε := by
    rw [hcomm_eq, Matrix.smul_mul, Matrix.trace_smul, smul_eq_mul, norm_mul]
    have hI2 : ‖Complex.I / 2‖ = 1 / 2 := by
      rw [norm_div, Complex.norm_I, Complex.norm_ofNat]
    rw [hI2]
    simp only [Matrix.sub_mul, Matrix.trace_sub]
    have htri1 := norm_sub_le
      ((((Yh * Xh + Xh * Yh) * Zh * ρ).trace - (Xh * (Yh * Zh + Zh * Yh) * ρ).trace))
      ((((Yh * Zh + Zh * Yh) * Xh * ρ).trace - (Zh * (Yh * Xh + Xh * Yh) * ρ).trace))
    have htri2 := norm_sub_le ((Yh * Xh + Xh * Yh) * Zh * ρ).trace (Xh * (Yh * Zh + Zh * Yh) * ρ).trace
    have htri3 := norm_sub_le ((Yh * Zh + Zh * Yh) * Xh * ρ).trace (Zh * (Yh * Xh + Xh * Yh) * ρ).trace
    linarith
  rw [h2im] at hnorm_lhs
  linarith

/-- Bell-pair chirality locking for any `k ≠ 0`: `1 - z_0.re * z_k.re ≤ 212 √ε`. -/
lemma bell_pair_chirality_product (src : Sources d) (observed : Measurements d (idealSize n))
    {ε : ℝ} (hε : 0 ≤ ε)
    (href : maxTV (correlations src observed (inputState src))
      (correlations (idealSources n) (idealMeasurements n) (inputState (idealSources n))) ≤ ε)
    (k : Fin n) (hk : k.val ≠ 0) :
    let z0 : Fin n := ⟨0, Nat.pos_of_ne_zero (fun h => by subst h; exact Fin.elim0 k)⟩
    1 - (chiralityComplex src observed z0).re * (chiralityComplex src observed k).re ≤
      212 * Real.sqrt ε := by
  intro z0
  have hzk : z0 ≠ k := fun h => hk (congrArg Fin.val h).symm
  let Ω : (Fin n → Fin 4) → Square (Register d.a × Register d.b) :=
    fun c => postState src observed (inputState src) c
  have hΩ : ∀ c, (Ω c).PosSemidef := fun c => postState_posSemidef src observed (inputState_posSemidef src) c
  have hΩ_tr : ∑ c : Fin n → Fin 4, (Ω c).trace.re = 1 := by
    rw [← Complex.re_sum, sum_postState_trace src observed (inputState_trace src)]; simp
  have hptR : ∑ c : Fin n → Fin 4, partialTraceRight (Ω c) = rhoA src := by
    rw [sum_postState_partialTraceRight, partialTraceRight_inputState]
  have hptL : ∑ c : Fin n → Fin 4, partialTraceLeft (Ω c) = sigmaB src :=
    sum_postState_partialTraceLeft src observed (inputState_trace src)
  let pBell := observed.receiver (bellSetting k)
  let χX : Fin (2 ^ n) → ℝ := fun b => signBit ((qubitsEquiv n).symm b k)
  let χZ : Fin (2 ^ n) → ℝ := fun b => signBit ((qubitsEquiv n).symm b z0)
  let χY : Fin (2 ^ n) → ℝ := fun b => -(χX b * χZ b)
  let MX : Square (Register d.b) := povmObs pBell χX
  let MZ : Square (Register d.b) := povmObs pBell χZ
  let MY : Square (Register d.b) := povmObs pBell χY
  -- Helper: Bell-pair direct correlation bound for q ∈ {1, 2, 3}
  have hbell_corr : ∀ (q : Fin 4) (hq : q ≠ 0),
      let wB : Fin (2 ^ n) → ℝ := if q = 1 then χX else if q = 2 then χZ else χY
      let Mq := povmObs pBell wB
      let Aq := tensorMatrices (fun j => refObs4 observed j (if j = z0 ∨ j = k then q else 0))
      let Aqh := tensorMatrices (fun j => refHat4 observed j (if j = z0 ∨ j = k then q else 0))
      let sq : (Fin n → Fin 4) → ℝ := fun c => pauliSign (c z0) q * pauliSign (c k) q
      wNorm Ω (fun c => Aqh ⊗ₖ (1 : Square (Register d.b)) -
          (sq c : ℂ) • ((1 : Square (Register d.a)) ⊗ₖ Mq)) ≤ 6 * Real.sqrt ε ∧
      ((1 - Mq * Mq) * sigmaB src).trace.re ≤ 4 * ε := by
    intro q hq wB Mq Aq Aqh sq
    have hsq_1 : ∀ c, sq c * sq c = 1 := fun c => by
      dsimp only [sq]
      calc (pauliSign (c z0) q * pauliSign (c k) q) * (pauliSign (c z0) q * pauliSign (c k) q)
          = (pauliSign (c z0) q * pauliSign (c z0) q) * (pauliSign (c k) q * pauliSign (c k) q) := by ring
        _ = 1 := by rw [pauliSign_mul_self, pauliSign_mul_self, mul_one]
    have hwB_abs : ∀ b : Fin (2 ^ n), |wB b| ≤ 1 := by
      intro b
      have hX1 : |χX b| = 1 := by
        dsimp only [χX]; generalize h : (qubitsEquiv n).symm b k = bit; fin_cases bit <;> simp [signBit]
      have hZ1 : |χZ b| = 1 := by
        dsimp only [χZ]; generalize h : (qubitsEquiv n).symm b z0 = bit; fin_cases bit <;> simp [signBit]
      dsimp only [wB]; split_ifs
      · linarith
      · linarith
      · dsimp only [χY]; rw [abs_neg, abs_mul, hX1, hZ1]; norm_num
    have hideal := ideal_bell_pair_exp k hk q hq
    -- Match physical correlation to weighted_correlation_eq_postState
    let f : (j : Fin n) → Fin 2 → ℝ := fun j a => if j = z0 ∨ j = k then signBit a else 1
    have hprod_f : ∀ a : Fin n → Fin 2, (∏ j : Fin n, f j (a j)) = signBit (a z0) * signBit (a k) := by
      intro a
      rw [← Finset.mul_prod_erase Finset.univ _ (Finset.mem_univ z0)]
      have hkm : k ∈ Finset.univ.erase z0 := Finset.mem_erase.mpr ⟨hzk.symm, Finset.mem_univ k⟩
      rw [← Finset.mul_prod_erase _ _ hkm]
      have hrest : ∏ j ∈ (Finset.univ.erase z0).erase k, f j (a j) = 1 := by
        refine Finset.prod_eq_one fun j hj => ?_
        have hjk : j ≠ k := (Finset.mem_erase.mp hj).1
        have hj0 : j ≠ z0 := (Finset.mem_erase.mp (Finset.mem_erase.mp hj).2).1
        simp [f, hj0, hjk]
      rw [hrest, mul_one]; simp [f]
    have hA_eq : tensorMatrices (fun j => povmObs (observed.reference j (refSettingOf4 q)) (f j)) = Aq := by
      congr 1; funext j
      by_cases hj : j = z0 ∨ j = k
      · simp [Aq, refObs4, refObs, f, hj, hq]
      · simp only [Aq, refObs4, f, hj, ite_false, ite_true, povmObs, Complex.ofReal_one, one_smul]
        exact (observed.reference j (refSettingOf4 q)).complete
    have hphys_eq :
        (∑ o : Outcomes n (idealSize n),
          ((signBit (o.1 z0) * signBit (o.1 k)) * sq o.2.1 * wB o.2.2) *
            correlations src observed (inputState src)
              (fun _ => refSettingOf4 q, fun _ => 0, bellSetting k) o) =
        ∑ c : Fin n → Fin 4, sq c * ((Aq ⊗ₖ Mq) * Ω c).trace.re := by
      have h1 :
          (∑ o : Outcomes n (idealSize n),
            ((signBit (o.1 z0) * signBit (o.1 k)) * sq o.2.1 * wB o.2.2) *
              correlations src observed (inputState src)
                (fun _ => refSettingOf4 q, fun _ => 0, bellSetting k) o) =
          ∑ o : Outcomes n (idealSize n),
            ((∏ j, f j (o.1 j)) * sq o.2.1 * wB o.2.2) *
              correlations src observed (inputState src)
                (fun _ => refSettingOf4 q, fun _ => 0, bellSetting k) o :=
        Finset.sum_congr rfl fun o _ => by rw [hprod_f o.1]
      rw [h1, weighted_correlation_eq_postState, hA_eq]
    have hw_abs : ∀ o : Outcomes n (idealSize n),
        |(signBit (o.1 z0) * signBit (o.1 k)) * sq o.2.1 * wB o.2.2| ≤ 1 := by
      intro o
      rw [abs_mul, abs_mul, abs_mul]
      have h1 : |signBit (o.1 z0)| = 1 := by
        change |if (o.1 z0 : Fin 2) = 0 then (1 : ℝ) else -1| = 1; split_ifs <;> norm_num
      have h2 : |signBit (o.1 k)| = 1 := by
        change |if (o.1 k : Fin 2) = 0 then (1 : ℝ) else -1| = 1; split_ifs <;> norm_num
      have h3 : |sq o.2.1| = 1 := by
        have h := hsq_1 o.2.1
        have hsq : |sq o.2.1| ^ 2 = 1 := by rw [sq_abs, pow_two, h]
        nlinarith [abs_nonneg (sq o.2.1)]
      have h4 := hwB_abs o.2.2
      rw [h1, h2, h3]; linarith
    have htv := abs_weighted_correlation_sub_le
      (correlations src observed (inputState src))
      (correlations (idealSources n) (idealMeasurements n) (inputState (idealSources n)))
      (fun _ => refSettingOf4 q, fun _ => 0, bellSetting k)
      (fun o => (signBit (o.1 z0) * signBit (o.1 k)) * sq o.2.1 * wB o.2.2)
      hw_abs
    rw [hphys_eq] at htv
    have hideal' :
        (∑ o : Outcomes n (idealSize n),
          ((signBit (o.1 z0) * signBit (o.1 k)) * sq o.2.1 * wB o.2.2) *
            correlations (idealSources n) (idealMeasurements n) (inputState (idealSources n))
              (fun _ => refSettingOf4 q, fun _ => 0, bellSetting k) o) = 1 := hideal
    rw [hideal'] at htv
    have hcorr_ge : 1 - 2 * ε ≤
        (wInner Ω (fun _ => Aq ⊗ₖ (1 : Square (Register d.b)))
          (fun c => (sq c : ℂ) • ((1 : Square (Register d.a)) ⊗ₖ Mq))).re := by
      have hwin : (wInner Ω (fun _ => Aq ⊗ₖ (1 : Square (Register d.b)))
          (fun c => (sq c : ℂ) • ((1 : Square (Register d.a)) ⊗ₖ Mq))).re =
          ∑ c : Fin n → Fin 4, sq c * ((Aq ⊗ₖ Mq) * Ω c).trace.re := by
        unfold wInner
        rw [Complex.re_sum]
        refine Finset.sum_congr rfl fun c _ => ?_
        have hAq_h : Aq.IsHermitian := by
          dsimp only [Aq]; rw [Matrix.IsHermitian, tensorMatrices_conjTranspose]
          congr 1; funext j; exact (refObs4_herm observed j _).eq
        rw [Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one, hAq_h.eq,
          Matrix.mul_smul, ← Matrix.mul_kronecker_mul, Matrix.mul_one, Matrix.one_mul,
          Matrix.smul_mul, Matrix.trace_smul, smul_eq_mul, Complex.mul_re,
          Complex.ofReal_re, Complex.ofReal_im, zero_mul, sub_zero]
      rw [hwin]; linarith [(abs_le.mp htv).1]
    have hAq_h : Aq.IsHermitian := by
      dsimp only [Aq]; rw [Matrix.IsHermitian, tensorMatrices_conjTranspose]
      congr 1; funext j; exact (refObs4_herm observed j _).eq
    have hAq_sq : (1 - Aq * Aq).PosSemidef :=
      tensorMatrices_sq_le_one _ (fun j => refObs4_herm observed j _)
        (fun j => refObs4_sq_le_one observed j _)
    have hMq_h : Mq.IsHermitian := povmObs_herm pBell wB
    have hMq_sq : (1 - Mq * Mq).PosSemidef := povmObs_sq_le_one pBell wB hwB_abs
    have hsub := wNorm_sub_sq_le_of_corr hΩ hΩ_tr
      (fun _ => Aq ⊗ₖ (1 : Square (Register d.b)))
      (fun c => (sq c : ℂ) • ((1 : Square (Register d.a)) ⊗ₖ Mq))
      (fun _ => by rw [Matrix.IsHermitian, Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one, hAq_h.eq])
      (fun c => by rw [Matrix.IsHermitian, Matrix.conjTranspose_smul, Complex.star_def, Complex.conj_ofReal, Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one, hMq_h.eq])
      (fun _ => by
        rw [← Matrix.mul_kronecker_mul, Matrix.one_mul, ← Matrix.one_kronecker_one, ← sub_kronecker']
        exact hAq_sq.kronecker Matrix.PosSemidef.one)
      (fun c => by
        have hsq : (sq c : ℂ) * (sq c : ℂ) = 1 := by exact_mod_cast hsq_1 c
        rw [Matrix.smul_mul, Matrix.mul_smul, smul_smul, hsq, one_smul,
          ← Matrix.mul_kronecker_mul, Matrix.one_mul, ← Matrix.one_kronecker_one, ← kronecker_sub']
        exact Matrix.PosSemidef.one.kronecker hMq_sq)
    have hsqrt4 : Real.sqrt (4 * ε) = 2 * Real.sqrt ε := by
      rw [Real.sqrt_mul (by norm_num : (0 : ℝ) ≤ 4)]
      have : Real.sqrt 4 = 2 := by rw [show (4 : ℝ) = 2 ^ 2 by norm_num, Real.sqrt_sq (by norm_num)]
      rw [this]
    have hraw_dist : wNorm Ω (fun c => Aq ⊗ₖ (1 : Square (Register d.b)) -
        (sq c : ℂ) • ((1 : Square (Register d.a)) ⊗ₖ Mq)) ≤ 2 * Real.sqrt ε := by
      rw [← hsqrt4]; exact Real.sqrt_le_sqrt (by linarith [hsub.1])
    have hMq_tr : ((1 - Mq * Mq) * sigmaB src).trace.re ≤ 4 * ε := by
      have heq : ((1 - Mq * Mq) * sigmaB src).trace.re =
          ∑ c : Fin n → Fin 4, ((1 - ((sq c : ℂ) • ((1 : Square (Register d.a)) ⊗ₖ Mq)) *
            ((sq c : ℂ) • ((1 : Square (Register d.a)) ⊗ₖ Mq))) * Ω c).trace.re := by
        rw [← hptL, Matrix.mul_sum, Matrix.trace_sum, Complex.re_sum]
        refine Finset.sum_congr rfl fun c _ => ?_
        have hsq : (sq c : ℂ) * (sq c : ℂ) = 1 := by exact_mod_cast hsq_1 c
        rw [Matrix.smul_mul, Matrix.mul_smul, smul_smul, hsq, one_smul,
          ← Matrix.mul_kronecker_mul, Matrix.one_mul, ← Matrix.one_kronecker_one,
          ← kronecker_sub', trace_mul_kronecker_one_left]
      linarith [hsub.2.2]
    -- Lift Aq -> Aqh via wNorm1_tensorMatrices_telescope (only z0 and k differ!)
    have hAq_lift : wNorm1 (rhoA src) (Aqh - Aq) ≤ 4 * Real.sqrt ε := by
      have htel := wNorm1_tensorMatrices_telescope (rhoA_i src) (rhoA_i_posSemidef src)
        (fun j => refHat4 observed j (if j = z0 ∨ j = k then q else 0))
        (fun j => refObs4 observed j (if j = z0 ∨ j = k then q else 0))
        (fun j => wNorm_le_one_of_sq_le_one (fun _ : Unit => rhoA_i_posSemidef src j)
          (by simp [rhoA_i_trace]) _ (fun _ => by rw [(refHat4_herm _ _ _).eq, refHat4_sq, sub_self]; exact Matrix.PosSemidef.zero))
        (fun j => wNorm_le_one_of_sq_le_one (fun _ : Unit => rhoA_i_posSemidef src j)
          (by simp [rhoA_i_trace]) _ (fun _ => by rw [(refObs4_herm _ _ _).eq]; exact refObs4_sq_le_one _ _ _))
      have hsum_2 :
          (∑ j : Fin n, wNorm1 (rhoA_i src j)
            (refHat4 observed j (if j = z0 ∨ j = k then q else 0) -
              refObs4 observed j (if j = z0 ∨ j = k then q else 0))) =
          wNorm1 (rhoA_i src z0) (refHat observed z0 (refSettingOf4 q) - refObs observed z0 (refSettingOf4 q)) +
          wNorm1 (rhoA_i src k) (refHat observed k (refSettingOf4 q) - refObs observed k (refSettingOf4 q)) := by
        rw [← Finset.add_sum_erase Finset.univ _ (Finset.mem_univ z0)]
        have hkm : k ∈ Finset.univ.erase z0 := Finset.mem_erase.mpr ⟨hzk.symm, Finset.mem_univ k⟩
        rw [← Finset.add_sum_erase _ _ hkm]
        have hrest : ∑ j ∈ (Finset.univ.erase z0).erase k,
            wNorm1 (rhoA_i src j)
              (refHat4 observed j (if j = z0 ∨ j = k then q else 0) -
                refObs4 observed j (if j = z0 ∨ j = k then q else 0)) = 0 := by
          refine Finset.sum_eq_zero fun j hj => ?_
          have hjk : j ≠ k := (Finset.mem_erase.mp hj).1
          have hj0 : j ≠ z0 := (Finset.mem_erase.mp (Finset.mem_erase.mp hj).2).1
          simp only [hj0, hjk, or_self, ite_false, refHat4, refObs4, ite_true, sub_self]
          unfold wNorm1 wNorm wNormSq wInner; simp
        rw [hrest, add_zero]
        simp [refHat4, refObs4, hq]
      have ⟨_, hdz0, _, _⟩ := site_direct_bounds src observed hε href z0 q hq
      have ⟨_, hdk, _, _⟩ := site_direct_bounds src observed hε href k q hq
      rw [hsum_2] at htel
      change wNorm1 (rhoA src) (Aqh - Aq) ≤ _ at htel
      linarith
    have hhat_dist : wNorm Ω (fun c => Aqh ⊗ₖ (1 : Square (Register d.b)) -
        (sq c : ℂ) • ((1 : Square (Register d.a)) ⊗ₖ Mq)) ≤ 6 * Real.sqrt ε := by
      have hdecomp : (fun c => Aqh ⊗ₖ (1 : Square (Register d.b)) -
          (sq c : ℂ) • ((1 : Square (Register d.a)) ⊗ₖ Mq)) =
          fun c => (Aqh - Aq) ⊗ₖ (1 : Square (Register d.b)) +
            (Aq ⊗ₖ (1 : Square (Register d.b)) - (sq c : ℂ) • ((1 : Square (Register d.a)) ⊗ₖ Mq)) := by
        funext c; rw [sub_kronecker']; abel
      rw [hdecomp]
      have htri := wNorm_add_le hΩ (fun _ => (Aqh - Aq) ⊗ₖ (1 : Square (Register d.b)))
        (fun c => Aq ⊗ₖ (1 : Square (Register d.b)) - (sq c : ℂ) • ((1 : Square (Register d.a)) ⊗ₖ Mq))
      have heqA : wNorm Ω (fun _ => (Aqh - Aq) ⊗ₖ (1 : Square (Register d.b))) =
          wNorm1 (rhoA src) (Aqh - Aq) := by
        simpa [hptR] using wNorm_const_kronecker_one Ω (Aqh - Aq) (fun _ => 1) (fun _ => by norm_num)
      linarith
    exact ⟨hhat_dist, hMq_tr⟩
  -- Instantiate for q = 1 (X), q = 2 (Z), q = 3 (Y)
  have ⟨hX_dist, _⟩ := hbell_corr 1 (by decide)
  have ⟨hZ_dist, hZ_tr⟩ := hbell_corr 2 (by decide)
  have ⟨hY_dist, _⟩ := hbell_corr 3 (by decide)
  let AX2h := tensorMatrices (fun j => refHat4 observed j (if j = z0 ∨ j = k then 1 else 0))
  let AZ2h := tensorMatrices (fun j => refHat4 observed j (if j = z0 ∨ j = k then 2 else 0))
  let AY2h := tensorMatrices (fun j => refHat4 observed j (if j = z0 ∨ j = k then 3 else 0))
  let sX : (Fin n → Fin 4) → ℝ := fun c => pauliSign (c z0) 1 * pauliSign (c k) 1
  let sZ : (Fin n → Fin 4) → ℝ := fun c => pauliSign (c z0) 2 * pauliSign (c k) 2
  let sY : (Fin n → Fin 4) → ℝ := fun c => pauliSign (c z0) 3 * pauliSign (c k) 3
  have hsXZ : ∀ c, sX c * sZ c = sY c := fun c => by
    dsimp only [sX, sZ, sY]
    calc (pauliSign (c z0) 1 * pauliSign (c k) 1) * (pauliSign (c z0) 2 * pauliSign (c k) 2)
        = (pauliSign (c z0) 1 * pauliSign (c z0) 2) * (pauliSign (c k) 1 * pauliSign (c k) 2) := by ring
      _ = pauliSign (c z0) 3 * pauliSign (c k) 3 := by rw [pauliSign_one_mul_two, pauliSign_one_mul_two]
  have hsX_1 : ∀ c, sX c * sX c = 1 := fun c => by
    dsimp only [sX]; calc _ = (pauliSign (c z0) 1 * pauliSign (c z0) 1) * (pauliSign (c k) 1 * pauliSign (c k) 1) := by ring
      _ = 1 := by rw [pauliSign_mul_self, pauliSign_mul_self, mul_one]
  have hsY_1 : ∀ c, sY c * sY c = 1 := fun c => by
    dsimp only [sY]; calc _ = (pauliSign (c z0) 3 * pauliSign (c z0) 3) * (pauliSign (c k) 3 * pauliSign (c k) 3) := by ring
      _ = 1 := by rw [pauliSign_mul_self, pauliSign_mul_self, mul_one]
  -- Exact POVM parity bound on pBell: ‖MX * MZ + MY‖_{σB} ≤ 2 √ε
  have hparity : wNorm1 (sigmaB src) (MX * MZ + MY) ≤ 2 * Real.sqrt ε := by
    have hp := povm_parity_product_bound pBell χX χZ
      (fun b => by dsimp only [χX]; generalize h : (qubitsEquiv n).symm b k = bit; fin_cases bit <;> simp [signBit])
      (fun b => by dsimp only [χZ]; generalize h : (qubitsEquiv n).symm b z0 = bit; fin_cases bit <;> simp [signBit])
      (sigmaB_posSemidef src)
    have hsqrt4 : Real.sqrt (4 * ε) = 2 * Real.sqrt ε := by
      rw [Real.sqrt_mul (by norm_num : (0 : ℝ) ≤ 4)]
      have : Real.sqrt 4 = 2 := by rw [show (4 : ℝ) = 2 ^ 2 by norm_num, Real.sqrt_sq (by norm_num)]
      rw [this]
    rw [← hsqrt4]
    exact wNorm1_le_sqrt_of_sq_le (sigmaB_posSemidef src) (MX * MZ + MY) (le_trans hp hZ_tr)
  -- Push MX * MZ + MY ≈ 0 across Ω to AZ2h * AX2h + AY2h ≈ 0 (error ≤ 20 √ε)
  have hAZAX_AY : wNorm1 (rhoA src) (AZ2h * AX2h + AY2h) ≤ 20 * Real.sqrt ε := by
    have hL : wNorm1 (rhoA src) (AZ2h * AX2h + AY2h) =
        wNorm Ω (fun _ => (AZ2h * AX2h + AY2h) ⊗ₖ (1 : Square (Register d.b))) := by
      simpa [hptR] using (wNorm_const_kronecker_one Ω (AZ2h * AX2h + AY2h) (fun _ => 1) (fun _ => by norm_num)).symm
    have hR : wNorm1 (sigmaB src) (MX * MZ + MY) =
        wNorm Ω (fun c => (sY c : ℂ) • ((1 : Square (Register d.a)) ⊗ₖ (MX * MZ + MY))) := by
      simpa [hptL] using (wNorm_const_one_kronecker Ω (MX * MZ + MY) sY hsY_1).symm
    rw [hL]
    have hpush_XZ : wNorm Ω (fun c => (AZ2h * AX2h) ⊗ₖ (1 : Square (Register d.b)) -
        (sY c : ℂ) • ((1 : Square (Register d.a)) ⊗ₖ (MX * MZ))) ≤ 12 * Real.sqrt ε := by
      have hdecomp : (fun c => (AZ2h * AX2h) ⊗ₖ (1 : Square (Register d.b)) -
            (sY c : ℂ) • ((1 : Square (Register d.a)) ⊗ₖ (MX * MZ))) =
          fun c =>
            (AZ2h ⊗ₖ (1 : Square (Register d.b))) *
              (AX2h ⊗ₖ (1 : Square (Register d.b)) - (sX c : ℂ) • ((1 : Square (Register d.a)) ⊗ₖ MX)) +
            ((sX c : ℂ) • ((1 : Square (Register d.a)) ⊗ₖ MX)) *
              (AZ2h ⊗ₖ (1 : Square (Register d.b)) - (sZ c : ℂ) • ((1 : Square (Register d.a)) ⊗ₖ MZ)) := by
        funext c
        rw [Matrix.mul_sub, Matrix.mul_sub, Matrix.mul_smul, Matrix.smul_mul, Matrix.mul_smul,
          Matrix.smul_mul, smul_smul, ← Matrix.mul_kronecker_mul, ← Matrix.mul_kronecker_mul,
          ← Matrix.mul_kronecker_mul, ← Matrix.mul_kronecker_mul]
        simp only [Matrix.one_mul, Matrix.mul_one]
        have hsc : (sZ c : ℂ) * (sX c : ℂ) = (sY c : ℂ) := by
          rw [mul_comm]; exact_mod_cast hsXZ c
        rw [hsc]; abel
      rw [hdecomp]
      have ht := wNorm_add_le hΩ
        (fun c => (AZ2h ⊗ₖ (1 : Square (Register d.b))) *
          (AX2h ⊗ₖ (1 : Square (Register d.b)) - (sX c : ℂ) • ((1 : Square (Register d.a)) ⊗ₖ MX)))
        (fun c => ((sX c : ℂ) • ((1 : Square (Register d.a)) ⊗ₖ MX)) *
          (AZ2h ⊗ₖ (1 : Square (Register d.b)) - (sZ c : ℂ) • ((1 : Square (Register d.a)) ⊗ₖ MZ)))
      have hAZ_u : AZ2hᴴ * AZ2h = 1 := by
        dsimp only [AZ2h]
        rw [tensorMatrices_conjTranspose, tensorMatrices_mul]
        have h1 : (fun j => (refHat4 observed j (if j = z0 ∨ j = k then 2 else 0))ᴴ *
            refHat4 observed j (if j = z0 ∨ j = k then 2 else 0)) = fun _ => 1 :=
          funext fun j => by rw [(refHat4_herm _ _ _).eq, refHat4_sq]
        rw [h1, tensorMatrices_one]
      have hb1 := wNorm_mul_left_le_one hΩ (fun _ => AZ2h ⊗ₖ (1 : Square (Register d.b)))
        (fun c => AX2h ⊗ₖ (1 : Square (Register d.b)) - (sX c : ℂ) • ((1 : Square (Register d.a)) ⊗ₖ MX))
        (fun _ => by
          rw [Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one, ← Matrix.mul_kronecker_mul,
            Matrix.one_mul, hAZ_u, Matrix.one_kronecker_one, sub_self]; exact Matrix.PosSemidef.zero)
      have hb2 := wNorm_mul_left_le_one hΩ (fun c => (sX c : ℂ) • ((1 : Square (Register d.a)) ⊗ₖ MX))
        (fun c => AZ2h ⊗ₖ (1 : Square (Register d.b)) - (sZ c : ℂ) • ((1 : Square (Register d.a)) ⊗ₖ MZ))
        (fun c => by
          have hsq : (sX c : ℂ) * (sX c : ℂ) = 1 := by exact_mod_cast hsX_1 c
          rw [Matrix.conjTranspose_smul, Complex.star_def, Complex.conj_ofReal, Matrix.smul_mul,
            Matrix.mul_smul, smul_smul, hsq, one_smul, Matrix.conjTranspose_kronecker,
            Matrix.conjTranspose_one, (povmObs_herm pBell χX).eq, ← Matrix.mul_kronecker_mul,
            Matrix.one_mul, ← Matrix.one_kronecker_one, ← kronecker_sub']
          exact Matrix.PosSemidef.one.kronecker (povmObs_sq_le_one pBell χX fun b => by
            dsimp only [χX]; generalize h : (qubitsEquiv n).symm b k = bit; fin_cases bit <;> simp [signBit]))
      have hX' : wNorm Ω (fun c => AX2h ⊗ₖ (1 : Square (Register d.b)) -
          (sX c : ℂ) • ((1 : Square (Register d.a)) ⊗ₖ MX)) ≤ 6 * Real.sqrt ε := by
        simpa [AX2h, sX, MX] using hX_dist
      have hZ' : wNorm Ω (fun c => AZ2h ⊗ₖ (1 : Square (Register d.b)) -
          (sZ c : ℂ) • ((1 : Square (Register d.a)) ⊗ₖ MZ)) ≤ 6 * Real.sqrt ε := by
        simpa [AZ2h, sZ, MZ] using hZ_dist
      linarith
    have hdecomp2 : (fun _ : Fin n → Fin 4 => (AZ2h * AX2h + AY2h) ⊗ₖ (1 : Square (Register d.b))) =
        fun c =>
          (((AZ2h * AX2h) ⊗ₖ (1 : Square (Register d.b)) -
              (sY c : ℂ) • ((1 : Square (Register d.a)) ⊗ₖ (MX * MZ))) +
            (AY2h ⊗ₖ (1 : Square (Register d.b)) -
              (sY c : ℂ) • ((1 : Square (Register d.a)) ⊗ₖ MY))) +
          (sY c : ℂ) • ((1 : Square (Register d.a)) ⊗ₖ (MX * MZ + MY)) := by
      funext c
      rw [Matrix.add_kronecker, Matrix.kronecker_add, smul_add]; abel
    rw [hdecomp2]
    have ht1 := wNorm_add_le hΩ
      (fun c => ((AZ2h * AX2h) ⊗ₖ (1 : Square (Register d.b)) -
        (sY c : ℂ) • ((1 : Square (Register d.a)) ⊗ₖ (MX * MZ))) +
        (AY2h ⊗ₖ (1 : Square (Register d.b)) -
        (sY c : ℂ) • ((1 : Square (Register d.a)) ⊗ₖ MY)))
      (fun c => (sY c : ℂ) • ((1 : Square (Register d.a)) ⊗ₖ (MX * MZ + MY)))
    have ht2 := wNorm_add_le hΩ
      (fun c => (AZ2h * AX2h) ⊗ₖ (1 : Square (Register d.b)) -
        (sY c : ℂ) • ((1 : Square (Register d.a)) ⊗ₖ (MX * MZ)))
      (fun c => AY2h ⊗ₖ (1 : Square (Register d.b)) -
        (sY c : ℂ) • ((1 : Square (Register d.a)) ⊗ₖ MY))
    have hY' : wNorm Ω (fun c => AY2h ⊗ₖ (1 : Square (Register d.b)) -
        (sY c : ℂ) • ((1 : Square (Register d.a)) ⊗ₖ MY)) ≤ 6 * Real.sqrt ε := by
      simpa [AY2h, sY, MY] using hY_dist
    linarith
  -- Compare AZ2h * AX2h with -E2Y via swap_ZX_eq + 2-site product telescope (error ≤ 96 √ε)
  let E2Y : Square (Register d.a) :=
    tensorMatrices (fun j => if j = z0 ∨ j = k then channelDual (refChannel observed j) (pauli 3) else 1)
  have hAZAX_E2Y : wNorm1 (rhoA src) (AZ2h * AX2h + E2Y) ≤ 96 * Real.sqrt ε := by
    let F : (j : Fin n) → Square (Fin (d.a j : ℕ)) :=
      fun j => refHat4 observed j (if j = z0 ∨ j = k then 2 else 0) *
        refHat4 observed j (if j = z0 ∨ j = k then 1 else 0)
    let G : (j : Fin n) → Square (Fin (d.a j : ℕ)) :=
      fun j => if j = z0 ∨ j = k then Complex.I • channelDual (refChannel observed j) (pauli 3) else 1
    have hAZAX_eq : AZ2h * AX2h = tensorMatrices F := tensorMatrices_mul _ _
    have hnegE2Y : tensorMatrices G = -E2Y := by
      ext x y
      simp only [G, E2Y, tensorMatrices, Matrix.neg_apply, Matrix.of_apply]
      rw [← Finset.mul_prod_erase Finset.univ _ (Finset.mem_univ z0),
        ← Finset.mul_prod_erase Finset.univ
          (fun j => (if j = z0 ∨ j = k then channelDual (refChannel observed j) (pauli 3) else 1) (x j) (y j))
          (Finset.mem_univ z0)]
      have hkm : k ∈ Finset.univ.erase z0 := Finset.mem_erase.mpr ⟨hzk.symm, Finset.mem_univ k⟩
      rw [← Finset.mul_prod_erase _ _ hkm,
        ← Finset.mul_prod_erase (Finset.univ.erase z0)
          (fun j => (if j = z0 ∨ j = k then channelDual (refChannel observed j) (pauli 3) else 1) (x j) (y j))
          hkm]
      have hrest : ∏ j ∈ (Finset.univ.erase z0).erase k,
            (if j = z0 ∨ j = k then Complex.I • channelDual (refChannel observed j) (pauli 3) else 1) (x j) (y j) =
          ∏ j ∈ (Finset.univ.erase z0).erase k,
            (if j = z0 ∨ j = k then channelDual (refChannel observed j) (pauli 3) else 1) (x j) (y j) := by
        refine Finset.prod_congr rfl fun j hj => ?_
        have hjk : j ≠ k := (Finset.mem_erase.mp hj).1
        have hj0 : j ≠ z0 := (Finset.mem_erase.mp (Finset.mem_erase.mp hj).2).1
        simp [hj0, hjk]
      rw [hrest]
      simp only [true_or, or_true, ite_true, Matrix.smul_apply, smul_eq_mul]
      have hI2 : Complex.I * Complex.I = -1 := Complex.I_mul_I
      calc
        Complex.I * channelDual (refChannel observed z0) (pauli 3) (x z0) (y z0) *
            (Complex.I * channelDual (refChannel observed k) (pauli 3) (x k) (y k) *
              ∏ j ∈ (Finset.univ.erase z0).erase k,
                (if j = z0 ∨ j = k then channelDual (refChannel observed j) (pauli 3) else 1) (x j) (y j))
          = (Complex.I * Complex.I) *
              (channelDual (refChannel observed z0) (pauli 3) (x z0) (y z0) *
                (channelDual (refChannel observed k) (pauli 3) (x k) (y k) *
                  ∏ j ∈ (Finset.univ.erase z0).erase k,
                    (if j = z0 ∨ j = k then channelDual (refChannel observed j) (pauli 3) else 1) (x j) (y j))) := by ring
        _ = _ := by rw [hI2]; ring
    have hsum_eq : AZ2h * AX2h + E2Y = tensorMatrices F - tensorMatrices G := by
      rw [hAZAX_eq, hnegE2Y, sub_neg_eq_add]
    rw [hsum_eq]
    have htel := wNorm1_tensorMatrices_telescope (rhoA_i src) (rhoA_i_posSemidef src) F G
      (fun j => wNorm_le_one_of_sq_le_one (fun _ : Unit => rhoA_i_posSemidef src j)
        (by simp [rhoA_i_trace]) _ (fun _ => by
          dsimp only [F]
          rw [Matrix.conjTranspose_mul, (refHat4_herm _ _ _).eq, (refHat4_herm _ _ _).eq]
          have h1 : refHat4 observed j (if j = z0 ∨ j = k then 1 else 0) *
              refHat4 observed j (if j = z0 ∨ j = k then 2 else 0) *
              (refHat4 observed j (if j = z0 ∨ j = k then 2 else 0) *
              refHat4 observed j (if j = z0 ∨ j = k then 1 else 0)) = 1 := by
            calc _ = refHat4 observed j (if j = z0 ∨ j = k then 1 else 0) *
                (refHat4 observed j (if j = z0 ∨ j = k then 2 else 0) *
                  refHat4 observed j (if j = z0 ∨ j = k then 2 else 0)) *
                refHat4 observed j (if j = z0 ∨ j = k then 1 else 0) := by simp only [Matrix.mul_assoc]
              _ = 1 := by rw [refHat4_sq, Matrix.mul_one, refHat4_sq]
          rw [h1, sub_self]; exact Matrix.PosSemidef.zero))
      (fun j => wNorm_le_one_of_sq_le_one (fun _ : Unit => rhoA_i_posSemidef src j)
        (by simp [rhoA_i_trace]) _ (fun _ => by
          dsimp only [G]; split_ifs
          · rw [Matrix.conjTranspose_smul, Complex.star_def, Complex.conj_I, Matrix.smul_mul,
              Matrix.mul_smul, smul_smul, neg_mul, Complex.I_mul_I, neg_neg, one_smul,
              (channelDual_herm _ (pauli_herm 3)).eq]
            exact channelDual_sq_le_one _ (pauli_herm 3)
              (pauli_one_sub_posSemidef 3) (pauli_one_add_posSemidef 3)
          · simp [Matrix.PosSemidef.zero]))
    have hsite_diff : ∀ j, (j = z0 ∨ j = k) → wNorm1 (rhoA_i src j) (F j - G j) ≤ 48 * Real.sqrt ε := by
      intro j hj
      have hFG : F j - G j =
          (1 / 2 : ℂ) • (refHat observed j 1 * refHat observed j 0 +
            refHat observed j 0 * refHat observed j 1) := by
        dsimp only [F, G]
        simp only [hj, ite_true, refHat4, refSettingOf4, show (2 : Fin 4) ≠ 0 by decide,
          show (1 : Fin 4) ≠ 0 by decide, ite_false]
        have hzx : refHat observed j 0 * refHat observed j 1 =
            Complex.I • channelDual (refChannel observed j) (pauli 3) +
              (1 / 2 : ℂ) • (refHat observed j 1 * refHat observed j 0 +
                refHat observed j 0 * refHat observed j 1) :=
          swap_ZX_eq (refHat observed j 1) (refHat observed j 0)
            (refHat_herm _ _ 1) (refHat_sq _ _ 1) (refHat_herm _ _ 0) (refHat_sq _ _ 0)
        change refHat observed j 0 * refHat observed j 1 -
            Complex.I • channelDual (refChannel observed j) (pauli 3) = _
        nth_rw 1 [hzx]; abel
      rw [hFG, wNorm1_smul (rhoA_i_posSemidef src j)]
      have h12 : ‖(1 / 2 : ℂ)‖ = 1 / 2 := by norm_num
      rw [h12]
      have ⟨⟨_, hA_XZ⟩, _, _⟩ := site_anticomm_bounds src observed hε href j
      linarith
    have hsum_2 : (∑ j : Fin n, wNorm1 (rhoA_i src j) (F j - G j)) =
        wNorm1 (rhoA_i src z0) (F z0 - G z0) + wNorm1 (rhoA_i src k) (F k - G k) := by
      rw [← Finset.add_sum_erase Finset.univ _ (Finset.mem_univ z0)]
      have hkm : k ∈ Finset.univ.erase z0 := Finset.mem_erase.mpr ⟨hzk.symm, Finset.mem_univ k⟩
      rw [← Finset.add_sum_erase _ _ hkm]
      have hrest : ∑ j ∈ (Finset.univ.erase z0).erase k, wNorm1 (rhoA_i src j) (F j - G j) = 0 := by
        refine Finset.sum_eq_zero fun j hj => ?_
        have hjk : j ≠ k := (Finset.mem_erase.mp hj).1
        have hj0 : j ≠ z0 := (Finset.mem_erase.mp (Finset.mem_erase.mp hj).2).1
        have h0 : F j - G j = 0 := by simp [F, G, hj0, hjk, refHat4]
        rw [h0]; unfold wNorm1 wNorm wNormSq wInner; simp
      rw [hrest, add_zero]
    rw [hsum_2] at htel
    change wNorm1 (rhoA src) (tensorMatrices F - tensorMatrices G) ≤ _ at htel
    have hz0_le := hsite_diff z0 (Or.inl rfl)
    have hk_le := hsite_diff k (Or.inr rfl)
    linarith
  -- Combine: ‖E2Y - AY2h‖_{ρA} ≤ 116 √ε
  have hE2Y_AY : wNorm1 (rhoA src) (E2Y - AY2h) ≤ 116 * Real.sqrt ε := by
    have hsub : E2Y - AY2h = (AZ2h * AX2h + E2Y) - (AZ2h * AX2h + AY2h) := by abel
    rw [hsub]
    have htri := wNorm1_sub_le (rhoA_posSemidef src) (AZ2h * AX2h + E2Y) (AZ2h * AX2h + AY2h)
    linarith
  -- Take inner product with AY2h to get ‖z_0 * z_k - 1‖ ≤ 116 √ε
  have hprod_close : ‖chiralityComplex src observed z0 * chiralityComplex src observed k - 1‖ ≤
      116 * Real.sqrt ε := by
    have hcs := wInner_cauchy_schwarz (fun _ : Unit => rhoA_posSemidef src)
      (fun _ => AY2h) (fun _ => E2Y - AY2h)
    have hAY_u : AY2hᴴ * AY2h = 1 := by
      dsimp only [AY2h]
      rw [tensorMatrices_conjTranspose, tensorMatrices_mul]
      have h1 : (fun j => (refHat4 observed j (if j = z0 ∨ j = k then 3 else 0))ᴴ *
          refHat4 observed j (if j = z0 ∨ j = k then 3 else 0)) = fun _ => 1 :=
        funext fun j => by rw [(refHat4_herm _ _ _).eq, refHat4_sq]
      rw [h1, tensorMatrices_one]
    have hAY_h : AY2h.IsHermitian := by
      dsimp only [AY2h]; rw [Matrix.IsHermitian, tensorMatrices_conjTranspose]
      congr 1; funext j; exact (refHat4_herm observed j _).eq
    have hAY_n : wNorm1 (rhoA src) AY2h ≤ 1 :=
      wNorm_le_one_of_sq_le_one (fun _ : Unit => rhoA_posSemidef src)
        (by simp [rhoA_trace]) (fun _ => AY2h) (fun _ => by rw [hAY_u, sub_self]; exact Matrix.PosSemidef.zero)
    have hwin_eq : wInner (fun _ : Unit => rhoA src) (fun _ => AY2h) (fun _ => E2Y - AY2h) =
        chiralityComplex src observed z0 * chiralityComplex src observed k - 1 := by
      unfold wInner
      simp only [Finset.univ_unique, Finset.sum_singleton, Matrix.mul_sub, Matrix.sub_mul,
        Matrix.trace_sub, hAY_u, Matrix.one_mul, rhoA_trace]
      congr 1
      rw [hAY_h.eq]
      dsimp only [AY2h, E2Y, rhoA]
      rw [tensorMatrices_mul, tensorMatrices_mul, tensorMatrices_trace]
      rw [← Finset.mul_prod_erase Finset.univ _ (Finset.mem_univ z0)]
      have hkm : k ∈ Finset.univ.erase z0 := Finset.mem_erase.mpr ⟨hzk.symm, Finset.mem_univ k⟩
      rw [← Finset.mul_prod_erase _ _ hkm]
      have hrest : ∏ j ∈ (Finset.univ.erase z0).erase k,
          (refHat4 observed j (if j = z0 ∨ j = k then 3 else 0) *
            (if j = z0 ∨ j = k then channelDual (refChannel observed j) (pauli 3) else 1) *
            rhoA_i src j).trace = 1 := by
        refine Finset.prod_eq_one fun j hj => ?_
        have hjk : j ≠ k := (Finset.mem_erase.mp hj).1
        have hj0 : j ≠ z0 := (Finset.mem_erase.mp (Finset.mem_erase.mp hj).2).1
        simp [hj0, hjk, refHat4, rhoA_i_trace]
      rw [hrest, mul_one]
      simp [refHat4, refSettingOf4, chiralityComplex]
    rw [hwin_eq] at hcs
    have hcs' : ‖chiralityComplex src observed z0 * chiralityComplex src observed k - 1‖ ≤
        wNorm1 (rhoA src) AY2h * wNorm1 (rhoA src) (E2Y - AY2h) := hcs
    nlinarith [wNorm1_nonneg (rhoA src) AY2h, wNorm1_nonneg (rhoA src) (E2Y - AY2h)]
  -- Extract real part inequality
  have hre_diff : 1 - (chiralityComplex src observed z0 * chiralityComplex src observed k).re ≤
      116 * Real.sqrt ε := by
    have h1 : |(chiralityComplex src observed z0 * chiralityComplex src observed k - 1).re| ≤
        ‖chiralityComplex src observed z0 * chiralityComplex src observed k - 1‖ :=
      Complex.abs_re_le_norm _
    have h2 : (chiralityComplex src observed z0 * chiralityComplex src observed k - 1).re =
        (chiralityComplex src observed z0 * chiralityComplex src observed k).re - 1 := by simp
    rw [h2] at h1
    linarith [(abs_le.mp (le_trans h1 hprod_close)).1]
  have him0 := chiralityComplex_im_abs_le src observed hε href z0
  have himk_le1 : |(chiralityComplex src observed k).im| ≤ 1 :=
    le_trans (Complex.abs_im_le_norm _) (chiralityComplex_norm_le_one src observed k)
  have hmul_im : |(chiralityComplex src observed z0).im * (chiralityComplex src observed k).im| ≤
      96 * Real.sqrt ε := by
    rw [abs_mul]
    nlinarith [abs_nonneg (chiralityComplex src observed z0).im,
      abs_nonneg (chiralityComplex src observed k).im]
  rw [Complex.mul_re] at hre_diff
  linarith [(abs_le.mp hmul_im).1, (abs_le.mp hmul_im).2]

/-- Global chirality alignment for EVERY site `j : Fin n`:
    `‖E_{A_j}†(Y) - s • Ŷ_{A_j}‖_{ρ_{A_j}} ≤ 30 ε^{1/4}` where `s = globalSign src observed hn`. -/
lemma global_chirality_Y_bound (src : Sources d) (observed : Measurements d (idealSize n))
    (hn : 2 ≤ n) {ε : ℝ} (hε : 0 ≤ ε)
    (href : maxTV (correlations src observed (inputState src))
      (correlations (idealSources n) (idealMeasurements n) (inputState (idealSources n))) ≤ ε)
    (j : Fin n) :
    wNorm1 (rhoA_i src j)
      (channelDual (refChannel observed j) (pauli 3) -
        (globalSign src observed hn : ℂ) • refHat observed j 2) ≤
      30 * Real.sqrt (Real.sqrt ε) := by
  let s := globalSign src observed hn
  have hs : s * s = 1 := globalSign_mul_self src observed hn
  let z0 : Fin n := ⟨0, by omega⟩
  let k1 : Fin n := ⟨1, by omega⟩
  have hk1 : k1.val ≠ 0 := by simp [k1]
  let c : Fin n → ℝ := fun i => (chiralityComplex src observed i).re
  have hc_abs : ∀ i : Fin n, |c i| ≤ 1 := fun i =>
    le_trans (Complex.abs_re_le_norm _) (chiralityComplex_norm_le_one src observed i)
  have hz0_sign : s * c z0 = |c z0| := by
    dsimp only [s, globalSign, c, z0]
    split_ifs with h
    · rw [one_mul, abs_of_nonneg h]
    · rw [neg_one_mul, abs_of_neg (lt_of_not_ge h)]
  have h1_z0 : 1 - s * c z0 ≤ 212 * Real.sqrt ε := by
    have hprod := bell_pair_chirality_product src observed hε href k1 hk1
    have hle : c z0 * c k1 ≤ |c z0| := by
      have h1 : c z0 * c k1 ≤ |c z0 * c k1| := le_abs_self _
      rw [abs_mul] at h1
      nlinarith [hc_abs k1, abs_nonneg (c z0)]
    change 1 - c z0 * c k1 ≤ 212 * Real.sqrt ε at hprod
    rw [hz0_sign]
    linarith
  have h1_j : 1 - s * c j ≤ 424 * Real.sqrt ε := by
    by_cases hj0 : j.val = 0
    · have heq : j = z0 := Fin.ext hj0
      rw [heq]; linarith [Real.sqrt_nonneg ε]
    · have hprod := bell_pair_chirality_product src observed hε href j hj0
      change 1 - c z0 * c j ≤ 212 * Real.sqrt ε at hprod
      have hid : 1 - s * c j = (1 - c z0 * c j) + (s * c z0 - 1) * (s * c j) := by
        linear_combination -(c z0 * c j) * hs
      have hscj : |s * c j| ≤ 1 := by
        rw [abs_mul]
        have hs1 : |s| = 1 := by dsimp only [s, globalSign]; split_ifs <;> norm_num
        rw [hs1, one_mul]; exact hc_abs j
      have hterm : (s * c z0 - 1) * (s * c j) ≤ 1 - s * c z0 := by
        have hnn : 0 ≤ 1 - s * c z0 := by rw [hz0_sign]; linarith [hc_abs z0]
        nlinarith [(abs_le.mp hscj).1, (abs_le.mp hscj).2]
      linarith
  -- Compute wNorm1² ≤ 2 (1 - s * c j) ≤ 848 √ε
  have hsq : wNorm1 (rhoA_i src j)
      (channelDual (refChannel observed j) (pauli 3) - (s : ℂ) • refHat observed j 2) ^ 2 ≤
      848 * Real.sqrt ε := by
    have hEY_h := channelDual_herm (refChannel observed j) (pauli_herm 3)
    have hEY_sq := channelDual_sq_le_one (refChannel observed j) (pauli_herm 3)
      (pauli_one_sub_posSemidef 3) (pauli_one_add_posSemidef 3)
    have hsY_h : ((s : ℂ) • refHat observed j 2).IsHermitian := by
      rw [Matrix.IsHermitian, Matrix.conjTranspose_smul, Complex.star_def, Complex.conj_ofReal,
        (refHat_herm _ _ 2).eq]
    have hsY_sq : (1 - ((s : ℂ) • refHat observed j 2) * ((s : ℂ) • refHat observed j 2)).PosSemidef := by
      have hsC : (s : ℂ) * (s : ℂ) = 1 := by exact_mod_cast hs
      rw [Matrix.smul_mul, Matrix.mul_smul, smul_smul, hsC, one_smul, refHat_sq, sub_self]
      exact Matrix.PosSemidef.zero
    have hcorr := wNorm_sub_sq_le_of_corr (fun _ : Unit => rhoA_i_posSemidef src j)
      (by simp [rhoA_i_trace])
      (fun _ => channelDual (refChannel observed j) (pauli 3))
      (fun _ => (s : ℂ) • refHat observed j 2)
      (fun _ => hEY_h) (fun _ => hsY_h) (fun _ => hEY_sq) (fun _ => hsY_sq)
    have hwin : (wInner (fun _ : Unit => rhoA_i src j)
        (fun _ => channelDual (refChannel observed j) (pauli 3))
        (fun _ => (s : ℂ) • refHat observed j 2)).re = s * c j := by
      have hsym := wInner_conj_symm (fun _ : Unit => rhoA_i_posSemidef src j)
        (fun _ => refHat observed j 2) (fun _ => channelDual (refChannel observed j) (pauli 3))
      have hre_sym : (wInner (fun _ : Unit => rhoA_i src j)
          (fun _ => channelDual (refChannel observed j) (pauli 3))
          (fun _ => refHat observed j 2)).re = c j := by
        rw [← hsym, Complex.star_def, Complex.conj_re]
        unfold wInner c chiralityComplex
        simp [(refHat_herm _ _ 2).eq]
      rw [wInner_smul_right, Complex.mul_re, Complex.ofReal_re, Complex.ofReal_im, zero_mul, sub_zero,
        hre_sym]
    rw [wNorm1, wNorm_sq (fun _ : Unit => rhoA_i_posSemidef src j)]
    have h1 := hcorr.1
    rw [hwin] at h1
    linarith
  have hle : wNorm1 (rhoA_i src j)
      (channelDual (refChannel observed j) (pauli 3) - (s : ℂ) • refHat observed j 2) ≤
      Real.sqrt (848 * Real.sqrt ε) := by
    have hnn := wNorm1_nonneg (rhoA_i src j)
      (channelDual (refChannel observed j) (pauli 3) - (s : ℂ) • refHat observed j 2)
    rw [← Real.sqrt_sq hnn]
    exact Real.sqrt_le_sqrt hsq
  have h848 : Real.sqrt (848 * Real.sqrt ε) ≤ 30 * Real.sqrt (Real.sqrt ε) := by
    rw [Real.sqrt_mul (by norm_num : (0 : ℝ) ≤ 848)]
    have h30 : Real.sqrt 848 ≤ 30 := Real.sqrt_le_iff.mpr ⟨by norm_num, by norm_num⟩
    nlinarith [Real.sqrt_nonneg (Real.sqrt ε)]
  exact le_trans hle h848

end ChiralityLocking

/-! ### Section 3: Reference & Joint Receiver Product Telescopes -/

section GlobalTelescopes

variable {n : ℕ} {d : Dimensions n}

lemma sqrt_le_fourth_root {ε : ℝ} (hε : 0 ≤ ε) (hε1 : ε ≤ 1) :
    Real.sqrt ε ≤ Real.sqrt (Real.sqrt ε) := by
  have hs0 : 0 ≤ Real.sqrt ε := Real.sqrt_nonneg ε
  have hs1 : Real.sqrt ε ≤ 1 := Real.sqrt_le_one.mpr hε1
  have hsq : Real.sqrt ε ^ 2 ≤ Real.sqrt ε := by nlinarith
  calc Real.sqrt ε = Real.sqrt (Real.sqrt ε ^ 2) := (Real.sqrt_sq hs0).symm
    _ ≤ Real.sqrt (Real.sqrt ε) := Real.sqrt_le_sqrt hsq

/-- Single-site reference extraction error for ALL `q : Fin 4` (`≤ 50 ε^{1/4}`). -/
lemma site_ref_extraction_bound (src : Sources d) (observed : Measurements d (idealSize n))
    (hn : 2 ≤ n) {ε : ℝ} (hε : 0 ≤ ε) (hε1 : ε ≤ 1)
    (href : maxTV (correlations src observed (inputState src))
      (correlations (idealSources n) (idealMeasurements n) (inputState (idealSources n))) ≤ ε)
    (i : Fin n) (q : Fin 4) :
    wNorm1 (rhoA_i src i)
      (channelDual (refChannel observed i) (pauli q) -
        (chiralSign1 (globalSign src observed hn) q : ℂ) • refObs4 observed i q) ≤
      50 * Real.sqrt (Real.sqrt ε) := by
  have h4 := sqrt_le_fourth_root hε hε1
  have h4nn : 0 ≤ Real.sqrt (Real.sqrt ε) := Real.sqrt_nonneg _
  fin_cases q
  · -- q = 0 (I)
    change wNorm1 (rhoA_i src i)
      (channelDual (refChannel observed i) (pauli 0) -
        (chiralSign1 (globalSign src observed hn) 0 : ℂ) • refObs4 observed i 0) ≤ _
    have h0 : channelDual (refChannel observed i) (pauli 0) -
        (chiralSign1 (globalSign src observed hn) 0 : ℂ) • refObs4 observed i 0 = 0 := by
      simp [chiralSign1, refObs4, refChannel, channelDual_swap_I]
    rw [h0]
    have : wNorm1 (rhoA_i src i) 0 = 0 := by unfold wNorm1 wNorm wNormSq wInner; simp
    rw [this]; linarith
  · -- q = 1 (X)
    change wNorm1 (rhoA_i src i)
      (channelDual (refChannel observed i) (pauli 1) -
        (chiralSign1 (globalSign src observed hn) 1 : ℂ) • refObs4 observed i 1) ≤ _
    simp only [chiralSign1, show (1 : Fin 4) ≠ 3 by decide, ite_false, Complex.ofReal_one, one_smul,
      refObs4, show (1 : Fin 4) ≠ 0 by decide, refSettingOf4]
    have hswap := (swap_X_bounds src observed hε href i).1
    have ⟨_, hhat, _, _⟩ := site_direct_bounds src observed hε href i 1 (by decide)
    change wNorm1 (rhoA_i src i) (refHat observed i 1 - refObs observed i 1) ≤ 2 * Real.sqrt ε at hhat
    have hsub : channelDual (refChannel observed i) (pauli 1) - refObs observed i 1 =
        (channelDual (refChannel observed i) (pauli 1) - refHat observed i 1) +
        (refHat observed i 1 - refObs observed i 1) := by abel
    rw [hsub]
    have htri := wNorm1_add_le (rhoA_i_posSemidef src i)
      (channelDual (refChannel observed i) (pauli 1) - refHat observed i 1)
      (refHat observed i 1 - refObs observed i 1)
    linarith
  · -- q = 2 (Z)
    change wNorm1 (rhoA_i src i)
      (channelDual (refChannel observed i) (pauli 2) -
        (chiralSign1 (globalSign src observed hn) 2 : ℂ) • refObs4 observed i 2) ≤ _
    simp only [chiralSign1, show (2 : Fin 4) ≠ 3 by decide, ite_false, Complex.ofReal_one, one_smul,
      refObs4, show (2 : Fin 4) ≠ 0 by decide, refSettingOf4]
    have hZ : channelDual (refChannel observed i) (pauli 2) = refHat observed i 0 :=
      channelDual_swap_Z _ _ _ _ _ _
    rw [hZ]
    have ⟨_, hhat, _, _⟩ := site_direct_bounds src observed hε href i 2 (by decide)
    change wNorm1 (rhoA_i src i) (refHat observed i 0 - refObs observed i 0) ≤ 2 * Real.sqrt ε at hhat
    linarith
  · -- q = 3 (Y)
    change wNorm1 (rhoA_i src i)
      (channelDual (refChannel observed i) (pauli 3) -
        (chiralSign1 (globalSign src observed hn) 3 : ℂ) • refObs4 observed i 3) ≤ _
    simp only [chiralSign1, ite_true, refObs4, show (3 : Fin 4) ≠ 0 by decide, ite_false, refSettingOf4]
    let s := globalSign src observed hn
    have hY := global_chirality_Y_bound src observed hn hε href i
    have ⟨_, hhat, _, _⟩ := site_direct_bounds src observed hε href i 3 (by decide)
    change wNorm1 (rhoA_i src i) (refHat observed i 2 - refObs observed i 2) ≤ 2 * Real.sqrt ε at hhat
    have hsub : channelDual (refChannel observed i) (pauli 3) - (s : ℂ) • refObs observed i 2 =
        (channelDual (refChannel observed i) (pauli 3) - (s : ℂ) • refHat observed i 2) +
        (s : ℂ) • (refHat observed i 2 - refObs observed i 2) := by
      rw [smul_sub]; abel
    rw [hsub]
    have htri := wNorm1_add_le (rhoA_i_posSemidef src i)
      (channelDual (refChannel observed i) (pauli 3) - (s : ℂ) • refHat observed i 2)
      ((s : ℂ) • (refHat observed i 2 - refObs observed i 2))
    rw [wNorm1_smul (rhoA_i_posSemidef src i)] at htri
    have hs_norm : ‖(s : ℂ)‖ = 1 := by
      dsimp only [s, globalSign]; split_ifs <;> simp
    rw [hs_norm, one_mul] at htri
    linarith

/-- Global reference-side Pauli string extraction bound (`≤ 50 n ε^{1/4}`). -/
lemma global_ref_telescope (src : Sources d) (observed : Measurements d (idealSize n))
    (hn : 2 ≤ n) {ε : ℝ} (hε : 0 ≤ ε) (hε1 : ε ≤ 1)
    (href : maxTV (correlations src observed (inputState src))
      (correlations (idealSources n) (idealMeasurements n) (inputState (idealSources n))) ≤ ε)
    (P : Fin n → Fin 4) :
    wNorm1 (rhoA src)
      (tensorMatrices (fun i => channelDual (refChannel observed i) (pauli (P i))) -
        (chiralSign (globalSign src observed hn) P : ℂ) •
          tensorMatrices (fun i => refObs4 observed i (P i))) ≤
      50 * (n : ℝ) * Real.sqrt (Real.sqrt ε) := by
  let s := globalSign src observed hn
  have hpull : (chiralSign s P : ℂ) • tensorMatrices (fun i => refObs4 observed i (P i)) =
      tensorMatrices (fun i => (chiralSign1 s (P i) : ℂ) • refObs4 observed i (P i)) := by
    ext x y
    simp only [tensorMatrices, Matrix.smul_apply, Matrix.of_apply, smul_eq_mul, chiralSign,
      Complex.ofReal_prod, Finset.prod_mul_distrib]
  rw [hpull]
  have htel := wNorm1_tensorMatrices_telescope (rhoA_i src) (rhoA_i_posSemidef src)
    (fun i => channelDual (refChannel observed i) (pauli (P i)))
    (fun i => (chiralSign1 s (P i) : ℂ) • refObs4 observed i (P i))
    (fun i => wNorm_le_one_of_sq_le_one (fun _ : Unit => rhoA_i_posSemidef src i)
      (by simp [rhoA_i_trace]) _ (fun _ => by
        rw [(channelDual_herm _ (pauli_herm (P i))).eq]
        exact channelDual_sq_le_one _ (pauli_herm (P i))
          (pauli_one_sub_posSemidef (P i)) (pauli_one_add_posSemidef (P i))))
    (fun i => wNorm_le_one_of_sq_le_one (fun _ : Unit => rhoA_i_posSemidef src i)
      (by simp [rhoA_i_trace]) _ (fun _ => by
        have hsq : (chiralSign1 s (P i) : ℂ) * (chiralSign1 s (P i) : ℂ) = 1 := by
          exact_mod_cast chiralSign1_mul_self (globalSign_mul_self src observed hn) (P i)
        rw [Matrix.conjTranspose_smul, Complex.star_def, Complex.conj_ofReal, Matrix.smul_mul,
          Matrix.mul_smul, smul_smul, hsq, one_smul, (refObs4_herm _ _ _).eq]
        exact refObs4_sq_le_one _ _ _))
  have hsum : (∑ i : Fin n, wNorm1 (rhoA_i src i)
      (channelDual (refChannel observed i) (pauli (P i)) -
        (chiralSign1 s (P i) : ℂ) • refObs4 observed i (P i))) ≤
      50 * (n : ℝ) * Real.sqrt (Real.sqrt ε) := by
    calc (∑ i : Fin n, wNorm1 (rhoA_i src i)
          (channelDual (refChannel observed i) (pauli (P i)) -
            (chiralSign1 s (P i) : ℂ) • refObs4 observed i (P i)))
        ≤ ∑ _ : Fin n, 50 * Real.sqrt (Real.sqrt ε) :=
          Finset.sum_le_sum fun i _ => site_ref_extraction_bound src observed hn hε hε1 href i (P i)
      _ = 50 * (n : ℝ) * Real.sqrt (Real.sqrt ε) := by
          simp only [Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]; ring
  exact le_trans htel hsum

/-- Single-site bipartite bridge: `1 ⊗ E_{B_i}†(q) ≈ (pauliYSign1 q * pauliSign c q * chiralSign1 s q) • (A_{i, q} ⊗ 1)`. -/
lemma site_bob_to_ref_bound (src : Sources d) (observed : Measurements d (idealSize n))
    (hn : 2 ≤ n) {ε : ℝ} (hε : 0 ≤ ε) (hε1 : ε ≤ 1)
    (href : maxTV (correlations src observed (inputState src))
      (correlations (idealSources n) (idealMeasurements n) (inputState (idealSources n))) ≤ ε)
    (i : Fin n) (q : Fin 4) :
    let ω := sitePostState src observed i
    let s := globalSign src observed hn
    wNorm ω (fun c =>
      (1 : Square (Fin (d.a i : ℕ))) ⊗ₖ channelDual (bobChannel src observed i) (pauli q) -
      ((pauliYSign1 q * pauliSign c q * chiralSign1 s q : ℝ) : ℂ) •
        (refObs4 observed i q ⊗ₖ (1 : Square (Fin (d.b i : ℕ))))) ≤
      44 * Real.sqrt (Real.sqrt ε) := by
  intro ω s
  have hω : ∀ c, (ω c).PosSemidef := fun c => sitePostState_posSemidef src observed i c
  have hptR : ∑ c : Fin 4, partialTraceRight (ω c) = rhoA_i src i :=
    sum_sitePostState_partialTraceRight src observed i
  have hptL : ∑ c : Fin 4, partialTraceLeft (ω c) = sigmaB_i src i :=
    sum_sitePostState_partialTraceLeft src observed i
  have h4 := sqrt_le_fourth_root hε hε1
  have h4nn : 0 ≤ Real.sqrt (Real.sqrt ε) := Real.sqrt_nonneg _
  have hs_sq : s * s = 1 := globalSign_mul_self src observed hn
  fin_cases q
  · -- q = 0 (I)
    change wNorm ω (fun c =>
      (1 : Square (Fin (d.a i : ℕ))) ⊗ₖ channelDual (bobChannel src observed i) (pauli 0) -
      ((pauliYSign1 0 * pauliSign c 0 * chiralSign1 s 0 : ℝ) : ℂ) •
        (refObs4 observed i 0 ⊗ₖ (1 : Square (Fin (d.b i : ℕ))))) ≤ _
    have h0 : (fun c : Fin 4 =>
        (1 : Square (Fin (d.a i : ℕ))) ⊗ₖ channelDual (bobChannel src observed i) (pauli 0) -
        ((pauliYSign1 0 * pauliSign c 0 * chiralSign1 s 0 : ℝ) : ℂ) •
          (refObs4 observed i 0 ⊗ₖ (1 : Square (Fin (d.b i : ℕ))))) = fun _ => 0 := by
      funext c
      simp [bobChannel, channelDual_swap_I, pauliYSign1, pauliSign, chiralSign1, refObs4,
        Matrix.one_kronecker_one]
    rw [h0]
    have : wNorm ω (fun _ => 0) = 0 := by unfold wNorm wNormSq wInner; simp
    rw [this]; linarith
  · -- q = 1 (X): 1 ⊗ E_B†(X) ≈ 1 ⊗ X̂_B ≈ s_X(c) (X̂_A ⊗ 1) ≈ s_X(c) (A_X ⊗ 1)
    change wNorm ω (fun c =>
      (1 : Square (Fin (d.a i : ℕ))) ⊗ₖ channelDual (bobChannel src observed i) (pauli 1) -
      ((pauliYSign1 1 * pauliSign c 1 * chiralSign1 s 1 : ℝ) : ℂ) •
        (refObs4 observed i 1 ⊗ₖ (1 : Square (Fin (d.b i : ℕ))))) ≤ _
    have hswapB := (swap_X_bounds src observed hε href i).2
    have ⟨_, hA_d, _, hhat⟩ := site_direct_bounds src observed hε href i 1 (by decide)
    have hdecomp : (fun c : Fin 4 =>
        (1 : Square (Fin (d.a i : ℕ))) ⊗ₖ channelDual (bobChannel src observed i) (pauli 1) -
        ((pauliYSign1 1 * pauliSign c 1 * chiralSign1 s 1 : ℝ) : ℂ) •
          (refObs4 observed i 1 ⊗ₖ (1 : Square (Fin (d.b i : ℕ))))) =
        fun c =>
          ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ (channelDual (bobChannel src observed i) (pauli 1) - bobHat src observed i 1) +
            ((-pauliSign c 1 : ℝ) : ℂ) • (refHat observed i 1 ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
              ((pauliYSign1 1 * pauliSign c 1 : ℝ) : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ bobHat src observed i 1))) +
          (pauliSign c 1 : ℂ) • ((refHat observed i 1 - refObs observed i 1) ⊗ₖ (1 : Square (Fin (d.b i : ℕ)))) := by
      funext c
      have hps : (pauliSign c 1 : ℂ) * (pauliSign c 1 : ℂ) = 1 := by exact_mod_cast pauliSign_mul_self c 1
      simp only [pauliYSign1, chiralSign1, refObs4, refSettingOf4, show (1 : Fin 4) ≠ 0 by decide,
        show (1 : Fin 4) ≠ 3 by decide, ite_false, one_mul, mul_one, kronecker_sub',
        sub_kronecker', smul_sub, smul_smul, Complex.ofReal_neg, neg_mul, hps, neg_smul, one_smul]
      abel
    rw [hdecomp]
    have ht1 := wNorm_add_le hω
      (fun c => (1 : Square (Fin (d.a i : ℕ))) ⊗ₖ (channelDual (bobChannel src observed i) (pauli 1) - bobHat src observed i 1) +
        ((-pauliSign c 1 : ℝ) : ℂ) • (refHat observed i 1 ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
          ((pauliYSign1 1 * pauliSign c 1 : ℝ) : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ bobHat src observed i 1)))
      (fun c => (pauliSign c 1 : ℂ) • ((refHat observed i 1 - refObs observed i 1) ⊗ₖ (1 : Square (Fin (d.b i : ℕ)))))
    have ht2 := wNorm_add_le hω
      (fun _ => (1 : Square (Fin (d.a i : ℕ))) ⊗ₖ (channelDual (bobChannel src observed i) (pauli 1) - bobHat src observed i 1))
      (fun c => ((-pauliSign c 1 : ℝ) : ℂ) • (refHat observed i 1 ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
        ((pauliYSign1 1 * pauliSign c 1 : ℝ) : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ bobHat src observed i 1)))
    have h1 : wNorm ω (fun _ => (1 : Square (Fin (d.a i : ℕ))) ⊗ₖ
        (channelDual (bobChannel src observed i) (pauli 1) - bobHat src observed i 1)) =
        wNorm1 (sigmaB_i src i) (channelDual (bobChannel src observed i) (pauli 1) - bobHat src observed i 1) := by
      simpa [hptL] using wNorm_const_one_kronecker ω
        (channelDual (bobChannel src observed i) (pauli 1) - bobHat src observed i 1) (fun _ => 1) (fun _ => by norm_num)
    have h2 : wNorm ω (fun c => ((-pauliSign c 1 : ℝ) : ℂ) •
        (refHat observed i 1 ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
          ((pauliYSign1 1 * pauliSign c 1 : ℝ) : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ bobHat src observed i 1))) =
        wNorm ω (fun c => refHat observed i 1 ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
          ((pauliYSign1 1 * pauliSign c 1 : ℝ) : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ bobHat src observed i 1)) := by
      unfold wNorm wNormSq wInner
      apply congrArg Real.sqrt; apply congrArg Complex.re
      refine Finset.sum_congr rfl fun c _ => ?_
      have hsq : ((-pauliSign c 1 : ℝ) : ℂ) * ((-pauliSign c 1 : ℝ) : ℂ) = 1 := by
        exact_mod_cast (by rw [neg_mul_neg]; exact pauliSign_mul_self c 1)
      rw [Matrix.conjTranspose_smul, Complex.star_def, Complex.conj_ofReal, Matrix.smul_mul,
        Matrix.mul_smul, smul_smul, hsq, one_smul]
    have h3 : wNorm ω (fun c => (pauliSign c 1 : ℂ) •
        ((refHat observed i 1 - refObs observed i 1) ⊗ₖ (1 : Square (Fin (d.b i : ℕ))))) =
        wNorm1 (rhoA_i src i) (refHat observed i 1 - refObs observed i 1) := by
      simpa [hptR] using wNorm_const_kronecker_one ω (refHat observed i 1 - refObs observed i 1)
        (fun c => pauliSign c 1) (fun c => pauliSign_mul_self c 1)
    have hhat' : wNorm ω (fun c => refHat observed i 1 ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
        ((pauliYSign1 1 * pauliSign c 1 : ℝ) : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ bobHat src observed i 1)) ≤
        6 * Real.sqrt ε := by simpa [refSettingOf4, pauli3Of4] using hhat
    have hA_d' : wNorm1 (rhoA_i src i) (refHat observed i 1 - refObs observed i 1) ≤ 2 * Real.sqrt ε := by
      simpa [refSettingOf4] using hA_d
    linarith
  · -- q = 2 (Z): E_B†(Z) = Ẑ_B ≈ s_Z(c) (Ẑ_A ⊗ 1) ≈ s_Z(c) (A_Z ⊗ 1)
    change wNorm ω (fun c =>
      (1 : Square (Fin (d.a i : ℕ))) ⊗ₖ channelDual (bobChannel src observed i) (pauli 2) -
      ((pauliYSign1 2 * pauliSign c 2 * chiralSign1 s 2 : ℝ) : ℂ) •
        (refObs4 observed i 2 ⊗ₖ (1 : Square (Fin (d.b i : ℕ))))) ≤ _
    have ⟨_, hA_d, _, hhat⟩ := site_direct_bounds src observed hε href i 2 (by decide)
    have hZB : channelDual (bobChannel src observed i) (pauli 2) = bobHat src observed i 0 :=
      channelDual_swap_Z _ _ _ _ _ _
    rw [hZB]
    have hdecomp : (fun c : Fin 4 =>
        (1 : Square (Fin (d.a i : ℕ))) ⊗ₖ bobHat src observed i 0 -
        ((pauliYSign1 2 * pauliSign c 2 * chiralSign1 s 2 : ℝ) : ℂ) •
          (refObs4 observed i 2 ⊗ₖ (1 : Square (Fin (d.b i : ℕ))))) =
        fun c =>
          ((-pauliSign c 2 : ℝ) : ℂ) • (refHat observed i 0 ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
            ((pauliYSign1 2 * pauliSign c 2 : ℝ) : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ bobHat src observed i 0)) +
          (pauliSign c 2 : ℂ) • ((refHat observed i 0 - refObs observed i 0) ⊗ₖ (1 : Square (Fin (d.b i : ℕ)))) := by
      funext c
      have hps : (pauliSign c 2 : ℂ) * (pauliSign c 2 : ℂ) = 1 := by exact_mod_cast pauliSign_mul_self c 2
      simp only [pauliYSign1, chiralSign1, refObs4, refSettingOf4, show (2 : Fin 4) ≠ 0 by decide,
        show (2 : Fin 4) ≠ 3 by decide, ite_false, one_mul, mul_one,
        sub_kronecker', smul_sub, smul_smul, Complex.ofReal_neg, neg_mul, hps, neg_smul, one_smul]
      abel
    rw [hdecomp]
    have ht1 := wNorm_add_le hω
      (fun c => ((-pauliSign c 2 : ℝ) : ℂ) • (refHat observed i 0 ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
        ((pauliYSign1 2 * pauliSign c 2 : ℝ) : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ bobHat src observed i 0)))
      (fun c => (pauliSign c 2 : ℂ) • ((refHat observed i 0 - refObs observed i 0) ⊗ₖ (1 : Square (Fin (d.b i : ℕ)))))
    have h2 : wNorm ω (fun c => ((-pauliSign c 2 : ℝ) : ℂ) •
        (refHat observed i 0 ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
          ((pauliYSign1 2 * pauliSign c 2 : ℝ) : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ bobHat src observed i 0))) =
        wNorm ω (fun c => refHat observed i 0 ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
          ((pauliYSign1 2 * pauliSign c 2 : ℝ) : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ bobHat src observed i 0)) := by
      unfold wNorm wNormSq wInner
      apply congrArg Real.sqrt; apply congrArg Complex.re
      refine Finset.sum_congr rfl fun c _ => ?_
      have hsq : ((-pauliSign c 2 : ℝ) : ℂ) * ((-pauliSign c 2 : ℝ) : ℂ) = 1 := by
        exact_mod_cast (by rw [neg_mul_neg]; exact pauliSign_mul_self c 2)
      rw [Matrix.conjTranspose_smul, Complex.star_def, Complex.conj_ofReal, Matrix.smul_mul,
        Matrix.mul_smul, smul_smul, hsq, one_smul]
    have h3 : wNorm ω (fun c => (pauliSign c 2 : ℂ) •
        ((refHat observed i 0 - refObs observed i 0) ⊗ₖ (1 : Square (Fin (d.b i : ℕ))))) =
        wNorm1 (rhoA_i src i) (refHat observed i 0 - refObs observed i 0) := by
      simpa [hptR] using wNorm_const_kronecker_one ω (refHat observed i 0 - refObs observed i 0)
        (fun c => pauliSign c 2) (fun c => pauliSign_mul_self c 2)
    have hhat' : wNorm ω (fun c => refHat observed i 0 ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
        ((pauliYSign1 2 * pauliSign c 2 : ℝ) : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ bobHat src observed i 0)) ≤
        6 * Real.sqrt ε := by simpa [refSettingOf4, pauli3Of4] using hhat
    have hA_d' : wNorm1 (rhoA_i src i) (refHat observed i 0 - refObs observed i 0) ≤ 2 * Real.sqrt ε := by
      simpa [refSettingOf4] using hA_d
    linarith
  · -- q = 3 (Y): push E_B†(Y) = (I/2)(X̂_B Ẑ_B - Ẑ_B X̂_B) to -s_Y(c) E_A†(Y) ≈ -s_Y(c) s A_Y
    change wNorm ω (fun c =>
      (1 : Square (Fin (d.a i : ℕ))) ⊗ₖ channelDual (bobChannel src observed i) (pauli 3) -
      ((pauliYSign1 3 * pauliSign c 3 * chiralSign1 s 3 : ℝ) : ℂ) •
        (refObs4 observed i 3 ⊗ₖ (1 : Square (Fin (d.b i : ℕ))))) ≤ _
    have ⟨_, _, _, hhatX⟩ := site_direct_bounds src observed hε href i 1 (by decide)
    have ⟨_, _, _, hhatZ⟩ := site_direct_bounds src observed hε href i 2 (by decide)
    have hY_A := global_chirality_Y_bound src observed hn hε href i
    have ⟨_, hA_Y_d, _, _⟩ := site_direct_bounds src observed hε href i 3 (by decide)
    let XhA := refHat observed i 1; let ZhA := refHat observed i 0
    let XhB := bobHat src observed i 1; let ZhB := bobHat src observed i 0
    have hpush_pair : ∀ (U V : Square (Fin (d.a i : ℕ))) (P Q : Square (Fin (d.b i : ℕ)))
        (sU sV : Fin 4 → ℝ),
        U.IsHermitian → U * U = 1 → Q.IsHermitian → Q * Q = 1 → (∀ c, sV c * sV c = 1) →
        wNorm ω (fun c => (U * V) ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
            ((sU c * sV c : ℝ) : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ (Q * P))) ≤
          wNorm ω (fun c => V ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
            (sV c : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ Q)) +
          wNorm ω (fun c => U ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
            (sU c : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ P)) := by
      intro U V P Q sU sV hUh hU2 hQh hQ2 hsV
      have hdecomp : (fun c => (U * V) ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
            ((sU c * sV c : ℝ) : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ (Q * P))) =
          fun c =>
            (U ⊗ₖ (1 : Square (Fin (d.b i : ℕ)))) *
              (V ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) - (sV c : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ Q)) +
            ((sV c : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ Q)) *
              (U ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) - (sU c : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ P)) := by
        funext c
        rw [Matrix.mul_sub, Matrix.mul_sub, Matrix.mul_smul, Matrix.smul_mul, Matrix.mul_smul,
          Matrix.smul_mul, smul_smul, ← Matrix.mul_kronecker_mul, ← Matrix.mul_kronecker_mul,
          ← Matrix.mul_kronecker_mul, ← Matrix.mul_kronecker_mul]
        simp only [Matrix.one_mul, Matrix.mul_one, Complex.ofReal_mul]
        have hsc : (sV c : ℂ) * (sU c : ℂ) = (sU c : ℂ) * (sV c : ℂ) := mul_comm _ _
        try rw [hsc]
        abel
      rw [hdecomp]
      have ht := wNorm_add_le hω
        (fun c => (U ⊗ₖ (1 : Square (Fin (d.b i : ℕ)))) *
          (V ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) - (sV c : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ Q)))
        (fun c => ((sV c : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ Q)) *
          (U ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) - (sU c : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ P)))
      have hb1 := wNorm_mul_left_le_one hω (fun _ => U ⊗ₖ (1 : Square (Fin (d.b i : ℕ))))
        (fun c => V ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) - (sV c : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ Q))
        (fun _ => by
          rw [Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one, hUh.eq,
            ← Matrix.mul_kronecker_mul, Matrix.one_mul, hU2, Matrix.one_kronecker_one, sub_self]
          exact Matrix.PosSemidef.zero)
      have hb2 := wNorm_mul_left_le_one hω (fun c => (sV c : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ Q))
        (fun c => U ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) - (sU c : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ P))
        (fun c => by
          have hsq : (sV c : ℂ) * (sV c : ℂ) = 1 := by exact_mod_cast hsV c
          rw [Matrix.conjTranspose_smul, Complex.star_def, Complex.conj_ofReal, Matrix.smul_mul,
            Matrix.mul_smul, smul_smul, hsq, one_smul, Matrix.conjTranspose_kronecker,
            Matrix.conjTranspose_one, hQh.eq, ← Matrix.mul_kronecker_mul, Matrix.one_mul,
            hQ2, Matrix.one_kronecker_one, sub_self]
          exact Matrix.PosSemidef.zero)
      linarith
    have hhatX' : wNorm ω (fun c => XhA ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
        (pauliSign c 1 : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ XhB)) ≤ 6 * Real.sqrt ε := by
      simpa [XhA, XhB, refSettingOf4, pauli3Of4, pauliYSign1] using hhatX
    have hhatZ' : wNorm ω (fun c => ZhA ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
        (pauliSign c 2 : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ ZhB)) ≤ 6 * Real.sqrt ε := by
      simpa [ZhA, ZhB, refSettingOf4, pauli3Of4, pauliYSign1] using hhatZ
    have hXZ := hpush_pair XhA ZhA XhB ZhB (fun c => pauliSign c 1) (fun c => pauliSign c 2)
      (refHat_herm _ _ 1) (refHat_sq _ _ 1) (bobHat_herm _ _ _ 0) (bobHat_sq _ _ _ 0) (fun c => pauliSign_mul_self c 2)
    have hZX := hpush_pair ZhA XhA ZhB XhB (fun c => pauliSign c 2) (fun c => pauliSign c 1)
      (refHat_herm _ _ 0) (refHat_sq _ _ 0) (bobHat_herm _ _ _ 1) (bobHat_sq _ _ _ 1) (fun c => pauliSign_mul_self c 1)
    -- Hence ‖E_A†(Y) ⊗ 1 + pauliSign c 3 • (1 ⊗ E_B†(Y))‖_ω ≤ 12 √ε
    have hEY_bridge : wNorm ω (fun c =>
        (1 : Square (Fin (d.a i : ℕ))) ⊗ₖ channelDual (bobChannel src observed i) (pauli 3) +
        (pauliSign c 3 : ℂ) • (channelDual (refChannel observed i) (pauli 3) ⊗ₖ (1 : Square (Fin (d.b i : ℕ))))) ≤
        12 * Real.sqrt ε := by
      have hdecomp : (fun c =>
          (1 : Square (Fin (d.a i : ℕ))) ⊗ₖ channelDual (bobChannel src observed i) (pauli 3) +
          (pauliSign c 3 : ℂ) • (channelDual (refChannel observed i) (pauli 3) ⊗ₖ (1 : Square (Fin (d.b i : ℕ))))) =
          fun c => (Complex.I / 2) • ((pauliSign c 3 : ℂ) •
            (((XhA * ZhA) ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
                ((pauliSign c 1 * pauliSign c 2 : ℝ) : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ (ZhB * XhB))) -
              ((ZhA * XhA) ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
                ((pauliSign c 2 * pauliSign c 1 : ℝ) : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ (XhB * ZhB))))) := by
        funext c
        have hEA : channelDual (refChannel observed i) (pauli 3) = (Complex.I / 2) • (XhA * ZhA - ZhA * XhA) :=
          channelDual_swap_Y _ _ _ _ _ _
        have hEB : channelDual (bobChannel src observed i) (pauli 3) = (Complex.I / 2) • (XhB * ZhB - ZhB * XhB) :=
          channelDual_swap_Y _ _ _ _ _ _
        have h12 : pauliSign c 1 * pauliSign c 2 = pauliSign c 3 := pauliSign_one_mul_two c
        have h21 : pauliSign c 2 * pauliSign c 1 = pauliSign c 3 := by rw [mul_comm]; exact h12
        have hsq3 : (pauliSign c 3 : ℂ) * (pauliSign c 3 : ℂ) = 1 := by exact_mod_cast pauliSign_mul_self c 3
        rw [hEA, hEB, h12, h21]
        ext ⟨a1, b1⟩ ⟨a2, b2⟩
        simp only [Matrix.add_apply, Matrix.sub_apply, Matrix.smul_apply, Matrix.kroneckerMap_apply,
          Matrix.one_apply, smul_eq_mul]
        by_cases ha : a1 = a2 <;> by_cases hb : b1 = b2 <;> simp only [ha, hb, ite_true, ite_false,
          one_mul, mul_one, zero_mul, mul_zero, add_zero, zero_add, sub_zero, zero_sub]
        · linear_combination -(Complex.I / 2 * ((XhB * ZhB) b2 b2 - (ZhB * XhB) b2 b2)) * hsq3
        · linear_combination -(Complex.I / 2 * ((XhB * ZhB) b1 b2 - (ZhB * XhB) b1 b2)) * hsq3
        · ring
      rw [hdecomp, wNorm_smul hω]
      have hI2 : ‖Complex.I / 2‖ = 1 / 2 := by rw [norm_div, Complex.norm_I, Complex.norm_ofNat]
      rw [hI2]
      have hdrop : wNorm ω (fun c => (pauliSign c 3 : ℂ) •
          (((XhA * ZhA) ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
              ((pauliSign c 1 * pauliSign c 2 : ℝ) : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ (ZhB * XhB))) -
            ((ZhA * XhA) ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
              ((pauliSign c 2 * pauliSign c 1 : ℝ) : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ (XhB * ZhB))))) =
          wNorm ω (fun c =>
            ((XhA * ZhA) ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
              ((pauliSign c 1 * pauliSign c 2 : ℝ) : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ (ZhB * XhB))) -
            ((ZhA * XhA) ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
              ((pauliSign c 2 * pauliSign c 1 : ℝ) : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ (XhB * ZhB)))) := by
        unfold wNorm wNormSq wInner
        apply congrArg Real.sqrt; apply congrArg Complex.re
        refine Finset.sum_congr rfl fun c _ => ?_
        have hsq : (pauliSign c 3 : ℂ) * (pauliSign c 3 : ℂ) = 1 := by exact_mod_cast pauliSign_mul_self c 3
        rw [Matrix.conjTranspose_smul, Complex.star_def, Complex.conj_ofReal, Matrix.smul_mul,
          Matrix.mul_smul, smul_smul, hsq, one_smul]
      rw [hdrop]
      have htri := wNorm_sub_le hω
        (fun c => (XhA * ZhA) ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
          ((pauliSign c 1 * pauliSign c 2 : ℝ) : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ (ZhB * XhB)))
        (fun c => (ZhA * XhA) ⊗ₖ (1 : Square (Fin (d.b i : ℕ))) -
          ((pauliSign c 2 * pauliSign c 1 : ℝ) : ℂ) • ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ (XhB * ZhB)))
      linarith
    -- Now combine hEY_bridge + hY_A + hA_Y_d
    have hdecomp_fin : (fun c : Fin 4 =>
        (1 : Square (Fin (d.a i : ℕ))) ⊗ₖ channelDual (bobChannel src observed i) (pauli 3) -
        ((pauliYSign1 3 * pauliSign c 3 * chiralSign1 s 3 : ℝ) : ℂ) •
          (refObs4 observed i 3 ⊗ₖ (1 : Square (Fin (d.b i : ℕ))))) =
        fun c =>
          (((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ channelDual (bobChannel src observed i) (pauli 3) +
              (pauliSign c 3 : ℂ) • (channelDual (refChannel observed i) (pauli 3) ⊗ₖ (1 : Square (Fin (d.b i : ℕ))))) -
            (pauliSign c 3 : ℂ) • ((channelDual (refChannel observed i) (pauli 3) - (s : ℂ) • refHat observed i 2) ⊗ₖ
              (1 : Square (Fin (d.b i : ℕ))))) -
          ((pauliSign c 3 * s : ℝ) : ℂ) • ((refHat observed i 2 - refObs observed i 2) ⊗ₖ (1 : Square (Fin (d.b i : ℕ)))) := by
      funext c
      simp only [pauliYSign1, chiralSign1, refObs4, refSettingOf4, show (3 : Fin 4) ≠ 0 by decide,
        ite_true, ite_false, sub_kronecker', Matrix.smul_kronecker, smul_sub, smul_smul,
        Complex.ofReal_mul, Complex.ofReal_neg, Complex.ofReal_one, neg_mul, one_mul, neg_smul]
      abel
    rw [hdecomp_fin]
    have ht1 := wNorm_sub_le hω
      (fun c => ((1 : Square (Fin (d.a i : ℕ))) ⊗ₖ channelDual (bobChannel src observed i) (pauli 3) +
        (pauliSign c 3 : ℂ) • (channelDual (refChannel observed i) (pauli 3) ⊗ₖ (1 : Square (Fin (d.b i : ℕ))))) -
        (pauliSign c 3 : ℂ) • ((channelDual (refChannel observed i) (pauli 3) - (s : ℂ) • refHat observed i 2) ⊗ₖ
          (1 : Square (Fin (d.b i : ℕ)))))
      (fun c => ((pauliSign c 3 * s : ℝ) : ℂ) • ((refHat observed i 2 - refObs observed i 2) ⊗ₖ (1 : Square (Fin (d.b i : ℕ)))))
    have ht2 := wNorm_sub_le hω
      (fun c => (1 : Square (Fin (d.a i : ℕ))) ⊗ₖ channelDual (bobChannel src observed i) (pauli 3) +
        (pauliSign c 3 : ℂ) • (channelDual (refChannel observed i) (pauli 3) ⊗ₖ (1 : Square (Fin (d.b i : ℕ)))))
      (fun c => (pauliSign c 3 : ℂ) • ((channelDual (refChannel observed i) (pauli 3) - (s : ℂ) • refHat observed i 2) ⊗ₖ
        (1 : Square (Fin (d.b i : ℕ)))))
    have heq1 : wNorm ω (fun c => (pauliSign c 3 : ℂ) •
        ((channelDual (refChannel observed i) (pauli 3) - (s : ℂ) • refHat observed i 2) ⊗ₖ
          (1 : Square (Fin (d.b i : ℕ))))) =
        wNorm1 (rhoA_i src i) (channelDual (refChannel observed i) (pauli 3) - (s : ℂ) • refHat observed i 2) := by
      simpa [hptR] using wNorm_const_kronecker_one ω
        (channelDual (refChannel observed i) (pauli 3) - (s : ℂ) • refHat observed i 2)
        (fun c => pauliSign c 3) (fun c => pauliSign_mul_self c 3)
    have heq2 : wNorm ω (fun c => ((pauliSign c 3 * s : ℝ) : ℂ) •
        ((refHat observed i 2 - refObs observed i 2) ⊗ₖ (1 : Square (Fin (d.b i : ℕ))))) =
        wNorm1 (rhoA_i src i) (refHat observed i 2 - refObs observed i 2) := by
      simpa [hptR] using wNorm_const_kronecker_one ω (refHat observed i 2 - refObs observed i 2)
        (fun c => pauliSign c 3 * s) (fun c => by
          calc (pauliSign c 3 * s) * (pauliSign c 3 * s)
              = (pauliSign c 3 * pauliSign c 3) * (s * s) := by ring
            _ = 1 := by rw [pauliSign_mul_self, hs_sq, mul_one])
    have hA_Y_d' : wNorm1 (rhoA_i src i) (refHat observed i 2 - refObs observed i 2) ≤ 2 * Real.sqrt ε := by
      simpa [refSettingOf4] using hA_Y_d
    linarith

/-- Global joint-receiver Pauli string extraction bound (`≤ (44 n + 2) ε^{1/4}`). -/
lemma global_bob_telescope (src : Sources d) (observed : Measurements d (idealSize n))
    (hn : 2 ≤ n) {ε : ℝ} (hε : 0 ≤ ε) (hε1 : ε ≤ 1)
    (href : maxTV (correlations src observed (inputState src))
      (correlations (idealSources n) (idealMeasurements n) (inputState (idealSources n))) ≤ ε)
    (Q : Fin n → Fin 4) :
    wNorm1 (sigmaB src)
      (tensorMatrices (fun i => channelDual (bobChannel src observed i) (pauli (Q i))) -
        (chiralSign (globalSign src observed hn) Q : ℂ) • fullBobObs observed Q) ≤
      (44 * (n : ℝ) + 2) * Real.sqrt (Real.sqrt ε) := by
  let s := globalSign src observed hn
  have hs_sq : s * s = 1 := globalSign_mul_self src observed hn
  let Ω : (Fin n → Fin 4) → Square (Register d.a × Register d.b) :=
    fun c => postState src observed (inputState src) c
  have hΩ : ∀ c, (Ω c).PosSemidef := fun c => postState_posSemidef src observed (inputState_posSemidef src) c
  have hΩ_tr : ∑ c : Fin n → Fin 4, (Ω c).trace.re = 1 := by
    rw [← Complex.re_sum, sum_postState_trace src observed (inputState_trace src)]; simp
  have hptL : ∑ c : Fin n → Fin 4, partialTraceLeft (Ω c) = sigmaB src :=
    sum_postState_partialTraceLeft src observed (inputState_trace src)
  let B_Q : Square (Register d.b) :=
    tensorMatrices (fun i => channelDual (bobChannel src observed i) (pauli (Q i)))
  let A_Q : Square (Register d.a) := tensorMatrices (fun i => refObs4 observed i (Q i))
  let sgn : (Fin n → Fin 4) → ℝ := fun c =>
    ∏ i : Fin n, pauliYSign1 (Q i) * pauliSign (c i) (Q i) * chiralSign1 s (Q i)
  have hsgn_sq : ∀ c, sgn c * sgn c = 1 := fun c => by
    dsimp only [sgn]
    rw [← Finset.prod_mul_distrib]
    refine Finset.prod_eq_one fun i _ => ?_
    have h1 : pauliYSign1 (Q i) * pauliYSign1 (Q i) = 1 := by simpa [sq] using pauliYSign1_sq (Q i)
    have h2 : pauliSign (c i) (Q i) * pauliSign (c i) (Q i) = 1 := pauliSign_mul_self (c i) (Q i)
    have h3 : chiralSign1 s (Q i) * chiralSign1 s (Q i) = 1 := chiralSign1_mul_self hs_sq (Q i)
    calc (pauliYSign1 (Q i) * pauliSign (c i) (Q i) * chiralSign1 s (Q i)) *
        (pauliYSign1 (Q i) * pauliSign (c i) (Q i) * chiralSign1 s (Q i))
        = (pauliYSign1 (Q i) * pauliYSign1 (Q i)) * (pauliSign (c i) (Q i) * pauliSign (c i) (Q i)) *
            (chiralSign1 s (Q i) * chiralSign1 s (Q i)) := by ring
      _ = 1 := by rw [h1, h2, h3]; ring
  -- Step 1: n-site product telescope on Ω: ‖1 ⊗ B_Q - sgn(c) (A_Q ⊗ 1)‖_Ω ≤ 44 n ε^{1/4}
  have hstep1 : wNorm Ω (fun c => (1 : Square (Register d.a)) ⊗ₖ B_Q -
      (sgn c : ℂ) • (A_Q ⊗ₖ (1 : Square (Register d.b)))) ≤
      44 * (n : ℝ) * Real.sqrt (Real.sqrt ε) := by
    let ω : (i : Fin n) → Fin 4 → Square (Fin (d.a i : ℕ) × Fin (d.b i : ℕ)) :=
      fun i ci => sitePostState src observed i ci
    let F : (i : Fin n) → Fin 4 → Square (Fin (d.a i : ℕ) × Fin (d.b i : ℕ)) :=
      fun i _ => (1 : Square (Fin (d.a i : ℕ))) ⊗ₖ channelDual (bobChannel src observed i) (pauli (Q i))
    let G : (i : Fin n) → Fin 4 → Square (Fin (d.a i : ℕ) × Fin (d.b i : ℕ)) :=
      fun i ci => ((pauliYSign1 (Q i) * pauliSign ci (Q i) * chiralSign1 s (Q i) : ℝ) : ℂ) •
        (refObs4 observed i (Q i) ⊗ₖ (1 : Square (Fin (d.b i : ℕ))))
    have hΩ_eq : Ω = fun c => tensorBipartite (fun i => ω i (c i)) := by
      funext c; exact postState_inputState src observed c
    have hF_eq : (fun c : Fin n → Fin 4 => tensorBipartite (fun i => F i (c i))) =
        fun _ => (1 : Square (Register d.a)) ⊗ₖ B_Q := by
      funext c; dsimp only [F, B_Q]
      rw [tensorBipartite_kronecker, tensorMatrices_one]
    have hG_eq : (fun c : Fin n → Fin 4 => tensorBipartite (fun i => G i (c i))) =
        fun c => (sgn c : ℂ) • (A_Q ⊗ₖ (1 : Square (Register d.b))) := by
      funext c; ext ⟨a, b⟩ ⟨a', b'⟩
      simp only [G, sgn, A_Q, tensorBipartite, tensorMatrices, Matrix.smul_apply, Matrix.of_apply,
        Matrix.kroneckerMap_apply, Matrix.one_apply, smul_eq_mul, Complex.ofReal_prod,
        Complex.ofReal_mul, Finset.prod_mul_distrib]
      congr 1
      by_cases hb : b = b'
      · subst hb; simp
      · have ⟨i, hi⟩ : ∃ i, b i ≠ b' i := by
          by_contra hall; exact hb (funext fun i => Classical.byContradiction fun h => hall ⟨i, h⟩)
        have h0 : ∏ j : Fin n, (if b j = b' j then (1 : ℂ) else 0) = 0 :=
          Finset.prod_eq_zero (Finset.mem_univ i) (by simp [hi])
        simp only [hb, ite_false, h0, mul_zero]
    have hFG_eq : (fun c => (1 : Square (Register d.a)) ⊗ₖ B_Q -
          (sgn c : ℂ) • (A_Q ⊗ₖ (1 : Square (Register d.b)))) =
        fun c => tensorBipartite (fun i => F i (c i)) - tensorBipartite (fun i => G i (c i)) :=
      funext fun c => by rw [congrFun hF_eq.symm c, congrFun hG_eq.symm c]
    rw [hΩ_eq, hFG_eq]
    have htel := wNorm_tensorBipartite_telescope ω (fun i ci => sitePostState_posSemidef src observed i ci)
      F G
      (fun i => wNorm_le_one_of_sq_le_one (fun ci => sitePostState_posSemidef src observed i ci)
        (by rw [← Complex.re_sum, sum_sitePostState_trace]; simp) (F i)
        (fun _ => by
          dsimp only [F]
          rw [Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one,
            (channelDual_herm _ (pauli_herm (Q i))).eq, ← Matrix.mul_kronecker_mul, Matrix.one_mul,
            ← Matrix.one_kronecker_one, ← kronecker_sub']
          exact Matrix.PosSemidef.one.kronecker (channelDual_sq_le_one _ (pauli_herm (Q i))
            (pauli_one_sub_posSemidef (Q i)) (pauli_one_add_posSemidef (Q i)))))
      (fun i => wNorm_le_one_of_sq_le_one (fun ci => sitePostState_posSemidef src observed i ci)
        (by rw [← Complex.re_sum, sum_sitePostState_trace]; simp) (G i)
        (fun ci => by
          dsimp only [G]
          have h1 : pauliYSign1 (Q i) * pauliYSign1 (Q i) = 1 := by simpa [sq] using pauliYSign1_sq (Q i)
          have h2 : pauliSign ci (Q i) * pauliSign ci (Q i) = 1 := pauliSign_mul_self ci (Q i)
          have h3 : chiralSign1 s (Q i) * chiralSign1 s (Q i) = 1 := chiralSign1_mul_self hs_sq (Q i)
          have hsc : ((pauliYSign1 (Q i) * pauliSign ci (Q i) * chiralSign1 s (Q i) : ℝ) : ℂ) *
              ((pauliYSign1 (Q i) * pauliSign ci (Q i) * chiralSign1 s (Q i) : ℝ) : ℂ) = 1 := by
            exact_mod_cast (by
              calc (pauliYSign1 (Q i) * pauliSign ci (Q i) * chiralSign1 s (Q i)) *
                  (pauliYSign1 (Q i) * pauliSign ci (Q i) * chiralSign1 s (Q i))
                  = (pauliYSign1 (Q i) * pauliYSign1 (Q i)) * (pauliSign ci (Q i) * pauliSign ci (Q i)) *
                      (chiralSign1 s (Q i) * chiralSign1 s (Q i)) := by ring
                _ = 1 := by rw [h1, h2, h3]; ring)
          rw [Matrix.conjTranspose_smul, Complex.star_def, Complex.conj_ofReal, Matrix.smul_mul,
            Matrix.mul_smul, smul_smul, hsc, one_smul, Matrix.conjTranspose_kronecker,
            Matrix.conjTranspose_one, (refObs4_herm _ _ _).eq, ← Matrix.mul_kronecker_mul,
            Matrix.one_mul, ← Matrix.one_kronecker_one, ← sub_kronecker']
          exact (refObs4_sq_le_one _ _ _).kronecker Matrix.PosSemidef.one))
    have hsum : (∑ i : Fin n, wNorm (ω i) (fun ci => F i ci - G i ci)) ≤
        44 * (n : ℝ) * Real.sqrt (Real.sqrt ε) := by
      calc (∑ i : Fin n, wNorm (ω i) (fun ci => F i ci - G i ci))
          ≤ ∑ _ : Fin n, 44 * Real.sqrt (Real.sqrt ε) :=
            Finset.sum_le_sum fun i _ => site_bob_to_ref_bound src observed hn hε hε1 href i (Q i)
        _ = 44 * (n : ℝ) * Real.sqrt (Real.sqrt ε) := by
            simp only [Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]; ring
    exact le_trans htel hsum
  -- Step 2: Direct full product-Pauli correlation on Ω:
  -- ‖sgn(c) (A_Q ⊗ 1) - chiralSign s Q • (1 ⊗ fullBobObs Q)‖_Ω ≤ 2 √ε
  have hstep2 : wNorm Ω (fun c => (sgn c : ℂ) • (A_Q ⊗ₖ (1 : Square (Register d.b))) -
      (chiralSign s Q : ℂ) • ((1 : Square (Register d.a)) ⊗ₖ fullBobObs observed Q)) ≤
      2 * Real.sqrt ε := by
    let ρ_id : Square (Qubits n × Qubits n) := inputState (idealSources n)
    have hideal := ideal_pauli_correlation ρ_id Q Q
    have hideal_val : ((pauliString Q ⊗ₖ pauliString Q) * ρ_id).trace.re =
        ∏ i : Fin n, pauliYSign1 (Q i) := by
      have hinp : ρ_id = tensorBipartite (fun _ : Fin n => qubitPair.matrix) := rfl
      rw [hinp]; unfold pauliString
      rw [tensorBipartite_mul_kronecker]
      have hfac : ∀ i : Fin n, ((pauli (Q i) ⊗ₖ pauli (Q i)) * qubitPair.matrix).trace =
          (pauliYSign1 (Q i) : ℂ) := by
        intro i
        rw [trace_pauli_bell, pauli_transpose, Matrix.smul_mul, pauli_sq, Matrix.trace_smul, smul_eq_mul]
        have htr1 : (1 : Square Qubit).trace = 2 := by simp [Matrix.trace, Qubit]
        rw [htr1]; ring
      simp_rw [hfac, ← Complex.ofReal_prod, Complex.ofReal_re]
    rw [hideal_val] at hideal
    let fQ : (i : Fin n) → Fin 2 → ℝ := fun i a => if Q i = 0 then (1 : ℝ) else signBit a
    let sQ : (Fin n → Fin 4) → ℝ := fun c => ∏ i, pauliSign (c i) (Q i)
    let gQ : Fin (2 ^ n) → ℝ := fun b => ∏ i, if Q i = 0 then (1 : ℝ) else signBit ((qubitsEquiv n).symm b i)
    have hphys_eq :
        (∑ o : Outcomes n (idealSize n),
          ((∏ i, fQ i (o.1 i)) * sQ o.2.1 * gQ o.2.2) *
            correlations src observed (inputState src)
              (fun i => refSettingOf4 (Q i), fun _ => 0, prodSetting (fun i => pauli3Of4 (Q i))) o) =
        ∑ c : Fin n → Fin 4, (∏ i, pauliSign (c i) (Q i)) *
          ((A_Q ⊗ₖ fullBobObs observed Q) * Ω c).trace.re := by
      rw [weighted_correlation_eq_postState src observed (inputState src)
        (fun i => refSettingOf4 (Q i)) (prodSetting (fun i => pauli3Of4 (Q i))) fQ sQ gQ]
      have hA_eq : tensorMatrices (fun i => povmObs (observed.reference i (refSettingOf4 (Q i))) (fQ i)) = A_Q := by
        congr 1; funext i; exact (refObs4_eq_povmObs observed i (Q i)).symm
      rw [hA_eq]
      rfl
    have hw_abs : ∀ o : Outcomes n (idealSize n),
        |(∏ i, fQ i (o.1 i)) * sQ o.2.1 * gQ o.2.2| ≤ 1 := by
      intro o
      rw [abs_mul, abs_mul, Finset.abs_prod, Finset.abs_prod, Finset.abs_prod]
      have h1 : ∏ i : Fin n, |fQ i (o.1 i)| = 1 :=
        Finset.prod_eq_one fun i _ => by
          dsimp only [fQ]
          by_cases hq : Q i = 0
          · simp [hq]
          · simp only [hq, ite_false]
            change |if (o.1 i : Fin 2) = 0 then (1 : ℝ) else -1| = 1; split_ifs <;> norm_num
      have h2 : ∏ i : Fin n, |pauliSign (o.2.1 i) (Q i)| = 1 :=
        Finset.prod_eq_one fun i _ => by
          have h := pauliSign_mul_self (o.2.1 i) (Q i)
          have hsq : |pauliSign (o.2.1 i) (Q i)| ^ 2 = 1 := by rw [sq_abs, pow_two, h]
          nlinarith [abs_nonneg (pauliSign (o.2.1 i) (Q i))]
      have h3 : ∏ i : Fin n, |if Q i = 0 then (1 : ℝ) else signBit ((qubitsEquiv n).symm o.2.2 i)| = 1 :=
        Finset.prod_eq_one fun i _ => by
          by_cases hq : Q i = 0
          · simp [hq]
          · simp only [hq, ite_false]
            generalize h : (qubitsEquiv n).symm o.2.2 i = bit; fin_cases bit <;> simp [signBit]
      rw [h1, h2, h3]; norm_num
    have htv := abs_weighted_correlation_sub_le
      (correlations src observed (inputState src))
      (correlations (idealSources n) (idealMeasurements n) (inputState (idealSources n)))
      (fun i => refSettingOf4 (Q i), fun _ => 0, prodSetting (fun i => pauli3Of4 (Q i)))
      (fun o => (∏ i, fQ i (o.1 i)) * sQ o.2.1 * gQ o.2.2)
      hw_abs
    rw [hphys_eq] at htv
    change |(∑ c, (∏ i, pauliSign (c i) (Q i)) * ((A_Q ⊗ₖ fullBobObs observed Q) * Ω c).trace.re) -
        (∑ o : Outcomes n (idealSize n),
          ((∏ i, if Q i = 0 then (1 : ℝ) else signBit (o.1 i)) *
            (∏ i, pauliSign (o.2.1 i) (Q i)) *
            (∏ i, if Q i = 0 then (1 : ℝ) else signBit ((qubitsEquiv n).symm o.2.2 i))) *
            correlations (idealSources n) (idealMeasurements n) ρ_id
              (fun i => refSettingOf4 (Q i), fun _ => 0, prodSetting (fun i => pauli3Of4 (Q i))) o)| ≤ _ at htv
    rw [hideal] at htv
    -- Compute inner product of sgn(c) (A_Q ⊗ 1) and chiralSign s Q • (1 ⊗ fullBobObs Q)
    have hAQ_h : A_Q.IsHermitian := by
      dsimp only [A_Q]; rw [Matrix.IsHermitian, tensorMatrices_conjTranspose]
      congr 1; funext i; exact (refObs4_herm observed i (Q i)).eq
    have hAQ_sq : (1 - A_Q * A_Q).PosSemidef :=
      tensorMatrices_sq_le_one _ (fun j => refObs4_herm observed j _)
        (fun j => refObs4_sq_le_one observed j _)
    have hwin_eq : (wInner Ω
        (fun c => (sgn c : ℂ) • (A_Q ⊗ₖ (1 : Square (Register d.b))))
        (fun _ => (chiralSign s Q : ℂ) • ((1 : Square (Register d.a)) ⊗ₖ fullBobObs observed Q))).re =
        (∏ i : Fin n, pauliYSign1 (Q i)) *
          ∑ c : Fin n → Fin 4, (∏ i, pauliSign (c i) (Q i)) *
            ((A_Q ⊗ₖ fullBobObs observed Q) * Ω c).trace.re := by
      unfold wInner
      rw [Complex.re_sum, Finset.mul_sum]
      refine Finset.sum_congr rfl fun c _ => ?_
      have hsc_prod : sgn c * chiralSign s Q =
          (∏ i : Fin n, pauliYSign1 (Q i)) * (∏ i : Fin n, pauliSign (c i) (Q i)) := by
        dsimp only [sgn, chiralSign]
        rw [Finset.prod_mul_distrib, Finset.prod_mul_distrib, mul_assoc]
        have hch : (∏ i : Fin n, chiralSign1 s (Q i)) * (∏ i : Fin n, chiralSign1 s (Q i)) = 1 :=
          chiralSign_mul_self hs_sq Q
        rw [hch, mul_one]
      rw [Matrix.conjTranspose_smul, Complex.star_def, Complex.conj_ofReal, Matrix.conjTranspose_kronecker,
        Matrix.conjTranspose_one, hAQ_h.eq, Matrix.smul_mul, Matrix.mul_smul, smul_smul,
        ← Matrix.mul_kronecker_mul, Matrix.mul_one, Matrix.one_mul, Matrix.smul_mul,
        Matrix.trace_smul, smul_eq_mul, ← Complex.ofReal_mul, hsc_prod, Complex.mul_re,
        Complex.ofReal_re, Complex.ofReal_im, zero_mul, sub_zero]
      ring
    have hY_sq : (∏ i : Fin n, pauliYSign1 (Q i)) * (∏ i : Fin n, pauliYSign1 (Q i)) = 1 := by
      rw [← Finset.prod_mul_distrib]
      exact Finset.prod_eq_one fun i _ => by simpa [sq] using pauliYSign1_sq (Q i)
    have hY_abs : |∏ i : Fin n, pauliYSign1 (Q i)| = 1 := by
      have hsq : |∏ i : Fin n, pauliYSign1 (Q i)| ^ 2 = 1 := by rw [sq_abs, sq, hY_sq]
      nlinarith [abs_nonneg (∏ i : Fin n, pauliYSign1 (Q i))]
    have hcorr_ge : 1 - 2 * ε ≤ (wInner Ω
        (fun c => (sgn c : ℂ) • (A_Q ⊗ₖ (1 : Square (Register d.b))))
        (fun _ => (chiralSign s Q : ℂ) • ((1 : Square (Register d.a)) ⊗ₖ fullBobObs observed Q))).re := by
      rw [hwin_eq]
      have hmul : |(∏ i : Fin n, pauliYSign1 (Q i)) *
          ((∑ c, (∏ i, pauliSign (c i) (Q i)) * ((A_Q ⊗ₖ fullBobObs observed Q) * Ω c).trace.re) -
            ∏ i : Fin n, pauliYSign1 (Q i))| ≤ 2 * ε := by
        rw [abs_mul, hY_abs, one_mul]; linarith
      rw [mul_sub, hY_sq] at hmul
      linarith [(abs_le.mp hmul).1]
    have hch_sq : (chiralSign s Q : ℂ) * (chiralSign s Q : ℂ) = 1 := by
      exact_mod_cast chiralSign_mul_self hs_sq Q
    have hsub := wNorm_sub_sq_le_of_corr hΩ hΩ_tr
      (fun c => (sgn c : ℂ) • (A_Q ⊗ₖ (1 : Square (Register d.b))))
      (fun _ => (chiralSign s Q : ℂ) • ((1 : Square (Register d.a)) ⊗ₖ fullBobObs observed Q))
      (fun c => by rw [Matrix.IsHermitian, Matrix.conjTranspose_smul, Complex.star_def, Complex.conj_ofReal, Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one, hAQ_h.eq])
      (fun _ => by rw [Matrix.IsHermitian, Matrix.conjTranspose_smul, Complex.star_def, Complex.conj_ofReal, Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one, (fullBobObs_herm observed Q).eq])
      (fun c => by
        have hsq : (sgn c : ℂ) * (sgn c : ℂ) = 1 := by exact_mod_cast hsgn_sq c
        rw [Matrix.smul_mul, Matrix.mul_smul, smul_smul, hsq, one_smul,
          ← Matrix.mul_kronecker_mul, Matrix.one_mul, ← Matrix.one_kronecker_one, ← sub_kronecker']
        exact hAQ_sq.kronecker Matrix.PosSemidef.one)
      (fun _ => by
        rw [Matrix.smul_mul, Matrix.mul_smul, smul_smul, hch_sq, one_smul,
          ← Matrix.mul_kronecker_mul, Matrix.one_mul, ← Matrix.one_kronecker_one, ← kronecker_sub']
        exact Matrix.PosSemidef.one.kronecker (fullBobObs_sq_le_one observed Q))
    have hsqrt4 : Real.sqrt (4 * ε) = 2 * Real.sqrt ε := by
      rw [Real.sqrt_mul (by norm_num : (0 : ℝ) ≤ 4)]
      have : Real.sqrt 4 = 2 := by rw [show (4 : ℝ) = 2 ^ 2 by norm_num, Real.sqrt_sq (by norm_num)]
      rw [this]
    rw [← hsqrt4]; exact Real.sqrt_le_sqrt (by linarith [hsub.1])
  -- Step 3: Triangle inequality on Ω and collapse left marginal to sigmaB src
  have hL : wNorm1 (sigmaB src) (B_Q - (chiralSign s Q : ℂ) • fullBobObs observed Q) =
      wNorm Ω (fun _ => (1 : Square (Register d.a)) ⊗ₖ (B_Q - (chiralSign s Q : ℂ) • fullBobObs observed Q)) := by
    simpa [hptL] using (wNorm_const_one_kronecker Ω (B_Q - (chiralSign s Q : ℂ) • fullBobObs observed Q)
      (fun _ => 1) (fun _ => by norm_num)).symm
  rw [hL]
  have hdecomp : (fun _ : Fin n → Fin 4 =>
      (1 : Square (Register d.a)) ⊗ₖ (B_Q - (chiralSign s Q : ℂ) • fullBobObs observed Q)) =
      fun c =>
        ((1 : Square (Register d.a)) ⊗ₖ B_Q - (sgn c : ℂ) • (A_Q ⊗ₖ (1 : Square (Register d.b)))) +
        ((sgn c : ℂ) • (A_Q ⊗ₖ (1 : Square (Register d.b))) -
          (chiralSign s Q : ℂ) • ((1 : Square (Register d.a)) ⊗ₖ fullBobObs observed Q)) := by
    funext c
    rw [kronecker_sub', kronecker_smul_right']; abel
  rw [hdecomp]
  have htri := wNorm_add_le hΩ
    (fun c => (1 : Square (Register d.a)) ⊗ₖ B_Q - (sgn c : ℂ) • (A_Q ⊗ₖ (1 : Square (Register d.b))))
    (fun c => (sgn c : ℂ) • (A_Q ⊗ₖ (1 : Square (Register d.b))) -
      (chiralSign s Q : ℂ) • ((1 : Square (Register d.a)) ⊗ₖ fullBobObs observed Q))
  have h4 := sqrt_le_fourth_root hε hε1
  linarith

end GlobalTelescopes

end

end PC002924

/-! ============================================================================
    Module: MainProof.lean
    ============================================================================ -/

namespace PC002924

/-- Explicit elementary uniform error modulus `threshold n k = 12 * n + 36 + 3 * k`. -/
def thresholdFn (n k : ℕ) : ℕ :=
  12 * n + 36 + 3 * k

lemma computable₂_thresholdFn : Computable₂ thresholdFn := by
  have hp : Primrec₂ thresholdFn := by
    unfold thresholdFn
    refine Primrec.nat_add.comp
      (Primrec.nat_add.comp (Primrec.nat_mul.comp (Primrec.const 12) Primrec.fst) (Primrec.const 36))
      (Primrec.nat_mul.comp (Primrec.const 3) Primrec.snd)
  exact hp.to_comp

noncomputable section

/-! ### Section 1: Elementary Inequalities for `dyadic` and `thresholdFn` -/

lemma le_fourth_root_of_unit {ε : ℝ} (hε : 0 ≤ ε) (hε1 : ε ≤ 1) :
    ε ≤ Real.sqrt (Real.sqrt ε) := by
  have hsq : ε ≤ Real.sqrt ε := by
    calc
      ε = Real.sqrt (ε ^ 2) := (Real.sqrt_sq hε).symm
      _ ≤ Real.sqrt ε := Real.sqrt_le_sqrt (by nlinarith)
  exact le_trans hsq (sqrt_le_fourth_root hε hε1)

lemma dyadic_nonneg (m : ℕ) : 0 ≤ dyadic m := by
  unfold dyadic; positivity

lemma dyadic_le_one (m : ℕ) : dyadic m ≤ 1 := by
  unfold dyadic
  exact pow_le_one₀ (by norm_num) (by norm_num)

lemma fourth_root_dyadic_threshold (n k : ℕ) :
    Real.sqrt (Real.sqrt (dyadic (thresholdFn n k + k))) =
      ((1 / 2 : ℝ) ^ (3 * n + 9)) * dyadic k := by
  unfold dyadic thresholdFn
  have hexp : 12 * n + 36 + 3 * k + k = (3 * n + 9 + k) + (3 * n + 9 + k) +
      ((3 * n + 9 + k) + (3 * n + 9 + k)) := by omega
  set a : ℝ := (1 / 2 : ℝ) ^ (3 * n + 9 + k)
  have ha0 : 0 ≤ a := by positivity
  have h4 : (1 / 2 : ℝ) ^ (12 * n + 36 + 3 * k + k) = (a ^ 2) ^ 2 := by
    rw [hexp, pow_add, pow_add, pow_add]
    dsimp only [a]; ring
  rw [h4, Real.sqrt_sq (sq_nonneg a), Real.sqrt_sq ha0]
  dsimp only [a]
  rw [pow_add]

lemma nat_coeff_le_two_pow (n : ℕ) :
    2 * (4 : ℝ) ^ n * (94 * (n : ℝ) + 4) + 156 * (n : ℝ) ≤ (2 : ℝ) ^ (3 * n + 9) := by
  have hn_le : (n : ℝ) ≤ (2 : ℝ) ^ n := by
    exact_mod_cast Nat.le_of_lt (Nat.lt_two_pow_self (n := n))
  have h1_le : (1 : ℝ) ≤ (2 : ℝ) ^ n := by
    exact_mod_cast Nat.one_le_two_pow
  have h4_eq : (4 : ℝ) ^ n = (2 : ℝ) ^ (2 * n) := by
    rw [pow_mul]; norm_num
  have hpow3 : (2 : ℝ) ^ (2 * n) * (2 : ℝ) ^ n = (2 : ℝ) ^ (3 * n) := by
    rw [← pow_add]; congr 1; omega
  have h2n_le_3n : (2 : ℝ) ^ n ≤ (2 : ℝ) ^ (3 * n) := by
    have hle : n ≤ 3 * n := by omega
    exact pow_le_pow_right₀ (by norm_num : (1 : ℝ) ≤ 2) hle
  have hpow_split : (2 : ℝ) ^ (3 * n + 9) = 512 * (2 : ℝ) ^ (3 * n) := by
    rw [pow_add]; norm_num; ring
  rw [h4_eq, hpow_split]
  have h1 : 2 * (2 : ℝ) ^ (2 * n) * (94 * (n : ℝ) + 4) ≤ 196 * (2 : ℝ) ^ (3 * n) := by
    have hinner : 94 * (n : ℝ) + 4 ≤ 98 * (2 : ℝ) ^ n := by linarith
    have hmul : 2 * (2 : ℝ) ^ (2 * n) * (94 * (n : ℝ) + 4) ≤
        2 * (2 : ℝ) ^ (2 * n) * (98 * (2 : ℝ) ^ n) :=
      mul_le_mul_of_nonneg_left hinner (by positivity)
    linarith [hpow3]
  have h2 : 156 * (n : ℝ) ≤ 156 * (2 : ℝ) ^ (3 * n) := by linarith
  have h3n_pos : (0 : ℝ) ≤ (2 : ℝ) ^ (3 * n) := by positivity
  linarith

lemma bound_times_fourth_root_le_dyadic (n k : ℕ) :
    (2 * (4 : ℝ) ^ n * (94 * (n : ℝ) + 4) + 156 * (n : ℝ)) *
      Real.sqrt (Real.sqrt (dyadic (thresholdFn n k + k))) ≤ dyadic k := by
  rw [fourth_root_dyadic_threshold]
  have hcancel : (2 : ℝ) ^ (3 * n + 9) * ((1 / 2 : ℝ) ^ (3 * n + 9)) = 1 := by
    rw [← mul_pow]; norm_num
  have hmul := mul_le_mul_of_nonneg_right (nat_coeff_le_two_pow n)
    (mul_nonneg (show 0 ≤ (1 / 2 : ℝ) ^ (3 * n + 9) by positivity) (dyadic_nonneg k))
  calc
    (2 * (4 : ℝ) ^ n * (94 * (n : ℝ) + 4) + 156 * (n : ℝ)) *
        ((1 / 2 : ℝ) ^ (3 * n + 9) * dyadic k)
      ≤ (2 : ℝ) ^ (3 * n + 9) * ((1 / 2 : ℝ) ^ (3 * n + 9) * dyadic k) := hmul
    _ = ((2 : ℝ) ^ (3 * n + 9) * (1 / 2 : ℝ) ^ (3 * n + 9)) * dyadic k := by ring
    _ = dyadic k := by rw [hcancel, one_mul]

/-! ### Section 2: Encoding Trace-Distance Bound -/

section MainReduction

variable {n : ℕ} {d : Dimensions n}

lemma traceDistanceAtMost_mono {ι : Type} [Fintype ι] [DecidableEq ι]
    {p q : Square ι} {b1 b2 : ℝ} (h : TraceDistanceAtMost p q b1) (hb : b1 ≤ b2) :
    TraceDistanceAtMost p q b2 :=
  fun E hE h1E => le_trans (h E hE h1E) hb

lemma trace_pauli_rawEncodedSite_marginal (src : Sources d)
    (observed : Measurements d (idealSize n)) (i : Fin n) (M : Square Qubit) :
    (M * partialTraceRight (rawEncodedSite src observed i)).trace =
      (channelDual (refChannel observed i) M * rhoA_i src i).trace := by
  rw [← trace_mul_kronecker_one_right, rawEncodedSite, applyLeft, trace_mul_applyKraus]
  have hdual : krausDual (fun k => (refChannel observed i).kraus k ⊗ₖ (1 : Square (Fin (d.q i : ℕ))))
      (M ⊗ₖ (1 : Square (Fin (d.q i : ℕ)))) =
      channelDual (refChannel observed i) M ⊗ₖ (1 : Square (Fin (d.q i : ℕ))) := by
    unfold krausDual channelDual
    simp_rw [Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one, ← Matrix.mul_kronecker_mul,
      Matrix.one_mul]
    rw [← sum_kronecker']
    rfl
  rw [hdual, trace_mul_kronecker_one_right]
  rfl

lemma site_rawEncoded_blochRadius_le (src : Sources d) (observed : Measurements d (idealSize n))
    (hn : 2 ≤ n) {ε : ℝ} (hε : 0 ≤ ε) (hε1 : ε ≤ 1)
    (href : maxTV (correlations src observed (inputState src))
      (correlations (idealSources n) (idealMeasurements n) (inputState (idealSources n))) ≤ ε)
    (i : Fin n) :
    blochRadius (partialTraceRight (rawEncodedSite src observed i)) ≤
      156 * Real.sqrt (Real.sqrt ε) := by
  let μ := partialTraceRight (rawEncodedSite src observed i)
  let s := globalSign src observed hn
  have hs : s * s = 1 := globalSign_mul_self src observed hn
  have hq_bound : ∀ q : Fin 4, q ≠ 0 →
      |(pauli q * μ).trace.re| ≤ 52 * Real.sqrt (Real.sqrt ε) := by
    intro q hq
    rw [trace_pauli_rawEncodedSite_marginal]
    let c := chiralSign1 s q
    have hc_abs : |c| = 1 := by
      have hsq : |c| ^ 2 = 1 := by rw [sq_abs, sq]; exact chiralSign1_mul_self hs q
      nlinarith [abs_nonneg c]
    let D := channelDual (refChannel observed i) (pauli q) - (c : ℂ) • refObs4 observed i q
    have hsplit : channelDual (refChannel observed i) (pauli q) =
        D + (c : ℂ) • refObs4 observed i q := by dsimp only [D]; abel
    rw [hsplit, Matrix.add_mul, Matrix.trace_add, Complex.add_re]
    have h1 : |(D * rhoA_i src i).trace.re| ≤ 50 * Real.sqrt (Real.sqrt ε) := by
      have hwin : (D * rhoA_i src i).trace.re =
          (wInner (fun _ : Unit => rhoA_i src i) (fun _ => 1) (fun _ => D)).re := by
        unfold wInner; simp
      rw [hwin]
      have hcs := wInner_re_abs_le (fun _ : Unit => rhoA_i_posSemidef src i) (fun _ => 1) (fun _ => D)
      have h1norm : wNorm (fun _ : Unit => rhoA_i src i) (fun _ => (1 : Square (Fin (d.a i : ℕ)))) ≤ 1 :=
        wNorm_le_one_of_sq_le_one (fun _ : Unit => rhoA_i_posSemidef src i)
          (by simp [rhoA_i_trace]) (fun _ => 1) (fun _ => by simp [Matrix.PosSemidef.zero])
      have hDnorm : wNorm (fun _ : Unit => rhoA_i src i) (fun _ => D) ≤
          50 * Real.sqrt (Real.sqrt ε) :=
        site_ref_extraction_bound src observed hn hε hε1 href i q
      have hDnn := wNorm_nonneg (fun _ : Unit => rhoA_i src i) (fun _ => D)
      nlinarith
    have h2 : |(((c : ℂ) • refObs4 observed i q) * rhoA_i src i).trace.re| ≤
        2 * Real.sqrt (Real.sqrt ε) := by
      rw [Matrix.smul_mul, Matrix.trace_smul, smul_eq_mul, Complex.mul_re, Complex.ofReal_re,
        Complex.ofReal_im, zero_mul, sub_zero, abs_mul, hc_abs, one_mul]
      have hrefObs : refObs4 observed i q = refObs observed i (refSettingOf4 q) := by
        simp [refObs4, hq]
      rw [hrefObs]
      have hm := site_ref_marginal_bound src observed href i q hq
      have hε_le := le_fourth_root_of_unit hε hε1
      linarith
    exact le_trans (abs_add_le _ _) (by linarith)
  have hb := blochRadius_le_sum_abs μ
  have hX := hq_bound 1 (by decide)
  have hZ := hq_bound 2 (by decide)
  have hY := hq_bound 3 (by decide)
  linarith

/-- Encoding trace-distance bound: `canonicalInterfaces` approximates the reference-extracted
    input state within `156 * n * ε^{1/4}` in trace distance. -/
lemma encoding_traceDistance_bound (src : Sources d) (observed : Measurements d (idealSize n))
    (hn : 2 ≤ n) {ε : ℝ} (hε : 0 ≤ ε) (hε1 : ε ≤ 1)
    (href : maxTV (correlations src observed (inputState src))
      (correlations (idealSources n) (idealMeasurements n) (inputState (idealSources n))) ≤ ε) :
    TraceDistanceAtMost (encodedChoi (canonicalInterfaces src observed))
      (applyLeft (productKraus (canonicalInterfaces src observed).reference) (inputState src))
      (156 * (n : ℝ) * Real.sqrt (Real.sqrt ε)) := by
  rw [encodedChoi_canonical, applyLeft_reference_inputState]
  have hsite : ∀ i : Fin n,
      TraceDistanceAtMost (repairedChoi (⟨0, (d.q i).pos⟩ : Fin (d.q i : ℕ)) (rawEncodedSite src observed i))
        (rawEncodedSite src observed i) (156 * Real.sqrt (Real.sqrt ε)) := fun i =>
    traceDistanceAtMost_mono
      (repairedChoi_traceDistance (α := Fin (d.q i : ℕ)) ⟨0, (d.q i).pos⟩
        (rawEncodedSite_posSemidef src observed i) (rawEncodedSite_trace src observed i))
      (site_rawEncoded_blochRadius_le src observed hn hε hε1 href i)
  have htd := traceDistanceAtMost_tensorBipartite
    (α := fun _ : Fin n => Qubit) (β := fun i : Fin n => Fin (d.q i : ℕ))
    (P := fun i => repairedChoi (⟨0, (d.q i).pos⟩ : Fin (d.q i : ℕ)) (rawEncodedSite src observed i))
    (Q := fun i => rawEncodedSite src observed i)
    (fun i => repairedChoi_posSemidef (α := Fin (d.q i : ℕ)) _ (rawEncodedSite_posSemidef src observed i)
      (rawEncodedSite_trace src observed i))
    (fun i => repairedChoi_trace (α := Fin (d.q i : ℕ)) _ _)
    (fun i => rawEncodedSite_posSemidef src observed i)
    (fun i => rawEncodedSite_trace src observed i)
    hsite
  have hsum : (∑ _ : Fin n, 156 * Real.sqrt (Real.sqrt ε)) =
      156 * (n : ℝ) * Real.sqrt (Real.sqrt ε) := by
    simp only [Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]; ring
  rw [hsum] at htd
  exact htd

/-! ### Section 3: Chirality Action on `unitaryOutput` Pauli Expectations -/

lemma pauli_unitaryOutput_chiral (u : Square (Qubits n)) (s : ℝ) (hs : s = 1 ∨ s = -1)
    (P Q : Fin n → Fin 4) :
    let W : Square (Qubits n) := if s = 1 then u else u.map star
    ((pauliString P ⊗ₖ pauliString Q) * unitaryOutput W).trace.re =
      chiralSign s P * chiralSign s Q *
        ((pauliString P ⊗ₖ pauliString Q) * unitaryOutput u).trace.re := by
  intro W
  rcases hs with rfl | rfl
  · have hW : W = u := by simp [W]
    have hP : chiralSign 1 P = 1 := by
      unfold chiralSign chiralSign1
      exact Finset.prod_eq_one fun i _ => by split_ifs <;> rfl
    have hQ : chiralSign 1 Q = 1 := by
      unfold chiralSign chiralSign1
      exact Finset.prod_eq_one fun i _ => by split_ifs <;> rfl
    rw [hW, hP, hQ, one_mul, one_mul]
  · have hW : W = u.map star := by
      have hne : (-1 : ℝ) ≠ 1 := by norm_num
      simp [W, hne]
    have hP : chiralSign (-1) P = pauliYSign P := by
      unfold chiralSign chiralSign1 pauliYSign pauliYSign1; rfl
    have hQ : chiralSign (-1) Q = pauliYSign Q := by
      unfold chiralSign chiralSign1 pauliYSign pauliYSign1; rfl
    rw [hW, hP, hQ, ← unitaryOutput_map_star]
    have hPQ_star : (pauliString P ⊗ₖ pauliString Q).map star =
        ((pauliYSign P * pauliYSign Q : ℝ) : ℂ) • (pauliString P ⊗ₖ pauliString Q) := by
      ext ⟨a, b⟩ ⟨a', b'⟩
      have hPs := congrFun (congrFun (pauliString_map_star P) a) a'
      have hQs := congrFun (congrFun (pauliString_map_star Q) b) b'
      simp only [Matrix.map_apply, Matrix.kroneckerMap_apply, Matrix.smul_apply, smul_eq_mul,
        star_mul', Complex.ofReal_mul] at hPs hQs ⊢
      rw [hPs, hQs]; ring
    have hyP_sq : pauliYSign P * pauliYSign P = 1 := by
      unfold pauliYSign
      rw [← Finset.prod_mul_distrib]
      exact Finset.prod_eq_one fun i _ => by simpa [sq] using pauliYSign1_sq (P i)
    have hyQ_sq : pauliYSign Q * pauliYSign Q = 1 := by
      unfold pauliYSign
      rw [← Finset.prod_mul_distrib]
      exact Finset.prod_eq_one fun i _ => by simpa [sq] using pauliYSign1_sq (Q i)
    have hyPQ_sq : ((pauliYSign P * pauliYSign Q : ℝ) : ℂ) *
        ((pauliYSign P * pauliYSign Q : ℝ) : ℂ) = 1 := by
      exact_mod_cast (by
        calc (pauliYSign P * pauliYSign Q) * (pauliYSign P * pauliYSign Q)
            = (pauliYSign P * pauliYSign P) * (pauliYSign Q * pauliYSign Q) := by ring
          _ = 1 := by rw [hyP_sq, hyQ_sq, mul_one])
    have hPQ_eq : pauliString P ⊗ₖ pauliString Q =
        ((pauliYSign P * pauliYSign Q : ℝ) : ℂ) • (pauliString P ⊗ₖ pauliString Q).map star := by
      rw [hPQ_star, smul_smul, hyPQ_sq, one_smul]
    have htr_star : (((pauliString P ⊗ₖ pauliString Q).map star) * (unitaryOutput u).map star).trace =
        star (((pauliString P ⊗ₖ pauliString Q) * unitaryOutput u).trace) := by
      simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, Matrix.map_apply, star_sum, star_mul']
    conv_lhs => rw [hPQ_eq]
    rw [Matrix.smul_mul, Matrix.trace_smul, smul_eq_mul, htr_star, Complex.mul_re,
      Complex.ofReal_re, Complex.ofReal_im, zero_mul, sub_zero, Complex.star_def, Complex.conj_re]

/-! ### Section 4: Gate Pauli Error & Choi Fidelity Transfer -/

lemma rawEff_pauli_error (src : Sources d) (observed : Measurements d (idealSize n))
    (hn : 2 ≤ n) (u : Square (Qubits n)) (gate : Channel (Register d.q) (Register d.q))
    {ε : ℝ} (hε : 0 ≤ ε) (hε1 : ε ≤ 1)
    (href : maxTV (correlations src observed (inputState src))
      (correlations (idealSources n) (idealMeasurements n) (inputState (idealSources n))) ≤ ε)
    (hgate : maxTV (correlations src observed (applyRight gate.kraus (inputState src)))
      (correlations (idealSources n) (idealMeasurements n) (unitaryOutput u)) ≤ ε)
    (P Q : Fin n → Fin 4) :
    let maps := canonicalInterfaces src observed
    let routed := applyRight gate.kraus (inputState src)
    let rawEff := applyLeft (productKraus maps.reference) (applyRight (productKraus maps.decode) routed)
    let W := if globalSign src observed hn = 1 then u else u.map star
    |((pauliString P ⊗ₖ pauliString Q) * (rawEff - unitaryOutput W)).trace.re| ≤
      (94 * (n : ℝ) + 4) * Real.sqrt (Real.sqrt ε) := by
  intro maps routed rawEff W
  let s := globalSign src observed hn
  have hs_cases : s = 1 ∨ s = -1 := by
    dsimp only [s, globalSign]; split_ifs <;> simp
  have hs_sq : s * s = 1 := globalSign_mul_self src observed hn
  have hrouted_pos : routed.PosSemidef := applyKraus_posSemidef _ (inputState_posSemidef src)
  have hrouted_tr : routed.trace = 1 := by
    have hcomp : ∑ k : Fin gate.count,
        ((1 : Square (Register d.a)) ⊗ₖ gate.kraus k)ᴴ *
        ((1 : Square (Register d.a)) ⊗ₖ gate.kraus k) = 1 := by
      simp_rw [Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one, ← Matrix.mul_kronecker_mul,
        Matrix.one_mul]
      rw [← kronecker_sum', gate.complete, Matrix.one_kronecker_one]
    exact (applyKraus_trace _ hcomp (inputState src)).trans (inputState_trace src)
  let Ω : (Fin n → Fin 4) → Square (Register d.a × Register d.b) :=
    fun c => postState src observed routed c
  have hΩ : ∀ c, (Ω c).PosSemidef := fun c => postState_posSemidef src observed hrouted_pos c
  have hptR : ∑ c : Fin n → Fin 4, partialTraceRight (Ω c) = rhoA src := by
    rw [sum_postState_partialTraceRight]
    dsimp only [routed]
    rw [partialTraceRight_applyRight_channel, partialTraceRight_inputState]
  have hptL : ∑ c : Fin n → Fin 4, partialTraceLeft (Ω c) = sigmaB src :=
    sum_postState_partialTraceLeft src observed hrouted_tr
  let L_P : Square (Register d.a) :=
    tensorMatrices (fun i => channelDual (refChannel observed i) (pauli (P i)))
  let A_P : Square (Register d.a) :=
    (chiralSign s P : ℂ) • tensorMatrices (fun i => refObs4 observed i (P i))
  let B_Q : Square (Register d.b) :=
    tensorMatrices (fun i => channelDual (bobChannel src observed i) (pauli (Q i)))
  let M_Q : Square (Register d.b) :=
    (chiralSign s Q : ℂ) • fullBobObs observed Q
  let sgn : (Fin n → Fin 4) → ℝ := fun c => ∏ i, pauliSign (c i) (Q i)
  have hsgn_sq : ∀ c, sgn c * sgn c = 1 := fun c => by
    dsimp only [sgn]; rw [← Finset.prod_mul_distrib]
    exact Finset.prod_eq_one fun i _ => pauliSign_mul_self (c i) (Q i)
  -- Express Tr[(P ⊗ Q) rawEff].re via effective_pauli_trace_eq
  have hraw_eq : ((pauliString P ⊗ₖ pauliString Q) * rawEff).trace.re =
      ∑ c : Fin n → Fin 4, sgn c * ((L_P ⊗ₖ B_Q) * Ω c).trace.re := by
    have heq := congrArg Complex.re (effective_pauli_trace_eq src observed routed P Q)
    rw [heq, Complex.re_sum]
    refine Finset.sum_congr rfl fun c _ => ?_
    rw [Complex.mul_re, Complex.ofReal_re, Complex.ofReal_im, zero_mul, sub_zero]
  -- Split rawEff - unitaryOutput W into 3 pieces
  let T1 : ℝ := ∑ c : Fin n → Fin 4, sgn c * (((L_P - A_P) ⊗ₖ B_Q) * Ω c).trace.re
  let T2 : ℝ := ∑ c : Fin n → Fin 4, sgn c * ((A_P ⊗ₖ (B_Q - M_Q)) * Ω c).trace.re
  let T3 : ℝ := (∑ c : Fin n → Fin 4, sgn c * ((A_P ⊗ₖ M_Q) * Ω c).trace.re) -
    ((pauliString P ⊗ₖ pauliString Q) * unitaryOutput W).trace.re
  have hsplit : ((pauliString P ⊗ₖ pauliString Q) * (rawEff - unitaryOutput W)).trace.re =
      T1 + T2 + T3 := by
    rw [Matrix.mul_sub, Matrix.trace_sub, Complex.sub_re, hraw_eq]
    dsimp only [T1, T2, T3]
    have hsum_id : (∑ c : Fin n → Fin 4, sgn c * ((L_P ⊗ₖ B_Q) * Ω c).trace.re) =
        (∑ c : Fin n → Fin 4, sgn c * (((L_P - A_P) ⊗ₖ B_Q) * Ω c).trace.re) +
        (∑ c : Fin n → Fin 4, sgn c * ((A_P ⊗ₖ (B_Q - M_Q)) * Ω c).trace.re) +
        (∑ c : Fin n → Fin 4, sgn c * ((A_P ⊗ₖ M_Q) * Ω c).trace.re) := by
      rw [← Finset.sum_add_distrib, ← Finset.sum_add_distrib]
      refine Finset.sum_congr rfl fun c _ => ?_
      have hmat : L_P ⊗ₖ B_Q = ((L_P - A_P) ⊗ₖ B_Q) + (A_P ⊗ₖ (B_Q - M_Q)) + (A_P ⊗ₖ M_Q) := by
        rw [sub_kronecker', kronecker_sub']; abel
      rw [hmat, Matrix.add_mul, Matrix.add_mul, Matrix.trace_add, Matrix.trace_add,
        Complex.add_re, Complex.add_re]
      ring
    linarith
  -- Bound |T1| ≤ 50 n ε^{1/4}
  have hT1 : |T1| ≤ 50 * (n : ℝ) * Real.sqrt (Real.sqrt ε) := by
    have hLP_h : L_P.IsHermitian := by
      dsimp only [L_P]; rw [Matrix.IsHermitian, tensorMatrices_conjTranspose]
      congr 1; funext i; exact (channelDual_herm _ (pauli_herm (P i))).eq
    have hAP_h : A_P.IsHermitian := by
      dsimp only [A_P]
      rw [Matrix.IsHermitian, Matrix.conjTranspose_smul, Complex.star_def, Complex.conj_ofReal,
        tensorMatrices_conjTranspose]
      congr 2; funext i; exact (refObs4_herm observed i (P i)).eq
    have hT1_win : T1 = (wInner Ω
        (fun _ => (L_P - A_P) ⊗ₖ (1 : Square (Register d.b)))
        (fun c => (sgn c : ℂ) • ((1 : Square (Register d.a)) ⊗ₖ B_Q))).re := by
      unfold wInner; rw [Complex.re_sum]
      refine Finset.sum_congr rfl fun c _ => ?_
      rw [Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one, (hLP_h.sub hAP_h).eq,
        Matrix.mul_smul, ← Matrix.mul_kronecker_mul, Matrix.mul_one, Matrix.one_mul,
        Matrix.smul_mul, Matrix.trace_smul, smul_eq_mul, Complex.mul_re, Complex.ofReal_re,
        Complex.ofReal_im, zero_mul, sub_zero]
    rw [hT1_win]
    have hcs := wInner_re_abs_le hΩ
      (fun _ => (L_P - A_P) ⊗ₖ (1 : Square (Register d.b)))
      (fun c => (sgn c : ℂ) • ((1 : Square (Register d.a)) ⊗ₖ B_Q))
    have h1eq : wNorm Ω (fun _ => (L_P - A_P) ⊗ₖ (1 : Square (Register d.b))) =
        wNorm1 (rhoA src) (L_P - A_P) := by
      simpa [hptR] using wNorm_const_kronecker_one Ω (L_P - A_P) (fun _ => 1) (fun _ => by norm_num)
    have h2eq : wNorm Ω (fun c => (sgn c : ℂ) • ((1 : Square (Register d.a)) ⊗ₖ B_Q)) =
        wNorm1 (sigmaB src) B_Q := by
      simpa [hptL] using wNorm_const_one_kronecker Ω B_Q sgn hsgn_sq
    have h1le : wNorm1 (rhoA src) (L_P - A_P) ≤ 50 * (n : ℝ) * Real.sqrt (Real.sqrt ε) :=
      global_ref_telescope src observed hn hε hε1 href P
    have h2le : wNorm1 (sigmaB src) B_Q ≤ 1 := by
      dsimp only [B_Q, sigmaB]
      rw [wNorm1_tensorMatrices_product (sigmaB_i src) (sigmaB_i_posSemidef src)]
      refine prod_le_one_of_nonneg_le_one _ _ (fun i _ => wNorm1_nonneg _ _) fun i _ => ?_
      exact wNorm_le_one_of_sq_le_one (fun _ : Unit => sigmaB_i_posSemidef src i)
        (by simp [sigmaB_i_trace]) _ (fun _ => by
          rw [(channelDual_herm _ (pauli_herm (Q i))).eq]
          exact channelDual_sq_le_one _ (pauli_herm (Q i))
            (pauli_one_sub_posSemidef (Q i)) (pauli_one_add_posSemidef (Q i)))
    rw [h1eq, h2eq] at hcs
    nlinarith [wNorm1_nonneg (rhoA src) (L_P - A_P), wNorm1_nonneg (sigmaB src) B_Q]
  -- Bound |T2| ≤ (44 n + 2) ε^{1/4}
  have hT2 : |T2| ≤ (44 * (n : ℝ) + 2) * Real.sqrt (Real.sqrt ε) := by
    have hAP_h : A_P.IsHermitian := by
      dsimp only [A_P]
      rw [Matrix.IsHermitian, Matrix.conjTranspose_smul, Complex.star_def, Complex.conj_ofReal,
        tensorMatrices_conjTranspose]
      congr 2; funext i; exact (refObs4_herm observed i (P i)).eq
    have hT2_win : T2 = (wInner Ω
        (fun c => (sgn c : ℂ) • (A_P ⊗ₖ (1 : Square (Register d.b))))
        (fun _ => (1 : Square (Register d.a)) ⊗ₖ (B_Q - M_Q))).re := by
      unfold wInner; rw [Complex.re_sum]
      refine Finset.sum_congr rfl fun c _ => ?_
      rw [Matrix.conjTranspose_smul, Complex.star_def, Complex.conj_ofReal,
        Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one, hAP_h.eq,
        Matrix.smul_mul, ← Matrix.mul_kronecker_mul, Matrix.mul_one, Matrix.one_mul,
        Matrix.smul_mul, Matrix.trace_smul, smul_eq_mul, Complex.mul_re, Complex.ofReal_re,
        Complex.ofReal_im, zero_mul, sub_zero]
    rw [hT2_win]
    have hcs := wInner_re_abs_le hΩ
      (fun c => (sgn c : ℂ) • (A_P ⊗ₖ (1 : Square (Register d.b))))
      (fun _ => (1 : Square (Register d.a)) ⊗ₖ (B_Q - M_Q))
    have h1eq : wNorm Ω (fun c => (sgn c : ℂ) • (A_P ⊗ₖ (1 : Square (Register d.b)))) =
        wNorm1 (rhoA src) A_P := by
      simpa [hptR] using wNorm_const_kronecker_one Ω A_P sgn hsgn_sq
    have h2eq : wNorm Ω (fun _ => (1 : Square (Register d.a)) ⊗ₖ (B_Q - M_Q)) =
        wNorm1 (sigmaB src) (B_Q - M_Q) := by
      simpa [hptL] using wNorm_const_one_kronecker Ω (B_Q - M_Q) (fun _ => 1) (fun _ => by norm_num)
    have h1le : wNorm1 (rhoA src) A_P ≤ 1 := by
      dsimp only [A_P]
      rw [wNorm1_smul (rhoA_posSemidef src)]
      have hc_norm : ‖(chiralSign s P : ℂ)‖ = 1 := by
        rw [Complex.norm_real, Real.norm_eq_abs]
        have hsq : |chiralSign s P| ^ 2 = 1 := by
          rw [sq_abs, sq]; exact chiralSign_mul_self hs_sq P
        nlinarith [abs_nonneg (chiralSign s P)]
      rw [hc_norm, one_mul]
      dsimp only [rhoA]
      rw [wNorm1_tensorMatrices_product (rhoA_i src) (rhoA_i_posSemidef src)]
      refine prod_le_one_of_nonneg_le_one _ _ (fun i _ => wNorm1_nonneg _ _) fun i _ => ?_
      exact wNorm_le_one_of_sq_le_one (fun _ : Unit => rhoA_i_posSemidef src i)
        (by simp [rhoA_i_trace]) _ (fun _ => by
          rw [(refObs4_herm observed i (P i)).eq]; exact refObs4_sq_le_one observed i (P i))
    have h2le : wNorm1 (sigmaB src) (B_Q - M_Q) ≤ (44 * (n : ℝ) + 2) * Real.sqrt (Real.sqrt ε) :=
      global_bob_telescope src observed hn hε hε1 href Q
    rw [h1eq, h2eq] at hcs
    nlinarith [wNorm1_nonneg (rhoA src) A_P, wNorm1_nonneg (sigmaB src) (B_Q - M_Q)]
  -- Bound |T3| ≤ 2 ε ≤ 2 ε^{1/4}
  have hT3 : |T3| ≤ 2 * Real.sqrt (Real.sqrt ε) := by
    let csPQ : ℝ := chiralSign s P * chiralSign s Q
    have hcsPQ_abs : |csPQ| = 1 := by
      dsimp only [csPQ]; rw [abs_mul]
      have h1 : |chiralSign s P| = 1 := by
        have hsq : |chiralSign s P| ^ 2 = 1 := by rw [sq_abs, sq]; exact chiralSign_mul_self hs_sq P
        nlinarith [abs_nonneg (chiralSign s P)]
      have h2 : |chiralSign s Q| = 1 := by
        have hsq : |chiralSign s Q| ^ 2 = 1 := by rw [sq_abs, sq]; exact chiralSign_mul_self hs_sq Q
        nlinarith [abs_nonneg (chiralSign s Q)]
      rw [h1, h2, mul_one]
    have hphys : (∑ c : Fin n → Fin 4, sgn c * ((A_P ⊗ₖ M_Q) * Ω c).trace.re) =
        csPQ * (∑ o : Outcomes n (idealSize n),
          ((∏ i, if P i = 0 then (1 : ℝ) else signBit (o.1 i)) *
            sgn o.2.1 *
            (∏ i, if Q i = 0 then (1 : ℝ) else signBit ((qubitsEquiv n).symm o.2.2 i))) *
            correlations src observed routed
              (fun i => refSettingOf4 (P i), fun _ => 0, prodSetting (fun i => pauli3Of4 (Q i))) o) := by
      have hw := weighted_correlation_eq_postState src observed routed
        (fun i => refSettingOf4 (P i)) (prodSetting (fun i => pauli3Of4 (Q i)))
        (fun i a => if P i = 0 then (1 : ℝ) else signBit a) sgn
        (fun b => ∏ i, if Q i = 0 then (1 : ℝ) else signBit ((qubitsEquiv n).symm b i))
      rw [hw, Finset.mul_sum]
      refine Finset.sum_congr rfl fun c _ => ?_
      have hA_eq : tensorMatrices (fun i => refObs4 observed i (P i)) =
          tensorMatrices (fun i => povmObs (observed.reference i (refSettingOf4 (P i)))
            (fun a => if P i = 0 then (1 : ℝ) else signBit a)) := by
        congr 1; funext i; exact refObs4_eq_povmObs observed i (P i)
      calc
        sgn c * ((A_P ⊗ₖ M_Q) * Ω c).trace.re
            = csPQ * (sgn c *
                ((tensorMatrices (fun i => refObs4 observed i (P i)) ⊗ₖ fullBobObs observed Q) *
                  Ω c).trace.re) := by
              dsimp only [A_P, M_Q, csPQ]
              rw [Matrix.smul_kronecker, kronecker_smul_right', smul_smul, Matrix.smul_mul,
                Matrix.trace_smul, smul_eq_mul, ← Complex.ofReal_mul, Complex.mul_re,
                Complex.ofReal_re, Complex.ofReal_im, zero_mul, sub_zero]
              ring
        _ = csPQ * (sgn c *
              ((tensorMatrices (fun i => povmObs (observed.reference i (refSettingOf4 (P i)))
                  (fun a => if P i = 0 then (1 : ℝ) else signBit a)) ⊗ₖ
                povmObs (observed.receiver (prodSetting (fun i => pauli3Of4 (Q i))))
                  (fun b => ∏ i, if Q i = 0 then (1 : ℝ) else signBit ((qubitsEquiv n).symm b i))) *
                postState src observed routed c).trace.re) := by
              congr 3
              exact congrArg (fun M => ((M ⊗ₖ fullBobObs observed Q) * Ω c).trace) hA_eq
    have hideal : ((pauliString P ⊗ₖ pauliString Q) * unitaryOutput W).trace.re =
        csPQ * (∑ o : Outcomes n (idealSize n),
          ((∏ i, if P i = 0 then (1 : ℝ) else signBit (o.1 i)) *
            sgn o.2.1 *
            (∏ i, if Q i = 0 then (1 : ℝ) else signBit ((qubitsEquiv n).symm o.2.2 i))) *
            correlations (idealSources n) (idealMeasurements n) (unitaryOutput u)
              (fun i => refSettingOf4 (P i), fun _ => 0, prodSetting (fun i => pauli3Of4 (Q i))) o) := by
      rw [pauli_unitaryOutput_chiral u s hs_cases P Q, ideal_pauli_correlation (unitaryOutput u) P Q]
    have hw_abs : ∀ o : Outcomes n (idealSize n),
        |(∏ i, if P i = 0 then (1 : ℝ) else signBit (o.1 i)) *
          sgn o.2.1 *
          (∏ i, if Q i = 0 then (1 : ℝ) else signBit ((qubitsEquiv n).symm o.2.2 i))| ≤ 1 := by
      intro o
      rw [abs_mul, abs_mul]
      have h1 : |∏ i : Fin n, if P i = 0 then (1 : ℝ) else signBit (o.1 i)| = 1 := by
        rw [Finset.abs_prod]
        exact Finset.prod_eq_one fun i _ => by
          by_cases hp : P i = 0
          · simp [hp]
          · simp only [hp, ite_false]
            change |if (o.1 i : Fin 2) = 0 then (1 : ℝ) else -1| = 1; split_ifs <;> norm_num
      have h2 : |sgn o.2.1| = 1 := by
        have hsq : |sgn o.2.1| ^ 2 = 1 := by rw [sq_abs, sq]; exact hsgn_sq o.2.1
        nlinarith [abs_nonneg (sgn o.2.1)]
      have h3 : |∏ i : Fin n, if Q i = 0 then (1 : ℝ) else signBit ((qubitsEquiv n).symm o.2.2 i)| = 1 := by
        rw [Finset.abs_prod]
        exact Finset.prod_eq_one fun i _ => by
          by_cases hq : Q i = 0
          · simp [hq]
          · simp only [hq, ite_false]
            generalize h : (qubitsEquiv n).symm o.2.2 i = bit; fin_cases bit <;> simp [signBit]
      rw [h1, h2, h3]; norm_num
    have htv := abs_weighted_correlation_sub_le
      (correlations src observed routed)
      (correlations (idealSources n) (idealMeasurements n) (unitaryOutput u))
      (fun i => refSettingOf4 (P i), fun _ => 0, prodSetting (fun i => pauli3Of4 (Q i)))
      (fun o => (∏ i, if P i = 0 then (1 : ℝ) else signBit (o.1 i)) * sgn o.2.1 *
        (∏ i, if Q i = 0 then (1 : ℝ) else signBit ((qubitsEquiv n).symm o.2.2 i)))
      hw_abs
    dsimp only [T3]
    rw [hphys, hideal, ← mul_sub, abs_mul, hcsPQ_abs, one_mul]
    have hε_le := le_fourth_root_of_unit hε hε1
    linarith
  rw [hsplit]
  have habs1 := abs_add_le (T1 + T2) T3
  have habs2 := abs_add_le T1 T2
  linarith

/-- Transfer a `choiFidelity` lower bound across a `TraceDistanceAtMost` bound. -/
lemma choiFidelity_transfer_of_traceDistance {w : Square (Qubits n)} (hw : IsUnitary w)
    {p q : Square (Qubits n × Qubits n)} (hq_pos : q.PosSemidef)
    {a δ₁ : ℝ} (ha : 0 ≤ a) (hδ₁ : 0 ≤ δ₁)
    (hfid : 1 - a ≤ choiFidelity q w) (htd : TraceDistanceAtMost p q δ₁) :
    1 - (2 * a + δ₁) ≤ choiFidelity p w := by
  rw [choiFidelity_eq_sqrt_trace] at hfid ⊢
  set x := (unitaryOutput w * q).trace.re
  set y := (unitaryOutput w * p).trace.re
  have hx0 : 0 ≤ x := (posSemidef_trace_mul_nonneg (unitaryOutput_posSemidef w) hq_pos).1
  have h1m2a : 1 - 2 * a ≤ x := by
    by_cases ha1 : a ≤ 1
    · have hnn : 0 ≤ 1 - a := by linarith
      have hsq : (1 - a) ^ 2 ≤ Real.sqrt x ^ 2 := by nlinarith [Real.sqrt_nonneg x]
      rw [Real.sq_sqrt hx0] at hsq
      nlinarith
    · nlinarith
  have hdiff := htd (unitaryOutput w) (unitaryOutput_posSemidef w) (unitaryOutput_one_sub_posSemidef hw)
  rw [Matrix.mul_sub, Matrix.trace_sub, Complex.sub_re] at hdiff
  have hy_ge : 1 - (2 * a + δ₁) ≤ y := by linarith [(abs_le.mp hdiff).1]
  by_cases hneg : 1 - (2 * a + δ₁) ≤ 0
  · exact le_trans hneg (Real.sqrt_nonneg y)
  · push Not at hneg
    have hle1 : 1 - (2 * a + δ₁) ≤ 1 := by linarith
    have hsq : (1 - (2 * a + δ₁)) ^ 2 ≤ y := by nlinarith
    calc
      1 - (2 * a + δ₁) = Real.sqrt ((1 - (2 * a + δ₁)) ^ 2) := (Real.sqrt_sq (le_of_lt hneg)).symm
      _ ≤ Real.sqrt y := Real.sqrt_le_sqrt hsq

/-- General gate fidelity lower bound for `canonicalInterfaces` under `maxTV ≤ ε`. -/
lemma canonical_gate_fidelity_bound (src : Sources d) (observed : Measurements d (idealSize n))
    (hn : 2 ≤ n) {u : Square (Qubits n)} (hu : IsUnitary u)
    (gate : Channel (Register d.q) (Register d.q))
    {ε : ℝ} (hε : 0 ≤ ε) (hε1 : ε ≤ 1)
    (href : maxTV (correlations src observed (inputState src))
      (correlations (idealSources n) (idealMeasurements n) (inputState (idealSources n))) ≤ ε)
    (hgate : maxTV (correlations src observed (applyRight gate.kraus (inputState src)))
      (correlations (idealSources n) (idealMeasurements n) (unitaryOutput u)) ≤ ε) :
    let maps := canonicalInterfaces src observed
    let W := if globalSign src observed hn = 1 then u else u.map star
    1 - (2 * (4 : ℝ) ^ n * (94 * (n : ℝ) + 4) + 156 * (n : ℝ)) * Real.sqrt (Real.sqrt ε) ≤
      choiFidelity (effectiveChoi maps gate.kraus) W := by
  intro maps W
  have hW : IsUnitary W := by
    dsimp only [W]; split_ifs
    · exact hu
    · exact isUnitary_map_star hu
  let routed := applyRight gate.kraus (inputState src)
  let rawEff := applyLeft (productKraus maps.reference) (applyRight (productKraus maps.decode) routed)
  have hraw_pos : rawEff.PosSemidef :=
    applyKraus_posSemidef _ (applyKraus_posSemidef _ (applyKraus_posSemidef _ (inputState_posSemidef src)))
  have hraw_eq : rawEff = applyRight (productKraus maps.decode)
      (applyRight gate.kraus (applyLeft (productKraus maps.reference) (inputState src))) := by
    dsimp only [rawEff, routed]
    rw [applyLeft_applyRight_comm, applyLeft_applyRight_comm]
  have htd_eff : TraceDistanceAtMost (effectiveChoi maps gate.kraus) rawEff
      (156 * (n : ℝ) * Real.sqrt (Real.sqrt ε)) := by
    rw [hraw_eq]
    unfold effectiveChoi
    exact traceDistanceAtMost_applyRight (productKraus maps.decode) (productKraus_complete maps.decode)
      (traceDistanceAtMost_applyRight gate.kraus gate.complete
        (encoding_traceDistance_bound src observed hn hε hε1 href))
  have hδ₂_nn : 0 ≤ (94 * (n : ℝ) + 4) * Real.sqrt (Real.sqrt ε) := by positivity
  have hfid_raw := choiFidelity_ge_of_pauli_error hW hδ₂_nn
    (rawEff_pauli_error src observed hn u gate hε hε1 href hgate)
  have htrans := choiFidelity_transfer_of_traceDistance hW hraw_pos
    (by positivity : 0 ≤ (4 : ℝ) ^ n * ((94 * (n : ℝ) + 4) * Real.sqrt (Real.sqrt ε)))
    (by positivity : 0 ≤ 156 * (n : ℝ) * Real.sqrt (Real.sqrt ε))
    hfid_raw htd_eff
  have halg : 2 * ((4 : ℝ) ^ n * ((94 * (n : ℝ) + 4) * Real.sqrt (Real.sqrt ε))) +
      156 * (n : ℝ) * Real.sqrt (Real.sqrt ε) =
      (2 * (4 : ℝ) ^ n * (94 * (n : ℝ) + 4) + 156 * (n : ℝ)) * Real.sqrt (Real.sqrt ε) := by ring
  rwa [halg] at htrans

/-- Identity channel on a finite register (1 Kraus operator = `1`). -/
def idChannel (ι : Type) [DecidableEq ι] [Fintype ι] : Channel ι ι where
  count := 1
  kraus _ := 1
  complete := by simp

lemma applyRight_one_unit {ref α : Type} [Fintype ref] [DecidableEq ref] [Fintype α] [DecidableEq α]
    (X : Square (ref × α)) : applyRight (fun _ : Unit => (1 : Square α)) X = X := by
  unfold applyRight applyKraus
  simp

lemma applyRight_idChannel {ref α : Type} [Fintype ref] [DecidableEq ref] [Fintype α] [DecidableEq α]
    (X : Square (ref × α)) : applyRight (idChannel α).kraus X = X := by
  unfold applyRight applyKraus idChannel
  simp

lemma one_map_star {ι : Type} [DecidableEq ι] : (1 : Square ι).map star = (1 : Square ι) := by
  ext i j; by_cases h : i = j <;> simp [h, Matrix.one_apply]

end MainReduction

end

end PC002924

open PC002924 in
/-- A computable uniform error modulus in a finite-dimensional independent-source network. -/
theorem robust_unitary_network :
    ∃ threshold : ℕ → ℕ → ℕ, Computable₂ threshold ∧
      ∀ n, 2 ≤ n → ∀ u : Square (Qubits n), IsUnitary u →
      ∃ (s : TestSize) (ideal : Measurements (idealDimensions n) s),
        ResolvesPhases ideal u ∧
        ∀ (d : Dimensions n) (src : Sources d) (observed : Measurements d s),
          let referenceError := maxTV
            (correlations src observed (inputState src))
            (correlations (idealSources n) ideal (inputState (idealSources n)))
          ∃ maps : Interfaces d,
            (∀ k, referenceError ≤ dyadic (threshold n k + k) →
              TraceDistanceAtMost (encodedChoi maps)
                (applyLeft (productKraus maps.reference) (inputState src)) (dyadic k) ∧
              1 - dyadic k ≤ choiFidelity
                (effectiveChoi maps (fun _ : Unit => 1)) (1 : Square (Qubits n))) ∧
            ∀ gate : Channel (Register d.q) (Register d.q),
              let gateError := maxTV
                (correlations src observed (applyRight gate.kraus (inputState src)))
                (correlations (idealSources n) ideal (unitaryOutput u))
              ∀ k, max referenceError gateError ≤ dyadic (threshold n k + k) →
                1 - dyadic k ≤ max
                  (choiFidelity (effectiveChoi maps gate.kraus) u)
                  (choiFidelity (effectiveChoi maps gate.kraus) (u.map star)) := by
  refine ⟨thresholdFn, computable₂_thresholdFn, ?_⟩
  intro n hn u hu
  refine ⟨idealSize n, idealMeasurements n, ideal_resolvesPhases u hu, ?_⟩
  intro d src observed
  dsimp only
  refine ⟨canonicalInterfaces src observed, ?_, ?_⟩
  · -- Reference route: encoding trace distance + identity gate fidelity
    intro k href
    set ε := dyadic (thresholdFn n k + k)
    have hε : 0 ≤ ε := dyadic_nonneg _
    have hε1 : ε ≤ 1 := dyadic_le_one _
    have hbound := bound_times_fourth_root_le_dyadic n k
    constructor
    · have htd := encoding_traceDistance_bound src observed hn hε hε1 href
      have hle : 156 * (n : ℝ) * Real.sqrt (Real.sqrt ε) ≤ dyadic k := by
        have hpos : 0 ≤ 2 * (4 : ℝ) ^ n * (94 * (n : ℝ) + 4) * Real.sqrt (Real.sqrt ε) := by positivity
        linarith
      exact traceDistanceAtMost_mono htd hle
    · have hid_u : IsUnitary (1 : Square (Qubits n)) := by simp [IsUnitary]
      have hid_out : unitaryOutput (1 : Square (Qubits n)) = inputState (idealSources n) := by
        unfold unitaryOutput
        exact applyRight_one_unit _
      have hid_phys : applyRight (idChannel (Register d.q)).kraus (inputState src) = inputState src :=
        applyRight_idChannel _
      have hgate_id : maxTV
          (correlations src observed (applyRight (idChannel (Register d.q)).kraus (inputState src)))
          (correlations (idealSources n) (idealMeasurements n) (unitaryOutput (1 : Square (Qubits n)))) ≤ ε := by
        rw [hid_phys, hid_out]; exact href
      have hfid := canonical_gate_fidelity_bound src observed hn hid_u (idChannel (Register d.q))
        hε hε1 href hgate_id
      have hW1 : (if globalSign src observed hn = 1 then (1 : Square (Qubits n))
          else (1 : Square (Qubits n)).map star) = 1 := by
        rw [one_map_star]; split_ifs <;> rfl
      have heff_eq : effectiveChoi (canonicalInterfaces src observed) (idChannel (Register d.q)).kraus =
          effectiveChoi (canonicalInterfaces src observed) (fun _ : Unit => 1) := by
        unfold effectiveChoi
        rw [applyRight_idChannel, applyRight_one_unit]
      dsimp only at hfid
      rw [hW1, heff_eq] at hfid
      linarith
  · -- Arbitrary unknown gate route
    intro gate k hmax
    set ε := dyadic (thresholdFn n k + k)
    have hε : 0 ≤ ε := dyadic_nonneg _
    have hε1 : ε ≤ 1 := dyadic_le_one _
    have href : maxTV (correlations src observed (inputState src))
        (correlations (idealSources n) (idealMeasurements n) (inputState (idealSources n))) ≤ ε :=
      le_trans (le_max_left _ _) hmax
    have hgate : maxTV (correlations src observed (applyRight gate.kraus (inputState src)))
        (correlations (idealSources n) (idealMeasurements n) (unitaryOutput u)) ≤ ε :=
      le_trans (le_max_right _ _) hmax
    have hfid := canonical_gate_fidelity_bound src observed hn hu gate hε hε1 href hgate
    have hbound := bound_times_fourth_root_le_dyadic n k
    have hle_max : choiFidelity (effectiveChoi (canonicalInterfaces src observed) gate.kraus)
        (if globalSign src observed hn = 1 then u else u.map star) ≤
        max (choiFidelity (effectiveChoi (canonicalInterfaces src observed) gate.kraus) u)
          (choiFidelity (effectiveChoi (canonicalInterfaces src observed) gate.kraus) (u.map star)) := by
      split_ifs
      · exact le_max_left _ _
      · exact le_max_right _ _
    linarith
