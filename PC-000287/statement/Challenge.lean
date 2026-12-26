import Mathlib

open scoped BigOperators ComplexOrder Kronecker Matrix

namespace PC000287

noncomputable section

abbrev Op (ι : Type) := Matrix ι ι ℂ

def IsDensity {ι : Type} [Fintype ι] (ρ : Op ι) : Prop :=
  ρ.PosSemidef ∧ ρ.trace = 1

def gibbsState {ι : Type} [Fintype ι] [DecidableEq ι] (β : ℝ) (H : Op ι) : Op ι :=
  let weight := NormedSpace.exp (-(β : ℂ) • H)
  weight.trace⁻¹ • weight

def krausChannel {ι κ : Type} [Fintype ι] [Fintype κ]
    (K : κ → Op ι) (ρ : Op ι) : Op ι :=
  ∑ k, K k * ρ * (K k)ᴴ

def IsTracePreserving {ι κ : Type} [Fintype ι] [DecidableEq ι] [Fintype κ]
    (K : κ → Op ι) : Prop :=
  (∑ k, (K k)ᴴ * K k) = 1

/-- The block action of a linear channel after adding an untouched reference. -/
def withReference {ι κ : Type} (channel : Op ι → Op ι) (ρ : Op (κ × ι)) : Op (κ × ι) :=
  Matrix.of fun (a, i) (b, j) => channel (Matrix.of fun p q => ρ (a, p) (b, q)) i j

/-- Purified distance for normalized states, using positive matrix square roots. -/
def PurifiedDistanceAtMost {ι : Type} [Fintype ι] (ρ σ : Op ι) (ε : ℝ) : Prop :=
  ∃ P Q : Op ι, P.PosSemidef ∧ Q.PosSemidef ∧ P * P = ρ ∧ Q * Q = P * σ * P ∧
    Real.sqrt (1 - Q.trace.re ^ 2) ≤ ε

def ChannelErrorAtMost {ι : Type} [Fintype ι] (actual target : Op ι → Op ι) (ε : ℝ) : Prop :=
  ∀ (r : ℕ) (ρ : Op (Fin (r + 1) × ι)), IsDensity ρ →
    PurifiedDistanceAtMost (withReference actual ρ) (withReference target ρ) ε

def partialTraceRight {ι κ : Type} [Fintype κ] (X : Op (ι × κ)) : Op ι :=
  Matrix.of fun i j => ∑ k, X (i, k) (j, k)

def totalHamiltonian {ι κ μ : Type} [DecidableEq ι] [DecidableEq κ] [DecidableEq μ]
    (H : Op ι) (Hbath : Op κ) (Hresource : Op μ) : Op (ι × (κ × μ)) :=
  H ⊗ₖ (1 : Op (κ × μ)) +
    (1 : Op ι) ⊗ₖ (Hbath ⊗ₖ (1 : Op μ) + (1 : Op κ) ⊗ₖ Hresource)

def assistedChannel {ι κ μ : Type} [Fintype ι] [Fintype κ] [Fintype μ]
    (U : Op (ι × (κ × μ))) (bath : Op κ) (resource : Op μ) (ρ : Op ι) : Op ι :=
  partialTraceRight (U * (ρ ⊗ₖ (bath ⊗ₖ resource)) * Uᴴ)

/-- A spectral expression for the SLD quantum Fisher information of a density matrix. -/
def HasQuantumFisherInformation {ι : Type} [Fintype ι] [DecidableEq ι]
    (ρ H : Op ι) (cost : ℝ) : Prop :=
  ∃ (Q : Op ι) (p : ι → ℝ),
    Q ∈ unitary (Op ι) ∧ (∀ i, 0 ≤ p i) ∧
    ρ = Q * Matrix.diagonal (fun i => (p i : ℂ)) * Qᴴ ∧
    cost = 2 * ∑ i, ∑ j,
      if 0 < p i + p j then
        (p i - p j) ^ 2 / (p i + p j) * Complex.normSq ((Qᴴ * H * Q) i j)
      else 0

def AchievableCoherence {ι : Type} [Fintype ι] [DecidableEq ι]
    (β : ℝ) (H : Op ι) (target : Op ι → Op ι) (ε cost : ℝ) : Prop :=
  ∃ (b r : ℕ) (Hbath : Op (Fin (b + 1))) (Hresource η : Op (Fin (r + 1)))
      (U : Op (ι × (Fin (b + 1) × Fin (r + 1)))),
    Hbath.IsHermitian ∧ Hresource.IsHermitian ∧ IsDensity η ∧
    U ∈ unitary (Op (ι × (Fin (b + 1) × Fin (r + 1)))) ∧
    Commute U (totalHamiltonian H Hbath Hresource) ∧
    ChannelErrorAtMost (assistedChannel U (gibbsState β Hbath) η) target ε ∧
    HasQuantumFisherInformation η Hresource cost

/-- The first Stinespring energy moment can be matched by a Hermitian environment operator. -/
def HasFirstMomentMatch {ι κ : Type} [Fintype ι] [Fintype κ]
    (H : Op ι) (K : κ → Op ι) : Prop :=
  ∃ X : Op κ, X.IsHermitian ∧
    (∑ i, (K i)ᴴ * H * K i) + (∑ i, ∑ j, X i j • ((K i)ᴴ * K j)) = H

def CoherenceUpperBound {ι : Type} [Fintype ι] [DecidableEq ι]
    (power : ℕ) (β : ℝ) (H : Op ι) (target : Op ι → Op ι) : Prop :=
  ∃ C δ : ℝ, 0 < C ∧ 0 < δ ∧
    ∀ ε : ℝ, 0 < ε → ε < δ →
      ∃ cost : ℝ, AchievableCoherence β H target ε cost ∧ ε ^ power * cost ≤ C

def QuadraticCoherenceLowerBound {ι : Type} [Fintype ι] [DecidableEq ι]
    (β : ℝ) (H : Op ι) (target : Op ι → Op ι) : Prop :=
  ∃ c δ : ℝ, 0 < c ∧ 0 < δ ∧
    ∀ ε : ℝ, 0 < ε → ε < δ →
      ∀ cost : ℝ, AchievableCoherence β H target ε cost → c ≤ ε ^ 2 * cost

end

end PC000287

open PC000287 in
theorem firstMomentDeterminesQuadraticCoherenceCost
    (s k : ℕ) (β : ℝ) (hβ : 0 < β) (H : Op (Fin (s + 1))) (hH : H.IsHermitian)
    (K : Fin (k + 1) → Op (Fin (s + 1))) (hTP : IsTracePreserving K)
    (hGP : krausChannel K (gibbsState β H) = gibbsState β H) :
    (HasFirstMomentMatch H K → CoherenceUpperBound 1 β H (krausChannel K)) ∧
    (¬ HasFirstMomentMatch H K →
      QuadraticCoherenceLowerBound β H (krausChannel K) ∧
      CoherenceUpperBound 2 β H (krausChannel K)) := by sorry
