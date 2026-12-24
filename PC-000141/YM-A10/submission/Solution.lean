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

section ProofHelpers

set_option linter.unusedSectionVars false

private lemma holonomy_continuous (l : List (E × Bool)) :
    Continuous (fun U : E → G => holonomy U l) := by
  induction l with
  | nil => simpa [holonomy] using continuous_const
  | cons s l ih =>
    simp only [holonomy]
    refine Continuous.mul ?_ ih
    cases s.2
    · exact (continuous_apply s.1).inv
    · exact continuous_apply s.1

private lemma spatialAction_continuous (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ)
    (hρ : Continuous fun g => (ρ g : Matrix (Fin n) (Fin n) ℂ))
    (plaq : P → List (E × Bool)) :
    Continuous (spatialAction ρ plaq) := by
  unfold spatialAction
  refine continuous_finsetSum _ fun p _ => ?_
  have h1 : Continuous (fun U : E → G => (ρ (holonomy U (plaq p)) : Matrix (Fin n) (Fin n) ℂ)) :=
    hρ.comp (holonomy_continuous (plaq p))
  have h2 : Continuous (fun A : Matrix (Fin n) (Fin n) ℂ => Matrix.trace A) := by
    simp only [Matrix.trace, Matrix.diag]
    exact continuous_finsetSum _ fun i _ => (continuous_apply i).comp (continuous_apply i)
  exact Complex.continuous_re.comp (h2.comp h1)

private lemma transferKernel_continuous (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ)
    (hρ : Continuous fun g => (ρ g : Matrix (Fin n) (Fin n) ℂ))
    (βs βt : ℝ) (plaq : P → List (E × Bool)) :
    Continuous (fun p : (E → G) × (E → G) => transferKernel ρ βs βt plaq p.1 p.2) := by
  unfold transferKernel
  have hS : Continuous (spatialAction ρ plaq) := spatialAction_continuous ρ hρ plaq
  have htrace : Continuous (fun A : Matrix (Fin n) (Fin n) ℂ => Matrix.trace A) := by
    simp only [Matrix.trace, Matrix.diag]
    exact continuous_finsetSum _ fun i _ => (continuous_apply i).comp (continuous_apply i)
  refine Continuous.mul (Continuous.mul ?_ ?_) ?_
  · exact Real.continuous_exp.comp (continuous_const.mul (hS.comp continuous_fst))
  · refine Real.continuous_exp.comp (continuous_const.mul (continuous_finsetSum _ fun e _ => ?_))
    have hmul : Continuous (fun p : (E → G) × (E → G) => p.1 e * (p.2 e)⁻¹) :=
      ((continuous_apply e).comp continuous_fst).mul ((continuous_apply e).comp continuous_snd).inv
    exact Complex.continuous_re.comp (htrace.comp (hρ.comp hmul))
  · exact Real.continuous_exp.comp (continuous_const.mul (hS.comp continuous_snd))

