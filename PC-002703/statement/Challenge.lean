import Mathlib

namespace PC002703

open scoped BigOperators ComplexOrder ContDiff

noncomputable section

abbrev Site (D L : ℕ) := Fin D → Fin L
abbrev Configuration (D L q : ℕ) := Site D L → Fin q

abbrev Operator (D L q : ℕ) :=
  CStarMatrix (Configuration D L q) (Configuration D L q) ℂ

abbrev LocalOperator {D L : ℕ} (q : ℕ) (X : Finset (Site D L)) :=
  CStarMatrix (↥X → Fin q) (↥X → Fin q) ℂ

abbrev Interaction (D L q : ℕ) :=
  (X : Finset (Site D L)) → ℝ → LocalOperator q X

def parameterInterval : Set ℝ := Set.Icc 0 1

def latticeDistance {D L : ℕ} (x y : Site D L) : ℕ :=
  ∑ i, ((x i : ℤ) - (y i : ℤ)).natAbs

def diameter {D L : ℕ} (X : Finset (Site D L)) : ℕ :=
  X.sup fun x => X.sup fun y => latticeDistance x y

/-- Extend a local operator by the identity on the complement of its support. -/
def embed {D L q : ℕ} (X : Finset (Site D L)) (A : LocalOperator q X) : Operator D L q :=
  CStarMatrix.ofMatrix fun a b =>
    if ∀ x ∉ X, a x = b x then A (fun x => a x.val) (fun x => b x.val) else 0

def hamiltonian {D L q : ℕ} (Φ : Interaction D L q) (s : ℝ) : Operator D L q :=
  ∑ X : Finset (Site D L), embed X (Φ X s)

def TwoBodyPath {D L q : ℕ} (α J : ℝ) (Φ : Interaction D L q) : Prop :=
  (∀ X, ContDiffOn ℝ ∞ (Φ X) parameterInterval) ∧
    ∀ s ∈ parameterInterval, ∀ X,
      IsSelfAdjoint (Φ X s) ∧
      ((X = ∅ ∨ 2 < X.card) → Φ X s = 0) ∧
      max ‖Φ X s‖ ‖derivWithin (Φ X) parameterInterval s‖ ≤
        J * (1 + (diameter X : ℝ)) ^ (-α)

/-- A rank-one ground projection, with the spectrum on its orthogonal complement
at least `Δ` above the ground energy. -/
def IsGappedGroundProjection {D L q : ℕ} (Δ : ℝ) (H P : Operator D L q) : Prop :=
  ∃ E : ℝ, IsSelfAdjoint P ∧ P * P = P ∧ (CStarMatrix.ofMatrix.symm P).trace = 1 ∧
    H * P = (E : ℂ) • P ∧
    (CStarMatrix.ofMatrix.symm (H - (E : ℂ) • 1 - (Δ : ℂ) • (1 - P))).PosSemidef

/-- The bound on the interaction norm in Eq. (5) of arXiv:2507.03319, with `n = 1`. -/
def HasPolynomialMoment {D L q : ℕ} (β C : ℝ) (Ψ : Interaction D L q) : Prop :=
  ∀ s ∈ parameterInterval, ∀ x : Site D L,
    ∑ X ∈ (Finset.univ : Finset (Finset (Site D L))).filter (fun X => x ∈ X),
      (X.card : ℝ) * (1 + (diameter X : ℝ)) ^ β * ‖Ψ X s‖ ≤ C

def HasSpectralFlow {D L q : ℕ} (β C : ℝ) (P : ℝ → Operator D L q) : Prop :=
  ∃ (Ψ : Interaction D L q) (U : ℝ → Operator D L q),
    U 0 = 1 ∧
    (∀ X, ContinuousOn (Ψ X) parameterInterval) ∧
    HasPolynomialMoment β C Ψ ∧
    ∀ s ∈ parameterInterval,
      Ψ ∅ s = 0 ∧ (∀ X, IsSelfAdjoint (Ψ X s)) ∧
      U s ∈ unitary (Operator D L q) ∧
      HasDerivWithinAt U ((-Complex.I) • (hamiltonian Ψ s * U s)) parameterInterval s ∧
      P s = U s * P 0 * star (U s)

end

end PC002703

open PC002703 in
theorem polynomial_flow_above_twoD_plus_two
    (D q : ℕ) (hD : 0 < D) (hq : 2 ≤ q)
    (α J Δ : ℝ) (hα : 2 * (D : ℝ) + 2 < α) (hJ : 0 < J) (hΔ : 0 < Δ) :
    ∃ β C : ℝ, 0 < β ∧ 0 < C ∧
      ∀ L : ℕ, 0 < L → ∀ (Φ : Interaction D L q) (P : ℝ → Operator D L q),
        TwoBodyPath α J Φ →
        (∀ s ∈ parameterInterval, IsGappedGroundProjection Δ (hamiltonian Φ s) (P s)) →
        HasSpectralFlow β C P := by sorry
