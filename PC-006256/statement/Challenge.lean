import Mathlib

open scoped BigOperators ContDiff

namespace MagneticBilliards

noncomputable section

/-- The Euclidean plane is ℂ, with the real coordinate first. -/
abbrev PhasePoint := ℂ × ℂ

/-- A smooth Jordan billiard table. Its boundary parameter runs once around the curve on [0, 1). -/
structure Table where
  interior : Set ℂ
  isOpen_interior : IsOpen interior
  isBounded_interior : Bornology.IsBounded interior
  isConnected_interior : IsConnected interior
  boundary : ℝ → ℂ
  boundary_periodic : Function.Periodic boundary 1
  boundary_simple : Set.InjOn boundary (Set.Ico 0 1)
  boundary_smooth : ContDiff ℝ ∞ boundary
  boundary_regular : ∀ s, deriv boundary s ≠ 0
  boundary_image : Set.range boundary = frontier interior

def Circular (T : Table) : Prop :=
  ∃ (c : ℂ) (r : ℝ), 0 < r ∧ Set.range T.boundary = Metric.sphere c r

def dot (v w : ℂ) : ℝ := v.re * w.re + v.im * w.im

def quarterTurn (v : ℂ) : ℂ := Complex.I * v

def rotate (θ : ℝ) (v : ℂ) : ℂ := (⟨Real.cos θ, Real.sin θ⟩ : ℂ) * v

/-- Free flow for the counterclockwise field convention, with signed time t. -/
def freeFlow (β : ℝ) (p : PhasePoint) (t : ℝ) : PhasePoint :=
  let v := rotate (β * t) p.2
  (p.1 + β⁻¹ • (quarterTurn p.2 - quarterTurn v), v)

def tangent (T : Table) (s : ℝ) : ℂ := deriv T.boundary s

def RegularImpact (T : Table) (s : ℝ) (v : ℂ) : Prop :=
  ‖v‖ = 1 ∧ dot v (quarterTurn (tangent T s)) ≠ 0

/-- Specular reflection preserves the tangential component and reverses the normal component. -/
def reflect (T : Table) (s : ℝ) (v : ℂ) : ℂ :=
  let w := tangent T s
  (2 * dot v w / dot w w) • w - v

/-- Follow the free orbit from a transverse impact in either time direction, through the
interior. The other endpoint can be interior, a transverse impact, or the starting point at t=0. -/
def ArcFromImpact (T : Table) (β s : ℝ) (v : ℂ) (t : ℝ) : Prop :=
  let p : PhasePoint := (T.boundary s, v)
  let q := freeFlow β p t
  RegularImpact T s v ∧
    (∀ u ∈ Set.Ioo (min 0 t) (max 0 t), (freeFlow β p u).1 ∈ T.interior) ∧
    (t = 0 ∨ q.1 ∈ T.interior ∨ ∃ s', q.1 = T.boundary s' ∧ RegularImpact T s' q.2)

def collisionPhase (T : Table) (β : ℝ) : Set PhasePoint :=
  {p | ∃ s v t, ArcFromImpact T β s v t ∧ p = freeFlow β (T.boundary s, v) t}

def sweptRegion (T : Table) (β : ℝ) : Set ℂ := Prod.fst '' collisionPhase T β

/-- Invariance on each free arc and across each transverse reflection. -/
def IsFirstIntegral (T : Table) (β : ℝ) (Φ : PhasePoint → ℝ) : Prop :=
  (∀ s v t, ArcFromImpact T β s v t → Φ (freeFlow β (T.boundary s, v) t) = Φ (T.boundary s, v)) ∧
  (∀ s v, RegularImpact T s v → Φ (T.boundary s, reflect T s v) = Φ (T.boundary s, v))

def polynomialValue (N : ℕ) (a : ℕ → ℕ → ℂ → ℝ) (p : PhasePoint) : ℝ :=
  ∑ i ∈ Finset.range (N + 1), ∑ j ∈ Finset.range (N + 1 - i),
    a i j p.1 * p.2.re ^ i * p.2.im ^ j

end

end MagneticBilliards

open MagneticBilliards in
/-- For every positive field magnitude, a smooth noncircular table has only constant
polynomial first integrals on its transverse collision phase space. -/
theorem polynomial_integral_constant_of_noncircular
    (T : Table) (β : ℝ) (hβ : 0 < β) (hTable : ¬ Circular T)
    (N : ℕ) (a : ℕ → ℕ → ℂ → ℝ)
    (hSmooth : ∀ i j, i + j ≤ N → ContDiffOn ℝ ∞ (a i j) (closure (sweptRegion T β)))
    (hInvariant : IsFirstIntegral T β (polynomialValue N a)) :
    ∀ p ∈ collisionPhase T β, ∀ q ∈ collisionPhase T β,
      polynomialValue N a p = polynomialValue N a q := by sorry
