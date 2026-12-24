import Mathlib

/-!
# YM-A7 · Gap from a dense set of time correlations (bounded-operator version)

Physics Commons, Yang–Mills roadmap, node YM-A7
(https://openrsi.foundation/openrsi-physics/#yang-mills).

Informal statement (roadmap). Let `H ≥ 0` with `ker H = ℂΩ`, and let `D ⊂ Ω^⊥` be dense. For a
common exponent `m > 0`, prove that `σ(H|_{Ω^⊥}) ⊂ [m, ∞)` if and only if every `ψ ∈ D` has some
`C_ψ < ∞` with `⟨ψ, e^{-tH} ψ⟩ ≤ C_ψ e^{-mt}` for all sufficiently large `t`.

Formal model used here.
* `H` is a **bounded** positive operator `A : 𝓗 →L[ℂ] 𝓗` on a complex Hilbert space. (The
  unbounded case needs a functional calculus for unbounded self-adjoint operators, which this
  formalization does not assume; the bounded case is the statement for every bounded Hamiltonian,
  e.g. a transfer-matrix logarithm on a finite box.)
* `e^{-tA}` is the operator exponential `NormedSpace.exp ((-t : ℂ) • A)`.
* Since `Ω^⊥` is invariant under the self-adjoint `A`, the spectral condition
  `σ(A|_{Ω^⊥}) ⊂ [m, ∞)` is stated in its equivalent quadratic-form version
  `∀ ψ ∈ Ω^⊥, m ‖ψ‖² ≤ Re ⟨A ψ, ψ⟩`.

Target: `gap_iff_dense_decay`.
-/

open Filter Topology

namespace YMA7

variable {𝓗 : Type*} [NormedAddCommGroup 𝓗] [InnerProductSpace ℂ 𝓗] [CompleteSpace 𝓗]

local notation "⟪" x ", " y "⟫" => @inner ℂ _ _ x y

/-- The vacuum complement `Ω^⊥`. -/
noncomputable abbrev vacuumComplement (Ω : 𝓗) : Submodule ℂ 𝓗 := (ℂ ∙ Ω)ᗮ

/-- The decay condition on `D`: every `ψ ∈ D` has `⟨ψ, e^{-tA} ψ⟩ ≤ C_ψ e^{-mt}` for large `t`. -/
def DenseDecay (A : 𝓗 →L[ℂ] 𝓗) (D : Set 𝓗) (m : ℝ) : Prop :=
  ∀ ψ ∈ D, ∃ C : ℝ, ∀ᶠ t : ℝ in atTop,
    (⟪ψ, NormedSpace.exp ((-(t : ℂ)) • A) ψ⟫).re ≤ C * Real.exp (-m * t)

/-- **YM-A7** (quadratic-form version of the spectral condition). -/
theorem gap_iff_dense_decay (A : 𝓗 →L[ℂ] 𝓗) (hA : A.IsPositive) (Ω : 𝓗) (hΩ : Ω ≠ 0)
    (hker : LinearMap.ker (A : 𝓗 →ₗ[ℂ] 𝓗) = ℂ ∙ Ω) (D : Set 𝓗)
    (hDsub : D ⊆ vacuumComplement Ω) (hDdense : (vacuumComplement Ω : Set 𝓗) ⊆ closure D)
    (m : ℝ) (hm : 0 < m) :
    (∀ ψ ∈ vacuumComplement Ω, m * ‖ψ‖ ^ 2 ≤ (⟪A ψ, ψ⟫).re) ↔ DenseDecay A D m := by
  sorry

end YMA7
