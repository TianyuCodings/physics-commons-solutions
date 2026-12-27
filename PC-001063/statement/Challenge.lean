import Mathlib

open Filter
open scoped BigOperators ENNReal Topology

namespace QuantumMassProduction

noncomputable section

abbrev BitString (n : ℕ) := Fin n → Bool
abbrev QubitMatrix (n : ℕ) := Matrix (BitString n) (BitString n) ℂ

/-- The gates used on a system of `n` wires. The CNOT control and target are distinct. -/
inductive Gate (n : ℕ) where
  | single (wire : Fin n) (U : Matrix.unitaryGroup Bool ℂ)
  | cnot (control target : Fin n) (distinct : control ≠ target)

/-- Rows index output bit strings and columns index input bit strings. -/
def gateMatrix {n : ℕ} (gate : Gate n) : QubitMatrix n := by
  classical
  exact match gate with
  | .single wire U => fun output input =>
      if ∀ j : Fin n, j ≠ wire → output j = input j then
        (U : Matrix Bool Bool ℂ) (output wire) (input wire)
      else 0
  | .cnot control target _ => fun output input =>
      if ∀ j : Fin n, output j = (if j = target then Bool.xor (input j) (input control)
        else input j) then 1 else 0

/-- The head of the list acts first. -/
def circuitMatrix {n : ℕ} : List (Gate n) → QubitMatrix n
  | [] => 1
  | gate :: rest => circuitMatrix rest * gateMatrix gate

def cnotCount {n : ℕ} : List (Gate n) → ℕ
  | [] => 0
  | .single _ _ :: rest => cnotCount rest
  | .cnot _ _ _ :: rest => cnotCount rest + 1

/-- Entries of `U` tensored with itself `r` times in register order. -/
def parallelPower {n : ℕ} (U : QubitMatrix n) (r : ℕ) : QubitMatrix (r * n) :=
  fun output input => ∏ k : Fin r,
    U (fun j => output (finProdFinEquiv (k, j))) (fun j => input (finProdFinEquiv (k, j)))

/-- A single global phase works on all inputs, and every ancillary output is reset to zero. -/
def cleanImplements {n a : ℕ} (circuit : List (Gate (n + a))) (V : QubitMatrix n) : Prop := by
  classical
  exact ∃ phase : ℂ, ‖phase‖ = 1 ∧
    ∀ (input : BitString n) (output : BitString (n + a)),
      circuitMatrix circuit output (Fin.addCases input (fun _ => false)) =
        if ∀ j : Fin a, output (Fin.natAdd n j) = false then
          phase * V (fun j => output (Fin.castAdd a j)) input
        else 0

/-- The minimum gate count over all exact implementations with clean ancillary wires.
    The infimum of an empty set is infinity. -/
def cnotCost {n : ℕ} (V : QubitMatrix n) : ℝ≥0∞ :=
  sInf {cost | ∃ (a : ℕ) (circuit : List (Gate (n + a))),
    cleanImplements circuit V ∧ cost = (cnotCount circuit : ℝ≥0∞)}

end

end QuantumMassProduction

open QuantumMassProduction in
theorem amortized_cnot_polynomial :
    ∃ K d : ℕ, ∀ (n : ℕ) (U : Matrix.unitaryGroup (BitString n) ℂ),
      ∃ L : ℝ≥0∞, L ≤ ((K * (n + 1) ^ d : ℕ) : ℝ≥0∞) ∧
        Tendsto (fun r : ℕ =>
          cnotCost (parallelPower (U : QubitMatrix n) (r + 1)) / ((r + 1 : ℕ) : ℝ≥0∞))
          atTop (𝓝 L) := by sorry
