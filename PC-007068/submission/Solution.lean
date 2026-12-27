import Mathlib

open scoped BigOperators

namespace PC007068

/-- The `none` coordinate gives the unit effect. The other coordinates give the Bloch vector. -/
abbrev BallIndex (d : ℕ) := Option (Fin d)

abbrev JointIndex (m n : ℕ) := BallIndex m × BallIndex n
abbrev Reversible (ι : Type*) := (ι → ℝ) ≃ₗ[ℝ] (ι → ℝ)

def blochNormSq {d : ℕ} (x : BallIndex d → ℝ) : ℝ :=
  ∑ i : Fin d, (x (some i)) ^ 2

def ballStates (d : ℕ) : Set (BallIndex d → ℝ) :=
  {x | x none = 1 ∧ blochNormSq x ≤ 1}

def pureBallStates (d : ℕ) : Set (BallIndex d → ℝ) :=
  {x | x none = 1 ∧ blochNormSq x = 1}

/-- All linear effects whose values on normalized local states are probabilities. -/
def ballEffects (d : ℕ) : Set (BallIndex d → ℝ) :=
  {e | ∀ x ∈ ballStates d, (∑ i : BallIndex d, e i * x i) ∈ Set.Icc 0 1}

def product {m n : ℕ} (x : BallIndex m → ℝ) (y : BallIndex n → ℝ) :
    JointIndex m n → ℝ :=
  fun ij => x ij.1 * y ij.2

def productStates (m n : ℕ) : Set (JointIndex m n → ℝ) :=
  {z | ∃ x ∈ ballStates m, ∃ y ∈ ballStates n, z = product x y}

def productProbability {m n : ℕ} (e : BallIndex m → ℝ) (f : BallIndex n → ℝ)
    (z : JointIndex m n → ℝ) : ℝ :=
  ∑ ij : JointIndex m n, product e f ij * z ij

/-- Matrix coefficients give the finite-dimensional topology on the group. -/
def matrices {ι : Type*} [Fintype ι] [DecidableEq ι] (H : Subgroup (Reversible ι)) :
    Set (Matrix ι ι ℝ) :=
  (fun T : Reversible ι => LinearMap.toMatrix' T.toLinearMap) '' (H : Set (Reversible ι))

def PreservesUnit {ι : Type*} (H : Subgroup (Reversible ι)) (unitIndex : ι) : Prop :=
  ∀ T ∈ H, ∀ x, T x unitIndex = x unitIndex

structure BallDynamics (d : ℕ) (H : Subgroup (Reversible (BallIndex d))) : Prop where
  compact : IsCompact (matrices H)
  connected : IsConnected (matrices H)
  preservesUnit : PreservesUnit H none
  preservesStates : ∀ T ∈ H, Set.MapsTo T (ballStates d) (ballStates d)
  transitiveOnPureStates :
    ∀ x ∈ pureBallStates d, ∀ y ∈ pureBallStates d, ∃ T ∈ H, T x = y

/-- The action on elementary tensors determines the tensor product of the two local maps. -/
def ContainsLocalDynamics {m n : ℕ}
    (HA : Subgroup (Reversible (BallIndex m))) (HB : Subgroup (Reversible (BallIndex n)))
    (G : Subgroup (Reversible (JointIndex m n))) : Prop :=
  ∀ A ∈ HA, ∀ B ∈ HB, ∃ T ∈ G, ∀ x y, T (product x y) = product (A x) (B y)

structure AdmissibleComposite {m n : ℕ} (G : Subgroup (Reversible (JointIndex m n)))
    (states : Set (JointIndex m n → ℝ)) : Prop where
  compact : IsCompact states
  convex : Convex ℝ states
  normalized : ∀ z ∈ states, z (none, none) = 1
  containsProducts : productStates m n ⊆ states
  preservesUnit : PreservesUnit G (none, none)
  invariant : ∀ T ∈ G, Set.MapsTo T states states
  validProbabilities : ∀ z ∈ states, ∀ e ∈ ballEffects m, ∀ f ∈ ballEffects n,
    productProbability e f z ∈ Set.Icc 0 1

end PC007068

open PC007068

section
open scoped BigOperators Matrix Topology
open Filter

namespace PC007068Lie

section AbstractAlgebra

variable {𝔸 : Type*} [NormedRing 𝔸] [NormedAlgebra ℝ 𝔸] [NormedAlgebra ℚ 𝔸]
  [CompleteSpace 𝔸] [FiniteDimensional ℝ 𝔸]

structure IsClosedUnitGroup (S : Set 𝔸) : Prop where
  isClosed : IsClosed S
  one_mem : (1 : 𝔸) ∈ S
  mul_mem : ∀ A ∈ S, ∀ B ∈ S, A * B ∈ S
  inv_mem : ∀ A ∈ S, IsUnit A ∧ Ring.inverse A ∈ S

def lieAlgA (S : Set 𝔸) : Set 𝔸 :=
  {X | ∀ t : ℝ, NormedSpace.exp (t • X) ∈ S}

lemma pow_mem_A {S : Set 𝔸} (hS : IsClosedUnitGroup S) {A : 𝔸} (hA : A ∈ S) :
    ∀ k : ℕ, A ^ k ∈ S
  | 0 => by simpa using hS.one_mem
  | k + 1 => by
    rw [pow_succ]
    exact hS.mul_mem _ (pow_mem_A hS hA k) _ hA

lemma zero_mem_lieAlgA {S : Set 𝔸} (hS : IsClosedUnitGroup S) : (0 : 𝔸) ∈ lieAlgA S := fun t => by
  simpa [smul_zero, NormedSpace.exp_zero] using hS.one_mem

lemma smul_mem_lieAlgA {S : Set 𝔸} (_hS : IsClosedUnitGroup S) (c : ℝ) {X : 𝔸}
    (hX : X ∈ lieAlgA S) : c • X ∈ lieAlgA S := fun t => by
  simpa [smul_smul] using hX (t * c)

lemma add_mem_lieAlgA {S : Set 𝔸} (hS : IsClosedUnitGroup S) {X Y : 𝔸}
    (hX : X ∈ lieAlgA S) (hY : Y ∈ lieAlgA S) : X + Y ∈ lieAlgA S := by
  intro t
  have hexp0 : HasStrictFDerivAt (NormedSpace.exp : 𝔸 → 𝔸)
      ((ContinuousLinearEquiv.refl ℝ 𝔸) : 𝔸 →L[ℝ] 𝔸) 0 := by
    convert hasStrictFDerivAt_exp_zero (𝕂 := ℝ) (𝔸 := 𝔸)
    ext x
    rfl
  let log := hexp0.localInverse NormedSpace.exp (ContinuousLinearEquiv.refl ℝ 𝔸) 0
  have hlog_deriv : HasStrictFDerivAt log
      ((ContinuousLinearEquiv.refl ℝ 𝔸).symm : 𝔸 →L[ℝ] 𝔸) 1 := by
    simpa [NormedSpace.exp_zero] using hexp0.to_localInverse
  have hlog_one : log 1 = 0 := by
    simpa [NormedSpace.exp_zero] using hexp0.localInverse_apply_image
  have hright : ∀ᶠ y in 𝓝 (1 : 𝔸), NormedSpace.exp (log y) = y := by
    simpa [NormedSpace.exp_zero] using hexp0.eventually_right_inverse
  let g : ℝ → 𝔸 := fun s => NormedSpace.exp (s • X) * NormedSpace.exp (s • Y)
  have hg0 : g 0 = 1 := by simp [g, NormedSpace.exp_zero]
  have hg_deriv : HasDerivAt g (X + Y) 0 := by
    have h1 : HasDerivAt (fun s : ℝ => NormedSpace.exp (s • X)) X 0 := by
      simpa [zero_smul, NormedSpace.exp_zero] using hasDerivAt_exp_smul_const X (0 : ℝ)
    have h2 : HasDerivAt (fun s : ℝ => NormedSpace.exp (s • Y)) Y 0 := by
      simpa [zero_smul, NormedSpace.exp_zero] using hasDerivAt_exp_smul_const Y (0 : ℝ)
    have hm := h1.mul h2
    simp only [zero_smul, NormedSpace.exp_zero, one_mul, mul_one] at hm
    exact hm
  let f : ℝ → 𝔸 := fun s => log (g s)
  have hf0 : f 0 = 0 := by simp [f, hg0, hlog_one]
  have hf_deriv : HasDerivAt f (X + Y) 0 := by
    have hlog1 : HasFDerivAt log ((ContinuousLinearEquiv.refl ℝ 𝔸).symm : 𝔸 →L[ℝ] 𝔸) (g 0) := by
      rw [hg0]; exact hlog_deriv.hasFDerivAt
    exact hlog1.comp_hasDerivAt 0 hg_deriv
  by_cases ht : t = 0
  · subst ht; simpa [zero_smul, NormedSpace.exp_zero] using hS.one_mem
  · have hseq : Tendsto (fun k : ℕ => t / ((k : ℝ) + 1)) atTop (𝓝 0) := by
      have h1 : Tendsto (fun k : ℕ => ((k : ℝ) + 1)⁻¹) atTop (𝓝 0) :=
        tendsto_inv_atTop_zero.comp (tendsto_natCast_atTop_atTop.atTop_add tendsto_const_nhds)
      simpa [div_eq_mul_inv] using h1.const_mul t
    have hslope : Tendsto (fun k : ℕ => ((k : ℝ) + 1) • f (t / ((k : ℝ) + 1)))
        atTop (𝓝 (t • (X + Y))) := by
      have hd := hf_deriv.tendsto_slope_zero
      have hne : ∀ k : ℕ, t / ((k : ℝ) + 1) ≠ 0 := fun k => div_ne_zero ht (by positivity)
      have hcomp := hd.comp (tendsto_nhdsWithin_of_tendsto_nhds_of_eventually_within _ hseq
        (Eventually.of_forall hne))
      have hmul := hcomp.const_smul t
      refine hmul.congr (fun k => ?_)
      simp only [Function.comp_apply, zero_add, hf0, sub_zero, smul_smul]
      congr 1
      have hkpos : ((k : ℝ) + 1) ≠ 0 := by positivity
      field_simp [ht, hkpos]
    have hexp_lim : Tendsto (fun k : ℕ =>
        NormedSpace.exp (((k : ℝ) + 1) • f (t / ((k : ℝ) + 1))))
        atTop (𝓝 (NormedSpace.exp (t • (X + Y)))) :=
      (NormedSpace.exp_continuous (𝔸 := 𝔸)).continuousAt.tendsto.comp hslope
    have hg_tendsto : Tendsto (fun k : ℕ => g (t / ((k : ℝ) + 1))) atTop (𝓝 1) := by
      have h := hg_deriv.continuousAt.tendsto.comp hseq
      rw [hg0] at h
      exact h
    have hev : ∀ᶠ k : ℕ in atTop,
        NormedSpace.exp (((k : ℝ) + 1) • f (t / ((k : ℝ) + 1))) ∈ S := by
      filter_upwards [hg_tendsto.eventually hright] with k hk
      have hnat : ((k : ℝ) + 1) • f (t / ((k : ℝ) + 1)) =
          (k + 1) • f (t / ((k : ℝ) + 1)) := by
        rw [← Nat.cast_add_one, Nat.cast_smul_eq_nsmul]
      rw [hnat, NormedSpace.exp_nsmul]
      have hf_exp : NormedSpace.exp (f (t / ((k : ℝ) + 1))) = g (t / ((k : ℝ) + 1)) := hk
      rw [hf_exp]
      exact pow_mem_A hS (hS.mul_mem _ (hX _) _ (hY _)) (k + 1)
    exact hS.isClosed.mem_of_tendsto hexp_lim hev

def lieAlgSubmoduleA {S : Set 𝔸} (hS : IsClosedUnitGroup S) : Submodule ℝ 𝔸 where
  carrier := lieAlgA S
  zero_mem' := zero_mem_lieAlgA hS
  add_mem' := fun hX hY => add_mem_lieAlgA hS hX hY
  smul_mem' := fun c _ hX => smul_mem_lieAlgA hS c hX

lemma ad_mem_lieAlgA {S : Set 𝔸} (hS : IsClosedUnitGroup S) {g X : 𝔸}
    (hg : g ∈ S) (hX : X ∈ lieAlgA S) : g * X * Ring.inverse g ∈ lieAlgA S := by
  intro t
  obtain ⟨u, rfl⟩ := (hS.inv_mem g hg).1
  have hinv : Ring.inverse (u : 𝔸) = (u⁻¹ : 𝔸ˣ) := Ring.inverse_unit u
  have h1 : t • ((u : 𝔸) * X * Ring.inverse (u : 𝔸)) = (u : 𝔸) * (t • X) * (u⁻¹ : 𝔸ˣ) := by
    rw [hinv, ← smul_mul_assoc, ← mul_smul_comm]
  rw [h1, NormedSpace.exp_units_conj u (t • X), ← hinv]
  exact hS.mul_mem _ (hS.mul_mem _ hg _ (hX t)) _ (hS.inv_mem _ hg).2

lemma bracket_mem_lieAlgA {S : Set 𝔸} (hS : IsClosedUnitGroup S) {X Y : 𝔸}
    (hX : X ∈ lieAlgA S) (hY : Y ∈ lieAlgA S) : X * Y - Y * X ∈ lieAlgA S := by
  let γ : ℝ → 𝔸 := fun s => NormedSpace.exp (s • X) * Y * NormedSpace.exp ((-s) • X)
  have hγ_mem : ∀ s : ℝ, γ s ∈ (lieAlgSubmoduleA hS : Set 𝔸) := by
    intro s
    have hinv : NormedSpace.exp ((-s) • X) = Ring.inverse (NormedSpace.exp (s • X)) := by
      rw [neg_smul, Ring.inverse_exp]
    have hγeq : γ s = NormedSpace.exp (s • X) * Y * Ring.inverse (NormedSpace.exp (s • X)) := by
      simp only [γ, hinv]
    rw [hγeq]
    exact ad_mem_lieAlgA hS (hX s) hY
  have h1 : HasDerivAt (fun s : ℝ => NormedSpace.exp (s • X)) X 0 := by
    simpa [zero_smul, NormedSpace.exp_zero] using hasDerivAt_exp_smul_const X (0 : ℝ)
  have h2 : HasDerivAt (fun s : ℝ => NormedSpace.exp ((-s) • X)) (-X) 0 := by
    have hneg : HasDerivAt (fun s : ℝ => NormedSpace.exp (s • (-X))) (-X) 0 := by
      simpa [zero_smul, NormedSpace.exp_zero] using hasDerivAt_exp_smul_const (-X) (0 : ℝ)
    refine hneg.congr_of_eventuallyEq (Eventually.of_forall fun s => ?_)
    simp [neg_smul, smul_neg]
  have hγ_deriv : HasDerivAt γ (X * Y - Y * X) 0 := by
    have hleft : HasDerivAt (fun s : ℝ => NormedSpace.exp (s • X) * Y) (X * Y) 0 :=
      h1.mul_const Y
    have hprod := hleft.mul h2
    have heq : X * Y * NormedSpace.exp (-(0 : ℝ) • X) +
        NormedSpace.exp ((0 : ℝ) • X) * Y * -X = X * Y - Y * X := by
      simp [NormedSpace.exp_zero, sub_eq_add_neg]
    rw [heq] at hprod
    exact hprod
  have hclosed : IsClosed (lieAlgSubmoduleA hS : Set 𝔸) :=
    (lieAlgSubmoduleA hS).closed_of_finiteDimensional
  have hslope : Tendsto (fun k : ℕ => ((k : ℝ) + 1) • (γ (1 / ((k : ℝ) + 1)) - γ 0))
      atTop (𝓝 (X * Y - Y * X)) := by
    have hseq : Tendsto (fun k : ℕ => (1 : ℝ) / ((k : ℝ) + 1)) atTop (𝓝 0) := by
      have h : Tendsto (fun k : ℕ => ((k : ℝ) + 1)⁻¹) atTop (𝓝 0) :=
        tendsto_inv_atTop_zero.comp (tendsto_natCast_atTop_atTop.atTop_add tendsto_const_nhds)
      simpa [one_div] using h
    have hne : ∀ k : ℕ, (1 : ℝ) / ((k : ℝ) + 1) ≠ 0 := fun k => by positivity
    have hcomp := hγ_deriv.tendsto_slope_zero.comp
      (tendsto_nhdsWithin_of_tendsto_nhds_of_eventually_within (f := fun k : ℕ => (1 : ℝ) / ((k : ℝ) + 1))
        (a := (0 : ℝ)) (s := {0}ᶜ) hseq (Eventually.of_forall hne))
    refine hcomp.congr (fun k => ?_)
    simp only [Function.comp_apply, zero_add, one_div, inv_inv]
  have hev : ∀ k : ℕ, ((k : ℝ) + 1) • (γ (1 / ((k : ℝ) + 1)) - γ 0) ∈
      (lieAlgSubmoduleA hS : Set 𝔸) := fun k =>
    (lieAlgSubmoduleA hS).smul_mem _ ((lieAlgSubmoduleA hS).sub_mem (hγ_mem _) (hγ_mem 0))
  exact hclosed.mem_of_tendsto hslope (Eventually.of_forall hev)

theorem subset_of_exp_lieAlg_subsetA {S : Set 𝔸}
    (hS : IsClosedUnitGroup S) (hConn : IsConnected S)
    (L : Set 𝔸)
    (hL1 : (1 : 𝔸) ∈ L)
    (hLmul : ∀ A ∈ L, ∀ B ∈ L, A * B ∈ L)
    (hLinv : ∀ A ∈ L, Ring.inverse A ∈ L)
    (hExp : ∀ X ∈ lieAlgA S, NormedSpace.exp X ∈ L) :
    S ⊆ L := by
  let gSub : Submodule ℝ 𝔸 := lieAlgSubmoduleA hS
  obtain ⟨V, hV⟩ := Submodule.exists_isCompl gSub
  let eLin : (gSub × V) ≃ₗ[ℝ] 𝔸 :=
    LinearEquiv.ofBijective
      ((gSub.subtype.coprod V.subtype) : (gSub × V) →ₗ[ℝ] 𝔸)
      (by
        constructor
        · intro p q hpq
          have hsub : ((p.1 : 𝔸) - (q.1 : 𝔸)) = ((q.2 : 𝔸) - (p.2 : 𝔸)) := by
            simp only [LinearMap.coprod_apply, Submodule.coe_subtype] at hpq
            exact sub_eq_sub_iff_add_eq_add.mpr (by rw [add_comm (q.2 : 𝔸)]; exact hpq)
          have hmem : (p.1 : 𝔸) - (q.1 : 𝔸) ∈ gSub ⊓ V := by
            refine ⟨gSub.sub_mem p.1.2 q.1.2, ?_⟩
            rw [hsub]
            exact V.sub_mem q.2.2 p.2.2
          rw [hV.inf_eq_bot, Submodule.mem_bot] at hmem
          exact Prod.ext (Subtype.ext (sub_eq_zero.mp hmem))
            (Subtype.ext (sub_eq_zero.mp (hsub.symm.trans hmem)).symm)
        · intro M
          have hM : M ∈ gSub ⊔ V := by rw [hV.sup_eq_top]; trivial
          rw [Submodule.mem_sup] at hM
          obtain ⟨a, ha, b, hb, hab⟩ := hM
          exact ⟨(⟨a, ha⟩, ⟨b, hb⟩), by simpa using hab⟩)
  let e : (gSub × V) ≃L[ℝ] 𝔸 := eLin.toContinuousLinearEquiv
  let Ψ : (gSub × V) → 𝔸 :=
    fun p => NormedSpace.exp (p.1 : 𝔸) * NormedSpace.exp (p.2 : 𝔸)
  have hΨ_deriv : HasStrictFDerivAt Ψ (e : (gSub × V) →L[ℝ] 𝔸) (0, 0) := by
    have hexp0 : HasStrictFDerivAt (NormedSpace.exp : 𝔸 → 𝔸) (1 : 𝔸 →L[ℝ] 𝔸) 0 :=
      hasStrictFDerivAt_exp_zero (𝕂 := ℝ) (𝔸 := 𝔸)
    have hf1 : HasStrictFDerivAt (fun p : gSub × V => NormedSpace.exp (p.1 : 𝔸))
        ((1 : 𝔸 →L[ℝ] 𝔸).comp (gSub.subtypeL.comp (ContinuousLinearMap.fst ℝ gSub V))) (0, 0) :=
      hexp0.comp (0, 0) (gSub.subtypeL.comp (ContinuousLinearMap.fst ℝ gSub V)).hasStrictFDerivAt
    have hf2 : HasStrictFDerivAt (fun p : gSub × V => NormedSpace.exp (p.2 : 𝔸))
        ((1 : 𝔸 →L[ℝ] 𝔸).comp (V.subtypeL.comp (ContinuousLinearMap.snd ℝ gSub V))) (0, 0) :=
      hexp0.comp (0, 0) (V.subtypeL.comp (ContinuousLinearMap.snd ℝ gSub V)).hasStrictFDerivAt
    have hbil : HasStrictFDerivAt (fun p : 𝔸 × 𝔸 => p.1 * p.2)
        ((ContinuousLinearMap.mul ℝ 𝔸).isBoundedBilinearMap.deriv (1, 1))
        (NormedSpace.exp ((0 : gSub) : 𝔸), NormedSpace.exp ((0 : V) : 𝔸)) := by
      simpa [NormedSpace.exp_zero] using
        (ContinuousLinearMap.mul ℝ 𝔸).isBoundedBilinearMap.hasStrictFDerivAt ((1 : 𝔸), (1 : 𝔸))
    have hmul := hbil.comp ((0 : gSub), (0 : V)) (hf1.prodMk hf2)
    convert hmul using 1
    apply ContinuousLinearMap.ext
    rintro ⟨x, y⟩
    simp [e, eLin, ContinuousLinearMap.mul_apply', add_comm]
    rfl
  let Φ := hΨ_deriv.toOpenPartialHomeomorph Ψ
  have h0_src : ((0 : gSub), (0 : V)) ∈ Φ.source := hΨ_deriv.mem_toOpenPartialHomeomorph_source
  have h1_tgt : (1 : 𝔸) ∈ Φ.target := by
    simpa [Ψ, NormedSpace.exp_zero] using hΨ_deriv.image_mem_toOpenPartialHomeomorph_target
  have hnhds : ∃ U ∈ 𝓝 (1 : 𝔸), ∀ g ∈ S ∩ U, g ∈ NormedSpace.exp '' lieAlgA S := by
    by_contra hno
    push_neg at hno
    have hseq_ex : ∀ k : ℕ, ∃ g ∈ S ∩ Metric.ball (1 : 𝔸) (1 / ((k : ℝ) + 1)),
        g ∉ NormedSpace.exp '' lieAlgA S := fun k =>
      hno _ (Metric.ball_mem_nhds 1 (by positivity))
    choose g hg_mem hg_not using hseq_ex
    have hg_tendsto : Tendsto g atTop (𝓝 (1 : 𝔸)) := by
      rw [Metric.tendsto_atTop]
      intro ε hε
      obtain ⟨N, hN⟩ := exists_nat_gt (1 / ε)
      refine ⟨N, fun k hk => ?_⟩
      have hball := (hg_mem k).2
      rw [Metric.mem_ball] at hball
      have hlt : 1 / ((k : ℝ) + 1) < ε := by
        have hk1 : (1 : ℝ) / ε < (k : ℝ) + 1 := by
          have : (N : ℝ) ≤ (k : ℝ) := Nat.cast_le.mpr hk
          linarith
        rw [div_lt_iff₀ (by positivity)]
        have := (div_lt_iff₀ hε).mp hk1
        linarith
      exact hball.trans hlt
    have hΦ_tgt_nhds : Φ.target ∈ 𝓝 (1 : 𝔸) := Φ.open_target.mem_nhds h1_tgt
    have hsymm_cont : ContinuousAt Φ.symm 1 := Φ.continuousAt_symm h1_tgt
    have hsymm_one : Φ.symm 1 = (0, 0) := by
      have h := Φ.left_inv h0_src
      have h0 : Φ (0, 0) = 1 := by simp [Φ, Ψ, NormedSpace.exp_zero]
      rwa [h0] at h
    have hp_tendsto : Tendsto (fun k => Φ.symm (g k)) atTop (𝓝 ((0 : gSub), (0 : V))) := by
      have h := hsymm_cont.tendsto.comp hg_tendsto
      rw [hsymm_one] at h
      exact h
    have hY_tendsto : Tendsto (fun k => ((Φ.symm (g k)).2 : 𝔸)) atTop (𝓝 0) := by
      have h2 := (continuous_snd.tendsto _).comp hp_tendsto
      exact (continuous_subtype_val.tendsto _).comp h2
    have hev_tgt : ∀ᶠ k in atTop, g k ∈ Φ.target := hg_tendsto.eventually hΦ_tgt_nhds
    obtain ⟨N0, hN0⟩ := eventually_atTop.mp hev_tgt
    let Yk : ℕ → 𝔸 := fun k => ((Φ.symm (g (k + N0))).2 : 𝔸)
    let Xk : ℕ → 𝔸 := fun k => ((Φ.symm (g (k + N0))).1 : 𝔸)
    have hYk_memV : ∀ k, Yk k ∈ V := fun k => (Φ.symm (g (k + N0))).2.2
    have hXk_memg : ∀ k, Xk k ∈ lieAlgA S := fun k => (Φ.symm (g (k + N0))).1.2
    have hfact : ∀ k, NormedSpace.exp (Xk k) * NormedSpace.exp (Yk k) = g (k + N0) := fun k =>
      Φ.right_inv (hN0 (k + N0) (Nat.le_add_left N0 k))
    have hYk_ne : ∀ k, Yk k ≠ 0 := by
      intro k h0
      apply hg_not (k + N0)
      refine ⟨Xk k, hXk_memg k, ?_⟩
      simpa [h0, NormedSpace.exp_zero, mul_one] using hfact k
    have hexpYk_memS : ∀ k, NormedSpace.exp (Yk k) ∈ S := by
      intro k
      have h1 := hfact k
      have hXinv : NormedSpace.exp (-(Xk k)) ∈ S := by
        simpa [neg_one_smul] using hXk_memg k (-1)
      have hprod : NormedSpace.exp (-(Xk k)) * g (k + N0) = NormedSpace.exp (Yk k) := by
        rw [← h1, ← mul_assoc, ← NormedSpace.exp_add_of_commute (Commute.neg_left rfl),
          neg_add_cancel, NormedSpace.exp_zero, one_mul]
      rw [← hprod]
      exact hS.mul_mem _ hXinv _ (hg_mem (k + N0)).1
    have hYk_tendsto : Tendsto Yk atTop (𝓝 0) :=
      hY_tendsto.comp (tendsto_add_atTop_nat N0)
    let uk : ℕ → 𝔸 := fun k => (‖Yk k‖)⁻¹ • Yk k
    have huk_sphere : ∀ k, uk k ∈ Metric.sphere (0 : 𝔸) 1 ∩ (V : Set 𝔸) := by
      intro k
      refine ⟨?_, V.smul_mem _ (hYk_memV k)⟩
      rw [Metric.mem_sphere, dist_zero_right, norm_smul, norm_inv, norm_norm,
        inv_mul_cancel₀ (norm_ne_zero_iff.mpr (hYk_ne k))]
    have hcomp_sph : IsCompact (Metric.sphere (0 : 𝔸) 1 ∩ (V : Set 𝔸)) :=
      (isCompact_sphere (0 : 𝔸) 1).inter_right V.closed_of_finiteDimensional
    obtain ⟨Y, ⟨hY_sph, hY_V⟩, φ, hφ_mono, hφ_lim⟩ :=
      hcomp_sph.tendsto_subseq huk_sphere
    have hY_norm : ‖Y‖ = 1 := by simpa [Metric.mem_sphere, dist_zero_right] using hY_sph
    have hY_lie : Y ∈ lieAlgA S := by
      intro t
      let mk : ℕ → ℤ := fun k => Int.floor (t / ‖Yk (φ k)‖)
      have hnorm_pos : ∀ k, 0 < ‖Yk (φ k)‖ := fun k => norm_pos_iff.mpr (hYk_ne (φ k))
      have hnorm_lim : Tendsto (fun k => ‖Yk (φ k)‖) atTop (𝓝 0) := by
        simpa using (hYk_tendsto.comp hφ_mono.tendsto_atTop).norm
      have hcoef_lim : Tendsto (fun k => (mk k : ℝ) * ‖Yk (φ k)‖) atTop (𝓝 t) := by
        rw [Metric.tendsto_atTop]
        intro ε hε
        obtain ⟨N, hN⟩ := Metric.tendsto_atTop.mp hnorm_lim ε hε
        refine ⟨N, fun k hk => ?_⟩
        have hlt : ‖Yk (φ k)‖ < ε := by
          have := hN k hk
          rwa [Real.dist_eq, sub_zero, abs_of_pos (hnorm_pos k)] at this
        have hfl1 : (mk k : ℝ) ≤ t / ‖Yk (φ k)‖ := Int.floor_le _
        have hfl2 : t / ‖Yk (φ k)‖ - 1 < (mk k : ℝ) := Int.sub_one_lt_floor _
        have hp := hnorm_pos k
        have hle1 : (mk k : ℝ) * ‖Yk (φ k)‖ ≤ t := (le_div_iff₀ hp).mp hfl1
        have hlt2 : t - ‖Yk (φ k)‖ < (mk k : ℝ) * ‖Yk (φ k)‖ := by
          have := mul_lt_mul_of_pos_right hfl2 hp
          rwa [sub_mul, div_mul_cancel₀ _ hp.ne', one_mul] at this
        rw [Real.dist_eq, abs_lt]
        constructor <;> linarith
      have hmul_lim : Tendsto (fun k => (mk k : ℝ) • Yk (φ k)) atTop (𝓝 (t • Y)) := by
        have h := hcoef_lim.smul hφ_lim
        refine h.congr (fun k => ?_)
        simp only [Function.comp_apply, uk, smul_smul]
        congr 1
        field_simp [(hnorm_pos k).ne']
      have hexp_lim : Tendsto (fun k => NormedSpace.exp ((mk k : ℝ) • Yk (φ k)))
          atTop (𝓝 (NormedSpace.exp (t • Y))) :=
        (NormedSpace.exp_continuous (𝔸 := 𝔸)).continuousAt.tendsto.comp hmul_lim
      have hev_mem : ∀ k, NormedSpace.exp ((mk k : ℝ) • Yk (φ k)) ∈ S := by
        intro k
        obtain ⟨n, hn | hn⟩ := (mk k).eq_nat_or_neg
        · rw [hn, Int.cast_natCast, Nat.cast_smul_eq_nsmul, NormedSpace.exp_nsmul]
          exact pow_mem_A hS (hexpYk_memS (φ k)) n
        · rw [hn, Int.cast_neg, Int.cast_natCast, neg_smul, ← Ring.inverse_exp,
            Nat.cast_smul_eq_nsmul, NormedSpace.exp_nsmul]
          exact (hS.inv_mem _ (pow_mem_A hS (hexpYk_memS (φ k)) n)).2
      exact hS.isClosed.mem_of_tendsto hexp_lim (Eventually.of_forall hev_mem)
    have hY_zero : Y = 0 := by
      have hmem : Y ∈ gSub ⊓ V := ⟨hY_lie, hY_V⟩
      rw [hV.inf_eq_bot, Submodule.mem_bot] at hmem
      exact hmem
    rw [hY_zero, norm_zero] at hY_norm
    norm_num at hY_norm
  obtain ⟨U, hU_nhds, hU_sub⟩ := hnhds
  obtain ⟨W, hW_sub, hW_open, h1_W⟩ := mem_nhds_iff.mp hU_nhds
  let A : Set 𝔸 := S ∩ L
  let B : Set 𝔸 := S \ L
  have hA_open : ∃ U1 : Set 𝔸, IsOpen U1 ∧ S ∩ U1 = A := by
    let U1 : Set 𝔸 := ⋃ h ∈ A, (fun M => Ring.inverse h * M) ⁻¹' W
    refine ⟨U1, isOpen_biUnion fun h _ => hW_open.preimage (continuous_const.mul continuous_id), ?_⟩
    ext M
    constructor
    · rintro ⟨hMS, hMU1⟩
      simp only [U1, Set.mem_iUnion] at hMU1
      obtain ⟨h, ⟨hhs, hhL⟩, hW_mem⟩ := hMU1
      have hprodS : Ring.inverse h * M ∈ S := hS.mul_mem _ (hS.inv_mem h hhs).2 _ hMS
      obtain ⟨X, hX_lie, hX_eq⟩ := hU_sub (Ring.inverse h * M) ⟨hprodS, hW_sub hW_mem⟩
      have hprodL : Ring.inverse h * M ∈ L := hX_eq ▸ hExp X hX_lie
      have hM_eq : h * (Ring.inverse h * M) = M := by
        rw [← mul_assoc, Ring.mul_inverse_cancel h (hS.inv_mem h hhs).1, one_mul]
      exact ⟨hMS, hM_eq ▸ hLmul h hhL (Ring.inverse h * M) hprodL⟩
    · rintro ⟨hMS, hML⟩
      refine ⟨hMS, ?_⟩
      simp only [U1, Set.mem_iUnion]
      refine ⟨M, ⟨hMS, hML⟩, ?_⟩
      show Ring.inverse M * M ∈ W
      rw [Ring.inverse_mul_cancel M (hS.inv_mem M hMS).1]
      exact h1_W
  have hB_open : ∃ U2 : Set 𝔸, IsOpen U2 ∧ S ∩ U2 = B := by
    let U2 : Set 𝔸 := ⋃ h ∈ B, (fun M => Ring.inverse h * M) ⁻¹' W
    refine ⟨U2, isOpen_biUnion fun h _ => hW_open.preimage (continuous_const.mul continuous_id), ?_⟩
    ext M
    constructor
    · rintro ⟨hMS, hMU2⟩
      simp only [U2, Set.mem_iUnion] at hMU2
      obtain ⟨h, ⟨hhs, hh_notL⟩, hW_mem⟩ := hMU2
      have hprodS : Ring.inverse h * M ∈ S := hS.mul_mem _ (hS.inv_mem h hhs).2 _ hMS
      obtain ⟨X, hX_lie, hX_eq⟩ := hU_sub (Ring.inverse h * M) ⟨hprodS, hW_sub hW_mem⟩
      have hprodL : Ring.inverse h * M ∈ L := hX_eq ▸ hExp X hX_lie
      refine ⟨hMS, fun hML => hh_notL ?_⟩
      have hh_eq : M * Ring.inverse (Ring.inverse h * M) = h := by
        have hM_eq : h * (Ring.inverse h * M) = M := by
          rw [← mul_assoc, Ring.mul_inverse_cancel h (hS.inv_mem h hhs).1, one_mul]
        calc M * Ring.inverse (Ring.inverse h * M)
          = h * (Ring.inverse h * M) * Ring.inverse (Ring.inverse h * M) := by rw [hM_eq]
          _ = h * ((Ring.inverse h * M) * Ring.inverse (Ring.inverse h * M)) := mul_assoc _ _ _
          _ = h * 1 := by rw [Ring.mul_inverse_cancel _ (hS.inv_mem _ hprodS).1]
          _ = h := mul_one h
      exact hh_eq ▸ hLmul M hML _ (hLinv _ hprodL)
    · rintro ⟨hMS, hM_notL⟩
      refine ⟨hMS, ?_⟩
      simp only [U2, Set.mem_iUnion]
      refine ⟨M, ⟨hMS, hM_notL⟩, ?_⟩
      show Ring.inverse M * M ∈ W
      rw [Ring.inverse_mul_cancel M (hS.inv_mem M hMS).1]
      exact h1_W
  obtain ⟨U1, hU1_open, hU1_eq⟩ := hA_open
  obtain ⟨U2, hU2_open, hU2_eq⟩ := hB_open
  by_contra hnot
  obtain ⟨g, hgS, hg_notL⟩ := Set.not_subset.mp hnot
  have hcov : S ⊆ U1 ∪ U2 := by
    intro x hx
    by_cases hxL : x ∈ L
    · left; exact (hU1_eq.symm ▸ ⟨hx, hxL⟩ : x ∈ S ∩ U1).2
    · right; exact (hU2_eq.symm ▸ ⟨hx, hxL⟩ : x ∈ S ∩ U2).2
  have h1_in : (S ∩ U1).Nonempty := ⟨1, hU1_eq.symm ▸ ⟨hS.one_mem, hL1⟩⟩
  have h2_in : (S ∩ U2).Nonempty := ⟨g, hU2_eq.symm ▸ ⟨hgS, hg_notL⟩⟩
  have hdisj := hConn.isPreconnected U1 U2 hU1_open hU2_open hcov h1_in h2_in
  obtain ⟨x, hxS, hxU1, hxU2⟩ := hdisj
  exact (hU2_eq ▸ ⟨hxS, hxU2⟩ : x ∈ B).2 (hU1_eq ▸ ⟨hxS, hxU1⟩ : x ∈ A).2

lemma exp_smul_of_sq_eq_neg_projA {A P : 𝔸}
    (hP : P * P = P) (hPA : P * A = A) (hAP : A * P = A) (hA2 : A * A = -P) (t : ℝ) :
    NormedSpace.exp (t • A) = (1 - P) + Real.cos t • P + Real.sin t • A := by
  let f : ℝ → 𝔸 := fun s =>
    NormedSpace.exp ((-s) • A) * ((1 - P) + Real.cos s • P + Real.sin s • A)
  have hf_deriv : ∀ s : ℝ, HasDerivAt f 0 s := by
    intro s
    have h1 : HasDerivAt (fun u : ℝ => NormedSpace.exp ((-u) • A))
        (-(NormedSpace.exp ((-s) • A) * A)) s := by
      have hneg := hasDerivAt_exp_smul_const (-A) s
      have heq : (fun u : ℝ => NormedSpace.exp ((-u) • A)) =
          fun u : ℝ => NormedSpace.exp (u • (-A)) := funext fun u => by simp [neg_smul, smul_neg]
      rw [heq]
      simpa [neg_smul, smul_neg, mul_neg] using hneg
    have h2 : HasDerivAt (fun u : ℝ => (1 - P) + Real.cos u • P + Real.sin u • A)
        ((-Real.sin s) • P + Real.cos s • A) s := by
      have hc : HasDerivAt (fun u : ℝ => Real.cos u • P) ((-Real.sin s) • P) s :=
        (Real.hasDerivAt_cos s).smul_const P
      have hs : HasDerivAt (fun u : ℝ => Real.sin u • A) (Real.cos s • A) s :=
        (Real.hasDerivAt_sin s).smul_const A
      have hsum := ((hasDerivAt_const s (1 - P)).add hc).add hs
      rw [zero_add] at hsum
      exact hsum
    have hmul := h1.mul h2
    have hA1P : A * (1 - P) = 0 := by rw [mul_sub, mul_one, hAP, sub_self]
    have hcalc : -(NormedSpace.exp ((-s) • A) * A) *
          ((1 - P) + Real.cos s • P + Real.sin s • A) +
        NormedSpace.exp ((-s) • A) * ((-Real.sin s) • P + Real.cos s • A) = 0 := by
      have hinner : A * ((1 - P) + Real.cos s • P + Real.sin s • A) =
          Real.cos s • A - Real.sin s • P := by
        rw [mul_add, mul_add, hA1P, zero_add, mul_smul_comm, hAP, mul_smul_comm, hA2, smul_neg,
          sub_eq_add_neg]
      rw [neg_mul, mul_assoc, hinner]
      have hstep : -(NormedSpace.exp ((-s) • A) * (Real.cos s • A - Real.sin s • P)) +
          NormedSpace.exp ((-s) • A) * ((-Real.sin s) • P + Real.cos s • A) =
          NormedSpace.exp ((-s) • A) *
            (-(Real.cos s • A - Real.sin s • P) + ((-Real.sin s) • P + Real.cos s • A)) := by
        rw [← mul_neg, ← mul_add]
      rw [hstep]
      have h0 : -(Real.cos s • A - Real.sin s • P) + ((-Real.sin s) • P + Real.cos s • A) = 0 := by
        rw [neg_sub, neg_smul]; abel
      rw [h0, mul_zero]
    exact hcalc ▸ hmul
  have hconst : f t = f 0 := is_const_of_deriv_eq_zero (fun s => (hf_deriv s).differentiableAt)
    (fun s => (hf_deriv s).deriv) t 0
  have hf0 : f 0 = 1 := by simp [f, NormedSpace.exp_zero, Real.cos_zero, Real.sin_zero]
  rw [hf0] at hconst
  have hmul := congrArg (NormedSpace.exp (t • A) * ·) hconst
  simp only [f, ← mul_assoc, mul_one] at hmul
  have hcancel : NormedSpace.exp (t • A) * NormedSpace.exp ((-t) • A) = 1 := by
    rw [← NormedSpace.exp_add_of_commute (Commute.smul_right (Commute.smul_left rfl _) _),
      neg_smul, add_neg_cancel, NormedSpace.exp_zero]
  rw [hcancel, one_mul] at hmul
  exact hmul.symm

end AbstractAlgebra

section MatrixSpecialization

variable {ι : Type*} [Fintype ι] [DecidableEq ι]

structure IsClosedMatGroup (S : Set (Matrix ι ι ℝ)) : Prop where
  isClosed : IsClosed S
  one_mem : (1 : Matrix ι ι ℝ) ∈ S
  mul_mem : ∀ A ∈ S, ∀ B ∈ S, A * B ∈ S
  inv_mem : ∀ A ∈ S, IsUnit A ∧ A⁻¹ ∈ S

def lieAlg (S : Set (Matrix ι ι ℝ)) : Set (Matrix ι ι ℝ) :=
  {X | ∀ t : ℝ, NormedSpace.exp (t • X) ∈ S}

private lemma isClosedUnitGroup_of_mat {S : Set (Matrix ι ι ℝ)} (hS : IsClosedMatGroup S) :
    @IsClosedUnitGroup (Matrix ι ι ℝ) Matrix.frobeniusNormedRing S := by
  letI := Matrix.frobeniusNormedRing (m := ι) (α := ℝ)
  exact
    { isClosed := hS.isClosed
      one_mem := hS.one_mem
      mul_mem := hS.mul_mem
      inv_mem := fun A hA => by
        refine ⟨(hS.inv_mem A hA).1, ?_⟩
        rw [← Matrix.nonsing_inv_eq_ringInverse]
        exact (hS.inv_mem A hA).2 }

lemma hasDerivAt_exp_smul (X : Matrix ι ι ℝ) (t : ℝ) :
    HasDerivAt (fun s : ℝ => NormedSpace.exp (s • X))
      (NormedSpace.exp (t • X) * X) t := by
  set_option backward.isDefEq.respectTransparency false in
  open scoped Matrix.Norms.Frobenius in
  exact hasDerivAt_exp_smul_const X t

lemma hasDerivAt_exp_smul_zero (X : Matrix ι ι ℝ) :
    HasDerivAt (fun s : ℝ => NormedSpace.exp (s • X)) X 0 := by
  simpa [zero_smul, NormedSpace.exp_zero] using hasDerivAt_exp_smul X 0

lemma zero_mem_lieAlg {S : Set (Matrix ι ι ℝ)} (hS : IsClosedMatGroup S) :
    (0 : Matrix ι ι ℝ) ∈ lieAlg S := fun t => by
  simpa [smul_zero, NormedSpace.exp_zero] using hS.one_mem

lemma smul_mem_lieAlg {S : Set (Matrix ι ι ℝ)} (_hS : IsClosedMatGroup S) (c : ℝ)
    {X : Matrix ι ι ℝ} (hX : X ∈ lieAlg S) : c • X ∈ lieAlg S := fun t => by
  simpa [smul_smul] using hX (t * c)

set_option backward.isDefEq.respectTransparency false in
lemma add_mem_lieAlg {S : Set (Matrix ι ι ℝ)} (hS : IsClosedMatGroup S)
    {X Y : Matrix ι ι ℝ} (hX : X ∈ lieAlg S) (hY : Y ∈ lieAlg S) :
    X + Y ∈ lieAlg S := by
  open scoped Matrix.Norms.Frobenius in
  exact add_mem_lieAlgA (isClosedUnitGroup_of_mat hS) hX hY

def lieAlgSubmodule {S : Set (Matrix ι ι ℝ)} (hS : IsClosedMatGroup S) :
    Submodule ℝ (Matrix ι ι ℝ) where
  carrier := lieAlg S
  zero_mem' := zero_mem_lieAlg hS
  add_mem' := fun hX hY => add_mem_lieAlg hS hX hY
  smul_mem' := fun c _ hX => smul_mem_lieAlg hS c hX

lemma ad_mem_lieAlg {S : Set (Matrix ι ι ℝ)} (hS : IsClosedMatGroup S)
    {g X : Matrix ι ι ℝ} (hg : g ∈ S) (hX : X ∈ lieAlg S) :
    g * X * g⁻¹ ∈ lieAlg S := by
  intro t
  have hu : IsUnit g := (hS.inv_mem g hg).1
  have h1 : t • (g * X * g⁻¹) = g * (t • X) * g⁻¹ := by
    rw [← smul_mul_assoc, ← mul_smul_comm]
  rw [h1, Matrix.exp_conj g (t • X) hu]
  exact hS.mul_mem _ (hS.mul_mem _ hg _ (hX t)) _ (hS.inv_mem g hg).2

set_option backward.isDefEq.respectTransparency false in
lemma bracket_mem_lieAlg {S : Set (Matrix ι ι ℝ)} (hS : IsClosedMatGroup S)
    {X Y : Matrix ι ι ℝ} (hX : X ∈ lieAlg S) (hY : Y ∈ lieAlg S) :
    X * Y - Y * X ∈ lieAlg S := by
  open scoped Matrix.Norms.Frobenius in
  exact bracket_mem_lieAlgA (isClosedUnitGroup_of_mat hS) hX hY

set_option backward.isDefEq.respectTransparency false in
theorem subset_of_exp_lieAlg_subset {S : Set (Matrix ι ι ℝ)}
    (hS : IsClosedMatGroup S) (hConn : IsConnected S)
    (L : Set (Matrix ι ι ℝ))
    (hL1 : (1 : Matrix ι ι ℝ) ∈ L)
    (hLmul : ∀ A ∈ L, ∀ B ∈ L, A * B ∈ L)
    (hLinv : ∀ A ∈ L, A⁻¹ ∈ L)
    (hExp : ∀ X ∈ lieAlg S, NormedSpace.exp X ∈ L) :
    S ⊆ L := by
  open scoped Matrix.Norms.Frobenius in
  exact subset_of_exp_lieAlg_subsetA (isClosedUnitGroup_of_mat hS) hConn L hL1 hLmul
    (fun A hA => by rw [← Matrix.nonsing_inv_eq_ringInverse]; exact hLinv A hA) hExp

set_option backward.isDefEq.respectTransparency false in
lemma exp_smul_of_sq_eq_neg_proj {A P : Matrix ι ι ℝ}
    (hP : P * P = P) (hPA : P * A = A) (hAP : A * P = A) (hA2 : A * A = -P) (t : ℝ) :
    NormedSpace.exp (t • A) = (1 - P) + Real.cos t • P + Real.sin t • A := by
  open scoped Matrix.Norms.Frobenius in
  exact exp_smul_of_sq_eq_neg_projA hP hPA hAP hA2 t

lemma exp_pi_of_sq_eq_neg_proj {A P : Matrix ι ι ℝ}
    (hP : P * P = P) (hPA : P * A = A) (hAP : A * P = A) (hA2 : A * A = -P) :
    NormedSpace.exp (Real.pi • A) = 1 - (2 : ℝ) • P := by
  rw [exp_smul_of_sq_eq_neg_proj hP hPA hAP hA2 Real.pi, Real.cos_pi, Real.sin_pi]
  ext i j
  simp
  ring

/-- Every compact matrix subgroup admits a symmetric positive definite invariant bilinear form. -/
theorem exists_invariant_posdef_matrix {S : Set (Matrix ι ι ℝ)}
    (hS : IsClosedMatGroup S) (hComp : IsCompact S) :
    ∃ P : Matrix ι ι ℝ,
      Pᵀ = P ∧
      (∀ v : ι → ℝ, v ≠ 0 → 0 < dotProduct v (P *ᵥ v)) ∧
      (∀ g ∈ S, gᵀ * P * g = P) := by
  set_option backward.isDefEq.respectTransparency false in
  open scoped Matrix.Norms.Frobenius in
  haveI : CompactSpace {M : Matrix ι ι ℝ // M ∈ S} := isCompact_iff_compactSpace.mp hComp
  letI : Group {M : Matrix ι ι ℝ // M ∈ S} :=
    { one := ⟨1, hS.one_mem⟩
      mul := fun a b => ⟨a.1 * b.1, hS.mul_mem a.1 a.2 b.1 b.2⟩
      inv := fun a => ⟨a.1⁻¹, (hS.inv_mem a.1 a.2).2⟩
      mul_assoc := fun a b c => Subtype.ext (mul_assoc a.1 b.1 c.1)
      one_mul := fun a => Subtype.ext (one_mul a.1)
      mul_one := fun a => Subtype.ext (mul_one a.1)
      inv_mul_cancel := fun a => Subtype.ext <|
        Matrix.nonsing_inv_mul a.1 ((Matrix.isUnit_iff_isUnit_det _).mp (hS.inv_mem a.1 a.2).1) }
  have hinv_cont : Continuous (fun a : {M : Matrix ι ι ℝ // M ∈ S} => a⁻¹) := by
    refine Continuous.subtype_mk ?_ _
    have hdet_ne : ∀ a : {M : Matrix ι ι ℝ // M ∈ S}, a.1.det ≠ 0 := fun a =>
      isUnit_iff_ne_zero.mp ((Matrix.isUnit_iff_isUnit_det _).mp (hS.inv_mem a.1 a.2).1)
    have hfun : (fun a : {M : Matrix ι ι ℝ // M ∈ S} => a.1⁻¹) =
        fun a => a.1.det⁻¹ • a.1.adjugate := by
      ext a i j
      rw [Matrix.inv_def, Ring.inverse_eq_inv']
    rw [hfun]
    exact (continuous_subtype_val.matrix_det.inv₀ hdet_ne).smul continuous_subtype_val.matrix_adjugate
  haveI : IsTopologicalGroup {M : Matrix ι ι ℝ // M ∈ S} :=
    { continuous_mul := Continuous.subtype_mk
        ((continuous_subtype_val.comp continuous_fst).mul
          (continuous_subtype_val.comp continuous_snd)) _
      continuous_inv := hinv_cont }
  letI : MeasurableSpace {M : Matrix ι ι ℝ // M ∈ S} := borel _
  haveI : BorelSpace {M : Matrix ι ι ℝ // M ∈ S} := ⟨rfl⟩
  let μ : MeasureTheory.Measure {M : Matrix ι ι ℝ // M ∈ S} := MeasureTheory.Measure.haar
  let F : {M : Matrix ι ι ℝ // M ∈ S} → Matrix ι ι ℝ := fun g => (g⁻¹.1)ᵀ * g⁻¹.1
  have hF_cont : Continuous F := by
    have h1 : Continuous (fun g : {M : Matrix ι ι ℝ // M ∈ S} => g⁻¹.1) :=
      continuous_subtype_val.comp continuous_inv
    exact h1.matrix_transpose.mul h1
  let P : Matrix ι ι ℝ := ∫ g, F g ∂μ
  have hF_int : MeasureTheory.Integrable F μ := hF_cont.integrable_of_hasCompactSupport
    (HasCompactSupport.of_compactSpace F)
  refine ⟨P, ?_, ?_, ?_⟩
  · let trMap : Matrix ι ι ℝ →L[ℝ] Matrix ι ι ℝ :=
      ({ toFun := Matrix.transpose
         map_add' := Matrix.transpose_add
         map_smul' := Matrix.transpose_smul } :
        Matrix ι ι ℝ →ₗ[ℝ] Matrix ι ι ℝ).toContinuousLinearMap
    have htr : Pᵀ = ∫ g, (F g)ᵀ ∂μ := by
      simpa [P, trMap] using (trMap.integral_comp_comm hF_int).symm
    rw [htr]
    congr 1
    funext g
    simp [F, Matrix.transpose_mul, Matrix.transpose_transpose]
  · intro v hv
    let evalMap : Matrix ι ι ℝ →L[ℝ] ℝ :=
      ({ toFun := fun M => dotProduct v (M *ᵥ v)
         map_add' := fun A B => by simp [Matrix.add_mulVec, dotProduct_add]
         map_smul' := fun c A => by simp [Matrix.smul_mulVec, dotProduct_smul] } :
        Matrix ι ι ℝ →ₗ[ℝ] ℝ).toContinuousLinearMap
    have hev : dotProduct v (P *ᵥ v) = ∫ g, dotProduct v (F g *ᵥ v) ∂μ := by
      simpa [P, evalMap] using (evalMap.integral_comp_comm hF_int).symm
    rw [hev]
    have hdot : ∀ g : {M : Matrix ι ι ℝ // M ∈ S},
        dotProduct v (F g *ᵥ v) = dotProduct (g⁻¹.1 *ᵥ v) (g⁻¹.1 *ᵥ v) := fun g => by
      dsimp only [F]
      rw [← Matrix.mulVec_mulVec, Matrix.dotProduct_mulVec, Matrix.vecMul_transpose]
    have hφ_eq : (fun g => dotProduct v (F g *ᵥ v)) =
        fun g => dotProduct (g⁻¹.1 *ᵥ v) (g⁻¹.1 *ᵥ v) := funext hdot
    rw [hφ_eq]
    have hφ_cont : Continuous (fun g : {M : Matrix ι ι ℝ // M ∈ S} =>
        dotProduct (g⁻¹.1 *ᵥ v) (g⁻¹.1 *ᵥ v)) :=
      (evalMap.continuous.comp hF_cont).congr (fun g => hdot g)
    have hφ_nonneg : 0 ≤ fun g : {M : Matrix ι ι ℝ // M ∈ S} =>
        dotProduct (g⁻¹.1 *ᵥ v) (g⁻¹.1 *ᵥ v) := fun g =>
      Finset.sum_nonneg fun i _ => mul_self_nonneg _
    have hφ_int : MeasureTheory.Integrable
        (fun g : {M : Matrix ι ι ℝ // M ∈ S} => dotProduct (g⁻¹.1 *ᵥ v) (g⁻¹.1 *ᵥ v)) μ :=
      hφ_cont.integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
    rw [MeasureTheory.integral_pos_iff_support_of_nonneg hφ_nonneg hφ_int]
    have h1_pos : 0 < dotProduct ((1 : {M : Matrix ι ι ℝ // M ∈ S})⁻¹.1 *ᵥ v)
        ((1 : {M : Matrix ι ι ℝ // M ∈ S})⁻¹.1 *ᵥ v) := by
      have h1v : (1 : {M : Matrix ι ι ℝ // M ∈ S})⁻¹.1 *ᵥ v = v := by
        change (1 : Matrix ι ι ℝ)⁻¹ *ᵥ v = v
        simp
      rw [h1v]
      obtain ⟨i, hi⟩ : ∃ i, v i ≠ 0 := Function.ne_iff.mp hv
      exact Finset.sum_pos' (fun j _ => mul_self_nonneg (v j))
        ⟨i, Finset.mem_univ i, mul_self_pos.mpr hi⟩
    have hopen : IsOpen (Function.support fun g : {M : Matrix ι ι ℝ // M ∈ S} =>
        dotProduct (g⁻¹.1 *ᵥ v) (g⁻¹.1 *ᵥ v)) :=
      isOpen_ne_fun hφ_cont continuous_const
    exact hopen.measure_pos μ ⟨1, h1_pos.ne'⟩
  · intro g hg
    let h : {M : Matrix ι ι ℝ // M ∈ S} := ⟨g, hg⟩
    let conjMap : Matrix ι ι ℝ →L[ℝ] Matrix ι ι ℝ :=
      ({ toFun := fun M => gᵀ * M * g
         map_add' := fun A B => by rw [Matrix.mul_add, Matrix.add_mul]
         map_smul' := fun c A => by simp } :
        Matrix ι ι ℝ →ₗ[ℝ] Matrix ι ι ℝ).toContinuousLinearMap
    have hconj : gᵀ * P * g = ∫ x, gᵀ * F x * g ∂μ := by
      simpa [P, conjMap] using (conjMap.integral_comp_comm hF_int).symm
    rw [hconj]
    have hsub : ∀ x : {M : Matrix ι ι ℝ // M ∈ S}, gᵀ * F x * g = F (h⁻¹ * x) := by
      intro x
      have hinv_eq : (h⁻¹ * x)⁻¹.1 = x⁻¹.1 * g := by
        have : (h⁻¹ * x)⁻¹ = x⁻¹ * h := by group
        rw [this]
        rfl
      simp only [F, hinv_eq, Matrix.transpose_mul, mul_assoc]
    simp_rw [hsub]
    exact MeasureTheory.integral_mul_left_eq_self F h⁻¹

end MatrixSpecialization

end PC007068Lie

end

section
open scoped BigOperators Matrix

namespace PC007068Comm

structure IsTransitiveOrthGroup (d : ℕ) (H : Set (Matrix (Fin d) (Fin d) ℝ)) : Prop where
  one_mem : (1 : Matrix (Fin d) (Fin d) ℝ) ∈ H
  mul_mem : ∀ A ∈ H, ∀ B ∈ H, A * B ∈ H
  orth : ∀ A ∈ H, Aᵀ * A = 1
  inv_mem : ∀ A ∈ H, Aᵀ ∈ H
  transitive : ∀ u v : Fin d → ℝ, dotProduct u u = 1 → dotProduct v v = 1 →
    ∃ A ∈ H, A *ᵥ u = v

def commutant {d : ℕ} (H : Set (Matrix (Fin d) (Fin d) ℝ)) :
    Submodule ℝ (Matrix (Fin d) (Fin d) ℝ) where
  carrier := {f | ∀ A ∈ H, A * f = f * A}
  add_mem' := fun hf hg A hA => by rw [Matrix.mul_add, Matrix.add_mul, hf A hA, hg A hA]
  zero_mem' := fun A _ => by simp
  smul_mem' := fun c _ hf A hA => by rw [Matrix.mul_smul, Matrix.smul_mul, hf A hA]

section BasicCommutant

variable {d : ℕ} {H : Set (Matrix (Fin d) (Fin d) ℝ)}

lemma commutant_one_mem : (1 : Matrix (Fin d) (Fin d) ℝ) ∈ commutant H := by
  intro A _
  simp

lemma commutant_mul_mem {f g : Matrix (Fin d) (Fin d) ℝ}
    (hf : f ∈ commutant H) (hg : g ∈ commutant H) : f * g ∈ commutant H := by
  intro A hA
  rw [← Matrix.mul_assoc, hf A hA, Matrix.mul_assoc, hg A hA, ← Matrix.mul_assoc]

lemma commutant_transpose_mem (hH : IsTransitiveOrthGroup d H)
    {f : Matrix (Fin d) (Fin d) ℝ} (hf : f ∈ commutant H) : fᵀ ∈ commutant H := by
  intro A hA
  have h1 : Aᵀ * f = f * Aᵀ := hf Aᵀ (hH.inv_mem A hA)
  have h2 := congrArg Matrix.transpose h1
  simpa [Matrix.transpose_mul, Matrix.transpose_transpose] using h2.symm

lemma dotProduct_self_eq_zero_iff {n : ℕ} (v : Fin n → ℝ) :
    dotProduct v v = 0 ↔ v = 0 := by
  constructor
  · intro h
    ext i
    have hnonneg : ∀ j ∈ Finset.univ, 0 ≤ v j * v j := fun j _ => mul_self_nonneg (v j)
    have h0 : v i * v i = 0 := (Finset.sum_eq_zero_iff_of_nonneg hnonneg).mp h i (Finset.mem_univ i)
    exact mul_self_eq_zero.mp h0
  · rintro rfl
    simp

lemma dotProduct_self_pos_of_ne_zero {n : ℕ} {v : Fin n → ℝ} (hv : v ≠ 0) :
    0 < dotProduct v v := by
  obtain ⟨i, hi⟩ := Function.ne_iff.mp hv
  exact Finset.sum_pos' (fun j _ => mul_self_nonneg (v j))
    ⟨i, Finset.mem_univ i, mul_self_pos.mpr hi⟩

lemma dotProduct_mulVec_left {n : ℕ} (A : Matrix (Fin n) (Fin n) ℝ) (u v : Fin n → ℝ) :
    dotProduct (A *ᵥ u) v = dotProduct u (Aᵀ *ᵥ v) := by
  rw [dotProduct_comm, Matrix.dotProduct_mulVec, ← Matrix.mulVec_transpose, dotProduct_comm]

lemma dotProduct_orth_mulVec {A : Matrix (Fin d) (Fin d) ℝ} (hA : Aᵀ * A = 1)
    (u v : Fin d → ℝ) : dotProduct (A *ᵥ u) (A *ᵥ v) = dotProduct u v := by
  rw [dotProduct_mulVec_left, Matrix.mulVec_mulVec, hA, Matrix.one_mulVec]

lemma eq_zero_of_symm_quadratic_zero {M : Matrix (Fin d) (Fin d) ℝ}
    (hSym : Mᵀ = M) (hQ : ∀ v : Fin d → ℝ, dotProduct v (M *ᵥ v) = 0) : M = 0 := by
  have hbil : ∀ u v : Fin d → ℝ, dotProduct u (M *ᵥ v) = 0 := by
    intro u v
    have h1 := hQ (u + v)
    have h2 := hQ u
    have h3 := hQ v
    have hsym_uv : dotProduct v (M *ᵥ u) = dotProduct u (M *ᵥ v) := by
      rw [dotProduct_comm, dotProduct_mulVec_left, hSym]
    simp only [Matrix.mulVec_add, add_dotProduct, dotProduct_add] at h1
    linarith
  ext i j
  have h := hbil (Pi.single i 1) (Pi.single j 1)
  simpa [Matrix.mulVec_single, dotProduct_single] using h

lemma commutant_mul_transpose_eq_smul (hd : 2 ≤ d) (hH : IsTransitiveOrthGroup d H)
    {f : Matrix (Fin d) (Fin d) ℝ} (hf : f ∈ commutant H) :
    fᵀ * f = ((1 / (d : ℝ)) * Matrix.trace (fᵀ * f)) • 1 ∧
    f * fᵀ = ((1 / (d : ℝ)) * Matrix.trace (fᵀ * f)) • 1 := by
  have haux : ∀ g ∈ commutant H,
      gᵀ * g = ((1 / (d : ℝ)) * Matrix.trace (gᵀ * g)) • 1 := by
    intro g hg
    let e0 : Fin d → ℝ := Pi.single ⟨0, by omega⟩ 1
    have he0 : dotProduct e0 e0 = 1 := by simp [e0]
    let c : ℝ := dotProduct (g *ᵥ e0) (g *ᵥ e0)
    have hunit : ∀ u : Fin d → ℝ, dotProduct u u = 1 → dotProduct (g *ᵥ u) (g *ᵥ u) = c := by
      intro u hu
      obtain ⟨A, hA, hAu⟩ := hH.transitive e0 u he0 hu
      rw [← hAu, Matrix.mulVec_mulVec, ← hg A hA, ← Matrix.mulVec_mulVec,
        dotProduct_orth_mulVec (hH.orth A hA)]
    have hall : ∀ v : Fin d → ℝ, dotProduct (g *ᵥ v) (g *ᵥ v) = c * dotProduct v v := by
      intro v
      by_cases hv : v = 0
      · subst hv; simp
      · have hpos : 0 < dotProduct v v := dotProduct_self_pos_of_ne_zero hv
        let r : ℝ := Real.sqrt (dotProduct v v)
        have hr_pos : 0 < r := Real.sqrt_pos.mpr hpos
        have hr_sq : r * r = dotProduct v v := Real.mul_self_sqrt hpos.le
        let u : Fin d → ℝ := r⁻¹ • v
        have hu : dotProduct u u = 1 := by
          simp only [u, smul_dotProduct, dotProduct_smul, smul_eq_mul]
          rw [← hr_sq]
          field_simp [hr_pos.ne']
        have hgu := hunit u hu
        simp only [u, Matrix.mulVec_smul, smul_dotProduct, dotProduct_smul, smul_eq_mul] at hgu
        have h1 : dotProduct (g *ᵥ v) (g *ᵥ v) = r * r * (r⁻¹ * (r⁻¹ * dotProduct (g *ᵥ v) (g *ᵥ v))) := by
          field_simp [hr_pos.ne']
        rw [h1, hgu, hr_sq, mul_comm]
    have hM_zero : gᵀ * g - c • 1 = 0 := by
      apply eq_zero_of_symm_quadratic_zero
      · simp [Matrix.transpose_sub, Matrix.transpose_mul, Matrix.transpose_smul]
      · intro v
        rw [Matrix.sub_mulVec, dotProduct_sub, Matrix.smul_mulVec, Matrix.one_mulVec,
          dotProduct_smul, smul_eq_mul, ← Matrix.mulVec_mulVec, ← dotProduct_mulVec_left]
        have h1 := hall v
        linarith
    have hge : gᵀ * g = c • 1 := sub_eq_zero.mp hM_zero
    have htr := congrArg Matrix.trace hge
    simp only [Matrix.trace_smul, Matrix.trace_one, Fintype.card_fin, smul_eq_mul] at htr
    have hd_pos : (0 : ℝ) < (d : ℝ) := by positivity
    have hc : c = (1 / (d : ℝ)) * Matrix.trace (gᵀ * g) := by
      rw [htr]
      field_simp [hd_pos.ne']
    exact hge.trans (by rw [hc])
  have h1 := haux f hf
  have h2 := haux fᵀ (commutant_transpose_mem hH hf)
  rw [Matrix.transpose_transpose, Matrix.trace_mul_comm] at h2
  exact ⟨h1, h2⟩

end BasicCommutant

/-- Generic Gram-Schmidt orthonormal basis for a submodule with a positive definite symmetric
bilinear form `B` (works cleanly on matrices and vectors with zero typeclass friction). -/
lemma exists_orthonormal_basis_of_bilinear {V : Type*} [AddCommGroup V] [Module ℝ V]
    [FiniteDimensional ℝ V]
    (B : V → V → ℝ)
    (hB_add_left : ∀ x y z, B (x + y) z = B x z + B y z)
    (hB_smul_left : ∀ c x y, B (c • x) y = c * B x y)
    (hB_symm : ∀ x y, B x y = B y x)
    (hB_pos : ∀ x, x ≠ 0 → 0 < B x x)
    (S : Submodule ℝ V) :
    ∃ (r : ℕ) (e : Fin r → V),
      (∀ i, e i ∈ S) ∧
      (∀ i j, B (e i) (e j) = if i = j then 1 else 0) ∧
      (∀ x ∈ S, x = ∑ i : Fin r, B (e i) x • e i) := by
  have hB_add_right : ∀ x y z, B x (y + z) = B x y + B x z := fun x y z => by
    rw [hB_symm, hB_add_left, hB_symm, hB_symm z x]
  have hB_smul_right : ∀ c x y, B x (c • y) = c * B x y := fun c x y => by
    rw [hB_symm, hB_smul_left, hB_symm]
  have hB_zero_left : ∀ y, B 0 y = 0 := fun y => by
    have := hB_smul_left 0 0 y
    simpa using this
  have hB_zero_right : ∀ x, B x 0 = 0 := fun x => by rw [hB_symm, hB_zero_left]
  have hB_sub_left : ∀ x y z, B (x - y) z = B x z - B y z := fun x y z => by
    rw [sub_eq_add_neg, hB_add_left, ← neg_one_smul ℝ y, hB_smul_left]; ring
  have hB_sub_right : ∀ x y z, B x (y - z) = B x y - B x z := fun x y z => by
    rw [hB_symm, hB_sub_left, hB_symm, hB_symm z x]
  -- Induction on n = finrank ℝ S
  suffices ∀ n : ℕ, ∀ T : Submodule ℝ V, Module.finrank ℝ T = n →
      ∃ (e : Fin n → V),
        (∀ i, e i ∈ T) ∧
        (∀ i j, B (e i) (e j) = if i = j then 1 else 0) ∧
        (∀ x ∈ T, x = ∑ i : Fin n, B (e i) x • e i) by
    obtain ⟨e, he1, he2, he3⟩ := this (Module.finrank ℝ S) S rfl
    exact ⟨Module.finrank ℝ S, e, he1, he2, he3⟩
  intro n
  induction n with
  | zero =>
    intro T hT
    refine ⟨Fin.elim0, fun i => i.elim0, fun i => i.elim0, ?_⟩
    intro x hx
    have hbot : T = ⊥ := Submodule.finrank_eq_zero.mp hT
    rw [hbot, Submodule.mem_bot] at hx
    simp [hx]
  | succ k ih =>
    intro T hT
    have hT_ne : T ≠ ⊥ := by
      intro hbot
      rw [hbot, finrank_bot] at hT
      omega
    obtain ⟨v0, hv0_mem, hv0_ne⟩ := Submodule.exists_mem_ne_zero_of_ne_bot hT_ne
    let norm0 : ℝ := Real.sqrt (B v0 v0)
    have hpos0 : 0 < B v0 v0 := hB_pos v0 hv0_ne
    have hnorm0_pos : 0 < norm0 := Real.sqrt_pos.mpr hpos0
    let u0 : V := norm0⁻¹ • v0
    have hu0_mem : u0 ∈ T := T.smul_mem _ hv0_mem
    have hu0_norm : B u0 u0 = 1 := by
      rw [hB_smul_left, hB_smul_right]
      have hsq : norm0 * norm0 = B v0 v0 := Real.mul_self_sqrt hpos0.le
      rw [← hsq]
      field_simp [hnorm0_pos.ne']
    -- Orthogonal complement T' = {x ∈ T | B u0 x = 0}
    let φ : T →ₗ[ℝ] ℝ :=
      { toFun := fun x => B u0 x.1
        map_add' := fun x y => hB_add_right u0 x.1 y.1
        map_smul' := fun c x => by simpa using hB_smul_right c u0 x.1 }
    let T' : Submodule ℝ V := (LinearMap.ker φ).map T.subtype
    have hT'_mem : ∀ x, x ∈ T' ↔ x ∈ T ∧ B u0 x = 0 := by
      intro x
      constructor
      · rintro ⟨⟨y, hy⟩, hker, rfl⟩
        exact ⟨hy, hker⟩
      · rintro ⟨hx, h0⟩
        exact ⟨⟨x, hx⟩, h0, rfl⟩
    have hφ_surj : LinearMap.range φ = ⊤ := by
      rw [Submodule.eq_top_iff']
      intro c
      refine ⟨c • ⟨u0, hu0_mem⟩, ?_⟩
      change B u0 (c • u0) = c
      rw [hB_smul_right, hu0_norm, mul_one]
    have hker_rank : Module.finrank ℝ (LinearMap.ker φ) = k := by
      have hrt := LinearMap.finrank_range_add_finrank_ker φ
      rw [hφ_surj, finrank_top, Module.finrank_self, hT] at hrt
      omega
    have hT'_rank : Module.finrank ℝ T' = k := by
      rw [Submodule.finrank_map_subtype_eq, hker_rank]
    obtain ⟨e', he'_mem, he'_orth, he'_repr⟩ := ih T' hT'_rank
    let e : Fin (k + 1) → V := Fin.cons u0 e'
    refine ⟨e, ?_, ?_, ?_⟩
    · intro i
      refine Fin.cases hu0_mem (fun j => ((hT'_mem _).mp (he'_mem j)).1) i
    · intro i j
      refine Fin.cases ?_ (fun i' => ?_) i
      · refine Fin.cases ?_ (fun j' => ?_) j
        · simp [e, hu0_norm]
        · simp only [e, Fin.cons_zero, Fin.cons_succ, (Fin.succ_ne_zero j').symm, ↓reduceIte]
          exact ((hT'_mem _).mp (he'_mem j')).2
      · refine Fin.cases ?_ (fun j' => ?_) j
        · simp only [e, Fin.cons_zero, Fin.cons_succ, Fin.succ_ne_zero, ↓reduceIte]
          rw [hB_symm]
          exact ((hT'_mem _).mp (he'_mem i')).2
        · simp only [e, Fin.cons_succ, Fin.succ_inj]
          exact he'_orth i' j'
    · intro x hx
      let y : V := x - B u0 x • u0
      have hy_mem : y ∈ T' := by
        rw [hT'_mem]
        refine ⟨T.sub_mem hx (T.smul_mem _ hu0_mem), ?_⟩
        rw [hB_sub_right, hB_smul_right, hu0_norm, mul_one, sub_self]
      have hy_repr := he'_repr y hy_mem
      have hBy : ∀ j : Fin k, B (e' j) y = B (e' j) x := by
        intro j
        rw [hB_sub_right, hB_smul_right, hB_symm (e' j) u0, ((hT'_mem _).mp (he'_mem j)).2,
          mul_zero, sub_zero]
      rw [Fin.sum_univ_succ]
      simp only [e, Fin.cons_zero, Fin.cons_succ]
      calc x = B u0 x • u0 + y := (add_sub_cancel _ _).symm
        _ = B u0 x • u0 + ∑ j : Fin k, B (e' j) y • e' j := by rw [← hy_repr]
        _ = B u0 x • u0 + ∑ j : Fin k, B (e' j) x • e' j := by
            congr 1
            exact Finset.sum_congr rfl fun j _ => by rw [hBy j]

structure CommutantDecomp (d : ℕ) (H : Set (Matrix (Fin d) (Fin d) ℝ)) where
  dimD : ℕ
  hdimD : 1 ≤ dimD
  k : ℕ
  hk : 1 ≤ k
  hdk : d = k * dimD
  E : Fin dimD → Matrix (Fin d) (Fin d) ℝ
  E_mem : ∀ r, E r ∈ commutant H
  E_zero : E ⟨0, hdimD⟩ = 1
  E_orth_left : ∀ r s, (E r)ᵀ * E s + (E s)ᵀ * E r = (if r = s then (2 : ℝ) else 0) • 1
  E_orth_right : ∀ r s, E r * (E s)ᵀ + E s * (E r)ᵀ = (if r = s then (2 : ℝ) else 0) • 1
  E_skew : ∀ r : Fin dimD, r.val ≠ 0 → (E r)ᵀ = -(E r) ∧ E r * E r = -1
  E_repr : ∀ f ∈ commutant H, f = ∑ r : Fin dimD, ((1 / (d : ℝ)) * Matrix.trace ((E r)ᵀ * f)) • E r
  y : Fin k → (Fin d → ℝ)
  y_unit : ∀ a, dotProduct (y a) (y a) = 1
  y_orth : ∀ a b r s, a ≠ b → dotProduct (E r *ᵥ y a) (E s *ᵥ y b) = 0
  P : Fin k → Matrix (Fin d) (Fin d) ℝ
  P_def : ∀ a, P a = ∑ r : Fin dimD, Matrix.of (fun i j => (E r *ᵥ y a) i * (E r *ᵥ y a) j)
  P_symm : ∀ a, (P a)ᵀ = P a
  P_idem : ∀ a, P a * P a = P a
  P_orth : ∀ a b, a ≠ b → P a * P b = 0
  P_sum : ∑ a : Fin k, P a = 1
  P_comm : ∀ a f, f ∈ commutant H → P a * f = f * P a

section DecompConstruction

variable {d : ℕ} {H : Set (Matrix (Fin d) (Fin d) ℝ)}

lemma trace_transpose_mul_self_pos {f : Matrix (Fin d) (Fin d) ℝ} (hf : f ≠ 0) :
    0 < Matrix.trace (fᵀ * f) := by
  have htr : Matrix.trace (fᵀ * f) = ∑ i : Fin d, ∑ j : Fin d, f j i * f j i := by
    simp [Matrix.trace, Matrix.diag, Matrix.mul_apply]
  rw [htr]
  obtain ⟨j0, i0, hij⟩ : ∃ j0 i0, f j0 i0 ≠ 0 := by
    by_contra hall
    push_neg at hall
    exact hf (Matrix.ext hall)
  refine Finset.sum_pos' (fun i _ => Finset.sum_nonneg fun j _ => mul_self_nonneg _) ?_
  refine ⟨i0, Finset.mem_univ _, ?_⟩
  exact Finset.sum_pos' (fun j _ => mul_self_nonneg _)
    ⟨j0, Finset.mem_univ _, mul_self_pos.mpr hij⟩

lemma rankOne_mulVec (u v w : Fin d → ℝ) :
    Matrix.of (fun i j => u i * v j) *ᵥ w = dotProduct v w • u := by
  ext i
  simp [Matrix.mulVec, dotProduct, mul_comm, mul_left_comm, Finset.mul_sum]

lemma rankOne_mul_rankOne (u₁ v₁ u₂ v₂ : Fin d → ℝ) :
    Matrix.of (fun i j => u₁ i * v₁ j) * Matrix.of (fun i j => u₂ i * v₂ j) =
      dotProduct v₁ u₂ • Matrix.of (fun i j => u₁ i * v₂ j) := by
  ext i j
  simp [Matrix.mul_apply, dotProduct, Finset.sum_mul, Finset.mul_sum, mul_assoc, mul_left_comm,
    mul_comm]

lemma trace_rankOne_mul (u v : Fin d → ℝ) (f : Matrix (Fin d) (Fin d) ℝ) :
    Matrix.trace (Matrix.of (fun i j => u i * v j) * f) = dotProduct v (f *ᵥ u) := by
  simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, Matrix.of_apply, dotProduct,
    Matrix.mulVec]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun j _ => ?_
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun i _ => by ring

theorem exists_commutantDecomp (hd : 2 ≤ d) (hH : IsTransitiveOrthGroup d H) :
    Nonempty (CommutantDecomp d H) := by
  have hd_pos : (0 : ℝ) < (d : ℝ) := by positivity
  -- Inner product on Matrix (Fin d) (Fin d) ℝ
  let B : Matrix (Fin d) (Fin d) ℝ → Matrix (Fin d) (Fin d) ℝ → ℝ :=
    fun f g => (1 / (d : ℝ)) * Matrix.trace (fᵀ * g)
  have hB_add_left : ∀ x y z, B (x + y) z = B x z + B y z := fun x y z => by
    simp [B, Matrix.transpose_add, Matrix.add_mul, mul_add]
  have hB_smul_left : ∀ c x y, B (c • x) y = c * B x y := fun c x y => by
    simp [B, Matrix.transpose_smul, Matrix.smul_mul]; ring
  have hB_symm : ∀ x y, B x y = B y x := fun x y => by
    simp only [B]
    congr 1
    rw [← Matrix.trace_transpose, Matrix.transpose_mul, Matrix.transpose_transpose]
  have hB_pos : ∀ x, x ≠ 0 → 0 < B x x := fun x hx =>
    mul_pos (by positivity) (trace_transpose_mul_self_pos hx)
  -- Submodule K = {f ∈ commutant H | trace f = 0}
  let K : Submodule ℝ (Matrix (Fin d) (Fin d) ℝ) :=
    { carrier := {f | f ∈ commutant H ∧ Matrix.trace f = 0}
      zero_mem' := ⟨(commutant H).zero_mem, by simp⟩
      add_mem' := fun ha hb => ⟨(commutant H).add_mem ha.1 hb.1, by simp [ha.2, hb.2]⟩
      smul_mem' := fun c _ ha => ⟨(commutant H).smul_mem c ha.1, by simp [ha.2]⟩ }
  obtain ⟨r, eK, heK_mem, heK_orth, heK_repr⟩ :=
    exists_orthonormal_basis_of_bilinear B hB_add_left hB_smul_left hB_symm hB_pos K
  let dimD : ℕ := r + 1
  have hdimD : 1 ≤ dimD := Nat.succ_le_succ (Nat.zero_le r)
  let E : Fin dimD → Matrix (Fin d) (Fin d) ℝ := Fin.cons 1 eK
  have hE_mem : ∀ i : Fin dimD, E i ∈ commutant H := fun i =>
    Fin.cases commutant_one_mem (fun j => (heK_mem j).1) i
  have hE_zero : E ⟨0, hdimD⟩ = 1 := rfl
  have hB_one_one : B 1 1 = 1 := by
    simp only [B, Matrix.transpose_one, one_mul, Matrix.trace_one, Fintype.card_fin]
    field_simp [hd_pos.ne']
  have hE_B : ∀ i j : Fin dimD, B (E i) (E j) = if i = j then 1 else 0 := by
    intro i j
    refine Fin.cases ?_ (fun i' => ?_) i
    · refine Fin.cases ?_ (fun j' => ?_) j
      · simp [E, hB_one_one]
      · simp only [E, Fin.cons_zero, Fin.cons_succ, (Fin.succ_ne_zero j').symm, ↓reduceIte, B,
          Matrix.transpose_one, one_mul, (heK_mem j').2, mul_zero]
    · refine Fin.cases ?_ (fun j' => ?_) j
      · simp only [E, Fin.cons_zero, Fin.cons_succ, Fin.succ_ne_zero, ↓reduceIte]
        rw [hB_symm]
        simp [B, (heK_mem i').2]
      · simp only [E, Fin.cons_succ, Fin.succ_inj]
        exact heK_orth i' j'
  have hE_repr : ∀ f ∈ commutant H, f = ∑ i : Fin dimD, B (E i) f • E i := by
    intro f hf
    let c0 : ℝ := (1 / (d : ℝ)) * Matrix.trace f
    have hBf : B 1 f = c0 := by simp [B, c0, Matrix.transpose_one]
    let g : Matrix (Fin d) (Fin d) ℝ := f - c0 • 1
    have hg_K : g ∈ K := by
      refine ⟨(commutant H).sub_mem hf ((commutant H).smul_mem c0 commutant_one_mem), ?_⟩
      simp only [g, Matrix.trace_sub, Matrix.trace_smul, Matrix.trace_one, Fintype.card_fin,
        smul_eq_mul, c0]
      field_simp [hd_pos.ne']
      ring
    have hg_repr := heK_repr g hg_K
    have hBeK : ∀ j : Fin r, B (eK j) g = B (eK j) f := by
      intro j
      have h1 : B (eK j) 1 = 0 := by
        rw [hB_symm]
        simp [B, (heK_mem j).2]
      have hsub : B (eK j) (f - c0 • 1) = B (eK j) f - c0 * B (eK j) 1 := by
        rw [hB_symm, sub_eq_add_neg, hB_add_left, ← neg_one_smul ℝ (c0 • (1 : Matrix _ _ ℝ)),
          hB_smul_left, hB_smul_left, hB_symm f, hB_symm 1]
        ring
      rw [hsub, h1, mul_zero, sub_zero]
    rw [Fin.sum_univ_succ]
    simp only [E, Fin.cons_zero, Fin.cons_succ, hBf]
    calc f = c0 • 1 + g := (add_sub_cancel _ _).symm
      _ = c0 • 1 + ∑ j : Fin r, B (eK j) g • eK j := by rw [← hg_repr]
      _ = c0 • 1 + ∑ j : Fin r, B (eK j) f • eK j := by
          congr 1
          exact Finset.sum_congr rfl fun j _ => by rw [hBeK j]
  have hB_add_right : ∀ x y z, B x (y + z) = B x y + B x z := fun x y z => by
    rw [hB_symm, hB_add_left, hB_symm, hB_symm z x]
  have hE_orth_left : ∀ i j : Fin dimD,
      (E i)ᵀ * E j + (E j)ᵀ * E i = (if i = j then (2 : ℝ) else 0) • 1 := by
    intro i j
    have hsum := (commutant_mul_transpose_eq_smul hd hH ((commutant H).add_mem (hE_mem i) (hE_mem j))).1
    have hi := (commutant_mul_transpose_eq_smul hd hH (hE_mem i)).1
    have hj := (commutant_mul_transpose_eq_smul hd hH (hE_mem j)).1
    have hB_add : B (E i + E j) (E i + E j) = B (E i) (E i) + 2 * B (E i) (E j) + B (E j) (E j) := by
      rw [hB_add_left, hB_add_right, hB_add_right, hB_symm (E j) (E i)]
      ring
    have hL : (E i + E j)ᵀ * (E i + E j) =
        (E i)ᵀ * E i + ((E i)ᵀ * E j + (E j)ᵀ * E i) + (E j)ᵀ * E j := by
      simp [Matrix.transpose_add, Matrix.add_mul, Matrix.mul_add]
      abel
    have h1 : (E i)ᵀ * E i = B (E i) (E i) • 1 := hi
    have h2 : (E j)ᵀ * E j = B (E j) (E j) • 1 := hj
    have h3 : (E i + E j)ᵀ * (E i + E j) = B (E i + E j) (E i + E j) • 1 := hsum
    rw [hL, h1, h2, hB_add] at h3
    have hres : (E i)ᵀ * E j + (E j)ᵀ * E i = (2 * B (E i) (E j)) • 1 := by
      ext a b
      have hab := congrFun (congrFun h3 a) b
      simp only [Matrix.add_apply, Matrix.smul_apply, smul_eq_mul] at hab ⊢
      linarith
    rw [hres, hE_B i j]
    split_ifs <;> simp
  have hE_orth_right : ∀ i j : Fin dimD,
      E i * (E j)ᵀ + E j * (E i)ᵀ = (if i = j then (2 : ℝ) else 0) • 1 := by
    intro i j
    have hsum := (commutant_mul_transpose_eq_smul hd hH ((commutant H).add_mem (hE_mem i) (hE_mem j))).2
    have hi := (commutant_mul_transpose_eq_smul hd hH (hE_mem i)).2
    have hj := (commutant_mul_transpose_eq_smul hd hH (hE_mem j)).2
    have hB_add : B (E i + E j) (E i + E j) = B (E i) (E i) + 2 * B (E i) (E j) + B (E j) (E j) := by
      rw [hB_add_left, hB_add_right, hB_add_right, hB_symm (E j) (E i)]
      ring
    have hL : (E i + E j) * (E i + E j)ᵀ =
        E i * (E i)ᵀ + (E i * (E j)ᵀ + E j * (E i)ᵀ) + E j * (E j)ᵀ := by
      simp [Matrix.transpose_add, Matrix.add_mul, Matrix.mul_add]
      abel
    have h1 : E i * (E i)ᵀ = B (E i) (E i) • 1 := hi
    have h2 : E j * (E j)ᵀ = B (E j) (E j) • 1 := hj
    have h3 : (E i + E j) * (E i + E j)ᵀ = B (E i + E j) (E i + E j) • 1 := hsum
    rw [hL, h1, h2, hB_add] at h3
    have hres : E i * (E j)ᵀ + E j * (E i)ᵀ = (2 * B (E i) (E j)) • 1 := by
      ext a b
      have hab := congrFun (congrFun h3 a) b
      simp only [Matrix.add_apply, Matrix.smul_apply, smul_eq_mul] at hab ⊢
      linarith
    rw [hres, hE_B i j]
    split_ifs <;> simp
  have hE_skew : ∀ i : Fin dimD, i.val ≠ 0 → (E i)ᵀ = -(E i) ∧ E i * E i = -1 := by
    intro i hi
    have hne : (⟨0, hdimD⟩ : Fin dimD) ≠ i := fun heq => hi (congrArg Fin.val heq).symm
    have h0 := hE_orth_left ⟨0, hdimD⟩ i
    simp only [hE_zero, Matrix.transpose_one, one_mul, mul_one, hne, ↓reduceIte, zero_smul] at h0
    have htr : (E i)ᵀ = -(E i) := eq_neg_of_add_eq_zero_right h0
    have hsq0 := hE_orth_left i i
    simp only [↓reduceIte] at hsq0
    rw [htr, Matrix.neg_mul] at hsq0
    have hsq : E i * E i = -1 := by
      ext a b
      have hab := congrFun (congrFun hsq0 a) b
      simp only [Matrix.add_apply, Matrix.neg_apply, Matrix.smul_apply, smul_eq_mul] at hab ⊢
      linarith
    exact ⟨htr, hsq⟩
  -- Helper: ⟨E i *ᵥ v, E j *ᵥ v⟩ = δ_{ij} * ⟨v, v⟩
  have hEv_orth : ∀ (v : Fin d → ℝ) (i j : Fin dimD),
      dotProduct (E i *ᵥ v) (E j *ᵥ v) = (if i = j then 1 else 0) * dotProduct v v := by
    intro v i j
    have h1 : dotProduct (E i *ᵥ v) (E j *ᵥ v) = dotProduct v (((E i)ᵀ * E j) *ᵥ v) := by
      rw [dotProduct_mulVec_left, Matrix.mulVec_mulVec]
    have h2 : dotProduct (E j *ᵥ v) (E i *ᵥ v) = dotProduct v (((E j)ᵀ * E i) *ᵥ v) := by
      rw [dotProduct_mulVec_left, Matrix.mulVec_mulVec]
    have hsum : dotProduct (E i *ᵥ v) (E j *ᵥ v) + dotProduct (E j *ᵥ v) (E i *ᵥ v) =
        dotProduct v (((E i)ᵀ * E j + (E j)ᵀ * E i) *ᵥ v) := by
      rw [h1, h2, Matrix.add_mulVec, dotProduct_add]
    rw [dotProduct_comm (E j *ᵥ v), hE_orth_left i j, Matrix.smul_mulVec, Matrix.one_mulVec,
      dotProduct_smul, smul_eq_mul] at hsum
    split_ifs at hsum ⊢ <;> linarith
  -- Construct maximal orthogonal family of D-blocks by strong induction on remaining dimension
  have hblocks : ∃ (k : ℕ) (y : Fin k → (Fin d → ℝ)),
      (∀ a, dotProduct (y a) (y a) = 1) ∧
      (∀ a b i j, a ≠ b → dotProduct (E i *ᵥ y a) (E j *ᵥ y b) = 0) ∧
      (Submodule.span ℝ (Set.range fun p : Fin k × Fin dimD => E p.2 *ᵥ y p.1) = ⊤) := by
    suffices ∀ m : ℕ, ∀ (t : ℕ) (y : Fin t → (Fin d → ℝ)),
        (∀ a, dotProduct (y a) (y a) = 1) →
        (∀ a b i j, a ≠ b → dotProduct (E i *ᵥ y a) (E j *ᵥ y b) = 0) →
        d - Module.finrank ℝ (Submodule.span ℝ
          (Set.range fun p : Fin t × Fin dimD => E p.2 *ᵥ y p.1)) ≤ m →
        ∃ (k : ℕ) (y' : Fin k → (Fin d → ℝ)),
          (∀ a, dotProduct (y' a) (y' a) = 1) ∧
          (∀ a b i j, a ≠ b → dotProduct (E i *ᵥ y' a) (E j *ᵥ y' b) = 0) ∧
          (Submodule.span ℝ (Set.range fun p : Fin k × Fin dimD => E p.2 *ᵥ y' p.1) = ⊤) by
      exact this d 0 Fin.elim0 (fun a => a.elim0) (fun a => a.elim0) (Nat.sub_le d _)
    intro m
    induction m with
    | zero =>
      intro t y hy_u hy_o hle
      refine ⟨t, y, hy_u, hy_o, ?_⟩
      apply Submodule.eq_top_of_finrank_eq
      rw [Module.finrank_fin_fun]
      have hle_d : Module.finrank ℝ (Submodule.span ℝ
          (Set.range fun p : Fin t × Fin dimD => E p.2 *ᵥ y p.1)) ≤ d := by
        simpa [Module.finrank_fin_fun] using Submodule.finrank_le (Submodule.span ℝ
          (Set.range fun p : Fin t × Fin dimD => E p.2 *ᵥ y p.1))
      omega
    | succ m ih =>
      intro t y hy_u hy_o hle
      let S := Submodule.span ℝ (Set.range fun p : Fin t × Fin dimD => E p.2 *ᵥ y p.1)
      by_cases htop : S = ⊤
      · exact ⟨t, y, hy_u, hy_o, htop⟩
      · -- Find a unit vector w orthogonal to S
        obtain ⟨u, hu_not⟩ : ∃ u : Fin d → ℝ, u ∉ S := by
          by_contra hall
          push_neg at hall
          exact htop (Submodule.eq_top_iff'.mpr hall)
        let proj : Fin d → ℝ := ∑ a : Fin t, ∑ i : Fin dimD,
          dotProduct (E i *ᵥ y a) u • (E i *ᵥ y a)
        have hproj_mem : proj ∈ S :=
          S.sum_mem fun a _ => S.sum_mem fun i _ =>
            S.smul_mem _ (Submodule.subset_span ⟨(a, i), rfl⟩)
        let w : Fin d → ℝ := u - proj
        have hw_ne : w ≠ 0 := fun h0 => hu_not (sub_eq_zero.mp h0 ▸ hproj_mem)
        have hw_orth : ∀ (a : Fin t) (i : Fin dimD), dotProduct (E i *ᵥ y a) w = 0 := by
          intro a i
          simp only [w, dotProduct_sub, proj, dotProduct_sum, dotProduct_smul, smul_eq_mul]
          have hsum : ∑ b : Fin t, ∑ j : Fin dimD,
              dotProduct (E j *ᵥ y b) u * dotProduct (E i *ᵥ y a) (E j *ᵥ y b) =
              dotProduct (E i *ᵥ y a) u := by
            rw [Finset.sum_eq_single a]
            · rw [Finset.sum_eq_single i]
              · rw [hEv_orth, if_pos rfl, hy_u a, mul_one, mul_one]
              · intro j _ hji
                rw [hEv_orth, if_neg (Ne.symm hji), zero_mul, mul_zero]
              · intro hi; exact absurd (Finset.mem_univ i) hi
            · intro b _ hba
              refine Finset.sum_eq_zero fun j _ => ?_
              rw [hy_o a b i j (Ne.symm hba), mul_zero]
            · intro ha; exact absurd (Finset.mem_univ a) ha
          rw [hsum, sub_self]
        let nw : ℝ := Real.sqrt (dotProduct w w)
        have hw_pos : 0 < dotProduct w w := dotProduct_self_pos_of_ne_zero hw_ne
        have hnw_pos : 0 < nw := Real.sqrt_pos.mpr hw_pos
        let y_new : Fin d → ℝ := nw⁻¹ • w
        have hy_new_unit : dotProduct y_new y_new = 1 := by
          simp only [y_new, smul_dotProduct, dotProduct_smul, smul_eq_mul]
          have hsq : nw * nw = dotProduct w w := Real.mul_self_sqrt hw_pos.le
          rw [← hsq]
          field_simp [hnw_pos.ne']
        have hy_new_orth : ∀ (a : Fin t) (i j : Fin dimD),
            dotProduct (E i *ᵥ y a) (E j *ᵥ y_new) = 0 := by
          intro a i j
          have hcomm : (E j)ᵀ * E i ∈ commutant H :=
            commutant_mul_mem (commutant_transpose_mem hH (hE_mem j)) (hE_mem i)
          have hrepr := hE_repr ((E j)ᵀ * E i) hcomm
          have hstep : dotProduct (E i *ᵥ y a) (E j *ᵥ y_new) =
              dotProduct (((E j)ᵀ * E i) *ᵥ y a) y_new := by
            rw [dotProduct_comm, dotProduct_mulVec_left, Matrix.mulVec_mulVec, dotProduct_comm]
          rw [hstep, hrepr]
          simp only [Matrix.sum_mulVec, Matrix.smul_mulVec, sum_dotProduct, smul_dotProduct,
            smul_eq_mul, y_new, dotProduct_smul]
          rw [Finset.sum_eq_zero]
          · ring
          · intro l _
            rw [hw_orth a l, mul_zero]
        let y1 : Fin (t + 1) → (Fin d → ℝ) := Fin.cons y_new y
        have hy1_unit : ∀ a : Fin (t + 1), dotProduct (y1 a) (y1 a) = 1 :=
          Fin.cases hy_new_unit hy_u
        have hy1_orth : ∀ a b : Fin (t + 1), ∀ i j : Fin dimD, a ≠ b →
            dotProduct (E i *ᵥ y1 a) (E j *ᵥ y1 b) = 0 := by
          intro a b i j
          refine Fin.cases ?_ (fun a' => ?_) a
          · refine Fin.cases (fun h => absurd rfl h) (fun b' _ => ?_) b
            simp only [y1, Fin.cons_zero, Fin.cons_succ]
            rw [dotProduct_comm]
            exact hy_new_orth b' j i
          · refine Fin.cases (fun _ => ?_) (fun b' h => ?_) b
            · simp only [y1, Fin.cons_zero, Fin.cons_succ]
              exact hy_new_orth a' i j
            · simp only [y1, Fin.cons_succ]
              exact hy_o a' b' i j (fun heq => h (congrArg Fin.succ heq))
        -- Show finrank strictly increased
        let S1 := Submodule.span ℝ (Set.range fun p : Fin (t + 1) × Fin dimD => E p.2 *ᵥ y1 p.1)
        have hS_lt : S < S1 := by
          refine lt_of_le_of_ne ?_ ?_
          · rw [Submodule.span_le]
            rintro _ ⟨⟨a, i⟩, rfl⟩
            exact Submodule.subset_span ⟨(Fin.succ a, i), rfl⟩
          · intro heq
            have hE0 : E 0 = 1 := rfl
            have hy_in_S1 : y_new ∈ S1 := by
              have h1 : E 0 *ᵥ y1 0 = y_new := by simp [y1, hE0]
              rw [← h1]
              exact Submodule.subset_span ⟨(0, 0), rfl⟩
            rw [← heq] at hy_in_S1
            have horth_S : ∀ z ∈ S, dotProduct z y_new = 0 := by
              intro z hz
              refine Submodule.span_induction ?_ (by simp)
                (fun x₁ x₂ _ _ hx₁ hx₂ => by rw [add_dotProduct, hx₁, hx₂, add_zero])
                (fun c x _ hx => by rw [smul_dotProduct, hx, smul_zero]) hz
              rintro _ ⟨⟨a, i⟩, rfl⟩
              have := hy_new_orth a i 0
              simpa [hE0] using this
            have := horth_S y_new hy_in_S1
            linarith [hy_new_unit]
        have hrank_lt : Module.finrank ℝ S < Module.finrank ℝ S1 :=
          Submodule.finrank_lt_finrank_of_lt hS_lt
        have hS1_le : Module.finrank ℝ S1 ≤ d := by
          simpa [Module.finrank_fin_fun] using Submodule.finrank_le S1
        have hle' : d - Module.finrank ℝ S ≤ m + 1 := hle
        have hstep_le : d - Module.finrank ℝ S1 ≤ m := by omega
        exact ih (t + 1) y1 hy1_unit hy1_orth hstep_le
  obtain ⟨k, y, hy_u, hy_o, hy_top⟩ := hblocks
  -- Orthonormality of {E i *ᵥ y a}
  have horth_all : ∀ p q : Fin k × Fin dimD,
      dotProduct (E p.2 *ᵥ y p.1) (E q.2 *ᵥ y q.1) = if p = q then 1 else 0 := by
    rintro ⟨a, i⟩ ⟨b, j⟩
    by_cases hab : a = b
    · subst hab
      rw [hEv_orth, hy_u a, mul_one]
      by_cases hij : i = j <;> simp [hij]
    · rw [hy_o a b i j hab]
      have hne : (a, i) ≠ (b, j) := fun h => hab (congrArg Prod.fst h)
      simp [hne]
  -- Linear independence of {E i *ᵥ y a}
  have hli : LinearIndependent ℝ (fun p : Fin k × Fin dimD => E p.2 *ᵥ y p.1) := by
    rw [Fintype.linearIndependent_iff]
    intro g hg p
    have hdp := congrArg (fun v => dotProduct (E p.2 *ᵥ y p.1) v) hg
    simp only [dotProduct_sum, dotProduct_smul, smul_eq_mul, dotProduct_zero] at hdp
    rw [Finset.sum_eq_single p] at hdp
    · rw [horth_all p p, if_pos rfl, mul_one] at hdp
      exact hdp
    · intro q _ hqp
      rw [horth_all p q, if_neg (Ne.symm hqp), mul_zero]
    · intro hp; exact absurd (Finset.mem_univ p) hp
  -- Basis and dimension d = k * dimD
  let bas : Module.Basis (Fin k × Fin dimD) ℝ (Fin d → ℝ) := Module.Basis.mk hli (by rw [hy_top])
  have hdk : d = k * dimD := by
    have h1 := Module.finrank_eq_card_basis bas
    simp only [Module.finrank_fin_fun, Fintype.card_fin, Fintype.card_prod] at h1
    exact h1
  have hk : 1 ≤ k := by
    by_contra hk0
    have hk' : k = 0 := by omega
    rw [hk', zero_mul] at hdk
    omega
  -- Projections P a
  let P : Fin k → Matrix (Fin d) (Fin d) ℝ :=
    fun a => ∑ i : Fin dimD, Matrix.of (fun r c => (E i *ᵥ y a) r * (E i *ᵥ y a) c)
  have hP_apply : ∀ (a b : Fin k) (j : Fin dimD),
      P a *ᵥ (E j *ᵥ y b) = if a = b then E j *ᵥ y b else 0 := by
    intro a b j
    simp only [P, Matrix.sum_mulVec, rankOne_mulVec]
    by_cases hab : a = b
    · subst hab
      rw [if_pos rfl, Finset.sum_eq_single j]
      · rw [horth_all (a, j) (a, j), if_pos rfl, one_smul]
      · intro i _ hij
        have hne : (a, i) ≠ (a, j) := fun h => hij (congrArg Prod.snd h)
        rw [horth_all (a, i) (a, j), if_neg hne, zero_smul]
      · intro hj; exact absurd (Finset.mem_univ j) hj
    · rw [if_neg hab]
      refine Finset.sum_eq_zero fun i _ => ?_
      rw [hy_o a b i j hab, zero_smul]
  have hvec_eq : ∀ M₁ M₂ : Matrix (Fin d) (Fin d) ℝ,
      (∀ (a : Fin k) (i : Fin dimD), M₁ *ᵥ (E i *ᵥ y a) = M₂ *ᵥ (E i *ᵥ y a)) → M₁ = M₂ := by
    intro M₁ M₂ h
    have hall : ∀ v : Fin d → ℝ, M₁ *ᵥ v = M₂ *ᵥ v := by
      intro v
      have hv : v ∈ Submodule.span ℝ
          (Set.range fun p : Fin k × Fin dimD => E p.2 *ᵥ y p.1) := by rw [hy_top]; trivial
      refine Submodule.span_induction ?_ (by simp)
        (fun x₁ x₂ _ _ hx₁ hx₂ => by rw [Matrix.mulVec_add, Matrix.mulVec_add, hx₁, hx₂])
        (fun c x _ hx => by rw [Matrix.mulVec_smul, Matrix.mulVec_smul, hx]) hv
      rintro _ ⟨⟨a, i⟩, rfl⟩
      exact h a i
    ext i j
    have h1 := congrFun (hall (Pi.single j 1)) i
    simpa [Matrix.mulVec_single] using h1
  refine ⟨{
    dimD := dimD
    hdimD := hdimD
    k := k
    hk := hk
    hdk := hdk
    E := E
    E_mem := hE_mem
    E_zero := hE_zero
    E_orth_left := hE_orth_left
    E_orth_right := hE_orth_right
    E_skew := hE_skew
    E_repr := hE_repr
    y := y
    y_unit := hy_u
    y_orth := hy_o
    P := P
    P_def := fun _ => rfl
    P_symm := fun a => by
      ext i j
      simp [P, Matrix.sum_apply, mul_comm]
    P_idem := fun a => by
      apply hvec_eq
      intro b j
      rw [← Matrix.mulVec_mulVec, hP_apply]
      split_ifs with h
      · subst h; rw [hP_apply, if_pos rfl]
      · simp
    P_orth := fun a b hab => by
      apply hvec_eq
      intro c j
      rw [← Matrix.mulVec_mulVec, hP_apply, Matrix.zero_mulVec]
      split_ifs with h
      · subst h; rw [hP_apply, if_neg hab]
      · simp
    P_sum := by
      apply hvec_eq
      intro b j
      rw [Matrix.sum_mulVec, Matrix.one_mulVec]
      rw [Finset.sum_eq_single b]
      · rw [hP_apply, if_pos rfl]
      · intro a _ hab; rw [hP_apply, if_neg hab]
      · intro hb; exact absurd (Finset.mem_univ b) hb
    P_comm := fun a f hf => by
      apply hvec_eq
      intro b j
      rw [← Matrix.mulVec_mulVec, ← Matrix.mulVec_mulVec, hP_apply]
      have hfE : f * E j ∈ commutant H := commutant_mul_mem hf (hE_mem j)
      have hrepr := hE_repr (f * E j) hfE
      have hfe : f *ᵥ (E j *ᵥ y b) = ∑ l : Fin dimD, B (E l) (f * E j) • (E l *ᵥ y b) := by
        rw [Matrix.mulVec_mulVec]
        conv_lhs => rw [hrepr]
        simp [Matrix.sum_mulVec, Matrix.smul_mulVec]
      by_cases hab : a = b
      · subst hab
        rw [if_pos rfl, hfe, Matrix.mulVec_sum]
        refine Finset.sum_congr rfl fun l _ => ?_
        rw [Matrix.mulVec_smul, hP_apply, if_pos rfl]
      · rw [if_neg hab, Matrix.mulVec_zero, hfe, Matrix.mulVec_sum]
        refine Finset.sum_eq_zero fun l _ => ?_
        rw [Matrix.mulVec_smul, hP_apply, if_neg hab, smul_zero]
  }⟩

end DecompConstruction

section CommutantApplications

variable {d : ℕ} {H : Set (Matrix (Fin d) (Fin d) ℝ)}

lemma neg_one_mem_of_k_eq_one (_hd : 2 ≤ d) (hH : IsTransitiveOrthGroup d H)
    (D : CommutantDecomp d H) (hk1 : D.k = 1) :
    (-1 : Matrix (Fin d) (Fin d) ℝ) ∈ H := by
  let a0 : Fin D.k := ⟨0, D.hk⟩
  have ha0 : ∀ a : Fin D.k, a = a0 := fun a => Fin.ext (by omega)
  have hP0 : D.P a0 = 1 := by
    have hsum := D.P_sum
    rw [Finset.sum_eq_single a0] at hsum
    · exact hsum
    · intro b _ hb; exact absurd (ha0 b) hb
    · intro h; exact absurd (Finset.mem_univ a0) h
  let y0 := D.y a0
  have hy0 : dotProduct y0 y0 = 1 := D.y_unit a0
  have hny0 : dotProduct (-y0) (-y0) = 1 := by simpa using hy0
  obtain ⟨A, hA, hAy0⟩ := hH.transitive y0 (-y0) hy0 hny0
  have hA_neg : A = -1 := by
    have hvec : ∀ v : Fin d → ℝ, A *ᵥ v = (-1 : Matrix (Fin d) (Fin d) ℝ) *ᵥ v := by
      intro v
      have hv : v = D.P a0 *ᵥ v := by rw [hP0, Matrix.one_mulVec]
      conv_lhs => rw [hv]
      rw [D.P_def, Matrix.sum_mulVec, Matrix.mulVec_sum]
      conv_rhs => rw [hv, D.P_def, Matrix.sum_mulVec, Matrix.mulVec_sum]
      refine Finset.sum_congr rfl fun r _ => ?_
      rw [rankOne_mulVec, Matrix.mulVec_smul, Matrix.mulVec_smul, Matrix.neg_mulVec,
        Matrix.one_mulVec, Matrix.mulVec_mulVec, D.E_mem r A hA, ← Matrix.mulVec_mulVec,
        hAy0, Matrix.mulVec_neg]
    ext i j
    have h := congrFun (hvec (Pi.single j 1)) i
    simpa [Matrix.mulVec_single] using h
  exact hA_neg ▸ hA

/-- Right multiplication by `J ∈ commutant H` on block `a`. -/
def blockRightMul (D : CommutantDecomp d H) (a : Fin D.k)
    (J : Matrix (Fin d) (Fin d) ℝ) : Matrix (Fin d) (Fin d) ℝ :=
  ∑ r : Fin D.dimD, Matrix.of (fun i j => ((D.E r * J) *ᵥ D.y a) i * (D.E r *ᵥ D.y a) j)

lemma blockRightMul_apply (D : CommutantDecomp d H) (a b : Fin D.k)
    (J : Matrix (Fin d) (Fin d) ℝ) (s : Fin D.dimD) :
    blockRightMul D a J *ᵥ (D.E s *ᵥ D.y b) =
      if a = b then (D.E s * J) *ᵥ D.y b else 0 := by
  have horth_same : ∀ (r s : Fin D.dimD) (c : Fin D.k),
      dotProduct (D.E r *ᵥ D.y c) (D.E s *ᵥ D.y c) = if r = s then 1 else 0 := by
    intro r s c
    have h1 : dotProduct (D.E r *ᵥ D.y c) (D.E s *ᵥ D.y c) +
        dotProduct (D.E s *ᵥ D.y c) (D.E r *ᵥ D.y c) =
        dotProduct (D.y c) (((D.E r)ᵀ * D.E s + (D.E s)ᵀ * D.E r) *ᵥ D.y c) := by
      rw [dotProduct_mulVec_left, dotProduct_mulVec_left, Matrix.mulVec_mulVec,
        Matrix.mulVec_mulVec, Matrix.add_mulVec, dotProduct_add]
    rw [dotProduct_comm (D.E s *ᵥ D.y c), D.E_orth_left r s, Matrix.smul_mulVec,
      Matrix.one_mulVec, dotProduct_smul, smul_eq_mul, D.y_unit c, mul_one] at h1
    split_ifs at h1 ⊢ <;> linarith
  simp only [blockRightMul, Matrix.sum_mulVec, rankOne_mulVec]
  by_cases hab : a = b
  · subst hab
    rw [if_pos rfl, Finset.sum_eq_single s]
    · rw [horth_same s s a, if_pos rfl, one_smul]
    · intro r _ hrs
      rw [horth_same r s a, if_neg hrs, zero_smul]
    · intro hs; exact absurd (Finset.mem_univ s) hs
  · rw [if_neg hab]
    refine Finset.sum_eq_zero fun r _ => ?_
    rw [D.y_orth a b r s hab, zero_smul]

lemma eq_of_block_basis (D : CommutantDecomp d H) (M₁ M₂ : Matrix (Fin d) (Fin d) ℝ)
    (h : ∀ (a : Fin D.k) (r : Fin D.dimD),
      M₁ *ᵥ (D.E r *ᵥ D.y a) = M₂ *ᵥ (D.E r *ᵥ D.y a)) : M₁ = M₂ := by
  have hall : ∀ v : Fin d → ℝ, M₁ *ᵥ v = M₂ *ᵥ v := by
    intro v
    have hv : v = (∑ a : Fin D.k, D.P a) *ᵥ v := by rw [D.P_sum, Matrix.one_mulVec]
    conv_lhs => rw [hv]
    conv_rhs => rw [hv]
    simp only [Matrix.sum_mulVec, Matrix.mulVec_sum, D.P_def, rankOne_mulVec, Matrix.mulVec_smul]
    refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun r _ => ?_
    rw [h a r]
  ext i j
  have h1 := congrFun (hall (Pi.single j 1)) i
  simpa [Matrix.mulVec_single] using h1

lemma blockRightMul_comm (D : CommutantDecomp d H) (a : Fin D.k)
    {J f : Matrix (Fin d) (Fin d) ℝ} (hJ : J ∈ commutant H) (hf : f ∈ commutant H) :
    blockRightMul D a J * f = f * blockRightMul D a J := by
  apply eq_of_block_basis D
  intro b s
  rw [← Matrix.mulVec_mulVec, ← Matrix.mulVec_mulVec, blockRightMul_apply]
  have hfE : f * D.E s ∈ commutant H := commutant_mul_mem hf (D.E_mem s)
  have hrepr := D.E_repr (f * D.E s) hfE
  have hfe : f *ᵥ (D.E s *ᵥ D.y b) =
      ∑ l : Fin D.dimD, ((1 / (d : ℝ)) * Matrix.trace ((D.E l)ᵀ * (f * D.E s))) •
        (D.E l *ᵥ D.y b) := by
    rw [Matrix.mulVec_mulVec]
    conv_lhs => rw [hrepr]
    simp [Matrix.sum_mulVec, Matrix.smul_mulVec]
  by_cases hab : a = b
  · subst hab
    rw [if_pos rfl, hfe, Matrix.mulVec_sum]
    calc ∑ l : Fin D.dimD,
          blockRightMul D a J *ᵥ
            (((1 / (d : ℝ)) * Matrix.trace ((D.E l)ᵀ * (f * D.E s))) • (D.E l *ᵥ D.y a))
      = ∑ l : Fin D.dimD,
          ((1 / (d : ℝ)) * Matrix.trace ((D.E l)ᵀ * (f * D.E s))) •
            ((D.E l * J) *ᵥ D.y a) := by
          refine Finset.sum_congr rfl fun l _ => ?_
          rw [Matrix.mulVec_smul, blockRightMul_apply, if_pos rfl]
      _ = ((∑ l : Fin D.dimD,
            ((1 / (d : ℝ)) * Matrix.trace ((D.E l)ᵀ * (f * D.E s))) • D.E l) * J) *ᵥ D.y a := by
          simp [Matrix.sum_mul, Matrix.smul_mul, Matrix.sum_mulVec, Matrix.smul_mulVec]
      _ = ((f * D.E s) * J) *ᵥ D.y a := by rw [← hrepr]
      _ = f *ᵥ ((D.E s * J) *ᵥ D.y a) := by rw [Matrix.mul_assoc, Matrix.mulVec_mulVec]
  · rw [if_neg hab, Matrix.mulVec_zero, hfe, Matrix.mulVec_sum]
    refine Finset.sum_eq_zero fun l _ => ?_
    rw [Matrix.mulVec_smul, blockRightMul_apply, if_neg hab, smul_zero]

lemma blockRightMul_mul (D : CommutantDecomp d H) (a b : Fin D.k)
    {J₁ J₂ : Matrix (Fin d) (Fin d) ℝ} (hJ₂ : J₂ ∈ commutant H) :
    blockRightMul D a J₁ * blockRightMul D b J₂ =
      if a = b then blockRightMul D a (J₂ * J₁) else 0 := by
  apply eq_of_block_basis D
  intro c s
  rw [← Matrix.mulVec_mulVec, blockRightMul_apply]
  by_cases hbc : b = c
  · subst hbc
    rw [if_pos rfl]
    have hEJ₂ : D.E s * J₂ ∈ commutant H := commutant_mul_mem (D.E_mem s) hJ₂
    have hrepr := D.E_repr (D.E s * J₂) hEJ₂
    have hvec : (D.E s * J₂) *ᵥ D.y b =
        ∑ l : Fin D.dimD, ((1 / (d : ℝ)) * Matrix.trace ((D.E l)ᵀ * (D.E s * J₂))) •
          (D.E l *ᵥ D.y b) := by
      conv_lhs => rw [hrepr]
      simp [Matrix.sum_mulVec, Matrix.smul_mulVec]
    rw [hvec, Matrix.mulVec_sum]
    by_cases hab : a = b
    · subst hab
      rw [if_pos rfl, blockRightMul_apply, if_pos rfl]
      calc ∑ l : Fin D.dimD,
            blockRightMul D a J₁ *ᵥ
              (((1 / (d : ℝ)) * Matrix.trace ((D.E l)ᵀ * (D.E s * J₂))) • (D.E l *ᵥ D.y a))
        = ∑ l : Fin D.dimD,
            ((1 / (d : ℝ)) * Matrix.trace ((D.E l)ᵀ * (D.E s * J₂))) •
              ((D.E l * J₁) *ᵥ D.y a) := by
            refine Finset.sum_congr rfl fun l _ => ?_
            rw [Matrix.mulVec_smul, blockRightMul_apply, if_pos rfl]
        _ = ((∑ l : Fin D.dimD,
              ((1 / (d : ℝ)) * Matrix.trace ((D.E l)ᵀ * (D.E s * J₂))) • D.E l) * J₁) *ᵥ D.y a := by
            simp [Matrix.sum_mul, Matrix.smul_mul, Matrix.sum_mulVec, Matrix.smul_mulVec]
        _ = ((D.E s * J₂) * J₁) *ᵥ D.y a := by rw [← hrepr]
        _ = (D.E s * (J₂ * J₁)) *ᵥ D.y a := by rw [Matrix.mul_assoc]
    · rw [if_neg hab, Matrix.zero_mulVec]
      refine Finset.sum_eq_zero fun l _ => ?_
      rw [Matrix.mulVec_smul, blockRightMul_apply, if_neg hab, smul_zero]
  · rw [if_neg hbc, Matrix.mulVec_zero]
    split_ifs with hab
    · subst hab; rw [blockRightMul_apply, if_neg hbc]
    · simp

lemma blockRightMul_one (D : CommutantDecomp d H) (a : Fin D.k) :
    blockRightMul D a 1 = D.P a := by
  simp [blockRightMul, D.P_def]

lemma blockRightMul_transpose (_hd : 2 ≤ d) (hH : IsTransitiveOrthGroup d H)
    (D : CommutantDecomp d H) (a : Fin D.k)
    {J : Matrix (Fin d) (Fin d) ℝ} (hJ : J ∈ commutant H) :
    (blockRightMul D a J)ᵀ = blockRightMul D a Jᵀ := by
  have htrace_dot : ∀ (c : Fin D.k) (M : Matrix (Fin d) (Fin d) ℝ),
      M ∈ commutant H → dotProduct (D.y c) (M *ᵥ D.y c) = (1 / (d : ℝ)) * Matrix.trace M := by
    intro c M hM
    have horth : ∀ (u : Fin D.dimD),
        dotProduct (D.y c) (D.E u *ᵥ D.y c) = if u = ⟨0, D.hdimD⟩ then 1 else 0 := by
      intro u
      by_cases hu : u = ⟨0, D.hdimD⟩
      · subst hu; simp [D.E_zero, D.y_unit c]
      · rw [if_neg hu]
        have hsk := (D.E_skew u (fun h => hu (Fin.ext h))).1
        have hsym : dotProduct (D.y c) (D.E u *ᵥ D.y c) =
            -dotProduct (D.y c) (D.E u *ᵥ D.y c) := by
          conv_lhs => rw [dotProduct_comm, dotProduct_mulVec_left, hsk, Matrix.neg_mulVec,
            dotProduct_neg]
        linarith
    conv_lhs => rw [D.E_repr M hM]
    rw [Matrix.sum_mulVec, dotProduct_sum, Finset.sum_eq_single ⟨0, D.hdimD⟩]
    · simp only [Matrix.smul_mulVec, dotProduct_smul, D.E_zero, Matrix.transpose_one,
        one_mul, Matrix.one_mulVec, D.y_unit c, smul_eq_mul, mul_one]
    · intro u _ hu
      rw [Matrix.smul_mulVec, dotProduct_smul, horth u, if_neg hu, smul_zero]
    · intro h0; exact absurd (Finset.mem_univ _) h0
  have hbil : ∀ (b c : Fin D.k) (r s : Fin D.dimD),
      dotProduct (D.E r *ᵥ D.y b) ((blockRightMul D a J)ᵀ *ᵥ (D.E s *ᵥ D.y c)) =
      dotProduct (D.E r *ᵥ D.y b) (blockRightMul D a Jᵀ *ᵥ (D.E s *ᵥ D.y c)) := by
    intro b c r s
    rw [← dotProduct_mulVec_left, dotProduct_comm, blockRightMul_apply, blockRightMul_apply]
    by_cases hba : a = b
    · subst hba
      by_cases hca : a = c
      · subst hca
        rw [if_pos rfl, if_pos rfl]
        have h1 : dotProduct (D.E s *ᵥ D.y a) ((D.E r * J) *ᵥ D.y a) =
            (1 / (d : ℝ)) * Matrix.trace ((D.E s)ᵀ * (D.E r * J)) := by
          rw [dotProduct_mulVec_left, Matrix.mulVec_mulVec]
          exact htrace_dot a _ (commutant_mul_mem (commutant_transpose_mem hH (D.E_mem s))
            (commutant_mul_mem (D.E_mem r) hJ))
        have h2 : dotProduct (D.E r *ᵥ D.y a) ((D.E s * Jᵀ) *ᵥ D.y a) =
            (1 / (d : ℝ)) * Matrix.trace ((D.E r)ᵀ * (D.E s * Jᵀ)) := by
          rw [dotProduct_mulVec_left, Matrix.mulVec_mulVec]
          exact htrace_dot a _ (commutant_mul_mem (commutant_transpose_mem hH (D.E_mem r))
            (commutant_mul_mem (D.E_mem s) (commutant_transpose_mem hH hJ)))
        rw [h1, h2]
        congr 1
        rw [← Matrix.trace_transpose, Matrix.transpose_mul, Matrix.transpose_mul,
          Matrix.transpose_transpose, Matrix.mul_assoc, Matrix.trace_mul_comm, Matrix.mul_assoc]
      · rw [if_pos rfl, if_neg hca, dotProduct_zero]
        have hmem : D.E r * J ∈ commutant H := commutant_mul_mem (D.E_mem r) hJ
        conv_lhs => rw [D.E_repr _ hmem]
        rw [Matrix.sum_mulVec, dotProduct_sum]
        refine Finset.sum_eq_zero fun l _ => ?_
        rw [Matrix.smul_mulVec, dotProduct_smul, D.y_orth c a s l (Ne.symm hca), smul_zero]
    · rw [if_neg hba, dotProduct_zero]
      by_cases hca : a = c
      · subst hca
        rw [if_pos rfl]
        have hmem : D.E s * Jᵀ ∈ commutant H :=
          commutant_mul_mem (D.E_mem s) (commutant_transpose_mem hH hJ)
        conv_rhs => rw [D.E_repr _ hmem]
        rw [Matrix.sum_mulVec, dotProduct_sum]
        exact (Finset.sum_eq_zero fun l _ => by
          rw [Matrix.smul_mulVec, dotProduct_smul, D.y_orth b a r l (Ne.symm hba), smul_zero]).symm
      · rw [if_neg hca, dotProduct_zero]
  apply eq_of_block_basis D
  intro c s
  have hzero : ∀ v : Fin d → ℝ,
      dotProduct v ((blockRightMul D a J)ᵀ *ᵥ (D.E s *ᵥ D.y c) -
        blockRightMul D a Jᵀ *ᵥ (D.E s *ᵥ D.y c)) = 0 := by
    intro v
    have hv : v = (∑ b : Fin D.k, D.P b) *ᵥ v := by rw [D.P_sum, Matrix.one_mulVec]
    rw [hv]
    simp only [Matrix.sum_mulVec, sum_dotProduct, D.P_def, rankOne_mulVec, smul_dotProduct,
      smul_eq_mul]
    refine Finset.sum_eq_zero fun b _ => Finset.sum_eq_zero fun r _ => ?_
    rw [dotProduct_sub, hbil b c r s, sub_self, mul_zero]
  exact sub_eq_zero.mp ((dotProduct_self_eq_zero_iff _).mp (hzero _))

lemma trace_blockRightMul_mul_eq_indep (hH : IsTransitiveOrthGroup d H)
    (D : CommutantDecomp d H) (a b : Fin D.k)
    {J f : Matrix (Fin d) (Fin d) ℝ} (hJ : J ∈ commutant H) (hf : f ∈ commutant H) :
    Matrix.trace (blockRightMul D a J * f) = Matrix.trace (blockRightMul D b J * f) := by
  have hcalc : ∀ c : Fin D.k, Matrix.trace (blockRightMul D c J * f) =
      ∑ r : Fin D.dimD, (1 / (d : ℝ)) * Matrix.trace ((D.E r)ᵀ * (f * (D.E r * J))) := by
    intro c
    simp only [blockRightMul, Matrix.sum_mul, Matrix.trace_sum, trace_rankOne_mul]
    refine Finset.sum_congr rfl fun r _ => ?_
    have hmem : (D.E r)ᵀ * (f * (D.E r * J)) ∈ commutant H :=
      commutant_mul_mem (commutant_transpose_mem hH (D.E_mem r))
        (commutant_mul_mem hf (commutant_mul_mem (D.E_mem r) hJ))
    have horth : ∀ u : Fin D.dimD,
        dotProduct (D.y c) (D.E u *ᵥ D.y c) = if u = ⟨0, D.hdimD⟩ then 1 else 0 := by
      intro u
      by_cases hu : u = ⟨0, D.hdimD⟩
      · subst hu; simp [D.E_zero, D.y_unit c]
      · rw [if_neg hu]
        have hsk := (D.E_skew u (fun h => hu (Fin.ext h))).1
        have hsym : dotProduct (D.y c) (D.E u *ᵥ D.y c) =
            -dotProduct (D.y c) (D.E u *ᵥ D.y c) := by
          conv_lhs => rw [dotProduct_comm, dotProduct_mulVec_left, hsk, Matrix.neg_mulVec,
            dotProduct_neg]
        linarith
    rw [Matrix.mulVec_mulVec, dotProduct_mulVec_left, Matrix.mulVec_mulVec]
    conv_lhs => rw [D.E_repr _ hmem]
    rw [Matrix.sum_mulVec, dotProduct_sum, Finset.sum_eq_single ⟨0, D.hdimD⟩]
    · simp [Matrix.smul_mulVec, dotProduct_smul, D.E_zero, D.y_unit c, Matrix.transpose_one]
    · intro u _ hu
      rw [Matrix.smul_mulVec, dotProduct_smul, horth u, if_neg hu, smul_zero]
    · intro h0; exact absurd (Finset.mem_univ _) h0
  rw [hcalc a, hcalc b]

theorem exists_twoBlockRot (hd : 2 ≤ d) (hH : IsTransitiveOrthGroup d H)
    (D : CommutantDecomp d H) {a b : Fin D.k} (hab : a ≠ b) :
    ∃ M : Matrix (Fin d) (Fin d) ℝ,
      Mᵀ = -M ∧
      (∀ f ∈ commutant H, M * f = f * M) ∧
      (∀ f ∈ commutant H, Matrix.trace (M * f) = 0) ∧
      (let Q := D.P a + D.P b
       Q * Q = Q ∧ Q * M = M ∧ M * Q = M ∧ M * M = -Q) := by
  have hQ_idem : (D.P a + D.P b) * (D.P a + D.P b) = D.P a + D.P b := by
    rw [Matrix.add_mul, Matrix.mul_add, Matrix.mul_add, D.P_idem a, D.P_idem b,
      D.P_orth a b hab, D.P_orth b a hab.symm]
    simp
  by_cases hdim1 : D.dimD = 1
  · -- dimD = 1: M = y_a y_bᵀ - y_b y_aᵀ
    let M : Matrix (Fin d) (Fin d) ℝ :=
      Matrix.of (fun i j => D.y a i * D.y b j) - Matrix.of (fun i j => D.y b i * D.y a j)
    have hPa : D.P a = Matrix.of (fun i j => D.y a i * D.y a j) := by
      rw [D.P_def, Finset.sum_eq_single ⟨0, D.hdimD⟩]
      · simp [D.E_zero]
      · intro r _ hr; exact absurd (Fin.ext (by omega)) hr
      · intro h; exact absurd (Finset.mem_univ _) h
    have hPb : D.P b = Matrix.of (fun i j => D.y b i * D.y b j) := by
      rw [D.P_def, Finset.sum_eq_single ⟨0, D.hdimD⟩]
      · simp [D.E_zero]
      · intro r _ hr; exact absurd (Fin.ext (by omega)) hr
      · intro h; exact absurd (Finset.mem_univ _) h
    have hyab : dotProduct (D.y a) (D.y b) = 0 := by
      have := D.y_orth a b ⟨0, D.hdimD⟩ ⟨0, D.hdimD⟩ hab
      simpa [D.E_zero] using this
    have hyba : dotProduct (D.y b) (D.y a) = 0 := by rw [dotProduct_comm, hyab]
    have hf_scalar : ∀ f ∈ commutant H, ∃ c : ℝ, f = c • 1 := by
      intro f hf
      refine ⟨(1 / (d : ℝ)) * Matrix.trace ((D.E ⟨0, D.hdimD⟩)ᵀ * f), ?_⟩
      conv_lhs => rw [D.E_repr f hf]
      rw [Finset.sum_eq_single ⟨0, D.hdimD⟩]
      · simp [D.E_zero]
      · intro r _ hr; exact absurd (Fin.ext (by omega)) hr
      · intro h; exact absurd (Finset.mem_univ _) h
    refine ⟨M, ?_, ?_, ?_, hQ_idem, ?_, ?_, ?_⟩
    · ext i j; simp [M]; ring
    · intro f hf
      obtain ⟨c, rfl⟩ := hf_scalar f hf
      simp [Matrix.mul_smul, Matrix.smul_mul]
    · intro f hf
      obtain ⟨c, rfl⟩ := hf_scalar f hf
      simp only [Matrix.mul_smul, mul_one, Matrix.trace_smul, smul_eq_mul]
      have htr : Matrix.trace M = 0 := by
        simp [M, Matrix.trace, Matrix.diag, mul_comm]
      rw [htr, mul_zero]
    · rw [hPa, hPb]
      simp only [M, Matrix.add_mul, Matrix.mul_sub, rankOne_mul_rankOne, D.y_unit a, D.y_unit b,
        hyab, hyba, one_smul, zero_smul]
      ext i j; simp
    · rw [hPa, hPb]
      simp only [M, Matrix.mul_add, Matrix.sub_mul, rankOne_mul_rankOne, D.y_unit a, D.y_unit b,
        hyab, hyba, one_smul, zero_smul]
      ext i j; simp; ring
    · rw [hPa, hPb]
      simp only [M, Matrix.sub_mul, Matrix.mul_sub, rankOne_mul_rankOne, D.y_unit a, D.y_unit b,
        hyab, hyba, one_smul, zero_smul]
      ext i j; simp; ring
  · -- dimD ≥ 2: use J = D.E 1 and M = blockRightMul a J - blockRightMul b J
    have h2 : 2 ≤ D.dimD := by have := D.hdimD; omega
    let i1 : Fin D.dimD := ⟨1, by omega⟩
    let J := D.E i1
    have hJ_mem : J ∈ commutant H := D.E_mem i1
    have hJ_skew : Jᵀ = -J := (D.E_skew i1 (by simp [i1])).1
    have hJ_sq : J * J = -1 := (D.E_skew i1 (by simp [i1])).2
    let Ra := blockRightMul D a J
    let Rb := blockRightMul D b J
    let M := Ra - Rb
    have hneg_brm : ∀ (c : Fin D.k) (K : Matrix (Fin d) (Fin d) ℝ),
        blockRightMul D c (-K) = -blockRightMul D c K := fun c K => by
      ext i j
      simp [blockRightMul, Matrix.mul_neg, Matrix.neg_mulVec, Matrix.sum_apply,
        Finset.sum_neg_distrib]
    have hRa_skew : Raᵀ = -Ra := by
      rw [blockRightMul_transpose hd hH D a hJ_mem, hJ_skew, hneg_brm]
    have hRb_skew : Rbᵀ = -Rb := by
      rw [blockRightMul_transpose hd hH D b hJ_mem, hJ_skew, hneg_brm]
    have hPaRa : D.P a * Ra = Ra := by
      rw [← blockRightMul_one D a, blockRightMul_mul D a a hJ_mem, if_pos rfl, mul_one]
    have hRaPa : Ra * D.P a = Ra := by
      rw [← blockRightMul_one D a, blockRightMul_mul D a a commutant_one_mem, if_pos rfl, one_mul]
    have hPbRb : D.P b * Rb = Rb := by
      rw [← blockRightMul_one D b, blockRightMul_mul D b b hJ_mem, if_pos rfl, mul_one]
    have hRbPb : Rb * D.P b = Rb := by
      rw [← blockRightMul_one D b, blockRightMul_mul D b b commutant_one_mem, if_pos rfl, one_mul]
    have hPaRb : D.P a * Rb = 0 := by
      rw [← blockRightMul_one D a, blockRightMul_mul D a b hJ_mem, if_neg hab]
    have hRbPa : Rb * D.P a = 0 := by
      rw [← blockRightMul_one D a, blockRightMul_mul D b a commutant_one_mem, if_neg hab.symm]
    have hPbRa : D.P b * Ra = 0 := by
      rw [← blockRightMul_one D b, blockRightMul_mul D b a hJ_mem, if_neg hab.symm]
    have hRaPb : Ra * D.P b = 0 := by
      rw [← blockRightMul_one D b, blockRightMul_mul D a b commutant_one_mem, if_neg hab]
    have hRa2 : Ra * Ra = -D.P a := by
      rw [blockRightMul_mul D a a hJ_mem, if_pos rfl, hJ_sq, hneg_brm, blockRightMul_one]
    have hRb2 : Rb * Rb = -D.P b := by
      rw [blockRightMul_mul D b b hJ_mem, if_pos rfl, hJ_sq, hneg_brm, blockRightMul_one]
    have hRaRb : Ra * Rb = 0 := by rw [blockRightMul_mul D a b hJ_mem, if_neg hab]
    have hRbRa : Rb * Ra = 0 := by rw [blockRightMul_mul D b a hJ_mem, if_neg hab.symm]
    refine ⟨M, ?_, ?_, ?_, hQ_idem, ?_, ?_, ?_⟩
    · simp [M, Matrix.transpose_sub, hRa_skew, hRb_skew]; abel
    · intro f hf
      simp only [M, Ra, Rb, Matrix.sub_mul, Matrix.mul_sub,
        blockRightMul_comm D a hJ_mem hf, blockRightMul_comm D b hJ_mem hf]
    · intro f hf
      simp only [M, Ra, Rb, Matrix.sub_mul, Matrix.trace_sub]
      rw [trace_blockRightMul_mul_eq_indep hH D a b hJ_mem hf, sub_self]
    · simp only [M, Matrix.add_mul, Matrix.mul_sub, hPaRa, hPaRb, hPbRa, hPbRb]
      ext i j; simp
    · simp only [M, Matrix.mul_add, Matrix.sub_mul, hRaPa, hRaPb, hRbPa, hRbPb]
      ext i j; simp; ring
    · simp only [M, Matrix.sub_mul, Matrix.mul_sub, hRa2, hRb2, hRaRb, hRbRa]
      ext i j; simp; ring

theorem exists_singleBlock_bracket (hd : 2 ≤ d) (hH : IsTransitiveOrthGroup d H)
    (D : CommutantDecomp d H) (hdim3 : 3 ≤ D.dimD) (hk3 : D.k = 3) (a : Fin D.k) :
    ∃ M₁ M₂ : Matrix (Fin d) (Fin d) ℝ,
      M₁ᵀ = -M₁ ∧ M₂ᵀ = -M₂ ∧
      (∀ f ∈ commutant H, M₁ * f = f * M₁ ∧ M₂ * f = f * M₂) ∧
      (∀ f ∈ commutant H, Matrix.trace (M₁ * f) = 0 ∧ Matrix.trace (M₂ * f) = 0) ∧
      (let A := (1 / 2 : ℝ) • (M₁ * M₂ - M₂ * M₁)
       D.P a * A = A ∧ A * D.P a = A ∧ A * A = -D.P a) := by
  -- Pick b, c distinct from a and from each other
  let b : Fin D.k := ⟨(a.val + 1) % 3, by omega⟩
  let c : Fin D.k := ⟨(a.val + 2) % 3, by omega⟩
  have hab : a ≠ b := by intro h; have := congrArg Fin.val h; dsimp [b] at this; omega
  have hac : a ≠ c := by intro h; have := congrArg Fin.val h; dsimp [c] at this; omega
  have hbc : b ≠ c := by intro h; have := congrArg Fin.val h; dsimp [b, c] at this; omega
  let i1 : Fin D.dimD := ⟨1, by omega⟩
  let i2 : Fin D.dimD := ⟨2, by omega⟩
  let J₁ := D.E i1
  let J₂ := D.E i2
  have hJ₁_mem : J₁ ∈ commutant H := D.E_mem i1
  have hJ₂_mem : J₂ ∈ commutant H := D.E_mem i2
  have hJ₁_skew : J₁ᵀ = -J₁ := (D.E_skew i1 (by simp [i1])).1
  have hJ₂_skew : J₂ᵀ = -J₂ := (D.E_skew i2 (by simp [i2])).1
  have hJ₁_sq : J₁ * J₁ = -1 := (D.E_skew i1 (by simp [i1])).2
  have hJ₂_sq : J₂ * J₂ = -1 := (D.E_skew i2 (by simp [i2])).2
  have hanticomm : J₁ * J₂ = -(J₂ * J₁) := by
    have h12 := D.E_orth_left i1 i2
    have hne : i1 ≠ i2 := by intro h; have := congrArg Fin.val h; simp [i1, i2] at this
    simp only [hne, ↓reduceIte, zero_smul] at h12
    change J₁ᵀ * J₂ + J₂ᵀ * J₁ = 0 at h12
    rw [hJ₁_skew, hJ₂_skew, Matrix.neg_mul, Matrix.neg_mul] at h12
    ext r s
    have hrs := congrFun (congrFun h12 r) s
    simp only [Matrix.add_apply, Matrix.neg_apply, Matrix.zero_apply] at hrs ⊢
    linarith
  let J₃ := J₁ * J₂
  have hJ₃_mem : J₃ ∈ commutant H := commutant_mul_mem hJ₁_mem hJ₂_mem
  have hJ₃_sq : J₃ * J₃ = -1 := by
    calc J₃ * J₃ = J₁ * (J₂ * J₁) * J₂ := by simp [J₃, Matrix.mul_assoc]
      _ = J₁ * (-(J₁ * J₂)) * J₂ := by rw [← neg_eq_iff_eq_neg.mpr hanticomm]
      _ = -((J₁ * J₁) * (J₂ * J₂)) := by simp [Matrix.mul_neg, Matrix.neg_mul, Matrix.mul_assoc]
      _ = -((-1) * (-1)) := by rw [hJ₁_sq, hJ₂_sq]
      _ = -1 := by simp
  let M₁ := blockRightMul D a J₁ - blockRightMul D b J₁
  let M₂ := blockRightMul D a J₂ - blockRightMul D c J₂
  have hneg_brm : ∀ (x : Fin D.k) (K : Matrix (Fin d) (Fin d) ℝ),
      blockRightMul D x (-K) = -blockRightMul D x K := fun x K => by
    ext i j
    simp [blockRightMul, Matrix.mul_neg, Matrix.neg_mulVec, Matrix.sum_apply,
      Finset.sum_neg_distrib]
  have hskew : ∀ (x : Fin D.k) (J : Matrix (Fin d) (Fin d) ℝ),
      J ∈ commutant H → Jᵀ = -J → (blockRightMul D x J)ᵀ = -blockRightMul D x J := by
    intro x J hJm hJs
    rw [blockRightMul_transpose hd hH D x hJm, hJs, hneg_brm]
  have hcomm_calc : M₁ * M₂ - M₂ * M₁ = (-2 : ℝ) • blockRightMul D a J₃ := by
    simp only [M₁, M₂, Matrix.sub_mul, Matrix.mul_sub,
      blockRightMul_mul D a a hJ₂_mem, blockRightMul_mul D a a hJ₁_mem,
      blockRightMul_mul D a c hJ₂_mem, blockRightMul_mul D b a hJ₂_mem,
      blockRightMul_mul D b c hJ₂_mem, blockRightMul_mul D a b hJ₁_mem,
      blockRightMul_mul D c a hJ₁_mem, blockRightMul_mul D c b hJ₁_mem,
      if_pos rfl, if_neg hac, if_neg hab.symm, if_neg hbc, if_neg hab, if_neg hac.symm,
      if_neg hbc.symm]
    simp only [sub_zero, zero_sub, neg_zero]
    have h1 : J₂ * J₁ = -J₃ := neg_eq_iff_eq_neg.mp hanticomm.symm
    rw [h1, hneg_brm]
    ext i j
    simp [J₃]
    ring
  have hA_eq : (1 / 2 : ℝ) • (M₁ * M₂ - M₂ * M₁) = -blockRightMul D a J₃ := by
    rw [hcomm_calc, smul_smul]
    norm_num
  refine ⟨M₁, M₂, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · simp [M₁, Matrix.transpose_sub, hskew a J₁ hJ₁_mem hJ₁_skew, hskew b J₁ hJ₁_mem hJ₁_skew]; abel
  · simp [M₂, Matrix.transpose_sub, hskew a J₂ hJ₂_mem hJ₂_skew, hskew c J₂ hJ₂_mem hJ₂_skew]; abel
  · intro f hf
    refine ⟨?_, ?_⟩
    · simp only [M₁, Matrix.sub_mul, Matrix.mul_sub,
        blockRightMul_comm D a hJ₁_mem hf, blockRightMul_comm D b hJ₁_mem hf]
    · simp only [M₂, Matrix.sub_mul, Matrix.mul_sub,
        blockRightMul_comm D a hJ₂_mem hf, blockRightMul_comm D c hJ₂_mem hf]
  · intro f hf
    refine ⟨?_, ?_⟩
    · simp only [M₁, Matrix.sub_mul, Matrix.trace_sub]
      rw [trace_blockRightMul_mul_eq_indep hH D a b hJ₁_mem hf, sub_self]
    · simp only [M₂, Matrix.sub_mul, Matrix.trace_sub]
      rw [trace_blockRightMul_mul_eq_indep hH D a c hJ₂_mem hf, sub_self]
  · change D.P a * ((1 / 2 : ℝ) • (M₁ * M₂ - M₂ * M₁)) = (1 / 2 : ℝ) • (M₁ * M₂ - M₂ * M₁)
    rw [hA_eq, Matrix.mul_neg, ← blockRightMul_one D a, blockRightMul_mul D a a hJ₃_mem,
      if_pos rfl, mul_one]
  · change ((1 / 2 : ℝ) • (M₁ * M₂ - M₂ * M₁)) * D.P a = (1 / 2 : ℝ) • (M₁ * M₂ - M₂ * M₁)
    rw [hA_eq, Matrix.neg_mul, ← blockRightMul_one D a, blockRightMul_mul D a a commutant_one_mem,
      if_pos rfl, one_mul]
  · change ((1 / 2 : ℝ) • (M₁ * M₂ - M₂ * M₁)) * ((1 / 2 : ℝ) • (M₁ * M₂ - M₂ * M₁)) = -D.P a
    rw [hA_eq, Matrix.neg_mul, Matrix.mul_neg, neg_neg, blockRightMul_mul D a a hJ₃_mem,
      if_pos rfl, hJ₃_sq, hneg_brm, blockRightMul_one]

theorem exists_nonzero_perp_of_k_ge_two (hd : 2 ≤ d) (hH : IsTransitiveOrthGroup d H)
    (D : CommutantDecomp d H) (hk2 : 2 ≤ D.k)
    (L : (Fin d → ℝ) →ₗ[ℝ] Matrix (Fin d) (Fin d) ℝ)
    (hLskew : ∀ x, (L x)ᵀ = -(L x)) (hLne : L ≠ 0) :
    ∃ x u : Fin d → ℝ,
      dotProduct x x = 1 ∧ dotProduct u u = 1 ∧
      (∀ f ∈ commutant H, dotProduct (f *ᵥ x) u = 0) ∧
      L x *ᵥ u ≠ 0 := by
  by_contra hno
  push_neg at hno
  -- First extend to all x, u (not necessarily unit) with u ⊥ D·x
  have hzero_perp : ∀ x u : Fin d → ℝ,
      (∀ f ∈ commutant H, dotProduct (f *ᵥ x) u = 0) → L x *ᵥ u = 0 := by
    intro x u horth
    by_cases hx : x = 0
    · subst hx; simp
    · by_cases hu : u = 0
      · subst hu; simp
      · let nx := Real.sqrt (dotProduct x x)
        let nu := Real.sqrt (dotProduct u u)
        have hnx_pos : 0 < nx := Real.sqrt_pos.mpr (dotProduct_self_pos_of_ne_zero hx)
        have hnu_pos : 0 < nu := Real.sqrt_pos.mpr (dotProduct_self_pos_of_ne_zero hu)
        let x' := nx⁻¹ • x
        let u' := nu⁻¹ • u
        have hx'_u : dotProduct x' x' = 1 := by
          simp only [x', smul_dotProduct, dotProduct_smul, smul_eq_mul]
          have hsq : nx * nx = dotProduct x x :=
            Real.mul_self_sqrt (dotProduct_self_pos_of_ne_zero hx).le
          rw [← hsq]
          field_simp [hnx_pos.ne']
        have hu'_u : dotProduct u' u' = 1 := by
          simp only [u', smul_dotProduct, dotProduct_smul, smul_eq_mul]
          have hsq : nu * nu = dotProduct u u :=
            Real.mul_self_sqrt (dotProduct_self_pos_of_ne_zero hu).le
          rw [← hsq]
          field_simp [hnu_pos.ne']
        have horth' : ∀ f ∈ commutant H, dotProduct (f *ᵥ x') u' = 0 := fun f hf => by
          simp [x', u', Matrix.mulVec_smul, smul_dotProduct, dotProduct_smul, horth f hf]
        have h0 := hno x' u' hx'_u hu'_u horth'
        simp only [x', u', map_smul, Matrix.smul_mulVec, Matrix.mulVec_smul, smul_smul] at h0
        have hmul_ne : nu⁻¹ * nx⁻¹ ≠ 0 := mul_ne_zero (inv_ne_zero hnu_pos.ne') (inv_ne_zero hnx_pos.ne')
        exact (smul_eq_zero.mp h0).resolve_left hmul_ne
  -- Show L x = 0 for every unit x
  have hLunit : ∀ x : Fin d → ℝ, dotProduct x x = 1 → L x = 0 := by
    intro x hx
    let a0 : Fin D.k := ⟨0, by omega⟩
    let a1 : Fin D.k := ⟨1, by omega⟩
    have ha01 : a0 ≠ a1 := by intro h; have := congrArg Fin.val h; simp [a0, a1] at this
    obtain ⟨A, hA, hAx⟩ := hH.transitive (D.y a0) x (D.y_unit a0) hx
    let u : Fin d → ℝ := A *ᵥ D.y a1
    have hu : dotProduct u u = 1 := by
      rw [dotProduct_orth_mulVec (hH.orth A hA), D.y_unit a1]
    have hDxDu : ∀ f g : Matrix (Fin d) (Fin d) ℝ,
        f ∈ commutant H → g ∈ commutant H → dotProduct (f *ᵥ x) (g *ᵥ u) = 0 := by
      intro f g hf hg
      have hfx : f *ᵥ x = A *ᵥ (f *ᵥ D.y a0) := by
        rw [← hAx, Matrix.mulVec_mulVec, ← hf A hA, ← Matrix.mulVec_mulVec]
      have hgu : g *ᵥ u = A *ᵥ (g *ᵥ D.y a1) := by
        dsimp only [u]
        rw [Matrix.mulVec_mulVec, ← hg A hA, ← Matrix.mulVec_mulVec]
      rw [hfx, hgu, dotProduct_orth_mulVec (hH.orth A hA)]
      conv_lhs => rw [D.E_repr f hf, D.E_repr g hg]
      simp only [Matrix.sum_mulVec, Matrix.smul_mulVec, sum_dotProduct, dotProduct_sum,
        smul_dotProduct, dotProduct_smul, smul_eq_mul]
      refine Finset.sum_eq_zero fun r _ => ?_
      rw [Finset.sum_eq_zero]
      · ring
      · intro s _
        rw [D.y_orth a0 a1 s r ha01, mul_zero]
    have hLfx : ∀ f ∈ commutant H, L x *ᵥ (f *ᵥ x) = 0 := by
      intro f hf
      have horth_sum : ∀ g ∈ commutant H,
          dotProduct (g *ᵥ (x + u)) (f *ᵥ x - f *ᵥ u) = 0 := by
        intro g hg
        rw [Matrix.mulVec_add, add_dotProduct, dotProduct_sub, dotProduct_sub,
          hDxDu g f hg hf, dotProduct_comm (g *ᵥ u), hDxDu f g hf hg]
        have heq_inner : dotProduct (g *ᵥ x) (f *ᵥ x) = dotProduct (g *ᵥ u) (f *ᵥ u) := by
          have hpair : ∀ v : Fin d → ℝ, dotProduct v v = 1 →
              dotProduct (g *ᵥ v) (f *ᵥ v) = (1 / (d : ℝ)) * Matrix.trace (gᵀ * f) := by
            intro v hv
            have h1 := (commutant_mul_transpose_eq_smul hd hH ((commutant H).add_mem hg hf)).1
            have h2 := (commutant_mul_transpose_eq_smul hd hH hg).1
            have h3 := (commutant_mul_transpose_eq_smul hd hH hf).1
            have hsym : gᵀ * f + fᵀ * g =
                ((2 / (d : ℝ)) * Matrix.trace (gᵀ * f)) • 1 := by
              have htr : Matrix.trace ((g + f)ᵀ * (g + f)) =
                  Matrix.trace (gᵀ * g) + 2 * Matrix.trace (gᵀ * f) + Matrix.trace (fᵀ * f) := by
                have hft : Matrix.trace (fᵀ * g) = Matrix.trace (gᵀ * f) := by
                  rw [← Matrix.trace_transpose, Matrix.transpose_mul, Matrix.transpose_transpose]
                simp [Matrix.transpose_add, Matrix.add_mul, Matrix.mul_add, hft]
                ring
              have hexp : (g + f)ᵀ * (g + f) = gᵀ * g + (gᵀ * f + fᵀ * g) + fᵀ * f := by
                simp [Matrix.transpose_add, Matrix.add_mul, Matrix.mul_add]; abel
              rw [htr, hexp] at h1
              conv_lhs at h1 => rw [h2, h3]
              ext i j
              have hij := congrFun (congrFun h1 i) j
              simp only [Matrix.add_apply, Matrix.smul_apply, smul_eq_mul] at hij ⊢
              ring_nf at hij ⊢
              linarith
            have hq : dotProduct (g *ᵥ v) (f *ᵥ v) + dotProduct (f *ᵥ v) (g *ᵥ v) =
                dotProduct v ((gᵀ * f + fᵀ * g) *ᵥ v) := by
              rw [dotProduct_mulVec_left, dotProduct_mulVec_left, Matrix.mulVec_mulVec,
                Matrix.mulVec_mulVec, Matrix.add_mulVec, dotProduct_add]
            rw [dotProduct_comm (f *ᵥ v), hsym, Matrix.smul_mulVec, Matrix.one_mulVec,
              dotProduct_smul, smul_eq_mul, hv, mul_one] at hq
            have h2div : (2 : ℝ) / (d : ℝ) = 2 * (1 / (d : ℝ)) := by ring
            rw [h2div] at hq
            linarith
          rw [hpair x hx, hpair u hu]
        linarith
      have h0 := hzero_perp (x + u) (f *ᵥ x - f *ᵥ u) horth_sum
      rw [map_add, Matrix.add_mulVec, Matrix.mulVec_sub, Matrix.mulVec_sub] at h0
      have hxu : L x *ᵥ (f *ᵥ u) = 0 := hzero_perp x (f *ᵥ u) (fun g hg => hDxDu g f hg hf)
      have hux : L u *ᵥ (f *ᵥ x) = 0 := hzero_perp u (f *ᵥ x) (fun g hg => by
        rw [dotProduct_comm]; exact hDxDu f g hf hg)
      rw [hxu, hux, sub_zero, zero_sub] at h0
      have hzeq : L x *ᵥ (f *ᵥ x) = L u *ᵥ (f *ᵥ u) := sub_eq_zero.mp (by simpa [sub_eq_add_neg] using h0)
      let z := L x *ᵥ (f *ᵥ x)
      have hz_orth : ∀ g ∈ commutant H, dotProduct (g *ᵥ x) z = 0 := by
        intro g hg
        dsimp only [z]
        rw [hzeq, dotProduct_comm, dotProduct_mulVec_left, hLskew u, Matrix.neg_mulVec,
          hzero_perp u (g *ᵥ x) (fun h hh => by rw [dotProduct_comm]; exact hDxDu g h hg hh),
          neg_zero, dotProduct_zero]
      have hLxz : L x *ᵥ z = 0 := hzero_perp x z hz_orth
      have hz_norm : dotProduct z z = 0 := by
        calc dotProduct z z = dotProduct (L x *ᵥ (f *ᵥ x)) z := rfl
          _ = dotProduct (f *ᵥ x) ((L x)ᵀ *ᵥ z) := dotProduct_mulVec_left (L x) (f *ᵥ x) z
          _ = dotProduct (f *ᵥ x) (-(L x *ᵥ z)) := by rw [hLskew x, Matrix.neg_mulVec]
          _ = 0 := by rw [hLxz, neg_zero, dotProduct_zero]
      exact (dotProduct_self_eq_zero_iff z).mp hz_norm
    -- Now L x kills D·x and (D·x)⊥, hence L x = 0
    have hLall : ∀ v : Fin d → ℝ, L x *ᵥ v = 0 := by
      intro v
      let v1 : Fin d → ℝ := ∑ r : Fin D.dimD, dotProduct (D.E r *ᵥ x) v • (D.E r *ᵥ x)
      let v2 : Fin d → ℝ := v - v1
      have hv1_kill : L x *ᵥ v1 = 0 := by
        simp only [v1, Matrix.mulVec_sum, Matrix.mulVec_smul]
        refine Finset.sum_eq_zero fun r _ => ?_
        rw [hLfx (D.E r) (D.E_mem r), smul_zero]
      have hv2_orth : ∀ f ∈ commutant H, dotProduct (f *ᵥ x) v2 = 0 := by
        intro f hf
        conv_lhs => rw [D.E_repr f hf]
        rw [Matrix.sum_mulVec, sum_dotProduct]
        refine Finset.sum_eq_zero fun r _ => ?_
        rw [Matrix.smul_mulVec, smul_dotProduct, smul_eq_mul]
        have horth_r : dotProduct (D.E r *ᵥ x) v2 = 0 := by
          simp only [v2, dotProduct_sub, v1, dotProduct_sum, dotProduct_smul, smul_eq_mul]
          have horth_rs : ∀ s : Fin D.dimD,
              dotProduct (D.E r *ᵥ x) (D.E s *ᵥ x) = if r = s then 1 else 0 := by
            intro s
            have h1 : dotProduct (D.E r *ᵥ x) (D.E s *ᵥ x) +
                dotProduct (D.E s *ᵥ x) (D.E r *ᵥ x) =
                dotProduct x (((D.E r)ᵀ * D.E s + (D.E s)ᵀ * D.E r) *ᵥ x) := by
              rw [dotProduct_mulVec_left, dotProduct_mulVec_left, Matrix.mulVec_mulVec,
                Matrix.mulVec_mulVec, Matrix.add_mulVec, dotProduct_add]
            rw [dotProduct_comm (D.E s *ᵥ x), D.E_orth_left r s, Matrix.smul_mulVec,
              Matrix.one_mulVec, dotProduct_smul, smul_eq_mul, hx, mul_one] at h1
            split_ifs at h1 ⊢ <;> linarith
          rw [Finset.sum_eq_single r]
          · rw [horth_rs r, if_pos rfl, mul_one, sub_self]
          · intro s _ hsr; rw [horth_rs s, if_neg (Ne.symm hsr), mul_zero]
          · intro hr; exact absurd (Finset.mem_univ r) hr
        rw [horth_r, mul_zero]
      have hv2_kill : L x *ᵥ v2 = 0 := hzero_perp x v2 hv2_orth
      have hdecomp : v = v1 + v2 := (add_sub_cancel v1 v).symm
      rw [hdecomp, Matrix.mulVec_add, hv1_kill, hv2_kill, add_zero]
    ext i j
    have h1 := congrFun (hLall (Pi.single j 1)) i
    simpa [Matrix.mulVec_single] using h1
  apply hLne
  apply LinearMap.ext
  intro x
  by_cases hx : x = 0
  · subst hx; simp
  · let nx := Real.sqrt (dotProduct x x)
    have hnx_pos : 0 < nx := Real.sqrt_pos.mpr (dotProduct_self_pos_of_ne_zero hx)
    have hx' : dotProduct (nx⁻¹ • x) (nx⁻¹ • x) = 1 := by
      simp only [smul_dotProduct, dotProduct_smul, smul_eq_mul]
      have hsq : nx * nx = dotProduct x x :=
        Real.mul_self_sqrt (dotProduct_self_pos_of_ne_zero hx).le
      rw [← hsq]
      field_simp [hnx_pos.ne']
    have h0 := hLunit (nx⁻¹ • x) hx'
    rw [map_smul] at h0
    exact (smul_eq_zero.mp h0).resolve_left (inv_ne_zero hnx_pos.ne')

end CommutantApplications

end PC007068Comm

end

section
open scoped BigOperators Matrix
open PC007068 PC007068Lie PC007068Comm

namespace PC007068Core

lemma hasDerivAt_linearMap_exp_smul {ι : Type*} [Fintype ι] [DecidableEq ι]
    (L : Matrix ι ι ℝ →ₗ[ℝ] ℝ) (X : Matrix ι ι ℝ) (s : ℝ) :
    HasDerivAt (fun t : ℝ => L (NormedSpace.exp (t • X))) (L (NormedSpace.exp (s • X) * X)) s := by
  set_option backward.isDefEq.respectTransparency false in
  open scoped Matrix.Norms.Frobenius in
  exact L.toContinuousLinearMap.hasFDerivAt.comp_hasDerivAt s (hasDerivAt_exp_smul X s)

lemma hasDerivAt_linearMap_exp_smul_zero {ι : Type*} [Fintype ι] [DecidableEq ι]
    (L : Matrix ι ι ℝ →ₗ[ℝ] ℝ) (X : Matrix ι ι ℝ) :
    HasDerivAt (fun t : ℝ => L (NormedSpace.exp (t • X))) (L X) 0 := by
  simpa [zero_smul, NormedSpace.exp_zero, one_mul] using hasDerivAt_linearMap_exp_smul L X 0

/-! ## Section 2: Block-diagonal and Kronecker matrices, local orthogonal reduction -/

def blockDiag1 {d : ℕ} (O : Matrix (Fin d) (Fin d) ℝ) : Matrix (BallIndex d) (BallIndex d) ℝ :=
  Matrix.of fun a b =>
    match a, b with
    | none, none => 1
    | some i, some j => O i j
    | _, _ => 0

def blockDiag0 {d : ℕ} (S : Matrix (Fin d) (Fin d) ℝ) : Matrix (BallIndex d) (BallIndex d) ℝ :=
  Matrix.of fun a b =>
    match a, b with
    | some i, some j => S i j
    | _, _ => 0

def kron {m n : ℕ} (A : Matrix (BallIndex m) (BallIndex m) ℝ)
    (B : Matrix (BallIndex n) (BallIndex n) ℝ) : Matrix (JointIndex m n) (JointIndex m n) ℝ :=
  Matrix.of fun p q => A p.1 q.1 * B p.2 q.2

def hatVec {d : ℕ} (v : Fin d → ℝ) : BallIndex d → ℝ
  | none => 1
  | some i => v i

lemma hatVec_mem_ballStates {d : ℕ} (v : Fin d → ℝ) :
    hatVec v ∈ ballStates d ↔ dotProduct v v ≤ 1 := by
  simp only [ballStates, Set.mem_setOf_eq, hatVec, blochNormSq, dotProduct, true_and]
  have : ∀ i : Fin d, v i ^ 2 = v i * v i := fun i => sq (v i)
  simp_rw [this]

lemma hatVec_mem_pureBallStates {d : ℕ} (v : Fin d → ℝ) :
    hatVec v ∈ pureBallStates d ↔ dotProduct v v = 1 := by
  simp only [pureBallStates, Set.mem_setOf_eq, hatVec, blochNormSq, dotProduct, true_and]
  have : ∀ i : Fin d, v i ^ 2 = v i * v i := fun i => sq (v i)
  simp_rw [this]

lemma blockDiag1_one {d : ℕ} :
    blockDiag1 (1 : Matrix (Fin d) (Fin d) ℝ) = 1 := by
  ext a b
  cases a <;> cases b <;> simp [blockDiag1, Matrix.one_apply]

lemma blockDiag1_mul {d : ℕ} (A B : Matrix (Fin d) (Fin d) ℝ) :
    blockDiag1 A * blockDiag1 B = blockDiag1 (A * B) := by
  ext a b
  cases a <;> cases b <;>
    simp [blockDiag1, Matrix.mul_apply, Fintype.sum_option]

lemma blockDiag1_transpose {d : ℕ} (A : Matrix (Fin d) (Fin d) ℝ) :
    (blockDiag1 A)ᵀ = blockDiag1 Aᵀ := by
  ext a b
  cases a <;> cases b <;> simp [blockDiag1]

lemma blockDiag0_mul_blockDiag1 {d : ℕ} (S O : Matrix (Fin d) (Fin d) ℝ) :
    blockDiag0 S * blockDiag1 O = blockDiag0 (S * O) := by
  ext a b
  cases a <;> cases b <;> simp [blockDiag0, blockDiag1, Matrix.mul_apply, Fintype.sum_option]

lemma blockDiag1_mul_blockDiag0 {d : ℕ} (O S : Matrix (Fin d) (Fin d) ℝ) :
    blockDiag1 O * blockDiag0 S = blockDiag0 (O * S) := by
  ext a b
  cases a <;> cases b <;> simp [blockDiag0, blockDiag1, Matrix.mul_apply, Fintype.sum_option]

lemma blockDiag1_mulVec_hatVec {d : ℕ} (O : Matrix (Fin d) (Fin d) ℝ) (v : Fin d → ℝ) :
    blockDiag1 O *ᵥ hatVec v = hatVec (O *ᵥ v) := by
  ext a
  cases a <;> simp [blockDiag1, hatVec, Matrix.mulVec, dotProduct, Fintype.sum_option]

lemma kron_one {m n : ℕ} :
    kron (1 : Matrix (BallIndex m) (BallIndex m) ℝ) (1 : Matrix (BallIndex n) (BallIndex n) ℝ) = 1 := by
  ext ⟨a₁, b₁⟩ ⟨a₂, b₂⟩
  by_cases ha : a₁ = a₂ <;> by_cases hb : b₁ = b₂ <;>
    simp [kron, Matrix.one_apply, ha, hb]

lemma kron_mul {m n : ℕ} (A₁ A₂ : Matrix (BallIndex m) (BallIndex m) ℝ)
    (B₁ B₂ : Matrix (BallIndex n) (BallIndex n) ℝ) :
    kron A₁ B₁ * kron A₂ B₂ = kron (A₁ * A₂) (B₁ * B₂) := by
  ext ⟨a₁, b₁⟩ ⟨a₂, b₂⟩
  simp only [kron, Matrix.of_apply, Matrix.mul_apply, Fintype.sum_prod_type]
  rw [Finset.sum_mul_sum]
  refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun b _ => by ring

lemma kron_transpose {m n : ℕ} (A : Matrix (BallIndex m) (BallIndex m) ℝ)
    (B : Matrix (BallIndex n) (BallIndex n) ℝ) :
    (kron A B)ᵀ = kron Aᵀ Bᵀ := by
  ext ⟨a₁, b₁⟩ ⟨a₂, b₂⟩
  simp [kron]

lemma kron_mulVec_product {m n : ℕ} (A : Matrix (BallIndex m) (BallIndex m) ℝ)
    (B : Matrix (BallIndex n) (BallIndex n) ℝ) (x : BallIndex m → ℝ) (y : BallIndex n → ℝ) :
    kron A B *ᵥ product x y = product (A *ᵥ x) (B *ᵥ y) := by
  ext ⟨a, b⟩
  simp only [kron, product, Matrix.mulVec, dotProduct, Matrix.of_apply, Fintype.sum_prod_type]
  rw [Finset.sum_mul_sum]
  refine Finset.sum_congr rfl fun a' _ => Finset.sum_congr rfl fun b' _ => by ring

lemma kron_smul_left {m n : ℕ} (c : ℝ) (A : Matrix (BallIndex m) (BallIndex m) ℝ)
    (B : Matrix (BallIndex n) (BallIndex n) ℝ) :
    kron (c • A) B = c • kron A B := by
  ext p q; simp [kron]; ring

lemma kron_smul_right {m n : ℕ} (c : ℝ) (A : Matrix (BallIndex m) (BallIndex m) ℝ)
    (B : Matrix (BallIndex n) (BallIndex n) ℝ) :
    kron A (c • B) = c • kron A B := by
  ext p q; simp [kron]; ring

lemma blockDiag0_smul {d : ℕ} (c : ℝ) (S : Matrix (Fin d) (Fin d) ℝ) :
    blockDiag0 (c • S) = c • blockDiag0 S := by
  ext a b; cases a <;> cases b <;> simp [blockDiag0]

lemma exp_mul_exp_neg {ι : Type*} [Fintype ι] [DecidableEq ι] (A : Matrix ι ι ℝ) :
    NormedSpace.exp A * NormedSpace.exp (-A) = 1 := by
  rw [← Matrix.exp_add_of_commute A (-A) (Commute.neg_right rfl), add_neg_cancel, NormedSpace.exp_zero]

lemma exp_neg_mul_exp {ι : Type*} [Fintype ι] [DecidableEq ι] (A : Matrix ι ι ℝ) :
    NormedSpace.exp (-A) * NormedSpace.exp A = 1 := by
  rw [← Matrix.exp_add_of_commute (-A) A (Commute.neg_left rfl), neg_add_cancel, NormedSpace.exp_zero]

lemma exp_kron_blockDiag0_left {m n : ℕ} (S : Matrix (Fin m) (Fin m) ℝ) :
    NormedSpace.exp (kron (blockDiag0 S) (1 : Matrix (BallIndex n) (BallIndex n) ℝ)) =
      kron (blockDiag1 (NormedSpace.exp S)) 1 := by
  set_option backward.isDefEq.respectTransparency false in
  open scoped Matrix.Norms.Frobenius in
  let A := kron (blockDiag0 S) (1 : Matrix (BallIndex n) (BallIndex n) ℝ)
  let Φ : Matrix (Fin m) (Fin m) ℝ →L[ℝ] Matrix (JointIndex m n) (JointIndex m n) ℝ :=
    ({ toFun := fun M => kron (blockDiag0 M) 1
       map_add' := fun M₁ M₂ => by ext ⟨a₁, b₁⟩ ⟨a₂, b₂⟩; cases a₁ <;> cases a₂ <;> simp [kron, blockDiag0, add_mul]
       map_smul' := fun c M => by simp [blockDiag0_smul, kron_smul_left] } :
      Matrix (Fin m) (Fin m) ℝ →ₗ[ℝ] Matrix (JointIndex m n) (JointIndex m n) ℝ).toContinuousLinearMap
  let C0 : Matrix (JointIndex m n) (JointIndex m n) ℝ :=
    kron (Matrix.of fun a b => match a, b with | none, none => 1 | _, _ => 0) 1
  have hdecomp : ∀ M : Matrix (Fin m) (Fin m) ℝ, kron (blockDiag1 M) (1 : Matrix (BallIndex n) (BallIndex n) ℝ) = C0 + Φ M := by
    intro M
    ext ⟨a₁, b₁⟩ ⟨a₂, b₂⟩
    cases a₁ <;> cases a₂ <;> simp [kron, blockDiag1, blockDiag0, C0, Φ]
  let f : ℝ → Matrix (JointIndex m n) (JointIndex m n) ℝ :=
    fun t => NormedSpace.exp ((-t) • A) * kron (blockDiag1 (NormedSpace.exp (t • S))) 1
  have hf_deriv : ∀ t : ℝ, HasDerivAt f 0 t := by
    intro t
    have h1 : HasDerivAt (fun s : ℝ => NormedSpace.exp ((-s) • A))
        (-(NormedSpace.exp ((-t) • A) * A)) t := by
      have hneg := hasDerivAt_exp_smul_const (-A) t
      have heq : (fun s : ℝ => NormedSpace.exp ((-s) • A)) =
          fun s : ℝ => NormedSpace.exp (s • (-A)) := funext fun s => by simp [neg_smul, smul_neg]
      rw [heq]
      simpa [neg_smul, smul_neg, mul_neg] using hneg
    have h2 : HasDerivAt (fun s : ℝ => kron (blockDiag1 (NormedSpace.exp (s • S)))
          (1 : Matrix (BallIndex n) (BallIndex n) ℝ))
        (kron (blockDiag0 (NormedSpace.exp (t • S) * S)) 1) t := by
      have hcomp := Φ.hasFDerivAt.comp_hasDerivAt t (hasDerivAt_exp_smul_const S t)
      have hadd := (hasDerivAt_const t C0).add hcomp
      rw [zero_add] at hadd
      refine hadd.congr_of_eventuallyEq (Filter.Eventually.of_forall fun s => ?_)
      exact hdecomp (NormedSpace.exp (s • S))
    have hmul := h1.mul h2
    have hcalc : -(NormedSpace.exp ((-t) • A) * A) * kron (blockDiag1 (NormedSpace.exp (t • S))) 1 +
        NormedSpace.exp ((-t) • A) * kron (blockDiag0 (NormedSpace.exp (t • S) * S)) 1 = 0 := by
      have hcomm : S * NormedSpace.exp (t • S) = NormedSpace.exp (t • S) * S := by
        have h1 : Commute S (t • S) := Commute.smul_right rfl t
        exact (h1.exp_right).eq
      have hA_mul : A * kron (blockDiag1 (NormedSpace.exp (t • S))) 1 =
          kron (blockDiag0 (NormedSpace.exp (t • S) * S)) 1 := by
        dsimp only [A]
        rw [kron_mul, blockDiag0_mul_blockDiag1, one_mul, hcomm]
      rw [neg_mul, mul_assoc, hA_mul, neg_add_cancel]
    exact hcalc ▸ hmul
  have hconst : f 1 = f 0 := is_const_of_deriv_eq_zero
    (fun s => (hf_deriv s).differentiableAt) (fun s => (hf_deriv s).deriv) 1 0
  have hf0 : f 0 = 1 := by simp [f, NormedSpace.exp_zero, blockDiag1_one, kron_one]
  rw [hf0] at hconst
  have hmul := congrArg (NormedSpace.exp A * ·) hconst
  simp only [f, ← mul_assoc, mul_one, neg_one_smul, one_smul] at hmul
  rw [exp_mul_exp_neg A, one_mul] at hmul
  exact hmul.symm

lemma exp_kron_blockDiag0_right {m n : ℕ} (T : Matrix (Fin n) (Fin n) ℝ) :
    NormedSpace.exp (kron (1 : Matrix (BallIndex m) (BallIndex m) ℝ) (blockDiag0 T)) =
      kron 1 (blockDiag1 (NormedSpace.exp T)) := by
  set_option backward.isDefEq.respectTransparency false in
  open scoped Matrix.Norms.Frobenius in
  let A := kron (1 : Matrix (BallIndex m) (BallIndex m) ℝ) (blockDiag0 T)
  let Φ : Matrix (Fin n) (Fin n) ℝ →L[ℝ] Matrix (JointIndex m n) (JointIndex m n) ℝ :=
    ({ toFun := fun M => kron 1 (blockDiag0 M)
       map_add' := fun M₁ M₂ => by ext ⟨a₁, b₁⟩ ⟨a₂, b₂⟩; cases b₁ <;> cases b₂ <;> simp [kron, blockDiag0, mul_add]
       map_smul' := fun c M => by simp [blockDiag0_smul, kron_smul_right] } :
      Matrix (Fin n) (Fin n) ℝ →ₗ[ℝ] Matrix (JointIndex m n) (JointIndex m n) ℝ).toContinuousLinearMap
  let C0 : Matrix (JointIndex m n) (JointIndex m n) ℝ :=
    kron 1 (Matrix.of fun a b => match a, b with | none, none => 1 | _, _ => 0)
  have hdecomp : ∀ M : Matrix (Fin n) (Fin n) ℝ, kron (1 : Matrix (BallIndex m) (BallIndex m) ℝ) (blockDiag1 M) = C0 + Φ M := by
    intro M
    ext ⟨a₁, b₁⟩ ⟨a₂, b₂⟩
    cases b₁ <;> cases b₂ <;> simp [kron, blockDiag1, blockDiag0, C0, Φ]
  let f : ℝ → Matrix (JointIndex m n) (JointIndex m n) ℝ :=
    fun t => NormedSpace.exp ((-t) • A) * kron 1 (blockDiag1 (NormedSpace.exp (t • T)))
  have hf_deriv : ∀ t : ℝ, HasDerivAt f 0 t := by
    intro t
    have h1 : HasDerivAt (fun s : ℝ => NormedSpace.exp ((-s) • A))
        (-(NormedSpace.exp ((-t) • A) * A)) t := by
      have hneg := hasDerivAt_exp_smul_const (-A) t
      have heq : (fun s : ℝ => NormedSpace.exp ((-s) • A)) =
          fun s : ℝ => NormedSpace.exp (s • (-A)) := funext fun s => by simp [neg_smul, smul_neg]
      rw [heq]
      simpa [neg_smul, smul_neg, mul_neg] using hneg
    have h2 : HasDerivAt (fun s : ℝ => kron (1 : Matrix (BallIndex m) (BallIndex m) ℝ)
          (blockDiag1 (NormedSpace.exp (s • T))))
        (kron 1 (blockDiag0 (NormedSpace.exp (t • T) * T))) t := by
      have hcomp := Φ.hasFDerivAt.comp_hasDerivAt t (hasDerivAt_exp_smul_const T t)
      have hadd := (hasDerivAt_const t C0).add hcomp
      rw [zero_add] at hadd
      refine hadd.congr_of_eventuallyEq (Filter.Eventually.of_forall fun s => ?_)
      exact hdecomp (NormedSpace.exp (s • T))
    have hmul := h1.mul h2
    have hcalc : -(NormedSpace.exp ((-t) • A) * A) * kron 1 (blockDiag1 (NormedSpace.exp (t • T))) +
        NormedSpace.exp ((-t) • A) * kron 1 (blockDiag0 (NormedSpace.exp (t • T) * T)) = 0 := by
      have hcomm : T * NormedSpace.exp (t • T) = NormedSpace.exp (t • T) * T := by
        have h1 : Commute T (t • T) := Commute.smul_right rfl t
        exact (h1.exp_right).eq
      have hA_mul : A * kron 1 (blockDiag1 (NormedSpace.exp (t • T))) =
          kron 1 (blockDiag0 (NormedSpace.exp (t • T) * T)) := by
        dsimp only [A]
        rw [kron_mul, blockDiag0_mul_blockDiag1, one_mul, hcomm]
      rw [neg_mul, mul_assoc, hA_mul, neg_add_cancel]
    exact hcalc ▸ hmul
  have hconst : f 1 = f 0 := is_const_of_deriv_eq_zero
    (fun s => (hf_deriv s).differentiableAt) (fun s => (hf_deriv s).deriv) 1 0
  have hf0 : f 0 = 1 := by simp [f, NormedSpace.exp_zero, blockDiag1_one, kron_one]
  rw [hf0] at hconst
  have hmul := congrArg (NormedSpace.exp A * ·) hconst
  simp only [f, ← mul_assoc, mul_one, neg_one_smul, one_smul] at hmul
  rw [exp_mul_exp_neg A, one_mul] at hmul
  exact hmul.symm

lemma exp_skew_orth {d : ℕ} {S : Matrix (Fin d) (Fin d) ℝ} (hS : Sᵀ = -S) :
    (NormedSpace.exp S)ᵀ * NormedSpace.exp S = 1 := by
  rw [← Matrix.exp_transpose, hS]
  exact exp_neg_mul_exp S

lemma mem_matrices_apply {ι : Type*} [Fintype ι] [DecidableEq ι]
    {H : Subgroup (Reversible ι)} {M : Matrix ι ι ℝ} (hM : M ∈ matrices H) :
    ∃ T ∈ H, ∀ z, T z = M *ᵥ z := by
  obtain ⟨T, hT, rfl⟩ := hM
  refine ⟨T, hT, fun z => ?_⟩
  simpa [Matrix.toLin'_apply] using
    (congrArg (fun f : (ι → ℝ) →ₗ[ℝ] (ι → ℝ) => f z) (Matrix.toLin'_toMatrix' T.toLinearMap)).symm

lemma toMatrix'_mulVec_eq {ι : Type*} [Fintype ι] [DecidableEq ι]
    (T : Reversible ι) (z : ι → ℝ) :
    LinearMap.toMatrix' T.toLinearMap *ᵥ z = T z := by
  simpa [Matrix.toLin'_apply] using
    congrArg (fun f : (ι → ℝ) →ₗ[ℝ] (ι → ℝ) => f z) (Matrix.toLin'_toMatrix' T.toLinearMap)

lemma matrices_isClosedMatGroup {ι : Type*} [Fintype ι] [DecidableEq ι]
    {H : Subgroup (Reversible ι)} (hComp : IsCompact (matrices H)) :
    IsClosedMatGroup (matrices H) where
  isClosed := hComp.isClosed
  one_mem := ⟨1, H.one_mem, by simpa using LinearMap.toMatrix'_id⟩
  mul_mem := by
    rintro A ⟨TA, hTA, rfl⟩ B ⟨TB, hTB, rfl⟩
    refine ⟨TA * TB, H.mul_mem hTA hTB, ?_⟩
    rw [← LinearMap.toMatrix'_comp]
    rfl
  inv_mem := by
    rintro A ⟨T, hT, rfl⟩
    have hmul1 : LinearMap.toMatrix' T.toLinearMap * LinearMap.toMatrix' (T⁻¹ : Reversible ι).toLinearMap = 1 := by
      rw [← LinearMap.toMatrix'_comp]
      change LinearMap.toMatrix' ((T * T⁻¹ : Reversible ι).toLinearMap) = 1
      simp [LinearMap.toMatrix'_id]
    have hmul2 : LinearMap.toMatrix' (T⁻¹ : Reversible ι).toLinearMap * LinearMap.toMatrix' T.toLinearMap = 1 := by
      rw [← LinearMap.toMatrix'_comp]
      change LinearMap.toMatrix' ((T⁻¹ * T : Reversible ι).toLinearMap) = 1
      simp [LinearMap.toMatrix'_id]
    have hu : IsUnit (LinearMap.toMatrix' T.toLinearMap) :=
      ⟨⟨LinearMap.toMatrix' T.toLinearMap, LinearMap.toMatrix' (T⁻¹ : Reversible ι).toLinearMap,
        hmul1, hmul2⟩, rfl⟩
    have hinv_eq : (LinearMap.toMatrix' T.toLinearMap)⁻¹ =
        LinearMap.toMatrix' (T⁻¹ : Reversible ι).toLinearMap := by
      have hdet : IsUnit (LinearMap.toMatrix' T.toLinearMap).det :=
        (Matrix.isUnit_iff_isUnit_det _).mp hu
      calc (LinearMap.toMatrix' T.toLinearMap)⁻¹
        = (LinearMap.toMatrix' T.toLinearMap)⁻¹ *
            (LinearMap.toMatrix' T.toLinearMap * LinearMap.toMatrix' (T⁻¹ : Reversible ι).toLinearMap) := by
            rw [hmul1, mul_one]
        _ = ((LinearMap.toMatrix' T.toLinearMap)⁻¹ * LinearMap.toMatrix' T.toLinearMap) *
            LinearMap.toMatrix' (T⁻¹ : Reversible ι).toLinearMap := (mul_assoc _ _ _).symm
        _ = LinearMap.toMatrix' (T⁻¹ : Reversible ι).toLinearMap := by
            rw [Matrix.nonsing_inv_mul _ hdet, one_mul]
    exact ⟨hu, hinv_eq ▸ ⟨T⁻¹, H.inv_mem hT, rfl⟩⟩

def orthSet {d : ℕ} (H : Subgroup (Reversible (BallIndex d))) :
    Set (Matrix (Fin d) (Fin d) ℝ) :=
  {O | blockDiag1 O ∈ matrices H}

lemma ballDynamics_blockDiag1 {d : ℕ} {H : Subgroup (Reversible (BallIndex d))}
    (hH : BallDynamics d H) {T : Reversible (BallIndex d)} (hT : T ∈ H) :
    ∃ O : Matrix (Fin d) (Fin d) ℝ,
      Oᵀ * O = 1 ∧ LinearMap.toMatrix' T.toLinearMap = blockDiag1 O := by
  let M := LinearMap.toMatrix' T.toLinearMap
  let M' := LinearMap.toMatrix' (T⁻¹ : Reversible (BallIndex d)).toLinearMap
  have hMM' : M * M' = 1 := by
    change LinearMap.toMatrix' T.toLinearMap * LinearMap.toMatrix' (T⁻¹ : Reversible (BallIndex d)).toLinearMap = 1
    rw [← LinearMap.toMatrix'_comp]
    change LinearMap.toMatrix' ((T * T⁻¹ : Reversible (BallIndex d)).toLinearMap) = 1
    simp [LinearMap.toMatrix'_id]
  have hM'M : M' * M = 1 := by
    change LinearMap.toMatrix' (T⁻¹ : Reversible (BallIndex d)).toLinearMap * LinearMap.toMatrix' T.toLinearMap = 1
    rw [← LinearMap.toMatrix'_comp]
    change LinearMap.toMatrix' ((T⁻¹ * T : Reversible (BallIndex d)).toLinearMap) = 1
    simp [LinearMap.toMatrix'_id]
  have hunitM : ∀ x, (M *ᵥ x) none = x none := fun x => by
    rw [toMatrix'_mulVec_eq]; exact hH.preservesUnit T hT x
  have hunitM' : ∀ x, (M' *ᵥ x) none = x none := fun x => by
    rw [toMatrix'_mulVec_eq]; exact hH.preservesUnit T⁻¹ (H.inv_mem hT) x
  have hM00 : M none none = 1 := by
    have := hunitM (Pi.single none 1); simpa [Matrix.mulVec_single] using this
  have hM0j : ∀ j : Fin d, M none (some j) = 0 := fun j => by
    have := hunitM (Pi.single (some j) 1); simpa [Matrix.mulVec_single] using this
  have hM'00 : M' none none = 1 := by
    have := hunitM' (Pi.single none 1); simpa [Matrix.mulVec_single] using this
  have hM'0j : ∀ j : Fin d, M' none (some j) = 0 := fun j => by
    have := hunitM' (Pi.single (some j) 1); simpa [Matrix.mulVec_single] using this
  let c : Fin d → ℝ := fun i => M (some i) none
  let O : Matrix (Fin d) (Fin d) ℝ := Matrix.of fun i j => M (some i) (some j)
  let O' : Matrix (Fin d) (Fin d) ℝ := Matrix.of fun i j => M' (some i) (some j)
  have hM_hat : ∀ v : Fin d → ℝ, M *ᵥ hatVec v = hatVec (c + O *ᵥ v) := by
    intro v
    ext a
    cases a with
    | none => simp [hunitM, hatVec]
    | some i =>
      simp [Matrix.mulVec, dotProduct, Fintype.sum_option, hatVec, c, O]
  have hpres : ∀ v : Fin d → ℝ, dotProduct v v ≤ 1 →
      dotProduct (c + O *ᵥ v) (c + O *ᵥ v) ≤ 1 := by
    intro v hv
    have h1 : M *ᵥ hatVec v ∈ ballStates d := by
      rw [toMatrix'_mulVec_eq]
      exact hH.preservesStates T hT ((hatVec_mem_ballStates v).mpr hv)
    rw [hM_hat, hatVec_mem_ballStates] at h1
    exact h1
  have hsurj : ∀ w : Fin d → ℝ, dotProduct w w ≤ 1 →
      ∃ v : Fin d → ℝ, dotProduct v v ≤ 1 ∧ c + O *ᵥ v = w := by
    intro w hw
    let x := M' *ᵥ hatVec w
    have hx_ball : x ∈ ballStates d := by
      dsimp only [x]
      rw [toMatrix'_mulVec_eq]
      exact hH.preservesStates T⁻¹ (H.inv_mem hT) ((hatVec_mem_ballStates w).mpr hw)
    let v : Fin d → ℝ := fun i => x (some i)
    have hx_eq : x = hatVec v := by
      ext a; cases a with
      | none => exact hx_ball.1
      | some i => rfl
    have hv_le : dotProduct v v ≤ 1 := (hatVec_mem_ballStates v).mp (hx_eq ▸ hx_ball)
    have hMv : M *ᵥ hatVec v = hatVec w := by
      rw [← hx_eq]; dsimp only [x]; rw [Matrix.mulVec_mulVec, hMM', Matrix.one_mulVec]
    rw [hM_hat] at hMv
    refine ⟨v, hv_le, ?_⟩
    ext i
    exact congrFun hMv (some i)
  have hc0 : c = 0 := by
    by_contra hne
    have hpos : 0 < dotProduct c c := dotProduct_self_pos_of_ne_zero hne
    let r := Real.sqrt (dotProduct c c)
    have hr_pos : 0 < r := Real.sqrt_pos.mpr hpos
    have hr_sq : r * r = dotProduct c c := Real.mul_self_sqrt hpos.le
    let u : Fin d → ℝ := r⁻¹ • c
    have hu : dotProduct u u = 1 := by
      simp only [u, smul_dotProduct, dotProduct_smul, smul_eq_mul]
      rw [← hr_sq]; field_simp [hr_pos.ne']
    have hnu : dotProduct (-u) (-u) ≤ 1 := by simpa using hu.le
    obtain ⟨v, hv_le, hcov⟩ := hsurj (-u) hnu
    have hnegv : dotProduct (-v) (-v) ≤ 1 := by simpa using hv_le
    have h1 := hpres (-v) hnegv
    have hOv : O *ᵥ v = -u - c := eq_sub_of_add_eq' hcov
    have hcomb : c + O *ᵥ (-v) = (2 * r + 1) • u := by
      rw [Matrix.mulVec_neg, hOv]
      ext i
      simp only [Pi.add_apply, Pi.neg_apply, Pi.sub_apply, Pi.smul_apply, smul_eq_mul, u]
      have : r * (r⁻¹ * c i) = c i := by field_simp [hr_pos.ne']
      linarith
    rw [hcomb] at h1
    simp only [smul_dotProduct, dotProduct_smul, smul_eq_mul, hu, mul_one] at h1
    nlinarith
  -- Now c = 0; check O' * O = 1 and O preserves norm
  have hM'c0 : ∀ i, M' (some i) none = 0 := by
    intro i
    have h1 := congrFun (congrFun hM'M (some i)) none
    simp only [Matrix.mul_apply, Fintype.sum_option, hM00, mul_one, Matrix.one_apply_ne (Option.some_ne_none i)] at h1
    have hsum : ∑ j : Fin d, M' (some i) (some j) * M (some j) none = 0 :=
      Finset.sum_eq_zero fun j _ => by
        have : M (some j) none = 0 := congrFun hc0 j
        rw [this, mul_zero]
    linarith
  have hO'O : O' * O = 1 := by
    ext i j
    have h1 := congrFun (congrFun hM'M (some i)) (some j)
    simp only [Matrix.mul_apply, Fintype.sum_option, hM0j, mul_zero, zero_add,
      Matrix.one_apply, Option.some.injEq] at h1
    simpa [O', O, Matrix.mul_apply, Matrix.one_apply] using h1
  have hM'_hat : ∀ v : Fin d → ℝ, M' *ᵥ hatVec v = hatVec (O' *ᵥ v) := by
    intro v; ext a; cases a with
    | none => simp [hunitM', hatVec]
    | some i => simp [Matrix.mulVec, dotProduct, Fintype.sum_option, hatVec, hM'c0, O']
  have hpres' : ∀ v : Fin d → ℝ, dotProduct v v ≤ 1 → dotProduct (O' *ᵥ v) (O' *ᵥ v) ≤ 1 := by
    intro v hv
    have h1 : M' *ᵥ hatVec v ∈ ballStates d := by
      rw [toMatrix'_mulVec_eq]
      exact hH.preservesStates T⁻¹ (H.inv_mem hT) ((hatVec_mem_ballStates v).mpr hv)
    rw [hM'_hat, hatVec_mem_ballStates] at h1
    exact h1
  have hnorm_le : ∀ v : Fin d → ℝ, dotProduct (O *ᵥ v) (O *ᵥ v) ≤ dotProduct v v := by
    intro v
    by_cases hv : v = 0
    · subst hv; simp
    · let r := Real.sqrt (dotProduct v v)
      have hr_pos : 0 < r := Real.sqrt_pos.mpr (dotProduct_self_pos_of_ne_zero hv)
      have hr_sq : r * r = dotProduct v v := Real.mul_self_sqrt (dotProduct_self_pos_of_ne_zero hv).le
      have h1 := hpres (r⁻¹ • v) (by
        simp only [smul_dotProduct, dotProduct_smul, smul_eq_mul]
        rw [← hr_sq]; field_simp [hr_pos.ne']; exact le_rfl)
      rw [hc0, zero_add, Matrix.mulVec_smul] at h1
      simp only [smul_dotProduct, dotProduct_smul, smul_eq_mul] at h1
      have hmul := mul_le_mul_of_nonneg_left h1 (mul_nonneg hr_pos.le hr_pos.le)
      have hlhs : r * r * (r⁻¹ * (r⁻¹ * dotProduct (O *ᵥ v) (O *ᵥ v))) = dotProduct (O *ᵥ v) (O *ᵥ v) := by
        field_simp [hr_pos.ne']
      rw [hlhs, mul_one, hr_sq] at hmul
      exact hmul
  have hnorm_le' : ∀ v : Fin d → ℝ, dotProduct (O' *ᵥ v) (O' *ᵥ v) ≤ dotProduct v v := by
    intro v
    by_cases hv : v = 0
    · subst hv; simp
    · let r := Real.sqrt (dotProduct v v)
      have hr_pos : 0 < r := Real.sqrt_pos.mpr (dotProduct_self_pos_of_ne_zero hv)
      have hr_sq : r * r = dotProduct v v := Real.mul_self_sqrt (dotProduct_self_pos_of_ne_zero hv).le
      have h1 := hpres' (r⁻¹ • v) (by
        simp only [smul_dotProduct, dotProduct_smul, smul_eq_mul]
        rw [← hr_sq]; field_simp [hr_pos.ne']; exact le_rfl)
      rw [Matrix.mulVec_smul] at h1
      simp only [smul_dotProduct, dotProduct_smul, smul_eq_mul] at h1
      have hmul := mul_le_mul_of_nonneg_left h1 (mul_nonneg hr_pos.le hr_pos.le)
      have hlhs : r * r * (r⁻¹ * (r⁻¹ * dotProduct (O' *ᵥ v) (O' *ᵥ v))) = dotProduct (O' *ᵥ v) (O' *ᵥ v) := by
        field_simp [hr_pos.ne']
      rw [hlhs, mul_one, hr_sq] at hmul
      exact hmul
  have hnorm_eq : ∀ v : Fin d → ℝ, dotProduct (O *ᵥ v) (O *ᵥ v) = dotProduct v v := by
    intro v
    have h1 := hnorm_le v
    have h2 := hnorm_le' (O *ᵥ v)
    rw [Matrix.mulVec_mulVec, hO'O, Matrix.one_mulVec] at h2
    linarith
  have hO_orth : Oᵀ * O = 1 := by
    apply sub_eq_zero.mp
    apply eq_zero_of_symm_quadratic_zero
    · simp [Matrix.transpose_sub, Matrix.transpose_mul]
    · intro v
      rw [Matrix.sub_mulVec, dotProduct_sub, Matrix.one_mulVec, ← Matrix.mulVec_mulVec,
        ← dotProduct_mulVec_left, hnorm_eq v, sub_self]
  refine ⟨O, hO_orth, ?_⟩
  change M = blockDiag1 O
  ext a b
  cases a with
  | none =>
    cases b with
    | none => simpa [blockDiag1] using hM00
    | some j => simpa [blockDiag1] using hM0j j
  | some i =>
    cases b with
    | none => simpa [blockDiag1] using congrFun hc0 i
    | some j => rfl

lemma orthSet_isTransitiveOrthGroup {d : ℕ} {H : Subgroup (Reversible (BallIndex d))}
    (hH : BallDynamics d H) : IsTransitiveOrthGroup d (orthSet H) where
  one_mem := by
    refine ⟨1, H.one_mem, ?_⟩
    rw [blockDiag1_one]
    exact LinearMap.toMatrix'_id
  mul_mem := by
    rintro A ⟨TA, hTA, hA⟩ B ⟨TB, hTB, hB⟩
    refine ⟨TA * TB, H.mul_mem hTA hTB, ?_⟩
    rw [← blockDiag1_mul, ← hA, ← hB, ← LinearMap.toMatrix'_comp]
    rfl
  orth := by
    rintro A ⟨T, hT, hA⟩
    obtain ⟨O, hO, hTO⟩ := ballDynamics_blockDiag1 hH hT
    have hAO : A = O := by
      ext i j
      have := congrFun (congrFun (hA.symm.trans hTO) (some i)) (some j)
      simpa [blockDiag1] using this
    exact hAO ▸ hO
  inv_mem := by
    rintro A ⟨T, hT, hA⟩
    obtain ⟨O, hO, hTO⟩ := ballDynamics_blockDiag1 hH hT
    have hAO : A = O := by
      ext i j
      have := congrFun (congrFun (hA.symm.trans hTO) (some i)) (some j)
      simpa [blockDiag1] using this
    subst hAO
    refine ⟨T⁻¹, H.inv_mem hT, ?_⟩
    have hprod : LinearMap.toMatrix' (T⁻¹ : Reversible (BallIndex d)).toLinearMap * blockDiag1 A = 1 := by
      rw [← hTO, ← LinearMap.toMatrix'_comp]
      change LinearMap.toMatrix' ((T⁻¹ * T : Reversible (BallIndex d)).toLinearMap) = 1
      simp [LinearMap.toMatrix'_id]
    have h1 : blockDiag1 A * blockDiag1 Aᵀ = 1 := by
      rw [blockDiag1_mul, mul_eq_one_comm.mp hO, blockDiag1_one]
    calc LinearMap.toMatrix' (T⁻¹ : Reversible (BallIndex d)).toLinearMap
      = LinearMap.toMatrix' (T⁻¹ : Reversible (BallIndex d)).toLinearMap * (blockDiag1 A * blockDiag1 Aᵀ) := by
          rw [h1, mul_one]
      _ = (LinearMap.toMatrix' (T⁻¹ : Reversible (BallIndex d)).toLinearMap * blockDiag1 A) * blockDiag1 Aᵀ :=
          (mul_assoc _ _ _).symm
      _ = blockDiag1 Aᵀ := by rw [hprod, one_mul]
  transitive := by
    intro u v hu hv
    obtain ⟨T, hT, hTuv⟩ := hH.transitiveOnPureStates (hatVec u) ((hatVec_mem_pureBallStates u).mpr hu)
      (hatVec v) ((hatVec_mem_pureBallStates v).mpr hv)
    obtain ⟨O, _, hTO⟩ := ballDynamics_blockDiag1 hH hT
    refine ⟨O, ⟨T, hT, hTO⟩, ?_⟩
    have h1 : blockDiag1 O *ᵥ hatVec u = hatVec v := by
      rw [← hTO, toMatrix'_mulVec_eq, hTuv]
    rw [blockDiag1_mulVec_hatVec] at h1
    ext i
    exact congrFun h1 (some i)

lemma containsLocalDynamics_kron {m n : ℕ}
    {HA : Subgroup (Reversible (BallIndex m))} {HB : Subgroup (Reversible (BallIndex n))}
    {G : Subgroup (Reversible (JointIndex m n))}
    (hLocal : ContainsLocalDynamics HA HB G)
    {OA : Matrix (Fin m) (Fin m) ℝ} {OB : Matrix (Fin n) (Fin n) ℝ}
    (hOA : OA ∈ orthSet HA) (hOB : OB ∈ orthSet HB) :
    kron (blockDiag1 OA) (blockDiag1 OB) ∈ matrices G := by
  obtain ⟨TA, hTA, hTA_mat⟩ := hOA
  obtain ⟨TB, hTB, hTB_mat⟩ := hOB
  obtain ⟨T, hT, hTprod⟩ := hLocal TA hTA TB hTB
  refine ⟨T, hT, ?_⟩
  ext ⟨a₁, b₁⟩ ⟨a₂, b₂⟩
  have hsingle : Pi.single (a₂, b₂) (1 : ℝ) = product (Pi.single a₂ 1) (Pi.single b₂ 1) := by
    ext ⟨a, b⟩
    by_cases ha : a = a₂ <;> by_cases hb : b = b₂ <;> simp [product, Pi.single_apply, ha, hb]
  have h1 : (LinearMap.toMatrix' T.toLinearMap *ᵥ Pi.single (a₂, b₂) 1) (a₁, b₁) =
      (kron (blockDiag1 OA) (blockDiag1 OB) *ᵥ Pi.single (a₂, b₂) 1) (a₁, b₁) := by
    rw [toMatrix'_mulVec_eq, hsingle, hTprod, kron_mulVec_product, ← hTA_mat, ← hTB_mat,
      toMatrix'_mulVec_eq, toMatrix'_mulVec_eq]
  simpa [Matrix.mulVec_single] using h1

/-! ## Section 3: Admissible Tangent Space Entrywise Decomposition -/

noncomputable def ballEffectNeg {d : ℕ} (a : Fin d → ℝ) : BallIndex d → ℝ
  | none => 1 / 2
  | some i => -(a i) / 2

def unitEffect {d : ℕ} : BallIndex d → ℝ
  | none => 1
  | some _ => 0

noncomputable def coordEffect {d : ℕ} (k : Fin d) : BallIndex d → ℝ
  | none => 1 / 2
  | some i => if i = k then 1 / 2 else 0

lemma ballEffectNeg_mem {d : ℕ} {a : Fin d → ℝ} (ha : dotProduct a a = 1) :
    ballEffectNeg a ∈ ballEffects d := by
  intro x hx
  have hsum : ∑ i : BallIndex d, ballEffectNeg a i * x i =
      (1 - ∑ i : Fin d, a i * x (some i)) / 2 := by
    rw [Fintype.sum_option]
    simp only [ballEffectNeg, hx.1, mul_one]
    have h2 : ∑ i : Fin d, -(a i) / 2 * x (some i) = -(∑ i : Fin d, a i * x (some i)) / 2 := by
      rw [← Finset.sum_neg_distrib, Finset.sum_div]
      refine Finset.sum_congr rfl fun i _ => by ring
    rw [h2]; ring
  rw [hsum]
  have hcs : (∑ i : Fin d, a i * x (some i)) ^ 2 ≤ 1 := by
    have h1 := Finset.sum_mul_sq_le_sq_mul_sq Finset.univ a (fun i => x (some i))
    have ha2 : ∑ i : Fin d, a i ^ 2 = 1 := by
      simpa [dotProduct, sq] using ha
    have hx2 : ∑ i : Fin d, x (some i) ^ 2 ≤ 1 := hx.2
    rw [ha2, one_mul] at h1
    exact h1.trans hx2
  constructor <;> nlinarith

lemma unitEffect_mem {d : ℕ} : unitEffect (d := d) ∈ ballEffects d := by
  intro x hx
  have hsum : ∑ i : BallIndex d, unitEffect i * x i = 1 := by
    rw [Fintype.sum_option]
    simp [unitEffect, hx.1]
  rw [hsum]
  exact ⟨by norm_num, le_rfl⟩

lemma coordEffect_mem {d : ℕ} (k : Fin d) : coordEffect k ∈ ballEffects d := by
  intro x hx
  have hsum : ∑ i : BallIndex d, coordEffect k i * x i = (1 + x (some k)) / 2 := by
    rw [Fintype.sum_option]
    simp only [coordEffect, hx.1, mul_one, ite_mul, zero_mul, Finset.sum_ite_eq', Finset.mem_univ,
      ↓reduceIte]
    ring
  rw [hsum]
  have hsq : x (some k) ^ 2 ≤ 1 := by
    have h1 : x (some k) ^ 2 ≤ ∑ i : Fin d, x (some i) ^ 2 :=
      Finset.single_le_sum (f := fun i => x (some i) ^ 2) (fun i _ => sq_nonneg _) (Finset.mem_univ k)
    exact h1.trans hx.2
  constructor <;> nlinarith

lemma ball_tangent_entry_rels {d : ℕ} {M : Matrix (BallIndex d) (BallIndex d) ℝ}
    (hM : ∀ a : Fin d → ℝ, dotProduct a a = 1 →
      dotProduct (ballEffectNeg a) (M *ᵥ hatVec a) = 0) :
    (∀ i : Fin d, M none (some i) = M (some i) none) ∧
    (∀ i : Fin d, M (some i) (some i) = M none none) ∧
    (∀ i j : Fin d, i ≠ j → M (some i) (some j) = -M (some j) (some i)) := by
  have hexpand : ∀ a : Fin d → ℝ, dotProduct a a = 1 →
      M none none + ∑ j : Fin d, M none (some j) * a j -
      ∑ i : Fin d, a i * M (some i) none -
      ∑ i : Fin d, ∑ j : Fin d, a i * M (some i) (some j) * a j = 0 := by
    intro a ha
    have h0 := hM a ha
    simp only [dotProduct, Matrix.mulVec, Fintype.sum_option, ballEffectNeg, hatVec, mul_one] at h0
    have hrewrite :
        (1 / 2 : ℝ) * (M none none + ∑ j : Fin d, M none (some j) * a j) +
        ∑ i : Fin d, -(a i) / 2 * (M (some i) none + ∑ j : Fin d, M (some i) (some j) * a j) =
        (M none none + ∑ j : Fin d, M none (some j) * a j -
          ∑ i : Fin d, a i * M (some i) none -
          ∑ i : Fin d, ∑ j : Fin d, a i * M (some i) (some j) * a j) / 2 := by
      have h1 : ∑ i : Fin d, -(a i) / 2 * (M (some i) none + ∑ j : Fin d, M (some i) (some j) * a j) =
          -(∑ i : Fin d, a i * M (some i) none) / 2 -
          (∑ i : Fin d, ∑ j : Fin d, a i * M (some i) (some j) * a j) / 2 := by
        simp_rw [mul_add, Finset.sum_add_distrib, ← Finset.sum_neg_distrib, Finset.sum_div]
        have ha1 : ∑ i : Fin d, -(a i) / 2 * M (some i) none =
            ∑ i : Fin d, -(a i * M (some i) none) / 2 :=
          Finset.sum_congr rfl fun i _ => by ring
        have ha2 : ∑ i : Fin d, -(a i) / 2 * ∑ j : Fin d, M (some i) (some j) * a j =
            -(∑ i : Fin d, ∑ j : Fin d, a i * M (some i) (some j) * a j / 2) := by
          rw [← Finset.sum_neg_distrib]
          refine Finset.sum_congr rfl fun i _ => ?_
          rw [Finset.mul_sum, ← Finset.sum_neg_distrib]
          refine Finset.sum_congr rfl fun j _ => by ring
        rw [ha1, ha2, sub_eq_add_neg]
      rw [h1]; ring
    rw [hrewrite] at h0
    linarith
  have hdiag_sym : ∀ i : Fin d, M none (some i) = M (some i) none ∧ M (some i) (some i) = M none none := by
    intro i
    have hpos := hexpand (Pi.single i 1) (by simp)
    have hneg := hexpand (-Pi.single i 1) (by simp)
    simp only [Pi.single_apply, Pi.neg_apply, mul_ite, mul_one, mul_zero, mul_neg,
      ite_mul, one_mul, zero_mul, neg_mul, Finset.sum_ite_eq', Finset.mem_univ, ↓reduceIte,
      Finset.sum_neg_distrib] at hpos hneg
    constructor <;> linarith
  refine ⟨fun i => (hdiag_sym i).1, fun i => (hdiag_sym i).2, ?_⟩
  intro i j hij
  let s : ℝ := (Real.sqrt 2)⁻¹
  have hs2 : s * s = 1 / 2 := by
    dsimp only [s]
    have h2 : Real.sqrt 2 * Real.sqrt 2 = 2 := Real.mul_self_sqrt (by norm_num)
    have hpos : Real.sqrt 2 ≠ 0 := (Real.sqrt_pos.mpr (by norm_num)).ne'
    field_simp [hpos]
    linarith
  let a : Fin d → ℝ := s • (Pi.single i 1 + Pi.single j 1)
  have ha : dotProduct a a = 1 := by
    dsimp only [a]
    rw [smul_dotProduct, dotProduct_smul, add_dotProduct, dotProduct_add, dotProduct_add]
    simp only [smul_eq_mul, dotProduct_single, Pi.single_eq_same, Pi.single_eq_of_ne hij,
      Pi.single_eq_of_ne hij.symm]
    linarith [hs2]
  have h := hexpand a ha
  have hlin1 : ∑ k : Fin d, M none (some k) * a k = s * (M none (some i) + M none (some j)) := by
    simp only [a, Pi.smul_apply, Pi.add_apply, smul_eq_mul, mul_add, Finset.sum_add_distrib,
      Pi.single_apply, mul_ite, mul_one, mul_zero, Finset.sum_ite_eq', Finset.mem_univ, ↓reduceIte]
    ring
  have hlin2 : ∑ k : Fin d, a k * M (some k) none = s * (M (some i) none + M (some j) none) := by
    have hsplit : ∑ k : Fin d, a k * M (some k) none =
        ∑ k : Fin d, (s * M (some k) none * (Pi.single i (1 : ℝ) : Fin d → ℝ) k +
          s * M (some k) none * (Pi.single j (1 : ℝ) : Fin d → ℝ) k) :=
      Finset.sum_congr rfl fun k _ => by simp only [a, Pi.smul_apply, Pi.add_apply, smul_eq_mul]; ring
    rw [hsplit, Finset.sum_add_distrib]
    simp only [Pi.single_apply, mul_ite, mul_one, mul_zero, Finset.sum_ite_eq', Finset.mem_univ, ↓reduceIte]
    ring
  have hquad : ∑ k : Fin d, ∑ l : Fin d, a k * M (some k) (some l) * a l =
      (1 / 2 : ℝ) * (M (some i) (some i) + M (some i) (some j) + M (some j) (some i) + M (some j) (some j)) := by
    have hrow : ∀ k : Fin d, ∑ l : Fin d, a k * M (some k) (some l) * a l =
        a k * s * (M (some k) (some i) + M (some k) (some j)) := by
      intro k
      simp only [a, Pi.smul_apply, Pi.add_apply, smul_eq_mul, Pi.single_apply, mul_add,
        Finset.sum_add_distrib, mul_ite, mul_one, mul_zero, Finset.sum_ite_eq', Finset.mem_univ,
        ↓reduceIte]
      ring
    simp_rw [hrow]
    have hsplit : ∑ k : Fin d, a k * s * (M (some k) (some i) + M (some k) (some j)) =
        ∑ k : Fin d, (s * s * (M (some k) (some i) + M (some k) (some j)) * (Pi.single i (1 : ℝ) : Fin d → ℝ) k +
          s * s * (M (some k) (some i) + M (some k) (some j)) * (Pi.single j (1 : ℝ) : Fin d → ℝ) k) :=
      Finset.sum_congr rfl fun k _ => by simp only [a, Pi.smul_apply, Pi.add_apply, smul_eq_mul]; ring
    rw [hsplit, Finset.sum_add_distrib]
    simp only [Pi.single_apply, mul_ite, mul_one, mul_zero, Finset.sum_ite_eq', Finset.mem_univ, ↓reduceIte]
    rw [hs2]; ring
  rw [hlin1, hlin2, hquad, (hdiag_sym i).1, (hdiag_sym j).1, (hdiag_sym i).2, (hdiag_sym j).2] at h
  linarith

/-- Entrywise tangent space characterization for `X ∈ lieAlg (matrices G)`. -/
structure TangentRels {m n : ℕ} (X : Matrix (JointIndex m n) (JointIndex m n) ℝ) : Prop where
  row_unit : ∀ α β, X (none, none) (α, β) = 0
  A_off : ∀ β₁ β₂ i, X (none, β₁) (some i, β₂) = X (some i, β₁) (none, β₂)
  A_diag : ∀ β₁ β₂ i, X (some i, β₁) (some i, β₂) = X (none, β₁) (none, β₂)
  A_skew : ∀ β₁ β₂ i i', i ≠ i' → X (some i, β₁) (some i', β₂) = -X (some i', β₁) (some i, β₂)
  B_off : ∀ α₁ α₂ j, X (α₁, none) (α₂, some j) = X (α₁, some j) (α₂, none)
  B_diag : ∀ α₁ α₂ j, X (α₁, some j) (α₂, some j) = X (α₁, none) (α₂, none)
  B_skew : ∀ α₁ α₂ j j', j ≠ j' → X (α₁, some j) (α₂, some j') = -X (α₁, some j') (α₂, some j)

lemma lieAlg_tangentRels {m n : ℕ}
    {G : Subgroup (Reversible (JointIndex m n))}
    {states : Set (JointIndex m n → ℝ)}
    (hStates : AdmissibleComposite G states)
    {X : Matrix (JointIndex m n) (JointIndex m n) ℝ}
    (hX : X ∈ lieAlg (matrices G)) : TangentRels X := by
  -- Helper: derivative of productProbability e f (exp (t • X) *ᵥ z) at 0 is productProbability e f (X *ᵥ z)
  have hderiv_prob : ∀ (e : BallIndex m → ℝ) (f : BallIndex n → ℝ) (z : JointIndex m n → ℝ),
      HasDerivAt (fun t : ℝ => productProbability e f (NormedSpace.exp (t • X) *ᵥ z))
        (productProbability e f (X *ᵥ z)) 0 := by
    intro e f z
    let L : Matrix (JointIndex m n) (JointIndex m n) ℝ →ₗ[ℝ] ℝ :=
      { toFun := fun M => productProbability e f (M *ᵥ z)
        map_add' := fun A B => by
          simp [productProbability, Matrix.add_mulVec, mul_add, Finset.sum_add_distrib]
        map_smul' := fun c A => by
          simp [productProbability, Matrix.smul_mulVec, Finset.mul_sum, mul_left_comm] }
    exact hasDerivAt_linearMap_exp_smul_zero L X
  have hprob_zero_deriv : ∀ (e : BallIndex m → ℝ) (f : BallIndex n → ℝ) (z : JointIndex m n → ℝ),
      e ∈ ballEffects m → f ∈ ballEffects n → z ∈ states →
      productProbability e f z = 0 →
      productProbability e f (X *ᵥ z) = 0 := by
    intro e f z he hf hz h0
    have hmin : IsLocalMin (fun t : ℝ => productProbability e f (NormedSpace.exp (t • X) *ᵥ z)) 0 := by
      refine Filter.Eventually.of_forall fun t => ?_
      simp only [zero_smul, NormedSpace.exp_zero, Matrix.one_mulVec, h0]
      obtain ⟨T, hT, hTeq⟩ := mem_matrices_apply (hX t)
      have hmem : NormedSpace.exp (t • X) *ᵥ z ∈ states := by
        rw [← hTeq z]
        exact hStates.invariant T hT hz
      exact (hStates.validProbabilities _ hmem e he f hf).1
    exact hmin.hasDerivAt_eq_zero (hderiv_prob e f z)
  -- 1. Row (none, none) is zero
  have hrow_unit : ∀ α β, X (none, none) (α, β) = 0 := by
    intro α β
    have hconst : ∀ t : ℝ, (NormedSpace.exp (t • X) *ᵥ Pi.single (α, β) 1) (none, none) =
        (Pi.single (α, β) (1 : ℝ) : JointIndex m n → ℝ) (none, none) := by
      intro t
      obtain ⟨T, hT, hTeq⟩ := mem_matrices_apply (hX t)
      rw [← hTeq]
      exact hStates.preservesUnit T hT _
    have hL : HasDerivAt (fun t : ℝ => (NormedSpace.exp (t • X) *ᵥ Pi.single (α, β) 1) (none, none))
        ((X *ᵥ Pi.single (α, β) 1) (none, none)) 0 := by
      let L : Matrix (JointIndex m n) (JointIndex m n) ℝ →ₗ[ℝ] ℝ :=
        { toFun := fun M => (M *ᵥ Pi.single (α, β) 1) (none, none)
          map_add' := fun A B => by simp [Matrix.add_mulVec]
          map_smul' := fun c A => by simp [Matrix.smul_mulVec] }
      exact hasDerivAt_linearMap_exp_smul_zero L X
    have hC : HasDerivAt (fun t : ℝ => (NormedSpace.exp (t • X) *ᵥ Pi.single (α, β) 1) (none, none)) 0 0 := by
      rw [funext hconst]
      exact hasDerivAt_const (0 : ℝ) _
    have h0 := hL.unique hC
    simpa [Matrix.mulVec_single] using h0
  -- 2. A-side vanishing for all β₁, β₂
  have hA_vanish : ∀ (β₁ β₂ : BallIndex n) (a : Fin m → ℝ), dotProduct a a = 1 →
      dotProduct (ballEffectNeg a) ((Matrix.of fun α₁ α₂ => X (α₁, β₁) (α₂, β₂)) *ᵥ hatVec a) = 0 := by
    intro β₁ β₂ a ha
    have hprod_ef : ∀ (f : BallIndex n → ℝ) (y : BallIndex n → ℝ),
        f ∈ ballEffects n → y ∈ ballStates n →
        productProbability (ballEffectNeg a) f (X *ᵥ product (hatVec a) y) = 0 := by
      intro f y hf hy
      apply hprob_zero_deriv (ballEffectNeg a) f (product (hatVec a) y)
        (ballEffectNeg_mem ha) hf
        (hStates.containsProducts ⟨hatVec a, (hatVec_mem_ballStates a).mpr ha.le, y, hy, rfl⟩)
      have hfactor : productProbability (ballEffectNeg a) f (product (hatVec a) y) =
          (∑ α : BallIndex m, ballEffectNeg a α * hatVec a α) *
          (∑ β : BallIndex n, f β * y β) := by
        simp only [productProbability, product, Fintype.sum_prod_type]
        rw [Finset.sum_mul_sum]
        refine Finset.sum_congr rfl fun α _ => Finset.sum_congr rfl fun β _ => by ring
      have ha0 : ∑ α : BallIndex m, ballEffectNeg a α * hatVec a α = 0 := by
        rw [Fintype.sum_option]
        simp only [ballEffectNeg, hatVec, mul_one]
        have : ∑ i : Fin m, -(a i) / 2 * a i = -(dotProduct a a) / 2 := by
          simp only [dotProduct, ← Finset.sum_neg_distrib, Finset.sum_div]
          refine Finset.sum_congr rfl fun i _ => by ring
        rw [this, ha]; ring
      rw [hfactor, ha0, zero_mul]
    -- Extend from ballEffects n to Pi.single β₁ 1 and from ballStates n to Pi.single β₂ 1
    have hprob_f : ∀ (y : BallIndex n → ℝ), y ∈ ballStates n →
        productProbability (ballEffectNeg a) (Pi.single β₁ 1) (X *ᵥ product (hatVec a) y) = 0 := by
      intro y hy
      cases β₁ with
      | none =>
        have hu : Pi.single (none : BallIndex n) (1 : ℝ) = unitEffect := by
          ext b; cases b <;> simp [unitEffect, Pi.single_apply]
        rw [hu]
        exact hprod_ef unitEffect y unitEffect_mem hy
      | some j =>
        have hc : Pi.single (some j : BallIndex n) (1 : ℝ) = (2 : ℝ) • coordEffect j - unitEffect := by
          ext b; cases b with
          | none => simp [coordEffect, unitEffect]
          | some k => by_cases hk : k = j <;> simp [coordEffect, unitEffect, hk]
        have hlin : productProbability (ballEffectNeg a) ((2 : ℝ) • coordEffect j - unitEffect)
              (X *ᵥ product (hatVec a) y) =
            2 * productProbability (ballEffectNeg a) (coordEffect j) (X *ᵥ product (hatVec a) y) -
            productProbability (ballEffectNeg a) unitEffect (X *ᵥ product (hatVec a) y) := by
          simp only [productProbability, product, Pi.sub_apply, Pi.smul_apply, smul_eq_mul,
            mul_sub, sub_mul, Finset.sum_sub_distrib, Finset.mul_sum]
          congr 1; refine Finset.sum_congr rfl fun p _ => by ring
        rw [hc, hlin, hprod_ef (coordEffect j) y (coordEffect_mem j) hy,
          hprod_ef unitEffect y unitEffect_mem hy]
        ring
    have hprob_both : productProbability (ballEffectNeg a) (Pi.single β₁ 1)
        (X *ᵥ product (hatVec a) (Pi.single β₂ 1)) = 0 := by
      cases β₂ with
      | none =>
        have h0 : Pi.single (none : BallIndex n) (1 : ℝ) = hatVec 0 := by
          ext b; cases b <;> simp [hatVec, Pi.single_apply]
        rw [h0]
        exact hprob_f (hatVec 0) ((hatVec_mem_ballStates 0).mpr (by simp))
      | some j =>
        have hj : Pi.single (some j : BallIndex n) (1 : ℝ) = hatVec (Pi.single j 1) - hatVec 0 := by
          ext b; cases b with
          | none => simp [hatVec, Pi.single_apply]
          | some k => by_cases hk : k = j <;> simp [hatVec, Pi.single_apply, hk]
        have hlin : product (hatVec a) (hatVec (Pi.single j 1) - hatVec 0) =
            product (hatVec a) (hatVec (Pi.single j 1)) - product (hatVec a) (hatVec 0) := by
          ext ⟨α, β⟩; simp [product, mul_sub]
        rw [hj, hlin, Matrix.mulVec_sub]
        have hsub : productProbability (ballEffectNeg a) (Pi.single β₁ 1)
              (X *ᵥ product (hatVec a) (hatVec (Pi.single j 1)) - X *ᵥ product (hatVec a) (hatVec 0)) =
            productProbability (ballEffectNeg a) (Pi.single β₁ 1)
              (X *ᵥ product (hatVec a) (hatVec (Pi.single j 1))) -
            productProbability (ballEffectNeg a) (Pi.single β₁ 1)
              (X *ᵥ product (hatVec a) (hatVec 0)) := by
          simp [productProbability, mul_sub, Finset.sum_sub_distrib]
        rw [hsub, hprob_f (hatVec (Pi.single j 1)) ((hatVec_mem_ballStates _).mpr (by simp)),
          hprob_f (hatVec 0) ((hatVec_mem_ballStates 0).mpr (by simp)), sub_self]
    convert hprob_both using 1
    simp only [dotProduct, Matrix.mulVec, Matrix.of_apply, productProbability, product,
      Fintype.sum_prod_type]
    refine Finset.sum_congr rfl fun α₁ _ => ?_
    rw [Finset.sum_eq_single β₁]
    · simp only [Pi.single_eq_same, mul_one]
      congr 1
      refine Finset.sum_congr rfl fun α₂ _ => ?_
      rw [Finset.sum_eq_single β₂]
      · simp
      · intro b _ hb; simp [Pi.single_eq_of_ne hb]
      · intro h; exact absurd (Finset.mem_univ _) h
    · intro b _ hb; simp [Pi.single_eq_of_ne hb]
    · intro h; exact absurd (Finset.mem_univ _) h
  -- 3. B-side vanishing for all α₁, α₂
  have hB_vanish : ∀ (α₁ α₂ : BallIndex m) (b : Fin n → ℝ), dotProduct b b = 1 →
      dotProduct (ballEffectNeg b) ((Matrix.of fun β₁ β₂ => X (α₁, β₁) (α₂, β₂)) *ᵥ hatVec b) = 0 := by
    intro α₁ α₂ b hb
    have hprod_ef : ∀ (e : BallIndex m → ℝ) (x : BallIndex m → ℝ),
        e ∈ ballEffects m → x ∈ ballStates m →
        productProbability e (ballEffectNeg b) (X *ᵥ product x (hatVec b)) = 0 := by
      intro e x he hx
      apply hprob_zero_deriv e (ballEffectNeg b) (product x (hatVec b))
        he (ballEffectNeg_mem hb)
        (hStates.containsProducts ⟨x, hx, hatVec b, (hatVec_mem_ballStates b).mpr hb.le, rfl⟩)
      have hfactor : productProbability e (ballEffectNeg b) (product x (hatVec b)) =
          (∑ α : BallIndex m, e α * x α) *
          (∑ β : BallIndex n, ballEffectNeg b β * hatVec b β) := by
        simp only [productProbability, product, Fintype.sum_prod_type]
        rw [Finset.sum_mul_sum]
        refine Finset.sum_congr rfl fun α _ => Finset.sum_congr rfl fun β _ => by ring
      have hb0 : ∑ β : BallIndex n, ballEffectNeg b β * hatVec b β = 0 := by
        rw [Fintype.sum_option]
        simp only [ballEffectNeg, hatVec, mul_one]
        have : ∑ j : Fin n, -(b j) / 2 * b j = -(dotProduct b b) / 2 := by
          simp only [dotProduct, ← Finset.sum_neg_distrib, Finset.sum_div]
          refine Finset.sum_congr rfl fun j _ => by ring
        rw [this, hb]; ring
      rw [hfactor, hb0, mul_zero]
    have hprob_e : ∀ (x : BallIndex m → ℝ), x ∈ ballStates m →
        productProbability (Pi.single α₁ 1) (ballEffectNeg b) (X *ᵥ product x (hatVec b)) = 0 := by
      intro x hx
      cases α₁ with
      | none =>
        have hu : Pi.single (none : BallIndex m) (1 : ℝ) = unitEffect := by
          ext a; cases a <;> simp [unitEffect, Pi.single_apply]
        rw [hu]
        exact hprod_ef unitEffect x unitEffect_mem hx
      | some i =>
        have hc : Pi.single (some i : BallIndex m) (1 : ℝ) = (2 : ℝ) • coordEffect i - unitEffect := by
          ext a; cases a with
          | none => simp [coordEffect, unitEffect]
          | some k => by_cases hk : k = i <;> simp [coordEffect, unitEffect, hk]
        have hlin : productProbability ((2 : ℝ) • coordEffect i - unitEffect) (ballEffectNeg b)
              (X *ᵥ product x (hatVec b)) =
            2 * productProbability (coordEffect i) (ballEffectNeg b) (X *ᵥ product x (hatVec b)) -
            productProbability unitEffect (ballEffectNeg b) (X *ᵥ product x (hatVec b)) := by
          simp only [productProbability, product, Pi.sub_apply, Pi.smul_apply, smul_eq_mul,
            sub_mul, Finset.sum_sub_distrib, Finset.mul_sum]
          congr 1; refine Finset.sum_congr rfl fun p _ => by ring
        rw [hc, hlin, hprod_ef (coordEffect i) x (coordEffect_mem i) hx,
          hprod_ef unitEffect x unitEffect_mem hx]
        ring
    have hprob_both : productProbability (Pi.single α₁ 1) (ballEffectNeg b)
        (X *ᵥ product (Pi.single α₂ 1) (hatVec b)) = 0 := by
      cases α₂ with
      | none =>
        have h0 : Pi.single (none : BallIndex m) (1 : ℝ) = hatVec 0 := by
          ext a; cases a <;> simp [hatVec, Pi.single_apply]
        rw [h0]
        exact hprob_e (hatVec 0) ((hatVec_mem_ballStates 0).mpr (by simp))
      | some i =>
        have hi : Pi.single (some i : BallIndex m) (1 : ℝ) = hatVec (Pi.single i 1) - hatVec 0 := by
          ext a; cases a with
          | none => simp [hatVec, Pi.single_apply]
          | some k => by_cases hk : k = i <;> simp [hatVec, Pi.single_apply, hk]
        have hlin : product (hatVec (Pi.single i 1) - hatVec 0) (hatVec b) =
            product (hatVec (Pi.single i 1)) (hatVec b) - product (hatVec 0) (hatVec b) := by
          ext ⟨α, β⟩; simp [product, sub_mul]
        rw [hi, hlin, Matrix.mulVec_sub]
        have hsub : productProbability (Pi.single α₁ 1) (ballEffectNeg b)
              (X *ᵥ product (hatVec (Pi.single i 1)) (hatVec b) - X *ᵥ product (hatVec 0) (hatVec b)) =
            productProbability (Pi.single α₁ 1) (ballEffectNeg b)
              (X *ᵥ product (hatVec (Pi.single i 1)) (hatVec b)) -
            productProbability (Pi.single α₁ 1) (ballEffectNeg b)
              (X *ᵥ product (hatVec 0) (hatVec b)) := by
          simp [productProbability, mul_sub, Finset.sum_sub_distrib]
        rw [hsub, hprob_e (hatVec (Pi.single i 1)) ((hatVec_mem_ballStates _).mpr (by simp)),
          hprob_e (hatVec 0) ((hatVec_mem_ballStates 0).mpr (by simp)), sub_self]
    convert hprob_both using 1
    simp only [dotProduct, Matrix.mulVec, Matrix.of_apply, productProbability, product,
      Fintype.sum_prod_type]
    rw [Finset.sum_eq_single α₁]
    · refine Finset.sum_congr rfl fun β₁ _ => ?_
      simp only [Pi.single_eq_same, one_mul]
      congr 1
      rw [Finset.sum_eq_single α₂]
      · refine Finset.sum_congr rfl fun β₂ _ => by simp
      · intro a _ ha; simp [Pi.single_eq_of_ne ha]
      · intro h; exact absurd (Finset.mem_univ _) h
    · intro a _ ha; exact Finset.sum_eq_zero fun β₁ _ => by simp [Pi.single_eq_of_ne ha]
    · intro h; exact absurd (Finset.mem_univ _) h
  exact
    { row_unit := hrow_unit
      A_off := fun β₁ β₂ i => (ball_tangent_entry_rels (hA_vanish β₁ β₂)).1 i
      A_diag := fun β₁ β₂ i => (ball_tangent_entry_rels (hA_vanish β₁ β₂)).2.1 i
      A_skew := fun β₁ β₂ i i' h => (ball_tangent_entry_rels (hA_vanish β₁ β₂)).2.2 i i' h
      B_off := fun α₁ α₂ j => (ball_tangent_entry_rels (hB_vanish α₁ α₂)).1 j
      B_diag := fun α₁ α₂ j => (ball_tangent_entry_rels (hB_vanish α₁ α₂)).2.1 j
      B_skew := fun α₁ α₂ j j' h => (ball_tangent_entry_rels (hB_vanish α₁ α₂)).2.2 j j' h }

/-! ### Extractors `getS, getT, getU, getV, getC` and block identities -/

def getS {m n : ℕ} (X : Matrix (JointIndex m n) (JointIndex m n) ℝ) : Matrix (Fin m) (Fin m) ℝ :=
  Matrix.of fun i i' => X (some i, none) (some i', none)

def getT {m n : ℕ} (X : Matrix (JointIndex m n) (JointIndex m n) ℝ) : Matrix (Fin n) (Fin n) ℝ :=
  Matrix.of fun j j' => X (none, some j) (none, some j')

def getU {m n : ℕ} (X : Matrix (JointIndex m n) (JointIndex m n) ℝ) :
    (Fin n → ℝ) →ₗ[ℝ] Matrix (Fin m) (Fin m) ℝ where
  toFun y := Matrix.of fun i i' => ∑ j : Fin n, y j * X (some i, none) (some i', some j)
  map_add' y₁ y₂ := by ext i i'; simp [add_mul, Finset.sum_add_distrib]
  map_smul' c y := by ext i i'; simp [Finset.mul_sum, mul_assoc]

def getV {m n : ℕ} (X : Matrix (JointIndex m n) (JointIndex m n) ℝ) :
    (Fin m → ℝ) →ₗ[ℝ] Matrix (Fin n) (Fin n) ℝ where
  toFun x := Matrix.of fun j j' => ∑ i : Fin m, x i * X (none, some j) (some i, some j')
  map_add' x₁ x₂ := by ext j j'; simp [add_mul, Finset.sum_add_distrib]
  map_smul' c x := by ext j j'; simp [Finset.mul_sum, mul_assoc]

def getC {m n : ℕ} (X : Matrix (JointIndex m n) (JointIndex m n) ℝ) :
    Matrix (Fin m × Fin n) (Fin m × Fin n) ℝ :=
  Matrix.of fun p q => if p.1 = q.1 ∨ p.2 = q.2 then 0 else X (some p.1, some p.2) (some q.1, some q.2)

section TangentRelsProps

variable {m n : ℕ} {X : Matrix (JointIndex m n) (JointIndex m n) ℝ}

lemma TangentRels.col_unit (h : TangentRels X) : ∀ α β, X (α, β) (none, none) = 0 := by
  intro α β
  cases α with
  | none =>
    cases β with
    | none => exact h.row_unit none none
    | some j => rw [← h.B_off none none j]; exact h.row_unit none (some j)
  | some i =>
    cases β with
    | none => rw [← h.A_off none none i]; exact h.row_unit (some i) none
    | some j =>
      rw [← h.A_off (some j) none i, ← h.B_off none (some i) j]
      exact h.row_unit (some i) (some j)

lemma TangentRels.entry_A_B (h : TangentRels X) (i : Fin m) (j : Fin n) :
    X (some i, none) (none, some j) = 0 := by
  rw [← h.A_off none (some j) i]
  exact h.row_unit (some i) (some j)

lemma TangentRels.entry_B_A (h : TangentRels X) (j : Fin n) (i : Fin m) :
    X (none, some j) (some i, none) = 0 := by
  rw [← h.B_off none (some i) j]
  exact h.row_unit (some i) (some j)

lemma TangentRels.getS_skew (h : TangentRels X) : (getS X)ᵀ = -getS X := by
  ext i i'
  simp only [getS, Matrix.transpose_apply, Matrix.neg_apply, Matrix.of_apply]
  by_cases hi : i = i'
  · subst hi; rw [h.A_diag none none i, h.row_unit none none, neg_zero]
  · rw [h.A_skew none none i' i (Ne.symm hi)]

lemma TangentRels.getT_skew (h : TangentRels X) : (getT X)ᵀ = -getT X := by
  ext j j'
  simp only [getT, Matrix.transpose_apply, Matrix.neg_apply, Matrix.of_apply]
  by_cases hj : j = j'
  · subst hj; rw [h.B_diag none none j, h.row_unit none none, neg_zero]
  · rw [h.B_skew none none j' j (Ne.symm hj)]

lemma TangentRels.getU_skew (h : TangentRels X) (y : Fin n → ℝ) :
    (getU X y)ᵀ = -getU X y := by
  ext i i'
  simp only [getU, LinearMap.coe_mk, AddHom.coe_mk, Matrix.transpose_apply, Matrix.neg_apply,
    Matrix.of_apply, ← Finset.sum_neg_distrib]
  refine Finset.sum_congr rfl fun j _ => ?_
  by_cases hi : i = i'
  · subst hi; rw [h.A_diag none (some j) i, h.row_unit none (some j), mul_zero, neg_zero]
  · rw [h.A_skew none (some j) i' i (Ne.symm hi)]; ring

lemma TangentRels.getV_skew (h : TangentRels X) (x : Fin m → ℝ) :
    (getV X x)ᵀ = -getV X x := by
  ext j j'
  simp only [getV, LinearMap.coe_mk, AddHom.coe_mk, Matrix.transpose_apply, Matrix.neg_apply,
    Matrix.of_apply, ← Finset.sum_neg_distrib]
  refine Finset.sum_congr rfl fun i _ => ?_
  by_cases hj : j = j'
  · subst hj; rw [h.B_diag none (some i) j, h.row_unit (some i) none, mul_zero, neg_zero]
  · rw [h.B_skew none (some i) j' j (Ne.symm hj)]; ring

lemma TangentRels.getC_symm (h : TangentRels X) : (getC X)ᵀ = getC X := by
  ext ⟨i, j⟩ ⟨i', j'⟩
  simp only [getC, Matrix.transpose_apply, Matrix.of_apply]
  by_cases hi : i' = i
  · subst hi; simp
  · by_cases hj : j' = j
    · subst hj; simp
    · have hi' : i ≠ i' := Ne.symm hi
      have hj' : j ≠ j' := Ne.symm hj
      simp only [hi, hj, hi', hj', or_self, ↓reduceIte]
      rw [h.A_skew (some j') (some j) i' i hi, h.B_skew (some i) (some i') j' j hj, neg_neg]

lemma TangentRels.entry_AB_A (h : TangentRels X) (i i' : Fin m) (j : Fin n) :
    X (some i, some j) (some i', none) = X (some i, none) (some i', some j) :=
  (h.B_off (some i) (some i') j).symm

lemma TangentRels.entry_AB_B (h : TangentRels X) (i : Fin m) (j j' : Fin n) :
    X (some i, some j) (none, some j') = X (none, some j) (some i, some j') :=
  (h.A_off (some j) (some j') i).symm

lemma TangentRels.entry_AB_AB (h : TangentRels X) (i i' : Fin m) (j j' : Fin n) :
    X (some i, some j) (some i', some j') =
      (if j = j' then getS X i i' else 0) +
      (if i = i' then getT X j j' else 0) +
      getC X (i, j) (i', j') := by
  by_cases hi : i = i'
  · subst hi
    by_cases hj : j = j'
    · subst hj
      simp only [↓reduceIte, getS, getT, getC, Matrix.of_apply, true_or]
      rw [h.A_diag (some j) (some j) i, h.B_diag none none j, h.A_diag none none i,
        h.row_unit none none]
      ring
    · simp only [hj, ↓reduceIte, getT, getC, Matrix.of_apply, true_or, zero_add, add_zero]
      exact h.A_diag (some j) (some j') i
  · by_cases hj : j = j'
    · subst hj
      simp only [hi, ↓reduceIte, getS, getC, Matrix.of_apply, or_true, add_zero]
      exact h.B_diag (some i) (some i') j
    · simp [hi, hj, getC]

lemma TangentRels.eq_local_of_UVC_zero (h : TangentRels X)
    (hU : getU X = 0) (hV : getV X = 0) (hC : getC X = 0) :
    X = kron (blockDiag0 (getS X)) 1 + kron 1 (blockDiag0 (getT X)) := by
  have hUe : ∀ i i' j, X (some i, none) (some i', some j) = 0 := fun i i' j => by
    have h0 := congrFun (congrFun (congrArg (fun f => f (Pi.single j 1)) hU) i) i'
    simpa [getU, Pi.single_apply] using h0
  have hVe : ∀ i j j', X (none, some j) (some i, some j') = 0 := fun i j j' => by
    have h0 := congrFun (congrFun (congrArg (fun f => f (Pi.single i 1)) hV) j) j'
    simpa [getV, Pi.single_apply] using h0
  ext ⟨a₁, b₁⟩ ⟨a₂, b₂⟩
  cases a₁ with
  | none =>
    cases b₁ with
    | none =>
      rw [h.row_unit a₂ b₂]
      cases a₂ <;> cases b₂ <;> simp [kron, blockDiag0]
    | some j =>
      cases a₂ with
      | none =>
        cases b₂ with
        | none => rw [h.col_unit none (some j)]; simp [kron, blockDiag0]
        | some j' => simp [kron, blockDiag0, getT]
      | some i =>
        cases b₂ with
        | none => rw [h.entry_B_A j i]; simp [kron, blockDiag0]
        | some j' => rw [hVe i j j']; simp [kron, blockDiag0]
  | some i =>
    cases b₁ with
    | none =>
      cases a₂ with
      | none =>
        cases b₂ with
        | none => rw [h.col_unit (some i) none]; simp [kron, blockDiag0]
        | some j => rw [h.entry_A_B i j]; simp [kron, blockDiag0]
      | some i' =>
        cases b₂ with
        | none => simp [kron, blockDiag0, getS]
        | some j => rw [hUe i i' j]; simp [kron, blockDiag0]
    | some j =>
      cases a₂ with
      | none =>
        cases b₂ with
        | none => rw [h.col_unit (some i) (some j)]; simp [kron, blockDiag0]
        | some j' => rw [h.entry_AB_B i j j', hVe i j j']; simp [kron, blockDiag0]
      | some i' =>
        cases b₂ with
        | none => rw [h.entry_AB_A i i' j, hUe i i' j]; simp [kron, blockDiag0]
        | some j' =>
          rw [h.entry_AB_AB i i' j j', hC, Matrix.zero_apply, add_zero]
          by_cases hi : i = i' <;> by_cases hj : j = j' <;>
            simp [kron, blockDiag0, Matrix.one_apply, hi, hj]

lemma TangentRels.eq_zero_of_all_zero (h : TangentRels X)
    (hS : getS X = 0) (hT : getT X = 0) (hU : getU X = 0) (hV : getV X = 0) (hC : getC X = 0) :
    X = 0 := by
  rw [h.eq_local_of_UVC_zero hU hV hC, hS, hT]
  ext ⟨a₁, b₁⟩ ⟨a₂, b₂⟩
  cases a₁ <;> cases a₂ <;> cases b₁ <;> cases b₂ <;> simp [kron, blockDiag0]

end TangentRelsProps

/-! ## Section 4: Pure-Marginal Product Lemma & V = 0 ↔ U = 0 -/

lemma cone_norm_le_of_ballEffects {d : ℕ} {w : BallIndex d → ℝ}
    (hw : ∀ f ∈ ballEffects d, ∑ β : BallIndex d, f β * w β ≥ 0) :
    0 ≤ w none ∧ dotProduct (fun j => w (some j)) (fun j => w (some j)) ≤ (w none) ^ 2 := by
  have ht : 0 ≤ w none := by
    have h1 := hw unitEffect unitEffect_mem
    rw [Fintype.sum_option] at h1
    simpa [unitEffect] using h1
  refine ⟨ht, ?_⟩
  let v : Fin d → ℝ := fun j => w (some j)
  by_cases hv : v = 0
  · have : dotProduct v v = 0 := by simp [hv]
    rw [this]; exact sq_nonneg _
  · have hpos : 0 < dotProduct v v := dotProduct_self_pos_of_ne_zero hv
    let r := Real.sqrt (dotProduct v v)
    have hr_pos : 0 < r := Real.sqrt_pos.mpr hpos
    have hr_sq : r * r = dotProduct v v := Real.mul_self_sqrt hpos.le
    let a : Fin d → ℝ := r⁻¹ • v
    have ha : dotProduct a a = 1 := by
      simp only [a, smul_dotProduct, dotProduct_smul, smul_eq_mul]
      rw [← hr_sq]; field_simp [hr_pos.ne']
    have h1 := hw (ballEffectNeg a) (ballEffectNeg_mem ha)
    rw [Fintype.sum_option] at h1
    simp only [ballEffectNeg] at h1
    have hsum : ∑ j : Fin d, -(a j) / 2 * w (some j) = -r / 2 := by
      have : ∑ j : Fin d, -(a j) / 2 * v j = -(r⁻¹ * dotProduct v v) / 2 := by
        simp only [a, Pi.smul_apply, smul_eq_mul, dotProduct, Finset.mul_sum,
          ← Finset.sum_neg_distrib, Finset.sum_div]
        refine Finset.sum_congr rfl fun j _ => by ring
      change ∑ j : Fin d, -(a j) / 2 * v j = -r / 2
      rw [this, ← hr_sq]
      field_simp [hr_pos.ne']
    rw [hsum] at h1
    have hr_le : r ≤ w none := by linarith
    have : r ^ 2 ≤ w none ^ 2 := sq_le_sq' (by linarith) hr_le
    simpa [sq, hr_sq] using this

lemma pure_marginal_B_is_product {m n : ℕ}
    {G : Subgroup (Reversible (JointIndex m n))}
    {states : Set (JointIndex m n → ℝ)}
    (hStates : AdmissibleComposite G states)
    {z : JointIndex m n → ℝ} (hz : z ∈ states)
    (hpure : (fun β => z (none, β)) ∈ pureBallStates n) :
    z = product (fun α => z (α, none)) (fun β => z (none, β)) := by
  let y : BallIndex n → ℝ := fun β => z (none, β)
  let b : Fin n → ℝ := fun j => y (some j)
  have hb_norm : dotProduct b b = 1 := by
    have h := hpure.2
    simpa [blochNormSq, dotProduct, sq, b, y] using h
  -- For any local A-effect e, conditioned B-vector w_e is a scalar multiple of y
  have hcond : ∀ e ∈ ballEffects m, ∀ β : BallIndex n,
      (∑ α : BallIndex m, e α * z (α, β)) = (∑ α : BallIndex m, e α * z (α, none)) * y β := by
    intro e he
    let e' : BallIndex m → ℝ := fun α => unitEffect α - e α
    have he' : e' ∈ ballEffects m := by
      intro x hx
      have hsum : ∑ α : BallIndex m, e' α * x α = 1 - ∑ α : BallIndex m, e α * x α := by
        simp only [e', sub_mul, Finset.sum_sub_distrib]
        have hu : ∑ α : BallIndex m, unitEffect α * x α = 1 := by
          rw [Fintype.sum_option]; simp [unitEffect, hx.1]
        rw [hu]
      rw [hsum]
      have hI := he x hx
      constructor <;> linarith [hI.1, hI.2]
    let w₁ : BallIndex n → ℝ := fun β => ∑ α : BallIndex m, e α * z (α, β)
    let w₂ : BallIndex n → ℝ := fun β => ∑ α : BallIndex m, e' α * z (α, β)
    have hw_sum : ∀ β, w₁ β + w₂ β = y β := by
      intro β
      simp only [w₁, w₂, e', ← Finset.sum_add_distrib, sub_mul, add_sub_cancel]
      rw [Fintype.sum_option]; simp [unitEffect, y]
    have hw₁_cone : ∀ f ∈ ballEffects n, ∑ β : BallIndex n, f β * w₁ β ≥ 0 := by
      intro f hf
      have hprob := (hStates.validProbabilities z hz e he f hf).1
      have heq : productProbability e f z = ∑ β : BallIndex n, f β * w₁ β := by
        simp only [productProbability, product, Fintype.sum_prod_type, w₁, Finset.mul_sum]
        rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun β _ => Finset.sum_congr rfl fun α _ => by ring
      linarith
    have hw₂_cone : ∀ f ∈ ballEffects n, ∑ β : BallIndex n, f β * w₂ β ≥ 0 := by
      intro f hf
      have hprob := (hStates.validProbabilities z hz e' he' f hf).1
      have heq : productProbability e' f z = ∑ β : BallIndex n, f β * w₂ β := by
        simp only [productProbability, product, Fintype.sum_prod_type, w₂, Finset.mul_sum]
        rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun β _ => Finset.sum_congr rfl fun α _ => by ring
      linarith
    obtain ⟨ht₁, hv₁_le⟩ := cone_norm_le_of_ballEffects hw₁_cone
    obtain ⟨ht₂, hv₂_le⟩ := cone_norm_le_of_ballEffects hw₂_cone
    let t₁ := w₁ none
    let t₂ := w₂ none
    let v₁ : Fin n → ℝ := fun j => w₁ (some j)
    let v₂ : Fin n → ℝ := fun j => w₂ (some j)
    have hznn : z (none, none) = 1 := hpure.1
    have ht_sum : t₁ + t₂ = 1 := by
      have h0 := hw_sum none; dsimp only [y] at h0; rw [hznn] at h0; exact h0
    have hv_sum : v₁ + v₂ = b := by ext j; exact hw_sum (some j)
    -- Compute ‖v₁ - t₁ • b‖² ≤ 0
    have hcs : dotProduct v₁ v₂ ^ 2 ≤ dotProduct v₁ v₁ * dotProduct v₂ v₂ := by
      simpa [dotProduct, sq] using Finset.sum_mul_sq_le_sq_mul_sq Finset.univ v₁ v₂
    have hdot_le : dotProduct v₁ v₂ ≤ t₁ * t₂ := by
      have h1 : dotProduct v₁ v₂ ^ 2 ≤ (t₁ * t₂) ^ 2 := by
        calc dotProduct v₁ v₂ ^ 2 ≤ dotProduct v₁ v₁ * dotProduct v₂ v₂ := hcs
          _ ≤ t₁ ^ 2 * t₂ ^ 2 := mul_le_mul hv₁_le hv₂_le (Finset.sum_nonneg fun _ _ => mul_self_nonneg _) (sq_nonneg _)
          _ = (t₁ * t₂) ^ 2 := by ring
      exact le_of_sq_le_sq h1 (mul_nonneg ht₁ ht₂)
    have hnorm_sum : dotProduct v₁ v₁ + 2 * dotProduct v₁ v₂ + dotProduct v₂ v₂ = 1 := by
      have := congrArg (fun u => dotProduct u u) hv_sum
      simp only [add_dotProduct, dotProduct_add, dotProduct_comm v₂ v₁, hb_norm] at this
      linarith
    have hsq_diff : dotProduct (v₁ - t₁ • b) (v₁ - t₁ • b) ≤ 0 := by
      have h1 : dotProduct (v₁ - t₁ • b) (v₁ - t₁ • b) =
          dotProduct v₁ v₁ - 2 * t₁ * dotProduct v₁ b + t₁ ^ 2 * dotProduct b b := by
        simp only [sub_dotProduct, dotProduct_sub, smul_dotProduct, dotProduct_smul, smul_eq_mul,
          dotProduct_comm b v₁]
        ring
      have hvb : dotProduct v₁ b = dotProduct v₁ v₁ + dotProduct v₁ v₂ := by
        rw [← hv_sum, dotProduct_add]
      rw [h1, hvb, hb_norm]
      nlinarith
    have hdiff_zero : v₁ - t₁ • b = 0 :=
      (dotProduct_self_eq_zero_iff _).mp (le_antisymm hsq_diff
        (Finset.sum_nonneg fun _ _ => mul_self_nonneg _))
    have hv₁_eq : v₁ = t₁ • b := sub_eq_zero.mp hdiff_zero
    intro β
    cases β with
    | none => dsimp only [y]; rw [hznn, mul_one]
    | some j => exact congrFun hv₁_eq j
  ext ⟨α, β⟩
  cases α with
  | none =>
    simp [product, hStates.normalized z hz]
  | some i =>
    have h1 := hcond (coordEffect i) (coordEffect_mem i) β
    have hlhs : ∑ α : BallIndex m, coordEffect i α * z (α, β) = (y β + z (some i, β)) / 2 := by
      rw [Fintype.sum_option]
      simp only [coordEffect, ite_mul, zero_mul, Finset.sum_ite_eq', Finset.mem_univ, ↓reduceIte, y]
      ring
    have hrhs : ∑ α : BallIndex m, coordEffect i α * z (α, none) = (1 + z (some i, none)) / 2 := by
      rw [Fintype.sum_option]
      simp only [coordEffect, ite_mul, zero_mul, Finset.sum_ite_eq', Finset.mem_univ, ↓reduceIte,
        hStates.normalized z hz]
      ring
    rw [hlhs, hrhs] at h1
    simp only [product]
    dsimp only [y] at h1
    linarith

lemma pure_marginal_A_is_product {m n : ℕ}
    {G : Subgroup (Reversible (JointIndex m n))}
    {states : Set (JointIndex m n → ℝ)}
    (hStates : AdmissibleComposite G states)
    {z : JointIndex m n → ℝ} (hz : z ∈ states)
    (hpure : (fun α => z (α, none)) ∈ pureBallStates m) :
    z = product (fun α => z (α, none)) (fun β => z (none, β)) := by
  let x : BallIndex m → ℝ := fun α => z (α, none)
  let a : Fin m → ℝ := fun i => x (some i)
  have ha_norm : dotProduct a a = 1 := by
    have h := hpure.2
    simpa [blochNormSq, dotProduct, sq, a, x] using h
  have hcond : ∀ f ∈ ballEffects n, ∀ α : BallIndex m,
      (∑ β : BallIndex n, f β * z (α, β)) = (∑ β : BallIndex n, f β * z (none, β)) * x α := by
    intro f hf
    let f' : BallIndex n → ℝ := fun β => unitEffect β - f β
    have hf' : f' ∈ ballEffects n := by
      intro y hy
      have hsum : ∑ β : BallIndex n, f' β * y β = 1 - ∑ β : BallIndex n, f β * y β := by
        simp only [f', sub_mul, Finset.sum_sub_distrib]
        have hu : ∑ β : BallIndex n, unitEffect β * y β = 1 := by
          rw [Fintype.sum_option]; simp [unitEffect, hy.1]
        rw [hu]
      rw [hsum]
      have hI := hf y hy
      constructor <;> linarith [hI.1, hI.2]
    let w₁ : BallIndex m → ℝ := fun α => ∑ β : BallIndex n, f β * z (α, β)
    let w₂ : BallIndex m → ℝ := fun α => ∑ β : BallIndex n, f' β * z (α, β)
    have hw_sum : ∀ α, w₁ α + w₂ α = x α := by
      intro α
      simp only [w₁, w₂, f', ← Finset.sum_add_distrib, sub_mul, add_sub_cancel]
      rw [Fintype.sum_option]; simp [unitEffect, x]
    have hw₁_cone : ∀ e ∈ ballEffects m, ∑ α : BallIndex m, e α * w₁ α ≥ 0 := by
      intro e he
      have hprob := (hStates.validProbabilities z hz e he f hf).1
      have heq : productProbability e f z = ∑ α : BallIndex m, e α * w₁ α := by
        simp only [productProbability, product, Fintype.sum_prod_type, w₁, Finset.mul_sum]
        refine Finset.sum_congr rfl fun α _ => Finset.sum_congr rfl fun β _ => by ring
      linarith
    have hw₂_cone : ∀ e ∈ ballEffects m, ∑ α : BallIndex m, e α * w₂ α ≥ 0 := by
      intro e he
      have hprob := (hStates.validProbabilities z hz e he f' hf').1
      have heq : productProbability e f' z = ∑ α : BallIndex m, e α * w₂ α := by
        simp only [productProbability, product, Fintype.sum_prod_type, w₂, Finset.mul_sum]
        refine Finset.sum_congr rfl fun α _ => Finset.sum_congr rfl fun β _ => by ring
      linarith
    obtain ⟨ht₁, hv₁_le⟩ := cone_norm_le_of_ballEffects hw₁_cone
    obtain ⟨ht₂, hv₂_le⟩ := cone_norm_le_of_ballEffects hw₂_cone
    let t₁ := w₁ none
    let t₂ := w₂ none
    let v₁ : Fin m → ℝ := fun i => w₁ (some i)
    let v₂ : Fin m → ℝ := fun i => w₂ (some i)
    have hznn : z (none, none) = 1 := hpure.1
    have ht_sum : t₁ + t₂ = 1 := by
      have h0 := hw_sum none; dsimp only [x] at h0; rw [hznn] at h0; exact h0
    have hv_sum : v₁ + v₂ = a := by ext i; exact hw_sum (some i)
    have hcs : dotProduct v₁ v₂ ^ 2 ≤ dotProduct v₁ v₁ * dotProduct v₂ v₂ := by
      simpa [dotProduct, sq] using Finset.sum_mul_sq_le_sq_mul_sq Finset.univ v₁ v₂
    have hdot_le : dotProduct v₁ v₂ ≤ t₁ * t₂ := by
      have h1 : dotProduct v₁ v₂ ^ 2 ≤ (t₁ * t₂) ^ 2 := by
        calc dotProduct v₁ v₂ ^ 2 ≤ dotProduct v₁ v₁ * dotProduct v₂ v₂ := hcs
          _ ≤ t₁ ^ 2 * t₂ ^ 2 := mul_le_mul hv₁_le hv₂_le (Finset.sum_nonneg fun _ _ => mul_self_nonneg _) (sq_nonneg _)
          _ = (t₁ * t₂) ^ 2 := by ring
      exact le_of_sq_le_sq h1 (mul_nonneg ht₁ ht₂)
    have hnorm_sum : dotProduct v₁ v₁ + 2 * dotProduct v₁ v₂ + dotProduct v₂ v₂ = 1 := by
      have := congrArg (fun u => dotProduct u u) hv_sum
      simp only [add_dotProduct, dotProduct_add, dotProduct_comm v₂ v₁, ha_norm] at this
      linarith
    have hsq_diff : dotProduct (v₁ - t₁ • a) (v₁ - t₁ • a) ≤ 0 := by
      have h1 : dotProduct (v₁ - t₁ • a) (v₁ - t₁ • a) =
          dotProduct v₁ v₁ - 2 * t₁ * dotProduct v₁ a + t₁ ^ 2 * dotProduct a a := by
        simp only [sub_dotProduct, dotProduct_sub, smul_dotProduct, dotProduct_smul, smul_eq_mul,
          dotProduct_comm a v₁]
        ring
      have hva : dotProduct v₁ a = dotProduct v₁ v₁ + dotProduct v₁ v₂ := by
        rw [← hv_sum, dotProduct_add]
      rw [h1, hva, ha_norm]
      nlinarith
    have hdiff_zero : v₁ - t₁ • a = 0 :=
      (dotProduct_self_eq_zero_iff _).mp (le_antisymm hsq_diff
        (Finset.sum_nonneg fun _ _ => mul_self_nonneg _))
    have hv₁_eq : v₁ = t₁ • a := sub_eq_zero.mp hdiff_zero
    intro α
    cases α with
    | none => dsimp only [x]; rw [hznn, mul_one]
    | some i => exact congrFun hv₁_eq i
  ext ⟨α, β⟩
  cases β with
  | none =>
    simp [product, hStates.normalized z hz]
  | some j =>
    have h1 := hcond (coordEffect j) (coordEffect_mem j) α
    have hlhs : ∑ β : BallIndex n, coordEffect j β * z (α, β) = (x α + z (α, some j)) / 2 := by
      rw [Fintype.sum_option]
      simp only [coordEffect, ite_mul, zero_mul, Finset.sum_ite_eq', Finset.mem_univ, ↓reduceIte, x]
      ring
    have hrhs : ∑ β : BallIndex n, coordEffect j β * z (none, β) = (1 + z (none, some j)) / 2 := by
      rw [Fintype.sum_option]
      simp only [coordEffect, ite_mul, zero_mul, Finset.sum_ite_eq', Finset.mem_univ, ↓reduceIte,
        hStates.normalized z hz]
      ring
    rw [hlhs, hrhs] at h1
    simp only [product]
    dsimp only [x] at h1
    linarith

lemma getU_and_getC_eq_zero_of_getV_eq_zero {m n : ℕ} (hn : 2 ≤ n)
    {G : Subgroup (Reversible (JointIndex m n))}
    {states : Set (JointIndex m n → ℝ)}
    (hStates : AdmissibleComposite G states)
    {X : Matrix (JointIndex m n) (JointIndex m n) ℝ}
    (hX : X ∈ lieAlg (matrices G)) (hV : getV X = 0) :
    getU X = 0 ∧ getC X = 0 := by
  have hR := lieAlg_tangentRels hStates hX
  have hVe : ∀ i j j', X (none, some j) (some i, some j') = 0 := fun i j j' => by
    have h0 := congrFun (congrFun (congrArg (fun f => f (Pi.single i 1)) hV) j) j'
    simpa [getV, Pi.single_apply] using h0
  -- Autonomous B-marginal: margB (X *ᵥ z) = blockDiag0 (getT X) *ᵥ margB z
  let margB : (JointIndex m n → ℝ) →ₗ[ℝ] (BallIndex n → ℝ) :=
    { toFun := fun z β => z (none, β)
      map_add' := fun _ _ => rfl
      map_smul' := fun _ _ => rfl }
  have hmarg_X : ∀ z : JointIndex m n → ℝ, margB (X *ᵥ z) = blockDiag0 (getT X) *ᵥ margB z := by
    intro z
    ext β
    cases β with
    | none =>
      simp only [margB, LinearMap.coe_mk, AddHom.coe_mk, Matrix.mulVec, dotProduct,
        Fintype.sum_prod_type, blockDiag0, Matrix.of_apply, zero_mul, Finset.sum_const_zero]
      exact Finset.sum_eq_zero fun α _ => Finset.sum_eq_zero fun β' _ => by
        rw [hR.row_unit α β', zero_mul]
    | some j =>
      simp only [margB, LinearMap.coe_mk, AddHom.coe_mk, Matrix.mulVec, dotProduct,
        Fintype.sum_prod_type, Fintype.sum_option, blockDiag0, getT, Matrix.of_apply, zero_mul,
        zero_add]
      have hcol0 : X (none, some j) (none, none) * z (none, none) = 0 := by
        rw [hR.col_unit none (some j), zero_mul]
      have hsumA : ∑ i : Fin m, (X (none, some j) (some i, none) * z (some i, none) +
          ∑ j' : Fin n, X (none, some j) (some i, some j') * z (some i, some j')) = 0 := by
        refine Finset.sum_eq_zero fun i _ => ?_
        rw [hR.entry_B_A j i, zero_mul, zero_add]
        exact Finset.sum_eq_zero fun j' _ => by rw [hVe i j j', zero_mul]
      rw [hcol0, zero_add, hsumA, add_zero]
  -- Integrate ODE coordinatewise: margB (exp (t • X) *ᵥ z) = blockDiag1 (exp (t • getT X)) *ᵥ margB z
  have hmarg_exp : ∀ (t : ℝ) (z : JointIndex m n → ℝ),
      margB (NormedSpace.exp (t • X) *ᵥ z) =
        blockDiag1 (NormedSpace.exp (t • getT X)) *ᵥ margB z := by
    intro t z
    let T := getT X
    let M₁ : ℝ → Matrix (BallIndex n) (BallIndex n) ℝ :=
      fun u => blockDiag1 (NormedSpace.exp ((-u) • T))
    let v₂ : ℝ → (BallIndex n → ℝ) :=
      fun u => margB (NormedSpace.exp (u • X) *ᵥ z)
    let f : ℝ → (BallIndex n → ℝ) := fun s => M₁ s *ᵥ v₂ s
    have hM₁_entry : ∀ (s : ℝ) (a b : BallIndex n),
        HasDerivAt (fun u : ℝ => M₁ u a b) (-(blockDiag0 (NormedSpace.exp ((-s) • T) * T) a b)) s := by
      intro s a b
      cases a with
      | none =>
        cases b with
        | none => simpa [M₁, blockDiag1, blockDiag0] using hasDerivAt_const s (1 : ℝ)
        | some _ => simpa [M₁, blockDiag1, blockDiag0] using hasDerivAt_const s (0 : ℝ)
      | some i =>
        cases b with
        | none => simpa [M₁, blockDiag1, blockDiag0] using hasDerivAt_const s (0 : ℝ)
        | some j =>
          let ev : Matrix (Fin n) (Fin n) ℝ →ₗ[ℝ] ℝ :=
            { toFun := fun A => A i j
              map_add' := fun _ _ => rfl
              map_smul' := fun _ _ => rfl }
          have h := hasDerivAt_linearMap_exp_smul ev (-T) s
          change HasDerivAt (fun u : ℝ => NormedSpace.exp (u • (-T)) i j)
            ((NormedSpace.exp (s • (-T)) * (-T)) i j) s at h
          have heq : (fun u : ℝ => M₁ u (some i) (some j)) =
              fun u : ℝ => NormedSpace.exp (u • (-T)) i j := funext fun u => by
            simp [M₁, blockDiag1, neg_smul, smul_neg]
          rw [heq]
          simpa [blockDiag0, neg_smul, smul_neg, mul_neg] using h
    have hv₂_entry : ∀ (s : ℝ) (b : BallIndex n),
        HasDerivAt (fun u : ℝ => v₂ u b) ((blockDiag0 T *ᵥ v₂ s) b) s := by
      intro s b
      let L₂ : Matrix (JointIndex m n) (JointIndex m n) ℝ →ₗ[ℝ] ℝ :=
        { toFun := fun A => margB (A *ᵥ z) b
          map_add' := fun A B => by simp [Matrix.add_mulVec, map_add]
          map_smul' := fun c A => by simp [Matrix.smul_mulVec, map_smul] }
      have h := hasDerivAt_linearMap_exp_smul L₂ X s
      have hcomm : NormedSpace.exp (s • X) * X = X * NormedSpace.exp (s • X) :=
        ((Commute.smul_left (Commute.refl X) s).exp_left).eq
      have heq : L₂ (NormedSpace.exp (s • X) * X) = (blockDiag0 T *ᵥ v₂ s) b := by
        dsimp only [L₂, LinearMap.coe_mk, AddHom.coe_mk, v₂]
        rw [hcomm, ← Matrix.mulVec_mulVec, hmarg_X]
      rwa [heq] at h
    have hf_const : f t = f 0 := by
      ext a
      have hf_deriv : ∀ s : ℝ, HasDerivAt (fun u : ℝ => f u a) 0 s := by
        intro s
        have hsum := HasDerivAt.fun_sum (u := (Finset.univ : Finset (BallIndex n)))
          (fun b _ => (hM₁_entry s a b).mul (hv₂_entry s b))
        have h0 : ∑ b : BallIndex n,
            (-(blockDiag0 (NormedSpace.exp ((-s) • T) * T) a b) * v₂ s b +
              M₁ s a b * (blockDiag0 T *ᵥ v₂ s) b) = 0 := by
          have hvec : -(blockDiag0 (NormedSpace.exp ((-s) • T) * T) *ᵥ v₂ s) +
              M₁ s *ᵥ (blockDiag0 T *ᵥ v₂ s) = 0 := by
            dsimp only [M₁]
            rw [Matrix.mulVec_mulVec, blockDiag1_mul_blockDiag0, neg_add_cancel]
          have h1 := congrFun hvec a
          change -(∑ b : BallIndex n, blockDiag0 (NormedSpace.exp ((-s) • T) * T) a b * v₂ s b) +
              ∑ b : BallIndex n, M₁ s a b * (blockDiag0 T *ᵥ v₂ s) b = 0 at h1
          rw [Finset.sum_add_distrib]
          simp_rw [neg_mul]
          rw [Finset.sum_neg_distrib]
          exact h1
        rw [h0] at hsum
        exact hsum
      exact is_const_of_deriv_eq_zero (fun s => (hf_deriv s).differentiableAt)
        (fun s => (hf_deriv s).deriv) t 0
    have hf0 : f 0 = margB z := by simp [f, M₁, v₂, NormedSpace.exp_zero, blockDiag1_one]
    rw [hf0] at hf_const
    have hmul := congrArg (blockDiag1 (NormedSpace.exp (t • T)) *ᵥ ·) hf_const
    dsimp only [f, M₁, v₂] at hmul
    rw [Matrix.mulVec_mulVec, blockDiag1_mul, neg_smul, exp_mul_exp_neg (t • T),
      blockDiag1_one, Matrix.one_mulVec] at hmul
    exact hmul
  -- Now for any a ∈ B^m and unit b ∈ S^{n-1}, exp(t•X)(hat a ⊗ hat b) stays a product!
  have hprod_deriv : ∀ (a : Fin m → ℝ) (b : Fin n → ℝ),
      dotProduct a a ≤ 1 → dotProduct b b = 1 →
      ∀ (i : Fin m) (j : Fin n),
        (X *ᵥ product (hatVec a) (hatVec b)) (some i, some j) =
          (X *ᵥ product (hatVec a) (hatVec b)) (some i, none) * b j +
          a i * (X *ᵥ product (hatVec a) (hatVec b)) (none, some j) := by
    intro a b ha hb i j
    let z0 := product (hatVec a) (hatVec b)
    have hz0 : z0 ∈ states := hStates.containsProducts
      ⟨hatVec a, (hatVec_mem_ballStates a).mpr ha, hatVec b, (hatVec_mem_ballStates b).mpr hb.le, rfl⟩
    have hfact : ∀ t : ℝ,
        (NormedSpace.exp (t • X) *ᵥ z0) (some i, some j) =
        (NormedSpace.exp (t • X) *ᵥ z0) (some i, none) *
        (NormedSpace.exp (t • X) *ᵥ z0) (none, some j) := by
      intro t
      obtain ⟨T, hT, hTeq⟩ := mem_matrices_apply (hX t)
      have hmem : NormedSpace.exp (t • X) *ᵥ z0 ∈ states := by
        rw [← hTeq z0]; exact hStates.invariant T hT hz0
      have hmarg0 : margB z0 = hatVec b := by ext β; simp [margB, z0, product, hatVec]
      have hmarg_t : (fun β => (NormedSpace.exp (t • X) *ᵥ z0) (none, β)) =
          hatVec (NormedSpace.exp (t • getT X) *ᵥ b) := by
        change margB (NormedSpace.exp (t • X) *ᵥ z0) = _
        rw [hmarg_exp t z0, hmarg0, blockDiag1_mulVec_hatVec]
      have horth_t : (NormedSpace.exp (t • getT X))ᵀ * NormedSpace.exp (t • getT X) = 1 :=
        exp_skew_orth (by rw [Matrix.transpose_smul, hR.getT_skew, smul_neg])
      have hpure_t : (fun β => (NormedSpace.exp (t • X) *ᵥ z0) (none, β)) ∈ pureBallStates n := by
        rw [hmarg_t, hatVec_mem_pureBallStates, dotProduct_orth_mulVec horth_t, hb]
      have hprod := pure_marginal_B_is_product hStates hmem hpure_t
      exact congrFun hprod (some i, some j)
    have hcoord_deriv : ∀ p : JointIndex m n,
        HasDerivAt (fun t : ℝ => (NormedSpace.exp (t • X) *ᵥ z0) p) ((X *ᵥ z0) p) 0 := by
      intro p
      let L : Matrix (JointIndex m n) (JointIndex m n) ℝ →ₗ[ℝ] ℝ :=
        { toFun := fun M => (M *ᵥ z0) p
          map_add' := fun A B => by simp [Matrix.add_mulVec]
          map_smul' := fun c A => by simp [Matrix.smul_mulVec] }
      exact hasDerivAt_linearMap_exp_smul_zero L X
    have hlhs := hcoord_deriv (some i, some j)
    have hrhs := (hcoord_deriv (some i, none)).mul (hcoord_deriv (none, some j))
    have hsame : (fun t : ℝ => (NormedSpace.exp (t • X) *ᵥ z0) (some i, some j)) =
        (fun t : ℝ => (NormedSpace.exp (t • X) *ᵥ z0) (some i, none) *
          (NormedSpace.exp (t • X) *ᵥ z0) (none, some j)) := funext hfact
    rw [hsame] at hlhs
    have heq := hlhs.unique hrhs
    simp only [zero_smul, NormedSpace.exp_zero, Matrix.one_mulVec, z0, product, hatVec, mul_one,
      one_mul] at heq
    exact heq
  -- Expand X *ᵥ product (hat a) (hat b) using TangentRels + hVe
  have hcancel : ∀ (a : Fin m → ℝ) (b : Fin n → ℝ),
      dotProduct a a ≤ 1 → dotProduct b b = 1 →
      ∀ (i : Fin m) (j : Fin n),
        (∑ i' : Fin m, ∑ j' : Fin n, getC X (i, j) (i', j') * a i' * b j') +
        (∑ i' : Fin m, X (some i, none) (some i', some j) * a i') =
        (∑ k : Fin n, ∑ i' : Fin m, X (some i, none) (some i', some k) * a i' * b k) * b j := by
    intro a b ha hb i j
    have h0 := hprod_deriv a b ha hb i j
    have hA_val : (X *ᵥ product (hatVec a) (hatVec b)) (some i, none) =
        (∑ i' : Fin m, getS X i i' * a i') +
        (∑ k : Fin n, ∑ i' : Fin m, X (some i, none) (some i', some k) * a i' * b k) := by
      simp only [Matrix.mulVec, dotProduct, product, Fintype.sum_prod_type, Fintype.sum_option,
        hatVec, mul_one, one_mul, hR.col_unit (some i) none, zero_mul, zero_add]
      have hAB0 : ∑ k : Fin n, X (some i, none) (none, some k) * b k = 0 :=
        Finset.sum_eq_zero fun k _ => by rw [hR.entry_A_B i k, zero_mul]
      rw [hAB0, zero_add, Finset.sum_add_distrib]
      congr 1
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun k _ => Finset.sum_congr rfl fun i' _ => by ring
    have hB_val : (X *ᵥ product (hatVec a) (hatVec b)) (none, some j) =
        ∑ j' : Fin n, getT X j j' * b j' := by
      simp only [Matrix.mulVec, dotProduct, product, Fintype.sum_prod_type, Fintype.sum_option,
        hatVec, mul_one, one_mul, hR.col_unit none (some j), zero_mul, zero_add]
      have hA0 : ∑ i' : Fin m, (X (none, some j) (some i', none) * a i' +
          ∑ j' : Fin n, X (none, some j) (some i', some j') * (a i' * b j')) = 0 :=
        Finset.sum_eq_zero fun i' _ => by
          rw [hR.entry_B_A j i', zero_mul, zero_add]
          exact Finset.sum_eq_zero fun j' _ => by rw [hVe i' j j', zero_mul]
      rw [hA0, add_zero]
      rfl
    have hAB_val : (X *ᵥ product (hatVec a) (hatVec b)) (some i, some j) =
        (∑ i' : Fin m, X (some i, none) (some i', some j) * a i') +
        (∑ i' : Fin m, getS X i i' * a i') * b j +
        a i * (∑ j' : Fin n, getT X j j' * b j') +
        (∑ i' : Fin m, ∑ j' : Fin n, getC X (i, j) (i', j') * a i' * b j') := by
      simp only [Matrix.mulVec, dotProduct, product, Fintype.sum_prod_type, Fintype.sum_option,
        hatVec, mul_one, one_mul, hR.col_unit (some i) (some j), zero_mul, zero_add]
      have hB0 : ∑ j' : Fin n, X (some i, some j) (none, some j') * b j' = 0 :=
        Finset.sum_eq_zero fun j' _ => by rw [hR.entry_AB_B i j j', hVe i j j', zero_mul]
      rw [hB0, zero_add, Finset.sum_add_distrib]
      have h1 : ∑ i' : Fin m, X (some i, some j) (some i', none) * a i' =
          ∑ i' : Fin m, X (some i, none) (some i', some j) * a i' :=
        Finset.sum_congr rfl fun i' _ => by rw [hR.entry_AB_A i i' j]
      have h2 : ∑ i' : Fin m, ∑ j' : Fin n, X (some i, some j) (some i', some j') * (a i' * b j') =
          (∑ i' : Fin m, getS X i i' * a i') * b j +
          a i * (∑ j' : Fin n, getT X j j' * b j') +
          (∑ i' : Fin m, ∑ j' : Fin n, getC X (i, j) (i', j') * a i' * b j') := by
        simp_rw [hR.entry_AB_AB, add_mul, Finset.sum_add_distrib]
        have hS_part : ∑ i' : Fin m, ∑ j' : Fin n, (if j = j' then getS X i i' else 0) * (a i' * b j') =
            (∑ i' : Fin m, getS X i i' * a i') * b j := by
          rw [Finset.sum_mul]
          refine Finset.sum_congr rfl fun i' _ => ?_
          rw [Finset.sum_eq_single j]
          · simp; ring
          · intro j' _ hj'; simp [Ne.symm hj']
          · intro h; exact absurd (Finset.mem_univ _) h
        have hT_part : ∑ i' : Fin m, ∑ j' : Fin n, (if i = i' then getT X j j' else 0) * (a i' * b j') =
            a i * ∑ j' : Fin n, getT X j j' * b j' := by
          rw [Finset.sum_eq_single i]
          · rw [Finset.mul_sum]
            refine Finset.sum_congr rfl fun j' _ => by simp; ring
          · intro i' _ hi'; exact Finset.sum_eq_zero fun j' _ => by simp [Ne.symm hi']
          · intro h; exact absurd (Finset.mem_univ _) h
        have hC_part : ∑ i' : Fin m, ∑ j' : Fin n, getC X (i, j) (i', j') * (a i' * b j') =
            ∑ i' : Fin m, ∑ j' : Fin n, getC X (i, j) (i', j') * a i' * b j' :=
          Finset.sum_congr rfl fun i' _ => Finset.sum_congr rfl fun j' _ => by ring
        rw [hS_part, hT_part, hC_part]
      rw [h1, h2]; ring
    rw [hAB_val, hA_val, hB_val] at h0
    linarith
  -- Separate b vs -b to kill C and U!
  have hC0 : getC X = 0 := by
    ext ⟨i, j⟩ ⟨i', j'⟩
    have hpos := hcancel (Pi.single i' 1) (Pi.single j' 1) (by simp) (by simp) i j
    have hneg := hcancel (Pi.single i' 1) (-Pi.single j' 1) (by simp) (by simp) i j
    simp only [Pi.single_apply, Pi.neg_apply, mul_ite, mul_one, mul_zero, mul_neg,
      Finset.sum_ite_eq', Finset.mem_univ, ↓reduceIte, Finset.sum_neg_distrib] at hpos hneg
    simp only [Matrix.zero_apply]
    by_cases hjj' : j = j'
    · subst hjj'; simp only [↓reduceIte, neg_neg, neg_zero] at hpos hneg; linarith
    · simp only [hjj', ↓reduceIte, neg_neg, neg_zero] at hpos hneg; linarith
  have hU0 : getU X = 0 := by
    apply LinearMap.ext
    intro y
    ext i i'
    simp only [getU, LinearMap.coe_mk, AddHom.coe_mk, Matrix.of_apply, LinearMap.zero_apply,
      Matrix.zero_apply]
    refine Finset.sum_eq_zero fun j _ => ?_
    -- Pick j' ≠ j using 2 ≤ n
    let j' : Fin n := ⟨(j.val + 1) % n, Nat.mod_lt _ (by omega)⟩
    have hj' : j' ≠ j := by
      intro h
      have hv := congrArg Fin.val h
      dsimp only [j'] at hv
      have h1 : j.val < n := j.isLt
      by_cases hlast : j.val + 1 = n
      · rw [hlast, Nat.mod_self] at hv; omega
      · rw [Nat.mod_eq_of_lt (by omega)] at hv; omega
    have h1 := hcancel (Pi.single i' 1) (Pi.single j' 1) (by simp) (by simp) i j
    rw [hC0] at h1
    simp only [Matrix.zero_apply, zero_mul, Finset.sum_const_zero, zero_add,
      Pi.single_apply, mul_ite, mul_one, mul_zero, Finset.sum_ite_eq', Finset.mem_univ,
      ↓reduceIte, if_neg hj'.symm] at h1
    rw [h1, mul_zero]
  exact ⟨hU0, hC0⟩

lemma getV_and_getC_eq_zero_of_getU_eq_zero {m n : ℕ} (hm : 2 ≤ m)
    {G : Subgroup (Reversible (JointIndex m n))}
    {states : Set (JointIndex m n → ℝ)}
    (hStates : AdmissibleComposite G states)
    {X : Matrix (JointIndex m n) (JointIndex m n) ℝ}
    (hX : X ∈ lieAlg (matrices G)) (hU : getU X = 0) :
    getV X = 0 ∧ getC X = 0 := by
  have hR := lieAlg_tangentRels hStates hX
  have hUe : ∀ i i' j, X (some i, none) (some i', some j) = 0 := fun i i' j => by
    have h0 := congrFun (congrFun (congrArg (fun f => f (Pi.single j 1)) hU) i) i'
    simpa [getU, Pi.single_apply] using h0
  let margA : (JointIndex m n → ℝ) →ₗ[ℝ] (BallIndex m → ℝ) :=
    { toFun := fun z α => z (α, none)
      map_add' := fun _ _ => rfl
      map_smul' := fun _ _ => rfl }
  have hmarg_X : ∀ z : JointIndex m n → ℝ, margA (X *ᵥ z) = blockDiag0 (getS X) *ᵥ margA z := by
    intro z
    ext α
    cases α with
    | none =>
      simp only [margA, LinearMap.coe_mk, AddHom.coe_mk, Matrix.mulVec, dotProduct,
        Fintype.sum_prod_type, blockDiag0, Matrix.of_apply, zero_mul, Finset.sum_const_zero]
      exact Finset.sum_eq_zero fun α' _ => Finset.sum_eq_zero fun β' _ => by
        rw [hR.row_unit α' β', zero_mul]
    | some i =>
      simp only [margA, LinearMap.coe_mk, AddHom.coe_mk, Matrix.mulVec, dotProduct,
        Fintype.sum_prod_type, Fintype.sum_option, blockDiag0, getS, Matrix.of_apply, zero_mul,
        zero_add]
      have hcol0 : X (some i, none) (none, none) * z (none, none) = 0 := by
        rw [hR.col_unit (some i) none, zero_mul]
      have hB0 : ∑ j : Fin n, X (some i, none) (none, some j) * z (none, some j) = 0 :=
        Finset.sum_eq_zero fun j _ => by rw [hR.entry_A_B i j, zero_mul]
      rw [hcol0, hB0, zero_add, zero_add]
      refine Finset.sum_congr rfl fun i' _ => ?_
      have hU0 : ∑ j : Fin n, X (some i, none) (some i', some j) * z (some i', some j) = 0 :=
        Finset.sum_eq_zero fun j _ => by rw [hUe i i' j, zero_mul]
      rw [hU0, add_zero]
  have hmarg_exp : ∀ (t : ℝ) (z : JointIndex m n → ℝ),
      margA (NormedSpace.exp (t • X) *ᵥ z) =
        blockDiag1 (NormedSpace.exp (t • getS X)) *ᵥ margA z := by
    intro t z
    let S := getS X
    let M₁ : ℝ → Matrix (BallIndex m) (BallIndex m) ℝ :=
      fun u => blockDiag1 (NormedSpace.exp ((-u) • S))
    let v₂ : ℝ → (BallIndex m → ℝ) :=
      fun u => margA (NormedSpace.exp (u • X) *ᵥ z)
    let f : ℝ → (BallIndex m → ℝ) := fun s => M₁ s *ᵥ v₂ s
    have hM₁_entry : ∀ (s : ℝ) (a b : BallIndex m),
        HasDerivAt (fun u : ℝ => M₁ u a b) (-(blockDiag0 (NormedSpace.exp ((-s) • S) * S) a b)) s := by
      intro s a b
      cases a with
      | none =>
        cases b with
        | none => simpa [M₁, blockDiag1, blockDiag0] using hasDerivAt_const s (1 : ℝ)
        | some _ => simpa [M₁, blockDiag1, blockDiag0] using hasDerivAt_const s (0 : ℝ)
      | some i =>
        cases b with
        | none => simpa [M₁, blockDiag1, blockDiag0] using hasDerivAt_const s (0 : ℝ)
        | some j =>
          let ev : Matrix (Fin m) (Fin m) ℝ →ₗ[ℝ] ℝ :=
            { toFun := fun A => A i j
              map_add' := fun _ _ => rfl
              map_smul' := fun _ _ => rfl }
          have h := hasDerivAt_linearMap_exp_smul ev (-S) s
          change HasDerivAt (fun u : ℝ => NormedSpace.exp (u • (-S)) i j)
            ((NormedSpace.exp (s • (-S)) * (-S)) i j) s at h
          have heq : (fun u : ℝ => M₁ u (some i) (some j)) =
              fun u : ℝ => NormedSpace.exp (u • (-S)) i j := funext fun u => by
            simp [M₁, blockDiag1, neg_smul, smul_neg]
          rw [heq]
          simpa [blockDiag0, neg_smul, smul_neg, mul_neg] using h
    have hv₂_entry : ∀ (s : ℝ) (b : BallIndex m),
        HasDerivAt (fun u : ℝ => v₂ u b) ((blockDiag0 S *ᵥ v₂ s) b) s := by
      intro s b
      let L₂ : Matrix (JointIndex m n) (JointIndex m n) ℝ →ₗ[ℝ] ℝ :=
        { toFun := fun A => margA (A *ᵥ z) b
          map_add' := fun A B => by simp [Matrix.add_mulVec, map_add]
          map_smul' := fun c A => by simp [Matrix.smul_mulVec, map_smul] }
      have h := hasDerivAt_linearMap_exp_smul L₂ X s
      have hcomm : NormedSpace.exp (s • X) * X = X * NormedSpace.exp (s • X) :=
        ((Commute.smul_left (Commute.refl X) s).exp_left).eq
      have heq : L₂ (NormedSpace.exp (s • X) * X) = (blockDiag0 S *ᵥ v₂ s) b := by
        dsimp only [L₂, LinearMap.coe_mk, AddHom.coe_mk, v₂]
        rw [hcomm, ← Matrix.mulVec_mulVec, hmarg_X]
      rwa [heq] at h
    have hf_const : f t = f 0 := by
      ext a
      have hf_deriv : ∀ s : ℝ, HasDerivAt (fun u : ℝ => f u a) 0 s := by
        intro s
        have hsum := HasDerivAt.fun_sum (u := (Finset.univ : Finset (BallIndex m)))
          (fun b _ => (hM₁_entry s a b).mul (hv₂_entry s b))
        have h0 : ∑ b : BallIndex m,
            (-(blockDiag0 (NormedSpace.exp ((-s) • S) * S) a b) * v₂ s b +
              M₁ s a b * (blockDiag0 S *ᵥ v₂ s) b) = 0 := by
          have hvec : -(blockDiag0 (NormedSpace.exp ((-s) • S) * S) *ᵥ v₂ s) +
              M₁ s *ᵥ (blockDiag0 S *ᵥ v₂ s) = 0 := by
            dsimp only [M₁]
            rw [Matrix.mulVec_mulVec, blockDiag1_mul_blockDiag0, neg_add_cancel]
          have h1 := congrFun hvec a
          change -(∑ b : BallIndex m, blockDiag0 (NormedSpace.exp ((-s) • S) * S) a b * v₂ s b) +
              ∑ b : BallIndex m, M₁ s a b * (blockDiag0 S *ᵥ v₂ s) b = 0 at h1
          rw [Finset.sum_add_distrib]
          simp_rw [neg_mul]
          rw [Finset.sum_neg_distrib]
          exact h1
        rw [h0] at hsum
        exact hsum
      exact is_const_of_deriv_eq_zero (fun s => (hf_deriv s).differentiableAt)
        (fun s => (hf_deriv s).deriv) t 0
    have hf0 : f 0 = margA z := by simp [f, M₁, v₂, NormedSpace.exp_zero, blockDiag1_one]
    rw [hf0] at hf_const
    have hmul := congrArg (blockDiag1 (NormedSpace.exp (t • S)) *ᵥ ·) hf_const
    dsimp only [f, M₁, v₂] at hmul
    rw [Matrix.mulVec_mulVec, blockDiag1_mul, neg_smul, exp_mul_exp_neg (t • S),
      blockDiag1_one, Matrix.one_mulVec] at hmul
    exact hmul
  have hprod_deriv : ∀ (a : Fin m → ℝ) (b : Fin n → ℝ),
      dotProduct a a = 1 → dotProduct b b ≤ 1 →
      ∀ (i : Fin m) (j : Fin n),
        (X *ᵥ product (hatVec a) (hatVec b)) (some i, some j) =
          (X *ᵥ product (hatVec a) (hatVec b)) (some i, none) * b j +
          a i * (X *ᵥ product (hatVec a) (hatVec b)) (none, some j) := by
    intro a b ha hb i j
    let z0 := product (hatVec a) (hatVec b)
    have hz0 : z0 ∈ states := hStates.containsProducts
      ⟨hatVec a, (hatVec_mem_ballStates a).mpr ha.le, hatVec b, (hatVec_mem_ballStates b).mpr hb, rfl⟩
    have hfact : ∀ t : ℝ,
        (NormedSpace.exp (t • X) *ᵥ z0) (some i, some j) =
        (NormedSpace.exp (t • X) *ᵥ z0) (some i, none) *
        (NormedSpace.exp (t • X) *ᵥ z0) (none, some j) := by
      intro t
      obtain ⟨T, hT, hTeq⟩ := mem_matrices_apply (hX t)
      have hmem : NormedSpace.exp (t • X) *ᵥ z0 ∈ states := by
        rw [← hTeq z0]; exact hStates.invariant T hT hz0
      have hmarg0 : margA z0 = hatVec a := by ext α; simp [margA, z0, product, hatVec]
      have hmarg_t : (fun α => (NormedSpace.exp (t • X) *ᵥ z0) (α, none)) =
          hatVec (NormedSpace.exp (t • getS X) *ᵥ a) := by
        change margA (NormedSpace.exp (t • X) *ᵥ z0) = _
        rw [hmarg_exp t z0, hmarg0, blockDiag1_mulVec_hatVec]
      have horth_t : (NormedSpace.exp (t • getS X))ᵀ * NormedSpace.exp (t • getS X) = 1 :=
        exp_skew_orth (by rw [Matrix.transpose_smul, hR.getS_skew, smul_neg])
      have hpure_t : (fun α => (NormedSpace.exp (t • X) *ᵥ z0) (α, none)) ∈ pureBallStates m := by
        rw [hmarg_t, hatVec_mem_pureBallStates, dotProduct_orth_mulVec horth_t, ha]
      have hprod := pure_marginal_A_is_product hStates hmem hpure_t
      exact congrFun hprod (some i, some j)
    have hcoord_deriv : ∀ p : JointIndex m n,
        HasDerivAt (fun t : ℝ => (NormedSpace.exp (t • X) *ᵥ z0) p) ((X *ᵥ z0) p) 0 := by
      intro p
      let L : Matrix (JointIndex m n) (JointIndex m n) ℝ →ₗ[ℝ] ℝ :=
        { toFun := fun M => (M *ᵥ z0) p
          map_add' := fun A B => by simp [Matrix.add_mulVec]
          map_smul' := fun c A => by simp [Matrix.smul_mulVec] }
      exact hasDerivAt_linearMap_exp_smul_zero L X
    have hlhs := hcoord_deriv (some i, some j)
    have hrhs := (hcoord_deriv (some i, none)).mul (hcoord_deriv (none, some j))
    have hsame : (fun t : ℝ => (NormedSpace.exp (t • X) *ᵥ z0) (some i, some j)) =
        (fun t : ℝ => (NormedSpace.exp (t • X) *ᵥ z0) (some i, none) *
          (NormedSpace.exp (t • X) *ᵥ z0) (none, some j)) := funext hfact
    rw [hsame] at hlhs
    have heq := hlhs.unique hrhs
    simp only [zero_smul, NormedSpace.exp_zero, Matrix.one_mulVec, z0, product, hatVec, mul_one,
      one_mul] at heq
    exact heq
  have hcancel : ∀ (a : Fin m → ℝ) (b : Fin n → ℝ),
      dotProduct a a = 1 → dotProduct b b ≤ 1 →
      ∀ (i : Fin m) (j : Fin n),
        (∑ i' : Fin m, ∑ j' : Fin n, getC X (i, j) (i', j') * a i' * b j') +
        (∑ j' : Fin n, X (none, some j) (some i, some j') * b j') =
        a i * (∑ k : Fin m, ∑ j' : Fin n, X (none, some j) (some k, some j') * a k * b j') := by
    intro a b ha hb i j
    have h0 := hprod_deriv a b ha hb i j
    have hA_val : (X *ᵥ product (hatVec a) (hatVec b)) (some i, none) =
        ∑ i' : Fin m, getS X i i' * a i' := by
      simp only [Matrix.mulVec, dotProduct, product, Fintype.sum_prod_type, Fintype.sum_option,
        hatVec, mul_one, one_mul, hR.col_unit (some i) none, zero_mul, zero_add]
      have hAB0 : ∑ k : Fin n, X (some i, none) (none, some k) * b k = 0 :=
        Finset.sum_eq_zero fun k _ => by rw [hR.entry_A_B i k, zero_mul]
      rw [hAB0, zero_add]
      refine Finset.sum_congr rfl fun i' _ => ?_
      have hU0 : ∑ k : Fin n, X (some i, none) (some i', some k) * (a i' * b k) = 0 :=
        Finset.sum_eq_zero fun k _ => by rw [hUe i i' k, zero_mul]
      rw [hU0, add_zero]; rfl
    have hB_val : (X *ᵥ product (hatVec a) (hatVec b)) (none, some j) =
        (∑ j' : Fin n, getT X j j' * b j') +
        (∑ k : Fin m, ∑ j' : Fin n, X (none, some j) (some k, some j') * a k * b j') := by
      simp only [Matrix.mulVec, dotProduct, product, Fintype.sum_prod_type, Fintype.sum_option,
        hatVec, mul_one, one_mul, hR.col_unit none (some j), zero_mul, zero_add]
      congr 1
      refine Finset.sum_congr rfl fun k _ => ?_
      rw [hR.entry_B_A j k, zero_mul, zero_add]
      refine Finset.sum_congr rfl fun j' _ => by ring
    have hAB_val : (X *ᵥ product (hatVec a) (hatVec b)) (some i, some j) =
        (∑ j' : Fin n, X (none, some j) (some i, some j') * b j') +
        (∑ i' : Fin m, getS X i i' * a i') * b j +
        a i * (∑ j' : Fin n, getT X j j' * b j') +
        (∑ i' : Fin m, ∑ j' : Fin n, getC X (i, j) (i', j') * a i' * b j') := by
      simp only [Matrix.mulVec, dotProduct, product, Fintype.sum_prod_type, Fintype.sum_option,
        hatVec, mul_one, one_mul, hR.col_unit (some i) (some j), zero_mul, zero_add]
      have h1 : ∑ j' : Fin n, X (some i, some j) (none, some j') * b j' =
          ∑ j' : Fin n, X (none, some j) (some i, some j') * b j' :=
        Finset.sum_congr rfl fun j' _ => by rw [hR.entry_AB_B i j j']
      rw [h1, Finset.sum_add_distrib]
      have hA0 : ∑ i' : Fin m, X (some i, some j) (some i', none) * a i' = 0 :=
        Finset.sum_eq_zero fun i' _ => by rw [hR.entry_AB_A i i' j, hUe i i' j, zero_mul]
      rw [hA0, zero_add]
      have h2 : ∑ i' : Fin m, ∑ j' : Fin n, X (some i, some j) (some i', some j') * (a i' * b j') =
          (∑ i' : Fin m, getS X i i' * a i') * b j +
          a i * (∑ j' : Fin n, getT X j j' * b j') +
          (∑ i' : Fin m, ∑ j' : Fin n, getC X (i, j) (i', j') * a i' * b j') := by
        simp_rw [hR.entry_AB_AB, add_mul, Finset.sum_add_distrib]
        have hS_part : ∑ i' : Fin m, ∑ j' : Fin n, (if j = j' then getS X i i' else 0) * (a i' * b j') =
            (∑ i' : Fin m, getS X i i' * a i') * b j := by
          rw [Finset.sum_mul]
          refine Finset.sum_congr rfl fun i' _ => ?_
          rw [Finset.sum_eq_single j]
          · simp; ring
          · intro j' _ hj'; simp [Ne.symm hj']
          · intro h; exact absurd (Finset.mem_univ _) h
        have hT_part : ∑ i' : Fin m, ∑ j' : Fin n, (if i = i' then getT X j j' else 0) * (a i' * b j') =
            a i * ∑ j' : Fin n, getT X j j' * b j' := by
          rw [Finset.sum_eq_single i]
          · rw [Finset.mul_sum]
            refine Finset.sum_congr rfl fun j' _ => by simp; ring
          · intro i' _ hi'; exact Finset.sum_eq_zero fun j' _ => by simp [Ne.symm hi']
          · intro h; exact absurd (Finset.mem_univ _) h
        have hC_part : ∑ i' : Fin m, ∑ j' : Fin n, getC X (i, j) (i', j') * (a i' * b j') =
            ∑ i' : Fin m, ∑ j' : Fin n, getC X (i, j) (i', j') * a i' * b j' :=
          Finset.sum_congr rfl fun i' _ => Finset.sum_congr rfl fun j' _ => by ring
        rw [hS_part, hT_part, hC_part]
      rw [h2]; ring
    rw [hAB_val, hA_val, hB_val] at h0
    linarith
  have hC0 : getC X = 0 := by
    ext ⟨i, j⟩ ⟨i', j'⟩
    have hpos := hcancel (Pi.single i' 1) (Pi.single j' 1) (by simp) (by simp) i j
    have hneg := hcancel (-Pi.single i' 1) (Pi.single j' 1) (by simp) (by simp) i j
    simp only [Pi.single_apply, Pi.neg_apply, mul_ite, mul_one, mul_zero, mul_neg,
      Finset.sum_ite_eq', Finset.mem_univ, ↓reduceIte, Finset.sum_neg_distrib, neg_mul, neg_neg] at hpos hneg
    simp only [Matrix.zero_apply]
    linarith
  have hV0 : getV X = 0 := by
    apply LinearMap.ext
    intro x
    ext j j'
    simp only [getV, LinearMap.coe_mk, AddHom.coe_mk, Matrix.of_apply, LinearMap.zero_apply,
      Matrix.zero_apply]
    refine Finset.sum_eq_zero fun i _ => ?_
    let i' : Fin m := ⟨(i.val + 1) % m, Nat.mod_lt _ (by omega)⟩
    have hi' : i' ≠ i := by
      intro h
      have hv := congrArg Fin.val h
      dsimp only [i'] at hv
      have h1 : i.val < m := i.isLt
      by_cases hlast : i.val + 1 = m
      · rw [hlast, Nat.mod_self] at hv; omega
      · rw [Nat.mod_eq_of_lt (by omega)] at hv; omega
    have h1 := hcancel (Pi.single i' 1) (Pi.single j' 1) (by simp) (by simp) i j
    rw [hC0] at h1
    simp only [Matrix.zero_apply, zero_mul, Finset.sum_const_zero, zero_add,
      Pi.single_apply, mul_ite, mul_one, mul_zero, Finset.sum_ite_eq', Finset.mem_univ,
      ↓reduceIte, if_neg hi'.symm] at h1
    rw [h1, mul_zero]
  exact ⟨hV0, hC0⟩

/-! ## Section 5: Interaction Subspace W and S = T = C = 0 on W -/

def localSub {m n : ℕ} {G : Subgroup (Reversible (JointIndex m n))}
    (hG : IsClosedMatGroup (matrices G)) :
    Submodule ℝ (Matrix (JointIndex m n) (JointIndex m n) ℝ) where
  carrier := {X | X ∈ lieAlg (matrices G) ∧ getU X = 0}
  zero_mem' := ⟨zero_mem_lieAlg hG, by apply LinearMap.ext; intro y; ext i i'; simp [getU]⟩
  add_mem' := fun {X Y} hX hY => ⟨add_mem_lieAlg hG hX.1 hY.1, by
    apply LinearMap.ext; intro y; ext i i'
    have h1 := congrFun (congrFun (congrArg (fun f => f y) hX.2) i) i'
    have h2 := congrFun (congrFun (congrArg (fun f => f y) hY.2) i) i'
    simp only [getU, LinearMap.coe_mk, AddHom.coe_mk, Matrix.of_apply, LinearMap.zero_apply,
      Matrix.zero_apply, Matrix.add_apply, mul_add, Finset.sum_add_distrib] at h1 h2 ⊢
    linarith⟩
  smul_mem' := fun c {X} hX => ⟨smul_mem_lieAlg hG c hX.1, by
    apply LinearMap.ext; intro y; ext i i'
    have h1 := congrFun (congrFun (congrArg (fun f => f y) hX.2) i) i'
    simp only [getU, LinearMap.coe_mk, AddHom.coe_mk, Matrix.of_apply, LinearMap.zero_apply,
      Matrix.zero_apply, Matrix.smul_apply, smul_eq_mul] at h1 ⊢
    have : ∑ j : Fin n, y j * (c * X (some i, none) (some i', some j)) =
        c * ∑ j : Fin n, y j * X (some i, none) (some i', some j) := by
      rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun j _ => by ring
    rw [this, h1, mul_zero]⟩

def WSub {m n : ℕ} {G : Subgroup (Reversible (JointIndex m n))}
    (hG : IsClosedMatGroup (matrices G)) :
    Submodule ℝ (Matrix (JointIndex m n) (JointIndex m n) ℝ) where
  carrier := {X | X ∈ lieAlg (matrices G) ∧ ∀ Y ∈ localSub hG, Matrix.trace (Yᵀ * X) = 0}
  zero_mem' := ⟨zero_mem_lieAlg hG, fun _ _ => by simp⟩
  add_mem' := fun {X₁ X₂} h₁ h₂ => ⟨add_mem_lieAlg hG h₁.1 h₂.1, fun Y hY => by
    rw [Matrix.mul_add, Matrix.trace_add, h₁.2 Y hY, h₂.2 Y hY, add_zero]⟩
  smul_mem' := fun c {X} hX => ⟨smul_mem_lieAlg hG c hX.1, fun Y hY => by
    rw [Matrix.mul_smul, Matrix.trace_smul, hX.2 Y hY, smul_zero]⟩

lemma lieAlg_subset_localSub_of_WSub_eq_bot {m n : ℕ}
    {G : Subgroup (Reversible (JointIndex m n))} (hG : IsClosedMatGroup (matrices G))
    (hW : WSub hG = ⊥) {X : Matrix (JointIndex m n) (JointIndex m n) ℝ}
    (hX : X ∈ lieAlg (matrices G)) : X ∈ localSub hG := by
  -- Use Gram-Schmidt orthonormal basis on localSub hG with Frobenius inner product
  let B : Matrix (JointIndex m n) (JointIndex m n) ℝ →
      Matrix (JointIndex m n) (JointIndex m n) ℝ → ℝ := fun A C => Matrix.trace (Aᵀ * C)
  have hB_add : ∀ x y z, B (x + y) z = B x z + B y z := fun x y z => by
    simp [B, Matrix.transpose_add, Matrix.add_mul, Matrix.trace_add]
  have hB_smul : ∀ c x y, B (c • x) y = c * B x y := fun c x y => by
    simp [B, Matrix.transpose_smul, Matrix.smul_mul]
  have hB_symm : ∀ x y, B x y = B y x := fun x y => by
    dsimp only [B]
    rw [← Matrix.trace_transpose, Matrix.transpose_mul, Matrix.transpose_transpose]
  have hB_pos : ∀ x, x ≠ 0 → 0 < B x x := by
    intro x hx
    have htr : Matrix.trace (xᵀ * x) = ∑ p : JointIndex m n, ∑ q : JointIndex m n, x q p * x q p := by
      simp [Matrix.trace, Matrix.diag, Matrix.mul_apply]
    dsimp only [B]; rw [htr]
    obtain ⟨q0, p0, hqp⟩ : ∃ q0 p0, x q0 p0 ≠ 0 := by
      by_contra hall; push_neg at hall; exact hx (Matrix.ext hall)
    refine Finset.sum_pos' (fun p _ => Finset.sum_nonneg fun q _ => mul_self_nonneg _) ?_
    exact ⟨p0, Finset.mem_univ _, Finset.sum_pos' (fun q _ => mul_self_nonneg _)
      ⟨q0, Finset.mem_univ _, mul_self_pos.mpr hqp⟩⟩
  obtain ⟨r, e, he_mem, he_orth, he_repr⟩ :=
    exists_orthonormal_basis_of_bilinear B hB_add hB_smul hB_symm hB_pos (localSub hG)
  let proj := ∑ i : Fin r, B (e i) X • e i
  have hproj_mem : proj ∈ localSub hG :=
    (localSub hG).sum_mem fun i _ => (localSub hG).smul_mem _ (he_mem i)
  let w := X - proj
  have hw_W : w ∈ WSub hG := by
    refine ⟨(lieAlgSubmodule hG).sub_mem hX hproj_mem.1, fun Y hY => ?_⟩
    have hY_repr := he_repr Y hY
    change B Y w = 0
    rw [hY_repr]
    have hB_sum : ∀ (f : Fin r → Matrix (JointIndex m n) (JointIndex m n) ℝ)
        (z : Matrix (JointIndex m n) (JointIndex m n) ℝ),
        B (∑ i : Fin r, f i) z = ∑ i : Fin r, B (f i) z := fun f z => by
      simp [B, Matrix.transpose_sum, Matrix.sum_mul, Matrix.trace_sum]
    rw [hB_sum]
    refine Finset.sum_eq_zero fun i _ => ?_
    rw [hB_smul]
    have hBiw : B (e i) w = 0 := by
      have hsub : B (e i) (X - proj) = B (e i) X - B (e i) proj := by
        rw [hB_symm, sub_eq_add_neg, hB_add, ← neg_one_smul ℝ proj, hB_smul, hB_symm X, hB_symm proj]
        ring
      rw [hsub, hB_symm (e i) proj, hB_sum]
      rw [Finset.sum_eq_single i]
      · rw [hB_smul, hB_symm, he_orth i i, if_pos rfl, mul_one, sub_self]
      · intro j _ hji; rw [hB_smul, he_orth j i, if_neg hji, mul_zero]
      · intro hi; exact absurd (Finset.mem_univ i) hi
    rw [hBiw, mul_zero]
  rw [hW, Submodule.mem_bot] at hw_W
  have hXeq : X = proj := sub_eq_zero.mp hw_W
  exact hXeq ▸ hproj_mem

lemma conj_kron_getS_getT_getU_getV {m n : ℕ}
    (OA : Matrix (Fin m) (Fin m) ℝ) (OB : Matrix (Fin n) (Fin n) ℝ)
    (X : Matrix (JointIndex m n) (JointIndex m n) ℝ) :
    let g := kron (blockDiag1 OA) (blockDiag1 OB)
    let Y := g * X * gᵀ
    getS Y = OA * getS X * OAᵀ ∧
    getT Y = OB * getT X * OBᵀ ∧
    (∀ y : Fin n → ℝ, getU Y y = OA * getU X (OBᵀ *ᵥ y) * OAᵀ) ∧
    (∀ x : Fin m → ℝ, getV Y x = OB * getV X (OAᵀ *ᵥ x) * OBᵀ) := by
  intro g Y
  have hY_entry : ∀ a₁ b₁ a₂ b₂,
      Y (a₁, b₁) (a₂, b₂) =
        ∑ p₁ : BallIndex m, ∑ q₁ : BallIndex n, ∑ p₂ : BallIndex m, ∑ q₂ : BallIndex n,
          blockDiag1 OA a₁ p₁ * blockDiag1 OB b₁ q₁ * X (p₁, q₁) (p₂, q₂) *
          blockDiag1 OA a₂ p₂ * blockDiag1 OB b₂ q₂ := by
    intro a₁ b₁ a₂ b₂
    simp only [Y, g, Matrix.mul_apply, kron, kron_transpose, Matrix.of_apply,
      Matrix.transpose_apply, Fintype.sum_prod_type]
    calc ∑ x : BallIndex m, ∑ x_1 : BallIndex n,
          (∑ x_2 : BallIndex m, ∑ x_3 : BallIndex n,
            blockDiag1 OA a₁ x_2 * blockDiag1 OB b₁ x_3 * X (x_2, x_3) (x, x_1)) *
          (blockDiag1 OA a₂ x * blockDiag1 OB b₂ x_1)
      = ∑ x : BallIndex m, ∑ x_1 : BallIndex n, ∑ x_2 : BallIndex m, ∑ x_3 : BallIndex n,
          blockDiag1 OA a₁ x_2 * blockDiag1 OB b₁ x_3 * X (x_2, x_3) (x, x_1) *
          blockDiag1 OA a₂ x * blockDiag1 OB b₂ x_1 := by
          refine Finset.sum_congr rfl fun x _ => Finset.sum_congr rfl fun x₁ _ => ?_
          rw [Finset.sum_mul]
          refine Finset.sum_congr rfl fun x₂ _ => ?_
          rw [Finset.sum_mul]
          refine Finset.sum_congr rfl fun x₃ _ => by ring
      _ = ∑ x : BallIndex m, ∑ x_2 : BallIndex m, ∑ x_1 : BallIndex n, ∑ x_3 : BallIndex n,
          blockDiag1 OA a₁ x_2 * blockDiag1 OB b₁ x_3 * X (x_2, x_3) (x, x_1) *
          blockDiag1 OA a₂ x * blockDiag1 OB b₂ x_1 :=
          Finset.sum_congr rfl fun x _ => Finset.sum_comm
      _ = ∑ x_2 : BallIndex m, ∑ x : BallIndex m, ∑ x_1 : BallIndex n, ∑ x_3 : BallIndex n,
          blockDiag1 OA a₁ x_2 * blockDiag1 OB b₁ x_3 * X (x_2, x_3) (x, x_1) *
          blockDiag1 OA a₂ x * blockDiag1 OB b₂ x_1 := Finset.sum_comm
      _ = ∑ x_2 : BallIndex m, ∑ x : BallIndex m, ∑ x_3 : BallIndex n, ∑ x_1 : BallIndex n,
          blockDiag1 OA a₁ x_2 * blockDiag1 OB b₁ x_3 * X (x_2, x_3) (x, x_1) *
          blockDiag1 OA a₂ x * blockDiag1 OB b₂ x_1 :=
          Finset.sum_congr rfl fun x_2 _ => Finset.sum_congr rfl fun x _ => Finset.sum_comm
      _ = ∑ x_2 : BallIndex m, ∑ x_3 : BallIndex n, ∑ x : BallIndex m, ∑ x_1 : BallIndex n,
          blockDiag1 OA a₁ x_2 * blockDiag1 OB b₁ x_3 * X (x_2, x_3) (x, x_1) *
          blockDiag1 OA a₂ x * blockDiag1 OB b₂ x_1 :=
          Finset.sum_congr rfl fun x_2 _ => Finset.sum_comm
  refine ⟨?_, ?_, ?_, ?_⟩
  · ext i i'
    simp only [getS, Matrix.of_apply, hY_entry, Fintype.sum_option, blockDiag1,
      zero_mul, mul_zero, one_mul, mul_one, zero_add, add_zero, Finset.sum_const_zero]
    simp only [Matrix.mul_apply, Matrix.transpose_apply, Matrix.of_apply, Finset.sum_mul, Finset.mul_sum]
    rw [Finset.sum_comm]
  · ext j j'
    simp only [getT, Matrix.of_apply, hY_entry, Fintype.sum_option, blockDiag1,
      zero_mul, mul_zero, one_mul, mul_one, zero_add, add_zero, Finset.sum_const_zero]
    simp only [Matrix.mul_apply, Matrix.transpose_apply, Matrix.of_apply, Finset.sum_mul, Finset.mul_sum]
    rw [Finset.sum_comm]
  · intro y
    ext i i'
    simp only [getU, LinearMap.coe_mk, AddHom.coe_mk, Matrix.of_apply, hY_entry,
      Fintype.sum_option, blockDiag1, zero_mul, mul_zero, one_mul, mul_one, zero_add, add_zero,
      Finset.sum_const_zero]
    simp only [Matrix.mul_apply, Matrix.transpose_apply, Matrix.mulVec, dotProduct,
      Matrix.of_apply, Finset.mul_sum, Finset.sum_mul]
    trans ∑ j : Fin n, ∑ p : Fin m, ∑ q : Fin m, ∑ r : Fin n,
        y j * OA i p * X (some p, none) (some q, some r) * OA i' q * OB j r
    · refine Finset.sum_congr rfl fun j _ => Finset.sum_congr rfl fun p _ =>
        Finset.sum_congr rfl fun q _ => Finset.sum_congr rfl fun r _ => by ring
    · rw [Finset.sum_comm]
      trans ∑ p : Fin m, ∑ q : Fin m, ∑ r : Fin n, ∑ j : Fin n,
          OA i p * (OB j r * y j * X (some p, none) (some q, some r)) * OA i' q
      · refine Finset.sum_congr rfl fun p _ => ?_
        rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun q _ => ?_
        rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun r _ => Finset.sum_congr rfl fun j _ => by ring
      · exact Finset.sum_comm
  · intro x
    ext j j'
    simp only [getV, LinearMap.coe_mk, AddHom.coe_mk, Matrix.of_apply, hY_entry,
      Fintype.sum_option, blockDiag1, zero_mul, mul_zero, one_mul, mul_one, zero_add, add_zero,
      Finset.sum_const_zero]
    simp only [Matrix.mul_apply, Matrix.transpose_apply, Matrix.mulVec, dotProduct,
      Matrix.of_apply, Finset.mul_sum, Finset.sum_mul]
    trans ∑ i : Fin m, ∑ q : Fin n, ∑ p : Fin m, ∑ r : Fin n,
        x i * OB j q * X (none, some q) (some p, some r) * OA i p * OB j' r
    · refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun q _ =>
        Finset.sum_congr rfl fun p _ => Finset.sum_congr rfl fun r _ => by ring
    · rw [Finset.sum_comm]
      trans ∑ q : Fin n, ∑ r : Fin n, ∑ p : Fin m, ∑ i : Fin m,
          OB j q * (OA i p * x i * X (none, some q) (some p, some r)) * OB j' r
      · refine Finset.sum_congr rfl fun q _ => ?_
        rw [Finset.sum_comm]
        conv_lhs =>
          arg 2; ext p
          rw [Finset.sum_comm]
        rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun r _ => Finset.sum_congr rfl fun p _ =>
          Finset.sum_congr rfl fun i _ => by ring
      · exact Finset.sum_comm

lemma WSub_ad_mem {m n : ℕ} {G : Subgroup (Reversible (JointIndex m n))}
    (hG : IsClosedMatGroup (matrices G))
    {OA : Matrix (Fin m) (Fin m) ℝ} {OB : Matrix (Fin n) (Fin n) ℝ}
    (hOA : OAᵀ * OA = 1) (hOB : OBᵀ * OB = 1)
    (hg : kron (blockDiag1 OA) (blockDiag1 OB) ∈ matrices G)
    {X : Matrix (JointIndex m n) (JointIndex m n) ℝ} (hX : X ∈ WSub hG) :
    let g := kron (blockDiag1 OA) (blockDiag1 OB)
    g * X * gᵀ ∈ WSub hG := by
  intro g
  have hg_orth : gᵀ * g = 1 := by
    dsimp only [g]
    rw [kron_transpose, kron_mul, blockDiag1_transpose, blockDiag1_transpose,
      blockDiag1_mul, blockDiag1_mul, hOA, hOB, blockDiag1_one, blockDiag1_one, kron_one]
  have hg_orth' : g * gᵀ = 1 := mul_eq_one_comm.mp hg_orth
  have hg_inv : g⁻¹ = gᵀ := Matrix.inv_eq_right_inv hg_orth'
  have hlie : g * X * gᵀ ∈ lieAlg (matrices G) := by
    have h := ad_mem_lieAlg hG hg hX.1
    rwa [hg_inv] at h
  refine ⟨hlie, fun Y hY => ?_⟩
  have hgT_mem : gᵀ ∈ matrices G := by
    have h := (hG.inv_mem g hg).2
    rwa [hg_inv] at h
  have hgT_Y_g_local : gᵀ * Y * g ∈ localSub hG := by
    refine ⟨?_, ?_⟩
    · have hgT_inv : (gᵀ)⁻¹ = g := Matrix.inv_eq_right_inv hg_orth
      have h := ad_mem_lieAlg hG hgT_mem hY.1
      rwa [hgT_inv] at h
    · have hU := (conj_kron_getS_getT_getU_getV OAᵀ OBᵀ Y).2.2.1
      have hgt_eq : gᵀ = kron (blockDiag1 OAᵀ) (blockDiag1 OBᵀ) := by
        simp [g, kron_transpose, blockDiag1_transpose]
      have hgtT_eq : (kron (blockDiag1 OAᵀ) (blockDiag1 OBᵀ))ᵀ = g := by
        rw [← hgt_eq, Matrix.transpose_transpose]
      rw [hgt_eq, ← hgtT_eq]
      apply LinearMap.ext; intro y
      rw [hU y, hY.2]; simp
  have htr_eq : Matrix.trace (Yᵀ * (g * X * gᵀ)) = Matrix.trace ((gᵀ * Y * g)ᵀ * X) := by
    rw [Matrix.transpose_mul, Matrix.transpose_mul, Matrix.transpose_transpose,
      ← Matrix.mul_assoc, ← Matrix.mul_assoc, Matrix.trace_mul_comm, Matrix.mul_assoc,
      Matrix.mul_assoc, Matrix.mul_assoc]
  rw [htr_eq]
  exact hX.2 (gᵀ * Y * g) hgT_Y_g_local

lemma WSub_getU_inj {m n : ℕ} {G : Subgroup (Reversible (JointIndex m n))}
    (hG : IsClosedMatGroup (matrices G))
    {X : Matrix (JointIndex m n) (JointIndex m n) ℝ} (hX : X ∈ WSub hG) (hU : getU X = 0) :
    X = 0 := by
  have hloc : X ∈ localSub hG := ⟨hX.1, hU⟩
  have htr : Matrix.trace (Xᵀ * X) = 0 := hX.2 X hloc
  by_contra hne
  have hpos : 0 < Matrix.trace (Xᵀ * X) := by
    have h1 : Matrix.trace (Xᵀ * X) = ∑ p : JointIndex m n, ∑ q : JointIndex m n, X q p * X q p := by
      simp [Matrix.trace, Matrix.diag, Matrix.mul_apply]
    rw [h1]
    obtain ⟨q0, p0, hqp⟩ : ∃ q0 p0, X q0 p0 ≠ 0 := by
      by_contra hall; push_neg at hall; exact hne (Matrix.ext hall)
    refine Finset.sum_pos' (fun p _ => Finset.sum_nonneg fun q _ => mul_self_nonneg _) ?_
    exact ⟨p0, Finset.mem_univ _, Finset.sum_pos' (fun q _ => mul_self_nonneg _)
      ⟨q0, Finset.mem_univ _, mul_self_pos.mpr hqp⟩⟩
  linarith

lemma WSub_getV_inj {m n : ℕ} (hn : 2 ≤ n)
    {G : Subgroup (Reversible (JointIndex m n))}
    {states : Set (JointIndex m n → ℝ)}
    (hG : IsClosedMatGroup (matrices G)) (hStates : AdmissibleComposite G states)
    {X : Matrix (JointIndex m n) (JointIndex m n) ℝ} (hX : X ∈ WSub hG) (hV : getV X = 0) :
    X = 0 :=
  WSub_getU_inj hG hX (getU_and_getC_eq_zero_of_getV_eq_zero hn hStates hX.1 hV).1

lemma WSub_getS_eq_zero {m n : ℕ} (hn : 2 ≤ n)
    {HA : Subgroup (Reversible (BallIndex m))} {HB : Subgroup (Reversible (BallIndex n))}
    (hB : BallDynamics n HB)
    {G : Subgroup (Reversible (JointIndex m n))}
    (hG : IsClosedMatGroup (matrices G)) (hLocal : ContainsLocalDynamics HA HB G)
    {X : Matrix (JointIndex m n) (JointIndex m n) ℝ} (hX : X ∈ WSub hG) :
    getS X = 0 := by
  have hHB := orthSet_isTransitiveOrthGroup hB
  -- Let W1 := span {Y - Ad(1 ⊗ OB) Y | Y ∈ WSub, OB ∈ orthSet HB} ⊆ WSub
  let W1 : Submodule ℝ (Matrix (JointIndex m n) (JointIndex m n) ℝ) :=
    Submodule.span ℝ {Z | ∃ Y ∈ WSub hG, ∃ OB ∈ orthSet HB,
      Z = Y - kron 1 (blockDiag1 OB) * Y * (kron 1 (blockDiag1 OB))ᵀ}
  have hW1_le : W1 ≤ WSub hG := by
    rw [Submodule.span_le]
    rintro Z ⟨Y, hY, OB, hOB, rfl⟩
    refine (WSub hG).sub_mem hY ?_
    have h1 : (1 : Matrix (Fin m) (Fin m) ℝ) ∈ orthSet HA := by
      refine ⟨1, HA.one_mem, ?_⟩; rw [blockDiag1_one]; exact LinearMap.toMatrix'_id
    have hg := containsLocalDynamics_kron hLocal h1 hOB
    have hmem := WSub_ad_mem hG (by simp) (hHB.orth OB hOB) hg hY
    rwa [blockDiag1_one] at hmem
  -- Show W1 = WSub hG via orthogonal complement
  have hW1_eq : W1 = WSub hG := by
    by_contra hne
    have hlt : W1 < WSub hG := lt_of_le_of_ne hW1_le hne
    -- Pick nonzero Z ∈ WSub orthogonal to W1
    let B : Matrix (JointIndex m n) (JointIndex m n) ℝ →
        Matrix (JointIndex m n) (JointIndex m n) ℝ → ℝ := fun A C => Matrix.trace (Aᵀ * C)
    have hB_add : ∀ x y z, B (x + y) z = B x z + B y z := fun x y z => by
      simp [B, Matrix.transpose_add, Matrix.add_mul, Matrix.trace_add]
    have hB_smul : ∀ c x y, B (c • x) y = c * B x y := fun c x y => by
      simp [B, Matrix.transpose_smul, Matrix.smul_mul]
    have hB_symm : ∀ x y, B x y = B y x := fun x y => by
      dsimp only [B]; rw [← Matrix.trace_transpose, Matrix.transpose_mul, Matrix.transpose_transpose]
    have hB_pos : ∀ x, x ≠ 0 → 0 < B x x := by
      intro x hx
      have htr : Matrix.trace (xᵀ * x) = ∑ p : JointIndex m n, ∑ q : JointIndex m n, x q p * x q p := by
        simp [Matrix.trace, Matrix.diag, Matrix.mul_apply]
      dsimp only [B]; rw [htr]
      obtain ⟨q0, p0, hqp⟩ : ∃ q0 p0, x q0 p0 ≠ 0 := by
        by_contra hall; push_neg at hall; exact hx (Matrix.ext hall)
      refine Finset.sum_pos' (fun p _ => Finset.sum_nonneg fun q _ => mul_self_nonneg _) ?_
      exact ⟨p0, Finset.mem_univ _, Finset.sum_pos' (fun q _ => mul_self_nonneg _)
        ⟨q0, Finset.mem_univ _, mul_self_pos.mpr hqp⟩⟩
    obtain ⟨r, e, he_mem, he_orth, he_repr⟩ :=
      exists_orthonormal_basis_of_bilinear B hB_add hB_smul hB_symm hB_pos W1
    obtain ⟨U0, hU0_W, hU0_not⟩ : ∃ U0 ∈ WSub hG, U0 ∉ W1 := by
      by_contra hall; push_neg at hall; exact hne (le_antisymm hW1_le hall)
    let proj := ∑ i : Fin r, B (e i) U0 • e i
    have hproj_W1 : proj ∈ W1 := W1.sum_mem fun i _ => W1.smul_mem _ (he_mem i)
    let Z := U0 - proj
    have hZ_W : Z ∈ WSub hG := (WSub hG).sub_mem hU0_W (hW1_le hproj_W1)
    have hZ_ne : Z ≠ 0 := fun h0 => hU0_not (sub_eq_zero.mp h0 ▸ hproj_W1)
    have hZ_orth : ∀ A ∈ W1, B A Z = 0 := by
      intro A hA
      rw [he_repr A hA]
      have hB_sum : ∀ (f : Fin r → Matrix (JointIndex m n) (JointIndex m n) ℝ)
          (z : Matrix (JointIndex m n) (JointIndex m n) ℝ),
          B (∑ i : Fin r, f i) z = ∑ i : Fin r, B (f i) z := fun f z => by
        simp [B, Matrix.transpose_sum, Matrix.sum_mul, Matrix.trace_sum]
      rw [hB_sum]
      refine Finset.sum_eq_zero fun i _ => ?_
      rw [hB_smul]
      have hBiZ : B (e i) Z = 0 := by
        have hsub : B (e i) (U0 - proj) = B (e i) U0 - B (e i) proj := by
          rw [hB_symm, sub_eq_add_neg, hB_add, ← neg_one_smul ℝ proj, hB_smul, hB_symm U0, hB_symm proj]
          ring
        rw [hsub, hB_symm (e i) proj, hB_sum, Finset.sum_eq_single i]
        · rw [hB_smul, hB_symm, he_orth i i, if_pos rfl, mul_one, sub_self]
        · intro j _ hji; rw [hB_smul, he_orth j i, if_neg hji, mul_zero]
        · intro hi; exact absurd (Finset.mem_univ i) hi
      rw [hBiZ, mul_zero]
    -- Show Z is invariant under 1 ⊗ OB for all OB ∈ orthSet HB
    have hZ_inv : ∀ OB ∈ orthSet HB,
        kron 1 (blockDiag1 OB) * Z * (kron 1 (blockDiag1 OB))ᵀ = Z := by
      intro OB hOB
      let g := kron (1 : Matrix (BallIndex m) (BallIndex m) ℝ) (blockDiag1 OB)
      have hgen : Z - g * Z * gᵀ ∈ W1 := Submodule.subset_span ⟨Z, hZ_W, OB, hOB, rfl⟩
      have h0 : B (Z - g * Z * gᵀ) Z = 0 := hZ_orth _ hgen
      have hg_orth : gᵀ * g = 1 := by
        dsimp only [g]
        rw [kron_transpose, kron_mul, Matrix.transpose_one, one_mul, blockDiag1_transpose,
          blockDiag1_mul, hHB.orth OB hOB, blockDiag1_one, kron_one]
      have hnorm_gZ : B (g * Z * gᵀ) (g * Z * gᵀ) = B Z Z := by
        dsimp only [B]
        rw [Matrix.transpose_mul, Matrix.transpose_mul, Matrix.transpose_transpose]
        calc Matrix.trace (g * (Zᵀ * gᵀ) * (g * Z * gᵀ))
          = Matrix.trace (g * Zᵀ * (gᵀ * g) * Z * gᵀ) := by simp only [Matrix.mul_assoc]
          _ = Matrix.trace (g * Zᵀ * Z * gᵀ) := by rw [hg_orth, mul_one]
          _ = Matrix.trace (gᵀ * (g * Zᵀ * Z)) := Matrix.trace_mul_comm _ _
          _ = Matrix.trace ((gᵀ * g) * (Zᵀ * Z)) := by simp only [Matrix.mul_assoc]
          _ = Matrix.trace (Zᵀ * Z) := by rw [hg_orth, one_mul]
      have hdiff_norm : B (Z - g * Z * gᵀ) (Z - g * Z * gᵀ) = 0 := by
        have hsub : B (Z - g * Z * gᵀ) (Z - g * Z * gᵀ) =
            B Z Z - 2 * B (g * Z * gᵀ) Z + B (g * Z * gᵀ) (g * Z * gᵀ) := by
          have h1 : ∀ u v, B (u - v) (u - v) = B u u - 2 * B v u + B v v := fun u v => by
            have hsub1 : ∀ x y z, B (x - y) z = B x z - B y z := fun x y z => by
              rw [sub_eq_add_neg, hB_add, ← neg_one_smul ℝ y, hB_smul]; ring
            rw [hsub1, hB_symm u (u - v), hsub1, hB_symm v (u - v), hsub1, hB_symm u v]; ring
          exact h1 Z (g * Z * gᵀ)
        have h0' : B Z Z - B (g * Z * gᵀ) Z = 0 := by
          have hsub1 : B (Z - g * Z * gᵀ) Z = B Z Z - B (g * Z * gᵀ) Z := by
            rw [sub_eq_add_neg, hB_add, ← neg_one_smul ℝ _, hB_smul]; ring
          linarith
        linarith
      have hzero : Z - g * Z * gᵀ = 0 := by
        by_contra hne0
        linarith [hB_pos _ hne0]
      exact (sub_eq_zero.mp hzero).symm
    -- Hence getU Z = 0, contradicting Z ≠ 0!
    have hUZ : getU Z = 0 := by
      apply LinearMap.ext; intro y
      by_cases hy : y = 0
      · subst hy; simp
      · let r := Real.sqrt (dotProduct y y)
        have hr_pos : 0 < r := Real.sqrt_pos.mpr (dotProduct_self_pos_of_ne_zero hy)
        have hr_sq : r * r = dotProduct y y := Real.mul_self_sqrt (dotProduct_self_pos_of_ne_zero hy).le
        let u := r⁻¹ • y
        have hu : dotProduct u u = 1 := by
          simp only [u, smul_dotProduct, dotProduct_smul, smul_eq_mul]
          rw [← hr_sq]; field_simp [hr_pos.ne']
        obtain ⟨OB, hOB, hOBu⟩ := hHB.transitive u (-u) hu (by simpa using hu)
        have hinv := hZ_inv OBᵀ (hHB.inv_mem OB hOB)
        have hUeq := (conj_kron_getS_getT_getU_getV 1 OBᵀ Z).2.2.1 u
        simp only [blockDiag1_one, Matrix.transpose_one, Matrix.transpose_transpose,
          one_mul, mul_one] at hUeq
        rw [hinv, hOBu, map_neg] at hUeq
        have hUu : getU Z u = 0 := by
          ext i i'
          have h := congrFun (congrFun hUeq i) i'
          simp only [Matrix.neg_apply, Matrix.zero_apply] at h ⊢
          linarith
        have h1 : getU Z y = r • getU Z u := by
          rw [← map_smul]; congr 1; ext j; simp [u]; field_simp [hr_pos.ne']
        rw [h1, hUu, smul_zero, LinearMap.zero_apply]
    exact hZ_ne (WSub_getU_inj hG hZ_W hUZ)
  -- Since X ∈ WSub = W1 and getS vanishes on every generator of W1, getS X = 0!
  rw [← hW1_eq] at hX
  refine Submodule.span_induction ?_ (by ext i i'; simp [getS])
    (fun A B _ _ hA hB => by
      ext i i'
      have h1 := congrFun (congrFun hA i) i'
      have h2 := congrFun (congrFun hB i) i'
      simp only [getS, Matrix.of_apply, Matrix.add_apply, Matrix.zero_apply] at h1 h2 ⊢
      linarith)
    (fun c A _ hA => by
      ext i i'
      have h1 := congrFun (congrFun hA i) i'
      simp only [getS, Matrix.of_apply, Matrix.smul_apply, smul_eq_mul, Matrix.zero_apply] at h1 ⊢
      rw [h1, mul_zero]) hX
  rintro Z ⟨Y, _, OB, _, rfl⟩
  have hS := (conj_kron_getS_getT_getU_getV (1 : Matrix (Fin m) (Fin m) ℝ) OB Y).1
  simp only [blockDiag1_one, Matrix.transpose_one, one_mul, mul_one] at hS
  ext i i'
  have h1 := congrFun (congrFun hS i) i'
  simp only [getS, Matrix.sub_apply, Matrix.of_apply, Matrix.zero_apply] at h1 ⊢
  linarith

lemma WSub_getT_eq_zero {m n : ℕ} (hm : 2 ≤ m) (hn : 2 ≤ n)
    {HA : Subgroup (Reversible (BallIndex m))} {HB : Subgroup (Reversible (BallIndex n))}
    (hA : BallDynamics m HA)
    {G : Subgroup (Reversible (JointIndex m n))}
    {states : Set (JointIndex m n → ℝ)}
    (hG : IsClosedMatGroup (matrices G)) (hLocal : ContainsLocalDynamics HA HB G)
    (hStates : AdmissibleComposite G states)
    {X : Matrix (JointIndex m n) (JointIndex m n) ℝ} (hX : X ∈ WSub hG) :
    getT X = 0 := by
  have hHA := orthSet_isTransitiveOrthGroup hA
  let W1 : Submodule ℝ (Matrix (JointIndex m n) (JointIndex m n) ℝ) :=
    Submodule.span ℝ {Z | ∃ Y ∈ WSub hG, ∃ OA ∈ orthSet HA,
      Z = Y - kron (blockDiag1 OA) 1 * Y * (kron (blockDiag1 OA) 1)ᵀ}
  have hW1_le : W1 ≤ WSub hG := by
    rw [Submodule.span_le]
    rintro Z ⟨Y, hY, OA, hOA, rfl⟩
    refine (WSub hG).sub_mem hY ?_
    have h1 : (1 : Matrix (Fin n) (Fin n) ℝ) ∈ orthSet HB := by
      refine ⟨1, HB.one_mem, ?_⟩; rw [blockDiag1_one]; exact LinearMap.toMatrix'_id
    have hg := containsLocalDynamics_kron hLocal hOA h1
    have hmem := WSub_ad_mem hG (hHA.orth OA hOA) (by simp) hg hY
    rwa [blockDiag1_one] at hmem
  have hW1_eq : W1 = WSub hG := by
    by_contra hne
    let B : Matrix (JointIndex m n) (JointIndex m n) ℝ →
        Matrix (JointIndex m n) (JointIndex m n) ℝ → ℝ := fun A C => Matrix.trace (Aᵀ * C)
    have hB_add : ∀ x y z, B (x + y) z = B x z + B y z := fun x y z => by
      simp [B, Matrix.transpose_add, Matrix.add_mul, Matrix.trace_add]
    have hB_smul : ∀ c x y, B (c • x) y = c * B x y := fun c x y => by
      simp [B, Matrix.transpose_smul, Matrix.smul_mul]
    have hB_symm : ∀ x y, B x y = B y x := fun x y => by
      dsimp only [B]; rw [← Matrix.trace_transpose, Matrix.transpose_mul, Matrix.transpose_transpose]
    have hB_pos : ∀ x, x ≠ 0 → 0 < B x x := by
      intro x hx
      have htr : Matrix.trace (xᵀ * x) = ∑ p : JointIndex m n, ∑ q : JointIndex m n, x q p * x q p := by
        simp [Matrix.trace, Matrix.diag, Matrix.mul_apply]
      dsimp only [B]; rw [htr]
      obtain ⟨q0, p0, hqp⟩ : ∃ q0 p0, x q0 p0 ≠ 0 := by
        by_contra hall; push_neg at hall; exact hx (Matrix.ext hall)
      refine Finset.sum_pos' (fun p _ => Finset.sum_nonneg fun q _ => mul_self_nonneg _) ?_
      exact ⟨p0, Finset.mem_univ _, Finset.sum_pos' (fun q _ => mul_self_nonneg _)
        ⟨q0, Finset.mem_univ _, mul_self_pos.mpr hqp⟩⟩
    obtain ⟨r, e, he_mem, he_orth, he_repr⟩ :=
      exists_orthonormal_basis_of_bilinear B hB_add hB_smul hB_symm hB_pos W1
    obtain ⟨U0, hU0_W, hU0_not⟩ : ∃ U0 ∈ WSub hG, U0 ∉ W1 := by
      by_contra hall; push_neg at hall; exact hne (le_antisymm hW1_le hall)
    let proj := ∑ i : Fin r, B (e i) U0 • e i
    have hproj_W1 : proj ∈ W1 := W1.sum_mem fun i _ => W1.smul_mem _ (he_mem i)
    let Z := U0 - proj
    have hZ_W : Z ∈ WSub hG := (WSub hG).sub_mem hU0_W (hW1_le hproj_W1)
    have hZ_ne : Z ≠ 0 := fun h0 => hU0_not (sub_eq_zero.mp h0 ▸ hproj_W1)
    have hZ_orth : ∀ A ∈ W1, B A Z = 0 := by
      intro A hA
      rw [he_repr A hA]
      have hB_sum : ∀ (f : Fin r → Matrix (JointIndex m n) (JointIndex m n) ℝ)
          (z : Matrix (JointIndex m n) (JointIndex m n) ℝ),
          B (∑ i : Fin r, f i) z = ∑ i : Fin r, B (f i) z := fun f z => by
        simp [B, Matrix.transpose_sum, Matrix.sum_mul, Matrix.trace_sum]
      rw [hB_sum]
      refine Finset.sum_eq_zero fun i _ => ?_
      rw [hB_smul]
      have hBiZ : B (e i) Z = 0 := by
        have hsub : B (e i) (U0 - proj) = B (e i) U0 - B (e i) proj := by
          rw [hB_symm, sub_eq_add_neg, hB_add, ← neg_one_smul ℝ proj, hB_smul, hB_symm U0, hB_symm proj]
          ring
        rw [hsub, hB_symm (e i) proj, hB_sum, Finset.sum_eq_single i]
        · rw [hB_smul, hB_symm, he_orth i i, if_pos rfl, mul_one, sub_self]
        · intro j _ hji; rw [hB_smul, he_orth j i, if_neg hji, mul_zero]
        · intro hi; exact absurd (Finset.mem_univ i) hi
      rw [hBiZ, mul_zero]
    have hZ_inv : ∀ OA ∈ orthSet HA,
        kron (blockDiag1 OA) 1 * Z * (kron (blockDiag1 OA) 1)ᵀ = Z := by
      intro OA hOA
      let g := kron (blockDiag1 OA) (1 : Matrix (BallIndex n) (BallIndex n) ℝ)
      have hgen : Z - g * Z * gᵀ ∈ W1 := Submodule.subset_span ⟨Z, hZ_W, OA, hOA, rfl⟩
      have h0 : B (Z - g * Z * gᵀ) Z = 0 := hZ_orth _ hgen
      have hg_orth : gᵀ * g = 1 := by
        dsimp only [g]
        rw [kron_transpose, kron_mul, Matrix.transpose_one, one_mul, blockDiag1_transpose,
          blockDiag1_mul, hHA.orth OA hOA, blockDiag1_one, kron_one]
      have hnorm_gZ : B (g * Z * gᵀ) (g * Z * gᵀ) = B Z Z := by
        dsimp only [B]
        rw [Matrix.transpose_mul, Matrix.transpose_mul, Matrix.transpose_transpose]
        calc Matrix.trace (g * (Zᵀ * gᵀ) * (g * Z * gᵀ))
          = Matrix.trace (g * Zᵀ * (gᵀ * g) * Z * gᵀ) := by simp only [Matrix.mul_assoc]
          _ = Matrix.trace (g * Zᵀ * Z * gᵀ) := by rw [hg_orth, mul_one]
          _ = Matrix.trace (gᵀ * (g * Zᵀ * Z)) := Matrix.trace_mul_comm _ _
          _ = Matrix.trace ((gᵀ * g) * (Zᵀ * Z)) := by simp only [Matrix.mul_assoc]
          _ = Matrix.trace (Zᵀ * Z) := by rw [hg_orth, one_mul]
      have hdiff_norm : B (Z - g * Z * gᵀ) (Z - g * Z * gᵀ) = 0 := by
        have hsub : B (Z - g * Z * gᵀ) (Z - g * Z * gᵀ) =
            B Z Z - 2 * B (g * Z * gᵀ) Z + B (g * Z * gᵀ) (g * Z * gᵀ) := by
          have h1 : ∀ u v, B (u - v) (u - v) = B u u - 2 * B v u + B v v := fun u v => by
            have hsub1 : ∀ x y z, B (x - y) z = B x z - B y z := fun x y z => by
              rw [sub_eq_add_neg, hB_add, ← neg_one_smul ℝ y, hB_smul]; ring
            rw [hsub1, hB_symm u (u - v), hsub1, hB_symm v (u - v), hsub1, hB_symm u v]; ring
          exact h1 Z (g * Z * gᵀ)
        have h0' : B Z Z - B (g * Z * gᵀ) Z = 0 := by
          have hsub1 : B (Z - g * Z * gᵀ) Z = B Z Z - B (g * Z * gᵀ) Z := by
            rw [sub_eq_add_neg, hB_add, ← neg_one_smul ℝ _, hB_smul]; ring
          linarith
        linarith
      have hzero : Z - g * Z * gᵀ = 0 := by
        by_contra hne0
        linarith [hB_pos _ hne0]
      exact (sub_eq_zero.mp hzero).symm
    have hVZ : getV Z = 0 := by
      apply LinearMap.ext; intro x
      by_cases hx : x = 0
      · subst hx; simp
      · let r := Real.sqrt (dotProduct x x)
        have hr_pos : 0 < r := Real.sqrt_pos.mpr (dotProduct_self_pos_of_ne_zero hx)
        have hr_sq : r * r = dotProduct x x := Real.mul_self_sqrt (dotProduct_self_pos_of_ne_zero hx).le
        let u := r⁻¹ • x
        have hu : dotProduct u u = 1 := by
          simp only [u, smul_dotProduct, dotProduct_smul, smul_eq_mul]
          rw [← hr_sq]; field_simp [hr_pos.ne']
        obtain ⟨OA, hOA, hOAu⟩ := hHA.transitive u (-u) hu (by simpa using hu)
        have hinv := hZ_inv OAᵀ (hHA.inv_mem OA hOA)
        have hVeq := (conj_kron_getS_getT_getU_getV OAᵀ 1 Z).2.2.2 u
        simp only [blockDiag1_one, Matrix.transpose_one, Matrix.transpose_transpose,
          one_mul, mul_one] at hVeq
        rw [hinv, hOAu, map_neg] at hVeq
        have hVu : getV Z u = 0 := by
          ext j j'
          have h := congrFun (congrFun hVeq j) j'
          simp only [Matrix.neg_apply, Matrix.zero_apply] at h ⊢
          linarith
        have h1 : getV Z x = r • getV Z u := by
          rw [← map_smul]; congr 1; ext i; simp [u]; field_simp [hr_pos.ne']
        rw [h1, hVu, smul_zero, LinearMap.zero_apply]
    exact hZ_ne (WSub_getV_inj hn hG hStates hZ_W hVZ)
  rw [← hW1_eq] at hX
  refine Submodule.span_induction ?_ (by ext j j'; simp [getT])
    (fun A B _ _ hA hB => by
      ext j j'
      have h1 := congrFun (congrFun hA j) j'
      have h2 := congrFun (congrFun hB j) j'
      simp only [getT, Matrix.of_apply, Matrix.add_apply, Matrix.zero_apply] at h1 h2 ⊢
      linarith)
    (fun c A _ hA => by
      ext j j'
      have h1 := congrFun (congrFun hA j) j'
      simp only [getT, Matrix.of_apply, Matrix.smul_apply, smul_eq_mul, Matrix.zero_apply] at h1 ⊢
      rw [h1, mul_zero]) hX
  rintro Z ⟨Y, _, OA, _, rfl⟩
  have hT := (conj_kron_getS_getT_getU_getV OA (1 : Matrix (Fin n) (Fin n) ℝ) Y).2.1
  simp only [blockDiag1_one, Matrix.transpose_one, one_mul, mul_one] at hT
  ext j j'
  have h1 := congrFun (congrFun hT j) j'
  simp only [getT, Matrix.sub_apply, Matrix.of_apply, Matrix.zero_apply] at h1 ⊢
  linarith

/-- On `WSub`, `getC X = 0` via the Haar-averaged G-invariant positive definite metric `P_G`. -/
lemma WSub_getC_eq_zero {m n : ℕ} (hm : 2 ≤ m) (hn : 2 ≤ n)
    {HA : Subgroup (Reversible (BallIndex m))} {HB : Subgroup (Reversible (BallIndex n))}
    (hA : BallDynamics m HA) (hB : BallDynamics n HB)
    {G : Subgroup (Reversible (JointIndex m n))}
    {states : Set (JointIndex m n → ℝ)}
    (hGCompact : IsCompact (matrices G))
    (hLocal : ContainsLocalDynamics HA HB G)
    (hStates : AdmissibleComposite G states)
    {X : Matrix (JointIndex m n) (JointIndex m n) ℝ}
    (hX : X ∈ WSub (matrices_isClosedMatGroup hGCompact)) :
    getC X = 0 := by
  have hG := matrices_isClosedMatGroup hGCompact
  have hHA := orthSet_isTransitiveOrthGroup hA
  have hHB := orthSet_isTransitiveOrthGroup hB
  have hR := lieAlg_tangentRels hStates hX.1
  have hSX : getS X = 0 := WSub_getS_eq_zero hn hB hG hLocal hX
  have hTX : getT X = 0 := WSub_getT_eq_zero hm hn hA hG hLocal hStates hX
  -- Obtain G-invariant positive definite symmetric matrix P
  obtain ⟨P, hPsym, hPpos, hPinv⟩ := exists_invariant_posdef_matrix hG hGCompact
  -- Differentiate exp(t•X)ᵀ * P * exp(t•X) = P at t = 0 to get Xᵀ * P + P * X = 0
  have hXP : Xᵀ * P + P * X = 0 := by
    set_option backward.isDefEq.respectTransparency false in
    open scoped Matrix.Norms.Frobenius in
    have hconst : ∀ t : ℝ, (NormedSpace.exp (t • X))ᵀ * P * NormedSpace.exp (t • X) = P :=
      fun t => hPinv _ (hX.1 t)
    let trL : Matrix (JointIndex m n) (JointIndex m n) ℝ →L[ℝ]
        Matrix (JointIndex m n) (JointIndex m n) ℝ :=
      ({ toFun := Matrix.transpose
         map_add' := Matrix.transpose_add
         map_smul' := Matrix.transpose_smul } :
        Matrix (JointIndex m n) (JointIndex m n) ℝ →ₗ[ℝ]
          Matrix (JointIndex m n) (JointIndex m n) ℝ).toContinuousLinearMap
    have h1 : HasDerivAt (fun t : ℝ => (NormedSpace.exp (t • X))ᵀ) Xᵀ 0 :=
      trL.hasFDerivAt.comp_hasDerivAt 0 (hasDerivAt_exp_smul_zero X)
    have h2 : HasDerivAt (fun t : ℝ => NormedSpace.exp (t • X)) X 0 := hasDerivAt_exp_smul_zero X
    have hleft : HasDerivAt (fun t : ℝ => (NormedSpace.exp (t • X))ᵀ * P) (Xᵀ * P) 0 :=
      h1.mul_const P
    have hprod := hleft.mul h2
    have hderiv0 : HasDerivAt (fun t : ℝ => (NormedSpace.exp (t • X))ᵀ * P * NormedSpace.exp (t • X)) 0 0 := by
      simpa [hconst] using hasDerivAt_const (0 : ℝ) P
    have heq := hprod.unique hderiv0
    simpa [zero_smul, NormedSpace.exp_zero, Matrix.transpose_one, one_mul, mul_one] using heq
  -- Helper: any vector in ℝ^d fixed by a sphere-transitive orthogonal group is 0
  have hfixed_zero : ∀ {d : ℕ} (H : Set (Matrix (Fin d) (Fin d) ℝ)),
      IsTransitiveOrthGroup d H → ∀ v : Fin d → ℝ, (∀ O ∈ H, O *ᵥ v = v) → v = 0 := by
    intro d H hH v hfix
    by_contra hv
    let r := Real.sqrt (dotProduct v v)
    have hr_pos : 0 < r := Real.sqrt_pos.mpr (dotProduct_self_pos_of_ne_zero hv)
    have hr_sq : r * r = dotProduct v v := Real.mul_self_sqrt (dotProduct_self_pos_of_ne_zero hv).le
    let u := r⁻¹ • v
    have hu : dotProduct u u = 1 := by
      simp only [u, smul_dotProduct, dotProduct_smul, smul_eq_mul]
      rw [← hr_sq]; field_simp [hr_pos.ne']
    obtain ⟨O, hO, hOu⟩ := hH.transitive u (-u) hu (by simpa using hu)
    have hOv : O *ᵥ v = -v := by
      have : r • (O *ᵥ u) = r • (-u) := congrArg (r • ·) hOu
      rw [← Matrix.mulVec_smul] at this
      have hru : r • u = v := by ext i; simp [u]; field_simp [hr_pos.ne']
      rw [hru, smul_neg, hru] at this
      exact this
    have h2v : v = -v := (hfix O hO).symm.trans hOv
    apply hv; ext i
    have hi := congrFun h2v i
    simp only [Pi.neg_apply, Pi.zero_apply] at hi ⊢
    linarith
  -- P commutes with kron (blockDiag1 OA) (blockDiag1 OB)
  have hPcomm : ∀ OA ∈ orthSet HA, ∀ OB ∈ orthSet HB,
      kron (blockDiag1 OA) (blockDiag1 OB) * P = P * kron (blockDiag1 OA) (blockDiag1 OB) := by
    intro OA hOA OB hOB
    let g := kron (blockDiag1 OA) (blockDiag1 OB)
    have hg : g ∈ matrices G := containsLocalDynamics_kron hLocal hOA hOB
    have hinv := hPinv g hg
    have hg_orth : g * gᵀ = 1 := by
      apply mul_eq_one_comm.mp
      dsimp only [g]
      rw [kron_transpose, kron_mul, blockDiag1_transpose, blockDiag1_transpose,
        blockDiag1_mul, blockDiag1_mul, hHA.orth OA hOA, hHB.orth OB hOB,
        blockDiag1_one, blockDiag1_one, kron_one]
    calc g * P = g * (gᵀ * P * g) := by rw [hinv]
      _ = (g * gᵀ) * P * g := by simp [Matrix.mul_assoc]
      _ = P * g := by rw [hg_orth, one_mul]
  -- Show off-diagonal blocks of P involving (some i, some j) vanish!
  have hP_AB_00 : ∀ i j, P (some i, some j) (none, none) = 0 := by
    intro i j
    let v : Fin m → ℝ := fun i' => P (some i', some j) (none, none)
    have hfix : ∀ OA ∈ orthSet HA, OA *ᵥ v = v := by
      intro OA hOA
      have hc := hPcomm OA hOA 1 hHB.one_mem
      ext i'
      have h1 := congrFun (congrFun hc (some i', some j)) (none, none)
      simp only [Matrix.mul_apply, Fintype.sum_prod_type, Fintype.sum_option, kron, blockDiag1,
        Matrix.of_apply, Matrix.one_apply, zero_mul, mul_zero, one_mul, mul_one, zero_add, add_zero,
        Finset.sum_const_zero] at h1
      simpa [Matrix.mulVec, dotProduct, v] using h1
    exact congrFun (hfixed_zero _ hHA v hfix) i
  have hP_AB_A : ∀ i j i', P (some i, some j) (some i', none) = 0 := by
    intro i j i'
    let v : Fin n → ℝ := fun j' => P (some i, some j') (some i', none)
    have hfix : ∀ OB ∈ orthSet HB, OB *ᵥ v = v := by
      intro OB hOB
      have hc := hPcomm 1 hHA.one_mem OB hOB
      ext j'
      have h1 := congrFun (congrFun hc (some i, some j')) (some i', none)
      simp only [Matrix.mul_apply, Fintype.sum_prod_type, Fintype.sum_option, kron, blockDiag1,
        Matrix.of_apply, Matrix.one_apply, zero_mul, mul_zero, one_mul, mul_one, zero_add, add_zero,
        Finset.sum_const_zero, ite_mul, Finset.sum_ite_eq, Finset.mem_univ, ↓reduceIte] at h1
      simpa [Matrix.mulVec, dotProduct, v] using h1
    exact congrFun (hfixed_zero _ hHB v hfix) j
  have hP_AB_B : ∀ i j j', P (some i, some j) (none, some j') = 0 := by
    intro i j j'
    let v : Fin m → ℝ := fun i' => P (some i', some j) (none, some j')
    have hfix : ∀ OA ∈ orthSet HA, OA *ᵥ v = v := by
      intro OA hOA
      have hc := hPcomm OA hOA 1 hHB.one_mem
      ext i'
      have h1 := congrFun (congrFun hc (some i', some j)) (none, some j')
      simp only [Matrix.mul_apply, Fintype.sum_prod_type, Fintype.sum_option, kron, blockDiag1,
        Matrix.of_apply, Matrix.one_apply, zero_mul, mul_zero, one_mul, mul_one, zero_add, add_zero,
        Finset.sum_const_zero, mul_ite, Finset.sum_ite_eq, Finset.mem_univ, ↓reduceIte] at h1
      simpa [Matrix.mulVec, dotProduct, v] using h1
    exact congrFun (hfixed_zero _ hHA v hfix) i
  -- Restrict to the (A ⊗ B) block: Q * C + C * Q = 0!
  let Q : Matrix (Fin m × Fin n) (Fin m × Fin n) ℝ :=
    Matrix.of fun p q => P (some p.1, some p.2) (some q.1, some q.2)
  let C := getC X
  have hCQ : C * Q + Q * C = 0 := by
    ext ⟨i, j⟩ ⟨i', j'⟩
    have h1 := congrFun (congrFun hXP (some i, some j)) (some i', some j')
    simp only [Matrix.add_apply, Matrix.mul_apply, Matrix.transpose_apply, Matrix.zero_apply,
      Fintype.sum_prod_type, Fintype.sum_option] at h1
    -- All terms with α = none or β = none vanish because P's off-diagonal blocks are 0!
    have hP00' : ∀ a b, P (none, none) (some a, some b) = 0 := fun a b => by
      rw [← hPsym]; exact hP_AB_00 a b
    have hPA' : ∀ a b c, P (some a, none) (some b, some c) = 0 := fun a b c => by
      rw [← hPsym]; exact hP_AB_A b c a
    have hPB' : ∀ a b c, P (none, some a) (some b, some c) = 0 := fun a b c => by
      rw [← hPsym]; exact hP_AB_B b c a
    have hX_AB : ∀ a b c d, X (some a, some b) (some c, some d) = C (a, b) (c, d) := fun a b c d => by
      rw [hR.entry_AB_AB, hSX, hTX]; simp [C]
    simp only [hP00', hPA', hPB', hP_AB_00, hP_AB_A, hP_AB_B, zero_mul, mul_zero,
      Finset.sum_const_zero, zero_add, add_zero] at h1
    simp_rw [hX_AB] at h1
    have hC_sym : ∀ p q, C p q = C q p := fun p q => by
      have := congrFun (congrFun hR.getC_symm q) p
      simpa [C] using this
    simp only [Matrix.add_apply, Matrix.mul_apply, Fintype.sum_prod_type, Q, Matrix.of_apply,
      Matrix.zero_apply]
    convert h1 using 2
    refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun b _ => ?_
    rw [hC_sym (i, j) (a, b)]
  -- One-line trace kill: trace(Cᵀ * Q * C) = 0 and Q is positive definite ⇒ C = 0!
  have hCQ_eq : C * Q = -(Q * C) := eq_neg_of_add_eq_zero_left hCQ
  have htr0 : Matrix.trace (Cᵀ * Q * C) = 0 := by
    have h1 : Matrix.trace (C * Q * C) = Matrix.trace (Q * (C * C)) := by
      rw [Matrix.mul_assoc, Matrix.trace_mul_comm, Matrix.mul_assoc]
    have h2 : Matrix.trace (C * Q * C) = -Matrix.trace (Q * (C * C)) := by
      rw [hCQ_eq, Matrix.neg_mul, Matrix.trace_neg, Matrix.mul_assoc]
    rw [hR.getC_symm]
    linarith
  have hQ_pos : ∀ w : Fin m × Fin n → ℝ, w ≠ 0 → 0 < dotProduct w (Q *ᵥ w) := by
    intro w hw
    let v : JointIndex m n → ℝ
      | (some i, some j) => w (i, j)
      | _ => 0
    have hv : v ≠ 0 := by
      intro h0; apply hw; ext ⟨i, j⟩
      exact congrFun h0 (some i, some j)
    have hp := hPpos v hv
    convert hp using 1
    simp only [dotProduct, Matrix.mulVec, Fintype.sum_prod_type, Fintype.sum_option, v, Q,
      Matrix.of_apply, zero_mul, mul_zero, Finset.sum_const_zero, zero_add]
  have htr_sum : Matrix.trace (Cᵀ * Q * C) =
      ∑ p : Fin m × Fin n, dotProduct (C *ᵥ Pi.single p 1) (Q *ᵥ (C *ᵥ Pi.single p 1)) := by
    simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, Matrix.transpose_apply,
      dotProduct, Matrix.mulVec, Pi.single_apply, mul_ite, mul_one, mul_zero,
      Finset.sum_ite_eq', Finset.mem_univ, ↓reduceIte]
    refine Finset.sum_congr rfl fun p _ => ?_
    simp_rw [Finset.sum_mul, Finset.mul_sum]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun q _ => Finset.sum_congr rfl fun r _ => by ring
  rw [htr_sum] at htr0
  have hnonneg : ∀ p ∈ (Finset.univ : Finset (Fin m × Fin n)),
      0 ≤ dotProduct (C *ᵥ Pi.single p 1) (Q *ᵥ (C *ᵥ Pi.single p 1)) := by
    intro p _
    by_cases h0 : C *ᵥ Pi.single p 1 = 0
    · rw [h0]; simp
    · exact (hQ_pos _ h0).le
  have hcols : ∀ p : Fin m × Fin n, C *ᵥ Pi.single p 1 = 0 := by
    intro p
    have hp0 := (Finset.sum_eq_zero_iff_of_nonneg hnonneg).mp htr0 p (Finset.mem_univ p)
    by_contra hne
    linarith [hQ_pos _ hne]
  ext p q
  have h := congrFun (hcols q) p
  simpa [Matrix.mulVec_single] using h

end PC007068Core

end

section
open scoped BigOperators Matrix
open PC007068 PC007068Lie PC007068Comm PC007068Core

namespace PC007068Kill

/-! ## Section 7: Equivariant Bilinear Map and Bracket Generation -/

section BracketFormulas

lemma WSub_entry_AB_AB_eq_zero {m n : ℕ}
    {X : Matrix (JointIndex m n) (JointIndex m n) ℝ}
    (hR : TangentRels X) (hS : getS X = 0) (hT : getT X = 0) (hC : getC X = 0)
    (i i' : Fin m) (j j' : Fin n) :
    X (some i, some j) (some i', some j') = 0 := by
  rw [hR.entry_AB_AB, hS, hT, hC]
  simp

lemma getU_single_eq {m n : ℕ} (X : Matrix (JointIndex m n) (JointIndex m n) ℝ)
    (j : Fin n) (i i' : Fin m) :
    getU X (Pi.single j 1) i i' = X (some i, none) (some i', some j) := by
  simp [getU, Pi.single_apply]

lemma getV_single_eq {m n : ℕ} (X : Matrix (JointIndex m n) (JointIndex m n) ℝ)
    (i : Fin m) (j j' : Fin n) :
    getV X (Pi.single i 1) j j' = X (none, some j) (some i, some j') := by
  simp [getV, Pi.single_apply]

lemma WSub_mul_getU_eq_zero {m n : ℕ}
    {X Y : Matrix (JointIndex m n) (JointIndex m n) ℝ}
    (hRX : TangentRels X) (hSX : getS X = 0)
    (hRY : TangentRels Y) (hSY : getS Y = 0) (hTY : getT Y = 0) (hCY : getC Y = 0) :
    getU (X * Y) = 0 := by
  apply LinearMap.ext; intro y; ext i i'
  simp only [getU, LinearMap.coe_mk, AddHom.coe_mk, Matrix.of_apply, LinearMap.zero_apply,
    Matrix.zero_apply]
  refine Finset.sum_eq_zero fun j _ => ?_
  have hXY : (X * Y) (some i, none) (some i', some j) = 0 := by
    simp only [Matrix.mul_apply, Fintype.sum_prod_type, Fintype.sum_option]
    rw [hRX.col_unit (some i) none, zero_mul, zero_add]
    have h1 : ∑ k : Fin n, X (some i, none) (none, some k) * Y (none, some k) (some i', some j) = 0 :=
      Finset.sum_eq_zero fun k _ => by rw [hRX.entry_A_B i k, zero_mul]
    rw [h1, zero_add]
    refine Finset.sum_eq_zero fun p _ => ?_
    have hS0 : X (some i, none) (some p, none) = 0 := by
      have := congrFun (congrFun hSX i) p; simpa [getS] using this
    rw [hS0, zero_mul, zero_add]
    exact Finset.sum_eq_zero fun q _ => by
      rw [WSub_entry_AB_AB_eq_zero hRY hSY hTY hCY p i' q j, mul_zero]
  rw [hXY, mul_zero]

lemma WSub_bracket_getU_eq_zero {m n : ℕ}
    {X Y : Matrix (JointIndex m n) (JointIndex m n) ℝ}
    (hRX : TangentRels X) (hSX : getS X = 0) (hTX : getT X = 0) (hCX : getC X = 0)
    (hRY : TangentRels Y) (hSY : getS Y = 0) (hTY : getT Y = 0) (hCY : getC Y = 0) :
    getU (X * Y - Y * X) = 0 := by
  have h1 := WSub_mul_getU_eq_zero hRX hSX hRY hSY hTY hCY
  have h2 := WSub_mul_getU_eq_zero hRY hSY hRX hSX hTX hCX
  apply LinearMap.ext; intro y; ext i i'
  have e1 := congrFun (congrFun (congrArg (fun f => f y) h1) i) i'
  have e2 := congrFun (congrFun (congrArg (fun f => f y) h2) i) i'
  simp only [getU, LinearMap.coe_mk, AddHom.coe_mk, Matrix.of_apply, LinearMap.zero_apply,
    Matrix.zero_apply, Matrix.sub_apply, mul_sub, Finset.sum_sub_distrib] at e1 e2 ⊢
  linarith

lemma WSub_mul_getS {m n : ℕ}
    {X Y : Matrix (JointIndex m n) (JointIndex m n) ℝ}
    (hRX : TangentRels X) (hSX : getS X = 0) (hRY : TangentRels Y) :
    getS (X * Y) = ∑ q : Fin n, getU X (Pi.single q 1) * getU Y (Pi.single q 1) := by
  ext i i'
  simp only [getS, Matrix.of_apply, Matrix.mul_apply, Fintype.sum_prod_type, Fintype.sum_option,
    Matrix.sum_apply, getU_single_eq]
  rw [hRX.col_unit (some i) none, zero_mul, zero_add]
  have h1 : ∑ q : Fin n, X (some i, none) (none, some q) * Y (none, some q) (some i', none) = 0 :=
    Finset.sum_eq_zero fun q _ => by rw [hRX.entry_A_B i q, zero_mul]
  rw [h1, zero_add]
  have h2 : ∑ p : Fin m, (X (some i, none) (some p, none) * Y (some p, none) (some i', none) +
      ∑ q : Fin n, X (some i, none) (some p, some q) * Y (some p, some q) (some i', none)) =
      ∑ p : Fin m, ∑ q : Fin n, X (some i, none) (some p, some q) * Y (some p, none) (some i', some q) := by
    refine Finset.sum_congr rfl fun p _ => ?_
    have hS0 : X (some i, none) (some p, none) = 0 := by
      have := congrFun (congrFun hSX i) p; simpa [getS] using this
    rw [hS0, zero_mul, zero_add]
    exact Finset.sum_congr rfl fun q _ => by rw [hRY.entry_AB_A p i' q]
  rw [h2, Finset.sum_comm]

lemma WSub_bracket_getS {m n : ℕ}
    {X Y : Matrix (JointIndex m n) (JointIndex m n) ℝ}
    (hRX : TangentRels X) (hSX : getS X = 0) (hRY : TangentRels Y) (hSY : getS Y = 0) :
    getS (X * Y - Y * X) =
      ∑ q : Fin n, (getU X (Pi.single q 1) * getU Y (Pi.single q 1) -
        getU Y (Pi.single q 1) * getU X (Pi.single q 1)) := by
  have h1 := WSub_mul_getS hRX hSX hRY
  have h2 := WSub_mul_getS hRY hSY hRX
  ext i i'
  have e1 := congrFun (congrFun h1 i) i'
  have e2 := congrFun (congrFun h2 i) i'
  simp only [getS, Matrix.of_apply, Matrix.sub_apply, Matrix.sum_apply, Finset.sum_sub_distrib] at e1 e2 ⊢
  linarith

lemma WSub_mul_getT {m n : ℕ}
    {X Y : Matrix (JointIndex m n) (JointIndex m n) ℝ}
    (hRX : TangentRels X) (hTX : getT X = 0) (hRY : TangentRels Y) :
    getT (X * Y) = ∑ p : Fin m, getV X (Pi.single p 1) * getV Y (Pi.single p 1) := by
  ext j j'
  simp only [getT, Matrix.of_apply, Matrix.mul_apply, Fintype.sum_prod_type, Fintype.sum_option,
    Matrix.sum_apply, getV_single_eq]
  rw [hRX.col_unit none (some j), zero_mul, zero_add]
  have h1 : ∑ q : Fin n, X (none, some j) (none, some q) * Y (none, some q) (none, some j') = 0 :=
    Finset.sum_eq_zero fun q _ => by
      have hT0 : X (none, some j) (none, some q) = 0 := by
        have := congrFun (congrFun hTX j) q; simpa [getT] using this
      rw [hT0, zero_mul]
  rw [h1, zero_add]
  refine Finset.sum_congr rfl fun p _ => ?_
  rw [hRX.entry_B_A j p, zero_mul, zero_add]
  exact Finset.sum_congr rfl fun q _ => by rw [hRY.entry_AB_B p q j']

lemma WSub_bracket_getT {m n : ℕ}
    {X Y : Matrix (JointIndex m n) (JointIndex m n) ℝ}
    (hRX : TangentRels X) (hTX : getT X = 0) (hRY : TangentRels Y) (hTY : getT Y = 0) :
    getT (X * Y - Y * X) =
      ∑ p : Fin m, (getV X (Pi.single p 1) * getV Y (Pi.single p 1) -
        getV Y (Pi.single p 1) * getV X (Pi.single p 1)) := by
  have h1 := WSub_mul_getT hRX hTX hRY
  have h2 := WSub_mul_getT hRY hTY hRX
  ext j j'
  have e1 := congrFun (congrFun h1 j) j'
  have e2 := congrFun (congrFun h2 j) j'
  simp only [getT, Matrix.of_apply, Matrix.sub_apply, Matrix.sum_apply, Finset.sum_sub_distrib] at e1 e2 ⊢
  linarith

lemma WSub_mul_AB_AB {m n : ℕ}
    {X Y : Matrix (JointIndex m n) (JointIndex m n) ℝ}
    (hRX : TangentRels X) (hSX : getS X = 0) (hTX : getT X = 0) (hCX : getC X = 0)
    (hRY : TangentRels Y)
    (i i' : Fin m) (j j' : Fin n) :
    (X * Y) (some i, some j) (some i', some j') =
      (getU X (Pi.single j 1) * getU Y (Pi.single j' 1)) i i' +
      (getV X (Pi.single i 1) * getV Y (Pi.single i' 1)) j j' := by
  simp only [Matrix.mul_apply, Fintype.sum_prod_type, Fintype.sum_option, getU_single_eq,
    getV_single_eq]
  rw [hRX.col_unit (some i) (some j), zero_mul, zero_add]
  have hV : ∑ q : Fin n, X (some i, some j) (none, some q) * Y (none, some q) (some i', some j') =
      ∑ q : Fin n, X (none, some j) (some i, some q) * Y (none, some q) (some i', some j') :=
    Finset.sum_congr rfl fun q _ => by rw [hRX.entry_AB_B i j q]
  have hU : ∑ p : Fin m, (X (some i, some j) (some p, none) * Y (some p, none) (some i', some j') +
      ∑ q : Fin n, X (some i, some j) (some p, some q) * Y (some p, some q) (some i', some j')) =
      ∑ p : Fin m, X (some i, none) (some p, some j) * Y (some p, none) (some i', some j') := by
    refine Finset.sum_congr rfl fun p _ => ?_
    have h0 : ∑ q : Fin n, X (some i, some j) (some p, some q) * Y (some p, some q) (some i', some j') = 0 :=
      Finset.sum_eq_zero fun q _ => by
        rw [WSub_entry_AB_AB_eq_zero hRX hSX hTX hCX i p j q, zero_mul]
    rw [h0, add_zero, hRX.entry_AB_A i p j]
  rw [hV, hU, add_comm]

lemma dotProduct_skew_mulVec_self {d : ℕ} {A : Matrix (Fin d) (Fin d) ℝ}
    (hA : Aᵀ = -A) (u : Fin d → ℝ) : dotProduct u (A *ᵥ u) = 0 := by
  have h1 : dotProduct u (A *ᵥ u) = -dotProduct u (A *ᵥ u) := by
    calc dotProduct u (A *ᵥ u) = dotProduct (A *ᵥ u) u := dotProduct_comm _ _
      _ = dotProduct u (Aᵀ *ᵥ u) := dotProduct_mulVec_left A u u
      _ = dotProduct u (-(A *ᵥ u)) := by rw [hA, Matrix.neg_mulVec]
      _ = -dotProduct u (A *ᵥ u) := dotProduct_neg u (A *ᵥ u)
  linarith

lemma dotProduct_skew_mul_mulVec {d : ℕ} {A B : Matrix (Fin d) (Fin d) ℝ}
    (hA : Aᵀ = -A) (u : Fin d → ℝ) :
    dotProduct u ((A * B) *ᵥ u) = -dotProduct (A *ᵥ u) (B *ᵥ u) := by
  calc dotProduct u ((A * B) *ᵥ u) = dotProduct u (A *ᵥ (B *ᵥ u)) := by rw [Matrix.mulVec_mulVec]
    _ = dotProduct (A *ᵥ (B *ᵥ u)) u := dotProduct_comm _ _
    _ = dotProduct (B *ᵥ u) (Aᵀ *ᵥ u) := dotProduct_mulVec_left A (B *ᵥ u) u
    _ = dotProduct (B *ᵥ u) (-(A *ᵥ u)) := by rw [hA, Matrix.neg_mulVec]
    _ = -dotProduct (A *ᵥ u) (B *ᵥ u) := by rw [dotProduct_neg, dotProduct_comm]

lemma WSub_bracket_getT_of_unit {m n : ℕ}
    {X Y : Matrix (JointIndex m n) (JointIndex m n) ℝ}
    (hRX : TangentRels X) (hSX : getS X = 0) (hTX : getT X = 0) (hCX : getC X = 0)
    (hRY : TangentRels Y) (hSY : getS Y = 0) (hTY : getT Y = 0) (hCY : getC Y = 0)
    (hRZ : TangentRels (X * Y - Y * X)) (hCZ : getC (X * Y - Y * X) = 0)
    {u : Fin m → ℝ} (hu : dotProduct u u = 1) (j j' : Fin n) :
    getT (X * Y - Y * X) j j' =
      -dotProduct (getU X (Pi.single j 1) *ᵥ u) (getU Y (Pi.single j' 1) *ᵥ u) +
      dotProduct (getU Y (Pi.single j 1) *ᵥ u) (getU X (Pi.single j' 1) *ᵥ u) +
      (getV X u * getV Y u - getV Y u * getV X u) j j' := by
  have hpoint : ∀ i i' : Fin m,
      (if j = j' then getS (X * Y - Y * X) i i' else 0) +
      (if i = i' then getT (X * Y - Y * X) j j' else 0) =
      (getU X (Pi.single j 1) * getU Y (Pi.single j' 1) -
        getU Y (Pi.single j 1) * getU X (Pi.single j' 1)) i i' +
      (getV X (Pi.single i 1) * getV Y (Pi.single i' 1) -
        getV Y (Pi.single i 1) * getV X (Pi.single i' 1)) j j' := by
    intro i i'
    have h1 := hRZ.entry_AB_AB i i' j j'
    rw [hCZ, Matrix.zero_apply, add_zero] at h1
    rw [← h1, Matrix.sub_apply,
      WSub_mul_AB_AB hRX hSX hTX hCX hRY i i' j j',
      WSub_mul_AB_AB hRY hSY hTY hCY hRX i i' j j']
    simp only [Matrix.sub_apply]; ring
  have hsum : ∑ i : Fin m, ∑ i' : Fin m, u i *
      ((if j = j' then getS (X * Y - Y * X) i i' else 0) +
        (if i = i' then getT (X * Y - Y * X) j j' else 0)) * u i' =
      ∑ i : Fin m, ∑ i' : Fin m, u i *
      ((getU X (Pi.single j 1) * getU Y (Pi.single j' 1) -
        getU Y (Pi.single j 1) * getU X (Pi.single j' 1)) i i' +
      (getV X (Pi.single i 1) * getV Y (Pi.single i' 1) -
        getV Y (Pi.single i 1) * getV X (Pi.single i' 1)) j j') * u i' :=
    Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun i' _ => by rw [hpoint i i']
  have hLHS : ∑ i : Fin m, ∑ i' : Fin m, u i *
      ((if j = j' then getS (X * Y - Y * X) i i' else 0) +
        (if i = i' then getT (X * Y - Y * X) j j' else 0)) * u i' =
      getT (X * Y - Y * X) j j' := by
    simp_rw [mul_add, add_mul, Finset.sum_add_distrib]
    have hS0 : ∑ i : Fin m, ∑ i' : Fin m, u i * (if j = j' then getS (X * Y - Y * X) i i' else 0) * u i' = 0 := by
      by_cases hjj : j = j'
      · simp only [hjj, ↓reduceIte]
        have := dotProduct_skew_mulVec_self hRZ.getS_skew u
        convert this using 1
        simp only [dotProduct, Matrix.mulVec, Finset.mul_sum]
        refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun i' _ => by ring
      · simp [hjj]
    have hT1 : ∑ i : Fin m, ∑ i' : Fin m, u i * (if i = i' then getT (X * Y - Y * X) j j' else 0) * u i' =
        getT (X * Y - Y * X) j j' := by
      have : ∀ i : Fin m, ∑ i' : Fin m, u i * (if i = i' then getT (X * Y - Y * X) j j' else 0) * u i' =
          u i * u i * getT (X * Y - Y * X) j j' := fun i => by
        rw [Finset.sum_eq_single i]
        · simp; ring
        · intro i' _ hi'; simp [Ne.symm hi']
        · intro h; exact absurd (Finset.mem_univ _) h
      simp_rw [this, ← Finset.sum_mul]
      change dotProduct u u * getT (X * Y - Y * X) j j' = _
      rw [hu, one_mul]
    rw [hS0, zero_add, hT1]
  have hRHS : ∑ i : Fin m, ∑ i' : Fin m, u i *
      ((getU X (Pi.single j 1) * getU Y (Pi.single j' 1) -
        getU Y (Pi.single j 1) * getU X (Pi.single j' 1)) i i' +
      (getV X (Pi.single i 1) * getV Y (Pi.single i' 1) -
        getV Y (Pi.single i 1) * getV X (Pi.single i' 1)) j j') * u i' =
      -dotProduct (getU X (Pi.single j 1) *ᵥ u) (getU Y (Pi.single j' 1) *ᵥ u) +
      dotProduct (getU Y (Pi.single j 1) *ᵥ u) (getU X (Pi.single j' 1) *ᵥ u) +
      (getV X u * getV Y u - getV Y u * getV X u) j j' := by
    simp_rw [mul_add, add_mul, Finset.sum_add_distrib]
    congr 1
    · have hquad : ∀ A B : Matrix (Fin m) (Fin m) ℝ,
          ∑ i : Fin m, ∑ i' : Fin m, u i * (A * B) i i' * u i' = dotProduct u ((A * B) *ᵥ u) := by
        intro A B
        simp only [dotProduct, Matrix.mulVec, Finset.mul_sum]
        refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun i' _ => by ring
      simp_rw [Matrix.sub_apply, mul_sub, sub_mul, Finset.sum_sub_distrib, hquad]
      rw [dotProduct_skew_mul_mulVec (hRX.getU_skew _),
        dotProduct_skew_mul_mulVec (hRY.getU_skew _)]
      ring
    · have hu_exp : u = ∑ i : Fin m, u i • (Pi.single i (1 : ℝ) : Fin m → ℝ) := by
        ext k; simp [Pi.single_apply]
      have hVu : ∀ M : Matrix (JointIndex m n) (JointIndex m n) ℝ,
          getV M u = ∑ i : Fin m, u i • getV M (Pi.single i 1) := fun M => by
        conv_lhs => rw [hu_exp]
        rw [map_sum]; refine Finset.sum_congr rfl fun i _ => map_smul _ _ _
      rw [hVu X, hVu Y, Matrix.sum_mul, Matrix.sum_mul]
      simp_rw [Matrix.mul_sum, Matrix.smul_mul, Matrix.mul_smul, Matrix.sub_apply,
        Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul]
      rw [← Finset.sum_sub_distrib]
      refine Finset.sum_congr rfl fun i _ => ?_
      rw [← Finset.sum_sub_distrib]
      refine Finset.sum_congr rfl fun i' _ => by ring
  rw [← hLHS, hsum, hRHS]

lemma WSub_bracket_getS_of_unit {m n : ℕ}
    {X Y : Matrix (JointIndex m n) (JointIndex m n) ℝ}
    (hRX : TangentRels X) (hSX : getS X = 0) (hTX : getT X = 0) (hCX : getC X = 0)
    (hRY : TangentRels Y) (hSY : getS Y = 0) (hTY : getT Y = 0) (hCY : getC Y = 0)
    (hRZ : TangentRels (X * Y - Y * X)) (hCZ : getC (X * Y - Y * X) = 0)
    {v : Fin n → ℝ} (hv : dotProduct v v = 1) (i i' : Fin m) :
    getS (X * Y - Y * X) i i' =
      -dotProduct (getV X (Pi.single i 1) *ᵥ v) (getV Y (Pi.single i' 1) *ᵥ v) +
      dotProduct (getV Y (Pi.single i 1) *ᵥ v) (getV X (Pi.single i' 1) *ᵥ v) +
      (getU X v * getU Y v - getU Y v * getU X v) i i' := by
  have hpoint : ∀ j j' : Fin n,
      (if j = j' then getS (X * Y - Y * X) i i' else 0) +
      (if i = i' then getT (X * Y - Y * X) j j' else 0) =
      (getU X (Pi.single j 1) * getU Y (Pi.single j' 1) -
        getU Y (Pi.single j 1) * getU X (Pi.single j' 1)) i i' +
      (getV X (Pi.single i 1) * getV Y (Pi.single i' 1) -
        getV Y (Pi.single i 1) * getV X (Pi.single i' 1)) j j' := by
    intro j j'
    have h1 := hRZ.entry_AB_AB i i' j j'
    rw [hCZ, Matrix.zero_apply, add_zero] at h1
    rw [← h1, Matrix.sub_apply,
      WSub_mul_AB_AB hRX hSX hTX hCX hRY i i' j j',
      WSub_mul_AB_AB hRY hSY hTY hCY hRX i i' j j']
    simp only [Matrix.sub_apply]; ring
  have hsum : ∑ j : Fin n, ∑ j' : Fin n, v j *
      ((if j = j' then getS (X * Y - Y * X) i i' else 0) +
        (if i = i' then getT (X * Y - Y * X) j j' else 0)) * v j' =
      ∑ j : Fin n, ∑ j' : Fin n, v j *
      ((getU X (Pi.single j 1) * getU Y (Pi.single j' 1) -
        getU Y (Pi.single j 1) * getU X (Pi.single j' 1)) i i' +
      (getV X (Pi.single i 1) * getV Y (Pi.single i' 1) -
        getV Y (Pi.single i 1) * getV X (Pi.single i' 1)) j j') * v j' :=
    Finset.sum_congr rfl fun j _ => Finset.sum_congr rfl fun j' _ => by rw [hpoint j j']
  have hLHS : ∑ j : Fin n, ∑ j' : Fin n, v j *
      ((if j = j' then getS (X * Y - Y * X) i i' else 0) +
        (if i = i' then getT (X * Y - Y * X) j j' else 0)) * v j' =
      getS (X * Y - Y * X) i i' := by
    simp_rw [mul_add, add_mul, Finset.sum_add_distrib]
    have hT0 : ∑ j : Fin n, ∑ j' : Fin n, v j * (if i = i' then getT (X * Y - Y * X) j j' else 0) * v j' = 0 := by
      by_cases hii : i = i'
      · simp only [hii, ↓reduceIte]
        have := dotProduct_skew_mulVec_self hRZ.getT_skew v
        convert this using 1
        simp only [dotProduct, Matrix.mulVec, Finset.mul_sum]
        refine Finset.sum_congr rfl fun j _ => Finset.sum_congr rfl fun j' _ => by ring
      · simp [hii]
    have hS1 : ∑ j : Fin n, ∑ j' : Fin n, v j * (if j = j' then getS (X * Y - Y * X) i i' else 0) * v j' =
        getS (X * Y - Y * X) i i' := by
      have : ∀ j : Fin n, ∑ j' : Fin n, v j * (if j = j' then getS (X * Y - Y * X) i i' else 0) * v j' =
          v j * v j * getS (X * Y - Y * X) i i' := fun j => by
        rw [Finset.sum_eq_single j]
        · simp; ring
        · intro j' _ hj'; simp [Ne.symm hj']
        · intro h; exact absurd (Finset.mem_univ _) h
      simp_rw [this, ← Finset.sum_mul]
      change dotProduct v v * getS (X * Y - Y * X) i i' = _
      rw [hv, one_mul]
    rw [hT0, add_zero, hS1]
  have hRHS : ∑ j : Fin n, ∑ j' : Fin n, v j *
      ((getU X (Pi.single j 1) * getU Y (Pi.single j' 1) -
        getU Y (Pi.single j 1) * getU X (Pi.single j' 1)) i i' +
      (getV X (Pi.single i 1) * getV Y (Pi.single i' 1) -
        getV Y (Pi.single i 1) * getV X (Pi.single i' 1)) j j') * v j' =
      (getU X v * getU Y v - getU Y v * getU X v) i i' +
      (-dotProduct (getV X (Pi.single i 1) *ᵥ v) (getV Y (Pi.single i' 1) *ᵥ v) +
      dotProduct (getV Y (Pi.single i 1) *ᵥ v) (getV X (Pi.single i' 1) *ᵥ v)) := by
    simp_rw [mul_add, add_mul, Finset.sum_add_distrib]
    congr 1
    · have hv_exp : v = ∑ j : Fin n, v j • (Pi.single j (1 : ℝ) : Fin n → ℝ) := by
        ext k; simp [Pi.single_apply]
      have hUv : ∀ M : Matrix (JointIndex m n) (JointIndex m n) ℝ,
          getU M v = ∑ j : Fin n, v j • getU M (Pi.single j 1) := fun M => by
        conv_lhs => rw [hv_exp]
        rw [map_sum]; refine Finset.sum_congr rfl fun j _ => map_smul _ _ _
      rw [hUv X, hUv Y, Matrix.sum_mul, Matrix.sum_mul]
      simp_rw [Matrix.mul_sum, Matrix.smul_mul, Matrix.mul_smul, Matrix.sub_apply,
        Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul]
      rw [← Finset.sum_sub_distrib]
      refine Finset.sum_congr rfl fun j _ => ?_
      rw [← Finset.sum_sub_distrib]
      refine Finset.sum_congr rfl fun j' _ => by ring
    · have hquad : ∀ A B : Matrix (Fin n) (Fin n) ℝ,
          ∑ j : Fin n, ∑ j' : Fin n, v j * (A * B) j j' * v j' = dotProduct v ((A * B) *ᵥ v) := by
        intro A B
        simp only [dotProduct, Matrix.mulVec, Finset.mul_sum]
        refine Finset.sum_congr rfl fun j _ => Finset.sum_congr rfl fun j' _ => by ring
      simp_rw [Matrix.sub_apply, mul_sub, sub_mul, Finset.sum_sub_distrib, hquad]
      rw [dotProduct_skew_mul_mulVec (hRX.getV_skew _),
        dotProduct_skew_mul_mulVec (hRY.getV_skew _)]
      ring
  rw [← hLHS, hsum, hRHS]; ring

end BracketFormulas

section EquivariantBilinear

lemma irred_of_isTransitiveOrthGroup {d : ℕ} {H : Set (Matrix (Fin d) (Fin d) ℝ)}
    (hH : IsTransitiveOrthGroup d H) (U : Submodule ℝ (Fin d → ℝ))
    (hUinv : ∀ O ∈ H, ∀ v ∈ U, O *ᵥ v ∈ U) (hUne : U ≠ ⊥) : U = ⊤ := by
  obtain ⟨v0, hv0_mem, hv0_ne⟩ : ∃ v0 ∈ U, v0 ≠ 0 := by
    by_contra h; push_neg at h; exact hUne ((Submodule.eq_bot_iff U).mpr h)
  let r0 := Real.sqrt (dotProduct v0 v0)
  have hr0_pos : 0 < r0 := Real.sqrt_pos.mpr (dotProduct_self_pos_of_ne_zero hv0_ne)
  have hr0_sq : r0 * r0 = dotProduct v0 v0 := Real.mul_self_sqrt (dotProduct_self_pos_of_ne_zero hv0_ne).le
  let u0 := r0⁻¹ • v0
  have hu0_mem : u0 ∈ U := U.smul_mem _ hv0_mem
  have hu0_norm : dotProduct u0 u0 = 1 := by
    simp only [u0, smul_dotProduct, dotProduct_smul, smul_eq_mul]
    rw [← hr0_sq]; field_simp [hr0_pos.ne']
  rw [eq_top_iff]
  intro w _
  by_cases hw : w = 0
  · subst hw; exact U.zero_mem
  · let r := Real.sqrt (dotProduct w w)
    have hr_pos : 0 < r := Real.sqrt_pos.mpr (dotProduct_self_pos_of_ne_zero hw)
    have hr_sq : r * r = dotProduct w w := Real.mul_self_sqrt (dotProduct_self_pos_of_ne_zero hw).le
    let u := r⁻¹ • w
    have hu_norm : dotProduct u u = 1 := by
      simp only [u, smul_dotProduct, dotProduct_smul, smul_eq_mul]
      rw [← hr_sq]; field_simp [hr_pos.ne']
    obtain ⟨O, hO, hOu⟩ := hH.transitive u0 u hu0_norm hu_norm
    have hu_mem : u ∈ U := hOu ▸ hUinv O hO u0 hu0_mem
    have hw_eq : w = r • u := by ext i; simp [u]; field_simp [hr_pos.ne']
    rw [hw_eq]; exact U.smul_mem r hu_mem

lemma exists_minimal_invariant_submodule {E : Type*} [AddCommGroup E] [Module ℝ E]
    [FiniteDimensional ℝ E] {I : Type*} (H : Set I) (act : I → E →ₗ[ℝ] E)
    (M : Submodule ℝ E) (hMne : M ≠ ⊥) (hMinv : ∀ g ∈ H, ∀ v ∈ M, act g v ∈ M) :
    ∃ S : Submodule ℝ E, S ≤ M ∧ S ≠ ⊥ ∧ (∀ g ∈ H, ∀ v ∈ S, act g v ∈ S) ∧
      (∀ K : Submodule ℝ E, K ≤ S → (∀ g ∈ H, ∀ v ∈ K, act g v ∈ K) → K = ⊥ ∨ K = S) := by
  classical
  have hex : ∃ r : ℕ, ∃ S : Submodule ℝ E, S ≤ M ∧ S ≠ ⊥ ∧
      (∀ g ∈ H, ∀ v ∈ S, act g v ∈ S) ∧ Module.finrank ℝ S = r :=
    ⟨Module.finrank ℝ M, M, le_rfl, hMne, hMinv, rfl⟩
  let r0 := Nat.find hex
  obtain ⟨S, hSM, hSne, hSinv, hSrank⟩ := Nat.find_spec hex
  refine ⟨S, hSM, hSne, hSinv, fun K hKS hKinv => ?_⟩
  by_cases hKbot : K = ⊥
  · exact Or.inl hKbot
  · right
    by_contra hKlt
    have hlt : K < S := lt_of_le_of_ne hKS hKlt
    have hrank_lt : Module.finrank ℝ K < r0 := by
      dsimp only [r0]; rw [← hSrank]; exact Submodule.finrank_lt_finrank_of_lt hlt
    exact Nat.find_min hex hrank_lt ⟨K, hKS.trans hSM, hKbot, hKinv, rfl⟩

lemma exists_equivariant_bilinear {m n : ℕ} (hn : 2 ≤ n)
    {H₁ : Set (Matrix (Fin m) (Fin m) ℝ)} {H₂ : Set (Matrix (Fin n) (Fin n) ℝ)}
    (hH₁ : IsTransitiveOrthGroup m H₁) (hH₂ : IsTransitiveOrthGroup n H₂)
    {G : Subgroup (Reversible (JointIndex m n))}
    {states : Set (JointIndex m n → ℝ)}
    (hG : IsClosedMatGroup (matrices G)) (hStates : AdmissibleComposite G states)
    (hKron : ∀ OA ∈ H₁, ∀ OB ∈ H₂, kron (blockDiag1 OA) (blockDiag1 OB) ∈ matrices G)
    (hWne : WSub hG ≠ ⊥) :
    ∃ Φ : (Fin m → ℝ) →ₗ[ℝ] (Fin n → ℝ) →ₗ[ℝ] Matrix (JointIndex m n) (JointIndex m n) ℝ,
      (∀ x y, Φ x y ∈ WSub hG) ∧
      (∃ x y, Φ x y ≠ 0) ∧
      (∀ OA ∈ H₁, ∀ OB ∈ H₂, ∀ x y,
        kron (blockDiag1 OA) (blockDiag1 OB) * Φ x y * (kron (blockDiag1 OA) (blockDiag1 OB))ᵀ =
          Φ (OA *ᵥ x) (OB *ᵥ y)) := by
  -- Action of H₁ on Matrix (JointIndex m n) (JointIndex m n) ℝ
  let act1 : Matrix (Fin m) (Fin m) ℝ →
      Matrix (JointIndex m n) (JointIndex m n) ℝ →ₗ[ℝ]
      Matrix (JointIndex m n) (JointIndex m n) ℝ :=
    fun OA =>
      { toFun := fun X => kron (blockDiag1 OA) 1 * X * (kron (blockDiag1 OA) 1)ᵀ
        map_add' := fun X Y => by rw [Matrix.mul_add, Matrix.add_mul]
        map_smul' := fun c X => by simp }
  have hW_inv1 : ∀ OA ∈ H₁, ∀ X ∈ WSub hG, act1 OA X ∈ WSub hG := by
    intro OA hOA X hX
    have hg := hKron OA hOA 1 hH₂.one_mem
    have hmem := WSub_ad_mem hG (hH₁.orth OA hOA) (by simp) hg hX
    rwa [blockDiag1_one] at hmem
  obtain ⟨S₁, hS₁_le, hS₁_ne, hS₁_inv, hS₁_min⟩ :=
    exists_minimal_invariant_submodule H₁ act1 (WSub hG) hWne hW_inv1
  obtain ⟨w0, hw0_mem, hw0_ne⟩ : ∃ w0 ∈ S₁, w0 ≠ 0 := by
    by_contra h; push_neg at h; exact hS₁_ne ((Submodule.eq_bot_iff S₁).mpr h)
  have hVw0_ne : getV w0 ≠ 0 := fun h0 => hw0_ne (WSub_getV_inj hn hG hStates (hS₁_le hw0_mem) h0)
  obtain ⟨i0, j0, j1, hij0⟩ : ∃ i0 : Fin m, ∃ j0 j1 : Fin n,
      (getV w0 (Pi.single i0 1)) j0 j1 ≠ 0 := by
    by_contra h; push_neg at h; apply hVw0_ne
    apply LinearMap.ext; intro x; ext j j'
    have hx : x = ∑ i : Fin m, x i • (Pi.single i (1 : ℝ) : Fin m → ℝ) := by
      ext k; simp [Pi.single_apply]
    rw [hx, map_sum]
    simp only [Matrix.sum_apply, LinearMap.zero_apply, Matrix.zero_apply]
    exact Finset.sum_eq_zero fun i _ => by rw [map_smul, Matrix.smul_apply, smul_eq_mul, h i j j', mul_zero]
  let ψ : S₁ →ₗ[ℝ] (Fin m → ℝ) :=
    { toFun := fun w i => (getV w.1 (Pi.single i 1)) j0 j1
      map_add' := fun u v => by
        ext i; simp [getV, Matrix.add_apply, mul_add, Finset.sum_add_distrib]
      map_smul' := fun c u => by
        ext i; simp [getV, Matrix.smul_apply, smul_eq_mul, Finset.mul_sum, mul_left_comm] }
  have hψ_eq : ∀ OA (hOA : OA ∈ H₁) (w : S₁),
      ψ ⟨act1 OA w.1, hS₁_inv OA hOA w.1 w.2⟩ = OA *ᵥ ψ w := by
    intro OA hOA w
    ext i
    dsimp only [ψ, LinearMap.coe_mk, AddHom.coe_mk, act1]
    have hV := (conj_kron_getS_getT_getU_getV OA (1 : Matrix (Fin n) (Fin n) ℝ) w.1).2.2.2 (Pi.single i 1)
    simp only [blockDiag1_one, Matrix.transpose_one, one_mul, mul_one] at hV
    rw [hV]
    have hvec : OAᵀ *ᵥ (Pi.single i (1 : ℝ) : Fin m → ℝ) =
        ∑ k : Fin m, OA i k • (Pi.single k (1 : ℝ) : Fin m → ℝ) := by
      ext k; simp [Matrix.mulVec, dotProduct, Pi.single_apply]
    rw [hvec, map_sum]
    simp only [Matrix.sum_apply, map_smul, Matrix.smul_apply, smul_eq_mul, Matrix.mulVec, dotProduct]
  have hψ_inj : Function.Injective ψ := by
    rw [← LinearMap.ker_eq_bot]
    let K : Submodule ℝ (Matrix (JointIndex m n) (JointIndex m n) ℝ) :=
      (LinearMap.ker ψ).map S₁.subtype
    have hK_le : K ≤ S₁ := Submodule.map_subtype_le S₁ _
    have hK_inv : ∀ OA ∈ H₁, ∀ v ∈ K, act1 OA v ∈ K := by
      intro OA hOA v hv
      rcases hv with ⟨w, hw_ker, rfl⟩
      refine ⟨⟨act1 OA w.1, hS₁_inv OA hOA w.1 w.2⟩, ?_, rfl⟩
      rw [SetLike.mem_coe, LinearMap.mem_ker] at hw_ker ⊢
      rw [hψ_eq OA hOA w, hw_ker, Matrix.mulVec_zero]
    have hK_ne_S1 : K ≠ S₁ := by
      intro heq
      have hmem : w0 ∈ K := heq ▸ hw0_mem
      rcases hmem with ⟨w, hw_ker, hw_eq⟩
      have h1 : ψ w = 0 := LinearMap.mem_ker.mp hw_ker
      have h2 := congrFun h1 i0
      dsimp only [ψ, LinearMap.coe_mk, AddHom.coe_mk] at h2
      rw [Submodule.coe_subtype] at hw_eq
      rw [hw_eq] at h2
      exact hij0 h2
    have hK_bot : K = ⊥ := (hS₁_min K hK_le hK_inv).resolve_right hK_ne_S1
    rw [Submodule.eq_bot_iff]
    intro w hw
    have : (w : Matrix (JointIndex m n) (JointIndex m n) ℝ) ∈ K := ⟨w, hw, rfl⟩
    rw [hK_bot, Submodule.mem_bot] at this
    exact Subtype.ext this
  have hψ_surj : Function.Surjective ψ := by
    rw [← LinearMap.range_eq_top]
    apply irred_of_isTransitiveOrthGroup hH₁ (LinearMap.range ψ)
    · rintro OA hOA _ ⟨w, rfl⟩
      exact ⟨⟨act1 OA w.1, hS₁_inv OA hOA w.1 w.2⟩, hψ_eq OA hOA w⟩
    · intro hbot
      have hmem : ψ ⟨w0, hw0_mem⟩ ∈ LinearMap.range ψ := ⟨⟨w0, hw0_mem⟩, rfl⟩
      rw [hbot, Submodule.mem_bot] at hmem
      exact hij0 (congrFun hmem i0)
  let eψ : S₁ ≃ₗ[ℝ] (Fin m → ℝ) := LinearEquiv.ofBijective ψ ⟨hψ_inj, hψ_surj⟩
  -- Step 2: Space ℋ of H₁-equivariant linear maps ℝ^m → WSub hG
  let ℋ : Submodule ℝ ((Fin m → ℝ) →ₗ[ℝ] Matrix (JointIndex m n) (JointIndex m n) ℝ) :=
    { carrier := {α | (∀ x, α x ∈ WSub hG) ∧ ∀ OA ∈ H₁, ∀ x, act1 OA (α x) = α (OA *ᵥ x)}
      zero_mem' := ⟨fun _ => (WSub hG).zero_mem, fun _ _ _ => by simp [act1]⟩
      add_mem' := fun {α β} hα hβ =>
        ⟨fun x => (WSub hG).add_mem (hα.1 x) (hβ.1 x),
         fun OA hOA x => by rw [LinearMap.add_apply, map_add, hα.2 OA hOA x, hβ.2 OA hOA x, LinearMap.add_apply]⟩
      smul_mem' := fun c {α} hα =>
        ⟨fun x => (WSub hG).smul_mem c (hα.1 x),
         fun OA hOA x => by rw [LinearMap.smul_apply, map_smul, hα.2 OA hOA x, LinearMap.smul_apply]⟩ }
  let α0 : (Fin m → ℝ) →ₗ[ℝ] Matrix (JointIndex m n) (JointIndex m n) ℝ :=
    S₁.subtype.comp eψ.symm.toLinearMap
  have hα0_mem : α0 ∈ ℋ := by
    refine ⟨fun x => hS₁_le (eψ.symm x).2, fun OA hOA x => ?_⟩
    have h1 : eψ ⟨act1 OA (eψ.symm x).1, hS₁_inv OA hOA _ (eψ.symm x).2⟩ = OA *ᵥ x := by
      change ψ ⟨act1 OA (eψ.symm x).1, _⟩ = _
      rw [hψ_eq OA hOA (eψ.symm x)]
      exact congrArg (OA *ᵥ ·) (eψ.apply_symm_apply x)
    have h2 := congrArg (fun w => (eψ.symm w).1) h1
    simpa [α0, eψ.symm_apply_apply] using h2
  have hℋ_ne : ℋ ≠ ⊥ := by
    intro hbot
    have h0 : α0 = 0 := by rw [hbot, Submodule.mem_bot] at hα0_mem; exact hα0_mem
    have hval := congrArg (fun f => f (ψ ⟨w0, hw0_mem⟩)) h0
    have hsymm : eψ.symm (ψ ⟨w0, hw0_mem⟩) = ⟨w0, hw0_mem⟩ := eψ.symm_apply_apply ⟨w0, hw0_mem⟩
    simp [α0, hsymm] at hval
    exact hw0_ne hval
  -- Action of H₂ on ((Fin m → ℝ) →ₗ[ℝ] Matrix ...)
  let act2Mat : Matrix (Fin n) (Fin n) ℝ →
      Matrix (JointIndex m n) (JointIndex m n) ℝ →ₗ[ℝ]
      Matrix (JointIndex m n) (JointIndex m n) ℝ :=
    fun OB =>
      { toFun := fun X => kron 1 (blockDiag1 OB) * X * (kron 1 (blockDiag1 OB))ᵀ
        map_add' := fun X Y => by rw [Matrix.mul_add, Matrix.add_mul]
        map_smul' := fun c X => by simp }
  let act2 : Matrix (Fin n) (Fin n) ℝ →
      ((Fin m → ℝ) →ₗ[ℝ] Matrix (JointIndex m n) (JointIndex m n) ℝ) →ₗ[ℝ]
      ((Fin m → ℝ) →ₗ[ℝ] Matrix (JointIndex m n) (JointIndex m n) ℝ) :=
    fun OB =>
      { toFun := fun α => (act2Mat OB).comp α
        map_add' := fun α β => by apply LinearMap.ext; intro x; simp only [LinearMap.comp_apply, LinearMap.add_apply, map_add]
        map_smul' := fun c α => by apply LinearMap.ext; intro x; simp only [LinearMap.comp_apply, LinearMap.smul_apply, map_smul, RingHom.id_apply] }
  have hact12_comm : ∀ (OA : Matrix (Fin m) (Fin m) ℝ) (OB : Matrix (Fin n) (Fin n) ℝ) (X : Matrix (JointIndex m n) (JointIndex m n) ℝ),
      act1 OA (act2Mat OB X) = act2Mat OB (act1 OA X) := by
    intro OA OB X
    dsimp only [act1, act2Mat, LinearMap.coe_mk, AddHom.coe_mk]
    have hcomm1 : kron (blockDiag1 OA) (1 : Matrix (BallIndex n) (BallIndex n) ℝ) * kron 1 (blockDiag1 OB) =
        kron 1 (blockDiag1 OB) * kron (blockDiag1 OA) 1 := by
      rw [kron_mul, kron_mul, mul_one, one_mul, one_mul, mul_one]
    have hcomm2 : (kron (blockDiag1 OA) (1 : Matrix (BallIndex n) (BallIndex n) ℝ))ᵀ * (kron 1 (blockDiag1 OB))ᵀ =
        (kron 1 (blockDiag1 OB))ᵀ * (kron (blockDiag1 OA) 1)ᵀ := by
      simp only [kron_transpose, kron_mul, Matrix.transpose_one, mul_one, one_mul]
    calc kron (blockDiag1 OA) 1 * (kron 1 (blockDiag1 OB) * X * (kron 1 (blockDiag1 OB))ᵀ) * (kron (blockDiag1 OA) 1)ᵀ
      = (kron (blockDiag1 OA) 1 * kron 1 (blockDiag1 OB)) * X * ((kron 1 (blockDiag1 OB))ᵀ * (kron (blockDiag1 OA) 1)ᵀ) := by
          simp only [Matrix.mul_assoc]
      _ = (kron 1 (blockDiag1 OB) * kron (blockDiag1 OA) 1) * X * ((kron (blockDiag1 OA) 1)ᵀ * (kron 1 (blockDiag1 OB))ᵀ) := by
          rw [hcomm1, ← hcomm2]
      _ = kron 1 (blockDiag1 OB) * (kron (blockDiag1 OA) 1 * X * (kron (blockDiag1 OA) 1)ᵀ) * (kron 1 (blockDiag1 OB))ᵀ := by
          simp only [Matrix.mul_assoc]
  have hℋ_inv2 : ∀ OB ∈ H₂, ∀ α ∈ ℋ, act2 OB α ∈ ℋ := by
    intro OB hOB α hα
    refine ⟨fun x => ?_, fun OA hOA x => ?_⟩
    · have hg := hKron 1 hH₁.one_mem OB hOB
      have hmem := WSub_ad_mem hG (by simp) (hH₂.orth OB hOB) hg (hα.1 x)
      rwa [blockDiag1_one] at hmem
    · change act1 OA (act2Mat OB (α x)) = act2Mat OB (α (OA *ᵥ x))
      rw [hact12_comm, hα.2 OA hOA x]
  obtain ⟨ℋ₁, hℋ₁_le, hℋ₁_ne, hℋ₁_inv, hℋ₁_min⟩ :=
    exists_minimal_invariant_submodule H₂ act2 ℋ hℋ_ne hℋ_inv2
  obtain ⟨α1, hα1_mem, hα1_ne⟩ : ∃ α1 ∈ ℋ₁, α1 ≠ 0 := by
    by_contra h; push_neg at h; exact hℋ₁_ne ((Submodule.eq_bot_iff ℋ₁).mpr h)
  obtain ⟨x1, hx1_ne⟩ : ∃ x1 : Fin m → ℝ, α1 x1 ≠ 0 := by
    by_contra h; push_neg at h; exact hα1_ne (LinearMap.ext h)
  have hUα1_ne : getU (α1 x1) ≠ 0 :=
    fun h0 => hx1_ne (WSub_getU_inj hG ((hℋ₁_le hα1_mem).1 x1) h0)
  obtain ⟨j0', i0', i1', hij0'⟩ : ∃ j0' : Fin n, ∃ i0' i1' : Fin m,
      (getU (α1 x1) (Pi.single j0' 1)) i0' i1' ≠ 0 := by
    by_contra h; push_neg at h; apply hUα1_ne
    apply LinearMap.ext; intro y; ext i i'
    have hy : y = ∑ j : Fin n, y j • (Pi.single j (1 : ℝ) : Fin n → ℝ) := by
      ext k; simp [Pi.single_apply]
    rw [hy, map_sum]
    simp only [Matrix.sum_apply, LinearMap.zero_apply, Matrix.zero_apply]
    exact Finset.sum_eq_zero fun j _ => by rw [map_smul, Matrix.smul_apply, smul_eq_mul, h j i i', mul_zero]
  let θ : ℋ₁ →ₗ[ℝ] (Fin n → ℝ) :=
    { toFun := fun α j => (getU (α.1 x1) (Pi.single j 1)) i0' i1'
      map_add' := fun a b => by
        ext j
        simp only [getU, LinearMap.coe_mk, AddHom.coe_mk, Matrix.of_apply, Submodule.coe_add,
          LinearMap.add_apply, Matrix.add_apply, Pi.add_apply, mul_add, Finset.sum_add_distrib]
      map_smul' := fun c a => by
        ext j
        simp only [getU, LinearMap.coe_mk, AddHom.coe_mk, Matrix.of_apply, Submodule.coe_smul,
          LinearMap.smul_apply, Matrix.smul_apply, Pi.smul_apply, smul_eq_mul, RingHom.id_apply,
          Finset.mul_sum]
        refine Finset.sum_congr rfl fun k _ => by ring }
  have hθ_eq : ∀ OB (hOB : OB ∈ H₂) (α : ℋ₁),
      θ ⟨act2 OB α.1, hℋ₁_inv OB hOB α.1 α.2⟩ = OB *ᵥ θ α := by
    intro OB hOB α
    ext j
    dsimp only [θ, LinearMap.coe_mk, AddHom.coe_mk, act2, act2Mat, LinearMap.comp_apply]
    have hU := (conj_kron_getS_getT_getU_getV (1 : Matrix (Fin m) (Fin m) ℝ) OB (α.1 x1)).2.2.1 (Pi.single j 1)
    simp only [blockDiag1_one, Matrix.transpose_one, one_mul, mul_one] at hU
    rw [hU]
    have hvec : OBᵀ *ᵥ (Pi.single j (1 : ℝ) : Fin n → ℝ) =
        ∑ k : Fin n, OB j k • (Pi.single k (1 : ℝ) : Fin n → ℝ) := by
      ext k; simp [Matrix.mulVec, dotProduct, Pi.single_apply]
    rw [hvec, map_sum]
    simp only [Matrix.sum_apply, map_smul, Matrix.smul_apply, smul_eq_mul, Matrix.mulVec, dotProduct]
  have hθ_inj : Function.Injective θ := by
    let K : Submodule ℝ ((Fin m → ℝ) →ₗ[ℝ] Matrix (JointIndex m n) (JointIndex m n) ℝ) :=
      (LinearMap.ker θ).map ℋ₁.subtype
    have hK_le : K ≤ ℋ₁ := Submodule.map_subtype_le ℋ₁ _
    have hK_inv : ∀ OB ∈ H₂, ∀ α ∈ K, act2 OB α ∈ K := by
      intro OB hOB α hα
      rcases hα with ⟨a, ha_ker, rfl⟩
      refine ⟨⟨act2 OB a.1, hℋ₁_inv OB hOB a.1 a.2⟩, ?_, rfl⟩
      rw [SetLike.mem_coe, LinearMap.mem_ker] at ha_ker ⊢
      rw [hθ_eq OB hOB a, ha_ker, Matrix.mulVec_zero]
    have hK_ne : K ≠ ℋ₁ := by
      intro heq
      have hmem : α1 ∈ K := heq ▸ hα1_mem
      rcases hmem with ⟨a, ha_ker, ha_eq⟩
      have h1 := congrFun (LinearMap.mem_ker.mp ha_ker) j0'
      dsimp only [θ, LinearMap.coe_mk, AddHom.coe_mk] at h1
      rw [Submodule.coe_subtype] at ha_eq
      rw [ha_eq] at h1
      exact hij0' h1
    have hK_bot : K = ⊥ := (hℋ₁_min K hK_le hK_inv).resolve_right hK_ne
    intro a b hab
    have hsub_eq : a - b = a + (-1 : ℝ) • b :=
      Subtype.ext (by apply LinearMap.ext; intro x; simp [sub_eq_add_neg])
    have hker : a - b ∈ LinearMap.ker θ := by
      rw [LinearMap.mem_ker, hsub_eq, θ.map_add, θ.map_smul, hab, neg_one_smul, add_neg_cancel]
    have hmemK : ((a - b : ℋ₁) : (Fin m → ℝ) →ₗ[ℝ] Matrix (JointIndex m n) (JointIndex m n) ℝ) ∈ K :=
      ⟨a - b, hker, rfl⟩
    rw [hK_bot, Submodule.mem_bot] at hmemK
    exact sub_eq_zero.mp (Subtype.ext hmemK)
  have hθ_surj : Function.Surjective θ := by
    rw [← LinearMap.range_eq_top]
    apply irred_of_isTransitiveOrthGroup hH₂ (LinearMap.range θ)
    · rintro OB hOB _ ⟨a, rfl⟩
      exact ⟨⟨act2 OB a.1, hℋ₁_inv OB hOB a.1 a.2⟩, hθ_eq OB hOB a⟩
    · intro hbot
      have hmem : θ ⟨α1, hα1_mem⟩ ∈ LinearMap.range θ := ⟨⟨α1, hα1_mem⟩, rfl⟩
      rw [hbot, Submodule.mem_bot] at hmem
      exact hij0' (congrFun hmem j0')
  let eθ : ℋ₁ ≃ₗ[ℝ] (Fin n → ℝ) := LinearEquiv.ofBijective θ ⟨hθ_inj, hθ_surj⟩
  let Φ : (Fin m → ℝ) →ₗ[ℝ] (Fin n → ℝ) →ₗ[ℝ] Matrix (JointIndex m n) (JointIndex m n) ℝ :=
    { toFun := fun x =>
        { toFun := fun y => (eθ.symm y).1 x
          map_add' := fun y₁ y₂ => by simp
          map_smul' := fun c y => by simp }
      map_add' := fun x₁ x₂ => by apply LinearMap.ext; intro y; simp
      map_smul' := fun c x => by apply LinearMap.ext; intro y; simp }
  refine ⟨Φ, fun x y => (hℋ₁_le (eθ.symm y).2).1 x, ?_, ?_⟩
  · refine ⟨x1, θ ⟨α1, hα1_mem⟩, ?_⟩
    have hsymm : eθ.symm (θ ⟨α1, hα1_mem⟩) = ⟨α1, hα1_mem⟩ := eθ.symm_apply_apply ⟨α1, hα1_mem⟩
    simpa [Φ, hsymm] using hx1_ne
  · intro OA hOA OB hOB x y
    have h2 : eθ ⟨act2 OB (eθ.symm y).1, hℋ₁_inv OB hOB _ (eθ.symm y).2⟩ = OB *ᵥ y := by
      change θ ⟨act2 OB (eθ.symm y).1, _⟩ = _
      rw [hθ_eq OB hOB (eθ.symm y)]
      exact congrArg (OB *ᵥ ·) (eθ.apply_symm_apply y)
    have h2' : act2 OB (eθ.symm y).1 = (eθ.symm (OB *ᵥ y)).1 := by
      have := congrArg (fun v => (eθ.symm v).1) h2
      simpa [eθ.symm_apply_apply] using this
    have hkron_split : kron (blockDiag1 OA) (blockDiag1 OB) =
        kron (blockDiag1 OA) 1 * kron 1 (blockDiag1 OB) := by
      rw [kron_mul, mul_one, one_mul]
    calc kron (blockDiag1 OA) (blockDiag1 OB) * Φ x y * (kron (blockDiag1 OA) (blockDiag1 OB))ᵀ
      = act1 OA (act2Mat OB ((eθ.symm y).1 x)) := by
          rw [hkron_split, Matrix.transpose_mul]
          simp only [act1, act2Mat, Φ, LinearMap.coe_mk, AddHom.coe_mk, Matrix.mul_assoc]
      _ = act1 OA ((act2 OB (eθ.symm y).1) x) := rfl
      _ = act1 OA ((eθ.symm (OB *ᵥ y)).1 x) := by rw [h2']
      _ = (eθ.symm (OB *ᵥ y)).1 (OA *ᵥ x) := (hℋ₁_le (eθ.symm (OB *ᵥ y)).2).2 OA hOA x
      _ = Φ (OA *ᵥ x) (OB *ᵥ y) := rfl

lemma equivariant_bilinear_decomp {m n : ℕ} (hm : 2 ≤ m) (hn : 2 ≤ n)
    {H₁ : Set (Matrix (Fin m) (Fin m) ℝ)} {H₂ : Set (Matrix (Fin n) (Fin n) ℝ)}
    (hH₁ : IsTransitiveOrthGroup m H₁) (hH₂ : IsTransitiveOrthGroup n H₂)
    (D₁ : CommutantDecomp m H₁) (D₂ : CommutantDecomp n H₂)
    {G : Subgroup (Reversible (JointIndex m n))}
    {states : Set (JointIndex m n → ℝ)}
    (hG : IsClosedMatGroup (matrices G)) (hStates : AdmissibleComposite G states)
    (Φ : (Fin m → ℝ) →ₗ[ℝ] (Fin n → ℝ) →ₗ[ℝ] Matrix (JointIndex m n) (JointIndex m n) ℝ)
    (hΦ_mem : ∀ x y, Φ x y ∈ WSub hG)
    (hΦ_ne : ∃ x y, Φ x y ≠ 0)
    (hΦ_eq : ∀ OA ∈ H₁, ∀ OB ∈ H₂, ∀ x y,
      kron (blockDiag1 OA) (blockDiag1 OB) * Φ x y * (kron (blockDiag1 OA) (blockDiag1 OB))ᵀ =
        Φ (OA *ᵥ x) (OB *ᵥ y)) :
    ∃ (L : Fin D₂.dimD → (Fin m → ℝ) →ₗ[ℝ] Matrix (Fin m) (Fin m) ℝ)
      (K : Fin D₁.dimD → (Fin n → ℝ) →ₗ[ℝ] Matrix (Fin n) (Fin n) ℝ),
      (∀ r x, (L r x)ᵀ = -(L r x)) ∧
      (∀ r OA, OA ∈ H₁ → ∀ x, L r (OA *ᵥ x) = OA * L r x * OAᵀ) ∧
      (∀ x y z, getU (Φ x y) z = ∑ r : Fin D₂.dimD, dotProduct z (D₂.E r *ᵥ y) • L r x) ∧
      (∃ r, L r ≠ 0) ∧
      (∀ p y, (K p y)ᵀ = -(K p y)) ∧
      (∀ p OB, OB ∈ H₂ → ∀ y, K p (OB *ᵥ y) = OB * K p y * OBᵀ) ∧
      (∀ x y w, getV (Φ x y) w = ∑ p : Fin D₁.dimD, dotProduct w (D₁.E p *ᵥ x) • K p y) ∧
      (∃ p, K p ≠ 0) := by
  let L : Fin D₂.dimD → (Fin m → ℝ) →ₗ[ℝ] Matrix (Fin m) (Fin m) ℝ := fun r =>
    { toFun := fun x => (1 / (n : ℝ)) • ∑ k : Fin n, getU (Φ x (Pi.single k 1)) (D₂.E r *ᵥ Pi.single k 1)
      map_add' := fun x₁ x₂ => by
        rw [← smul_add, ← Finset.sum_add_distrib]
        congr 1; refine Finset.sum_congr rfl fun k _ => ?_
        ext i i'; simp [getU, Matrix.add_apply, mul_add, Finset.sum_add_distrib]
      map_smul' := fun c x => by
        ext i i'
        simp only [RingHom.id_apply, map_smul, LinearMap.smul_apply, Matrix.smul_apply,
          Matrix.sum_apply, smul_eq_mul, getU, LinearMap.coe_mk, AddHom.coe_mk, Matrix.of_apply,
          Finset.mul_sum]
        refine Finset.sum_congr rfl fun k _ => Finset.sum_congr rfl fun j _ => by ring }
  let K : Fin D₁.dimD → (Fin n → ℝ) →ₗ[ℝ] Matrix (Fin n) (Fin n) ℝ := fun p =>
    { toFun := fun y => (1 / (m : ℝ)) • ∑ k : Fin m, getV (Φ (Pi.single k 1) y) (D₁.E p *ᵥ Pi.single k 1)
      map_add' := fun y₁ y₂ => by
        rw [← smul_add, ← Finset.sum_add_distrib]
        congr 1; refine Finset.sum_congr rfl fun k _ => ?_
        ext j j'; simp [getV, Matrix.add_apply, mul_add, Finset.sum_add_distrib]
      map_smul' := fun c y => by
        ext j j'
        simp only [RingHom.id_apply, map_smul, Matrix.smul_apply, Matrix.sum_apply, smul_eq_mul,
          getV, LinearMap.coe_mk, AddHom.coe_mk, Matrix.of_apply, Finset.mul_sum]
        refine Finset.sum_congr rfl fun k _ => Finset.sum_congr rfl fun i _ => by ring }
  have hL_skew : ∀ r x, (L r x)ᵀ = -(L r x) := by
    intro r x
    simp only [L, LinearMap.coe_mk, AddHom.coe_mk, Matrix.transpose_smul, Matrix.transpose_sum,
      ← smul_neg, ← Finset.sum_neg_distrib]
    congr 1; refine Finset.sum_congr rfl fun k _ => ?_
    exact (lieAlg_tangentRels hStates (hΦ_mem x (Pi.single k 1)).1).getU_skew _
  have hK_skew : ∀ p y, (K p y)ᵀ = -(K p y) := by
    intro p y
    simp only [K, LinearMap.coe_mk, AddHom.coe_mk, Matrix.transpose_smul, Matrix.transpose_sum,
      ← smul_neg, ← Finset.sum_neg_distrib]
    congr 1; refine Finset.sum_congr rfl fun k _ => ?_
    exact (lieAlg_tangentRels hStates (hΦ_mem (Pi.single k 1) y).1).getV_skew _
  have hL_eq : ∀ r OA, OA ∈ H₁ → ∀ x, L r (OA *ᵥ x) = OA * L r x * OAᵀ := by
    intro r OA hOA x
    simp only [L, LinearMap.coe_mk, AddHom.coe_mk, Matrix.mul_smul, Matrix.smul_mul,
      Matrix.mul_sum, Matrix.sum_mul]
    congr 1; refine Finset.sum_congr rfl fun k _ => ?_
    have h1 := hΦ_eq OA hOA 1 hH₂.one_mem x (Pi.single k 1)
    rw [Matrix.one_mulVec] at h1
    rw [← h1]
    have hU := (conj_kron_getS_getT_getU_getV OA (1 : Matrix (Fin n) (Fin n) ℝ)
      (Φ x (Pi.single k 1))).2.2.1 (D₂.E r *ᵥ Pi.single k 1)
    simpa [Matrix.transpose_one, Matrix.one_mulVec] using hU
  have hK_eq : ∀ p OB, OB ∈ H₂ → ∀ y, K p (OB *ᵥ y) = OB * K p y * OBᵀ := by
    intro p OB hOB y
    simp only [K, LinearMap.coe_mk, AddHom.coe_mk, Matrix.mul_smul, Matrix.smul_mul,
      Matrix.mul_sum, Matrix.sum_mul]
    congr 1; refine Finset.sum_congr rfl fun k _ => ?_
    have h1 := hΦ_eq 1 hH₁.one_mem OB hOB (Pi.single k 1) y
    rw [Matrix.one_mulVec] at h1
    rw [← h1]
    have hV := (conj_kron_getS_getT_getU_getV (1 : Matrix (Fin m) (Fin m) ℝ) OB
      (Φ (Pi.single k 1) y)).2.2.2 (D₁.E p *ᵥ Pi.single k 1)
    simpa [Matrix.transpose_one, Matrix.one_mulVec] using hV
  have hU_repr : ∀ x y z, getU (Φ x y) z = ∑ r : Fin D₂.dimD, dotProduct z (D₂.E r *ᵥ y) • L r x := by
    intro x y z; ext i i'
    let M : Matrix (Fin n) (Fin n) ℝ :=
      Matrix.of fun j k => (getU (Φ x (Pi.single k 1)) (Pi.single j 1)) i i'
    have hM_eval : ∀ a b : Fin n → ℝ, dotProduct b (M *ᵥ a) = (getU (Φ x a) b) i i' := by
      intro a b
      have ha : a = ∑ k : Fin n, a k • (Pi.single k (1 : ℝ) : Fin n → ℝ) := by
        ext t; simp [Pi.single_apply]
      have hb : b = ∑ j : Fin n, b j • (Pi.single j (1 : ℝ) : Fin n → ℝ) := by
        ext t; simp [Pi.single_apply]
      conv_rhs => rw [ha, map_sum]
      have hgetU_sum : ∀ f : Fin n → Matrix (JointIndex m n) (JointIndex m n) ℝ,
          getU (∑ k : Fin n, f k) b = ∑ k : Fin n, getU (f k) b := fun f => by
        ext p q; simp [getU, Matrix.sum_apply, Finset.mul_sum]; rw [Finset.sum_comm]
      have hgetU_smul : ∀ (c : ℝ) (A : Matrix (JointIndex m n) (JointIndex m n) ℝ),
          getU (c • A) b = c • getU A b := fun c A => by
        ext p q; simp [getU, Matrix.smul_apply, smul_eq_mul, Finset.mul_sum, mul_left_comm]
      have hinner : ∀ k : Fin n,
          getU (Φ x (Pi.single k 1)) b = ∑ j : Fin n, b j • getU (Φ x (Pi.single k 1)) (Pi.single j 1) := by
        intro k; conv_lhs => rw [hb]
        rw [map_sum]; exact Finset.sum_congr rfl fun j _ => map_smul _ _ _
      rw [hgetU_sum]
      simp_rw [map_smul, hgetU_smul, hinner]
      simp only [dotProduct, Matrix.mulVec, M, Matrix.of_apply, Matrix.sum_apply,
        Matrix.smul_apply, smul_eq_mul, Finset.mul_sum]
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun k _ => Finset.sum_congr rfl fun j _ => by ring
    have hM_comm : M ∈ commutant H₂ := by
      intro OB hOB
      have hquad : ∀ a b : Fin n → ℝ, dotProduct b ((OBᵀ * M * OB) *ᵥ a) = dotProduct b (M *ᵥ a) := by
        intro a b
        calc dotProduct b ((OBᵀ * M * OB) *ᵥ a)
          = dotProduct b (OBᵀ *ᵥ (M *ᵥ (OB *ᵥ a))) := by
              rw [Matrix.mulVec_mulVec, Matrix.mulVec_mulVec]
          _ = dotProduct (OB *ᵥ b) (M *ᵥ (OB *ᵥ a)) := by
              rw [dotProduct_comm, dotProduct_mulVec_left, Matrix.transpose_transpose, dotProduct_comm]
          _ = (getU (Φ x (OB *ᵥ a)) (OB *ᵥ b)) i i' := hM_eval _ _
          _ = (getU (kron (blockDiag1 1) (blockDiag1 OB) * Φ x a * (kron (blockDiag1 1) (blockDiag1 OB))ᵀ)
                (OB *ᵥ b)) i i' := by
              have h1 := hΦ_eq 1 hH₁.one_mem OB hOB x a
              rw [Matrix.one_mulVec] at h1; rw [h1]
          _ = (getU (Φ x a) b) i i' := by
              have hU := (conj_kron_getS_getT_getU_getV (1 : Matrix (Fin m) (Fin m) ℝ) OB (Φ x a)).2.2.1 (OB *ᵥ b)
              rw [Matrix.mulVec_mulVec, hH₂.orth OB hOB, Matrix.one_mulVec] at hU
              simp only [Matrix.transpose_one, one_mul, mul_one] at hU
              rw [hU]
          _ = dotProduct b (M *ᵥ a) := (hM_eval a b).symm
      have hOBTM : OBᵀ * M * OB = M := by
        ext j k
        have h := hquad (Pi.single k 1) (Pi.single j 1)
        simpa [Matrix.mulVec_single] using h
      have horth' : OB * OBᵀ = 1 := mul_eq_one_comm.mp (hH₂.orth OB hOB)
      calc OB * M = OB * (OBᵀ * M * OB) := by rw [hOBTM]
        _ = (OB * OBᵀ) * M * OB := by simp only [Matrix.mul_assoc]
        _ = M * OB := by rw [horth', one_mul]
    have hM_repr := D₂.E_repr M hM_comm
    have htr_L : ∀ r : Fin D₂.dimD, (1 / (n : ℝ)) * Matrix.trace ((D₂.E r)ᵀ * M) = (L r x) i i' := by
      intro r
      simp only [L, LinearMap.coe_mk, AddHom.coe_mk, Matrix.smul_apply, Matrix.sum_apply,
        smul_eq_mul, Matrix.trace, Matrix.diag, Matrix.mul_apply, Matrix.transpose_apply]
      congr 1
      refine Finset.sum_congr rfl fun k _ => ?_
      rw [← hM_eval (Pi.single k 1) (D₂.E r *ᵥ Pi.single k 1)]
      simp [dotProduct, Matrix.mulVec_single]
    rw [← hM_eval y z]
    conv_lhs => rw [hM_repr]
    simp only [Matrix.sum_mulVec, Matrix.smul_mulVec, dotProduct_sum, dotProduct_smul,
      smul_eq_mul, Matrix.sum_apply, Matrix.smul_apply, htr_L]
    refine Finset.sum_congr rfl fun r _ => by ring
  have hV_repr : ∀ x y w, getV (Φ x y) w = ∑ p : Fin D₁.dimD, dotProduct w (D₁.E p *ᵥ x) • K p y := by
    intro x y w; ext j j'
    let M : Matrix (Fin m) (Fin m) ℝ :=
      Matrix.of fun i k => (getV (Φ (Pi.single k 1) y) (Pi.single i 1)) j j'
    have hM_eval : ∀ a b : Fin m → ℝ, dotProduct b (M *ᵥ a) = (getV (Φ a y) b) j j' := by
      intro a b
      have ha : a = ∑ k : Fin m, a k • (Pi.single k (1 : ℝ) : Fin m → ℝ) := by
        ext t; simp [Pi.single_apply]
      have hb : b = ∑ i : Fin m, b i • (Pi.single i (1 : ℝ) : Fin m → ℝ) := by
        ext t; simp [Pi.single_apply]
      conv_rhs => rw [ha, map_sum, LinearMap.sum_apply]
      have hgetV_sum : ∀ f : Fin m → Matrix (JointIndex m n) (JointIndex m n) ℝ,
          getV (∑ k : Fin m, f k) b = ∑ k : Fin m, getV (f k) b := fun f => by
        ext p q; simp [getV, Matrix.sum_apply, Finset.mul_sum]; rw [Finset.sum_comm]
      have hgetV_smul : ∀ (c : ℝ) (A : Matrix (JointIndex m n) (JointIndex m n) ℝ),
          getV (c • A) b = c • getV A b := fun c A => by
        ext p q; simp [getV, Matrix.smul_apply, smul_eq_mul, Finset.mul_sum, mul_left_comm]
      have hinner : ∀ k : Fin m,
          getV (Φ (Pi.single k 1) y) b = ∑ i : Fin m, b i • getV (Φ (Pi.single k 1) y) (Pi.single i 1) := by
        intro k; conv_lhs => rw [hb]
        rw [map_sum]; exact Finset.sum_congr rfl fun i _ => map_smul _ _ _
      rw [hgetV_sum]
      simp_rw [map_smul, LinearMap.smul_apply, hgetV_smul, hinner]
      simp only [dotProduct, Matrix.mulVec, M, Matrix.of_apply, Matrix.sum_apply,
        Matrix.smul_apply, smul_eq_mul, Finset.mul_sum]
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun k _ => Finset.sum_congr rfl fun i _ => by ring
    have hM_comm : M ∈ commutant H₁ := by
      intro OA hOA
      have hquad : ∀ a b : Fin m → ℝ, dotProduct b ((OAᵀ * M * OA) *ᵥ a) = dotProduct b (M *ᵥ a) := by
        intro a b
        calc dotProduct b ((OAᵀ * M * OA) *ᵥ a)
          = dotProduct b (OAᵀ *ᵥ (M *ᵥ (OA *ᵥ a))) := by
              rw [Matrix.mulVec_mulVec, Matrix.mulVec_mulVec]
          _ = dotProduct (OA *ᵥ b) (M *ᵥ (OA *ᵥ a)) := by
              rw [dotProduct_comm, dotProduct_mulVec_left, Matrix.transpose_transpose, dotProduct_comm]
          _ = (getV (Φ (OA *ᵥ a) y) (OA *ᵥ b)) j j' := hM_eval _ _
          _ = (getV (kron (blockDiag1 OA) (blockDiag1 1) * Φ a y * (kron (blockDiag1 OA) (blockDiag1 1))ᵀ)
                (OA *ᵥ b)) j j' := by
              have h1 := hΦ_eq OA hOA 1 hH₂.one_mem a y
              rw [Matrix.one_mulVec] at h1; rw [h1]
          _ = (getV (Φ a y) b) j j' := by
              have hV := (conj_kron_getS_getT_getU_getV OA (1 : Matrix (Fin n) (Fin n) ℝ) (Φ a y)).2.2.2 (OA *ᵥ b)
              rw [Matrix.mulVec_mulVec, hH₁.orth OA hOA, Matrix.one_mulVec] at hV
              simp only [Matrix.transpose_one, one_mul, mul_one] at hV
              rw [hV]
          _ = dotProduct b (M *ᵥ a) := (hM_eval a b).symm
      have hOATM : OAᵀ * M * OA = M := by
        ext i k
        have h := hquad (Pi.single k 1) (Pi.single i 1)
        simpa [Matrix.mulVec_single] using h
      have horth' : OA * OAᵀ = 1 := mul_eq_one_comm.mp (hH₁.orth OA hOA)
      calc OA * M = OA * (OAᵀ * M * OA) := by rw [hOATM]
        _ = (OA * OAᵀ) * M * OA := by simp only [Matrix.mul_assoc]
        _ = M * OA := by rw [horth', one_mul]
    have hM_repr := D₁.E_repr M hM_comm
    have htr_K : ∀ p : Fin D₁.dimD, (1 / (m : ℝ)) * Matrix.trace ((D₁.E p)ᵀ * M) = (K p y) j j' := by
      intro p
      simp only [K, LinearMap.coe_mk, AddHom.coe_mk, Matrix.smul_apply, Matrix.sum_apply,
        smul_eq_mul, Matrix.trace, Matrix.diag, Matrix.mul_apply, Matrix.transpose_apply]
      congr 1
      refine Finset.sum_congr rfl fun k _ => ?_
      rw [← hM_eval (Pi.single k 1) (D₁.E p *ᵥ Pi.single k 1)]
      simp [dotProduct, Matrix.mulVec_single]
    rw [← hM_eval x w]
    conv_lhs => rw [hM_repr]
    simp only [Matrix.sum_mulVec, Matrix.smul_mulVec, dotProduct_sum, dotProduct_smul,
      smul_eq_mul, Matrix.sum_apply, Matrix.smul_apply, htr_K]
    refine Finset.sum_congr rfl fun p _ => by ring
  have hL_ne : ∃ r, L r ≠ 0 := by
    by_contra hall; push_neg at hall
    rcases hΦ_ne with ⟨x, y, hne⟩
    apply hne
    refine WSub_getU_inj hG (hΦ_mem x y) ?_
    apply LinearMap.ext; intro z
    rw [hU_repr]; simp [hall]
  have hK_ne : ∃ p, K p ≠ 0 := by
    by_contra hall; push_neg at hall
    rcases hΦ_ne with ⟨x, y, hne⟩
    apply hne
    refine WSub_getV_inj hn hG hStates (hΦ_mem x y) ?_
    apply LinearMap.ext; intro w
    rw [hV_repr]; simp [hall]
  exact ⟨L, K, hL_skew, hL_eq, hU_repr, hL_ne, hK_skew, hK_eq, hV_repr, hK_ne⟩

end EquivariantBilinear

section BracketGeneration

lemma bracket_generates_local_B {m n : ℕ} (hm : 2 ≤ m) (hn : 2 ≤ n)
    {HA : Subgroup (Reversible (BallIndex m))} {HB : Subgroup (Reversible (BallIndex n))}
    (hA : BallDynamics m HA) (hB : BallDynamics n HB)
    {G : Subgroup (Reversible (JointIndex m n))}
    {states : Set (JointIndex m n → ℝ)}
    (hGCompact : IsCompact (matrices G))
    (hLocal : ContainsLocalDynamics HA HB G)
    (hStates : AdmissibleComposite G states)
    {H₁ : Set (Matrix (Fin m) (Fin m) ℝ)} {H₂ : Set (Matrix (Fin n) (Fin n) ℝ)}
    (hH₁ : IsTransitiveOrthGroup m H₁) (hH₂ : IsTransitiveOrthGroup n H₂)
    (D₁ : CommutantDecomp m H₁) (D₂ : CommutantDecomp n H₂)
    (hk₁ : 2 ≤ D₁.k)
    (hKron : ∀ OA ∈ H₁, ∀ OB ∈ H₂, kron (blockDiag1 OA) (blockDiag1 OB) ∈ matrices G)
    (hWne : WSub (matrices_isClosedMatGroup hGCompact) ≠ ⊥) :
    ∀ M : Matrix (Fin n) (Fin n) ℝ,
      Mᵀ = -M →
      (∀ f ∈ commutant H₂, M * f = f * M) →
      (∀ f ∈ commutant H₂, Matrix.trace (M * f) = 0) →
      kron (1 : Matrix (BallIndex m) (BallIndex m) ℝ) (blockDiag0 M) ∈ lieAlg (matrices G) := by
  have hG := matrices_isClosedMatGroup hGCompact
  obtain ⟨Φ, hΦ_mem, hΦ_ne, hΦ_eq⟩ :=
    exists_equivariant_bilinear hn hH₁ hH₂ hG hStates hKron hWne
  obtain ⟨L, K, hL_skew, _, hU_repr, ⟨r0, hLr0_ne⟩, _, _, hV_repr, _⟩ :=
    equivariant_bilinear_decomp hm hn hH₁ hH₂ D₁ D₂ hG hStates Φ hΦ_mem hΦ_ne hΦ_eq
  obtain ⟨x, u, _, hu_unit, hu_orth, hLxu_ne⟩ :=
    exists_nonzero_perp_of_k_ge_two hm hH₁ D₁ hk₁ (L r0) (hL_skew r0) hLr0_ne
  -- Key properties of Φ x y
  have hW_STC : ∀ y : Fin n → ℝ,
      TangentRels (Φ x y) ∧ getS (Φ x y) = 0 ∧ getT (Φ x y) = 0 ∧ getC (Φ x y) = 0 := fun y =>
    ⟨lieAlg_tangentRels hStates (hΦ_mem x y).1,
     WSub_getS_eq_zero hn hB hG hLocal (hΦ_mem x y),
     WSub_getT_eq_zero hm hn hA hG hLocal hStates (hΦ_mem x y),
     WSub_getC_eq_zero hm hn hA hB hGCompact hLocal hStates (hΦ_mem x y)⟩
  have hVu0 : ∀ y : Fin n → ℝ, getV (Φ x y) u = 0 := fun y => by
    rw [hV_repr]
    refine Finset.sum_eq_zero fun p _ => ?_
    have := hu_orth (D₁.E p) (D₁.E_mem p)
    rw [dotProduct_comm] at this
    rw [this, zero_smul]
  -- Define Z y z := [Φ x y, Φ x z] ∈ localSub hG
  let Z : (Fin n → ℝ) → (Fin n → ℝ) → Matrix (JointIndex m n) (JointIndex m n) ℝ :=
    fun y z => Φ x y * Φ x z - Φ x z * Φ x y
  have hZ_lie : ∀ y z, Z y z ∈ lieAlg (matrices G) := fun y z =>
    bracket_mem_lieAlg hG (hΦ_mem x y).1 (hΦ_mem x z).1
  have hZ_U : ∀ y z, getU (Z y z) = 0 := fun y z => by
    obtain ⟨hRX, hSX, hTX, hCX⟩ := hW_STC y
    obtain ⟨hRY, hSY, hTY, hCY⟩ := hW_STC z
    exact WSub_bracket_getU_eq_zero hRX hSX hTX hCX hRY hSY hTY hCY
  have hZ_VC : ∀ y z, getV (Z y z) = 0 ∧ getC (Z y z) = 0 := fun y z =>
    getV_and_getC_eq_zero_of_getU_eq_zero hm hStates (hZ_lie y z) (hZ_U y z)
  have hZ_S : ∀ y z, getS (Z y z) =
      ∑ r : Fin D₂.dimD, ∑ s : Fin D₂.dimD,
        dotProduct (D₂.E r *ᵥ y) (D₂.E s *ᵥ z) • (L r x * L s x - L s x * L r x) := by
    intro y z
    obtain ⟨hRX, hSX, _, _⟩ := hW_STC y
    obtain ⟨hRY, hSY, _, _⟩ := hW_STC z
    rw [WSub_bracket_getS hRX hSX hRY hSY]
    have hq_eq : ∀ q : Fin n,
        getU (Φ x y) (Pi.single q 1) * getU (Φ x z) (Pi.single q 1) -
        getU (Φ x z) (Pi.single q 1) * getU (Φ x y) (Pi.single q 1) =
        ∑ r : Fin D₂.dimD, ∑ s : Fin D₂.dimD,
          ((D₂.E r *ᵥ y) q * (D₂.E s *ᵥ z) q) • (L r x * L s x - L s x * L r x) := by
      intro q
      rw [hU_repr, hU_repr]
      simp_rw [Matrix.sum_mul, Matrix.mul_sum, Matrix.smul_mul, Matrix.mul_smul, smul_smul]
      have h1 : ∀ (r : Fin D₂.dimD) (v : Fin n → ℝ),
          dotProduct (Pi.single q (1 : ℝ)) (D₂.E r *ᵥ v) = (D₂.E r *ᵥ v) q := fun _ _ => by simp
      simp_rw [h1]
      have hswap : ∑ r : Fin D₂.dimD, ∑ s : Fin D₂.dimD,
            ((D₂.E r *ᵥ z) q * (D₂.E s *ᵥ y) q) • (L r x * L s x) =
          ∑ r : Fin D₂.dimD, ∑ s : Fin D₂.dimD,
            ((D₂.E r *ᵥ y) q * (D₂.E s *ᵥ z) q) • (L s x * L r x) := by
        rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun r _ => Finset.sum_congr rfl fun s _ => by rw [mul_comm]
      rw [hswap, ← Finset.sum_sub_distrib]
      refine Finset.sum_congr rfl fun r _ => ?_
      rw [← Finset.sum_sub_distrib]
      refine Finset.sum_congr rfl fun s _ => by rw [smul_sub]
    simp_rw [hq_eq]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun r _ => ?_
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun s _ => ?_
    rw [← Finset.sum_smul]
    rfl
  let Gmat : Fin D₂.dimD → Fin D₂.dimD → ℝ := fun r s => dotProduct (L r x *ᵥ u) (L s x *ᵥ u)
  have hZ_T : ∀ y z (j j' : Fin n), getT (Z y z) j j' =
      -∑ r : Fin D₂.dimD, ∑ s : Fin D₂.dimD,
        Gmat r s * ((D₂.E r *ᵥ y) j * (D₂.E s *ᵥ z) j' - (D₂.E s *ᵥ z) j * (D₂.E r *ᵥ y) j') := by
    intro y z j j'
    obtain ⟨hRX, hSX, hTX, hCX⟩ := hW_STC y
    obtain ⟨hRY, hSY, hTY, hCY⟩ := hW_STC z
    have hRZ := lieAlg_tangentRels hStates (hZ_lie y z)
    rw [WSub_bracket_getT_of_unit hRX hSX hTX hCX hRY hSY hTY hCY hRZ (hZ_VC y z).2 hu_unit j j',
      hVu0 y, hVu0 z, Matrix.zero_mul, sub_self, Matrix.zero_apply, add_zero]
    simp_rw [hU_repr, Matrix.sum_mulVec, Matrix.smul_mulVec, sum_dotProduct, dotProduct_sum,
      smul_dotProduct, dotProduct_smul, smul_eq_mul]
    have heval : ∀ (r : Fin D₂.dimD) (v : Fin n → ℝ) (k : Fin n),
        dotProduct (Pi.single k (1 : ℝ)) (D₂.E r *ᵥ v) = (D₂.E r *ᵥ v) k := fun r v k => by simp
    simp_rw [heval]
    have hswap : ∑ r : Fin D₂.dimD, ∑ s : Fin D₂.dimD,
        (D₂.E r *ᵥ z) j * ((D₂.E s *ᵥ y) j' * dotProduct (L r x *ᵥ u) (L s x *ᵥ u)) =
        ∑ r : Fin D₂.dimD, ∑ s : Fin D₂.dimD,
        Gmat r s * ((D₂.E s *ᵥ z) j * (D₂.E r *ᵥ y) j') := by
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun r _ => Finset.sum_congr rfl fun s _ => ?_
      dsimp only [Gmat]; rw [dotProduct_comm]; ring
    rw [hswap, ← Finset.sum_neg_distrib]
    rw [← Finset.sum_add_distrib]
    conv_rhs => rw [← Finset.sum_neg_distrib]
    refine Finset.sum_congr rfl fun r _ => ?_
    rw [← Finset.sum_neg_distrib, ← Finset.sum_add_distrib]
    conv_rhs => rw [← Finset.sum_neg_distrib]
    refine Finset.sum_congr rfl fun s _ => ?_
    dsimp only [Gmat]; ring
  -- Now take M skew, commuting with D₂, trace-orthogonal to D₂
  intro M hMskew hMcomm hMtr
  let WM : Matrix (JointIndex m n) (JointIndex m n) ℝ :=
    ∑ a : Fin n, ∑ b : Fin n, M a b • Z (Pi.single a 1) (Pi.single b 1)
  have hWM_lie : WM ∈ lieAlg (matrices G) :=
    (lieAlgSubmodule hG).sum_mem fun a _ => (lieAlgSubmodule hG).sum_mem fun b _ =>
      (lieAlgSubmodule hG).smul_mem _ (hZ_lie _ _)
  have hWM_U : getU WM = 0 := by
    apply LinearMap.ext; intro y; ext i i'
    simp only [WM, getU, LinearMap.coe_mk, AddHom.coe_mk, Matrix.of_apply, LinearMap.zero_apply,
      Matrix.zero_apply, Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul, Finset.mul_sum]
    rw [Finset.sum_comm]
    refine Finset.sum_eq_zero fun a _ => ?_
    rw [Finset.sum_comm]
    refine Finset.sum_eq_zero fun b _ => ?_
    have h0 := congrFun (congrFun (congrArg (fun f => f y) (hZ_U (Pi.single a 1) (Pi.single b 1))) i) i'
    simp only [getU, LinearMap.coe_mk, AddHom.coe_mk, Matrix.of_apply, LinearMap.zero_apply,
      Matrix.zero_apply] at h0
    have : ∑ j : Fin n, y j * (M a b * Z (Pi.single a 1) (Pi.single b 1) (some i, none) (some i', some j)) =
        M a b * ∑ j : Fin n, y j * Z (Pi.single a 1) (Pi.single b 1) (some i, none) (some i', some j) := by
      rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun j _ => by ring
    rw [this, h0, mul_zero]
  have ⟨hWM_V, hWM_C⟩ := getV_and_getC_eq_zero_of_getU_eq_zero hm hStates hWM_lie hWM_U
  have hWM_S : getS WM = 0 := by
    ext i i'
    simp only [WM, getS, Matrix.of_apply, Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul,
      Matrix.zero_apply]
    have hstep : ∀ a b : Fin n, Z (Pi.single a 1) (Pi.single b 1) (some i, none) (some i', none) =
        getS (Z (Pi.single a 1) (Pi.single b 1)) i i' := fun _ _ => rfl
    simp_rw [hstep, hZ_S, Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul, Finset.mul_sum]
    -- Move sums over r, s outside a, b
    trans ∑ r : Fin D₂.dimD, ∑ s : Fin D₂.dimD,
        (∑ a : Fin n, ∑ b : Fin n, M a b * dotProduct (D₂.E r *ᵥ Pi.single a 1) (D₂.E s *ᵥ Pi.single b 1)) *
          (L r x * L s x - L s x * L r x) i i'
    · rw [Finset.sum_comm]
      trans ∑ b : Fin n, ∑ r : Fin D₂.dimD, ∑ s : Fin D₂.dimD, ∑ a : Fin n,
          M a b * (dotProduct (D₂.E r *ᵥ Pi.single a 1) (D₂.E s *ᵥ Pi.single b 1) *
            (L r x * L s x - L s x * L r x) i i')
      · refine Finset.sum_congr rfl fun b _ => ?_
        rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun r _ => Finset.sum_comm
      · rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun r _ => ?_
        rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun s _ => ?_
        rw [Finset.sum_mul]
        rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun a _ => ?_
        rw [Finset.sum_mul]
        refine Finset.sum_congr rfl fun b _ => by ring
    · refine Finset.sum_eq_zero fun r _ => Finset.sum_eq_zero fun s _ => ?_
      have htr0 : ∑ a : Fin n, ∑ b : Fin n, M a b *
          dotProduct (D₂.E r *ᵥ Pi.single a 1) (D₂.E s *ᵥ Pi.single b 1) = 0 := by
        have htr : ∑ a : Fin n, ∑ b : Fin n, M a b *
            dotProduct (D₂.E r *ᵥ Pi.single a 1) (D₂.E s *ᵥ Pi.single b 1) =
            -Matrix.trace (M * ((D₂.E r)ᵀ * D₂.E s)) := by
          have h1 : Matrix.trace (Mᵀ * ((D₂.E r)ᵀ * D₂.E s)) =
              ∑ a : Fin n, ∑ b : Fin n, M a b *
                dotProduct (D₂.E r *ᵥ Pi.single a 1) (D₂.E s *ᵥ Pi.single b 1) := by
            have hms : ∀ (A : Matrix (Fin n) (Fin n) ℝ) (a q : Fin n),
                (A *ᵥ Pi.single a 1) q = A q a := fun A a q => by
              simp [Matrix.mulVec, dotProduct, Pi.single_apply]
            simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, Matrix.transpose_apply,
              dotProduct, hms]
            rw [Finset.sum_comm]
          rw [← h1, hMskew, Matrix.neg_mul, Matrix.trace_neg]
        rw [htr, hMtr _ (commutant_mul_mem (commutant_transpose_mem hH₂ (D₂.E_mem r)) (D₂.E_mem s)),
          neg_zero]
      rw [htr0, zero_mul]
  let c : ℝ := -(2 * ∑ r : Fin D₂.dimD, Gmat r r)
  have hc_ne : c ≠ 0 := by
    have hpos : 0 < ∑ r : Fin D₂.dimD, Gmat r r :=
      Finset.sum_pos' (fun r _ => Finset.sum_nonneg fun _ _ => mul_self_nonneg _)
        ⟨r0, Finset.mem_univ _, dotProduct_self_pos_of_ne_zero hLxu_ne⟩
    dsimp only [c]; linarith
  have hWM_T : getT WM = c • M := by
    ext j j'
    simp only [WM, getT, Matrix.of_apply, Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul]
    have hstep : ∀ a b : Fin n, Z (Pi.single a 1) (Pi.single b 1) (none, some j) (none, some j') =
        getT (Z (Pi.single a 1) (Pi.single b 1)) j j' := fun _ _ => rfl
    simp_rw [hstep, hZ_T, mul_neg, Finset.sum_neg_distrib, Finset.mul_sum]
    have hpull : -(∑ a : Fin n, ∑ b : Fin n, ∑ r : Fin D₂.dimD, ∑ s : Fin D₂.dimD,
          M a b * (Gmat r s * ((D₂.E r *ᵥ Pi.single a 1) j * (D₂.E s *ᵥ Pi.single b 1) j' -
            (D₂.E s *ᵥ Pi.single b 1) j * (D₂.E r *ᵥ Pi.single a 1) j'))) =
        -∑ r : Fin D₂.dimD, ∑ s : Fin D₂.dimD, Gmat r s *
          ((D₂.E r * M * (D₂.E s)ᵀ + D₂.E s * M * (D₂.E r)ᵀ) j j') := by
      congr 1
      trans ∑ r : Fin D₂.dimD, ∑ s : Fin D₂.dimD, ∑ a : Fin n, ∑ b : Fin n,
          Gmat r s * ((D₂.E r j a * M a b * D₂.E s j' b) - (D₂.E s j b * M a b * D₂.E r j' a))
      · rw [Finset.sum_comm]
        trans ∑ b : Fin n, ∑ r : Fin D₂.dimD, ∑ s : Fin D₂.dimD, ∑ a : Fin n,
            M a b * (Gmat r s * ((D₂.E r *ᵥ Pi.single a 1) j * (D₂.E s *ᵥ Pi.single b 1) j' -
              (D₂.E s *ᵥ Pi.single b 1) j * (D₂.E r *ᵥ Pi.single a 1) j'))
        · refine Finset.sum_congr rfl fun b _ => ?_
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun r _ => Finset.sum_comm
        · rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun r _ => ?_
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun s _ => ?_
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun b _ => by
            have hms : ∀ (A : Matrix (Fin n) (Fin n) ℝ) (k q : Fin n),
                (A *ᵥ Pi.single k 1) q = A q k := fun A k q => by
              simp [Matrix.mulVec, dotProduct, Pi.single_apply]
            simp only [hms]; ring
      · refine Finset.sum_congr rfl fun r _ => Finset.sum_congr rfl fun s _ => ?_
        have hMba : ∀ a b, -(D₂.E s j b * M a b * D₂.E r j' a) = D₂.E s j b * M b a * D₂.E r j' a := by
          intro a b
          have h := congrFun (congrFun hMskew b) a
          simp only [Matrix.transpose_apply, Matrix.neg_apply] at h
          rw [h]; ring
        have hmat : (D₂.E r * M * (D₂.E s)ᵀ + D₂.E s * M * (D₂.E r)ᵀ) j j' =
            ∑ a : Fin n, ∑ b : Fin n,
              (D₂.E r j a * M a b * D₂.E s j' b + D₂.E s j b * M b a * D₂.E r j' a) := by
          simp only [Matrix.add_apply, Matrix.mul_apply, Matrix.transpose_apply, Finset.sum_mul,
            Finset.sum_add_distrib]
          congr 1
          exact Finset.sum_comm
        rw [hmat, Finset.mul_sum]
        refine Finset.sum_congr rfl fun a _ => ?_
        rw [Finset.mul_sum]
        refine Finset.sum_congr rfl fun b _ => ?_
        rw [sub_eq_add_neg, hMba a b]
    rw [hpull]
    have hanticomm : ∀ r s : Fin D₂.dimD,
        D₂.E r * M * (D₂.E s)ᵀ + D₂.E s * M * (D₂.E r)ᵀ = (if r = s then (2 : ℝ) else 0) • M := by
      intro r s
      have hc1 := hMcomm (D₂.E s)ᵀ (commutant_transpose_mem hH₂ (D₂.E_mem s))
      have hc2 := hMcomm (D₂.E r)ᵀ (commutant_transpose_mem hH₂ (D₂.E_mem r))
      calc D₂.E r * M * (D₂.E s)ᵀ + D₂.E s * M * (D₂.E r)ᵀ
        = D₂.E r * ((D₂.E s)ᵀ * M) + D₂.E s * ((D₂.E r)ᵀ * M) := by
            rw [Matrix.mul_assoc, hc1, Matrix.mul_assoc, hc2]
        _ = (D₂.E r * (D₂.E s)ᵀ + D₂.E s * (D₂.E r)ᵀ) * M := by
            simp only [Matrix.add_mul, Matrix.mul_assoc]
        _ = ((if r = s then (2 : ℝ) else 0) • (1 : Matrix (Fin n) (Fin n) ℝ)) * M := by
            rw [D₂.E_orth_right r s]
        _ = (if r = s then (2 : ℝ) else 0) • M := by rw [Matrix.smul_mul, one_mul]
    simp_rw [hanticomm, Matrix.smul_apply, smul_eq_mul]
    have hdiag : ∀ r : Fin D₂.dimD,
        ∑ s : Fin D₂.dimD, Gmat r s * ((if r = s then (2 : ℝ) else 0) * M j j') =
          Gmat r r * (2 * M j j') := fun r => by
      rw [Finset.sum_eq_single r]
      · simp
      · intro s _ hsr; simp [Ne.symm hsr]
      · intro h; exact absurd (Finset.mem_univ _) h
    simp_rw [hdiag, ← Finset.sum_mul]
    dsimp only [c]; ring
  have hscaled : c⁻¹ • WM ∈ lieAlg (matrices G) := smul_mem_lieAlg hG c⁻¹ hWM_lie
  have hR := lieAlg_tangentRels hStates hscaled
  have hU0 : getU (c⁻¹ • WM) = 0 := by
    apply LinearMap.ext; intro y; ext i i'
    have h0 := congrFun (congrFun (congrArg (fun f => f y) hWM_U) i) i'
    simp only [getU, LinearMap.coe_mk, AddHom.coe_mk, Matrix.of_apply, LinearMap.zero_apply,
      Matrix.zero_apply, Matrix.smul_apply, smul_eq_mul] at h0 ⊢
    have : ∑ j : Fin n, y j * (c⁻¹ * WM (some i, none) (some i', some j)) =
        c⁻¹ * ∑ j : Fin n, y j * WM (some i, none) (some i', some j) := by
      rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun j _ => by ring
    rw [this, h0, mul_zero]
  have ⟨hV0, hC0⟩ := getV_and_getC_eq_zero_of_getU_eq_zero hm hStates hscaled hU0
  have hS0 : getS (c⁻¹ • WM) = 0 := by
    ext i i'
    have h0 := congrFun (congrFun hWM_S i) i'
    simp only [getS, Matrix.of_apply, Matrix.smul_apply, smul_eq_mul, Matrix.zero_apply] at h0 ⊢
    rw [h0, mul_zero]
  have hTM : getT (c⁻¹ • WM) = M := by
    ext j j'
    have h0 := congrFun (congrFun hWM_T j) j'
    simp only [getT, Matrix.of_apply, Matrix.smul_apply, smul_eq_mul] at h0 ⊢
    rw [h0]; field_simp [hc_ne]
  have heq := hR.eq_local_of_UVC_zero hU0 hV0 hC0
  rw [hS0, hTM] at heq
  have hzero_left : kron (blockDiag0 (0 : Matrix (Fin m) (Fin m) ℝ))
      (1 : Matrix (BallIndex n) (BallIndex n) ℝ) = 0 := by
    ext ⟨a₁, b₁⟩ ⟨a₂, b₂⟩; cases a₁ <;> cases a₂ <;> simp [kron, blockDiag0]
  rw [hzero_left, zero_add] at heq
  exact heq ▸ hscaled

lemma bracket_generates_local_A {m n : ℕ} (hm : 2 ≤ m) (hn : 2 ≤ n)
    {HA : Subgroup (Reversible (BallIndex m))} {HB : Subgroup (Reversible (BallIndex n))}
    (hA : BallDynamics m HA) (hB : BallDynamics n HB)
    {G : Subgroup (Reversible (JointIndex m n))}
    {states : Set (JointIndex m n → ℝ)}
    (hGCompact : IsCompact (matrices G))
    (hLocal : ContainsLocalDynamics HA HB G)
    (hStates : AdmissibleComposite G states)
    {H₁ : Set (Matrix (Fin m) (Fin m) ℝ)} {H₂ : Set (Matrix (Fin n) (Fin n) ℝ)}
    (hH₁ : IsTransitiveOrthGroup m H₁) (hH₂ : IsTransitiveOrthGroup n H₂)
    (D₁ : CommutantDecomp m H₁) (D₂ : CommutantDecomp n H₂)
    (hk₂ : 2 ≤ D₂.k)
    (hKron : ∀ OA ∈ H₁, ∀ OB ∈ H₂, kron (blockDiag1 OA) (blockDiag1 OB) ∈ matrices G)
    (hWne : WSub (matrices_isClosedMatGroup hGCompact) ≠ ⊥) :
    ∀ M : Matrix (Fin m) (Fin m) ℝ,
      Mᵀ = -M →
      (∀ f ∈ commutant H₁, M * f = f * M) →
      (∀ f ∈ commutant H₁, Matrix.trace (M * f) = 0) →
      kron (blockDiag0 M) (1 : Matrix (BallIndex n) (BallIndex n) ℝ) ∈ lieAlg (matrices G) := by
  have hG := matrices_isClosedMatGroup hGCompact
  obtain ⟨Φ, hΦ_mem, hΦ_ne, hΦ_eq⟩ :=
    exists_equivariant_bilinear hn hH₁ hH₂ hG hStates hKron hWne
  obtain ⟨L, K, _, _, hU_repr, _, hK_skew, _, hV_repr, ⟨p0, hKp0_ne⟩⟩ :=
    equivariant_bilinear_decomp hm hn hH₁ hH₂ D₁ D₂ hG hStates Φ hΦ_mem hΦ_ne hΦ_eq
  obtain ⟨y, v, _, hv_unit, hv_orth, hKyv_ne⟩ :=
    exists_nonzero_perp_of_k_ge_two hn hH₂ D₂ hk₂ (K p0) (hK_skew p0) hKp0_ne
  have hW_STC : ∀ x : Fin m → ℝ,
      TangentRels (Φ x y) ∧ getS (Φ x y) = 0 ∧ getT (Φ x y) = 0 ∧ getC (Φ x y) = 0 := fun x =>
    ⟨lieAlg_tangentRels hStates (hΦ_mem x y).1,
     WSub_getS_eq_zero hn hB hG hLocal (hΦ_mem x y),
     WSub_getT_eq_zero hm hn hA hG hLocal hStates (hΦ_mem x y),
     WSub_getC_eq_zero hm hn hA hB hGCompact hLocal hStates (hΦ_mem x y)⟩
  have hUv0 : ∀ x : Fin m → ℝ, getU (Φ x y) v = 0 := fun x => by
    rw [hU_repr]
    refine Finset.sum_eq_zero fun r _ => ?_
    have := hv_orth (D₂.E r) (D₂.E_mem r)
    rw [dotProduct_comm] at this
    rw [this, zero_smul]
  let Z : (Fin m → ℝ) → (Fin m → ℝ) → Matrix (JointIndex m n) (JointIndex m n) ℝ :=
    fun x w => Φ x y * Φ w y - Φ w y * Φ x y
  have hZ_lie : ∀ x w, Z x w ∈ lieAlg (matrices G) := fun x w =>
    bracket_mem_lieAlg hG (hΦ_mem x y).1 (hΦ_mem w y).1
  have hZ_U : ∀ x w, getU (Z x w) = 0 := fun x w => by
    obtain ⟨hRX, hSX, hTX, hCX⟩ := hW_STC x
    obtain ⟨hRY, hSY, hTY, hCY⟩ := hW_STC w
    exact WSub_bracket_getU_eq_zero hRX hSX hTX hCX hRY hSY hTY hCY
  have hZ_VC : ∀ x w, getV (Z x w) = 0 ∧ getC (Z x w) = 0 := fun x w =>
    getV_and_getC_eq_zero_of_getU_eq_zero hm hStates (hZ_lie x w) (hZ_U x w)
  have hZ_T : ∀ x w, getT (Z x w) =
      ∑ p : Fin D₁.dimD, ∑ q : Fin D₁.dimD,
        dotProduct (D₁.E p *ᵥ x) (D₁.E q *ᵥ w) • (K p y * K q y - K q y * K p y) := by
    intro x w
    obtain ⟨hRX, _, hTX, _⟩ := hW_STC x
    obtain ⟨hRY, _, hTY, _⟩ := hW_STC w
    rw [WSub_bracket_getT hRX hTX hRY hTY]
    have hi_eq : ∀ i : Fin m,
        getV (Φ x y) (Pi.single i 1) * getV (Φ w y) (Pi.single i 1) -
        getV (Φ w y) (Pi.single i 1) * getV (Φ x y) (Pi.single i 1) =
        ∑ p : Fin D₁.dimD, ∑ q : Fin D₁.dimD,
          ((D₁.E p *ᵥ x) i * (D₁.E q *ᵥ w) i) • (K p y * K q y - K q y * K p y) := by
      intro i
      rw [hV_repr, hV_repr]
      simp_rw [Matrix.sum_mul, Matrix.mul_sum, Matrix.smul_mul, Matrix.mul_smul, smul_smul]
      have h1 : ∀ (p : Fin D₁.dimD) (z : Fin m → ℝ),
          dotProduct (Pi.single i (1 : ℝ)) (D₁.E p *ᵥ z) = (D₁.E p *ᵥ z) i := fun _ _ => by simp
      simp_rw [h1]
      have hswap : ∑ p : Fin D₁.dimD, ∑ q : Fin D₁.dimD,
            ((D₁.E p *ᵥ w) i * (D₁.E q *ᵥ x) i) • (K p y * K q y) =
          ∑ p : Fin D₁.dimD, ∑ q : Fin D₁.dimD,
            ((D₁.E p *ᵥ x) i * (D₁.E q *ᵥ w) i) • (K q y * K p y) := by
        rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun p _ => Finset.sum_congr rfl fun q _ => by rw [mul_comm]
      rw [hswap, ← Finset.sum_sub_distrib]
      refine Finset.sum_congr rfl fun p _ => ?_
      rw [← Finset.sum_sub_distrib]
      refine Finset.sum_congr rfl fun q _ => by rw [smul_sub]
    simp_rw [hi_eq]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun p _ => ?_
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun q _ => ?_
    rw [← Finset.sum_smul]
    rfl
  let Gmat : Fin D₁.dimD → Fin D₁.dimD → ℝ := fun p q => dotProduct (K p y *ᵥ v) (K q y *ᵥ v)
  have hZ_S : ∀ x w (i i' : Fin m), getS (Z x w) i i' =
      -∑ p : Fin D₁.dimD, ∑ q : Fin D₁.dimD,
        Gmat p q * ((D₁.E p *ᵥ x) i * (D₁.E q *ᵥ w) i' - (D₁.E q *ᵥ w) i * (D₁.E p *ᵥ x) i') := by
    intro x w i i'
    obtain ⟨hRX, hSX, hTX, hCX⟩ := hW_STC x
    obtain ⟨hRY, hSY, hTY, hCY⟩ := hW_STC w
    have hRZ := lieAlg_tangentRels hStates (hZ_lie x w)
    rw [WSub_bracket_getS_of_unit hRX hSX hTX hCX hRY hSY hTY hCY hRZ (hZ_VC x w).2 hv_unit i i',
      hUv0 x, hUv0 w, Matrix.zero_mul, sub_self, Matrix.zero_apply, add_zero]
    simp_rw [hV_repr, Matrix.sum_mulVec, Matrix.smul_mulVec, sum_dotProduct, dotProduct_sum,
      smul_dotProduct, dotProduct_smul, smul_eq_mul]
    have heval : ∀ (p : Fin D₁.dimD) (z : Fin m → ℝ) (k : Fin m),
        dotProduct (Pi.single k (1 : ℝ)) (D₁.E p *ᵥ z) = (D₁.E p *ᵥ z) k := fun p z k => by simp
    simp_rw [heval]
    have hswap : ∑ p : Fin D₁.dimD, ∑ q : Fin D₁.dimD,
        (D₁.E p *ᵥ w) i * ((D₁.E q *ᵥ x) i' * dotProduct (K p y *ᵥ v) (K q y *ᵥ v)) =
        ∑ p : Fin D₁.dimD, ∑ q : Fin D₁.dimD,
        Gmat p q * ((D₁.E q *ᵥ w) i * (D₁.E p *ᵥ x) i') := by
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun p _ => Finset.sum_congr rfl fun q _ => ?_
      dsimp only [Gmat]; rw [dotProduct_comm]; ring
    rw [hswap, ← Finset.sum_neg_distrib, ← Finset.sum_add_distrib]
    conv_rhs => rw [← Finset.sum_neg_distrib]
    refine Finset.sum_congr rfl fun p _ => ?_
    rw [← Finset.sum_neg_distrib, ← Finset.sum_add_distrib]
    conv_rhs => rw [← Finset.sum_neg_distrib]
    refine Finset.sum_congr rfl fun q _ => ?_
    dsimp only [Gmat]; ring
  intro M hMskew hMcomm hMtr
  let WM : Matrix (JointIndex m n) (JointIndex m n) ℝ :=
    ∑ a : Fin m, ∑ b : Fin m, M a b • Z (Pi.single a 1) (Pi.single b 1)
  have hWM_lie : WM ∈ lieAlg (matrices G) :=
    (lieAlgSubmodule hG).sum_mem fun a _ => (lieAlgSubmodule hG).sum_mem fun b _ =>
      (lieAlgSubmodule hG).smul_mem _ (hZ_lie _ _)
  have hWM_U : getU WM = 0 := by
    apply LinearMap.ext; intro z; ext i i'
    simp only [WM, getU, LinearMap.coe_mk, AddHom.coe_mk, Matrix.of_apply, LinearMap.zero_apply,
      Matrix.zero_apply, Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul, Finset.mul_sum]
    rw [Finset.sum_comm]
    refine Finset.sum_eq_zero fun a _ => ?_
    rw [Finset.sum_comm]
    refine Finset.sum_eq_zero fun b _ => ?_
    have h0 := congrFun (congrFun (congrArg (fun f => f z) (hZ_U (Pi.single a 1) (Pi.single b 1))) i) i'
    simp only [getU, LinearMap.coe_mk, AddHom.coe_mk, Matrix.of_apply, LinearMap.zero_apply,
      Matrix.zero_apply] at h0
    have : ∑ j : Fin n, z j * (M a b * Z (Pi.single a 1) (Pi.single b 1) (some i, none) (some i', some j)) =
        M a b * ∑ j : Fin n, z j * Z (Pi.single a 1) (Pi.single b 1) (some i, none) (some i', some j) := by
      rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun j _ => by ring
    rw [this, h0, mul_zero]
  have ⟨hWM_V, hWM_C⟩ := getV_and_getC_eq_zero_of_getU_eq_zero hm hStates hWM_lie hWM_U
  have hWM_T : getT WM = 0 := by
    ext j j'
    simp only [WM, getT, Matrix.of_apply, Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul,
      Matrix.zero_apply]
    have hstep : ∀ a b : Fin m, Z (Pi.single a 1) (Pi.single b 1) (none, some j) (none, some j') =
        getT (Z (Pi.single a 1) (Pi.single b 1)) j j' := fun _ _ => rfl
    simp_rw [hstep, hZ_T, Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul, Finset.mul_sum]
    trans ∑ p : Fin D₁.dimD, ∑ q : Fin D₁.dimD,
        (∑ a : Fin m, ∑ b : Fin m, M a b * dotProduct (D₁.E p *ᵥ Pi.single a 1) (D₁.E q *ᵥ Pi.single b 1)) *
          (K p y * K q y - K q y * K p y) j j'
    · rw [Finset.sum_comm]
      trans ∑ b : Fin m, ∑ p : Fin D₁.dimD, ∑ q : Fin D₁.dimD, ∑ a : Fin m,
          M a b * (dotProduct (D₁.E p *ᵥ Pi.single a 1) (D₁.E q *ᵥ Pi.single b 1) *
            (K p y * K q y - K q y * K p y) j j')
      · refine Finset.sum_congr rfl fun b _ => ?_
        rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun p _ => Finset.sum_comm
      · rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun p _ => ?_
        rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun q _ => ?_
        rw [Finset.sum_mul, Finset.sum_comm]
        refine Finset.sum_congr rfl fun a _ => ?_
        rw [Finset.sum_mul]
        refine Finset.sum_congr rfl fun b _ => by ring
    · refine Finset.sum_eq_zero fun p _ => Finset.sum_eq_zero fun q _ => ?_
      have htr0 : ∑ a : Fin m, ∑ b : Fin m, M a b *
          dotProduct (D₁.E p *ᵥ Pi.single a 1) (D₁.E q *ᵥ Pi.single b 1) = 0 := by
        have htr : ∑ a : Fin m, ∑ b : Fin m, M a b *
            dotProduct (D₁.E p *ᵥ Pi.single a 1) (D₁.E q *ᵥ Pi.single b 1) =
            -Matrix.trace (M * ((D₁.E p)ᵀ * D₁.E q)) := by
          have h1 : Matrix.trace (Mᵀ * ((D₁.E p)ᵀ * D₁.E q)) =
              ∑ a : Fin m, ∑ b : Fin m, M a b *
                dotProduct (D₁.E p *ᵥ Pi.single a 1) (D₁.E q *ᵥ Pi.single b 1) := by
            have hms : ∀ (A : Matrix (Fin m) (Fin m) ℝ) (a r : Fin m),
                (A *ᵥ Pi.single a 1) r = A r a := fun A a r => by
              simp [Matrix.mulVec, dotProduct, Pi.single_apply]
            simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, Matrix.transpose_apply,
              dotProduct, hms]
            rw [Finset.sum_comm]
          rw [← h1, hMskew, Matrix.neg_mul, Matrix.trace_neg]
        rw [htr, hMtr _ (commutant_mul_mem (commutant_transpose_mem hH₁ (D₁.E_mem p)) (D₁.E_mem q)),
          neg_zero]
      rw [htr0, zero_mul]
  let c : ℝ := -(2 * ∑ p : Fin D₁.dimD, Gmat p p)
  have hc_ne : c ≠ 0 := by
    have hpos : 0 < ∑ p : Fin D₁.dimD, Gmat p p :=
      Finset.sum_pos' (fun p _ => Finset.sum_nonneg fun _ _ => mul_self_nonneg _)
        ⟨p0, Finset.mem_univ _, dotProduct_self_pos_of_ne_zero hKyv_ne⟩
    dsimp only [c]; linarith
  have hWM_S : getS WM = c • M := by
    ext i i'
    simp only [WM, getS, Matrix.of_apply, Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul]
    have hstep : ∀ a b : Fin m, Z (Pi.single a 1) (Pi.single b 1) (some i, none) (some i', none) =
        getS (Z (Pi.single a 1) (Pi.single b 1)) i i' := fun _ _ => rfl
    simp_rw [hstep, hZ_S, mul_neg, Finset.sum_neg_distrib, Finset.mul_sum]
    have hpull : -(∑ a : Fin m, ∑ b : Fin m, ∑ p : Fin D₁.dimD, ∑ q : Fin D₁.dimD,
          M a b * (Gmat p q * ((D₁.E p *ᵥ Pi.single a 1) i * (D₁.E q *ᵥ Pi.single b 1) i' -
            (D₁.E q *ᵥ Pi.single b 1) i * (D₁.E p *ᵥ Pi.single a 1) i'))) =
        -∑ p : Fin D₁.dimD, ∑ q : Fin D₁.dimD, Gmat p q *
          ((D₁.E p * M * (D₁.E q)ᵀ + D₁.E q * M * (D₁.E p)ᵀ) i i') := by
      congr 1
      trans ∑ p : Fin D₁.dimD, ∑ q : Fin D₁.dimD, ∑ a : Fin m, ∑ b : Fin m,
          Gmat p q * ((D₁.E p i a * M a b * D₁.E q i' b) - (D₁.E q i b * M a b * D₁.E p i' a))
      · rw [Finset.sum_comm]
        trans ∑ b : Fin m, ∑ p : Fin D₁.dimD, ∑ q : Fin D₁.dimD, ∑ a : Fin m,
            M a b * (Gmat p q * ((D₁.E p *ᵥ Pi.single a 1) i * (D₁.E q *ᵥ Pi.single b 1) i' -
              (D₁.E q *ᵥ Pi.single b 1) i * (D₁.E p *ᵥ Pi.single a 1) i'))
        · refine Finset.sum_congr rfl fun b _ => ?_
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun p _ => Finset.sum_comm
        · rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun p _ => ?_
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun q _ => ?_
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun b _ => by
            have hms : ∀ (A : Matrix (Fin m) (Fin m) ℝ) (k r : Fin m),
                (A *ᵥ Pi.single k 1) r = A r k := fun A k r => by
              simp [Matrix.mulVec, dotProduct, Pi.single_apply]
            simp only [hms]; ring
      · refine Finset.sum_congr rfl fun p _ => Finset.sum_congr rfl fun q _ => ?_
        have hMba : ∀ a b, -(D₁.E q i b * M a b * D₁.E p i' a) = D₁.E q i b * M b a * D₁.E p i' a := by
          intro a b
          have h := congrFun (congrFun hMskew b) a
          simp only [Matrix.transpose_apply, Matrix.neg_apply] at h
          rw [h]; ring
        have hmat : (D₁.E p * M * (D₁.E q)ᵀ + D₁.E q * M * (D₁.E p)ᵀ) i i' =
            ∑ a : Fin m, ∑ b : Fin m,
              (D₁.E p i a * M a b * D₁.E q i' b + D₁.E q i b * M b a * D₁.E p i' a) := by
          simp only [Matrix.add_apply, Matrix.mul_apply, Matrix.transpose_apply, Finset.sum_mul,
            Finset.sum_add_distrib]
          congr 1
          exact Finset.sum_comm
        rw [hmat, Finset.mul_sum]
        refine Finset.sum_congr rfl fun a _ => ?_
        rw [Finset.mul_sum]
        refine Finset.sum_congr rfl fun b _ => ?_
        rw [sub_eq_add_neg, hMba a b]
    rw [hpull]
    have hanticomm : ∀ p q : Fin D₁.dimD,
        D₁.E p * M * (D₁.E q)ᵀ + D₁.E q * M * (D₁.E p)ᵀ = (if p = q then (2 : ℝ) else 0) • M := by
      intro p q
      have hc1 := hMcomm (D₁.E q)ᵀ (commutant_transpose_mem hH₁ (D₁.E_mem q))
      have hc2 := hMcomm (D₁.E p)ᵀ (commutant_transpose_mem hH₁ (D₁.E_mem p))
      calc D₁.E p * M * (D₁.E q)ᵀ + D₁.E q * M * (D₁.E p)ᵀ
        = D₁.E p * ((D₁.E q)ᵀ * M) + D₁.E q * ((D₁.E p)ᵀ * M) := by
            rw [Matrix.mul_assoc, hc1, Matrix.mul_assoc, hc2]
        _ = (D₁.E p * (D₁.E q)ᵀ + D₁.E q * (D₁.E p)ᵀ) * M := by
            simp only [Matrix.add_mul, Matrix.mul_assoc]
        _ = ((if p = q then (2 : ℝ) else 0) • (1 : Matrix (Fin m) (Fin m) ℝ)) * M := by
            rw [D₁.E_orth_right p q]
        _ = (if p = q then (2 : ℝ) else 0) • M := by rw [Matrix.smul_mul, one_mul]
    simp_rw [hanticomm, Matrix.smul_apply, smul_eq_mul]
    have hdiag : ∀ p : Fin D₁.dimD,
        ∑ q : Fin D₁.dimD, Gmat p q * ((if p = q then (2 : ℝ) else 0) * M i i') =
          Gmat p p * (2 * M i i') := fun p => by
      rw [Finset.sum_eq_single p]
      · simp
      · intro q _ hqp; simp [Ne.symm hqp]
      · intro h; exact absurd (Finset.mem_univ _) h
    simp_rw [hdiag, ← Finset.sum_mul]
    dsimp only [c]; ring
  have hscaled : c⁻¹ • WM ∈ lieAlg (matrices G) := smul_mem_lieAlg hG c⁻¹ hWM_lie
  have hR := lieAlg_tangentRels hStates hscaled
  have hU0 : getU (c⁻¹ • WM) = 0 := by
    apply LinearMap.ext; intro z; ext i i'
    have h0 := congrFun (congrFun (congrArg (fun f => f z) hWM_U) i) i'
    simp only [getU, LinearMap.coe_mk, AddHom.coe_mk, Matrix.of_apply, LinearMap.zero_apply,
      Matrix.zero_apply, Matrix.smul_apply, smul_eq_mul] at h0 ⊢
    have : ∑ j : Fin n, z j * (c⁻¹ * WM (some i, none) (some i', some j)) =
        c⁻¹ * ∑ j : Fin n, z j * WM (some i, none) (some i', some j) := by
      rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun j _ => by ring
    rw [this, h0, mul_zero]
  have ⟨hV0, hC0⟩ := getV_and_getC_eq_zero_of_getU_eq_zero hm hStates hscaled hU0
  have hT0 : getT (c⁻¹ • WM) = 0 := by
    ext j j'
    have h0 := congrFun (congrFun hWM_T j) j'
    simp only [getT, Matrix.of_apply, Matrix.smul_apply, smul_eq_mul, Matrix.zero_apply] at h0 ⊢
    rw [h0, mul_zero]
  have hSM : getS (c⁻¹ • WM) = M := by
    ext i i'
    have h0 := congrFun (congrFun hWM_S i) i'
    simp only [getS, Matrix.of_apply, Matrix.smul_apply, smul_eq_mul] at h0 ⊢
    rw [h0]; field_simp [hc_ne]
  have heq := hR.eq_local_of_UVC_zero hU0 hV0 hC0
  rw [hSM, hT0] at heq
  have hzero_right : kron (1 : Matrix (BallIndex m) (BallIndex m) ℝ)
      (blockDiag0 (0 : Matrix (Fin n) (Fin n) ℝ)) = 0 := by
    ext ⟨a₁, b₁⟩ ⟨a₂, b₂⟩; cases b₁ <;> cases b₂ <;> simp [kron, blockDiag0]
  rw [hzero_right, add_zero] at heq
  exact heq ▸ hscaled

end BracketGeneration

end PC007068Kill

end

section
open scoped BigOperators Matrix
open PC007068 PC007068Lie PC007068Comm PC007068Core PC007068Kill

namespace PC007068Final

/-! ## Section 8A: Sign-Flip and Even-Sign-Character Kills -/

lemma neg_one_left_kills_W {m n : ℕ} (hn : 2 ≤ n)
    {G : Subgroup (Reversible (JointIndex m n))}
    {states : Set (JointIndex m n → ℝ)}
    (hG : IsClosedMatGroup (matrices G)) (hStates : AdmissibleComposite G states)
    (hneg : kron (blockDiag1 (-1 : Matrix (Fin m) (Fin m) ℝ))
      (1 : Matrix (BallIndex n) (BallIndex n) ℝ) ∈ matrices G) :
    WSub hG = ⊥ := by
  rw [Submodule.eq_bot_iff]
  intro X hX
  let g := kron (blockDiag1 (-1 : Matrix (Fin m) (Fin m) ℝ))
    (1 : Matrix (BallIndex n) (BallIndex n) ℝ)
  have hg_mem : kron (blockDiag1 (-1 : Matrix (Fin m) (Fin m) ℝ))
      (blockDiag1 (1 : Matrix (Fin n) (Fin n) ℝ)) ∈ matrices G := by
    rwa [blockDiag1_one]
  let Y := g * X * gᵀ
  have hY_W : Y ∈ WSub hG := by
    have h := WSub_ad_mem hG (by simp) (by simp) hg_mem hX
    rwa [blockDiag1_one] at h
  have hUeq : getU Y = getU X := by
    apply LinearMap.ext; intro y
    have hU := (conj_kron_getS_getT_getU_getV (-1 : Matrix (Fin m) (Fin m) ℝ)
      (1 : Matrix (Fin n) (Fin n) ℝ) X).2.2.1 y
    simpa [Y, g, blockDiag1_one, Matrix.transpose_one, Matrix.transpose_neg] using hU
  have hVeq : getV Y = -getV X := by
    apply LinearMap.ext; intro x
    have hV := (conj_kron_getS_getT_getU_getV (-1 : Matrix (Fin m) (Fin m) ℝ)
      (1 : Matrix (Fin n) (Fin n) ℝ) X).2.2.2 x
    simp only [blockDiag1_one, Matrix.transpose_one, Matrix.transpose_neg, one_mul, mul_one,
      Matrix.neg_mulVec, Matrix.one_mulVec, map_neg] at hV
    exact hV
  have hXY_W : X + Y ∈ WSub hG := (WSub hG).add_mem hX hY_W
  have hVXY : getV (X + Y) = 0 := by
    apply LinearMap.ext; intro x; ext j j'
    have h1 := congrFun (congrFun (congrArg (fun f => f x) hVeq) j) j'
    simp only [getV, LinearMap.coe_mk, AddHom.coe_mk, Matrix.of_apply, LinearMap.neg_apply,
      LinearMap.zero_apply, Matrix.neg_apply, Matrix.zero_apply, Matrix.add_apply, mul_add,
      Finset.sum_add_distrib] at h1 ⊢
    linarith
  have hXY0 : X + Y = 0 := WSub_getV_inj hn hG hStates hXY_W hVXY
  have hUX : getU X = 0 := by
    apply LinearMap.ext; intro y; ext i i'
    have h1 := congrFun (congrFun (congrArg (fun f => f y) hUeq) i) i'
    have h2 : Y = -X := eq_neg_of_add_eq_zero_right hXY0
    rw [h2] at h1
    simp only [getU, LinearMap.coe_mk, AddHom.coe_mk, Matrix.of_apply, LinearMap.zero_apply,
      Matrix.zero_apply, Matrix.neg_apply, mul_neg, Finset.sum_neg_distrib] at h1 ⊢
    linarith
  exact WSub_getU_inj hG hX hUX

lemma neg_one_right_kills_W {m n : ℕ} (hn : 2 ≤ n)
    {G : Subgroup (Reversible (JointIndex m n))}
    {states : Set (JointIndex m n → ℝ)}
    (hG : IsClosedMatGroup (matrices G)) (hStates : AdmissibleComposite G states)
    (hneg : kron (1 : Matrix (BallIndex m) (BallIndex m) ℝ)
      (blockDiag1 (-1 : Matrix (Fin n) (Fin n) ℝ)) ∈ matrices G) :
    WSub hG = ⊥ := by
  rw [Submodule.eq_bot_iff]
  intro X hX
  let g := kron (1 : Matrix (BallIndex m) (BallIndex m) ℝ)
    (blockDiag1 (-1 : Matrix (Fin n) (Fin n) ℝ))
  have hg_mem : kron (blockDiag1 (1 : Matrix (Fin m) (Fin m) ℝ))
      (blockDiag1 (-1 : Matrix (Fin n) (Fin n) ℝ)) ∈ matrices G := by
    rwa [blockDiag1_one]
  let Y := g * X * gᵀ
  have hY_W : Y ∈ WSub hG := by
    have h := WSub_ad_mem hG (by simp) (by simp) hg_mem hX
    rwa [blockDiag1_one] at h
  have hUeq : getU Y = -getU X := by
    apply LinearMap.ext; intro y
    have hU := (conj_kron_getS_getT_getU_getV (1 : Matrix (Fin m) (Fin m) ℝ)
      (-1 : Matrix (Fin n) (Fin n) ℝ) X).2.2.1 y
    simp only [blockDiag1_one, Matrix.transpose_one, Matrix.transpose_neg, one_mul, mul_one,
      Matrix.neg_mulVec, Matrix.one_mulVec, map_neg] at hU
    exact hU
  have hVeq : getV Y = getV X := by
    apply LinearMap.ext; intro x
    have hV := (conj_kron_getS_getT_getU_getV (1 : Matrix (Fin m) (Fin m) ℝ)
      (-1 : Matrix (Fin n) (Fin n) ℝ) X).2.2.2 x
    simpa [Y, g, blockDiag1_one, Matrix.transpose_one, Matrix.transpose_neg] using hV
  have hXY_W : X + Y ∈ WSub hG := (WSub hG).add_mem hX hY_W
  have hUXY : getU (X + Y) = 0 := by
    apply LinearMap.ext; intro y; ext i i'
    have h1 := congrFun (congrFun (congrArg (fun f => f y) hUeq) i) i'
    simp only [getU, LinearMap.coe_mk, AddHom.coe_mk, Matrix.of_apply, LinearMap.neg_apply,
      LinearMap.zero_apply, Matrix.neg_apply, Matrix.zero_apply, Matrix.add_apply, mul_add,
      Finset.sum_add_distrib] at h1 ⊢
    linarith
  have hXY0 : X + Y = 0 := WSub_getU_inj hG hXY_W hUXY
  have hVX : getV X = 0 := by
    apply LinearMap.ext; intro x; ext j j'
    have h1 := congrFun (congrFun (congrArg (fun f => f x) hVeq) j) j'
    have h2 : Y = -X := eq_neg_of_add_eq_zero_right hXY0
    rw [h2] at h1
    simp only [getV, LinearMap.coe_mk, AddHom.coe_mk, Matrix.of_apply, LinearMap.zero_apply,
      Matrix.zero_apply, Matrix.neg_apply, mul_neg, Finset.sum_neg_distrib] at h1 ⊢
    linarith
  exact WSub_getV_inj hn hG hStates hX hVX

def sgn (b : Bool) : ℝ := if b then -1 else 1

lemma sgn_mul_sgn (b₁ b₂ : Bool) : sgn b₁ * sgn b₂ = sgn (xor b₁ b₂) := by
  cases b₁ <;> cases b₂ <;> simp [sgn]

lemma sgn_sq (b : Bool) : sgn b * sgn b = 1 := by
  cases b <;> simp [sgn]

noncomputable def evenSigns (k : ℕ) : Finset (Fin k → Bool) :=
  Finset.univ.filter fun ε => (∏ a : Fin k, sgn (ε a)) = 1

lemma prod_sgn_flip2 {k : ℕ} {r d : Fin k} (hrd : r ≠ d) :
    ∏ a : Fin k, sgn (decide (a = r ∨ a = d)) = 1 := by
  have h1 : ∀ a : Fin k, sgn (decide (a = r ∨ a = d)) =
      (if a = r then (-1 : ℝ) else 1) * (if a = d then (-1 : ℝ) else 1) := fun a => by
    by_cases har : a = r
    · subst har; simp [sgn, hrd]
    · by_cases had : a = d
      · subst had; simp [sgn, har]
      · simp [sgn, har, had]
  simp_rw [h1, Finset.prod_mul_distrib]
  have hr : ∏ a : Fin k, (if a = r then (-1 : ℝ) else 1) = -1 := by
    rw [Finset.prod_eq_single r]
    · simp
    · intro b _ hbr; simp [hbr]
    · intro h; exact absurd (Finset.mem_univ _) h
  have hd : ∏ a : Fin k, (if a = d then (-1 : ℝ) else 1) = -1 := by
    rw [Finset.prod_eq_single d]
    · simp
    · intro b _ hbd; simp [hbd]
    · intro h; exact absurd (Finset.mem_univ _) h
  rw [hr, hd]; norm_num

lemma xor_flip2_mem_evenSigns {k : ℕ} {r d : Fin k} (hrd : r ≠ d)
    {ε : Fin k → Bool} (hε : ε ∈ evenSigns k) :
    (fun x => xor (ε x) (decide (x = r ∨ x = d))) ∈ evenSigns k := by
  simp only [evenSigns, Finset.mem_filter, Finset.mem_univ, true_and] at hε ⊢
  simp_rw [← sgn_mul_sgn, Finset.prod_mul_distrib, hε, prod_sgn_flip2 hrd, mul_one]

lemma sum_evenSigns_eq_zero_of_flip {k : ℕ} {r d : Fin k} (hrd : r ≠ d)
    (f : (Fin k → Bool) → ℝ)
    (hflip : ∀ ε, f (fun x => xor (ε x) (decide (x = r ∨ x = d))) = -f ε) :
    ∑ ε ∈ evenSigns k, f ε = 0 := by
  let τ : (Fin k → Bool) → (Fin k → Bool) := fun ε x => xor (ε x) (decide (x = r ∨ x = d))
  have hτ_inv : ∀ ε, τ (τ ε) = ε := fun ε => by
    ext x; dsimp only [τ]; cases ε x <;> cases decide (x = r ∨ x = d) <;> rfl
  have hsum_eq : ∑ ε ∈ evenSigns k, f (τ ε) = ∑ ε ∈ evenSigns k, f ε := by
    refine Finset.sum_bij (fun ε _ => τ ε) (fun ε hε => xor_flip2_mem_evenSigns hrd hε)
      (fun ε₁ _ ε₂ _ h => by have := congrArg τ h; rwa [hτ_inv, hτ_inv] at this)
      (fun ε hε => ⟨τ ε, xor_flip2_mem_evenSigns hrd hε, hτ_inv ε⟩)
      (fun _ _ => rfl)
  have hneg : ∑ ε ∈ evenSigns k, f (τ ε) = -(∑ ε ∈ evenSigns k, f ε) := by
    dsimp only [τ]; simp_rw [hflip, Finset.sum_neg_distrib]
  linarith

lemma evenSigns_sum_triple_zero {k : ℕ} (hk4 : 4 ≤ k) (a b c : Fin k) :
    ∑ ε ∈ evenSigns k, sgn (ε a) * sgn (ε b) * sgn (ε c) = 0 := by
  have hcard : ({a, b, c} : Finset (Fin k)).card < (Finset.univ : Finset (Fin k)).card := by
    have h1 : ({a, b, c} : Finset (Fin k)).card ≤ 3 :=
      (Finset.card_insert_le _ _).trans (Nat.add_le_add_right ((Finset.card_insert_le _ _).trans (by simp)) 1)
    rw [Finset.card_univ, Fintype.card_fin]; omega
  obtain ⟨d, _, hd⟩ := Finset.exists_mem_notMem_of_card_lt_card hcard
  have hda : d ≠ a := fun h => hd (by simp [h])
  have hdb : d ≠ b := fun h => hd (by simp [h])
  have hdc : d ≠ c := fun h => hd (by simp [h])
  by_cases hab : a = b
  · subst hab
    refine sum_evenSigns_eq_zero_of_flip hdc.symm _ fun ε => ?_
    rw [← sgn_mul_sgn, ← sgn_mul_sgn]
    have hsq1 : sgn (ε a) * sgn (ε a) = 1 := sgn_sq _
    have hsq2 : sgn (decide (a = c ∨ a = d)) * sgn (decide (a = c ∨ a = d)) = 1 := sgn_sq _
    have hc : sgn (decide (c = c ∨ c = d)) = -1 := by simp [sgn]
    rw [hc]
    calc sgn (ε a) * sgn (decide (a = c ∨ a = d)) *
          (sgn (ε a) * sgn (decide (a = c ∨ a = d))) * (sgn (ε c) * -1)
      = -(sgn (ε a) * sgn (ε a) * sgn (ε c)) *
          (sgn (decide (a = c ∨ a = d)) * sgn (decide (a = c ∨ a = d))) := by ring
      _ = -(sgn (ε a) * sgn (ε a) * sgn (ε c)) := by rw [hsq2, mul_one]
  · by_cases hac : a = c
    · subst hac
      refine sum_evenSigns_eq_zero_of_flip hdb.symm _ fun ε => ?_
      rw [← sgn_mul_sgn, ← sgn_mul_sgn]
      have hb : sgn (decide (b = b ∨ b = d)) = -1 := by simp [sgn]
      have ha1 : sgn (decide (a = b ∨ a = d)) * sgn (decide (a = b ∨ a = d)) = 1 := sgn_sq _
      rw [hb]
      calc (sgn (ε a) * sgn (decide (a = b ∨ a = d))) * (sgn (ε b) * -1) *
            (sgn (ε a) * sgn (decide (a = b ∨ a = d)))
        = -(sgn (ε a) * sgn (ε b) * sgn (ε a)) *
            (sgn (decide (a = b ∨ a = d)) * sgn (decide (a = b ∨ a = d))) := by ring
        _ = -(sgn (ε a) * sgn (ε b) * sgn (ε a)) := by rw [ha1, mul_one]
    · refine sum_evenSigns_eq_zero_of_flip hda.symm _ fun ε => ?_
      rw [← sgn_mul_sgn, ← sgn_mul_sgn, ← sgn_mul_sgn]
      have ha : sgn (decide (a = a ∨ a = d)) = -1 := by simp [sgn]
      have hb : sgn (decide (b = a ∨ b = d)) = 1 := by
        simp [sgn, Ne.symm hab, hdb.symm]
      have hc : sgn (decide (c = a ∨ c = d)) = 1 := by
        simp [sgn, Ne.symm hac, hdc.symm]
      rw [ha, hb, hc]; ring

lemma evenSigns_sum_pair_zero {k : ℕ} (hk4 : 4 ≤ k) {a b : Fin k} (hab : a ≠ b) :
    ∑ ε ∈ evenSigns k, sgn (ε a) * sgn (ε b) = 0 := by
  have hcard : ({a, b} : Finset (Fin k)).card < (Finset.univ : Finset (Fin k)).card := by
    have h1 : ({a, b} : Finset (Fin k)).card ≤ 2 := (Finset.card_insert_le _ _).trans (by simp)
    rw [Finset.card_univ, Fintype.card_fin]; omega
  obtain ⟨d, _, hd⟩ := Finset.exists_mem_notMem_of_card_lt_card hcard
  have hda : d ≠ a := fun h => hd (by simp [h])
  have hdb : d ≠ b := fun h => hd (by simp [h])
  refine sum_evenSigns_eq_zero_of_flip hdb.symm _ fun ε => ?_
  rw [← sgn_mul_sgn, ← sgn_mul_sgn]
  have ha : sgn (decide (a = b ∨ a = d)) = 1 := by simp [sgn, hab, hda.symm]
  have hb : sgn (decide (b = b ∨ b = d)) = -1 := by simp [sgn]
  rw [ha, hb]; ring

lemma evenSigns_card_pos (k : ℕ) : 0 < (evenSigns k).card := by
  refine Finset.card_pos.mpr ⟨fun _ => false, ?_⟩
  rw [evenSigns, Finset.mem_filter]
  exact ⟨Finset.mem_univ _, by simp [sgn]⟩

lemma even_sign_group_kills_W_A {m n : ℕ} (hn : 2 ≤ n)
    {H₁ : Set (Matrix (Fin m) (Fin m) ℝ)} (D₁ : CommutantDecomp m H₁) (hk4 : 4 ≤ D₁.k)
    {G : Subgroup (Reversible (JointIndex m n))}
    {states : Set (JointIndex m n → ℝ)}
    (hG : IsClosedMatGroup (matrices G)) (hStates : AdmissibleComposite G states)
    (htwo : ∀ a b : Fin D₁.k, a ≠ b →
      kron (blockDiag1 (1 - (2 : ℝ) • (D₁.P a + D₁.P b)))
        (1 : Matrix (BallIndex n) (BallIndex n) ℝ) ∈ matrices G) :
    WSub hG = ⊥ := by
  let Dmat : (Fin D₁.k → Bool) → Matrix (Fin m) (Fin m) ℝ :=
    fun ε => ∑ a : Fin D₁.k, sgn (ε a) • D₁.P a
  have hDmat_symm : ∀ ε, (Dmat ε)ᵀ = Dmat ε := fun ε => by
    simp only [Dmat, Matrix.transpose_sum, Matrix.transpose_smul]
    exact Finset.sum_congr rfl fun a _ => by rw [D₁.P_symm a]
  have hDmat_mul : ∀ ε₁ ε₂, Dmat ε₁ * Dmat ε₂ = Dmat (fun a => xor (ε₁ a) (ε₂ a)) := by
    intro ε₁ ε₂
    simp only [Dmat]
    rw [Matrix.sum_mul]
    refine Finset.sum_congr rfl fun a _ => ?_
    rw [Matrix.mul_sum, Finset.sum_eq_single a]
    · rw [Matrix.smul_mul, Matrix.mul_smul, D₁.P_idem a, smul_smul, sgn_mul_sgn]
    · intro b _ hba; rw [Matrix.smul_mul, Matrix.mul_smul, D₁.P_orth a b (Ne.symm hba), smul_zero, smul_zero]
    · intro h; exact absurd (Finset.mem_univ _) h
  have hDmat_false : Dmat (fun _ => false) = 1 := by
    simp only [Dmat, sgn, Bool.false_eq_true, ↓reduceIte, one_smul, D₁.P_sum]
  have hDmat_orth : ∀ ε, (Dmat ε)ᵀ * Dmat ε = 1 := fun ε => by
    rw [hDmat_symm, hDmat_mul]
    have hxor : (fun a => xor (ε a) (ε a)) = fun _ => false := by ext a; cases ε a <;> rfl
    rw [hxor, hDmat_false]
  have hDmat_flip2 : ∀ a b : Fin D₁.k, a ≠ b →
      Dmat (fun c => decide (c = a ∨ c = b)) = 1 - (2 : ℝ) • (D₁.P a + D₁.P b) := by
    intro a b hab
    have hterm : ∀ c : Fin D₁.k,
        sgn (decide (c = a ∨ c = b)) • D₁.P c =
        D₁.P c - (if c = a then (2 : ℝ) • D₁.P a else 0) - (if c = b then (2 : ℝ) • D₁.P b else 0) := by
      intro c
      by_cases hca : c = a
      · subst hca; simp [sgn, hab]; ext i j; simp; ring
      · by_cases hcb : c = b
        · subst hcb; simp [sgn, hca]; ext i j; simp; ring
        · simp [sgn, hca, hcb]
    simp only [Dmat]
    simp_rw [hterm]
    simp only [Finset.sum_sub_distrib, D₁.P_sum, Finset.sum_ite_eq', Finset.mem_univ, ↓reduceIte]
    ext i j; simp; ring
  -- Every ε ∈ evenSigns D₁.k lies in matrices G
  have hDmat_mem : ∀ ε ∈ evenSigns D₁.k,
      kron (blockDiag1 (Dmat ε)) (1 : Matrix (BallIndex n) (BallIndex n) ℝ) ∈ matrices G := by
    have hind : ∀ c : ℕ, ∀ ε ∈ evenSigns D₁.k,
        (Finset.univ.filter fun a : Fin D₁.k => ε a = true).card = c →
        kron (blockDiag1 (Dmat ε)) (1 : Matrix (BallIndex n) (BallIndex n) ℝ) ∈ matrices G := by
      intro c
      induction c using Nat.strong_induction_on with
      | _ c ih =>
        intro ε hε hcard
        by_cases hc0 : c = 0
        · have hfalse : ε = fun _ => false := by
            ext a
            by_contra hne
            have htrue : ε a = true := by cases h : ε a <;> simp_all
            have hmem : a ∈ Finset.univ.filter (fun x : Fin D₁.k => ε x = true) := by simp [htrue]
            have hpos : 0 < (Finset.univ.filter fun x : Fin D₁.k => ε x = true).card :=
              Finset.card_pos.mpr ⟨a, hmem⟩
            omega
          rw [hfalse, hDmat_false, blockDiag1_one, kron_one]
          exact hG.one_mem
        · by_cases hc1 : c = 1
          · exfalso
            have h1 : (Finset.univ.filter fun a : Fin D₁.k => ε a = true).card = 1 := by omega
            obtain ⟨a0, ha0⟩ := Finset.card_eq_one.mp h1
            have hprod : ∏ a : Fin D₁.k, sgn (ε a) = -1 := by
              rw [Finset.prod_eq_single a0]
              · have : a0 ∈ Finset.univ.filter (fun x : Fin D₁.k => ε x = true) := by rw [ha0]; simp
                simp only [Finset.mem_filter, Finset.mem_univ, true_and] at this
                simp [sgn, this]
              · intro a _ haa0
                have hnot : a ∉ Finset.univ.filter (fun x : Fin D₁.k => ε x = true) := by
                  rw [ha0]; simp [haa0]
                simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hnot
                have hf : ε a = false := by cases h : ε a <;> simp_all
                simp [sgn, hf]
              · intro h; exact absurd (Finset.mem_univ _) h
            simp only [evenSigns, Finset.mem_filter, Finset.mem_univ, true_and] at hε
            linarith
          · have hgt : 1 < (Finset.univ.filter fun a : Fin D₁.k => ε a = true).card := by omega
            obtain ⟨a, ha, b, hb, hab⟩ := Finset.one_lt_card.mp hgt
            simp only [Finset.mem_filter, Finset.mem_univ, true_and] at ha hb
            let ε' : Fin D₁.k → Bool := fun x => xor (ε x) (decide (x = a ∨ x = b))
            have hε'_mem : ε' ∈ evenSigns D₁.k := xor_flip2_mem_evenSigns hab hε
            have hfilt : Finset.univ.filter (fun x : Fin D₁.k => ε' x = true) =
                ((Finset.univ.filter fun x : Fin D₁.k => ε x = true).erase a).erase b := by
              ext x
              simp only [Finset.mem_filter, Finset.mem_erase, Finset.mem_univ, true_and, ε']
              by_cases hxa : x = a
              · subst hxa; simp [ha]
              · by_cases hxb : x = b
                · subst hxb; simp [hb]
                · simp [hxa, hxb]
            have hcard' : (Finset.univ.filter fun x : Fin D₁.k => ε' x = true).card < c := by
              rw [hfilt, Finset.card_erase_of_mem (Finset.mem_erase.mpr ⟨hab.symm, by simp [hb]⟩),
                Finset.card_erase_of_mem (by simp [ha])]
              omega
            have hIH := ih _ hcard' ε' hε'_mem rfl
            have hflip := htwo a b hab
            rw [← hDmat_flip2 a b hab] at hflip
            have hmul := hG.mul_mem _ hIH _ hflip
            rw [kron_mul, blockDiag1_mul, one_mul, hDmat_mul] at hmul
            have hcancel : (fun x => xor (ε' x) (decide (x = a ∨ x = b))) = ε := by
              ext x; dsimp only [ε']; cases ε x <;> cases decide (x = a ∨ x = b) <;> rfl
            rwa [hcancel] at hmul
    intro ε hε
    exact hind _ ε hε rfl
  -- Now average over evenSigns D₁.k
  rw [Submodule.eq_bot_iff]
  intro X hX
  have hV_Pa : ∀ (a : Fin D₁.k) (x : Fin m → ℝ), getV X (D₁.P a *ᵥ x) = 0 := by
    intro a x
    let Ya : Matrix (JointIndex m n) (JointIndex m n) ℝ :=
      ∑ ε ∈ evenSigns D₁.k, sgn (ε a) •
        (kron (blockDiag1 (Dmat ε)) 1 * X * (kron (blockDiag1 (Dmat ε)) 1)ᵀ)
    have hYa_W : Ya ∈ WSub hG := by
      refine (WSub hG).sum_mem fun ε hε => (WSub hG).smul_mem _ ?_
      have hg : kron (blockDiag1 (Dmat ε)) (blockDiag1 (1 : Matrix (Fin n) (Fin n) ℝ)) ∈ matrices G := by
        rw [blockDiag1_one]; exact hDmat_mem ε hε
      have hmem := WSub_ad_mem hG (hDmat_orth ε) (by simp) hg hX
      rwa [blockDiag1_one] at hmem
    have hUYa : getU Ya = 0 := by
      apply LinearMap.ext; intro y
      have hU_sum : getU Ya y = ∑ ε ∈ evenSigns D₁.k, sgn (ε a) • (Dmat ε * getU X y * Dmat ε) := by
        ext i i'
        simp only [Ya, getU, LinearMap.coe_mk, AddHom.coe_mk, Matrix.of_apply, Matrix.sum_apply,
          Matrix.smul_apply, smul_eq_mul, Finset.mul_sum]
        rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun ε _ => ?_
        have h1 := (conj_kron_getS_getT_getU_getV (Dmat ε) (1 : Matrix (Fin n) (Fin n) ℝ) X).2.2.1 y
        simp only [blockDiag1_one, Matrix.transpose_one, Matrix.one_mulVec, hDmat_symm ε] at h1
        have h2 := congrFun (congrFun h1 i) i'
        simp only [getU, LinearMap.coe_mk, AddHom.coe_mk, Matrix.of_apply] at h2
        rw [← h2, Finset.mul_sum]
        refine Finset.sum_congr rfl fun j _ => by ring
      rw [hU_sum]
      have hexp : ∑ ε ∈ evenSigns D₁.k, sgn (ε a) • (Dmat ε * getU X y * Dmat ε) =
          ∑ b : Fin D₁.k, ∑ c : Fin D₁.k,
            (∑ ε ∈ evenSigns D₁.k, sgn (ε a) * sgn (ε b) * sgn (ε c)) •
              (D₁.P b * getU X y * D₁.P c) := by
        simp only [Dmat, Matrix.sum_mul, Matrix.mul_sum, Matrix.smul_mul, Matrix.mul_smul,
          Finset.smul_sum, smul_smul]
        rw [Finset.sum_comm]
        trans ∑ c : Fin D₁.k, ∑ b : Fin D₁.k, ∑ ε ∈ evenSigns D₁.k,
            (sgn (ε a) * sgn (ε b) * sgn (ε c)) • (D₁.P b * getU X y * D₁.P c)
        · refine Finset.sum_congr rfl fun c _ => ?_
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun b _ => Finset.sum_congr rfl fun ε _ => by congr 1; ring
        · rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun b _ => Finset.sum_congr rfl fun c _ => by rw [Finset.sum_smul]
      rw [hexp]
      refine Finset.sum_eq_zero fun b _ => Finset.sum_eq_zero fun c _ => ?_
      rw [evenSigns_sum_triple_zero hk4 a b c, zero_smul]
    have hYa0 : Ya = 0 := WSub_getU_inj hG hYa_W hUYa
    have hVYa : getV Ya x = 0 := by rw [hYa0]; ext j j'; simp [getV]
    have hV_sum : getV Ya x = ∑ ε ∈ evenSigns D₁.k, sgn (ε a) • getV X (Dmat ε *ᵥ x) := by
      ext j j'
      simp only [Ya, getV, LinearMap.coe_mk, AddHom.coe_mk, Matrix.of_apply, Matrix.sum_apply,
        Matrix.smul_apply, smul_eq_mul, Finset.mul_sum]
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun ε _ => ?_
      have h1 := (conj_kron_getS_getT_getU_getV (Dmat ε) (1 : Matrix (Fin n) (Fin n) ℝ) X).2.2.2 x
      simp only [blockDiag1_one, Matrix.transpose_one, one_mul, mul_one, hDmat_symm ε] at h1
      have h2 := congrFun (congrFun h1 j) j'
      simp only [getV, LinearMap.coe_mk, AddHom.coe_mk, Matrix.of_apply] at h2
      rw [← Finset.mul_sum, ← h2, Finset.mul_sum]
      refine Finset.sum_congr rfl fun i _ => by ring
    have hexpV : ∑ ε ∈ evenSigns D₁.k, sgn (ε a) • getV X (Dmat ε *ᵥ x) =
        ∑ b : Fin D₁.k, (∑ ε ∈ evenSigns D₁.k, sgn (ε a) * sgn (ε b)) • getV X (D₁.P b *ᵥ x) := by
      simp only [Dmat, Matrix.sum_mulVec, Matrix.smul_mulVec, map_sum, map_smul,
        Finset.smul_sum, smul_smul]
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun b _ => by rw [Finset.sum_smul]
    rw [hV_sum, hexpV, Finset.sum_eq_single a] at hVYa
    · have hcard_eq : ∑ ε ∈ evenSigns D₁.k, sgn (ε a) * sgn (ε a) = ((evenSigns D₁.k).card : ℝ) := by
        simp_rw [sgn_sq]; simp
      rw [hcard_eq] at hVYa
      have hcard_ne : ((evenSigns D₁.k).card : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr (evenSigns_card_pos D₁.k).ne'
      exact (smul_eq_zero.mp hVYa).resolve_left hcard_ne
    · intro b _ hba; rw [evenSigns_sum_pair_zero hk4 hba.symm, zero_smul]
    · intro h; exact absurd (Finset.mem_univ _) h
  have hVX : getV X = 0 := by
    apply LinearMap.ext; intro x
    have hx : x = ∑ a : Fin D₁.k, D₁.P a *ᵥ x := by
      rw [← Matrix.sum_mulVec, D₁.P_sum, Matrix.one_mulVec]
    conv_lhs => rw [hx]
    rw [map_sum]
    exact Finset.sum_eq_zero fun a _ => hV_Pa a x
  exact WSub_getV_inj hn hG hStates hX hVX

lemma even_sign_group_kills_W_B {m n : ℕ} (hn : 2 ≤ n)
    {H₂ : Set (Matrix (Fin n) (Fin n) ℝ)} (D₂ : CommutantDecomp n H₂) (hk4 : 4 ≤ D₂.k)
    {G : Subgroup (Reversible (JointIndex m n))}
    {states : Set (JointIndex m n → ℝ)}
    (hG : IsClosedMatGroup (matrices G)) (hStates : AdmissibleComposite G states)
    (htwo : ∀ a b : Fin D₂.k, a ≠ b →
      kron (1 : Matrix (BallIndex m) (BallIndex m) ℝ)
        (blockDiag1 (1 - (2 : ℝ) • (D₂.P a + D₂.P b))) ∈ matrices G) :
    WSub hG = ⊥ := by
  let Dmat : (Fin D₂.k → Bool) → Matrix (Fin n) (Fin n) ℝ :=
    fun ε => ∑ a : Fin D₂.k, sgn (ε a) • D₂.P a
  have hDmat_symm : ∀ ε, (Dmat ε)ᵀ = Dmat ε := fun ε => by
    simp only [Dmat, Matrix.transpose_sum, Matrix.transpose_smul]
    exact Finset.sum_congr rfl fun a _ => by rw [D₂.P_symm a]
  have hDmat_mul : ∀ ε₁ ε₂, Dmat ε₁ * Dmat ε₂ = Dmat (fun a => xor (ε₁ a) (ε₂ a)) := by
    intro ε₁ ε₂
    simp only [Dmat]
    rw [Matrix.sum_mul]
    refine Finset.sum_congr rfl fun a _ => ?_
    rw [Matrix.mul_sum, Finset.sum_eq_single a]
    · rw [Matrix.smul_mul, Matrix.mul_smul, D₂.P_idem a, smul_smul, sgn_mul_sgn]
    · intro b _ hba; rw [Matrix.smul_mul, Matrix.mul_smul, D₂.P_orth a b (Ne.symm hba), smul_zero, smul_zero]
    · intro h; exact absurd (Finset.mem_univ _) h
  have hDmat_false : Dmat (fun _ => false) = 1 := by
    simp only [Dmat, sgn, Bool.false_eq_true, ↓reduceIte, one_smul, D₂.P_sum]
  have hDmat_orth : ∀ ε, (Dmat ε)ᵀ * Dmat ε = 1 := fun ε => by
    rw [hDmat_symm, hDmat_mul]
    have hxor : (fun a => xor (ε a) (ε a)) = fun _ => false := by ext a; cases ε a <;> rfl
    rw [hxor, hDmat_false]
  have hDmat_flip2 : ∀ a b : Fin D₂.k, a ≠ b →
      Dmat (fun c => decide (c = a ∨ c = b)) = 1 - (2 : ℝ) • (D₂.P a + D₂.P b) := by
    intro a b hab
    have hterm : ∀ c : Fin D₂.k,
        sgn (decide (c = a ∨ c = b)) • D₂.P c =
        D₂.P c - (if c = a then (2 : ℝ) • D₂.P a else 0) - (if c = b then (2 : ℝ) • D₂.P b else 0) := by
      intro c
      by_cases hca : c = a
      · subst hca; simp [sgn, hab]; ext i j; simp; ring
      · by_cases hcb : c = b
        · subst hcb; simp [sgn, hca]; ext i j; simp; ring
        · simp [sgn, hca, hcb]
    simp only [Dmat]
    simp_rw [hterm]
    simp only [Finset.sum_sub_distrib, D₂.P_sum, Finset.sum_ite_eq', Finset.mem_univ, ↓reduceIte]
    ext i j; simp; ring
  have hDmat_mem : ∀ ε ∈ evenSigns D₂.k,
      kron (1 : Matrix (BallIndex m) (BallIndex m) ℝ) (blockDiag1 (Dmat ε)) ∈ matrices G := by
    have hind : ∀ c : ℕ, ∀ ε ∈ evenSigns D₂.k,
        (Finset.univ.filter fun a : Fin D₂.k => ε a = true).card = c →
        kron (1 : Matrix (BallIndex m) (BallIndex m) ℝ) (blockDiag1 (Dmat ε)) ∈ matrices G := by
      intro c
      induction c using Nat.strong_induction_on with
      | _ c ih =>
        intro ε hε hcard
        by_cases hc0 : c = 0
        · have hfalse : ε = fun _ => false := by
            ext a
            by_contra hne
            have htrue : ε a = true := by cases h : ε a <;> simp_all
            have hmem : a ∈ Finset.univ.filter (fun x : Fin D₂.k => ε x = true) := by simp [htrue]
            have hpos : 0 < (Finset.univ.filter fun x : Fin D₂.k => ε x = true).card :=
              Finset.card_pos.mpr ⟨a, hmem⟩
            omega
          rw [hfalse, hDmat_false, blockDiag1_one, kron_one]
          exact hG.one_mem
        · by_cases hc1 : c = 1
          · exfalso
            have h1 : (Finset.univ.filter fun a : Fin D₂.k => ε a = true).card = 1 := by omega
            obtain ⟨a0, ha0⟩ := Finset.card_eq_one.mp h1
            have hprod : ∏ a : Fin D₂.k, sgn (ε a) = -1 := by
              rw [Finset.prod_eq_single a0]
              · have : a0 ∈ Finset.univ.filter (fun x : Fin D₂.k => ε x = true) := by rw [ha0]; simp
                simp only [Finset.mem_filter, Finset.mem_univ, true_and] at this
                simp [sgn, this]
              · intro a _ haa0
                have hnot : a ∉ Finset.univ.filter (fun x : Fin D₂.k => ε x = true) := by
                  rw [ha0]; simp [haa0]
                simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hnot
                have hf : ε a = false := by cases h : ε a <;> simp_all
                simp [sgn, hf]
              · intro h; exact absurd (Finset.mem_univ _) h
            simp only [evenSigns, Finset.mem_filter, Finset.mem_univ, true_and] at hε
            linarith
          · have hgt : 1 < (Finset.univ.filter fun a : Fin D₂.k => ε a = true).card := by omega
            obtain ⟨a, ha, b, hb, hab⟩ := Finset.one_lt_card.mp hgt
            simp only [Finset.mem_filter, Finset.mem_univ, true_and] at ha hb
            let ε' : Fin D₂.k → Bool := fun x => xor (ε x) (decide (x = a ∨ x = b))
            have hε'_mem : ε' ∈ evenSigns D₂.k := xor_flip2_mem_evenSigns hab hε
            have hfilt : Finset.univ.filter (fun x : Fin D₂.k => ε' x = true) =
                ((Finset.univ.filter fun x : Fin D₂.k => ε x = true).erase a).erase b := by
              ext x
              simp only [Finset.mem_filter, Finset.mem_erase, Finset.mem_univ, true_and, ε']
              by_cases hxa : x = a
              · subst hxa; simp [ha]
              · by_cases hxb : x = b
                · subst hxb; simp [hb]
                · simp [hxa, hxb]
            have hcard' : (Finset.univ.filter fun x : Fin D₂.k => ε' x = true).card < c := by
              rw [hfilt, Finset.card_erase_of_mem (Finset.mem_erase.mpr ⟨hab.symm, by simp [hb]⟩),
                Finset.card_erase_of_mem (by simp [ha])]
              omega
            have hIH := ih _ hcard' ε' hε'_mem rfl
            have hflip := htwo a b hab
            rw [← hDmat_flip2 a b hab] at hflip
            have hmul := hG.mul_mem _ hIH _ hflip
            rw [kron_mul, blockDiag1_mul, one_mul, hDmat_mul] at hmul
            have hcancel : (fun x => xor (ε' x) (decide (x = a ∨ x = b))) = ε := by
              ext x; dsimp only [ε']; cases ε x <;> cases decide (x = a ∨ x = b) <;> rfl
            rwa [hcancel] at hmul
    intro ε hε
    exact hind _ ε hε rfl
  rw [Submodule.eq_bot_iff]
  intro X hX
  have hU_Pa : ∀ (a : Fin D₂.k) (y : Fin n → ℝ), getU X (D₂.P a *ᵥ y) = 0 := by
    intro a y
    let Ya : Matrix (JointIndex m n) (JointIndex m n) ℝ :=
      ∑ ε ∈ evenSigns D₂.k, sgn (ε a) •
        (kron 1 (blockDiag1 (Dmat ε)) * X * (kron 1 (blockDiag1 (Dmat ε)))ᵀ)
    have hYa_W : Ya ∈ WSub hG := by
      refine (WSub hG).sum_mem fun ε hε => (WSub hG).smul_mem _ ?_
      have hg : kron (blockDiag1 (1 : Matrix (Fin m) (Fin m) ℝ)) (blockDiag1 (Dmat ε)) ∈ matrices G := by
        rw [blockDiag1_one]; exact hDmat_mem ε hε
      have hmem := WSub_ad_mem hG (by simp) (hDmat_orth ε) hg hX
      rwa [blockDiag1_one] at hmem
    have hVYa : getV Ya = 0 := by
      apply LinearMap.ext; intro x
      have hV_sum : getV Ya x = ∑ ε ∈ evenSigns D₂.k, sgn (ε a) • (Dmat ε * getV X x * Dmat ε) := by
        ext j j'
        simp only [Ya, getV, LinearMap.coe_mk, AddHom.coe_mk, Matrix.of_apply, Matrix.sum_apply,
          Matrix.smul_apply, smul_eq_mul, Finset.mul_sum]
        rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun ε _ => ?_
        have h1 := (conj_kron_getS_getT_getU_getV (1 : Matrix (Fin m) (Fin m) ℝ) (Dmat ε) X).2.2.2 x
        simp only [blockDiag1_one, Matrix.transpose_one, Matrix.one_mulVec, hDmat_symm ε] at h1
        have h2 := congrFun (congrFun h1 j) j'
        simp only [getV, LinearMap.coe_mk, AddHom.coe_mk, Matrix.of_apply] at h2
        rw [← h2, Finset.mul_sum]
        refine Finset.sum_congr rfl fun i _ => by ring
      rw [hV_sum]
      have hexp : ∑ ε ∈ evenSigns D₂.k, sgn (ε a) • (Dmat ε * getV X x * Dmat ε) =
          ∑ b : Fin D₂.k, ∑ c : Fin D₂.k,
            (∑ ε ∈ evenSigns D₂.k, sgn (ε a) * sgn (ε b) * sgn (ε c)) •
              (D₂.P b * getV X x * D₂.P c) := by
        simp only [Dmat, Matrix.sum_mul, Matrix.mul_sum, Matrix.smul_mul, Matrix.mul_smul,
          Finset.smul_sum, smul_smul]
        rw [Finset.sum_comm]
        trans ∑ c : Fin D₂.k, ∑ b : Fin D₂.k, ∑ ε ∈ evenSigns D₂.k,
            (sgn (ε a) * sgn (ε b) * sgn (ε c)) • (D₂.P b * getV X x * D₂.P c)
        · refine Finset.sum_congr rfl fun c _ => ?_
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun b _ => Finset.sum_congr rfl fun ε _ => by congr 1; ring
        · rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun b _ => Finset.sum_congr rfl fun c _ => by rw [Finset.sum_smul]
      rw [hexp]
      refine Finset.sum_eq_zero fun b _ => Finset.sum_eq_zero fun c _ => ?_
      rw [evenSigns_sum_triple_zero hk4 a b c, zero_smul]
    have hYa0 : Ya = 0 := WSub_getV_inj hn hG hStates hYa_W hVYa
    have hUYa : getU Ya y = 0 := by rw [hYa0]; ext i i'; simp [getU]
    have hU_sum : getU Ya y = ∑ ε ∈ evenSigns D₂.k, sgn (ε a) • getU X (Dmat ε *ᵥ y) := by
      ext i i'
      simp only [Ya, getU, LinearMap.coe_mk, AddHom.coe_mk, Matrix.of_apply, Matrix.sum_apply,
        Matrix.smul_apply, smul_eq_mul, Finset.mul_sum]
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun ε _ => ?_
      have h1 := (conj_kron_getS_getT_getU_getV (1 : Matrix (Fin m) (Fin m) ℝ) (Dmat ε) X).2.2.1 y
      simp only [blockDiag1_one, Matrix.transpose_one, one_mul, mul_one, hDmat_symm ε] at h1
      have h2 := congrFun (congrFun h1 i) i'
      simp only [getU, LinearMap.coe_mk, AddHom.coe_mk, Matrix.of_apply] at h2
      rw [← Finset.mul_sum, ← h2, Finset.mul_sum]
      refine Finset.sum_congr rfl fun j _ => by ring
    have hexpU : ∑ ε ∈ evenSigns D₂.k, sgn (ε a) • getU X (Dmat ε *ᵥ y) =
        ∑ b : Fin D₂.k, (∑ ε ∈ evenSigns D₂.k, sgn (ε a) * sgn (ε b)) • getU X (D₂.P b *ᵥ y) := by
      simp only [Dmat, Matrix.sum_mulVec, Matrix.smul_mulVec, map_sum, map_smul,
        Finset.smul_sum, smul_smul]
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun b _ => by rw [Finset.sum_smul]
    rw [hU_sum, hexpU, Finset.sum_eq_single a] at hUYa
    · have hcard_eq : ∑ ε ∈ evenSigns D₂.k, sgn (ε a) * sgn (ε a) = ((evenSigns D₂.k).card : ℝ) := by
        simp_rw [sgn_sq]; simp
      rw [hcard_eq] at hUYa
      have hcard_ne : ((evenSigns D₂.k).card : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr (evenSigns_card_pos D₂.k).ne'
      exact (smul_eq_zero.mp hUYa).resolve_left hcard_ne
    · intro b _ hba; rw [evenSigns_sum_pair_zero hk4 hba.symm, zero_smul]
    · intro h; exact absurd (Finset.mem_univ _) h
  have hUX : getU X = 0 := by
    apply LinearMap.ext; intro y
    have hy : y = ∑ a : Fin D₂.k, D₂.P a *ᵥ y := by
      rw [← Matrix.sum_mulVec, D₂.P_sum, Matrix.one_mulVec]
    conv_lhs => rw [hy]
    rw [map_sum]
    exact Finset.sum_eq_zero fun a _ => hU_Pa a y
  exact WSub_getU_inj hG hX hUX

/-! ## Section 8C: Explicit SO(3) Classification & Final (3,6) / (6,3) Kills -/

def elemSkew (d : ℕ) (a b : Fin d) : Matrix (Fin d) (Fin d) ℝ :=
  Matrix.of fun i j => (if i = a ∧ j = b then (1 : ℝ) else 0) - (if i = b ∧ j = a then 1 else 0)

def elemProj (d : ℕ) (a b : Fin d) : Matrix (Fin d) (Fin d) ℝ :=
  Matrix.of fun i j => if i = j ∧ (i = a ∨ i = b) then (1 : ℝ) else 0

lemma elemSkew_skew {d : ℕ} (a b : Fin d) : (elemSkew d a b)ᵀ = -elemSkew d a b := by
  ext i j; simp only [elemSkew, Matrix.transpose_apply, Matrix.neg_apply, Matrix.of_apply]
  by_cases h1 : j = a <;> by_cases h2 : i = b <;> by_cases h3 : j = b <;> by_cases h4 : i = a <;>
    simp [h1, h2, h3, h4, eq_comm]

lemma elemProj_idem {d : ℕ} (a b : Fin d) : elemProj d a b * elemProj d a b = elemProj d a b := by
  ext i j
  simp only [elemProj, Matrix.mul_apply, Matrix.of_apply]
  rw [Finset.sum_eq_single i]
  · by_cases hij : i = j <;> by_cases hab : i = a ∨ i = b <;> simp [hij, hab]
  · intro k _ hki; simp [Ne.symm hki]
  · intro h; exact absurd (Finset.mem_univ _) h

lemma elemProj_mul_elemSkew {d : ℕ} (a b : Fin d) :
    elemProj d a b * elemSkew d a b = elemSkew d a b := by
  ext i j
  simp only [elemProj, elemSkew, Matrix.mul_apply, Matrix.of_apply]
  rw [Finset.sum_eq_single i]
  · by_cases hi : i = a ∨ i = b
    · simp [hi]
    · push_neg at hi; simp [hi.1, hi.2]
  · intro k _ hki; simp [Ne.symm hki]
  · intro h; exact absurd (Finset.mem_univ _) h

lemma elemSkew_mul_elemProj {d : ℕ} (a b : Fin d) :
    elemSkew d a b * elemProj d a b = elemSkew d a b := by
  ext i j
  simp only [elemProj, elemSkew, Matrix.mul_apply, Matrix.of_apply]
  rw [Finset.sum_eq_single j]
  · by_cases hj : j = a ∨ j = b
    · simp [hj]
    · push_neg at hj; simp [hj.1, hj.2]
  · intro k _ hkj; simp [hkj]
  · intro h; exact absurd (Finset.mem_univ _) h

lemma elemSkew_sq {d : ℕ} {a b : Fin d} (hab : a ≠ b) :
    elemSkew d a b * elemSkew d a b = -elemProj d a b := by
  ext i j
  simp only [elemProj, elemSkew, Matrix.mul_apply, Matrix.neg_apply, Matrix.of_apply]
  by_cases hia : i = a
  · subst hia
    rw [Finset.sum_eq_single b]
    · by_cases hji : j = i
      · subst hji; simp [hab, hab.symm]
      · simp [hab, hab.symm, hji, Ne.symm hji]
    · intro k _ hkb; simp [hab, hkb]
    · intro h; exact absurd (Finset.mem_univ _) h
  · by_cases hib : i = b
    · subst hib
      rw [Finset.sum_eq_single a]
      · by_cases hji : j = i
        · subst hji; simp [hab, hab.symm]
        · simp [hab, hab.symm, hji, Ne.symm hji]
      · intro k _ hka; simp [hab.symm, hka]
      · intro h; exact absurd (Finset.mem_univ _) h
    · have h0 : ∑ k : Fin d, ((if i = a ∧ k = b then (1 : ℝ) else 0) - if i = b ∧ k = a then 1 else 0) *
          ((if k = a ∧ j = b then 1 else 0) - if k = b ∧ j = a then 1 else 0) = 0 :=
        Finset.sum_eq_zero fun k _ => by simp [hia, hib]
      rw [h0]; simp [hia, hib]

def crossMat (x : Fin 3 → ℝ) : Matrix (Fin 3) (Fin 3) ℝ :=
  Matrix.of fun i j =>
    if i = 0 ∧ j = 1 then -x 2
    else if i = 0 ∧ j = 2 then x 1
    else if i = 1 ∧ j = 0 then x 2
    else if i = 1 ∧ j = 2 then -x 0
    else if i = 2 ∧ j = 0 then -x 1
    else if i = 2 ∧ j = 1 then x 0
    else 0

lemma so3_equivariant_skew_eq_crossMat
    {H : Set (Matrix (Fin 3) (Fin 3) ℝ)}
    (hexp : ∀ S : Matrix (Fin 3) (Fin 3) ℝ, Sᵀ = -S → NormedSpace.exp S ∈ H)
    (L : (Fin 3 → ℝ) →ₗ[ℝ] Matrix (Fin 3) (Fin 3) ℝ)
    (hLskew : ∀ x, (L x)ᵀ = -(L x))
    (hLeq : ∀ O ∈ H, ∀ x, L (O *ᵥ x) = O * L x * Oᵀ) :
    ∃ c : ℝ, ∀ x : Fin 3 → ℝ, L x = c • crossMat x := by
  -- 3 explicit rotations in H: R₁₂(π), R₀₁(π/2), R₁₂(π/2)
  let O12pi : Matrix (Fin 3) (Fin 3) ℝ := 1 - (2 : ℝ) • elemProj 3 1 2
  have hO12pi_mem : O12pi ∈ H := by
    have h1 : O12pi = NormedSpace.exp (Real.pi • elemSkew 3 1 2) :=
      (exp_pi_of_sq_eq_neg_proj (elemProj_idem 1 2) (elemProj_mul_elemSkew 1 2)
        (elemSkew_mul_elemProj 1 2) (elemSkew_sq (by decide))).symm
    rw [h1]
    exact hexp _ (by rw [Matrix.transpose_smul, elemSkew_skew, smul_neg])
  let O01h : Matrix (Fin 3) (Fin 3) ℝ := (1 - elemProj 3 0 1) + elemSkew 3 0 1
  have hO01h_mem : O01h ∈ H := by
    have h1 : O01h = NormedSpace.exp ((Real.pi / 2) • elemSkew 3 0 1) := by
      rw [exp_smul_of_sq_eq_neg_proj (elemProj_idem 0 1) (elemProj_mul_elemSkew 0 1)
        (elemSkew_mul_elemProj 0 1) (elemSkew_sq (by decide)) (Real.pi / 2),
        Real.cos_pi_div_two, Real.sin_pi_div_two]
      simp [O01h]
    rw [h1]
    exact hexp _ (by rw [Matrix.transpose_smul, elemSkew_skew, smul_neg])
  let O12h : Matrix (Fin 3) (Fin 3) ℝ := (1 - elemProj 3 1 2) + elemSkew 3 1 2
  have hO12h_mem : O12h ∈ H := by
    have h1 : O12h = NormedSpace.exp ((Real.pi / 2) • elemSkew 3 1 2) := by
      rw [exp_smul_of_sq_eq_neg_proj (elemProj_idem 1 2) (elemProj_mul_elemSkew 1 2)
        (elemSkew_mul_elemProj 1 2) (elemSkew_sq (by decide)) (Real.pi / 2),
        Real.cos_pi_div_two, Real.sin_pi_div_two]
      simp [O12h]
    rw [h1]
    exact hexp _ (by rw [Matrix.transpose_smul, elemSkew_skew, smul_neg])
  -- Step 1: L e0 = c • crossMat e0
  let e0 : Fin 3 → ℝ := Pi.single 0 1
  let e1 : Fin 3 → ℝ := Pi.single 1 1
  let e2 : Fin 3 → ℝ := Pi.single 2 1
  have hO12pi_e0 : O12pi *ᵥ e0 = e0 := by
    ext i; fin_cases i <;> simp [O12pi, elemProj, e0, Matrix.mulVec, dotProduct, Fin.sum_univ_three]
  have hL0_inv : O12pi * L e0 * O12piᵀ = L e0 := by
    rw [← hLeq O12pi hO12pi_mem e0, hO12pi_e0]
  have hskew0 : ∀ i j : Fin 3, L e0 j i = -L e0 i j := fun i j => by
    have := congrFun (congrFun (hLskew e0) i) j
    simpa [Matrix.transpose_apply, Matrix.neg_apply] using this
  have h01 : L e0 0 1 = 0 := by
    have h := congrFun (congrFun hL0_inv 0) 1
    simp [O12pi, elemProj, Matrix.mul_apply, Fin.sum_univ_three] at h
    linarith
  have h02 : L e0 0 2 = 0 := by
    have h := congrFun (congrFun hL0_inv 0) 2
    simp [O12pi, elemProj, Matrix.mul_apply, Fin.sum_univ_three] at h
    linarith
  let c : ℝ := -L e0 1 2
  have hLe0 : L e0 = c • crossMat e0 := by
    ext i j
    fin_cases i <;> fin_cases j <;> simp [crossMat, e0, c, h01, h02]
    · linarith [hskew0 0 0]
    · linarith [hskew0 0 1, h01]
    · linarith [hskew0 1 1]
    · linarith [hskew0 0 2, h02]
    · linarith [hskew0 1 2]
    · linarith [hskew0 2 2]
  -- Step 2: L e1 = c • crossMat e1 via O01h
  have hO01h_e0 : O01h *ᵥ e0 = -e1 := by
    ext i; fin_cases i <;> simp [O01h, elemProj, elemSkew, e0, e1, Matrix.mulVec, dotProduct, Fin.sum_univ_three]
  have hO01h_cross : O01h * crossMat e0 * O01hᵀ = -crossMat e1 := by
    ext i j; fin_cases i <;> fin_cases j <;>
      simp [O01h, elemProj, elemSkew, crossMat, e0, e1, Matrix.mul_apply, Fin.sum_univ_three]
  have hLe1 : L e1 = c • crossMat e1 := by
    have h := hLeq O01h hO01h_mem e0
    rw [hO01h_e0, map_neg, hLe0, Matrix.mul_smul, Matrix.smul_mul, hO01h_cross, smul_neg] at h
    exact neg_inj.mp h
  -- Step 3: L e2 = c • crossMat e2 via O12h
  have hO12h_e1 : O12h *ᵥ e1 = -e2 := by
    ext i; fin_cases i <;> simp [O12h, elemProj, elemSkew, e1, e2, Matrix.mulVec, dotProduct, Fin.sum_univ_three]
  have hO12h_cross : O12h * crossMat e1 * O12hᵀ = -crossMat e2 := by
    ext i j; fin_cases i <;> fin_cases j <;>
      simp [O12h, elemProj, elemSkew, crossMat, e1, e2, Matrix.mul_apply, Fin.sum_univ_three]
  have hLe2 : L e2 = c • crossMat e2 := by
    have h := hLeq O12h hO12h_mem e1
    rw [hO12h_e1, map_neg, hLe1, Matrix.mul_smul, Matrix.smul_mul, hO12h_cross, smul_neg] at h
    exact neg_inj.mp h
  refine ⟨c, fun x => ?_⟩
  have hx : x = x 0 • e0 + x 1 • e1 + x 2 • e2 := by
    ext i; fin_cases i <;> simp [e0, e1, e2]
  conv_lhs => rw [hx]
  rw [map_add, map_add, map_smul, map_smul, map_smul, hLe0, hLe1, hLe2]
  ext i j; fin_cases i <;> fin_cases j <;>
    simp [crossMat, e0, e1, e2] <;> ring

lemma prod_three_flips_six :
    (1 - (2 : ℝ) • elemProj 6 0 1) * (1 - (2 : ℝ) • elemProj 6 2 3) * (1 - (2 : ℝ) • elemProj 6 4 5) = -1 := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [elemProj, Matrix.mul_apply, Fin.sum_univ_six] <;> norm_num

lemma kill_3_6
    {HA : Subgroup (Reversible (BallIndex 3))} {HB : Subgroup (Reversible (BallIndex 6))}
    (hA : BallDynamics 3 HA) (hB : BallDynamics 6 HB)
    {G : Subgroup (Reversible (JointIndex 3 6))}
    {states : Set (JointIndex 3 6 → ℝ)}
    (hGCompact : IsCompact (matrices G))
    (hLocal : ContainsLocalDynamics HA HB G)
    (hStates : AdmissibleComposite G states)
    (D₁ : CommutantDecomp 3 (orthSet HA)) (D₂ : CommutantDecomp 6 (orthSet HB))
    (hdim1 : D₁.dimD = 1) (hk2 : 2 ≤ D₂.k)
    (hWne : WSub (matrices_isClosedMatGroup hGCompact) ≠ ⊥) : False := by
  have hG := matrices_isClosedMatGroup hGCompact
  have hHA := orthSet_isTransitiveOrthGroup hA
  have hHB := orthSet_isTransitiveOrthGroup hB
  have hKron0 : ∀ OA ∈ orthSet HA, ∀ OB ∈ orthSet HB,
      kron (blockDiag1 OA) (blockDiag1 OB) ∈ matrices G :=
    fun OA hOA OB hOB => containsLocalDynamics_kron hLocal hOA hOB
  -- Step 1: Every skew M ∈ so(3) has kron (blockDiag0 M) 1 ∈ lieAlg
  have hall_so3 : ∀ M : Matrix (Fin 3) (Fin 3) ℝ, Mᵀ = -M →
      kron (blockDiag0 M) (1 : Matrix (BallIndex 6) (BallIndex 6) ℝ) ∈ lieAlg (matrices G) := by
    intro M hMskew
    refine bracket_generates_local_A (by omega) (by omega) hA hB hGCompact hLocal hStates
      hHA hHB D₁ D₂ hk2 hKron0 hWne M hMskew ?_ ?_
    · intro f hf
      have hf1 : f = ((1 / (3 : ℝ)) * Matrix.trace f) • (1 : Matrix (Fin 3) (Fin 3) ℝ) := by
        have hr := D₁.E_repr f hf
        rw [Finset.sum_eq_single ⟨0, D₁.hdimD⟩] at hr
        · simpa [D₁.E_zero] using hr
        · intro r _ hr0; exact absurd (Fin.ext (by omega)) hr0
        · intro h; exact absurd (Finset.mem_univ _) h
      rw [hf1, Matrix.mul_smul, Matrix.smul_mul, mul_one, one_mul]
    · intro f hf
      have hf1 : f = ((1 / (3 : ℝ)) * Matrix.trace f) • (1 : Matrix (Fin 3) (Fin 3) ℝ) := by
        have hr := D₁.E_repr f hf
        rw [Finset.sum_eq_single ⟨0, D₁.hdimD⟩] at hr
        · simpa [D₁.E_zero] using hr
        · intro r _ hr0; exact absurd (Fin.ext (by omega)) hr0
        · intro h; exact absurd (Finset.mem_univ _) h
      have htrM : Matrix.trace M = 0 := by
        have h1 : Matrix.trace M = -Matrix.trace M := by
          conv_lhs => rw [← Matrix.trace_transpose, hMskew, Matrix.trace_neg]
        linarith
      rw [hf1, Matrix.mul_smul, mul_one, Matrix.trace_smul, smul_eq_mul, htrM, mul_zero]
  -- Step 2: Enlarge HA to H₁' containing all exp(S) for skew S
  let H₁' : Set (Matrix (Fin 3) (Fin 3) ℝ) :=
    {O | Oᵀ * O = 1 ∧ kron (blockDiag1 O) (1 : Matrix (BallIndex 6) (BallIndex 6) ℝ) ∈ matrices G}
  have hHA_sub : orthSet HA ⊆ H₁' := fun OA hOA =>
    ⟨hHA.orth OA hOA, by have := hKron0 OA hOA 1 hHB.one_mem; rwa [blockDiag1_one] at this⟩
  have hH₁' : IsTransitiveOrthGroup 3 H₁' :=
    { orth := fun O hO => hO.1
      one_mem := ⟨by simp, by rw [blockDiag1_one, kron_one]; exact hG.one_mem⟩
      mul_mem := fun A hA' B hB' =>
        ⟨calc (A * B)ᵀ * (A * B) = Bᵀ * ((Aᵀ * A) * B) := by simp [Matrix.transpose_mul, Matrix.mul_assoc]
           _ = 1 := by rw [hA'.1, one_mul, hB'.1],
         by have := hG.mul_mem _ hA'.2 _ hB'.2; rwa [kron_mul, blockDiag1_mul, one_mul] at this⟩
      inv_mem := fun O hO =>
        ⟨by rw [Matrix.transpose_transpose]; exact mul_eq_one_comm.mp hO.1,
         by
           let g := kron (blockDiag1 O) (1 : Matrix (BallIndex 6) (BallIndex 6) ℝ)
           have hg_orth : g * gᵀ = 1 := by
             apply mul_eq_one_comm.mp
             dsimp only [g]
             rw [kron_transpose, kron_mul, Matrix.transpose_one, one_mul, blockDiag1_transpose,
               blockDiag1_mul, hO.1, blockDiag1_one, kron_one]
           have hinv : g⁻¹ = gᵀ := Matrix.inv_eq_right_inv hg_orth
           have hmem := (hG.inv_mem g hO.2).2
           rw [hinv] at hmem
           simpa [g, kron_transpose, blockDiag1_transpose] using hmem⟩
      transitive := fun x y hx hy => by
        obtain ⟨O, hO, hOx⟩ := hHA.transitive x y hx hy
        exact ⟨O, hHA_sub hO, hOx⟩ }
  have hexp_H₁' : ∀ S : Matrix (Fin 3) (Fin 3) ℝ, Sᵀ = -S → NormedSpace.exp S ∈ H₁' := by
    intro S hS
    refine ⟨exp_skew_orth hS, ?_⟩
    have hmem := hall_so3 S hS 1
    rw [one_smul, exp_kron_blockDiag0_left] at hmem
    exact hmem
  have hKron' : ∀ OA ∈ H₁', ∀ OB ∈ orthSet HB,
      kron (blockDiag1 OA) (blockDiag1 OB) ∈ matrices G := by
    intro OA hOA OB hOB
    have hBmem : kron (1 : Matrix (BallIndex 3) (BallIndex 3) ℝ) (blockDiag1 OB) ∈ matrices G := by
      have := hKron0 1 hHA.one_mem OB hOB; rwa [blockDiag1_one] at this
    have hmul := hG.mul_mem _ hOA.2 _ hBmem
    rwa [kron_mul, mul_one, one_mul] at hmul
  -- Step 3: Equivariant bilinear Φ' for (H₁', orthSet HB)
  obtain ⟨Φ', hΦ'_mem, hΦ'_ne, hΦ'_eq⟩ :=
    exists_equivariant_bilinear (by omega) hH₁' hHB hG hStates hKron' hWne
  obtain ⟨D₁'⟩ := exists_commutantDecomp (by omega) hH₁'
  obtain ⟨L, K, hL_skew, hL_eq, hU_repr, ⟨r0, hLr0_ne⟩, _, _, hV_repr, _⟩ :=
    equivariant_bilinear_decomp (by omega) (by omega) hH₁' hHB D₁' D₂ hG hStates Φ' hΦ'_mem hΦ'_ne hΦ'_eq
  have hc_ex : ∀ r : Fin D₂.dimD, ∃ c : ℝ, ∀ x : Fin 3 → ℝ, L r x = c • crossMat x :=
    fun r => so3_equivariant_skew_eq_crossMat hexp_H₁' (L r) (hL_skew r) (hL_eq r)
  choose c hc using hc_ex
  have hcr0_ne : c r0 ≠ 0 := by
    intro h0; apply hLr0_ne; apply LinearMap.ext; intro x; rw [hc r0 x, h0, zero_smul]; rfl
  -- Invertible E = ∑ r, c r • D₂.E r ∈ commutant (orthSet HB)
  let E : Matrix (Fin 6) (Fin 6) ℝ := ∑ r : Fin D₂.dimD, c r • D₂.E r
  let s2 : ℝ := ∑ r : Fin D₂.dimD, c r * c r
  have hs2_pos : 0 < s2 :=
    Finset.sum_pos' (fun r _ => mul_self_nonneg _) ⟨r0, Finset.mem_univ _, mul_self_pos.mpr hcr0_ne⟩
  have hEEt : E * Eᵀ = s2 • (1 : Matrix (Fin 6) (Fin 6) ℝ) := by
    have h2 : (2 : ℝ) • (E * Eᵀ) = (2 * s2) • (1 : Matrix (Fin 6) (Fin 6) ℝ) := by
      have hexp : E * Eᵀ + E * Eᵀ = ∑ r : Fin D₂.dimD, ∑ s : Fin D₂.dimD,
          (c r * c s) • (D₂.E r * (D₂.E s)ᵀ + D₂.E s * (D₂.E r)ᵀ) := by
        simp only [E, Matrix.transpose_sum, Matrix.transpose_smul, Matrix.sum_mul, Matrix.mul_sum,
          Matrix.smul_mul, Matrix.mul_smul, Finset.smul_sum, smul_smul, smul_add, Finset.sum_add_distrib]
        congr 1
        rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun r _ => Finset.sum_congr rfl fun s _ => by rw [mul_comm]
      have h2eq : (2 : ℝ) • (E * Eᵀ) = E * Eᵀ + E * Eᵀ := by rw [two_smul]
      rw [h2eq, hexp]
      simp_rw [D₂.E_orth_right, smul_smul]
      have hrow : ∀ r : Fin D₂.dimD,
          ∑ s : Fin D₂.dimD, (c r * c s * if r = s then (2 : ℝ) else 0) • (1 : Matrix (Fin 6) (Fin 6) ℝ) =
            (2 * (c r * c r)) • 1 := fun r => by
        rw [Finset.sum_eq_single r]
        · simp only [↓reduceIte]; congr 1; ring
        · intro s _ hsr; simp [Ne.symm hsr]
        · intro h; exact absurd (Finset.mem_univ _) h
      simp_rw [hrow, ← Finset.sum_smul, ← Finset.mul_sum]
      rfl
    ext i j
    have h := congrFun (congrFun h2 i) j
    simp only [Matrix.smul_apply, smul_eq_mul] at h ⊢
    linarith
  have hE_inv : E * (s2⁻¹ • Eᵀ) = 1 := by
    rw [Matrix.mul_smul, hEEt, smul_smul, inv_mul_cancel₀ hs2_pos.ne', one_smul]
  -- Define Ψ x y := Φ' x ((s2⁻¹ • Eᵀ) *ᵥ y) ∈ WSub hG
  let Ψ : (Fin 3 → ℝ) → (Fin 6 → ℝ) → Matrix (JointIndex 3 6) (JointIndex 3 6) ℝ :=
    fun x y => Φ' x ((s2⁻¹ • Eᵀ) *ᵥ y)
  have hΨ_W : ∀ x y, Ψ x y ∈ WSub hG := fun x y => hΦ'_mem x _
  have hΨ_U : ∀ x y z, getU (Ψ x y) z = dotProduct z y • crossMat x := by
    intro x y z
    dsimp only [Ψ]
    rw [hU_repr]
    simp_rw [hc, smul_smul, ← Finset.sum_smul]
    congr 1
    calc ∑ r : Fin D₂.dimD, dotProduct z (D₂.E r *ᵥ ((s2⁻¹ • Eᵀ) *ᵥ y)) * c r
      = dotProduct z ((∑ r : Fin D₂.dimD, c r • D₂.E r) *ᵥ ((s2⁻¹ • Eᵀ) *ᵥ y)) := by
          simp only [Matrix.sum_mulVec, Matrix.smul_mulVec, dotProduct_sum, dotProduct_smul, smul_eq_mul]
          refine Finset.sum_congr rfl fun r _ => by ring
      _ = dotProduct z ((E * (s2⁻¹ • Eᵀ)) *ᵥ y) := by rw [Matrix.mulVec_mulVec]
      _ = dotProduct z y := by rw [hE_inv, Matrix.one_mulVec]
  -- Evaluate at x = e0, u = e1
  let e0 : Fin 3 → ℝ := Pi.single 0 1
  let e1 : Fin 3 → ℝ := Pi.single 1 1
  have he1_unit : dotProduct e1 e1 = 1 := by simp [e1]
  have hVe1 : ∀ y : Fin 6 → ℝ, getV (Ψ e0 y) e1 = 0 := by
    intro y
    dsimp only [Ψ]
    rw [hV_repr]
    refine Finset.sum_eq_zero fun p _ => ?_
    have hp_mem : D₁'.E p ∈ commutant (orthSet HA) := fun OA hOA => D₁'.E_mem p OA (hHA_sub hOA)
    have hp_scalar : D₁'.E p = ((1 / (3 : ℝ)) * Matrix.trace (D₁'.E p)) • (1 : Matrix (Fin 3) (Fin 3) ℝ) := by
      have hr := D₁.E_repr (D₁'.E p) hp_mem
      rw [Finset.sum_eq_single ⟨0, D₁.hdimD⟩] at hr
      · simpa [D₁.E_zero] using hr
      · intro r _ hr0; exact absurd (Fin.ext (by omega)) hr0
      · intro h; exact absurd (Finset.mem_univ _) h
    have hdot0 : dotProduct e1 (D₁'.E p *ᵥ e0) = 0 := by
      rw [hp_scalar, Matrix.smul_mulVec, Matrix.one_mulVec, dotProduct_smul, smul_eq_mul]
      have : dotProduct e1 e0 = 0 := by simp [e0, e1]
      rw [this, mul_zero]
    rw [hdot0, zero_smul]
  -- For any j0 ≠ j1 : Fin 6, Z := -[Ψ e0 e_{j0}, Ψ e0 e_{j1}] = kron 1 (blockDiag0 (elemSkew 6 j0 j1)) ∈ lieAlg!
  have hso6_elem : ∀ j0 j1 : Fin 6, j0 ≠ j1 →
      kron (1 : Matrix (BallIndex 3) (BallIndex 3) ℝ) (blockDiag0 (elemSkew 6 j0 j1)) ∈ lieAlg (matrices G) := by
    intro j0 j1 hj01
    let X := Ψ e0 (Pi.single j0 1)
    let Y := Ψ e0 (Pi.single j1 1)
    let Z := Y * X - X * Y
    have hZ_lie : Z ∈ lieAlg (matrices G) := bracket_mem_lieAlg hG (hΨ_W _ _).1 (hΨ_W _ _).1
    have hRX := lieAlg_tangentRels hStates (hΨ_W e0 (Pi.single j0 1)).1
    have hRY := lieAlg_tangentRels hStates (hΨ_W e0 (Pi.single j1 1)).1
    have hSX := WSub_getS_eq_zero (by omega) hB hG hLocal (hΨ_W e0 (Pi.single j0 1))
    have hSY := WSub_getS_eq_zero (by omega) hB hG hLocal (hΨ_W e0 (Pi.single j1 1))
    have hTX := WSub_getT_eq_zero (by omega) (by omega) hA hG hLocal hStates (hΨ_W e0 (Pi.single j0 1))
    have hTY := WSub_getT_eq_zero (by omega) (by omega) hA hG hLocal hStates (hΨ_W e0 (Pi.single j1 1))
    have hCX := WSub_getC_eq_zero (by omega) (by omega) hA hB hGCompact hLocal hStates (hΨ_W e0 (Pi.single j0 1))
    have hCY := WSub_getC_eq_zero (by omega) (by omega) hA hB hGCompact hLocal hStates (hΨ_W e0 (Pi.single j1 1))
    have hZU : getU Z = 0 := WSub_bracket_getU_eq_zero hRY hSY hTY hCY hRX hSX hTX hCX
    have ⟨hZV, hZC⟩ := getV_and_getC_eq_zero_of_getU_eq_zero (by omega) hStates hZ_lie hZU
    have hRZ := lieAlg_tangentRels hStates hZ_lie
    have hZS : getS Z = 0 := by
      rw [WSub_bracket_getS hRY hSY hRX hSX]
      refine Finset.sum_eq_zero fun q _ => ?_
      rw [hΨ_U, hΨ_U, Matrix.smul_mul, Matrix.mul_smul, Matrix.smul_mul, Matrix.mul_smul,
        smul_smul, smul_smul, mul_comm, sub_self]
    have hZT : getT Z = elemSkew 6 j0 j1 := by
      ext j j'
      rw [WSub_bracket_getT_of_unit hRY hSY hTY hCY hRX hSX hTX hCX hRZ hZC he1_unit j j',
        hVe1, hVe1, Matrix.zero_mul, sub_self, Matrix.zero_apply, add_zero,
        hΨ_U, hΨ_U, hΨ_U, hΨ_U]
      simp only [Matrix.smul_mulVec, smul_dotProduct, dotProduct_smul, smul_eq_mul]
      have hce : dotProduct (crossMat e0 *ᵥ e1) (crossMat e0 *ᵥ e1) = 1 := by
        have hv : crossMat e0 *ᵥ e1 = Pi.single 2 1 := by
          ext i; fin_cases i <;> simp [crossMat, e0, e1, Matrix.mulVec, dotProduct, Fin.sum_univ_three]
        rw [hv]; simp
      have hdot : ∀ a b : Fin 6, dotProduct (Pi.single a (1 : ℝ)) (Pi.single b (1 : ℝ)) =
          if a = b then 1 else 0 := fun a b => by
        by_cases h : a = b <;> simp [h]
      simp only [hce, hdot, mul_one, elemSkew, Matrix.of_apply]
      by_cases h1 : j = j0 <;> by_cases h2 : j' = j1 <;>
        by_cases h3 : j = j1 <;> by_cases h4 : j' = j0 <;> simp_all
    have heq := hRZ.eq_local_of_UVC_zero hZU hZV hZC
    rw [hZS, hZT] at heq
    have hzero_left : kron (blockDiag0 (0 : Matrix (Fin 3) (Fin 3) ℝ))
        (1 : Matrix (BallIndex 6) (BallIndex 6) ℝ) = 0 := by
      ext ⟨a₁, b₁⟩ ⟨a₂, b₂⟩; cases a₁ <;> cases a₂ <;> simp [kron, blockDiag0]
    rw [hzero_left, zero_add] at heq
    exact heq ▸ hZ_lie
  -- Exponentiate 3 disjoint 2-plane rotations in SO(6) and multiply to get kron 1 (blockDiag1 (-1)) ∈ matrices G!
  have hflip : ∀ a b : Fin 6, a ≠ b →
      kron (1 : Matrix (BallIndex 3) (BallIndex 3) ℝ)
        (blockDiag1 (1 - (2 : ℝ) • elemProj 6 a b)) ∈ matrices G := by
    intro a b hab
    have hmem := hso6_elem a b hab Real.pi
    rw [← kron_smul_right, ← blockDiag0_smul, exp_kron_blockDiag0_right,
      exp_pi_of_sq_eq_neg_proj (elemProj_idem a b) (elemProj_mul_elemSkew a b)
        (elemSkew_mul_elemProj a b) (elemSkew_sq hab)] at hmem
    exact hmem
  have hneg1 : kron (1 : Matrix (BallIndex 3) (BallIndex 3) ℝ)
      (blockDiag1 (-1 : Matrix (Fin 6) (Fin 6) ℝ)) ∈ matrices G := by
    have h1 := hG.mul_mem _ (hG.mul_mem _ (hflip 0 1 (by decide)) _ (hflip 2 3 (by decide))) _
      (hflip 4 5 (by decide))
    rw [kron_mul, kron_mul, one_mul, one_mul, blockDiag1_mul, blockDiag1_mul,
      prod_three_flips_six] at h1
    exact h1
  exact hWne (neg_one_right_kills_W (by omega) hG hStates hneg1)

lemma kill_6_3
    {HA : Subgroup (Reversible (BallIndex 6))} {HB : Subgroup (Reversible (BallIndex 3))}
    (hA : BallDynamics 6 HA) (hB : BallDynamics 3 HB)
    {G : Subgroup (Reversible (JointIndex 6 3))}
    {states : Set (JointIndex 6 3 → ℝ)}
    (hGCompact : IsCompact (matrices G))
    (hLocal : ContainsLocalDynamics HA HB G)
    (hStates : AdmissibleComposite G states)
    (D₁ : CommutantDecomp 6 (orthSet HA)) (D₂ : CommutantDecomp 3 (orthSet HB))
    (hk1 : 2 ≤ D₁.k) (hdim2 : D₂.dimD = 1)
    (hWne : WSub (matrices_isClosedMatGroup hGCompact) ≠ ⊥) : False := by
  have hG := matrices_isClosedMatGroup hGCompact
  have hHA := orthSet_isTransitiveOrthGroup hA
  have hHB := orthSet_isTransitiveOrthGroup hB
  have hKron0 : ∀ OA ∈ orthSet HA, ∀ OB ∈ orthSet HB,
      kron (blockDiag1 OA) (blockDiag1 OB) ∈ matrices G :=
    fun OA hOA OB hOB => containsLocalDynamics_kron hLocal hOA hOB
  have hall_so3 : ∀ M : Matrix (Fin 3) (Fin 3) ℝ, Mᵀ = -M →
      kron (1 : Matrix (BallIndex 6) (BallIndex 6) ℝ) (blockDiag0 M) ∈ lieAlg (matrices G) := by
    intro M hMskew
    refine bracket_generates_local_B (by omega) (by omega) hA hB hGCompact hLocal hStates
      hHA hHB D₁ D₂ hk1 hKron0 hWne M hMskew ?_ ?_
    · intro f hf
      have hf1 : f = ((1 / (3 : ℝ)) * Matrix.trace f) • (1 : Matrix (Fin 3) (Fin 3) ℝ) := by
        have hr := D₂.E_repr f hf
        rw [Finset.sum_eq_single ⟨0, D₂.hdimD⟩] at hr
        · simpa [D₂.E_zero] using hr
        · intro r _ hr0; exact absurd (Fin.ext (by omega)) hr0
        · intro h; exact absurd (Finset.mem_univ _) h
      rw [hf1, Matrix.mul_smul, Matrix.smul_mul, mul_one, one_mul]
    · intro f hf
      have hf1 : f = ((1 / (3 : ℝ)) * Matrix.trace f) • (1 : Matrix (Fin 3) (Fin 3) ℝ) := by
        have hr := D₂.E_repr f hf
        rw [Finset.sum_eq_single ⟨0, D₂.hdimD⟩] at hr
        · simpa [D₂.E_zero] using hr
        · intro r _ hr0; exact absurd (Fin.ext (by omega)) hr0
        · intro h; exact absurd (Finset.mem_univ _) h
      have htrM : Matrix.trace M = 0 := by
        have h1 : Matrix.trace M = -Matrix.trace M := by
          conv_lhs => rw [← Matrix.trace_transpose, hMskew, Matrix.trace_neg]
        linarith
      rw [hf1, Matrix.mul_smul, mul_one, Matrix.trace_smul, smul_eq_mul, htrM, mul_zero]
  let H₂' : Set (Matrix (Fin 3) (Fin 3) ℝ) :=
    {O | Oᵀ * O = 1 ∧ kron (1 : Matrix (BallIndex 6) (BallIndex 6) ℝ) (blockDiag1 O) ∈ matrices G}
  have hHB_sub : orthSet HB ⊆ H₂' := fun OB hOB =>
    ⟨hHB.orth OB hOB, by have := hKron0 1 hHA.one_mem OB hOB; rwa [blockDiag1_one] at this⟩
  have hH₂' : IsTransitiveOrthGroup 3 H₂' :=
    { orth := fun O hO => hO.1
      one_mem := ⟨by simp, by rw [blockDiag1_one, kron_one]; exact hG.one_mem⟩
      mul_mem := fun A hA' B hB' =>
        ⟨calc (A * B)ᵀ * (A * B) = Bᵀ * ((Aᵀ * A) * B) := by simp [Matrix.transpose_mul, Matrix.mul_assoc]
           _ = 1 := by rw [hA'.1, one_mul, hB'.1],
         by have := hG.mul_mem _ hA'.2 _ hB'.2; rwa [kron_mul, blockDiag1_mul, one_mul] at this⟩
      inv_mem := fun O hO =>
        ⟨by rw [Matrix.transpose_transpose]; exact mul_eq_one_comm.mp hO.1,
         by
           let g := kron (1 : Matrix (BallIndex 6) (BallIndex 6) ℝ) (blockDiag1 O)
           have hg_orth : g * gᵀ = 1 := by
             apply mul_eq_one_comm.mp
             dsimp only [g]
             rw [kron_transpose, kron_mul, Matrix.transpose_one, one_mul, blockDiag1_transpose,
               blockDiag1_mul, hO.1, blockDiag1_one, kron_one]
           have hinv : g⁻¹ = gᵀ := Matrix.inv_eq_right_inv hg_orth
           have hmem := (hG.inv_mem g hO.2).2
           rw [hinv] at hmem
           simpa [g, kron_transpose, blockDiag1_transpose] using hmem⟩
      transitive := fun x y hx hy => by
        obtain ⟨O, hO, hOx⟩ := hHB.transitive x y hx hy
        exact ⟨O, hHB_sub hO, hOx⟩ }
  have hexp_H₂' : ∀ S : Matrix (Fin 3) (Fin 3) ℝ, Sᵀ = -S → NormedSpace.exp S ∈ H₂' := by
    intro S hS
    refine ⟨exp_skew_orth hS, ?_⟩
    have hmem := hall_so3 S hS 1
    rw [one_smul, exp_kron_blockDiag0_right] at hmem
    exact hmem
  have hKron' : ∀ OA ∈ orthSet HA, ∀ OB ∈ H₂',
      kron (blockDiag1 OA) (blockDiag1 OB) ∈ matrices G := by
    intro OA hOA OB hOB
    have hAmem : kron (blockDiag1 OA) (1 : Matrix (BallIndex 3) (BallIndex 3) ℝ) ∈ matrices G := by
      have := hKron0 OA hOA 1 hHB.one_mem; rwa [blockDiag1_one] at this
    have hmul := hG.mul_mem _ hAmem _ hOB.2
    rwa [kron_mul, mul_one, one_mul] at hmul
  obtain ⟨Φ', hΦ'_mem, hΦ'_ne, hΦ'_eq⟩ :=
    exists_equivariant_bilinear (by omega) hHA hH₂' hG hStates hKron' hWne
  obtain ⟨D₂'⟩ := exists_commutantDecomp (by omega) hH₂'
  obtain ⟨L, K, _, _, hU_repr, _, hK_skew, hK_eq, hV_repr, ⟨p0, hKp0_ne⟩⟩ :=
    equivariant_bilinear_decomp (by omega) (by omega) hHA hH₂' D₁ D₂' hG hStates Φ' hΦ'_mem hΦ'_ne hΦ'_eq
  have hc_ex : ∀ p : Fin D₁.dimD, ∃ c : ℝ, ∀ y : Fin 3 → ℝ, K p y = c • crossMat y :=
    fun p => so3_equivariant_skew_eq_crossMat hexp_H₂' (K p) (hK_skew p) (hK_eq p)
  choose c hc using hc_ex
  have hcp0_ne : c p0 ≠ 0 := by
    intro h0; apply hKp0_ne; apply LinearMap.ext; intro y; rw [hc p0 y, h0, zero_smul]; rfl
  let E : Matrix (Fin 6) (Fin 6) ℝ := ∑ p : Fin D₁.dimD, c p • D₁.E p
  let s2 : ℝ := ∑ p : Fin D₁.dimD, c p * c p
  have hs2_pos : 0 < s2 :=
    Finset.sum_pos' (fun p _ => mul_self_nonneg _) ⟨p0, Finset.mem_univ _, mul_self_pos.mpr hcp0_ne⟩
  have hEEt : E * Eᵀ = s2 • (1 : Matrix (Fin 6) (Fin 6) ℝ) := by
    have h2 : (2 : ℝ) • (E * Eᵀ) = (2 * s2) • (1 : Matrix (Fin 6) (Fin 6) ℝ) := by
      have hexp : E * Eᵀ + E * Eᵀ = ∑ p : Fin D₁.dimD, ∑ q : Fin D₁.dimD,
          (c p * c q) • (D₁.E p * (D₁.E q)ᵀ + D₁.E q * (D₁.E p)ᵀ) := by
        simp only [E, Matrix.transpose_sum, Matrix.transpose_smul, Matrix.sum_mul, Matrix.mul_sum,
          Matrix.smul_mul, Matrix.mul_smul, Finset.smul_sum, smul_smul, smul_add, Finset.sum_add_distrib]
        congr 1
        rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun p _ => Finset.sum_congr rfl fun q _ => by rw [mul_comm]
      have h2eq : (2 : ℝ) • (E * Eᵀ) = E * Eᵀ + E * Eᵀ := by rw [two_smul]
      rw [h2eq, hexp]
      simp_rw [D₁.E_orth_right, smul_smul]
      have hrow : ∀ p : Fin D₁.dimD,
          ∑ q : Fin D₁.dimD, (c p * c q * if p = q then (2 : ℝ) else 0) • (1 : Matrix (Fin 6) (Fin 6) ℝ) =
            (2 * (c p * c p)) • 1 := fun p => by
        rw [Finset.sum_eq_single p]
        · simp only [↓reduceIte]; congr 1; ring
        · intro q _ hqp; simp [Ne.symm hqp]
        · intro h; exact absurd (Finset.mem_univ _) h
      simp_rw [hrow, ← Finset.sum_smul, ← Finset.mul_sum]
      rfl
    ext i j
    have h := congrFun (congrFun h2 i) j
    simp only [Matrix.smul_apply, smul_eq_mul] at h ⊢
    linarith
  have hE_inv : E * (s2⁻¹ • Eᵀ) = 1 := by
    rw [Matrix.mul_smul, hEEt, smul_smul, inv_mul_cancel₀ hs2_pos.ne', one_smul]
  let Ψ : (Fin 6 → ℝ) → (Fin 3 → ℝ) → Matrix (JointIndex 6 3) (JointIndex 6 3) ℝ :=
    fun x y => Φ' ((s2⁻¹ • Eᵀ) *ᵥ x) y
  have hΨ_W : ∀ x y, Ψ x y ∈ WSub hG := fun x y => hΦ'_mem _ y
  have hΨ_V : ∀ x y w, getV (Ψ x y) w = dotProduct w x • crossMat y := by
    intro x y w
    dsimp only [Ψ]
    rw [hV_repr]
    simp_rw [hc, smul_smul, ← Finset.sum_smul]
    congr 1
    calc ∑ p : Fin D₁.dimD, dotProduct w (D₁.E p *ᵥ ((s2⁻¹ • Eᵀ) *ᵥ x)) * c p
      = dotProduct w ((∑ p : Fin D₁.dimD, c p • D₁.E p) *ᵥ ((s2⁻¹ • Eᵀ) *ᵥ x)) := by
          simp only [Matrix.sum_mulVec, Matrix.smul_mulVec, dotProduct_sum, dotProduct_smul, smul_eq_mul]
          refine Finset.sum_congr rfl fun p _ => by ring
      _ = dotProduct w ((E * (s2⁻¹ • Eᵀ)) *ᵥ x) := by rw [Matrix.mulVec_mulVec]
      _ = dotProduct w x := by rw [hE_inv, Matrix.one_mulVec]
  let e0 : Fin 3 → ℝ := Pi.single 0 1
  let e1 : Fin 3 → ℝ := Pi.single 1 1
  have he1_unit : dotProduct e1 e1 = 1 := by simp [e1]
  have hUe1 : ∀ x : Fin 6 → ℝ, getU (Ψ x e0) e1 = 0 := by
    intro x
    dsimp only [Ψ]
    rw [hU_repr]
    refine Finset.sum_eq_zero fun r _ => ?_
    have hr_mem : D₂'.E r ∈ commutant (orthSet HB) := fun OB hOB => D₂'.E_mem r OB (hHB_sub hOB)
    have hr_scalar : D₂'.E r = ((1 / (3 : ℝ)) * Matrix.trace (D₂'.E r)) • (1 : Matrix (Fin 3) (Fin 3) ℝ) := by
      have hr := D₂.E_repr (D₂'.E r) hr_mem
      rw [Finset.sum_eq_single ⟨0, D₂.hdimD⟩] at hr
      · simpa [D₂.E_zero] using hr
      · intro s _ hs0; exact absurd (Fin.ext (by omega)) hs0
      · intro h; exact absurd (Finset.mem_univ _) h
    have hdot0 : dotProduct e1 (D₂'.E r *ᵥ e0) = 0 := by
      rw [hr_scalar, Matrix.smul_mulVec, Matrix.one_mulVec, dotProduct_smul, smul_eq_mul]
      have : dotProduct e1 e0 = 0 := by simp [e0, e1]
      rw [this, mul_zero]
    rw [hdot0, zero_smul]
  have hso6_elem : ∀ i0 i1 : Fin 6, i0 ≠ i1 →
      kron (blockDiag0 (elemSkew 6 i0 i1)) (1 : Matrix (BallIndex 3) (BallIndex 3) ℝ) ∈ lieAlg (matrices G) := by
    intro i0 i1 hi01
    let X := Ψ (Pi.single i0 1) e0
    let Y := Ψ (Pi.single i1 1) e0
    let Z := Y * X - X * Y
    have hZ_lie : Z ∈ lieAlg (matrices G) := bracket_mem_lieAlg hG (hΨ_W _ _).1 (hΨ_W _ _).1
    have hRX := lieAlg_tangentRels hStates (hΨ_W (Pi.single i0 1) e0).1
    have hRY := lieAlg_tangentRels hStates (hΨ_W (Pi.single i1 1) e0).1
    have hSX := WSub_getS_eq_zero (by omega) hB hG hLocal (hΨ_W (Pi.single i0 1) e0)
    have hSY := WSub_getS_eq_zero (by omega) hB hG hLocal (hΨ_W (Pi.single i1 1) e0)
    have hTX := WSub_getT_eq_zero (by omega) (by omega) hA hG hLocal hStates (hΨ_W (Pi.single i0 1) e0)
    have hTY := WSub_getT_eq_zero (by omega) (by omega) hA hG hLocal hStates (hΨ_W (Pi.single i1 1) e0)
    have hCX := WSub_getC_eq_zero (by omega) (by omega) hA hB hGCompact hLocal hStates (hΨ_W (Pi.single i0 1) e0)
    have hCY := WSub_getC_eq_zero (by omega) (by omega) hA hB hGCompact hLocal hStates (hΨ_W (Pi.single i1 1) e0)
    have hZU : getU Z = 0 := WSub_bracket_getU_eq_zero hRY hSY hTY hCY hRX hSX hTX hCX
    have ⟨hZV, hZC⟩ := getV_and_getC_eq_zero_of_getU_eq_zero (by omega) hStates hZ_lie hZU
    have hRZ := lieAlg_tangentRels hStates hZ_lie
    have hZT : getT Z = 0 := by
      rw [WSub_bracket_getT hRY hTY hRX hTX]
      refine Finset.sum_eq_zero fun p _ => ?_
      rw [hΨ_V, hΨ_V, Matrix.smul_mul, Matrix.mul_smul, Matrix.smul_mul, Matrix.mul_smul,
        smul_smul, smul_smul, mul_comm, sub_self]
    have hZS : getS Z = elemSkew 6 i0 i1 := by
      ext i i'
      rw [WSub_bracket_getS_of_unit hRY hSY hTY hCY hRX hSX hTX hCX hRZ hZC he1_unit i i',
        hUe1, hUe1, Matrix.zero_mul, sub_self, Matrix.zero_apply, add_zero,
        hΨ_V, hΨ_V, hΨ_V, hΨ_V]
      simp only [Matrix.smul_mulVec, smul_dotProduct, dotProduct_smul, smul_eq_mul]
      have hce : dotProduct (crossMat e0 *ᵥ e1) (crossMat e0 *ᵥ e1) = 1 := by
        have hv : crossMat e0 *ᵥ e1 = Pi.single 2 1 := by
          ext k; fin_cases k <;> simp [crossMat, e0, e1, Matrix.mulVec, dotProduct, Fin.sum_univ_three]
        rw [hv]; simp
      have hdot : ∀ a b : Fin 6, dotProduct (Pi.single a (1 : ℝ)) (Pi.single b (1 : ℝ)) =
          if a = b then 1 else 0 := fun a b => by
        by_cases h : a = b <;> simp [h]
      simp only [hce, hdot, mul_one, elemSkew, Matrix.of_apply]
      by_cases h1 : i = i0 <;> by_cases h2 : i' = i1 <;>
        by_cases h3 : i = i1 <;> by_cases h4 : i' = i0 <;> simp_all
    have heq := hRZ.eq_local_of_UVC_zero hZU hZV hZC
    rw [hZS, hZT] at heq
    have hzero_right : kron (1 : Matrix (BallIndex 6) (BallIndex 6) ℝ)
        (blockDiag0 (0 : Matrix (Fin 3) (Fin 3) ℝ)) = 0 := by
      ext ⟨a₁, b₁⟩ ⟨a₂, b₂⟩; cases b₁ <;> cases b₂ <;> simp [kron, blockDiag0]
    rw [hzero_right, add_zero] at heq
    exact heq ▸ hZ_lie
  have hflip : ∀ a b : Fin 6, a ≠ b →
      kron (blockDiag1 (1 - (2 : ℝ) • elemProj 6 a b))
        (1 : Matrix (BallIndex 3) (BallIndex 3) ℝ) ∈ matrices G := by
    intro a b hab
    have hmem := hso6_elem a b hab Real.pi
    rw [← kron_smul_left, ← blockDiag0_smul, exp_kron_blockDiag0_left,
      exp_pi_of_sq_eq_neg_proj (elemProj_idem a b) (elemProj_mul_elemSkew a b)
        (elemSkew_mul_elemProj a b) (elemSkew_sq hab)] at hmem
    exact hmem
  have hneg1 : kron (blockDiag1 (-1 : Matrix (Fin 6) (Fin 6) ℝ))
      (1 : Matrix (BallIndex 3) (BallIndex 3) ℝ) ∈ matrices G := by
    have h1 := hG.mul_mem _ (hG.mul_mem _ (hflip 0 1 (by decide)) _ (hflip 2 3 (by decide))) _
      (hflip 4 5 (by decide))
    rw [kron_mul, kron_mul, one_mul, one_mul, blockDiag1_mul, blockDiag1_mul,
      prod_three_flips_six] at h1
    exact h1
  exact hWne (neg_one_left_kills_W (by omega) hG hStates hneg1)

/-! ## Section 9: Main Vanishing Theorem & Final Assembly -/

lemma WSub_eq_bot_of_unequal {m n : ℕ} (hm : 2 ≤ m) (hn : 2 ≤ n) (hne : m ≠ n)
    {HA : Subgroup (Reversible (BallIndex m))} {HB : Subgroup (Reversible (BallIndex n))}
    (hA : BallDynamics m HA) (hB : BallDynamics n HB)
    {G : Subgroup (Reversible (JointIndex m n))}
    (hGCompact : IsCompact (matrices G))
    (hLocal : ContainsLocalDynamics HA HB G)
    {states : Set (JointIndex m n → ℝ)} (hStates : AdmissibleComposite G states) :
    WSub (matrices_isClosedMatGroup hGCompact) = ⊥ := by
  by_contra hWne
  have hG := matrices_isClosedMatGroup hGCompact
  have hHA := orthSet_isTransitiveOrthGroup hA
  have hHB := orthSet_isTransitiveOrthGroup hB
  have hKron : ∀ OA ∈ orthSet HA, ∀ OB ∈ orthSet HB,
      kron (blockDiag1 OA) (blockDiag1 OB) ∈ matrices G :=
    fun OA hOA OB hOB => containsLocalDynamics_kron hLocal hOA hOB
  obtain ⟨D₁⟩ := exists_commutantDecomp hm hHA
  obtain ⟨D₂⟩ := exists_commutantDecomp hn hHB
  -- Rule out k = 1 on either side
  have hk1_ge2 : 2 ≤ D₁.k := by
    by_contra hlt
    have hk1 : D₁.k = 1 := by have := D₁.hk; omega
    have hneg_mem : (-1 : Matrix (Fin m) (Fin m) ℝ) ∈ orthSet HA :=
      neg_one_mem_of_k_eq_one hm hHA D₁ hk1
    have hg := hKron (-1) hneg_mem 1 hHB.one_mem
    rw [blockDiag1_one] at hg
    exact hWne (neg_one_left_kills_W hn hG hStates hg)
  have hk2_ge2 : 2 ≤ D₂.k := by
    by_contra hlt
    have hk2 : D₂.k = 1 := by have := D₂.hk; omega
    have hneg_mem : (-1 : Matrix (Fin n) (Fin n) ℝ) ∈ orthSet HB :=
      neg_one_mem_of_k_eq_one hn hHB D₂ hk2
    have hg := hKron 1 hHA.one_mem (-1) hneg_mem
    rw [blockDiag1_one] at hg
    exact hWne (neg_one_right_kills_W hn hG hStates hg)
  -- Two-block rotations on both sides
  have hgenA := bracket_generates_local_A hm hn hA hB hGCompact hLocal hStates hHA hHB D₁ D₂ hk2_ge2 hKron hWne
  have hgenB := bracket_generates_local_B hm hn hA hB hGCompact hLocal hStates hHA hHB D₁ D₂ hk1_ge2 hKron hWne
  have htwoA : ∀ a b : Fin D₁.k, a ≠ b →
      kron (blockDiag1 (1 - (2 : ℝ) • (D₁.P a + D₁.P b)))
        (1 : Matrix (BallIndex n) (BallIndex n) ℝ) ∈ matrices G := by
    intro a b hab
    obtain ⟨M, hMskew, hMcomm, hMtr, hQ2, hQM, hMQ, hM2⟩ := exists_twoBlockRot hm hHA D₁ hab
    have hmem := hgenA M hMskew hMcomm hMtr Real.pi
    rw [← kron_smul_left, ← blockDiag0_smul, exp_kron_blockDiag0_left,
      exp_pi_of_sq_eq_neg_proj hQ2 hQM hMQ hM2] at hmem
    exact hmem
  have htwoB : ∀ a b : Fin D₂.k, a ≠ b →
      kron (1 : Matrix (BallIndex m) (BallIndex m) ℝ)
        (blockDiag1 (1 - (2 : ℝ) • (D₂.P a + D₂.P b))) ∈ matrices G := by
    intro a b hab
    obtain ⟨M, hMskew, hMcomm, hMtr, hQ2, hQM, hMQ, hM2⟩ := exists_twoBlockRot hn hHB D₂ hab
    have hmem := hgenB M hMskew hMcomm hMtr Real.pi
    rw [← kron_smul_right, ← blockDiag0_smul, exp_kron_blockDiag0_right,
      exp_pi_of_sq_eq_neg_proj hQ2 hQM hMQ hM2] at hmem
    exact hmem
  -- Rule out k = 2
  have hk1_ne2 : D₁.k ≠ 2 := by
    intro hk2
    let a0 : Fin D₁.k := ⟨0, by omega⟩
    let a1 : Fin D₁.k := ⟨1, by omega⟩
    have hne01 : a0 ≠ a1 := by intro h; have := congrArg Fin.val h; simp [a0, a1] at this
    have hsum : D₁.P a0 + D₁.P a1 = 1 := by
      have h1 := D₁.P_sum
      have hpair : (Finset.univ : Finset (Fin D₁.k)) = {a0, a1} := by
        ext x; simp only [Finset.mem_univ, Finset.mem_insert, Finset.mem_singleton, true_iff]
        have hx : x.val < 2 := hk2 ▸ x.isLt
        by_cases h0 : x.val = 0
        · left; exact Fin.ext h0
        · right; exact Fin.ext (by dsimp [a1]; omega)
      rw [hpair, Finset.sum_pair hne01] at h1
      exact h1
    have hmem := htwoA a0 a1 hne01
    rw [hsum] at hmem
    have hneg : (1 : Matrix (Fin m) (Fin m) ℝ) - (2 : ℝ) • (1 : Matrix (Fin m) (Fin m) ℝ) = -1 := by
      ext i j; simp; ring
    rw [hneg] at hmem
    exact hWne (neg_one_left_kills_W hn hG hStates hmem)
  have hk2_ne2 : D₂.k ≠ 2 := by
    intro hk2
    let a0 : Fin D₂.k := ⟨0, by omega⟩
    let a1 : Fin D₂.k := ⟨1, by omega⟩
    have hne01 : a0 ≠ a1 := by intro h; have := congrArg Fin.val h; simp [a0, a1] at this
    have hsum : D₂.P a0 + D₂.P a1 = 1 := by
      have h1 := D₂.P_sum
      have hpair : (Finset.univ : Finset (Fin D₂.k)) = {a0, a1} := by
        ext x; simp only [Finset.mem_univ, Finset.mem_insert, Finset.mem_singleton, true_iff]
        have hx : x.val < 2 := hk2 ▸ x.isLt
        by_cases h0 : x.val = 0
        · left; exact Fin.ext h0
        · right; exact Fin.ext (by dsimp [a1]; omega)
      rw [hpair, Finset.sum_pair hne01] at h1
      exact h1
    have hmem := htwoB a0 a1 hne01
    rw [hsum] at hmem
    have hneg : (1 : Matrix (Fin n) (Fin n) ℝ) - (2 : ℝ) • (1 : Matrix (Fin n) (Fin n) ℝ) = -1 := by
      ext i j; simp; ring
    rw [hneg] at hmem
    exact hWne (neg_one_right_kills_W hn hG hStates hmem)
  -- Rule out k ≥ 4
  have hk1_lt4 : ¬4 ≤ D₁.k := fun hk4 => hWne (even_sign_group_kills_W_A hn D₁ hk4 hG hStates htwoA)
  have hk2_lt4 : ¬4 ≤ D₂.k := fun hk4 => hWne (even_sign_group_kills_W_B hn D₂ hk4 hG hStates htwoB)
  have hk1_eq3 : D₁.k = 3 := by omega
  have hk2_eq3 : D₂.k = 3 := by omega
  -- Rule out dimD ≥ 3
  have hdim1_le2 : D₁.dimD ≤ 2 := by
    by_contra hgt
    have hdim3 : 3 ≤ D₁.dimD := by omega
    have hsingle : ∀ a : Fin D₁.k,
        kron (blockDiag1 (1 - (2 : ℝ) • D₁.P a))
          (1 : Matrix (BallIndex n) (BallIndex n) ℝ) ∈ matrices G := by
      intro a
      obtain ⟨M₁, M₂, hM₁s, hM₂s, hMc, hMtr, hPA, hAP, hA2⟩ :=
        exists_singleBlock_bracket hm hHA D₁ hdim3 hk1_eq3 a
      have h1 := hgenA M₁ hM₁s (fun f hf => (hMc f hf).1) (fun f hf => (hMtr f hf).1)
      have h2 := hgenA M₂ hM₂s (fun f hf => (hMc f hf).2) (fun f hf => (hMtr f hf).2)
      have hbr := bracket_mem_lieAlg hG h1 h2
      have hbr_eq : kron (blockDiag0 M₁) (1 : Matrix (BallIndex n) (BallIndex n) ℝ) *
            kron (blockDiag0 M₂) 1 -
          kron (blockDiag0 M₂) 1 * kron (blockDiag0 M₁) 1 =
          kron (blockDiag0 (M₁ * M₂ - M₂ * M₁)) 1 := by
        rw [kron_mul, kron_mul, mul_one]
        ext ⟨a₁, b₁⟩ ⟨a₂, b₂⟩
        cases a₁ <;> cases a₂ <;> simp [kron, blockDiag0, Matrix.mul_apply, Fintype.sum_option, sub_mul]
      rw [hbr_eq] at hbr
      have hsc := smul_mem_lieAlg hG (1 / 2 : ℝ) hbr
      rw [← kron_smul_left, ← blockDiag0_smul] at hsc
      have hmem := hsc Real.pi
      rw [← kron_smul_left, ← blockDiag0_smul, exp_kron_blockDiag0_left,
        exp_pi_of_sq_eq_neg_proj (D₁.P_idem a) hPA hAP hA2] at hmem
      exact hmem
    let a0 : Fin D₁.k := ⟨0, by omega⟩
    let a1 : Fin D₁.k := ⟨1, by omega⟩
    let a2 : Fin D₁.k := ⟨2, by omega⟩
    have h01 : a0 ≠ a1 := by intro h; have := congrArg Fin.val h; simp [a0, a1] at this
    have h02 : a0 ≠ a2 := by intro h; have := congrArg Fin.val h; simp [a0, a2] at this
    have h12 : a1 ≠ a2 := by intro h; have := congrArg Fin.val h; simp [a1, a2] at this
    have hprod : (1 - (2 : ℝ) • D₁.P a0) * (1 - (2 : ℝ) • D₁.P a1) * (1 - (2 : ℝ) • D₁.P a2) = -1 := by
      have hsum : D₁.P a0 + D₁.P a1 + D₁.P a2 = 1 := by
        have h1 := D₁.P_sum
        have htri : (Finset.univ : Finset (Fin D₁.k)) = {a0, a1, a2} := by
          ext x; simp only [Finset.mem_univ, Finset.mem_insert, Finset.mem_singleton, true_iff]
          have hx : x.val < 3 := hk1_eq3 ▸ x.isLt
          by_cases hx0 : x.val = 0
          · left; exact Fin.ext hx0
          · by_cases hx1 : x.val = 1
            · right; left; exact Fin.ext hx1
            · right; right; exact Fin.ext (by dsimp [a2]; omega)
        rw [htri, Finset.sum_insert (by simp [h01, h02]), Finset.sum_pair h12] at h1
        rw [add_assoc]; exact h1
      have h01_mul : (1 - (2 : ℝ) • D₁.P a0) * (1 - (2 : ℝ) • D₁.P a1) =
          1 - (2 : ℝ) • D₁.P a0 - (2 : ℝ) • D₁.P a1 := by
        simp only [Matrix.sub_mul, Matrix.mul_sub, one_mul, mul_one, Matrix.smul_mul, Matrix.mul_smul,
          D₁.P_orth a0 a1 h01, smul_zero, sub_zero]
      rw [h01_mul]
      simp only [Matrix.sub_mul, Matrix.mul_sub, one_mul, mul_one, Matrix.smul_mul, Matrix.mul_smul,
        D₁.P_orth a0 a2 h02, D₁.P_orth a1 a2 h12, smul_zero, sub_zero]
      have : (1 : Matrix (Fin m) (Fin m) ℝ) - (2 : ℝ) • D₁.P a0 - (2 : ℝ) • D₁.P a1 - (2 : ℝ) • D₁.P a2 =
          1 - (2 : ℝ) • (D₁.P a0 + D₁.P a1 + D₁.P a2) := by ext i j; simp; ring
      rw [this, hsum]; ext i j; simp; ring
    have hneg := hG.mul_mem _ (hG.mul_mem _ (hsingle a0) _ (hsingle a1)) _ (hsingle a2)
    rw [kron_mul, kron_mul, one_mul, one_mul, blockDiag1_mul, blockDiag1_mul, hprod] at hneg
    exact hWne (neg_one_left_kills_W hn hG hStates hneg)
  have hdim2_le2 : D₂.dimD ≤ 2 := by
    by_contra hgt
    have hdim3 : 3 ≤ D₂.dimD := by omega
    have hsingle : ∀ a : Fin D₂.k,
        kron (1 : Matrix (BallIndex m) (BallIndex m) ℝ)
          (blockDiag1 (1 - (2 : ℝ) • D₂.P a)) ∈ matrices G := by
      intro a
      obtain ⟨M₁, M₂, hM₁s, hM₂s, hMc, hMtr, hPA, hAP, hA2⟩ :=
        exists_singleBlock_bracket hn hHB D₂ hdim3 hk2_eq3 a
      have h1 := hgenB M₁ hM₁s (fun f hf => (hMc f hf).1) (fun f hf => (hMtr f hf).1)
      have h2 := hgenB M₂ hM₂s (fun f hf => (hMc f hf).2) (fun f hf => (hMtr f hf).2)
      have hbr := bracket_mem_lieAlg hG h1 h2
      have hbr_eq : kron (1 : Matrix (BallIndex m) (BallIndex m) ℝ) (blockDiag0 M₁) *
            kron 1 (blockDiag0 M₂) -
          kron 1 (blockDiag0 M₂) * kron 1 (blockDiag0 M₁) =
          kron 1 (blockDiag0 (M₁ * M₂ - M₂ * M₁)) := by
        rw [kron_mul, kron_mul, one_mul]
        ext ⟨a₁, b₁⟩ ⟨a₂, b₂⟩
        cases b₁ <;> cases b₂ <;> simp [kron, blockDiag0, Matrix.mul_apply, Fintype.sum_option, mul_sub]
      rw [hbr_eq] at hbr
      have hsc := smul_mem_lieAlg hG (1 / 2 : ℝ) hbr
      rw [← kron_smul_right, ← blockDiag0_smul] at hsc
      have hmem := hsc Real.pi
      rw [← kron_smul_right, ← blockDiag0_smul, exp_kron_blockDiag0_right,
        exp_pi_of_sq_eq_neg_proj (D₂.P_idem a) hPA hAP hA2] at hmem
      exact hmem
    let a0 : Fin D₂.k := ⟨0, by omega⟩
    let a1 : Fin D₂.k := ⟨1, by omega⟩
    let a2 : Fin D₂.k := ⟨2, by omega⟩
    have h01 : a0 ≠ a1 := by intro h; have := congrArg Fin.val h; simp [a0, a1] at this
    have h02 : a0 ≠ a2 := by intro h; have := congrArg Fin.val h; simp [a0, a2] at this
    have h12 : a1 ≠ a2 := by intro h; have := congrArg Fin.val h; simp [a1, a2] at this
    have hprod : (1 - (2 : ℝ) • D₂.P a0) * (1 - (2 : ℝ) • D₂.P a1) * (1 - (2 : ℝ) • D₂.P a2) = -1 := by
      have hsum : D₂.P a0 + D₂.P a1 + D₂.P a2 = 1 := by
        have h1 := D₂.P_sum
        have htri : (Finset.univ : Finset (Fin D₂.k)) = {a0, a1, a2} := by
          ext x; simp only [Finset.mem_univ, Finset.mem_insert, Finset.mem_singleton, true_iff]
          have hx : x.val < 3 := hk2_eq3 ▸ x.isLt
          by_cases hx0 : x.val = 0
          · left; exact Fin.ext hx0
          · by_cases hx1 : x.val = 1
            · right; left; exact Fin.ext hx1
            · right; right; exact Fin.ext (by dsimp [a2]; omega)
        rw [htri, Finset.sum_insert (by simp [h01, h02]), Finset.sum_pair h12] at h1
        rw [add_assoc]; exact h1
      have h01_mul : (1 - (2 : ℝ) • D₂.P a0) * (1 - (2 : ℝ) • D₂.P a1) =
          1 - (2 : ℝ) • D₂.P a0 - (2 : ℝ) • D₂.P a1 := by
        simp only [Matrix.sub_mul, Matrix.mul_sub, one_mul, mul_one, Matrix.smul_mul, Matrix.mul_smul,
          D₂.P_orth a0 a1 h01, smul_zero, sub_zero]
      rw [h01_mul]
      simp only [Matrix.sub_mul, Matrix.mul_sub, one_mul, mul_one, Matrix.smul_mul, Matrix.mul_smul,
        D₂.P_orth a0 a2 h02, D₂.P_orth a1 a2 h12, smul_zero, sub_zero]
      have : (1 : Matrix (Fin n) (Fin n) ℝ) - (2 : ℝ) • D₂.P a0 - (2 : ℝ) • D₂.P a1 - (2 : ℝ) • D₂.P a2 =
          1 - (2 : ℝ) • (D₂.P a0 + D₂.P a1 + D₂.P a2) := by ext i j; simp; ring
      rw [this, hsum]; ext i j; simp; ring
    have hneg := hG.mul_mem _ (hG.mul_mem _ (hsingle a0) _ (hsingle a1)) _ (hsingle a2)
    rw [kron_mul, kron_mul, one_mul, one_mul, blockDiag1_mul, blockDiag1_mul, hprod] at hneg
    exact hWne (neg_one_right_kills_W hn hG hStates hneg)
  -- Remaining cases: (m = 3, n = 6) or (m = 6, n = 3)!
  have hm_eq : m = 3 * D₁.dimD := D₁.hdk.trans (by rw [hk1_eq3])
  have hn_eq : n = 3 * D₂.dimD := D₂.hdk.trans (by rw [hk2_eq3])
  have h1ge : 1 ≤ D₁.dimD := D₁.hdimD
  have h2ge : 1 ≤ D₂.dimD := D₂.hdimD
  have hcases : (D₁.dimD = 1 ∧ D₂.dimD = 2) ∨ (D₁.dimD = 2 ∧ D₂.dimD = 1) := by omega
  rcases hcases with ⟨hd1, hd2⟩ | ⟨hd1, hd2⟩
  · have hm3 : m = 3 := by omega
    have hn6 : n = 6 := by omega
    subst hm3; subst hn6
    exact kill_3_6 hA hB hGCompact hLocal hStates D₁ D₂ hd1 hk2_ge2 hWne
  · have hm6 : m = 6 := by omega
    have hn3 : n = 3 := by omega
    subst hm6; subst hn3
    exact kill_6_3 hA hB hGCompact hLocal hStates D₁ D₂ hk1_ge2 hd2 hWne

theorem main_unequal_ball_dynamics_preserve_products
    {m n : ℕ} (hm : 2 ≤ m) (hn : 2 ≤ n) (hne : m ≠ n)
    (HA : Subgroup (Reversible (BallIndex m))) (HB : Subgroup (Reversible (BallIndex n)))
    (hA : BallDynamics m HA) (hB : BallDynamics n HB)
    (G : Subgroup (Reversible (JointIndex m n)))
    (hGCompact : IsCompact (matrices G)) (hGConnected : IsConnected (matrices G))
    (hLocal : ContainsLocalDynamics HA HB G)
    (states : Set (JointIndex m n → ℝ)) (hStates : AdmissibleComposite G states) :
    ∀ T ∈ G, Set.MapsTo T (productStates m n) (productStates m n) := by
  have hG := matrices_isClosedMatGroup hGCompact
  have hWbot : WSub hG = ⊥ := WSub_eq_bot_of_unequal hm hn hne hA hB hGCompact hLocal hStates
  -- Subgroup L of local orthogonal tensor products
  let L : Set (Matrix (JointIndex m n) (JointIndex m n) ℝ) :=
    {M | ∃ (OA : Matrix (Fin m) (Fin m) ℝ) (OB : Matrix (Fin n) (Fin n) ℝ),
      OAᵀ * OA = 1 ∧ OBᵀ * OB = 1 ∧ M = kron (blockDiag1 OA) (blockDiag1 OB)}
  have hL1 : (1 : Matrix (JointIndex m n) (JointIndex m n) ℝ) ∈ L :=
    ⟨1, 1, by simp, by simp, by rw [blockDiag1_one, blockDiag1_one, kron_one]⟩
  have hLmul : ∀ A ∈ L, ∀ B ∈ L, A * B ∈ L := by
    rintro _ ⟨OA₁, OB₁, hOA₁, hOB₁, rfl⟩ _ ⟨OA₂, OB₂, hOA₂, hOB₂, rfl⟩
    refine ⟨OA₁ * OA₂, OB₁ * OB₂, ?_, ?_, ?_⟩
    · calc (OA₁ * OA₂)ᵀ * (OA₁ * OA₂) = OA₂ᵀ * ((OA₁ᵀ * OA₁) * OA₂) := by simp [Matrix.transpose_mul, Matrix.mul_assoc]
        _ = 1 := by rw [hOA₁, one_mul, hOA₂]
    · calc (OB₁ * OB₂)ᵀ * (OB₁ * OB₂) = OB₂ᵀ * ((OB₁ᵀ * OB₁) * OB₂) := by simp [Matrix.transpose_mul, Matrix.mul_assoc]
        _ = 1 := by rw [hOB₁, one_mul, hOB₂]
    · rw [kron_mul, blockDiag1_mul, blockDiag1_mul]
  have hLinv : ∀ A ∈ L, A⁻¹ ∈ L := by
    rintro _ ⟨OA, OB, hOA, hOB, rfl⟩
    refine ⟨OAᵀ, OBᵀ, by rw [Matrix.transpose_transpose]; exact mul_eq_one_comm.mp hOA,
      by rw [Matrix.transpose_transpose]; exact mul_eq_one_comm.mp hOB, ?_⟩
    apply Matrix.inv_eq_right_inv
    rw [kron_mul, blockDiag1_mul, blockDiag1_mul, mul_eq_one_comm.mp hOA,
      mul_eq_one_comm.mp hOB, blockDiag1_one, blockDiag1_one, kron_one]
  have hExp : ∀ X ∈ lieAlg (matrices G), NormedSpace.exp X ∈ L := by
    intro X hX
    have hloc : X ∈ localSub hG := lieAlg_subset_localSub_of_WSub_eq_bot hG hWbot hX
    have hR := lieAlg_tangentRels hStates hX
    have ⟨hV, hC⟩ := getV_and_getC_eq_zero_of_getU_eq_zero hm hStates hX hloc.2
    have hdecomp := hR.eq_local_of_UVC_zero hloc.2 hV hC
    have hcomm : Commute
        (kron (blockDiag0 (getS X)) (1 : Matrix (BallIndex n) (BallIndex n) ℝ))
        (kron (1 : Matrix (BallIndex m) (BallIndex m) ℝ) (blockDiag0 (getT X))) := by
      change kron (blockDiag0 (getS X)) 1 * kron 1 (blockDiag0 (getT X)) =
        kron 1 (blockDiag0 (getT X)) * kron (blockDiag0 (getS X)) 1
      rw [kron_mul, kron_mul, mul_one, one_mul, one_mul, mul_one]
    refine ⟨NormedSpace.exp (getS X), NormedSpace.exp (getT X),
      exp_skew_orth hR.getS_skew, exp_skew_orth hR.getT_skew, ?_⟩
    conv_lhs => rw [hdecomp]
    rw [Matrix.exp_add_of_commute _ _ hcomm,
      exp_kron_blockDiag0_left, exp_kron_blockDiag0_right, kron_mul, mul_one, one_mul]
  have hsub : matrices G ⊆ L := subset_of_exp_lieAlg_subset hG hGConnected L hL1 hLmul hLinv hExp
  -- Conclude: every T ∈ G maps productStates m n to productStates m n!
  intro T hT z hz
  rcases hz with ⟨x, hx, y, hy, rfl⟩
  have hTmat : LinearMap.toMatrix' T.toLinearMap ∈ L := hsub ⟨T, hT, rfl⟩
  rcases hTmat with ⟨OA, OB, hOA, hOB, hTeq⟩
  have hx_eq : x = hatVec (fun i => x (some i)) := by
    ext α; cases α with | none => exact hx.1 | some i => rfl
  have hy_eq : y = hatVec (fun j => y (some j)) := by
    ext β; cases β with | none => exact hy.1 | some j => rfl
  have hTapply : T (product x y) = product (blockDiag1 OA *ᵥ x) (blockDiag1 OB *ᵥ y) := by
    have h1 : T (product x y) = LinearMap.toMatrix' T.toLinearMap *ᵥ product x y :=
      (toMatrix'_mulVec_eq T (product x y)).symm
    rw [h1, hTeq, kron_mulVec_product]
  rw [hTapply]
  refine ⟨blockDiag1 OA *ᵥ x, ?_, blockDiag1 OB *ᵥ y, ?_, rfl⟩
  · rw [hx_eq, blockDiag1_mulVec_hatVec, hatVec_mem_ballStates, dotProduct_orth_mulVec hOA]
    exact (hatVec_mem_ballStates _).mp (hx_eq ▸ hx)
  · rw [hy_eq, blockDiag1_mulVec_hatVec, hatVec_mem_ballStates, dotProduct_orth_mulVec hOB]
    exact (hatVec_mem_ballStates _).mp (hy_eq ▸ hy)

end PC007068Final

end

/-- No-interaction conjecture for locally tomographic composites of unequal-dimensional balls. -/
theorem pc007068_unequal_ball_dynamics_preserve_products
    {m n : ℕ} (hm : 2 ≤ m) (hn : 2 ≤ n) (hne : m ≠ n)
    (HA : Subgroup (Reversible (BallIndex m))) (HB : Subgroup (Reversible (BallIndex n)))
    (hA : BallDynamics m HA) (hB : BallDynamics n HB)
    (G : Subgroup (Reversible (JointIndex m n)))
    (hGCompact : IsCompact (matrices G)) (hGConnected : IsConnected (matrices G))
    (hLocal : ContainsLocalDynamics HA HB G)
    (states : Set (JointIndex m n → ℝ)) (hStates : AdmissibleComposite G states) :
    ∀ T ∈ G, Set.MapsTo T (productStates m n) (productStates m n) := by
  exact PC007068Final.main_unequal_ball_dynamics_preserve_products hm hn hne HA HB hA hB G hGCompact hGConnected hLocal states hStates
