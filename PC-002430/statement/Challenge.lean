import Mathlib

open scoped BigOperators ENNReal NNReal
open MeasureTheory

noncomputable section

namespace PC002430

abbrev Mode := ℤ × ℤ
abbrev FourierVector := EuclideanSpace ℂ (Fin 2)
abbrev FourierSequence := lp (fun _ : Mode => FourierVector) 2

def eigenvalue (k : Mode) : ℝ :=
  (k.1 : ℝ) ^ 2 + (k.2 : ℝ) ^ 2

/-- Bilinear dot product of a wavevector and a Fourier coefficient. -/
def modeDot (k : Mode) (z : FourierVector) : ℂ :=
  (k.1 : ℂ) * z 0 + (k.2 : ℂ) * z 1

/-- Real, mean-zero, divergence-free velocity in normalized Fourier coordinates. -/
def velocitySpace : Submodule ℝ FourierSequence where
  carrier := {a | a 0 = 0 ∧
    (∀ k : Mode, ∀ j : Fin 2, a (-k) j = star (a k j)) ∧
    (∀ k : Mode, modeDot k (a k) = 0)}
  zero_mem' := by simp [modeDot]
  add_mem' := by
    rintro a b ⟨ha₀, haReal, haDiv⟩ ⟨hb₀, hbReal, hbDiv⟩
    refine ⟨?_, ?_, ?_⟩
    · simp [ha₀, hb₀]
    · intro k j
      simp [haReal, hbReal]
    · intro k
      have h := congrArg₂ (· + ·) (haDiv k) (hbDiv k)
      simpa [modeDot, mul_add, add_assoc, add_left_comm, add_comm] using h
  smul_mem' := by
    rintro c a ⟨ha₀, haReal, haDiv⟩
    refine ⟨?_, ?_, ?_⟩
    · simp [ha₀]
    · intro k j
      simp [haReal]
    · intro k
      have h := congrArg (c • ·) (haDiv k)
      simpa [modeDot, mul_add, mul_assoc, mul_left_comm, mul_comm] using h

abbrev Velocity := ↥velocitySpace

def hasForceRegularity (f : Velocity) : Prop :=
  Summable (fun k : Mode => eigenvalue k ^ (1 / 6 : ℝ) * ‖f.val k‖ ^ 2)

abbrev Advection := Velocity → Mode → Fin 2 → ℂ

/-- Coefficients of the Leray projection of div (u ⊗ u). -/
noncomputable def advection (u : Velocity) (k : Mode) (j : Fin 2) : ℂ :=
  if k = 0 then 0 else
    let kComponent : Fin 2 → ℂ := fun r => if r = 0 then (k.1 : ℂ) else (k.2 : ℂ)
    let raw : Fin 2 → ℂ := fun r =>
      Complex.I * ∑' l : Mode, modeDot k (u.val l) * u.val (k - l) r
    raw j - kComponent j * (kComponent 0 * raw 0 + kComponent 1 * raw 1) /
      (eigenvalue k : ℂ)

/-- Recover the advection from a map representing A^(-1/2) times that advection. -/
noncomputable def preparedAdvection (F : Velocity → Velocity) : Advection :=
  fun u k j => (Real.sqrt (eigenvalue k) : ℂ) * (F u).val k j

def IsTrajectory (ν β : ℝ) (f : Velocity) (B : Advection)
    (u₀ : Velocity) (u : ℝ≥0 → Velocity) : Prop :=
  Continuous u ∧ u 0 = u₀ ∧
    ∀ (t : ℝ≥0) (k : Mode) (j : Fin 2),
      let rhs : ℝ → ℂ := fun s =>
        let v := u s.toNNReal
        f.val k j - ((ν * eigenvalue k ^ β : ℝ) : ℂ) * v.val k j - B v k j
      IntervalIntegrable rhs volume 0 (t : ℝ) ∧
        (u t).val k j = u₀.val k j + ∫ s in (0 : ℝ)..(t : ℝ), rhs s

abbrev Flow := ℝ≥0 → Velocity → Velocity

structure IsSolutionSemigroup (ν β : ℝ) (f : Velocity) (B : Advection) (S : Flow) : Prop where
  continuous : Continuous (fun x : ℝ≥0 × Velocity => S x.1 x.2)
  zero_time : ∀ u, S 0 u = u
  add_time : ∀ t s u, S (t + s) u = S t (S s u)
  solves : ∀ u, IsTrajectory ν β f B u (fun t => S t u)
  unique : ∀ u v, IsTrajectory ν β f B u v → v = fun t => S t u

structure IsAbsorbingSet (S : Flow) (K : Set Velocity) : Prop where
  bounded : Bornology.IsBounded K
  forward_invariant : ∀ t u, u ∈ K → S t u ∈ K
  absorbs : ∀ R : ℝ, 0 < R → ∃ T : ℝ≥0, ∀ u : Velocity,
    ‖u‖ ≤ R → ∀ t : ℝ≥0, T ≤ t → S t u ∈ K

abbrev LowModes (N : ℕ) :=
  {u : Velocity // ∀ k : Mode, (N : ℝ) < eigenvalue k → u.val k = 0}

abbrev HighModes (N : ℕ) :=
  {u : Velocity // ∀ k : Mode, eigenvalue k ≤ (N : ℝ) → u.val k = 0}

def graph {N : ℕ} (Φ : LowModes N → HighModes N) : Set Velocity :=
  Set.range (fun p => p.val + (Φ p).val)

def HasInertialManifold (S : Flow) : Prop :=
  ∃ (N : ℕ) (Φ : LowModes N → HighModes N) (L : ℝ≥0),
    0 < N ∧ LipschitzWith L Φ ∧
    (∀ t : ℝ≥0, S t '' graph Φ = graph Φ) ∧
    ∃ C α : ℝ, 0 < C ∧ 0 < α ∧
      ∀ u : Velocity, ∃ v ∈ graph Φ, ∀ t : ℝ≥0,
        dist (S t u) (S t v) ≤ C * Real.exp (-α * (t : ℝ)) * dist u v

end PC002430

open PC002430 in
theorem lower_hyperviscosity :
    ∃ β : ℝ, 1 < β ∧ β ≤ 17 / 12 ∧
      ∀ ν : ℝ, 0 < ν → ∀ f : Velocity, hasForceRegularity f →
        ∃ (S SPrepared : Flow) (K : Set Velocity) (F : Velocity → Velocity) (L : ℝ≥0),
          IsSolutionSemigroup ν β f advection S ∧
          IsAbsorbingSet S K ∧
          LipschitzWith L F ∧ Bornology.IsBounded (Set.range F) ∧
          (∀ u ∈ K, preparedAdvection F u = advection u) ∧
          IsSolutionSemigroup ν β f (preparedAdvection F) SPrepared ∧
          (∀ u ∈ K, ∀ t : ℝ≥0, SPrepared t u = S t u) ∧
          HasInertialManifold SPrepared := by sorry
