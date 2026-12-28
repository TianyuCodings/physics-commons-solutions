import Mathlib

open MeasureTheory
open scoped BigOperators ENNReal NNReal

namespace PhysicsCommons.PC001815

universe u

/-- Each measurement setting assigns a probability vector to every tuple of preparations. -/
structure OperationalTable (settings : ℕ) where
  copies : Fin settings → ℕ
  outcomes : Fin settings → ℕ
  copies_pos : ∀ s, 0 < copies s
  probability : (s : Fin settings) → (Fin (copies s) → Bool) → Fin (outcomes s) → ℝ≥0
  normalized : ∀ s x, ∑ o, probability s x o = 1

variable {settings : ℕ}

/-- Some direct single-copy setting gives different probabilities for the two preparations. -/
def OperationalTable.SingleCopyDistinct (p : OperationalTable settings) : Prop :=
  ∃ s : Fin settings, p.copies s = 1 ∧
    ∃ o : Fin (p.outcomes s), p.probability s (fun _ => false) o ≠
      p.probability s (fun _ => true) o

/-- Even with the other inputs of any joint test fixed, the two possible outcome laws overlap. -/
def OperationalTable.NoPerfectSingleUse (p : OperationalTable settings) : Prop :=
  ∀ (s : Fin settings) (x : Fin (p.copies s) → Bool) (i : Fin (p.copies s)),
    ∃ o : Fin (p.outcomes s),
      0 < p.probability s (Function.update x i false) o ∧
      0 < p.probability s (Function.update x i true) o

/-- A setting has conclusive exclusion if every outcome is ruled out by some input tuple. -/
def OperationalTable.HasConclusiveExclusion (p : OperationalTable settings) : Prop :=
  ∃ s : Fin settings, ∀ o : Fin (p.outcomes s),
    ∃ x : Fin (p.copies s) → Bool, p.probability s x o = 0

/-- Preparation independence is imposed by the product law in `OntologicalModel.predicted`. -/
structure OntologicalModel (p : OperationalTable settings) (Λ : Type u) [MeasurableSpace Λ] where
  preparation : Bool → ProbabilityMeasure Λ
  response : (s : Fin settings) → Fin (p.outcomes s) → (Fin (p.copies s) → Λ) → ℝ≥0∞
  measurable_response : ∀ s o, Measurable (response s o)
  response_normalized : ∀ s latent, ∑ o, response s o latent = 1

variable {p : OperationalTable settings} {Λ : Type u} [MeasurableSpace Λ]

/-- Probabilities predicted by the setting's response on independently sampled ontic states. -/
noncomputable def OntologicalModel.predicted (model : OntologicalModel p Λ) (s : Fin settings)
    (x : Fin (p.copies s) → Bool) (o : Fin (p.outcomes s)) : ℝ≥0∞ :=
  ∫⁻ latent, model.response s o latent ∂(Measure.pi fun i => (model.preparation (x i) : Measure Λ))

/-- Uniform absolute error per conditional probability, including excluded outcomes. -/
def OntologicalModel.Fits (model : OntologicalModel p Λ) (ε : ℝ≥0) : Prop :=
  ∀ s x o, model.predicted s x o ≤ (p.probability s x o : ℝ≥0∞) + ε ∧
    (p.probability s x o : ℝ≥0∞) ≤ model.predicted s x o + ε

/-- Mass of the greatest common submeasure of the two single-copy preparation laws. -/
noncomputable def OntologicalModel.overlap (model : OntologicalModel p Λ) : ℝ≥0∞ :=
  ((model.preparation false : Measure Λ) ⊓ (model.preparation true : Measure Λ)) Set.univ

/-- Probability of a common label (`none`) or a preparation-specific label (`some b`). -/
def labelWeight (q : ℝ≥0) (b : Bool) : Option Bool → ℝ≥0
  | none => q
  | some c => if c = b then 1 - q else 0

/-- Finite feasibility constraints for a fixed proposed overlap and cellwise error. -/
def OperationalTable.OverlapFeasible (p : OperationalTable settings) (q ε : ℝ≥0) : Prop :=
  ∃ response :
      (s : Fin settings) → (Fin (p.copies s) → Option Bool) → Fin (p.outcomes s) → ℝ≥0,
    (∀ s z, ∑ o, response s z o = 1) ∧
    ∀ s x o,
      let prediction := ∑ z, (∏ i, labelWeight q (x i) (z i)) * response s z o
      prediction ≤ p.probability s x o + ε ∧ p.probability s x o ≤ prediction + ε

section Helpers

private theorem pi_mono {Ω : Type u} [MeasurableSpace Ω] {n : ℕ}
    (small large : Fin n → Measure Ω)
    (hle : ∀ i, small i ≤ large i) : Measure.pi small ≤ Measure.pi large := by
  have hout : (OuterMeasure.pi fun i ↦ (small i).toOuterMeasure) ≤
      (OuterMeasure.pi fun i ↦ (large i).toOuterMeasure) := by
    apply OuterMeasure.le_pi.mpr
    intro box _
    exact (OuterMeasure.pi_pi_le _ box).trans (Finset.prod_le_prod fun i _ ↦ hle i (box i))
  apply Measure.le_iff.mpr
  intro s hs
  simp only [Measure.pi, toMeasure_apply _ _ hs]
  exact hout s

private theorem labelWeight_sum (q : ℝ≥0) (hq : q ≤ 1) (b : Bool) :
    ∑ c : Option Bool, labelWeight q b c = 1 := by
  cases b <;> simp [labelWeight, Fintype.sum_option, add_tsub_cancel_of_le hq]

private theorem measure_finsetSum_apply {Ω : Type u} [MeasurableSpace Ω] {ι : Type*}
    (s : Finset ι) (μ : ι → Measure Ω) (A : Set Ω) :
    (∑ i ∈ s, μ i) A = ∑ i ∈ s, μ i A := by
  classical
  induction s using Finset.induction_on with
  | empty => simp
  | insert a t ha ih => simp [Finset.sum_insert ha, Measure.add_apply, ih]

private theorem measure_eq_of_le_of_univ_eq {Ω : Type u} [MeasurableSpace Ω]
    {μ ν : Measure Ω} [IsFiniteMeasure ν] (hle : μ ≤ ν) (huniv : μ Set.univ = ν Set.univ) :
    μ = ν := by
  have : IsFiniteMeasure μ := isFiniteMeasure_of_le _ hle
  have h0 : (ν - μ) Set.univ = 0 := by
    rw [Measure.sub_apply MeasurableSet.univ hle, huniv, tsub_self]
  have hsub : ν - μ = 0 := Measure.measure_univ_eq_zero.mp h0
  have hcancel := Measure.sub_add_cancel_of_le hle
  rw [hsub, zero_add] at hcancel
  exact hcancel

