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

end

end PC001423

open PC001423 in
/-- Impossibility alternative of PC-001423. -/
theorem noExactCatalyticActivation {n k : ℕ} (ρ : State n) (η : State k) (target : State 1)
    (hBound : IsAsymptoticallyBound ρ) (hCatalyst : η.val ∉ stabilizerPolytope k)
    (hTarget : IsPureNonstabilizer target) :
    ¬ CatalyticallyDistills ρ η target := by sorry
