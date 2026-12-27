import Mathlib

open scoped ENNReal

namespace QuantumMassProduction

noncomputable section

/-- A ket in the computational basis of a register whose wires are indexed by `ι`. -/
abbrev Ket (ι : Type) := (ι → Bool) → ℂ

structure PureState (m : ℕ) where
  amplitude : Ket (Fin m)
  normalized : ∑ x : Fin m → Bool, Complex.normSq (amplitude x) = 1

inductive Gate (ι : Type) where
  | single (wire : ι) (matrix : Matrix.unitaryGroup Bool ℂ)
  | cnot (control target : ι) (distinct : control ≠ target)

/-- The amplitude at output string `x` is obtained from its input strings. CNOT is
its own inverse, so the same controlled flip gives the input string in its case. -/
def Gate.apply {ι : Type} [DecidableEq ι] (gate : Gate ι) (ket : Ket ι) : Ket ι :=
  fun x => match gate with
  | .single q U => ∑ b : Bool, U.val (x q) b * ket (Function.update x q b)
  | .cnot c t _ => ket (if x c then Function.update x t (!(x t)) else x)

def Gate.isCnot {ι : Type} : Gate ι → Bool
  | .single _ _ => false
  | .cnot _ _ _ => true

def zeroKet (ι : Type) [Fintype ι] : Ket ι :=
  fun x => if ∀ q : ι, x q = false then 1 else 0

/-- Output wires are indexed by (copy, qubit), with a separate set of ancilla wires. -/
abbrev Wire (m r a : ℕ) := (Fin r × Fin m) ⊕ Fin a

/-- Amplitudes of the tensor power with the ancillas in the all-zero basis state. -/
def cleanCopyKet {m : ℕ} (ψ : PureState m) (r a : ℕ) : Ket (Wire m r a) :=
  fun x =>
    if ∀ k : Fin a, x (.inr k) = false then
      ∏ i : Fin r, ψ.amplitude (fun q => x (.inl (i, q)))
    else 0

/-- Minimum CNOT count over all finite exact preparations with any finite number of
clean ancillas. The empty infimum is `⊤`. -/
def cnotCost {m : ℕ} (ψ : PureState m) (r : ℕ) : ℝ≥0∞ :=
  sInf {cost | ∃ a : ℕ, ∃ gates : List (Gate (Wire m r a)),
    gates.foldl (fun ket gate => gate.apply ket) (zeroKet (Wire m r a)) = cleanCopyKet ψ r a ∧
    cost = (gates.countP Gate.isCnot : ℝ≥0∞)}

end

end QuantumMassProduction

open QuantumMassProduction in
/-- A single polynomial majorant for the limiting upper cost per copy, uniformly over states. -/
theorem uniform_polynomial_amortized_cnot_cost :
    ∃ K d : ℕ, ∀ (m : ℕ) (ψ : PureState m),
      Filter.limsup (fun r : ℕ => cnotCost ψ (r + 1) / (↑(r + 1) : ℝ≥0∞)) Filter.atTop ≤
        ↑(K * (m + 1) ^ d) := by sorry
