import Mathlib

open scoped BigOperators Classical

namespace PC001542

noncomputable def availableColors {n q : ℕ} (G : SimpleGraph (Fin n))
    (σ : G.Coloring (Fin q)) (v : Fin n) : Finset (Fin q) :=
  Finset.univ.filter fun c => ∀ w : Fin n, G.Adj v w → c ≠ σ w

/-- Rows are initial colorings and columns are final colorings. Each vertex
contributes its conditional update probability, averaged over the vertex choice. -/
noncomputable def heatBath {n q : ℕ} (G : SimpleGraph (Fin n)) :
    Matrix (G.Coloring (Fin q)) (G.Coloring (Fin q)) ℝ :=
  fun σ τ =>
    (∑ v : Fin n,
      if (∀ w : Fin n, w ≠ v → σ w = τ w) ∧ τ v ∈ availableColors G σ v then
        1 / ((availableColors G σ v).card : ℝ)
      else 0) / (n : ℝ)

noncomputable def uniformMass {n q : ℕ} (G : SimpleGraph (Fin n)) : ℝ :=
  1 / (Fintype.card (G.Coloring (Fin q)) : ℝ)

noncomputable def distanceFromUniform {n q : ℕ} (G : SimpleGraph (Fin n))
    (t : ℕ) (σ : G.Coloring (Fin q)) : ℝ :=
  (∑ τ : G.Coloring (Fin q), |((heatBath G) ^ t) σ τ - uniformMass (q := q) G|) / 2

end PC001542

theorem glauberColoring_rapid_mixing (Δ q : ℕ) (hΔ : 2 ≤ Δ) (hq : Δ + 2 ≤ q) :
    ∃ C k : ℕ, 0 < C ∧
      ∀ n : ℕ, 0 < n → ∀ G : SimpleGraph (Fin n), G.maxDegree ≤ Δ →
        ∀ σ : G.Coloring (Fin q),
          PC001542.distanceFromUniform G (C * n ^ k) σ ≤ (1 : ℝ) / 4 := by sorry
