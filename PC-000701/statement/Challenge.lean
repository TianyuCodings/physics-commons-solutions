import Mathlib

open scoped BigOperators

set_option autoImplicit false

namespace PC000701

abbrev PhaseSpace := (Fin 2 → ℝ) × (Fin 2 → ℝ)

def Nonresonant (ω : Fin 2 → ℝ) : Prop :=
  ∀ k : Fin 2 → ℤ, k ≠ 0 → (∑ i : Fin 2, (k i : ℝ) * ω i) ≠ 0

/-- The Hessian at zero of the two quadratic oscillator terms. -/
def HasOscillatorHessian (H : PhaseSpace → ℝ) (ω : Fin 2 → ℝ) : Prop :=
  ∀ u v : PhaseSpace,
    fderiv ℝ (fderiv ℝ H) (0 : PhaseSpace) u v =
      ∑ i : Fin 2, ω i * (u.1 i * v.1 i + u.2 i * v.2 i)

/-- The canonical convention is `(q̇, ṗ) = (∂H/∂p, -∂H/∂q)`. -/
noncomputable def hamiltonianField (H : PhaseSpace → ℝ) (z : PhaseSpace) : PhaseSpace :=
  let dH := fderiv ℝ H z
  (fun i => dH (0, Pi.single i 1), fun i => -dH (Pi.single i 1, 0))

/-- A single escape radius works for arbitrarily small starting distances. -/
def UnstableOn (H : PhaseSpace → ℝ) (r : ℝ) : Prop :=
  ∃ ε ∈ Set.Ioo (0 : ℝ) r, ∀ δ > 0,
    ∃ T > 0, ∃ γ : ℝ → PhaseSpace,
      ‖γ 0‖ < δ ∧ ε ≤ ‖γ T‖ ∧
      ∀ t ∈ Set.Icc 0 T,
        γ t ∈ Metric.ball (0 : PhaseSpace) r ∧
          HasDerivWithinAt γ (hamiltonianField H (γ t)) (Set.Icc 0 T) t

end PC000701

open PC000701 in
theorem unstable_nonresonant_elliptic_equilibrium :
    ∃ (r : ℝ) (H : PhaseSpace → ℝ) (ω : Fin 2 → ℝ),
      0 < r ∧ AnalyticOnNhd ℝ H (Metric.ball (0 : PhaseSpace) r) ∧
      fderiv ℝ H (0 : PhaseSpace) = 0 ∧ HasOscillatorHessian H ω ∧
      Nonresonant ω ∧ UnstableOn H r := by sorry
