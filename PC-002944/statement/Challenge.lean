import Mathlib

open Filter MeasureTheory
open scoped BigOperators ContDiff Matrix.Norms.Operator Topology

set_option autoImplicit false

noncomputable section

namespace PC002944

/-- The size associated to the sequence index `n` is `N = n + 1`. -/
abbrev Site (n : ℕ) := ZMod (n + 1)

/-- A coordinate is `(isMomentum, site, component)`. -/
abbrev Coordinate (n components : ℕ) := Bool × Site n × Fin components

abbrev State (n components : ℕ) := Coordinate n components → ℝ
abbrev Phases (n : ℕ) := Site n → ℝ

def energy {n components : ℕ} (ω₀ : ℝ) (z : State n components) (x : Site n) : ℝ :=
  (∑ i : Fin components, ((z (true, x, i)) ^ 2 +
    (z (false, x, i) - z (false, x - 1, i)) ^ 2 +
    ω₀ ^ 2 * (z (false, x, i)) ^ 2)) / 2

def empiricalEnergy {n components : ℕ} (ω₀ : ℝ) (φ : ℝ → ℝ) (z : State n components) : ℝ :=
  (∑ x : Site n, φ ((x.val : ℝ) / (n + 1 : ℕ)) * energy ω₀ z x) / (n + 1 : ℕ)

structure InitialEnergy {components : ℕ} (ω₀ : ℝ)
    (μ : (n : ℕ) → ProbabilityMeasure (State n components))
    (profile : ProbabilityMeasure ℝ) : Prop where
  profileOnCircle : ∀ᵐ u ∂profile.toMeasure, u ∈ Set.Ico (0 : ℝ) 1
  onEnergyShell : ∀ n, ∀ᵐ z ∂(μ n).toMeasure,
    (∑ x : Site n, energy ω₀ z x) = (n + 1 : ℕ)
  localSecondMoment : ∃ C : ℝ, ∀ n (x : Site n),
    (∫ z, (energy ω₀ z x) ^ 2 ∂(μ n).toMeasure) ≤ C
  concentrates : ∀ (φ : ℝ → ℝ), Continuous φ → Function.Periodic φ 1 →
    ∀ δ : ℝ, 0 < δ →
    Tendsto (fun n => (μ n).toMeasure
      {z | δ < |empiricalEnergy ω₀ φ z - ∫ u, φ u ∂profile.toMeasure|}) atTop (𝓝 0)

def basisCoordinate {ι : Type} [DecidableEq ι] (j : ι) : ι → ℝ :=
  fun k => if k = j then 1 else 0

/-- For a linear vector field, its matrix consists of the images of the coordinate basis. -/
def matrixOf {ι : Type} [DecidableEq ι] (field : (ι → ℝ) → (ι → ℝ)) : Matrix ι ι ℝ :=
  fun i j => field (basisCoordinate j) i

def hamiltonianDrift {n components : ℕ} (ω₀ : ℝ) (z : State n components) :
    State n components :=
  fun (isMomentum, x, i) =>
    if isMomentum then
      z (false, x + 1, i) + z (false, x - 1, i) - (2 + ω₀ ^ 2) * z (false, x, i)
    else
      z (true, x, i)

/-- A phase density on the unit circle, evaluated using real representatives. -/
structure PhaseDensity where
  density : ℝ → ℝ
  regular : ContDiff ℝ 1 density
  periodic : Function.Periodic density 1
  positive : ∀ u, 0 < density u
  normalized : (∫ u in Set.Ico (0 : ℝ) 1, density u) = 1

def PhaseDensity.measure (ρ : PhaseDensity) : Measure ℝ :=
  (volume.restrict (Set.Ico 0 1)).withDensity (fun u => ENNReal.ofReal (ρ.density u))

