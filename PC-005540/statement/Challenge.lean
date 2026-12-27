import Mathlib

namespace PC005540

open MeasureTheory Set
open scoped BigOperators Matrix Matrix.Norms.L2Operator

noncomputable section

/-- Product basis configurations on `n` sites of dimension `d`. -/
abbrev Configurations (d n : ℕ) := Fin n → Fin d

abbrev State (d n : ℕ) := Configurations d n → ℂ

/-- Each term is a matrix on the sites in its support. -/
abbrev LocalTerms (d n : ℕ) := (X : Finset (Fin n)) → Matrix (X → Fin d) (X → Fin d) ℂ

/-- Extend a local matrix by the identity on the complement of its support. -/
def embedTerm {d n : ℕ} (X : Finset (Fin n)) (K : Matrix (X → Fin d) (X → Fin d) ℂ) :
    Matrix (Configurations d n) (Configurations d n) ℂ := by
  classical
  exact fun a b =>
    if ∀ j : Fin n, j ∉ X → a j = b j then
      K (fun j => a j.val) (fun j => b j.val)
    else 0

def hamiltonian {d n : ℕ} (h : LocalTerms d n) :
    Matrix (Configurations d n) (Configurations d n) ℂ :=
  ∑ X, embedTerm X (h X)

/-- Open-chain range and per-site strength, in units of the strength bound. -/
structure BoundedInteraction {d n : ℕ} (r : ℕ) (h : LocalTerms d n) : Prop where
  hermitian : ∀ X, (h X).IsHermitian
  empty : h ∅ = 0
  range_bound : ∀ X, h X ≠ 0 → ∀ i ∈ X, ∀ j ∈ X, i.val ≤ j.val + r
  strength : ∀ j : Fin n, ∑ X ∈ Finset.univ.filter (fun X => j ∈ X), ‖h X‖ ≤ 1

def normalizedSites {d n : ℕ} (φ : Fin n → Fin d → ℂ) : Prop :=
  ∀ j, ∑ k, ‖φ j k‖ ^ 2 = 1

def productState {d n : ℕ} (φ : Fin n → Fin d → ℂ) : State d n :=
  fun x => ∏ j, φ j (x j)

def staticState {d n : ℕ} (h : LocalTerms d n) (ψ₀ : State d n) (t : ℝ) : State d n :=
  NormedSpace.exp ((-Complex.I * (t : ℂ)) • hamiltonian h) *ᵥ ψ₀

/-- Integral Schrödinger evolution with measurable couplings and uniformly local time slices. -/
structure DrivenEvolution {d n : ℕ} (r : ℕ) (h : ℝ → LocalTerms d n)
    (ψ₀ : State d n) (ψ : ℝ → State d n) : Prop where
  local_at : ∀ s, 0 ≤ s → BoundedInteraction r (h s)
  terms_measurable : ∀ (X : Finset (Fin n)) (a b : X → Fin d),
    AEStronglyMeasurable (fun s => h s X a b) (volume.restrict (Ici 0))
  state_continuous : ∀ a, ContinuousOn (fun s => ψ s a) (Ici 0)
  integral_equation : ∀ t, 0 ≤ t → ∀ a,
    ψ t a = ψ₀ a + (∫ s in (0 : ℝ)..t, -Complex.I * (hamiltonian (h s) *ᵥ ψ s) a)

/-- Arrange the amplitudes as a matrix with one basis index per side of the cut. -/
def coefficients {d a b : ℕ} (ψ : State d (a + b)) :
    Matrix (Configurations d a) (Configurations d b) ℂ :=
  fun x y => ψ (Fin.append x y)

/-- Natural-log Rényi entropy of the reduced left density matrix. -/
def renyiEntropy {d a b : ℕ} (α : ℝ) (ψ : State d (a + b)) : ℝ :=
  let M := coefficients (a := a) (b := b) ψ
  let p := (Matrix.isHermitian_mul_conjTranspose_self M).eigenvalues
  Real.log (∑ j, Real.rpow (p j) α) / (1 - α)

/-- Joint log-free upper bound for time-independent finite-range interactions. -/
theorem static_log_free_renyi (d r : ℕ) (hd : 2 ≤ d) :
    ∃ K : ℝ, 0 < K ∧
      ∀ (a b : ℕ), 0 < a → 0 < b →
      ∀ (h : LocalTerms d (a + b)) (φ : Fin (a + b) → Fin d → ℂ),
      BoundedInteraction r h → normalizedSites φ →
      ∀ (t α : ℝ), 0 ≤ t → 0 < α → α < 1 / 2 →
        renyiEntropy (a := a) (b := b) α (staticState h (productState φ) t) ≤
          K * (t + α⁻¹) := by sorry

/-- Joint log-free upper bound for driven finite-range interactions. -/
theorem driven_log_free_renyi (d r : ℕ) (hd : 2 ≤ d) :
    ∃ K : ℝ, 0 < K ∧
      ∀ (a b : ℕ), 0 < a → 0 < b →
      ∀ (h : ℝ → LocalTerms d (a + b)) (φ : Fin (a + b) → Fin d → ℂ)
        (ψ : ℝ → State d (a + b)),
      normalizedSites φ → DrivenEvolution r h (productState φ) ψ →
      ∀ (t α : ℝ), 0 ≤ t → 0 < α → α < 1 / 2 →
        renyiEntropy (a := a) (b := b) α (ψ t) ≤ K * (t / α + (α⁻¹) ^ 2) := by sorry

end

end PC005540
