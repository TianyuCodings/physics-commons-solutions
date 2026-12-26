module

public import Mathlib

@[expose] public section

open Set
open scoped Matrix

namespace PC001597

abbrev Plane := EuclideanSpace ℝ (Fin 2)
abbrev BoundaryCircle := AddCircle (1 : ℝ)

/-- Ordered distinct boundary parameters, with their subspace topology. -/
abbrev Phase := {p : BoundaryCircle × BoundaryCircle // p.1 ≠ p.2}

def Phase.first (p : Phase) : BoundaryCircle := p.val.1
def Phase.second (p : Phase) : BoundaryCircle := p.val.2

abbrev BoundaryParametrization (K : Set Plane) :=
  BoundaryCircle ≃ₜ ↥(frontier K)

def boundaryPoint {K : Set Plane} (γ : BoundaryParametrization K)
    (s : BoundaryCircle) : Plane :=
  (γ s).val

def boundaryLift {K : Set Plane} (γ : BoundaryParametrization K) (s : ℝ) : Plane :=
  boundaryPoint γ (s : BoundaryCircle)

def IsRegularC2 {K : Set Plane} (γ : BoundaryParametrization K) : Prop :=
  ContDiff ℝ 2 (boundaryLift γ) ∧ ∀ s : ℝ, deriv (boundaryLift γ) s ≠ 0

/-- The graph of the map is the stationarity relation for the two oriented chords. -/
def IsBilliardMap {K : Set Plane} (γ : BoundaryParametrization K)
    (T : Phase ≃ₜ Phase) : Prop :=
  ∀ p q : Phase, T p = q ↔
    q.first = p.second ∧
    ∃ s : ℝ, (s : BoundaryCircle) = p.second ∧
      HasDerivAt
        (fun u : ℝ => gauge K (boundaryLift γ u - boundaryPoint γ p.first) +
          gauge K (boundaryPoint γ q.second - boundaryLift γ u))
        0 s

/-- An embedded circle whose first coordinate has a degree-one lift. -/
def WindsOnce (C : Set Phase) : Prop :=
  ∃ e : BoundaryCircle → Phase, Topology.IsEmbedding e ∧ range e = C ∧
    ∃ a : ℝ → ℝ, Continuous a ∧
      (∀ t : ℝ, a (t + 1) = a t + 1) ∧
      (∀ t : ℝ, (a t : BoundaryCircle) = (e (t : BoundaryCircle)).first)

/-- The leaves partition the phase space, are invariant, and have local product charts. -/
def HasInvariantFoliation (T : Phase ≃ₜ Phase) : Prop :=
  ∃ leaf : Phase → Set Phase,
    (∀ p, p ∈ leaf p) ∧
    (∀ p q, q ∈ leaf p → leaf q = leaf p) ∧
    (∀ p, T '' (leaf p) = leaf p ∧ WindsOnce (leaf p)) ∧
    ∀ p, ∃ U : Set Phase, IsOpen U ∧ p ∈ U ∧
      ∃ chart : (ℝ × ℝ) ≃ₜ ↥U,
        ∀ x y t : ℝ, (chart (y, t)).val ∈ leaf (chart (x, t)).val

end PC001597

open PC001597 in
theorem selfMinkowskiRigidity
    (K : Set Plane) (hCompact : IsCompact K) (hConvex : StrictConvex ℝ K)
    (hOrigin : (0 : Plane) ∈ interior K)
    (γ : BoundaryParametrization K) (hRegular : IsRegularC2 γ)
    (T : Phase ≃ₜ Phase) (hBilliard : IsBilliardMap γ T)
    (hFoliated : HasInvariantFoliation T) :
    ∃ Q : Matrix (Fin 2) (Fin 2) ℝ, Q.PosDef ∧
      ∀ v : Plane, gauge K v = Real.sqrt (dotProduct v.ofLp (Q *ᵥ v.ofLp)) := by
  sorry
