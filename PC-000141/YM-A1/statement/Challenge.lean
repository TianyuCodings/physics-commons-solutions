import Mathlib

/-!
# YM-A1 · Finite Wilson measure

Physics Commons, Yang–Mills roadmap, node YM-A1
(https://openrsi.foundation/openrsi-physics/#yang-mills).

Informal statement (roadmap). For a compact Lie group `G`, a continuous finite-dimensional unitary
representation `ρ` and real `b`, let `dμ = Z⁻¹ exp(b ∑_p Re Tr_ρ U_p) ∏_e dU_e` with Haar
probability on each edge of a finite box or torus. Prove `0 < Z < ∞` and invariance under gauge
transformations `U_{xy} ↦ h_x U_{xy} h_y⁻¹`.

Formal model used here.
* The lattice is abstract: vertices `V`, a finite type of oriented edges `E` with endpoints
  `src tgt : E → V`, and a finite type of plaquettes `P`, each given as an edge path
  `plaq p : List (E × Bool)` (step `(e, true)` along `e`, `(e, false)` against `e`). This covers
  finite boxes and tori in any dimension. Gauge invariance (`wilsonMeasure_gauge_invariant`)
  assumes every plaquette path is closed.
* `G` is a second-countable compact topological group (every compact Lie group is one; the Lie
  structure itself is not needed) with its Borel σ-algebra, and
  `μ` is its Haar probability measure, which on a compact group is left and right invariant.
* `ρ : G →* unitaryGroup (Fin n) ℂ` is a unitary representation of dimension `n`, continuous by
  hypothesis `hρ`.
* Scope: free (finite box) or periodic (torus) conditions. Fixed boundary data are not modelled.

Targets: `partitionFunction_integrable_pos`, `wilsonMeasure_isProbabilityMeasure`,
`wilsonMeasure_gauge_invariant`.
-/

open MeasureTheory

namespace YMA1


variable {V E G : Type*}

/-- Start vertex of a step. -/
def stepStart (src tgt : E → V) (s : E × Bool) : V := if s.2 then src s.1 else tgt s.1

/-- End vertex of a step. -/
def stepEnd (src tgt : E → V) (s : E × Bool) : V := if s.2 then tgt s.1 else src s.1

/-- `IsPath src tgt l a b`: the step list `l` is an edge path from `a` to `b`. -/
def IsPath (src tgt : E → V) : List (E × Bool) → V → V → Prop
  | [], a, b => a = b
  | s :: l, a, b => stepStart src tgt s = a ∧ IsPath src tgt l (stepEnd src tgt s) b

/-- A closed path (loop). -/
def IsLoop (src tgt : E → V) (l : List (E × Bool)) : Prop := ∃ a, IsPath src tgt l a a

variable [Group G]

/-- Parallel transport along a path: the ordered product of `U e` (along) or `(U e)⁻¹` (against),
first step on the left. -/
def holonomy (U : E → G) : List (E × Bool) → G
  | [] => 1
  | s :: l => (if s.2 then U s.1 else (U s.1)⁻¹) * holonomy U l

/-- The gauge transformation `U_{xy} ↦ h_x U_{xy} h_y⁻¹` by `h : V → G`. -/
def gauge (src tgt : E → V) (h : V → G) (U : E → G) : E → G :=
  fun e => h (src e) * U e * (h (tgt e))⁻¹


variable {P : Type*} {n : ℕ}

/-- The Wilson action `b ∑_p Re tr_ρ(U_p)`, with `U_p` the holonomy around plaquette `p`. -/
noncomputable def wilsonAction [Fintype P] (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ) (b : ℝ)
    (plaq : P → List (E × Bool)) (U : E → G) : ℝ :=
  b * ∑ p, (Matrix.trace ((ρ (holonomy U (plaq p)) : Matrix (Fin n) (Fin n) ℂ))).re

variable [MeasurableSpace G]

/-- The partition function `Z = ∫ exp(b ∑_p Re tr_ρ U_p) ∏_e dμ(U_e)`. -/
noncomputable def partitionFunction [Fintype E] [Fintype P] (μ : Measure G)
    (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ) (b : ℝ) (plaq : P → List (E × Bool)) : ℝ :=
  ∫ U, Real.exp (wilsonAction ρ b plaq U) ∂(Measure.pi fun _ : E => μ)

/-- The finite Wilson measure `Z⁻¹ exp(b ∑_p Re tr_ρ U_p) ∏_e dμ(U_e)` on configurations `E → G`. -/
noncomputable def wilsonMeasure [Fintype E] [Fintype P] (μ : Measure G)
    (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ) (b : ℝ) (plaq : P → List (E × Bool)) :
    Measure (E → G) :=
  (Measure.pi fun _ : E => μ).withDensity fun U =>
    ENNReal.ofReal (Real.exp (wilsonAction ρ b plaq U) / partitionFunction μ ρ b plaq)

variable [TopologicalSpace G] [IsTopologicalGroup G] [CompactSpace G]
  [SecondCountableTopology G] [BorelSpace G] [Fintype E] [Fintype P]
  (μ : Measure G) [IsProbabilityMeasure μ] [μ.IsMulLeftInvariant] [μ.IsMulRightInvariant]
  (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ) (b : ℝ) (plaq : P → List (E × Bool))

/-- **YM-A1, part 1.** `0 < Z < ∞`: the Boltzmann weight is integrable and `Z > 0`. -/
theorem partitionFunction_integrable_pos
    (hρ : Continuous fun g => (ρ g : Matrix (Fin n) (Fin n) ℂ)) :
    Integrable (fun U => Real.exp (wilsonAction ρ b plaq U)) (Measure.pi fun _ : E => μ) ∧
      0 < partitionFunction μ ρ b plaq := by
  sorry

/-- **YM-A1, part 2.** The finite Wilson measure is a probability measure. -/
theorem wilsonMeasure_isProbabilityMeasure
    (hρ : Continuous fun g => (ρ g : Matrix (Fin n) (Fin n) ℂ)) :
    IsProbabilityMeasure (wilsonMeasure μ ρ b plaq) := by
  sorry

/-- **YM-A1, part 3.** Gauge invariance: for closed plaquette paths, every gauge transformation
`U_{xy} ↦ h_x U_{xy} h_y⁻¹` preserves the finite Wilson measure. -/
theorem wilsonMeasure_gauge_invariant
    (hρ : Continuous fun g => (ρ g : Matrix (Fin n) (Fin n) ℂ)) (src tgt : E → V)
    (hplaq : ∀ p, IsLoop src tgt (plaq p)) (h : V → G) :
    Measure.map (gauge src tgt h) (wilsonMeasure μ ρ b plaq) = wilsonMeasure μ ρ b plaq := by
  sorry

end YMA1
