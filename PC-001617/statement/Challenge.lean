import Mathlib

open Filter MeasureTheory ProbabilityTheory Set
open scoped ENNReal Laplacian NNReal Topology ContDiff

namespace BerryNodalCounts

noncomputable section

abbrev Space (d : ℕ) := EuclideanSpace ℝ (Fin d)
abbrev Field (d : ℕ) := C(Space d, ℝ)

variable {d : ℕ}

/-- A smooth defining function near each boundary point, with the domain on its negative side. -/
def HasSmoothBoundary (Ω : Set (Space d)) : Prop :=
  ∀ x ∈ frontier Ω, ∃ (r : ℝ) (g : Space d → ℝ), 0 < r ∧
    ContDiffOn ℝ ∞ g (Metric.ball x r) ∧ g x = 0 ∧ fderiv ℝ g x ≠ 0 ∧
    ∀ y ∈ Metric.ball x r, (y ∈ Ω ↔ g y < 0)

/-- The field on all of Euclidean space is the continuous zero extension of the eigenfunction. -/
def IsDirichletEigenfunction (Ω : Set (Space d)) (h : ℝ) (f : Field d) : Prop :=
  ContDiffOn ℝ ∞ f Ω ∧ (∀ x ∉ Ω, f x = 0) ∧
    ∀ x ∈ Ω, -(h ^ 2) * (Δ (f : Space d → ℝ)) x = f x

def sphereProbability (d : ℕ) : Measure (Metric.sphere (0 : Space d) 1) :=
  let σ := (volume : Measure (Space d)).toSphere
  (σ univ)⁻¹ • σ

def berryCovariance (x y : Space d) : ℝ :=
  ∫ θ : Metric.sphere (0 : Space d) 1,
    Real.cos (inner ℝ (x - y) (θ : Space d)) ∂sphereProbability d

/-- On continuous fields, the Gaussian finite-dimensional laws fix the path law. -/
def IsBerryLaw (μ : ProbabilityMeasure (Field d)) : Prop :=
  IsGaussianProcess (fun (x : Space d) (f : Field d) => f x) (μ : Measure (Field d)) ∧
    (∀ x, ∫ f : Field d, f x ∂(μ : Measure (Field d)) = 0) ∧
    ∀ x y, ∫ f : Field d, f x * f y ∂(μ : Measure (Field d)) = berryCovariance x y

/-- The cutoff is one within a quarter of the distance to the boundary and vanishes at half. -/
def localField (Ω : Set (Space d)) (f : Field d) (h : ℝ) (x : Space d) : Field d :=
  ⟨fun z => f (x + h • z) *
    Real.smoothTransition (2 - 4 * (h * ‖z‖ / Metric.infDist x Ωᶜ)), by
      exact (f.continuous.comp (by fun_prop)).mul
        (Real.smoothTransition.continuous.comp (by fun_prop))⟩

theorem measurable_localField (Ω : Set (Space d)) (f : Field d) (h : ℝ) :
    Measurable (localField Ω f h) := by
  apply ContinuousMap.measurable_iff_eval.mpr
  intro z
  exact (f.continuous.comp (continuous_id.add continuous_const)).measurable.mul
    (Real.smoothTransition.continuous.measurable.comp
      (measurable_const.sub (measurable_const.mul
        (measurable_const.div (Metric.continuous_infDist_pt Ωᶜ).measurable))))

def localLaw (Ω : Set (Space d)) (hvol : volume Ω = 1) (f : Field d) (h : ℝ) :
    ProbabilityMeasure (Field d) :=
  ⟨(volume.restrict Ω).map (localField Ω f h), ⟨by
    rw [Measure.map_apply (measurable_localField Ω f h) MeasurableSet.univ,
      preimage_univ, Measure.restrict_apply_univ, hvol]⟩⟩

/-- Distinct connected components of the set where `f` is nonzero in `Ω`. -/
def nodalDomains (Ω : Set (Space d)) (f : Field d) : Set (Set (Space d)) :=
  let nonzero := {x ∈ Ω | f x ≠ 0}
  connectedComponentIn nonzero '' nonzero

def containedNodalCount (R : ℝ) (f : Field d) : ℝ≥0∞ :=
  ({D ∈ nodalDomains univ f | D ⊆ Metric.ball (0 : Space d) R}.encard : ℝ≥0∞)

def expectedNodalDensity (μ : ProbabilityMeasure (Field d)) (R : ℝ) : ℝ≥0∞ :=
  (∫⁻ f, containedNodalCount R f ∂(μ : Measure (Field d))) /
    volume (Metric.ball (0 : Space d) R)

end

end BerryNodalCounts

open BerryNodalCounts in
theorem nodal_density_of_berry_local_limit {d : ℕ} (hd : 3 ≤ d)
    (Ω : Set (Space d)) (hOpen : IsOpen Ω) (hBounded : Bornology.IsBounded Ω)
    (hSmooth : HasSmoothBoundary Ω) (hvol : volume Ω = 1)
    (h : ℕ → ℝ) (hhPos : ∀ n, 0 < h n) (hhLim : Tendsto h atTop (𝓝 0))
    (φ : ℕ → Field d) (hDirichlet : ∀ n, IsDirichletEigenfunction Ω (h n) (φ n))
    (hOrthonormal : ∀ n m : ℕ, (∫ x in Ω, φ n x * φ m x) = if n = m then 1 else 0)
    (μ : ProbabilityMeasure (Field d)) (hBerry : IsBerryLaw μ)
    (hLocal : Tendsto (fun n => localLaw Ω hvol (φ n) (h n)) atTop (𝓝 μ))
    (cNS : ℝ≥0) (hNS : Tendsto (expectedNodalDensity μ) atTop (𝓝 (cNS : ℝ≥0∞))) :
    Tendsto (fun n => ENNReal.ofReal (h n) ^ d * ((nodalDomains Ω (φ n)).encard : ℝ≥0∞))
      atTop (𝓝 (cNS : ℝ≥0∞)) := by sorry
