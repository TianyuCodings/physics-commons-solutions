import Mathlib

open scoped BigOperators
open Classical

noncomputable section

namespace ToricBoson

abbrev CodeSite (L : ℕ) := Fin L × Fin L
abbrev BathSite (L : ℕ) := Fin (3 * L) × Fin (3 * L) × Fin (3 * L)
abbrev SpinState (L : ℕ) := CodeSite L → Bool
abbrev Occupation (L : ℕ) := BathSite L → ℕ
abbrev BasisState (L : ℕ) := SpinState L × Occupation L
abbrev CoreState (L : ℕ) := BasisState L →₀ ℂ

def periodicSuccessor {L : ℕ} (x : Fin L) : Fin L :=
  ⟨(x.val + 1) % L, Nat.mod_lt _ (Nat.zero_lt_of_lt x.isLt)⟩

def layerSite {L : ℕ} (p : CodeSite L) : BathSite L :=
  (⟨L + p.1.val, by
    have := p.1.isLt
    omega⟩,
   ⟨L + p.2.val, by
    have := p.2.isLt
    omega⟩,
   ⟨L + L / 2, by
    have := p.1.isLt
    omega⟩)

def adjacent {L : ℕ} (r s : BathSite L) : Prop :=
  Int.natAbs ((r.1.val : ℤ) - s.1.val) +
    Int.natAbs ((r.2.1.val : ℤ) - s.2.1.val) +
    Int.natAbs ((r.2.2.val : ℤ) - s.2.2.val) = 1

def flipSpin {L : ℕ} (s : SpinState L) (i : CodeSite L) : SpinState L :=
  Function.update s i (!(s i))

def zPhase (b : Bool) : ℂ := if b then -1 else 1

def yPhase (b : Bool) : ℂ := Complex.I * zPhase b

/-- Apply the Pauli X operator at site i. -/
def spinX {L : ℕ} (i : CodeSite L) (ψ : CoreState L) : CoreState L :=
  ψ.sum fun c z => Finsupp.single (flipSpin c.1 i, c.2) z

/-- Apply Z, Y, Z, Y counterclockwise starting at the lower-left corner. -/
def plaquette {L : ℕ} (p : CodeSite L) (ψ : CoreState L) : CoreState L :=
  let bottomRight : CodeSite L := (periodicSuccessor p.1, p.2)
  let topRight : CodeSite L := (periodicSuccessor p.1, periodicSuccessor p.2)
  let topLeft : CodeSite L := (p.1, periodicSuccessor p.2)
  ψ.sum fun c z =>
    let s := c.1
    let phase := zPhase (s p) * yPhase (s bottomRight) * zPhase (s topRight) * yPhase (s topLeft)
    let flipped := flipSpin (flipSpin s bottomRight) topLeft
    Finsupp.single (flipped, c.2) (phase * z)

def annihilate {L : ℕ} (r : BathSite L) (ψ : CoreState L) : CoreState L :=
  ψ.sum fun c z =>
    let n := c.2 r
    let occupation := Function.update c.2 r (n - 1)
    Finsupp.single (c.1, occupation) (Complex.ofReal (Real.sqrt (n : ℝ)) * z)

def inner {L : ℕ} (ψ φ : CoreState L) : ℂ :=
  ψ.sum fun c z => (star z) * φ c

def normSquared {L : ℕ} (ψ : CoreState L) : ℝ := (inner ψ ψ).re

/-- Quadratic form of the full spin–boson Hamiltonian on the finite occupation core. -/
def energyForm {L : ℕ} (t A J : ℝ) (ε : CodeSite L → ℝ) (ψ : CoreState L) : ℝ :=
  let aψ := fun r : BathSite L => annihilate r ψ
  let bath := 6 * t * (∑ r : BathSite L, normSquared (aψ r)) -
    t * (∑ r : BathSite L, ∑ s : BathSite L,
      if adjacent r s then (inner (aψ r) (aψ s)).re else 0)
  let code := -J * (∑ p : CodeSite L, (inner ψ (plaquette p ψ)).re)
  let displacement := 2 * A * (∑ p : CodeSite L, (inner (plaquette p ψ) (aψ (layerSite p))).re)
  let perturbation := 2 * (∑ i : CodeSite L, ε i * (inner (spinX i ψ) (aψ (layerSite i))).re)
  bath + code + displacement + perturbation

/-- The k-th min–max level for positive k, with k = 1 for the ground energy. -/
def eigenvalue {L : ℕ} (k : ℕ) (t A J : ℝ) (ε : CodeSite L → ℝ) : ℝ :=
  sInf { e : ℝ | ∃ frame : Fin k → CoreState L,
    (∀ i j, inner (frame i) (frame j) = if i = j then 1 else 0) ∧
    ∀ z : Fin k → ℂ,
      let ψ : CoreState L := ∑ i, z i • frame i
      energyForm t A J ε ψ ≤ e * normSquared ψ }

end ToricBoson

open ToricBoson in
theorem uniformGroundStateStability (t A J : ℝ) (ht : 0 < t) (hA : A ≠ 0) (hJ : 0 < J) :
    ∃ ε₀ : ℝ, 0 < ε₀ ∧
      ∀ n : ℕ, ∃ C : ℝ, 0 ≤ C ∧
        ∀ L : ℕ, 2 ≤ L → Even L →
          ∀ ε : CodeSite L → ℝ, (∀ i, |ε i| ≤ ε₀) →
            eigenvalue 4 t A J ε - eigenvalue 1 t A J ε ≤ C / (L : ℝ) ^ n := by sorry
