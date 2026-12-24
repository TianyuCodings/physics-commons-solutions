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

omit [MeasurableSpace G] [CompactSpace G] [SecondCountableTopology G] [BorelSpace G] [Fintype E] in
private lemma continuous_holonomy (l : List (E × Bool)) :
    Continuous (fun U : E → G => holonomy U l) := by
  induction l with
  | nil => simpa [holonomy] using continuous_const
  | cons s l ih =>
    rcases s with ⟨e, _ | _⟩
    · simp only [holonomy, Bool.false_eq_true, ↓reduceIte]
      exact (continuous_apply e).inv.mul ih
    · simp only [holonomy, ↓reduceIte]
      exact (continuous_apply e).mul ih

omit [MeasurableSpace G] [CompactSpace G] [SecondCountableTopology G] [BorelSpace G] [Fintype E] in
private lemma continuous_wilsonAction
    (hρ : Continuous fun g => (ρ g : Matrix (Fin n) (Fin n) ℂ)) :
    Continuous (wilsonAction ρ b plaq) := by
  unfold wilsonAction
  refine continuous_const.mul (continuous_finsetSum _ fun p _ => ?_)
  refine Complex.continuous_re.comp ?_
  have hmat : Continuous fun U : E → G => (ρ (holonomy U (plaq p)) : Matrix (Fin n) (Fin n) ℂ) :=
    hρ.comp (continuous_holonomy (plaq p))
  simp only [Matrix.trace, Matrix.diag]
  exact continuous_finsetSum Finset.univ fun i _ =>
    (continuous_apply i).comp ((continuous_apply i).comp hmat)

omit [MeasurableSpace G] [TopologicalSpace G] [IsTopologicalGroup G] [CompactSpace G]
  [SecondCountableTopology G] [BorelSpace G] [Fintype E] in
private lemma holonomy_gauge (src tgt : E → V) (h : V → G) (U : E → G) :
    ∀ (l : List (E × Bool)) {a b : V}, IsPath src tgt l a b →
      holonomy (gauge src tgt h U) l = h a * holonomy U l * (h b)⁻¹ := by
  intro l
  induction l with
  | nil =>
    intro a b hab
    simp only [IsPath] at hab
    subst hab
    simp [holonomy]
  | cons s l ih =>
    intro a b hab
    rcases hab with ⟨hs, hl⟩
    rcases s with ⟨e, _ | _⟩
    · simp only [stepStart, stepEnd, Bool.false_eq_true, ↓reduceIte] at hs hl
      subst hs
      simp only [holonomy, Bool.false_eq_true, ↓reduceIte, gauge]
      rw [ih hl]
      group
    · simp only [stepStart, stepEnd, ↓reduceIte] at hs hl
      subst hs
      simp only [holonomy, ↓reduceIte, gauge]
      rw [ih hl]
      group

omit [MeasurableSpace G] [TopologicalSpace G] [IsTopologicalGroup G] [CompactSpace G]
  [SecondCountableTopology G] [BorelSpace G] [Fintype E] in
private lemma wilsonAction_gauge (src tgt : E → V) (hplaq : ∀ p, IsLoop src tgt (plaq p))
    (h : V → G) (U : E → G) :
    wilsonAction ρ b plaq (gauge src tgt h U) = wilsonAction ρ b plaq U := by
  unfold wilsonAction
  congr 1
  refine Finset.sum_congr rfl fun p _ => ?_
  rcases hplaq p with ⟨a, ha⟩
  rw [holonomy_gauge src tgt h U (plaq p) ha]
  simp only [map_mul, map_inv, Submonoid.coe_mul]
  rw [Matrix.trace_mul_comm, ← Matrix.mul_assoc]
  have hinv : ((ρ (h a))⁻¹ : Matrix.unitaryGroup (Fin n) ℂ).1 * (ρ (h a)).1 = 1 := by
    rw [← Submonoid.coe_mul, inv_mul_cancel]
    rfl
  rw [hinv, Matrix.one_mul]

private lemma map_gauge_pi (src tgt : E → V) (h : V → G) :
    Measure.map (gauge src tgt h) (Measure.pi fun _ : E => μ) = Measure.pi fun _ : E => μ := by
  have hg_cont : Continuous (gauge src tgt h) :=
    continuous_pi fun e => (continuous_const.mul (continuous_apply e)).mul continuous_const
  have hg_meas : Measurable (gauge src tgt h) := hg_cont.measurable
  symm
  refine Measure.pi_eq fun s hs => ?_
  rw [Measure.map_apply hg_meas (MeasurableSet.univ_pi hs)]
  have hpre : gauge src tgt h ⁻¹' Set.univ.pi s =
      Set.univ.pi fun e => (fun g : G => h (src e) * g * (h (tgt e))⁻¹) ⁻¹' s e := by
    ext U
    simp [gauge]
  rw [hpre, Measure.pi_pi]
  refine Finset.prod_congr rfl fun e _ => ?_
  have hmp : MeasurePreserving (fun g : G => h (src e) * g * (h (tgt e))⁻¹) μ μ :=
    (measurePreserving_mul_right μ (h (tgt e))⁻¹).comp (measurePreserving_mul_left μ (h (src e)))
  exact hmp.measure_preimage (hs e).nullMeasurableSet

