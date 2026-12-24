import Mathlib

/-!
# YM-A10 · Finite spatial box has a transfer gap

Physics Commons, Yang–Mills roadmap, node YM-A10
(https://openrsi.foundation/openrsi-physics/#yang-mills).

Informal statement (roadmap). For the pure defining-representation `SU(N)` transfer kernel of
YM-A5 with positive time-like coupling on a finite spatial lattice, show that the top eigenvalue
`Λ₀` is simple and, on a nonzero orthogonal complement, `sup σ(T|_{Ω^⊥}) / Λ₀ < 1`. Use the
stationary free or ordinary periodic spatial conditions of YM-A5.

Formal model used here.
* The spatial lattice is abstract: vertices `V`, a finite type of oriented spatial links `E` with
  endpoints `src tgt : E → V`, and a finite type of spatial plaquettes `P`, each a closed edge path
  `plaq p : List (E × Bool)` (step `(e, true)` along `e`, `(e, false)` against `e`). This covers
  free boxes and periodic boxes in any dimension.
* The gauge group is any second-countable compact Hausdorff group `G` with a Haar probability
  measure `μ` (left and right invariant) and a continuous unitary representation
  `ρ : G →* unitaryGroup (Fin n) ℂ`. The roadmap case is `G = SU(N)`, `N ≥ 2`, with `ρ` the
  defining representation; the statement below is the same statement for every such `G` and `ρ`.
* The transfer kernel in temporal gauge, with spatial coupling `βs` and time-like coupling
  `βt > 0`, is
  `K(U, U') = exp(βs/2 · S(U)) · exp(βt · ∑_e Re tr ρ(U_e U'_e⁻¹)) · exp(βs/2 · S(U'))`,
  where `S(U) = ∑_p Re tr ρ(U_p)` is the spatial plaquette action. On gauge-invariant functions
  the gauge projection of the temporal-gauge transfer matrix acts as the identity, so the transfer
  operator on the gauge-invariant space is the integral operator with kernel `K` restricted there.
* `T` is any bounded operator on `L²(G^E, μ^E)` that acts as the integral operator with kernel
  `K` (hypothesis `hT`); such an operator exists because `K` is bounded and continuous.
* The physical Hilbert space is the gauge-invariant part of `L²`: classes `f` with
  `f ∘ gauge h = f` almost everywhere for every gauge transformation `h : V → G`.
* "Top eigenvalue `Λ₀`" is stated as: `Λ₀ > 0` is an eigenvalue with a gauge-invariant
  eigenvector `Ω`, and `Λ₀` bounds the quadratic form of `T` on the gauge-invariant space.
  Simplicity: every gauge-invariant `Λ₀`-eigenvector is a multiple of `Ω`. The gap
  `sup σ(T|_{Ω^⊥}) / Λ₀ < 1` is stated in its quadratic-form version: there is `δ < 1` with
  `Re ⟨T ψ, ψ⟩ ≤ δ Λ₀ ‖ψ‖²` for every gauge-invariant `ψ ⊥ Ω` (true trivially when that
  complement is zero).

Target: `transfer_gap`.
-/

open MeasureTheory

namespace YMA10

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

/-- The spatial plaquette action `S(U) = ∑_p Re tr ρ(U_p)`. -/
noncomputable def spatialAction [Fintype P] (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ)
    (plaq : P → List (E × Bool)) (U : E → G) : ℝ :=
  ∑ p, (Matrix.trace ((ρ (holonomy U (plaq p)) : Matrix (Fin n) (Fin n) ℂ))).re

/-- The temporal-gauge transfer kernel
`K(U, U') = exp(βs/2 · S(U)) · exp(βt · ∑_e Re tr ρ(U_e U'_e⁻¹)) · exp(βs/2 · S(U'))`. -/
noncomputable def transferKernel [Fintype E] [Fintype P] (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ)
    (βs βt : ℝ) (plaq : P → List (E × Bool)) (U U' : E → G) : ℝ :=
  Real.exp (βs / 2 * spatialAction ρ plaq U) *
    Real.exp (βt * ∑ e, (Matrix.trace ((ρ (U e * (U' e)⁻¹) : Matrix (Fin n) (Fin n) ℂ))).re) *
    Real.exp (βs / 2 * spatialAction ρ plaq U')

/-- A function on link configurations is gauge invariant (almost everywhere) if
`f ∘ gauge h = f` a.e. for every gauge transformation `h`. -/
def GaugeInvariant [MeasurableSpace G] (src tgt : E → V) (ν : Measure (E → G))
    (f : (E → G) → ℂ) : Prop :=
  ∀ h : V → G, (fun U => f (gauge src tgt h U)) =ᵐ[ν] f

local notation "⟪" x ", " y "⟫" => @inner ℂ _ _ x y

variable [TopologicalSpace G] [IsTopologicalGroup G] [CompactSpace G] [T2Space G]
  [SecondCountableTopology G] [MeasurableSpace G] [BorelSpace G] [Fintype E] [Fintype P]

/-- **YM-A10.** The transfer operator on the gauge-invariant space has a simple top eigenvalue
`Λ₀ > 0` and a spectral gap below it. -/
theorem transfer_gap (μ : Measure G) [IsProbabilityMeasure μ] [μ.IsMulLeftInvariant]
    [μ.IsMulRightInvariant] (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ)
    (hρ : Continuous fun g => (ρ g : Matrix (Fin n) (Fin n) ℂ))
    (src tgt : E → V) (plaq : P → List (E × Bool)) (hplaq : ∀ p, IsLoop src tgt (plaq p))
    (βs βt : ℝ) (hβt : 0 < βt)
    (T : Lp ℂ 2 (Measure.pi fun _ : E => μ) →L[ℂ] Lp ℂ 2 (Measure.pi fun _ : E => μ))
    (hT : ∀ f : Lp ℂ 2 (Measure.pi fun _ : E => μ),
      (T f : (E → G) → ℂ) =ᵐ[Measure.pi fun _ : E => μ]
        fun U => ∫ U', (transferKernel ρ βs βt plaq U U' : ℂ) * f U' ∂(Measure.pi fun _ : E => μ)) :
    ∃ Λ₀ : ℝ, 0 < Λ₀ ∧
      ∃ Ω : Lp ℂ 2 (Measure.pi fun _ : E => μ),
        GaugeInvariant src tgt (Measure.pi fun _ : E => μ) Ω ∧ Ω ≠ 0 ∧ T Ω = (Λ₀ : ℂ) • Ω ∧
        (∀ ψ : Lp ℂ 2 (Measure.pi fun _ : E => μ),
          GaugeInvariant src tgt (Measure.pi fun _ : E => μ) ψ →
            T ψ = (Λ₀ : ℂ) • ψ → ∃ c : ℂ, ψ = c • Ω) ∧
        (∀ ψ : Lp ℂ 2 (Measure.pi fun _ : E => μ),
          GaugeInvariant src tgt (Measure.pi fun _ : E => μ) ψ →
            (⟪T ψ, ψ⟫).re ≤ Λ₀ * ‖ψ‖ ^ 2) ∧
        ∃ δ : ℝ, δ < 1 ∧ ∀ ψ : Lp ℂ 2 (Measure.pi fun _ : E => μ),
          GaugeInvariant src tgt (Measure.pi fun _ : E => μ) ψ → ⟪Ω, ψ⟫ = 0 →
            (⟪T ψ, ψ⟫).re ≤ δ * Λ₀ * ‖ψ‖ ^ 2 := by
  sorry

end YMA10