private theorem exists_erasure_decomposition {Ω : Type u} [MeasurableSpace Ω]
    (μ : Bool → ProbabilityMeasure Ω) (q : ℝ≥0) (hq : q ≤ 1)
    (hq_le : (q : ℝ≥0∞) ≤ ((μ false : Measure Ω) ⊓ (μ true : Measure Ω)) Set.univ) :
    ∃ ν : Option Bool → Measure Ω,
      (∀ c, IsProbabilityMeasure (ν c)) ∧
      ∀ b : Bool, (μ b : Measure Ω) = ∑ c : Option Bool, (labelWeight q b c : ℝ≥0∞) • ν c := by
  let m : Measure Ω := (μ false : Measure Ω) ⊓ (μ true : Measure Ω)
  have hm_le : ∀ b : Bool, m ≤ (μ b : Measure Ω) := by
    intro b
    cases b
    · exact inf_le_left
    · exact inf_le_right
  have : IsFiniteMeasure m := isFiniteMeasure_of_le _ (hm_le false)
  by_cases hq0 : q = 0
  · refine ⟨fun c => match c with | none => (μ false : Measure Ω) | some b => (μ b : Measure Ω),
      ?_, ?_⟩
    · intro c
      cases c <;> infer_instance
    · intro b
      cases b <;> simp [hq0, labelWeight, Fintype.sum_option]
  · by_cases hq1 : q = 1
    · have hm_univ : m Set.univ = 1 := by
        apply le_antisymm
        · exact (hm_le false Set.univ).trans_eq measure_univ
        · simpa [hq1] using hq_le
      have hm_eq : ∀ b : Bool, m = (μ b : Measure Ω) := fun b =>
        measure_eq_of_le_of_univ_eq (hm_le b) (by rw [hm_univ, measure_univ])
      refine ⟨fun _ => m, fun _ => ⟨hm_univ⟩, ?_⟩
      intro b
      cases b <;> simp [hq1, labelWeight, Fintype.sum_option, (hm_eq _).symm]
    · have hq_lt : q < 1 := lt_of_le_of_ne hq hq1
      have h1mq_ne : (1 - q : ℝ≥0) ≠ 0 := ne_of_gt (tsub_pos_of_lt hq_lt)
      have hm_ne_zero : m Set.univ ≠ 0 := by
        intro h0
        rw [h0, le_zero_iff] at hq_le
        exact hq0 (ENNReal.coe_eq_zero.mp hq_le)
      have hm_ne_top : m Set.univ ≠ ⊤ := measure_ne_top m Set.univ
      let α : ℝ≥0∞ := (q : ℝ≥0∞) / m Set.univ
      have hα_le : α ≤ 1 := ENNReal.div_le_of_le_mul (by simpa using hq_le)
      let c_meas : Measure Ω := α • m
      have hc_le : ∀ b : Bool, c_meas ≤ (μ b : Measure Ω) := by
        intro b
        apply Measure.le_iff.mpr
        intro s _
        calc
          c_meas s = α * m s := rfl
          _ ≤ 1 * m s := by gcongr
          _ = m s := one_mul _
          _ ≤ (μ b : Measure Ω) s := hm_le b s
      have : IsFiniteMeasure c_meas := isFiniteMeasure_of_le _ (hc_le false)
      have hc_univ : c_meas Set.univ = (q : ℝ≥0∞) := by
        change α * m Set.univ = (q : ℝ≥0∞)
        exact ENNReal.div_mul_cancel hm_ne_zero hm_ne_top
      have hsub_univ : ∀ b : Bool, ((μ b : Measure Ω) - c_meas) Set.univ = ((1 - q : ℝ≥0) : ℝ≥0∞) := by
        intro b
        rw [Measure.sub_apply MeasurableSet.univ (hc_le b), measure_univ, hc_univ,
          ENNReal.coe_sub, ENNReal.coe_one]
      let ν : Option Bool → Measure Ω
        | none => (m Set.univ)⁻¹ • m
        | some b => (((1 - q : ℝ≥0) : ℝ≥0∞))⁻¹ • ((μ b : Measure Ω) - c_meas)
      have h1mq_enn_ne0 : ((1 - q : ℝ≥0) : ℝ≥0∞) ≠ 0 := ENNReal.coe_ne_zero.mpr h1mq_ne
      have h1mq_enn_neTop : ((1 - q : ℝ≥0) : ℝ≥0∞) ≠ ⊤ := ENNReal.coe_ne_top
      refine ⟨ν, ?_, ?_⟩
      · intro c
        cases c with
        | none =>
          refine ⟨?_⟩
          change (m Set.univ)⁻¹ * m Set.univ = 1
          exact ENNReal.inv_mul_cancel hm_ne_zero hm_ne_top
        | some b =>
          refine ⟨?_⟩
          change (((1 - q : ℝ≥0) : ℝ≥0∞))⁻¹ * ((μ b : Measure Ω) - c_meas) Set.univ = 1
          rw [hsub_univ b]
          exact ENNReal.inv_mul_cancel h1mq_enn_ne0 h1mq_enn_neTop
      · intro b
        have hnone : (q : ℝ≥0∞) • ν none = c_meas := by
          change (q : ℝ≥0∞) • ((m Set.univ)⁻¹ • m) = α • m
          rw [smul_smul]
          rfl
        have hsome : ((1 - q : ℝ≥0) : ℝ≥0∞) • ν (some b) = (μ b : Measure Ω) - c_meas := by
          change ((1 - q : ℝ≥0) : ℝ≥0∞) • ((((1 - q : ℝ≥0) : ℝ≥0∞))⁻¹ • ((μ b : Measure Ω) - c_meas)) = _
          rw [smul_smul, ENNReal.mul_inv_cancel h1mq_enn_ne0 h1mq_enn_neTop, one_smul]
        cases b
        · simp only [Fintype.sum_option, Fintype.sum_bool, labelWeight, reduceCtorEq, ↓reduceIte,
            ENNReal.coe_zero, zero_smul, zero_add]
          rw [hnone, hsome, add_comm, Measure.sub_add_cancel_of_le (hc_le false)]
        · simp only [Fintype.sum_option, Fintype.sum_bool, labelWeight, reduceCtorEq, ↓reduceIte,
            ENNReal.coe_zero, zero_smul, add_zero]
          rw [hnone, hsome, add_comm, Measure.sub_add_cancel_of_le (hc_le true)]

