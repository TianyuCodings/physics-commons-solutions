import Mathlib

open Function Set

namespace PC001578

abbrev Plane := ℝ × ℝ

/-- The polynomial coefficients in ascending order of powers, and the Jacobians. -/
abbrev Coefficients {k : ℕ} (degrees : Fin k → ℕ) :=
  (∀ i : Fin k, Fin (degrees i + 1) → ℝ) × (Fin k → ℝ)

/-- Fixed degrees and the absolute Jacobian of the composition. -/
def IsConservative {k : ℕ} {degrees : Fin k → ℕ} (p : Coefficients degrees) : Prop :=
  (∀ i, p.1 i (Fin.last (degrees i)) ≠ 0) ∧
    (∀ i, p.2 i ≠ 0) ∧ |∏ i : Fin k, p.2 i| = 1

abbrev ConservativeCoefficients {k : ℕ} (degrees : Fin k → ℕ) :=
  {p : Coefficients degrees // IsConservative p}

def factor {k : ℕ} {degrees : Fin k → ℕ}
    (p : Coefficients degrees) (i : Fin k) (z : Plane) : Plane :=
  ((∑ m : Fin (degrees i + 1), p.1 i m * z.1 ^ (m : ℕ)) - p.2 i * z.2, z.1)

/-- Compose the factors with the lowest index on the outside. -/
def henon {k : ℕ} {degrees : Fin k → ℕ}
    (p : ConservativeCoefficients degrees) (z : Plane) : Plane :=
  (List.finRange k).foldr (fun i w => factor p.val i w) z

abbrev OpenAnnulus := {z : Plane // 1 < z.1 ^ 2 + z.2 ^ 2 ∧ z.1 ^ 2 + z.2 ^ 2 < 4}

def HasAnnularRotationDomain (f : Plane → Plane) : Prop :=
  ∃ A : Set Plane, IsOpen A ∧ Nonempty (OpenAnnulus ≃ₜ ↥A) ∧ f '' A = A ∧
    ∀ z ∈ A, ∀ n : ℕ, 0 < n → f^[n] z ≠ z

theorem exists_annular_rotation_domain :
    ∃ (k : ℕ) (degrees : Fin k → ℕ), 0 < k ∧ (∀ i, 2 ≤ degrees i) ∧
      ∃ p : ConservativeCoefficients degrees, HasAnnularRotationDomain (henon p) := by sorry

theorem exists_open_annular_rotation_domain_family :
    ∃ (k : ℕ) (degrees : Fin k → ℕ), 0 < k ∧ (∀ i, 2 ≤ degrees i) ∧
      ∃ U : Set (ConservativeCoefficients degrees), IsOpen U ∧ U.Nonempty ∧
        ∀ p ∈ U, HasAnnularRotationDomain (henon p) := by sorry

end PC001578
