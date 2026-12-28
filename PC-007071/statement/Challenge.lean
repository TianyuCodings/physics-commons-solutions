import Mathlib

open MeasureTheory
open scoped BigOperators InnerProductSpace

namespace PC007071

noncomputable section

abbrev Ket (d : ℕ) := EuclideanSpace ℂ (Fin d)
abbrev Ray (d : ℕ) := Projectivization ℂ (Ket d)
abbrev QuantumBasis (d : ℕ) := OrthonormalBasis (Fin d) ℂ (Ket d)

def basisRay {d : ℕ} (b : QuantumBasis d) (i : Fin d) : Ray d :=
  Projectivization.mk ℂ (b i) (b.orthonormal.ne_zero i)

def basisRays {d : ℕ} (b : QuantumBasis d) : Finset (Ray d) := by
  classical
  exact Finset.univ.image (basisRay b)

/-- An unordered rank-one projective measurement, insensitive to basis-vector phases. -/
abbrev BasisMeasurement (d : ℕ) := {m : Finset (Ray d) // ∃ b : QuantumBasis d, basisRays b = m}

def measurementOfBasis {d : ℕ} (b : QuantumBasis d) : BasisMeasurement d :=
  ⟨basisRays b, ⟨b, rfl⟩⟩

def outcomeOfBasis {d : ℕ} (b : QuantumBasis d) (i : Fin d) : ↥(measurementOfBasis b).val := by
  classical
  refine ⟨basisRay b i, ?_⟩
  change basisRay b i ∈ Finset.univ.image (basisRay b)
  exact Finset.mem_image_of_mem _ (Finset.mem_univ i)

structure OntologicalModel (d : ℕ) (Λ : Type) [MeasurableSpace Λ] where
  preparation : Ray d → Measure Λ
  probability : ∀ ψ, IsProbabilityMeasure (preparation ψ)
  response : (m : BasisMeasurement d) → ↥m.val → Λ → ℝ
  measurableResponse : ∀ m i, Measurable (response m i)
  nonnegativeResponse : ∀ m i ω, 0 ≤ response m i ω
  normalizedResponse : ∀ (m : BasisMeasurement d) ω, ∑ i : ↥m.val, response m i ω = 1
  bornRule : ∀ (v : Ket d) (hv : v ≠ 0), ‖v‖ = 1 → ∀ (b : QuantumBasis d) (i : Fin d),
    ∫ ω, response (measurementOfBasis b) (outcomeOfBasis b i) ω
      ∂(preparation (Projectivization.mk ℂ v hv)) = ‖⟪b i, v⟫_ℂ‖ ^ 2
  overlappingPair : ∃ ψ φ : Ray d, ψ ≠ φ ∧ ¬ (preparation ψ).MutuallySingular (preparation φ)
  noExclusiveEvent : ∀ (ψ : Ray d) (D : Set Λ), MeasurableSet D → 0 < preparation ψ D →
    ∃ φ : Ray d, φ ≠ ψ ∧ 0 < preparation φ D

end

end PC007071

open PC007071

/-- The existence question in at least one allowed dimension. -/
theorem exists_model_without_exclusive_events :
    ∃ d : ℕ, 3 ≤ d ∧
      ∃ (Λ : Type) (s : MeasurableSpace Λ), Nonempty (@OntologicalModel d Λ s) := by sorry
