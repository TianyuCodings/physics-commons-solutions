import Mathlib

open MeasureTheory
open scoped BigOperators ComplexOrder

namespace PC001744

abbrev Operator (ι : Type*) := Matrix ι ι ℂ

/-- A normalized quantum state in a finite orthonormal basis. -/
abbrev DensityOperator (ι : Type*) [Fintype ι] :=
  { ρ : Operator ι // ρ.PosSemidef ∧ ρ.trace = 1 }

/-- A finite-outcome POVM on Alice's space. -/
structure Measurement (d : ℕ) where
  outcomeCount : ℕ
  effect : Fin outcomeCount → Operator (Fin d)
  positive : ∀ a, (effect a).PosSemidef
  complete : ∑ a, effect a = 1

/-- A PVM is a POVM whose effects are mutually orthogonal projections. -/
def Measurement.IsProjective {d : ℕ} (M : Measurement d) : Prop :=
  (∀ a, M.effect a * M.effect a = M.effect a) ∧
    ∀ a b, a ≠ b → M.effect a * M.effect b = 0

def traceOutAlice {dA dB : ℕ} (X : Operator (Fin dA × Fin dB)) : Operator (Fin dB) :=
  Matrix.of fun b b' => ∑ a, X (a, b) (a, b')

def traceOutBob {dA dB : ℕ} (X : Operator (Fin dA × Fin dB)) : Operator (Fin dA) :=
  Matrix.of fun a a' => ∑ b, X (a, b) (a', b)

def HasNonmaximallyMixedMarginal {dA dB : ℕ} (ρ : Operator (Fin dA × Fin dB)) : Prop :=
  traceOutBob ρ ≠ (dA : ℂ)⁻¹ • (1 : Operator (Fin dA)) ∨
    traceOutAlice ρ ≠ (dB : ℂ)⁻¹ • (1 : Operator (Fin dB))

/-- Bob's unnormalized conditional state for outcome `a` of Alice's setting `M`. -/
def assemblage {dA dB : ℕ} (ρ : Operator (Fin dA × Fin dB)) (M : Measurement dA)
    (a : Fin M.outcomeCount) : Operator (Fin dB) :=
  traceOutAlice (Matrix.kronecker (M.effect a) (1 : Operator (Fin dB)) * ρ)

/-- One probability measure on Bob's density operators, with a response for each setting. -/
def HasLocalHiddenStateModel {dA dB : ℕ} (ρ : Operator (Fin dA × Fin dB))
    (settings : Set (Measurement dA)) : Prop :=
  ∃ μ : Measure (DensityOperator (Fin dB)), IsProbabilityMeasure μ ∧
    ∀ M ∈ settings,
      ∃ p : Fin M.outcomeCount → DensityOperator (Fin dB) → ℝ,
        (∀ a, Measurable (p a)) ∧
        (∀ a τ, 0 ≤ p a τ ∧ p a τ ≤ 1) ∧
        (∀ τ, ∑ a, p a τ = 1) ∧
        ∀ a i j,
          let weightedEntry := fun τ : DensityOperator (Fin dB) => (p a τ : ℂ) * τ.val i j
          Integrable weightedEntry μ ∧ (∫ τ, weightedEntry τ ∂μ) = assemblage ρ M a i j

end PC001744

namespace PC001744Proof

noncomputable section

open PC001744 Matrix Complex

/-! ### Section 1: Pauli matrices, Cartesian spin-1 matrices, state `ρ_state`, and rigidity -/

/-- Pauli matrices on `ℂ²`. -/
def σ0 : Operator (Fin 2) := !![0, 1; 1, 0]
def σ1 : Operator (Fin 2) := !![0, -I; I, 0]
def σ2 : Operator (Fin 2) := !![1, 0; 0, -1]

/-- Padded 3D projector and Cartesian spin-1 generators on `ℂ⁴` (zero on index 3). -/
def P3 : Operator (Fin 4) :=
  !![1, 0, 0, 0;
     0, 1, 0, 0;
     0, 0, 1, 0;
     0, 0, 0, 0]

def S0 : Operator (Fin 4) :=
  !![0, 0, 0, 0;
     0, 0, -I, 0;
     0, I, 0, 0;
     0, 0, 0, 0]

def S1 : Operator (Fin 4) :=
  !![0, 0, I, 0;
     0, 0, 0, 0;
     -I, 0, 0, 0;
     0, 0, 0, 0]

def S2 : Operator (Fin 4) :=
  !![0, -I, 0, 0;
     I, 0, 0, 0;
     0, 0, 0, 0;
     0, 0, 0, 0]

def Sbasis : Fin 3 → Operator (Fin 4)
  | 0 => S0
  | 1 => S1
  | 2 => S2

def Svec (v : Fin 3 → ℝ) : Operator (Fin 4) :=
  (v 0 : ℂ) • S0 + (v 1 : ℂ) • S1 + (v 2 : ℂ) • S2

def Pvec (v : Fin 3 → ℝ) : Operator (Fin 2) :=
  (2⁻¹ : ℂ) • ((1 : Operator (Fin 2)) + (v 0 : ℂ) • σ0 + (v 1 : ℂ) • σ1 + (v 2 : ℂ) • σ2)

def dot3 (u v : Fin 3 → ℝ) : ℝ :=
  u 0 * v 0 + u 1 * v 1 + u 2 * v 2

def normSq3 (v : Fin 3 → ℝ) : ℝ := dot3 v v

lemma S0_herm : S0ᴴ = S0 := by
  ext i j; fin_cases i <;> fin_cases j <;> simp [S0, conjTranspose]

lemma S1_herm : S1ᴴ = S1 := by
  ext i j; fin_cases i <;> fin_cases j <;> simp [S1, conjTranspose]

lemma S2_herm : S2ᴴ = S2 := by
  ext i j; fin_cases i <;> fin_cases j <;> simp [S2, conjTranspose]

lemma P3_herm : P3ᴴ = P3 := by
  ext i j; fin_cases i <;> fin_cases j <;> simp [P3, conjTranspose]

lemma σ0_herm : σ0ᴴ = σ0 := by
  ext i j; fin_cases i <;> fin_cases j <;> simp [σ0, conjTranspose]

lemma σ1_herm : σ1ᴴ = σ1 := by
  ext i j; fin_cases i <;> fin_cases j <;> simp [σ1, conjTranspose]

lemma σ2_herm : σ2ᴴ = σ2 := by
  ext i j; fin_cases i <;> fin_cases j <;> simp [σ2, conjTranspose]

lemma Svec_herm (v : Fin 3 → ℝ) : (Svec v)ᴴ = Svec v := by
  simp [Svec, S0_herm, S1_herm, S2_herm]

lemma Pvec_herm (v : Fin 3 → ℝ) : (Pvec v)ᴴ = Pvec v := by
  simp [Pvec, σ0_herm, σ1_herm, σ2_herm, conjTranspose_one]

lemma σ0_mul_σ0 : σ0 * σ0 = 1 := by
  ext i j; fin_cases i <;> fin_cases j <;> simp [σ0, Matrix.mul_apply, Fin.sum_univ_two]
lemma σ1_mul_σ1 : σ1 * σ1 = 1 := by
  ext i j; fin_cases i <;> fin_cases j <;> simp [σ1, Matrix.mul_apply, Fin.sum_univ_two]
lemma σ2_mul_σ2 : σ2 * σ2 = 1 := by
  ext i j; fin_cases i <;> fin_cases j <;> simp [σ2, Matrix.mul_apply, Fin.sum_univ_two]
lemma σ0_mul_σ1 : σ0 * σ1 = I • σ2 := by
  ext i j; fin_cases i <;> fin_cases j <;> simp [σ0, σ1, σ2, Matrix.mul_apply, Fin.sum_univ_two]
lemma σ1_mul_σ0 : σ1 * σ0 = (-I) • σ2 := by
  ext i j; fin_cases i <;> fin_cases j <;> simp [σ0, σ1, σ2, Matrix.mul_apply, Fin.sum_univ_two]
lemma σ1_mul_σ2 : σ1 * σ2 = I • σ0 := by
  ext i j; fin_cases i <;> fin_cases j <;> simp [σ0, σ1, σ2, Matrix.mul_apply, Fin.sum_univ_two]
lemma σ2_mul_σ1 : σ2 * σ1 = (-I) • σ0 := by
  ext i j; fin_cases i <;> fin_cases j <;> simp [σ0, σ1, σ2, Matrix.mul_apply, Fin.sum_univ_two]
lemma σ2_mul_σ0 : σ2 * σ0 = I • σ1 := by
  ext i j; fin_cases i <;> fin_cases j <;> simp [σ0, σ1, σ2, Matrix.mul_apply, Fin.sum_univ_two]
lemma σ0_mul_σ2 : σ0 * σ2 = (-I) • σ1 := by
  ext i j; fin_cases i <;> fin_cases j <;> simp [σ0, σ1, σ2, Matrix.mul_apply, Fin.sum_univ_two]

lemma Pvec_mul_self {v : Fin 3 → ℝ} (hv : normSq3 v = 1) : Pvec v * Pvec v = Pvec v := by
  let W : Operator (Fin 2) := (v 0 : ℂ) • σ0 + (v 1 : ℂ) • σ1 + (v 2 : ℂ) • σ2
  have hP : Pvec v = (2⁻¹ : ℂ) • ((1 : Operator (Fin 2)) + W) := by
    simp only [Pvec, W, add_assoc]
  have hW2 : W * W = 1 := by
    have hvC : (v 0 : ℂ) * v 0 + (v 1 : ℂ) * v 1 + (v 2 : ℂ) * v 2 = 1 := by
      exact_mod_cast hv
    calc W * W
        = ((v 0 : ℂ) * v 0 + (v 1 : ℂ) * v 1 + (v 2 : ℂ) * v 2) • (1 : Operator (Fin 2)) := by
          simp only [W, add_mul, mul_add, smul_mul_assoc, mul_smul_comm, smul_smul,
            σ0_mul_σ0, σ1_mul_σ1, σ2_mul_σ2, σ0_mul_σ1, σ1_mul_σ0, σ1_mul_σ2, σ2_mul_σ1,
            σ2_mul_σ0, σ0_mul_σ2]
          ext i j; simp; ring
      _ = 1 := by rw [hvC, one_smul]
  have h1W : ((1 : Operator (Fin 2)) + W) * ((1 : Operator (Fin 2)) + W) =
      1 + W + W + W * W := by noncomm_ring
  rw [hP]
  calc (2⁻¹ : ℂ) • ((1 : Operator (Fin 2)) + W) * ((2⁻¹ : ℂ) • ((1 : Operator (Fin 2)) + W))
      = (4⁻¹ : ℂ) • (((1 : Operator (Fin 2)) + W) * ((1 : Operator (Fin 2)) + W)) := by
          rw [smul_mul_assoc, mul_smul_comm, smul_smul]; norm_num
    _ = (4⁻¹ : ℂ) • ((2 : ℂ) • ((1 : Operator (Fin 2)) + W)) := by
          rw [h1W, hW2]
          ext i j; simp; ring
    _ = (2⁻¹ : ℂ) • ((1 : Operator (Fin 2)) + W) := by
          rw [smul_smul]; norm_num

lemma Pvec_posSemidef {v : Fin 3 → ℝ} (hv : normSq3 v = 1) : (Pvec v).PosSemidef := by
  have h : Pvec v = (Pvec v)ᴴ * Pvec v := by rw [Pvec_herm, Pvec_mul_self hv]
  rw [h]
  exact Matrix.posSemidef_conjTranspose_mul_self _

/-- Explicit rank-1 outer product `vvᵀ` padded to `Fin 4`. -/
def vec4 (v : Fin 3 → ℝ) : Fin 4 → ℂ
  | 0 => v 0
  | 1 => v 1
  | 2 => v 2
  | 3 => 0

def projVec4 (v : Fin 3 → ℝ) : Operator (Fin 4) :=
  Matrix.vecMulVec (vec4 v) (star (vec4 v))

def e3vec : Fin 4 → ℂ := fun i => if i = 3 then 1 else 0

lemma P3_mul_Svec (v : Fin 3 → ℝ) : P3 * Svec v = Svec v := by
  ext i j; fin_cases i <;> fin_cases j <;>
    simp [P3, Svec, S0, S1, S2, Matrix.mul_apply, Fin.sum_univ_four]

lemma Svec_mul_P3 (v : Fin 3 → ℝ) : Svec v * P3 = Svec v := by
  have := congrArg Matrix.conjTranspose (P3_mul_Svec v)
  simpa [conjTranspose_mul, P3_herm, Svec_herm] using this

lemma projVec4_mul_Svec (v : Fin 3 → ℝ) : projVec4 v * Svec v = 0 := by
  ext i j; fin_cases i <;> fin_cases j <;>
    simp [projVec4, vec4, Svec, S0, S1, S2, Matrix.mul_apply, Fin.sum_univ_four,
      Matrix.vecMulVec_apply] <;> ring

lemma Svec_sq (v : Fin 3 → ℝ) :
    Svec v * Svec v = (normSq3 v : ℂ) • P3 - projVec4 v := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [Svec, S0, S1, S2, P3, projVec4, vec4, normSq3, dot3, Matrix.mul_apply,
      Fin.sum_univ_four, Matrix.vecMulVec_apply]
  all_goals (try ring)
  all_goals (simp only [I_sq]; ring)

lemma Svec_cube {v : Fin 3 → ℝ} (hv : normSq3 v = 1) :
    Svec v * Svec v * Svec v = Svec v := by
  rw [Svec_sq v, hv, Complex.ofReal_one, one_smul, sub_mul, P3_mul_Svec, projVec4_mul_Svec, sub_zero]

/-- Padded coherent state matrix `τ(n) = (1/2) (S(n)² + S(n))`. -/
def cohMat (n : Fin 3 → ℝ) : Operator (Fin 4) :=
  (2⁻¹ : ℂ) • (Svec n * Svec n + Svec n)

lemma cohMat_herm (n : Fin 3 → ℝ) : (cohMat n)ᴴ = cohMat n := by
  simp [cohMat, Svec_herm]

lemma cohMat_idemp {n : Fin 3 → ℝ} (hn : normSq3 n = 1) :
    cohMat n * cohMat n = cohMat n := by
  have h3 := Svec_cube hn
  have h4 : Svec n * Svec n * (Svec n * Svec n) = Svec n * Svec n := by
    calc Svec n * Svec n * (Svec n * Svec n)
        = (Svec n * Svec n * Svec n) * Svec n := by simp [Matrix.mul_assoc]
      _ = Svec n * Svec n := by rw [h3]
  calc cohMat n * cohMat n
      = (4⁻¹ : ℂ) • ((Svec n * Svec n) * (Svec n * Svec n)
          + (Svec n * Svec n) * Svec n + Svec n * (Svec n * Svec n) + Svec n * Svec n) := by
          simp only [cohMat, smul_mul_assoc, mul_smul_comm, smul_smul, add_mul, mul_add]
          ext i j; simp; ring
    _ = (4⁻¹ : ℂ) • ((2 : ℂ) • (Svec n * Svec n + Svec n)) := by
          rw [h4, h3, ← Matrix.mul_assoc, h3]
          ext i j; simp; ring
    _ = cohMat n := by
          simp only [cohMat, smul_smul]
          norm_num

lemma cohMat_posSemidef {n : Fin 3 → ℝ} (hn : normSq3 n = 1) : (cohMat n).PosSemidef := by
  have h : cohMat n = (cohMat n)ᴴ * cohMat n := by rw [cohMat_herm, cohMat_idemp hn]
  rw [h]
  exact Matrix.posSemidef_conjTranspose_mul_self _

lemma cohMat_trace {n : Fin 3 → ℝ} (hn : normSq3 n = 1) : (cohMat n).trace = 1 := by
  have hnC : (n 0 : ℂ) * n 0 + (n 1 : ℂ) * n 1 + (n 2 : ℂ) * n 2 = 1 := by
    exact_mod_cast hn
  have hS : (Svec n).trace = 0 := by
    simp [Svec, S0, S1, S2, Matrix.trace, Matrix.diag, Fin.sum_univ_four]
  have hS2 : (Svec n * Svec n).trace = 2 := by
    rw [Svec_sq n, hn]
    simp only [Complex.ofReal_one, one_smul, Matrix.trace_sub]
    have hP : P3.trace = 3 := by
      simp [P3, Matrix.trace, Matrix.diag, Fin.sum_univ_four]; norm_num
    have hpr : (projVec4 n).trace = 1 := by
      simpa [projVec4, vec4, Matrix.trace, Matrix.diag, Fin.sum_univ_four,
        Matrix.vecMulVec_apply] using hnC
    rw [hP, hpr]; norm_num
  rw [cohMat, Matrix.trace_smul, Matrix.trace_add, hS2, hS]
  simp

lemma cohMat_mul_S_trace {n : Fin 3 → ℝ} :
    (cohMat n * S0).trace = (n 0 : ℂ) ∧
    (cohMat n * S1).trace = (n 1 : ℂ) ∧
    (cohMat n * S2).trace = (n 2 : ℂ) := by
  have hS2 : cohMat n = (2⁻¹ : ℂ) • ((normSq3 n : ℂ) • P3 - projVec4 n + Svec n) := by
    rw [cohMat, Svec_sq]
  refine ⟨?_, ?_, ?_⟩ <;>
  · rw [hS2]
    simp [Matrix.trace, Matrix.diag, P3, projVec4, vec4, Svec, S0, S1, S2,
      Matrix.mul_apply, Fin.sum_univ_four, Matrix.vecMulVec_apply]
    ring_nf
    simp [I_sq]

/-- The bipartite operator `A = σ0 ⊗ S0 + σ1 ⊗ S1 + σ2 ⊗ S2`. -/
def A_op : Operator (Fin 2 × Fin 4) :=
  Matrix.kronecker σ0 S0 + Matrix.kronecker σ1 S1 + Matrix.kronecker σ2 S2

def P_op : Operator (Fin 2 × Fin 4) :=
  Matrix.kronecker (1 : Operator (Fin 2)) P3

/-- The 2×4 padded spin-1 state `ρ = (1/6)(I₂ ⊗ P₃) - (1/8) A`. -/
def ρ_mat : Operator (Fin 2 × Fin 4) :=
  (6⁻¹ : ℂ) • P_op - (8⁻¹ : ℂ) • A_op

lemma P_op_herm : P_opᴴ = P_op := by
  simp [P_op, Matrix.conjTranspose_kronecker, conjTranspose_one, P3_herm]

lemma A_op_herm : A_opᴴ = A_op := by
  simp [A_op, Matrix.conjTranspose_kronecker, σ0_herm, σ1_herm, σ2_herm,
    S0_herm, S1_herm, S2_herm]

lemma P_op_mul_self : P_op * P_op = P_op := by
  have hP3 : P3 * P3 = P3 := by
    ext i j; fin_cases i <;> fin_cases j <;> simp [P3, Matrix.mul_apply, Fin.sum_univ_four]
  rw [P_op, Matrix.kronecker, ← Matrix.mul_kronecker_mul, one_mul, hP3]

lemma P_op_mul_A_op : P_op * A_op = A_op := by
  have h0 : P3 * S0 = S0 := by ext i j; fin_cases i <;> fin_cases j <;> simp [P3, S0, Matrix.mul_apply, Fin.sum_univ_four]
  have h1 : P3 * S1 = S1 := by ext i j; fin_cases i <;> fin_cases j <;> simp [P3, S1, Matrix.mul_apply, Fin.sum_univ_four]
  have h2 : P3 * S2 = S2 := by ext i j; fin_cases i <;> fin_cases j <;> simp [P3, S2, Matrix.mul_apply, Fin.sum_univ_four]
  simp only [P_op, A_op, mul_add, Matrix.kronecker, ← Matrix.mul_kronecker_mul, one_mul, h0, h1, h2]

lemma A_op_mul_P_op : A_op * P_op = A_op := by
  have h := congrArg Matrix.conjTranspose P_op_mul_A_op
  simpa [conjTranspose_mul, P_op_herm, A_op_herm] using h

lemma kronecker_add_right {dA dB : ℕ} (A : Operator (Fin dA)) (B₁ B₂ : Operator (Fin dB)) :
    Matrix.kronecker A (B₁ + B₂) = Matrix.kronecker A B₁ + Matrix.kronecker A B₂ := by
  ext ⟨a, b⟩ ⟨a', b'⟩; simp [Matrix.kronecker_apply, mul_add]

lemma kronecker_sub_right {dA dB : ℕ} (A : Operator (Fin dA)) (B₁ B₂ : Operator (Fin dB)) :
    Matrix.kronecker A (B₁ - B₂) = Matrix.kronecker A B₁ - Matrix.kronecker A B₂ := by
  ext ⟨a, b⟩ ⟨a', b'⟩; simp [Matrix.kronecker_apply, mul_sub]

lemma kronecker_smul_right {dA dB : ℕ} (c : ℂ) (A : Operator (Fin dA)) (B : Operator (Fin dB)) :
    Matrix.kronecker A (c • B) = c • Matrix.kronecker A B := by
  ext ⟨a, b⟩ ⟨a', b'⟩; simp [Matrix.kronecker_apply]; ring

lemma kronecker_smul_left {dA dB : ℕ} (c : ℂ) (A : Operator (Fin dA)) (B : Operator (Fin dB)) :
    Matrix.kronecker (c • A) B = c • Matrix.kronecker A B := by
  ext ⟨a, b⟩ ⟨a', b'⟩; simp [Matrix.kronecker_apply]; ring

lemma kronecker_mul_kronecker {dA dB : ℕ} (A₁ A₂ : Operator (Fin dA))
    (B₁ B₂ : Operator (Fin dB)) :
    Matrix.kronecker A₁ B₁ * Matrix.kronecker A₂ B₂ =
      Matrix.kronecker (A₁ * A₂) (B₁ * B₂) := by
  simp only [Matrix.kronecker, ← Matrix.mul_kronecker_mul]

lemma A_op_mul_self : A_op * A_op = (2 : ℂ) • P_op - A_op := by
  have hSsq : S0 * S0 + S1 * S1 + S2 * S2 = (2 : ℂ) • P3 := by
    ext i j; fin_cases i <;> fin_cases j <;>
      simp [S0, S1, S2, P3, Matrix.mul_apply, Fin.sum_univ_four] <;> norm_num
  have hS01 : S0 * S1 - S1 * S0 = I • S2 := by
    ext i j; fin_cases i <;> fin_cases j <;> simp [S0, S1, S2, Matrix.mul_apply, Fin.sum_univ_four]
  have hS12 : S1 * S2 - S2 * S1 = I • S0 := by
    ext i j; fin_cases i <;> fin_cases j <;> simp [S0, S1, S2, Matrix.mul_apply, Fin.sum_univ_four]
  have hS20 : S2 * S0 - S0 * S2 = I • S1 := by
    ext i j; fin_cases i <;> fin_cases j <;> simp [S0, S1, S2, Matrix.mul_apply, Fin.sum_univ_four]
  have h1 : Matrix.kronecker (1 : Operator (Fin 2)) (S0 * S0) +
      Matrix.kronecker (1 : Operator (Fin 2)) (S1 * S1) +
      Matrix.kronecker (1 : Operator (Fin 2)) (S2 * S2) =
      (2 : ℂ) • P_op := by
    rw [← kronecker_add_right, ← kronecker_add_right, hSsq, kronecker_smul_right, P_op]
  have h2 : I • Matrix.kronecker σ2 (S0 * S1) + -(I • Matrix.kronecker σ2 (S1 * S0)) =
      -Matrix.kronecker σ2 S2 := by
    rw [← sub_eq_add_neg, ← smul_sub, ← kronecker_sub_right, hS01, kronecker_smul_right,
      smul_smul, I_mul_I, neg_one_smul]
  have h3 : I • Matrix.kronecker σ0 (S1 * S2) + -(I • Matrix.kronecker σ0 (S2 * S1)) =
      -Matrix.kronecker σ0 S0 := by
    rw [← sub_eq_add_neg, ← smul_sub, ← kronecker_sub_right, hS12, kronecker_smul_right,
      smul_smul, I_mul_I, neg_one_smul]
  have h4 : I • Matrix.kronecker σ1 (S2 * S0) + -(I • Matrix.kronecker σ1 (S0 * S2)) =
      -Matrix.kronecker σ1 S1 := by
    rw [← sub_eq_add_neg, ← smul_sub, ← kronecker_sub_right, hS20, kronecker_smul_right,
      smul_smul, I_mul_I, neg_one_smul]
  calc A_op * A_op
      = (Matrix.kronecker (1 : Operator (Fin 2)) (S0 * S0) +
          Matrix.kronecker (1 : Operator (Fin 2)) (S1 * S1) +
          Matrix.kronecker (1 : Operator (Fin 2)) (S2 * S2)) +
        (I • Matrix.kronecker σ0 (S1 * S2) + -(I • Matrix.kronecker σ0 (S2 * S1))) +
        (I • Matrix.kronecker σ1 (S2 * S0) + -(I • Matrix.kronecker σ1 (S0 * S2))) +
        (I • Matrix.kronecker σ2 (S0 * S1) + -(I • Matrix.kronecker σ2 (S1 * S0))) := by
          simp only [A_op, add_mul, mul_add, kronecker_mul_kronecker,
            σ0_mul_σ0, σ1_mul_σ1, σ2_mul_σ2, σ0_mul_σ1, σ1_mul_σ0, σ1_mul_σ2, σ2_mul_σ1,
            σ2_mul_σ0, σ0_mul_σ2, kronecker_smul_left, neg_smul]
          ext ⟨a, b⟩ ⟨a', b'⟩; simp; ring
    _ = (2 : ℂ) • P_op + -Matrix.kronecker σ0 S0 + -Matrix.kronecker σ1 S1 +
          -Matrix.kronecker σ2 S2 := by rw [h1, h2, h3, h4]
    _ = (2 : ℂ) • P_op - A_op := by simp only [A_op]; abel

lemma ρ_mat_posSemidef : ρ_mat.PosSemidef := by
  have hsq : (P_op - A_op)ᴴ * (P_op - A_op) = (3 : ℂ) • (P_op - A_op) := by
    rw [conjTranspose_sub, P_op_herm, A_op_herm, sub_mul, mul_sub, mul_sub,
      P_op_mul_self, P_op_mul_A_op, A_op_mul_P_op, A_op_mul_self]
    ext i j; simp; ring
  have hdecomp : ρ_mat = (24⁻¹ : ℂ) • (P_opᴴ * P_op) +
      (24⁻¹ : ℂ) • ((P_op - A_op)ᴴ * (P_op - A_op)) := by
    rw [P_op_herm, P_op_mul_self, hsq]
    simp only [ρ_mat]
    ext i j; simp; ring
  rw [hdecomp]
  have h24 : (0 : ℂ) ≤ (24⁻¹ : ℂ) := by
    rw [Complex.nonneg_iff]; norm_num
  exact ((Matrix.posSemidef_conjTranspose_mul_self P_op).smul h24).add
    ((Matrix.posSemidef_conjTranspose_mul_self (P_op - A_op)).smul h24)

lemma trace_kronecker_eq {dA dB : ℕ} (A : Operator (Fin dA)) (B : Operator (Fin dB)) :
    (Matrix.kronecker A B).trace = A.trace * B.trace := by
  simp only [Matrix.trace, Matrix.diag, Matrix.kronecker, Matrix.kroneckerMap_apply,
    Fintype.sum_prod_type]
  rw [Finset.sum_mul]
  simp_rw [Finset.mul_sum]

lemma ρ_mat_trace : ρ_mat.trace = 1 := by
  have hP : P_op.trace = 6 := by
    have h1 : (1 : Operator (Fin 2)).trace = 2 := by
      simp [Matrix.trace, Matrix.diag]
    have h2 : P3.trace = 3 := by
      simp [P3, Matrix.trace, Matrix.diag, Fin.sum_univ_four]; norm_num
    rw [P_op, trace_kronecker_eq, h1, h2]; norm_num
  have hA : A_op.trace = 0 := by
    have h0 : σ0.trace = 0 := by simp [σ0, Matrix.trace, Matrix.diag]
    have h1 : σ1.trace = 0 := by simp [σ1, Matrix.trace, Matrix.diag]
    have h2 : σ2.trace = 0 := by simp [σ2, Matrix.trace, Matrix.diag, Fin.sum_univ_two]
    rw [A_op, Matrix.trace_add, Matrix.trace_add,
      trace_kronecker_eq, trace_kronecker_eq, trace_kronecker_eq, h0, h1, h2]
    simp
  rw [ρ_mat, Matrix.trace_sub, Matrix.trace_smul, Matrix.trace_smul, hP, hA]
  simp only [smul_zero, sub_zero, smul_eq_mul]
  norm_num

def ρ_state : DensityOperator (Fin 2 × Fin 4) :=
  ⟨ρ_mat, ρ_mat_posSemidef, ρ_mat_trace⟩

lemma ρ_state_nonmax_marginal : HasNonmaximallyMixedMarginal ρ_state.val := by
  right
  intro h
  have h33 := congrFun (congrFun h 3) 3
  simp [ρ_state, ρ_mat, P_op, A_op, P3, S0, S1, S2, traceOutAlice,
    Matrix.kronecker_apply, Fin.sum_univ_two] at h33

lemma traceOutAlice_kronecker {dA dB : ℕ} (A : Operator (Fin dA)) (B : Operator (Fin dB)) :
    traceOutAlice (Matrix.kronecker A B) = A.trace • B := by
  ext b b'
  simp [traceOutAlice, Matrix.kronecker_apply, Matrix.trace, Matrix.diag, Finset.sum_mul]

lemma traceOutAlice_add {dA dB : ℕ} (X Y : Operator (Fin dA × Fin dB)) :
    traceOutAlice (X + Y) = traceOutAlice X + traceOutAlice Y := by
  ext b b'; simp [traceOutAlice, Finset.sum_add_distrib]

lemma traceOutAlice_sub {dA dB : ℕ} (X Y : Operator (Fin dA × Fin dB)) :
    traceOutAlice (X - Y) = traceOutAlice X - traceOutAlice Y := by
  ext b b'; simp [traceOutAlice, Finset.sum_sub_distrib]

lemma traceOutAlice_smul {dA dB : ℕ} (c : ℂ) (X : Operator (Fin dA × Fin dB)) :
    traceOutAlice (c • X) = c • traceOutAlice X := by
  ext b b'; simp [traceOutAlice, Finset.mul_sum]

/-- General assemblage formula for `ρ_mat` and any qubit operator `E`. -/
lemma traceOutAlice_effect_mul_ρ (E : Operator (Fin 2)) :
    traceOutAlice (Matrix.kronecker E (1 : Operator (Fin 4)) * ρ_mat) =
      (6⁻¹ * E.trace) • P3 -
      (8⁻¹ : ℂ) • ((E * σ0).trace • S0 + (E * σ1).trace • S1 + (E * σ2).trace • S2) := by
  have hm : ∀ (X : Operator (Fin 2)) (Y : Operator (Fin 4)),
      Matrix.kronecker E (1 : Operator (Fin 4)) * Matrix.kronecker X Y =
      Matrix.kronecker (E * X) Y := fun X Y => by
    simp only [Matrix.kronecker, ← Matrix.mul_kronecker_mul, one_mul]
  simp only [ρ_mat, P_op, A_op, mul_sub, mul_add, Matrix.mul_smul, hm, mul_one,
    traceOutAlice_sub, traceOutAlice_add, traceOutAlice_smul, traceOutAlice_kronecker, smul_smul]

