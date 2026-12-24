import Mathlib

/-!
# YM-A7 · Gap from a dense set of time correlations (bounded-operator version)

Physics Commons, Yang–Mills roadmap, node YM-A7
(https://openrsi.foundation/openrsi-physics/#yang-mills).

Informal statement (roadmap). Let `H ≥ 0` with `ker H = ℂΩ`, and let `D ⊂ Ω^⊥` be dense. For a
common exponent `m > 0`, prove that `σ(H|_{Ω^⊥}) ⊂ [m, ∞)` if and only if every `ψ ∈ D` has some
`C_ψ < ∞` with `⟨ψ, e^{-tH} ψ⟩ ≤ C_ψ e^{-mt}` for all sufficiently large `t`.

Formal model used here.
* `H` is a **bounded** positive operator `A : 𝓗 →L[ℂ] 𝓗` on a complex Hilbert space. (The
  unbounded case needs a functional calculus for unbounded self-adjoint operators, which this
  formalization does not assume; the bounded case is the statement for every bounded Hamiltonian,
  e.g. a transfer-matrix logarithm on a finite box.)
* `e^{-tA}` is the operator exponential `NormedSpace.exp ((-t : ℂ) • A)`.
* Since `Ω^⊥` is invariant under the self-adjoint `A`, the spectral condition
  `σ(A|_{Ω^⊥}) ⊂ [m, ∞)` is stated in its equivalent quadratic-form version
  `∀ ψ ∈ Ω^⊥, m ‖ψ‖² ≤ Re ⟨A ψ, ψ⟩`.

Target: `gap_iff_dense_decay`.
-/

open Filter Topology

namespace YMA7

variable {𝓗 : Type*} [NormedAddCommGroup 𝓗] [InnerProductSpace ℂ 𝓗] [CompleteSpace 𝓗]

local notation "⟪" x ", " y "⟫" => @inner ℂ _ _ x y

/-- The vacuum complement `Ω^⊥`. -/
noncomputable abbrev vacuumComplement (Ω : 𝓗) : Submodule ℂ 𝓗 := (ℂ ∙ Ω)ᗮ

/-- The decay condition on `D`: every `ψ ∈ D` has `⟨ψ, e^{-tA} ψ⟩ ≤ C_ψ e^{-mt}` for large `t`. -/
def DenseDecay (A : 𝓗 →L[ℂ] 𝓗) (D : Set 𝓗) (m : ℝ) : Prop :=
  ∀ ψ ∈ D, ∃ C : ℝ, ∀ᶠ t : ℝ in atTop,
    (⟪ψ, NormedSpace.exp ((-(t : ℂ)) • A) ψ⟫).re ≤ C * Real.exp (-m * t)

private lemma map_exp_of_intertwine {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℂ E]
    [CompleteSpace E] (A : 𝓗 →L[ℂ] 𝓗) (B : E →L[ℂ] E) (ι : E →L[ℂ] 𝓗)
    (hAB : ∀ v : E, ι (B v) = A (ι v)) (z : ℂ) (ψ : E) :
    ι (NormedSpace.exp (z • B) ψ) = NormedSpace.exp (z • A) (ι ψ) := by
  have hpow : ∀ n : ℕ, ∀ v : E, ι (((z • B) ^ n) v) = ((z • A) ^ n) (ι v) := by
    intro n
    induction n with
    | zero => intro v; simp
    | succ n ih =>
      intro v
      rw [pow_succ, pow_succ, mul_apply_eq_comp, mul_apply_eq_comp, ih]
      simp [hAB]
  let fB : (E →L[ℂ] E) →L[ℂ] 𝓗 := ι.comp (ContinuousLinearMap.apply ℂ E ψ)
  let fA : (𝓗 →L[ℂ] 𝓗) →L[ℂ] 𝓗 := ContinuousLinearMap.apply ℂ 𝓗 (ι ψ)
  have hsumB := (NormedSpace.exp_series_hasSum_exp' (𝕂 := ℂ) (z • B)).map fB fB.continuous
  have hsumA := (NormedSpace.exp_series_hasSum_exp' (𝕂 := ℂ) (z • A)).map fA fA.continuous
  have heq : (fB ∘ fun n : ℕ => (n.factorial⁻¹ : ℂ) • (z • B) ^ n) =
      (fA ∘ fun n : ℕ => (n.factorial⁻¹ : ℂ) • (z • A) ^ n) := by
    funext n
    change ι (((n.factorial⁻¹ : ℂ) • (z • B) ^ n) ψ) = (((n.factorial⁻¹ : ℂ) • (z • A) ^ n) (ι ψ))
    simp only [smul_apply, map_smul, hpow n ψ]
  rw [heq] at hsumB
  exact hsumB.unique hsumA

private lemma exp_neg_smul_eq_cfc {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℂ E]
    [CompleteSpace E] (B : E →L[ℂ] E) (hB : IsSelfAdjoint B) (t : ℝ) :
    NormedSpace.exp ((-(t : ℂ)) • B) = cfc (fun x : ℝ => Real.exp (-t * x)) B := by
  have hsmul : (-(t : ℂ)) • B = (-t : ℝ) • B := by
    ext v
    simp
  rw [hsmul]
  have hsa : IsSelfAdjoint ((-t : ℝ) • B) := by
    rw [IsSelfAdjoint, star_smul, star_trivial, hB.star_eq]
  rw [← CFC.real_exp_eq_normedSpace_exp hsa]
  rw [cfc_comp_const_mul (-t) Real.exp B (hf := Real.continuous_exp.continuousOn) (ha := hB)]

private lemma algebraMap_le_iff_quadratic {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℂ E]
    [CompleteSpace E] (B : E →L[ℂ] E) (hB : IsSelfAdjoint B) (m : ℝ) :
    algebraMap ℝ (E →L[ℂ] E) m ≤ B ↔ ∀ ψ : E, m * ‖ψ‖ ^ 2 ≤ (⟪B ψ, ψ⟫).re := by
  rw [ContinuousLinearMap.le_def, ContinuousLinearMap.isPositive_def']
  have hsymm : IsSelfAdjoint (B - algebraMap ℝ (E →L[ℂ] E) m) :=
    hB.sub (cfc_predicate_algebraMap m)
  simp only [hsymm, true_and, ContinuousLinearMap.reApplyInnerSelf]
  refine forall_congr' fun ψ => ?_
  have hsub : (B - algebraMap ℝ (E →L[ℂ] E) m) ψ = B ψ - (m : ℂ) • ψ := by
    simp [Algebra.algebraMap_eq_smul_one]
  rw [hsub, inner_sub_left, inner_smul_left]
  simp [Complex.conj_ofReal, ← Complex.ofReal_pow, sub_nonneg]

private lemma re_inner_self_eq_norm_sq {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℂ E]
    (v : E) : (⟪v, v⟫).re = ‖v‖ ^ 2 := by
  have h : (⟪v, v⟫ : ℂ) = ((‖v‖ ^ 2 : ℝ) : ℂ) := by
    simp [Complex.ofReal_pow]
  rw [h, Complex.ofReal_re]

private lemma cfc_exp_le_of_spectrum_ge {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℂ E]
    [CompleteSpace E] (B : E →L[ℂ] E) (hB_sa : IsSelfAdjoint B) {m t : ℝ} (ht : 0 ≤ t)
    (hspec : ∀ x ∈ spectrum ℝ B, m ≤ x) (v : E) :
    (⟪v, NormedSpace.exp ((-(t : ℂ)) • B) v⟫).re ≤ ‖v‖ ^ 2 * Real.exp (-m * t) := by
  rw [exp_neg_smul_eq_cfc B hB_sa t]
  have hle : cfc (fun x : ℝ => Real.exp (-t * x)) B ≤
      algebraMap ℝ (E →L[ℂ] E) (Real.exp (-m * t)) := by
    rw [cfc_le_algebraMap_iff (fun x : ℝ => Real.exp (-t * x)) (Real.exp (-m * t)) B
      (hf := (by fun_prop : Continuous fun x : ℝ => Real.exp (-t * x)).continuousOn)
      (ha := hB_sa)]
    intro x hx
    apply Real.exp_le_exp.mpr
    have hmx : m ≤ x := hspec x hx
    nlinarith
  have hpos := (ContinuousLinearMap.le_def.mp hle).re_inner_nonneg_right v
  have happ : (algebraMap ℝ (E →L[ℂ] E) (Real.exp (-m * t)) -
      cfc (fun x : ℝ => Real.exp (-t * x)) B) v =
      (Real.exp (-m * t) : ℝ) • v - cfc (fun x : ℝ => Real.exp (-t * x)) B v := by
    simp [Algebra.algebraMap_eq_smul_one]
  rw [happ, inner_sub_right, ← Complex.coe_smul, inner_smul_right] at hpos
  simp only [RCLike.re_to_complex, Complex.sub_re, Complex.re_ofReal_mul,
    re_inner_self_eq_norm_sq, sub_nonneg] at hpos
  linarith

private lemma cfc_bump_bound {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℂ E]
    [CompleteSpace E] (B : E →L[ℂ] E) (hB_sa : IsSelfAdjoint B) {f : ℝ → ℝ}
    (hf_cont : Continuous f) (hf_nonneg : ∀ y, 0 ≤ f y) (hf_le_one : ∀ y, f y ≤ 1)
    {m ε t : ℝ} (ht : 0 ≤ t) (hf_zero : ∀ y, m - ε ≤ y → f y = 0) (v : E) :
    Real.exp (-t * (m - ε)) * ‖cfc f B v‖ ^ 2 ≤
      (⟪v, NormedSpace.exp ((-(t : ℂ)) • B) v⟫).re := by
  let T : E →L[ℂ] E := cfc f B
  have hT_sa : IsSelfAdjoint T := cfc_predicate f B
  have hT_symm : T.IsSymmetric := ContinuousLinearMap.isSelfAdjoint_iff_isSymmetric.mp hT_sa
  have hcont1 : ContinuousOn (fun y : ℝ => Real.exp (-t * (m - ε)) * f y ^ 2) (spectrum ℝ B) :=
    (by fun_prop : Continuous fun y : ℝ => Real.exp (-t * (m - ε)) * f y ^ 2).continuousOn
  have hcont2 : ContinuousOn (fun y : ℝ => Real.exp (-t * y)) (spectrum ℝ B) :=
    (by fun_prop : Continuous fun y : ℝ => Real.exp (-t * y)).continuousOn
  have hle_cfc : cfc (fun y : ℝ => Real.exp (-t * (m - ε)) * f y ^ 2) B ≤
      cfc (fun y : ℝ => Real.exp (-t * y)) B := by
    rw [cfc_le_iff (fun y : ℝ => Real.exp (-t * (m - ε)) * f y ^ 2)
      (fun y : ℝ => Real.exp (-t * y)) B (hf := hcont1) (hg := hcont2) (ha := hB_sa)]
    intro y _
    by_cases hy : m - ε ≤ y
    · simp [hf_zero y hy, Real.exp_nonneg]
    · push Not at hy
      have hf2 : f y ^ 2 ≤ 1 := by
        nlinarith [hf_nonneg y, hf_le_one y]
      have hexp : Real.exp (-t * (m - ε)) ≤ Real.exp (-t * y) := by
        apply Real.exp_le_exp.mpr
        nlinarith
      calc Real.exp (-t * (m - ε)) * f y ^ 2
          ≤ Real.exp (-t * (m - ε)) * 1 :=
            mul_le_mul_of_nonneg_left hf2 (Real.exp_nonneg _)
        _ = Real.exp (-t * (m - ε)) := mul_one _
        _ ≤ Real.exp (-t * y) := hexp
  have hlhs_eq : cfc (fun y : ℝ => Real.exp (-t * (m - ε)) * f y ^ 2) B =
      Real.exp (-t * (m - ε)) • (T ^ 2) := by
    rw [cfc_const_mul (Real.exp (-t * (m - ε))) (fun y => f y ^ 2) B
      (hf := (hf_cont.pow 2).continuousOn)]
    congr 1
    exact cfc_pow f 2 B (hf := hf_cont.continuousOn) (ha := hB_sa)
  rw [hlhs_eq, ← exp_neg_smul_eq_cfc B hB_sa t] at hle_cfc
  have hpos := (ContinuousLinearMap.le_def.mp hle_cfc).re_inner_nonneg_right v
  have hinner_T2 : (⟪v, (Real.exp (-t * (m - ε)) • (T ^ 2)) v⟫).re =
      Real.exp (-t * (m - ε)) * ‖T v‖ ^ 2 := by
    have hT_eq : ⟪v, T (T v)⟫ = ⟪T v, T v⟫ := (hT_symm v (T v)).symm
    rw [smul_apply, sq, mul_apply_eq_comp, ← Complex.coe_smul, inner_smul_right, hT_eq,
      Complex.re_ofReal_mul, re_inner_self_eq_norm_sq]
  have hinner_diff : (⟪v, (NormedSpace.exp ((-(t : ℂ)) • B) -
      Real.exp (-t * (m - ε)) • (T ^ 2)) v⟫).re =
      (⟪v, NormedSpace.exp ((-(t : ℂ)) • B) v⟫).re -
        Real.exp (-t * (m - ε)) * ‖T v‖ ^ 2 := by
    rw [sub_apply, inner_sub_right, Complex.sub_re, hinner_T2]
  simp only [RCLike.re_to_complex] at hpos
  rw [hinner_diff, sub_nonneg] at hpos
  exact hpos

private theorem gap_iff_dense_decay_of_restrict {E : Type*} [NormedAddCommGroup E]
    [InnerProductSpace ℂ E] [CompleteSpace E]
    (A : 𝓗 →L[ℂ] 𝓗) (B : E →L[ℂ] E) (hB : B.IsPositive)
    (ι : E →L[ℂ] 𝓗) (hι_inner : ∀ u v : E, ⟪ι u, ι v⟫ = ⟪u, v⟫)
    (hAB : ∀ v : E, ι (B v) = A (ι v))
    (D : Set 𝓗) (hD_dense : ∀ v : E, ι v ∈ closure D)
    (hD_lift : ∀ ψ ∈ D, ∃ v : E, ι v = ψ)
    (m : ℝ) :
    (∀ v : E, m * ‖ι v‖ ^ 2 ≤ (⟪A (ι v), ι v⟫).re) ↔ DenseDecay A D m := by
  have hB_sa : IsSelfAdjoint B := hB.isSelfAdjoint
  have hι_norm : ∀ v : E, ‖ι v‖ = ‖v‖ := by
    intro v
    have hsq : ‖ι v‖ ^ 2 = ‖v‖ ^ 2 := by
      rw [← re_inner_self_eq_norm_sq, ← re_inner_self_eq_norm_sq, hι_inner]
    nlinarith [norm_nonneg (ι v), norm_nonneg v]
  have hinner_B : ∀ v : E, ⟪B v, v⟫ = ⟪A (ι v), ι v⟫ := by
    intro v
    rw [← hAB v, hι_inner]
  have hinner_exp : ∀ (v : E) (t : ℝ),
      ⟪v, NormedSpace.exp ((-(t : ℂ)) • B) v⟫ =
        ⟪ι v, NormedSpace.exp ((-(t : ℂ)) • A) (ι v)⟫ := by
    intro v t
    rw [← map_exp_of_intertwine A B ι hAB (-(t : ℂ)) v, hι_inner]
  have hgap_iff : (∀ v : E, m * ‖ι v‖ ^ 2 ≤ (⟪A (ι v), ι v⟫).re) ↔
      ∀ x ∈ spectrum ℝ B, m ≤ x := by
    rw [← algebraMap_le_iff_le_spectrum (a := B) (ha := hB_sa),
      algebraMap_le_iff_quadratic B hB_sa m]
    refine forall_congr' fun v => ?_
    rw [hι_norm v, hinner_B v]
  rw [hgap_iff]
  constructor
  · intro hspec ψ hψ
    rcases hD_lift ψ hψ with ⟨v, rfl⟩
    refine ⟨‖v‖ ^ 2, ?_⟩
    filter_upwards [eventually_ge_atTop (0 : ℝ)] with t ht
    rw [← hinner_exp v t]
    exact cfc_exp_le_of_spectrum_ge B hB_sa ht hspec v
  · intro hdec x hx
    by_contra hlt
    push Not at hlt
    set ε : ℝ := (m - x) / 2 with hε_def
    have hε : 0 < ε := by linarith
    let f : ℝ → ℝ := fun y => min 1 (max 0 (((m - ε) - y) / ε))
    have hf_cont : Continuous f := by fun_prop
    have hf_nonneg : ∀ y, 0 ≤ f y := fun y => le_min zero_le_one (le_max_left 0 _)
    have hf_le_one : ∀ y, f y ≤ 1 := fun y => min_le_left 1 _
    have hf_zero : ∀ y, m - ε ≤ y → f y = 0 := by
      intro y hy
      have h1 : ((m - ε) - y) / ε ≤ 0 := div_nonpos_of_nonpos_of_nonneg (by linarith) hε.le
      simp [f, max_eq_left h1]
    have hf_x : f x = 1 := by
      have h1 : ((m - ε) - x) / ε = 1 := by
        have hnum : (m - ε) - x = ε := by linarith
        rw [hnum, div_self hε.ne']
      simp [f, h1]
    let T : E →L[ℂ] E := cfc f B
    have hT_D : ∀ v : E, ι v ∈ D → T v = 0 := by
      intro v hvD
      obtain ⟨C, hC⟩ := hdec (ι v) hvD
      have hbound : ∀ᶠ t : ℝ in atTop, ‖T v‖ ^ 2 ≤ C * Real.exp (-ε * t) := by
        filter_upwards [hC, eventually_ge_atTop (0 : ℝ)] with t htC ht0
        have hlower := cfc_bump_bound B hB_sa hf_cont hf_nonneg hf_le_one ht0 hf_zero v
        rw [hinner_exp v t] at hlower
        have hmul : Real.exp (-t * (m - ε)) * ‖T v‖ ^ 2 ≤ C * Real.exp (-m * t) :=
          hlower.trans htC
        have hpos_exp : 0 < Real.exp (t * (m - ε)) := Real.exp_pos _
        have h1 := mul_le_mul_of_nonneg_left hmul hpos_exp.le
        have hexp1 : Real.exp (t * (m - ε)) * (Real.exp (-t * (m - ε)) * ‖T v‖ ^ 2) = ‖T v‖ ^ 2 := by
          rw [← mul_assoc, ← Real.exp_add]
          have : t * (m - ε) + -t * (m - ε) = 0 := by ring
          rw [this, Real.exp_zero, one_mul]
        have hexp2 : Real.exp (t * (m - ε)) * (C * Real.exp (-m * t)) = C * Real.exp (-ε * t) := by
          rw [mul_left_comm, ← Real.exp_add]
          congr 2
          ring
        linarith
      have htend : Tendsto (fun t : ℝ => C * Real.exp (-ε * t)) atTop (𝓝 0) := by
        have hneg : Tendsto (fun t : ℝ => -ε * t) atTop atBot := by
          simpa using (tendsto_id.const_mul_atTop_of_neg (neg_lt_zero.mpr hε))
        have hexp0 : Tendsto (fun t : ℝ => Real.exp (-ε * t)) atTop (𝓝 0) :=
          Real.tendsto_exp_atBot.comp hneg
        simpa using hexp0.const_mul C
      have hle0 : ‖T v‖ ^ 2 ≤ 0 := ge_of_tendsto htend hbound
      have heq0 : ‖T v‖ = 0 := by nlinarith [norm_nonneg (T v)]
      exact norm_eq_zero.mp heq0
    have hT_zero : T = 0 := by
      ext1 φ
      have hmem : ι φ ∈ closure D := hD_dense φ
      rw [mem_closure_iff_seq_limit] at hmem
      rcases hmem with ⟨u, huD, huTend⟩
      choose w hw using fun n => hD_lift (u n) (huD n)
      have hwTend : Tendsto w atTop (𝓝 φ) := by
        rw [tendsto_iff_norm_sub_tendsto_zero]
        have hnorm_eq : (fun n => ‖w n - φ‖) = (fun n => ‖u n - ι φ‖) := by
          funext n
          rw [← hι_norm (w n - φ), map_sub, hw n]
        rw [hnorm_eq]
        exact tendsto_iff_norm_sub_tendsto_zero.mp huTend
      have hTwTend : Tendsto (fun n => T (w n)) atTop (𝓝 (T φ)) :=
        (T.continuous.tendsto φ).comp hwTend
      have hTwZero : (fun n => T (w n)) = fun _ => (0 : E) := by
        funext n
        exact hT_D (w n) (by rw [hw n]; exact huD n)
      rw [hTwZero] at hTwTend
      exact tendsto_nhds_unique hTwTend tendsto_const_nhds
    have hcfc_eq : cfc f B = cfc (0 : ℝ → ℝ) B := by
      simpa [T, cfc_zero] using hT_zero
    have heqOn := eqOn_of_cfc_eq_cfc hcfc_eq (hf := hf_cont.continuousOn)
      (hg := continuousOn_const) (ha := hB_sa)
    have hfx0 : f x = 0 := heqOn hx
    linarith [hf_x, hfx0]

/-- **YM-A7** (quadratic-form version of the spectral condition). -/
theorem gap_iff_dense_decay (A : 𝓗 →L[ℂ] 𝓗) (hA : A.IsPositive) (Ω : 𝓗) (hΩ : Ω ≠ 0)
    (hker : LinearMap.ker (A : 𝓗 →ₗ[ℂ] 𝓗) = ℂ ∙ Ω) (D : Set 𝓗)
    (hDsub : D ⊆ vacuumComplement Ω) (hDdense : (vacuumComplement Ω : Set 𝓗) ⊆ closure D)
    (m : ℝ) (hm : 0 < m) :
    (∀ ψ ∈ vacuumComplement Ω, m * ‖ψ‖ ^ 2 ≤ (⟪A ψ, ψ⟫).re) ↔ DenseDecay A D m := by
  let V : Submodule ℂ 𝓗 := vacuumComplement Ω
  have _ := hΩ
  have _ := hm
  have hAΩ : A Ω = 0 := by
    have hmem : Ω ∈ LinearMap.ker (A : 𝓗 →ₗ[ℂ] 𝓗) := by
      rw [hker]
      exact Submodule.mem_span_singleton_self Ω
    simpa [LinearMap.mem_ker] using hmem
  have hinv : ∀ ψ ∈ V, A ψ ∈ V := by
    intro ψ hψ
    rw [Submodule.mem_orthogonal]
    intro u hu
    rcases Submodule.mem_span_singleton.mp hu with ⟨c, rfl⟩
    rw [← hA.inner_left_eq_inner_right, map_smul, hAΩ, smul_zero, inner_zero_left]
  let B : V →L[ℂ] V := V.orthogonalProjectionOnto ∘L A ∘L V.subtypeL
  have hB_pos : B.IsPositive := hA.orthogonalProjectionOnto_comp V
  have hAB : ∀ v : V, V.subtypeL (B v) = A (V.subtypeL v) := by
    intro v
    change ((V.orthogonalProjectionOnto (A (v : 𝓗)) : V) : 𝓗) = A (v : 𝓗)
    have hmem : A (v : 𝓗) ∈ V := hinv v.1 v.2
    have hproj : V.orthogonalProjectionOnto (⟨A (v : 𝓗), hmem⟩ : V) = ⟨A (v : 𝓗), hmem⟩ :=
      Submodule.orthogonalProjectionOnto_mem_subspace_eq_self ⟨A (v : 𝓗), hmem⟩
    exact congrArg Subtype.val hproj
  have hiff := gap_iff_dense_decay_of_restrict A B hB_pos V.subtypeL
    (fun _ _ => rfl) hAB D (fun v => hDdense v.2) (fun ψ hψ => ⟨⟨ψ, hDsub hψ⟩, rfl⟩) m
  simpa [V] using hiff

end YMA7
