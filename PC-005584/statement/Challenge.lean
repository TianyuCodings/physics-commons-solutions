import Mathlib

open MeasureTheory
open scoped BigOperators ENNReal

noncomputable section

namespace PC005584

abbrev Space (ι : Type) := EuclideanSpace ℝ ι

/-- An L² function with all of its L² weak partial derivatives. -/
structure H1 (ι : Type) [Fintype ι] [DecidableEq ι] (𝕜 : Type) [RCLike 𝕜] where
  value : Space ι → 𝕜
  gradient : ι → Space ι → 𝕜
  value_memLp : MemLp value 2 volume
  gradient_memLp : ∀ k, MemLp (gradient k) 2 volume
  weak_gradient : ∀ (k : ι) (φ : Space ι → ℝ),
    ContDiff ℝ ⊤ φ → HasCompactSupport φ →
      (∫ x, (fderiv ℝ φ x (EuclideanSpace.basisFun ι ℝ k)) • value x) =
        -(∫ x, φ x • gradient k x)

def gradientEnergy {ι : Type} [Fintype ι] [DecidableEq ι] {𝕜 : Type} [RCLike 𝕜]
    (u : H1 ι 𝕜) : ℝ :=
  ∑ k, ∫ x, ‖u.gradient k x‖ ^ 2

def thomasFermiConstant (d : ℕ) : ℝ :=
  let unitBallVolume := (volume (Metric.ball (0 : Space (Fin d)) 1)).toReal
  2 * Real.pi ^ 2 * (d : ℝ) / ((d : ℝ) + 2) * unitBallVolume ^ (-2 / (d : ℝ))

def densityPowerIntegral {d : ℕ} (u : H1 (Fin d) ℝ) : ℝ≥0∞ :=
  ∫⁻ x, ENNReal.ofReal ((u.value x ^ 2) ^ (1 + 2 / (d : ℝ)))

def semiclassicalBound {d : ℕ} (q : ℕ) (ε B : ℝ) (u : H1 (Fin d) ℝ) : ℝ≥0∞ :=
  ENNReal.ofReal ((1 + ε) * (q : ℝ) ^ (-2 / (d : ℝ)) * thomasFermiConstant d) *
    densityPowerIntegral u + ENNReal.ofReal (B * gradientEnergy u)

def orbitalInner {d q : ℕ} (φ χ : Fin q → H1 (Fin d) ℂ) : ℂ :=
  ∑ s, ∫ x, star ((φ s).value x) * (χ s).value x

def slaterDensity {d q N : ℕ} (φ : Fin N → Fin q → H1 (Fin d) ℂ) (x : Space (Fin d)) : ℝ :=
  ∑ j, ∑ s, ‖(φ j s).value x‖ ^ 2

def slaterEnergy {d q N : ℕ} (φ : Fin N → Fin q → H1 (Fin d) ℂ) : ℝ :=
  (1 / 2 : ℝ) * ∑ j, ∑ s, gradientEnergy (φ j s)

set_option maxHeartbeats 1000000 in
/-- The canonical Slater bound, expressed by trial determinants to arbitrary energy tolerance. -/
theorem slater_semiclassical_upper_bound :
    ∀ (d q : ℕ), 2 ≤ d → 1 ≤ q → ∀ ε : ℝ, 0 < ε →
    ∃ B : ℝ, 0 ≤ B ∧ ∀ N : ℕ, 1 ≤ N → ∀ u : H1 (Fin d) ℝ,
      (∀ᵐ x ∂volume, 0 ≤ u.value x) →
      (∫ x, u.value x ^ 2) = (N : ℝ) →
      ∀ δ : ℝ, 0 < δ →
      ∃ φ : Fin N → Fin q → H1 (Fin d) ℂ,
        (∀ i j, orbitalInner (φ i) (φ j) = if i = j then 1 else 0) ∧
        (∀ᵐ x ∂volume, slaterDensity φ x = u.value x ^ 2) ∧
        ENNReal.ofReal (slaterEnergy φ) ≤ semiclassicalBound q ε B u + ENNReal.ofReal δ := by
  exact sorry

/-- The wavefunction has one H¹ component for each configuration of the N spins. -/
abbrev Wavefunction (d q N : ℕ) := (Fin N → Fin q) → H1 (Fin N × Fin d) ℂ

def Antisymmetric {d q N : ℕ} (Ψ : Wavefunction d q N) : Prop :=
  ∀ (σ : Equiv.Perm (Fin N)) (s : Fin N → Fin q), ∀ᵐ x ∂volume,
    (Ψ (s ∘ σ)).value (WithLp.toLp 2 (fun i => x (σ i.1, i.2))) =
      ((σ.sign : ℤ) : ℂ) * (Ψ s).value x

def wavefunctionNormSq {d q N : ℕ} (Ψ : Wavefunction d q N) : ℝ :=
  ∑ s, ∫ x, ‖(Ψ s).value x‖ ^ 2

/-- Spatial marginal, with particle 0 fixed at x and all spin labels summed out. -/
def wavefunctionDensity {d q n : ℕ} (Ψ : Wavefunction d q (n + 1)) (x : Space (Fin d)) : ℝ :=
  (↑(n + 1) : ℝ) * ∑ s, ∫ y : Space (Fin n × Fin d),
    ‖(Ψ s).value (WithLp.toLp 2 (fun i => Fin.cases (x i.2) (fun j => y (j, i.2)) i.1))‖ ^ 2

def wavefunctionEnergy {d q N : ℕ} (Ψ : Wavefunction d q N) : ℝ :=
  (1 / 2 : ℝ) * ∑ s, gradientEnergy (Ψ s)

set_option maxHeartbeats 1000000 in
/-- The corresponding upper bound for unrestricted pure antisymmetric states. -/
theorem pure_semiclassical_upper_bound :
    ∀ (d q : ℕ), 2 ≤ d → 1 ≤ q → ∀ ε : ℝ, 0 < ε →
    ∃ B : ℝ, 0 ≤ B ∧ ∀ n : ℕ, ∀ u : H1 (Fin d) ℝ,
      (∀ᵐ x ∂volume, 0 ≤ u.value x) →
      (∫ x, u.value x ^ 2) = (↑(n + 1) : ℝ) →
      ∀ δ : ℝ, 0 < δ →
      ∃ Ψ : Wavefunction d q (n + 1),
        Antisymmetric Ψ ∧ wavefunctionNormSq Ψ = 1 ∧
        (∀ᵐ x ∂volume, wavefunctionDensity Ψ x = u.value x ^ 2) ∧
        ENNReal.ofReal (wavefunctionEnergy Ψ) ≤
          semiclassicalBound q ε B u + ENNReal.ofReal δ := by
  exact sorry

end PC005584
