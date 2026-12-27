import Mathlib

/-!
# PC-000271: The PPT-squared conjecture for channels and entanglement swapping

Formalization of the finite-dimensional PPT-squared conjecture in both its quantum-channel
composition formulation and its conditional entanglement-swapping formulation, together with the
target theorems establishing that both universal statements fail in finite dimensions.
-/

noncomputable section

open scoped BigOperators Kronecker MatrixOrder ComplexOrder
open Matrix

/-- Square complex matrices indexed by `d`, representing linear operators on `ℂ^d`. -/
abbrev Mat (d : Type*) := Matrix d d ℂ

/-- A matrix `ρ` is a quantum state (density operator) if it is positive semidefinite and has unit
trace. -/
def IsDensityMatrix {d : Type*} [Fintype d] [DecidableEq d] (ρ : Mat d) : Prop :=
  ρ.PosSemidef ∧ ρ.trace = 1

/-- A bipartite density operator `ρ` on `ℂ^{d₁} ⊗ ℂ^{d₂}` is separable if it can be written as a
finite convex mixture of tensor products of local density operators on `ℂ^{d₁}` and `ℂ^{d₂}`. -/
def IsSeparableState {d₁ d₂ : ℕ} (ρ : Mat (Fin d₁ × Fin d₂)) : Prop :=
  IsDensityMatrix ρ ∧
    ∃ (k : ℕ) (p : Fin k → ℝ) (σ : Fin k → Mat (Fin d₁)) (τ : Fin k → Mat (Fin d₂)),
      (∀ i, 0 ≤ p i) ∧ (∑ i, p i = 1) ∧
      (∀ i, IsDensityMatrix (σ i)) ∧ (∀ i, IsDensityMatrix (τ i)) ∧
      ρ = ∑ i, (p i : ℂ) • (σ i ⊗ₖ τ i)

/-- Partial transposition `(id_{d₁} ⊗ T_{d₂})` on the second tensor factor of `ℂ^{d₁} ⊗ ℂ^{d₂}`,
satisfying `partialTranspose₂ (A ⊗ₖ B) = A ⊗ₖ Bᵀ`. -/
def partialTranspose₂ {d₁ d₂ : ℕ} (X : Mat (Fin d₁ × Fin d₂)) : Mat (Fin d₁ × Fin d₂) :=
  Matrix.of fun i j => X (i.1, j.2) (j.1, i.2)

/-- A bipartite state `ρ` on `ℂ^{d₁} ⊗ ℂ^{d₂}` has positive partial transpose (is PPT) if it is a
density operator whose partial transpose on the second factor is positive semidefinite. -/
def IsPPTState {d₁ d₂ : ℕ} (ρ : Mat (Fin d₁ × Fin d₂)) : Prop :=
  IsDensityMatrix ρ ∧ (partialTranspose₂ ρ).PosSemidef

/-- Amplification `(id_r ⊗ Φ)` of a linear map `Φ : M_{d₁}(ℂ) → M_{d₂}(ℂ)` acting on the second
part of a bipartite operator `X` on `ℂ^r ⊗ ℂ^{d₁}`. -/
def amplify {d₁ d₂ : ℕ} (Φ : Mat (Fin d₁) →ₗ[ℂ] Mat (Fin d₂)) {r : ℕ}
    (X : Mat (Fin r × Fin d₁)) : Mat (Fin r × Fin d₂) :=
  Matrix.of fun a b => Φ (Matrix.of fun i j => X (a.1, i) (b.1, j)) a.2 b.2

/-- A complex-linear map `Φ : M_{d₁}(ℂ) → M_{d₂}(ℂ)` is completely positive (CP) if `(id_r ⊗ Φ)`
preserves positive semidefiniteness for every finite ancilla dimension `r`. -/
def IsCompletelyPositive {d₁ d₂ : ℕ} (Φ : Mat (Fin d₁) →ₗ[ℂ] Mat (Fin d₂)) : Prop :=
  ∀ (r : ℕ) (X : Mat (Fin r × Fin d₁)), X.PosSemidef → (amplify Φ X).PosSemidef

/-- A complex-linear map `Φ : M_{d₁}(ℂ) → M_{d₂}(ℂ)` is trace-preserving if `Tr(Φ(X)) = Tr(X)` for
every `X ∈ M_{d₁}(ℂ)`. -/
def IsTracePreserving {d₁ d₂ : ℕ} (Φ : Mat (Fin d₁) →ₗ[ℂ] Mat (Fin d₂)) : Prop :=
  ∀ X : Mat (Fin d₁), (Φ X).trace = X.trace

/-- A quantum channel is a completely positive trace-preserving (CPTP) linear map. -/
def IsQuantumChannel {d₁ d₂ : ℕ} (Φ : Mat (Fin d₁) →ₗ[ℂ] Mat (Fin d₂)) : Prop :=
  IsCompletelyPositive Φ ∧ IsTracePreserving Φ

/-- Matrix transposition `X ↦ Xᵀ` in the standard basis as a complex-linear map on `M_d(ℂ)`. -/
def transposeLinearMap (d : ℕ) : Mat (Fin d) →ₗ[ℂ] Mat (Fin d) where
  toFun := Matrix.transpose
  map_add' _ _ := rfl
  map_smul' _ _ := rfl

/-- A quantum channel `Φ` is PPT (completely copositive as well as CP and trace-preserving) if
composing `Φ` with transposition on its output yields a completely positive map. -/
def IsPPTChannel {d₁ d₂ : ℕ} (Φ : Mat (Fin d₁) →ₗ[ℂ] Mat (Fin d₂)) : Prop :=
  IsQuantumChannel Φ ∧ IsCompletelyPositive ((transposeLinearMap d₂).comp Φ)