private theorem pi_finsetSum_smul {Ω : Type u} [MeasurableSpace Ω] {n : ℕ} {C : Type*} [Fintype C]
    (w : Fin n → C → ℝ≥0∞) (hw : ∀ i c, w i c ≠ ⊤)
    (ν : C → Measure Ω) [∀ c, IsFiniteMeasure (ν c)] :
    Measure.pi (fun i => ∑ c : C, w i c • ν c) =
      ∑ z : Fin n → C, (∏ i, w i (z i)) • Measure.pi (fun i => ν (z i)) := by
  have hfin : ∀ i, IsFiniteMeasure (∑ c : C, w i c • ν c) := by
    intro i
    refine ⟨?_⟩
    rw [measure_finsetSum_apply]
    exact ENNReal.sum_lt_top.mpr fun c _ =>
      ENNReal.mul_lt_top (lt_top_iff_ne_top.mpr (hw i c)) (measure_lt_top (ν c) Set.univ)
  refine Measure.pi_eq (fun s _ => ?_)
  rw [measure_finsetSum_apply]
  calc
    ∑ z : Fin n → C, ((∏ i, w i (z i)) • Measure.pi (fun i => ν (z i))) (Set.univ.pi s)
        = ∑ z : Fin n → C, (∏ i, w i (z i)) * ∏ i, ν (z i) (s i) := by
          refine Finset.sum_congr rfl fun z _ => ?_
          simp [Measure.smul_apply, Measure.pi_pi]
    _ = ∑ z : Fin n → C, ∏ i, (w i (z i) * ν (z i) (s i)) := by
          refine Finset.sum_congr rfl fun z _ => ?_
          rw [← Finset.prod_mul_distrib]
    _ = ∏ i, ∑ c : C, w i c * ν c (s i) := (Fintype.prod_sum fun i c => w i c * ν c (s i)).symm
    _ = ∏ i, (∑ c : C, w i c • ν c) (s i) := by
          refine Finset.prod_congr rfl fun i _ => ?_
          rw [measure_finsetSum_apply]
          rfl

private theorem mutuallySingular_iff_inf_univ_eq_zero {Ω : Type u} [MeasurableSpace Ω]
    (μ ν : Measure Ω) [IsFiniteMeasure μ] [IsFiniteMeasure ν] :
    μ ⟂ₘ ν ↔ (μ ⊓ ν) Set.univ = 0 := by
  constructor
  · rintro ⟨s, hs, hμ, hν⟩
    apply le_antisymm _ bot_le
    calc
      (μ ⊓ ν) Set.univ = (μ ⊓ ν) s + (μ ⊓ ν) sᶜ := (measure_add_measure_compl hs).symm
      _ ≤ μ s + ν sᶜ := add_le_add ((inf_le_left : μ ⊓ ν ≤ μ) s) ((inf_le_right : μ ⊓ ν ≤ ν) sᶜ)
      _ = 0 := by rw [hμ, hν, add_zero]
  · intro h0
    let f : Ω → ℝ≥0∞ := fun x => min (μ.rnDeriv ν x) 1
    have hf_meas : Measurable f := (Measure.measurable_rnDeriv μ ν).min measurable_const
    let ρ : Measure Ω := ν.withDensity f
    have hρ_le_μ : ρ ≤ μ :=
      (withDensity_mono (Filter.Eventually.of_forall fun _ => min_le_left _ _)).trans
        (Measure.withDensity_rnDeriv_le μ ν)
    have hρ_le_ν : ρ ≤ ν := by
      calc
        ν.withDensity f ≤ ν.withDensity 1 :=
          withDensity_mono (Filter.Eventually.of_forall fun _ => min_le_right _ _)
        _ = ν := withDensity_one
    have hρ_univ : ρ Set.univ = 0 :=
      le_antisymm ((le_inf hρ_le_μ hρ_le_ν Set.univ).trans_eq h0) bot_le
    have hint : ∫⁻ x, f x ∂ν = 0 := by
      simpa [ρ, withDensity_apply _ MeasurableSet.univ] using hρ_univ
    have hae : f =ᵐ[ν] 0 := (lintegral_eq_zero_iff hf_meas).mp hint
    have hrn : μ.rnDeriv ν =ᵐ[ν] 0 := by
      filter_upwards [hae] with x hx
      rcases min_choice (μ.rnDeriv ν x) 1 with h | h
      · exact h.symm.trans hx
      · exact absurd (h.symm.trans hx) one_ne_zero
    have hwd : ν.withDensity (μ.rnDeriv ν) = 0 := by
      rw [withDensity_congr_ae hrn, withDensity_zero]
    have hdec := μ.haveLebesgueDecomposition_add ν
    rw [hwd, add_zero] at hdec
    rw [hdec]
    exact Measure.mutuallySingular_singularPart μ ν

private theorem one_sub_pow_le_mul_real (x : ℝ) (hx0 : 0 ≤ x) (hx1 : x ≤ 1) (n : ℕ) :
    1 - (1 - x) ^ n ≤ (n : ℝ) * x := by
  induction n with
  | zero => simp
  | succ k ih =>
    have h1 : (1 - x) ^ k ≤ 1 := pow_le_one₀ (by linarith) (by linarith)
    have h2 : (1 - x) ^ k * x ≤ x := by nlinarith
    push_cast
    rw [pow_succ]
    linarith

private theorem one_sub_pow_le_mul (q : ℝ≥0) (hq : q ≤ 1) (n : ℕ) :
    1 - (1 - q) ^ n ≤ (n : ℝ≥0) * q := by
  have hpow_le : (1 - q) ^ n ≤ 1 := pow_le_one₀ bot_le tsub_le_self
  rw [← NNReal.coe_le_coe, NNReal.coe_sub hpow_le, NNReal.coe_pow, NNReal.coe_sub hq,
    NNReal.coe_one, NNReal.coe_mul, NNReal.coe_natCast]
  exact one_sub_pow_le_mul_real q q.coe_nonneg hq n

private def certifyingIdx (x : Fin 2 → Bool) : Fin 4 :=
  match x 0, x 1 with
  | false, false => 0
  | false, true => 1
  | true, false => 2
  | true, true => 3

