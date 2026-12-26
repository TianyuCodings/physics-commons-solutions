import Mathlib

open scoped BigOperators ComplexOrder Kronecker Matrix Topology

namespace PC001423

noncomputable section

/-- Computational basis of a register and operators on that basis. -/
abbrev Bits (n : ℕ) := Fin n → Fin 2
abbrev Operator (n : ℕ) := Matrix (Bits n) (Bits n) ℂ

def State (n : ℕ) := {ρ : Operator n // ρ.PosSemidef ∧ ρ.trace = 1}

/-- A positive trace-one idempotent has rank one. -/
def IsPure {n : ℕ} (ρ : State n) : Prop := ρ.val * ρ.val = ρ.val

def tensor {left right : ℕ} (a : Operator left) (b : Operator right) :
    Operator (left + right) :=
  (a ⊗ₖ b).reindex (Fin.appendEquiv left right) (Fin.appendEquiv left right)

def partialTraceRight {left right : ℕ} (a : Operator (left + right)) : Operator left :=
  Matrix.of fun i j => ∑ z : Bits right, a (Fin.append i z) (Fin.append j z)

def tensorPower {n : ℕ} (a : Operator n) : (copies : ℕ) → Operator (n * copies)
  | 0 => 1
  | copies + 1 => tensor (tensorPower a copies) a

/-- Labels 0, 1, 2, 3 denote I, X, Y, Z, respectively. -/
def pauliFactor : Fin 4 → Matrix (Fin 2) (Fin 2) ℂ :=
  ![1, !![0, 1; 1, 0], !![0, -Complex.I; Complex.I, 0], !![1, 0; 0, -1]]

def pauliString {n : ℕ} (labels : Fin n → Fin 4) : Operator n :=
  Matrix.of fun i j => ∏ k : Fin n, pauliFactor (labels k) (i k) (j k)

def IsSignedPauli {n : ℕ} (p : Operator n) : Prop :=
  ∃ labels : Fin n → Fin 4, p = pauliString labels ∨ p = -pauliString labels

/-- Normalizing the Hermitian signed Paulis is equivalent to normalizing the Pauli group. -/
def IsClifford {n : ℕ} (u : Operator n) : Prop :=
  u ∈ unitary (Operator n) ∧
    ∀ p : Operator n, IsSignedPauli p ↔ IsSignedPauli (u * p * uᴴ)

def zeroProjector (n : ℕ) : Operator n := Matrix.single 0 0 1

def stabilizerPolytope (n : ℕ) : Set (Operator n) :=
  convexHull ℝ {ρ | ∃ u : Operator n, IsClifford u ∧ ρ = u * zeroProjector n * uᴴ}

def IsPureNonstabilizer {n : ℕ} (ρ : State n) : Prop :=
  IsPure ρ ∧ ρ.val ∉ stabilizerPolytope n

/-- A finite adaptive circuit with a fixed output register and a finite classical record.
Distinct leaves may emit the same record when their internal measurement outcomes are discarded. -/
inductive Protocol (records out : ℕ) : ℕ → Type
  | finish (label : Fin records) : Protocol records out out
  | clifford {n : ℕ} (u : Operator n) (hu : IsClifford u)
      (next : Protocol records out n) : Protocol records out n
  | prepare {n ancillas : ℕ} (a : State ancillas) (ha : a.val ∈ stabilizerPolytope ancillas)
      (next : Protocol records out (n + ancillas)) : Protocol records out n
  | discard {n discarded : ℕ} (next : Protocol records out n) :
      Protocol records out (n + discarded)
  | measure {n : ℕ} (p : Operator n) (hp : IsSignedPauli p)
      (plus minus : Protocol records out n) : Protocol records out n

/-- Unnormalized output on the requested recorded branch, summed over leaves with that label. -/
def Protocol.branch {records out : ℕ} :
    {n : ℕ} → Protocol records out n → Operator n → Fin records → Operator out
  | _, .finish label, a, record => if label = record then a else 0
  | _, .clifford u _ next, a, record => next.branch (u * a * uᴴ) record
  | _, .prepare ancilla _ next, a, record => next.branch (tensor a ancilla.val) record
  | _, .discard next, a, record => next.branch (partialTraceRight a) record
  | _, .measure p _ plus minus, a, record =>
      let projPlus := (1 / 2 : ℂ) • (1 + p)
      let projMinus := (1 / 2 : ℂ) • (1 - p)
      plus.branch (projPlus * a * projPlus) record +
        minus.branch (projMinus * a * projMinus) record

def branchProbability {n : ℕ} (a : Operator n) : ℝ := a.trace.re

/-- The fidelity ceiling is uniform over copy counts, circuits, and nonzero branches,
but may depend on the pure target. The overlap inequality is multiplied by the branch probability. -/
def IsAsymptoticallyBound {n : ℕ} (ρ : State n) : Prop :=
  2 ≤ n ∧ ¬ IsPure ρ ∧ ρ.val ∉ stabilizerPolytope n ∧
    ∀ target : State 1, IsPureNonstabilizer target →
      ∃ upper : ℝ, upper < 1 ∧
        ∀ (copies records : ℕ) (protocol : Protocol records 1 (n * copies))
          (label : Fin records),
          let a := protocol.branch (tensorPower ρ.val copies) label
          0 < branchProbability a → (target.val * a).trace.re ≤ upper * branchProbability a

def ReturnsExactly {k : ℕ} (η : State k) (a : Operator (1 + k)) : Prop :=
  0 < branchProbability a →
    ∃ σ : State 1, a = branchProbability a • tensor σ.val η.val

/-- One fixed catalyst is used at all copy counts. The sequence starts at one copy. -/
def CatalyticallyDistills {n k : ℕ} (ρ : State n) (η : State k) (target : State 1) : Prop :=
  ∃ σ : ℕ → State 1,
    Filter.Tendsto (fun i => (σ i).val) Filter.atTop (𝓝 target.val) ∧
    ∀ i : ℕ, ∃ (records : ℕ) (protocol : Protocol records (1 + k) (n * (i + 1) + k))
        (success : Fin records),
      let input := tensor (tensorPower ρ.val (i + 1)) η.val
      let output := protocol.branch input success
      0 < branchProbability output ∧
        output = branchProbability output • tensor (σ i).val η.val ∧
        ∀ label : Fin records, ReturnsExactly η (protocol.branch input label)

/-! ## Proof helpers -/

namespace Internal

/-! ### Section 1: Casting, tensor products, partial traces, and tensor powers -/

def castOp {n₁ n₂ : ℕ} (h : n₁ = n₂) (a : Operator n₁) : Operator n₂ :=
  h ▸ a

@[simp] lemma castOp_rfl {n : ℕ} (a : Operator n) : castOp rfl a = a := rfl

lemma castOp_trans {n₁ n₂ n₃ : ℕ} (h₁ : n₁ = n₂) (h₂ : n₂ = n₃) (a : Operator n₁) :
    castOp h₂ (castOp h₁ a) = castOp (h₁.trans h₂) a := by
  subst h₁; subst h₂; rfl

@[simp] lemma castOp_symm_castOp {n₁ n₂ : ℕ} (h : n₁ = n₂) (a : Operator n₁) :
    castOp h.symm (castOp h a) = a := by
  subst h; rfl

@[simp] lemma castOp_castOp_symm {n₁ n₂ : ℕ} (h : n₁ = n₂) (a : Operator n₂) :
    castOp h (castOp h.symm a) = a := by
  subst h; rfl

lemma castOp_apply {n₁ n₂ : ℕ} (h : n₁ = n₂) (a : Operator n₁) (i j : Bits n₂) :
    castOp h a i j = a (i ∘ finCongr h) (j ∘ finCongr h) := by
  subst h; rfl

lemma castOp_trace {n₁ n₂ : ℕ} (h : n₁ = n₂) (a : Operator n₁) :
    (castOp h a).trace = a.trace := by
  subst h; rfl

lemma fin_appendEquiv_symm_apply {m n : ℕ} (x : Bits (m + n)) :
    (Fin.appendEquiv m n).symm x = (x ∘ Fin.castAdd n, x ∘ Fin.natAdd m) := by
  apply (Fin.appendEquiv m n).injective
  rw [Equiv.apply_symm_apply]
  funext i
  refine Fin.addCases (fun a => ?_) (fun b => ?_) i
  · simp [Fin.appendEquiv]
  · simp [Fin.appendEquiv]

lemma tensor_apply {left right : ℕ} (a : Operator left) (b : Operator right)
    (i j : Bits (left + right)) :
    tensor a b i j =
      a (i ∘ Fin.castAdd right) (j ∘ Fin.castAdd right) *
        b (i ∘ Fin.natAdd left) (j ∘ Fin.natAdd left) := by
  simp only [tensor, Matrix.reindex_apply, Matrix.submatrix_apply, fin_appendEquiv_symm_apply,
    Matrix.kronecker_apply]

lemma tensor_apply_append {left right : ℕ} (a : Operator left) (b : Operator right)
    (i₁ j₁ : Bits left) (i₂ j₂ : Bits right) :
    tensor a b (Fin.append i₁ i₂) (Fin.append j₁ j₂) = a i₁ j₁ * b i₂ j₂ := by
  simp [tensor_apply, Function.comp_def]

@[simp] lemma tensor_zero_left {left right : ℕ} (b : Operator right) :
    tensor (0 : Operator left) b = 0 := by
  ext i j; simp [tensor_apply]

@[simp] lemma tensor_zero_right {left right : ℕ} (a : Operator left) :
    tensor a (0 : Operator right) = 0 := by
  ext i j; simp [tensor_apply]

lemma tensor_add_left {left right : ℕ} (a₁ a₂ : Operator left) (b : Operator right) :
    tensor (a₁ + a₂) b = tensor a₁ b + tensor a₂ b := by
  ext i j; simp [tensor_apply, add_mul]

lemma tensor_add_right {left right : ℕ} (a : Operator left) (b₁ b₂ : Operator right) :
    tensor a (b₁ + b₂) = tensor a b₁ + tensor a b₂ := by
  ext i j; simp [tensor_apply, mul_add]

lemma tensor_sub_right {left right : ℕ} (a : Operator left) (b₁ b₂ : Operator right) :
    tensor a (b₁ - b₂) = tensor a b₁ - tensor a b₂ := by
  ext i j; simp [tensor_apply, mul_sub]

lemma tensor_smul_left {left right : ℕ} (c : ℂ) (a : Operator left) (b : Operator right) :
    tensor (c • a) b = c • tensor a b := by
  ext i j; simp [tensor_apply, mul_assoc]

lemma tensor_smul_right {left right : ℕ} (c : ℂ) (a : Operator left) (b : Operator right) :
    tensor a (c • b) = c • tensor a b := by
  ext i j; simp [tensor_apply]; ring

lemma tensor_real_smul_right {left right : ℕ} (r : ℝ) (a : Operator left) (b : Operator right) :
    tensor a (r • b) = r • tensor a b := by
  ext i j; simp [tensor_apply, Complex.real_smul]; ring

lemma tensor_one {left right : ℕ} :
    tensor (1 : Operator left) (1 : Operator right) = 1 := by
  ext i j
  rw [tensor_apply]
  by_cases hij : i = j
  · subst hij; simp
  · have hne : ¬ (i ∘ Fin.castAdd right = j ∘ Fin.castAdd right ∧
        i ∘ Fin.natAdd left = j ∘ Fin.natAdd left) := by
      rintro ⟨h1, h2⟩
      apply hij
      funext k
      refine Fin.addCases (fun a => ?_) (fun b => ?_) k
      · exact congrFun h1 a
      · exact congrFun h2 b
    simp only [Matrix.one_apply, hij, ↓reduceIte]
    by_cases h1 : i ∘ Fin.castAdd right = j ∘ Fin.castAdd right
    · have h2 : i ∘ Fin.natAdd left ≠ j ∘ Fin.natAdd left := fun h2 => hne ⟨h1, h2⟩
      simp [h1, h2]
    · simp [h1]

lemma tensor_mul {left right : ℕ} (a₁ a₂ : Operator left) (b₁ b₂ : Operator right) :
    tensor a₁ b₁ * tensor a₂ b₂ = tensor (a₁ * a₂) (b₁ * b₂) := by
  unfold tensor
  simp only [Matrix.reindex_apply]
  rw [Matrix.submatrix_mul_equiv, Matrix.mul_kronecker_mul]

lemma tensor_conjTranspose {left right : ℕ} (a : Operator left) (b : Operator right) :
    (tensor a b)ᴴ = tensor aᴴ bᴴ := by
  ext i j
  simp [Matrix.conjTranspose_apply, tensor_apply]

lemma tensor_trace {left right : ℕ} (a : Operator left) (b : Operator right) :
    (tensor a b).trace = a.trace * b.trace := by
  rw [← Matrix.trace_kronecker]
  simp only [tensor, Matrix.trace, Matrix.diag, Matrix.reindex_apply, Matrix.submatrix_apply]
  exact Fintype.sum_equiv (Fin.appendEquiv left right).symm _ _ (fun _ => rfl)

lemma tensor_posSemidef {left right : ℕ} {a : Operator left} {b : Operator right}
    (ha : a.PosSemidef) (hb : b.PosSemidef) : (tensor a b).PosSemidef := by
  unfold tensor
  rw [Matrix.reindex_apply]
  exact (Matrix.posSemidef_submatrix_equiv (Fin.appendEquiv left right).symm).mpr (ha.kronecker hb)

lemma tensor_assoc {a b c : ℕ} (x : Operator a) (y : Operator b) (z : Operator c) :
    castOp (Nat.add_assoc a b c) (tensor (tensor x y) z) = tensor x (tensor y z) := by
  ext i j
  rw [castOp_apply, tensor_apply, tensor_apply, tensor_apply, tensor_apply]
  have h1 : ∀ u : Bits (a + (b + c)),
      ((u ∘ finCongr (Nat.add_assoc a b c)) ∘ Fin.castAdd c) ∘ Fin.castAdd b =
        u ∘ Fin.castAdd (b + c) := by
    intro u; funext k; exact congrArg u (Fin.ext (by simp))
  have h2 : ∀ u : Bits (a + (b + c)),
      ((u ∘ finCongr (Nat.add_assoc a b c)) ∘ Fin.castAdd c) ∘ Fin.natAdd a =
        (u ∘ Fin.natAdd a) ∘ Fin.castAdd c := by
    intro u; funext k; exact congrArg u (Fin.ext (by simp))
  have h3 : ∀ u : Bits (a + (b + c)),
      (u ∘ finCongr (Nat.add_assoc a b c)) ∘ Fin.natAdd (a + b) =
        (u ∘ Fin.natAdd a) ∘ Fin.natAdd b := by
    intro u; funext k; exact congrArg u (Fin.ext (by simp [Nat.add_assoc]))
  rw [h1 i, h1 j, h2 i, h2 j, h3 i, h3 j, mul_assoc]

lemma tensor_one_zero_right {a : ℕ} (x : Operator a) :
    castOp (Nat.add_zero a) (tensor x (1 : Operator 0)) = x := by
  ext i j
  rw [castOp_apply, tensor_apply]
  have h0 : (i ∘ finCongr (Nat.add_zero a)) ∘ Fin.natAdd a =
      (j ∘ finCongr (Nat.add_zero a)) ∘ Fin.natAdd a := Subsingleton.elim _ _
  have h1 : ∀ u : Bits a, (u ∘ finCongr (Nat.add_zero a)) ∘ Fin.castAdd 0 = u := by
    intro u; funext k; exact congrArg u (Fin.ext (by simp))
  rw [h0, h1 i, h1 j, Matrix.one_apply_eq, mul_one]

lemma tensor_one_zero_left {a : ℕ} (x : Operator a) :
    castOp (Nat.zero_add a) (tensor (1 : Operator 0) x) = x := by
  ext i j
  rw [castOp_apply, tensor_apply]
  have h0 : (i ∘ finCongr (Nat.zero_add a)) ∘ Fin.castAdd a =
      (j ∘ finCongr (Nat.zero_add a)) ∘ Fin.castAdd a := Subsingleton.elim _ _
  have h1 : ∀ u : Bits a, (u ∘ finCongr (Nat.zero_add a)) ∘ Fin.natAdd 0 = u := by
    intro u; funext k; exact congrArg u (Fin.ext (by simp))
  rw [h0, h1 i, h1 j, Matrix.one_apply_eq, one_mul]

lemma tensor_castOp_left {a₁ a₂ b : ℕ} (h : a₁ = a₂) (x : Operator a₁) (y : Operator b) :
    tensor (castOp h x) y = castOp (congrArg (· + b) h) (tensor x y) := by
  subst h; rfl

@[simp] lemma partialTraceRight_zero {left right : ℕ} :
    partialTraceRight (0 : Operator (left + right)) = 0 := by
  ext i j; simp [partialTraceRight]

lemma partialTraceRight_add {left right : ℕ} (a b : Operator (left + right)) :
    partialTraceRight (a + b) = partialTraceRight a + partialTraceRight b := by
  ext i j; simp [partialTraceRight, Finset.sum_add_distrib]

lemma partialTraceRight_smul {left right : ℕ} (c : ℂ) (a : Operator (left + right)) :
    partialTraceRight (c • a) = c • partialTraceRight a := by
  ext i j; simp [partialTraceRight, Finset.mul_sum]

lemma partialTraceRight_trace {left right : ℕ} (a : Operator (left + right)) :
    (partialTraceRight a).trace = a.trace := by
  simp only [Matrix.trace, Matrix.diag, partialTraceRight, Matrix.of_apply]
  rw [← Fintype.sum_prod_type']
  exact Fintype.sum_equiv (Fin.appendEquiv left right) _ _ (fun _ => rfl)

lemma partialTraceRight_tensor {left right : ℕ} (a : Operator left) (b : Operator right) :
    partialTraceRight (tensor a b) = b.trace • a := by
  ext i j
  simp only [partialTraceRight, Matrix.of_apply, tensor_apply_append, Matrix.smul_apply,
    smul_eq_mul, Matrix.trace, Matrix.diag, Finset.sum_mul]
  exact Finset.sum_congr rfl fun _ _ => mul_comm _ _

lemma partialTraceRight_tensor_left {s left right : ℕ}
    (a : Operator s) (b : Operator (left + right)) :
    partialTraceRight (castOp (Nat.add_assoc s left right).symm (tensor a b)) =
      tensor a (partialTraceRight b) := by
  ext i j
  simp only [partialTraceRight, Matrix.of_apply, castOp_apply, tensor_apply, Finset.mul_sum]
  refine Finset.sum_congr rfl fun z _ => ?_
  have h1 : ∀ u : Bits (s + left),
      (Fin.append u z ∘ finCongr (Nat.add_assoc s left right).symm) ∘ Fin.castAdd (left + right) =
        u ∘ Fin.castAdd left := by
    intro u; funext k
    simp only [Function.comp_apply]
    have hk : finCongr (Nat.add_assoc s left right).symm (Fin.castAdd (left + right) k) =
        Fin.castAdd right (Fin.castAdd left k) := Fin.ext (by simp)
    rw [hk, Fin.append_left]
  have h2 : ∀ u : Bits (s + left),
      (Fin.append u z ∘ finCongr (Nat.add_assoc s left right).symm) ∘ Fin.natAdd s =
        Fin.append (u ∘ Fin.natAdd s) z := by
    intro u; funext k
    refine Fin.addCases (fun c => ?_) (fun d => ?_) k
    · simp only [Function.comp_apply]
      have hk : finCongr (Nat.add_assoc s left right).symm (Fin.natAdd s (Fin.castAdd right c)) =
          Fin.castAdd right (Fin.natAdd s c) := Fin.ext (by simp)
      rw [hk, Fin.append_left, Fin.append_left]
      rfl
    · simp only [Function.comp_apply]
      have hk : finCongr (Nat.add_assoc s left right).symm (Fin.natAdd s (Fin.natAdd left d)) =
          Fin.natAdd (s + left) d := Fin.ext (by simp [Nat.add_assoc])
      rw [hk, Fin.append_right, Fin.append_right]
  rw [h1 i, h1 j, h2 i, h2 j]

lemma partialTraceRight_posSemidef {left right : ℕ} {a : Operator (left + right)}
    (ha : a.PosSemidef) : (partialTraceRight a).PosSemidef := by
  refine Matrix.PosSemidef.of_dotProduct_mulVec_nonneg ?_ ?_
  · ext i j
    simp only [Matrix.conjTranspose_apply, partialTraceRight, Matrix.of_apply, star_sum]
    refine Finset.sum_congr rfl fun z _ => ?_
    have := congrFun (congrFun ha.isHermitian.eq (Fin.append i z)) (Fin.append j z)
    simpa [Matrix.conjTranspose_apply] using this
  · intro x
    let extVec : Bits right → Bits (left + right) → ℂ := fun z w =>
      if w ∘ Fin.natAdd left = z then x (w ∘ Fin.castAdd right) else 0
    have hext : ∀ (z : Bits right) (i : Bits left) (z' : Bits right),
        extVec z (Fin.append i z') = if z' = z then x i else 0 := by
      intro z i z'
      simp only [extVec]
      have hnat : Fin.append i z' ∘ Fin.natAdd left = z' := by funext k; simp
      have hcast : Fin.append i z' ∘ Fin.castAdd right = i := by funext k; simp
      simp [hnat, hcast]
    have hterm : ∀ z : Bits right,
        star (extVec z) ⬝ᵥ a.mulVec (extVec z) =
          ∑ i : Bits left, ∑ j : Bits left,
            star (x i) * (a (Fin.append i z) (Fin.append j z) * x j) := by
      intro z
      simp only [dotProduct, Matrix.mulVec, Pi.star_apply, Finset.mul_sum]
      rw [← Fintype.sum_equiv (Fin.appendEquiv left right) _ _ (fun _ => rfl),
        Fintype.sum_prod_type]
      refine Finset.sum_congr rfl fun i _ => ?_
      have hinner : ∀ z' : Bits right,
          (∑ v : Bits (left + right),
            star (extVec z (Fin.append i z')) * (a (Fin.append i z') v * extVec z v)) =
          if z' = z then
            ∑ j : Bits left, star (x i) * (a (Fin.append i z) (Fin.append j z) * x j)
          else 0 := by
        intro z'
        by_cases hz : z' = z
        · subst z'
          simp only [↓reduceIte]
          rw [← Fintype.sum_equiv (Fin.appendEquiv left right) _ _ (fun _ => rfl),
            Fintype.sum_prod_type]
          refine Finset.sum_congr rfl fun j _ => ?_
          simp only [Fin.appendEquiv, Equiv.coe_fn_mk, hext, ↓reduceIte]
          rw [Finset.sum_eq_single z]
          · simp
          · intro b _ hb; simp [hb]
          · intro h; exact absurd (Finset.mem_univ z) h
        · simp only [hz, ↓reduceIte]
          exact Finset.sum_eq_zero fun v _ => by simp [hext, hz]
      simp only [Fin.appendEquiv, Equiv.coe_fn_mk, hinner]
      simp
    have hsum : star x ⬝ᵥ (partialTraceRight a).mulVec x =
        ∑ z : Bits right, star (extVec z) ⬝ᵥ a.mulVec (extVec z) := by
      rw [Finset.sum_congr rfl fun z _ => hterm z]
      simp only [dotProduct, Matrix.mulVec, partialTraceRight, Matrix.of_apply,
        Pi.star_apply, Finset.sum_mul, Finset.mul_sum]
      trans ∑ i : Bits left, ∑ z : Bits right, ∑ j : Bits left,
          star (x i) * (a (Fin.append i z) (Fin.append j z) * x j)
      · refine Finset.sum_congr rfl fun i _ => ?_
        rw [Finset.sum_comm]
      · rw [Finset.sum_comm]
    rw [hsum]
    exact Finset.sum_nonneg fun z _ => ha.dotProduct_mulVec_nonneg (extVec z)

def partialTraceLeft {left right : ℕ} (a : Operator (left + right)) : Operator right :=
  Matrix.of fun i j => ∑ z : Bits left, a (Fin.append z i) (Fin.append z j)

lemma partialTraceLeft_trace {left right : ℕ} (a : Operator (left + right)) :
    (partialTraceLeft a).trace = a.trace := by
  simp only [Matrix.trace, Matrix.diag, partialTraceLeft, Matrix.of_apply]
  rw [Finset.sum_comm, ← Fintype.sum_prod_type']
  exact Fintype.sum_equiv (Fin.appendEquiv left right) _ _ (fun _ => rfl)

lemma partialTraceLeft_tensor {left right : ℕ} (a : Operator left) (b : Operator right) :
    partialTraceLeft (tensor a b) = a.trace • b := by
  ext i j
  simp only [partialTraceLeft, Matrix.of_apply, tensor_apply_append, Matrix.smul_apply,
    smul_eq_mul, Matrix.trace, Matrix.diag, Finset.sum_mul]

lemma partialTraceLeft_real_smul {left right : ℕ} (r : ℝ) (a : Operator (left + right)) :
    partialTraceLeft (r • a) = r • partialTraceLeft a := by
  ext i j
  simp [partialTraceLeft, Complex.real_smul, Finset.mul_sum]

lemma trace_tensor_one_right_mul {left right : ℕ}
    (p : Operator left) (a : Operator (left + right)) :
    (tensor p (1 : Operator right) * a).trace = (p * partialTraceRight a).trace := by
  simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply]
  rw [← Fintype.sum_equiv (Fin.appendEquiv left right) _ _ (fun _ => rfl)]
  rw [Fintype.sum_prod_type]
  refine Finset.sum_congr rfl fun i₁ _ => ?_
  have hinner : ∀ i₂ : Bits right,
      (∑ x : Bits (left + right),
        tensor p (1 : Operator right) (Fin.append i₁ i₂) x * a x (Fin.append i₁ i₂)) =
      ∑ j₁ : Bits left, p i₁ j₁ * a (Fin.append j₁ i₂) (Fin.append i₁ i₂) := by
    intro i₂
    rw [← Fintype.sum_equiv (Fin.appendEquiv left right) _ _ (fun _ => rfl)]
    rw [Fintype.sum_prod_type]
    refine Finset.sum_congr rfl fun j₁ _ => ?_
    simp only [Fin.appendEquiv, Equiv.coe_fn_mk, tensor_apply_append, Matrix.one_apply]
    rw [Finset.sum_eq_single i₂]
    · simp
    · intro j₂ _ hj; simp [Ne.symm hj]
    · intro h; exact absurd (Finset.mem_univ i₂) h
  simp only [Fin.appendEquiv, Equiv.coe_fn_mk, hinner, partialTraceRight, Matrix.of_apply,
    Finset.mul_sum]
  rw [Finset.sum_comm]

lemma tensorPower_posSemidef {n : ℕ} {a : Operator n} (ha : a.PosSemidef) :
    ∀ copies : ℕ, (tensorPower a copies).PosSemidef
  | 0 => Matrix.PosSemidef.one
  | copies + 1 => tensor_posSemidef (tensorPower_posSemidef ha copies) ha

lemma tensorPower_trace {n : ℕ} (a : Operator n) :
    ∀ copies : ℕ, (tensorPower a copies).trace = a.trace ^ copies
  | 0 => by
      simp [tensorPower, Matrix.trace_one]
  | copies + 1 => by
      change (tensor (tensorPower a copies) a).trace = a.trace ^ (copies + 1)
      rw [tensor_trace, tensorPower_trace a copies, pow_succ]

lemma tensorPower_congr {n c₁ c₂ : ℕ} (a : Operator n) (h : c₁ = c₂) :
    castOp (congrArg (n * ·) h) (tensorPower a c₁) = tensorPower a c₂ := by
  subst h; rfl

lemma tensorPower_add {n : ℕ} (a : Operator n) (c : ℕ) :
    ∀ d : ℕ, castOp (Nat.mul_add n c d) (tensorPower a (c + d)) =
      tensor (tensorPower a c) (tensorPower a d)
  | 0 => by
      have h0 : castOp (Nat.add_zero (n * c)) (tensor (tensorPower a c) (1 : Operator 0)) =
          tensorPower a c := tensor_one_zero_right (tensorPower a c)
      have h1 := congrArg (castOp (Nat.add_zero (n * c)).symm) h0
      rw [castOp_symm_castOp] at h1
      exact h1.symm
  | d + 1 => by
      have ih := tensorPower_add a c d
      change castOp (Nat.mul_add n c (d + 1)) (tensor (tensorPower a (c + d)) a) =
        tensor (tensorPower a c) (tensor (tensorPower a d) a)
      rw [← tensor_assoc]
      rw [← ih, tensor_castOp_left, castOp_trans]

/-! ### Section 2: PosSemidef helper lemmas -/

lemma ofReal_nonneg_complex {r : ℝ} (hr : 0 ≤ r) : (0 : ℂ) ≤ (r : ℂ) :=
  Complex.nonneg_iff.mpr ⟨by simp [hr], by simp⟩

lemma posSemidef_trace_im_eq_zero {n : ℕ} {a : Operator n} (ha : a.PosSemidef) :
    a.trace.im = 0 :=
  (Complex.nonneg_iff.mp ha.trace_nonneg).2.symm

lemma posSemidef_trace_re_nonneg {n : ℕ} {a : Operator n} (ha : a.PosSemidef) :
    0 ≤ a.trace.re :=
  (Complex.nonneg_iff.mp ha.trace_nonneg).1

lemma posSemidef_eq_zero_of_trace_re_eq_zero {n : ℕ} {a : Operator n}
    (ha : a.PosSemidef) (htr : a.trace.re = 0) : a = 0 := by
  rw [← ha.trace_eq_zero_iff]
  exact Complex.ext htr (posSemidef_trace_im_eq_zero ha)

lemma posSemidef_one_sub {n : ℕ} {a : Operator n} (ha : a.PosSemidef) (htr : a.trace = 1) :
    (1 - a).PosSemidef := by
  have hH := ha.isHermitian
  let U : Operator n := hH.eigenvectorUnitary
  have hspec : a = U * Matrix.diagonal (Complex.ofReal ∘ hH.eigenvalues) * Uᴴ := by
    simpa [U, Matrix.star_eq_conjTranspose] using hH.spectral_theorem
  have hU : U * Uᴴ = 1 := by
    simpa [U, Matrix.star_eq_conjTranspose] using Unitary.coe_mul_star_self hH.eigenvectorUnitary
  have hsum : ∑ i : Bits n, hH.eigenvalues i = 1 := by
    have htr' := hH.trace_eq_sum_eigenvalues
    rw [htr] at htr'
    have hre := congrArg Complex.re htr'
    simpa using hre.symm
  have hle : ∀ i : Bits n, hH.eigenvalues i ≤ 1 := by
    intro i
    rw [← hsum]
    exact Finset.single_le_sum (f := hH.eigenvalues) (fun j _ => ha.eigenvalues_nonneg j)
      (Finset.mem_univ i)
  have hdiag : (Matrix.diagonal (fun i : Bits n => ((1 - hH.eigenvalues i : ℝ) : ℂ))).PosSemidef := by
    apply Matrix.PosSemidef.diagonal
    intro i
    exact ofReal_nonneg_complex (sub_nonneg.mpr (hle i))
  have h1sub : (1 : Operator n) - a =
      U * Matrix.diagonal (fun i : Bits n => ((1 - hH.eigenvalues i : ℝ) : ℂ)) * Uᴴ := by
    have h1 : (1 : Operator n) = U * Matrix.diagonal (fun _ : Bits n => (1 : ℂ)) * Uᴴ := by
      simp [hU]
    calc
      (1 : Operator n) - a
        = U * Matrix.diagonal (fun _ : Bits n => (1 : ℂ)) * Uᴴ -
            U * Matrix.diagonal (Complex.ofReal ∘ hH.eigenvalues) * Uᴴ := by
          rw [← h1, ← hspec]
      _ = U * (Matrix.diagonal (fun _ : Bits n => (1 : ℂ)) -
            Matrix.diagonal (Complex.ofReal ∘ hH.eigenvalues)) * Uᴴ := by
          rw [← Matrix.sub_mul, ← Matrix.mul_sub]
      _ = U * Matrix.diagonal (fun i : Bits n => ((1 - hH.eigenvalues i : ℝ) : ℂ)) * Uᴴ := by
          congr 2
          ext i j
          by_cases hij : i = j <;> simp [hij]
  rw [h1sub]
  exact hdiag.mul_mul_conjTranspose_same U

lemma posSemidef_trace_mul_nonneg {n : ℕ} {a b : Operator n}
    (ha : a.PosSemidef) (hb : b.PosSemidef) :
    0 ≤ (a * b).trace.re ∧ (a * b).trace.im = 0 := by
  have hH := ha.isHermitian
  let U : Operator n := hH.eigenvectorUnitary
  let D : Operator n := Matrix.diagonal (fun i : Bits n => (Real.sqrt (hH.eigenvalues i) : ℂ))
  let C : Operator n := U * D
  have hDD : D * Dᴴ = Matrix.diagonal (Complex.ofReal ∘ hH.eigenvalues) := by
    ext i j
    by_cases hij : i = j
    · subst hij
      simp only [D, Matrix.mul_diagonal, Matrix.diagonal_conjTranspose, Matrix.diagonal_apply_eq,
        Function.comp_apply, Pi.star_apply, Complex.star_def, Complex.conj_ofReal]
      exact_mod_cast Real.mul_self_sqrt (ha.eigenvalues_nonneg i)
    · simp [D, hij]
  have hCC : C * Cᴴ = a := by
    have hspec : a = U * Matrix.diagonal (Complex.ofReal ∘ hH.eigenvalues) * Uᴴ := by
      simpa [U, Matrix.star_eq_conjTranspose] using hH.spectral_theorem
    calc
      C * Cᴴ = U * D * (Dᴴ * Uᴴ) := by simp [C, Matrix.conjTranspose_mul]
      _ = U * (D * Dᴴ) * Uᴴ := by simp [Matrix.mul_assoc]
      _ = a := by rw [hDD, ← hspec]
  have htr : (a * b).trace = (Cᴴ * b * C).trace := by
    rw [← hCC, Matrix.mul_assoc, Matrix.trace_mul_comm C, Matrix.mul_assoc]
  rw [htr]
  have hpos : (Cᴴ * b * C).PosSemidef := hb.conjTranspose_mul_mul_same C
  exact ⟨posSemidef_trace_re_nonneg hpos, posSemidef_trace_im_eq_zero hpos⟩

lemma posSemidef_trace_mul_le {n : ℕ} {a b : Operator n}
    (h1a : (1 - a).PosSemidef) (hb : b.PosSemidef) :
    (a * b).trace.re ≤ b.trace.re := by
  have h := (posSemidef_trace_mul_nonneg h1a hb).1
  rw [sub_mul, one_mul, Matrix.trace_sub, Complex.sub_re] at h
  linarith

/-! ### Section 3: Pauli algebra, Cliffords, wire permutations, and maximally mixed states -/

lemma pauliFactor_zero : pauliFactor 0 = 1 := rfl

lemma pauliFactor_hermitian (a : Fin 4) : (pauliFactor a)ᴴ = pauliFactor a := by
  fin_cases a <;> ext i j <;> fin_cases i <;> fin_cases j <;> simp [pauliFactor]

lemma pauliFactor_mul_self (a : Fin 4) : pauliFactor a * pauliFactor a = 1 := by
  fin_cases a <;> ext i j <;> fin_cases i <;> fin_cases j <;> simp [pauliFactor, Matrix.mul_apply]

def pauliCommSign (a b : Fin 4) : ℂ :=
  if a = 0 ∨ b = 0 ∨ a = b then 1 else -1

lemma pauliCommSign_eq_one_or_neg_one (a b : Fin 4) :
    pauliCommSign a b = 1 ∨ pauliCommSign a b = -1 := by
  unfold pauliCommSign; split_ifs <;> simp

lemma pauliFactor_conj (a b : Fin 4) :
    pauliFactor a * pauliFactor b * pauliFactor a = pauliCommSign a b • pauliFactor b := by
  fin_cases a <;> fin_cases b <;>
    ext i j <;> fin_cases i <;> fin_cases j <;>
    simp [pauliFactor, pauliCommSign, Matrix.mul_apply, Fin.sum_univ_two]

lemma pauliString_hermitian {n : ℕ} (labels : Fin n → Fin 4) :
    (pauliString labels)ᴴ = pauliString labels := by
  ext i j
  simp only [Matrix.conjTranspose_apply, pauliString, Matrix.of_apply, star_prod]
  refine Finset.prod_congr rfl fun k _ => ?_
  have := congrFun (congrFun (pauliFactor_hermitian (labels k)) (i k)) (j k)
  simpa [Matrix.conjTranspose_apply] using this

lemma pauliString_mul_pauliString {n : ℕ} (l₁ l₂ : Fin n → Fin 4) :
    pauliString l₁ * pauliString l₂ =
      Matrix.of fun i j => ∏ k : Fin n, (pauliFactor (l₁ k) * pauliFactor (l₂ k)) (i k) (j k) := by
  ext i j
  simp only [Matrix.mul_apply, pauliString, Matrix.of_apply]
  rw [Fintype.prod_sum]
  refine Finset.sum_congr rfl fun x _ => (Finset.prod_mul_distrib).symm

lemma pauliString_mul_self {n : ℕ} (labels : Fin n → Fin 4) :
    pauliString labels * pauliString labels = 1 := by
  rw [pauliString_mul_pauliString]
  ext i j
  simp only [pauliFactor_mul_self, Matrix.of_apply, Matrix.one_apply]
  by_cases hij : i = j
  · subst hij; simp
  · simp only [hij, ↓reduceIte]
    obtain ⟨k, hk⟩ : ∃ k, i k ≠ j k := by
      by_contra h
      push Not at h
      exact hij (funext h)
    exact Finset.prod_eq_zero (Finset.mem_univ k) (by simp [hk])

lemma pauliString_mem_unitary {n : ℕ} (labels : Fin n → Fin 4) :
    pauliString labels ∈ unitary (Operator n) := by
  rw [Unitary.mem_iff, Matrix.star_eq_conjTranspose, pauliString_hermitian, pauliString_mul_self]
  exact ⟨rfl, rfl⟩

lemma isSignedPauli_hermitian {n : ℕ} {p : Operator n} (hp : IsSignedPauli p) : pᴴ = p := by
  rcases hp with ⟨labels, rfl | rfl⟩
  · exact pauliString_hermitian labels
  · simp [pauliString_hermitian]

lemma isSignedPauli_mul_self {n : ℕ} {p : Operator n} (hp : IsSignedPauli p) : p * p = 1 := by
  rcases hp with ⟨labels, rfl | rfl⟩
  · exact pauliString_mul_self labels
  · simp [pauliString_mul_self]

lemma pauliString_conj {n : ℕ} (l₁ l₂ : Fin n → Fin 4) :
    pauliString l₁ * pauliString l₂ * (pauliString l₁)ᴴ =
      (∏ k : Fin n, pauliCommSign (l₁ k) (l₂ k)) • pauliString l₂ := by
  rw [pauliString_hermitian]
  have h1 : pauliString l₁ * pauliString l₂ * pauliString l₁ =
      Matrix.of fun i j =>
        ∏ k : Fin n, (pauliFactor (l₁ k) * pauliFactor (l₂ k) * pauliFactor (l₁ k)) (i k) (j k) := by
    rw [pauliString_mul_pauliString]
    ext i j
    simp only [Matrix.mul_apply, pauliString, Matrix.of_apply]
    trans ∏ k : Fin n,
        ∑ b : Fin 2, (pauliFactor (l₁ k) * pauliFactor (l₂ k)) (i k) b *
          pauliFactor (l₁ k) b (j k)
    · rw [Fintype.prod_sum]
      refine Finset.sum_congr rfl fun x _ => (Finset.prod_mul_distrib).symm
    · refine Finset.prod_congr rfl fun k _ => ?_
      simp [Matrix.mul_apply]
  rw [h1]
  ext i j
  simp only [pauliFactor_conj, Matrix.of_apply, Matrix.smul_apply, smul_eq_mul,
    Finset.prod_mul_distrib, pauliString]

lemma prod_sign_eq_one_or_neg_one {α : Type*} (s : Finset α) (f : α → ℂ)
    (hf : ∀ x ∈ s, f x = 1 ∨ f x = -1) :
    (∏ x ∈ s, f x) = 1 ∨ (∏ x ∈ s, f x) = -1 := by
  classical
  induction s using Finset.induction with
  | empty => left; simp
  | insert a s ha ih =>
      rw [Finset.prod_insert ha]
      rcases hf a (Finset.mem_insert_self a s) with h1 | h1 <;>
        rcases ih (fun x hx => hf x (Finset.mem_insert_of_mem hx)) with h2 | h2 <;>
        simp [h1, h2]

lemma isClifford_pauliString {n : ℕ} (l₁ : Fin n → Fin 4) : IsClifford (pauliString l₁) := by
  refine ⟨pauliString_mem_unitary l₁, fun p => ⟨?_, ?_⟩⟩
  · rintro ⟨l₂, rfl | rfl⟩
    · refine ⟨l₂, ?_⟩
      rw [pauliString_conj]
      rcases prod_sign_eq_one_or_neg_one Finset.univ (fun k => pauliCommSign (l₁ k) (l₂ k))
        (fun k _ => pauliCommSign_eq_one_or_neg_one _ _) with h | h <;> simp [h]
    · refine ⟨l₂, ?_⟩
      rw [Matrix.mul_neg, Matrix.neg_mul, pauliString_conj]
      rcases prod_sign_eq_one_or_neg_one Finset.univ (fun k => pauliCommSign (l₁ k) (l₂ k))
        (fun k _ => pauliCommSign_eq_one_or_neg_one _ _) with h | h <;> simp [h]
  · intro hp
    have heq : p = pauliString l₁ * (pauliString l₁ * p * (pauliString l₁)ᴴ) * (pauliString l₁)ᴴ := by
      calc
        p = 1 * p * 1 := by simp
        _ = (pauliString l₁ * pauliString l₁) * p * (pauliString l₁ * pauliString l₁) := by
          rw [pauliString_mul_self]
        _ = pauliString l₁ * (pauliString l₁ * p * (pauliString l₁)ᴴ) * (pauliString l₁)ᴴ := by
          simp [pauliString_hermitian, Matrix.mul_assoc]
    rw [heq]
    rcases hp with ⟨l₂, h | h⟩
    · rw [h, pauliString_conj]
      refine ⟨l₂, ?_⟩
      rcases prod_sign_eq_one_or_neg_one Finset.univ (fun k => pauliCommSign (l₁ k) (l₂ k))
        (fun k _ => pauliCommSign_eq_one_or_neg_one _ _) with hs | hs <;> simp [hs]
    · rw [h, Matrix.mul_neg, Matrix.neg_mul, pauliString_conj]
      refine ⟨l₂, ?_⟩
      rcases prod_sign_eq_one_or_neg_one Finset.univ (fun k => pauliCommSign (l₁ k) (l₂ k))
        (fun k _ => pauliCommSign_eq_one_or_neg_one _ _) with hs | hs <;> simp [hs]

lemma pauliString_zero {n : ℕ} : pauliString (fun _ : Fin n => (0 : Fin 4)) = 1 := by
  ext i j
  simp only [pauliString, pauliFactor_zero, Matrix.of_apply, Matrix.one_apply]
  by_cases hij : i = j
  · subst hij; simp
  · simp only [hij, ↓reduceIte]
    obtain ⟨k, hk⟩ : ∃ k, i k ≠ j k := by
      by_contra h; push Not at h; exact hij (funext h)
    exact Finset.prod_eq_zero (Finset.mem_univ k) (by simp [hk])

lemma pauliString_append {left right : ℕ} (l₁ : Fin left → Fin 4) (l₂ : Fin right → Fin 4) :
    tensor (pauliString l₁) (pauliString l₂) = pauliString (Fin.append l₁ l₂) := by
  ext i j
  rw [tensor_apply, pauliString, pauliString, pauliString, Matrix.of_apply, Matrix.of_apply,
    Matrix.of_apply]
  rw [Fin.prod_univ_add]
  simp

lemma isSignedPauli_tensor_one_left {s n : ℕ} {p : Operator n} (hp : IsSignedPauli p) :
    IsSignedPauli (tensor (1 : Operator s) p) := by
  rcases hp with ⟨labels, rfl | rfl⟩
  · refine ⟨Fin.append (fun _ => 0) labels, Or.inl ?_⟩
    rw [← pauliString_append, pauliString_zero]
  · refine ⟨Fin.append (fun _ => 0) labels, Or.inr ?_⟩
    rw [← pauliString_append, pauliString_zero]
    ext i j; simp [tensor_apply]

lemma isSignedPauli_tensor_one_right {left right : ℕ} {p : Operator left} (hp : IsSignedPauli p) :
    IsSignedPauli (tensor p (1 : Operator right)) := by
  rcases hp with ⟨labels, rfl | rfl⟩
  · refine ⟨Fin.append labels (fun _ => 0), Or.inl ?_⟩
    rw [← pauliString_append, pauliString_zero]
  · refine ⟨Fin.append labels (fun _ => 0), Or.inr ?_⟩
    rw [← pauliString_append, pauliString_zero]
    ext i j; simp [tensor_apply]

lemma isClifford_conjTranspose {n : ℕ} {u : Operator n} (hu : IsClifford u) : IsClifford uᴴ := by
  have h1 : uᴴ * u = 1 := by
    simpa [Matrix.star_eq_conjTranspose] using Unitary.coe_star_mul_self ⟨u, hu.1⟩
  have h2 : u * uᴴ = 1 := by
    simpa [Matrix.star_eq_conjTranspose] using Unitary.coe_mul_star_self ⟨u, hu.1⟩
  refine ⟨?_, fun p => ?_⟩
  · rw [Unitary.mem_iff, Matrix.star_eq_conjTranspose, Matrix.conjTranspose_conjTranspose]
    exact ⟨h2, h1⟩
  · have hcancel : u * (uᴴ * p * uᴴᴴ) * uᴴ = p := by
      calc
        u * (uᴴ * p * uᴴᴴ) * uᴴ = (u * uᴴ) * p * (u * uᴴ) := by
          simp [Matrix.mul_assoc]
        _ = p := by rw [h2, one_mul, mul_one]
    have hiff := hu.2 (uᴴ * p * uᴴᴴ)
    rw [hcancel] at hiff
    exact hiff.symm

lemma isClifford_tensor_one_left {s n : ℕ} {u : Operator n} (hu : IsClifford u) :
    IsClifford (tensor (1 : Operator s) u) := by
  have h1 : uᴴ * u = 1 := by
    simpa [Matrix.star_eq_conjTranspose] using Unitary.coe_star_mul_self ⟨u, hu.1⟩
  have h2 : u * uᴴ = 1 := by
    simpa [Matrix.star_eq_conjTranspose] using Unitary.coe_mul_star_self ⟨u, hu.1⟩
  have hunit : tensor (1 : Operator s) u ∈ unitary (Operator (s + n)) := by
    rw [Unitary.mem_iff, Matrix.star_eq_conjTranspose, tensor_conjTranspose, Matrix.conjTranspose_one,
      tensor_mul, tensor_mul, one_mul, h1, h2, tensor_one]
    exact ⟨rfl, rfl⟩
  have hfwd : ∀ (v : Operator n), IsClifford v → ∀ p : Operator (s + n),
      IsSignedPauli p → IsSignedPauli (tensor (1 : Operator s) v * p * (tensor (1 : Operator s) v)ᴴ) := by
    intro v hv p hp
    rcases hp with ⟨labels, rfl | rfl⟩
    · have hsplit : pauliString labels =
          tensor (pauliString (labels ∘ Fin.castAdd n)) (pauliString (labels ∘ Fin.natAdd s)) := by
        rw [pauliString_append]
        congr 1
        funext k
        refine Fin.addCases (fun a => by simp) (fun b => by simp) k
      rw [hsplit, tensor_conjTranspose, Matrix.conjTranspose_one, tensor_mul, tensor_mul,
        one_mul, mul_one]
      have hvp : IsSignedPauli (v * pauliString (labels ∘ Fin.natAdd s) * vᴴ) :=
        (hv.2 _).mp ⟨_, Or.inl rfl⟩
      rcases hvp with ⟨l', hl' | hl'⟩
      · rw [hl', pauliString_append]; exact ⟨_, Or.inl rfl⟩
      · rw [hl']; refine ⟨Fin.append (labels ∘ Fin.castAdd n) l', Or.inr ?_⟩
        rw [← pauliString_append]; ext i j; simp [tensor_apply]
    · have hsplit : pauliString labels =
          tensor (pauliString (labels ∘ Fin.castAdd n)) (pauliString (labels ∘ Fin.natAdd s)) := by
        rw [pauliString_append]
        congr 1
        funext k
        refine Fin.addCases (fun a => by simp) (fun b => by simp) k
      rw [Matrix.mul_neg, Matrix.neg_mul, hsplit, tensor_conjTranspose, Matrix.conjTranspose_one,
        tensor_mul, tensor_mul, one_mul, mul_one]
      have hvp : IsSignedPauli (v * pauliString (labels ∘ Fin.natAdd s) * vᴴ) :=
        (hv.2 _).mp ⟨_, Or.inl rfl⟩
      rcases hvp with ⟨l', hl' | hl'⟩
      · rw [hl']; refine ⟨Fin.append (labels ∘ Fin.castAdd n) l', Or.inr ?_⟩
        rw [← pauliString_append]
      · rw [hl']; refine ⟨Fin.append (labels ∘ Fin.castAdd n) l', Or.inl ?_⟩
        rw [← pauliString_append]; ext i j; simp [tensor_apply]
  refine ⟨hunit, fun p => ⟨hfwd u hu p, fun hp => ?_⟩⟩
  have hback := hfwd uᴴ (isClifford_conjTranspose hu) _ hp
  have heq : tensor (1 : Operator s) uᴴ *
      (tensor (1 : Operator s) u * p * (tensor (1 : Operator s) u)ᴴ) *
      (tensor (1 : Operator s) uᴴ)ᴴ = p := by
    have htu1 : tensor (1 : Operator s) uᴴ * tensor (1 : Operator s) u = 1 := by
      rw [tensor_mul, one_mul, h1, tensor_one]
    have htu2 : (tensor (1 : Operator s) u)ᴴ * (tensor (1 : Operator s) uᴴ)ᴴ = 1 := by
      rw [tensor_conjTranspose, tensor_conjTranspose, Matrix.conjTranspose_one,
        Matrix.conjTranspose_conjTranspose, tensor_mul, one_mul, h1, tensor_one]
    calc
      tensor (1 : Operator s) uᴴ *
          (tensor (1 : Operator s) u * p * (tensor (1 : Operator s) u)ᴴ) *
          (tensor (1 : Operator s) uᴴ)ᴴ
        = (tensor (1 : Operator s) uᴴ * tensor (1 : Operator s) u) * p *
            ((tensor (1 : Operator s) u)ᴴ * (tensor (1 : Operator s) uᴴ)ᴴ) := by
          simp only [Matrix.mul_assoc]
      _ = p := by rw [htu1, htu2, one_mul, mul_one]
  rwa [heq] at hback

/-- Wire-permutation operator induced by `σ : Equiv.Perm (Fin n)`. -/
def permOp {n : ℕ} (σ : Equiv.Perm (Fin n)) : Operator n :=
  Matrix.of fun i j => if i ∘ σ = j then 1 else 0

lemma permOp_conjTranspose {n : ℕ} (σ : Equiv.Perm (Fin n)) :
    (permOp σ)ᴴ = permOp σ.symm := by
  ext i j
  simp only [Matrix.conjTranspose_apply, permOp, Matrix.of_apply]
  have hiff : (j ∘ σ = i) ↔ (i ∘ σ.symm = j) := by
    constructor
    · intro h; funext k; rw [← h]; simp
    · intro h; funext k; rw [← h]; simp
  by_cases h : j ∘ σ = i
  · simp [h, hiff.mp h]
  · simp [h, mt hiff.mpr h]

lemma permOp_mul {n : ℕ} (σ τ : Equiv.Perm (Fin n)) :
    permOp σ * permOp τ = permOp (σ * τ) := by
  ext i j
  simp only [Matrix.mul_apply, permOp, Matrix.of_apply]
  rw [Finset.sum_eq_single (i ∘ σ)]
  · simp only [↓reduceIte, one_mul]
    rfl
  · intro x _ hx; simp [Ne.symm hx]
  · intro h; exact absurd (Finset.mem_univ _) h

lemma permOp_one {n : ℕ} : permOp (1 : Equiv.Perm (Fin n)) = 1 := by
  ext i j
  simp [permOp, Matrix.one_apply]

lemma permOp_conj_apply {n : ℕ} (σ : Equiv.Perm (Fin n)) (a : Operator n) (i j : Bits n) :
    (permOp σ * a * (permOp σ)ᴴ) i j = a (i ∘ σ) (j ∘ σ) := by
  have h1 : ∀ (u v : Bits n), (permOp σ * a) u v = a (u ∘ σ) v := by
    intro u v
    simp only [Matrix.mul_apply, permOp, Matrix.of_apply]
    rw [Finset.sum_eq_single (u ∘ σ)]
    · simp
    · intro x _ hx; simp [Ne.symm hx]
    · intro h; exact absurd (Finset.mem_univ _) h
  rw [Matrix.mul_apply]
  rw [Finset.sum_eq_single (j ∘ σ)]
  · rw [h1, permOp_conjTranspose]
    have hcomp : (j ∘ σ) ∘ σ.symm = j := by funext k; simp
    simp [permOp, hcomp]
  · intro x _ hx
    rw [h1, permOp_conjTranspose]
    have hne : x ∘ σ.symm ≠ j := by
      intro heq
      apply hx
      funext k
      rw [← heq]; simp
    simp [permOp, hne]
  · intro h; exact absurd (Finset.mem_univ _) h

lemma permOp_conj_pauliString {n : ℕ} (σ : Equiv.Perm (Fin n)) (labels : Fin n → Fin 4) :
    permOp σ * pauliString labels * (permOp σ)ᴴ = pauliString (labels ∘ σ.symm) := by
  ext i j
  rw [permOp_conj_apply, pauliString, pauliString, Matrix.of_apply, Matrix.of_apply]
  exact Fintype.prod_equiv σ _ _ (fun k => by simp)

lemma isClifford_permOp {n : ℕ} (σ : Equiv.Perm (Fin n)) : IsClifford (permOp σ) := by
  have hsymm_mul : σ.symm * σ = 1 := by ext k; simp
  have hmul_symm : σ * σ.symm = 1 := by ext k; simp
  refine ⟨?_, fun p => ⟨?_, ?_⟩⟩
  · rw [Unitary.mem_iff, Matrix.star_eq_conjTranspose, permOp_conjTranspose, permOp_mul, permOp_mul,
      hsymm_mul, hmul_symm, permOp_one]
    exact ⟨rfl, rfl⟩
  · rintro ⟨labels, rfl | rfl⟩
    · exact ⟨labels ∘ σ.symm, Or.inl (permOp_conj_pauliString σ labels)⟩
    · refine ⟨labels ∘ σ.symm, Or.inr ?_⟩
      rw [Matrix.mul_neg, Matrix.neg_mul, permOp_conj_pauliString]
  · intro hp
    have heq : p = permOp σ.symm * (permOp σ * p * (permOp σ)ᴴ) * (permOp σ.symm)ᴴ := by
      symm
      calc
        permOp σ.symm * (permOp σ * p * (permOp σ)ᴴ) * (permOp σ.symm)ᴴ
          = (permOp σ.symm * permOp σ) * p * ((permOp σ)ᴴ * (permOp σ.symm)ᴴ) := by
            simp only [Matrix.mul_assoc]
        _ = p := by
            rw [permOp_conjTranspose, permOp_conjTranspose, permOp_mul, permOp_mul,
              Equiv.symm_symm, hsymm_mul, permOp_one, one_mul, mul_one]
    rw [heq]
    rcases hp with ⟨labels, h | h⟩
    · rw [h, permOp_conj_pauliString]; exact ⟨_, Or.inl rfl⟩
    · rw [h, Matrix.mul_neg, Matrix.neg_mul, permOp_conj_pauliString]; exact ⟨_, Or.inr rfl⟩

/-- Cyclic shift moving qubit `0` of `1 + k` to the last position (under `1 + k = k + 1`). -/
def shiftEquiv (k : ℕ) : Equiv.Perm (Fin (1 + k)) :=
  finAddFlip.trans (finCongr (Nat.add_comm 1 k)).symm

lemma partialTraceRight_shiftEquiv {k : ℕ} (a : Operator (1 + k)) :
    partialTraceRight
      (castOp (Nat.add_comm 1 k) (permOp (shiftEquiv k) * a * (permOp (shiftEquiv k))ᴴ)) =
      partialTraceLeft a := by
  ext i j
  simp only [partialTraceRight, partialTraceLeft, Matrix.of_apply, castOp_apply, permOp_conj_apply]
  refine Finset.sum_congr rfl fun z _ => ?_
  have hcomp : ∀ u : Bits k,
      (Fin.append u z ∘ finCongr (Nat.add_comm 1 k)) ∘ shiftEquiv k = Fin.append z u := by
    intro u
    funext x
    simp only [Function.comp_apply, shiftEquiv, Equiv.trans_apply, Equiv.apply_symm_apply]
    refine Fin.addCases (fun c => ?_) (fun d => ?_) x
    · rw [finAddFlip_apply_castAdd, Fin.append_right, Fin.append_left]
    · rw [finAddFlip_apply_natAdd, Fin.append_left, Fin.append_right]
  rw [hcomp i, hcomp j]

/-- Maximally mixed state on `k` qubits. -/
def maxMixed (k : ℕ) : State k :=
  ⟨((1 / (2 ^ k : ℝ) : ℝ) : ℂ) • (1 : Operator k), by
    refine ⟨?_, ?_⟩
    · exact Matrix.PosSemidef.one.smul (ofReal_nonneg_complex (by positivity))
    · simp only [Matrix.trace_smul, smul_eq_mul, Matrix.trace_one, Fintype.card_pi,
        Fintype.card_fin, Finset.prod_const, Finset.card_univ]
      have hne : (2 ^ k : ℂ) ≠ 0 := by positivity
      push_cast
      field_simp [hne]⟩

def xPauli {k : ℕ} (x : Bits k) : Operator k :=
  pauliString (fun i => if x i = 1 then 1 else 0)

lemma xPauli_conj_zeroProjector {k : ℕ} (x : Bits k) :
    xPauli x * zeroProjector k * (xPauli x)ᴴ = Matrix.single x x 1 := by
  have hx0 : ∀ i : Bits k, xPauli x i 0 = if i = x then 1 else 0 := by
    intro i
    simp only [xPauli, pauliString, Matrix.of_apply]
    have hfac : ∀ m : Fin k, pauliFactor (if x m = 1 then 1 else 0) (i m) (0 : Fin 2) =
        if i m = x m then 1 else 0 := by
      intro m
      generalize hxm : x m = b
      generalize him : i m = c
      fin_cases b <;> fin_cases c <;> simp [pauliFactor]
    simp only [Pi.zero_apply, hfac]
    by_cases hix : i = x
    · subst hix; simp
    · simp only [hix, ↓reduceIte]
      obtain ⟨m, hm⟩ : ∃ m, i m ≠ x m := by
        by_contra h; push Not at h; exact hix (funext h)
      exact Finset.prod_eq_zero (Finset.mem_univ m) (by simp [hm])
  ext i j
  simp only [Matrix.mul_apply, zeroProjector, Matrix.single, Matrix.of_apply,
    Matrix.conjTranspose_apply]
  have h1 : ∀ u : Bits k,
      (∑ y : Bits k, xPauli x i y * (if 0 = y ∧ 0 = u then (1 : ℂ) else 0)) =
        if 0 = u then xPauli x i 0 else 0 := by
    intro u
    by_cases hu : 0 = u
    · subst hu
      simp only [↓reduceIte]
      rw [Finset.sum_eq_single 0]
      · simp
      · intro y _ hy; simp [Ne.symm hy]
      · intro h; exact absurd (Finset.mem_univ 0) h
    · simp only [hu, ↓reduceIte]
      exact Finset.sum_eq_zero fun y _ => by simp
  simp only [h1]
  rw [Finset.sum_eq_single 0]
  · simp only [↓reduceIte, hx0]
    by_cases hi : x = i <;> by_cases hj : x = j
    · subst hi; subst hj; simp
    · subst hi; simp [hj, Ne.symm hj]
    · subst hj; simp [hi, Ne.symm hi]
    · simp [hi, hj, Ne.symm hi, Ne.symm hj]
  · intro u _ hu; simp [Ne.symm hu]
  · intro h; exact absurd (Finset.mem_univ 0) h

lemma maxMixed_mem_stabilizerPolytope (k : ℕ) : (maxMixed k).val ∈ stabilizerPolytope k := by
  let S : Set (Operator k) := {ρ | ∃ u : Operator k, IsClifford u ∧ ρ = u * zeroProjector k * uᴴ}
  have hmem : ∀ x : Bits k, Matrix.single x x (1 : ℂ) ∈ convexHull ℝ S := by
    intro x
    apply subset_convexHull ℝ S
    exact ⟨xPauli x, isClifford_pauliString _, (xPauli_conj_zeroProjector x).symm⟩
  have hsum : (maxMixed k).val =
      ∑ x : Bits k, (1 / (2 ^ k : ℝ)) • Matrix.single x x (1 : ℂ) := by
    ext i j
    simp only [maxMixed, Matrix.smul_apply, Matrix.sum_apply, Complex.real_smul, smul_eq_mul,
      Matrix.one_apply, Matrix.single, Matrix.of_apply]
    by_cases hij : i = j
    · subst hij
      simp only [↓reduceIte, mul_one]
      rw [Finset.sum_eq_single i]
      · simp
      · intro x _ hx; simp [hx]
      · intro h; exact absurd (Finset.mem_univ i) h
    · simp only [hij, ↓reduceIte, mul_zero]
      symm
      refine Finset.sum_eq_zero fun x _ => ?_
      have : ¬ (x = i ∧ x = j) := fun ⟨h1, h2⟩ => hij (h1.symm.trans h2)
      simp [this]
  rw [hsum]
  exact (convex_convexHull ℝ S).sum_mem
    (fun _ _ => by positivity)
    (by
      simp only [Finset.sum_const, Finset.card_univ, Fintype.card_pi, Fintype.card_fin,
        Finset.prod_const, nsmul_eq_mul, Nat.cast_pow, Nat.cast_ofNat]
      have hne : (2 ^ k : ℝ) ≠ 0 := by positivity
      field_simp [hne])
    (fun x _ => hmem x)

lemma maxMixed_sub_scaled_posSemidef {k : ℕ} (η : State k) :
    ((maxMixed k).val - (1 / (2 ^ k : ℝ)) • η.val).PosSemidef := by
  have heq : (maxMixed k).val - (1 / (2 ^ k : ℝ)) • η.val =
      ((1 / (2 ^ k : ℝ) : ℝ) : ℂ) • ((1 : Operator k) - η.val) := by
    ext i j
    simp [maxMixed, Complex.real_smul, mul_sub]
  rw [heq]
  exact (posSemidef_one_sub η.prop.1 η.prop.2).smul (ofReal_nonneg_complex (by positivity))

/-! ### Section 4: Protocol combinators and branch semantics -/

lemma branch_zero {r out : ℕ} :
    ∀ {n : ℕ} (P : Protocol r out n) (rec : Fin r), P.branch 0 rec = 0
  | _, .finish label, rec => by simp [Protocol.branch]
  | _, .clifford u _ next, rec => by simp [Protocol.branch, branch_zero next]
  | _, .prepare ancilla _ next, rec => by simp [Protocol.branch, branch_zero next]
  | _, .discard next, rec => by simp [Protocol.branch, branch_zero next]
  | _, .measure p _ plus minus, rec => by
      simp [Protocol.branch, branch_zero plus, branch_zero minus]

lemma branch_add {r out : ℕ} :
    ∀ {n : ℕ} (P : Protocol r out n) (a b : Operator n) (rec : Fin r),
      P.branch (a + b) rec = P.branch a rec + P.branch b rec
  | _, .finish label, a, b, rec => by
      simp only [Protocol.branch]
      split_ifs <;> simp
  | _, .clifford u _ next, a, b, rec => by
      simp only [Protocol.branch, mul_add, add_mul, branch_add next]
  | _, .prepare ancilla _ next, a, b, rec => by
      simp only [Protocol.branch, tensor_add_left, branch_add next]
  | _, .discard next, a, b, rec => by
      simp only [Protocol.branch, partialTraceRight_add, branch_add next]
  | _, .measure p _ plus minus, a, b, rec => by
      simp only [Protocol.branch, mul_add, add_mul, branch_add plus, branch_add minus]
      abel

lemma branch_smul {r out : ℕ} :
    ∀ {n : ℕ} (P : Protocol r out n) (c : ℂ) (a : Operator n) (rec : Fin r),
      P.branch (c • a) rec = c • P.branch a rec
  | _, .finish label, c, a, rec => by
      simp only [Protocol.branch]
      split_ifs <;> simp
  | _, .clifford u _ next, c, a, rec => by
      simp only [Protocol.branch, Matrix.mul_smul, Matrix.smul_mul, branch_smul next]
  | _, .prepare ancilla _ next, c, a, rec => by
      simp only [Protocol.branch, tensor_smul_left, branch_smul next]
  | _, .discard next, c, a, rec => by
      simp only [Protocol.branch, partialTraceRight_smul, branch_smul next]
  | _, .measure p _ plus minus, c, a, rec => by
      have hmul : ∀ (q : Operator _), q * (c • a) * q = c • (q * a * q) := fun q => by
        rw [Matrix.mul_smul, Matrix.smul_mul]
      simp only [Protocol.branch, hmul, branch_smul plus, branch_smul minus, smul_add]

lemma branch_real_smul {r out n : ℕ} (P : Protocol r out n) (c : ℝ) (a : Operator n) (rec : Fin r) :
    P.branch (c • a) rec = c • P.branch a rec := by
  have h1 : c • a = (c : ℂ) • a := by ext i j; simp [Complex.real_smul]
  have h2 : (c : ℂ) • P.branch a rec = c • P.branch a rec := by ext i j; simp [Complex.real_smul]
  rw [h1, branch_smul, h2]

lemma branch_sub {r out n : ℕ} (P : Protocol r out n) (a b : Operator n) (rec : Fin r) :
    P.branch (a - b) rec = P.branch a rec - P.branch b rec := by
  rw [sub_eq_add_neg, ← neg_one_smul ℂ b, branch_add, branch_smul, neg_one_smul, ← sub_eq_add_neg]

lemma branch_posSemidef {r out : ℕ} :
    ∀ {n : ℕ} (P : Protocol r out n) {a : Operator n}, a.PosSemidef →
      ∀ rec : Fin r, (P.branch a rec).PosSemidef
  | _, .finish label, a, ha, rec => by
      simp only [Protocol.branch]
      split_ifs
      · exact ha
      · exact Matrix.PosSemidef.zero
  | _, .clifford u _ next, a, ha, rec =>
      branch_posSemidef next (ha.mul_mul_conjTranspose_same u) rec
  | _, .prepare ancilla _ next, a, ha, rec =>
      branch_posSemidef next (tensor_posSemidef ha ancilla.prop.1) rec
  | _, .discard next, a, ha, rec =>
      branch_posSemidef next (partialTraceRight_posSemidef ha) rec
  | _, .measure p hp plus minus, a, ha, rec => by
      change (plus.branch (((1 / 2 : ℂ) • (1 + p)) * a * ((1 / 2 : ℂ) • (1 + p))) rec +
        minus.branch (((1 / 2 : ℂ) • (1 - p)) * a * ((1 / 2 : ℂ) • (1 - p))) rec).PosSemidef
      set q₁ : Operator _ := (1 / 2 : ℂ) • (1 + p)
      set q₂ : Operator _ := (1 / 2 : ℂ) • (1 - p)
      have hH : pᴴ = p := isSignedPauli_hermitian hp
      have h1 : q₁ᴴ = q₁ := by
        simp [q₁, Matrix.conjTranspose_smul, Matrix.conjTranspose_add, hH]
      have h2 : q₂ᴴ = q₂ := by
        simp [q₂, Matrix.conjTranspose_smul, Matrix.conjTranspose_sub, hH]
      have hp1 : (q₁ * a * q₁).PosSemidef := by
        have h := ha.mul_mul_conjTranspose_same q₁
        rwa [h1] at h
      have hp2 : (q₂ * a * q₂).PosSemidef := by
        have h := ha.mul_mul_conjTranspose_same q₂
        rwa [h2] at h
      exact (branch_posSemidef plus hp1 rec).add (branch_posSemidef minus hp2 rec)

lemma sum_branch_trace {r out : ℕ} :
    ∀ {n : ℕ} (P : Protocol r out n) (a : Operator n),
      ∑ rec : Fin r, (P.branch a rec).trace = a.trace
  | _, .finish label, a => by
      simp only [Protocol.branch]
      rw [Finset.sum_eq_single label]
      · simp
      · intro b _ hb; simp [Ne.symm hb]
      · intro h; exact absurd (Finset.mem_univ label) h
  | _, .clifford u hu next, a => by
      simp only [Protocol.branch, sum_branch_trace next]
      have hunit : uᴴ * u = 1 := by
        simpa [Matrix.star_eq_conjTranspose] using Unitary.coe_star_mul_self ⟨u, hu.1⟩
      rw [Matrix.trace_mul_cycle, hunit, one_mul]
  | _, .prepare ancilla _ next, a => by
      simp only [Protocol.branch, sum_branch_trace next, tensor_trace, ancilla.prop.2, mul_one]
  | _, .discard next, a => by
      simp only [Protocol.branch, sum_branch_trace next, partialTraceRight_trace]
  | _, .measure p hp plus minus, a => by
      simp only [Protocol.branch, Matrix.trace_add, Finset.sum_add_distrib,
        sum_branch_trace plus, sum_branch_trace minus]
      set q₁ : Operator _ := (1 / 2 : ℂ) • (1 + p)
      set q₂ : Operator _ := (1 / 2 : ℂ) • (1 - p)
      have hsq : q₁ * q₁ + q₂ * q₂ = 1 := by
        have hpp : p * p = 1 := isSignedPauli_mul_self hp
        simp only [q₁, q₂, Matrix.smul_mul, Matrix.mul_smul, add_mul, mul_add,
          sub_mul, mul_sub, one_mul, mul_one, hpp]
        ext i j; simp; ring
      rw [Matrix.trace_mul_cycle q₁ a q₁, Matrix.trace_mul_cycle q₂ a q₂,
        ← Matrix.trace_add, ← add_mul, hsq, one_mul]

def castIn {r out n₁ n₂ : ℕ} (h : n₁ = n₂) (P : Protocol r out n₁) : Protocol r out n₂ :=
  h ▸ P

lemma branch_castIn {r out n₁ n₂ : ℕ} (h : n₁ = n₂) (P : Protocol r out n₁)
    (a : Operator n₁) (rec : Fin r) :
    (castIn h P).branch (castOp h a) rec = P.branch a rec := by
  subst h; rfl

lemma branch_castIn' {r out n₁ n₂ : ℕ} (h : n₁ = n₂) (P : Protocol r out n₁)
    (a : Operator n₂) (rec : Fin r) :
    (castIn h P).branch a rec = P.branch (castOp h.symm a) rec := by
  subst h; rfl

def bind {r₁ r₂ mid out : ℕ} :
    {inp : ℕ} → Protocol r₁ mid inp → (Fin r₁ → Protocol r₂ out mid) → Protocol r₂ out inp
  | _, .finish label, K => K label
  | _, .clifford u hu next, K => .clifford u hu (bind next K)
  | _, .prepare a ha next, K => .prepare a ha (bind next K)
  | _, .discard next, K => .discard (bind next K)
  | _, .measure p hp plus minus, K => .measure p hp (bind plus K) (bind minus K)

lemma branch_bind {r₁ r₂ mid out : ℕ} :
    ∀ {inp : ℕ} (P : Protocol r₁ mid inp) (K : Fin r₁ → Protocol r₂ out mid)
      (a : Operator inp) (rec : Fin r₂),
      (bind P K).branch a rec = ∑ label : Fin r₁, (K label).branch (P.branch a label) rec
  | _, .finish l, K, a, rec => by
      simp only [bind, Protocol.branch]
      symm
      rw [Finset.sum_eq_single l]
      · simp
      · intro b _ hb; simp [Ne.symm hb, branch_zero]
      · intro h; exact absurd (Finset.mem_univ l) h
  | _, .clifford u hu next, K, a, rec => by
      simp only [bind, Protocol.branch, branch_bind next]
  | _, .prepare anc ha next, K, a, rec => by
      simp only [bind, Protocol.branch, branch_bind next]
  | _, .discard next, K, a, rec => by
      simp only [bind, Protocol.branch, branch_bind next]
  | _, .measure p hp plus minus, K, a, rec => by
      simp only [bind, Protocol.branch, branch_bind plus, branch_bind minus,
        ← Finset.sum_add_distrib, branch_add]

def liftLeft (s : ℕ) {r out : ℕ} :
    {inp : ℕ} → Protocol r out inp → Protocol r (s + out) (s + inp)
  | _, .finish label => .finish label
  | _, .clifford u hu next =>
      .clifford (tensor (1 : Operator s) u) (isClifford_tensor_one_left hu) (liftLeft s next)
  | _, .prepare ancilla hancilla next =>
      .prepare ancilla hancilla (castIn (Nat.add_assoc s _ _).symm (liftLeft s next))
  | _, .discard next =>
      castIn (Nat.add_assoc s _ _) (.discard (liftLeft s next))
  | _, .measure p hp plus minus =>
      .measure (tensor (1 : Operator s) p) (isSignedPauli_tensor_one_left hp)
        (liftLeft s plus) (liftLeft s minus)

lemma branch_liftLeft (s : ℕ) {r out : ℕ} :
    ∀ {inp : ℕ} (P : Protocol r out inp) (a : Operator s) (b : Operator inp) (rec : Fin r),
      (liftLeft s P).branch (tensor a b) rec = tensor a (P.branch b rec)
  | _, .finish label, a, b, rec => by
      simp only [liftLeft, Protocol.branch]
      split_ifs <;> simp
  | _, .clifford u hu next, a, b, rec => by
      simp only [liftLeft, Protocol.branch, tensor_conjTranspose, Matrix.conjTranspose_one,
        tensor_mul, one_mul, mul_one, branch_liftLeft s next]
  | _, .prepare ancilla hancilla next, a, b, rec => by
      simp only [liftLeft, Protocol.branch, branch_castIn', tensor_assoc, branch_liftLeft s next]
  | _, .discard next, a, b, rec => by
      simp only [liftLeft, branch_castIn', Protocol.branch, partialTraceRight_tensor_left,
        branch_liftLeft s next]
  | _, .measure p hp plus minus, a, b, rec => by
      simp only [liftLeft, Protocol.branch]
      have hplus : (1 / 2 : ℂ) • (1 + tensor (1 : Operator s) p) =
          tensor (1 : Operator s) ((1 / 2 : ℂ) • (1 + p)) := by
        rw [← tensor_one, ← tensor_add_right, tensor_smul_right]
      have hminus : (1 / 2 : ℂ) • (1 - tensor (1 : Operator s) p) =
          tensor (1 : Operator s) ((1 / 2 : ℂ) • (1 - p)) := by
        rw [← tensor_one, ← tensor_sub_right, tensor_smul_right]
      rw [hplus, hminus, tensor_mul, tensor_mul, tensor_mul, tensor_mul, one_mul, mul_one,
        branch_liftLeft s plus, branch_liftLeft s minus, ← tensor_add_right]

/-- A protocol that discards everything, prepares `maxMixed out`, and emits label `1` (dead). -/
def abort {out inp : ℕ} : Protocol 2 out inp :=
  castIn (Nat.zero_add inp)
    (.discard (n := 0) (discarded := inp)
      (.prepare (maxMixed out) (maxMixed_mem_stabilizerPolytope out)
        (castIn (Nat.zero_add out).symm (.finish (1 : Fin 2)))))

lemma branch_abort_zero {out inp : ℕ} (a : Operator inp) :
    (abort (out := out)).branch a 0 = 0 := by
  simp [abort, branch_castIn', Protocol.branch]

/-- Fair coin flip choosing between `P` and `Q` with weight `1/2` each. -/
def coinFlip {r out m : ℕ} (P Q : Protocol r out m) : Protocol r out m :=
  .prepare (maxMixed 1) (maxMixed_mem_stabilizerPolytope 1)
    (.measure (tensor (1 : Operator m) (pauliString (fun _ : Fin 1 => (3 : Fin 4))))
      (isSignedPauli_tensor_one_left ⟨fun _ => 3, Or.inl rfl⟩)
      (.discard P) (.discard Q))

lemma sum_bits1 {α : Type*} [AddCommMonoid α] (f : Bits 1 → α) :
    ∑ x : Bits 1, f x = f (fun _ => 0) + f (fun _ => 1) := by
  have heq : ∑ x : Bits 1, f x = ∑ b : Fin 2, f (fun _ => b) :=
    Fintype.sum_equiv (Equiv.funUnique (Fin 1) (Fin 2)) _ _ (fun x => by
      congr 1; funext i; fin_cases i; rfl)
  rw [heq, Fin.sum_univ_two]

lemma bits1_eq_const (x : Bits 1) : x = (fun _ => 0) ∨ x = (fun _ => 1) := by
  generalize hb : x 0 = b
  fin_cases b
  · left; funext i; fin_cases i; exact hb
  · right; funext i; fin_cases i; exact hb

lemma bits1_zero_ne_one : (fun _ : Fin 1 => (0 : Fin 2)) ≠ (fun _ => 1) := by
  intro h
  have := congrFun h 0
  contradiction

lemma branch_coinFlip {r out m : ℕ} (P Q : Protocol r out m) (a : Operator m) (rec : Fin r) :
    (coinFlip P Q).branch a rec = (1 / 2 : ℂ) • (P.branch a rec + Q.branch a rec) := by
  set z1 : Operator 1 := pauliString (fun _ : Fin 1 => (3 : Fin 4))
  set pPlus : Operator 1 := (1 / 2 : ℂ) • (1 + z1)
  set pMinus : Operator 1 := (1 / 2 : ℂ) • (1 - z1)
  have hplus : (1 / 2 : ℂ) • (1 + tensor (1 : Operator m) z1) = tensor (1 : Operator m) pPlus := by
    rw [← tensor_one, ← tensor_add_right, tensor_smul_right]
  have hminus : (1 / 2 : ℂ) • (1 - tensor (1 : Operator m) z1) = tensor (1 : Operator m) pMinus := by
    rw [← tensor_one, ← tensor_sub_right, tensor_smul_right]
  have htrPlus : (pPlus * (maxMixed 1).val * pPlus).trace = (1 / 2 : ℂ) := by
    simp only [pPlus, z1, maxMixed, Matrix.trace, Matrix.diag, sum_bits1, Matrix.mul_apply,
      Matrix.smul_apply, Matrix.add_apply, Matrix.one_apply, pauliString, pauliFactor,
      Matrix.of_apply, smul_eq_mul, Fin.prod_univ_one, bits1_zero_ne_one, bits1_zero_ne_one.symm,
      ↓reduceIte]
    norm_num
  have htrMinus : (pMinus * (maxMixed 1).val * pMinus).trace = (1 / 2 : ℂ) := by
    simp only [pMinus, z1, maxMixed, Matrix.trace, Matrix.diag, sum_bits1, Matrix.mul_apply,
      Matrix.smul_apply, Matrix.sub_apply, Matrix.one_apply, pauliString, pauliFactor,
      Matrix.of_apply, smul_eq_mul, Fin.prod_univ_one, bits1_zero_ne_one, bits1_zero_ne_one.symm,
      ↓reduceIte]
    norm_num
  simp only [coinFlip, Protocol.branch]
  change P.branch (partialTraceRight
      (((1 / 2 : ℂ) • (1 + tensor (1 : Operator m) z1)) * tensor a (maxMixed 1).val *
        ((1 / 2 : ℂ) • (1 + tensor (1 : Operator m) z1)))) rec +
    Q.branch (partialTraceRight
      (((1 / 2 : ℂ) • (1 - tensor (1 : Operator m) z1)) * tensor a (maxMixed 1).val *
        ((1 / 2 : ℂ) • (1 - tensor (1 : Operator m) z1)))) rec = _
  rw [hplus, hminus, tensor_mul, tensor_mul, tensor_mul, tensor_mul, one_mul, mul_one,
    partialTraceRight_tensor, partialTraceRight_tensor, htrPlus, htrMinus,
    branch_smul, branch_smul, ← smul_add]

/-- Uniform branching over `2 ^ d` protocols. -/
def dyadicBranch {r out m : ℕ} :
    (d : ℕ) → (Fin (2 ^ d) → Protocol r out m) → Protocol r out m
  | 0, K => K ⟨0, by simp⟩
  | d + 1, K =>
      coinFlip
        (dyadicBranch d fun i => K ⟨i.val, lt_of_lt_of_le i.isLt
          (Nat.pow_le_pow_right (by omega) (Nat.le_succ d))⟩)
        (dyadicBranch d fun i => K ⟨i.val + 2 ^ d, by have := i.isLt; rw [pow_succ]; omega⟩)

lemma branch_dyadicBranch {r out m : ℕ} :
    ∀ (d : ℕ) (K : Fin (2 ^ d) → Protocol r out m) (a : Operator m) (rec : Fin r),
      (dyadicBranch d K).branch a rec =
        ((1 / (2 ^ d : ℝ) : ℝ) : ℂ) • ∑ i : Fin (2 ^ d), (K i).branch a rec
  | 0, K, a, rec => by
      simp [dyadicBranch]
  | d + 1, K, a, rec => by
      simp only [dyadicBranch, branch_coinFlip, branch_dyadicBranch d]
      rw [← smul_add, smul_smul]
      have hsc : (1 / 2 : ℂ) * ((1 / (2 ^ d : ℝ) : ℝ) : ℂ) = ((1 / (2 ^ (d + 1) : ℝ) : ℝ) : ℂ) := by
        push_cast; rw [pow_succ]; ring
      rw [hsc]
      congr 1
      have h2 : 2 ^ d + 2 ^ d = 2 ^ (d + 1) := by rw [pow_succ]; omega
      rw [← Fintype.sum_equiv (finCongr h2)
        (fun i : Fin (2 ^ d + 2 ^ d) => (K (finCongr h2 i)).branch a rec)
        (fun i : Fin (2 ^ (d + 1)) => (K i).branch a rec) (fun _ => rfl)]
      rw [Fin.sum_univ_add]
      congr 1
      refine Finset.sum_congr rfl fun i _ => ?_
      have hidx : (⟨i.val + 2 ^ d, by have := i.isLt; rw [pow_succ]; omega⟩ : Fin (2 ^ (d + 1))) =
          finCongr h2 (Fin.natAdd (2 ^ d) i) := Fin.ext (by simp)
      rw [hidx]

/-- Biased coin emitting `0` with probability `c / 2 ^ s` (for `c ≤ 2 ^ s`) and `1` otherwise. -/
def dyadicCoin {m : ℕ} (s c : ℕ) : Protocol 2 m m :=
  dyadicBranch s fun i => if i.val < c then .finish 0 else .finish 1

lemma branch_dyadicCoin_zero {m : ℕ} (s c : ℕ) (hc : c ≤ 2 ^ s) (a : Operator m) :
    (dyadicCoin s c).branch a 0 = (((c : ℝ) / (2 ^ s : ℝ) : ℝ) : ℂ) • a := by
  rw [dyadicCoin, branch_dyadicBranch]
  have hterm : ∀ i : Fin (2 ^ s),
      ((if i.val < c then (Protocol.finish (0 : Fin 2) : Protocol 2 m m)
        else Protocol.finish 1).branch a 0) = if i.val < c then a else 0 := by
    intro i; split_ifs <;> simp [Protocol.branch]
  simp_rw [hterm]
  rw [← Finset.sum_filter, Finset.sum_const]
  have hcard : (Finset.univ.filter (fun i : Fin (2 ^ s) => i.val < c)).card = c := by
    have hbij : Finset.univ.filter (fun i : Fin (2 ^ s) => i.val < c) =
        Finset.univ.map ⟨fun j : Fin c => ⟨j.val, lt_of_lt_of_le j.isLt hc⟩, by
          intro x y h; exact Fin.ext (by simpa using congrArg Fin.val h)⟩ := by
      ext i
      simp only [Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_map]
      constructor
      · intro hi; exact ⟨⟨i.val, hi⟩, rfl⟩
      · rintro ⟨j, rfl⟩; exact j.isLt
    rw [hbij, Finset.card_map, Finset.card_univ, Fintype.card_fin]
  rw [hcard, ← Nat.cast_smul_eq_nsmul ℂ c a, smul_smul]
  congr 1
  push_cast
  ring

/-- Discards qubit `0` of a `(1 + k)`-qubit register, implementing `partialTraceLeft`. -/
def discardFirst (k : ℕ) : Protocol 1 k (1 + k) :=
  .clifford (permOp (shiftEquiv k)) (isClifford_permOp _)
    (castIn (Nat.add_comm k 1) (.discard (n := k) (discarded := 1) (.finish 0)))

lemma branch_discardFirst {k : ℕ} (a : Operator (1 + k)) :
    (discardFirst k).branch a 0 = partialTraceLeft a := by
  simp only [discardFirst, Protocol.branch, branch_castIn', ↓reduceIte]
  exact partialTraceRight_shiftEquiv a

/-! ### Section 5: 1-qubit Pauli decomposition and stabilizer fidelity-proxy measurement -/

def pauli1 (j : Fin 4) : Operator 1 := pauliString (fun _ : Fin 1 => j)

lemma pauli1_hermitian (j : Fin 4) : (pauli1 j)ᴴ = pauli1 j :=
  pauliString_hermitian _

lemma pauli1_zero : pauli1 0 = 1 := pauliString_zero

lemma trace_pauli1_mul_im_eq_zero (j : Fin 4) {a : Operator 1} (ha : a.IsHermitian) :
    (pauli1 j * a).trace.im = 0 := by
  have hstar : star (pauli1 j * a).trace = (pauli1 j * a).trace := by
    rw [← Matrix.trace_conjTranspose, Matrix.conjTranspose_mul, ha.eq, pauli1_hermitian,
      Matrix.trace_mul_comm]
  exact Complex.conj_eq_iff_im.mp (by simpa using hstar)

lemma oneQubit_pauli_decomp_complex (a : Operator 1) :
    a = (1 / 2 : ℂ) •
      ((pauli1 0 * a).trace • pauli1 0 + (pauli1 1 * a).trace • pauli1 1 +
       (pauli1 2 * a).trace • pauli1 2 + (pauli1 3 * a).trace • pauli1 3) := by
  ext i j
  rcases bits1_eq_const i with rfl | rfl <;> rcases bits1_eq_const j with rfl | rfl <;>
    simp only [Matrix.smul_apply, Matrix.add_apply, smul_eq_mul, pauli1, pauliString, pauliFactor,
      Matrix.trace, Matrix.diag, Matrix.mul_apply, sum_bits1, Matrix.of_apply, Fin.prod_univ_one,
      Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val, Matrix.one_apply, Fin.isValue] <;>
    norm_num <;>
    ring_nf <;>
    simp only [Complex.I_sq] <;>
    ring

lemma oneQubit_pauli_decomp (T : State 1) :
    let t : Fin 4 → ℝ := fun j => (pauli1 j * T.val).trace.re
    T.val = (1 / 2 : ℂ) •
      (1 + (t 1 : ℂ) • pauli1 1 + (t 2 : ℂ) • pauli1 2 + (t 3 : ℂ) • pauli1 3) := by
  intro t
  have hreal : ∀ j : Fin 4, (pauli1 j * T.val).trace = (t j : ℂ) := fun j =>
    Complex.ext rfl (trace_pauli1_mul_im_eq_zero j T.prop.1.isHermitian)
  have ht0 : (pauli1 0 * T.val).trace = 1 := by
    rw [pauli1_zero, one_mul, T.prop.2]
  conv_lhs => rw [oneQubit_pauli_decomp_complex T.val]
  rw [ht0, pauli1_zero, one_smul, hreal 1, hreal 2, hreal 3]

lemma oneQubit_pure_l1_ge_one (T : State 1) (hpure : IsPure T) :
    1 ≤ |(pauli1 1 * T.val).trace.re| + |(pauli1 2 * T.val).trace.re| +
        |(pauli1 3 * T.val).trace.re| := by
  set t₁ : ℝ := (pauli1 1 * T.val).trace.re
  set t₂ : ℝ := (pauli1 2 * T.val).trace.re
  set t₃ : ℝ := (pauli1 3 * T.val).trace.re
  have hdec : T.val = (1 / 2 : ℂ) •
      (1 + (t₁ : ℂ) • pauli1 1 + (t₂ : ℂ) • pauli1 2 + (t₃ : ℂ) • pauli1 3) :=
    oneQubit_pauli_decomp T
  have hreal1 : (pauli1 1 * T.val).trace = (t₁ : ℂ) :=
    Complex.ext rfl (trace_pauli1_mul_im_eq_zero 1 T.prop.1.isHermitian)
  have hreal2 : (pauli1 2 * T.val).trace = (t₂ : ℂ) :=
    Complex.ext rfl (trace_pauli1_mul_im_eq_zero 2 T.prop.1.isHermitian)
  have hreal3 : (pauli1 3 * T.val).trace = (t₃ : ℂ) :=
    Complex.ext rfl (trace_pauli1_mul_im_eq_zero 3 T.prop.1.isHermitian)
  have hTT : (T.val * T.val).trace =
      (1 / 2 : ℂ) * (1 + (t₁ : ℂ) ^ 2 + (t₂ : ℂ) ^ 2 + (t₃ : ℂ) ^ 2) := by
    calc
      (T.val * T.val).trace
        = (((1 / 2 : ℂ) • (1 + (t₁ : ℂ) • pauli1 1 + (t₂ : ℂ) • pauli1 2 +
            (t₃ : ℂ) • pauli1 3)) * T.val).trace := by rw [← hdec]
      _ = (1 / 2 : ℂ) * (T.val.trace + (t₁ : ℂ) * (pauli1 1 * T.val).trace +
            (t₂ : ℂ) * (pauli1 2 * T.val).trace + (t₃ : ℂ) * (pauli1 3 * T.val).trace) := by
          rw [Matrix.smul_mul, add_mul, add_mul, add_mul, one_mul, Matrix.smul_mul,
            Matrix.smul_mul, Matrix.smul_mul, Matrix.trace_smul, Matrix.trace_add,
            Matrix.trace_add, Matrix.trace_add, Matrix.trace_smul, Matrix.trace_smul,
            Matrix.trace_smul]
          simp [smul_eq_mul]
      _ = (1 / 2 : ℂ) * (1 + (t₁ : ℂ) ^ 2 + (t₂ : ℂ) ^ 2 + (t₃ : ℂ) ^ 2) := by
          rw [T.prop.2, hreal1, hreal2, hreal3]; ring
  rw [hpure, T.prop.2] at hTT
  have hre := congrArg Complex.re hTT
  have h12 : ((1 / 2 : ℂ) * (1 + (t₁ : ℂ) ^ 2 + (t₂ : ℂ) ^ 2 + (t₃ : ℂ) ^ 2)).re =
      (1 / 2 : ℝ) * (1 + t₁ ^ 2 + t₂ ^ 2 + t₃ ^ 2) := by
    have hcast : ((1 / 2 : ℂ) * (1 + (t₁ : ℂ) ^ 2 + (t₂ : ℂ) ^ 2 + (t₃ : ℂ) ^ 2)) =
        (((1 / 2 : ℝ) * (1 + t₁ ^ 2 + t₂ ^ 2 + t₃ ^ 2) : ℝ) : ℂ) := by
      push_cast; rfl
    rw [hcast, Complex.ofReal_re]
  rw [h12, Complex.one_re] at hre
  have hsq : t₁ ^ 2 + t₂ ^ 2 + t₃ ^ 2 = 1 := by linarith
  have hle1 : |t₁| ≤ 1 := abs_le.mpr ⟨by nlinarith [sq_nonneg t₂, sq_nonneg t₃],
    by nlinarith [sq_nonneg t₂, sq_nonneg t₃]⟩
  have hle2 : |t₂| ≤ 1 := abs_le.mpr ⟨by nlinarith [sq_nonneg t₁, sq_nonneg t₃],
    by nlinarith [sq_nonneg t₁, sq_nonneg t₃]⟩
  have hle3 : |t₃| ≤ 1 := abs_le.mpr ⟨by nlinarith [sq_nonneg t₁, sq_nonneg t₂],
    by nlinarith [sq_nonneg t₁, sq_nonneg t₂]⟩
  have h1 : t₁ ^ 2 ≤ |t₁| := by rw [← sq_abs]; nlinarith [abs_nonneg t₁]
  have h2 : t₂ ^ 2 ≤ |t₂| := by rw [← sq_abs]; nlinarith [abs_nonneg t₂]
  have h3 : t₃ ^ 2 ≤ |t₃| := by rw [← sq_abs]; nlinarith [abs_nonneg t₃]
  linarith

def signedPauli1 (t : ℝ) (j : Fin 4) : Operator 1 :=
  if 0 ≤ t then pauli1 j else -pauli1 j

lemma isSignedPauli_signedPauli1 (t : ℝ) (j : Fin 4) : IsSignedPauli (signedPauli1 t j) := by
  unfold signedPauli1
  split_ifs
  · exact ⟨fun _ => j, Or.inl rfl⟩
  · exact ⟨fun _ => j, Or.inr rfl⟩

def pauliProj1 (p : Operator 1) : Operator 1 := (1 / 2 : ℂ) • (1 + p)

lemma pauliProj1_mul_self {p : Operator 1} (hp : IsSignedPauli p) :
    pauliProj1 p * pauliProj1 p = pauliProj1 p := by
  unfold pauliProj1
  have hpp := isSignedPauli_mul_self hp
  simp only [Matrix.smul_mul, Matrix.mul_smul, add_mul, mul_add, one_mul, mul_one, hpp]
  ext i j; simp; ring

lemma pauliProj1_hermitian {p : Operator 1} (hp : IsSignedPauli p) :
    (pauliProj1 p)ᴴ = pauliProj1 p := by
  simp [pauliProj1, Matrix.conjTranspose_smul, Matrix.conjTranspose_add, isSignedPauli_hermitian hp]

lemma pauliProj1_posSemidef {p : Operator 1} (hp : IsSignedPauli p) :
    (pauliProj1 p).PosSemidef := by
  have heq : pauliProj1 p = (pauliProj1 p)ᴴ * pauliProj1 p := by
    rw [pauliProj1_hermitian hp, pauliProj1_mul_self hp]
  rw [heq]
  exact Matrix.posSemidef_conjTranspose_mul_self _

lemma one_sub_pauliProj1_posSemidef {p : Operator 1} (hp : IsSignedPauli p) :
    (1 - pauliProj1 p).PosSemidef := by
  have hneg : IsSignedPauli (-p) := by
    rcases hp with ⟨l, rfl | rfl⟩
    · exact ⟨l, Or.inr rfl⟩
    · exact ⟨l, Or.inl (neg_neg _)⟩
  have heq : 1 - pauliProj1 p = pauliProj1 (-p) := by
    unfold pauliProj1; ext i j; simp; ring
  rw [heq]
  exact pauliProj1_posSemidef hneg

lemma oneQubit_proj_identity (T : State 1) :
    let t : Fin 4 → ℝ := fun j => (pauli1 j * T.val).trace.re
    let L : ℝ := |t 1| + |t 2| + |t 3|
    ((|t 1| : ℝ) : ℂ) • pauliProj1 (signedPauli1 (t 1) 1) +
    ((|t 2| : ℝ) : ℂ) • pauliProj1 (signedPauli1 (t 2) 2) +
    ((|t 3| : ℝ) : ℂ) • pauliProj1 (signedPauli1 (t 3) 3) =
      (((L - 1) / 2 : ℝ) : ℂ) • 1 + T.val := by
  intro t L
  have habs : ∀ j : Fin 4,
      ((|t j| : ℝ) : ℂ) • signedPauli1 (t j) j = (t j : ℂ) • pauli1 j := by
    intro j
    unfold signedPauli1
    split_ifs with h
    · rw [abs_of_nonneg h]
    · rw [abs_of_neg (lt_of_not_ge h), smul_neg, Complex.ofReal_neg, neg_smul, neg_neg]
  have hdec := oneQubit_pauli_decomp T
  dsimp only at hdec
  have hsc : ∀ (r : ℝ) (a : Operator 1),
      (r : ℂ) • pauliProj1 a = ((r / 2 : ℝ) : ℂ) • 1 + (1 / 2 : ℂ) • ((r : ℂ) • a) := by
    intro r a
    unfold pauliProj1
    ext i j
    simp only [Matrix.smul_apply, Matrix.add_apply, smul_eq_mul, Complex.ofReal_div,
      Complex.ofReal_ofNat]
    ring
  rw [hdec, hsc, hsc, hsc, habs 1, habs 2, habs 3]
  ext i j
  simp only [Matrix.add_apply, Matrix.smul_apply, smul_eq_mul, L, Complex.ofReal_sub,
    Complex.ofReal_add, Complex.ofReal_div, Complex.ofReal_one, Complex.ofReal_ofNat]
  ring

/-- Measure a signed Pauli `p` on qubit `0` of `(1 + k)` qubits, keep `+1` and discard qubit `0`. -/
def measureOnePauli (k : ℕ) (p : Operator 1) (hp : IsSignedPauli p) : Protocol 2 k (1 + k) :=
  .measure (tensor p (1 : Operator k)) (isSignedPauli_tensor_one_right hp)
    (bind (discardFirst k) (fun _ => .finish 0))
    abort

lemma trace_branch_measureOnePauli_zero {k : ℕ} (p : Operator 1) (hp : IsSignedPauli p)
    (a : Operator (1 + k)) :
    ((measureOnePauli k p hp).branch a 0).trace = (pauliProj1 p * partialTraceRight a).trace := by
  have hproj : (1 / 2 : ℂ) • (1 + tensor p (1 : Operator k)) =
      tensor (pauliProj1 p) (1 : Operator k) := by
    rw [← tensor_one, ← tensor_add_left, ← tensor_smul_left]; rfl
  simp only [measureOnePauli, Protocol.branch, branch_abort_zero, add_zero, branch_bind,
    Fin.sum_univ_one, branch_discardFirst, ↓reduceIte, hproj, partialTraceLeft_trace]
  rw [Matrix.trace_mul_cycle, tensor_mul, one_mul, pauliProj1_mul_self hp,
    trace_tensor_one_right_mul]

lemma branch_measureOnePauli_tensor {k : ℕ} (p : Operator 1) (hp : IsSignedPauli p)
    (b : Operator 1) (c : Operator k) :
    (measureOnePauli k p hp).branch (tensor b c) 0 = (pauliProj1 p * b).trace • c := by
  have hproj : (1 / 2 : ℂ) • (1 + tensor p (1 : Operator k)) =
      tensor (pauliProj1 p) (1 : Operator k) := by
    rw [← tensor_one, ← tensor_add_left, ← tensor_smul_left]; rfl
  simp only [measureOnePauli, Protocol.branch, branch_abort_zero, add_zero, branch_bind,
    Fin.sum_univ_one, branch_discardFirst, ↓reduceIte, hproj, tensor_mul, one_mul, mul_one,
    partialTraceLeft_tensor]
  rw [Matrix.trace_mul_cycle, pauliProj1_mul_self hp]

/-- Dyadic-weighted Pauli measurement implementing the fidelity proxy `M`. -/
def measureM (k r c₁ c₂ : ℕ) (p₁ p₂ p₃ : Operator 1)
    (hp₁ : IsSignedPauli p₁) (hp₂ : IsSignedPauli p₂) (hp₃ : IsSignedPauli p₃) :
    Protocol 2 k (1 + k) :=
  dyadicBranch r fun i =>
    if i.val < c₁ then measureOnePauli k p₁ hp₁
    else if i.val < c₁ + c₂ then measureOnePauli k p₂ hp₂
    else measureOnePauli k p₃ hp₃

def proxyEffect (r c₁ c₂ : ℕ) (p₁ p₂ p₃ : Operator 1) : Operator 1 :=
  (((c₁ : ℝ) / (2 ^ r : ℝ) : ℝ) : ℂ) • pauliProj1 p₁ +
  (((c₂ : ℝ) / (2 ^ r : ℝ) : ℝ) : ℂ) • pauliProj1 p₂ +
  ((((2 ^ r - c₁ - c₂ : ℕ) : ℝ) / (2 ^ r : ℝ) : ℝ) : ℂ) • pauliProj1 p₃

lemma sum_fin_three_split {α : Type*} [AddCommMonoid α] {N c₁ c₂ : ℕ} (h : c₁ + c₂ ≤ N)
    (x₁ x₂ x₃ : α) :
    (∑ i : Fin N, if i.val < c₁ then x₁ else if i.val < c₁ + c₂ then x₂ else x₃) =
      c₁ • x₁ + c₂ • x₂ + (N - c₁ - c₂) • x₃ := by
  have h1 : ∀ i : Fin N,
      (if i.val < c₁ then x₁ else if i.val < c₁ + c₂ then x₂ else x₃) =
      (if i.val < c₁ then x₁ else 0) +
      (if c₁ ≤ i.val ∧ i.val < c₁ + c₂ then x₂ else 0) +
      (if c₁ + c₂ ≤ i.val then x₃ else 0) := by
    intro i
    by_cases hlt1 : i.val < c₁
    · have hge1 : ¬ c₁ ≤ i.val := by omega
      have hge2 : ¬ c₁ + c₂ ≤ i.val := by omega
      simp [hlt1, hge1, hge2]
    · by_cases hlt2 : i.val < c₁ + c₂
      · have hge1 : c₁ ≤ i.val := by omega
        have hge2 : ¬ c₁ + c₂ ≤ i.val := by omega
        simp [hlt1, hlt2, hge1, hge2]
      · have hge2 : c₁ + c₂ ≤ i.val := by omega
        simp [hlt1, hlt2, hge2]
  simp_rw [h1, Finset.sum_add_distrib, ← Finset.sum_filter, Finset.sum_const]
  have card1 : (Finset.univ.filter (fun i : Fin N => i.val < c₁)).card = c₁ := by
    let e₁ : Fin c₁ ↪ Fin N :=
      ⟨fun j => ⟨j.val, by omega⟩, fun {_ _} hab => Fin.ext (by simpa using congrArg Fin.val hab)⟩
    have hbij : Finset.univ.filter (fun i : Fin N => i.val < c₁) = Finset.univ.map e₁ := by
      ext i; simp only [Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_map, e₁]
      exact ⟨fun hi => ⟨⟨i.val, hi⟩, rfl⟩, fun ⟨j, hj⟩ => hj ▸ j.isLt⟩
    rw [hbij, Finset.card_map, Finset.card_univ, Fintype.card_fin]
  have card2 : (Finset.univ.filter (fun i : Fin N => c₁ ≤ i.val ∧ i.val < c₁ + c₂)).card = c₂ := by
    conv_rhs => rw [← Fintype.card_fin c₂]
    refine Finset.card_bij
      (fun (i : Fin N) (hi : i ∈ Finset.univ.filter (fun i : Fin N => c₁ ≤ i.val ∧ i.val < c₁ + c₂)) =>
        (⟨i.val - c₁, by
          have := (Finset.mem_filter.mp hi).2
          omega⟩ : Fin c₂))
      (fun _ _ => Finset.mem_univ _)
      (fun i₁ hi₁ i₂ hi₂ heq => by
        have h1 := (Finset.mem_filter.mp hi₁).2
        have h2 := (Finset.mem_filter.mp hi₂).2
        have hv : i₁.val - c₁ = i₂.val - c₁ := by simpa using congrArg Fin.val heq
        exact Fin.ext (by omega))
      (fun j _ => ⟨⟨c₁ + j.val, by omega⟩,
        Finset.mem_filter.mpr ⟨Finset.mem_univ _, by simp, by simp [j.isLt]⟩,
        Fin.ext (by dsimp; omega)⟩)
  have card3 : (Finset.univ.filter (fun i : Fin N => c₁ + c₂ ≤ i.val)).card = N - c₁ - c₂ := by
    rw [← Fintype.card_fin (N - c₁ - c₂)]
    refine Finset.card_bij
      (fun (i : Fin N) (hi : i ∈ Finset.univ.filter (fun i : Fin N => c₁ + c₂ ≤ i.val)) =>
        (⟨i.val - (c₁ + c₂), by
          have := (Finset.mem_filter.mp hi).2
          omega⟩ : Fin (N - c₁ - c₂)))
      (fun _ _ => Finset.mem_univ _)
      (fun i₁ hi₁ i₂ hi₂ heq => by
        have h1 := (Finset.mem_filter.mp hi₁).2
        have h2 := (Finset.mem_filter.mp hi₂).2
        have hv : i₁.val - (c₁ + c₂) = i₂.val - (c₁ + c₂) := by simpa using congrArg Fin.val heq
        exact Fin.ext (by omega))
      (fun j _ => ⟨⟨c₁ + c₂ + j.val, by omega⟩,
        Finset.mem_filter.mpr ⟨Finset.mem_univ _, by simp⟩,
        Fin.ext (by dsimp; omega)⟩)
  rw [card1, card2, card3]

lemma trace_branch_measureM_zero {k r c₁ c₂ : ℕ} (hc : c₁ + c₂ ≤ 2 ^ r)
    (p₁ p₂ p₃ : Operator 1) (hp₁ : IsSignedPauli p₁) (hp₂ : IsSignedPauli p₂)
    (hp₃ : IsSignedPauli p₃) (a : Operator (1 + k)) :
    ((measureM k r c₁ c₂ p₁ p₂ p₃ hp₁ hp₂ hp₃).branch a 0).trace =
      (proxyEffect r c₁ c₂ p₁ p₂ p₃ * partialTraceRight a).trace := by
  rw [measureM, branch_dyadicBranch, Matrix.trace_smul, Matrix.trace_sum]
  have hterm : ∀ i : Fin (2 ^ r),
      ((if i.val < c₁ then measureOnePauli k p₁ hp₁
        else if i.val < c₁ + c₂ then measureOnePauli k p₂ hp₂
        else measureOnePauli k p₃ hp₃).branch a 0).trace =
      if i.val < c₁ then (pauliProj1 p₁ * partialTraceRight a).trace
      else if i.val < c₁ + c₂ then (pauliProj1 p₂ * partialTraceRight a).trace
      else (pauliProj1 p₃ * partialTraceRight a).trace := by
    intro i
    split_ifs <;> simp [trace_branch_measureOnePauli_zero]
  simp_rw [hterm]
  rw [sum_fin_three_split hc]
  simp only [proxyEffect, add_mul, Matrix.smul_mul, Matrix.trace_add, Matrix.trace_smul,
    smul_eq_mul, nsmul_eq_mul]
  push_cast
  ring

lemma branch_measureM_tensor {k r c₁ c₂ : ℕ} (hc : c₁ + c₂ ≤ 2 ^ r)
    (p₁ p₂ p₃ : Operator 1) (hp₁ : IsSignedPauli p₁) (hp₂ : IsSignedPauli p₂)
    (hp₃ : IsSignedPauli p₃) (b : Operator 1) (c : Operator k) :
    (measureM k r c₁ c₂ p₁ p₂ p₃ hp₁ hp₂ hp₃).branch (tensor b c) 0 =
      (proxyEffect r c₁ c₂ p₁ p₂ p₃ * b).trace • c := by
  rw [measureM, branch_dyadicBranch]
  have hterm : ∀ i : Fin (2 ^ r),
      ((if i.val < c₁ then measureOnePauli k p₁ hp₁
        else if i.val < c₁ + c₂ then measureOnePauli k p₂ hp₂
        else measureOnePauli k p₃ hp₃).branch (tensor b c) 0) =
      if i.val < c₁ then (pauliProj1 p₁ * b).trace • c
      else if i.val < c₁ + c₂ then (pauliProj1 p₂ * b).trace • c
      else (pauliProj1 p₃ * b).trace • c := by
    intro i
    split_ifs <;> simp [branch_measureOnePauli_tensor]
  simp_rw [hterm]
  rw [sum_fin_three_split hc]
  simp only [proxyEffect, add_mul, Matrix.smul_mul, Matrix.trace_add, Matrix.trace_smul,
    smul_eq_mul, ← Nat.cast_smul_eq_nsmul ℂ, smul_smul, ← add_smul]
  congr 1
  push_cast
  ring

lemma exists_dyadic_weights (w₁ w₂ w₃ ε : ℝ) (hw₁ : 0 ≤ w₁) (hw₂ : 0 ≤ w₂) (hw₃ : 0 ≤ w₃)
    (hsum : w₁ + w₂ + w₃ = 1) (hε : 0 < ε) :
    ∃ r c₁ c₂ : ℕ, c₁ + c₂ ≤ 2 ^ r ∧
      |(c₁ : ℝ) / (2 ^ r : ℝ) - w₁| + |(c₂ : ℝ) / (2 ^ r : ℝ) - w₂| +
        |((2 ^ r - c₁ - c₂ : ℕ) : ℝ) / (2 ^ r : ℝ) - w₃| ≤ ε := by
  obtain ⟨r, hr⟩ : ∃ r : ℕ, 4 / ε ≤ (2 ^ r : ℝ) := by
    obtain ⟨r, hr⟩ := exists_nat_gt (4 / ε)
    refine ⟨r, le_trans hr.le ?_⟩
    exact_mod_cast (Nat.lt_two_pow_self (n := r)).le
  set N : ℝ := (2 ^ r : ℝ)
  have hN : 0 < N := by positivity
  set c₁ : ℕ := ⌊w₁ * N⌋₊
  set c₂ : ℕ := ⌊w₂ * N⌋₊
  have hc₁_le : (c₁ : ℝ) ≤ w₁ * N := Nat.floor_le (by positivity)
  have hc₂_le : (c₂ : ℝ) ≤ w₂ * N := Nat.floor_le (by positivity)
  have hc₁_gt : w₁ * N - 1 < (c₁ : ℝ) := by linarith [Nat.lt_floor_add_one (w₁ * N)]
  have hc₂_gt : w₂ * N - 1 < (c₂ : ℝ) := by linarith [Nat.lt_floor_add_one (w₂ * N)]
  have hsum_le : c₁ + c₂ ≤ 2 ^ r := by
    have hR : ((c₁ + c₂ : ℕ) : ℝ) ≤ (2 ^ r : ℝ) := by
      push_cast; nlinarith
    exact_mod_cast hR
  refine ⟨r, c₁, c₂, hsum_le, ?_⟩
  have h1 : |(c₁ : ℝ) / N - w₁| ≤ 1 / N := by
    rw [abs_le]
    constructor
    · have : -1 ≤ (c₁ : ℝ) - w₁ * N := by linarith
      calc
        -(1 / N) = (-1) / N := by ring
        _ ≤ ((c₁ : ℝ) - w₁ * N) / N := div_le_div_of_nonneg_right this hN.le
        _ = (c₁ : ℝ) / N - w₁ := by field_simp [hN.ne']
    · have : (c₁ : ℝ) - w₁ * N ≤ 1 := by linarith
      calc
        (c₁ : ℝ) / N - w₁ = ((c₁ : ℝ) - w₁ * N) / N := by field_simp [hN.ne']
        _ ≤ 1 / N := div_le_div_of_nonneg_right this hN.le
  have h2 : |(c₂ : ℝ) / N - w₂| ≤ 1 / N := by
    rw [abs_le]
    constructor
    · have : -1 ≤ (c₂ : ℝ) - w₂ * N := by linarith
      calc
        -(1 / N) = (-1) / N := by ring
        _ ≤ ((c₂ : ℝ) - w₂ * N) / N := div_le_div_of_nonneg_right this hN.le
        _ = (c₂ : ℝ) / N - w₂ := by field_simp [hN.ne']
    · have : (c₂ : ℝ) - w₂ * N ≤ 1 := by linarith
      calc
        (c₂ : ℝ) / N - w₂ = ((c₂ : ℝ) - w₂ * N) / N := by field_simp [hN.ne']
        _ ≤ 1 / N := div_le_div_of_nonneg_right this hN.le
  have hcast3 : ((2 ^ r - c₁ - c₂ : ℕ) : ℝ) = N - c₁ - c₂ := by
    rw [Nat.cast_sub (by omega), Nat.cast_sub (by omega)]
    simp [N]
  have h3eq : ((2 ^ r - c₁ - c₂ : ℕ) : ℝ) / N - w₃ =
      -((c₁ : ℝ) / N - w₁) - ((c₂ : ℝ) / N - w₂) := by
    rw [hcast3]
    have hw3 : w₃ = 1 - w₁ - w₂ := by linarith
    rw [hw3]
    field_simp [hN.ne']
    ring
  have h3 : |((2 ^ r - c₁ - c₂ : ℕ) : ℝ) / N - w₃| ≤ 2 / N := by
    rw [h3eq]
    have htri := abs_add_le (-((c₁ : ℝ) / N - w₁)) (-((c₂ : ℝ) / N - w₂))
    rw [abs_neg, abs_neg] at htri
    have hsub : -((c₁ : ℝ) / N - w₁) - ((c₂ : ℝ) / N - w₂) =
        -((c₁ : ℝ) / N - w₁) + -((c₂ : ℝ) / N - w₂) := by ring
    rw [hsub]
    have htwo : 1 / N + 1 / N = 2 / N := by ring
    linarith
  have h4N : 4 / N ≤ ε := by
    rw [div_le_iff₀ hN]
    have := (div_le_iff₀ hε).mp hr
    linarith
  have hfour : 1 / N + 1 / N + 2 / N = 4 / N := by ring
  change |(c₁ : ℝ) / N - w₁| + |(c₂ : ℝ) / N - w₂| +
    |((2 ^ r - c₁ - c₂ : ℕ) : ℝ) / N - w₃| ≤ ε
  linarith

lemma exists_dyadic_between {a b : ℝ} (ha : 0 < a) (hab : a < b) (hb : b < 1) :
    ∃ s c : ℕ, c ≤ 2 ^ s ∧ a < (c : ℝ) / (2 ^ s : ℝ) ∧ (c : ℝ) / (2 ^ s : ℝ) < b := by
  have hdiff : 0 < b - a := by linarith
  obtain ⟨s, hs⟩ : ∃ s : ℕ, 2 / (b - a) < (2 ^ s : ℝ) := by
    obtain ⟨s, hs⟩ := exists_nat_gt (2 / (b - a))
    refine ⟨s, lt_of_lt_of_le hs ?_⟩
    exact_mod_cast (Nat.lt_two_pow_self (n := s)).le
  set N : ℝ := (2 ^ s : ℝ)
  have hN : 0 < N := by positivity
  set c : ℕ := ⌊a * N⌋₊ + 1
  have hc_gt : a * N < (c : ℝ) := by
    simp only [c, Nat.cast_add, Nat.cast_one]
    exact Nat.lt_floor_add_one (a * N)
  have hc_le : (c : ℝ) ≤ a * N + 1 := by
    simp only [c, Nat.cast_add, Nat.cast_one]
    linarith [Nat.floor_le (a := a * N) (by positivity)]
  have h1 : a < (c : ℝ) / N := (lt_div_iff₀ hN).mpr hc_gt
  have h2 : (c : ℝ) / N < b := by
    rw [div_lt_iff₀ hN]
    have h2' : 2 < N * (b - a) := (div_lt_iff₀ hdiff).mp hs
    linarith
  have hc_bound : c ≤ 2 ^ s := by
    have : (c : ℝ) ≤ (2 ^ s : ℝ) := by
      have hlt : (c : ℝ) / N < 1 := lt_trans h2 hb
      exact ((div_lt_one hN).mp hlt).le
    exact_mod_cast this
  exact ⟨s, c, hc_bound, h1, h2⟩

/-! ### Section 6: Proxy approximation bounds, chaining, and main impossibility theorem -/

lemma proxyEffect_trace_im_eq_zero {r c₁ c₂ : ℕ} {p₁ p₂ p₃ : Operator 1}
    (hp₁ : IsSignedPauli p₁) (hp₂ : IsSignedPauli p₂) (hp₃ : IsSignedPauli p₃)
    {a : Operator 1} (ha : a.PosSemidef) :
    (proxyEffect r c₁ c₂ p₁ p₂ p₃ * a).trace.im = 0 := by
  have h1 := (posSemidef_trace_mul_nonneg (pauliProj1_posSemidef hp₁) ha).2
  have h2 := (posSemidef_trace_mul_nonneg (pauliProj1_posSemidef hp₂) ha).2
  have h3 := (posSemidef_trace_mul_nonneg (pauliProj1_posSemidef hp₃) ha).2
  simp only [proxyEffect, add_mul, Matrix.smul_mul, Matrix.trace_add, Matrix.trace_smul,
    smul_eq_mul, Complex.add_im, Complex.mul_im, Complex.ofReal_re, Complex.ofReal_im,
    h1, h2, h3, mul_zero, zero_mul, add_zero]

lemma proxyEffect_approx (T : State 1) (hpure : IsPure T) {r c₁ c₂ : ℕ} {ε : ℝ}
    (herr :
      let t : Fin 4 → ℝ := fun j => (pauli1 j * T.val).trace.re
      let L : ℝ := |t 1| + |t 2| + |t 3|
      |(c₁ : ℝ) / (2 ^ r : ℝ) - |t 1| / L| +
      |(c₂ : ℝ) / (2 ^ r : ℝ) - |t 2| / L| +
      |((2 ^ r - c₁ - c₂ : ℕ) : ℝ) / (2 ^ r : ℝ) - |t 3| / L| ≤ ε)
    {a : Operator 1} (ha : a.PosSemidef) :
    let t : Fin 4 → ℝ := fun j => (pauli1 j * T.val).trace.re
    let L : ℝ := |t 1| + |t 2| + |t 3|
    let M : Operator 1 := proxyEffect r c₁ c₂
      (signedPauli1 (t 1) 1) (signedPauli1 (t 2) 2) (signedPauli1 (t 3) 3)
    |(M * a).trace.re - ((1 / L) * (T.val * a).trace.re + ((L - 1) / (2 * L)) * a.trace.re)| ≤
      ε * a.trace.re := by
  intro t L M
  have hL_ge : 1 ≤ L := oneQubit_pure_l1_ge_one T hpure
  have hL_pos : 0 < L := by linarith
  have hL_ne : (L : ℂ) ≠ 0 := by exact_mod_cast hL_pos.ne'
  set P₁ : Operator 1 := pauliProj1 (signedPauli1 (t 1) 1)
  set P₂ : Operator 1 := pauliProj1 (signedPauli1 (t 2) 2)
  set P₃ : Operator 1 := pauliProj1 (signedPauli1 (t 3) 3)
  set q₁ : ℝ := (c₁ : ℝ) / (2 ^ r : ℝ)
  set q₂ : ℝ := (c₂ : ℝ) / (2 ^ r : ℝ)
  set q₃ : ℝ := ((2 ^ r - c₁ - c₂ : ℕ) : ℝ) / (2 ^ r : ℝ)
  set w₁ : ℝ := |t 1| / L
  set w₂ : ℝ := |t 2| / L
  set w₃ : ℝ := |t 3| / L
  have hproj_id :
      ((|t 1| : ℝ) : ℂ) • P₁ + ((|t 2| : ℝ) : ℂ) • P₂ + ((|t 3| : ℝ) : ℂ) • P₃ =
        (((L - 1) / 2 : ℝ) : ℂ) • 1 + T.val := oneQubit_proj_identity T
  have hideal :
      (w₁ : ℂ) • P₁ + (w₂ : ℂ) • P₂ + (w₃ : ℂ) • P₃ =
        ((((L - 1) / (2 * L) : ℝ) : ℂ) • 1) + (((1 / L : ℝ) : ℂ) • T.val) := by
    have hmul := congrArg (((L : ℂ)⁻¹) • ·) hproj_id
    simp only [smul_add, smul_smul] at hmul
    convert hmul using 1
    · congr 1
      · congr 1
        · congr 1; simp [w₁, div_eq_inv_mul]
        · congr 1; simp [w₂, div_eq_inv_mul]
      · congr 1; simp [w₃, div_eq_inv_mul]
    · congr 1
      · congr 1; push_cast; field_simp [hL_ne]
      · congr 1; push_cast; field_simp [hL_ne]
  have htr_ideal :
      (((w₁ : ℂ) • P₁ + (w₂ : ℂ) • P₂ + (w₃ : ℂ) • P₃) * a).trace.re =
        (1 / L) * (T.val * a).trace.re + ((L - 1) / (2 * L)) * a.trace.re := by
    rw [hideal]
    simp only [add_mul, Matrix.smul_mul, one_mul, Matrix.trace_add, Matrix.trace_smul, smul_eq_mul,
      Complex.add_re, Complex.mul_re, Complex.ofReal_re, Complex.ofReal_im, zero_mul, sub_zero]
    ring
  have htr_M :
      (M * a).trace.re =
        q₁ * (P₁ * a).trace.re + q₂ * (P₂ * a).trace.re + q₃ * (P₃ * a).trace.re := by
    simp only [M, proxyEffect, q₁, q₂, q₃, P₁, P₂, P₃, add_mul, Matrix.smul_mul, Matrix.trace_add,
      Matrix.trace_smul, smul_eq_mul, Complex.add_re, Complex.mul_re, Complex.ofReal_re,
      Complex.ofReal_im, zero_mul, sub_zero]
  have htr_W :
      (((w₁ : ℂ) • P₁ + (w₂ : ℂ) • P₂ + (w₃ : ℂ) • P₃) * a).trace.re =
        w₁ * (P₁ * a).trace.re + w₂ * (P₂ * a).trace.re + w₃ * (P₃ * a).trace.re := by
    simp only [add_mul, Matrix.smul_mul, Matrix.trace_add, Matrix.trace_smul, smul_eq_mul,
      Complex.add_re, Complex.mul_re, Complex.ofReal_re, Complex.ofReal_im, zero_mul, sub_zero]
  have hP₁_nn : 0 ≤ (P₁ * a).trace.re :=
    (posSemidef_trace_mul_nonneg (pauliProj1_posSemidef (isSignedPauli_signedPauli1 _ _)) ha).1
  have hP₂_nn : 0 ≤ (P₂ * a).trace.re :=
    (posSemidef_trace_mul_nonneg (pauliProj1_posSemidef (isSignedPauli_signedPauli1 _ _)) ha).1
  have hP₃_nn : 0 ≤ (P₃ * a).trace.re :=
    (posSemidef_trace_mul_nonneg (pauliProj1_posSemidef (isSignedPauli_signedPauli1 _ _)) ha).1
  have hP₁_le : (P₁ * a).trace.re ≤ a.trace.re :=
    posSemidef_trace_mul_le (one_sub_pauliProj1_posSemidef (isSignedPauli_signedPauli1 _ _)) ha
  have hP₂_le : (P₂ * a).trace.re ≤ a.trace.re :=
    posSemidef_trace_mul_le (one_sub_pauliProj1_posSemidef (isSignedPauli_signedPauli1 _ _)) ha
  have hP₃_le : (P₃ * a).trace.re ≤ a.trace.re :=
    posSemidef_trace_mul_le (one_sub_pauliProj1_posSemidef (isSignedPauli_signedPauli1 _ _)) ha
  have hdiff : (M * a).trace.re - ((1 / L) * (T.val * a).trace.re + ((L - 1) / (2 * L)) * a.trace.re) =
      (q₁ - w₁) * (P₁ * a).trace.re + (q₂ - w₂) * (P₂ * a).trace.re +
        (q₃ - w₃) * (P₃ * a).trace.re := by
    rw [← htr_ideal, htr_M, htr_W]; ring
  rw [hdiff]
  have htri1 := abs_add_le ((q₁ - w₁) * (P₁ * a).trace.re + (q₂ - w₂) * (P₂ * a).trace.re)
    ((q₃ - w₃) * (P₃ * a).trace.re)
  have htri2 := abs_add_le ((q₁ - w₁) * (P₁ * a).trace.re) ((q₂ - w₂) * (P₂ * a).trace.re)
  rw [abs_mul, abs_of_nonneg hP₃_nn] at htri1
  rw [abs_mul, abs_mul, abs_of_nonneg hP₁_nn, abs_of_nonneg hP₂_nn] at htri2
  have hb1 : |q₁ - w₁| * (P₁ * a).trace.re ≤ |q₁ - w₁| * a.trace.re :=
    mul_le_mul_of_nonneg_left hP₁_le (abs_nonneg _)
  have hb2 : |q₂ - w₂| * (P₂ * a).trace.re ≤ |q₂ - w₂| * a.trace.re :=
    mul_le_mul_of_nonneg_left hP₂_le (abs_nonneg _)
  have hb3 : |q₃ - w₃| * (P₃ * a).trace.re ≤ |q₃ - w₃| * a.trace.re :=
    mul_le_mul_of_nonneg_left hP₃_le (abs_nonneg _)
  have ha_nn : 0 ≤ a.trace.re := posSemidef_trace_re_nonneg ha
  have herr' : (|q₁ - w₁| + |q₂ - w₂| + |q₃ - w₃|) * a.trace.re ≤ ε * a.trace.re :=
    mul_le_mul_of_nonneg_right herr ha_nn
  linarith

lemma continuous_overlap_re (target : State 1) :
    Continuous (fun a : Operator 1 => (target.val * a).trace.re) := by
  have hsum : (fun a : Operator 1 => (target.val * a).trace.re) =
      fun a => (∑ i : Bits 1, ∑ j : Bits 1, target.val i j * a j i).re := by
    funext a; simp [Matrix.trace, Matrix.diag, Matrix.mul_apply]
  rw [hsum]
  refine Complex.continuous_re.comp ?_
  refine continuous_finsetSum _ fun i _ => continuous_finsetSum _ fun j _ => ?_
  exact continuous_const.mul ((continuous_apply i).comp (continuous_apply j))

/-- Chain `N` copies of a one-round protocol `oneRound : Protocol 2 k (n * m + k)`. -/
def chainRounds {n m k : ℕ} (oneRound : Protocol 2 k (n * m + k)) :
    (N : ℕ) → Protocol 2 k (n * (N * m) + k)
  | 0 => castIn (by simp) (.finish (0 : Fin 2))
  | N + 1 =>
      castIn (show n * (N * m) + (n * m + k) = n * ((N + 1) * m) + k by ring)
        (bind (liftLeft (n * (N * m)) oneRound) fun rec =>
          if rec = 0 then chainRounds oneRound N else abort)

lemma branch_chainRounds {n m k : ℕ} (ρ : State n) (oneRound : Protocol 2 k (n * m + k)) :
    ∀ (N : ℕ) (X : Operator k),
      (chainRounds oneRound N).branch (tensor (tensorPower ρ.val (N * m)) X) 0 =
        (fun Y : Operator k => oneRound.branch (tensor (tensorPower ρ.val m) Y) 0)^[N] X
  | 0, X => by
      have h0 : n * (0 * m) = 0 := by simp
      have hcast : castOp (show n * (0 * m) + k = k by simp)
          (tensor (tensorPower ρ.val (0 * m)) X) = X := by
        have htp : tensorPower ρ.val (0 * m) = castOp h0.symm (1 : Operator 0) := by
          have := tensorPower_congr ρ.val (Nat.zero_mul m)
          have h' := congrArg (castOp (congrArg (n * ·) (Nat.zero_mul m)).symm) this
          rw [castOp_symm_castOp] at h'
          exact h'
        rw [htp, tensor_castOp_left, castOp_trans]
        exact tensor_one_zero_left X
      simp only [chainRounds, branch_castIn', hcast, Protocol.branch, ↓reduceIte,
        Function.iterate_zero, id_eq]
  | N + 1, X => by
      set T : Operator k → Operator k := fun Y => oneRound.branch (tensor (tensorPower ρ.val m) Y) 0
      have h_split : n * (N * m) + (n * m + k) = n * ((N + 1) * m) + k := by ring
      have hinput : castOp h_split.symm (tensor (tensorPower ρ.val ((N + 1) * m)) X) =
          tensor (tensorPower ρ.val (N * m)) (tensor (tensorPower ρ.val m) X) := by
        have h1 : tensorPower ρ.val ((N + 1) * m) =
            castOp (congrArg (n * ·) (Nat.succ_mul N m)).symm
              (tensorPower ρ.val (N * m + m)) := by
          have := tensorPower_congr ρ.val (Nat.succ_mul N m)
          have h' := congrArg (castOp (congrArg (n * ·) (Nat.succ_mul N m)).symm) this
          rw [castOp_symm_castOp] at h'
          exact h'
        have h2 : tensorPower ρ.val (N * m + m) =
            castOp (Nat.mul_add n (N * m) m).symm
              (tensor (tensorPower ρ.val (N * m)) (tensorPower ρ.val m)) := by
          have := tensorPower_add ρ.val (N * m) m
          have h' := congrArg (castOp (Nat.mul_add n (N * m) m).symm) this
          rw [castOp_symm_castOp] at h'
          exact h'
        rw [h1, h2, castOp_trans, tensor_castOp_left, castOp_trans]
        exact tensor_assoc (tensorPower ρ.val (N * m)) (tensorPower ρ.val m) X
      simp only [chainRounds, branch_castIn', hinput, branch_bind, branch_liftLeft,
        Fin.sum_univ_two, Fin.isValue, ↓reduceIte]
      have hne : (1 : Fin 2) ≠ 0 := by decide
      simp only [hne, ↓reduceIte, branch_abort_zero, add_zero]
      rw [branch_chainRounds ρ oneRound N (T X)]
      exact (Function.iterate_succ_apply T N X).symm

/-- Unaided protocol preparing `maxMixed k` and running `N` rounds. -/
def unaidedChain {n m k : ℕ} (oneRound : Protocol 2 k (n * m + k)) (N : ℕ) :
    Protocol 2 k (n * (N * m)) :=
  .prepare (maxMixed k) (maxMixed_mem_stabilizerPolytope k) (chainRounds oneRound N)

lemma branch_unaidedChain {n m k : ℕ} (ρ : State n) (oneRound : Protocol 2 k (n * m + k))
    (N : ℕ) :
    (unaidedChain oneRound N).branch (tensorPower ρ.val (N * m)) 0 =
      (fun Y : Operator k => oneRound.branch (tensor (tensorPower ρ.val m) Y) 0)^[N]
        (maxMixed k).val :=
  branch_chainRounds ρ oneRound N (maxMixed k).val

/-- Unaided 1-qubit protocol producing the `success`-branch candidate state after `N` rounds. -/
def detectProtocol {n m k records₀ : ℕ} (oneRound : Protocol 2 k (n * m + k))
    (prot : Protocol records₀ (1 + k) (n * m + k)) (success : Fin records₀) (N : ℕ) :
    Protocol 2 1 (n * ((N + 1) * m)) :=
  castIn (show n * m + n * (N * m) = n * ((N + 1) * m) by ring)
    (bind (liftLeft (n * m) (unaidedChain oneRound N)) fun rec =>
      if rec = 0 then
        bind prot fun label =>
          if label = success then .discard (n := 1) (discarded := k) (.finish (0 : Fin 2))
          else abort
      else abort)

lemma branch_detectProtocol {n m k records₀ : ℕ} (ρ : State n)
    (oneRound : Protocol 2 k (n * m + k))
    (prot : Protocol records₀ (1 + k) (n * m + k)) (success : Fin records₀) (N : ℕ) :
    (detectProtocol oneRound prot success N).branch (tensorPower ρ.val ((N + 1) * m)) 0 =
      partialTraceRight
        (prot.branch
          (tensor (tensorPower ρ.val m)
            ((fun Y : Operator k => oneRound.branch (tensor (tensorPower ρ.val m) Y) 0)^[N]
              (maxMixed k).val))
          success) := by
  have h_det : n * m + n * (N * m) = n * ((N + 1) * m) := by ring
  have hmul : (N + 1) * m = m + N * m := by ring
  have hinput : castOp h_det.symm (tensorPower ρ.val ((N + 1) * m)) =
      tensor (tensorPower ρ.val m) (tensorPower ρ.val (N * m)) := by
    have h1 : tensorPower ρ.val ((N + 1) * m) =
        castOp (congrArg (n * ·) hmul).symm (tensorPower ρ.val (m + N * m)) := by
      have := tensorPower_congr ρ.val hmul
      have h' := congrArg (castOp (congrArg (n * ·) hmul).symm) this
      rw [castOp_symm_castOp] at h'
      exact h'
    rw [h1, castOp_trans]
    exact tensorPower_add ρ.val m (N * m)
  simp only [detectProtocol, branch_castIn', hinput, branch_bind, branch_liftLeft,
    Fin.sum_univ_two, Fin.isValue, ↓reduceIte]
  have hne : (1 : Fin 2) ≠ 0 := by decide
  simp only [hne, ↓reduceIte, branch_abort_zero, add_zero, branch_unaidedChain]
  rw [Finset.sum_eq_single success]
  · simp [Protocol.branch]
  · intro b _ hb; simp [hb, branch_abort_zero]
  · intro h; exact absurd (Finset.mem_univ success) h

theorem main_impossibility {n k : ℕ} (ρ : State n) (η : State k) (target : State 1)
    (hBound : IsAsymptoticallyBound ρ) (hTarget : IsPureNonstabilizer target) :
    ¬ CatalyticallyDistills ρ η target := by
  intro hDist
  -- 1. Extract uniform unaided fidelity ceiling u' ∈ [0, 1)
  obtain ⟨_, _, _, hBoundTarget⟩ := hBound
  obtain ⟨u, hu_lt, hu_bound⟩ := hBoundTarget target hTarget
  set u' : ℝ := max u 0
  have hu'_nn : 0 ≤ u' := le_max_right u 0
  have hu'_lt : u' < 1 := max_lt hu_lt zero_lt_one
  have hu'_all : ∀ (copies records : ℕ) (P : Protocol records 1 (n * copies)) (label : Fin records),
      let a := P.branch (tensorPower ρ.val copies) label
      (target.val * a).trace.re ≤ u' * a.trace.re := by
    intro copies records P label a
    have ha_psd : a.PosSemidef :=
      branch_posSemidef P (tensorPower_posSemidef ρ.prop.1 copies) label
    have ha_nn : 0 ≤ a.trace.re := posSemidef_trace_re_nonneg ha_psd
    by_cases hpos : 0 < a.trace.re
    · have hb : (target.val * a).trace.re ≤ u * a.trace.re := hu_bound copies records P label hpos
      have hle : u ≤ u' := le_max_left u 0
      nlinarith
    · have hzero : a.trace.re = 0 := le_antisymm (le_of_not_gt hpos) ha_nn
      have ha0 : a = 0 := posSemidef_eq_zero_of_trace_re_eq_zero ha_psd hzero
      simp [ha0]
  -- 2. Choose i₀ where fidelity f exceeds u'
  obtain ⟨σ, hσ_tendsto, hσ_prot⟩ := hDist
  have hf_tendsto :
      Filter.Tendsto (fun i => (target.val * (σ i).val).trace.re) Filter.atTop (𝓝 1) := by
    have hcont := (continuous_overlap_re target).tendsto target.val
    have hcomp := hcont.comp hσ_tendsto
    have ht1 : (target.val * target.val).trace.re = 1 := by
      rw [hTarget.1, target.prop.2, Complex.one_re]
    simpa [Function.comp_def, ht1] using hcomp
  have hev : ∀ᶠ i in Filter.atTop, u' < (target.val * (σ i).val).trace.re :=
    hf_tendsto.eventually (Ioi_mem_nhds hu'_lt)
  obtain ⟨i₀, hi₀⟩ := hev.exists
  set m : ℕ := i₀ + 1
  set σ₀ : State 1 := σ i₀
  set f : ℝ := (target.val * σ₀.val).trace.re
  have hu'_lt_f : u' < f := hi₀
  have hf_le_one : f ≤ 1 := by
    have hle := posSemidef_trace_mul_le (posSemidef_one_sub target.prop.1 target.prop.2) σ₀.prop.1
    rw [σ₀.prop.2, Complex.one_re] at hle
    exact hle
  obtain ⟨records₀, prot, success, hp_pos, hprot_succ, hprot_ret⟩ := hσ_prot i₀
  set inp_η : Operator (n * m + k) := tensor (tensorPower ρ.val m) η.val
  set p : ℝ := branchProbability (prot.branch inp_η success)
  -- 3. Construct proxy measurement M and dyadic coin α
  set t : Fin 4 → ℝ := fun j => (pauli1 j * target.val).trace.re
  set L : ℝ := |t 1| + |t 2| + |t 3|
  have hL_ge : 1 ≤ L := oneQubit_pure_l1_ge_one target hTarget.1
  have hL_pos : 0 < L := by linarith
  set g : ℝ → ℝ := fun x => x / L + (L - 1) / (2 * L)
  have hg_u'_nn : 0 ≤ g u' := by
    dsimp only [g]
    have h1 : 0 ≤ u' / L := div_nonneg hu'_nn hL_pos.le
    have h2 : 0 ≤ (L - 1) / (2 * L) := div_nonneg (by linarith) (by positivity)
    linarith
  have hg_lt : g u' < g f := by
    dsimp only [g]
    have : u' / L < f / L := div_lt_div_of_pos_right hu'_lt_f hL_pos
    linarith
  have hg_f_le : g f ≤ 1 := by
    dsimp only [g]
    have h1 : f / L ≤ 1 / L := div_le_div_of_nonneg_right hf_le_one hL_pos.le
    have h2 : 1 / L + (L - 1) / (2 * L) ≤ 1 := by
      have hden : 0 < 2 * L := by positivity
      rw [show 1 / L + (L - 1) / (2 * L) = (L + 1) / (2 * L) by field_simp [hL_pos.ne']; ring]
      rw [div_le_one hden]
      linarith
    linarith
  set ε : ℝ := (g f - g u') / 4
  have hε_pos : 0 < ε := by dsimp only [ε]; linarith
  set α_low : ℝ := g u' + ε
  set α_high : ℝ := g f - ε
  have hα_low_pos : 0 < α_low := by dsimp only [α_low]; linarith
  have hα_lt : α_low < α_high := by dsimp only [α_low, α_high, ε]; linarith
  have hα_high_lt : α_high < 1 := by dsimp only [α_high]; linarith
  obtain ⟨s, c_α, hc_α, hα_gt_low, hα_lt_high⟩ :=
    exists_dyadic_between hα_low_pos hα_lt hα_high_lt
  set α : ℝ := (c_α : ℝ) / (2 ^ s : ℝ)
  have hα_pos : 0 < α := lt_trans hα_low_pos hα_gt_low
  obtain ⟨r, c₁, c₂, hc₁₂, herr⟩ :=
    exists_dyadic_weights (|t 1| / L) (|t 2| / L) (|t 3| / L) ε
      (div_nonneg (abs_nonneg _) hL_pos.le)
      (div_nonneg (abs_nonneg _) hL_pos.le)
      (div_nonneg (abs_nonneg _) hL_pos.le)
      (by
        have hL_ne : L ≠ 0 := hL_pos.ne'
        field_simp [hL_ne]
        rfl)
      hε_pos
  set p₁ : Operator 1 := signedPauli1 (t 1) 1
  set p₂ : Operator 1 := signedPauli1 (t 2) 2
  set p₃ : Operator 1 := signedPauli1 (t 3) 3
  set M : Operator 1 := proxyEffect r c₁ c₂ p₁ p₂ p₃
  have hM_approx : ∀ {a : Operator 1}, a.PosSemidef →
      |(M * a).trace.re - ((1 / L) * (target.val * a).trace.re + ((L - 1) / (2 * L)) * a.trace.re)| ≤
        ε * a.trace.re :=
    fun ha => proxyEffect_approx target hTarget.1 herr ha
  have hM_im : ∀ {a : Operator 1}, a.PosSemidef → (M * a).trace.im = 0 :=
    fun ha => proxyEffect_trace_im_eq_zero
      (isSignedPauli_signedPauli1 _ _)
      (isSignedPauli_signedPauli1 _ _)
      (isSignedPauli_signedPauli1 _ _) ha
  -- 4. Build oneRound protocol and linear map T
  set measProt : Protocol 2 k (1 + k) :=
    measureM k r c₁ c₂ p₁ p₂ p₃
      (isSignedPauli_signedPauli1 _ _)
      (isSignedPauli_signedPauli1 _ _)
      (isSignedPauli_signedPauli1 _ _)
  set K : Fin records₀ → Protocol 2 k (1 + k) := fun label =>
    if label = success then measProt else bind (discardFirst k) (fun _ => dyadicCoin s c_α)
  set oneRound : Protocol 2 k (n * m + k) := bind prot K
  set T : Operator k → Operator k := fun X => oneRound.branch (tensor (tensorPower ρ.val m) X) 0
  have hρm_psd : (tensorPower ρ.val m).PosSemidef := tensorPower_posSemidef ρ.prop.1 m
  have hρm_tr : (tensorPower ρ.val m).trace = 1 := by
    rw [tensorPower_trace, ρ.prop.2, one_pow]
  have hT_sub : ∀ X Y : Operator k, T (X - Y) = T X - T Y := by
    intro X Y; dsimp only [T]; rw [tensor_sub_right, branch_sub]
  have hT_rsmul : ∀ (a : ℝ) (X : Operator k), T (a • X) = a • T X := by
    intro a X; dsimp only [T]; rw [tensor_real_smul_right, branch_real_smul]
  have hT_psd : ∀ {X : Operator k}, X.PosSemidef → (T X).PosSemidef :=
    fun hX => branch_posSemidef oneRound (tensor_posSemidef hρm_psd hX) 0
  have hT_iter_sub : ∀ (N : ℕ) (X Y : Operator k), T^[N] (X - Y) = T^[N] X - T^[N] Y := by
    intro N
    induction N with
    | zero => intro X Y; simp
    | succ N ih =>
        intro X Y
        rw [Function.iterate_succ_apply', Function.iterate_succ_apply', Function.iterate_succ_apply',
          ih, hT_sub]
  have hT_iter_rsmul : ∀ (N : ℕ) (a : ℝ) (X : Operator k), T^[N] (a • X) = a • T^[N] X := by
    intro N
    induction N with
    | zero => intro a X; simp
    | succ N ih =>
        intro a X
        rw [Function.iterate_succ_apply', Function.iterate_succ_apply', ih, hT_rsmul]
  have hT_iter_psd : ∀ (N : ℕ) {X : Operator k}, X.PosSemidef → (T^[N] X).PosSemidef := by
    intro N
    induction N with
    | zero => intro X hX; simpa using hX
    | succ N ih =>
        intro X hX
        rw [Function.iterate_succ_apply']
        exact hT_psd (ih hX)
  -- 5. Upper bound: (T^[N] (maxMixed k).val).trace.re ≤ α ^ N
  have hUpper : ∀ N : ℕ, (T^[N] (maxMixed k).val).trace.re ≤ α ^ N := by
    intro N
    induction N with
    | zero =>
        simp [(maxMixed k).prop.2]
    | succ N ih =>
        rw [Function.iterate_succ_apply']
        set S : Operator k := T^[N] (maxMixed k).val
        have hS_psd : S.PosSemidef := hT_iter_psd N (maxMixed k).prop.1
        set inp_S : Operator (n * m + k) := tensor (tensorPower ρ.val m) S
        set B_s : Operator 1 := partialTraceRight (prot.branch inp_S success)
        have hBs_eq : B_s = (detectProtocol oneRound prot success N).branch
            (tensorPower ρ.val ((N + 1) * m)) 0 :=
          (branch_detectProtocol ρ oneRound prot success N).symm
        have hBs_psd : B_s.PosSemidef :=
          partialTraceRight_posSemidef
            (branch_posSemidef prot (tensor_posSemidef hρm_psd hS_psd) success)
        have hBs_bound : (target.val * B_s).trace.re ≤ u' * B_s.trace.re := by
          rw [hBs_eq]
          exact hu'_all ((N + 1) * m) 2 (detectProtocol oneRound prot success N) 0
        have hMBs_le : (M * B_s).trace.re ≤ α * B_s.trace.re := by
          have happ := (abs_le.mp (hM_approx hBs_psd)).2
          have hBs_nn : 0 ≤ B_s.trace.re := posSemidef_trace_re_nonneg hBs_psd
          have h1 : (1 / L) * (target.val * B_s).trace.re ≤ (1 / L) * (u' * B_s.trace.re) :=
            mul_le_mul_of_nonneg_left hBs_bound (by positivity)
          have h2 : (1 / L) * (u' * B_s.trace.re) + ((L - 1) / (2 * L)) * B_s.trace.re +
              ε * B_s.trace.re = α_low * B_s.trace.re := by
            simp only [α_low, g]; ring
          have h3 : α_low * B_s.trace.re ≤ α * B_s.trace.re :=
            mul_le_mul_of_nonneg_right hα_gt_low.le hBs_nn
          linarith
        have htr_TS : (T S).trace.re =
            (M * B_s).trace.re +
              α * ∑ b ∈ Finset.univ.erase success, (prot.branch inp_S b).trace.re := by
          have hT_eq : T S = ∑ b : Fin records₀, (K b).branch (prot.branch inp_S b) 0 :=
            branch_bind prot K inp_S 0
          have htr_sum : (T S).trace =
              ∑ b : Fin records₀, ((K b).branch (prot.branch inp_S b) 0).trace := by
            rw [hT_eq, Matrix.trace_sum]
          rw [← Finset.add_sum_erase _ _ (Finset.mem_univ success)] at htr_sum
          have hsucc_tr : ((K success).branch (prot.branch inp_S success) 0).trace = (M * B_s).trace := by
            simp only [K, ↓reduceIte, measProt, M, B_s]
            exact trace_branch_measureM_zero hc₁₂ p₁ p₂ p₃ _ _ _ _
          have hother_tr : ∀ b ∈ Finset.univ.erase success,
              ((K b).branch (prot.branch inp_S b) 0).trace = (α : ℂ) * (prot.branch inp_S b).trace := by
            intro b hb
            have hne : b ≠ success := (Finset.mem_erase.mp hb).1
            simp only [K, hne, ↓reduceIte, branch_bind, Fin.sum_univ_one, branch_discardFirst,
              branch_dyadicCoin_zero s c_α hc_α, Matrix.trace_smul, smul_eq_mul,
              partialTraceLeft_trace, α]
          rw [hsucc_tr, Finset.sum_congr rfl hother_tr, ← Finset.mul_sum] at htr_sum
          have hre := congrArg Complex.re htr_sum
          simpa [Complex.add_re, Complex.mul_re, Complex.ofReal_re, Complex.ofReal_im] using hre
        have htot_tr : B_s.trace.re +
            ∑ b ∈ Finset.univ.erase success, (prot.branch inp_S b).trace.re = S.trace.re := by
          have hsum := sum_branch_trace prot inp_S
          rw [← Finset.add_sum_erase _ _ (Finset.mem_univ success)] at hsum
          have hinp_tr : inp_S.trace = S.trace := by
            simp [inp_S, tensor_trace, hρm_tr]
          rw [hinp_tr] at hsum
          have hre := congrArg Complex.re hsum
          have hBs_tr : B_s.trace = (prot.branch inp_S success).trace := partialTraceRight_trace _
          rw [hBs_tr]
          simpa [Complex.add_re] using hre
        have hstep : (T S).trace.re ≤ α * S.trace.re := by
          rw [htr_TS, show ∑ b ∈ Finset.univ.erase success, (prot.branch inp_S b).trace.re =
            S.trace.re - B_s.trace.re by linarith]
          nlinarith
        calc
          (T S).trace.re ≤ α * S.trace.re := hstep
          _ ≤ α * α ^ N := mul_le_mul_of_nonneg_left ih hα_pos.le
          _ = α ^ (N + 1) := by rw [pow_succ']
  -- 6. Lower bound: T η.val = c • η.val with c > α
  have hMσ_ge : α_high ≤ (M * σ₀.val).trace.re := by
    have happ := (abs_le.mp (hM_approx σ₀.prop.1)).1
    have hσ_tr : σ₀.val.trace.re = 1 := by rw [σ₀.prop.2, Complex.one_re]
    rw [hσ_tr] at happ
    have hrew : (1 / L) * f + (L - 1) / (2 * L) * 1 - ε * 1 = α_high := by
      simp only [α_high, g]; ring
    linarith
  set q_rest : ℝ := ∑ b ∈ Finset.univ.erase success, branchProbability (prot.branch inp_η b)
  set c : ℝ := p * (M * σ₀.val).trace.re + α * q_rest
  have htot_η : p + q_rest = 1 := by
    have hsum := sum_branch_trace prot inp_η
    rw [← Finset.add_sum_erase _ _ (Finset.mem_univ success)] at hsum
    have hinp_tr : inp_η.trace = 1 := by
      simp [inp_η, tensor_trace, hρm_tr, η.prop.2]
    rw [hinp_tr] at hsum
    have hre := congrArg Complex.re hsum
    simpa [p, q_rest, branchProbability, Complex.add_re] using hre
  have hc_gt_α : α < c := by
    have h1 : α * p < p * (M * σ₀.val).trace.re := by
      have : α < (M * σ₀.val).trace.re := lt_of_lt_of_le hα_lt_high hMσ_ge
      nlinarith
    have h2 : c = p * (M * σ₀.val).trace.re + α * (1 - p) := by
      dsimp only [c]; rw [show q_rest = 1 - p by linarith]
    linarith
  have hT_η : T η.val = c • η.val := by
    have hT_eq : T η.val = ∑ b : Fin records₀, (K b).branch (prot.branch inp_η b) 0 :=
      branch_bind prot K inp_η 0
    rw [hT_eq, ← Finset.add_sum_erase _ _ (Finset.mem_univ success)]
    have hsucc_term : (K success).branch (prot.branch inp_η success) 0 =
        (p * (M * σ₀.val).trace.re) • η.val := by
      simp only [K, ↓reduceIte, measProt, hprot_succ]
      rw [branch_real_smul, branch_measureM_tensor hc₁₂ p₁ p₂ p₃ _ _ _ σ₀.val η.val]
      have him : (M * σ₀.val).trace = ((M * σ₀.val).trace.re : ℂ) :=
        Complex.ext rfl (hM_im σ₀.prop.1)
      change p • ((M * σ₀.val).trace • η.val) = _
      rw [him]
      ext i j
      simp [Complex.real_smul, mul_assoc]
    have hother_term : ∀ b ∈ Finset.univ.erase success,
        (K b).branch (prot.branch inp_η b) 0 = (α * branchProbability (prot.branch inp_η b)) • η.val := by
      intro b hb
      have hne : b ≠ success := (Finset.mem_erase.mp hb).1
      set Ab : Operator (1 + k) := prot.branch inp_η b
      have hAb_psd : Ab.PosSemidef :=
        branch_posSemidef prot (tensor_posSemidef hρm_psd η.prop.1) b
      by_cases hpos : 0 < branchProbability Ab
      · obtain ⟨τ, hτ⟩ := hprot_ret b hpos
        simp only [K, hne, ↓reduceIte, branch_bind, Fin.sum_univ_one, branch_discardFirst,
          branch_dyadicCoin_zero s c_α hc_α]
        change ((α : ℝ) : ℂ) • partialTraceLeft Ab = _
        have hτ' : Ab = branchProbability Ab • tensor τ.val η.val := hτ
        conv_lhs => rw [hτ']
        rw [partialTraceLeft_real_smul, partialTraceLeft_tensor, τ.prop.2, one_smul]
        ext i j
        simp [Complex.real_smul, mul_assoc]
      · have hzero : branchProbability Ab = 0 :=
          le_antisymm (le_of_not_gt hpos) (posSemidef_trace_re_nonneg hAb_psd)
        have hAb0 : Ab = 0 := posSemidef_eq_zero_of_trace_re_eq_zero hAb_psd hzero
        change (K b).branch Ab 0 = (α * branchProbability Ab) • η.val
        rw [hzero, hAb0, branch_zero, mul_zero, zero_smul]
    rw [hsucc_term, Finset.sum_congr rfl hother_term, ← Finset.sum_smul, ← Finset.mul_sum,
      ← add_smul]
  have hT_iter_η : ∀ N : ℕ, T^[N] η.val = (c ^ N) • η.val := by
    intro N
    induction N with
    | zero => simp
    | succ N ih =>
        rw [Function.iterate_succ_apply', ih, hT_rsmul, hT_η, smul_smul, pow_succ]
  -- 7. Exponential contradiction via monotonicity and Bernoulli's inequality
  have hLower_le_Upper : ∀ N : ℕ, (1 / (2 ^ k : ℝ)) * c ^ N ≤ α ^ N := by
    intro N
    have hdiff_psd : (T^[N] ((maxMixed k).val - (1 / (2 ^ k : ℝ)) • η.val)).PosSemidef :=
      hT_iter_psd N (maxMixed_sub_scaled_posSemidef η)
    have hdiff_nn : 0 ≤ (T^[N] ((maxMixed k).val - (1 / (2 ^ k : ℝ)) • η.val)).trace.re :=
      posSemidef_trace_re_nonneg hdiff_psd
    rw [hT_iter_sub, hT_iter_rsmul, hT_iter_η, Matrix.trace_sub, Complex.sub_re,
      Matrix.trace_smul, Matrix.trace_smul, η.prop.2] at hdiff_nn
    simp only [Complex.real_smul, Complex.mul_re, Complex.ofReal_re, Complex.ofReal_im,
      mul_one, mul_zero, sub_zero] at hdiff_nn
    have hU := hUpper N
    linarith
  set δ : ℝ := c / α - 1
  have hδ_pos : 0 < δ := by
    dsimp only [δ]
    have : 1 < c / α := (one_lt_div hα_pos).mpr hc_gt_α
    linarith
  obtain ⟨N, hN⟩ := exists_nat_gt ((2 ^ k : ℝ) / δ)
  have hpow_le : (c / α) ^ N ≤ (2 ^ k : ℝ) := by
    have h1 := hLower_le_Upper N
    have h2k_pos : (0 : ℝ) < 2 ^ k := by positivity
    have hαN_pos : 0 < α ^ N := pow_pos hα_pos N
    rw [div_pow, div_le_iff₀ hαN_pos]
    have hmul := mul_le_mul_of_nonneg_left h1 h2k_pos.le
    have hcancel : (2 ^ k : ℝ) * (1 / (2 ^ k : ℝ) * c ^ N) = c ^ N := by
      field_simp [h2k_pos.ne']
    linarith
  have hbern : 1 + (N : ℝ) * δ ≤ (c / α) ^ N := by
    have h1 : 1 + δ = c / α := by simp [δ]
    rw [← h1]
    exact one_add_mul_le_pow (by linarith) N
  have hNδ : (2 ^ k : ℝ) < (N : ℝ) * δ := (div_lt_iff₀ hδ_pos).mp hN
  linarith

end Internal

end

end PC001423

open PC001423 in
/-- Impossibility alternative of PC-001423. -/
theorem noExactCatalyticActivation {n k : ℕ} (ρ : State n) (η : State k) (target : State 1)
    (hBound : IsAsymptoticallyBound ρ) (hCatalyst : η.val ∉ stabilizerPolytope k)
    (hTarget : IsPureNonstabilizer target) :
    ¬ CatalyticallyDistills ρ η target := by
  let _ := hCatalyst
  exact PC001423.Internal.main_impossibility ρ η target hBound hTarget