private lemma transferKernel_pos (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ)
    (βs βt : ℝ) (plaq : P → List (E × Bool)) (U U' : E → G) :
    0 < transferKernel ρ βs βt plaq U U' := by
  unfold transferKernel
  positivity

private lemma trace_rho_inv_re (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ) (g : G) :
    (Matrix.trace (ρ g⁻¹ : Matrix (Fin n) (Fin n) ℂ)).re =
      (Matrix.trace (ρ g : Matrix (Fin n) (Fin n) ℂ)).re := by
  have h1 : (ρ g⁻¹ : Matrix (Fin n) (Fin n) ℂ) = star (ρ g : Matrix (Fin n) (Fin n) ℂ) := by
    rw [map_inv]
    rfl
  rw [h1, Matrix.star_eq_conjTranspose, Matrix.trace_conjTranspose]
  simp

private lemma transferKernel_symm (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ)
    (βs βt : ℝ) (plaq : P → List (E × Bool)) (U U' : E → G) :
    transferKernel ρ βs βt plaq U U' = transferKernel ρ βs βt plaq U' U := by
  unfold transferKernel
  have hsum :
      (∑ e : E, (Matrix.trace (ρ (U e * (U' e)⁻¹) : Matrix (Fin n) (Fin n) ℂ)).re) =
        ∑ e : E, (Matrix.trace (ρ (U' e * (U e)⁻¹) : Matrix (Fin n) (Fin n) ℂ)).re := by
    refine Finset.sum_congr rfl fun e _ => ?_
    have hinv : U' e * (U e)⁻¹ = (U e * (U' e)⁻¹)⁻¹ := by group
    rw [hinv, trace_rho_inv_re]
  rw [hsum]
  ring

private lemma holonomy_gauge (src tgt : E → V) (h : V → G) (U : E → G) :
    ∀ (l : List (E × Bool)) (a b : V), IsPath src tgt l a b →
      holonomy (gauge src tgt h U) l = h a * holonomy U l * (h b)⁻¹
  | [], a, b, hl => by
    simp only [IsPath] at hl
    subst hl
    simp [holonomy]
  | s :: l, a, b, hl => by
    simp only [IsPath] at hl
    rcases hl with ⟨hstart, htail⟩
    have ih := holonomy_gauge src tgt h U l (stepEnd src tgt s) b htail
    simp only [holonomy]
    rw [ih]
    rcases s with ⟨e, dir⟩
    cases dir
    · simp only [stepStart, stepEnd, Bool.false_eq_true, ↓reduceIte] at hstart ⊢
      subst hstart
      simp only [gauge]
      group
    · simp only [stepStart, stepEnd, ↓reduceIte] at hstart ⊢
      subst hstart
      simp only [gauge]
      group

private lemma trace_rho_conj (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ) (g x : G) :
    Matrix.trace (ρ (g * x * g⁻¹) : Matrix (Fin n) (Fin n) ℂ) =
      Matrix.trace (ρ x : Matrix (Fin n) (Fin n) ℂ) := by
  have hmul : (ρ (g * x * g⁻¹) : Matrix (Fin n) (Fin n) ℂ) =
      (ρ g : Matrix (Fin n) (Fin n) ℂ) * (ρ x : Matrix (Fin n) (Fin n) ℂ) *
        (ρ g⁻¹ : Matrix (Fin n) (Fin n) ℂ) := by
    simp [map_mul]
  have hinv : (ρ g⁻¹ : Matrix (Fin n) (Fin n) ℂ) * (ρ g : Matrix (Fin n) (Fin n) ℂ) = 1 := by
    have : ρ g⁻¹ * ρ g = 1 := by rw [← map_mul, inv_mul_cancel, map_one]
    exact congrArg Subtype.val this
  rw [hmul, Matrix.trace_mul_comm, ← Matrix.mul_assoc, hinv, Matrix.one_mul]

private lemma spatialAction_gauge (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ)
    (src tgt : E → V) (plaq : P → List (E × Bool)) (hplaq : ∀ p, IsLoop src tgt (plaq p))
    (h : V → G) (U : E → G) :
    spatialAction ρ plaq (gauge src tgt h U) = spatialAction ρ plaq U := by
  unfold spatialAction
  refine Finset.sum_congr rfl fun p _ => ?_
  obtain ⟨a, ha⟩ := hplaq p
  rw [holonomy_gauge src tgt h U (plaq p) a a ha, trace_rho_conj]

private lemma transferKernel_gauge (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ)
    (src tgt : E → V) (plaq : P → List (E × Bool)) (hplaq : ∀ p, IsLoop src tgt (plaq p))
    (βs βt : ℝ) (h : V → G) (U U' : E → G) :
    transferKernel ρ βs βt plaq (gauge src tgt h U) (gauge src tgt h U') =
      transferKernel ρ βs βt plaq U U' := by
  unfold transferKernel
  rw [spatialAction_gauge ρ src tgt plaq hplaq h U,
      spatialAction_gauge ρ src tgt plaq hplaq h U']
  have hsum :
      (∑ e : E, (Matrix.trace
          (ρ (gauge src tgt h U e * (gauge src tgt h U' e)⁻¹) :
            Matrix (Fin n) (Fin n) ℂ)).re) =
        ∑ e : E, (Matrix.trace (ρ (U e * (U' e)⁻¹) : Matrix (Fin n) (Fin n) ℂ)).re := by
    refine Finset.sum_congr rfl fun e _ => ?_
    have hconj : gauge src tgt h U e * (gauge src tgt h U' e)⁻¹ =
        h (src e) * (U e * (U' e)⁻¹) * (h (src e))⁻¹ := by
      simp only [gauge]
      group
    rw [hconj, trace_rho_conj]
  rw [hsum]

private lemma measurePreserving_gauge (μ : Measure G) [IsProbabilityMeasure μ]
    [μ.IsMulLeftInvariant] [μ.IsMulRightInvariant] (src tgt : E → V) (h : V → G) :
    MeasurePreserving (gauge src tgt h) (Measure.pi fun _ : E => μ) (Measure.pi fun _ : E => μ) := by
  have hcoord : ∀ e : E, MeasurePreserving (fun x : G => h (src e) * x * (h (tgt e))⁻¹) μ μ :=
    fun e => (measurePreserving_mul_right μ (h (tgt e))⁻¹).comp
      (measurePreserving_mul_left μ (h (src e)))
  exact measurePreserving_pi (fun _ : E => μ) (fun _ : E => μ) hcoord

end ProofHelpers

section KernelOperator

open Filter Topology BoundedContinuousFunction
open scoped ComplexConjugate BoundedContinuousFunction

set_option linter.unusedSectionVars false

variable {X : Type*} [TopologicalSpace X] [CompactSpace X] [T2Space X]
  [SecondCountableTopology X] [MeasurableSpace X] [BorelSpace X]

private lemma nonempty_of_isProbabilityMeasure (ν : Measure X) [IsProbabilityMeasure ν] :
    Nonempty X := by
  by_contra h
  rw [not_nonempty_iff] at h
  have h1 : ν Set.univ = 1 := measure_univ
  have h2 : (Set.univ : Set X) = ∅ := Set.eq_empty_of_isEmpty _
  rw [h2, measure_empty] at h1
  exact zero_ne_one h1

private lemma kernel_bounds (ν : Measure X) [IsProbabilityMeasure ν]
    (K : X → X → ℝ) (hK_cont : Continuous fun p : X × X => K p.1 p.2)
    (hK_pos : ∀ x y, 0 < K x y) :
    ∃ m M : ℝ, 0 < m ∧ 0 < M ∧ ∀ x y : X, m ≤ K x y ∧ K x y ≤ M := by
  have : Nonempty X := nonempty_of_isProbabilityMeasure ν
  have hne : (Set.univ : Set (X × X)).Nonempty := Set.univ_nonempty
  obtain ⟨pmin, -, hpmin⟩ := isCompact_univ.exists_isMinOn hne hK_cont.continuousOn
  obtain ⟨pmax, -, hpmax⟩ := isCompact_univ.exists_isMaxOn hne hK_cont.continuousOn
  exact ⟨K pmin.1 pmin.2, K pmax.1 pmax.2, hK_pos pmin.1 pmin.2, hK_pos pmax.1 pmax.2,
    fun x y => ⟨isMinOn_univ_iff.mp hpmin (x, y), isMaxOn_univ_iff.mp hpmax (x, y)⟩⟩

private noncomputable def oneLp (ν : Measure X) [IsProbabilityMeasure ν] : Lp ℂ 2 ν :=
  (memLp_const (1 : ℂ)).toLp (fun _ => (1 : ℂ))

private lemma coeFn_oneLp (ν : Measure X) [IsProbabilityMeasure ν] :
    (oneLp ν : X → ℂ) =ᵐ[ν] fun _ => (1 : ℂ) :=
  MemLp.coeFn_toLp (memLp_const (1 : ℂ))

private lemma norm_oneLp (ν : Measure X) [IsProbabilityMeasure ν] :
    ‖oneLp ν‖ = 1 := by
  have h1 : ⟪oneLp ν, oneLp ν⟫ = (1 : ℂ) := by
    rw [L2.inner_def]
    have hcongr : (fun x => ⟪(oneLp ν : X → ℂ) x, (oneLp ν : X → ℂ) x⟫) =ᵐ[ν] fun _ => (1 : ℂ) := by
      filter_upwards [coeFn_oneLp ν] with x hx
      simp [hx]
    rw [integral_congr_ae hcongr]
    simp
  have hsq : ‖oneLp ν‖ ^ 2 = 1 := by
    have := inner_self_eq_norm_sq (𝕜 := ℂ) (oneLp ν)
    rw [h1] at this
    simpa using this.symm
  nlinarith [norm_nonneg (oneLp ν)]

private lemma memLp_abs {ν : Measure X} (f : Lp ℂ 2 ν) :
    MemLp (fun x => (‖f x‖ : ℂ)) 2 ν := by
  refine (Lp.memLp f).mono ?_ ?_
  · exact Complex.continuous_ofReal.comp_aestronglyMeasurable (Lp.aestronglyMeasurable f).norm
  · exact Filter.Eventually.of_forall fun x => by simp

private noncomputable def absLp {ν : Measure X} (f : Lp ℂ 2 ν) : Lp ℂ 2 ν :=
  (memLp_abs f).toLp (fun x => (‖f x‖ : ℂ))

private lemma coeFn_absLp {ν : Measure X} (f : Lp ℂ 2 ν) :
    (absLp f : X → ℂ) =ᵐ[ν] fun x => (‖f x‖ : ℂ) :=
  MemLp.coeFn_toLp (memLp_abs f)

private lemma norm_absLp {ν : Measure X} (f : Lp ℂ 2 ν) :
    ‖absLp f‖ = ‖f‖ := by
  have hsq : ‖absLp f‖ ^ 2 = ‖f‖ ^ 2 := by
    have h1 : (‖absLp f‖ ^ 2 : ℂ) = ⟪absLp f, absLp f⟫ := by
      simp
    have h2 : (‖f‖ ^ 2 : ℂ) = ⟪f, f⟫ := by
      simp
    have heq : ⟪absLp f, absLp f⟫ = ⟪f, f⟫ := by
      rw [L2.inner_def, L2.inner_def]
      refine integral_congr_ae ?_
      filter_upwards [coeFn_absLp f] with x hx
      rw [hx]
      simp
    exact_mod_cast h1.trans (heq.trans h2.symm)
  nlinarith [norm_nonneg (absLp f), norm_nonneg f]

private lemma memLp_re {ν : Measure X} (f : Lp ℂ 2 ν) :
    MemLp (fun x => ((f x).re : ℂ)) 2 ν := by
  refine (Lp.memLp f).mono ?_ ?_
  · exact Complex.continuous_ofReal.comp_aestronglyMeasurable
      (Complex.continuous_re.comp_aestronglyMeasurable (Lp.aestronglyMeasurable f))
  · exact Filter.Eventually.of_forall fun x => by
      simpa [Complex.norm_real] using Complex.abs_re_le_norm (f x)

private noncomputable def reLp {ν : Measure X} (f : Lp ℂ 2 ν) : Lp ℂ 2 ν :=
  (memLp_re f).toLp (fun x => ((f x).re : ℂ))

private lemma coeFn_reLp {ν : Measure X} (f : Lp ℂ 2 ν) :
    (reLp f : X → ℂ) =ᵐ[ν] fun x => ((f x).re : ℂ) :=
  MemLp.coeFn_toLp (memLp_re f)

private lemma memLp_im {ν : Measure X} (f : Lp ℂ 2 ν) :
    MemLp (fun x => ((f x).im : ℂ)) 2 ν := by
  refine (Lp.memLp f).mono ?_ ?_
  · exact Complex.continuous_ofReal.comp_aestronglyMeasurable
      (Complex.continuous_im.comp_aestronglyMeasurable (Lp.aestronglyMeasurable f))
  · exact Filter.Eventually.of_forall fun x => by
      simpa [Complex.norm_real] using Complex.abs_im_le_norm (f x)

private noncomputable def imLp {ν : Measure X} (f : Lp ℂ 2 ν) : Lp ℂ 2 ν :=
  (memLp_im f).toLp (fun x => ((f x).im : ℂ))

private lemma coeFn_imLp {ν : Measure X} (f : Lp ℂ 2 ν) :
    (imLp f : X → ℂ) =ᵐ[ν] fun x => ((f x).im : ℂ) :=
  MemLp.coeFn_toLp (memLp_im f)

private lemma Lp_integrable (ν : Measure X) [IsProbabilityMeasure ν] (f : Lp ℂ 2 ν) :
    Integrable (f : X → ℂ) ν :=
  (Lp.memLp f).integrable (by norm_num)

private lemma integral_norm_le_norm (ν : Measure X) [IsProbabilityMeasure ν] (f : Lp ℂ 2 ν) :
    ∫ x, ‖f x‖ ∂ν ≤ ‖f‖ := by
  have h1 : ⟪oneLp ν, absLp f⟫ = ((∫ x, ‖f x‖ ∂ν : ℝ) : ℂ) := by
    rw [L2.inner_def]
    have hcongr : (fun x => ⟪(oneLp ν : X → ℂ) x, (absLp f : X → ℂ) x⟫) =ᵐ[ν]
        fun x => (‖f x‖ : ℂ) := by
      filter_upwards [coeFn_oneLp ν, coeFn_absLp f] with x hx1 hx2
      simp [hx1, hx2]
    rw [integral_congr_ae hcongr, integral_complex_ofReal]
  have hcs := norm_inner_le_norm (𝕜 := ℂ) (oneLp ν) (absLp f)
  rw [h1, norm_oneLp, norm_absLp, one_mul, Complex.norm_real, Real.norm_of_nonneg] at hcs
  · exact hcs
  · exact integral_nonneg fun x => norm_nonneg _

private lemma integrable_kernel_mul (ν : Measure X) [IsProbabilityMeasure ν]
    (K : X → X → ℝ) (hK_cont : Continuous fun p : X × X => K p.1 p.2)
    (M : ℝ) (hM : ∀ x y, 0 < K x y ∧ K x y ≤ M) (f : Lp ℂ 2 ν) (x : X) :
    Integrable (fun y => (K x y : ℂ) * f y) ν := by
  have hKx : Continuous (fun y => (K x y : ℂ)) :=
    Complex.continuous_ofReal.comp (hK_cont.comp (continuous_const.prodMk continuous_id))
  refine ((Lp_integrable ν f).norm.const_mul M).mono'
    (hKx.aestronglyMeasurable.mul (Lp.aestronglyMeasurable f)) ?_
  refine Filter.Eventually.of_forall fun y => ?_
  rw [norm_mul, Complex.norm_real, Real.norm_of_nonneg (hM x y).1.le]
  exact mul_le_mul_of_nonneg_right (hM x y).2 (norm_nonneg _)

private lemma integrable_kernel_prod (ν : Measure X) [IsProbabilityMeasure ν]
    (K : X → X → ℝ) (hK_cont : Continuous fun p : X × X => K p.1 p.2)
    (M : ℝ) (hM : ∀ x y, 0 < K x y ∧ K x y ≤ M) (f g : Lp ℂ 2 ν) :
    Integrable (fun p : X × X => (K p.1 p.2 : ℂ) * conj (f p.2) * g p.1) (ν.prod ν) := by
  have hK_meas : AEStronglyMeasurable (fun p : X × X => (K p.1 p.2 : ℂ)) (ν.prod ν) :=
    (Complex.continuous_ofReal.comp hK_cont).aestronglyMeasurable
  have hf_meas : AEStronglyMeasurable (fun p : X × X => conj (f p.2)) (ν.prod ν) :=
    (Complex.continuous_conj.comp_aestronglyMeasurable (Lp.aestronglyMeasurable f)).comp_quasiMeasurePreserving
      Measure.quasiMeasurePreserving_snd
  have hg_meas : AEStronglyMeasurable (fun p : X × X => g p.1) (ν.prod ν) :=
    (Lp.aestronglyMeasurable g).comp_quasiMeasurePreserving Measure.quasiMeasurePreserving_fst
  have hdom : Integrable (fun p : X × X => M * (‖g p.1‖ * ‖f p.2‖)) (ν.prod ν) :=
    ((Lp_integrable ν g).norm.mul_prod (Lp_integrable ν f).norm).const_mul M
  refine hdom.mono' ((hK_meas.mul hf_meas).mul hg_meas) (Filter.Eventually.of_forall fun p => ?_)
  rw [norm_mul, norm_mul, Complex.norm_real, Real.norm_of_nonneg (hM p.1 p.2).1.le,
      RCLike.norm_conj]
  have h1 : K p.1 p.2 * ‖f p.2‖ * ‖g p.1‖ = K p.1 p.2 * (‖g p.1‖ * ‖f p.2‖) := by ring
  rw [h1]
  exact mul_le_mul_of_nonneg_right (hM p.1 p.2).2 (mul_nonneg (norm_nonneg _) (norm_nonneg _))

private lemma inner_T_eq_double_integral (ν : Measure X) [IsProbabilityMeasure ν]
    (K : X → X → ℝ) (T : Lp ℂ 2 ν →L[ℂ] Lp ℂ 2 ν)
    (hT : ∀ f : Lp ℂ 2 ν, (T f : X → ℂ) =ᵐ[ν] fun x => ∫ y, (K x y : ℂ) * f y ∂ν)
    (f g : Lp ℂ 2 ν) :
    ⟪T f, g⟫ = ∫ x, ∫ y, (K x y : ℂ) * conj (f y) * g x ∂ν ∂ν := by
  rw [L2.inner_def]
  refine integral_congr_ae ?_
  filter_upwards [hT f] with x hx
  rw [hx, RCLike.inner_apply, ← integral_conj, ← integral_const_mul]
  congr 1
  ext y
  simp [mul_comm, mul_left_comm]

private lemma T_symmetric (ν : Measure X) [IsProbabilityMeasure ν]
    (K : X → X → ℝ) (hK_cont : Continuous fun p : X × X => K p.1 p.2)
    (hK_pos : ∀ x y, 0 < K x y) (hK_symm : ∀ x y, K x y = K y x)
    (T : Lp ℂ 2 ν →L[ℂ] Lp ℂ 2 ν)
    (hT : ∀ f : Lp ℂ 2 ν, (T f : X → ℂ) =ᵐ[ν] fun x => ∫ y, (K x y : ℂ) * f y ∂ν)
    (f g : Lp ℂ 2 ν) :
    ⟪T f, g⟫ = ⟪f, T g⟫ := by
  obtain ⟨_, M, _, _, hMM⟩ := kernel_bounds ν K hK_cont hK_pos
  have hint := integrable_kernel_prod ν K hK_cont M (fun x y => ⟨hK_pos x y, (hMM x y).2⟩) f g
  rw [inner_T_eq_double_integral ν K T hT f g, integral_integral_swap hint]
  rw [L2.inner_def]
  refine integral_congr_ae ?_
  filter_upwards [hT g] with y hy
  rw [hy, RCLike.inner_apply]
  have hrew : (fun x => (K x y : ℂ) * conj (f y) * g x) =
      fun x => conj (f y) * ((K y x : ℂ) * g x) := by
    ext x
    rw [hK_symm x y]
    ring
  rw [hrew, integral_const_mul, mul_comm]

private lemma inner_T_abs_eq (ν : Measure X) [IsProbabilityMeasure ν]
    (K : X → X → ℝ) (T : Lp ℂ 2 ν →L[ℂ] Lp ℂ 2 ν)
    (hT : ∀ f : Lp ℂ 2 ν, (T f : X → ℂ) =ᵐ[ν] fun x => ∫ y, (K x y : ℂ) * f y ∂ν)
    (f : Lp ℂ 2 ν) :
    (⟪T (absLp f), absLp f⟫).re = ∫ x, ∫ y, K x y * ‖f y‖ * ‖f x‖ ∂ν ∂ν := by
  have h1 : ⟪T (absLp f), absLp f⟫ = ((∫ x, ∫ y, K x y * ‖f y‖ * ‖f x‖ ∂ν ∂ν : ℝ) : ℂ) := by
    rw [inner_T_eq_double_integral ν K T hT (absLp f) (absLp f)]
    have hout : (fun x => ∫ y, (K x y : ℂ) * conj ((absLp f : X → ℂ) y) * (absLp f : X → ℂ) x ∂ν) =ᵐ[ν]
        fun x => ((∫ y, K x y * ‖f y‖ * ‖f x‖ ∂ν : ℝ) : ℂ) := by
      filter_upwards [coeFn_absLp f] with x hx
      have hin : (fun y => (K x y : ℂ) * conj ((absLp f : X → ℂ) y) * (absLp f : X → ℂ) x) =ᵐ[ν]
          fun y => ((K x y * ‖f y‖ * ‖f x‖ : ℝ) : ℂ) := by
        filter_upwards [coeFn_absLp f] with y hy
        rw [hx, hy]
        simp
      rw [integral_congr_ae hin, integral_complex_ofReal]
    rw [integral_congr_ae hout, integral_complex_ofReal]
  rw [h1, Complex.ofReal_re]

private lemma norm_inner_T_le (ν : Measure X) [IsProbabilityMeasure ν]
    (K : X → X → ℝ) (hK_cont : Continuous fun p : X × X => K p.1 p.2)
    (hK_pos : ∀ x y, 0 < K x y)
    (T : Lp ℂ 2 ν →L[ℂ] Lp ℂ 2 ν)
    (hT : ∀ f : Lp ℂ 2 ν, (T f : X → ℂ) =ᵐ[ν] fun x => ∫ y, (K x y : ℂ) * f y ∂ν)
    (f : Lp ℂ 2 ν) :
    ‖⟪T f, f⟫‖ ≤ (⟪T (absLp f), absLp f⟫).re := by
  obtain ⟨_, M, _, _, hMM⟩ := kernel_bounds ν K hK_cont hK_pos
  have hint := integrable_kernel_prod ν K hK_cont M (fun x y => ⟨hK_pos x y, (hMM x y).2⟩) f f
  rw [inner_T_eq_double_integral ν K T hT f f, inner_T_abs_eq ν K T hT f]
  calc
    ‖∫ x, ∫ y, (K x y : ℂ) * conj (f y) * f x ∂ν ∂ν‖
      ≤ ∫ x, ‖∫ y, (K x y : ℂ) * conj (f y) * f x ∂ν‖ ∂ν :=
        norm_integral_le_integral_norm _
    _ ≤ ∫ x, ∫ y, ‖(K x y : ℂ) * conj (f y) * f x‖ ∂ν ∂ν := by
        refine integral_mono_of_nonneg (Filter.Eventually.of_forall fun _ => norm_nonneg _)
          hint.integral_norm_prod_left (Filter.Eventually.of_forall fun x => ?_)
        exact norm_integral_le_integral_norm _
    _ = ∫ x, ∫ y, K x y * ‖f y‖ * ‖f x‖ ∂ν ∂ν := by
        congr 1; ext x; congr 1; ext y
        rw [norm_mul, norm_mul, Complex.norm_real, Real.norm_of_nonneg (hK_pos x y).le,
            RCLike.norm_conj]

private lemma K_unif_at (K : X → X → ℝ) (hK_cont : Continuous fun p : X × X => K p.1 p.2)
    (x₀ : X) (ε : ℝ) (hε : 0 < ε) :
    ∃ N ∈ 𝓝 x₀, ∀ x ∈ N, ∀ y : X, |K x y - K x₀ y| < ε := by
  have hpoint : ∀ y : X, ∃ U V : Set X, x₀ ∈ U ∧ IsOpen U ∧ y ∈ V ∧ IsOpen V ∧
      ∀ x ∈ U, ∀ y' ∈ V, |K x y' - K x₀ y| < ε / 2 := by
    intro y
    have hcont_at : ContinuousAt (fun p : X × X => K p.1 p.2) (x₀, y) := hK_cont.continuousAt
    have hmem : (fun p : X × X => K p.1 p.2) ⁻¹' Metric.ball (K x₀ y) (ε / 2) ∈ 𝓝 (x₀, y) :=
      hcont_at.preimage_mem_nhds (Metric.ball_mem_nhds _ (half_pos hε))
    rw [nhds_prod_eq, Filter.mem_prod_iff] at hmem
    obtain ⟨U', hU', V', hV', hUV⟩ := hmem
    obtain ⟨U, hUU', hUopen, hx₀U⟩ := mem_nhds_iff.mp hU'
    obtain ⟨V, hVV', hVopen, hyV⟩ := mem_nhds_iff.mp hV'
    refine ⟨U, V, hx₀U, hUopen, hyV, hVopen, fun x hx y' hy' => ?_⟩
    have hxy : (x, y') ∈ U' ×ˢ V' := ⟨hUU' hx, hVV' hy'⟩
    simpa [Real.dist_eq] using hUV hxy
  choose U V hx₀U hUopen hyV hVopen hbound using hpoint
  obtain ⟨s, hs⟩ := isCompact_univ.elim_finite_subcover V hVopen fun y _ =>
    Set.mem_iUnion.mpr ⟨y, hyV y⟩
  refine ⟨⋂ y ∈ s, U y, ?_, fun x hx y' => ?_⟩
  · exact (Filter.biInter_finset_mem s).mpr fun y _ => (hUopen y).mem_nhds (hx₀U y)
  · have hy'_mem : y' ∈ ⋃ y ∈ s, V y := hs (Set.mem_univ y')
    simp only [Set.mem_iUnion] at hy'_mem
    obtain ⟨y, hys, hy'V⟩ := hy'_mem
    have hxU : x ∈ U y := by
      simp only [Set.mem_iInter] at hx
      exact hx y hys
    have h1 := hbound y x hxU y' hy'V
    have h2 := hbound y x₀ (hx₀U y) y' hy'V
    calc
      |K x y' - K x₀ y'| = |(K x y' - K x₀ y) - (K x₀ y' - K x₀ y)| := by ring_nf
      _ ≤ |K x y' - K x₀ y| + |K x₀ y' - K x₀ y| := abs_sub _ _
      _ < ε / 2 + ε / 2 := add_lt_add h1 h2
      _ = ε := add_halves ε

private lemma TCont_diff_le (ν : Measure X) [IsProbabilityMeasure ν]
    (K : X → X → ℝ) (hK_cont : Continuous fun p : X × X => K p.1 p.2)
    (hK_pos : ∀ x y, 0 < K x y) (g : Lp ℂ 2 ν) (x x₀ : X) (c : ℝ)
    (hc : ∀ y, |K x y - K x₀ y| ≤ c) :
    ‖(∫ y, (K x y : ℂ) * g y ∂ν) - (∫ y, (K x₀ y : ℂ) * g y ∂ν)‖ ≤ c * ‖g‖ := by
  obtain ⟨_, M, _, _, hMM⟩ := kernel_bounds ν K hK_cont hK_pos
  have hi1 := integrable_kernel_mul ν K hK_cont M (fun a b => ⟨hK_pos a b, (hMM a b).2⟩) g x
  have hi2 := integrable_kernel_mul ν K hK_cont M (fun a b => ⟨hK_pos a b, (hMM a b).2⟩) g x₀
  rw [← integral_sub hi1 hi2]
  have hsub : (fun y => (K x y : ℂ) * g y - (K x₀ y : ℂ) * g y) =
      fun y => (((K x y - K x₀ y : ℝ) : ℂ) * g y) := by
    ext y; push_cast; ring
  rw [hsub]
  have hle : ∀ y, ‖(((K x y - K x₀ y : ℝ) : ℂ) * g y)‖ ≤ c * ‖g y‖ := fun y => by
    rw [norm_mul, Complex.norm_real, Real.norm_eq_abs]
    exact mul_le_mul_of_nonneg_right (hc y) (norm_nonneg _)
  have hc_nonneg : 0 ≤ c := by
    have : Nonempty X := nonempty_of_isProbabilityMeasure ν
    exact (abs_nonneg _).trans (hc (Classical.arbitrary X))
  calc
    ‖∫ y, (((K x y - K x₀ y : ℝ) : ℂ) * g y) ∂ν‖
      ≤ ∫ y, ‖(((K x y - K x₀ y : ℝ) : ℂ) * g y)‖ ∂ν := norm_integral_le_integral_norm _
    _ ≤ ∫ y, c * ‖g y‖ ∂ν :=
        integral_mono_of_nonneg (Filter.Eventually.of_forall fun _ => norm_nonneg _)
          ((Lp_integrable ν g).norm.const_mul c) (Filter.Eventually.of_forall hle)
    _ = c * ∫ y, ‖g y‖ ∂ν := integral_const_mul _ _
    _ ≤ c * ‖g‖ := mul_le_mul_of_nonneg_left (integral_norm_le_norm ν g) hc_nonneg

private noncomputable def TCont (ν : Measure X) [IsProbabilityMeasure ν]
    (K : X → X → ℝ) (hK_cont : Continuous fun p : X × X => K p.1 p.2)
    (hK_pos : ∀ x y, 0 < K x y) (g : Lp ℂ 2 ν) : X →ᵇ ℂ :=
  BoundedContinuousFunction.mkOfCompact
    ⟨fun x => ∫ y, (K x y : ℂ) * g y ∂ν, by
      rw [continuous_iff_continuousAt]
      intro x₀
      rw [Metric.continuousAt_iff']
      intro ε hε
      have hden : 0 < ‖g‖ + 1 := by positivity
      obtain ⟨N, hN, hbound⟩ := K_unif_at K hK_cont x₀ (ε / (‖g‖ + 1)) (div_pos hε hden)
      filter_upwards [hN] with x hx
      rw [dist_eq_norm]
      calc
        ‖(∫ y, (K x y : ℂ) * g y ∂ν) - (∫ y, (K x₀ y : ℂ) * g y ∂ν)‖
          ≤ (ε / (‖g‖ + 1)) * ‖g‖ :=
            TCont_diff_le ν K hK_cont hK_pos g x x₀ _ fun y => (hbound x hx y).le
        _ < (ε / (‖g‖ + 1)) * (‖g‖ + 1) :=
            mul_lt_mul_of_pos_left (lt_add_one _) (div_pos hε hden)
        _ = ε := div_mul_cancel₀ ε hden.ne'⟩

private lemma toLp_TCont (ν : Measure X) [IsProbabilityMeasure ν]
    (K : X → X → ℝ) (hK_cont : Continuous fun p : X × X => K p.1 p.2)
    (hK_pos : ∀ x y, 0 < K x y)
    (T : Lp ℂ 2 ν →L[ℂ] Lp ℂ 2 ν)
    (hT : ∀ f : Lp ℂ 2 ν, (T f : X → ℂ) =ᵐ[ν] fun x => ∫ y, (K x y : ℂ) * f y ∂ν)
    (g : Lp ℂ 2 ν) :
    BoundedContinuousFunction.toLp (E := ℂ) 2 ν ℂ (TCont ν K hK_cont hK_pos g) = T g := by
  have : Fact ((1 : ENNReal) ≤ 2) := ⟨by norm_num⟩
  refine Lp.ext ?_
  filter_upwards [BoundedContinuousFunction.coeFn_toLp (E := ℂ) 2 ν ℂ (TCont ν K hK_cont hK_pos g),
    hT g] with x hx1 hx2
  rw [hx1, hx2]
  rfl

private lemma TCont_norm_le (ν : Measure X) [IsProbabilityMeasure ν]
    (K : X → X → ℝ) (hK_cont : Continuous fun p : X × X => K p.1 p.2)
    (hK_pos : ∀ x y, 0 < K x y) (M : ℝ) (hM : ∀ x y, K x y ≤ M)
    (g : Lp ℂ 2 ν) (x : X) :
    ‖TCont ν K hK_cont hK_pos g x‖ ≤ M * ‖g‖ := by
  change ‖∫ y, (K x y : ℂ) * g y ∂ν‖ ≤ M * ‖g‖
  have hM0 : 0 ≤ M := by
    have : Nonempty X := nonempty_of_isProbabilityMeasure ν
    exact (hK_pos (Classical.arbitrary X) (Classical.arbitrary X)).le.trans (hM _ _)
  calc
    ‖∫ y, (K x y : ℂ) * g y ∂ν‖
      ≤ ∫ y, ‖(K x y : ℂ) * g y‖ ∂ν := norm_integral_le_integral_norm _
    _ ≤ ∫ y, M * ‖g y‖ ∂ν := by
        refine integral_mono_of_nonneg (Filter.Eventually.of_forall fun _ => norm_nonneg _)
          ((Lp_integrable ν g).norm.const_mul M) (Filter.Eventually.of_forall fun y => ?_)
        dsimp only
        rw [norm_mul, Complex.norm_real, Real.norm_of_nonneg (hK_pos x y).le]
        exact mul_le_mul_of_nonneg_right (hM x y) (norm_nonneg _)
    _ = M * ∫ y, ‖g y‖ ∂ν := integral_const_mul _ _
    _ ≤ M * ‖g‖ := mul_le_mul_of_nonneg_left (integral_norm_le_norm ν g) hM0

private lemma T_exists_subseq_tendsto (ν : Measure X) [IsProbabilityMeasure ν]
    (K : X → X → ℝ) (hK_cont : Continuous fun p : X × X => K p.1 p.2)
    (hK_pos : ∀ x y, 0 < K x y)
    (T : Lp ℂ 2 ν →L[ℂ] Lp ℂ 2 ν)
    (hT : ∀ f : Lp ℂ 2 ν, (T f : X → ℂ) =ᵐ[ν] fun x => ∫ y, (K x y : ℂ) * f y ∂ν)
    (f : ℕ → Lp ℂ 2 ν) (hf : ∀ k, ‖f k‖ ≤ 1) :
    ∃ (w : Lp ℂ 2 ν) (φ : ℕ → ℕ),
      StrictMono φ ∧ Tendsto (fun k => T (f (φ k))) atTop (𝓝 w) := by
  have : Fact ((1 : ENNReal) ≤ 2) := ⟨by norm_num⟩
  obtain ⟨_, M, _, hM_pos, hMM⟩ := kernel_bounds ν K hK_cont hK_pos
  let A : Set (X →ᵇ ℂ) := { h | ∃ g : Lp ℂ 2 ν, ‖g‖ ≤ 1 ∧ h = TCont ν K hK_cont hK_pos g }
  have hA_ball : ∀ (h : X →ᵇ ℂ) (x : X), h ∈ A → h x ∈ Metric.closedBall (0 : ℂ) M := by
    rintro h x ⟨g, hg, rfl⟩
    rw [Metric.mem_closedBall, dist_zero_right]
    calc
      ‖TCont ν K hK_cont hK_pos g x‖ ≤ M * ‖g‖ :=
        TCont_norm_le ν K hK_cont hK_pos M (fun a b => (hMM a b).2) g x
      _ ≤ M * 1 := mul_le_mul_of_nonneg_left hg hM_pos.le
      _ = M := mul_one M
  have hA_equi : Equicontinuous ((↑) : A → X → ℂ) := by
    intro x₀
    rw [Metric.equicontinuousAt_iff_right]
    intro ε hε
    obtain ⟨N, hN, hbound⟩ := K_unif_at K hK_cont x₀ (ε / 2) (half_pos hε)
    filter_upwards [hN] with x hx
    rintro ⟨h, g, hg, rfl⟩
    rw [dist_comm, dist_eq_norm]
    calc
      ‖TCont ν K hK_cont hK_pos g x - TCont ν K hK_cont hK_pos g x₀‖
        ≤ (ε / 2) * ‖g‖ :=
          TCont_diff_le ν K hK_cont hK_pos g x x₀ (ε / 2) fun y => (hbound x hx y).le
      _ ≤ (ε / 2) * 1 := mul_le_mul_of_nonneg_left hg (half_pos hε).le
      _ < ε := by linarith
  have hcomp : IsCompact (closure A) :=
    BoundedContinuousFunction.arzela_ascoli (Metric.closedBall (0 : ℂ) M)
      (isCompact_closedBall 0 M) A hA_ball hA_equi
  have hmem : ∀ k, TCont ν K hK_cont hK_pos (f k) ∈ closure A := fun k =>
    subset_closure ⟨f k, hf k, rfl⟩
  obtain ⟨h₀, _, φ, hφ_mono, hφ_tendsto⟩ := hcomp.tendsto_subseq hmem
  let toLpCLM := BoundedContinuousFunction.toLp (E := ℂ) (α := X) 2 ν ℂ
  refine ⟨toLpCLM h₀, φ, hφ_mono, ?_⟩
  have hlim := (toLpCLM.continuous.tendsto h₀).comp hφ_tendsto
  refine hlim.congr fun k => ?_
  exact toLp_TCont ν K hK_cont hK_pos T hT (f (φ k))

private lemma rayleigh_setup (ν : Measure X) [IsProbabilityMeasure ν]
    (K : X → X → ℝ) (hK_cont : Continuous fun p : X × X => K p.1 p.2)
    (hK_pos : ∀ x y, 0 < K x y) (hK_symm : ∀ x y, K x y = K y x)
    (T : Lp ℂ 2 ν →L[ℂ] Lp ℂ 2 ν)
    (hT : ∀ f : Lp ℂ 2 ν, (T f : X → ℂ) =ᵐ[ν] fun x => ∫ y, (K x y : ℂ) * f y ∂ν) :
    let S : Set ℝ := { r | ∃ ψ : Lp ℂ 2 ν, ‖ψ‖ = 1 ∧ r = (⟪T ψ, ψ⟫).re }
    let Λ₀ : ℝ := sSup S
    S.Nonempty ∧ BddAbove S ∧ 0 < Λ₀ ∧
    (∀ ψ : Lp ℂ 2 ν, (⟪T ψ, ψ⟫).re ≤ Λ₀ * ‖ψ‖ ^ 2) ∧
    (∀ ψ : Lp ℂ 2 ν, ‖⟪T ψ, ψ⟫‖ ≤ Λ₀ * ‖ψ‖ ^ 2) ∧
    (∀ ψ : Lp ℂ 2 ν, ‖T ψ‖ ≤ Λ₀ * ‖ψ‖) := by
  intro S Λ₀
  obtain ⟨m, M, hm_pos, _, hMM⟩ := kernel_bounds ν K hK_cont hK_pos
  have hS_ne : S.Nonempty := ⟨(⟪T (oneLp ν), oneLp ν⟫).re, oneLp ν, norm_oneLp ν, rfl⟩
  have hS_bdd : BddAbove S := by
    refine ⟨‖T‖, ?_⟩
    rintro r ⟨ψ, hψ, rfl⟩
    calc
      (⟪T ψ, ψ⟫).re ≤ ‖⟪T ψ, ψ⟫‖ := Complex.re_le_norm _
      _ ≤ ‖T ψ‖ * ‖ψ‖ := norm_inner_le_norm (𝕜 := ℂ) (T ψ) ψ
      _ ≤ (‖T‖ * ‖ψ‖) * ‖ψ‖ := mul_le_mul_of_nonneg_right (T.le_opNorm ψ) (norm_nonneg _)
      _ = ‖T‖ := by rw [hψ]; ring
  have h_one_ge : m ≤ (⟪T (oneLp ν), oneLp ν⟫).re := by
    have h1 : ⟪T (oneLp ν), oneLp ν⟫ = ((∫ x, ∫ y, K x y ∂ν ∂ν : ℝ) : ℂ) := by
      rw [inner_T_eq_double_integral ν K T hT (oneLp ν) (oneLp ν)]
      have hout :
          (fun x => ∫ y, (K x y : ℂ) * conj ((oneLp ν : X → ℂ) y) * (oneLp ν : X → ℂ) x ∂ν) =ᵐ[ν]
            fun x => ((∫ y, K x y ∂ν : ℝ) : ℂ) := by
        filter_upwards [coeFn_oneLp ν] with x hx
        have hin :
            (fun y => (K x y : ℂ) * conj ((oneLp ν : X → ℂ) y) * (oneLp ν : X → ℂ) x) =ᵐ[ν]
              fun y => (K x y : ℂ) := by
          filter_upwards [coeFn_oneLp ν] with y hy
          simp [hx, hy]
        rw [integral_congr_ae hin, integral_complex_ofReal]
      rw [integral_congr_ae hout, integral_complex_ofReal]
    rw [h1, Complex.ofReal_re]
    have hK_int : Integrable (fun p : X × X => K p.1 p.2) (ν.prod ν) :=
      hK_cont.integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
    have hinner_ge : ∀ x, m ≤ ∫ y, K x y ∂ν := fun x => by
      have hKx : Integrable (fun y => K x y) ν :=
        (hK_cont.comp (continuous_const.prodMk continuous_id)).integrable_of_hasCompactSupport
          (HasCompactSupport.of_compactSpace _)
      calc
        m = ∫ _y : X, m ∂ν := by simp
        _ ≤ ∫ y, K x y ∂ν := integral_mono (integrable_const m) hKx fun y => (hMM x y).1
    calc
      m = ∫ _x : X, m ∂ν := by simp
      _ ≤ ∫ x, ∫ y, K x y ∂ν ∂ν :=
        integral_mono (integrable_const m) hK_int.integral_prod_left hinner_ge
  have hΛ_pos : 0 < Λ₀ :=
    lt_of_lt_of_le hm_pos (h_one_ge.trans (le_csSup hS_bdd ⟨oneLp ν, norm_oneLp ν, rfl⟩))
  have hquad : ∀ ψ : Lp ℂ 2 ν, (⟪T ψ, ψ⟫).re ≤ Λ₀ * ‖ψ‖ ^ 2 := by
    intro ψ
    by_cases h0 : ψ = 0
    · simp [h0]
    · have hnorm_pos : 0 < ‖ψ‖ := norm_pos_iff.mpr h0
      let u : Lp ℂ 2 ν := ((‖ψ‖⁻¹ : ℝ) : ℂ) • ψ
      have hu : ‖u‖ = 1 := by
        dsimp only [u]
        rw [norm_smul, Complex.norm_real, Real.norm_of_nonneg (inv_nonneg.mpr hnorm_pos.le),
          inv_mul_cancel₀ hnorm_pos.ne']
      have hle : (⟪T u, u⟫).re ≤ Λ₀ := le_csSup hS_bdd ⟨u, hu, rfl⟩
      have hscale : (⟪T u, u⟫).re = (‖ψ‖⁻¹) ^ 2 * (⟪T ψ, ψ⟫).re := by
        have hTu : T u = ((‖ψ‖⁻¹ : ℝ) : ℂ) • T ψ := map_smul T _ ψ
        rw [hTu, inner_smul_left, inner_smul_right, Complex.conj_ofReal, ← mul_assoc]
        have hsq : ((‖ψ‖⁻¹ : ℝ) : ℂ) * ((‖ψ‖⁻¹ : ℝ) : ℂ) = (((‖ψ‖⁻¹) ^ 2 : ℝ) : ℂ) := by
          push_cast; ring
        rw [hsq, Complex.re_ofReal_mul]
      rw [hscale] at hle
      have hsq_pos : 0 < ‖ψ‖ ^ 2 := sq_pos_of_pos hnorm_pos
      have hmul := mul_le_mul_of_nonneg_left hle hsq_pos.le
      have hcancel : ‖ψ‖ ^ 2 * (‖ψ‖⁻¹ ^ 2 * (⟪T ψ, ψ⟫).re) = (⟪T ψ, ψ⟫).re := by
        field_simp [hnorm_pos.ne']
      linarith
  have hnorm_inner : ∀ ψ : Lp ℂ 2 ν, ‖⟪T ψ, ψ⟫‖ ≤ Λ₀ * ‖ψ‖ ^ 2 := fun ψ => by
    calc
      ‖⟪T ψ, ψ⟫‖ ≤ (⟪T (absLp ψ), absLp ψ⟫).re := norm_inner_T_le ν K hK_cont hK_pos T hT ψ
      _ ≤ Λ₀ * ‖absLp ψ‖ ^ 2 := hquad (absLp ψ)
      _ = Λ₀ * ‖ψ‖ ^ 2 := by rw [norm_absLp]
  have hnorm_T : ∀ x : Lp ℂ 2 ν, ‖T x‖ ≤ Λ₀ * ‖x‖ := by
    have hpol : ∀ x y : Lp ℂ 2 ν, (⟪T x, y⟫).re ≤ (Λ₀ / 2) * (‖x‖ ^ 2 + ‖y‖ ^ 2) := by
      intro x y
      have hsym : (⟪T y, x⟫).re = (⟪T x, y⟫).re := by
        rw [T_symmetric ν K hK_cont hK_pos hK_symm T hT y x]
        have h : ((starRingEnd ℂ) (⟪y, T x⟫)).re = (⟪T x, y⟫).re :=
          congrArg Complex.re (inner_conj_symm (T x) y)
        rwa [Complex.conj_re] at h
      have hid : 4 * (⟪T x, y⟫).re =
          (⟪T (x + y), x + y⟫).re - (⟪T (x - y), x - y⟫).re := by
        simp only [map_add, map_sub, inner_add_left, inner_add_right,
          inner_sub_left, inner_sub_right, Complex.add_re, Complex.sub_re]
        linarith
      have h1 : (⟪T (x + y), x + y⟫).re ≤ Λ₀ * ‖x + y‖ ^ 2 := hquad (x + y)
      have h2 : -(⟪T (x - y), x - y⟫).re ≤ Λ₀ * ‖x - y‖ ^ 2 := by
        have habs : |(⟪T (x - y), x - y⟫).re| ≤ ‖⟪T (x - y), x - y⟫‖ := Complex.abs_re_le_norm _
        have hneg : -(⟪T (x - y), x - y⟫).re ≤ |(⟪T (x - y), x - y⟫).re| := neg_le_abs _
        exact hneg.trans (habs.trans (hnorm_inner (x - y)))
      have hpar : ‖x + y‖ ^ 2 + ‖x - y‖ ^ 2 = 2 * ‖x‖ ^ 2 + 2 * ‖y‖ ^ 2 := by
        have ha := norm_add_sq (𝕜 := ℂ) x y
        have hs := norm_sub_sq (𝕜 := ℂ) x y
        linarith
      nlinarith
    intro x
    by_cases hx : x = 0
    · simp [hx]
    · by_cases hTx : T x = 0
      · rw [hTx, norm_zero]
        exact mul_nonneg hΛ_pos.le (norm_nonneg x)
      · have hx_pos : 0 < ‖x‖ := norm_pos_iff.mpr hx
        have hTx_pos : 0 < ‖T x‖ := norm_pos_iff.mpr hTx
        let c : ℝ := ‖x‖ / ‖T x‖
        have hc_nonneg : 0 ≤ c := div_nonneg hx_pos.le hTx_pos.le
        let y : Lp ℂ 2 ν := (c : ℂ) • T x
        have hy_norm : ‖y‖ = ‖x‖ := by
          dsimp only [y]
          rw [norm_smul, Complex.norm_real, Real.norm_of_nonneg hc_nonneg]
          dsimp only [c]
          exact div_mul_cancel₀ _ hTx_pos.ne'
        have hinner : (⟪T x, y⟫).re = ‖x‖ * ‖T x‖ := by
          rw [inner_smul_right]
          have hself : ⟪T x, T x⟫ = ((‖T x‖ ^ 2 : ℝ) : ℂ) := by simp
          rw [hself, Complex.re_ofReal_mul, Complex.ofReal_re]
          dsimp only [c]
          field_simp [hTx_pos.ne']
        have hle := hpol x y
        rw [hinner, hy_norm] at hle
        nlinarith
  exact ⟨hS_ne, hS_bdd, hΛ_pos, hquad, hnorm_inner, hnorm_T⟩

private lemma exists_eigenvector_of_tendsto_rayleigh (ν : Measure X) [IsProbabilityMeasure ν]
    (K : X → X → ℝ) (hK_cont : Continuous fun p : X × X => K p.1 p.2)
    (hK_pos : ∀ x y, 0 < K x y)
    (T : Lp ℂ 2 ν →L[ℂ] Lp ℂ 2 ν)
    (hT : ∀ f : Lp ℂ 2 ν, (T f : X → ℂ) =ᵐ[ν] fun x => ∫ y, (K x y : ℂ) * f y ∂ν)
    (Λ₀ : ℝ) (hΛ_pos : 0 < Λ₀) (hnorm_T : ∀ ψ : Lp ℂ 2 ν, ‖T ψ‖ ≤ Λ₀ * ‖ψ‖)
    (f : ℕ → Lp ℂ 2 ν) (hnorm : ∀ k, ‖f k‖ = 1)
    (hlim : Tendsto (fun k => (⟪T (f k), f k⟫).re) atTop (𝓝 Λ₀)) :
    ∃ (u : Lp ℂ 2 ν) (φ : ℕ → ℕ),
      StrictMono φ ∧ Tendsto (fun k => f (φ k)) atTop (𝓝 u) ∧
      ‖u‖ = 1 ∧ T u = (Λ₀ : ℂ) • u := by
  obtain ⟨w, φ, hφ_mono, hw⟩ :=
    T_exists_subseq_tendsto ν K hK_cont hK_pos T hT f (fun k => (hnorm k).le)
  have hdiff_sq : ∀ k, ‖T (f (φ k)) - (Λ₀ : ℂ) • f (φ k)‖ ^ 2 ≤
      2 * Λ₀ * (Λ₀ - (⟪T (f (φ k)), f (φ k)⟫).re) := by
    intro k
    have hexp := norm_sub_sq (𝕜 := ℂ) (T (f (φ k))) ((Λ₀ : ℂ) • f (φ k))
    simp only [RCLike.re_to_complex] at hexp
    have h1 : ‖T (f (φ k))‖ ^ 2 ≤ Λ₀ ^ 2 := by
      have := hnorm_T (f (φ k))
      rw [hnorm, mul_one] at this
      nlinarith [norm_nonneg (T (f (φ k)))]
    have h2 : ‖(Λ₀ : ℂ) • f (φ k)‖ ^ 2 = Λ₀ ^ 2 := by
      rw [norm_smul, Complex.norm_real, Real.norm_of_nonneg hΛ_pos.le, hnorm, mul_one]
    have h3 : (⟪T (f (φ k)), (Λ₀ : ℂ) • f (φ k)⟫).re = Λ₀ * (⟪T (f (φ k)), f (φ k)⟫).re := by
      rw [inner_smul_right, Complex.re_ofReal_mul]
    nlinarith
  have hrhs_tendsto :
      Tendsto (fun k => 2 * Λ₀ * (Λ₀ - (⟪T (f (φ k)), f (φ k)⟫).re)) atTop (𝓝 0) := by
    have h1 := hlim.comp hφ_mono.tendsto_atTop
    have h2 : Tendsto (fun k => 2 * Λ₀ * (Λ₀ - (⟪T (f (φ k)), f (φ k)⟫).re)) atTop
        (𝓝 (2 * Λ₀ * (Λ₀ - Λ₀))) :=
      (tendsto_const_nhds.sub h1).const_mul (2 * Λ₀)
    simpa using h2
  have hsq_tendsto :
      Tendsto (fun k => ‖T (f (φ k)) - (Λ₀ : ℂ) • f (φ k)‖ ^ 2) atTop (𝓝 0) :=
    tendsto_of_tendsto_of_tendsto_of_le_of_le tendsto_const_nhds hrhs_tendsto
      (fun k => sq_nonneg _) hdiff_sq
  have hnorm_diff_tendsto :
      Tendsto (fun k => ‖T (f (φ k)) - (Λ₀ : ℂ) • f (φ k)‖) atTop (𝓝 0) := by
    have hsqrt := (Real.continuous_sqrt.tendsto 0).comp hsq_tendsto
    simp only [Real.sqrt_zero] at hsqrt
    refine hsqrt.congr fun k => ?_
    exact Real.sqrt_sq (norm_nonneg _)
  have hdiff_tendsto :
      Tendsto (fun k => T (f (φ k)) - (Λ₀ : ℂ) • f (φ k)) atTop (𝓝 0) :=
    tendsto_zero_iff_norm_tendsto_zero.mpr hnorm_diff_tendsto
  have hsmul_tendsto :
      Tendsto (fun k => (Λ₀ : ℂ) • f (φ k)) atTop (𝓝 w) := by
    have hsub := hw.sub hdiff_tendsto
    rw [sub_zero] at hsub
    exact hsub.congr fun k => by abel
  let u : Lp ℂ 2 ν := ((Λ₀⁻¹ : ℝ) : ℂ) • w
  have hu_tendsto : Tendsto (fun k => f (φ k)) atTop (𝓝 u) := by
    have hmul := hsmul_tendsto.const_smul ((Λ₀⁻¹ : ℝ) : ℂ)
    refine hmul.congr fun k => ?_
    rw [smul_smul]
    have hinv : ((Λ₀⁻¹ : ℝ) : ℂ) * (Λ₀ : ℂ) = 1 := by
      exact_mod_cast inv_mul_cancel₀ hΛ_pos.ne'
    rw [hinv, one_smul]
  have hu_norm : ‖u‖ = 1 := by
    have h1 := hu_tendsto.norm
    have h2 : Tendsto (fun k => ‖f (φ k)‖) atTop (𝓝 (1 : ℝ)) := by
      simp_rw [hnorm]; exact tendsto_const_nhds
    exact tendsto_nhds_unique h1 h2
  have hTu : T u = (Λ₀ : ℂ) • u := by
    have h1 : Tendsto (fun k => T (f (φ k))) atTop (𝓝 (T u)) := (T.continuous.tendsto u).comp hu_tendsto
    have hTw : T u = w := tendsto_nhds_unique h1 hw
    rw [hTw]
    simp only [u, smul_smul]
    have hinv : (Λ₀ : ℂ) * ((Λ₀⁻¹ : ℝ) : ℂ) = 1 := by
      exact_mod_cast mul_inv_cancel₀ hΛ_pos.ne'
    rw [hinv, one_smul]
  exact ⟨u, φ, hφ_mono, hu_tendsto, hu_norm, hTu⟩

private lemma T_reLp_imLp_eigenvector (ν : Measure X) [IsProbabilityMeasure ν]
    (K : X → X → ℝ) (hK_cont : Continuous fun p : X × X => K p.1 p.2)
    (hK_pos : ∀ x y, 0 < K x y)
    (T : Lp ℂ 2 ν →L[ℂ] Lp ℂ 2 ν)
    (hT : ∀ f : Lp ℂ 2 ν, (T f : X → ℂ) =ᵐ[ν] fun x => ∫ y, (K x y : ℂ) * f y ∂ν)
    (Λ₀ : ℝ) (ψ : Lp ℂ 2 ν) (hψ : T ψ = (Λ₀ : ℂ) • ψ) :
    T (reLp ψ) = (Λ₀ : ℂ) • reLp ψ ∧ T (imLp ψ) = (Λ₀ : ℂ) • imLp ψ ∧
      ψ = reLp ψ + Complex.I • imLp ψ := by
  obtain ⟨_, M, _, _, hMM⟩ := kernel_bounds ν K hK_cont hK_pos
  have hre : T (reLp ψ) = (Λ₀ : ℂ) • reLp ψ := by
    refine Lp.ext ?_
    have hTψ : (fun x => (T ψ : X → ℂ) x) =ᵐ[ν] fun x => (Λ₀ : ℂ) * ψ x := by
      rw [hψ]; exact Lp.coeFn_smul (Λ₀ : ℂ) ψ
    filter_upwards [hT (reLp ψ), hT ψ, hTψ, coeFn_reLp ψ, Lp.coeFn_smul (Λ₀ : ℂ) (reLp ψ)] with
      x hx1 hx2 hx3 hx4 hx5
    rw [hx1, hx5]
    simp only [Pi.smul_apply, smul_eq_mul, hx4]
    have hin : (fun y => (K x y : ℂ) * (reLp ψ : X → ℂ) y) =ᵐ[ν]
        fun y => ((K x y * (ψ y).re : ℝ) : ℂ) := by
      filter_upwards [coeFn_reLp ψ] with y hy
      rw [hy]; push_cast; rfl
    rw [integral_congr_ae hin, integral_complex_ofReal]
    have hint := integrable_kernel_mul ν K hK_cont M (fun a b => ⟨hK_pos a b, (hMM a b).2⟩) ψ x
    have hre_int : ∫ y, K x y * (ψ y).re ∂ν = (∫ y, (K x y : ℂ) * ψ y ∂ν).re := by
      have hrew : (fun y => K x y * (ψ y).re) = fun y => RCLike.re ((K x y : ℂ) * ψ y) := by
        ext y; simp
      rw [hrew, integral_re hint]
      rfl
    rw [hre_int, ← hx2, hx3]
    simp
  have him : T (imLp ψ) = (Λ₀ : ℂ) • imLp ψ := by
    refine Lp.ext ?_
    have hTψ : (fun x => (T ψ : X → ℂ) x) =ᵐ[ν] fun x => (Λ₀ : ℂ) * ψ x := by
      rw [hψ]; exact Lp.coeFn_smul (Λ₀ : ℂ) ψ
    filter_upwards [hT (imLp ψ), hT ψ, hTψ, coeFn_imLp ψ, Lp.coeFn_smul (Λ₀ : ℂ) (imLp ψ)] with
      x hx1 hx2 hx3 hx4 hx5
    rw [hx1, hx5]
    simp only [Pi.smul_apply, smul_eq_mul, hx4]
    have hin : (fun y => (K x y : ℂ) * (imLp ψ : X → ℂ) y) =ᵐ[ν]
        fun y => ((K x y * (ψ y).im : ℝ) : ℂ) := by
      filter_upwards [coeFn_imLp ψ] with y hy
      rw [hy]; push_cast; rfl
    rw [integral_congr_ae hin, integral_complex_ofReal]
    have hint := integrable_kernel_mul ν K hK_cont M (fun a b => ⟨hK_pos a b, (hMM a b).2⟩) ψ x
    have him_int : ∫ y, K x y * (ψ y).im ∂ν = (∫ y, (K x y : ℂ) * ψ y ∂ν).im := by
      have hrew : (fun y => K x y * (ψ y).im) = fun y => RCLike.im ((K x y : ℂ) * ψ y) := by
        ext y; simp
      rw [hrew, integral_im hint]
      rfl
    rw [him_int, ← hx2, hx3]
    simp
  have hsplit : ψ = reLp ψ + Complex.I • imLp ψ := by
    refine Lp.ext ?_
    filter_upwards [Lp.coeFn_add (reLp ψ) (Complex.I • imLp ψ),
      Lp.coeFn_smul Complex.I (imLp ψ), coeFn_reLp ψ, coeFn_imLp ψ] with x hadd hsmul hre_x him_x
    rw [hadd]
    simp only [Pi.add_apply, hsmul, Pi.smul_apply, smul_eq_mul, hre_x, him_x]
    simpa [mul_comm] using (Complex.re_add_im (ψ x)).symm
  exact ⟨hre, him, hsplit⟩

private lemma real_eigenvector_const_sign (ν : Measure X) [IsProbabilityMeasure ν]
    (K : X → X → ℝ) (hK_cont : Continuous fun p : X × X => K p.1 p.2)
    (hK_pos : ∀ x y, 0 < K x y)
    (T : Lp ℂ 2 ν →L[ℂ] Lp ℂ 2 ν)
    (hT : ∀ f : Lp ℂ 2 ν, (T f : X → ℂ) =ᵐ[ν] fun x => ∫ y, (K x y : ℂ) * f y ∂ν)
    (Λ₀ : ℝ) (hquad : ∀ ψ : Lp ℂ 2 ν, (⟪T ψ, ψ⟫).re ≤ Λ₀ * ‖ψ‖ ^ 2)
    (φ : Lp ℂ 2 ν) (hreal : ∀ᵐ x ∂ν, (φ x).im = 0) (heig : T φ = (Λ₀ : ℂ) • φ) :
    (∀ᵐ x ∂ν, 0 ≤ (φ x).re) ∨ (∀ᵐ x ∂ν, (φ x).re ≤ 0) := by
  obtain ⟨_, M, _, _, hMM⟩ := kernel_bounds ν K hK_cont hK_pos
  let g : X → ℂ := (Lp.aestronglyMeasurable φ).mk (φ : X → ℂ)
  have hg_meas : StronglyMeasurable g := (Lp.aestronglyMeasurable φ).stronglyMeasurable_mk
  have hg_ae : (φ : X → ℂ) =ᵐ[ν] g := (Lp.aestronglyMeasurable φ).ae_eq_mk
  have hg_real : ∀ᵐ x ∂ν, (g x).im = 0 := by
    filter_upwards [hg_ae, hreal] with x hx1 hx2
    rw [← hx1]; exact hx2
  have h1 : (⟪T φ, φ⟫).re = Λ₀ * ‖φ‖ ^ 2 := by
    rw [heig, inner_smul_left]
    have hself : ⟪φ, φ⟫ = ((‖φ‖ ^ 2 : ℝ) : ℂ) := by simp
    rw [hself, Complex.conj_ofReal, Complex.re_ofReal_mul, Complex.ofReal_re]
  have h2 : (⟪T (absLp φ), absLp φ⟫).re ≤ Λ₀ * ‖φ‖ ^ 2 := by
    simpa [norm_absLp] using hquad (absLp φ)
  have hinner_re : (⟪T φ, φ⟫).re = ∫ x, ∫ y, K x y * (φ y).re * (φ x).re ∂ν ∂ν := by
    have hceq : ⟪T φ, φ⟫ = ((∫ x, ∫ y, K x y * (φ y).re * (φ x).re ∂ν ∂ν : ℝ) : ℂ) := by
      rw [inner_T_eq_double_integral ν K T hT φ φ]
      have hout : (fun x => ∫ y, (K x y : ℂ) * conj (φ y) * φ x ∂ν) =ᵐ[ν]
          fun x => ((∫ y, K x y * (φ y).re * (φ x).re ∂ν : ℝ) : ℂ) := by
        filter_upwards [hreal] with x hx
        have hin : (fun y => (K x y : ℂ) * conj (φ y) * φ x) =ᵐ[ν]
            fun y => ((K x y * (φ y).re * (φ x).re : ℝ) : ℂ) := by
          filter_upwards [hreal] with y hy
          have hfx : φ x = ((φ x).re : ℂ) := Complex.ext rfl hx
          have hfy : φ y = ((φ y).re : ℂ) := Complex.ext rfl hy
          rw [hfx, hfy]; simp
        rw [integral_congr_ae hin, integral_complex_ofReal]
      rw [integral_congr_ae hout, integral_complex_ofReal]
    rw [hceq, Complex.ofReal_re]
  have habs_re : (⟪T (absLp φ), absLp φ⟫).re =
      ∫ x, ∫ y, K x y * |(φ y).re| * |(φ x).re| ∂ν ∂ν := by
    rw [inner_T_abs_eq ν K T hT φ]
    refine integral_congr_ae ?_
    filter_upwards [hreal] with x hx
    refine integral_congr_ae ?_
    filter_upwards [hreal] with y hy
    have hnx : ‖φ x‖ = |(φ x).re| := by
      have hfx : φ x = ((φ x).re : ℂ) := Complex.ext rfl hx
      conv_lhs => rw [hfx]
      rw [Complex.norm_real, Real.norm_eq_abs]
    have hny : ‖φ y‖ = |(φ y).re| := by
      have hfy : φ y = ((φ y).re : ℂ) := Complex.ext rfl hy
      conv_lhs => rw [hfy]
      rw [Complex.norm_real, Real.norm_eq_abs]
    rw [hnx, hny]
  have hprod_int1 : Integrable (fun p : X × X => K p.1 p.2 * |(φ p.2).re| * |(φ p.1).re|) (ν.prod ν) := by
    have hdom : Integrable (fun p : X × X => M * (‖φ p.1‖ * ‖φ p.2‖)) (ν.prod ν) :=
      ((Lp_integrable ν φ).norm.mul_prod (Lp_integrable ν φ).norm).const_mul M
    have hK_m : AEStronglyMeasurable (fun p : X × X => K p.1 p.2) (ν.prod ν) :=
      hK_cont.aestronglyMeasurable
    have hf1 : AEStronglyMeasurable (fun p : X × X => |(φ p.1).re|) (ν.prod ν) :=
      ((Complex.continuous_re.comp_aestronglyMeasurable (Lp.aestronglyMeasurable φ)).norm).comp_quasiMeasurePreserving
        Measure.quasiMeasurePreserving_fst
    have hf2 : AEStronglyMeasurable (fun p : X × X => |(φ p.2).re|) (ν.prod ν) :=
      ((Complex.continuous_re.comp_aestronglyMeasurable (Lp.aestronglyMeasurable φ)).norm).comp_quasiMeasurePreserving
        Measure.quasiMeasurePreserving_snd
    refine hdom.mono' ((hK_m.mul hf2).mul hf1) (Filter.Eventually.of_forall fun p => ?_)
    rw [Real.norm_of_nonneg (mul_nonneg (mul_nonneg (hK_pos p.1 p.2).le (abs_nonneg _)) (abs_nonneg _))]
    calc
      K p.1 p.2 * |(φ p.2).re| * |(φ p.1).re|
        = K p.1 p.2 * (|(φ p.1).re| * |(φ p.2).re|) := by ring
      _ ≤ M * (‖φ p.1‖ * ‖φ p.2‖) := by
        refine mul_le_mul (hMM p.1 p.2).2
          (mul_le_mul (Complex.abs_re_le_norm _) (Complex.abs_re_le_norm _) (abs_nonneg _) (norm_nonneg _))
          (mul_nonneg (abs_nonneg _) (abs_nonneg _)) (lt_of_lt_of_le (hK_pos p.1 p.2) (hMM p.1 p.2).2).le
  have hprod_int2 : Integrable (fun p : X × X => K p.1 p.2 * (φ p.2).re * (φ p.1).re) (ν.prod ν) := by
    have hdom : Integrable (fun p : X × X => M * (‖φ p.1‖ * ‖φ p.2‖)) (ν.prod ν) :=
      ((Lp_integrable ν φ).norm.mul_prod (Lp_integrable ν φ).norm).const_mul M
    have hK_m : AEStronglyMeasurable (fun p : X × X => K p.1 p.2) (ν.prod ν) :=
      hK_cont.aestronglyMeasurable
    have hf1 : AEStronglyMeasurable (fun p : X × X => (φ p.1).re) (ν.prod ν) :=
      (Complex.continuous_re.comp_aestronglyMeasurable (Lp.aestronglyMeasurable φ)).comp_quasiMeasurePreserving
        Measure.quasiMeasurePreserving_fst
    have hf2 : AEStronglyMeasurable (fun p : X × X => (φ p.2).re) (ν.prod ν) :=
      (Complex.continuous_re.comp_aestronglyMeasurable (Lp.aestronglyMeasurable φ)).comp_quasiMeasurePreserving
        Measure.quasiMeasurePreserving_snd
    refine hdom.mono' ((hK_m.mul hf2).mul hf1) (Filter.Eventually.of_forall fun p => ?_)
    rw [Real.norm_eq_abs, abs_mul, abs_mul, abs_of_pos (hK_pos p.1 p.2)]
    calc
      K p.1 p.2 * |(φ p.2).re| * |(φ p.1).re|
        = K p.1 p.2 * (|(φ p.1).re| * |(φ p.2).re|) := by ring
      _ ≤ M * (‖φ p.1‖ * ‖φ p.2‖) := by
        refine mul_le_mul (hMM p.1 p.2).2
          (mul_le_mul (Complex.abs_re_le_norm _) (Complex.abs_re_le_norm _) (abs_nonneg _) (norm_nonneg _))
          (mul_nonneg (abs_nonneg _) (abs_nonneg _)) (lt_of_lt_of_le (hK_pos p.1 p.2) (hMM p.1 p.2).2).le
  let D : X × X → ℝ := fun p =>
    K p.1 p.2 * |(φ p.2).re| * |(φ p.1).re| - K p.1 p.2 * (φ p.2).re * (φ p.1).re
  have hD_int : Integrable D (ν.prod ν) := hprod_int1.sub hprod_int2
  have hD_nonneg : ∀ p, 0 ≤ D p := fun p => by
    dsimp only [D]
    have hle : (φ p.2).re * (φ p.1).re ≤ |(φ p.2).re| * |(φ p.1).re| := by
      rw [← abs_mul]; exact le_abs_self _
    have := mul_le_mul_of_nonneg_left hle (hK_pos p.1 p.2).le
    linarith
  have hD_int_zero : ∫ p, D p ∂(ν.prod ν) = 0 := by
    have hge : 0 ≤ ∫ p, D p ∂(ν.prod ν) := integral_nonneg hD_nonneg
    have hle : ∫ p, D p ∂(ν.prod ν) ≤ 0 := by
      rw [integral_sub hprod_int1 hprod_int2, integral_prod _ hprod_int1, integral_prod _ hprod_int2,
        ← habs_re, ← hinner_re]
      linarith
    linarith
  have hD_ae_zero : D =ᵐ[ν.prod ν] 0 :=
    (integral_eq_zero_iff_of_nonneg_ae (Filter.Eventually.of_forall hD_nonneg) hD_int).mp hD_int_zero
  have hprod_eq : ∀ᵐ p : X × X ∂(ν.prod ν),
      |(g p.2).re| * |(g p.1).re| = (g p.2).re * (g p.1).re := by
    have hg1 : (fun p : X × X => (φ p.1 : ℂ)) =ᵐ[ν.prod ν] fun p => g p.1 :=
      Measure.quasiMeasurePreserving_fst.ae_eq_comp hg_ae
    have hg2 : (fun p : X × X => (φ p.2 : ℂ)) =ᵐ[ν.prod ν] fun p => g p.2 :=
      Measure.quasiMeasurePreserving_snd.ae_eq_comp hg_ae
    filter_upwards [hD_ae_zero, hg1, hg2] with p hp h1p h2p
    dsimp only [D, Pi.zero_apply] at hp
    rw [h1p, h2p] at hp
    have hKpos := hK_pos p.1 p.2
    nlinarith
  let Apos : Set X := { x | 0 < (g x).re }
  let Aneg : Set X := { x | (g x).re < 0 }
  have hprod_zero : (ν.prod ν) (Apos ×ˢ Aneg) = 0 := by
    refine measure_mono_null (t := { p : X × X | |(g p.2).re| * |(g p.1).re| ≠ (g p.2).re * (g p.1).re }) ?_ ?_
    · rintro ⟨x, y⟩ ⟨hx, hy⟩
      simp only [Set.mem_ofPred_eq, Apos, Aneg] at hx hy ⊢
      rw [abs_of_neg hy, abs_of_pos hx]
      nlinarith
    · exact hprod_eq
  rw [Measure.prod_prod] at hprod_zero
  rcases mul_eq_zero.mp hprod_zero with hpos0 | hneg0
  · right
    have hg_le : ∀ᵐ x ∂ν, (g x).re ≤ 0 := by
      have : ∀ᵐ x ∂ν, x ∉ Apos := by
        rw [ae_iff]
        have hset : {a | ¬ a ∉ Apos} = Apos := by ext a; simp
        rwa [hset]
      filter_upwards [this] with x hx
      exact not_lt.mp hx
    filter_upwards [hg_ae, hg_le] with x hx1 hx2
    rw [hx1]; exact hx2
  · left
    have hg_ge : ∀ᵐ x ∂ν, 0 ≤ (g x).re := by
      have : ∀ᵐ x ∂ν, x ∉ Aneg := by
        rw [ae_iff]
        have hset : {a | ¬ a ∉ Aneg} = Aneg := by ext a; simp
        rwa [hset]
      filter_upwards [this] with x hx
      exact not_lt.mp hx
    filter_upwards [hg_ae, hg_ge] with x hx1 hx2
    rw [hx1]; exact hx2

private lemma kernel_operator_perron_jentzsch (ν : Measure X) [IsProbabilityMeasure ν]
    (K : X → X → ℝ) (hK_cont : Continuous fun p : X × X => K p.1 p.2)
    (hK_pos : ∀ x y, 0 < K x y) (hK_symm : ∀ x y, K x y = K y x)
    (T : Lp ℂ 2 ν →L[ℂ] Lp ℂ 2 ν)
    (hT : ∀ f : Lp ℂ 2 ν, (T f : X → ℂ) =ᵐ[ν] fun x => ∫ y, (K x y : ℂ) * f y ∂ν) :
    ∃ Λ₀ : ℝ, 0 < Λ₀ ∧
      ∃ Ω : Lp ℂ 2 ν,
        Ω ≠ 0 ∧
        (∀ᵐ x ∂ν, (Ω x).im = 0 ∧ 0 < (Ω x).re) ∧
        T Ω = (Λ₀ : ℂ) • Ω ∧
        (∀ ψ : Lp ℂ 2 ν, T ψ = (Λ₀ : ℂ) • ψ → ∃ c : ℂ, ψ = c • Ω) ∧
        (∀ ψ : Lp ℂ 2 ν, (⟪T ψ, ψ⟫).re ≤ Λ₀ * ‖ψ‖ ^ 2) ∧
        ∃ δ : ℝ, δ < 1 ∧ ∀ ψ : Lp ℂ 2 ν, ⟪Ω, ψ⟫ = 0 →
          (⟪T ψ, ψ⟫).re ≤ δ * Λ₀ * ‖ψ‖ ^ 2 := by
  let S : Set ℝ := { r | ∃ ψ : Lp ℂ 2 ν, ‖ψ‖ = 1 ∧ r = (⟪T ψ, ψ⟫).re }
  let Λ₀ : ℝ := sSup S
  obtain ⟨hS_ne, hS_bdd, hΛ_pos, hquad, hnorm_inner, hnorm_T⟩ :=
    rayleigh_setup ν K hK_cont hK_pos hK_symm T hT
  obtain ⟨m, M, hm_pos, _, hMM⟩ := kernel_bounds ν K hK_cont hK_pos
  -- Step 1: Build a nonnegative maximizing sequence and extract a nonnegative eigenvector Ω
  have hmax_seq : ∀ k : ℕ, ∃ f : Lp ℂ 2 ν, ‖f‖ = 1 ∧
      (∀ᵐ x ∂ν, (f x).im = 0 ∧ 0 ≤ (f x).re) ∧
      Λ₀ - 1 / ((k : ℝ) + 1) < (⟪T f, f⟫).re := by
    intro k
    have hlt : Λ₀ - 1 / ((k : ℝ) + 1) < sSup S := by
      have hpos : (0 : ℝ) < 1 / ((k : ℝ) + 1) := by positivity
      linarith
    obtain ⟨r, ⟨ψ, hψ_norm, rfl⟩, hr⟩ := exists_lt_of_lt_csSup hS_ne hlt
    refine ⟨absLp ψ, by rw [norm_absLp, hψ_norm], ?_, ?_⟩
    · filter_upwards [coeFn_absLp ψ] with x hx
      rw [hx]; exact ⟨by simp, norm_nonneg _⟩
    · calc
        Λ₀ - 1 / ((k : ℝ) + 1) < (⟪T ψ, ψ⟫).re := hr
        _ ≤ ‖⟪T ψ, ψ⟫‖ := Complex.re_le_norm _
        _ ≤ (⟪T (absLp ψ), absLp ψ⟫).re := norm_inner_T_le ν K hK_cont hK_pos T hT ψ
  choose f hf_norm hf_nonneg hf_gt using hmax_seq
  have hf_tendsto : Tendsto (fun k => (⟪T (f k), f k⟫).re) atTop (𝓝 Λ₀) := by
    have hlow : Tendsto (fun k : ℕ => Λ₀ - 1 / ((k : ℝ) + 1)) atTop (𝓝 Λ₀) := by
      have h0 : Tendsto (fun k : ℕ => (1 : ℝ) / ((k : ℝ) + 1)) atTop (𝓝 0) :=
        tendsto_one_div_add_atTop_nhds_zero_nat
      simpa using tendsto_const_nhds.sub h0
    exact tendsto_of_tendsto_of_tendsto_of_le_of_le hlow tendsto_const_nhds
      (fun k => (hf_gt k).le)
      (fun k => by
        have hq := hquad (f k)
        rw [hf_norm k, one_pow, mul_one] at hq
        exact hq)
  obtain ⟨Ω, φ, _, hΩ_tendsto, hΩ_norm, hTΩ⟩ :=
    exists_eigenvector_of_tendsto_rayleigh ν K hK_cont hK_pos T hT Λ₀ hΛ_pos hnorm_T
      f hf_norm hf_tendsto
  have hΩ_ne : Ω ≠ 0 := by
    intro h0; rw [h0, norm_zero] at hΩ_norm; norm_num at hΩ_norm
  -- Step 2: Ω is real and nonnegative a.e., hence strictly positive a.e.
  have hΩ_nonneg : ∀ᵐ x ∂ν, (Ω x).im = 0 ∧ 0 ≤ (Ω x).re := by
    have : Fact ((1 : ENNReal) ≤ 2) := ⟨by norm_num⟩
    obtain ⟨σ, _, hσ⟩ := (tendstoInMeasure_of_tendsto_Lp hΩ_tendsto).exists_seq_tendsto_ae
    have hall : ∀ᵐ x ∂ν, ∀ k, ((f (φ (σ k)) : X → ℂ) x).im = 0 ∧ 0 ≤ ((f (φ (σ k)) : X → ℂ) x).re :=
      ae_all_iff.mpr fun k => hf_nonneg (φ (σ k))
    filter_upwards [hσ, hall] with x hx_lim hx_nn
    have him_lim : Tendsto (fun k => ((f (φ (σ k)) : X → ℂ) x).im) atTop (𝓝 ((Ω x).im)) :=
      (Complex.continuous_im.tendsto _).comp hx_lim
    have hre_lim : Tendsto (fun k => ((f (φ (σ k)) : X → ℂ) x).re) atTop (𝓝 ((Ω x).re)) :=
      (Complex.continuous_re.tendsto _).comp hx_lim
    constructor
    · have h0 : Tendsto (fun k => ((f (φ (σ k)) : X → ℂ) x).im) atTop (𝓝 (0 : ℝ)) := by
        simp_rw [fun k => (hx_nn k).1]; exact tendsto_const_nhds
      exact tendsto_nhds_unique him_lim h0
    · exact ge_of_tendsto' hre_lim fun k => (hx_nn k).2
  have hΩ_int_pos : 0 < ∫ y, (Ω y).re ∂ν := by
    have hge : 0 ≤ ∫ y, (Ω y).re ∂ν :=
      integral_nonneg_of_ae (hΩ_nonneg.mono fun _ h => h.2)
    refine lt_of_le_of_ne hge (fun heq => hΩ_ne ?_)
    have hre_zero : (fun y => (Ω y).re) =ᵐ[ν] 0 :=
      (integral_eq_zero_iff_of_nonneg_ae (hΩ_nonneg.mono fun _ h => h.2)
        (Lp_integrable ν Ω).re).mp heq.symm
    refine Lp.ext ?_
    filter_upwards [hre_zero, hΩ_nonneg, Lp.coeFn_zero ℂ 2 ν] with y hy1 hy2 hy3
    rw [hy3]
    exact Complex.ext hy1 hy2.1
  have hΩ_pos : ∀ᵐ x ∂ν, (Ω x).im = 0 ∧ 0 < (Ω x).re := by
    have hTΩ_ae : (fun x => (T Ω : X → ℂ) x) =ᵐ[ν] fun x => (Λ₀ : ℂ) * Ω x := by
      rw [hTΩ]; exact Lp.coeFn_smul (Λ₀ : ℂ) Ω
    filter_upwards [hΩ_nonneg, hT Ω, hTΩ_ae] with x hx_nn hx_int hx_eig
    refine ⟨hx_nn.1, ?_⟩
    have hin : (fun y => (K x y : ℂ) * Ω y) =ᵐ[ν] fun y => ((K x y * (Ω y).re : ℝ) : ℂ) := by
      filter_upwards [hΩ_nonneg] with y hy
      have hΩy : Ω y = ((Ω y).re : ℂ) := Complex.ext rfl hy.1
      rw [hΩy]; push_cast; rfl
    have heq : (Λ₀ : ℂ) * Ω x = ((∫ y, K x y * (Ω y).re ∂ν : ℝ) : ℂ) := by
      rw [← hx_eig, hx_int, integral_congr_ae hin, integral_complex_ofReal]
    have hre_eq : Λ₀ * (Ω x).re = ∫ y, K x y * (Ω y).re ∂ν := by
      have := congrArg Complex.re heq
      simpa using this
    have hint_KΩ : Integrable (fun y => K x y * (Ω y).re) ν := by
      have hKx : Continuous (fun y => K x y) :=
        hK_cont.comp (continuous_const.prodMk continuous_id)
      refine ((Lp_integrable ν Ω).re.norm.const_mul M).mono'
        (hKx.aestronglyMeasurable.mul (Lp_integrable ν Ω).re.aestronglyMeasurable)
        (Filter.Eventually.of_forall fun y => ?_)
      rw [Real.norm_eq_abs, abs_mul, abs_of_pos (hK_pos x y)]
      exact mul_le_mul_of_nonneg_right (hMM x y).2 (abs_nonneg _)
    have hge : m * ∫ y, (Ω y).re ∂ν ≤ ∫ y, K x y * (Ω y).re ∂ν := by
      rw [← integral_const_mul]
      refine integral_mono_ae ((Lp_integrable ν Ω).re.const_mul m) hint_KΩ ?_
      filter_upwards [hΩ_nonneg] with y hy
      exact mul_le_mul_of_nonneg_right (hMM x y).1 hy.2
    have hprod_pos : 0 < Λ₀ * (Ω x).re := by
      rw [hre_eq]
      exact lt_of_lt_of_le (mul_pos hm_pos hΩ_int_pos) hge
    nlinarith
  -- Step 3: Simplicity of Λ₀ on all of Lp ℂ 2 ν
  have hsimple_real : ∀ φ : Lp ℂ 2 ν, (∀ᵐ x ∂ν, (φ x).im = 0) →
      T φ = (Λ₀ : ℂ) • φ → ∃ r : ℝ, φ = (r : ℂ) • Ω := by
    intro φ hφ_real hφ_eig
    let r : ℝ := (⟪Ω, φ⟫).re
    let η : Lp ℂ 2 ν := φ - (r : ℂ) • Ω
    have hη_real : ∀ᵐ x ∂ν, (η x).im = 0 := by
      filter_upwards [Lp.coeFn_sub φ ((r : ℂ) • Ω), Lp.coeFn_smul (r : ℂ) Ω,
        hφ_real, hΩ_pos] with x hsub hsmul h1 h2
      rw [hsub]
      simp only [Pi.sub_apply, hsmul, Pi.smul_apply, smul_eq_mul]
      simp [h1, h2.1]
    have hη_eig : T η = (Λ₀ : ℂ) • η := by
      dsimp only [η]
      rw [map_sub, map_smul, hφ_eig, hTΩ, smul_sub, smul_comm]
    have hinner_zero : (⟪Ω, η⟫).re = 0 := by
      rw [inner_sub_right, inner_smul_right]
      have hself : ⟪Ω, Ω⟫ = (1 : ℂ) := by
        have := inner_self_eq_norm_sq_to_K (𝕜 := ℂ) Ω
        rw [hΩ_norm] at this
        simpa using this
      rw [hself, mul_one, Complex.sub_re, Complex.ofReal_re]
      ring
    have hint_zero : ∫ x, (Ω x).re * (η x).re ∂ν = 0 := by
      have hceq : ⟪Ω, η⟫ = ((∫ x, (Ω x).re * (η x).re ∂ν : ℝ) : ℂ) := by
        rw [L2.inner_def]
        have hcongr : (fun x => ⟪(Ω : X → ℂ) x, (η : X → ℂ) x⟫) =ᵐ[ν]
            fun x => (((Ω x).re * (η x).re : ℝ) : ℂ) := by
          filter_upwards [hΩ_pos, hη_real] with x hx1 hx2
          have hΩx : Ω x = ((Ω x).re : ℂ) := Complex.ext rfl hx1.1
          have hηx : η x = ((η x).re : ℂ) := Complex.ext rfl hx2
          rw [hΩx, hηx, RCLike.inner_apply]
          simp [mul_comm]
        rw [integral_congr_ae hcongr, integral_complex_ofReal]
      rw [hceq, Complex.ofReal_re] at hinner_zero
      exact hinner_zero
    have hint_Ωη : Integrable (fun x => (Ω x).re * (η x).re) ν := by
      have h1 : Integrable (fun x => ⟪(Ω : X → ℂ) x, (η : X → ℂ) x⟫) ν := L2.integrable_inner Ω η
      have hcongr : (fun x => (⟪(Ω : X → ℂ) x, (η : X → ℂ) x⟫).re) =ᵐ[ν]
          fun x => (Ω x).re * (η x).re := by
        filter_upwards [hΩ_pos, hη_real] with x hx1 hx2
        have hΩx : Ω x = ((Ω x).re : ℂ) := Complex.ext rfl hx1.1
        have hηx : η x = ((η x).re : ℂ) := Complex.ext rfl hx2
        rw [hΩx, hηx, RCLike.inner_apply]
        simp [mul_comm]
      exact h1.re.congr hcongr
    have hη_re_zero : ∀ᵐ x ∂ν, (η x).re = 0 := by
      rcases real_eigenvector_const_sign ν K hK_cont hK_pos T hT Λ₀ hquad η hη_real hη_eig with
        hnn | hnp
      · have hprod_nn : 0 ≤ᵐ[ν] fun x => (Ω x).re * (η x).re := by
          filter_upwards [hΩ_pos, hnn] with x hx1 hx2
          exact mul_nonneg hx1.2.le hx2
        have hprod_z : (fun x => (Ω x).re * (η x).re) =ᵐ[ν] 0 :=
          (integral_eq_zero_iff_of_nonneg_ae hprod_nn hint_Ωη).mp hint_zero
        filter_upwards [hprod_z, hΩ_pos] with x hx1 hx2
        exact (mul_eq_zero.mp hx1).resolve_left hx2.2.ne'
      · have hprod_nn : 0 ≤ᵐ[ν] fun x => -((Ω x).re * (η x).re) := by
          filter_upwards [hΩ_pos, hnp] with x hx1 hx2
          dsimp only [Pi.zero_apply]
          nlinarith
        have hneg_zero : ∫ x, -((Ω x).re * (η x).re) ∂ν = 0 := by
          rw [integral_neg, hint_zero, neg_zero]
        have hprod_z : (fun x => -((Ω x).re * (η x).re)) =ᵐ[ν] 0 :=
          (integral_eq_zero_iff_of_nonneg_ae hprod_nn hint_Ωη.neg).mp hneg_zero
        filter_upwards [hprod_z, hΩ_pos] with x hx1 hx2
        have hmul0 : (Ω x).re * (η x).re = 0 := by
          dsimp only [Pi.zero_apply] at hx1; linarith
        exact (mul_eq_zero.mp hmul0).resolve_left hx2.2.ne'
    have hη_zero : η = 0 := by
      refine Lp.ext ?_
      filter_upwards [hη_re_zero, hη_real, Lp.coeFn_zero ℂ 2 ν] with x h1 h2 h3
      rw [h3]; exact Complex.ext h1 h2
    exact ⟨r, sub_eq_zero.mp hη_zero⟩
  have hsimple : ∀ ψ : Lp ℂ 2 ν, T ψ = (Λ₀ : ℂ) • ψ → ∃ c : ℂ, ψ = c • Ω := by
    intro ψ hψ
    obtain ⟨hre_eig, him_eig, hsplit⟩ := T_reLp_imLp_eigenvector ν K hK_cont hK_pos T hT Λ₀ ψ hψ
    obtain ⟨r1, hr1⟩ := hsimple_real (reLp ψ)
      (by filter_upwards [coeFn_reLp ψ] with x hx; rw [hx]; simp) hre_eig
    obtain ⟨r2, hr2⟩ := hsimple_real (imLp ψ)
      (by filter_upwards [coeFn_imLp ψ] with x hx; rw [hx]; simp) him_eig
    refine ⟨(r1 : ℂ) + Complex.I * (r2 : ℂ), ?_⟩
    rw [hsplit, hr1, hr2, add_smul, mul_smul]
  -- Step 4: Spectral gap δ < 1 on Ω^⊥
  have hgap : ∃ δ : ℝ, δ < 1 ∧ ∀ ψ : Lp ℂ 2 ν, ⟪Ω, ψ⟫ = 0 →
      (⟪T ψ, ψ⟫).re ≤ δ * Λ₀ * ‖ψ‖ ^ 2 := by
    by_contra hno
    push Not at hno
    have hseq : ∀ k : ℕ, ∃ u : Lp ℂ 2 ν, ‖u‖ = 1 ∧ ⟪Ω, u⟫ = 0 ∧
        (1 - 1 / ((k : ℝ) + 2)) * Λ₀ < (⟪T u, u⟫).re := by
      intro k
      have hδ : 1 - 1 / ((k : ℝ) + 2) < 1 := by
        have : (0 : ℝ) < 1 / ((k : ℝ) + 2) := by positivity
        linarith
      obtain ⟨ψ, hψ_orth, hψ_gt⟩ := hno (1 - 1 / ((k : ℝ) + 2)) hδ
      have hψ_ne : ψ ≠ 0 := by
        intro h0; simp [h0] at hψ_gt
      have hnorm_pos : 0 < ‖ψ‖ := norm_pos_iff.mpr hψ_ne
      let u : Lp ℂ 2 ν := ((‖ψ‖⁻¹ : ℝ) : ℂ) • ψ
      have hu_norm : ‖u‖ = 1 := by
        dsimp only [u]
        rw [norm_smul, Complex.norm_real, Real.norm_of_nonneg (inv_nonneg.mpr hnorm_pos.le),
          inv_mul_cancel₀ hnorm_pos.ne']
      have hu_orth : ⟪Ω, u⟫ = 0 := by
        dsimp only [u]
        rw [inner_smul_right, hψ_orth, mul_zero]
      have hscale : (⟪T u, u⟫).re = (‖ψ‖⁻¹) ^ 2 * (⟪T ψ, ψ⟫).re := by
        have hTu : T u = ((‖ψ‖⁻¹ : ℝ) : ℂ) • T ψ := map_smul T _ ψ
        rw [hTu, inner_smul_left, inner_smul_right, Complex.conj_ofReal, ← mul_assoc]
        have hsq : ((‖ψ‖⁻¹ : ℝ) : ℂ) * ((‖ψ‖⁻¹ : ℝ) : ℂ) = (((‖ψ‖⁻¹) ^ 2 : ℝ) : ℂ) := by
          push_cast; ring
        rw [hsq, Complex.re_ofReal_mul]
      refine ⟨u, hu_norm, hu_orth, ?_⟩
      rw [hscale]
      have hsq_pos : 0 < ‖ψ‖⁻¹ ^ 2 := by positivity
      have hmul := mul_lt_mul_of_pos_left hψ_gt hsq_pos
      have hcancel : ‖ψ‖⁻¹ ^ 2 * ((1 - 1 / ((k : ℝ) + 2)) * Λ₀ * ‖ψ‖ ^ 2) =
          (1 - 1 / ((k : ℝ) + 2)) * Λ₀ := by
        field_simp [hnorm_pos.ne']
      linarith
    choose u hu_norm hu_orth hu_gt using hseq
    have hu_tendsto : Tendsto (fun k => (⟪T (u k), u k⟫).re) atTop (𝓝 Λ₀) := by
      have hlow : Tendsto (fun k : ℕ => (1 - 1 / ((k : ℝ) + 2)) * Λ₀) atTop (𝓝 Λ₀) := by
        have h0 : Tendsto (fun k : ℕ => (1 : ℝ) / (((k + 1 : ℕ) : ℝ) + 1)) atTop (𝓝 0) :=
          tendsto_one_div_add_atTop_nhds_zero_nat.comp (tendsto_add_atTop_nat 1)
        have h0' : Tendsto (fun k : ℕ => (1 : ℝ) / ((k : ℝ) + 2)) atTop (𝓝 0) := by
          refine h0.congr fun k => ?_
          push_cast; ring_nf
        have h1 : Tendsto (fun k : ℕ => (1 - 1 / ((k : ℝ) + 2)) * Λ₀) atTop (𝓝 ((1 - 0) * Λ₀)) :=
          ((tendsto_const_nhds (x := (1 : ℝ))).sub h0').mul_const Λ₀
        simpa using h1
      exact tendsto_of_tendsto_of_tendsto_of_le_of_le hlow tendsto_const_nhds
        (fun k => (hu_gt k).le)
        (fun k => by
          have hq := hquad (u k)
          rw [hu_norm k, one_pow, mul_one] at hq
          exact hq)
    obtain ⟨v, φ, _, hv_tendsto, hv_norm, hTv⟩ :=
      exists_eigenvector_of_tendsto_rayleigh ν K hK_cont hK_pos T hT Λ₀ hΛ_pos hnorm_T
        u hu_norm hu_tendsto
    have hv_orth : ⟪Ω, v⟫ = 0 := by
      have h1 : Tendsto (fun k => ⟪Ω, u (φ k)⟫) atTop (𝓝 ⟪Ω, v⟫) :=
        ((continuous_const.inner continuous_id).tendsto v).comp hv_tendsto
      have h2 : Tendsto (fun k => ⟪Ω, u (φ k)⟫) atTop (𝓝 (0 : ℂ)) := by
        simp_rw [hu_orth]; exact tendsto_const_nhds
      exact tendsto_nhds_unique h1 h2
    obtain ⟨c, rfl⟩ := hsimple v hTv
    have hself : ⟪Ω, Ω⟫ = (1 : ℂ) := by
      have := inner_self_eq_norm_sq_to_K (𝕜 := ℂ) Ω
      rw [hΩ_norm] at this
      simpa using this
    rw [inner_smul_right, hself, mul_one] at hv_orth
    rw [hv_orth, zero_smul, norm_zero] at hv_norm
    norm_num at hv_norm
  exact ⟨Λ₀, hΛ_pos, Ω, hΩ_ne, hΩ_pos, hTΩ, hsimple, hquad, hgap⟩

end KernelOperator

section GaugeInvarianceHelper

set_option linter.unusedSectionVars false

private def gaugeMeasurableEquiv (src tgt : E → V) (h : V → G) : (E → G) ≃ᵐ (E → G) where
  toFun := gauge src tgt h
  invFun := gauge src tgt (fun v => (h v)⁻¹)
  left_inv U := by ext e; simp [gauge]; group
  right_inv U := by ext e; simp [gauge]; group
  measurable_toFun :=
    (continuous_pi fun e =>
      (continuous_const.mul (continuous_apply e)).mul continuous_const).measurable
  measurable_invFun :=
    (continuous_pi fun e =>
      (continuous_const.mul (continuous_apply e)).mul continuous_const).measurable

end GaugeInvarianceHelper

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
  have _ := hβt
  let ν : Measure (E → G) := Measure.pi fun _ : E => μ
  let K : (E → G) → (E → G) → ℝ := transferKernel ρ βs βt plaq
  have hK_cont : Continuous fun p : (E → G) × (E → G) => K p.1 p.2 :=
    transferKernel_continuous ρ hρ βs βt plaq
  have hK_pos : ∀ U U', 0 < K U U' := transferKernel_pos ρ βs βt plaq
  have hK_symm : ∀ U U', K U U' = K U' U := transferKernel_symm ρ βs βt plaq
  obtain ⟨Λ₀, hΛ₀, Ω, hΩ_ne, hΩ_pos, hTΩ, hsimple, hquad, δ, hδ, hgap⟩ :=
    kernel_operator_perron_jentzsch ν K hK_cont hK_pos hK_symm T hT
  have hΩ_gauge : GaugeInvariant src tgt ν Ω := by
    intro h
    let e : (E → G) ≃ᵐ (E → G) := gaugeMeasurableEquiv src tgt h
    have hmp : MeasurePreserving e ν ν := measurePreserving_gauge μ src tgt h
    let Ωh : Lp ℂ 2 ν := Lp.compMeasurePreserving e hmp Ω
    have hΩh_ae : (Ωh : (E → G) → ℂ) =ᵐ[ν] fun U => Ω (e U) :=
      Lp.coeFn_compMeasurePreserving Ω hmp
    have hTΩh : T Ωh = (Λ₀ : ℂ) • Ωh := by
      refine Lp.ext ?_
      have hTΩ_comp : (fun U => (T Ω : (E → G) → ℂ) (e U)) =ᵐ[ν]
          fun U => ∫ V', (K (e U) V' : ℂ) * Ω V' ∂ν :=
        hmp.quasiMeasurePreserving.ae_eq_comp (hT Ω)
      have hTΩ_eig : (fun U => (T Ω : (E → G) → ℂ) (e U)) =ᵐ[ν]
          fun U => (Λ₀ : ℂ) * Ω (e U) := by
        have h1 : (T Ω : (E → G) → ℂ) =ᵐ[ν] fun U => (Λ₀ : ℂ) * Ω U := by
          rw [hTΩ]; exact Lp.coeFn_smul (Λ₀ : ℂ) Ω
        exact hmp.quasiMeasurePreserving.ae_eq_comp h1
      filter_upwards [hT Ωh, hTΩ_comp, hTΩ_eig, hΩh_ae, Lp.coeFn_smul (Λ₀ : ℂ) Ωh] with
        U h1 h2 h3 h4 h5
      rw [h1, h5]
      simp only [Pi.smul_apply, smul_eq_mul, h4]
      have hint_eq : ∫ U', (K U U' : ℂ) * Ωh U' ∂ν = ∫ V', (K (e U) V' : ℂ) * Ω V' ∂ν := by
        have hcongr : (fun U' => (K U U' : ℂ) * Ωh U') =ᵐ[ν]
            fun U' => (K (e U) (e U') : ℂ) * Ω (e U') := by
          filter_upwards [hΩh_ae] with U' hU'
          have hKeq : K (e U) (e U') = K U U' :=
            transferKernel_gauge ρ src tgt plaq hplaq βs βt h U U'
          rw [hU', hKeq]
        rw [integral_congr_ae hcongr]
        exact hmp.integral_comp' (fun V' => (K (e U) V' : ℂ) * Ω V')
      rw [hint_eq, ← h2, h3]
    obtain ⟨c, hc⟩ := hsimple Ωh hTΩh
    have hint_Ω_ne : ∫ U, (Ω : (E → G) → ℂ) U ∂ν ≠ 0 := by
      intro h0
      have hre0 : ∫ U, ((Ω : (E → G) → ℂ) U).re ∂ν = 0 := by
        have := integral_re (Lp_integrable ν Ω)
        change ∫ U, ((Ω : (E → G) → ℂ) U).re ∂ν = (∫ U, (Ω : (E → G) → ℂ) U ∂ν).re at this
        rw [this, h0]; simp
      have hre_ae0 : (fun U => ((Ω : (E → G) → ℂ) U).re) =ᵐ[ν] 0 :=
        (integral_eq_zero_iff_of_nonneg_ae (hΩ_pos.mono fun _ h => h.2.le)
          (Lp_integrable ν Ω).re).mp hre0
      have hcontra : ∀ᵐ U ∂ν, False := by
        filter_upwards [hΩ_pos, hre_ae0] with U h1 h2
        dsimp only [Pi.zero_apply] at h2
        linarith [h1.2]
      have hμ0 : ν Set.univ = 0 := by
        have : { U : E → G | ¬ False } = Set.univ := by ext; simp
        rwa [← this]
      have hμ1 : ν Set.univ = 1 := measure_univ
      rw [hμ0] at hμ1
      exact zero_ne_one hμ1
    have hint_eq : c * ∫ U, (Ω : (E → G) → ℂ) U ∂ν = ∫ U, (Ω : (E → G) → ℂ) U ∂ν := by
      have h1 : ∫ U, (Ωh : (E → G) → ℂ) U ∂ν = ∫ U, (Ω : (E → G) → ℂ) U ∂ν := by
        rw [integral_congr_ae hΩh_ae]
        exact hmp.integral_comp' (Ω : (E → G) → ℂ)
      have h2 : ∫ U, (Ωh : (E → G) → ℂ) U ∂ν = c * ∫ U, (Ω : (E → G) → ℂ) U ∂ν := by
        rw [hc, integral_congr_ae (Lp.coeFn_smul c Ω)]
        simpa [Pi.smul_apply, smul_eq_mul] using integral_const_mul c (Ω : (E → G) → ℂ)
      exact h2.symm.trans h1
    have hc1 : c = 1 := mul_right_cancel₀ hint_Ω_ne (by simpa using hint_eq)
    rw [hc1, one_smul] at hc
    filter_upwards [hΩh_ae] with U hU
    change (Ω : (E → G) → ℂ) (e U) = Ω U
    rw [← hU, hc]
  exact ⟨Λ₀, hΛ₀, Ω, hΩ_gauge, hΩ_ne, hTΩ,
    fun ψ _ hψ => hsimple ψ hψ,
    fun ψ _ => hquad ψ,
    δ, hδ, fun ψ _ horth => hgap ψ horth⟩

end YMA10