/-- A quantum channel `Φ` is entanglement breaking if acting on the second subsystem of any
bipartite input state always produces a separable output state. -/
def IsEntanglementBreaking {d₁ d₂ : ℕ} (Φ : Mat (Fin d₁) →ₗ[ℂ] Mat (Fin d₂)) : Prop :=
  IsQuantumChannel Φ ∧
    ∀ (r : ℕ), 1 ≤ r → ∀ (ρ : Mat (Fin r × Fin d₁)),
      IsDensityMatrix ρ → IsSeparableState (amplify Φ ρ)

/-- The PPT-squared conjecture for finite-dimensional quantum channels: composing any two
compatible PPT quantum channels `Φ : M_{d₁}(ℂ) → M_{d₂}(ℂ)` and `Ψ : M_{d₂}(ℂ) → M_{d₃}(ℂ)`
with `d₁, d₂, d₃ ≥ 2` always yields an entanglement-breaking channel `Ψ ∘ Φ`. -/
def PPTSquaredChannelConjecture : Prop :=
  ∀ (d₁ d₂ d₃ : ℕ), 2 ≤ d₁ → 2 ≤ d₂ → 2 ≤ d₃ →
    ∀ (Φ : Mat (Fin d₁) →ₗ[ℂ] Mat (Fin d₂)) (Ψ : Mat (Fin d₂) →ₗ[ℂ] Mat (Fin d₃)),
      IsPPTChannel Φ → IsPPTChannel Ψ → IsEntanglementBreaking (Ψ.comp Φ)

/-- A yes/no measurement effect (two-outcome POVM element) `M` on `ℂ^{d_B} ⊗ ℂ^{d_C}` satisfies
`0 ⪯ M ⪯ I`. -/
def IsMeasurementEffect {dB dC : ℕ} (M : Mat (Fin dB × Fin dC)) : Prop :=
  M.PosSemidef ∧ (1 - M).PosSemidef

/-- Embedding `I_A ⊗ M_{BC} ⊗ I_D` of a middle-system operator `M_{BC}` into the four-party space
`(A ⊗ B) ⊗ (C ⊗ D)`. -/
def liftBC {dA dB dC dD : ℕ} (M : Mat (Fin dB × Fin dC)) :
    Mat ((Fin dA × Fin dB) × (Fin dC × Fin dD)) :=
  Matrix.of fun x y =>
    if x.1.1 = y.1.1 ∧ x.2.2 = y.2.2 then M (x.1.2, x.2.1) (y.1.2, y.2.1) else 0

/-- Partial trace `Tr_{BC}` tracing out the middle systems `B` and `C` from a four-party operator
on `(A ⊗ B) ⊗ (C ⊗ D)`, leaving an operator on the outer systems `A ⊗ D`. -/
def partialTraceBC {dA dB dC dD : ℕ}
    (W : Mat ((Fin dA × Fin dB) × (Fin dC × Fin dD))) : Mat (Fin dA × Fin dD) :=
  Matrix.of fun a b => ∑ j : Fin dB, ∑ k : Fin dC, W ((a.1, j), (k, a.2)) ((b.1, j), (k, b.2))

/-- Unnormalized outer-system operator `Tr_{BC}[(I_A ⊗ M_{BC} ⊗ I_D)(ρ_{AB} ⊗ ρ_{CD})]` produced
by entanglement swapping across two independently prepared bipartite states `ρ_{AB}` and `ρ_{CD}`. -/
def swappedUnnormalized {dA dB dC dD : ℕ}
    (ρAB : Mat (Fin dA × Fin dB)) (ρCD : Mat (Fin dC × Fin dD))
    (M_BC : Mat (Fin dB × Fin dC)) : Mat (Fin dA × Fin dD) :=
  partialTraceBC (liftBC M_BC * (ρAB ⊗ₖ ρCD))

/-- The entanglement-swapping formulation of the PPT-squared conjecture (Christandl 2012, IQOQI
Problem 38): for any independently prepared PPT states `ρ_{AB}` and `ρ_{CD}` on finite-dimensional
systems with `d_A, d_B, d_C, d_D ≥ 2` and any joint measurement effect `0 ⪯ M_{BC} ⪯ I_{BC}` on
the middle systems with positive outcome probability `p = Re Tr(W) > 0`, the conditional state
`p⁻¹ W` on `A ⊗ D` is separable. -/
def PPTSwappingConjecture : Prop :=
  ∀ (dA dB dC dD : ℕ), 2 ≤ dA → 2 ≤ dB → 2 ≤ dC → 2 ≤ dD →
    ∀ (ρAB : Mat (Fin dA × Fin dB)) (ρCD : Mat (Fin dC × Fin dD))
      (M_BC : Mat (Fin dB × Fin dC)),
      IsPPTState ρAB → IsPPTState ρCD → IsMeasurementEffect M_BC →
      let W := swappedUnnormalized ρAB ρCD M_BC
      0 < W.trace.re →
      IsSeparableState ((W.trace)⁻¹ • W)

/-- Disproof of the PPT-squared conjecture for finite-dimensional quantum channels: composing two
PPT quantum channels does not always yield an entanglement-breaking channel. -/
theorem ppt_squared_channels_disproved : ¬ PPTSquaredChannelConjecture := sorry

/-- Disproof of the entanglement-swapping PPT-squared conjecture: a joint measurement of positive
probability on the middle systems of two independently prepared PPT states does not always leave a
separable conditional state on the outer systems. -/
theorem ppt_swapping_disproved : ¬ PPTSwappingConjecture := sorry

end
