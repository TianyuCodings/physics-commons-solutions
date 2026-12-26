import Mathlib

open Matrix
open scoped BigOperators ComplexOrder

namespace ElectromagneticQCQP

noncomputable section

abbrev Polarization (n : ℕ) := Fin n → ℂ
abbrev ResponseMatrix (n : ℕ) := Matrix (Fin n) (Fin n) ℂ

/-- The residual of complex power balance in pixel `i`. Its real and imaginary parts both vanish. -/
def localPowerResidual {n : ℕ} (U : ResponseMatrix n) (b x : Polarization n)
    (i : Fin n) : ℂ :=
  star (x i) * (b i - (U *ᵥ x) i)

/-- Extinguished power with the common positive conversion factor absorbed into the units. -/
def extinction {n : ℕ} (b x : Polarization n) : ℝ :=
  (∑ i : Fin n, star (b i) * x i).im

def lagrangian {n : ℕ} (U : ResponseMatrix n) (b μ x : Polarization n) : ℝ :=
  extinction b x + (∑ i : Fin n, star (μ i) * localPowerResidual U b x i).re

/-- `none` indexes the constant coordinate of the homogenized polarization. -/
abbrev LiftedMatrix (n : ℕ) := Matrix (Option (Fin n)) (Option (Fin n)) ℂ

def LiftedFeasible {n : ℕ} (U : ResponseMatrix n) (b : Polarization n)
    (Y : LiftedMatrix n) : Prop :=
  Y.PosSemidef ∧ Y none none = 1 ∧
    ∀ i : Fin n, b i * Y none (some i) = ∑ j : Fin n, U i j * Y (some j) (some i)

def liftedExtinction {n : ℕ} (b : Polarization n) (Y : LiftedMatrix n) : ℝ :=
  (∑ i : Fin n, star (b i) * Y (some i) none).im

def offDiagonalRowSum {n : ℕ} (U : ResponseMatrix n) (i : Fin n) : ℝ :=
  ∑ j ∈ Finset.univ.erase i, ‖U i j‖

end

end ElectromagneticQCQP

open ElectromagneticQCQP in
/-- For fixed normalized diagonal bound `M`, a coupling radius independent of the number
of pixels suffices for exact extinction bounds, attained by the full-material field. -/
theorem weak_coupling_extinction_exact (M : ℝ) (hM : 1 ≤ M) :
    ∃ η : ℝ, 0 < η ∧ η < 1 ∧
      ∀ (n : ℕ), 0 < n → ∀ (U : ResponseMatrix n) (b : Polarization n),
        Uᵀ = U →
        (∀ i : Fin n, 1 ≤ -(U i i).im ∧ ‖U i i‖ ≤ M) →
        (∀ i : Fin n, offDiagonalRowSum U i ≤ η) →
        (∀ i : Fin n, 1 ≤ ‖b i‖ ∧ ‖b i‖ ≤ 2) →
        ∃ x₀ μ : Polarization n, U *ᵥ x₀ = b ∧
          (∀ x : Polarization n, lagrangian U b μ x ≤ extinction b x₀) ∧
          (∀ Y : LiftedMatrix n, LiftedFeasible U b Y →
            liftedExtinction b Y ≤ extinction b x₀) := by sorry