/-- **YM-A1, part 1.** `0 < Z < ∞`: the Boltzmann weight is integrable and `Z > 0`. -/
theorem partitionFunction_integrable_pos
    (hρ : Continuous fun g => (ρ g : Matrix (Fin n) (Fin n) ℂ)) :
    Integrable (fun U => Real.exp (wilsonAction ρ b plaq U)) (Measure.pi fun _ : E => μ) ∧
      0 < partitionFunction μ ρ b plaq := by
  have hf_cont : Continuous fun U => Real.exp (wilsonAction ρ b plaq U) :=
    Real.continuous_exp.comp (continuous_wilsonAction ρ b plaq hρ)
  have hf_int : Integrable (fun U => Real.exp (wilsonAction ρ b plaq U))
      (Measure.pi fun _ : E => μ) :=
    hf_cont.integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
  refine ⟨hf_int, ?_⟩
  rw [partitionFunction, integral_pos_iff_support_of_nonneg (fun U => (Real.exp_pos _).le) hf_int]
  have hsupp : Function.support (fun U => Real.exp (wilsonAction ρ b plaq U)) = Set.univ := by
    ext U
    simp [(Real.exp_pos _).ne']
  rw [hsupp, measure_univ]
  exact zero_lt_one

/-- **YM-A1, part 2.** The finite Wilson measure is a probability measure. -/
theorem wilsonMeasure_isProbabilityMeasure
    (hρ : Continuous fun g => (ρ g : Matrix (Fin n) (Fin n) ℂ)) :
    IsProbabilityMeasure (wilsonMeasure μ ρ b plaq) := by
  have ⟨hf_int, hZ_pos⟩ := partitionFunction_integrable_pos μ ρ b plaq hρ
  refine ⟨?_⟩
  rw [wilsonMeasure, withDensity_apply _ MeasurableSet.univ, Measure.restrict_univ]
  have hdiv_int : Integrable
      (fun U => Real.exp (wilsonAction ρ b plaq U) / partitionFunction μ ρ b plaq)
      (Measure.pi fun _ : E => μ) := hf_int.div_const _
  have hdiv_nonneg : 0 ≤ᵐ[Measure.pi fun _ : E => μ]
      fun U => Real.exp (wilsonAction ρ b plaq U) / partitionFunction μ ρ b plaq :=
    Filter.Eventually.of_forall fun U => div_nonneg (Real.exp_nonneg _) hZ_pos.le
  rw [← ofReal_integral_eq_lintegral_ofReal hdiv_int hdiv_nonneg]
  rw [integral_div, ← partitionFunction, div_self hZ_pos.ne', ENNReal.ofReal_one]

/-- **YM-A1, part 3.** Gauge invariance: for closed plaquette paths, every gauge transformation
`U_{xy} ↦ h_x U_{xy} h_y⁻¹` preserves the finite Wilson measure. -/
theorem wilsonMeasure_gauge_invariant
    (hρ : Continuous fun g => (ρ g : Matrix (Fin n) (Fin n) ℂ)) (src tgt : E → V)
    (hplaq : ∀ p, IsLoop src tgt (plaq p)) (h : V → G) :
    Measure.map (gauge src tgt h) (wilsonMeasure μ ρ b plaq) = wilsonMeasure μ ρ b plaq := by
  have hg_cont : Continuous (gauge src tgt h) :=
    continuous_pi fun e => (continuous_const.mul (continuous_apply e)).mul continuous_const
  have hg_meas : Measurable (gauge src tgt h) := hg_cont.measurable
  set w : (E → G) → ENNReal := fun U =>
    ENNReal.ofReal (Real.exp (wilsonAction ρ b plaq U) / partitionFunction μ ρ b plaq)
  have hw_meas : Measurable w :=
    ENNReal.continuous_ofReal.measurable.comp
      (((Real.continuous_exp.comp (continuous_wilsonAction ρ b plaq hρ)).div_const _).measurable)
  have hw_inv : ∀ U, w (gauge src tgt h U) = w U := fun U => by
    simp only [w, wilsonAction_gauge ρ b plaq src tgt hplaq h U]
  ext s hs
  rw [Measure.map_apply hg_meas hs, wilsonMeasure, withDensity_apply _ (hg_meas hs),
    withDensity_apply _ hs]
  rw [← lintegral_indicator (hg_meas hs), ← lintegral_indicator hs]
  have hind : ∀ U, (gauge src tgt h ⁻¹' s).indicator w U = s.indicator w (gauge src tgt h U) := by
    intro U
    by_cases hU : gauge src tgt h U ∈ s
    · rw [Set.indicator_of_mem (Set.mem_preimage.mpr hU), Set.indicator_of_mem hU, hw_inv U]
    · rw [Set.indicator_of_notMem (mt Set.mem_preimage.mp hU), Set.indicator_of_notMem hU]
  change ∫⁻ U, (gauge src tgt h ⁻¹' s).indicator w U ∂(Measure.pi fun _ : E => μ) =
    ∫⁻ U, s.indicator w U ∂(Measure.pi fun _ : E => μ)
  simp_rw [hind]
  rw [← lintegral_map (hw_meas.indicator hs) hg_meas, map_gauge_pi μ src tgt h]

end YMA1
