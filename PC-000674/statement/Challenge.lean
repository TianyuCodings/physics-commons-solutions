import Mathlib

open MeasureTheory

namespace PC000674

abbrev Plane := EuclideanSpace ℝ (Fin 2)

/-- The first coordinate is the center and the second is its velocity. -/
abbrev MarkedPoint := Plane × Plane

/-- Particle labels play no role in the law of a configuration. -/
structure Configuration where
  particles : Set MarkedPoint

/-- The counting σ-algebra of marked configurations. -/
instance : MeasurableSpace Configuration :=
  MeasurableSpace.generateFrom
    {E | ∃ (B : Set MarkedPoint) (n : ENat), MeasurableSet B ∧
      E = {C : Configuration | (C.particles ∩ B).encard = n}}

def Admissible (m M : ℝ) (C : Configuration) : Prop :=
  C.particles.Nonempty ∧
  (∀ K : Set Plane, IsCompact K → (C.particles ∩ Prod.fst ⁻¹' K).Finite) ∧
  (∀ p ∈ C.particles, m ≤ ‖p.2‖ ∧ ‖p.2‖ ≤ M) ∧
  (∀ p ∈ C.particles, ∀ q ∈ C.particles, p ≠ q →
    p.2 ≠ q.2 ∧ ∀ t : ℝ, 1 ≤ ‖(p.1 + t • p.2) - (q.1 + t • q.2)‖)

noncomputable def translate (a : Plane) (C : Configuration) : Configuration :=
  ⟨(fun p : MarkedPoint => (p.1 + a, p.2)) '' C.particles⟩

def rotate (R : Plane ≃ₗᵢ[ℝ] Plane) (C : Configuration) : Configuration :=
  ⟨(fun p : MarkedPoint => (R p.1, R p.2)) '' C.particles⟩

noncomputable def advance (t : ℝ) (C : Configuration) : Configuration :=
  ⟨(fun p : MarkedPoint => (p.1 + t • p.2, p.2)) '' C.particles⟩

def TranslationErgodic (μ : Measure Configuration) : Prop :=
  ∀ E : Set Configuration, MeasurableSet E →
    (∀ a : Plane, translate a ⁻¹' E = E) → μ E = 0 ∨ μ E = 1

end PC000674

open PC000674 in
theorem exists_stationary_isotropic_disk_gas :
    ∃ (m M : ℝ) (μ : Measure Configuration),
      0 < m ∧ m < M ∧ IsProbabilityMeasure μ ∧
      (∀ᵐ C ∂μ, Admissible m M C) ∧
      (∀ a : Plane, MeasurePreserving (PC000674.translate a) μ μ) ∧
      (∀ R : Plane ≃ₗᵢ[ℝ] Plane, R.toLinearEquiv.toLinearMap.det = 1 →
        MeasurePreserving (PC000674.rotate R) μ μ) ∧
      (∀ t : ℝ, MeasurePreserving (PC000674.advance t) μ μ) ∧
      TranslationErgodic μ := by sorry