private noncomputable def certifyingTable : OperationalTable 2 where
  copies := fun s => match s with | ⟨0, _⟩ => 1 | ⟨1, _⟩ => 2
  outcomes := fun s => match s with | ⟨0, _⟩ => 2 | ⟨1, _⟩ => 4
  copies_pos := by
    intro s
    match s with
    | ⟨0, _⟩ => exact Nat.zero_lt_one
    | ⟨1, _⟩ => exact Nat.zero_lt_two
  probability := fun s =>
    match s with
    | ⟨0, _⟩ => fun x o =>
      match x 0, o with
      | false, ⟨0, _⟩ => 1
      | false, ⟨1, _⟩ => 0
      | true, ⟨0, _⟩ => (2 : ℝ≥0)⁻¹
      | true, ⟨1, _⟩ => (2 : ℝ≥0)⁻¹
    | ⟨1, _⟩ => fun x o =>
      if o = certifyingIdx x then 0 else (3 : ℝ≥0)⁻¹
  normalized := by
    intro s x
    match s with
    | ⟨0, _⟩ =>
      cases hx : x 0
      · simp [Fin.sum_univ_two, hx]
      · simp [Fin.sum_univ_two, hx]
        norm_num
    | ⟨1, _⟩ =>
      cases h0 : x 0 <;> cases h1 : x 1 <;>
        simp [Fin.sum_univ_four, certifyingIdx, h0, h1] <;> norm_num

private theorem certifyingTable_props :
    certifyingTable.SingleCopyDistinct ∧
    certifyingTable.NoPerfectSingleUse ∧
    certifyingTable.HasConclusiveExclusion := by
  refine ⟨?_, ?_, ?_⟩
  · refine ⟨⟨0, by decide⟩, rfl, ⟨0, by decide⟩, ?_⟩
    change (1 : ℝ≥0) ≠ (2 : ℝ≥0)⁻¹
    norm_num
  · intro s
    match s with
    | ⟨0, _⟩ =>
      intro x i
      dsimp only [certifyingTable] at x i ⊢
      fin_cases i
      refine ⟨0, ?_, ?_⟩
      · change (0 : ℝ≥0) < 1
        norm_num
      · change (0 : ℝ≥0) < (2 : ℝ≥0)⁻¹
        norm_num
    | ⟨1, _⟩ =>
      intro x i
      dsimp only [certifyingTable] at x i ⊢
      fin_cases i
      · cases h1 : x 1
        · refine ⟨1, ?_, ?_⟩ <;>
            simp [certifyingIdx, Function.update, h1]
        · refine ⟨0, ?_, ?_⟩ <;>
            simp [certifyingIdx, Function.update, h1]
      · cases h0 : x 0
        · refine ⟨2, ?_, ?_⟩ <;>
            simp [certifyingIdx, Function.update, h0]
        · refine ⟨0, ?_, ?_⟩ <;>
            simp [certifyingIdx, Function.update, h0]
  · refine ⟨⟨1, by decide⟩, fun o => ?_⟩
    fin_cases o
    · exact ⟨fun _ => false, by simp [certifyingTable, certifyingIdx]⟩
    · exact ⟨![false, true], by simp [certifyingTable, certifyingIdx]⟩
    · exact ⟨![true, false], by simp [certifyingTable, certifyingIdx]⟩
    · exact ⟨fun _ => true, by simp [certifyingTable, certifyingIdx]⟩