structure ExpandingLift (F : ℝ → ℝ) : Prop where
  smooth : ContDiff ℝ ∞ F
  degree : ∃ d : ℤ, ∀ u, F (u + 1) = F u + d
  expanding : ∃ rate : ℝ, 1 < rate ∧ ∀ u, rate ≤ deriv F u

structure ChaoticForcing (F b : ℝ → ℝ) (ρ : PhaseDensity) : Prop where
  expandingMap : ExpandingLift F
  invariantDensity : ρ.measure.map (fun u => Int.fract (F u)) = ρ.measure
  smooth : ContDiff ℝ ∞ b
  periodic : Function.Periodic b 1
  centered : (∫ u, b u ∂ρ.measure) = 0
  positiveAsymptoticVariance : ∃ σ2 : ℝ, 0 < σ2 ∧
    Tendsto (fun m : ℕ =>
      (∫ u, (∑ k ∈ Finset.range m, b ((F^[k]) u)) ^ 2 ∂ρ.measure) / (m : ℝ))
      atTop (𝓝 σ2)

def initialJointLaw {n : ℕ} (μ : ProbabilityMeasure (State n 2))
    (ρ : Site n → PhaseDensity) : Measure (State n 2 × Phases n) :=
  μ.toMeasure.prod (Measure.pi (fun x => (ρ x).measure))

/-- The vector field with phases held fixed, using the sign of (2.1) in the paper. -/
def chaoticDrift {n : ℕ} (ω₀ : ℝ) (rotationRate : Site n → ℝ) (z : State n 2) : State n 2 :=
  fun (isMomentum, x, i) =>
    hamiltonianDrift ω₀ z (isMomentum, x, i) +
      (if isMomentum then
        rotationRate x * (if i = 0 then z (true, x, 1) else -z (true, x, 0)) else 0)

def phaseStepMatrix {n : ℕ} (ω₀ ε : ℝ) (F b : ℝ → ℝ) (θ : Phases n) (k : ℕ) :
    Matrix (Coordinate n 2) (Coordinate n 2) ℝ :=
  matrixOf (chaoticDrift ω₀ (fun x => b ((F^[k]) (θ x)) / Real.sqrt ε))

def fullSteps {n : ℕ} (ω₀ ε : ℝ) (F b : ℝ → ℝ) (z : State n 2) (θ : Phases n) :
    ℕ → State n 2
  | 0 => z
  | k + 1 => (NormedSpace.exp (ε • phaseStepMatrix ω₀ ε F b θ k)).mulVec
      (fullSteps ω₀ ε F b z θ k)

def evolve {n : ℕ} (ω₀ ε : ℝ) (F b : ℝ → ℝ) (z : State n 2) (θ : Phases n)
    (s : ℝ) : State n 2 :=
  let k := ⌊s / ε⌋₊
  (NormedSpace.exp ((s - (k : ℝ) * ε) • phaseStepMatrix ω₀ ε F b θ k)).mulVec
    (fullSteps ω₀ ε F b z θ k)

theorem chaotic_empirical_energy_variance_vanishes
    (ω₀ α : ℝ) (hω : 0 < ω₀) (hα : 6 < α) (ε : ℕ → ℝ)
    (hε : ∀ n, 0 < ε n ∧ ε n < 1 ∧ ε n ≤ Real.rpow ((n + 1 : ℕ) : ℝ) (-α))
    (F b : ℝ → ℝ) (invariant : PhaseDensity) (forcing : ChaoticForcing F b invariant)
    (μ : (n : ℕ) → ProbabilityMeasure (State n 2)) (profile : ProbabilityMeasure ℝ)
    (initial : InitialEnergy ω₀ μ profile) (ρ : (n : ℕ) → Site n → PhaseDensity)
    (regularity : ∃ C : ℝ, 0 < C ∧ ∀ n x u,
      |deriv (ρ n x).density u| ≤ C * (ρ n x).density u)
    (φ : ℝ → ℝ) (hφ : ContDiff ℝ ∞ φ) (periodicφ : Function.Periodic φ 1)
    (t : ℝ) (ht : 0 ≤ t) :
    Tendsto (fun n => ProbabilityTheory.variance
      (fun sample : State n 2 × Phases n =>
        empiricalEnergy ω₀ φ (evolve ω₀ (ε n) F b sample.1 sample.2 ((n + 1 : ℝ) ^ 2 * t)))
      (initialJointLaw (μ n) (ρ n))) atTop (𝓝 0) := by sorry

