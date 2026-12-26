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


section SobolevCaccioppoli
open scoped Classical

/-! ### Part 1: Integration by parts & Green's identity on `Space d` -/

private lemma norm_clm_sq_eq_sum {d : ℕ} (L : Space d →L[ℝ] ℝ) :
    ‖L‖ ^ 2 = ∑ i : Fin d, (L (EuclideanSpace.basisFun (Fin d) ℝ i)) ^ 2 := by
  let b := EuclideanSpace.basisFun (Fin d) ℝ
  let v : Space d := (InnerProductSpace.toDual ℝ (Space d)).symm L
  have hv_norm : ‖L‖ = ‖v‖ := by
    simp [v]
  have hv_apply : ∀ x, L x = inner ℝ v x := fun x => by
    simp [v]
  rw [hv_norm]
  have hparseval := b.sum_sq_norm_inner_right v
  -- `∑ i, ‖inner ℝ (b i) v‖ ^ 2 = ‖v‖ ^ 2`
  rw [← hparseval]
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [hv_apply, real_inner_comm, Real.norm_eq_abs, sq_abs]

private lemma sum_fderiv_mul_eq_inner {d : ℕ} (L₁ L₂ : Space d →L[ℝ] ℝ) :
    ∑ i : Fin d, L₁ (EuclideanSpace.basisFun (Fin d) ℝ i) *
      L₂ (EuclideanSpace.basisFun (Fin d) ℝ i) =
    inner ℝ ((InnerProductSpace.toDual ℝ (Space d)).symm L₁)
      ((InnerProductSpace.toDual ℝ (Space d)).symm L₂) := by
  let b := EuclideanSpace.basisFun (Fin d) ℝ
  let v₁ : Space d := (InnerProductSpace.toDual ℝ (Space d)).symm L₁
  let v₂ : Space d := (InnerProductSpace.toDual ℝ (Space d)).symm L₂
  have hv₁ : ∀ x, L₁ x = inner ℝ v₁ x := fun x => by
    simp [v₁]
  have hv₂ : ∀ x, L₂ x = inner ℝ v₂ x := fun x => by
    simp [v₂]
  have hsum := b.sum_inner_mul_inner v₁ v₂
  rw [← hsum]
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [hv₁, hv₂, real_inner_comm (b i) v₂]

private lemma continuous_mul_of_tsupport_subset {α : Type*} [TopologicalSpace α]
    {g f : α → ℝ} {U : Set α} (hU : IsOpen U) (hg : Continuous g)
    (hsupp : tsupport g ⊆ U) (hf : ContinuousOn f U) :
    Continuous (fun x => g x * f x) := by
  rw [continuous_iff_continuousAt]
  intro x
  by_cases hx : x ∈ U
  · exact hg.continuousAt.mul (hf.continuousAt (hU.mem_nhds hx))
  · have hx' : x ∉ tsupport g := fun h => hx (hsupp h)
    have hzero : (fun y => g y * f y) =ᶠ[𝓝 x] 0 := by
      filter_upwards [(isClosed_tsupport g).isOpen_compl.mem_nhds hx'] with y hy
      have : g y = 0 := by
        by_contra hgy
        exact hy (subset_tsupport g hgy)
      simp [this]
    exact continuousAt_const.congr hzero.symm

lemma integrable_mul_of_compact_tsupport {d : ℕ}
    {g f : Space d → ℝ} {U : Set (Space d)} (hU : IsOpen U) (hg : Continuous g)
    (hcomp : HasCompactSupport g) (hsupp : tsupport g ⊆ U) (hf : ContinuousOn f U) :
    Integrable (fun x => g x * f x) := by
  have hcont : Continuous (fun x => g x * f x) :=
    continuous_mul_of_tsupport_subset hU hg hsupp hf
  have hcs : HasCompactSupport (fun x => g x * f x) := hcomp.mul_right
  exact hcont.integrable_of_hasCompactSupport hcs

private lemma piFinSuccAbove_symm_line {n : ℕ} (i : Fin (n + 1)) (y : Fin n → ℝ) (t : ℝ) :
    WithLp.toLp 2 ((MeasurableEquiv.piFinSuccAbove (fun _ : Fin (n + 1) => ℝ) i).symm (t, y)) =
      WithLp.toLp 2 ((MeasurableEquiv.piFinSuccAbove (fun _ : Fin (n + 1) => ℝ) i).symm (0, y)) +
      t • EuclideanSpace.basisFun (Fin (n + 1)) ℝ i := by
  ext j
  simp only [PiLp.add_apply, PiLp.smul_apply, smul_eq_mul,
    EuclideanSpace.basisFun_apply, PiLp.ofLp_single]
  simp only [MeasurableEquiv.piFinSuccAbove_symm_apply]
  refine Fin.succAboveCases i ?_ ?_ j
  · simp [Fin.insertNth_apply_same]
  · intro k
    simp [Fin.insertNth_apply_succAbove, (Fin.succAbove_ne i k)]

private lemma hasDerivAt_piFinSuccAbove_line {n : ℕ} (i : Fin (n + 1)) (y : Fin n → ℝ) (t : ℝ) :
    HasDerivAt
      (fun s : ℝ => WithLp.toLp 2
        ((MeasurableEquiv.piFinSuccAbove (fun _ : Fin (n + 1) => ℝ) i).symm (s, y)))
      (EuclideanSpace.basisFun (Fin (n + 1)) ℝ i) t := by
  have heq : (fun s : ℝ => WithLp.toLp 2
      ((MeasurableEquiv.piFinSuccAbove (fun _ : Fin (n + 1) => ℝ) i).symm (s, y))) =
    (fun s : ℝ => WithLp.toLp 2
        ((MeasurableEquiv.piFinSuccAbove (fun _ : Fin (n + 1) => ℝ) i).symm (0, y)) +
      s • EuclideanSpace.basisFun (Fin (n + 1)) ℝ i) :=
    funext fun s => piFinSuccAbove_symm_line i y s
  rw [heq]
  have h1 : HasDerivAt (fun s : ℝ => s • EuclideanSpace.basisFun (Fin (n + 1)) ℝ i)
      (EuclideanSpace.basisFun (Fin (n + 1)) ℝ i) t := by
    simpa using (hasDerivAt_id t).smul_const (EuclideanSpace.basisFun (Fin (n + 1)) ℝ i)
  exact h1.const_add _

/-- Coordinate integration by parts on `Space d`: if `g ∈ C_c¹(U)` and `f ∈ C¹(U)`, then
`∫ g * ∂_i f = - ∫ ∂_i g * f`. -/
lemma integral_mul_fderiv_eq_neg_fderiv_mul {d : ℕ} {U : Set (Space d)} (hU : IsOpen U)
    {g f : Space d → ℝ} (hg : ContDiff ℝ 1 g) (hcomp : HasCompactSupport g)
    (hsupp : tsupport g ⊆ U) (hf : ContDiffOn ℝ 1 f U) (i : Fin d) :
    ∫ x : Space d, g x * fderiv ℝ f x (EuclideanSpace.basisFun (Fin d) ℝ i) =
      - ∫ x : Space d, fderiv ℝ g x (EuclideanSpace.basisFun (Fin d) ℝ i) * f x := by
  cases d with
  | zero => exact Fin.elim0 i
  | succ n =>
    let e := EuclideanSpace.basisFun (Fin (n + 1)) ℝ
    let Φ : ℝ × (Fin n → ℝ) → Space (n + 1) := fun p =>
      WithLp.toLp 2 ((MeasurableEquiv.piFinSuccAbove (fun _ : Fin (n + 1) => ℝ) i).symm p)
    have hΦ_mp : MeasurePreserving Φ volume volume := by
      have h1 : MeasurePreserving
          (MeasurableEquiv.piFinSuccAbove (fun _ : Fin (n + 1) => ℝ) i).symm volume volume :=
        (volume_preserving_piFinSuccAbove (fun _ : Fin (n + 1) => ℝ) i).symm
      have h2 : MeasurePreserving (@WithLp.toLp 2 (Fin (n + 1) → ℝ)) volume volume :=
        PiLp.volume_preserving_toLp (Fin (n + 1))
      exact h2.comp h1
    have hΦ_emb : MeasurableEmbedding Φ := by
      have h1 := (MeasurableEquiv.piFinSuccAbove (fun _ : Fin (n + 1) => ℝ) i).symm.measurableEmbedding
      have h2 := (MeasurableEquiv.toLp 2 (Fin (n + 1) → ℝ)).measurableEmbedding
      exact h2.comp h1
    have hΦ_cont : Continuous Φ := by
      have hsymm : Continuous (fun p : ℝ × (Fin n → ℝ) =>
          (MeasurableEquiv.piFinSuccAbove (fun _ : Fin (n + 1) => ℝ) i).symm p) := by
        rw [continuous_pi_iff]
        intro j
        refine Fin.succAboveCases i ?_ ?_ j
        · simpa [MeasurableEquiv.piFinSuccAbove_symm_apply] using continuous_fst
        · intro k
          have : (fun p : ℝ × (Fin n → ℝ) =>
              (MeasurableEquiv.piFinSuccAbove (fun _ : Fin (n + 1) => ℝ) i).symm p (i.succAbove k)) =
              fun p => p.2 k := by
            ext p; simp [MeasurableEquiv.piFinSuccAbove_symm_apply]
          rw [this]
          exact (continuous_apply k).comp continuous_snd
      exact (PiLp.continuous_toLp 2 (fun _ : Fin (n + 1) => ℝ)).comp hsymm
    have hdg_cont : Continuous (fun x => fderiv ℝ g x (e i)) :=
      (hg.continuous_fderiv one_ne_zero).clm_apply continuous_const
    have hdg_supp : tsupport (fun x => fderiv ℝ g x (e i)) ⊆ tsupport g := by
      refine closure_minimal ?_ (isClosed_tsupport g)
      intro x hx
      rw [Function.mem_support] at hx
      by_contra hxn
      have hzero : g =ᶠ[𝓝 x] 0 := by
        filter_upwards [(isClosed_tsupport g).isOpen_compl.mem_nhds hxn] with y hy
        by_contra hgy
        exact hy (subset_tsupport g hgy)
      have hfd : fderiv ℝ g x = 0 := by
        rw [hzero.fderiv_eq]; simp
      exact hx (by simp [hfd])
    have hdg_comp : HasCompactSupport (fun x => fderiv ℝ g x (e i)) :=
      hcomp.of_isClosed_subset (isClosed_tsupport _) hdg_supp
    have hdf_cont : ContinuousOn (fun x => fderiv ℝ f x (e i)) U := by
      have hfd : ContinuousOn (fderiv ℝ f) U := by
        refine (hf.continuousOn_fderivWithin hU.uniqueDiffOn le_rfl).congr fun x hx => ?_
        exact (fderivWithin_of_isOpen hU hx).symm
      exact hfd.clm_apply continuousOn_const
    have hInt1 : Integrable (fun x => g x * fderiv ℝ f x (e i)) :=
      integrable_mul_of_compact_tsupport hU hg.continuous hcomp hsupp hdf_cont
    have hInt2 : Integrable (fun x => fderiv ℝ g x (e i) * f x) :=
      integrable_mul_of_compact_tsupport hU hdg_cont hdg_comp (hdg_supp.trans hsupp) hf.continuousOn
    rw [← hΦ_mp.integral_comp hΦ_emb (fun x => g x * fderiv ℝ f x (e i)),
        ← hΦ_mp.integral_comp hΦ_emb (fun x => fderiv ℝ g x (e i) * f x)]
    have hInt1' : Integrable (fun p : ℝ × (Fin n → ℝ) => g (Φ p) * fderiv ℝ f (Φ p) (e i))
        (volume.prod volume) := by
      rw [← Measure.volume_eq_prod]
      exact (hΦ_mp.integrable_comp_emb hΦ_emb).2 hInt1
    have hInt2' : Integrable (fun p : ℝ × (Fin n → ℝ) => fderiv ℝ g (Φ p) (e i) * f (Φ p))
        (volume.prod volume) := by
      rw [← Measure.volume_eq_prod]
      exact (hΦ_mp.integrable_comp_emb hΦ_emb).2 hInt2
    rw [Measure.volume_eq_prod, integral_prod_symm _ hInt1', integral_prod_symm _ hInt2', ← integral_neg]
    refine integral_congr_ae (ae_of_all _ fun y => ?_)
    -- Now 1D IBP along the line `t ↦ Φ (t, y)`
    let L : ℝ → Space (n + 1) := fun t => Φ (t, y)
    have hL_cont : Continuous L := hΦ_cont.comp (continuous_id.prodMk continuous_const)
    have hL_deriv : ∀ t, HasDerivAt L (e i) t := fun t => hasDerivAt_piFinSuccAbove_line i y t
    let u : ℝ → ℝ := fun t => g (L t)
    let u' : ℝ → ℝ := fun t => fderiv ℝ g (L t) (e i)
    let v : ℝ → ℝ := fun t => f (L t)
    let v' : ℝ → ℝ := fun t => fderiv ℝ f (L t) (e i)
    have hu_deriv : ∀ t, HasDerivAt u (u' t) t := fun t =>
      (hg.differentiable one_ne_zero (L t)).hasFDerivAt.comp_hasDerivAt t (hL_deriv t)
    have hu_tsupp : tsupport u ⊆ L ⁻¹' tsupport g := tsupport_comp_subset_preimage g hL_cont
    have hu_comp : HasCompactSupport u := by
      have hL_inj : Function.Injective L := fun s t h => by
        have := congr_arg (fun z : Space (n + 1) => z i) h
        simpa [L, Φ, MeasurableEquiv.piFinSuccAbove_symm_apply] using this
      have hL_dist : ∀ t, ‖L t - L 0‖ = |t| := fun t => by
        have h1 : L t = L 0 + t • e i := piFinSuccAbove_symm_line i y t
        rw [h1, add_sub_cancel_left, norm_smul, Real.norm_eq_abs,
          (EuclideanSpace.basisFun (Fin (n + 1)) ℝ).orthonormal.1 i, mul_one]
      have hbd : Bornology.IsBounded (tsupport u) := by
        obtain ⟨R, hR⟩ := hcomp.isBounded.subset_closedBall (L 0)
        rw [Metric.isBounded_iff_subset_closedBall 0]
        refine ⟨R, fun t ht => ?_⟩
        have hLt : L t ∈ Metric.closedBall (L 0) R := hR (hu_tsupp ht)
        rw [Metric.mem_closedBall, dist_eq_norm, hL_dist] at hLt
        simpa [Metric.mem_closedBall, dist_eq_norm, Real.norm_eq_abs] using hLt
      exact Metric.isCompact_of_isClosed_isBounded (isClosed_tsupport u) hbd
    have hv_deriv : ∀ t ∈ tsupport u, HasDerivAt v (v' t) t := fun t ht => by
      have hLtU : L t ∈ U := hsupp (hu_tsupp ht)
      have hdiff : HasFDerivAt f (fderiv ℝ f (L t)) (L t) :=
        (hf.differentiableOn one_ne_zero (L t) hLtU).differentiableAt (hU.mem_nhds hLtU) |>.hasFDerivAt
      exact hdiff.comp_hasDerivAt t (hL_deriv t)
    have hLU_open : IsOpen (L ⁻¹' U) := hU.preimage hL_cont
    have huv_int : Integrable (u * v) := by
      have hcont : Continuous (fun t => u t * v t) :=
        continuous_mul_of_tsupport_subset hLU_open (hg.continuous.comp hL_cont)
          (hu_tsupp.trans (preimage_mono hsupp)) (hf.continuousOn.comp hL_cont.continuousOn (mapsTo_preimage L U))
      exact hcont.integrable_of_hasCompactSupport hu_comp.mul_right
    have huv'_int : Integrable (u * v') := by
      have hcont : Continuous (fun t => u t * v' t) :=
        continuous_mul_of_tsupport_subset hLU_open (hg.continuous.comp hL_cont)
          (hu_tsupp.trans (preimage_mono hsupp)) (hdf_cont.comp hL_cont.continuousOn (mapsTo_preimage L U))
      exact hcont.integrable_of_hasCompactSupport hu_comp.mul_right
    have hu'v_int : Integrable (u' * v) := by
      have hu'_tsupp : tsupport u' ⊆ tsupport u := by
        refine closure_minimal ?_ (isClosed_tsupport u)
        intro t ht
        rw [Function.mem_support] at ht
        by_contra htn
        have hzero : u =ᶠ[𝓝 t] 0 := by
          filter_upwards [(isClosed_tsupport u).isOpen_compl.mem_nhds htn] with s hs
          by_contra hus; exact hs (subset_tsupport u hus)
        have : u' t = 0 := by
          have := (hu_deriv t).deriv
          rw [hzero.deriv_eq] at this
          simpa using this.symm
        exact ht this
      have hcont : Continuous (fun t => u' t * v t) :=
        continuous_mul_of_tsupport_subset hLU_open (hdg_cont.comp hL_cont)
          (hu'_tsupp.trans (hu_tsupp.trans (preimage_mono hsupp)))
          (hf.continuousOn.comp hL_cont.continuousOn (mapsTo_preimage L U))
      have hcs : HasCompactSupport (fun t => u' t * v t) :=
        (HasCompactSupport.of_support_subset_isCompact hu_comp
          ((subset_tsupport u').trans hu'_tsupp)).mul_right
      exact hcont.integrable_of_hasCompactSupport hcs
    exact integral_mul_deriv_eq_deriv_mul_of_integrable
      (fun t _ => hu_deriv t) hv_deriv huv'_int hu'v_int huv_int

/-- First Green's identity for compactly supported `C¹` `w` and `u ∈ C²(U)`:
`∫ ∑ i, ∂_i w * ∂_i u = - ∫ w * Δ u`. -/
lemma integral_fderiv_inner_eq_neg_laplacian {d : ℕ} {U : Set (Space d)} (hU : IsOpen U)
    {w u : Space d → ℝ} (hw : ContDiff ℝ 1 w) (hcomp : HasCompactSupport w)
    (hsupp : tsupport w ⊆ U) (hu : ContDiffOn ℝ 2 u U) :
    ∫ x : Space d,
      (∑ i : Fin d, fderiv ℝ w x (EuclideanSpace.basisFun (Fin d) ℝ i) *
        fderiv ℝ u x (EuclideanSpace.basisFun (Fin d) ℝ i)) =
      - ∫ x : Space d, w x * (Δ u) x := by
  let e := EuclideanSpace.basisFun (Fin d) ℝ
  have hdu_C1 : ∀ i : Fin d, ContDiffOn ℝ 1 (fun x => fderiv ℝ u x (e i)) U := fun i => by
    have hfd : ContDiffOn ℝ 1 (fderiv ℝ u) U := by
      refine (hu.fderivWithin hU.uniqueDiffOn (by norm_num)).congr fun x hx => ?_
      exact (fderivWithin_of_isOpen hU hx).symm
    exact hfd.clm_apply contDiffOn_const
  have hfd_second : ∀ i : Fin d, ∀ x ∈ U,
      fderiv ℝ (fun y => fderiv ℝ u y (e i)) x (e i) = iteratedFDeriv ℝ 2 u x ![e i, e i] := by
    intro i x hx
    have hdiff : DifferentiableAt ℝ (fderiv ℝ u) x :=
      ((hu.fderivWithin hU.uniqueDiffOn (by norm_num)).congr fun y hy =>
        (fderivWithin_of_isOpen hU hy).symm).differentiableOn one_ne_zero x hx |>.differentiableAt (hU.mem_nhds hx)
    have h1 := hdiff.hasFDerivAt.clm_apply (hasFDerivAt_const (e i) x)
    rw [h1.fderiv]
    simp [iteratedFDeriv_two_apply]
  have hdw_cont : ∀ i, Continuous (fun x => fderiv ℝ w x (e i)) := fun i =>
    (hw.continuous_fderiv one_ne_zero).clm_apply continuous_const
  have hdw_supp : ∀ i, tsupport (fun x => fderiv ℝ w x (e i)) ⊆ tsupport w := fun i => by
    refine closure_minimal ?_ (isClosed_tsupport w)
    intro x hx
    rw [Function.mem_support] at hx
    by_contra hxn
    have hzero : w =ᶠ[𝓝 x] 0 := by
      filter_upwards [(isClosed_tsupport w).isOpen_compl.mem_nhds hxn] with y hy
      by_contra hwy; exact hy (subset_tsupport w hwy)
    have : fderiv ℝ w x = 0 := by rw [hzero.fderiv_eq]; simp
    exact hx (by simp [this])
  have hdw_comp : ∀ i, HasCompactSupport (fun x => fderiv ℝ w x (e i)) := fun i =>
    hcomp.of_isClosed_subset (isClosed_tsupport _) (hdw_supp i)
  have hInt_lhs : ∀ i : Fin d, Integrable (fun x => fderiv ℝ w x (e i) * fderiv ℝ u x (e i)) := fun i =>
    integrable_mul_of_compact_tsupport hU (hdw_cont i) (hdw_comp i) ((hdw_supp i).trans hsupp)
      (hdu_C1 i).continuousOn
  have hInt_rhs : ∀ i : Fin d, Integrable (fun x => w x * iteratedFDeriv ℝ 2 u x ![e i, e i]) := fun i => by
    have hcont : ContinuousOn (fun x => iteratedFDeriv ℝ 2 u x ![e i, e i]) U := by
      have h2 : ContinuousOn (iteratedFDeriv ℝ 2 u) U := by
        refine (hu.continuousOn_iteratedFDerivWithin le_rfl hU.uniqueDiffOn).congr fun x hx => ?_
        exact (iteratedFDerivWithin_of_isOpen 2 hU hx).symm
      exact (ContinuousMultilinearMap.apply ℝ (fun _ : Fin 2 => Space d) ℝ ![e i, e i]).continuous.comp_continuousOn h2
    exact integrable_mul_of_compact_tsupport hU hw.continuous hcomp hsupp hcont
  rw [integral_finsetSum _ (fun i _ => hInt_lhs i)]
  have hlap : (fun x => w x * (Δ u) x) = fun x => ∑ i : Fin d, w x * iteratedFDeriv ℝ 2 u x ![e i, e i] := by
    ext x
    rw [InnerProductSpace.laplacian_eq_iteratedFDeriv_orthonormalBasis u e, Finset.mul_sum]
  rw [hlap, integral_finsetSum _ (fun i _ => hInt_rhs i), ← Finset.sum_neg_distrib]
  refine Finset.sum_congr rfl fun i _ => ?_
  have hibp := integral_mul_fderiv_eq_neg_fderiv_mul hU hw hcomp hsupp (hdu_C1 i) i
  have hcongr : (fun x => w x * fderiv ℝ (fun y => fderiv ℝ u y (e i)) x (e i)) =
      (fun x => w x * iteratedFDeriv ℝ 2 u x ![e i, e i]) := by
    ext x
    by_cases hx : x ∈ U
    · rw [hfd_second i x hx]
    · have hwx : w x = 0 := by
        by_contra hne; exact hx (hsupp (subset_tsupport w hne))
      simp [hwx]
  rw [hcongr] at hibp
  linarith

/-- Second Green's identity: if `ψ ∈ C_c²(U)` and `u ∈ C²(U)`, then `∫ u * Δ ψ = ∫ Δ u * ψ`. -/
lemma integral_laplacian_mul_eq {d : ℕ} {U : Set (Space d)} (hU : IsOpen U)
    {ψ u : Space d → ℝ} (hψ : ContDiff ℝ 2 ψ) (hcomp : HasCompactSupport ψ)
    (hsupp : tsupport ψ ⊆ U) (hu : ContDiffOn ℝ 2 u U) :
    ∫ x : Space d, u x * (Δ ψ) x = ∫ x : Space d, (Δ u) x * ψ x := by
  let e := EuclideanSpace.basisFun (Fin d) ℝ
  have h1 := integral_fderiv_inner_eq_neg_laplacian hU (hψ.of_le one_le_two) hcomp hsupp hu
  have h2 : ∫ x : Space d,
      (∑ i : Fin d, fderiv ℝ ψ x (e i) * fderiv ℝ u x (e i)) =
      - ∫ x : Space d, u x * (Δ ψ) x := by
    have hdψ_C1 : ∀ i, ContDiff ℝ 1 (fun x => fderiv ℝ ψ x (e i)) := fun i =>
      (hψ.fderiv_right (by norm_num)).clm_apply contDiff_const
    have hdψ_supp : ∀ i, tsupport (fun x => fderiv ℝ ψ x (e i)) ⊆ tsupport ψ := fun i => by
      refine closure_minimal ?_ (isClosed_tsupport ψ)
      intro x hx
      rw [Function.mem_support] at hx
      by_contra hxn
      have hzero : ψ =ᶠ[𝓝 x] 0 := by
        filter_upwards [(isClosed_tsupport ψ).isOpen_compl.mem_nhds hxn] with y hy
        by_contra hψy; exact hy (subset_tsupport ψ hψy)
      have : fderiv ℝ ψ x = 0 := by rw [hzero.fderiv_eq]; simp
      exact hx (by simp [this])
    have hdψ_comp : ∀ i, HasCompactSupport (fun x => fderiv ℝ ψ x (e i)) := fun i =>
      hcomp.of_isClosed_subset (isClosed_tsupport _) (hdψ_supp i)
    have hfd_second : ∀ i x,
        fderiv ℝ (fun y => fderiv ℝ ψ y (e i)) x (e i) = iteratedFDeriv ℝ 2 ψ x ![e i, e i] := by
      intro i x
      have hdiff : DifferentiableAt ℝ (fderiv ℝ ψ) x :=
        (hψ.fderiv_right (by norm_num)).differentiable one_ne_zero x
      have hclm := hdiff.hasFDerivAt.clm_apply (hasFDerivAt_const (e i) x)
      rw [hclm.fderiv]
      simp [iteratedFDeriv_two_apply]
    have hdu_cont : ∀ i, ContinuousOn (fun x => fderiv ℝ u x (e i)) U := fun i => by
      have hfd : ContinuousOn (fderiv ℝ u) U := by
        refine (hu.continuousOn_fderivWithin hU.uniqueDiffOn (by norm_num)).congr fun x hx => ?_
        exact (fderivWithin_of_isOpen hU hx).symm
      exact hfd.clm_apply continuousOn_const
    have hInt_lhs : ∀ i, Integrable (fun x => fderiv ℝ ψ x (e i) * fderiv ℝ u x (e i)) := fun i =>
      integrable_mul_of_compact_tsupport hU (hdψ_C1 i).continuous (hdψ_comp i)
        ((hdψ_supp i).trans hsupp) (hdu_cont i)
    have hInt_rhs : ∀ i, Integrable (fun x => iteratedFDeriv ℝ 2 ψ x ![e i, e i] * u x) := fun i => by
      have hcont : Continuous (fun x => iteratedFDeriv ℝ 2 ψ x ![e i, e i]) :=
        (ContinuousMultilinearMap.apply ℝ (fun _ : Fin 2 => Space d) ℝ ![e i, e i]).continuous.comp
          (hψ.continuous_iteratedFDeriv le_rfl)
      have hsupp2 : tsupport (fun x => iteratedFDeriv ℝ 2 ψ x ![e i, e i]) ⊆ tsupport ψ := by
        refine closure_minimal ?_ (isClosed_tsupport ψ)
        intro x hx
        rw [Function.mem_support] at hx
        by_contra hxn
        have hzero : ψ =ᶠ[𝓝 x] 0 := by
          filter_upwards [(isClosed_tsupport ψ).isOpen_compl.mem_nhds hxn] with y hy
          by_contra hψy; exact hy (subset_tsupport ψ hψy)
        have hfd : iteratedFDeriv ℝ 2 ψ x = 0 := by
          have h1 : fderiv ℝ ψ =ᶠ[𝓝 x] 0 := by
            filter_upwards [hzero.eventuallyEq_nhds] with y hy
            rw [hy.fderiv_eq]; simp
          have h2 : fderiv ℝ (fderiv ℝ ψ) x = 0 := by
            rw [h1.fderiv_eq]; simp
          ext v
          rw [iteratedFDeriv_two_apply, h2]; simp
        exact hx (by simp [hfd])
      have hcomp2 : HasCompactSupport (fun x => iteratedFDeriv ℝ 2 ψ x ![e i, e i]) :=
        hcomp.of_isClosed_subset (isClosed_tsupport _) hsupp2
      exact integrable_mul_of_compact_tsupport hU hcont hcomp2 (hsupp2.trans hsupp) hu.continuousOn
    rw [integral_finsetSum _ (fun i _ => hInt_lhs i)]
    have hlap : (fun x => u x * (Δ ψ) x) =
        fun x => ∑ i : Fin d, iteratedFDeriv ℝ 2 ψ x ![e i, e i] * u x := by
      ext x
      rw [InnerProductSpace.laplacian_eq_iteratedFDeriv_orthonormalBasis ψ e, Finset.mul_sum]
      refine Finset.sum_congr rfl fun i _ => mul_comm _ _
    rw [hlap, integral_finsetSum _ (fun i _ => hInt_rhs i), ← Finset.sum_neg_distrib]
    refine Finset.sum_congr rfl fun i _ => ?_
    have hibp := integral_mul_fderiv_eq_neg_fderiv_mul hU (hdψ_C1 i) (hdψ_comp i)
      ((hdψ_supp i).trans hsupp) (hu.of_le one_le_two) i
    have hrew : (fun x => fderiv ℝ (fun y => fderiv ℝ ψ y (e i)) x (e i) * u x) =
        (fun x => iteratedFDeriv ℝ 2 ψ x ![e i, e i] * u x) := by
      ext x; rw [hfd_second]
    rw [hrew] at hibp
    exact hibp
  have hcomm : (fun x => ψ x * (Δ u) x) = (fun x => (Δ u) x * ψ x) := by ext x; ring
  rw [hcomm] at h1
  linarith

/-! ### Part 2: Smooth `C¹` truncation `psiDelta` -/

/-- Piecewise quadratic `C¹` approximation of `max(t, 0)` vanishing on `(-∞, δ]`. -/
def psiDelta (δ t : ℝ) : ℝ :=
  if t ≤ δ then 0
  else if t ≤ 2 * δ then (t - δ) ^ 2 / (2 * δ)
  else t - (3 / 2) * δ

def psiDeltaDeriv (δ t : ℝ) : ℝ :=
  if t ≤ δ then 0
  else if t ≤ 2 * δ then (t - δ) / δ
  else 1

lemma psiDelta_eq_zero_of_le {δ t : ℝ} (h : t ≤ δ) : psiDelta δ t = 0 := by
  simp [psiDelta, h]

lemma psiDeltaDeriv_eq_zero_of_le {δ t : ℝ} (h : t ≤ δ) : psiDeltaDeriv δ t = 0 := by
  simp [psiDeltaDeriv, h]

lemma psiDeltaDeriv_eq_one_of_ge {δ t : ℝ} (hδ : 0 < δ) (h : 2 * δ ≤ t) :
    psiDeltaDeriv δ t = 1 := by
  unfold psiDeltaDeriv
  split_ifs with h1 h2
  · linarith
  · have ht : t = 2 * δ := le_antisymm h2 h
    rw [ht]; field_simp; ring
  · rfl

lemma psiDeltaDeriv_nonneg {δ t : ℝ} (hδ : 0 < δ) : 0 ≤ psiDeltaDeriv δ t := by
  unfold psiDeltaDeriv
  split_ifs with h1 h2
  · exact le_rfl
  · exact div_nonneg (by linarith) hδ.le
  · exact zero_le_one

lemma psiDeltaDeriv_le_one {δ t : ℝ} (hδ : 0 < δ) : psiDeltaDeriv δ t ≤ 1 := by
  unfold psiDeltaDeriv
  split_ifs with h1 h2
  · exact zero_le_one
  · rw [div_le_one hδ]; linarith
  · exact le_rfl

lemma psiDelta_nonneg {δ t : ℝ} (hδ : 0 < δ) : 0 ≤ psiDelta δ t := by
  unfold psiDelta
  split_ifs with h1 h2
  · exact le_rfl
  · positivity
  · linarith

lemma psiDelta_le_self {δ t : ℝ} (hδ : 0 < δ) (ht : 0 ≤ t) : psiDelta δ t ≤ t := by
  unfold psiDelta
  split_ifs with h1 h2
  · exact ht
  · rw [div_le_iff₀ (by linarith : (0 : ℝ) < 2 * δ)]
    nlinarith
  · linarith

lemma psiDelta_le_delta_of_le_two_delta {δ t : ℝ} (hδ : 0 < δ) (ht : t ≤ 2 * δ) :
    psiDelta δ t ≤ δ := by
  unfold psiDelta
  split_ifs with h1
  · exact hδ.le
  · rw [div_le_iff₀ (by linarith : (0 : ℝ) < 2 * δ)]
    nlinarith

lemma self_sub_two_delta_le_psiDelta {δ t : ℝ} (hδ : 0 < δ) :
    t - 2 * δ ≤ psiDelta δ t := by
  unfold psiDelta
  split_ifs with h1 h2
  · linarith
  · have : 0 ≤ (t - δ) ^ 2 / (2 * δ) := by positivity
    linarith
  · linarith

lemma continuous_psiDeltaDeriv {δ : ℝ} (hδ : 0 < δ) : Continuous (psiDeltaDeriv δ) := by
  have heq : psiDeltaDeriv δ = fun t => min 1 (max 0 ((t - δ) / δ)) := by
    ext t
    unfold psiDeltaDeriv
    split_ifs with h1 h2
    · have : (t - δ) / δ ≤ 0 := div_nonpos_of_nonpos_of_nonneg (by linarith) hδ.le
      rw [max_eq_left this, min_eq_right zero_le_one]
    · have h0 : 0 ≤ (t - δ) / δ := div_nonneg (by linarith) hδ.le
      have h1' : (t - δ) / δ ≤ 1 := (div_le_one hδ).2 (by linarith)
      rw [max_eq_right h0, min_eq_right h1']
    · have h1' : 1 ≤ (t - δ) / δ := (one_le_div hδ).2 (by linarith)
      rw [max_eq_right (zero_le_one.trans h1'), min_eq_left h1']
  rw [heq]
  fun_prop

lemma hasDerivAt_psiDelta {δ : ℝ} (hδ : 0 < δ) (t : ℝ) :
    HasDerivAt (psiDelta δ) (psiDeltaDeriv δ t) t := by
  rcases lt_trichotomy t δ with hlt | hteq | hgt
  · have hev : psiDelta δ =ᶠ[𝓝 t] fun _ => (0 : ℝ) := by
      filter_upwards [eventually_lt_nhds hlt] with s hs
      exact psiDelta_eq_zero_of_le hs.le
    rw [psiDeltaDeriv_eq_zero_of_le hlt.le]
    exact (hasDerivAt_const t (0 : ℝ)).congr_of_eventuallyEq hev
  · subst hteq
    rw [psiDeltaDeriv_eq_zero_of_le le_rfl]
    rw [hasDerivAt_iff_tendsto_slope_zero]
    have hslope : (fun s : ℝ => s⁻¹ • (psiDelta t (t + s) - psiDelta t t)) =ᶠ[𝓝[≠] 0]
        (fun s : ℝ => if s ≤ 0 then (0 : ℝ) else s / (2 * t)) := by
      filter_upwards [nhdsWithin_le_nhds (Metric.ball_mem_nhds (0 : ℝ) hδ),
          self_mem_nhdsWithin] with s hs hne
      rw [Metric.mem_ball, dist_zero_right, Real.norm_eq_abs] at hs
      have hlt2 : t + s ≤ 2 * t := by linarith [(abs_lt.1 hs).2]
      rw [psiDelta_eq_zero_of_le le_rfl, sub_zero, smul_eq_mul]
      by_cases hs0 : s ≤ 0
      · simp [psiDelta, hs0, show t + s ≤ t by linarith]
      · push Not at hs0
        have hnot : ¬ t + s ≤ t := by linarith
        simp only [psiDelta, hnot, ↓reduceIte, hlt2, hs0.not_ge]
        have hsne : s ≠ 0 := hs0.ne'
        field_simp [hsne, hδ.ne']
        ring
    refine Tendsto.congr' hslope.symm ?_
    have h1 : Tendsto (fun s : ℝ => if s ≤ 0 then (0 : ℝ) else s / (2 * t)) (𝓝 0) (𝓝 0) := by
      rw [Metric.tendsto_nhds_nhds]
      intro ε hε
      refine ⟨ε * (2 * t), by positivity, fun s hs => ?_⟩
      rw [Real.dist_eq, sub_zero] at hs ⊢
      split_ifs with hs0
      · simpa using hε
      · rw [abs_div, abs_of_pos (by linarith : (0 : ℝ) < 2 * t)]
        exact (div_lt_iff₀ (by linarith : (0 : ℝ) < 2 * t)).2 hs
    exact h1.mono_left nhdsWithin_le_nhds
  · rcases lt_trichotomy t (2 * δ) with hlt2 | rfl | hgt2
    · have hev : psiDelta δ =ᶠ[𝓝 t] fun s => (s - δ) ^ 2 / (2 * δ) := by
        filter_upwards [Ioo_mem_nhds hgt hlt2] with s hs
        simp [psiDelta, hs.1.not_ge, hs.2.le]
      have hderiv : HasDerivAt (fun s => (s - δ) ^ 2 / (2 * δ)) ((t - δ) / δ) t := by
        have h1 : HasDerivAt (fun s => (s - δ) ^ 2 / (2 * δ))
            (2 * (t - δ) / (2 * δ)) t := by
          simpa using (((hasDerivAt_id t).sub_const δ).pow 2).div_const (2 * δ)
        have hval_d : 2 * (t - δ) / (2 * δ) = (t - δ) / δ := by
          field_simp [hδ.ne']
        rwa [hval_d] at h1
      have hval : psiDeltaDeriv δ t = (t - δ) / δ := by
        simp [psiDeltaDeriv, hgt.not_ge, hlt2.le]
      rw [hval]
      exact hderiv.congr_of_eventuallyEq hev
    · rw [psiDeltaDeriv_eq_one_of_ge hδ le_rfl]
      rw [hasDerivAt_iff_tendsto_slope_zero]
      have hval2 : psiDelta δ (2 * δ) = δ / 2 := by
        unfold psiDelta
        have hnot : ¬ 2 * δ ≤ δ := by linarith
        simp only [hnot, ↓reduceIte, le_rfl]
        field_simp [hδ.ne']
        ring
      have hslope : (fun s : ℝ => s⁻¹ • (psiDelta δ (2 * δ + s) - psiDelta δ (2 * δ))) =ᶠ[𝓝[≠] 0]
          (fun s : ℝ => if s ≤ 0 then 1 + s / (2 * δ) else 1) := by
        filter_upwards [nhdsWithin_le_nhds (Metric.ball_mem_nhds (0 : ℝ) hδ),
            self_mem_nhdsWithin] with s hs hne
        rw [Metric.mem_ball, dist_zero_right, Real.norm_eq_abs] at hs
        have hgt1 : δ < 2 * δ + s := by linarith [(abs_lt.1 hs).1]
        rw [hval2, smul_eq_mul]
        by_cases hs0 : s ≤ 0
        · have hle2 : 2 * δ + s ≤ 2 * δ := by linarith
          simp only [psiDelta, hgt1.not_ge, ↓reduceIte, hle2, hs0]
          have hsne : s ≠ 0 := hne
          field_simp [hsne, hδ.ne']
          ring
        · push Not at hs0
          have hnot2 : ¬ 2 * δ + s ≤ 2 * δ := by linarith
          simp only [psiDelta, hgt1.not_ge, ↓reduceIte, hnot2, hs0.not_ge]
          have hsne : s ≠ 0 := hs0.ne'
          field_simp [hsne]
          ring
      refine Tendsto.congr' hslope.symm ?_
      have h1 : Tendsto (fun s : ℝ => if s ≤ 0 then 1 + s / (2 * δ) else 1) (𝓝 0) (𝓝 1) := by
        rw [Metric.tendsto_nhds_nhds]
        intro ε hε
        refine ⟨ε * (2 * δ), by positivity, fun s hs => ?_⟩
        rw [Real.dist_eq, sub_zero] at hs
        rw [Real.dist_eq]
        split_ifs with hs0
        · rw [show 1 + s / (2 * δ) - 1 = s / (2 * δ) by ring, abs_div,
            abs_of_pos (by linarith : (0 : ℝ) < 2 * δ)]
          exact (div_lt_iff₀ (by linarith : (0 : ℝ) < 2 * δ)).2 hs
        · simpa using hε
      exact h1.mono_left nhdsWithin_le_nhds
    · have hev : psiDelta δ =ᶠ[𝓝 t] fun s => s - (3 / 2) * δ := by
        filter_upwards [eventually_gt_nhds hgt2] with s hs
        simp [psiDelta, show ¬ s ≤ δ by linarith, hs.not_ge]
      rw [psiDeltaDeriv_eq_one_of_ge hδ hgt2.le]
      exact ((hasDerivAt_id t).sub_const ((3 / 2) * δ)).congr_of_eventuallyEq hev

lemma contDiff_psiDelta {δ : ℝ} (hδ : 0 < δ) : ContDiff ℝ 1 (psiDelta δ) := by
  rw [contDiff_one_iff_deriv]
  refine ⟨fun t => (hasDerivAt_psiDelta hδ t).differentiableAt, ?_⟩
  have heq : deriv (psiDelta δ) = psiDeltaDeriv δ := by
    ext t; exact (hasDerivAt_psiDelta hδ t).deriv
  rw [heq]
  exact continuous_psiDeltaDeriv hδ

/-! ### Part 3: Sobolev volume lower bound for nodal domains (`3 ≤ d`) -/

/-- The Sobolev constant appearing in the nodal domain volume lower bound `|D| ≥ nodalVolConst d * h^d`. -/
def nodalVolConst (d : ℕ) : ℝ :=
  (max (SNormLESNormFDerivOfEqConst ℝ (volume : Measure (Space d)) 2 : ℝ) 1) ^ (-(d : ℝ))

lemma nodalVolConst_pos {d : ℕ} : 0 < nodalVolConst d := by
  unfold nodalVolConst
  exact Real.rpow_pos_of_pos (lt_of_lt_of_le zero_lt_one (le_max_right _ _)) _

/-- Key technical lemma: for a smooth truncation `w = D.indicator (psiDelta δ ∘ u)` supported inside
an open set `D` where `u` is `C¹` and `u = 0` on `frontier D`, `w` is `C¹` everywhere on `Space d`
and its `fderiv` equals `D.indicator (fun x => psiDeltaDeriv δ (u x) • fderiv ℝ u x)`. -/
private lemma contDiff_indicator_psiDelta {d : ℕ} {U D : Set (Space d)}
    (hD_open : IsOpen D) (hDU : D ⊆ U) {u : Field d} (hu : ContDiffOn ℝ 2 (u : Space d → ℝ) U)
    (hbdry : ∀ x ∈ frontier D, u x = 0) {δ : ℝ} (hδ : 0 < δ) :
    let w : Space d → ℝ := D.indicator (fun x => psiDelta δ (u x))
    ContDiff ℝ 1 w ∧
    (∀ x, fderiv ℝ w x =
      if x ∈ D then psiDeltaDeriv δ (u x) • fderiv ℝ (u : Space d → ℝ) x else 0) ∧
    (tsupport w ⊆ D) := by
  intro w
  have hw_eq_zero_near_bdry : ∀ x ∉ D, w =ᶠ[𝓝 x] 0 := by
    intro x hx
    by_cases hxcl : x ∈ closure D
    · have hxfr : x ∈ frontier D := ⟨hxcl, by rwa [hD_open.interior_eq]⟩
      have hux : u x = 0 := hbdry x hxfr
      have hopen : IsOpen {y : Space d | u y < δ} := isOpen_lt u.continuous continuous_const
      filter_upwards [hopen.mem_nhds (by simpa [hux] using hδ)] with y hy
      by_cases hyD : y ∈ D
      · simp [w, hyD, psiDelta_eq_zero_of_le hy.le]
      · simp [w, hyD]
    · filter_upwards [isClosed_closure.isOpen_compl.mem_nhds hxcl] with y hy
      have hyD : y ∉ D := fun h => hy (subset_closure h)
      simp [w, hyD]
  have htsupp : tsupport w ⊆ D := by
    intro x hx
    by_contra hxD
    have h0 := hw_eq_zero_near_bdry x hxD
    obtain ⟨V, hV_sub, hV_open, hxV⟩ := mem_nhds_iff.1 h0
    have hmeet : (V ∩ Function.support w).Nonempty :=
      mem_closure_iff.1 hx V hV_open hxV
    obtain ⟨y, hyV, hyS⟩ := hmeet
    exact hyS (hV_sub hyV)
  have hu_C1 : ContDiffOn ℝ 1 (u : Space d → ℝ) D := (hu.of_le one_le_two).mono hDU
  have hfd_w : ∀ x, HasFDerivAt w
      (if x ∈ D then psiDeltaDeriv δ (u x) • fderiv ℝ (u : Space d → ℝ) x else 0) x := by
    intro x
    by_cases hxD : x ∈ D
    · have hev : w =ᶠ[𝓝 x] fun y => psiDelta δ (u y) := by
        filter_upwards [hD_open.mem_nhds hxD] with y hy
        simp [w, hy]
      have hu_diff : HasFDerivAt (u : Space d → ℝ) (fderiv ℝ (u : Space d → ℝ) x) x :=
        ((hu_C1.differentiableOn one_ne_zero x hxD).differentiableAt (hD_open.mem_nhds hxD)).hasFDerivAt
      have hcomp := (hasDerivAt_psiDelta hδ (u x)).comp_hasFDerivAt x hu_diff
      simp only [hxD, ↓reduceIte]
      exact hcomp.congr_of_eventuallyEq hev
    · simp only [hxD, ↓reduceIte]
      exact (hasFDerivAt_const (0 : ℝ) x).congr_of_eventuallyEq (hw_eq_zero_near_bdry x hxD)
  have hC1 : ContDiff ℝ 1 w := by
    rw [contDiff_one_iff_fderiv]
    refine ⟨fun x => (hfd_w x).differentiableAt, ?_⟩
    have heq : fderiv ℝ w =
        fun x => if x ∈ D then psiDeltaDeriv δ (u x) • fderiv ℝ (u : Space d → ℝ) x else 0 :=
      funext fun x => (hfd_w x).fderiv
    rw [heq, continuous_iff_continuousAt]
    intro x
    by_cases hxD : x ∈ D
    · have hcont_u : ContinuousAt (fderiv ℝ (u : Space d → ℝ)) x := by
        have hcontOn : ContinuousOn (fderiv ℝ (u : Space d → ℝ)) D := by
          refine (hu_C1.continuousOn_fderivWithin hD_open.uniqueDiffOn le_rfl).congr
            fun y hy => (fderivWithin_of_isOpen hD_open hy).symm
        exact hcontOn.continuousAt (hD_open.mem_nhds hxD)
      have hcont_d : ContinuousAt (fun y => psiDeltaDeriv δ (u y)) x :=
        (continuous_psiDeltaDeriv hδ).continuousAt.comp u.continuous.continuousAt
      refine (hcont_d.smul hcont_u).congr ?_
      filter_upwards [hD_open.mem_nhds hxD] with y hy
      simp [hy]
    · have h0 := hw_eq_zero_near_bdry x hxD
      have hfd0 : fderiv ℝ w =ᶠ[𝓝 x] 0 := by
        filter_upwards [h0.eventuallyEq_nhds] with y hy
        rw [hy.fderiv_eq]; simp
      have hfd0' : (fun y => if y ∈ D then psiDeltaDeriv δ (u y) • fderiv ℝ (u : Space d → ℝ) y else 0)
          =ᶠ[𝓝 x] 0 := by
        rw [← heq]; exact hfd0
      exact continuousAt_const.congr hfd0'.symm
  refine ⟨hC1, fun x => (hfd_w x).fderiv, htsupp⟩

/-- Helper connecting `eLpNorm (·) 2 volume` squared to the Bochner integral of the square. -/
private lemma sq_toReal_eLpNorm_two_eq_integral {d : ℕ} {F : Type*} [NormedAddCommGroup F]
    {g : Space d → F} (hg_cont : Continuous g) (hg_comp : HasCompactSupport g) :
    (eLpNorm g 2 (volume : Measure (Space d))).toReal ^ 2 = ∫ x : Space d, ‖g x‖ ^ 2 := by
  have h2ne0 : ((2 : ℝ≥0) : ℝ≥0) ≠ 0 := by norm_num
  have h2eq : eLpNorm g 2 (volume : Measure (Space d)) =
      (∫⁻ x : Space d, ‖g x‖ₑ ^ (2 : ℝ)) ^ (1 / (2 : ℝ)) := by
    simpa using eLpNorm_nnreal_eq_lintegral (μ := (volume : Measure (Space d))) (p := 2) h2ne0
      hg_cont.aestronglyMeasurable
  rw [h2eq]
  have hint : Integrable (fun x => ‖g x‖ ^ 2) := by
    have hcont : Continuous (fun x => ‖g x‖ ^ 2) := hg_cont.norm.pow 2
    have hcs : HasCompactSupport (fun x => ‖g x‖ ^ 2) :=
      hg_comp.comp_left (g := fun y : F => ‖y‖ ^ 2) (by simp)
    exact hcont.integrable_of_hasCompactSupport hcs
  have hle : ∫⁻ x : Space d, ‖g x‖ₑ ^ (2 : ℝ) = ENNReal.ofReal (∫ x : Space d, ‖g x‖ ^ 2) := by
    rw [ofReal_integral_eq_lintegral_ofReal hint (ae_of_all _ fun x => sq_nonneg _)]
    refine lintegral_congr fun x => ?_
    rw [ENNReal.rpow_two, ← ofReal_norm, ← ENNReal.ofReal_pow (norm_nonneg _)]
  rw [hle, ← ENNReal.toReal_rpow, ENNReal.toReal_ofReal (integral_nonneg fun x => sq_nonneg _)]
  rw [← Real.rpow_natCast, ← Real.rpow_mul (integral_nonneg fun x => sq_nonneg _)]
  norm_num

/-- Helper: Sobolev L²-to-L² inequality for compactly supported `C¹` functions `w` supported in a
bounded set `S` in dimension `d ≥ 3`:
`∫ w^2 ≤ (max C_Sob 1)^2 * (volume.real S)^(2/d) * ∫ ‖fderiv w‖^2`. -/
private lemma sobolev_l2_sq_le {d : ℕ} (hd : 3 ≤ d) {w : Space d → ℝ} {S : Set (Space d)}
    (hw : ContDiff ℝ 1 w) (hsupp : w.support ⊆ S) (hS : Bornology.IsBounded S) :
    ∫ x : Space d, w x ^ 2 ≤
      (max (SNormLESNormFDerivOfEqConst ℝ (volume : Measure (Space d)) 2 : ℝ) 1) ^ 2 *
      (volume.real S) ^ ((2 : ℝ) / (d : ℝ)) *
      ∫ x : Space d, ‖fderiv ℝ w x‖ ^ 2 := by
  have hfinrank : Module.finrank ℝ (Space d) = d := finrank_euclideanSpace_fin
  have h2lt : (2 : ℝ≥0) < Module.finrank ℝ (Space d) := by
    rw [hfinrank]; exact_mod_cast (show 2 < d by omega)
  have hsob := eLpNorm_le_eLpNorm_fderiv (volume : Measure (Space d)) hw hsupp
    (p := 2) (by norm_num) h2lt hS
  have hcomp_w : HasCompactSupport w :=
    HasCompactSupport.of_support_subset_isCompact hS.isCompact_closure (hsupp.trans subset_closure)
  have hcomp_dw : HasCompactSupport (fderiv ℝ w) := hcomp_w.fderiv ℝ
  have hmem_w : MemLp w 2 (volume : Measure (Space d)) :=
    hw.continuous.memLp_of_hasCompactSupport hcomp_w
  have hmem_dw : MemLp (fderiv ℝ w) 2 (volume : Measure (Space d)) :=
    (hw.continuous_fderiv one_ne_zero).memLp_of_hasCompactSupport hcomp_dw
  have htoReal : (eLpNorm w 2 volume).toReal ≤
      (eLpNormLESNormFDerivOfLeConst ℝ (volume : Measure (Space d)) S 2 2 : ℝ) *
      (eLpNorm (fderiv ℝ w) 2 volume).toReal := by
    have := ENNReal.toReal_mono (ENNReal.mul_ne_top ENNReal.coe_ne_top hmem_dw.eLpNorm_ne_top) hsob
    simpa [ENNReal.toReal_mul] using this
  have hconst_eq : (eLpNormLESNormFDerivOfLeConst ℝ (volume : Measure (Space d)) S 2 2 : ℝ) =
      (volume.real S) ^ ((1 : ℝ) / (d : ℝ)) *
      (SNormLESNormFDerivOfEqConst ℝ (volume : Measure (Space d)) 2 : ℝ) := by
    rw [eLpNormLESNormFDerivOfLeConst]
    simp only [NNReal.coe_mul, NNReal.coe_rpow]
    congr 1
    rw [Measure.real]
    change (volume S).toReal ^ _ = (volume S).toReal ^ _
    congr 1
    have hd_nat : 0 < d := by omega
    have hd_pos : (0 : ℝ) < d := Nat.cast_pos.2 hd_nat
    have hsub : (2 : ℝ≥0)⁻¹ - ((Module.finrank ℝ (Space d) : ℝ≥0))⁻¹ =
        ((1 / 2 - 1 / (d : ℝ) : ℝ).toNNReal) := by
      rw [hfinrank]
      ext
      rw [NNReal.coe_sub (by
        rw [inv_le_inv₀ (by exact_mod_cast hd_nat) (by norm_num)]
        exact_mod_cast (show 2 ≤ d by omega))]
      rw [Real.coe_toNNReal _ (by
        have : (2 : ℝ) ≤ d := by exact_mod_cast (show 2 ≤ d by omega)
        have : (1 : ℝ) / d ≤ 1 / 2 := one_div_le_one_div_of_le (by norm_num) this
        linarith)]
      simp [one_div]
    have hp'_inv : (1 : ℝ) / (((2 : ℝ≥0)⁻¹ - (Module.finrank ℝ (Space d) : ℝ≥0)⁻¹)⁻¹ : ℝ≥0) =
        1 / 2 - 1 / (d : ℝ) := by
      rw [one_div, ← NNReal.coe_inv, inv_inv, hsub, Real.coe_toNNReal _ (by
        have : (2 : ℝ) ≤ d := by exact_mod_cast (show 2 ≤ d by omega)
        have : (1 : ℝ) / d ≤ 1 / 2 := one_div_le_one_div_of_le (by norm_num) this
        linarith)]
    rw [NNReal.coe_ofNat, hp'_inv]
    ring
  have hsq := mul_self_le_mul_self ENNReal.toReal_nonneg htoReal
  simp only [← sq] at hsq
  rw [sq_toReal_eLpNorm_two_eq_integral hw.continuous hcomp_w, mul_pow,
      sq_toReal_eLpNorm_two_eq_integral (hw.continuous_fderiv one_ne_zero) hcomp_dw] at hsq
  have hnorm_sq : (fun x : Space d => ‖w x‖ ^ 2) = (fun x => w x ^ 2) := by
    ext x; simp [Real.norm_eq_abs]
  rw [hnorm_sq] at hsq
  calc ∫ x : Space d, w x ^ 2
      ≤ (eLpNormLESNormFDerivOfLeConst ℝ (volume : Measure (Space d)) S 2 2 : ℝ) ^ 2 *
        ∫ x : Space d, ‖fderiv ℝ w x‖ ^ 2 := hsq
    _ = (SNormLESNormFDerivOfEqConst ℝ (volume : Measure (Space d)) 2 : ℝ) ^ 2 *
        (volume.real S) ^ ((2 : ℝ) / (d : ℝ)) *
        ∫ x : Space d, ‖fderiv ℝ w x‖ ^ 2 := by
        have hpow_eq : ((volume.real S) ^ ((1 : ℝ) / (d : ℝ))) ^ 2 =
            (volume.real S) ^ ((2 : ℝ) / (d : ℝ)) := by
          rw [← Real.rpow_natCast ((volume.real S) ^ _),
            ← Real.rpow_mul (show 0 ≤ volume.real S from ENNReal.toReal_nonneg)]
          congr 1; push_cast; ring
        rw [hconst_eq, mul_pow, hpow_eq]; ring
    _ ≤ (max (SNormLESNormFDerivOfEqConst ℝ (volume : Measure (Space d)) 2 : ℝ) 1) ^ 2 *
        (volume.real S) ^ ((2 : ℝ) / (d : ℝ)) *
        ∫ x : Space d, ‖fderiv ℝ w x‖ ^ 2 := by
        have hInt_nn : 0 ≤ ∫ x : Space d, ‖fderiv ℝ w x‖ ^ 2 :=
          integral_nonneg fun x => sq_nonneg _
        have hvol_nn : 0 ≤ (volume.real S) ^ ((2 : ℝ) / (d : ℝ)) :=
          Real.rpow_nonneg ENNReal.toReal_nonneg _
        have hC_le : (SNormLESNormFDerivOfEqConst ℝ (volume : Measure (Space d)) 2 : ℝ) ^ 2 ≤
            (max (SNormLESNormFDerivOfEqConst ℝ (volume : Measure (Space d)) 2 : ℝ) 1) ^ 2 := by
          gcongr
          exact le_max_left _ _
        gcongr

lemma constant_sign_of_isConnected_ne_zero {d : ℕ} {D : Set (Space d)}
    (hD_conn : IsConnected D) {u : Field d} (hne : ∀ x ∈ D, u x ≠ 0) :
    (∀ x ∈ D, 0 < u x) ∨ (∀ x ∈ D, u x < 0) := by
  obtain ⟨x₀, hx₀⟩ := hD_conn.nonempty
  have hord : Set.OrdConnected (u '' D) :=
    (hD_conn.image u u.continuous.continuousOn).isPreconnected.ordConnected
  rcases (hne x₀ hx₀).lt_or_gt with hlt | hgt
  · right
    intro x hx
    by_contra hge
    push Not at hge
    have hpos : 0 < u x := lt_of_le_of_ne hge (hne x hx).symm
    obtain ⟨y, hyD, huy⟩ := hord.out ⟨x₀, hx₀, rfl⟩ ⟨x, hx, rfl⟩ ⟨hlt.le, hpos.le⟩
    exact hne y hyD huy
  · left
    intro x hx
    by_contra hle
    push Not at hle
    have hneg : u x < 0 := lt_of_le_of_ne hle (hne x hx)
    obtain ⟨y, hyD, huy⟩ := hord.out ⟨x, hx, rfl⟩ ⟨x₀, hx₀, rfl⟩ ⟨hneg.le, hgt.le⟩
    exact hne y hyD huy

lemma laplacian_neg_apply {d : ℕ} (f : Space d → ℝ) (x : Space d) :
    Δ (fun y : Space d => -f y) x = -(Δ f) x := by
  simp only [InnerProductSpace.laplacian_eq_iteratedFDeriv_stdOrthonormalBasis]
  rw [← Finset.sum_neg_distrib]
  refine Finset.sum_congr rfl fun i _ => ?_
  change iteratedFDeriv ℝ 2 (-f) x _ = _
  rw [iteratedFDeriv_neg_apply]
  simp

/-- **Sobolev volume lower bound for nodal domains in dimension `d ≥ 3`**:
Any bounded open connected nonempty set `D ⊆ U` on which `u` solves `-h² Δu = u`, `u ≠ 0` on `D`,
and `u = 0` on `∂D` satisfies `volume D ≥ nodalVolConst d * h^d`. -/
theorem volume_nodalDomain_ge {d : ℕ} (hd : 3 ≤ d) {U D : Set (Space d)}
    (hU : IsOpen U) (hD_open : IsOpen D) (hD_conn : IsConnected D)
    (hD_bdd : Bornology.IsBounded D) (hDU : D ⊆ U)
    {h : ℝ} (hh : 0 < h) {u : Field d} (hu : ContDiffOn ℝ 2 (u : Space d → ℝ) U)
    (heig : ∀ x ∈ U, -(h ^ 2) * (Δ (u : Space d → ℝ)) x = u x)
    (hne : ∀ x ∈ D, u x ≠ 0) (hbdry : ∀ x ∈ frontier D, u x = 0) :
    ENNReal.ofReal (nodalVolConst d * h ^ d) ≤ volume D := by
  have hsign := constant_sign_of_isConnected_ne_zero hD_conn hne
  suffices hpos_case : ∀ (v : Field d), ContDiffOn ℝ 2 (v : Space d → ℝ) U →
      (∀ x ∈ U, -(h ^ 2) * (Δ (v : Space d → ℝ)) x = v x) →
      (∀ x ∈ D, 0 < v x) → (∀ x ∈ frontier D, v x = 0) →
      ENNReal.ofReal (nodalVolConst d * h ^ d) ≤ volume D by
    rcases hsign with hpos | hneg
    · exact hpos_case u hu heig hpos hbdry
    · refine hpos_case (-u) hu.neg ?_ (fun x hx => by simpa using hneg x hx)
        (fun x hx => by simpa using hbdry x hx)
      intro x hx
      change -(h ^ 2) * (Δ (fun y : Space d => -u y)) x = -u x
      rw [laplacian_neg_apply, mul_neg, ← neg_mul]
      linarith [heig x hx]
  intro v hv hv_eig hv_pos hv_bdry
  let C : ℝ := max (SNormLESNormFDerivOfEqConst ℝ (volume : Measure (Space d)) 2 : ℝ) 1
  have hC_pos : 0 < C := lt_of_lt_of_le zero_lt_one (le_max_right _ _)
  -- First show `0 < ∫ x in D, v x ^ 2` and `IntegrableOn (fun x => v x ^ 2) D`.
  have hv_intOn : IntegrableOn (fun x => v x ^ 2) D := by
    have hcont : ContinuousOn (fun x => v x ^ 2) (closure D) :=
      (v.continuous.pow 2).continuousOn
    exact (hcont.integrableOn_compact hD_bdd.isCompact_closure).mono_set subset_closure
  have hv_int_pos : 0 < ∫ x in D, v x ^ 2 := by
    obtain ⟨x₀, hx₀⟩ := hD_conn.nonempty
    obtain ⟨r, hr_pos, hr_sub⟩ := Metric.isOpen_iff.1 hD_open x₀ hx₀
    have hcont_at : ContinuousAt (fun x => v x ^ 2) x₀ := (v.continuous.pow 2).continuousAt
    have hpos0 : 0 < v x₀ ^ 2 := sq_pos_of_pos (hv_pos x₀ hx₀)
    obtain ⟨r', hr'_pos, hr'_sub⟩ := Metric.isOpen_iff.1
      (isOpen_lt continuous_const (v.continuous.pow 2)) x₀ (show v x₀ ^ 2 / 2 < v x₀ ^ 2 by linarith)
    let ρ := min r r'
    have hρ_pos : 0 < ρ := lt_min hr_pos hr'_pos
    have hball_sub : Metric.ball x₀ ρ ⊆ D := (Metric.ball_subset_ball (min_le_left _ _)).trans hr_sub
    have hball_lb : ∀ x ∈ Metric.ball x₀ ρ, v x₀ ^ 2 / 2 ≤ v x ^ 2 := fun x hx =>
      le_of_lt (hr'_sub (Metric.ball_subset_ball (min_le_right _ _) hx))
    have h1 : (v x₀ ^ 2 / 2) * volume.real (Metric.ball x₀ ρ) ≤ ∫ x in Metric.ball x₀ ρ, v x ^ 2 := by
      calc (v x₀ ^ 2 / 2) * volume.real (Metric.ball x₀ ρ)
          = ∫ _ in Metric.ball x₀ ρ, (v x₀ ^ 2 / 2) := by
            rw [setIntegral_const, smul_eq_mul, mul_comm]
        _ ≤ ∫ x in Metric.ball x₀ ρ, v x ^ 2 :=
            setIntegral_mono_on (integrableOn_const (by exact measure_ball_lt_top.ne))
              (hv_intOn.mono_set hball_sub) measurableSet_ball hball_lb
    have h2 : ∫ x in Metric.ball x₀ ρ, v x ^ 2 ≤ ∫ x in D, v x ^ 2 :=
      setIntegral_mono_set hv_intOn (ae_of_all _ fun x => sq_nonneg _) hball_sub.eventuallySubset
    have hvol_pos : 0 < volume.real (Metric.ball x₀ ρ) := by
      rw [Measure.real]
      exact ENNReal.toReal_pos (Metric.measure_ball_pos volume x₀ hρ_pos).ne'
        measure_ball_lt_top.ne
    exact lt_of_lt_of_le (by positivity) (h1.trans h2)
  -- For every `δ > 0`, establish `∫_D (psiDelta δ ∘ v)^2 ≤ C^2 * (volume.real D)^(2/d) * h^(-2) * ∫_D v^2`.
  have hstep : ∀ δ > 0, ∫ x in D, psiDelta δ (v x) ^ 2 ≤
      C ^ 2 * (volume.real D) ^ ((2 : ℝ) / (d : ℝ)) * h⁻¹ ^ 2 * ∫ x in D, v x ^ 2 := by
    intro δ hδ
    let w : Space d → ℝ := D.indicator (fun x => psiDelta δ (v x))
    obtain ⟨hw_C1, hw_fderiv, hw_tsupp⟩ := contDiff_indicator_psiDelta hD_open hDU hv hv_bdry hδ
    have hw_supp : w.support ⊆ D := (subset_tsupport w).trans hw_tsupp
    have hw_comp : HasCompactSupport w :=
      HasCompactSupport.of_support_subset_isCompact hD_bdd.isCompact_closure
        (hw_supp.trans subset_closure)
    have hsob := sobolev_l2_sq_le hd hw_C1 hw_supp hD_bdd
    have hnorm_le_inner : ∀ x : Space d,
        ‖fderiv ℝ w x‖ ^ 2 ≤
          ∑ i : Fin d, fderiv ℝ w x (EuclideanSpace.basisFun (Fin d) ℝ i) *
            fderiv ℝ (v : Space d → ℝ) x (EuclideanSpace.basisFun (Fin d) ℝ i) := by
      intro x
      rw [norm_clm_sq_eq_sum]
      refine Finset.sum_le_sum fun i _ => ?_
      rw [hw_fderiv x]
      split_ifs with hxD
      · simp only [smul_apply, smul_eq_mul]
        have h0 : 0 ≤ psiDeltaDeriv δ (v x) := psiDeltaDeriv_nonneg hδ
        have h1 : psiDeltaDeriv δ (v x) ≤ 1 := psiDeltaDeriv_le_one hδ
        have hsq : psiDeltaDeriv δ (v x) ^ 2 ≤ psiDeltaDeriv δ (v x) := by nlinarith
        calc (psiDeltaDeriv δ (v x) * fderiv ℝ (v : Space d → ℝ) x
                (EuclideanSpace.basisFun (Fin d) ℝ i)) ^ 2
            = psiDeltaDeriv δ (v x) ^ 2 *
                (fderiv ℝ (v : Space d → ℝ) x (EuclideanSpace.basisFun (Fin d) ℝ i)) ^ 2 := by ring
          _ ≤ psiDeltaDeriv δ (v x) *
                (fderiv ℝ (v : Space d → ℝ) x (EuclideanSpace.basisFun (Fin d) ℝ i)) ^ 2 := by
              gcongr
          _ = psiDeltaDeriv δ (v x) * fderiv ℝ (v : Space d → ℝ) x
                (EuclideanSpace.basisFun (Fin d) ℝ i) *
                fderiv ℝ (v : Space d → ℝ) x (EuclideanSpace.basisFun (Fin d) ℝ i) := by ring
      · simp
    have hInt_dw2 : Integrable (fun x : Space d => ‖fderiv ℝ w x‖ ^ 2) := by
      have hcs : HasCompactSupport (fun x : Space d => ‖fderiv ℝ w x‖ ^ 2) := by
        refine HasCompactSupport.of_support_subset_isCompact hD_bdd.isCompact_closure ?_
        intro x hx
        rw [Function.mem_support] at hx
        by_contra hxcl
        have hxD : x ∉ D := fun h => hxcl (subset_closure h)
        exact hx (by rw [hw_fderiv x]; simp [hxD])
      exact ((hw_C1.continuous_fderiv one_ne_zero).norm.pow 2).integrable_of_hasCompactSupport hcs
    have hInt_inner : Integrable (fun x : Space d =>
        ∑ i : Fin d, fderiv ℝ w x (EuclideanSpace.basisFun (Fin d) ℝ i) *
          fderiv ℝ (v : Space d → ℝ) x (EuclideanSpace.basisFun (Fin d) ℝ i)) := by
      refine integrable_finsetSum _ fun i _ => ?_
      have hdw_cont : Continuous (fun x => fderiv ℝ w x (EuclideanSpace.basisFun (Fin d) ℝ i)) :=
        (hw_C1.continuous_fderiv one_ne_zero).clm_apply continuous_const
      have hdw_supp : tsupport (fun x => fderiv ℝ w x (EuclideanSpace.basisFun (Fin d) ℝ i)) ⊆ tsupport w := by
        refine closure_minimal ?_ (isClosed_tsupport w)
        intro x hx
        rw [Function.mem_support] at hx
        by_contra hxn
        have hzero : w =ᶠ[𝓝 x] 0 := by
          filter_upwards [(isClosed_tsupport w).isOpen_compl.mem_nhds hxn] with y hy
          by_contra hwy; exact hy (subset_tsupport w hwy)
        have : fderiv ℝ w x = 0 := by rw [hzero.fderiv_eq]; simp
        exact hx (by simp [this])
      have hdw_comp : HasCompactSupport (fun x => fderiv ℝ w x (EuclideanSpace.basisFun (Fin d) ℝ i)) :=
        hw_comp.of_isClosed_subset (isClosed_tsupport _) hdw_supp
      have hdv_cont : ContinuousOn (fun x => fderiv ℝ (v : Space d → ℝ) x
          (EuclideanSpace.basisFun (Fin d) ℝ i)) U := by
        have hfd : ContinuousOn (fderiv ℝ (v : Space d → ℝ)) U := by
          refine (hv.continuousOn_fderivWithin hU.uniqueDiffOn (by norm_num)).congr fun x hx => ?_
          exact (fderivWithin_of_isOpen hU hx).symm
        exact hfd.clm_apply continuousOn_const
      exact integrable_mul_of_compact_tsupport hU hdw_cont hdw_comp
        (hdw_supp.trans (hw_tsupp.trans hDU)) hdv_cont
    have hibp := integral_fderiv_inner_eq_neg_laplacian hU hw_C1 hw_comp (hw_tsupp.trans hDU) hv
    have hgrad_bound : ∫ x : Space d, ‖fderiv ℝ w x‖ ^ 2 ≤ h⁻¹ ^ 2 * ∫ x in D, v x ^ 2 := by
      calc ∫ x : Space d, ‖fderiv ℝ w x‖ ^ 2
          ≤ ∫ x : Space d, ∑ i : Fin d, fderiv ℝ w x (EuclideanSpace.basisFun (Fin d) ℝ i) *
              fderiv ℝ (v : Space d → ℝ) x (EuclideanSpace.basisFun (Fin d) ℝ i) :=
            integral_mono hInt_dw2 hInt_inner hnorm_le_inner
        _ = - ∫ x : Space d, w x * (Δ (v : Space d → ℝ)) x := hibp
        _ = ∫ x : Space d, w x * (-(Δ (v : Space d → ℝ)) x) := by
            rw [← integral_neg]; congr 1; ext x; ring
        _ = ∫ x : Space d, D.indicator (fun y => psiDelta δ (v y) * (h⁻¹ ^ 2 * v y)) x := by
            congr 1; ext x
            by_cases hxD : x ∈ D
            · have heigx := hv_eig x (hDU hxD)
              have hlap : -(Δ (v : Space d → ℝ)) x = h⁻¹ ^ 2 * v x := by
                have hh2 : h ^ 2 ≠ 0 := pow_ne_zero 2 hh.ne'
                field_simp [hh.ne']
                linarith
              simp [w, hxD, hlap]
            · simp [w, hxD]
        _ = ∫ x in D, psiDelta δ (v x) * (h⁻¹ ^ 2 * v x) :=
            integral_indicator hD_open.measurableSet
        _ ≤ ∫ x in D, h⁻¹ ^ 2 * v x ^ 2 := by
            refine setIntegral_mono_on ?_ (hv_intOn.const_mul _) hD_open.measurableSet fun x hxD => ?_
            · have hcont : ContinuousOn (fun y => psiDelta δ (v y) * (h⁻¹ ^ 2 * v y)) (closure D) :=
                (((contDiff_psiDelta hδ).continuous.comp v.continuous).mul
                  (continuous_const.mul v.continuous)).continuousOn
              exact (hcont.integrableOn_compact hD_bdd.isCompact_closure).mono_set subset_closure
            · have hle : psiDelta δ (v x) ≤ v x := psiDelta_le_self hδ (hv_pos x hxD).le
              have hnn : 0 ≤ h⁻¹ ^ 2 * v x := by have := hv_pos x hxD; positivity
              calc psiDelta δ (v x) * (h⁻¹ ^ 2 * v x)
                  ≤ v x * (h⁻¹ ^ 2 * v x) := mul_le_mul_of_nonneg_right hle hnn
                _ = h⁻¹ ^ 2 * v x ^ 2 := by ring
        _ = h⁻¹ ^ 2 * ∫ x in D, v x ^ 2 := integral_const_mul _ _
    have hw_sq_eq : ∫ x : Space d, w x ^ 2 = ∫ x in D, psiDelta δ (v x) ^ 2 := by
      rw [← integral_indicator hD_open.measurableSet]
      congr 1; ext x; by_cases hx : x ∈ D <;> simp [w, hx]
    rw [← hw_sq_eq]
    calc ∫ x : Space d, w x ^ 2
        ≤ C ^ 2 * (volume.real D) ^ ((2 : ℝ) / (d : ℝ)) * ∫ x : Space d, ‖fderiv ℝ w x‖ ^ 2 := hsob
      _ ≤ C ^ 2 * (volume.real D) ^ ((2 : ℝ) / (d : ℝ)) * (h⁻¹ ^ 2 * ∫ x in D, v x ^ 2) := by
          gcongr
      _ = C ^ 2 * (volume.real D) ^ ((2 : ℝ) / (d : ℝ)) * h⁻¹ ^ 2 * ∫ x in D, v x ^ 2 := by ring
  -- Send `δ = 1 / (k + 1) → 0` via Dominated Convergence Theorem.
  have htend : Tendsto (fun k : ℕ => ∫ x in D, psiDelta (1 / ((k : ℝ) + 1)) (v x) ^ 2)
      atTop (𝓝 (∫ x in D, v x ^ 2)) := by
    refine tendsto_integral_of_dominated_convergence (fun x => v x ^ 2) ?_ hv_intOn ?_ ?_
    · intro k
      have hk : (0 : ℝ) < 1 / ((k : ℝ) + 1) := by positivity
      exact (((contDiff_psiDelta hk).continuous.comp v.continuous).pow 2).aestronglyMeasurable
    · intro k
      have hk : (0 : ℝ) < 1 / ((k : ℝ) + 1) := by positivity
      filter_upwards [ae_restrict_mem hD_open.measurableSet] with x hxD
      rw [Real.norm_eq_abs, abs_of_nonneg (sq_nonneg _)]
      have h0 := psiDelta_nonneg (t := v x) hk
      have h1 := psiDelta_le_self hk (hv_pos x hxD).le
      nlinarith
    · filter_upwards [ae_restrict_mem hD_open.measurableSet] with x hxD
      have hlim : Tendsto (fun k : ℕ => psiDelta (1 / ((k : ℝ) + 1)) (v x)) atTop (𝓝 (v x)) := by
        refine tendsto_of_tendsto_of_tendsto_of_le_of_le
          (g := fun k : ℕ => v x - 2 * (1 / ((k : ℝ) + 1))) (h := fun _ => v x) ?_ tendsto_const_nhds
          (fun k => self_sub_two_delta_le_psiDelta (by positivity))
          (fun k => psiDelta_le_self (by positivity) (hv_pos x hxD).le)
        have hinv : Tendsto (fun k : ℕ => (1 : ℝ) / ((k : ℝ) + 1)) atTop (𝓝 0) :=
          tendsto_one_div_add_atTop_nhds_zero_nat
        simpa using tendsto_const_nhds.sub (hinv.const_mul 2)
      exact hlim.pow 2
  have hlim_le : ∫ x in D, v x ^ 2 ≤
      C ^ 2 * (volume.real D) ^ ((2 : ℝ) / (d : ℝ)) * h⁻¹ ^ 2 * ∫ x in D, v x ^ 2 :=
    le_of_tendsto htend (Eventually.of_forall fun k => hstep (1 / ((k : ℝ) + 1)) (by positivity))
  have h1_le : 1 ≤ C ^ 2 * (volume.real D) ^ ((2 : ℝ) / (d : ℝ)) * h⁻¹ ^ 2 := by
    nlinarith
  have hvol_real_ge : nodalVolConst d * h ^ d ≤ volume.real D := by
    have hd_pos : (0 : ℝ) < d := by positivity
    have hstep1 : h ^ 2 / C ^ 2 ≤ (volume.real D) ^ ((2 : ℝ) / (d : ℝ)) := by
      rw [div_le_iff₀ (sq_pos_of_pos hC_pos)]
      have hh2 : 0 < h ^ 2 := sq_pos_of_pos hh
      have := mul_le_mul_of_nonneg_left h1_le hh2.le
      have hrw : h ^ 2 * (C ^ 2 * (volume.real D) ^ ((2 : ℝ) / (d : ℝ)) * h⁻¹ ^ 2) =
          (volume.real D) ^ ((2 : ℝ) / (d : ℝ)) * C ^ 2 := by
        field_simp [hh.ne']
      linarith
    have hpow := Real.rpow_le_rpow (by positivity) hstep1 (show (0 : ℝ) ≤ (d : ℝ) / 2 by positivity)
    rw [← Real.rpow_mul (show 0 ≤ volume.real D from ENNReal.toReal_nonneg),
      show (2 : ℝ) / (d : ℝ) * ((d : ℝ) / 2) = 1 by field_simp [hd_pos.ne'], Real.rpow_one] at hpow
    have hlhs : (h ^ 2 / C ^ 2) ^ ((d : ℝ) / 2) = nodalVolConst d * h ^ d := by
      rw [Real.div_rpow (sq_nonneg h) (sq_nonneg C),
        ← Real.rpow_natCast h 2, ← Real.rpow_natCast C 2,
        ← Real.rpow_mul hh.le, ← Real.rpow_mul hC_pos.le]
      have h2d : (2 : ℕ) * ((d : ℝ) / 2) = (d : ℝ) := by push_cast; ring
      rw [h2d, Real.rpow_natCast, div_eq_mul_inv, ← Real.rpow_neg hC_pos.le, mul_comm]
      rfl
    linarith
  calc ENNReal.ofReal (nodalVolConst d * h ^ d)
      ≤ ENNReal.ofReal (volume.real D) := ENNReal.ofReal_le_ofReal hvol_real_ge
    _ = volume D := ENNReal.ofReal_toReal hD_bdd.measure_lt_top.ne

/-- Helper: every nodal domain `D ∈ nodalDomains U f` is open, connected, nonempty, subset of `U`,
with `f ≠ 0` on `D`, and if `f` is continuous on `Space d` and vanishes outside `U` (or `closure D ⊆ U`),
then `f = 0` on `frontier D`. -/
lemma nodalDomain_props {d : ℕ} {U : Set (Space d)} (hU : IsOpen U) {f : Field d}
    {D : Set (Space d)} (hD : D ∈ nodalDomains U f) :
    IsOpen D ∧ IsConnected D ∧ D ⊆ U ∧ (∀ x ∈ D, f x ≠ 0) ∧
    (∀ x ∈ frontier D, x ∈ U → f x = 0) := by
  rcases hD with ⟨x₀, ⟨hx₀U, hx₀ne⟩, rfl⟩
  let W : Set (Space d) := {x ∈ U | f x ≠ 0}
  have hW_open : IsOpen W := hU.inter (isOpen_ne_fun f.continuous continuous_const)
  have hD_open : IsOpen (connectedComponentIn W x₀) := hW_open.connectedComponentIn
  have hD_conn : IsConnected (connectedComponentIn W x₀) :=
    ⟨⟨x₀, mem_connectedComponentIn ⟨hx₀U, hx₀ne⟩⟩, isPreconnected_connectedComponentIn⟩
  have hD_subW : connectedComponentIn W x₀ ⊆ W := connectedComponentIn_subset W x₀
  refine ⟨hD_open, hD_conn, hD_subW.trans (fun x hx => hx.1), fun x hx => (hD_subW hx).2, ?_⟩
  intro x hxfr hxU
  by_contra hfx
  have hxW : x ∈ W := ⟨hxU, hfx⟩
  obtain ⟨r, hr, hball⟩ := Metric.isOpen_iff.1 hW_open x hxW
  have hmeet : (Metric.ball x r ∩ connectedComponentIn W x₀).Nonempty :=
    mem_closure_iff.1 hxfr.1 (Metric.ball x r) Metric.isOpen_ball (Metric.mem_ball_self hr)
  obtain ⟨y, hyB, hyD⟩ := hmeet
  have hconn_union : IsPreconnected (connectedComponentIn W x₀ ∪ Metric.ball x r) :=
    isPreconnected_connectedComponentIn.union' ⟨y, hyD, hyB⟩ (convex_ball x r).isPreconnected
  have hsub : connectedComponentIn W x₀ ∪ Metric.ball x r ⊆ connectedComponentIn W x₀ :=
    hconn_union.subset_connectedComponentIn (Or.inl (mem_connectedComponentIn ⟨hx₀U, hx₀ne⟩))
      (union_subset hD_subW hball)
  have hxD : x ∈ connectedComponentIn W x₀ := hsub (Or.inr (Metric.mem_ball_self hr))
  exact hxfr.2 (by rwa [hD_open.interior_eq])

/-- Distinct nodal domains are disjoint. -/
lemma nodalDomains_pairwiseDisjoint {d : ℕ} (U : Set (Space d)) (f : Field d) :
    (nodalDomains U f).PairwiseDisjoint id := by
  intro D₁ hD₁ D₂ hD₂ hne
  rcases hD₁ with ⟨x₁, hx₁, rfl⟩
  rcases hD₂ with ⟨x₂, hx₂, rfl⟩
  rw [Function.onFun, id_eq, id_eq, Set.disjoint_left]
  intro y hy₁ hy₂
  have h1 : connectedComponentIn {x ∈ U | f x ≠ 0} x₁ = connectedComponentIn {x ∈ U | f x ≠ 0} y :=
    connectedComponentIn_eq hy₁
  have h2 : connectedComponentIn {x ∈ U | f x ≠ 0} x₂ = connectedComponentIn {x ∈ U | f x ≠ 0} y :=
    connectedComponentIn_eq hy₂
  exact hne (h1.trans h2.symm)

/-- Corollary 1: Sobolev volume lower bound for Dirichlet eigenfunction nodal domains. -/
theorem volume_nodalDomain_ge_of_dirichlet {d : ℕ} (hd : 3 ≤ d) {Ω : Set (Space d)}
    (hOpen : IsOpen Ω) (hBounded : Bornology.IsBounded Ω) {h : ℝ} (hh : 0 < h)
    {f : Field d} (hf : IsDirichletEigenfunction Ω h f) {D : Set (Space d)}
    (hD : D ∈ nodalDomains Ω f) :
    ENNReal.ofReal (nodalVolConst d * h ^ d) ≤ volume D := by
  obtain ⟨hD_open, hD_conn, hD_sub, hD_ne, hD_fr⟩ := nodalDomain_props hOpen hD
  refine volume_nodalDomain_ge hd hOpen hD_open hD_conn (hBounded.subset hD_sub) hD_sub hh
    (hf.1.of_le (by simp)) hf.2.2 hD_ne ?_
  intro x hxfr
  by_cases hxΩ : x ∈ Ω
  · exact hD_fr x hxfr hxΩ
  · exact hf.2.1 x hxΩ

/-- Corollary 2: Finiteness of `nodalDomains Ω f` for Dirichlet eigenfunctions (`d ≥ 3`). -/
theorem finite_nodalDomains_of_dirichlet {d : ℕ} (hd : 3 ≤ d) {Ω : Set (Space d)}
    (hOpen : IsOpen Ω) (hBounded : Bornology.IsBounded Ω) {h : ℝ} (hh : 0 < h)
    {f : Field d} (hf : IsDirichletEigenfunction Ω h f) :
    (nodalDomains Ω f).Finite := by
  by_contra hinf
  rw [Set.not_finite] at hinf
  let c : ℝ := nodalVolConst d * h ^ d
  have hc_pos : 0 < c := mul_pos nodalVolConst_pos (pow_pos hh d)
  let N : ℕ := Nat.floor (volume.real Ω / c) + 1
  obtain ⟨S, hS_sub, hS_card⟩ := hinf.exists_subset_card_eq N
  have hdisj : (S : Set (Set (Space d))).PairwiseDisjoint id :=
    (nodalDomains_pairwiseDisjoint Ω f).subset hS_sub
  have hmeas : ∀ D ∈ S, MeasurableSet D := fun D hD =>
    (nodalDomain_props hOpen (hS_sub hD)).1.measurableSet
  have hsum_le : ∑ D ∈ S, volume D ≤ volume Ω := by
    have hbi := measure_biUnion_finset (μ := (volume : Measure (Space d))) hdisj hmeas
    simp only [id_eq] at hbi
    rw [← hbi]
    exact measure_mono (iUnion₂_subset fun D hD => (nodalDomain_props hOpen (hS_sub hD)).2.2.1)
  have hsum_ge : (N : ℝ≥0∞) * ENNReal.ofReal c ≤ ∑ D ∈ S, volume D := by
    calc (N : ℝ≥0∞) * ENNReal.ofReal c
        = ∑ _D ∈ S, ENNReal.ofReal c := by rw [Finset.sum_const, hS_card, nsmul_eq_mul]
      _ ≤ ∑ D ∈ S, volume D := Finset.sum_le_sum fun D hD =>
          volume_nodalDomain_ge_of_dirichlet hd hOpen hBounded hh hf (hS_sub hD)
  have hle := hsum_ge.trans hsum_le
  have hle_real : (N : ℝ) * c ≤ volume.real Ω := by
    have := ENNReal.toReal_mono hBounded.measure_lt_top.ne hle
    simpa [ENNReal.toReal_mul, ENNReal.toReal_ofReal hc_pos.le, Measure.real] using this
  have hN_gt : volume.real Ω / c < (N : ℝ) := by
    dsimp [N]; push_cast; exact Nat.lt_floor_add_one _
  have := (div_lt_iff₀ hc_pos).1 hN_gt
  linarith

/-- Deterministic finite upper bound on `containedNodalCount L u` for Helmholtz solutions on `B(0, L + 1)`. -/
def containedNodalBound (d : ℕ) (L : ℝ) : ℕ :=
  Nat.floor (volume.real (Metric.ball (0 : Space d) L) / nodalVolConst d)

theorem containedNodalCount_le_of_helmholtz {d : ℕ} (hd : 3 ≤ d) {L : ℝ} (_hL : 0 < L)
    {u : Field d} (hu : ContDiffOn ℝ 2 (u : Space d → ℝ) (Metric.ball 0 (L + 1)))
    (hhelm : ∀ x ∈ Metric.ball (0 : Space d) (L + 1), -(Δ (u : Space d → ℝ)) x = u x) :
    containedNodalCount L u ≤ (containedNodalBound d L : ℝ≥0∞) := by
  let S_all : Set (Set (Space d)) := {D ∈ nodalDomains univ u | D ⊆ Metric.ball 0 L}
  have hvol_ge : ∀ D ∈ S_all, ENNReal.ofReal (nodalVolConst d) ≤ volume D := by
    intro D ⟨hD, hDsub⟩
    obtain ⟨hD_open, hD_conn, _, hD_ne, hD_fr⟩ := nodalDomain_props isOpen_univ hD
    have hD_sub1 : D ⊆ Metric.ball (0 : Space d) (L + 1) :=
      hDsub.trans (Metric.ball_subset_ball (by linarith))
    have h1 := volume_nodalDomain_ge hd Metric.isOpen_ball hD_open hD_conn
      (Metric.isBounded_ball.subset hDsub) hD_sub1 one_pos hu
      (fun x hx => by simpa using hhelm x hx) hD_ne (fun x hx => hD_fr x hx trivial)
    simpa using h1
  have hcard_le : ∀ F : Finset (Set (Space d)), (F : Set (Set (Space d))) ⊆ S_all →
      F.card ≤ containedNodalBound d L := by
    intro F hF
    have hdisj : (F : Set (Set (Space d))).PairwiseDisjoint id :=
      (nodalDomains_pairwiseDisjoint univ u).subset (hF.trans fun D hD => hD.1)
    have hmeas : ∀ D ∈ F, MeasurableSet D := fun D hD =>
      (nodalDomain_props isOpen_univ (hF hD).1).1.measurableSet
    have hsum_le : ∑ D ∈ F, volume D ≤ volume (Metric.ball (0 : Space d) L) := by
      have hbi := measure_biUnion_finset (μ := (volume : Measure (Space d))) hdisj hmeas
      simp only [id_eq] at hbi
      rw [← hbi]
      exact measure_mono (iUnion₂_subset fun D hD => (hF hD).2)
    have hsum_ge : (F.card : ℝ≥0∞) * ENNReal.ofReal (nodalVolConst d) ≤ ∑ D ∈ F, volume D := by
      calc (F.card : ℝ≥0∞) * ENNReal.ofReal (nodalVolConst d)
          = ∑ _D ∈ F, ENNReal.ofReal (nodalVolConst d) := by rw [Finset.sum_const, nsmul_eq_mul]
        _ ≤ ∑ D ∈ F, volume D := Finset.sum_le_sum fun D hD => hvol_ge D (hF hD)
    have hle_real : (F.card : ℝ) * nodalVolConst d ≤ volume.real (Metric.ball (0 : Space d) L) := by
      have := ENNReal.toReal_mono measure_ball_lt_top.ne (hsum_ge.trans hsum_le)
      simpa [ENNReal.toReal_mul, ENNReal.toReal_ofReal nodalVolConst_pos.le, Measure.real] using this
    exact Nat.le_floor ((le_div_iff₀ nodalVolConst_pos).2 hle_real)
  have hfin : S_all.Finite := by
    by_contra hinf
    rw [Set.not_finite] at hinf
    obtain ⟨F, hFsub, hFcard⟩ := hinf.exists_subset_card_eq (containedNodalBound d L + 1)
    have := hcard_le F hFsub
    omega
  rw [containedNodalCount, hfin.encard_eq_coe_toFinset_card]
  exact_mod_cast hcard_le hfin.toFinset (by simp)

/-! ### Part 4: Caccioppoli + Sobolev exponential `L²` decay (for Step 4B) -/

lemma deriv_smoothTransition_eq_zero_of_nonpos {t : ℝ} (ht : t ≤ 0) :
    deriv Real.smoothTransition t = 0 := by
  have hlt_zero : ∀ s < 0, deriv Real.smoothTransition s = 0 := fun s hs => by
    have h0 : Real.smoothTransition =ᶠ[𝓝 s] 0 := by
      filter_upwards [eventually_lt_nhds hs] with r hr
      exact Real.smoothTransition.zero_of_nonpos hr.le
    rw [h0.deriv_eq]; simp
  rcases ht.lt_or_eq with hlt | rfl
  · exact hlt_zero t hlt
  · have hcont : Continuous (deriv Real.smoothTransition) :=
      (Real.smoothTransition.contDiff (n := 1)).continuous_deriv le_rfl
    have htend : Tendsto (fun n : ℕ => -(1 / ((n : ℝ) + 1))) atTop (𝓝 0) := by
      simpa using (tendsto_one_div_add_atTop_nhds_zero_nat (𝕜 := ℝ)).neg
    have hcomp := (hcont.tendsto 0).comp htend
    have hconst : (deriv Real.smoothTransition ∘ fun n : ℕ => -(1 / ((n : ℝ) + 1))) = fun _ => 0 := by
      ext n; exact hlt_zero _ (neg_lt_zero.2 (by positivity))
    rw [hconst] at hcomp
    exact tendsto_nhds_unique hcomp tendsto_const_nhds

/-- Universal gradient bound for `Real.smoothTransition`. -/
private lemma exists_smoothTransition_deriv_bound :
    ∃ M : ℝ, 0 < M ∧ ∀ t : ℝ, |deriv Real.smoothTransition t| ≤ M := by
  have hcont : Continuous (fun t => |deriv Real.smoothTransition t|) :=
    ((Real.smoothTransition.contDiff (n := 1)).continuous_deriv le_rfl).abs
  have hcs : HasCompactSupport (fun t => |deriv Real.smoothTransition t|) := by
    refine HasCompactSupport.of_support_subset_isCompact (isCompact_Icc (a := (0 : ℝ)) (b := 1)) ?_
    intro t ht
    rw [Function.mem_support] at ht
    by_contra hmem
    rw [mem_Icc, not_and_or, not_le, not_le] at hmem
    rcases hmem with hlt | hgt
    · exact ht (by rw [deriv_smoothTransition_eq_zero_of_nonpos hlt.le, abs_zero])
    · have h1 : Real.smoothTransition =ᶠ[𝓝 t] fun _ => (1 : ℝ) := by
        filter_upwards [eventually_gt_nhds hgt] with s hs
        exact Real.smoothTransition.one_of_one_le hs.le
      exact ht (by rw [h1.deriv_eq]; simp)
  obtain ⟨x₀, hx₀⟩ := hcont.exists_forall_ge_of_hasCompactSupport hcs
  refine ⟨max |deriv Real.smoothTransition x₀| 1, lt_of_lt_of_le zero_lt_one (le_max_right _ _),
    fun t => (hx₀ t).trans (le_max_left _ _)⟩

private def smoothTransitionDerivBound : ℝ :=
  Classical.choose exists_smoothTransition_deriv_bound

private lemma smoothTransitionDerivBound_pos : 0 < smoothTransitionDerivBound :=
  (Classical.choose_spec exists_smoothTransition_deriv_bound).1

private lemma abs_deriv_smoothTransition_le (t : ℝ) :
    |deriv Real.smoothTransition t| ≤ smoothTransitionDerivBound :=
  (Classical.choose_spec exists_smoothTransition_deriv_bound).2 t

/-- Smooth radial cutoff on concentric balls `B(x, k) ⊂ B(x, k + 1)` (`k ≥ 1`). -/
private def ballCutoff {d : ℕ} (x : Space d) (k : ℕ) (y : Space d) : ℝ :=
  Real.smoothTransition ((k : ℝ) + 1 - ‖y - x‖)

private lemma ballCutoff_eq_one {d : ℕ} (x : Space d) (k : ℕ) {y : Space d}
    (hy : y ∈ Metric.ball x (k : ℝ)) : ballCutoff x k y = 1 := by
  rw [Metric.mem_ball, dist_eq_norm] at hy
  exact Real.smoothTransition.one_of_one_le (by linarith)

private lemma ballCutoff_eq_zero {d : ℕ} (x : Space d) (k : ℕ) {y : Space d}
    (hy : y ∉ Metric.ball x ((k : ℝ) + 1)) : ballCutoff x k y = 0 := by
  rw [Metric.mem_ball, dist_eq_norm, not_lt] at hy
  exact Real.smoothTransition.zero_of_nonpos (by linarith)

private lemma ballCutoff_nonneg {d : ℕ} (x : Space d) (k : ℕ) (y : Space d) :
    0 ≤ ballCutoff x k y :=
  Real.smoothTransition.nonneg _

private lemma ballCutoff_le_one {d : ℕ} (x : Space d) (k : ℕ) (y : Space d) :
    ballCutoff x k y ≤ 1 :=
  Real.smoothTransition.le_one _

private lemma contDiff_ballCutoff {d : ℕ} (x : Space d) {k : ℕ} (hk : 1 ≤ k) :
    ContDiff ℝ 1 (ballCutoff x k) := by
  rw [contDiff_iff_contDiffAt]
  intro y
  by_cases hy : ‖y - x‖ < 1 / 2
  · have hev : ballCutoff x k =ᶠ[𝓝 y] fun _ => (1 : ℝ) := by
      have hopen : IsOpen {z : Space d | ‖z - x‖ < 1 / 2} :=
        isOpen_lt (continuous_id.sub continuous_const).norm continuous_const
      filter_upwards [hopen.mem_nhds hy] with z hz
      have hk1 : (1 : ℝ) ≤ (k : ℝ) := by exact_mod_cast hk
      exact Real.smoothTransition.one_of_one_le (by linarith [show ‖z - x‖ < 1 / 2 from hz])
    exact contDiffAt_const.congr_of_eventuallyEq hev
  · have hne : y - x ≠ 0 := by
      intro h0; rw [h0, norm_zero] at hy; linarith
    have hnorm : ContDiffAt ℝ 1 (fun z : Space d => ‖z - x‖) y :=
      (contDiffAt_norm ℝ hne).comp y (contDiffAt_id.sub contDiffAt_const)
    exact (Real.smoothTransition.contDiff (n := 1)).contDiffAt.comp y (contDiffAt_const.sub hnorm)

private lemma hasFDerivAt_ballCutoff_of_ne {d : ℕ} (x : Space d) (k : ℕ) {y : Space d}
    (hne : y - x ≠ 0) :
    HasFDerivAt (ballCutoff x k)
      (deriv Real.smoothTransition ((k : ℝ) + 1 - ‖y - x‖) •
        (-(‖y - x‖⁻¹ • InnerProductSpace.toDual ℝ (Space d) (y - x)))) y := by
  have hnorm_pos : 0 < ‖y - x‖ := norm_pos_iff.2 hne
  have hsq_pos : 0 < ‖y - x‖ ^ 2 := sq_pos_of_pos hnorm_pos
  have hsub_fd : HasFDerivAt (fun z : Space d => z - x) (ContinuousLinearMap.id ℝ (Space d)) y :=
    (hasFDerivAt_id y).sub_const x
  have hsq_fd : HasFDerivAt (fun z : Space d => ‖z - x‖ ^ 2)
      (2 • InnerProductSpace.toDual ℝ (Space d) (y - x)) y := by
    have h1 := hsub_fd.norm_sq
    convert h1 using 1
    ext v; simp [innerSL_apply_apply]
  have hsqrt_d : HasDerivAt Real.sqrt (1 / (2 * ‖y - x‖)) (‖y - x‖ ^ 2) := by
    simpa [Real.sqrt_sq hnorm_pos.le] using Real.hasDerivAt_sqrt hsq_pos.ne'
  have hnorm_fd : HasFDerivAt (fun z : Space d => ‖z - x‖)
      (‖y - x‖⁻¹ • InnerProductSpace.toDual ℝ (Space d) (y - x)) y := by
    have hcomp := hsqrt_d.comp_hasFDerivAt y hsq_fd
    have hfn : (Real.sqrt ∘ fun z : Space d => ‖z - x‖ ^ 2) = fun z => ‖z - x‖ := by
      ext z; exact Real.sqrt_sq (norm_nonneg _)
    rw [hfn] at hcomp
    convert hcomp using 1
    ext v
    simp only [smul_apply, smul_eq_mul]
    field_simp [hnorm_pos.ne']
    ring
  have harg_fd : HasFDerivAt (fun z : Space d => (k : ℝ) + 1 - ‖z - x‖)
      (-(‖y - x‖⁻¹ • InnerProductSpace.toDual ℝ (Space d) (y - x))) y := by
    have h1 : HasFDerivAt (fun z : Space d => (k : ℝ) + 1 - ‖z - x‖)
        (0 - ‖y - x‖⁻¹ • InnerProductSpace.toDual ℝ (Space d) (y - x)) y :=
      (hasFDerivAt_const ((k : ℝ) + 1) y).sub hnorm_fd
    rwa [zero_sub] at h1
  have hst_d : HasDerivAt Real.smoothTransition
      (deriv Real.smoothTransition ((k : ℝ) + 1 - ‖y - x‖)) ((k : ℝ) + 1 - ‖y - x‖) :=
    ((Real.smoothTransition.contDiff (n := 1)).differentiable one_ne_zero _).hasDerivAt
  exact hst_d.comp_hasFDerivAt y harg_fd

private lemma norm_fderiv_ballCutoff_le {d : ℕ} (x : Space d) {k : ℕ} (hk : 1 ≤ k) (y : Space d) :
    ‖fderiv ℝ (ballCutoff x k) y‖ ≤ smoothTransitionDerivBound := by
  by_cases hy : ‖y - x‖ < 1 / 2
  · have hev : ballCutoff x k =ᶠ[𝓝 y] fun _ => (1 : ℝ) := by
      have hopen : IsOpen {z : Space d | ‖z - x‖ < 1 / 2} :=
        isOpen_lt (continuous_id.sub continuous_const).norm continuous_const
      filter_upwards [hopen.mem_nhds hy] with z hz
      have hk1 : (1 : ℝ) ≤ (k : ℝ) := by exact_mod_cast hk
      exact Real.smoothTransition.one_of_one_le (by linarith [show ‖z - x‖ < 1 / 2 from hz])
    rw [hev.fderiv_eq]; simp [smoothTransitionDerivBound_pos.le]
  · have hne : y - x ≠ 0 := by
      intro h0; rw [h0, norm_zero] at hy; linarith
    rw [(hasFDerivAt_ballCutoff_of_ne x k hne).fderiv, norm_smul, Real.norm_eq_abs, norm_neg,
      norm_smul, Real.norm_eq_abs, abs_inv, abs_of_pos (norm_pos_iff.2 hne),
      (InnerProductSpace.toDual ℝ (Space d)).norm_map (y - x),
      inv_mul_cancel₀ (norm_pos_iff.2 hne).ne', mul_one]
    exact abs_deriv_smoothTransition_le _

private lemma fderiv_ballCutoff_eq_zero_of_notMem {d : ℕ} (x : Space d) {k : ℕ} (hk : 1 ≤ k)
    {y : Space d} (hy : y ∉ Metric.ball x ((k : ℝ) + 1)) :
    fderiv ℝ (ballCutoff x k) y = 0 := by
  rw [Metric.mem_ball, dist_eq_norm, not_lt] at hy
  have hne : y - x ≠ 0 := by
    intro h0; rw [h0, norm_zero] at hy
    have hk1 : (1 : ℝ) ≤ (k : ℝ) := Nat.one_le_cast.2 hk
    linarith
  rw [(hasFDerivAt_ballCutoff_of_ne x k hne).fderiv,
    deriv_smoothTransition_eq_zero_of_nonpos (by linarith), zero_smul]

/-- Volume threshold `ε₀(d)` for the Caccioppoli + Sobolev exponential `L²` decay. -/
def caccioppoliVolThresh (d : ℕ) : ℝ :=
  (1 / (10 * (max (SNormLESNormFDerivOfEqConst ℝ (volume : Measure (Space d)) 2 : ℝ) 1) ^ 2 *
    (1 + smoothTransitionDerivBound ^ 2))) ^ ((d : ℝ) / 2)

lemma caccioppoliVolThresh_pos {d : ℕ} : 0 < caccioppoliVolThresh d := by
  unfold caccioppoliVolThresh
  have hC : 0 < max (SNormLESNormFDerivOfEqConst ℝ (volume : Measure (Space d)) 2 : ℝ) 1 :=
    lt_of_lt_of_le zero_lt_one (le_max_right _ _)
  have hden : 0 < 10 * (max (SNormLESNormFDerivOfEqConst ℝ (volume : Measure (Space d)) 2 : ℝ) 1) ^ 2 *
      (1 + smoothTransitionDerivBound ^ 2) := by positivity
  exact Real.rpow_pos_of_pos (one_div_pos.2 hden) _

set_option maxHeartbeats 400000 in
/-- Single-step Caccioppoli + Sobolev L² decay from `B(x, k + 1)` to `B(x, k)`. -/
lemma l2_decay_step_nodalDomain {d : ℕ} (hd : 3 ≤ d) {F : Field d}
    (hF_smooth : ContDiff ℝ ∞ (F : Space d → ℝ))
    (hF_helm : ∀ z : Space d, -(Δ (F : Space d → ℝ)) z = F z)
    {C0 : Set (Space d)} (hC0 : C0 ∈ nodalDomains univ F)
    {R0 : ℝ} (hvol : volume (C0 \ Metric.ball (0 : Space d) R0) ≤
      ENNReal.ofReal (caccioppoliVolThresh d))
    {x : Space d} {k : ℕ} (hk : 1 ≤ k) (hx : R0 + (k : ℝ) + 1 < ‖x‖) :
    ∫ y in Metric.ball x (k : ℝ), C0.indicator (fun z => F z ^ 2) y ≤
      (1 / 10 : ℝ) * ∫ y in Metric.ball x ((k : ℝ) + 1), C0.indicator (fun z => F z ^ 2) y := by
  obtain ⟨hC0_open, hC0_conn, _, hC0_ne, hC0_fr⟩ := nodalDomain_props isOpen_univ hC0
  have hbdry : ∀ z ∈ frontier C0, F z = 0 := fun z hz => hC0_fr z hz trivial
  have hsign := constant_sign_of_isConnected_ne_zero hC0_conn hC0_ne
  suffices hpos_case : ∀ (u : Field d), ContDiff ℝ ∞ (u : Space d → ℝ) →
      (∀ z : Space d, -(Δ (u : Space d → ℝ)) z = u z) →
      (∀ z ∈ C0, 0 < u z) → (∀ z ∈ frontier C0, u z = 0) →
      ∫ y in Metric.ball x (k : ℝ), C0.indicator (fun z => u z ^ 2) y ≤
        (1 / 10 : ℝ) * ∫ y in Metric.ball x ((k : ℝ) + 1), C0.indicator (fun z => u z ^ 2) y by
    rcases hsign with hpos | hneg
    · exact hpos_case F hF_smooth hF_helm hpos hbdry
    · have h := hpos_case (-F) hF_smooth.neg (fun z => by
        change -(Δ (fun y : Space d => -F y)) z = -F z
        rw [laplacian_neg_apply, neg_neg]
        linarith [hF_helm z]) (fun z hz => by simpa using hneg z hz)
        (fun z hz => by simpa using hbdry z hz)
      simpa using h
  intro u hu_smooth hu_helm hu_pos hu_bdry
  let η : Space d → ℝ := ballCutoff x k
  have hη_C1 : ContDiff ℝ 1 η := contDiff_ballCutoff x hk
  have hη_supp : η.support ⊆ Metric.ball x ((k : ℝ) + 1) := by
    intro y hy
    by_contra hnot
    exact hy (ballCutoff_eq_zero x k hnot)
  have hη_comp : HasCompactSupport η :=
    HasCompactSupport.of_support_subset_isCompact (isCompact_closedBall x ((k : ℝ) + 1))
      (hη_supp.trans Metric.ball_subset_closedBall)
  -- `S = C0 ∩ B(x, k + 1)` is disjoint from `B(0, R0)`, hence `volume S ≤ ε₀`.
  let S : Set (Space d) := C0 ∩ Metric.ball x ((k : ℝ) + 1)
  have hS_sub : S ⊆ C0 \ Metric.ball (0 : Space d) R0 := by
    intro y ⟨hyC0, hyB⟩
    refine ⟨hyC0, ?_⟩
    rw [Metric.mem_ball, dist_eq_norm] at hyB
    rw [Metric.mem_ball, dist_zero_right, not_lt]
    have htri : ‖x‖ ≤ ‖y‖ + ‖y - x‖ := by
      have := norm_sub_le (y) (y - x)
      simpa using this
    linarith
  have hS_bdd : Bornology.IsBounded S := Metric.isBounded_ball.subset inter_subset_right
  have hS_vol : volume.real S ≤ caccioppoliVolThresh d := by
    have h1 : volume S ≤ ENNReal.ofReal (caccioppoliVolThresh d) :=
      (measure_mono hS_sub).trans hvol
    have h2 := ENNReal.toReal_mono ENNReal.ofReal_ne_top h1
    simpa [Measure.real, ENNReal.toReal_ofReal caccioppoliVolThresh_pos.le] using h2
  -- Bound `‖fderiv ℝ u‖` on compact `closedBall x (k + 1)`.
  obtain ⟨Mgrad, hMgrad⟩ : ∃ M : ℝ, 0 ≤ M ∧
      ∀ y ∈ Metric.closedBall x ((k : ℝ) + 1), ‖fderiv ℝ (u : Space d → ℝ) y‖ ≤ M := by
    obtain ⟨y₀, _, hy₀⟩ := (isCompact_closedBall x ((k : ℝ) + 1)).exists_isMaxOn
      (Metric.nonempty_closedBall.2 (by positivity))
      ((hu_smooth.continuous_fderiv (by simp)).norm.continuousOn)
    exact ⟨‖fderiv ℝ (u : Space d → ℝ) y₀‖, norm_nonneg _, fun y hy => hy₀ hy⟩
  let C : ℝ := max (SNormLESNormFDerivOfEqConst ℝ (volume : Measure (Space d)) 2 : ℝ) 1
  have hC_pos : 0 < C := lt_of_lt_of_le zero_lt_one (le_max_right _ _)
  let K_err : ℝ := 2 * smoothTransitionDerivBound * Mgrad * volume.real (Metric.ball x ((k : ℝ) + 1))
  have hK_err_nn : 0 ≤ K_err := by
    have := hMgrad.1; have := smoothTransitionDerivBound_pos.le
    have : 0 ≤ volume.real (Metric.ball x ((k : ℝ) + 1)) := ENNReal.toReal_nonneg
    positivity
  -- For each `δ > 0`, let `v = C0.indicator (psiDelta δ ∘ u)` and `w = η * v`.
  have hstep : ∀ δ > 0, ∫ y in Metric.ball x ((k : ℝ) + 1), η y ^ 2 * C0.indicator (fun z => psiDelta δ (u z) ^ 2) y ≤
      C ^ 2 * (volume.real S) ^ ((2 : ℝ) / (d : ℝ)) *
        ((1 + smoothTransitionDerivBound ^ 2) *
          (∫ y in Metric.ball x ((k : ℝ) + 1), C0.indicator (fun z => u z ^ 2) y) + δ * K_err) := by
    intro δ hδ
    let v : Space d → ℝ := C0.indicator (fun z => psiDelta δ (u z))
    obtain ⟨hv_C1, hv_fderiv, hv_tsupp⟩ := contDiff_indicator_psiDelta hC0_open (subset_univ _)
      (hu_smooth.of_le (by simp)).contDiffOn hu_bdry hδ
    let w : Space d → ℝ := fun y => η y * v y
    have hw_C1 : ContDiff ℝ 1 w := hη_C1.mul hv_C1
    have hw_supp : w.support ⊆ S := by
      intro y hy
      rw [Function.mem_support] at hy
      have hηne : η y ≠ 0 := left_ne_zero_of_mul hy
      have hvne : v y ≠ 0 := right_ne_zero_of_mul hy
      exact ⟨hv_tsupp (subset_tsupport v hvne), hη_supp (Function.mem_support.2 hηne)⟩
    have hsob := sobolev_l2_sq_le hd hw_C1 hw_supp hS_bdd
    -- Now apply IBP to `η^2 * v` and `u`.
    let w2 : Space d → ℝ := fun y => η y ^ 2 * v y
    have hw2_C1 : ContDiff ℝ 1 w2 := (hη_C1.pow 2).mul hv_C1
    have hw2_comp : HasCompactSupport w2 :=
      (hη_comp.comp_left (g := fun r : ℝ => r ^ 2) (by simp)).mul_right
    have hibp := integral_fderiv_inner_eq_neg_laplacian isOpen_univ hw2_C1 hw2_comp
      (subset_univ _) (hu_smooth.of_le (by simp)).contDiffOn
    -- Pointwise Caccioppoli algebra:
    -- `‖∇(η v)‖² ≤ ⟨∇(η² v), ∇u⟩ + v² ‖∇η‖² + 2 δ * C_cut * Mgrad * 1_{B(x, k+1)}`.
    let e := EuclideanSpace.basisFun (Fin d) ℝ
    have hpt : ∀ y : Space d,
        ‖fderiv ℝ w y‖ ^ 2 ≤
          (∑ i : Fin d, fderiv ℝ w2 y (e i) * fderiv ℝ (u : Space d → ℝ) y (e i)) +
          v y ^ 2 * ‖fderiv ℝ η y‖ ^ 2 +
          (Metric.ball x ((k : ℝ) + 1)).indicator (fun _ => 2 * δ * smoothTransitionDerivBound * Mgrad) y := by
      intro y
      have hfd_w : fderiv ℝ w y = η y • fderiv ℝ v y + v y • fderiv ℝ η y := by
        have := (hη_C1.differentiable one_ne_zero y).hasFDerivAt.mul
          (hv_C1.differentiable one_ne_zero y).hasFDerivAt
        exact this.fderiv
      have hfd_w2 : fderiv ℝ w2 y = η y ^ 2 • fderiv ℝ v y + (2 * η y * v y) • fderiv ℝ η y := by
        have h1 : HasFDerivAt (fun z => η z ^ 2) ((2 * η y) • fderiv ℝ η y) y := by
          have := (hη_C1.differentiable one_ne_zero y).hasFDerivAt.pow 2
          simpa [pow_one, mul_comm] using this
        have h2 : HasFDerivAt w2 (η y ^ 2 • fderiv ℝ v y + v y • ((2 * η y) • fderiv ℝ η y)) y :=
          h1.mul (hv_C1.differentiable one_ne_zero y).hasFDerivAt
        rw [h2.fderiv]
        ext z; simp [smul_eq_mul]; ring
      rw [norm_clm_sq_eq_sum (fderiv ℝ w y), norm_clm_sq_eq_sum (fderiv ℝ η y)]
      by_cases hyC0 : y ∈ C0
      · have hfd_vy : fderiv ℝ v y = psiDeltaDeriv δ (u y) • fderiv ℝ (u : Space d → ℝ) y := by
          rw [hv_fderiv y]; simp [hyC0]
        set p := psiDeltaDeriv δ (u y)
        have hp0 : 0 ≤ p := psiDeltaDeriv_nonneg hδ
        have hp1 : p ≤ 1 := psiDeltaDeriv_le_one hδ
        have hdiff_id :
            (∑ i : Fin d, (fderiv ℝ w y (e i)) ^ 2) -
            (∑ i : Fin d, fderiv ℝ w2 y (e i) * fderiv ℝ (u : Space d → ℝ) y (e i)) -
            v y ^ 2 * (∑ i : Fin d, (fderiv ℝ η y (e i)) ^ 2) =
            η y ^ 2 * (p ^ 2 - p) * (∑ i : Fin d, (fderiv ℝ (u : Space d → ℝ) y (e i)) ^ 2) +
            2 * η y * v y * (p - 1) *
              (∑ i : Fin d, fderiv ℝ η y (e i) * fderiv ℝ (u : Space d → ℝ) y (e i)) := by
          simp_rw [hfd_w, hfd_w2, hfd_vy, add_apply, smul_apply, smul_eq_mul]
          rw [Finset.mul_sum, Finset.mul_sum, Finset.mul_sum, ← Finset.sum_sub_distrib,
            ← Finset.sum_sub_distrib, ← Finset.sum_add_distrib]
          refine Finset.sum_congr rfl fun i _ => ?_
          ring
        have hterm1_le : η y ^ 2 * (p ^ 2 - p) *
            (∑ i : Fin d, (fderiv ℝ (u : Space d → ℝ) y (e i)) ^ 2) ≤ 0 := by
          have hsum_nn : 0 ≤ ∑ i : Fin d, (fderiv ℝ (u : Space d → ℝ) y (e i)) ^ 2 :=
            Finset.sum_nonneg fun i _ => sq_nonneg _
          have hp_le : p ^ 2 - p ≤ 0 := by nlinarith
          have h1 : η y ^ 2 * (p ^ 2 - p) ≤ 0 := mul_nonpos_of_nonneg_of_nonpos (sq_nonneg _) hp_le
          exact mul_nonpos_of_nonpos_of_nonneg h1 hsum_nn
        have hterm2_le : 2 * η y * v y * (p - 1) *
            (∑ i : Fin d, fderiv ℝ η y (e i) * fderiv ℝ (u : Space d → ℝ) y (e i)) ≤
            (Metric.ball x ((k : ℝ) + 1)).indicator
              (fun _ => 2 * δ * smoothTransitionDerivBound * Mgrad) y := by
          by_cases hyB : y ∈ Metric.ball x ((k : ℝ) + 1)
          · rw [Set.indicator_of_mem hyB]
            by_cases h2δ : 2 * δ ≤ u y
            · have hp_eq : p = 1 := psiDeltaDeriv_eq_one_of_ge hδ h2δ
              rw [hp_eq, sub_self, mul_zero, zero_mul]
              have := hMgrad.1; have := smoothTransitionDerivBound_pos.le; positivity
            · push Not at h2δ
              have hvy_le : |v y| ≤ δ := by
                have hvy0 : 0 ≤ v y := by simp [v, hyC0, psiDelta_nonneg hδ]
                rw [abs_of_nonneg hvy0]
                simpa [v, hyC0] using psiDelta_le_delta_of_le_two_delta hδ h2δ.le
              have hη_le : |η y| ≤ 1 := by
                rw [abs_of_nonneg (ballCutoff_nonneg x k y)]
                exact ballCutoff_le_one x k y
              have hp_abs : |p - 1| ≤ 1 := by rw [abs_le]; constructor <;> linarith
              have hinner_le : |∑ i : Fin d, fderiv ℝ η y (e i) *
                  fderiv ℝ (u : Space d → ℝ) y (e i)| ≤ smoothTransitionDerivBound * Mgrad := by
                rw [sum_fderiv_mul_eq_inner]
                calc |inner ℝ ((InnerProductSpace.toDual ℝ (Space d)).symm (fderiv ℝ η y))
                        ((InnerProductSpace.toDual ℝ (Space d)).symm (fderiv ℝ (u : Space d → ℝ) y))|
                    ≤ ‖(InnerProductSpace.toDual ℝ (Space d)).symm (fderiv ℝ η y)‖ *
                        ‖(InnerProductSpace.toDual ℝ (Space d)).symm (fderiv ℝ (u : Space d → ℝ) y)‖ :=
                      abs_real_inner_le_norm _ _
                  _ = ‖fderiv ℝ η y‖ * ‖fderiv ℝ (u : Space d → ℝ) y‖ := by
                      rw [(InnerProductSpace.toDual ℝ (Space d)).symm.norm_map,
                        (InnerProductSpace.toDual ℝ (Space d)).symm.norm_map]
                  _ ≤ smoothTransitionDerivBound * Mgrad :=
                      mul_le_mul (norm_fderiv_ballCutoff_le x hk y)
                        (hMgrad.2 y (Metric.ball_subset_closedBall hyB))
                        (norm_nonneg _) smoothTransitionDerivBound_pos.le
              calc 2 * η y * v y * (p - 1) *
                      (∑ i : Fin d, fderiv ℝ η y (e i) * fderiv ℝ (u : Space d → ℝ) y (e i))
                  ≤ |2 * η y * v y * (p - 1) *
                      (∑ i : Fin d, fderiv ℝ η y (e i) * fderiv ℝ (u : Space d → ℝ) y (e i))| :=
                    le_abs_self _
                _ = 2 * |η y| * |v y| * |p - 1| *
                      |∑ i : Fin d, fderiv ℝ η y (e i) * fderiv ℝ (u : Space d → ℝ) y (e i)| := by
                    simp [abs_mul]
                _ ≤ 2 * 1 * δ * 1 * (smoothTransitionDerivBound * Mgrad) := by
                    have hM0 := hMgrad.1
                    have hB0 := smoothTransitionDerivBound_pos.le
                    have h1 : 2 * |η y| * |v y| * |p - 1| ≤ 2 * 1 * δ * 1 := by
                      gcongr
                    exact mul_le_mul h1 hinner_le (abs_nonneg _) (by positivity)
                _ = 2 * δ * smoothTransitionDerivBound * Mgrad := by ring
          · rw [Set.indicator_of_notMem hyB]
            have hη0 : η y = 0 := ballCutoff_eq_zero x k hyB
            simp [hη0]
        linarith
      · have hv0 : v y = 0 := by simp [v, hyC0]
        have hfd_v0 : fderiv ℝ v y = 0 := by rw [hv_fderiv y]; simp [hyC0]
        have hfd_w0 : fderiv ℝ w y = 0 := by rw [hfd_w, hv0, hfd_v0]; simp
        have hfd_w20 : fderiv ℝ w2 y = 0 := by rw [hfd_w2, hv0, hfd_v0]; simp
        simp only [hfd_w0, hfd_w20, hv0, zero_apply, sq, zero_mul,
          Finset.sum_const_zero, add_zero, zero_add]
        exact Set.indicator_nonneg (fun _ _ => by
          have := hMgrad.1; have := smoothTransitionDerivBound_pos.le; positivity) y
    -- Integrate `hpt` over `Space d`.
    have hK_ball : IsCompact (Metric.closedBall x ((k : ℝ) + 1)) := isCompact_closedBall _ _
    have hInt_dw : Integrable (fun y : Space d => ‖fderiv ℝ w y‖ ^ 2) := by
      have hcs : HasCompactSupport (fun y : Space d => ‖fderiv ℝ w y‖ ^ 2) := by
        refine HasCompactSupport.of_support_subset_isCompact hK_ball ?_
        intro y hy
        rw [Function.mem_support] at hy
        by_contra hyB
        have hyB' : y ∉ Metric.ball x ((k : ℝ) + 1) := fun h => hyB (Metric.ball_subset_closedBall h)
        have hfd0 : fderiv ℝ w y = 0 := by
          have hfd_w : HasFDerivAt w (η y • fderiv ℝ v y + v y • fderiv ℝ η y) y :=
            (hη_C1.differentiable one_ne_zero y).hasFDerivAt.mul
              (hv_C1.differentiable one_ne_zero y).hasFDerivAt
          have hη0 : η y = 0 := ballCutoff_eq_zero x k hyB'
          have hdη0 : fderiv ℝ η y = 0 := fderiv_ballCutoff_eq_zero_of_notMem x hk hyB'
          rw [hfd_w.fderiv, hη0, hdη0]; simp
        exact hy (by simp [hfd0])
      exact ((hw_C1.continuous_fderiv one_ne_zero).norm.pow 2).integrable_of_hasCompactSupport hcs
    have hInt_ibp : Integrable (fun y : Space d =>
        ∑ i : Fin d, fderiv ℝ w2 y (e i) * fderiv ℝ (u : Space d → ℝ) y (e i)) := by
      refine integrable_finsetSum _ fun i _ => ?_
      have hcont : Continuous (fun y => fderiv ℝ w2 y (e i) * fderiv ℝ (u : Space d → ℝ) y (e i)) :=
        ((hw2_C1.continuous_fderiv one_ne_zero).clm_apply continuous_const).mul
          ((hu_smooth.continuous_fderiv (by simp)).clm_apply continuous_const)
      have hcs : HasCompactSupport (fun y => fderiv ℝ w2 y (e i) * fderiv ℝ (u : Space d → ℝ) y (e i)) := by
        refine HasCompactSupport.of_support_subset_isCompact hK_ball ?_
        intro y hy
        rw [Function.mem_support] at hy
        by_contra hyB
        have hyB' : y ∉ Metric.ball x ((k : ℝ) + 1) := fun h => hyB (Metric.ball_subset_closedBall h)
        have h1 : HasFDerivAt (fun z => η z ^ 2) ((2 * η y) • fderiv ℝ η y) y := by
          have := (hη_C1.differentiable one_ne_zero y).hasFDerivAt.pow 2
          simpa [pow_one, mul_comm] using this
        have h2 : HasFDerivAt w2 (η y ^ 2 • fderiv ℝ v y + v y • ((2 * η y) • fderiv ℝ η y)) y :=
          h1.mul (hv_C1.differentiable one_ne_zero y).hasFDerivAt
        have hfd0 : fderiv ℝ w2 y = 0 := by
          have hη0 : η y = 0 := ballCutoff_eq_zero x k hyB'
          have hdη0 : fderiv ℝ η y = 0 := fderiv_ballCutoff_eq_zero_of_notMem x hk hyB'
          rw [h2.fderiv, hη0, hdη0]; simp
        exact hy (by simp [hfd0])
      exact hcont.integrable_of_hasCompactSupport hcs
    have hInt_gradη : Integrable (fun y : Space d => v y ^ 2 * ‖fderiv ℝ η y‖ ^ 2) := by
      have hcont : Continuous (fun y => v y ^ 2 * ‖fderiv ℝ η y‖ ^ 2) :=
        (hv_C1.continuous.pow 2).mul ((hη_C1.continuous_fderiv one_ne_zero).norm.pow 2)
      have hcs : HasCompactSupport (fun y => v y ^ 2 * ‖fderiv ℝ η y‖ ^ 2) := by
        refine HasCompactSupport.of_support_subset_isCompact hK_ball ?_
        intro y hy
        rw [Function.mem_support] at hy
        by_contra hyB
        have hyB' : y ∉ Metric.ball x ((k : ℝ) + 1) := fun h => hyB (Metric.ball_subset_closedBall h)
        have hdη0 : fderiv ℝ η y = 0 := fderiv_ballCutoff_eq_zero_of_notMem x hk hyB'
        exact hy (by simp [hdη0])
      exact hcont.integrable_of_hasCompactSupport hcs
    have hInt_err : Integrable (fun y : Space d =>
        (Metric.ball x ((k : ℝ) + 1)).indicator
          (fun _ => 2 * δ * smoothTransitionDerivBound * Mgrad) y) :=
      (integrableOn_const (by exact measure_ball_lt_top.ne)).integrable_indicator measurableSet_ball
    have hgrad_le : ∫ y : Space d, ‖fderiv ℝ w y‖ ^ 2 ≤
        (1 + smoothTransitionDerivBound ^ 2) *
          (∫ y in Metric.ball x ((k : ℝ) + 1), C0.indicator (fun z => u z ^ 2) y) + δ * K_err := by
      have hmono : ∫ y : Space d, ‖fderiv ℝ w y‖ ^ 2 ≤
          (- ∫ y : Space d, w2 y * (Δ (u : Space d → ℝ)) y) +
          (∫ y : Space d, v y ^ 2 * ‖fderiv ℝ η y‖ ^ 2) +
          (∫ y : Space d, (Metric.ball x ((k : ℝ) + 1)).indicator
            (fun _ => 2 * δ * smoothTransitionDerivBound * Mgrad) y) := by
        let f1 : Space d → ℝ := fun z => ∑ i : Fin d, fderiv ℝ w2 z (e i) * fderiv ℝ (u : Space d → ℝ) z (e i)
        let f2 : Space d → ℝ := fun z => v z ^ 2 * ‖fderiv ℝ η z‖ ^ 2
        let f3 : Space d → ℝ := (Metric.ball x ((k : ℝ) + 1)).indicator
          (fun _ => 2 * δ * smoothTransitionDerivBound * Mgrad)
        have h1 : ∫ y : Space d, ‖fderiv ℝ w y‖ ^ 2 ≤ ∫ y : Space d, (f1 y + f2 y) + f3 y :=
          integral_mono hInt_dw ((hInt_ibp.add hInt_gradη).add hInt_err) hpt
        have h2 : ∫ y : Space d, (f1 y + f2 y) + f3 y =
            (∫ y : Space d, f1 y) + (∫ y : Space d, f2 y) + (∫ y : Space d, f3 y) := by
          have ha : ∫ y : Space d, (f1 y + f2 y) + f3 y =
              (∫ y : Space d, f1 y + f2 y) + ∫ y : Space d, f3 y :=
            integral_add (f := fun z => f1 z + f2 z) (g := f3) (hInt_ibp.add hInt_gradη) hInt_err
          have hb : ∫ y : Space d, f1 y + f2 y = (∫ y : Space d, f1 y) + ∫ y : Space d, f2 y :=
            integral_add (f := f1) (g := f2) hInt_ibp hInt_gradη
          rw [ha, hb]
        rw [h2] at h1
        have hf1 : ∫ y : Space d, f1 y = - ∫ y : Space d, w2 y * (Δ (u : Space d → ℝ)) y := hibp
        rwa [hf1] at h1
      have hterm1 : - ∫ y : Space d, w2 y * (Δ (u : Space d → ℝ)) y ≤
          ∫ y in Metric.ball x ((k : ℝ) + 1), C0.indicator (fun z => u z ^ 2) y := by
        rw [← integral_neg]
        have hrew : (fun y : Space d => -(w2 y * (Δ (u : Space d → ℝ)) y)) =
            (Metric.ball x ((k : ℝ) + 1)).indicator (fun y => w2 y * u y) := by
          ext y
          by_cases hyB : y ∈ Metric.ball x ((k : ℝ) + 1)
          · rw [Set.indicator_of_mem hyB, ← mul_neg, hu_helm y]
          · rw [Set.indicator_of_notMem hyB]
            have hη0 : η y = 0 := ballCutoff_eq_zero x k hyB
            simp [w2, hη0]
        rw [hrew, integral_indicator measurableSet_ball]
        refine setIntegral_mono_on ?_ ?_ measurableSet_ball fun y _ => ?_
        · exact ((hw2_C1.continuous.mul u.continuous).continuousOn.integrableOn_compact
            (isCompact_closedBall x ((k : ℝ) + 1))).mono_set Metric.ball_subset_closedBall
        · have hu2_int : IntegrableOn (fun y => u y ^ 2) (Metric.ball x ((k : ℝ) + 1)) :=
            ((u.continuous.pow 2).continuousOn.integrableOn_compact
              (isCompact_closedBall x ((k : ℝ) + 1))).mono_set Metric.ball_subset_closedBall
          exact hu2_int.indicator hC0_open.measurableSet
        · by_cases hyC0 : y ∈ C0
          · rw [Set.indicator_of_mem hyC0]
            have hη1 : η y ^ 2 ≤ 1 := by
              have h0 := ballCutoff_nonneg x k y; have h1 := ballCutoff_le_one x k y; nlinarith
            have hvy_le : v y ≤ u y := by
              simpa [v, hyC0] using psiDelta_le_self hδ (hu_pos y hyC0).le
            have hvy_nn : 0 ≤ v y := by simpa [v, hyC0] using psiDelta_nonneg hδ
            have huy_pos : 0 ≤ u y := (hu_pos y hyC0).le
            calc w2 y * u y = η y ^ 2 * (v y * u y) := by simp [w2]; ring
              _ ≤ 1 * (u y * u y) := mul_le_mul hη1 (mul_le_mul_of_nonneg_right hvy_le huy_pos)
                  (mul_nonneg hvy_nn huy_pos) zero_le_one
              _ = u y ^ 2 := by ring
          · simp [w2, v, hyC0]
      have hterm2 : ∫ y : Space d, v y ^ 2 * ‖fderiv ℝ η y‖ ^ 2 ≤
          smoothTransitionDerivBound ^ 2 *
            ∫ y in Metric.ball x ((k : ℝ) + 1), C0.indicator (fun z => u z ^ 2) y := by
        have hrew : (fun y : Space d => v y ^ 2 * ‖fderiv ℝ η y‖ ^ 2) =
            (Metric.ball x ((k : ℝ) + 1)).indicator (fun y => v y ^ 2 * ‖fderiv ℝ η y‖ ^ 2) := by
          ext y
          by_cases hyB : y ∈ Metric.ball x ((k : ℝ) + 1)
          · rw [Set.indicator_of_mem hyB]
          · rw [Set.indicator_of_notMem hyB, fderiv_ballCutoff_eq_zero_of_notMem x hk hyB]
            simp
        rw [hrew, integral_indicator measurableSet_ball, ← integral_const_mul]
        refine setIntegral_mono_on ?_ ?_ measurableSet_ball fun y _ => ?_
        · exact (((hv_C1.continuous.pow 2).mul ((hη_C1.continuous_fderiv one_ne_zero).norm.pow 2)).continuousOn.integrableOn_compact
            (isCompact_closedBall x ((k : ℝ) + 1))).mono_set Metric.ball_subset_closedBall
        · have hu2_int : IntegrableOn (fun y => u y ^ 2) (Metric.ball x ((k : ℝ) + 1)) :=
            ((u.continuous.pow 2).continuousOn.integrableOn_compact
              (isCompact_closedBall x ((k : ℝ) + 1))).mono_set Metric.ball_subset_closedBall
          exact (hu2_int.indicator hC0_open.measurableSet).const_mul _
        · by_cases hyC0 : y ∈ C0
          · rw [Set.indicator_of_mem hyC0]
            have hvy_le : v y ^ 2 ≤ u y ^ 2 := by
              have h0 : 0 ≤ v y := by simp [v, hyC0, psiDelta_nonneg hδ]
              have h1 : v y ≤ u y := by simpa [v, hyC0] using psiDelta_le_self hδ (hu_pos y hyC0).le
              nlinarith
            have hgrad_le' : ‖fderiv ℝ η y‖ ^ 2 ≤ smoothTransitionDerivBound ^ 2 := by
              gcongr; exact norm_fderiv_ballCutoff_le x hk y
            calc v y ^ 2 * ‖fderiv ℝ η y‖ ^ 2
                ≤ u y ^ 2 * smoothTransitionDerivBound ^ 2 := by gcongr
              _ = smoothTransitionDerivBound ^ 2 * u y ^ 2 := mul_comm _ _
          · simp [v, hyC0]
      have hterm3 : ∫ y : Space d, (Metric.ball x ((k : ℝ) + 1)).indicator
          (fun _ => 2 * δ * smoothTransitionDerivBound * Mgrad) y = δ * K_err := by
        rw [integral_indicator measurableSet_ball, setIntegral_const, smul_eq_mul]
        dsimp [K_err]; ring
      calc ∫ y : Space d, ‖fderiv ℝ w y‖ ^ 2
          ≤ (- ∫ y : Space d, w2 y * (Δ (u : Space d → ℝ)) y) +
            (∫ y : Space d, v y ^ 2 * ‖fderiv ℝ η y‖ ^ 2) +
            (∫ y : Space d, (Metric.ball x ((k : ℝ) + 1)).indicator
              (fun _ => 2 * δ * smoothTransitionDerivBound * Mgrad) y) := hmono
        _ ≤ (∫ y in Metric.ball x ((k : ℝ) + 1), C0.indicator (fun z => u z ^ 2) y) +
            (smoothTransitionDerivBound ^ 2 *
              ∫ y in Metric.ball x ((k : ℝ) + 1), C0.indicator (fun z => u z ^ 2) y) +
            δ * K_err := by linarith
        _ = (1 + smoothTransitionDerivBound ^ 2) *
            (∫ y in Metric.ball x ((k : ℝ) + 1), C0.indicator (fun z => u z ^ 2) y) + δ * K_err := by
            ring
    have hw_sq_eq : ∫ y : Space d, w y ^ 2 =
        ∫ y in Metric.ball x ((k : ℝ) + 1), η y ^ 2 * C0.indicator (fun z => psiDelta δ (u z) ^ 2) y := by
      rw [← integral_indicator measurableSet_ball]
      congr 1; ext y
      by_cases hyB : y ∈ Metric.ball x ((k : ℝ) + 1)
      · rw [Set.indicator_of_mem hyB]
        by_cases hyC0 : y ∈ C0 <;> simp [w, v, hyC0, mul_pow]
      · rw [Set.indicator_of_notMem hyB]
        have hη0 : η y = 0 := ballCutoff_eq_zero x k hyB
        simp [w, hη0]
    rw [← hw_sq_eq]
    calc ∫ y : Space d, w y ^ 2
        ≤ C ^ 2 * (volume.real S) ^ ((2 : ℝ) / (d : ℝ)) * ∫ y : Space d, ‖fderiv ℝ w y‖ ^ 2 := hsob
      _ ≤ C ^ 2 * (volume.real S) ^ ((2 : ℝ) / (d : ℝ)) *
          ((1 + smoothTransitionDerivBound ^ 2) *
            (∫ y in Metric.ball x ((k : ℝ) + 1), C0.indicator (fun z => u z ^ 2) y) + δ * K_err) := by
          gcongr
  -- Send `δ = 1 / (m + 1) → 0` via DCT!
  have hu2_intB : IntegrableOn (fun y => C0.indicator (fun z => u z ^ 2) y) (Metric.ball x ((k : ℝ) + 1)) := by
    have h1 : IntegrableOn (fun y => u y ^ 2) (Metric.ball x ((k : ℝ) + 1)) :=
      ((u.continuous.pow 2).continuousOn.integrableOn_compact
        (isCompact_closedBall x ((k : ℝ) + 1))).mono_set Metric.ball_subset_closedBall
    exact h1.indicator hC0_open.measurableSet
  have htend_lhs : Tendsto (fun m : ℕ => ∫ y in Metric.ball x ((k : ℝ) + 1),
      η y ^ 2 * C0.indicator (fun z => psiDelta (1 / ((m : ℝ) + 1)) (u z) ^ 2) y)
      atTop (𝓝 (∫ y in Metric.ball x ((k : ℝ) + 1), η y ^ 2 * C0.indicator (fun z => u z ^ 2) y)) := by
    refine tendsto_integral_of_dominated_convergence (fun y => C0.indicator (fun z => u z ^ 2) y)
      ?_ hu2_intB ?_ ?_
    · intro m
      have hm : (0 : ℝ) < 1 / ((m : ℝ) + 1) := by positivity
      exact ((hη_C1.continuous.pow 2).aestronglyMeasurable).mul
        ((((contDiff_psiDelta hm).continuous.comp u.continuous).pow 2).aestronglyMeasurable.indicator
          hC0_open.measurableSet)
    · intro m
      have hm : (0 : ℝ) < 1 / ((m : ℝ) + 1) := by positivity
      refine ae_of_all _ fun y => ?_
      by_cases hyC0 : y ∈ C0
      · simp only [Set.indicator_of_mem hyC0, Real.norm_eq_abs]
        rw [abs_of_nonneg (mul_nonneg (sq_nonneg _) (sq_nonneg _))]
        have hη1 : η y ^ 2 ≤ 1 := by
          have h0 := ballCutoff_nonneg x k y; have h1 := ballCutoff_le_one x k y; nlinarith
        have h0 := psiDelta_nonneg (t := u y) hm
        have h1 := psiDelta_le_self hm (hu_pos y hyC0).le
        calc η y ^ 2 * psiDelta (1 / ((m : ℝ) + 1)) (u y) ^ 2
            ≤ 1 * u y ^ 2 := mul_le_mul hη1 (by nlinarith) (sq_nonneg _) zero_le_one
          _ = u y ^ 2 := one_mul _
      · simp [hyC0]
    · refine ae_of_all _ fun y => ?_
      by_cases hyC0 : y ∈ C0
      · simp only [Set.indicator_of_mem hyC0]
        have hlim : Tendsto (fun m : ℕ => psiDelta (1 / ((m : ℝ) + 1)) (u y)) atTop (𝓝 (u y)) := by
          refine tendsto_of_tendsto_of_tendsto_of_le_of_le
            (g := fun m : ℕ => u y - 2 * (1 / ((m : ℝ) + 1))) (h := fun _ => u y)
            ?_ tendsto_const_nhds
            (fun m => self_sub_two_delta_le_psiDelta (by positivity))
            (fun m => psiDelta_le_self (by positivity) (hu_pos y hyC0).le)
          simpa using tendsto_const_nhds.sub
            ((tendsto_one_div_add_atTop_nhds_zero_nat (𝕜 := ℝ)).const_mul 2)
        exact tendsto_const_nhds.mul (hlim.pow 2)
      · simp [hyC0]
  have htend_rhs : Tendsto (fun m : ℕ =>
      C ^ 2 * (volume.real S) ^ ((2 : ℝ) / (d : ℝ)) *
        ((1 + smoothTransitionDerivBound ^ 2) *
          (∫ y in Metric.ball x ((k : ℝ) + 1), C0.indicator (fun z => u z ^ 2) y) +
          (1 / ((m : ℝ) + 1)) * K_err))
      atTop (𝓝 (C ^ 2 * (volume.real S) ^ ((2 : ℝ) / (d : ℝ)) *
        ((1 + smoothTransitionDerivBound ^ 2) *
          (∫ y in Metric.ball x ((k : ℝ) + 1), C0.indicator (fun z => u z ^ 2) y)))) := by
    have h0 : Tendsto (fun m : ℕ => (1 / ((m : ℝ) + 1)) * K_err) atTop (𝓝 0) := by
      simpa using (tendsto_one_div_add_atTop_nhds_zero_nat (𝕜 := ℝ)).mul_const K_err
    have h1 := (tendsto_const_nhds (x := (1 + smoothTransitionDerivBound ^ 2) *
        (∫ y in Metric.ball x ((k : ℝ) + 1), C0.indicator (fun z => u z ^ 2) y))).add h0
    rw [add_zero] at h1
    exact tendsto_const_nhds.mul h1
  have hlim_le := le_of_tendsto_of_tendsto htend_lhs htend_rhs
    (Eventually.of_forall fun m => hstep (1 / ((m : ℝ) + 1)) (by positivity))
  -- Compare LHS to `∫_{B(x, k)} C0.indicator (u^2)` and bound the constant `≤ 1/10`!
  have hcoeff_le : C ^ 2 * (volume.real S) ^ ((2 : ℝ) / (d : ℝ)) *
      (1 + smoothTransitionDerivBound ^ 2) ≤ 1 / 10 := by
    have hd_pos : (0 : ℝ) < d := Nat.cast_pos.2 (by omega)
    have hpow : (volume.real S) ^ ((2 : ℝ) / (d : ℝ)) ≤
        (caccioppoliVolThresh d) ^ ((2 : ℝ) / (d : ℝ)) :=
      Real.rpow_le_rpow ENNReal.toReal_nonneg hS_vol (div_nonneg (by norm_num) hd_pos.le)
    have hB_pos : (0 : ℝ) < 1 + smoothTransitionDerivBound ^ 2 := by
      have := sq_nonneg smoothTransitionDerivBound; linarith
    have hden_pos : (0 : ℝ) < 10 * C ^ 2 * (1 + smoothTransitionDerivBound ^ 2) :=
      mul_pos (mul_pos (by norm_num) (sq_pos_of_pos hC_pos)) hB_pos
    have hrpow_id : (caccioppoliVolThresh d) ^ ((2 : ℝ) / (d : ℝ)) =
        1 / (10 * C ^ 2 * (1 + smoothTransitionDerivBound ^ 2)) := by
      change ((1 / (10 * C ^ 2 * (1 + smoothTransitionDerivBound ^ 2))) ^ ((d : ℝ) / 2)) ^
          ((2 : ℝ) / (d : ℝ)) = _
      rw [← Real.rpow_mul (one_div_nonneg.2 hden_pos.le),
        show (d : ℝ) / 2 * ((2 : ℝ) / (d : ℝ)) = 1 by field_simp [hd_pos.ne'],
        Real.rpow_one]
    rw [hrpow_id] at hpow
    calc C ^ 2 * (volume.real S) ^ ((2 : ℝ) / (d : ℝ)) * (1 + smoothTransitionDerivBound ^ 2)
        ≤ C ^ 2 * (1 / (10 * C ^ 2 * (1 + smoothTransitionDerivBound ^ 2))) *
            (1 + smoothTransitionDerivBound ^ 2) :=
          mul_le_mul_of_nonneg_right
            (mul_le_mul_of_nonneg_left hpow (sq_nonneg C)) hB_pos.le
      _ = 1 / 10 := by field_simp [hC_pos.ne', hB_pos.ne']
  have hlhs_ge : ∫ y in Metric.ball x (k : ℝ), C0.indicator (fun z => u z ^ 2) y ≤
      ∫ y in Metric.ball x ((k : ℝ) + 1), η y ^ 2 * C0.indicator (fun z => u z ^ 2) y := by
    have hsub : Metric.ball x (k : ℝ) ⊆ Metric.ball x ((k : ℝ) + 1) :=
      Metric.ball_subset_ball (by linarith)
    have hInt_ηu : IntegrableOn (fun y => η y ^ 2 * C0.indicator (fun z => u z ^ 2) y)
        (Metric.ball x ((k : ℝ) + 1)) := by
      refine hu2_intB.mono' (((hη_C1.continuous.pow 2).aestronglyMeasurable).mul hu2_intB.aestronglyMeasurable) ?_
      refine ae_of_all _ fun y => ?_
      have hη1 : η y ^ 2 ≤ 1 := by
        have h0 := ballCutoff_nonneg x k y; have h1 := ballCutoff_le_one x k y; nlinarith
      rw [Real.norm_eq_abs, abs_mul, abs_of_nonneg (sq_nonneg _),
        abs_of_nonneg (Set.indicator_nonneg (fun _ _ => sq_nonneg _) y)]
      calc η y ^ 2 * C0.indicator (fun z => u z ^ 2) y
          ≤ 1 * C0.indicator (fun z => u z ^ 2) y :=
            mul_le_mul_of_nonneg_right hη1 (Set.indicator_nonneg (fun _ _ => sq_nonneg _) y)
        _ = C0.indicator (fun z => u z ^ 2) y := one_mul _
    calc ∫ y in Metric.ball x (k : ℝ), C0.indicator (fun z => u z ^ 2) y
        = ∫ y in Metric.ball x (k : ℝ), η y ^ 2 * C0.indicator (fun z => u z ^ 2) y := by
          refine setIntegral_congr_fun measurableSet_ball fun y hy => ?_
          simp [η, ballCutoff_eq_one x k hy]
      _ ≤ ∫ y in Metric.ball x ((k : ℝ) + 1), η y ^ 2 * C0.indicator (fun z => u z ^ 2) y :=
          setIntegral_mono_set hInt_ηu
            (ae_of_all _ fun y => mul_nonneg (sq_nonneg _) (Set.indicator_nonneg (fun _ _ => sq_nonneg _) y))
            hsub.eventuallySubset
  calc ∫ y in Metric.ball x (k : ℝ), C0.indicator (fun z => u z ^ 2) y
      ≤ ∫ y in Metric.ball x ((k : ℝ) + 1), η y ^ 2 * C0.indicator (fun z => u z ^ 2) y := hlhs_ge
    _ ≤ C ^ 2 * (volume.real S) ^ ((2 : ℝ) / (d : ℝ)) * (1 + smoothTransitionDerivBound ^ 2) *
          ∫ y in Metric.ball x ((k : ℝ) + 1), C0.indicator (fun z => u z ^ 2) y := by
        linarith
    _ ≤ (1 / 10 : ℝ) * ∫ y in Metric.ball x ((k : ℝ) + 1), C0.indicator (fun z => u z ^ 2) y := by
        gcongr
        exact setIntegral_nonneg measurableSet_ball fun y _ =>
          Set.indicator_nonneg (fun _ _ => sq_nonneg _) y

/-- Iterated exponential `L²` decay on `C0` at distance `R` from the origin. -/
theorem l2_decay_nodalDomain {d : ℕ} (hd : 3 ≤ d) {F : Field d}
    (hF_smooth : ContDiff ℝ ∞ (F : Space d → ℝ))
    (hF_helm : ∀ z : Space d, -(Δ (F : Space d → ℝ)) z = F z)
    {C0 : Set (Space d)} (hC0 : C0 ∈ nodalDomains univ F)
    {R0 R : ℕ} (hvol : volume (C0 \ Metric.ball (0 : Space d) (R0 : ℝ)) ≤
      ENNReal.ofReal (caccioppoliVolThresh d))
    (hR : R0 + 10 ≤ R) {x : Space d} (hx : x ∈ Metric.sphere (0 : Space d) (R : ℝ)) :
    ∫ y in Metric.ball x 1, C0.indicator (fun z => F z ^ 2) y ≤
      (1 / 10 : ℝ) ^ (R - R0 - 2) * ∫ y in Metric.ball (0 : Space d) (2 * (R : ℝ)), F y ^ 2 := by
  have hx_norm : ‖x‖ = (R : ℝ) := by simpa [Metric.mem_sphere, dist_zero_right] using hx
  let m : ℕ := R - R0 - 2
  have hiter : ∀ j : ℕ, j ≤ m →
      ∫ y in Metric.ball x 1, C0.indicator (fun z => F z ^ 2) y ≤
        (1 / 10 : ℝ) ^ j * ∫ y in Metric.ball x ((j + 1 : ℕ) : ℝ), C0.indicator (fun z => F z ^ 2) y := by
    intro j
    induction j with
    | zero => intro _; simp
    | succ j ih =>
      intro hj
      have hj_le : j ≤ m := Nat.le_of_succ_le hj
      have hstep := l2_decay_step_nodalDomain hd hF_smooth hF_helm hC0 hvol (x := x)
        (k := j + 1) (by omega) (by
          rw [hx_norm]
          have : R0 + (j + 1) + 1 < R := by omega
          exact_mod_cast this)
      have hih := ih hj_le
      calc ∫ y in Metric.ball x 1, C0.indicator (fun z => F z ^ 2) y
          ≤ (1 / 10 : ℝ) ^ j * ∫ y in Metric.ball x ((j + 1 : ℕ) : ℝ),
              C0.indicator (fun z => F z ^ 2) y := hih
        _ ≤ (1 / 10 : ℝ) ^ j * ((1 / 10 : ℝ) *
              ∫ y in Metric.ball x (((j + 1 : ℕ) : ℝ) + 1), C0.indicator (fun z => F z ^ 2) y) := by
            gcongr
        _ = (1 / 10 : ℝ) ^ (j + 1) *
              ∫ y in Metric.ball x (((j + 1 + 1 : ℕ) : ℝ)), C0.indicator (fun z => F z ^ 2) y := by
            push_cast; ring
  have h1 := hiter m le_rfl
  have hball_sub : Metric.ball x ((m + 1 : ℕ) : ℝ) ⊆ Metric.ball (0 : Space d) (2 * (R : ℝ)) := by
    intro y hy
    rw [Metric.mem_ball, dist_eq_norm] at hy
    rw [Metric.mem_ball, dist_zero_right]
    have hm_lt : ((m + 1 : ℕ) : ℝ) ≤ (R : ℝ) := by exact_mod_cast (show m + 1 ≤ R by omega)
    have htri : ‖y‖ ≤ ‖y - x‖ + ‖x‖ := by
      have := norm_add_le (y - x) x; simpa using this
    linarith
  have hF2_int : IntegrableOn (fun y => F y ^ 2) (Metric.ball (0 : Space d) (2 * (R : ℝ))) :=
    ((F.continuous.pow 2).continuousOn.integrableOn_compact
      (isCompact_closedBall 0 (2 * (R : ℝ)))).mono_set Metric.ball_subset_closedBall
  have hC0_open : IsOpen C0 := (nodalDomain_props isOpen_univ hC0).1
  have h2 : ∫ y in Metric.ball x ((m + 1 : ℕ) : ℝ), C0.indicator (fun z => F z ^ 2) y ≤
      ∫ y in Metric.ball (0 : Space d) (2 * (R : ℝ)), F y ^ 2 := by
    calc ∫ y in Metric.ball x ((m + 1 : ℕ) : ℝ), C0.indicator (fun z => F z ^ 2) y
        ≤ ∫ y in Metric.ball x ((m + 1 : ℕ) : ℝ), F y ^ 2 := by
          refine setIntegral_mono_on ((hF2_int.mono_set hball_sub).indicator hC0_open.measurableSet)
            (hF2_int.mono_set hball_sub) measurableSet_ball fun y _ => ?_
          by_cases hy : y ∈ C0 <;> simp [hy, sq_nonneg]
      _ ≤ ∫ y in Metric.ball (0 : Space d) (2 * (R : ℝ)), F y ^ 2 :=
          setIntegral_mono_set hF2_int (ae_of_all _ fun y => sq_nonneg _) hball_sub.eventuallySubset
  calc ∫ y in Metric.ball x 1, C0.indicator (fun z => F z ^ 2) y
      ≤ (1 / 10 : ℝ) ^ m * ∫ y in Metric.ball x ((m + 1 : ℕ) : ℝ), C0.indicator (fun z => F z ^ 2) y := h1
    _ ≤ (1 / 10 : ℝ) ^ m * ∫ y in Metric.ball (0 : Space d) (2 * (R : ℝ)), F y ^ 2 := by gcongr

end SobolevCaccioppoli

section HelmholtzRegularity

open scoped Classical

/-! ### Part 2.1: Directional 2nd derivative & Radial Laplacian -/

lemma iteratedFDeriv_two_diag_eq_deriv_deriv {d : ℕ} {f : Space d → ℝ} {y v : Space d}
    (hf : ContDiffAt ℝ 2 f y) :
    iteratedFDeriv ℝ 2 f y ![v, v] = deriv (deriv (fun t : ℝ => f (y + t • v))) 0 := by
  have hline_cont : Continuous (fun t : ℝ => y + t • v) := by fun_prop
  have hline_deriv : ∀ t : ℝ, HasDerivAt (fun s : ℝ => y + s • v) v t := fun t => by
    simpa using ((hasDerivAt_id t).smul_const v).const_add y
  obtain ⟨U₀, hU₀, hU₀_C2⟩ := hf.contDiffOn (m := 2) le_rfl (by simp)
  obtain ⟨U, hUU₀, hU_open, hUy⟩ := mem_nhds_iff.1 hU₀
  have hU_C2 : ContDiffOn ℝ 2 f U := hU₀_C2.mono hUU₀
  have h0U : (0 : ℝ) ∈ (fun t : ℝ => y + t • v) ⁻¹' U := by simpa using hUy
  have hpre_open : IsOpen ((fun t : ℝ => y + t • v) ⁻¹' U) := hU_open.preimage hline_cont
  have hderiv1 : deriv (fun t : ℝ => f (y + t • v)) =ᶠ[𝓝 0]
      fun t : ℝ => fderiv ℝ f (y + t • v) v := by
    filter_upwards [hpre_open.mem_nhds h0U] with t ht
    have hdiff : DifferentiableAt ℝ f (y + t • v) :=
      ((hU_C2.of_le one_le_two).differentiableOn one_ne_zero _ ht).differentiableAt
        (hU_open.mem_nhds ht)
    exact (hdiff.hasFDerivAt.comp_hasDerivAt t (hline_deriv t)).deriv
  rw [hderiv1.deriv_eq]
  have hfd_diff : DifferentiableAt ℝ (fderiv ℝ f) y := by
    have hC1 : ContDiffOn ℝ 1 (fderiv ℝ f) U := by
      refine (hU_C2.fderivWithin hU_open.uniqueDiffOn (by norm_num)).congr fun z hz => ?_
      exact (fderivWithin_of_isOpen hU_open hz).symm
    exact (hC1.differentiableOn one_ne_zero y hUy).differentiableAt (hU_open.mem_nhds hUy)
  have hcomp : HasDerivAt (fun t : ℝ => fderiv ℝ f (y + t • v))
      (fderiv ℝ (fderiv ℝ f) y v) 0 := by
    have hfd0 : HasFDerivAt (fderiv ℝ f) (fderiv ℝ (fderiv ℝ f) y) (y + (0 : ℝ) • v) := by
      simpa using hfd_diff.hasFDerivAt
    exact hfd0.comp_hasDerivAt 0 (hline_deriv 0)
  have happ : HasDerivAt (fun t : ℝ => fderiv ℝ f (y + t • v) v)
      ((fderiv ℝ (fderiv ℝ f) y v) v) 0 := by
    simpa using hcomp.clm_apply (hasDerivAt_const 0 v)
  rw [happ.deriv, iteratedFDeriv_two_apply]
  simp

lemma radial_laplacian {d : ℕ} {g : ℝ → ℝ} (hg : ContDiffOn ℝ 2 g (Ioi 0))
    {y : Space d} (hy : y ≠ 0) :
    Δ (fun z : Space d => g ‖z‖) y =
      deriv (deriv g) ‖y‖ + ((d : ℝ) - 1) / ‖y‖ * deriv g ‖y‖ := by
  let e := EuclideanSpace.basisFun (Fin d) ℝ
  rw [InnerProductSpace.laplacian_eq_iteratedFDeriv_orthonormalBasis _ e]
  have hr_pos : 0 < ‖y‖ := norm_pos_iff.2 hy
  have hF_C2 : ContDiffAt ℝ 2 (fun z : Space d => g ‖z‖) y :=
    (hg.contDiffAt (isOpen_Ioi.mem_nhds hr_pos)).comp y (contDiffAt_norm ℝ hy)
  have hterm : ∀ i : Fin d,
      iteratedFDeriv ℝ 2 (fun z : Space d => g ‖z‖) y ![e i, e i] =
        deriv (deriv g) ‖y‖ * (y i / ‖y‖) ^ 2 +
        deriv g ‖y‖ * (1 / ‖y‖ - (y i) ^ 2 / ‖y‖ ^ 3) := by
    intro i
    rw [iteratedFDeriv_two_diag_eq_deriv_deriv hF_C2]
    let r : ℝ → ℝ := fun t => ‖y + t • e i‖
    have hr_sq : ∀ t : ℝ, r t ^ 2 = ‖y‖ ^ 2 + 2 * t * y i + t ^ 2 := fun t => by
      have h1 : ‖y + t • e i‖ ^ 2 = ‖y‖ ^ 2 + 2 * inner ℝ y (t • e i) + ‖t • e i‖ ^ 2 :=
        norm_add_sq_real y (t • e i)
      have h2 : inner ℝ y (t • e i) = t * y i := by
        rw [inner_smul_right, EuclideanSpace.inner_basisFun_real]
      have h3 : ‖t • e i‖ ^ 2 = t ^ 2 := by
        rw [norm_smul, Real.norm_eq_abs, (e.orthonormal.1 i), mul_one, sq_abs]
      linarith
    have hr_eq_sqrt : ∀ t : ℝ, r t = Real.sqrt (‖y‖ ^ 2 + 2 * t * y i + t ^ 2) := fun t => by
      rw [← hr_sq t, Real.sqrt_sq (norm_nonneg _)]
    have hr_pos_near : ∀ᶠ t in 𝓝 (0 : ℝ), 0 < r t := by
      have hcont : Continuous r := by fun_prop
      exact (isOpen_Ioi.preimage hcont).mem_nhds (by simpa [r] using hr_pos)
    have hr_deriv : ∀ᶠ t in 𝓝 (0 : ℝ), HasDerivAt r ((y i + t) / r t) t := by
      filter_upwards [hr_pos_near] with t ht
      have hsq_pos : 0 < ‖y‖ ^ 2 + 2 * t * y i + t ^ 2 := by
        rw [← hr_sq t]; exact sq_pos_of_pos ht
      have hpoly : HasDerivAt (fun s => ‖y‖ ^ 2 + 2 * s * y i + s ^ 2) (2 * y i + 2 * t) t := by
        have h1 : HasDerivAt (fun s => ‖y‖ ^ 2 + 2 * s * y i) (2 * y i) t := by
          have := ((hasDerivAt_id t).const_mul (2 : ℝ)).mul_const (y i)
          simpa [mul_one] using this.const_add (‖y‖ ^ 2)
        have h2 : HasDerivAt (fun s : ℝ => s ^ 2) (2 * t) t := by
          have := hasDerivAt_pow 2 t
          simpa using this
        exact h1.add h2
      have hsqrt : HasDerivAt Real.sqrt (1 / (2 * r t)) (‖y‖ ^ 2 + 2 * t * y i + t ^ 2) := by
        simpa [hr_eq_sqrt t] using Real.hasDerivAt_sqrt hsq_pos.ne'
      have hcomp := hsqrt.comp t hpoly
      have heq_fn : (Real.sqrt ∘ fun s => ‖y‖ ^ 2 + 2 * s * y i + s ^ 2) = r := by
        ext s; exact (hr_eq_sqrt s).symm
      rw [heq_fn] at hcomp
      have hval_d : 1 / (2 * r t) * (2 * y i + 2 * t) = (y i + t) / r t := by
        field_simp [ht.ne']
      rwa [hval_d] at hcomp
    have hgr_deriv1 : deriv (fun t => g (r t)) =ᶠ[𝓝 0] fun t => deriv g (r t) * ((y i + t) / r t) := by
      filter_upwards [hr_pos_near, hr_deriv] with t ht hrt
      have hg_diff : HasDerivAt g (deriv g (r t)) (r t) :=
        ((hg.of_le one_le_two).differentiableOn one_ne_zero _ ht |>.differentiableAt
          (isOpen_Ioi.mem_nhds ht)).hasDerivAt
      exact (hg_diff.comp t hrt).deriv
    rw [hgr_deriv1.deriv_eq]
    have hr0 : r 0 = ‖y‖ := by simp [r]
    have hrt0 : HasDerivAt r (y i / ‖y‖) 0 := by
      have := hr_deriv.self_of_nhds
      simpa [hr0] using this
    have hdg_at : HasDerivAt (deriv g) (deriv (deriv g) ‖y‖) ‖y‖ := by
      have hdg_C1 : ContDiffOn ℝ 1 (deriv g) (Ioi 0) :=
        (hg.derivWithin isOpen_Ioi.uniqueDiffOn (by norm_num)).congr fun s hs =>
          (derivWithin_of_isOpen isOpen_Ioi hs).symm
      exact ((hdg_C1.differentiableOn one_ne_zero _ hr_pos).differentiableAt
        (isOpen_Ioi.mem_nhds hr_pos)).hasDerivAt
    have hdg_comp : HasDerivAt (fun t => deriv g (r t))
        (deriv (deriv g) ‖y‖ * (y i / ‖y‖)) 0 := by
      have h1 : HasDerivAt (deriv g) (deriv (deriv g) (r 0)) (r 0) := by rwa [hr0]
      have h2 := h1.comp 0 hrt0
      simpa [Function.comp_def, hr0] using h2
    have hfrac : HasDerivAt (fun t : ℝ => (y i + t) / r t)
        ((1 * ‖y‖ - y i * (y i / ‖y‖)) / ‖y‖ ^ 2) 0 := by
      have hnum : HasDerivAt (fun t : ℝ => y i + t) 1 0 := by
        simpa using (hasDerivAt_id (0 : ℝ)).const_add (y i)
      have hdiv : HasDerivAt (fun t : ℝ => (y i + t) / r t)
          ((1 * r 0 - (y i + 0) * (y i / ‖y‖)) / r 0 ^ 2) 0 :=
        hnum.div hrt0 (by rw [hr0]; exact hr_pos.ne')
      simpa [hr0] using hdiv
    have hprod : HasDerivAt (fun t : ℝ => deriv g (r t) * ((y i + t) / r t))
        (deriv (deriv g) ‖y‖ * (y i / ‖y‖) * ((y i + 0) / r 0) +
          deriv g (r 0) * ((1 * ‖y‖ - y i * (y i / ‖y‖)) / ‖y‖ ^ 2)) 0 :=
      hdg_comp.mul hfrac
    rw [hprod.deriv, hr0]
    field_simp [hr_pos.ne']
    ring
  simp_rw [hterm, Finset.sum_add_distrib, ← Finset.mul_sum]
  have hsum_sq : ∑ i : Fin d, (y i) ^ 2 = ‖y‖ ^ 2 := by
    rw [EuclideanSpace.norm_sq_eq]
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [Real.norm_eq_abs, sq_abs]
  have h1 : ∑ i : Fin d, (y i / ‖y‖) ^ 2 = 1 := by
    simp_rw [div_pow, ← Finset.sum_div, hsum_sq]
    exact div_self (pow_ne_zero 2 hr_pos.ne')
  have h2 : ∑ i : Fin d, (1 / ‖y‖ - (y i) ^ 2 / ‖y‖ ^ 3) = ((d : ℝ) - 1) / ‖y‖ := by
    rw [Finset.sum_sub_distrib, Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul,
      ← Finset.sum_div, hsum_sq]
    field_simp [hr_pos.ne']
  rw [h1, h2, mul_one, mul_comm (deriv g ‖y‖)]

/-! ### Part 2.2: Polar coordinate integration with `sphereProbability d` -/

lemma toSphere_univ_pos {d : ℕ} (hd : 1 ≤ d) :
    0 < (volume : Measure (Space d)).toSphere univ := by
  have : Nontrivial (Space d) := by
    rw [← Module.finrank_pos_iff (R := ℝ), finrank_euclideanSpace_fin]; omega
  exact pos_iff_ne_zero.2 (mt Measure.measure_univ_eq_zero.1 (Measure.toSphere_ne_zero _))

lemma toSphere_univ_ne_top {d : ℕ} :
    (volume : Measure (Space d)).toSphere univ ≠ ⊤ :=
  measure_ne_top _ _

lemma toSphere_real_univ_pos {d : ℕ} (hd : 1 ≤ d) :
    0 < (volume : Measure (Space d)).toSphere.real univ :=
  ENNReal.toReal_pos (toSphere_univ_pos hd).ne' toSphere_univ_ne_top

instance instIsProbabilityMeasure_sphereProbability {d : ℕ} [NeZero d] :
    IsProbabilityMeasure (sphereProbability d) := by
  have hd : 1 ≤ d := Nat.one_le_iff_ne_zero.2 (NeZero.ne d)
  constructor
  rw [sphereProbability, Measure.smul_apply, smul_eq_mul,
    ENNReal.inv_mul_cancel (toSphere_univ_pos hd).ne' toSphere_univ_ne_top]

lemma integral_sphereProbability_eq {d : ℕ} {F : Type*} [NormedAddCommGroup F]
    [NormedSpace ℝ F] (g : Metric.sphere (0 : Space d) 1 → F) :
    ∫ θ, g θ ∂sphereProbability d =
      ((volume : Measure (Space d)).toSphere.real univ)⁻¹ •
        ∫ θ, g θ ∂(volume : Measure (Space d)).toSphere := by
  rw [sphereProbability, integral_smul_measure, ENNReal.toReal_inv, Measure.real]

/-- Polar coordinate integration formula for any integrable `f : Space d → ℝ` (`1 ≤ d`). -/
lemma integral_eq_polar_sphereProbability {d : ℕ} (hd : 1 ≤ d) {f : Space d → ℝ}
    (hf : Integrable f) :
    ∫ y : Space d, f y =
      (volume : Measure (Space d)).toSphere.real univ *
      ∫ r in Ioi (0 : ℝ), r ^ (d - 1) *
        ∫ θ : Metric.sphere (0 : Space d) 1, f (r • (θ : Space d)) ∂sphereProbability d := by
  have : Nontrivial (Space d) := by
    rw [← Module.finrank_pos_iff (R := ℝ), finrank_euclideanSpace_fin]; omega
  have hfinrank : Module.finrank ℝ (Space d) = d := finrank_euclideanSpace_fin
  have hmp : MeasurePreserving (homeomorphUnitSphereProd (Space d))
      ((volume : Measure (Space d)).comap Subtype.val)
      ((volume : Measure (Space d)).toSphere.prod (Measure.volumeIoiPow (d - 1))) := by
    simpa [hfinrank] using (volume : Measure (Space d)).measurePreserving_homeomorphUnitSphereProd
  have hemb := (homeomorphUnitSphereProd (Space d)).measurableEmbedding
  have hf_comap : Integrable (f ∘ Subtype.val)
      ((volume : Measure (Space d)).comap (Subtype.val : ({(0 : Space d)}ᶜ : Set (Space d)) → Space d)) := by
    rw [← integrableOn_iff_comap_subtypeVal (measurableSet_singleton _).compl]
    exact hf.integrableOn
  have hstep1 : ∫ y : Space d, f y =
      ∫ y : ({(0 : Space d)}ᶜ : Set (Space d)), f y.1 ∂((volume : Measure (Space d)).comap Subtype.val) := by
    rw [integral_subtype_comap (measurableSet_singleton _).compl f, restrict_compl_singleton]
  let g : Metric.sphere (0 : Space d) 1 × Ioi (0 : ℝ) → ℝ := fun p => f (p.2.1 • (p.1 : Space d))
  have hg_comp : ∀ y : ({(0 : Space d)}ᶜ : Set (Space d)),
      g (homeomorphUnitSphereProd (Space d) y) = f y.1 := by
    rintro ⟨y, hy⟩
    simp only [g, homeomorphUnitSphereProd_apply_fst_coe, homeomorphUnitSphereProd_apply_snd_coe]
    have hyn : ‖y‖ ≠ 0 := norm_ne_zero_iff.2 hy
    rw [smul_smul, mul_inv_cancel₀ hyn, one_smul]
  have hstep2 : ∫ y : ({(0 : Space d)}ᶜ : Set (Space d)), f y.1
        ∂((volume : Measure (Space d)).comap Subtype.val) =
      ∫ p, g p ∂((volume : Measure (Space d)).toSphere.prod (Measure.volumeIoiPow (d - 1))) := by
    have := hmp.integral_comp hemb g
    simp_rw [hg_comp] at this
    exact this
  have hg_int : Integrable g
      ((volume : Measure (Space d)).toSphere.prod (Measure.volumeIoiPow (d - 1))) := by
    rw [← hmp.integrable_comp_emb hemb]
    have heq : g ∘ homeomorphUnitSphereProd (Space d) = f ∘ Subtype.val := funext hg_comp
    rwa [heq]
  rw [hstep1, hstep2, integral_prod_symm g hg_int]
  have hinner : ∀ r : Ioi (0 : ℝ),
      ∫ θ : Metric.sphere (0 : Space d) 1, g (θ, r) ∂(volume : Measure (Space d)).toSphere =
        (volume : Measure (Space d)).toSphere.real univ *
        ∫ θ : Metric.sphere (0 : Space d) 1, f (r.1 • (θ : Space d)) ∂sphereProbability d := by
    intro r
    rw [integral_sphereProbability_eq, smul_eq_mul, ← mul_assoc,
      mul_inv_cancel₀ (toSphere_real_univ_pos hd).ne', one_mul]
  simp_rw [hinner, integral_const_mul]
  congr 1
  simp only [Measure.volumeIoiPow, ENNReal.ofReal]
  rw [integral_withDensity_eq_integral_smul
    ((measurable_subtype_coe.pow_const (d - 1)).real_toNNReal)]
  rw [integral_subtype_comap measurableSet_Ioi
    (fun r : ℝ => Real.toNNReal (r ^ (d - 1)) •
      ∫ θ : Metric.sphere (0 : Space d) 1, f (r • (θ : Space d)) ∂sphereProbability d)]
  refine setIntegral_congr_fun measurableSet_Ioi fun r hr => ?_
  rw [NNReal.smul_def, smul_eq_mul, Real.coe_toNNReal _ (pow_nonneg hr.out.le _)]

/-! ### Part 2.3: Spherical averages and the Helmholtz mean-value ODE -/

/-- Spherical average of `v` on the sphere of radius `r` around `x`. -/
def sphericalAvg {d : ℕ} (v : Space d → ℝ) (x : Space d) (r : ℝ) : ℝ :=
  ∫ θ : Metric.sphere (0 : Space d) 1, v (x + r • (θ : Space d)) ∂sphereProbability d

lemma sphericalAvg_zero {d : ℕ} (hd : 1 ≤ d) (v : Space d → ℝ) (x : Space d) :
    sphericalAvg v x 0 = v x := by
  have : NeZero d := ⟨by omega⟩
  simp [sphericalAvg]

/-- First and second derivatives of `sphericalAvg v x` on `(-r₀, r₀)` when `v ∈ C²(U)`
and `closedBall x r₀ ⊆ U`. -/
lemma sphericalAvg_hasDerivAt {d : ℕ} (hd : 1 ≤ d) {U : Set (Space d)} (hU : IsOpen U)
    {v : Space d → ℝ} (hv : ContDiffOn ℝ 2 v U) {x : Space d} {r₀ : ℝ}
    (hr₀ : 0 < r₀) (hsub : Metric.closedBall x r₀ ⊆ U) :
    (∀ r ∈ Ioo (-r₀) r₀, HasDerivAt (sphericalAvg v x)
      (∫ θ : Metric.sphere (0 : Space d) 1, fderiv ℝ v (x + r • (θ : Space d)) θ ∂sphereProbability d) r) ∧
    (∀ r ∈ Ioo (-r₀) r₀, HasDerivAt
      (fun s => ∫ θ : Metric.sphere (0 : Space d) 1, fderiv ℝ v (x + s • (θ : Space d)) θ ∂sphereProbability d)
      (∫ θ : Metric.sphere (0 : Space d) 1,
        iteratedFDeriv ℝ 2 v (x + r • (θ : Space d)) ![(θ : Space d), (θ : Space d)] ∂sphereProbability d) r) ∧
    ContinuousOn (sphericalAvg v x) (Icc (-r₀) r₀) ∧
    ContinuousOn (deriv (sphericalAvg v x)) (Ioo (-r₀) r₀) ∧
    ContinuousOn (deriv (deriv (sphericalAvg v x))) (Ioo (-r₀) r₀) := by
  have : NeZero d := ⟨by omega⟩
  -- Uniform bounds on `‖fderiv v‖` and `‖iteratedFDeriv 2 v‖` on compact `closedBall x r₀`.
  have hfd_contOn : ContinuousOn (fderiv ℝ v) (Metric.closedBall x r₀) := by
    refine ((hv.continuousOn_fderivWithin hU.uniqueDiffOn (by norm_num)).congr
      fun z hz => (fderivWithin_of_isOpen hU hz).symm).mono hsub
  have h2d_contOn : ContinuousOn (iteratedFDeriv ℝ 2 v) (Metric.closedBall x r₀) := by
    refine ((hv.continuousOn_iteratedFDerivWithin le_rfl hU.uniqueDiffOn).congr
      fun z hz => (iteratedFDerivWithin_of_isOpen 2 hU hz).symm).mono hsub
  obtain ⟨M1, hM1⟩ : ∃ M : ℝ, ∀ z ∈ Metric.closedBall x r₀, ‖fderiv ℝ v z‖ ≤ M := by
    obtain ⟨z₀, _, hz₀⟩ := (isCompact_closedBall x r₀).exists_isMaxOn
      (Metric.nonempty_closedBall.2 hr₀.le) hfd_contOn.norm
    exact ⟨‖fderiv ℝ v z₀‖, fun z hz => hz₀ hz⟩
  obtain ⟨M2, hM2⟩ : ∃ M : ℝ, ∀ z ∈ Metric.closedBall x r₀, ‖iteratedFDeriv ℝ 2 v z‖ ≤ M := by
    obtain ⟨z₀, _, hz₀⟩ := (isCompact_closedBall x r₀).exists_isMaxOn
      (Metric.nonempty_closedBall.2 hr₀.le) h2d_contOn.norm
    exact ⟨‖iteratedFDeriv ℝ 2 v z₀‖, fun z hz => hz₀ hz⟩
  have hmem_cb : ∀ s ∈ Icc (-r₀) r₀, ∀ θ : Metric.sphere (0 : Space d) 1,
      x + s • (θ : Space d) ∈ Metric.closedBall x r₀ := by
    intro s hs θ
    rw [Metric.mem_closedBall, dist_eq_norm, add_sub_cancel_left, norm_smul, Real.norm_eq_abs,
      mem_sphere_zero_iff_norm.1 θ.2, mul_one]
    exact abs_le.2 hs
  have hmem_U : ∀ s ∈ Ioo (-r₀) r₀, ∀ θ : Metric.sphere (0 : Space d) 1,
      x + s • (θ : Space d) ∈ U := fun s hs θ => hsub (hmem_cb s ⟨hs.1.le, hs.2.le⟩ θ)
  have hderiv1 : ∀ r ∈ Ioo (-r₀) r₀, HasDerivAt (sphericalAvg v x)
      (∫ θ : Metric.sphere (0 : Space d) 1, fderiv ℝ v (x + r • (θ : Space d)) θ ∂sphereProbability d) r := by
    intro r hr
    have hres := hasDerivAt_integral_of_dominated_loc_of_deriv_le
      (μ := sphereProbability d) (s := Ioo (-r₀) r₀)
      (F := fun s (θ : Metric.sphere (0 : Space d) 1) => v (x + s • (θ : Space d)))
      (F' := fun s (θ : Metric.sphere (0 : Space d) 1) => fderiv ℝ v (x + s • (θ : Space d)) θ)
      (bound := fun _ => M1) (isOpen_Ioo.mem_nhds hr) ?_ ?_ ?_ ?_ (integrable_const M1) ?_
    · exact hres.2
    · filter_upwards [isOpen_Ioo.mem_nhds hr] with s hs
      have hcont : Continuous (fun θ : Metric.sphere (0 : Space d) 1 => v (x + s • (θ : Space d))) :=
        hv.continuousOn.comp_continuous (by fun_prop) (fun θ => hmem_U s hs θ)
      exact hcont.aestronglyMeasurable
    · have hcont : Continuous (fun θ : Metric.sphere (0 : Space d) 1 => v (x + r • (θ : Space d))) :=
        hv.continuousOn.comp_continuous (by fun_prop) (fun θ => hmem_U r hr θ)
      exact hcont.integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
    · have hcont : Continuous (fun θ : Metric.sphere (0 : Space d) 1 =>
          fderiv ℝ v (x + r • (θ : Space d)) θ) :=
        (hfd_contOn.comp_continuous (by fun_prop) (fun θ => hmem_cb r ⟨hr.1.le, hr.2.le⟩ θ)).clm_apply
          continuous_subtype_val
      exact hcont.aestronglyMeasurable
    · refine ae_of_all _ fun θ s hs => ?_
      calc ‖fderiv ℝ v (x + s • (θ : Space d)) θ‖
          ≤ ‖fderiv ℝ v (x + s • (θ : Space d))‖ * ‖(θ : Space d)‖ :=
            ContinuousLinearMap.le_opNorm _ _
        _ ≤ M1 * 1 := by
            rw [mem_sphere_zero_iff_norm.1 θ.2, mul_one, mul_one]
            exact hM1 _ (hmem_cb s ⟨hs.1.le, hs.2.le⟩ θ)
        _ = M1 := mul_one _
    · refine ae_of_all _ fun θ s hs => ?_
      have hdiff : DifferentiableAt ℝ v (x + s • (θ : Space d)) :=
        ((hv.of_le one_le_two).differentiableOn one_ne_zero _ (hmem_U s hs θ)).differentiableAt
          (hU.mem_nhds (hmem_U s hs θ))
      have hline : HasDerivAt (fun t : ℝ => x + t • (θ : Space d)) (θ : Space d) s := by
        simpa using ((hasDerivAt_id s).smul_const (θ : Space d)).const_add x
      exact hdiff.hasFDerivAt.comp_hasDerivAt s hline
  have hderiv2 : ∀ r ∈ Ioo (-r₀) r₀, HasDerivAt
      (fun s => ∫ θ : Metric.sphere (0 : Space d) 1, fderiv ℝ v (x + s • (θ : Space d)) θ ∂sphereProbability d)
      (∫ θ : Metric.sphere (0 : Space d) 1,
        iteratedFDeriv ℝ 2 v (x + r • (θ : Space d)) ![(θ : Space d), (θ : Space d)] ∂sphereProbability d) r := by
    intro r hr
    have hres := hasDerivAt_integral_of_dominated_loc_of_deriv_le
      (μ := sphereProbability d) (s := Ioo (-r₀) r₀)
      (F := fun s (θ : Metric.sphere (0 : Space d) 1) => fderiv ℝ v (x + s • (θ : Space d)) θ)
      (F' := fun s (θ : Metric.sphere (0 : Space d) 1) =>
        iteratedFDeriv ℝ 2 v (x + s • (θ : Space d)) ![(θ : Space d), (θ : Space d)])
      (bound := fun _ => M2) (isOpen_Ioo.mem_nhds hr) ?_ ?_ ?_ ?_ (integrable_const M2) ?_
    · exact hres.2
    · filter_upwards [isOpen_Ioo.mem_nhds hr] with s hs
      have hcont : Continuous (fun θ : Metric.sphere (0 : Space d) 1 =>
          fderiv ℝ v (x + s • (θ : Space d)) θ) :=
        (hfd_contOn.comp_continuous (by fun_prop) (fun θ => hmem_cb s ⟨hs.1.le, hs.2.le⟩ θ)).clm_apply
          continuous_subtype_val
      exact hcont.aestronglyMeasurable
    · have hcont : Continuous (fun θ : Metric.sphere (0 : Space d) 1 =>
          fderiv ℝ v (x + r • (θ : Space d)) θ) :=
        (hfd_contOn.comp_continuous (by fun_prop) (fun θ => hmem_cb r ⟨hr.1.le, hr.2.le⟩ θ)).clm_apply
          continuous_subtype_val
      exact hcont.integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
    · have hcont : Continuous (fun θ : Metric.sphere (0 : Space d) 1 =>
          iteratedFDeriv ℝ 2 v (x + r • (θ : Space d)) ![(θ : Space d), (θ : Space d)]) := by
        have hfd2_cont : ContinuousOn (fderiv ℝ (fderiv ℝ v)) (Metric.closedBall x r₀) := by
          have hC1 : ContDiffOn ℝ 1 (fderiv ℝ v) U :=
            (hv.fderivWithin hU.uniqueDiffOn (by norm_num)).congr fun z hz =>
              (fderivWithin_of_isOpen hU hz).symm
          exact ((hC1.continuousOn_fderivWithin hU.uniqueDiffOn le_rfl).congr fun z hz =>
            (fderivWithin_of_isOpen hU hz).symm).mono hsub
        have h1 : Continuous (fun θ : Metric.sphere (0 : Space d) 1 =>
            fderiv ℝ (fderiv ℝ v) (x + r • (θ : Space d))) :=
          hfd2_cont.comp_continuous (by fun_prop) (fun θ => hmem_cb r ⟨hr.1.le, hr.2.le⟩ θ)
        have h2 : Continuous (fun θ : Metric.sphere (0 : Space d) 1 =>
            (fderiv ℝ (fderiv ℝ v) (x + r • (θ : Space d)) (θ : Space d)) (θ : Space d)) :=
          (h1.clm_apply continuous_subtype_val).clm_apply continuous_subtype_val
        have heq : (fun θ : Metric.sphere (0 : Space d) 1 =>
            iteratedFDeriv ℝ 2 v (x + r • (θ : Space d)) ![(θ : Space d), (θ : Space d)]) =
            fun θ : Metric.sphere (0 : Space d) 1 =>
              (fderiv ℝ (fderiv ℝ v) (x + r • (θ : Space d)) (θ : Space d)) (θ : Space d) := by
          ext θ; simp [iteratedFDeriv_two_apply]
        rw [heq]; exact h2
      exact hcont.aestronglyMeasurable
    · refine ae_of_all _ fun θ s hs => ?_
      have hθ1 : ‖(θ : Space d)‖ = 1 := mem_sphere_zero_iff_norm.1 θ.2
      calc ‖iteratedFDeriv ℝ 2 v (x + s • (θ : Space d)) ![(θ : Space d), (θ : Space d)]‖
          ≤ ‖iteratedFDeriv ℝ 2 v (x + s • (θ : Space d))‖ *
              ∏ i : Fin 2, ‖(![(θ : Space d), (θ : Space d)] : Fin 2 → Space d) i‖ :=
            ContinuousMultilinearMap.le_opNorm _ _
        _ = ‖iteratedFDeriv ℝ 2 v (x + s • (θ : Space d))‖ := by
            simp [Fin.prod_univ_two, hθ1]
        _ ≤ M2 := hM2 _ (hmem_cb s ⟨hs.1.le, hs.2.le⟩ θ)
    · refine ae_of_all _ fun θ s hs => ?_
      have hfd_C1 : ContDiffOn ℝ 1 (fderiv ℝ v) U :=
        (hv.fderivWithin hU.uniqueDiffOn (by norm_num)).congr fun z hz =>
          (fderivWithin_of_isOpen hU hz).symm
      have hdiff : DifferentiableAt ℝ (fderiv ℝ v) (x + s • (θ : Space d)) :=
        (hfd_C1.differentiableOn one_ne_zero _ (hmem_U s hs θ)).differentiableAt
          (hU.mem_nhds (hmem_U s hs θ))
      have hline : HasDerivAt (fun t : ℝ => x + t • (θ : Space d)) (θ : Space d) s := by
        simpa using ((hasDerivAt_id s).smul_const (θ : Space d)).const_add x
      have hcomp := hdiff.hasFDerivAt.comp_hasDerivAt s hline
      have happ := hcomp.clm_apply (hasDerivAt_const s (θ : Space d))
      simpa [iteratedFDeriv_two_apply] using happ
  have hcont0 : ContinuousOn (sphericalAvg v x) (Icc (-r₀) r₀) := by
    obtain ⟨M0, hM0⟩ : ∃ M : ℝ, ∀ z ∈ Metric.closedBall x r₀, ‖v z‖ ≤ M := by
      obtain ⟨z₀, _, hz₀⟩ := (isCompact_closedBall x r₀).exists_isMaxOn
        (Metric.nonempty_closedBall.2 hr₀.le) (hv.continuousOn.mono hsub).norm
      exact ⟨‖v z₀‖, fun z hz => hz₀ hz⟩
    intro r hr
    refine continuousWithinAt_of_dominated (bound := fun _ => M0) ?_ ?_ (integrable_const M0) ?_
    · filter_upwards [self_mem_nhdsWithin] with s hs
      exact (hv.continuousOn.comp_continuous (by fun_prop)
        (fun θ => hsub (hmem_cb s hs θ))).aestronglyMeasurable
    · filter_upwards [self_mem_nhdsWithin] with s hs
      exact ae_of_all _ fun θ => hM0 _ (hmem_cb s hs θ)
    · refine ae_of_all _ fun θ => ?_
      have hline : ContinuousWithinAt (fun s : ℝ => x + s • (θ : Space d)) (Icc (-r₀) r₀) r :=
        (continuous_const.add (continuous_id.smul continuous_const)).continuousWithinAt
      have hmaps : MapsTo (fun s : ℝ => x + s • (θ : Space d)) (Icc (-r₀) r₀) U :=
        fun s hs => hsub (hmem_cb s hs θ)
      exact ContinuousWithinAt.comp (g := v) (f := fun s : ℝ => x + s • (θ : Space d))
        (hv.continuousOn (x + r • (θ : Space d)) (hmaps hr)) hline hmaps
  have hcont1 : ContinuousOn (deriv (sphericalAvg v x)) (Ioo (-r₀) r₀) := by
    refine ContinuousOn.congr (f := fun s => ∫ θ : Metric.sphere (0 : Space d) 1,
        fderiv ℝ v (x + s • (θ : Space d)) θ ∂sphereProbability d) ?_
      (fun r hr => (hderiv1 r hr).deriv)
    intro r hr
    exact (hderiv2 r hr).continuousAt.continuousWithinAt
  have hcont2 : ContinuousOn (deriv (deriv (sphericalAvg v x))) (Ioo (-r₀) r₀) := by
    have heq2 : ∀ r ∈ Ioo (-r₀) r₀, deriv (deriv (sphericalAvg v x)) r =
        ∫ θ : Metric.sphere (0 : Space d) 1,
          iteratedFDeriv ℝ 2 v (x + r • (θ : Space d)) ![(θ : Space d), (θ : Space d)]
          ∂sphereProbability d := by
      intro r hr
      have hev : deriv (sphericalAvg v x) =ᶠ[𝓝 r]
          fun s => ∫ θ : Metric.sphere (0 : Space d) 1,
            fderiv ℝ v (x + s • (θ : Space d)) θ ∂sphereProbability d := by
        filter_upwards [isOpen_Ioo.mem_nhds hr] with s hs
        exact (hderiv1 s hs).deriv
      rw [hev.deriv_eq, (hderiv2 r hr).deriv]
    refine ContinuousOn.congr ?_ heq2
    intro r hr
    refine continuousWithinAt_of_dominated (bound := fun _ => M2) ?_ ?_ (integrable_const M2) ?_
    · filter_upwards [self_mem_nhdsWithin] with s hs
      have hfd2_cont : ContinuousOn (fderiv ℝ (fderiv ℝ v)) (Metric.closedBall x r₀) := by
        have hC1 : ContDiffOn ℝ 1 (fderiv ℝ v) U :=
          (hv.fderivWithin hU.uniqueDiffOn (by norm_num)).congr fun z hz =>
            (fderivWithin_of_isOpen hU hz).symm
        exact ((hC1.continuousOn_fderivWithin hU.uniqueDiffOn le_rfl).congr fun z hz =>
          (fderivWithin_of_isOpen hU hz).symm).mono hsub
      have h1 : Continuous (fun θ : Metric.sphere (0 : Space d) 1 =>
          fderiv ℝ (fderiv ℝ v) (x + s • (θ : Space d))) :=
        hfd2_cont.comp_continuous (by fun_prop) (fun θ => hmem_cb s ⟨hs.1.le, hs.2.le⟩ θ)
      have h2 : Continuous (fun θ : Metric.sphere (0 : Space d) 1 =>
          (fderiv ℝ (fderiv ℝ v) (x + s • (θ : Space d)) (θ : Space d)) (θ : Space d)) :=
        (h1.clm_apply continuous_subtype_val).clm_apply continuous_subtype_val
      have heq : (fun θ : Metric.sphere (0 : Space d) 1 =>
          iteratedFDeriv ℝ 2 v (x + s • (θ : Space d)) ![(θ : Space d), (θ : Space d)]) =
          fun θ : Metric.sphere (0 : Space d) 1 =>
            (fderiv ℝ (fderiv ℝ v) (x + s • (θ : Space d)) (θ : Space d)) (θ : Space d) := by
        ext θ; simp [iteratedFDeriv_two_apply]
      rw [heq]; exact h2.aestronglyMeasurable
    · filter_upwards [self_mem_nhdsWithin] with s hs
      refine ae_of_all _ fun θ => ?_
      have hθ1 : ‖(θ : Space d)‖ = 1 := mem_sphere_zero_iff_norm.1 θ.2
      calc ‖iteratedFDeriv ℝ 2 v (x + s • (θ : Space d)) ![(θ : Space d), (θ : Space d)]‖
          ≤ ‖iteratedFDeriv ℝ 2 v (x + s • (θ : Space d))‖ *
              ∏ i : Fin 2, ‖(![(θ : Space d), (θ : Space d)] : Fin 2 → Space d) i‖ :=
            ContinuousMultilinearMap.le_opNorm _ _
        _ = ‖iteratedFDeriv ℝ 2 v (x + s • (θ : Space d))‖ := by simp [Fin.prod_univ_two, hθ1]
        _ ≤ M2 := hM2 _ (hmem_cb s ⟨hs.1.le, hs.2.le⟩ θ)
    · refine ae_of_all _ fun θ => ?_
      have hline : ContinuousWithinAt (fun s : ℝ => x + s • (θ : Space d)) (Ioo (-r₀) r₀) r :=
        (continuous_const.add (continuous_id.smul continuous_const)).continuousWithinAt
      have hmaps : MapsTo (fun s : ℝ => x + s • (θ : Space d)) (Ioo (-r₀) r₀) (Metric.closedBall x r₀) :=
        fun s hs => hmem_cb s ⟨hs.1.le, hs.2.le⟩ θ
      have h1 : ContinuousWithinAt (fun s => iteratedFDeriv ℝ 2 v (x + s • (θ : Space d)))
          (Ioo (-r₀) r₀) r :=
        ContinuousWithinAt.comp (g := iteratedFDeriv ℝ 2 v) (f := fun s : ℝ => x + s • (θ : Space d))
          (h2d_contOn _ (hmaps hr)) hline hmaps
      exact (ContinuousMultilinearMap.apply ℝ (fun _ : Fin 2 => Space d) ℝ
        ![(θ : Space d), (θ : Space d)]).continuous.continuousAt.comp_continuousWithinAt h1
  exact ⟨hderiv1, hderiv2, hcont0, hcont1, hcont2⟩

set_option maxHeartbeats 400000 in
/-- **Spherical mean-value differential inequality**: if `Δv + v ≥ -c` on `B(x, r₀)`, then the
spherical average `M(r) = sphericalAvg v x r` satisfies `(r^(d-1) M'(r))' + r^(d-1) M(r) ≥ -c r^(d-1)`
for all `r ∈ (0, r₀)`. -/
lemma sphericalAvg_ode_ge {d : ℕ} (hd : 1 ≤ d) {U : Set (Space d)} (hU : IsOpen U)
    {v : Space d → ℝ} (hv : ContDiffOn ℝ 2 v U) {x : Space d} {r₀ : ℝ}
    (hr₀ : 0 < r₀) (hsub : Metric.closedBall x r₀ ⊆ U) {c : ℝ}
    (hsubsol : ∀ y ∈ Metric.ball x r₀, -c ≤ (Δ v) y + v y) :
    ∀ r ∈ Ioo 0 r₀,
      -c * r ^ (d - 1) ≤
        deriv (fun s => s ^ (d - 1) * deriv (sphericalAvg v x) s) r +
        r ^ (d - 1) * sphericalAvg v x r := by
  let M : ℝ → ℝ := sphericalAvg v x
  obtain ⟨hM1, hM2, hM_cont0, hM_cont1, hM_cont2⟩ := sphericalAvg_hasDerivAt hd hU hv hr₀ hsub
  have hM_deriv1 : ∀ r ∈ Ioo 0 r₀, HasDerivAt M (deriv M r) r := fun r hr => by
    have h : HasDerivAt M
        (∫ θ : Metric.sphere (0 : Space d) 1, fderiv ℝ v (x + r • (θ : Space d)) θ ∂sphereProbability d) r :=
      hM1 r ⟨by linarith [hr.1], hr.2⟩
    rwa [h.deriv]
  have hM_deriv2 : ∀ r ∈ Ioo 0 r₀, HasDerivAt (deriv M) (deriv (deriv M) r) r := fun r hr => by
    have hev : deriv M =ᶠ[𝓝 r] fun s =>
        ∫ θ : Metric.sphere (0 : Space d) 1, fderiv ℝ v (x + s • (θ : Space d)) θ ∂sphereProbability d := by
      filter_upwards [isOpen_Ioo.mem_nhds (show r ∈ Ioo (-r₀) r₀ from ⟨by linarith [hr.1], hr.2⟩)] with s hs
      exact (hM1 s hs).deriv
    have h : HasDerivAt (deriv M)
        (∫ θ : Metric.sphere (0 : Space d) 1,
          iteratedFDeriv ℝ 2 v (x + r • (θ : Space d)) ![(θ : Space d), (θ : Space d)]
          ∂sphereProbability d) r :=
      (hM2 r ⟨by linarith [hr.1], hr.2⟩).congr_of_eventuallyEq hev
    rwa [h.deriv]
  have hL_deriv : ∀ r ∈ Ioo 0 r₀,
      HasDerivAt (fun s => s ^ (d - 1) * deriv M s)
        (((d - 1 : ℕ) : ℝ) * r ^ (d - 1 - 1) * deriv M r + r ^ (d - 1) * deriv (deriv M) r) r := by
    intro r hr
    have hp : HasDerivAt (fun s : ℝ => s ^ (d - 1)) (((d - 1 : ℕ) : ℝ) * r ^ (d - 1 - 1)) r :=
      hasDerivAt_pow (d - 1) r
    exact hp.mul (hM_deriv2 r hr)
  let Φ : ℝ → ℝ := fun r =>
    deriv (fun s => s ^ (d - 1) * deriv M s) r + r ^ (d - 1) * M r + c * r ^ (d - 1)
  have hΦ_cont : ContinuousOn Φ (Ioo 0 r₀) := by
    have h1 : ContinuousOn (deriv (fun s => s ^ (d - 1) * deriv M s)) (Ioo 0 r₀) := by
      refine ContinuousOn.congr (f := fun r =>
          ((d - 1 : ℕ) : ℝ) * r ^ (d - 1 - 1) * deriv M r + r ^ (d - 1) * deriv (deriv M) r) ?_
        (fun r hr => (hL_deriv r hr).deriv)
      exact ((continuousOn_const.mul (continuousOn_id.pow _)).mul
        (hM_cont1.mono (Ioo_subset_Ioo (by linarith) le_rfl))).add
        ((continuousOn_id.pow _).mul (hM_cont2.mono (Ioo_subset_Ioo (by linarith) le_rfl)))
    exact (h1.add ((continuousOn_id.pow _).mul
      (hM_cont0.mono (fun r hr => ⟨by linarith [hr.1], hr.2.le⟩)))).add
      (continuousOn_const.mul (continuousOn_id.pow _))
  -- Prove `0 ≤ Φ r` for every `r ∈ Ioo 0 r₀` by testing against a nonnegative smooth bump `g`!
  intro rstar hrstar
  suffices hnn : 0 ≤ Φ rstar by dsimp [Φ] at hnn; linarith
  by_contra hlt
  push Not at hlt
  -- Find `ε > 0` such that `[rstar - ε, rstar + ε] ⊆ (0, r₀)` and `Φ < 0` on `(rstar - ε, rstar + ε)`.
  have hΦ_neg_nhds : {r : ℝ | Φ r < 0} ∈ 𝓝 rstar := by
    have hcontAt : ContinuousAt Φ rstar := hΦ_cont.continuousAt (isOpen_Ioo.mem_nhds hrstar)
    exact hcontAt.eventually (Iio_mem_nhds hlt)
  obtain ⟨ε₁, hε₁_pos, hε₁⟩ := Metric.mem_nhds_iff.1 hΦ_neg_nhds
  obtain ⟨ε₂, hε₂_pos, hε₂⟩ := Metric.mem_nhds_iff.1 (isOpen_Ioo.mem_nhds hrstar)
  let ε : ℝ := min (ε₁ / 2) (ε₂ / 2)
  have hε_pos : 0 < ε := lt_min (half_pos hε₁_pos) (half_pos hε₂_pos)
  let g : ℝ → ℝ := fun s => Real.smoothTransition (1 - ((s - rstar) / ε) ^ 2)
  have hg_C2 : ContDiff ℝ 2 g := by
    refine (Real.smoothTransition.contDiff (n := 2)).comp ?_
    exact contDiff_const.sub (((contDiff_id.sub contDiff_const).div_const ε).pow 2)
  have hg_nonneg : ∀ s, 0 ≤ g s := fun s => Real.smoothTransition.nonneg _
  have hg_tsupp : tsupport g ⊆ Metric.closedBall rstar ε := by
    refine closure_minimal ?_ Metric.isClosed_closedBall
    intro s hs
    rw [Function.mem_support] at hs
    rw [Metric.mem_closedBall, Real.dist_eq]
    by_contra hgt
    push Not at hgt
    have hge1 : 1 ≤ ((s - rstar) / ε) ^ 2 := by
      have : 1 < |s - rstar| / ε := (one_lt_div hε_pos).2 hgt
      have hsq : 1 < (|s - rstar| / ε) ^ 2 := by nlinarith
      rw [div_pow, sq_abs, ← div_pow] at hsq
      exact hsq.le
    exact hs (Real.smoothTransition.zero_of_nonpos (by linarith))
  have hcb_sub_Ioo : Metric.closedBall rstar ε ⊆ Ioo 0 r₀ := fun s hs => by
    apply hε₂
    rw [Metric.mem_closedBall] at hs
    rw [Metric.mem_ball]
    have : ε < ε₂ := lt_of_le_of_lt (min_le_right _ _) (half_lt_self hε₂_pos)
    linarith
  have hcb_sub_neg : Metric.closedBall rstar ε ⊆ {s : ℝ | Φ s < 0} := fun s hs => by
    apply hε₁
    rw [Metric.mem_closedBall] at hs
    rw [Metric.mem_ball]
    have : ε < ε₁ := lt_of_le_of_lt (min_le_left _ _) (half_lt_self hε₁_pos)
    linarith
  have hg_comp : HasCompactSupport g :=
    HasCompactSupport.of_support_subset_isCompact (isCompact_closedBall rstar ε)
      ((subset_tsupport g).trans hg_tsupp)
  -- Radial test function `ψ(y) = g ‖y‖` is `C²` with compact support in `B(0, r₀)`.
  let ψ : Space d → ℝ := fun y => g ‖y‖
  have hψ_tsupp : tsupport ψ ⊆ Metric.ball (0 : Space d) r₀ := by
    have h1 : tsupport ψ ⊆ (fun y : Space d => ‖y‖) ⁻¹' tsupport g :=
      tsupport_comp_subset_preimage g continuous_norm
    intro y hy
    have h2 : ‖y‖ ∈ Ioo 0 r₀ := hcb_sub_Ioo (hg_tsupp (h1 hy))
    simpa [Metric.mem_ball, dist_zero_right] using h2.2
  have hψ_zero_near0 : ∀ y : Space d, ‖y‖ < rstar - ε → ψ y = 0 := by
    intro y hy
    have hnot : ‖y‖ ∉ Metric.closedBall rstar ε := by
      rw [Metric.mem_closedBall, Real.dist_eq, not_le]
      have : rstar - ‖y‖ > ε := by linarith
      exact lt_of_lt_of_le this (le_abs_self _ |>.trans (by rw [abs_sub_comm]))
    by_contra hne
    exact hnot (hg_tsupp (subset_tsupport g hne))
  have hrε_pos : 0 < rstar - ε := by
    have : rstar - ε ∈ Metric.closedBall rstar ε := by
      rw [Metric.mem_closedBall, Real.dist_eq, show rstar - ε - rstar = -ε by ring, abs_neg,
        abs_of_pos hε_pos]
    exact (hcb_sub_Ioo this).1
  have hψ_C2 : ContDiff ℝ 2 ψ := by
    rw [contDiff_iff_contDiffAt]
    intro y
    by_cases hy : ‖y‖ < rstar - ε
    · have hopen : IsOpen {z : Space d | ‖z‖ < rstar - ε} := isOpen_lt continuous_norm continuous_const
      have hev : ψ =ᶠ[𝓝 y] fun _ => (0 : ℝ) := by
        filter_upwards [hopen.mem_nhds hy] with z hz
        exact hψ_zero_near0 z hz
      exact contDiffAt_const.congr_of_eventuallyEq hev
    · have hne : y ≠ 0 := by
        intro h0; rw [h0, norm_zero] at hy; exact hy hrε_pos
      exact hg_C2.contDiffAt.comp y (contDiffAt_norm ℝ hne)
  have hψ_comp : HasCompactSupport ψ :=
    HasCompactSupport.of_support_subset_isCompact (isCompact_closedBall 0 r₀)
      ((subset_tsupport ψ).trans (hψ_tsupp.trans Metric.ball_subset_closedBall))
  -- Apply Green's identity to `v_x(y) = v (x + y)` on `B(0, r₀)` and `ψ`.
  let vx : Space d → ℝ := fun y => v (x + y)
  have hvx_C2 : ContDiffOn ℝ 2 vx (Metric.ball 0 r₀) := by
    refine hv.comp (contDiffOn_const.add contDiffOn_id) fun y hy => ?_
    apply hsub
    rw [Metric.mem_closedBall, dist_eq_norm, add_sub_cancel_left]
    rw [Metric.mem_ball, dist_zero_right] at hy
    exact hy.le
  have hlap_vx : ∀ y ∈ Metric.ball (0 : Space d) r₀, (Δ vx) y = (Δ v) (x + y) := by
    intro y hy
    let e := EuclideanSpace.basisFun (Fin d) ℝ
    rw [InnerProductSpace.laplacian_eq_iteratedFDeriv_orthonormalBasis vx e,
        InnerProductSpace.laplacian_eq_iteratedFDeriv_orthonormalBasis v e]
    refine Finset.sum_congr rfl fun i _ => ?_
    have h1 : ContDiffAt ℝ 2 vx y := hvx_C2.contDiffAt (Metric.isOpen_ball.mem_nhds hy)
    have h2 : ContDiffAt ℝ 2 v (x + y) := hv.contDiffAt (hU.mem_nhds (hsub (by
      rw [Metric.mem_closedBall, dist_eq_norm, add_sub_cancel_left]
      exact le_of_lt (by simpa [Metric.mem_ball, dist_zero_right] using hy))))
    rw [iteratedFDeriv_two_diag_eq_deriv_deriv h1, iteratedFDeriv_two_diag_eq_deriv_deriv h2]
    congr 2; ext t; dsimp [vx]; rw [add_assoc]
  have hgreen := integral_laplacian_mul_eq Metric.isOpen_ball hψ_C2 hψ_comp hψ_tsupp hvx_C2
  -- So `0 ≤ ∫ y, (Δ vx y + vx y + c) * ψ y = ∫ y, vx y * (Δ ψ y + ψ y) + c * ∫ y, ψ y`.
  have hInt_lhs : Integrable (fun y : Space d => ((Δ vx) y + vx y + c) * ψ y) := by
    have hcont : ContinuousOn (fun y => (Δ vx) y + vx y + c) (Metric.ball 0 r₀) := by
      have hlap_cont : ContinuousOn (Δ vx) (Metric.ball 0 r₀) := by
        let e := EuclideanSpace.basisFun (Fin d) ℝ
        rw [InnerProductSpace.laplacian_eq_iteratedFDeriv_orthonormalBasis vx e]
        refine continuousOn_finsetSum _ fun i _ => ?_
        have h2 : ContinuousOn (iteratedFDeriv ℝ 2 vx) (Metric.ball 0 r₀) :=
          (hvx_C2.continuousOn_iteratedFDerivWithin le_rfl Metric.isOpen_ball.uniqueDiffOn).congr
            fun z hz => (iteratedFDerivWithin_of_isOpen 2 Metric.isOpen_ball hz).symm
        exact (ContinuousMultilinearMap.apply ℝ (fun _ : Fin 2 => Space d) ℝ ![e i, e i]).continuous.comp_continuousOn h2
      exact (hlap_cont.add hvx_C2.continuousOn).add continuousOn_const
    have hmul := integrable_mul_of_compact_tsupport Metric.isOpen_ball hψ_C2.continuous hψ_comp hψ_tsupp hcont
    exact hmul.congr (ae_of_all _ fun y => mul_comm _ _)
  have hlhs_nonneg : 0 ≤ ∫ y : Space d, ((Δ vx) y + vx y + c) * ψ y := by
    refine integral_nonneg fun y => ?_
    by_cases hy : y ∈ Metric.ball (0 : Space d) r₀
    · have hxy : x + y ∈ Metric.ball x r₀ := by
        rw [Metric.mem_ball, dist_eq_norm, add_sub_cancel_left]
        simpa [Metric.mem_ball, dist_zero_right] using hy
      have hsub' := hsubsol (x + y) hxy
      rw [hlap_vx y hy]
      exact mul_nonneg (by dsimp [vx]; linarith) (hg_nonneg ‖y‖)
    · have hψ0 : ψ y = 0 := by
        by_contra hne; exact hy (hψ_tsupp (subset_tsupport ψ hne))
      simp [hψ0]
  have hInt_vx_lapψ : Integrable (fun y : Space d => vx y * (Δ ψ) y) := by
    have hlap_cont : Continuous (Δ ψ) := by
      let e := EuclideanSpace.basisFun (Fin d) ℝ
      rw [InnerProductSpace.laplacian_eq_iteratedFDeriv_orthonormalBasis ψ e]
      refine continuous_finsetSum _ fun i _ => ?_
      exact (ContinuousMultilinearMap.apply ℝ (fun _ : Fin 2 => Space d) ℝ ![e i, e i]).continuous.comp
        (hψ_C2.continuous_iteratedFDeriv le_rfl)
    have hlap_supp : tsupport (Δ ψ) ⊆ tsupport ψ := by
      refine closure_minimal ?_ (isClosed_tsupport ψ)
      intro y hy
      rw [Function.mem_support] at hy
      by_contra hyn
      have h0 : ψ =ᶠ[𝓝 y] 0 := by
        filter_upwards [(isClosed_tsupport ψ).isOpen_compl.mem_nhds hyn] with z hz
        by_contra hne; exact hz (subset_tsupport ψ hne)
      have hlap0 : (Δ ψ) y = 0 := by
        let e := EuclideanSpace.basisFun (Fin d) ℝ
        rw [InnerProductSpace.laplacian_eq_iteratedFDeriv_orthonormalBasis ψ e]
        refine Finset.sum_eq_zero fun i _ => ?_
        have h1 : fderiv ℝ ψ =ᶠ[𝓝 y] 0 := by
          filter_upwards [h0.eventuallyEq_nhds] with z hz; rw [hz.fderiv_eq]; simp
        have h2 : fderiv ℝ (fderiv ℝ ψ) y = 0 := by rw [h1.fderiv_eq]; simp
        rw [iteratedFDeriv_two_apply, h2]; simp
      exact hy hlap0
    have hlap_comp : HasCompactSupport (Δ ψ) :=
      HasCompactSupport.of_support_subset_isCompact hψ_comp ((subset_tsupport _).trans hlap_supp)
    exact (integrable_mul_of_compact_tsupport Metric.isOpen_ball hlap_cont hlap_comp
      (hlap_supp.trans hψ_tsupp) hvx_C2.continuousOn).congr (ae_of_all _ fun y => mul_comm _ _)
  have hInt_vx_ψ : Integrable (fun y : Space d => vx y * ψ y) :=
    (integrable_mul_of_compact_tsupport Metric.isOpen_ball hψ_C2.continuous hψ_comp hψ_tsupp
      hvx_C2.continuousOn).congr (ae_of_all _ fun y => mul_comm _ _)
  have hInt_cψ : Integrable (fun y : Space d => c * ψ y) :=
    (hψ_C2.continuous.integrable_of_hasCompactSupport hψ_comp).const_mul c
  have hInt_rhs : Integrable (fun y : Space d => vx y * ((Δ ψ) y + ψ y) + c * ψ y) := by
    have heq : (fun y : Space d => vx y * ((Δ ψ) y + ψ y) + c * ψ y) =
        fun y => (vx y * (Δ ψ) y + vx y * ψ y) + c * ψ y := by ext y; ring
    rw [heq]
    exact (hInt_vx_lapψ.add hInt_vx_ψ).add hInt_cψ
  have hInt_lapvx_ψ : Integrable (fun y : Space d => (Δ vx) y * ψ y) := by
    have hlap_cont : ContinuousOn (Δ vx) (Metric.ball 0 r₀) := by
      let e := EuclideanSpace.basisFun (Fin d) ℝ
      rw [InnerProductSpace.laplacian_eq_iteratedFDeriv_orthonormalBasis vx e]
      refine continuousOn_finsetSum _ fun i _ => ?_
      have h2 : ContinuousOn (iteratedFDeriv ℝ 2 vx) (Metric.ball 0 r₀) :=
        (hvx_C2.continuousOn_iteratedFDerivWithin le_rfl Metric.isOpen_ball.uniqueDiffOn).congr
          fun z hz => (iteratedFDerivWithin_of_isOpen 2 Metric.isOpen_ball hz).symm
      exact (ContinuousMultilinearMap.apply ℝ (fun _ : Fin 2 => Space d) ℝ ![e i, e i]).continuous.comp_continuousOn h2
    exact (integrable_mul_of_compact_tsupport Metric.isOpen_ball hψ_C2.continuous hψ_comp hψ_tsupp hlap_cont).congr
      (ae_of_all _ fun y => mul_comm _ _)
  have hEq_green : ∫ y : Space d, ((Δ vx) y + vx y + c) * ψ y =
      ∫ y : Space d, (vx y * ((Δ ψ) y + ψ y) + c * ψ y) := by
    let a1 : Space d → ℝ := fun y => (Δ vx) y * ψ y
    let a2 : Space d → ℝ := fun y => vx y * (Δ ψ) y
    let b1 : Space d → ℝ := fun y => vx y * ψ y
    let c1 : Space d → ℝ := fun y => c * ψ y
    have h1 : (fun y : Space d => ((Δ vx) y + vx y + c) * ψ y) = fun y => (a1 y + b1 y) + c1 y := by
      ext y; dsimp [a1, b1, c1]; ring
    have h2 : (fun y : Space d => vx y * ((Δ ψ) y + ψ y) + c * ψ y) = fun y => (a2 y + b1 y) + c1 y := by
      ext y; dsimp [a2, b1, c1]; ring
    rw [h1, h2]
    have hL1 : ∫ y : Space d, (a1 y + b1 y) + c1 y = (∫ y, a1 y + b1 y) + ∫ y, c1 y :=
      integral_add (f := fun y => a1 y + b1 y) (g := c1) (hInt_lapvx_ψ.add hInt_vx_ψ) hInt_cψ
    have hL2 : ∫ y : Space d, a1 y + b1 y = (∫ y, a1 y) + ∫ y, b1 y :=
      integral_add (f := a1) (g := b1) hInt_lapvx_ψ hInt_vx_ψ
    have hR1 : ∫ y : Space d, (a2 y + b1 y) + c1 y = (∫ y, a2 y + b1 y) + ∫ y, c1 y :=
      integral_add (f := fun y => a2 y + b1 y) (g := c1) (hInt_vx_lapψ.add hInt_vx_ψ) hInt_cψ
    have hR2 : ∫ y : Space d, a2 y + b1 y = (∫ y, a2 y) + ∫ y, b1 y :=
      integral_add (f := a2) (g := b1) hInt_vx_lapψ hInt_vx_ψ
    rw [hL1, hL2, hR1, hR2]
    have hgr : ∫ y : Space d, a2 y = ∫ y : Space d, a1 y := hgreen
    rw [hgr]
  -- Convert RHS to polar coordinates and integrate by parts twice in `r`!
  rw [hEq_green, integral_eq_polar_sphereProbability hd hInt_rhs] at hlhs_nonneg
  have hradial_id : ∀ r ∈ Ioi (0 : ℝ),
      r ^ (d - 1) * (∫ θ : Metric.sphere (0 : Space d) 1,
        (vx (r • (θ : Space d)) * ((Δ ψ) (r • (θ : Space d)) + ψ (r • (θ : Space d))) +
          c * ψ (r • (θ : Space d))) ∂sphereProbability d) =
      M r * deriv (fun s => s ^ (d - 1) * deriv g s) r +
        (r ^ (d - 1) * M r + c * r ^ (d - 1)) * g r := by
    intro r hr
    have hr_pos : 0 < r := hr
    have hθ_norm : ∀ θ : Metric.sphere (0 : Space d) 1, ‖r • (θ : Space d)‖ = r := fun θ => by
      rw [norm_smul, Real.norm_eq_abs, abs_of_pos hr_pos, mem_sphere_zero_iff_norm.1 θ.2, mul_one]
    have hθ_ne : ∀ θ : Metric.sphere (0 : Space d) 1, r • (θ : Space d) ≠ 0 := fun θ => by
      rw [← norm_ne_zero_iff, hθ_norm θ]; exact hr_pos.ne'
    have hlap_val : ∀ θ : Metric.sphere (0 : Space d) 1,
        (Δ ψ) (r • (θ : Space d)) = deriv (deriv g) r + ((d : ℝ) - 1) / r * deriv g r := fun θ => by
      have := radial_laplacian (hg := hg_C2.contDiffOn) (hθ_ne θ)
      simpa [ψ, hθ_norm θ] using this
    have hψ_val : ∀ θ : Metric.sphere (0 : Space d) 1, ψ (r • (θ : Space d)) = g r := fun θ => by
      simp [ψ, hθ_norm θ]
    have : NeZero d := ⟨by omega⟩
    have hconst_int : ∫ θ : Metric.sphere (0 : Space d) 1,
        (vx (r • (θ : Space d)) * ((Δ ψ) (r • (θ : Space d)) + ψ (r • (θ : Space d))) +
          c * ψ (r • (θ : Space d))) ∂sphereProbability d =
        M r * (deriv (deriv g) r + ((d : ℝ) - 1) / r * deriv g r + g r) + c * g r := by
      simp_rw [hlap_val, hψ_val]
      by_cases hgr_supp : r ∈ Metric.closedBall rstar ε
      · have hvx_int : Integrable (fun θ : Metric.sphere (0 : Space d) 1 => vx (r • (θ : Space d)))
            (sphereProbability d) := by
          have hr_lt : r < r₀ := (hcb_sub_Ioo hgr_supp).2
          have hcont : Continuous (fun θ : Metric.sphere (0 : Space d) 1 => vx (r • (θ : Space d))) :=
            hvx_C2.continuousOn.comp_continuous (by fun_prop) fun θ => by
              rw [Metric.mem_ball, dist_zero_right, hθ_norm θ]; exact hr_lt
          exact hcont.integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
        rw [integral_add (hvx_int.mul_const _) (integrable_const _), integral_mul_const, integral_const]
        simp [M, sphericalAvg, vx]
      · have hg0 : g =ᶠ[𝓝 r] 0 := by
          filter_upwards [Metric.isClosed_closedBall.isOpen_compl.mem_nhds hgr_supp] with s hs
          by_contra hne; exact hs (hg_tsupp (subset_tsupport g hne))
        have hdg0 : deriv g =ᶠ[𝓝 r] 0 := by
          filter_upwards [hg0.eventuallyEq_nhds] with s hs; rw [hs.deriv_eq]; simp
        have h0 : g r = 0 := hg0.self_of_nhds
        have h1 : deriv g r = 0 := hdg0.self_of_nhds
        have h2 : deriv (deriv g) r = 0 := by rw [hdg0.deriv_eq]; simp
        simp [h0, h1, h2]
    rw [hconst_int]
    have hderiv_rg : deriv (fun s => s ^ (d - 1) * deriv g s) r =
        r ^ (d - 1) * (deriv (deriv g) r + ((d : ℝ) - 1) / r * deriv g r) := by
      have hp : HasDerivAt (fun s : ℝ => s ^ (d - 1)) (((d - 1 : ℕ) : ℝ) * r ^ (d - 1 - 1)) r :=
        hasDerivAt_pow (d - 1) r
      have hdg_C1 : ContDiff ℝ 1 (deriv g) := (contDiff_succ_iff_deriv.1 hg_C2).2.2
      have hdg : HasDerivAt (deriv g) (deriv (deriv g) r) r :=
        (hdg_C1.differentiable one_ne_zero r).hasDerivAt
      have hmul : HasDerivAt (fun s => s ^ (d - 1) * deriv g s)
          (((d - 1 : ℕ) : ℝ) * r ^ (d - 1 - 1) * deriv g r + r ^ (d - 1) * deriv (deriv g) r) r :=
        hp.mul hdg
      rw [hmul.deriv]
      cases d with
      | zero => omega
      | succ n =>
        cases n with
        | zero => simp
        | succ m =>
          simp only [Nat.add_sub_cancel, Nat.cast_add, Nat.cast_one]
          have : r ^ (m + 1) = r * r ^ m := by ring
          field_simp [hr_pos.ne']
          ring
    rw [hderiv_rg]
    ring
  have hpolar_eq : ∫ r in Ioi (0 : ℝ), r ^ (d - 1) *
      (∫ θ : Metric.sphere (0 : Space d) 1,
        (vx (r • (θ : Space d)) * ((Δ ψ) (r • (θ : Space d)) + ψ (r • (θ : Space d))) +
          c * ψ (r • (θ : Space d))) ∂sphereProbability d) =
      ∫ r : ℝ, Φ r * g r := by
    rw [setIntegral_congr_fun measurableSet_Ioi hradial_id]
    -- All terms vanish outside `closedBall rstar ε ⊆ Ioo 0 r₀ ⊆ Ioi 0`, so `∫ in Ioi 0 = ∫ : ℝ`.
    have hsupp_zero : ∀ r : ℝ, r ∉ Metric.closedBall rstar ε →
        g r = 0 ∧ deriv g r = 0 ∧ deriv (fun s => s ^ (d - 1) * deriv g s) r = 0 := by
      intro r hr
      have hg0 : g =ᶠ[𝓝 r] 0 := by
        filter_upwards [Metric.isClosed_closedBall.isOpen_compl.mem_nhds hr] with s hs
        by_contra hne; exact hs (hg_tsupp (subset_tsupport g hne))
      have hdg0 : deriv g =ᶠ[𝓝 r] 0 := by
        filter_upwards [hg0.eventuallyEq_nhds] with s hs; rw [hs.deriv_eq]; simp
      have hprod0 : (fun s => s ^ (d - 1) * deriv g s) =ᶠ[𝓝 r] 0 := by
        filter_upwards [hdg0] with s hs; simp [hs]
      exact ⟨hg0.self_of_nhds, hdg0.self_of_nhds, by rw [hprod0.deriv_eq]; simp⟩
    have hIoi_to_univ : ∀ F : ℝ → ℝ, (∀ r ∉ Metric.closedBall rstar ε, F r = 0) →
        ∫ r in Ioi (0 : ℝ), F r = ∫ r : ℝ, F r := by
      intro F hF
      rw [← integral_indicator measurableSet_Ioi]
      congr 1; ext r
      by_cases hr : r ∈ Ioi (0 : ℝ)
      · simp [hr]
      · have hnot : r ∉ Metric.closedBall rstar ε := fun h => hr (hcb_sub_Ioo h).1
        simp [hr, hF r hnot]
    rw [hIoi_to_univ _ fun r hr => by
      obtain ⟨h0, _, h2⟩ := hsupp_zero r hr; simp [h0, h2]]
    -- Apply 1D IBP twice on `ℝ`:
    -- `∫ M(r) * (r^(d-1) g'(r))' = - ∫ M'(r) * (r^(d-1) g'(r)) = ∫ (r^(d-1) M'(r))' * g(r)`.
    let h_rg : ℝ → ℝ := fun s => s ^ (d - 1) * deriv g s
    have hrg_tsupp : tsupport h_rg ⊆ Metric.closedBall rstar ε := by
      refine closure_minimal ?_ Metric.isClosed_closedBall
      intro r hr; rw [Function.mem_support] at hr
      by_contra hnot; exact hr (by simp [h_rg, (hsupp_zero r hnot).2.1])
    have hrg_comp : HasCompactSupport h_rg :=
      HasCompactSupport.of_support_subset_isCompact (isCompact_closedBall rstar ε)
        ((subset_tsupport h_rg).trans hrg_tsupp)
    have hrg_C1 : ContDiff ℝ 1 h_rg :=
      (contDiff_id.pow (d - 1)).mul (contDiff_succ_iff_deriv.1 hg_C2).2.2
    have hM_C1_cb : ContinuousOn M (Ioo 0 r₀) :=
      hM_cont0.mono fun r hr => ⟨by linarith [hr.1], hr.2.le⟩
    have hM'_C0_cb : ContinuousOn (deriv M) (Ioo 0 r₀) :=
      hM_cont1.mono (Ioo_subset_Ioo (by linarith) le_rfl)
    have h1D_int : ∀ (f₁ f₂ : ℝ → ℝ), Continuous f₁ → HasCompactSupport f₁ →
        tsupport f₁ ⊆ Ioo 0 r₀ → ContinuousOn f₂ (Ioo 0 r₀) → Integrable (fun r => f₁ r * f₂ r) := by
      intro f₁ f₂ hf₁ hcs hts hf₂
      have hcont : Continuous (fun r => f₁ r * f₂ r) := by
        rw [continuous_iff_continuousAt]; intro r
        by_cases hr : r ∈ Ioo 0 r₀
        · exact hf₁.continuousAt.mul (hf₂.continuousAt (isOpen_Ioo.mem_nhds hr))
        · have hrn : r ∉ tsupport f₁ := fun h => hr (hts h)
          have h0 : (fun s => f₁ s * f₂ s) =ᶠ[𝓝 r] 0 := by
            filter_upwards [(isClosed_tsupport f₁).isOpen_compl.mem_nhds hrn] with s hs
            have : f₁ s = 0 := by by_contra hne; exact hs (subset_tsupport f₁ hne)
            simp [this]
          exact continuousAt_const.congr h0.symm
      exact hcont.integrable_of_hasCompactSupport hcs.mul_right
    have hderiv_hrg_tsupp : tsupport (deriv h_rg) ⊆ Metric.closedBall rstar ε := by
      refine closure_minimal ?_ Metric.isClosed_closedBall
      intro r hr; rw [Function.mem_support] at hr
      by_contra hnot; exact hr (hsupp_zero r hnot).2.2
    have hderiv_hrg_comp : HasCompactSupport (deriv h_rg) :=
      HasCompactSupport.of_support_subset_isCompact (isCompact_closedBall rstar ε)
        ((subset_tsupport _).trans hderiv_hrg_tsupp)
    have hibp1 : ∫ r : ℝ, M r * deriv h_rg r = - ∫ r : ℝ, deriv M r * h_rg r :=
      integral_mul_deriv_eq_deriv_mul_of_integrable
        (fun r hr => hM_deriv1 r (hcb_sub_Ioo (hrg_tsupp hr)))
        (fun r _ => (hrg_C1.differentiable one_ne_zero r).hasDerivAt)
        ((h1D_int _ _ (hrg_C1.continuous_deriv le_rfl) hderiv_hrg_comp
          (hderiv_hrg_tsupp.trans hcb_sub_Ioo) hM_C1_cb).congr (ae_of_all _ fun r => mul_comm _ _))
        ((h1D_int _ _ hrg_C1.continuous hrg_comp
          (hrg_tsupp.trans hcb_sub_Ioo) hM'_C0_cb).congr (ae_of_all _ fun r => mul_comm _ _))
        ((h1D_int _ _ hrg_C1.continuous hrg_comp
          (hrg_tsupp.trans hcb_sub_Ioo) hM_C1_cb).congr (ae_of_all _ fun r => mul_comm _ _))
    have hdg_tsupp : tsupport (deriv g) ⊆ Metric.closedBall rstar ε := by
      refine closure_minimal ?_ Metric.isClosed_closedBall
      intro r hr; rw [Function.mem_support] at hr
      by_contra hnot; exact hr (hsupp_zero r hnot).2.1
    have hdg_comp : HasCompactSupport (deriv g) :=
      HasCompactSupport.of_support_subset_isCompact (isCompact_closedBall rstar ε)
        ((subset_tsupport _).trans hdg_tsupp)
    have hLM_cont : ContinuousOn (fun s => s ^ (d - 1) * deriv M s) (Ioo 0 r₀) :=
      (continuousOn_id.pow _).mul hM'_C0_cb
    have hLM'_cont : ContinuousOn (deriv (fun s => s ^ (d - 1) * deriv M s)) (Ioo 0 r₀) := by
      refine ContinuousOn.congr (f := fun r =>
          ((d - 1 : ℕ) : ℝ) * r ^ (d - 1 - 1) * deriv M r + r ^ (d - 1) * deriv (deriv M) r) ?_
        (fun r hr => (hL_deriv r hr).deriv)
      exact ((continuousOn_const.mul (continuousOn_id.pow _)).mul hM'_C0_cb).add
        ((continuousOn_id.pow _).mul (hM_cont2.mono (Ioo_subset_Ioo (by linarith) le_rfl)))
    have hibp2 : ∫ r : ℝ, (r ^ (d - 1) * deriv M r) * deriv g r =
        - ∫ r : ℝ, deriv (fun s => s ^ (d - 1) * deriv M s) r * g r :=
      integral_mul_deriv_eq_deriv_mul_of_integrable
        (fun r hr => by
          have h := hL_deriv r (hcb_sub_Ioo (hg_tsupp hr))
          rwa [h.deriv])
        (fun r _ => ((hg_C2.of_le one_le_two).differentiable one_ne_zero r).hasDerivAt)
        ((h1D_int _ _ ((hg_C2.of_le one_le_two).continuous_deriv le_rfl) hdg_comp
          (hdg_tsupp.trans hcb_sub_Ioo) hLM_cont).congr (ae_of_all _ fun r => mul_comm _ _))
        ((h1D_int _ _ hg_C2.continuous hg_comp
          (hg_tsupp.trans hcb_sub_Ioo) hLM'_cont).congr (ae_of_all _ fun r => mul_comm _ _))
        ((h1D_int _ _ hg_C2.continuous hg_comp
          (hg_tsupp.trans hcb_sub_Ioo) hLM_cont).congr (ae_of_all _ fun r => mul_comm _ _))
    have hIntA : Integrable (fun r : ℝ => M r * deriv h_rg r) :=
      (h1D_int _ _ (hrg_C1.continuous_deriv le_rfl) hderiv_hrg_comp
        (hderiv_hrg_tsupp.trans hcb_sub_Ioo) hM_C1_cb).congr (ae_of_all _ fun r => mul_comm _ _)
    have hIntB : Integrable (fun r : ℝ => (r ^ (d - 1) * M r + c * r ^ (d - 1)) * g r) := by
      have hcont : ContinuousOn (fun r : ℝ => r ^ (d - 1) * M r + c * r ^ (d - 1)) (Ioo 0 r₀) :=
        ((continuousOn_id.pow _).mul hM_C1_cb).add (continuousOn_const.mul (continuousOn_id.pow _))
      exact (h1D_int _ _ hg_C2.continuous hg_comp (hg_tsupp.trans hcb_sub_Ioo) hcont).congr
        (ae_of_all _ fun r => mul_comm _ _)
    have hIntA' : Integrable (fun r : ℝ => deriv (fun s => s ^ (d - 1) * deriv M s) r * g r) :=
      (h1D_int _ _ hg_C2.continuous hg_comp (hg_tsupp.trans hcb_sub_Ioo) hLM'_cont).congr
        (ae_of_all _ fun r => mul_comm _ _)
    have hcomm_ibp : ∫ r : ℝ, deriv M r * h_rg r = ∫ r : ℝ, (r ^ (d - 1) * deriv M r) * deriv g r := by
      congr 1; ext r; dsimp [h_rg]; ring
    rw [integral_add hIntA hIntB, hibp1, hcomm_ibp, hibp2, neg_neg, ← integral_add hIntA' hIntB]
    congr 1; ext r; dsimp [Φ]; ring
  rw [hpolar_eq] at hlhs_nonneg
  have hnonneg_int : 0 ≤ ∫ r : ℝ, Φ r * g r :=
    nonneg_of_mul_nonneg_right hlhs_nonneg (toSphere_real_univ_pos hd)
  -- Contradiction: `Φ * g ≤ 0` everywhere, continuous, and strictly `< 0` at `rstar`!
  have hΦg_cont : Continuous (fun r : ℝ => Φ r * g r) := by
    rw [continuous_iff_continuousAt]; intro r
    by_cases hr : r ∈ Ioo 0 r₀
    · exact (hΦ_cont.continuousAt (isOpen_Ioo.mem_nhds hr)).mul hg_C2.continuous.continuousAt
    · have hrn : r ∉ Metric.closedBall rstar ε := fun h => hr (hcb_sub_Ioo h)
      have h0 : (fun s => Φ s * g s) =ᶠ[𝓝 r] 0 := by
        filter_upwards [Metric.isClosed_closedBall.isOpen_compl.mem_nhds hrn] with s hs
        have : g s = 0 := by by_contra hne; exact hs (hg_tsupp (subset_tsupport g hne))
        simp [this]
      exact continuousAt_const.congr h0.symm
  have hΦg_int : Integrable (fun r : ℝ => Φ r * g r) :=
    hΦg_cont.integrable_of_hasCompactSupport hg_comp.mul_left
  have hΦg_nonpos : ∀ r : ℝ, Φ r * g r ≤ 0 := fun r => by
    by_cases hr : r ∈ Metric.closedBall rstar ε
    · exact mul_nonpos_of_nonpos_of_nonneg (le_of_lt (hcb_sub_neg hr)) (hg_nonneg r)
    · have : g r = 0 := by by_contra hne; exact hr (hg_tsupp (subset_tsupport g hne))
      simp [this]
  have hgrstar_eq : g rstar = 1 := by simp [g, Real.smoothTransition.one]
  have hneg_at : Φ rstar * g rstar < 0 := by rw [hgrstar_eq, mul_one]; exact hlt
  have hpos_int : 0 < ∫ r : ℝ, -(Φ r * g r) :=
    integral_pos_of_integrable_nonneg_nonzero hΦg_cont.neg hΦg_int.neg
      (fun r => neg_nonneg.2 (hΦg_nonpos r)) (ne_of_gt (neg_pos.2 hneg_at))
  rw [integral_neg] at hpos_int
  linarith

lemma sphericalAvg_ode_eq {d : ℕ} (hd : 1 ≤ d) {U : Set (Space d)} (hU : IsOpen U)
    {v : Space d → ℝ} (hv : ContDiffOn ℝ 2 v U) {x : Space d} {r₀ : ℝ}
    (hr₀ : 0 < r₀) (hsub : Metric.closedBall x r₀ ⊆ U)
    (hhelm : ∀ y ∈ Metric.ball x r₀, -(Δ v) y = v y) :
    ∀ r ∈ Ioo 0 r₀,
      deriv (fun s => s ^ (d - 1) * deriv (sphericalAvg v x) s) r +
      r ^ (d - 1) * sphericalAvg v x r = 0 := by
  intro r hr
  have hge := sphericalAvg_ode_ge hd hU hv hr₀ hsub (c := 0) (fun y hy => by linarith [hhelm y hy]) r hr
  have hle_neg := sphericalAvg_ode_ge hd hU hv.neg hr₀ hsub (c := 0) (fun y hy => by
    rw [laplacian_neg_apply]; linarith [hhelm y hy]) r hr
  have hneg_M : sphericalAvg (fun y => -v y) x = fun s => -sphericalAvg v x s := by
    ext s; simp [sphericalAvg, integral_neg]
  have hneg_d1 : deriv (sphericalAvg (fun y => -v y) x) = fun s => -deriv (sphericalAvg v x) s := by
    ext s; rw [hneg_M]; exact deriv.neg
  have hneg_d2 : deriv (fun s => s ^ (d - 1) * deriv (sphericalAvg (fun y => -v y) x) s) r =
      -deriv (fun s => s ^ (d - 1) * deriv (sphericalAvg v x) s) r := by
    have heq : (fun s => s ^ (d - 1) * deriv (sphericalAvg (fun y => -v y) x) s) =
        fun s => -(s ^ (d - 1) * deriv (sphericalAvg v x) s) := by
      ext s; rw [hneg_d1]; ring
    rw [heq]; exact deriv.neg
  have hneg_Mr : sphericalAvg (fun y => -v y) x r = -sphericalAvg v x r := congr_fun hneg_M r
  rw [hneg_d2, hneg_Mr] at hle_neg
  linarith

/-! ### Part 2.4: Radial Berry function `berryRadial` & Wronskian uniqueness -/

/-- `berryCovariance · z` is `C²` and solves the Helmholtz equation `-(Δ u) = u` everywhere! -/
lemma contDiff_and_helmholtz_berryCovariance {d : ℕ} (hd : 1 ≤ d) (z : Space d) :
    ContDiff ℝ 2 (fun y : Space d => berryCovariance y z) ∧
    ∀ y : Space d, -(Δ (fun w : Space d => berryCovariance w z)) y = berryCovariance y z := by
  have : NeZero d := ⟨by omega⟩
  let e := EuclideanSpace.basisFun (Fin d) ℝ
  let f : Space d → ℝ := fun y => berryCovariance y z
  let g : Fin d → Space d → ℝ := fun i y =>
    ∫ θ : Metric.sphere (0 : Space d) 1,
      -Real.sin (inner ℝ (y - z) (θ : Space d)) * (θ : Space d) i ∂sphereProbability d
  let df : Space d → Space d →L[ℝ] ℝ := fun y =>
    ∑ i : Fin d, g i y • innerSL ℝ (e i)
  have hθ_norm : ∀ θ : Metric.sphere (0 : Space d) 1, ‖(θ : Space d)‖ = 1 := fun θ =>
    mem_sphere_zero_iff_norm.1 θ.2
  have hθ_coord_le : ∀ (θ : Metric.sphere (0 : Space d) 1) (i : Fin d), |(θ : Space d) i| ≤ 1 := by
    intro θ i
    have h1 : ‖(θ : Space d) i‖ ≤ ‖(θ : Space d)‖ := PiLp.norm_apply_le (θ : Space d) i
    simpa [Real.norm_eq_abs, hθ_norm θ] using h1
  have hinnerSL_norm : ∀ θ : Metric.sphere (0 : Space d) 1, ‖innerSL ℝ (θ : Space d)‖ ≤ 1 := by
    intro θ
    refine ContinuousLinearMap.opNorm_le_bound _ zero_le_one fun u => ?_
    rw [innerSL_apply_apply, Real.norm_eq_abs, one_mul]
    calc |inner ℝ (θ : Space d) u| ≤ ‖(θ : Space d)‖ * ‖u‖ := abs_real_inner_le_norm _ _
      _ = ‖u‖ := by rw [hθ_norm θ, one_mul]
  have hlin_deriv : ∀ (θ : Metric.sphere (0 : Space d) 1) (w : Space d),
      HasFDerivAt (fun u : Space d => inner ℝ (u - z) (θ : Space d))
        (innerSL ℝ (θ : Space d)) w := by
    intro θ w
    have h1 : HasFDerivAt (fun u : Space d => u - z) (ContinuousLinearMap.id ℝ (Space d)) w :=
      (hasFDerivAt_id w).sub_const z
    have h2 := (innerSL ℝ (θ : Space d)).hasFDerivAt.comp w h1
    have heq_f : (fun u : Space d => inner ℝ (u - z) (θ : Space d)) =
        (innerSL ℝ (θ : Space d)) ∘ fun u => u - z := by
      ext u; simp [real_inner_comm]
    rw [heq_f]; simpa using h2
  have he_inner : ∀ (i : Fin d) (w : Space d), inner ℝ (e i) w = w i := fun i w => by
    dsimp [e]; rw [real_inner_comm, EuclideanSpace.inner_basisFun_real]
  -- First Fréchet derivative of `f`.
  have hdf : ∀ y : Space d, HasFDerivAt f (df y) y := by
    intro y
    have h1 : HasFDerivAt f
        (∫ θ : Metric.sphere (0 : Space d) 1,
          (-Real.sin (inner ℝ (y - z) (θ : Space d))) • innerSL ℝ (θ : Space d) ∂sphereProbability d) y := by
      refine hasFDerivAt_integral_of_dominated_of_fderiv_le (μ := sphereProbability d) (s := univ)
        (F := fun w (θ : Metric.sphere (0 : Space d) 1) => Real.cos (inner ℝ (w - z) (θ : Space d)))
        (F' := fun w (θ : Metric.sphere (0 : Space d) 1) =>
          (-Real.sin (inner ℝ (w - z) (θ : Space d))) • innerSL ℝ (θ : Space d))
        (bound := fun _ => (1 : ℝ)) univ_mem ?_ ?_ ?_ ?_ (integrable_const 1) ?_
      · exact Eventually.of_forall fun w => (by fun_prop : Continuous _).aestronglyMeasurable
      · exact (by fun_prop : Continuous _).integrable_of_hasCompactSupport
          (HasCompactSupport.of_compactSpace _)
      · exact (by fun_prop : Continuous _).aestronglyMeasurable
      · refine ae_of_all _ fun θ w _ => ?_
        rw [norm_smul, Real.norm_eq_abs, abs_neg]
        exact (mul_le_mul (Real.abs_sin_le_one _) (hinnerSL_norm θ) (norm_nonneg _) zero_le_one).trans
          (by norm_num)
      · refine ae_of_all _ fun θ w _ => (Real.hasDerivAt_cos _).comp_hasFDerivAt w (hlin_deriv θ w)
    have heq_df : (∫ θ : Metric.sphere (0 : Space d) 1,
        (-Real.sin (inner ℝ (y - z) (θ : Space d))) • innerSL ℝ (θ : Space d) ∂sphereProbability d) = df y := by
      ext v
      have hInt : Integrable (fun θ : Metric.sphere (0 : Space d) 1 =>
          (-Real.sin (inner ℝ (y - z) (θ : Space d))) • innerSL ℝ (θ : Space d)) (sphereProbability d) :=
        (by fun_prop : Continuous _).integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
      have hcomm := (ContinuousLinearMap.apply ℝ ℝ v).integral_comp_comm hInt
      dsimp only [ContinuousLinearMap.apply_apply] at hcomm
      rw [← hcomm]
      simp only [df, FunLike.coe_sum, Finset.sum_apply, smul_apply, smul_eq_mul,
        innerSL_apply_apply, he_inner]
      simp_rw [g, ← integral_mul_const]
      rw [← integral_finsetSum _ (fun i _ =>
        (by fun_prop : Continuous _).integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _))]
      congr 1; ext θ
      have hinner_eq : inner ℝ (θ : Space d) v = ∑ i : Fin d, (θ : Space d) i * v i := by
        rw [EuclideanSpace.inner_eq_star_dotProduct]
        simp [dotProduct, mul_comm]
      rw [hinner_eq, Finset.mul_sum]
      refine Finset.sum_congr rfl fun i _ => by ring
    rwa [heq_df] at h1
  -- Each coordinate partial derivative `g i` is `C¹` with explicit derivative `dg i`.
  have hg_C1 : ∀ i : Fin d, ContDiff ℝ 1 (g i) ∧ ∀ y : Space d,
      fderiv ℝ (g i) y (e i) =
        - ∫ θ : Metric.sphere (0 : Space d) 1,
          ((θ : Space d) i) ^ 2 * Real.cos (inner ℝ (y - z) (θ : Space d)) ∂sphereProbability d := by
    intro i
    let dg : Space d → Space d →L[ℝ] ℝ := fun y =>
      ∫ θ : Metric.sphere (0 : Space d) 1,
        (-Real.cos (inner ℝ (y - z) (θ : Space d)) * (θ : Space d) i) •
          innerSL ℝ (θ : Space d) ∂sphereProbability d
    have hdg : ∀ y : Space d, HasFDerivAt (g i) (dg y) y := by
      intro y
      refine hasFDerivAt_integral_of_dominated_of_fderiv_le (μ := sphereProbability d) (s := univ)
        (F := fun w (θ : Metric.sphere (0 : Space d) 1) =>
          -Real.sin (inner ℝ (w - z) (θ : Space d)) * (θ : Space d) i)
        (F' := fun w (θ : Metric.sphere (0 : Space d) 1) =>
          (-Real.cos (inner ℝ (w - z) (θ : Space d)) * (θ : Space d) i) • innerSL ℝ (θ : Space d))
        (bound := fun _ => (1 : ℝ)) univ_mem ?_ ?_ ?_ ?_ (integrable_const 1) ?_
      · exact Eventually.of_forall fun w => (by fun_prop : Continuous _).aestronglyMeasurable
      · exact (by fun_prop : Continuous _).integrable_of_hasCompactSupport
          (HasCompactSupport.of_compactSpace _)
      · exact (by fun_prop : Continuous _).aestronglyMeasurable
      · refine ae_of_all _ fun θ w _ => ?_
        rw [norm_smul, Real.norm_eq_abs, abs_mul, abs_neg]
        have h1 : |Real.cos (inner ℝ (w - z) (θ : Space d))| * |(θ : Space d) i| ≤ 1 :=
          (mul_le_mul (Real.abs_cos_le_one _) (hθ_coord_le θ i) (abs_nonneg _) zero_le_one).trans
            (by norm_num)
        exact (mul_le_mul h1 (hinnerSL_norm θ) (norm_nonneg _) zero_le_one).trans (by norm_num)
      · refine ae_of_all _ fun θ w _ => ?_
        have hnsin : HasDerivAt (fun t => -Real.sin t) (-Real.cos (inner ℝ (w - z) (θ : Space d)))
            (inner ℝ (w - z) (θ : Space d)) := (Real.hasDerivAt_sin _).neg
        have hcomp := (hnsin.comp_hasFDerivAt w (hlin_deriv θ w)).mul_const ((θ : Space d) i)
        have hsmul : (-Real.cos (inner ℝ (w - z) (θ : Space d)) * (θ : Space d) i) •
            innerSL ℝ (θ : Space d) =
            (θ : Space d) i • (-Real.cos (inner ℝ (w - z) (θ : Space d))) •
              innerSL ℝ (θ : Space d) := by
          ext u; simp [smul_eq_mul]; ring
        rw [hsmul]
        exact hcomp
    have hdg_cont : Continuous dg := by
      rw [continuous_iff_continuousAt]
      intro y
      refine continuousAt_of_dominated (bound := fun _ => (1 : ℝ)) ?_ ?_ (integrable_const 1) ?_
      · exact Eventually.of_forall fun w => (by fun_prop : Continuous _).aestronglyMeasurable
      · refine Eventually.of_forall fun w => ae_of_all _ fun θ => ?_
        rw [norm_smul, Real.norm_eq_abs, abs_mul, abs_neg]
        have h1 : |Real.cos (inner ℝ (w - z) (θ : Space d))| * |(θ : Space d) i| ≤ 1 :=
          (mul_le_mul (Real.abs_cos_le_one _) (hθ_coord_le θ i) (abs_nonneg _) zero_le_one).trans
            (by norm_num)
        exact (mul_le_mul h1 (hinnerSL_norm θ) (norm_nonneg _) zero_le_one).trans (by norm_num)
      · refine ae_of_all _ fun θ => by fun_prop
    have hC1 : ContDiff ℝ 1 (g i) := by
      rw [contDiff_one_iff_fderiv]
      refine ⟨fun y => (hdg y).differentiableAt, ?_⟩
      have heq : fderiv ℝ (g i) = dg := funext fun y => (hdg y).fderiv
      rwa [heq]
    refine ⟨hC1, fun y => ?_⟩
    rw [(hdg y).fderiv]
    have hInt : Integrable (fun θ : Metric.sphere (0 : Space d) 1 =>
        (-Real.cos (inner ℝ (y - z) (θ : Space d)) * (θ : Space d) i) •
          innerSL ℝ (θ : Space d)) (sphereProbability d) :=
      (by fun_prop : Continuous _).integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
    have hcomm := (ContinuousLinearMap.apply ℝ ℝ (e i)).integral_comp_comm hInt
    dsimp only [ContinuousLinearMap.apply_apply] at hcomm
    dsimp only [dg]
    rw [← hcomm, ← integral_neg]
    congr 1; ext θ
    simp only [smul_apply, smul_eq_mul, innerSL_apply_apply]
    rw [real_inner_comm (e i) (θ : Space d), he_inner]
    ring
  have hf_C2 : ContDiff ℝ 2 f := by
    rw [show (2 : WithTop ℕ∞) = (1 : ℕ) + 1 by rfl, contDiff_succ_iff_fderiv]
    refine ⟨fun y => (hdf y).differentiableAt, by simp, ?_⟩
    have heq : fderiv ℝ f = df := funext fun y => (hdf y).fderiv
    rw [heq]
    exact ContDiff.sum fun i _ => (hg_C1 i).1.smul contDiff_const
  refine ⟨hf_C2, fun y => ?_⟩
  rw [InnerProductSpace.laplacian_eq_iteratedFDeriv_orthonormalBasis f e]
  have h2_apply : ∀ i : Fin d,
      iteratedFDeriv ℝ 2 f y ![e i, e i] =
        - ∫ θ : Metric.sphere (0 : Space d) 1,
          ((θ : Space d) i) ^ 2 * Real.cos (inner ℝ (y - z) (θ : Space d)) ∂sphereProbability d := by
    intro i
    have heq_fderiv_i : (fun w => fderiv ℝ f w (e i)) = g i := by
      ext w
      rw [(hdf w).fderiv]
      simp only [df, FunLike.coe_sum, Finset.sum_apply, smul_apply, smul_eq_mul,
        innerSL_apply_apply]
      have hkronecker : ∀ j : Fin d, inner ℝ (e j) (e i) = if j = i then 1 else 0 := fun j =>
        orthonormal_iff_ite.1 e.orthonormal j i
      simp [hkronecker]
    have hdiff_df : DifferentiableAt ℝ (fderiv ℝ f) y :=
      (hf_C2.fderiv_right (by norm_num)).differentiable one_ne_zero y
    have hclm := hdiff_df.hasFDerivAt.clm_apply (hasFDerivAt_const (e i) y)
    have hclm_eq : fderiv ℝ (fun w => fderiv ℝ f w (e i)) y (e i) =
        iteratedFDeriv ℝ 2 f y ![e i, e i] := by
      rw [hclm.fderiv]; simp [iteratedFDeriv_two_apply]
    rw [← hclm_eq, heq_fderiv_i]
    exact (hg_C1 i).2 y
  dsimp only
  simp_rw [h2_apply, Finset.sum_neg_distrib, neg_neg]
  rw [← integral_finsetSum _ (fun i _ =>
    (by fun_prop : Continuous _).integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _))]
  dsimp [f, berryCovariance]
  congr 1; ext θ
  rw [← Finset.sum_mul]
  have hsum1 : ∑ i : Fin d, ((θ : Space d) i) ^ 2 = 1 := by
    have := EuclideanSpace.norm_sq_eq (θ : Space d)
    rw [hθ_norm θ, one_pow] at this
    calc ∑ i : Fin d, ((θ : Space d) i) ^ 2
        = ∑ i : Fin d, ‖(θ : Space d) i‖ ^ 2 := by
            refine Finset.sum_congr rfl fun i _ => ?_
            rw [Real.norm_eq_abs, sq_abs]
      _ = 1 := this.symm
  rw [hsum1, one_mul]

/-- The radial Berry Bessel-type function `j_d(r) = sphericalAvg (berryCovariance · 0) 0 r`. -/
def berryRadial (d : ℕ) (r : ℝ) : ℝ :=
  sphericalAvg (fun y : Space d => berryCovariance y 0) 0 r

lemma berryRadial_zero {d : ℕ} (hd : 1 ≤ d) : berryRadial d 0 = 1 := by
  have : NeZero d := ⟨by omega⟩
  rw [berryRadial, sphericalAvg_zero hd]
  simp [berryCovariance]

lemma one_sub_sq_div_two_le_cos (t : ℝ) : 1 - t ^ 2 / 2 ≤ Real.cos t := by
  have h1 : Real.cos t = 1 - 2 * Real.sin (t / 2) ^ 2 := by
    have := Real.cos_two_mul (t / 2)
    rw [mul_div_cancel₀ _ (by norm_num : (2 : ℝ) ≠ 0)] at this
    have hsc := Real.sin_sq_add_cos_sq (t / 2)
    linarith
  have h2 : |Real.sin (t / 2)| ≤ |t / 2| := Real.abs_sin_le_abs
  have h3 : Real.sin (t / 2) ^ 2 ≤ (t / 2) ^ 2 := by
    rw [← sq_abs (Real.sin (t / 2)), ← sq_abs (t / 2)]
    exact sq_le_sq' (by linarith [abs_nonneg (Real.sin (t / 2)), abs_nonneg (t / 2)]) h2
  linarith

lemma berryRadial_bounds {d : ℕ} (hd : 1 ≤ d) {r : ℝ} (hr : r ∈ Icc 0 (1 / 2)) :
    (7 / 8 : ℝ) ≤ berryRadial d r ∧ berryRadial d r ≤ 1 := by
  have : NeZero d := ⟨by omega⟩
  have hcov_bounds : ∀ y : Space d, ‖y‖ ≤ 1 / 2 → (7 / 8 : ℝ) ≤ berryCovariance y 0 ∧ berryCovariance y 0 ≤ 1 := by
    intro y hy
    constructor
    · calc (7 / 8 : ℝ) = ∫ _ : Metric.sphere (0 : Space d) 1, (7 / 8 : ℝ) ∂sphereProbability d := by
            simp
        _ ≤ ∫ θ : Metric.sphere (0 : Space d) 1,
              Real.cos (inner ℝ (y - 0) (θ : Space d)) ∂sphereProbability d := by
            refine integral_mono (integrable_const _)
              ((by fun_prop : Continuous _).integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _))
              fun θ => ?_
            have h1 := one_sub_sq_div_two_le_cos (inner ℝ (y - 0) (θ : Space d))
            have h2 : |inner ℝ (y - 0) (θ : Space d)| ≤ 1 / 2 := by
              rw [sub_zero]
              calc |inner ℝ y (θ : Space d)| ≤ ‖y‖ * ‖(θ : Space d)‖ := abs_real_inner_le_norm _ _
                _ = ‖y‖ := by rw [mem_sphere_zero_iff_norm.1 θ.2, mul_one]
                _ ≤ 1 / 2 := hy
            have h3 : (inner ℝ (y - 0) (θ : Space d)) ^ 2 ≤ (1 / 2) ^ 2 := by
              rw [← sq_abs]; nlinarith [abs_nonneg (inner ℝ (y - 0) (θ : Space d))]
            linarith
    · calc berryCovariance y 0
          ≤ ∫ _ : Metric.sphere (0 : Space d) 1, (1 : ℝ) ∂sphereProbability d :=
            integral_mono
              ((by fun_prop : Continuous _).integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _))
              (integrable_const _) fun θ => Real.cos_le_one _
        _ = 1 := by simp
  have hnorm_r : ∀ θ : Metric.sphere (0 : Space d) 1, ‖(0 : Space d) + r • (θ : Space d)‖ ≤ 1 / 2 := by
    intro θ
    rw [zero_add, norm_smul, Real.norm_eq_abs, abs_of_nonneg hr.1, mem_sphere_zero_iff_norm.1 θ.2, mul_one]
    exact hr.2
  have hint : Integrable (fun θ : Metric.sphere (0 : Space d) 1 =>
      berryCovariance (0 + r • (θ : Space d)) 0) (sphereProbability d) :=
    ((contDiff_and_helmholtz_berryCovariance hd 0).1.continuous.comp (by fun_prop)).integrable_of_hasCompactSupport
      (HasCompactSupport.of_compactSpace _)
  constructor
  · calc (7 / 8 : ℝ) = ∫ _ : Metric.sphere (0 : Space d) 1, (7 / 8 : ℝ) ∂sphereProbability d := by simp
      _ ≤ berryRadial d r := integral_mono (integrable_const _) hint fun θ => (hcov_bounds _ (hnorm_r θ)).1
  · calc berryRadial d r ≤ ∫ _ : Metric.sphere (0 : Space d) 1, (1 : ℝ) ∂sphereProbability d :=
        integral_mono hint (integrable_const _) fun θ => (hcov_bounds _ (hnorm_r θ)).2
      _ = 1 := by simp

lemma eq_of_continuousOn_Icc_hasDerivAt_zero {f : ℝ → ℝ} {a b : ℝ} (hab : a ≤ b)
    (hcont : ContinuousOn f (Icc a b)) (hderiv : ∀ x ∈ Ioo a b, HasDerivAt f 0 x) :
    f b = f a := by
  rcases hab.eq_or_lt with rfl | hlt
  · rfl
  · obtain ⟨c, hc, hslope⟩ := exists_hasDerivAt_eq_slope f (fun _ => 0) hlt hcont
      (fun x hx => hderiv x hx)
    have hne : b - a ≠ 0 := sub_ne_zero.2 hlt.ne'
    exact sub_eq_zero.1 ((div_eq_zero_iff.1 hslope.symm).resolve_right hne)

lemma le_of_continuousOn_Icc_hasDerivAt_nonneg {f : ℝ → ℝ} {a b : ℝ} (hab : a ≤ b)
    (hcont : ContinuousOn f (Icc a b))
    (hderiv : ∀ x ∈ Ioo a b, ∃ d : ℝ, 0 ≤ d ∧ HasDerivAt f d x) :
    f a ≤ f b := by
  rcases hab.eq_or_lt with rfl | hlt
  · exact le_rfl
  · have hdiff : DifferentiableOn ℝ f (Ioo a b) := fun x hx => by
      obtain ⟨d, _, hd⟩ := hderiv x hx; exact hd.differentiableAt.differentiableWithinAt
    obtain ⟨c, hc, hslope⟩ := exists_deriv_eq_slope f hlt hcont hdiff
    obtain ⟨d, hd0, hd⟩ := hderiv c hc
    rw [hd.deriv] at hslope
    have hpos : 0 < b - a := sub_pos.2 hlt
    have : 0 ≤ (f b - f a) / (b - a) := hslope ▸ hd0
    linarith [((div_nonneg_iff.1 this).resolve_right (fun h => not_lt_of_ge h.2 hpos)).1]

/-- **Helmholtz spherical mean-value theorem**: if `3 ≤ d`, `v ∈ C²(U)` solves `-(Δ v) = v` on `U`,
and `closedBall x r₀ ⊆ U` with `0 < r₀ ≤ 1/2`, then `sphericalAvg v x r = v x * berryRadial d r`
for all `r ∈ [0, r₀]`. -/
theorem sphericalAvg_eq_mul_berryRadial {d : ℕ} (hd : 3 ≤ d) {U : Set (Space d)} (hU : IsOpen U)
    {v : Space d → ℝ} (hv : ContDiffOn ℝ 2 v U) (hhelm : ∀ y ∈ U, -(Δ v) y = v y)
    {x : Space d} {r₀ : ℝ} (hr₀ : 0 < r₀) (hr₀_le : r₀ ≤ 1 / 2)
    (hsub : Metric.closedBall x r₀ ⊆ U) :
    ∀ r ∈ Icc 0 r₀, sphericalAvg v x r = v x * berryRadial d r := by
  have hd1 : 1 ≤ d := by omega
  let M := sphericalAvg v x
  let j := berryRadial d
  obtain ⟨hM1, hM2, hM_c0, hM_c1, _⟩ := sphericalAvg_hasDerivAt hd1 hU hv hr₀ hsub
  obtain ⟨hB_C2, hB_helm⟩ := contDiff_and_helmholtz_berryCovariance hd1 0
  obtain ⟨hj1, hj2, hj_c0, hj_c1, _⟩ := sphericalAvg_hasDerivAt hd1 isOpen_univ hB_C2.contDiffOn
    (r₀ := 1) one_pos (subset_univ _)
  have hM_ode := sphericalAvg_ode_eq hd1 hU hv hr₀ hsub
    (fun y hy => hhelm y (hsub (Metric.ball_subset_closedBall hy)))
  have hj_ode := sphericalAvg_ode_eq hd1 isOpen_univ hB_C2.contDiffOn (x := 0) (r₀ := 1) one_pos
    (subset_univ _) (fun y _ => hB_helm y)
  let W : ℝ → ℝ := fun r => r ^ (d - 1) * (deriv M r * j r - M r * deriv j r)
  have hW_deriv : ∀ r ∈ Ioo 0 r₀, HasDerivAt W 0 r := by
    intro r hr
    have hr1 : r ∈ Ioo 0 1 := ⟨hr.1, lt_of_lt_of_le hr.2 (by linarith)⟩
    have hM_d : HasDerivAt M (deriv M r) r := by
      have h : HasDerivAt M _ r := hM1 r ⟨by linarith [hr.1], hr.2⟩; rwa [h.deriv]
    have hj_d : HasDerivAt j (deriv j r) r := by
      have h : HasDerivAt j _ r := hj1 r ⟨by linarith [hr1.1], hr1.2⟩; rwa [h.deriv]
    have hM'_d : HasDerivAt (deriv M) (deriv (deriv M) r) r := by
      have hev : deriv M =ᶠ[𝓝 r] fun s =>
          ∫ θ : Metric.sphere (0 : Space d) 1, fderiv ℝ v (x + s • (θ : Space d)) θ ∂sphereProbability d := by
        filter_upwards [isOpen_Ioo.mem_nhds (show r ∈ Ioo (-r₀) r₀ from ⟨by linarith [hr.1], hr.2⟩)] with s hs
        exact (hM1 s hs).deriv
      have h : HasDerivAt (deriv M) _ r := (hM2 r ⟨by linarith [hr.1], hr.2⟩).congr_of_eventuallyEq hev
      rwa [h.deriv]
    have hj'_d : HasDerivAt (deriv j) (deriv (deriv j) r) r := by
      have hev : deriv j =ᶠ[𝓝 r] fun s =>
          ∫ θ : Metric.sphere (0 : Space d) 1,
            fderiv ℝ (fun y => berryCovariance y 0) (0 + s • (θ : Space d)) θ ∂sphereProbability d := by
        filter_upwards [isOpen_Ioo.mem_nhds (show r ∈ Ioo (-1 : ℝ) 1 from ⟨by linarith [hr1.1], hr1.2⟩)] with s hs
        exact (hj1 s hs).deriv
      have h : HasDerivAt (deriv j) _ r := (hj2 r ⟨by linarith [hr1.1], hr1.2⟩).congr_of_eventuallyEq hev
      rwa [h.deriv]
    have hp : HasDerivAt (fun s : ℝ => s ^ (d - 1)) (((d - 1 : ℕ) : ℝ) * r ^ (d - 1 - 1)) r :=
      hasDerivAt_pow (d - 1) r
    have hLM : HasDerivAt (fun s : ℝ => s ^ (d - 1) * deriv M s) (-(r ^ (d - 1) * M r)) r := by
      have h : HasDerivAt (fun s : ℝ => s ^ (d - 1) * deriv M s)
          (((d - 1 : ℕ) : ℝ) * r ^ (d - 1 - 1) * deriv M r + r ^ (d - 1) * deriv (deriv M) r) r :=
        hp.mul hM'_d
      have hval := hM_ode r hr
      have hdv : deriv (fun s => s ^ (d - 1) * deriv M s) r =
          ((d - 1 : ℕ) : ℝ) * r ^ (d - 1 - 1) * deriv M r + r ^ (d - 1) * deriv (deriv M) r := h.deriv
      rw [hdv] at hval
      have heq : ((d - 1 : ℕ) : ℝ) * r ^ (d - 1 - 1) * deriv M r + r ^ (d - 1) * deriv (deriv M) r =
          -(r ^ (d - 1) * M r) := by linarith
      rwa [heq] at h
    have hLj : HasDerivAt (fun s : ℝ => s ^ (d - 1) * deriv j s) (-(r ^ (d - 1) * j r)) r := by
      have h : HasDerivAt (fun s : ℝ => s ^ (d - 1) * deriv j s)
          (((d - 1 : ℕ) : ℝ) * r ^ (d - 1 - 1) * deriv j r + r ^ (d - 1) * deriv (deriv j) r) r :=
        hp.mul hj'_d
      have hval : deriv (fun s => s ^ (d - 1) * deriv j s) r + r ^ (d - 1) * j r = 0 := hj_ode r hr1
      have hdv : deriv (fun s => s ^ (d - 1) * deriv j s) r =
          ((d - 1 : ℕ) : ℝ) * r ^ (d - 1 - 1) * deriv j r + r ^ (d - 1) * deriv (deriv j) r := h.deriv
      rw [hdv] at hval
      have heq : ((d - 1 : ℕ) : ℝ) * r ^ (d - 1 - 1) * deriv j r + r ^ (d - 1) * deriv (deriv j) r =
          -(r ^ (d - 1) * j r) := by linarith
      rwa [heq] at h
    have hW_eq : W = fun s => (s ^ (d - 1) * deriv M s) * j s - M s * (s ^ (d - 1) * deriv j s) := by
      ext s; dsimp [W]; ring
    rw [hW_eq]
    have hsub_d : HasDerivAt (fun s => (s ^ (d - 1) * deriv M s) * j s - M s * (s ^ (d - 1) * deriv j s))
        ((-(r ^ (d - 1) * M r) * j r + (r ^ (d - 1) * deriv M r) * deriv j r) -
          (deriv M r * (r ^ (d - 1) * deriv j r) + M r * -(r ^ (d - 1) * j r))) r :=
      (hLM.mul hj_d).sub (hM_d.mul hLj)
    have hzero : (-(r ^ (d - 1) * M r) * j r + (r ^ (d - 1) * deriv M r) * deriv j r) -
        (deriv M r * (r ^ (d - 1) * deriv j r) + M r * -(r ^ (d - 1) * j r)) = 0 := by ring
    rwa [hzero] at hsub_d
  have hW_cont : ContinuousOn W (Ico 0 r₀) := by
    have hsubM : Ico 0 r₀ ⊆ Ioo (-r₀) r₀ := fun s hs => ⟨by linarith [hs.1], hs.2⟩
    have hsubJ : Ico 0 r₀ ⊆ Ioo (-1 : ℝ) 1 := fun s hs => ⟨by linarith [hs.1], lt_of_lt_of_le hs.2 (by linarith)⟩
    have hsubMc : Ico 0 r₀ ⊆ Icc (-r₀) r₀ := fun s hs => ⟨by linarith [hs.1], hs.2.le⟩
    have hsubJc : Ico 0 r₀ ⊆ Icc (-1 : ℝ) 1 := fun s hs => ⟨by linarith [hs.1], by linarith [hs.2]⟩
    exact (continuousOn_id.pow _).mul
      (((hM_c1.mono hsubM).mul (hj_c0.mono hsubJc)).sub ((hM_c0.mono hsubMc).mul (hj_c1.mono hsubJ)))
  have hW_zero : ∀ r ∈ Ioo 0 r₀, W r = 0 := by
    intro r hr
    have hconst := eq_of_continuousOn_Icc_hasDerivAt_zero hr.1.le
      (hW_cont.mono (Icc_subset_Ico_right hr.2))
      (fun s hs => hW_deriv s ⟨hs.1, hs.2.trans hr.2⟩)
    rw [hconst]
    dsimp [W]
    have hd2 : d - 1 ≠ 0 := by omega
    simp [zero_pow hd2]
  have hj_pos : ∀ r ∈ Icc 0 r₀, 0 < j r := fun r hr =>
    lt_of_lt_of_le (by norm_num : (0 : ℝ) < 7 / 8)
      (berryRadial_bounds hd1 ⟨hr.1, hr.2.trans hr₀_le⟩).1
  have hdiv_deriv : ∀ r ∈ Ioo 0 r₀, HasDerivAt (fun s => M s / j s) 0 r := by
    intro r hr
    have hr1 : r ∈ Ioo (-1 : ℝ) 1 := ⟨by linarith [hr.1], lt_of_lt_of_le hr.2 (by linarith)⟩
    have hM_d : HasDerivAt M (deriv M r) r := by
      have h : HasDerivAt M _ r := hM1 r ⟨by linarith [hr.1], hr.2⟩; rwa [h.deriv]
    have hj_d : HasDerivAt j (deriv j r) r := by
      have h : HasDerivAt j _ r := hj1 r hr1; rwa [h.deriv]
    have hdiv : HasDerivAt (fun s => M s / j s) ((deriv M r * j r - M r * deriv j r) / j r ^ 2) r :=
      hM_d.div hj_d (hj_pos r ⟨hr.1.le, hr.2.le⟩).ne'
    have hW0 := hW_zero r hr
    dsimp [W] at hW0
    have hrpow : r ^ (d - 1) ≠ 0 := pow_ne_zero _ hr.1.ne'
    have hnum0 : deriv M r * j r - M r * deriv j r = 0 :=
      (mul_eq_zero.1 hW0).resolve_left hrpow
    rwa [hnum0, zero_div] at hdiv
  have hdiv_cont : ContinuousOn (fun s => M s / j s) (Icc 0 r₀) :=
    (hM_c0.mono (Icc_subset_Icc (by linarith) le_rfl)).div
      (hj_c0.mono (Icc_subset_Icc (by linarith) (by linarith)))
      (fun r hr => (hj_pos r hr).ne')
  intro r hr
  have hconst := eq_of_continuousOn_Icc_hasDerivAt_zero hr.1
    (hdiv_cont.mono (Icc_subset_Icc_right hr.2))
    (fun s hs => hdiv_deriv s ⟨hs.1, lt_of_lt_of_le hs.2 hr.2⟩)
  have h0 : M 0 / j 0 = v x := by
    rw [show M 0 = v x from sphericalAvg_zero hd1 v x, show j 0 = 1 from berryRadial_zero hd1, div_one]
  rw [h0] at hconst
  exact (div_eq_iff (hj_pos r hr).ne').1 hconst

/-! ### Part 2.5: Helmholtz Reproducing Kernel, Closed Helmholtz Spaces & Elliptic Regularity -/

/-- Smooth radial bump supported strictly inside `(1/8, 3/8)` with `rhoBump (1/4) = 1`. -/
def rhoBump (r : ℝ) : ℝ :=
  Real.smoothTransition (8 * r - 1) * Real.smoothTransition (3 - 8 * r)

lemma contDiff_rhoBump : ContDiff ℝ ∞ rhoBump := by
  have h1 : ContDiff ℝ ∞ (fun r : ℝ => Real.smoothTransition (8 * r - 1)) :=
    (Real.smoothTransition.contDiff (n := ⊤)).comp ((contDiff_const.mul contDiff_id).sub contDiff_const)
  have h2 : ContDiff ℝ ∞ (fun r : ℝ => Real.smoothTransition (3 - 8 * r)) :=
    (Real.smoothTransition.contDiff (n := ⊤)).comp (contDiff_const.sub (contDiff_const.mul contDiff_id))
  exact h1.mul h2

lemma rhoBump_nonneg (r : ℝ) : 0 ≤ rhoBump r :=
  mul_nonneg (Real.smoothTransition.nonneg _) (Real.smoothTransition.nonneg _)

lemma rhoBump_le_one (r : ℝ) : rhoBump r ≤ 1 := by
  unfold rhoBump
  have h1 := Real.smoothTransition.le_one (8 * r - 1)
  have h2 := Real.smoothTransition.le_one (3 - 8 * r)
  have hn1 := Real.smoothTransition.nonneg (8 * r - 1)
  have hn2 := Real.smoothTransition.nonneg (3 - 8 * r)
  nlinarith

lemma rhoBump_eq_zero_of_le {r : ℝ} (hr : r ≤ 1 / 8) : rhoBump r = 0 := by
  unfold rhoBump
  rw [Real.smoothTransition.zero_of_nonpos (x := 8 * r - 1) (by linarith), zero_mul]

lemma rhoBump_eq_zero_of_ge {r : ℝ} (hr : 3 / 8 ≤ r) : rhoBump r = 0 := by
  unfold rhoBump
  rw [Real.smoothTransition.zero_of_nonpos (x := 3 - 8 * r) (by linarith), mul_zero]

lemma rhoBump_quarter : rhoBump (1 / 4) = 1 := by
  unfold rhoBump
  rw [Real.smoothTransition.one_of_one_le (by norm_num),
      Real.smoothTransition.one_of_one_le (by norm_num), mul_one]

lemma contDiff_rhoBump_norm {d : ℕ} : ContDiff ℝ ∞ (fun y : Space d => rhoBump ‖y‖) := by
  rw [contDiff_iff_contDiffAt]
  intro y
  by_cases hy : y = 0
  · subst hy
    have hev : (fun z : Space d => rhoBump ‖z‖) =ᶠ[𝓝 (0 : Space d)] fun _ => (0 : ℝ) := by
      filter_upwards [Metric.ball_mem_nhds (0 : Space d) (by norm_num : (0 : ℝ) < 1 / 8)] with z hz
      rw [Metric.mem_ball, dist_zero_right] at hz
      exact rhoBump_eq_zero_of_le hz.le
    exact contDiffAt_const.congr_of_eventuallyEq hev
  · exact contDiff_rhoBump.contDiffAt.comp y (contDiffAt_norm ℝ hy)

lemma tsupport_rhoBump_norm_subset {d : ℕ} :
    tsupport (fun y : Space d => rhoBump ‖y‖) ⊆ Metric.closedBall (0 : Space d) (3 / 8) := by
  refine closure_minimal (fun y hy => ?_) Metric.isClosed_closedBall
  by_contra hnot
  rw [Metric.mem_closedBall, dist_zero_right, not_le] at hnot
  exact hy (rhoBump_eq_zero_of_ge hnot.le)

lemma hasCompactSupport_rhoBump_norm {d : ℕ} :
    HasCompactSupport (fun y : Space d => rhoBump ‖y‖) :=
  HasCompactSupport.of_support_subset_isCompact (isCompact_closedBall 0 (3 / 8))
    (subset_closure.trans tsupport_rhoBump_norm_subset)

lemma continuous_berryRadial {d : ℕ} (hd : 1 ≤ d) : Continuous (berryRadial d) := by
  have : NeZero d := ⟨by omega⟩
  rw [continuous_iff_continuousAt]
  intro r
  refine continuousAt_of_dominated (bound := fun _ => (1 : ℝ)) ?_ ?_ (integrable_const 1) ?_
  · exact Eventually.of_forall fun s =>
      ((contDiff_and_helmholtz_berryCovariance hd 0).1.continuous.comp (by fun_prop)).aestronglyMeasurable
  · refine Eventually.of_forall fun s => ae_of_all _ fun θ => ?_
    rw [Real.norm_eq_abs]
    have hle : |berryCovariance (0 + s • (θ : Space d)) 0| ≤ 1 := by
      calc |berryCovariance (0 + s • (θ : Space d)) 0|
          ≤ ∫ ψ : Metric.sphere (0 : Space d) 1,
              |Real.cos (inner ℝ ((0 + s • (θ : Space d)) - 0) (ψ : Space d))| ∂sphereProbability d := by
              simpa [berryCovariance, Real.norm_eq_abs] using
                norm_integral_le_integral_norm
                  (fun ψ : Metric.sphere (0 : Space d) 1 =>
                    Real.cos (inner ℝ ((0 + s • (θ : Space d)) - 0) (ψ : Space d)))
        _ ≤ ∫ _ : Metric.sphere (0 : Space d) 1, (1 : ℝ) ∂sphereProbability d :=
              integral_mono
                ((by fun_prop : Continuous _).integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _))
                (integrable_const 1) fun ψ => Real.abs_cos_le_one _
        _ = 1 := by simp
    exact hle
  · refine ae_of_all _ fun θ =>
      ((contDiff_and_helmholtz_berryCovariance hd 0).1.continuous.comp (by fun_prop)).continuousAt

/-- Normalization constant `∫ y, rhoBump ‖y‖ * berryRadial d ‖y‖ dy` for the Helmholtz reproducing kernel. -/
noncomputable def kernelNorm (d : ℕ) : ℝ :=
  ∫ y : Space d, rhoBump ‖y‖ * berryRadial d ‖y‖

lemma kernelNorm_pos {d : ℕ} (hd : 1 ≤ d) : 0 < kernelNorm d := by
  let f : Space d → ℝ := fun y => rhoBump ‖y‖ * berryRadial d ‖y‖
  have hf_cont : Continuous f :=
    contDiff_rhoBump_norm.continuous.mul ((continuous_berryRadial hd).comp continuous_norm)
  have hf_cs : HasCompactSupport f :=
    hasCompactSupport_rhoBump_norm.mul_right
  have hf_int : Integrable f := hf_cont.integrable_of_hasCompactSupport hf_cs
  have hf_nonneg : ∀ y : Space d, 0 ≤ f y := fun y => by
    dsimp [f]
    by_cases hy : ‖y‖ ≤ 3 / 8
    · exact mul_nonneg (rhoBump_nonneg _)
        (le_trans (by norm_num) (berryRadial_bounds hd ⟨norm_nonneg y, by linarith⟩).1)
    · push Not at hy
      rw [rhoBump_eq_zero_of_ge hy.le, zero_mul]
  let e0 : Space d := EuclideanSpace.basisFun (Fin d) ℝ ⟨0, by omega⟩
  let y0 : Space d := (1 / 4 : ℝ) • e0
  have hy0_norm : ‖y0‖ = 1 / 4 := by
    rw [norm_smul, Real.norm_eq_abs, abs_of_pos (by norm_num : (0 : ℝ) < 1 / 4),
      (EuclideanSpace.basisFun (Fin d) ℝ).orthonormal.1 _, mul_one]
  have hf_y0_ne : f y0 ≠ 0 := by
    dsimp [f]
    rw [hy0_norm, rhoBump_quarter, one_mul]
    have hpos : (7 / 8 : ℝ) ≤ berryRadial d (1 / 4) :=
      (berryRadial_bounds hd ⟨by norm_num, by norm_num⟩).1
    linarith
  exact integral_pos_of_integrable_nonneg_nonzero hf_cont hf_int hf_nonneg hf_y0_ne

/-- Smooth compactly supported radial Helmholtz reproducing kernel supported in `closedBall 0 (3/8)`. -/
noncomputable def helmholtzKernel (d : ℕ) (y : Space d) : ℝ :=
  (kernelNorm d)⁻¹ * rhoBump ‖y‖

lemma contDiff_helmholtzKernel {d : ℕ} : ContDiff ℝ ∞ (helmholtzKernel d) :=
  contDiff_const.mul contDiff_rhoBump_norm

lemma helmholtzKernel_neg {d : ℕ} (y : Space d) : helmholtzKernel d (-y) = helmholtzKernel d y := by
  simp [helmholtzKernel]

lemma tsupport_helmholtzKernel_subset {d : ℕ} :
    tsupport (helmholtzKernel d) ⊆ Metric.closedBall (0 : Space d) (3 / 8) := by
  refine (tsupport_mul_subset_right (f := fun _ : Space d => (kernelNorm d)⁻¹)
    (g := fun y : Space d => rhoBump ‖y‖)).trans tsupport_rhoBump_norm_subset

lemma hasCompactSupport_helmholtzKernel {d : ℕ} : HasCompactSupport (helmholtzKernel d) :=
  HasCompactSupport.of_support_subset_isCompact (isCompact_closedBall 0 (3 / 8))
    (subset_closure.trans tsupport_helmholtzKernel_subset)

lemma integral_helmholtzKernel_mul_berryRadial {d : ℕ} (hd : 1 ≤ d) :
    ∫ y : Space d, helmholtzKernel d y * berryRadial d ‖y‖ = 1 := by
  have heq : (fun y : Space d => helmholtzKernel d y * berryRadial d ‖y‖) =
      fun y => (kernelNorm d)⁻¹ * (rhoBump ‖y‖ * berryRadial d ‖y‖) := by
    ext y; simp [helmholtzKernel, mul_assoc]
  rw [heq, integral_const_mul]
  exact inv_mul_cancel₀ (kernelNorm_pos hd).ne'

/-- Partial derivative along a fixed direction `v` preserves `ContDiff ℝ ∞` and shrinks `tsupport`. -/
lemma contDiff_partialDeriv {d : ℕ} {f : Space d → ℝ} (hf : ContDiff ℝ ∞ f) (v : Space d) :
    ContDiff ℝ ∞ (fun x : Space d => fderiv ℝ f x v) := by
  have h1 : ContDiff ℝ ∞ (fderiv ℝ f) := hf.fderiv_right (by simp)
  exact (ContinuousLinearMap.apply ℝ ℝ v).contDiff.comp h1

lemma tsupport_partialDeriv_subset {d : ℕ} {f : Space d → ℝ} (v : Space d) :
    tsupport (fun x : Space d => fderiv ℝ f x v) ⊆ tsupport f := by
  refine closure_minimal (fun x hx => ?_) isClosed_closure
  by_contra hnot
  have hev : f =ᶠ[𝓝 x] fun _ => (0 : ℝ) := notMem_tsupport_iff_eventuallyEq.1 hnot
  have hfd : fderiv ℝ f x = 0 := by
    rw [hev.fderiv_eq]; exact fderiv_const_apply 0
  exact hx (by simp [hfd])

lemma hasCompactSupport_partialDeriv {d : ℕ} {f : Space d → ℝ} (hf : HasCompactSupport f) (v : Space d) :
    HasCompactSupport (fun x : Space d => fderiv ℝ f x v) :=
  HasCompactSupport.of_support_subset_isCompact hf (subset_closure.trans (tsupport_partialDeriv_subset v))

lemma iteratedFDeriv_two_eq_partialDeriv {d : ℕ} {f : Space d → ℝ} (hf : ContDiff ℝ 2 f)
    (x v w : Space d) :
    iteratedFDeriv ℝ 2 f x ![v, w] = fderiv ℝ (fun z => fderiv ℝ f z w) x v := by
  have hdiff : DifferentiableAt ℝ (fderiv ℝ f) x :=
    (hf.fderiv_right (by norm_num)).differentiable one_ne_zero x
  have hclm := hdiff.hasFDerivAt.clm_apply (hasFDerivAt_const w x)
  rw [hclm.fderiv]; simp [iteratedFDeriv_two_apply]

lemma laplacian_eq_sum_partialDeriv {d : ℕ} {f : Space d → ℝ} (hf : ContDiff ℝ 2 f) (x : Space d) :
    Δ f x = ∑ i : Fin d, fderiv ℝ (fun z => fderiv ℝ f z (EuclideanSpace.basisFun (Fin d) ℝ i)) x
      (EuclideanSpace.basisFun (Fin d) ℝ i) := by
  rw [InnerProductSpace.laplacian_eq_iteratedFDeriv_orthonormalBasis f (EuclideanSpace.basisFun (Fin d) ℝ)]
  refine Finset.sum_congr rfl fun i _ => ?_
  exact iteratedFDeriv_two_eq_partialDeriv hf x _ _

lemma contDiff_laplacian {d : ℕ} {f : Space d → ℝ} (hf : ContDiff ℝ ∞ f) :
    ContDiff ℝ ∞ (Δ f) := by
  have heq : Δ f = fun x => ∑ i : Fin d,
      fderiv ℝ (fun z => fderiv ℝ f z (EuclideanSpace.basisFun (Fin d) ℝ i)) x
        (EuclideanSpace.basisFun (Fin d) ℝ i) :=
    funext fun x => laplacian_eq_sum_partialDeriv (hf.of_le (by simp)) x
  rw [heq]
  exact ContDiff.sum fun i _ => contDiff_partialDeriv (contDiff_partialDeriv hf _) _

lemma tsupport_laplacian_subset {d : ℕ} {f : Space d → ℝ} :
    tsupport (Δ f) ⊆ tsupport f := by
  refine closure_minimal (fun x hx => ?_) isClosed_closure
  by_contra hnot
  have hev : f =ᶠ[𝓝 x] fun _ => (0 : ℝ) := notMem_tsupport_iff_eventuallyEq.1 hnot
  have hlap : Δ f x = 0 := by
    rw [InnerProductSpace.laplacian_eq_iteratedFDeriv_orthonormalBasis f (EuclideanSpace.basisFun (Fin d) ℝ)]
    have h2 : iteratedFDeriv ℝ 2 f x = 0 := by
      rw [(hev.iteratedFDeriv ℝ 2).eq_of_nhds]
      exact congr_fun (iteratedFDeriv_const_of_ne (𝕜 := ℝ) (E := Space d) (by norm_num : (2 : ℕ) ≠ 0) (0 : ℝ)) x
    simp [h2]
  exact hx hlap

/-- Smooth compactly supported residual kernel `-(Δ K) - K` whose convolution annihilates Helmholtz solutions. -/
noncomputable def helmholtzResidKernel (d : ℕ) (y : Space d) : ℝ :=
  -(Δ (helmholtzKernel d)) y - helmholtzKernel d y

lemma contDiff_helmholtzResidKernel {d : ℕ} : ContDiff ℝ ∞ (helmholtzResidKernel d) :=
  (contDiff_laplacian contDiff_helmholtzKernel).neg.sub contDiff_helmholtzKernel

lemma tsupport_helmholtzResidKernel_subset {d : ℕ} :
    tsupport (helmholtzResidKernel d) ⊆ Metric.closedBall (0 : Space d) (3 / 8) := by
  refine (tsupport_sub (f := fun y => -(Δ (helmholtzKernel d)) y) (g := helmholtzKernel d)).trans ?_
  refine union_subset ?_ tsupport_helmholtzKernel_subset
  change tsupport (-(Δ (helmholtzKernel d))) ⊆ Metric.closedBall (0 : Space d) (3 / 8)
  rw [tsupport_neg]
  exact tsupport_laplacian_subset.trans tsupport_helmholtzKernel_subset

lemma hasCompactSupport_helmholtzResidKernel {d : ℕ} :
    HasCompactSupport (helmholtzResidKernel d) :=
  HasCompactSupport.of_support_subset_isCompact (isCompact_closedBall 0 (3 / 8))
    (subset_closure.trans tsupport_helmholtzResidKernel_subset)

/-- Laplacian commutes with reflection-translation `y ↦ x - y`. -/
lemma laplacian_sub_left {d : ℕ} {f : Space d → ℝ} (hf : ContDiff ℝ 2 f) (x y : Space d) :
    Δ (fun w : Space d => f (x - w)) y = Δ f (x - y) := by
  let g : Space d → ℝ := fun w => f (x - w)
  have hsub_C2 : ContDiff ℝ 2 (fun w : Space d => x - w) := contDiff_const.sub contDiff_id
  have hg_C2 : ContDiff ℝ 2 g := hf.comp hsub_C2
  have hfd_sub : ∀ w : Space d, HasFDerivAt (fun u : Space d => x - u)
      (-ContinuousLinearMap.id ℝ (Space d)) w := fun w => by
    have h : HasFDerivAt (fun u : Space d => x - u)
        ((0 : Space d →L[ℝ] Space d) - ContinuousLinearMap.id ℝ (Space d)) w :=
      (hasFDerivAt_const x w).sub (hasFDerivAt_id w)
    rwa [zero_sub] at h
  have hfd_g : ∀ (w v : Space d), fderiv ℝ g w v = -fderiv ℝ f (x - w) v := fun w v => by
    have hcomp : HasFDerivAt g (fderiv ℝ f (x - w) ∘L (-ContinuousLinearMap.id ℝ (Space d))) w :=
      (hf.differentiable (by norm_num) (x - w)).hasFDerivAt.comp w (hfd_sub w)
    rw [hcomp.fderiv]; simp
  rw [laplacian_eq_sum_partialDeriv hg_C2 y, laplacian_eq_sum_partialDeriv hf (x - y)]
  refine Finset.sum_congr rfl fun i _ => ?_
  let ei := EuclideanSpace.basisFun (Fin d) ℝ i
  have heq : (fun w => fderiv ℝ g w ei) = fun w => -fderiv ℝ f (x - w) ei := funext fun w => hfd_g w ei
  rw [heq]
  have hC1_f : ContDiff ℝ 1 (fun z => fderiv ℝ f z ei) :=
    (ContinuousLinearMap.apply ℝ ℝ ei).contDiff.comp (hf.fderiv_right (by norm_num))
  have hcomp : HasFDerivAt (fun w => -fderiv ℝ f (x - w) ei)
      (-(fderiv ℝ (fun z => fderiv ℝ f z ei) (x - y) ∘L (-ContinuousLinearMap.id ℝ (Space d)))) y :=
    ((hC1_f.differentiable one_ne_zero (x - y)).hasFDerivAt.comp y (hfd_sub y)).neg
  rw [hcomp.fderiv]; simp [ei]

/-- Reproducing formula for any `C²` Helmholtz solution `-(Δ v) = v` on a neighborhood of `closedBall x (1/2)`. -/
theorem helmholtz_reproducing {d : ℕ} (hd : 3 ≤ d) {U : Set (Space d)} (hU : IsOpen U)
    {v : Space d → ℝ} (hv : ContDiffOn ℝ 2 v U) (hhelm : ∀ y ∈ U, -(Δ v) y = v y)
    {x : Space d} (hsub : Metric.closedBall x (1 / 2) ⊆ U) :
    v x = ∫ y : Space d, v y * helmholtzKernel d (x - y) := by
  have hd1 : 1 ≤ d := by omega
  have : NeZero d := ⟨by omega⟩
  -- Change of variables `y = x + z`, using evenness of `helmholtzKernel`.
  have hshift : ∫ y : Space d, v y * helmholtzKernel d (x - y) =
      ∫ z : Space d, v (x + z) * helmholtzKernel d z := by
    rw [← integral_add_left_eq_self (fun y => v y * helmholtzKernel d (x - y)) x]
    congr 1; ext z
    rw [show x - (x + z) = -z by abel, helmholtzKernel_neg]
  rw [hshift]
  -- Continuity and integrability of `z ↦ v (x + z) * helmholtzKernel d z`.
  let F : Space d → ℝ := fun z => v (x + z) * helmholtzKernel d z
  have hF_cont : Continuous F := by
    rw [continuous_iff_continuousAt]
    intro z
    by_cases hz : ‖z‖ < 1 / 2
    · have hxz : x + z ∈ U := hsub (by
        rw [Metric.mem_closedBall, dist_eq_norm, add_sub_cancel_left]; exact hz.le)
      have hv_at : ContinuousAt (fun w => v (x + w)) z :=
        (hv.continuousOn.continuousAt (hU.mem_nhds hxz)).comp (continuous_const.add continuous_id).continuousAt
      exact hv_at.mul contDiff_helmholtzKernel.continuous.continuousAt
    · push Not at hz
      have hev : F =ᶠ[𝓝 z] fun _ => (0 : ℝ) := by
        filter_upwards [Metric.isClosed_closedBall.isOpen_compl.mem_nhds (show z ∈ (Metric.closedBall (0 : Space d) (3 / 8))ᶜ by
          simp only [mem_compl_iff, Metric.mem_closedBall, dist_zero_right, not_le]; linarith)] with w hw
        have hK0 : helmholtzKernel d w = 0 := by
          by_contra hne
          exact hw (tsupport_helmholtzKernel_subset (subset_closure hne))
        simp [F, hK0]
      exact continuousAt_const.congr hev.symm
  have hF_int : Integrable F :=
    hF_cont.integrable_of_hasCompactSupport hasCompactSupport_helmholtzKernel.mul_left
  -- Apply polar integration and `sphericalAvg_eq_mul_berryRadial`.
  rw [integral_eq_polar_sphereProbability hd1 hF_int]
  have hmean := sphericalAvg_eq_mul_berryRadial hd hU hv hhelm (r₀ := 1 / 2) (by norm_num) le_rfl hsub
  have hinner_eq : ∀ r ∈ Ioi (0 : ℝ),
      ∫ θ : Metric.sphere (0 : Space d) 1, F (r • (θ : Space d)) ∂sphereProbability d =
      v x * ∫ θ : Metric.sphere (0 : Space d) 1,
        helmholtzKernel d (r • (θ : Space d)) * berryRadial d ‖r • (θ : Space d)‖ ∂sphereProbability d := by
    intro r hr
    have hr_pos : 0 < r := hr
    have hnorm : ∀ θ : Metric.sphere (0 : Space d) 1, ‖r • (θ : Space d)‖ = r := fun θ => by
      rw [norm_smul, Real.norm_eq_abs, abs_of_pos hr_pos, mem_sphere_zero_iff_norm.1 θ.2, mul_one]
    have hK_val : ∀ θ : Metric.sphere (0 : Space d) 1,
        helmholtzKernel d (r • (θ : Space d)) = (kernelNorm d)⁻¹ * rhoBump r := fun θ => by
      simp [helmholtzKernel, hnorm θ]
    dsimp only [F]
    simp_rw [hK_val, hnorm, integral_mul_const]
    rw [integral_const, smul_eq_mul]
    have hprob : (sphereProbability d).real univ = 1 := by simp
    rw [hprob, one_mul]
    change sphericalAvg v x r * ((kernelNorm d)⁻¹ * rhoBump r) =
      v x * ((kernelNorm d)⁻¹ * rhoBump r * berryRadial d r)
    by_cases hr_le : r ≤ 1 / 2
    · rw [hmean r ⟨hr_pos.le, hr_le⟩]; ring
    · push Not at hr_le
      rw [rhoBump_eq_zero_of_ge (by linarith)]; ring
  have hr_eq : ∫ r in Ioi (0 : ℝ), r ^ (d - 1) *
        (∫ θ : Metric.sphere (0 : Space d) 1, F (r • (θ : Space d)) ∂sphereProbability d) =
      v x * ∫ r in Ioi (0 : ℝ), r ^ (d - 1) *
        (∫ θ : Metric.sphere (0 : Space d) 1,
          helmholtzKernel d (r • (θ : Space d)) * berryRadial d ‖r • (θ : Space d)‖ ∂sphereProbability d) := by
    rw [← integral_const_mul]
    refine setIntegral_congr_fun measurableSet_Ioi fun r hr => ?_
    rw [hinner_eq r hr]; ring
  rw [hr_eq]
  have hKB_int : Integrable (fun z : Space d => helmholtzKernel d z * berryRadial d ‖z‖) :=
    (contDiff_helmholtzKernel.continuous.mul
      ((continuous_berryRadial hd1).comp continuous_norm)).integrable_of_hasCompactSupport
        hasCompactSupport_helmholtzKernel.mul_right
  have hpolar_KB := integral_eq_polar_sphereProbability hd1 hKB_int
  have h1 := integral_helmholtzKernel_mul_berryRadial hd1
  rw [hpolar_KB] at h1
  calc v x = v x * 1 := (mul_one _).symm
    _ = v x * (volume.toSphere.real (univ : Set (Metric.sphere (0 : Space d) 1)) *
          ∫ r in Ioi (0 : ℝ), r ^ (d - 1) *
            ∫ θ : Metric.sphere (0 : Space d) 1,
              helmholtzKernel d (r • (θ : Space d)) * berryRadial d ‖r • (θ : Space d)‖ ∂sphereProbability d) := by
        rw [h1]
    _ = volume.toSphere.real (univ : Set (Metric.sphere (0 : Space d) 1)) *
          (v x * ∫ r in Ioi (0 : ℝ), r ^ (d - 1) *
            ∫ θ : Metric.sphere (0 : Space d) 1,
              helmholtzKernel d (r • (θ : Space d)) * berryRadial d ‖r • (θ : Space d)‖ ∂sphereProbability d) := by
        ring

/-- Residual annihilation for any `C²` Helmholtz solution `-(Δ v) = v` on a neighborhood of `closedBall x (1/2)`. -/
theorem helmholtz_resid_eq_zero {d : ℕ} (_hd : 1 ≤ d) {U : Set (Space d)} (hU : IsOpen U)
    {v : Space d → ℝ} (hv : ContDiffOn ℝ 2 v U) (hhelm : ∀ y ∈ U, -(Δ v) y = v y)
    {x : Space d} (hsub : Metric.closedBall x (1 / 2) ⊆ U) :
    ∫ y : Space d, v y * helmholtzResidKernel d (x - y) = 0 := by
  let φ : Space d → ℝ := fun y => helmholtzKernel d (x - y)
  have hφ_C2 : ContDiff ℝ 2 φ :=
    (contDiff_helmholtzKernel.of_le (by simp)).comp (contDiff_const.sub contDiff_id)
  have hφ_tsupp : tsupport φ ⊆ Metric.closedBall x (3 / 8) := by
    refine closure_minimal (fun y hy => ?_) Metric.isClosed_closedBall
    have hmem : x - y ∈ Metric.closedBall (0 : Space d) (3 / 8) :=
      tsupport_helmholtzKernel_subset (subset_closure hy)
    rw [Metric.mem_closedBall, dist_zero_right] at hmem
    rw [Metric.mem_closedBall, dist_eq_norm, ← norm_neg, neg_sub]
    exact hmem
  have hφ_cs : HasCompactSupport φ :=
    HasCompactSupport.of_support_subset_isCompact (isCompact_closedBall x (3 / 8))
      (subset_closure.trans hφ_tsupp)
  have hφ_sub : tsupport φ ⊆ U :=
    hφ_tsupp.trans ((Metric.closedBall_subset_closedBall (by norm_num : (3 / 8 : ℝ) ≤ 1 / 2)).trans hsub)
  have hgreen := integral_laplacian_mul_eq hU hφ_C2 hφ_cs hφ_sub hv
  -- On `tsupport φ ⊆ U`, `(Δ v) y = -v y`.
  have hlap_v : ∫ y : Space d, (Δ v) y * φ y = -(∫ y : Space d, v y * φ y) := by
    rw [← integral_neg]
    congr 1; ext y
    by_cases hy : y ∈ tsupport φ
    · have h1 := hhelm y (hφ_sub hy)
      have h2 : (Δ v) y = -v y := by linarith
      rw [h2]; ring
    · have hφ0 : φ y = 0 := image_eq_zero_of_notMem_tsupport hy
      simp [hφ0]
  have hlap_φ : ∀ y : Space d, (Δ φ) y = (Δ (helmholtzKernel d)) (x - y) := fun y =>
    laplacian_sub_left (contDiff_helmholtzKernel.of_le (by simp)) x y
  -- Integrability of `v y * (Δ φ) y` and `v y * φ y`.
  have hv_cont_on_tsupp : ∀ {ψ : Space d → ℝ}, Continuous ψ → tsupport ψ ⊆ Metric.closedBall x (3 / 8) →
      Integrable (fun y => v y * ψ y) := by
    intro ψ hψ_cont hψ_sub
    have hprod_cont : Continuous (fun y => v y * ψ y) := by
      rw [continuous_iff_continuousAt]
      intro y
      by_cases hy : y ∈ Metric.ball x (1 / 2)
      · exact (hv.continuousOn.continuousAt
          (hU.mem_nhds (hsub (Metric.ball_subset_closedBall hy)))).mul hψ_cont.continuousAt
      · have hev : (fun z => v z * ψ z) =ᶠ[𝓝 y] fun _ => (0 : ℝ) := by
          filter_upwards [Metric.isClosed_closedBall.isOpen_compl.mem_nhds (show y ∈ (Metric.closedBall x (3 / 8))ᶜ by
            simp only [mem_compl_iff, Metric.mem_closedBall, not_le]
            rw [Metric.mem_ball, not_lt] at hy; linarith)] with z hz
          have hψ0 : ψ z = 0 := by
            by_contra hne
            exact hz (hψ_sub (subset_closure hne))
          simp [hψ0]
        exact continuousAt_const.congr hev.symm
    exact hprod_cont.integrable_of_hasCompactSupport
      (HasCompactSupport.of_support_subset_isCompact (isCompact_closedBall x (3 / 8))
        (subset_closure.trans ((tsupport_mul_subset_right).trans hψ_sub)))
  have hint1 : Integrable (fun y => v y * (Δ φ) y) :=
    hv_cont_on_tsupp (contDiff_laplacian (contDiff_helmholtzKernel.comp (contDiff_const.sub contDiff_id))).continuous
      (tsupport_laplacian_subset.trans hφ_tsupp)
  have hint2 : Integrable (fun y => v y * φ y) :=
    hv_cont_on_tsupp hφ_C2.continuous hφ_tsupp
  let f1 : Space d → ℝ := fun y => -(v y * (Δ φ) y)
  let f2 : Space d → ℝ := fun y => v y * φ y
  have heq_resid : (fun y : Space d => v y * helmholtzResidKernel d (x - y)) =
      fun y => f1 y - f2 y := by
    ext y; simp only [f1, f2, helmholtzResidKernel, ← hlap_φ y, φ]; ring
  rw [heq_resid, integral_sub (f := f1) (g := f2) hint1.neg hint2]
  dsimp only [f1, f2]
  rw [integral_neg, hgreen, hlap_v]
  ring

lemma berryCovariance_reproducing {d : ℕ} (hd : 3 ≤ d) (x z : Space d) :
    berryCovariance x z = ∫ y : Space d, berryCovariance y z * helmholtzKernel d (x - y) := by
  have hd1 : 1 ≤ d := by omega
  obtain ⟨hC2, hhelm⟩ := contDiff_and_helmholtz_berryCovariance hd1 z
  exact helmholtz_reproducing hd isOpen_univ hC2.contDiffOn (fun y _ => hhelm y) (subset_univ _)

lemma berryCovariance_resid_eq_zero {d : ℕ} (hd : 1 ≤ d) (x z : Space d) :
    ∫ y : Space d, berryCovariance y z * helmholtzResidKernel d (x - y) = 0 := by
  obtain ⟨hC2, hhelm⟩ := contDiff_and_helmholtz_berryCovariance hd z
  exact helmholtz_resid_eq_zero hd isOpen_univ hC2.contDiffOn (fun y _ => hhelm y) (subset_univ _)

/-- Convolution of a continuous field `u : Field d` with a kernel `K : Space d → ℝ`. -/
noncomputable def convField {d : ℕ} (K : Space d → ℝ) (u : Field d) (x : Space d) : ℝ :=
  ∫ y : Space d, u y * K (x - y)

lemma continuous_convField_eval {d : ℕ} {K : Space d → ℝ}
    (hK_cont : Continuous K) (hK_cs : HasCompactSupport K) (x : Space d) :
    Continuous (fun u : Field d => convField K u x) := by
  obtain ⟨R, hR_pos, hK_sub⟩ : ∃ R > 0, tsupport K ⊆ Metric.closedBall (0 : Space d) R := by
    obtain ⟨C, hC⟩ := hK_cs.isBounded.subset_closedBall (0 : Space d)
    exact ⟨max C 1, by positivity, hC.trans (Metric.closedBall_subset_closedBall (le_max_left _ _))⟩
  let S : Set (Space d) := Metric.closedBall x R
  have hS_comp : CompactSpace S := isCompact_iff_compactSpace.1 (isCompact_closedBall x R)
  let ι : C(S, Space d) := ⟨Subtype.val, continuous_subtype_val⟩
  have hK_shift_cs : HasCompactSupport (fun y : Space d => K (x - y)) :=
    HasCompactSupport.of_support_subset_isCompact (isCompact_closedBall x R) (by
      intro y hy
      have hmem := hK_sub (subset_closure hy)
      rw [Metric.mem_closedBall, dist_zero_right] at hmem
      rw [Metric.mem_closedBall, dist_eq_norm, ← norm_neg, neg_sub]
      exact hmem)
  have hK_shift_int : Integrable (fun y : Space d => |K (x - y)|) :=
    (hK_cont.comp (continuous_const.sub continuous_id)).abs.integrable_of_hasCompactSupport
      (HasCompactSupport.of_support_subset_isCompact (isCompact_closedBall x R) fun y hy => by
        have hne : K (x - y) ≠ 0 := abs_ne_zero.1 hy
        have hmem := hK_sub (subset_closure hne)
        rw [Metric.mem_closedBall, dist_zero_right] at hmem
        rw [Metric.mem_closedBall, dist_eq_norm, ← norm_neg, neg_sub]; exact hmem)
  let L : ℝ := ∫ y : Space d, |K (x - y)|
  have hL_nn : 0 ≤ L := integral_nonneg fun _ => abs_nonneg _
  rw [continuous_iff_continuousAt]
  intro u₀
  rw [Metric.continuousAt_iff']
  intro ε hε
  let δ : ℝ := ε / (L + 1)
  have hδ_pos : 0 < δ := by positivity
  let V : Set (Field d) := (fun u : Field d => u.comp ι) ⁻¹' Metric.ball (u₀.comp ι) δ
  have hV_nhds : V ∈ 𝓝 u₀ :=
    (Metric.isOpen_ball.preimage (ContinuousMap.continuous_precomp ι)).mem_nhds
      (Metric.mem_ball_self hδ_pos)
  filter_upwards [hV_nhds] with u hu
  rw [Real.dist_eq]
  have hint_u : Integrable (fun y : Space d => u y * K (x - y)) :=
    (u.continuous.mul (hK_cont.comp (continuous_const.sub continuous_id))).integrable_of_hasCompactSupport
      hK_shift_cs.mul_left
  have hint_u0 : Integrable (fun y : Space d => u₀ y * K (x - y)) :=
    (u₀.continuous.mul (hK_cont.comp (continuous_const.sub continuous_id))).integrable_of_hasCompactSupport
      hK_shift_cs.mul_left
  have hdiff : convField K u x - convField K u₀ x = ∫ y : Space d, (u y - u₀ y) * K (x - y) := by
    dsimp only [convField]
    rw [← integral_sub hint_u hint_u0]
    congr 1; ext y; ring
  rw [hdiff]
  have hbound : ∀ y : Space d, |(u y - u₀ y) * K (x - y)| ≤ δ * |K (x - y)| := by
    intro y
    rw [abs_mul]
    by_cases hy : y ∈ S
    · have hle : |u y - u₀ y| ≤ δ := by
        have h1 : |u y - u₀ y| = ‖(u.comp ι - u₀.comp ι) ⟨y, hy⟩‖ := by
          simp [Real.norm_eq_abs, ι]
        rw [h1]
        have h2 := ContinuousMap.norm_coe_le_norm (u.comp ι - u₀.comp ι) ⟨y, hy⟩
        have h3 : ‖u.comp ι - u₀.comp ι‖ < δ := by
          simpa [V, Metric.mem_ball, dist_eq_norm] using hu
        exact h2.trans h3.le
      exact mul_le_mul_of_nonneg_right hle (abs_nonneg _)
    · have hK0 : K (x - y) = 0 := by
        by_contra hne
        have hmem := hK_sub (subset_closure hne)
        rw [Metric.mem_closedBall, dist_zero_right] at hmem
        exact hy (by rw [Metric.mem_closedBall, dist_eq_norm, ← norm_neg, neg_sub]; exact hmem)
      simp [hK0]
  have hnorm_le : |∫ y : Space d, (u y - u₀ y) * K (x - y)| ≤ δ * L := by
    calc |∫ y : Space d, (u y - u₀ y) * K (x - y)|
        ≤ ∫ y : Space d, |(u y - u₀ y) * K (x - y)| := by
            simpa [Real.norm_eq_abs] using
              norm_integral_le_integral_norm (fun y : Space d => (u y - u₀ y) * K (x - y))
      _ ≤ ∫ y : Space d, δ * |K (x - y)| :=
            integral_mono (hint_u.sub hint_u0 |>.norm.congr (ae_of_all _ fun y => by
              simp [Real.norm_eq_abs, sub_mul])) (hK_shift_int.const_mul δ) hbound
      _ = δ * L := integral_const_mul δ _
  have hlt : δ * L < ε := by
    dsimp [δ]
    rw [div_mul_eq_mul_div, div_lt_iff₀ (by linarith : (0 : ℝ) < L + 1)]
    nlinarith
  exact lt_of_le_of_lt hnorm_le hlt

/-- Differentiation under the integral sign for `convField K u` when `K ∈ C¹_c`. -/
lemma hasFDerivAt_convField {d : ℕ} {K : Space d → ℝ}
    (hK : ContDiff ℝ 1 K) (hK_cs : HasCompactSupport K) (u : Field d) (x : Space d) :
    HasFDerivAt (convField K u)
      (∑ i : Fin d, convField (fun z => fderiv ℝ K z (EuclideanSpace.basisFun (Fin d) ℝ i)) u x •
        innerSL ℝ (EuclideanSpace.basisFun (Fin d) ℝ i)) x := by
  let e := EuclideanSpace.basisFun (Fin d) ℝ
  obtain ⟨R, hR_pos, hK_sub⟩ : ∃ R > 0, tsupport K ⊆ Metric.closedBall (0 : Space d) R := by
    obtain ⟨C, hC⟩ := hK_cs.isBounded.subset_closedBall (0 : Space d)
    exact ⟨max C 1, by positivity, hC.trans (Metric.closedBall_subset_closedBall (le_max_left _ _))⟩
  -- Compact box `B = closedBall x (R + 1)` contains all supports for `w ∈ ball x 1`.
  let B : Set (Space d) := Metric.closedBall x (R + 1)
  have hB_comp : IsCompact B := isCompact_closedBall x (R + 1)
  obtain ⟨Mu, hMu⟩ := hB_comp.exists_bound_of_continuousOn u.continuous.continuousOn
  have hfdK_cont : Continuous (fderiv ℝ K) := hK.continuous_fderiv one_ne_zero
  obtain ⟨MK, hMK⟩ := (isCompact_closedBall (0 : Space d) R).exists_bound_of_continuousOn hfdK_cont.continuousOn
  let M : ℝ := max Mu 0 * max MK 0
  have hM_nn : 0 ≤ M := by positivity
  have hfdK_zero : ∀ z : Space d, z ∉ Metric.closedBall (0 : Space d) R → fderiv ℝ K z = 0 := by
    intro z hz
    have hnot : z ∉ tsupport K := fun h => hz (hK_sub h)
    rw [(notMem_tsupport_iff_eventuallyEq.1 hnot).fderiv_eq]
    exact fderiv_const_apply 0
  have hfdK_bound : ∀ z : Space d, ‖fderiv ℝ K z‖ ≤ max MK 0 := fun z => by
    by_cases hz : z ∈ Metric.closedBall (0 : Space d) R
    · exact (hMK z hz).trans (le_max_left _ _)
    · rw [hfdK_zero z hz, norm_zero]; exact le_max_right _ _
  have h1 : HasFDerivAt (convField K u)
      (∫ y : Space d, u y • fderiv ℝ K (x - y)) x := by
    refine hasFDerivAt_integral_of_dominated_of_fderiv_le (μ := volume) (s := Metric.ball x 1)
      (F := fun w y => u y * K (w - y))
      (F' := fun w y => u y • fderiv ℝ K (w - y))
      (bound := B.indicator (fun _ => M)) (Metric.ball_mem_nhds x one_pos) ?_ ?_ ?_ ?_ ?_ ?_
    · exact Eventually.of_forall fun w =>
        (u.continuous.mul (hK.continuous.comp (continuous_const.sub continuous_id))).aestronglyMeasurable
    · have hK_shift_cs : HasCompactSupport (fun y : Space d => K (x - y)) :=
        HasCompactSupport.of_support_subset_isCompact (isCompact_closedBall x R) (by
          intro y hy
          have hmem := hK_sub (subset_closure hy)
          rw [Metric.mem_closedBall, dist_zero_right] at hmem
          rw [Metric.mem_closedBall, dist_eq_norm, ← norm_neg, neg_sub]
          exact hmem)
      exact (u.continuous.mul (hK.continuous.comp (continuous_const.sub continuous_id))).integrable_of_hasCompactSupport
        hK_shift_cs.mul_left
    · exact (u.continuous.smul (hfdK_cont.comp (continuous_const.sub continuous_id))).aestronglyMeasurable
    · refine ae_of_all _ fun y w hw => ?_
      by_cases hy : y ∈ B
      · rw [Set.indicator_of_mem hy, norm_smul]
        have hu_le : ‖u y‖ ≤ max Mu 0 := (hMu y hy).trans (le_max_left _ _)
        exact mul_le_mul hu_le (hfdK_bound (w - y)) (norm_nonneg _) (le_max_right _ _)
      · rw [Set.indicator_of_notMem hy]
        have hwx : ‖w - x‖ < 1 := by simpa [Metric.mem_ball, dist_eq_norm] using hw
        have hxy : R + 1 < ‖y - x‖ := by
          simpa [B, Metric.mem_closedBall, dist_eq_norm, not_le] using hy
        have hwy : R < ‖w - y‖ := by
          have htri : ‖y - x‖ ≤ ‖y - w‖ + ‖w - x‖ := by
            have heq : y - x = (y - w) + (w - x) := by abel
            rw [heq]; exact norm_add_le _ _
          rw [norm_sub_rev y w] at htri
          linarith
        have hnot : w - y ∉ Metric.closedBall (0 : Space d) R := by
          simp only [Metric.mem_closedBall, dist_zero_right, not_le]; exact hwy
        rw [hfdK_zero (w - y) hnot, smul_zero, norm_zero]
    · exact (integrableOn_const (by exact measure_closedBall_lt_top.ne)).integrable_indicator
        measurableSet_closedBall
    · refine ae_of_all _ fun y w _ => ?_
      have hsub : HasFDerivAt (fun z : Space d => z - y) (ContinuousLinearMap.id ℝ (Space d)) w :=
        (hasFDerivAt_id w).sub_const y
      have hK_d : HasFDerivAt K (fderiv ℝ K (w - y)) (w - y) :=
        (hK.differentiable one_ne_zero (w - y)).hasFDerivAt
      have hcomp := (hK_d.comp w hsub).const_mul (u y)
      simpa using hcomp
  have hInt : Integrable (fun y : Space d => u y • fderiv ℝ K (x - y)) := by
    have hcs : HasCompactSupport (fun y : Space d => fderiv ℝ K (x - y)) :=
      HasCompactSupport.of_support_subset_isCompact (isCompact_closedBall x R) (by
        intro y hy
        by_contra hnot
        have hnot0 : x - y ∉ Metric.closedBall (0 : Space d) R := by
          simp only [Metric.mem_closedBall, dist_zero_right, not_le]
          rw [Metric.mem_closedBall, dist_eq_norm, not_le] at hnot
          rwa [norm_sub_rev]
        exact hy (hfdK_zero (x - y) hnot0))
    exact (u.continuous.smul (hfdK_cont.comp (continuous_const.sub continuous_id))).integrable_of_hasCompactSupport
      hcs.smul_left
  have heq : (∫ y : Space d, u y • fderiv ℝ K (x - y)) =
      ∑ i : Fin d, convField (fun z => fderiv ℝ K z (e i)) u x • innerSL ℝ (e i) := by
    ext v
    have hcomm := (ContinuousLinearMap.apply ℝ ℝ v).integral_comp_comm hInt
    dsimp only [ContinuousLinearMap.apply_apply] at hcomm
    rw [← hcomm]
    have he_inner : ∀ (i : Fin d) (w : Space d), inner ℝ (e i) w = w i := fun i w => by
      dsimp [e]; rw [real_inner_comm, EuclideanSpace.inner_basisFun_real]
    simp only [FunLike.coe_sum, Finset.sum_apply, smul_apply, smul_eq_mul,
      innerSL_apply_apply, he_inner, convField]
    simp_rw [← integral_mul_const]
    have hInt_i : ∀ i : Fin d, Integrable (fun y : Space d =>
        u y * fderiv ℝ K (x - y) (e i) * v i) := fun i => by
      have hcs : HasCompactSupport (fun y : Space d => fderiv ℝ K (x - y) (e i)) :=
        HasCompactSupport.of_support_subset_isCompact (isCompact_closedBall x R) (by
          intro y hy
          by_contra hnot
          have hnot0 : x - y ∉ Metric.closedBall (0 : Space d) R := by
            simp only [Metric.mem_closedBall, dist_zero_right, not_le]
            rw [Metric.mem_closedBall, dist_eq_norm, not_le] at hnot
            rwa [norm_sub_rev]
          exact hy (by simp [hfdK_zero (x - y) hnot0]))
      have hcont_i : Continuous (fun y : Space d => u y * fderiv ℝ K (x - y) (e i) * v i) :=
        (u.continuous.mul ((hfdK_cont.comp (continuous_const.sub continuous_id)).clm_apply continuous_const)).mul
          continuous_const
      exact hcont_i.integrable_of_hasCompactSupport (hcs.mul_left.mul_right)
    rw [← integral_finsetSum _ fun i _ => hInt_i i]
    congr 1; ext y
    have hv_sum : v = ∑ i : Fin d, v i • e i :=
      calc v = ∑ i : Fin d, inner ℝ (e i) v • e i := (e.sum_repr' v).symm
        _ = ∑ i : Fin d, v i • e i := Finset.sum_congr rfl fun i _ => by rw [he_inner i v]
    conv_lhs => rw [hv_sum]
    simp only [map_sum, map_smul, smul_eq_mul, Finset.mul_sum]
    refine Finset.sum_congr rfl fun i _ => by ring
  rwa [heq] at h1

lemma fderiv_convField_apply {d : ℕ} {K : Space d → ℝ}
    (hK : ContDiff ℝ 1 K) (hK_cs : HasCompactSupport K) (u : Field d) (x : Space d) (i : Fin d) :
    fderiv ℝ (convField K u) x (EuclideanSpace.basisFun (Fin d) ℝ i) =
      convField (fun z => fderiv ℝ K z (EuclideanSpace.basisFun (Fin d) ℝ i)) u x := by
  rw [(hasFDerivAt_convField hK hK_cs u x).fderiv]
  simp only [FunLike.coe_sum, Finset.sum_apply, smul_apply, smul_eq_mul, innerSL_apply_apply]
  have hkronecker : ∀ j : Fin d,
      inner ℝ (EuclideanSpace.basisFun (Fin d) ℝ j) (EuclideanSpace.basisFun (Fin d) ℝ i) =
        if j = i then 1 else 0 := fun j =>
    orthonormal_iff_ite.1 (EuclideanSpace.basisFun (Fin d) ℝ).orthonormal j i
  simp_rw [hkronecker]
  simp

/-- Convolution of ANY continuous field with a `C^∞_c` kernel is `C^∞` everywhere on `ℝ^d`. -/
lemma contDiff_convField {d : ℕ} {K : Space d → ℝ}
    (hK : ContDiff ℝ ∞ K) (hK_cs : HasCompactSupport K) (u : Field d) :
    ContDiff ℝ ∞ (convField K u) := by
  rw [contDiff_infty]
  suffices h : ∀ n : ℕ, ∀ K : Space d → ℝ, ContDiff ℝ ∞ K → HasCompactSupport K →
      ContDiff ℝ n (convField K u) from fun n => h n K hK hK_cs
  intro n
  induction n with
  | zero =>
    intro K hK hK_cs
    simp only [Nat.cast_zero, contDiff_zero]
    exact Differentiable.continuous fun x =>
      (hasFDerivAt_convField (hK.of_le (by simp)) hK_cs u x).differentiableAt
  | succ m ih =>
    intro K hK hK_cs
    rw [show ((m + 1 : ℕ) : WithTop ℕ∞) = (m : ℕ) + 1 by norm_cast, contDiff_succ_iff_fderiv]
    refine ⟨fun x => (hasFDerivAt_convField (hK.of_le (by simp)) hK_cs u x).differentiableAt,
      by simp, ?_⟩
    have heq : fderiv ℝ (convField K u) = fun x =>
        ∑ i : Fin d, convField (fun z => fderiv ℝ K z (EuclideanSpace.basisFun (Fin d) ℝ i)) u x •
          innerSL ℝ (EuclideanSpace.basisFun (Fin d) ℝ i) :=
      funext fun x => (hasFDerivAt_convField (hK.of_le (by simp)) hK_cs u x).fderiv
    rw [heq]
    refine ContDiff.sum fun i _ => ?_
    exact (ih _ (contDiff_partialDeriv hK _) (hasCompactSupport_partialDeriv hK_cs _)).smul contDiff_const

lemma iteratedFDeriv_two_convField_basis {d : ℕ} {K : Space d → ℝ}
    (hK : ContDiff ℝ ∞ K) (hK_cs : HasCompactSupport K) (u : Field d) (x : Space d) (i j : Fin d) :
    iteratedFDeriv ℝ 2 (convField K u) x
        ![EuclideanSpace.basisFun (Fin d) ℝ j, EuclideanSpace.basisFun (Fin d) ℝ i] =
      convField (fun z => fderiv ℝ (fun w => fderiv ℝ K w (EuclideanSpace.basisFun (Fin d) ℝ i)) z
        (EuclideanSpace.basisFun (Fin d) ℝ j)) u x := by
  let e := EuclideanSpace.basisFun (Fin d) ℝ
  rw [iteratedFDeriv_two_eq_partialDeriv ((contDiff_convField hK hK_cs u).of_le (by simp))]
  have heq : (fun w => fderiv ℝ (convField K u) w (e i)) =
      convField (fun z => fderiv ℝ K z (e i)) u :=
    funext fun w => fderiv_convField_apply (hK.of_le (by simp)) hK_cs u w i
  rw [heq]
  exact fderiv_convField_apply ((contDiff_partialDeriv hK (e i)).of_le (by simp))
    (hasCompactSupport_partialDeriv hK_cs (e i)) u x j

lemma laplacian_convField {d : ℕ} {K : Space d → ℝ}
    (hK : ContDiff ℝ ∞ K) (hK_cs : HasCompactSupport K) (u : Field d) (x : Space d) :
    Δ (convField K u) x = convField (Δ K) u x := by
  let e := EuclideanSpace.basisFun (Fin d) ℝ
  rw [InnerProductSpace.laplacian_eq_iteratedFDeriv_orthonormalBasis _ e]
  have hterm : ∀ i : Fin d,
      iteratedFDeriv ℝ 2 (convField K u) x ![e i, e i] =
        convField (fun z => fderiv ℝ (fun w => fderiv ℝ K w (e i)) z (e i)) u x :=
    fun i => iteratedFDeriv_two_convField_basis hK hK_cs u x i i
  simp_rw [hterm, convField]
  have hint : ∀ i : Fin d, Integrable (fun y : Space d =>
      u y * fderiv ℝ (fun w => fderiv ℝ K w (e i)) (x - y) (e i)) := fun i => by
    let Ki := fun z : Space d => fderiv ℝ (fun w => fderiv ℝ K w (e i)) z (e i)
    have hKi_C : Continuous Ki := (contDiff_partialDeriv (contDiff_partialDeriv hK (e i)) (e i)).continuous
    have hKi_cs : HasCompactSupport Ki := hasCompactSupport_partialDeriv (hasCompactSupport_partialDeriv hK_cs (e i)) (e i)
    have hKi_shift_cs : HasCompactSupport (fun y : Space d => Ki (x - y)) := by
      obtain ⟨C, hC⟩ := hKi_cs.isBounded.subset_closedBall (0 : Space d)
      refine HasCompactSupport.of_support_subset_isCompact (isCompact_closedBall x (max C 1)) fun y hy => ?_
      have hmem := hC (subset_closure hy)
      rw [Metric.mem_closedBall, dist_zero_right] at hmem
      rw [Metric.mem_closedBall, dist_eq_norm, ← norm_neg, neg_sub]
      exact hmem.trans (le_max_left _ _)
    exact (u.continuous.mul (hKi_C.comp (continuous_const.sub continuous_id))).integrable_of_hasCompactSupport
      hKi_shift_cs.mul_left
  rw [← integral_finsetSum _ fun i _ => hint i]
  congr 1; ext y
  rw [← Finset.mul_sum, ← laplacian_eq_sum_partialDeriv (hK.of_le (by simp)) (x - y)]

/-- Closed subspace of continuous fields solving `-(Δ u) = u` on `ball 0 R` via reproducing & residual kernels. -/
def IsHelmholtzOnBall {d : ℕ} (R : ℝ) (u : Field d) : Prop :=
  (∀ x ∈ Metric.ball (0 : Space d) R, u x = convField (helmholtzKernel d) u x) ∧
  (∀ x ∈ Metric.ball (0 : Space d) R, convField (helmholtzResidKernel d) u x = 0)

/-- Closed subspace of continuous fields solving `-(Δ u) = u` globally on `ℝ^d`. -/
def IsHelmholtzGlobal {d : ℕ} (u : Field d) : Prop :=
  (∀ x : Space d, u x = convField (helmholtzKernel d) u x) ∧
  (∀ x : Space d, convField (helmholtzResidKernel d) u x = 0)

lemma isClosed_isHelmholtzOnBall {d : ℕ} (R : ℝ) :
    IsClosed {u : Field d | IsHelmholtzOnBall R u} := by
  have h1 : IsClosed {u : Field d | ∀ x ∈ Metric.ball (0 : Space d) R,
      u x = convField (helmholtzKernel d) u x} := by
    rw [show {u : Field d | ∀ x ∈ Metric.ball (0 : Space d) R,
        u x = convField (helmholtzKernel d) u x} =
        ⋂ x ∈ Metric.ball (0 : Space d) R, {u : Field d | u x = convField (helmholtzKernel d) u x} by
      ext u; simp]
    refine isClosed_biInter fun x _ => isClosed_eq (continuous_eval_const x)
      (continuous_convField_eval contDiff_helmholtzKernel.continuous hasCompactSupport_helmholtzKernel x)
  have h2 : IsClosed {u : Field d | ∀ x ∈ Metric.ball (0 : Space d) R,
      convField (helmholtzResidKernel d) u x = 0} := by
    rw [show {u : Field d | ∀ x ∈ Metric.ball (0 : Space d) R,
        convField (helmholtzResidKernel d) u x = 0} =
        ⋂ x ∈ Metric.ball (0 : Space d) R, {u : Field d | convField (helmholtzResidKernel d) u x = 0} by
      ext u; simp]
    refine isClosed_biInter fun x _ => isClosed_eq
      (continuous_convField_eval contDiff_helmholtzResidKernel.continuous hasCompactSupport_helmholtzResidKernel x)
      continuous_const
  exact h1.inter h2

lemma isClosed_isHelmholtzGlobal {d : ℕ} :
    IsClosed {u : Field d | IsHelmholtzGlobal u} := by
  have h1 : IsClosed {u : Field d | ∀ x : Space d, u x = convField (helmholtzKernel d) u x} := by
    rw [show {u : Field d | ∀ x : Space d, u x = convField (helmholtzKernel d) u x} =
        ⋂ x : Space d, {u : Field d | u x = convField (helmholtzKernel d) u x} by ext u; simp]
    refine isClosed_iInter fun x => isClosed_eq (continuous_eval_const x)
      (continuous_convField_eval contDiff_helmholtzKernel.continuous hasCompactSupport_helmholtzKernel x)
  have h2 : IsClosed {u : Field d | ∀ x : Space d, convField (helmholtzResidKernel d) u x = 0} := by
    rw [show {u : Field d | ∀ x : Space d, convField (helmholtzResidKernel d) u x = 0} =
        ⋂ x : Space d, {u : Field d | convField (helmholtzResidKernel d) u x = 0} by ext u; simp]
    refine isClosed_iInter fun x => isClosed_eq
      (continuous_convField_eval contDiff_helmholtzResidKernel.continuous hasCompactSupport_helmholtzResidKernel x)
      continuous_const
  exact h1.inter h2

lemma isHelmholtzOnBall_of_global {d : ℕ} {R : ℝ} {u : Field d} (hu : IsHelmholtzGlobal u) :
    IsHelmholtzOnBall R u :=
  ⟨fun x _ => hu.1 x, fun x _ => hu.2 x⟩

lemma isHelmholtzOnBall_of_helmholtz {d : ℕ} (hd : 3 ≤ d) {R : ℝ} {u : Field d}
    (hC2 : ContDiffOn ℝ 2 (u : Space d → ℝ) (Metric.ball 0 (R + 1)))
    (hhelm : ∀ y ∈ Metric.ball (0 : Space d) (R + 1), -(Δ (u : Space d → ℝ)) y = u y) :
    IsHelmholtzOnBall R u := by
  have hsub : ∀ x ∈ Metric.ball (0 : Space d) R,
      Metric.closedBall x (1 / 2) ⊆ Metric.ball (0 : Space d) (R + 1) := by
    intro x hx y hy
    rw [Metric.mem_ball, dist_zero_right] at hx ⊢
    rw [Metric.mem_closedBall, dist_eq_norm] at hy
    calc ‖y‖ = ‖(y - x) + x‖ := by congr 1; abel
      _ ≤ ‖y - x‖ + ‖x‖ := norm_add_le _ _
      _ < R + 1 := by linarith
  exact ⟨fun x hx => helmholtz_reproducing hd Metric.isOpen_ball hC2 hhelm (hsub x hx),
    fun x hx => helmholtz_resid_eq_zero (by omega) Metric.isOpen_ball hC2 hhelm (hsub x hx)⟩

lemma contDiffOn_of_isHelmholtzOnBall {d : ℕ} {R : ℝ} {u : Field d}
    (hu : IsHelmholtzOnBall R u) :
    ContDiffOn ℝ ∞ (u : Space d → ℝ) (Metric.ball 0 R) :=
  (contDiff_convField contDiff_helmholtzKernel hasCompactSupport_helmholtzKernel u).contDiffOn.congr
    fun x hx => hu.1 x hx

lemma laplacian_of_isHelmholtzOnBall {d : ℕ} {R : ℝ} {u : Field d}
    (hu : IsHelmholtzOnBall R u) {x : Space d} (hx : x ∈ Metric.ball (0 : Space d) R) :
    -(Δ (u : Space d → ℝ)) x = u x := by
  have hev : (u : Space d → ℝ) =ᶠ[𝓝 x] convField (helmholtzKernel d) u := by
    filter_upwards [Metric.isOpen_ball.mem_nhds hx] with y hy
    exact hu.1 y hy
  have hlap_eq : Δ (u : Space d → ℝ) x = Δ (convField (helmholtzKernel d) u) x := by
    rw [InnerProductSpace.laplacian_eq_iteratedFDeriv_orthonormalBasis _ (EuclideanSpace.basisFun (Fin d) ℝ),
      InnerProductSpace.laplacian_eq_iteratedFDeriv_orthonormalBasis _ (EuclideanSpace.basisFun (Fin d) ℝ)]
    dsimp only
    rw [(hev.iteratedFDeriv ℝ 2).eq_of_nhds]
  rw [hlap_eq, laplacian_convField contDiff_helmholtzKernel hasCompactSupport_helmholtzKernel u x, hu.1 x hx]
  have hres := hu.2 x hx
  have hint1 : Integrable (fun y : Space d => u y * Δ (helmholtzKernel d) (x - y)) := by
    have hcs : HasCompactSupport (fun y : Space d => Δ (helmholtzKernel d) (x - y)) :=
      HasCompactSupport.of_support_subset_isCompact (isCompact_closedBall x (3 / 8)) (by
        intro y hy
        have hmem := (tsupport_laplacian_subset.trans tsupport_helmholtzKernel_subset) (subset_closure hy)
        rw [Metric.mem_closedBall, dist_zero_right] at hmem
        rw [Metric.mem_closedBall, dist_eq_norm, ← norm_neg, neg_sub]; exact hmem)
    exact (u.continuous.mul
      ((contDiff_laplacian contDiff_helmholtzKernel).continuous.comp (continuous_const.sub continuous_id))).integrable_of_hasCompactSupport
      hcs.mul_left
  have hint2 : Integrable (fun y : Space d => u y * helmholtzKernel d (x - y)) := by
    have hcs : HasCompactSupport (fun y : Space d => helmholtzKernel d (x - y)) :=
      HasCompactSupport.of_support_subset_isCompact (isCompact_closedBall x (3 / 8)) (by
        intro y hy
        have hmem := tsupport_helmholtzKernel_subset (subset_closure hy)
        rw [Metric.mem_closedBall, dist_zero_right] at hmem
        rw [Metric.mem_closedBall, dist_eq_norm, ← norm_neg, neg_sub]; exact hmem)
    exact (u.continuous.mul
      (contDiff_helmholtzKernel.continuous.comp (continuous_const.sub continuous_id))).integrable_of_hasCompactSupport
      hcs.mul_left
  have hres_eq : convField (helmholtzResidKernel d) u x =
      -convField (Δ (helmholtzKernel d)) u x - convField (helmholtzKernel d) u x := by
    dsimp only [convField, helmholtzResidKernel]
    let f1 : Space d → ℝ := fun y => -(u y * Δ (helmholtzKernel d) (x - y))
    let f2 : Space d → ℝ := fun y => u y * helmholtzKernel d (x - y)
    have heq : (fun y : Space d => u y * (-Δ (helmholtzKernel d) (x - y) - helmholtzKernel d (x - y))) =
        fun y => f1 y - f2 y := by
      ext y; dsimp only [f1, f2]; ring
    rw [heq, integral_sub (f := f1) (g := f2) hint1.neg hint2]
    dsimp only [f1, f2]; rw [integral_neg]
  linarith

lemma contDiff_of_isHelmholtzGlobal {d : ℕ} {u : Field d} (hu : IsHelmholtzGlobal u) :
    ContDiff ℝ ∞ (u : Space d → ℝ) := by
  have heq : (u : Space d → ℝ) = convField (helmholtzKernel d) u := funext hu.1
  rw [heq]
  exact contDiff_convField contDiff_helmholtzKernel hasCompactSupport_helmholtzKernel u

lemma laplacian_of_isHelmholtzGlobal {d : ℕ} {u : Field d} (hu : IsHelmholtzGlobal u) (x : Space d) :
    -(Δ (u : Space d → ℝ)) x = u x :=
  laplacian_of_isHelmholtzOnBall (R := ‖x‖ + 1) (isHelmholtzOnBall_of_global hu) (by
    rw [Metric.mem_ball, dist_zero_right]; linarith)

/-- Elementary Cauchy–Schwarz inequality for Lebesgue integrals via quadratic discriminant. -/
lemma abs_integral_mul_le_sqrt_mul_sqrt {α : Type*} [MeasurableSpace α] {μ : Measure α}
    {f g : α → ℝ} (hf2 : Integrable (fun x => f x ^ 2) μ) (hg2 : Integrable (fun x => g x ^ 2) μ)
    (hfg : Integrable (fun x => f x * g x) μ) :
    |∫ x, f x * g x ∂μ| ≤ Real.sqrt (∫ x, f x ^ 2 ∂μ) * Real.sqrt (∫ x, g x ^ 2 ∂μ) := by
  let A : ℝ := ∫ x, f x ^ 2 ∂μ
  let B : ℝ := ∫ x, g x ^ 2 ∂μ
  let I : ℝ := ∫ x, f x * g x ∂μ
  have hA : 0 ≤ A := integral_nonneg fun x => sq_nonneg _
  have hB : 0 ≤ B := integral_nonneg fun x => sq_nonneg _
  have hquad : ∀ t : ℝ, 0 ≤ t ^ 2 * A - 2 * t * I + B := by
    intro t
    have h1 : 0 ≤ ∫ x, (t * f x - g x) ^ 2 ∂μ := integral_nonneg fun x => sq_nonneg _
    let q1 : α → ℝ := fun x => t ^ 2 * f x ^ 2
    let q2 : α → ℝ := fun x => 2 * t * (f x * g x)
    let q3 : α → ℝ := fun x => g x ^ 2
    have hexp : (fun x => (t * f x - g x) ^ 2) = fun x => (q1 x - q2 x) + q3 x := by
      ext x; dsimp only [q1, q2, q3]; ring
    rw [hexp, integral_add (f := fun x => q1 x - q2 x) (g := q3)
        ((hf2.const_mul (t ^ 2)).sub (hfg.const_mul (2 * t))) hg2,
      integral_sub (f := q1) (g := q2) (hf2.const_mul (t ^ 2)) (hfg.const_mul (2 * t))] at h1
    dsimp only [q1, q2, q3] at h1
    rw [integral_const_mul, integral_const_mul] at h1
    exact h1
  have hI2 : I ^ 2 ≤ A * B := by
    rcases hA.eq_or_lt with hA0 | hA_pos
    · have hI0 : I = 0 := by
        by_contra hne
        have hq := hquad ((B + 1) / (2 * I))
        rw [← hA0, mul_zero, zero_sub] at hq
        have hcancel : 2 * ((B + 1) / (2 * I)) * I = B + 1 := by field_simp [hne]
        linarith
      rw [hI0, ← hA0]; norm_num
    · have hq := hquad (I / A)
      have hsimp : (I / A) ^ 2 * A - 2 * (I / A) * I + B = (A * B - I ^ 2) / A := by
        field_simp [hA_pos.ne']; ring
      rw [hsimp] at hq
      have hnum : 0 ≤ A * B - I ^ 2 := by
        have := mul_nonneg hq hA_pos.le
        rwa [div_mul_cancel₀ _ hA_pos.ne'] at this
      linarith
  rw [← Real.sqrt_mul hA, ← Real.sqrt_sq_eq_abs]
  exact Real.sqrt_le_sqrt hI2

/-- Explicit `C¹`-by-`C⁰` elliptic regularity constant for `IsHelmholtzOnBall`. -/
noncomputable def helmholtzC1Const (d : ℕ) : ℝ :=
  1 + ∑ i : Fin d, ∫ z : Space d,
    |fderiv ℝ (helmholtzKernel d) z (EuclideanSpace.basisFun (Fin d) ℝ i)|

lemma helmholtzC1Const_pos (d : ℕ) : 0 < helmholtzC1Const d := by
  unfold helmholtzC1Const
  have hnn : 0 ≤ ∑ i : Fin d, ∫ z : Space d,
      |fderiv ℝ (helmholtzKernel d) z (EuclideanSpace.basisFun (Fin d) ℝ i)| :=
    Finset.sum_nonneg fun i _ => integral_nonneg fun _ => abs_nonneg _
  linarith

/-- `C⁰` closeness on `closedBall x (1/2)` implies `C¹` closeness at `x` for Helmholtz solutions. -/
theorem fderiv_sub_le_of_isHelmholtzOnBall {d : ℕ} {R : ℝ} {u v : Field d}
    (hu : IsHelmholtzOnBall R u) (hv : IsHelmholtzOnBall R v)
    {x : Space d} (hx : x ∈ Metric.ball (0 : Space d) R)
    {ε : ℝ} (hε : 0 ≤ ε) (huv : ∀ y ∈ Metric.closedBall x (1 / 2), |u y - v y| ≤ ε) :
    ‖fderiv ℝ (u : Space d → ℝ) x - fderiv ℝ (v : Space d → ℝ) x‖ ≤ helmholtzC1Const d * ε := by
  let e := EuclideanSpace.basisFun (Fin d) ℝ
  have hev_u : (u : Space d → ℝ) =ᶠ[𝓝 x] convField (helmholtzKernel d) u := by
    filter_upwards [Metric.isOpen_ball.mem_nhds hx] with y hy; exact hu.1 y hy
  have hev_v : (v : Space d → ℝ) =ᶠ[𝓝 x] convField (helmholtzKernel d) v := by
    filter_upwards [Metric.isOpen_ball.mem_nhds hx] with y hy; exact hv.1 y hy
  rw [hev_u.fderiv_eq, hev_v.fderiv_eq,
    (hasFDerivAt_convField (contDiff_helmholtzKernel.of_le (by simp)) hasCompactSupport_helmholtzKernel u x).fderiv,
    (hasFDerivAt_convField (contDiff_helmholtzKernel.of_le (by simp)) hasCompactSupport_helmholtzKernel v x).fderiv,
    ← Finset.sum_sub_distrib]
  calc ‖∑ i : Fin d, (convField (fun z => fderiv ℝ (helmholtzKernel d) z (e i)) u x • innerSL ℝ (e i) -
          convField (fun z => fderiv ℝ (helmholtzKernel d) z (e i)) v x • innerSL ℝ (e i))‖
      ≤ ∑ i : Fin d, ‖(convField (fun z => fderiv ℝ (helmholtzKernel d) z (e i)) u x -
          convField (fun z => fderiv ℝ (helmholtzKernel d) z (e i)) v x) • innerSL ℝ (e i)‖ := by
          refine (norm_sum_le _ _).trans_eq (Finset.sum_congr rfl fun i _ => ?_)
          rw [sub_smul]
    _ ≤ ∑ i : Fin d, (∫ z : Space d, |fderiv ℝ (helmholtzKernel d) z (e i)|) * ε := by
          refine Finset.sum_le_sum fun i _ => ?_
          rw [norm_smul, Real.norm_eq_abs]
          have hinner_le : ‖innerSL ℝ (e i)‖ ≤ 1 := by
            refine ContinuousLinearMap.opNorm_le_bound _ zero_le_one fun w => ?_
            rw [innerSL_apply_apply, Real.norm_eq_abs, one_mul]
            calc |inner ℝ (e i) w| ≤ ‖e i‖ * ‖w‖ := abs_real_inner_le_norm _ _
              _ = ‖w‖ := by rw [e.orthonormal.1 i, one_mul]
          refine (mul_le_mul_of_nonneg_left hinner_le (abs_nonneg _)).trans ?_
          rw [mul_one]
          let Ki : Space d → ℝ := fun z => fderiv ℝ (helmholtzKernel d) z (e i)
          have hKi_C : Continuous Ki := (contDiff_partialDeriv contDiff_helmholtzKernel (e i)).continuous
          have hKi_sub : tsupport Ki ⊆ Metric.closedBall (0 : Space d) (3 / 8) :=
            (tsupport_partialDeriv_subset (e i)).trans tsupport_helmholtzKernel_subset
          have hKi_shift_cs : HasCompactSupport (fun y : Space d => Ki (x - y)) :=
            HasCompactSupport.of_support_subset_isCompact (isCompact_closedBall x (3 / 8)) fun y hy => by
              have hmem := hKi_sub (subset_closure hy)
              rw [Metric.mem_closedBall, dist_zero_right] at hmem
              rw [Metric.mem_closedBall, dist_eq_norm, ← norm_neg, neg_sub]; exact hmem
          have hint_u : Integrable (fun y => u y * Ki (x - y)) :=
            (u.continuous.mul (hKi_C.comp (continuous_const.sub continuous_id))).integrable_of_hasCompactSupport
              hKi_shift_cs.mul_left
          have hint_v : Integrable (fun y => v y * Ki (x - y)) :=
            (v.continuous.mul (hKi_C.comp (continuous_const.sub continuous_id))).integrable_of_hasCompactSupport
              hKi_shift_cs.mul_left
          have hint_abs : Integrable (fun y => |Ki (x - y)|) :=
            (hKi_C.comp (continuous_const.sub continuous_id)).abs.integrable_of_hasCompactSupport
              (HasCompactSupport.of_support_subset_isCompact (isCompact_closedBall x (3 / 8)) fun y hy => by
                have hne : Ki (x - y) ≠ 0 := abs_ne_zero.1 hy
                have hmem := hKi_sub (subset_closure hne)
                rw [Metric.mem_closedBall, dist_zero_right] at hmem
                rw [Metric.mem_closedBall, dist_eq_norm, ← norm_neg, neg_sub]; exact hmem)
          have hdiff : convField Ki u x - convField Ki v x = ∫ y, (u y - v y) * Ki (x - y) := by
            dsimp only [convField]
            rw [← integral_sub hint_u hint_v]
            congr 1; ext y; ring
          rw [hdiff]
          calc |∫ y, (u y - v y) * Ki (x - y)|
              ≤ ∫ y, |(u y - v y) * Ki (x - y)| := by
                  simpa [Real.norm_eq_abs] using
                    norm_integral_le_integral_norm (fun y => (u y - v y) * Ki (x - y))
            _ ≤ ∫ y, ε * |Ki (x - y)| := by
                  refine integral_mono ((hint_u.sub hint_v).norm.congr (ae_of_all _ fun y => by
                    simp [Real.norm_eq_abs, sub_mul])) (hint_abs.const_mul ε) fun y => ?_
                  rw [abs_mul]
                  by_cases hy : y ∈ Metric.closedBall x (1 / 2)
                  · exact mul_le_mul_of_nonneg_right (huv y hy) (abs_nonneg _)
                  · have hKi0 : Ki (x - y) = 0 := by
                      by_contra hne
                      have hmem := hKi_sub (subset_closure hne)
                      rw [Metric.mem_closedBall, dist_zero_right] at hmem
                      exact hy (by
                        rw [Metric.mem_closedBall, dist_eq_norm, ← norm_neg, neg_sub]
                        linarith)
                    simp [hKi0]
            _ = ε * ∫ y, |Ki (x - y)| := integral_const_mul ε _
            _ = (∫ z, |Ki z|) * ε := by
                  rw [mul_comm, integral_sub_left_eq_self (fun z => |Ki z|) volume x]
    _ = (∑ i : Fin d, ∫ z : Space d, |fderiv ℝ (helmholtzKernel d) z (e i)|) * ε := by
          rw [Finset.sum_mul]
    _ ≤ helmholtzC1Const d * ε := by
          unfold helmholtzC1Const
          nlinarith

/-- Explicit `C¹ + C²`-by-`L²` elliptic regularity constant for `IsHelmholtzGlobal`. -/
noncomputable def helmholtzL2Const (d : ℕ) : ℝ :=
  1 +
    (∑ i : Fin d, Real.sqrt (∫ z : Space d,
      (fderiv ℝ (helmholtzKernel d) z (EuclideanSpace.basisFun (Fin d) ℝ i)) ^ 2)) +
    (∑ i : Fin d, ∑ j : Fin d, Real.sqrt (∫ z : Space d,
      (fderiv ℝ (fun w => fderiv ℝ (helmholtzKernel d) w (EuclideanSpace.basisFun (Fin d) ℝ i))
        z (EuclideanSpace.basisFun (Fin d) ℝ j)) ^ 2))

lemma helmholtzL2Const_pos (d : ℕ) : 0 < helmholtzL2Const d := by
  unfold helmholtzL2Const
  have h1 : 0 ≤ ∑ i : Fin d, Real.sqrt (∫ z : Space d,
      (fderiv ℝ (helmholtzKernel d) z (EuclideanSpace.basisFun (Fin d) ℝ i)) ^ 2) :=
    Finset.sum_nonneg fun _ _ => Real.sqrt_nonneg _
  have h2 : 0 ≤ ∑ i : Fin d, ∑ j : Fin d, Real.sqrt (∫ z : Space d,
      (fderiv ℝ (fun w => fderiv ℝ (helmholtzKernel d) w (EuclideanSpace.basisFun (Fin d) ℝ i))
        z (EuclideanSpace.basisFun (Fin d) ℝ j)) ^ 2) :=
    Finset.sum_nonneg fun _ _ => Finset.sum_nonneg fun _ _ => Real.sqrt_nonneg _
  linarith

/-- Pointwise `C¹` and `C²` norms of a global Helmholtz solution are controlled by its local `L²` norm on `B(x, 1/2)`. -/
theorem deriv_le_l2_of_isHelmholtzGlobal {d : ℕ} {u : Field d} (hu : IsHelmholtzGlobal u) (x : Space d) :
    ‖fderiv ℝ (u : Space d → ℝ) x‖ + ‖iteratedFDeriv ℝ 2 (u : Space d → ℝ) x‖ ≤
      helmholtzL2Const d * Real.sqrt (∫ y in Metric.ball x (1 / 2), (u y) ^ 2) := by
  let e := EuclideanSpace.basisFun (Fin d) ℝ
  have hu_eq : (u : Space d → ℝ) = convField (helmholtzKernel d) u := funext hu.1
  -- General Cauchy-Schwarz bound for `|convField ψ u x|` when `tsupport ψ ⊆ closedBall 0 (3/8)`.
  have hconv_cs : ∀ {ψ : Space d → ℝ}, Continuous ψ → tsupport ψ ⊆ Metric.closedBall (0 : Space d) (3 / 8) →
      |convField ψ u x| ≤ Real.sqrt (∫ z : Space d, (ψ z) ^ 2) *
        Real.sqrt (∫ y in Metric.ball x (1 / 2), (u y) ^ 2) := by
    intro ψ hψ_cont hψ_sub
    have hψ_shift_zero : ∀ y : Space d, y ∉ Metric.ball x (1 / 2) → ψ (x - y) = 0 := by
      intro y hy
      by_contra hne
      have hmem := hψ_sub (subset_closure hne)
      rw [Metric.mem_closedBall, dist_zero_right] at hmem
      exact hy (by rw [Metric.mem_ball, dist_eq_norm, norm_sub_rev]; linarith)
    have hball_eq : convField ψ u x = ∫ y in Metric.ball x (1 / 2), u y * ψ (x - y) := by
      dsimp only [convField]
      rw [← integral_indicator measurableSet_ball]
      congr 1; ext y
      by_cases hy : y ∈ Metric.ball x (1 / 2)
      · rw [Set.indicator_of_mem hy]
      · rw [Set.indicator_of_notMem hy, hψ_shift_zero y hy, mul_zero]
    rw [hball_eq]
    have hu2_int : IntegrableOn (fun y : Space d => (u y) ^ 2) (Metric.ball x (1 / 2)) volume :=
      ((u.continuous.pow 2).continuousOn.integrableOn_compact (isCompact_closedBall x (1 / 2))).mono_set
        Metric.ball_subset_closedBall
    have hψ2_int : IntegrableOn (fun y : Space d => (ψ (x - y)) ^ 2) (Metric.ball x (1 / 2)) volume :=
      (((hψ_cont.comp (continuous_const.sub continuous_id)).pow 2).continuousOn.integrableOn_compact
        (isCompact_closedBall x (1 / 2))).mono_set Metric.ball_subset_closedBall
    have hmul_int : IntegrableOn (fun y : Space d => u y * ψ (x - y)) (Metric.ball x (1 / 2)) volume :=
      ((u.continuous.mul (hψ_cont.comp (continuous_const.sub continuous_id))).continuousOn.integrableOn_compact
        (isCompact_closedBall x (1 / 2))).mono_set Metric.ball_subset_closedBall
    have hcs := abs_integral_mul_le_sqrt_mul_sqrt hu2_int hψ2_int hmul_int
    have hψ2_eq : ∫ y in Metric.ball x (1 / 2), (ψ (x - y)) ^ 2 = ∫ z : Space d, (ψ z) ^ 2 := by
      rw [← integral_indicator measurableSet_ball]
      have heq : (Metric.ball x (1 / 2)).indicator (fun y => (ψ (x - y)) ^ 2) =
          fun y => (ψ (x - y)) ^ 2 := by
        ext y
        by_cases hy : y ∈ Metric.ball x (1 / 2)
        · rw [Set.indicator_of_mem hy]
        · rw [Set.indicator_of_notMem hy, hψ_shift_zero y hy, zero_pow two_ne_zero]
      rw [heq, integral_sub_left_eq_self (fun z => (ψ z) ^ 2) volume x]
    rw [hψ2_eq, mul_comm] at hcs
    exact hcs
  -- Bound `‖fderiv ℝ u x‖`.
  have h1 : ‖fderiv ℝ (u : Space d → ℝ) x‖ ≤
      (∑ i : Fin d, Real.sqrt (∫ z : Space d, (fderiv ℝ (helmholtzKernel d) z (e i)) ^ 2)) *
        Real.sqrt (∫ y in Metric.ball x (1 / 2), (u y) ^ 2) := by
    conv_lhs => rw [hu_eq]
    rw [(hasFDerivAt_convField (contDiff_helmholtzKernel.of_le (by simp))
      hasCompactSupport_helmholtzKernel u x).fderiv, Finset.sum_mul]
    refine (norm_sum_le _ _).trans (Finset.sum_le_sum fun i _ => ?_)
    rw [norm_smul, Real.norm_eq_abs]
    have hinner_le : ‖innerSL ℝ (e i)‖ ≤ 1 := by
      refine ContinuousLinearMap.opNorm_le_bound _ zero_le_one fun w => ?_
      rw [innerSL_apply_apply, Real.norm_eq_abs, one_mul]
      calc |inner ℝ (e i) w| ≤ ‖e i‖ * ‖w‖ := abs_real_inner_le_norm _ _
        _ = ‖w‖ := by rw [e.orthonormal.1 i, one_mul]
    refine (mul_le_mul_of_nonneg_left hinner_le (abs_nonneg _)).trans ?_
    rw [mul_one]
    exact hconv_cs (contDiff_partialDeriv contDiff_helmholtzKernel (e i)).continuous
      ((tsupport_partialDeriv_subset (e i)).trans tsupport_helmholtzKernel_subset)
  -- Bound `‖iteratedFDeriv ℝ 2 u x‖`.
  have h2 : ‖iteratedFDeriv ℝ 2 (u : Space d → ℝ) x‖ ≤
      (∑ i : Fin d, ∑ j : Fin d, Real.sqrt (∫ z : Space d,
        (fderiv ℝ (fun w => fderiv ℝ (helmholtzKernel d) w (e i)) z (e j)) ^ 2)) *
        Real.sqrt (∫ y in Metric.ball x (1 / 2), (u y) ^ 2) := by
    conv_lhs => rw [hu_eq]
    refine ContinuousMultilinearMap.opNorm_le_bound
      (mul_nonneg (Finset.sum_nonneg fun _ _ => Finset.sum_nonneg fun _ _ => Real.sqrt_nonneg _)
        (Real.sqrt_nonneg _)) fun m => ?_
    have hprod_eq : ∏ k : Fin 2, ‖m k‖ = ‖m 0‖ * ‖m 1‖ := by simp [Fin.prod_univ_two]
    rw [hprod_eq, Real.norm_eq_abs]
    -- Expand `m 0 = ∑ j, (m 0) j • e j` and `m 1 = ∑ i, (m 1) i • e i`.
    have he_inner : ∀ (i : Fin d) (w : Space d), inner ℝ (e i) w = w i := fun i w => by
      dsimp [e]; rw [real_inner_comm, EuclideanSpace.inner_basisFun_real]
    have hm0 : m 0 = ∑ j : Fin d, (m 0) j • e j :=
      calc m 0 = ∑ j : Fin d, inner ℝ (e j) (m 0) • e j := (e.sum_repr' (m 0)).symm
        _ = ∑ j : Fin d, (m 0) j • e j := Finset.sum_congr rfl fun j _ => by rw [he_inner j (m 0)]
    have hm1 : m 1 = ∑ i : Fin d, (m 1) i • e i :=
      calc m 1 = ∑ i : Fin d, inner ℝ (e i) (m 1) • e i := (e.sum_repr' (m 1)).symm
        _ = ∑ i : Fin d, (m 1) i • e i := Finset.sum_congr rfl fun i _ => by rw [he_inner i (m 1)]
    have hmat : iteratedFDeriv ℝ 2 (convField (helmholtzKernel d) u) x m =
        ∑ i : Fin d, ∑ j : Fin d, (m 1) i * (m 0) j *
          iteratedFDeriv ℝ 2 (convField (helmholtzKernel d) u) x ![e j, e i] := by
      have hm_eq : m = ![m 0, m 1] := by
        ext k; fin_cases k <;> rfl
      rw [hm_eq, iteratedFDeriv_two_apply]
      simp only [Matrix.cons_val_zero, Matrix.cons_val_one]
      conv_lhs => rw [hm0, hm1]
      simp only [map_sum, map_smul, FunLike.coe_sum, Finset.sum_apply,
        smul_apply, smul_eq_mul, Finset.mul_sum]
      refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => ?_
      rw [iteratedFDeriv_two_apply]
      simp only [Matrix.cons_val_zero, Matrix.cons_val_one]; ring
    rw [hmat]
    calc |∑ i : Fin d, ∑ j : Fin d, (m 1) i * (m 0) j *
            iteratedFDeriv ℝ 2 (convField (helmholtzKernel d) u) x ![e j, e i]|
        ≤ ∑ i : Fin d, ∑ j : Fin d, |(m 1) i * (m 0) j *
            iteratedFDeriv ℝ 2 (convField (helmholtzKernel d) u) x ![e j, e i]| :=
          (Finset.abs_sum_le_sum_abs _ _).trans (Finset.sum_le_sum fun i _ => Finset.abs_sum_le_sum_abs _ _)
      _ ≤ ∑ i : Fin d, ∑ j : Fin d,
            (Real.sqrt (∫ z : Space d,
              (fderiv ℝ (fun w => fderiv ℝ (helmholtzKernel d) w (e i)) z (e j)) ^ 2) *
              Real.sqrt (∫ y in Metric.ball x (1 / 2), (u y) ^ 2)) * (‖m 0‖ * ‖m 1‖) := by
          refine Finset.sum_le_sum fun i _ => Finset.sum_le_sum fun j _ => ?_
          rw [abs_mul, abs_mul, iteratedFDeriv_two_convField_basis contDiff_helmholtzKernel
            hasCompactSupport_helmholtzKernel u x i j]
          have hc1 : |(m 1) i| ≤ ‖m 1‖ := by
            simpa [Real.norm_eq_abs] using PiLp.norm_apply_le (m 1) i
          have hc0 : |(m 0) j| ≤ ‖m 0‖ := by
            simpa [Real.norm_eq_abs] using PiLp.norm_apply_le (m 0) j
          have hmul_c : |(m 1) i| * |(m 0) j| ≤ ‖m 0‖ * ‖m 1‖ := by
            rw [mul_comm ‖m 0‖ ‖m 1‖]
            exact mul_le_mul hc1 hc0 (abs_nonneg _) (norm_nonneg _)
          have hcs_ij := hconv_cs
            (contDiff_partialDeriv (contDiff_partialDeriv contDiff_helmholtzKernel (e i)) (e j)).continuous
            ((tsupport_partialDeriv_subset (e j)).trans
              ((tsupport_partialDeriv_subset (e i)).trans tsupport_helmholtzKernel_subset))
          rw [mul_comm (|(m 1) i| * |(m 0) j|)]
          exact mul_le_mul hcs_ij hmul_c (mul_nonneg (abs_nonneg _) (abs_nonneg _)) (by positivity)
      _ = ((∑ i : Fin d, ∑ j : Fin d, Real.sqrt (∫ z : Space d,
              (fderiv ℝ (fun w => fderiv ℝ (helmholtzKernel d) w (e i)) z (e j)) ^ 2)) *
            Real.sqrt (∫ y in Metric.ball x (1 / 2), (u y) ^ 2)) * (‖m 0‖ * ‖m 1‖) := by
          simp_rw [← Finset.sum_mul]
  unfold helmholtzL2Const
  have hsqrt_nn : 0 ≤ Real.sqrt (∫ y in Metric.ball x (1 / 2), (u y) ^ 2) := Real.sqrt_nonneg _
  linarith

/-! ### Part 2.6: `C²` Convex Truncation `betaDelta` & Pointwise Subsolution Bound -/

/-- `C²` convex piecewise-quartic smoothing of `t ↦ max (t - 3δ/2) 0`, vanishing on `(-∞, δ]`. -/
def betaDelta (δ t : ℝ) : ℝ :=
  if t ≤ δ then 0
  else if t ≤ 2 * δ then (t - δ) ^ 3 / δ ^ 2 - (t - δ) ^ 4 / (2 * δ ^ 3)
  else t - (3 / 2) * δ

def betaDeltaDeriv (δ t : ℝ) : ℝ :=
  if t ≤ δ then 0
  else if t ≤ 2 * δ then 3 * (t - δ) ^ 2 / δ ^ 2 - 2 * (t - δ) ^ 3 / δ ^ 3
  else 1

def betaDeltaDeriv2 (δ t : ℝ) : ℝ :=
  if t ≤ δ then 0
  else if t ≤ 2 * δ then 6 * (t - δ) / δ ^ 2 - 6 * (t - δ) ^ 2 / δ ^ 3
  else 0

lemma hasDerivAt_betaDelta {δ : ℝ} (hδ : 0 < δ) (t : ℝ) :
    HasDerivAt (betaDelta δ) (betaDeltaDeriv δ t) t := by
  have hδ2 : δ ^ 2 ≠ 0 := pow_ne_zero 2 hδ.ne'
  have hδ3 : 2 * δ ^ 3 ≠ 0 := mul_ne_zero two_ne_zero (pow_ne_zero 3 hδ.ne')
  have hmid_deriv : ∀ s : ℝ, HasDerivAt
      (fun u : ℝ => (u - δ) ^ 3 / δ ^ 2 - (u - δ) ^ 4 / (2 * δ ^ 3))
      (3 * (s - δ) ^ 2 / δ ^ 2 - 2 * (s - δ) ^ 3 / δ ^ 3) s := fun s => by
    have h1 : HasDerivAt (fun u : ℝ => u - δ) 1 s := (hasDerivAt_id s).sub_const δ
    have h3 : HasDerivAt (fun u : ℝ => (u - δ) ^ 3 / δ ^ 2) (3 * (s - δ) ^ 2 / δ ^ 2) s := by
      have := ((h1.pow 3).div_const (δ ^ 2))
      convert this using 1; ring
    have h4 : HasDerivAt (fun u : ℝ => (u - δ) ^ 4 / (2 * δ ^ 3)) (2 * (s - δ) ^ 3 / δ ^ 3) s := by
      have := ((h1.pow 4).div_const (2 * δ ^ 3))
      convert this using 1; field_simp [hδ.ne']; ring
    exact h3.sub h4
  have hmid_val : ∀ u ∈ Icc δ (2 * δ),
      betaDelta δ u = (u - δ) ^ 3 / δ ^ 2 - (u - δ) ^ 4 / (2 * δ ^ 3) := by
    intro u hu
    by_cases h1 : u ≤ δ
    · have hu_eq : u = δ := le_antisymm h1 hu.1
      subst hu_eq; simp [betaDelta]
    · simp [betaDelta, h1, hu.2]
  have hge_val : ∀ u ∈ Ici (2 * δ), betaDelta δ u = u - (3 / 2) * δ := by
    intro u hu
    by_cases h2 : u ≤ 2 * δ
    · have hu_eq : u = 2 * δ := le_antisymm h2 hu
      subst hu_eq
      have hnot : ¬ (2 * δ ≤ δ) := by linarith
      simp only [betaDelta, hnot, ↓reduceIte, le_rfl]
      field_simp [hδ.ne']; ring
    · have hnot : ¬ (u ≤ δ) := by linarith [hu]
      simp [betaDelta, hnot, h2]
  rcases lt_trichotomy t δ with hlt | heq_t | hgt
  · have hev : betaDelta δ =ᶠ[𝓝 t] fun _ => (0 : ℝ) := by
      filter_upwards [Iio_mem_nhds hlt] with u hu
      simp [betaDelta, le_of_lt (Set.mem_Iio.1 hu)]
    simpa [betaDeltaDeriv, hlt.le] using (hasDerivAt_const t (0 : ℝ)).congr_of_eventuallyEq hev
  · rw [heq_t]
    have hleft : HasDerivWithinAt (betaDelta δ) 0 (Iic δ) δ := by
      refine (hasDerivWithinAt_const δ (Iic δ) (0 : ℝ)).congr (fun u hu => ?_) (by simp [betaDelta])
      simp [betaDelta, Set.mem_Iic.1 hu]
    have hright : HasDerivWithinAt (betaDelta δ) 0 (Ici δ) δ := by
      have hmid0 : HasDerivWithinAt (fun u : ℝ => (u - δ) ^ 3 / δ ^ 2 - (u - δ) ^ 4 / (2 * δ ^ 3)) 0
          (Ici δ) δ := by
        simpa using (hmid_deriv δ).hasDerivWithinAt (s := Ici δ)
      refine hmid0.congr_of_eventuallyEq_of_mem ?_ (Set.mem_Ici.2 le_rfl)
      filter_upwards [nhdsWithin_le_nhds (Iio_mem_nhds (by linarith : δ < 2 * δ)),
        self_mem_nhdsWithin] with u hu2 hu1
      exact hmid_val u ⟨Set.mem_Ici.1 hu1, le_of_lt (Set.mem_Iio.1 hu2)⟩
    have hunion : HasDerivWithinAt (betaDelta δ) 0 (Iic δ ∪ Ici δ) δ := hleft.union hright
    rw [Iic_union_Ici, hasDerivWithinAt_univ] at hunion
    simpa [betaDeltaDeriv] using hunion
  · rcases lt_trichotomy t (2 * δ) with hlt2 | heq_t2 | hgt2
    · have hev : betaDelta δ =ᶠ[𝓝 t] fun u => (u - δ) ^ 3 / δ ^ 2 - (u - δ) ^ 4 / (2 * δ ^ 3) := by
        filter_upwards [Ioo_mem_nhds hgt hlt2] with u hu
        exact hmid_val u ⟨(Set.mem_Ioo.1 hu).1.le, (Set.mem_Ioo.1 hu).2.le⟩
      have hnot : ¬ (t ≤ δ) := not_le.2 hgt
      simpa [betaDeltaDeriv, hnot, hlt2.le] using (hmid_deriv t).congr_of_eventuallyEq hev
    · rw [heq_t2]
      have hleft : HasDerivWithinAt (betaDelta δ) 1 (Iic (2 * δ)) (2 * δ) := by
        have hmid1 : HasDerivWithinAt (fun u : ℝ => (u - δ) ^ 3 / δ ^ 2 - (u - δ) ^ 4 / (2 * δ ^ 3)) 1
            (Iic (2 * δ)) (2 * δ) := by
          have h := (hmid_deriv (2 * δ)).hasDerivWithinAt (s := Iic (2 * δ))
          have hval : 3 * (2 * δ - δ) ^ 2 / δ ^ 2 - 2 * (2 * δ - δ) ^ 3 / δ ^ 3 = 1 := by
            field_simp [hδ.ne']; ring
          rwa [hval] at h
        refine hmid1.congr_of_eventuallyEq_of_mem ?_ (Set.mem_Iic.2 le_rfl)
        filter_upwards [nhdsWithin_le_nhds (Ioi_mem_nhds (by linarith : δ < 2 * δ)), self_mem_nhdsWithin] with u hu1 hu2
        exact hmid_val u ⟨le_of_lt (Set.mem_Ioi.1 hu1), Set.mem_Iic.1 hu2⟩
      have hright : HasDerivWithinAt (betaDelta δ) 1 (Ici (2 * δ)) (2 * δ) := by
        have hlin : HasDerivWithinAt (fun u : ℝ => u - (3 / 2) * δ) 1 (Ici (2 * δ)) (2 * δ) :=
          ((hasDerivAt_id (2 * δ)).sub_const ((3 / 2) * δ)).hasDerivWithinAt
        exact hlin.congr hge_val (hge_val (2 * δ) (Set.mem_Ici.2 le_rfl))
      have hunion : HasDerivWithinAt (betaDelta δ) 1 (Iic (2 * δ) ∪ Ici (2 * δ)) (2 * δ) :=
        hleft.union hright
      rw [Iic_union_Ici, hasDerivWithinAt_univ] at hunion
      have hnot : ¬ (2 * δ ≤ δ) := by linarith
      have hval : betaDeltaDeriv δ (2 * δ) = 1 := by
        simp only [betaDeltaDeriv, hnot, ↓reduceIte, le_rfl]
        field_simp [hδ.ne']; ring
      rwa [hval]
    · have hev : betaDelta δ =ᶠ[𝓝 t] fun u => u - (3 / 2) * δ := by
        filter_upwards [Ioi_mem_nhds hgt2] with u hu
        exact hge_val u (le_of_lt (Set.mem_Ioi.1 hu))
      have hnot1 : ¬ (t ≤ δ) := not_le.2 hgt
      have hnot2 : ¬ (t ≤ 2 * δ) := not_le.2 hgt2
      simpa [betaDeltaDeriv, hnot1, hnot2] using
        ((hasDerivAt_id t).sub_const ((3 / 2) * δ)).congr_of_eventuallyEq hev

lemma hasDerivAt_betaDeltaDeriv {δ : ℝ} (hδ : 0 < δ) (t : ℝ) :
    HasDerivAt (betaDeltaDeriv δ) (betaDeltaDeriv2 δ t) t := by
  have hmid_deriv : ∀ s : ℝ, HasDerivAt
      (fun u : ℝ => 3 * (u - δ) ^ 2 / δ ^ 2 - 2 * (u - δ) ^ 3 / δ ^ 3)
      (6 * (s - δ) / δ ^ 2 - 6 * (s - δ) ^ 2 / δ ^ 3) s := fun s => by
    have h1 : HasDerivAt (fun u : ℝ => u - δ) 1 s := (hasDerivAt_id s).sub_const δ
    have h2 : HasDerivAt (fun u : ℝ => 3 * (u - δ) ^ 2 / δ ^ 2) (6 * (s - δ) / δ ^ 2) s := by
      have := (((h1.pow 2).const_mul 3).div_const (δ ^ 2))
      convert this using 1; ring
    have h3 : HasDerivAt (fun u : ℝ => 2 * (u - δ) ^ 3 / δ ^ 3) (6 * (s - δ) ^ 2 / δ ^ 3) s := by
      have := (((h1.pow 3).const_mul 2).div_const (δ ^ 3))
      convert this using 1; ring
    exact h2.sub h3
  have hmid_val : ∀ u ∈ Icc δ (2 * δ),
      betaDeltaDeriv δ u = 3 * (u - δ) ^ 2 / δ ^ 2 - 2 * (u - δ) ^ 3 / δ ^ 3 := by
    intro u hu
    by_cases h1 : u ≤ δ
    · have hu_eq : u = δ := le_antisymm h1 hu.1
      subst hu_eq; simp [betaDeltaDeriv]
    · simp [betaDeltaDeriv, h1, hu.2]
  have hge_val : ∀ u ∈ Ici (2 * δ), betaDeltaDeriv δ u = 1 := by
    intro u hu
    by_cases h2 : u ≤ 2 * δ
    · have hu_eq : u = 2 * δ := le_antisymm h2 hu
      subst hu_eq
      have hnot : ¬ (2 * δ ≤ δ) := by linarith
      simp only [betaDeltaDeriv, hnot, ↓reduceIte, le_rfl]
      field_simp [hδ.ne']; ring
    · have hnot : ¬ (u ≤ δ) := by linarith [hu]
      simp [betaDeltaDeriv, hnot, h2]
  rcases lt_trichotomy t δ with hlt | heq_t | hgt
  · have hev : betaDeltaDeriv δ =ᶠ[𝓝 t] fun _ => (0 : ℝ) := by
      filter_upwards [Iio_mem_nhds hlt] with u hu
      simp [betaDeltaDeriv, le_of_lt (Set.mem_Iio.1 hu)]
    simpa [betaDeltaDeriv2, hlt.le] using (hasDerivAt_const t (0 : ℝ)).congr_of_eventuallyEq hev
  · rw [heq_t]
    have hleft : HasDerivWithinAt (betaDeltaDeriv δ) 0 (Iic δ) δ := by
      refine (hasDerivWithinAt_const δ (Iic δ) (0 : ℝ)).congr (fun u hu => ?_) (by simp [betaDeltaDeriv])
      simp [betaDeltaDeriv, Set.mem_Iic.1 hu]
    have hright : HasDerivWithinAt (betaDeltaDeriv δ) 0 (Ici δ) δ := by
      have hmid0 : HasDerivWithinAt (fun u : ℝ => 3 * (u - δ) ^ 2 / δ ^ 2 - 2 * (u - δ) ^ 3 / δ ^ 3) 0
          (Ici δ) δ := by
        simpa using (hmid_deriv δ).hasDerivWithinAt (s := Ici δ)
      refine hmid0.congr_of_eventuallyEq_of_mem ?_ (Set.mem_Ici.2 le_rfl)
      filter_upwards [nhdsWithin_le_nhds (Iio_mem_nhds (by linarith : δ < 2 * δ)),
        self_mem_nhdsWithin] with u hu2 hu1
      exact hmid_val u ⟨Set.mem_Ici.1 hu1, le_of_lt (Set.mem_Iio.1 hu2)⟩
    have hunion := hleft.union hright
    rw [Iic_union_Ici, hasDerivWithinAt_univ] at hunion
    simpa [betaDeltaDeriv2] using hunion
  · rcases lt_trichotomy t (2 * δ) with hlt2 | heq_t2 | hgt2
    · have hev : betaDeltaDeriv δ =ᶠ[𝓝 t] fun u => 3 * (u - δ) ^ 2 / δ ^ 2 - 2 * (u - δ) ^ 3 / δ ^ 3 := by
        filter_upwards [Ioo_mem_nhds hgt hlt2] with u hu
        exact hmid_val u ⟨(Set.mem_Ioo.1 hu).1.le, (Set.mem_Ioo.1 hu).2.le⟩
      have hnot : ¬ (t ≤ δ) := not_le.2 hgt
      simpa [betaDeltaDeriv2, hnot, hlt2.le] using (hmid_deriv t).congr_of_eventuallyEq hev
    · rw [heq_t2]
      have hleft : HasDerivWithinAt (betaDeltaDeriv δ) 0 (Iic (2 * δ)) (2 * δ) := by
        have hmid0 : HasDerivWithinAt (fun u : ℝ => 3 * (u - δ) ^ 2 / δ ^ 2 - 2 * (u - δ) ^ 3 / δ ^ 3) 0
            (Iic (2 * δ)) (2 * δ) := by
          have h := (hmid_deriv (2 * δ)).hasDerivWithinAt (s := Iic (2 * δ))
          have hval : 6 * (2 * δ - δ) / δ ^ 2 - 6 * (2 * δ - δ) ^ 2 / δ ^ 3 = 0 := by
            field_simp [hδ.ne']; ring
          rwa [hval] at h
        refine hmid0.congr_of_eventuallyEq_of_mem ?_ (Set.mem_Iic.2 le_rfl)
        filter_upwards [nhdsWithin_le_nhds (Ioi_mem_nhds (by linarith : δ < 2 * δ)), self_mem_nhdsWithin] with u hu1 hu2
        exact hmid_val u ⟨le_of_lt (Set.mem_Ioi.1 hu1), Set.mem_Iic.1 hu2⟩
      have hright : HasDerivWithinAt (betaDeltaDeriv δ) 0 (Ici (2 * δ)) (2 * δ) :=
        (hasDerivWithinAt_const (2 * δ) (Ici (2 * δ)) (1 : ℝ)).congr hge_val
          (hge_val (2 * δ) (Set.mem_Ici.2 le_rfl))
      have hunion := hleft.union hright
      rw [Iic_union_Ici, hasDerivWithinAt_univ] at hunion
      have hnot : ¬ (2 * δ ≤ δ) := by linarith
      have hval : betaDeltaDeriv2 δ (2 * δ) = 0 := by
        simp only [betaDeltaDeriv2, hnot, ↓reduceIte, le_rfl]
        field_simp [hδ.ne']; ring
      rwa [hval]
    · have hev : betaDeltaDeriv δ =ᶠ[𝓝 t] fun _ => (1 : ℝ) := by
        filter_upwards [Ioi_mem_nhds hgt2] with u hu
        exact hge_val u (le_of_lt (Set.mem_Ioi.1 hu))
      have hnot1 : ¬ (t ≤ δ) := not_le.2 hgt
      have hnot2 : ¬ (t ≤ 2 * δ) := not_le.2 hgt2
      simpa [betaDeltaDeriv2, hnot1, hnot2] using (hasDerivAt_const t (1 : ℝ)).congr_of_eventuallyEq hev

lemma continuous_betaDeltaDeriv2 {δ : ℝ} (hδ : 0 < δ) : Continuous (betaDeltaDeriv2 δ) := by
  have heq : betaDeltaDeriv2 δ = fun t =>
      6 * max (min (t - δ) δ) 0 / δ ^ 2 - 6 * (max (min (t - δ) δ) 0) ^ 2 / δ ^ 3 := by
    ext t
    unfold betaDeltaDeriv2
    by_cases h1 : t ≤ δ
    · have hm : max (min (t - δ) δ) 0 = 0 := by
        rw [max_eq_right]; exact (min_le_left _ _).trans (by linarith)
      rw [hm]; simp [h1]
    · push Not at h1
      by_cases h2 : t ≤ 2 * δ
      · have hm : max (min (t - δ) δ) 0 = t - δ := by
          rw [min_eq_left (by linarith), max_eq_left (by linarith)]
        simp [not_le.2 h1, h2, hm]
      · push Not at h2
        have hm : max (min (t - δ) δ) 0 = δ := by
          rw [min_eq_right (by linarith), max_eq_left hδ.le]
        simp only [not_le.2 h1, not_le.2 h2, ↓reduceIte, hm]
        field_simp [hδ.ne']; ring
  rw [heq]
  fun_prop

lemma contDiff_betaDelta {δ : ℝ} (hδ : 0 < δ) : ContDiff ℝ 2 (betaDelta δ) := by
  have hd1 : deriv (betaDelta δ) = betaDeltaDeriv δ := funext fun t => (hasDerivAt_betaDelta hδ t).deriv
  have hd2 : deriv (betaDeltaDeriv δ) = betaDeltaDeriv2 δ := funext fun t => (hasDerivAt_betaDeltaDeriv hδ t).deriv
  rw [show (2 : WithTop ℕ∞) = (1 : ℕ) + 1 by rfl, contDiff_succ_iff_deriv]
  refine ⟨fun t => (hasDerivAt_betaDelta hδ t).differentiableAt, by simp, ?_⟩
  rw [hd1, show ((1 : ℕ) : WithTop ℕ∞) = (0 : ℕ) + 1 by rfl, contDiff_succ_iff_deriv]
  refine ⟨fun t => (hasDerivAt_betaDeltaDeriv hδ t).differentiableAt, by simp, ?_⟩
  rw [hd2, Nat.cast_zero, contDiff_zero]
  exact continuous_betaDeltaDeriv2 hδ

lemma betaDelta_nonneg {δ t : ℝ} (hδ : 0 < δ) : 0 ≤ betaDelta δ t := by
  unfold betaDelta
  split_ifs with h1 h2
  · exact le_rfl
  · push Not at h1
    have hs : 0 ≤ t - δ := by linarith
    have hsle : t - δ ≤ δ := by linarith
    have hfac : (t - δ) ^ 3 / δ ^ 2 - (t - δ) ^ 4 / (2 * δ ^ 3) =
        (t - δ) ^ 3 * (2 * δ - (t - δ)) / (2 * δ ^ 3) := by
      field_simp [hδ.ne']
    rw [hfac]
    exact div_nonneg (mul_nonneg (pow_nonneg hs 3) (by linarith)) (by positivity)
  · push Not at h1 h2; linarith

lemma betaDelta_le_max {δ t : ℝ} (hδ : 0 < δ) : betaDelta δ t ≤ max t 0 := by
  unfold betaDelta
  split_ifs with h1 h2
  · exact le_max_right _ _
  · push Not at h1
    have hs : 0 ≤ t - δ := by linarith
    have hsle : t - δ ≤ δ := by linarith
    have hpow : (t - δ) ^ 3 / δ ^ 2 ≤ t - δ := by
      rw [div_le_iff₀ (sq_pos_of_pos hδ)]
      have hsq : (t - δ) ^ 2 ≤ δ ^ 2 := by nlinarith
      nlinarith
    have h4 : 0 ≤ (t - δ) ^ 4 / (2 * δ ^ 3) := div_nonneg (pow_nonneg hs 4) (by positivity)
    exact (by linarith : (t - δ) ^ 3 / δ ^ 2 - (t - δ) ^ 4 / (2 * δ ^ 3) ≤ t).trans (le_max_left _ _)
  · push Not at h1 h2
    exact (by linarith : t - (3 / 2) * δ ≤ t).trans (le_max_left _ _)

lemma sub_three_halves_le_betaDelta {δ t : ℝ} (hδ : 0 < δ) :
    t - (3 / 2) * δ ≤ betaDelta δ t := by
  unfold betaDelta
  split_ifs with h1 h2
  · linarith
  · push Not at h1
    let u : ℝ := (t - δ) / δ
    have hu0 : 0 ≤ u := div_nonneg (by linarith) hδ.le
    have hu1 : u ≤ 1 := (div_le_one hδ).2 (by linarith)
    have hdiff : (t - δ) ^ 3 / δ ^ 2 - (t - δ) ^ 4 / (2 * δ ^ 3) - (t - (3 / 2) * δ) =
        (δ / 2) * (1 - u) ^ 3 * (1 + u) := by
      dsimp only [u]; field_simp [hδ.ne']; ring
    have hnn : 0 ≤ (δ / 2) * (1 - u) ^ 3 * (1 + u) :=
      mul_nonneg (mul_nonneg (by positivity) (pow_nonneg (by linarith) 3)) (by linarith)
    linarith
  · exact le_rfl

lemma betaDeltaDeriv_bounds {δ t : ℝ} (hδ : 0 < δ) :
    0 ≤ betaDeltaDeriv δ t ∧ betaDeltaDeriv δ t ≤ 1 := by
  unfold betaDeltaDeriv
  split_ifs with h1 h2
  · exact ⟨le_rfl, zero_le_one⟩
  · push Not at h1
    let u : ℝ := (t - δ) / δ
    have hu0 : 0 ≤ u := div_nonneg (by linarith) hδ.le
    have hu1 : u ≤ 1 := (div_le_one hδ).2 (by linarith)
    have hval : 3 * (t - δ) ^ 2 / δ ^ 2 - 2 * (t - δ) ^ 3 / δ ^ 3 = u ^ 2 * (3 - 2 * u) := by
      dsimp only [u]; field_simp [hδ.ne']
    have h1sub : 1 - (3 * (t - δ) ^ 2 / δ ^ 2 - 2 * (t - δ) ^ 3 / δ ^ 3) =
        (1 - u) ^ 2 * (1 + 2 * u) := by
      dsimp only [u]; field_simp [hδ.ne']; ring
    rw [hval]
    refine ⟨mul_nonneg (sq_nonneg u) (by linarith), ?_⟩
    have hnn : 0 ≤ (1 - u) ^ 2 * (1 + 2 * u) := mul_nonneg (sq_nonneg _) (by linarith)
    linarith
  · exact ⟨zero_le_one, le_rfl⟩

lemma betaDeltaDeriv2_nonneg {δ t : ℝ} (hδ : 0 < δ) : 0 ≤ betaDeltaDeriv2 δ t := by
  unfold betaDeltaDeriv2
  split_ifs with h1 h2
  · exact le_rfl
  · push Not at h1
    have hfac : 6 * (t - δ) / δ ^ 2 - 6 * (t - δ) ^ 2 / δ ^ 3 =
        6 * (t - δ) * (2 * δ - t) / δ ^ 3 := by
      field_simp [hδ.ne']; ring
    rw [hfac]
    exact div_nonneg (mul_nonneg (mul_nonneg (by norm_num) (by linarith)) (by linarith)) (by positivity)
  · exact le_rfl

lemma betaDelta_helmholtz_ge {δ t : ℝ} (hδ : 0 < δ) :
    -2 * δ ≤ betaDelta δ t - betaDeltaDeriv δ t * t := by
  by_cases h1 : t ≤ δ
  · simp [betaDelta, betaDeltaDeriv, h1]; linarith
  · push Not at h1
    by_cases h2 : t ≤ 2 * δ
    · have hbn := betaDelta_nonneg (t := t) hδ
      have hbd := (betaDeltaDeriv_bounds (t := t) hδ).2
      have hbd0 := (betaDeltaDeriv_bounds (t := t) hδ).1
      nlinarith
    · push Not at h2
      have hnot1 : ¬ (t ≤ δ) := not_le.2 h1
      have hnot2 : ¬ (t ≤ 2 * δ) := not_le.2 h2
      simp only [betaDelta, betaDeltaDeriv, hnot1, hnot2, ↓reduceIte]
      linarith

/-- Chain rule for the Laplacian of a composition `g ∘ F`. -/
lemma laplacian_comp {d : ℕ} {g : ℝ → ℝ} {F : Space d → ℝ}
    (hg : ContDiff ℝ 2 g) (hF : ContDiff ℝ 2 F) (x : Space d) :
    Δ (g ∘ F) x = deriv (deriv g) (F x) *
        (∑ i : Fin d, (fderiv ℝ F x (EuclideanSpace.basisFun (Fin d) ℝ i)) ^ 2) +
      deriv g (F x) * Δ F x := by
  let e := EuclideanSpace.basisFun (Fin d) ℝ
  have hgF : ContDiff ℝ 2 (g ∘ F) := hg.comp hF
  rw [laplacian_eq_sum_partialDeriv hgF x, laplacian_eq_sum_partialDeriv hF x,
    Finset.mul_sum, Finset.mul_sum, ← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl fun i _ => ?_
  have hfd_comp : ∀ w : Space d, fderiv ℝ (g ∘ F) w (e i) = deriv g (F w) * fderiv ℝ F w (e i) := by
    intro w
    have h1 := ((hg.differentiable (by norm_num) (F w)).hasDerivAt.comp_hasFDerivAt w
      (hF.differentiable (by norm_num) w).hasFDerivAt)
    rw [h1.fderiv]; simp [smul_eq_mul]
  have heq : (fun w => fderiv ℝ (g ∘ F) w (e i)) = fun w => deriv g (F w) * fderiv ℝ F w (e i) :=
    funext hfd_comp
  rw [heq]
  have hdg_C1 : ContDiff ℝ 1 (deriv g) :=
    ((contDiff_succ_iff_deriv (n := (1 : ℕ))).1 hg).2.2
  have h1 : HasFDerivAt (fun w => deriv g (F w))
      (deriv (deriv g) (F x) • fderiv ℝ F x) x :=
    (hdg_C1.differentiable one_ne_zero (F x)).hasDerivAt.comp_hasFDerivAt x
      (hF.differentiable (by norm_num) x).hasFDerivAt
  have hFi_C1 : ContDiff ℝ 1 (fun w => fderiv ℝ F w (e i)) :=
    (ContinuousLinearMap.apply ℝ ℝ (e i)).contDiff.comp (hF.fderiv_right (by norm_num))
  have h2 : HasFDerivAt (fun w => fderiv ℝ F w (e i))
      (fderiv ℝ (fun w => fderiv ℝ F w (e i)) x) x :=
    (hFi_C1.differentiable one_ne_zero x).hasFDerivAt
  have hmul : HasFDerivAt (fun w => deriv g (F w) * fderiv ℝ F w (e i))
      (deriv g (F x) • fderiv ℝ (fun w => fderiv ℝ F w (e i)) x +
        (fderiv ℝ F x) (e i) • deriv (deriv g) (F x) • fderiv ℝ F x) x :=
    h1.mul h2
  rw [hmul.fderiv]
  simp only [add_apply, smul_apply, smul_eq_mul]
  ring

/-- Constant in the pointwise-by-`L²` bound on nodal domains of global Helmholtz solutions. -/
noncomputable def pointwiseL2Const (d : ℕ) : ℝ :=
  (8 / 7 : ℝ) / Real.sqrt (volume.real (Metric.ball (0 : Space d) (1 / 2)))

lemma pointwiseL2Const_pos (d : ℕ) : 0 < pointwiseL2Const d := by
  unfold pointwiseL2Const
  have hpos : 0 < volume.real (Metric.ball (0 : Space d) (1 / 2)) :=
    ENNReal.toReal_pos (Metric.measure_ball_pos volume 0 (by norm_num)).ne'
      measure_ball_lt_top.ne
  positivity

/-- Positive-sign case of the pointwise-by-`L²` bound on a Helmholtz nodal domain. -/
private lemma pointwise_le_l2_of_helmholtz_nodalDomain_pos {d : ℕ} (hd : 3 ≤ d)
    {F : Field d} (hF_C2 : ContDiff ℝ 2 (F : Space d → ℝ))
    (hF_helm : ∀ y : Space d, -(Δ (F : Space d → ℝ)) y = F y)
    {C0 : Set (Space d)} (hC0 : C0 ∈ nodalDomains univ F)
    (hC0_pos : ∀ y ∈ C0, 0 < F y) {x : Space d} (hx : x ∈ C0) :
    F x ≤ pointwiseL2Const d *
      Real.sqrt (∫ y in Metric.ball x (1 / 2), C0.indicator (fun z => (F z) ^ 2) y) := by
  have hd1 : 1 ≤ d := by omega
  have : NeZero d := ⟨by omega⟩
  obtain ⟨hC0_open, hC0_conn, _, _, _⟩ := nodalDomain_props isOpen_univ hC0
  -- Identify `C0` as a connected component of `{z | F z ≠ 0}`.
  obtain ⟨y₀, hy₀, rfl⟩ := hC0
  set U0 : Set (Space d) := {z ∈ (univ : Set (Space d)) | F z ≠ 0}
  set C0 := connectedComponentIn U0 y₀
  have hU0_open : IsOpen U0 := by
    have : U0 = (F : Space d → ℝ) ⁻¹' {(0 : ℝ)}ᶜ := by ext z; simp [U0]
    rw [this]; exact isClosed_singleton.isOpen_compl.preimage F.continuous
  let V : ℝ := volume.real (Metric.ball (0 : Space d) (1 / 2))
  have hV_pos : 0 < V := ENNReal.toReal_pos
    (Metric.measure_ball_pos volume 0 (by norm_num)).ne' measure_ball_lt_top.ne
  have hV_polar : V = volume.toSphere.real (univ : Set (Metric.sphere (0 : Space d) 1)) *
      ∫ r in Ioo (0 : ℝ) (1 / 2), r ^ (d - 1) := by
    have h1 : V = ∫ z : Space d, (Metric.ball (0 : Space d) (1 / 2)).indicator (fun _ => (1 : ℝ)) z := by
      rw [integral_indicator measurableSet_ball, setIntegral_const, smul_eq_mul, mul_one]
    rw [h1]
    have hint : Integrable ((Metric.ball (0 : Space d) (1 / 2)).indicator (fun _ => (1 : ℝ))) :=
      (integrableOn_const (by exact measure_ball_lt_top.ne)).integrable_indicator measurableSet_ball
    rw [integral_eq_polar_sphereProbability hd1 hint]
    congr 1
    have heq_r : ∫ r in Ioi (0 : ℝ), r ^ (d - 1) *
          ∫ θ : Metric.sphere (0 : Space d) 1,
            (Metric.ball (0 : Space d) (1 / 2)).indicator (fun _ => (1 : ℝ)) (r • (θ : Space d))
              ∂sphereProbability d =
        ∫ r in Ioi (0 : ℝ), (Ioo (0 : ℝ) (1 / 2)).indicator (fun s => s ^ (d - 1)) r := by
      refine setIntegral_congr_fun measurableSet_Ioi fun r hr => ?_
      have hr_pos : 0 < r := hr
      by_cases hr_lt : r < 1 / 2
      · have hmem : ∀ θ : Metric.sphere (0 : Space d) 1,
            r • (θ : Space d) ∈ Metric.ball (0 : Space d) (1 / 2) := fun θ => by
          rw [Metric.mem_ball, dist_zero_right, norm_smul, Real.norm_eq_abs,
            abs_of_pos hr_pos, mem_sphere_zero_iff_norm.1 θ.2, mul_one]; exact hr_lt
        simp_rw [Set.indicator_of_mem (hmem _), integral_const, smul_eq_mul, mul_one]
        have hprob : (sphereProbability d).real univ = 1 := by simp
        rw [hprob, mul_one, Set.indicator_of_mem (show r ∈ Ioo (0 : ℝ) (1 / 2) from ⟨hr_pos, hr_lt⟩)]
      · have hnot : ∀ θ : Metric.sphere (0 : Space d) 1,
            r • (θ : Space d) ∉ Metric.ball (0 : Space d) (1 / 2) := fun θ => by
          rw [Metric.mem_ball, dist_zero_right, norm_smul, Real.norm_eq_abs,
            abs_of_pos hr_pos, mem_sphere_zero_iff_norm.1 θ.2, mul_one]; exact hr_lt
        simp_rw [Set.indicator_of_notMem (hnot _), integral_zero, mul_zero]
        rw [Set.indicator_of_notMem (fun h => hr_lt h.2)]
    rw [heq_r, setIntegral_indicator measurableSet_Ioo,
      show Ioi (0 : ℝ) ∩ Ioo (0 : ℝ) (1 / 2) = Ioo (0 : ℝ) (1 / 2) by
        ext r; simp only [mem_inter_iff, mem_Ioi, mem_Ioo]; constructor <;> intro h <;> simp_all]
  let I2 : ℝ := ∫ y in Metric.ball x (1 / 2), C0.indicator (fun z => (F z) ^ 2) y
  -- Main inequality for every `δ > 0`.
  have hdelta_ineq : ∀ δ : ℝ, 0 < δ → ((7 / 8 : ℝ) * (F x - (3 / 2) * δ) - δ) * V ≤
      Real.sqrt V * Real.sqrt I2 := by
    intro δ hδ
    let w : Space d → ℝ := fun y => if y ∈ C0 then betaDelta δ (F y) else 0
    -- Claim 1: `w` is `C²` on all of `Space d`, and locally `0` outside `C0`.
    have hw_zero_nhd : ∀ y ∉ C0, w =ᶠ[𝓝 y] fun _ => (0 : ℝ) := by
      intro y hy
      by_cases hFy : F y < δ
      · filter_upwards [isOpen_lt F.continuous continuous_const |>.mem_nhds hFy] with z hz
        dsimp only [w]
        split_ifs with hzC
        · simp [betaDelta, hz.le]
        · rfl
      · push Not at hFy
        have hFy_ne : F y ≠ 0 := by linarith
        have hyU0 : y ∈ U0 := ⟨mem_univ _, hFy_ne⟩
        let D := connectedComponentIn U0 y
        have hD_open : IsOpen D := hU0_open.connectedComponentIn
        have hD_disj : Disjoint D C0 := by
          rw [Set.disjoint_left]
          intro z hzD hzC
          have heq : connectedComponentIn U0 y = C0 :=
            (connectedComponentIn_eq hzD).trans (connectedComponentIn_eq hzC).symm
          exact hy (heq ▸ mem_connectedComponentIn hyU0)
        filter_upwards [hD_open.mem_nhds (mem_connectedComponentIn hyU0)] with z hzD
        have hz_not : z ∉ C0 := Set.disjoint_left.1 hD_disj hzD
        simp [w, hz_not]
    have hw_C2 : ContDiff ℝ 2 w := by
      rw [contDiff_iff_contDiffAt]
      intro y
      by_cases hy : y ∈ C0
      · have hev : w =ᶠ[𝓝 y] (betaDelta δ ∘ F) := by
          filter_upwards [hC0_open.mem_nhds hy] with z hz; simp [w, hz]
        exact ((contDiff_betaDelta hδ).comp hF_C2).contDiffAt.congr_of_eventuallyEq hev
      · exact contDiffAt_const.congr_of_eventuallyEq (hw_zero_nhd y hy)
    -- Claim 2: `Δ w y + w y ≥ -2 * δ` everywhere.
    have hw_sub : ∀ y : Space d, -(2 * δ) ≤ Δ w y + w y := by
      intro y
      by_cases hy : y ∈ C0
      · have hev : w =ᶠ[𝓝 y] (betaDelta δ ∘ F) := by
          filter_upwards [hC0_open.mem_nhds hy] with z hz; simp [w, hz]
        have hlap : Δ w y = Δ (betaDelta δ ∘ F) y := by
          rw [InnerProductSpace.laplacian_eq_iteratedFDeriv_orthonormalBasis _ (EuclideanSpace.basisFun (Fin d) ℝ),
            InnerProductSpace.laplacian_eq_iteratedFDeriv_orthonormalBasis _ (EuclideanSpace.basisFun (Fin d) ℝ)]
          dsimp only; rw [(hev.iteratedFDeriv ℝ 2).eq_of_nhds]
        rw [hlap, laplacian_comp (contDiff_betaDelta hδ) hF_C2 y]
        have hd1 : deriv (betaDelta δ) (F y) = betaDeltaDeriv δ (F y) :=
          (hasDerivAt_betaDelta hδ (F y)).deriv
        have hd2 : deriv (deriv (betaDelta δ)) (F y) = betaDeltaDeriv2 δ (F y) := by
          have : deriv (betaDelta δ) = betaDeltaDeriv δ := funext fun t => (hasDerivAt_betaDelta hδ t).deriv
          rw [this]; exact (hasDerivAt_betaDeltaDeriv hδ (F y)).deriv
        rw [hd1, hd2]
        have hFy_lap : Δ (F : Space d → ℝ) y = -F y := by linarith [hF_helm y]
        rw [hFy_lap]
        have hgrad_nn : 0 ≤ betaDeltaDeriv2 δ (F y) *
            ∑ i : Fin d, (fderiv ℝ (F : Space d → ℝ) y (EuclideanSpace.basisFun (Fin d) ℝ i)) ^ 2 :=
          mul_nonneg (betaDeltaDeriv2_nonneg hδ) (Finset.sum_nonneg fun _ _ => sq_nonneg _)
        have hwy : w y = betaDelta δ (F y) := ite_eq_left hy
        rw [hwy]
        have hge := betaDelta_helmholtz_ge (t := F y) hδ
        linarith
      · have hev := hw_zero_nhd y hy
        have hlap : Δ w y = 0 := by
          rw [InnerProductSpace.laplacian_eq_iteratedFDeriv_orthonormalBasis _ (EuclideanSpace.basisFun (Fin d) ℝ)]
          dsimp only
          rw [(hev.iteratedFDeriv ℝ 2).eq_of_nhds,
            congr_fun (iteratedFDeriv_const_of_ne (𝕜 := ℝ) (E := Space d) (by norm_num : (2 : ℕ) ≠ 0) (0 : ℝ)) y]
          simp
        have hwy : w y = 0 := ite_eq_right hy
        rw [hlap, hwy]; linarith
    -- Claim 3: Wronskian differential inequality on `[0, 1/2]`.
    let M := sphericalAvg w x
    let j := berryRadial d
    obtain ⟨hM1, hM2, hM_c0, hM_c1, _⟩ := sphericalAvg_hasDerivAt hd1 isOpen_univ hw_C2.contDiffOn
      (x := x) (r₀ := 1 / 2) (by norm_num) (subset_univ _)
    obtain ⟨hB_C2, hB_helm⟩ := contDiff_and_helmholtz_berryCovariance hd1 0
    obtain ⟨hj1, hj2, hj_c0, hj_c1, _⟩ := sphericalAvg_hasDerivAt hd1 isOpen_univ hB_C2.contDiffOn
      (x := 0) (r₀ := 1) one_pos (subset_univ _)
    have hM_ode := sphericalAvg_ode_ge hd1 isOpen_univ hw_C2.contDiffOn (x := x) (r₀ := 1 / 2)
      (by norm_num) (subset_univ _) (c := 2 * δ) (fun y _ => hw_sub y)
    have hj_ode := sphericalAvg_ode_eq hd1 isOpen_univ hB_C2.contDiffOn (x := 0) (r₀ := 1) one_pos
      (subset_univ _) (fun y _ => hB_helm y)
    let W : ℝ → ℝ := fun r => r ^ (d - 1) * (deriv M r * j r - M r * deriv j r)
    have hW_deriv : ∀ r ∈ Ioo (0 : ℝ) (1 / 2), ∃ dW : ℝ,
        0 ≤ dW ∧ HasDerivAt (fun s => W s + 2 * δ * s ^ d / (d : ℝ)) dW r := by
      intro r hr
      have hr1 : r ∈ Ioo (0 : ℝ) 1 := ⟨hr.1, lt_trans hr.2 (by norm_num)⟩
      have hM_d : HasDerivAt M (deriv M r) r := by
        have h := hM1 r ⟨by linarith [hr.1], hr.2⟩; rwa [h.deriv]
      have hj_d : HasDerivAt j (deriv j r) r := by
        have h : HasDerivAt j _ r := hj1 r ⟨by linarith [hr1.1], hr1.2⟩; rwa [h.deriv]
      have hM'_d : HasDerivAt (deriv M) (deriv (deriv M) r) r := by
        have hev : deriv M =ᶠ[𝓝 r] fun s =>
            ∫ θ : Metric.sphere (0 : Space d) 1, fderiv ℝ w (x + s • (θ : Space d)) θ ∂sphereProbability d := by
          filter_upwards [isOpen_Ioo.mem_nhds (show r ∈ Ioo (-(1 / 2 : ℝ)) (1 / 2) from ⟨by linarith [hr.1], hr.2⟩)] with s hs
          exact (hM1 s hs).deriv
        have h := (hM2 r ⟨by linarith [hr.1], hr.2⟩).congr_of_eventuallyEq hev
        rwa [h.deriv]
      have hj'_d : HasDerivAt (deriv j) (deriv (deriv j) r) r := by
        have hev : deriv j =ᶠ[𝓝 r] fun s =>
            ∫ θ : Metric.sphere (0 : Space d) 1,
              fderiv ℝ (fun y => berryCovariance y 0) (0 + s • (θ : Space d)) θ ∂sphereProbability d := by
          filter_upwards [isOpen_Ioo.mem_nhds (show r ∈ Ioo (-1 : ℝ) 1 from ⟨by linarith [hr1.1], hr1.2⟩)] with s hs
          exact (hj1 s hs).deriv
        have h := (hj2 r ⟨by linarith [hr1.1], hr1.2⟩).congr_of_eventuallyEq hev
        rwa [h.deriv]
      have hp : HasDerivAt (fun s : ℝ => s ^ (d - 1)) (((d - 1 : ℕ) : ℝ) * r ^ (d - 1 - 1)) r :=
        hasDerivAt_pow (d - 1) r
      let LM' : ℝ := ((d - 1 : ℕ) : ℝ) * r ^ (d - 1 - 1) * deriv M r + r ^ (d - 1) * deriv (deriv M) r
      have hLM : HasDerivAt (fun s : ℝ => s ^ (d - 1) * deriv M s) LM' r := hp.mul hM'_d
      have hLM_ge : -(2 * δ) * r ^ (d - 1) ≤ LM' + r ^ (d - 1) * M r := by
        have hval := hM_ode r hr
        rwa [hLM.deriv] at hval
      have hLj : HasDerivAt (fun s : ℝ => s ^ (d - 1) * deriv j s) (-(r ^ (d - 1) * j r)) r := by
        have h : HasDerivAt (fun s : ℝ => s ^ (d - 1) * deriv j s)
            (((d - 1 : ℕ) : ℝ) * r ^ (d - 1 - 1) * deriv j r + r ^ (d - 1) * deriv (deriv j) r) r :=
          hp.mul hj'_d
        have hval : deriv (fun s => s ^ (d - 1) * deriv j s) r + r ^ (d - 1) * j r = 0 := hj_ode r hr1
        rw [h.deriv] at hval
        have heq : ((d - 1 : ℕ) : ℝ) * r ^ (d - 1 - 1) * deriv j r + r ^ (d - 1) * deriv (deriv j) r =
            -(r ^ (d - 1) * j r) := by linarith
        rwa [heq] at h
      have hW_eq : W = fun s => (s ^ (d - 1) * deriv M s) * j s - M s * (s ^ (d - 1) * deriv j s) := by
        ext s; dsimp [W]; ring
      have hW_d : HasDerivAt W ((LM' + r ^ (d - 1) * M r) * j r) r := by
        rw [hW_eq]
        have hsub_d := (hLM.mul hj_d).sub (hM_d.mul hLj)
        convert hsub_d using 1; ring
      have hprim : HasDerivAt (fun s : ℝ => 2 * δ * s ^ d / (d : ℝ)) (2 * δ * r ^ (d - 1)) r := by
        have hd0 : (d : ℝ) ≠ 0 := Nat.cast_ne_zero.2 (by omega)
        have h := (((hasDerivAt_pow d r).const_mul (2 * δ)).div_const (d : ℝ))
        convert h using 1; field_simp [hd0]
      refine ⟨(LM' + r ^ (d - 1) * M r) * j r + 2 * δ * r ^ (d - 1), ?_, hW_d.add hprim⟩
      have hjb : (7 / 8 : ℝ) ≤ j r ∧ j r ≤ 1 := berryRadial_bounds hd1 ⟨hr.1.le, hr.2.le⟩
      have hrp : 0 ≤ r ^ (d - 1) := pow_nonneg hr.1.le _
      have h1 : -(2 * δ) * r ^ (d - 1) * j r ≤ (LM' + r ^ (d - 1) * M r) * j r :=
        mul_le_mul_of_nonneg_right hLM_ge (by linarith [hjb.1])
      have h2 : 2 * δ * r ^ (d - 1) * j r ≤ 2 * δ * r ^ (d - 1) := by
        nlinarith [mul_nonneg hδ.le hrp, hjb.2]
      linarith
    have hW_cont : ContinuousOn (fun s => W s + 2 * δ * s ^ d / (d : ℝ)) (Ico 0 (1 / 2)) := by
      have hsubM : Ico (0 : ℝ) (1 / 2) ⊆ Ioo (-(1 / 2)) (1 / 2) := fun s hs => ⟨by linarith [hs.1], hs.2⟩
      have hsubJ : Ico (0 : ℝ) (1 / 2) ⊆ Ioo (-1 : ℝ) 1 := fun s hs => ⟨by linarith [hs.1], by linarith [hs.2]⟩
      have hsubMc : Ico (0 : ℝ) (1 / 2) ⊆ Icc (-(1 / 2)) (1 / 2) := fun s hs => ⟨by linarith [hs.1], hs.2.le⟩
      have hsubJc : Ico (0 : ℝ) (1 / 2) ⊆ Icc (-1 : ℝ) 1 := fun s hs => ⟨by linarith [hs.1], by linarith [hs.2]⟩
      have hW_c : ContinuousOn W (Ico 0 (1 / 2)) :=
        (continuousOn_id.pow _).mul
          (((hM_c1.mono hsubM).mul (hj_c0.mono hsubJc)).sub ((hM_c0.mono hsubMc).mul (hj_c1.mono hsubJ)))
      exact hW_c.add (((continuousOn_const.mul (continuousOn_id.pow d)).div_const _))
    have hW_lb : ∀ r ∈ Ioo (0 : ℝ) (1 / 2), -(2 * δ * r ^ d / (d : ℝ)) ≤ W r := by
      intro r hr
      have hle := le_of_continuousOn_Icc_hasDerivAt_nonneg hr.1.le
        (hW_cont.mono (Icc_subset_Ico_right hr.2))
        (fun s hs => hW_deriv s ⟨hs.1, hs.2.trans hr.2⟩)
      have h0 : W 0 + 2 * δ * (0 : ℝ) ^ d / (d : ℝ) = 0 := by
        dsimp [W]
        have hd1' : d - 1 ≠ 0 := by omega
        have hd0' : d ≠ 0 := by omega
        simp [zero_pow hd1', zero_pow hd0']
      linarith
    -- Now bound `(M / j)'(r) ≥ -2 * δ` on `(0, 1/2)`.
    have hj_pos : ∀ r ∈ Icc (0 : ℝ) (1 / 2), (7 / 8 : ℝ) ≤ j r := fun r hr =>
      (berryRadial_bounds hd1 hr).1
    have hdiv_deriv : ∀ r ∈ Ioo (0 : ℝ) (1 / 2), ∃ dQ : ℝ,
        0 ≤ dQ ∧ HasDerivAt (fun s => M s / j s + 2 * δ * s) dQ r := by
      intro r hr
      have hr1 : r ∈ Ioo (-1 : ℝ) 1 := ⟨by linarith [hr.1], by linarith [hr.2]⟩
      have hM_d : HasDerivAt M (deriv M r) r := by
        have h := hM1 r ⟨by linarith [hr.1], hr.2⟩; rwa [h.deriv]
      have hj_d : HasDerivAt j (deriv j r) r := by
        have h : HasDerivAt j _ r := hj1 r hr1; rwa [h.deriv]
      have hjr_ge : (7 / 8 : ℝ) ≤ j r := hj_pos r ⟨hr.1.le, hr.2.le⟩
      have hjr_pos : 0 < j r := by linarith
      have hdiv := hM_d.div hj_d hjr_pos.ne'
      have hlin : HasDerivAt (fun s : ℝ => 2 * δ * s) (2 * δ) r := by
        simpa using (hasDerivAt_id r).const_mul (2 * δ)
      refine ⟨(deriv M r * j r - M r * deriv j r) / j r ^ 2 + 2 * δ, ?_, hdiv.add hlin⟩
      have hW_r := hW_lb r hr
      dsimp only [W] at hW_r
      have hr_pow : r ^ d = r ^ (d - 1) * r := by
        conv_lhs => rw [show d = (d - 1) + 1 by omega, pow_succ]
      rw [hr_pow] at hW_r
      have hrp_pos : 0 < r ^ (d - 1) := pow_pos hr.1 _
      have hnum : -(2 * δ * r / (d : ℝ)) ≤ deriv M r * j r - M r * deriv j r := by
        have heq_l : -(2 * δ * r / (d : ℝ)) * r ^ (d - 1) =
            -(2 * δ * (r ^ (d - 1) * r) / (d : ℝ)) := by ring
        have h1 : -(2 * δ * r / (d : ℝ)) * r ^ (d - 1) ≤
            (deriv M r * j r - M r * deriv j r) * r ^ (d - 1) := by
          rw [heq_l]; linarith
        exact le_of_mul_le_mul_right h1 hrp_pos
      have hd_ge3 : (3 : ℝ) ≤ (d : ℝ) := by exact_mod_cast hd
      have hcoeff : 2 * δ * r / (d : ℝ) ≤ 2 * δ * j r ^ 2 := by
        have hj2 : (49 / 64 : ℝ) ≤ j r ^ 2 := by nlinarith
        have hr_le : r ≤ 1 / 2 := hr.2.le
        have hdiv_le : 2 * δ * r / (d : ℝ) ≤ 2 * δ * (1 / 2) / 3 := by
          have hnum_le : 2 * δ * r ≤ 2 * δ * (1 / 2) := by nlinarith
          exact (div_le_div_of_nonneg_right hnum_le (by linarith)).trans
            (div_le_div_of_nonneg_left (by positivity) (by norm_num) hd_ge3)
        nlinarith
      have hdiv_lb : -(2 * δ) ≤ (deriv M r * j r - M r * deriv j r) / j r ^ 2 := by
        rw [le_div_iff₀ (sq_pos_of_pos hjr_pos)]
        linarith
      linarith
    have hdiv_cont : ContinuousOn (fun s => M s / j s + 2 * δ * s) (Icc 0 (1 / 2)) :=
      ((hM_c0.mono (Icc_subset_Icc (by norm_num) le_rfl)).div
        (hj_c0.mono (Icc_subset_Icc (by norm_num) (by norm_num)))
        (fun r hr => by
          have hpos : (7 / 8 : ℝ) ≤ j r := hj_pos r hr
          change j r ≠ 0; linarith)).add (continuousOn_const.mul continuousOn_id)
    have hM_lb : ∀ r ∈ Ioo (0 : ℝ) (1 / 2), (7 / 8 : ℝ) * w x - δ ≤ M r := by
      intro r hr
      have hle := le_of_continuousOn_Icc_hasDerivAt_nonneg hr.1.le
        (hdiv_cont.mono (Icc_subset_Icc_right hr.2.le))
        (fun s hs => hdiv_deriv s ⟨hs.1, lt_trans hs.2 hr.2⟩)
      have h0 : M 0 / j 0 + 2 * δ * 0 = w x := by
        rw [show M 0 = w x from sphericalAvg_zero hd1 w x,
          show j 0 = 1 from berryRadial_zero hd1]; ring
      rw [h0] at hle
      have hjb : (7 / 8 : ℝ) ≤ j r ∧ j r ≤ 1 := berryRadial_bounds hd1 ⟨hr.1.le, hr.2.le⟩
      have hwx_nn : 0 ≤ w x := by
        dsimp only [w]; split_ifs
        exact betaDelta_nonneg hδ
      have hM_ge : j r * (w x - 2 * δ * r) ≤ M r := by
        have h1 : w x - 2 * δ * r ≤ M r / j r := by linarith
        have := (le_div_iff₀ (by linarith [hjb.1] : 0 < j r)).1 h1
        linarith
      have h1 : (7 / 8 : ℝ) * w x ≤ j r * w x := by nlinarith [hjb.1, hwx_nn]
      have h2 : j r * (2 * δ * r) ≤ δ := by
        have h2r : 2 * δ * r ≤ δ := by nlinarith [hr.2]
        nlinarith [hjb.2, hδ.le, hr.1.le]
      linarith
    -- Polar integrate `M(r)` over `B(x, 1/2)`.
    have hball_lb : ((7 / 8 : ℝ) * w x - δ) * V ≤ ∫ y in Metric.ball x (1 / 2), w y := by
      have hshift : ∫ y in Metric.ball x (1 / 2), w y =
          ∫ z : Space d, (Metric.ball (0 : Space d) (1 / 2)).indicator (fun z => w (x + z)) z := by
        rw [← integral_indicator measurableSet_ball,
          ← integral_add_left_eq_self ((Metric.ball x (1 / 2)).indicator w) x]
        congr 1; ext z
        by_cases hz : z ∈ Metric.ball (0 : Space d) (1 / 2)
        · have hxz : x + z ∈ Metric.ball x (1 / 2) := by
            rw [Metric.mem_ball, dist_eq_norm, add_sub_cancel_left]
            simpa [Metric.mem_ball, dist_zero_right] using hz
          rw [Set.indicator_of_mem hxz, Set.indicator_of_mem hz]
        · have hxz : x + z ∉ Metric.ball x (1 / 2) := by
            intro h; apply hz
            rw [Metric.mem_ball, dist_eq_norm, add_sub_cancel_left] at h
            simpa [Metric.mem_ball, dist_zero_right] using h
          rw [Set.indicator_of_notMem hxz, Set.indicator_of_notMem hz]
      rw [hshift]
      have hint_w : Integrable ((Metric.ball (0 : Space d) (1 / 2)).indicator (fun z => w (x + z))) :=
        (((hw_C2.continuous.comp (continuous_const.add continuous_id)).continuousOn.integrableOn_compact
          (isCompact_closedBall 0 (1 / 2))).mono_set Metric.ball_subset_closedBall).integrable_indicator
            measurableSet_ball
      rw [integral_eq_polar_sphereProbability hd1 hint_w]
      have hpolar_M : ∫ r in Ioi (0 : ℝ), r ^ (d - 1) *
            ∫ θ : Metric.sphere (0 : Space d) 1,
              (Metric.ball (0 : Space d) (1 / 2)).indicator (fun z => w (x + z)) (r • (θ : Space d))
                ∂sphereProbability d =
          ∫ r in Ioo (0 : ℝ) (1 / 2), r ^ (d - 1) * M r := by
        have heq_r : ∫ r in Ioi (0 : ℝ), r ^ (d - 1) *
              ∫ θ : Metric.sphere (0 : Space d) 1,
                (Metric.ball (0 : Space d) (1 / 2)).indicator (fun z => w (x + z)) (r • (θ : Space d))
                  ∂sphereProbability d =
            ∫ r in Ioi (0 : ℝ), (Ioo (0 : ℝ) (1 / 2)).indicator (fun s => s ^ (d - 1) * M s) r := by
          refine setIntegral_congr_fun measurableSet_Ioi fun r hr => ?_
          have hr_pos : 0 < r := hr
          by_cases hr_lt : r < 1 / 2
          · have hmem : ∀ θ : Metric.sphere (0 : Space d) 1,
                r • (θ : Space d) ∈ Metric.ball (0 : Space d) (1 / 2) := fun θ => by
              rw [Metric.mem_ball, dist_zero_right, norm_smul, Real.norm_eq_abs,
                abs_of_pos hr_pos, mem_sphere_zero_iff_norm.1 θ.2, mul_one]; exact hr_lt
            simp_rw [Set.indicator_of_mem (hmem _)]
            rw [Set.indicator_of_mem (show r ∈ Ioo (0 : ℝ) (1 / 2) from ⟨hr_pos, hr_lt⟩)]; rfl
          · have hnot : ∀ θ : Metric.sphere (0 : Space d) 1,
                r • (θ : Space d) ∉ Metric.ball (0 : Space d) (1 / 2) := fun θ => by
              rw [Metric.mem_ball, dist_zero_right, norm_smul, Real.norm_eq_abs,
                abs_of_pos hr_pos, mem_sphere_zero_iff_norm.1 θ.2, mul_one]; exact hr_lt
            simp_rw [Set.indicator_of_notMem (hnot _), integral_zero, mul_zero]
            rw [Set.indicator_of_notMem (fun h => hr_lt h.2)]
        rw [heq_r, setIntegral_indicator measurableSet_Ioo,
          show Ioi (0 : ℝ) ∩ Ioo (0 : ℝ) (1 / 2) = Ioo (0 : ℝ) (1 / 2) by
            ext r; simp only [mem_inter_iff, mem_Ioi, mem_Ioo]; constructor <;> intro h <;> simp_all]
      rw [hpolar_M, hV_polar]
      have hsp_nn : 0 ≤ volume.toSphere.real (univ : Set (Metric.sphere (0 : Space d) 1)) :=
        ENNReal.toReal_nonneg
      have hmono : ((7 / 8 : ℝ) * w x - δ) * ∫ r in Ioo (0 : ℝ) (1 / 2), r ^ (d - 1) ≤
          ∫ r in Ioo (0 : ℝ) (1 / 2), r ^ (d - 1) * M r := by
        rw [← integral_const_mul]
        have hint1 : IntegrableOn (fun r : ℝ => ((7 / 8 : ℝ) * w x - δ) * r ^ (d - 1))
            (Ioo 0 (1 / 2)) volume :=
          ((continuous_const.mul (continuous_pow (d - 1))).continuousOn.integrableOn_compact
            isCompact_Icc).mono_set Ioo_subset_Icc_self
        have hint2 : IntegrableOn (fun r : ℝ => r ^ (d - 1) * M r) (Ioo 0 (1 / 2)) volume :=
          (((continuous_pow (d - 1)).continuousOn.mul
            (hM_c0.mono (Icc_subset_Icc (by norm_num) le_rfl))).integrableOn_compact
            isCompact_Icc).mono_set Ioo_subset_Icc_self
        refine setIntegral_mono_on hint1 hint2 measurableSet_Ioo fun r hr => ?_
        have hrp : 0 ≤ r ^ (d - 1) := pow_nonneg hr.1.le _
        have hMr := hM_lb r hr
        nlinarith
      nlinarith
    -- Upper bound `∫_{B(x,1/2)} w ≤ √V * √I2` by Cauchy–Schwarz.
    have hball_ub : ∫ y in Metric.ball x (1 / 2), w y ≤ Real.sqrt V * Real.sqrt I2 := by
      have hw_le_ind : ∀ y : Space d, w y ≤ C0.indicator (fun z => F z) y := fun y => by
        dsimp only [w]
        by_cases hy : y ∈ C0
        · rw [ite_eq_left hy, Set.indicator_of_mem hy]
          have hpos := hC0_pos y hy
          exact (betaDelta_le_max hδ).trans (by rw [max_eq_left hpos.le])
        · rw [ite_eq_right hy, Set.indicator_of_notMem hy]
      have hw_int : IntegrableOn w (Metric.ball x (1 / 2)) volume :=
        (hw_C2.continuous.continuousOn.integrableOn_compact (isCompact_closedBall x (1 / 2))).mono_set
          Metric.ball_subset_closedBall
      have hind_int : IntegrableOn (C0.indicator (fun z => F z)) (Metric.ball x (1 / 2)) volume :=
        ((F.continuous.continuousOn.integrableOn_compact (isCompact_closedBall x (1 / 2))).mono_set
          Metric.ball_subset_closedBall).indicator hC0_open.measurableSet
      have hind2_int : IntegrableOn (fun y => (C0.indicator (fun z => F z) y) ^ 2)
          (Metric.ball x (1 / 2)) volume := by
        have heq : (fun y => (C0.indicator (fun z => F z) y) ^ 2) = C0.indicator (fun z => (F z) ^ 2) := by
          ext y; by_cases hy : y ∈ C0 <;> simp [hy]
        rw [heq]
        exact (((F.continuous.pow 2).continuousOn.integrableOn_compact
          (isCompact_closedBall x (1 / 2))).mono_set Metric.ball_subset_closedBall).indicator
            hC0_open.measurableSet
      have h1_int : IntegrableOn (fun _ : Space d => (1 : ℝ) ^ 2) (Metric.ball x (1 / 2)) volume :=
        integrableOn_const (by exact measure_ball_lt_top.ne)
      have hind_mul : Integrable (fun y : Space d => (1 : ℝ) * C0.indicator (fun z => F z) y)
          (volume.restrict (Metric.ball x (1 / 2))) :=
        hind_int.congr (ae_of_all _ fun y => (one_mul _).symm)
      have hcs := abs_integral_mul_le_sqrt_mul_sqrt (μ := volume.restrict (Metric.ball x (1 / 2)))
        h1_int hind2_int hind_mul
      have hV_x : ∫ _ in Metric.ball x (1 / 2), (1 : ℝ) ^ 2 = V := by
        rw [setIntegral_const, smul_eq_mul, one_pow, mul_one]
        change volume.real (Metric.ball x (1 / 2)) = volume.real (Metric.ball (0 : Space d) (1 / 2))
        simp only [Measure.real, Measure.addHaar_ball_center]
      have hI2_eq : ∫ y in Metric.ball x (1 / 2), (C0.indicator (fun z => F z) y) ^ 2 = I2 := by
        refine setIntegral_congr_fun measurableSet_ball fun y _ => ?_
        by_cases hy : y ∈ C0 <;> simp [hy]
      rw [hV_x, hI2_eq] at hcs
      have hmono : ∫ y in Metric.ball x (1 / 2), w y ≤
          ∫ y in Metric.ball x (1 / 2), (1 : ℝ) * C0.indicator (fun z => F z) y := by
        refine setIntegral_mono_on hw_int hind_mul measurableSet_ball fun y _ => ?_
        simpa using hw_le_ind y
      exact hmono.trans ((le_abs_self _).trans hcs)
    have hwx_lb : F x - (3 / 2) * δ ≤ w x := by
      dsimp only [w]; rw [ite_eq_left hx]; exact sub_three_halves_le_betaDelta hδ
    have h1 : ((7 / 8 : ℝ) * (F x - (3 / 2) * δ) - δ) * V ≤ ((7 / 8 : ℝ) * w x - δ) * V := by
      nlinarith
    exact h1.trans (hball_lb.trans hball_ub)
  -- Send `δ → 0⁺` by contradiction.
  have hlim : (7 / 8 : ℝ) * F x * V ≤ Real.sqrt V * Real.sqrt I2 := by
    by_contra hlt
    push Not at hlt
    let gap : ℝ := (7 / 8 : ℝ) * F x * V - Real.sqrt V * Real.sqrt I2
    have hgap : 0 < gap := by dsimp only [gap]; linarith
    let δ : ℝ := gap / (4 * V)
    have hδ : 0 < δ := by positivity
    have h := hdelta_ineq δ hδ
    have hval : ((7 / 8 : ℝ) * (3 / 2) + 1) * δ * V = (37 / 16 : ℝ) * (gap / 4) := by
      dsimp only [δ]; field_simp [hV_pos.ne']; ring
    have hexp : ((7 / 8 : ℝ) * (F x - (3 / 2) * δ) - δ) * V =
        (7 / 8 : ℝ) * F x * V - ((7 / 8 : ℝ) * (3 / 2) + 1) * δ * V := by ring
    rw [hexp, hval] at h
    dsimp only [gap] at h hgap
    linarith
  -- Divide by `(7/8) * V`.
  unfold pointwiseL2Const
  rw [div_mul_eq_mul_div, le_div_iff₀ (Real.sqrt_pos.2 hV_pos)]
  have hV_sq : Real.sqrt V * Real.sqrt V = V := Real.mul_self_sqrt hV_pos.le
  change F x * Real.sqrt V ≤ (8 / 7 : ℝ) * Real.sqrt I2
  have h1 : (7 / 8 : ℝ) * (F x * Real.sqrt V) * Real.sqrt V ≤ Real.sqrt I2 * Real.sqrt V := by
    have heq : (7 / 8 : ℝ) * (F x * Real.sqrt V) * Real.sqrt V = (7 / 8 : ℝ) * F x * (Real.sqrt V * Real.sqrt V) := by ring
    rw [heq, hV_sq]; linarith
  have h2 : (7 / 8 : ℝ) * (F x * Real.sqrt V) ≤ Real.sqrt I2 :=
    le_of_mul_le_mul_right h1 (Real.sqrt_pos.2 hV_pos)
  linarith

/-- **Pointwise-by-`L²` bound on nodal domains of global Helmholtz solutions** (no Moser iteration!). -/
theorem pointwise_le_l2_of_helmholtz_nodalDomain {d : ℕ} (hd : 3 ≤ d)
    {F : Field d} (hF_C2 : ContDiff ℝ 2 (F : Space d → ℝ))
    (hF_helm : ∀ y : Space d, -(Δ (F : Space d → ℝ)) y = F y)
    {C0 : Set (Space d)} (hC0 : C0 ∈ nodalDomains univ F) {x : Space d} (hx : x ∈ C0) :
    |F x| ≤ pointwiseL2Const d *
      Real.sqrt (∫ y in Metric.ball x (1 / 2), C0.indicator (fun z => (F z) ^ 2) y) := by
  obtain ⟨_, hC0_conn, _, hC0_ne, _⟩ := nodalDomain_props isOpen_univ hC0
  rcases constant_sign_of_isConnected_ne_zero hC0_conn hC0_ne with hpos | hneg
  · rw [abs_of_pos (hpos x hx)]
    exact pointwise_le_l2_of_helmholtz_nodalDomain_pos hd hF_C2 hF_helm hC0 hpos hx
  · rw [abs_of_neg (hneg x hx)]
    have hC0_neg : C0 ∈ nodalDomains univ (-F) := by
      have heq : {z ∈ (univ : Set (Space d)) | (-F) z ≠ 0} =
          {z ∈ (univ : Set (Space d)) | F z ≠ 0} := by
        ext z; simp
      simpa [nodalDomains, heq] using hC0
    have hneg_C2 : ContDiff ℝ 2 ((-F : Field d) : Space d → ℝ) := by
      change ContDiff ℝ 2 (fun y => -F y); exact hF_C2.neg
    have hneg_helm : ∀ y : Space d, -(Δ ((-F : Field d) : Space d → ℝ)) y = (-F) y := fun y => by
      change -(Δ (fun z => -F z)) y = -F y
      rw [laplacian_neg_apply]; linarith [hF_helm y]
    have hres := pointwise_le_l2_of_helmholtz_nodalDomain_pos hd hneg_C2 hneg_helm hC0_neg
      (fun y hy => by simpa using neg_pos.2 (hneg y hy)) hx
    simpa [neg_sq] using hres

end HelmholtzRegularity

section BerryGaussian
open scoped Classical Pointwise

/-! ### Part 3.1: `O(d)`-Invariance of `sphereProbability` & Spherical Second Moments -/

/-- Action of a linear isometry `U` on the unit sphere `Metric.sphere (0 : Space d) 1`, as a homeomorphism. -/
def sphereLinearIsometry {d : ℕ} (U : Space d ≃ₗᵢ[ℝ] Space d) :
    Metric.sphere (0 : Space d) 1 ≃ₜ Metric.sphere (0 : Space d) 1 where
  toFun θ := ⟨U (θ : Space d), by
    rw [mem_sphere_zero_iff_norm, U.norm_map, mem_sphere_zero_iff_norm.1 θ.2]⟩
  invFun θ := ⟨U.symm (θ : Space d), by
    rw [mem_sphere_zero_iff_norm, U.symm.norm_map, mem_sphere_zero_iff_norm.1 θ.2]⟩
  left_inv θ := by ext : 1; simp
  right_inv θ := by ext : 1; simp
  continuous_toFun := (U.continuous.comp continuous_subtype_val).subtype_mk _
  continuous_invFun := (U.symm.continuous.comp continuous_subtype_val).subtype_mk _

lemma measurePreserving_sphereLinearIsometry {d : ℕ} (U : Space d ≃ₗᵢ[ℝ] Space d) :
    MeasurePreserving (sphereLinearIsometry U) (sphereProbability d) (sphereProbability d) := by
  have hmeas : Measurable (sphereLinearIsometry U) := (sphereLinearIsometry U).continuous.measurable
  refine ⟨hmeas, ?_⟩
  ext s hs
  rw [Measure.map_apply hmeas hs]
  have htoSphere : volume.toSphere (sphereLinearIsometry U ⁻¹' s) = volume.toSphere s := by
    rw [Measure.toSphere_apply' volume (hmeas hs), Measure.toSphere_apply' volume hs]
    congr 1
    have hpre_eq : Set.Ioo (0 : ℝ) 1 • Subtype.val '' (sphereLinearIsometry U ⁻¹' s) =
        U ⁻¹' (Set.Ioo (0 : ℝ) 1 • Subtype.val '' s) := by
      ext x
      simp only [Set.mem_smul, Set.mem_image, Set.mem_preimage, Set.mem_Ioo]
      constructor
      · rintro ⟨r, hr, y, ⟨θ, hθs, rfl⟩, rfl⟩
        refine ⟨r, hr, U (θ : Space d), ⟨sphereLinearIsometry U θ, hθs, rfl⟩, ?_⟩
        rw [map_smul]
      · rintro ⟨r, hr, y, ⟨θ, hθs, rfl⟩, hUx⟩
        let θ' : Metric.sphere (0 : Space d) 1 := (sphereLinearIsometry U).symm θ
        have hUθ' : sphereLinearIsometry U θ' = θ := (sphereLinearIsometry U).apply_symm_apply θ
        refine ⟨r, hr, (θ' : Space d), ⟨θ', by rwa [hUθ'], rfl⟩, ?_⟩
        apply U.injective
        rw [map_smul]
        simpa [θ', sphereLinearIsometry] using hUx
    rw [hpre_eq]
    exact U.measurePreserving.measure_preimage_emb U.toHomeomorph.measurableEmbedding _
  simp only [sphereProbability, Measure.smul_apply, smul_eq_mul, htoSphere]

/-- Sign flip of coordinate `i` as a linear isometry of `Space d`. -/
def coordFlip {d : ℕ} (i : Fin d) : Space d ≃ₗᵢ[ℝ] Space d where
  toLinearEquiv :=
    { toFun := fun x => WithLp.toLp 2 (fun j => if j = i then -(x j) else x j)
      invFun := fun x => WithLp.toLp 2 (fun j => if j = i then -(x j) else x j)
      map_add' := fun x y => by ext j; simp only [PiLp.add_apply]; split_ifs <;> ring
      map_smul' := fun c x => by ext j; simp only [PiLp.smul_apply, smul_eq_mul, RingHom.id_apply]; split_ifs <;> ring
      left_inv := fun x => by ext j; dsimp; split_ifs <;> ring
      right_inv := fun x => by ext j; dsimp; split_ifs <;> ring }
  norm_map' x := by
    simp only [EuclideanSpace.norm_eq, LinearEquiv.coe_mk, LinearMap.coe_mk, AddHom.coe_mk]
    congr 1; refine Finset.sum_congr rfl fun j _ => ?_
    split_ifs <;> simp [Real.norm_eq_abs]

/-- Swap of coordinates `i` and `j` as a linear isometry of `Space d`. -/
def coordSwap {d : ℕ} (i j : Fin d) : Space d ≃ₗᵢ[ℝ] Space d where
  toLinearEquiv :=
    { toFun := fun x => WithLp.toLp 2 (fun k => x (Equiv.swap i j k))
      invFun := fun x => WithLp.toLp 2 (fun k => x (Equiv.swap i j k))
      map_add' := fun x y => by ext k; simp
      map_smul' := fun c x => by ext k; simp
      left_inv := fun x => by ext k; simp
      right_inv := fun x => by ext k; simp }
  norm_map' x := by
    simp only [EuclideanSpace.norm_eq, LinearEquiv.coe_mk, LinearMap.coe_mk, AddHom.coe_mk]
    congr 1
    exact Fintype.sum_equiv (Equiv.swap i j) _ _ fun _ => rfl

lemma integral_sphere_coord_eq_zero {d : ℕ} (i : Fin d) :
    ∫ θ : Metric.sphere (0 : Space d) 1, (θ : Space d) i ∂sphereProbability d = 0 := by
  have hmp := measurePreserving_sphereLinearIsometry (coordFlip i)
  have heq : ∫ θ : Metric.sphere (0 : Space d) 1,
        ((sphereLinearIsometry (coordFlip i) θ : Metric.sphere (0 : Space d) 1) : Space d) i
          ∂sphereProbability d =
      ∫ θ : Metric.sphere (0 : Space d) 1, (θ : Space d) i ∂sphereProbability d :=
    hmp.integral_comp (sphereLinearIsometry (coordFlip i)).measurableEmbedding
      (fun θ : Metric.sphere (0 : Space d) 1 => (θ : Space d) i)
  have hneg : (fun θ : Metric.sphere (0 : Space d) 1 =>
        ((sphereLinearIsometry (coordFlip i) θ : Metric.sphere (0 : Space d) 1) : Space d) i) =
      fun θ : Metric.sphere (0 : Space d) 1 => -((θ : Space d) i) := by
    ext θ; simp [sphereLinearIsometry, coordFlip]
  rw [hneg, integral_neg] at heq
  linarith

lemma integral_sphere_coord_mul_coord {d : ℕ} (hd : 1 ≤ d) (i j : Fin d) :
    ∫ θ : Metric.sphere (0 : Space d) 1,
        (θ : Space d) i * (θ : Space d) j ∂sphereProbability d =
      if i = j then (d : ℝ)⁻¹ else 0 := by
  have : NeZero d := ⟨by omega⟩
  by_cases hij : i = j
  · subst hij
    rw [ite_eq_left rfl]
    -- All diagonal integrals `∫ θ_k ^ 2` are equal by `coordSwap`.
    have hdiag_eq : ∀ k : Fin d,
        ∫ θ : Metric.sphere (0 : Space d) 1, (θ : Space d) k * (θ : Space d) k ∂sphereProbability d =
        ∫ θ : Metric.sphere (0 : Space d) 1, (θ : Space d) i * (θ : Space d) i ∂sphereProbability d := by
      intro k
      have hmp := measurePreserving_sphereLinearIsometry (coordSwap i k)
      have heq := hmp.integral_comp (sphereLinearIsometry (coordSwap i k)).measurableEmbedding
        (fun θ : Metric.sphere (0 : Space d) 1 => (θ : Space d) i * (θ : Space d) i)
      have hsimp : (fun θ : Metric.sphere (0 : Space d) 1 =>
            ((sphereLinearIsometry (coordSwap i k) θ : Metric.sphere (0 : Space d) 1) : Space d) i *
            ((sphereLinearIsometry (coordSwap i k) θ : Metric.sphere (0 : Space d) 1) : Space d) i) =
          fun θ : Metric.sphere (0 : Space d) 1 => (θ : Space d) k * (θ : Space d) k := by
        ext θ; simp [sphereLinearIsometry, coordSwap]
      rwa [hsimp] at heq
    have hsum : ∑ k : Fin d,
        ∫ θ : Metric.sphere (0 : Space d) 1, (θ : Space d) k * (θ : Space d) k ∂sphereProbability d = 1 := by
      rw [← integral_finsetSum _ (fun k _ =>
        (by fun_prop : Continuous fun θ : Metric.sphere (0 : Space d) 1 =>
          (θ : Space d) k * (θ : Space d) k).integrable_of_hasCompactSupport
          (HasCompactSupport.of_compactSpace _))]
      have h1 : ∀ θ : Metric.sphere (0 : Space d) 1,
          ∑ k : Fin d, (θ : Space d) k * (θ : Space d) k = 1 := fun θ => by
        have hsq := EuclideanSpace.norm_sq_eq (θ : Space d)
        rw [mem_sphere_zero_iff_norm.1 θ.2, one_pow] at hsq
        calc ∑ k : Fin d, (θ : Space d) k * (θ : Space d) k
            = ∑ k : Fin d, ‖(θ : Space d) k‖ ^ 2 := by
                refine Finset.sum_congr rfl fun k _ => ?_
                rw [Real.norm_eq_abs, sq_abs, sq]
          _ = 1 := hsq.symm
      simp_rw [h1]
      simp
    simp_rw [hdiag_eq, Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul] at hsum
    exact eq_inv_of_mul_eq_one_right hsum
  · rw [ite_eq_right hij]
    have hmp := measurePreserving_sphereLinearIsometry (coordFlip i)
    have heq := hmp.integral_comp (sphereLinearIsometry (coordFlip i)).measurableEmbedding
      (fun θ : Metric.sphere (0 : Space d) 1 => (θ : Space d) i * (θ : Space d) j)
    have hneg : (fun θ : Metric.sphere (0 : Space d) 1 =>
          ((sphereLinearIsometry (coordFlip i) θ : Metric.sphere (0 : Space d) 1) : Space d) i *
          ((sphereLinearIsometry (coordFlip i) θ : Metric.sphere (0 : Space d) 1) : Space d) j) =
        fun θ : Metric.sphere (0 : Space d) 1 => -((θ : Space d) i * (θ : Space d) j) := by
      ext θ
      have hne : j ≠ i := Ne.symm hij
      simp [sphereLinearIsometry, coordFlip, hne]
    rw [hneg, integral_neg] at heq
    linarith

lemma integral_sphere_inner_eq_zero {d : ℕ} (hd : 1 ≤ d) (u : Space d) :
    ∫ θ : Metric.sphere (0 : Space d) 1, inner ℝ u (θ : Space d) ∂sphereProbability d = 0 := by
  have : NeZero d := ⟨by omega⟩
  have heq : (fun θ : Metric.sphere (0 : Space d) 1 => inner ℝ u (θ : Space d)) =
      fun θ : Metric.sphere (0 : Space d) 1 => ∑ i : Fin d, u i * (θ : Space d) i := by
    ext θ; rw [EuclideanSpace.inner_eq_star_dotProduct]; simp [dotProduct, mul_comm]
  rw [heq, integral_finsetSum _ (fun i _ =>
    (by fun_prop : Continuous fun θ : Metric.sphere (0 : Space d) 1 =>
      u i * (θ : Space d) i).integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _))]
  refine Finset.sum_eq_zero fun i _ => ?_
  rw [integral_const_mul, integral_sphere_coord_eq_zero i, mul_zero]

lemma integral_sphere_inner_mul_inner {d : ℕ} (hd : 1 ≤ d) (u v : Space d) :
    ∫ θ : Metric.sphere (0 : Space d) 1,
        inner ℝ u (θ : Space d) * inner ℝ v (θ : Space d) ∂sphereProbability d =
      inner ℝ u v / (d : ℝ) := by
  have : NeZero d := ⟨by omega⟩
  have hexp : (fun θ : Metric.sphere (0 : Space d) 1 =>
        inner ℝ u (θ : Space d) * inner ℝ v (θ : Space d)) =
      fun θ : Metric.sphere (0 : Space d) 1 =>
        ∑ i : Fin d, ∑ j : Fin d, (u i * v j) * ((θ : Space d) i * (θ : Space d) j) := by
    ext θ
    rw [EuclideanSpace.inner_eq_star_dotProduct, EuclideanSpace.inner_eq_star_dotProduct]
    simp only [dotProduct, star_trivial]
    rw [Finset.sum_mul]
    simp_rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => by ring
  rw [hexp]
  have hint_ij : ∀ i j : Fin d, Integrable (fun θ : Metric.sphere (0 : Space d) 1 =>
      (u i * v j) * ((θ : Space d) i * (θ : Space d) j)) (sphereProbability d) := fun i j =>
    (by fun_prop : Continuous _).integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
  rw [integral_finsetSum _ fun i _ => integrable_finsetSum _ fun j _ => hint_ij i j]
  have hstep : ∀ i : Fin d,
      ∫ θ : Metric.sphere (0 : Space d) 1,
        ∑ j : Fin d, (u i * v j) * ((θ : Space d) i * (θ : Space d) j) ∂sphereProbability d =
      u i * v i * (d : ℝ)⁻¹ := fun i => by
    rw [integral_finsetSum _ fun j _ => hint_ij i j]
    simp_rw [integral_const_mul, integral_sphere_coord_mul_coord hd i]
    simp
  simp_rw [hstep, ← Finset.sum_mul, div_eq_mul_inv]
  congr 1
  rw [EuclideanSpace.inner_eq_star_dotProduct]
  simp [dotProduct, mul_comm]

/-! ### Part 3.2: Berry Integrability, Fubini & Almost-Sure Global Helmholtz Property -/

lemma berry_hasGaussianLaw_eval {d : ℕ} {μ : ProbabilityMeasure (Field d)}
    (hBerry : IsBerryLaw μ) (x : Space d) :
    HasGaussianLaw (fun F : Field d => F x) (μ : Measure (Field d)) := by
  have hI := hBerry.1.hasGaussianLaw {x}
  exact hI.eval ⟨x, Finset.mem_singleton_self x⟩

lemma berry_memLp_two_eval {d : ℕ} {μ : ProbabilityMeasure (Field d)}
    (hBerry : IsBerryLaw μ) (x : Space d) :
    MemLp (fun F : Field d => F x) 2 (μ : Measure (Field d)) :=
  (berry_hasGaussianLaw_eval hBerry x).memLp_two

lemma berry_integrable_eval {d : ℕ} {μ : ProbabilityMeasure (Field d)}
    (hBerry : IsBerryLaw μ) (x : Space d) :
    Integrable (fun F : Field d => F x) (μ : Measure (Field d)) :=
  (berry_hasGaussianLaw_eval hBerry x).integrable

lemma berry_integrable_mul_eval {d : ℕ} {μ : ProbabilityMeasure (Field d)}
    (hBerry : IsBerryLaw μ) (x y : Space d) :
    Integrable (fun F : Field d => F x * F y) (μ : Measure (Field d)) :=
  (berry_memLp_two_eval hBerry x).integrable_mul (berry_memLp_two_eval hBerry y)

lemma berryCovariance_self {d : ℕ} (hd : 1 ≤ d) (x : Space d) :
    berryCovariance x x = 1 := by
  have : NeZero d := ⟨by omega⟩
  simp [berryCovariance]

lemma berryCovariance_symm {d : ℕ} (x y : Space d) :
    berryCovariance x y = berryCovariance y x := by
  unfold berryCovariance
  congr 1; ext θ
  rw [← Real.cos_neg, ← inner_neg_left, neg_sub]

/-- Joint integrability of `(F, y) ↦ (F y)^2` on `Field d × B(0, R)` and exact `L²` expectation. -/
lemma berry_integrable_and_expectation_l2_ball {d : ℕ} (hd : 1 ≤ d)
    {μ : ProbabilityMeasure (Field d)} (hBerry : IsBerryLaw μ) (R : ℝ) :
    Integrable (fun p : Field d × Space d => (p.1 p.2) ^ 2)
      ((μ : Measure (Field d)).prod (volume.restrict (Metric.ball (0 : Space d) R))) ∧
    ∫ F : Field d, (∫ y in Metric.ball (0 : Space d) R, (F y) ^ 2) ∂(μ : Measure (Field d)) =
      volume.real (Metric.ball (0 : Space d) R) := by
  have hcont : Continuous (fun p : Field d × Space d => (p.1 p.2) ^ 2) :=
    continuous_eval.pow 2
  have hmeas : Measurable (fun p : Field d × Space d => (p.1 p.2) ^ 2) := hcont.measurable
  have hlint : ∫⁻ p : Field d × Space d, ENNReal.ofReal ((p.1 p.2) ^ 2)
      ∂((μ : Measure (Field d)).prod (volume.restrict (Metric.ball (0 : Space d) R))) =
      volume (Metric.ball (0 : Space d) R) := by
    rw [lintegral_prod_symm _ hmeas.ennreal_ofReal.aemeasurable]
    have hinner : ∀ y : Space d,
        ∫⁻ F : Field d, ENNReal.ofReal ((F y) ^ 2) ∂(μ : Measure (Field d)) = 1 := fun y => by
      have hint_sq : Integrable (fun F : Field d => (F y) ^ 2) (μ : Measure (Field d)) := by
        simpa [sq] using berry_integrable_mul_eval hBerry y y
      rw [← ofReal_integral_eq_lintegral_ofReal hint_sq (ae_of_all _ fun F => sq_nonneg _)]
      have hval : ∫ F : Field d, (F y) ^ 2 ∂(μ : Measure (Field d)) = 1 := by
        simpa [sq, berryCovariance_self hd y] using hBerry.2.2 y y
      rw [hval, ENNReal.ofReal_one]
    simp_rw [hinner]
    rw [lintegral_const, one_mul, Measure.restrict_apply_univ]
  have hint : Integrable (fun p : Field d × Space d => (p.1 p.2) ^ 2)
      ((μ : Measure (Field d)).prod (volume.restrict (Metric.ball (0 : Space d) R))) := by
    refine ⟨hcont.aestronglyMeasurable, ?_⟩
    rw [HasFiniteIntegral]
    have heq : (fun p : Field d × Space d => ‖(p.1 p.2) ^ 2‖ₑ) =
        fun p => ENNReal.ofReal ((p.1 p.2) ^ 2) := by
      ext p
      rw [← ofReal_norm, Real.norm_of_nonneg (sq_nonneg _)]
    rw [heq, hlint]
    exact measure_ball_lt_top
  refine ⟨hint, ?_⟩
  rw [← integral_prod _ hint, integral_prod_symm _ hint]
  have hinner : ∀ y : Space d, ∫ F : Field d, (F y) ^ 2 ∂(μ : Measure (Field d)) = 1 := fun y => by
    simpa [sq, berryCovariance_self hd y] using hBerry.2.2 y y
  simp_rw [hinner]
  rw [setIntegral_const, smul_eq_mul, mul_one]

/-- Fubini identities for `F ↦ convField K F x` under the Berry law. -/
lemma berry_fubini_conv {d : ℕ} (hd : 1 ≤ d) {μ : ProbabilityMeasure (Field d)}
    (hBerry : IsBerryLaw μ) {K : Space d → ℝ} (hK_cont : Continuous K)
    (hK_cs : HasCompactSupport K) (x : Space d) :
    Integrable (fun F : Field d => (convField K F x) ^ 2) (μ : Measure (Field d)) ∧
    Integrable (fun F : Field d => F x * convField K F x) (μ : Measure (Field d)) ∧
    (∫ F : Field d, F x * convField K F x ∂(μ : Measure (Field d)) =
      ∫ y : Space d, berryCovariance x y * K (x - y)) ∧
    (∫ F : Field d, (convField K F x) ^ 2 ∂(μ : Measure (Field d)) =
      ∫ y : Space d, (∫ z : Space d, berryCovariance y z * K (x - z)) * K (x - y)) := by
  obtain ⟨R, hR_pos, hK_sub⟩ : ∃ R > 0, tsupport K ⊆ Metric.closedBall (0 : Space d) R := by
    obtain ⟨C, hC⟩ := hK_cs.isBounded.subset_closedBall (0 : Space d)
    exact ⟨max C 1, by positivity, hC.trans (Metric.closedBall_subset_closedBall (le_max_left _ _))⟩
  let Rbig : ℝ := ‖x‖ + R + 1
  have hsupp_sub : ∀ y : Space d, y ∉ Metric.ball (0 : Space d) Rbig → K (x - y) = 0 := by
    intro y hy
    by_contra hne
    have hmem := hK_sub (subset_closure hne)
    rw [Metric.mem_closedBall, dist_zero_right] at hmem
    apply hy
    rw [Metric.mem_ball, dist_zero_right]
    have htri : ‖y‖ ≤ ‖x‖ + ‖x - y‖ := by
      calc ‖y‖ = ‖x - (x - y)‖ := by congr 1; abel
        _ ≤ ‖x‖ + ‖x - y‖ := norm_sub_le _ _
    linarith
  obtain ⟨M, hM⟩ := (isCompact_closedBall (0 : Space d) R).exists_bound_of_continuousOn hK_cont.continuousOn
  let M' : ℝ := max M 0
  have hK_le : ∀ y : Space d, |K (x - y)| ≤ M' := fun y => by
    by_cases h : x - y ∈ Metric.closedBall (0 : Space d) R
    · have hle : |K (x - y)| ≤ M := by simpa [Real.norm_eq_abs] using hM (x - y) h
      exact hle.trans (le_max_left _ _)
    · have h0 : K (x - y) = 0 := by
        by_contra hne; exact h (hK_sub (subset_closure hne))
      rw [h0, abs_zero]; exact le_max_right _ _
  have hconv_ball : ∀ F : Field d, convField K F x =
      ∫ y in Metric.ball (0 : Space d) Rbig, F y * K (x - y) := fun F => by
    dsimp only [convField]
    rw [← integral_indicator measurableSet_ball]
    congr 1; ext y
    by_cases hy : y ∈ Metric.ball (0 : Space d) Rbig
    · rw [Set.indicator_of_mem hy]
    · rw [Set.indicator_of_notMem hy, hsupp_sub y hy, mul_zero]
  have hsq_prod := (berry_integrable_and_expectation_l2_ball hd hBerry Rbig).1
  have : IsFiniteMeasure (volume.restrict (Metric.ball (0 : Space d) Rbig)) :=
    ⟨by simp [measure_ball_lt_top]⟩
  -- Bound `(convField K F x)^2 ≤ M'^2 * V * ∫_{B(0, Rbig)} (F y)^2`.
  let V : ℝ := volume.real (Metric.ball (0 : Space d) Rbig)
  have hV_nn : 0 ≤ V := ENNReal.toReal_nonneg
  have hconv_sq_le : ∀ F : Field d, (convField K F x) ^ 2 ≤
      (M' ^ 2 * V) * ∫ y in Metric.ball (0 : Space d) Rbig, (F y) ^ 2 := fun F => by
    rw [hconv_ball F]
    have hF2 : IntegrableOn (fun y : Space d => (F y) ^ 2) (Metric.ball 0 Rbig) volume :=
      ((F.continuous.pow 2).continuousOn.integrableOn_compact (isCompact_closedBall 0 Rbig)).mono_set
        Metric.ball_subset_closedBall
    have hK2 : IntegrableOn (fun y : Space d => (K (x - y)) ^ 2) (Metric.ball 0 Rbig) volume :=
      (((hK_cont.comp (continuous_const.sub continuous_id)).pow 2).continuousOn.integrableOn_compact
        (isCompact_closedBall 0 Rbig)).mono_set Metric.ball_subset_closedBall
    have hFK : IntegrableOn (fun y : Space d => F y * K (x - y)) (Metric.ball 0 Rbig) volume :=
      ((F.continuous.mul (hK_cont.comp (continuous_const.sub continuous_id))).continuousOn.integrableOn_compact
        (isCompact_closedBall 0 Rbig)).mono_set Metric.ball_subset_closedBall
    have hcs := abs_integral_mul_le_sqrt_mul_sqrt hF2 hK2 hFK
    have hK2_le : ∫ y in Metric.ball (0 : Space d) Rbig, (K (x - y)) ^ 2 ≤ M' ^ 2 * V := by
      calc ∫ y in Metric.ball (0 : Space d) Rbig, (K (x - y)) ^ 2
          ≤ ∫ _ in Metric.ball (0 : Space d) Rbig, M' ^ 2 := by
              refine setIntegral_mono_on hK2 (integrableOn_const (by exact measure_ball_lt_top.ne))
                measurableSet_ball fun y _ => ?_
              rw [← sq_abs]
              have hle := hK_le y
              nlinarith [abs_nonneg (K (x - y)), le_max_right M 0]
        _ = M' ^ 2 * V := by rw [setIntegral_const, smul_eq_mul, mul_comm]
    have hsq_le : (∫ y in Metric.ball (0 : Space d) Rbig, F y * K (x - y)) ^ 2 ≤
        (∫ y in Metric.ball (0 : Space d) Rbig, (F y) ^ 2) *
          (∫ y in Metric.ball (0 : Space d) Rbig, (K (x - y)) ^ 2) := by
      have h1 : |∫ y in Metric.ball (0 : Space d) Rbig, F y * K (x - y)| ^ 2 ≤
          (Real.sqrt (∫ y in Metric.ball (0 : Space d) Rbig, (F y) ^ 2) *
            Real.sqrt (∫ y in Metric.ball (0 : Space d) Rbig, (K (x - y)) ^ 2)) ^ 2 :=
        pow_le_pow_left₀ (abs_nonneg _) hcs 2
      rw [sq_abs, mul_pow, Real.sq_sqrt (setIntegral_nonneg measurableSet_ball fun _ _ => sq_nonneg _),
        Real.sq_sqrt (setIntegral_nonneg measurableSet_ball fun _ _ => sq_nonneg _)] at h1
      exact h1
    have hF2_nn : 0 ≤ ∫ y in Metric.ball (0 : Space d) Rbig, (F y) ^ 2 :=
      setIntegral_nonneg measurableSet_ball fun _ _ => sq_nonneg _
    nlinarith
  have hball_int_int : Integrable (fun F : Field d => ∫ y in Metric.ball (0 : Space d) Rbig, (F y) ^ 2)
      (μ : Measure (Field d)) := hsq_prod.integral_prod_left
  have hconv_cont : Continuous (fun F : Field d => convField K F x) :=
    continuous_convField_eval hK_cont hK_cs x
  have hconv_sq_int : Integrable (fun F : Field d => (convField K F x) ^ 2) (μ : Measure (Field d)) := by
    refine (hball_int_int.const_mul (M' ^ 2 * V)).mono' (hconv_cont.pow 2).aestronglyMeasurable
      (ae_of_all _ fun F => ?_)
    rw [Real.norm_of_nonneg (sq_nonneg _)]
    exact hconv_sq_le F
  have hFx_conv_int : Integrable (fun F : Field d => F x * convField K F x) (μ : Measure (Field d)) := by
    have hFx2 : Integrable (fun F : Field d => (F x) ^ 2) (μ : Measure (Field d)) := by
      simpa [sq] using berry_integrable_mul_eval hBerry x x
    have hdom : Integrable (fun F : Field d => (F x) ^ 2 + (convField K F x) ^ 2) (μ : Measure (Field d)) :=
      hFx2.add hconv_sq_int
    refine hdom.mono' ((continuous_eval_const x).mul hconv_cont).aestronglyMeasurable
      (ae_of_all _ fun F => ?_)
    rw [Real.norm_eq_abs]
    have h1 : 2 * |F x * convField K F x| ≤ (F x) ^ 2 + (convField K F x) ^ 2 := by
      rw [abs_mul]; nlinarith [sq_nonneg (|F x| - |convField K F x|), sq_abs (F x), sq_abs (convField K F x)]
    linarith [abs_nonneg (F x * convField K F x)]
  -- Cross Fubini: `∫ F, F x * convField K F x ∂μ = ∫ y, berryCovariance x y * K (x - y)`.
  have hprod_cross : Integrable (fun p : Field d × Space d => p.1 x * p.1 p.2 * K (x - p.2))
      ((μ : Measure (Field d)).prod (volume.restrict (Metric.ball (0 : Space d) Rbig))) := by
    have hcont_p : Continuous (fun p : Field d × Space d => p.1 x * p.1 p.2 * K (x - p.2)) :=
      (((continuous_eval_const x).comp continuous_fst).mul continuous_eval).mul
        (hK_cont.comp (continuous_const.sub continuous_snd))
    have hFx2 : Integrable (fun F : Field d => (F x) ^ 2) (μ : Measure (Field d)) := by
      simpa [sq] using berry_integrable_mul_eval hBerry x x
    have hdom1 : Integrable (fun p : Field d × Space d => (p.1 x) ^ 2)
        ((μ : Measure (Field d)).prod (volume.restrict (Metric.ball (0 : Space d) Rbig))) :=
      hFx2.comp_fst (ν := volume.restrict (Metric.ball (0 : Space d) Rbig))
    have hdom := (hdom1.add hsq_prod).const_mul M'
    refine hdom.mono' hcont_p.aestronglyMeasurable (ae_of_all _ fun p => ?_)
    rw [Real.norm_eq_abs, abs_mul, abs_mul]
    dsimp only [Pi.add_apply]
    have hab : |p.1 x| * |p.1 p.2| ≤ (p.1 x) ^ 2 + (p.1 p.2) ^ 2 := by
      nlinarith [sq_nonneg (|p.1 x| - |p.1 p.2|), sq_abs (p.1 x), sq_abs (p.1 p.2)]
    have hM'_nn : 0 ≤ M' := le_max_right _ _
    nlinarith [hK_le p.2, abs_nonneg (p.1 x), abs_nonneg (p.1 p.2), abs_nonneg (K (x - p.2))]
  have hcross_eq : ∫ F : Field d, F x * convField K F x ∂(μ : Measure (Field d)) =
      ∫ y : Space d, berryCovariance x y * K (x - y) := by
    have h1 : ∫ F : Field d, F x * convField K F x ∂(μ : Measure (Field d)) =
        ∫ F : Field d, (∫ y in Metric.ball (0 : Space d) Rbig, F x * F y * K (x - y))
          ∂(μ : Measure (Field d)) := by
      congr 1; ext F
      rw [hconv_ball F, ← integral_const_mul]
      congr 1; ext y; ring
    rw [h1, ← integral_prod _ hprod_cross, integral_prod_symm _ hprod_cross]
    have hinner : ∀ y : Space d,
        ∫ F : Field d, F x * F y * K (x - y) ∂(μ : Measure (Field d)) =
        berryCovariance x y * K (x - y) := fun y => by
      rw [integral_mul_const, hBerry.2.2 x y]
    simp_rw [hinner]
    rw [← integral_indicator measurableSet_ball]
    congr 1; ext y
    by_cases hy : y ∈ Metric.ball (0 : Space d) Rbig
    · rw [Set.indicator_of_mem hy]
    · rw [Set.indicator_of_notMem hy, hsupp_sub y hy, mul_zero]
  -- Square Fubini: `∫ F, (convField K F x)^2 ∂μ = ∫ y, (∫ z, berryCovariance y z * K (x - z)) * K (x - y)`.
  have hprod_sq : Integrable
      (fun p : Field d × Space d => (convField K p.1 x) * p.1 p.2 * K (x - p.2))
      ((μ : Measure (Field d)).prod (volume.restrict (Metric.ball (0 : Space d) Rbig))) := by
    have hcont_p : Continuous (fun p : Field d × Space d => convField K p.1 x * p.1 p.2 * K (x - p.2)) :=
      ((hconv_cont.comp continuous_fst).mul continuous_eval).mul
        (hK_cont.comp (continuous_const.sub continuous_snd))
    have hdom := ((hconv_sq_int.comp_fst (ν := volume.restrict (Metric.ball (0 : Space d) Rbig))).add hsq_prod).const_mul M'
    refine hdom.mono' hcont_p.aestronglyMeasurable (ae_of_all _ fun p => ?_)
    rw [Real.norm_eq_abs, abs_mul, abs_mul]
    dsimp only [Pi.add_apply]
    have hab : |convField K p.1 x| * |p.1 p.2| ≤ (convField K p.1 x) ^ 2 + (p.1 p.2) ^ 2 := by
      nlinarith [sq_nonneg (|convField K p.1 x| - |p.1 p.2|), sq_abs (convField K p.1 x), sq_abs (p.1 p.2)]
    have hM'_nn : 0 ≤ M' := le_max_right _ _
    nlinarith [hK_le p.2, abs_nonneg (convField K p.1 x), abs_nonneg (p.1 p.2), abs_nonneg (K (x - p.2))]
  -- Also need `∫ F, F y * convField K F x ∂μ = ∫ z, berryCovariance y z * K (x - z)` for every `y`.
  have hcross_y : ∀ y : Space d, ∫ F : Field d, F y * convField K F x ∂(μ : Measure (Field d)) =
      ∫ z : Space d, berryCovariance y z * K (x - z) := fun y => by
    have hprod_y : Integrable (fun p : Field d × Space d => p.1 y * p.1 p.2 * K (x - p.2))
        ((μ : Measure (Field d)).prod (volume.restrict (Metric.ball (0 : Space d) Rbig))) := by
      have hcont_p : Continuous (fun p : Field d × Space d => p.1 y * p.1 p.2 * K (x - p.2)) :=
        (((continuous_eval_const y).comp continuous_fst).mul continuous_eval).mul
          (hK_cont.comp (continuous_const.sub continuous_snd))
      have hFy2 : Integrable (fun F : Field d => (F y) ^ 2) (μ : Measure (Field d)) := by
        simpa [sq] using berry_integrable_mul_eval hBerry y y
      have hdom1 : Integrable (fun p : Field d × Space d => (p.1 y) ^ 2)
          ((μ : Measure (Field d)).prod (volume.restrict (Metric.ball (0 : Space d) Rbig))) :=
        hFy2.comp_fst (ν := volume.restrict (Metric.ball (0 : Space d) Rbig))
      have hdom := (hdom1.add hsq_prod).const_mul M'
      refine hdom.mono' hcont_p.aestronglyMeasurable (ae_of_all _ fun p => ?_)
      rw [Real.norm_eq_abs, abs_mul, abs_mul]
      dsimp only [Pi.add_apply]
      have hab : |p.1 y| * |p.1 p.2| ≤ (p.1 y) ^ 2 + (p.1 p.2) ^ 2 := by
        nlinarith [sq_nonneg (|p.1 y| - |p.1 p.2|), sq_abs (p.1 y), sq_abs (p.1 p.2)]
      have hM'_nn : 0 ≤ M' := le_max_right _ _
      nlinarith [hK_le p.2, abs_nonneg (p.1 y), abs_nonneg (p.1 p.2), abs_nonneg (K (x - p.2))]
    have h1 : ∫ F : Field d, F y * convField K F x ∂(μ : Measure (Field d)) =
        ∫ F : Field d, (∫ z in Metric.ball (0 : Space d) Rbig, F y * F z * K (x - z))
          ∂(μ : Measure (Field d)) := by
      congr 1; ext F
      rw [hconv_ball F, ← integral_const_mul]
      congr 1; ext z; ring
    rw [h1, ← integral_prod _ hprod_y, integral_prod_symm _ hprod_y]
    have hinner : ∀ z : Space d,
        ∫ F : Field d, F y * F z * K (x - z) ∂(μ : Measure (Field d)) =
        berryCovariance y z * K (x - z) := fun z => by
      rw [integral_mul_const, hBerry.2.2 y z]
    simp_rw [hinner]
    rw [← integral_indicator measurableSet_ball]
    congr 1; ext z
    by_cases hz : z ∈ Metric.ball (0 : Space d) Rbig
    · rw [Set.indicator_of_mem hz]
    · rw [Set.indicator_of_notMem hz, hsupp_sub z hz, mul_zero]
  have hsq_eq : ∫ F : Field d, (convField K F x) ^ 2 ∂(μ : Measure (Field d)) =
      ∫ y : Space d, (∫ z : Space d, berryCovariance y z * K (x - z)) * K (x - y) := by
    have h1 : ∫ F : Field d, (convField K F x) ^ 2 ∂(μ : Measure (Field d)) =
        ∫ F : Field d, (∫ y in Metric.ball (0 : Space d) Rbig, convField K F x * F y * K (x - y))
          ∂(μ : Measure (Field d)) := by
      congr 1; ext F
      rw [sq, hconv_ball F, ← integral_const_mul]
      congr 1; ext y; ring
    rw [h1, ← integral_prod _ hprod_sq, integral_prod_symm _ hprod_sq]
    have hinner : ∀ y : Space d,
        ∫ F : Field d, convField K F x * F y * K (x - y) ∂(μ : Measure (Field d)) =
        (∫ z : Space d, berryCovariance y z * K (x - z)) * K (x - y) := fun y => by
      rw [integral_mul_const]
      congr 1
      have hcomm : (fun F : Field d => convField K F x * F y) = fun F => F y * convField K F x := by
        ext F; ring
      rw [hcomm, hcross_y y]
    simp_rw [hinner]
    rw [← integral_indicator measurableSet_ball]
    congr 1; ext y
    by_cases hy : y ∈ Metric.ball (0 : Space d) Rbig
    · rw [Set.indicator_of_mem hy]
    · rw [Set.indicator_of_notMem hy, hsupp_sub y hy, mul_zero]
  exact ⟨hconv_sq_int, hFx_conv_int, hcross_eq, hsq_eq⟩

/-- **Berry-law fields are globally Helmholtz (`IsHelmholtzGlobal`) almost surely!** -/
theorem ae_isHelmholtzGlobal_of_berry {d : ℕ} (hd : 3 ≤ d)
    {μ : ProbabilityMeasure (Field d)} (hBerry : IsBerryLaw μ) :
    ∀ᵐ F : Field d ∂(μ : Measure (Field d)), IsHelmholtzGlobal F := by
  have hd1 : 1 ≤ d := by omega
  have hae_repr : ∀ x : Space d,
      ∀ᵐ F : Field d ∂(μ : Measure (Field d)), F x = convField (helmholtzKernel d) F x := by
    intro x
    obtain ⟨hconv_sq_int, hFx_conv_int, hcross_eq, hsq_eq⟩ :=
      berry_fubini_conv hd1 hBerry contDiff_helmholtzKernel.continuous hasCompactSupport_helmholtzKernel x
    have hFx_sq_int : Integrable (fun F : Field d => (F x) ^ 2) (μ : Measure (Field d)) := by
      simpa [sq] using berry_integrable_mul_eval hBerry x x
    let g1 : Field d → ℝ := fun F => (F x) ^ 2
    let g2 : Field d → ℝ := fun F => 2 * (F x * convField (helmholtzKernel d) F x)
    let g3 : Field d → ℝ := fun F => (convField (helmholtzKernel d) F x) ^ 2
    have hexp : (fun F : Field d => (F x - convField (helmholtzKernel d) F x) ^ 2) =
        fun F => (g1 F - g2 F) + g3 F := by
      ext F; dsimp only [g1, g2, g3]; ring
    have hint_diff_sq : Integrable (fun F : Field d => (F x - convField (helmholtzKernel d) F x) ^ 2)
        (μ : Measure (Field d)) := by
      rw [hexp]; exact (hFx_sq_int.sub (hFx_conv_int.const_mul 2)).add hconv_sq_int
    have hzero : ∫ F : Field d, (F x - convField (helmholtzKernel d) F x) ^ 2 ∂(μ : Measure (Field d)) = 0 := by
      rw [hexp, integral_add (f := fun F => g1 F - g2 F) (g := g3)
          (hFx_sq_int.sub (hFx_conv_int.const_mul 2)) hconv_sq_int,
        integral_sub (f := g1) (g := g2) hFx_sq_int (hFx_conv_int.const_mul 2)]
      dsimp only [g1, g2, g3]
      rw [integral_const_mul, hcross_eq, hsq_eq]
      have h1 : ∫ F : Field d, (F x) ^ 2 ∂(μ : Measure (Field d)) = 1 := by
        simpa [sq, berryCovariance_self hd1 x] using hBerry.2.2 x x
      have h2 : ∫ y : Space d, berryCovariance x y * helmholtzKernel d (x - y) = 1 := by
        have hsymm : (fun y : Space d => berryCovariance x y * helmholtzKernel d (x - y)) =
            fun y => berryCovariance y x * helmholtzKernel d (x - y) := by
          ext y; rw [berryCovariance_symm]
        rw [hsymm, ← berryCovariance_reproducing hd x x, berryCovariance_self hd1 x]
      have h3 : ∫ y : Space d,
          (∫ z : Space d, berryCovariance y z * helmholtzKernel d (x - z)) * helmholtzKernel d (x - y) = 1 := by
        have hinner : ∀ y : Space d,
            ∫ z : Space d, berryCovariance y z * helmholtzKernel d (x - z) = berryCovariance x y := fun y => by
          have hsymm : (fun z : Space d => berryCovariance y z * helmholtzKernel d (x - z)) =
              fun z => berryCovariance z y * helmholtzKernel d (x - z) := by
            ext z; rw [berryCovariance_symm]
          rw [hsymm, ← berryCovariance_reproducing hd x y]
        simp_rw [hinner]; exact berryCovariance_self hd1 x
      rw [h1, h2, h3]; ring
    have hae0 := (integral_eq_zero_iff_of_nonneg (fun F => sq_nonneg _) hint_diff_sq).1 hzero
    filter_upwards [hae0] with F hF
    exact sub_eq_zero.1 (sq_eq_zero_iff.1 hF)
  have hae_resid : ∀ x : Space d,
      ∀ᵐ F : Field d ∂(μ : Measure (Field d)), convField (helmholtzResidKernel d) F x = 0 := by
    intro x
    obtain ⟨hconv_sq_int, _, _, hsq_eq⟩ :=
      berry_fubini_conv hd1 hBerry contDiff_helmholtzResidKernel.continuous
        hasCompactSupport_helmholtzResidKernel x
    have hzero : ∫ F : Field d, (convField (helmholtzResidKernel d) F x) ^ 2 ∂(μ : Measure (Field d)) = 0 := by
      rw [hsq_eq]
      have hinner : ∀ y : Space d,
          ∫ z : Space d, berryCovariance y z * helmholtzResidKernel d (x - z) = 0 := fun y => by
        have hsymm : (fun z : Space d => berryCovariance y z * helmholtzResidKernel d (x - z)) =
            fun z => berryCovariance z y * helmholtzResidKernel d (x - z) := by
          ext z; rw [berryCovariance_symm]
        rw [hsymm]
        exact berryCovariance_resid_eq_zero hd1 x y
      simp_rw [hinner, zero_mul, integral_zero]
    have hae0 := (integral_eq_zero_iff_of_nonneg (fun F => sq_nonneg _) hconv_sq_int).1 hzero
    filter_upwards [hae0] with F hF
    exact sq_eq_zero_iff.1 hF
  obtain ⟨D, hD_count, hD_dense⟩ := TopologicalSpace.exists_countable_dense (Space d)
  have hae_D : ∀ᵐ F : Field d ∂(μ : Measure (Field d)), ∀ x ∈ D,
      F x = convField (helmholtzKernel d) F x ∧ convField (helmholtzResidKernel d) F x = 0 := by
    rw [ae_ball_iff hD_count]
    intro x _
    exact (hae_repr x).and (hae_resid x)
  filter_upwards [hae_D] with F hF
  have hcont_K : Continuous (convField (helmholtzKernel d) F) :=
    (contDiff_convField contDiff_helmholtzKernel hasCompactSupport_helmholtzKernel F).continuous
  have hcont_R : Continuous (convField (helmholtzResidKernel d) F) :=
    (contDiff_convField contDiff_helmholtzResidKernel hasCompactSupport_helmholtzResidKernel F).continuous
  refine ⟨fun x => ?_, fun x => ?_⟩
  · exact congr_fun (Continuous.ext_on hD_dense F.continuous hcont_K fun y hy => (hF y hy).1) x
  · exact congr_fun (Continuous.ext_on hD_dense hcont_R continuous_const fun y hy => (hF y hy).2) x

/-! ### Part 3.3: Joint Gaussian Law of `(F(z), ∂_{v_1} F(z), ..., ∂_{v_k} F(z))` -/

/-- The `(k + 1)`-tuple `(F z, fderiv F z (v 0), ..., fderiv F z (v (k-1)))` in `EuclideanSpace ℝ (Fin (k + 1))`. -/
def gradTuple {d k : ℕ} (z : Space d) (v : Fin k → Space d) (F : Field d) :
    EuclideanSpace ℝ (Fin (k + 1)) :=
  WithLp.toLp 2 (Fin.cons (F z) (fun i : Fin k => fderiv ℝ (F : Space d → ℝ) z (v i)))

/-- Finite-difference approximant to `gradTuple z v F` with step `ε = (n + 1)⁻¹`. -/
def diffTuple {d k : ℕ} (n : ℕ) (z : Space d) (v : Fin k → Space d) (F : Field d) :
    EuclideanSpace ℝ (Fin (k + 1)) :=
  let ε : ℝ := ((n + 1 : ℕ) : ℝ)⁻¹
  WithLp.toLp 2 (Fin.cons (F z) (fun i : Fin k => ε⁻¹ * (F (z + ε • v i) - F z)))

/-- Joint Gaussian law of `(F(z), ∂_{v_0} F(z), ..., ∂_{v_{k-1}} F(z))` for any orthonormal family `v`. -/
theorem map_gradTuple_eq_gaussian {d k : ℕ} (hd : 3 ≤ d)
    {μ : ProbabilityMeasure (Field d)} (hBerry : IsBerryLaw μ)
    (z : Space d) (v : Fin k → Space d) (hv : Orthonormal ℝ v) :
    Measure.map (gradTuple z v) (μ : Measure (Field d)) =
      Measure.map (WithLp.toLp 2)
        (Measure.pi (Fin.cons (gaussianReal 0 1) (fun _ : Fin k => gaussianReal 0 ((d : ℝ≥0)⁻¹)))) := by
  have hd1 : 1 ≤ d := by omega
  have : NeZero d := ⟨by omega⟩
  let ν : Fin (k + 1) → Measure ℝ :=
    Fin.cons (gaussianReal 0 1) (fun _ : Fin k => gaussianReal 0 ((d : ℝ≥0)⁻¹))
  -- Step 1: `diffTuple n z v` is continuous and `diffTuple n z v F → gradTuple z v F` for `μ`-a.e. `F`.
  have hdiff_cont : ∀ n : ℕ, Continuous (diffTuple n z v) := fun n => by
    unfold diffTuple
    refine (PiLp.continuous_toLp 2 _).comp (continuous_pi fun j => ?_)
    refine Fin.cases ?_ (fun i => ?_) j
    · simpa using continuous_eval_const z
    · simp only [Fin.cons_succ]
      exact continuous_const.mul ((continuous_eval_const _).sub (continuous_eval_const z))
  have hae_tendsto : ∀ᵐ F : Field d ∂(μ : Measure (Field d)),
      Tendsto (fun n : ℕ => diffTuple n z v F) atTop (𝓝 (gradTuple z v F)) := by
    filter_upwards [ae_isHelmholtzGlobal_of_berry hd hBerry] with F hF
    have hdiff_F : DifferentiableAt ℝ (F : Space d → ℝ) z :=
      (contDiff_of_isHelmholtzGlobal hF).differentiable (by simp) z
    unfold diffTuple gradTuple
    refine ((PiLp.continuous_toLp 2 _).continuousAt.tendsto).comp ?_
    rw [tendsto_pi_nhds]
    intro j
    refine Fin.cases ?_ (fun i => ?_) j
    · simp
    · simp only [Fin.cons_succ]
      have hline : HasDerivAt (fun s : ℝ => F (z + s • v i)) (fderiv ℝ (F : Space d → ℝ) z (v i)) 0 := by
        have h1 : HasDerivAt (fun s : ℝ => z + s • v i) (v i) 0 := by
          simpa using ((hasDerivAt_id (0 : ℝ)).smul_const (v i)).const_add z
        have hF_at : HasFDerivAt (F : Space d → ℝ) (fderiv ℝ (F : Space d → ℝ) z) (z + (0 : ℝ) • v i) := by
          simpa using hdiff_F.hasFDerivAt
        exact hF_at.comp_hasDerivAt 0 h1
      have hslope := hasDerivAt_iff_tendsto_slope.1 hline
      have hε_tend : Tendsto (fun n : ℕ => ((n + 1 : ℕ) : ℝ)⁻¹) atTop (𝓝[≠] (0 : ℝ)) := by
        rw [tendsto_nhdsWithin_iff]
        refine ⟨tendsto_inv_atTop_zero.comp (tendsto_natCast_atTop_atTop.comp (tendsto_add_atTop_nat 1)),
          Eventually.of_forall fun n => inv_ne_zero (Nat.cast_ne_zero.2 (Nat.succ_ne_zero n))⟩
      have hcomp := hslope.comp hε_tend
      refine hcomp.congr fun n => ?_
      simp [slope_def_field, div_eq_inv_mul]
  have hgrad_aemeas : AEMeasurable (gradTuple z v) (μ : Measure (Field d)) :=
    aemeasurable_of_tendsto_metrizable_ae atTop (fun n => (hdiff_cont n).measurable.aemeasurable) hae_tendsto
  -- Step 2: `HasGaussianLaw (diffTuple n z v) μ` for every `n`.
  have hgauss_n : ∀ n : ℕ, HasGaussianLaw (diffTuple n z v) (μ : Measure (Field d)) := by
    intro n
    let ε : ℝ := ((n + 1 : ℕ) : ℝ)⁻¹
    let I : Finset (Space d) := insert z (Finset.univ.image fun i : Fin k => z + ε • v i)
    have hzI : z ∈ I := Finset.mem_insert_self z _
    have hviI : ∀ i : Fin k, z + ε • v i ∈ I := fun i =>
      Finset.mem_insert_of_mem (Finset.mem_image_of_mem _ (Finset.mem_univ i))
    let L : (I → ℝ) →ₗ[ℝ] EuclideanSpace ℝ (Fin (k + 1)) :=
      { toFun := fun g => WithLp.toLp 2 (Fin.cons (g ⟨z, hzI⟩)
          (fun i : Fin k => ε⁻¹ * (g ⟨z + ε • v i, hviI i⟩ - g ⟨z, hzI⟩)))
        map_add' := fun g₁ g₂ => by
          ext j; refine Fin.cases ?_ (fun i => ?_) j <;> simp [Fin.cons_zero, Fin.cons_succ]; ring
        map_smul' := fun c g => by
          ext j; refine Fin.cases ?_ (fun i => ?_) j <;> simp [Fin.cons_zero, Fin.cons_succ]; ring }
    have hL_cont : Continuous L := LinearMap.continuous_of_finiteDimensional L
    have hfactor : diffTuple n z v = (⟨L, hL_cont⟩ : (I → ℝ) →L[ℝ] EuclideanSpace ℝ (Fin (k + 1))) ∘
        (fun F : Field d => I.restrict (fun x => F x)) := by
      ext F j; refine Fin.cases ?_ (fun i => ?_) j <;> rfl
    rw [hfactor]
    exact (hBerry.1.hasGaussianLaw I).map ⟨L, hL_cont⟩
  -- Step 3: Compare characteristic functions via `Measure.ext_of_charFun`.
  have : IsProbabilityMeasure (Measure.map (gradTuple z v) (μ : Measure (Field d))) :=
    ⟨by rw [Measure.map_apply_of_aemeasurable hgrad_aemeas MeasurableSet.univ, preimage_univ, measure_univ]⟩
  have : ∀ j : Fin (k + 1), IsProbabilityMeasure (ν j) := fun j =>
    Fin.cases (by simp only [ν, Fin.cons_zero]; infer_instance)
      (fun _ => by simp only [ν, Fin.cons_succ]; infer_instance) j
  have : IsProbabilityMeasure (Measure.map (WithLp.toLp 2) (Measure.pi ν)) :=
    ⟨by rw [Measure.map_apply (PiLp.continuous_toLp 2 _).measurable MeasurableSet.univ, preimage_univ, measure_univ]⟩
  refine Measure.ext_of_charFun (funext fun t => ?_)
  -- Step 3a: `charFun (μ.map (diffTuple n z v)) t → charFun (μ.map (gradTuple z v)) t`.
  have hlim_lhs : Tendsto (fun n : ℕ => charFun (Measure.map (diffTuple n z v) (μ : Measure (Field d))) t)
      atTop (𝓝 (charFun (Measure.map (gradTuple z v) (μ : Measure (Field d))) t)) := by
    have hrew_n : ∀ n : ℕ,
        charFun (Measure.map (diffTuple n z v) (μ : Measure (Field d))) t =
        ∫ F : Field d, Complex.exp (↑(inner ℝ (diffTuple n z v F) t) * Complex.I)
          ∂(μ : Measure (Field d)) := fun n => by
      rw [charFun_apply, integral_map (hdiff_cont n).measurable.aemeasurable
        (by fun_prop : Continuous _).aestronglyMeasurable]
    have hrew_lim :
        charFun (Measure.map (gradTuple z v) (μ : Measure (Field d))) t =
        ∫ F : Field d, Complex.exp (↑(inner ℝ (gradTuple z v F) t) * Complex.I)
          ∂(μ : Measure (Field d)) := by
      rw [charFun_apply, integral_map hgrad_aemeas
        (by fun_prop : Continuous _).aestronglyMeasurable]
    simp_rw [hrew_n]; rw [hrew_lim]
    refine tendsto_integral_of_dominated_convergence (fun _ => (1 : ℝ)) ?_ (integrable_const 1) ?_ ?_
    · intro n
      have hcont_c : Continuous (fun y : EuclideanSpace ℝ (Fin (k + 1)) =>
          Complex.exp (↑(inner ℝ y t) * Complex.I)) := by fun_prop
      exact (hcont_c.comp (hdiff_cont n)).aestronglyMeasurable
    · refine fun n => ae_of_all _ fun F => ?_
      rw [Complex.norm_exp_ofReal_mul_I]
    · filter_upwards [hae_tendsto] with F hF
      have hcont : Continuous (fun y : EuclideanSpace ℝ (Fin (k + 1)) =>
          Complex.exp (↑(inner ℝ y t) * Complex.I)) := by fun_prop
      exact hcont.continuousAt.tendsto.comp hF
  -- Step 3b: Explicit formula + limit of `charFun (μ.map (diffTuple n z v)) t`.
  have hlim_rhs : Tendsto (fun n : ℕ => charFun (Measure.map (diffTuple n z v) (μ : Measure (Field d))) t)
      atTop (𝓝 (charFun (Measure.map (WithLp.toLp 2) (Measure.pi ν)) t)) := by
    have hchar_pi : charFun (Measure.map (WithLp.toLp 2) (Measure.pi ν)) t =
        Complex.exp (-(↑((t 0) ^ 2 + (∑ i : Fin k, (t i.succ) ^ 2) / (d : ℝ)) / 2)) := by
      rw [charFun_pi, Fin.prod_univ_succ]
      simp only [ν, Fin.cons_zero, Fin.cons_succ, charFun_gaussianReal, Complex.ofReal_zero,
        mul_zero, zero_mul, zero_sub, NNReal.coe_one, NNReal.coe_inv, NNReal.coe_natCast]
      rw [← Complex.exp_sum, ← Complex.exp_add]
      congr 1
      push_cast
      rw [Finset.sum_neg_distrib, ← Finset.sum_div, ← Finset.mul_sum]
      ring
    rw [hchar_pi]
    -- Express `charFun (μ.map (diffTuple n z v)) t` via `HasGaussianLaw.charFun_map_eq`.
    have hcf_n : ∀ n : ℕ, charFun (Measure.map (diffTuple n z v) (μ : Measure (Field d))) t =
        Complex.exp (-(↑(Var[fun F : Field d => inner ℝ t (diffTuple n z v F); (μ : Measure (Field d))]) / 2)) := by
      intro n
      rw [(hgauss_n n).charFun_map_eq t]
      have hmean0 : ∫ F : Field d, inner ℝ t (diffTuple n z v F) ∂(μ : Measure (Field d)) = 0 := by
        let ε : ℝ := ((n + 1 : ℕ) : ℝ)⁻¹
        have hexp : (fun F : Field d => inner ℝ t (diffTuple n z v F)) =
            fun F => t 0 * F z + ∑ i : Fin k, t i.succ * ε⁻¹ * (F (z + ε • v i) - F z) := by
          ext F
          rw [EuclideanSpace.inner_eq_star_dotProduct, dotProduct, Fin.sum_univ_succ]
          simp only [star_trivial, diffTuple, WithLp.ofLp_toLp, Fin.cons_zero, Fin.cons_succ]
          rw [mul_comm (F z) (t 0)]
          congr 1
          refine Finset.sum_congr rfl fun i _ => by dsimp only [ε]; ring
        rw [hexp]
        have hint0 : Integrable (fun F : Field d => t 0 * F z) (μ : Measure (Field d)) :=
          (berry_integrable_eval hBerry z).const_mul (t 0)
        have hint_i : ∀ i : Fin k, Integrable
            (fun F : Field d => t i.succ * ε⁻¹ * (F (z + ε • v i) - F z)) (μ : Measure (Field d)) := fun i =>
          ((berry_integrable_eval hBerry _).sub (berry_integrable_eval hBerry z)).const_mul _
        rw [integral_add hint0 (integrable_finsetSum _ fun i _ => hint_i i),
          integral_const_mul, hBerry.2.1 z, mul_zero, zero_add,
          integral_finsetSum _ fun i _ => hint_i i]
        refine Finset.sum_eq_zero fun i _ => ?_
        rw [integral_const_mul, integral_sub (berry_integrable_eval hBerry _) (berry_integrable_eval hBerry z),
          hBerry.2.1, hBerry.2.1, sub_self, mul_zero]
      rw [hmean0]; simp
    simp_rw [hcf_n]
    -- Show variance tends to `(t 0)^2 + (∑ i, (t i.succ)^2) / d` using the `cos(a-b)` identity!
    have hvar_tend : Tendsto (fun n : ℕ =>
        Var[fun F : Field d => inner ℝ t (diffTuple n z v F); (μ : Measure (Field d))])
        atTop (𝓝 ((t 0) ^ 2 + (∑ i : Fin k, (t i.succ) ^ 2) / (d : ℝ))) := by
      -- For each `n`, write `Var[inner ℝ t (diffTuple n z v ·); μ] = ∫ θ, (A_n θ ^ 2 + B_n θ ^ 2) ∂σ`.
      let A : ℕ → Metric.sphere (0 : Space d) 1 → ℝ := fun n θ =>
        let ε : ℝ := ((n + 1 : ℕ) : ℝ)⁻¹
        t 0 + ∑ i : Fin k, t i.succ * ε⁻¹ * (Real.cos (ε * inner ℝ (v i) (θ : Space d)) - 1)
      let B : ℕ → Metric.sphere (0 : Space d) 1 → ℝ := fun n θ =>
        let ε : ℝ := ((n + 1 : ℕ) : ℝ)⁻¹
        ∑ i : Fin k, t i.succ * ε⁻¹ * Real.sin (ε * inner ℝ (v i) (θ : Space d))
      have hvar_eq : ∀ n : ℕ,
          Var[fun F : Field d => inner ℝ t (diffTuple n z v F); (μ : Measure (Field d))] =
          ∫ θ : Metric.sphere (0 : Space d) 1, (A n θ ^ 2 + B n θ ^ 2) ∂sphereProbability d := by
        intro n
        let ε : ℝ := ((n + 1 : ℕ) : ℝ)⁻¹
        have haemeas_lin : AEMeasurable (fun F : Field d => inner ℝ t (diffTuple n z v F))
            (μ : Measure (Field d)) :=
          ((continuous_const.inner (hdiff_cont n)).measurable).aemeasurable
        rw [variance_eq_integral haemeas_lin]
        -- Mean is 0 (re-derive cleanly via `hBerry.2.1`).
        have hexp : ∀ F : Field d, inner ℝ t (diffTuple n z v F) =
            t 0 * F z + ∑ i : Fin k, (t i.succ * ε⁻¹) * (F (z + ε • v i) - F z) := fun F => by
          rw [EuclideanSpace.inner_eq_star_dotProduct, dotProduct, Fin.sum_univ_succ]
          simp only [star_trivial, diffTuple, WithLp.ofLp_toLp, Fin.cons_zero, Fin.cons_succ]
          have h1 : F z * t 0 = t 0 * F z := mul_comm _ _
          rw [h1]; congr 1
          refine Finset.sum_congr rfl fun i _ => by dsimp only [ε]; ring
        have hmean0 : ∫ F : Field d, inner ℝ t (diffTuple n z v F) ∂(μ : Measure (Field d)) = 0 := by
          simp_rw [hexp]
          have hint0 : Integrable (fun F : Field d => t 0 * F z) (μ : Measure (Field d)) :=
            (berry_integrable_eval hBerry z).const_mul (t 0)
          have hint_i : ∀ i : Fin k, Integrable
              (fun F : Field d => (t i.succ * ε⁻¹) * (F (z + ε • v i) - F z)) (μ : Measure (Field d)) := fun i =>
            ((berry_integrable_eval hBerry _).sub (berry_integrable_eval hBerry z)).const_mul _
          rw [integral_add hint0 (integrable_finsetSum _ fun i _ => hint_i i),
            integral_const_mul, hBerry.2.1 z, mul_zero, zero_add,
            integral_finsetSum _ fun i _ => hint_i i]
          refine Finset.sum_eq_zero fun i _ => ?_
          rw [integral_const_mul, integral_sub (berry_integrable_eval hBerry _) (berry_integrable_eval hBerry z),
            hBerry.2.1, hBerry.2.1, sub_self, mul_zero]
        simp_rw [hmean0, sub_zero]
        -- Write as finite sum `∑ m : Fin (k + 1), c m * Δ_m F` and expand the square!
        let pts : Fin (k + 1) → Space d := Fin.cons z (fun i => z + ε • v i)
        let cfs : Fin (k + 1) → ℝ := Fin.cons (t 0 - ∑ i : Fin k, t i.succ * ε⁻¹) (fun i => t i.succ * ε⁻¹)
        have hlin_eq : ∀ F : Field d, inner ℝ t (diffTuple n z v F) =
            ∑ m : Fin (k + 1), cfs m * F (pts m) := fun F => by
          rw [hexp F, Fin.sum_univ_succ]
          simp only [cfs, pts, Fin.cons_zero, Fin.cons_succ, sub_mul, Finset.sum_mul,
            mul_sub, Finset.sum_sub_distrib]
          ring
        simp_rw [hlin_eq, sq, Finset.sum_mul, Finset.mul_sum]
        have hint_ml : ∀ m l : Fin (k + 1),
            Integrable (fun F : Field d => cfs m * F (pts m) * (cfs l * F (pts l)))
              (μ : Measure (Field d)) := fun m l => by
          have heq : (fun F : Field d => cfs m * F (pts m) * (cfs l * F (pts l))) =
              fun F => (cfs m * cfs l) * (F (pts m) * F (pts l)) := by ext F; ring
          rw [heq]; exact (berry_integrable_mul_eval hBerry _ _).const_mul _
        rw [integral_finsetSum _ fun m _ => integrable_finsetSum _ fun l _ => hint_ml m l]
        have hinner_ml : ∀ m : Fin (k + 1),
            ∫ F : Field d, ∑ l : Fin (k + 1), cfs m * F (pts m) * (cfs l * F (pts l))
              ∂(μ : Measure (Field d)) =
            ∑ l : Fin (k + 1), (cfs m * cfs l) * berryCovariance (pts m) (pts l) := fun m => by
          rw [integral_finsetSum _ fun l _ => hint_ml m l]
          refine Finset.sum_congr rfl fun l _ => ?_
          have heq : (fun F : Field d => cfs m * F (pts m) * (cfs l * F (pts l))) =
              fun F => (cfs m * cfs l) * (F (pts m) * F (pts l)) := by ext F; ring
          rw [heq, integral_const_mul, hBerry.2.2]
        simp_rw [hinner_ml]
        -- Pull the `sphereProbability` integral out using `cos(a - b) = cos a cos b + sin a sin b`!
        let off : Fin (k + 1) → Space d := Fin.cons 0 (fun i => ε • v i)
        have hpts_sub : ∀ m l : Fin (k + 1), pts m - pts l = off m - off l := fun m l => by
          refine Fin.cases ?_ (fun i => ?_) m <;> refine Fin.cases ?_ (fun j => ?_) l <;>
            simp [pts, off]
        have hcov_trig : ∀ m l : Fin (k + 1),
            (cfs m * cfs l) * berryCovariance (pts m) (pts l) =
            ∫ θ : Metric.sphere (0 : Space d) 1,
              ((cfs m * Real.cos (inner ℝ (off m) (θ : Space d))) *
                (cfs l * Real.cos (inner ℝ (off l) (θ : Space d))) +
               (cfs m * Real.sin (inner ℝ (off m) (θ : Space d))) *
                (cfs l * Real.sin (inner ℝ (off l) (θ : Space d)))) ∂sphereProbability d := fun m l => by
          unfold berryCovariance
          rw [← integral_const_mul]
          congr 1; ext θ
          rw [hpts_sub m l, inner_sub_left, Real.cos_sub]
          ring
        simp_rw [hcov_trig]
        have hint_trig : ∀ m l : Fin (k + 1),
            Integrable (fun θ : Metric.sphere (0 : Space d) 1 =>
              ((cfs m * Real.cos (inner ℝ (off m) (θ : Space d))) *
                (cfs l * Real.cos (inner ℝ (off l) (θ : Space d))) +
               (cfs m * Real.sin (inner ℝ (off m) (θ : Space d))) *
                (cfs l * Real.sin (inner ℝ (off l) (θ : Space d))))) (sphereProbability d) := fun m l =>
          (by fun_prop : Continuous _).integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
        simp_rw [← integral_finsetSum _ fun l _ => hint_trig _ l]
        rw [← integral_finsetSum _ fun m _ => integrable_finsetSum _ fun l _ => hint_trig m l]
        congr 1; ext θ
        have hA_eq : ∑ m : Fin (k + 1), cfs m * Real.cos (inner ℝ (off m) (θ : Space d)) = A n θ := by
          rw [Fin.sum_univ_succ]
          simp only [cfs, off, Fin.cons_zero, Fin.cons_succ, inner_zero_left, Real.cos_zero, mul_one,
            inner_smul_left, RCLike.conj_to_real, A, ε]
          have hsub_sum : ∑ i : Fin k, t i.succ * (((n + 1 : ℕ) : ℝ)⁻¹)⁻¹ *
                (Real.cos ((((n + 1 : ℕ) : ℝ)⁻¹) * inner ℝ (v i) (θ : Space d)) - 1) =
              ∑ i : Fin k, t i.succ * (((n + 1 : ℕ) : ℝ)⁻¹)⁻¹ *
                Real.cos ((((n + 1 : ℕ) : ℝ)⁻¹) * inner ℝ (v i) (θ : Space d)) -
              ∑ i : Fin k, t i.succ * (((n + 1 : ℕ) : ℝ)⁻¹)⁻¹ := by
            rw [← Finset.sum_sub_distrib]
            refine Finset.sum_congr rfl fun i _ => by ring
          linarith
        have hB_eq : ∑ m : Fin (k + 1), cfs m * Real.sin (inner ℝ (off m) (θ : Space d)) = B n θ := by
          rw [Fin.sum_univ_succ]
          simp only [cfs, off, Fin.cons_zero, Fin.cons_succ, inner_zero_left, Real.sin_zero, mul_zero,
            zero_add, inner_smul_left, RCLike.conj_to_real, B, ε]
        rw [← hA_eq, ← hB_eq]
        simp_rw [Finset.sum_mul, Finset.mul_sum, ← Finset.sum_add_distrib]
      simp_rw [hvar_eq]
      -- Dominated convergence on `sphereProbability d`.
      have hlimit_int : ∫ θ : Metric.sphere (0 : Space d) 1,
          ((t 0) ^ 2 + (∑ i : Fin k, t i.succ * inner ℝ (v i) (θ : Space d)) ^ 2) ∂sphereProbability d =
          (t 0) ^ 2 + (∑ i : Fin k, (t i.succ) ^ 2) / (d : ℝ) := by
        let f1 : Metric.sphere (0 : Space d) 1 → ℝ := fun _ => (t 0) ^ 2
        let f2 : Metric.sphere (0 : Space d) 1 → ℝ := fun θ =>
          (∑ i : Fin k, t i.succ * inner ℝ (v i) (θ : Space d)) ^ 2
        rw [integral_add (f := f1) (g := f2) (integrable_const _)
          ((by fun_prop : Continuous _).integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _))]
        dsimp only [f1, f2]
        rw [integral_const, smul_eq_mul, show (sphereProbability d).real univ = 1 by simp, one_mul]
        congr 1
        have hexp_sq : (fun θ : Metric.sphere (0 : Space d) 1 =>
            (∑ i : Fin k, t i.succ * inner ℝ (v i) (θ : Space d)) ^ 2) =
            fun θ : Metric.sphere (0 : Space d) 1 =>
              inner ℝ (∑ i : Fin k, t i.succ • v i) (θ : Space d) *
                inner ℝ (∑ i : Fin k, t i.succ • v i) (θ : Space d) := by
          ext θ
          rw [sq, sum_inner]
          simp only [real_inner_smul_left]
        rw [hexp_sq, integral_sphere_inner_mul_inner hd1]
        congr 1
        rw [sum_inner]
        have hkronecker : ∀ i j : Fin k, inner ℝ (v i) (v j) = if i = j then 1 else 0 :=
          fun i j => orthonormal_iff_ite.1 hv i j
        simp only [inner_sum, real_inner_smul_left, real_inner_smul_right, hkronecker]
        simp [sq]
      rw [← hlimit_int]
      let C : ℝ := |t 0| + ∑ i : Fin k, |t i.succ|
      have hC_nn : 0 ≤ C := add_nonneg (abs_nonneg _) (Finset.sum_nonneg fun _ _ => abs_nonneg _)
      refine tendsto_integral_of_dominated_convergence (fun _ => 2 * C ^ 2) ?_ (integrable_const _) ?_ ?_
      · exact fun n => (by fun_prop : Continuous _).aestronglyMeasurable
      · refine fun n => ae_of_all _ fun θ => ?_
        let ε : ℝ := ((n + 1 : ℕ) : ℝ)⁻¹
        have hε_pos : 0 < ε := by positivity
        have hinner_le : ∀ i : Fin k, |inner ℝ (v i) (θ : Space d)| ≤ 1 := fun i => by
          calc |inner ℝ (v i) (θ : Space d)| ≤ ‖v i‖ * ‖(θ : Space d)‖ := abs_real_inner_le_norm _ _
            _ = 1 := by rw [hv.1 i, mem_sphere_zero_iff_norm.1 θ.2, mul_one]
        have hA_le : |A n θ| ≤ C := by
          dsimp only [A, C]
          calc |t 0 + ∑ i : Fin k, t i.succ * ε⁻¹ * (Real.cos (ε * inner ℝ (v i) (θ : Space d)) - 1)|
              ≤ |t 0| + |∑ i : Fin k, t i.succ * ε⁻¹ * (Real.cos (ε * inner ℝ (v i) (θ : Space d)) - 1)| :=
                abs_add_le _ _
            _ ≤ |t 0| + ∑ i : Fin k, |t i.succ * ε⁻¹ * (Real.cos (ε * inner ℝ (v i) (θ : Space d)) - 1)| :=
                add_le_add le_rfl (Finset.abs_sum_le_sum_abs _ _)
            _ ≤ |t 0| + ∑ i : Fin k, |t i.succ| := by
                refine add_le_add le_rfl (Finset.sum_le_sum fun i _ => ?_)
                rw [abs_mul, abs_mul, abs_inv, abs_of_pos hε_pos]
                have hcos_le : |Real.cos (ε * inner ℝ (v i) (θ : Space d)) - 1| ≤ ε := by
                  have h1 : |Real.cos (ε * inner ℝ (v i) (θ : Space d)) - Real.cos 0| ≤
                      |ε * inner ℝ (v i) (θ : Space d) - 0| := Real.abs_cos_sub_cos_le _ _
                  rw [Real.cos_zero, sub_zero, abs_mul, abs_of_pos hε_pos] at h1
                  exact h1.trans (by nlinarith [hinner_le i])
                calc |t i.succ| * ε⁻¹ * |Real.cos (ε * inner ℝ (v i) (θ : Space d)) - 1|
                    ≤ |t i.succ| * ε⁻¹ * ε := by gcongr
                  _ = |t i.succ| := by rw [mul_assoc, inv_mul_cancel₀ hε_pos.ne', mul_one]
        have hB_le : |B n θ| ≤ C := by
          dsimp only [B, C]
          calc |∑ i : Fin k, t i.succ * ε⁻¹ * Real.sin (ε * inner ℝ (v i) (θ : Space d))|
              ≤ ∑ i : Fin k, |t i.succ * ε⁻¹ * Real.sin (ε * inner ℝ (v i) (θ : Space d))| :=
                Finset.abs_sum_le_sum_abs _ _
            _ ≤ ∑ i : Fin k, |t i.succ| := by
                refine Finset.sum_le_sum fun i _ => ?_
                rw [abs_mul, abs_mul, abs_inv, abs_of_pos hε_pos]
                have hsin_le : |Real.sin (ε * inner ℝ (v i) (θ : Space d))| ≤ ε := by
                  calc |Real.sin (ε * inner ℝ (v i) (θ : Space d))|
                      ≤ |ε * inner ℝ (v i) (θ : Space d)| := Real.abs_sin_le_abs
                    _ = ε * |inner ℝ (v i) (θ : Space d)| := by rw [abs_mul, abs_of_pos hε_pos]
                    _ ≤ ε := by nlinarith [hinner_le i]
                calc |t i.succ| * ε⁻¹ * |Real.sin (ε * inner ℝ (v i) (θ : Space d))|
                    ≤ |t i.succ| * ε⁻¹ * ε := by gcongr
                  _ = |t i.succ| := by rw [mul_assoc, inv_mul_cancel₀ hε_pos.ne', mul_one]
            _ ≤ |t 0| + ∑ i : Fin k, |t i.succ| := le_add_of_nonneg_left (abs_nonneg _)
        rw [Real.norm_of_nonneg (add_nonneg (sq_nonneg _) (sq_nonneg _))]
        have hA2 : A n θ ^ 2 ≤ C ^ 2 := by rw [← sq_abs]; nlinarith [abs_nonneg (A n θ)]
        have hB2 : B n θ ^ 2 ≤ C ^ 2 := by rw [← sq_abs]; nlinarith [abs_nonneg (B n θ)]
        linarith
      · refine ae_of_all _ fun θ => ?_
        have hε_tend : Tendsto (fun n : ℕ => ((n + 1 : ℕ) : ℝ)⁻¹) atTop (𝓝[≠] (0 : ℝ)) := by
          rw [tendsto_nhdsWithin_iff]
          refine ⟨tendsto_inv_atTop_zero.comp (tendsto_natCast_atTop_atTop.comp (tendsto_add_atTop_nat 1)),
            Eventually.of_forall fun n => inv_ne_zero (Nat.cast_ne_zero.2 (Nat.succ_ne_zero n))⟩
        have hA_tend : Tendsto (fun n : ℕ => A n θ) atTop (𝓝 (t 0)) := by
          dsimp only [A]
          have hsum0 : Tendsto (fun n : ℕ => ∑ i : Fin k, t i.succ * (((n + 1 : ℕ) : ℝ)⁻¹)⁻¹ *
              (Real.cos ((((n + 1 : ℕ) : ℝ)⁻¹) * inner ℝ (v i) (θ : Space d)) - 1)) atTop (𝓝 0) := by
            have hsum_zero : Tendsto (fun n : ℕ => ∑ i : Fin k, t i.succ * (((n + 1 : ℕ) : ℝ)⁻¹)⁻¹ *
                (Real.cos ((((n + 1 : ℕ) : ℝ)⁻¹) * inner ℝ (v i) (θ : Space d)) - 1))
                atTop (𝓝 (∑ _i : Fin k, (0 : ℝ))) := by
              refine tendsto_finsetSum _ fun i _ => ?_
              have hcos0 : HasDerivAt Real.cos (-Real.sin 0) (id (0 : ℝ) * inner ℝ (v i) (θ : Space d)) := by
                simpa using Real.hasDerivAt_cos (0 : ℝ)
              have hderiv : HasDerivAt (fun s : ℝ => Real.cos (s * inner ℝ (v i) (θ : Space d))) 0 0 := by
                have hcomp := hcos0.comp 0 ((hasDerivAt_id (0 : ℝ)).mul_const (inner ℝ (v i) (θ : Space d)))
                have h0 : -Real.sin 0 * (1 * inner ℝ (v i) (θ : Space d)) = 0 := by simp
                rw [h0] at hcomp
                exact hcomp
              have hslope := (hasDerivAt_iff_tendsto_slope.1 hderiv).comp hε_tend
              have hmul := hslope.const_mul (t i.succ)
              rw [mul_zero] at hmul
              refine hmul.congr fun n => ?_
              simp [slope_def_field, div_eq_inv_mul, mul_assoc]
            simpa using hsum_zero
          simpa using hsum0.const_add (t 0)
        have hB_tend : Tendsto (fun n : ℕ => B n θ) atTop
            (𝓝 (∑ i : Fin k, t i.succ * inner ℝ (v i) (θ : Space d))) := by
          dsimp only [B]
          refine tendsto_finsetSum _ fun i _ => ?_
          have hsin0 : HasDerivAt Real.sin (Real.cos 0) (id (0 : ℝ) * inner ℝ (v i) (θ : Space d)) := by
            simpa using Real.hasDerivAt_sin (0 : ℝ)
          have hderiv : HasDerivAt (fun s : ℝ => Real.sin (s * inner ℝ (v i) (θ : Space d)))
              (inner ℝ (v i) (θ : Space d)) 0 := by
            have hcomp := hsin0.comp 0 ((hasDerivAt_id (0 : ℝ)).mul_const (inner ℝ (v i) (θ : Space d)))
            have hval : Real.cos 0 * (1 * inner ℝ (v i) (θ : Space d)) = inner ℝ (v i) (θ : Space d) := by simp
            rw [hval] at hcomp
            exact hcomp
          have hslope := (hasDerivAt_iff_tendsto_slope.1 hderiv).comp hε_tend
          have hmul := hslope.const_mul (t i.succ)
          refine hmul.congr fun n => ?_
          simp [slope_def_field, div_eq_inv_mul, mul_assoc]
        exact (hA_tend.pow 2).add (hB_tend.pow 2)
    have hcont_exp : Continuous (fun r : ℝ => Complex.exp (-(↑r / 2))) := by fun_prop
    exact hcont_exp.continuousAt.tendsto.comp hvar_tend
  exact tendsto_nhds_unique hlim_lhs hlim_rhs

/-- Gaussian 1D interval bound: `gaussianReal 0 v (Icc (-a) a) ≤ ENNReal.ofReal (2 * a / √v)` for `v > 0`. -/
lemma gaussianReal_Icc_le {v : ℝ≥0} (hv : v ≠ 0) {a : ℝ} (ha : 0 ≤ a) :
    gaussianReal 0 v (Icc (-a) a) ≤ ENNReal.ofReal (2 * a / Real.sqrt (v : ℝ)) := by
  rw [gaussianReal_apply_eq_integral 0 hv]
  refine ENNReal.ofReal_le_ofReal ?_
  have hv_pos : (0 : ℝ) < (v : ℝ) := NNReal.coe_pos.2 (pos_iff_ne_zero.2 hv)
  have hpdf_le : ∀ x : ℝ, gaussianPDFReal 0 v x ≤ (Real.sqrt (v : ℝ))⁻¹ := fun x => by
    rw [gaussianPDFReal_def]
    have hexp_le : Real.exp (-(x - 0) ^ 2 / (2 * (v : ℝ))) ≤ 1 :=
      Real.exp_le_one_iff.2 (div_nonpos_of_nonpos_of_nonneg (by nlinarith) (by positivity))
    have hpi : (1 : ℝ) ≤ 2 * Real.pi := by linarith [Real.pi_gt_three]
    have hsqrt_ge : Real.sqrt (v : ℝ) ≤ Real.sqrt (2 * Real.pi * (v : ℝ)) :=
      Real.sqrt_le_sqrt (by nlinarith)
    have hinv_le : (Real.sqrt (2 * Real.pi * (v : ℝ)))⁻¹ ≤ (Real.sqrt (v : ℝ))⁻¹ :=
      inv_anti₀ (Real.sqrt_pos.2 hv_pos) hsqrt_ge
    have hnn : 0 ≤ (Real.sqrt (2 * Real.pi * (v : ℝ)))⁻¹ := by positivity
    nlinarith
  calc ∫ x in Icc (-a) a, gaussianPDFReal 0 v x
      ≤ ∫ _ in Icc (-a) a, (Real.sqrt (v : ℝ))⁻¹ := by
        refine setIntegral_mono_on ?_ (integrableOn_const (by exact measure_Icc_lt_top.ne))
          measurableSet_Icc fun x _ => hpdf_le x
        exact (Continuous.continuousOn (by unfold gaussianPDFReal; fun_prop)).integrableOn_compact isCompact_Icc
    _ = volume.real (Icc (-a) a) * (Real.sqrt (v : ℝ))⁻¹ := by rw [setIntegral_const, smul_eq_mul]
    _ = 2 * a / Real.sqrt (v : ℝ) := by
        rw [Real.volume_real_Icc_of_le (by linarith), div_eq_mul_inv]; ring

lemma aemeasurable_gradTuple {d k : ℕ} (hd : 3 ≤ d)
    {μ : ProbabilityMeasure (Field d)} (hBerry : IsBerryLaw μ)
    (z : Space d) (v : Fin k → Space d) :
    AEMeasurable (gradTuple z v) (μ : Measure (Field d)) := by
  have hdiff_cont : ∀ n : ℕ, Continuous (diffTuple n z v) := fun n => by
    unfold diffTuple
    refine (PiLp.continuous_toLp 2 _).comp (continuous_pi fun j => ?_)
    refine Fin.cases ?_ (fun i => ?_) j
    · simpa using continuous_eval_const z
    · simp only [Fin.cons_succ]
      exact continuous_const.mul ((continuous_eval_const _).sub (continuous_eval_const z))
  have hae_tendsto : ∀ᵐ F : Field d ∂(μ : Measure (Field d)),
      Tendsto (fun n : ℕ => diffTuple n z v F) atTop (𝓝 (gradTuple z v F)) := by
    filter_upwards [ae_isHelmholtzGlobal_of_berry hd hBerry] with F hF
    have hdiff_F : DifferentiableAt ℝ (F : Space d → ℝ) z :=
      (contDiff_of_isHelmholtzGlobal hF).differentiable (by simp) z
    unfold diffTuple gradTuple
    refine ((PiLp.continuous_toLp 2 _).continuousAt.tendsto).comp ?_
    rw [tendsto_pi_nhds]
    intro j
    refine Fin.cases ?_ (fun i => ?_) j
    · simp
    · simp only [Fin.cons_succ]
      have hline : HasDerivAt (fun s : ℝ => F (z + s • v i)) (fderiv ℝ (F : Space d → ℝ) z (v i)) 0 := by
        have h1 : HasDerivAt (fun s : ℝ => z + s • v i) (v i) 0 := by
          simpa using ((hasDerivAt_id (0 : ℝ)).smul_const (v i)).const_add z
        have hF_at : HasFDerivAt (F : Space d → ℝ) (fderiv ℝ (F : Space d → ℝ) z) (z + (0 : ℝ) • v i) := by
          simpa using hdiff_F.hasFDerivAt
        exact hF_at.comp_hasDerivAt 0 h1
      have hslope := hasDerivAt_iff_tendsto_slope.1 hline
      have hε_tend : Tendsto (fun n : ℕ => ((n + 1 : ℕ) : ℝ)⁻¹) atTop (𝓝[≠] (0 : ℝ)) := by
        rw [tendsto_nhdsWithin_iff]
        refine ⟨tendsto_inv_atTop_zero.comp (tendsto_natCast_atTop_atTop.comp (tendsto_add_atTop_nat 1)),
          Eventually.of_forall fun n => inv_ne_zero (Nat.cast_ne_zero.2 (Nat.succ_ne_zero n))⟩
      have hcomp := hslope.comp hε_tend
      refine hcomp.congr fun n => ?_
      simp [slope_def_field, div_eq_inv_mul]
  exact aemeasurable_of_tendsto_metrizable_ae atTop (fun n => (hdiff_cont n).measurable.aemeasurable) hae_tendsto

/-- **Joint Gaussian box probability bound** for `(F(z), ∂_{v_0} F(z), ..., ∂_{v_{k-1}} F(z))`. -/
theorem berry_joint_gaussian_box_bound {d k : ℕ} (hd : 3 ≤ d)
    {μ : ProbabilityMeasure (Field d)} (hBerry : IsBerryLaw μ)
    (z : Space d) (v : Fin k → Space d) (hv : Orthonormal ℝ v)
    {a b : ℝ} (ha : 0 ≤ a) (hb : 0 ≤ b) :
    (μ : Measure (Field d)) {F : Field d | |F z| ≤ a ∧ ∀ i : Fin k, |fderiv ℝ (F : Space d → ℝ) z (v i)| ≤ b} ≤
      ENNReal.ofReal ((2 * a) * (2 * Real.sqrt (d : ℝ) * b) ^ k) := by
  let ν : Fin (k + 1) → Measure ℝ :=
    Fin.cons (gaussianReal 0 1) (fun _ : Fin k => gaussianReal 0 ((d : ℝ≥0)⁻¹))
  let B : Fin (k + 1) → Set ℝ := Fin.cons (Icc (-a) a) (fun _ : Fin k => Icc (-b) b)
  let S : Set (EuclideanSpace ℝ (Fin (k + 1))) := (WithLp.toLp 2) '' Set.pi univ B
  have hS_meas : MeasurableSet S := by
    have hpre : S = (WithLp.ofLp (p := 2)) ⁻¹' Set.pi univ B := by
      ext y
      simp only [S, mem_image, mem_preimage, mem_univ_pi]
      constructor
      · rintro ⟨x, hx, rfl⟩; exact hx
      · intro hy; exact ⟨y.ofLp, hy, rfl⟩
    rw [hpre]
    exact (MeasurableSet.univ_pi fun j => by
      refine Fin.cases ?_ (fun _ => ?_) j <;> dsimp [B] <;> exact measurableSet_Icc).preimage
      (PiLp.continuous_ofLp 2 _).measurable
  have hsub : {F : Field d | |F z| ≤ a ∧ ∀ i : Fin k, |fderiv ℝ (F : Space d → ℝ) z (v i)| ≤ b} ⊆
      gradTuple z v ⁻¹' S := by
    intro F hF
    refine ⟨Fin.cons (F z) (fun i => fderiv ℝ (F : Space d → ℝ) z (v i)), ?_, rfl⟩
    intro j _
    refine Fin.cases ?_ (fun i => ?_) j
    · simp only [B, Fin.cons_zero, mem_Icc]; exact abs_le.1 hF.1
    · simp only [B, Fin.cons_succ, mem_Icc]; exact abs_le.1 (hF.2 i)
  have hgrad_aemeas : AEMeasurable (gradTuple z v) (μ : Measure (Field d)) :=
    aemeasurable_gradTuple hd hBerry z v
  have : ∀ j : Fin (k + 1), IsProbabilityMeasure (ν j) := fun j =>
    Fin.cases (by simp only [ν, Fin.cons_zero]; infer_instance)
      (fun _ => by simp only [ν, Fin.cons_succ]; infer_instance) j
  calc (μ : Measure (Field d)) {F : Field d | |F z| ≤ a ∧ ∀ i : Fin k, |fderiv ℝ (F : Space d → ℝ) z (v i)| ≤ b}
      ≤ (μ : Measure (Field d)) (gradTuple z v ⁻¹' S) := measure_mono hsub
    _ = Measure.map (gradTuple z v) (μ : Measure (Field d)) S := (Measure.map_apply_of_aemeasurable hgrad_aemeas hS_meas).symm
    _ = Measure.map (WithLp.toLp 2) (Measure.pi ν) S := by
        rw [map_gradTuple_eq_gaussian hd hBerry z v hv]
    _ = (Measure.pi ν) (Set.pi univ B) := by
        rw [Measure.map_apply (PiLp.continuous_toLp 2 _).measurable hS_meas]
        congr 1; ext g
        simp only [S, mem_preimage, mem_image, mem_univ_pi]
        constructor
        · rintro ⟨x, hx, hEq⟩
          have hgx : x = g := by simpa using congrArg WithLp.ofLp hEq
          rwa [← hgx]
        · intro hg; exact ⟨g, hg, rfl⟩
    _ = ∏ j : Fin (k + 1), ν j (B j) := Measure.pi_pi ν B
    _ = gaussianReal 0 1 (Icc (-a) a) * (gaussianReal 0 ((d : ℝ≥0)⁻¹) (Icc (-b) b)) ^ k := by
        rw [Fin.prod_univ_succ]; simp [ν, B]
    _ ≤ ENNReal.ofReal (2 * a / Real.sqrt (1 : ℝ)) *
          (ENNReal.ofReal (2 * b / Real.sqrt (((d : ℝ≥0)⁻¹ : ℝ≥0) : ℝ))) ^ k := by
        have h1 := gaussianReal_Icc_le (v := 1) one_ne_zero ha
        have hd_ne : ((d : ℝ≥0)⁻¹ : ℝ≥0) ≠ 0 := inv_ne_zero (Nat.cast_ne_zero.2 (by omega))
        have h2 := gaussianReal_Icc_le (v := (d : ℝ≥0)⁻¹) hd_ne hb
        exact mul_le_mul' h1 (pow_le_pow_left' h2 k)
    _ = ENNReal.ofReal ((2 * a) * (2 * Real.sqrt (d : ℝ) * b) ^ k) := by
        rw [Real.sqrt_one, div_one, NNReal.coe_inv, NNReal.coe_natCast, Real.sqrt_inv, div_inv_eq_mul,
          ← ENNReal.ofReal_pow (by positivity), ← ENNReal.ofReal_mul (by positivity)]
        congr 2; ring

/-- At any fixed point `z`, `μ {F | F z = 0} = 0`. -/
lemma measure_eval_zero_eq_zero {d : ℕ} (hd : 3 ≤ d)
    {μ : ProbabilityMeasure (Field d)} (hBerry : IsBerryLaw μ) (z : Space d) :
    (μ : Measure (Field d)) {F : Field d | F z = 0} = 0 := by
  have hv : Orthonormal ℝ (Fin.elim0 : Fin 0 → Space d) := by
    refine ⟨fun i => Fin.elim0 i, fun i => Fin.elim0 i⟩
  have h := berry_joint_gaussian_box_bound hd hBerry z Fin.elim0 hv (a := 0) (b := 0) le_rfl le_rfl
  have heq : {F : Field d | F z = 0} =
      {F : Field d | |F z| ≤ 0 ∧ ∀ i : Fin 0, |fderiv ℝ (F : Space d → ℝ) z (Fin.elim0 i)| ≤ 0} := by
    ext F; simp
  rw [heq]
  exact le_antisymm (h.trans (by simp)) bot_le

/-! ### Part 3.4: Taylor Bounds, Explicit `η`-Nets, and Berry Regularity (No Critical Zeros / Transversality) -/

/-- Operator norm of `fderiv (fderiv F) w` is bounded by `‖iteratedFDeriv ℝ 2 F w‖`. -/
lemma norm_fderiv_fderiv_le_iteratedFDeriv_two {d : ℕ} {F : Space d → ℝ} (w : Space d) :
    ‖fderiv ℝ (fderiv ℝ F) w‖ ≤ ‖iteratedFDeriv ℝ 2 F w‖ := by
  refine ContinuousLinearMap.opNorm_le_bound _ (norm_nonneg _) fun u => ?_
  refine ContinuousLinearMap.opNorm_le_bound _ (by positivity) fun v => ?_
  have h1 : (fderiv ℝ (fderiv ℝ F) w u) v = iteratedFDeriv ℝ 2 F w ![u, v] := by
    rw [iteratedFDeriv_two_apply]; simp
  rw [h1]
  have h2 := (iteratedFDeriv ℝ 2 F w).le_opNorm ![u, v]
  simpa [Fin.prod_univ_two, mul_assoc] using h2

/-- Elementary 2nd-order Taylor remainder bound on an open ball (no Taylor-series library needed). -/
lemma taylor_order_two_ball {d : ℕ} {F : Space d → ℝ} {R M₂ : ℝ} (hM₂ : 0 ≤ M₂)
    (hF : ContDiff ℝ 2 F)
    (hbound : ∀ w ∈ Metric.ball (0 : Space d) R, ‖iteratedFDeriv ℝ 2 F w‖ ≤ M₂)
    {y z : Space d} (hy : y ∈ Metric.ball (0 : Space d) R) (hz : z ∈ Metric.ball (0 : Space d) R) :
    |F z - F y - fderiv ℝ F y (z - y)| ≤ M₂ * ‖z - y‖ ^ 2 := by
  have hconv : Convex ℝ (Metric.ball (0 : Space d) R) := convex_ball 0 R
  have hdiff_df : ∀ w ∈ Metric.ball (0 : Space d) R, DifferentiableAt ℝ (fderiv ℝ F) w := fun w _ =>
    (hF.fderiv_right (by norm_num)).differentiable one_ne_zero w
  have hdf_lip : ∀ t ∈ Icc (0 : ℝ) 1,
      ‖fderiv ℝ F (y + t • (z - y)) - fderiv ℝ F y‖ ≤ M₂ * ‖z - y‖ := by
    intro t ht
    have hmem : y + t • (z - y) ∈ Metric.ball (0 : Space d) R := by
      have heq : y + t • (z - y) = (1 - t) • y + t • z := by module
      rw [heq]
      exact hconv hy hz (by linarith [ht.2]) ht.1 (by ring)
    have h1 := Convex.norm_image_sub_le_of_norm_fderiv_le (f := fderiv ℝ F) hdiff_df
      (fun w hw => (norm_fderiv_fderiv_le_iteratedFDeriv_two w).trans (hbound w hw))
      hconv hy hmem
    rw [add_sub_cancel_left, norm_smul, Real.norm_of_nonneg ht.1] at h1
    have ht_le : t * ‖z - y‖ ≤ ‖z - y‖ := by nlinarith [ht.2, norm_nonneg (z - y)]
    exact h1.trans (mul_le_mul_of_nonneg_left ht_le hM₂)
  let g : ℝ → ℝ := fun t => F (y + t • (z - y)) - t * fderiv ℝ F y (z - y)
  have hg_deriv : ∀ t : ℝ, HasDerivAt g
      ((fderiv ℝ F (y + t • (z - y)) - fderiv ℝ F y) (z - y)) t := fun t => by
    have hline : HasDerivAt (fun s : ℝ => y + s • (z - y)) (z - y) t := by
      simpa using ((hasDerivAt_id t).smul_const (z - y)).const_add y
    have h1 : HasDerivAt (fun s : ℝ => F (y + s • (z - y))) (fderiv ℝ F (y + t • (z - y)) (z - y)) t :=
      (hF.differentiable (by norm_num) _).hasFDerivAt.comp_hasDerivAt t hline
    have h2 : HasDerivAt (fun s : ℝ => s * fderiv ℝ F y (z - y)) (fderiv ℝ F y (z - y)) t := by
      simpa using (hasDerivAt_id t).mul_const (fderiv ℝ F y (z - y))
    have hsub : HasDerivAt g (fderiv ℝ F (y + t • (z - y)) (z - y) - fderiv ℝ F y (z - y)) t := h1.sub h2
    rwa [← sub_apply] at hsub
  have hg_cont : ContinuousOn g (Icc 0 1) :=
    fun t _ => (hg_deriv t).continuousAt.continuousWithinAt
  obtain ⟨c, hc, hslope⟩ := exists_hasDerivAt_eq_slope g
    (fun t => (fderiv ℝ F (y + t • (z - y)) - fderiv ℝ F y) (z - y))
    zero_lt_one hg_cont (fun t _ => hg_deriv t)
  rw [sub_zero, div_one] at hslope
  have hdiff_eq : F z - F y - fderiv ℝ F y (z - y) = g 1 - g 0 := by
    simp only [g, one_smul, add_sub_cancel, one_mul, zero_smul, add_zero, zero_mul, sub_zero]; ring
  rw [hdiff_eq, ← hslope]
  have hle1 : |(fderiv ℝ F (y + c • (z - y)) - fderiv ℝ F y) (z - y)| ≤
      ‖fderiv ℝ F (y + c • (z - y)) - fderiv ℝ F y‖ * ‖z - y‖ := by
    simpa [Real.norm_eq_abs] using (fderiv ℝ F (y + c • (z - y)) - fderiv ℝ F y).le_opNorm (z - y)
  have hle2 := hdf_lip c ⟨hc.1.le, hc.2.le⟩
  nlinarith [norm_nonneg (z - y)]

/-- Explicit `η`-net on `Metric.closedBall (0 : Space d) L`. -/
lemma exists_closedBall_net {d : ℕ} (hd : 1 ≤ d) {L η : ℝ} (hL : 0 < L) (hη : 0 < η) :
    ∃ S : Finset (Space d),
      (S.card : ℝ) ≤ (2 * L * Real.sqrt (d : ℝ) / η + 3) ^ d ∧
      ∀ x ∈ Metric.closedBall (0 : Space d) L, ∃ z ∈ S, ‖x - z‖ ≤ η := by
  have hd_pos : (0 : ℝ) < (d : ℝ) := by exact_mod_cast (by omega : 0 < d)
  let N : ℕ := ⌈L * Real.sqrt (d : ℝ) / (2 * η)⌉₊
  have hN_ge1 : 1 ≤ N := Nat.one_le_iff_ne_zero.2 (Nat.ceil_pos.2 (by positivity)).ne'
  have hN_pos : (0 : ℝ) < (N : ℝ) := by exact_mod_cast (by omega : 0 < N)
  let s : ℝ := L / (N : ℝ)
  have hs_pos : 0 < s := by positivity
  let I : Finset ℤ := Finset.Icc (-(N : ℤ)) (N : ℤ)
  let grid : Finset (Fin d → ℤ) := Fintype.piFinset fun _ : Fin d => I
  let toPt : (Fin d → ℤ) → Space d := fun k => WithLp.toLp 2 (fun i => (k i : ℝ) * s)
  refine ⟨grid.image toPt, ?_, ?_⟩
  · have hI_card : I.card = 2 * N + 1 := by
      dsimp only [I]
      rw [Int.card_Icc]
      omega
    have hcard_le : ((grid.image toPt).card : ℝ) ≤ (2 * (N : ℝ) + 1) ^ d := by
      calc ((grid.image toPt).card : ℝ)
          ≤ (grid.card : ℝ) := by exact_mod_cast Finset.card_image_le
        _ = ((∏ _i : Fin d, I.card : ℕ) : ℝ) := by rw [Fintype.card_piFinset]
        _ = (2 * (N : ℝ) + 1) ^ d := by simp [hI_card]
    have hN_le : (N : ℝ) < L * Real.sqrt (d : ℝ) / (2 * η) + 1 :=
      Nat.ceil_lt_add_one (by positivity)
    have hbase : 2 * (N : ℝ) + 1 ≤ 2 * L * Real.sqrt (d : ℝ) / η + 3 := by
      have h1 : 2 * (L * Real.sqrt (d : ℝ) / (2 * η)) = L * Real.sqrt (d : ℝ) / η := by ring
      have h2 : 2 * L * Real.sqrt (d : ℝ) / η = 2 * (L * Real.sqrt (d : ℝ) / η) := by ring
      have hnn : 0 ≤ L * Real.sqrt (d : ℝ) / η := by positivity
      linarith
    exact hcard_le.trans (pow_le_pow_left₀ (by positivity) hbase d)
  · intro x hx
    rw [Metric.mem_closedBall, dist_zero_right] at hx
    let k : Fin d → ℤ := fun i => round (x i / s)
    have hk_mem : k ∈ grid := by
      rw [Fintype.mem_piFinset]
      intro i
      rw [Finset.mem_Icc]
      have hxi0 : |x i| ≤ ‖x‖ := by simpa [Real.norm_eq_abs] using PiLp.norm_apply_le x i
      have hxi : |x i| ≤ L := hxi0.trans hx
      have hdiv_le : |x i / s| ≤ (N : ℝ) := by
        rw [abs_div, abs_of_pos hs_pos]
        dsimp only [s]
        rw [div_div_eq_mul_div, div_le_iff₀ hL]
        nlinarith
      have hround_le : |(k i : ℝ)| ≤ (N : ℝ) := by
        dsimp only [k]
        have habs := abs_sub_round (x i / s)
        have hlt : |(round (x i / s) : ℝ)| < (N : ℝ) + 1 := by
          have h1 : |(round (x i / s) : ℝ)| ≤ |x i / s - (round (x i / s) : ℝ)| + |x i / s| := by
            have := abs_sub_le (round (x i / s) : ℝ) (x i / s) 0
            rw [sub_zero, sub_zero, abs_sub_comm] at this; exact this
          linarith
        have hlt_int : |round (x i / s)| < (N : ℤ) + 1 := by
          have : ((|round (x i / s)| : ℤ) : ℝ) < (((N : ℤ) + 1 : ℤ) : ℝ) := by
            push_cast; exact hlt
          exact_mod_cast this
        have hle_int : |round (x i / s)| ≤ (N : ℤ) := by omega
        exact_mod_cast hle_int
      have hle_int : |k i| ≤ (N : ℤ) := by exact_mod_cast hround_le
      exact abs_le.1 hle_int
    refine ⟨toPt k, Finset.mem_image_of_mem toPt hk_mem, ?_⟩
    have hcoord : ∀ i : Fin d, |x i - (toPt k) i| ≤ η / Real.sqrt (d : ℝ) := fun i => by
      dsimp only [toPt, k]
      have h1 : |x i - (round (x i / s) : ℝ) * s| = |x i / s - (round (x i / s) : ℝ)| * s := by
        have heq : x i - (round (x i / s) : ℝ) * s = (x i / s - (round (x i / s) : ℝ)) * s := by
          field_simp [hs_pos.ne']
        rw [heq, abs_mul, abs_of_pos hs_pos]
      rw [h1]
      have h2 := abs_sub_round (x i / s)
      have hs_le : (1 / 2 : ℝ) * s ≤ η / Real.sqrt (d : ℝ) := by
        dsimp only [s]
        have hN_ge' : L * Real.sqrt (d : ℝ) ≤ 2 * (N : ℝ) * η := by
          have : L * Real.sqrt (d : ℝ) / (2 * η) * (2 * η) ≤ (N : ℝ) * (2 * η) :=
            mul_le_mul_of_nonneg_right (Nat.le_ceil _) (by positivity)
          rw [div_mul_cancel₀ _ (by positivity)] at this
          linarith
        rw [le_div_iff₀ (Real.sqrt_pos.2 hd_pos)]
        have : (1 / 2 : ℝ) * (L / (N : ℝ)) * Real.sqrt (d : ℝ) = (L * Real.sqrt (d : ℝ)) / (2 * (N : ℝ)) := by ring
        rw [this, div_le_iff₀ (by positivity)]
        linarith
      nlinarith
    have hsq : ‖x - toPt k‖ ^ 2 ≤ η ^ 2 := by
      rw [EuclideanSpace.norm_sq_eq]
      calc ∑ i : Fin d, ‖(x - toPt k) i‖ ^ 2
          ≤ ∑ _i : Fin d, (η / Real.sqrt (d : ℝ)) ^ 2 := by
              refine Finset.sum_le_sum fun i _ => ?_
              rw [PiLp.sub_apply, Real.norm_eq_abs]
              have hci := hcoord i
              nlinarith [abs_nonneg (x i - (toPt k) i)]
        _ = (d : ℝ) * (η / Real.sqrt (d : ℝ)) ^ 2 := by simp
        _ = η ^ 2 := by
              rw [div_pow, Real.sq_sqrt hd_pos.le]
              field_simp [hd_pos.ne']
    have hle : ‖x - toPt k‖ ≤ |η| := by
      rw [← Real.sqrt_sq (norm_nonneg _), ← Real.sqrt_sq_eq_abs]
      exact Real.sqrt_le_sqrt hsq
    rwa [abs_of_pos hη] at hle

/-- Radial projection onto `Metric.sphere 0 R` is `2`-Lipschitz on `{w | R ≤ ‖w‖}`. -/
lemma radialProj_lipschitz {d : ℕ} {R : ℝ} (hR : 0 < R) {w₁ w₂ : Space d}
    (h₁ : R ≤ ‖w₁‖) (h₂ : R ≤ ‖w₂‖) :
    ‖(R / ‖w₁‖) • w₁ - (R / ‖w₂‖) • w₂‖ ≤ 2 * ‖w₁ - w₂‖ := by
  have hw1_pos : 0 < ‖w₁‖ := lt_of_lt_of_le hR h₁
  have hw2_pos : 0 < ‖w₂‖ := lt_of_lt_of_le hR h₂
  have hdecomp : (R / ‖w₁‖) • w₁ - (R / ‖w₂‖) • w₂ =
      (R / ‖w₁‖) • (w₁ - w₂) + (R * (‖w₂‖ - ‖w₁‖) / (‖w₁‖ * ‖w₂‖)) • w₂ := by
    rw [smul_sub, sub_add_eq_add_sub]
    have hcoeff : R / ‖w₁‖ - R * (‖w₂‖ - ‖w₁‖) / (‖w₁‖ * ‖w₂‖) = R / ‖w₂‖ := by
      field_simp [hw1_pos.ne', hw2_pos.ne']; ring
    rw [sub_eq_sub_iff_add_eq_add]
    have h2 : (R / ‖w₁‖) • w₂ = (R / ‖w₂‖) • w₂ + (R * (‖w₂‖ - ‖w₁‖) / (‖w₁‖ * ‖w₂‖)) • w₂ := by
      rw [← add_smul]
      congr 1; field_simp [hw1_pos.ne', hw2_pos.ne']; ring
    rw [h2]; abel
  rw [hdecomp]
  calc ‖(R / ‖w₁‖) • (w₁ - w₂) + (R * (‖w₂‖ - ‖w₁‖) / (‖w₁‖ * ‖w₂‖)) • w₂‖
      ≤ ‖(R / ‖w₁‖) • (w₁ - w₂)‖ + ‖(R * (‖w₂‖ - ‖w₁‖) / (‖w₁‖ * ‖w₂‖)) • w₂‖ := norm_add_le _ _
    _ = (R / ‖w₁‖) * ‖w₁ - w₂‖ + (R / ‖w₁‖) * |‖w₂‖ - ‖w₁‖| := by
        rw [norm_smul, norm_smul, Real.norm_of_nonneg (by positivity), Real.norm_eq_abs,
          abs_div, abs_mul, abs_of_pos hR, abs_of_pos (mul_pos hw1_pos hw2_pos)]
        congr 1
        field_simp [hw1_pos.ne', hw2_pos.ne']
    _ ≤ 1 * ‖w₁ - w₂‖ + 1 * ‖w₁ - w₂‖ := by
        have hratio : R / ‖w₁‖ ≤ 1 := (div_le_one hw1_pos).2 h₁
        have hrev : |‖w₂‖ - ‖w₁‖| ≤ ‖w₁ - w₂‖ := by
          rw [abs_sub_comm]; exact abs_norm_sub_norm_le w₁ w₂
        have h1' : (R / ‖w₁‖) * ‖w₁ - w₂‖ ≤ 1 * ‖w₁ - w₂‖ := by nlinarith [norm_nonneg (w₁ - w₂)]
        have h2' : (R / ‖w₁‖) * |‖w₂‖ - ‖w₁‖| ≤ 1 * ‖w₁ - w₂‖ := by
          nlinarith [abs_nonneg (‖w₂‖ - ‖w₁‖), norm_nonneg (w₁ - w₂)]
        linarith
    _ = 2 * ‖w₁ - w₂‖ := by ring

/-- Explicit `η`-net on the sphere `Metric.sphere (0 : Space d) R` of size `O((R/η)^{d-1})`. -/
lemma exists_sphere_net {d : ℕ} (hd : 1 ≤ d) {R η : ℝ} (hR : 0 < R) (hη : 0 < η) :
    ∃ S : Finset (Space d),
      (∀ z ∈ S, ‖z‖ = R) ∧
      (S.card : ℝ) ≤ 2 * (d : ℝ) * (2 * R * Real.sqrt (d : ℝ) / η + 3) ^ (d - 1) ∧
      ∀ x ∈ Metric.sphere (0 : Space d) R, ∃ z ∈ S, ‖x - z‖ ≤ η := by
  have hd_pos : (0 : ℝ) < (d : ℝ) := by exact_mod_cast (by omega : 0 < d)
  let N : ℕ := ⌈R * Real.sqrt (d : ℝ) / η⌉₊
  have hN_ge1 : 1 ≤ N := Nat.one_le_iff_ne_zero.2 (Nat.ceil_pos.2 (by positivity)).ne'
  have hN_pos : (0 : ℝ) < (N : ℝ) := by exact_mod_cast (by omega : 0 < N)
  let s : ℝ := R / (N : ℝ)
  have hs_pos : 0 < s := by positivity
  let I : Finset ℤ := Finset.Icc (-(N : ℤ)) (N : ℤ)
  -- For each face `(i₀, sgn)` of `[-R, R]^d`, grid the `d - 1` coordinates `j ≠ i₀` and project onto the sphere.
  let facePt (i₀ : Fin d) (sgn : Bool) (k : {j : Fin d // j ≠ i₀} → ℤ) : Space d :=
    let w : Space d := WithLp.toLp 2 (fun j : Fin d =>
      if h : j = i₀ then (if sgn then R else -R) else (k ⟨j, h⟩ : ℝ) * s)
    (R / ‖w‖) • w
  let faceGrid (i₀ : Fin d) : Finset ({j : Fin d // j ≠ i₀} → ℤ) :=
    Fintype.piFinset fun _ => I
  let faceSet (i₀ : Fin d) (sgn : Bool) : Finset (Space d) :=
    (faceGrid i₀).image (facePt i₀ sgn)
  let S : Finset (Space d) :=
    Finset.univ.biUnion fun p : Fin d × Bool => faceSet p.1 p.2
  have hw_ge_R : ∀ (i₀ : Fin d) (sgn : Bool) (k : {j : Fin d // j ≠ i₀} → ℤ),
      R ≤ ‖WithLp.toLp 2 (fun j : Fin d =>
        if h : j = i₀ then (if sgn then R else -R) else (k ⟨j, h⟩ : ℝ) * s)‖ := by
    intro i₀ sgn k
    let w : Space d := WithLp.toLp 2 (fun j : Fin d =>
      if h : j = i₀ then (if sgn then R else -R) else (k ⟨j, h⟩ : ℝ) * s)
    have hcoord := PiLp.norm_apply_le w i₀
    have hval : ‖w i₀‖ = R := by
      dsimp only [w]
      rw [dite_eq_left rfl, Real.norm_eq_abs]
      cases sgn <;> simp [abs_of_pos hR]
    rwa [hval] at hcoord
  refine ⟨S, ?_, ?_, ?_⟩
  · intro z hz
    rw [Finset.mem_biUnion] at hz
    rcases hz with ⟨⟨i₀, sgn⟩, _, hz⟩
    rw [Finset.mem_image] at hz
    rcases hz with ⟨k, _, rfl⟩
    dsimp only [facePt]
    have hw_pos : 0 < ‖WithLp.toLp 2 (fun j : Fin d =>
        if h : j = i₀ then (if sgn then R else -R) else (k ⟨j, h⟩ : ℝ) * s)‖ :=
      lt_of_lt_of_le hR (hw_ge_R i₀ sgn k)
    rw [norm_smul, Real.norm_of_nonneg (by positivity), div_mul_cancel₀ _ hw_pos.ne']
  · have hI_card : I.card = 2 * N + 1 := by
      dsimp only [I]; rw [Int.card_Icc]; omega
    have hface_card : ∀ (i₀ : Fin d) (sgn : Bool),
        ((faceSet i₀ sgn).card : ℝ) ≤ (2 * (N : ℝ) + 1) ^ (d - 1) := fun i₀ sgn => by
      have hsub_card : Fintype.card {j : Fin d // j ≠ i₀} = d - 1 := by
        rw [Fintype.card_subtype_compl, Fintype.card_fin, Fintype.card_unique]
      calc ((faceSet i₀ sgn).card : ℝ)
          ≤ ((faceGrid i₀).card : ℝ) := by exact_mod_cast Finset.card_image_le
        _ = ((∏ _ : {j : Fin d // j ≠ i₀}, I.card : ℕ) : ℝ) := by rw [Fintype.card_piFinset]
        _ = (2 * (N : ℝ) + 1) ^ (d - 1) := by
            rw [Finset.prod_const, Finset.card_univ, hsub_card, hI_card]; push_cast; rfl
    have hS_card : (S.card : ℝ) ≤ 2 * (d : ℝ) * (2 * (N : ℝ) + 1) ^ (d - 1) := by
      calc (S.card : ℝ)
          ≤ ∑ p : Fin d × Bool, ((faceSet p.1 p.2).card : ℝ) := by
              exact_mod_cast Finset.card_biUnion_le
        _ ≤ ∑ _p : Fin d × Bool, (2 * (N : ℝ) + 1) ^ (d - 1) :=
              Finset.sum_le_sum fun p _ => hface_card p.1 p.2
        _ = 2 * (d : ℝ) * (2 * (N : ℝ) + 1) ^ (d - 1) := by
              rw [Finset.sum_const, Finset.card_univ, Fintype.card_prod, Fintype.card_fin,
                Fintype.card_bool, nsmul_eq_mul]
              push_cast; ring
    have hN_le : (N : ℝ) < R * Real.sqrt (d : ℝ) / η + 1 :=
      Nat.ceil_lt_add_one (by positivity)
    have hbase : 2 * (N : ℝ) + 1 ≤ 2 * R * Real.sqrt (d : ℝ) / η + 3 := by
      have h1 : 2 * (R * Real.sqrt (d : ℝ) / η) = 2 * R * Real.sqrt (d : ℝ) / η := by ring
      linarith
    exact hS_card.trans (mul_le_mul_of_nonneg_left (pow_le_pow_left₀ (by positivity) hbase _) (by positivity))
  · intro x hx
    rw [mem_sphere_zero_iff_norm] at hx
    have hfin_ne : (Finset.univ : Finset (Fin d)).Nonempty :=
      ⟨⟨0, by omega⟩, Finset.mem_univ _⟩
    obtain ⟨i₀, _, hi₀_max⟩ := Finset.exists_max_image Finset.univ (fun i : Fin d => |x i|) hfin_ne
    have hxi0_pos : 0 < |x i₀| := by
      by_contra hle
      push Not at hle
      have hx0 : ∀ i : Fin d, x i = 0 := fun i =>
        abs_eq_zero.1 (le_antisymm ((hi₀_max i (Finset.mem_univ i)).trans hle) (abs_nonneg _))
      have hnorm0 : ‖x‖ = 0 := by
        rw [EuclideanSpace.norm_eq]; simp [hx0]
      linarith
    let y : Space d := (R / |x i₀|) • x
    have hy_norm_ge : R ≤ ‖y‖ := by
      dsimp only [y]
      rw [norm_smul, Real.norm_of_nonneg (by positivity), hx]
      have hxi0_le : |x i₀| ≤ R := by
        simpa [Real.norm_eq_abs, hx] using PiLp.norm_apply_le x i₀
      rw [div_mul_eq_mul_div, le_div_iff₀ hxi0_pos]
      nlinarith
    have hy_proj : (R / ‖y‖) • y = x := by
      dsimp only [y]
      rw [norm_smul, Real.norm_of_nonneg (by positivity), hx, smul_smul]
      have h1 : R / (R / |x i₀| * R) * (R / |x i₀|) = 1 := by
        field_simp [hR.ne', hxi0_pos.ne']
      rw [h1, one_smul]
    let sgn : Bool := decide (0 ≤ x i₀)
    have hy_i0 : y i₀ = if sgn then R else -R := by
      dsimp only [y, sgn]
      rw [PiLp.smul_apply, smul_eq_mul]
      by_cases hpos : 0 ≤ x i₀
      · simp only [hpos, decide_true, ↓reduceIte, abs_of_nonneg hpos]
        exact div_mul_cancel₀ R (ne_of_gt (lt_of_le_of_ne hpos (fun h => by rw [← h, abs_zero] at hxi0_pos; exact lt_irrefl 0 hxi0_pos)))
      · push Not at hpos
        simp only [not_le.2 hpos, decide_false, Bool.false_eq_true, ↓reduceIte, abs_of_neg hpos]
        field_simp [hpos.ne]
    have hy_coord_le : ∀ j : Fin d, |y j| ≤ R := fun j => by
      dsimp only [y]
      rw [PiLp.smul_apply, smul_eq_mul, abs_mul, abs_of_pos (by positivity)]
      rw [div_mul_eq_mul_div, div_le_iff₀ hxi0_pos]
      have hj := hi₀_max j (Finset.mem_univ j)
      nlinarith
    let k : {j : Fin d // j ≠ i₀} → ℤ := fun j => round (y j.1 / s)
    have hk_mem : k ∈ faceGrid i₀ := by
      rw [Fintype.mem_piFinset]
      intro j
      rw [Finset.mem_Icc]
      have hdiv_le : |y j.1 / s| ≤ (N : ℝ) := by
        rw [abs_div, abs_of_pos hs_pos]
        dsimp only [s]
        rw [div_div_eq_mul_div, div_le_iff₀ hR]
        nlinarith [hy_coord_le j.1]
      have hround_lt : |(round (y j.1 / s) : ℝ)| < (N : ℝ) + 1 := by
        have h1 : |(round (y j.1 / s) : ℝ)| ≤ |y j.1 / s - (round (y j.1 / s) : ℝ)| + |y j.1 / s| := by
          have := abs_sub_le (round (y j.1 / s) : ℝ) (y j.1 / s) 0
          rw [sub_zero, sub_zero, abs_sub_comm] at this; exact this
        linarith [abs_sub_round (y j.1 / s)]
      have hle_int : |k j| ≤ (N : ℤ) := by
        have hlt_int : |round (y j.1 / s)| < (N : ℤ) + 1 := by
          have : ((|round (y j.1 / s)| : ℤ) : ℝ) < (((N : ℤ) + 1 : ℤ) : ℝ) := by push_cast; exact hround_lt
          exact_mod_cast this
        dsimp only [k]; omega
      exact abs_le.1 hle_int
    let w : Space d := WithLp.toLp 2 (fun j : Fin d =>
      if h : j = i₀ then (if sgn then R else -R) else (k ⟨j, h⟩ : ℝ) * s)
    refine ⟨facePt i₀ sgn k, Finset.mem_biUnion.2 ⟨(i₀, sgn), Finset.mem_univ _, Finset.mem_image_of_mem _ hk_mem⟩, ?_⟩
    have hyw_le : ‖y - w‖ ≤ η / 2 := by
      have hcoord : ∀ j : Fin d, |y j - w j| ≤ η / (2 * Real.sqrt (d : ℝ)) := fun j => by
        dsimp only [w]
        by_cases hj : j = i₀
        · subst hj; rw [dite_eq_left rfl, hy_i0, sub_self, abs_zero]; positivity
        · rw [dite_eq_right hj]
          have h1 : |y j - (k ⟨j, hj⟩ : ℝ) * s| = |y j / s - (round (y j / s) : ℝ)| * s := by
            have heq : y j - (k ⟨j, hj⟩ : ℝ) * s = (y j / s - (round (y j / s) : ℝ)) * s := by
              dsimp only [k]; field_simp [hs_pos.ne']
            rw [heq, abs_mul, abs_of_pos hs_pos]
          rw [h1]
          have hs_le : (1 / 2 : ℝ) * s ≤ η / (2 * Real.sqrt (d : ℝ)) := by
            dsimp only [s]
            have hN_ge : R * Real.sqrt (d : ℝ) ≤ (N : ℝ) * η := by
              have := mul_le_mul_of_nonneg_right (Nat.le_ceil (R * Real.sqrt (d : ℝ) / η)) hη.le
              rwa [div_mul_cancel₀ _ hη.ne'] at this
            rw [le_div_iff₀ (by positivity)]
            have : (1 / 2 : ℝ) * (R / (N : ℝ)) * (2 * Real.sqrt (d : ℝ)) = R * Real.sqrt (d : ℝ) / (N : ℝ) := by ring
            rw [this, div_le_iff₀ hN_pos]
            linarith
          nlinarith [abs_sub_round (y j / s)]
      have hsq : ‖y - w‖ ^ 2 ≤ (η / 2) ^ 2 := by
        rw [EuclideanSpace.norm_sq_eq]
        calc ∑ j : Fin d, ‖(y - w) j‖ ^ 2
            ≤ ∑ _j : Fin d, (η / (2 * Real.sqrt (d : ℝ))) ^ 2 := by
                refine Finset.sum_le_sum fun j _ => ?_
                rw [PiLp.sub_apply, Real.norm_eq_abs]
                have hcj := hcoord j
                nlinarith [abs_nonneg (y j - w j)]
          _ = (d : ℝ) * (η / (2 * Real.sqrt (d : ℝ))) ^ 2 := by simp
          _ = (η / 2) ^ 2 := by
                rw [div_pow, mul_pow, Real.sq_sqrt hd_pos.le]
                field_simp [hd_pos.ne']
      have hle : ‖y - w‖ ≤ |η / 2| := by
        rw [← Real.sqrt_sq (norm_nonneg _), ← Real.sqrt_sq_eq_abs]
        exact Real.sqrt_le_sqrt hsq
      rwa [abs_of_pos (by positivity)] at hle
    calc ‖x - facePt i₀ sgn k‖
        = ‖(R / ‖y‖) • y - (R / ‖w‖) • w‖ := by rw [hy_proj]
      _ ≤ 2 * ‖y - w‖ := radialProj_lipschitz hR hy_norm_ge (hw_ge_R i₀ sgn k)
      _ ≤ η := by linarith

/-- Existence of an orthonormal `(d - 1)`-frame orthogonal to a nonzero vector `z : Space d`. -/
lemma exists_tangent_orthonormal {d : ℕ} (hd : 1 ≤ d) {z : Space d} (hz : z ≠ 0) :
    ∃ v : Fin (d - 1) → Space d, Orthonormal ℝ v ∧ ∀ i : Fin (d - 1), inner ℝ (v i) z = 0 := by
  let K : Submodule ℝ (Space d) := Submodule.span ℝ {z}
  have hfin_K : Module.finrank ℝ K = 1 := finrank_span_singleton hz
  have hfin_add := Submodule.finrank_add_finrank_orthogonal K
  rw [hfin_K, finrank_euclideanSpace_fin] at hfin_add
  have hfin_perp : Module.finrank ℝ Kᗮ = d - 1 := by omega
  let b := (stdOrthonormalBasis ℝ Kᗮ).reindex (finCongr hfin_perp)
  refine ⟨fun i => (b i : Space d), ?_, ?_⟩
  · refine ⟨fun i => ?_, fun i j hij => ?_⟩
    · exact b.orthonormal.1 i
    · exact b.orthonormal.2 hij
  · intro i
    have hmem : (b i : Space d) ∈ Kᗮ := (b i).2
    have hinner := (Submodule.mem_orthogonal K _).1 hmem z (Submodule.subset_span (Set.mem_singleton z))
    rwa [real_inner_comm] at hinner

/-- **No critical zeros on closed balls** almost surely under the Berry law. -/
theorem ae_no_critical_zeros_on_closedBall {d : ℕ} (hd : 3 ≤ d)
    {μ : ProbabilityMeasure (Field d)} (hBerry : IsBerryLaw μ) {L : ℝ} (hL : 0 < L) :
    (μ : Measure (Field d)) {F : Field d | IsHelmholtzGlobal F ∧
      ∃ y ∈ Metric.closedBall (0 : Space d) L, F y = 0 ∧ fderiv ℝ (F : Space d → ℝ) y = 0} = 0 := by
  have hd1 : 1 ≤ d := by omega
  -- Decompose over `M : ℕ` bounding `‖DF‖ + ‖D²F‖` on `ball 0 (L + 2)`.
  let A (M : ℕ) : Set (Field d) :=
    {F : Field d | IsHelmholtzGlobal F ∧
      (∀ w ∈ Metric.ball (0 : Space d) (L + 2),
        ‖fderiv ℝ (F : Space d → ℝ) w‖ + ‖iteratedFDeriv ℝ 2 (F : Space d → ℝ) w‖ ≤ (M : ℝ)) ∧
      ∃ y ∈ Metric.closedBall (0 : Space d) L, F y = 0 ∧ fderiv ℝ (F : Space d → ℝ) y = 0}
  have hsub_union : {F : Field d | IsHelmholtzGlobal F ∧
      ∃ y ∈ Metric.closedBall (0 : Space d) L, F y = 0 ∧ fderiv ℝ (F : Space d → ℝ) y = 0} ⊆
      ⋃ M : ℕ, A M := by
    intro F ⟨hF_helm, hcrit⟩
    have hC2 : ContDiff ℝ 2 (F : Space d → ℝ) := (contDiff_of_isHelmholtzGlobal hF_helm).of_le (by simp)
    have hcont : Continuous (fun w : Space d =>
        ‖fderiv ℝ (F : Space d → ℝ) w‖ + ‖iteratedFDeriv ℝ 2 (F : Space d → ℝ) w‖) :=
      (hC2.continuous_fderiv (by norm_num)).norm.add (hC2.continuous_iteratedFDeriv le_rfl).norm
    obtain ⟨B, hB⟩ := (isCompact_closedBall (0 : Space d) (L + 2)).exists_bound_of_continuousOn hcont.continuousOn
    refine Set.mem_iUnion.2 ⟨⌈max B 1⌉₊, hF_helm, fun w hw => ?_, hcrit⟩
    have h1 := hB w (Metric.ball_subset_closedBall hw)
    rw [Real.norm_of_nonneg (add_nonneg (norm_nonneg _) (norm_nonneg _))] at h1
    exact h1.trans ((le_max_left B 1).trans (Nat.le_ceil _))
  have hA_zero : ∀ M : ℕ, (μ : Measure (Field d)) (A M) = 0 := by
    intro M
    let M' : ℝ := max (M : ℝ) 1
    have hM'_pos : 0 < M' := by positivity
    let e := EuclideanSpace.basisFun (Fin d) ℝ
    have hbound_eta : ∀ η : ℝ, 0 < η → η ≤ 1 →
        (μ : Measure (Field d)) (A M) ≤
          ENNReal.ofReal ((2 * L * Real.sqrt (d : ℝ) + 3) ^ d *
            (2 * M' * η ^ 2) * (2 * Real.sqrt (d : ℝ) * M') ^ d) := by
      intro η hη hη1
      obtain ⟨S, hS_card, hS_cov⟩ := exists_closedBall_net hd1 hL hη
      have hA_sub : A M ⊆ ⋃ z ∈ S,
          {F : Field d | |F z| ≤ M' * η ^ 2 ∧
            ∀ i : Fin d, |fderiv ℝ (F : Space d → ℝ) z (e i)| ≤ M' * η} := by
        intro F ⟨hF_helm, hF_bd, y, hyL, hFy0, hDfy0⟩
        obtain ⟨z, hzS, hyz⟩ := hS_cov y hyL
        refine Set.mem_iUnion₂.2 ⟨z, hzS, ?_, ?_⟩
        · have hy_ball : y ∈ Metric.ball (0 : Space d) (L + 2) := by
            rw [Metric.mem_ball, dist_zero_right]
            rw [Metric.mem_closedBall, dist_zero_right] at hyL; linarith
          have hz_ball : z ∈ Metric.ball (0 : Space d) (L + 2) := by
            rw [Metric.mem_ball, dist_zero_right]
            rw [Metric.mem_closedBall, dist_zero_right] at hyL
            have htri : ‖z‖ ≤ ‖y‖ + ‖y - z‖ := by
              calc ‖z‖ = ‖y - (y - z)‖ := by congr 1; abel
                _ ≤ ‖y‖ + ‖y - z‖ := norm_sub_le _ _
            linarith
          have hC2 : ContDiff ℝ 2 (F : Space d → ℝ) := (contDiff_of_isHelmholtzGlobal hF_helm).of_le (by simp)
          have htay := taylor_order_two_ball (M₂ := M') hM'_pos.le hC2
            (fun w hw => by
              have hle := hF_bd w hw
              have : (M : ℝ) ≤ M' := le_max_left _ _
              linarith [norm_nonneg (fderiv ℝ (F : Space d → ℝ) w)]) hy_ball hz_ball
          rw [hFy0, hDfy0, zero_apply, sub_zero, sub_zero, norm_sub_rev] at htay
          exact htay.trans (mul_le_mul_of_nonneg_left (by nlinarith [norm_nonneg (y - z)]) hM'_pos.le)
        · intro i
          have hy_ball : y ∈ Metric.ball (0 : Space d) (L + 2) := by
            rw [Metric.mem_ball, dist_zero_right]
            rw [Metric.mem_closedBall, dist_zero_right] at hyL; linarith
          have hz_ball : z ∈ Metric.ball (0 : Space d) (L + 2) := by
            rw [Metric.mem_ball, dist_zero_right]
            rw [Metric.mem_closedBall, dist_zero_right] at hyL
            have htri : ‖z‖ ≤ ‖y‖ + ‖y - z‖ := by
              calc ‖z‖ = ‖y - (y - z)‖ := by congr 1; abel
                _ ≤ ‖y‖ + ‖y - z‖ := norm_sub_le _ _
            linarith
          have hC2 : ContDiff ℝ 2 (F : Space d → ℝ) := (contDiff_of_isHelmholtzGlobal hF_helm).of_le (by simp)
          have hlip := Convex.norm_image_sub_le_of_norm_fderiv_le (f := fderiv ℝ (F : Space d → ℝ)) (C := M')
            (fun w _ => (hC2.fderiv_right (by norm_num)).differentiable one_ne_zero w)
            (fun w hw => (norm_fderiv_fderiv_le_iteratedFDeriv_two w).trans (by
              have hle := hF_bd w hw
              have : (M : ℝ) ≤ M' := le_max_left _ _
              linarith [norm_nonneg (fderiv ℝ (F : Space d → ℝ) w)]))
            (convex_ball 0 (L + 2)) hy_ball hz_ball
          rw [hDfy0, sub_zero, norm_sub_rev] at hlip
          calc |fderiv ℝ (F : Space d → ℝ) z (e i)|
              ≤ ‖fderiv ℝ (F : Space d → ℝ) z‖ * ‖e i‖ := by
                simpa [Real.norm_eq_abs] using (fderiv ℝ (F : Space d → ℝ) z).le_opNorm (e i)
            _ = ‖fderiv ℝ (F : Space d → ℝ) z‖ := by rw [e.orthonormal.1 i, mul_one]
            _ ≤ M' * ‖y - z‖ := hlip
            _ ≤ M' * η := mul_le_mul_of_nonneg_left hyz hM'_pos.le
      calc (μ : Measure (Field d)) (A M)
          ≤ ∑ z ∈ S, (μ : Measure (Field d))
              {F : Field d | |F z| ≤ M' * η ^ 2 ∧ ∀ i : Fin d, |fderiv ℝ (F : Space d → ℝ) z (e i)| ≤ M' * η} :=
            (measure_mono hA_sub).trans (measure_biUnion_finset_le S _)
        _ ≤ ∑ _z ∈ S, ENNReal.ofReal ((2 * (M' * η ^ 2)) * (2 * Real.sqrt (d : ℝ) * (M' * η)) ^ d) :=
            Finset.sum_le_sum fun z _ =>
              berry_joint_gaussian_box_bound hd hBerry z e e.orthonormal (by positivity) (by positivity)
        _ = (S.card : ℝ≥0∞) * ENNReal.ofReal ((2 * (M' * η ^ 2)) * (2 * Real.sqrt (d : ℝ) * (M' * η)) ^ d) := by
            simp
        _ = ENNReal.ofReal ((S.card : ℝ) * ((2 * (M' * η ^ 2)) * (2 * Real.sqrt (d : ℝ) * (M' * η)) ^ d)) := by
            rw [← ENNReal.ofReal_natCast, ← ENNReal.ofReal_mul (Nat.cast_nonneg _)]
        _ ≤ ENNReal.ofReal ((2 * L * Real.sqrt (d : ℝ) + 3) ^ d *
              (2 * M' * η ^ 2) * (2 * Real.sqrt (d : ℝ) * M') ^ d) := by
            refine ENNReal.ofReal_le_ofReal ?_
            have hS_le : (S.card : ℝ) ≤ ((2 * L * Real.sqrt (d : ℝ) + 3) / η) ^ d := by
              refine hS_card.trans (pow_le_pow_left₀ (by positivity) ?_ d)
              have h3 : (3 : ℝ) ≤ 3 / η := by rw [le_div_iff₀ hη]; linarith
              have heq : (2 * L * Real.sqrt (d : ℝ) + 3) / η = 2 * L * Real.sqrt (d : ℝ) / η + 3 / η := by ring
              linarith
            have hfac : ((2 * L * Real.sqrt (d : ℝ) + 3) / η) ^ d *
                ((2 * (M' * η ^ 2)) * (2 * Real.sqrt (d : ℝ) * (M' * η)) ^ d) =
                (2 * L * Real.sqrt (d : ℝ) + 3) ^ d * (2 * M' * η ^ 2) * (2 * Real.sqrt (d : ℝ) * M') ^ d := by
              rw [div_pow, show 2 * Real.sqrt (d : ℝ) * (M' * η) = (2 * Real.sqrt (d : ℝ) * M') * η by ring,
                mul_pow]
              field_simp [hη.ne']
            rw [← hfac]
            exact mul_le_mul_of_nonneg_right hS_le (by positivity)
    -- Send `η → 0⁺`.
    refine le_antisymm ?_ bot_le
    refine ENNReal.le_of_forall_pos_le_add fun ε hε _ => ?_
    rw [zero_add]
    let K : ℝ := (2 * L * Real.sqrt (d : ℝ) + 3) ^ d * (2 * M') * (2 * Real.sqrt (d : ℝ) * M') ^ d
    have hK_pos : 0 < K := by positivity
    let η : ℝ := min 1 (Real.sqrt ((ε : ℝ) / (2 * K)))
    have hη_pos : 0 < η := lt_min one_pos (Real.sqrt_pos.2 (div_pos (NNReal.coe_pos.2 hε) (by positivity)))
    have hη_le1 : η ≤ 1 := min_le_left _ _
    have hη_sq : η ^ 2 ≤ (ε : ℝ) / (2 * K) := by
      have hle := min_le_right (1 : ℝ) (Real.sqrt ((ε : ℝ) / (2 * K)))
      have hsq : η ^ 2 ≤ (Real.sqrt ((ε : ℝ) / (2 * K))) ^ 2 :=
        pow_le_pow_left₀ hη_pos.le hle 2
      rwa [Real.sq_sqrt (by positivity)] at hsq
    calc (μ : Measure (Field d)) (A M)
        ≤ ENNReal.ofReal (K * η ^ 2) := by
          have := hbound_eta η hη_pos hη_le1
          convert this using 2; dsimp only [K]; ring
      _ ≤ ENNReal.ofReal (K * ((ε : ℝ) / (2 * K))) :=
          ENNReal.ofReal_le_ofReal (mul_le_mul_of_nonneg_left hη_sq hK_pos.le)
      _ ≤ ENNReal.ofReal (ε : ℝ) := by
          refine ENNReal.ofReal_le_ofReal ?_
          have h1 : K * ((ε : ℝ) / (2 * K)) = (ε : ℝ) / 2 := by field_simp [hK_pos.ne']
          rw [h1]; linarith [NNReal.coe_pos.2 hε]
      _ = (ε : ℝ≥0∞) := ENNReal.ofReal_coe_nnreal
  exact measure_mono_null hsub_union (measure_iUnion_null hA_zero)

/-- Quantitative bound on having a small-value tangential critical point on `Metric.sphere 0 R`. -/
theorem sphere_small_tang_critical_bound {d : ℕ} (hd : 3 ≤ d)
    {μ : ProbabilityMeasure (Field d)} (hBerry : IsBerryLaw μ)
    {R M δ η : ℝ} (hR : 0 < R) (hM : 0 < M) (hδ : 0 ≤ δ) (hη : 0 < η) (hη1 : η ≤ 1) :
    (μ : Measure (Field d)) {F : Field d | IsHelmholtzGlobal F ∧
      (∀ w ∈ Metric.ball (0 : Space d) (R + 2),
        ‖fderiv ℝ (F : Space d → ℝ) w‖ + ‖iteratedFDeriv ℝ 2 (F : Space d → ℝ) w‖ ≤ M) ∧
      ∃ y ∈ Metric.sphere (0 : Space d) R, |F y| ≤ δ ∧
        ∀ w : Space d, inner ℝ w y = 0 → fderiv ℝ (F : Space d → ℝ) y w = 0} ≤
      ENNReal.ofReal (2 * (d : ℝ) * (2 * R * Real.sqrt (d : ℝ) + 3) ^ (d - 1) *
        (2 * (δ + (1 + 1 / R) * M * η ^ 2)) * (2 * Real.sqrt (d : ℝ) * (1 + 1 / R) * M) ^ (d - 1)) := by
  have hd1 : 1 ≤ d := by omega
  obtain ⟨S, hS_sphere, hS_card, hS_cov⟩ := exists_sphere_net hd1 hR hη
  -- For each `z ∈ S`, pick a tangent orthonormal `(d - 1)`-frame `v z`.
  have hframe : ∀ z : Space d, z ≠ 0 →
      ∃ v : Fin (d - 1) → Space d, Orthonormal ℝ v ∧ ∀ i, inner ℝ (v i) z = 0 :=
    fun z hz => exists_tangent_orthonormal hd1 hz
  choose v hv_ortho hv_perp using hframe
  let E := {F : Field d | IsHelmholtzGlobal F ∧
      (∀ w ∈ Metric.ball (0 : Space d) (R + 2),
        ‖fderiv ℝ (F : Space d → ℝ) w‖ + ‖iteratedFDeriv ℝ 2 (F : Space d → ℝ) w‖ ≤ M) ∧
      ∃ y ∈ Metric.sphere (0 : Space d) R, |F y| ≤ δ ∧
        ∀ w : Space d, inner ℝ w y = 0 → fderiv ℝ (F : Space d → ℝ) y w = 0}
  let a : ℝ := δ + (1 + 1 / R) * M * η ^ 2
  let b : ℝ := (1 + 1 / R) * M * η
  have hE_sub : E ⊆ ⋃ z ∈ S,
      {F : Field d | |F z| ≤ a ∧
        ∀ (hz : z ≠ 0) (i : Fin (d - 1)), |fderiv ℝ (F : Space d → ℝ) z (v z hz i)| ≤ b} := by
    intro F ⟨hF_helm, hF_bd, y, hyS, hFy, htang⟩
    obtain ⟨z, hzS, hyz⟩ := hS_cov y hyS
    have hy_norm : ‖y‖ = R := mem_sphere_zero_iff_norm.1 hyS
    have hz_norm : ‖z‖ = R := hS_sphere z hzS
    have hy_ball : y ∈ Metric.ball (0 : Space d) (R + 2) := by
      rw [Metric.mem_ball, dist_zero_right, hy_norm]; linarith
    have hz_ball : z ∈ Metric.ball (0 : Space d) (R + 2) := by
      rw [Metric.mem_ball, dist_zero_right, hz_norm]; linarith
    have hC2 : ContDiff ℝ 2 (F : Space d → ℝ) := (contDiff_of_isHelmholtzGlobal hF_helm).of_le (by simp)
    have hD1_y : ‖fderiv ℝ (F : Space d → ℝ) y‖ ≤ M := by
      have := hF_bd y hy_ball; linarith [norm_nonneg (iteratedFDeriv ℝ 2 (F : Space d → ℝ) y)]
    have hD2_bd : ∀ w ∈ Metric.ball (0 : Space d) (R + 2), ‖iteratedFDeriv ℝ 2 (F : Space d → ℝ) w‖ ≤ M :=
      fun w hw => by have := hF_bd w hw; linarith [norm_nonneg (fderiv ℝ (F : Space d → ℝ) w)]
    refine Set.mem_iUnion₂.2 ⟨z, hzS, ?_, ?_⟩
    · -- Bound `|F z| ≤ δ + (1 + 1 / R) * M * η ^ 2`.
      have htay := taylor_order_two_ball hM.le hC2 hD2_bd hy_ball hz_ball
      -- Decompose `z - y` into tangent + radial parts at `y`: `⟨z - y, y⟩ = -‖z - y‖^2 / 2`.
      have hrad_inner : inner ℝ (z - y) y = -(‖z - y‖ ^ 2 / 2) := by
        have hsq := norm_sub_sq_real z y
        rw [hz_norm, hy_norm] at hsq
        rw [inner_sub_left, real_inner_self_eq_norm_sq, hy_norm]
        linarith
      let w_tang : Space d := (z - y) - (inner ℝ (z - y) y / R ^ 2) • y
      have hwt_perp : inner ℝ w_tang y = 0 := by
        dsimp only [w_tang]
        rw [inner_sub_left, real_inner_smul_left, real_inner_self_eq_norm_sq, hy_norm,
          div_mul_cancel₀ _ (pow_ne_zero 2 hR.ne'), sub_self]
      have hdf_zy : fderiv ℝ (F : Space d → ℝ) y (z - y) =
          (inner ℝ (z - y) y / R ^ 2) * fderiv ℝ (F : Space d → ℝ) y y := by
        have hdecomp : z - y = w_tang + (inner ℝ (z - y) y / R ^ 2) • y := by dsimp only [w_tang]; abel
        conv_lhs => rw [hdecomp]
        rw [map_add, htang w_tang hwt_perp, zero_add, map_smul, smul_eq_mul]
      have hdf_zy_le : |fderiv ℝ (F : Space d → ℝ) y (z - y)| ≤ (1 / R) * M * η ^ 2 := by
        rw [hdf_zy, hrad_inner, abs_mul, abs_div, abs_neg, abs_div, abs_of_nonneg (sq_nonneg _),
          abs_of_pos (by norm_num : (0 : ℝ) < 2), abs_of_pos (sq_pos_of_pos hR)]
        have h1 : |fderiv ℝ (F : Space d → ℝ) y y| ≤ M * R := by
          calc |fderiv ℝ (F : Space d → ℝ) y y|
              ≤ ‖fderiv ℝ (F : Space d → ℝ) y‖ * ‖y‖ := by
                simpa [Real.norm_eq_abs] using (fderiv ℝ (F : Space d → ℝ) y).le_opNorm y
            _ ≤ M * R := by rw [hy_norm]; exact mul_le_mul_of_nonneg_right hD1_y hR.le
        have h2 : ‖z - y‖ ^ 2 ≤ η ^ 2 := by
          rw [norm_sub_rev]; nlinarith [norm_nonneg (y - z)]
        have h3 : ‖z - y‖ ^ 2 / 2 / R ^ 2 * (M * R) = (1 / R) * M * (‖z - y‖ ^ 2 / 2) := by
          field_simp [hR.ne']
        calc ‖z - y‖ ^ 2 / 2 / R ^ 2 * |fderiv ℝ (F : Space d → ℝ) y y|
            ≤ ‖z - y‖ ^ 2 / 2 / R ^ 2 * (M * R) :=
              mul_le_mul_of_nonneg_left h1 (by positivity)
          _ = (1 / R) * M * (‖z - y‖ ^ 2 / 2) := h3
          _ ≤ (1 / R) * M * η ^ 2 := by
              refine mul_le_mul_of_nonneg_left ?_ (by positivity)
              linarith [sq_nonneg η]
      have hFz_le : |F z| ≤ |F y| + |fderiv ℝ (F : Space d → ℝ) y (z - y)| +
          |F z - F y - fderiv ℝ (F : Space d → ℝ) y (z - y)| := by
        have heq : F z = F y + fderiv ℝ (F : Space d → ℝ) y (z - y) +
            (F z - F y - fderiv ℝ (F : Space d → ℝ) y (z - y)) := by ring
        calc |F z| = |(F y + fderiv ℝ (F : Space d → ℝ) y (z - y)) +
                (F z - F y - fderiv ℝ (F : Space d → ℝ) y (z - y))| := by conv_lhs => rw [heq]
          _ ≤ |F y + fderiv ℝ (F : Space d → ℝ) y (z - y)| +
                |F z - F y - fderiv ℝ (F : Space d → ℝ) y (z - y)| := abs_add_le _ _
          _ ≤ |F y| + |fderiv ℝ (F : Space d → ℝ) y (z - y)| +
                |F z - F y - fderiv ℝ (F : Space d → ℝ) y (z - y)| := add_le_add (abs_add_le _ _) le_rfl
      have hnorm_zy_sq : ‖z - y‖ ^ 2 ≤ η ^ 2 := by
        rw [norm_sub_rev]; nlinarith [norm_nonneg (y - z)]
      have hM_sq : M * ‖z - y‖ ^ 2 ≤ M * η ^ 2 := mul_le_mul_of_nonneg_left hnorm_zy_sq hM.le
      dsimp only [a]
      linarith
    · -- Bound `|fderiv F z (v z hz i)| ≤ (1 + 1 / R) * M * η`.
      intro hz i
      let vi := v z hz i
      have hvi_norm : ‖vi‖ = 1 := (hv_ortho z hz).1 i
      have hvi_perp_z : inner ℝ vi z = 0 := hv_perp z hz i
      have hvi_y_le : |inner ℝ vi y| ≤ η := by
        have heq : inner ℝ vi y = inner ℝ vi (y - z) := by
          rw [inner_sub_right, hvi_perp_z, sub_zero]
        rw [heq]
        calc |inner ℝ vi (y - z)| ≤ ‖vi‖ * ‖y - z‖ := abs_real_inner_le_norm _ _
          _ = ‖y - z‖ := by rw [hvi_norm, one_mul]
          _ ≤ η := hyz
      let vi' : Space d := vi - (inner ℝ vi y / R ^ 2) • y
      have hvi'_perp : inner ℝ vi' y = 0 := by
        dsimp only [vi']
        rw [inner_sub_left, real_inner_smul_left, real_inner_self_eq_norm_sq, hy_norm,
          div_mul_cancel₀ _ (pow_ne_zero 2 hR.ne'), sub_self]
      have hlip := Convex.norm_image_sub_le_of_norm_fderiv_le (f := fderiv ℝ (F : Space d → ℝ)) (C := M)
        (fun w _ => (hC2.fderiv_right (by norm_num)).differentiable one_ne_zero w)
        (fun w hw => (norm_fderiv_fderiv_le_iteratedFDeriv_two w).trans (hD2_bd w hw))
        (convex_ball 0 (R + 2)) hy_ball hz_ball
      rw [norm_sub_rev z y] at hlip
      have hterm1 : |(fderiv ℝ (F : Space d → ℝ) z - fderiv ℝ (F : Space d → ℝ) y) vi| ≤ M * η := by
        calc |(fderiv ℝ (F : Space d → ℝ) z - fderiv ℝ (F : Space d → ℝ) y) vi|
            ≤ ‖fderiv ℝ (F : Space d → ℝ) z - fderiv ℝ (F : Space d → ℝ) y‖ * ‖vi‖ := by
              simpa [Real.norm_eq_abs] using (fderiv ℝ (F : Space d → ℝ) z - fderiv ℝ (F : Space d → ℝ) y).le_opNorm vi
          _ = ‖fderiv ℝ (F : Space d → ℝ) z - fderiv ℝ (F : Space d → ℝ) y‖ := by rw [hvi_norm, mul_one]
          _ ≤ M * ‖y - z‖ := hlip
          _ ≤ M * η := mul_le_mul_of_nonneg_left hyz hM.le
      have hterm2 : |fderiv ℝ (F : Space d → ℝ) y vi| ≤ (1 / R) * M * η := by
        have hdecomp : vi = vi' + (inner ℝ vi y / R ^ 2) • y := by dsimp only [vi']; abel
        rw [hdecomp, map_add, htang vi' hvi'_perp, zero_add, map_smul, smul_eq_mul, abs_mul,
          abs_div, abs_of_pos (sq_pos_of_pos hR)]
        have h1 : |fderiv ℝ (F : Space d → ℝ) y y| ≤ M * R := by
          calc |fderiv ℝ (F : Space d → ℝ) y y|
              ≤ ‖fderiv ℝ (F : Space d → ℝ) y‖ * ‖y‖ := by
                simpa [Real.norm_eq_abs] using (fderiv ℝ (F : Space d → ℝ) y).le_opNorm y
            _ ≤ M * R := by rw [hy_norm]; exact mul_le_mul_of_nonneg_right hD1_y hR.le
        calc |inner ℝ vi y| / R ^ 2 * |fderiv ℝ (F : Space d → ℝ) y y|
            ≤ η / R ^ 2 * (M * R) :=
              mul_le_mul (div_le_div_of_nonneg_right hvi_y_le (sq_nonneg R)) h1 (abs_nonneg _) (by positivity)
          _ = (1 / R) * M * η := by field_simp [hR.ne']
      have hsplit : |fderiv ℝ (F : Space d → ℝ) z vi| ≤
          |(fderiv ℝ (F : Space d → ℝ) z - fderiv ℝ (F : Space d → ℝ) y) vi| +
          |fderiv ℝ (F : Space d → ℝ) y vi| := by
        have heq : fderiv ℝ (F : Space d → ℝ) z vi =
            (fderiv ℝ (F : Space d → ℝ) z - fderiv ℝ (F : Space d → ℝ) y) vi +
            fderiv ℝ (F : Space d → ℝ) y vi := by simp
        rw [heq]; exact abs_add_le _ _
      dsimp only [b]; linarith
  have ha_nn : 0 ≤ a := by dsimp only [a]; positivity
  have hb_nn : 0 ≤ b := by dsimp only [b]; positivity
  calc (μ : Measure (Field d)) E
      ≤ ∑ z ∈ S, (μ : Measure (Field d))
          {F : Field d | |F z| ≤ a ∧
            ∀ (hz : z ≠ 0) (i : Fin (d - 1)), |fderiv ℝ (F : Space d → ℝ) z (v z hz i)| ≤ b} :=
        (measure_mono hE_sub).trans (measure_biUnion_finset_le S _)
    _ ≤ ∑ _z ∈ S, ENNReal.ofReal ((2 * a) * (2 * Real.sqrt (d : ℝ) * b) ^ (d - 1)) := by
        refine Finset.sum_le_sum fun z hzS => ?_
        have hz_ne : z ≠ 0 := by
          intro h0; have := hS_sphere z hzS; rw [h0, norm_zero] at this; linarith
        have hbox := berry_joint_gaussian_box_bound hd hBerry z (v z hz_ne) (hv_ortho z hz_ne) ha_nn hb_nn
        refine (measure_mono ?_).trans hbox
        intro F hF
        exact ⟨hF.1, fun i => hF.2 hz_ne i⟩
    _ = ENNReal.ofReal ((S.card : ℝ) * ((2 * a) * (2 * Real.sqrt (d : ℝ) * b) ^ (d - 1))) := by
        rw [Finset.sum_const, nsmul_eq_mul, ← ENNReal.ofReal_natCast, ← ENNReal.ofReal_mul (Nat.cast_nonneg _)]
    _ ≤ ENNReal.ofReal (2 * (d : ℝ) * (2 * R * Real.sqrt (d : ℝ) + 3) ^ (d - 1) *
          (2 * (δ + (1 + 1 / R) * M * η ^ 2)) * (2 * Real.sqrt (d : ℝ) * (1 + 1 / R) * M) ^ (d - 1)) := by
        refine ENNReal.ofReal_le_ofReal ?_
        have hS_le : (S.card : ℝ) ≤ 2 * (d : ℝ) * ((2 * R * Real.sqrt (d : ℝ) + 3) / η) ^ (d - 1) := by
          refine hS_card.trans (mul_le_mul_of_nonneg_left (pow_le_pow_left₀ (by positivity) ?_ _) (by positivity))
          have h3 : (3 : ℝ) ≤ 3 / η := by rw [le_div_iff₀ hη]; linarith
          have heq : (2 * R * Real.sqrt (d : ℝ) + 3) / η = 2 * R * Real.sqrt (d : ℝ) / η + 3 / η := by ring
          linarith
        have hfac : (2 * (d : ℝ) * ((2 * R * Real.sqrt (d : ℝ) + 3) / η) ^ (d - 1)) *
            ((2 * a) * (2 * Real.sqrt (d : ℝ) * b) ^ (d - 1)) =
            2 * (d : ℝ) * (2 * R * Real.sqrt (d : ℝ) + 3) ^ (d - 1) *
              (2 * (δ + (1 + 1 / R) * M * η ^ 2)) * (2 * Real.sqrt (d : ℝ) * (1 + 1 / R) * M) ^ (d - 1) := by
          dsimp only [a, b]
          rw [div_pow, show 2 * Real.sqrt (d : ℝ) * ((1 + 1 / R) * M * η) =
              (2 * Real.sqrt (d : ℝ) * (1 + 1 / R) * M) * η by ring, mul_pow]
          field_simp [hη.ne']
        rw [← hfac]
        exact mul_le_mul_of_nonneg_right hS_le (by dsimp only [a, b]; positivity)

/-- **Transversality of `{F = 0}` to `Metric.sphere 0 R`** almost surely under the Berry law. -/
theorem ae_transverse_sphere {d : ℕ} (hd : 3 ≤ d)
    {μ : ProbabilityMeasure (Field d)} (hBerry : IsBerryLaw μ) {R : ℝ} (hR : 0 < R) :
    (μ : Measure (Field d)) {F : Field d | IsHelmholtzGlobal F ∧
      ∃ y ∈ Metric.sphere (0 : Space d) R, F y = 0 ∧
        ∀ w : Space d, inner ℝ w y = 0 → fderiv ℝ (F : Space d → ℝ) y w = 0} = 0 := by
  let A (M : ℕ) : Set (Field d) :=
    {F : Field d | IsHelmholtzGlobal F ∧
      (∀ w ∈ Metric.ball (0 : Space d) (R + 2),
        ‖fderiv ℝ (F : Space d → ℝ) w‖ + ‖iteratedFDeriv ℝ 2 (F : Space d → ℝ) w‖ ≤ (M : ℝ)) ∧
      ∃ y ∈ Metric.sphere (0 : Space d) R, F y = 0 ∧
        ∀ w : Space d, inner ℝ w y = 0 → fderiv ℝ (F : Space d → ℝ) y w = 0}
  have hsub_union : {F : Field d | IsHelmholtzGlobal F ∧
      ∃ y ∈ Metric.sphere (0 : Space d) R, F y = 0 ∧
        ∀ w : Space d, inner ℝ w y = 0 → fderiv ℝ (F : Space d → ℝ) y w = 0} ⊆
      ⋃ M : ℕ, A M := by
    intro F ⟨hF_helm, htang⟩
    have hC2 : ContDiff ℝ 2 (F : Space d → ℝ) := (contDiff_of_isHelmholtzGlobal hF_helm).of_le (by simp)
    have hcont : Continuous (fun w : Space d =>
        ‖fderiv ℝ (F : Space d → ℝ) w‖ + ‖iteratedFDeriv ℝ 2 (F : Space d → ℝ) w‖) :=
      (hC2.continuous_fderiv (by norm_num)).norm.add (hC2.continuous_iteratedFDeriv le_rfl).norm
    obtain ⟨B, hB⟩ := (isCompact_closedBall (0 : Space d) (R + 2)).exists_bound_of_continuousOn hcont.continuousOn
    refine Set.mem_iUnion.2 ⟨⌈max B 1⌉₊, hF_helm, fun w hw => ?_, htang⟩
    have h1 := hB w (Metric.ball_subset_closedBall hw)
    rw [Real.norm_of_nonneg (add_nonneg (norm_nonneg _) (norm_nonneg _))] at h1
    exact h1.trans ((le_max_left B 1).trans (Nat.le_ceil _))
  have hA_zero : ∀ M : ℕ, (μ : Measure (Field d)) (A M) = 0 := by
    intro M
    let M' : ℝ := max (M : ℝ) 1
    have hM'_pos : 0 < M' := by positivity
    refine le_antisymm ?_ bot_le
    refine ENNReal.le_of_forall_pos_le_add fun ε hε _ => ?_
    rw [zero_add]
    let K : ℝ := 2 * (d : ℝ) * (2 * R * Real.sqrt (d : ℝ) + 3) ^ (d - 1) *
      (2 * ((1 + 1 / R) * M')) * (2 * Real.sqrt (d : ℝ) * (1 + 1 / R) * M') ^ (d - 1)
    have hK_pos : 0 < K := by positivity
    let η : ℝ := min 1 (Real.sqrt ((ε : ℝ) / (2 * K)))
    have hη_pos : 0 < η := lt_min one_pos (Real.sqrt_pos.2 (div_pos (NNReal.coe_pos.2 hε) (by positivity)))
    have hη_le1 : η ≤ 1 := min_le_left _ _
    have hη_sq : η ^ 2 ≤ (ε : ℝ) / (2 * K) := by
      have hsq : η ^ 2 ≤ (Real.sqrt ((ε : ℝ) / (2 * K))) ^ 2 :=
        pow_le_pow_left₀ hη_pos.le (min_le_right _ _) 2
      rwa [Real.sq_sqrt (by positivity)] at hsq
    have hsubM : A M ⊆ {F : Field d | IsHelmholtzGlobal F ∧
        (∀ w ∈ Metric.ball (0 : Space d) (R + 2),
          ‖fderiv ℝ (F : Space d → ℝ) w‖ + ‖iteratedFDeriv ℝ 2 (F : Space d → ℝ) w‖ ≤ M') ∧
        ∃ y ∈ Metric.sphere (0 : Space d) R, |F y| ≤ 0 ∧
          ∀ w : Space d, inner ℝ w y = 0 → fderiv ℝ (F : Space d → ℝ) y w = 0} := by
      rintro F ⟨h1, h2, y, hyS, hFy0, htang⟩
      exact ⟨h1, fun w hw => (h2 w hw).trans (le_max_left _ _), y, hyS, by simp [hFy0], htang⟩
    calc (μ : Measure (Field d)) (A M)
        ≤ ENNReal.ofReal (K * η ^ 2) := by
          have hbd := (measure_mono hsubM).trans
            (sphere_small_tang_critical_bound hd hBerry hR hM'_pos le_rfl hη_pos hη_le1)
          convert hbd using 2; dsimp only [K]; ring
      _ ≤ ENNReal.ofReal (K * ((ε : ℝ) / (2 * K))) :=
          ENNReal.ofReal_le_ofReal (mul_le_mul_of_nonneg_left hη_sq hK_pos.le)
      _ ≤ ENNReal.ofReal (ε : ℝ) := by
          refine ENNReal.ofReal_le_ofReal ?_
          have h1 : K * ((ε : ℝ) / (2 * K)) = (ε : ℝ) / 2 := by field_simp [hK_pos.ne']
          rw [h1]; linarith [NNReal.coe_pos.2 hε]
      _ = (ε : ℝ≥0∞) := ENNReal.ofReal_coe_nnreal
  exact measure_mono_null hsub_union (measure_iUnion_null hA_zero)

/-! ### Part 3.5: Step 4 — Unbounded Finite-Volume Nodal Components Have Berry Probability Zero -/

/-- Any unbounded nodal domain containing `0` attains a tangential critical point on every sphere `S_R`. -/
lemma exists_tang_critical_on_sphere_of_unbounded {d : ℕ} {F : Field d}
    (hF_C1 : ContDiff ℝ 1 (F : Space d → ℝ))
    {C0 : Set (Space d)} (hC0 : C0 ∈ nodalDomains univ F)
    (h0 : (0 : Space d) ∈ C0) (hunb : ¬ Bornology.IsBounded C0) {R : ℝ} (hR : 0 < R) :
    ∃ y ∈ C0 ∩ Metric.sphere (0 : Space d) R,
      ∀ w : Space d, inner ℝ w y = 0 → fderiv ℝ (F : Space d → ℝ) y w = 0 := by
  obtain ⟨hC0_open, hC0_conn, _, hC0_ne, hC0_fr⟩ := nodalDomain_props isOpen_univ hC0
  -- First, `C0 ∩ sphere 0 R` is nonempty by connectedness of `C0`.
  have hinter_ne : (C0 ∩ Metric.sphere (0 : Space d) R).Nonempty := by
    have hnot_sub : ¬ C0 ⊆ Metric.closedBall (0 : Space d) R := fun hsub =>
      hunb (Metric.isBounded_closedBall.subset hsub)
    obtain ⟨p, hpC0, hp_not⟩ := Set.not_subset.1 hnot_sub
    rw [Metric.mem_closedBall, dist_zero_right, not_le] at hp_not
    have hconn_img : IsPreconnected ((fun x : Space d => ‖x‖) '' C0) :=
      hC0_conn.isPreconnected.image _ continuous_norm.continuousOn
    have h0_mem : (0 : ℝ) ∈ (fun x : Space d => ‖x‖) '' C0 := ⟨0, h0, norm_zero⟩
    have hp_mem : ‖p‖ ∈ (fun x : Space d => ‖x‖) '' C0 := ⟨p, hpC0, rfl⟩
    have hR_mem : R ∈ (fun x : Space d => ‖x‖) '' C0 :=
      hconn_img.Icc_subset h0_mem hp_mem ⟨hR.le, hp_not.le⟩
    obtain ⟨q, hqC0, hqnorm⟩ := hR_mem
    exact ⟨q, hqC0, mem_sphere_zero_iff_norm.2 hqnorm⟩
  -- Maximize `|F|` on compact `Metric.sphere 0 R ∩ closure C0`.
  let K : Set (Space d) := Metric.sphere (0 : Space d) R ∩ closure C0
  have hK_comp : IsCompact K := (isCompact_sphere (0 : Space d) R).inter_right isClosed_closure
  have hK_ne : K.Nonempty := by
    obtain ⟨q, hqC0, hqS⟩ := hinter_ne
    exact ⟨q, hqS, subset_closure hqC0⟩
  obtain ⟨y, ⟨hyS, hy_cl⟩, hy_max⟩ := hK_comp.exists_isMaxOn hK_ne (F.continuous.abs.continuousOn)
  -- Show `y ∈ C0`: since `|F y| > 0` (there is a point `q ∈ C0 ∩ sphere 0 R` with `|F q| > 0`),
  -- `y` cannot lie in `frontier C0` (where `F = 0`), so `y ∈ C0`.
  have hyC0 : y ∈ C0 := by
    obtain ⟨q, hqC0, hqS⟩ := hinter_ne
    have hFq_pos : 0 < |F q| := abs_pos.2 (hC0_ne q hqC0)
    have hFy_pos : 0 < |F y| := lt_of_lt_of_le hFq_pos (hy_max ⟨hqS, subset_closure hqC0⟩)
    by_contra hy_not
    have hy_fr : y ∈ frontier C0 := ⟨hy_cl, by rwa [hC0_open.interior_eq]⟩
    have hFy0 : F y = 0 := hC0_fr y hy_fr (mem_univ _)
    rw [hFy0, abs_zero] at hFy_pos
    exact lt_irrefl 0 hFy_pos
  refine ⟨y, ⟨hyC0, hyS⟩, fun w hw => ?_⟩
  have hy_norm : ‖y‖ = R := mem_sphere_zero_iff_norm.1 hyS
  -- Consider the spherical curve `γ(t) = (R / ‖y + t • w‖) • (y + t • w)` near `t = 0`.
  let γ : ℝ → Space d := fun t => (R / ‖y + t • w‖) • (y + t • w)
  have hnorm_sq : ∀ t : ℝ, ‖y + t • w‖ ^ 2 = R ^ 2 + t ^ 2 * ‖w‖ ^ 2 := fun t => by
    rw [norm_add_sq_real, hy_norm, real_inner_smul_right, real_inner_comm, hw, mul_zero, mul_zero,
      add_zero, norm_smul, Real.norm_eq_abs, mul_pow, sq_abs]
  have hnorm_pos : ∀ t : ℝ, 0 < ‖y + t • w‖ := fun t => by
    have hpos : 0 < ‖y + t • w‖ ^ 2 := by rw [hnorm_sq t]; positivity
    exact norm_pos_iff.2 fun h0 => by rw [h0, norm_zero, zero_pow two_ne_zero] at hpos; exact lt_irrefl 0 hpos
  have hγ_sphere : ∀ t : ℝ, γ t ∈ Metric.sphere (0 : Space d) R := fun t => by
    rw [mem_sphere_zero_iff_norm]
    dsimp only [γ]
    rw [norm_smul, Real.norm_of_nonneg (by positivity), div_mul_cancel₀ _ (hnorm_pos t).ne']
  have hγ0 : γ 0 = y := by
    dsimp only [γ]; rw [zero_smul, add_zero, hy_norm, div_self hR.ne', one_smul]
  have hγ_cont : Continuous γ := by
    dsimp only [γ]
    have hnorm_cont : Continuous (fun t : ℝ => ‖y + t • w‖) := by fun_prop
    exact (continuous_const.div hnorm_cont (fun t => (hnorm_pos t).ne')).smul (by fun_prop)
  -- Differentiate `γ` at `0`: `γ'(0) = w`!
  have hγ_deriv : HasDerivAt γ w 0 := by
    have hsq_d : HasDerivAt (fun t : ℝ => ‖y + t • w‖ ^ 2) 0 0 := by
      have heq : (fun t : ℝ => ‖y + t • w‖ ^ 2) = fun t => R ^ 2 + t ^ 2 * ‖w‖ ^ 2 := funext hnorm_sq
      rw [heq]
      have h1 : HasDerivAt (fun t : ℝ => t ^ 2 * ‖w‖ ^ 2) (2 * (0 : ℝ) ^ (2 - 1) * ‖w‖ ^ 2) 0 :=
        (hasDerivAt_pow 2 (0 : ℝ)).mul_const (‖w‖ ^ 2)
      simpa using h1.const_add (R ^ 2)
    have hnorm_d : HasDerivAt (fun t : ℝ => ‖y + t • w‖) 0 0 := by
      have heq : (fun t : ℝ => ‖y + t • w‖) = fun t => Real.sqrt (‖y + t • w‖ ^ 2) := by
        ext t; exact (Real.sqrt_sq (norm_nonneg _)).symm
      rw [heq]
      have hsqrt_ne : ‖y + (0 : ℝ) • w‖ ^ 2 ≠ 0 := pow_ne_zero 2 (hnorm_pos 0).ne'
      simpa using hsq_d.sqrt hsqrt_ne
    have hcoeff_d : HasDerivAt (fun t : ℝ => R / ‖y + t • w‖) 0 0 := by
      have h : HasDerivAt (fun t : ℝ => R / ‖y + t • w‖)
          ((0 * ‖y + (0 : ℝ) • w‖ - R * 0) / ‖y + (0 : ℝ) • w‖ ^ 2) 0 :=
        (hasDerivAt_const (0 : ℝ) R).div hnorm_d (hnorm_pos 0).ne'
      have h0 : (0 * ‖y + (0 : ℝ) • w‖ - R * 0) / ‖y + (0 : ℝ) • w‖ ^ 2 = 0 := by ring
      rwa [h0] at h
    have hvec_d : HasDerivAt (fun t : ℝ => y + t • w) w 0 := by
      simpa using ((hasDerivAt_id (0 : ℝ)).smul_const w).const_add y
    have hsmul : HasDerivAt γ ((R / ‖y + (0 : ℝ) • w‖) • w + (0 : ℝ) • (y + (0 : ℝ) • w)) 0 :=
      hcoeff_d.smul hvec_d
    have hval : (R / ‖y + (0 : ℝ) • w‖) • w + (0 : ℝ) • (y + (0 : ℝ) • w) = w := by
      rw [zero_smul, add_zero, zero_smul, add_zero, hy_norm, div_self hR.ne', one_smul]
    rwa [hval] at hsmul
  -- Since `y ∈ C0` open and `γ 0 = y`, for `t` near `0` we have `γ t ∈ C0 ∩ sphere 0 R ⊆ K`,
  -- so `t ↦ |F (γ t)|` has a local max at `0`. Since `F y ≠ 0`, `t ↦ F (γ t)` has a local extremum at `0`!
  have hFγ_deriv : HasDerivAt (fun t : ℝ => F (γ t)) (fderiv ℝ (F : Space d → ℝ) y w) 0 := by
    have hF_at : HasFDerivAt (F : Space d → ℝ) (fderiv ℝ (F : Space d → ℝ) y) (γ 0) := by
      rw [hγ0]; exact (hF_C1.differentiable one_ne_zero y).hasFDerivAt
    exact hF_at.comp_hasDerivAt 0 hγ_deriv
  have hnhd_C0 : ∀ᶠ t in 𝓝 (0 : ℝ), γ t ∈ C0 :=
    hγ_cont.continuousAt.preimage_mem_nhds (by rw [hγ0]; exact hC0_open.mem_nhds hyC0)
  have hloc_abs : IsLocalMax (fun t : ℝ => |F (γ t)|) 0 := by
    rw [IsLocalMax, IsMaxFilter]
    filter_upwards [hnhd_C0] with t ht
    rw [hγ0]
    exact hy_max ⟨hγ_sphere t, subset_closure ht⟩
  rcases constant_sign_of_isConnected_ne_zero hC0_conn hC0_ne with hpos | hneg
  · have hloc_max : IsLocalMax (fun t : ℝ => F (γ t)) 0 := by
      rw [IsLocalMax, IsMaxFilter]
      filter_upwards [hnhd_C0, hloc_abs] with t ht hle
      rw [abs_of_pos (hpos (γ t) ht), abs_of_pos (hpos (γ 0) (by rw [hγ0]; exact hyC0))] at hle
      exact hle
    rw [← hFγ_deriv.deriv, hloc_max.deriv_eq_zero]
  · have hloc_min : IsLocalMin (fun t : ℝ => F (γ t)) 0 := by
      rw [IsLocalMin, IsMinFilter]
      filter_upwards [hnhd_C0, hloc_abs] with t ht hle
      rw [abs_of_neg (hneg (γ t) ht), abs_of_neg (hneg (γ 0) (by rw [hγ0]; exact hyC0))] at hle
      linarith
    rw [← hFγ_deriv.deriv, hloc_min.deriv_eq_zero]

/-- Markov bound: the Berry probability that `∫_{B(0, 2R+2)} F^2 > R^{d+2}` vanishes as `R → ∞`. -/
lemma markov_l2_ball_tendsto_zero {d : ℕ} (hd : 1 ≤ d)
    {μ : ProbabilityMeasure (Field d)} (hBerry : IsBerryLaw μ) :
    Tendsto (fun R : ℕ => (μ : Measure (Field d))
      {F : Field d | ((R : ℝ) ^ (d + 2)) <
        ∫ y in Metric.ball (0 : Space d) (2 * (R : ℝ) + 2), (F y) ^ 2}) atTop (𝓝 0) := by
  let BadL2 (R : ℕ) : Set (Field d) :=
    {F : Field d | ((R : ℝ) ^ (d + 2)) < ∫ y in Metric.ball (0 : Space d) (2 * (R : ℝ) + 2), (F y) ^ 2}
  have hle : ∀ R : ℕ, 1 ≤ R →
      (μ : Measure (Field d)) (BadL2 R) ≤
        ENNReal.ofReal (volume.real (Metric.ball (0 : Space d) 1) * (2 * (R : ℝ) + 2) ^ d / (R : ℝ) ^ (d + 2)) := by
    intro R hR1
    have hR_pos : (0 : ℝ) < (R : ℝ) := by exact_mod_cast (by omega : 0 < R)
    obtain ⟨hprod_int, hexp_ball⟩ := berry_integrable_and_expectation_l2_ball hd hBerry (2 * (R : ℝ) + 2)
    let f : Field d → ℝ := fun F => ∫ y in Metric.ball (0 : Space d) (2 * (R : ℝ) + 2), (F y) ^ 2
    have hf_int : Integrable f (μ : Measure (Field d)) := hprod_int.integral_prod_left
    have hf_nn : ∀ F : Field d, 0 ≤ f F := fun F =>
      setIntegral_nonneg measurableSet_ball fun _ _ => sq_nonneg _
    have hmark := mul_meas_ge_le_lintegral₀ hf_int.aemeasurable.ennreal_ofReal (ENNReal.ofReal ((R : ℝ) ^ (d + 2)))
    have hsub_bad : BadL2 R ⊆ {F : Field d | ENNReal.ofReal ((R : ℝ) ^ (d + 2)) ≤ ENNReal.ofReal (f F)} :=
      fun F hF => ENNReal.ofReal_le_ofReal (le_of_lt hF)
    have hlint_eq : ∫⁻ F : Field d, ENNReal.ofReal (f F) ∂(μ : Measure (Field d)) =
        ENNReal.ofReal (volume.real (Metric.ball (0 : Space d) (2 * (R : ℝ) + 2))) := by
      rw [← ofReal_integral_eq_lintegral_ofReal hf_int (ae_of_all _ hf_nn), hexp_ball]
    have hvol_scale : volume.real (Metric.ball (0 : Space d) (2 * (R : ℝ) + 2)) =
        volume.real (Metric.ball (0 : Space d) 1) * (2 * (R : ℝ) + 2) ^ d := by
      have : Nontrivial (Space d) := ⟨⟨EuclideanSpace.single (⟨0, by omega⟩ : Fin d) (1 : ℝ), 0, fun h => by
        have := congr_arg (fun v : Space d => v ⟨0, by omega⟩) h; simp at this⟩⟩
      have h1 := Measure.addHaar_ball volume (0 : Space d) (by positivity : (0 : ℝ) ≤ 2 * (R : ℝ) + 2)
      rw [Measure.real, Measure.real, h1, finrank_euclideanSpace_fin, ENNReal.toReal_mul,
        ENNReal.toReal_ofReal (by positivity : (0 : ℝ) ≤ (2 * (R : ℝ) + 2) ^ d), mul_comm]
    rw [hlint_eq, hvol_scale] at hmark
    have hmul_le : ENNReal.ofReal ((R : ℝ) ^ (d + 2)) * (μ : Measure (Field d)) (BadL2 R) ≤
        ENNReal.ofReal (volume.real (Metric.ball (0 : Space d) 1) * (2 * (R : ℝ) + 2) ^ d) :=
      (mul_le_mul_of_nonneg_left (measure_mono hsub_bad) bot_le).trans hmark
    have hRpow_pos : (0 : ℝ≥0∞) < ENNReal.ofReal ((R : ℝ) ^ (d + 2)) :=
      ENNReal.ofReal_pos.2 (by positivity)
    have hRpow_ne_top : ENNReal.ofReal ((R : ℝ) ^ (d + 2)) ≠ ⊤ := ENNReal.ofReal_ne_top
    rw [ENNReal.ofReal_div_of_pos (by positivity)]
    exact (ENNReal.le_div_iff_mul_le (Or.inl hRpow_pos.ne') (Or.inl hRpow_ne_top)).2 (by rwa [mul_comm])
  have hdom : Tendsto (fun R : ℕ =>
      ENNReal.ofReal (volume.real (Metric.ball (0 : Space d) 1) * (2 * (R : ℝ) + 2) ^ d / (R : ℝ) ^ (d + 2)))
      atTop (𝓝 0) := by
    rw [← ENNReal.ofReal_zero]
    refine ENNReal.continuous_ofReal.continuousAt.tendsto.comp ?_
    have hbound_R : ∀ᶠ R : ℕ in atTop,
        0 ≤ volume.real (Metric.ball (0 : Space d) 1) * (2 * (R : ℝ) + 2) ^ d / (R : ℝ) ^ (d + 2) ∧
        volume.real (Metric.ball (0 : Space d) 1) * (2 * (R : ℝ) + 2) ^ d / (R : ℝ) ^ (d + 2) ≤
          (volume.real (Metric.ball (0 : Space d) 1) * 4 ^ d) * ((R : ℝ)⁻¹) := by
      filter_upwards [eventually_ge_atTop 1] with R hR1
      have hR_pos : (0 : ℝ) < (R : ℝ) := by exact_mod_cast (by omega : 0 < R)
      have hR_ge1 : (1 : ℝ) ≤ (R : ℝ) := by exact_mod_cast hR1
      refine ⟨by positivity, ?_⟩
      have hnum : (2 * (R : ℝ) + 2) ^ d ≤ (4 * (R : ℝ)) ^ d :=
        pow_le_pow_left₀ (by positivity) (by linarith) d
      rw [mul_pow] at hnum
      have hpow_split : (R : ℝ) ^ (d + 2) = (R : ℝ) ^ d * (R : ℝ) * (R : ℝ) := by ring
      rw [hpow_split, div_le_iff₀ (by positivity)]
      have hle1 : volume.real (Metric.ball (0 : Space d) 1) * (2 * (R : ℝ) + 2) ^ d ≤
          volume.real (Metric.ball (0 : Space d) 1) * (4 ^ d * (R : ℝ) ^ d) :=
        mul_le_mul_of_nonneg_left hnum ENNReal.toReal_nonneg
      have hle2 : volume.real (Metric.ball (0 : Space d) 1) * (4 ^ d * (R : ℝ) ^ d) ≤
          volume.real (Metric.ball (0 : Space d) 1) * (4 ^ d * (R : ℝ) ^ d) * (R : ℝ) :=
        le_mul_of_one_le_right (by positivity) hR_ge1
      have hrhs : volume.real (Metric.ball (0 : Space d) 1) * 4 ^ d * (R : ℝ)⁻¹ *
          ((R : ℝ) ^ d * (R : ℝ) * (R : ℝ)) =
          volume.real (Metric.ball (0 : Space d) 1) * (4 ^ d * (R : ℝ) ^ d) * (R : ℝ) := by
        field_simp [hR_pos.ne']
      linarith
    refine squeeze_zero' (hbound_R.mono fun _ h => h.1) (hbound_R.mono fun _ h => h.2) ?_
    simpa using (tendsto_inv_atTop_zero.comp tendsto_natCast_atTop_atTop).const_mul
      (volume.real (Metric.ball (0 : Space d) 1) * 4 ^ d)
  exact tendsto_of_tendsto_of_tendsto_of_le_of_le' tendsto_const_nhds hdom
    (Eventually.of_forall fun _ => bot_le) (by filter_upwards [eventually_ge_atTop 1] with R hR1; exact hle R hR1)

/-- **Step 4 Main Theorem**: Under the Berry law in `d ≥ 3`, the event that the nodal domain of `0`
is unbounded yet has finite volume `≤ M` has probability `0`! -/
theorem measure_unbounded_finiteVolume_eq_zero {d : ℕ} (hd : 3 ≤ d)
    {μ : ProbabilityMeasure (Field d)} (hBerry : IsBerryLaw μ) (M : ℝ) :
    (μ : Measure (Field d))
      {F : Field d | IsHelmholtzGlobal F ∧ F 0 ≠ 0 ∧
        ¬ Bornology.IsBounded (connectedComponentIn {z : Space d | F z ≠ 0} 0) ∧
        volume (connectedComponentIn {z : Space d | F z ≠ 0} 0) ≤ ENNReal.ofReal M} = 0 := by
  have hd1 : 1 ≤ d := by omega
  let ε₀ : ℝ := caccioppoliVolThresh d
  have hε₀_pos : 0 < ε₀ := caccioppoliVolThresh_pos
  -- Split by `R₀ : ℕ` where `volume (C0 \ ball 0 R₀) ≤ ENNReal.ofReal ε₀`.
  let A (R₀ : ℕ) : Set (Field d) :=
    {F : Field d | IsHelmholtzGlobal F ∧ F 0 ≠ 0 ∧
      ¬ Bornology.IsBounded (connectedComponentIn {z : Space d | F z ≠ 0} 0) ∧
      volume (connectedComponentIn {z : Space d | F z ≠ 0} 0 \ Metric.ball (0 : Space d) (R₀ : ℝ)) ≤
        ENNReal.ofReal ε₀}
  have hsub_union : {F : Field d | IsHelmholtzGlobal F ∧ F 0 ≠ 0 ∧
      ¬ Bornology.IsBounded (connectedComponentIn {z : Space d | F z ≠ 0} 0) ∧
      volume (connectedComponentIn {z : Space d | F z ≠ 0} 0) ≤ ENNReal.ofReal M} ⊆
      ⋃ R₀ : ℕ, A R₀ := by
    intro F ⟨hF_helm, hF0, hunb, hvol_le⟩
    set C0 : Set (Space d) := connectedComponentIn {z : Space d | F z ≠ 0} 0
    have hC0_mem : C0 ∈ nodalDomains univ F :=
      ⟨0, ⟨mem_univ _, hF0⟩, by simp [C0]⟩
    have hC0_open : IsOpen C0 := (nodalDomain_props isOpen_univ hC0_mem).1
    have hfin : volume C0 ≠ ⊤ := (hvol_le.trans_lt ENNReal.ofReal_lt_top).ne
    let s : ℕ → Set (Space d) := fun n => C0 \ Metric.ball (0 : Space d) (n : ℝ)
    have hs_meas : ∀ n : ℕ, NullMeasurableSet (s n) volume := fun n =>
      (hC0_open.measurableSet.diff measurableSet_ball).nullMeasurableSet
    have hs_anti : Antitone s := fun m n hmn =>
      Set.sdiff_subset_sdiff_right (Metric.ball_subset_ball (by exact_mod_cast hmn))
    have hs_fin : ∃ n : ℕ, volume (s n) ≠ ⊤ :=
      ⟨0, ne_top_of_le_ne_top hfin (measure_mono Set.sdiff_subset)⟩
    have hs_inter : (⋂ n : ℕ, s n) = ∅ := by
      ext x
      simp only [s, Set.mem_iInter, Set.mem_sdiff, Metric.mem_ball, dist_zero_right,
        Set.mem_empty_iff_false, iff_false, not_forall]
      refine ⟨⌈‖x‖⌉₊ + 1, fun h => h.2 ?_⟩
      have h1 : ‖x‖ ≤ (⌈‖x‖⌉₊ : ℝ) := Nat.le_ceil _
      push_cast; linarith
    have htend := tendsto_measure_iInter_atTop hs_meas hs_anti hs_fin
    rw [hs_inter, measure_empty] at htend
    have hpos_enn : (0 : ℝ≥0∞) < ENNReal.ofReal ε₀ := ENNReal.ofReal_pos.2 hε₀_pos
    obtain ⟨R₀, hR₀⟩ := (htend.eventually (Iio_mem_nhds hpos_enn)).exists
    exact Set.mem_iUnion.2 ⟨R₀, hF_helm, hF0, hunb, hR₀.le⟩
  -- For each fixed `R₀ : ℕ`, prove `μ (A R₀) = 0` by sending radius `R : ℕ → ∞`.
  have hA_zero : ∀ R₀ : ℕ, (μ : Measure (Field d)) (A R₀) = 0 := by
    intro R₀
    let BadL2 (R : ℕ) : Set (Field d) :=
      {F : Field d | ((R : ℝ) ^ (d + 2)) < ∫ y in Metric.ball (0 : Space d) (2 * (R : ℝ) + 2), (F y) ^ 2}
    have hmarkov : Tendsto (fun R : ℕ => (μ : Measure (Field d)) (BadL2 R)) atTop (𝓝 0) :=
      markov_l2_ball_tendsto_zero hd1 hBerry
    -- Good-L² part: `μ (A R₀ \ BadL2 R) → 0` exponentially fast as `R → ∞`!
    let C₁ : ℝ := helmholtzL2Const d
    let C₂ : ℝ := pointwiseL2Const d
    have hC1_pos : 0 < C₁ := helmholtzL2Const_pos d
    have hC2_pos : 0 < C₂ := pointwiseL2Const_pos d
    have hgood_bound : ∀ R : ℕ, R₀ + 10 ≤ R →
        (μ : Measure (Field d)) (A R₀ \ BadL2 R) ≤
          ENNReal.ofReal (2 * (d : ℝ) * (2 * (R : ℝ) * Real.sqrt (d : ℝ) + 3) ^ (d - 1) *
            (2 * (C₂ * (1 / Real.sqrt 10) ^ (R - R₀ - 2) * (R : ℝ) ^ d +
              2 * (C₁ * (R : ℝ) ^ d) *
                (min 1 (Real.sqrt (C₂ * (1 / Real.sqrt 10) ^ (R - R₀ - 2) * (R : ℝ) ^ d))) ^ 2)) *
            (4 * Real.sqrt (d : ℝ) * (C₁ * (R : ℝ) ^ d)) ^ (d - 1)) := by
      intro R hR_ge
      have hR_ge1 : (1 : ℝ) ≤ (R : ℝ) := by exact_mod_cast (by omega : 1 ≤ R)
      have hR_pos : (0 : ℝ) < (R : ℝ) := by linarith
      let M_R : ℝ := C₁ * (R : ℝ) ^ d
      have hM_R_pos : 0 < M_R := by positivity
      let δ_R : ℝ := C₂ * (1 / Real.sqrt 10) ^ (R - R₀ - 2) * (R : ℝ) ^ d
      have hδ_R_pos : 0 < δ_R := by positivity
      let η_R : ℝ := min 1 (Real.sqrt δ_R)
      have hη_R_pos : 0 < η_R := lt_min one_pos (Real.sqrt_pos.2 hδ_R_pos)
      have hη_R_le1 : η_R ≤ 1 := min_le_left _ _
      -- Show `A R₀ \ BadL2 R` is contained in the sphere small-tang-critical event with `(R, M_R, δ_R)`.
      have hsub_ev : A R₀ \ BadL2 R ⊆
          {F : Field d | IsHelmholtzGlobal F ∧
            (∀ w ∈ Metric.ball (0 : Space d) ((R : ℝ) + 2),
              ‖fderiv ℝ (F : Space d → ℝ) w‖ + ‖iteratedFDeriv ℝ 2 (F : Space d → ℝ) w‖ ≤ M_R) ∧
            ∃ y ∈ Metric.sphere (0 : Space d) (R : ℝ), |F y| ≤ δ_R ∧
              ∀ w : Space d, inner ℝ w y = 0 → fderiv ℝ (F : Space d → ℝ) y w = 0} := by
        rintro F ⟨⟨hF_helm, hF0, hunb, hvol_tail⟩, hnot_bad⟩
        have hl2_le : ∫ y in Metric.ball (0 : Space d) (2 * (R : ℝ) + 2), (F y) ^ 2 ≤ (R : ℝ) ^ (d + 2) :=
          not_lt.1 hnot_bad
        have hF_Cinf : ContDiff ℝ ∞ (F : Space d → ℝ) := contDiff_of_isHelmholtzGlobal hF_helm
        have hF_C2 : ContDiff ℝ 2 (F : Space d → ℝ) := hF_Cinf.of_le (by simp)
        have hF_lap : ∀ y : Space d, -(Δ (F : Space d → ℝ)) y = F y := laplacian_of_isHelmholtzGlobal hF_helm
        refine ⟨hF_helm, ?_, ?_⟩
        · -- `C¹ + C²` bound on `B(0, R + 2)` from `deriv_le_l2_of_isHelmholtzGlobal`.
          intro w hw
          have hsub_w : Metric.ball w (1 / 2) ⊆ Metric.ball (0 : Space d) (2 * (R : ℝ) + 2) := by
            intro z hz
            rw [Metric.mem_ball, dist_eq_norm] at hz
            rw [Metric.mem_ball, dist_zero_right] at hw ⊢
            have htri : ‖z‖ ≤ ‖z - w‖ + ‖w‖ := by
              calc ‖z‖ = ‖(z - w) + w‖ := by congr 1; abel
                _ ≤ ‖z - w‖ + ‖w‖ := norm_add_le _ _
            linarith
          have hint_big : IntegrableOn (fun y : Space d => (F y) ^ 2)
              (Metric.ball (0 : Space d) (2 * (R : ℝ) + 2)) volume :=
            ((F.continuous.pow 2).continuousOn.integrableOn_compact
              (isCompact_closedBall 0 (2 * (R : ℝ) + 2))).mono_set Metric.ball_subset_closedBall
          have hl2_w : ∫ y in Metric.ball w (1 / 2), (F y) ^ 2 ≤ (R : ℝ) ^ (d + 2) :=
            (setIntegral_mono_set hint_big (ae_of_all _ fun _ => sq_nonneg _) hsub_w.eventuallySubset).trans hl2_le
          have hsqrt_le : Real.sqrt (∫ y in Metric.ball w (1 / 2), (F y) ^ 2) ≤ (R : ℝ) ^ d := by
            have hpow_le : (R : ℝ) ^ (d + 2) ≤ ((R : ℝ) ^ d) ^ 2 := by
              rw [← pow_mul]
              exact pow_le_pow_right₀ hR_ge1 (by omega)
            calc Real.sqrt (∫ y in Metric.ball w (1 / 2), (F y) ^ 2)
                ≤ Real.sqrt (((R : ℝ) ^ d) ^ 2) := Real.sqrt_le_sqrt (hl2_w.trans hpow_le)
              _ = (R : ℝ) ^ d := Real.sqrt_sq (by positivity)
          exact (deriv_le_l2_of_isHelmholtzGlobal hF_helm w).trans
            (mul_le_mul_of_nonneg_left hsqrt_le hC1_pos.le)
        · -- Tangential critical point `y ∈ C0 ∩ sphere 0 R` with exponentially small `|F y|`.
          set C0 : Set (Space d) := connectedComponentIn {z : Space d | F z ≠ 0} 0
          have hC0_mem : C0 ∈ nodalDomains univ F := ⟨0, ⟨mem_univ _, hF0⟩, by simp [C0]⟩
          have h0_mem : (0 : Space d) ∈ C0 := mem_connectedComponentIn hF0
          obtain ⟨y, ⟨hyC0, hyS⟩, htang⟩ := exists_tang_critical_on_sphere_of_unbounded
            (hF_C2.of_le one_le_two) hC0_mem h0_mem hunb hR_pos
          refine ⟨y, hyS, ?_, htang⟩
          have hy_norm : ‖y‖ = (R : ℝ) := mem_sphere_zero_iff_norm.1 hyS
          have hC0_open : IsOpen C0 := (nodalDomain_props isOpen_univ hC0_mem).1
          -- Step 4C pointwise bound on `B(y, 1/2)` ≤ `B(y, 1)`.
          have hpt := pointwise_le_l2_of_helmholtz_nodalDomain hd hF_C2 hF_lap hC0_mem hyC0
          have hF2_ball1 : IntegrableOn (fun z : Space d => C0.indicator (fun w => (F w) ^ 2) z)
              (Metric.ball y 1) volume :=
            (((F.continuous.pow 2).continuousOn.integrableOn_compact
              (isCompact_closedBall y 1)).mono_set Metric.ball_subset_closedBall).indicator hC0_open.measurableSet
          have hhalf_le_one : ∫ z in Metric.ball y (1 / 2), C0.indicator (fun w => (F w) ^ 2) z ≤
              ∫ z in Metric.ball y 1, C0.indicator (fun w => (F w) ^ 2) z :=
            setIntegral_mono_set hF2_ball1
              (ae_of_all _ fun z => by by_cases hz : z ∈ C0 <;> simp [hz, sq_nonneg])
              (Metric.ball_subset_ball (by norm_num : (1 / 2 : ℝ) ≤ 1)).eventuallySubset
          -- Step 4B exponential `L²` decay from Module 1 (`l2_decay_nodalDomain`)!
          have hdecay := l2_decay_nodalDomain hd hF_Cinf hF_lap hC0_mem hvol_tail hR_ge hyS
          -- Also `∫_{B(0, 2R)} F^2 ≤ ∫_{B(0, 2R + 2)} F^2 ≤ R^(d+2)`.
          have hint_big : IntegrableOn (fun z : Space d => (F z) ^ 2)
              (Metric.ball (0 : Space d) (2 * (R : ℝ) + 2)) volume :=
            ((F.continuous.pow 2).continuousOn.integrableOn_compact
              (isCompact_closedBall 0 (2 * (R : ℝ) + 2))).mono_set Metric.ball_subset_closedBall
          have h2R_le : ∫ z in Metric.ball (0 : Space d) (2 * (R : ℝ)), (F z) ^ 2 ≤ (R : ℝ) ^ (d + 2) :=
            (setIntegral_mono_set hint_big (ae_of_all _ fun _ => sq_nonneg _)
              (Metric.ball_subset_ball (by linarith : 2 * (R : ℝ) ≤ 2 * (R : ℝ) + 2)).eventuallySubset).trans hl2_le
          have hl2_y : ∫ z in Metric.ball y (1 / 2), C0.indicator (fun w => (F w) ^ 2) z ≤
              (1 / 10 : ℝ) ^ (R - R₀ - 2) * (R : ℝ) ^ (d + 2) :=
            hhalf_le_one.trans (hdecay.trans (mul_le_mul_of_nonneg_left h2R_le (by positivity)))
          have hpow_le : (R : ℝ) ^ (d + 2) ≤ ((R : ℝ) ^ d) ^ 2 := by
            rw [← pow_mul]; exact pow_le_pow_right₀ hR_ge1 (by omega)
          have hsqrt_y : Real.sqrt (∫ z in Metric.ball y (1 / 2), C0.indicator (fun w => (F w) ^ 2) z) ≤
              (1 / Real.sqrt 10) ^ (R - R₀ - 2) * (R : ℝ) ^ d := by
            calc Real.sqrt (∫ z in Metric.ball y (1 / 2), C0.indicator (fun w => (F w) ^ 2) z)
                ≤ Real.sqrt ((1 / 10 : ℝ) ^ (R - R₀ - 2) * ((R : ℝ) ^ d) ^ 2) :=
                  Real.sqrt_le_sqrt (hl2_y.trans (mul_le_mul_of_nonneg_left hpow_le (by positivity)))
              _ = Real.sqrt ((1 / 10 : ℝ) ^ (R - R₀ - 2)) * Real.sqrt (((R : ℝ) ^ d) ^ 2) :=
                  Real.sqrt_mul (by positivity) _
              _ = (1 / Real.sqrt 10) ^ (R - R₀ - 2) * (R : ℝ) ^ d := by
                  have hsq_r : Real.sqrt ((1 / 10 : ℝ) ^ (R - R₀ - 2)) = (1 / Real.sqrt 10) ^ (R - R₀ - 2) := by
                    have h1 : ((1 / Real.sqrt 10 : ℝ) ^ (R - R₀ - 2)) ^ 2 = (1 / 10 : ℝ) ^ (R - R₀ - 2) := by
                      rw [← pow_mul, mul_comm _ 2, pow_mul, div_pow, one_pow, Real.sq_sqrt (by norm_num)]
                    rw [← h1, Real.sqrt_sq (by positivity)]
                  rw [hsq_r, Real.sqrt_sq (by positivity)]
          exact hpt.trans (by
            have := mul_le_mul_of_nonneg_left hsqrt_y hC2_pos.le
            dsimp only [δ_R, C₂]; linarith)
      have hbd := (measure_mono hsub_ev).trans
        (sphere_small_tang_critical_bound hd hBerry hR_pos hM_R_pos hδ_R_pos.le hη_R_pos hη_R_le1)
      refine hbd.trans (ENNReal.ofReal_le_ofReal ?_)
      have h1R : 1 + 1 / (R : ℝ) ≤ 2 := by
        have : 1 / (R : ℝ) ≤ 1 := (div_le_one hR_pos).2 hR_ge1
        linarith
      have hf1 : 2 * (δ_R + (1 + 1 / (R : ℝ)) * M_R * η_R ^ 2) ≤ 2 * (δ_R + 2 * M_R * η_R ^ 2) := by
        gcongr
      have hf2 : (2 * Real.sqrt (d : ℝ) * (1 + 1 / (R : ℝ)) * M_R) ^ (d - 1) ≤
          (4 * Real.sqrt (d : ℝ) * M_R) ^ (d - 1) := by
        refine pow_le_pow_left₀ (by positivity) ?_ _
        calc 2 * Real.sqrt (d : ℝ) * (1 + 1 / (R : ℝ)) * M_R
            ≤ 2 * Real.sqrt (d : ℝ) * 2 * M_R := by gcongr
          _ = 4 * Real.sqrt (d : ℝ) * M_R := by ring
      have hmul12 := mul_le_mul hf1 hf2 (by positivity) (by positivity)
      have hmul_all := mul_le_mul_of_nonneg_left hmul12
        (show 0 ≤ 2 * (d : ℝ) * (2 * (R : ℝ) * Real.sqrt (d : ℝ) + 3) ^ (d - 1) by positivity)
      linarith
    -- Show the RHS of `hgood_bound` tends to `0` as `R → ∞` (polynomial × `(1/√10)^R → 0`).
    have hgood_tend : Tendsto (fun R : ℕ => (μ : Measure (Field d)) (A R₀ \ BadL2 R)) atTop (𝓝 0) := by
      -- First prove `∀ k : ℕ, Tendsto (fun R : ℕ => (R : ℝ) ^ k * (1 / √10) ^ R) atTop (𝓝 0)`.
      have hpoly_exp : ∀ k : ℕ, Tendsto (fun R : ℕ => (R : ℝ) ^ k * (1 / Real.sqrt 10) ^ R) atTop (𝓝 0) := by
        intro k
        have hr_lt : (1 / Real.sqrt 10 : ℝ) < 1 := by
          rw [div_lt_one (Real.sqrt_pos.2 (by norm_num))]
          have : (1 : ℝ) < Real.sqrt 10 := by
            rw [← Real.sqrt_one]; exact Real.sqrt_lt_sqrt zero_le_one (by norm_num)
          exact this
        have hr_pos : (0 : ℝ) < 1 / Real.sqrt 10 := by positivity
        -- Use `tendsto_pow_const_mul_const_pow_of_lt_one` or elementary ratio bound!
        -- Elementary proof: `r = 1 / √10 < 1/2`? Wait: `√10 > 3`, so `1/√10 < 1/3 < 1/2`!
        have hr_lt_half : (1 / Real.sqrt 10 : ℝ) ≤ 1 / 2 := by
          rw [div_le_div_iff₀ (Real.sqrt_pos.2 (by norm_num)) (by norm_num : (0 : ℝ) < 2)]
          have : (2 : ℝ) ≤ Real.sqrt 10 := by
            rw [show (2 : ℝ) = Real.sqrt 4 by norm_num]; exact Real.sqrt_le_sqrt (by norm_num)
          linarith
        -- For every `m : ℕ`, `m ^ k / 2 ^ m → 0`: proved by induction or `Nat.pow_le`!
        -- Even simpler: `Real.tendsto_pow_mul_exp_neg_atTop_nhds_zero`!
        have hlog_pos : 0 < Real.log (Real.sqrt 10) := Real.log_pos (by
          rw [← Real.sqrt_one]; exact Real.sqrt_lt_sqrt zero_le_one (by norm_num))
        have hcomp := (Real.tendsto_pow_mul_exp_neg_atTop_nhds_zero k).comp
          ((tendsto_natCast_atTop_atTop).const_mul_atTop hlog_pos)
        have hdiv := hcomp.div_const ((Real.log (Real.sqrt 10)) ^ k)
        rw [zero_div] at hdiv
        refine hdiv.congr fun R => ?_
        dsimp only [Function.comp_apply]
        have hlog_pow_ne : (Real.log (Real.sqrt 10)) ^ k ≠ 0 := pow_ne_zero k hlog_pos.ne'
        have hexp : Real.exp (-(Real.log (Real.sqrt 10) * (R : ℝ))) = (1 / Real.sqrt 10) ^ R := by
          rw [Real.exp_neg, ← Real.rpow_def_of_pos (Real.sqrt_pos.2 (by norm_num)),
            Real.rpow_natCast, inv_eq_one_div, one_div_pow]
        rw [mul_pow, hexp]
        field_simp [hlog_pow_ne]
      -- Now bound the RHS of `hgood_bound` by `K_big * (R : ℝ) ^ (d^2 + 2*d) * (1 / √10) ^ R`.
      let r : ℝ := 1 / Real.sqrt 10
      have hr_pos : 0 < r := by positivity
      let K_big : ℝ := 2 * (d : ℝ) * (2 * Real.sqrt (d : ℝ) + 3) ^ (d - 1) *
        (2 * (C₂ * (1 + 2 * C₁) * r⁻¹ ^ (R₀ + 2))) * (4 * Real.sqrt (d : ℝ) * C₁) ^ (d - 1)
      have hdom : Tendsto (fun R : ℕ => ENNReal.ofReal (K_big * ((R : ℝ) ^ (d * d + 2 * d) * r ^ R)))
          atTop (𝓝 0) := by
        rw [← ENNReal.ofReal_zero]
        refine ENNReal.continuous_ofReal.continuousAt.tendsto.comp ?_
        simpa only [mul_zero] using (hpoly_exp (d * d + 2 * d)).const_mul K_big
      refine tendsto_of_tendsto_of_tendsto_of_le_of_le' tendsto_const_nhds hdom
        (Eventually.of_forall fun _ => bot_le) ?_
      filter_upwards [eventually_ge_atTop (R₀ + 10)] with R hR_ge
      have hR_ge1 : (1 : ℝ) ≤ (R : ℝ) := by exact_mod_cast (by omega : 1 ≤ R)
      have hR_pos : (0 : ℝ) < (R : ℝ) := by linarith
      refine (hgood_bound R hR_ge).trans (ENNReal.ofReal_le_ofReal ?_)
      have hmin_sq : (min 1 (Real.sqrt (C₂ * r ^ (R - R₀ - 2) * (R : ℝ) ^ d))) ^ 2 ≤
          C₂ * r ^ (R - R₀ - 2) * (R : ℝ) ^ d := by
        have hsq := pow_le_pow_left₀ (le_min zero_le_one (Real.sqrt_nonneg _))
          (min_le_right (1 : ℝ) (Real.sqrt (C₂ * r ^ (R - R₀ - 2) * (R : ℝ) ^ d))) 2
        rwa [Real.sq_sqrt (show (0 : ℝ) ≤ C₂ * r ^ (R - R₀ - 2) * (R : ℝ) ^ d by positivity)] at hsq
      have hr_shift : r ^ (R - R₀ - 2) = r⁻¹ ^ (R₀ + 2) * r ^ R := by
        have hadd : R = (R - R₀ - 2) + (R₀ + 2) := by omega
        have hpow : r ^ R = r ^ (R - R₀ - 2) * r ^ (R₀ + 2) := by rw [← pow_add, ← hadd]
        rw [hpow, mul_left_comm, ← mul_pow, inv_mul_cancel₀ hr_pos.ne', one_pow, mul_one]
      have hfac1 : (2 * (R : ℝ) * Real.sqrt (d : ℝ) + 3) ^ (d - 1) ≤
          (2 * Real.sqrt (d : ℝ) + 3) ^ (d - 1) * (R : ℝ) ^ (d - 1) := by
        rw [← mul_pow]
        refine pow_le_pow_left₀ (by positivity) ?_ _
        nlinarith [Real.sqrt_nonneg (d : ℝ)]
      have hfac2 : C₂ * r ^ (R - R₀ - 2) * (R : ℝ) ^ d +
          2 * (C₁ * (R : ℝ) ^ d) * (min 1 (Real.sqrt (C₂ * r ^ (R - R₀ - 2) * (R : ℝ) ^ d))) ^ 2 ≤
          C₂ * (1 + 2 * C₁) * r⁻¹ ^ (R₀ + 2) * (R : ℝ) ^ (2 * d) * r ^ R := by
        have h1 : 2 * (C₁ * (R : ℝ) ^ d) * (min 1 (Real.sqrt (C₂ * r ^ (R - R₀ - 2) * (R : ℝ) ^ d))) ^ 2 ≤
            2 * C₁ * C₂ * r ^ (R - R₀ - 2) * (R : ℝ) ^ (2 * d) := by
          have hmul := mul_le_mul_of_nonneg_left hmin_sq (show 0 ≤ 2 * (C₁ * (R : ℝ) ^ d) by positivity)
          have heq : 2 * (C₁ * (R : ℝ) ^ d) * (C₂ * r ^ (R - R₀ - 2) * (R : ℝ) ^ d) =
              2 * C₁ * C₂ * r ^ (R - R₀ - 2) * (R : ℝ) ^ (2 * d) := by
            rw [show 2 * d = d + d by omega, pow_add]; ring
          linarith
        have h2 : C₂ * r ^ (R - R₀ - 2) * (R : ℝ) ^ d ≤ C₂ * r ^ (R - R₀ - 2) * (R : ℝ) ^ (2 * d) := by
          refine mul_le_mul_of_nonneg_left (pow_le_pow_right₀ hR_ge1 (by omega)) (by positivity)
        rw [hr_shift] at h1 h2 ⊢
        linarith
      have hfac3 : (4 * Real.sqrt (d : ℝ) * (C₁ * (R : ℝ) ^ d)) ^ (d - 1) =
          (4 * Real.sqrt (d : ℝ) * C₁) ^ (d - 1) * (R : ℝ) ^ (d * (d - 1)) := by
        rw [show 4 * Real.sqrt (d : ℝ) * (C₁ * (R : ℝ) ^ d) =
            (4 * Real.sqrt (d : ℝ) * C₁) * (R : ℝ) ^ d by ring, mul_pow, ← pow_mul]
      have hpow_tot : (R : ℝ) ^ (d - 1) * (R : ℝ) ^ (2 * d) * (R : ℝ) ^ (d * (d - 1)) ≤
          (R : ℝ) ^ (d * d + 2 * d) := by
        rw [← pow_add, ← pow_add]
        refine pow_le_pow_right₀ hR_ge1 ?_
        have h1 : d * (d - 1) + d = d * d := by
          calc d * (d - 1) + d = d * ((d - 1) + 1) := by ring
            _ = d * d := by rw [Nat.sub_add_cancel (by omega)]
        omega
      rw [hfac3]
      calc 2 * (d : ℝ) * (2 * (R : ℝ) * Real.sqrt (d : ℝ) + 3) ^ (d - 1) *
            (2 * (C₂ * r ^ (R - R₀ - 2) * (R : ℝ) ^ d +
              2 * (C₁ * (R : ℝ) ^ d) * (min 1 (Real.sqrt (C₂ * r ^ (R - R₀ - 2) * (R : ℝ) ^ d))) ^ 2)) *
            ((4 * Real.sqrt (d : ℝ) * C₁) ^ (d - 1) * (R : ℝ) ^ (d * (d - 1)))
          ≤ 2 * (d : ℝ) * ((2 * Real.sqrt (d : ℝ) + 3) ^ (d - 1) * (R : ℝ) ^ (d - 1)) *
            (2 * (C₂ * (1 + 2 * C₁) * r⁻¹ ^ (R₀ + 2) * (R : ℝ) ^ (2 * d) * r ^ R)) *
            ((4 * Real.sqrt (d : ℝ) * C₁) ^ (d - 1) * (R : ℝ) ^ (d * (d - 1))) := by
              gcongr
        _ = K_big * ((R : ℝ) ^ (d - 1) * (R : ℝ) ^ (2 * d) * (R : ℝ) ^ (d * (d - 1)) * r ^ R) := by
              dsimp only [K_big]; ring
        _ ≤ K_big * ((R : ℝ) ^ (d * d + 2 * d) * r ^ R) := by
              gcongr
    -- Conclude `μ (A R₀) = 0` from `μ (A R₀) ≤ μ (BadL2 R) + μ (A R₀ \ BadL2 R) → 0`.
    have hsum_tend : Tendsto (fun R : ℕ =>
        (μ : Measure (Field d)) (BadL2 R) + (μ : Measure (Field d)) (A R₀ \ BadL2 R)) atTop (𝓝 0) := by
      simpa using hmarkov.add hgood_tend
    have hconst_le : ∀ R : ℕ, (μ : Measure (Field d)) (A R₀) ≤
        (μ : Measure (Field d)) (BadL2 R) + (μ : Measure (Field d)) (A R₀ \ BadL2 R) := fun R => by
      have hsub : A R₀ ⊆ BadL2 R ∪ (A R₀ \ BadL2 R) := fun F hF => by
        by_cases h : F ∈ BadL2 R
        · exact Or.inl h
        · exact Or.inr ⟨hF, h⟩
      exact (measure_mono hsub).trans (measure_union_le _ _)
    exact le_antisymm (ge_of_tendsto' hsum_tend hconst_le) bot_le
  exact measure_mono_null hsub_union (measure_iUnion_null hA_zero)


end BerryGaussian

section NodalStability
open scoped Classical

/-! ### Part 4.1: Regularity & Bad Component Event Definitions + Berry Almost-Sure Regularity -/

/-- Regularity of a continuous field on `closedBall 0 L`: Helmholtz on `ball 0 (L + 1)`,
no critical zeros on `closedBall 0 L`, and `{F = 0}` transverse to `sphere 0 L`. -/
def IsRegularOnClosedBall {d : ℕ} (L : ℝ) (F : Field d) : Prop :=
  IsHelmholtzOnBall (L + 1) F ∧
  (∀ x ∈ Metric.closedBall (0 : Space d) L, F x = 0 → fderiv ℝ (F : Space d → ℝ) x ≠ 0) ∧
  (∀ x ∈ Metric.sphere (0 : Space d) L, F x = 0 →
    ∃ w : Space d, inner ℝ w x = 0 ∧ fderiv ℝ (F : Space d → ℝ) x w ≠ 0)

/-- Event that the nodal component of `0` exits `ball 0 R` while having volume `≤ M` inside `ball 0 R`. -/
def BadComponentEvent {d : ℕ} (R M : ℝ) (F : Field d) : Prop :=
  F 0 ≠ 0 ∧
  ¬ (connectedComponentIn {z : Space d | F z ≠ 0} 0 ⊆ Metric.ball (0 : Space d) R) ∧
  volume (connectedComponentIn {z ∈ Metric.ball (0 : Space d) R | F z ≠ 0} 0) ≤ ENNReal.ofReal M

lemma isHelmholtzOnBall_neg {d : ℕ} {R : ℝ} {u : Field d} (hu : IsHelmholtzOnBall R u) :
    IsHelmholtzOnBall R (-u) := by
  refine ⟨fun x hx => ?_, fun x hx => ?_⟩
  · have h1 := hu.1 x hx
    change -u x = ∫ y : Space d, (-u y) * helmholtzKernel d (x - y)
    simp_rw [neg_mul]
    rw [integral_neg]
    exact congrArg Neg.neg h1
  · have h2 := hu.2 x hx
    change ∫ y : Space d, (-u y) * helmholtzResidKernel d (x - y) = 0
    simp_rw [neg_mul]
    rw [integral_neg]
    change -convField (helmholtzResidKernel d) u x = 0
    rw [h2, neg_zero]

lemma isRegularOnClosedBall_neg {d : ℕ} {L : ℝ} {F : Field d} (hReg : IsRegularOnClosedBall L F) :
    IsRegularOnClosedBall L (-F) := by
  have hfderiv_neg : ∀ x : Space d, fderiv ℝ ((-F : Field d) : Space d → ℝ) x = -fderiv ℝ (F : Space d → ℝ) x := by
    intro x
    change fderiv ℝ (fun y => -F y) x = -fderiv ℝ (F : Space d → ℝ) x
    exact fderiv_neg
  refine ⟨isHelmholtzOnBall_neg hReg.1, ?_, ?_⟩
  · intro x hx hFx
    have hFx0 : F x = 0 := by simpa using hFx
    rw [hfderiv_neg]
    exact neg_ne_zero.2 (hReg.2.1 x hx hFx0)
  · intro x hx hFx
    have hFx0 : F x = 0 := by simpa using hFx
    obtain ⟨w, hw_perp, hw_ne⟩ := hReg.2.2 x hx hFx0
    refine ⟨w, hw_perp, ?_⟩
    rw [hfderiv_neg, neg_apply]
    exact neg_ne_zero.2 hw_ne

/-- Under the Berry law (`d ≥ 3`), almost every field is regular on `closedBall 0 L`. -/
theorem measure_not_isRegularOnClosedBall_eq_zero {d : ℕ} (hd : 3 ≤ d)
    {μ : ProbabilityMeasure (Field d)} (hBerry : IsBerryLaw μ) {L : ℝ} (hL : 0 < L) :
    (μ : Measure (Field d)) {F : Field d | ¬ IsRegularOnClosedBall L F} = 0 := by
  have hsub : {F : Field d | ¬ IsRegularOnClosedBall L F} ⊆
      {F : Field d | ¬ IsHelmholtzGlobal F} ∪
      ({F : Field d | IsHelmholtzGlobal F ∧
          ∃ y ∈ Metric.closedBall (0 : Space d) L, F y = 0 ∧ fderiv ℝ (F : Space d → ℝ) y = 0} ∪
       {F : Field d | IsHelmholtzGlobal F ∧
          ∃ y ∈ Metric.sphere (0 : Space d) L, F y = 0 ∧
            ∀ w : Space d, inner ℝ w y = 0 → fderiv ℝ (F : Space d → ℝ) y w = 0}) := by
    intro F hnot
    by_cases hH : IsHelmholtzGlobal F
    · right
      by_cases h1 : ∀ x ∈ Metric.closedBall (0 : Space d) L, F x = 0 → fderiv ℝ (F : Space d → ℝ) x ≠ 0
      · right
        refine ⟨hH, ?_⟩
        by_contra h2
        push Not at h2
        exact hnot ⟨isHelmholtzOnBall_of_global hH, h1, h2⟩
      · left
        push Not at h1
        exact ⟨hH, h1⟩
    · exact Or.inl hH
  refine measure_mono_null hsub ?_
  have h1 := ae_isHelmholtzGlobal_of_berry hd hBerry
  have h2 := ae_no_critical_zeros_on_closedBall hd hBerry hL
  have h3 := ae_transverse_sphere hd hBerry hL
  exact measure_union_null h1 (measure_union_null h2 h3)

/-! ### Part 4.2: Compact-Open Uniform Neighborhoods & Monotone-Ray Lemmas -/

/-- Every compact set `K` and `ε > 0` yield an open neighborhood of `F` in `Field d`
on which `|u y - F y| < ε` for all `y ∈ K`. -/
lemma exists_open_compact_uniform_nhd {d : ℕ} {K : Set (Space d)} (hK : IsCompact K)
    (F : Field d) {ε : ℝ} (hε : 0 < ε) :
    ∃ V : Set (Field d), IsOpen V ∧ F ∈ V ∧ ∀ u ∈ V, ∀ y ∈ K, |u y - F y| < ε := by
  have : CompactSpace K := isCompact_iff_compactSpace.1 hK
  let ι : C(K, Space d) := ⟨Subtype.val, continuous_subtype_val⟩
  let V : Set (Field d) := (fun u : Field d => u.comp ι) ⁻¹' Metric.ball (F.comp ι) ε
  refine ⟨V, Metric.isOpen_ball.preimage (ContinuousMap.continuous_precomp ι),
    Metric.mem_ball_self hε, fun u hu y hy => ?_⟩
  have h1 : |u y - F y| = ‖(u.comp ι - F.comp ι) ⟨y, hy⟩‖ := by
    simp [Real.norm_eq_abs, ι]
  rw [h1]
  have h2 := ContinuousMap.norm_coe_le_norm (u.comp ι - F.comp ι) ⟨y, hy⟩
  have h3 : ‖u.comp ι - F.comp ι‖ < ε := by
    simpa [V, Metric.mem_ball, dist_eq_norm] using hu
  exact h2.trans_lt h3

/-- 1D directional monotonicity along a ray `t ↦ y + t • e` when `fderiv u · e ≥ c`. -/
lemma monotone_ray_lower {d : ℕ} {L r c : ℝ} {u : Field d} {x₀ e y : Space d}
    (hu_C1 : ContDiffOn ℝ 1 (u : Space d → ℝ) (Metric.ball 0 (L + 1)))
    (he_norm : ‖e‖ = 1) (_hr : 0 < r)
    (hball_sub : Metric.closedBall x₀ (2 * r) ⊆ Metric.ball (0 : Space d) (L + 1))
    (hderiv_lb : ∀ z ∈ Metric.closedBall x₀ (2 * r), c ≤ fderiv ℝ (u : Space d → ℝ) z e)
    (hy : y ∈ Metric.ball x₀ r) {t : ℝ} (ht : t ∈ Icc (0 : ℝ) r) :
    u y + c * t ≤ u (y + t • e) := by
  rcases ht.1.eq_or_lt with rfl | ht_pos
  · simp
  let g : ℝ → ℝ := fun s => u (y + s • e)
  have hseg : ∀ s ∈ Icc (0 : ℝ) t, y + s • e ∈ Metric.closedBall x₀ (2 * r) := fun s hs => by
    rw [Metric.mem_closedBall, dist_eq_norm]
    have h1 : (y + s • e) - x₀ = (y - x₀) + s • e := by abel
    rw [h1]
    have hy' : ‖y - x₀‖ < r := by simpa [Metric.mem_ball, dist_eq_norm] using hy
    calc ‖(y - x₀) + s • e‖ ≤ ‖y - x₀‖ + ‖s • e‖ := norm_add_le _ _
      _ = ‖y - x₀‖ + s := by rw [norm_smul, Real.norm_of_nonneg hs.1, he_norm, mul_one]
      _ ≤ 2 * r := by linarith [hs.2, ht.2]
  have hg_deriv : ∀ s ∈ Icc (0 : ℝ) t, HasDerivAt g (fderiv ℝ (u : Space d → ℝ) (y + s • e) e) s := by
    intro s hs
    have hmem : y + s • e ∈ Metric.ball (0 : Space d) (L + 1) := hball_sub (hseg s hs)
    have hdiff : DifferentiableAt ℝ (u : Space d → ℝ) (y + s • e) :=
      (hu_C1.differentiableOn one_ne_zero (y + s • e) hmem).differentiableAt (Metric.isOpen_ball.mem_nhds hmem)
    have hline : HasDerivAt (fun τ : ℝ => y + τ • e) e s := by
      simpa using ((hasDerivAt_id s).smul_const e).const_add y
    exact hdiff.hasFDerivAt.comp_hasDerivAt s hline
  have hg_cont : ContinuousOn g (Icc 0 t) := fun s hs => (hg_deriv s hs).continuousAt.continuousWithinAt
  obtain ⟨ξ, hξ, hslope⟩ := exists_hasDerivAt_eq_slope g
    (fun s => fderiv ℝ (u : Space d → ℝ) (y + s • e) e) ht_pos hg_cont
    (fun s hs => hg_deriv s (Ioo_subset_Icc_self hs))
  have hlb : c ≤ (g t - g 0) / (t - 0) := hslope ▸ hderiv_lb _ (hseg ξ (Ioo_subset_Icc_self hξ))
  rw [sub_zero, le_div_iff₀ ht_pos] at hlb
  have hg0 : g 0 = u y := by simp [g]
  dsimp only [g] at hlb
  rw [zero_smul, add_zero] at hlb
  linarith

/-- If `fderiv u · e ≥ c > 0` on `closedBall x₀ (2r)` and `u y > 0` for `y ∈ ball x₀ r`,
then the segment `[0, r] ∋ s ↦ y + s • e` stays in `{u > 0}` and connects `y` to `y + r • e`. -/
lemma monotone_ray_connect_pos {d : ℕ} {L r c : ℝ} {u : Field d} {x₀ e y : Space d}
    (hu_C1 : ContDiffOn ℝ 1 (u : Space d → ℝ) (Metric.ball 0 (L + 1)))
    (he_norm : ‖e‖ = 1) (hr : 0 < r) (hc : 0 < c)
    (hball_sub : Metric.closedBall x₀ (2 * r) ⊆ Metric.ball (0 : Space d) (L + 1))
    (hderiv_lb : ∀ z ∈ Metric.closedBall x₀ (2 * r), c ≤ fderiv ℝ (u : Space d → ℝ) z e)
    (hy : y ∈ Metric.ball x₀ r) (huy : 0 < u y) :
    y + r • e ∈ connectedComponentIn {z : Space d | u z ≠ 0} y := by
  let seg : Set (Space d) := (fun s : ℝ => y + s • e) '' Icc 0 r
  have hseg_conn : IsPreconnected seg :=
    (isPreconnected_Icc (a := (0 : ℝ)) (b := r)).image _
      (continuous_const.add (continuous_id.smul continuous_const)).continuousOn
  have hseg_sub : seg ⊆ {z : Space d | u z ≠ 0} := by
    rintro z ⟨s, hs, rfl⟩
    have hge := monotone_ray_lower hu_C1 he_norm hr hball_sub hderiv_lb hy hs
    have hpos : 0 < u (y + s • e) := by nlinarith [hs.1]
    exact hpos.ne'
  have hy_seg : y ∈ seg := ⟨0, ⟨le_rfl, hr.le⟩, by simp⟩
  have hsub := hseg_conn.subset_connectedComponentIn hy_seg hseg_sub
  exact hsub ⟨r, ⟨hr.le, le_rfl⟩, rfl⟩

/-! ### Part 4.3: Unified Positive Zero Charts for Regular Helmholtz Fields -/

/-- A local monotone-ray chart around a zero `x` of `F` on `closedBall 0 L` for the positive side `{F > 0}`. -/
structure PosZeroChart {d : ℕ} (L : ℝ) (F : Field d) (x : Space d) where
  e : Space d
  m : ℝ
  r : ℝ
  ρ : ℝ
  he_norm : ‖e‖ = 1
  hm_pos : 0 < m
  hr_pos : 0 < r
  hr_lt : r < 1 / 8
  hρ_pos : 0 < ρ
  hρ_lt : 2 * ρ < r
  hball_sub : Metric.closedBall x (2 * r) ⊆ Metric.ball (0 : Space d) (L + 1 / 4)
  hderiv_lb : ∀ y ∈ Metric.closedBall x (2 * r), (3 / 4) * m ≤ fderiv ℝ (F : Space d → ℝ) y e
  hF_pole : ∀ z ∈ Metric.closedBall (x + r • e) (2 * ρ), (m / 4) * r ≤ F z
  hside : Metric.closedBall x (2 * r) ⊆ Metric.ball (0 : Space d) L ∨
          (x + r • e) ∉ Metric.closedBall (0 : Space d) L

/-- Every zero `x ∈ closedBall 0 L` of a regular field `F` admits a `PosZeroChart`. -/
lemma exists_posZeroChart {d : ℕ} {L : ℝ} (hL : 0 < L) {F : Field d}
    (hReg : IsRegularOnClosedBall L F) {x : Space d}
    (hx : x ∈ Metric.closedBall (0 : Space d) L) (hFx : F x = 0) :
    Nonempty (PosZeroChart L F x) := by
  have hF_Cinf : ContDiffOn ℝ ∞ (F : Space d → ℝ) (Metric.ball 0 (L + 1)) :=
    contDiffOn_of_isHelmholtzOnBall hReg.1
  have hF_C1 : ContDiffOn ℝ 1 (F : Space d → ℝ) (Metric.ball 0 (L + 1)) :=
    hF_Cinf.of_le (by simp)
  have hx_norm : ‖x‖ ≤ L := by simpa [Metric.mem_closedBall, dist_zero_right] using hx
  have hx_ball1 : x ∈ Metric.ball (0 : Space d) (L + 1) := by
    rw [Metric.mem_ball, dist_zero_right]; linarith
  -- Choose unit direction `e` with `fderiv F x e > 0` (and `inner e x > 0` if `‖x‖ = L`).
  obtain ⟨e, he_norm, hm_pos, he_side⟩ :
      ∃ e : Space d, ‖e‖ = 1 ∧ 0 < fderiv ℝ (F : Space d → ℝ) x e ∧
        (‖x‖ < L ∨ 0 < inner ℝ e x) := by
    rcases hx_norm.lt_or_eq with hlt | heq
    · have hne : fderiv ℝ (F : Space d → ℝ) x ≠ 0 := hReg.2.1 x hx hFx
      obtain ⟨v, hv⟩ : ∃ v : Space d, fderiv ℝ (F : Space d → ℝ) x v ≠ 0 := by
        by_contra hall; push Not at hall; exact hne (ContinuousLinearMap.ext hall)
      let v' : Space d := if 0 < fderiv ℝ (F : Space d → ℝ) x v then v else -v
      have hv'_pos : 0 < fderiv ℝ (F : Space d → ℝ) x v' := by
        dsimp only [v']
        split_ifs with hpos
        · exact hpos
        · rw [map_neg]; exact neg_pos.2 (lt_of_le_of_ne (not_lt.1 hpos) hv)
      have hv'_ne : v' ≠ 0 := fun h0 => by rw [h0, map_zero] at hv'_pos; exact lt_irrefl 0 hv'_pos
      have hnorm_pos : 0 < ‖v'‖ := norm_pos_iff.2 hv'_ne
      refine ⟨‖v'‖⁻¹ • v', ?_, ?_, Or.inl hlt⟩
      · rw [norm_smul, Real.norm_of_nonneg (inv_nonneg.2 hnorm_pos.le), inv_mul_cancel₀ hnorm_pos.ne']
      · rw [map_smul, smul_eq_mul]; exact mul_pos (inv_pos.2 hnorm_pos) hv'_pos
    · have hxS : x ∈ Metric.sphere (0 : Space d) L := by rwa [mem_sphere_zero_iff_norm]
      obtain ⟨w, hw_perp, hw_ne⟩ := hReg.2.2 x hxS hFx
      let w' : Space d := if 0 < fderiv ℝ (F : Space d → ℝ) x w then w else -w
      have hw'_perp : inner ℝ w' x = 0 := by
        dsimp only [w']; split_ifs
        · exact hw_perp
        · rw [inner_neg_left, hw_perp, neg_zero]
      have hw'_pos : 0 < fderiv ℝ (F : Space d → ℝ) x w' := by
        dsimp only [w']
        split_ifs with hpos
        · exact hpos
        · rw [map_neg]; exact neg_pos.2 (lt_of_le_of_ne (not_lt.1 hpos) hw_ne)
      let a : ℝ := fderiv ℝ (F : Space d → ℝ) x w'
      let b : ℝ := |fderiv ℝ (F : Space d → ℝ) x x|
      let τ : ℝ := a / (2 * (b + 1))
      have hτ_pos : 0 < τ := by dsimp only [τ, a, b]; positivity
      let v : Space d := w' + τ • x
      have hv_inner : 0 < inner ℝ v x := by
        dsimp only [v]
        rw [inner_add_left, hw'_perp, zero_add, real_inner_smul_left, real_inner_self_eq_norm_sq, heq]
        positivity
      have hv_df : 0 < fderiv ℝ (F : Space d → ℝ) x v := by
        dsimp only [v]
        rw [map_add, map_smul, smul_eq_mul]
        have h1 : -b ≤ fderiv ℝ (F : Space d → ℝ) x x := neg_abs_le _
        have h2 : τ * (-b) ≤ τ * fderiv ℝ (F : Space d → ℝ) x x := mul_le_mul_of_nonneg_left h1 hτ_pos.le
        have h3 : τ * b < a / 2 := by
          dsimp only [τ]
          rw [div_mul_eq_mul_div, div_lt_div_iff₀ (by positivity : (0 : ℝ) < 2 * (b + 1)) (by norm_num)]
          have hb_nn : 0 ≤ b := abs_nonneg _
          nlinarith [hw'_pos]
        dsimp only [a] at h3 ⊢; linarith
      have hv_ne : v ≠ 0 := fun h0 => by rw [h0, inner_zero_left] at hv_inner; exact lt_irrefl 0 hv_inner
      have hnorm_pos : 0 < ‖v‖ := norm_pos_iff.2 hv_ne
      refine ⟨‖v‖⁻¹ • v, ?_, ?_, Or.inr ?_⟩
      · rw [norm_smul, Real.norm_of_nonneg (inv_nonneg.2 hnorm_pos.le), inv_mul_cancel₀ hnorm_pos.ne']
      · rw [map_smul, smul_eq_mul]; exact mul_pos (inv_pos.2 hnorm_pos) hv_df
      · rw [real_inner_smul_left]; exact mul_pos (inv_pos.2 hnorm_pos) hv_inner
  let m : ℝ := fderiv ℝ (F : Space d → ℝ) x e
  -- Continuity of `y ↦ fderiv F y e` at `x`.
  have hdf_cont : ContinuousAt (fun y : Space d => fderiv ℝ (F : Space d → ℝ) y e) x := by
    have hcontOn : ContinuousOn (fun y : Space d => fderiv ℝ (F : Space d → ℝ) y) (Metric.ball 0 (L + 1)) :=
      hF_C1.continuousOn_fderiv_of_isOpen Metric.isOpen_ball le_rfl
    exact ((hcontOn.continuousAt (Metric.isOpen_ball.mem_nhds hx_ball1)).clm_apply continuousAt_const)
  have hdf_nhds : {y : Space d | (3 / 4) * m < fderiv ℝ (F : Space d → ℝ) y e} ∈ 𝓝 x :=
    hdf_cont.preimage_mem_nhds (Ioi_mem_nhds (by dsimp only [m]; linarith))
  obtain ⟨r₀, hr₀_pos, hr₀_sub⟩ := Metric.mem_nhds_iff.1 hdf_nhds
  let r_cap : ℝ := if ‖x‖ < L then min (1 / 16) ((L - ‖x‖) / 4) else 1 / 16
  have hr_cap_pos : 0 < r_cap := by
    dsimp only [r_cap]; split_ifs with hlt
    · exact lt_min (by norm_num) (by linarith)
    · norm_num
  let r : ℝ := min (r₀ / 4) r_cap
  have hr_pos : 0 < r := lt_min (by positivity) hr_cap_pos
  have hr_lt : r < 1 / 8 := by
    have h1 : r ≤ r_cap := min_le_right _ _
    have h2 : r_cap ≤ 1 / 16 := by
      dsimp only [r_cap]; split_ifs
      · exact min_le_left _ _
      · exact le_rfl
    linarith
  have hball_sub : Metric.closedBall x (2 * r) ⊆ Metric.ball (0 : Space d) (L + 1 / 4) := by
    intro y hy
    rw [Metric.mem_closedBall, dist_eq_norm] at hy
    rw [Metric.mem_ball, dist_zero_right]
    calc ‖y‖ = ‖(y - x) + x‖ := by congr 1; abel
      _ ≤ ‖y - x‖ + ‖x‖ := norm_add_le _ _
      _ < L + 1 / 4 := by linarith
  have hderiv_lb : ∀ y ∈ Metric.closedBall x (2 * r), (3 / 4) * m ≤ fderiv ℝ (F : Space d → ℝ) y e := by
    intro y hy
    have hy_ball : y ∈ Metric.ball x r₀ := by
      rw [Metric.mem_closedBall] at hy
      rw [Metric.mem_ball]
      have : r ≤ r₀ / 4 := min_le_left _ _
      linarith
    exact le_of_lt (hr₀_sub hy_ball)
  -- Check `F (x + r • e) ≥ (3 / 4) * m * r > (m / 4) * r`.
  have hball_sub1 : Metric.closedBall x (2 * r) ⊆ Metric.ball (0 : Space d) (L + 1) :=
    hball_sub.trans (Metric.ball_subset_ball (by linarith))
  have hFp_ge : (3 / 4) * m * r ≤ F (x + r • e) := by
    have h1 := monotone_ray_lower hF_C1 he_norm hr_pos hball_sub1 hderiv_lb
      (Metric.mem_ball_self hr_pos) ⟨hr_pos.le, le_rfl⟩
    rw [hFx, zero_add] at h1
    exact h1
  have hFp_gt : (m / 4) * r < F (x + r • e) := by nlinarith
  have hp_nhds : {z : Space d | (m / 4) * r < F z} ∈ 𝓝 (x + r • e) :=
    F.continuous.continuousAt.preimage_mem_nhds (Ioi_mem_nhds hFp_gt)
  obtain ⟨ρ₀, hρ₀_pos, hρ₀_sub⟩ := Metric.mem_nhds_iff.1 hp_nhds
  let ρ : ℝ := min (ρ₀ / 4) (r / 4)
  have hρ_pos : 0 < ρ := lt_min (by positivity) (by positivity)
  have hρ_lt : 2 * ρ < r := by
    have : ρ ≤ r / 4 := min_le_right _ _
    linarith
  have hF_pole : ∀ z ∈ Metric.closedBall (x + r • e) (2 * ρ), (m / 4) * r ≤ F z := by
    intro z hz
    have hz_ball : z ∈ Metric.ball (x + r • e) ρ₀ := by
      rw [Metric.mem_closedBall] at hz
      rw [Metric.mem_ball]
      have : ρ ≤ ρ₀ / 4 := min_le_left _ _
      linarith
    exact le_of_lt (hρ₀_sub hz_ball)
  have hside : Metric.closedBall x (2 * r) ⊆ Metric.ball (0 : Space d) L ∨
      (x + r • e) ∉ Metric.closedBall (0 : Space d) L := by
    rcases hx_norm.lt_or_eq with hlt | hx_eq
    · left
      intro y hy
      rw [Metric.mem_closedBall, dist_eq_norm] at hy
      rw [Metric.mem_ball, dist_zero_right]
      have hr_le : r ≤ (L - ‖x‖) / 4 := by
        have h1 : r ≤ r_cap := min_le_right _ _
        dsimp only [r_cap] at h1
        rw [ite_eq_left hlt] at h1
        exact h1.trans (min_le_right _ _)
      calc ‖y‖ = ‖(y - x) + x‖ := by congr 1; abel
        _ ≤ ‖y - x‖ + ‖x‖ := norm_add_le _ _
        _ < L := by linarith
    · right
      have hinner : 0 < inner ℝ e x := he_side.resolve_left (by linarith)
      rw [Metric.mem_closedBall, dist_zero_right, not_le]
      have hsq : L ^ 2 < ‖x + r • e‖ ^ 2 := by
        rw [norm_add_sq_real, hx_eq, norm_smul, Real.norm_of_nonneg hr_pos.le, he_norm, mul_one,
          real_inner_smul_right, real_inner_comm]
        nlinarith [sq_pos_of_pos hr_pos]
      nlinarith [norm_nonneg (x + r • e)]
  exact ⟨⟨e, m, r, ρ, he_norm, hm_pos, hr_pos, hr_lt, hρ_pos, hρ_lt, hball_sub, hderiv_lb, hF_pole, hside⟩⟩

/-- Every point `y ∈ ball x (2ρ)` where `u y > 0` connects in `{u ≠ 0}` to the chart pole `x + r • e`,
provided `u` is `C¹`-close and `C⁰`-close to `F`. -/
lemma PosZeroChart.connect_to_pole {d : ℕ} {L : ℝ} {F u : Field d} {x : Space d}
    (ch : PosZeroChart L F x)
    (hu_C1 : ContDiffOn ℝ 1 (u : Space d → ℝ) (Metric.ball 0 (L + 1)))
    (hdu : ∀ z ∈ Metric.closedBall x (2 * ch.r),
      ‖fderiv ℝ (u : Space d → ℝ) z - fderiv ℝ (F : Space d → ℝ) z‖ ≤ ch.m / 4)
    (hupole : ∀ z ∈ Metric.closedBall (x + ch.r • ch.e) (2 * ch.ρ), 0 < u z)
    {y : Space d} (hy : y ∈ Metric.ball x (2 * ch.ρ)) (huy : 0 < u y) :
    x + ch.r • ch.e ∈ connectedComponentIn {z : Space d | u z ≠ 0} y := by
  have hball_sub1 : Metric.closedBall x (2 * ch.r) ⊆ Metric.ball (0 : Space d) (L + 1) :=
    ch.hball_sub.trans (Metric.ball_subset_ball (by linarith))
  have hderiv_u : ∀ z ∈ Metric.closedBall x (2 * ch.r), (ch.m / 2) ≤ fderiv ℝ (u : Space d → ℝ) z ch.e := by
    intro z hz
    have hF := ch.hderiv_lb z hz
    have hdiff : |(fderiv ℝ (u : Space d → ℝ) z - fderiv ℝ (F : Space d → ℝ) z) ch.e| ≤ ch.m / 4 := by
      calc |(fderiv ℝ (u : Space d → ℝ) z - fderiv ℝ (F : Space d → ℝ) z) ch.e|
          ≤ ‖fderiv ℝ (u : Space d → ℝ) z - fderiv ℝ (F : Space d → ℝ) z‖ * ‖ch.e‖ := by
            simpa [Real.norm_eq_abs] using (fderiv ℝ (u : Space d → ℝ) z - fderiv ℝ (F : Space d → ℝ) z).le_opNorm ch.e
        _ = ‖fderiv ℝ (u : Space d → ℝ) z - fderiv ℝ (F : Space d → ℝ) z‖ := by rw [ch.he_norm, mul_one]
        _ ≤ ch.m / 4 := hdu z hz
    rw [sub_apply] at hdiff
    linarith [(abs_le.1 hdiff).1]
  have hy_r : y ∈ Metric.ball x ch.r := Metric.ball_subset_ball ch.hρ_lt.le hy
  have hray : y + ch.r • ch.e ∈ connectedComponentIn {z : Space d | u z ≠ 0} y :=
    monotone_ray_connect_pos hu_C1 ch.he_norm ch.hr_pos (by linarith [ch.hm_pos])
      hball_sub1 hderiv_u hy_r huy
  have hy_pole : y + ch.r • ch.e ∈ Metric.closedBall (x + ch.r • ch.e) (2 * ch.ρ) := by
    rw [Metric.mem_closedBall, dist_eq_norm]
    have heq : (y + ch.r • ch.e) - (x + ch.r • ch.e) = y - x := by abel
    rw [heq]
    exact le_of_lt (by simpa [Metric.mem_ball, dist_eq_norm] using hy)
  have hball_conn : IsPreconnected (Metric.closedBall (x + ch.r • ch.e) (2 * ch.ρ)) :=
    (convex_closedBall _ _).isPreconnected
  have hball_sub_ne : Metric.closedBall (x + ch.r • ch.e) (2 * ch.ρ) ⊆ {z : Space d | u z ≠ 0} :=
    fun z hz => (hupole z hz).ne'
  have hsub := hball_conn.subset_connectedComponentIn hy_pole hball_sub_ne
  rw [connectedComponentIn_eq hray]
  exact hsub (Metric.mem_closedBall_self (by linarith [ch.hρ_pos]))

/-! ### Part 4.4: Compact Connected Cores & Positive Nodal Domain Bijection -/

/-- Positive nodal domains of `F` contained in `ball 0 L`. -/
def posContainedNodalDomains {d : ℕ} (L : ℝ) (F : Field d) : Set (Set (Space d)) :=
  {D ∈ nodalDomains univ F | D ⊆ Metric.ball (0 : Space d) L ∧ ∀ x ∈ D, 0 < F x}

/-- Negative nodal domains of `F` contained in `ball 0 L`. -/
def negContainedNodalDomains {d : ℕ} (L : ℝ) (F : Field d) : Set (Set (Space d)) :=
  {D ∈ nodalDomains univ F | D ⊆ Metric.ball (0 : Space d) L ∧ ∀ x ∈ D, F x < 0}

/-- Helper: given a compact subset `A` of an open connected set `D ⊆ Space d` and a basepoint `q ∈ D`,
there exists a compact connected set `P` with `q ∈ P`, `A ⊆ P`, and `P ⊆ D`. -/
lemma exists_compact_connected_superset_in_open {d : ℕ} {D A : Set (Space d)}
    (hD_open : IsOpen D) (hD_conn : IsConnected D) (hA_comp : IsCompact A)
    (hA_sub : A ⊆ D) {q : Space d} (hq : q ∈ D) :
    ∃ P : Set (Space d), IsCompact P ∧ IsConnected P ∧ q ∈ P ∧ A ⊆ P ∧ P ⊆ D := by
  have hD_path : IsPathConnected D := (hD_open.isConnected_iff_isPathConnected).1 hD_conn
  have hcov_ex : ∀ a ∈ A, ∃ s : ℝ, 0 < s ∧ Metric.closedBall a s ⊆ D := by
    intro a ha
    obtain ⟨r, hr, hball⟩ := Metric.isOpen_iff.1 hD_open a (hA_sub ha)
    exact ⟨r / 2, by positivity, (Metric.closedBall_subset_ball (by linarith)).trans hball⟩
  choose s hs_pos hs_sub using hcov_ex
  -- Cover compact `A` by finitely many `Metric.ball a (s a)`.
  have hA_cov : A ⊆ ⋃ a : A, Metric.ball (a : Space d) (s a a.2) := by
    intro a ha
    exact Set.mem_iUnion.2 ⟨⟨a, ha⟩, Metric.mem_ball_self (hs_pos a ha)⟩
  obtain ⟨T, hT_cov⟩ := hA_comp.elim_finite_subcover (fun a : A => Metric.ball (a : Space d) (s a a.2))
    (fun _ => Metric.isOpen_ball) hA_cov
  -- For each `a ∈ T`, choose a path `γ a : Path q a` inside `D`.
  have hpath_ex : ∀ a : A, ∃ γ : Path q (a : Space d), ∀ t, γ t ∈ D := fun a => by
    obtain ⟨γ, hγ⟩ := hD_path.joinedIn q hq a (hA_sub a.2)
    exact ⟨γ, hγ⟩
  choose γ hγ_sub using hpath_ex
  let piece : A → Set (Space d) := fun a => Metric.closedBall (a : Space d) (s a a.2) ∪ range (γ a)
  let P : Set (Space d) := {q} ∪ ⋃ a ∈ T, piece a
  have hpiece_comp : ∀ a : A, IsCompact (piece a) := fun a =>
    (isCompact_closedBall _ _).union (isCompact_range (γ a).continuous)
  have hpiece_sub : ∀ a : A, piece a ⊆ D := fun a =>
    union_subset (hs_sub a a.2) (by rintro _ ⟨t, rfl⟩; exact hγ_sub a t)
  have hpiece_conn : ∀ a : A, IsPreconnected (piece a) := fun a => by
    have hball_conn : IsPreconnected (Metric.closedBall (a : Space d) (s a a.2)) :=
      (convex_closedBall _ _).isPreconnected
    have hpath_conn : IsPreconnected (range (γ a)) := by
      rw [← Set.image_univ]
      exact isPreconnected_univ.image (γ a) (γ a).continuous.continuousOn
    refine hball_conn.union' ⟨(a : Space d), Metric.mem_closedBall_self (hs_pos a a.2).le, ?_⟩ hpath_conn
    exact ⟨1, (γ a).target⟩
  have hq_piece : ∀ a : A, q ∈ piece a := fun a => Or.inr ⟨0, (γ a).source⟩
  have hP_comp : IsCompact P :=
    isCompact_singleton.union (T.isCompact_biUnion fun a _ => hpiece_comp a)
  have hP_preconn : IsPreconnected P := by
    have heq : P = ⋃₀ insert ({q} : Set (Space d)) (piece '' (T : Set A)) := by
      ext z; simp [P]
    rw [heq]
    refine isPreconnected_sUnion q _ ?_ ?_
    · rintro S (rfl | ⟨a, _, rfl⟩)
      · exact mem_singleton q
      · exact hq_piece a
    · rintro S (rfl | ⟨a, _, rfl⟩)
      · exact isPreconnected_singleton
      · exact hpiece_conn a
  refine ⟨P, hP_comp, ⟨⟨q, Or.inl rfl⟩, hP_preconn⟩, Or.inl rfl, ?_, ?_⟩
  · intro a ha
    obtain ⟨b, hbT, hab⟩ := Set.mem_iUnion₂.1 (hT_cov ha)
    exact Or.inr (Set.mem_iUnion₂.2 ⟨b, hbT, Or.inl (Metric.ball_subset_closedBall hab)⟩)
  · exact union_subset (singleton_subset_iff.2 hq) (iUnion₂_subset fun a _ => hpiece_sub a)

/-- **Core stability theorem (positive side)**: around any regular field `F` on `closedBall 0 L`,
there is an open neighborhood `V` of `F` in `Field d` such that for every Helmholtz field `u ∈ V`,
there is an explicit map `D ↦ W D` giving a bijection `posContainedNodalDomains L F ≃ posContainedNodalDomains L u`,
with `D ∩ ball 0 L ∩ {u > 0} ⊆ W D`. -/
theorem exists_open_nhd_pos_nodal_bijection {d : ℕ} {L : ℝ} (hL : 0 < L) {F : Field d}
    (hReg : IsRegularOnClosedBall L F) :
    ∃ V : Set (Field d), IsOpen V ∧ F ∈ V ∧
      ∀ u ∈ V, IsHelmholtzOnBall (L + 1) u →
        ∃ W : Set (Space d) → Set (Space d),
          (∀ D ∈ posContainedNodalDomains L F,
            W D ∈ posContainedNodalDomains L u ∧
            D ∩ Metric.ball (0 : Space d) L ∩ {z : Space d | 0 < u z} ⊆ W D) ∧
          Set.InjOn W (posContainedNodalDomains L F) ∧
          Set.SurjOn W (posContainedNodalDomains L F) (posContainedNodalDomains L u) := by
  have hF_C1 : ContDiffOn ℝ 1 (F : Space d → ℝ) (Metric.ball 0 (L + 1)) :=
    (contDiffOn_of_isHelmholtzOnBall hReg.1).of_le (by simp)
  -- Step 1: Cover the compact zero set `Z_L = {x ∈ closedBall 0 L | F x = 0}` by finitely many `PosZeroChart`s.
  let ZL : Set (Space d) := {x ∈ Metric.closedBall (0 : Space d) L | F x = 0}
  have hZL_comp : IsCompact ZL :=
    (isCompact_closedBall (0 : Space d) L).inter_right (isClosed_eq F.continuous continuous_const)
  have hch_ex : ∀ x : ZL, ∃ ch : PosZeroChart L F x.1, True := fun x =>
    let ⟨ch⟩ := exists_posZeroChart hL hReg x.2.1 x.2.2; ⟨ch, trivial⟩
  choose ch _ using hch_ex
  have hZL_cov : ZL ⊆ ⋃ x : ZL, Metric.ball x.1 (ch x).ρ := fun x hx =>
    Set.mem_iUnion.2 ⟨⟨x, hx⟩, Metric.mem_ball_self (ch ⟨x, hx⟩).hρ_pos⟩
  obtain ⟨I, hI_cov⟩ := hZL_comp.elim_finite_subcover (fun x : ZL => Metric.ball x.1 (ch x).ρ)
    (fun _ => Metric.isOpen_ball) hZL_cov
  let UZ : Set (Space d) := ⋃ i ∈ I, Metric.ball i.1 (ch i).ρ
  have hUZ_open : IsOpen UZ := isOpen_biUnion fun _ _ => Metric.isOpen_ball
  let K : Set (Space d) := Metric.closedBall (0 : Space d) L \ UZ
  have hK_comp : IsCompact K := (isCompact_closedBall (0 : Space d) L).diff hUZ_open
  -- Lower bound `η₀ > 0` for `|F|` on compact `K`.
  obtain ⟨η₀, hη₀_pos, hη₀_le⟩ : ∃ η₀ > 0, ∀ z ∈ K, η₀ ≤ |F z| := by
    by_cases hKe : K.Nonempty
    · obtain ⟨z₀, hz₀K, hz₀min⟩ := hK_comp.exists_isMinOn hKe F.continuous.abs.continuousOn
      have hFz₀ : F z₀ ≠ 0 := fun h0 => hz₀K.2 (hI_cov ⟨hz₀K.1, h0⟩)
      exact ⟨|F z₀|, abs_pos.2 hFz₀, fun z hz => hz₀min hz⟩
    · exact ⟨1, one_pos, fun z hz => False.elim (hKe ⟨z, hz⟩)⟩
  -- Chart poles `p i := i.1 + r_i • e_i`.
  let p : ZL → Space d := fun i => i.1 + (ch i).r • (ch i).e
  have hFp_pos : ∀ i : ZL, 0 < F (p i) := fun i => by
    have h1 := (ch i).hF_pole (p i) (Metric.mem_closedBall_self (by linarith [(ch i).hρ_pos]))
    have h2 : 0 < ((ch i).m / 4) * (ch i).r := by nlinarith [(ch i).hm_pos, (ch i).hr_pos]
    linarith
  -- Minimum step `t₀ > 0` with `t₀ < (ch i).ρ` for all `i ∈ I`.
  obtain ⟨t₀, ht₀_pos, ht₀_lt⟩ : ∃ t₀ > 0, ∀ i ∈ I, t₀ < (ch i).ρ := by
    by_cases hIe : I.Nonempty
    · let mρ := I.inf' hIe fun i => (ch i).ρ
      have hmρ_pos : 0 < mρ := (Finset.lt_inf'_iff hIe).2 fun i _ => (ch i).hρ_pos
      refine ⟨mρ / 2, by positivity, fun i hi => ?_⟩
      have : mρ ≤ (ch i).ρ := Finset.inf'_le (f := fun i => (ch i).ρ) hi
      linarith
    · exact ⟨1, one_pos, fun i hi => False.elim (hIe ⟨i, hi⟩)⟩
  -- Step 2: Finite set `FinDom` of positive nodal domains of `F` meeting `K` or containing some `p i` (`i ∈ I`).
  have hK_dom_cov : K ⊆ ⋃ D : {D : Set (Space d) // D ∈ nodalDomains univ F}, (D : Set (Space d)) := by
    intro z hz
    have hFz : F z ≠ 0 := fun h0 => hz.2 (hI_cov ⟨hz.1, h0⟩)
    let D := connectedComponentIn {w ∈ (univ : Set (Space d)) | F w ≠ 0} z
    have hD_mem : D ∈ nodalDomains univ F := ⟨z, ⟨trivial, hFz⟩, rfl⟩
    exact Set.mem_iUnion.2 ⟨⟨D, hD_mem⟩, mem_connectedComponentIn ⟨trivial, hFz⟩⟩
  obtain ⟨TK, hTK_cov⟩ := hK_comp.elim_finite_subcover
    (fun D : {D : Set (Space d) // D ∈ nodalDomains univ F} => (D : Set (Space d)))
    (fun D => (nodalDomain_props isOpen_univ D.2).1) hK_dom_cov
  let DomK : Finset (Set (Space d)) := TK.image Subtype.val
  let DomP : Finset (Set (Space d)) := I.image fun i => connectedComponentIn {w : Space d | F w ≠ 0} (p i)
  let FinDom : Finset (Set (Space d)) :=
    (DomK ∪ DomP).filter fun D => D ∈ nodalDomains univ F ∧ ∀ z ∈ D, 0 < F z
  have hFinDom_props : ∀ D ∈ FinDom, D ∈ nodalDomains univ F ∧ ∀ z ∈ D, 0 < F z := by
    intro D hD; exact (Finset.mem_filter.1 hD).2
  have hK_pos_in_FinDom : ∀ z ∈ K, 0 < F z →
      connectedComponentIn {w : Space d | F w ≠ 0} z ∈ FinDom := by
    intro z hz hFz
    obtain ⟨D, hDTK, hzD⟩ := Set.mem_iUnion₂.1 (hTK_cov hz)
    have hD_eq : (D : Set (Space d)) = connectedComponentIn {w : Space d | F w ≠ 0} z := by
      rcases D.2 with ⟨x₀, ⟨_, hx₀⟩, hEq⟩
      have hset : {w ∈ (univ : Set (Space d)) | F w ≠ 0} = {w : Space d | F w ≠ 0} := by ext; simp
      rw [← hEq, hset] at hzD ⊢
      exact connectedComponentIn_eq hzD
    rw [← hD_eq]
    refine Finset.mem_filter.2 ⟨Finset.mem_union_left _ (Finset.mem_image.2 ⟨D, hDTK, rfl⟩), D.2, ?_⟩
    obtain ⟨_, hconn, _, hne, _⟩ := nodalDomain_props isOpen_univ D.2
    rcases constant_sign_of_isConnected_ne_zero hconn hne with hpos | hneg
    · exact hpos
    · exfalso; linarith [hneg z hzD]
  have hp_in_FinDom : ∀ i ∈ I, connectedComponentIn {w : Space d | F w ≠ 0} (p i) ∈ FinDom := by
    intro i hi
    have hset : {w ∈ (univ : Set (Space d)) | F w ≠ 0} = {w : Space d | F w ≠ 0} := by ext; simp
    have hmem : connectedComponentIn {w : Space d | F w ≠ 0} (p i) ∈ nodalDomains univ F :=
      ⟨p i, ⟨trivial, (hFp_pos i).ne'⟩, by rw [hset]⟩
    refine Finset.mem_filter.2 ⟨Finset.mem_union_right _ (Finset.mem_image.2 ⟨i, hi, rfl⟩), hmem, ?_⟩
    obtain ⟨_, hconn, _, hne, _⟩ := nodalDomain_props isOpen_univ hmem
    rcases constant_sign_of_isConnected_ne_zero hconn hne with hpos | hneg
    · exact hpos
    · exfalso; linarith [hneg (p i) (mem_connectedComponentIn (hFp_pos i).ne'), hFp_pos i]
  have hposDom_sub_FinDom : ∀ D ∈ posContainedNodalDomains L F, D ∈ FinDom := by
    intro D ⟨hD, hDsub, hDpos⟩
    obtain ⟨_, hconn, _, _, _⟩ := nodalDomain_props isOpen_univ hD
    obtain ⟨y, hyD⟩ := hconn.nonempty
    have hset : {w ∈ (univ : Set (Space d)) | F w ≠ 0} = {w : Space d | F w ≠ 0} := by ext; simp
    have hDeq : D = connectedComponentIn {w : Space d | F w ≠ 0} y := by
      rcases hD with ⟨x₀, _, rfl⟩; rw [hset] at hyD ⊢; exact connectedComponentIn_eq hyD
    by_cases hyU : y ∈ UZ
    · obtain ⟨i, hiI, hyi⟩ := Set.mem_iUnion₂.1 hyU
      have hy2 : y ∈ Metric.ball i.1 (2 * (ch i).ρ) :=
        Metric.ball_subset_ball (by linarith [(ch i).hρ_pos]) hyi
      have hconn_p := (ch i).connect_to_pole hF_C1
        (fun z _ => by simp; linarith [(ch i).hm_pos])
        (fun z hz => lt_of_lt_of_le (by nlinarith [(ch i).hm_pos, (ch i).hr_pos]) ((ch i).hF_pole z hz))
        hy2 (hDpos y hyD)
      have hDp : D = connectedComponentIn {w : Space d | F w ≠ 0} (p i) :=
        hDeq.trans (connectedComponentIn_eq hconn_p)
      rw [hDp]; exact hp_in_FinDom i hiI
    · rw [hDeq]
      exact hK_pos_in_FinDom y ⟨Metric.ball_subset_closedBall (hDsub hyD), hyU⟩ (hDpos y hyD)
  -- Step 3: For each `D ∈ FinDom`, construct compact connected core `P D ⊆ D` with basepoint `q D`.
  have hcore_ex : ∀ D : FinDom, ∃ (q : Space d) (P : Set (Space d)) (c : ℝ),
      IsCompact P ∧ IsConnected P ∧ q ∈ P ∧ P ⊆ D.1 ∧ 0 < c ∧
      (∀ z ∈ P, c ≤ F z) ∧
      ((D.1 ∩ Metric.closedBall (0 : Space d) L) \ UZ ⊆ P) ∧
      (∀ i ∈ I, p i ∈ D.1 → p i ∈ P) ∧
      (¬ (D.1 ⊆ Metric.ball (0 : Space d) L) → q ∉ Metric.ball (0 : Space d) L) := by
    intro D
    have hD_mem := (hFinDom_props D.1 D.2).1
    have hD_pos := (hFinDom_props D.1 D.2).2
    obtain ⟨hD_open, hD_conn, _, _, hD_fr⟩ := nodalDomain_props isOpen_univ hD_mem
    -- Choose basepoint `q ∈ D`: outside `ball 0 L` if `¬ D ⊆ ball 0 L`, otherwise any point of `D`.
    obtain ⟨q, hqD, hq_out⟩ : ∃ q ∈ D.1, ¬ (D.1 ⊆ Metric.ball (0 : Space d) L) → q ∉ Metric.ball (0 : Space d) L := by
      by_cases hsub : D.1 ⊆ Metric.ball (0 : Space d) L
      · obtain ⟨q, hq⟩ := hD_conn.nonempty
        exact ⟨q, hq, fun h => absurd hsub h⟩
      · obtain ⟨q, hqD, hqnot⟩ := Set.not_subset.1 hsub
        exact ⟨q, hqD, fun _ => hqnot⟩
    -- Prove `A := ((D ∩ closedBall 0 L) \ UZ) ∪ {p i | i ∈ I ∧ p i ∈ D}` is compact and `⊆ D`.
    let A1 : Set (Space d) := (D.1 ∩ Metric.closedBall (0 : Space d) L) \ UZ
    have hA1_eq : A1 = (closure D.1 ∩ Metric.closedBall (0 : Space d) L) \ UZ := by
      ext z
      simp only [A1, Set.mem_sdiff, mem_inter_iff]
      constructor
      · rintro ⟨⟨hzD, hzB⟩, hzU⟩; exact ⟨⟨subset_closure hzD, hzB⟩, hzU⟩
      · rintro ⟨⟨hzcl, hzB⟩, hzU⟩
        refine ⟨⟨?_, hzB⟩, hzU⟩
        by_contra hznot
        have hzfr : z ∈ frontier D.1 := ⟨hzcl, by rwa [hD_open.interior_eq]⟩
        have hFz0 : F z = 0 := hD_fr z hzfr trivial
        exact hzU (hI_cov ⟨hzB, hFz0⟩)
    have hA1_comp : IsCompact A1 := by
      rw [hA1_eq]
      exact ((isCompact_closedBall (0 : Space d) L).inter_left isClosed_closure).diff hUZ_open
    let A2 : Set (Space d) := ((I.filter fun i => p i ∈ D.1).image p : Set (Space d))
    have hA2_comp : IsCompact A2 := Set.Finite.isCompact (Finset.finite_toSet _)
    let A : Set (Space d) := A1 ∪ A2
    have hA_comp : IsCompact A := hA1_comp.union hA2_comp
    have hA_sub : A ⊆ D.1 := by
      rintro z (hz1 | hz2)
      · exact hz1.1.1
      · obtain ⟨i, hi, rfl⟩ := Finset.mem_image.1 (Finset.mem_coe.1 hz2)
        exact (Finset.mem_filter.1 hi).2
    obtain ⟨P, hP_comp, hP_conn, hqP, hAP, hPD⟩ :=
      exists_compact_connected_superset_in_open hD_open hD_conn hA_comp hA_sub hqD
    obtain ⟨z₀, hz₀P, hz₀min⟩ := hP_comp.exists_isMinOn ⟨q, hqP⟩ F.continuous.continuousOn
    refine ⟨q, P, F z₀, hP_comp, hP_conn, hqP, hPD, hD_pos z₀ (hPD hz₀P), fun z hz => hz₀min hz,
      subset_union_left.trans hAP, fun i hiI hpiD => hAP (Or.inr ?_), hq_out⟩
    exact Finset.mem_coe.2 (Finset.mem_image.2 ⟨i, Finset.mem_filter.2 ⟨hiI, hpiD⟩, rfl⟩)
  choose q P c hP_comp hP_conn hqP hPD hc_pos hc_le hA1_sub hp_sub hq_out using hcore_ex
  -- Step 4: Choose a single compact set `K_all` and threshold `ε > 0`.
  let K_all : Set (Space d) :=
    Metric.closedBall (0 : Space d) (L + 3 / 4) ∪ ⋃ D : FinDom, P D
  have hK_all_comp : IsCompact K_all :=
    (isCompact_closedBall _ _).union (isCompact_iUnion fun D => hP_comp D)
  -- Collect finitely many positive upper bounds for `ε`.
  let epsList : Finset ℝ :=
    {η₀ / 2} ∪
    (Finset.univ.image fun D : FinDom => c D / 2) ∪
    (I.image fun i => ((ch i).m / 4) * (ch i).r / 2) ∪
    (I.image fun i => ((ch i).m / 2) * t₀ / 2) ∪
    (I.image fun i => ((ch i).m / 4) / helmholtzC1Const d)
  have heps_ne : epsList.Nonempty := ⟨η₀ / 2, by simp [epsList]⟩
  have heps_pos : ∀ a ∈ epsList, 0 < a := by
    intro a ha
    simp only [epsList, Finset.mem_union, Finset.mem_singleton, Finset.mem_image, Finset.mem_univ,
      true_and] at ha
    rcases ha with ((((rfl | ⟨D, rfl⟩) | ⟨i, _, rfl⟩) | ⟨i, _, rfl⟩) | ⟨i, _, rfl⟩)
    · positivity
    · exact half_pos (hc_pos D)
    · have := (ch i).hm_pos; have := (ch i).hr_pos; positivity
    · have := (ch i).hm_pos; positivity
    · have := (ch i).hm_pos; have := helmholtzC1Const_pos d; positivity
  let ε : ℝ := epsList.inf' heps_ne id
  have hε_pos : 0 < ε := (Finset.lt_inf'_iff heps_ne).2 heps_pos
  have hε_le_η : ε ≤ η₀ / 2 := Finset.inf'_le id (by simp [epsList])
  have hε_le_c : ∀ D : FinDom, ε ≤ c D / 2 := fun D =>
    Finset.inf'_le id (by simp [epsList])
  have hε_le_pole : ∀ i ∈ I, ε ≤ ((ch i).m / 4) * (ch i).r / 2 := fun i hi =>
    Finset.inf'_le id (by
      simp only [epsList, Finset.mem_union, Finset.mem_image]
      exact Or.inl (Or.inl (Or.inr ⟨i, hi, rfl⟩)))
  have hε_le_step : ∀ i ∈ I, ε ≤ ((ch i).m / 2) * t₀ / 2 := fun i hi =>
    Finset.inf'_le id (by
      simp only [epsList, Finset.mem_union, Finset.mem_image]
      exact Or.inl (Or.inr ⟨i, hi, rfl⟩))
  have hε_le_c1 : ∀ i ∈ I, helmholtzC1Const d * ε ≤ (ch i).m / 4 := fun i hi => by
    have hle : ε ≤ ((ch i).m / 4) / helmholtzC1Const d := Finset.inf'_le id (by
      simp only [epsList, Finset.mem_union, Finset.mem_image]
      exact Or.inr ⟨i, hi, rfl⟩)
    have hCpos := helmholtzC1Const_pos d
    have := (le_div_iff₀ hCpos).1 hle
    linarith
  -- Build open neighborhood `V` of `F` in `Field d`.
  obtain ⟨V, hV_open, hFV, hV_unif⟩ := exists_open_compact_uniform_nhd hK_all_comp F hε_pos
  refine ⟨V, hV_open, hFV, fun u huV hu_helm => ?_⟩
  have hu_C1 : ContDiffOn ℝ 1 (u : Space d → ℝ) (Metric.ball 0 (L + 1)) :=
    (contDiffOn_of_isHelmholtzOnBall hu_helm).of_le (by simp)
  -- Key properties of `u` inherited from `|u - F| < ε` on `K_all`.
  have hdu_ch : ∀ i ∈ I, ∀ z ∈ Metric.closedBall i.1 (2 * (ch i).r),
      ‖fderiv ℝ (u : Space d → ℝ) z - fderiv ℝ (F : Space d → ℝ) z‖ ≤ (ch i).m / 4 := by
    intro i hi z hz
    have hz_ball : z ∈ Metric.ball (0 : Space d) (L + 1) :=
      Metric.ball_subset_ball (by linarith) ((ch i).hball_sub hz)
    have hball_half : Metric.closedBall z (1 / 2) ⊆ K_all := fun w hw => by
      left
      rw [Metric.mem_closedBall, dist_zero_right]
      have hz' : ‖z‖ < L + 1 / 4 := by simpa [Metric.mem_ball, dist_zero_right] using (ch i).hball_sub hz
      have hw' : ‖w - z‖ ≤ 1 / 2 := by simpa [Metric.mem_closedBall, dist_eq_norm] using hw
      calc ‖w‖ = ‖(w - z) + z‖ := by congr 1; abel
        _ ≤ ‖w - z‖ + ‖z‖ := norm_add_le _ _
        _ ≤ L + 3 / 4 := by linarith
    have h1 := fderiv_sub_le_of_isHelmholtzOnBall hu_helm hReg.1 hz_ball hε_pos.le
      (fun w hw => (hV_unif u huV w (hball_half hw)).le)
    exact h1.trans (hε_le_c1 i hi)
  have hupole_ch : ∀ i ∈ I, ∀ z ∈ Metric.closedBall (p i) (2 * (ch i).ρ), 0 < u z := by
    intro i hi z hz
    have hz_in : z ∈ K_all := by
      left
      have hz_ch : z ∈ Metric.closedBall i.1 (2 * (ch i).r) := by
        rw [Metric.mem_closedBall, dist_eq_norm] at hz ⊢
        have heq : z - i.1 = (z - p i) + (ch i).r • (ch i).e := by dsimp only [p]; abel
        rw [heq]
        calc ‖(z - p i) + (ch i).r • (ch i).e‖
            ≤ ‖z - p i‖ + ‖(ch i).r • (ch i).e‖ := norm_add_le _ _
          _ = ‖z - p i‖ + (ch i).r := by
              rw [norm_smul, Real.norm_of_nonneg (ch i).hr_pos.le, (ch i).he_norm, mul_one]
          _ ≤ 2 * (ch i).r := by linarith [(ch i).hρ_lt]
      exact Metric.ball_subset_closedBall (Metric.ball_subset_ball (by linarith) ((ch i).hball_sub hz_ch))
    have hF := (ch i).hF_pole z hz
    have hdiff := hV_unif u huV z hz_in
    have hε' := hε_le_pole i hi
    have hpos : 0 < ((ch i).m / 4) * (ch i).r := by nlinarith [(ch i).hm_pos, (ch i).hr_pos]
    linarith [(abs_lt.1 hdiff).1]
  have hu_pos_P : ∀ D : FinDom, ∀ z ∈ P D, 0 < u z := fun D z hz => by
    have hF := hc_le D z hz
    have hdiff := hV_unif u huV z (Or.inr (Set.mem_iUnion.2 ⟨D, hz⟩))
    have hε' := hε_le_c D
    linarith [(abs_lt.1 hdiff).1, hc_pos D]
  -- Helper: pushing `y ∈ ball i ρ_i` with `u y > 0` by `t₀ • e_i` yields `F w > 0` in `ball i (2ρ_i)`!
  have hpush_F : ∀ i ∈ I, ∀ y ∈ Metric.ball i.1 (ch i).ρ, 0 < u y →
      0 < F (y + t₀ • (ch i).e) := by
    intro i hi y hy huy
    have hy_in : y ∈ K_all := by
      left
      have hy_ch : y ∈ Metric.closedBall i.1 (2 * (ch i).r) :=
        Metric.ball_subset_closedBall (Metric.ball_subset_ball (by linarith [(ch i).hρ_lt, (ch i).hρ_pos]) hy)
      exact Metric.ball_subset_closedBall (Metric.ball_subset_ball (by linarith) ((ch i).hball_sub hy_ch))
    have hFy_lb : -ε < F y := by
      have hdiff := (abs_lt.1 (hV_unif u huV y hy_in)).2
      linarith
    have hball_sub1 : Metric.closedBall i.1 (2 * (ch i).r) ⊆ Metric.ball (0 : Space d) (L + 1) :=
      (ch i).hball_sub.trans (Metric.ball_subset_ball (by linarith))
    have hy_r : y ∈ Metric.ball i.1 (ch i).r :=
      Metric.ball_subset_ball (by linarith [(ch i).hρ_lt, (ch i).hρ_pos]) hy
    have ht₀_le_r : t₀ ≤ (ch i).r := by linarith [ht₀_lt i hi, (ch i).hρ_lt, (ch i).hρ_pos]
    have hray := monotone_ray_lower hF_C1 (ch i).he_norm (ch i).hr_pos hball_sub1 (ch i).hderiv_lb hy_r
      ⟨ht₀_pos.le, ht₀_le_r⟩
    have hε' := hε_le_step i hi
    have hm_t : 0 < (ch i).m * t₀ := mul_pos (ch i).hm_pos ht₀_pos
    linarith
  -- Helper: if `y ∈ ball i (2ρ_i)` and `F y > 0`, then `p i ∈ connectedComponentIn {F ≠ 0} y`.
  have hF_to_pole : ∀ i ∈ I, ∀ y ∈ Metric.ball i.1 (2 * (ch i).ρ), 0 < F y →
      p i ∈ connectedComponentIn {z : Space d | F z ≠ 0} y := fun i _ y hy hFy =>
    (ch i).connect_to_pole hF_C1 (fun _ _ => by simp; linarith [(ch i).hm_pos])
      (fun z hz => lt_of_lt_of_le (by nlinarith [(ch i).hm_pos, (ch i).hr_pos]) ((ch i).hF_pole z hz))
      hy hFy
  -- Helper: if `y ∈ ball i (2ρ_i)` and `u y > 0`, then `p i ∈ connectedComponentIn {u ≠ 0} y`.
  have hu_to_pole : ∀ i ∈ I, ∀ y ∈ Metric.ball i.1 (2 * (ch i).ρ), 0 < u y →
      p i ∈ connectedComponentIn {z : Space d | u z ≠ 0} y := fun i hi y hy huy =>
    (ch i).connect_to_pole hu_C1 (hdu_ch i hi) (hupole_ch i hi) hy huy
  -- Step 5: Define `W D` for each `D`.
  let W : Set (Space d) → Set (Space d) := fun D =>
    (D ∩ Metric.ball (0 : Space d) L ∩ {z : Space d | 0 < u z}) ∪
      ⋃ i ∈ I, if p i ∈ D then Metric.ball i.1 (ch i).ρ ∩ {z : Space d | 0 < u z} else ∅
  -- Prove the key properties of `W D` for every `D ∈ posContainedNodalDomains L F`.
  have hW_props : ∀ D ∈ posContainedNodalDomains L F,
      ∃ D' : FinDom, D'.1 = D ∧
        W D = connectedComponentIn {z : Space d | u z ≠ 0} (q D') ∧
        W D ∈ posContainedNodalDomains L u := by
    intro D hD
    have hDFin : D ∈ FinDom := hposDom_sub_FinDom D hD
    let D' : FinDom := ⟨D, hDFin⟩
    obtain ⟨hD_mem, hD_subL, hD_pos⟩ := hD
    obtain ⟨hD_open, hD_conn, _, _, _⟩ := nodalDomain_props isOpen_univ hD_mem
    have hsetF : {w ∈ (univ : Set (Space d)) | F w ≠ 0} = {w : Space d | F w ≠ 0} := by ext; simp
    have hDeq_of_mem : ∀ w ∈ D, D = connectedComponentIn {z : Space d | F z ≠ 0} w := fun w hw => by
      rcases hD_mem with ⟨x₀, _, rfl⟩; rw [hsetF] at hw ⊢; exact connectedComponentIn_eq hw
    -- 1. `W D` is open, `⊆ ball 0 L`, and `⊆ {u > 0}`.
    have hW_open : IsOpen (W D) := by
      refine ((hD_open.inter Metric.isOpen_ball).inter (isOpen_lt continuous_const u.continuous)).union ?_
      refine isOpen_biUnion fun i _ => ?_
      split_ifs
      · exact Metric.isOpen_ball.inter (isOpen_lt continuous_const u.continuous)
      · exact isOpen_empty
    have hW_pos : ∀ z ∈ W D, 0 < u z := by
      rintro z (⟨_, huz⟩ | hbi)
      · exact huz
      · obtain ⟨i, _, hz⟩ := Set.mem_iUnion₂.1 hbi
        split_ifs at hz with hpi
        · exact hz.2
        · exact False.elim hz
    have hW_subL : W D ⊆ Metric.ball (0 : Space d) L := by
      rintro z (⟨⟨_, hzL⟩, _⟩ | hbi)
      · exact hzL
      · obtain ⟨i, _, hz⟩ := Set.mem_iUnion₂.1 hbi
        split_ifs at hz with hpi
        · rcases (ch i).hside with hballL | hpout
          · exact hballL (Metric.ball_subset_closedBall
              (Metric.ball_subset_ball (by linarith [(ch i).hρ_lt, (ch i).hρ_pos]) hz.1))
          · exact False.elim (hpout (Metric.ball_subset_closedBall (hD_subL hpi)))
        · exact False.elim hz
    -- 2. `∀ z ∈ frontier (W D), u z = 0`.
    have hW_fr : ∀ z ∈ frontier (W D), u z = 0 := by
      intro z hzfr
      by_contra huz_ne
      have huz_pos : 0 < u z := by
        rcases lt_or_gt_of_ne huz_ne with hneg | hpos
        · exfalso
          have hmeet : ({w : Space d | u w < 0} ∩ W D).Nonempty :=
            mem_closure_iff.1 hzfr.1 _ (isOpen_lt u.continuous continuous_const) hneg
          obtain ⟨y, hyneg, hyW⟩ := hmeet
          have hyneg' : u y < 0 := hyneg
          linarith [hW_pos y hyW]
        · exact hpos
      have hz_clB : z ∈ Metric.closedBall (0 : Space d) L :=
        Metric.closure_ball_subset_closedBall (closure_mono hW_subL hzfr.1)
      by_cases hzU : z ∈ UZ
      · obtain ⟨j, hjI, hzj⟩ := Set.mem_iUnion₂.1 hzU
        have hopen_j : IsOpen (Metric.ball j.1 (ch j).ρ ∩ {w : Space d | 0 < u w}) :=
          Metric.isOpen_ball.inter (isOpen_lt continuous_const u.continuous)
        obtain ⟨y, ⟨hyj, hyu⟩, hyW⟩ := mem_closure_iff.1 hzfr.1 _ hopen_j ⟨hzj, huz_pos⟩
        have hpjD : p j ∈ D := by
          rcases hyW with ⟨⟨hyD, _⟩, _⟩ | hbi
          · have h1 := hF_to_pole j hjI y
              (Metric.ball_subset_ball (by linarith [(ch j).hρ_pos]) hyj) (hD_pos y hyD)
            rwa [← hDeq_of_mem y hyD] at h1
          · obtain ⟨k, hkI, hyk⟩ := Set.mem_iUnion₂.1 hbi
            split_ifs at hyk with hpkD
            · let w : Space d := y + t₀ • (ch k).e
              have hFw_pos : 0 < F w := hpush_F k hkI y hyk.1 hyk.2
              have hwk : w ∈ Metric.ball k.1 (2 * (ch k).ρ) := by
                have hyk1 : ‖y - k.1‖ < (ch k).ρ := by simpa [Metric.mem_ball, dist_eq_norm] using hyk.1
                rw [Metric.mem_ball, dist_eq_norm]
                have heq : w - k.1 = (y - k.1) + t₀ • (ch k).e := by dsimp only [w]; abel
                rw [heq]
                calc ‖(y - k.1) + t₀ • (ch k).e‖ ≤ ‖y - k.1‖ + ‖t₀ • (ch k).e‖ := norm_add_le _ _
                  _ = ‖y - k.1‖ + t₀ := by rw [norm_smul, Real.norm_of_nonneg ht₀_pos.le, (ch k).he_norm, mul_one]
                  _ < 2 * (ch k).ρ := by linarith [hyk1, ht₀_lt k hkI]
              have hwj : w ∈ Metric.ball j.1 (2 * (ch j).ρ) := by
                rw [Metric.mem_ball, dist_eq_norm] at hyj ⊢
                have heq : w - j.1 = (y - j.1) + t₀ • (ch k).e := by dsimp only [w]; abel
                rw [heq]
                calc ‖(y - j.1) + t₀ • (ch k).e‖ ≤ ‖y - j.1‖ + ‖t₀ • (ch k).e‖ := norm_add_le _ _
                  _ = ‖y - j.1‖ + t₀ := by rw [norm_smul, Real.norm_of_nonneg ht₀_pos.le, (ch k).he_norm, mul_one]
                  _ < 2 * (ch j).ρ := by linarith [hyj, ht₀_lt j hjI]
              have hpk_w := hF_to_pole k hkI w hwk hFw_pos
              have hpj_w := hF_to_pole j hjI w hwj hFw_pos
              have hcw : D = connectedComponentIn {z : Space d | F z ≠ 0} w :=
                (hDeq_of_mem (p k) hpkD).trans (connectedComponentIn_eq hpk_w).symm
              rwa [hcw]
            · exact False.elim hyk
        have hzW : z ∈ W D := Or.inr (Set.mem_iUnion₂.2 ⟨j, hjI, by simp [hpjD, hzj, huz_pos]⟩)
        exact hzfr.2 (by rwa [hW_open.interior_eq])
      · -- `z ∉ UZ`: `z ∈ K`, so `|F z| ≥ η₀ > ε`, hence `F z > 0`.
        have hzK : z ∈ K := ⟨hz_clB, hzU⟩
        have hFz_pos : 0 < F z := by
          have h1 := hη₀_le z hzK
          have h2 := hV_unif u huV z (Or.inl (Metric.closedBall_subset_closedBall (by linarith) hz_clB))
          rcases lt_or_gt_of_ne (abs_pos.1 (lt_of_lt_of_le hη₀_pos h1)) with hneg | hpos
          · exfalso
            rw [abs_of_neg hneg] at h1
            linarith [(abs_lt.1 h2).2, hε_le_η]
          · exact hpos
        let Dz := connectedComponentIn {w : Space d | F w ≠ 0} z
        have hDz_mem : Dz ∈ nodalDomains univ F := ⟨z, ⟨trivial, hFz_pos.ne'⟩, by rw [hsetF]⟩
        obtain ⟨hDz_open, hDz_conn, _, hDz_ne, _⟩ := nodalDomain_props isOpen_univ hDz_mem
        have hDz_pos : ∀ w ∈ Dz, 0 < F w := by
          rcases constant_sign_of_isConnected_ne_zero hDz_conn hDz_ne with hpos | hneg
          · exact hpos
          · exfalso; linarith [hneg z (mem_connectedComponentIn hFz_pos.ne')]
        obtain ⟨y, hyDz, hyW⟩ := mem_closure_iff.1 hzfr.1 Dz hDz_open (mem_connectedComponentIn hFz_pos.ne')
        have hDz_eq : Dz = D := by
          rcases hyW with ⟨⟨hyD, _⟩, _⟩ | hbi
          · exact (connectedComponentIn_eq hyDz).trans (hDeq_of_mem y hyD).symm
          · obtain ⟨k, hkI, hyk⟩ := Set.mem_iUnion₂.1 hbi
            split_ifs at hyk with hpkD
            · have hpk_y := hF_to_pole k hkI y
                (Metric.ball_subset_ball (by linarith [(ch k).hρ_pos]) hyk.1) (hDz_pos y hyDz)
              have hpk_Dz : p k ∈ Dz := by rwa [← connectedComponentIn_eq hyDz] at hpk_y
              exact (connectedComponentIn_eq hpk_Dz).trans (hDeq_of_mem (p k) hpkD).symm
            · exact False.elim hyk
        have hzD : z ∈ D := hDz_eq ▸ mem_connectedComponentIn hFz_pos.ne'
        have hzW : z ∈ W D := Or.inl ⟨⟨hzD, hD_subL hzD⟩, huz_pos⟩
        exact hzfr.2 (by rwa [hW_open.interior_eq])
    -- 3. `W D = connectedComponentIn {u ≠ 0} (q D')`.
    have hq_mem_W : q D' ∈ W D :=
      Or.inl ⟨⟨hPD D' (hqP D'), hD_subL (hPD D' (hqP D'))⟩, hu_pos_P D' (q D') (hqP D')⟩
    have hP_sub_comp : P D' ⊆ connectedComponentIn {z : Space d | u z ≠ 0} (q D') :=
      (hP_conn D').isPreconnected.subset_connectedComponentIn (hqP D')
        (fun z hz => (hu_pos_P D' z hz).ne')
    have hW_eq : W D = connectedComponentIn {z : Space d | u z ≠ 0} (q D') := by
      refine Subset.antisymm ?_ ?_
      · -- Every `y ∈ W D` lies in `connectedComponentIn {u ≠ 0} (q D')`.
        intro y hyW
        rcases hyW with ⟨⟨hyD, _⟩, hyu⟩ | hbi
        · by_cases hyU : y ∈ UZ
          · obtain ⟨i, hiI, hyi⟩ := Set.mem_iUnion₂.1 hyU
            have hpi_D : p i ∈ D := by
              have h1 := hF_to_pole i hiI y
                (Metric.ball_subset_ball (by linarith [(ch i).hρ_pos]) hyi) (hD_pos y hyD)
              rwa [← hDeq_of_mem y hyD] at h1
            have hpi_u := hu_to_pole i hiI y
              (Metric.ball_subset_ball (by linarith [(ch i).hρ_pos]) hyi) hyu
            have hpi_comp : p i ∈ connectedComponentIn {z : Space d | u z ≠ 0} (q D') :=
              hP_sub_comp (hp_sub D' i hiI hpi_D)
            rw [connectedComponentIn_eq hpi_comp, ← connectedComponentIn_eq hpi_u]
            exact mem_connectedComponentIn hyu.ne'
          · exact hP_sub_comp (hA1_sub D' ⟨⟨hyD, Metric.ball_subset_closedBall (hD_subL hyD)⟩, hyU⟩)
        · obtain ⟨i, hiI, hyi⟩ := Set.mem_iUnion₂.1 hbi
          split_ifs at hyi with hpiD
          · have hpi_u := hu_to_pole i hiI y
              (Metric.ball_subset_ball (by linarith [(ch i).hρ_pos]) hyi.1) hyi.2
            have hpi_comp : p i ∈ connectedComponentIn {z : Space d | u z ≠ 0} (q D') :=
              hP_sub_comp (hp_sub D' i hiI hpiD)
            rw [connectedComponentIn_eq hpi_comp, ← connectedComponentIn_eq hpi_u]
            exact mem_connectedComponentIn hyi.2.ne'
          · exact False.elim hyi
      · -- `connectedComponentIn {u ≠ 0} (q D') ⊆ W D` since `W D` is clopen in `{u ≠ 0}`!
        let C := connectedComponentIn {z : Space d | u z ≠ 0} (q D')
        have hC_sub : C ⊆ {z : Space d | u z ≠ 0} := connectedComponentIn_subset _ _
        have hC_conn : IsPreconnected C := isPreconnected_connectedComponentIn
        -- Split `C ⊆ W D ∪ (closure (W D))ᶜ`: disjoint open sets covering `C`!
        have hC_cov : C ⊆ W D ∪ (closure (W D))ᶜ := by
          intro z hzC
          by_cases hcl : z ∈ closure (W D)
          · left
            by_contra hznot
            have hzfr : z ∈ frontier (W D) := ⟨hcl, by rwa [hW_open.interior_eq]⟩
            exact hC_sub hzC (hW_fr z hzfr)
          · exact Or.inr hcl
        have hC_in_W : C ⊆ W D := by
          by_contra hnot
          obtain ⟨z, hzC, hznotW⟩ := Set.not_subset.1 hnot
          have hz_out : z ∈ (closure (W D))ᶜ := (hC_cov hzC).resolve_left hznotW
          have h1 := hC_conn (W D) (closure (W D))ᶜ hW_open isClosed_closure.isOpen_compl hC_cov
            ⟨q D', mem_connectedComponentIn (hu_pos_P D' (q D') (hqP D')).ne', hq_mem_W⟩
            ⟨z, hzC, hz_out⟩
          obtain ⟨w, _, hwW, hwout⟩ := h1
          exact hwout (subset_closure hwW)
        exact hC_in_W
    have hsetU : {w ∈ (univ : Set (Space d)) | u w ≠ 0} = {w : Space d | u w ≠ 0} := by ext; simp
    refine ⟨D', rfl, hW_eq, ⟨⟨q D', ⟨trivial, (hu_pos_P D' (q D') (hqP D')).ne'⟩, ?_⟩, hW_subL, hW_pos⟩⟩
    rw [hsetU, hW_eq]
  -- Step 6: Package membership, injectivity, and surjectivity!
  refine ⟨W, ?_, ?_, ?_⟩
  · intro D hD
    obtain ⟨_, _, _, hWmem⟩ := hW_props D hD
    exact ⟨hWmem, subset_union_left⟩
  · -- Injectivity: if `W D₁ = W D₂`, then `q D₁' ∈ W D₂` forces `D₁ = D₂`.
    intro D₁ hD₁ D₂ hD₂ hWeq
    obtain ⟨D₁', rfl, hW₁_eq, _⟩ := hW_props D₁ hD₁
    have hq₁_D₁ : q D₁' ∈ D₁'.1 := hPD D₁' (hqP D₁')
    have hq₁_W₁ : q D₁' ∈ W D₁'.1 :=
      Or.inl ⟨⟨hq₁_D₁, hD₁.2.1 hq₁_D₁⟩, hu_pos_P D₁' (q D₁') (hqP D₁')⟩
    have hq₁_W₂ : q D₁' ∈ W D₂ := hWeq ▸ hq₁_W₁
    have hsetF : {w ∈ (univ : Set (Space d)) | F w ≠ 0} = {w : Space d | F w ≠ 0} := by ext; simp
    have hD₁_eq : ∀ w ∈ D₁'.1, D₁'.1 = connectedComponentIn {z : Space d | F z ≠ 0} w := fun w hw => by
      rcases hD₁.1 with ⟨x₀, _, hEq⟩; rw [← hEq, hsetF] at hw ⊢; exact connectedComponentIn_eq hw
    have hD₂_eq : ∀ w ∈ D₂, D₂ = connectedComponentIn {z : Space d | F z ≠ 0} w := fun w hw => by
      rcases hD₂.1 with ⟨x₀, _, rfl⟩; rw [hsetF] at hw ⊢; exact connectedComponentIn_eq hw
    rcases hq₁_W₂ with ⟨⟨hq₁_D₂, _⟩, _⟩ | hbi
    · exact (hD₁_eq _ hq₁_D₁).trans (hD₂_eq _ hq₁_D₂).symm
    · obtain ⟨i, hiI, hqi⟩ := Set.mem_iUnion₂.1 hbi
      split_ifs at hqi with hpiD₂
      · have hpi_in : p i ∈ D₁'.1 := by
          have h1 := hF_to_pole i hiI (q D₁')
            (Metric.ball_subset_ball (by linarith [(ch i).hρ_pos]) hqi.1) (hD₁.2.2 _ hq₁_D₁)
          rwa [← hD₁_eq _ hq₁_D₁] at h1
        exact (hD₁_eq _ hpi_in).trans (hD₂_eq _ hpiD₂).symm
      · exact False.elim hqi
  · -- Surjectivity: every `U ∈ posContainedNodalDomains L u` equals `W D` for some `D ∈ posContainedNodalDomains L F`.
    intro U ⟨hU_mem, hU_subL, hU_pos⟩
    obtain ⟨_, hU_conn, _, _, _⟩ := nodalDomain_props isOpen_univ hU_mem
    obtain ⟨y, hyU⟩ := hU_conn.nonempty
    have hsetU : {w ∈ (univ : Set (Space d)) | u w ≠ 0} = {w : Space d | u w ≠ 0} := by ext; simp
    have hU_eq : ∀ w ∈ U, U = connectedComponentIn {z : Space d | u z ≠ 0} w := fun w hw => by
      rcases hU_mem with ⟨x₀, _, rfl⟩; rw [hsetU] at hw ⊢; exact connectedComponentIn_eq hw
    have hyu : 0 < u y := hU_pos y hyU
    have hyL : y ∈ Metric.ball (0 : Space d) L := hU_subL hyU
    by_cases hyU_Z : y ∈ UZ
    · obtain ⟨i, hiI, hyi⟩ := Set.mem_iUnion₂.1 hyU_Z
      have hpi_U : p i ∈ U := by
        have h1 := hu_to_pole i hiI y
          (Metric.ball_subset_ball (by linarith [(ch i).hρ_pos]) hyi) hyu
        rwa [← hU_eq y hyU] at h1
      let D := connectedComponentIn {w : Space d | F w ≠ 0} (p i)
      have hDFin : D ∈ FinDom := hp_in_FinDom i hiI
      let D' : FinDom := ⟨D, hDFin⟩
      have hpi_D : p i ∈ D := mem_connectedComponentIn (hFp_pos i).ne'
      have hpi_P : p i ∈ P D' := hp_sub D' i hiI hpi_D
      have hP_sub_U : P D' ⊆ U := by
        rw [hU_eq (p i) hpi_U]
        exact (hP_conn D').isPreconnected.subset_connectedComponentIn hpi_P
          (fun z hz => (hu_pos_P D' z hz).ne')
      have hD_subL : D ⊆ Metric.ball (0 : Space d) L := by
        by_contra hnot
        exact hq_out D' hnot (hU_subL (hP_sub_U (hqP D')))
      have hD_posdom : D ∈ posContainedNodalDomains L F :=
        ⟨(hFinDom_props D hDFin).1, hD_subL, (hFinDom_props D hDFin).2⟩
      obtain ⟨D'', hD''_eq, hW_eq, _⟩ := hW_props D hD_posdom
      have hD''_sub : D'' = D' := Subtype.ext hD''_eq
      rw [hD''_sub] at hW_eq
      refine ⟨D, hD_posdom, ?_⟩
      rw [hW_eq, ← hU_eq (q D') (hP_sub_U (hqP D'))]
    · have hyK : y ∈ K := ⟨Metric.ball_subset_closedBall hyL, hyU_Z⟩
      have hFy_pos : 0 < F y := by
        have h1 := hη₀_le y hyK
        have h2 := hV_unif u huV y
          (Or.inl (Metric.closedBall_subset_closedBall (by linarith) (Metric.ball_subset_closedBall hyL)))
        rcases lt_or_gt_of_ne (abs_pos.1 (lt_of_lt_of_le hη₀_pos h1)) with hneg | hpos
        · exfalso
          rw [abs_of_neg hneg] at h1
          linarith [(abs_lt.1 h2).2, hε_le_η]
        · exact hpos
      let D := connectedComponentIn {w : Space d | F w ≠ 0} y
      have hDFin : D ∈ FinDom := hK_pos_in_FinDom y hyK hFy_pos
      let D' : FinDom := ⟨D, hDFin⟩
      have hy_D : y ∈ D := mem_connectedComponentIn hFy_pos.ne'
      have hy_P : y ∈ P D' := hA1_sub D' ⟨⟨hy_D, Metric.ball_subset_closedBall hyL⟩, hyU_Z⟩
      have hP_sub_U : P D' ⊆ U := by
        rw [hU_eq y hyU]
        exact (hP_conn D').isPreconnected.subset_connectedComponentIn hy_P
          (fun z hz => (hu_pos_P D' z hz).ne')
      have hD_subL : D ⊆ Metric.ball (0 : Space d) L := by
        by_contra hnot
        exact hq_out D' hnot (hU_subL (hP_sub_U (hqP D')))
      have hD_posdom : D ∈ posContainedNodalDomains L F :=
        ⟨(hFinDom_props D hDFin).1, hD_subL, (hFinDom_props D hDFin).2⟩
      obtain ⟨D'', hD''_eq, hW_eq, _⟩ := hW_props D hD_posdom
      have hD''_sub : D'' = D' := Subtype.ext hD''_eq
      rw [hD''_sub] at hW_eq
      refine ⟨D, hD_posdom, ?_⟩
      rw [hW_eq, ← hU_eq (q D') (hP_sub_U (hqP D'))]

/-! ### Part 4.5: Main Stability Theorems (Theorems 4A and 4B) -/

/-- **Theorem 4A**: `containedNodalCount L` is locally constant on `IsHelmholtzOnBall (L + 1)`
at every regular field `F`. -/
theorem isOpen_nhd_const_containedNodalCount {d : ℕ} {L : ℝ} (hL : 0 < L) {F : Field d}
    (hReg : IsRegularOnClosedBall L F) :
    ∃ V : Set (Field d), IsOpen V ∧ F ∈ V ∧
      ∀ u ∈ V, IsHelmholtzOnBall (L + 1) u → containedNodalCount L u = containedNodalCount L F := by
  obtain ⟨Vpos, hVpos_open, hFVpos, hVpos⟩ := exists_open_nhd_pos_nodal_bijection hL hReg
  obtain ⟨Vneg0, hVneg0_open, hFVneg0, hVneg0⟩ :=
    exists_open_nhd_pos_nodal_bijection hL (isRegularOnClosedBall_neg hReg)
  let Vneg : Set (Field d) := (fun u : Field d => -u) ⁻¹' Vneg0
  have hVneg_open : IsOpen Vneg := hVneg0_open.preimage continuous_neg
  refine ⟨Vpos ∩ Vneg, hVpos_open.inter hVneg_open, ⟨hFVpos, hFVneg0⟩, fun u ⟨huP, huN⟩ hu_helm => ?_⟩
  -- Split `{D ∈ nodalDomains univ g | D ⊆ ball 0 L}` into disjoint union of positive and negative domains.
  have hsplit : ∀ g : Field d,
      {D ∈ nodalDomains univ g | D ⊆ Metric.ball (0 : Space d) L} =
        posContainedNodalDomains L g ∪ negContainedNodalDomains L g := by
    intro g; ext D
    simp only [posContainedNodalDomains, negContainedNodalDomains, mem_union, Set.mem_ofPred_eq]
    constructor
    · rintro ⟨hD, hsub⟩
      obtain ⟨_, hconn, _, hne, _⟩ := nodalDomain_props isOpen_univ hD
      rcases constant_sign_of_isConnected_ne_zero hconn hne with hpos | hneg
      · exact Or.inl ⟨hD, hsub, hpos⟩
      · exact Or.inr ⟨hD, hsub, hneg⟩
    · rintro (⟨hD, hsub, _⟩ | ⟨hD, hsub, _⟩) <;> exact ⟨hD, hsub⟩
  have hdisj : ∀ g : Field d, Disjoint (posContainedNodalDomains L g) (negContainedNodalDomains L g) := by
    intro g
    rw [Set.disjoint_left]
    intro D ⟨hD, _, hpos⟩ ⟨_, _, hneg⟩
    obtain ⟨_, hconn, _, _, _⟩ := nodalDomain_props isOpen_univ hD
    obtain ⟨x, hx⟩ := hconn.nonempty
    linarith [hpos x hx, hneg x hx]
  have hneg_eq : ∀ g : Field d, negContainedNodalDomains L g = posContainedNodalDomains L (-g) := by
    intro g; ext D
    simp [negContainedNodalDomains, posContainedNodalDomains, nodalDomains]
  obtain ⟨Wpos, hWpos_mem, hWpos_inj, hWpos_surj⟩ := hVpos u huP hu_helm
  obtain ⟨Wneg, hWneg_mem, hWneg_inj, hWneg_surj⟩ := hVneg0 (-u) huN (isHelmholtzOnBall_neg hu_helm)
  have hcard_pos : (posContainedNodalDomains L u).encard = (posContainedNodalDomains L F).encard := by
    have hbij : Set.BijOn Wpos (posContainedNodalDomains L F) (posContainedNodalDomains L u) :=
      ⟨fun D hD => (hWpos_mem D hD).1, hWpos_inj, hWpos_surj⟩
    rw [← hbij.image_eq, hbij.injOn.encard_image]
  have hcard_neg : (negContainedNodalDomains L u).encard = (negContainedNodalDomains L F).encard := by
    rw [hneg_eq u, hneg_eq F]
    have hbij : Set.BijOn Wneg (posContainedNodalDomains L (-F)) (posContainedNodalDomains L (-u)) :=
      ⟨fun D hD => (hWneg_mem D hD).1, hWneg_inj, hWneg_surj⟩
    rw [← hbij.image_eq, hbij.injOn.encard_image]
  rw [containedNodalCount, containedNodalCount, hsplit u, hsplit F,
    Set.encard_union_eq (hdisj u), Set.encard_union_eq (hdisj F), hcard_pos, hcard_neg]

/-- **Theorem 4B**: `¬ BadComponentEvent R M` is open relative to `IsHelmholtzOnBall (R + 1)`
at every regular field `F` with `F 0 ≠ 0`. -/
theorem isOpen_nhd_not_badComponentEvent {d : ℕ} (hd : 1 ≤ d) {R M : ℝ} (hR : 0 < R) {F : Field d}
    (hReg : IsRegularOnClosedBall R F) (hF0 : F 0 ≠ 0) (hnot : ¬ BadComponentEvent R M F) :
    ∃ V : Set (Field d), IsOpen V ∧ F ∈ V ∧
      ∀ u ∈ V, IsHelmholtzOnBall (R + 1) u → ¬ BadComponentEvent R M u := by
  -- Split `¬ BadComponentEvent R M F` (knowing `F 0 ≠ 0`) into Case 1 (contained) vs Case 2 (volume > M).
  by_cases hcont : connectedComponentIn {z : Space d | F z ≠ 0} 0 ⊆ Metric.ball (0 : Space d) R
  · -- Case 1: `D₀ := connectedComponentIn {F ≠ 0} 0 ⊆ ball 0 R`.
    have hcase_pos : ∀ (G : Field d), IsRegularOnClosedBall R G → 0 < G 0 →
        connectedComponentIn {z : Space d | G z ≠ 0} 0 ⊆ Metric.ball (0 : Space d) R →
        ∃ V : Set (Field d), IsOpen V ∧ G ∈ V ∧
          ∀ u ∈ V, IsHelmholtzOnBall (R + 1) u →
            connectedComponentIn {z : Space d | u z ≠ 0} 0 ⊆ Metric.ball (0 : Space d) R := by
      intro G hGReg hG0 hGcont
      obtain ⟨V₀, hV₀_open, hGV₀, hV₀⟩ := exists_open_nhd_pos_nodal_bijection hR hGReg
      let V : Set (Field d) := V₀ ∩ {u : Field d | 0 < u 0}
      have hV_open : IsOpen V := hV₀_open.inter (isOpen_lt continuous_const (continuous_eval_const 0))
      refine ⟨V, hV_open, ⟨hGV₀, hG0⟩, fun u ⟨huV₀, hu0⟩ hu_helm => ?_⟩
      obtain ⟨W, hW_mem, _, _⟩ := hV₀ u huV₀ hu_helm
      let D₀ := connectedComponentIn {z : Space d | G z ≠ 0} 0
      have hsetG : {z ∈ (univ : Set (Space d)) | G z ≠ 0} = {z : Space d | G z ≠ 0} := by ext; simp
      have hD₀_mem : D₀ ∈ nodalDomains univ G := ⟨0, ⟨trivial, hG0.ne'⟩, by rw [hsetG]⟩
      obtain ⟨_, hD₀_conn, _, hD₀_ne, _⟩ := nodalDomain_props isOpen_univ hD₀_mem
      have hD₀_pos : ∀ z ∈ D₀, 0 < G z := by
        rcases constant_sign_of_isConnected_ne_zero hD₀_conn hD₀_ne with hpos | hneg
        · exact hpos
        · exfalso; linarith [hneg 0 (mem_connectedComponentIn hG0.ne')]
      have hD₀_posdom : D₀ ∈ posContainedNodalDomains R G := ⟨hD₀_mem, hGcont, hD₀_pos⟩
      obtain ⟨⟨hWD_mem, hWD_subL, _⟩, hsub_W⟩ := hW_mem D₀ hD₀_posdom
      have h0_in_W : (0 : Space d) ∈ W D₀ :=
        hsub_W ⟨⟨mem_connectedComponentIn hG0.ne', Metric.mem_ball_self hR⟩, hu0⟩
      have hsetU : {z ∈ (univ : Set (Space d)) | u z ≠ 0} = {z : Space d | u z ≠ 0} := by ext; simp
      have hWD_eq : W D₀ = connectedComponentIn {z : Space d | u z ≠ 0} 0 := by
        rcases hWD_mem with ⟨x₀, _, hEq⟩
        rw [← hEq, hsetU] at h0_in_W ⊢
        exact connectedComponentIn_eq h0_in_W
      rwa [← hWD_eq]
    rcases lt_or_gt_of_ne hF0 with hneg | hpos
    · have hFneg0 : 0 < (-F) 0 := by simpa using neg_pos.2 hneg
      have hneg_cont : connectedComponentIn {z : Space d | (-F) z ≠ 0} 0 ⊆ Metric.ball (0 : Space d) R := by
        simpa using hcont
      obtain ⟨V₀, hV₀_open, hFV₀, hV₀⟩ := hcase_pos (-F) (isRegularOnClosedBall_neg hReg) hFneg0 hneg_cont
      refine ⟨(fun u : Field d => -u) ⁻¹' V₀, hV₀_open.preimage continuous_neg, hFV₀, fun u hu hu_helm hbad => ?_⟩
      have hsub := hV₀ (-u) hu (isHelmholtzOnBall_neg hu_helm)
      have hsub' : connectedComponentIn {z : Space d | u z ≠ 0} 0 ⊆ Metric.ball (0 : Space d) R := by
        simpa using hsub
      exact hbad.2.1 hsub'
    · obtain ⟨V, hV_open, hFV, hV⟩ := hcase_pos F hReg hpos hcont
      exact ⟨V, hV_open, hFV, fun u hu hu_helm hbad => hbad.2.1 (hV u hu hu_helm)⟩
  · -- Case 2: `ENNReal.ofReal M < volume C`, where `C = connectedComponentIn {z ∈ ball 0 R | F z ≠ 0} 0`.
    let C : Set (Space d) := connectedComponentIn {z ∈ Metric.ball (0 : Space d) R | F z ≠ 0} 0
    have hvol_gt : ENNReal.ofReal M < volume C := by
      by_contra hle
      exact hnot ⟨hF0, hcont, not_lt.1 hle⟩
    have hU_open : IsOpen {z ∈ Metric.ball (0 : Space d) R | F z ≠ 0} :=
      Metric.isOpen_ball.inter (isOpen_ne_fun F.continuous continuous_const)
    have h0U : (0 : Space d) ∈ {z ∈ Metric.ball (0 : Space d) R | F z ≠ 0} :=
      ⟨Metric.mem_ball_self hR, hF0⟩
    have hC_open : IsOpen C := hU_open.connectedComponentIn
    have hC_conn : IsConnected C := ⟨⟨0, mem_connectedComponentIn h0U⟩, isPreconnected_connectedComponentIn⟩
    have hC_sub : C ⊆ {z ∈ Metric.ball (0 : Space d) R | F z ≠ 0} := connectedComponentIn_subset _ _
    -- `Cᶜ` is nonempty (since `(R + 1) • e₀ ∉ ball 0 R`).
    have hCc_ne : Cᶜ.Nonempty := by
      let e0 : Space d := EuclideanSpace.single ⟨0, by omega⟩ (1 : ℝ)
      have he0_norm : ‖e0‖ = 1 := by simp [e0]
      refine ⟨(R + 1) • e0, fun hmem => ?_⟩
      have hball := (hC_sub hmem).1
      rw [Metric.mem_ball, dist_zero_right, norm_smul, Real.norm_of_nonneg (by linarith), he0_norm, mul_one] at hball
      linarith
    -- Compact exhaustion `K n := {z ∈ closedBall 0 R | 1 / (n + 1) ≤ infDist z Cᶜ}` of `C`.
    let Kn : ℕ → Set (Space d) := fun n =>
      {z ∈ Metric.closedBall (0 : Space d) R | (1 : ℝ) / ((n : ℝ) + 1) ≤ Metric.infDist z Cᶜ}
    have hKn_mono : Monotone Kn := fun m n hmn z ⟨hzB, hzI⟩ => ⟨hzB, le_trans (by
      have hle : (m : ℝ) + 1 ≤ (n : ℝ) + 1 := by exact_mod_cast Nat.add_le_add_right hmn 1
      exact one_div_le_one_div_of_le (by positivity) hle) hzI⟩
    have hKn_union : (⋃ n : ℕ, Kn n) = C := by
      ext z
      simp only [Kn, mem_iUnion, Set.mem_ofPred_eq]
      constructor
      · rintro ⟨n, _, hge⟩
        by_contra hznot
        have h0 : Metric.infDist z Cᶜ = 0 := Metric.infDist_zero_of_mem hznot
        have hpos : (0 : ℝ) < 1 / ((n : ℝ) + 1) := by positivity
        linarith
      · intro hzC
        obtain ⟨r, hr_pos, hball⟩ := Metric.isOpen_iff.1 hC_open z hzC
        have hinf : r ≤ Metric.infDist z Cᶜ := (Metric.le_infDist hCc_ne).2 fun w hw => by
          by_contra hlt
          exact hw (hball (Metric.mem_ball.2 (by rw [dist_comm]; exact not_le.1 hlt)))
        obtain ⟨n, hn⟩ := exists_nat_one_div_lt hr_pos
        exact ⟨n, Metric.ball_subset_closedBall (hC_sub hzC).1, hn.le.trans hinf⟩
    have htend : Tendsto (fun n : ℕ => volume (Kn n)) atTop (𝓝 (volume C)) := by
      rw [← hKn_union]
      exact MeasureTheory.tendsto_measure_iUnion_atTop hKn_mono
    have hev : ∀ᶠ n : ℕ in atTop, ENNReal.ofReal M < volume (Kn n) :=
      htend.eventually (Ioi_mem_nhds hvol_gt)
    obtain ⟨n, hn_gt⟩ := hev.exists
    have hKn_comp : IsCompact (Kn n) :=
      (isCompact_closedBall (0 : Space d) R).inter_right
        (isClosed_le continuous_const (Metric.continuous_infDist_pt Cᶜ))
    have hKn_sub : Kn n ⊆ C := by
      rw [← hKn_union]; exact subset_iUnion Kn n
    -- Build compact connected `P` with `0 ∈ P`, `Kn n ⊆ P`, `P ⊆ C`.
    obtain ⟨P, hP_comp, hP_conn, h0P, hKnP, hPC⟩ :=
      exists_compact_connected_superset_in_open hC_open hC_conn hKn_comp hKn_sub (mem_connectedComponentIn h0U)
    obtain ⟨z₀, hz₀P, hz₀min⟩ := hP_comp.exists_isMinOn ⟨0, h0P⟩ F.continuous.abs.continuousOn
    have hc_pos : 0 < |F z₀| := abs_pos.2 (hC_sub (hPC hz₀P)).2
    obtain ⟨V, hV_open, hFV, hV_unif⟩ := exists_open_compact_uniform_nhd hP_comp F (half_pos hc_pos)
    refine ⟨V, hV_open, hFV, fun u huV _ hbad => ?_⟩
    have hP_sub_u : P ⊆ {z ∈ Metric.ball (0 : Space d) R | u z ≠ 0} := by
      intro z hzP
      refine ⟨(hC_sub (hPC hzP)).1, ?_⟩
      have hFz : |F z₀| ≤ |F z| := hz₀min hzP
      have hdiff : |u z - F z| < |F z₀| / 2 := hV_unif u huV z hzP
      intro huz0
      rw [huz0, zero_sub, abs_neg] at hdiff
      linarith
    have hP_sub_comp : P ⊆ connectedComponentIn {z ∈ Metric.ball (0 : Space d) R | u z ≠ 0} 0 :=
      hP_conn.isPreconnected.subset_connectedComponentIn h0P hP_sub_u
    have hvol_u : ENNReal.ofReal M < volume (connectedComponentIn {z ∈ Metric.ball (0 : Space d) R | u z ≠ 0} 0) :=
      lt_of_lt_of_le hn_gt (measure_mono (hKnP.trans hP_sub_comp))
    exact not_le_of_gt hvol_u hbad.2.2


end NodalStability

section MainAssembly
open scoped Classical Pointwise

/-! ### Part 5.1: Elementary `ℝ≥0∞` `limsup` / `liminf` Helpers & Boundary-Layer Vanishing -/

lemma ennreal_limsup_add_le {u v : ℕ → ℝ≥0∞} :
    limsup (fun n => u n + v n) atTop ≤ limsup u atTop + limsup v atTop := by
  by_cases hu : limsup u atTop = ⊤
  · rw [hu, top_add]; exact le_top
  by_cases hv : limsup v atTop = ⊤
  · rw [hv, add_top]; exact le_top
  refine ENNReal.le_of_forall_pos_le_add fun ε hε _ => ?_
  have hε2 : (0 : ℝ≥0∞) < (ε : ℝ≥0∞) / 2 := ENNReal.div_pos (ENNReal.coe_pos.2 hε).ne' (by norm_num)
  have hu_lt : limsup u atTop < limsup u atTop + (ε : ℝ≥0∞) / 2 :=
    ENNReal.lt_add_right hu hε2.ne'
  have hv_lt : limsup v atTop < limsup v atTop + (ε : ℝ≥0∞) / 2 :=
    ENNReal.lt_add_right hv hε2.ne'
  have hev_u := eventually_lt_of_limsup_lt hu_lt
  have hev_v := eventually_lt_of_limsup_lt hv_lt
  refine limsup_le_of_le (by isBoundedDefault) ?_
  filter_upwards [hev_u, hev_v] with n hun hvn
  calc u n + v n ≤ (limsup u atTop + (ε : ℝ≥0∞) / 2) + (limsup v atTop + (ε : ℝ≥0∞) / 2) :=
        add_le_add hun.le hvn.le
    _ = limsup u atTop + limsup v atTop + ((ε : ℝ≥0∞) / 2 + (ε : ℝ≥0∞) / 2) := by ring
    _ = limsup u atTop + limsup v atTop + (ε : ℝ≥0∞) := by rw [ENNReal.add_halves]

lemma ennreal_limsup_const_mul_le {c : ℝ≥0∞} (hc : c ≠ ⊤) {u : ℕ → ℝ≥0∞} :
    limsup (fun n => c * u n) atTop ≤ c * limsup u atTop := by
  by_cases hc0 : c = 0
  · simp [hc0]
  by_cases hu : limsup u atTop = ⊤
  · rw [hu, ENNReal.mul_top hc0]; exact le_top
  refine ENNReal.le_of_forall_pos_le_add fun ε hε _ => ?_
  have hδ : (0 : ℝ≥0∞) < (ε : ℝ≥0∞) / c := ENNReal.div_pos (ENNReal.coe_pos.2 hε).ne' hc
  have hu_lt : limsup u atTop < limsup u atTop + (ε : ℝ≥0∞) / c :=
    ENNReal.lt_add_right hu hδ.ne'
  refine limsup_le_of_le (by isBoundedDefault) ?_
  filter_upwards [eventually_lt_of_limsup_lt hu_lt] with n hun
  calc c * u n ≤ c * (limsup u atTop + (ε : ℝ≥0∞) / c) := mul_le_mul' le_rfl hun.le
    _ = c * limsup u atTop + c * ((ε : ℝ≥0∞) / c) := mul_add _ _ _
    _ = c * limsup u atTop + (ε : ℝ≥0∞) := by rw [ENNReal.mul_div_cancel hc0 hc]

lemma ennreal_const_mul_liminf_le {c : ℝ≥0∞} (hc0 : c ≠ 0) (hc : c ≠ ⊤) {u : ℕ → ℝ≥0∞} :
    c * liminf u atTop ≤ liminf (fun n => c * u n) atTop := by
  have h1 : ∀ a : ℝ≥0∞, a < liminf u atTop → c * a ≤ liminf (fun n => c * u n) atTop := fun a ha => by
    refine le_liminf_of_le (by isBoundedDefault) ?_
    filter_upwards [eventually_lt_of_lt_liminf ha] with n hn
    exact mul_le_mul' le_rfl hn.le
  rcases eq_or_ne (liminf u atTop) 0 with h0 | hne0
  · rw [h0, mul_zero]; exact bot_le
  by_cases htop : liminf u atTop = ⊤
  · rw [htop, ENNReal.mul_top hc0]
    have htop_rhs : liminf (fun n => c * u n) atTop = ⊤ := by
      refine ENNReal.eq_top_of_forall_nnreal_le fun b => ?_
      have hbc_lt : (b : ℝ≥0∞) / c < liminf u atTop := by
        rw [htop]; exact ENNReal.div_lt_top ENNReal.coe_ne_top hc0
      have hle := h1 ((b : ℝ≥0∞) / c) hbc_lt
      rwa [ENNReal.mul_div_cancel hc0 hc] at hle
    rw [htop_rhs]
  · refine ENNReal.le_of_forall_lt_one_mul_le fun a ha1 => ?_
    have ha_lt : a * liminf u atTop < liminf u atTop := by
      calc a * liminf u atTop = liminf u atTop * a := mul_comm _ _
        _ < liminf u atTop * 1 := ENNReal.mul_lt_mul_right hne0 htop ha1
        _ = liminf u atTop := mul_one _
    calc a * (c * liminf u atTop) = c * (a * liminf u atTop) := by ring
      _ ≤ liminf (fun n => c * u n) atTop := h1 _ ha_lt

lemma ennreal_liminf_le_of_add_zero {u v : ℕ → ℝ≥0∞} (hv : Tendsto v atTop (𝓝 0)) :
    liminf (fun n => u n + v n) atTop ≤ liminf u atTop := by
  refine ENNReal.le_of_forall_pos_le_add fun ε hε _ => ?_
  have hev : ∀ᶠ n in atTop, v n ≤ (ε : ℝ≥0∞) := by
    obtain ⟨N, hN⟩ := ENNReal.tendsto_atTop_zero.1 hv (ε : ℝ≥0∞) (ENNReal.coe_pos.2 hε)
    exact eventually_atTop.2 ⟨N, hN⟩
  have h1 : liminf (fun n => u n + v n) atTop ≤ liminf (fun n => u n + (ε : ℝ≥0∞)) atTop :=
    liminf_le_liminf (by filter_upwards [hev] with n hn; exact add_le_add le_rfl hn)
  refine h1.trans ?_
  by_cases hu : liminf u atTop = ⊤
  · rw [hu, top_add]; exact le_top
  refine le_of_forall_lt_imp_le_of_dense fun a ha => ?_
  by_cases ha_le : a ≤ (ε : ℝ≥0∞)
  · exact ha_le.trans le_add_self
  · have hle : a - (ε : ℝ≥0∞) ≤ liminf u atTop := by
      refine le_liminf_of_le (by isBoundedDefault) ?_
      filter_upwards [eventually_lt_of_lt_liminf ha] with n hn
      exact tsub_le_iff_right.2 hn.le
    have hadd : a - (ε : ℝ≥0∞) + (ε : ℝ≥0∞) ≤ liminf u atTop + (ε : ℝ≥0∞) :=
      add_le_add hle le_rfl
    rwa [tsub_add_cancel_of_le (le_of_not_ge ha_le)] at hadd

/-- Open interior layer `{x ∈ Ω | ε < infDist x Ωᶜ}`. -/
def interiorLayer {d : ℕ} (Ω : Set (Space d)) (ε : ℝ) : Set (Space d) :=
  {x ∈ Ω | ε < Metric.infDist x Ωᶜ}

lemma isOpen_interiorLayer {d : ℕ} {Ω : Set (Space d)} (hOpen : IsOpen Ω) (ε : ℝ) :
    IsOpen (interiorLayer Ω ε) :=
  hOpen.inter (isOpen_lt continuous_const (Metric.continuous_infDist_pt Ωᶜ))

/-- The boundary layer `Ω \ interiorLayer Ω (C * h n)` has vanishing volume as `h n → 0`. -/
lemma volume_sdiff_interiorLayer_tendsto_zero {d : ℕ} (hd : 1 ≤ d)
    {Ω : Set (Space d)} (hOpen : IsOpen Ω) (hBounded : Bornology.IsBounded Ω) (hvol : volume Ω = 1)
    {h : ℕ → ℝ} (hhLim : Tendsto h atTop (𝓝 0)) {C : ℝ} (_hC : 0 ≤ C) :
    Tendsto (fun n => volume (Ω \ interiorLayer Ω (C * h n))) atTop (𝓝 0) := by
  have hΩc_ne : Ωᶜ.Nonempty := by
    obtain ⟨R, hR⟩ := hBounded.subset_closedBall (0 : Space d)
    let e0 : Space d := EuclideanSpace.single ⟨0, by omega⟩ (1 : ℝ)
    have he0 : ‖e0‖ = 1 := by simp [e0]
    refine ⟨(max R 0 + 1) • e0, fun hmem => ?_⟩
    have hb := hR hmem
    rw [Metric.mem_closedBall, dist_zero_right, norm_smul, Real.norm_of_nonneg (by positivity), he0, mul_one] at hb
    linarith [le_max_left R 0]
  have hinf_pos : ∀ x ∈ Ω, 0 < Metric.infDist x Ωᶜ := fun x hx => by
    obtain ⟨r, hr, hball⟩ := Metric.isOpen_iff.1 hOpen x hx
    have hle : r ≤ Metric.infDist x Ωᶜ := (Metric.le_infDist hΩc_ne).2 fun w hw => by
      by_contra hlt
      exact hw (hball (Metric.mem_ball.2 (by rw [dist_comm]; exact not_le.1 hlt)))
    exact lt_of_lt_of_le hr hle
  let B : ℕ → Set (Space d) := fun k => {x ∈ Ω | Metric.infDist x Ωᶜ ≤ 1 / ((k : ℝ) + 1)}
  have hB_anti : Antitone B := fun m n hmn x ⟨hxΩ, hxI⟩ => ⟨hxΩ, hxI.trans (by
    have hle : (m : ℝ) + 1 ≤ (n : ℝ) + 1 := by exact_mod_cast Nat.add_le_add_right hmn 1
    exact one_div_le_one_div_of_le (by positivity) hle)⟩
  have hB_meas : ∀ k, NullMeasurableSet (B k) volume := fun k =>
    (hOpen.measurableSet.inter
      (isClosed_le (Metric.continuous_infDist_pt Ωᶜ) continuous_const).measurableSet).nullMeasurableSet
  have hB0_fin : volume (B 0) ≠ ⊤ := by
    refine ne_of_lt ((measure_mono (fun x hx => hx.1)).trans_lt ?_)
    rw [hvol]; exact ENNReal.one_lt_top
  have hB_inter : (⋂ k : ℕ, B k) = ∅ := by
    ext x; simp only [B, mem_iInter, mem_empty_iff_false, iff_false, not_forall]
    by_cases hx : x ∈ Ω
    · obtain ⟨k, hk⟩ := exists_nat_one_div_lt (hinf_pos x hx)
      exact ⟨k, fun h => not_lt_of_ge h.2 hk⟩
    · exact ⟨0, fun h => hx h.1⟩
  have hB_tend : Tendsto (fun k : ℕ => volume (B k)) atTop (𝓝 0) := by
    have ht := MeasureTheory.tendsto_measure_iInter_atTop hB_meas hB_anti ⟨0, hB0_fin⟩
    rwa [hB_inter, measure_empty] at ht
  rw [ENNReal.tendsto_atTop_zero]
  intro ε hε
  obtain ⟨k, hk⟩ := (hB_tend.eventually (Iio_mem_nhds hε)).exists
  have hCh_tend : Tendsto (fun n => C * h n) atTop (𝓝 0) := by
    simpa using hhLim.const_mul C
  have hpos_k : (0 : ℝ) < 1 / ((k : ℝ) + 1) := by positivity
  obtain ⟨N, hN⟩ := eventually_atTop.1 (hCh_tend.eventually (Iio_mem_nhds hpos_k))
  refine ⟨N, fun n hn => ?_⟩
  have hsub : Ω \ interiorLayer Ω (C * h n) ⊆ B k := by
    intro x ⟨hxΩ, hxnot⟩
    have hle : Metric.infDist x Ωᶜ ≤ C * h n := by
      by_contra hgt
      exact hxnot ⟨hxΩ, not_le.1 hgt⟩
    exact ⟨hxΩ, hle.trans (hN n hn).le⟩
  exact (measure_mono hsub).trans hk.le

/-! ### Part 5.2: Local Field Scaling, Helmholtz Property & Nodal Domain Bijection -/

/-- On `interiorLayer Ω (4 * (R + 2) * h)`, `localField Ω f h x` equals `z ↦ f (x + h • z)` on `ball 0 (R + 2)`. -/
lemma localField_eq_on_ball {d : ℕ} {Ω : Set (Space d)} {f : Field d} {h R : ℝ}
    (hh : 0 < h) (hR : 0 < R) {x : Space d} (hx : x ∈ interiorLayer Ω (4 * (R + 2) * h))
    {z : Space d} (hz : z ∈ Metric.ball (0 : Space d) (R + 2)) :
    x + h • z ∈ Ω ∧ localField Ω f h x z = f (x + h • z) := by
  have hinf_gt : 4 * (R + 2) * h < Metric.infDist x Ωᶜ := hx.2
  have hinf_pos : 0 < Metric.infDist x Ωᶜ := lt_trans (by positivity) hinf_gt
  have hz_norm : ‖z‖ < R + 2 := by simpa [Metric.mem_ball, dist_zero_right] using hz
  have hdist : dist x (x + h • z) = h * ‖z‖ := by
    rw [dist_eq_norm, sub_add_cancel_left, norm_neg, norm_smul, Real.norm_of_nonneg hh.le]
  have hx_mem : x + h • z ∈ Ω := by
    by_contra hnot
    have hle : Metric.infDist x Ωᶜ ≤ dist x (x + h • z) := Metric.infDist_le_dist_of_mem hnot
    rw [hdist] at hle
    have h1 : h * ‖z‖ < (R + 2) * h := by nlinarith
    linarith
  have htr : Real.smoothTransition (2 - 4 * (h * ‖z‖ / Metric.infDist x Ωᶜ)) = 1 := by
    refine Real.smoothTransition.one_of_one_le ?_
    have h1 : 4 * (h * ‖z‖) < Metric.infDist x Ωᶜ := by nlinarith
    have h2 : 4 * (h * ‖z‖ / Metric.infDist x Ωᶜ) < 1 := by
      rw [← mul_div_assoc, div_lt_one hinf_pos]; exact h1
    linarith
  exact ⟨hx_mem, by simp [localField, htr]⟩

/-- Affine scaling identity for the Laplacian: `Δ (z ↦ f (x + h • z)) z = h ^ 2 * Δ f (x + h • z)`. -/
lemma laplacian_comp_affine {d : ℕ} {f : Space d → ℝ} {x z : Space d} {h : ℝ}
    (hf : ContDiffAt ℝ 2 f (x + h • z)) :
    Δ (fun w : Space d => f (x + h • w)) z = h ^ 2 * Δ f (x + h • z) := by
  let e := EuclideanSpace.basisFun (Fin d) ℝ
  rw [InnerProductSpace.laplacian_eq_iteratedFDeriv_orthonormalBasis _ e,
    InnerProductSpace.laplacian_eq_iteratedFDeriv_orthonormalBasis _ e, Finset.mul_sum]
  refine Finset.sum_congr rfl fun i _ => ?_
  have haff_C2 : ContDiffAt ℝ 2 (fun w : Space d => x + h • w) z := by fun_prop
  have hcomp_C2 : ContDiffAt ℝ 2 (fun w : Space d => f (x + h • w)) z := hf.comp z haff_C2
  rw [iteratedFDeriv_two_diag_eq_deriv_deriv hcomp_C2,
    iteratedFDeriv_two_diag_eq_deriv_deriv hf]
  let ψ : ℝ → ℝ := fun s => f ((x + h • z) + s • e i)
  have hψ_C2 : ContDiffAt ℝ 2 ψ 0 := by
    have h0 : (x + h • z) + (0 : ℝ) • e i = x + h • z := by simp
    have hline : ContDiffAt ℝ 2 (fun s : ℝ => (x + h • z) + s • e i) 0 := by fun_prop
    exact (h0.symm ▸ hf).comp 0 hline
  have harg : (fun t : ℝ => f (x + h • (z + t • e i))) = fun t => ψ (h * t) := by
    ext t; dsimp only [ψ]; congr 1; module
  rw [harg]
  obtain ⟨U₀, hU₀, hU₀_C2⟩ := hψ_C2.contDiffOn (m := 2) le_rfl (by simp)
  obtain ⟨U, hUU₀, hU_open, h0U⟩ := mem_nhds_iff.1 hU₀
  have hU_C2 : ContDiffOn ℝ 2 ψ U := hU₀_C2.mono hUU₀
  have hderiv1 : deriv (fun t : ℝ => ψ (h * t)) =ᶠ[𝓝 0] fun t : ℝ => h * deriv ψ (h * t) := by
    have hpre : (fun t : ℝ => h * t) ⁻¹' U ∈ 𝓝 (0 : ℝ) :=
      (hU_open.preimage (continuous_const.mul continuous_id)).mem_nhds (by simpa using h0U)
    filter_upwards [hpre] with t ht
    have hdiff : DifferentiableAt ℝ ψ (h * t) :=
      ((hU_C2.of_le one_le_two).differentiableOn one_ne_zero _ ht).differentiableAt (hU_open.mem_nhds ht)
    have hmul : HasDerivAt (fun s : ℝ => h * s) h t := by simpa using (hasDerivAt_id t).const_mul h
    have hc := hdiff.hasDerivAt.comp t hmul
    have hcd := hc.deriv
    dsimp only [Function.comp_def] at hcd
    rw [hcd, mul_comm]
  rw [hderiv1.deriv_eq]
  have hdψ_diff : DifferentiableAt ℝ (deriv ψ) 0 := by
    have hC1 : ContDiffOn ℝ 1 (deriv ψ) U := by
      refine (hU_C2.derivWithin hU_open.uniqueDiffOn (by norm_num)).congr fun s hs => ?_
      exact (derivWithin_of_isOpen hU_open hs).symm
    exact (hC1.differentiableOn one_ne_zero 0 h0U).differentiableAt (hU_open.mem_nhds h0U)
  have hmul0 : HasDerivAt (fun s : ℝ => h * s) h 0 := by simpa using (hasDerivAt_id (0 : ℝ)).const_mul h
  have hdψ0 : HasDerivAt (deriv ψ) (deriv (deriv ψ) 0) (h * 0) := by
    simpa using hdψ_diff.hasDerivAt
  have hcomp2 : HasDerivAt (fun t : ℝ => h * deriv ψ (h * t)) (h * (deriv (deriv ψ) 0 * h)) 0 :=
    (hdψ0.comp 0 hmul0).const_mul h
  rw [hcomp2.deriv]
  ring

/-- For `x ∈ interiorLayer Ω (4 * (R + 2) * h)`, `localField Ω f h x` satisfies `IsHelmholtzOnBall (R + 1)`. -/
lemma isHelmholtzOnBall_localField {d : ℕ} (hd : 3 ≤ d) {Ω : Set (Space d)} (hOpen : IsOpen Ω)
    {h R : ℝ} (hh : 0 < h) (hR : 0 < R) {f : Field d} (hf : IsDirichletEigenfunction Ω h f)
    {x : Space d} (hx : x ∈ interiorLayer Ω (4 * (R + 2) * h)) :
    IsHelmholtzOnBall (R + 1) (localField Ω f h x) := by
  have hR2 : R + 1 + 1 = R + 2 := by ring
  refine isHelmholtzOnBall_of_helmholtz hd (R := R + 1) ?_ ?_
  · rw [hR2]
    have haff : ContDiff ℝ 2 (fun z : Space d => x + h • z) := by fun_prop
    have hcomp : ContDiffOn ℝ 2 (fun z : Space d => f (x + h • z)) (Metric.ball 0 (R + 2)) :=
      (hf.1.of_le (by simp)).comp haff.contDiffOn fun z hz => (localField_eq_on_ball (f := f) hh hR hx hz).1
    exact hcomp.congr fun z hz => (localField_eq_on_ball hh hR hx hz).2
  · rw [hR2]
    intro z hz
    obtain ⟨hxzΩ, hloc_eq⟩ := localField_eq_on_ball hh hR hx hz
    have hev : ((localField Ω f h x : Field d) : Space d → ℝ) =ᶠ[𝓝 z] fun w => f (x + h • w) := by
      filter_upwards [Metric.isOpen_ball.mem_nhds hz] with w hw
      exact (localField_eq_on_ball hh hR hx hw).2
    have hlap_eq : Δ ((localField Ω f h x : Field d) : Space d → ℝ) z =
        Δ (fun w : Space d => f (x + h • w)) z := by
      rw [InnerProductSpace.laplacian_eq_iteratedFDeriv_orthonormalBasis _ (EuclideanSpace.basisFun (Fin d) ℝ),
        InnerProductSpace.laplacian_eq_iteratedFDeriv_orthonormalBasis _ (EuclideanSpace.basisFun (Fin d) ℝ)]
      dsimp only
      rw [(hev.iteratedFDeriv ℝ 2).eq_of_nhds]
    have hf_C2 : ContDiffAt ℝ 2 (f : Space d → ℝ) (x + h • z) :=
      (hf.1.of_le (by simp)).contDiffAt (hOpen.mem_nhds hxzΩ)
    rw [hlap_eq, laplacian_comp_affine hf_C2, hloc_eq]
    have heig := hf.2.2 (x + h • z) hxzΩ
    linarith

/-- Helper: affine scaling homeomorphism `z ↦ x + h • z`. -/
def affineHomeo {d : ℕ} (x : Space d) {h : ℝ} (hh : 0 < h) : Space d ≃ₜ Space d where
  toFun z := x + h • z
  invFun y := h⁻¹ • (y - x)
  left_inv z := by dsimp only; rw [add_sub_cancel_left, smul_smul, inv_mul_cancel₀ hh.ne', one_smul]
  right_inv y := by dsimp only; rw [smul_smul, mul_inv_cancel₀ hh.ne', one_smul, add_sub_cancel]
  continuous_toFun := by fun_prop
  continuous_invFun := by fun_prop

@[simp] lemma affineHomeo_apply {d : ℕ} (x : Space d) {h : ℝ} (hh : 0 < h) (z : Space d) :
    affineHomeo x hh z = x + h • z := rfl

@[simp] lemma affineHomeo_symm_apply {d : ℕ} (x : Space d) {h : ℝ} (hh : 0 < h) (y : Space d) :
    (affineHomeo x hh).symm y = h⁻¹ • (y - x) := rfl

lemma affineHomeo_image_ball {d : ℕ} (x : Space d) {h R : ℝ} (hh : 0 < h) :
    affineHomeo x hh '' Metric.ball (0 : Space d) R = Metric.ball x (R * h) := by
  ext y
  simp only [mem_image, Metric.mem_ball, dist_eq_norm, affineHomeo_apply]
  constructor
  · rintro ⟨z, hz, rfl⟩
    rw [sub_zero] at hz
    rw [add_sub_cancel_left, norm_smul, Real.norm_of_nonneg hh.le]; nlinarith
  · intro hy
    refine ⟨h⁻¹ • (y - x), ?_, by rw [smul_smul, mul_inv_cancel₀ hh.ne', one_smul, add_sub_cancel]⟩
    rw [sub_zero, norm_smul, Real.norm_of_nonneg (inv_nonneg.2 hh.le)]
    have : h⁻¹ * ‖y - x‖ < h⁻¹ * (R * h) := mul_lt_mul_of_pos_left hy (inv_pos.2 hh)
    rwa [← mul_assoc, mul_comm h⁻¹ R, mul_assoc, inv_mul_cancel₀ hh.ne', mul_one] at this

lemma affineHomeo_preimage_subset_ball_iff {d : ℕ} (x : Space d) {h R : ℝ} (hh : 0 < h)
    {D : Set (Space d)} :
    affineHomeo x hh ⁻¹' D ⊆ Metric.ball (0 : Space d) R ↔ D ⊆ Metric.ball x (R * h) := by
  rw [← affineHomeo_image_ball x hh]
  constructor
  · intro hsub y hy
    have h1 : (affineHomeo x hh).symm y ∈ affineHomeo x hh ⁻¹' D := by
      rw [mem_preimage, (affineHomeo x hh).apply_symm_apply]; exact hy
    have h2 := hsub h1
    exact ⟨(affineHomeo x hh).symm y, h2, (affineHomeo x hh).apply_symm_apply y⟩
  · intro hsub z hz
    obtain ⟨w, hw, hEq⟩ := hsub hz
    exact ((affineHomeo x hh).injective hEq) ▸ hw

/-- Exact bijection between nodal domains of `f` contained in `ball x (L * h)` and
nodal domains of `localField Ω f h x` contained in `ball 0 L`, when `x ∈ interiorLayer Ω (4 * (L + 2) * h)`. -/
lemma containedNodalCount_localField_eq {d : ℕ} {Ω : Set (Space d)} (hOpen : IsOpen Ω)
    {h L : ℝ} (hh : 0 < h) (hL : 0 < L) {f : Field d} {x : Space d}
    (hx : x ∈ interiorLayer Ω (4 * (L + 2) * h)) :
    containedNodalCount L (localField Ω f h x) =
      ({D ∈ nodalDomains Ω f | D ⊆ Metric.ball x (L * h)}.encard : ℝ≥0∞) := by
  let g : Field d := localField Ω f h x
  let T : Space d ≃ₜ Space d := affineHomeo x hh
  have hT_eq : ∀ z ∈ Metric.ball (0 : Space d) (L + 2), T z ∈ Ω ∧ g z = f (T z) := fun z hz =>
    localField_eq_on_ball hh hL hx hz
  have hclopen_comp : ∀ (W S : Set (Space d)) (y : Space d), IsOpen S → IsConnected S →
      S ⊆ W → y ∈ S → (∀ w ∈ frontier S, w ∉ W) → S = connectedComponentIn W y := by
    intro W S y hS_open hS_conn hSW hyS hfr
    refine Subset.antisymm (hS_conn.isPreconnected.subset_connectedComponentIn hyS hSW) ?_
    let C := connectedComponentIn W y
    have hC_sub : C ⊆ W := connectedComponentIn_subset _ _
    have hC_cov : C ⊆ S ∪ (closure S)ᶜ := fun w hwC => by
      by_cases hcl : w ∈ closure S
      · left; by_contra hnot
        exact hfr w ⟨hcl, by rwa [hS_open.interior_eq]⟩ (hC_sub hwC)
      · exact Or.inr hcl
    by_contra hnot
    obtain ⟨w, hwC, hwnotS⟩ := Set.not_subset.1 hnot
    have hw_out : w ∈ (closure S)ᶜ := (hC_cov hwC).resolve_left hwnotS
    obtain ⟨p, _, hpS, hpout⟩ := isPreconnected_connectedComponentIn S (closure S)ᶜ
      hS_open isClosed_closure.isOpen_compl hC_cov ⟨y, mem_connectedComponentIn (hSW hyS), hyS⟩ ⟨w, hwC, hw_out⟩
    exact hpout (subset_closure hpS)
  let Φ : Set (Space d) → Set (Space d) := fun D => T ⁻¹' D
  let S_dom : Set (Set (Space d)) := {D ∈ nodalDomains Ω f | D ⊆ Metric.ball x (L * h)}
  let S_loc : Set (Set (Space d)) := {U ∈ nodalDomains univ g | U ⊆ Metric.ball (0 : Space d) L}
  have hbij : Set.BijOn Φ S_dom S_loc := by
    refine ⟨?_, ?_, ?_⟩
    · intro D ⟨hD_mem, hD_sub⟩
      obtain ⟨hD_open, hD_conn, _, hD_ne, hD_fr⟩ := nodalDomain_props hOpen hD_mem
      have hU_subL : T ⁻¹' D ⊆ Metric.ball (0 : Space d) L := (affineHomeo_preimage_subset_ball_iff x hh).2 hD_sub
      have hU_open : IsOpen (T ⁻¹' D) := hD_open.preimage T.continuous
      have hU_conn : IsConnected (T ⁻¹' D) := by
        have hpre_eq : T ⁻¹' D = T.symm '' D := by
          ext z; constructor
          · intro hz; exact ⟨T z, hz, T.symm_apply_apply z⟩
          · rintro ⟨y, hy, rfl⟩; simpa using hy
        rw [hpre_eq]
        exact hD_conn.image T.symm T.symm.continuous.continuousOn
      obtain ⟨z₀, hz₀U⟩ := hU_conn.nonempty
      have hU_sub_ne : T ⁻¹' D ⊆ {z ∈ (univ : Set (Space d)) | g z ≠ 0} := fun z hz => by
        have hball2 : z ∈ Metric.ball (0 : Space d) (L + 2) :=
          Metric.ball_subset_ball (by linarith) (hU_subL hz)
        exact ⟨trivial, by rw [(hT_eq z hball2).2]; exact hD_ne (T z) hz⟩
      have hU_fr : ∀ w ∈ frontier (T ⁻¹' D), w ∉ {z ∈ (univ : Set (Space d)) | g z ≠ 0} := fun w hw hmem => by
        have hw_clB : w ∈ Metric.closedBall (0 : Space d) L :=
          Metric.closure_ball_subset_closedBall (closure_mono hU_subL hw.1)
        have hw_ball2 : w ∈ Metric.ball (0 : Space d) (L + 2) :=
          Metric.closedBall_subset_ball (by linarith) hw_clB
        have hTw_fr : T w ∈ frontier D := by
          have hpre := T.preimage_frontier D
          rw [← hpre] at hw
          exact hw
        have hf0 : f (T w) = 0 := hD_fr (T w) hTw_fr (hT_eq w hw_ball2).1
        exact hmem.2 (by rw [(hT_eq w hw_ball2).2, hf0])
      have hU_eq := hclopen_comp {z ∈ (univ : Set (Space d)) | g z ≠ 0} (T ⁻¹' D) z₀
        hU_open hU_conn hU_sub_ne hz₀U hU_fr
      exact ⟨⟨z₀, hU_sub_ne hz₀U, hU_eq.symm⟩, hU_subL⟩
    · intro D₁ _ D₂ _ hEq
      ext y
      have := congr_arg (fun S => T.symm y ∈ S) hEq
      simpa [Φ] using this
    · intro U ⟨hU_mem, hU_subL⟩
      obtain ⟨hU_open, hU_conn, _, hU_ne, hU_fr⟩ := nodalDomain_props isOpen_univ hU_mem
      let D : Set (Space d) := T '' U
      have hD_open : IsOpen D := T.isOpenMap U hU_open
      have hD_conn : IsConnected D := hU_conn.image T T.continuous.continuousOn
      have hD_subB : D ⊆ Metric.ball x (L * h) := by
        rw [← affineHomeo_image_ball x hh]; exact image_mono hU_subL
      have hD_sub_ne : D ⊆ {y ∈ Ω | f y ≠ 0} := by
        rintro _ ⟨z, hzU, rfl⟩
        have hz2 : z ∈ Metric.ball (0 : Space d) (L + 2) :=
          Metric.ball_subset_ball (by linarith) (hU_subL hzU)
        obtain ⟨hTzΩ, hgeq⟩ := hT_eq z hz2
        exact ⟨hTzΩ, by rw [← hgeq]; exact hU_ne z hzU⟩
      obtain ⟨z₀, hz₀U⟩ := hU_conn.nonempty
      have hD_fr : ∀ y ∈ frontier D, y ∉ {w ∈ Ω | f w ≠ 0} := fun y hy hmem => by
        have hzw : T.symm y ∈ frontier U := by
          have : T '' frontier U = frontier (T '' U) := T.image_frontier U
          rw [← this] at hy
          obtain ⟨z, hz, rfl⟩ := hy
          simpa using hz
        have hcl : T.symm y ∈ Metric.closedBall (0 : Space d) L :=
          Metric.closure_ball_subset_closedBall (closure_mono hU_subL hzw.1)
        have hball2 : T.symm y ∈ Metric.ball (0 : Space d) (L + 2) :=
          Metric.closedBall_subset_ball (by linarith) hcl
        have hg0 : g (T.symm y) = 0 := hU_fr (T.symm y) hzw trivial
        have hfeq := (hT_eq (T.symm y) hball2).2
        rw [T.apply_symm_apply] at hfeq
        exact hmem.2 (hfeq.symm.trans hg0)
      have hD_eq := hclopen_comp {w ∈ Ω | f w ≠ 0} D (T z₀) hD_open hD_conn hD_sub_ne
        ⟨z₀, hz₀U, rfl⟩ hD_fr
      refine ⟨D, ⟨⟨T z₀, hD_sub_ne ⟨z₀, hz₀U, rfl⟩, hD_eq.symm⟩, hD_subB⟩, ?_⟩
      ext z; simp [Φ, D]
  rw [containedNodalCount]
  congr 1
  change S_loc.encard = S_dom.encard
  rw [← hbij.image_eq, hbij.injOn.encard_image]

/-! ### Part 5.3: Portmanteau Borel Sandwiching for `containedNodalCount` and `BadComponentEvent` -/

/-- Natural-number contained nodal count (`ENat.toNat` of `encard`). -/
def containedNodalCountNat {d : ℕ} (L : ℝ) (u : Field d) : ℕ :=
  ({D ∈ nodalDomains univ u | D ⊆ Metric.ball (0 : Space d) L}.encard).toNat

/-- **Portmanteau Convergence of Expected Contained Nodal Count** on the interior layer. -/
theorem tendsto_lintegral_containedNodalCount_interiorLayer {d : ℕ} (hd : 3 ≤ d)
    {Ω : Set (Space d)} (hOpen : IsOpen Ω) (hBounded : Bornology.IsBounded Ω) (hvol : volume Ω = 1)
    {h : ℕ → ℝ} (hhPos : ∀ n, 0 < h n) (hhLim : Tendsto h atTop (𝓝 0))
    {φ : ℕ → Field d} (hDirichlet : ∀ n, IsDirichletEigenfunction Ω (h n) (φ n))
    {μ : ProbabilityMeasure (Field d)} (hBerry : IsBerryLaw μ)
    (hLocal : Tendsto (fun n => localLaw Ω hvol (φ n) (h n)) atTop (𝓝 μ))
    {L : ℝ} (hL : 0 < L) :
    Tendsto (fun n => ∫⁻ x in interiorLayer Ω (4 * (L + 2) * h n),
        containedNodalCount L (localField Ω (φ n) (h n) x))
      atTop (𝓝 (∫⁻ F, containedNodalCount L F ∂(μ : Measure (Field d)))) := by
  let M : ℕ := containedNodalBound d L
  let HL : Set (Field d) := {u : Field d | IsHelmholtzOnBall (L + 1) u}
  have hHL_closed : IsClosed HL := isClosed_isHelmholtzOnBall (L + 1)
  let G : ℕ → Set (Field d) := fun k =>
    ⋃₀ {V : Set (Field d) | IsOpen V ∧ ∀ u ∈ V, IsHelmholtzOnBall (L + 1) u → containedNodalCount L u = (k : ℝ≥0∞)}
  have hG_open : ∀ k, IsOpen (G k) := fun k => isOpen_sUnion fun _ hV => hV.1
  have hG_val : ∀ k u, u ∈ G k → IsHelmholtzOnBall (L + 1) u → containedNodalCount L u = (k : ℝ≥0∞) := by
    intro k u ⟨V, hV, huV⟩ huH; exact hV.2 u huV huH
  let Fset : ℕ → Set (Field d) := fun k =>
    HL \ ⋃ j ∈ (Finset.range (M + 1)).erase k, G j
  have hF_closed : ∀ k, IsClosed (Fset k) := fun k =>
    hHL_closed.sdiff (isOpen_biUnion fun j _ => hG_open j)
  have hHL_le : ∀ u ∈ HL, containedNodalCount L u ≤ (M : ℝ≥0∞) := fun u hu =>
    containedNodalCount_le_of_helmholtz hd hL
      ((contDiffOn_of_isHelmholtzOnBall hu).of_le (by simp))
      (fun z hz => laplacian_of_isHelmholtzOnBall hu hz)
  have hHL_eq_toNat : ∀ u ∈ HL, containedNodalCount L u = (containedNodalCountNat L u : ℝ≥0∞) ∧
      containedNodalCountNat L u ∈ Finset.range (M + 1) := fun u hu => by
    have hle := hHL_le u hu
    have henc_le : ({D ∈ nodalDomains univ u | D ⊆ Metric.ball (0 : Space d) L}.encard : ℕ∞) ≤ (M : ℕ∞) := by
      rw [containedNodalCount] at hle
      exact_mod_cast hle
    have hne : ({D ∈ nodalDomains univ u | D ⊆ Metric.ball (0 : Space d) L}.encard : ℕ∞) ≠ ⊤ :=
      ne_of_lt (henc_le.trans_lt (ENat.natCast_lt_top M))
    have hcoe : (containedNodalCountNat L u : ℕ∞) =
        {D ∈ nodalDomains univ u | D ⊆ Metric.ball (0 : Space d) L}.encard :=
      ENat.natCast_toNat hne
    have heq : containedNodalCount L u = (containedNodalCountNat L u : ℝ≥0∞) := by
      rw [containedNodalCount, ← hcoe]; simp
    refine ⟨heq, Finset.mem_range.2 (Nat.lt_succ_of_le ?_)⟩
    rw [← hcoe] at henc_le
    exact_mod_cast henc_le
  have hReg_in_G : ∀ F : Field d, IsRegularOnClosedBall L F →
      F ∈ G (containedNodalCountNat L F) ∧
      containedNodalCount L F = (containedNodalCountNat L F : ℝ≥0∞) ∧
      containedNodalCountNat L F ∈ Finset.range (M + 1) := by
    intro F hReg
    obtain ⟨heq, hmem⟩ := hHL_eq_toNat F hReg.1
    obtain ⟨V, hV_open, hFV, hV_const⟩ := isOpen_nhd_const_containedNodalCount hL hReg
    refine ⟨⟨V, ⟨hV_open, fun u huV huH => (hV_const u huV huH).trans heq⟩, hFV⟩, heq, hmem⟩
  have hG_sub_F : ∀ k ∈ Finset.range (M + 1), G k ∩ HL ⊆ Fset k := by
    intro k _ u ⟨huG, huH⟩
    refine ⟨huH, fun huU => ?_⟩
    obtain ⟨j, hj, huGj⟩ := Set.mem_iUnion₂.1 huU
    have h1 := hG_val k u huG huH
    have h2 := hG_val j u huGj huH
    have hkj : (k : ℝ≥0∞) = (j : ℝ≥0∞) := h1.symm.trans h2
    exact (Finset.ne_of_mem_erase hj) (by exact_mod_cast hkj.symm)
  have hF_diff_G_null : ∀ k ∈ Finset.range (M + 1), (μ : Measure (Field d)) (Fset k \ G k) = 0 := by
    intro k _
    refine measure_mono_null ?_ (measure_not_isRegularOnClosedBall_eq_zero hd hBerry hL)
    intro F ⟨hFF, hnotG⟩ hReg
    obtain ⟨hFG, _, hmem⟩ := hReg_in_G F hReg
    by_cases heq : containedNodalCountNat L F = k
    · rw [heq] at hFG; exact hnotG hFG
    · exact hFF.2 (Set.mem_iUnion₂.2 ⟨containedNodalCountNat L F,
        Finset.mem_erase.2 ⟨heq, hmem⟩, hFG⟩)
  have hμ_F_eq_G : ∀ k ∈ Finset.range (M + 1),
      (μ : Measure (Field d)) (Fset k) = (μ : Measure (Field d)) (G k) := by
    intro k hk
    refine le_antisymm ?_ ?_
    · have hsub : Fset k ⊆ G k ∪ (Fset k \ G k) := fun F hF => by
        by_cases hG' : F ∈ G k; exact Or.inl hG'; exact Or.inr ⟨hF, hG'⟩
      calc (μ : Measure (Field d)) (Fset k)
          ≤ (μ : Measure (Field d)) (G k) + (μ : Measure (Field d)) (Fset k \ G k) :=
            (measure_mono hsub).trans (measure_union_le _ _)
        _ = (μ : Measure (Field d)) (G k) := by rw [hF_diff_G_null k hk, add_zero]
    · have hsub : G k ⊆ Fset k ∪ {F : Field d | ¬ IsHelmholtzGlobal F} := fun F hFG => by
        by_cases hH : IsHelmholtzGlobal F
        · exact Or.inl (hG_sub_F k hk ⟨hFG, isHelmholtzOnBall_of_global hH⟩)
        · exact Or.inr hH
      have hH0 : (μ : Measure (Field d)) {F : Field d | ¬ IsHelmholtzGlobal F} = 0 :=
        ae_isHelmholtzGlobal_of_berry hd hBerry
      calc (μ : Measure (Field d)) (G k)
          ≤ (μ : Measure (Field d)) (Fset k) + (μ : Measure (Field d)) {F | ¬ IsHelmholtzGlobal F} :=
            (measure_mono hsub).trans (measure_union_le _ _)
        _ = (μ : Measure (Field d)) (Fset k) := by rw [hH0, add_zero]
  have hμ_int : ∫⁻ F, containedNodalCount L F ∂(μ : Measure (Field d)) =
      ∑ k ∈ Finset.range (M + 1), (k : ℝ≥0∞) * (μ : Measure (Field d)) (G k) := by
    have hae : (fun F : Field d => containedNodalCount L F) =ᵐ[(μ : Measure (Field d))]
        fun F => ∑ k ∈ Finset.range (M + 1), (k : ℝ≥0∞) * (G k).indicator (1 : Field d → ℝ≥0∞) F := by
      have hnull := measure_not_isRegularOnClosedBall_eq_zero hd hBerry hL
      filter_upwards [compl_mem_ae_iff.2 hnull] with F hReg
      have hReg' : IsRegularOnClosedBall L F := by simpa using hReg
      obtain ⟨hFG, heq, hmem⟩ := hReg_in_G F hReg'
      let k₀ := containedNodalCountNat L F
      rw [Finset.sum_eq_single k₀]
      · rw [Set.indicator_of_mem hFG, Pi.one_apply, mul_one]; exact heq
      · intro j _ hne
        have hnot : F ∉ G j := fun hjF => by
          have h1 := hG_val j F hjF hReg'.1
          have h2 : (j : ℝ≥0∞) = (k₀ : ℝ≥0∞) := h1.symm.trans heq
          exact hne (by exact_mod_cast h2)
        rw [Set.indicator_of_notMem hnot, mul_zero]
      · intro hnot; exact False.elim (hnot hmem)
    rw [lintegral_congr_ae hae, lintegral_finsetSum _ fun k _ =>
      (measurable_one.indicator (hG_open k).measurableSet).const_mul _]
    refine Finset.sum_congr rfl fun k _ => ?_
    rw [lintegral_const_mul _ (measurable_one.indicator (hG_open k).measurableSet),
      lintegral_indicator_one (hG_open k).measurableSet]
  let Ωin : ℕ → Set (Space d) := fun n => interiorLayer Ω (4 * (L + 2) * h n)
  let An : ℕ → ℕ → Set (Space d) := fun n k => Ωin n ∩ localField Ω (φ n) (h n) ⁻¹' G k
  let Bn : ℕ → ℕ → Set (Space d) := fun n k => Ωin n ∩ localField Ω (φ n) (h n) ⁻¹' Fset k
  have hAn_meas : ∀ n k, MeasurableSet (An n k) := fun n k =>
    (isOpen_interiorLayer hOpen _).measurableSet.inter ((hG_open k).measurableSet.preimage (measurable_localField Ω (φ n) (h n)))
  have hBn_meas : ∀ n k, MeasurableSet (Bn n k) := fun n k =>
    (isOpen_interiorLayer hOpen _).measurableSet.inter ((hF_closed k).measurableSet.preimage (measurable_localField Ω (φ n) (h n)))
  have hsand_lo : ∀ n, ∑ k ∈ Finset.range (M + 1), (k : ℝ≥0∞) * volume (An n k) ≤
      ∫⁻ x in Ωin n, containedNodalCount L (localField Ω (φ n) (h n) x) := by
    intro n
    have hsum_eq : ∑ k ∈ Finset.range (M + 1), (k : ℝ≥0∞) * volume (An n k) =
        ∫⁻ x in Ωin n, ∑ k ∈ Finset.range (M + 1),
          (k : ℝ≥0∞) * (An n k).indicator (1 : Space d → ℝ≥0∞) x := by
      rw [lintegral_finsetSum _ fun k _ => (measurable_one.indicator (hAn_meas n k)).const_mul _]
      refine Finset.sum_congr rfl fun k _ => ?_
      rw [lintegral_const_mul _ (measurable_one.indicator (hAn_meas n k)),
        lintegral_indicator_one (hAn_meas n k), Measure.restrict_apply (hAn_meas n k),
        inter_eq_left.2 inter_subset_left]
    rw [hsum_eq]
    refine setLIntegral_mono' (isOpen_interiorLayer hOpen _).measurableSet fun x hx => ?_
    have hxH : IsHelmholtzOnBall (L + 1) (localField Ω (φ n) (h n) x) :=
      isHelmholtzOnBall_localField hd hOpen (hhPos n) hL (hDirichlet n) hx
    by_cases hex : ∃ k ∈ Finset.range (M + 1), x ∈ An n k
    · obtain ⟨k₀, hk₀, hxk₀⟩ := hex
      rw [Finset.sum_eq_single k₀]
      · rw [Set.indicator_of_mem hxk₀, Pi.one_apply, mul_one, hG_val k₀ _ hxk₀.2 hxH]
      · intro j _ hne
        have hnot : x ∉ An n j := fun hxj => by
          have h1 := hG_val j _ hxj.2 hxH
          have h2 := hG_val k₀ _ hxk₀.2 hxH
          exact hne (by exact_mod_cast (h1.symm.trans h2))
        rw [Set.indicator_of_notMem hnot, mul_zero]
      · intro hnot; exact False.elim (hnot hk₀)
    · push Not at hex
      have h0 : ∑ k ∈ Finset.range (M + 1), (k : ℝ≥0∞) * (An n k).indicator (1 : Space d → ℝ≥0∞) x = 0 :=
        Finset.sum_eq_zero fun k hk => by rw [Set.indicator_of_notMem (hex k hk), mul_zero]
      rw [h0]; exact bot_le
  have hsand_hi : ∀ n, ∫⁻ x in Ωin n, containedNodalCount L (localField Ω (φ n) (h n) x) ≤
      ∑ k ∈ Finset.range (M + 1), (k : ℝ≥0∞) * volume (Bn n k) := by
    intro n
    have hsum_eq : ∑ k ∈ Finset.range (M + 1), (k : ℝ≥0∞) * volume (Bn n k) =
        ∫⁻ x in Ωin n, ∑ k ∈ Finset.range (M + 1),
          (k : ℝ≥0∞) * (Bn n k).indicator (1 : Space d → ℝ≥0∞) x := by
      rw [lintegral_finsetSum _ fun k _ => (measurable_one.indicator (hBn_meas n k)).const_mul _]
      refine Finset.sum_congr rfl fun k _ => ?_
      rw [lintegral_const_mul _ (measurable_one.indicator (hBn_meas n k)),
        lintegral_indicator_one (hBn_meas n k), Measure.restrict_apply (hBn_meas n k),
        inter_eq_left.2 inter_subset_left]
    rw [hsum_eq]
    refine setLIntegral_mono' (isOpen_interiorLayer hOpen _).measurableSet fun x hx => ?_
    have hxH : IsHelmholtzOnBall (L + 1) (localField Ω (φ n) (h n) x) :=
      isHelmholtzOnBall_localField hd hOpen (hhPos n) hL (hDirichlet n) hx
    obtain ⟨heq, hmem⟩ := hHL_eq_toNat _ hxH
    let k₀ := containedNodalCountNat L (localField Ω (φ n) (h n) x)
    have hxBn : x ∈ Bn n k₀ := by
      refine ⟨hx, hxH, fun huU => ?_⟩
      obtain ⟨j, hj, hxj⟩ := Set.mem_iUnion₂.1 huU
      have h1 := hG_val j _ hxj hxH
      exact (Finset.ne_of_mem_erase hj) (by exact_mod_cast (h1.symm.trans heq))
    calc containedNodalCount L (localField Ω (φ n) (h n) x)
        = (k₀ : ℝ≥0∞) * (Bn n k₀).indicator (1 : Space d → ℝ≥0∞) x := by
          rw [Set.indicator_of_mem hxBn, Pi.one_apply, mul_one]; exact heq
      _ ≤ ∑ k ∈ Finset.range (M + 1), (k : ℝ≥0∞) * (Bn n k).indicator (1 : Space d → ℝ≥0∞) x :=
          Finset.single_le_sum (f := fun k : ℕ => (k : ℝ≥0∞) * (Bn n k).indicator (1 : Space d → ℝ≥0∞) x)
            (fun _ _ => bot_le) hmem
  have hbdry_zero : Tendsto (fun n => volume (Ω \ Ωin n)) atTop (𝓝 0) :=
    volume_sdiff_interiorLayer_tendsto_zero (by omega) hOpen hBounded hvol hhLim (by positivity)
  have hAn_tend : ∀ k ∈ Finset.range (M + 1),
      Tendsto (fun n => volume (An n k)) atTop (𝓝 ((μ : Measure (Field d)) (G k))) := by
    intro k hk
    have hAn_le_Bn : ∀ n, volume (An n k) ≤ volume (Bn n k) := fun n => by
      refine measure_mono fun x ⟨hxΩ, hxG⟩ => ⟨hxΩ, hG_sub_F k hk ⟨hxG,
        isHelmholtzOnBall_localField hd hOpen (hhPos n) hL (hDirichlet n) hxΩ⟩⟩
    have hBn_le_law : ∀ n, volume (Bn n k) ≤ (localLaw Ω hvol (φ n) (h n) : Measure (Field d)) (Fset k) := fun n => by
      rw [localLaw, ProbabilityMeasure.coe_mk,
        Measure.map_apply (measurable_localField Ω (φ n) (h n)) (hF_closed k).measurableSet,
        Measure.restrict_apply ((hF_closed k).measurableSet.preimage (measurable_localField Ω (φ n) (h n)))]
      exact measure_mono fun x ⟨hxΩ, hxF⟩ => ⟨hxF, hxΩ.1⟩
    have hlaw_le_An : ∀ n, (localLaw Ω hvol (φ n) (h n) : Measure (Field d)) (G k) ≤
        volume (An n k) + volume (Ω \ Ωin n) := fun n => by
      rw [localLaw, ProbabilityMeasure.coe_mk,
        Measure.map_apply (measurable_localField Ω (φ n) (h n)) (hG_open k).measurableSet,
        Measure.restrict_apply ((hG_open k).measurableSet.preimage (measurable_localField Ω (φ n) (h n)))]
      have hsub : localField Ω (φ n) (h n) ⁻¹' G k ∩ Ω ⊆ An n k ∪ (Ω \ Ωin n) := fun x ⟨hxG, hxΩ⟩ => by
        by_cases hxin : x ∈ Ωin n
        · exact Or.inl ⟨hxin, hxG⟩
        · exact Or.inr ⟨hxΩ, hxin⟩
      exact (measure_mono hsub).trans (measure_union_le _ _)
    have h_liminf : (μ : Measure (Field d)) (G k) ≤ liminf (fun n => volume (An n k)) atTop := by
      calc (μ : Measure (Field d)) (G k)
          ≤ liminf (fun n => (localLaw Ω hvol (φ n) (h n) : Measure (Field d)) (G k)) atTop :=
            ProbabilityMeasure.le_liminf_measure_open_of_tendsto hLocal (hG_open k)
        _ ≤ liminf (fun n => volume (An n k) + volume (Ω \ Ωin n)) atTop :=
            liminf_le_liminf (Eventually.of_forall hlaw_le_An)
        _ ≤ liminf (fun n => volume (An n k)) atTop := ennreal_liminf_le_of_add_zero hbdry_zero
    have h_limsup : limsup (fun n => volume (An n k)) atTop ≤ (μ : Measure (Field d)) (G k) := by
      calc limsup (fun n => volume (An n k)) atTop
          ≤ limsup (fun n => (localLaw Ω hvol (φ n) (h n) : Measure (Field d)) (Fset k)) atTop :=
            limsup_le_limsup (Eventually.of_forall fun n => (hAn_le_Bn n).trans (hBn_le_law n))
        _ ≤ (μ : Measure (Field d)) (Fset k) :=
            ProbabilityMeasure.limsup_measure_closed_le_of_tendsto hLocal (hF_closed k)
        _ = (μ : Measure (Field d)) (G k) := hμ_F_eq_G k hk
    exact tendsto_of_le_liminf_of_limsup_le h_liminf h_limsup
  have hBn_tend : ∀ k ∈ Finset.range (M + 1),
      Tendsto (fun n => volume (Bn n k)) atTop (𝓝 ((μ : Measure (Field d)) (G k))) := by
    intro k hk
    have hAn_le_Bn : ∀ n, volume (An n k) ≤ volume (Bn n k) := fun n => by
      refine measure_mono fun x ⟨hxΩ, hxG⟩ => ⟨hxΩ, hG_sub_F k hk ⟨hxG,
        isHelmholtzOnBall_localField hd hOpen (hhPos n) hL (hDirichlet n) hxΩ⟩⟩
    have hBn_le_law : ∀ n, volume (Bn n k) ≤ (localLaw Ω hvol (φ n) (h n) : Measure (Field d)) (Fset k) := fun n => by
      rw [localLaw, ProbabilityMeasure.coe_mk,
        Measure.map_apply (measurable_localField Ω (φ n) (h n)) (hF_closed k).measurableSet,
        Measure.restrict_apply ((hF_closed k).measurableSet.preimage (measurable_localField Ω (φ n) (h n)))]
      exact measure_mono fun x ⟨hxΩ, hxF⟩ => ⟨hxF, hxΩ.1⟩
    have h_liminf : (μ : Measure (Field d)) (G k) ≤ liminf (fun n => volume (Bn n k)) atTop := by
      calc (μ : Measure (Field d)) (G k)
          = liminf (fun n => volume (An n k)) atTop := (hAn_tend k hk).liminf_eq.symm
        _ ≤ liminf (fun n => volume (Bn n k)) atTop := liminf_le_liminf (Eventually.of_forall hAn_le_Bn)
    have h_limsup : limsup (fun n => volume (Bn n k)) atTop ≤ (μ : Measure (Field d)) (G k) := by
      calc limsup (fun n => volume (Bn n k)) atTop
          ≤ limsup (fun n => (localLaw Ω hvol (φ n) (h n) : Measure (Field d)) (Fset k)) atTop :=
            limsup_le_limsup (Eventually.of_forall hBn_le_law)
        _ ≤ (μ : Measure (Field d)) (Fset k) :=
            ProbabilityMeasure.limsup_measure_closed_le_of_tendsto hLocal (hF_closed k)
        _ = (μ : Measure (Field d)) (G k) := hμ_F_eq_G k hk
    exact tendsto_of_le_liminf_of_limsup_le h_liminf h_limsup
  have hsum_lo : Tendsto (fun n => ∑ k ∈ Finset.range (M + 1), (k : ℝ≥0∞) * volume (An n k))
      atTop (𝓝 (∑ k ∈ Finset.range (M + 1), (k : ℝ≥0∞) * (μ : Measure (Field d)) (G k))) :=
    tendsto_finsetSum _ fun k hk =>
      ENNReal.Tendsto.const_mul (hAn_tend k hk) (Or.inr (ENNReal.natCast_ne_top k))
  have hsum_hi : Tendsto (fun n => ∑ k ∈ Finset.range (M + 1), (k : ℝ≥0∞) * volume (Bn n k))
      atTop (𝓝 (∑ k ∈ Finset.range (M + 1), (k : ℝ≥0∞) * (μ : Measure (Field d)) (G k))) :=
    tendsto_finsetSum _ fun k hk =>
      ENNReal.Tendsto.const_mul (hBn_tend k hk) (Or.inr (ENNReal.natCast_ne_top k))
  rw [hμ_int]
  exact tendsto_of_tendsto_of_tendsto_of_le_of_le hsum_lo hsum_hi hsand_lo hsand_hi

/-- Closed outer approximation of `BadComponentEvent R M` inside `IsHelmholtzOnBall (R + 1)`. -/
def closedBadEvent {d : ℕ} (R M : ℝ) : Set (Field d) :=
  {u : Field d | IsHelmholtzOnBall (R + 1) u} \
    ⋃₀ {V : Set (Field d) | IsOpen V ∧
      ∀ u ∈ V, IsHelmholtzOnBall (R + 1) u → ¬ BadComponentEvent R M u}

lemma isClosed_closedBadEvent {d : ℕ} (R M : ℝ) : IsClosed (closedBadEvent (d := d) R M) :=
  (isClosed_isHelmholtzOnBall (R + 1)).sdiff (isOpen_sUnion fun _ hV => hV.1)

lemma mem_closedBadEvent_of_bad {d : ℕ} {R M : ℝ} {u : Field d}
    (huH : IsHelmholtzOnBall (R + 1) u) (hbad : BadComponentEvent R M u) :
    u ∈ closedBadEvent R M := by
  refine ⟨huH, fun huU => ?_⟩
  obtain ⟨V, hV, huV⟩ := huU
  exact hV.2 u huV huH hbad

/-- The Berry measure of `closedBadEvent (R + 1) M` tends to `0` as `R → ∞` (using Step 4!). -/
theorem tendsto_berry_closedBadEvent_zero {d : ℕ} (hd : 3 ≤ d)
    {μ : ProbabilityMeasure (Field d)} (hBerry : IsBerryLaw μ) (M : ℝ) :
    Tendsto (fun R : ℕ => (μ : Measure (Field d)) (closedBadEvent ((R : ℝ) + 1) M)) atTop (𝓝 0) := by
  have hd1 : 1 ≤ d := by omega
  let Good : Set (Field d) :=
    {F : Field d | IsHelmholtzGlobal F ∧ F 0 ≠ 0 ∧ ∀ r : ℕ, IsRegularOnClosedBall ((r : ℝ) + 1) F}
  have hGood_compl_null : (μ : Measure (Field d)) Goodᶜ = 0 := by
    have hsub : Goodᶜ ⊆ {F | ¬ IsHelmholtzGlobal F} ∪
        ({F | F 0 = 0} ∪ ⋃ r : ℕ, {F | ¬ IsRegularOnClosedBall ((r : ℝ) + 1) F}) := by
      intro F hF
      by_cases h1 : IsHelmholtzGlobal F
      · right
        by_cases h2 : F 0 = 0
        · exact Or.inl h2
        · right
          have hnot : ¬ ∀ r : ℕ, IsRegularOnClosedBall ((r : ℝ) + 1) F := fun hall => hF ⟨h1, h2, hall⟩
          push Not at hnot
          exact Set.mem_iUnion.2 hnot
      · exact Or.inl h1
    refine measure_mono_null hsub (measure_union_null (ae_isHelmholtzGlobal_of_berry hd hBerry)
      (measure_union_null (measure_eval_zero_eq_zero hd hBerry 0)
        (measure_iUnion_null fun r => measure_not_isRegularOnClosedBall_eq_zero hd hBerry (by positivity))))
  have hbad_of_mem : ∀ r : ℕ, ∀ F ∈ Good, F ∈ closedBadEvent ((r : ℝ) + 1) M →
      BadComponentEvent ((r : ℝ) + 1) M F := by
    intro r F hFG hmem
    by_contra hnot
    obtain ⟨V, hV_open, hFV, hV_not⟩ :=
      isOpen_nhd_not_badComponentEvent hd1 (by positivity : (0 : ℝ) < (r : ℝ) + 1) (hFG.2.2 r) hFG.2.1 hnot
    exact hmem.2 ⟨V, ⟨hV_open, hV_not⟩, hFV⟩
  have hbad_anti : ∀ {R₁ R₂ : ℝ}, R₁ ≤ R₂ → ∀ F : Field d,
      BadComponentEvent R₂ M F → BadComponentEvent R₁ M F := by
    intro R₁ R₂ hle F ⟨hF0, hnot_sub, hvol_le⟩
    refine ⟨hF0, fun hsub => hnot_sub (hsub.trans (Metric.ball_subset_ball hle)), ?_⟩
    have hcomp_sub : connectedComponentIn {z ∈ Metric.ball (0 : Space d) R₁ | F z ≠ 0} 0 ⊆
        connectedComponentIn {z ∈ Metric.ball (0 : Space d) R₂ | F z ≠ 0} 0 :=
      connectedComponentIn_mono 0 fun z ⟨hzB, hzF⟩ => ⟨Metric.ball_subset_ball hle hzB, hzF⟩
    exact (measure_mono hcomp_sub).trans hvol_le
  let DM : ℕ → Set (Field d) := fun R => ⋂ j ∈ Finset.range (R + 1), closedBadEvent ((j : ℝ) + 1) M
  have hDM_anti : Antitone DM := fun R₁ R₂ hle =>
    biInter_subset_biInter_left (Finset.range_mono (Nat.add_le_add_right hle 1))
  have hDM_meas : ∀ R, NullMeasurableSet (DM R) (μ : Measure (Field d)) := fun R =>
    (MeasurableSet.biInter (Finset.countable_toSet (Finset.range (R + 1)))
      fun j _ => (isClosed_closedBadEvent ((j : ℝ) + 1) M).measurableSet).nullMeasurableSet
  have hDM0_fin : (μ : Measure (Field d)) (DM 0) ≠ ⊤ := measure_ne_top _ _
  have hle_DM : ∀ R : ℕ, (μ : Measure (Field d)) (closedBadEvent ((R : ℝ) + 1) M) ≤
      (μ : Measure (Field d)) (DM R) := by
    intro R
    have hsub : closedBadEvent ((R : ℝ) + 1) M ⊆ DM R ∪ Goodᶜ := fun F hF => by
      by_cases hG : F ∈ Good
      · left
        refine Set.mem_iInter₂.2 fun j hj => ?_
        have hbadR := hbad_of_mem R F hG hF
        have hle : (j : ℝ) + 1 ≤ (R : ℝ) + 1 := by
          have : j ≤ R := Nat.lt_succ_iff.1 (Finset.mem_range.1 hj)
          exact_mod_cast Nat.add_le_add_right this 1
        exact mem_closedBadEvent_of_bad (isHelmholtzOnBall_of_global hG.1) (hbad_anti hle F hbadR)
      · exact Or.inr hG
    calc (μ : Measure (Field d)) (closedBadEvent ((R : ℝ) + 1) M)
        ≤ (μ : Measure (Field d)) (DM R) + (μ : Measure (Field d)) Goodᶜ :=
          (measure_mono hsub).trans (measure_union_le _ _)
      _ = (μ : Measure (Field d)) (DM R) := by rw [hGood_compl_null, add_zero]
  have hDM_inter_null : (μ : Measure (Field d)) (⋂ R : ℕ, DM R) = 0 := by
    have hsub : (⋂ R : ℕ, DM R) ⊆
        Goodᶜ ∪ {F : Field d | IsHelmholtzGlobal F ∧ F 0 ≠ 0 ∧
          ¬ Bornology.IsBounded (connectedComponentIn {z : Space d | F z ≠ 0} 0) ∧
          volume (connectedComponentIn {z : Space d | F z ≠ 0} 0) ≤ ENNReal.ofReal M} := by
      intro F hF
      by_cases hG : F ∈ Good
      · right
        have hall_bad : ∀ R : ℕ, BadComponentEvent ((R : ℝ) + 1) M F := fun R =>
          hbad_of_mem R F hG (Set.mem_iInter₂.1 (Set.mem_iInter.1 hF R) R (Finset.self_mem_range_succ R))
        let C0 := connectedComponentIn {z : Space d | F z ≠ 0} 0
        have hunb : ¬ Bornology.IsBounded C0 := by
          intro hbdd
          obtain ⟨r, hr⟩ := hbdd.subset_closedBall (0 : Space d)
          let R : ℕ := ⌈max r 0⌉₊
          have hsubB : C0 ⊆ Metric.ball (0 : Space d) ((R : ℝ) + 1) := by
            refine hr.trans (Metric.closedBall_subset_ball ?_)
            have hle : r ≤ (R : ℝ) := (le_max_left r 0).trans (Nat.le_ceil _)
            linarith
          exact (hall_bad R).2.1 hsubB
        let CR : ℕ → Set (Space d) := fun R =>
          connectedComponentIn {z ∈ Metric.ball (0 : Space d) ((R : ℝ) + 1) | F z ≠ 0} 0
        have hCR_mono : Monotone CR := fun R₁ R₂ hle =>
          connectedComponentIn_mono 0 fun z ⟨hzB, hzF⟩ =>
            ⟨Metric.ball_subset_ball (by exact_mod_cast Nat.add_le_add_right hle 1) hzB, hzF⟩
        have hCR_union : (⋃ R : ℕ, CR R) = C0 := by
          refine Subset.antisymm (iUnion_subset fun R => connectedComponentIn_mono 0 fun _ h => h.2) ?_
          intro z hzC0
          have hset : {w ∈ (univ : Set (Space d)) | F w ≠ 0} = {w : Space d | F w ≠ 0} := by ext; simp
          have hC0_mem : C0 ∈ nodalDomains univ F := ⟨0, ⟨trivial, hG.2.1⟩, by rw [hset]⟩
          obtain ⟨hC0_open, hC0_conn, _, _, _⟩ := nodalDomain_props isOpen_univ hC0_mem
          have hC0_path : IsPathConnected C0 := (hC0_open.isConnected_iff_isPathConnected).1 hC0_conn
          obtain ⟨γ, hγ⟩ := hC0_path.joinedIn 0 (mem_connectedComponentIn hG.2.1) z hzC0
          obtain ⟨r, hr⟩ := (isCompact_range γ.continuous).isBounded.subset_closedBall (0 : Space d)
          let R : ℕ := ⌈max r 0⌉₊
          have hrange_sub : range γ ⊆ {w ∈ Metric.ball (0 : Space d) ((R : ℝ) + 1) | F w ≠ 0} := by
            rintro _ ⟨t, rfl⟩
            refine ⟨Metric.closedBall_subset_ball (by
              have hle : r ≤ (R : ℝ) := (le_max_left r 0).trans (Nat.le_ceil _)
              linarith) (hr ⟨t, rfl⟩), (connectedComponentIn_subset _ _ (hγ t))⟩
          have hrange_conn : IsPreconnected (range γ) := by
            rw [← Set.image_univ]; exact isPreconnected_univ.image γ γ.continuous.continuousOn
          have hsub_CR := hrange_conn.subset_connectedComponentIn ⟨0, γ.source⟩ hrange_sub
          exact Set.mem_iUnion.2 ⟨R, hsub_CR ⟨1, γ.target⟩⟩
        have hvol_tend : Tendsto (fun R : ℕ => volume (CR R)) atTop (𝓝 (volume C0)) := by
          rw [← hCR_union]
          exact MeasureTheory.tendsto_measure_iUnion_atTop hCR_mono
        have hvol_le : volume C0 ≤ ENNReal.ofReal M :=
          le_of_tendsto' hvol_tend fun R => (hall_bad R).2.2
        exact ⟨hG.1, hG.2.1, hunb, hvol_le⟩
      · exact Or.inl hG
    exact measure_mono_null hsub (measure_union_null hGood_compl_null
      (measure_unbounded_finiteVolume_eq_zero hd hBerry M))
  have hDM_tend : Tendsto (fun R : ℕ => (μ : Measure (Field d)) (DM R)) atTop (𝓝 0) := by
    have ht := MeasureTheory.tendsto_measure_iInter_atTop hDM_meas hDM_anti ⟨0, hDM0_fin⟩
    rwa [hDM_inter_null] at ht
  exact tendsto_of_tendsto_of_tendsto_of_le_of_le' tendsto_const_nhds hDM_tend
    (Eventually.of_forall fun _ => bot_le) (Eventually.of_forall hle_DM)

/-! ### Part 5.4: Bad Nodal Domains Map Into `closedBadEvent` -/

lemma volume_affineHomeo_image {d : ℕ} (x : Space d) {h : ℝ} (hh : 0 < h)
    (C : Set (Space d)) :
    volume (affineHomeo x hh '' C) = ENNReal.ofReal (h ^ d) * volume C := by
  have heq : affineHomeo x hh '' C = (fun y => -x + y) ⁻¹' (h • C) := by
    ext y
    simp only [mem_image, mem_preimage, affineHomeo_apply, Set.mem_smul_set]
    constructor
    · rintro ⟨z, hz, rfl⟩; exact ⟨z, hz, by abel⟩
    · rintro ⟨z, hz, hEq⟩; exact ⟨z, hz, by have := congr_arg (x + ·) hEq; simpa using this⟩
  rw [heq, measure_preimage_add, Measure.addHaar_smul, finrank_euclideanSpace_fin,
    abs_of_pos (pow_pos hh d)]

/-- Every point `x` in a bad nodal domain `D` inside `interiorLayer Ω (4 * (R + 2) * h)`
produces a local field in `closedBadEvent R M`. -/
lemma localField_mem_closedBadEvent_of_bad_domain {d : ℕ} (hd : 3 ≤ d)
    {Ω : Set (Space d)} (hOpen : IsOpen Ω) {h R M : ℝ} (hh : 0 < h) (hR : 0 < R) (_hM : 0 < M)
    {f : Field d} (hf : IsDirichletEigenfunction Ω h f) {D : Set (Space d)}
    (hD : D ∈ nodalDomains Ω f) (h_diam : 2 * R * h < Metric.diam D)
    (h_vol : volume D ≤ ENNReal.ofReal (M * h ^ d))
    {x : Space d} (hxD : x ∈ D) (hxIn : x ∈ interiorLayer Ω (4 * (R + 2) * h)) :
    localField Ω f h x ∈ closedBadEvent R M := by
  have hH : IsHelmholtzOnBall (R + 1) (localField Ω f h x) :=
    isHelmholtzOnBall_localField hd hOpen hh hR hf hxIn
  refine mem_closedBadEvent_of_bad hH ?_
  let g : Field d := localField Ω f h x
  let T : Space d ≃ₜ Space d := affineHomeo x hh
  have hT_eq : ∀ z ∈ Metric.ball (0 : Space d) (R + 2), T z ∈ Ω ∧ g z = f (T z) := fun z hz =>
    localField_eq_on_ball hh hR hxIn hz
  have h0_ball : (0 : Space d) ∈ Metric.ball (0 : Space d) (R + 2) := Metric.mem_ball_self (by linarith)
  have hT0 : T 0 = x := by simp [T]
  have hg0 : g 0 ≠ 0 := by
    rw [(hT_eq 0 h0_ball).2, hT0]
    exact (nodalDomain_props hOpen hD).2.2.2.1 x hxD
  refine ⟨hg0, ?_, ?_⟩
  · intro hsub
    let U := connectedComponentIn {z : Space d | g z ≠ 0} 0
    have hset : {z ∈ (univ : Set (Space d)) | g z ≠ 0} = {z : Space d | g z ≠ 0} := by ext; simp
    have hU_mem : U ∈ nodalDomains univ g := ⟨0, ⟨trivial, hg0⟩, by rw [hset]⟩
    obtain ⟨hU_open, hU_conn, _, hU_ne, hU_fr⟩ := nodalDomain_props isOpen_univ hU_mem
    have hTU_open : IsOpen (T '' U) := T.isOpenMap U hU_open
    have hTU_fr : ∀ y ∈ frontier (T '' U), y ∉ {w ∈ Ω | f w ≠ 0} := fun y hy hmem => by
      have hzw : T.symm y ∈ frontier U := by
        rw [← T.image_frontier U] at hy
        obtain ⟨z, hz, rfl⟩ := hy; simpa using hz
      have hcl : T.symm y ∈ Metric.closedBall (0 : Space d) R :=
        Metric.closure_ball_subset_closedBall (closure_mono hsub hzw.1)
      have hz2 : T.symm y ∈ Metric.ball (0 : Space d) (R + 2) := Metric.closedBall_subset_ball (by linarith) hcl
      have hg0' : g (T.symm y) = 0 := hU_fr (T.symm y) hzw trivial
      have hfeq := (hT_eq (T.symm y) hz2).2
      rw [T.apply_symm_apply] at hfeq
      exact hmem.2 (hfeq.symm.trans hg0')
    have hD_in_TU : D ⊆ T '' U := by
      obtain ⟨_, hD_conn, hD_subΩ, hD_ne, _⟩ := nodalDomain_props hOpen hD
      have hD_cov : D ⊆ T '' U ∪ (closure (T '' U))ᶜ := fun y hyD => by
        by_cases hcl : y ∈ closure (T '' U)
        · left; by_contra hnot
          exact hTU_fr y ⟨hcl, by rwa [hTU_open.interior_eq]⟩ ⟨hD_subΩ hyD, hD_ne y hyD⟩
        · exact Or.inr hcl
      by_contra hnot
      obtain ⟨y, hyD, hynot⟩ := Set.not_subset.1 hnot
      obtain ⟨p, _, hp1, hp2⟩ := hD_conn.isPreconnected (T '' U) (closure (T '' U))ᶜ
        hTU_open isClosed_closure.isOpen_compl hD_cov
        ⟨x, hxD, ⟨0, mem_connectedComponentIn hg0, hT0⟩⟩
        ⟨y, hyD, (hD_cov hyD).resolve_left hynot⟩
      exact hp2 (subset_closure hp1)
    have hD_sub_ball : D ⊆ Metric.ball x (R * h) := by
      rw [← affineHomeo_image_ball x hh]; exact hD_in_TU.trans (image_mono hsub)
    have hdiam_le : Metric.diam D ≤ 2 * R * h := by
      refine Metric.diam_le_of_forall_dist_le (by positivity) fun y₁ hy₁ y₂ hy₂ => ?_
      have h1 : dist y₁ x < R * h := hD_sub_ball hy₁
      have h2 : dist y₂ x < R * h := hD_sub_ball hy₂
      calc dist y₁ y₂ ≤ dist y₁ x + dist x y₂ := dist_triangle y₁ x y₂
        _ = dist y₁ x + dist y₂ x := by rw [dist_comm x y₂]
        _ ≤ 2 * R * h := by linarith
    linarith
  · let C := connectedComponentIn {z ∈ Metric.ball (0 : Space d) R | g z ≠ 0} 0
    have hTC_sub : T '' C ⊆ D := by
      rcases hD with ⟨x₀, _, rfl⟩
      rw [connectedComponentIn_eq hxD]
      have hC_sub : C ⊆ {z ∈ Metric.ball (0 : Space d) R | g z ≠ 0} := connectedComponentIn_subset _ _
      have hC_conn : IsPreconnected (T '' C) :=
        isPreconnected_connectedComponentIn.image T T.continuous.continuousOn
      refine hC_conn.subset_connectedComponentIn
        ⟨0, mem_connectedComponentIn ⟨Metric.mem_ball_self hR, hg0⟩, hT0⟩ ?_
      rintro _ ⟨z, hzC, rfl⟩
      have hz2 : z ∈ Metric.ball (0 : Space d) (R + 2) := Metric.ball_subset_ball (by linarith) (hC_sub hzC).1
      obtain ⟨hTzΩ, hgeq⟩ := hT_eq z hz2
      exact ⟨hTzΩ, by rw [← hgeq]; exact (hC_sub hzC).2⟩
    have hmul : ENNReal.ofReal (h ^ d) * volume C ≤ ENNReal.ofReal (h ^ d) * ENNReal.ofReal M := by
      calc ENNReal.ofReal (h ^ d) * volume C
          = volume (T '' C) := (volume_affineHomeo_image x hh C).symm
        _ ≤ volume D := measure_mono hTC_sub
        _ ≤ ENNReal.ofReal (M * h ^ d) := h_vol
        _ = ENNReal.ofReal (h ^ d) * ENNReal.ofReal M := by
            rw [mul_comm M (h ^ d), ENNReal.ofReal_mul (pow_nonneg hh.le d)]
    have hhd_pos : (0 : ℝ≥0∞) < ENNReal.ofReal (h ^ d) := ENNReal.ofReal_pos.2 (pow_pos hh d)
    calc volume C
        = (ENNReal.ofReal (h ^ d))⁻¹ * (ENNReal.ofReal (h ^ d) * volume C) := by
          rw [← mul_assoc, ENNReal.inv_mul_cancel hhd_pos.ne' ENNReal.ofReal_ne_top, one_mul]
      _ ≤ (ENNReal.ofReal (h ^ d))⁻¹ * (ENNReal.ofReal (h ^ d) * ENNReal.ofReal M) :=
          mul_le_mul' le_rfl hmul
      _ = ENNReal.ofReal M := by
          rw [← mul_assoc, ENNReal.inv_mul_cancel hhd_pos.ne' ENNReal.ofReal_ne_top, one_mul]

/-! ### Part 5.5: Ball Scaling, Lower Bound, Upper Bound, & Final Assembly -/

lemma volume_ball_scale {d : ℕ} (hd : 1 ≤ d) (x : Space d) {r : ℝ} (hr : 0 ≤ r) :
    volume (Metric.ball x r) = ENNReal.ofReal (r ^ d) * volume (Metric.ball (0 : Space d) 1) := by
  have : Nontrivial (Space d) := ⟨⟨EuclideanSpace.single (⟨0, by omega⟩ : Fin d) (1 : ℝ), 0, fun h => by
    have := congr_arg (fun v : Space d => v ⟨0, by omega⟩) h; simp at this⟩⟩
  rw [Measure.addHaar_ball_center volume x r, Measure.addHaar_ball volume (0 : Space d) hr,
    finrank_euclideanSpace_fin]

lemma volume_ball_mul {d : ℕ} (hd : 1 ≤ d) (x : Space d) {r h : ℝ} (hr : 0 ≤ r) (hh : 0 ≤ h) :
    volume (Metric.ball x (r * h)) = ENNReal.ofReal h ^ d * volume (Metric.ball (0 : Space d) r) := by
  rw [volume_ball_scale hd x (mul_nonneg hr hh), volume_ball_scale hd 0 hr, mul_pow,
    ENNReal.ofReal_mul (pow_nonneg hr d), ← ENNReal.ofReal_pow hh, mul_comm (ENNReal.ofReal (r ^ d)),
    mul_assoc]

/-- **Part A (Lower Bound)**: `(cNS : ℝ≥0∞) ≤ liminf_n h_n^d * #nodalDomains`. -/
lemma liminf_nodal_density_ge {d : ℕ} (hd : 3 ≤ d)
    {Ω : Set (Space d)} (hOpen : IsOpen Ω) (hBounded : Bornology.IsBounded Ω) (hvol : volume Ω = 1)
    {h : ℕ → ℝ} (hhPos : ∀ n, 0 < h n) (hhLim : Tendsto h atTop (𝓝 0))
    {φ : ℕ → Field d} (hDirichlet : ∀ n, IsDirichletEigenfunction Ω (h n) (φ n))
    {μ : ProbabilityMeasure (Field d)} (hBerry : IsBerryLaw μ)
    (hLocal : Tendsto (fun n => localLaw Ω hvol (φ n) (h n)) atTop (𝓝 μ))
    {cNS : ℝ≥0} (hNS : Tendsto (expectedNodalDensity μ) atTop (𝓝 (cNS : ℝ≥0∞))) :
    (cNS : ℝ≥0∞) ≤
      liminf (fun n => ENNReal.ofReal (h n) ^ d * ((nodalDomains Ω (φ n)).encard : ℝ≥0∞)) atTop := by
  have hd1 : 1 ≤ d := by omega
  let X : ℕ → ℝ≥0∞ := fun n => ENNReal.ofReal (h n) ^ d * ((nodalDomains Ω (φ n)).encard : ℝ≥0∞)
  have hL_le : ∀ L : ℝ, 0 < L → expectedNodalDensity μ L ≤ liminf X atTop := by
    intro L hL
    let Ωin : ℕ → Set (Space d) := fun n => interiorLayer Ω (4 * (L + 2) * h n)
    have h_ineq : ∀ n, ∫⁻ x in Ωin n, containedNodalCount L (localField Ω (φ n) (h n) x) ≤
        volume (Metric.ball (0 : Space d) L) * X n := by
      intro n
      have hfin := finite_nodalDomains_of_dirichlet hd hOpen hBounded (hhPos n) (hDirichlet n)
      let Sfin : Finset (Set (Space d)) := hfin.toFinset
      have hrep_ex : ∀ D : Sfin, ∃ y : Space d, y ∈ D.1 := fun D =>
        (nodalDomain_props hOpen (hfin.mem_toFinset.1 D.2)).2.1.nonempty
      choose yD hyD using hrep_ex
      have hpt : ∀ x ∈ Ωin n, containedNodalCount L (localField Ω (φ n) (h n) x) ≤
          ∑ D : Sfin, (Metric.ball (yD D) (L * h n)).indicator (1 : Space d → ℝ≥0∞) x := by
        intro x hx
        rw [containedNodalCount_localField_eq hOpen (hhPos n) hL hx]
        let Sx : Finset Sfin := Finset.univ.filter fun D : Sfin => D.1 ⊆ Metric.ball x (L * h n)
        have hsub_eq : {D ∈ nodalDomains Ω (φ n) | D ⊆ Metric.ball x (L * h n)} =
            (Sx.image (fun D : Sfin => D.1) : Set (Set (Space d))) := by
          ext D; simp only [Sx, Finset.coe_image, mem_image, Finset.mem_coe, Finset.mem_filter,
            Finset.mem_univ, true_and, Set.mem_ofPred_eq]
          constructor
          · rintro ⟨hD, hsub⟩; exact ⟨⟨D, hfin.mem_toFinset.2 hD⟩, hsub, rfl⟩
          · rintro ⟨D', hsub, rfl⟩; exact ⟨hfin.mem_toFinset.1 D'.2, hsub⟩
        rw [hsub_eq, Set.encard_coe_eq_coe_finsetCard]
        have hcard_le : (Sx.image (fun D : Sfin => D.1)).card ≤ Sx.card := Finset.card_image_le
        calc ((Sx.image (fun D : Sfin => D.1)).card : ℝ≥0∞)
            ≤ (Sx.card : ℝ≥0∞) := by exact_mod_cast hcard_le
          _ = ∑ _D ∈ Sx, (1 : ℝ≥0∞) := by simp
          _ ≤ ∑ D ∈ Sx, (Metric.ball (yD D) (L * h n)).indicator (1 : Space d → ℝ≥0∞) x := by
              refine Finset.sum_le_sum fun D hDSx => ?_
              have hDsub : D.1 ⊆ Metric.ball x (L * h n) := (Finset.mem_filter.1 hDSx).2
              have hxB : x ∈ Metric.ball (yD D) (L * h n) := by
                rw [Metric.mem_ball, dist_comm]; exact hDsub (hyD D)
              rw [Set.indicator_of_mem hxB, Pi.one_apply]
          _ ≤ ∑ D : Sfin, (Metric.ball (yD D) (L * h n)).indicator (1 : Space d → ℝ≥0∞) x :=
              Finset.sum_le_univ_sum_of_nonneg fun _ => bot_le
      calc ∫⁻ x in Ωin n, containedNodalCount L (localField Ω (φ n) (h n) x)
          ≤ ∫⁻ x in Ωin n, ∑ D : Sfin,
              (Metric.ball (yD D) (L * h n)).indicator (1 : Space d → ℝ≥0∞) x :=
            setLIntegral_mono' (isOpen_interiorLayer hOpen _).measurableSet hpt
        _ = ∑ D : Sfin, ∫⁻ x in Ωin n,
              (Metric.ball (yD D) (L * h n)).indicator (1 : Space d → ℝ≥0∞) x :=
            lintegral_finsetSum _ fun _ _ => measurable_const.indicator measurableSet_ball
        _ ≤ ∑ D : Sfin, volume (Metric.ball (yD D) (L * h n)) := by
            refine Finset.sum_le_sum fun D _ => ?_
            rw [lintegral_indicator_one measurableSet_ball]
            exact Measure.restrict_apply_le _ _
        _ = ∑ _D : Sfin, (ENNReal.ofReal (h n) ^ d * volume (Metric.ball (0 : Space d) L)) := by
            refine Finset.sum_congr rfl fun D _ => volume_ball_mul hd1 (yD D) hL.le (hhPos n).le
        _ = volume (Metric.ball (0 : Space d) L) * X n := by
            dsimp only [X, Sfin]
            rw [Finset.sum_const, Finset.card_univ, Fintype.card_coe, nsmul_eq_mul,
              hfin.encard_eq_coe_toFinset_card,
              show ((hfin.toFinset.card : ℕ∞) : ℝ≥0∞) = (hfin.toFinset.card : ℝ≥0∞) by simp]
            ring
    have htend := tendsto_lintegral_containedNodalCount_interiorLayer hd hOpen hBounded hvol
      hhPos hhLim hDirichlet hBerry hLocal hL
    let c := volume (Metric.ball (0 : Space d) L)
    have hc0 : c ≠ 0 := (Metric.measure_ball_pos volume 0 hL).ne'
    have hc_top : c ≠ ⊤ := measure_ball_lt_top.ne
    have hmul_le : ∫⁻ F, containedNodalCount L F ∂(μ : Measure (Field d)) ≤ c * liminf X atTop := by
      have h1 : ∫⁻ F, containedNodalCount L F ∂(μ : Measure (Field d)) ≤
          liminf (fun n => c * X n) atTop := by
        rw [← htend.liminf_eq]
        exact liminf_le_liminf (Eventually.of_forall h_ineq)
      have h2 : c⁻¹ * liminf (fun n => c * X n) atTop ≤ liminf X atTop := by
        calc c⁻¹ * liminf (fun n => c * X n) atTop
            ≤ liminf (fun n => c⁻¹ * (c * X n)) atTop :=
              ennreal_const_mul_liminf_le (ENNReal.inv_ne_zero.2 hc_top) (ENNReal.inv_ne_top.2 hc0)
          _ = liminf X atTop := by
              congr 1; ext n; rw [← mul_assoc, ENNReal.inv_mul_cancel hc0 hc_top, one_mul]
      calc ∫⁻ F, containedNodalCount L F ∂(μ : Measure (Field d))
          = c * (c⁻¹ * ∫⁻ F, containedNodalCount L F ∂(μ : Measure (Field d))) := by
            rw [← mul_assoc, ENNReal.mul_inv_cancel hc0 hc_top, one_mul]
        _ ≤ c * (c⁻¹ * liminf (fun n => c * X n) atTop) := mul_le_mul' le_rfl (mul_le_mul' le_rfl h1)
        _ ≤ c * liminf X atTop := mul_le_mul' le_rfl h2
    rw [expectedNodalDensity, ENNReal.div_le_iff hc0 hc_top]
    rwa [mul_comm]
  exact le_of_tendsto hNS (by filter_upwards [eventually_gt_atTop (0 : ℝ)] with L hL; exact hL_le L hL)

/-- **Part B1 (3-Way Split Upper Bound for fixed `M, R, L`)**. -/
lemma limsup_nodal_density_MRL {d : ℕ} (hd : 3 ≤ d)
    {Ω : Set (Space d)} (hOpen : IsOpen Ω) (hBounded : Bornology.IsBounded Ω) (hvol : volume Ω = 1)
    {h : ℕ → ℝ} (hhPos : ∀ n, 0 < h n) (hhLim : Tendsto h atTop (𝓝 0))
    {φ : ℕ → Field d} (hDirichlet : ∀ n, IsDirichletEigenfunction Ω (h n) (φ n))
    {μ : ProbabilityMeasure (Field d)} (hBerry : IsBerryLaw μ)
    (hLocal : Tendsto (fun n => localLaw Ω hvol (φ n) (h n)) atTop (𝓝 μ))
    {M : ℝ} (hM : 0 < M) (R : ℕ) {L : ℝ} (hL_gt : 2 * ((R : ℝ) + 1) < L) :
    limsup (fun n => ENNReal.ofReal (h n) ^ d * ((nodalDomains Ω (φ n)).encard : ℝ≥0∞)) atTop ≤
      ENNReal.ofReal (1 / M) +
      ENNReal.ofReal ((L / (L - 2 * ((R : ℝ) + 1))) ^ d) * expectedNodalDensity μ L +
      (ENNReal.ofReal (nodalVolConst d))⁻¹ * (μ : Measure (Field d)) (closedBadEvent ((R : ℝ) + 1) M) := by
  have hd1 : 1 ≤ d := by omega
  let X : ℕ → ℝ≥0∞ := fun n => ENNReal.ofReal (h n) ^ d * ((nodalDomains Ω (φ n)).encard : ℝ≥0∞)
  let R' : ℝ := (R : ℝ) + 1
  have hR'_pos : 0 < R' := by dsimp only [R']; positivity
  have hL_gt' : 2 * R' < L := hL_gt
  have hL_pos : 0 < L := by linarith
  have hLm2R_pos : 0 < L - 2 * R' := by linarith
  let Sfin : ∀ n, Finset (Set (Space d)) := fun n =>
    (finite_nodalDomains_of_dirichlet hd hOpen hBounded (hhPos n) (hDirichlet n)).toFinset
  let D_heavy : ℕ → Finset (Set (Space d)) := fun n =>
    (Sfin n).filter fun D => ENNReal.ofReal (M * h n ^ d) < volume D
  let D_small_int : ℕ → Finset (Set (Space d)) := fun n =>
    (Sfin n).filter fun D =>
      Metric.diam D ≤ 2 * R' * h n ∧ D ⊆ interiorLayer Ω ((4 * (L + 2) + L) * h n)
  let D_small_bdry : ℕ → Finset (Set (Space d)) := fun n =>
    (Sfin n).filter fun D =>
      Metric.diam D ≤ 2 * R' * h n ∧ ¬ (D ⊆ interiorLayer Ω ((4 * (L + 2) + L) * h n))
  let D_bad : ℕ → Finset (Set (Space d)) := fun n =>
    (Sfin n).filter fun D =>
      2 * R' * h n < Metric.diam D ∧ volume D ≤ ENNReal.ofReal (M * h n ^ d)
  let Xh : ℕ → ℝ≥0∞ := fun n => ENNReal.ofReal (h n) ^ d * ((D_heavy n).card : ℝ≥0∞)
  let Xsi : ℕ → ℝ≥0∞ := fun n => ENNReal.ofReal (h n) ^ d * ((D_small_int n).card : ℝ≥0∞)
  let Xsb : ℕ → ℝ≥0∞ := fun n => ENNReal.ofReal (h n) ^ d * ((D_small_bdry n).card : ℝ≥0∞)
  let Xb : ℕ → ℝ≥0∞ := fun n => ENNReal.ofReal (h n) ^ d * ((D_bad n).card : ℝ≥0∞)
  have hX_split : ∀ n, X n ≤ Xh n + Xsi n + Xsb n + Xb n := fun n => by
    have hfin := finite_nodalDomains_of_dirichlet hd hOpen hBounded (hhPos n) (hDirichlet n)
    have hsub : Sfin n ⊆ ((D_heavy n ∪ D_small_int n) ∪ D_small_bdry n) ∪ D_bad n := by
      intro D hD
      simp only [Finset.mem_union, D_heavy, D_small_int, D_small_bdry, D_bad, Finset.mem_filter]
      by_cases hv : ENNReal.ofReal (M * h n ^ d) < volume D
      · exact Or.inl (Or.inl (Or.inl ⟨hD, hv⟩))
      · by_cases hd' : Metric.diam D ≤ 2 * R' * h n
        · by_cases hin : D ⊆ interiorLayer Ω ((4 * (L + 2) + L) * h n)
          · exact Or.inl (Or.inl (Or.inr ⟨hD, hd', hin⟩))
          · exact Or.inl (Or.inr ⟨hD, hd', hin⟩)
        · exact Or.inr ⟨hD, not_le.1 hd', not_lt.1 hv⟩
    have hcard : (Sfin n).card ≤
        (D_heavy n).card + (D_small_int n).card + (D_small_bdry n).card + (D_bad n).card := by
      calc (Sfin n).card
          ≤ (((D_heavy n ∪ D_small_int n) ∪ D_small_bdry n) ∪ D_bad n).card := Finset.card_le_card hsub
        _ ≤ ((D_heavy n ∪ D_small_int n) ∪ D_small_bdry n).card + (D_bad n).card := Finset.card_union_le _ _
        _ ≤ (D_heavy n ∪ D_small_int n).card + (D_small_bdry n).card + (D_bad n).card :=
            Nat.add_le_add_right (Finset.card_union_le _ _) _
        _ ≤ (D_heavy n).card + (D_small_int n).card + (D_small_bdry n).card + (D_bad n).card :=
            Nat.add_le_add_right (Nat.add_le_add_right (Finset.card_union_le _ _) _) _
    dsimp only [X, Xh, Xsi, Xsb, Xb]
    rw [hfin.encard_eq_coe_toFinset_card]
    change ENNReal.ofReal (h n) ^ d * ((Sfin n).card : ℝ≥0∞) ≤ _
    calc ENNReal.ofReal (h n) ^ d * ((Sfin n).card : ℝ≥0∞)
        ≤ ENNReal.ofReal (h n) ^ d * (((D_heavy n).card + (D_small_int n).card +
            (D_small_bdry n).card + (D_bad n).card : ℕ) : ℝ≥0∞) :=
          mul_le_mul' le_rfl (by exact_mod_cast hcard)
      _ = ENNReal.ofReal (h n) ^ d * (D_heavy n).card + ENNReal.ofReal (h n) ^ d * (D_small_int n).card +
          ENNReal.ofReal (h n) ^ d * (D_small_bdry n).card + ENNReal.ofReal (h n) ^ d * (D_bad n).card := by
          push_cast; ring
  -- 1. Heavy domains bound.
  have hXh_limsup : limsup Xh atTop ≤ ENNReal.ofReal (1 / M) := by
    refine limsup_le_of_le (by isBoundedDefault) (Eventually.of_forall fun n => ?_)
    have hfin := finite_nodalDomains_of_dirichlet hd hOpen hBounded (hhPos n) (hDirichlet n)
    have hdisj : ((D_heavy n : Set (Set (Space d)))).PairwiseDisjoint id :=
      (nodalDomains_pairwiseDisjoint Ω (φ n)).subset fun D hD =>
        hfin.mem_toFinset.1 (Finset.mem_filter.1 hD).1
    have hmeas : ∀ D ∈ D_heavy n, MeasurableSet D := fun D hD =>
      (nodalDomain_props hOpen (hfin.mem_toFinset.1 (Finset.mem_filter.1 hD).1)).1.measurableSet
    have hsum_le : ∑ D ∈ D_heavy n, volume D ≤ 1 := by
      have hbi := measure_biUnion_finset (μ := (volume : Measure (Space d))) hdisj hmeas
      simp only [id_eq] at hbi
      rw [← hbi, ← hvol]
      exact measure_mono (iUnion₂_subset fun D hD =>
        (nodalDomain_props hOpen (hfin.mem_toFinset.1 (Finset.mem_filter.1 hD).1)).2.2.1)
    have hmul_le : ENNReal.ofReal M * Xh n ≤ 1 := by
      calc ENNReal.ofReal M * Xh n
          = ∑ _D ∈ D_heavy n, ENNReal.ofReal (M * h n ^ d) := by
            dsimp only [Xh]
            rw [Finset.sum_const, nsmul_eq_mul, ENNReal.ofReal_mul hM.le,
              ENNReal.ofReal_pow (hhPos n).le]; ring
        _ ≤ ∑ D ∈ D_heavy n, volume D := Finset.sum_le_sum fun D hD => (Finset.mem_filter.1 hD).2.le
        _ ≤ 1 := hsum_le
    rw [ENNReal.ofReal_div_of_pos hM, ENNReal.ofReal_one]
    exact (ENNReal.le_div_iff_mul_le (Or.inl (ENNReal.ofReal_pos.2 hM).ne')
      (Or.inl ENNReal.ofReal_ne_top)).2 (by rwa [mul_comm])
  -- 2. Interior small domains bound.
  have hXsi_limsup : limsup Xsi atTop ≤
      ENNReal.ofReal ((L / (L - 2 * R')) ^ d) * expectedNodalDensity μ L := by
    let Ωin : ℕ → Set (Space d) := fun n => interiorLayer Ω (4 * (L + 2) * h n)
    have h_ineq : ∀ n, volume (Metric.ball (0 : Space d) (L - 2 * R')) * Xsi n ≤
        ∫⁻ x in Ωin n, containedNodalCount L (localField Ω (φ n) (h n) x) := by
      intro n
      have hfin := finite_nodalDomains_of_dirichlet hd hOpen hBounded (hhPos n) (hDirichlet n)
      have hrep_ex : ∀ D : D_small_int n, ∃ y : Space d, y ∈ D.1 := fun D =>
        (nodalDomain_props hOpen (hfin.mem_toFinset.1 (Finset.mem_filter.1 D.2).1)).2.1.nonempty
      choose yD hyD using hrep_ex
      have hball_in : ∀ D : D_small_int n, Metric.ball (yD D) ((L - 2 * R') * h n) ⊆ Ωin n := by
        intro D x hxB
        have hy_in : yD D ∈ interiorLayer Ω ((4 * (L + 2) + L) * h n) :=
          (Finset.mem_filter.1 D.2).2.2 (hyD D)
        have hdist : dist x (yD D) < (L - 2 * R') * h n := hxB
        have hlip : Metric.infDist (yD D) Ωᶜ ≤ Metric.infDist x Ωᶜ + dist (yD D) x :=
          Metric.infDist_le_infDist_add_dist
        rw [dist_comm] at hlip
        have hinf_x : 4 * (L + 2) * h n < Metric.infDist x Ωᶜ := by
          have h1 := hy_in.2
          have h2 : (L - 2 * R') * h n < L * h n := by nlinarith [hhPos n]
          linarith
        have hxΩ : x ∈ Ω := by
          by_contra hnot
          have h0 : Metric.infDist x Ωᶜ = 0 := Metric.infDist_zero_of_mem hnot
          have hpos : 0 < 4 * (L + 2) * h n := by positivity [hhPos n]
          linarith
        exact ⟨hxΩ, hinf_x⟩
      have hpt : ∀ x ∈ Ωin n, ∑ D : D_small_int n,
          (Metric.ball (yD D) ((L - 2 * R') * h n)).indicator (1 : Space d → ℝ≥0∞) x ≤
          containedNodalCount L (localField Ω (φ n) (h n) x) := by
        intro x hx
        rw [containedNodalCount_localField_eq hOpen (hhPos n) hL_pos hx]
        let Tx : Finset (D_small_int n) := Finset.univ.filter fun D => x ∈ Metric.ball (yD D) ((L - 2 * R') * h n)
        have hsum_eq : ∑ D : D_small_int n,
            (Metric.ball (yD D) ((L - 2 * R') * h n)).indicator (1 : Space d → ℝ≥0∞) x = (Tx.card : ℝ≥0∞) := by
          rw [← Finset.sum_filter_add_sum_filter_not Finset.univ (fun D : D_small_int n =>
            x ∈ Metric.ball (yD D) ((L - 2 * R') * h n))]
          have h2 : ∑ D ∈ Finset.univ.filter (fun D : D_small_int n =>
              ¬ (x ∈ Metric.ball (yD D) ((L - 2 * R') * h n))),
              (Metric.ball (yD D) ((L - 2 * R') * h n)).indicator (1 : Space d → ℝ≥0∞) x = 0 :=
            Finset.sum_eq_zero fun D hD => Set.indicator_of_notMem (Finset.mem_filter.1 hD).2 _
          rw [h2, add_zero]
          calc ∑ D ∈ Tx, (Metric.ball (yD D) ((L - 2 * R') * h n)).indicator (1 : Space d → ℝ≥0∞) x
              = ∑ _D ∈ Tx, (1 : ℝ≥0∞) := Finset.sum_congr rfl fun D hD => by
                  rw [Set.indicator_of_mem (Finset.mem_filter.1 hD).2, Pi.one_apply]
            _ = (Tx.card : ℝ≥0∞) := by simp
        rw [hsum_eq]
        have hsub_dom : (Tx.image (fun D : D_small_int n => D.1) : Set (Set (Space d))) ⊆
            {D ∈ nodalDomains Ω (φ n) | D ⊆ Metric.ball x (L * h n)} := by
          rintro D hD
          obtain ⟨D', hD'Tx, rfl⟩ := Finset.mem_image.1 (Finset.mem_coe.1 hD)
          have hD'_mem : D'.1 ∈ nodalDomains Ω (φ n) :=
            hfin.mem_toFinset.1 (Finset.mem_filter.1 D'.2).1
          have hD'_diam : Metric.diam D'.1 ≤ 2 * R' * h n := (Finset.mem_filter.1 D'.2).2.1
          have hD'_bdd : Bornology.IsBounded D'.1 :=
            hBounded.subset (nodalDomain_props hOpen hD'_mem).2.2.1
          refine ⟨hD'_mem, fun w hw => ?_⟩
          have h1 : dist w (yD D') ≤ 2 * R' * h n :=
            (Metric.dist_le_diam_of_mem hD'_bdd hw (hyD D')).trans hD'_diam
          have h2 : dist (yD D') x < (L - 2 * R') * h n := by
            rw [dist_comm]; exact (Finset.mem_filter.1 hD'Tx).2
          rw [Metric.mem_ball]
          calc dist w x ≤ dist w (yD D') + dist (yD D') x := dist_triangle _ _ _
            _ < L * h n := by linarith
        have hinj : (Tx : Set (D_small_int n)).InjOn (fun D : D_small_int n => D.1) :=
          fun _ _ _ _ hEq => Subtype.ext hEq
        have henc : (Tx.card : ℕ∞) ≤ {D ∈ nodalDomains Ω (φ n) | D ⊆ Metric.ball x (L * h n)}.encard := by
          calc (Tx.card : ℕ∞)
              = ((Tx.image (fun D : D_small_int n => D.1)).card : ℕ∞) := by
                rw [Finset.card_image_of_injOn hinj]
            _ = (Tx.image (fun D : D_small_int n => D.1) : Set (Set (Space d))).encard :=
                (Set.encard_coe_eq_coe_finsetCard _).symm
            _ ≤ {D ∈ nodalDomains Ω (φ n) | D ⊆ Metric.ball x (L * h n)}.encard :=
                Set.encard_le_encard hsub_dom
        exact_mod_cast henc
      calc volume (Metric.ball (0 : Space d) (L - 2 * R')) * Xsi n
          = ∑ _D : D_small_int n,
              (ENNReal.ofReal (h n) ^ d * volume (Metric.ball (0 : Space d) (L - 2 * R'))) := by
            dsimp only [Xsi]; rw [Finset.sum_const, Finset.card_univ, Fintype.card_coe, nsmul_eq_mul]; ring
        _ = ∑ D : D_small_int n, volume (Metric.ball (yD D) ((L - 2 * R') * h n)) :=
            Finset.sum_congr rfl fun D _ => (volume_ball_mul hd1 (yD D) hLm2R_pos.le (hhPos n).le).symm
        _ = ∑ D : D_small_int n, ∫⁻ x in Ωin n,
              (Metric.ball (yD D) ((L - 2 * R') * h n)).indicator (1 : Space d → ℝ≥0∞) x := by
            refine Finset.sum_congr rfl fun D _ => ?_
            rw [lintegral_indicator_one measurableSet_ball, Measure.restrict_apply measurableSet_ball,
              inter_eq_left.2 (hball_in D)]
        _ = ∫⁻ x in Ωin n, ∑ D : D_small_int n,
              (Metric.ball (yD D) ((L - 2 * R') * h n)).indicator (1 : Space d → ℝ≥0∞) x :=
            (lintegral_finsetSum _ fun _ _ => measurable_const.indicator measurableSet_ball).symm
        _ ≤ ∫⁻ x in Ωin n, containedNodalCount L (localField Ω (φ n) (h n) x) :=
            setLIntegral_mono' (isOpen_interiorLayer hOpen _).measurableSet hpt
    have htend := tendsto_lintegral_containedNodalCount_interiorLayer hd hOpen hBounded hvol
      hhPos hhLim hDirichlet hBerry hLocal hL_pos
    let c1 := volume (Metric.ball (0 : Space d) (L - 2 * R'))
    have hc1_pos : c1 ≠ 0 := (Metric.measure_ball_pos volume 0 hLm2R_pos).ne'
    have hc1_top : c1 ≠ ⊤ := measure_ball_lt_top.ne
    have hmul_lim : c1 * limsup Xsi atTop ≤ ∫⁻ F, containedNodalCount L F ∂(μ : Measure (Field d)) := by
      have h1 : limsup (fun n => c1 * Xsi n) atTop ≤ ∫⁻ F, containedNodalCount L F ∂(μ : Measure (Field d)) := by
        rw [← htend.limsup_eq]
        exact limsup_le_limsup (Eventually.of_forall h_ineq)
      have h2 : limsup Xsi atTop ≤ c1⁻¹ * limsup (fun n => c1 * Xsi n) atTop := by
        calc limsup Xsi atTop
            = limsup (fun n => c1⁻¹ * (c1 * Xsi n)) atTop := by
              congr 1; ext n; rw [← mul_assoc, ENNReal.inv_mul_cancel hc1_pos hc1_top, one_mul]
          _ ≤ c1⁻¹ * limsup (fun n => c1 * Xsi n) atTop :=
              ennreal_limsup_const_mul_le (ENNReal.inv_ne_top.2 hc1_pos)
      calc c1 * limsup Xsi atTop
          ≤ c1 * (c1⁻¹ * limsup (fun n => c1 * Xsi n) atTop) := mul_le_mul' le_rfl h2
        _ = limsup (fun n => c1 * Xsi n) atTop := by
            rw [← mul_assoc, ENNReal.mul_inv_cancel hc1_pos hc1_top, one_mul]
        _ ≤ ∫⁻ F, containedNodalCount L F ∂(μ : Measure (Field d)) := h1
    have hratio : volume (Metric.ball (0 : Space d) L) / c1 =
        ENNReal.ofReal ((L / (L - 2 * R')) ^ d) := by
      dsimp only [c1]
      rw [volume_ball_scale hd1 0 hL_pos.le, volume_ball_scale hd1 0 hLm2R_pos.le,
        ENNReal.mul_div_mul_right _ _ (Metric.measure_ball_pos volume 0 one_pos).ne' measure_ball_lt_top.ne,
        ← ENNReal.ofReal_div_of_pos (pow_pos hLm2R_pos d), ← div_pow]
    have hdiv : limsup Xsi atTop ≤
        (∫⁻ F, containedNodalCount L F ∂(μ : Measure (Field d))) / c1 :=
      (ENNReal.le_div_iff_mul_le (Or.inl hc1_pos) (Or.inl hc1_top)).2 (by rwa [mul_comm])
    refine hdiv.trans_eq ?_
    have hBL_pos : volume (Metric.ball (0 : Space d) L) ≠ 0 := (Metric.measure_ball_pos volume 0 hL_pos).ne'
    have hBL_top : volume (Metric.ball (0 : Space d) L) ≠ ⊤ := measure_ball_lt_top.ne
    rw [expectedNodalDensity, ← hratio, div_eq_mul_inv, div_eq_mul_inv, div_eq_mul_inv]
    calc (∫⁻ F, containedNodalCount L F ∂(μ : Measure (Field d))) * c1⁻¹
        = (∫⁻ F, containedNodalCount L F ∂(μ : Measure (Field d))) *
            (volume (Metric.ball (0 : Space d) L) * (volume (Metric.ball (0 : Space d) L))⁻¹) * c1⁻¹ := by
          rw [ENNReal.mul_inv_cancel hBL_pos hBL_top, mul_one]
      _ = volume (Metric.ball (0 : Space d) L) * c1⁻¹ *
            ((∫⁻ F, containedNodalCount L F ∂(μ : Measure (Field d))) *
              (volume (Metric.ball (0 : Space d) L))⁻¹) := by ring
  -- 3. Boundary-layer small domains bound.
  have hXsb_limsup : limsup Xsb atTop ≤ 0 := by
    let C_bdry : ℝ := 4 * (L + 2) + L + 2 * R'
    have hC_pos : 0 ≤ C_bdry := by dsimp only [C_bdry]; positivity
    have h_ineq : ∀ n, Xsb n ≤ (ENNReal.ofReal (nodalVolConst d))⁻¹ *
        volume (Ω \ interiorLayer Ω (C_bdry * h n)) := fun n => by
      have hfin := finite_nodalDomains_of_dirichlet hd hOpen hBounded (hhPos n) (hDirichlet n)
      have hdisj : ((D_small_bdry n : Set (Set (Space d)))).PairwiseDisjoint id :=
        (nodalDomains_pairwiseDisjoint Ω (φ n)).subset fun D hD =>
          hfin.mem_toFinset.1 (Finset.mem_filter.1 hD).1
      have hmeas : ∀ D ∈ D_small_bdry n, MeasurableSet D := fun D hD =>
        (nodalDomain_props hOpen (hfin.mem_toFinset.1 (Finset.mem_filter.1 hD).1)).1.measurableSet
      have hsub_bdry : ∀ D ∈ D_small_bdry n, D ⊆ Ω \ interiorLayer Ω (C_bdry * h n) := by
        intro D hD y hyD
        have hD_mem := hfin.mem_toFinset.1 (Finset.mem_filter.1 hD).1
        have hD_subΩ := (nodalDomain_props hOpen hD_mem).2.2.1
        have hD_diam : Metric.diam D ≤ 2 * R' * h n := (Finset.mem_filter.1 hD).2.1
        have hnot_in := (Finset.mem_filter.1 hD).2.2
        obtain ⟨y₀, hy₀D, hy₀_not⟩ := Set.not_subset.1 hnot_in
        have hinf_y₀ : Metric.infDist y₀ Ωᶜ ≤ (4 * (L + 2) + L) * h n := by
          by_contra hgt; exact hy₀_not ⟨hD_subΩ hy₀D, not_le.1 hgt⟩
        have hdist : dist y y₀ ≤ 2 * R' * h n :=
          (Metric.dist_le_diam_of_mem (hBounded.subset hD_subΩ) hyD hy₀D).trans hD_diam
        have hlip : Metric.infDist y Ωᶜ ≤ Metric.infDist y₀ Ωᶜ + dist y y₀ :=
          Metric.infDist_le_infDist_add_dist
        refine ⟨hD_subΩ hyD, fun hin => ?_⟩
        have hgt := hin.2
        dsimp only [C_bdry] at hgt
        linarith
      have hmul : ENNReal.ofReal (nodalVolConst d) * Xsb n ≤
          volume (Ω \ interiorLayer Ω (C_bdry * h n)) := by
        calc ENNReal.ofReal (nodalVolConst d) * Xsb n
            = ∑ _D ∈ D_small_bdry n, ENNReal.ofReal (nodalVolConst d * h n ^ d) := by
              dsimp only [Xsb]
              rw [Finset.sum_const, nsmul_eq_mul, ENNReal.ofReal_mul nodalVolConst_pos.le,
                ENNReal.ofReal_pow (hhPos n).le]; ring
          _ ≤ ∑ D ∈ D_small_bdry n, volume D := Finset.sum_le_sum fun D hD =>
              volume_nodalDomain_ge_of_dirichlet hd hOpen hBounded (hhPos n) (hDirichlet n)
                (hfin.mem_toFinset.1 (Finset.mem_filter.1 hD).1)
          _ = volume (⋃ D ∈ D_small_bdry n, D) := by
              have hbi := measure_biUnion_finset (μ := (volume : Measure (Space d))) hdisj hmeas
              simpa only [id_eq] using hbi.symm
          _ ≤ volume (Ω \ interiorLayer Ω (C_bdry * h n)) :=
              measure_mono (iUnion₂_subset hsub_bdry)
      have hc0 : ENNReal.ofReal (nodalVolConst d) ≠ 0 := (ENNReal.ofReal_pos.2 nodalVolConst_pos).ne'
      calc Xsb n = (ENNReal.ofReal (nodalVolConst d))⁻¹ * (ENNReal.ofReal (nodalVolConst d) * Xsb n) := by
            rw [← mul_assoc, ENNReal.inv_mul_cancel hc0 ENNReal.ofReal_ne_top, one_mul]
        _ ≤ (ENNReal.ofReal (nodalVolConst d))⁻¹ * volume (Ω \ interiorLayer Ω (C_bdry * h n)) :=
            mul_le_mul' le_rfl hmul
    have hzero : Tendsto (fun n => (ENNReal.ofReal (nodalVolConst d))⁻¹ *
        volume (Ω \ interiorLayer Ω (C_bdry * h n))) atTop (𝓝 0) := by
      have ht := volume_sdiff_interiorLayer_tendsto_zero hd1 hOpen hBounded hvol hhLim hC_pos
      simpa using ENNReal.Tendsto.const_mul ht
        (Or.inr (ENNReal.inv_ne_top.2 (ENNReal.ofReal_pos.2 nodalVolConst_pos).ne'))
    rw [← hzero.limsup_eq]
    exact limsup_le_limsup (Eventually.of_forall h_ineq)
  -- 4. Bad domains bound.
  have hXb_limsup : limsup Xb atTop ≤
      (ENNReal.ofReal (nodalVolConst d))⁻¹ * (μ : Measure (Field d)) (closedBadEvent R' M) := by
    let ΩinR : ℕ → Set (Space d) := fun n => interiorLayer Ω (4 * (R' + 2) * h n)
    have h_ineq : ∀ n, Xb n ≤ (ENNReal.ofReal (nodalVolConst d))⁻¹ *
        (volume (Ω \ ΩinR n) +
          (localLaw Ω hvol (φ n) (h n) : Measure (Field d)) (closedBadEvent R' M)) := fun n => by
      have hfin := finite_nodalDomains_of_dirichlet hd hOpen hBounded (hhPos n) (hDirichlet n)
      have hdisj : ((D_bad n : Set (Set (Space d)))).PairwiseDisjoint id :=
        (nodalDomains_pairwiseDisjoint Ω (φ n)).subset fun D hD =>
          hfin.mem_toFinset.1 (Finset.mem_filter.1 hD).1
      have hmeas : ∀ D ∈ D_bad n, MeasurableSet D := fun D hD =>
        (nodalDomain_props hOpen (hfin.mem_toFinset.1 (Finset.mem_filter.1 hD).1)).1.measurableSet
      have hsub_u : (⋃ D ∈ D_bad n, D) ⊆
          (Ω \ ΩinR n) ∪ (localField Ω (φ n) (h n) ⁻¹' closedBadEvent R' M ∩ Ω) := by
        intro x hx
        obtain ⟨D, hD, hxD⟩ := Set.mem_iUnion₂.1 hx
        have hD_mem := hfin.mem_toFinset.1 (Finset.mem_filter.1 hD).1
        have hxΩ : x ∈ Ω := (nodalDomain_props hOpen hD_mem).2.2.1 hxD
        by_cases hxin : x ∈ ΩinR n
        · right
          refine ⟨localField_mem_closedBadEvent_of_bad_domain hd hOpen (hhPos n) hR'_pos hM
            (hDirichlet n) hD_mem (Finset.mem_filter.1 hD).2.1 (Finset.mem_filter.1 hD).2.2 hxD hxin, hxΩ⟩
        · exact Or.inl ⟨hxΩ, hxin⟩
      have hmul : ENNReal.ofReal (nodalVolConst d) * Xb n ≤
          volume (Ω \ ΩinR n) +
            (localLaw Ω hvol (φ n) (h n) : Measure (Field d)) (closedBadEvent R' M) := by
        calc ENNReal.ofReal (nodalVolConst d) * Xb n
            = ∑ _D ∈ D_bad n, ENNReal.ofReal (nodalVolConst d * h n ^ d) := by
              dsimp only [Xb]
              rw [Finset.sum_const, nsmul_eq_mul, ENNReal.ofReal_mul nodalVolConst_pos.le,
                ENNReal.ofReal_pow (hhPos n).le]; ring
          _ ≤ ∑ D ∈ D_bad n, volume D := Finset.sum_le_sum fun D hD =>
              volume_nodalDomain_ge_of_dirichlet hd hOpen hBounded (hhPos n) (hDirichlet n)
                (hfin.mem_toFinset.1 (Finset.mem_filter.1 hD).1)
          _ = volume (⋃ D ∈ D_bad n, D) := by
              have hbi := measure_biUnion_finset (μ := (volume : Measure (Space d))) hdisj hmeas
              simpa only [id_eq] using hbi.symm
          _ ≤ volume (Ω \ ΩinR n) +
              volume (localField Ω (φ n) (h n) ⁻¹' closedBadEvent R' M ∩ Ω) :=
              (measure_mono hsub_u).trans (measure_union_le _ _)
          _ = volume (Ω \ ΩinR n) +
              (localLaw Ω hvol (φ n) (h n) : Measure (Field d)) (closedBadEvent R' M) := by
              congr 1
              rw [localLaw, ProbabilityMeasure.coe_mk,
                Measure.map_apply (measurable_localField Ω (φ n) (h n))
                  (isClosed_closedBadEvent R' M).measurableSet,
                Measure.restrict_apply ((isClosed_closedBadEvent R' M).measurableSet.preimage
                  (measurable_localField Ω (φ n) (h n)))]
      have hc0 : ENNReal.ofReal (nodalVolConst d) ≠ 0 := (ENNReal.ofReal_pos.2 nodalVolConst_pos).ne'
      calc Xb n = (ENNReal.ofReal (nodalVolConst d))⁻¹ * (ENNReal.ofReal (nodalVolConst d) * Xb n) := by
            rw [← mul_assoc, ENNReal.inv_mul_cancel hc0 ENNReal.ofReal_ne_top, one_mul]
        _ ≤ (ENNReal.ofReal (nodalVolConst d))⁻¹ * _ := mul_le_mul' le_rfl hmul
    have hbdryR : Tendsto (fun n => volume (Ω \ ΩinR n)) atTop (𝓝 0) :=
      volume_sdiff_interiorLayer_tendsto_zero hd1 hOpen hBounded hvol hhLim (by positivity)
    have hPort : limsup (fun n => (localLaw Ω hvol (φ n) (h n) : Measure (Field d))
        (closedBadEvent R' M)) atTop ≤ (μ : Measure (Field d)) (closedBadEvent R' M) :=
      ProbabilityMeasure.limsup_measure_closed_le_of_tendsto hLocal (isClosed_closedBadEvent R' M)
    calc limsup Xb atTop
        ≤ limsup (fun n => (ENNReal.ofReal (nodalVolConst d))⁻¹ *
            (volume (Ω \ ΩinR n) +
              (localLaw Ω hvol (φ n) (h n) : Measure (Field d)) (closedBadEvent R' M))) atTop :=
          limsup_le_limsup (Eventually.of_forall h_ineq)
      _ ≤ (ENNReal.ofReal (nodalVolConst d))⁻¹ *
          limsup (fun n => volume (Ω \ ΩinR n) +
            (localLaw Ω hvol (φ n) (h n) : Measure (Field d)) (closedBadEvent R' M)) atTop :=
          ennreal_limsup_const_mul_le (ENNReal.inv_ne_top.2 (ENNReal.ofReal_pos.2 nodalVolConst_pos).ne')
      _ ≤ (ENNReal.ofReal (nodalVolConst d))⁻¹ *
          (limsup (fun n => volume (Ω \ ΩinR n)) atTop +
            limsup (fun n => (localLaw Ω hvol (φ n) (h n) : Measure (Field d)) (closedBadEvent R' M)) atTop) :=
          mul_le_mul' le_rfl ennreal_limsup_add_le
      _ ≤ (ENNReal.ofReal (nodalVolConst d))⁻¹ * (0 + (μ : Measure (Field d)) (closedBadEvent R' M)) := by
          rw [hbdryR.limsup_eq]; exact mul_le_mul' le_rfl (add_le_add le_rfl hPort)
      _ = (ENNReal.ofReal (nodalVolConst d))⁻¹ * (μ : Measure (Field d)) (closedBadEvent R' M) := by
          rw [zero_add]
  -- Combine all 4 bounds!
  calc limsup X atTop
      ≤ limsup (fun n => Xh n + Xsi n + Xsb n + Xb n) atTop :=
        limsup_le_limsup (Eventually.of_forall hX_split)
    _ ≤ limsup (fun n => Xh n + Xsi n + Xsb n) atTop + limsup Xb atTop := ennreal_limsup_add_le
    _ ≤ (limsup (fun n => Xh n + Xsi n) atTop + limsup Xsb atTop) + limsup Xb atTop :=
        add_le_add ennreal_limsup_add_le le_rfl
    _ ≤ ((limsup Xh atTop + limsup Xsi atTop) + limsup Xsb atTop) + limsup Xb atTop :=
        add_le_add (add_le_add ennreal_limsup_add_le le_rfl) le_rfl
    _ ≤ ((ENNReal.ofReal (1 / M) + ENNReal.ofReal ((L / (L - 2 * R')) ^ d) * expectedNodalDensity μ L) + 0) +
          (ENNReal.ofReal (nodalVolConst d))⁻¹ * (μ : Measure (Field d)) (closedBadEvent R' M) :=
        add_le_add (add_le_add (add_le_add hXh_limsup hXsi_limsup) hXsb_limsup) hXb_limsup
    _ = ENNReal.ofReal (1 / M) + ENNReal.ofReal ((L / (L - 2 * R')) ^ d) * expectedNodalDensity μ L +
          (ENNReal.ofReal (nodalVolConst d))⁻¹ * (μ : Measure (Field d)) (closedBadEvent R' M) := by
        rw [add_zero]

/-- **Main Theorem (Nazarov–Sodin Nodal Density from Berry Local Limits, `d ≥ 3`)**. -/
theorem nodal_density_of_berry_local_limit_proved {d : ℕ} (hd : 3 ≤ d)
    (Ω : Set (Space d)) (hOpen : IsOpen Ω) (hBounded : Bornology.IsBounded Ω)
    (_hSmooth : HasSmoothBoundary Ω) (hvol : volume Ω = 1)
    (h : ℕ → ℝ) (hhPos : ∀ n, 0 < h n) (hhLim : Tendsto h atTop (𝓝 0))
    (φ : ℕ → Field d) (hDirichlet : ∀ n, IsDirichletEigenfunction Ω (h n) (φ n))
    (_hOrthonormal : ∀ n m : ℕ, (∫ x in Ω, φ n x * φ m x) = if n = m then 1 else 0)
    (μ : ProbabilityMeasure (Field d)) (hBerry : IsBerryLaw μ)
    (hLocal : Tendsto (fun n => localLaw Ω hvol (φ n) (h n)) atTop (𝓝 μ))
    (cNS : ℝ≥0) (hNS : Tendsto (expectedNodalDensity μ) atTop (𝓝 (cNS : ℝ≥0∞))) :
    Tendsto (fun n => ENNReal.ofReal (h n) ^ d * ((nodalDomains Ω (φ n)).encard : ℝ≥0∞))
      atTop (𝓝 (cNS : ℝ≥0∞)) := by
  let X : ℕ → ℝ≥0∞ := fun n => ENNReal.ofReal (h n) ^ d * ((nodalDomains Ω (φ n)).encard : ℝ≥0∞)
  have h_liminf_ge : (cNS : ℝ≥0∞) ≤ liminf X atTop :=
    liminf_nodal_density_ge hd hOpen hBounded hvol hhPos hhLim hDirichlet hBerry hLocal hNS
  have h_limsup_le : limsup X atTop ≤ (cNS : ℝ≥0∞) := by
    -- Send `L → ∞` for fixed `M > 0`, `R : ℕ`.
    have h_step_MR : ∀ (M : ℝ), 0 < M → ∀ (R : ℕ),
        limsup X atTop ≤ ENNReal.ofReal (1 / M) + (cNS : ℝ≥0∞) +
          (ENNReal.ofReal (nodalVolConst d))⁻¹ * (μ : Measure (Field d)) (closedBadEvent ((R : ℝ) + 1) M) := by
      intro M hM R
      let R' : ℝ := (R : ℝ) + 1
      have hratio_real : Tendsto (fun L : ℝ => L / (L - 2 * R')) atTop (𝓝 1) := by
        have h1 : Tendsto (fun L : ℝ => 1 - 2 * R' / L) atTop (𝓝 (1 - 0)) :=
          tendsto_const_nhds.sub (tendsto_const_nhds.div_atTop tendsto_id)
        rw [sub_zero] at h1
        have h2 : Tendsto (fun L : ℝ => 1 / (1 - 2 * R' / L)) atTop (𝓝 (1 / 1)) :=
          tendsto_const_nhds.div h1 one_ne_zero
        rw [div_one] at h2
        refine h2.congr' ?_
        filter_upwards [eventually_gt_atTop (2 * R')] with L hL
        have hL0 : L ≠ 0 := by dsimp only [R'] at hL; linarith
        have hsub0 : L - 2 * R' ≠ 0 := by linarith
        field_simp [hL0, hsub0]
      have hratio_enn : Tendsto (fun L : ℝ => ENNReal.ofReal ((L / (L - 2 * R')) ^ d)) atTop (𝓝 1) := by
        rw [← ENNReal.ofReal_one]
        exact ENNReal.continuous_ofReal.continuousAt.tendsto.comp
          (by simpa using hratio_real.pow d)
      have hprod : Tendsto (fun L : ℝ =>
          ENNReal.ofReal ((L / (L - 2 * R')) ^ d) * expectedNodalDensity μ L) atTop (𝓝 (cNS : ℝ≥0∞)) := by
        simpa [one_mul] using ENNReal.Tendsto.mul hratio_enn (Or.inr ENNReal.coe_ne_top) hNS
          (Or.inr ENNReal.one_ne_top)
      have hrhs : Tendsto (fun L : ℝ =>
          ENNReal.ofReal (1 / M) + ENNReal.ofReal ((L / (L - 2 * R')) ^ d) * expectedNodalDensity μ L +
          (ENNReal.ofReal (nodalVolConst d))⁻¹ * (μ : Measure (Field d)) (closedBadEvent R' M))
          atTop (𝓝 (ENNReal.ofReal (1 / M) + (cNS : ℝ≥0∞) +
            (ENNReal.ofReal (nodalVolConst d))⁻¹ * (μ : Measure (Field d)) (closedBadEvent R' M))) :=
        (tendsto_const_nhds.add hprod).add tendsto_const_nhds
      exact ge_of_tendsto hrhs (by
        filter_upwards [eventually_gt_atTop (2 * R')] with L hL
        exact limsup_nodal_density_MRL hd hOpen hBounded hvol hhPos hhLim hDirichlet hBerry hLocal hM R hL)
    -- Send `R → ∞` for fixed `M > 0` (using Step 4!).
    have h_step_M : ∀ (M : ℝ), 0 < M → limsup X atTop ≤ ENNReal.ofReal (1 / M) + (cNS : ℝ≥0∞) := by
      intro M hM
      have hbad0 : Tendsto (fun R : ℕ =>
          (ENNReal.ofReal (nodalVolConst d))⁻¹ * (μ : Measure (Field d)) (closedBadEvent ((R : ℝ) + 1) M))
          atTop (𝓝 0) := by
        simpa using ENNReal.Tendsto.const_mul (tendsto_berry_closedBadEvent_zero hd hBerry M)
          (Or.inr (ENNReal.inv_ne_top.2 (ENNReal.ofReal_pos.2 nodalVolConst_pos).ne'))
      have hrhs : Tendsto (fun R : ℕ => ENNReal.ofReal (1 / M) + (cNS : ℝ≥0∞) +
          (ENNReal.ofReal (nodalVolConst d))⁻¹ * (μ : Measure (Field d)) (closedBadEvent ((R : ℝ) + 1) M))
          atTop (𝓝 (ENNReal.ofReal (1 / M) + (cNS : ℝ≥0∞))) := by
        simpa using tendsto_const_nhds.add hbad0
      exact ge_of_tendsto' hrhs (h_step_MR M hM)
    -- Send `M = k + 1 → ∞`.
    have hM_tend : Tendsto (fun k : ℕ => ENNReal.ofReal (1 / ((k : ℝ) + 1)) + (cNS : ℝ≥0∞))
        atTop (𝓝 (cNS : ℝ≥0∞)) := by
      have h1 : Tendsto (fun k : ℕ => ENNReal.ofReal (1 / ((k : ℝ) + 1))) atTop (𝓝 0) := by
        rw [← ENNReal.ofReal_zero]
        exact ENNReal.continuous_ofReal.continuousAt.tendsto.comp tendsto_one_div_add_atTop_nhds_zero_nat
      simpa using h1.add tendsto_const_nhds
    exact ge_of_tendsto' hM_tend fun k => h_step_M ((k : ℝ) + 1) (by positivity)
  exact tendsto_of_le_liminf_of_limsup_le h_liminf_ge h_limsup_le


end MainAssembly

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
      atTop (𝓝 (cNS : ℝ≥0∞)) :=
  BerryNodalCounts.nodal_density_of_berry_local_limit_proved hd Ω hOpen hBounded hSmooth hvol h hhPos hhLim φ hDirichlet hOrthonormal μ hBerry hLocal cNS hNS
