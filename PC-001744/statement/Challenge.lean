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

open PC001744 in
theorem exists_projective_povm_steering_separation :
    ∃ dA dB : ℕ, 0 < dA ∧ 0 < dB ∧
      ∃ ρ : DensityOperator (Fin dA × Fin dB),
        HasNonmaximallyMixedMarginal ρ.val ∧
        HasLocalHiddenStateModel ρ.val { M | M.IsProjective } ∧
        ∃ settings : Set (Measurement dA), ¬ HasLocalHiddenStateModel ρ.val settings := by
  sorry