/-- The infinitesimal rotation of the two scalar momenta on bond `(x,x+1)`. -/
def bondRotation {n : ℕ} (x : Site n) (z : State n 1) : State n 1 :=
  fun i => basisCoordinate (true, x, 0) i * z (true, x + 1, 0) -
    basisCoordinate (true, x + 1, 0) i * z (true, x, 0)

/-- The sum of a coordinate matrix acting on each of the `r` tensor factors in turn. -/
def tensorAction {ι : Type} [DecidableEq ι] (r : ℕ) (A : Matrix ι ι ℝ) :
    Matrix (Fin r → ι) (Fin r → ι) ℝ :=
  fun i j => ∑ k : Fin r, A (i k) (j k) *
    (∏ l ∈ Finset.univ.erase k, basisCoordinate (j l) (i l))

def brownianMomentGenerator {n : ℕ} (r : ℕ) (ω₀ rate : ℝ) :
    Matrix (Fin r → Coordinate n 1) (Fin r → Coordinate n 1) ℝ :=
  tensorAction r (matrixOf (hamiltonianDrift ω₀)) +
    (rate / 2) • (∑ x : Site n, (tensorAction r (matrixOf (bondRotation x))) ^ 2)

def brownianMoments {n : ℕ} (r : ℕ) (ω₀ rate s : ℝ) (μ : ProbabilityMeasure (State n 1)) :
    (Fin r → Coordinate n 1) → ℝ :=
  (NormedSpace.exp (s • brownianMomentGenerator r ω₀ rate)).mulVec
    (fun i => ∫ z, ∏ k : Fin r, z (i k) ∂μ.toMeasure)

/-- The symmetric coefficient matrix of the empirical energy, by polarization. -/
def energyCoefficient {n : ℕ} (ω₀ : ℝ) (φ : ℝ → ℝ) (i : Fin 2 → Coordinate n 1) : ℝ :=
  let e := basisCoordinate (i 0)
  let f := basisCoordinate (i 1)
  (empiricalEnergy ω₀ φ (e + f) - empiricalEnergy ω₀ φ e - empiricalEnergy ω₀ φ f) / 2

def brownianVariance {n : ℕ} (ω₀ rate s : ℝ) (φ : ℝ → ℝ) (μ : ProbabilityMeasure (State n 1)) : ℝ :=
  let second := brownianMoments 2 ω₀ rate s μ
  let fourth := brownianMoments 4 ω₀ rate s μ
  let c := energyCoefficient ω₀ φ
  let mean := ∑ i, c i * second i
  let meanSquare := ∑ i, ∑ j, c i * c j * fourth (Fin.append i j)
  meanSquare - mean ^ 2

theorem brownian_empirical_energy_variance_vanishes
    (ω₀ rate : ℝ) (hω : 0 < ω₀) (hRate : 0 < rate)
    (μ : (n : ℕ) → ProbabilityMeasure (State n 1)) (profile : ProbabilityMeasure ℝ)
    (initial : InitialEnergy ω₀ μ profile)
    (φ : ℝ → ℝ) (hφ : ContDiff ℝ ∞ φ) (periodicφ : Function.Periodic φ 1)
    (t : ℝ) (ht : 0 ≤ t) :
    Tendsto (fun (n : ℕ) => brownianVariance ω₀ rate ((n + 1 : ℝ) ^ 2 * t) φ (μ n))
      atTop (𝓝 0) := by sorry

end PC002944
