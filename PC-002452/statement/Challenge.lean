import Mathlib

open MeasureTheory

set_option autoImplicit false

namespace VlasovDisk

abbrev Plane := EuclideanSpace ℝ (Fin 2)

noncomputable def diskMass : ℝ := 3 / 10

noncomputable def cutoffEnergy : ℝ := -(1 / 10)

def angularMomentum (x v : Plane) : ℝ := x 0 * v 1 - x 1 * v 0

/-- Andréasson and Rein's Figure 1 profile, before adjusting its amplitude. -/
noncomputable def profile (E L : ℝ) : ℝ :=
  if E < cutoffEnergy then max 0 (1 - 2 * |L|) else 0

noncomputable def kernelIntegrand (ρ : Plane → ℝ) (x y : Plane) : ℝ := ρ y / ‖x - y‖

noncomputable def potential (ρ : Plane → ℝ) (x : Plane) : ℝ :=
  -(∫ y : Plane, kernelIntegrand ρ x y)

noncomputable def phaseDensity (ρ : Plane → ℝ) (x v : Plane) : ℝ :=
  profile (‖v‖ ^ 2 / 2 + potential ρ x) (angularMomentum x v)

noncomputable def unnormalizedDensity (ρ : Plane → ℝ) (x : Plane) : ℝ :=
  ∫ v : Plane, phaseDensity ρ x v

noncomputable def unnormalizedMass (ρ : Plane → ℝ) : ℝ :=
  ∫ x : Plane, unnormalizedDensity ρ x

noncomputable def massUpdate (ρ : Plane → ℝ) (x : Plane) : ℝ :=
  (diskMass / unnormalizedMass ρ) * unnormalizedDensity ρ x

/-- The domain of the normalized update on continuous compactly supported radial densities. -/
structure AdmissibleDensity (ρ : Plane → ℝ) : Prop where
  continuous : Continuous ρ
  compactSupport : HasCompactSupport ρ
  nonnegative : ∀ x, 0 ≤ ρ x
  radial : ∀ x y, ‖x‖ = ‖y‖ → ρ x = ρ y
  integrable : Integrable ρ
  mass : (∫ x : Plane, ρ x) = diskMass
  kernelIntegrable : ∀ x, Integrable (kernelIntegrand ρ x)
  phaseIntegrable : ∀ x, Integrable (phaseDensity ρ x)
  unnormalizedIntegrable : Integrable (unnormalizedDensity ρ)
  unnormalizedMassPositive : 0 < unnormalizedMass ρ

theorem figure_one_fixed_point :
    ∃ ρ : Plane → ℝ, AdmissibleDensity ρ ∧ massUpdate ρ = ρ := by
  exact (sorry)

end VlasovDisk