private theorem exists_exact_bool_model {k : ℕ} (p : OperationalTable k) :
    ∃ model : @OntologicalModel k p Bool ⊤, model.Fits 0 := by
  let : MeasurableSpace Bool := ⊤
  have : MeasurableSingletonClass Bool := ⟨fun _ => trivial⟩
  have hmeasPi : ∀ (n : ℕ) (f : (Fin n → Bool) → ℝ≥0∞), Measurable f := by
    intro n f t _
    have : MeasurableSingletonClass (Fin n → Bool) :=
      ⟨fun x => by rw [← Set.univ_pi_singleton]; exact MeasurableSet.univ_pi fun _ => trivial⟩
    exact (Set.to_countable _).measurableSet
  let model : @OntologicalModel k p Bool ⊤ :=
    { preparation := fun b => ⟨Measure.dirac b, Measure.dirac.isProbabilityMeasure⟩
      response := fun s o latent => (p.probability s latent o : ℝ≥0∞)
      measurable_response := fun s o => hmeasPi (p.copies s) _
      response_normalized := fun s latent => by
        rw [← ENNReal.ofNNReal_finsetSum, p.normalized, ENNReal.coe_one] }
  refine ⟨model, fun s x o => ?_⟩
  have : MeasurableSingletonClass (Fin (p.copies s) → Bool) :=
    ⟨fun y => by rw [← Set.univ_pi_singleton]; exact MeasurableSet.univ_pi fun _ => trivial⟩
  have hpred : model.predicted s x o = (p.probability s x o : ℝ≥0∞) := by
    unfold OntologicalModel.predicted
    rw [lintegral_fintype]
    rw [Finset.sum_eq_single x]
    · simp [model, Measure.pi_singleton]
    · intro y _ hyx
      have ⟨i, hi⟩ : ∃ i, y i ≠ x i := by
        by_contra hall
        push Not at hall
        exact hyx (funext hall)
      have hprod : (Measure.pi fun j => (model.preparation (x j) : Measure Bool)) {y} = 0 := by
        rw [Measure.pi_singleton]
        refine Finset.prod_eq_zero (Finset.mem_univ i) ?_
        simp [model, Measure.dirac_apply' _ (measurableSet_singleton _), Set.indicator, hi.symm]
      rw [hprod, mul_zero]
    · intro hx
      exact absurd (Finset.mem_univ x) hx
  simp [hpred]

private theorem exists_pos_overlap_feasible_of_not_exclusion {k : ℕ} (p : OperationalTable k)
    (hno : ¬ p.HasConclusiveExclusion) :
    ∃ q : ℝ≥0, 0 < q ∧ q ≤ 1 ∧ p.OverlapFeasible q 0 := by
  classical
  have hex : ∀ s : Fin k, ∃ o : Fin (p.outcomes s), ∀ x, 0 < p.probability s x o := by
    intro s
    by_contra h
    push Not at h
    apply hno
    refine ⟨s, fun o => ?_⟩
    obtain ⟨x, hx⟩ := h o
    exact ⟨x, le_antisymm hx bot_le⟩
  choose ostar hostar using hex
  let m : Fin k → ℝ≥0 := fun s =>
    Finset.univ.inf' Finset.univ_nonempty (fun x => p.probability s x (ostar s))
  have hm_pos : ∀ s, 0 < m s := fun s =>
    (Finset.lt_inf'_iff Finset.univ_nonempty).mpr fun x _ => hostar s x
  have hm_le : ∀ s x, m s ≤ p.probability s x (ostar s) := fun s x =>
    Finset.inf'_le _ (Finset.mem_univ x)
  let S : Finset ℝ≥0 := insert 1 (Finset.univ.image m)
  have hS_ne : S.Nonempty := Finset.insert_nonempty _ _
  let M : ℝ≥0 := S.inf' hS_ne id
  have hM_pos : 0 < M := by
    refine (Finset.lt_inf'_iff hS_ne).mpr fun r hr => ?_
    rcases Finset.mem_insert.mp hr with rfl | hr'
    · exact zero_lt_one
    · rcases Finset.mem_image.mp hr' with ⟨s, _, rfl⟩
      exact hm_pos s
  have hM_le_one : M ≤ 1 := Finset.inf'_le id (Finset.mem_insert_self 1 _)
  have hM_le_p : ∀ s x, M ≤ p.probability s x (ostar s) := fun s x =>
    (Finset.inf'_le id (Finset.mem_insert_of_mem (Finset.mem_image_of_mem m (Finset.mem_univ s)))).trans
      (hm_le s x)
  let N : ℕ := (∑ s : Fin k, p.copies s) + 1
  have hcopies_le_N : ∀ s : Fin k, p.copies s ≤ N := fun s =>
    (Finset.single_le_sum (fun _ _ => Nat.zero_le _) (Finset.mem_univ s)).trans (Nat.le_succ _)
  let q : ℝ≥0 := M / ((N + 1 : ℕ) : ℝ≥0)
  have hN1_pos : (0 : ℝ≥0) < ((N + 1 : ℕ) : ℝ≥0) := by positivity
  have hq_pos : 0 < q := div_pos hM_pos hN1_pos
  have hq_lt_one : q < 1 := by
    rw [div_lt_iff₀ hN1_pos, one_mul]
    have h1lt : (1 : ℝ≥0) < ((N + 1 : ℕ) : ℝ≥0) := by
      have : 1 < N + 1 := by omega
      exact_mod_cast this
    exact lt_of_le_of_lt hM_le_one h1lt
  have hq_le_one : q ≤ 1 := le_of_lt hq_lt_one
  refine ⟨q, hq_pos, hq_le_one, ?_⟩
  let a : Fin k → ℝ≥0 := fun s => 1 - (1 - q) ^ (p.copies s)
  let denom : Fin k → ℝ≥0 := fun s => (1 - q) ^ (p.copies s)
  have hdenom_pos : ∀ s, 0 < denom s := fun s => pow_pos (tsub_pos_of_lt hq_lt_one) _
  have hdenom_ne : ∀ s, denom s ≠ 0 := fun s => ne_of_gt (hdenom_pos s)
  have hdenom_le : ∀ s, denom s ≤ 1 := fun s => pow_le_one₀ bot_le tsub_le_self
  have ha_add_denom : ∀ s, a s + denom s = 1 := fun s => tsub_add_cancel_of_le (hdenom_le s)
  have ha_le_p : ∀ s x, a s ≤ p.probability s x (ostar s) := by
    intro s x
    have h1 : a s ≤ (p.copies s : ℝ≥0) * q := one_sub_pow_le_mul q hq_le_one (p.copies s)
    have h2 : (p.copies s : ℝ≥0) * q ≤ M := by
      have hleN : (p.copies s : ℝ≥0) ≤ ((N + 1 : ℕ) : ℝ≥0) := by
        exact_mod_cast (hcopies_le_N s).trans (Nat.le_succ N)
      calc
        (p.copies s : ℝ≥0) * q ≤ ((N + 1 : ℕ) : ℝ≥0) * (M / ((N + 1 : ℕ) : ℝ≥0)) := by gcongr
        _ = M := mul_div_cancel₀ M (ne_of_gt hN1_pos)
    exact (h1.trans h2).trans (hM_le_p s x)
  let response : (s : Fin k) → (Fin (p.copies s) → Option Bool) → Fin (p.outcomes s) → ℝ≥0 :=
    fun s z o =>
      if h : ∀ i, (z i).isSome then
        let xz : Fin (p.copies s) → Bool := fun i => (z i).get (h i)
        (if o = ostar s then p.probability s xz o - a s else p.probability s xz o) / denom s
      else
        if o = ostar s then 1 else 0
  refine ⟨response, ?_, ?_⟩
  · intro s z
    by_cases h : ∀ i, (z i).isSome
    · let xz : Fin (p.copies s) → Bool := fun i => (z i).get (h i)
      have hnum :
          (∑ o : Fin (p.outcomes s),
            if o = ostar s then p.probability s xz o - a s else p.probability s xz o) = denom s := by
        apply add_right_cancel (b := a s)
        rw [add_comm (denom s), ha_add_denom s]
        rw [← Finset.add_sum_erase _ _ (Finset.mem_univ (ostar s))]
        simp only [↓reduceIte]
        have herase :
            ∑ o ∈ Finset.univ.erase (ostar s),
              (if o = ostar s then p.probability s xz o - a s else p.probability s xz o) =
            ∑ o ∈ Finset.univ.erase (ostar s), p.probability s xz o := by
          refine Finset.sum_congr rfl fun o ho => ?_
          simp [(Finset.mem_erase.mp ho).1]
        rw [herase, add_right_comm, tsub_add_cancel_of_le (ha_le_p s xz),
          Finset.add_sum_erase _ _ (Finset.mem_univ (ostar s)), p.normalized s xz]
      simp only [response, dite_eq_left h, ← Finset.sum_div]
      rw [hnum, div_self (hdenom_ne s)]
    · simp [response, dite_eq_right h]
  · intro s x o
    let w : (Fin (p.copies s) → Option Bool) → ℝ≥0 := fun z => ∏ i, labelWeight q (x i) (z i)
    let zvis : Fin (p.copies s) → Option Bool := fun i => some (x i)
    let E : Finset (Fin (p.copies s) → Option Bool) :=
      Finset.univ.filter (fun z => ¬ ∀ i, (z i).isSome)
    have hw_sum : ∑ z, w z = 1 := by
      change ∑ z : Fin (p.copies s) → Option Bool, ∏ i, labelWeight q (x i) (z i) = 1
      rw [← Fintype.prod_sum]
      simp [labelWeight_sum q hq_le_one]
    have hw_zvis : w zvis = denom s := by
      simp [w, zvis, labelWeight, denom]
    have hw_zero_other : ∀ z, (∀ i, (z i).isSome) → z ≠ zvis → w z = 0 := by
      intro z hz hne
      have ⟨i, hi⟩ : ∃ i, z i ≠ zvis i := by
        by_contra hall
        push Not at hall
        exact hne (funext hall)
      refine Finset.prod_eq_zero (Finset.mem_univ i) ?_
      cases hzi : z i with
      | none =>
        have hzi' := hz i
        rw [hzi] at hzi'
        exact absurd hzi' (by simp)
      | some c =>
        have hcx : c ≠ x i := by
          intro heq
          apply hi
          simp [zvis, hzi, heq]
        simp [labelWeight, hcx]
    have hsplit : ∀ f : (Fin (p.copies s) → Option Bool) → ℝ≥0,
        ∑ z, w z * f z = w zvis * f zvis + ∑ z ∈ E, w z * f z := by
      intro f
      rw [← Finset.sum_filter_add_sum_filter_not Finset.univ (fun z => ¬ ∀ i, (z i).isSome)]
      rw [add_comm]
      congr 1
      rw [Finset.sum_eq_single zvis]
      · intro z hz hne
        have hsome : ∀ i, (z i).isSome := not_not.mp (Finset.mem_filter.mp hz).2
        rw [hw_zero_other z hsome hne, zero_mul]
      · intro hnot
        exfalso
        apply hnot
        simp [zvis]
    have hw_E : ∑ z ∈ E, w z = a s := by
      have h1 := hsplit (fun _ => 1)
      simp only [mul_one] at h1
      rw [hw_sum, hw_zvis] at h1
      apply add_left_cancel (a := denom s)
      rw [← h1, add_comm, ha_add_denom s]
    have hpred : ∑ z, w z * response s z o = p.probability s x o := by
      rw [hsplit (fun z => response s z o)]
      have hvis : w zvis * response s zvis o =
          if o = ostar s then p.probability s x o - a s else p.probability s x o := by
        have hv : ∀ i, (zvis i).isSome := fun i => by simp [zvis]
        have hxz : (fun i => (zvis i).get (hv i)) = x := funext fun i => rfl
        simp only [response, dite_eq_left hv, hxz, hw_zvis]
        exact mul_div_cancel₀ _ (hdenom_ne s)
      have hE : ∑ z ∈ E, w z * response s z o = a s * (if o = ostar s then 1 else 0) := by
        have hcongr : ∑ z ∈ E, w z * response s z o =
            ∑ z ∈ E, w z * (if o = ostar s then 1 else 0) := by
          refine Finset.sum_congr rfl fun z hz => ?_
          have hneg : ¬ ∀ i, (z i).isSome := (Finset.mem_filter.mp hz).2
          simp [response, dite_eq_right hneg]
        rw [hcongr, ← Finset.sum_mul, hw_E]
      rw [hvis, hE]
      by_cases ho : o = ostar s
      · subst ho
        simp [tsub_add_cancel_of_le (ha_le_p s x)]
      · simp [ho]
    change (∑ z, w z * response s z o) ≤ p.probability s x o + 0 ∧
      p.probability s x o ≤ (∑ z, w z * response s z o) + 0
    rw [hpred]
    simp

end Helpers

/-- The maximizing model class may have arbitrary measurable ontic spaces. -/
theorem finite_overlap_feasibility (p : OperationalTable settings) (q ε : ℝ≥0) (hq : q ≤ 1) :
    p.OverlapFeasible q ε ↔
      ∃ (Ω : Type u) (measurable : MeasurableSpace Ω)
        (model : @OntologicalModel settings p Ω measurable),
        model.Fits ε ∧ (q : ℝ≥0∞) ≤ model.overlap := by
  constructor
  · rintro ⟨resp, hnorm, hfit⟩
    let Ω : Type u := ULift.{u} (Option Bool)
    let : MeasurableSpace Ω := ⊤
    have : MeasurableSingletonClass Ω := ⟨fun _ => trivial⟩
    let μ : Bool → Measure Ω := fun b =>
      ∑ c : Option Bool, (labelWeight q b c : ℝ≥0∞) • Measure.dirac (ULift.up c)
    have hμ_prob : ∀ b : Bool, IsProbabilityMeasure (μ b) := by
      intro b
      refine ⟨?_⟩
      change (∑ c : Option Bool, (labelWeight q b c : ℝ≥0∞) • Measure.dirac (ULift.up c)) Set.univ = 1
      rw [measure_finsetSum_apply]
      simp only [Measure.smul_apply, smul_eq_mul, Measure.dirac_apply' _ MeasurableSet.univ,
        Set.indicator_univ, Pi.one_apply, mul_one]
      rw [← ENNReal.ofNNReal_finsetSum, labelWeight_sum q hq b, ENNReal.coe_one]
    have hμ_single : ∀ b c, μ b {ULift.up c} = (labelWeight q b c : ℝ≥0∞) := by
      intro b c
      change (∑ d : Option Bool, (labelWeight q b d : ℝ≥0∞) • Measure.dirac (ULift.up d))
        {ULift.up c} = _
      rw [measure_finsetSum_apply, Finset.sum_eq_single c]
      · simp [Measure.smul_apply, Measure.dirac_apply' _ (measurableSet_singleton _)]
      · intro d _ hdc
        have hne : (ULift.up d : Ω) ≠ ULift.up c := fun h => hdc (ULift.up.inj h)
        simp [Measure.smul_apply, Measure.dirac_apply' _ (measurableSet_singleton _),
          Set.indicator, hne]
      · intro hc
        exact absurd (Finset.mem_univ c) hc
    have hmeasPi : ∀ (n : ℕ) (f : (Fin n → Ω) → ℝ≥0∞), Measurable f := by
      intro n f t _
      have : MeasurableSingletonClass (Fin n → Ω) :=
        ⟨fun y => by rw [← Set.univ_pi_singleton]; exact MeasurableSet.univ_pi fun _ => trivial⟩
      exact (Set.to_countable _).measurableSet
    let model : @OntologicalModel settings p Ω ⊤ :=
      { preparation := fun b => ⟨μ b, hμ_prob b⟩
        response := fun s o latent => (resp s (fun i => (latent i).down) o : ℝ≥0∞)
        measurable_response := fun s o => hmeasPi (p.copies s) _
        response_normalized := fun s latent => by
          rw [← ENNReal.ofNNReal_finsetSum, hnorm, ENNReal.coe_one] }
    refine ⟨Ω, ⊤, model, ?_, ?_⟩
    · intro s x o
      have : MeasurableSingletonClass (Fin (p.copies s) → Ω) :=
        ⟨fun y => by rw [← Set.univ_pi_singleton]; exact MeasurableSet.univ_pi fun _ => trivial⟩
      have hpred : model.predicted s x o =
          ((∑ z : Fin (p.copies s) → Option Bool,
            (∏ i, labelWeight q (x i) (z i)) * resp s z o : ℝ≥0) : ℝ≥0∞) := by
        unfold OntologicalModel.predicted
        rw [lintegral_fintype]
        have hrew :
            ∑ latent : Fin (p.copies s) → Ω,
              model.response s o latent *
                (Measure.pi fun i => (model.preparation (x i) : Measure Ω)) {latent} =
            ∑ latent : Fin (p.copies s) → Ω,
              (((∏ i, labelWeight q (x i) (latent i).down) *
                resp s (fun i => (latent i).down) o : ℝ≥0) : ℝ≥0∞) := by
          refine Finset.sum_congr rfl fun latent _ => ?_
          rw [Measure.pi_singleton]
          have hprod :
              ∏ i, (model.preparation (x i) : Measure Ω) {latent i} =
              ∏ i, (labelWeight q (x i) (latent i).down : ℝ≥0∞) := by
            refine Finset.prod_congr rfl fun i _ => ?_
            change μ (x i) {ULift.up (latent i).down} = _
            exact hμ_single (x i) (latent i).down
          rw [hprod]
          change (resp s (fun i => (latent i).down) o : ℝ≥0∞) *
            ∏ i, (labelWeight q (x i) (latent i).down : ℝ≥0∞) = _
          rw [mul_comm, ← ENNReal.ofNNReal_finsetProd, ← ENNReal.coe_mul]
        rw [hrew, ENNReal.ofNNReal_finsetSum]
        let e : (Fin (p.copies s) → Ω) ≃ (Fin (p.copies s) → Option Bool) :=
          { toFun := fun f i => (f i).down
            invFun := fun g i => ULift.up (g i)
            left_inv := fun _ => rfl
            right_inv := fun _ => rfl }
        exact Fintype.sum_equiv e _ _ fun _ => rfl
      rw [hpred]
      obtain ⟨h1, h2⟩ := hfit s x o
      exact ⟨by exact_mod_cast h1, by exact_mod_cast h2⟩
    · let ν : Measure Ω := (q : ℝ≥0∞) • Measure.dirac (ULift.up (none : Option Bool))
      have hν_le : ∀ b : Bool, ν ≤ μ b := by
        intro b
        apply Measure.le_iff.mpr
        intro s _
        change (labelWeight q b none : ℝ≥0∞) * Measure.dirac (ULift.up (none : Option Bool)) s ≤
          (∑ c : Option Bool, (labelWeight q b c : ℝ≥0∞) • Measure.dirac (ULift.up c)) s
        rw [measure_finsetSum_apply]
        exact Finset.single_le_sum
          (f := fun c : Option Bool => ((labelWeight q b c : ℝ≥0∞) • Measure.dirac (ULift.up c)) s)
          (fun _ _ => bot_le) (Finset.mem_univ none)
      have hle_inf : ν ≤ (model.preparation false : Measure Ω) ⊓ (model.preparation true : Measure Ω) :=
        le_inf (hν_le false) (hν_le true)
      calc
        (q : ℝ≥0∞) = ν Set.univ := by simp [ν]
        _ ≤ model.overlap := hle_inf Set.univ
  · rintro ⟨Ω, mΩ, model, hFit, hq_le⟩
    let : MeasurableSpace Ω := mΩ
    obtain ⟨ν, hν_prob, hdecomp⟩ := exists_erasure_decomposition model.preparation q hq hq_le
    have : ∀ c : Option Bool, IsProbabilityMeasure (ν c) := hν_prob
    let I : (s : Fin settings) → (Fin (p.copies s) → Option Bool) → Fin (p.outcomes s) → ℝ≥0∞ :=
      fun s z o => ∫⁻ latent, model.response s o latent ∂(Measure.pi fun i => ν (z i))
    have hI_sum : ∀ s z, ∑ o, I s z o = 1 := by
      intro s z
      calc
        ∑ o, I s z o = ∫⁻ latent, ∑ o, model.response s o latent ∂(Measure.pi fun i => ν (z i)) :=
          (lintegral_finsetSum _ fun o _ => model.measurable_response s o).symm
        _ = ∫⁻ _latent, (1 : ℝ≥0∞) ∂(Measure.pi fun i => ν (z i)) := by
          simp only [model.response_normalized]
        _ = (Measure.pi fun i => ν (z i)) Set.univ := by simp
        _ = 1 := by simp
    have hI_ne_top : ∀ s z o, I s z o ≠ ⊤ := by
      intro s z o
      have hle : I s z o ≤ 1 := by
        calc
          I s z o ≤ ∑ o', I s z o' := Finset.single_le_sum (fun _ _ => bot_le) (Finset.mem_univ o)
          _ = 1 := hI_sum s z
      exact ne_top_of_le_ne_top ENNReal.one_ne_top hle
    let resp : (s : Fin settings) → (Fin (p.copies s) → Option Bool) → Fin (p.outcomes s) → ℝ≥0 :=
      fun s z o => (I s z o).toNNReal
    have hresp_coe : ∀ s z o, (resp s z o : ℝ≥0∞) = I s z o :=
      fun s z o => ENNReal.coe_toNNReal (hI_ne_top s z o)
    refine ⟨resp, ?_, ?_⟩
    · intro s z
      apply ENNReal.coe_injective
      rw [ENNReal.ofNNReal_finsetSum, ENNReal.coe_one]
      simp_rw [hresp_coe]
      exact hI_sum s z
    · intro s x o
      have hpi :
          Measure.pi (fun i => (model.preparation (x i) : Measure Ω)) =
          ∑ z : Fin (p.copies s) → Option Bool,
            (∏ i, (labelWeight q (x i) (z i) : ℝ≥0∞)) • Measure.pi (fun i => ν (z i)) := by
        have hfun : (fun i => (model.preparation (x i) : Measure Ω)) =
            fun i => ∑ c : Option Bool, (labelWeight q (x i) c : ℝ≥0∞) • ν c :=
          funext fun i => hdecomp (x i)
        rw [hfun]
        exact pi_finsetSum_smul (fun i c => (labelWeight q (x i) c : ℝ≥0∞))
          (fun _ _ => ENNReal.coe_ne_top) ν
      have hpred :
          model.predicted s x o =
          ((∑ z : Fin (p.copies s) → Option Bool,
            (∏ i, labelWeight q (x i) (z i)) * resp s z o : ℝ≥0) : ℝ≥0∞) := by
        unfold OntologicalModel.predicted
        rw [hpi, lintegral_finsetSum_measure, ENNReal.ofNNReal_finsetSum]
        refine Finset.sum_congr rfl fun z _ => ?_
        rw [lintegral_smul_measure, smul_eq_mul, ENNReal.coe_mul, ENNReal.ofNNReal_finsetProd,
          hresp_coe]
      obtain ⟨h1, h2⟩ := hFit s x o
      rw [hpred] at h1 h2
      exact ⟨by exact_mod_cast h1, by exact_mod_cast h2⟩

/-- An outcome can be paired with any input tuple that minimizes its listed probability. -/
theorem finite_precision_overlap_bound (model : OntologicalModel p Λ) (ε : ℝ≥0)
    (hFit : model.Fits ε) (s : Fin settings) :
    model.overlap ^ p.copies s ≤
      (∑ o : Fin (p.outcomes s),
        ⨅ x : Fin (p.copies s) → Bool, (p.probability s x o : ℝ≥0∞)) +
        (p.outcomes s : ℝ≥0∞) * ε := by
  classical
  let common : Measure Λ :=
    (model.preparation false : Measure Λ) ⊓ (model.preparation true : Measure Λ)
  have hdom : ∀ b : Bool, common ≤ (model.preparation b : Measure Λ) := by
    intro b
    cases b
    · exact inf_le_left
    · exact inf_le_right
  have : IsFiniteMeasure common := isFiniteMeasure_of_le _ (hdom false)
  let joined := Measure.pi (fun _ : Fin (p.copies s) ↦ common)
  have hmass : joined Set.univ = model.overlap ^ p.copies s := by
    simp [joined, Measure.pi_univ, OntologicalModel.overlap, common]
  have hperOutcome : ∀ o : Fin (p.outcomes s),
      (∫⁻ z, model.response s o z ∂joined) ≤
        (⨅ x : Fin (p.copies s) → Bool, (p.probability s x o : ℝ≥0∞)) + (ε : ℝ≥0∞) := by
    intro o
    let observed := fun x : Fin (p.copies s) → Bool ↦ (p.probability s x o : ℝ≥0∞)
    obtain ⟨x, _, hlowest⟩ := Finset.exists_min_image Finset.univ observed Finset.univ_nonempty
    have hmin : observed x ≤ ⨅ y, observed y :=
      le_iInf fun y ↦ hlowest y (Finset.mem_univ _)
    have hle := pi_mono (fun _ ↦ common)
      (fun i ↦ (model.preparation (x i) : Measure Λ)) (fun i ↦ hdom (x i))
    calc
      ∫⁻ z, model.response s o z ∂joined
          ≤ model.predicted s x o := lintegral_mono' hle (fun _ ↦ le_rfl)
      _ ≤ observed x + (ε : ℝ≥0∞) := (hFit s x o).1
      _ ≤ (⨅ y, observed y) + (ε : ℝ≥0∞) := add_le_add hmin le_rfl
  calc
    model.overlap ^ p.copies s
        = ∫⁻ _z, (1 : ℝ≥0∞) ∂joined := by rw [← hmass]; simp
    _ = ∫⁻ z, ∑ o, model.response s o z ∂joined := by simp only [model.response_normalized]
    _ = ∑ o, ∫⁻ z, model.response s o z ∂joined :=
        lintegral_finsetSum _ (fun o _ ↦ model.measurable_response s o)
    _ ≤ ∑ o : Fin (p.outcomes s),
          ((⨅ x : Fin (p.copies s) → Bool, (p.probability s x o : ℝ≥0∞)) + (ε : ℝ≥0∞)) :=
        Finset.sum_le_sum fun o _ ↦ hperOutcome o
    _ = (∑ o : Fin (p.outcomes s),
          ⨅ x : Fin (p.copies s) → Bool, (p.probability s x o : ℝ≥0∞)) +
          (p.outcomes s : ℝ≥0∞) * ε := by
        simp [Finset.sum_add_distrib, nsmul_eq_mul]

/-- The criterion has a certifying instance and is complete for the specified finite menus. -/
theorem exact_ontic_distinctness_test :
    (∃ (k : ℕ) (p : OperationalTable k),
      p.SingleCopyDistinct ∧ p.NoPerfectSingleUse ∧ p.HasConclusiveExclusion) ∧
    ∀ (k : ℕ) (p : OperationalTable k),
      p.SingleCopyDistinct → p.NoPerfectSingleUse →
        (∃ model : @OntologicalModel k p Bool ⊤, model.Fits 0) ∧
        (p.HasConclusiveExclusion ↔
          ∀ (Ω : Type u) (measurable : MeasurableSpace Ω)
            (model : @OntologicalModel k p Ω measurable),
            model.Fits 0 →
              (model.preparation false : Measure Ω) ⟂ₘ (model.preparation true : Measure Ω)) := by
  refine ⟨⟨2, certifyingTable, certifyingTable_props⟩, ?_⟩
  intro k p _ _
  refine ⟨exists_exact_bool_model p, ?_⟩
  constructor
  · rintro ⟨s, hexcl⟩ Ω mΩ model hFit
    let : MeasurableSpace Ω := mΩ
    have hbound := finite_precision_overlap_bound model 0 hFit s
    have hsum0 :
        (∑ o : Fin (p.outcomes s),
          ⨅ x : Fin (p.copies s) → Bool, (p.probability s x o : ℝ≥0∞)) = 0 := by
      refine Finset.sum_eq_zero fun o _ => ?_
      obtain ⟨x, hx⟩ := hexcl o
      apply le_antisymm _ bot_le
      calc
        ⨅ y : Fin (p.copies s) → Bool, (p.probability s y o : ℝ≥0∞)
            ≤ (p.probability s x o : ℝ≥0∞) := iInf_le _ x
        _ = 0 := by simp [hx]
    rw [hsum0] at hbound
    simp only [ENNReal.coe_zero, mul_zero, add_zero, le_zero_iff] at hbound
    have hoverlap0 : model.overlap = 0 := by
      by_contra hne
      exact pow_ne_zero (p.copies s) hne hbound
    exact (mutuallySingular_iff_inf_univ_eq_zero
      (model.preparation false : Measure Ω) (model.preparation true : Measure Ω)).mpr hoverlap0
  · intro hall
    by_contra hno
    obtain ⟨q, hq_pos, hq_le, hfeas⟩ := exists_pos_overlap_feasible_of_not_exclusion p hno
    obtain ⟨Ω, mΩ, model, hFit, hq_ov⟩ := (finite_overlap_feasibility.{u} p q 0 hq_le).mp hfeas
    let : MeasurableSpace Ω := mΩ
    have hsing := hall Ω mΩ model hFit
    have hov0 : model.overlap = 0 :=
      (mutuallySingular_iff_inf_univ_eq_zero
        (model.preparation false : Measure Ω) (model.preparation true : Measure Ω)).mp hsing
    rw [hov0, le_zero_iff] at hq_ov
    exact (ne_of_gt hq_pos) (ENNReal.coe_eq_zero.mp hq_ov)

end PhysicsCommons.PC001815