lemma traceOutAlice_pauli_combo_mul_ρ (c : ℂ) (v : Fin 3 → ℂ) :
    traceOutAlice (Matrix.kronecker (c • (1 : Operator (Fin 2)) + v 0 • σ0 + v 1 • σ1 + v 2 • σ2)
      (1 : Operator (Fin 4)) * ρ_mat) =
      (c / 3) • P3 - (4⁻¹ : ℂ) • (v 0 • S0 + v 1 • S1 + v 2 • S2) := by
  rw [traceOutAlice_effect_mul_ρ]
  have ht1 : (1 : Operator (Fin 2)).trace = 2 := by
    simp [Matrix.trace, Matrix.diag]
  have ht0 : σ0.trace = 0 := by simp [σ0, Matrix.trace, Matrix.diag]
  have ht1' : σ1.trace = 0 := by simp [σ1, Matrix.trace, Matrix.diag]
  have ht2 : σ2.trace = 0 := by simp [σ2, Matrix.trace, Matrix.diag]
  simp only [add_mul, smul_mul_assoc, one_mul, Matrix.trace_add, Matrix.trace_smul,
    σ0_mul_σ0, σ1_mul_σ1, σ2_mul_σ2, σ0_mul_σ1, σ1_mul_σ0, σ1_mul_σ2, σ2_mul_σ1,
    σ2_mul_σ0, σ0_mul_σ2, ht1, ht0, ht1', ht2, smul_eq_mul, mul_zero, add_zero, zero_add]
  ext i j; simp; ring

lemma assemblage_Pvec (v : Fin 3 → ℝ) :
    traceOutAlice (Matrix.kronecker (Pvec v) (1 : Operator (Fin 4)) * ρ_mat) =
      (6⁻¹ : ℂ) • P3 - (8⁻¹ : ℂ) • Svec v := by
  let w : Fin 3 → ℂ := fun k => (2⁻¹ : ℂ) * (v k : ℂ)
  have hP : Pvec v = (2⁻¹ : ℂ) • (1 : Operator (Fin 2)) + w 0 • σ0 + w 1 • σ1 + w 2 • σ2 := by
    simp only [Pvec, w, smul_add, smul_smul]
  rw [hP, traceOutAlice_pauli_combo_mul_ρ (2⁻¹ : ℂ) w]
  ext i j; simp [Svec, w]; ring

lemma traceOutAlice_ρ_mat : traceOutAlice ρ_mat = (3⁻¹ : ℂ) • P3 := by
  have h := traceOutAlice_pauli_combo_mul_ρ 1 (fun _ => 0)
  simpa using h

/-- Spin polarization vector of a Bob density operator. -/
def spinVec (τ : DensityOperator (Fin 4)) : Fin 3 → ℝ :=
  fun k => (τ.val * Sbasis k).trace.re

lemma spinVec_cohMat {n : Fin 3 → ℝ} (hn : normSq3 n = 1) :
    spinVec ⟨cohMat n, cohMat_posSemidef hn, cohMat_trace hn⟩ = n := by
  ext k
  have ⟨h0, h1, h2⟩ := cohMat_mul_S_trace (n := n)
  fin_cases k
  · simp [spinVec, Sbasis, h0]
  · simp [spinVec, Sbasis, h1]
  · simp [spinVec, Sbasis, h2]

/-- SOS identity for `I₄ - S(n)` when `‖n‖ = 1`. -/
lemma one_sub_Svec_sos {n : Fin 3 → ℝ} (hn : normSq3 n = 1) :
    (1 : Operator (Fin 4)) - Svec n =
      (2⁻¹ : ℂ) • ((P3 - Svec n)ᴴ * (P3 - Svec n)) +
      (2⁻¹ : ℂ) • projVec4 n +
      Matrix.vecMulVec e3vec (star e3vec) := by
  have hP3sq : P3 * P3 = P3 := by
    ext i j; fin_cases i <;> fin_cases j <;>
      simp [P3, Matrix.mul_apply, Fin.sum_univ_four]
  have hPe3 : P3 + Matrix.vecMulVec e3vec (star e3vec) = (1 : Operator (Fin 4)) := by
    ext i j; fin_cases i <;> fin_cases j <;>
      simp [P3, e3vec, Matrix.vecMulVec_apply]
  rw [conjTranspose_sub, P3_herm, Svec_herm, sub_mul, mul_sub, mul_sub,
    hP3sq, P3_mul_Svec, Svec_mul_P3, Svec_sq n, hn]
  simp only [Complex.ofReal_one, one_smul]
  rw [← hPe3]
  ext i j; simp; ring

/-- Key positivity lemma: if `τ` is PSD, then `(τ * (Cᴴ * C)).trace` is real and nonnegative,
and equals `0` iff `C * τ = 0`. -/
lemma trace_mul_conjTranspose_mul_self_eq {n : ℕ} (τ C : Operator (Fin n)) :
    (τ * (Cᴴ * C)).trace = (C * τ * Cᴴ).trace := by
  rw [← Matrix.mul_assoc, Matrix.trace_mul_comm (τ * Cᴴ) C, ← Matrix.mul_assoc]

lemma trace_mul_conjTranspose_mul_self_nonneg {n : ℕ} {τ : Operator (Fin n)}
    (hτ : τ.PosSemidef) (C : Operator (Fin n)) :
    0 ≤ (τ * (Cᴴ * C)).trace := by
  rw [trace_mul_conjTranspose_mul_self_eq]
  exact (hτ.mul_mul_conjTranspose_same C).trace_nonneg

lemma mul_eq_zero_of_trace_mul_conjTranspose_eq_zero {n : ℕ} {τ : Operator (Fin n)}
    (hτ : τ.PosSemidef) {C : Operator (Fin n)} (h0 : (τ * (Cᴴ * C)).trace = 0) :
    C * τ = 0 := by
  have hM : (C * τ * Cᴴ).PosSemidef := hτ.mul_mul_conjTranspose_same C
  have htr : (C * τ * Cᴴ).trace = 0 := by
    rw [← trace_mul_conjTranspose_mul_self_eq, h0]
  have hdiag : ∀ i, (C * τ * Cᴴ) i i = 0 := by
    have hre : ∑ i, ((C * τ * Cᴴ) i i).re = 0 := by
      have := congrArg Complex.re htr
      simpa [Matrix.trace, Matrix.diag] using this
    have hnn : ∀ i ∈ (Finset.univ : Finset (Fin n)), 0 ≤ ((C * τ * Cᴴ) i i).re := fun i _ =>
      (Complex.nonneg_iff.mp (hM.diag_nonneg (i := i))).1
    have hre0 := (Finset.sum_eq_zero_iff_of_nonneg hnn).mp hre
    intro i
    have hi := Complex.nonneg_iff.mp (hM.diag_nonneg (i := i))
    exact Complex.ext (hre0 i (Finset.mem_univ i)) hi.2.symm
  have hmul : τ * Cᴴ = 0 := by
    ext j i
    have hq : star (fun k => star (C i k)) ⬝ᵥ (τ *ᵥ (fun k => star (C i k))) = 0 := by
      convert hdiag i using 1
      simp only [Matrix.mul_apply, dotProduct, Matrix.mulVec, Pi.star_apply, star_star,
        conjTranspose_apply, Finset.mul_sum, Finset.sum_mul]
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun k _ => Finset.sum_congr rfl fun l _ => by ring
    have hv := (hτ.dotProduct_mulVec_zero_iff).mp hq
    have hvj := congrFun hv j
    simpa [Matrix.mul_apply, Matrix.mulVec, dotProduct, conjTranspose_apply] using hvj
  have := congrArg Matrix.conjTranspose hmul
  simpa [conjTranspose_mul, hτ.isHermitian.eq] using this

lemma trace_mul_herm_im_zero {n : ℕ} {A B : Operator (Fin n)}
    (hA : Aᴴ = A) (hB : Bᴴ = B) : (A * B).trace.im = 0 := by
  have h : star (A * B).trace = (A * B).trace := by
    rw [← Matrix.trace_conjTranspose, conjTranspose_mul, hA, hB, Matrix.trace_mul_comm]
  exact Complex.conj_eq_iff_im.mp h

lemma trace_mul_Svec_eq (τ : DensityOperator (Fin 4)) (v : Fin 3 → ℝ) :
    (τ.val * Svec v).trace = (dot3 v (spinVec τ) : ℂ) := by
  have him0 : (τ.val * S0).trace.im = 0 := trace_mul_herm_im_zero τ.prop.1.isHermitian.eq S0_herm
  have him1 : (τ.val * S1).trace.im = 0 := trace_mul_herm_im_zero τ.prop.1.isHermitian.eq S1_herm
  have him2 : (τ.val * S2).trace.im = 0 := trace_mul_herm_im_zero τ.prop.1.isHermitian.eq S2_herm
  have h0 : (τ.val * S0).trace = (spinVec τ 0 : ℂ) := Complex.ext rfl (by simp [him0])
  have h1 : (τ.val * S1).trace = (spinVec τ 1 : ℂ) := Complex.ext rfl (by simp [him1])
  have h2 : (τ.val * S2).trace = (spinVec τ 2 : ℂ) := Complex.ext rfl (by simp [him2])
  simp [Svec, mul_add, Matrix.mul_smul, Matrix.trace_add, Matrix.trace_smul,
    dot3, h0, h1, h2]

lemma dot3_spinVec_le_one (τ : DensityOperator (Fin 4)) {n : Fin 3 → ℝ} (hn : normSq3 n = 1) :
    dot3 n (spinVec τ) ≤ 1 := by
  have h1 : 0 ≤ (τ.val * ((1 : Operator (Fin 4)) - Svec n)).trace := by
    rw [one_sub_Svec_sos hn, mul_add, mul_add, Matrix.mul_smul, Matrix.mul_smul,
      Matrix.trace_add, Matrix.trace_add, Matrix.trace_smul, Matrix.trace_smul]
    have h2 : (0 : ℂ) ≤ (2⁻¹ : ℂ) := by rw [Complex.nonneg_iff]; norm_num
    have ht1 : 0 ≤ (τ.val * ((P3 - Svec n)ᴴ * (P3 - Svec n))).trace :=
      trace_mul_conjTranspose_mul_self_nonneg τ.prop.1 _
    have hproj : projVec4 n = (Matrix.of fun i j => if i = 0 then star (vec4 n j) else 0)ᴴ *
        (Matrix.of fun i j => if i = 0 then star (vec4 n j) else 0) := by
      ext i j; simp [projVec4, Matrix.vecMulVec_apply, Matrix.mul_apply, conjTranspose_apply]
    have he3 : Matrix.vecMulVec e3vec (star e3vec) =
        (Matrix.of fun i j => if i = 0 then star (e3vec j) else 0)ᴴ *
        (Matrix.of fun i j => if i = 0 then star (e3vec j) else 0) := by
      ext i j; simp [Matrix.vecMulVec_apply, Matrix.mul_apply, conjTranspose_apply]
    have ht2 : 0 ≤ (τ.val * projVec4 n).trace := by
      rw [hproj]; exact trace_mul_conjTranspose_mul_self_nonneg τ.prop.1 _
    have ht3 : 0 ≤ (τ.val * Matrix.vecMulVec e3vec (star e3vec)).trace := by
      rw [he3]; exact trace_mul_conjTranspose_mul_self_nonneg τ.prop.1 _
    exact add_nonneg (add_nonneg (mul_nonneg h2 ht1) (mul_nonneg h2 ht2)) ht3
  have hval : (τ.val * ((1 : Operator (Fin 4)) - Svec n)).trace =
      ((1 - dot3 n (spinVec τ) : ℝ) : ℂ) := by
    rw [mul_sub, mul_one, Matrix.trace_sub, τ.prop.2, trace_mul_Svec_eq]
    simp
  rw [hval, Complex.nonneg_iff, Complex.ofReal_re] at h1
  linarith [h1.1]

lemma normSq3_nonneg (v : Fin 3 → ℝ) : 0 ≤ normSq3 v := by
  unfold normSq3 dot3
  nlinarith

lemma normSq3_spinVec_le_one (τ : DensityOperator (Fin 4)) :
    normSq3 (spinVec τ) ≤ 1 := by
  set m := spinVec τ
  by_cases hm : normSq3 m = 0
  · linarith
  · have hpos : 0 < normSq3 m := lt_of_le_of_ne (normSq3_nonneg m) (Ne.symm hm)
    set r := Real.sqrt (normSq3 m)
    have hr : 0 < r := Real.sqrt_pos.mpr hpos
    have hr2 : r * r = normSq3 m := Real.mul_self_sqrt hpos.le
    set n : Fin 3 → ℝ := fun k => m k / r
    have hn : normSq3 n = 1 := by
      simp only [normSq3, dot3, n]
      field_simp [hr.ne']
      unfold normSq3 dot3 at hr2
      linarith
    have hle := dot3_spinVec_le_one τ hn
    have hdot : dot3 n m = r := by
      simp only [dot3, n]
      field_simp [hr.ne']
      unfold normSq3 dot3 at hr2
      linarith
    rw [hdot] at hle
    have : r * r ≤ 1 := by nlinarith
    linarith

/-- Rank-1 factorization identity for `cohMat n` using column `0` or column `1`. -/
lemma cohMat_col0_mul {n : Fin 3 → ℝ} (h1 : normSq3 n = 1) (i j : Fin 4) :
    cohMat n 0 0 * cohMat n i j = cohMat n i 0 * cohMat n 0 j := by
  have hn2 : (n 2 : ℂ) ^ 2 = 1 - (n 0 : ℂ) ^ 2 - (n 1 : ℂ) ^ 2 := by
    have : (n 0 : ℂ) * n 0 + (n 1 : ℂ) * n 1 + (n 2 : ℂ) * n 2 = 1 := by exact_mod_cast h1
    linear_combination this
  have hcoh : cohMat n = (2⁻¹ : ℂ) • (P3 - projVec4 n + Svec n) := by
    rw [cohMat, Svec_sq, h1]; simp
  rw [hcoh]
  fin_cases i <;> fin_cases j <;>
    simp [P3, projVec4, vec4, Svec, S0, S1, S2, Matrix.vecMulVec_apply]
  all_goals (try ring)
  all_goals (ring_nf; simp [I_sq, hn2]; ring)

lemma cohMat_col1_mul {n : Fin 3 → ℝ} (h1 : normSq3 n = 1) (i j : Fin 4) :
    cohMat n 1 1 * cohMat n i j = cohMat n i 1 * cohMat n 1 j := by
  have hn2 : (n 2 : ℂ) ^ 2 = 1 - (n 0 : ℂ) ^ 2 - (n 1 : ℂ) ^ 2 := by
    have : (n 0 : ℂ) * n 0 + (n 1 : ℂ) * n 1 + (n 2 : ℂ) * n 2 = 1 := by exact_mod_cast h1
    linear_combination this
  have hcoh : cohMat n = (2⁻¹ : ℂ) • (P3 - projVec4 n + Svec n) := by
    rw [cohMat, Svec_sq, h1]; simp
  rw [hcoh]
  fin_cases i <;> fin_cases j <;>
    simp [P3, projVec4, vec4, Svec, S0, S1, S2, Matrix.vecMulVec_apply]
  all_goals (try ring)
  all_goals (ring_nf; simp [I_sq, hn2]; ring)

lemma cohMat_rank1_minor {n : Fin 3 → ℝ} (h1 : normSq3 n = 1) (i j k l : Fin 4) :
    cohMat n i k * cohMat n l j = cohMat n i j * cohMat n l k := by
  have h01 : cohMat n 0 0 ≠ 0 ∨ cohMat n 1 1 ≠ 0 := by
    have hcoh : cohMat n = (2⁻¹ : ℂ) • (P3 - projVec4 n + Svec n) := by
      rw [cohMat, Svec_sq, h1]; simp
    by_contra h
    push Not at h
    have h0 := congrArg Complex.re h.1
    have h1' := congrArg Complex.re h.2
    simp [hcoh, P3, projVec4, vec4, Svec, S0, S1, S2, Matrix.vecMulVec_apply] at h0 h1'
    have : normSq3 n = n 0 * n 0 + n 1 * n 1 + n 2 * n 2 := rfl
    nlinarith
  rcases h01 with hc | hc
  · apply mul_left_cancel₀ (mul_ne_zero hc hc)
    calc (cohMat n 0 0 * cohMat n 0 0) * (cohMat n i k * cohMat n l j)
        = (cohMat n 0 0 * cohMat n i k) * (cohMat n 0 0 * cohMat n l j) := by ring
      _ = (cohMat n i 0 * cohMat n 0 k) * (cohMat n l 0 * cohMat n 0 j) := by
            rw [cohMat_col0_mul h1 i k, cohMat_col0_mul h1 l j]
      _ = (cohMat n i 0 * cohMat n 0 j) * (cohMat n l 0 * cohMat n 0 k) := by ring
      _ = (cohMat n 0 0 * cohMat n i j) * (cohMat n 0 0 * cohMat n l k) := by
            rw [← cohMat_col0_mul h1 i j, ← cohMat_col0_mul h1 l k]
      _ = (cohMat n 0 0 * cohMat n 0 0) * (cohMat n i j * cohMat n l k) := by ring
  · apply mul_left_cancel₀ (mul_ne_zero hc hc)
    calc (cohMat n 1 1 * cohMat n 1 1) * (cohMat n i k * cohMat n l j)
        = (cohMat n 1 1 * cohMat n i k) * (cohMat n 1 1 * cohMat n l j) := by ring
      _ = (cohMat n i 1 * cohMat n 1 k) * (cohMat n l 1 * cohMat n 1 j) := by
            rw [cohMat_col1_mul h1 i k, cohMat_col1_mul h1 l j]
      _ = (cohMat n i 1 * cohMat n 1 j) * (cohMat n l 1 * cohMat n 1 k) := by ring
      _ = (cohMat n 1 1 * cohMat n i j) * (cohMat n 1 1 * cohMat n l k) := by
            rw [← cohMat_col1_mul h1 i j, ← cohMat_col1_mul h1 l k]
      _ = (cohMat n 1 1 * cohMat n 1 1) * (cohMat n i j * cohMat n l k) := by ring

/-- Step 2 Rigidity: any Bob density operator with `‖spinVec τ‖ = 1` is `cohMat (spinVec τ)`. -/
lemma eq_cohMat_of_normSq3_spinVec_eq_one (τ : DensityOperator (Fin 4))
    (h1 : normSq3 (spinVec τ) = 1) :
    τ.val = cohMat (spinVec τ) := by
  set n := spinVec τ
  have htr0 : (τ.val * ((1 : Operator (Fin 4)) - Svec n)).trace = 0 := by
    rw [mul_sub, mul_one, Matrix.trace_sub, τ.prop.2, trace_mul_Svec_eq]
    have hdot : dot3 n n = 1 := h1
    rw [hdot]; simp
  have hproj : projVec4 n = (Matrix.of fun i j => if i = 0 then star (vec4 n j) else 0)ᴴ *
      (Matrix.of fun i j => if i = 0 then star (vec4 n j) else 0) := by
    ext i j; simp [projVec4, Matrix.vecMulVec_apply, Matrix.mul_apply, conjTranspose_apply]
  have he3 : Matrix.vecMulVec e3vec (star e3vec) =
      (Matrix.of fun i j => if i = 0 then star (e3vec j) else 0)ᴴ *
      (Matrix.of fun i j => if i = 0 then star (e3vec j) else 0) := by
    ext i j; simp [Matrix.vecMulVec_apply, Matrix.mul_apply, conjTranspose_apply]
  have ht1 : 0 ≤ (τ.val * ((P3 - Svec n)ᴴ * (P3 - Svec n))).trace :=
    trace_mul_conjTranspose_mul_self_nonneg τ.prop.1 _
  have ht2 : 0 ≤ (τ.val * projVec4 n).trace := by
    rw [hproj]; exact trace_mul_conjTranspose_mul_self_nonneg τ.prop.1 _
  have ht3 : 0 ≤ (τ.val * Matrix.vecMulVec e3vec (star e3vec)).trace := by
    rw [he3]; exact trace_mul_conjTranspose_mul_self_nonneg τ.prop.1 _
  rw [one_sub_Svec_sos h1, mul_add, mul_add, Matrix.mul_smul, Matrix.mul_smul,
    Matrix.trace_add, Matrix.trace_add, Matrix.trace_smul, Matrix.trace_smul] at htr0
  have h1' := Complex.nonneg_iff.mp ht1
  have h2' := Complex.nonneg_iff.mp ht2
  have h3' := Complex.nonneg_iff.mp ht3
  have hre : (2⁻¹ : ℝ) * (τ.val * ((P3 - Svec n)ᴴ * (P3 - Svec n))).trace.re +
      (2⁻¹ : ℝ) * (τ.val * projVec4 n).trace.re +
      (τ.val * Matrix.vecMulVec e3vec (star e3vec)).trace.re = 0 := by
    have := congrArg Complex.re htr0
    simp only [Complex.add_re, smul_eq_mul, Complex.mul_re, Complex.zero_re] at this
    have hinv_re : (2⁻¹ : ℂ).re = 2⁻¹ := by norm_num
    have hinv_im : (2⁻¹ : ℂ).im = 0 := by norm_num
    rw [hinv_re, hinv_im] at this
    linarith
  have ht1_0 : (τ.val * ((P3 - Svec n)ᴴ * (P3 - Svec n))).trace = 0 :=
    Complex.ext (by simp only [Complex.zero_re]; linarith [h1'.1, h2'.1, h3'.1]) h1'.2.symm
  have ht3_0 : (τ.val * Matrix.vecMulVec e3vec (star e3vec)).trace = 0 :=
    Complex.ext (by simp only [Complex.zero_re]; linarith [h1'.1, h2'.1, h3'.1]) h3'.2.symm
  have hC1 : (P3 - Svec n) * τ.val = 0 :=
    mul_eq_zero_of_trace_mul_conjTranspose_eq_zero τ.prop.1 ht1_0
  have hC3 : (Matrix.of fun i j : Fin 4 => if i = 0 then star (e3vec j) else 0) * τ.val = 0 := by
    rw [he3] at ht3_0
    exact mul_eq_zero_of_trace_mul_conjTranspose_eq_zero τ.prop.1 ht3_0
  have hrow3 : ∀ j, τ.val 3 j = 0 := by
    intro j
    have := congrFun (congrFun hC3 0) j
    simpa [Matrix.mul_apply, e3vec, Fin.sum_univ_four] using this
  have hP3τ : P3 * τ.val = τ.val := by
    ext i j
    fin_cases i <;> simp [P3, Matrix.mul_apply, Fin.sum_univ_four, hrow3]
  have hSτ : Svec n * τ.val = τ.val := by
    have : P3 * τ.val - Svec n * τ.val = 0 := by simpa [sub_mul] using hC1
    rw [hP3τ] at this
    exact (sub_eq_zero.mp this).symm
  have hcohτ : cohMat n * τ.val = τ.val := by
    simp only [cohMat, smul_mul_assoc, add_mul, Matrix.mul_assoc, hSτ]
    ext i j; simp; ring
  have hτcoh : τ.val * cohMat n = τ.val := by
    have := congrArg Matrix.conjTranspose hcohτ
    simpa [conjTranspose_mul, τ.prop.1.isHermitian.eq, cohMat_herm] using this
  have hrank1 : cohMat n * τ.val * cohMat n = (cohMat n * τ.val).trace • cohMat n := by
    ext i j
    simp only [Matrix.mul_apply, Matrix.smul_apply, smul_eq_mul, Matrix.trace, Matrix.diag]
    calc ∑ l, (∑ k, cohMat n i k * τ.val k l) * cohMat n l j
        = ∑ l, ∑ k, (cohMat n i k * cohMat n l j) * τ.val k l := by
            simp_rw [Finset.sum_mul]
            refine Finset.sum_congr rfl fun l _ => Finset.sum_congr rfl fun k _ => by ring
      _ = ∑ l, ∑ k, (cohMat n i j * cohMat n l k) * τ.val k l := by
            refine Finset.sum_congr rfl fun l _ => Finset.sum_congr rfl fun k _ => by
              rw [cohMat_rank1_minor h1]
      _ = (∑ l, ∑ k, cohMat n l k * τ.val k l) * cohMat n i j := by
            simp_rw [Finset.sum_mul]
            refine Finset.sum_congr rfl fun l _ => Finset.sum_congr rfl fun k _ => by ring
  calc τ.val = cohMat n * τ.val * cohMat n := by rw [hcohτ, hτcoh]
    _ = (cohMat n * τ.val).trace • cohMat n := hrank1
    _ = τ.val.trace • cohMat n := by rw [hcohτ]
    _ = cohMat n := by rw [τ.prop.2, one_smul]

/-- Uniform entry bound on any Bob density operator. -/
lemma densityOperator_entry_norm_le {d : ℕ} (τ : DensityOperator (Fin d)) (i j : Fin d) :
    ‖τ.val i j‖ ≤ 2 := by
  have hdiag_le : ∀ k, (τ.val k k).re ≤ 1 := by
    intro k
    have hsum : ∑ m, (τ.val m m).re = 1 := by
      have := congrArg Complex.re τ.prop.2
      simpa [Matrix.trace, Matrix.diag] using this
    have hnn : ∀ m ∈ Finset.univ, 0 ≤ (τ.val m m).re := fun m _ =>
      (Complex.nonneg_iff.mp (τ.prop.1.diag_nonneg (i := m))).1
    have := Finset.single_le_sum hnn (Finset.mem_univ k)
    linarith
  by_cases hij : i = j
  · subst hij
    have hnn := Complex.nonneg_iff.mp (τ.prop.1.diag_nonneg (i := i))
    have hnorm := Complex.norm_le_abs_re_add_abs_im (τ.val i i)
    rw [← hnn.2, abs_zero, add_zero, abs_of_nonneg hnn.1] at hnorm
    linarith [hdiag_le i]
  · have hquad : ∀ c : ℂ, 0 ≤ (τ.val i i + c * star c * τ.val j j +
        c * τ.val i j + star c * star (τ.val i j)).re := by
      intro c
      let v : Fin d → ℂ := fun k => (if k = i then 1 else 0) + (if k = j then c else 0)
      have hv := Complex.nonneg_iff.mp (τ.prop.1.dotProduct_mulVec_nonneg v)
      have hH : τ.val j i = star (τ.val i j) := by
        have := congrFun (congrFun τ.prop.1.isHermitian.eq j) i
        simpa [conjTranspose_apply] using this.symm
      have hexp : star v ⬝ᵥ (τ.val *ᵥ v) =
          τ.val i i + c * star c * τ.val j j + c * τ.val i j + star c * star (τ.val i j) := by
        have hmv : ∀ k, (τ.val *ᵥ v) k = τ.val k i + τ.val k j * c := fun k => by
          simp [v, Matrix.mulVec, dotProduct, mul_add, Finset.sum_add_distrib]
        simp only [dotProduct, hmv, v, Pi.star_apply, star_add]
        simp only [apply_ite star, star_one, star_zero, add_mul, Finset.sum_add_distrib,
          ite_mul, one_mul, zero_mul, Finset.sum_ite_eq', Finset.mem_univ, ↓reduceIte, hH]
        ring
      rw [hexp] at hv
      exact hv.1
    have hp1 := hquad 1
    have hm1 := hquad (-1)
    have hpi := hquad I
    have hmi := hquad (-I)
    simp only [star_one, one_mul, star_neg, neg_mul, Complex.star_def, Complex.conj_I,
      mul_neg, I_mul_I, neg_neg, Complex.add_re, Complex.mul_re, Complex.neg_re,
      Complex.I_re, Complex.I_im, Complex.conj_re, Complex.conj_im] at hp1 hm1 hpi hmi
    have hi := hdiag_le i
    have hj := hdiag_le j
    have hre : |(τ.val i j).re| ≤ 1 := abs_le.mpr ⟨by linarith, by linarith⟩
    have him : |(τ.val i j).im| ≤ 1 := abs_le.mpr ⟨by linarith, by linarith⟩
    have hnorm := Complex.norm_le_abs_re_add_abs_im (τ.val i j)
    linarith

/-- Classification of 2×2 Hermitian projections. -/
lemma proj_fin2_dichotomy {E : Operator (Fin 2)} (hE : E.PosSemidef) (hid : E * E = E) :
    E = 0 ∨ E = 1 ∨ ∃ v : Fin 3 → ℝ, normSq3 v = 1 ∧ E = Pvec v := by
  have hH := hE.isHermitian.eq
  have h00_im : (E 0 0).im = 0 := (Complex.nonneg_iff.mp (hE.diag_nonneg (i := 0))).2.symm
  have h11_im : (E 1 1).im = 0 := (Complex.nonneg_iff.mp (hE.diag_nonneg (i := 1))).2.symm
  have h10 : E 1 0 = star (E 0 1) := by
    have := congrFun (congrFun hH 1) 0
    simpa [conjTranspose_apply] using this.symm
  set p := (E 0 0).re
  set q := (E 1 1).re
  set u := (E 0 1).re
  set w := (E 0 1).im
  have hE00 : E 0 0 = (p : ℂ) := Complex.ext rfl h00_im
  have hE11 : E 1 1 = (q : ℂ) := Complex.ext rfl h11_im
  have hE01 : E 0 1 = (u : ℂ) + (w : ℂ) * I := (Complex.re_add_im (E 0 1)).symm
  have hE10 : E 1 0 = (u : ℂ) - (w : ℂ) * I := by
    rw [h10, hE01]; simp [sub_eq_add_neg]
  have hid00 : p * p + u * u + w * w = p := by
    have := congrArg Complex.re (congrFun (congrFun hid 0) 0)
    simp [Matrix.mul_apply, Fin.sum_univ_two, hE00, hE01, hE10] at this
    linarith
  have hid11 : q * q + u * u + w * w = q := by
    have := congrArg Complex.re (congrFun (congrFun hid 1) 1)
    simp [Matrix.mul_apply, Fin.sum_univ_two, hE11, hE01, hE10] at this
    linarith
  have hid01_re : (p + q) * u = u := by
    have := congrArg Complex.re (congrFun (congrFun hid 0) 1)
    simp [Matrix.mul_apply, Fin.sum_univ_two, hE00, hE11, hE01] at this
    linarith
  have hid01_im : (p + q) * w = w := by
    have := congrArg Complex.im (congrFun (congrFun hid 0) 1)
    simp [Matrix.mul_apply, Fin.sum_univ_two, hE00, hE11, hE01] at this
    linarith
  by_cases huw : u = 0 ∧ w = 0
  · obtain ⟨hu0, hw0⟩ := huw
    have hp : p = 0 ∨ p = 1 := by
      have : p * (p - 1) = 0 := by nlinarith
      rcases mul_eq_zero.mp this with h | h <;> [left; right] <;> linarith
    have hq : q = 0 ∨ q = 1 := by
      have : q * (q - 1) = 0 := by nlinarith
      rcases mul_eq_zero.mp this with h | h <;> [left; right] <;> linarith
    rcases hp with hp0 | hp1 <;> rcases hq with hq0 | hq1
    · left; ext i j; fin_cases i <;> fin_cases j <;> simp [hE00, hE11, hE01, hE10, hp0, hq0, hu0, hw0]
    · right; right; refine ⟨![0, 0, -1], by simp [normSq3, dot3], ?_⟩
      ext i j; fin_cases i <;> fin_cases j <;>
        simp [hE00, hE11, hE01, hE10, hp0, hq1, hu0, hw0, Pvec, σ0, σ1, σ2] <;> norm_num
    · right; right; refine ⟨![0, 0, 1], by simp [normSq3, dot3], ?_⟩
      ext i j; fin_cases i <;> fin_cases j <;>
        simp [hE00, hE11, hE01, hE10, hp1, hq0, hu0, hw0, Pvec, σ0, σ1, σ2] <;> norm_num
    · right; left; ext i j; fin_cases i <;> fin_cases j <;> simp [hE00, hE11, hE01, hE10, hp1, hq1, hu0, hw0]
  · have hpq : p + q = 1 := by
      by_cases hu : u ≠ 0
      · exact mul_right_cancel₀ hu (by linarith)
      · push Not at hu
        have hw : w ≠ 0 := fun hw => huw ⟨hu, hw⟩
        exact mul_right_cancel₀ hw (by linarith)
    right; right
    refine ⟨![2 * u, -2 * w, p - q], ?_, ?_⟩
    · simp only [normSq3, dot3, Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val]
      nlinarith
    · ext i j; fin_cases i <;> fin_cases j <;>
        simp [hE00, hE11, hE01, hE10, Pvec, σ0, σ1, σ2] <;>
        apply Complex.ext <;> simp <;> linarith

/-- Every projective measurement on a qubit is either trivial (one effect is `1`)
or binary rank-1 (`{Pvec v, Pvec (-v)}`) plus zero effects. -/
lemma projective_fin2_classify (M : Measurement 2) (hM : M.IsProjective) :
    (∃ a0, M.effect a0 = 1 ∧ ∀ b, b ≠ a0 → M.effect b = 0) ∨
    (∃ a1 a2, a1 ≠ a2 ∧ ∃ v : Fin 3 → ℝ, normSq3 v = 1 ∧
      M.effect a1 = Pvec v ∧ M.effect a2 = Pvec (-v) ∧
      ∀ b, b ≠ a1 → b ≠ a2 → M.effect b = 0) := by
  by_cases h1 : ∃ a0, M.effect a0 = 1
  · left
    obtain ⟨a0, ha0⟩ := h1
    refine ⟨a0, ha0, fun b hb => ?_⟩
    have := hM.2 a0 b hb.symm
    simpa [ha0] using this
  · push Not at h1
    right
    have htr_sum : ∑ a, (M.effect a).trace.re = 2 := by
      have h := congrArg (fun X : Operator (Fin 2) => X.trace.re) M.complete
      have hsum_tr : (∑ a, M.effect a).trace = ∑ a, (M.effect a).trace := by
        simp only [Matrix.trace, Matrix.diag, Matrix.sum_apply]
        rw [Finset.sum_comm]
      rw [hsum_tr, Complex.re_sum] at h
      simpa [Matrix.trace, Matrix.diag] using h
    have htr_each : ∀ a, M.effect a = 0 ∨
        ∃ v : Fin 3 → ℝ, normSq3 v = 1 ∧ M.effect a = Pvec v := by
      intro a
      rcases proj_fin2_dichotomy (M.positive a) (hM.1 a) with h | h | h
      · exact Or.inl h
      · exact (h1 a h).elim
      · exact Or.inr h
    have hPvec_tr : ∀ v : Fin 3 → ℝ, (Pvec v).trace = 1 := by
      intro v
      simp [Pvec, σ0, σ1, σ2, Matrix.trace, Matrix.diag, Fin.sum_univ_two]
      ring
    have htr_val : ∀ a, (M.effect a).trace.re = if M.effect a = 0 then 0 else 1 := by
      intro a
      rcases htr_each a with h0 | ⟨v, _, hv⟩
      · simp [h0]
      · have hne : M.effect a ≠ 0 := by
          intro hzero
          have ht : (1 : ℂ) = 0 := by
            rw [← hPvec_tr v, ← hv, hzero, Matrix.trace_zero]
          exact one_ne_zero ht
        rw [if_neg hne, hv, hPvec_tr v, Complex.one_re]
    let S := Finset.univ.filter (fun a => M.effect a ≠ 0)
    have hcard : S.card = 2 := by
      have : (S.card : ℝ) = 2 := by
        calc (S.card : ℝ)
            = ∑ a ∈ S, (1 : ℝ) := by simp
          _ = ∑ a, if M.effect a ≠ 0 then (1 : ℝ) else 0 := by
                rw [Finset.sum_filter]
          _ = ∑ a, if M.effect a = 0 then (0 : ℝ) else 1 := by
                refine Finset.sum_congr rfl fun a _ => by by_cases h : M.effect a = 0 <;> simp [h]
          _ = ∑ a, (M.effect a).trace.re := by simp_rw [htr_val]
          _ = 2 := htr_sum
      exact_mod_cast this
    obtain ⟨a1, a2, hne, hS⟩ := Finset.card_eq_two.mp hcard
    have ha1_mem : a1 ∈ S := by rw [hS]; simp
    have hother : ∀ b, b ≠ a1 → b ≠ a2 → M.effect b = 0 := by
      intro b hb1 hb2
      by_contra hne0
      have hbS : b ∈ S := Finset.mem_filter.mpr ⟨Finset.mem_univ _, hne0⟩
      rw [hS] at hbS
      simp [hb1, hb2] at hbS
    have ha1_ne : M.effect a1 ≠ 0 := (Finset.mem_filter.mp ha1_mem).2
    rcases htr_each a1 with h0 | ⟨v, hv, ha1⟩
    · exact (ha1_ne h0).elim
    · have hsum2 : M.effect a1 + M.effect a2 = 1 := by
        rw [← M.complete]
        calc M.effect a1 + M.effect a2
            = ∑ a ∈ ({a1, a2} : Finset _), M.effect a := by simp [hne]
          _ = ∑ a ∈ S, M.effect a := by rw [hS]
          _ = ∑ a, M.effect a := by
                apply Finset.sum_subset (Finset.subset_univ _)
                intro b _ hb
                simp only [S, Finset.mem_filter, Finset.mem_univ, true_and, not_not] at hb
                exact hb
      have ha2 : M.effect a2 = Pvec (-v) := by
        have hsumP : Pvec v + Pvec (-v) = 1 := by
          ext i j; fin_cases i <;> fin_cases j <;>
            simp [Pvec, σ0, σ1, σ2] <;> ring
        have : M.effect a2 = 1 - Pvec v := by
          rw [← hsum2, ha1]; abel
        rw [this, ← hsumP]; abel
      exact ⟨a1, a2, hne, v, hv, ha1, ha2, hother⟩

/-! ### Section 2: `SO(3)` action, spherical measure `σ`, and Master Spherical Integral Formula -/

section SphereAndSO3

open scoped Pointwise

abbrev E3 := EuclideanSpace ℝ (Fin 3)
abbrev Sph2 := Metric.sphere (0 : E3) 1
abbrev SO3 := Matrix.specialOrthogonalGroup (Fin 3) ℝ

lemma normSq3_eq_norm_sq (x : E3) : normSq3 (fun i => x i) = ‖x‖ ^ 2 := by
  rw [EuclideanSpace.norm_sq_eq]
  simp [normSq3, dot3, Fin.sum_univ_three, sq]

lemma mem_Sph2_iff (x : E3) : x ∈ Sph2 ↔ normSq3 (fun i => x i) = 1 := by
  rw [Metric.mem_sphere, dist_zero_right, normSq3_eq_norm_sq]
  constructor
  · intro h; rw [h]; norm_num
  · intro h; nlinarith [norm_nonneg x]

lemma Sph2_normSq3 (x : Sph2) : normSq3 (fun i => x.1 i) = 1 :=
  (mem_Sph2_iff x.1).mp x.2

/-- Construct a point of `Sph2` from a unit vector in `Fin 3 → ℝ`. -/
def toSph2 (v : Fin 3 → ℝ) (hv : normSq3 v = 1) : Sph2 :=
  ⟨WithLp.toLp 2 v, (mem_Sph2_iff _).mpr hv⟩

/-- Map `Fin 4 → Fin 3` for the top-left `3×3` block. -/
def fin4To3 (i : Fin 4) : Fin 3 :=
  match i.1 with
  | 0 => 0
  | 1 => 1
  | 2 => 2
  | _ => 0

/-- Embedding of a `3×3` real matrix into `Operator (Fin 4)` (zero on row/col 3). -/
def embed4 (R : Matrix (Fin 3) (Fin 3) ℝ) : Operator (Fin 4) :=
  Matrix.of fun i j =>
    if i = 3 ∨ j = 3 then 0 else (R (fin4To3 i) (fin4To3 j) : ℂ)

lemma embed4_conjTranspose (R : Matrix (Fin 3) (Fin 3) ℝ) :
    (embed4 R)ᴴ = embed4 Rᵀ := by
  ext i j
  simp only [conjTranspose_apply, embed4, Matrix.of_apply, Matrix.transpose_apply]
  by_cases hi : i = 3 <;> by_cases hj : j = 3 <;> simp [hi, hj]

lemma embed4_mul_embed4 (A B : Matrix (Fin 3) (Fin 3) ℝ) :
    embed4 A * embed4 B = embed4 (A * B) := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [embed4, fin4To3, Matrix.mul_apply, Fin.sum_univ_four, Fin.sum_univ_three]

lemma embed4_one : embed4 (1 : Matrix (Fin 3) (Fin 3) ℝ) = P3 := by
  ext i j; fin_cases i <;> fin_cases j <;> simp [embed4, fin4To3, P3]

lemma orth_transpose_mul_self {R : Matrix (Fin 3) (Fin 3) ℝ}
    (hR : R ∈ Matrix.orthogonalGroup (Fin 3) ℝ) : Rᵀ * R = 1 :=
  (Matrix.mem_orthogonalGroup_iff' (A := R)).mp hR

lemma orth_mul_transpose {R : Matrix (Fin 3) (Fin 3) ℝ}
    (hR : R ∈ Matrix.orthogonalGroup (Fin 3) ℝ) : R * Rᵀ = 1 :=
  (Matrix.mem_orthogonalGroup_iff (A := R)).mp hR

lemma SO3_det_eq_one (R : SO3) : R.1.det = 1 :=
  ((Matrix.mem_specialOrthogonalGroup_iff (A := R.1)).mp R.2).2

lemma SO3_adjugate_eq_transpose (R : SO3) : R.1.adjugate = R.1ᵀ := by
  have h1 : R.1 * R.1.adjugate = 1 := by
    rw [Matrix.mul_adjugate, SO3_det_eq_one R, one_smul]
  have h2 : R.1ᵀ * R.1 = 1 := orth_transpose_mul_self R.2.1
  calc R.1.adjugate = 1 * R.1.adjugate := (one_mul _).symm
    _ = (R.1ᵀ * R.1) * R.1.adjugate := by rw [h2]
    _ = R.1ᵀ * (R.1 * R.1.adjugate) := Matrix.mul_assoc _ _ _
    _ = R.1ᵀ := by rw [h1, mul_one]

/-- `SO(3)` covariance of the Cartesian spin-1 generators: `R S(v) Rᵀ = S(R v)`. -/
lemma embed4_mul_Svec_mul_conjTranspose (R : SO3) (v : Fin 3 → ℝ) :
    embed4 R.1 * Svec v * (embed4 R.1)ᴴ = Svec (R.1 *ᵥ v) := by
  have hadj := SO3_adjugate_eq_transpose R
  have hc : ∀ (i j : Fin 3), R.1.adjugate j i = R.1 i j := fun i j => by
    have := congrFun (congrFun hadj j) i
    simpa [Matrix.transpose_apply] using this
  have hc00 : R.1 1 1 * R.1 2 2 - R.1 1 2 * R.1 2 1 = R.1 0 0 := by
    have := hc 0 0; simp [Matrix.adjugate_fin_three] at this; linarith
  have hc01 : R.1 1 2 * R.1 2 0 - R.1 1 0 * R.1 2 2 = R.1 0 1 := by
    have := hc 0 1; simp [Matrix.adjugate_fin_three] at this; linarith
  have hc02 : R.1 1 0 * R.1 2 1 - R.1 1 1 * R.1 2 0 = R.1 0 2 := by
    have := hc 0 2; simp [Matrix.adjugate_fin_three] at this; linarith
  have hc10 : R.1 2 1 * R.1 0 2 - R.1 2 2 * R.1 0 1 = R.1 1 0 := by
    have := hc 1 0; simp [Matrix.adjugate_fin_three] at this; linarith
  have hc11 : R.1 2 2 * R.1 0 0 - R.1 2 0 * R.1 0 2 = R.1 1 1 := by
    have := hc 1 1; simp [Matrix.adjugate_fin_three] at this; linarith
  have hc12 : R.1 2 0 * R.1 0 1 - R.1 2 1 * R.1 0 0 = R.1 1 2 := by
    have := hc 1 2; simp [Matrix.adjugate_fin_three] at this; linarith
  have hc20 : R.1 0 1 * R.1 1 2 - R.1 0 2 * R.1 1 1 = R.1 2 0 := by
    have := hc 2 0; simp [Matrix.adjugate_fin_three] at this; linarith
  have hc21 : R.1 0 2 * R.1 1 0 - R.1 0 0 * R.1 1 2 = R.1 2 1 := by
    have := hc 2 1; simp [Matrix.adjugate_fin_three] at this; linarith
  have hc22 : R.1 0 0 * R.1 1 1 - R.1 0 1 * R.1 1 0 = R.1 2 2 := by
    have := hc 2 2; simp [Matrix.adjugate_fin_three] at this; linarith
  have hC00 : (R.1 1 1 : ℂ) * R.1 2 2 - R.1 1 2 * R.1 2 1 = R.1 0 0 := by exact_mod_cast hc00
  have hC01 : (R.1 1 2 : ℂ) * R.1 2 0 - R.1 1 0 * R.1 2 2 = R.1 0 1 := by exact_mod_cast hc01
  have hC02 : (R.1 1 0 : ℂ) * R.1 2 1 - R.1 1 1 * R.1 2 0 = R.1 0 2 := by exact_mod_cast hc02
  have hC10 : (R.1 2 1 : ℂ) * R.1 0 2 - R.1 2 2 * R.1 0 1 = R.1 1 0 := by exact_mod_cast hc10
  have hC11 : (R.1 2 2 : ℂ) * R.1 0 0 - R.1 2 0 * R.1 0 2 = R.1 1 1 := by exact_mod_cast hc11
  have hC12 : (R.1 2 0 : ℂ) * R.1 0 1 - R.1 2 1 * R.1 0 0 = R.1 1 2 := by exact_mod_cast hc12
  have hC20 : (R.1 0 1 : ℂ) * R.1 1 2 - R.1 0 2 * R.1 1 1 = R.1 2 0 := by exact_mod_cast hc20
  have hC21 : (R.1 0 2 : ℂ) * R.1 1 0 - R.1 0 0 * R.1 1 2 = R.1 2 1 := by exact_mod_cast hc21
  have hC22 : (R.1 0 0 : ℂ) * R.1 1 1 - R.1 0 1 * R.1 1 0 = R.1 2 2 := by exact_mod_cast hc22
  rw [embed4_conjTranspose]
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [embed4, fin4To3, Svec, S0, S1, S2, Matrix.mul_apply, Matrix.mulVec, dotProduct,
      Matrix.transpose_apply, Fin.sum_univ_four, Fin.sum_univ_three]
  all_goals
    first
    | (rw [← hC00, ← hC01, ← hC02]; ring; done)
    | (rw [← hC10, ← hC11, ← hC12]; ring; done)
    | (rw [← hC20, ← hC21, ← hC22]; ring; done)
    | (ring; done)

lemma embed4_mul_cohMat_mul_conjTranspose (R : SO3) (n : Fin 3 → ℝ) :
    embed4 R.1 * cohMat n * (embed4 R.1)ᴴ = cohMat (R.1 *ᵥ n) := by
  have hRR : (embed4 R.1)ᴴ * embed4 R.1 = P3 := by
    rw [embed4_conjTranspose, embed4_mul_embed4, orth_transpose_mul_self R.2.1, embed4_one]
  have hS := embed4_mul_Svec_mul_conjTranspose R n
  have hS2 : embed4 R.1 * (Svec n * Svec n) * (embed4 R.1)ᴴ =
      Svec (R.1 *ᵥ n) * Svec (R.1 *ᵥ n) := by
    rw [← hS]
    calc embed4 R.1 * (Svec n * Svec n) * (embed4 R.1)ᴴ
        = embed4 R.1 * (Svec n * (P3 * Svec n)) * (embed4 R.1)ᴴ := by rw [P3_mul_Svec]
      _ = (embed4 R.1 * Svec n * (embed4 R.1)ᴴ) * (embed4 R.1 * Svec n * (embed4 R.1)ᴴ) := by
            rw [← hRR]; simp only [Matrix.mul_assoc]
  simp only [cohMat, Matrix.mul_smul, smul_mul_assoc, mul_add, add_mul, hS, hS2]

/-- Action of an orthogonal matrix `R ∈ O(3)` as a `LinearIsometryEquiv` on `E3`. -/
def orthToLinIso (R : Matrix (Fin 3) (Fin 3) ℝ) (hR : R ∈ Matrix.orthogonalGroup (Fin 3) ℝ) :
    E3 ≃ₗᵢ[ℝ] E3 where
  toFun x := WithLp.toLp 2 (R *ᵥ x.ofLp)
  invFun x := WithLp.toLp 2 (Rᵀ *ᵥ x.ofLp)
  map_add' x y := by
    ext i; simp [Matrix.mulVec_add]
  map_smul' c x := by
    ext i; simp [Matrix.mulVec_smul]
  left_inv x := by
    ext i
    have h := orth_transpose_mul_self hR
    change (Rᵀ *ᵥ (R *ᵥ x.ofLp)) i = x.ofLp i
    rw [Matrix.mulVec_mulVec, h, Matrix.one_mulVec]
  right_inv x := by
    ext i
    have h := orth_mul_transpose hR
    change (R *ᵥ (Rᵀ *ᵥ x.ofLp)) i = x.ofLp i
    rw [Matrix.mulVec_mulVec, h, Matrix.one_mulVec]
  norm_map' x := by
    have h := orth_transpose_mul_self hR
    have hsq : ‖WithLp.toLp 2 (R *ᵥ x.ofLp)‖ ^ 2 = ‖x‖ ^ 2 := by
      rw [← normSq3_eq_norm_sq, ← normSq3_eq_norm_sq]
      have hd : dotProduct (R *ᵥ x.ofLp) (R *ᵥ x.ofLp) = dotProduct x.ofLp x.ofLp := by
        calc dotProduct (R *ᵥ x.ofLp) (R *ᵥ x.ofLp)
            = ((R *ᵥ x.ofLp) ᵥ* R) ⬝ᵥ x.ofLp := Matrix.dotProduct_mulVec _ _ _
          _ = (Rᵀ *ᵥ (R *ᵥ x.ofLp)) ⬝ᵥ x.ofLp := by rw [← Matrix.mulVec_transpose]
          _ = ((Rᵀ * R) *ᵥ x.ofLp) ⬝ᵥ x.ofLp := by rw [Matrix.mulVec_mulVec]
          _ = x.ofLp ⬝ᵥ x.ofLp := by rw [h, Matrix.one_mulVec]
      simpa [normSq3, dot3, dotProduct, Fin.sum_univ_three] using hd
    exact (sq_eq_sq₀ (norm_nonneg _) (norm_nonneg _)).mp hsq

/-- Transitivity of `SO(3)` on the unit sphere `Sph2`: map `e₂ = (0,0,1)` to any `n ∈ Sph2`. -/
lemma exists_SO3_mulVec_e2 (n : Sph2) :
    ∃ R : SO3, R.1 *ᵥ ![0, 0, 1] = fun i => n.1 i := by
  have hn := Sph2_normSq3 n
  unfold normSq3 dot3 at hn
  by_cases hxy : n.1 0 * n.1 0 + n.1 1 * n.1 1 = 0
  · have hn0 : n.1 0 = 0 := by nlinarith
    have hn1 : n.1 1 = 0 := by nlinarith
    have hn2 : n.1 2 = 1 ∨ n.1 2 = -1 := by
      have : (n.1 2 - 1) * (n.1 2 + 1) = 0 := by nlinarith
      rcases mul_eq_zero.mp this with h | h <;> [left; right] <;> linarith
    rcases hn2 with hn2 | hn2
    · refine ⟨1, ?_⟩
      ext i; fin_cases i <;> simp [hn0, hn1, hn2]
    · let R : Matrix (Fin 3) (Fin 3) ℝ := !![1, 0, 0; 0, -1, 0; 0, 0, -1]
      have hR : R ∈ SO3 := by
        rw [Matrix.mem_specialOrthogonalGroup_iff, Matrix.mem_orthogonalGroup_iff]
        refine ⟨?_, ?_⟩
        · ext i j; fin_cases i <;> fin_cases j <;>
            simp [R, Matrix.mul_apply, Fin.sum_univ_three]
        · simp [R, Matrix.det_fin_three]
      refine ⟨⟨R, hR⟩, ?_⟩
      ext i; fin_cases i <;> simp [R, Matrix.mulVec, dotProduct, Fin.sum_univ_three, hn0, hn1, hn2]
  · have hpos : 0 < n.1 0 * n.1 0 + n.1 1 * n.1 1 :=
      lt_of_le_of_ne (by nlinarith) (Ne.symm hxy)
    set r := Real.sqrt (n.1 0 * n.1 0 + n.1 1 * n.1 1)
    have hr : 0 < r := Real.sqrt_pos.mpr hpos
    have hrne : r ≠ 0 := hr.ne'
    have hr2 : r ^ 2 = n.1 0 * n.1 0 + n.1 1 * n.1 1 := Real.sq_sqrt hpos.le
    let R : Matrix (Fin 3) (Fin 3) ℝ :=
      !![n.1 1 / r,   n.1 0 * n.1 2 / r, n.1 0;
         -n.1 0 / r,  n.1 1 * n.1 2 / r, n.1 1;
         0,           -r,                n.1 2]
    have hRorth : Rᵀ * R = 1 := by
      ext i j
      fin_cases i <;> fin_cases j <;>
        simp [R, Matrix.mul_apply, Fin.sum_univ_three]
      all_goals
        field_simp [hrne]
        first
        | nlinarith [hr2, hn]
        | (ring_nf; rw [hr2]; ring)
        | linear_combination -n.1 2 * hr2
        | linear_combination n.1 2 * hr2
    have hRdet : R.det = 1 := by
      simp [R, Matrix.det_fin_three]
      field_simp [hrne]
      nlinarith [hr2, hn]
    have hR : R ∈ SO3 := by
      rw [Matrix.mem_specialOrthogonalGroup_iff, Matrix.mem_orthogonalGroup_iff']
      exact ⟨hRorth, hRdet⟩
    refine ⟨⟨R, hR⟩, ?_⟩
    ext i; fin_cases i <;> simp [R, Matrix.mulVec, dotProduct, Fin.sum_univ_three]

/-- Normalized rotation-invariant probability measure on `Sph2`. -/
abbrev μSphereRaw : Measure Sph2 := (volume : Measure E3).toSphere

def σSph2 : Measure Sph2 := (μSphereRaw Set.univ)⁻¹ • μSphereRaw

lemma μSphereRaw_univ_ne_zero : μSphereRaw Set.univ ≠ 0 :=
  Measure.measure_univ_ne_zero.mpr (Measure.toSphere_ne_zero (volume : Measure E3))

lemma μSphereRaw_univ_ne_top : μSphereRaw Set.univ ≠ ⊤ :=
  MeasureTheory.measure_ne_top μSphereRaw Set.univ

instance : IsProbabilityMeasure σSph2 where
  measure_univ := by
    rw [σSph2, Measure.smul_apply, smul_eq_mul,
      ENNReal.inv_mul_cancel μSphereRaw_univ_ne_zero μSphereRaw_univ_ne_top]

/-- Restriction of a linear isometry equivalence `E3 ≃ₗᵢ[ℝ] E3` to `Sph2 ≃ₜ Sph2`. -/
def sphereEquiv (L : E3 ≃ₗᵢ[ℝ] E3) : Sph2 ≃ₜ Sph2 where
  toFun x := ⟨L x.1, by simpa [Sph2] using x.2⟩
  invFun x := ⟨L.symm x.1, by simpa [Sph2] using x.2⟩
  left_inv x := Subtype.ext (L.symm_apply_apply x.1)
  right_inv x := Subtype.ext (L.apply_symm_apply x.1)
  continuous_toFun := (L.continuous.comp continuous_subtype_val).subtype_mk _
  continuous_invFun := (L.symm.continuous.comp continuous_subtype_val).subtype_mk _

lemma measurePreserving_sphereEquiv_raw (L : E3 ≃ₗᵢ[ℝ] E3) :
    MeasurePreserving (sphereEquiv L) μSphereRaw μSphereRaw := by
  refine ⟨(sphereEquiv L).continuous.measurable, ?_⟩
  ext s hs
  rw [Measure.map_apply (sphereEquiv L).continuous.measurable hs]
  have hpre : MeasurableSet (sphereEquiv L ⁻¹' s) := (sphereEquiv L).continuous.measurable hs
  rw [μSphereRaw, Measure.toSphere_apply' _ hpre, Measure.toSphere_apply' _ hs]
  congr 1
  have himg : Set.Ioo (0 : ℝ) 1 • ((↑) '' (sphereEquiv L ⁻¹' s) : Set E3) =
      L ⁻¹' (Set.Ioo (0 : ℝ) 1 • ((↑) '' s : Set E3)) := by
    ext v
    simp only [Set.mem_preimage, Set.mem_smul, Set.mem_image, Subtype.exists, smul_eq_mul]
    constructor
    · rintro ⟨r, hr, _, ⟨x, hx, hxs, rfl⟩, rfl⟩
      exact ⟨r, hr, L x, ⟨L x, by simpa [Sph2] using hx, hxs, rfl⟩, by simp [map_smul]⟩
    · rintro ⟨r, hr, _, ⟨y, hy, hys, rfl⟩, hv⟩
      refine ⟨r, hr, L.symm y, ⟨L.symm y, by simpa [Sph2] using hy, ?_, rfl⟩, ?_⟩
      · simpa [sphereEquiv] using hys
      · apply L.injective; simpa [map_smul] using hv
  rw [himg, (L.measurePreserving).measure_preimage_emb L.toHomeomorph.measurableEmbedding]

lemma measurePreserving_sphereEquiv (L : E3 ≃ₗᵢ[ℝ] E3) :
    MeasurePreserving (sphereEquiv L) σSph2 σSph2 := by
  have h := measurePreserving_sphereEquiv_raw L
  refine ⟨h.measurable, ?_⟩
  ext s hs
  rw [Measure.map_apply h.measurable hs, σSph2, Measure.smul_apply, Measure.smul_apply,
    h.measure_preimage hs.nullMeasurableSet]

lemma integral_sphereEquiv {F : Type*} [NormedAddCommGroup F] [NormedSpace ℝ F]
    (L : E3 ≃ₗᵢ[ℝ] E3) (f : Sph2 → F) :
    ∫ x, f (sphereEquiv L x) ∂σSph2 = ∫ x, f x ∂σSph2 :=
  (measurePreserving_sphereEquiv L).integral_comp (sphereEquiv L).measurableEmbedding f

/-- Spherical coordinates `(φ, θ) ↦ (sin φ cos θ, sin φ sin θ, cos φ)` on `Sph2`. -/
def sphE3 (φ θ : ℝ) : E3 :=
  WithLp.toLp 2 ![Real.sin φ * Real.cos θ, Real.sin φ * Real.sin θ, Real.cos φ]

lemma sphE3_mem_S2 (φ θ : ℝ) : sphE3 φ θ ∈ Sph2 := by
  rw [mem_Sph2_iff]
  simp only [normSq3, dot3, sphE3, Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val]
  have h1 := Real.sin_sq_add_cos_sq θ
  have h2 := Real.sin_sq_add_cos_sq φ
  nlinarith

def sphSph2 (φ θ : ℝ) : Sph2 := ⟨sphE3 φ θ, sphE3_mem_S2 φ θ⟩

/-- Projection from `E3 \ {0}` to `Sph2`. -/
def projSph2 (v : E3) : Sph2 :=
  if hv : v = 0 then ⟨WithLp.toLp 2 ![0, 0, 1], by rw [mem_Sph2_iff]; simp [normSq3, dot3]⟩
  else ⟨‖v‖⁻¹ • v, by
    rw [Metric.mem_sphere, dist_zero_right, norm_smul, norm_inv, norm_norm,
      inv_mul_cancel₀ (norm_ne_zero_iff.mpr hv)]⟩

lemma projSph2_smul_pos {r : ℝ} (hr : 0 < r) (x : Sph2) : projSph2 (r • x.1) = x := by
  have hx1 : ‖x.1‖ = 1 := by simpa [Sph2] using x.2
  have hne : r • x.1 ≠ 0 := smul_ne_zero hr.ne' (by intro h; simp [h] at hx1)
  ext : 1
  simp only [projSph2, dif_neg hne, norm_smul, Real.norm_of_nonneg hr.le, hx1, mul_one,
    smul_smul, inv_mul_cancel₀ hr.ne', one_smul]

/-- Relate `∫ x, h x ∂σSph2` to an integral over the unit ball in `E3`. -/
lemma integral_ball_projSph2 (h : Sph2 → ℝ) :
    ∫ v in Metric.ball (0 : E3) 1, h (projSph2 v) =
      volume.real (Metric.ball (0 : E3) 1) * ∫ x, h x ∂σSph2 := by
  -- Rewrite integral over `ball 0 1` as integral over `{0}ᶜ` of indicator
  have h0 : ({(0 : E3)} : Set E3)ᶜ ∩ Metric.ball (0 : E3) 1 = Metric.ball (0 : E3) 1 \ {0} := by
    ext x; simp [and_comm]
  have hball_ae : (Metric.ball (0 : E3) 1 \ {0} : Set E3) =ᵐ[volume] Metric.ball (0 : E3) 1 :=
    MeasureTheory.diff_ae_eq_self.mpr (by simp)
  have h1 : ∫ v in Metric.ball (0 : E3) 1, h (projSph2 v) =
      ∫ v : ({(0 : E3)}ᶜ : Set E3),
        (if ‖v.1‖ < 1 then h (projSph2 v.1) else 0) ∂(volume.comap Subtype.val) := by
    rw [MeasureTheory.integral_subtype_comap (measurableSet_singleton _).compl
      (fun v : E3 => if ‖v‖ < 1 then h (projSph2 v) else 0)]
    rw [MeasureTheory.restrict_compl_singleton]
    have : (fun v : E3 => if ‖v‖ < 1 then h (projSph2 v) else 0) =
        (Metric.ball (0 : E3) 1).indicator (fun v => h (projSph2 v)) := by
      ext v; simp [Set.indicator, Metric.mem_ball, dist_zero_right]
    rw [this, MeasureTheory.integral_indicator Metric.isOpen_ball.measurableSet]
  rw [h1]
  have hemp := (volume : Measure E3).measurePreserving_homeomorphUnitSphereProd
  have hdim : Module.finrank ℝ E3 = 3 := by simp [E3]
  have h2 : ∫ v : ({(0 : E3)}ᶜ : Set E3),
        (if ‖v.1‖ < 1 then h (projSph2 v.1) else 0) ∂(volume.comap Subtype.val) =
      ∫ p : Sph2 × Set.Ioi (0 : ℝ),
        (if (p.2 : ℝ) < 1 then h p.1 else 0) ∂(μSphereRaw.prod (.volumeIoiPow 2)) := by
    have hcomp := hemp.integral_comp (Homeomorph.measurableEmbedding _)
      (fun p : Sph2 × Set.Ioi (0 : ℝ) => if (p.2 : ℝ) < 1 then h p.1 else 0)
    rw [hdim] at hcomp
    rw [← hcomp]
    congr 1; ext ⟨v, hv⟩
    have hvne : v ≠ 0 := hv
    have hf : (homeomorphUnitSphereProd E3 ⟨v, hv⟩).1 = projSph2 v := by
      ext : 1
      simp [projSph2, hvne, homeomorphUnitSphereProd]
    have hs : ((homeomorphUnitSphereProd E3 ⟨v, hv⟩).2 : ℝ) = ‖v‖ := by
      simp [homeomorphUnitSphereProd]
    simp only [Function.comp_def, hf, hs]
  rw [h2]
  have h3 : ∫ p : Sph2 × Set.Ioi (0 : ℝ),
        (if (p.2 : ℝ) < 1 then h p.1 else 0) ∂(μSphereRaw.prod (.volumeIoiPow 2)) =
      (∫ x : Sph2, h x ∂μSphereRaw) *
      (∫ r : Set.Ioi (0 : ℝ), (if (r : ℝ) < 1 then (1 : ℝ) else 0) ∂(.volumeIoiPow 2)) := by
    have hrew : (fun p : Sph2 × Set.Ioi (0 : ℝ) => if (p.2 : ℝ) < 1 then h p.1 else 0) =
        fun p => h p.1 * (if (p.2 : ℝ) < 1 then (1 : ℝ) else 0) := by
      ext ⟨x, r⟩; by_cases hr : (r : ℝ) < 1 <;> simp [hr]
    rw [hrew]
    exact MeasureTheory.integral_prod_mul h
      (fun r : Set.Ioi (0 : ℝ) => if (r : ℝ) < 1 then (1 : ℝ) else 0)
  rw [h3]
  have hrad : ∫ r : Set.Ioi (0 : ℝ), (if (r : ℝ) < 1 then (1 : ℝ) else 0) ∂(.volumeIoiPow 2) =
      (3 : ℝ)⁻¹ := by
    have : (fun r : Set.Ioi (0 : ℝ) => if (r : ℝ) < 1 then (1 : ℝ) else 0) =
        (Set.Iio (⟨1, by norm_num⟩ : Set.Ioi (0 : ℝ))).indicator (fun _ => (1 : ℝ)) := by
      ext ⟨r, hr⟩; simp [Set.indicator]
    rw [this, MeasureTheory.integral_indicator measurableSet_Iio,
      MeasureTheory.setIntegral_const, smul_eq_mul, mul_one, Measure.real,
      Measure.volumeIoiPow_apply_Iio]
    norm_num
  rw [hrad]
  have hscale : ∫ x, h x ∂σSph2 = (μSphereRaw.real Set.univ)⁻¹ * ∫ x, h x ∂μSphereRaw := by
    simp only [σSph2, integral_smul_measure, ENNReal.toReal_inv, smul_eq_mul, Measure.real]
  have huniv : μSphereRaw.real Set.univ = 3 * volume.real (Metric.ball (0 : E3) 1) := by
    simpa [μSphereRaw, hdim] using (volume : Measure E3).toSphere_real_apply_univ
  have hvol_pos : 0 < volume.real (Metric.ball (0 : E3) 1) := by
    rw [Measure.real]
    exact ENNReal.toReal_pos
      (Metric.isOpen_ball.measure_ne_zero volume ⟨0, Metric.mem_ball_self one_pos⟩)
      (measure_ball_lt_top.ne)
  rw [hscale, huniv]
  field_simp [hvol_pos.ne']

/-- Measure-preserving equivalence `E3 ≃ᵐ ℝ × (ℝ × ℝ)` sending `v ↦ (v 2, (v 0, v 1))`. -/
def e3ToProd : E3 ≃ᵐ ℝ × (ℝ × ℝ) :=
  (MeasurableEquiv.toLp 2 (Fin 3 → ℝ)).symm.trans <|
    (MeasurableEquiv.piFinSuccAbove (fun _ : Fin 3 => ℝ) 2).trans <|
      MeasurableEquiv.prodCongr (MeasurableEquiv.refl ℝ) MeasurableEquiv.finTwoArrow

lemma volume_preserving_e3ToProd : MeasurePreserving e3ToProd volume volume :=
  (PiLp.volume_preserving_ofLp (Fin 3)).trans <|
    (volume_preserving_piFinSuccAbove (fun _ : Fin 3 => ℝ) 2).trans <|
      (MeasurePreserving.id volume).prod (volume_preserving_finTwoArrow ℝ)

lemma e3ToProd_symm_apply (z x y : ℝ) :
    e3ToProd.symm (z, (x, y)) = WithLp.toLp 2 ![x, y, z] := by
  ext i
  fin_cases i <;> rfl

/-- Master Spherical Integral Formula: for any bounded measurable `h : Sph2 → ℝ`,
`∫ x, h x ∂σSph2 = (4 * π)⁻¹ * ∫ θ in Ioo (-π) π, ∫ φ in Ioo 0 π, sin φ * h (sphSph2 φ θ)`. -/
lemma integral_ball_projSph2_eq_spherical (h : Sph2 → ℝ) (hm : Measurable h)
    (hb : ∃ C, ∀ x, |h x| ≤ C) :
    ∫ v in Metric.ball (0 : E3) 1, h (projSph2 v) =
      (3 : ℝ)⁻¹ * ∫ θ in Set.Ioo (-Real.pi) Real.pi,
        ∫ φ in Set.Ioo 0 Real.pi, Real.sin φ * h (sphSph2 φ θ) := by
  obtain ⟨C, hC⟩ := hb
  have hC0 : 0 ≤ C := (abs_nonneg _).trans (hC (sphSph2 0 0))
  let F : E3 → ℝ := (Metric.ball (0 : E3) 1).indicator (fun v => h (projSph2 v))
  have hproj_meas : Measurable projSph2 := by
    have hval : Measurable (fun v : E3 => (projSph2 v).1) := by
      have : (fun v : E3 => (projSph2 v).1) = fun v =>
          if v = 0 then (WithLp.toLp 2 ![0, 0, 1] : E3) else ‖v‖⁻¹ • v := by
        ext v; by_cases hv : v = 0 <;> simp [projSph2, hv]
      rw [this]
      exact Measurable.ite (measurableSet_singleton 0) measurable_const
        ((continuous_norm.measurable.inv).smul measurable_id)
    exact hval.subtype_mk
  have hF_meas : Measurable F := (hm.comp hproj_meas).indicator Metric.isOpen_ball.measurableSet
  have hF_int : Integrable F volume := by
    refine Integrable.mono' (g := (Metric.ball (0 : E3) 1).indicator (fun _ => C)) ?_
      hF_meas.aestronglyMeasurable ?_
    · exact (integrableOn_const (by simp [measure_ball_lt_top.ne])).integrable_indicator
        Metric.isOpen_ball.measurableSet
    · filter_upwards with v
      by_cases hv : v ∈ Metric.ball (0 : E3) 1 <;> simp [F, hv, Real.norm_eq_abs, hC]
  let G : ℝ × (ℝ × ℝ) → ℝ := fun p => F (e3ToProd.symm p)
  have hG_int : Integrable G volume :=
    (volume_preserving_e3ToProd.symm.integrable_comp_emb e3ToProd.symm.measurableEmbedding).mpr hF_int
  have hstep1 : ∫ v in Metric.ball (0 : E3) 1, h (projSph2 v) =
      ∫ z : ℝ, ∫ xy : ℝ × ℝ, G (z, xy) := by
    rw [← MeasureTheory.integral_indicator Metric.isOpen_ball.measurableSet]
    change ∫ v : E3, F v = _
    rw [← volume_preserving_e3ToProd.symm.integral_comp e3ToProd.symm.measurableEmbedding F]
    exact MeasureTheory.integral_prod G hG_int
  have hstep2 : ∀ z : ℝ, ∫ xy : ℝ × ℝ, G (z, xy) =
      ∫ rt in polarCoord.target, rt.1 * G (z, polarCoord.symm rt) := fun z => by
    simpa [smul_eq_mul] using (integral_comp_polarCoord_symm (fun xy => G (z, xy))).symm
  let K : ℝ × (ℝ × ℝ) → ℝ := fun q =>
    if 0 < q.2.1 ∧ q.2.2 ∈ Set.Ioo (-Real.pi) Real.pi then
      q.2.1 * G (q.1, (q.2.1 * Real.cos q.2.2, q.2.1 * Real.sin q.2.2))
    else 0
  have hG_norm : ∀ p : ℝ × (ℝ × ℝ), ‖G p‖ ≤
      if p.1 ^ 2 + p.2.1 ^ 2 + p.2.2 ^ 2 < 1 then C else 0 := by
    rintro ⟨z, x, y⟩
    simp only [G, F, e3ToProd_symm_apply, Set.indicator, Metric.mem_ball, dist_zero_right]
    have hnorm : ‖(WithLp.toLp 2 ![x, y, z] : E3)‖ < 1 ↔ z ^ 2 + x ^ 2 + y ^ 2 < 1 := by
      have hsq := normSq3_eq_norm_sq (WithLp.toLp 2 ![x, y, z] : E3)
      simp only [normSq3, dot3, Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val] at hsq
      constructor
      · intro h; nlinarith [norm_nonneg (WithLp.toLp 2 ![x, y, z] : E3)]
      · intro h; nlinarith [norm_nonneg (WithLp.toLp 2 ![x, y, z] : E3)]
    by_cases hball : z ^ 2 + x ^ 2 + y ^ 2 < 1
    · rw [if_pos hball, if_pos (hnorm.mpr hball), Real.norm_eq_abs]; exact hC _
    · rw [if_neg hball, if_neg (fun h => hball (hnorm.mp h)), norm_zero]
  have hK_meas : Measurable K := by
    have hG_meas : Measurable G := hF_meas.comp e3ToProd.symm.measurable
    unfold K
    refine Measurable.ite ?_ ?_ measurable_const
    · exact (measurableSet_Ioi.preimage (measurable_fst.comp measurable_snd)).inter
        (measurableSet_Ioo.preimage (measurable_snd.comp measurable_snd))
    · refine (measurable_fst.comp measurable_snd).mul (hG_meas.comp ?_)
      fun_prop
  have hK_int : Integrable K volume := by
    let box : Set (ℝ × (ℝ × ℝ)) := Set.Ioo (-1) 1 ×ˢ (Set.Ioo 0 1 ×ˢ Set.Ioo (-Real.pi) Real.pi)
    have hbox_meas : MeasurableSet box :=
      measurableSet_Ioo.prod (measurableSet_Ioo.prod measurableSet_Ioo)
    have hbox_fin : volume box ≠ ⊤ := by
      change (volume.prod (volume.prod volume)) box ≠ ⊤
      rw [Measure.prod_prod, Measure.prod_prod, Real.volume_Ioo, Real.volume_Ioo, Real.volume_Ioo]
      exact ENNReal.mul_ne_top ENNReal.ofReal_ne_top
        (ENNReal.mul_ne_top ENNReal.ofReal_ne_top ENNReal.ofReal_ne_top)
    refine Integrable.mono' (g := box.indicator (fun _ => C))
      ((integrableOn_const hbox_fin).integrable_indicator hbox_meas)
      hK_meas.aestronglyMeasurable ?_
    filter_upwards with ⟨z, r, θ⟩
    by_cases hmem : 0 < r ∧ θ ∈ Set.Ioo (-Real.pi) Real.pi
    · have h1 := hG_norm (z, (r * Real.cos θ, r * Real.sin θ))
      have hsq : z ^ 2 + (r * Real.cos θ) ^ 2 + (r * Real.sin θ) ^ 2 = z ^ 2 + r ^ 2 := by
        have := Real.sin_sq_add_cos_sq θ; nlinarith
      rw [hsq] at h1
      by_cases hball : z ^ 2 + r ^ 2 < 1
      · have hz1 : z ∈ Set.Ioo (-1 : ℝ) 1 := by
          constructor <;> nlinarith
        have hr1 : r ∈ Set.Ioo (0 : ℝ) 1 := ⟨hmem.1, by nlinarith⟩
        have hbox : (z, (r, θ)) ∈ box := ⟨hz1, hr1, hmem.2⟩
        simp only [K, if_pos hmem, box, Set.indicator_of_mem hbox, norm_mul,
          Real.norm_of_nonneg hmem.1.le]
        rw [if_pos hball] at h1
        nlinarith [h1, hr1.2]
      · simp only [K, if_pos hmem, norm_mul, Real.norm_of_nonneg hmem.1.le]
        rw [if_neg hball] at h1
        have hG0 : ‖G (z, (r * Real.cos θ, r * Real.sin θ))‖ = 0 :=
          le_antisymm h1 (norm_nonneg _)
        rw [hG0, mul_zero]
        exact Set.indicator_nonneg (fun _ _ => hC0) _
    · simp only [K, if_neg hmem, norm_zero]
      exact Set.indicator_nonneg (fun _ _ => hC0) _
  have hstep3 : ∫ z : ℝ, ∫ rt in polarCoord.target,
        rt.1 * G (z, polarCoord.symm rt) =
      ∫ θ in Set.Ioo (-Real.pi) Real.pi,
        ∫ zr : ℝ × ℝ, (if 0 < zr.2 then
          zr.2 * G (zr.1, (zr.2 * Real.cos θ, zr.2 * Real.sin θ)) else 0) := by
    have hL : ∀ z : ℝ, ∫ rt in polarCoord.target,
        rt.1 * G (z, polarCoord.symm rt) = ∫ rt : ℝ × ℝ, K (z, rt) := fun z => by
      rw [polarCoord_target, ← MeasureTheory.integral_indicator (measurableSet_Ioi.prod measurableSet_Ioo)]
      congr 1; ext ⟨r, θ⟩
      by_cases hmem : 0 < r ∧ θ ∈ Set.Ioo (-Real.pi) Real.pi
      · rw [Set.indicator_of_mem (show (r, θ) ∈ Set.Ioi 0 ×ˢ Set.Ioo (-Real.pi) Real.pi from hmem)]
        dsimp only [K]; rw [if_pos hmem, polarCoord_symm_apply]
      · rw [Set.indicator_of_notMem (show (r, θ) ∉ Set.Ioi 0 ×ˢ Set.Ioo (-Real.pi) Real.pi from hmem)]
        dsimp only [K]; rw [if_neg hmem]
    simp_rw [hL]
    have hK_swap : ∫ z : ℝ, ∫ rt : ℝ × ℝ, K (z, rt) = ∫ rt : ℝ × ℝ, ∫ z : ℝ, K (z, rt) :=
      MeasureTheory.integral_integral_swap hK_int
    rw [hK_swap]
    have hK_rt_int : Integrable (fun rt : ℝ × ℝ => ∫ z : ℝ, K (z, rt)) (volume.prod volume) :=
      hK_int.swap.integral_prod_left
    change ∫ rt : ℝ × ℝ, (∫ z : ℝ, K (z, rt)) ∂(volume.prod volume) = _
    rw [MeasureTheory.integral_prod _ hK_rt_int]
    have hK_rθ_int : Integrable (Function.uncurry fun r θ => ∫ z : ℝ, K (z, (r, θ)))
        (volume.prod volume) := hK_rt_int
    rw [MeasureTheory.integral_integral_swap hK_rθ_int]
    rw [← MeasureTheory.integral_indicator measurableSet_Ioo]
    congr 1; ext θ
    by_cases hθ : θ ∈ Set.Ioo (-Real.pi) Real.pi
    · rw [Set.indicator_of_mem hθ]
      have hKθ_int : Integrable (Function.uncurry fun z r : ℝ => K (z, (r, θ)))
          (volume.prod volume) := by
        let box2 : Set (ℝ × ℝ) := Set.Ioo (-1) 1 ×ˢ Set.Ioo 0 1
        have hbox2_meas : MeasurableSet box2 := measurableSet_Ioo.prod measurableSet_Ioo
        have hbox2_fin : (volume.prod volume) box2 ≠ ⊤ := by
          rw [Measure.prod_prod, Real.volume_Ioo, Real.volume_Ioo]
          exact ENNReal.mul_ne_top ENNReal.ofReal_ne_top ENNReal.ofReal_ne_top
        refine Integrable.mono' (g := box2.indicator (fun _ => C))
          ((integrableOn_const hbox2_fin).integrable_indicator hbox2_meas)
          (hK_meas.comp (by fun_prop)).aestronglyMeasurable ?_
        filter_upwards with ⟨z, r⟩
        by_cases hr0 : 0 < r
        · have hmem : 0 < r ∧ θ ∈ Set.Ioo (-Real.pi) Real.pi := ⟨hr0, hθ⟩
          have h1 := hG_norm (z, (r * Real.cos θ, r * Real.sin θ))
          have hsq : z ^ 2 + (r * Real.cos θ) ^ 2 + (r * Real.sin θ) ^ 2 = z ^ 2 + r ^ 2 := by
            have := Real.sin_sq_add_cos_sq θ; nlinarith
          rw [hsq] at h1
          by_cases hball : z ^ 2 + r ^ 2 < 1
          · have hz1 : z ∈ Set.Ioo (-1 : ℝ) 1 := ⟨by nlinarith, by nlinarith⟩
            have hr1 : r ∈ Set.Ioo (0 : ℝ) 1 := ⟨hr0, by nlinarith⟩
            simp only [Function.uncurry, K, if_pos hmem, box2,
              Set.indicator_of_mem (show (z, r) ∈ box2 from ⟨hz1, hr1⟩),
              norm_mul, Real.norm_of_nonneg hr0.le]
            rw [if_pos hball] at h1; nlinarith [h1, hr1.2]
          · simp only [Function.uncurry, K, if_pos hmem, norm_mul, Real.norm_of_nonneg hr0.le]
            rw [if_neg hball] at h1
            have hG0 : ‖G (z, (r * Real.cos θ, r * Real.sin θ))‖ = 0 := le_antisymm h1 (norm_nonneg _)
            rw [hG0, mul_zero]; exact Set.indicator_nonneg (fun _ _ => hC0) _
        · have hnmem : ¬ (0 < r ∧ θ ∈ Set.Ioo (-Real.pi) Real.pi) := fun h => hr0 h.1
          simp only [Function.uncurry, K, if_neg hnmem, norm_zero]
          exact Set.indicator_nonneg (fun _ _ => hC0) _
      rw [← MeasureTheory.integral_integral_swap hKθ_int]
      have hKθ_prod : ∫ z : ℝ, ∫ r : ℝ, K (z, (r, θ)) =
          ∫ p : ℝ × ℝ, K (p.1, (p.2, θ)) :=
        (MeasureTheory.integral_prod (fun p : ℝ × ℝ => K (p.1, (p.2, θ))) hKθ_int).symm
      rw [hKθ_prod]
      congr 1; ext ⟨z, r⟩
      dsimp only [K]
      by_cases hr0 : 0 < r <;> simp [hr0, hθ]
    · rw [Set.indicator_of_notMem hθ]
      have hzero : ∀ r z : ℝ, K (z, (r, θ)) = 0 := fun r z => by
        dsimp only [K]; rw [if_neg (fun h => hθ h.2)]
      simp [hzero]
  have hstep4 : ∀ θ ∈ Set.Ioo (-Real.pi) Real.pi,
      ∫ zr : ℝ × ℝ, (if 0 < zr.2 then
        zr.2 * G (zr.1, (zr.2 * Real.cos θ, zr.2 * Real.sin θ)) else 0) =
      (3 : ℝ)⁻¹ * ∫ φ in Set.Ioo 0 Real.pi, Real.sin φ * h (sphSph2 φ θ) := fun θ _ => by
    rw [← integral_comp_polarCoord_symm]
    have hrew : ∫ p in polarCoord.target,
        p.1 • (if 0 < (polarCoord.symm p).2 then
          (polarCoord.symm p).2 * G ((polarCoord.symm p).1,
            ((polarCoord.symm p).2 * Real.cos θ, (polarCoord.symm p).2 * Real.sin θ))
        else 0) =
      ∫ p in Set.Ioo (0 : ℝ) 1 ×ˢ Set.Ioo 0 Real.pi,
        (p.1 ^ 2) * (Real.sin p.2 * h (sphSph2 p.2 θ)) := by
      rw [polarCoord_target, ← MeasureTheory.integral_indicator (measurableSet_Ioi.prod measurableSet_Ioo),
        ← MeasureTheory.integral_indicator (measurableSet_Ioo.prod measurableSet_Ioo)]
      congr 1; ext ⟨ρ, φ⟩
      by_cases hρ0 : 0 < ρ
      · by_cases hφpi : φ ∈ Set.Ioo (-Real.pi) Real.pi
        · have hsin_pos : 0 < ρ * Real.sin φ ↔ φ ∈ Set.Ioo 0 Real.pi := by
            rw [mul_pos_iff_of_pos_left hρ0]
            constructor
            · intro hs
              refine ⟨?_, hφpi.2⟩
              by_contra hle
              push Not at hle
              have hneg_sin : Real.sin (-φ) ≥ 0 :=
                Real.sin_nonneg_of_nonneg_of_le_pi (by linarith) (by linarith [hφpi.1])
              rw [Real.sin_neg] at hneg_sin
              linarith
            · intro hφ; exact Real.sin_pos_of_pos_of_lt_pi hφ.1 hφ.2
          by_cases hφ0 : φ ∈ Set.Ioo 0 Real.pi
          · have hsin : 0 < ρ * Real.sin φ := hsin_pos.mpr hφ0
            have hvec : e3ToProd.symm (ρ * Real.cos φ,
                (ρ * Real.sin φ * Real.cos θ, ρ * Real.sin φ * Real.sin θ)) =
                ρ • (sphSph2 φ θ).1 := by
              rw [e3ToProd_symm_apply]
              ext i; fin_cases i <;> simp [sphSph2, sphE3] <;> ring
            have hnorm : ‖ρ • (sphSph2 φ θ).1‖ = ρ := by
              have h1 : ‖(sphSph2 φ θ).1‖ = 1 := by simpa [Sph2] using (sphSph2 φ θ).2
              rw [norm_smul, Real.norm_of_nonneg hρ0.le, h1, mul_one]
            by_cases hρ1 : ρ < 1
            · simp only [polarCoord_target, Set.indicator_of_mem (show (ρ, φ) ∈ Set.Ioi 0 ×ˢ Set.Ioo (-Real.pi) Real.pi from ⟨hρ0, hφpi⟩),
                Set.indicator_of_mem (show (ρ, φ) ∈ Set.Ioo 0 1 ×ˢ Set.Ioo 0 Real.pi from ⟨⟨hρ0, hρ1⟩, hφ0⟩),
                polarCoord_symm_apply, smul_eq_mul, if_pos hsin, G, F, hvec,
                Set.indicator_of_mem (show ρ • (sphSph2 φ θ).1 ∈ Metric.ball (0 : E3) 1 by
                  rw [Metric.mem_ball, dist_zero_right, hnorm]; exact hρ1),
                projSph2_smul_pos hρ0]
              ring
            · simp only [polarCoord_target, Set.indicator_of_mem (show (ρ, φ) ∈ Set.Ioi 0 ×ˢ Set.Ioo (-Real.pi) Real.pi from ⟨hρ0, hφpi⟩),
                Set.indicator_of_notMem (show (ρ, φ) ∉ Set.Ioo 0 1 ×ˢ Set.Ioo 0 Real.pi from fun h => hρ1 h.1.2),
                polarCoord_symm_apply, smul_eq_mul, if_pos hsin, G, F, hvec,
                Set.indicator_of_notMem (show ρ • (sphSph2 φ θ).1 ∉ Metric.ball (0 : E3) 1 by
                  rw [Metric.mem_ball, dist_zero_right, hnorm]; exact hρ1),
                mul_zero]
          · have hnsin : ¬ 0 < ρ * Real.sin φ := fun h => hφ0 (hsin_pos.mp h)
            simp only [polarCoord_target, Set.indicator_of_mem (show (ρ, φ) ∈ Set.Ioi 0 ×ˢ Set.Ioo (-Real.pi) Real.pi from ⟨hρ0, hφpi⟩),
              Set.indicator_of_notMem (show (ρ, φ) ∉ Set.Ioo 0 1 ×ˢ Set.Ioo 0 Real.pi from fun h => hφ0 h.2),
              polarCoord_symm_apply, smul_eq_mul, if_neg hnsin, mul_zero]
        · have hnot : (ρ, φ) ∉ Set.Ioo (0 : ℝ) 1 ×ˢ Set.Ioo 0 Real.pi := by
            intro h; exact hφpi ⟨by linarith [Real.pi_pos, h.2.1], h.2.2⟩
          simp [polarCoord_target, Set.indicator, hφpi, hnot]
      · simp [polarCoord_target, Set.indicator, hρ0]
    rw [hrew]
    change ∫ p : ℝ × ℝ, p.1 ^ 2 * (Real.sin p.2 * h (sphSph2 p.2 θ))
      ∂((volume.prod volume).restrict (Set.Ioo (0 : ℝ) 1 ×ˢ Set.Ioo 0 Real.pi)) = _
    rw [← Measure.prod_restrict]
    rw [MeasureTheory.integral_prod_mul (μ := volume.restrict (Set.Ioo (0 : ℝ) 1))
      (ν := volume.restrict (Set.Ioo 0 Real.pi)) (fun r : ℝ => r ^ 2)
      (fun φ : ℝ => Real.sin φ * h (sphSph2 φ θ))]
    congr 1
    rw [MeasureTheory.setIntegral_congr_set MeasureTheory.Ioo_ae_eq_Ioc,
      ← intervalIntegral.integral_of_le (by norm_num : (0 : ℝ) ≤ 1)]
    norm_num
  rw [hstep1]
  simp_rw [hstep2]
  rw [hstep3]
  rw [MeasureTheory.setIntegral_congr_fun measurableSet_Ioo hstep4,
    MeasureTheory.integral_const_mul]

lemma volume_real_ball_E3 : volume.real (Metric.ball (0 : E3) 1) = 4 * Real.pi / 3 := by
  have h := integral_ball_projSph2_eq_spherical (fun _ => (1 : ℝ)) measurable_const ⟨1, fun _ => by norm_num⟩
  simp only [MeasureTheory.setIntegral_const, smul_eq_mul, mul_one] at h
  have hφ : ∫ φ in Set.Ioo 0 Real.pi, Real.sin φ = 2 := by
    rw [MeasureTheory.setIntegral_congr_set MeasureTheory.Ioo_ae_eq_Ioc,
      ← intervalIntegral.integral_of_le Real.pi_pos.le, integral_sin]
    simp; norm_num
  simp only [hφ, MeasureTheory.setIntegral_const, smul_eq_mul, Measure.real,
    Real.volume_Ioo] at h
  rw [ENNReal.toReal_ofReal (by linarith [Real.pi_pos])] at h
  have hL : volume.real (Metric.ball (0 : E3) 1) = (volume (Metric.ball (0 : E3) 1)).toReal := rfl
  rw [hL]; linarith

/-- Master Spherical Integral Formula for `σSph2`. -/
lemma integral_σSph2_eq_spherical (h : Sph2 → ℝ) (hm : Measurable h) (hb : ∃ C, ∀ x, |h x| ≤ C) :
    ∫ x, h x ∂σSph2 = (4 * Real.pi)⁻¹ *
      ∫ θ in Set.Ioo (-Real.pi) Real.pi,
        ∫ φ in Set.Ioo 0 Real.pi, Real.sin φ * h (sphSph2 φ θ) := by
  have h1 := integral_ball_projSph2 h
  have h2 := integral_ball_projSph2_eq_spherical h hm hb
  rw [volume_real_ball_E3] at h1
  have hpi : Real.pi ≠ 0 := Real.pi_pos.ne'
  have h3 : (4 * Real.pi / 3) * ∫ x, h x ∂σSph2 =
      (3 : ℝ)⁻¹ * ∫ θ in Set.Ioo (-Real.pi) Real.pi,
        ∫ φ in Set.Ioo 0 Real.pi, Real.sin φ * h (sphSph2 φ θ) := by
    linarith
  field_simp [hpi] at h3 ⊢
  linarith

/-! #### Elementary hemisphere and cosine integrals on `Sph2` -/

lemma measurable_coord_Sph2 (k : Fin 3) : Measurable (fun x : Sph2 => x.1 k) :=
  ((EuclideanSpace.proj k).continuous.comp continuous_subtype_val).measurable

lemma Sph2_coord_abs_le_one (x : Sph2) (k : Fin 3) : |x.1 k| ≤ 1 := by
  have hx1 : ‖x.1‖ = 1 := by simpa [Sph2] using x.2
  simpa [Real.norm_eq_abs, hx1] using PiLp.norm_apply_le x.1 k

lemma integral_σSph2_hemisphere_one :
    ∫ x : Sph2, (if x.1 2 < 0 then (1 : ℝ) else 0) ∂σSph2 = 2⁻¹ := by
  have hm : Measurable (fun x : Sph2 => if x.1 2 < 0 then (1 : ℝ) else 0) :=
    Measurable.ite (measurableSet_lt (measurable_coord_Sph2 2) measurable_const)
      measurable_const measurable_const
  rw [integral_σSph2_eq_spherical _ hm ⟨1, fun x => by split_ifs <;> norm_num⟩]
  have hinner : ∀ θ : ℝ,
      ∫ φ in Set.Ioo 0 Real.pi, Real.sin φ * (if (sphSph2 φ θ).1 2 < 0 then (1 : ℝ) else 0) = 1 := by
    intro θ
    have hfun : ∀ φ ∈ Set.Ioo 0 Real.pi,
        Real.sin φ * (if (sphSph2 φ θ).1 2 < 0 then (1 : ℝ) else 0) =
        (Set.Ioo (Real.pi / 2) Real.pi).indicator Real.sin φ := by
      intro φ hφ
      have hcos : Real.cos φ < 0 ↔ Real.pi / 2 < φ := by
        constructor
        · intro hc
          by_contra hle; push Not at hle
          linarith [Real.cos_nonneg_of_mem_Icc ⟨by linarith [Real.pi_pos, hφ.1], hle⟩]
        · intro hgt
          exact Real.cos_neg_of_pi_div_two_lt_of_lt hgt (by linarith [Real.pi_pos, hφ.2])
      have h2 : (sphSph2 φ θ).1 2 = Real.cos φ := by simp [sphSph2, sphE3]
      rw [h2]
      simp only [Set.indicator, Set.mem_Ioo, hφ.2, and_true, hcos]
      split_ifs <;> ring
    rw [MeasureTheory.setIntegral_congr_fun measurableSet_Ioo hfun,
      MeasureTheory.setIntegral_indicator measurableSet_Ioo,
      Set.inter_eq_right.mpr (Set.Ioo_subset_Ioo (by linarith [Real.pi_pos]) le_rfl),
      MeasureTheory.setIntegral_congr_set MeasureTheory.Ioo_ae_eq_Ioc,
      ← intervalIntegral.integral_of_le (by linarith [Real.pi_pos]), integral_sin]
    simp
  simp_rw [hinner]
  rw [MeasureTheory.setIntegral_const, smul_eq_mul, mul_one, Measure.real, Real.volume_Ioo,
    ENNReal.toReal_ofReal (by linarith [Real.pi_pos])]
  have hpi : Real.pi ≠ 0 := Real.pi_pos.ne'
  field_simp [hpi]
  ring

lemma integral_σSph2_hemisphere_z :
    ∫ x : Sph2, (if x.1 2 < 0 then x.1 2 else 0) ∂σSph2 = -(4⁻¹ : ℝ) := by
  have hm : Measurable (fun x : Sph2 => if x.1 2 < 0 then x.1 2 else 0) :=
    Measurable.ite (measurableSet_lt (measurable_coord_Sph2 2) measurable_const)
      (measurable_coord_Sph2 2) measurable_const
  have hb : ∃ C, ∀ x : Sph2, |if x.1 2 < 0 then x.1 2 else 0| ≤ C := by
    refine ⟨1, fun x => ?_⟩
    split_ifs
    · exact Sph2_coord_abs_le_one x 2
    · norm_num
  rw [integral_σSph2_eq_spherical _ hm hb]
  have hinner : ∀ θ : ℝ,
      ∫ φ in Set.Ioo 0 Real.pi, Real.sin φ * (if (sphSph2 φ θ).1 2 < 0 then (sphSph2 φ θ).1 2 else 0) =
      -(2⁻¹ : ℝ) := by
    intro θ
    have hfun : ∀ φ ∈ Set.Ioo 0 Real.pi,
        Real.sin φ * (if (sphSph2 φ θ).1 2 < 0 then (sphSph2 φ θ).1 2 else 0) =
        (Set.Ioo (Real.pi / 2) Real.pi).indicator (fun φ => Real.sin φ * Real.cos φ) φ := by
      intro φ hφ
      have hcos : Real.cos φ < 0 ↔ Real.pi / 2 < φ := by
        constructor
        · intro hc
          by_contra hle; push Not at hle
          linarith [Real.cos_nonneg_of_mem_Icc ⟨by linarith [Real.pi_pos, hφ.1], hle⟩]
        · intro hgt
          exact Real.cos_neg_of_pi_div_two_lt_of_lt hgt (by linarith [Real.pi_pos, hφ.2])
      have h2 : (sphSph2 φ θ).1 2 = Real.cos φ := by simp [sphSph2, sphE3]
      rw [h2]
      simp only [Set.indicator, Set.mem_Ioo, hφ.2, and_true, hcos]
      split_ifs <;> ring
    rw [MeasureTheory.setIntegral_congr_fun measurableSet_Ioo hfun,
      MeasureTheory.setIntegral_indicator measurableSet_Ioo,
      Set.inter_eq_right.mpr (Set.Ioo_subset_Ioo (by linarith [Real.pi_pos]) le_rfl),
      MeasureTheory.setIntegral_congr_set MeasureTheory.Ioo_ae_eq_Ioc,
      ← intervalIntegral.integral_of_le (by linarith [Real.pi_pos])]
    have hderiv : ∀ φ ∈ Set.uIcc (Real.pi / 2) Real.pi,
        HasDerivAt (fun t => -(Real.cos t ^ 2) / 2) (Real.sin φ * Real.cos φ) φ := fun φ _ => by
      have h1 := ((Real.hasDerivAt_cos φ).pow 2).neg.div_const 2
      convert h1 using 1; ring
    rw [intervalIntegral.integral_eq_sub_of_hasDerivAt hderiv
      (Continuous.intervalIntegrable (by fun_prop) _ _)]
    simp; ring
  simp_rw [hinner]
  rw [MeasureTheory.setIntegral_const, smul_eq_mul, Measure.real, Real.volume_Ioo,
    ENNReal.toReal_ofReal (by linarith [Real.pi_pos])]
  have hpi : Real.pi ≠ 0 := Real.pi_pos.ne'
  field_simp [hpi]
  ring

/-- Symmetry reflection on coordinate `k : Fin 3` as a `LinearIsometryEquiv` on `E3`. -/
def flipCoord (k : Fin 3) : E3 ≃ₗᵢ[ℝ] E3 :=
  orthToLinIso (Matrix.diagonal fun i => if i = k then (-1 : ℝ) else 1) (by
    rw [Matrix.mem_orthogonalGroup_iff]
    ext i j; fin_cases i <;> fin_cases j <;> fin_cases k <;>
      simp [Matrix.mul_apply, Matrix.diagonal, Fin.sum_univ_three])

/-- Coordinate swap `(0 ↔ 1)` and cyclic permutation `(0 → 1 → 2 → 0)` on `E3`. -/
def cyclicPerm : E3 ≃ₗᵢ[ℝ] E3 :=
  orthToLinIso !![0, 0, 1; 1, 0, 0; 0, 1, 0] (by
    rw [Matrix.mem_orthogonalGroup_iff]
    ext i j; fin_cases i <;> fin_cases j <;> simp [Matrix.mul_apply, Fin.sum_univ_three])

lemma integral_σSph2_hemisphere_x :
    ∫ x : Sph2, (if x.1 2 < 0 then x.1 0 else 0) ∂σSph2 = 0 := by
  have h := integral_sphereEquiv (flipCoord 0) (fun x : Sph2 => if x.1 2 < 0 then x.1 0 else 0)
  have hneg : (fun x : Sph2 => if (sphereEquiv (flipCoord 0) x).1 2 < 0 then
      (sphereEquiv (flipCoord 0) x).1 0 else 0) =
      fun x : Sph2 => -(if x.1 2 < 0 then x.1 0 else 0) := by
    ext x
    have h0 : (sphereEquiv (flipCoord 0) x).1 0 = -x.1 0 := by
      simp [sphereEquiv, flipCoord, orthToLinIso, Matrix.mulVec, dotProduct, Fin.sum_univ_three]
    have h2 : (sphereEquiv (flipCoord 0) x).1 2 = x.1 2 := by
      simp [sphereEquiv, flipCoord, orthToLinIso, Matrix.mulVec, dotProduct, Fin.sum_univ_three]
    rw [h0, h2]; split_ifs <;> ring
  rw [hneg, integral_neg] at h
  linarith

lemma integral_σSph2_hemisphere_y :
    ∫ x : Sph2, (if x.1 2 < 0 then x.1 1 else 0) ∂σSph2 = 0 := by
  have h := integral_sphereEquiv (flipCoord 1) (fun x : Sph2 => if x.1 2 < 0 then x.1 1 else 0)
  have hneg : (fun x : Sph2 => if (sphereEquiv (flipCoord 1) x).1 2 < 0 then
      (sphereEquiv (flipCoord 1) x).1 1 else 0) =
      fun x : Sph2 => -(if x.1 2 < 0 then x.1 1 else 0) := by
    ext x
    have h1 : (sphereEquiv (flipCoord 1) x).1 1 = -x.1 1 := by
      simp [sphereEquiv, flipCoord, orthToLinIso, Matrix.mulVec, dotProduct, Fin.sum_univ_three]
    have h2 : (sphereEquiv (flipCoord 1) x).1 2 = x.1 2 := by
      simp [sphereEquiv, flipCoord, orthToLinIso, Matrix.mulVec, dotProduct, Fin.sum_univ_three]
    rw [h1, h2]; split_ifs <;> ring
  rw [hneg, integral_neg] at h
  linarith

lemma Fin3_cases (k : Fin 3) : k = 0 ∨ k = 1 ∨ k = 2 := by
  fin_cases k <;> simp

lemma Fin4_cases (k : Fin 4) : k = 0 ∨ k = 1 ∨ k = 2 ∨ k = 3 := by
  fin_cases k <;> simp

lemma integral_σSph2_hemisphere_mul (i j : Fin 3) :
    ∫ x : Sph2, (if x.1 2 < 0 then x.1 i * x.1 j else 0) ∂σSph2 =
      if i = j then (6⁻¹ : ℝ) else 0 := by
  by_cases hij : i = j
  · subst hij
    rw [if_pos rfl]
    -- Even in `x 2`! Wait: `∫_{x2 < 0} x_i^2 = ∫_{x2 > 0} x_i^2` and `{x2 = 0}` has measure 0!
    -- Even simpler: compute `∫_{x2 < 0} x_i^2` directly from `x_0^2, x_1^2, x_2^2` via symmetry + `spherical`!
    -- Wait: `flipCoord 2` sends `{x2 < 0}` to `{x2 > 0}`, and `σSph2 {x2 = 0} = 0` (by `integral_σSph2_hemisphere_one`!).
    have heq0 : ∫ x : Sph2, (if x.1 2 = 0 then (1 : ℝ) else 0) ∂σSph2 = 0 := by
      have hlt := integral_σSph2_hemisphere_one
      have hgt : ∫ x : Sph2, (if 0 < x.1 2 then (1 : ℝ) else 0) ∂σSph2 = 2⁻¹ := by
        have hf := integral_sphereEquiv (flipCoord 2) (fun x : Sph2 => if x.1 2 < 0 then (1 : ℝ) else 0)
        rw [hlt] at hf
        rw [← hf]
        congr 1; ext x
        have h2 : (sphereEquiv (flipCoord 2) x).1 2 = -x.1 2 := by
          simp [sphereEquiv, flipCoord, orthToLinIso, Matrix.mulVec, dotProduct, Fin.sum_univ_three]
        rw [h2]; simp
      have hsum : ∫ x : Sph2, ((if x.1 2 < 0 then (1 : ℝ) else 0) +
          (if x.1 2 = 0 then (1 : ℝ) else 0) + (if 0 < x.1 2 then (1 : ℝ) else 0)) ∂σSph2 = 1 := by
        have h1 : ∀ x : Sph2, (if x.1 2 < 0 then (1 : ℝ) else 0) +
            (if x.1 2 = 0 then (1 : ℝ) else 0) + (if 0 < x.1 2 then (1 : ℝ) else 0) = 1 := fun x => by
          rcases lt_trichotomy (x.1 2) 0 with h | h | h
          · simp [h, h.ne, not_lt_of_gt h]
          · simp [h]
          · simp [h, h.ne', not_lt_of_gt h]
        simp_rw [h1]; simp
      have hint_lt : Integrable (fun x : Sph2 => if x.1 2 < 0 then (1 : ℝ) else 0) σSph2 :=
        Integrable.of_bound
          (Measurable.ite (measurableSet_lt (measurable_coord_Sph2 2) measurable_const)
            measurable_const measurable_const).aestronglyMeasurable
          1 (Filter.Eventually.of_forall fun x => by split_ifs <;> norm_num)
      have hint_eq : Integrable (fun x : Sph2 => if x.1 2 = 0 then (1 : ℝ) else 0) σSph2 :=
        Integrable.of_bound
          (Measurable.ite (measurableSet_eq_fun (measurable_coord_Sph2 2) measurable_const)
            measurable_const measurable_const).aestronglyMeasurable
          1 (Filter.Eventually.of_forall fun x => by split_ifs <;> norm_num)
      have hint_gt : Integrable (fun x : Sph2 => if 0 < x.1 2 then (1 : ℝ) else 0) σSph2 :=
        Integrable.of_bound
          (Measurable.ite (measurableSet_lt measurable_const (measurable_coord_Sph2 2))
            measurable_const measurable_const).aestronglyMeasurable
          1 (Filter.Eventually.of_forall fun x => by split_ifs <;> norm_num)
      have hint_lt_eq : Integrable (fun x : Sph2 =>
          (if x.1 2 < 0 then (1 : ℝ) else 0) + (if x.1 2 = 0 then (1 : ℝ) else 0)) σSph2 :=
        hint_lt.add hint_eq
      rw [integral_add hint_lt_eq hint_gt, integral_add hint_lt hint_eq, hlt, hgt] at hsum
      linarith
    have hsq_half : ∀ k : Fin 3,
        ∫ x : Sph2, (if x.1 2 < 0 then x.1 k * x.1 k else 0) ∂σSph2 =
        2⁻¹ * ∫ x : Sph2, x.1 k * x.1 k ∂σSph2 := by
      intro k
      have hk_sq_le : ∀ x : Sph2, x.1 k * x.1 k ≤ 1 := fun x => by
        have := Sph2_coord_abs_le_one x k
        nlinarith [abs_le.mp this]
      have hgt : ∫ x : Sph2, (if 0 < x.1 2 then x.1 k * x.1 k else 0) ∂σSph2 =
          ∫ x : Sph2, (if x.1 2 < 0 then x.1 k * x.1 k else 0) ∂σSph2 := by
        have hf := integral_sphereEquiv (flipCoord 2) (fun x : Sph2 => if x.1 2 < 0 then x.1 k * x.1 k else 0)
        rw [← hf]
        congr 1; ext x
        have h2 : (sphereEquiv (flipCoord 2) x).1 2 = -x.1 2 := by
          simp [sphereEquiv, flipCoord, orthToLinIso, Matrix.mulVec, dotProduct, Fin.sum_univ_three]
        have hk : (sphereEquiv (flipCoord 2) x).1 k * (sphereEquiv (flipCoord 2) x).1 k =
            x.1 k * x.1 k := by
          fin_cases k <;> simp [sphereEquiv, flipCoord, orthToLinIso, Matrix.mulVec, dotProduct,
            Fin.sum_univ_three]
        rw [h2, hk]; simp
      have hzero : ∫ x : Sph2, (if x.1 2 = 0 then x.1 k * x.1 k else 0) ∂σSph2 = 0 := by
        have hle : ∫ x : Sph2, (if x.1 2 = 0 then x.1 k * x.1 k else 0) ∂σSph2 ≤
            ∫ x : Sph2, (if x.1 2 = 0 then (1 : ℝ) else 0) ∂σSph2 := by
          refine integral_mono ?_ ?_ (fun x => ?_)
          · exact Integrable.of_bound
              (Measurable.ite (measurableSet_eq_fun (measurable_coord_Sph2 2) measurable_const)
                ((measurable_coord_Sph2 k).mul (measurable_coord_Sph2 k))
                measurable_const).aestronglyMeasurable
              1 (Filter.Eventually.of_forall fun x => by
                split_ifs
                · rw [Real.norm_of_nonneg (mul_self_nonneg _)]; exact hk_sq_le x
                · norm_num)
          · exact Integrable.of_bound
              (Measurable.ite (measurableSet_eq_fun (measurable_coord_Sph2 2) measurable_const)
                measurable_const measurable_const).aestronglyMeasurable
              1 (Filter.Eventually.of_forall fun x => by split_ifs <;> norm_num)
          · split_ifs
            · exact hk_sq_le x
            · rfl
        have hge : 0 ≤ ∫ x : Sph2, (if x.1 2 = 0 then x.1 k * x.1 k else 0) ∂σSph2 :=
          integral_nonneg fun x => by split_ifs; exact mul_self_nonneg _; exact le_rfl
        linarith [heq0]
      have hsum : ∫ x : Sph2, x.1 k * x.1 k ∂σSph2 =
          (∫ x : Sph2, (if x.1 2 < 0 then x.1 k * x.1 k else 0) ∂σSph2) +
          (∫ x : Sph2, (if x.1 2 = 0 then x.1 k * x.1 k else 0) ∂σSph2) +
          (∫ x : Sph2, (if 0 < x.1 2 then x.1 k * x.1 k else 0) ∂σSph2) := by
        have hint : ∀ (P : Sph2 → Prop) [DecidablePred P], MeasurableSet {x : Sph2 | P x} →
            Integrable (fun x : Sph2 => if P x then x.1 k * x.1 k else 0) σSph2 := fun P _ hP =>
          Integrable.of_bound
            (Measurable.ite hP ((measurable_coord_Sph2 k).mul (measurable_coord_Sph2 k))
              measurable_const).aestronglyMeasurable
            1 (Filter.Eventually.of_forall fun x => by
              split_ifs
              · rw [Real.norm_of_nonneg (mul_self_nonneg _)]; exact hk_sq_le x
              · norm_num)
        have h1 := hint (fun x => x.1 2 < 0) (measurableSet_lt (measurable_coord_Sph2 2) measurable_const)
        have h2 := hint (fun x => x.1 2 = 0) (measurableSet_eq_fun (measurable_coord_Sph2 2) measurable_const)
        have h3 := hint (fun x => 0 < x.1 2) (measurableSet_lt measurable_const (measurable_coord_Sph2 2))
        have h12 : Integrable (fun x : Sph2 =>
            (if x.1 2 < 0 then x.1 k * x.1 k else 0) +
            (if x.1 2 = 0 then x.1 k * x.1 k else 0)) σSph2 := h1.add h2
        rw [← integral_add h1 h2, ← integral_add h12 h3]
        congr 1; ext x
        rcases lt_trichotomy (x.1 2) 0 with h | h | h
        · simp [h, h.ne, not_lt_of_gt h]
        · simp [h]
        · simp [h, h.ne', not_lt_of_gt h]
      linarith
    have hcyc01 : ∫ x : Sph2, x.1 0 * x.1 0 ∂σSph2 = ∫ x : Sph2, x.1 2 * x.1 2 ∂σSph2 := by
      have hf := integral_sphereEquiv cyclicPerm (fun x : Sph2 => x.1 0 * x.1 0)
      rw [← hf]; congr 1; ext x
      simp [sphereEquiv, cyclicPerm, orthToLinIso, Matrix.mulVec, dotProduct, Fin.sum_univ_three]
    have hcyc12 : ∫ x : Sph2, x.1 1 * x.1 1 ∂σSph2 = ∫ x : Sph2, x.1 0 * x.1 0 ∂σSph2 := by
      have hf := integral_sphereEquiv cyclicPerm (fun x : Sph2 => x.1 1 * x.1 1)
      rw [← hf]; congr 1; ext x
      simp [sphereEquiv, cyclicPerm, orthToLinIso, Matrix.mulVec, dotProduct, Fin.sum_univ_three]
    have htot : (∫ x : Sph2, x.1 0 * x.1 0 ∂σSph2) + (∫ x : Sph2, x.1 1 * x.1 1 ∂σSph2) +
        (∫ x : Sph2, x.1 2 * x.1 2 ∂σSph2) = 1 := by
      have hint : ∀ k : Fin 3, Integrable (fun x : Sph2 => x.1 k * x.1 k) σSph2 := fun k =>
        Integrable.of_bound ((measurable_coord_Sph2 k).mul (measurable_coord_Sph2 k)).aestronglyMeasurable
          1 (Filter.Eventually.of_forall fun x => by
            have := Sph2_coord_abs_le_one x k
            rw [Real.norm_of_nonneg (mul_self_nonneg _)]; nlinarith [abs_le.mp this])
      have h01 : Integrable (fun x : Sph2 => x.1 0 * x.1 0 + x.1 1 * x.1 1) σSph2 :=
        (hint 0).add (hint 1)
      rw [← integral_add (hint 0) (hint 1), ← integral_add h01 (hint 2)]
      have h1 : ∀ x : Sph2, x.1 0 * x.1 0 + x.1 1 * x.1 1 + x.1 2 * x.1 2 = 1 := fun x => Sph2_normSq3 x
      simp_rw [h1]; simp
    rw [hsq_half i]
    rcases Fin3_cases i with rfl | rfl | rfl <;> linarith
  · rw [if_neg hij]
    have hex : ∃ k : Fin 3, k ≠ 2 ∧ (k = i ∨ k = j) := by
      fin_cases i <;> fin_cases j <;>
        first | exact (hij rfl).elim | exact ⟨0, by decide, by decide⟩ | exact ⟨1, by decide, by decide⟩
    obtain ⟨k, hk2, hkij⟩ := hex
    have hf := integral_sphereEquiv (flipCoord k) (fun x : Sph2 => if x.1 2 < 0 then x.1 i * x.1 j else 0)
    have hneg : (fun x : Sph2 => if (sphereEquiv (flipCoord k) x).1 2 < 0 then
        (sphereEquiv (flipCoord k) x).1 i * (sphereEquiv (flipCoord k) x).1 j else 0) =
        fun x : Sph2 => -(if x.1 2 < 0 then x.1 i * x.1 j else 0) := by
      ext x
      have h2 : (sphereEquiv (flipCoord k) x).1 2 = x.1 2 := by
        fin_cases k <;> simp_all [sphereEquiv, flipCoord, orthToLinIso, Matrix.mulVec, dotProduct,
          Fin.sum_univ_three]
      have hprod : (sphereEquiv (flipCoord k) x).1 i * (sphereEquiv (flipCoord k) x).1 j =
          -(x.1 i * x.1 j) := by
        fin_cases i <;> fin_cases j <;> fin_cases k <;>
          simp_all [sphereEquiv, flipCoord, orthToLinIso, Matrix.mulVec, dotProduct,
            Fin.sum_univ_three] <;> ring
      rw [h2, hprod]; split_ifs <;> ring
    rw [hneg, integral_neg] at hf
    linarith

lemma integral_σSph2_abs_z : ∫ x : Sph2, |x.1 2| ∂σSph2 = 2⁻¹ := by
  have hneg := integral_σSph2_hemisphere_z
  have hpos : ∫ x : Sph2, (if 0 < x.1 2 then x.1 2 else 0) ∂σSph2 = 4⁻¹ := by
    have hf := integral_sphereEquiv (flipCoord 2) (fun x : Sph2 => if x.1 2 < 0 then x.1 2 else 0)
    rw [hneg] at hf
    have hrew : (fun x : Sph2 => if (sphereEquiv (flipCoord 2) x).1 2 < 0 then
        (sphereEquiv (flipCoord 2) x).1 2 else 0) =
        fun x : Sph2 => -(if 0 < x.1 2 then x.1 2 else 0) := by
      ext x
      have h2 : (sphereEquiv (flipCoord 2) x).1 2 = -x.1 2 := by
        simp [sphereEquiv, flipCoord, orthToLinIso, Matrix.mulVec, dotProduct, Fin.sum_univ_three]
      rw [h2]; by_cases h : 0 < x.1 2 <;> simp [h]
    rw [hrew, integral_neg] at hf
    linarith
  have hint_pos : Integrable (fun x : Sph2 => if 0 < x.1 2 then x.1 2 else 0) σSph2 :=
    Integrable.of_bound
      (Measurable.ite (measurableSet_lt measurable_const (measurable_coord_Sph2 2))
        (measurable_coord_Sph2 2) measurable_const).aestronglyMeasurable
      1 (Filter.Eventually.of_forall fun x => by
        split_ifs
        · rw [Real.norm_eq_abs]; exact Sph2_coord_abs_le_one x 2
        · norm_num)
  have hint_neg : Integrable (fun x : Sph2 => if x.1 2 < 0 then x.1 2 else 0) σSph2 :=
    Integrable.of_bound
      (Measurable.ite (measurableSet_lt (measurable_coord_Sph2 2) measurable_const)
        (measurable_coord_Sph2 2) measurable_const).aestronglyMeasurable
      1 (Filter.Eventually.of_forall fun x => by
        split_ifs
        · rw [Real.norm_eq_abs]; exact Sph2_coord_abs_le_one x 2
        · norm_num)
  have habs : (fun x : Sph2 => |x.1 2|) =
      fun x : Sph2 => (if 0 < x.1 2 then x.1 2 else 0) - (if x.1 2 < 0 then x.1 2 else 0) := by
    ext x
    rcases lt_trichotomy (x.1 2) 0 with h | h | h
    · simp [h, not_lt_of_gt h, abs_of_neg h]
    · simp [h]
    · simp [h, not_lt_of_gt h, abs_of_pos h]
  rw [habs, integral_sub hint_pos hint_neg, hpos, hneg]
  norm_num

lemma integral_σSph2_abs_dot3 (m : Fin 3 → ℝ) :
    ∫ a : Sph2, |dot3 (fun i => a.1 i) m| ∂σSph2 = 2⁻¹ * Real.sqrt (normSq3 m) := by
  by_cases hm : normSq3 m = 0
  · have hm0 : m = 0 := by
      ext k; unfold normSq3 dot3 at hm
      have hsq : m k * m k = 0 := by
        rcases Fin3_cases k with rfl | rfl | rfl <;>
          nlinarith [mul_self_nonneg (m 0), mul_self_nonneg (m 1), mul_self_nonneg (m 2)]
      exact mul_self_eq_zero.mp hsq
    simp [hm0, dot3, normSq3]
  · have hpos : 0 < normSq3 m := lt_of_le_of_ne (normSq3_nonneg m) (Ne.symm hm)
    set r := Real.sqrt (normSq3 m)
    have hr : 0 < r := Real.sqrt_pos.mpr hpos
    have hr2 : r * r = normSq3 m := Real.mul_self_sqrt hpos.le
    let u : Fin 3 → ℝ := fun k => m k / r
    have hu : normSq3 u = 1 := by
      simp only [normSq3, dot3, u]
      field_simp [hr.ne']
      unfold normSq3 dot3 at hr2; linarith
    obtain ⟨R, hR⟩ := exists_SO3_mulVec_e2 (toSph2 u hu)
    let L := orthToLinIso R.1 R.2.1
    rw [← integral_sphereEquiv L]
    have hrew : ∀ a : Sph2, |dot3 (fun i => (sphereEquiv L a).1 i) m| = r * |a.1 2| := by
      intro a
      have hm_eq : m = fun i => r * u i := by
        ext i; simp only [u]; field_simp [hr.ne']
      have hu_eq : u = R.1 *ᵥ ![0, 0, 1] := hR.symm
      have hd : dot3 (fun i => (sphereEquiv L a).1 i) m = r * a.1 2 := by
        have horth : R.1ᵀ * R.1 = 1 := orth_transpose_mul_self R.2.1
        have hdot : dotProduct (R.1 *ᵥ a.1.ofLp) (R.1 *ᵥ ![0, 0, 1]) =
            dotProduct a.1.ofLp ![0, 0, 1] := by
          calc dotProduct (R.1 *ᵥ a.1.ofLp) (R.1 *ᵥ ![0, 0, 1])
              = ((R.1 *ᵥ a.1.ofLp) ᵥ* R.1) ⬝ᵥ ![0, 0, 1] := Matrix.dotProduct_mulVec _ _ _
            _ = (R.1ᵀ *ᵥ (R.1 *ᵥ a.1.ofLp)) ⬝ᵥ ![0, 0, 1] := by rw [← Matrix.mulVec_transpose]
            _ = ((R.1ᵀ * R.1) *ᵥ a.1.ofLp) ⬝ᵥ ![0, 0, 1] := by rw [Matrix.mulVec_mulVec]
            _ = a.1.ofLp ⬝ᵥ ![0, 0, 1] := by rw [horth, Matrix.one_mulVec]
        have h1 : dot3 (fun i => (sphereEquiv L a).1 i) m =
            r * dotProduct (R.1 *ᵥ a.1.ofLp) (R.1 *ᵥ ![0, 0, 1]) := by
          rw [hm_eq, hu_eq]
          simp [sphereEquiv, L, orthToLinIso, dot3, dotProduct, Fin.sum_univ_three]
          ring
        rw [h1, hdot]
        simp [dotProduct, Fin.sum_univ_three]
      rw [hd, abs_mul, abs_of_pos hr]
    simp_rw [hrew, integral_const_mul, integral_σSph2_abs_z]
    ring

end SphereAndSO3

/-! ### Section 3: Forward Direction — Projective LHS Model for `ρ_state` -/

section ForwardLHS

/-- Coherent state map `Sph2 → DensityOperator (Fin 4)`. -/
def cohState (x : Sph2) : DensityOperator (Fin 4) :=
  ⟨cohMat (fun i => x.1 i), cohMat_posSemidef (Sph2_normSq3 x), cohMat_trace (Sph2_normSq3 x)⟩

lemma continuous_cohState : Continuous cohState := by
  refine Continuous.subtype_mk ?_ _
  refine continuous_pi fun i => continuous_pi fun j => ?_
  have hc : ∀ k : Fin 3, Continuous (fun x : Sph2 => (x.1 k : ℂ)) := fun k =>
    Complex.continuous_ofReal.comp ((EuclideanSpace.proj k).continuous.comp continuous_subtype_val)
  have hS : Continuous (fun x : Sph2 => Svec (fun k => x.1 k) i j) := by
    simp only [Svec, Matrix.add_apply, Matrix.smul_apply, smul_eq_mul]
    fun_prop
  have hS2 : Continuous (fun x : Sph2 => (Svec (fun k => x.1 k) * Svec (fun k => x.1 k)) i j) := by
    simp only [Matrix.mul_apply]
    refine continuous_finset_sum _ fun m _ => ?_
    have h1 : Continuous (fun x : Sph2 => Svec (fun k => x.1 k) i m) := by
      simp only [Svec, Matrix.add_apply, Matrix.smul_apply, smul_eq_mul]; fun_prop
    have h2 : Continuous (fun x : Sph2 => Svec (fun k => x.1 k) m j) := by
      simp only [Svec, Matrix.add_apply, Matrix.smul_apply, smul_eq_mul]; fun_prop
    exact h1.mul h2
  simp only [cohState, cohMat, Matrix.smul_apply, Matrix.add_apply, smul_eq_mul]
  exact continuous_const.mul (hS2.add hS)

lemma spinVec_cohState (x : Sph2) : spinVec (cohState x) = fun k => x.1 k :=
  spinVec_cohMat (Sph2_normSq3 x)

lemma continuous_density_entry (i j : Fin 4) :
    Continuous (fun τ : DensityOperator (Fin 4) => τ.val i j) :=
  (continuous_apply j).comp ((continuous_apply i).comp
    (continuous_subtype_val : Continuous (fun τ : DensityOperator (Fin 4) => τ.val)))

/-- Hidden-state probability measure on `DensityOperator (Fin 4)`. -/
def μLHS : Measure (DensityOperator (Fin 4)) := Measure.map cohState σSph2

instance : IsProbabilityMeasure μLHS where
  measure_univ := by
    rw [μLHS, Measure.map_apply continuous_cohState.measurable MeasurableSet.univ,
      Set.preimage_univ, measure_univ]

lemma integral_complex_decomp {α : Type*} [MeasurableSpace α] {μ : Measure α}
    {f g : α → ℝ} (hf : Integrable f μ) (hg : Integrable g μ) :
    ∫ x, ((f x : ℂ) + (g x : ℂ) * I) ∂μ =
      ((∫ x, f x ∂μ : ℝ) : ℂ) + ((∫ x, g x ∂μ : ℝ) : ℂ) * I := by
  have hf' : Integrable (fun x => (f x : ℂ)) μ := Complex.ofRealCLM.integrable_comp hf
  have hg' : Integrable (fun x => (g x : ℂ) * I) μ :=
    (Complex.ofRealCLM.integrable_comp hg).mul_const I
  have h1 : ∫ x, (f x : ℂ) ∂μ = ((∫ x, f x ∂μ : ℝ) : ℂ) :=
    Complex.ofRealCLM.integral_comp_comm hf
  have h2 : ∫ x, (g x : ℂ) ∂μ = ((∫ x, g x ∂μ : ℝ) : ℂ) :=
    Complex.ofRealCLM.integral_comp_comm hg
  rw [integral_add hf' hg', integral_mul_const, h1, h2]

lemma integrable_hemisphere_one :
    Integrable (fun x : Sph2 => if x.1 2 < 0 then (1 : ℝ) else 0) σSph2 :=
  Integrable.of_bound
    (Measurable.ite (measurableSet_lt (measurable_coord_Sph2 2) measurable_const)
      measurable_const measurable_const).aestronglyMeasurable
    1 (Filter.Eventually.of_forall fun x => by split_ifs <;> norm_num)

lemma integrable_hemisphere_coord (k : Fin 3) :
    Integrable (fun x : Sph2 => if x.1 2 < 0 then x.1 k else 0) σSph2 :=
  Integrable.of_bound
    (Measurable.ite (measurableSet_lt (measurable_coord_Sph2 2) measurable_const)
      (measurable_coord_Sph2 k) measurable_const).aestronglyMeasurable
    1 (Filter.Eventually.of_forall fun x => by
      split_ifs
      · rw [Real.norm_eq_abs]; exact Sph2_coord_abs_le_one x k
      · norm_num)

lemma integrable_hemisphere_mul (a b : Fin 3) :
    Integrable (fun x : Sph2 => if x.1 2 < 0 then x.1 a * x.1 b else 0) σSph2 :=
  Integrable.of_bound
    (Measurable.ite (measurableSet_lt (measurable_coord_Sph2 2) measurable_const)
      ((measurable_coord_Sph2 a).mul (measurable_coord_Sph2 b))
      measurable_const).aestronglyMeasurable
    1 (Filter.Eventually.of_forall fun x => by
      split_ifs
      · rw [Real.norm_eq_abs, abs_mul]
        have ha := Sph2_coord_abs_le_one x a
        have hb := Sph2_coord_abs_le_one x b
        nlinarith [abs_nonneg (x.1 a), abs_nonneg (x.1 b)]
      · norm_num)

lemma integral_σSph2_hemisphere_cohMat (i j : Fin 4) :
    ∫ x : Sph2, (if x.1 2 < 0 then (1 : ℂ) else 0) * cohMat (fun k => x.1 k) i j ∂σSph2 =
      ((6⁻¹ : ℂ) • P3 - (8⁻¹ : ℂ) • S2) i j := by
  have hcoh : ∀ x : Sph2, cohMat (fun k => x.1 k) =
      (2⁻¹ : ℂ) • (P3 - projVec4 (fun k => x.1 k) + Svec (fun k => x.1 k)) := fun x => by
    rw [cohMat, Svec_sq, Sph2_normSq3 x]; simp
  simp_rw [hcoh]
  have h1 := integrable_hemisphere_one
  have hc0 := integrable_hemisphere_coord 0
  have hc1 := integrable_hemisphere_coord 1
  have hc2 := integrable_hemisphere_coord 2
  have hm := integrable_hemisphere_mul
  have i1 := integral_σSph2_hemisphere_one
  have ix := integral_σSph2_hemisphere_x
  have iy := integral_σSph2_hemisphere_y
  have iz := integral_σSph2_hemisphere_z
  have imul := integral_σSph2_hemisphere_mul
  have hofR : ∀ {f : Sph2 → ℝ}, Integrable f σSph2 →
      (∫ x : Sph2, (f x : ℂ) ∂σSph2) = ((∫ x : Sph2, f x ∂σSph2 : ℝ) : ℂ) :=
    fun hf => Complex.ofRealCLM.integral_comp_comm hf
  rcases Fin4_cases i with rfl | rfl | rfl | rfl <;>
  rcases Fin4_cases j with rfl | rfl | rfl | rfl
  -- Diagonal (0,0), (1,1), (2,2)
  · have hrew : (fun x : Sph2 => (if x.1 2 < 0 then (1 : ℂ) else 0) *
        ((2⁻¹ : ℂ) • (P3 - projVec4 (fun k => x.1 k) + Svec (fun k => x.1 k))) 0 0) =
        fun x => (((2⁻¹ : ℝ) * ((if x.1 2 < 0 then (1 : ℝ) else 0) -
          (if x.1 2 < 0 then x.1 0 * x.1 0 else 0)) : ℝ) : ℂ) := by
      ext x; split_ifs <;> simp [P3, projVec4, vec4, Svec, S0, S1, S2, Matrix.vecMulVec_apply] <;> ring
    rw [hrew, hofR (f := fun x : Sph2 => (2⁻¹ : ℝ) * ((if x.1 2 < 0 then (1 : ℝ) else 0) -
        (if x.1 2 < 0 then x.1 0 * x.1 0 else 0))) ((h1.sub (hm 0 0)).const_mul _),
      integral_const_mul, integral_sub h1 (hm 0 0), i1, imul 0 0]
    simp [P3, S2]; norm_num
  -- (0, 1): (1/2)(-x0 x1 - I x2)
  · have hrew : (fun x : Sph2 => (if x.1 2 < 0 then (1 : ℂ) else 0) *
        ((2⁻¹ : ℂ) • (P3 - projVec4 (fun k => x.1 k) + Svec (fun k => x.1 k))) 0 1) =
        fun x => (((-(2⁻¹ : ℝ)) * (if x.1 2 < 0 then x.1 0 * x.1 1 else 0) : ℝ) : ℂ) +
          (((-(2⁻¹ : ℝ)) * (if x.1 2 < 0 then x.1 2 else 0) : ℝ) : ℂ) * I := by
      ext x; split_ifs <;> simp [P3, projVec4, vec4, Svec, S0, S1, S2, Matrix.vecMulVec_apply] <;> ring
    rw [hrew, integral_complex_decomp ((hm 0 1).const_mul _) (hc2.const_mul _),
      integral_const_mul, integral_const_mul, imul 0 1, iz]
    simp [P3, S2]; ring
  -- (0, 2): (1/2)(-x0 x2 + I x1)
  · have hrew : (fun x : Sph2 => (if x.1 2 < 0 then (1 : ℂ) else 0) *
        ((2⁻¹ : ℂ) • (P3 - projVec4 (fun k => x.1 k) + Svec (fun k => x.1 k))) 0 2) =
        fun x => (((-(2⁻¹ : ℝ)) * (if x.1 2 < 0 then x.1 0 * x.1 2 else 0) : ℝ) : ℂ) +
          (((2⁻¹ : ℝ) * (if x.1 2 < 0 then x.1 1 else 0) : ℝ) : ℂ) * I := by
      ext x; split_ifs <;> simp [P3, projVec4, vec4, Svec, S0, S1, S2, Matrix.vecMulVec_apply] <;> ring
    rw [hrew, integral_complex_decomp ((hm 0 2).const_mul _) (hc1.const_mul _),
      integral_const_mul, integral_const_mul, imul 0 2, iy]
    simp [P3, S2]
  -- (0, 3): 0
  · simp [P3, projVec4, vec4, Svec, S0, S1, S2, Matrix.vecMulVec_apply]
  -- (1, 0): (1/2)(-x1 x0 + I x2)
  · have hrew : (fun x : Sph2 => (if x.1 2 < 0 then (1 : ℂ) else 0) *
        ((2⁻¹ : ℂ) • (P3 - projVec4 (fun k => x.1 k) + Svec (fun k => x.1 k))) 1 0) =
        fun x => (((-(2⁻¹ : ℝ)) * (if x.1 2 < 0 then x.1 1 * x.1 0 else 0) : ℝ) : ℂ) +
          (((2⁻¹ : ℝ) * (if x.1 2 < 0 then x.1 2 else 0) : ℝ) : ℂ) * I := by
      ext x; split_ifs <;> simp [P3, projVec4, vec4, Svec, S0, S1, S2, Matrix.vecMulVec_apply] <;> ring
    rw [hrew, integral_complex_decomp ((hm 1 0).const_mul _) (hc2.const_mul _),
      integral_const_mul, integral_const_mul, imul 1 0, iz]
    simp [P3, S2]; ring
  -- (1, 1)
  · have hrew : (fun x : Sph2 => (if x.1 2 < 0 then (1 : ℂ) else 0) *
        ((2⁻¹ : ℂ) • (P3 - projVec4 (fun k => x.1 k) + Svec (fun k => x.1 k))) 1 1) =
        fun x => (((2⁻¹ : ℝ) * ((if x.1 2 < 0 then (1 : ℝ) else 0) -
          (if x.1 2 < 0 then x.1 1 * x.1 1 else 0)) : ℝ) : ℂ) := by
      ext x; split_ifs <;> simp [P3, projVec4, vec4, Svec, S0, S1, S2, Matrix.vecMulVec_apply] <;> ring
    rw [hrew, hofR (f := fun x : Sph2 => (2⁻¹ : ℝ) * ((if x.1 2 < 0 then (1 : ℝ) else 0) -
        (if x.1 2 < 0 then x.1 1 * x.1 1 else 0))) ((h1.sub (hm 1 1)).const_mul _),
      integral_const_mul, integral_sub h1 (hm 1 1), i1, imul 1 1]
    simp [P3, S2]; norm_num
  -- (1, 2): (1/2)(-x1 x2 - I x0)
  · have hrew : (fun x : Sph2 => (if x.1 2 < 0 then (1 : ℂ) else 0) *
        ((2⁻¹ : ℂ) • (P3 - projVec4 (fun k => x.1 k) + Svec (fun k => x.1 k))) 1 2) =
        fun x => (((-(2⁻¹ : ℝ)) * (if x.1 2 < 0 then x.1 1 * x.1 2 else 0) : ℝ) : ℂ) +
          (((-(2⁻¹ : ℝ)) * (if x.1 2 < 0 then x.1 0 else 0) : ℝ) : ℂ) * I := by
      ext x; split_ifs <;> simp [P3, projVec4, vec4, Svec, S0, S1, S2, Matrix.vecMulVec_apply] <;> ring
    rw [hrew, integral_complex_decomp ((hm 1 2).const_mul _) (hc0.const_mul _),
      integral_const_mul, integral_const_mul, imul 1 2, ix]
    simp [P3, S2]
  -- (1, 3): 0
  · simp [P3, projVec4, vec4, Svec, S0, S1, S2, Matrix.vecMulVec_apply]
  -- (2, 0): (1/2)(-x2 x0 - I x1)
  · have hrew : (fun x : Sph2 => (if x.1 2 < 0 then (1 : ℂ) else 0) *
        ((2⁻¹ : ℂ) • (P3 - projVec4 (fun k => x.1 k) + Svec (fun k => x.1 k))) 2 0) =
        fun x => (((-(2⁻¹ : ℝ)) * (if x.1 2 < 0 then x.1 2 * x.1 0 else 0) : ℝ) : ℂ) +
          (((-(2⁻¹ : ℝ)) * (if x.1 2 < 0 then x.1 1 else 0) : ℝ) : ℂ) * I := by
      ext x; split_ifs <;> simp [P3, projVec4, vec4, Svec, S0, S1, S2, Matrix.vecMulVec_apply] <;> ring
    rw [hrew, integral_complex_decomp ((hm 2 0).const_mul _) (hc1.const_mul _),
      integral_const_mul, integral_const_mul, imul 2 0, iy]
    simp [P3, S2]
  -- (2, 1): (1/2)(-x2 x1 + I x0)
  · have hrew : (fun x : Sph2 => (if x.1 2 < 0 then (1 : ℂ) else 0) *
        ((2⁻¹ : ℂ) • (P3 - projVec4 (fun k => x.1 k) + Svec (fun k => x.1 k))) 2 1) =
        fun x => (((-(2⁻¹ : ℝ)) * (if x.1 2 < 0 then x.1 2 * x.1 1 else 0) : ℝ) : ℂ) +
          (((2⁻¹ : ℝ) * (if x.1 2 < 0 then x.1 0 else 0) : ℝ) : ℂ) * I := by
      ext x; split_ifs <;> simp [P3, projVec4, vec4, Svec, S0, S1, S2, Matrix.vecMulVec_apply] <;> ring
    rw [hrew, integral_complex_decomp ((hm 2 1).const_mul _) (hc0.const_mul _),
      integral_const_mul, integral_const_mul, imul 2 1, ix]
    simp [P3, S2]
  -- (2, 2)
  · have hrew : (fun x : Sph2 => (if x.1 2 < 0 then (1 : ℂ) else 0) *
        ((2⁻¹ : ℂ) • (P3 - projVec4 (fun k => x.1 k) + Svec (fun k => x.1 k))) 2 2) =
        fun x => (((2⁻¹ : ℝ) * ((if x.1 2 < 0 then (1 : ℝ) else 0) -
          (if x.1 2 < 0 then x.1 2 * x.1 2 else 0)) : ℝ) : ℂ) := by
      ext x; split_ifs <;> simp [P3, projVec4, vec4, Svec, S0, S1, S2, Matrix.vecMulVec_apply] <;> ring
    rw [hrew, hofR (f := fun x : Sph2 => (2⁻¹ : ℝ) * ((if x.1 2 < 0 then (1 : ℝ) else 0) -
        (if x.1 2 < 0 then x.1 2 * x.1 2 else 0))) ((h1.sub (hm 2 2)).const_mul _),
      integral_const_mul, integral_sub h1 (hm 2 2), i1, imul 2 2]
    simp [P3, S2]; norm_num
  -- (2, 3), (3, 0), (3, 1), (3, 2), (3, 3): all 0
  · simp [P3, projVec4, vec4, Svec, S0, S1, S2, Matrix.vecMulVec_apply]
  · simp [P3, projVec4, vec4, Svec, S0, S1, S2, Matrix.vecMulVec_apply]
  · simp [P3, projVec4, vec4, Svec, S0, S1, S2, Matrix.vecMulVec_apply]
  · simp [P3, projVec4, vec4, Svec, S0, S1, S2, Matrix.vecMulVec_apply]
  · simp [P3, projVec4, vec4, Svec, S0, S1, S2, Matrix.vecMulVec_apply]

lemma integrable_hemisphere_cohMat_entry (v : Fin 3 → ℝ) (i j : Fin 4) :
    Integrable (fun x : Sph2 =>
      (if dot3 v (fun k => x.1 k) < 0 then (1 : ℂ) else 0) *
        cohMat (fun k => x.1 k) i j) σSph2 := by
  have hdot_meas : Measurable (fun x : Sph2 => dot3 v (fun k => x.1 k)) := by
    unfold dot3
    exact ((measurable_const.mul (measurable_coord_Sph2 0)).add
      (measurable_const.mul (measurable_coord_Sph2 1))).add
      (measurable_const.mul (measurable_coord_Sph2 2))
  have h1 : Measurable (fun x : Sph2 => if dot3 v (fun k => x.1 k) < 0 then (1 : ℂ) else 0) :=
    Measurable.ite (measurableSet_lt hdot_meas measurable_const) measurable_const measurable_const
  have h2 : Measurable (fun x : Sph2 => cohMat (fun k => x.1 k) i j) :=
    ((continuous_density_entry i j).comp continuous_cohState).measurable
  refine Integrable.of_bound (h1.mul h2).aestronglyMeasurable 2 (Filter.Eventually.of_forall fun x => ?_)
  have hb := densityOperator_entry_norm_le (cohState x) i j
  split_ifs
  · simpa [cohState] using hb
  · simp

lemma integral_σSph2_hemisphere_cohMat_dir {v : Fin 3 → ℝ} (hv : normSq3 v = 1) (i j : Fin 4) :
    ∫ x : Sph2, (if dot3 v (fun k => x.1 k) < 0 then (1 : ℂ) else 0) *
        cohMat (fun k => x.1 k) i j ∂σSph2 =
      ((6⁻¹ : ℂ) • P3 - (8⁻¹ : ℂ) • Svec v) i j := by
  obtain ⟨R, hR⟩ := exists_SO3_mulVec_e2 (toSph2 v hv)
  let L := orthToLinIso R.1 R.2.1
  rw [← integral_sphereEquiv L]
  have hdot : ∀ x : Sph2, dot3 v (fun k => (sphereEquiv L x).1 k) = x.1 2 := by
    intro x
    have horth := orth_transpose_mul_self R.2.1
    have hv' : v = R.1 *ᵥ ![0, 0, 1] := hR.symm
    have h1 : dot3 v (fun k => (sphereEquiv L x).1 k) =
        dotProduct (R.1 *ᵥ ![0, 0, 1]) (R.1 *ᵥ x.1.ofLp) := by
      rw [hv']; simp [sphereEquiv, L, orthToLinIso, dot3, dotProduct, Fin.sum_univ_three]
    rw [h1]
    calc dotProduct (R.1 *ᵥ ![0, 0, 1]) (R.1 *ᵥ x.1.ofLp)
        = ((R.1 *ᵥ ![0, 0, 1]) ᵥ* R.1) ⬝ᵥ x.1.ofLp := Matrix.dotProduct_mulVec _ _ _
      _ = (R.1ᵀ *ᵥ (R.1 *ᵥ ![0, 0, 1])) ⬝ᵥ x.1.ofLp := by rw [← Matrix.mulVec_transpose]
      _ = ((R.1ᵀ * R.1) *ᵥ ![0, 0, 1]) ⬝ᵥ x.1.ofLp := by rw [Matrix.mulVec_mulVec]
      _ = ![0, 0, 1] ⬝ᵥ x.1.ofLp := by rw [horth, Matrix.one_mulVec]
      _ = x.1 2 := by simp [dotProduct, Fin.sum_univ_three]
  have hcoh : ∀ x : Sph2, cohMat (fun k => (sphereEquiv L x).1 k) =
      embed4 R.1 * cohMat (fun k => x.1 k) * (embed4 R.1)ᴴ := fun x => by
    have : (fun k => (sphereEquiv L x).1 k) = R.1 *ᵥ (fun k => x.1 k) := rfl
    rw [this, embed4_mul_cohMat_mul_conjTranspose]
  have hrew : ∀ x : Sph2,
      (if dot3 v (fun k => (sphereEquiv L x).1 k) < 0 then (1 : ℂ) else 0) *
        cohMat (fun k => (sphereEquiv L x).1 k) i j =
      ∑ k : Fin 4, ∑ l : Fin 4, embed4 R.1 i k * (embed4 R.1)ᴴ l j *
        ((if x.1 2 < 0 then (1 : ℂ) else 0) * cohMat (fun m => x.1 m) k l) := by
    intro x
    rw [hdot, hcoh]
    simp only [Matrix.mul_apply, Finset.mul_sum, Finset.sum_mul]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun k _ => Finset.sum_congr rfl fun l _ => by ring
  simp_rw [hrew]
  have hint_kl : ∀ k l : Fin 4, Integrable (fun x : Sph2 =>
      (if x.1 2 < 0 then (1 : ℂ) else 0) * cohMat (fun m => x.1 m) k l) σSph2 := fun k l => by
    have h := integrable_hemisphere_cohMat_entry ![0, 0, 1] k l
    convert h using 1; ext x; simp [dot3]
  rw [integral_finsetSum _ fun k _ => integrable_finset_sum _ fun l _ => (hint_kl k l).const_mul _]
  have hsum : ∑ k : Fin 4, ∫ x : Sph2, ∑ l : Fin 4, embed4 R.1 i k * (embed4 R.1)ᴴ l j *
      ((if x.1 2 < 0 then (1 : ℂ) else 0) * cohMat (fun m => x.1 m) k l) ∂σSph2 =
      (embed4 R.1 * ((6⁻¹ : ℂ) • P3 - (8⁻¹ : ℂ) • S2) * (embed4 R.1)ᴴ) i j := by
    simp_rw [integral_finsetSum _ fun l _ => (hint_kl _ l).const_mul _, integral_const_mul,
      integral_σSph2_hemisphere_cohMat]
    simp only [Matrix.mul_apply, Finset.sum_mul]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun k _ => Finset.sum_congr rfl fun l _ => by ring
  rw [hsum]
  have hP3R : embed4 R.1 * P3 * (embed4 R.1)ᴴ = P3 := by
    rw [← embed4_one, embed4_mul_embed4, mul_one, embed4_conjTranspose, embed4_mul_embed4,
      orth_mul_transpose R.2.1, embed4_one]
  have hS2R : embed4 R.1 * S2 * (embed4 R.1)ᴴ = Svec v := by
    have hS2 : S2 = Svec ![0, 0, 1] := by
      simp [Svec, Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_two]
    rw [hS2, embed4_mul_Svec_mul_conjTranspose, hR]; rfl
  have hconj : embed4 R.1 * ((6⁻¹ : ℂ) • P3 - (8⁻¹ : ℂ) • S2) * (embed4 R.1)ᴴ =
      (6⁻¹ : ℂ) • P3 - (8⁻¹ : ℂ) • Svec v := by
    rw [mul_sub, sub_mul, Matrix.mul_smul, smul_mul_assoc, Matrix.mul_smul, smul_mul_assoc,
      hP3R, hS2R]
  rw [hconj]

lemma integral_σSph2_cohMat (i j : Fin 4) :
    ∫ x : Sph2, cohMat (fun k => x.1 k) i j ∂σSph2 = ((3⁻¹ : ℂ) • P3) i j := by
  have he2 : normSq3 ![0, 0, 1] = 1 := by simp [normSq3, dot3]
  have hme2 : normSq3 ![0, 0, -1] = 1 := by simp [normSq3, dot3]
  have hneg := integral_σSph2_hemisphere_cohMat_dir he2 i j
  have hpos := integral_σSph2_hemisphere_cohMat_dir hme2 i j
  have hlt_eq : ∀ x : Sph2, dot3 ![0, 0, 1] (fun k => x.1 k) = x.1 2 := fun x => by simp [dot3]
  have hgt_eq : ∀ x : Sph2, dot3 ![0, 0, -1] (fun k => x.1 k) = -x.1 2 := fun x => by simp [dot3]
  simp_rw [hlt_eq] at hneg
  simp_rw [hgt_eq] at hpos
  have hint_neg : Integrable (fun x : Sph2 =>
      (if x.1 2 < 0 then (1 : ℂ) else 0) * cohMat (fun k => x.1 k) i j) σSph2 := by
    convert integrable_hemisphere_cohMat_entry ![0, 0, 1] i j using 1
    ext x; simp [dot3]
  have hint_pos : Integrable (fun x : Sph2 =>
      (if -x.1 2 < 0 then (1 : ℂ) else 0) * cohMat (fun k => x.1 k) i j) σSph2 := by
    convert integrable_hemisphere_cohMat_entry ![0, 0, -1] i j using 1
    ext x; simp [dot3]
  have hint_eq : Integrable (fun x : Sph2 =>
      (if x.1 2 = 0 then (1 : ℂ) else 0) * cohMat (fun k => x.1 k) i j) σSph2 := by
    have h1 : Measurable (fun x : Sph2 => if x.1 2 = 0 then (1 : ℂ) else 0) :=
      Measurable.ite (measurableSet_eq_fun (measurable_coord_Sph2 2) measurable_const)
        measurable_const measurable_const
    have h2 : Measurable (fun x : Sph2 => cohMat (fun k => x.1 k) i j) :=
      ((continuous_density_entry i j).comp continuous_cohState).measurable
    refine Integrable.of_bound (h1.mul h2).aestronglyMeasurable 2 (Filter.Eventually.of_forall fun x => ?_)
    split_ifs
    · simpa [cohState] using densityOperator_entry_norm_le (cohState x) i j
    · simp
  have hzero : ∫ x : Sph2, (if x.1 2 = 0 then (1 : ℂ) else 0) *
      cohMat (fun k => x.1 k) i j ∂σSph2 = 0 := by
    -- Norm bounded by `2 * (if x.1 2 = 0 then 1 else 0)`, whose integral is `0`!
    have hnorm_le : ‖∫ x : Sph2, (if x.1 2 = 0 then (1 : ℂ) else 0) *
        cohMat (fun k => x.1 k) i j ∂σSph2‖ ≤
        ∫ x : Sph2, (2 : ℝ) * (if x.1 2 = 0 then (1 : ℝ) else 0) ∂σSph2 := by
      refine (MeasureTheory.norm_integral_le_integral_norm _).trans ?_
      refine integral_mono hint_eq.norm ?_ (fun x => ?_)
      · exact (Integrable.of_bound
          (Measurable.ite (measurableSet_eq_fun (measurable_coord_Sph2 2) measurable_const)
            measurable_const measurable_const).aestronglyMeasurable
          1 (Filter.Eventually.of_forall fun x => by split_ifs <;> norm_num)).const_mul 2
      · split_ifs
        · simpa [cohState] using densityOperator_entry_norm_le (cohState x) i j
        · simp
    have heq_int : ∫ x : Sph2, (if x.1 2 = 0 then (1 : ℝ) else 0) ∂σSph2 = 0 := by
      have hlt := integral_σSph2_hemisphere_one
      have hgt : ∫ x : Sph2, (if 0 < x.1 2 then (1 : ℝ) else 0) ∂σSph2 = 2⁻¹ := by
        have hf := integral_sphereEquiv (flipCoord 2) (fun x : Sph2 => if x.1 2 < 0 then (1 : ℝ) else 0)
        rw [hlt] at hf; rw [← hf]; congr 1; ext x
        have h2 : (sphereEquiv (flipCoord 2) x).1 2 = -x.1 2 := by
          simp [sphereEquiv, flipCoord, orthToLinIso, Matrix.mulVec, dotProduct, Fin.sum_univ_three]
        rw [h2]; simp
      have hsum : ∫ x : Sph2, ((if x.1 2 < 0 then (1 : ℝ) else 0) +
          (if x.1 2 = 0 then (1 : ℝ) else 0) + (if 0 < x.1 2 then (1 : ℝ) else 0)) ∂σSph2 = 1 := by
        have h1 : ∀ x : Sph2, (if x.1 2 < 0 then (1 : ℝ) else 0) +
            (if x.1 2 = 0 then (1 : ℝ) else 0) + (if 0 < x.1 2 then (1 : ℝ) else 0) = 1 := fun x => by
          rcases lt_trichotomy (x.1 2) 0 with h | h | h
          · simp [h, h.ne, not_lt_of_gt h]
          · simp [h]
          · simp [h, h.ne', not_lt_of_gt h]
        simp_rw [h1]; simp
      have hi1 := integrable_hemisphere_one
      have hi2 : Integrable (fun x : Sph2 => if x.1 2 = 0 then (1 : ℝ) else 0) σSph2 :=
        Integrable.of_bound
          (Measurable.ite (measurableSet_eq_fun (measurable_coord_Sph2 2) measurable_const)
            measurable_const measurable_const).aestronglyMeasurable
          1 (Filter.Eventually.of_forall fun x => by split_ifs <;> norm_num)
      have hi3 : Integrable (fun x : Sph2 => if 0 < x.1 2 then (1 : ℝ) else 0) σSph2 :=
        Integrable.of_bound
          (Measurable.ite (measurableSet_lt measurable_const (measurable_coord_Sph2 2))
            measurable_const measurable_const).aestronglyMeasurable
          1 (Filter.Eventually.of_forall fun x => by split_ifs <;> norm_num)
      have hi12 : Integrable (fun x : Sph2 =>
          (if x.1 2 < 0 then (1 : ℝ) else 0) + (if x.1 2 = 0 then (1 : ℝ) else 0)) σSph2 :=
        hi1.add hi2
      rw [integral_add hi12 hi3, integral_add hi1 hi2, hlt, hgt] at hsum
      linarith
    rw [integral_const_mul, heq_int, mul_zero] at hnorm_le
    exact norm_le_zero_iff.mp hnorm_le
  have hsplit : (fun x : Sph2 => cohMat (fun k => x.1 k) i j) =
      fun x => ((if x.1 2 < 0 then (1 : ℂ) else 0) * cohMat (fun k => x.1 k) i j +
        (if x.1 2 = 0 then (1 : ℂ) else 0) * cohMat (fun k => x.1 k) i j) +
        (if -x.1 2 < 0 then (1 : ℂ) else 0) * cohMat (fun k => x.1 k) i j := by
    ext x
    rcases lt_trichotomy (x.1 2) 0 with h | h | h
    · simp [h, h.ne, not_lt_of_gt (neg_pos.mpr h)]
    · simp [h]
    · have h1 : ¬ x.1 2 < 0 := not_lt_of_gt h
      have h2 : x.1 2 ≠ 0 := h.ne'
      have h3 : -x.1 2 < 0 := by linarith
      simp [h1, h2, h3]
  have hint12 : Integrable (fun x : Sph2 =>
      (if x.1 2 < 0 then (1 : ℂ) else 0) * cohMat (fun k => x.1 k) i j +
      (if x.1 2 = 0 then (1 : ℂ) else 0) * cohMat (fun k => x.1 k) i j) σSph2 :=
    hint_neg.add hint_eq
  rw [hsplit, integral_add hint12 hint_pos, integral_add hint_neg hint_eq, hneg, hzero, hpos]
  simp only [Svec, Matrix.sub_apply, Matrix.smul_apply, Matrix.add_apply, smul_eq_mul,
    Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val, Complex.ofReal_zero,
    Complex.ofReal_one, Complex.ofReal_neg, zero_mul, one_mul, neg_mul, add_zero, zero_add]
  ring

lemma measurable_spinVec_coord (k : Fin 3) :
    Measurable (fun τ : DensityOperator (Fin 4) => spinVec τ k) := by
  have hc : Continuous (fun τ : DensityOperator (Fin 4) => spinVec τ k) := by
    unfold spinVec
    refine Complex.continuous_re.comp ?_
    simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply]
    refine continuous_finsetSum _ fun i _ => continuous_finsetSum _ fun j _ => ?_
    exact (continuous_density_entry i j).mul continuous_const
  exact hc.measurable

/-- **Forward Theorem**: `ρ_state` admits a single LHS model for ALL qubit projective measurements. -/
theorem ρ_state_has_projective_LHS :
    HasLocalHiddenStateModel ρ_state.val { M | M.IsProjective } := by
  refine ⟨μLHS, inferInstance, fun M hM => ?_⟩
  rcases projective_fin2_classify M hM with ⟨a0, ha0, hother⟩ |
      ⟨a1, a2, hne, v, hv, ha1, ha2, hother⟩
  · -- Trivial PVM: one effect is `1`, all others are `0`
    let p : Fin M.outcomeCount → DensityOperator (Fin 4) → ℝ :=
      fun a _ => if a = a0 then 1 else 0
    refine ⟨p, fun a => measurable_const, fun a τ => by dsimp [p]; split_ifs <;> norm_num,
      fun τ => by simp [p], fun a i j => ?_⟩
    have hint : Integrable (fun τ : DensityOperator (Fin 4) => (p a τ : ℂ) * τ.val i j) μLHS := by
      refine Integrable.of_bound ?_ 2 (Filter.Eventually.of_forall fun τ => ?_)
      · exact ((Complex.continuous_ofReal.measurable.comp measurable_const).mul
          (continuous_density_entry i j).measurable).aestronglyMeasurable
      · have hb := densityOperator_entry_norm_le τ i j
        dsimp [p]; split_ifs <;> simp [hb]
    refine ⟨hint, ?_⟩
    by_cases ha : a = a0
    · subst ha
      have hmap' : ∫ τ, (p a τ : ℂ) * τ.val i j ∂μLHS =
          ∫ x : Sph2, cohMat (fun k => x.1 k) i j ∂σSph2 := by
        rw [μLHS, MeasureTheory.integral_map continuous_cohState.measurable.aemeasurable
          hint.aestronglyMeasurable]
        simp [p, cohState]
      rw [hmap', integral_σSph2_cohMat]
      have h11 : Matrix.kronecker (1 : Operator (Fin 2)) (1 : Operator (Fin 4)) = 1 := by
        ext ⟨r1, r2⟩ ⟨c1, c2⟩
        by_cases h1 : r1 = c1 <;> by_cases h2 : r2 = c2 <;>
          simp [Matrix.one_apply, Prod.ext_iff, h1, h2]
      simp only [assemblage, ρ_state, ha0, h11, one_mul, traceOutAlice_ρ_mat]
    · have hp0 : ∀ τ, (p a τ : ℂ) * τ.val i j = 0 := fun τ => by simp [p, ha]
      simp_rw [hp0, integral_zero]
      simp [assemblage, hother a ha, traceOutAlice]
  · -- Binary rank-1 PVM: `{Pvec v, Pvec (-v)}` plus zero effects
    let ind : DensityOperator (Fin 4) → ℝ :=
      fun τ => if dot3 v (spinVec τ) < 0 then 1 else 0
    have hind_meas : Measurable ind := by
      have hdot : Measurable (fun τ : DensityOperator (Fin 4) => dot3 v (spinVec τ)) := by
        unfold dot3
        exact ((measurable_const.mul (measurable_spinVec_coord 0)).add
          (measurable_const.mul (measurable_spinVec_coord 1))).add
          (measurable_const.mul (measurable_spinVec_coord 2))
      exact Measurable.ite (measurableSet_lt hdot measurable_const) measurable_const measurable_const
    let p : Fin M.outcomeCount → DensityOperator (Fin 4) → ℝ :=
      fun a τ => if a = a1 then ind τ else if a = a2 then 1 - ind τ else 0
    refine ⟨p, ?_, ?_, ?_, ?_⟩
    · intro a; dsimp only [p]
      split_ifs
      · exact hind_meas
      · exact measurable_const.sub hind_meas
      · exact measurable_const
    · intro a τ; dsimp only [p, ind]
      split_ifs <;> norm_num
    · intro τ
      have hsub : ∑ a : Fin M.outcomeCount, p a τ =
          ∑ a ∈ ({a1, a2} : Finset (Fin M.outcomeCount)), p a τ := by
        symm
        apply Finset.sum_subset (Finset.subset_univ _)
        intro b _ hb
        simp only [Finset.mem_insert, Finset.mem_singleton, not_or] at hb
        simp [p, hb.1, hb.2]
      rw [hsub, Finset.sum_pair hne]
      simp [p, hne.symm]
    · intro a i j
      have hp_meas : Measurable (p a) := by
        dsimp only [p]; split_ifs
        · exact hind_meas
        · exact measurable_const.sub hind_meas
        · exact measurable_const
      have hp_le : ∀ τ, ‖(p a τ : ℂ)‖ ≤ 1 := fun τ => by
        rw [Complex.norm_real, Real.norm_eq_abs]
        dsimp only [p, ind]; split_ifs <;> norm_num
      have hentry_meas : Measurable (fun τ : DensityOperator (Fin 4) => τ.val i j) :=
        (continuous_density_entry i j).measurable
      have hint : Integrable (fun τ : DensityOperator (Fin 4) => (p a τ : ℂ) * τ.val i j) μLHS := by
        refine Integrable.of_bound
          ((Complex.continuous_ofReal.measurable.comp hp_meas).mul hentry_meas).aestronglyMeasurable
          2 (Filter.Eventually.of_forall fun τ => ?_)
        rw [norm_mul]
        have h1 := hp_le τ
        have h2 := densityOperator_entry_norm_le τ i j
        nlinarith [norm_nonneg (p a τ : ℂ), norm_nonneg (τ.val i j)]
      refine ⟨hint, ?_⟩
      by_cases h1 : a = a1
      · subst h1
        rw [μLHS, MeasureTheory.integral_map continuous_cohState.measurable.aemeasurable
          hint.aestronglyMeasurable]
        have hrew : (fun x : Sph2 => (p a (cohState x) : ℂ) * (cohState x).val i j) =
            fun x : Sph2 => (if dot3 v (fun k => x.1 k) < 0 then (1 : ℂ) else 0) *
              cohMat (fun k => x.1 k) i j := by
          ext x
          have hsp := spinVec_cohState x
          simp only [p, ind, ↓reduceIte, hsp]
          show ((if dot3 v (fun k => x.1 k) < 0 then (1 : ℝ) else 0 : ℝ) : ℂ) *
            cohMat (fun k => x.1 k) i j = _
          split_ifs <;> simp
        rw [hrew, integral_σSph2_hemisphere_cohMat_dir hv i j]
        simp only [assemblage, ρ_state, ha1, assemblage_Pvec]
      · by_cases h2 : a = a2
        · subst h2
          rw [μLHS, MeasureTheory.integral_map continuous_cohState.measurable.aemeasurable
            hint.aestronglyMeasurable]
          have hrew : (fun x : Sph2 => (p a (cohState x) : ℂ) * (cohState x).val i j) =
              fun x : Sph2 => cohMat (fun k => x.1 k) i j -
                (if dot3 v (fun k => x.1 k) < 0 then (1 : ℂ) else 0) *
                  cohMat (fun k => x.1 k) i j := by
            ext x
            have hsp := spinVec_cohState x
            simp only [p, ind, hne.symm, ↓reduceIte, hsp]
            change ((1 - if dot3 v (fun k => x.1 k) < 0 then (1 : ℝ) else 0 : ℝ) : ℂ) *
              cohMat (fun k => x.1 k) i j = _
            split_ifs <;> simp
          have hcoh_int : Integrable (fun x : Sph2 => cohMat (fun k => x.1 k) i j) σSph2 :=
            Integrable.of_bound
              ((continuous_density_entry i j).comp continuous_cohState).aestronglyMeasurable
              2 (Filter.Eventually.of_forall fun x => densityOperator_entry_norm_le (cohState x) i j)
          rw [hrew, integral_sub hcoh_int (integrable_hemisphere_cohMat_entry v i j),
            integral_σSph2_cohMat, integral_σSph2_hemisphere_cohMat_dir hv i j]
          simp only [assemblage, ρ_state, ha2, assemblage_Pvec]
          have hSv_neg : Svec (-v) = -Svec v := by
            ext r c; simp [Svec]; ring
          rw [hSv_neg]
          simp only [Matrix.sub_apply, Matrix.smul_apply, Matrix.neg_apply, smul_eq_mul]
          ring
        · have hp0 : ∀ τ, (p a τ : ℂ) * τ.val i j = 0 := fun τ => by simp [p, h1, h2]
          simp_rw [hp0, integral_zero]
          simp [assemblage, hother a h1 h2, traceOutAlice]

end ForwardLHS

/-! ### Section 4: Haar Measure on `SO(3)` and `SO(3) ↔ Sph2` Integral Identity -/

section SO3Haar

instance : IsTopologicalGroup SO3 where
  continuous_mul := by
    refine Continuous.subtype_mk ?_ _
    exact ((continuous_subtype_val : Continuous (fun R : SO3 => R.1)).comp continuous_fst).mul
      ((continuous_subtype_val : Continuous (fun R : SO3 => R.1)).comp continuous_snd)
  continuous_inv := by
    refine Continuous.subtype_mk ?_ _
    change Continuous (fun R : SO3 => R.1ᵀ)
    refine continuous_pi fun i => continuous_pi fun j => ?_
    exact (continuous_apply i).comp ((continuous_apply j).comp
      (continuous_subtype_val : Continuous (fun R : SO3 => R.1)))

instance : CompactSpace SO3 := by
  rw [← isCompact_univ_iff]
  have hclosed : IsClosed (SO3 : Set (Matrix (Fin 3) (Fin 3) ℝ)) := by
    have hset : (SO3 : Set (Matrix (Fin 3) (Fin 3) ℝ)) =
        {R | Rᵀ * R = 1} ∩ {R | R.det = 1} := by
      ext R
      simp [SO3, SetLike.mem_coe, Matrix.mem_specialOrthogonalGroup_iff,
        Matrix.mem_orthogonalGroup_iff']
    rw [hset]
    refine IsClosed.inter ?_ ?_
    · refine isClosed_eq ?_ continuous_const
      have htr : Continuous (fun R : Matrix (Fin 3) (Fin 3) ℝ => Rᵀ) :=
        continuous_pi fun i => continuous_pi fun j => (continuous_apply i).comp (continuous_apply j)
      exact htr.mul continuous_id
    · exact isClosed_eq (continuous_id.matrix_det) continuous_const
  have hbox : IsCompact (Set.univ.pi fun _ : Fin 3 => Set.univ.pi fun _ : Fin 3 =>
      Set.Icc (-1 : ℝ) 1) :=
    isCompact_univ_pi fun _ => isCompact_univ_pi fun _ => isCompact_Icc
  have hsub : (SO3 : Set (Matrix (Fin 3) (Fin 3) ℝ)) ⊆
      Set.univ.pi fun _ : Fin 3 => Set.univ.pi fun _ : Fin 3 => Set.Icc (-1 : ℝ) 1 := by
    intro R hR i _ j _
    have horth := orth_transpose_mul_self hR.1
    have hjj := congrFun (congrFun horth j) j
    simp only [Matrix.mul_apply, Matrix.transpose_apply, Matrix.one_apply_eq,
      Fin.sum_univ_three] at hjj
    have hsq : R i j * R i j ≤ 1 := by
      rcases Fin3_cases i with rfl | rfl | rfl <;>
        nlinarith [mul_self_nonneg (R 0 j), mul_self_nonneg (R 1 j), mul_self_nonneg (R 2 j)]
    exact ⟨by nlinarith [sq_nonneg (R i j + 1)], by nlinarith [sq_nonneg (R i j - 1)]⟩
  have hcomp : IsCompact (SO3 : Set (Matrix (Fin 3) (Fin 3) ℝ)) :=
    hbox.of_isClosed_subset hclosed hsub
  exact isCompact_iff_isCompact_univ.mp hcomp

/-- Normalized Haar probability measure on `SO(3)`. -/
def μSO3 : Measure SO3 :=
  Measure.haarMeasure (⊤ : TopologicalSpace.PositiveCompacts SO3)

instance : IsProbabilityMeasure μSO3 where
  measure_univ := by
    change Measure.haarMeasure (⊤ : TopologicalSpace.PositiveCompacts SO3)
      ((⊤ : TopologicalSpace.PositiveCompacts SO3) : Set SO3) = 1
    exact Measure.haarMeasure_self

instance : Measure.IsMulLeftInvariant μSO3 :=
  Measure.isMulLeftInvariant_haarMeasure _

/-- Right action of `R ∈ SO(3)` on `Sph2` via `Rᵀ`. -/
def actT (R : SO3) (x : Sph2) : Sph2 :=
  sphereEquiv (orthToLinIso R.1ᵀ (by
    rw [Matrix.mem_orthogonalGroup_iff, Matrix.transpose_transpose]
    exact orth_transpose_mul_self R.2.1)) x

lemma actT_mul (Q R : SO3) (x : Sph2) : actT (Q * R) x = actT R (actT Q x) := by
  ext i
  change ((Q.1 * R.1)ᵀ *ᵥ x.1.ofLp) i = (R.1ᵀ *ᵥ (Q.1ᵀ *ᵥ x.1.ofLp)) i
  rw [Matrix.transpose_mul, Matrix.mulVec_mulVec]

lemma continuous_actT : Continuous (fun p : SO3 × Sph2 => actT p.1 p.2) := by
  refine Continuous.subtype_mk ?_ _
  have h : Continuous (fun p : SO3 × Sph2 => p.1.1ᵀ *ᵥ p.2.1.ofLp) := by
    refine continuous_pi fun i => ?_
    simp only [Matrix.mulVec, dotProduct, Matrix.transpose_apply]
    refine continuous_finsetSum _ fun j _ => ?_
    have h1 : Continuous (fun p : SO3 × Sph2 => p.1.1 j i) :=
      (continuous_apply i).comp ((continuous_apply j).comp
        ((continuous_subtype_val : Continuous (fun R : SO3 => R.1)).comp continuous_fst))
    have h2 : Continuous (fun p : SO3 × Sph2 => p.2.1 j) :=
      (EuclideanSpace.proj j).continuous.comp
        ((continuous_subtype_val : Continuous (fun x : Sph2 => x.1)).comp continuous_snd)
    exact h1.mul h2
  exact (PiLp.continuous_toLp 2 (fun _ : Fin 3 => ℝ)).comp h

/-- For every continuous `h : Sph2 → ℝ` and every `n : Sph2`,
averaging `h (Rᵀ n)` over Haar measure on `SO(3)` equals `∫ x, h x ∂σSph2`. -/
lemma integral_SO3_actT_eq_σSph2 (h : Sph2 → ℝ) (hc : Continuous h) (n : Sph2) :
    ∫ R : SO3, h (actT R n) ∂μSO3 = ∫ x : Sph2, h x ∂σSph2 := by
  -- Step 1: Independent of `n` by transitivity + left-invariance of `μSO3`
  have hindep : ∀ x : Sph2, ∫ R : SO3, h (actT R x) ∂μSO3 = ∫ R : SO3, h (actT R n) ∂μSO3 := by
    intro x
    obtain ⟨Q1, hQ1⟩ := exists_SO3_mulVec_e2 n
    obtain ⟨Q2, hQ2⟩ := exists_SO3_mulVec_e2 x
    let Q : SO3 := Q1 * Q2⁻¹
    have hQn : actT Q n = x := by
      ext i
      change ((Q1.1 * Q2.1ᵀ)ᵀ *ᵥ n.1.ofLp) i = x.1 i
      have h1 : n.1.ofLp = Q1.1 *ᵥ ![0, 0, 1] := hQ1.symm
      rw [Matrix.transpose_mul, Matrix.transpose_transpose, h1, Matrix.mulVec_mulVec,
        Matrix.mul_assoc, orth_transpose_mul_self Q1.2.1, mul_one]
      exact congrFun hQ2 i
    calc ∫ R : SO3, h (actT R x) ∂μSO3
        = ∫ R : SO3, h (actT R (actT Q n)) ∂μSO3 := by rw [hQn]
      _ = ∫ R : SO3, h (actT (Q * R) n) ∂μSO3 := by simp_rw [← actT_mul]
      _ = ∫ R : SO3, h (actT R n) ∂μSO3 :=
            MeasureTheory.integral_mul_left_eq_self (fun R : SO3 => h (actT R n)) Q
  -- Step 2: Integrate over `x` w.r.t. `σSph2`, swap integrals, and use `SO(3)`-invariance of `σSph2`
  have hcont_prod : Continuous (fun p : SO3 × Sph2 => h (actT p.1 p.2)) := hc.comp continuous_actT
  have hint_prod : Integrable (Function.uncurry fun R x => h (actT R x)) (μSO3.prod σSph2) :=
    hcont_prod.integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
  calc ∫ R : SO3, h (actT R n) ∂μSO3
      = ∫ x : Sph2, (∫ R : SO3, h (actT R n) ∂μSO3) ∂σSph2 := by simp
    _ = ∫ x : Sph2, (∫ R : SO3, h (actT R x) ∂μSO3) ∂σSph2 := by simp_rw [hindep]
    _ = ∫ R : SO3, (∫ x : Sph2, h (actT R x) ∂σSph2) ∂μSO3 :=
          (MeasureTheory.integral_integral_swap hint_prod).symm
    _ = ∫ R : SO3, (∫ x : Sph2, h x ∂σSph2) ∂μSO3 := by
          congr 1; ext R
          exact integral_sphereEquiv _ h
    _ = ∫ x : Sph2, h x ∂σSph2 := by simp

end SO3Haar

/-! ### Section 5: Exact 6-Sector + Single-Tangent Trine Integral Bound (`< 1/12`) -/

section TrineIntegralBound

/-- The three coplanar trine unit vectors in the `xy`-plane at `120°`. -/
def uTrine : Fin 3 → (Fin 3 → ℝ)
  | 0 => ![1, 0, 0]
  | 1 => ![-(2⁻¹ : ℝ), Real.sqrt 3 / 2, 0]
  | 2 => ![-(2⁻¹ : ℝ), -(Real.sqrt 3 / 2), 0]

lemma uTrine_normSq3 (k : Fin 3) : normSq3 (uTrine k) = 1 := by
  have hs3 : Real.sqrt 3 * Real.sqrt 3 = 3 := Real.mul_self_sqrt (by norm_num)
  fin_cases k <;> simp [uTrine, normSq3, dot3] <;> nlinarith [hs3]

lemma uTrine_sum_zero (i : Fin 3) : uTrine 0 i + uTrine 1 i + uTrine 2 i = 0 := by
  fin_cases i <;> simp [uTrine] <;> ring

/-- Quadratic trine scoring function `g(t) = -t - (5/4) t²`. -/
def gTrine (t : ℝ) : ℝ := -t - (5 / 4 : ℝ) * t ^ 2

/-- Pointwise maximum over the three trine outcomes on `Sph2`. -/
def trineMax (x : Sph2) : ℝ :=
  max (gTrine (dot3 (uTrine 0) (fun i => x.1 i)))
    (max (gTrine (dot3 (uTrine 1) (fun i => x.1 i)))
         (gTrine (dot3 (uTrine 2) (fun i => x.1 i))))

lemma continuous_trineMax : Continuous trineMax := by
  have hdot : ∀ k : Fin 3, Continuous (fun x : Sph2 => dot3 (uTrine k) (fun i => x.1 i)) := fun k => by
    unfold dot3
    have hc : ∀ i : Fin 3, Continuous (fun x : Sph2 => x.1 i) := fun i =>
      (EuclideanSpace.proj i).continuous.comp continuous_subtype_val
    exact ((continuous_const.mul (hc 0)).add (continuous_const.mul (hc 1))).add
      (continuous_const.mul (hc 2))
  have hg : ∀ k : Fin 3, Continuous (fun x : Sph2 => gTrine (dot3 (uTrine k) (fun i => x.1 i))) :=
    fun k => by unfold gTrine; exact (hdot k).neg.sub (continuous_const.mul ((hdot k).pow 2))
  unfold trineMax
  exact (hg 0).max ((hg 1).max (hg 2))

/-- Cap correction function on `Sph2`. -/
def capFn (x : Sph2) : ℝ :=
  if 0 ≤ x.1 1 then Real.sqrt 3 * x.1 1 * max 0 ((5 / 4 : ℝ) * x.1 0 - 1) else 0

lemma capFn_nonneg (x : Sph2) : 0 ≤ capFn x := by
  unfold capFn
  split_ifs with h
  · exact mul_nonneg (mul_nonneg (Real.sqrt_nonneg _) h) (le_max_left _ _)
  · exact le_rfl

lemma measurable_capFn : Measurable capFn := by
  unfold capFn
  refine Measurable.ite (measurableSet_le measurable_const (measurable_coord_Sph2 1)) ?_ measurable_const
  exact (measurable_const.mul (measurable_coord_Sph2 1)).mul
    (measurable_const.max ((measurable_const.mul (measurable_coord_Sph2 0)).sub measurable_const))

lemma capFn_le_bound (x : Sph2) : capFn x ≤ Real.sqrt 3 * 3 := by
  unfold capFn
  split_ifs with h
  · have h0 := (abs_le.mp (Sph2_coord_abs_le_one x 0)).2
    have h1 := (abs_le.mp (Sph2_coord_abs_le_one x 1)).2
    have hm : max (0 : ℝ) ((5 / 4 : ℝ) * x.1 0 - 1) ≤ 3 := max_le (by norm_num) (by linarith)
    have h1' : Real.sqrt 3 * x.1 1 ≤ Real.sqrt 3 * 1 :=
      mul_le_mul_of_nonneg_left h1 (Real.sqrt_nonneg _)
    have h2' := mul_le_mul h1' hm (le_max_left _ _) (mul_nonneg (Real.sqrt_nonneg _) zero_le_one)
    linarith
  · positivity

/-- Key elementary 1D integrals via explicit antiderivatives. -/
lemma int_sin_sq_zero_pi : ∫ φ in (0 : ℝ)..Real.pi, Real.sin φ ^ 2 = Real.pi / 2 := by
  have hd : ∀ t ∈ Set.uIcc (0 : ℝ) Real.pi,
      HasDerivAt (fun x => x / 2 - Real.sin x * Real.cos x / 2) (Real.sin t ^ 2) t := fun t _ => by
    have h1 := (hasDerivAt_id' t).div_const 2
    have h2 := ((Real.hasDerivAt_sin t).mul (Real.hasDerivAt_cos t)).div_const 2
    convert h1.sub h2 using 1
    have hsc := Real.sin_sq_add_cos_sq t
    linear_combination (1 / 2 : ℝ) * hsc
  rw [intervalIntegral.integral_eq_sub_of_hasDerivAt hd
    (Continuous.intervalIntegrable (by fun_prop) _ _)]
  simp

lemma int_sin_cube_zero_pi : ∫ φ in (0 : ℝ)..Real.pi, Real.sin φ ^ 3 = 4 / 3 := by
  have hd : ∀ t ∈ Set.uIcc (0 : ℝ) Real.pi,
      HasDerivAt (fun x => -Real.cos x + Real.cos x ^ 3 / 3) (Real.sin t ^ 3) t := fun t _ => by
    have h1 := (Real.hasDerivAt_cos t).neg
    have h2 := ((Real.hasDerivAt_cos t).pow 3).div_const 3
    convert h1.add h2 using 1
    have hsc := Real.sin_sq_add_cos_sq t
    simp only [Nat.cast_ofNat]
    norm_num
    linear_combination Real.sin t * hsc
  rw [intervalIntegral.integral_eq_sub_of_hasDerivAt hd
    (Continuous.intervalIntegrable (by fun_prop) _ _)]
  simp; norm_num

lemma int_cos_sub_zero_pi_div_three :
    ∫ θ in (0 : ℝ)..(Real.pi / 3), Real.cos (Real.pi / 3 - θ) = Real.sqrt 3 / 2 := by
  have hd : ∀ t ∈ Set.uIcc (0 : ℝ) (Real.pi / 3),
      HasDerivAt (fun x => -Real.sin (Real.pi / 3 - x)) (Real.cos (Real.pi / 3 - t)) t := fun t _ => by
    have h1 : HasDerivAt (fun x : ℝ => Real.pi / 3 - x) (-1) t :=
      (hasDerivAt_id' t).const_sub (Real.pi / 3)
    have h2 := ((Real.hasDerivAt_sin (Real.pi / 3 - t)).comp t h1).neg
    have h3 : HasDerivAt (fun x => -Real.sin (Real.pi / 3 - x)) (-(Real.cos (Real.pi / 3 - t) * -1)) t :=
      h2.congr_of_eventuallyEq (Filter.Eventually.of_forall fun _ => rfl)
    convert h3 using 1; ring
  rw [intervalIntegral.integral_eq_sub_of_hasDerivAt hd
    (Continuous.intervalIntegrable (by fun_prop) _ _)]
  simp [Real.sin_pi_div_three]

lemma int_cos_sq_sub_zero_pi_div_three :
    ∫ θ in (0 : ℝ)..(Real.pi / 3), Real.cos (Real.pi / 3 - θ) ^ 2 =
      Real.pi / 6 + Real.sqrt 3 / 8 := by
  have hd : ∀ t ∈ Set.uIcc (0 : ℝ) (Real.pi / 3),
      HasDerivAt (fun x => x / 2 - Real.sin (Real.pi / 3 - x) * Real.cos (Real.pi / 3 - x) / 2)
        (Real.cos (Real.pi / 3 - t) ^ 2) t := fun t _ => by
    have hlin : HasDerivAt (fun x : ℝ => Real.pi / 3 - x) (-1) t :=
      (hasDerivAt_id' t).const_sub (Real.pi / 3)
    have hs : HasDerivAt (fun x => Real.sin (Real.pi / 3 - x)) (Real.cos (Real.pi / 3 - t) * -1) t :=
      ((Real.hasDerivAt_sin (Real.pi / 3 - t)).comp t hlin).congr_of_eventuallyEq
        (Filter.Eventually.of_forall fun _ => rfl)
    have hc : HasDerivAt (fun x => Real.cos (Real.pi / 3 - x)) (-Real.sin (Real.pi / 3 - t) * -1) t :=
      ((Real.hasDerivAt_cos (Real.pi / 3 - t)).comp t hlin).congr_of_eventuallyEq
        (Filter.Eventually.of_forall fun _ => rfl)
    have h1 := (hasDerivAt_id' t).div_const 2
    have h2 := (hs.mul hc).div_const 2
    convert h1.sub h2 using 1
    have hsc := Real.sin_sq_add_cos_sq (Real.pi / 3 - t)
    linear_combination (1 / 2 : ℝ) * hsc
  rw [intervalIntegral.integral_eq_sub_of_hasDerivAt hd
    (Continuous.intervalIntegrable (by fun_prop) _ _)]
  simp [Real.sin_pi_div_three, Real.cos_pi_div_three]
  ring

lemma int_cap_tangent_bound :
    ∫ φ in (0 : ℝ)..(Real.arccos (4 / 5 : ℝ)),
      ((17 / 8 : ℝ) - (15 / 8 : ℝ) * Real.cos φ) * ((5 / 4 : ℝ) * Real.cos φ - 1) * Real.sin φ =
      3 / 320 := by
  have hd : ∀ t ∈ Set.uIcc (0 : ℝ) (Real.arccos (4 / 5 : ℝ)),
      HasDerivAt (fun x => (25 * Real.cos x ^ 3 - (145 / 2 : ℝ) * Real.cos x ^ 2 +
        68 * Real.cos x) / 32)
        (((17 / 8 : ℝ) - (15 / 8 : ℝ) * Real.cos t) * ((5 / 4 : ℝ) * Real.cos t - 1) * Real.sin t)
        t := fun t _ => by
    have hc := Real.hasDerivAt_cos t
    have h3 := (hc.pow 3).const_mul 25
    have h2 := (hc.pow 2).const_mul (145 / 2 : ℝ)
    have h1 := hc.const_mul (68 : ℝ)
    convert ((h3.sub h2).add h1).div_const 32 using 1
    ring
  rw [intervalIntegral.integral_eq_sub_of_hasDerivAt hd
    (Continuous.intervalIntegrable (by fun_prop) _ _)]
  rw [Real.cos_arccos (by norm_num) (by norm_num), Real.cos_zero]
  norm_num

/-- Bound on `∫ x, capFn x ∂σSph2` via `cyclicPerm` and the `(8, 15, 17)` tangent line. -/
lemma integral_σSph2_capFn_le :
    6 * ∫ x : Sph2, capFn x ∂σSph2 ≤ 9 * Real.sqrt 3 / (320 * Real.pi) := by
  rw [← integral_sphereEquiv cyclicPerm capFn]
  have hcomp_meas : Measurable (fun x : Sph2 => capFn (sphereEquiv cyclicPerm x)) :=
    measurable_capFn.comp (sphereEquiv cyclicPerm).continuous.measurable
  have hcomp_bd : ∃ C, ∀ x : Sph2, |capFn (sphereEquiv cyclicPerm x)| ≤ C := by
    refine ⟨Real.sqrt 3 * 1 * (5 / 4 + 1), fun x => ?_⟩
    rw [abs_of_nonneg (capFn_nonneg _)]
    unfold capFn
    split_ifs with h
    · have h0 := Sph2_coord_abs_le_one (sphereEquiv cyclicPerm x) 0
      have h1 := Sph2_coord_abs_le_one (sphereEquiv cyclicPerm x) 1
      have h0' := (abs_le.mp h0).2
      have h1' := (abs_le.mp h1).2
      have hm : max 0 ((5 / 4 : ℝ) * (sphereEquiv cyclicPerm x).1 0 - 1) ≤ 5 / 4 + 1 :=
        max_le (by norm_num) (by linarith)
      have hs : 0 ≤ Real.sqrt 3 := Real.sqrt_nonneg _
      nlinarith [mul_nonneg hs h, le_max_left (0 : ℝ) ((5 / 4 : ℝ) * (sphereEquiv cyclicPerm x).1 0 - 1)]
    · positivity
  rw [integral_σSph2_eq_spherical _ hcomp_meas hcomp_bd]
  -- Evaluate `capFn (cyclicPerm (sphSph2 φ θ))` explicitly!
  -- `cyclicPerm ![a, b, c] = ![c, a, b]`, so `x 0 = cos φ`, `x 1 = sin φ cos θ`
  have hval : ∀ θ φ : ℝ, φ ∈ Set.Ioo 0 Real.pi →
      Real.sin φ * capFn (sphereEquiv cyclicPerm (sphSph2 φ θ)) =
      (if 0 ≤ Real.cos θ then Real.cos θ else 0) *
      (Real.sqrt 3 * Real.sin φ ^ 2 * max 0 ((5 / 4 : ℝ) * Real.cos φ - 1)) := by
    intro θ φ hφ
    have hsin : 0 < Real.sin φ := Real.sin_pos_of_pos_of_lt_pi hφ.1 hφ.2
    have hc0 : (sphereEquiv cyclicPerm (sphSph2 φ θ)).1 0 = Real.cos φ := by
      simp [sphereEquiv, cyclicPerm, orthToLinIso, sphSph2, sphE3, Matrix.mulVec, dotProduct,
        Fin.sum_univ_three]
    have hc1 : (sphereEquiv cyclicPerm (sphSph2 φ θ)).1 1 = Real.sin φ * Real.cos θ := by
      simp [sphereEquiv, cyclicPerm, orthToLinIso, sphSph2, sphE3, Matrix.mulVec, dotProduct,
        Fin.sum_univ_three]
    have hsign : 0 ≤ Real.sin φ * Real.cos θ ↔ 0 ≤ Real.cos θ :=
      mul_nonneg_iff_of_pos_left hsin
    simp only [capFn, hc0, hc1, hsign]
    split_ifs <;> ring
  have hinner : ∀ θ : ℝ,
      ∫ φ in Set.Ioo 0 Real.pi, Real.sin φ * capFn (sphereEquiv cyclicPerm (sphSph2 φ θ)) =
      (if 0 ≤ Real.cos θ then Real.cos θ else 0) *
      ∫ φ in Set.Ioo 0 Real.pi,
        Real.sqrt 3 * Real.sin φ ^ 2 * max 0 ((5 / 4 : ℝ) * Real.cos φ - 1) := fun θ => by
    rw [MeasureTheory.setIntegral_congr_fun measurableSet_Ioo (fun φ hφ => hval θ φ hφ),
      MeasureTheory.integral_const_mul]
  simp_rw [hinner]
  rw [MeasureTheory.integral_mul_const]
  -- Evaluate `∫ θ in Ioo (-π) π, if 0 ≤ cos θ then cos θ else 0 = 2`
  have hθ_int : ∫ θ in Set.Ioo (-Real.pi) Real.pi, (if 0 ≤ Real.cos θ then Real.cos θ else 0) = 2 := by
    have hfun : ∀ θ ∈ Set.Ioo (-Real.pi) Real.pi,
        (if 0 ≤ Real.cos θ then Real.cos θ else 0) =
        (Set.Ioo (-(Real.pi / 2)) (Real.pi / 2)).indicator Real.cos θ := by
      intro θ hθ
      have hpos : 0 ≤ Real.cos θ ↔ θ ∈ Set.Icc (-(Real.pi / 2)) (Real.pi / 2) := by
        constructor
        · intro hc
          constructor
          · by_contra hlt; push Not at hlt
            have hneg : Real.cos (-θ) < 0 :=
              Real.cos_neg_of_pi_div_two_lt_of_lt (by linarith) (by linarith [hθ.1, Real.pi_pos])
            rw [Real.cos_neg] at hneg; linarith
          · by_contra hgt; push Not at hgt
            have hneg := Real.cos_neg_of_pi_div_two_lt_of_lt hgt (by linarith [hθ.2, Real.pi_pos])
            linarith
        · intro hmem; exact Real.cos_nonneg_of_mem_Icc hmem
      by_cases hmem : θ ∈ Set.Ioo (-(Real.pi / 2)) (Real.pi / 2)
      · rw [Set.indicator_of_mem hmem, if_pos (hpos.mpr ⟨hmem.1.le, hmem.2.le⟩)]
      · rw [Set.indicator_of_notMem hmem]
        by_cases heq : θ = -(Real.pi / 2) ∨ θ = Real.pi / 2
        · rcases heq with rfl | rfl <;> simp
        · push Not at heq
          have hnot : θ ∉ Set.Icc (-(Real.pi / 2)) (Real.pi / 2) := by
            intro h; exact hmem ⟨lt_of_le_of_ne h.1 (Ne.symm heq.1), lt_of_le_of_ne h.2 heq.2⟩
          rw [if_neg (fun hc => hnot (hpos.mp hc))]
    rw [MeasureTheory.setIntegral_congr_fun measurableSet_Ioo hfun,
      MeasureTheory.setIntegral_indicator measurableSet_Ioo,
      Set.inter_eq_right.mpr (Set.Ioo_subset_Ioo (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos])),
      MeasureTheory.setIntegral_congr_set MeasureTheory.Ioo_ae_eq_Ioc,
      ← intervalIntegral.integral_of_le (by linarith [Real.pi_pos]), integral_cos]
    simp; norm_num
  rw [hθ_int]
  -- Bound the φ-integral by `Real.sqrt 3 * (3 / 320)`
  have hφ_le : ∫ φ in Set.Ioo 0 Real.pi,
      Real.sqrt 3 * Real.sin φ ^ 2 * max 0 ((5 / 4 : ℝ) * Real.cos φ - 1) ≤
      Real.sqrt 3 * (3 / 320 : ℝ) := by
    have hsplit_eq : ∫ φ in Set.Ioo 0 Real.pi,
        Real.sqrt 3 * Real.sin φ ^ 2 * max 0 ((5 / 4 : ℝ) * Real.cos φ - 1) =
        Real.sqrt 3 * ∫ φ in (0 : ℝ)..Real.pi,
          Real.sin φ ^ 2 * max 0 ((5 / 4 : ℝ) * Real.cos φ - 1) := by
      rw [MeasureTheory.setIntegral_congr_set MeasureTheory.Ioo_ae_eq_Ioc,
        ← intervalIntegral.integral_of_le Real.pi_pos.le]
      simp_rw [mul_assoc]
      rw [intervalIntegral.integral_const_mul]
    rw [hsplit_eq]
    refine mul_le_mul_of_nonneg_left ?_ (Real.sqrt_nonneg _)
    set α0 := Real.arccos (4 / 5 : ℝ)
    have hα0_nn : 0 ≤ α0 := Real.arccos_nonneg _
    have hα0_le : α0 ≤ Real.pi := Real.arccos_le_pi _
    have hint1 : IntervalIntegrable (fun φ => Real.sin φ ^ 2 * max 0 ((5 / 4 : ℝ) * Real.cos φ - 1))
        volume 0 α0 := Continuous.intervalIntegrable (by fun_prop) _ _
    have hint2 : IntervalIntegrable (fun φ => Real.sin φ ^ 2 * max 0 ((5 / 4 : ℝ) * Real.cos φ - 1))
        volume α0 Real.pi := Continuous.intervalIntegrable (by fun_prop) _ _
    rw [← intervalIntegral.integral_add_adjacent_intervals hint1 hint2]
    have htail : ∫ φ in α0..Real.pi,
        Real.sin φ ^ 2 * max 0 ((5 / 4 : ℝ) * Real.cos φ - 1) = 0 := by
      have hzero : ∀ φ ∈ Set.Icc α0 Real.pi,
          Real.sin φ ^ 2 * max 0 ((5 / 4 : ℝ) * Real.cos φ - 1) = 0 := by
        intro φ hφ
        have hcos : Real.cos φ ≤ 4 / 5 := by
          have := Real.strictAntiOn_cos.antitoneOn ⟨hα0_nn, hα0_le⟩ ⟨hα0_nn.trans hφ.1, hφ.2⟩ hφ.1
          rwa [Real.cos_arccos (by norm_num) (by norm_num)] at this
        have : max (0 : ℝ) ((5 / 4 : ℝ) * Real.cos φ - 1) = 0 := max_eq_left (by linarith)
        rw [this, mul_zero]
      rw [intervalIntegral.integral_of_le hα0_le]
      refine MeasureTheory.setIntegral_eq_zero_of_forall_eq_zero fun φ hφ => hzero φ ⟨hφ.1.le, hφ.2⟩
    rw [htail, add_zero, ← int_cap_tangent_bound]
    refine intervalIntegral.integral_mono_on hα0_nn hint1
      (Continuous.intervalIntegrable (by fun_prop) _ _) fun φ hφ => ?_
    have hcos_ge : 4 / 5 ≤ Real.cos φ := by
      have := Real.strictAntiOn_cos.antitoneOn ⟨hφ.1, hφ.2.trans hα0_le⟩ ⟨hα0_nn, hα0_le⟩ hφ.2
      rwa [Real.cos_arccos (by norm_num) (by norm_num)] at this
    have hmax : max (0 : ℝ) ((5 / 4 : ℝ) * Real.cos φ - 1) = (5 / 4 : ℝ) * Real.cos φ - 1 :=
      max_eq_right (by linarith)
    have hsin_nn : 0 ≤ Real.sin φ := Real.sin_nonneg_of_nonneg_of_le_pi hφ.1 (hφ.2.trans hα0_le)
    have htan : Real.sin φ ≤ (17 / 8 : ℝ) - (15 / 8 : ℝ) * Real.cos φ := by
      have hc1 : Real.cos φ ≤ 1 := Real.cos_le_one φ
      have hrhs_nn : 0 ≤ (17 / 8 : ℝ) - (15 / 8 : ℝ) * Real.cos φ := by linarith
      have hsq : Real.sin φ ^ 2 ≤ ((17 / 8 : ℝ) - (15 / 8 : ℝ) * Real.cos φ) ^ 2 := by
        have hsc := Real.sin_sq_add_cos_sq φ
        nlinarith [sq_nonneg (17 * Real.cos φ - 15)]
      nlinarith
    rw [hmax]
    have h1 : Real.sin φ ^ 2 ≤ ((17 / 8 : ℝ) - (15 / 8 : ℝ) * Real.cos φ) * Real.sin φ := by
      rw [sq]; exact mul_le_mul_of_nonneg_right htan hsin_nn
    have h2 := mul_le_mul_of_nonneg_right h1 (by linarith : 0 ≤ (5 / 4 : ℝ) * Real.cos φ - 1)
    refine h2.trans_eq ?_; ring
  have hpi : 0 < Real.pi := Real.pi_pos
  have hmul : 6 * ((4 * Real.pi)⁻¹ * (2 * ∫ φ in Set.Ioo 0 Real.pi,
      Real.sqrt 3 * Real.sin φ ^ 2 * max 0 ((5 / 4 : ℝ) * Real.cos φ - 1))) ≤
      6 * ((4 * Real.pi)⁻¹ * (2 * (Real.sqrt 3 * (3 / 320 : ℝ)))) := by
    gcongr
  refine hmul.trans_eq ?_
  field_simp [hpi.ne']
  ring

/-- **Key Quantitative Bound (Section 5)**: `∫ x, trineMax x ∂σSph2 < 1/12`. -/
theorem integral_σSph2_trineMax_lt :
    ∫ x : Sph2, trineMax x ∂σSph2 < (12 : ℝ)⁻¹ := by
  have hbd : ∃ C, ∀ x : Sph2, |trineMax x| ≤ C := by
    refine ⟨3, fun x => ?_⟩
    have hg : ∀ k : Fin 3, |gTrine (dot3 (uTrine k) (fun i => x.1 i))| ≤ 3 := fun k => by
      unfold gTrine
      have ht : |dot3 (uTrine k) (fun i => x.1 i)| ≤ 1 := by
        have hcs : dot3 (uTrine k) (fun i => x.1 i) ^ 2 ≤
            normSq3 (uTrine k) * normSq3 (fun i => x.1 i) := by
          simp only [dot3, normSq3]
          nlinarith [sq_nonneg (uTrine k 0 * x.1 1 - uTrine k 1 * x.1 0),
            sq_nonneg (uTrine k 0 * x.1 2 - uTrine k 2 * x.1 0),
            sq_nonneg (uTrine k 1 * x.1 2 - uTrine k 2 * x.1 1)]
        rw [uTrine_normSq3 k, Sph2_normSq3 x, mul_one] at hcs
        exact abs_le.mpr ⟨by nlinarith [sq_nonneg (dot3 (uTrine k) (fun i => x.1 i) + 1)],
          by nlinarith [sq_nonneg (dot3 (uTrine k) (fun i => x.1 i) - 1)]⟩
      have h1 := abs_le.mp ht
      exact abs_le.mpr ⟨by nlinarith, by nlinarith⟩
    unfold trineMax
    have h0 := abs_le.mp (hg 0)
    have h1 := abs_le.mp (hg 1)
    have h2 := abs_le.mp (hg 2)
    exact abs_le.mpr ⟨le_max_of_le_left h0.1, max_le h0.2 (max_le h1.2 h2.2)⟩
  rw [integral_σSph2_eq_spherical trineMax continuous_trineMax.measurable hbd]
  let H : ℝ → ℝ := fun θ => ∫ φ in Set.Ioo 0 Real.pi, Real.sin φ * trineMax (sphSph2 φ θ)
  change (4 * Real.pi)⁻¹ * ∫ θ in Set.Ioo (-Real.pi) Real.pi, H θ < (12 : ℝ)⁻¹
  -- Symmetry of `H`: even and `2π/3`-periodic!
  have hH_cont : Continuous H := by
    have hH_eq : H = fun θ => ∫ φ in (0 : ℝ)..Real.pi, Real.sin φ * trineMax (sphSph2 φ θ) := by
      ext θ
      simp only [H, MeasureTheory.setIntegral_congr_set MeasureTheory.Ioo_ae_eq_Ioc,
        ← intervalIntegral.integral_of_le Real.pi_pos.le]
    rw [hH_eq]
    have hcont2 : Continuous (fun p : ℝ × ℝ => Real.sin p.2 * trineMax (sphSph2 p.2 p.1)) := by
      have hsph : Continuous (fun p : ℝ × ℝ => sphSph2 p.2 p.1) := by
        refine Continuous.subtype_mk ?_ _
        refine (PiLp.continuous_toLp 2 (fun _ : Fin 3 => ℝ)).comp ?_
        refine continuous_pi fun i => ?_
        fin_cases i <;> simp [sphE3] <;> fun_prop
      exact (Real.continuous_sin.comp continuous_snd).mul (continuous_trineMax.comp hsph)
    exact intervalIntegral.continuous_parametric_intervalIntegral_of_continuous' hcont2 0 Real.pi
  have hH_even : ∀ θ : ℝ, H (-θ) = H θ := by
    intro θ
    refine MeasureTheory.setIntegral_congr_fun measurableSet_Ioo fun φ _ => ?_
    congr 1
    have hd0 : dot3 (uTrine 0) (fun i => (sphSph2 φ (-θ)).1 i) =
        dot3 (uTrine 0) (fun i => (sphSph2 φ θ).1 i) := by
      simp [uTrine, dot3, sphSph2, sphE3, Real.cos_neg]
    have hd1 : dot3 (uTrine 1) (fun i => (sphSph2 φ (-θ)).1 i) =
        dot3 (uTrine 2) (fun i => (sphSph2 φ θ).1 i) := by
      simp [uTrine, dot3, sphSph2, sphE3, Real.cos_neg, Real.sin_neg]
    have hd2 : dot3 (uTrine 2) (fun i => (sphSph2 φ (-θ)).1 i) =
        dot3 (uTrine 1) (fun i => (sphSph2 φ θ).1 i) := by
      simp [uTrine, dot3, sphSph2, sphE3, Real.cos_neg, Real.sin_neg]
    simp only [trineMax, hd0, hd1, hd2, max_comm (gTrine (dot3 (uTrine 2) _))]
  have hH_per : ∀ θ : ℝ, H (θ + 2 * Real.pi / 3) = H θ := by
    intro θ
    have hc : Real.cos (2 * Real.pi / 3) = -(2⁻¹ : ℝ) := by
      have : 2 * Real.pi / 3 = Real.pi - Real.pi / 3 := by ring
      rw [this, Real.cos_pi_sub, Real.cos_pi_div_three]; ring
    have hs : Real.sin (2 * Real.pi / 3) = Real.sqrt 3 / 2 := by
      have : 2 * Real.pi / 3 = Real.pi - Real.pi / 3 := by ring
      rw [this, Real.sin_pi_sub, Real.sin_pi_div_three]
    refine MeasureTheory.setIntegral_congr_fun measurableSet_Ioo fun φ _ => ?_
    congr 1
    have hd0 : dot3 (uTrine 0) (fun i => (sphSph2 φ (θ + 2 * Real.pi / 3)).1 i) =
        dot3 (uTrine 2) (fun i => (sphSph2 φ θ).1 i) := by
      simp [uTrine, dot3, sphSph2, sphE3, Real.cos_add, Real.sin_add, hc, hs]; ring
    have hd1 : dot3 (uTrine 1) (fun i => (sphSph2 φ (θ + 2 * Real.pi / 3)).1 i) =
        dot3 (uTrine 0) (fun i => (sphSph2 φ θ).1 i) := by
      simp [uTrine, dot3, sphSph2, sphE3, Real.cos_add, Real.sin_add, hc, hs]
      ring_nf; rw [Real.sq_sqrt (by norm_num : (0 : ℝ) ≤ 3)]; ring
    have hd2 : dot3 (uTrine 2) (fun i => (sphSph2 φ (θ + 2 * Real.pi / 3)).1 i) =
        dot3 (uTrine 1) (fun i => (sphSph2 φ θ).1 i) := by
      simp [uTrine, dot3, sphSph2, sphE3, Real.cos_add, Real.sin_add, hc, hs]
      ring_nf; rw [Real.sq_sqrt (by norm_num : (0 : ℝ) ≤ 3)]; ring
    simp only [trineMax, hd0, hd1, hd2]
    rw [max_left_comm, max_comm (gTrine (dot3 (uTrine 2) _))]
  -- Reduce `∫ θ in (-π)..π, H θ = 6 * ∫ θ in 0..(π/3), H θ`
  have h6 : ∫ θ in Set.Ioo (-Real.pi) Real.pi, H θ = 6 * ∫ θ in Set.Ioo 0 (Real.pi / 3), H θ := by
    rw [MeasureTheory.setIntegral_congr_set MeasureTheory.Ioo_ae_eq_Ioc,
      ← intervalIntegral.integral_of_le (by linarith [Real.pi_pos]),
      MeasureTheory.setIntegral_congr_set MeasureTheory.Ioo_ae_eq_Ioc,
      ← intervalIntegral.integral_of_le (by linarith [Real.pi_pos])]
    have hi : ∀ a b : ℝ, IntervalIntegrable H volume a b := fun a b => hH_cont.intervalIntegrable a b
    have hsplit1 : ∫ θ in (-Real.pi)..Real.pi, H θ =
        (∫ θ in (-Real.pi)..(-Real.pi / 3), H θ) +
        (∫ θ in (-Real.pi / 3)..(Real.pi / 3), H θ) +
        (∫ θ in (Real.pi / 3)..Real.pi, H θ) := by
      rw [intervalIntegral.integral_add_adjacent_intervals (hi _ _) (hi _ _),
        intervalIntegral.integral_add_adjacent_intervals (hi _ _) (hi _ _)]
    have hleft : ∫ θ in (-Real.pi)..(-Real.pi / 3), H θ =
        ∫ θ in (-Real.pi / 3)..(Real.pi / 3), H θ := by
      have h := intervalIntegral.integral_comp_add_right H (2 * Real.pi / 3) (a := -Real.pi)
        (b := -Real.pi / 3)
      simp_rw [hH_per] at h
      convert h using 2 <;> ring
    have hright : ∫ θ in (Real.pi / 3)..Real.pi, H θ =
        ∫ θ in (-Real.pi / 3)..(Real.pi / 3), H θ := by
      have h := intervalIntegral.integral_comp_add_right H (2 * Real.pi / 3)
        (a := -Real.pi / 3) (b := Real.pi / 3)
      simp_rw [hH_per] at h
      convert h.symm using 2 <;> ring
    have hmid : ∫ θ in (-Real.pi / 3)..(Real.pi / 3), H θ =
        2 * ∫ θ in (0 : ℝ)..(Real.pi / 3), H θ := by
      rw [← intervalIntegral.integral_add_adjacent_intervals (hi (-Real.pi / 3) 0) (hi 0 (Real.pi / 3))]
      have hneg : ∫ θ in (-Real.pi / 3)..(0 : ℝ), H θ = ∫ θ in (0 : ℝ)..(Real.pi / 3), H θ := by
        have h := intervalIntegral.integral_comp_neg H (a := 0) (b := Real.pi / 3)
        simp_rw [hH_even] at h
        simpa [neg_zero, neg_div] using h.symm
      linarith
    rw [hsplit1, hleft, hright, hmid]; ring
  rw [h6]
  -- Pointwise domination on the fundamental sector `θ ∈ (0, π/3), φ ∈ (0, π)`
  let part1Fn : ℝ → ℝ → ℝ := fun θ φ =>
    Real.sin φ * gTrine (dot3 (uTrine 2) (fun i => (sphSph2 φ θ).1 i))
  let part2Fn : ℝ → ℝ → ℝ := fun θ φ =>
    Real.sin φ * capFn (sphSph2 φ θ)
  have hdom : ∀ θ ∈ Set.Ioo 0 (Real.pi / 3), ∀ φ ∈ Set.Ioo 0 Real.pi,
      Real.sin φ * trineMax (sphSph2 φ θ) ≤ part1Fn θ φ + part2Fn θ φ := by
    intro θ hθ φ hφ
    have hsinφ : 0 < Real.sin φ := Real.sin_pos_of_pos_of_lt_pi hφ.1 hφ.2
    have hsinθ : 0 < Real.sin θ := Real.sin_pos_of_pos_of_lt_pi hθ.1 (by linarith [hθ.2, Real.pi_pos])
    have hcosθ : 0 < Real.cos θ :=
      Real.cos_pos_of_mem_Ioo ⟨by linarith [hθ.1, Real.pi_pos], by linarith [hθ.2, Real.pi_pos]⟩
    have hsec : Real.sin θ ≤ Real.sqrt 3 * Real.cos θ := by
      -- Since `0 < θ < π/3`, `sin(π/3 - θ) > 0`, and `sin(π/3 - θ) = (√3/2) cos θ - (1/2) sin θ`!
      have hpos : 0 < Real.sin (Real.pi / 3 - θ) :=
        Real.sin_pos_of_pos_of_lt_pi (by linarith [hθ.2]) (by linarith [hθ.1, Real.pi_pos])
      rw [Real.sin_sub, Real.sin_pi_div_three, Real.cos_pi_div_three] at hpos
      linarith
    set x := Real.sin φ * Real.cos θ
    set y := Real.sin φ * Real.sin θ
    have hx_nn : 0 ≤ x := mul_nonneg hsinφ.le hcosθ.le
    have hy_nn : 0 ≤ y := mul_nonneg hsinφ.le hsinθ.le
    have hyx : y ≤ Real.sqrt 3 * x := by
      show Real.sin φ * Real.sin θ ≤ Real.sqrt 3 * (Real.sin φ * Real.cos θ)
      nlinarith
    have hs3 : Real.sqrt 3 * Real.sqrt 3 = 3 := Real.mul_self_sqrt (by norm_num)
    have ht0 : dot3 (uTrine 0) (fun i => (sphSph2 φ θ).1 i) = x := by
      simp [uTrine, dot3, sphSph2, sphE3, x]
    have ht1 : dot3 (uTrine 1) (fun i => (sphSph2 φ θ).1 i) = -(2⁻¹ : ℝ) * x + Real.sqrt 3 / 2 * y := by
      simp [uTrine, dot3, sphSph2, sphE3, x, y]
    have ht2 : dot3 (uTrine 2) (fun i => (sphSph2 φ θ).1 i) = -(2⁻¹ : ℝ) * x - Real.sqrt 3 / 2 * y := by
      simp [uTrine, dot3, sphSph2, sphE3, x, y]; ring
    have hcap : capFn (sphSph2 φ θ) = Real.sqrt 3 * y * max 0 ((5 / 4 : ℝ) * x - 1) := by
      simp [capFn, sphSph2, sphE3, x, y, hy_nn]
    have htr_le : trineMax (sphSph2 φ θ) ≤
        gTrine (dot3 (uTrine 2) (fun i => (sphSph2 φ θ).1 i)) + capFn (sphSph2 φ θ) := by
      rw [trineMax, ht0, ht1, ht2, hcap]
      have h1le : gTrine (-(2⁻¹ : ℝ) * x + Real.sqrt 3 / 2 * y) ≤
          gTrine (-(2⁻¹ : ℝ) * x - Real.sqrt 3 / 2 * y) +
          Real.sqrt 3 * y * max 0 ((5 / 4 : ℝ) * x - 1) := by
        have hdiff : gTrine (-(2⁻¹ : ℝ) * x + Real.sqrt 3 / 2 * y) -
            gTrine (-(2⁻¹ : ℝ) * x - Real.sqrt 3 / 2 * y) =
            Real.sqrt 3 * y * ((5 / 4 : ℝ) * x - 1) := by
          unfold gTrine; ring
        have hle_max : Real.sqrt 3 * y * ((5 / 4 : ℝ) * x - 1) ≤
            Real.sqrt 3 * y * max 0 ((5 / 4 : ℝ) * x - 1) :=
          mul_le_mul_of_nonneg_left (le_max_right _ _) (mul_nonneg (Real.sqrt_nonneg _) hy_nn)
        linarith
      have h0le1 : gTrine x ≤ gTrine (-(2⁻¹ : ℝ) * x + Real.sqrt 3 / 2 * y) := by
        have hdiff : gTrine (-(2⁻¹ : ℝ) * x + Real.sqrt 3 / 2 * y) - gTrine x =
            ((3 / 2 : ℝ) * x - Real.sqrt 3 / 2 * y) *
              (1 + (5 / 4 : ℝ) * ((1 / 2 : ℝ) * x + Real.sqrt 3 / 2 * y)) := by
          unfold gTrine; ring
        have ha : 0 ≤ (3 / 2 : ℝ) * x - Real.sqrt 3 / 2 * y := by
          have : 0 ≤ Real.sqrt 3 * (Real.sqrt 3 * x - y) :=
            mul_nonneg (Real.sqrt_nonneg _) (by linarith)
          nlinarith [hs3]
        have hb : 0 ≤ 1 + (5 / 4 : ℝ) * ((1 / 2 : ℝ) * x + Real.sqrt 3 / 2 * y) := by
          have := Real.sqrt_nonneg 3
          nlinarith
        nlinarith
      have h2le : gTrine (-(2⁻¹ : ℝ) * x - Real.sqrt 3 / 2 * y) ≤
          gTrine (-(2⁻¹ : ℝ) * x - Real.sqrt 3 / 2 * y) +
          Real.sqrt 3 * y * max 0 ((5 / 4 : ℝ) * x - 1) := by
        have := mul_nonneg (mul_nonneg (Real.sqrt_nonneg 3) hy_nn)
          (le_max_left (0 : ℝ) ((5 / 4 : ℝ) * x - 1))
        linarith
      exact max_le (h0le1.trans h1le) (max_le h1le h2le)
    show Real.sin φ * trineMax (sphSph2 φ θ) ≤
      Real.sin φ * gTrine (dot3 (uTrine 2) (fun i => (sphSph2 φ θ).1 i)) +
      Real.sin φ * capFn (sphSph2 φ θ)
    nlinarith [hsinφ, htr_le]
  -- Integrate the domination over `φ ∈ (0, π)` and `θ ∈ (0, π/3)`!
  have hH_le : ∀ θ ∈ Set.Ioo 0 (Real.pi / 3),
      H θ ≤ (∫ φ in Set.Ioo 0 Real.pi, part1Fn θ φ) + (∫ φ in Set.Ioo 0 Real.pi, part2Fn θ φ) := by
    intro θ hθ
    have hiH : IntegrableOn (fun φ => Real.sin φ * trineMax (sphSph2 φ θ)) (Set.Ioo 0 Real.pi) volume := by
      rw [MeasureTheory.integrableOn_congr_set_ae MeasureTheory.Ioo_ae_eq_Ioc]
      refine (Continuous.intervalIntegrable ?_ 0 Real.pi).1
      have hsph : Continuous (fun φ => sphSph2 φ θ) := by
        refine Continuous.subtype_mk ((PiLp.continuous_toLp 2 (fun _ : Fin 3 => ℝ)).comp ?_) _
        refine continuous_pi fun i => ?_; fin_cases i <;> simp [sphE3] <;> fun_prop
      exact Real.continuous_sin.mul (continuous_trineMax.comp hsph)
    have hi1 : IntegrableOn (part1Fn θ) (Set.Ioo 0 Real.pi) volume := by
      rw [MeasureTheory.integrableOn_congr_set_ae MeasureTheory.Ioo_ae_eq_Ioc]
      refine (Continuous.intervalIntegrable ?_ 0 Real.pi).1
      simp only [part1Fn, gTrine, uTrine, dot3, sphSph2, sphE3]
      fun_prop
    have hi2 : IntegrableOn (part2Fn θ) (Set.Ioo 0 Real.pi) volume := by
      have hm2 : Measurable (part2Fn θ) := by
        have hsph_m : Measurable (fun φ => sphSph2 φ θ) := by
          refine Continuous.measurable (Continuous.subtype_mk ((PiLp.continuous_toLp 2 (fun _ : Fin 3 => ℝ)).comp ?_) _)
          refine continuous_pi fun i => ?_; fin_cases i <;> simp [sphE3] <;> fun_prop
        exact Real.continuous_sin.measurable.mul (measurable_capFn.comp hsph_m)
      refine Integrable.of_bound hm2.aestronglyMeasurable (Real.sqrt 3 * 3)
        (Filter.Eventually.of_forall fun φ => ?_)
      rw [norm_mul, Real.norm_eq_abs, Real.norm_eq_abs, abs_of_nonneg (capFn_nonneg _)]
      have hmul := mul_le_mul (Real.abs_sin_le_one φ) (capFn_le_bound (sphSph2 φ θ))
        (capFn_nonneg _) zero_le_one
      linarith
    rw [← MeasureTheory.integral_add hi1 hi2]
    exact MeasureTheory.setIntegral_mono_on hiH (hi1.add hi2) measurableSet_Ioo (hdom θ hθ)
  -- Compute the exact value of Part 1 integral!
  have hpart1_inner : ∀ θ : ℝ,
      ∫ φ in Set.Ioo 0 Real.pi, part1Fn θ φ =
      (Real.pi / 2) * Real.cos (Real.pi / 3 - θ) -
      (5 / 3 : ℝ) * Real.cos (Real.pi / 3 - θ) ^ 2 := by
    intro θ
    have hdot2 : ∀ φ : ℝ, dot3 (uTrine 2) (fun i => (sphSph2 φ θ).1 i) =
        -(Real.sin φ * Real.cos (Real.pi / 3 - θ)) := fun φ => by
      simp [uTrine, dot3, sphSph2, sphE3, Real.cos_sub, Real.cos_pi_div_three,
        Real.sin_pi_div_three]
      ring
    have hexp : ∀ φ : ℝ, part1Fn θ φ =
        Real.sin φ ^ 2 * Real.cos (Real.pi / 3 - θ) -
        (5 / 4 : ℝ) * (Real.sin φ ^ 3 * Real.cos (Real.pi / 3 - θ) ^ 2) := fun φ => by
      simp only [part1Fn, gTrine, hdot2 φ]; ring
    simp_rw [hexp]
    rw [MeasureTheory.setIntegral_congr_set MeasureTheory.Ioo_ae_eq_Ioc,
      ← intervalIntegral.integral_of_le Real.pi_pos.le,
      intervalIntegral.integral_sub (Continuous.intervalIntegrable (by fun_prop) _ _)
        (Continuous.intervalIntegrable (by fun_prop) _ _),
      intervalIntegral.integral_mul_const,
      intervalIntegral.integral_const_mul,
      intervalIntegral.integral_mul_const,
      int_sin_sq_zero_pi, int_sin_cube_zero_pi]
    ring
  have hpart1_total : ∫ θ in Set.Ioo 0 (Real.pi / 3), (∫ φ in Set.Ioo 0 Real.pi, part1Fn θ φ) =
      Real.pi * Real.sqrt 3 / 4 - 5 * Real.pi / 18 - 5 * Real.sqrt 3 / 24 := by
    simp_rw [hpart1_inner]
    rw [MeasureTheory.setIntegral_congr_set MeasureTheory.Ioo_ae_eq_Ioc,
      ← intervalIntegral.integral_of_le (by linarith [Real.pi_pos]),
      intervalIntegral.integral_sub (Continuous.intervalIntegrable (by fun_prop) _ _)
        (Continuous.intervalIntegrable (by fun_prop) _ _),
      intervalIntegral.integral_const_mul, intervalIntegral.integral_const_mul,
      int_cos_sub_zero_pi_div_three, int_cos_sq_sub_zero_pi_div_three]
    ring
  -- Bound the Part 2 integral by `4 * π * ∫ x, capFn x ∂σSph2`!
  have hpart2_le : ∫ θ in Set.Ioo 0 (Real.pi / 3), (∫ φ in Set.Ioo 0 Real.pi, part2Fn θ φ) ≤
      4 * Real.pi * ∫ x : Sph2, capFn x ∂σSph2 := by
    have hcap_bd : ∃ C, ∀ x : Sph2, |capFn x| ≤ C :=
      ⟨Real.sqrt 3 * 3, fun x => by rw [abs_of_nonneg (capFn_nonneg x)]; exact capFn_le_bound x⟩
    rw [integral_σSph2_eq_spherical capFn measurable_capFn hcap_bd]
    have hpi : Real.pi ≠ 0 := Real.pi_pos.ne'
    have hcancel : 4 * Real.pi * ((4 * Real.pi)⁻¹ * ∫ θ in Set.Ioo (-Real.pi) Real.pi,
        ∫ φ in Set.Ioo 0 Real.pi, part2Fn θ φ) =
        ∫ θ in Set.Ioo (-Real.pi) Real.pi, ∫ φ in Set.Ioo 0 Real.pi, part2Fn θ φ := by
      field_simp [hpi]
    rw [show (∫ θ in Set.Ioo (-Real.pi) Real.pi, ∫ φ in Set.Ioo 0 Real.pi,
        Real.sin φ * capFn (sphSph2 φ θ)) =
      ∫ θ in Set.Ioo (-Real.pi) Real.pi, ∫ φ in Set.Ioo 0 Real.pi, part2Fn θ φ from rfl, hcancel]
    have hnn : ∀ θ, 0 ≤ ∫ φ in Set.Ioo 0 Real.pi, part2Fn θ φ := fun θ =>
      MeasureTheory.setIntegral_nonneg measurableSet_Ioo fun φ hφ =>
        mul_nonneg (Real.sin_pos_of_pos_of_lt_pi hφ.1 hφ.2).le (capFn_nonneg _)
    have hint_big : IntegrableOn (fun θ => ∫ φ in Set.Ioo 0 Real.pi, part2Fn θ φ)
        (Set.Ioo (-Real.pi) Real.pi) volume := by
      have hm_outer : Measurable (fun θ => ∫ φ in Set.Ioo 0 Real.pi, part2Fn θ φ) := by
        have hm_joint : Measurable (fun p : ℝ × ℝ => part2Fn p.1 p.2) := by
          have hsph_m : Measurable (fun p : ℝ × ℝ => sphSph2 p.2 p.1) := by
            refine Continuous.measurable (Continuous.subtype_mk ((PiLp.continuous_toLp 2 (fun _ : Fin 3 => ℝ)).comp ?_) _)
            refine continuous_pi fun i => ?_; fin_cases i <;> simp [sphE3] <;> fun_prop
          exact (Real.continuous_sin.measurable.comp measurable_snd).mul (measurable_capFn.comp hsph_m)
        exact hm_joint.stronglyMeasurable.integral_prod_right'.measurable
      refine Integrable.of_bound hm_outer.aestronglyMeasurable (Real.pi * (Real.sqrt 3 * 3))
        (Filter.Eventually.of_forall fun θ => ?_)
      rw [Real.norm_of_nonneg (hnn θ)]
      have hle_const : ∫ φ in Set.Ioo 0 Real.pi, part2Fn θ φ ≤
          ∫ φ in Set.Ioo 0 Real.pi, (Real.sqrt 3 * 3 : ℝ) := by
        refine MeasureTheory.setIntegral_mono_on ?_ (integrableOn_const (by simp [Real.volume_Ioo]))
          measurableSet_Ioo fun φ hφ => ?_
        · have hm2 : Measurable (part2Fn θ) := by
            have hsph_m : Measurable (fun φ => sphSph2 φ θ) := by
              refine Continuous.measurable (Continuous.subtype_mk ((PiLp.continuous_toLp 2 (fun _ : Fin 3 => ℝ)).comp ?_) _)
              refine continuous_pi fun i => ?_; fin_cases i <;> simp [sphE3] <;> fun_prop
            exact Real.continuous_sin.measurable.mul (measurable_capFn.comp hsph_m)
          refine Integrable.of_bound hm2.aestronglyMeasurable (Real.sqrt 3 * 3)
            (Filter.Eventually.of_forall fun φ => ?_)
          rw [norm_mul, Real.norm_eq_abs, Real.norm_eq_abs, abs_of_nonneg (capFn_nonneg _)]
          have hmul := mul_le_mul (Real.abs_sin_le_one φ) (capFn_le_bound (sphSph2 φ θ))
            (capFn_nonneg _) zero_le_one
          linarith
        · have hmul := mul_le_mul (Real.sin_le_one φ) (capFn_le_bound (sphSph2 φ θ))
            (capFn_nonneg _) zero_le_one
          linarith
      refine hle_const.trans_eq ?_
      rw [MeasureTheory.setIntegral_const, smul_eq_mul, Measure.real, Real.volume_Ioo,
        sub_zero, ENNReal.toReal_ofReal Real.pi_pos.le]
    exact MeasureTheory.setIntegral_mono_set hint_big (Filter.Eventually.of_forall hnn)
      (Filter.Eventually.of_forall fun θ hθ => ⟨by linarith [Real.pi_pos, hθ.1], by linarith [Real.pi_pos, hθ.2]⟩)
  -- Combine bounds on `∫ θ in Ioo 0 (π/3), H θ`!
  have hH_int_le : ∫ θ in Set.Ioo 0 (Real.pi / 3), H θ ≤
      (Real.pi * Real.sqrt 3 / 4 - 5 * Real.pi / 18 - 5 * Real.sqrt 3 / 24) +
      4 * Real.pi * ∫ x : Sph2, capFn x ∂σSph2 := by
    have hiH : IntegrableOn H (Set.Ioo 0 (Real.pi / 3)) volume := by
      rw [MeasureTheory.integrableOn_congr_set_ae MeasureTheory.Ioo_ae_eq_Ioc]
      exact (hH_cont.intervalIntegrable 0 (Real.pi / 3)).1
    have hi1 : IntegrableOn (fun θ => ∫ φ in Set.Ioo 0 Real.pi, part1Fn θ φ)
        (Set.Ioo 0 (Real.pi / 3)) volume := by
      simp_rw [hpart1_inner]
      rw [MeasureTheory.integrableOn_congr_set_ae MeasureTheory.Ioo_ae_eq_Ioc]
      exact (Continuous.intervalIntegrable (by fun_prop) 0 (Real.pi / 3)).1
    have hi2 : IntegrableOn (fun θ => ∫ φ in Set.Ioo 0 Real.pi, part2Fn θ φ)
        (Set.Ioo 0 (Real.pi / 3)) volume := by
      have hm_outer : Measurable (fun θ => ∫ φ in Set.Ioo 0 Real.pi, part2Fn θ φ) := by
        have hm_joint : Measurable (fun p : ℝ × ℝ => part2Fn p.1 p.2) := by
          have hsph_m : Measurable (fun p : ℝ × ℝ => sphSph2 p.2 p.1) := by
            refine Continuous.measurable (Continuous.subtype_mk ((PiLp.continuous_toLp 2 (fun _ : Fin 3 => ℝ)).comp ?_) _)
            refine continuous_pi fun i => ?_; fin_cases i <;> simp [sphE3] <;> fun_prop
          exact (Real.continuous_sin.measurable.comp measurable_snd).mul (measurable_capFn.comp hsph_m)
        exact hm_joint.stronglyMeasurable.integral_prod_right'.measurable
      refine Integrable.of_bound hm_outer.aestronglyMeasurable (Real.pi * (Real.sqrt 3 * 3))
        (Filter.Eventually.of_forall fun θ => ?_)
      have hnn : 0 ≤ ∫ φ in Set.Ioo 0 Real.pi, part2Fn θ φ :=
        MeasureTheory.setIntegral_nonneg measurableSet_Ioo fun φ hφ =>
          mul_nonneg (Real.sin_pos_of_pos_of_lt_pi hφ.1 hφ.2).le (capFn_nonneg _)
      rw [Real.norm_of_nonneg hnn]
      have hle_const : ∫ φ in Set.Ioo 0 Real.pi, part2Fn θ φ ≤
          ∫ φ in Set.Ioo 0 Real.pi, (Real.sqrt 3 * 3 : ℝ) := by
        refine MeasureTheory.setIntegral_mono_on ?_ (integrableOn_const (by simp [Real.volume_Ioo]))
          measurableSet_Ioo fun φ hφ => ?_
        · have hm2 : Measurable (part2Fn θ) := by
            have hsph_m : Measurable (fun φ => sphSph2 φ θ) := by
              refine Continuous.measurable (Continuous.subtype_mk ((PiLp.continuous_toLp 2 (fun _ : Fin 3 => ℝ)).comp ?_) _)
              refine continuous_pi fun i => ?_; fin_cases i <;> simp [sphE3] <;> fun_prop
            exact Real.continuous_sin.measurable.mul (measurable_capFn.comp hsph_m)
          refine Integrable.of_bound hm2.aestronglyMeasurable (Real.sqrt 3 * 3)
            (Filter.Eventually.of_forall fun φ => ?_)
          rw [norm_mul, Real.norm_eq_abs, Real.norm_eq_abs, abs_of_nonneg (capFn_nonneg _)]
          have hmul := mul_le_mul (Real.abs_sin_le_one φ) (capFn_le_bound (sphSph2 φ θ))
            (capFn_nonneg _) zero_le_one
          linarith
        · have hmul := mul_le_mul (Real.sin_le_one φ) (capFn_le_bound (sphSph2 φ θ))
            (capFn_nonneg _) zero_le_one
          linarith
      refine hle_const.trans_eq ?_
      rw [MeasureTheory.setIntegral_const, smul_eq_mul, Measure.real, Real.volume_Ioo,
        sub_zero, ENNReal.toReal_ofReal Real.pi_pos.le]
    calc ∫ θ in Set.Ioo 0 (Real.pi / 3), H θ
        ≤ ∫ θ in Set.Ioo 0 (Real.pi / 3),
            ((∫ φ in Set.Ioo 0 Real.pi, part1Fn θ φ) + (∫ φ in Set.Ioo 0 Real.pi, part2Fn θ φ)) :=
            MeasureTheory.setIntegral_mono_on hiH (hi1.add hi2) measurableSet_Ioo hH_le
      _ = (∫ θ in Set.Ioo 0 (Real.pi / 3), ∫ φ in Set.Ioo 0 Real.pi, part1Fn θ φ) +
          (∫ θ in Set.Ioo 0 (Real.pi / 3), ∫ φ in Set.Ioo 0 Real.pi, part2Fn θ φ) :=
            MeasureTheory.integral_add hi1 hi2
      _ ≤ _ := by linarith [hpart1_total, hpart2_le]
  -- Final elementary numerical inequality: `3√3/8 - 5/12 - 91√3/(320π) < 1/12`!
  have hpi_pos : 0 < Real.pi := Real.pi_pos
  have hpi_lt : Real.pi < 3.15 := Real.pi_lt_d2
  have hs3_sq : Real.sqrt 3 * Real.sqrt 3 = 3 := Real.mul_self_sqrt (by norm_num)
  have hs3_pos : 0 ≤ Real.sqrt 3 := Real.sqrt_nonneg _
  have hs3_lo : (1.73 : ℝ) < Real.sqrt 3 := by nlinarith
  have hs3_hi : Real.sqrt 3 < (1.74 : ℝ) := by nlinarith
  have hcap_le := integral_σSph2_capFn_le
  have hstep : (4 * Real.pi)⁻¹ * (6 * ∫ θ in Set.Ioo 0 (Real.pi / 3), H θ) ≤
      3 * Real.sqrt 3 / 8 - 5 / 12 - 91 * Real.sqrt 3 / (320 * Real.pi) := by
    have h1 : (4 * Real.pi)⁻¹ * (6 * ∫ θ in Set.Ioo 0 (Real.pi / 3), H θ) ≤
        (4 * Real.pi)⁻¹ * (6 * ((Real.pi * Real.sqrt 3 / 4 - 5 * Real.pi / 18 -
          5 * Real.sqrt 3 / 24) + 4 * Real.pi * ∫ x : Sph2, capFn x ∂σSph2)) := by
      gcongr
    have h2 : (4 * Real.pi)⁻¹ * (6 * ((Real.pi * Real.sqrt 3 / 4 - 5 * Real.pi / 18 -
          5 * Real.sqrt 3 / 24) + 4 * Real.pi * ∫ x : Sph2, capFn x ∂σSph2)) =
        3 * Real.sqrt 3 / 8 - 5 / 12 - 5 * Real.sqrt 3 / (16 * Real.pi) +
        6 * ∫ x : Sph2, capFn x ∂σSph2 := by
      field_simp [hpi_pos.ne']
      ring
    rw [h2] at h1
    have h3 : 3 * Real.sqrt 3 / 8 - 5 / 12 - 5 * Real.sqrt 3 / (16 * Real.pi) +
        9 * Real.sqrt 3 / (320 * Real.pi) =
        3 * Real.sqrt 3 / 8 - 5 / 12 - 91 * Real.sqrt 3 / (320 * Real.pi) := by
      field_simp [hpi_pos.ne']
      ring
    linarith
  refine hstep.trans_lt ?_
  -- Equivalent to `320 * π * (3 * √3 / 8 - 1 / 2) < 91 * √3`
  rw [show 3 * Real.sqrt 3 / 8 - 5 / 12 - 91 * Real.sqrt 3 / (320 * Real.pi) < (12 : ℝ)⁻¹ ↔
    3 * Real.sqrt 3 / 8 - 1 / 2 < 91 * Real.sqrt 3 / (320 * Real.pi) by constructor <;> intro h <;> linarith]
  rw [lt_div_iff₀ (by positivity : (0 : ℝ) < 320 * Real.pi)]
  nlinarith

end TrineIntegralBound

/-! ### Section 6: Converse Direction (`¬ HasLocalHiddenStateModel`) and Main Theorem -/

section ConverseSteering

/-- 2-outcome projective measurement along unit vector `a ∈ Sph2`. -/
def M_pvm (a : Sph2) : Measurement 2 where
  outcomeCount := 2
  effect
    | 0 => Pvec (fun i => a.1 i)
    | 1 => Pvec (-(fun i => a.1 i))
  positive k := by
    fin_cases k
    · exact Pvec_posSemidef (Sph2_normSq3 a)
    · refine Pvec_posSemidef ?_
      simpa [normSq3, dot3] using Sph2_normSq3 a
  complete := by
    simp only [Fin.sum_univ_two]
    ext i j; fin_cases i <;> fin_cases j <;> simp [Pvec, σ0, σ1, σ2] <;> ring

/-- 3-outcome rotated trine POVM for `R ∈ SO(3)`. -/
def M_trine (R : SO3) : Measurement 2 where
  outcomeCount := 3
  effect k := (2 / 3 : ℂ) • Pvec (R.1 *ᵥ uTrine k)
  positive k := by
    have h23 : (0 : ℂ) ≤ (2 / 3 : ℂ) := by rw [Complex.nonneg_iff]; norm_num
    refine (Pvec_posSemidef ?_).smul h23
    have horth := orth_transpose_mul_self R.2.1
    have hd : dotProduct (R.1 *ᵥ uTrine k) (R.1 *ᵥ uTrine k) = dotProduct (uTrine k) (uTrine k) := by
      calc dotProduct (R.1 *ᵥ uTrine k) (R.1 *ᵥ uTrine k)
          = ((R.1 *ᵥ uTrine k) ᵥ* R.1) ⬝ᵥ uTrine k := Matrix.dotProduct_mulVec _ _ _
        _ = (R.1ᵀ *ᵥ (R.1 *ᵥ uTrine k)) ⬝ᵥ uTrine k := by rw [← Matrix.mulVec_transpose]
        _ = ((R.1ᵀ * R.1) *ᵥ uTrine k) ⬝ᵥ uTrine k := by rw [Matrix.mulVec_mulVec]
        _ = uTrine k ⬝ᵥ uTrine k := by rw [horth, Matrix.one_mulVec]
    have h1 := uTrine_normSq3 k
    simpa [normSq3, dot3, dotProduct, Fin.sum_univ_three] using hd.trans (by
      simpa [normSq3, dot3, dotProduct, Fin.sum_univ_three] using h1)
  complete := by
    have hsum_v : ∀ i : Fin 3, (R.1 *ᵥ uTrine 0) i + (R.1 *ᵥ uTrine 1) i + (R.1 *ᵥ uTrine 2) i = 0 := by
      intro i
      simp only [Matrix.mulVec, dotProduct, Fin.sum_univ_three]
      have h0 := uTrine_sum_zero 0
      have h1 := uTrine_sum_zero 1
      have h2 := uTrine_sum_zero 2
      linear_combination R.1 i 0 * h0 + R.1 i 1 * h1 + R.1 i 2 * h2
    have hsumC : ∀ i : Fin 3,
        ((R.1 *ᵥ uTrine 0) i : ℂ) + ((R.1 *ᵥ uTrine 1) i : ℂ) + ((R.1 *ᵥ uTrine 2) i : ℂ) = 0 :=
      fun i => by exact_mod_cast hsum_v i
    simp only [Fin.sum_univ_three]
    ext i j; fin_cases i <;> fin_cases j <;> simp [Pvec, σ0, σ1, σ2]
    · linear_combination (3⁻¹ : ℂ) * hsumC 2
    · linear_combination (3⁻¹ : ℂ) * hsumC 0 + (-I / 3 : ℂ) * hsumC 1
    · linear_combination (3⁻¹ : ℂ) * hsumC 0 + (I / 3 : ℂ) * hsumC 1
    · linear_combination -(3⁻¹ : ℂ) * hsumC 2

/-- The steering settings family: all qubit PVMs + all `SO(3)`-rotated trines. -/
def steeringSettings : Set (Measurement 2) :=
  Set.range M_pvm ∪ Set.range M_trine

/-- Linear witness evaluation against an LHS model. -/
lemma lhs_witness_eq {μ : Measure (DensityOperator (Fin 4))}
    {M : Measurement 2} {p : Fin M.outcomeCount → DensityOperator (Fin 4) → ℝ}
    (hint : ∀ a i j, Integrable (fun τ : DensityOperator (Fin 4) => (p a τ : ℂ) * τ.val i j) μ)
    (heq : ∀ a i j, (∫ τ, (p a τ : ℂ) * τ.val i j ∂μ) = assemblage ρ_state.val M a i j)
    (F : Fin M.outcomeCount → Operator (Fin 4)) :
    ∑ a, (F a * assemblage ρ_state.val M a).trace.re =
      ∫ τ, ∑ a, p a τ * (F a * τ.val).trace.re ∂μ := by
  have hint_a : ∀ a, Integrable (fun τ : DensityOperator (Fin 4) =>
      p a τ * (F a * τ.val).trace.re) μ := fun a => by
    have hrew : (fun τ : DensityOperator (Fin 4) => p a τ * (F a * τ.val).trace.re) =
        fun τ => (∑ i : Fin 4, ∑ j : Fin 4, F a i j * ((p a τ : ℂ) * τ.val j i)).re := by
      ext τ
      simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, Complex.re_sum, Finset.mul_sum]
      refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => ?_
      simp [Complex.mul_re]; ring
    rw [hrew]
    change Integrable (fun τ => Complex.reCLM
      (∑ i : Fin 4, ∑ j : Fin 4, F a i j * ((p a τ : ℂ) * τ.val j i))) μ
    exact Complex.reCLM.integrable_comp <|
      integrable_finsetSum Finset.univ fun i _ => integrable_finsetSum Finset.univ fun j _ =>
        (hint a j i).const_mul (F a i j)
  rw [integral_finsetSum _ fun a _ => hint_a a]
  refine Finset.sum_congr rfl fun a _ => ?_
  have h1' : (F a * assemblage ρ_state.val M a).trace =
      ∫ τ, ∑ i : Fin 4, ∑ j : Fin 4, F a i j * ((p a τ : ℂ) * τ.val j i) ∂μ := by
    simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply]
    simp_rw [← heq a, ← integral_const_mul]
    have hinner : ∀ i : Fin 4,
        ∑ j : Fin 4, ∫ τ, F a i j * ((p a τ : ℂ) * τ.val j i) ∂μ =
        ∫ τ, ∑ j : Fin 4, F a i j * ((p a τ : ℂ) * τ.val j i) ∂μ := fun i =>
      (integral_finsetSum Finset.univ fun j _ => (hint a j i).const_mul (F a i j)).symm
    simp_rw [hinner]
    exact (integral_finsetSum Finset.univ fun i _ =>
      integrable_finsetSum Finset.univ fun j _ => (hint a j i).const_mul (F a i j)).symm
  have hre := (Complex.reCLM.integral_comp_comm
    (integrable_finsetSum Finset.univ fun i _ =>
      integrable_finsetSum Finset.univ fun j _ => (hint a j i).const_mul (F a i j))).symm
  change Complex.reCLM (F a * assemblage ρ_state.val M a).trace = _
  rw [h1', hre]
  congr 1; ext τ
  change (∑ i : Fin 4, ∑ j : Fin 4, F a i j * ((p a τ : ℂ) * τ.val j i)).re = _
  simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, Complex.re_sum, Finset.mul_sum]
  refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => ?_
  simp [Complex.mul_re]; ring

/-- Trine witness operator `F_k(R) = -S(R u_k) - (5/2) S(R u_k)² + (5/4) P₃`. -/
def Ftrine (R : SO3) (k : Fin 3) : Operator (Fin 4) :=
  -Svec (R.1 *ᵥ uTrine k) - (5 / 2 : ℂ) • (Svec (R.1 *ᵥ uTrine k) * Svec (R.1 *ᵥ uTrine k)) +
    (5 / 4 : ℂ) • P3

/-- Pointwise max trine witness value on a general Bob state `τ`. -/
def trineWitnessMax (R : SO3) (τ : DensityOperator (Fin 4)) : ℝ :=
  max ((Ftrine R 0 * τ.val).trace.re)
    (max ((Ftrine R 1 * τ.val).trace.re) ((Ftrine R 2 * τ.val).trace.re))

lemma normSq3_SO3_mulVec (R : SO3) (v : Fin 3 → ℝ) : normSq3 (R.1 *ᵥ v) = normSq3 v := by
  have horth := orth_transpose_mul_self R.2.1
  have hd : dotProduct (R.1 *ᵥ v) (R.1 *ᵥ v) = dotProduct v v := by
    calc dotProduct (R.1 *ᵥ v) (R.1 *ᵥ v)
        = ((R.1 *ᵥ v) ᵥ* R.1) ⬝ᵥ v := Matrix.dotProduct_mulVec _ _ _
      _ = (R.1ᵀ *ᵥ (R.1 *ᵥ v)) ⬝ᵥ v := by rw [← Matrix.mulVec_transpose]
      _ = ((R.1ᵀ * R.1) *ᵥ v) ⬝ᵥ v := by rw [Matrix.mulVec_mulVec]
      _ = v ⬝ᵥ v := by rw [horth, Matrix.one_mulVec]
  simpa [normSq3, dot3, dotProduct, Fin.sum_univ_three] using hd

/-- Quantum value of the rotated trine witness is `1/12` for every `R ∈ SO(3)`. -/
lemma trine_quantum_value (R : SO3) :
    ∑ k : Fin 3, (Ftrine R k * assemblage ρ_state.val (M_trine R) k).trace.re = (12 : ℝ)⁻¹ := by
  have heach : ∀ k : Fin 3,
      (Ftrine R k * assemblage ρ_state.val (M_trine R) k).trace.re = (36 : ℝ)⁻¹ := by
    intro k
    set v := R.1 *ᵥ uTrine k
    have hv : normSq3 v = 1 := by rw [normSq3_SO3_mulVec, uTrine_normSq3]
    have hassem : assemblage ρ_state.val (M_trine R) k =
        (9⁻¹ : ℂ) • P3 - (12⁻¹ : ℂ) • Svec v := by
      simp only [assemblage, ρ_state, M_trine, kronecker_smul_left, smul_mul_assoc,
        traceOutAlice_smul, assemblage_Pvec]
      ext i j; simp; ring
    rw [hassem, Ftrine]
    have hP3P3 : P3 * P3 = P3 := by
      ext i j; fin_cases i <;> fin_cases j <;> simp [P3, Matrix.mul_apply, Fin.sum_univ_four]
    have htrP3 : P3.trace = 3 := by
      simp [P3, Matrix.trace, Matrix.diag, Fin.sum_univ_four]; norm_num
    have htrS : (Svec v).trace = 0 := by
      simp [Svec, S0, S1, S2, Matrix.trace, Matrix.diag, Fin.sum_univ_four]
    have htrS2 : (Svec v * Svec v).trace = 2 := by
      rw [Svec_sq v, hv, Complex.ofReal_one, one_smul, Matrix.trace_sub, htrP3]
      have hpr : (projVec4 v).trace = 1 := by
        have hvC : (v 0 : ℂ) * v 0 + (v 1 : ℂ) * v 1 + (v 2 : ℂ) * v 2 = 1 := by exact_mod_cast hv
        simpa [projVec4, vec4, Matrix.trace, Matrix.diag, Fin.sum_univ_four,
          Matrix.vecMulVec_apply] using hvC
      rw [hpr]; norm_num
    have htrS3 : (Svec v * Svec v * Svec v).trace = 0 := by
      rw [Svec_cube hv, htrS]
    have hcalc : (-Svec v - (5 / 2 : ℂ) • (Svec v * Svec v) + (5 / 4 : ℂ) • P3) *
        ((9⁻¹ : ℂ) • P3 - (12⁻¹ : ℂ) • Svec v) =
        (5 / 36 : ℂ) • P3 - (31 / 144 : ℂ) • Svec v - (7 / 36 : ℂ) • (Svec v * Svec v) +
        (5 / 24 : ℂ) • (Svec v * Svec v * Svec v) := by
      simp only [add_mul, sub_mul, mul_sub, neg_mul, smul_mul_assoc, mul_smul_comm,
        P3_mul_Svec, Svec_mul_P3, hP3P3, Matrix.mul_assoc]
      ext i j; simp; ring
    rw [hcalc]
    simp only [Matrix.trace_add, Matrix.trace_sub, Matrix.trace_smul, htrP3, htrS, htrS2, htrS3,
      smul_eq_mul]
    norm_num
  simp_rw [heach, Fin.sum_univ_three]
  norm_num

/-- On a coherent state `cohMat n`, `(Ftrine R k * cohMat n).trace.re = gTrine (u_k · (Rᵀ n))`. -/
lemma Ftrine_cohMat_trace_re (R : SO3) (k : Fin 3) {n : Fin 3 → ℝ} (hn : normSq3 n = 1) :
    (Ftrine R k * cohMat n).trace.re = gTrine (dot3 (uTrine k) (R.1ᵀ *ᵥ n)) := by
  set v := R.1 *ᵥ uTrine k
  have hv : normSq3 v = 1 := by rw [normSq3_SO3_mulVec, uTrine_normSq3]
  have hdot_eq : dot3 v n = dot3 (uTrine k) (R.1ᵀ *ᵥ n) := by
    have h1 : dotProduct (R.1 *ᵥ uTrine k) n = dotProduct (uTrine k) (R.1ᵀ *ᵥ n) := by
      rw [dotProduct_comm, Matrix.dotProduct_mulVec, ← Matrix.mulVec_transpose, dotProduct_comm]
    simpa [v, dot3, dotProduct, Fin.sum_univ_three] using h1
  rw [← hdot_eq]
  have htr_P3 : (P3 * cohMat n).trace = 1 := by
    have hP3coh : P3 * cohMat n = cohMat n := by
      simp only [cohMat, Matrix.mul_smul, mul_add, ← Matrix.mul_assoc, P3_mul_Svec]
    rw [hP3coh, cohMat_trace hn]
  have htr_S : (Svec v * cohMat n).trace = (dot3 v n : ℂ) := by
    rw [Matrix.trace_mul_comm]
    have h := trace_mul_Svec_eq ⟨cohMat n, cohMat_posSemidef hn, cohMat_trace hn⟩ v
    rwa [spinVec_cohMat hn] at h
  have htr_S2 : (Svec v * Svec v * cohMat n).trace = (((1 + dot3 v n ^ 2) / 2 : ℝ) : ℂ) := by
    have hcoh : cohMat n = (2⁻¹ : ℂ) • (P3 - projVec4 n + Svec n) := by
      rw [cohMat, Svec_sq n, hn]; simp
    have hSv2 : Svec v * Svec v = P3 - projVec4 v := by
      rw [Svec_sq v, hv]; simp
    have htr_P3P3 : (P3 * P3).trace = 3 := by
      have : P3 * P3 = P3 := by ext i j; fin_cases i <;> fin_cases j <;> simp [P3, Matrix.mul_apply, Fin.sum_univ_four]
      rw [this]; simp [P3, Matrix.trace, Matrix.diag, Fin.sum_univ_four]; norm_num
    have htr_P3pr : ∀ w : Fin 3 → ℝ, normSq3 w = 1 → (P3 * projVec4 w).trace = 1 := fun w hw => by
      have hwC : (w 0 : ℂ) * w 0 + (w 1 : ℂ) * w 1 + (w 2 : ℂ) * w 2 = 1 := by exact_mod_cast hw
      have hP : P3 * projVec4 w = projVec4 w := by
        ext i j; fin_cases i <;> fin_cases j <;>
          simp [P3, projVec4, vec4, Matrix.mul_apply, Fin.sum_univ_four, Matrix.vecMulVec_apply]
      rw [hP]
      simpa [projVec4, vec4, Matrix.trace, Matrix.diag, Fin.sum_univ_four,
        Matrix.vecMulVec_apply] using hwC
    have htr_prP3 : (projVec4 v * P3).trace = 1 := by
      rw [Matrix.trace_mul_comm]; exact htr_P3pr v hv
    have htr_prpr : (projVec4 v * projVec4 n).trace = ((dot3 v n : ℂ) ^ 2) := by
      simp [projVec4, vec4, dot3, Matrix.trace, Matrix.diag, Matrix.mul_apply,
        Fin.sum_univ_four, Matrix.vecMulVec_apply]
      ring
    have htr_P3S : (P3 * Svec n).trace = 0 := by
      rw [P3_mul_Svec]; simp [Svec, S0, S1, S2, Matrix.trace, Matrix.diag, Fin.sum_univ_four]
    have htr_prS : (projVec4 v * Svec n).trace = 0 := by
      simp [projVec4, vec4, Svec, S0, S1, S2, Matrix.trace, Matrix.diag, Matrix.mul_apply,
        Fin.sum_univ_four, Matrix.vecMulVec_apply]
      ring
    rw [hSv2, hcoh, Matrix.mul_smul, sub_mul, mul_add, mul_sub, mul_add, mul_sub]
    simp only [Matrix.trace_smul, Matrix.trace_add, Matrix.trace_sub,
      htr_P3P3, htr_P3pr n hn, htr_prP3, htr_prpr, htr_P3S, htr_prS, smul_eq_mul]
    push_cast; ring
  rw [Ftrine, add_mul, sub_mul, neg_mul, smul_mul_assoc, smul_mul_assoc,
    Matrix.trace_add, Matrix.trace_sub, Matrix.trace_neg, Matrix.trace_smul, Matrix.trace_smul,
    htr_S, htr_S2, htr_P3]
  simp only [smul_eq_mul, Complex.add_re, Complex.sub_re, Complex.neg_re, Complex.mul_re,
    Complex.ofReal_re, Complex.ofReal_im, Complex.one_re, Complex.one_im, gTrine]
  have h52r : (5 / 2 : ℂ).re = 5 / 2 := by norm_num
  have h52i : (5 / 2 : ℂ).im = 0 := by norm_num
  have h54r : (5 / 4 : ℂ).re = 5 / 4 := by norm_num
  have h54i : (5 / 4 : ℂ).im = 0 := by norm_num
  rw [h52r, h52i, h54r, h54i]
  ring

lemma Ftrine_trace_re_bound (R : SO3) (k : Fin 3) (τ : DensityOperator (Fin 4)) :
    |(Ftrine R k * τ.val).trace.re| ≤ 1000 := by
  set v := R.1 *ᵥ uTrine k
  have hv : normSq3 v = 1 := by rw [normSq3_SO3_mulVec, uTrine_normSq3]
  have hv_abs : ∀ m : Fin 3, |v m| ≤ 1 := fun m => by
    have : normSq3 v = v 0 * v 0 + v 1 * v 1 + v 2 * v 2 := rfl
    have hsq : v m * v m ≤ 1 := by
      rcases Fin3_cases m with rfl | rfl | rfl <;>
        nlinarith [mul_self_nonneg (v 0), mul_self_nonneg (v 1), mul_self_nonneg (v 2)]
    exact abs_le.mpr ⟨by nlinarith [sq_nonneg (v m + 1)], by nlinarith [sq_nonneg (v m - 1)]⟩
  have hF_entry : ∀ i j : Fin 4, ‖Ftrine R k i j‖ ≤ 10 := by
    intro i j
    have hSv : Svec v * Svec v = P3 - projVec4 v := by rw [Svec_sq v, hv]; simp
    have hF : Ftrine R k = -Svec v - (5 / 2 : ℂ) • (P3 - projVec4 v) + (5 / 4 : ℂ) • P3 := by
      rw [Ftrine, hSv]
    rw [hF]
    have hS_le : ‖Svec v i j‖ ≤ 1 := by
      fin_cases i <;> fin_cases j <;>
        simp [Svec, S0, S1, S2, Complex.norm_real, Real.norm_eq_abs, hv_abs 0, hv_abs 1, hv_abs 2]
    have hP_le : ‖P3 i j‖ ≤ 1 := by
      fin_cases i <;> fin_cases j <;> simp [P3]
    have hpr_le : ‖projVec4 v i j‖ ≤ 1 := by
      have hmul : ∀ a b : Fin 3, |v a| * |v b| ≤ 1 := fun a b => by
        simpa [mul_one] using mul_le_mul (hv_abs a) (hv_abs b) (abs_nonneg _) zero_le_one
      have hsq_le : ∀ a : Fin 3, v a * v a ≤ 1 := fun a => by
        simpa [abs_mul_abs_self] using hmul a a
      rcases Fin4_cases i with rfl | rfl | rfl | rfl <;>
      rcases Fin4_cases j with rfl | rfl | rfl | rfl <;>
        simp [projVec4, vec4, Matrix.vecMulVec_apply, Complex.norm_real, Real.norm_eq_abs, hmul, hsq_le]
    have h1 : ‖(-Svec v - (5 / 2 : ℂ) • (P3 - projVec4 v) + (5 / 4 : ℂ) • P3) i j‖ ≤
        ‖Svec v i j‖ + (5 / 2 : ℝ) * (‖P3 i j‖ + ‖projVec4 v i j‖) + (5 / 4 : ℝ) * ‖P3 i j‖ := by
      simp only [Matrix.add_apply, Matrix.sub_apply, Matrix.neg_apply, Matrix.smul_apply,
        smul_eq_mul]
      calc ‖-Svec v i j - 5 / 2 * (P3 i j - projVec4 v i j) + 5 / 4 * P3 i j‖
          ≤ ‖-Svec v i j - 5 / 2 * (P3 i j - projVec4 v i j)‖ + ‖5 / 4 * P3 i j‖ := norm_add_le _ _
        _ ≤ (‖-Svec v i j‖ + ‖5 / 2 * (P3 i j - projVec4 v i j)‖) + ‖5 / 4 * P3 i j‖ := by
              gcongr; exact norm_sub_le _ _
        _ = ‖Svec v i j‖ + (5 / 2 : ℝ) * ‖P3 i j - projVec4 v i j‖ + (5 / 4 : ℝ) * ‖P3 i j‖ := by
              simp only [norm_neg, norm_mul]
              have h52 : ‖(5 / 2 : ℂ)‖ = 5 / 2 := by norm_num
              have h54 : ‖(5 / 4 : ℂ)‖ = 5 / 4 := by norm_num
              rw [h52, h54]
        _ ≤ ‖Svec v i j‖ + (5 / 2 : ℝ) * (‖P3 i j‖ + ‖projVec4 v i j‖) + (5 / 4 : ℝ) * ‖P3 i j‖ := by
              gcongr; exact norm_sub_le _ _
    linarith
  have htr_norm : |(Ftrine R k * τ.val).trace.re| ≤ ‖(Ftrine R k * τ.val).trace‖ :=
    Complex.abs_re_le_norm _
  refine htr_norm.trans ?_
  simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply]
  calc ‖∑ i : Fin 4, ∑ j : Fin 4, Ftrine R k i j * τ.val j i‖
      ≤ ∑ i : Fin 4, ∑ j : Fin 4, ‖Ftrine R k i j * τ.val j i‖ :=
        (norm_sum_le _ _).trans (Finset.sum_le_sum fun i _ => norm_sum_le _ _)
    _ ≤ ∑ _i : Fin 4, ∑ _j : Fin 4, (20 : ℝ) := by
        refine Finset.sum_le_sum fun i _ => Finset.sum_le_sum fun j _ => ?_
        rw [norm_mul]
        have h1 := hF_entry i j
        have h2 := densityOperator_entry_norm_le τ j i
        nlinarith [norm_nonneg (Ftrine R k i j), norm_nonneg (τ.val j i)]
    _ ≤ 1000 := by norm_num

lemma measurable_Ftrine_trace_re (k : Fin 3) :
    Measurable (fun p : SO3 × DensityOperator (Fin 4) => (Ftrine p.1 k * p.2.val).trace.re) := by
  have hF_cont : ∀ i j : Fin 4, Continuous (fun R : SO3 => Ftrine R k i j) := fun i j => by
    have hv_cont : ∀ m : Fin 3, Continuous (fun R : SO3 => ((R.1 *ᵥ uTrine k) m : ℂ)) := fun m => by
      refine Complex.continuous_ofReal.comp ?_
      simp only [Matrix.mulVec, dotProduct]
      refine continuous_finsetSum _ fun l _ => ?_
      exact (((continuous_apply l).comp ((continuous_apply m).comp
        (continuous_subtype_val : Continuous (fun R : SO3 => R.1)))).mul continuous_const)
    have hS_cont : ∀ r c : Fin 4, Continuous (fun R : SO3 => Svec (R.1 *ᵥ uTrine k) r c) :=
      fun r c => by
        simp only [Svec, Matrix.add_apply, Matrix.smul_apply, smul_eq_mul]
        exact (((hv_cont 0).mul continuous_const).add ((hv_cont 1).mul continuous_const)).add
          ((hv_cont 2).mul continuous_const)
    have hS2_cont : Continuous (fun R : SO3 =>
        (Svec (R.1 *ᵥ uTrine k) * Svec (R.1 *ᵥ uTrine k)) i j) := by
      simp only [Matrix.mul_apply]
      exact continuous_finsetSum _ fun m _ => (hS_cont i m).mul (hS_cont m j)
    simp only [Ftrine, Matrix.add_apply, Matrix.sub_apply, Matrix.neg_apply,
      Matrix.smul_apply, smul_eq_mul]
    exact ((hS_cont i j).neg.sub (continuous_const.mul hS2_cont)).add continuous_const
  refine Complex.continuous_re.measurable.comp ?_
  simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply]
  refine Finset.measurable_sum _ fun i _ => Finset.measurable_sum _ fun j _ => ?_
  exact ((hF_cont i j).measurable.comp measurable_fst).mul
    ((continuous_density_entry j i).measurable.comp measurable_snd)

lemma measurable_Ftrine_trace_re_fixed (R : SO3) (k : Fin 3) :
    Measurable (fun τ : DensityOperator (Fin 4) => (Ftrine R k * τ.val).trace.re) := by
  refine Complex.continuous_re.measurable.comp ?_
  simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply]
  refine Finset.measurable_sum _ fun i _ => Finset.measurable_sum _ fun j _ => ?_
  exact measurable_const.mul (continuous_density_entry j i).measurable

/-- **Converse Theorem**: `ρ_state` admits NO local hidden-state model for `steeringSettings`. -/
theorem ρ_state_not_steering_LHS :
    ¬ HasLocalHiddenStateModel ρ_state.val steeringSettings := by
  rintro ⟨μ, hprob, hmodel⟩
  -- Step 1: PVM witness averaged over `Sph2` forces `normSq3 (spinVec τ) = 1` for `μ`-a.e. `τ`!
  have hpvm_ineq : ∀ a : Sph2, (2⁻¹ : ℝ) ≤ ∫ τ, |dot3 (fun i => a.1 i) (spinVec τ)| ∂μ := by
    intro a
    obtain ⟨p, hp_meas, hp_bd, hp_sum, hp_eq⟩ := hmodel (M_pvm a) (Or.inl ⟨a, rfl⟩)
    let p' : Fin 2 → DensityOperator (Fin 4) → ℝ := p
    have hp_meas' : ∀ c : Fin 2, Measurable (p' c) := hp_meas
    have hp_bd' : ∀ c : Fin 2, ∀ τ, 0 ≤ p' c τ ∧ p' c τ ≤ 1 := hp_bd
    have hp_sum' : ∀ τ, ∑ c : Fin 2, p' c τ = 1 := hp_sum
    let F : Fin 2 → Operator (Fin 4)
      | 0 => -Svec (fun i => a.1 i)
      | 1 => Svec (fun i => a.1 i)
    have hquant : ∑ c : Fin 2, (F c * assemblage ρ_state.val (M_pvm a) c).trace.re = 2⁻¹ := by
      have ha1 := Sph2_normSq3 a
      have htrS : (Svec (fun i => a.1 i)).trace = 0 := by
        simp [Svec, S0, S1, S2, Matrix.trace, Matrix.diag, Fin.sum_univ_four]
      have htrS2 : (Svec (fun i => a.1 i) * Svec (fun i => a.1 i)).trace = 2 := by
        rw [Svec_sq, ha1, Complex.ofReal_one, one_smul, Matrix.trace_sub]
        have hP : P3.trace = 3 := by simp [P3, Matrix.trace, Matrix.diag, Fin.sum_univ_four]; norm_num
        have hpr : (projVec4 (fun i => a.1 i)).trace = 1 := by
          have haC : (a.1 0 : ℂ) * a.1 0 + (a.1 1 : ℂ) * a.1 1 + (a.1 2 : ℂ) * a.1 2 = 1 := by
            exact_mod_cast ha1
          simpa [projVec4, vec4, Matrix.trace, Matrix.diag, Fin.sum_univ_four,
            Matrix.vecMulVec_apply] using haC
        rw [hP, hpr]; norm_num
      have hSneg : Svec (-(fun i => a.1 i)) = -Svec (fun i => a.1 i) := by
        ext i j; simp [Svec]; ring
      have h0 : (F 0 * assemblage ρ_state.val (M_pvm a) (0 : Fin 2)).trace.re = 4⁻¹ := by
        simp only [F, assemblage, ρ_state, M_pvm, assemblage_Pvec, neg_mul, mul_sub,
          Matrix.mul_smul, Svec_mul_P3, Matrix.trace_neg, Matrix.trace_sub, Matrix.trace_smul,
          htrS, htrS2, smul_eq_mul]
        norm_num
      have h1 : (F 1 * assemblage ρ_state.val (M_pvm a) (1 : Fin 2)).trace.re = 4⁻¹ := by
        simp only [F, assemblage, ρ_state, M_pvm, assemblage_Pvec, hSneg, smul_neg, sub_neg_eq_add,
          mul_add, Matrix.mul_smul, Svec_mul_P3, Matrix.trace_add, Matrix.trace_smul,
          htrS, htrS2, smul_eq_mul]
        norm_num
      rw [Fin.sum_univ_two, h0, h1]; norm_num
    have hlhs := lhs_witness_eq (fun c i j => (hp_eq c i j).1) (fun c i j => (hp_eq c i j).2) F
    change ∑ c : Fin 2, (F c * assemblage ρ_state.val (M_pvm a) c).trace.re =
      ∫ τ, ∑ c : Fin 2, p' c τ * (F c * τ.val).trace.re ∂μ at hlhs
    rw [hquant] at hlhs
    rw [hlhs]
    have hpt : ∀ τ : DensityOperator (Fin 4),
        ∑ c : Fin 2, p' c τ * (F c * τ.val).trace.re ≤ |dot3 (fun i => a.1 i) (spinVec τ)| := by
      intro τ
      have htr0 : (F 0 * τ.val).trace.re = -dot3 (fun i => a.1 i) (spinVec τ) := by
        simp only [F, neg_mul, Matrix.trace_neg, Matrix.trace_mul_comm (Svec _) τ.val,
          trace_mul_Svec_eq, Complex.neg_re, Complex.ofReal_re]
      have htr1 : (F 1 * τ.val).trace.re = dot3 (fun i => a.1 i) (spinVec τ) := by
        simp only [F, Matrix.trace_mul_comm (Svec _) τ.val, trace_mul_Svec_eq, Complex.ofReal_re]
      rw [Fin.sum_univ_two, htr0, htr1]
      have hsum1 : p' 0 τ + p' 1 τ = 1 := by simpa [Fin.sum_univ_two] using hp_sum' τ
      have hp0 := hp_bd' 0 τ
      have hp1 := hp_bd' 1 τ
      have habs := le_abs_self (dot3 (fun i => a.1 i) (spinVec τ))
      have hneg := neg_le_abs (dot3 (fun i => a.1 i) (spinVec τ))
      nlinarith
    have hint_lhs : Integrable (fun τ : DensityOperator (Fin 4) =>
        ∑ c : Fin 2, p' c τ * (F c * τ.val).trace.re) μ := by
      refine integrable_finsetSum Finset.univ fun c _ => ?_
      have hmeas : Measurable (fun τ : DensityOperator (Fin 4) => p' c τ * (F c * τ.val).trace.re) := by
        have htr_m : Measurable (fun τ : DensityOperator (Fin 4) => (F c * τ.val).trace.re) := by
          have : (fun τ : DensityOperator (Fin 4) => (F c * τ.val).trace.re) =
              fun τ => (if c = 0 then -1 else 1) * dot3 (fun i => a.1 i) (spinVec τ) := by
            ext τ; fin_cases c
            · simp [F, neg_mul, Matrix.trace_neg, Matrix.trace_mul_comm (Svec _) τ.val,
                trace_mul_Svec_eq]
            · simp [F, Matrix.trace_mul_comm (Svec _) τ.val, trace_mul_Svec_eq]
          rw [this]
          refine measurable_const.mul ?_
          unfold dot3
          exact ((measurable_const.mul (measurable_spinVec_coord 0)).add
            (measurable_const.mul (measurable_spinVec_coord 1))).add
            (measurable_const.mul (measurable_spinVec_coord 2))
        exact (hp_meas' c).mul htr_m
      refine Integrable.of_bound hmeas.aestronglyMeasurable 1 (Filter.Eventually.of_forall fun τ => ?_)
      have hp1 := hp_bd' c τ
      have hdot_le : |dot3 (fun i => a.1 i) (spinVec τ)| ≤ 1 := by
        have h1 := dot3_spinVec_le_one τ (Sph2_normSq3 a)
        have h2 := dot3_spinVec_le_one τ (n := -(fun i => a.1 i)) (by simpa [normSq3, dot3] using Sph2_normSq3 a)
        have hneg : dot3 (-(fun i => a.1 i)) (spinVec τ) = -dot3 (fun i => a.1 i) (spinVec τ) := by
          simp [dot3]; ring
        rw [hneg] at h2
        exact abs_le.mpr ⟨by linarith, h1⟩
      have htr_abs : |(F c * τ.val).trace.re| ≤ 1 := by
        fin_cases c
        · simp only [F, neg_mul, Matrix.trace_neg, Matrix.trace_mul_comm (Svec _) τ.val,
            trace_mul_Svec_eq, Complex.neg_re, Complex.ofReal_re, abs_neg]
          exact hdot_le
        · simp only [F, Matrix.trace_mul_comm (Svec _) τ.val, trace_mul_Svec_eq, Complex.ofReal_re]
          exact hdot_le
      rw [Real.norm_eq_abs, abs_mul, abs_of_nonneg hp1.1]
      nlinarith [abs_nonneg (F c * τ.val).trace.re]
    have hint_rhs : Integrable (fun τ : DensityOperator (Fin 4) =>
        |dot3 (fun i => a.1 i) (spinVec τ)|) μ := by
      have hm : Measurable (fun τ : DensityOperator (Fin 4) => |dot3 (fun i => a.1 i) (spinVec τ)|) := by
        refine continuous_abs.measurable.comp ?_
        unfold dot3
        exact ((measurable_const.mul (measurable_spinVec_coord 0)).add
          (measurable_const.mul (measurable_spinVec_coord 1))).add
          (measurable_const.mul (measurable_spinVec_coord 2))
      refine Integrable.of_bound hm.aestronglyMeasurable 1 (Filter.Eventually.of_forall fun τ => ?_)
      rw [Real.norm_eq_abs, abs_abs]
      have h1 := dot3_spinVec_le_one τ (Sph2_normSq3 a)
      have h2 := dot3_spinVec_le_one τ (n := -(fun i => a.1 i)) (by simpa [normSq3, dot3] using Sph2_normSq3 a)
      have hneg : dot3 (-(fun i => a.1 i)) (spinVec τ) = -dot3 (fun i => a.1 i) (spinVec τ) := by
        simp [dot3]; ring
      rw [hneg] at h2
      exact abs_le.mpr ⟨by linarith, h1⟩
    exact integral_mono hint_lhs hint_rhs hpt
  -- Integrate `hpvm_ineq` over `a : Sph2` w.r.t. `σSph2` and swap integrals!
  have hprod_pvm_int : Integrable (Function.uncurry fun (a : Sph2) (τ : DensityOperator (Fin 4)) =>
      |dot3 (fun i => a.1 i) (spinVec τ)|) (σSph2.prod μ) := by
    have hm : Measurable (fun p : Sph2 × DensityOperator (Fin 4) =>
        |dot3 (fun i => p.1.1 i) (spinVec p.2)|) := by
      refine continuous_abs.measurable.comp ?_
      unfold dot3
      have ha : ∀ k : Fin 3, Measurable (fun p : Sph2 × DensityOperator (Fin 4) => p.1.1 k) :=
        fun k => (measurable_coord_Sph2 k).comp measurable_fst
      have hm_s : ∀ k : Fin 3, Measurable (fun p : Sph2 × DensityOperator (Fin 4) => spinVec p.2 k) :=
        fun k => (measurable_spinVec_coord k).comp measurable_snd
      exact (((ha 0).mul (hm_s 0)).add ((ha 1).mul (hm_s 1))).add ((ha 2).mul (hm_s 2))
    refine Integrable.of_bound hm.aestronglyMeasurable 1 (Filter.Eventually.of_forall fun ⟨a, τ⟩ => ?_)
    dsimp only [Function.uncurry]
    rw [Real.norm_eq_abs, abs_abs]
    have h1 := dot3_spinVec_le_one τ (Sph2_normSq3 a)
    have h2 := dot3_spinVec_le_one τ (n := -(fun i => a.1 i)) (by simpa [normSq3, dot3] using Sph2_normSq3 a)
    have hneg : dot3 (-(fun i => a.1 i)) (spinVec τ) = -dot3 (fun i => a.1 i) (spinVec τ) := by
      simp [dot3]; ring
    rw [hneg] at h2
    exact abs_le.mpr ⟨by linarith, h1⟩
  have havg_ge : (2⁻¹ : ℝ) ≤ ∫ τ, 2⁻¹ * Real.sqrt (normSq3 (spinVec τ)) ∂μ := by
    calc (2⁻¹ : ℝ)
        = ∫ _ : Sph2, (2⁻¹ : ℝ) ∂σSph2 := by simp
      _ ≤ ∫ a : Sph2, (∫ τ, |dot3 (fun i => a.1 i) (spinVec τ)| ∂μ) ∂σSph2 :=
          integral_mono (integrable_const _) hprod_pvm_int.integral_prod_left hpvm_ineq
      _ = ∫ τ, (∫ a : Sph2, |dot3 (fun i => a.1 i) (spinVec τ)| ∂σSph2) ∂μ :=
          MeasureTheory.integral_integral_swap hprod_pvm_int
      _ = ∫ τ, 2⁻¹ * Real.sqrt (normSq3 (spinVec τ)) ∂μ := by
          congr 1; ext τ; exact integral_σSph2_abs_dot3 (spinVec τ)
  have hsqrt_le : ∀ τ : DensityOperator (Fin 4), Real.sqrt (normSq3 (spinVec τ)) ≤ 1 := fun τ => by
    rw [← Real.sqrt_one]
    exact Real.sqrt_le_sqrt (normSq3_spinVec_le_one τ)
  have hsqrt_int : Integrable (fun τ : DensityOperator (Fin 4) =>
      Real.sqrt (normSq3 (spinVec τ))) μ := by
    have hm : Measurable (fun τ : DensityOperator (Fin 4) => Real.sqrt (normSq3 (spinVec τ))) := by
      refine Real.continuous_sqrt.measurable.comp ?_
      unfold normSq3 dot3
      exact (((measurable_spinVec_coord 0).mul (measurable_spinVec_coord 0)).add
        ((measurable_spinVec_coord 1).mul (measurable_spinVec_coord 1))).add
        ((measurable_spinVec_coord 2).mul (measurable_spinVec_coord 2))
    refine Integrable.of_bound hm.aestronglyMeasurable 1 (Filter.Eventually.of_forall fun τ => ?_)
    rw [Real.norm_of_nonneg (Real.sqrt_nonneg _)]
    exact hsqrt_le τ
  have hdiff_zero : ∫ τ, (1 - Real.sqrt (normSq3 (spinVec τ))) ∂μ = 0 := by
    have hge : 0 ≤ ∫ τ, (1 - Real.sqrt (normSq3 (spinVec τ))) ∂μ :=
      integral_nonneg fun τ => sub_nonneg.mpr (hsqrt_le τ)
    rw [integral_sub (integrable_const 1) hsqrt_int, integral_const, probReal_univ, one_smul] at hge ⊢
    rw [integral_const_mul] at havg_ge
    linarith
  have hae_norm1 : ∀ᵐ τ ∂μ, normSq3 (spinVec τ) = 1 := by
    have h0 := (MeasureTheory.integral_eq_zero_iff_of_nonneg_ae
      (Filter.Eventually.of_forall fun τ => sub_nonneg.mpr (hsqrt_le τ))
      ((integrable_const 1).sub hsqrt_int)).mp hdiff_zero
    filter_upwards [h0] with τ hτ
    simp only [Pi.zero_apply] at hτ
    have hs1 : Real.sqrt (normSq3 (spinVec τ)) = 1 := by linarith
    have hsq := congrArg (fun x => x * x) hs1
    simpa [Real.mul_self_sqrt (normSq3_nonneg _)] using hsq
  -- Step 2: Rigidity gives `τ.val = cohMat (spinVec τ)` for `μ`-a.e. `τ`!
  have hae_coh : ∀ᵐ τ ∂μ, normSq3 (spinVec τ) = 1 ∧ τ.val = cohMat (spinVec τ) := by
    filter_upwards [hae_norm1] with τ h1
    exact ⟨h1, eq_cohMat_of_normSq3_spinVec_eq_one τ h1⟩
  -- Step 3: Rotated trine witness averaged over `SO3` gives `1/12 ≤ ∫ trineMax dσSph2 < 1/12`!
  have htrine_ineq : ∀ R : SO3, (12 : ℝ)⁻¹ ≤ ∫ τ, trineWitnessMax R τ ∂μ := by
    intro R
    obtain ⟨p, hp_meas, hp_bd, hp_sum, hp_eq⟩ := hmodel (M_trine R) (Or.inr ⟨R, rfl⟩)
    let p' : Fin 3 → DensityOperator (Fin 4) → ℝ := p
    have hp_meas' : ∀ k : Fin 3, Measurable (p' k) := hp_meas
    have hp_bd' : ∀ k : Fin 3, ∀ τ, 0 ≤ p' k τ ∧ p' k τ ≤ 1 := hp_bd
    have hp_sum' : ∀ τ, ∑ k : Fin 3, p' k τ = 1 := hp_sum
    have hlhs := lhs_witness_eq (fun k i j => (hp_eq k i j).1) (fun k i j => (hp_eq k i j).2) (Ftrine R)
    change ∑ k : Fin 3, (Ftrine R k * assemblage ρ_state.val (M_trine R) k).trace.re =
      ∫ τ, ∑ k : Fin 3, p' k τ * (Ftrine R k * τ.val).trace.re ∂μ at hlhs
    rw [trine_quantum_value R] at hlhs
    rw [hlhs]
    have hpt : ∀ τ : DensityOperator (Fin 4),
        ∑ k : Fin 3, p' k τ * (Ftrine R k * τ.val).trace.re ≤ trineWitnessMax R τ := by
      intro τ
      have hle : ∀ k : Fin 3, (Ftrine R k * τ.val).trace.re ≤ trineWitnessMax R τ := fun k => by
        fin_cases k
        · exact le_max_left _ _
        · exact (le_max_left _ _).trans (le_max_right _ _)
        · exact (le_max_right _ _).trans (le_max_right _ _)
      calc ∑ k : Fin 3, p' k τ * (Ftrine R k * τ.val).trace.re
          ≤ ∑ k : Fin 3, p' k τ * trineWitnessMax R τ :=
            Finset.sum_le_sum fun k _ => mul_le_mul_of_nonneg_left (hle k) (hp_bd' k τ).1
        _ = (∑ k : Fin 3, p' k τ) * trineWitnessMax R τ := (Finset.sum_mul _ _ _).symm
        _ = trineWitnessMax R τ := by rw [hp_sum' τ, one_mul]
    have hint_lhs : Integrable (fun τ : DensityOperator (Fin 4) =>
        ∑ k : Fin 3, p' k τ * (Ftrine R k * τ.val).trace.re) μ := by
      refine integrable_finsetSum Finset.univ fun k _ => ?_
      have hm : Measurable (fun τ : DensityOperator (Fin 4) => p' k τ * (Ftrine R k * τ.val).trace.re) :=
        (hp_meas' k).mul (measurable_Ftrine_trace_re_fixed R k)
      refine Integrable.of_bound hm.aestronglyMeasurable 1000 (Filter.Eventually.of_forall fun τ => ?_)
      rw [Real.norm_eq_abs, abs_mul, abs_of_nonneg (hp_bd' k τ).1]
      nlinarith [(hp_bd' k τ).2, Ftrine_trace_re_bound R k τ, abs_nonneg (Ftrine R k * τ.val).trace.re]
    have hint_rhs : Integrable (fun τ : DensityOperator (Fin 4) => trineWitnessMax R τ) μ := by
      have hm : Measurable (fun τ : DensityOperator (Fin 4) => trineWitnessMax R τ) := by
        unfold trineWitnessMax
        exact (measurable_Ftrine_trace_re_fixed R 0).max
          ((measurable_Ftrine_trace_re_fixed R 1).max (measurable_Ftrine_trace_re_fixed R 2))
      refine Integrable.of_bound hm.aestronglyMeasurable 1000 (Filter.Eventually.of_forall fun τ => ?_)
      rw [Real.norm_eq_abs]
      have h0 := abs_le.mp (Ftrine_trace_re_bound R 0 τ)
      have h1 := abs_le.mp (Ftrine_trace_re_bound R 1 τ)
      have h2 := abs_le.mp (Ftrine_trace_re_bound R 2 τ)
      exact abs_le.mpr ⟨le_max_of_le_left h0.1, max_le h0.2 (max_le h1.2 h2.2)⟩
    exact integral_mono hint_lhs hint_rhs hpt
  -- Average `htrine_ineq` over `R : SO3` w.r.t. `μSO3` and swap integrals!
  have hprod_trine_int : Integrable (Function.uncurry fun (R : SO3) (τ : DensityOperator (Fin 4)) =>
      trineWitnessMax R τ) (μSO3.prod μ) := by
    have hm : Measurable (fun p : SO3 × DensityOperator (Fin 4) => trineWitnessMax p.1 p.2) := by
      unfold trineWitnessMax
      exact (measurable_Ftrine_trace_re 0).max ((measurable_Ftrine_trace_re 1).max (measurable_Ftrine_trace_re 2))
    refine Integrable.of_bound hm.aestronglyMeasurable 1000 (Filter.Eventually.of_forall fun ⟨R, τ⟩ => ?_)
    dsimp only [Function.uncurry]
    rw [Real.norm_eq_abs]
    have h0 := abs_le.mp (Ftrine_trace_re_bound R 0 τ)
    have h1 := abs_le.mp (Ftrine_trace_re_bound R 1 τ)
    have h2 := abs_le.mp (Ftrine_trace_re_bound R 2 τ)
    exact abs_le.mpr ⟨le_max_of_le_left h0.1, max_le h0.2 (max_le h1.2 h2.2)⟩
  have hfinal_le : (12 : ℝ)⁻¹ ≤ ∫ x : Sph2, trineMax x ∂σSph2 := by
    calc (12 : ℝ)⁻¹
        = ∫ _ : SO3, (12 : ℝ)⁻¹ ∂μSO3 := by simp
      _ ≤ ∫ R : SO3, (∫ τ, trineWitnessMax R τ ∂μ) ∂μSO3 :=
          integral_mono (integrable_const _) hprod_trine_int.integral_prod_left htrine_ineq
      _ = ∫ τ, (∫ R : SO3, trineWitnessMax R τ ∂μSO3) ∂μ :=
          MeasureTheory.integral_integral_swap hprod_trine_int
      _ = ∫ _ : DensityOperator (Fin 4), (∫ x : Sph2, trineMax x ∂σSph2) ∂μ := by
          refine MeasureTheory.integral_congr_ae ?_
          filter_upwards [hae_coh] with τ ⟨h1, hcoh⟩
          let n : Sph2 := toSph2 (spinVec τ) h1
          have hrew : ∀ R : SO3, trineWitnessMax R τ = trineMax (actT R n) := fun R => by
            unfold trineWitnessMax trineMax
            rw [hcoh, Ftrine_cohMat_trace_re R 0 h1, Ftrine_cohMat_trace_re R 1 h1,
              Ftrine_cohMat_trace_re R 2 h1]
            rfl
          simp_rw [hrew]
          exact integral_SO3_actT_eq_σSph2 trineMax continuous_trineMax n
      _ = ∫ x : Sph2, trineMax x ∂σSph2 := by simp
  linarith [integral_σSph2_trineMax_lt]

end ConverseSteering

end

end PC001744Proof

open PC001744 in
theorem exists_projective_povm_steering_separation :
    ∃ dA dB : ℕ, 0 < dA ∧ 0 < dB ∧
      ∃ ρ : DensityOperator (Fin dA × Fin dB),
        HasNonmaximallyMixedMarginal ρ.val ∧
        HasLocalHiddenStateModel ρ.val { M | M.IsProjective } ∧
        ∃ settings : Set (Measurement dA), ¬ HasLocalHiddenStateModel ρ.val settings :=
  ⟨2, 4, by decide, by decide, PC001744Proof.ρ_state,
    PC001744Proof.ρ_state_nonmax_marginal,
    PC001744Proof.ρ_state_has_projective_LHS,
    PC001744Proof.steeringSettings,
    PC001744Proof.ρ_state_not_steering_LHS⟩
