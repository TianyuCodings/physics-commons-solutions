import Mathlib

open MeasureTheory
open scoped BigOperators InnerProductSpace

namespace PC007071

noncomputable section

abbrev Ket (d : ℕ) := EuclideanSpace ℂ (Fin d)
abbrev Ray (d : ℕ) := Projectivization ℂ (Ket d)
abbrev QuantumBasis (d : ℕ) := OrthonormalBasis (Fin d) ℂ (Ket d)

def basisRay {d : ℕ} (b : QuantumBasis d) (i : Fin d) : Ray d :=
  Projectivization.mk ℂ (b i) (b.orthonormal.ne_zero i)

def basisRays {d : ℕ} (b : QuantumBasis d) : Finset (Ray d) := by
  classical
  exact Finset.univ.image (basisRay b)

/-- An unordered rank-one projective measurement, insensitive to basis-vector phases. -/
abbrev BasisMeasurement (d : ℕ) := {m : Finset (Ray d) // ∃ b : QuantumBasis d, basisRays b = m}

def measurementOfBasis {d : ℕ} (b : QuantumBasis d) : BasisMeasurement d :=
  ⟨basisRays b, ⟨b, rfl⟩⟩

def outcomeOfBasis {d : ℕ} (b : QuantumBasis d) (i : Fin d) : ↥(measurementOfBasis b).val := by
  classical
  refine ⟨basisRay b i, ?_⟩
  change basisRay b i ∈ Finset.univ.image (basisRay b)
  exact Finset.mem_image_of_mem _ (Finset.mem_univ i)

structure OntologicalModel (d : ℕ) (Λ : Type) [MeasurableSpace Λ] where
  preparation : Ray d → Measure Λ
  probability : ∀ ψ, IsProbabilityMeasure (preparation ψ)
  response : (m : BasisMeasurement d) → ↥m.val → Λ → ℝ
  measurableResponse : ∀ m i, Measurable (response m i)
  nonnegativeResponse : ∀ m i ω, 0 ≤ response m i ω
  normalizedResponse : ∀ (m : BasisMeasurement d) ω, ∑ i : ↥m.val, response m i ω = 1
  bornRule : ∀ (v : Ket d) (hv : v ≠ 0), ‖v‖ = 1 → ∀ (b : QuantumBasis d) (i : Fin d),
    ∫ ω, response (measurementOfBasis b) (outcomeOfBasis b i) ω
      ∂(preparation (Projectivization.mk ℂ v hv)) = ‖⟪b i, v⟫_ℂ‖ ^ 2
  overlappingPair : ∃ ψ φ : Ray d, ψ ≠ φ ∧ ¬ (preparation ψ).MutuallySingular (preparation φ)
  noExclusiveEvent : ∀ (ψ : Ray d) (D : Set Λ), MeasurableSet D → 0 < preparation ψ D →
    ∃ φ : Ray d, φ ≠ ψ ∧ 0 < preparation φ D

end

end PC007071

open PC007071

namespace PC007071Construction

noncomputable section

open Filter Topology
open scoped Classical

/-! ### Section 1: Rays, unit representatives, coordinates, and Born probability -/

abbrev Coord := Fin 3 × Fin 3 × Bool

def baseVec : Ket 3 := EuclideanSpace.basisFun (Fin 3) ℂ 0

lemma norm_baseVec : ‖baseVec‖ = 1 :=
  (EuclideanSpace.basisFun (Fin 3) ℂ).orthonormal.1 0

lemma baseVec_ne_zero : baseVec ≠ 0 := by
  intro h
  have := norm_baseVec
  rw [h, norm_zero] at this
  norm_num at this

def baseRay : Ray 3 := Projectivization.mk ℂ baseVec baseVec_ne_zero

def unitRep (ψ : Ray 3) : Ket 3 := ((‖ψ.rep‖⁻¹ : ℝ) : ℂ) • ψ.rep

lemma norm_unitRep (ψ : Ray 3) : ‖unitRep ψ‖ = 1 := by
  unfold unitRep
  have hpos : 0 < ‖ψ.rep‖ := norm_pos_iff.mpr ψ.rep_nonzero
  rw [norm_smul, Complex.norm_real, Real.norm_of_nonneg (inv_nonneg.mpr hpos.le)]
  exact inv_mul_cancel₀ hpos.ne'

lemma unitRep_ne_zero (ψ : Ray 3) : unitRep ψ ≠ 0 := by
  intro h
  have := norm_unitRep ψ
  rw [h, norm_zero] at this
  norm_num at this

lemma mk_unitRep (ψ : Ray 3) : Projectivization.mk ℂ (unitRep ψ) (unitRep_ne_zero ψ) = ψ := by
  conv_rhs => rw [← Projectivization.mk_rep ψ]
  rw [Projectivization.mk_eq_mk_iff]
  have hpos : 0 < ‖ψ.rep‖ := norm_pos_iff.mpr ψ.rep_nonzero
  refine ⟨Units.mk0 ((‖ψ.rep‖⁻¹ : ℝ) : ℂ) ?_, rfl⟩
  exact Complex.ofReal_ne_zero.mpr (inv_ne_zero hpos.ne')

lemma unitRep_mk_exists_phase (v : Ket 3) (hv : v ≠ 0) (hvn : ‖v‖ = 1) :
    ∃ u : ℂ, ‖u‖ = 1 ∧ unitRep (Projectivization.mk ℂ v hv) = u • v := by
  have hmk : Projectivization.mk ℂ (unitRep (Projectivization.mk ℂ v hv))
      (unitRep_ne_zero _) = Projectivization.mk ℂ v hv := mk_unitRep _
  rw [Projectivization.mk_eq_mk_iff'] at hmk
  obtain ⟨u, hu⟩ := hmk
  refine ⟨u, ?_, hu.symm⟩
  have hn := congrArg norm hu
  rw [norm_smul, hvn, mul_one, norm_unitRep] at hn
  exact hn

def projEntry (ψ : Ray 3) (i j : Fin 3) : ℂ :=
  (unitRep ψ).ofLp i * starRingEnd ℂ ((unitRep ψ).ofLp j)

lemma projEntry_mk (v : Ket 3) (hv : v ≠ 0) (hvn : ‖v‖ = 1) (i j : Fin 3) :
    projEntry (Projectivization.mk ℂ v hv) i j = v.ofLp i * starRingEnd ℂ (v.ofLp j) := by
  obtain ⟨u, hun, hu⟩ := unitRep_mk_exists_phase v hv hvn
  unfold projEntry
  rw [hu]
  change (u * v.ofLp i) * starRingEnd ℂ (u * v.ofLp j) = v.ofLp i * starRingEnd ℂ (v.ofLp j)
  rw [map_mul]
  have huc : u * starRingEnd ℂ u = 1 := by
    rw [Complex.mul_conj, Complex.normSq_eq_norm_sq, hun]
    norm_num
  calc
    (u * v.ofLp i) * (starRingEnd ℂ u * starRingEnd ℂ (v.ofLp j))
        = (u * starRingEnd ℂ u) * (v.ofLp i * starRingEnd ℂ (v.ofLp j)) := by ring
    _ = v.ofLp i * starRingEnd ℂ (v.ofLp j) := by rw [huc, one_mul]

def coord (ψ : Ray 3) (c : Coord) : ℝ :=
  if c.2.2 then (projEntry ψ c.1 c.2.1).re else (projEntry ψ c.1 c.2.1).im

def born (φ ψ : Ray 3) : ℝ := ‖⟪unitRep φ, unitRep ψ⟫_ℂ‖ ^ 2

lemma born_nonneg (φ ψ : Ray 3) : 0 ≤ born φ ψ := sq_nonneg _

lemma born_mk (u : Ket 3) (hu : u ≠ 0) (hun : ‖u‖ = 1)
    (v : Ket 3) (hv : v ≠ 0) (hvn : ‖v‖ = 1) :
    born (Projectivization.mk ℂ u hu) (Projectivization.mk ℂ v hv) = ‖⟪u, v⟫_ℂ‖ ^ 2 := by
  obtain ⟨a, han, ha⟩ := unitRep_mk_exists_phase u hu hun
  obtain ⟨b, hbn, hb⟩ := unitRep_mk_exists_phase v hv hvn
  unfold born
  rw [ha, hb, inner_smul_left, inner_smul_right, norm_mul, norm_mul,
    RCLike.norm_conj, han, hbn, one_mul, one_mul]

lemma born_basisRay (b : QuantumBasis 3) (i : Fin 3)
    (v : Ket 3) (hv : v ≠ 0) (hvn : ‖v‖ = 1) :
    born (basisRay b i) (Projectivization.mk ℂ v hv) = ‖⟪b i, v⟫_ℂ‖ ^ 2 :=
  born_mk (b i) (b.orthonormal.ne_zero i) (b.orthonormal.1 i) v hv hvn

lemma born_eq_sum_projEntry (φ ψ : Ray 3) :
    (born φ ψ : ℂ) =
      ∑ i : Fin 3, ∑ j : Fin 3,
        (starRingEnd ℂ ((unitRep φ).ofLp i) * (unitRep φ).ofLp j) * projEntry ψ i j := by
  unfold born projEntry
  have hinner : ⟪unitRep φ, unitRep ψ⟫_ℂ =
      ∑ i : Fin 3, starRingEnd ℂ ((unitRep φ).ofLp i) * (unitRep ψ).ofLp i := by
    rw [PiLp.inner_apply]
    refine Finset.sum_congr rfl fun i _ => ?_
    simp [RCLike.inner_apply, mul_comm]
  have hsq : ((‖⟪unitRep φ, unitRep ψ⟫_ℂ‖ ^ 2 : ℝ) : ℂ) =
      ⟪unitRep φ, unitRep ψ⟫_ℂ * starRingEnd ℂ ⟪unitRep φ, unitRep ψ⟫_ℂ := by
    rw [Complex.mul_conj, Complex.normSq_eq_norm_sq]
  rw [hsq, hinner, map_sum, Finset.sum_mul]
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun j _ => ?_
  rw [map_mul, RingHomCompTriple.comp_apply, RingHom.id_apply]
  ring

lemma abs_born_sub_le (φ ψ₁ ψ₂ : Ray 3) {δ : ℝ} (_hδ : 0 ≤ δ)
    (h : ∀ c : Coord, |coord ψ₁ c - coord ψ₂ c| ≤ δ) :
    |born φ ψ₁ - born φ ψ₂| ≤ 18 * δ := by
  have hcast : |born φ ψ₁ - born φ ψ₂| = ‖(born φ ψ₁ : ℂ) - (born φ ψ₂ : ℂ)‖ := by
    rw [← Complex.ofReal_sub, Complex.norm_real, Real.norm_eq_abs]
  rw [hcast, born_eq_sum_projEntry φ ψ₁, born_eq_sum_projEntry φ ψ₂, ← Finset.sum_sub_distrib]
  have hrewrite :
      (∑ i : Fin 3, (∑ j : Fin 3,
        (starRingEnd ℂ ((unitRep φ).ofLp i) * (unitRep φ).ofLp j) * projEntry ψ₁ i j -
        ∑ j : Fin 3,
        (starRingEnd ℂ ((unitRep φ).ofLp i) * (unitRep φ).ofLp j) * projEntry ψ₂ i j)) =
      ∑ i : Fin 3, ∑ j : Fin 3,
        (starRingEnd ℂ ((unitRep φ).ofLp i) * (unitRep φ).ofLp j) *
          (projEntry ψ₁ i j - projEntry ψ₂ i j) := by
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [← Finset.sum_sub_distrib]
    refine Finset.sum_congr rfl fun j _ => by ring
  rw [hrewrite]
  calc
    ‖∑ i : Fin 3, ∑ j : Fin 3,
        (starRingEnd ℂ ((unitRep φ).ofLp i) * (unitRep φ).ofLp j) *
          (projEntry ψ₁ i j - projEntry ψ₂ i j)‖
        ≤ ∑ i : Fin 3, ‖∑ j : Fin 3,
            (starRingEnd ℂ ((unitRep φ).ofLp i) * (unitRep φ).ofLp j) *
              (projEntry ψ₁ i j - projEntry ψ₂ i j)‖ := norm_sum_le _ _
    _ ≤ ∑ i : Fin 3, ∑ j : Fin 3,
          ‖(starRingEnd ℂ ((unitRep φ).ofLp i) * (unitRep φ).ofLp j) *
            (projEntry ψ₁ i j - projEntry ψ₂ i j)‖ :=
          Finset.sum_le_sum fun i _ => norm_sum_le _ _
    _ ≤ ∑ _i : Fin 3, ∑ _j : Fin 3, (2 * δ) := by
          refine Finset.sum_le_sum fun i _ => Finset.sum_le_sum fun j _ => ?_
          rw [norm_mul, norm_mul, Complex.norm_conj]
          have hi : ‖(unitRep φ).ofLp i‖ ≤ 1 := by
            simpa [norm_unitRep φ] using PiLp.norm_apply_le (unitRep φ) i
          have hj : ‖(unitRep φ).ofLp j‖ ≤ 1 := by
            simpa [norm_unitRep φ] using PiLp.norm_apply_le (unitRep φ) j
          have hcoeff : ‖(unitRep φ).ofLp i‖ * ‖(unitRep φ).ofLp j‖ ≤ 1 := by
            nlinarith [norm_nonneg ((unitRep φ).ofLp i), norm_nonneg ((unitRep φ).ofLp j)]
          have hdiff : ‖projEntry ψ₁ i j - projEntry ψ₂ i j‖ ≤ 2 * δ := by
            have h1 := Complex.norm_le_abs_re_add_abs_im (projEntry ψ₁ i j - projEntry ψ₂ i j)
            have hre : |(projEntry ψ₁ i j - projEntry ψ₂ i j).re| ≤ δ := by
              simpa [coord] using h (i, j, true)
            have him : |(projEntry ψ₁ i j - projEntry ψ₂ i j).im| ≤ δ := by
              simpa [coord] using h (i, j, false)
            linarith
          nlinarith [norm_nonneg (projEntry ψ₁ i j - projEntry ψ₂ i j),
            mul_nonneg (norm_nonneg ((unitRep φ).ofLp i)) (norm_nonneg ((unitRep φ).ofLp j))]
    _ = 18 * δ := by
          simp
          ring

lemma basisRay_injective (b : QuantumBasis 3) : Function.Injective (basisRay b) := by
  intro i j hij
  by_contra hne
  unfold basisRay at hij
  rw [Projectivization.mk_eq_mk_iff'] at hij
  obtain ⟨a, ha⟩ := hij
  have h0 : ⟪b j, b i⟫_ℂ = 0 := b.orthonormal.2 (Ne.symm hne)
  have h1 : ⟪b j, b j⟫_ℂ = 1 := by
    rw [inner_self_eq_norm_sq_to_K, b.orthonormal.1 j]
    norm_num
  have h2 : a = 0 := by
    have := congrArg (fun x => ⟪b j, x⟫_ℂ) ha
    simp only [inner_smul_right, h1, h0, mul_one] at this
    exact this
  rw [h2, zero_smul] at ha
  exact b.orthonormal.ne_zero i ha.symm

lemma card_basisMeasurement (m : BasisMeasurement 3) : Fintype.card ↥m.val = 3 := by
  classical
  obtain ⟨b, hb⟩ := m.property
  rw [Fintype.card_coe, ← hb]
  unfold basisRays
  rw [Finset.card_image_of_injective _ (basisRay_injective b)]
  simp

lemma nonempty_basisMeasurement (m : BasisMeasurement 3) :
    (Finset.univ : Finset ↥m.val).Nonempty := by
  rw [Finset.univ_nonempty_iff, ← Fintype.card_pos_iff, card_basisMeasurement]
  norm_num

lemma sum_born_basisMeasurement (m : BasisMeasurement 3) (ψ : Ray 3) :
    ∑ o : ↥m.val, born o.val ψ = 1 := by
  classical
  obtain ⟨b, hb⟩ := m.property
  have hsum : ∑ o : ↥m.val, born o.val ψ = ∑ o ∈ m.val, born o ψ := by
    exact Finset.sum_coe_sort m.val (fun o => born o ψ)
  rw [hsum, ← hb]
  unfold basisRays
  rw [Finset.sum_image (fun i _ j _ hij => basisRay_injective b hij)]
  have hterm : ∀ i : Fin 3, born (basisRay b i) ψ = ‖⟪b i, unitRep ψ⟫_ℂ‖ ^ 2 := by
    intro i
    have h1 := born_basisRay b i (unitRep ψ) (unitRep_ne_zero ψ) (norm_unitRep ψ)
    rw [mk_unitRep] at h1
    exact h1
  simp_rw [hterm]
  rw [b.sum_sq_norm_inner_right (unitRep ψ), norm_unitRep ψ, one_pow]

/-! ### Section 2: Geometric perturbation lemma -/

lemma exists_unit_orth (v : Ket 3) : ∃ w : Ket 3, ‖w‖ = 1 ∧ ⟪w, v⟫_ℂ = 0 := by
  let e := EuclideanSpace.basisFun (Fin 3) ℂ
  by_cases h0 : v.ofLp 0 = 0
  · refine ⟨e 0, e.orthonormal.1 0, ?_⟩
    rw [PiLp.inner_apply]
    simp [e, EuclideanSpace.basisFun_apply, PiLp.single_apply, h0]
  · by_cases h1 : v.ofLp 1 = 0
    · refine ⟨e 1, e.orthonormal.1 1, ?_⟩
      rw [PiLp.inner_apply]
      simp [e, EuclideanSpace.basisFun_apply, PiLp.single_apply, h1]
    · let u : Ket 3 := (-starRingEnd ℂ (v.ofLp 1)) • e 0 + (starRingEnd ℂ (v.ofLp 0)) • e 1
      have hu0 : u.ofLp 0 = -starRingEnd ℂ (v.ofLp 1) := by
        simp [u, e, EuclideanSpace.basisFun_apply]
      have hu1 : u.ofLp 1 = starRingEnd ℂ (v.ofLp 0) := by
        simp [u, e, EuclideanSpace.basisFun_apply]
      have hu2 : u.ofLp 2 = 0 := by
        simp [u, e, EuclideanSpace.basisFun_apply]
      have hune : u ≠ 0 := by
        intro hu
        have : u.ofLp 0 = 0 := by rw [hu]; rfl
        rw [hu0] at this
        exact h1 (by simpa using congrArg (starRingEnd ℂ) (neg_eq_zero.mp this))
      have horth : ⟪u, v⟫_ℂ = 0 := by
        rw [PiLp.inner_apply, Fin.sum_univ_three]
        simp only [RCLike.inner_apply, hu0, hu1, hu2, map_neg, map_zero,
          RingHomCompTriple.comp_apply, RingHom.id_apply]
        ring
      have hpos : 0 < ‖u‖ := norm_pos_iff.mpr hune
      refine ⟨((‖u‖⁻¹ : ℝ) : ℂ) • u, ?_, ?_⟩
      · rw [norm_smul, Complex.norm_real, Real.norm_of_nonneg (inv_nonneg.mpr hpos.le)]
        exact inv_mul_cancel₀ hpos.ne'
      · rw [inner_smul_left, horth, mul_zero]

lemma exists_distinct_close_ray (ψ : Ray 3) {ε : ℝ} (hε : 0 < ε) :
    ∃ φ : Ray 3, φ ≠ ψ ∧ ∀ c : Coord, |coord φ c - coord ψ c| < ε := by
  set v : Ket 3 := unitRep ψ
  have hvn : ‖v‖ = 1 := norm_unitRep ψ
  obtain ⟨w, hwn, hwv⟩ := exists_unit_orth v
  have hvw : ⟪v, w⟫_ℂ = 0 := by
    rw [← inner_conj_symm, hwv, map_zero]
  set t : ℝ := min 1 (ε / 5)
  have htpos : 0 < t := lt_min zero_lt_one (by linarith)
  have htle1 : t ≤ 1 := min_le_left _ _
  have htleε : t ≤ ε / 5 := min_le_right _ _
  set s : ℝ := Real.sqrt (1 + t ^ 2)
  have h1t2 : 0 < 1 + t ^ 2 := by positivity
  have hspos : 0 < s := Real.sqrt_pos.mpr h1t2
  have hs2 : s ^ 2 = 1 + t ^ 2 := Real.sq_sqrt h1t2.le
  set vt : Ket 3 := ((s⁻¹ : ℝ) : ℂ) • (v + (t : ℂ) • w)
  have hvtn_sq : ‖vt‖ ^ 2 = 1 := by
    have hnorm_sum : ‖v + (t : ℂ) • w‖ ^ 2 = 1 + t ^ 2 := by
      have hre : RCLike.re ⟪v, (t : ℂ) • w⟫_ℂ = 0 := by
        rw [inner_smul_right, hvw, mul_zero, map_zero]
      rw [norm_add_sq (𝕜 := ℂ), hre, norm_smul, Complex.norm_real,
        Real.norm_of_nonneg htpos.le, hvn, hwn]
      ring
    rw [norm_smul, Complex.norm_real, Real.norm_of_nonneg (inv_nonneg.mpr hspos.le),
      mul_pow, inv_pow, hs2, hnorm_sum, inv_mul_cancel₀ h1t2.ne']
  have hvtn : ‖vt‖ = 1 := by
    nlinarith [norm_nonneg vt]
  have hvtne : vt ≠ 0 := by
    intro h
    rw [h, norm_zero] at hvtn
    norm_num at hvtn
  set φ : Ray 3 := Projectivization.mk ℂ vt hvtne
  refine ⟨φ, ?_, ?_⟩
  · intro hEq
    have hmk : Projectivization.mk ℂ vt hvtne = Projectivization.mk ℂ v (unitRep_ne_zero ψ) := by
      rw [mk_unitRep ψ]
      exact hEq
    rw [Projectivization.mk_eq_mk_iff'] at hmk
    obtain ⟨a, ha⟩ := hmk
    have h1 : ⟪w, vt⟫_ℂ = ((s⁻¹ * t : ℝ) : ℂ) := by
      have hww : ⟪w, w⟫_ℂ = 1 := by
        rw [inner_self_eq_norm_sq_to_K, hwn]
        norm_num
      simp only [vt, inner_smul_right, inner_add_right, hwv, hww, zero_add, mul_one]
      push_cast
      rfl
    have h2 : ⟪w, a • v⟫_ℂ = 0 := by
      rw [inner_smul_right, hwv, mul_zero]
    rw [← ha, h2] at h1
    have h3 : s⁻¹ * t = 0 := Complex.ofReal_eq_zero.mp h1.symm
    exact (mul_pos (inv_pos.mpr hspos) htpos).ne' h3
  · intro c
    have hproj_diff : ∀ i j : Fin 3, ‖projEntry φ i j - projEntry ψ i j‖ < ε := by
      intro i j
      rw [projEntry_mk vt hvtne hvtn i j]
      have hpsi : projEntry ψ i j = v.ofLp i * starRingEnd ℂ (v.ofLp j) := rfl
      rw [hpsi]
      have hvi : ‖v.ofLp i‖ ≤ 1 := by simpa [hvn] using PiLp.norm_apply_le v i
      have hvj : ‖v.ofLp j‖ ≤ 1 := by simpa [hvn] using PiLp.norm_apply_le v j
      have hwi : ‖w.ofLp i‖ ≤ 1 := by simpa [hwn] using PiLp.norm_apply_le w i
      have hwj : ‖w.ofLp j‖ ≤ 1 := by simpa [hwn] using PiLp.norm_apply_le w j
      have hvt_i : vt.ofLp i = ((s⁻¹ : ℝ) : ℂ) * (v.ofLp i + (t : ℂ) * w.ofLp i) := rfl
      have hvt_j : vt.ofLp j = ((s⁻¹ : ℝ) : ℂ) * (v.ofLp j + (t : ℂ) * w.ofLp j) := rfl
      have hsinv : ((s⁻¹ : ℝ) : ℂ) * ((s⁻¹ : ℝ) : ℂ) = (((1 + t ^ 2)⁻¹ : ℝ) : ℂ) := by
        rw [← Complex.ofReal_mul]
        congr 1
        rw [← sq, inv_pow, hs2]
      have halg :
          vt.ofLp i * starRingEnd ℂ (vt.ofLp j) - v.ofLp i * starRingEnd ℂ (v.ofLp j) =
          (((1 + t ^ 2)⁻¹ : ℝ) : ℂ) *
            ((t : ℂ) * (v.ofLp i * starRingEnd ℂ (w.ofLp j)) +
             (t : ℂ) * (w.ofLp i * starRingEnd ℂ (v.ofLp j)) +
             ((t ^ 2 : ℝ) : ℂ) * (w.ofLp i * starRingEnd ℂ (w.ofLp j) -
                                  v.ofLp i * starRingEnd ℂ (v.ofLp j))) := by
        rw [hvt_i, hvt_j, map_mul, map_add, map_mul, Complex.conj_ofReal, Complex.conj_ofReal]
        have h1t2c : ((1 + t ^ 2 : ℝ) : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr h1t2.ne'
        have hinv1 : (((1 + t ^ 2)⁻¹ : ℝ) : ℂ) * ((1 + t ^ 2 : ℝ) : ℂ) = 1 := by
          rw [← Complex.ofReal_mul, inv_mul_cancel₀ h1t2.ne', Complex.ofReal_one]
        calc
          (↑s⁻¹ * (v.ofLp i + ↑t * w.ofLp i)) *
              (↑s⁻¹ * (starRingEnd ℂ (v.ofLp j) + ↑t * starRingEnd ℂ (w.ofLp j))) -
              v.ofLp i * starRingEnd ℂ (v.ofLp j)
              = (↑s⁻¹ * ↑s⁻¹) * ((v.ofLp i + ↑t * w.ofLp i) *
                  (starRingEnd ℂ (v.ofLp j) + ↑t * starRingEnd ℂ (w.ofLp j))) -
                  ((((1 + t ^ 2)⁻¹ : ℝ) : ℂ) * ((1 + t ^ 2 : ℝ) : ℂ)) *
                    (v.ofLp i * starRingEnd ℂ (v.ofLp j)) := by
                rw [hinv1, one_mul]; ring
          _ = (((1 + t ^ 2)⁻¹ : ℝ) : ℂ) *
                ((v.ofLp i + ↑t * w.ofLp i) *
                  (starRingEnd ℂ (v.ofLp j) + ↑t * starRingEnd ℂ (w.ofLp j)) -
                  ((1 + t ^ 2 : ℝ) : ℂ) * (v.ofLp i * starRingEnd ℂ (v.ofLp j))) := by
                rw [hsinv]; ring
          _ = (((1 + t ^ 2)⁻¹ : ℝ) : ℂ) *
                ((t : ℂ) * (v.ofLp i * starRingEnd ℂ (w.ofLp j)) +
                 (t : ℂ) * (w.ofLp i * starRingEnd ℂ (v.ofLp j)) +
                 ((t ^ 2 : ℝ) : ℂ) * (w.ofLp i * starRingEnd ℂ (w.ofLp j) -
                                      v.ofLp i * starRingEnd ℂ (v.ofLp j))) := by
                push_cast; ring
      rw [halg, norm_mul, Complex.norm_real, Real.norm_of_nonneg (inv_nonneg.mpr h1t2.le)]
      have hinvle : (1 + t ^ 2)⁻¹ ≤ 1 := inv_le_one_of_one_le₀ (by nlinarith)
      have hterm1 : ‖(t : ℂ) * (v.ofLp i * starRingEnd ℂ (w.ofLp j))‖ ≤ t := by
        rw [norm_mul, Complex.norm_real, Real.norm_of_nonneg htpos.le, norm_mul, Complex.norm_conj]
        have : ‖v.ofLp i‖ * ‖w.ofLp j‖ ≤ 1 := by
          nlinarith [norm_nonneg (v.ofLp i), norm_nonneg (w.ofLp j)]
        nlinarith [norm_nonneg (v.ofLp i), norm_nonneg (w.ofLp j)]
      have hterm2 : ‖(t : ℂ) * (w.ofLp i * starRingEnd ℂ (v.ofLp j))‖ ≤ t := by
        rw [norm_mul, Complex.norm_real, Real.norm_of_nonneg htpos.le, norm_mul, Complex.norm_conj]
        have : ‖w.ofLp i‖ * ‖v.ofLp j‖ ≤ 1 := by
          nlinarith [norm_nonneg (w.ofLp i), norm_nonneg (v.ofLp j)]
        nlinarith [norm_nonneg (w.ofLp i), norm_nonneg (v.ofLp j)]
      have hterm3 : ‖((t ^ 2 : ℝ) : ℂ) * (w.ofLp i * starRingEnd ℂ (w.ofLp j) -
          v.ofLp i * starRingEnd ℂ (v.ofLp j))‖ ≤ 2 * t ^ 2 := by
        rw [norm_mul, Complex.norm_real, Real.norm_of_nonneg (sq_nonneg t)]
        have hsub : ‖w.ofLp i * starRingEnd ℂ (w.ofLp j) -
            v.ofLp i * starRingEnd ℂ (v.ofLp j)‖ ≤ 2 := by
          calc
            ‖w.ofLp i * starRingEnd ℂ (w.ofLp j) - v.ofLp i * starRingEnd ℂ (v.ofLp j)‖
                ≤ ‖w.ofLp i * starRingEnd ℂ (w.ofLp j)‖ +
                  ‖v.ofLp i * starRingEnd ℂ (v.ofLp j)‖ := norm_sub_le _ _
            _ = ‖w.ofLp i‖ * ‖w.ofLp j‖ + ‖v.ofLp i‖ * ‖v.ofLp j‖ := by
                  rw [norm_mul, norm_mul, Complex.norm_conj, Complex.norm_conj]
            _ ≤ 1 + 1 := by
                  nlinarith [norm_nonneg (w.ofLp i), norm_nonneg (w.ofLp j),
                    norm_nonneg (v.ofLp i), norm_nonneg (v.ofLp j)]
            _ = 2 := by norm_num
        nlinarith [sq_nonneg t]
      have hbig :
          ‖(t : ℂ) * (v.ofLp i * starRingEnd ℂ (w.ofLp j)) +
           (t : ℂ) * (w.ofLp i * starRingEnd ℂ (v.ofLp j)) +
           ((t ^ 2 : ℝ) : ℂ) * (w.ofLp i * starRingEnd ℂ (w.ofLp j) -
                                v.ofLp i * starRingEnd ℂ (v.ofLp j))‖ ≤ 2 * t + 2 * t ^ 2 := by
        have h12 := norm_add_le
          ((t : ℂ) * (v.ofLp i * starRingEnd ℂ (w.ofLp j)) +
           (t : ℂ) * (w.ofLp i * starRingEnd ℂ (v.ofLp j)))
          (((t ^ 2 : ℝ) : ℂ) * (w.ofLp i * starRingEnd ℂ (w.ofLp j) -
                                v.ofLp i * starRingEnd ℂ (v.ofLp j)))
        have h12' := norm_add_le
          ((t : ℂ) * (v.ofLp i * starRingEnd ℂ (w.ofLp j)))
          ((t : ℂ) * (w.ofLp i * starRingEnd ℂ (v.ofLp j)))
        linarith
      have hmul : (1 + t ^ 2)⁻¹ *
          ‖(t : ℂ) * (v.ofLp i * starRingEnd ℂ (w.ofLp j)) +
           (t : ℂ) * (w.ofLp i * starRingEnd ℂ (v.ofLp j)) +
           ((t ^ 2 : ℝ) : ℂ) * (w.ofLp i * starRingEnd ℂ (w.ofLp j) -
                                v.ofLp i * starRingEnd ℂ (v.ofLp j))‖ ≤ 2 * t + 2 * t ^ 2 := by
        nlinarith [norm_nonneg ((t : ℂ) * (v.ofLp i * starRingEnd ℂ (w.ofLp j)) +
           (t : ℂ) * (w.ofLp i * starRingEnd ℂ (v.ofLp j)) +
           ((t ^ 2 : ℝ) : ℂ) * (w.ofLp i * starRingEnd ℂ (w.ofLp j) -
                                v.ofLp i * starRingEnd ℂ (v.ofLp j)))]
      have ht2 : t ^ 2 ≤ t := by nlinarith
      linarith
    rcases c with ⟨i, j, b⟩
    cases b
    · simpa [coord] using lt_of_le_of_lt (Complex.abs_im_le_norm _) (hproj_diff i j)
    · simpa [coord] using lt_of_le_of_lt (Complex.abs_re_le_norm _) (hproj_diff i j)

/-! ### Section 3: Geometric weights, hat rounding, cells, and paths -/

def rRatio : ℝ := 5 / 6

def resid (k : ℕ) : ℝ := rRatio ^ k

def levelWeight (k : ℕ) : ℝ := (1 / 6) * resid k

def stepSize (k : ℕ) : ℝ := resid k / 216

lemma resid_pos (k : ℕ) : 0 < resid k := by
  unfold resid rRatio
  positivity

lemma levelWeight_pos (k : ℕ) : 0 < levelWeight k := by
  unfold levelWeight
  have := resid_pos k
  positivity

lemma stepSize_pos (k : ℕ) : 0 < stepSize k := by
  unfold stepSize
  have := resid_pos k
  positivity

lemma resid_sub_levelWeight (k : ℕ) : resid k - levelWeight k = resid (k + 1) := by
  unfold levelWeight resid rRatio
  rw [pow_succ']
  ring

lemma sum_levelWeight_range (N : ℕ) : ∑ k ∈ Finset.range N, levelWeight k = 1 - resid N := by
  induction N with
  | zero => simp [resid]
  | succ N ih =>
    rw [Finset.sum_range_succ, ih]
    linarith [resid_sub_levelWeight N]

lemma hasSum_levelWeight : HasSum levelWeight 1 := by
  rw [hasSum_iff_tendsto_nat_of_nonneg (fun k => (levelWeight_pos k).le)]
  simp_rw [sum_levelWeight_range]
  have hlim : Tendsto resid atTop (𝓝 0) := by
    unfold resid rRatio
    exact tendsto_pow_atTop_nhds_zero_of_lt_one (by norm_num) (by norm_num)
  simpa using (tendsto_const_nhds (x := (1 : ℝ))).sub hlim

def hat (h u : ℝ) (z : ℤ) : ℝ := max 0 (1 - |u / h - (z : ℝ)|)

def hatSupport (h u : ℝ) : Finset ℤ := {⌊u / h⌋, ⌊u / h⌋ + 1}

lemma hat_nonneg (h u : ℝ) (z : ℤ) : 0 ≤ hat h u z := le_max_left _ _

lemma hat_pos_iff {h u : ℝ} {z : ℤ} (hh : 0 < h) :
    0 < hat h u z ↔ |u - h * (z : ℝ)| < h := by
  unfold hat
  rw [lt_max_iff]
  simp only [lt_irrefl, false_or, sub_pos]
  have hrew : |u / h - (z : ℝ)| = |u - h * (z : ℝ)| / h := by
    rw [show u / h - (z : ℝ) = (u - h * (z : ℝ)) / h by field_simp,
      abs_div, abs_of_pos hh]
  rw [hrew, div_lt_one hh]

lemma hat_eq_zero_of_not_mem {h u : ℝ} {z : ℤ} (hz : z ∉ hatSupport h u) :
    hat h u z = 0 := by
  unfold hatSupport at hz
  simp only [Finset.mem_insert, Finset.mem_singleton, not_or] at hz
  obtain ⟨hne1, hne2⟩ := hz
  unfold hat
  apply max_eq_left
  have hfl : (⌊u / h⌋ : ℝ) ≤ u / h := Int.floor_le (u / h)
  have hlt : u / h < (⌊u / h⌋ : ℝ) + 1 := Int.lt_floor_add_one (u / h)
  have hcase : z ≤ ⌊u / h⌋ - 1 ∨ ⌊u / h⌋ + 2 ≤ z := by omega
  rcases hcase with hle | hge
  · have hleR : (z : ℝ) ≤ (⌊u / h⌋ : ℝ) - 1 := by exact_mod_cast hle
    have : 1 ≤ u / h - (z : ℝ) := by linarith
    have : 1 ≤ |u / h - (z : ℝ)| := le_trans this (le_abs_self _)
    linarith
  · have hgeR : (⌊u / h⌋ : ℝ) + 2 ≤ (z : ℝ) := by exact_mod_cast hge
    have : 1 ≤ (z : ℝ) - u / h := by linarith
    have : 1 ≤ |u / h - (z : ℝ)| := by
      rw [abs_sub_comm]
      exact le_trans this (le_abs_self _)
    linarith

lemma sum_hat_support (h u : ℝ) : ∑ z ∈ hatSupport h u, hat h u z = 1 := by
  unfold hatSupport
  have hne : (⌊u / h⌋ : ℤ) ≠ ⌊u / h⌋ + 1 := by omega
  rw [Finset.sum_pair hne]
  have hfl : (⌊u / h⌋ : ℝ) ≤ u / h := Int.floor_le (u / h)
  have hlt : u / h < (⌊u / h⌋ : ℝ) + 1 := Int.lt_floor_add_one (u / h)
  unfold hat
  have h1 : |u / h - (⌊u / h⌋ : ℝ)| = u / h - (⌊u / h⌋ : ℝ) :=
    abs_of_nonneg (by linarith)
  have h2 : |u / h - ((⌊u / h⌋ + 1 : ℤ) : ℝ)| = ((⌊u / h⌋ : ℝ) + 1) - u / h := by
    push_cast
    rw [abs_of_neg (by linarith)]
    ring
  rw [h1, h2, max_eq_right (by linarith), max_eq_right (by linarith)]
  ring

def cellProb (k : ℕ) (ψ : Ray 3) (z : Coord → ℤ) : ℝ :=
  ∏ c : Coord, hat (stepSize k) (coord ψ c) (z c)

def cellSupport (k : ℕ) (ψ : Ray 3) : Finset (Coord → ℤ) :=
  Fintype.piFinset (fun c => hatSupport (stepSize k) (coord ψ c))

lemma cellProb_nonneg (k : ℕ) (ψ : Ray 3) (z : Coord → ℤ) : 0 ≤ cellProb k ψ z :=
  Finset.prod_nonneg fun _ _ => hat_nonneg _ _ _

lemma cellProb_eq_zero_of_not_mem (k : ℕ) (ψ : Ray 3) (z : Coord → ℤ)
    (hz : z ∉ cellSupport k ψ) : cellProb k ψ z = 0 := by
  unfold cellSupport at hz
  rw [Fintype.mem_piFinset] at hz
  push Not at hz
  obtain ⟨c, hc⟩ := hz
  exact Finset.prod_eq_zero (Finset.mem_univ c) (hat_eq_zero_of_not_mem hc)

lemma sum_cellSupport (k : ℕ) (ψ : Ray 3) :
    ∑ z ∈ cellSupport k ψ, cellProb k ψ z = 1 := by
  unfold cellSupport cellProb
  rw [← Finset.prod_univ_sum]
  simp [sum_hat_support]

lemma cellProb_pos_iff (k : ℕ) (ψ : Ray 3) (z : Coord → ℤ) :
    0 < cellProb k ψ z ↔ ∀ c : Coord, |coord ψ c - stepSize k * (z c : ℝ)| < stepSize k := by
  unfold cellProb
  constructor
  · intro hpos c
    rw [← hat_pos_iff (stepSize_pos k)]
    by_contra hle
    have h0 : hat (stepSize k) (coord ψ c) (z c) = 0 :=
      le_antisymm (not_lt.mp hle) (hat_nonneg _ _ _)
    have hprod0 : ∏ c' : Coord, hat (stepSize k) (coord ψ c') (z c') = 0 :=
      Finset.prod_eq_zero (Finset.mem_univ c) h0
    linarith
  · intro hall
    exact Finset.prod_pos fun c _ => (hat_pos_iff (stepSize_pos k)).mpr (hall c)

lemma coord_diff_of_cellProb_pos {k : ℕ} {ψ₁ ψ₂ : Ray 3} {z : Coord → ℤ}
    (h₁ : 0 < cellProb k ψ₁ z) (h₂ : 0 < cellProb k ψ₂ z) (c : Coord) :
    |coord ψ₁ c - coord ψ₂ c| ≤ 2 * stepSize k := by
  have hc1 := (cellProb_pos_iff k ψ₁ z).mp h₁ c
  have hc2 := (cellProb_pos_iff k ψ₂ z).mp h₂ c
  have htri : |coord ψ₁ c - coord ψ₂ c| ≤
      |coord ψ₁ c - stepSize k * (z c : ℝ)| + |coord ψ₂ c - stepSize k * (z c : ℝ)| := by
    calc
      |coord ψ₁ c - coord ψ₂ c|
          = |(coord ψ₁ c - stepSize k * (z c : ℝ)) -
              (coord ψ₂ c - stepSize k * (z c : ℝ))| := by ring_nf
      _ ≤ |coord ψ₁ c - stepSize k * (z c : ℝ)| +
          |coord ψ₂ c - stepSize k * (z c : ℝ)| := abs_sub _ _
  linarith

lemma cellProb_pos_ball {k : ℕ} {ψ : Ray 3} {z : Coord → ℤ} (h : 0 < cellProb k ψ z) :
    ∃ ε > 0, ∀ φ : Ray 3, (∀ c : Coord, |coord φ c - coord ψ c| < ε) → 0 < cellProb k φ z := by
  have hall := (cellProb_pos_iff k ψ z).mp h
  let g : Coord → ℝ := fun c => stepSize k - |coord ψ c - stepSize k * (z c : ℝ)|
  have hne : (Finset.univ : Finset Coord).Nonempty := ⟨(0, 0, true), Finset.mem_univ _⟩
  let ε : ℝ := Finset.univ.inf' hne g
  have hε : 0 < ε := by
    rw [Finset.lt_inf'_iff]
    intro c _
    exact sub_pos.mpr (hall c)
  refine ⟨ε, hε, fun φ hφ => ?_⟩
  rw [cellProb_pos_iff]
  intro c
  have hεle : ε ≤ g c := Finset.inf'_le g (Finset.mem_univ c)
  have htri : |coord φ c - stepSize k * (z c : ℝ)| ≤
      |coord φ c - coord ψ c| + |coord ψ c - stepSize k * (z c : ℝ)| := by
    calc
      |coord φ c - stepSize k * (z c : ℝ)|
          = |(coord φ c - coord ψ c) + (coord ψ c - stepSize k * (z c : ℝ))| := by ring_nf
      _ ≤ |coord φ c - coord ψ c| + |coord ψ c - stepSize k * (z c : ℝ)| := abs_add_le _ _
  have hφc := hφ c
  linarith

abbrev Path : ℕ → Type
  | 0 => Unit
  | n + 1 => Path n × (Coord → ℤ)

def pathProb (ψ : Ray 3) : ∀ n, Path n → ℝ
  | 0, _ => 1
  | n + 1, (p, z) => pathProb ψ n p * cellProb n ψ z

def pathSupport (ψ : Ray 3) : ∀ n, Finset (Path n)
  | 0 => {()}
  | n + 1 => pathSupport ψ n ×ˢ cellSupport n ψ

lemma pathProb_nonneg (ψ : Ray 3) : ∀ n (p : Path n), 0 ≤ pathProb ψ n p
  | 0, _ => zero_le_one
  | n + 1, (p, z) => mul_nonneg (pathProb_nonneg ψ n p) (cellProb_nonneg n ψ z)

lemma pathProb_eq_zero_of_not_mem (ψ : Ray 3) :
    ∀ n (p : Path n), p ∉ pathSupport ψ n → pathProb ψ n p = 0
  | 0, (), hp => False.elim (hp (by simp [pathSupport]))
  | n + 1, (p, z), hp => by
    simp only [pathSupport, Finset.mem_product, not_and_or] at hp
    rcases hp with h1 | h2
    · simp [pathProb, pathProb_eq_zero_of_not_mem ψ n p h1]
    · simp [pathProb, cellProb_eq_zero_of_not_mem n ψ z h2]

lemma sum_pathSupport (ψ : Ray 3) : ∀ n, ∑ p ∈ pathSupport ψ n, pathProb ψ n p = 1
  | 0 => by simp [pathSupport, pathProb]
  | n + 1 => by
    simp only [pathSupport]
    rw [Finset.sum_product]
    simp only [pathProb]
    simp_rw [← Finset.mul_sum, sum_cellSupport, mul_one]
    exact sum_pathSupport ψ n

lemma pathProb_pos_ball (ψ : Ray 3) :
    ∀ n (p : Path n), 0 < pathProb ψ n p →
      ∃ ε > 0, ∀ φ : Ray 3, (∀ c : Coord, |coord φ c - coord ψ c| < ε) → 0 < pathProb φ n p
  | 0, _, _ => ⟨1, zero_lt_one, fun _ _ => zero_lt_one⟩
  | n + 1, (p, z), hpos => by
    simp only [pathProb] at hpos
    have hp_pos : 0 < pathProb ψ n p := by
      rcases (pathProb_nonneg ψ n p).lt_or_eq with h | h
      · exact h
      · rw [← h, zero_mul] at hpos; exact absurd hpos (lt_irrefl _)
    have hz_pos : 0 < cellProb n ψ z := by
      rcases (cellProb_nonneg n ψ z).lt_or_eq with h | h
      · exact h
      · rw [← h, mul_zero] at hpos; exact absurd hpos (lt_irrefl _)
    obtain ⟨ε₁, hε₁, h1⟩ := pathProb_pos_ball ψ n p hp_pos
    obtain ⟨ε₂, hε₂, h2⟩ := cellProb_pos_ball hz_pos
    refine ⟨min ε₁ ε₂, lt_min hε₁ hε₂, fun φ hφ => ?_⟩
    exact mul_pos
      (h1 φ fun c => lt_of_lt_of_le (hφ c) (min_le_left _ _))
      (h2 φ fun c => lt_of_lt_of_le (hφ c) (min_le_right _ _))

/-! ### Section 4: Greedy path allocation and Born rule convergence -/

def repRay (k : ℕ) (z : Coord → ℤ) : Ray 3 :=
  if h : ∃ ψ : Ray 3, 0 < cellProb k ψ z then Classical.choose h else baseRay

lemma cellProb_repRay_pos {k : ℕ} {ψ : Ray 3} {z : Coord → ℤ} (h : 0 < cellProb k ψ z) :
    0 < cellProb k (repRay k z) z := by
  have hex : ∃ ψ' : Ray 3, 0 < cellProb k ψ' z := ⟨ψ, h⟩
  unfold repRay
  simp only [hex, ↓reduceDIte]
  exact Classical.choose_spec hex

def chosenOf (m : BasisMeasurement 3) (k : ℕ) (z : Coord → ℤ) (s : ↥m.val → ℝ) : ↥m.val :=
  Classical.choose (Finset.exists_max_image (Finset.univ : Finset ↥m.val)
    (fun o : ↥m.val => born o.val (repRay k z) - s o) (nonempty_basisMeasurement m))

lemma chosenOf_ge (m : BasisMeasurement 3) (k : ℕ) (z : Coord → ℤ) (s : ↥m.val → ℝ)
    (o : ↥m.val) :
    born o.val (repRay k z) - s o ≤
      born (chosenOf m k z s).val (repRay k z) - s (chosenOf m k z s) := by
  have hspec := Classical.choose_spec (Finset.exists_max_image (Finset.univ : Finset ↥m.val)
    (fun o : ↥m.val => born o.val (repRay k z) - s o) (nonempty_basisMeasurement m))
  exact hspec.2 o (Finset.mem_univ o)

def spent (m : BasisMeasurement 3) : ∀ n, Path n → ↥m.val → ℝ
  | 0, _, _ => 0
  | n + 1, (p, z), o =>
    spent m n p o + if o = chosenOf m n z (spent m n p) then levelWeight n else 0

def chosen (m : BasisMeasurement 3) (n : ℕ) (p : Path (n + 1)) : ↥m.val :=
  chosenOf m n p.2 (spent m n p.1)

lemma sum_spent (m : BasisMeasurement 3) :
    ∀ n (p : Path n), ∑ o : ↥m.val, spent m n p o = 1 - resid n
  | 0, _ => by simp [spent, resid]
  | n + 1, (p, z) => by
    simp only [spent, Finset.sum_add_distrib, sum_spent m n p, Finset.sum_ite_eq',
      Finset.mem_univ, ite_true]
    linarith [resid_sub_levelWeight n]

lemma chosenOf_ge_avg (m : BasisMeasurement 3) (k : ℕ) (z : Coord → ℤ) (s : ↥m.val → ℝ)
    (hs : ∑ o : ↥m.val, s o = 1 - resid k) :
    resid k / 3 ≤ born (chosenOf m k z s).val (repRay k z) - s (chosenOf m k z s) := by
  have hsum : ∑ o : ↥m.val, (born o.val (repRay k z) - s o) = resid k := by
    rw [Finset.sum_sub_distrib, sum_born_basisMeasurement, hs]
    ring
  have hle : ∑ o : ↥m.val, (born o.val (repRay k z) - s o) ≤
      ∑ _o : ↥m.val, (born (chosenOf m k z s).val (repRay k z) - s (chosenOf m k z s)) :=
    Finset.sum_le_sum fun o _ => chosenOf_ge m k z s o
  rw [hsum, Finset.sum_const, Finset.card_univ, card_basisMeasurement] at hle
  simp only [nsmul_eq_mul, Nat.cast_ofNat] at hle
  linarith

lemma spent_le_born (m : BasisMeasurement 3) (ψ : Ray 3) :
    ∀ n (p : Path n), 0 < pathProb ψ n p → ∀ o : ↥m.val, spent m n p o ≤ born o.val ψ
  | 0, _, _, o => by
    simp [spent, born_nonneg]
  | n + 1, (p, z), hpos, o => by
    simp only [pathProb] at hpos
    have hp_pos : 0 < pathProb ψ n p := by
      rcases (pathProb_nonneg ψ n p).lt_or_eq with h | h
      · exact h
      · rw [← h, zero_mul] at hpos; exact absurd hpos (lt_irrefl _)
    have hz_pos : 0 < cellProb n ψ z := by
      rcases (cellProb_nonneg n ψ z).lt_or_eq with h | h
      · exact h
      · rw [← h, mul_zero] at hpos; exact absurd hpos (lt_irrefl _)
    simp only [spent]
    by_cases ho : o = chosenOf m n z (spent m n p)
    · subst ho
      simp only [↓reduceIte]
      have havg := chosenOf_ge_avg m n z (spent m n p) (sum_spent m n p)
      have hrep := cellProb_repRay_pos hz_pos
      have hdiff : |born (chosenOf m n z (spent m n p)).val ψ -
          born (chosenOf m n z (spent m n p)).val (repRay n z)| ≤ 18 * (2 * stepSize n) :=
        abs_born_sub_le _ ψ (repRay n z) (by linarith [stepSize_pos n])
          (fun c => coord_diff_of_cellProb_pos hz_pos hrep c)
      have hdiff' : born (chosenOf m n z (spent m n p)).val (repRay n z) -
          born (chosenOf m n z (spent m n p)).val ψ ≤ 36 * stepSize n := by
        have := neg_le_of_abs_le hdiff
        linarith
      have hstep : 36 * stepSize n = resid n / 6 := by
        unfold stepSize
        ring
      have hw : levelWeight n = resid n / 6 := by
        unfold levelWeight
        ring
      linarith
    · simp only [ho, ↓reduceIte, add_zero]
      exact spent_le_born m ψ n p hp_pos o

lemma born_sub_spent_le_resid (m : BasisMeasurement 3) (ψ : Ray 3)
    (n : ℕ) (p : Path n) (hp : 0 < pathProb ψ n p) (o : ↥m.val) :
    born o.val ψ - spent m n p o ≤ resid n := by
  have hsingle : born o.val ψ - spent m n p o ≤
      ∑ o' : ↥m.val, (born o'.val ψ - spent m n p o') :=
    Finset.single_le_sum (fun o' _ => sub_nonneg.mpr (spent_le_born m ψ n p hp o'))
      (Finset.mem_univ o)
  rw [Finset.sum_sub_distrib, sum_born_basisMeasurement, sum_spent] at hsingle
  linarith

def levelHit (m : BasisMeasurement 3) (ψ : Ray 3) (o : ↥m.val) (n : ℕ) : ℝ :=
  ∑ p ∈ pathSupport ψ (n + 1),
    if chosen m n p = o then levelWeight n * pathProb ψ (n + 1) p else 0

lemma levelHit_nonneg (m : BasisMeasurement 3) (ψ : Ray 3) (o : ↥m.val) (n : ℕ) :
    0 ≤ levelHit m ψ o n := by
  refine Finset.sum_nonneg fun p _ => ?_
  split_ifs
  · exact mul_nonneg (levelWeight_pos n).le (pathProb_nonneg ψ (n + 1) p)
  · exact le_refl 0

lemma sum_levelHit_eq_expect_spent (m : BasisMeasurement 3) (ψ : Ray 3) (o : ↥m.val) :
    ∀ N : ℕ, ∑ n ∈ Finset.range N, levelHit m ψ o n =
      ∑ p ∈ pathSupport ψ N, pathProb ψ N p * spent m N p o
  | 0 => by simp [pathSupport, spent]
  | N + 1 => by
    rw [Finset.sum_range_succ, sum_levelHit_eq_expect_spent m ψ o N]
    have hsplit :
        ∑ p ∈ pathSupport ψ (N + 1), pathProb ψ (N + 1) p * spent m (N + 1) p o =
        (∑ p ∈ pathSupport ψ (N + 1), pathProb ψ (N + 1) p * spent m N p.1 o) +
        (∑ p ∈ pathSupport ψ (N + 1),
          pathProb ψ (N + 1) p * (if o = chosen m N p then levelWeight N else 0)) := by
      rw [← Finset.sum_add_distrib]
      refine Finset.sum_congr rfl fun p _ => ?_
      rcases p with ⟨p₁, z⟩
      simp only [spent, chosen, mul_add]
      congr 1
    rw [hsplit]
    have hfirst :
        ∑ p ∈ pathSupport ψ (N + 1), pathProb ψ (N + 1) p * spent m N p.1 o =
        ∑ p ∈ pathSupport ψ N, pathProb ψ N p * spent m N p o := by
      simp only [pathSupport]
      rw [Finset.sum_product]
      simp only [pathProb]
      refine Finset.sum_congr rfl fun p _ => ?_
      have hfactor : ∑ z ∈ cellSupport N ψ, pathProb ψ N p * cellProb N ψ z * spent m N p o =
          (pathProb ψ N p * spent m N p o) * ∑ z ∈ cellSupport N ψ, cellProb N ψ z := by
        rw [Finset.mul_sum]
        refine Finset.sum_congr rfl fun z _ => by ring
      rw [hfactor, sum_cellSupport, mul_one]
    have hsecond :
        ∑ p ∈ pathSupport ψ (N + 1),
          pathProb ψ (N + 1) p * (if o = chosen m N p then levelWeight N else 0) =
        levelHit m ψ o N := by
      unfold levelHit
      refine Finset.sum_congr rfl fun p _ => ?_
      by_cases h : chosen m N p = o
      · simp only [h, ↓reduceIte]; ring
      · have h' : o ≠ chosen m N p := Ne.symm h
        simp only [h, h', ↓reduceIte, mul_zero]
    rw [hfirst, hsecond]

lemma hasSum_levelHit (m : BasisMeasurement 3) (ψ : Ray 3) (o : ↥m.val) :
    HasSum (levelHit m ψ o) (born o.val ψ) := by
  rw [hasSum_iff_tendsto_nat_of_nonneg (levelHit_nonneg m ψ o)]
  simp_rw [sum_levelHit_eq_expect_spent]
  have hbounds : ∀ N : ℕ,
      0 ≤ born o.val ψ - ∑ p ∈ pathSupport ψ N, pathProb ψ N p * spent m N p o ∧
      born o.val ψ - ∑ p ∈ pathSupport ψ N, pathProb ψ N p * spent m N p o ≤ resid N := by
    intro N
    have hdiff :
        born o.val ψ - ∑ p ∈ pathSupport ψ N, pathProb ψ N p * spent m N p o =
        ∑ p ∈ pathSupport ψ N, pathProb ψ N p * (born o.val ψ - spent m N p o) := by
      have h1 : born o.val ψ = ∑ p ∈ pathSupport ψ N, pathProb ψ N p * born o.val ψ := by
        rw [← Finset.sum_mul, sum_pathSupport, one_mul]
      conv_lhs => rw [h1]
      rw [← Finset.sum_sub_distrib]
      refine Finset.sum_congr rfl fun p _ => by ring
    rw [hdiff]
    constructor
    · refine Finset.sum_nonneg fun p _ => ?_
      rcases (pathProb_nonneg ψ N p).lt_or_eq with hp | hp
      · exact mul_nonneg hp.le (sub_nonneg.mpr (spent_le_born m ψ N p hp o))
      · rw [← hp, zero_mul]
    · calc
        ∑ p ∈ pathSupport ψ N, pathProb ψ N p * (born o.val ψ - spent m N p o)
            ≤ ∑ p ∈ pathSupport ψ N, pathProb ψ N p * resid N := by
              refine Finset.sum_le_sum fun p _ => ?_
              rcases (pathProb_nonneg ψ N p).lt_or_eq with hp | hp
              · exact mul_le_mul_of_nonneg_left
                  (born_sub_spent_le_resid m ψ N p hp o) hp.le
              · rw [← hp, zero_mul, zero_mul]
        _ = resid N := by rw [← Finset.sum_mul, sum_pathSupport, one_mul]
  have hresid0 : Tendsto resid atTop (𝓝 0) := by
    unfold resid rRatio
    exact tendsto_pow_atTop_nhds_zero_of_lt_one (by norm_num) (by norm_num)
  have hsub0 : Tendsto (fun N => born o.val ψ -
      ∑ p ∈ pathSupport ψ N, pathProb ψ N p * spent m N p o) atTop (𝓝 0) :=
    tendsto_of_tendsto_of_tendsto_of_le_of_le tendsto_const_nhds hresid0
      (fun N => (hbounds N).1) (fun N => (hbounds N).2)
  have hlim := (tendsto_const_nhds (x := born o.val ψ)).sub hsub0
  simpa only [sub_sub_cancel, sub_zero] using hlim

/-! ### Section 5: Discrete ontic space, preparation measures, and OntologicalModel -/

abbrev Ontic : Type := Σ n : ℕ, Path (n + 1)

local instance : MeasurableSpace Ontic := ⊤

def pmf (ψ : Ray 3) (ω : Ontic) : ℝ :=
  levelWeight ω.1 * pathProb ψ (ω.1 + 1) ω.2

lemma pmf_nonneg (ψ : Ray 3) (ω : Ontic) : 0 ≤ pmf ψ ω :=
  mul_nonneg (levelWeight_pos ω.1).le (pathProb_nonneg ψ (ω.1 + 1) ω.2)

lemma tsum_ofReal_pmf_level (ψ : Ray 3) (n : ℕ) :
    ∑' p : Path (n + 1), ENNReal.ofReal (pmf ψ ⟨n, p⟩) = ENNReal.ofReal (levelWeight n) := by
  have hfin : ∑' p : Path (n + 1), ENNReal.ofReal (pmf ψ ⟨n, p⟩) =
      ∑ p ∈ pathSupport ψ (n + 1), ENNReal.ofReal (pmf ψ ⟨n, p⟩) := by
    refine tsum_eq_sum fun p hp => ?_
    simp [pmf, pathProb_eq_zero_of_not_mem ψ (n + 1) p hp]
  rw [hfin, ← ENNReal.ofReal_sum_of_nonneg (fun p _ => pmf_nonneg ψ ⟨n, p⟩)]
  congr 1
  simp only [pmf]
  rw [← Finset.mul_sum, sum_pathSupport, mul_one]

lemma tsum_ofReal_pmf (ψ : Ray 3) : ∑' ω : Ontic, ENNReal.ofReal (pmf ψ ω) = 1 := by
  have hsig : (∑' ω : Ontic, ENNReal.ofReal (pmf ψ ω)) =
      ∑' n : ℕ, ∑' p : Path (n + 1), ENNReal.ofReal (pmf ψ ⟨n, p⟩) :=
    ENNReal.tsum_sigma (f := fun n p => ENNReal.ofReal (pmf ψ ⟨n, p⟩))
  rw [hsig]
  have hinner : (∑' n : ℕ, ∑' p : Path (n + 1), ENNReal.ofReal (pmf ψ ⟨n, p⟩)) =
      ∑' n : ℕ, ENNReal.ofReal (levelWeight n) :=
    tsum_congr fun n => tsum_ofReal_pmf_level ψ n
  rw [hinner]
  rw [← ENNReal.ofReal_tsum_of_nonneg (fun n => (levelWeight_pos n).le)
    hasSum_levelWeight.summable, hasSum_levelWeight.tsum_eq, ENNReal.ofReal_one]

def prepMeasure (ψ : Ray 3) : Measure Ontic :=
  Measure.sum (fun ω : Ontic => ENNReal.ofReal (pmf ψ ω) • Measure.dirac ω)

lemma prepMeasure_apply (ψ : Ray 3) (D : Set Ontic) :
    prepMeasure ψ D = ∑' ω : Ontic, if ω ∈ D then ENNReal.ofReal (pmf ψ ω) else 0 := by
  unfold prepMeasure
  rw [Measure.sum_apply _ (MeasurableSet.of_discrete)]
  congr 1
  funext ω
  rw [Measure.smul_apply, Measure.dirac_apply' _ MeasurableSet.of_discrete, smul_eq_mul]
  by_cases h : ω ∈ D
  · simp [h]
  · simp [h]

lemma isProbabilityMeasure_prepMeasure (ψ : Ray 3) : IsProbabilityMeasure (prepMeasure ψ) := by
  refine ⟨?_⟩
  rw [prepMeasure_apply]
  simpa using tsum_ofReal_pmf ψ

lemma prepMeasure_pos_iff (ψ : Ray 3) (D : Set Ontic) :
    0 < prepMeasure ψ D ↔ ∃ ω ∈ D, 0 < pmf ψ ω := by
  rw [prepMeasure_apply, pos_iff_ne_zero, ne_eq, ENNReal.tsum_eq_zero]
  push Not
  constructor
  · rintro ⟨ω, hω⟩
    by_cases hmem : ω ∈ D
    · simp only [hmem, ↓reduceIte, ne_eq, ENNReal.ofReal_eq_zero, not_le] at hω
      exact ⟨ω, hmem, hω⟩
    · simp only [hmem, ↓reduceIte] at hω
      exact absurd rfl hω
  · rintro ⟨ω, hmem, hpos⟩
    refine ⟨ω, ?_⟩
    simp only [hmem, ↓reduceIte, ne_eq, ENNReal.ofReal_eq_zero, not_le]
    exact hpos

def resp (m : BasisMeasurement 3) (o : ↥m.val) (ω : Ontic) : ℝ :=
  if chosen m ω.1 ω.2 = o then 1 else 0

lemma integral_resp_eq_born (m : BasisMeasurement 3) (o : ↥m.val) (ψ : Ray 3) :
    ∫ ω, resp m o ω ∂(prepMeasure ψ) = born o.val ψ := by
  let A : Set Ontic := {ω | chosen m ω.1 ω.2 = o}
  have hresp : resp m o = A.indicator (1 : Ontic → ℝ) := by
    funext ω
    by_cases h : chosen m ω.1 ω.2 = o
    · simp [resp, A, Set.indicator_of_mem, h]
    · simp [resp, A, Set.indicator_of_notMem, h]
  rw [hresp, integral_indicator_one MeasurableSet.of_discrete, Measure.real_def,
    prepMeasure_apply, ← ENNReal.toReal_ofReal (born_nonneg o.val ψ)]
  congr 1
  have hsig :
      (∑' ω : Ontic, if ω ∈ A then ENNReal.ofReal (pmf ψ ω) else 0) =
      ∑' n : ℕ, ∑' p : Path (n + 1),
        if (⟨n, p⟩ : Ontic) ∈ A then ENNReal.ofReal (pmf ψ ⟨n, p⟩) else 0 :=
    ENNReal.tsum_sigma (f := fun n p =>
      if (⟨n, p⟩ : Ontic) ∈ A then ENNReal.ofReal (pmf ψ ⟨n, p⟩) else 0)
  trans (∑' ω : Ontic, if ω ∈ A then ENNReal.ofReal (pmf ψ ω) else 0)
  · congr 1
    funext ω
    split_ifs <;> rfl
  · rw [hsig]
    have hlevel : ∀ n : ℕ,
        (∑' p : Path (n + 1), if (⟨n, p⟩ : Ontic) ∈ A then ENNReal.ofReal (pmf ψ ⟨n, p⟩) else 0) =
        ENNReal.ofReal (levelHit m ψ o n) := by
      intro n
      have hfin :
          (∑' p : Path (n + 1),
            if (⟨n, p⟩ : Ontic) ∈ A then ENNReal.ofReal (pmf ψ ⟨n, p⟩) else 0) =
          ∑ p ∈ pathSupport ψ (n + 1),
            if (⟨n, p⟩ : Ontic) ∈ A then ENNReal.ofReal (pmf ψ ⟨n, p⟩) else 0 := by
        refine tsum_eq_sum fun p hp => ?_
        split_ifs
        · simp [pmf, pathProb_eq_zero_of_not_mem ψ (n + 1) p hp]
        · rfl
      rw [hfin]
      have hterm : ∀ p : Path (n + 1),
          (if (⟨n, p⟩ : Ontic) ∈ A then ENNReal.ofReal (pmf ψ ⟨n, p⟩) else 0) =
          ENNReal.ofReal (if chosen m n p = o then levelWeight n * pathProb ψ (n + 1) p else 0) := by
        intro p
        by_cases h : chosen m n p = o
        · simp [A, pmf, h]
        · simp [A, h]
      simp_rw [hterm]
      rw [← ENNReal.ofReal_sum_of_nonneg]
      · rfl
      · intro p _
        split_ifs
        · exact mul_nonneg (levelWeight_pos n).le (pathProb_nonneg ψ (n + 1) p)
        · exact le_refl 0
    simp_rw [hlevel]
    rw [← ENNReal.ofReal_tsum_of_nonneg (levelHit_nonneg m ψ o)
      (hasSum_levelHit m ψ o).summable, (hasSum_levelHit m ψ o).tsum_eq]

lemma exists_shared_atom (ψ : Ray 3) (ω : Ontic) (hω : 0 < pmf ψ ω) :
    ∃ φ : Ray 3, φ ≠ ψ ∧ 0 < pmf φ ω := by
  rcases ω with ⟨n, p⟩
  unfold pmf at hω ⊢
  have hp_pos : 0 < pathProb ψ (n + 1) p := by
    rcases (pathProb_nonneg ψ (n + 1) p).lt_or_eq with h | h
    · exact h
    · rw [← h, mul_zero] at hω; exact absurd hω (lt_irrefl _)
  obtain ⟨ε, hε, hball⟩ := pathProb_pos_ball ψ (n + 1) p hp_pos
  obtain ⟨φ, hne, hclose⟩ := exists_distinct_close_ray ψ hε
  exact ⟨φ, hne, mul_pos (levelWeight_pos n) (hball φ hclose)⟩

def model : @OntologicalModel 3 Ontic ⊤ where
  preparation := prepMeasure
  probability := isProbabilityMeasure_prepMeasure
  response := resp
  measurableResponse := fun _ _ => Measurable.of_discrete
  nonnegativeResponse := fun _ _ _ => by
    unfold resp
    split_ifs <;> norm_num
  normalizedResponse := fun m ω => by
    unfold resp
    simp
  bornRule := fun v hv hvn b i => by
    rw [integral_resp_eq_born]
    exact born_basisRay b i v hv hvn
  overlappingPair := by
    have huniv : 0 < prepMeasure baseRay Set.univ := by
      have := isProbabilityMeasure_prepMeasure baseRay
      rw [measure_univ]
      exact zero_lt_one
    obtain ⟨ω, _, hω⟩ := (prepMeasure_pos_iff baseRay Set.univ).mp huniv
    obtain ⟨φ, hne, hφ⟩ := exists_shared_atom baseRay ω hω
    refine ⟨baseRay, φ, hne.symm, ?_⟩
    rintro ⟨S, _, hS1, hS2⟩
    by_cases hmem : ω ∈ S
    · have hpos : 0 < prepMeasure baseRay S :=
        (prepMeasure_pos_iff baseRay S).mpr ⟨ω, hmem, hω⟩
      rw [hS1] at hpos
      exact lt_irrefl 0 hpos
    · have hpos : 0 < prepMeasure φ Sᶜ :=
        (prepMeasure_pos_iff φ Sᶜ).mpr ⟨ω, hmem, hφ⟩
      rw [hS2] at hpos
      exact lt_irrefl 0 hpos
  noExclusiveEvent := fun ψ D _ hD => by
    obtain ⟨ω, hmem, hω⟩ := (prepMeasure_pos_iff ψ D).mp hD
    obtain ⟨φ, hne, hφ⟩ := exists_shared_atom ψ ω hω
    exact ⟨φ, hne, (prepMeasure_pos_iff φ D).mpr ⟨ω, hmem, hφ⟩⟩

end

end PC007071Construction

/-- The existence question in at least one allowed dimension. -/
theorem exists_model_without_exclusive_events :
    ∃ d : ℕ, 3 ≤ d ∧
      ∃ (Λ : Type) (s : MeasurableSpace Λ), Nonempty (@OntologicalModel d Λ s) :=
  ⟨3, le_refl 3, PC007071Construction.Ontic, ⊤, ⟨PC007071Construction.model⟩⟩
