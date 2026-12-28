import Mathlib

open MeasureTheory Filter
open scoped BigOperators Classical NNReal Topology

namespace EAQuench

noncomputable section

abbrev Site (d : ℕ) := Fin d → ℤ
abbrev Bond (d : ℕ) := Site d × Fin d
abbrev Couplings (d : ℕ) := Bond d → ℝ
abbrev Spins (d : ℕ) := Site d → Bool
abbrev Pattern {d : ℕ} (region : Finset (Site d)) := region → Bool
abbrev SpinMeasure (d : ℕ) := ProbabilityMeasure (Spins d)

-- Use the Borel σ-algebra of the weak topology when a spin measure is an outcome.
local instance (d : ℕ) : MeasurableSpace (SpinMeasure d) := borel (SpinMeasure d)
local instance (d : ℕ) : BorelSpace (SpinMeasure d) := ⟨rfl⟩

-- The countable bond product supplies a countable basis for the product Borel instance.
local instance (d : ℕ) : SecondCountableTopologyEither (Couplings d) (SpinMeasure d) :=
  ⟨Or.inl inferInstance⟩

abbrev JointLaw (d : ℕ) := ProbabilityMeasure (Couplings d × SpinMeasure d)

variable {d : ℕ}

/-- The positive coordinate step indexed by `i`. -/
def step (i : Fin d) : Site d := fun j => if i = j then 1 else 0

def spin (s : Bool) : ℝ := if s then 1 else -1

def box (d n : ℕ) : Finset (Site d) :=
  Fintype.piFinset fun _ : Fin d => Finset.Icc (-(n : ℤ)) (n : ℤ)

def replace (region : Finset (Site d)) (a : Pattern region) (ω : Spins d) : Spins d :=
  fun x => if h : x ∈ region then a ⟨x, h⟩ else ω x

def cylinder (region : Finset (Site d)) (a : Pattern region) : Set (Spins d) :=
  {ω | ∀ x : region, ω x = a x}

def cylinderIndicator (region : Finset (Site d)) (a : Pattern region) (ω : Spins d) : ℝ :=
  (cylinder region a).indicator (fun _ => 1) ω

/-- Each bond is indexed by its lower endpoint and positive coordinate direction. -/
def touchingBonds (region : Finset (Site d)) : Finset (Bond d) :=
  let outgoing := region ×ˢ (Finset.univ : Finset (Fin d))
  outgoing ∪ outgoing.image (fun edge => (edge.1 - step edge.2, edge.2))

def boltzmannWeight (β : ℝ) (J : Couplings d) (region : Finset (Site d)) (ω : Spins d) : ℝ :=
  Real.exp (β * ∑ edge ∈ touchingBonds region,
    J edge * spin (ω edge.1) * spin (ω (edge.1 + step edge.2)))

def blockProbability (β : ℝ) (J : Couplings d) (region : Finset (Site d))
    (ω : Spins d) (a : Pattern region) : ℝ :=
  boltzmannWeight β J region (replace region a ω) /
    (∑ b : Pattern region, boltzmannWeight β J region (replace region b ω))

def siteProbability (β : ℝ) (J : Couplings d) (ω : Spins d) (x : Site d) (s : Bool) : ℝ :=
  blockProbability β J {x} ω (fun _ => s)

/-- Rows index initial patterns and columns index final patterns. The exterior is held at +1. -/
def boxGenerator (β : ℝ) (J : Couplings d) (region : Finset (Site d)) :
    Matrix (Pattern region) (Pattern region) ℝ :=
  fun a b =>
    (∑ x : region,
      if Function.update a x (b x) = b then
        siteProbability β J (replace region a (fun _ => true)) x (b x)
      else 0) - (if a = b then (region.card : ℝ) else 0)

/-- The finite-volume cylinder probability from independent fair spins inside the box. -/
def boxCylinderProbability (β : ℝ) (J : Couplings d) (t : ℝ≥0) (n : ℕ)
    (region : Finset (Site d)) (a : Pattern region) : ℝ :=
  let Λ := box d n
  let transition := NormedSpace.exp ((t : ℝ) • boxGenerator β J Λ)
  (∑ initial : Pattern Λ, ∑ final : Pattern Λ,
    transition initial final * cylinderIndicator region a (replace Λ final (fun _ => true))) /
    (Fintype.card (Pattern Λ) : ℝ)

/-- Cylinder marginals of the infinite-volume rate-one heat-bath quench. -/
structure Quench (d : ℕ) (β : ℝ) where
  atTime : ℝ≥0 → Couplings d → SpinMeasure d
  measurable_atTime : ∀ t, Measurable (atTime t)
  tendsto_cylinder : ∀ (t : ℝ≥0) (J : Couplings d) (region : Finset (Site d))
    (a : Pattern region),
    Tendsto (fun n => boxCylinderProbability β J t n region a) atTop
      (𝓝 ((atTime t J : Measure (Spins d)).real (cylinder region a)))

def disorderLaw (d : ℕ) (variance : ℝ≥0) : ProbabilityMeasure (Couplings d) :=
  ⟨Measure.infinitePi (fun _ : Bond d => ProbabilityTheory.gaussianReal 0 variance), inferInstance⟩

def jointLaw (variance : ℝ≥0) {β : ℝ} (q : Quench d β) (t : ℝ≥0) : JointLaw d :=
  (disorderLaw d variance).map (fun J => (J, q.atTime t J))

/-- Invariance under each finite-block Gibbs resampling kernel, tested on all cylinders. -/
def IsDLR (β : ℝ) (J : Couplings d) (ρ : SpinMeasure d) : Prop :=
  ∀ (region observed : Finset (Site d)) (a : Pattern observed),
    (∫ ω, ∑ b : Pattern region,
      blockProbability β J region ω b * cylinderIndicator observed a (replace region b ω)
      ∂(ρ : Measure (Spins d))) = (ρ : Measure (Spins d)).real (cylinder observed a)

/-- A weak limit along a deterministic sequence of times tending to infinity. -/
def IsTimeLimit (variance : ℝ≥0) {β : ℝ} (q : Quench d β) (μ : JointLaw d) : Prop :=
  ∃ times : ℕ → ℝ≥0, Tendsto times atTop atTop ∧
    Tendsto (fun n => jointLaw variance q (times n)) atTop (𝓝 μ)

theorem exists_gibbs_time_limit {d : ℕ} (_hd : 0 < d) {β : ℝ} (_hβ : 0 < β)
    (variance : ℝ≥0) (_hv : 0 < variance) :
    ∃ (q : Quench d β) (μ : JointLaw d), IsTimeLimit variance q μ ∧
      (μ : Measure (Couplings d × SpinMeasure d)).support ⊆ {p | IsDLR β p.1 p.2} := by sorry

theorem joint_time_limit_unique {d : ℕ} (_hd : 0 < d) {β : ℝ} (_hβ : 0 < β)
    (variance : ℝ≥0) (_hv : 0 < variance) (q : Quench d β) (μ ν : JointLaw d)
    (hμ : IsTimeLimit variance q μ) (hν : IsTimeLimit variance q ν) :
    μ = ν := by sorry

end

end EAQuench
