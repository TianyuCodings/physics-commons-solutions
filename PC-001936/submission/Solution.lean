import Mathlib

namespace PC001936

open MeasureTheory
open scoped BigOperators

noncomputable section

abbrev Coordinates := Fin 3 → ℝ
abbrev Mode := Fin 3 → ℤ
abbrev Amplitude := Fin 3 → ℂ
abbrev FourierField := Mode →₀ Amplitude

/-- Fractional coordinates in a direct primitive cell. -/
def unitCell : Set Coordinates := Set.Icc 0 1

/-- A primitive reciprocal cell in fractional coordinates. Opposite faces represent
the same quasimomenta. -/
def reciprocalCell : Set Coordinates :=
  Set.Icc (fun _ => -(1 / 2 : ℝ)) (fun _ => (1 / 2 : ℝ))

/-- Cartesian wavevector for the body-centred cubic lattice with conventional side one,
in units omitting the factor `2π`. -/
def wavevector (k : Coordinates) (m : Mode) : Amplitude :=
  let q : Coordinates := fun i => k i + (m i : ℝ)
  ![(q 1 + q 2 : ℝ), (q 0 + q 2 : ℝ), (q 0 + q 1 : ℝ)]

def modeDivergence (k : Coordinates) (m : Mode) : FourierField →ₗ[ℂ] ℂ :=
  (∑ i : Fin 3, wavevector k m i • LinearMap.proj i).comp (Finsupp.lapply m)

def transverse (k : Coordinates) : Submodule ℂ FourierField :=
  ⨅ m, LinearMap.ker (modeDivergence k m)

def planeWave (m : Mode) (x : Coordinates) : ℂ :=
  Complex.exp (2 * (Real.pi : ℂ) * Complex.I * ∑ i, (m i : ℂ) * (x i : ℂ))

/-- Periodic envelope of the Bloch curl in units of `2π i`. -/
def blochCurl (k : Coordinates) (h : FourierField) (x : Coordinates) : Amplitude :=
  h.sum fun m a => planeWave m x • crossProduct (wavevector k m) a

def normSquared (a : Amplitude) : ℝ := ∑ i, Complex.normSq (a i)

def rayleigh (ε : Coordinates → ℝ) (k : Coordinates) (h : FourierField) : ℝ :=
  (∫ x in unitCell, (ε x)⁻¹ * normSquared (blochCurl k h x)) /
    h.sum (fun _ a => normSquared a)

/-- The `j`-th transverse min–max value, using all finite Fourier sums as a form core. -/
def minMax (ε : Coordinates → ℝ) (k : Coordinates) (j : ℕ) : ℝ :=
  sInf {a | ∃ S : Submodule ℂ FourierField,
    S ≤ transverse k ∧ Module.Finite ℂ S ∧ Module.finrank ℂ S = j ∧
      a = sSup (rayleigh ε k '' {h | h ∈ S ∧ h ≠ 0})}

/-- One-based Bloch frequencies. At Γ the zero-wavevector constant fields give three
zero modes in the form. Shifting the index by one counts two zero branches there. -/
def bandFrequency (ε : Coordinates → ℝ) (j : ℕ) (k : Coordinates) : ℝ :=
  Real.sqrt (minMax ε k (if k = 0 then j + 1 else j))

def PermittivityWithin (ε : Coordinates → ℝ) (c : ℝ) : Prop :=
  1 ≤ c ∧ AEMeasurable ε (volume.restrict unitCell) ∧
    ∀ᵐ x ∂volume.restrict unitCell, 1 ≤ ε x ∧ ε x ≤ c

def HasCompleteGap (ε : Coordinates → ℝ) : Prop :=
  ∃ lower upper : ℝ, 0 < lower ∧ lower < upper ∧
    (3 / 1000 : ℝ) ≤ 2 * (upper - lower) / (upper + lower) ∧
      ∀ k ∈ reciprocalCell,
        bandFrequency ε 136 k ≤ lower ∧ upper ≤ bandFrequency ε 137 k

/-- The exact index-contrast comparison bound for a 0.3% gap in Eq. (S6). -/
def emptyLatticeBound : ℝ :=
  (2003 / 1997 : ℝ) *
    (sSup (bandFrequency (fun _ => 1) 136 '' reciprocalCell) /
      sInf (bandFrequency (fun _ => 1) 137 '' reciprocalCell))

end

end PC001936

namespace PC001936Proof

open PC001936 MeasureTheory
open scoped BigOperators

/-! ### Section 1: Measure, plane-wave orthogonality, Fourier coefficients, Bessel & Kantorovich -/

lemma unitCell_eq_pi :
    unitCell = Set.univ.pi (fun _ : Fin 3 => Set.Icc (0 : ℝ) 1) := by
  ext x
  simp [unitCell, Set.mem_Icc, Pi.le_def]

lemma volume_unitCell : volume unitCell = 1 := by
  rw [unitCell_eq_pi, show (volume : Measure Coordinates) = Measure.pi (fun _ : Fin 3 => volume) from rfl]
  rw [Measure.pi_pi]
  simp [Real.volume_Icc]

lemma volume_restrict_unitCell_eq_pi :
    (volume.restrict unitCell : Measure Coordinates) =
      Measure.pi (fun _ : Fin 3 => (volume : Measure ℝ).restrict (Set.Icc (0 : ℝ) 1)) := by
  rw [unitCell_eq_pi, show (volume : Measure Coordinates) = Measure.pi (fun _ : Fin 3 => volume) from rfl]
  exact Measure.restrict_pi_pi _ _

instance isProbabilityMeasure_unitCell : IsProbabilityMeasure (volume.restrict unitCell) := by
  constructor
  rw [Measure.restrict_apply_univ, volume_unitCell]

lemma integral_const_unitCell (a : ℝ) : ∫ _ in unitCell, a = a := by
  simp

lemma planeWave_zero (x : Coordinates) : planeWave 0 x = 1 := by
  simp [planeWave]

lemma planeWave_add (m n : Mode) (x : Coordinates) :
    planeWave (m + n) x = planeWave m x * planeWave n x := by
  simp only [planeWave, Pi.add_apply, Int.cast_add, add_mul, Finset.sum_add_distrib,
    mul_add, Complex.exp_add]

lemma planeWave_neg (m : Mode) (x : Coordinates) :
    planeWave (-m) x = star (planeWave m x) := by
  simp only [planeWave, Pi.neg_apply, Int.cast_neg, neg_mul, Finset.sum_neg_distrib,
    mul_neg, Complex.star_def, ← Complex.exp_conj]
  congr 1
  simp only [map_mul, map_sum, Complex.conj_ofReal, Complex.conj_I, map_ofNat,
    map_intCast]
  ring

lemma planeWave_sub (m n : Mode) (x : Coordinates) :
    planeWave (m - n) x = planeWave m x * star (planeWave n x) := by
  rw [sub_eq_add_neg, planeWave_add, planeWave_neg]

lemma star_planeWave_mul_planeWave (m n : Mode) (x : Coordinates) :
    star (planeWave m x) * planeWave n x = planeWave (n - m) x := by
  rw [planeWave_sub, mul_comm]

lemma normSq_planeWave (m : Mode) (x : Coordinates) :
    Complex.normSq (planeWave m x) = 1 := by
  have h1 : Complex.normSq (planeWave m x) = (star (planeWave m x) * planeWave m x).re := by
    rw [Complex.star_def, mul_comm, Complex.mul_conj]
    simp
  rw [h1, star_planeWave_mul_planeWave, sub_self, planeWave_zero]
  simp

lemma norm_planeWave (m : Mode) (x : Coordinates) : ‖planeWave m x‖ = 1 := by
  have h : ‖planeWave m x‖ ^ 2 = 1 := by
    rw [← Complex.normSq_eq_norm_sq, normSq_planeWave]
  nlinarith [norm_nonneg (planeWave m x)]

lemma continuous_planeWave (m : Mode) : Continuous (planeWave m) := by
  unfold planeWave
  fun_prop

lemma integral_exp_1d (n : ℤ) :
    ∫ t in Set.Icc (0 : ℝ) 1, Complex.exp (2 * (Real.pi : ℂ) * Complex.I * (n : ℂ) * (t : ℂ)) =
      if n = 0 then 1 else 0 := by
  rw [integral_Icc_eq_integral_Ioc, ← intervalIntegral.integral_of_le (by norm_num : (0 : ℝ) ≤ 1)]
  by_cases hn : n = 0
  · subst hn
    simp
  · simp only [hn, ↓reduceIte]
    set c : ℂ := 2 * (Real.pi : ℂ) * Complex.I * (n : ℂ)
    have hc : c ≠ 0 := by
      simp only [c, ne_eq, mul_eq_zero, OfNat.ofNat_ne_zero, Complex.ofReal_eq_zero,
        Real.pi_ne_zero, Complex.I_ne_zero, Int.cast_eq_zero, hn, or_self, not_false_eq_true]
    have hderiv : ∀ t ∈ Set.uIcc (0 : ℝ) 1,
        HasDerivAt (fun s : ℝ => Complex.exp (c * (s : ℂ)) / c) (Complex.exp (c * (t : ℂ))) t := by
      intro t _
      have h1 : HasDerivAt (fun s : ℝ => c * (s : ℂ)) c t := by
        simpa using (Complex.ofRealCLM.hasDerivAt (x := t)).const_mul c
      have h2 := h1.cexp.div_const c
      simpa [mul_div_cancel_right₀ _ hc] using h2
    have hint : IntervalIntegrable (fun t : ℝ => Complex.exp (c * (t : ℂ))) volume 0 1 := by
      exact (Continuous.intervalIntegrable (by fun_prop) 0 1)
    rw [intervalIntegral.integral_eq_sub_of_hasDerivAt hderiv hint]
    have hexp1 : Complex.exp c = 1 := by
      simp only [c]
      have h2 : (2 : ℂ) * Real.pi * Complex.I * n = (n : ℂ) * (2 * Real.pi * Complex.I) := by ring
      rw [h2, Complex.exp_int_mul_two_pi_mul_I]
    simp [hexp1]

lemma integral_planeWave (m : Mode) :
    ∫ x in unitCell, planeWave m x = if m = 0 then 1 else 0 := by
  have hprod : ∀ x : Coordinates,
      planeWave m x = ∏ i : Fin 3,
        Complex.exp (2 * (Real.pi : ℂ) * Complex.I * (m i : ℂ) * (x i : ℂ)) := by
    intro x
    simp only [planeWave, Finset.mul_sum, Complex.exp_sum]
    congr 1
    ext i
    ring_nf
  simp_rw [hprod]
  rw [volume_restrict_unitCell_eq_pi]
  rw [integral_fintype_prod_eq_prod
    (f := fun (i : Fin 3) (t : ℝ) => Complex.exp (2 * (Real.pi : ℂ) * Complex.I * (m i : ℂ) * (t : ℂ)))
    (μ := fun _ : Fin 3 => (volume : Measure ℝ).restrict (Set.Icc (0 : ℝ) 1))]
  simp_rw [integral_exp_1d]
  by_cases hm : m = 0
  · subst hm
    simp
  · simp only [hm, ↓reduceIte]
    have hex : ∃ i : Fin 3, m i ≠ 0 := by
      by_contra hall
      push Not at hall
      exact hm (funext hall)
    rcases hex with ⟨i, hi⟩
    exact Finset.prod_eq_zero (Finset.mem_univ i) (by simp [hi])

lemma integral_planeWave_mul_conj (m n : Mode) :
    ∫ x in unitCell, star (planeWave m x) * planeWave n x = if m = n then 1 else 0 := by
  simp_rw [star_planeWave_mul_planeWave]
  rw [integral_planeWave]
  by_cases h : m = n
  · subst h; simp
  · have hnm : n - m ≠ 0 := sub_ne_zero.mpr (Ne.symm h)
    simp [h, hnm]

/-- Fourier coefficient `f̂(d) = ∫_{unitCell} f(x) e^{-2π i d · x} dx`. -/
noncomputable def fourierCoeff (f : Coordinates → ℝ) (d : Mode) : ℂ :=
  ∫ x in unitCell, (f x : ℂ) * planeWave (-d) x

lemma fourierCoeff_zero (f : Coordinates → ℝ) :
    fourierCoeff f 0 = ((∫ x in unitCell, f x : ℝ) : ℂ) := by
  simp only [fourierCoeff, neg_zero, planeWave_zero, mul_one]
  exact integral_ofReal

lemma fourierCoeff_neg (f : Coordinates → ℝ) (d : Mode) :
    fourierCoeff f (-d) = star (fourierCoeff f d) := by
  simp only [fourierCoeff, neg_neg, Complex.star_def]
  rw [← integral_conj]
  congr 1
  ext x
  simp [planeWave_neg, Complex.conj_ofReal]

lemma normSq_fourierCoeff_neg (f : Coordinates → ℝ) (d : Mode) :
    Complex.normSq (fourierCoeff f (-d)) = Complex.normSq (fourierCoeff f d) := by
  rw [fourierCoeff_neg, Complex.star_def, Complex.normSq_conj]

lemma integrable_of_bounded_unitCell {f : Coordinates → ℝ} {a b : ℝ}
    (hmeas : AEMeasurable f (volume.restrict unitCell))
    (hbdd : ∀ᵐ x ∂volume.restrict unitCell, a ≤ f x ∧ f x ≤ b) :
    Integrable f (volume.restrict unitCell) := by
  refine Integrable.of_bound hmeas.aestronglyMeasurable (max |a| |b|) ?_
  filter_upwards [hbdd] with x ⟨hax, hxb⟩
  rw [Real.norm_eq_abs, abs_le]
  constructor
  · have : -max |a| |b| ≤ -|a| := neg_le_neg (le_max_left _ _)
    linarith [neg_abs_le a]
  · exact le_trans hxb (le_trans (le_abs_self b) (le_max_right _ _))

lemma integrable_sq_of_bounded_unitCell {f : Coordinates → ℝ} {a b : ℝ}
    (hmeas : AEMeasurable f (volume.restrict unitCell))
    (hbdd : ∀ᵐ x ∂volume.restrict unitCell, a ≤ f x ∧ f x ≤ b) :
    Integrable (fun x => (f x) ^ 2) (volume.restrict unitCell) := by
  refine integrable_of_bounded_unitCell (hmeas.pow_const 2) (a := 0) (b := (max |a| |b|) ^ 2) ?_
  filter_upwards [hbdd] with x ⟨hax, hxb⟩
  refine ⟨sq_nonneg _, ?_⟩
  have h1 : |f x| ≤ max |a| |b| := by
    rw [abs_le]
    exact ⟨by linarith [neg_abs_le a, le_max_left |a| |b|],
           le_trans hxb (le_trans (le_abs_self b) (le_max_right _ _))⟩
  calc (f x) ^ 2 = |f x| ^ 2 := (sq_abs _).symm
    _ ≤ (max |a| |b|) ^ 2 := sq_le_sq' (by linarith [abs_nonneg (f x)]) h1

lemma integrable_ofReal_mul_planeWave {f : Coordinates → ℝ} {a b : ℝ}
    (hmeas : AEMeasurable f (volume.restrict unitCell))
    (hbdd : ∀ᵐ x ∂volume.restrict unitCell, a ≤ f x ∧ f x ≤ b) (m : Mode) :
    Integrable (fun x => (f x : ℂ) * planeWave m x) (volume.restrict unitCell) := by
  have h1 : AEStronglyMeasurable (fun x => (f x : ℂ) * planeWave m x) (volume.restrict unitCell) :=
    (Complex.continuous_ofReal.measurable.comp_aemeasurable hmeas).aestronglyMeasurable.mul
      (continuous_planeWave m).aestronglyMeasurable
  refine Integrable.of_bound h1 (max |a| |b|) ?_
  filter_upwards [hbdd] with x ⟨hax, hxb⟩
  rw [norm_mul, norm_planeWave, mul_one, Complex.norm_real, Real.norm_eq_abs, abs_le]
  exact ⟨by linarith [neg_abs_le a, le_max_left |a| |b|],
         le_trans hxb (le_trans (le_abs_self b) (le_max_right _ _))⟩

lemma fourierCoeff_sub_const {f : Coordinates → ℝ} {a b : ℝ}
    (hmeas : AEMeasurable f (volume.restrict unitCell))
    (hbdd : ∀ᵐ x ∂volume.restrict unitCell, a ≤ f x ∧ f x ≤ b)
    (c : ℝ) {d : Mode} (hd : d ≠ 0) :
    fourierCoeff (fun x => f x - c) d = fourierCoeff f d := by
  simp only [fourierCoeff, Complex.ofReal_sub, sub_mul]
  have hint1 := integrable_ofReal_mul_planeWave hmeas hbdd (-d)
  have hint2 : Integrable (fun x => (c : ℂ) * planeWave (-d) x) (volume.restrict unitCell) :=
    ((continuous_const.mul (continuous_planeWave (-d))).continuousOn.integrableOn_compact
      (by rw [unitCell_eq_pi]; exact isCompact_univ_pi (fun _ => isCompact_Icc)))
  rw [integral_sub hint1 hint2, integral_const_mul, integral_planeWave]
  have hnd : -d ≠ 0 := neg_ne_zero.mpr hd
  simp [hnd]

/-- Finite Bessel's inequality on `unitCell`: for any bounded measurable real function `f`
with mean `f₀ = ∫_{unitCell} f` and any finite set `D` of nonzero modes,
`∑_{d ∈ D} |f̂(d)|² ≤ ∫_{unitCell} (f - f₀)²`. -/
lemma bessel_variance {f : Coordinates → ℝ} {a b : ℝ}
    (hmeas : AEMeasurable f (volume.restrict unitCell))
    (hbdd : ∀ᵐ x ∂volume.restrict unitCell, a ≤ f x ∧ f x ≤ b)
    (D : Finset Mode) (h0 : (0 : Mode) ∉ D) :
    ∑ d ∈ D, Complex.normSq (fourierCoeff f d) ≤
      ∫ x in unitCell, (f x - ∫ y in unitCell, f y) ^ 2 := by
  set f0 : ℝ := ∫ y in unitCell, f y
  set g : Coordinates → ℝ := fun x => f x - f0
  have hg_meas : AEMeasurable g (volume.restrict unitCell) := hmeas.sub_const f0
  have hg_bdd : ∀ᵐ x ∂volume.restrict unitCell, a - f0 ≤ g x ∧ g x ≤ b - f0 := by
    filter_upwards [hbdd] with x ⟨hax, hxb⟩
    exact ⟨by linarith, by linarith⟩
  have hg_sq_int : Integrable (fun x => (g x) ^ 2) (volume.restrict unitCell) :=
    integrable_sq_of_bounded_unitCell hg_meas hg_bdd
  set p : Coordinates → ℂ := fun x => ∑ d ∈ D, fourierCoeff f d * planeWave d x
  have huc_compact : IsCompact unitCell := by
    rw [unitCell_eq_pi]
    exact isCompact_univ_pi (fun _ => isCompact_Icc)
  have h1 : ∀ x : Coordinates,
      0 ≤ Complex.normSq ((g x : ℂ) - p x) := fun x => Complex.normSq_nonneg _
  have hexp : ∀ x : Coordinates,
      Complex.normSq ((g x : ℂ) - p x) =
        (g x) ^ 2 - 2 * ∑ d ∈ D, (fourierCoeff f d * ((g x : ℂ) * planeWave d x)).re +
          ∑ d ∈ D, ∑ e ∈ D,
            (star (fourierCoeff f d) * fourierCoeff f e * (star (planeWave d x) * planeWave e x)).re := by
    intro x
    have hns : ∀ z : ℂ, Complex.normSq z = (star z * z).re := fun z => by
      rw [Complex.star_def, mul_comm, Complex.mul_conj]; simp
    rw [hns]
    have halg : star ((g x : ℂ) - p x) * ((g x : ℂ) - p x) =
        (((g x) ^ 2 : ℝ) : ℂ) - ((g x : ℂ) * p x + star ((g x : ℂ) * p x)) + star (p x) * p x := by
      simp only [map_sub, map_mul, Complex.star_def, Complex.conj_ofReal, Complex.ofReal_pow]
      ring
    rw [halg, Complex.add_re, Complex.sub_re, Complex.ofReal_re]
    have hcross : ((g x : ℂ) * p x + star ((g x : ℂ) * p x)).re =
        2 * ∑ d ∈ D, (fourierCoeff f d * ((g x : ℂ) * planeWave d x)).re := by
      rw [Complex.add_re, Complex.star_def, Complex.conj_re]
      have hmul : (g x : ℂ) * p x = ∑ d ∈ D, fourierCoeff f d * ((g x : ℂ) * planeWave d x) := by
        simp only [p, Finset.mul_sum]
        refine Finset.sum_congr rfl fun d _ => by ring
      rw [hmul, Complex.re_sum]
      ring
    have hpp : (star (p x) * p x).re =
        ∑ d ∈ D, ∑ e ∈ D,
          (star (fourierCoeff f d) * fourierCoeff f e * (star (planeWave d x) * planeWave e x)).re := by
      have hprod : star (p x) * p x =
          ∑ d ∈ D, ∑ e ∈ D,
            star (fourierCoeff f d) * fourierCoeff f e * (star (planeWave d x) * planeWave e x) := by
        simp only [p, star_sum, star_mul', Finset.sum_mul, Finset.mul_sum]
        rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun d _ => Finset.sum_congr rfl fun e _ => by ring
      rw [hprod, Complex.re_sum]
      refine Finset.sum_congr rfl fun d _ => Complex.re_sum _ _
    rw [hcross, hpp]
  have hint_cross : ∀ d ∈ D,
      Integrable (fun x => (fourierCoeff f d * ((g x : ℂ) * planeWave d x)).re)
        (volume.restrict unitCell) := by
    intro d _
    have hc := (integrable_ofReal_mul_planeWave hg_meas hg_bdd d).const_mul (fourierCoeff f d)
    exact Complex.reCLM.integrable_comp hc
  have hint_pp : ∀ d ∈ D, ∀ e ∈ D,
      Integrable (fun x =>
        (star (fourierCoeff f d) * fourierCoeff f e * (star (planeWave d x) * planeWave e x)).re)
        (volume.restrict unitCell) := by
    intro d _ e _
    have hcont : Continuous (fun x =>
        (star (fourierCoeff f d) * fourierCoeff f e * (star (planeWave d x) * planeWave e x)).re) := by
      have h1 : Continuous (fun x => star (planeWave d x)) :=
        continuous_star.comp (continuous_planeWave d)
      exact Complex.continuous_re.comp (continuous_const.mul (h1.mul (continuous_planeWave e)))
    exact hcont.continuousOn.integrableOn_compact huc_compact
  have hint_sum_cross :
      Integrable (fun x => 2 * ∑ d ∈ D, (fourierCoeff f d * ((g x : ℂ) * planeWave d x)).re)
        (volume.restrict unitCell) :=
    (integrable_finsetSum D hint_cross).const_mul 2
  have hint_sum_pp :
      Integrable (fun x => ∑ d ∈ D, ∑ e ∈ D,
        (star (fourierCoeff f d) * fourierCoeff f e * (star (planeWave d x) * planeWave e x)).re)
        (volume.restrict unitCell) :=
    integrable_finsetSum D fun d hd => integrable_finsetSum D fun e he => hint_pp d hd e he
  have hnonneg : 0 ≤ ∫ x in unitCell, Complex.normSq ((g x : ℂ) - p x) :=
    integral_nonneg h1
  simp_rw [hexp] at hnonneg
  have hint_sub : Integrable (fun x => (g x) ^ 2 - 2 * ∑ d ∈ D, (fourierCoeff f d * ((g x : ℂ) * planeWave d x)).re)
      (volume.restrict unitCell) := hg_sq_int.sub hint_sum_cross
  have hsplit :
      ∫ x in unitCell,
        ((g x) ^ 2 - 2 * ∑ d ∈ D, (fourierCoeff f d * ((g x : ℂ) * planeWave d x)).re +
          ∑ d ∈ D, ∑ e ∈ D,
            (star (fourierCoeff f d) * fourierCoeff f e * (star (planeWave d x) * planeWave e x)).re) =
      (∫ x in unitCell, (g x) ^ 2) -
        2 * (∑ d ∈ D, ∫ x in unitCell, (fourierCoeff f d * ((g x : ℂ) * planeWave d x)).re) +
        ∑ d ∈ D, ∫ x in unitCell, ∑ e ∈ D,
          (star (fourierCoeff f d) * fourierCoeff f e * (star (planeWave d x) * planeWave e x)).re := by
    rw [integral_add hint_sub hint_sum_pp,
        integral_sub hg_sq_int hint_sum_cross,
        integral_const_mul,
        integral_finsetSum D hint_cross,
        integral_finsetSum D (fun d hd => integrable_finsetSum D (fun e he => hint_pp d hd e he))]
  rw [hsplit] at hnonneg
  have hcross_val : ∀ d ∈ D,
      ∫ x in unitCell, (fourierCoeff f d * ((g x : ℂ) * planeWave d x)).re =
        Complex.normSq (fourierCoeff f d) := by
    intro d hd
    have hc := (integrable_ofReal_mul_planeWave hg_meas hg_bdd d).const_mul (fourierCoeff f d)
    have hre : ∫ x in unitCell, (fourierCoeff f d * ((g x : ℂ) * planeWave d x)).re =
        (∫ x in unitCell, fourierCoeff f d * ((g x : ℂ) * planeWave d x)).re :=
      Complex.reCLM.integral_comp_comm hc
    rw [hre, integral_const_mul]
    have hd0 : d ≠ 0 := fun h => h0 (h ▸ hd)
    have hneg : ∫ x in unitCell, (g x : ℂ) * planeWave d x = star (fourierCoeff f d) := by
      have h1 := fourierCoeff_sub_const hmeas hbdd f0 (neg_ne_zero.mpr hd0)
      rw [← fourierCoeff_neg]
      simpa [fourierCoeff, g] using h1
    rw [hneg, Complex.star_def, Complex.mul_conj]
    simp
  have hpp_val : ∀ d ∈ D,
      ∫ x in unitCell, ∑ e ∈ D,
        (star (fourierCoeff f d) * fourierCoeff f e * (star (planeWave d x) * planeWave e x)).re =
        Complex.normSq (fourierCoeff f d) := by
    intro d hd
    rw [integral_finsetSum D (fun e he => hint_pp d hd e he)]
    have heach : ∀ e ∈ D,
        ∫ x in unitCell,
          (star (fourierCoeff f d) * fourierCoeff f e * (star (planeWave d x) * planeWave e x)).re =
          if d = e then Complex.normSq (fourierCoeff f d) else 0 := by
      intro e _
      have hcont : Continuous (fun x =>
          star (fourierCoeff f d) * fourierCoeff f e * (star (planeWave d x) * planeWave e x)) := by
        have h1 : Continuous (fun x => star (planeWave d x)) :=
          continuous_star.comp (continuous_planeWave d)
        exact continuous_const.mul (h1.mul (continuous_planeWave e))
      have hint_c : Integrable (fun x =>
          star (fourierCoeff f d) * fourierCoeff f e * (star (planeWave d x) * planeWave e x))
          (volume.restrict unitCell) := hcont.continuousOn.integrableOn_compact huc_compact
      have hre : ∫ x in unitCell,
          (star (fourierCoeff f d) * fourierCoeff f e * (star (planeWave d x) * planeWave e x)).re =
          (∫ x in unitCell,
            star (fourierCoeff f d) * fourierCoeff f e * (star (planeWave d x) * planeWave e x)).re :=
        Complex.reCLM.integral_comp_comm hint_c
      rw [hre, integral_const_mul, integral_planeWave_mul_conj]
      split_ifs with hde
      · subst hde
        rw [mul_one, Complex.star_def, mul_comm, Complex.mul_conj]
        simp
      · simp
    rw [Finset.sum_congr rfl heach]
    simp [hd]
  rw [Finset.sum_congr rfl hcross_val, Finset.sum_congr rfl hpp_val] at hnonneg
  linarith

/-- Bhatia-Davis variance bound: if `a ≤ f x ≤ b` a.e. on `unitCell`, then
`∫ (f - f₀)² ≤ (b - f₀)(f₀ - a) ≤ (b - a)² / 4`. -/
lemma variance_le_bhatia_davis {f : Coordinates → ℝ} {a b : ℝ}
    (hmeas : AEMeasurable f (volume.restrict unitCell))
    (hbdd : ∀ᵐ x ∂volume.restrict unitCell, a ≤ f x ∧ f x ≤ b) :
    ∫ x in unitCell, (f x - ∫ y in unitCell, f y) ^ 2 ≤
      (b - ∫ y in unitCell, f y) * ((∫ y in unitCell, f y) - a) := by
  set f0 : ℝ := ∫ y in unitCell, f y
  have hint_f := integrable_of_bounded_unitCell hmeas hbdd
  have hint_f2 := integrable_sq_of_bounded_unitCell hmeas hbdd
  have hint_c : ∀ c : ℝ, Integrable (fun _ : Coordinates => c) (volume.restrict unitCell) :=
    fun c => integrable_const c
  have h1 : 0 ≤ ∫ x in unitCell, (b - f x) * (f x - a) := by
    refine integral_nonneg_of_ae ?_
    filter_upwards [hbdd] with x ⟨hax, hxb⟩
    change 0 ≤ (b - f x) * (f x - a)
    nlinarith
  have hrew : ∀ x, (b - f x) * (f x - a) =
      (b - f0) * (f0 - a) + (a + b - 2 * f0) * (f x - f0) - (f x - f0) ^ 2 := by
    intro x; ring
  have hint_diff : Integrable (fun x => f x - f0) (volume.restrict unitCell) :=
    hint_f.sub (hint_c f0)
  have hint_sq : Integrable (fun x => (f x - f0) ^ 2) (volume.restrict unitCell) := by
    have : ∀ x, (f x - f0) ^ 2 = (f x) ^ 2 - 2 * f0 * f x + f0 ^ 2 := fun x => by ring
    simp_rw [this]
    exact (hint_f2.sub (hint_f.const_mul (2 * f0))).add (hint_c (f0 ^ 2))
  simp_rw [hrew] at h1
  have hint_lhs : Integrable (fun x => (b - f0) * (f0 - a) + (a + b - 2 * f0) * (f x - f0))
      (volume.restrict unitCell) := (hint_c _).add (hint_diff.const_mul _)
  have hsplit :
      ∫ x in unitCell, ((b - f0) * (f0 - a) + (a + b - 2 * f0) * (f x - f0) - (f x - f0) ^ 2) =
        (b - f0) * (f0 - a) - ∫ x in unitCell, (f x - f0) ^ 2 := by
    rw [integral_sub hint_lhs hint_sq,
        integral_add (hint_c _) (hint_diff.const_mul _),
        integral_const_unitCell, integral_const_mul,
        integral_sub hint_f (hint_c f0), integral_const_unitCell, sub_self, mul_zero, add_zero]
  rw [hsplit] at h1
  linarith

lemma variance_le_quarter_sq {f : Coordinates → ℝ} {a b : ℝ}
    (hmeas : AEMeasurable f (volume.restrict unitCell))
    (hbdd : ∀ᵐ x ∂volume.restrict unitCell, a ≤ f x ∧ f x ≤ b) :
    ∫ x in unitCell, (f x - ∫ y in unitCell, f y) ^ 2 ≤ (b - a) ^ 2 / 4 := by
  have h := variance_le_bhatia_davis hmeas hbdd
  set f0 := ∫ y in unitCell, f y
  nlinarith [sq_nonneg ((b - f0) - (f0 - a))]

lemma mean_bounds_unitCell {f : Coordinates → ℝ} {a b : ℝ}
    (hmeas : AEMeasurable f (volume.restrict unitCell))
    (hbdd : ∀ᵐ x ∂volume.restrict unitCell, a ≤ f x ∧ f x ≤ b) :
    a ≤ (∫ x in unitCell, f x) ∧ (∫ x in unitCell, f x) ≤ b := by
  have hint_f := integrable_of_bounded_unitCell hmeas hbdd
  constructor
  · calc a = ∫ _ in unitCell, a := (integral_const_unitCell a).symm
      _ ≤ ∫ x in unitCell, f x := integral_mono_ae (integrable_const a) hint_f
          (hbdd.mono fun _ h => h.1)
  · calc ∫ x in unitCell, f x ≤ ∫ _ in unitCell, b := integral_mono_ae hint_f (integrable_const b)
          (hbdd.mono fun _ h => h.2)
      _ = b := integral_const_unitCell b

/-- Kantorovich & variance summary for `PermittivityWithin ε (9/8)`. -/
lemma permittivity_nine_eighths_stats {ε : Coordinates → ℝ}
    (hε : PermittivityWithin ε (9 / 8)) :
    let w : Coordinates → ℝ := fun x => (ε x)⁻¹
    let ε0 : ℝ := ∫ x in unitCell, ε x
    let w0 : ℝ := ∫ x in unitCell, w x
    AEMeasurable w (volume.restrict unitCell) ∧
    (∀ᵐ x ∂volume.restrict unitCell, (8 / 9 : ℝ) ≤ w x ∧ w x ≤ 1) ∧
    (1 ≤ ε0 ∧ ε0 ≤ 9 / 8) ∧
    ((8 / 9 : ℝ) ≤ w0 ∧ w0 ≤ 1) ∧
    w0 * ε0 ≤ 289 / 288 ∧
    (∫ x in unitCell, (ε x - ε0) ^ 2) ≤ 1 / 256 ∧
    (∫ x in unitCell, (w x - w0) ^ 2) ≤ 1 / 324 := by
  rcases hε with ⟨_, hmeas, hbdd⟩
  have hw_meas : AEMeasurable (fun x => (ε x)⁻¹) (volume.restrict unitCell) := hmeas.inv
  have hw_bdd : ∀ᵐ x ∂volume.restrict unitCell, (8 / 9 : ℝ) ≤ (ε x)⁻¹ ∧ (ε x)⁻¹ ≤ 1 := by
    filter_upwards [hbdd] with x ⟨h1, h2⟩
    have hpos : 0 < ε x := by linarith
    constructor
    · rw [div_le_iff₀ (by norm_num : (0 : ℝ) < 9), inv_eq_one_div, one_div_mul_eq_div,
          le_div_iff₀ hpos]
      linarith
    · rw [inv_le_one_iff₀]; right; exact h1
  have hε0 := mean_bounds_unitCell hmeas hbdd
  have hw0 := mean_bounds_unitCell hw_meas hw_bdd
  have hhint_ε := integrable_of_bounded_unitCell hmeas hbdd
  have hhint_w := integrable_of_bounded_unitCell hw_meas hw_bdd
  have hlin : (∫ x in unitCell, ε x) + (9 / 8 : ℝ) * (∫ x in unitCell, (ε x)⁻¹) ≤ 17 / 8 := by
    have h0 : 0 ≤ ∫ x in unitCell, ((17 / 8 : ℝ) - ε x - (9 / 8 : ℝ) * (ε x)⁻¹) := by
      refine integral_nonneg_of_ae ?_
      filter_upwards [hbdd] with x ⟨h1, h2⟩
      change 0 ≤ (17 / 8 : ℝ) - ε x - (9 / 8 : ℝ) * (ε x)⁻¹
      have hpos : 0 < ε x := by linarith
      have hmul : 0 ≤ (9 / 8 - ε x) * (ε x - 1) := by nlinarith
      have hdiv : 0 ≤ ((9 / 8 - ε x) * (ε x - 1)) / ε x := div_nonneg hmul hpos.le
      have heq : ((9 / 8 - ε x) * (ε x - 1)) / ε x = (17 / 8 : ℝ) - ε x - (9 / 8 : ℝ) * (ε x)⁻¹ := by
        field_simp; ring
      linarith
    have hint1 : Integrable (fun x => (17 / 8 : ℝ) - ε x) (volume.restrict unitCell) :=
      (integrable_const _).sub hhint_ε
    rw [integral_sub hint1 (hhint_w.const_mul _), integral_sub (integrable_const _) hhint_ε,
        integral_const_unitCell, integral_const_mul] at h0
    linarith
  have hkant : (∫ x in unitCell, (ε x)⁻¹) * (∫ x in unitCell, ε x) ≤ 289 / 288 := by
    nlinarith [sq_nonneg ((∫ x in unitCell, ε x) - (9 / 8 : ℝ) * (∫ x in unitCell, (ε x)⁻¹))]
  have hvar_ε : ∫ x in unitCell, (ε x - ∫ y in unitCell, ε y) ^ 2 ≤ 1 / 256 := by
    have h := variance_le_quarter_sq hmeas hbdd
    linarith
  have hvar_w : ∫ x in unitCell, ((ε x)⁻¹ - ∫ y in unitCell, (ε y)⁻¹) ^ 2 ≤ 1 / 324 := by
    have h := variance_le_quarter_sq hw_meas hw_bdd
    linarith
  exact ⟨hw_meas, hw_bdd, hε0, hw0, hkant, hvar_ε, hvar_w⟩

/-! ### Section 2: Vector algebra, transverse basis, polarization trace, Fourier forms & `minMax` -/

def qVec (k : Coordinates) (m : Mode) : Fin 3 → ℝ :=
  let q : Coordinates := fun i => k i + (m i : ℝ)
  ![q 1 + q 2, q 0 + q 2, q 0 + q 1]

def dotR (u v : Fin 3 → ℝ) : ℝ := ∑ i : Fin 3, u i * v i
def normSqR (u : Fin 3 → ℝ) : ℝ := ∑ i : Fin 3, (u i) ^ 2
def qNormSq (k : Coordinates) (m : Mode) : ℝ := normSqR (qVec k m)
def innerC (a b : Amplitude) : ℂ := ∑ i : Fin 3, star (a i) * b i
def ofRealVec (u : Fin 3 → ℝ) : Amplitude := fun i => (u i : ℂ)

lemma wavevector_eq_ofRealVec (k : Coordinates) (m : Mode) :
    wavevector k m = ofRealVec (qVec k m) := by
  ext i
  fin_cases i <;> simp [wavevector, qVec, ofRealVec]

lemma normSquared_eq_innerC (a : Amplitude) :
    normSquared a = (innerC a a).re := by
  simp only [normSquared, innerC, Complex.re_sum]
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [Complex.star_def, mul_comm, Complex.mul_conj]
  simp

lemma normSquared_nonneg (a : Amplitude) : 0 ≤ normSquared a :=
  Finset.sum_nonneg fun _ _ => Complex.normSq_nonneg _

lemma normSquared_eq_zero_iff (a : Amplitude) : normSquared a = 0 ↔ a = 0 := by
  constructor
  · intro h
    ext i
    have hi : Complex.normSq (a i) = 0 := by
      have hle := Finset.single_le_sum (f := fun j => Complex.normSq (a j))
        (fun j _ => Complex.normSq_nonneg _) (Finset.mem_univ i)
      unfold normSquared at h
      linarith [Complex.normSq_nonneg (a i)]
    exact Complex.normSq_eq_zero.mp hi
  · intro h; subst h; simp [normSquared]

lemma normSquared_smul (z : ℂ) (a : Amplitude) :
    normSquared (z • a) = Complex.normSq z * normSquared a := by
  simp [normSquared, Finset.mul_sum]

lemma normSqR_nonneg (u : Fin 3 → ℝ) : 0 ≤ normSqR u :=
  Finset.sum_nonneg fun _ _ => sq_nonneg _

lemma normSqR_pos_iff (u : Fin 3 → ℝ) : 0 < normSqR u ↔ u ≠ 0 := by
  constructor
  · intro h h0; subst h0; simp [normSqR] at h
  · intro h
    have hex : ∃ i : Fin 3, u i ≠ 0 := by
      by_contra hall
      push Not at hall
      exact h (funext hall)
    rcases hex with ⟨i, hi⟩
    have h1 : 0 < (u i) ^ 2 := sq_pos_of_ne_zero hi
    have h2 := Finset.single_le_sum (f := fun j : Fin 3 => (u j) ^ 2)
      (fun j _ => sq_nonneg _) (Finset.mem_univ i)
    unfold normSqR
    linarith

lemma normSquared_ofRealVec (u : Fin 3 → ℝ) :
    normSquared (ofRealVec u) = normSqR u := by
  simp [normSquared, normSqR, ofRealVec, Complex.normSq_ofReal, sq]

lemma innerC_ofRealVec (u v : Fin 3 → ℝ) :
    innerC (ofRealVec u) (ofRealVec v) = (dotR u v : ℂ) := by
  simp [innerC, dotR, ofRealVec]

lemma crossProduct_ofRealVec (u v : Fin 3 → ℝ) :
    crossProduct (ofRealVec u) (ofRealVec v) = ofRealVec (crossProduct u v) := by
  ext i
  fin_cases i <;> simp [crossProduct, ofRealVec]

/-- Lagrange identity in `ℂ³` for a real vector `r` and complex vector `a`. -/
lemma lagrange_cross_identity (r : Fin 3 → ℝ) (a : Amplitude) :
    normSquared (crossProduct (ofRealVec r) a) +
      Complex.normSq (∑ i : Fin 3, (r i : ℂ) * a i) =
    normSqR r * normSquared a := by
  simp [normSquared, normSqR, Fin.sum_univ_three, crossProduct, ofRealVec, Complex.normSq_apply]
  ring

lemma transverse_mem_iff (k : Coordinates) (h : FourierField) :
    h ∈ transverse k ↔ ∀ m, ∑ i : Fin 3, wavevector k m i * h m i = 0 := by
  simp [transverse, Submodule.mem_iInf, LinearMap.mem_ker, modeDivergence]

lemma normSquared_cross_of_transverse {k : Coordinates} {h : FourierField}
    (ht : h ∈ transverse k) (m : Mode) :
    normSquared (crossProduct (wavevector k m) (h m)) =
      qNormSq k m * normSquared (h m) := by
  have hdiv : ∑ i : Fin 3, (qVec k m i : ℂ) * h m i = 0 := by
    have := (transverse_mem_iff k h).mp ht m
    simpa [wavevector_eq_ofRealVec, ofRealVec] using this
  have hlag := lagrange_cross_identity (qVec k m) (h m)
  rw [hdiv, map_zero, add_zero] at hlag
  simpa [wavevector_eq_ofRealVec, qNormSq] using hlag

/-! Explicit real orthonormal transverse basis `{transE1 q, transE2 q}` for any nonzero `q : Fin 3 → ℝ`. -/

noncomputable def transE1 (q : Fin 3 → ℝ) : Fin 3 → ℝ :=
  let u : Fin 3 → ℝ := if q 1 = 0 ∧ q 2 = 0 then ![0, 0, q 0] else ![0, q 2, -q 1]
  (Real.sqrt (normSqR u))⁻¹ • u

noncomputable def transE2 (q : Fin 3 → ℝ) : Fin 3 → ℝ :=
  crossProduct ((Real.sqrt (normSqR q))⁻¹ • q) (transE1 q)

noncomputable def transBasis (q : Fin 3 → ℝ) : Fin 2 → (Fin 3 → ℝ) :=
  ![transE1 q, transE2 q]

noncomputable def qHat (q : Fin 3 → ℝ) : Fin 3 → ℝ :=
  (Real.sqrt (normSqR q))⁻¹ • q

lemma dotR_smul_left (c : ℝ) (u v : Fin 3 → ℝ) : dotR (c • u) v = c * dotR u v := by
  simp [dotR, Finset.mul_sum, mul_assoc]

lemma dotR_smul_right (c : ℝ) (u v : Fin 3 → ℝ) : dotR u (c • v) = c * dotR u v := by
  simp [dotR, Finset.mul_sum]; congr 1; ext i; ring

lemma normSqR_smul (c : ℝ) (u : Fin 3 → ℝ) : normSqR (c • u) = c ^ 2 * normSqR u := by
  simp [normSqR, Finset.mul_sum, mul_pow]

lemma dotR_self (u : Fin 3 → ℝ) : dotR u u = normSqR u := by
  simp [dotR, normSqR, sq]

lemma transE1_normSqR {q : Fin 3 → ℝ} (hq : q ≠ 0) : normSqR (transE1 q) = 1 := by
  unfold transE1
  split_ifs with h12
  · have hq0 : q 0 ≠ 0 := by
      intro h0
      apply hq; ext i; fin_cases i <;> simp [h0, h12.1, h12.2]
    have hpos : 0 < normSqR (![0, 0, q 0] : Fin 3 → ℝ) := by
      simp [normSqR, Fin.sum_univ_three]; exact sq_pos_of_ne_zero hq0
    rw [normSqR_smul, inv_pow, Real.sq_sqrt hpos.le, inv_mul_cancel₀ hpos.ne']
  · have hpos : 0 < normSqR (![0, q 2, -q 1] : Fin 3 → ℝ) := by
      simp [normSqR, Fin.sum_univ_three]
      by_cases h1 : q 1 = 0
      · have h2 : q 2 ≠ 0 := fun h2 => h12 ⟨h1, h2⟩
        linarith [sq_pos_of_ne_zero h2, sq_nonneg (q 1)]
      · linarith [sq_pos_of_ne_zero h1, sq_nonneg (q 2)]
    rw [normSqR_smul, inv_pow, Real.sq_sqrt hpos.le, inv_mul_cancel₀ hpos.ne']

lemma dotR_q_transE1 {q : Fin 3 → ℝ} : dotR q (transE1 q) = 0 := by
  unfold transE1
  rw [dotR_smul_right]
  split_ifs with h12
  · simp [dotR, Fin.sum_univ_three, h12.1, h12.2]
  · simp [dotR, Fin.sum_univ_three]
    right; ring

lemma qHat_normSqR {q : Fin 3 → ℝ} (hq : q ≠ 0) : normSqR (qHat q) = 1 := by
  have hpos : 0 < normSqR q := (normSqR_pos_iff q).mpr hq
  rw [qHat, normSqR_smul, inv_pow, Real.sq_sqrt hpos.le, inv_mul_cancel₀ hpos.ne']

lemma dotR_qHat_transE1 {q : Fin 3 → ℝ} : dotR (qHat q) (transE1 q) = 0 := by
  rw [qHat, dotR_smul_left, dotR_q_transE1, mul_zero]

lemma real_lagrange_cross (u v : Fin 3 → ℝ) :
    normSqR (crossProduct u v) + (dotR u v) ^ 2 = normSqR u * normSqR v := by
  simp [normSqR, dotR, Fin.sum_univ_three, crossProduct]
  ring

lemma dotR_cross_left (u v : Fin 3 → ℝ) : dotR u (crossProduct u v) = 0 := by
  simp [dotR, Fin.sum_univ_three, crossProduct]
  ring

lemma dotR_cross_right (u v : Fin 3 → ℝ) : dotR v (crossProduct u v) = 0 := by
  simp [dotR, Fin.sum_univ_three, crossProduct]
  ring

lemma transE2_normSqR {q : Fin 3 → ℝ} (hq : q ≠ 0) : normSqR (transE2 q) = 1 := by
  have h := real_lagrange_cross (qHat q) (transE1 q)
  rw [show crossProduct (qHat q) (transE1 q) = transE2 q from rfl,
      dotR_qHat_transE1, qHat_normSqR hq, transE1_normSqR hq] at h
  linarith

lemma dotR_qHat_transE2 (q : Fin 3 → ℝ) : dotR (qHat q) (transE2 q) = 0 :=
  dotR_cross_left (qHat q) (transE1 q)

lemma dotR_q_transE2 {q : Fin 3 → ℝ} (hq : q ≠ 0) : dotR q (transE2 q) = 0 := by
  have hpos : 0 < normSqR q := (normSqR_pos_iff q).mpr hq
  have hq_eq : q = (Real.sqrt (normSqR q)) • qHat q := by
    rw [qHat, smul_smul, mul_inv_cancel₀ (Real.sqrt_pos.mpr hpos).ne', one_smul]
  nth_rw 1 [hq_eq]
  rw [dotR_smul_left, dotR_qHat_transE2, mul_zero]

lemma dotR_transE1_transE2 (q : Fin 3 → ℝ) : dotR (transE1 q) (transE2 q) = 0 :=
  dotR_cross_right (qHat q) (transE1 q)

lemma crossProduct_q_transE1 {q : Fin 3 → ℝ} (hq : q ≠ 0) :
    crossProduct q (transE1 q) = (Real.sqrt (normSqR q)) • transE2 q := by
  have hpos : 0 < normSqR q := (normSqR_pos_iff q).mpr hq
  have hq_eq : q = (Real.sqrt (normSqR q)) • qHat q := by
    rw [qHat, smul_smul, mul_inv_cancel₀ (Real.sqrt_pos.mpr hpos).ne', one_smul]
  nth_rw 1 [hq_eq]
  rw [map_smul, LinearMap.smul_apply]
  rfl

lemma crossProduct_triple (u v : Fin 3 → ℝ) :
    crossProduct u (crossProduct u v) = (dotR u v) • u - (normSqR u) • v := by
  ext i
  fin_cases i <;> simp [crossProduct, dotR, normSqR, Fin.sum_univ_three] <;> ring

lemma crossProduct_q_transE2 {q : Fin 3 → ℝ} (hq : q ≠ 0) :
    crossProduct q (transE2 q) = -(Real.sqrt (normSqR q)) • transE1 q := by
  have hpos : 0 < normSqR q := (normSqR_pos_iff q).mpr hq
  have hq_eq : q = (Real.sqrt (normSqR q)) • qHat q := by
    rw [qHat, smul_smul, mul_inv_cancel₀ (Real.sqrt_pos.mpr hpos).ne', one_smul]
  nth_rw 1 [hq_eq]
  rw [map_smul, LinearMap.smul_apply]
  change (Real.sqrt (normSqR q)) • crossProduct (qHat q) (crossProduct (qHat q) (transE1 q)) = _
  rw [crossProduct_triple, dotR_qHat_transE1, qHat_normSqR hq, zero_smul, one_smul, zero_sub,
      smul_neg, neg_smul]

/-- Completeness (Parseval in `ℂ³`) for the real orthonormal frame `{transE1 q, transE2 q, qHat q}`. -/
lemma transBasis_completeness {q : Fin 3 → ℝ} (hq : q ≠ 0) (a : Amplitude) :
    (∑ α : Fin 2, Complex.normSq (innerC (ofRealVec (transBasis q α)) a)) +
      Complex.normSq (innerC (ofRealVec (qHat q)) a) =
    normSquared a := by
  let v : Fin 3 → Fin 3 → ℝ := ![transE1 q, transE2 q, qHat q]
  let M : Matrix (Fin 3) (Fin 3) ℝ := Matrix.of fun i j => v j i
  have hMTM : M.transpose * M = 1 := by
    ext i j
    simp only [Matrix.mul_apply, Matrix.transpose_apply, M, Matrix.of_apply, Matrix.one_apply]
    have hdot : ∀ i j : Fin 3, ∑ x : Fin 3, v i x * v j x = dotR (v i) (v j) := fun _ _ => rfl
    rw [hdot]
    fin_cases i <;> fin_cases j <;>
      simp [v, dotR_self, transE1_normSqR hq, transE2_normSqR hq, qHat_normSqR hq,
        dotR_transE1_transE2, dotR_qHat_transE1, dotR_qHat_transE2]
    all_goals
      first
      | (rw [show dotR (transE2 q) (transE1 q) = dotR (transE1 q) (transE2 q) by
            simp [dotR, mul_comm]]; exact dotR_transE1_transE2 q)
      | (rw [show dotR (transE1 q) (qHat q) = dotR (qHat q) (transE1 q) by
            simp [dotR, mul_comm]]; exact dotR_qHat_transE1)
      | (rw [show dotR (transE2 q) (qHat q) = dotR (qHat q) (transE2 q) by
            simp [dotR, mul_comm]]; exact dotR_qHat_transE2 q)
  have hMMT : M * M.transpose = 1 := mul_eq_one_comm.mp hMTM
  have hMMT_entry : ∀ i j : Fin 3, ∑ k : Fin 3, v k i * v k j = if i = j then 1 else 0 := by
    intro i j
    have := congr_fun (congr_fun hMMT i) j
    simpa [Matrix.mul_apply, Matrix.transpose_apply, M, Matrix.one_apply] using this
  have hsum3 : (∑ k : Fin 3, Complex.normSq (innerC (ofRealVec (v k)) a)) = normSquared a := by
    have hns : ∀ z : ℂ, Complex.normSq z = (star z * z).re := fun z => by
      rw [Complex.star_def, mul_comm, Complex.mul_conj]; simp
    simp_rw [hns, ← Complex.re_sum]
    rw [normSquared_eq_innerC]
    congr 1
    have hexp : ∑ k : Fin 3, star (innerC (ofRealVec (v k)) a) * innerC (ofRealVec (v k)) a =
        ∑ i : Fin 3, ∑ j : Fin 3,
          (∑ k : Fin 3, ((v k i * v k j : ℝ) : ℂ)) * (star (a j) * a i) := by
      simp only [innerC, ofRealVec, Complex.star_def, map_sum, map_mul, Complex.conj_ofReal,
        Finset.sum_mul, Finset.mul_sum]
      calc ∑ k : Fin 3, ∑ j : Fin 3, ∑ i : Fin 3,
              ((v k i : ℂ) * (starRingEnd ℂ) (a i)) * ((v k j : ℂ) * a j)
          = ∑ k : Fin 3, ∑ i : Fin 3, ∑ j : Fin 3,
              ((v k i : ℂ) * (starRingEnd ℂ) (a i)) * ((v k j : ℂ) * a j) := by
            refine Finset.sum_congr rfl fun k _ => Finset.sum_comm
        _ = ∑ i : Fin 3, ∑ j : Fin 3, ∑ k : Fin 3,
              ((v k i : ℂ) * (starRingEnd ℂ) (a i)) * ((v k j : ℂ) * a j) := by
            rw [Finset.sum_comm]
            refine Finset.sum_congr rfl fun i _ => Finset.sum_comm
        _ = ∑ j : Fin 3, ∑ i : Fin 3, ∑ k : Fin 3,
              ((v k i * v k j : ℝ) : ℂ) * ((starRingEnd ℂ) (a i) * a j) := by
            rw [Finset.sum_comm]
            refine Finset.sum_congr rfl fun j _ => Finset.sum_congr rfl fun i _ =>
              Finset.sum_congr rfl fun k _ => by push_cast; ring
        _ = ∑ i : Fin 3, ∑ j : Fin 3, ∑ k : Fin 3,
              ((v k i * v k j : ℝ) : ℂ) * ((starRingEnd ℂ) (a j) * a i) := by
            refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ =>
              Finset.sum_congr rfl fun k _ => by push_cast; ring
    rw [hexp]
    have hinner : ∀ i j : Fin 3,
        (∑ k : Fin 3, ((v k i * v k j : ℝ) : ℂ)) = if i = j then 1 else 0 := by
      intro i j
      rw [← Complex.ofReal_sum, hMMT_entry i j]
      split_ifs <;> simp
    simp_rw [hinner]
    simp [innerC]
  have hsplit : ∑ k : Fin 3, Complex.normSq (innerC (ofRealVec (v k)) a) =
      (∑ α : Fin 2, Complex.normSq (innerC (ofRealVec (transBasis q α)) a)) +
        Complex.normSq (innerC (ofRealVec (qHat q)) a) := by
    simp [Fin.sum_univ_three, Fin.sum_univ_two, v, transBasis]
  linarith

/-- Polarization trace identity: `∑_{α, β} |⟨e_α(q), e_β(p)⟩|² = 1 + (q·p)² / (|q|² |p|²)`. -/
lemma pol_trace_identity {q p : Fin 3 → ℝ} (hq : q ≠ 0) (hp : p ≠ 0) :
    ∑ α : Fin 2, ∑ β : Fin 2,
      Complex.normSq (innerC (ofRealVec (transBasis q α)) (ofRealVec (transBasis p β))) =
    1 + (dotR q p) ^ 2 / (normSqR q * normSqR p) := by
  have h1 : ∀ α : Fin 2,
      ∑ β : Fin 2, Complex.normSq (innerC (ofRealVec (transBasis q α)) (ofRealVec (transBasis p β))) =
        1 - Complex.normSq (innerC (ofRealVec (qHat p)) (ofRealVec (transBasis q α))) := by
    intro α
    have hcomp := transBasis_completeness hp (ofRealVec (transBasis q α))
    have hsym : ∀ β : Fin 2,
        Complex.normSq (innerC (ofRealVec (transBasis q α)) (ofRealVec (transBasis p β))) =
        Complex.normSq (innerC (ofRealVec (transBasis p β)) (ofRealVec (transBasis q α))) := by
      intro β
      simp only [innerC_ofRealVec, Complex.normSq_ofReal]
      have : dotR (transBasis q α) (transBasis p β) = dotR (transBasis p β) (transBasis q α) := by
        simp [dotR, mul_comm]
      rw [this]
    simp_rw [hsym]
    have hnorm1 : normSquared (ofRealVec (transBasis q α)) = 1 := by
      rw [normSquared_ofRealVec]
      fin_cases α
      · exact transE1_normSqR hq
      · exact transE2_normSqR hq
    linarith
  simp_rw [h1]
  rw [Finset.sum_sub_distrib, Finset.sum_const, Finset.card_univ, Fintype.card_fin]
  simp only [nsmul_eq_mul, Nat.cast_ofNat, mul_one]
  have hcomp2 := transBasis_completeness hq (ofRealVec (qHat p))
  have hsym2 : ∀ α : Fin 2,
      Complex.normSq (innerC (ofRealVec (qHat p)) (ofRealVec (transBasis q α))) =
      Complex.normSq (innerC (ofRealVec (transBasis q α)) (ofRealVec (qHat p))) := by
    intro α
    simp only [innerC_ofRealVec, Complex.normSq_ofReal]
    have : dotR (qHat p) (transBasis q α) = dotR (transBasis q α) (qHat p) := by
      simp [dotR, mul_comm]
    rw [this]
  simp_rw [hsym2]
  have hnormp : normSquared (ofRealVec (qHat p)) = 1 := by
    rw [normSquared_ofRealVec]; exact qHat_normSqR hp
  have hqp : Complex.normSq (innerC (ofRealVec (qHat q)) (ofRealVec (qHat p))) =
      (dotR q p) ^ 2 / (normSqR q * normSqR p) := by
    rw [innerC_ofRealVec, Complex.normSq_ofReal, ← sq]
    simp only [qHat, dotR_smul_left, dotR_smul_right]
    have hqp1 : 0 < normSqR q := (normSqR_pos_iff q).mpr hq
    have hqp2 : 0 < normSqR p := (normSqR_pos_iff p).mpr hp
    rw [mul_pow, mul_pow, inv_pow, inv_pow, Real.sq_sqrt hqp1.le, Real.sq_sqrt hqp2.le]
    field_simp
  linarith

/-- Curl-weighted polarization trace identity:
`∑_{α, β} |⟨q × e_α(q), p × e_β(p)⟩|² = |q|² |p|² + (q·p)²`. -/
lemma curl_pol_trace_identity {q p : Fin 3 → ℝ} (hq : q ≠ 0) (hp : p ≠ 0) :
    ∑ α : Fin 2, ∑ β : Fin 2,
      Complex.normSq (innerC (crossProduct (ofRealVec q) (ofRealVec (transBasis q α)))
                             (crossProduct (ofRealVec p) (ofRealVec (transBasis p β)))) =
    normSqR q * normSqR p + (dotR q p) ^ 2 := by
  have hq0 : 0 < normSqR q := (normSqR_pos_iff q).mpr hq
  have hp0 : 0 < normSqR p := (normSqR_pos_iff p).mpr hp
  have hc : ∀ (r : Fin 3 → ℝ) (hr : r ≠ 0) (α : Fin 2),
      crossProduct (ofRealVec r) (ofRealVec (transBasis r α)) =
        (if α = 0 then (Real.sqrt (normSqR r) : ℂ) else -(Real.sqrt (normSqR r) : ℂ)) •
          ofRealVec (transBasis r (1 - α)) := by
    intro r hr α
    rw [crossProduct_ofRealVec]
    fin_cases α
    · simp only [transBasis, Fin.zero_eta, Matrix.cons_val_zero, ↓reduceIte, sub_zero,
        Matrix.cons_val_one]
      rw [crossProduct_q_transE1 hr]
      ext i; simp [ofRealVec]
    · simp only [transBasis, Fin.mk_one, Matrix.cons_val_one,
        Fin.one_eq_zero_iff, Nat.reduceEqDiff, ↓reduceIte, sub_self, Matrix.cons_val_zero]
      rw [crossProduct_q_transE2 hr]
      ext i; simp [ofRealVec]
  have hinner_smul : ∀ (c1 c2 : ℂ) (a b : Amplitude),
      innerC (c1 • a) (c2 • b) = star c1 * c2 * innerC a b := by
    intro c1 c2 a b
    simp only [innerC, Pi.smul_apply, smul_eq_mul, star_mul', Finset.mul_sum]
    refine Finset.sum_congr rfl fun i _ => by ring
  have hterm : ∀ α β : Fin 2,
      Complex.normSq (innerC (crossProduct (ofRealVec q) (ofRealVec (transBasis q α)))
                             (crossProduct (ofRealVec p) (ofRealVec (transBasis p β)))) =
      normSqR q * normSqR p *
        Complex.normSq (innerC (ofRealVec (transBasis q (1 - α)))
                               (ofRealVec (transBasis p (1 - β)))) := by
    intro α β
    rw [hc q hq α, hc p hp β, hinner_smul, map_mul, map_mul]
    have hn1 : Complex.normSq (star (if α = 0 then (Real.sqrt (normSqR q) : ℂ)
        else -(Real.sqrt (normSqR q) : ℂ))) = normSqR q := by
      split_ifs <;> simp [Complex.normSq_ofReal, Real.mul_self_sqrt hq0.le]
    have hn2 : Complex.normSq (if β = 0 then (Real.sqrt (normSqR p) : ℂ)
        else -(Real.sqrt (normSqR p) : ℂ)) = normSqR p := by
      split_ifs <;> simp [Complex.normSq_ofReal, Real.mul_self_sqrt hp0.le]
    rw [hn1, hn2]
  simp_rw [hterm, ← Finset.mul_sum]
  have hreidx : ∑ α : Fin 2, ∑ β : Fin 2,
      Complex.normSq (innerC (ofRealVec (transBasis q (1 - α)))
                             (ofRealVec (transBasis p (1 - β)))) =
      ∑ α : Fin 2, ∑ β : Fin 2,
        Complex.normSq (innerC (ofRealVec (transBasis q α)) (ofRealVec (transBasis p β))) := by
    simp [Fin.sum_univ_two, add_comm]
  rw [hreidx, pol_trace_identity hq hp]
  field_simp

/-- Weighted Fourier quadratic form expansion for any bounded measurable `f : Coordinates → ℝ`. -/
lemma integral_weighted_normSquared_sum {f : Coordinates → ℝ} {a b : ℝ}
    (hmeas : AEMeasurable f (volume.restrict unitCell))
    (hbdd : ∀ᵐ x ∂volume.restrict unitCell, a ≤ f x ∧ f x ≤ b)
    (F : Finset Mode) (u : Mode → Amplitude) :
    ∫ x in unitCell, f x * normSquared (∑ m ∈ F, planeWave m x • u m) =
      ∑ m ∈ F, ∑ n ∈ F, (fourierCoeff f (m - n) * innerC (u m) (u n)).re := by
  have hexp : ∀ x : Coordinates,
      f x * normSquared (∑ m ∈ F, planeWave m x • u m) =
        ∑ m ∈ F, ∑ n ∈ F, (((f x : ℂ) * planeWave (-(m - n)) x) * innerC (u m) (u n)).re := by
    intro x
    have hns : normSquared (∑ m ∈ F, planeWave m x • u m) =
        ∑ m ∈ F, ∑ n ∈ F, (planeWave (-(m - n)) x * innerC (u m) (u n)).re := by
      rw [normSquared_eq_innerC]
      have h1 : innerC (∑ m ∈ F, planeWave m x • u m) (∑ n ∈ F, planeWave n x • u n) =
          ∑ m ∈ F, ∑ n ∈ F, planeWave (-(m - n)) x * innerC (u m) (u n) := by
        simp only [innerC, Finset.sum_apply, Pi.smul_apply, smul_eq_mul, star_sum, star_mul',
          Finset.sum_mul, Finset.mul_sum]
        calc ∑ i : Fin 3, ∑ n ∈ F, ∑ m ∈ F,
                (star (planeWave m x) * star (u m i)) * (planeWave n x * u n i)
            = ∑ i : Fin 3, ∑ m ∈ F, ∑ n ∈ F,
                (star (planeWave m x) * star (u m i)) * (planeWave n x * u n i) := by
              refine Finset.sum_congr rfl fun i _ => Finset.sum_comm
          _ = ∑ m ∈ F, ∑ n ∈ F, ∑ i : Fin 3,
                (star (planeWave m x) * star (u m i)) * (planeWave n x * u n i) := by
              rw [Finset.sum_comm]
              refine Finset.sum_congr rfl fun m _ => Finset.sum_comm
          _ = ∑ m ∈ F, ∑ n ∈ F, ∑ i : Fin 3,
                planeWave (-(m - n)) x * (star (u m i) * u n i) := by
              refine Finset.sum_congr rfl fun m _ => Finset.sum_congr rfl fun n _ =>
                Finset.sum_congr rfl fun i _ => ?_
              rw [neg_sub, ← star_planeWave_mul_planeWave]
              ring
      rw [h1, Complex.re_sum]
      refine Finset.sum_congr rfl fun m _ => Complex.re_sum _ _
    rw [hns, Finset.mul_sum]
    refine Finset.sum_congr rfl fun m _ => ?_
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun n _ => ?_
    have : ((f x : ℂ) * planeWave (-(m - n)) x) * innerC (u m) (u n) =
        (f x : ℂ) * (planeWave (-(m - n)) x * innerC (u m) (u n)) := by ring
    rw [this, Complex.re_ofReal_mul]
  simp_rw [hexp]
  have hint : ∀ m ∈ F, ∀ n ∈ F,
      Integrable (fun x => (((f x : ℂ) * planeWave (-(m - n)) x) * innerC (u m) (u n)).re)
        (volume.restrict unitCell) := by
    intro m _ n _
    exact Complex.reCLM.integrable_comp
      ((integrable_ofReal_mul_planeWave hmeas hbdd (-(m - n))).mul_const _)
  rw [integral_finsetSum F (fun m hm => integrable_finsetSum F (fun n hn => hint m hm n hn))]
  refine Finset.sum_congr rfl fun m hm => ?_
  rw [integral_finsetSum F (fun n hn => hint m hm n hn)]
  refine Finset.sum_congr rfl fun n hn => ?_
  have hc := (integrable_ofReal_mul_planeWave hmeas hbdd (-(m - n))).mul_const (innerC (u m) (u n))
  have hre : ∫ x in unitCell, (((f x : ℂ) * planeWave (-(m - n)) x) * innerC (u m) (u n)).re =
      (∫ x in unitCell, ((f x : ℂ) * planeWave (-(m - n)) x) * innerC (u m) (u n)).re :=
    Complex.reCLM.integral_comp_comm hc
  rw [hre, integral_mul_const]
  rfl

lemma integral_normSquared_sum (F : Finset Mode) (u : Mode → Amplitude) :
    ∫ x in unitCell, normSquared (∑ m ∈ F, planeWave m x • u m) =
      ∑ m ∈ F, normSquared (u m) := by
  have h1 := integral_weighted_normSquared_sum (f := fun _ => (1 : ℝ)) (a := 1) (b := 1)
    aemeasurable_const (Filter.Eventually.of_forall fun _ => ⟨le_rfl, le_rfl⟩) F u
  simp only [one_mul] at h1
  rw [h1]
  have hfc : ∀ d : Mode, fourierCoeff (fun _ => (1 : ℝ)) d = if d = 0 then 1 else 0 := by
    intro d
    simp only [fourierCoeff, Complex.ofReal_one, one_mul, integral_planeWave, neg_eq_zero]
  simp_rw [hfc]
  refine Finset.sum_congr rfl fun m hm => ?_
  have hinner : ∀ n ∈ F,
      ((if m - n = 0 then (1 : ℂ) else 0) * innerC (u m) (u n)).re =
        if m = n then normSquared (u m) else 0 := by
    intro n _
    by_cases hmn : m = n
    · subst hmn; simp [normSquared_eq_innerC]
    · have : m - n ≠ 0 := sub_ne_zero.mpr hmn
      simp [hmn, this]
  rw [Finset.sum_congr rfl hinner]
  simp [hm]

lemma blochCurl_eq_sum_support (k : Coordinates) (h : FourierField) (x : Coordinates) :
    blochCurl k h x = ∑ m ∈ h.support, planeWave m x • crossProduct (wavevector k m) (h m) := by
  rfl

lemma integral_normSquared_blochCurl {k : Coordinates} {h : FourierField} (ht : h ∈ transverse k) :
    ∫ x in unitCell, normSquared (blochCurl k h x) =
      h.sum (fun m a => qNormSq k m * normSquared a) := by
  simp_rw [blochCurl_eq_sum_support]
  rw [integral_normSquared_sum]
  simp only [Finsupp.sum]
  refine Finset.sum_congr rfl fun m _ => normSquared_cross_of_transverse ht m

lemma integrable_weighted_blochCurl {ε : Coordinates → ℝ} {c : ℝ}
    (hε : PermittivityWithin ε c) (k : Coordinates) (h : FourierField) :
    Integrable (fun x => (ε x)⁻¹ * normSquared (blochCurl k h x)) (volume.restrict unitCell) := by
  rcases hε with ⟨hc, hmeas, hbdd⟩
  have hw_meas : AEMeasurable (fun x => (ε x)⁻¹) (volume.restrict unitCell) := hmeas.inv
  have hcont : Continuous (fun x => normSquared (blochCurl k h x)) := by
    unfold normSquared blochCurl Finsupp.sum
    refine continuous_finsetSum _ fun i _ => Complex.continuous_normSq.comp ?_
    simp only [Finset.sum_apply, Pi.smul_apply, smul_eq_mul]
    exact continuous_finsetSum _ fun m _ => (continuous_planeWave m).mul continuous_const
  have huc_compact : IsCompact unitCell := by
    rw [unitCell_eq_pi]; exact isCompact_univ_pi (fun _ => isCompact_Icc)
  obtain ⟨M, hM⟩ := huc_compact.exists_bound_of_continuousOn hcont.continuousOn
  refine Integrable.of_bound (hw_meas.aestronglyMeasurable.mul hcont.aestronglyMeasurable) M ?_
  filter_upwards [ae_restrict_mem (by rw [unitCell_eq_pi]; exact MeasurableSet.univ_pi fun _ => measurableSet_Icc),
      hbdd] with x hx ⟨h1, _⟩
  rw [norm_mul, Real.norm_eq_abs, abs_of_nonneg (inv_nonneg.mpr (by linarith))]
  have hinv : (ε x)⁻¹ ≤ 1 := by rw [inv_le_one_iff₀]; right; exact h1
  have hbx : ‖normSquared (blochCurl k h x)‖ ≤ M := hM x hx
  have hM0 : 0 ≤ M := le_trans (norm_nonneg _) hbx
  nlinarith [norm_nonneg (normSquared (blochCurl k h x))]

lemma rayleigh_nonneg {ε : Coordinates → ℝ} {c : ℝ}
    (hε : PermittivityWithin ε c) (k : Coordinates) (h : FourierField) :
    0 ≤ rayleigh ε k h := by
  rcases hε with ⟨_, _, hbdd⟩
  unfold rayleigh
  refine div_nonneg (integral_nonneg_of_ae ?_) (Finset.sum_nonneg fun _ _ => normSquared_nonneg _)
  filter_upwards [hbdd] with x ⟨h1, _⟩
  change 0 ≤ (ε x)⁻¹ * normSquared (blochCurl k h x)
  exact mul_nonneg (inv_nonneg.mpr (by linarith)) (normSquared_nonneg _)

lemma field_norm_pos {h : FourierField} (hh : h ≠ 0) :
    0 < h.sum (fun _ a => normSquared a) := by
  have hne : h.support.Nonempty := Finsupp.support_nonempty_iff.mpr hh
  rcases hne with ⟨m, hm⟩
  have hm0 : h m ≠ 0 := Finsupp.mem_support_iff.mp hm
  have hpos : 0 < normSquared (h m) := by
    have hnn := normSquared_nonneg (h m)
    rcases lt_or_eq_of_le hnn with hlt | heq
    · exact hlt
    · exact absurd ((normSquared_eq_zero_iff _).mp heq.symm) hm0
  exact lt_of_lt_of_le hpos (Finset.single_le_sum (f := fun n => normSquared (h n))
    (fun _ _ => normSquared_nonneg _) hm)

lemma rayleigh_bounds_empty {ε : Coordinates → ℝ} {c : ℝ}
    (hε : PermittivityWithin ε c) {k : Coordinates} {h : FourierField}
    (ht : h ∈ transverse k) (hh : h ≠ 0) :
    (1 / c) * (h.sum (fun m a => qNormSq k m * normSquared a) / h.sum (fun _ a => normSquared a)) ≤
      rayleigh ε k h ∧
    rayleigh ε k h ≤
      h.sum (fun m a => qNormSq k m * normSquared a) / h.sum (fun _ a => normSquared a) := by
  rcases hε with ⟨hc, hmeas, hbdd⟩
  have hden : 0 < h.sum (fun _ a => normSquared a) := field_norm_pos hh
  have hint_w := integrable_weighted_blochCurl ⟨hc, hmeas, hbdd⟩ k h
  have hint_1 : Integrable (fun x => normSquared (blochCurl k h x)) (volume.restrict unitCell) := by
    have := integrable_weighted_blochCurl (ε := fun _ => 1) (c := 1)
      ⟨le_rfl, aemeasurable_const, Filter.Eventually.of_forall fun _ => ⟨le_rfl, le_rfl⟩⟩ k h
    simpa using this
  have hlow : (1 / c) * ∫ x in unitCell, normSquared (blochCurl k h x) ≤
      ∫ x in unitCell, (ε x)⁻¹ * normSquared (blochCurl k h x) := by
    rw [← integral_const_mul]
    refine integral_mono_ae (hint_1.const_mul _) hint_w ?_
    filter_upwards [hbdd] with x ⟨h1, h2⟩
    have hcpos : 0 < c := by linarith
    have hinv : 1 / c ≤ (ε x)⁻¹ := by
      rw [one_div]; exact inv_anti₀ (by linarith) h2
    exact mul_le_mul_of_nonneg_right hinv (normSquared_nonneg _)
  have hhigh : ∫ x in unitCell, (ε x)⁻¹ * normSquared (blochCurl k h x) ≤
      ∫ x in unitCell, normSquared (blochCurl k h x) := by
    refine integral_mono_ae hint_w hint_1 ?_
    filter_upwards [hbdd] with x ⟨h1, _⟩
    have hinv : (ε x)⁻¹ ≤ 1 := by rw [inv_le_one_iff₀]; right; exact h1
    simpa using mul_le_mul_of_nonneg_right hinv (normSquared_nonneg _)
  rw [integral_normSquared_blochCurl ht] at hlow hhigh
  unfold rayleigh
  constructor
  · rw [← mul_div_assoc]
    exact div_le_div_of_nonneg_right hlow hden.le
  · exact div_le_div_of_nonneg_right hhigh hden.le

lemma rayleigh_le_max_qNormSq {ε : Coordinates → ℝ} {c : ℝ}
    (hε : PermittivityWithin ε c) {k : Coordinates} {h : FourierField}
    (ht : h ∈ transverse k) (hh : h ≠ 0) {F : Finset Mode} (hsupp : h.support ⊆ F)
    {M : ℝ} (hM : ∀ m ∈ F, qNormSq k m ≤ M) :
    rayleigh ε k h ≤ M := by
  have h2 := (rayleigh_bounds_empty hε ht hh).2
  have hden := field_norm_pos hh
  refine le_trans h2 ?_
  rw [div_le_iff₀ hden]
  calc h.sum (fun m a => qNormSq k m * normSquared a)
      ≤ h.sum (fun m a => M * normSquared a) :=
        Finset.sum_le_sum fun m hm =>
          mul_le_mul_of_nonneg_right (hM m (hsupp hm)) (normSquared_nonneg _)
    _ = M * h.sum (fun _ a => normSquared a) := by
        simp [Finsupp.sum, Finset.mul_sum]

lemma le_rayleigh_of_min_qNormSq {ε : Coordinates → ℝ} {c : ℝ}
    (hε : PermittivityWithin ε c) {k : Coordinates} {h : FourierField}
    (ht : h ∈ transverse k) (hh : h ≠ 0)
    {M : ℝ} (hM : ∀ m ∈ h.support, M ≤ qNormSq k m) :
    M / c ≤ rayleigh ε k h := by
  have h1 := (rayleigh_bounds_empty hε ht hh).1
  have hden := field_norm_pos hh
  have hcpos : 0 < c := by linarith [hε.1]
  refine le_trans ?_ h1
  rw [div_eq_mul_inv, one_div, mul_comm M c⁻¹]
  refine mul_le_mul_of_nonneg_left ?_ (inv_nonneg.mpr hcpos.le)
  rw [le_div_iff₀ hden]
  calc M * h.sum (fun _ a => normSquared a)
      = h.sum (fun _ a => M * normSquared a) := by simp [Finsupp.sum, Finset.mul_sum]
    _ ≤ h.sum (fun m a => qNormSq k m * normSquared a) :=
        Finset.sum_le_sum fun m hm =>
          mul_le_mul_of_nonneg_right (hM m hm) (normSquared_nonneg _)

lemma rayleigh_bddAbove_of_finite {ε : Coordinates → ℝ} {c : ℝ}
    (hε : PermittivityWithin ε c) {k : Coordinates} {S : Submodule ℂ FourierField}
    (hS : S ≤ transverse k) [hfin : Module.Finite ℂ S] :
    BddAbove (rayleigh ε k '' {h | h ∈ S ∧ h ≠ 0}) := by
  have : Module.Free ℂ S := @Module.Free.of_divisionRing ℂ S _ (Submodule.addCommGroup S) _
  let b := Module.finBasis ℂ S
  let F : Finset Mode := Finset.univ.biUnion fun i => ((b i : FourierField).support)
  refine ⟨∑ m ∈ F, qNormSq k m, ?_⟩
  rintro _ ⟨h, ⟨hhS, hh0⟩, rfl⟩
  have hsupp : h.support ⊆ F := by
    intro m hm
    have hrep : (⟨h, hhS⟩ : S) = ∑ i, b.repr ⟨h, hhS⟩ i • b i := (b.sum_repr ⟨h, hhS⟩).symm
    have hval : h m = ∑ i, b.repr ⟨h, hhS⟩ i • (b i : FourierField) m := by
      have h1 := congr_arg (fun x : S => (x : FourierField) m) hrep
      dsimp only at h1
      rw [h1, Submodule.coe_sum, Finsupp.coe_finsetSum, Finset.sum_apply]
      refine Finset.sum_congr rfl fun i _ => rfl
    have hm0 : h m ≠ 0 := Finsupp.mem_support_iff.mp hm
    rw [hval] at hm0
    have hex : ∃ i, (b i : FourierField) m ≠ 0 := by
      by_contra hall
      push Not at hall
      exact hm0 (Finset.sum_eq_zero fun i _ => by simp [hall i])
    rcases hex with ⟨i, hi⟩
    exact Finset.mem_biUnion.mpr ⟨i, Finset.mem_univ i, Finsupp.mem_support_iff.mpr hi⟩
  refine rayleigh_le_max_qNormSq hε (hS hhS) hh0 hsupp fun m hm => ?_
  exact Finset.single_le_sum (f := fun n => qNormSq k n) (fun _ _ => normSqR_nonneg _) hm

lemma single_mem_transverse (k : Coordinates) (m : Mode) (a : Amplitude)
    (hdiv : ∑ i : Fin 3, wavevector k m i * a i = 0) :
    Finsupp.single m a ∈ transverse k := by
  rw [transverse_mem_iff]
  intro n
  by_cases h : n = m
  · subst h; simpa using hdiv
  · simp [Finsupp.single_eq_of_ne h]

lemma exists_transverse_subspace (k : Coordinates) (j : ℕ) :
    ∃ S : Submodule ℂ FourierField,
      S ≤ transverse k ∧ Module.Finite ℂ S ∧ Module.finrank ℂ S = j := by
  let modes : Fin j → Mode := fun t => ![(t : ℤ), 0, 0]
  have hmodes_inj : Function.Injective modes := by
    intro t1 t2 h
    have := congr_fun h 0
    simp only [modes, Matrix.cons_val_zero, Nat.cast_inj] at this
    exact Fin.ext this
  let vec : Fin j → Amplitude := fun t =>
    if qVec k (modes t) = 0 then ![(1 : ℂ), 0, 0] else ofRealVec (transE1 (qVec k (modes t)))
  have hvec_ne : ∀ t, vec t ≠ 0 := by
    intro t
    dsimp only [vec]
    split_ifs with hq
    · intro h0; have := congr_fun h0 0; simp at this
    · intro h0
      have h1 : normSquared (ofRealVec (transE1 (qVec k (modes t)))) = 0 := by
        rw [h0]; simp [normSquared]
      rw [normSquared_ofRealVec, transE1_normSqR hq] at h1
      norm_num at h1
  have hvec_div : ∀ t, ∑ i : Fin 3, wavevector k (modes t) i * vec t i = 0 := by
    intro t
    dsimp only [vec]
    split_ifs with hq
    · simp [wavevector_eq_ofRealVec, hq, ofRealVec]
    · simp only [wavevector_eq_ofRealVec, ofRealVec]
      have h0 : (∑ i : Fin 3, (qVec k (modes t) i : ℂ) * (transE1 (qVec k (modes t)) i : ℂ)) =
          ((dotR (qVec k (modes t)) (transE1 (qVec k (modes t))) : ℝ) : ℂ) := by
        simp [dotR]
      rw [h0, dotR_q_transE1, Complex.ofReal_zero]
  let f : Fin j → FourierField := fun t => Finsupp.single (modes t) (vec t)
  have hf_trans : ∀ t, f t ∈ transverse k := fun t =>
    single_mem_transverse k (modes t) (vec t) (hvec_div t)
  have hli : LinearIndependent ℂ f := by
    rw [Fintype.linearIndependent_iff]
    intro c hc t
    have hval := congr_arg (fun h : FourierField => h (modes t)) hc
    simp only [Finsupp.coe_finsetSum, Finset.sum_apply, Finsupp.coe_smul, Pi.smul_apply,
      Finsupp.zero_apply] at hval
    have hterm : ∀ s ∈ Finset.univ, c s • f s (modes t) = if s = t then c t • vec t else 0 := by
      intro s _
      by_cases hst : s = t
      · subst hst; simp [f]
      · have hne : modes t ≠ modes s := fun h => hst (hmodes_inj h.symm)
        simp [f, hst, Finsupp.single_eq_of_ne hne]
    rw [Finset.sum_congr rfl hterm, Finset.sum_ite_eq'] at hval
    simp only [Finset.mem_univ, ↓reduceIte, smul_eq_zero] at hval
    exact hval.resolve_right (hvec_ne t)
  refine ⟨Submodule.span ℂ (Set.range f), ?_, ?_, ?_⟩
  · rw [Submodule.span_le]
    rintro _ ⟨t, rfl⟩
    exact hf_trans t
  · exact Module.Finite.span_of_finite ℂ (Set.finite_range f)
  · rw [finrank_span_eq_card hli, Fintype.card_fin]

lemma minMax_set_nonempty (ε : Coordinates → ℝ) (k : Coordinates) (j : ℕ) :
    {a | ∃ S : Submodule ℂ FourierField,
      S ≤ transverse k ∧ Module.Finite ℂ S ∧ Module.finrank ℂ S = j ∧
        a = sSup (rayleigh ε k '' {h | h ∈ S ∧ h ≠ 0})}.Nonempty := by
  obtain ⟨S, hS, hfin, hrank⟩ := exists_transverse_subspace k j
  exact ⟨_, S, hS, hfin, hrank, rfl⟩

lemma minMax_set_bddBelow {ε : Coordinates → ℝ} {c : ℝ}
    (hε : PermittivityWithin ε c) (k : Coordinates) (j : ℕ) :
    BddBelow {a | ∃ S : Submodule ℂ FourierField,
      S ≤ transverse k ∧ Module.Finite ℂ S ∧ Module.finrank ℂ S = j ∧
        a = sSup (rayleigh ε k '' {h | h ∈ S ∧ h ≠ 0})} := by
  refine ⟨0, ?_⟩
  rintro _ ⟨S, hS, hfin, _, rfl⟩
  by_cases hne : ({h | h ∈ S ∧ h ≠ 0} : Set FourierField).Nonempty
  · rcases hne with ⟨h, hh⟩
    exact le_trans (rayleigh_nonneg hε k h)
      (le_csSup (rayleigh_bddAbove_of_finite hε hS) ⟨h, hh, rfl⟩)
  · rw [Set.not_nonempty_iff_eq_empty.mp hne, Set.image_empty, Real.sSup_empty]

lemma minMax_nonneg {ε : Coordinates → ℝ} {c : ℝ}
    (hε : PermittivityWithin ε c) (k : Coordinates) (j : ℕ) :
    0 ≤ minMax ε k j := by
  refine le_csInf (minMax_set_nonempty ε k j) ?_
  rintro a ha
  exact (minMax_set_bddBelow hε k j).choose_spec ha |> fun _ => by
    rcases ha with ⟨S, hS, hfin, _, rfl⟩
    by_cases hne : ({h | h ∈ S ∧ h ≠ 0} : Set FourierField).Nonempty
    · rcases hne with ⟨h, hh⟩
      exact le_trans (rayleigh_nonneg hε k h)
        (le_csSup (rayleigh_bddAbove_of_finite hε hS) ⟨h, hh, rfl⟩)
    · rw [Set.not_nonempty_iff_eq_empty.mp hne, Set.image_empty, Real.sSup_empty]

lemma exists_nonzero_of_finrank_pos {S : Submodule ℂ FourierField} [Module.Finite ℂ S]
    {j : ℕ} (hj : 0 < j) (hrank : Module.finrank ℂ S = j) :
    ({h | h ∈ S ∧ h ≠ 0} : Set FourierField).Nonempty := by
  have hnt : Nontrivial S := by
    by_contra h
    rw [not_nontrivial_iff_subsingleton] at h
    have := Module.finrank_zero_of_subsingleton (R := ℂ) (M := S)
    omega
  obtain ⟨⟨h, hhS⟩, hne⟩ := exists_ne (0 : S)
  exact ⟨h, hhS, fun h0 => hne (Subtype.ext h0)⟩

lemma minMax_le_of_subspace {ε : Coordinates → ℝ} {c : ℝ}
    (hε : PermittivityWithin ε c) {k : Coordinates} {j : ℕ} (hj : 0 < j)
    {S : Submodule ℂ FourierField} (hS : S ≤ transverse k) [hfin : Module.Finite ℂ S]
    (hrank : Module.finrank ℂ S = j) {M : ℝ}
    (hM : ∀ h ∈ S, h ≠ 0 → rayleigh ε k h ≤ M) :
    minMax ε k j ≤ M := by
  have hne : (rayleigh ε k '' {h | h ∈ S ∧ h ≠ 0}).Nonempty :=
    (exists_nonzero_of_finrank_pos hj hrank).image _
  have hsup : sSup (rayleigh ε k '' {h | h ∈ S ∧ h ≠ 0}) ≤ M := by
    refine csSup_le hne ?_
    rintro _ ⟨h, ⟨hhS, hh0⟩, rfl⟩
    exact hM h hhS hh0
  exact le_trans (csInf_le (minMax_set_bddBelow hε k j) ⟨S, hS, hfin, hrank, rfl⟩) hsup

lemma le_minMax_of_forall_subspace {ε : Coordinates → ℝ} {c : ℝ}
    (hε : PermittivityWithin ε c) {k : Coordinates} {j : ℕ} {M : ℝ}
    (hM : ∀ S : Submodule ℂ FourierField,
      S ≤ transverse k → Module.Finite ℂ S → Module.finrank ℂ S = j →
      ∃ h ∈ S, h ≠ 0 ∧ M ≤ rayleigh ε k h) :
    M ≤ minMax ε k j := by
  refine le_csInf (minMax_set_nonempty ε k j) ?_
  rintro _ ⟨S, hS, hfin, hrank, rfl⟩
  obtain ⟨h, hhS, hh0, hle⟩ := hM S hS hfin hrank
  exact le_trans hle (le_csSup (rayleigh_bddAbove_of_finite hε hS) ⟨h, ⟨hhS, hh0⟩, rfl⟩)

lemma exists_subspace_of_minMax_le {ε : Coordinates → ℝ} {c : ℝ}
    (hε : PermittivityWithin ε c) {k : Coordinates} {j : ℕ} {M δ : ℝ}
    (hle : minMax ε k j ≤ M) (hδ : 0 < δ) :
    ∃ S : Submodule ℂ FourierField,
      S ≤ transverse k ∧ Module.Finite ℂ S ∧ Module.finrank ℂ S = j ∧
      ∀ h ∈ S, ∫ x in unitCell, (ε x)⁻¹ * normSquared (blochCurl k h x) ≤
        (M + δ) * h.sum (fun _ a => normSquared a) := by
  have hlt : minMax ε k j < M + δ := by linarith
  obtain ⟨a, ⟨S, hS, hfin, hrank, rfl⟩, ha⟩ :=
    (csInf_lt_iff (minMax_set_bddBelow hε k j) (minMax_set_nonempty ε k j)).mp hlt
  refine ⟨S, hS, hfin, hrank, fun h hhS => ?_⟩
  by_cases hh0 : h = 0
  · subst hh0
    simp [blochCurl, normSquared]
  · have hr : rayleigh ε k h ≤ M + δ :=
      le_trans (le_csSup (rayleigh_bddAbove_of_finite hε hS) ⟨h, ⟨hhS, hh0⟩, rfl⟩) ha.le
    unfold rayleigh at hr
    exact (div_le_iff₀ (field_norm_pos hh0)).mp hr

/-! Integer shift invariance of `minMax` and representative in `reciprocalCell`. -/

noncomputable def shiftField (n : Mode) : FourierField ≃ₗ[ℂ] FourierField :=
  Finsupp.domLCongr (Equiv.addRight n)

lemma shiftField_apply (n : Mode) (h : FourierField) (m : Mode) :
    shiftField n h m = h (m - n) := by
  change (Finsupp.equivMapDomain (Equiv.addRight n) h) m = h (m - n)
  rw [Finsupp.equivMapDomain_apply]
  rfl

lemma wavevector_add_int (k : Coordinates) (n m : Mode) :
    wavevector (k + fun i => (n i : ℝ)) (m - n) = wavevector k m := by
  ext i
  fin_cases i <;>
    simp only [wavevector, Pi.add_apply, Pi.sub_apply, Int.cast_sub] <;>
    push_cast <;> ring

lemma shiftField_transverse (k : Coordinates) (n : Mode) (h : FourierField) :
    h ∈ transverse (k + fun i => (n i : ℝ)) ↔ shiftField n h ∈ transverse k := by
  simp only [transverse_mem_iff, shiftField_apply]
  constructor
  · intro ht m
    have := ht (m - n)
    rwa [wavevector_add_int] at this
  · intro ht m
    have h1 := ht (m + n)
    have hw : wavevector k (m + n) = wavevector (k + fun i => (n i : ℝ)) m := by
      have := wavevector_add_int k n (m + n)
      simpa [add_sub_cancel_right] using this.symm
    simpa [add_sub_cancel_right, hw] using h1

lemma blochCurl_shiftField (k : Coordinates) (n : Mode) (h : FourierField) (x : Coordinates) :
    blochCurl k (shiftField n h) x =
      planeWave n x • blochCurl (k + fun i => (n i : ℝ)) h x := by
  unfold blochCurl
  have h1 : (shiftField n h).sum (fun m a => planeWave m x • crossProduct (wavevector k m) a) =
      h.sum (fun m a => planeWave (m + n) x • crossProduct (wavevector k (m + n)) a) := by
    change (Finsupp.equivMapDomain (Equiv.addRight n) h).sum _ = _
    rw [Finsupp.sum_equivMapDomain]
    rfl
  rw [h1]
  simp only [Finsupp.sum, Finset.smul_sum]
  refine Finset.sum_congr rfl fun m _ => ?_
  have hw : wavevector k (m + n) = wavevector (k + fun i => (n i : ℝ)) m := by
    have := wavevector_add_int k n (m + n)
    simpa [add_sub_cancel_right] using this.symm
  rw [hw, planeWave_add, mul_comm (planeWave m x), mul_smul]

lemma rayleigh_shiftField (ε : Coordinates → ℝ) (k : Coordinates) (n : Mode) (h : FourierField) :
    rayleigh ε k (shiftField n h) = rayleigh ε (k + fun i => (n i : ℝ)) h := by
  unfold rayleigh
  have hnum : ∀ x, normSquared (blochCurl k (shiftField n h) x) =
      normSquared (blochCurl (k + fun i => (n i : ℝ)) h x) := by
    intro x
    rw [blochCurl_shiftField, normSquared_smul, normSq_planeWave, one_mul]
  have hden : (shiftField n h).sum (fun _ a => normSquared a) =
      h.sum (fun _ a => normSquared a) := by
    change (Finsupp.equivMapDomain (Equiv.addRight n) h).sum _ = _
    rw [Finsupp.sum_equivMapDomain]
  simp_rw [hnum, hden]

lemma minMax_add_int (ε : Coordinates → ℝ) (k : Coordinates) (n : Mode) (j : ℕ) :
    minMax ε (k + fun i => (n i : ℝ)) j = minMax ε k j := by
  unfold minMax
  congr 1
  ext a
  constructor
  · rintro ⟨S, hS, hfin, hrank, rfl⟩
    let S' : Submodule ℂ FourierField := S.map (shiftField n).toLinearMap
    refine ⟨S', ?_, ?_, ?_, ?_⟩
    · rintro _ ⟨h, hhS, rfl⟩
      exact (shiftField_transverse k n h).mp (hS hhS)
    · exact Module.Finite.map S (shiftField n).toLinearMap
    · rw [LinearEquiv.finrank_map_eq]; exact hrank
    · congr 1
      ext r
      constructor
      · rintro ⟨h, ⟨hhS, hh0⟩, rfl⟩
        refine ⟨shiftField n h, ⟨⟨h, hhS, rfl⟩, ?_⟩, rayleigh_shiftField ε k n h⟩
        intro h0; exact hh0 ((shiftField n).injective (by simpa using h0))
      · rintro ⟨_, ⟨⟨h, hhS, rfl⟩, hh0⟩, rfl⟩
        refine ⟨h, ⟨hhS, fun h0 => hh0 (by simp [h0])⟩, (rayleigh_shiftField ε k n h).symm⟩
  · rintro ⟨S, hS, hfin, hrank, rfl⟩
    let S' : Submodule ℂ FourierField := S.map (shiftField n).symm.toLinearMap
    refine ⟨S', ?_, ?_, ?_, ?_⟩
    · rintro _ ⟨h, hhS, rfl⟩
      rw [shiftField_transverse]
      simpa using hS hhS
    · exact Module.Finite.map S (shiftField n).symm.toLinearMap
    · rw [LinearEquiv.finrank_map_eq]; exact hrank
    · congr 1
      ext r
      constructor
      · rintro ⟨h, ⟨hhS, hh0⟩, rfl⟩
        refine ⟨(shiftField n).symm h, ⟨⟨h, hhS, rfl⟩, ?_⟩, ?_⟩
        · intro h0; exact hh0 ((shiftField n).symm.injective (by simpa using h0))
        · have := rayleigh_shiftField ε k n ((shiftField n).symm h)
          simpa using this.symm
      · rintro ⟨_, ⟨⟨h, hhS, rfl⟩, hh0⟩, rfl⟩
        refine ⟨h, ⟨hhS, fun h0 => hh0 (by simp [h0])⟩, ?_⟩
        have := rayleigh_shiftField ε k n ((shiftField n).symm h)
        simpa using this

lemma exists_rep_reciprocalCell (k : Coordinates) :
    ∃ n : Mode, (k + fun i => (n i : ℝ)) ∈ reciprocalCell := by
  refine ⟨fun i => -⌊k i + 1 / 2⌋, ?_⟩
  simp only [reciprocalCell, Set.mem_Icc, Pi.le_def, Pi.add_apply, Int.cast_neg]
  constructor <;> intro i
  · have h := Int.floor_le (k i + 1 / 2)
    linarith
  · have h := Int.lt_floor_add_one (k i + 1 / 2)
    linarith

/-! General mode-counting bounds on `minMax` (shared by Part A and Part B!). -/

/-- Build the `2 * F.card`-dimensional transverse subspace supported on a finite set `F`
of nonzero-wavevector modes. -/
noncomputable def modeSubspace (k : Coordinates) (F : Finset Mode) : Submodule ℂ FourierField :=
  Submodule.span ℂ
    (Set.range fun p : F × Fin 2 =>
      Finsupp.single p.1.1 (ofRealVec (transBasis (qVec k p.1.1) p.2)))

lemma modeSubspace_le_transverse {k : Coordinates} {F : Finset Mode}
    (hnz : ∀ m ∈ F, qVec k m ≠ 0) :
    modeSubspace k F ≤ transverse k := by
  rw [modeSubspace, Submodule.span_le]
  rintro _ ⟨⟨⟨m, hm⟩, α⟩, rfl⟩
  refine single_mem_transverse k m _ ?_
  simp only [wavevector_eq_ofRealVec, ofRealVec]
  have hsum : (∑ i : Fin 3, (qVec k m i : ℂ) * (transBasis (qVec k m) α i : ℂ)) =
      ((dotR (qVec k m) (transBasis (qVec k m) α) : ℝ) : ℂ) := by
    simp [dotR]
  rw [hsum]
  have h0 : dotR (qVec k m) (transBasis (qVec k m) α) = 0 := by
    fin_cases α
    · exact dotR_q_transE1
    · exact dotR_q_transE2 (hnz m hm)
  rw [h0, Complex.ofReal_zero]

lemma modeSubspace_support_subset {k : Coordinates} {F : Finset Mode}
    {h : FourierField} (hh : h ∈ modeSubspace k F) :
    h.support ⊆ F := by
  refine Submodule.span_induction ?_ ?_ ?_ ?_ hh
  · rintro _ ⟨⟨⟨m, hm⟩, α⟩, rfl⟩ n hn
    have hnm : n = m := by
      by_contra hne
      exact Finsupp.mem_support_iff.mp hn (Finsupp.single_eq_of_ne hne)
    exact hnm ▸ hm
  · simp
  · intro x y _ _ hx hy n hn
    have := Finsupp.support_add hn
    rcases Finset.mem_union.mp this with h1 | h2
    · exact hx h1
    · exact hy h2
  · intro c x _ hx n hn
    exact hx (Finsupp.support_smul hn)

lemma modeSubspace_finrank {k : Coordinates} {F : Finset Mode}
    (hnz : ∀ m ∈ F, qVec k m ≠ 0) :
    Module.Finite ℂ (modeSubspace k F) ∧ Module.finrank ℂ (modeSubspace k F) = 2 * F.card := by
  let g : F × Fin 2 → FourierField :=
    fun p => Finsupp.single p.1.1 (ofRealVec (transBasis (qVec k p.1.1) p.2))
  have hli : LinearIndependent ℂ g := by
    rw [Fintype.linearIndependent_iff]
    intro c hc ⟨⟨m, hm⟩, α⟩
    have hval := congr_arg (fun h : FourierField => h m) hc
    simp only [Finsupp.coe_finsetSum, Finset.sum_apply, Finsupp.coe_smul, Pi.smul_apply,
      Finsupp.zero_apply] at hval
    have hsplit : ∑ p : F × Fin 2, c p • g p m =
        ∑ β : Fin 2, c (⟨m, hm⟩, β) • ofRealVec (transBasis (qVec k m) β) := by
      rw [Fintype.sum_prod_type]
      have hout : ∀ n : F, ∑ β : Fin 2, c (n, β) • g (n, β) m =
          if n = ⟨m, hm⟩ then ∑ β : Fin 2, c (⟨m, hm⟩, β) • ofRealVec (transBasis (qVec k m) β)
          else 0 := by
        intro n
        by_cases hnm : n = ⟨m, hm⟩
        · subst hnm; simp [g]
        · have hne : m ≠ n.1 := fun h => hnm (Subtype.ext h.symm)
          simp [g, hnm, Finsupp.single_eq_of_ne hne]
      simp_rw [hout]
      simp
    rw [hsplit] at hval
    have hinner := congr_arg (innerC (ofRealVec (transBasis (qVec k m) α))) hval
    have hlin : innerC (ofRealVec (transBasis (qVec k m) α))
        (∑ β : Fin 2, c (⟨m, hm⟩, β) • ofRealVec (transBasis (qVec k m) β)) =
        ∑ β : Fin 2, c (⟨m, hm⟩, β) *
          innerC (ofRealVec (transBasis (qVec k m) α)) (ofRealVec (transBasis (qVec k m) β)) := by
      simp only [innerC, Finset.sum_apply, Pi.smul_apply, smul_eq_mul, Finset.mul_sum]
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun β _ => Finset.sum_congr rfl fun i _ => by ring
    rw [hlin] at hinner
    have horth : ∀ β : Fin 2,
        innerC (ofRealVec (transBasis (qVec k m) α)) (ofRealVec (transBasis (qVec k m) β)) =
          if α = β then 1 else 0 := by
      intro β
      rw [innerC_ofRealVec]
      fin_cases α <;> fin_cases β <;>
        simp [transBasis, dotR_self, transE1_normSqR (hnz m hm), transE2_normSqR (hnz m hm),
          dotR_transE1_transE2]
      rw [show dotR (transE2 (qVec k m)) (transE1 (qVec k m)) =
            dotR (transE1 (qVec k m)) (transE2 (qVec k m)) by simp [dotR, mul_comm]]
      exact dotR_transE1_transE2 _
    simp_rw [horth] at hinner
    simp only [innerC, Pi.zero_apply, mul_zero, Finset.sum_const_zero, mul_ite, mul_one,
      Finset.sum_ite_eq, Finset.mem_univ, ↓reduceIte] at hinner
    exact hinner
  constructor
  · exact Module.Finite.span_of_finite ℂ (Set.finite_range g)
  · rw [modeSubspace, finrank_span_eq_card hli, Fintype.card_prod, Fintype.card_coe,
        Fintype.card_fin, mul_comm]

/-- Upper bound on `minMax` from any finite set `F` of modes with `2 * F.card ≥ j` and `q² ≤ M`. -/
lemma minMax_le_of_modes {ε : Coordinates → ℝ} {c : ℝ}
    (hε : PermittivityWithin ε c) {k : Coordinates} {j : ℕ} (hj : 0 < j)
    {F : Finset Mode} (hnz : ∀ m ∈ F, qVec k m ≠ 0) (hcard : j ≤ 2 * F.card)
    {M : ℝ} (hM : ∀ m ∈ F, qNormSq k m ≤ M) :
    minMax ε k j ≤ M := by
  let g : F × Fin 2 → FourierField :=
    fun p => Finsupp.single p.1.1 (ofRealVec (transBasis (qVec k p.1.1) p.2))
  have hg_li : LinearIndependent ℂ g := by
    rw [Fintype.linearIndependent_iff]
    intro coeff hc ⟨⟨m, hm⟩, α⟩
    have hval := congr_arg (fun h : FourierField => h m) hc
    simp only [Finsupp.coe_finsetSum, Finset.sum_apply, Finsupp.coe_smul, Pi.smul_apply,
      Finsupp.zero_apply] at hval
    have hsplit : ∑ p : F × Fin 2, coeff p • g p m =
        ∑ β : Fin 2, coeff (⟨m, hm⟩, β) • ofRealVec (transBasis (qVec k m) β) := by
      rw [Fintype.sum_prod_type]
      have hout : ∀ n : F, ∑ β : Fin 2, coeff (n, β) • g (n, β) m =
          if n = ⟨m, hm⟩ then ∑ β : Fin 2, coeff (⟨m, hm⟩, β) • ofRealVec (transBasis (qVec k m) β)
          else 0 := by
        intro n
        by_cases hnm : n = ⟨m, hm⟩
        · subst hnm; simp [g]
        · have hne : m ≠ n.1 := fun h => hnm (Subtype.ext h.symm)
          simp [g, hnm, Finsupp.single_eq_of_ne hne]
      simp_rw [hout]
      simp
    rw [hsplit] at hval
    have hinner := congr_arg (innerC (ofRealVec (transBasis (qVec k m) α))) hval
    have hlin : innerC (ofRealVec (transBasis (qVec k m) α))
        (∑ β : Fin 2, coeff (⟨m, hm⟩, β) • ofRealVec (transBasis (qVec k m) β)) =
        ∑ β : Fin 2, coeff (⟨m, hm⟩, β) *
          innerC (ofRealVec (transBasis (qVec k m) α)) (ofRealVec (transBasis (qVec k m) β)) := by
      simp only [innerC, Finset.sum_apply, Pi.smul_apply, smul_eq_mul, Finset.mul_sum]
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun β _ => Finset.sum_congr rfl fun i _ => by ring
    rw [hlin] at hinner
    have horth : ∀ β : Fin 2,
        innerC (ofRealVec (transBasis (qVec k m) α)) (ofRealVec (transBasis (qVec k m) β)) =
          if α = β then 1 else 0 := by
      intro β
      rw [innerC_ofRealVec]
      fin_cases α <;> fin_cases β <;>
        simp [transBasis, dotR_self, transE1_normSqR (hnz m hm), transE2_normSqR (hnz m hm),
          dotR_transE1_transE2]
      rw [show dotR (transE2 (qVec k m)) (transE1 (qVec k m)) =
            dotR (transE1 (qVec k m)) (transE2 (qVec k m)) by simp [dotR, mul_comm]]
      exact dotR_transE1_transE2 _
    simp_rw [horth] at hinner
    simp only [innerC, Pi.zero_apply, mul_zero, Finset.sum_const_zero, mul_ite, mul_one,
      Finset.sum_ite_eq, Finset.mem_univ, ↓reduceIte] at hinner
    exact hinner
  have hcard_prod : j ≤ Fintype.card (F × Fin 2) := by
    rw [Fintype.card_prod, Fintype.card_coe, Fintype.card_fin, mul_comm]; exact hcard
  let e := Fintype.equivFin (F × Fin 2)
  let emb : Fin j ↪ F × Fin 2 := (Fin.castLEEmb hcard_prod).trans e.symm.toEmbedding
  let v : Fin j → FourierField := fun t => g (emb t)
  have hli : LinearIndependent ℂ v := hg_li.comp emb emb.injective
  let S : Submodule ℂ FourierField := Submodule.span ℂ (Set.range v)
  have hS_le : S ≤ modeSubspace k F := by
    rw [Submodule.span_le]
    rintro _ ⟨t, rfl⟩
    exact Submodule.subset_span ⟨emb t, rfl⟩
  have hS_fin : Module.Finite ℂ S := Module.Finite.span_of_finite ℂ (Set.finite_range v)
  have hS_rank : Module.finrank ℂ S = j := by
    rw [finrank_span_eq_card hli, Fintype.card_fin]
  refine minMax_le_of_subspace hε hj (le_trans hS_le (modeSubspace_le_transverse hnz)) hS_rank ?_
  intro h hhS hh0
  exact rayleigh_le_max_qNormSq hε (modeSubspace_le_transverse hnz (hS_le hhS)) hh0
    (modeSubspace_support_subset (hS_le hhS)) hM

/-- Linear map extracting the transverse coordinates on a finite set `F` of nonzero-wavevector modes
into `F × Fin 2 → ℂ`. Its kernel is precisely the fields in `transverse k` vanishing on `F`. -/
noncomputable def transCoordMap (k : Coordinates) (F : Finset Mode) :
    FourierField →ₗ[ℂ] (F × Fin 2 → ℂ) where
  toFun h p := innerC (ofRealVec (transBasis (qVec k p.1.1) p.2)) (h p.1.1)
  map_add' h1 h2 := by
    ext ⟨m, α⟩
    simp [innerC, mul_add, Finset.sum_add_distrib]
  map_smul' z h := by
    ext ⟨m, α⟩
    simp only [Pi.smul_apply, smul_eq_mul, RingHom.id_apply, innerC, Finsupp.coe_smul,
      Finset.mul_sum]
    refine Finset.sum_congr rfl fun i _ => by ring

lemma mem_ker_transCoordMap_iff {k : Coordinates} {F : Finset Mode}
    (hnz : ∀ m ∈ F, qVec k m ≠ 0) {h : FourierField} (ht : h ∈ transverse k) :
    h ∈ LinearMap.ker (transCoordMap k F) ↔ ∀ m ∈ F, h m = 0 := by
  rw [LinearMap.mem_ker]
  constructor
  · intro hker m hm
    have hcomp := transBasis_completeness (hnz m hm) (h m)
    have hqhat : innerC (ofRealVec (qHat (qVec k m))) (h m) = 0 := by
      have hdiv := (transverse_mem_iff k h).mp ht m
      simp only [innerC, ofRealVec, qHat, Pi.smul_apply, smul_eq_mul, Complex.star_def,
        Complex.conj_ofReal]
      have h1 : ∑ i : Fin 3, (((Real.sqrt (normSqR (qVec k m)))⁻¹ * qVec k m i : ℝ) : ℂ) * h m i =
          ((Real.sqrt (normSqR (qVec k m)))⁻¹ : ℂ) * ∑ i : Fin 3, wavevector k m i * h m i := by
        rw [Finset.mul_sum]
        refine Finset.sum_congr rfl fun i _ => ?_
        rw [wavevector_eq_ofRealVec, ofRealVec]; push_cast; ring
      rw [h1, hdiv, mul_zero]
    have hzero : ∀ α : Fin 2, innerC (ofRealVec (transBasis (qVec k m) α)) (h m) = 0 := by
      intro α
      exact congr_fun hker (⟨m, hm⟩, α)
    simp only [hzero, hqhat, map_zero, Finset.sum_const_zero, add_zero] at hcomp
    exact (normSquared_eq_zero_iff _).mp hcomp.symm
  · intro h0
    ext ⟨⟨m, hm⟩, α⟩
    simp [transCoordMap, h0 m hm, innerC]

/-- Dimension lower bound for vanishing on a finite set `F` of nonzero-wavevector modes:
inside any finite-dimensional `S ≤ transverse k`, the subspace of `h ∈ S` with `∀ m ∈ F, h m = 0`
has `finrank ≥ finrank S - 2 * F.card`. -/
lemma finrank_vanishing_ge {k : Coordinates} {F : Finset Mode}
    {S : Submodule ℂ FourierField} [Module.Finite ℂ S] :
    Module.finrank ℂ S - 2 * F.card ≤
      Module.finrank ℂ (LinearMap.ker ((transCoordMap k F).comp S.subtype)) := by
  let φ : S →ₗ[ℂ] (F × Fin 2 → ℂ) := (transCoordMap k F).comp S.subtype
  have hrn := @LinearMap.finrank_range_add_finrank_ker ℂ S _ _ _ (Submodule.addCommGroup S) _
    (F × Fin 2 → ℂ) _ _ _ φ
  have hrange : Module.finrank ℂ (LinearMap.range φ) ≤ 2 * F.card := by
    calc Module.finrank ℂ (LinearMap.range φ)
        ≤ Module.finrank ℂ (F × Fin 2 → ℂ) := Submodule.finrank_le _
      _ = Fintype.card (F × Fin 2) := Module.finrank_pi ℂ
      _ = 2 * F.card := by rw [Fintype.card_prod, Fintype.card_coe, Fintype.card_fin, mul_comm]
  change Module.finrank ℂ S - 2 * F.card ≤ Module.finrank ℂ (LinearMap.ker φ)
  omega

/-- Lower bound on `minMax` from a finite excluded set `F` with `2 * F.card < j` and `M ≤ q²` outside `F`. -/
lemma le_minMax_of_excluded_modes {ε : Coordinates → ℝ} {c : ℝ}
    (hε : PermittivityWithin ε c) {k : Coordinates} {j : ℕ}
    {F : Finset Mode} (hnz : ∀ m ∈ F, qVec k m ≠ 0) (hcard : 2 * F.card < j)
    {M : ℝ} (hM : ∀ m, m ∉ F → M ≤ qNormSq k m) :
    M / c ≤ minMax ε k j := by
  refine le_minMax_of_forall_subspace hε fun S hS hfin hrank => ?_
  have hker_pos : 0 < Module.finrank ℂ (LinearMap.ker ((transCoordMap k F).comp S.subtype)) := by
    have := finrank_vanishing_ge (k := k) (F := F) (S := S)
    omega
  have hnt : Nontrivial (LinearMap.ker ((transCoordMap k F).comp S.subtype)) := by
    by_contra h
    rw [not_nontrivial_iff_subsingleton] at h
    have := Module.finrank_zero_of_subsingleton (R := ℂ)
      (M := LinearMap.ker ((transCoordMap k F).comp S.subtype))
    omega
  obtain ⟨⟨⟨h, hhS⟩, hker⟩, hne⟩ := exists_ne (0 : LinearMap.ker ((transCoordMap k F).comp S.subtype))
  have hh0 : h ≠ 0 := fun h0 => hne (Subtype.ext (Subtype.ext h0))
  have hvan : ∀ m ∈ F, h m = 0 :=
    (mem_ker_transCoordMap_iff hnz (hS hhS)).mp hker
  refine ⟨h, hhS, hh0, le_rayleigh_of_min_qNormSq hε (hS hhS) hh0 ?_⟩
  intro m hm
  apply hM m
  intro hmF
  exact Finsupp.mem_support_iff.mp hm (hvan m hmF)

/-! ### Section 3: Reciprocal map `B`, FCC lattice `D_3`, point group `O_h` (order 48) & IBZ reduction -/

def B_R (q : Fin 3 → ℝ) : Fin 3 → ℝ :=
  ![q 1 + q 2, q 0 + q 2, q 0 + q 1]

noncomputable def B_R_inv (v : Fin 3 → ℝ) : Fin 3 → ℝ :=
  ![(-v 0 + v 1 + v 2) / 2, (v 0 - v 1 + v 2) / 2, (v 0 + v 1 - v 2) / 2]

def B_Z (m : Mode) : Fin 3 → ℤ :=
  ![m 1 + m 2, m 0 + m 2, m 0 + m 1]

def B_Z_inv (d : Fin 3 → ℤ) : Mode :=
  ![(-d 0 + d 1 + d 2) / 2, (d 0 - d 1 + d 2) / 2, (d 0 + d 1 - d 2) / 2]

def isD3 (d : Fin 3 → ℤ) : Prop := (d 0 + d 1 + d 2) % 2 = 0

lemma B_R_B_R_inv (v : Fin 3 → ℝ) : B_R (B_R_inv v) = v := by
  ext i; fin_cases i <;> simp [B_R, B_R_inv] <;> ring

lemma B_R_inv_B_R (q : Fin 3 → ℝ) : B_R_inv (B_R q) = q := by
  ext i; fin_cases i <;> simp [B_R, B_R_inv] <;> ring

lemma B_R_add (q1 q2 : Fin 3 → ℝ) : B_R (q1 + q2) = B_R q1 + B_R q2 := by
  ext i; fin_cases i <;> simp [B_R] <;> ring

lemma B_R_of_int (m : Mode) : B_R (fun i => (m i : ℝ)) = fun i => ((B_Z m i : ℤ) : ℝ) := by
  ext i; fin_cases i <;> simp [B_R, B_Z]

lemma qVec_eq_B_R (k : Coordinates) (m : Mode) :
    qVec k m = B_R k + fun i => ((B_Z m i : ℤ) : ℝ) := by
  ext i; fin_cases i <;> simp [qVec, B_R, B_Z] <;> ring

lemma B_Z_isD3 (m : Mode) : isD3 (B_Z m) := by
  simp [isD3, B_Z]; omega

lemma B_Z_B_Z_inv {d : Fin 3 → ℤ} (hd : isD3 d) : B_Z (B_Z_inv d) = d := by
  unfold isD3 at hd
  ext i; fin_cases i <;> simp [B_Z, B_Z_inv] <;> omega

lemma B_Z_inv_B_Z (m : Mode) : B_Z_inv (B_Z m) = m := by
  ext i; fin_cases i <;> simp [B_Z, B_Z_inv] <;> omega

lemma B_Z_sub (m n : Mode) : B_Z (m - n) = B_Z m - B_Z n := by
  ext i; fin_cases i <;> simp [B_Z] <;> ring

lemma B_Z_inv_sub {d1 d2 : Fin 3 → ℤ} (h1 : isD3 d1) (h2 : isD3 d2) :
    B_Z_inv (d1 - d2) = B_Z_inv d1 - B_Z_inv d2 := by
  unfold isD3 at h1 h2
  ext i; fin_cases i <;> simp [B_Z_inv] <;> omega

lemma B_Z_inv_inj {d1 d2 : Fin 3 → ℤ} (h1 : isD3 d1) (h2 : isD3 d2)
    (heq : B_Z_inv d1 = B_Z_inv d2) : d1 = d2 := by
  have := congr_arg B_Z heq
  rwa [B_Z_B_Z_inv h1, B_Z_B_Z_inv h2] at this

lemma isD3_sub {d1 d2 : Fin 3 → ℤ} (h1 : isD3 d1) (h2 : isD3 d2) : isD3 (d1 - d2) := by
  unfold isD3 at *
  simp only [Pi.sub_apply]
  omega

/-- Elements of the cubic point group `O_h` (order 48): permutation of coordinates + sign flips. -/
abbrev OhElem := Equiv.Perm (Fin 3) × (Fin 3 → Bool)

def ohActR (g : OhElem) (v : Fin 3 → ℝ) : Fin 3 → ℝ :=
  fun i => (if g.2 i then (-1 : ℝ) else 1) * v (g.1 i)

def ohActZ (g : OhElem) (d : Fin 3 → ℤ) : Fin 3 → ℤ :=
  fun i => (if g.2 i then (-1 : ℤ) else 1) * d (g.1 i)

def ohOne : OhElem := (1, fun _ => false)

def ohMul (g1 g2 : OhElem) : OhElem :=
  (g1.1.trans g2.1, fun i => xor (g1.2 i) (g2.2 (g1.1 i)))

def ohInv (g : OhElem) : OhElem :=
  (g.1.symm, fun i => g.2 (g.1.symm i))

lemma ohCard : Fintype.card OhElem = 48 := by decide

lemma ohActR_add (g : OhElem) (u v : Fin 3 → ℝ) :
    ohActR g (u + v) = ohActR g u + ohActR g v := by
  ext i; simp [ohActR, mul_add]

lemma ohActR_of_int (g : OhElem) (d : Fin 3 → ℤ) :
    ohActR g (fun i => (d i : ℝ)) = fun i => ((ohActZ g d i : ℤ) : ℝ) := by
  ext i; simp only [ohActR, ohActZ]; cases g.2 i <;> simp

lemma ohActZ_sub (g : OhElem) (d1 d2 : Fin 3 → ℤ) :
    ohActZ g (d1 - d2) = ohActZ g d1 - ohActZ g d2 := by
  ext i; simp [ohActZ, mul_sub]

lemma ohActZ_mul (g1 g2 : OhElem) (d : Fin 3 → ℤ) :
    ohActZ (ohMul g1 g2) d = ohActZ g1 (ohActZ g2 d) := by
  ext i
  simp only [ohActZ, ohMul, Equiv.trans_apply]
  by_cases h1 : g1.2 i = true <;> by_cases h2 : g2.2 (g1.1 i) = true <;> simp [h1, h2]

lemma ohActR_mul (g1 g2 : OhElem) (v : Fin 3 → ℝ) :
    ohActR (ohMul g1 g2) v = ohActR g1 (ohActR g2 v) := by
  ext i
  simp only [ohActR, ohMul, Equiv.trans_apply]
  by_cases h1 : g1.2 i = true <;> by_cases h2 : g2.2 (g1.1 i) = true <;> simp [h1, h2]

lemma ohActZ_one (d : Fin 3 → ℤ) : ohActZ ohOne d = d := by
  ext i; simp [ohActZ, ohOne]

lemma ohActZ_inv_left (g : OhElem) (d : Fin 3 → ℤ) :
    ohActZ (ohInv g) (ohActZ g d) = d := by
  ext i
  simp only [ohActZ, ohInv, Equiv.apply_symm_apply]
  by_cases h : g.2 (g.1.symm i) = true <;> simp [h]

lemma ohActZ_inv_right (g : OhElem) (d : Fin 3 → ℤ) :
    ohActZ g (ohActZ (ohInv g) d) = d := by
  ext i
  simp only [ohActZ, ohInv, Equiv.symm_apply_apply]
  by_cases h : g.2 i = true <;> simp [h]

lemma ohActR_inv_right (g : OhElem) (v : Fin 3 → ℝ) :
    ohActR g (ohActR (ohInv g) v) = v := by
  ext i
  simp only [ohActR, ohInv, Equiv.symm_apply_apply]
  by_cases h : g.2 i = true <;> simp [h]

lemma ohMul_inv_left (g : OhElem) : ohMul (ohInv g) g = ohOne := by
  ext i
  · simp [ohMul, ohInv, ohOne]
  · simp only [ohMul, ohInv, ohOne, Bool.xor_self]

lemma ohMul_inv_right (g : OhElem) : ohMul g (ohInv g) = ohOne := by
  ext i
  · simp [ohMul, ohInv, ohOne]
  · simp only [ohMul, ohInv, ohOne, Equiv.symm_apply_apply, Bool.xor_self]

lemma ohMul_assoc (g1 g2 g3 : OhElem) :
    ohMul (ohMul g1 g2) g3 = ohMul g1 (ohMul g2 g3) := by
  ext i
  · simp [ohMul]
  · simp only [ohMul, Equiv.trans_apply, Bool.xor_assoc]

lemma ohMul_one_left (g : OhElem) : ohMul ohOne g = g := by
  ext i
  · simp [ohMul, ohOne]
  · simp [ohMul, ohOne]

lemma ohActR_dot (g : OhElem) (u v : Fin 3 → ℝ) :
    dotR (ohActR g u) (ohActR g v) = dotR u v := by
  simp only [dotR, ohActR]
  have h1 : ∀ i : Fin 3,
      ((if g.2 i then (-1 : ℝ) else 1) * u (g.1 i)) *
        ((if g.2 i then (-1 : ℝ) else 1) * v (g.1 i)) = u (g.1 i) * v (g.1 i) := by
    intro i; cases h : g.2 i <;> simp
  simp_rw [h1]
  exact Equiv.sum_comp g.1 (fun i => u i * v i)

lemma ohActR_normSq (g : OhElem) (u : Fin 3 → ℝ) :
    normSqR (ohActR g u) = normSqR u := by
  rw [← dotR_self, ← dotR_self, ohActR_dot]

lemma isD3_ohActZ (g : OhElem) {d : Fin 3 → ℤ} (hd : isD3 d) : isD3 (ohActZ g d) := by
  unfold isD3 at *
  have hpt : ∀ i : Fin 3, (ohActZ g d i) % 2 = (d (g.1 i)) % 2 := by
    intro i; simp only [ohActZ]; by_cases h : g.2 i = true <;> simp [h]
  have hperm : ∑ i : Fin 3, d (g.1 i) = ∑ i : Fin 3, d i := Equiv.sum_comp g.1 d
  simp only [Fin.sum_univ_three] at hperm
  have h0 := hpt 0; have h1 := hpt 1; have h2 := hpt 2
  omega

def ohOrbitZ (d : Fin 3 → ℤ) : Finset (Fin 3 → ℤ) :=
  Finset.univ.image (fun g : OhElem => ohActZ g d)

/-- Exact orbit-averaging identity over `O_h` (order 48):
`|Orb(d)| * ∑_{g ∈ O_h} F(g·d) = 48 * ∑_{d' ∈ Orb(d)} F(d')`. -/
lemma oh_orbit_average (d : Fin 3 → ℤ) (F : (Fin 3 → ℤ) → ℝ) :
    ((ohOrbitZ d).card : ℝ) * ∑ g : OhElem, F (ohActZ g d) =
      48 * ∑ d' ∈ ohOrbitZ d, F d' := by
  let stab : Finset OhElem := Finset.univ.filter (fun g => ohActZ g d = d)
  have hfiber_card : ∀ d' ∈ ohOrbitZ d,
      (Finset.univ.filter (fun g : OhElem => ohActZ g d = d')).card = stab.card := by
    intro d' hd'
    rcases Finset.mem_image.mp hd' with ⟨g0, _, rfl⟩
    refine Finset.card_bij (fun g _ => ohMul (ohInv g0) g) ?_ ?_ ?_
    · intro g hg
      simp only [stab, Finset.mem_filter, Finset.mem_univ, true_and] at hg ⊢
      rw [ohActZ_mul, hg, ohActZ_inv_left]
    · intro g1 _ g2 _ heq
      have h1 := congr_arg (ohMul g0) heq
      rw [← ohMul_assoc, ← ohMul_assoc, ohMul_inv_right, ohMul_one_left, ohMul_one_left] at h1
      exact h1
    · intro h hh
      simp only [stab, Finset.mem_filter, Finset.mem_univ, true_and] at hh
      refine ⟨ohMul g0 h, ?_, ?_⟩
      · simp only [Finset.mem_filter, Finset.mem_univ, true_and]
        rw [ohActZ_mul, hh]
      · rw [← ohMul_assoc, ohMul_inv_left, ohMul_one_left]
  have hsum : ∑ g : OhElem, F (ohActZ g d) = (stab.card : ℝ) * ∑ d' ∈ ohOrbitZ d, F d' := by
    rw [← Finset.sum_fiberwise_of_maps_to
      (g := fun g : OhElem => ohActZ g d)
      (fun g _ => Finset.mem_image_of_mem _ (Finset.mem_univ g))]
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun d' hd' => ?_
    have hconst : ∑ g ∈ Finset.univ.filter (fun g : OhElem => ohActZ g d = d'), F (ohActZ g d) =
        ∑ _g ∈ Finset.univ.filter (fun g : OhElem => ohActZ g d = d'), F d' := by
      refine Finset.sum_congr rfl fun g hg => ?_
      rw [(Finset.mem_filter.mp hg).2]
    rw [hconst, Finset.sum_const, hfiber_card d' hd', nsmul_eq_mul]
  have hcard48 : (ohOrbitZ d).card * stab.card = 48 := by
    have h1 := Finset.card_eq_sum_card_fiberwise
      (f := fun g : OhElem => ohActZ g d) (s := Finset.univ) (t := ohOrbitZ d)
      (fun g _ => Finset.mem_image_of_mem _ (Finset.mem_univ g))
    rw [Finset.card_univ, ohCard] at h1
    rw [Finset.sum_congr rfl hfiber_card, Finset.sum_const, smul_eq_mul] at h1
    exact h1.symm
  rw [hsum, ← mul_assoc]
  congr 1
  exact_mod_cast hcard48

/-- Canonical `O_h` orbit representative of an integer vector: sorted descending absolute values. -/
def sort3Desc (a b c : ℕ) : ℕ × ℕ × ℕ :=
  if a ≥ b then
    if c ≥ a then (c, a, b) else if c ≥ b then (a, c, b) else (a, b, c)
  else
    if c ≥ b then (c, b, a) else if c ≥ a then (b, c, a) else (b, a, c)

def orbRepZ (d : Fin 3 → ℤ) : ℕ × ℕ × ℕ :=
  sort3Desc (d 0).natAbs (d 1).natAbs (d 2).natAbs

def repToVec (r : ℕ × ℕ × ℕ) : Fin 3 → ℤ :=
  ![(r.1 : ℤ), (r.2.1 : ℤ), (r.2.2 : ℤ)]

lemma exists_ohActZ_eq_repToVec (d : Fin 3 → ℤ) :
    ∃ g : OhElem, ohActZ g d = repToVec (orbRepZ d) := by
  let sgn : Fin 3 → Bool := fun i => decide (d i < 0)
  let g_abs : OhElem := (1, sgn)
  have h_abs : ∀ i : Fin 3, ohActZ g_abs d i = ((d i).natAbs : ℤ) := by
    intro i
    simp only [ohActZ, g_abs, sgn, Equiv.Perm.one_apply]
    by_cases hlt : d i < 0
    · simp only [hlt, decide_true, ↓reduceIte]; omega
    · simp only [hlt, decide_false, Bool.false_eq_true, ↓reduceIte]; omega
  let a := (d 0).natAbs; let b := (d 1).natAbs; let c := (d 2).natAbs
  have hperm : ∃ σ : Equiv.Perm (Fin 3),
      (fun i => ((d (σ i)).natAbs : ℤ)) = repToVec (sort3Desc a b c) := by
    unfold sort3Desc
    by_cases hab : a ≥ b
    · simp only [hab, ↓reduceIte]
      by_cases hca : c ≥ a
      · refine ⟨Equiv.swap 0 2 * Equiv.swap 1 2, ?_⟩
        ext i; fin_cases i <;> simp [repToVec, a, b, c, hca, Equiv.swap_apply_def]
      · simp only [hca, ↓reduceIte]
        by_cases hcb : c ≥ b
        · refine ⟨Equiv.swap 1 2, ?_⟩
          ext i; fin_cases i <;> simp [repToVec, a, b, c, hcb, Equiv.swap_apply_def]
        · refine ⟨1, ?_⟩
          ext i; fin_cases i <;> simp [repToVec, a, b, c, hcb]
    · simp only [hab, ↓reduceIte]
      by_cases hcb : c ≥ b
      · refine ⟨Equiv.swap 0 2, ?_⟩
        ext i; fin_cases i <;> simp [repToVec, a, b, c, hcb, Equiv.swap_apply_def]
      · simp only [hcb, ↓reduceIte]
        by_cases hca : c ≥ a
        · refine ⟨Equiv.swap 0 1 * Equiv.swap 1 2, ?_⟩
          ext i; fin_cases i <;> simp [repToVec, a, b, c, hca, Equiv.swap_apply_def]
        · refine ⟨Equiv.swap 0 1, ?_⟩
          ext i; fin_cases i <;> simp [repToVec, a, b, c, hca, Equiv.swap_apply_def]
  rcases hperm with ⟨σ, hσ⟩
  refine ⟨ohMul (σ, fun _ => false) g_abs, ?_⟩
  rw [ohActZ_mul]
  ext i
  have h1 : ohActZ (σ, fun _ => false) (ohActZ g_abs d) i = ohActZ g_abs d (σ i) := by
    simp [ohActZ]
  rw [h1, h_abs]
  exact congr_fun hσ i

lemma ohOrbitZ_eq_of_mem {d1 d2 : Fin 3 → ℤ} (h : d2 ∈ ohOrbitZ d1) :
    ohOrbitZ d2 = ohOrbitZ d1 := by
  rcases Finset.mem_image.mp h with ⟨g0, _, rfl⟩
  ext x
  simp only [ohOrbitZ, Finset.mem_image, Finset.mem_univ, true_and]
  constructor
  · rintro ⟨g, rfl⟩
    exact ⟨ohMul g g0, ohActZ_mul g g0 d1⟩
  · rintro ⟨g, rfl⟩
    refine ⟨ohMul g (ohInv g0), ?_⟩
    rw [ohActZ_mul, ohActZ_inv_left]

lemma ohOrbitZ_eq_rep (d : Fin 3 → ℤ) :
    ohOrbitZ d = ohOrbitZ (repToVec (orbRepZ d)) := by
  rcases exists_ohActZ_eq_repToVec d with ⟨g, hg⟩
  have hmem : repToVec (orbRepZ d) ∈ ohOrbitZ d :=
    Finset.mem_image.mpr ⟨g, Finset.mem_univ g, hg⟩
  exact (ohOrbitZ_eq_of_mem hmem).symm

lemma sort3Desc_swap01 (a b c : ℕ) : sort3Desc b a c = sort3Desc a b c := by
  unfold sort3Desc
  by_cases h1 : b ≥ a <;> by_cases h2 : a ≥ b <;>
    by_cases h3 : c ≥ b <;> by_cases h4 : c ≥ a <;>
    simp [h1, h2, h3, h4] <;>
    omega

lemma sort3Desc_swap12 (a b c : ℕ) : sort3Desc a c b = sort3Desc a b c := by
  unfold sort3Desc
  by_cases h1 : a ≥ c <;> by_cases h2 : a ≥ b <;>
    by_cases h3 : b ≥ a <;> by_cases h4 : b ≥ c <;>
    by_cases h5 : c ≥ a <;> by_cases h6 : c ≥ b <;>
    simp [h1, h2, h3, h4, h5, h6] <;>
    omega

lemma orbRepZ_ohActZ (g : OhElem) (d : Fin 3 → ℤ) :
    orbRepZ (ohActZ g d) = orbRepZ d := by
  have hnat : ∀ i : Fin 3, (ohActZ g d i).natAbs = (d (g.1 i)).natAbs := by
    intro i; simp only [ohActZ]; by_cases h : g.2 i = true <;> simp [h]
  unfold orbRepZ
  rw [hnat 0, hnat 1, hnat 2]
  have hperm : ∀ σ : Equiv.Perm (Fin 3), ∀ x : Fin 3 → ℕ,
      sort3Desc (x (σ 0)) (x (σ 1)) (x (σ 2)) = sort3Desc (x 0) (x 1) (x 2) := by
    intro σ x
    have h6 : σ = 1 ∨ σ = Equiv.swap 0 1 ∨ σ = Equiv.swap 0 2 ∨ σ = Equiv.swap 1 2 ∨
        σ = Equiv.swap 0 1 * Equiv.swap 1 2 ∨ σ = Equiv.swap 1 2 * Equiv.swap 0 1 := by
      revert σ; decide
    rcases h6 with rfl | rfl | rfl | rfl | rfl | rfl
    · rfl
    · simpa [Equiv.swap_apply_def] using sort3Desc_swap01 (x 0) (x 1) (x 2)
    · have h := (sort3Desc_swap12 (x 0) (x 1) (x 2)).symm.trans
        ((sort3Desc_swap01 (x 0) (x 2) (x 1)).symm.trans (sort3Desc_swap12 (x 2) (x 0) (x 1)).symm)
      simpa [Equiv.swap_apply_def] using h.symm
    · simpa [Equiv.swap_apply_def] using sort3Desc_swap12 (x 0) (x 1) (x 2)
    · have h := (sort3Desc_swap01 (x 0) (x 1) (x 2)).symm.trans (sort3Desc_swap12 (x 1) (x 0) (x 2)).symm
      simpa [Equiv.swap_apply_def] using h.symm
    · have h := (sort3Desc_swap12 (x 0) (x 1) (x 2)).symm.trans (sort3Desc_swap01 (x 0) (x 2) (x 1)).symm
      simpa [Equiv.swap_apply_def] using h.symm
  exact hperm g.1 (fun i => (d i).natAbs)

lemma ohOrbitZ_disjoint_of_ne_rep {r1 r2 : ℕ × ℕ × ℕ}
    (hr1 : orbRepZ (repToVec r1) = r1) (hr2 : orbRepZ (repToVec r2) = r2) (hne : r1 ≠ r2) :
    Disjoint (ohOrbitZ (repToVec r1)) (ohOrbitZ (repToVec r2)) := by
  rw [Finset.disjoint_left]
  intro d hd1 hd2
  rcases Finset.mem_image.mp hd1 with ⟨g1, _, rfl⟩
  rcases Finset.mem_image.mp hd2 with ⟨g2, _, h2⟩
  have h1 := orbRepZ_ohActZ g1 (repToVec r1)
  have h2' := orbRepZ_ohActZ g2 (repToVec r2)
  rw [h2] at h2'
  rw [hr1] at h1; rw [hr2] at h2'
  exact hne (h1.symm.trans h2')

/-! Irreducible Brillouin Zone (IBZ) of BCC: `0 ≤ v 2 ≤ v 1 ≤ v 0` and `v 0 + v 1 ≤ 1`. -/

def ibz (v : Fin 3 → ℝ) : Prop :=
  0 ≤ v 2 ∧ v 2 ≤ v 1 ∧ v 1 ≤ v 0 ∧ v 0 + v 1 ≤ 1

lemma exists_ohActR_nonneg_sorted (v : Fin 3 → ℝ) :
    ∃ g : OhElem, 0 ≤ ohActR g v 2 ∧ ohActR g v 2 ≤ ohActR g v 1 ∧ ohActR g v 1 ≤ ohActR g v 0 ∧
      ∀ i, |ohActR g v i| = |v (g.1 i)| := by
  let g_abs : OhElem := (1, fun i => decide (v i < 0))
  have h_abs : ∀ i, ohActR g_abs v i = |v i| := by
    intro i; simp only [ohActR, g_abs, Equiv.Perm.one_apply]
    by_cases hlt : v i < 0
    · simp [hlt, abs_of_neg hlt]
    · simp [hlt, abs_of_nonneg (not_lt.mp hlt)]
  set a := |v 0|; set b := |v 1|; set c := |v 2|
  have hperm : ∃ σ : Equiv.Perm (Fin 3),
      |v (σ 2)| ≤ |v (σ 1)| ∧ |v (σ 1)| ≤ |v (σ 0)| := by
    by_cases hab : b ≤ a
    · by_cases hca : a ≤ c
      · exact ⟨Equiv.swap 0 2 * Equiv.swap 1 2, by simp [Equiv.swap_apply_def]; exact ⟨hab, hca⟩⟩
      · by_cases hcb : b ≤ c
        · exact ⟨Equiv.swap 1 2, by simp [Equiv.swap_apply_def]; exact ⟨hcb, le_of_not_ge hca⟩⟩
        · exact ⟨1, by simp; exact ⟨le_of_not_ge hcb, hab⟩⟩
    · by_cases hcb : b ≤ c
      · exact ⟨Equiv.swap 0 2, by simp [Equiv.swap_apply_def]; exact ⟨le_of_not_ge hab, hcb⟩⟩
      · by_cases hca : a ≤ c
        · exact ⟨Equiv.swap 0 1 * Equiv.swap 1 2, by simp [Equiv.swap_apply_def]; exact ⟨hca, le_of_not_ge hcb⟩⟩
        · exact ⟨Equiv.swap 0 1, by simp [Equiv.swap_apply_def]; exact ⟨le_of_not_ge hca, le_of_not_ge hab⟩⟩
  rcases hperm with ⟨σ, h1, h2⟩
  refine ⟨ohMul (σ, fun _ => false) g_abs, ?_, ?_, ?_, ?_⟩
  · rw [ohActR_mul]
    have hx : ohActR (σ, fun _ => false) (ohActR g_abs v) 2 = ohActR g_abs v (σ 2) := by simp [ohActR]
    rw [hx, h_abs]; exact abs_nonneg _
  · rw [ohActR_mul]
    have hx1 : ohActR (σ, fun _ => false) (ohActR g_abs v) 2 = ohActR g_abs v (σ 2) := by simp [ohActR]
    have hx2 : ohActR (σ, fun _ => false) (ohActR g_abs v) 1 = ohActR g_abs v (σ 1) := by simp [ohActR]
    rw [hx1, hx2, h_abs, h_abs]; exact h1
  · rw [ohActR_mul]
    have hx1 : ohActR (σ, fun _ => false) (ohActR g_abs v) 1 = ohActR g_abs v (σ 1) := by simp [ohActR]
    have hx2 : ohActR (σ, fun _ => false) (ohActR g_abs v) 0 = ohActR g_abs v (σ 0) := by simp [ohActR]
    rw [hx1, hx2, h_abs, h_abs]; exact h2
  · intro i
    rw [ohActR_mul]
    have hx : ohActR (σ, fun _ => false) (ohActR g_abs v) i = ohActR g_abs v (σ i) := by simp [ohActR]
    rw [hx, h_abs, abs_abs]
    rfl

/-- Every `v ∈ ℝ³` can be mapped into the BCC IBZ by a `D_3` lattice translation and an `O_h` symmetry. -/
lemma exists_ibz_rep (v : Fin 3 → ℝ) :
    ∃ (g : OhElem) (d : Fin 3 → ℤ), isD3 d ∧ ibz (ohActR g (v + fun i => (d i : ℝ))) := by
  -- Step 1: shift into [-1, 1]^3 using 2ℤ³ ⊂ D_3
  let d1 : Fin 3 → ℤ := fun i => -2 * ⌊(v i + 1) / 2⌋
  have hd1_D3 : isD3 d1 := by unfold isD3; simp only [d1]; omega
  let v1 : Fin 3 → ℝ := v + fun i => (d1 i : ℝ)
  have hv1_abs : ∀ i, |v1 i| ≤ 1 := by
    intro i
    simp only [v1, d1, Pi.add_apply, Int.cast_mul, Int.cast_neg, Int.cast_ofNat]
    have hlo := Int.floor_le ((v i + 1) / 2)
    have hhi := Int.lt_floor_add_one ((v i + 1) / 2)
    rw [abs_le]
    constructor <;> linarith
  -- Step 2: make nonnegative and sorted descending via g1 ∈ O_h
  obtain ⟨g1, h0, h21, h10, habs⟩ := exists_ohActR_nonneg_sorted v1
  let w := ohActR g1 v1
  have hw_le1 : ∀ i, w i ≤ 1 := by
    intro i
    have := habs i
    have hle := hv1_abs (g1.1 i)
    have hw_nn : 0 ≤ w i := by
      change 0 ≤ ohActR g1 v1 i
      fin_cases i <;> dsimp <;> linarith
    rw [abs_of_nonneg hw_nn] at this
    linarith
  by_cases hsum : w 0 + w 1 ≤ 1
  · exact ⟨g1, d1, hd1_D3, h0, h21, h10, hsum⟩
  · -- Step 3: subtract (1, 1, 0) ∈ D_3, take abs and re-sort!
    let e110 : Fin 3 → ℤ := ![-1, -1, 0]
    have he110 : isD3 e110 := by unfold isD3; simp [e110]
    let w' : Fin 3 → ℝ := w + fun i => (e110 i : ℝ)
    obtain ⟨g2, h0', h21', h10', habs'⟩ := exists_ohActR_nonneg_sorted w'
    have hw'_abs : |w' 0| = 1 - w 0 ∧ |w' 1| = 1 - w 1 ∧ |w' 2| = w 2 := by
      have h0le := hw_le1 0; have h1le := hw_le1 1
      refine ⟨?_, ?_, ?_⟩
      · simp only [w', e110, Pi.add_apply]; norm_num
        rw [abs_of_nonpos (by linarith)]; ring
      · simp only [w', e110, Pi.add_apply]; norm_num
        rw [abs_of_nonpos (by linarith)]; ring
      · simp only [w', e110, Pi.add_apply]; norm_num
        exact h0
    have hpair : ∀ i j : Fin 3, i ≠ j → |w' i| + |w' j| ≤ 1 := by
      intro i j hij
      fin_cases i <;> fin_cases j <;> simp_all <;> linarith
    have hsum' : ohActR g2 w' 0 + ohActR g2 w' 1 ≤ 1 := by
      have ha0 : ohActR g2 w' 0 = |w' (g2.1 0)| := by
        rw [← habs' 0, abs_of_nonneg (by linarith)]
      have ha1 : ohActR g2 w' 1 = |w' (g2.1 1)| := by
        rw [← habs' 1, abs_of_nonneg (by linarith)]
      rw [ha0, ha1]
      exact hpair (g2.1 0) (g2.1 1) (g2.1.injective.ne (by decide))
    let d2 : Fin 3 → ℤ := d1 + ohActZ (ohInv g1) e110
    have hd2_D3 : isD3 d2 := by
      have h1 := hd1_D3; have h2 := isD3_ohActZ (ohInv g1) he110
      unfold isD3 at *; simp only [d2, Pi.add_apply]; omega
    refine ⟨ohMul g2 g1, d2, hd2_D3, ?_⟩
    have heq : ohActR (ohMul g2 g1) (v + fun i => (d2 i : ℝ)) = ohActR g2 w' := by
      rw [ohActR_mul]
      congr 1
      have hvec : v + (fun i => (d2 i : ℝ)) = v1 + ohActR (ohInv g1) (fun i => (e110 i : ℝ)) := by
        ext i
        simp only [d2, v1, Pi.add_apply, Int.cast_add, ohActR_of_int]
        ring
      rw [hvec, ohActR_add, ohActR_inv_right]
    rw [heq]
    exact ⟨h0', h21', h10', hsum'⟩

/-! ### Section 4: Part A — Certified empty-lattice bound `emptyLatticeBound < √(9/8)` -/

inductive BTree where
  | P : BTree
  | L : Nat → BTree
  | S0 : BTree → BTree → BTree
  | S1 : BTree → BTree → BTree
  | S2 : BTree → BTree → BTree

def d3UpN : List (Nat × Nat × Nat) :=
  [(4,4,4), (3,3,4), (3,4,3), (3,4,5), (3,5,4), (4,3,3), (4,3,5), (4,5,3), (4,5,5), (5,3,4), (5,4,3), (5,4,5), (5,5,4), (2,4,4), (4,2,4), (4,4,2), (4,4,6), (4,6,4), (6,4,4), (2,3,3), (2,3,5), (2,5,3), (2,5,5), (3,2,3), (3,2,5), (3,3,2), (3,3,6), (3,5,2), (3,5,6), (3,6,3), (3,6,5), (5,2,3), (5,2,5), (5,3,2), (5,3,6), (5,5,2), (5,5,6), (5,6,3), (5,6,5), (6,3,3), (6,3,5), (6,5,3), (6,5,5), (2,2,4), (2,4,2), (2,4,6), (2,6,4), (4,2,2), (4,2,6), (4,6,2), (4,6,6), (6,2,4), (6,4,2), (6,4,6), (6,6,4), (1,3,4), (1,4,3), (1,4,5), (1,5,4), (3,1,4), (3,4,1), (3,4,7), (3,7,4), (4,1,3), (4,1,5), (4,3,1), (4,3,7), (4,5,1), (4,5,7), (4,7,3), (4,7,5), (5,1,4), (5,4,1), (5,4,7), (5,7,4), (7,3,4), (7,4,3), (7,4,5), (7,5,4), (2,2,2), (2,2,6), (2,6,2), (2,6,6), (6,2,2), (6,2,6), (6,6,2), (6,6,6), (1,2,3), (1,2,5), (1,3,2), (1,3,6), (1,5,2), (1,5,6), (1,6,3), (1,6,5), (2,1,3), (2,1,5), (2,3,1), (2,3,7), (2,5,1), (2,5,7), (2,7,3), (2,7,5), (3,1,2), (3,1,6), (3,2,1), (3,2,7), (3,6,1), (3,6,7), (3,7,2), (3,7,6), (5,1,2), (5,1,6), (5,2,1), (5,2,7), (5,6,1), (5,6,7), (5,7,2), (5,7,6), (6,1,3), (6,1,5), (6,3,1), (6,3,7), (6,5,1), (6,5,7), (6,7,3), (6,7,5), (7,2,3), (7,2,5), (7,3,2), (7,3,6), (7,5,2), (7,5,6), (7,6,3), (7,6,5), (0,4,4), (4,0,4), (4,4,0), (4,4,8), (4,8,4), (8,4,4), (0,3,3), (0,3,5), (0,5,3), (0,5,5), (1,1,4), (1,4,1), (1,4,7), (1,7,4), (3,0,3), (3,0,5), (3,3,0), (3,3,8), (3,5,0), (3,5,8), (3,8,3), (3,8,5), (4,1,1), (4,1,7), (4,7,1), (4,7,7), (5,0,3), (5,0,5), (5,3,0), (5,3,8), (5,5,0), (5,5,8), (5,8,3), (5,8,5), (7,1,4), (7,4,1), (7,4,7), (7,7,4), (8,3,3), (8,3,5), (8,5,3), (8,5,5)]

def d3LoN : List (Nat × Nat × Nat) :=
  [(4,4,4), (3,3,4), (3,4,3), (3,4,5), (3,5,4), (4,3,3), (4,3,5), (4,5,3), (4,5,5), (5,3,4), (5,4,3), (5,4,5), (5,5,4), (2,4,4), (4,2,4), (4,4,2), (4,4,6), (4,6,4), (6,4,4), (2,3,3), (2,3,5), (2,5,3), (2,5,5), (3,2,3), (3,2,5), (3,3,2), (3,3,6), (3,5,2), (3,5,6), (3,6,3), (3,6,5), (5,2,3), (5,2,5), (5,3,2), (5,3,6), (5,5,2), (5,5,6), (5,6,3), (5,6,5), (6,3,3), (6,3,5), (6,5,3), (6,5,5), (2,2,4), (2,4,2), (2,4,6), (2,6,4), (4,2,2), (4,2,6), (4,6,2), (4,6,6), (6,2,4), (6,4,2), (6,4,6), (6,6,4), (1,3,4), (1,4,3), (1,4,5), (1,5,4), (3,1,4), (3,4,1), (3,4,7), (3,7,4), (4,1,3), (4,1,5), (4,3,1), (4,3,7), (4,5,1), (4,5,7), (4,7,3), (4,7,5), (5,1,4), (5,4,1), (5,4,7), (5,7,4), (7,3,4), (7,4,3), (7,4,5), (7,5,4), (2,2,2), (2,2,6), (2,6,2), (2,6,6), (6,2,2), (6,2,6), (6,6,2), (6,6,6), (1,2,3), (1,2,5), (1,3,2), (1,3,6), (1,5,2), (1,5,6), (1,6,3), (1,6,5), (2,1,3), (2,1,5), (2,3,1), (2,3,7), (2,5,1), (2,5,7), (2,7,3), (2,7,5), (3,1,2), (3,1,6), (3,2,1), (3,2,7), (3,6,1), (3,6,7), (3,7,2), (3,7,6), (5,1,2), (5,1,6), (5,2,1), (5,2,7), (5,6,1), (5,6,7), (5,7,2), (5,7,6), (6,1,3), (6,1,5), (6,3,1), (6,3,7), (6,5,1), (6,5,7), (6,7,3), (6,7,5), (7,2,3), (7,2,5), (7,3,2), (7,3,6), (7,5,2), (7,5,6), (7,6,3), (7,6,5), (0,4,4), (4,0,4), (4,4,0), (4,4,8), (4,8,4), (8,4,4)]

def upTree : BTree := (.S0 (.S0 (.S1 (.S2 (.S0 (.S1 (.S2 (.S0 (.L 665435) (.S1 (.L 672640) (.L 672640))) (.L 659392)) (.S2 (.L 659392) (.S0 .P (.S1 (.L 672640) .P)))) (.S1 (.S2 (.L 659392) (.S0 (.L 665435) (.L 665435))) (.S2 (.S0 (.L 665435) (.L 665435)) (.L 659392)))) (.S0 (.S1 .P (.S2 (.S0 .P (.L 665435)) .P)) (.S1 .P (.S2 (.S0 (.S1 .P (.S2 (.L 682087) .P)) (.S1 .P (.S2 (.L 682087) .P))) .P)))) (.S2 (.S0 .P (.S1 (.S2 (.S0 .P (.S1 (.L 672640) .P)) (.S0 .P (.S1 (.L 672640) .P))) .P)) (.S0 .P (.S1 (.S2 (.S0 .P (.S1 (.S2 (.S0 .P (.S1 (.L 688807) .P)) (.S0 .P (.S1 .P .P))) .P)) (.S0 .P (.S1 .P .P))) .P)))) (.S1 (.S2 (.S0 (.S1 (.S2 (.S0 (.S1 (.L 672640) (.L 672640)) (.S1 (.L 672640) (.L 672640))) (.S0 (.L 665435) (.S1 .P (.S2 (.L 682087) .P)))) (.S2 (.S0 (.L 665435) (.S1 (.L 672640) (.L 672640))) (.S0 (.L 665435) (.S1 (.S2 (.L 682087) (.S0 (.L 685157) (.L 685157))) (.S2 (.S0 (.L 685157) (.L 685157)) (.S0 (.L 685157) (.S1 (.S2 (.L 693579) (.S0 (.L 695126) (.S1 .P (.S2 (.L 699361) .P)))) (.S2 (.S0 (.L 695126) (.S1 (.L 696963) (.L 696963))) (.S0 (.L 695126) (.S1 (.S2 (.L 699361) (.L 699361)) (.L 696963))))))))))) (.S1 (.S2 (.S0 (.L 665435) (.S1 (.L 672640) (.S2 (.L 682087) (.L 682087)))) (.S0 (.S1 .P (.L 672640)) (.S1 .P (.S2 (.L 682087) .P)))) (.S2 (.S0 (.S1 (.L 672640) (.L 672640)) (.S1 (.L 672640) (.S2 (.L 682087) (.L 682087)))) (.S0 (.S1 (.S2 (.L 682087) (.L 682087)) (.S2 (.L 682087) (.S0 (.S1 (.S2 (.S0 (.L 695126) (.S1 (.L 696963) (.L 696963))) (.L 693579)) (.S2 (.L 693579) (.L 693579))) (.L 685157)))) (.S1 (.S2 (.L 682087) (.L 682087)) (.S2 (.L 682087) (.L 682087))))))) (.S0 (.S1 .P (.S2 (.S0 (.S1 .P (.S2 (.S0 (.L 685157) (.S1 .P (.S2 (.L 693579) .P))) .P)) (.S1 .P (.S2 (.S0 (.S1 .P (.S2 (.S0 (.L 695126) (.S1 .P (.S2 (.L 699361) .P))) .P)) (.S1 .P (.S2 (.S0 (.S1 .P (.L 696963)) (.L 695126)) .P))) .P))) .P)) (.S1 .P (.S2 (.S0 (.S1 .P (.S2 (.S0 (.S1 .P (.L 688807)) (.L 685157)) .P)) (.S1 .P (.L 672640))) .P)))) (.S2 (.S0 (.S1 (.S2 (.L 659392) (.S0 (.S1 (.S2 (.S0 (.L 685157) (.S1 (.L 688807) (.L 688807))) (.S0 (.L 685157) (.S1 (.L 688807) (.S2 (.S0 (.L 695126) (.S1 (.L 696963) (.L 696963))) (.S0 (.L 695126) (.S1 (.L 696963) (.S2 (.S0 (.L 700137) (.S1 (.L 701059) (.L 701059))) (.S0 (.L 700137) (.S1 (.L 701059) (.L 701059)))))))))) (.S2 (.L 682087) (.S0 .P (.S1 (.S2 (.L 693579) (.S0 .P (.L 695126))) .P)))) (.S1 (.S2 (.L 682087) (.S0 (.S1 (.S2 (.S0 (.L 695126) (.S1 (.L 696963) (.L 696963))) (.S0 (.L 695126) (.S1 (.L 696963) (.S2 (.S0 (.L 700137) (.L 700137)) (.L 699361))))) (.S2 (.L 693579) (.S0 (.S1 (.S2 (.S0 (.L 700137) (.S1 (.L 701059) (.L 701059))) (.S0 (.L 700137) (.L 700137))) (.S2 (.L 699361) (.L 699361))) (.L 695126)))) (.S1 (.S2 (.L 693579) (.S0 (.S1 (.S2 (.L 699361) (.L 699361)) (.L 696963)) (.L 695126))) (.S2 (.L 693579) (.S0 (.S1 (.L 696963) (.L 696963)) (.L 695126)))))) (.S2 (.L 682087) (.S0 (.S1 (.S2 (.L 693579) (.L 693579)) (.L 688807)) (.L 685157)))))) (.S2 (.S0 .P (.S1 (.L 672640) .P)) (.S0 .P (.S1 (.L 672640) .P)))) (.S1 (.S2 (.S0 (.L 665435) (.L 665435)) (.S0 (.S1 (.S2 (.L 682087) (.S0 (.S1 (.S2 (.L 693579) (.L 693579)) (.L 688807)) (.L 685157))) (.L 672640)) (.S1 (.L 672640) (.L 672640)))) (.S2 (.L 659392) (.S0 (.L 665435) (.L 665435))))) (.S0 (.S1 (.S2 (.S0 (.S1 (.S2 (.S0 (.S1 (.L 688807) (.S2 (.L 693579) (.S0 .P (.S1 (.L 696963) .P)))) (.S1 (.S2 (.L 693579) (.S0 (.L 695126) (.S1 .P (.S2 (.L 699361) .P)))) (.S2 (.S0 (.L 695126) (.S1 (.L 696963) (.S2 (.S0 (.L 700137) (.L 700137)) (.L 699361)))) (.S0 (.S1 (.L 696963) (.S2 (.L 699361) (.L 699361))) (.S1 (.S2 (.L 699361) (.L 699361)) (.S2 (.L 699361) (.L 699361))))))) (.S0 (.S1 .P (.S2 (.S0 .P (.S1 .P .P)) .P)) (.S1 .P (.S2 (.S0 (.S1 .P (.L 696963)) (.L 695126)) .P)))) (.S2 (.S0 .P (.S1 (.S2 (.S0 .P (.L 695126)) (.S0 .P (.L 695126))) .P)) (.S0 .P (.L 685157)))) (.S1 (.S2 (.S0 (.S1 (.S2 (.S0 (.L 695126) (.S1 (.S2 (.L 699361) (.L 699361)) (.L 696963))) (.S0 (.S1 .P (.S2 (.L 699361) .P)) (.L 695126))) (.S2 (.S0 (.S1 (.S2 (.L 699361) (.L 699361)) (.L 696963)) (.L 695126)) (.S0 (.S1 (.L 696963) (.L 696963)) (.L 695126)))) (.S1 (.L 688807) (.S2 (.L 693579) (.L 693579)))) (.S0 (.S1 .P (.L 688807)) (.L 685157))) (.S2 (.S0 (.S1 (.S2 (.S0 (.S1 (.L 696963) (.L 696963)) (.L 695126)) (.L 693579)) (.L 688807)) (.L 685157)) (.L 682087)))) (.S0 (.S1 .P (.L 672640)) (.L 665435))) (.S2 (.S0 .P (.L 665435)) (.L 659392))) (.S1 (.S2 (.S0 (.S1 (.S2 (.S0 (.S1 (.L 688807) (.L 688807)) (.L 685157)) (.L 682087)) (.L 672640)) (.L 665435)) (.L 659392)) (.L 640881)))))) (.S0 (.S1 (.S2 (.S0 (.S1 (.S2 (.S0 (.S1 (.S2 (.L 682087) (.L 682087)) (.S2 (.L 682087) (.L 682087))) (.S1 (.S2 (.S0 (.S1 (.L 688807) (.L 688807)) (.S1 (.L 688807) (.L 688807))) (.L 682087)) (.S2 (.L 682087) (.L 682087)))) (.S0 (.S1 .P (.L 672640)) (.S1 .P (.S2 (.L 682087) .P)))) (.S2 (.S0 (.S1 (.S2 (.S0 (.L 685157) (.L 685157)) (.L 682087)) (.S2 (.L 682087) (.L 682087))) (.S1 (.S2 (.L 682087) (.L 682087)) (.S2 (.L 682087) (.L 682087)))) (.S0 (.S1 (.L 672640) (.L 672640)) (.L 665435)))) (.S1 (.S2 (.S0 (.S1 (.L 672640) (.L 672640)) (.L 665435)) (.S0 (.S1 .P (.S2 (.L 682087) .P)) (.S1 .P (.L 672640)))) (.S2 (.S0 (.S1 (.L 672640) (.S2 (.L 682087) (.L 682087))) (.S1 (.L 672640) (.L 672640))) (.L 659392)))) (.S0 (.S1 .P (.S2 (.L 659392) .P)) (.S1 .P (.S2 (.S0 (.S1 .P (.L 672640)) (.S1 .P (.L 672640))) .P)))) (.S2 (.S0 (.S1 (.S2 (.S0 (.L 665435) (.L 665435)) (.L 659392)) (.S2 (.L 659392) (.L 659392))) (.S1 (.S2 (.S0 (.L 665435) (.L 665435)) (.S0 (.S1 (.L 672640) (.L 672640)) (.S1 (.L 672640) (.L 672640)))) (.S2 (.S0 (.L 665435) .P) (.L 659392)))) (.S0 (.S1 (.S2 (.L 659392) (.L 659392)) (.L 640881)) (.S1 (.S2 (.L 659392) (.L 659392)) (.S2 (.L 659392) (.L 659392)))))) (.S1 (.S2 (.S0 (.S1 (.S2 (.L 659392) (.S0 (.L 665435) (.L 665435))) (.S2 (.S0 (.L 665435) (.L 665435)) (.L 659392))) (.S1 (.S2 (.L 659392) (.L 659392)) (.S2 (.L 659392) (.S0 (.L 665435) .P)))) (.S0 (.S1 .P (.S2 (.L 659392) .P)) (.S1 .P (.S2 (.S0 (.S1 .P .P) .P) .P)))) (.S2 (.S0 (.S1 (.S2 (.S0 (.S1 (.L 672640) .P) .P) (.L 659392)) .P) .P) (.S0 (.S1 (.S2 (.S0 (.L 665435) .P) (.L 659392)) .P) .P)))))

def loTree : BTree := (.S0 (.S0 (.S1 (.S2 (.S0 (.S1 (.S2 (.S0 (.S1 (.S2 (.L 653320) (.L 653320)) (.S2 (.L 653320) (.L 653320))) (.S1 (.S2 (.L 653320) (.L 653320)) (.L 662631))) (.S0 (.S1 .P (.L 662631)) (.L 669821))) (.S2 (.S0 .P (.L 669821)) (.S0 .P (.L 669821)))) (.S1 (.S2 (.S0 (.S1 (.S2 (.L 653320) (.L 653320)) (.L 662631)) (.S1 (.L 662631) (.L 662631))) (.S0 (.S1 .P (.L 662631)) (.S1 .P (.L 662631)))) (.S2 (.S0 (.S1 (.L 662631) (.L 662631)) (.S1 (.L 662631) (.L 662631))) (.L 675912)))) (.S0 (.S1 .P (.S2 (.S0 .P (.S1 .P .P)) .P)) (.S1 .P (.S2 (.L 675912) .P)))) (.S2 (.S0 .P (.S1 (.S2 (.S0 .P (.L 669821)) (.L 675912)) .P)) (.S0 .P (.S1 (.S2 (.L 675912) (.L 675912)) .P)))) (.S1 (.S2 (.S0 (.S1 (.S2 (.L 675912) (.S0 (.S1 .P (.L 662631)) (.L 669821))) (.S2 (.S0 (.S1 (.L 662631) (.L 662631)) (.L 669821)) (.L 675912))) (.S1 (.S2 (.L 675912) (.S0 (.S1 .P (.L 662631)) (.L 669821))) (.S2 (.S0 (.S1 (.L 662631) (.L 662631)) (.L 669821)) (.L 675912)))) (.S0 (.S1 .P (.S2 (.L 675912) .P)) (.S1 .P (.S2 (.L 675912) .P)))) (.S2 (.S0 (.S1 (.S2 (.L 675912) (.L 675912)) (.S2 (.S0 .P (.L 669821)) (.L 675912))) (.S1 (.S2 (.S0 (.L 669821) (.L 669821)) (.L 675912)) (.S2 (.S0 (.L 669821) (.S1 (.S2 (.L 653320) (.L 653320)) (.S2 (.L 653320) (.L 653320)))) (.S0 (.S1 (.L 662631) (.L 662631)) (.S1 (.L 662631) (.L 662631)))))) (.S0 (.S1 (.S2 (.L 675912) (.S0 (.L 669821) (.S1 .P (.S2 (.L 653320) .P)))) (.S2 (.S0 .P (.S1 (.L 662631) .P)) (.S0 .P (.S1 (.S2 (.S0 .P (.S1 (.S2 (.L 642168) (.L 642168)) .P)) (.S0 .P (.S1 .P .P))) .P)))) (.S1 (.S2 (.S0 (.L 669821) (.S1 (.L 662631) (.S2 (.L 653320) (.S0 (.S1 (.L 646776) (.S2 (.L 642168) (.S0 (.L 640681) (.S1 (.L 638920) (.L 638920))))) (.S1 (.S2 (.L 642168) (.L 642168)) (.S2 (.L 642168) (.L 642168))))))) (.S0 (.S1 .P (.S2 (.S0 (.S1 .P (.S2 (.L 642168) .P)) (.S1 .P (.S2 (.L 642168) .P))) .P)) (.S1 .P (.S2 (.S0 (.S1 .P (.S2 (.L 642168) .P)) (.S1 .P (.S2 (.S0 (.S1 .P (.L 638920)) (.L 640681)) .P))) .P)))) (.S2 (.S0 (.S1 (.S2 (.L 653320) (.S0 (.S1 (.L 646776) (.L 646776)) (.S1 (.L 646776) (.S2 (.S0 (.L 640681) (.S1 (.L 638920) (.S2 (.L 636628) (.L 636628)))) (.S0 (.S1 (.S2 (.L 636628) (.S0 (.L 635888) (.L 635888))) (.L 638920)) (.S1 (.L 638920) (.L 638920))))))) (.S2 (.S0 .P (.S1 (.L 646776) .P)) (.S0 .P (.S1 (.S2 (.L 642168) (.S0 .P (.S1 (.S2 (.L 636628) (.L 636628)) .P))) .P)))) (.S1 (.S2 (.S0 (.L 650322) (.L 650322)) (.S0 (.S1 (.S2 (.L 642168) (.L 642168)) (.S2 (.L 642168) (.S0 (.S1 (.L 638920) (.S2 (.L 636628) (.L 636628))) (.S1 (.L 638920) (.S2 (.L 636628) (.L 636628)))))) (.S1 (.S2 (.L 642168) (.S0 (.S1 (.L 638920) (.L 638920)) (.L 640681))) (.S2 (.L 642168) (.S0 (.S1 (.L 638920) (.L 638920)) (.L 640681)))))) (.S2 (.S0 (.S1 (.S2 (.S0 (.L 640681) (.L 640681)) (.L 642168)) (.L 646776)) (.L 650322)) (.S0 (.S1 (.S2 (.L 642168) (.S0 (.S1 (.S2 (.L 636628) (.L 636628)) (.L 638920)) (.L 640681))) (.S2 (.S0 .P (.S1 (.L 638920) .P)) (.L 642168))) (.S1 (.S2 (.S0 (.L 640681) (.L 640681)) (.L 642168)) (.L 646776)))))) (.S0 (.S1 (.S2 (.S0 (.S1 (.S2 (.S0 (.L 640681) (.S1 (.L 638920) (.S2 (.L 636628) (.S0 (.L 635888) (.S1 (.L 635010) (.S2 (.L 633867) (.L 633867))))))) (.S0 (.S1 .P (.S2 (.L 636628) .P)) (.S1 .P (.S2 (.S0 (.S1 .P (.L 635010)) (.L 635888)) .P)))) (.S2 (.S0 .P (.S1 (.S2 (.L 636628) (.S0 .P (.L 635888))) .P)) (.S0 .P (.L 640681)))) (.S1 (.S2 (.S0 (.S1 (.S2 (.L 636628) (.L 636628)) (.S2 (.L 636628) (.S0 (.S1 (.L 635010) (.L 635010)) (.L 635888)))) (.S1 (.L 638920) (.S2 (.S0 (.L 635888) (.L 635888)) (.L 636628)))) (.S0 (.S1 .P (.L 638920)) (.L 640681))) (.S2 (.S0 (.S1 (.S2 (.S0 (.L 635888) (.L 635888)) (.L 636628)) (.L 638920)) (.L 640681)) (.L 642168)))) (.S0 (.S1 .P (.L 646776)) (.L 650322))) (.S2 (.S0 .P (.L 650322)) (.L 653320))) (.S1 (.S2 (.S0 (.S1 (.S2 (.S0 (.S1 (.S2 (.L 636628) (.L 636628)) (.L 638920)) (.L 640681)) (.L 642168)) (.L 646776)) (.L 650322)) (.L 653320)) (.L 662631))))))))) (.S0 (.S1 (.S2 (.S0 (.S1 (.S2 (.L 675912) (.L 675912)) (.S2 (.L 675912) (.L 675912))) (.S1 (.S2 (.S0 (.L 669821) (.S1 (.L 662631) (.L 662631))) (.S0 (.L 669821) (.L 669821))) (.S2 (.S0 (.L 669821) (.L 669821)) (.S0 (.L 669821) (.S1 (.L 662631) (.L 662631)))))) (.S0 (.S1 .P (.S2 (.S0 (.L 669821) (.S1 .P (.L 662631))) .P)) (.S1 .P (.S2 (.L 675912) .P)))) (.S2 (.S0 (.S1 (.S2 (.S0 (.L 669821) (.S1 (.L 662631) (.S2 (.L 653320) (.L 653320)))) (.S0 (.L 669821) (.S1 (.L 662631) (.L 662631)))) (.S2 (.S0 (.S1 (.S2 (.S0 (.L 650322) (.L 650322)) (.L 653320)) (.L 662631)) (.S1 (.S2 (.L 653320) (.S0 (.L 650322) (.L 650322))) (.S2 (.S0 (.L 650322) .P) (.L 653320)))) (.S0 (.S1 (.L 662631) (.S2 (.L 653320) (.L 653320))) (.S1 (.L 662631) (.L 662631))))) (.S1 (.S2 (.S0 (.S1 (.L 662631) (.S2 (.S0 (.L 650322) (.L 650322)) (.L 653320))) (.S1 (.L 662631) (.L 662631))) (.L 675912)) (.S2 (.S0 (.S1 (.S2 (.L 653320) (.L 653320)) .P) .P) (.S0 (.S1 (.L 662631) .P) .P)))) (.S0 (.S1 (.S2 (.S0 (.S1 (.S2 (.L 653320) (.L 653320)) (.S2 (.L 653320) (.L 653320))) (.S1 (.S2 (.L 653320) (.L 653320)) (.S2 (.L 653320) (.S0 (.L 650322) (.L 650322))))) (.S0 (.S1 .P (.S2 (.S0 (.S1 .P (.S2 (.S0 (.L 640681) (.L 640681)) .P)) (.S1 .P (.L 646776))) .P)) (.S1 .P (.S2 (.L 653320) .P)))) (.S2 (.S0 (.S1 (.S2 (.S0 (.L 650322) (.S1 (.L 646776) (.L 646776))) (.S0 (.S1 (.S2 (.L 642168) (.S0 (.L 640681) (.L 640681))) (.S2 (.L 642168) (.L 642168))) (.S1 (.S2 (.L 642168) (.L 642168)) (.L 646776)))) (.S2 (.S0 (.S1 (.L 646776) (.L 646776)) (.L 650322)) (.L 653320))) (.S1 (.S2 (.L 653320) (.L 653320)) (.S2 (.S0 (.S1 (.L 646776) .P) .P) (.S0 (.S1 (.L 646776) .P) .P)))) (.L 675912))) (.S1 (.S2 (.S0 (.S1 (.S2 (.L 653320) (.L 653320)) (.S2 (.L 653320) (.L 653320))) (.S1 (.L 662631) (.S2 (.L 653320) (.L 653320)))) (.S0 (.S1 .P (.S2 (.S0 (.S1 .P (.L 646776)) (.L 650322)) .P)) (.S1 .P (.S2 (.L 653320) .P)))) (.S2 (.S0 (.S1 (.S2 (.L 653320) (.S0 (.S1 (.L 646776) .P) .P)) .P) .P) (.S0 (.S1 (.S2 (.L 653320) (.S0 (.S1 .P .P) .P)) .P) .P)))))) (.S1 (.S2 (.S0 (.S1 (.S2 (.S0 (.S1 (.L 662631) (.S2 (.L 653320) (.L 653320))) (.S1 (.S2 (.S0 (.L 650322) (.L 650322)) (.L 653320)) (.S2 (.L 653320) (.L 653320)))) (.S0 (.S1 .P (.L 662631)) (.S1 .P (.S2 (.L 653320) .P)))) (.S2 (.S0 (.S1 (.S2 (.L 653320) (.L 653320)) (.L 662631)) (.S1 (.S2 (.L 653320) (.L 653320)) (.S2 (.L 653320) (.L 653320)))) (.S0 (.S1 (.S2 (.L 653320) (.L 653320)) (.L 662631)) (.S1 (.S2 (.L 653320) (.L 653320)) (.S2 (.L 653320) (.L 653320)))))) (.S1 (.S2 (.L 675912) (.S0 (.S1 .P (.S2 (.L 653320) .P)) (.S1 .P (.S2 (.L 653320) .P)))) (.S2 (.S0 (.S1 (.S2 (.L 653320) (.L 653320)) .P) .P) (.S0 (.S1 (.S2 (.L 653320) (.L 653320)) .P) .P)))) (.S0 (.S1 .P (.S2 (.S0 (.S1 .P (.L 662631)) (.S1 .P (.L 662631))) .P)) (.S1 .P (.S2 (.S0 (.L 669821) .P) .P)))) (.S2 (.S0 (.S1 (.S2 (.S0 (.L 669821) .P) (.S0 (.S1 (.L 662631) .P) .P)) .P) .P) (.S0 (.S1 (.S2 (.L 675912) (.S0 (.L 669821) .P)) .P) .P)))))

def d3ZeroUpN : List (ℕ × ℕ × ℕ) :=
  [(1,3,4), (1,4,3), (1,4,5), (1,5,4), (2,2,4), (2,3,3), (2,3,5), (2,4,2), (2,4,4), (2,4,6), (2,5,3), (2,5,5), (2,6,4), (3,1,4), (3,2,3), (3,2,5), (3,3,2), (3,3,4), (3,3,6), (3,4,1), (3,4,3), (3,4,5), (3,4,7), (3,5,2), (3,5,4), (3,5,6), (3,6,3), (3,6,5), (3,7,4), (4,1,3), (4,1,5), (4,2,2), (4,2,4), (4,2,6), (4,3,1), (4,3,3), (4,3,5), (4,3,7), (4,4,2), (4,4,6), (4,5,1), (4,5,3), (4,5,5), (4,5,7), (4,6,2), (4,6,4), (4,6,6), (4,7,3), (4,7,5), (5,1,4), (5,2,3), (5,2,5), (5,3,2), (5,3,4), (5,3,6), (5,4,1), (5,4,3), (5,4,5), (5,4,7), (5,5,2), (5,5,4), (5,5,6), (5,6,3), (5,6,5), (5,7,4), (6,2,4), (6,3,3), (6,3,5), (6,4,2), (6,4,4), (6,4,6), (6,5,3), (6,5,5), (6,6,4), (7,3,4), (7,4,3), (7,4,5), (7,5,4)]

def d3ZeroLoN : List (ℕ × ℕ × ℕ) :=
  [(2,2,4), (2,3,3), (2,3,5), (2,4,2), (2,4,4), (2,4,6), (2,5,3), (2,5,5), (2,6,4), (3,2,3), (3,2,5), (3,3,2), (3,3,4), (3,3,6), (3,4,3), (3,4,5), (3,5,2), (3,5,4), (3,5,6), (3,6,3), (3,6,5), (4,2,2), (4,2,4), (4,2,6), (4,3,3), (4,3,5), (4,4,2), (4,4,6), (4,5,3), (4,5,5), (4,6,2), (4,6,4), (4,6,6), (5,2,3), (5,2,5), (5,3,2), (5,3,4), (5,3,6), (5,4,3), (5,4,5), (5,5,2), (5,5,4), (5,5,6), (5,6,3), (5,6,5), (6,2,4), (6,3,3), (6,3,5), (6,4,2), (6,4,4), (6,4,6), (6,5,3), (6,5,5), (6,6,4)]


@[inline] def diffSq (a b : Nat) : Nat :=
  let d := if a ≥ b then a - b else b - a
  d * d

def countLe (c0 c1 c2 T : Nat) : List (Nat × Nat × Nat) → Nat → Bool
  | [], acc => acc ≥ 68
  | (e0, e1, e2) :: rest, acc =>
    let sq := diffSq (c0 + 256 * e0) 1024 + diffSq (c1 + 256 * e1) 1024 + diffSq (c2 + 256 * e2) 1024
    if sq ≤ T then
      if acc + 1 ≥ 68 then true else countLe c0 c1 c2 T rest (acc + 1)
    else countLe c0 c1 c2 T rest acc

def countLt (c0 c1 c2 T : Nat) : List (Nat × Nat × Nat) → Nat → Bool
  | [], acc => acc ≤ 68
  | (e0, e1, e2) :: rest, acc =>
    let sq := diffSq (c0 + 256 * e0) 1024 + diffSq (c1 + 256 * e1) 1024 + diffSq (c2 + 256 * e2) 1024
    if sq < T then
      if acc + 1 > 68 then false else countLt c0 c1 c2 T rest (acc + 1)
    else countLt c0 c1 c2 T rest acc

def checkUpTree (a0 b0 a1 b1 a2 b2 : Nat) : BTree → Bool
  | .P => b0 < a1 || b1 < a2 || a0 + a1 > 128
  | .L T =>
    let r0 := b0 - a0; let r1 := b1 - a1; let r2 := b2 - a2
    let rsq := r0 * r0 + r1 * r1 + r2 * r2
    let lhs := 25 * (T + rsq)
    let rhs := 269 * 65536
    lhs ≤ rhs && 2500 * T * rsq ≤ (rhs - lhs) * (rhs - lhs) &&
      countLe (a0 + b0) (a1 + b1) (a2 + b2) T d3UpN 0
  | .S0 l r =>
    let m := (a0 + b0) / 2
    2 * m == a0 + b0 && checkUpTree a0 m a1 b1 a2 b2 l && checkUpTree m b0 a1 b1 a2 b2 r
  | .S1 l r =>
    let m := (a1 + b1) / 2
    2 * m == a1 + b1 && checkUpTree a0 b0 a1 m a2 b2 l && checkUpTree a0 b0 m b1 a2 b2 r
  | .S2 l r =>
    let m := (a2 + b2) / 2
    2 * m == a2 + b2 && checkUpTree a0 b0 a1 b1 a2 m l && checkUpTree a0 b0 a1 b1 m b2 r

def checkLoTree (a0 b0 a1 b1 a2 b2 : Nat) : BTree → Bool
  | .P => b0 < a1 || b1 < a2 || a0 + a1 > 128
  | .L T =>
    let r0 := b0 - a0; let r1 := b1 - a1; let r2 := b2 - a2
    let rsq := r0 * r0 + r1 * r1 + r2 * r2
    let lhs := 100 * T
    let rhs := 963 * 65536 + 100 * rsq
    rhs ≤ lhs && 385200 * 65536 * rsq ≤ (lhs - rhs) * (lhs - rhs) &&
      countLt (a0 + b0) (a1 + b1) (a2 + b2) T d3LoN 0
  | .S0 l r =>
    let m := (a0 + b0) / 2
    2 * m == a0 + b0 && checkLoTree a0 m a1 b1 a2 b2 l && checkLoTree m b0 a1 b1 a2 b2 r
  | .S1 l r =>
    let m := (a1 + b1) / 2
    2 * m == a1 + b1 && checkLoTree a0 b0 a1 m a2 b2 l && checkLoTree a0 b0 m b1 a2 b2 r
  | .S2 l r =>
    let m := (a2 + b2) / 2
    2 * m == a2 + b2 && checkLoTree a0 b0 a1 b1 a2 m l && checkLoTree a0 b0 a1 b1 m b2 r

lemma upTree_ok : checkUpTree 0 128 0 64 0 64 upTree = true := by decide +kernel
lemma loTree_ok : checkLoTree 0 128 0 64 0 64 loTree = true := by decide +kernel

lemma d3UpN_nodup : d3UpN.Nodup := by decide +kernel
lemma d3UpN_even : d3UpN.all (fun e => (e.1 + e.2.1 + e.2.2) % 2 == 0) = true := by decide +kernel
lemma d3LoN_nodup : d3LoN.Nodup := by decide +kernel
lemma d3LoN_even : d3LoN.all (fun e => (e.1 + e.2.1 + e.2.2) % 2 == 0) = true := by decide +kernel

lemma d3LoN_complete :
    ∀ e0 e1 e2 : Fin 9,
      (e0.val + e1.val + e2.val) % 2 = 0 →
      diffSq e0.val 4 + diffSq e1.val 4 + diffSq e2.val 4 < 18 →
      (e0.val, e1.val, e2.val) ∈ d3LoN := by
  decide +kernel

lemma d3ZeroUpN_ok :
    d3ZeroUpN.Nodup ∧ 69 ≤ d3ZeroUpN.length ∧
      d3ZeroUpN.all (fun e =>
        (e.1 + e.2.1 + e.2.2) % 2 == 0 &&
        0 < diffSq e.1 4 + diffSq e.2.1 4 + diffSq e.2.2 4 &&
        diffSq e.1 4 + diffSq e.2.1 4 + diffSq e.2.2 4 ≤ 10) = true := by
  decide +kernel

lemma d3ZeroLoN_ok :
    d3ZeroLoN.Nodup ∧ d3ZeroLoN.length = 54 ∧
      d3ZeroLoN.all (fun e =>
        (e.1 + e.2.1 + e.2.2) % 2 == 0 &&
        0 < diffSq e.1 4 + diffSq e.2.1 4 + diffSq e.2.2 4) = true := by
  decide +kernel

lemma d3ZeroLoN_complete :
    ∀ e0 e1 e2 : Fin 9,
      (e0.val + e1.val + e2.val) % 2 = 0 →
      0 < diffSq e0.val 4 + diffSq e1.val 4 + diffSq e2.val 4 →
      diffSq e0.val 4 + diffSq e1.val 4 + diffSq e2.val 4 < 10 →
      (e0.val, e1.val, e2.val) ∈ d3ZeroLoN := by
  decide +kernel

def decodeD3 (e : ℕ × ℕ × ℕ) : Fin 3 → ℤ :=
  ![(e.1 : ℤ) - 4, (e.2.1 : ℤ) - 4, (e.2.2 : ℤ) - 4]

lemma decodeD3_inj : Function.Injective decodeD3 := by
  intro ⟨a0, a1, a2⟩ ⟨b0, b1, b2⟩ h
  have h0 := congr_fun h 0
  have h1 := congr_fun h 1
  have h2 := congr_fun h 2
  simp only [decodeD3, Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_two,
    Matrix.head_cons, Matrix.tail_cons] at h0 h1 h2
  simp only [Prod.mk.injEq]
  omega

lemma decodeD3_isD3 {e : ℕ × ℕ × ℕ} (he : (e.1 + e.2.1 + e.2.2) % 2 = 0) :
    isD3 (decodeD3 e) := by
  unfold isD3 decodeD3
  simp only [Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_two,
    Matrix.head_cons, Matrix.tail_cons]
  omega

lemma diffSq_cast_real (a b : ℕ) :
    ((diffSq a b : ℕ) : ℝ) = ((a : ℝ) - (b : ℝ)) ^ 2 := by
  unfold diffSq
  by_cases h : a ≥ b
  · simp only [h, ↓reduceIte, Nat.cast_mul, Nat.cast_sub h]; ring
  · have hle : a ≤ b := Nat.le_of_not_ge h
    simp only [h, ↓reduceIte, Nat.cast_mul, Nat.cast_sub hle]; ring

lemma diffSq_cast_int (a b : ℕ) :
    ((diffSq a b : ℕ) : ℤ) = ((a : ℤ) - (b : ℤ)) ^ 2 := by
  unfold diffSq
  by_cases h : a ≥ b
  · simp only [h, ↓reduceIte, Nat.cast_mul, Nat.cast_sub h]; ring
  · have hle : a ≤ b := Nat.le_of_not_ge h
    simp only [h, ↓reduceIte, Nat.cast_mul, Nat.cast_sub hle]; ring

lemma countLe_sound (c0 c1 c2 T : ℕ) :
    ∀ (l : List (ℕ × ℕ × ℕ)) (acc : ℕ),
      countLe c0 c1 c2 T l acc = true →
      68 ≤ (l.filter (fun e => decide (diffSq (c0 + 256 * e.1) 1024 +
        diffSq (c1 + 256 * e.2.1) 1024 + diffSq (c2 + 256 * e.2.2) 1024 ≤ T))).length + acc
  | [], acc, h => by
    simp only [countLe, ge_iff_le, decide_eq_true_eq] at h
    simpa using h
  | e :: rest, acc, h => by
    simp only [countLe, ge_iff_le] at h
    set sq := diffSq (c0 + 256 * e.1) 1024 + diffSq (c1 + 256 * e.2.1) 1024 +
      diffSq (c2 + 256 * e.2.2) 1024
    by_cases hle : sq ≤ T
    · simp only [hle, ↓reduceIte] at h
      have hdec : decide (sq ≤ T) = true := decide_eq_true hle
      rw [List.filter_cons, show decide (diffSq (c0 + 256 * e.1) 1024 +
        diffSq (c1 + 256 * e.2.1) 1024 + diffSq (c2 + 256 * e.2.2) 1024 ≤ T) = true from hdec]
      simp only [↓reduceIte, List.length_cons]
      by_cases h68 : acc + 1 ≥ 68
      · omega
      · simp only [h68, ↓reduceIte] at h
        have ih := countLe_sound c0 c1 c2 T rest (acc + 1) h
        omega
    · simp only [hle, ↓reduceIte] at h
      have hdec : decide (sq ≤ T) = false := decide_eq_false hle
      rw [List.filter_cons, show decide (diffSq (c0 + 256 * e.1) 1024 +
        diffSq (c1 + 256 * e.2.1) 1024 + diffSq (c2 + 256 * e.2.2) 1024 ≤ T) = false from hdec]
      simp only [Bool.false_eq_true, ↓reduceIte]
      exact countLe_sound c0 c1 c2 T rest acc h

lemma countLt_sound (c0 c1 c2 T : ℕ) :
    ∀ (l : List (ℕ × ℕ × ℕ)) (acc : ℕ),
      countLt c0 c1 c2 T l acc = true →
      (l.filter (fun e => decide (diffSq (c0 + 256 * e.1) 1024 +
        diffSq (c1 + 256 * e.2.1) 1024 + diffSq (c2 + 256 * e.2.2) 1024 < T))).length + acc ≤ 68
  | [], acc, h => by
    simp only [countLt, decide_eq_true_eq] at h
    simpa using h
  | e :: rest, acc, h => by
    simp only [countLt] at h
    set sq := diffSq (c0 + 256 * e.1) 1024 + diffSq (c1 + 256 * e.2.1) 1024 +
      diffSq (c2 + 256 * e.2.2) 1024
    by_cases hlt : sq < T
    · simp only [hlt, ↓reduceIte] at h
      have hdec : decide (sq < T) = true := decide_eq_true hlt
      rw [List.filter_cons, show decide (diffSq (c0 + 256 * e.1) 1024 +
        diffSq (c1 + 256 * e.2.1) 1024 + diffSq (c2 + 256 * e.2.2) 1024 < T) = true from hdec]
      simp only [↓reduceIte, List.length_cons]
      by_cases h68 : acc + 1 > 68
      · simp [h68] at h
      · simp only [h68, ↓reduceIte] at h
        have ih := countLt_sound c0 c1 c2 T rest (acc + 1) h
        omega
    · simp only [hlt, ↓reduceIte] at h
      have hdec : decide (sq < T) = false := decide_eq_false hlt
      rw [List.filter_cons, show decide (diffSq (c0 + 256 * e.1) 1024 +
        diffSq (c1 + 256 * e.2.1) 1024 + diffSq (c2 + 256 * e.2.2) 1024 < T) = false from hdec]
      simp only [Bool.false_eq_true, ↓reduceIte]
      exact countLt_sound c0 c1 c2 T rest acc h

/-- Real 3D Cauchy-Schwarz inequality `(∑ x_i y_i)² ≤ (∑ x_i²)(∑ y_i²)`. -/
lemma dotR_sq_le (x y : Fin 3 → ℝ) :
    (dotR x y) ^ 2 ≤ normSqR x * normSqR y := by
  simp only [dotR, normSqR, Fin.sum_univ_three]
  nlinarith [sq_nonneg (x 0 * y 1 - x 1 * y 0),
             sq_nonneg (x 0 * y 2 - x 2 * y 0),
             sq_nonneg (x 1 * y 2 - x 2 * y 1)]

lemma inBox_dist_sq {a0 b0 a1 b1 a2 b2 : ℕ} {v : Fin 3 → ℝ}
    (h0l : (a0 : ℝ) ≤ 128 * v 0) (h0r : 128 * v 0 ≤ (b0 : ℝ))
    (h1l : (a1 : ℝ) ≤ 128 * v 1) (h1r : 128 * v 1 ≤ (b1 : ℝ))
    (h2l : (a2 : ℝ) ≤ 128 * v 2) (h2r : 128 * v 2 ≤ (b2 : ℝ)) :
    normSqR (fun i => 256 * v i - ![(a0 + b0 : ℝ), (a1 + b1 : ℝ), (a2 + b2 : ℝ)] i) ≤
      (((b0 - a0) * (b0 - a0) + (b1 - a1) * (b1 - a1) + (b2 - a2) * (b2 - a2) : ℕ) : ℝ) := by
  have ha0 : a0 ≤ b0 := by exact_mod_cast (le_trans h0l h0r)
  have ha1 : a1 ≤ b1 := by exact_mod_cast (le_trans h1l h1r)
  have ha2 : a2 ≤ b2 := by exact_mod_cast (le_trans h2l h2r)
  simp only [normSqR, Fin.sum_univ_three, Matrix.cons_val_zero, Matrix.cons_val_one,
    Matrix.cons_val_two, Matrix.head_cons, Matrix.tail_cons, Nat.cast_add, Nat.cast_mul,
    Nat.cast_sub ha0, Nat.cast_sub ha1, Nat.cast_sub ha2]
  have s0 : (256 * v 0 - ((a0 : ℝ) + b0)) ^ 2 ≤ ((b0 : ℝ) - a0) ^ 2 := by nlinarith
  have s1 : (256 * v 1 - ((a1 : ℝ) + b1)) ^ 2 ≤ ((b1 : ℝ) - a1) ^ 2 := by nlinarith
  have s2 : (256 * v 2 - ((a2 : ℝ) + b2)) ^ 2 ≤ ((b2 : ℝ) - a2) ^ 2 := by nlinarith
  nlinarith

lemma checkUpTree_sound (t : BTree) :
    ∀ (a0 b0 a1 b1 a2 b2 : ℕ) (v : Fin 3 → ℝ),
      ibz v →
      (a0 : ℝ) ≤ 128 * v 0 → 128 * v 0 ≤ (b0 : ℝ) →
      (a1 : ℝ) ≤ 128 * v 1 → 128 * v 1 ≤ (b1 : ℝ) →
      (a2 : ℝ) ≤ 128 * v 2 → 128 * v 2 ≤ (b2 : ℝ) →
      checkUpTree a0 b0 a1 b1 a2 b2 t = true →
      ∃ F : Finset (Fin 3 → ℤ), (∀ d ∈ F, isD3 d) ∧ 68 ≤ F.card ∧
        ∀ d ∈ F, normSqR (v + fun i => (d i : ℝ)) ≤ 269 / 25 := by
  induction t with
  | P =>
    intro a0 b0 a1 b1 a2 b2 v ⟨hv0, hv21, hv10, hvsum⟩ h0l h0r h1l h1r h2l h2r hchk
    simp only [checkUpTree, Bool.or_eq_true, decide_eq_true_eq] at hchk
    rcases hchk with (h | h) | h
    · exfalso; have : (b0 : ℝ) < (a1 : ℝ) := by exact_mod_cast h
      linarith
    · exfalso; have : (b1 : ℝ) < (a2 : ℝ) := by exact_mod_cast h
      linarith
    · exfalso; have : (128 : ℝ) < (a0 : ℝ) + (a1 : ℝ) := by exact_mod_cast h
      linarith
  | L T =>
    intro a0 b0 a1 b1 a2 b2 v _ h0l h0r h1l h1r h2l h2r hchk
    simp only [checkUpTree, Bool.and_eq_true, decide_eq_true_eq] at hchk
    rcases hchk with ⟨⟨h1, h2⟩, hcnt⟩
    set rsq := (b0 - a0) * (b0 - a0) + (b1 - a1) * (b1 - a1) + (b2 - a2) * (b2 - a2)
    let goodList := d3UpN.filter (fun e => decide (diffSq (a0 + b0 + 256 * e.1) 1024 +
      diffSq (a1 + b1 + 256 * e.2.1) 1024 + diffSq (a2 + b2 + 256 * e.2.2) 1024 ≤ T))
    have hlen : 68 ≤ goodList.length := by
      have := countLe_sound (a0 + b0) (a1 + b1) (a2 + b2) T d3UpN 0 hcnt
      simpa [goodList] using this
    have hnodup : goodList.Nodup := d3UpN_nodup.filter _
    let F : Finset (Fin 3 → ℤ) := goodList.toFinset.image decodeD3
    refine ⟨F, ?_, ?_, ?_⟩
    · intro d hd
      rcases Finset.mem_image.mp hd with ⟨e, he, rfl⟩
      have he_mem : e ∈ d3UpN := (List.mem_filter.mp (List.mem_toFinset.mp he)).1
      have hev := List.all_eq_true.mp d3UpN_even e he_mem
      exact decodeD3_isD3 (by simpa using hev)
    · rw [Finset.card_image_of_injective _ decodeD3_inj, List.toFinset_card_of_nodup hnodup]
      exact hlen
    · intro d hd
      rcases Finset.mem_image.mp hd with ⟨e, he, rfl⟩
      have hsq_nat : diffSq (a0 + b0 + 256 * e.1) 1024 +
          diffSq (a1 + b1 + 256 * e.2.1) 1024 + diffSq (a2 + b2 + 256 * e.2.2) 1024 ≤ T := by
        have := (List.mem_filter.mp (List.mem_toFinset.mp he)).2
        simpa using this
      let cvec : Fin 3 → ℝ := ![(a0 + b0 : ℝ), (a1 + b1 : ℝ), (a2 + b2 : ℝ)]
      let u : Fin 3 → ℝ := fun i => cvec i + 256 * (decodeD3 e i : ℝ)
      let δ : Fin 3 → ℝ := fun i => 256 * v i - cvec i
      have hu_sq : normSqR u ≤ (T : ℝ) := by
        have hcast : ((diffSq (a0 + b0 + 256 * e.1) 1024 +
            diffSq (a1 + b1 + 256 * e.2.1) 1024 + diffSq (a2 + b2 + 256 * e.2.2) 1024 : ℕ) : ℝ) ≤ (T : ℝ) := by
          exact_mod_cast hsq_nat
        have heq : normSqR u = ((diffSq (a0 + b0 + 256 * e.1) 1024 +
            diffSq (a1 + b1 + 256 * e.2.1) 1024 + diffSq (a2 + b2 + 256 * e.2.2) 1024 : ℕ) : ℝ) := by
          simp only [Nat.cast_add, diffSq_cast_real, normSqR, Fin.sum_univ_three, u, cvec, decodeD3,
            Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_two,
            Matrix.head_cons, Matrix.tail_cons, Int.cast_sub,
            Int.cast_natCast, Int.cast_ofNat, Nat.cast_mul, Nat.cast_ofNat]
          ring
        linarith
      have hδ_sq : normSqR δ ≤ (rsq : ℝ) := inBox_dist_sq h0l h0r h1l h1r h2l h2r
      have hsum_vec : (fun i => 256 * (v i + (decodeD3 e i : ℝ))) = fun i => u i + δ i := by
        ext i; simp only [u, δ]; ring
      have hscaled : 65536 * normSqR (v + fun i => (decodeD3 e i : ℝ)) = normSqR (fun i => u i + δ i) := by
        rw [← hsum_vec]
        simp only [normSqR, Fin.sum_univ_three, Pi.add_apply]; ring
      have hexp : normSqR (fun i => u i + δ i) = normSqR u + 2 * dotR u δ + normSqR δ := by
        simp only [normSqR, dotR, Fin.sum_univ_three]; ring
      have hcs : (dotR u δ) ^ 2 ≤ (T : ℝ) * (rsq : ℝ) :=
        le_trans (dotR_sq_le u δ) (mul_le_mul hu_sq hδ_sq (normSqR_nonneg _) (Nat.cast_nonneg _))
      have h1R : 25 * ((T : ℝ) + (rsq : ℝ)) ≤ 269 * 65536 := by exact_mod_cast h1
      have h2R : 2500 * (T : ℝ) * (rsq : ℝ) ≤ (269 * 65536 - 25 * ((T : ℝ) + (rsq : ℝ))) ^ 2 := by
        have hsub : ((269 * 65536 - 25 * (T + rsq) : ℕ) : ℝ) = (269 * 65536 : ℝ) - 25 * ((T : ℝ) + (rsq : ℝ)) := by
          rw [Nat.cast_sub h1]; push_cast; ring
        have h2' : ((2500 * T * rsq : ℕ) : ℝ) ≤ (((269 * 65536 - 25 * (T + rsq)) * (269 * 65536 - 25 * (T + rsq)) : ℕ) : ℝ) := by
          exact_mod_cast h2
        simp only [Nat.cast_mul, hsub, Nat.cast_ofNat] at h2'
        linarith
      set A : ℝ := 269 * 65536 - 25 * ((T : ℝ) + (rsq : ℝ))
      have hA_nn : 0 ≤ A := by linarith
      have hdot_le : 50 * dotR u δ ≤ A := by
        by_cases hpos : 50 * dotR u δ ≤ 0
        · linarith
        · have hsq : (50 * dotR u δ) ^ 2 ≤ A ^ 2 := by
            have h1' : (50 * dotR u δ) ^ 2 = 2500 * (dotR u δ) ^ 2 := by ring
            have h2' : 2500 * (dotR u δ) ^ 2 ≤ 2500 * ((T : ℝ) * (rsq : ℝ)) :=
              mul_le_mul_of_nonneg_left hcs (by norm_num)
            have h3' : 2500 * ((T : ℝ) * (rsq : ℝ)) = 2500 * (T : ℝ) * (rsq : ℝ) := by ring
            linarith
          by_contra hgt
          push Not at hgt
          have : A ^ 2 < (50 * dotR u δ) ^ 2 := by
            have hmul : A * A < (50 * dotR u δ) * (50 * dotR u δ) :=
              mul_lt_mul'' hgt hgt hA_nn hA_nn
            linarith
          linarith
      linarith
  | S0 l r ihl ihr =>
    intro a0 b0 a1 b1 a2 b2 v hv h0l h0r h1l h1r h2l h2r hchk
    simp only [checkUpTree, Bool.and_eq_true, beq_iff_eq] at hchk
    rcases hchk with ⟨⟨hm, hl⟩, hr⟩
    set m := (a0 + b0) / 2
    by_cases hle : 128 * v 0 ≤ (m : ℝ)
    · exact ihl a0 m a1 b1 a2 b2 v hv h0l hle h1l h1r h2l h2r hl
    · exact ihr m b0 a1 b1 a2 b2 v hv (le_of_not_ge hle) h0r h1l h1r h2l h2r hr
  | S1 l r ihl ihr =>
    intro a0 b0 a1 b1 a2 b2 v hv h0l h0r h1l h1r h2l h2r hchk
    simp only [checkUpTree, Bool.and_eq_true, beq_iff_eq] at hchk
    rcases hchk with ⟨⟨hm, hl⟩, hr⟩
    set m := (a1 + b1) / 2
    by_cases hle : 128 * v 1 ≤ (m : ℝ)
    · exact ihl a0 b0 a1 m a2 b2 v hv h0l h0r h1l hle h2l h2r hl
    · exact ihr a0 b0 m b1 a2 b2 v hv h0l h0r (le_of_not_ge hle) h1r h2l h2r hr
  | S2 l r ihl ihr =>
    intro a0 b0 a1 b1 a2 b2 v hv h0l h0r h1l h1r h2l h2r hchk
    simp only [checkUpTree, Bool.and_eq_true, beq_iff_eq] at hchk
    rcases hchk with ⟨⟨hm, hl⟩, hr⟩
    set m := (a2 + b2) / 2
    by_cases hle : 128 * v 2 ≤ (m : ℝ)
    · exact ihl a0 b0 a1 b1 a2 m v hv h0l h0r h1l h1r h2l hle hl
    · exact ihr a0 b0 a1 b1 m b2 v hv h0l h0r h1l h1r (le_of_not_ge hle) h2r hr

lemma ibz_normSqR_le_one {v : Fin 3 → ℝ} (hv : ibz v) : normSqR v ≤ 1 := by
  rcases hv with ⟨h0, h21, h10, hsum⟩
  simp only [normSqR, Fin.sum_univ_three]
  nlinarith [sq_nonneg (v 0 + v 1)]

lemma checkLoTree_sound (t : BTree) :
    ∀ (a0 b0 a1 b1 a2 b2 : ℕ) (v : Fin 3 → ℝ),
      ibz v →
      (a0 : ℝ) ≤ 128 * v 0 → 128 * v 0 ≤ (b0 : ℝ) →
      (a1 : ℝ) ≤ 128 * v 1 → 128 * v 1 ≤ (b1 : ℝ) →
      (a2 : ℝ) ≤ 128 * v 2 → 128 * v 2 ≤ (b2 : ℝ) →
      checkLoTree a0 b0 a1 b1 a2 b2 t = true →
      ∃ F : Finset (Fin 3 → ℤ), (∀ d ∈ F, isD3 d) ∧ F.card ≤ 68 ∧
        ∀ d : Fin 3 → ℤ, isD3 d → d ∉ F → 963 / 100 ≤ normSqR (v + fun i => (d i : ℝ)) := by
  induction t with
  | P =>
    intro a0 b0 a1 b1 a2 b2 v ⟨hv0, hv21, hv10, hvsum⟩ h0l h0r h1l h1r h2l h2r hchk
    simp only [checkLoTree, Bool.or_eq_true, decide_eq_true_eq] at hchk
    rcases hchk with (h | h) | h
    · exfalso; have : (b0 : ℝ) < (a1 : ℝ) := by exact_mod_cast h
      linarith
    · exfalso; have : (b1 : ℝ) < (a2 : ℝ) := by exact_mod_cast h
      linarith
    · exfalso; have : (128 : ℝ) < (a0 : ℝ) + (a1 : ℝ) := by exact_mod_cast h
      linarith
  | L T =>
    intro a0 b0 a1 b1 a2 b2 v hv h0l h0r h1l h1r h2l h2r hchk
    simp only [checkLoTree, Bool.and_eq_true, decide_eq_true_eq] at hchk
    rcases hchk with ⟨⟨h1, h2⟩, hcnt⟩
    set rsq := (b0 - a0) * (b0 - a0) + (b1 - a1) * (b1 - a1) + (b2 - a2) * (b2 - a2)
    let badList := d3LoN.filter (fun e => decide (diffSq (a0 + b0 + 256 * e.1) 1024 +
      diffSq (a1 + b1 + 256 * e.2.1) 1024 + diffSq (a2 + b2 + 256 * e.2.2) 1024 < T))
    have hlen : badList.length ≤ 68 := by
      have := countLt_sound (a0 + b0) (a1 + b1) (a2 + b2) T d3LoN 0 hcnt
      simpa [badList] using this
    have hnodup : badList.Nodup := d3LoN_nodup.filter _
    let F : Finset (Fin 3 → ℤ) := badList.toFinset.image decodeD3
    refine ⟨F, ?_, ?_, ?_⟩
    · intro d hd
      rcases Finset.mem_image.mp hd with ⟨e, he, rfl⟩
      have he_mem : e ∈ d3LoN := (List.mem_filter.mp (List.mem_toFinset.mp he)).1
      have hev := List.all_eq_true.mp d3LoN_even e he_mem
      exact decodeD3_isD3 (by simpa using hev)
    · rw [Finset.card_image_of_injective _ decodeD3_inj, List.toFinset_card_of_nodup hnodup]
      exact hlen
    · intro d hdD3 hdF
      by_cases hbig : 18 ≤ (d 0) ^ 2 + (d 1) ^ 2 + (d 2) ^ 2
      · have hv1 : normSqR v ≤ 1 := ibz_normSqR_le_one hv
        have hdR : (18 : ℝ) ≤ (d 0 : ℝ) ^ 2 + (d 1 : ℝ) ^ 2 + (d 2 : ℝ) ^ 2 := by exact_mod_cast hbig
        simp only [normSqR, Fin.sum_univ_three, Pi.add_apply] at hv1 ⊢
        nlinarith [sq_nonneg (3 * v 0 + (d 0 : ℝ)), sq_nonneg (3 * v 1 + (d 1 : ℝ)),
                   sq_nonneg (3 * v 2 + (d 2 : ℝ))]
      · have hlt18 : (d 0) ^ 2 + (d 1) ^ 2 + (d 2) ^ 2 < 18 := by omega
        have hb0 : -4 ≤ d 0 ∧ d 0 ≤ 4 := by
          have : -5 < d 0 ∧ d 0 < 5 := by constructor <;> nlinarith [sq_nonneg (d 1), sq_nonneg (d 2)]
          omega
        have hb1 : -4 ≤ d 1 ∧ d 1 ≤ 4 := by
          have : -5 < d 1 ∧ d 1 < 5 := by constructor <;> nlinarith [sq_nonneg (d 0), sq_nonneg (d 2)]
          omega
        have hb2 : -4 ≤ d 2 ∧ d 2 ≤ 4 := by
          have : -5 < d 2 ∧ d 2 < 5 := by constructor <;> nlinarith [sq_nonneg (d 0), sq_nonneg (d 1)]
          omega
        let e0 : Fin 9 := ⟨(d 0 + 4).toNat, by omega⟩
        let e1 : Fin 9 := ⟨(d 1 + 4).toNat, by omega⟩
        let e2 : Fin 9 := ⟨(d 2 + 4).toNat, by omega⟩
        let e : ℕ × ℕ × ℕ := (e0.val, e1.val, e2.val)
        have hdec : decodeD3 e = d := by
          ext i; fin_cases i <;> simp [decodeD3, e, e0, e1, e2] <;> omega
        have he_mem : e ∈ d3LoN := by
          refine d3LoN_complete e0 e1 e2 ?_ ?_
          · unfold isD3 at hdD3; simp only [e0, e1, e2]; omega
          · have h0 : ((diffSq e0.val 4 : ℕ) : ℤ) = (d 0) ^ 2 := by
              rw [diffSq_cast_int]; simp only [e0, Nat.cast_ofNat]
              have : ((d 0 + 4).toNat : ℤ) - 4 = d 0 := by omega
              rw [this]
            have h1' : ((diffSq e1.val 4 : ℕ) : ℤ) = (d 1) ^ 2 := by
              rw [diffSq_cast_int]; simp only [e1, Nat.cast_ofNat]
              have : ((d 1 + 4).toNat : ℤ) - 4 = d 1 := by omega
              rw [this]
            have h2' : ((diffSq e2.val 4 : ℕ) : ℤ) = (d 2) ^ 2 := by
              rw [diffSq_cast_int]; simp only [e2, Nat.cast_ofNat]
              have : ((d 2 + 4).toNat : ℤ) - 4 = d 2 := by omega
              rw [this]
            omega
        have hnotbad : ¬ (diffSq (a0 + b0 + 256 * e.1) 1024 +
            diffSq (a1 + b1 + 256 * e.2.1) 1024 + diffSq (a2 + b2 + 256 * e.2.2) 1024 < T) := by
          intro hlt
          apply hdF
          rw [← hdec]
          refine Finset.mem_image_of_mem decodeD3 ?_
          rw [List.mem_toFinset, List.mem_filter]
          exact ⟨he_mem, decide_eq_true hlt⟩
        have hgeT : T ≤ diffSq (a0 + b0 + 256 * e.1) 1024 +
            diffSq (a1 + b1 + 256 * e.2.1) 1024 + diffSq (a2 + b2 + 256 * e.2.2) 1024 :=
          Nat.le_of_not_lt hnotbad
        let cvec : Fin 3 → ℝ := ![(a0 + b0 : ℝ), (a1 + b1 : ℝ), (a2 + b2 : ℝ)]
        let w : Fin 3 → ℝ := fun i => 256 * (v i + (d i : ℝ))
        let δ : Fin 3 → ℝ := fun i => 256 * v i - cvec i
        have hu_ge : (T : ℝ) ≤ normSqR (fun i => w i - δ i) := by
          have hcast : (T : ℝ) ≤ ((diffSq (a0 + b0 + 256 * e.1) 1024 +
              diffSq (a1 + b1 + 256 * e.2.1) 1024 + diffSq (a2 + b2 + 256 * e.2.2) 1024 : ℕ) : ℝ) := by
            exact_mod_cast hgeT
          have heq : normSqR (fun i => w i - δ i) = ((diffSq (a0 + b0 + 256 * e.1) 1024 +
              diffSq (a1 + b1 + 256 * e.2.1) 1024 + diffSq (a2 + b2 + 256 * e.2.2) 1024 : ℕ) : ℝ) := by
            simp only [w, δ, cvec]
            rw [← hdec]
            simp only [Nat.cast_add, diffSq_cast_real, normSqR, Fin.sum_univ_three,
              decodeD3, Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_two,
              Matrix.head_cons, Matrix.tail_cons,
              Int.cast_sub, Int.cast_natCast, Int.cast_ofNat, Nat.cast_mul, Nat.cast_ofNat]
            ring
          linarith
        have hδ_sq : normSqR δ ≤ (rsq : ℝ) := inBox_dist_sq h0l h0r h1l h1r h2l h2r
        have hw_eq : normSqR w = 65536 * normSqR (v + fun i => (d i : ℝ)) := by
          simp only [normSqR, Fin.sum_univ_three, w, Pi.add_apply]; ring
        by_contra hlt_goal
        have hw_lt : 100 * normSqR w < 963 * 65536 := by nlinarith
        have hexp : normSqR (fun i => w i - δ i) = normSqR w - 2 * dotR w δ + normSqR δ := by
          simp only [normSqR, dotR, Fin.sum_univ_three]; ring
        have hcs : (dotR w δ) ^ 2 ≤ normSqR w * (rsq : ℝ) :=
          le_trans (dotR_sq_le w δ) (mul_le_mul_of_nonneg_left hδ_sq (normSqR_nonneg _))
        have h1R : 963 * 65536 + 100 * (rsq : ℝ) ≤ 100 * (T : ℝ) := by exact_mod_cast h1
        have h2R : 385200 * 65536 * (rsq : ℝ) ≤ (100 * (T : ℝ) - 963 * 65536 - 100 * (rsq : ℝ)) ^ 2 := by
          have hsub : ((100 * T - (963 * 65536 + 100 * rsq) : ℕ) : ℝ) =
              100 * (T : ℝ) - 963 * 65536 - 100 * (rsq : ℝ) := by
            rw [Nat.cast_sub h1]; push_cast; ring
          have h2' : ((385200 * 65536 * rsq : ℕ) : ℝ) ≤
              (((100 * T - (963 * 65536 + 100 * rsq)) * (100 * T - (963 * 65536 + 100 * rsq)) : ℕ) : ℝ) := by
            exact_mod_cast h2
          simp only [Nat.cast_mul, hsub, Nat.cast_ofNat] at h2'
          linarith
        have hneg : 100 * (T : ℝ) - 963 * 65536 - 100 * (rsq : ℝ) < -200 * dotR w δ := by nlinarith
        have hsq_le : (-200 * dotR w δ) ^ 2 ≤ 400 * (100 * normSqR w) * (rsq : ℝ) := by
          have h4 : (-200 * dotR w δ) ^ 2 = 40000 * (dotR w δ) ^ 2 := by ring
          nlinarith
        nlinarith [Nat.cast_nonneg (α := ℝ) rsq]
  | S0 l r ihl ihr =>
    intro a0 b0 a1 b1 a2 b2 v hv h0l h0r h1l h1r h2l h2r hchk
    simp only [checkLoTree, Bool.and_eq_true, beq_iff_eq] at hchk
    rcases hchk with ⟨⟨hm, hl⟩, hr⟩
    set m := (a0 + b0) / 2
    by_cases hle : 128 * v 0 ≤ (m : ℝ)
    · exact ihl a0 m a1 b1 a2 b2 v hv h0l hle h1l h1r h2l h2r hl
    · exact ihr m b0 a1 b1 a2 b2 v hv (le_of_not_ge hle) h0r h1l h1r h2l h2r hr
  | S1 l r ihl ihr =>
    intro a0 b0 a1 b1 a2 b2 v hv h0l h0r h1l h1r h2l h2r hchk
    simp only [checkLoTree, Bool.and_eq_true, beq_iff_eq] at hchk
    rcases hchk with ⟨⟨hm, hl⟩, hr⟩
    set m := (a1 + b1) / 2
    by_cases hle : 128 * v 1 ≤ (m : ℝ)
    · exact ihl a0 b0 a1 m a2 b2 v hv h0l h0r h1l hle h2l h2r hl
    · exact ihr a0 b0 m b1 a2 b2 v hv h0l h0r (le_of_not_ge hle) h1r h2l h2r hr
  | S2 l r ihl ihr =>
    intro a0 b0 a1 b1 a2 b2 v hv h0l h0r h1l h1r h2l h2r hchk
    simp only [checkLoTree, Bool.and_eq_true, beq_iff_eq] at hchk
    rcases hchk with ⟨⟨hm, hl⟩, hr⟩
    set m := (a2 + b2) / 2
    by_cases hle : 128 * v 2 ≤ (m : ℝ)
    · exact ihl a0 b0 a1 b1 a2 m v hv h0l h0r h1l h1r h2l hle hl
    · exact ihr a0 b0 a1 b1 m b2 v hv h0l h0r h1l h1r (le_of_not_ge hle) h2r hr

lemma ibz_box_bounds {v : Fin 3 → ℝ} (hv : ibz v) :
    (0 : ℝ) ≤ 128 * v 0 ∧ 128 * v 0 ≤ 128 ∧
    (0 : ℝ) ≤ 128 * v 1 ∧ 128 * v 1 ≤ 64 ∧
    (0 : ℝ) ≤ 128 * v 2 ∧ 128 * v 2 ≤ 64 := by
  rcases hv with ⟨h0, h21, h10, hsum⟩
  exact ⟨by linarith, by linarith, by linarith, by linarith, by linarith, by linarith⟩

lemma qVec_ne_zero_of_mem_reciprocalCell {k : Coordinates}
    (hk : k ∈ reciprocalCell) (hk0 : k ≠ 0) (m : Mode) : qVec k m ≠ 0 := by
  intro hq
  have hBR : B_R (fun i => k i + (m i : ℝ)) = 0 := by
    have : B_R (fun i => k i + (m i : ℝ)) = qVec k m := by
      ext i; fin_cases i <;> simp [B_R, qVec]
    rw [this, hq]
  have hkm : (fun i => k i + (m i : ℝ)) = 0 := by
    have h0 : B_R_inv 0 = 0 := by ext i; fin_cases i <;> simp [B_R_inv]
    have := congr_arg B_R_inv hBR
    rw [B_R_inv_B_R, h0] at this
    exact this
  apply hk0
  ext i
  have hi : k i + (m i : ℝ) = 0 := congr_fun hkm i
  have hlo : -(1 / 2 : ℝ) ≤ k i := hk.1 i
  have hhi : k i ≤ 1 / 2 := hk.2 i
  have hm0 : m i = 0 := by
    have h1 : (-1 : ℝ) < (m i : ℝ) := by linarith
    have h2 : (m i : ℝ) < 1 := by linarith
    have h1' : (-1 : ℤ) < m i := by exact_mod_cast h1
    have h2' : m i < 1 := by exact_mod_cast h2
    omega
  simp only [hm0, Int.cast_zero, add_zero] at hi
  exact hi

lemma permittivity_one : PermittivityWithin (fun _ => (1 : ℝ)) 1 :=
  ⟨le_rfl, aemeasurable_const, Filter.Eventually.of_forall fun _ => ⟨le_rfl, le_rfl⟩⟩

lemma band136_empty_le {k : Coordinates} (hk : k ∈ reciprocalCell) :
    bandFrequency (fun _ => 1) 136 k ≤ Real.sqrt (269 / 25) := by
  unfold bandFrequency
  refine Real.sqrt_le_sqrt ?_
  by_cases hk0 : k = 0
  · subst hk0
    simp only [↓reduceIte]
    let F : Finset Mode := d3ZeroUpN.toFinset.image (fun e => B_Z_inv (decodeD3 e))
    have hinj : Set.InjOn (fun e => B_Z_inv (decodeD3 e)) (d3ZeroUpN.toFinset : Set _) := by
      intro e1 he1 e2 he2 heq
      have h1 := List.all_eq_true.mp d3ZeroUpN_ok.2.2 e1 (List.mem_toFinset.mp he1)
      have h2 := List.all_eq_true.mp d3ZeroUpN_ok.2.2 e2 (List.mem_toFinset.mp he2)
      simp only [Bool.and_eq_true, beq_iff_eq, decide_eq_true_eq] at h1 h2
      exact decodeD3_inj (B_Z_inv_inj (decodeD3_isD3 h1.1.1) (decodeD3_isD3 h2.1.1) heq)
    have hcard : 137 ≤ 2 * F.card := by
      rw [Finset.card_image_of_injOn hinj, List.toFinset_card_of_nodup d3ZeroUpN_ok.1]
      have := d3ZeroUpN_ok.2.1; omega
    refine minMax_le_of_modes permittivity_one (by norm_num) ?_ hcard ?_
    · intro m hm
      rcases Finset.mem_image.mp hm with ⟨e, he, rfl⟩
      have h1 := List.all_eq_true.mp d3ZeroUpN_ok.2.2 e (List.mem_toFinset.mp he)
      simp only [Bool.and_eq_true, beq_iff_eq, decide_eq_true_eq] at h1
      have hpos : 0 < qNormSq 0 (B_Z_inv (decodeD3 e)) := by
        rw [qNormSq, qVec_eq_B_R, B_Z_B_Z_inv (decodeD3_isD3 h1.1.1)]
        have hBR0 : B_R 0 = 0 := by ext i; fin_cases i <;> simp [B_R]
        rw [hBR0, zero_add]
        have heq : normSqR (fun i => (decodeD3 e i : ℝ)) =
            ((diffSq e.1 4 + diffSq e.2.1 4 + diffSq e.2.2 4 : ℕ) : ℝ) := by
          simp only [Nat.cast_add, diffSq_cast_real, normSqR, Fin.sum_univ_three, decodeD3,
            Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_two,
            Matrix.head_cons, Matrix.tail_cons, Int.cast_sub,
            Int.cast_natCast, Int.cast_ofNat, Nat.cast_ofNat]
        rw [heq]; exact_mod_cast h1.1.2
      exact (normSqR_pos_iff _).mp hpos
    · intro m hm
      rcases Finset.mem_image.mp hm with ⟨e, he, rfl⟩
      have h1 := List.all_eq_true.mp d3ZeroUpN_ok.2.2 e (List.mem_toFinset.mp he)
      simp only [Bool.and_eq_true, beq_iff_eq, decide_eq_true_eq] at h1
      rw [qNormSq, qVec_eq_B_R, B_Z_B_Z_inv (decodeD3_isD3 h1.1.1)]
      have hBR0 : B_R 0 = 0 := by ext i; fin_cases i <;> simp [B_R]
      rw [hBR0, zero_add]
      have heq : normSqR (fun i => (decodeD3 e i : ℝ)) =
          ((diffSq e.1 4 + diffSq e.2.1 4 + diffSq e.2.2 4 : ℕ) : ℝ) := by
        simp only [Nat.cast_add, diffSq_cast_real, normSqR, Fin.sum_univ_three, decodeD3,
          Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_two,
          Matrix.head_cons, Matrix.tail_cons, Int.cast_sub,
          Int.cast_natCast, Int.cast_ofNat, Nat.cast_ofNat]
      rw [heq]
      have hle10 : ((diffSq e.1 4 + diffSq e.2.1 4 + diffSq e.2.2 4 : ℕ) : ℝ) ≤ 10 := by
        exact_mod_cast h1.2
      linarith
  · simp only [hk0, ↓reduceIte]
    obtain ⟨g, d0, hd0, hv⟩ := exists_ibz_rep (B_R k)
    set v := ohActR g (B_R k + fun i => (d0 i : ℝ))
    have hb := ibz_box_bounds hv
    obtain ⟨F_D3, hF_D3, hF_card, hF_le⟩ :=
      checkUpTree_sound upTree 0 128 0 64 0 64 v hv
        (by simpa using hb.1) (by simpa using hb.2.1) (by simpa using hb.2.2.1)
        (by simpa using hb.2.2.2.1) (by simpa using hb.2.2.2.2.1) (by simpa using hb.2.2.2.2.2) upTree_ok
    let pull : (Fin 3 → ℤ) → Mode := fun d => B_Z_inv (ohActZ (ohInv g) d + d0)
    have hpull_D3 : ∀ d ∈ F_D3, isD3 (ohActZ (ohInv g) d + d0) := by
      intro d hd
      have h1 := isD3_ohActZ (ohInv g) (hF_D3 d hd)
      unfold isD3 at h1 hd0 ⊢; simp only [Pi.add_apply]; omega
    have hpull_inj : Set.InjOn pull (F_D3 : Set _) := by
      intro d1 hd1 d2 hd2 heq
      have h1 := B_Z_inv_inj (hpull_D3 d1 hd1) (hpull_D3 d2 hd2) heq
      have h2 : ohActZ (ohInv g) d1 = ohActZ (ohInv g) d2 := add_right_cancel h1
      have h3 := congr_arg (ohActZ g) h2
      rwa [ohActZ_inv_right, ohActZ_inv_right] at h3
    let F : Finset Mode := F_D3.image pull
    have hcard : 136 ≤ 2 * F.card := by
      rw [Finset.card_image_of_injOn hpull_inj]; omega
    refine minMax_le_of_modes permittivity_one (by norm_num)
      (fun m _ => qVec_ne_zero_of_mem_reciprocalCell hk hk0 m) hcard ?_
    intro m hm
    rcases Finset.mem_image.mp hm with ⟨d, hd, rfl⟩
    have hq_eq : qNormSq k (pull d) = normSqR (v + fun i => (d i : ℝ)) := by
      rw [qNormSq, qVec_eq_B_R, B_Z_B_Z_inv (hpull_D3 d hd)]
      rw [← ohActR_normSq g]
      congr 1
      have hsplit : (fun i => ((ohActZ (ohInv g) d + d0) i : ℝ)) =
          (fun i => (d0 i : ℝ)) + ohActR (ohInv g) (fun i => (d i : ℝ)) := by
        ext i; simp only [Pi.add_apply, Int.cast_add, ohActR_of_int]; ring
      rw [hsplit, ← add_assoc, ohActR_add, ohActR_inv_right]
    rw [hq_eq]
    exact hF_le d hd

lemma le_band137_empty {k : Coordinates} (hk : k ∈ reciprocalCell) :
    Real.sqrt (963 / 100) ≤ bandFrequency (fun _ => 1) 137 k := by
  unfold bandFrequency
  refine Real.sqrt_le_sqrt ?_
  by_cases hk0 : k = 0
  · subst hk0
    simp only [↓reduceIte]
    let F54 : Finset Mode := d3ZeroLoN.toFinset.image (fun e => B_Z_inv (decodeD3 e))
    have hF54_card : F54.card ≤ 54 := by
      calc F54.card ≤ d3ZeroLoN.toFinset.card := Finset.card_image_le
        _ ≤ d3ZeroLoN.length := List.toFinset_card_le _
        _ = 54 := d3ZeroLoN_ok.2.1
    have hF54_nz : ∀ m ∈ F54, qVec 0 m ≠ 0 := by
      intro m hm
      rcases Finset.mem_image.mp hm with ⟨e, he, rfl⟩
      have h1 := List.all_eq_true.mp d3ZeroLoN_ok.2.2 e (List.mem_toFinset.mp he)
      simp only [Bool.and_eq_true, beq_iff_eq, decide_eq_true_eq] at h1
      have hpos : 0 < qNormSq 0 (B_Z_inv (decodeD3 e)) := by
        rw [qNormSq, qVec_eq_B_R, B_Z_B_Z_inv (decodeD3_isD3 h1.1)]
        have hBR0 : B_R 0 = 0 := by ext i; fin_cases i <;> simp [B_R]
        rw [hBR0, zero_add]
        have heq : normSqR (fun i => (decodeD3 e i : ℝ)) =
            ((diffSq e.1 4 + diffSq e.2.1 4 + diffSq e.2.2 4 : ℕ) : ℝ) := by
          simp only [Nat.cast_add, diffSq_cast_real, normSqR, Fin.sum_univ_three, decodeD3,
            Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_two,
            Matrix.head_cons, Matrix.tail_cons, Int.cast_sub,
            Int.cast_natCast, Int.cast_ofNat, Nat.cast_ofNat]
        rw [heq]; exact_mod_cast h1.2
      exact (normSqR_pos_iff _).mp hpos
    refine le_minMax_of_forall_subspace permittivity_one fun S hS hfin hrank => ?_
    let ψ : FourierField →ₗ[ℂ] (Amplitude × (F54 × Fin 2 → ℂ)) :=
      (Finsupp.lapply (0 : Mode)).prod (transCoordMap 0 F54)
    let φ : S →ₗ[ℂ] (Amplitude × (F54 × Fin 2 → ℂ)) := ψ.comp S.subtype
    have hrn := @LinearMap.finrank_range_add_finrank_ker ℂ S _ _ _ (Submodule.addCommGroup S) _
      (Amplitude × (F54 × Fin 2 → ℂ)) _ _ _ φ
    have hrange : Module.finrank ℂ (LinearMap.range φ) ≤ 3 + 2 * F54.card := by
      calc Module.finrank ℂ (LinearMap.range φ)
          ≤ Module.finrank ℂ (Amplitude × (F54 × Fin 2 → ℂ)) := Submodule.finrank_le _
        _ = Module.finrank ℂ Amplitude + Module.finrank ℂ (F54 × Fin 2 → ℂ) :=
            Module.finrank_prod
        _ = 3 + 2 * F54.card := by
            rw [Module.finrank_pi ℂ, Module.finrank_pi ℂ, Fintype.card_fin,
                Fintype.card_prod, Fintype.card_coe, Fintype.card_fin, mul_comm]
    have hker_pos : 0 < Module.finrank ℂ (LinearMap.ker φ) := by omega
    have hnt : Nontrivial (LinearMap.ker φ) := by
      by_contra h
      rw [not_nontrivial_iff_subsingleton] at h
      have := Module.finrank_zero_of_subsingleton (R := ℂ) (M := LinearMap.ker φ)
      omega
    obtain ⟨⟨⟨h, hhS⟩, hker⟩, hne⟩ := exists_ne (0 : LinearMap.ker φ)
    have hh0 : h ≠ 0 := fun h0 => hne (Subtype.ext (Subtype.ext h0))
    have hker_pair : h 0 = 0 ∧ transCoordMap 0 F54 h = 0 := by
      have h1 : ψ h = 0 := hker
      exact Prod.mk_eq_zero.mp h1
    have hvan : ∀ m ∈ F54, h m = 0 :=
      (mem_ker_transCoordMap_iff hF54_nz (hS hhS)).mp hker_pair.2
    refine ⟨h, hhS, hh0, ?_⟩
    have hle := le_rayleigh_of_min_qNormSq permittivity_one (hS hhS) hh0 (M := 10) ?_
    · norm_num at hle; linarith
    · intro m hm
      have hm0 : m ≠ 0 := fun h0 => Finsupp.mem_support_iff.mp hm (h0 ▸ hker_pair.1)
      have hmF : m ∉ F54 := fun hmF => Finsupp.mem_support_iff.mp hm (hvan m hmF)
      set d := B_Z m
      have hdD3 : isD3 d := B_Z_isD3 m
      have hd_ne : d ≠ 0 := by
        intro h0; apply hm0
        rw [← B_Z_inv_B_Z m, show B_Z m = 0 from h0]
        ext i; fin_cases i <;> simp [B_Z_inv]
      have hq_eq : qNormSq 0 m = ((d 0 ^ 2 + d 1 ^ 2 + d 2 ^ 2 : ℤ) : ℝ) := by
        rw [qNormSq, qVec_eq_B_R]
        have hBR0 : B_R 0 = 0 := by ext i; fin_cases i <;> simp [B_R]
        rw [hBR0, zero_add]
        simp [normSqR, Fin.sum_univ_three, d]
      rw [hq_eq]
      suffices h10 : (10 : ℤ) ≤ d 0 ^ 2 + d 1 ^ 2 + d 2 ^ 2 by exact_mod_cast h10
      by_contra hlt
      push Not at hlt
      have hb0 : -4 ≤ d 0 ∧ d 0 ≤ 4 := by
        have : -5 < d 0 ∧ d 0 < 5 := by constructor <;> nlinarith [sq_nonneg (d 1), sq_nonneg (d 2)]
        omega
      have hb1 : -4 ≤ d 1 ∧ d 1 ≤ 4 := by
        have : -5 < d 1 ∧ d 1 < 5 := by constructor <;> nlinarith [sq_nonneg (d 0), sq_nonneg (d 2)]
        omega
      have hb2 : -4 ≤ d 2 ∧ d 2 ≤ 4 := by
        have : -5 < d 2 ∧ d 2 < 5 := by constructor <;> nlinarith [sq_nonneg (d 0), sq_nonneg (d 1)]
        omega
      let e0 : Fin 9 := ⟨(d 0 + 4).toNat, by omega⟩
      let e1 : Fin 9 := ⟨(d 1 + 4).toNat, by omega⟩
      let e2 : Fin 9 := ⟨(d 2 + 4).toNat, by omega⟩
      let e : ℕ × ℕ × ℕ := (e0.val, e1.val, e2.val)
      have hdec : decodeD3 e = d := by
        ext i; fin_cases i <;> simp [decodeD3, e, e0, e1, e2] <;> omega
      have hsq_pos : 0 < d 0 ^ 2 + d 1 ^ 2 + d 2 ^ 2 := by
        by_contra hle0
        apply hd_ne; ext i
        fin_cases i
        · have : d 0 ^ 2 ≤ 0 := by nlinarith [sq_nonneg (d 1), sq_nonneg (d 2)]
          have : d 0 = 0 := by nlinarith
          simpa using this
        · have : d 1 ^ 2 ≤ 0 := by nlinarith [sq_nonneg (d 0), sq_nonneg (d 2)]
          have : d 1 = 0 := by nlinarith
          simpa using this
        · have : d 2 ^ 2 ≤ 0 := by nlinarith [sq_nonneg (d 0), sq_nonneg (d 1)]
          have : d 2 = 0 := by nlinarith
          simpa using this
      have h0 : ((diffSq e0.val 4 : ℕ) : ℤ) = (d 0) ^ 2 := by
        rw [diffSq_cast_int]; simp only [e0, Nat.cast_ofNat]
        have : ((d 0 + 4).toNat : ℤ) - 4 = d 0 := by omega
        rw [this]
      have h1' : ((diffSq e1.val 4 : ℕ) : ℤ) = (d 1) ^ 2 := by
        rw [diffSq_cast_int]; simp only [e1, Nat.cast_ofNat]
        have : ((d 1 + 4).toNat : ℤ) - 4 = d 1 := by omega
        rw [this]
      have h2' : ((diffSq e2.val 4 : ℕ) : ℤ) = (d 2) ^ 2 := by
        rw [diffSq_cast_int]; simp only [e2, Nat.cast_ofNat]
        have : ((d 2 + 4).toNat : ℤ) - 4 = d 2 := by omega
        rw [this]
      have he_mem : e ∈ d3ZeroLoN := d3ZeroLoN_complete e0 e1 e2
        (by unfold isD3 at hdD3; simp only [e0, e1, e2]; omega) (by omega) (by omega)
      apply hmF
      rw [← B_Z_inv_B_Z m, show B_Z m = decodeD3 e from hdec.symm]
      exact Finset.mem_image_of_mem _ (List.mem_toFinset.mpr he_mem)
  · simp only [hk0, ↓reduceIte]
    obtain ⟨g, d0, hd0, hv⟩ := exists_ibz_rep (B_R k)
    set v := ohActR g (B_R k + fun i => (d0 i : ℝ))
    have hb := ibz_box_bounds hv
    obtain ⟨F_D3, hF_D3, hF_card, hF_ge⟩ :=
      checkLoTree_sound loTree 0 128 0 64 0 64 v hv
        (by simpa using hb.1) (by simpa using hb.2.1) (by simpa using hb.2.2.1)
        (by simpa using hb.2.2.2.1) (by simpa using hb.2.2.2.2.1) (by simpa using hb.2.2.2.2.2) loTree_ok
    let pull : (Fin 3 → ℤ) → Mode := fun d => B_Z_inv (ohActZ (ohInv g) d + d0)
    let F : Finset Mode := F_D3.image pull
    have hcard : 2 * F.card < 137 := by
      have : F.card ≤ F_D3.card := Finset.card_image_le
      omega
    have hle := le_minMax_of_excluded_modes permittivity_one (k := k) (j := 137)
      (fun m _ => qVec_ne_zero_of_mem_reciprocalCell hk hk0 m) hcard (M := 963 / 100) ?_
    · simpa using hle
    · intro m hm
      let d : Fin 3 → ℤ := ohActZ g (B_Z m - d0)
      have hdD3 : isD3 d := isD3_ohActZ g (isD3_sub (B_Z_isD3 m) hd0)
      have hd_notF : d ∉ F_D3 := by
        intro hd_in
        apply hm
        have hpull_eq : pull d = m := by
          simp only [pull, d, ohActZ_inv_left, sub_add_cancel, B_Z_inv_B_Z]
        rw [← hpull_eq]
        exact Finset.mem_image_of_mem pull hd_in
      have hq_eq : qNormSq k m = normSqR (v + fun i => (d i : ℝ)) := by
        rw [qNormSq, qVec_eq_B_R, ← ohActR_normSq g]
        congr 1
        simp only [v, d, ohActR_add, ohActR_of_int, ohActZ_sub]
        ext i; simp only [Pi.add_apply, Pi.sub_apply, Int.cast_sub]; ring
      rw [hq_eq]
      exact hF_ge d hdD3 hd_notF

/-- Part A main theorem: `emptyLatticeBound < √(9 / 8)`. -/
theorem emptyLatticeBound_lt_sqrt_nine_eighths :
    emptyLatticeBound < Real.sqrt (9 / 8) := by
  have h0_mem : (0 : Coordinates) ∈ reciprocalCell := by
    simp only [reciprocalCell, Set.mem_Icc, Pi.le_def, Pi.zero_apply]
    exact ⟨fun _ => by norm_num, fun _ => by norm_num⟩
  have hne136 : (bandFrequency (fun _ => 1) 136 '' reciprocalCell).Nonempty :=
    ⟨_, 0, h0_mem, rfl⟩
  have hne137 : (bandFrequency (fun _ => 1) 137 '' reciprocalCell).Nonempty :=
    ⟨_, 0, h0_mem, rfl⟩
  have hsup : sSup (bandFrequency (fun _ => 1) 136 '' reciprocalCell) ≤ Real.sqrt (269 / 25) := by
    refine csSup_le hne136 ?_
    rintro _ ⟨k, hk, rfl⟩
    exact band136_empty_le hk
  have hinf : Real.sqrt (963 / 100) ≤ sInf (bandFrequency (fun _ => 1) 137 '' reciprocalCell) := by
    refine le_csInf hne137 ?_
    rintro _ ⟨k, hk, rfl⟩
    exact le_band137_empty hk
  have hL_pos : 0 < Real.sqrt (963 / 100) := Real.sqrt_pos.mpr (by norm_num)
  have hinf_pos : 0 < sInf (bandFrequency (fun _ => 1) 137 '' reciprocalCell) :=
    lt_of_lt_of_le hL_pos hinf
  have hdiv : sSup (bandFrequency (fun _ => 1) 136 '' reciprocalCell) /
      sInf (bandFrequency (fun _ => 1) 137 '' reciprocalCell) ≤
      Real.sqrt (269 / 25) / Real.sqrt (963 / 100) := by
    calc sSup (bandFrequency (fun _ => 1) 136 '' reciprocalCell) /
            sInf (bandFrequency (fun _ => 1) 137 '' reciprocalCell)
        ≤ Real.sqrt (269 / 25) / sInf (bandFrequency (fun _ => 1) 137 '' reciprocalCell) :=
          div_le_div_of_nonneg_right hsup hinf_pos.le
      _ ≤ Real.sqrt (269 / 25) / Real.sqrt (963 / 100) :=
          div_le_div_of_nonneg_left (Real.sqrt_nonneg _) hL_pos hinf
  unfold emptyLatticeBound
  have hbound : (2003 / 1997 : ℝ) * (Real.sqrt (269 / 25) / Real.sqrt (963 / 100)) <
      Real.sqrt (9 / 8) := by
    have hpos_lhs : 0 ≤ (2003 / 1997 : ℝ) * (Real.sqrt (269 / 25) / Real.sqrt (963 / 100)) :=
      mul_nonneg (by norm_num) (div_nonneg (Real.sqrt_nonneg _) hL_pos.le)
    rw [← Real.sqrt_sq hpos_lhs]
    refine Real.sqrt_lt_sqrt (sq_nonneg _) ?_
    rw [mul_pow, div_pow, div_pow, Real.sq_sqrt (by norm_num : (0 : ℝ) ≤ 269 / 25),
        Real.sq_sqrt (by norm_num : (0 : ℝ) ≤ 963 / 100)]
    norm_num
  exact lt_of_le_of_lt (mul_le_mul_of_nonneg_left hdiv (by norm_num)) hbound



/-!
## Section 5: Finite-Dimensional Linear Algebra Core for Part B
-/

/-- Completing the square for complex scalars:
`2 Re(a* b) - d |a|² ≤ |b|² / d` for `d > 0`. -/
lemma complete_square_complex {d : ℝ} (hd : 0 < d) (a b : ℂ) :
    2 * (star a * b).re - d * Complex.normSq a ≤ Complex.normSq b / d := by
  have h : 0 ≤ (d * a.re - b.re) ^ 2 + (d * a.im - b.im) ^ 2 := by positivity
  simp only [Complex.normSq_apply, Complex.mul_re, Complex.star_def, Complex.conj_re,
    Complex.conj_im]
  rw [le_div_iff₀ hd]
  nlinarith

/-- Completing the square for 2-component transverse coordinates. -/
lemma complete_square_fin2 {d : ℝ} (hd : 0 < d) (a b : Fin 2 → ℂ) :
    2 * (∑ p : Fin 2, star (a p) * b p).re - d * ∑ p : Fin 2, Complex.normSq (a p) ≤
      (∑ p : Fin 2, Complex.normSq (b p)) / d := by
  have h0 := complete_square_complex hd (a 0) (b 0)
  have h1 := complete_square_complex hd (a 1) (b 1)
  simp only [Fin.sum_univ_two, Complex.add_re]
  linarith [add_div (Complex.normSq (b 0)) (Complex.normSq (b 1)) d]

/-- Complex Cauchy-Schwarz for real parts of finite sums. -/
lemma abs_sum_re_mul_le {α : Type*} [Fintype α] (f g : α → ℂ) :
    |∑ x : α, (f x * g x).re| ≤
      Real.sqrt (∑ x : α, Complex.normSq (f x)) * Real.sqrt (∑ x : α, Complex.normSq (g x)) := by
  set a : ℝ := ∑ x : α, Complex.normSq (f x)
  set b : ℝ := ∑ x : α, Complex.normSq (g x)
  set s : ℝ := ∑ x : α, (f x * g x).re
  have ha : 0 ≤ a := Finset.sum_nonneg fun x _ => Complex.normSq_nonneg _
  have hb : 0 ≤ b := Finset.sum_nonneg fun x _ => Complex.normSq_nonneg _
  have hquad : ∀ t : ℝ, 0 ≤ t ^ 2 * a - 2 * t * s + b := by
    intro t
    have hnn : 0 ≤ ∑ x : α, Complex.normSq ((t : ℂ) * star (f x) - g x) :=
      Finset.sum_nonneg fun x _ => Complex.normSq_nonneg _
    have hexp : ∀ x : α,
        Complex.normSq ((t : ℂ) * star (f x) - g x) =
          t ^ 2 * Complex.normSq (f x) - 2 * t * (f x * g x).re + Complex.normSq (g x) := by
      intro x
      simp only [Complex.normSq_apply, Complex.sub_re, Complex.sub_im, Complex.mul_re,
        Complex.mul_im, Complex.ofReal_re, Complex.ofReal_im, Complex.star_def,
        Complex.conj_re, Complex.conj_im]
      ring
    simp_rw [hexp, Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum] at hnn
    exact hnn
  have hsq : s ^ 2 ≤ a * b := by
    by_cases ha0 : a = 0
    · have hf0 : ∀ x : α, f x = 0 := by
        intro x
        have hle : Complex.normSq (f x) ≤ a :=
          Finset.single_le_sum (fun y _ => Complex.normSq_nonneg (f y)) (Finset.mem_univ x)
        have : Complex.normSq (f x) = 0 := le_antisymm (ha0 ▸ hle) (Complex.normSq_nonneg _)
        exact Complex.normSq_eq_zero.mp this
      have hs0 : s = 0 := by simp [s, hf0]
      rw [hs0, ha0]; norm_num
    · have ha_pos : 0 < a := lt_of_le_of_ne ha (Ne.symm ha0)
      have h := hquad (s / a)
      have hmul : 0 ≤ a * ((s / a) ^ 2 * a - 2 * (s / a) * s + b) :=
        mul_nonneg ha h
      have hsimp : a * ((s / a) ^ 2 * a - 2 * (s / a) * s + b) = a * b - s ^ 2 := by
        field_simp [ha0]; ring
      linarith
  rw [← Real.sqrt_mul ha, ← Real.sqrt_sq_eq_abs]
  exact Real.sqrt_le_sqrt hsq

/-- Cauchy-Schwarz for sums of square roots: `∑ √(f x) ≤ √(|α|) * √(∑ f x)`. -/
lemma sum_sqrt_le_sqrt_card_mul {α : Type*} [Fintype α] {f : α → ℝ} (hf : ∀ x, 0 ≤ f x) :
    ∑ x : α, Real.sqrt (f x) ≤
      Real.sqrt (Fintype.card α : ℝ) * Real.sqrt (∑ x : α, f x) := by
  have hcs := Finset.sum_mul_sq_le_sq_mul_sq Finset.univ (fun _ : α => (1 : ℝ))
    (fun x : α => Real.sqrt (f x))
  simp only [one_mul, one_pow, Finset.sum_const, Finset.card_univ, nsmul_eq_mul, mul_one] at hcs
  have hsq : ∑ x : α, Real.sqrt (f x) ^ 2 = ∑ x : α, f x :=
    Finset.sum_congr rfl fun x _ => Real.sq_sqrt (hf x)
  rw [hsq] at hcs
  have hsum_nn : 0 ≤ ∑ x : α, Real.sqrt (f x) := Finset.sum_nonneg fun x _ => Real.sqrt_nonneg _
  rw [← Real.sqrt_sq hsum_nn, ← Real.sqrt_mul (Nat.cast_nonneg _)]
  exact Real.sqrt_le_sqrt hcs

/-- Zero-diagonal 6-of-18 subspace projection Hilbert-Schmidt bound:
since `‖P - (1/3) I₁₈‖_HS² = 6 - 4 + 2 = 4`, for any zero-diagonal `A` and orthonormal `v : Fin 6 → (ι → ℂ)`
with `|ι| = 18`, `|Re Tr(P A)| ≤ 2 ‖A‖_HS`. -/
lemma zero_diag_proj_hs_bound {ι : Type*} [Fintype ι] [DecidableEq ι]
    (hcard : Fintype.card ι = 18)
    (A : ι → ι → ℂ) (hdiag : ∀ i, A i i = 0)
    (v : Fin 6 → (ι → ℂ))
    (horth : ∀ k l : Fin 6, ∑ j : ι, star (v k j) * v l j = if k = l then 1 else 0) :
    |∑ k : Fin 6, (∑ i : ι, ∑ j : ι, star (v k i) * A i j * v k j).re| ≤
      2 * Real.sqrt (∑ i : ι, ∑ j : ι, Complex.normSq (A i j)) := by
  let P : ι → ι → ℂ := fun j i => ∑ k : Fin 6, v k j * star (v k i)
  let Q : ι → ι → ℂ := fun j i => P j i - if j = i then (1 / 3 : ℂ) else 0
  have htr : ∑ k : Fin 6, (∑ i : ι, ∑ j : ι, star (v k i) * A i j * v k j).re =
      ∑ p : ι × ι, (Q p.2 p.1 * A p.1 p.2).re := by
    have hsumC : (∑ k : Fin 6, ∑ i : ι, ∑ j : ι, star (v k i) * A i j * v k j) =
        ∑ p : ι × ι, Q p.2 p.1 * A p.1 p.2 := by
      rw [Fintype.sum_prod_type]
      calc ∑ k : Fin 6, ∑ i : ι, ∑ j : ι, star (v k i) * A i j * v k j
          = ∑ i : ι, ∑ k : Fin 6, ∑ j : ι, star (v k i) * A i j * v k j := Finset.sum_comm
        _ = ∑ i : ι, ∑ j : ι, ∑ k : Fin 6, star (v k i) * A i j * v k j :=
            Finset.sum_congr rfl fun i _ => Finset.sum_comm
        _ = ∑ i : ι, ∑ j : ι, P j i * A i j := by
            refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => ?_
            simp only [P, Finset.sum_mul]
            refine Finset.sum_congr rfl fun k _ => by ring
        _ = ∑ i : ι, ∑ j : ι, Q j i * A i j := by
            refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => ?_
            by_cases hij : j = i
            · subst hij; simp [Q, hdiag]
            · simp [Q, hij]
    rw [← Complex.re_sum, ← Complex.re_sum, hsumC]
  have hQ_norm : ∑ p : ι × ι, Complex.normSq (Q p.2 p.1) = 4 := by
    have hstarP : ∀ j i, star (P j i) = P i j := by
      intro j i
      simp only [P, star_sum, star_mul', star_star]
      refine Finset.sum_congr rfl fun k _ => mul_comm _ _
    have hPP : ∑ i : ι, ∑ j : ι, star (P j i) * P j i = (6 : ℂ) := by
      simp_rw [hstarP, P, Finset.sum_mul, Finset.mul_sum]
      calc ∑ i : ι, ∑ j : ι, ∑ k : Fin 6, ∑ l : Fin 6,
              (v k i * star (v k j)) * (v l j * star (v l i))
          = ∑ i : ι, ∑ k : Fin 6, ∑ l : Fin 6, ∑ j : ι,
              (v k i * star (v l i)) * (star (v k j) * v l j) := by
            refine Finset.sum_congr rfl fun i _ => ?_
            rw [Finset.sum_comm]
            refine Finset.sum_congr rfl fun k _ => ?_
            rw [Finset.sum_comm]
            refine Finset.sum_congr rfl fun l _ => Finset.sum_congr rfl fun j _ => by ring
        _ = ∑ k : Fin 6, ∑ l : Fin 6,
              (∑ i : ι, star (v l i) * v k i) * (∑ j : ι, star (v k j) * v l j) := by
            rw [Finset.sum_comm]
            refine Finset.sum_congr rfl fun k _ => ?_
            rw [Finset.sum_comm]
            refine Finset.sum_congr rfl fun l _ => ?_
            simp_rw [← Finset.mul_sum, ← Finset.sum_mul]
            congr 1
            exact Finset.sum_congr rfl fun i _ => mul_comm _ _
        _ = ∑ k : Fin 6, ∑ l : Fin 6,
              (if l = k then (1 : ℂ) else 0) * (if k = l then (1 : ℂ) else 0) := by
            refine Finset.sum_congr rfl fun k _ => Finset.sum_congr rfl fun l _ => ?_
            rw [horth l k, horth k l]
        _ = (6 : ℂ) := by
            simp
    have htrP : ∑ i : ι, P i i = (6 : ℂ) := by
      calc ∑ i : ι, ∑ k : Fin 6, v k i * star (v k i)
          = ∑ k : Fin 6, ∑ i : ι, star (v k i) * v k i := by
            rw [Finset.sum_comm]
            refine Finset.sum_congr rfl fun k _ => Finset.sum_congr rfl fun i _ => mul_comm _ _
        _ = ∑ k : Fin 6, (1 : ℂ) := by
            refine Finset.sum_congr rfl fun k _ => ?_
            simpa using horth k k
        _ = (6 : ℂ) := by simp
    have hQQC : ∑ i : ι, ∑ j : ι, star (Q j i) * Q j i = (4 : ℂ) := by
      have hexp : ∀ i j : ι, star (Q j i) * Q j i =
          star (P j i) * P j i -
            (if j = i then (1 / 3 : ℂ) * P i i else 0) -
            (if j = i then (1 / 3 : ℂ) * star (P i i) else 0) +
            (if j = i then (1 / 9 : ℂ) else 0) := by
        intro i j
        by_cases hij : j = i
        · subst hij
          simp only [Q, ↓reduceIte, star_sub, star_div₀, star_one, star_ofNat]
          ring
        · simp [Q, hij]
      simp only [hexp, Finset.sum_add_distrib, Finset.sum_sub_distrib, Finset.sum_ite_eq',
        Finset.mem_univ, ↓reduceIte, ← Finset.mul_sum]
      have hstarTr : ∑ i : ι, star (P i i) = (6 : ℂ) := by
        rw [← star_sum, htrP]; norm_num
      rw [hPP, htrP, hstarTr, Finset.sum_const, Finset.card_univ, hcard]
      norm_num
    have hns : ∀ z : ℂ, Complex.normSq z = (star z * z).re := by
      intro z
      simp [Complex.normSq_apply, Complex.mul_re]
    rw [Fintype.sum_prod_type]
    simp_rw [hns]
    have hsum2 : ∑ x : ι, ∑ y : ι, (star (Q y x) * Q y x).re =
        (∑ x : ι, ∑ y : ι, star (Q y x) * Q y x).re := by
      rw [Complex.re_sum]
      refine Finset.sum_congr rfl fun x _ => (Complex.re_sum _ _).symm
    rw [hsum2, hQQC]
    norm_num
  rw [htr]
  have hcs := abs_sum_re_mul_le (fun p : ι × ι => Q p.2 p.1) (fun p : ι × ι => A p.1 p.2)
  have hA : ∑ p : ι × ι, Complex.normSq (A p.1 p.2) = ∑ i : ι, ∑ j : ι, Complex.normSq (A i j) :=
    Fintype.sum_prod_type _
  rw [hQ_norm, show Real.sqrt 4 = 2 by norm_num, hA] at hcs
  exact hcs

/-- Finite Bessel's inequality for 6 orthonormal vectors in `ι → ℂ`. -/
lemma orthonormal_bessel {ι : Type*} [Fintype ι]
    (v : Fin 6 → (ι → ℂ))
    (horth : ∀ k l : Fin 6, ∑ j : ι, star (v k j) * v l j = if k = l then 1 else 0)
    (w : ι → ℂ) :
    ∑ k : Fin 6, Complex.normSq (∑ j : ι, star (v k j) * w j) ≤
      ∑ j : ι, Complex.normSq (w j) := by
  let c : Fin 6 → ℂ := fun k => ∑ j : ι, star (v k j) * w j
  have hnn : 0 ≤ ∑ j : ι, Complex.normSq (w j - ∑ k : Fin 6, c k * v k j) :=
    Finset.sum_nonneg fun j _ => Complex.normSq_nonneg _
  have hns : ∀ z : ℂ, Complex.normSq z = (star z * z).re := by
    intro z; simp [Complex.normSq_apply, Complex.mul_re]
  have hdiffC : ∑ j : ι, star (w j - ∑ k : Fin 6, c k * v k j) * (w j - ∑ k : Fin 6, c k * v k j) =
      (∑ j : ι, star (w j) * w j) - ∑ k : Fin 6, star (c k) * c k := by
    have hexp : ∀ j : ι,
        star (w j - ∑ k : Fin 6, c k * v k j) * (w j - ∑ k : Fin 6, c k * v k j) =
          star (w j) * w j -
            (∑ k : Fin 6, star (c k) * (star (v k j) * w j)) -
            (∑ k : Fin 6, c k * (star (w j) * v k j)) +
            (∑ k : Fin 6, ∑ l : Fin 6, star (c k) * c l * (star (v k j) * v l j)) := by
      intro j
      have h1 : (star (w j) - ∑ k : Fin 6, star (c k) * star (v k j)) *
          (w j - ∑ l : Fin 6, c l * v l j) =
          star (w j) * w j -
            (∑ k : Fin 6, star (c k) * star (v k j)) * w j -
            star (w j) * (∑ l : Fin 6, c l * v l j) +
            (∑ k : Fin 6, star (c k) * star (v k j)) * (∑ l : Fin 6, c l * v l j) := by ring
      rw [star_sub, star_sum]
      simp_rw [star_mul']
      rw [h1, Finset.sum_mul, Finset.mul_sum, Finset.sum_mul]
      congr 1; congr 1; congr 1
      · refine Finset.sum_congr rfl fun k _ => by ring
      · refine Finset.sum_congr rfl fun k _ => by ring
      · refine Finset.sum_congr rfl fun k _ => ?_
        rw [Finset.mul_sum]
        exact Finset.sum_congr rfl fun l _ => by ring
    simp_rw [hexp, Finset.sum_add_distrib, Finset.sum_sub_distrib]
    have ht1 : ∑ j : ι, ∑ k : Fin 6, star (c k) * (star (v k j) * w j) =
        ∑ k : Fin 6, star (c k) * c k := by
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun k _ => by rw [← Finset.mul_sum]
    have ht2 : ∑ j : ι, ∑ k : Fin 6, c k * (star (w j) * v k j) =
        ∑ k : Fin 6, star (c k) * c k := by
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun k _ => ?_
      rw [← Finset.mul_sum]
      have hsc : ∑ j : ι, star (w j) * v k j = star (c k) := by
        simp only [c, star_sum, star_mul', star_star]
        exact Finset.sum_congr rfl fun j _ => mul_comm _ _
      rw [hsc, mul_comm]
    have ht3 : ∑ j : ι, ∑ k : Fin 6, ∑ l : Fin 6, star (c k) * c l * (star (v k j) * v l j) =
        ∑ k : Fin 6, star (c k) * c k := by
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun k _ => ?_
      rw [Finset.sum_comm]
      calc ∑ l : Fin 6, ∑ j : ι, star (c k) * c l * (star (v k j) * v l j)
          = ∑ l : Fin 6, star (c k) * c l * (if k = l then (1 : ℂ) else 0) := by
            refine Finset.sum_congr rfl fun l _ => by rw [← Finset.mul_sum, horth k l]
        _ = star (c k) * c k := by simp
    rw [ht1, ht2, ht3]; ring
  have hre : ∑ j : ι, Complex.normSq (w j - ∑ k : Fin 6, c k * v k j) =
      (∑ j : ι, Complex.normSq (w j)) - ∑ k : Fin 6, Complex.normSq (c k) := by
    simp_rw [hns]
    rw [← Complex.re_sum, hdiffC, Complex.sub_re, Complex.re_sum, Complex.re_sum]
  linarith

/-- Any subspace of `ι → ℂ` of dimension `≥ 6` admits an orthonormal family of size 6. -/
lemma exists_orthonormal_fin6_of_ge {ι : Type*} [Fintype ι] [DecidableEq ι]
    (U : Submodule ℂ (ι → ℂ)) (hU : 6 ≤ Module.finrank ℂ U) :
    ∃ v : Fin 6 → (ι → ℂ),
      (∀ k, v k ∈ U) ∧
      (∀ k l : Fin 6, ∑ j : ι, star (v k j) * v l j = if k = l then 1 else 0) := by
  let e := (EuclideanSpace.equiv ι ℂ).symm
  let U' : Submodule ℂ (EuclideanSpace ℂ ι) := U.map e.toLinearMap
  have hU'_rank : 6 ≤ Module.finrank ℂ U' := by
    rw [LinearEquiv.finrank_map_eq]; exact hU
  let b0 := stdOrthonormalBasis ℂ U'
  let v : Fin 6 → (ι → ℂ) := fun k j => (b0 (Fin.castLE hU'_rank k) : EuclideanSpace ℂ ι).ofLp j
  refine ⟨v, ?_, ?_⟩
  · intro k
    have hk : (b0 (Fin.castLE hU'_rank k) : EuclideanSpace ℂ ι) ∈ U' := (b0 (Fin.castLE hU'_rank k)).property
    rcases hk with ⟨x, hx, hxe⟩
    have hvx : v k = x := by
      ext j
      have := congr_arg (fun y : EuclideanSpace ℂ ι => y.ofLp j) hxe
      simpa [v, e] using this.symm
    rwa [hvx]
  · intro k l
    have hinner : @inner ℂ U' _ (b0 (Fin.castLE hU'_rank k)) (b0 (Fin.castLE hU'_rank l)) =
        if Fin.castLE hU'_rank k = Fin.castLE hU'_rank l then 1 else 0 :=
      orthonormal_iff_ite.mp b0.orthonormal (Fin.castLE hU'_rank k) (Fin.castLE hU'_rank l)
    have hite : (if Fin.castLE hU'_rank k = Fin.castLE hU'_rank l then (1 : ℂ) else 0) =
        if k = l then 1 else 0 := by
      by_cases hkl : k = l
      · subst hkl; simp
      · have hne : Fin.castLE hU'_rank k ≠ Fin.castLE hU'_rank l := fun h => hkl (Fin.castLE_injective hU'_rank h)
        simp [hkl, hne]
    have hinner_eq : @inner ℂ U' _ (b0 (Fin.castLE hU'_rank k)) (b0 (Fin.castLE hU'_rank l)) =
        ∑ j : ι, star (v k j) * v l j := by
      change @inner ℂ (EuclideanSpace ℂ ι) _
        (b0 (Fin.castLE hU'_rank k) : EuclideanSpace ℂ ι)
        (b0 (Fin.castLE hU'_rank l) : EuclideanSpace ℂ ι) = _
      rw [PiLp.inner_apply]
      refine Finset.sum_congr rfl fun j _ => by simp [v, mul_comm]
    rw [← hinner_eq, hinner, hite]

/-- Any 6-dimensional subspace of `ι → ℂ` admits an orthonormal basis of size 6. -/
lemma exists_orthonormal_fin6 {ι : Type*} [Fintype ι] [DecidableEq ι]
    (U : Submodule ℂ (ι → ℂ)) (hU : Module.finrank ℂ U = 6) :
    ∃ v : Fin 6 → (ι → ℂ),
      (∀ k, v k ∈ U) ∧
      (∀ k l : Fin 6, ∑ j : ι, star (v k j) * v l j = if k = l then 1 else 0) :=
  exists_orthonormal_fin6_of_ge U (by omega)

/-- Spectral dichotomy for Hermitian matrices: if `|ι| + 1 = p + q`, either there is a `p`-dim
subspace where `x* H x ≤ -η ‖x‖²` (`η > 0`), or a `q`-dim subspace where `x* H x ≥ 0`. -/
lemma hermitian_dichotomy {ι : Type*} [Fintype ι] [DecidableEq ι]
    (H : Matrix ι ι ℂ) (hH : H.IsHermitian) {p q : ℕ} (hpq : Fintype.card ι + 1 = p + q)
    (hp : 0 < p) :
    (∃ S : Submodule ℂ (ι → ℂ), Module.finrank ℂ S = p ∧
      ∃ η : ℝ, 0 < η ∧ ∀ x ∈ S,
        (∑ a : ι, ∑ b : ι, star (x a) * H a b * x b).re ≤
          -η * ∑ a : ι, Complex.normSq (x a)) ∨
    (∃ U : Submodule ℂ (ι → ℂ), Module.finrank ℂ U = q ∧
      ∀ x ∈ U, 0 ≤ (∑ a : ι, ∑ b : ι, star (x a) * H a b * x b).re) := by
  let b := hH.eigenvectorBasis
  let ev : ι → ℝ := hH.eigenvalues
  let vec : ι → (ι → ℂ) := fun k a => (b k).ofLp a
  have horth : ∀ k l : ι,
      ∑ a : ι, star (vec k a) * vec l a = if k = l then 1 else 0 := by
    intro k l
    have hinner : @inner ℂ (EuclideanSpace ℂ ι) _ (b k) (b l) = if k = l then 1 else 0 :=
      orthonormal_iff_ite.mp b.orthonormal k l
    rw [PiLp.inner_apply] at hinner
    rw [← hinner]
    refine Finset.sum_congr rfl fun a _ => by simp [vec, mul_comm]
  have heig : ∀ k : ι, ∀ a : ι,
      ∑ c : ι, H a c * vec k c = (ev k : ℂ) * vec k a := by
    intro k a
    have hmul := congr_fun (hH.mulVec_eigenvectorBasis k) a
    simpa [Matrix.mulVec, dotProduct, vec, ev, mul_comm] using hmul
  have hli : LinearIndependent ℂ vec := by
    rw [Fintype.linearIndependent_iff]
    intro c hc k
    have hzero : ∑ a : ι, star (vec k a) * (∑ l : ι, c l • vec l) a = 0 := by
      rw [hc]; simp
    simp only [Finset.sum_apply, Pi.smul_apply, smul_eq_mul, Finset.mul_sum] at hzero
    rw [Finset.sum_comm] at hzero
    have hsimp : ∑ l : ι, ∑ a : ι, star (vec k a) * (c l * vec l a) = c k := by
      calc ∑ l, ∑ a, star (vec k a) * (c l * vec l a)
          = ∑ l, c l * (∑ a, star (vec k a) * vec l a) := by
            refine Finset.sum_congr rfl fun l _ => ?_
            rw [Finset.mul_sum]
            exact Finset.sum_congr rfl fun a _ => by ring
        _ = ∑ l, c l * (if k = l then (1 : ℂ) else 0) := by
            refine Finset.sum_congr rfl fun l _ => by rw [horth k l]
        _ = c k := by simp
    rwa [hsimp] at hzero
  let spanMap : ∀ I : Finset ι, (I → ℂ) →ₗ[ℂ] (ι → ℂ) := fun I =>
    { toFun := fun c => ∑ k : I, c k • vec k.val
      map_add' := fun c1 c2 => by
        ext a; simp [add_smul, Finset.sum_add_distrib]
      map_smul' := fun r c => by
        ext a; simp [Finset.mul_sum, mul_assoc] }
  have hspan_inj : ∀ I : Finset ι, Function.Injective (spanMap I) := by
    intro I c1 c2 h
    have hdiff : spanMap I (c1 - c2) = 0 := by rw [map_sub, h, sub_self]
    let d : ι → ℂ := fun k => if hk : k ∈ I then (c1 - c2) ⟨k, hk⟩ else 0
    have hd : ∑ k : ι, d k • vec k = 0 := by
      have h1 : ∑ k : ι, d k • vec k = ∑ k ∈ I, d k • vec k := by
        symm
        refine Finset.sum_subset (Finset.subset_univ I) fun k _ hk => ?_
        simp [d, hk]
      have h2 : ∑ k ∈ I, d k • vec k = spanMap I (c1 - c2) := by
        rw [← Finset.sum_coe_sort]
        exact Finset.sum_congr rfl fun k _ => by simp [d, k.property]
      rw [h1, h2, hdiff]
    have hd0 := Fintype.linearIndependent_iff.mp hli d hd
    ext k
    have hk0 := hd0 k.val
    simp only [d, k.property, ↓reduceDIte, Pi.sub_apply, sub_eq_zero] at hk0
    exact hk0
  have hspan_rank : ∀ I : Finset ι,
      Module.finrank ℂ (LinearMap.range (spanMap I)) = I.card := by
    intro I
    rw [LinearMap.finrank_range_of_inj (hspan_inj I), Module.finrank_pi, Fintype.card_coe]
  have hquad_span : ∀ (I : Finset ι) (c : I → ℂ),
      (∑ a : ι, Complex.normSq (spanMap I c a) = ∑ k : I, Complex.normSq (c k)) ∧
      ((∑ a : ι, ∑ d : ι, star (spanMap I c a) * H a d * spanMap I c d).re =
        ∑ k : I, ev k.val * Complex.normSq (c k)) := by
    intro I c
    have hns : ∀ z : ℂ, Complex.normSq z = (star z * z).re := by
      intro z; simp [Complex.normSq_apply, Complex.mul_re]
    have h1C : ∑ a : ι, star (spanMap I c a) * spanMap I c a = ∑ k : I, star (c k) * c k := by
      simp only [spanMap, LinearMap.coe_mk, AddHom.coe_mk, Finset.sum_apply, Pi.smul_apply,
        smul_eq_mul, star_sum, star_mul', Finset.sum_mul, Finset.mul_sum]
      calc ∑ a : ι, ∑ l : I, ∑ k : I, (star (c k) * star (vec k.val a)) * (c l * vec l.val a)
          = ∑ a : ι, ∑ k : I, ∑ l : I, (star (c k) * star (vec k.val a)) * (c l * vec l.val a) :=
            Finset.sum_congr rfl fun a _ => Finset.sum_comm
        _ = ∑ k : I, ∑ l : I, (star (c k) * c l) * ∑ a : ι, star (vec k.val a) * vec l.val a := by
            rw [Finset.sum_comm]
            refine Finset.sum_congr rfl fun k _ => ?_
            rw [Finset.sum_comm]
            refine Finset.sum_congr rfl fun l _ => ?_
            rw [Finset.mul_sum]
            exact Finset.sum_congr rfl fun a _ => by ring
        _ = ∑ k : I, ∑ l : I, (star (c k) * c l) * (if k.val = l.val then (1 : ℂ) else 0) := by
            refine Finset.sum_congr rfl fun k _ => Finset.sum_congr rfl fun l _ => by
              rw [horth k.val l.val]
        _ = ∑ k : I, star (c k) * c k := by
            refine Finset.sum_congr rfl fun k _ => ?_
            have : ∀ l : I, (if k.val = l.val then (1 : ℂ) else 0) = if k = l then 1 else 0 :=
              fun l => by by_cases h : k = l <;> simp [h]
            simp_rw [this]
            simp
    have h2C : ∑ a : ι, ∑ d : ι, star (spanMap I c a) * H a d * spanMap I c d =
        ∑ k : I, (ev k.val : ℂ) * (star (c k) * c k) := by
      have hHvec : ∀ a : ι, ∑ d : ι, H a d * spanMap I c d =
          ∑ l : I, ((ev l.val : ℂ) * c l) * vec l.val a := by
        intro a
        simp only [spanMap, LinearMap.coe_mk, AddHom.coe_mk, Finset.sum_apply, Pi.smul_apply,
          smul_eq_mul, Finset.mul_sum]
        rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun l _ => ?_
        calc ∑ d : ι, H a d * (c l * vec l.val d)
            = c l * ∑ d : ι, H a d * vec l.val d := by
              rw [Finset.mul_sum]; exact Finset.sum_congr rfl fun d _ => by ring
          _ = c l * ((ev l.val : ℂ) * vec l.val a) := by rw [heig l.val a]
          _ = (ev l.val : ℂ) * c l * vec l.val a := by ring
      calc ∑ a : ι, ∑ d : ι, star (spanMap I c a) * H a d * spanMap I c d
          = ∑ a : ι, star (spanMap I c a) * ∑ d : ι, H a d * spanMap I c d := by
            refine Finset.sum_congr rfl fun a _ => ?_
            rw [Finset.mul_sum]; exact Finset.sum_congr rfl fun d _ => by ring
        _ = ∑ a : ι, (∑ k : I, star (c k) * star (vec k.val a)) *
              (∑ l : I, ((ev l.val : ℂ) * c l) * vec l.val a) := by
            refine Finset.sum_congr rfl fun a _ => ?_
            rw [hHvec a]
            simp [spanMap, star_sum, star_mul']
        _ = ∑ k : I, ∑ l : I,
              (star (c k) * ((ev l.val : ℂ) * c l)) * ∑ a : ι, star (vec k.val a) * vec l.val a := by
            simp_rw [Finset.sum_mul, Finset.mul_sum]
            rw [Finset.sum_comm]
            refine Finset.sum_congr rfl fun k _ => ?_
            rw [Finset.sum_comm]
            refine Finset.sum_congr rfl fun l _ => ?_
            exact Finset.sum_congr rfl fun a _ => by ring
        _ = ∑ k : I, (ev k.val : ℂ) * (star (c k) * c k) := by
            refine Finset.sum_congr rfl fun k _ => ?_
            have : ∀ l : I, ∑ a : ι, star (vec k.val a) * vec l.val a =
                if k = l then (1 : ℂ) else 0 := fun l => by
              rw [horth k.val l.val]; by_cases h : k = l <;> simp [h]
            simp_rw [this]
            simp only [mul_ite, mul_one, mul_zero, Finset.sum_ite_eq, Finset.mem_univ, ↓reduceIte]
            ring
    constructor
    · simp_rw [hns]
      rw [← Complex.re_sum, h1C, Complex.re_sum]
    · rw [h2C, Complex.re_sum]
      refine Finset.sum_congr rfl fun k _ => ?_
      rw [Complex.re_ofReal_mul, ← hns]
  let negSet : Finset ι := Finset.univ.filter (fun k => ev k < 0)
  let nnSet : Finset ι := Finset.univ.filter (fun k => 0 ≤ ev k)
  have hpart : negSet.card + nnSet.card = Fintype.card ι := by
    have hdisj : Disjoint negSet nnSet := by
      rw [Finset.disjoint_left]
      intro k hk1 hk2
      simp only [negSet, nnSet, Finset.mem_filter, Finset.mem_univ, true_and] at hk1 hk2
      linarith
    have hunion : negSet ∪ nnSet = Finset.univ := by
      ext k
      simp only [negSet, nnSet, Finset.mem_union, Finset.mem_filter, Finset.mem_univ, true_and,
        iff_true]
      exact lt_or_ge (ev k) 0
    rw [← Finset.card_union_of_disjoint hdisj, hunion, Finset.card_univ]
  by_cases hneg : p ≤ negSet.card
  · left
    obtain ⟨I, hIsub, hIcard⟩ := Finset.exists_subset_card_eq hneg
    have hIne : I.Nonempty := Finset.card_pos.mp (by omega)
    let η : ℝ := I.inf' hIne (fun k => -ev k)
    have hη_pos : 0 < η := by
      rw [Finset.lt_inf'_iff]
      intro k hk
      have hlt : ev k < 0 := (Finset.mem_filter.mp (hIsub hk)).2
      linarith
    refine ⟨LinearMap.range (spanMap I), by rw [hspan_rank I, hIcard], η, hη_pos, ?_⟩
    rintro x ⟨c, rfl⟩
    obtain ⟨h1, h2⟩ := hquad_span I c
    rw [h1, h2, Finset.mul_sum]
    refine Finset.sum_le_sum fun k _ => ?_
    have hk_le : η ≤ -ev k.val := Finset.inf'_le (fun j => -ev j) k.property
    have : ev k.val ≤ -η := by linarith
    exact mul_le_mul_of_nonneg_right this (Complex.normSq_nonneg _)
  · right
    have hnn : q ≤ nnSet.card := by omega
    obtain ⟨J, hJsub, hJcard⟩ := Finset.exists_subset_card_eq hnn
    refine ⟨LinearMap.range (spanMap J), by rw [hspan_rank J, hJcard], ?_⟩
    rintro x ⟨c, rfl⟩
    obtain ⟨_, h2⟩ := hquad_span J c
    rw [h2]
    refine Finset.sum_nonneg fun k _ => ?_
    have hge : 0 ≤ ev k.val := (Finset.mem_filter.mp (hJsub k.property)).2
    exact mul_nonneg hge (Complex.normSq_nonneg _)

/-!
## Section 6.1: Part B Mode Tables, Orbit Size Bound, and Pure-`Nat` Orbit Certificates
-/

def L2N : List (ℕ × ℕ × ℕ) :=
  [(1, 3, 4), (1, 4, 3), (1, 4, 5), (1, 5, 4), (2, 2, 2), (2, 2, 4), (2, 3, 3), (2, 3, 5), (2, 4, 2), (2, 4, 4), (2, 4, 6), (2, 5, 3), (2, 5, 5), (2, 6, 4), (3, 1, 4), (3, 2, 3), (3, 2, 5), (3, 3, 2), (3, 3, 4), (3, 3, 6), (3, 4, 1), (3, 4, 3), (3, 4, 5), (3, 5, 2), (3, 5, 4), (3, 5, 6), (3, 6, 3), (3, 6, 5), (4, 1, 3), (4, 1, 5), (4, 2, 2), (4, 2, 4), (4, 2, 6), (4, 3, 1), (4, 3, 3), (4, 3, 5), (4, 4, 2), (4, 4, 4), (4, 4, 6), (4, 5, 1), (4, 5, 3), (4, 5, 5), (4, 6, 2), (4, 6, 4), (5, 1, 4), (5, 2, 3), (5, 2, 5), (5, 3, 2), (5, 3, 4), (5, 3, 6), (5, 4, 1), (5, 4, 3), (5, 4, 5), (5, 5, 2), (5, 5, 4), (5, 6, 3), (6, 2, 4), (6, 3, 3), (6, 3, 5), (6, 4, 2), (6, 4, 4), (6, 5, 3)]

def T2N : List (ℕ × ℕ × ℕ) :=
  [(1, 2, 3), (1, 3, 2), (2, 1, 3), (2, 3, 1), (3, 1, 2), (3, 2, 1), (5, 5, 6), (5, 6, 5), (6, 5, 5)]

def below3N : List (ℕ × ℕ × ℕ) :=
  [(1, 3, 4), (1, 4, 3), (1, 4, 5), (1, 5, 4), (2, 2, 2), (2, 2, 4), (2, 3, 3), (2, 3, 5), (2, 4, 2), (2, 4, 4), (2, 4, 6), (2, 5, 3), (2, 5, 5), (2, 6, 4), (3, 1, 4), (3, 2, 3), (3, 2, 5), (3, 3, 2), (3, 3, 4), (3, 3, 6), (3, 4, 1), (3, 4, 3), (3, 4, 5), (3, 5, 2), (3, 5, 4), (3, 5, 6), (3, 6, 3), (3, 6, 5), (4, 1, 3), (4, 1, 5), (4, 2, 2), (4, 2, 4), (4, 2, 6), (4, 3, 1), (4, 3, 3), (4, 3, 5), (4, 4, 2), (4, 4, 4), (4, 4, 6), (4, 5, 1), (4, 5, 3), (4, 5, 5), (4, 6, 2), (4, 6, 4), (5, 1, 4), (5, 2, 3), (5, 2, 5), (5, 3, 2), (5, 3, 4), (5, 3, 6), (5, 4, 1), (5, 4, 3), (5, 4, 5), (5, 5, 2), (5, 5, 4), (5, 5, 6), (5, 6, 3), (5, 6, 5), (6, 2, 4), (6, 3, 3), (6, 3, 5), (6, 4, 2), (6, 4, 4), (6, 5, 3), (6, 5, 5)]

def S3N : List (ℕ × ℕ × ℕ) :=
  [(1, 2, 3), (1, 3, 2), (2, 1, 3), (2, 3, 1), (3, 1, 2), (3, 2, 1), (4, 6, 6), (6, 4, 6), (6, 6, 4)]

def H3N : List (ℕ × ℕ × ℕ) :=
  [(0, 2, 2), (0, 2, 4), (0, 3, 3), (0, 3, 5), (0, 4, 2), (0, 4, 4), (0, 4, 6), (0, 5, 3), (0, 5, 5), (0, 6, 4), (1, 1, 2), (1, 1, 4), (1, 1, 6), (1, 2, 1), (1, 2, 5), (1, 3, 6), (1, 4, 1), (1, 4, 7), (1, 5, 2), (1, 5, 6), (1, 6, 1), (1, 6, 3), (1, 6, 5), (1, 7, 4), (2, 0, 2), (2, 0, 4), (2, 1, 1), (2, 1, 5), (2, 2, 0), (2, 2, 6), (2, 3, 7), (2, 4, 0), (2, 5, 1), (2, 5, 7), (2, 6, 2), (2, 6, 6), (2, 7, 3), (2, 7, 5), (3, 0, 3), (3, 0, 5), (3, 1, 6), (3, 2, 7), (3, 3, 0), (3, 3, 8), (3, 4, 7), (3, 5, 0), (3, 6, 1), (3, 6, 7), (3, 7, 2), (3, 7, 4), (3, 7, 6), (3, 8, 3), (4, 0, 2), (4, 0, 4), (4, 0, 6), (4, 1, 1), (4, 1, 7), (4, 2, 0), (4, 3, 7), (4, 4, 0), (4, 4, 8), (4, 5, 7), (4, 6, 0), (4, 7, 1), (4, 7, 3), (4, 7, 5), (4, 8, 4), (5, 0, 3), (5, 0, 5), (5, 1, 2), (5, 1, 6), (5, 2, 1), (5, 2, 7), (5, 3, 0), (5, 4, 7), (5, 5, 0), (5, 6, 1), (5, 6, 7), (5, 7, 2), (5, 7, 4), (5, 7, 6), (6, 0, 4), (6, 1, 1), (6, 1, 3), (6, 1, 5), (6, 2, 2), (6, 2, 6), (6, 3, 1), (6, 3, 7), (6, 4, 0), (6, 5, 1), (6, 5, 7), (6, 6, 2), (6, 6, 6), (6, 7, 3), (6, 7, 5), (7, 1, 4), (7, 2, 3), (7, 2, 5), (7, 3, 2), (7, 3, 4), (7, 3, 6), (7, 4, 1), (7, 4, 3), (7, 4, 5), (7, 5, 2), (7, 5, 4), (7, 5, 6), (7, 6, 3), (7, 6, 5), (8, 3, 3), (8, 4, 4)]

def orbsTT : List (ℕ × ℕ × ℕ) :=
  [(1, 1, 0), (2, 1, 1), (2, 2, 0), (4, 3, 3), (4, 4, 2), (5, 3, 2)]

def orbsTL : List (ℕ × ℕ × ℕ) :=
  [(1, 1, 0), (2, 0, 0), (2, 1, 1), (2, 2, 0), (2, 2, 2), (3, 1, 0), (3, 2, 1), (3, 3, 0), (3, 3, 2), (4, 0, 0), (4, 1, 1), (4, 2, 0), (4, 2, 2), (4, 3, 1), (4, 3, 3), (4, 4, 0), (5, 1, 0), (5, 2, 1), (5, 3, 0)]

def orbsSS : List (ℕ × ℕ × ℕ) :=
  [(1, 1, 0), (2, 1, 1), (2, 2, 0), (4, 3, 3), (5, 3, 2), (5, 4, 1)]

def orbsSH : List (ℕ × ℕ × ℕ) :=
  [(1, 1, 0), (2, 0, 0), (2, 1, 1), (2, 2, 0), (2, 2, 2), (3, 1, 0), (3, 2, 1), (3, 3, 0), (3, 3, 2), (4, 0, 0), (4, 1, 1), (4, 2, 0), (4, 2, 2), (4, 3, 1), (4, 3, 3), (4, 4, 0), (4, 4, 2), (4, 4, 4), (5, 1, 0), (5, 2, 1), (5, 3, 0), (5, 3, 2), (5, 4, 1), (5, 4, 3), (5, 5, 0), (5, 5, 2), (6, 0, 0), (6, 1, 1), (6, 2, 0), (6, 2, 2), (6, 3, 1), (6, 3, 3), (6, 4, 0), (6, 4, 2), (7, 1, 0), (7, 2, 1)]

def absDiff (a b : ℕ) : ℕ := if a ≥ b then a - b else b - a

def orbRepN (m n : ℕ × ℕ × ℕ) : ℕ × ℕ × ℕ :=
  sort3Desc (absDiff m.1 n.1) (absDiff m.2.1 n.2.1) (absDiff m.2.2 n.2.2)

def orbSizeFormula (r : ℕ × ℕ × ℕ) : ℕ :=
  let a := r.1; let b := r.2.1; let c := r.2.2
  let s := (if a > 0 then 2 else 1) * (if b > 0 then 2 else 1) * (if c > 0 then 2 else 1)
  let p := if a = b ∧ b = c then 1 else if a = b ∨ b = c ∨ a = c then 3 else 6
  s * p

def norm5Sq (e : ℕ × ℕ × ℕ) : ℕ :=
  diffSq (5 * e.1) 18 + diffSq (5 * e.2.1) 18 + diffSq (5 * e.2.2) 18

def dot5Sq (m n : ℕ × ℕ × ℕ) : ℕ :=
  diffSq (25 * (m.1 * n.1 + m.2.1 * n.2.1 + m.2.2 * n.2.2) + 972)
         (90 * (m.1 + n.1 + m.2.1 + n.2.1 + m.2.2 + n.2.2))

def norm10Sq (e : ℕ × ℕ × ℕ) : ℕ :=
  diffSq (10 * e.1) 37 + diffSq (10 * e.2.1) 37 + diffSq (10 * e.2.2) 37

def dot10Sq (m n : ℕ × ℕ × ℕ) : ℕ :=
  diffSq (100 * (m.1 * n.1 + m.2.1 * n.2.1 + m.2.2 * n.2.2) + 4107)
         (370 * (m.1 + n.1 + m.2.1 + n.2.1 + m.2.2 + n.2.2))

def ceilDiv (a b : ℕ) : ℕ := (a + b - 1) / b

noncomputable def v2R : Fin 3 → ℝ := fun _ => (2 / 5 : ℝ)
noncomputable def v3R : Fin 3 → ℝ := fun _ => (3 / 10 : ℝ)

lemma absDiff_eq_natAbs (a b : ℕ) :
    absDiff a b = (((a : ℤ) - 4) - ((b : ℤ) - 4)).natAbs := by
  unfold absDiff
  by_cases h : a ≥ b <;> simp [h] <;> omega

lemma orbRepN_eq_orbRepZ (m n : ℕ × ℕ × ℕ) :
    orbRepN m n = orbRepZ (decodeD3 m - decodeD3 n) := by
  unfold orbRepN orbRepZ decodeD3
  simp only [Pi.sub_apply, Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_two,
    Matrix.head_cons, Matrix.tail_cons, absDiff_eq_natAbs]

lemma norm5Sq_cast (e : ℕ × ℕ × ℕ) :
    ((norm5Sq e : ℕ) : ℝ) = 25 * normSqR (v2R + fun i => (decodeD3 e i : ℝ)) := by
  simp only [norm5Sq, Nat.cast_add, diffSq_cast_real, normSqR, Fin.sum_univ_three, Pi.add_apply,
    v2R, decodeD3, Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_two,
    Matrix.head_cons, Matrix.tail_cons, Int.cast_sub, Int.cast_natCast, Int.cast_ofNat,
    Nat.cast_mul, Nat.cast_ofNat]
  ring

lemma dot5Sq_cast (m n : ℕ × ℕ × ℕ) :
    ((dot5Sq m n : ℕ) : ℝ) =
      (25 * dotR (v2R + fun i => (decodeD3 m i : ℝ)) (v2R + fun i => (decodeD3 n i : ℝ))) ^ 2 := by
  simp only [dot5Sq, diffSq_cast_real, dotR, Fin.sum_univ_three, Pi.add_apply, v2R, decodeD3,
    Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_two,
    Matrix.head_cons, Matrix.tail_cons, Int.cast_sub, Int.cast_natCast, Int.cast_ofNat,
    Nat.cast_add, Nat.cast_mul, Nat.cast_ofNat]
  ring

lemma norm10Sq_cast (e : ℕ × ℕ × ℕ) :
    ((norm10Sq e : ℕ) : ℝ) = 100 * normSqR (v3R + fun i => (decodeD3 e i : ℝ)) := by
  simp only [norm10Sq, Nat.cast_add, diffSq_cast_real, normSqR, Fin.sum_univ_three, Pi.add_apply,
    v3R, decodeD3, Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_two,
    Matrix.head_cons, Matrix.tail_cons, Int.cast_sub, Int.cast_natCast, Int.cast_ofNat,
    Nat.cast_mul, Nat.cast_ofNat]
  ring

lemma dot10Sq_cast (m n : ℕ × ℕ × ℕ) :
    ((dot10Sq m n : ℕ) : ℝ) =
      (100 * dotR (v3R + fun i => (decodeD3 m i : ℝ)) (v3R + fun i => (decodeD3 n i : ℝ))) ^ 2 := by
  simp only [dot10Sq, diffSq_cast_real, dotR, Fin.sum_univ_three, Pi.add_apply, v3R, decodeD3,
    Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_two,
    Matrix.head_cons, Matrix.tail_cons, Int.cast_sub, Int.cast_natCast, Int.cast_ofNat,
    Nat.cast_add, Nat.cast_mul, Nat.cast_ofNat]
  ring

lemma le_ceilDiv_cast {a b : ℕ} (hb : 0 < b) :
    (a : ℝ) / (b : ℝ) ≤ (ceilDiv a b : ℝ) := by
  have hbR : (0 : ℝ) < (b : ℝ) := by exact_mod_cast hb
  rw [div_le_iff₀ hbR]
  have hnat : a ≤ ceilDiv a b * b := by
    unfold ceilDiv
    have hdiv := Nat.div_add_mod (a + b - 1) b
    have hmod : (a + b - 1) % b < b := Nat.mod_lt _ hb
    rw [mul_comm] at hdiv
    omega
  exact_mod_cast hnat

lemma orbSizeFormula_pos (r : ℕ × ℕ × ℕ) : 0 < orbSizeFormula r := by
  unfold orbSizeFormula
  dsimp only
  split_ifs <;> positivity

lemma orbSizeFormula_le_ohOrbitZ_card (r : ℕ × ℕ × ℕ) :
    orbSizeFormula r ≤ (ohOrbitZ (repToVec r)).card := by
  rcases r with ⟨a, b, c⟩
  set d := repToVec (a, b, c)
  let stab : Finset OhElem := Finset.univ.filter (fun g => ohActZ g d = d)
  have hcard48 : (ohOrbitZ d).card * stab.card = 48 := by
    have h1 := oh_orbit_average d (fun _ => (1 : ℝ))
    simp only [Finset.sum_const, Finset.card_univ, ohCard, nsmul_eq_mul, mul_one] at h1
    -- Direct stabilizer-orbit counting via Finset.card_eq_sum_card_fiberwise
    have hfiber_card : ∀ d' ∈ ohOrbitZ d,
        (Finset.univ.filter (fun g : OhElem => ohActZ g d = d')).card = stab.card := by
      intro d' hd'
      rcases Finset.mem_image.mp hd' with ⟨g0, _, rfl⟩
      refine Finset.card_bij (fun g _ => ohMul (ohInv g0) g) ?_ ?_ ?_
      · intro g hg
        simp only [stab, Finset.mem_filter, Finset.mem_univ, true_and] at hg ⊢
        rw [ohActZ_mul, hg, ohActZ_inv_left]
      · intro g1 _ g2 _ heq
        have h2 := congr_arg (ohMul g0) heq
        rw [← ohMul_assoc, ← ohMul_assoc, ohMul_inv_right, ohMul_one_left, ohMul_one_left] at h2
        exact h2
      · intro h hh
        simp only [stab, Finset.mem_filter, Finset.mem_univ, true_and] at hh
        refine ⟨ohMul g0 h, ?_, ?_⟩
        · simp only [Finset.mem_filter, Finset.mem_univ, true_and]
          rw [ohActZ_mul, hh]
        · rw [← ohMul_assoc, ohMul_inv_left, ohMul_one_left]
    have hcnt := Finset.card_eq_sum_card_fiberwise
      (f := fun g : OhElem => ohActZ g d) (s := Finset.univ) (t := ohOrbitZ d)
      (fun g _ => Finset.mem_image_of_mem _ (Finset.mem_univ g))
    rw [Finset.card_univ, ohCard, Finset.sum_congr rfl hfiber_card, Finset.sum_const, smul_eq_mul] at hcnt
    exact hcnt.symm
  have hd_nn : ∀ i : Fin 3, 0 ≤ d i := by
    intro i; fin_cases i <;> simp [d, repToVec]
  let permStab : Finset (Equiv.Perm (Fin 3)) :=
    Finset.univ.filter (fun σ => ∀ i : Fin 3, d (σ i) = d i)
  let signStab : Finset (Fin 3 → Bool) :=
    Finset.univ.filter (fun s => ∀ i : Fin 3, d i ≠ 0 → s i = false)
  have hsub : stab ⊆ permStab ×ˢ signStab := by
    intro ⟨σ, s⟩ hg
    simp only [stab, Finset.mem_filter, Finset.mem_univ, true_and] at hg
    simp only [Finset.mem_product, permStab, signStab, Finset.mem_filter, Finset.mem_univ, true_and]
    constructor
    · intro i
      have hi := congr_fun hg i
      simp only [ohActZ] at hi
      by_cases hs : s i = true
      · simp [hs] at hi
        have h1 := hd_nn (σ i); have h2 := hd_nn i; omega
      · simp [hs] at hi; exact hi
    · intro i hdi
      have hi := congr_fun hg i
      simp only [ohActZ] at hi
      by_cases hs : s i = true
      · simp [hs] at hi
        have h1 := hd_nn (σ i); have h2 := hd_nn i; omega
      · exact Bool.eq_false_iff.mpr hs
  have hperm_le : permStab.card ≤
      (if a = b ∧ b = c then 6 else if a = b ∨ b = c ∨ a = c then 2 else 1) := by
    have hd0 : d 0 = (a : ℤ) := by simp [d, repToVec]
    have hd1 : d 1 = (b : ℤ) := by simp [d, repToVec]
    have hd2 : d 2 = (c : ℤ) := by simp [d, repToVec]
    have hfin3 : ∀ x : Fin 3, x = 0 ∨ x = 1 ∨ x = 2 := by decide
    by_cases h1 : a = b ∧ b = c
    · simp only [h1, and_self, ↓reduceIte]
      calc permStab.card ≤ (Finset.univ : Finset (Equiv.Perm (Fin 3))).card := Finset.card_le_univ _
        _ = 6 := by decide
    · simp only [h1, ↓reduceIte]
      by_cases h2 : a = b ∨ b = c ∨ a = c
      · simp only [h2, ↓reduceIte]
        rcases h2 with hab | hbc | hac
        · have hsub2 : permStab ⊆ Finset.univ.filter (fun σ : Equiv.Perm (Fin 3) => σ 2 = 2) := by
            intro σ hσ
            simp only [permStab, Finset.mem_filter, Finset.mem_univ, true_and] at hσ ⊢
            have hσ2 := hσ 2
            rcases hfin3 (σ 2) with h | h | h
            · rw [h, hd0, hd2] at hσ2; omega
            · rw [h, hd1, hd2] at hσ2; omega
            · exact h
          exact le_trans (Finset.card_le_card hsub2) (by decide)
        · have hsub2 : permStab ⊆ Finset.univ.filter (fun σ : Equiv.Perm (Fin 3) => σ 0 = 0) := by
            intro σ hσ
            simp only [permStab, Finset.mem_filter, Finset.mem_univ, true_and] at hσ ⊢
            have hσ0 := hσ 0
            rcases hfin3 (σ 0) with h | h | h
            · exact h
            · rw [h, hd1, hd0] at hσ0; omega
            · rw [h, hd2, hd0] at hσ0; omega
          exact le_trans (Finset.card_le_card hsub2) (by decide)
        · have hsub2 : permStab ⊆ Finset.univ.filter (fun σ : Equiv.Perm (Fin 3) => σ 1 = 1) := by
            intro σ hσ
            simp only [permStab, Finset.mem_filter, Finset.mem_univ, true_and] at hσ ⊢
            have hσ1 := hσ 1
            rcases hfin3 (σ 1) with h | h | h
            · rw [h, hd0, hd1] at hσ1; omega
            · exact h
            · rw [h, hd2, hd1] at hσ1; omega
          exact le_trans (Finset.card_le_card hsub2) (by decide)
      · simp only [h2, ↓reduceIte]
        have hsub1 : permStab ⊆ {1} := by
          intro σ hσ
          simp only [permStab, Finset.mem_filter, Finset.mem_univ, true_and] at hσ
          simp only [Finset.mem_singleton]
          ext i
          have hσi := hσ i
          rcases hfin3 i with rfl | rfl | rfl
          · rcases hfin3 (σ 0) with h | h | h
            · simpa using h
            · rw [h, hd1, hd0] at hσi; omega
            · rw [h, hd2, hd0] at hσi; omega
          · rcases hfin3 (σ 1) with h | h | h
            · rw [h, hd0, hd1] at hσi; omega
            · rw [h]; rfl
            · rw [h, hd2, hd1] at hσi; omega
          · rcases hfin3 (σ 2) with h | h | h
            · rw [h, hd0, hd2] at hσi; omega
            · rw [h, hd1, hd2] at hσi; omega
            · rw [h]; rfl
        exact le_trans (Finset.card_le_card hsub1) (by simp)
  have hsign_le : signStab.card ≤
      (if a > 0 then 1 else 2) * (if b > 0 then 1 else 2) * (if c > 0 then 1 else 2) := by
    have hd0 : d 0 = (a : ℤ) := by simp [d, repToVec]
    have hd1 : d 1 = (b : ℤ) := by simp [d, repToVec]
    have hd2 : d 2 = (c : ℤ) := by simp [d, repToVec]
    have hsign_eq : signStab = Finset.univ.filter (fun s : Fin 3 → Bool =>
        (a > 0 → s 0 = false) ∧ (b > 0 → s 1 = false) ∧ (c > 0 → s 2 = false)) := by
      ext s
      simp only [signStab, Finset.mem_filter, Finset.mem_univ, true_and]
      constructor
      · intro hs
        refine ⟨fun ha => hs 0 (by omega), fun hb => hs 1 (by omega), fun hc => hs 2 (by omega)⟩
      · rintro ⟨h0, h1, h2⟩ i hi
        have hi_cases : i = 0 ∨ i = 1 ∨ i = 2 := by fin_cases i <;> simp
        rcases hi_cases with rfl | rfl | rfl
        · exact h0 (by omega)
        · exact h1 (by omega)
        · exact h2 (by omega)
    rw [hsign_eq]
    by_cases ha : a > 0 <;> by_cases hb : b > 0 <;> by_cases hc : c > 0 <;>
      simp only [ha, hb, hc, ↓reduceIte, true_imp_iff, false_imp_iff, and_true, true_and] <;> decide
  have hstab_le : stab.card ≤
      (if a = b ∧ b = c then 6 else if a = b ∨ b = c ∨ a = c then 2 else 1) *
      ((if a > 0 then 1 else 2) * (if b > 0 then 1 else 2) * (if c > 0 then 1 else 2)) := by
    calc stab.card ≤ (permStab ×ˢ signStab).card := Finset.card_le_card hsub
      _ = permStab.card * signStab.card := Finset.card_product _ _
      _ ≤ _ := Nat.mul_le_mul hperm_le hsign_le
  have hprod48 :
      ((if a = b ∧ b = c then 6 else if a = b ∨ b = c ∨ a = c then 2 else 1) *
       ((if a > 0 then 1 else 2) * (if b > 0 then 1 else 2) * (if c > 0 then 1 else 2))) *
      orbSizeFormula (a, b, c) = 48 := by
    unfold orbSizeFormula; dsimp only
    by_cases h1 : a = b ∧ b = c <;>
      by_cases h2 : a = b ∨ b = c ∨ a = c <;>
      by_cases ha : a > 0 <;> by_cases hb : b > 0 <;> by_cases hc : c > 0 <;>
      simp [h1, h2, ha, hb, hc]
  have hstab_pos : 0 < stab.card := by
    refine Finset.card_pos.mpr ⟨ohOne, ?_⟩
    simp [stab, ohActZ_one]
  nlinarith

-- Pure-Nat structural & orbit certificates (verified by `decide +kernel`, 0 axioms)

lemma partB_lists_ok :
    L2N.Nodup ∧ L2N.length = 62 ∧
    T2N.Nodup ∧ T2N.length = 9 ∧
    below3N.Nodup ∧ below3N.length = 65 ∧
    S3N.Nodup ∧ S3N.length = 9 ∧
    H3N.Nodup ∧ H3N.length = 112 ∧
    orbsTT.Nodup ∧ orbsTL.Nodup ∧ orbsSS.Nodup ∧ orbsSH.Nodup := by
  decide +kernel

lemma L2N_T2N_ok :
    L2N.all (fun e => (e.1 + e.2.1 + e.2.2) % 2 == 0 && norm5Sq e ≤ 222) = true ∧
    T2N.all (fun e => (e.1 + e.2.1 + e.2.2) % 2 == 0 && norm5Sq e == 242) = true ∧
    L2N.all (fun e => !(T2N.contains e)) = true := by
  decide +kernel

lemma below3_S3_H3_ok :
    below3N.all (fun e => (e.1 + e.2.1 + e.2.2) % 2 == 0 && norm10Sq e < 1067) = true ∧
    S3N.all (fun e => (e.1 + e.2.1 + e.2.2) % 2 == 0 && norm10Sq e == 1067) = true ∧
    H3N.all (fun e => (e.1 + e.2.1 + e.2.2) % 2 == 0 && 1107 ≤ norm10Sq e && norm10Sq e ≤ 2000) = true := by
  decide +kernel

lemma below3_S3_H3_complete :
    ∀ e0 e1 e2 : Fin 9,
      (e0.val + e1.val + e2.val) % 2 = 0 →
      norm10Sq (e0.val, e1.val, e2.val) ≤ 2000 →
      (e0.val, e1.val, e2.val) ∈ below3N ∨
      (e0.val, e1.val, e2.val) ∈ S3N ∨
      (e0.val, e1.val, e2.val) ∈ H3N := by
  decide +kernel

lemma below3_S3_H3_disj :
    below3N.all (fun e => !(S3N.contains e) && !(H3N.contains e)) = true ∧
    S3N.all (fun e => !(H3N.contains e)) = true := by
  decide +kernel

lemma orbs_nonzero_and_cover :
    orbsTT.all (fun r => r != (0, 0, 0)) = true ∧
    orbsTL.all (fun r => r != (0, 0, 0)) = true ∧
    orbsSS.all (fun r => r != (0, 0, 0)) = true ∧
    orbsSH.all (fun r => r != (0, 0, 0)) = true ∧
    T2N.all (fun m => T2N.all (fun n => (m == n) || orbsTT.contains (orbRepN m n))) = true ∧
    T2N.all (fun m => L2N.all (fun n => orbsTL.contains (orbRepN m n))) = true ∧
    S3N.all (fun m => S3N.all (fun n => (m == n) || orbsSS.contains (orbRepN m n))) = true ∧
    S3N.all (fun m => H3N.all (fun n => orbsSH.contains (orbRepN m n))) = true := by
  decide +kernel

/-- Certificate 1: `C_TT ≤ 256` per orbit of `T₂ - T₂` (`m ≠ n`). -/
lemma cert_TT_ok :
    orbsTT.all (fun r =>
      let s := T2N.foldl (fun acc m =>
        T2N.foldl (fun acc2 n =>
          if m != n && orbRepN m n == r then
            acc2 + (242 * 242 + dot5Sq m n)
          else acc2) acc) 0
      s ≤ 256 * 625 * orbSizeFormula r) = true := by
  decide +kernel

/-- Certificate 2: `C_TL ≤ 154` per orbit of `T₂ - L₂` (scale 10000 ceiling). -/
lemma cert_TL_ok :
    orbsTL.all (fun r =>
      let s := T2N.foldl (fun acc m =>
        L2N.foldl (fun acc2 n =>
          if orbRepN m n == r then
            let n2 := norm5Sq n
            acc2 + ceilDiv (10000 * (2 * (242 * n2 + dot5Sq m n))) (25 * (475 - 2 * n2))
          else acc2) acc) 0
      s ≤ 154 * 10000 * orbSizeFormula r) = true := by
  decide +kernel

/-- Certificate 3: `C_SS ≤ 729 / 400` per orbit of `S₃ - S₃` (`m ≠ n`). -/
lemma cert_SS_ok :
    orbsSS.all (fun r =>
      let s := S3N.foldl (fun acc m =>
        S3N.foldl (fun acc2 n =>
          if m != n && orbRepN m n == r then
            acc2 + (1067 * 1067 + dot10Sq m n)
          else acc2) acc) 0
      400 * s ≤ 729 * 1067 * 1067 * orbSizeFormula r) = true := by
  decide +kernel

/-- Certificate 4: `C_SH_near ≤ 26` per orbit of `S₃ - H₃` (scale 10000 ceiling). -/
lemma cert_SH_ok :
    orbsSH.all (fun r =>
      let s := S3N.foldl (fun acc m =>
        H3N.foldl (fun acc2 n =>
          if orbRepN m n == r then
            let n2 := norm10Sq n
            acc2 + ceilDiv (10000 * (7704 * (1067 * n2 + dot10Sq m n)))
                           (1067 * n2 * (8 * n2 - 8667))
          else acc2) acc) 0
      s ≤ 26 * 10000 * orbSizeFormula r) = true := by
  decide +kernel

lemma orbs_sorted_even :
    orbsTT.all (fun r => decide (r.2.1 ≤ r.1 ∧ r.2.2 ≤ r.2.1 ∧ (r.1 + r.2.1 + r.2.2) % 2 = 0)) = true ∧
    orbsTL.all (fun r => decide (r.2.1 ≤ r.1 ∧ r.2.2 ≤ r.2.1 ∧ (r.1 + r.2.1 + r.2.2) % 2 = 0)) = true ∧
    orbsSS.all (fun r => decide (r.2.1 ≤ r.1 ∧ r.2.2 ≤ r.2.1 ∧ (r.1 + r.2.1 + r.2.2) % 2 = 0)) = true ∧
    orbsSH.all (fun r => decide (r.2.1 ≤ r.1 ∧ r.2.2 ≤ r.2.1 ∧ (r.1 + r.2.1 + r.2.2) % 2 = 0)) = true := by
  decide +kernel

/-!
## Section 6.2: Orbit-Weighted Bessel Aggregation and Instantiated Bounds
-/

lemma foldl_add_eq_sum {α : Type*} [DecidableEq α] :
    ∀ (l : List α) (_ : l.Nodup) (f : α → ℕ) (init : ℕ),
      l.foldl (fun acc x => acc + f x) init = init + ∑ x ∈ l.toFinset, f x
  | [], _, _, init => by simp
  | x :: xs, hnd, f, init => by
    rw [List.nodup_cons] at hnd
    have hx : x ∉ xs.toFinset := by simpa using hnd.1
    simp only [List.foldl_cons, List.toFinset_cons, Finset.sum_insert hx]
    rw [foldl_add_eq_sum xs hnd.2 f (init + f x)]
    omega

lemma foldl_ite_eq_sum {α : Type*} [DecidableEq α] (l : List α) (hl : l.Nodup)
    (p : α → Bool) (f : α → ℕ) (init : ℕ) :
    l.foldl (fun acc x => if p x then acc + f x else acc) init =
      init + ∑ x ∈ l.toFinset, if p x = true then f x else 0 := by
  have hstep : (fun acc x => if p x then acc + f x else acc) =
      (fun acc x => acc + if p x = true then f x else 0) := by
    ext acc x; cases p x <;> simp
  rw [hstep]
  exact foldl_add_eq_sum l hl (fun x => if p x = true then f x else 0) init

lemma orbRepZ_repToVec_of_sorted {r : ℕ × ℕ × ℕ} (h1 : r.2.1 ≤ r.1) (h2 : r.2.2 ≤ r.2.1) :
    orbRepZ (repToVec r) = r := by
  rcases r with ⟨a, b, c⟩
  dsimp only at h1 h2
  simp only [orbRepZ, repToVec, sort3Desc, Matrix.cons_val_zero, Matrix.cons_val_one,
    Matrix.cons_val_two, Matrix.head_cons, Matrix.tail_cons, Int.natAbs_natCast]
  have hab : a ≥ b := h1
  simp only [hab, ↓reduceIte]
  by_cases hca : c ≥ a
  · simp only [hca, ↓reduceIte]
    have h1' : c = a := by omega
    have h2' : a = b := by omega
    have h3' : b = c := by omega
    rw [h1', h2', h3']
  · simp only [hca, ↓reduceIte]
    by_cases hcb : c ≥ b
    · simp only [hcb, ↓reduceIte]
      have h3' : c = b := by omega
      rw [h3']
    · simp only [hcb, ↓reduceIte]

lemma isD3_repToVec {r : ℕ × ℕ × ℕ} (heven : (r.1 + r.2.1 + r.2.2) % 2 = 0) :
    isD3 (repToVec r) := by
  unfold isD3 repToVec
  simp only [Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_two,
    Matrix.head_cons, Matrix.tail_cons]
  omega

lemma repToVec_ne_zero {r : ℕ × ℕ × ℕ} (hr : r ≠ (0, 0, 0)) : repToVec r ≠ 0 := by
  intro h0
  apply hr
  have h0' := congr_fun h0 0
  have h1' := congr_fun h0 1
  have h2' := congr_fun h0 2
  simp only [repToVec, Pi.zero_apply, Matrix.cons_val_zero, Matrix.cons_val_one,
    Matrix.cons_val_two, Matrix.head_cons, Matrix.tail_cons, Nat.cast_eq_zero] at h0' h1' h2'
  rcases r with ⟨a, b, c⟩
  simp_all

noncomputable def hatSq (f : Coordinates → ℝ) (d : Fin 3 → ℤ) : ℝ :=
  Complex.normSq (fourierCoeff f (B_Z_inv d))

lemma hatSq_nonneg (f : Coordinates → ℝ) (d : Fin 3 → ℤ) : 0 ≤ hatSq f d :=
  Complex.normSq_nonneg _

/-- Master orbit-averaging + finite Bessel inequality:
given per-orbit bounds `∑_{orbRep(m-n)=r} W(m,n) ≤ C * orbSize(r)`,
averaging over all 48 elements of `O_h` gives `≤ 48 * C * Var(f)`. -/
lemma orbit_weighted_bessel {f : Coordinates → ℝ} {a b : ℝ}
    (hmeas : AEMeasurable f (volume.restrict unitCell))
    (hbdd : ∀ᵐ x ∂volume.restrict unitCell, a ≤ f x ∧ f x ≤ b)
    (A B orbs : List (ℕ × ℕ × ℕ))
    (W : (ℕ × ℕ × ℕ) → (ℕ × ℕ × ℕ) → ℝ)
    (hW_nn : ∀ m ∈ A.toFinset, ∀ n ∈ B.toFinset, 0 ≤ W m n)
    (hcover : ∀ m ∈ A.toFinset, ∀ n ∈ B.toFinset, W m n ≠ 0 → orbRepN m n ∈ orbs.toFinset)
    (horbs_nz : ∀ r ∈ orbs.toFinset, r ≠ (0, 0, 0))
    (horbs_sorted : ∀ r ∈ orbs.toFinset, r.2.1 ≤ r.1 ∧ r.2.2 ≤ r.2.1)
    (horbs_even : ∀ r ∈ orbs.toFinset, (r.1 + r.2.1 + r.2.2) % 2 = 0)
    (C : ℝ) (hC_nn : 0 ≤ C)
    (hC : ∀ r ∈ orbs.toFinset,
      ∑ m ∈ A.toFinset, ∑ n ∈ B.toFinset, (if orbRepN m n = r then W m n else 0) ≤
        C * (orbSizeFormula r : ℝ)) :
    ∑ g : OhElem, ∑ m ∈ A.toFinset, ∑ n ∈ B.toFinset,
      W m n * hatSq f (ohActZ g (decodeD3 m - decodeD3 n)) ≤
      48 * C * ∫ x in unitCell, (f x - ∫ y in unitCell, f y) ^ 2 := by
  -- Swap `∑ g` inside `∑ m, ∑ n`
  have hswap : ∑ g : OhElem, ∑ m ∈ A.toFinset, ∑ n ∈ B.toFinset,
      W m n * hatSq f (ohActZ g (decodeD3 m - decodeD3 n)) =
      ∑ m ∈ A.toFinset, ∑ n ∈ B.toFinset,
        W m n * ∑ g : OhElem, hatSq f (ohActZ g (decodeD3 m - decodeD3 n)) := by
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun m _ => ?_
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun n _ => (Finset.mul_sum _ _ _).symm
  rw [hswap]
  -- Bound each `(m, n)` orbit sum by `(48 / orbSizeFormula (orbRepN m n)) * ∑_{d' ∈ Orb(r)} hatSq f d'`
  have hpair : ∀ m ∈ A.toFinset, ∀ n ∈ B.toFinset,
      W m n * ∑ g : OhElem, hatSq f (ohActZ g (decodeD3 m - decodeD3 n)) ≤
      ∑ r ∈ orbs.toFinset,
        (if orbRepN m n = r then W m n else 0) *
          ((48 / (orbSizeFormula r : ℝ)) * ∑ d' ∈ ohOrbitZ (repToVec r), hatSq f d') := by
    intro m hm n hn
    by_cases hW0 : W m n = 0
    · simp only [hW0, zero_mul, ite_self, Finset.sum_const_zero, le_refl]
    · set r := orbRepN m n
      have hr : r ∈ orbs.toFinset := hcover m hm n hn hW0
      rw [Finset.sum_eq_single r]
      · simp only [↓reduceIte]
        refine mul_le_mul_of_nonneg_left ?_ (hW_nn m hm n hn)
        set d := decodeD3 m - decodeD3 n
        have horb_eq : ohOrbitZ d = ohOrbitZ (repToVec r) := by
          rw [ohOrbitZ_eq_rep d, ← orbRepN_eq_orbRepZ]
        have havg := oh_orbit_average d (hatSq f)
        rw [horb_eq] at havg
        have hsz_pos : (0 : ℝ) < (orbSizeFormula r : ℝ) := by exact_mod_cast orbSizeFormula_pos r
        have hsz_le : (orbSizeFormula r : ℝ) ≤ ((ohOrbitZ (repToVec r)).card : ℝ) := by
          exact_mod_cast orbSizeFormula_le_ohOrbitZ_card r
        have hcard_pos : (0 : ℝ) < ((ohOrbitZ (repToVec r)).card : ℝ) := lt_of_lt_of_le hsz_pos hsz_le
        have hsum_nn : 0 ≤ ∑ d' ∈ ohOrbitZ (repToVec r), hatSq f d' :=
          Finset.sum_nonneg fun d' _ => hatSq_nonneg f d'
        have heq : ∑ g : OhElem, hatSq f (ohActZ g d) =
            (48 / ((ohOrbitZ (repToVec r)).card : ℝ)) * ∑ d' ∈ ohOrbitZ (repToVec r), hatSq f d' := by
          rw [div_mul_eq_mul_div, eq_div_iff hcard_pos.ne', mul_comm]; exact havg
        rw [heq]
        exact mul_le_mul_of_nonneg_right
          (div_le_div_of_nonneg_left (by norm_num) hsz_pos hsz_le) hsum_nn
      · intro r' _ hne; simp [Ne.symm hne]
      · intro hnot; exact absurd hr hnot
  have hstep1 : ∑ m ∈ A.toFinset, ∑ n ∈ B.toFinset,
      W m n * ∑ g : OhElem, hatSq f (ohActZ g (decodeD3 m - decodeD3 n)) ≤
      ∑ r ∈ orbs.toFinset,
        (∑ m ∈ A.toFinset, ∑ n ∈ B.toFinset, if orbRepN m n = r then W m n else 0) *
          ((48 / (orbSizeFormula r : ℝ)) * ∑ d' ∈ ohOrbitZ (repToVec r), hatSq f d') := by
    calc ∑ m ∈ A.toFinset, ∑ n ∈ B.toFinset,
            W m n * ∑ g : OhElem, hatSq f (ohActZ g (decodeD3 m - decodeD3 n))
        ≤ ∑ m ∈ A.toFinset, ∑ n ∈ B.toFinset, ∑ r ∈ orbs.toFinset,
            (if orbRepN m n = r then W m n else 0) *
              ((48 / (orbSizeFormula r : ℝ)) * ∑ d' ∈ ohOrbitZ (repToVec r), hatSq f d') :=
          Finset.sum_le_sum fun m hm => Finset.sum_le_sum fun n hn => hpair m hm n hn
      _ = ∑ r ∈ orbs.toFinset, ∑ m ∈ A.toFinset, ∑ n ∈ B.toFinset,
            (if orbRepN m n = r then W m n else 0) *
              ((48 / (orbSizeFormula r : ℝ)) * ∑ d' ∈ ohOrbitZ (repToVec r), hatSq f d') := by
          trans (∑ m ∈ A.toFinset, ∑ r ∈ orbs.toFinset, ∑ n ∈ B.toFinset,
            (if orbRepN m n = r then W m n else 0) *
              ((48 / (orbSizeFormula r : ℝ)) * ∑ d' ∈ ohOrbitZ (repToVec r), hatSq f d'))
          · exact Finset.sum_congr rfl fun m _ => Finset.sum_comm
          · exact Finset.sum_comm
      _ = _ := by
          refine Finset.sum_congr rfl fun r _ => ?_
          rw [Finset.sum_mul]
          exact Finset.sum_congr rfl fun m _ => (Finset.sum_mul _ _ _).symm
  have hstep2 : ∑ r ∈ orbs.toFinset,
      (∑ m ∈ A.toFinset, ∑ n ∈ B.toFinset, if orbRepN m n = r then W m n else 0) *
        ((48 / (orbSizeFormula r : ℝ)) * ∑ d' ∈ ohOrbitZ (repToVec r), hatSq f d') ≤
      48 * C * ∑ r ∈ orbs.toFinset, ∑ d' ∈ ohOrbitZ (repToVec r), hatSq f d' := by
    rw [Finset.mul_sum]
    refine Finset.sum_le_sum fun r hr => ?_
    have hsz_pos : (0 : ℝ) < (orbSizeFormula r : ℝ) := by exact_mod_cast orbSizeFormula_pos r
    have hsum_nn : 0 ≤ ∑ d' ∈ ohOrbitZ (repToVec r), hatSq f d' :=
      Finset.sum_nonneg fun d' _ => hatSq_nonneg f d'
    have hcoeff_nn : 0 ≤ (48 / (orbSizeFormula r : ℝ)) * ∑ d' ∈ ohOrbitZ (repToVec r), hatSq f d' :=
      mul_nonneg (div_nonneg (by norm_num) hsz_pos.le) hsum_nn
    calc (∑ m ∈ A.toFinset, ∑ n ∈ B.toFinset, if orbRepN m n = r then W m n else 0) *
            ((48 / (orbSizeFormula r : ℝ)) * ∑ d' ∈ ohOrbitZ (repToVec r), hatSq f d')
        ≤ (C * (orbSizeFormula r : ℝ)) *
            ((48 / (orbSizeFormula r : ℝ)) * ∑ d' ∈ ohOrbitZ (repToVec r), hatSq f d') :=
          mul_le_mul_of_nonneg_right (hC r hr) hcoeff_nn
      _ = 48 * C * ∑ d' ∈ ohOrbitZ (repToVec r), hatSq f d' := by
          field_simp [hsz_pos.ne']
  -- Combine disjoint orbits and apply `bessel_variance`
  let U : Finset (Fin 3 → ℤ) := orbs.toFinset.biUnion (fun r => ohOrbitZ (repToVec r))
  have hdisj : Set.PairwiseDisjoint (orbs.toFinset : Set (ℕ × ℕ × ℕ)) (fun r => ohOrbitZ (repToVec r)) := by
    intro r1 hr1 r2 hr2 hne
    have hs1 := horbs_sorted r1 hr1
    have hs2 := horbs_sorted r2 hr2
    exact ohOrbitZ_disjoint_of_ne_rep
      (orbRepZ_repToVec_of_sorted hs1.1 hs1.2)
      (orbRepZ_repToVec_of_sorted hs2.1 hs2.2) hne
  have hU_sum : ∑ r ∈ orbs.toFinset, ∑ d' ∈ ohOrbitZ (repToVec r), hatSq f d' =
      ∑ d' ∈ U, hatSq f d' := (Finset.sum_biUnion hdisj).symm
  have hU_D3 : ∀ d' ∈ U, isD3 d' := by
    intro d' hd'
    rcases Finset.mem_biUnion.mp hd' with ⟨r, hr, hmem⟩
    rcases Finset.mem_image.mp hmem with ⟨g, _, rfl⟩
    exact isD3_ohActZ g (isD3_repToVec (horbs_even r hr))
  have hU_inj : Set.InjOn B_Z_inv (U : Set (Fin 3 → ℤ)) :=
    fun d1 hd1 d2 hd2 heq => B_Z_inv_inj (hU_D3 d1 hd1) (hU_D3 d2 hd2) heq
  let F : Finset Mode := U.image B_Z_inv
  have h0_not_F : (0 : Mode) ∉ F := by
    intro h0
    rcases Finset.mem_image.mp h0 with ⟨d', hd', hd0⟩
    rcases Finset.mem_biUnion.mp hd' with ⟨r, hr, hmem⟩
    rcases Finset.mem_image.mp hmem with ⟨g, _, rfl⟩
    have hd'_eq : ohActZ g (repToVec r) = 0 := by
      rw [← B_Z_B_Z_inv (isD3_ohActZ g (isD3_repToVec (horbs_even r hr))), hd0]
      ext i; fin_cases i <;> simp [B_Z]
    have hr0 : repToVec r = 0 := by
      have h1 := congr_arg (ohActZ (ohInv g)) hd'_eq
      rw [ohActZ_inv_left] at h1
      have h0' : ohActZ (ohInv g) 0 = 0 := by ext i; simp [ohActZ]
      rwa [h0'] at h1
    exact repToVec_ne_zero (horbs_nz r hr) hr0
  have hF_sum : ∑ d' ∈ U, hatSq f d' = ∑ m ∈ F, Complex.normSq (fourierCoeff f m) := by
    rw [Finset.sum_image hU_inj]; rfl
  have hbessel : ∑ m ∈ F, Complex.normSq (fourierCoeff f m) ≤
      ∫ x in unitCell, (f x - ∫ y in unitCell, f y) ^ 2 :=
    bessel_variance hmeas hbdd F h0_not_F
  calc ∑ m ∈ A.toFinset, ∑ n ∈ B.toFinset,
          W m n * ∑ g : OhElem, hatSq f (ohActZ g (decodeD3 m - decodeD3 n))
      ≤ 48 * C * ∑ r ∈ orbs.toFinset, ∑ d' ∈ ohOrbitZ (repToVec r), hatSq f d' :=
        le_trans hstep1 hstep2
    _ = 48 * C * ∑ m ∈ F, Complex.normSq (fourierCoeff f m) := by rw [hU_sum, hF_sum]
    _ ≤ 48 * C * ∫ x in unitCell, (f x - ∫ y in unitCell, f y) ^ 2 :=
        mul_le_mul_of_nonneg_left hbessel (by positivity)

/-- Instantiated Orbit Bound 1 (`C_TT ≤ 256`) for `T₂ × T₂` (`m ≠ n`). -/
lemma orbit_bound_TT {f : Coordinates → ℝ} {a b : ℝ}
    (hmeas : AEMeasurable f (volume.restrict unitCell))
    (hbdd : ∀ᵐ x ∂volume.restrict unitCell, a ≤ f x ∧ f x ≤ b) :
    ∑ g : OhElem, ∑ m ∈ T2N.toFinset, ∑ n ∈ T2N.toFinset,
      (if m ≠ n then
        (normSqR (v2R + fun i => (decodeD3 m i : ℝ)) * normSqR (v2R + fun i => (decodeD3 n i : ℝ)) +
         dotR (v2R + fun i => (decodeD3 m i : ℝ)) (v2R + fun i => (decodeD3 n i : ℝ)) ^ 2)
      else 0) * hatSq f (ohActZ g (decodeD3 m - decodeD3 n)) ≤
      48 * 256 * ∫ x in unitCell, (f x - ∫ y in unitCell, f y) ^ 2 := by
  refine orbit_weighted_bessel hmeas hbdd T2N T2N orbsTT _ ?_ ?_ ?_ ?_ ?_ 256 (by norm_num) ?_
  · intro m _ n _
    split_ifs
    · exact add_nonneg (mul_nonneg (normSqR_nonneg _) (normSqR_nonneg _)) (sq_nonneg _)
    · exact le_rfl
  · intro m hm n hn hne
    have hmn : m ≠ n := by intro heq; simp [heq] at hne
    have hcov := List.all_eq_true.mp (List.all_eq_true.mp orbs_nonzero_and_cover.2.2.2.2.1 m
      (List.mem_toFinset.mp hm)) n (List.mem_toFinset.mp hn)
    simp only [Bool.or_eq_true, beq_iff_eq, List.contains_eq_mem, decide_eq_true_eq] at hcov
    exact List.mem_toFinset.mpr (hcov.resolve_left hmn)
  · intro r hr
    have h1 := List.all_eq_true.mp orbs_nonzero_and_cover.1 r (List.mem_toFinset.mp hr)
    simpa using h1
  · intro r hr
    have h1 := List.all_eq_true.mp orbs_sorted_even.1 r (List.mem_toFinset.mp hr)
    simp only [decide_eq_true_eq] at h1; exact ⟨h1.1, h1.2.1⟩
  · intro r hr
    have h1 := List.all_eq_true.mp orbs_sorted_even.1 r (List.mem_toFinset.mp hr)
    simp only [decide_eq_true_eq] at h1; exact h1.2.2
  · intro r hr
    have hcert := List.all_eq_true.mp cert_TT_ok r (List.mem_toFinset.mp hr)
    simp only [decide_eq_true_eq] at hcert
    have hfold : T2N.foldl (fun acc m => T2N.foldl (fun acc2 n =>
        if m != n && orbRepN m n == r then acc2 + (242 * 242 + dot5Sq m n) else acc2) acc) 0 =
        ∑ m ∈ T2N.toFinset, ∑ n ∈ T2N.toFinset,
          if (m != n && orbRepN m n == r) = true then (242 * 242 + dot5Sq m n) else 0 := by
      have hinner : ∀ acc m, T2N.foldl (fun acc2 n =>
          if m != n && orbRepN m n == r then acc2 + (242 * 242 + dot5Sq m n) else acc2) acc =
          acc + ∑ n ∈ T2N.toFinset,
            if (m != n && orbRepN m n == r) = true then (242 * 242 + dot5Sq m n) else 0 :=
        fun acc m => foldl_ite_eq_sum T2N partB_lists_ok.2.2.1 _ _ acc
      simp_rw [hinner]
      rw [foldl_add_eq_sum T2N partB_lists_ok.2.2.1 _ 0, zero_add]
    rw [hfold] at hcert
    have hcertR : ((∑ m ∈ T2N.toFinset, ∑ n ∈ T2N.toFinset,
        if (m != n && orbRepN m n == r) = true then (242 * 242 + dot5Sq m n) else 0 : ℕ) : ℝ) ≤
        256 * 625 * (orbSizeFormula r : ℝ) := by exact_mod_cast hcert
    have h625 : 625 * ∑ m ∈ T2N.toFinset, ∑ n ∈ T2N.toFinset,
        (if orbRepN m n = r then
          (if m ≠ n then
            normSqR (v2R + fun i => (decodeD3 m i : ℝ)) * normSqR (v2R + fun i => (decodeD3 n i : ℝ)) +
            dotR (v2R + fun i => (decodeD3 m i : ℝ)) (v2R + fun i => (decodeD3 n i : ℝ)) ^ 2
          else 0)
        else 0) =
        ((∑ m ∈ T2N.toFinset, ∑ n ∈ T2N.toFinset,
          if (m != n && orbRepN m n == r) = true then (242 * 242 + dot5Sq m n) else 0 : ℕ) : ℝ) := by
      push_cast
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun m hm => ?_
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun n hn => ?_
      have hm242 : norm5Sq m = 242 := by
        have h1 := List.all_eq_true.mp L2N_T2N_ok.2.1 m (List.mem_toFinset.mp hm)
        simp only [Bool.and_eq_true, beq_iff_eq] at h1; exact h1.2
      have hn242 : norm5Sq n = 242 := by
        have h1 := List.all_eq_true.mp L2N_T2N_ok.2.1 n (List.mem_toFinset.mp hn)
        simp only [Bool.and_eq_true, beq_iff_eq] at h1; exact h1.2
      by_cases hcond : m ≠ n ∧ orbRepN m n = r
      · have hb : (m != n && orbRepN m n == r) = true := by
          rw [Bool.and_eq_true, bne_iff_ne, beq_iff_eq]; exact hcond
        rw [hb]
        simp only [hcond.2, ne_eq, hcond.1, not_false_eq_true, ↓reduceIte]
        have hnm := norm5Sq_cast m; rw [hm242] at hnm
        have hnn := norm5Sq_cast n; rw [hn242] at hnn
        have hd := dot5Sq_cast m n
        rw [hd]
        push_cast at hnm hnn
        nlinarith
      · have hb : (m != n && orbRepN m n == r) = false := by
          rw [Bool.eq_false_iff]; intro h
          rw [Bool.and_eq_true, bne_iff_ne, beq_iff_eq] at h
          exact hcond h
        rw [hb]
        simp only [Bool.false_eq_true, ↓reduceIte]
        by_cases h1 : orbRepN m n = r
        · have h2 : m = n := by by_contra hne; exact hcond ⟨hne, h1⟩
          subst h2; simp
        · simp only [h1, ↓reduceIte, mul_zero]
    linarith

/-- Instantiated Orbit Bound 2 (`C_TL ≤ 154`) for `T₂ × L₂`. -/
lemma orbit_bound_TL {f : Coordinates → ℝ} {a b : ℝ}
    (hmeas : AEMeasurable f (volume.restrict unitCell))
    (hbdd : ∀ᵐ x ∂volume.restrict unitCell, a ≤ f x ∧ f x ≤ b) :
    ∑ g : OhElem, ∑ m ∈ T2N.toFinset, ∑ n ∈ L2N.toFinset,
      ((normSqR (v2R + fun i => (decodeD3 m i : ℝ)) * normSqR (v2R + fun i => (decodeD3 n i : ℝ)) +
        dotR (v2R + fun i => (decodeD3 m i : ℝ)) (v2R + fun i => (decodeD3 n i : ℝ)) ^ 2) /
       (19 / 2 - normSqR (v2R + fun i => (decodeD3 n i : ℝ)))) *
      hatSq f (ohActZ g (decodeD3 m - decodeD3 n)) ≤
      48 * 154 * ∫ x in unitCell, (f x - ∫ y in unitCell, f y) ^ 2 := by
  refine orbit_weighted_bessel hmeas hbdd T2N L2N orbsTL _ ?_ ?_ ?_ ?_ ?_ 154 (by norm_num) ?_
  · intro m _ n hn
    have hn_le : norm5Sq n ≤ 222 := by
      have h1 := List.all_eq_true.mp L2N_T2N_ok.1 n (List.mem_toFinset.mp hn)
      simp only [Bool.and_eq_true, decide_eq_true_eq] at h1; exact h1.2
    have hdn : 0 < 19 / 2 - normSqR (v2R + fun i => (decodeD3 n i : ℝ)) := by
      have := norm5Sq_cast n
      have hleR : ((norm5Sq n : ℕ) : ℝ) ≤ 222 := by exact_mod_cast hn_le
      linarith
    exact div_nonneg (add_nonneg (mul_nonneg (normSqR_nonneg _) (normSqR_nonneg _)) (sq_nonneg _)) hdn.le
  · intro m hm n hn _
    have hcov := List.all_eq_true.mp (List.all_eq_true.mp orbs_nonzero_and_cover.2.2.2.2.2.1 m
      (List.mem_toFinset.mp hm)) n (List.mem_toFinset.mp hn)
    simp only [List.contains_eq_mem, decide_eq_true_eq] at hcov
    exact List.mem_toFinset.mpr hcov
  · intro r hr
    have h1 := List.all_eq_true.mp orbs_nonzero_and_cover.2.1 r (List.mem_toFinset.mp hr)
    simpa using h1
  · intro r hr
    have h1 := List.all_eq_true.mp orbs_sorted_even.2.1 r (List.mem_toFinset.mp hr)
    simp only [decide_eq_true_eq] at h1; exact ⟨h1.1, h1.2.1⟩
  · intro r hr
    have h1 := List.all_eq_true.mp orbs_sorted_even.2.1 r (List.mem_toFinset.mp hr)
    simp only [decide_eq_true_eq] at h1; exact h1.2.2
  · intro r hr
    have hcert := List.all_eq_true.mp cert_TL_ok r (List.mem_toFinset.mp hr)
    simp only [decide_eq_true_eq] at hcert
    have hfold : T2N.foldl (fun acc m => L2N.foldl (fun acc2 n =>
        if orbRepN m n == r then
          let n2 := norm5Sq n
          acc2 + ceilDiv (10000 * (2 * (242 * n2 + dot5Sq m n))) (25 * (475 - 2 * n2))
        else acc2) acc) 0 =
        ∑ m ∈ T2N.toFinset, ∑ n ∈ L2N.toFinset,
          if (orbRepN m n == r) = true then
            ceilDiv (10000 * (2 * (242 * norm5Sq n + dot5Sq m n))) (25 * (475 - 2 * norm5Sq n))
          else 0 := by
      have hinner : ∀ acc m, L2N.foldl (fun acc2 n =>
          if orbRepN m n == r then
            let n2 := norm5Sq n
            acc2 + ceilDiv (10000 * (2 * (242 * n2 + dot5Sq m n))) (25 * (475 - 2 * n2))
          else acc2) acc =
          acc + ∑ n ∈ L2N.toFinset,
            if (orbRepN m n == r) = true then
              ceilDiv (10000 * (2 * (242 * norm5Sq n + dot5Sq m n))) (25 * (475 - 2 * norm5Sq n))
            else 0 :=
        fun acc m => foldl_ite_eq_sum L2N partB_lists_ok.1 _ _ acc
      simp_rw [hinner]
      rw [foldl_add_eq_sum T2N partB_lists_ok.2.2.1 _ 0, zero_add]
    rw [hfold] at hcert
    have hcertR : ((∑ m ∈ T2N.toFinset, ∑ n ∈ L2N.toFinset,
        if (orbRepN m n == r) = true then
          ceilDiv (10000 * (2 * (242 * norm5Sq n + dot5Sq m n))) (25 * (475 - 2 * norm5Sq n))
        else 0 : ℕ) : ℝ) ≤ 154 * 10000 * (orbSizeFormula r : ℝ) := by exact_mod_cast hcert
    have hterm : 10000 * ∑ m ∈ T2N.toFinset, ∑ n ∈ L2N.toFinset,
        (if orbRepN m n = r then
          (normSqR (v2R + fun i => (decodeD3 m i : ℝ)) * normSqR (v2R + fun i => (decodeD3 n i : ℝ)) +
           dotR (v2R + fun i => (decodeD3 m i : ℝ)) (v2R + fun i => (decodeD3 n i : ℝ)) ^ 2) /
          (19 / 2 - normSqR (v2R + fun i => (decodeD3 n i : ℝ)))
        else 0) ≤
        ((∑ m ∈ T2N.toFinset, ∑ n ∈ L2N.toFinset,
          if (orbRepN m n == r) = true then
            ceilDiv (10000 * (2 * (242 * norm5Sq n + dot5Sq m n))) (25 * (475 - 2 * norm5Sq n))
          else 0 : ℕ) : ℝ) := by
      push_cast
      rw [Finset.mul_sum]
      refine Finset.sum_le_sum fun m hm => ?_
      rw [Finset.mul_sum]
      refine Finset.sum_le_sum fun n hn => ?_
      by_cases hcond : orbRepN m n = r
      · simp only [hcond, beq_self_eq_true, ↓reduceIte]
        have hm242 : norm5Sq m = 242 := by
          have h1 := List.all_eq_true.mp L2N_T2N_ok.2.1 m (List.mem_toFinset.mp hm)
          simp only [Bool.and_eq_true, beq_iff_eq] at h1; exact h1.2
        have hn_le : norm5Sq n ≤ 222 := by
          have h1 := List.all_eq_true.mp L2N_T2N_ok.1 n (List.mem_toFinset.mp hn)
          simp only [Bool.and_eq_true, decide_eq_true_eq] at h1; exact h1.2
        have hden_pos : 0 < 25 * (475 - 2 * norm5Sq n) := by omega
        have hle_ceil := le_ceilDiv_cast (a := 10000 * (2 * (242 * norm5Sq n + dot5Sq m n))) hden_pos
        have hsub : ((475 - 2 * norm5Sq n : ℕ) : ℝ) = 475 - 2 * ((norm5Sq n : ℕ) : ℝ) := by
          rw [Nat.cast_sub (by omega)]; push_cast; ring
        have hnm := norm5Sq_cast m; rw [hm242] at hnm
        have hnn := norm5Sq_cast n
        have hd := dot5Sq_cast m n
        have heq_frac :
            10000 * ((normSqR (v2R + fun i => (decodeD3 m i : ℝ)) *
                normSqR (v2R + fun i => (decodeD3 n i : ℝ)) +
                dotR (v2R + fun i => (decodeD3 m i : ℝ)) (v2R + fun i => (decodeD3 n i : ℝ)) ^ 2) /
              (19 / 2 - normSqR (v2R + fun i => (decodeD3 n i : ℝ)))) =
            ((10000 * (2 * (242 * norm5Sq n + dot5Sq m n)) : ℕ) : ℝ) /
              ((25 * (475 - 2 * norm5Sq n) : ℕ) : ℝ) := by
          push_cast [hsub, hd, hnn]
          have hqm : normSqR (v2R + fun i => (decodeD3 m i : ℝ)) = 242 / 25 := by
            push_cast at hnm; linarith
          have hden_ne : (25 : ℝ) * (475 - 2 * (25 * normSqR (v2R + fun i => (decodeD3 n i : ℝ)))) ≠ 0 := by
            have hleR : ((norm5Sq n : ℕ) : ℝ) ≤ 222 := by exact_mod_cast hn_le
            linarith
          have hden2_ne : 19 / 2 - normSqR (v2R + fun i => (decodeD3 n i : ℝ)) ≠ 0 := by
            have hleR : ((norm5Sq n : ℕ) : ℝ) ≤ 222 := by exact_mod_cast hn_le
            linarith
          rw [hqm, ← mul_div_assoc, div_eq_div_iff hden2_ne hden_ne]
          ring
        rw [heq_frac]
        exact hle_ceil
      · have hb : (orbRepN m n == r) = false := beq_false_of_ne hcond
        simp [hcond, hb]
    linarith

/-- Instantiated Orbit Bound 3 (`C_SS ≤ 729 / 400`) for `S₃ × S₃` (`m ≠ n`). -/
lemma orbit_bound_SS {f : Coordinates → ℝ} {a b : ℝ}
    (hmeas : AEMeasurable f (volume.restrict unitCell))
    (hbdd : ∀ᵐ x ∂volume.restrict unitCell, a ≤ f x ∧ f x ≤ b) :
    ∑ g : OhElem, ∑ m ∈ S3N.toFinset, ∑ n ∈ S3N.toFinset,
      (if m ≠ n then
        (1 + dotR (v3R + fun i => (decodeD3 m i : ℝ)) (v3R + fun i => (decodeD3 n i : ℝ)) ^ 2 /
          (normSqR (v3R + fun i => (decodeD3 m i : ℝ)) * normSqR (v3R + fun i => (decodeD3 n i : ℝ))))
      else 0) * hatSq f (ohActZ g (decodeD3 m - decodeD3 n)) ≤
      48 * (729 / 400) * ∫ x in unitCell, (f x - ∫ y in unitCell, f y) ^ 2 := by
  refine orbit_weighted_bessel hmeas hbdd S3N S3N orbsSS _ ?_ ?_ ?_ ?_ ?_ (729 / 400) (by norm_num) ?_
  · intro m _ n _
    split_ifs
    · exact add_nonneg zero_le_one (div_nonneg (sq_nonneg _) (mul_nonneg (normSqR_nonneg _) (normSqR_nonneg _)))
    · exact le_rfl
  · intro m hm n hn hne
    have hmn : m ≠ n := by intro heq; simp [heq] at hne
    have hcov := List.all_eq_true.mp (List.all_eq_true.mp orbs_nonzero_and_cover.2.2.2.2.2.2.1 m
      (List.mem_toFinset.mp hm)) n (List.mem_toFinset.mp hn)
    simp only [Bool.or_eq_true, beq_iff_eq, List.contains_eq_mem, decide_eq_true_eq] at hcov
    exact List.mem_toFinset.mpr (hcov.resolve_left hmn)
  · intro r hr
    have h1 := List.all_eq_true.mp orbs_nonzero_and_cover.2.2.1 r (List.mem_toFinset.mp hr)
    simpa using h1
  · intro r hr
    have h1 := List.all_eq_true.mp orbs_sorted_even.2.2.1 r (List.mem_toFinset.mp hr)
    simp only [decide_eq_true_eq] at h1; exact ⟨h1.1, h1.2.1⟩
  · intro r hr
    have h1 := List.all_eq_true.mp orbs_sorted_even.2.2.1 r (List.mem_toFinset.mp hr)
    simp only [decide_eq_true_eq] at h1; exact h1.2.2
  · intro r hr
    have hcert := List.all_eq_true.mp cert_SS_ok r (List.mem_toFinset.mp hr)
    simp only [decide_eq_true_eq] at hcert
    have hfold : S3N.foldl (fun acc m => S3N.foldl (fun acc2 n =>
        if m != n && orbRepN m n == r then acc2 + (1067 * 1067 + dot10Sq m n) else acc2) acc) 0 =
        ∑ m ∈ S3N.toFinset, ∑ n ∈ S3N.toFinset,
          if (m != n && orbRepN m n == r) = true then (1067 * 1067 + dot10Sq m n) else 0 := by
      have hinner : ∀ acc m, S3N.foldl (fun acc2 n =>
          if m != n && orbRepN m n == r then acc2 + (1067 * 1067 + dot10Sq m n) else acc2) acc =
          acc + ∑ n ∈ S3N.toFinset,
            if (m != n && orbRepN m n == r) = true then (1067 * 1067 + dot10Sq m n) else 0 :=
        fun acc m => foldl_ite_eq_sum S3N partB_lists_ok.2.2.2.2.2.2.1 _ _ acc
      simp_rw [hinner]
      rw [foldl_add_eq_sum S3N partB_lists_ok.2.2.2.2.2.2.1 _ 0, zero_add]
    rw [hfold] at hcert
    have hcertR : 400 * ((∑ m ∈ S3N.toFinset, ∑ n ∈ S3N.toFinset,
        if (m != n && orbRepN m n == r) = true then (1067 * 1067 + dot10Sq m n) else 0 : ℕ) : ℝ) ≤
        729 * (1067 * 1067) * (orbSizeFormula r : ℝ) := by exact_mod_cast hcert
    have hscale : (1067 * 1067 : ℝ) * ∑ m ∈ S3N.toFinset, ∑ n ∈ S3N.toFinset,
        (if orbRepN m n = r then
          (if m ≠ n then
            1 + dotR (v3R + fun i => (decodeD3 m i : ℝ)) (v3R + fun i => (decodeD3 n i : ℝ)) ^ 2 /
              (normSqR (v3R + fun i => (decodeD3 m i : ℝ)) * normSqR (v3R + fun i => (decodeD3 n i : ℝ)))
          else 0)
        else 0) =
        ((∑ m ∈ S3N.toFinset, ∑ n ∈ S3N.toFinset,
          if (m != n && orbRepN m n == r) = true then (1067 * 1067 + dot10Sq m n) else 0 : ℕ) : ℝ) := by
      push_cast
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun m hm => ?_
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun n hn => ?_
      have hm1067 : norm10Sq m = 1067 := by
        have h1 := List.all_eq_true.mp below3_S3_H3_ok.2.1 m (List.mem_toFinset.mp hm)
        simp only [Bool.and_eq_true, beq_iff_eq] at h1; exact h1.2
      have hn1067 : norm10Sq n = 1067 := by
        have h1 := List.all_eq_true.mp below3_S3_H3_ok.2.1 n (List.mem_toFinset.mp hn)
        simp only [Bool.and_eq_true, beq_iff_eq] at h1; exact h1.2
      by_cases hcond : m ≠ n ∧ orbRepN m n = r
      · have hb : (m != n && orbRepN m n == r) = true := by
          rw [Bool.and_eq_true, bne_iff_ne, beq_iff_eq]; exact hcond
        rw [hb]
        simp only [hcond.2, ne_eq, hcond.1, not_false_eq_true, ↓reduceIte]
        have hnm := norm10Sq_cast m; rw [hm1067] at hnm
        have hnn := norm10Sq_cast n; rw [hn1067] at hnn
        have hd := dot10Sq_cast m n
        have hqm : normSqR (v3R + fun i => (decodeD3 m i : ℝ)) = 1067 / 100 := by
          push_cast at hnm; linarith
        have hqn : normSqR (v3R + fun i => (decodeD3 n i : ℝ)) = 1067 / 100 := by
          push_cast at hnn; linarith
        rw [hqm, hqn, hd]; ring
      · have hb : (m != n && orbRepN m n == r) = false := by
          rw [Bool.eq_false_iff]; intro h
          rw [Bool.and_eq_true, bne_iff_ne, beq_iff_eq] at h
          exact hcond h
        rw [hb]
        simp only [Bool.false_eq_true, ↓reduceIte]
        by_cases h1 : orbRepN m n = r
        · have h2 : m = n := by by_contra hne; exact hcond ⟨hne, h1⟩
          subst h2; simp
        · simp only [h1, ↓reduceIte, mul_zero]
    linarith

/-- Instantiated Orbit Bound 4 (`C_SH_near ≤ 26`) for `S₃ × H₃`. -/
lemma orbit_bound_SH {f : Coordinates → ℝ} {a b : ℝ}
    (hmeas : AEMeasurable f (volume.restrict unitCell))
    (hbdd : ∀ᵐ x ∂volume.restrict unitCell, a ≤ f x ∧ f x ≤ b) :
    ∑ g : OhElem, ∑ m ∈ S3N.toFinset, ∑ n ∈ H3N.toFinset,
      ((1 + dotR (v3R + fun i => (decodeD3 m i : ℝ)) (v3R + fun i => (decodeD3 n i : ℝ)) ^ 2 /
          (normSqR (v3R + fun i => (decodeD3 m i : ℝ)) * normSqR (v3R + fun i => (decodeD3 n i : ℝ)))) /
       (normSqR (v3R + fun i => (decodeD3 n i : ℝ)) / (963 / 100) - 9 / 8)) *
      hatSq f (ohActZ g (decodeD3 m - decodeD3 n)) ≤
      48 * 26 * ∫ x in unitCell, (f x - ∫ y in unitCell, f y) ^ 2 := by
  refine orbit_weighted_bessel hmeas hbdd S3N H3N orbsSH _ ?_ ?_ ?_ ?_ ?_ 26 (by norm_num) ?_
  · intro m _ n hn
    have hn_ge : 1107 ≤ norm10Sq n := by
      have h1 := List.all_eq_true.mp below3_S3_H3_ok.2.2 n (List.mem_toFinset.mp hn)
      simp only [Bool.and_eq_true, decide_eq_true_eq] at h1; exact h1.1.2
    have hdn : 0 < normSqR (v3R + fun i => (decodeD3 n i : ℝ)) / (963 / 100) - 9 / 8 := by
      have := norm10Sq_cast n
      have hgeR : (1107 : ℝ) ≤ ((norm10Sq n : ℕ) : ℝ) := by exact_mod_cast hn_ge
      linarith
    exact div_nonneg (add_nonneg zero_le_one
      (div_nonneg (sq_nonneg _) (mul_nonneg (normSqR_nonneg _) (normSqR_nonneg _)))) hdn.le
  · intro m hm n hn _
    have hcov := List.all_eq_true.mp (List.all_eq_true.mp orbs_nonzero_and_cover.2.2.2.2.2.2.2 m
      (List.mem_toFinset.mp hm)) n (List.mem_toFinset.mp hn)
    simp only [List.contains_eq_mem, decide_eq_true_eq] at hcov
    exact List.mem_toFinset.mpr hcov
  · intro r hr
    have h1 := List.all_eq_true.mp orbs_nonzero_and_cover.2.2.2.1 r (List.mem_toFinset.mp hr)
    simpa using h1
  · intro r hr
    have h1 := List.all_eq_true.mp orbs_sorted_even.2.2.2 r (List.mem_toFinset.mp hr)
    simp only [decide_eq_true_eq] at h1; exact ⟨h1.1, h1.2.1⟩
  · intro r hr
    have h1 := List.all_eq_true.mp orbs_sorted_even.2.2.2 r (List.mem_toFinset.mp hr)
    simp only [decide_eq_true_eq] at h1; exact h1.2.2
  · intro r hr
    have hcert := List.all_eq_true.mp cert_SH_ok r (List.mem_toFinset.mp hr)
    simp only [decide_eq_true_eq] at hcert
    have hfold : S3N.foldl (fun acc m => H3N.foldl (fun acc2 n =>
        if orbRepN m n == r then
          let n2 := norm10Sq n
          acc2 + ceilDiv (10000 * (7704 * (1067 * n2 + dot10Sq m n)))
                         (1067 * n2 * (8 * n2 - 8667))
        else acc2) acc) 0 =
        ∑ m ∈ S3N.toFinset, ∑ n ∈ H3N.toFinset,
          if (orbRepN m n == r) = true then
            ceilDiv (10000 * (7704 * (1067 * norm10Sq n + dot10Sq m n)))
                    (1067 * norm10Sq n * (8 * norm10Sq n - 8667))
          else 0 := by
      have hinner : ∀ acc m, H3N.foldl (fun acc2 n =>
          if orbRepN m n == r then
            let n2 := norm10Sq n
            acc2 + ceilDiv (10000 * (7704 * (1067 * n2 + dot10Sq m n)))
                           (1067 * n2 * (8 * n2 - 8667))
          else acc2) acc =
          acc + ∑ n ∈ H3N.toFinset,
            if (orbRepN m n == r) = true then
              ceilDiv (10000 * (7704 * (1067 * norm10Sq n + dot10Sq m n)))
                      (1067 * norm10Sq n * (8 * norm10Sq n - 8667))
            else 0 :=
        fun acc m => foldl_ite_eq_sum H3N partB_lists_ok.2.2.2.2.2.2.2.2.1 _ _ acc
      simp_rw [hinner]
      rw [foldl_add_eq_sum S3N partB_lists_ok.2.2.2.2.2.2.1 _ 0, zero_add]
    rw [hfold] at hcert
    have hcertR : ((∑ m ∈ S3N.toFinset, ∑ n ∈ H3N.toFinset,
        if (orbRepN m n == r) = true then
          ceilDiv (10000 * (7704 * (1067 * norm10Sq n + dot10Sq m n)))
                  (1067 * norm10Sq n * (8 * norm10Sq n - 8667))
        else 0 : ℕ) : ℝ) ≤ 26 * 10000 * (orbSizeFormula r : ℝ) := by exact_mod_cast hcert
    have hterm : 10000 * ∑ m ∈ S3N.toFinset, ∑ n ∈ H3N.toFinset,
        (if orbRepN m n = r then
          (1 + dotR (v3R + fun i => (decodeD3 m i : ℝ)) (v3R + fun i => (decodeD3 n i : ℝ)) ^ 2 /
            (normSqR (v3R + fun i => (decodeD3 m i : ℝ)) * normSqR (v3R + fun i => (decodeD3 n i : ℝ)))) /
          (normSqR (v3R + fun i => (decodeD3 n i : ℝ)) / (963 / 100) - 9 / 8)
        else 0) ≤
        ((∑ m ∈ S3N.toFinset, ∑ n ∈ H3N.toFinset,
          if (orbRepN m n == r) = true then
            ceilDiv (10000 * (7704 * (1067 * norm10Sq n + dot10Sq m n)))
                    (1067 * norm10Sq n * (8 * norm10Sq n - 8667))
          else 0 : ℕ) : ℝ) := by
      push_cast
      rw [Finset.mul_sum]
      refine Finset.sum_le_sum fun m hm => ?_
      rw [Finset.mul_sum]
      refine Finset.sum_le_sum fun n hn => ?_
      by_cases hcond : orbRepN m n = r
      · simp only [hcond, beq_self_eq_true, ↓reduceIte]
        have hm1067 : norm10Sq m = 1067 := by
          have h1 := List.all_eq_true.mp below3_S3_H3_ok.2.1 m (List.mem_toFinset.mp hm)
          simp only [Bool.and_eq_true, beq_iff_eq] at h1; exact h1.2
        have hn_ge : 1107 ≤ norm10Sq n := by
          have h1 := List.all_eq_true.mp below3_S3_H3_ok.2.2 n (List.mem_toFinset.mp hn)
          simp only [Bool.and_eq_true, decide_eq_true_eq] at h1; exact h1.1.2
        have hden_pos : 0 < 1067 * norm10Sq n * (8 * norm10Sq n - 8667) := by
          have : 0 < 8 * norm10Sq n - 8667 := by omega
          positivity
        have hle_ceil := le_ceilDiv_cast
          (a := 10000 * (7704 * (1067 * norm10Sq n + dot10Sq m n))) hden_pos
        have hsub : ((8 * norm10Sq n - 8667 : ℕ) : ℝ) = 8 * ((norm10Sq n : ℕ) : ℝ) - 8667 := by
          rw [Nat.cast_sub (by omega)]; push_cast; ring
        have hnm := norm10Sq_cast m; rw [hm1067] at hnm
        have hnn := norm10Sq_cast n
        have hd := dot10Sq_cast m n
        have hqm : normSqR (v3R + fun i => (decodeD3 m i : ℝ)) = 1067 / 100 := by
          push_cast at hnm; linarith
        have hqn_pos : 0 < normSqR (v3R + fun i => (decodeD3 n i : ℝ)) := by
          have hgeR : (1107 : ℝ) ≤ ((norm10Sq n : ℕ) : ℝ) := by exact_mod_cast hn_ge
          linarith
        have hden1_ne : normSqR (v3R + fun i => (decodeD3 n i : ℝ)) / (963 / 100) - 9 / 8 ≠ 0 := by
          have hgeR : (1107 : ℝ) ≤ ((norm10Sq n : ℕ) : ℝ) := by exact_mod_cast hn_ge
          linarith
        have hden2_ne : 8 * (100 * normSqR (v3R + fun i => (decodeD3 n i : ℝ))) - 8667 ≠ 0 := by
          have hgeR : (1107 : ℝ) ≤ ((norm10Sq n : ℕ) : ℝ) := by exact_mod_cast hn_ge
          linarith
        have heq_frac :
            10000 * ((1 + dotR (v3R + fun i => (decodeD3 m i : ℝ)) (v3R + fun i => (decodeD3 n i : ℝ)) ^ 2 /
                (normSqR (v3R + fun i => (decodeD3 m i : ℝ)) * normSqR (v3R + fun i => (decodeD3 n i : ℝ)))) /
              (normSqR (v3R + fun i => (decodeD3 n i : ℝ)) / (963 / 100) - 9 / 8)) =
            ((10000 * (7704 * (1067 * norm10Sq n + dot10Sq m n)) : ℕ) : ℝ) /
              ((1067 * norm10Sq n * (8 * norm10Sq n - 8667) : ℕ) : ℝ) := by
          push_cast [hsub, hd, hnn]
          rw [hqm]
          field_simp [hqn_pos.ne', hden1_ne, hden2_ne]
          ring
        rw [heq_frac]
        exact hle_ceil
      · have hb : (orbRepN m n == r) = false := beq_false_of_ne hcond
        simp [hcond, hb]
    linarith

/-!
## Section 6.3A: Geometry Helpers, Gap Min-Max Bounds, and Trivial Bounds
-/

noncomputable def k2 (g : OhElem) : Coordinates := B_R_inv (ohActR g v2R)
noncomputable def k3 (g : OhElem) : Coordinates := B_R_inv (ohActR g v3R)
def modeOf (g : OhElem) (e : ℕ × ℕ × ℕ) : Mode := B_Z_inv (ohActZ g (decodeD3 e))

lemma star_innerC (a b : Amplitude) : star (innerC a b) = innerC b a := by
  simp only [innerC, star_sum, star_mul', star_star]
  refine Finset.sum_congr rfl fun i _ => mul_comm _ _

lemma innerC_transBasis {q : Fin 3 → ℝ} (hq : q ≠ 0) (α β : Fin 2) :
    innerC (ofRealVec (transBasis q α)) (ofRealVec (transBasis q β)) =
      if α = β then 1 else 0 := by
  rw [innerC_ofRealVec]
  fin_cases α <;> fin_cases β
  · simp [transBasis, dotR_self, transE1_normSqR hq]
  · simp [transBasis, dotR_transE1_transE2]
  · simp only [transBasis, Fin.mk_one, Fin.zero_eta, Matrix.cons_val_one, Matrix.cons_val_zero,
      Fin.one_eq_zero_iff, Nat.reduceEqDiff, ↓reduceIte]
    have hcomm : dotR (transE2 q) (transE1 q) = dotR (transE1 q) (transE2 q) := by
      simp only [dotR, Fin.sum_univ_three]; ring
    rw [hcomm, dotR_transE1_transE2]; simp
  · simp [transBasis, dotR_self, transE2_normSqR hq]

lemma innerC_curlBasis_same {q : Fin 3 → ℝ} (hq : q ≠ 0) (α β : Fin 2) :
    innerC (crossProduct (ofRealVec q) (ofRealVec (transBasis q α)))
           (crossProduct (ofRealVec q) (ofRealVec (transBasis q β))) =
      if α = β then (normSqR q : ℂ) else 0 := by
  have hq0 : 0 ≤ normSqR q := normSqR_nonneg q
  have hc : ∀ γ : Fin 2,
      crossProduct (ofRealVec q) (ofRealVec (transBasis q γ)) =
        (if γ = 0 then (Real.sqrt (normSqR q) : ℂ) else -(Real.sqrt (normSqR q) : ℂ)) •
          ofRealVec (transBasis q (1 - γ)) := by
    intro γ
    rw [crossProduct_ofRealVec]
    fin_cases γ
    · simp only [transBasis, Fin.zero_eta, Matrix.cons_val_zero, ↓reduceIte, sub_zero,
        Matrix.cons_val_one]
      rw [crossProduct_q_transE1 hq]; ext i; simp [ofRealVec]
    · simp only [transBasis, Fin.mk_one, Matrix.cons_val_one, Fin.one_eq_zero_iff,
        Nat.reduceEqDiff, ↓reduceIte, sub_self, Matrix.cons_val_zero]
      rw [crossProduct_q_transE2 hq]; ext i; simp [ofRealVec]
  rw [hc α, hc β]
  have hsmul : ∀ (c1 c2 : ℂ) (a b : Amplitude), innerC (c1 • a) (c2 • b) = star c1 * c2 * innerC a b := by
    intro c1 c2 a b
    simp only [innerC, Pi.smul_apply, smul_eq_mul, star_mul', Finset.mul_sum]
    refine Finset.sum_congr rfl fun i _ => by ring
  rw [hsmul, innerC_transBasis hq]
  fin_cases α <;> fin_cases β <;>
    simp [Real.mul_self_sqrt hq0, ← Complex.ofReal_mul]

lemma qVec_k2_ne_zero (g : OhElem) (m : Mode) : qVec (k2 g) m ≠ 0 := by
  intro hq
  have h0 := congr_fun hq 0
  rw [qVec_eq_B_R, k2, B_R_B_R_inv] at h0
  simp only [Pi.add_apply, Pi.zero_apply, ohActR, v2R] at h0
  by_cases hs : g.2 0 = true
  · simp [hs] at h0
    have hmul : (-2 : ℝ) + 5 * (B_Z m 0 : ℝ) = 0 := by linarith
    have hint : (-2 : ℤ) + 5 * B_Z m 0 = 0 := by exact_mod_cast hmul
    omega
  · simp [hs] at h0
    have hmul : (2 : ℝ) + 5 * (B_Z m 0 : ℝ) = 0 := by linarith
    have hint : (2 : ℤ) + 5 * B_Z m 0 = 0 := by exact_mod_cast hmul
    omega

lemma qVec_k3_ne_zero (g : OhElem) (m : Mode) : qVec (k3 g) m ≠ 0 := by
  intro hq
  have h0 := congr_fun hq 0
  rw [qVec_eq_B_R, k3, B_R_B_R_inv] at h0
  simp only [Pi.add_apply, Pi.zero_apply, ohActR, v3R] at h0
  by_cases hs : g.2 0 = true
  · simp [hs] at h0
    have hmul : (-3 : ℝ) + 10 * (B_Z m 0 : ℝ) = 0 := by linarith
    have hint : (-3 : ℤ) + 10 * B_Z m 0 = 0 := by exact_mod_cast hmul
    omega
  · simp [hs] at h0
    have hmul : (3 : ℝ) + 10 * (B_Z m 0 : ℝ) = 0 := by linarith
    have hint : (3 : ℤ) + 10 * B_Z m 0 = 0 := by exact_mod_cast hmul
    omega

lemma qVec_k2_modeOf (g : OhElem) {e : ℕ × ℕ × ℕ} (he : (e.1 + e.2.1 + e.2.2) % 2 = 0) :
    qVec (k2 g) (modeOf g e) = ohActR g (v2R + fun i => (decodeD3 e i : ℝ)) := by
  rw [qVec_eq_B_R, k2, B_R_B_R_inv, modeOf, B_Z_B_Z_inv (isD3_ohActZ g (decodeD3_isD3 he)),
    ohActR_add, ohActR_of_int]

lemma qVec_k3_modeOf (g : OhElem) {e : ℕ × ℕ × ℕ} (he : (e.1 + e.2.1 + e.2.2) % 2 = 0) :
    qVec (k3 g) (modeOf g e) = ohActR g (v3R + fun i => (decodeD3 e i : ℝ)) := by
  rw [qVec_eq_B_R, k3, B_R_B_R_inv, modeOf, B_Z_B_Z_inv (isD3_ohActZ g (decodeD3_isD3 he)),
    ohActR_add, ohActR_of_int]

lemma qNormSq_k2_modeOf (g : OhElem) {e : ℕ × ℕ × ℕ} (he : (e.1 + e.2.1 + e.2.2) % 2 = 0) :
    qNormSq (k2 g) (modeOf g e) = normSqR (v2R + fun i => (decodeD3 e i : ℝ)) := by
  rw [qNormSq, qVec_k2_modeOf g he, ohActR_normSq]

lemma qNormSq_k3_modeOf (g : OhElem) {e : ℕ × ℕ × ℕ} (he : (e.1 + e.2.1 + e.2.2) % 2 = 0) :
    qNormSq (k3 g) (modeOf g e) = normSqR (v3R + fun i => (decodeD3 e i : ℝ)) := by
  rw [qNormSq, qVec_k3_modeOf g he, ohActR_normSq]

lemma dotR_qVec_k2_modeOf (g : OhElem) {e1 e2 : ℕ × ℕ × ℕ}
    (h1 : (e1.1 + e1.2.1 + e1.2.2) % 2 = 0) (h2 : (e2.1 + e2.2.1 + e2.2.2) % 2 = 0) :
    dotR (qVec (k2 g) (modeOf g e1)) (qVec (k2 g) (modeOf g e2)) =
      dotR (v2R + fun i => (decodeD3 e1 i : ℝ)) (v2R + fun i => (decodeD3 e2 i : ℝ)) := by
  rw [qVec_k2_modeOf g h1, qVec_k2_modeOf g h2, ohActR_dot]

lemma dotR_qVec_k3_modeOf (g : OhElem) {e1 e2 : ℕ × ℕ × ℕ}
    (h1 : (e1.1 + e1.2.1 + e1.2.2) % 2 = 0) (h2 : (e2.1 + e2.2.1 + e2.2.2) % 2 = 0) :
    dotR (qVec (k3 g) (modeOf g e1)) (qVec (k3 g) (modeOf g e2)) =
      dotR (v3R + fun i => (decodeD3 e1 i : ℝ)) (v3R + fun i => (decodeD3 e2 i : ℝ)) := by
  rw [qVec_k3_modeOf g h1, qVec_k3_modeOf g h2, ohActR_dot]

lemma modeOf_sub (g : OhElem) {e1 e2 : ℕ × ℕ × ℕ}
    (h1 : (e1.1 + e1.2.1 + e1.2.2) % 2 = 0) (h2 : (e2.1 + e2.2.1 + e2.2.2) % 2 = 0) :
    modeOf g e1 - modeOf g e2 = B_Z_inv (ohActZ g (decodeD3 e1 - decodeD3 e2)) := by
  unfold modeOf
  rw [ohActZ_sub, B_Z_inv_sub (isD3_ohActZ g (decodeD3_isD3 h1)) (isD3_ohActZ g (decodeD3_isD3 h2))]

lemma modeOf_inj (g : OhElem) {e1 e2 : ℕ × ℕ × ℕ}
    (h1 : (e1.1 + e1.2.1 + e1.2.2) % 2 = 0) (h2 : (e2.1 + e2.2.1 + e2.2.2) % 2 = 0)
    (heq : modeOf g e1 = modeOf g e2) : e1 = e2 := by
  have hact := B_Z_inv_inj (isD3_ohActZ g (decodeD3_isD3 h1)) (isD3_ohActZ g (decodeD3_isD3 h2)) heq
  have hdec := congr_arg (ohActZ (ohInv g)) hact
  rw [ohActZ_inv_left, ohActZ_inv_left] at hdec
  exact decodeD3_inj hdec

lemma ohActR_inv_left (g : OhElem) (v : Fin 3 → ℝ) :
    ohActR (ohInv g) (ohActR g v) = v := by
  rw [← ohActR_mul, ohMul_inv_left]
  ext i; simp [ohActR, ohOne]

lemma mode_out_v3_gt_20 (g : OhElem) (m : Mode)
    (hnb : m ∉ below3N.toFinset.image (modeOf g))
    (hns : m ∉ S3N.toFinset.image (modeOf g))
    (hnh : m ∉ H3N.toFinset.image (modeOf g)) :
    20 < qNormSq (k3 g) m := by
  set d : Fin 3 → ℤ := ohActZ (ohInv g) (B_Z m)
  have hdD3 : isD3 d := isD3_ohActZ (ohInv g) (B_Z_isD3 m)
  have hq_eq : qNormSq (k3 g) m = normSqR (v3R + fun i => (d i : ℝ)) := by
    rw [qNormSq, qVec_eq_B_R, k3, B_R_B_R_inv, ← ohActR_normSq (ohInv g),
      ohActR_add, ohActR_inv_left, ← ohActR_of_int]
  rw [hq_eq]
  by_contra hle20
  push Not at hle20
  have hfin3 : ∀ x : Fin 3, x = 0 ∨ x = 1 ∨ x = 2 := by decide
  have hbound : ∀ i : Fin 3, -4 ≤ d i ∧ d i ≤ 4 := by
    intro i
    have hsq : (3 / 10 + (d i : ℝ)) ^ 2 ≤ 20 := by
      have h1 : (v3R i + (d i : ℝ)) ^ 2 ≤ normSqR (v3R + fun j => (d j : ℝ)) := by
        simp only [normSqR, Fin.sum_univ_three, Pi.add_apply]
        rcases hfin3 i with rfl | rfl | rfl <;>
          nlinarith [sq_nonneg (v3R 0 + (d 0 : ℝ)), sq_nonneg (v3R 1 + (d 1 : ℝ)),
            sq_nonneg (v3R 2 + (d 2 : ℝ))]
      simpa [v3R] using le_trans h1 hle20
    have hR : (-5 : ℝ) < (d i : ℝ) ∧ (d i : ℝ) < 5 := by constructor <;> nlinarith
    have hZ1 : (-5 : ℤ) < d i := by exact_mod_cast hR.1
    have hZ2 : d i < 5 := by exact_mod_cast hR.2
    omega
  let e0 : Fin 9 := ⟨(d 0 + 4).toNat, by have := hbound 0; omega⟩
  let e1 : Fin 9 := ⟨(d 1 + 4).toNat, by have := hbound 1; omega⟩
  let e2 : Fin 9 := ⟨(d 2 + 4).toNat, by have := hbound 2; omega⟩
  let e : ℕ × ℕ × ℕ := (e0.val, e1.val, e2.val)
  have hdec : decodeD3 e = d := by
    have b0 := hbound 0; have b1 := hbound 1; have b2 := hbound 2
    ext i; fin_cases i <;> simp [decodeD3, e, e0, e1, e2] <;> omega
  have he_even : (e0.val + e1.val + e2.val) % 2 = 0 := by
    have b0 := hbound 0; have b1 := hbound 1; have b2 := hbound 2
    unfold isD3 at hdD3; simp only [e0, e1, e2]; omega
  have hnorm_le : norm10Sq e ≤ 2000 := by
    have hcast := norm10Sq_cast e
    rw [hdec] at hcast
    have hleR : ((norm10Sq e : ℕ) : ℝ) ≤ 2000 := by linarith
    exact_mod_cast hleR
  have hm_eq : modeOf g e = m := by
    unfold modeOf
    rw [hdec, ohActZ_inv_right, B_Z_inv_B_Z]
  rcases below3_S3_H3_complete e0 e1 e2 he_even hnorm_le with hb | hs | hh
  · exact hnb (hm_eq ▸ Finset.mem_image_of_mem (modeOf g) (List.mem_toFinset.mpr hb))
  · exact hns (hm_eq ▸ Finset.mem_image_of_mem (modeOf g) (List.mem_toFinset.mpr hs))
  · exact hnh (hm_eq ▸ Finset.mem_image_of_mem (modeOf g) (List.mem_toFinset.mpr hh))

lemma mode_not_below3_ge (g : OhElem) (m : Mode)
    (hnb : m ∉ below3N.toFinset.image (modeOf g)) :
    1067 / 100 ≤ qNormSq (k3 g) m := by
  by_cases hs : m ∈ S3N.toFinset.image (modeOf g)
  · rcases Finset.mem_image.mp hs with ⟨e, he, rfl⟩
    have h1 := List.all_eq_true.mp below3_S3_H3_ok.2.1 e (List.mem_toFinset.mp he)
    simp only [Bool.and_eq_true, beq_iff_eq] at h1
    rw [qNormSq_k3_modeOf g h1.1]
    have hcast := norm10Sq_cast e; rw [h1.2] at hcast; push_cast at hcast; linarith
  · by_cases hh : m ∈ H3N.toFinset.image (modeOf g)
    · rcases Finset.mem_image.mp hh with ⟨e, he, rfl⟩
      have h1 := List.all_eq_true.mp below3_S3_H3_ok.2.2 e (List.mem_toFinset.mp he)
      simp only [Bool.and_eq_true, beq_iff_eq, decide_eq_true_eq] at h1
      rw [qNormSq_k3_modeOf g h1.1.1]
      have hcast := norm10Sq_cast e
      have hgeR : (1107 : ℝ) ≤ ((norm10Sq e : ℕ) : ℝ) := by exact_mod_cast h1.1.2
      linarith
    · have hgt := mode_out_v3_gt_20 g m hnb hs hh
      linarith

lemma gap_minMax_bounds {ε : Coordinates → ℝ} {c : ℝ} (hε : PermittivityWithin ε c)
    {lower upper : ℝ} (hlo : 0 < lower) (hlu : lower < upper)
    (hbands : ∀ k ∈ reciprocalCell, bandFrequency ε 136 k ≤ lower ∧ upper ≤ bandFrequency ε 137 k)
    {k : Coordinates} (hnz : ∀ m : Mode, qVec k m ≠ 0) :
    minMax ε k 136 ≤ lower ^ 2 ∧ upper ^ 2 ≤ minMax ε k 137 := by
  obtain ⟨n, hn⟩ := exists_rep_reciprocalCell k
  set k' : Coordinates := k + fun i => (n i : ℝ)
  have hk'0 : k' ≠ 0 := by
    intro h0
    apply hnz n
    have hq : qVec k' 0 = qVec k n := by
      ext i; fin_cases i <;> simp [qVec, k']
    rw [← hq, h0]
    ext i; fin_cases i <;> simp [qVec]
  have hb := hbands k' hn
  simp only [bandFrequency, hk'0, ↓reduceIte, k', minMax_add_int] at hb
  have hnn136 : 0 ≤ minMax ε k 136 := minMax_nonneg hε k 136
  have hnn137 : 0 ≤ minMax ε k 137 := minMax_nonneg hε k 137
  constructor
  · have h1 := mul_self_le_mul_self (Real.sqrt_nonneg _) hb.1
    rw [Real.mul_self_sqrt hnn136, ← sq] at h1
    exact h1
  · have h2 := mul_self_le_mul_self (le_trans hlo.le hlu.le) hb.2
    rw [Real.mul_self_sqrt hnn137, ← sq] at h2
    exact h2

lemma trivial_gap_bounds {ε : Coordinates → ℝ}
    (hε : PermittivityWithin ε (9 / 8))
    {lower upper : ℝ} (hlo : 0 < lower) (hlu : lower < upper)
    (hratio : (3 / 1000 : ℝ) ≤ 2 * (upper - lower) / (upper + lower))
    (hbands : ∀ k ∈ reciprocalCell, bandFrequency ε 136 k ≤ lower ∧ upper ≤ bandFrequency ε 137 k) :
    (2003 / 1997 : ℝ) ^ 2 * lower ^ 2 ≤ upper ^ 2 ∧
    upper ^ 2 ≤ 242 / 25 ∧
    (1067 / 100 : ℝ) / (9 / 8) ≤ lower ^ 2 ∧
    (19 / 2 : ℝ) ≤ upper ^ 2 ∧
    lower ^ 2 < 963 / 100 := by
  have hratio_lin : (2003 / 1997 : ℝ) * lower ≤ upper := by
    have hsum_pos : 0 < upper + lower := by linarith
    rw [le_div_iff₀ hsum_pos] at hratio
    linarith
  have hratio_sq : (2003 / 1997 : ℝ) ^ 2 * lower ^ 2 ≤ upper ^ 2 := by
    nlinarith [hratio_lin]
  have hup_le : upper ^ 2 ≤ 242 / 25 := by
    have hg := (gap_minMax_bounds hε hlo hlu hbands (qVec_k2_ne_zero ohOne)).2
    let M2 : Finset (ℕ × ℕ × ℕ) := L2N.toFinset ∪ T2N.toFinset
    have hdisj : Disjoint L2N.toFinset T2N.toFinset := by
      rw [Finset.disjoint_left]
      intro e he1 he2
      have h1 := List.all_eq_true.mp L2N_T2N_ok.2.2 e (List.mem_toFinset.mp he1)
      simp only [Bool.not_eq_true', List.contains_eq_mem, decide_eq_false_iff_not] at h1
      exact h1 (List.mem_toFinset.mp he2)
    have hM2_even : ∀ e ∈ M2, (e.1 + e.2.1 + e.2.2) % 2 = 0 := by
      intro e he
      rcases Finset.mem_union.mp he with hL | hT
      · have h1 := List.all_eq_true.mp L2N_T2N_ok.1 e (List.mem_toFinset.mp hL)
        simp only [Bool.and_eq_true, beq_iff_eq] at h1; exact h1.1
      · have h1 := List.all_eq_true.mp L2N_T2N_ok.2.1 e (List.mem_toFinset.mp hT)
        simp only [Bool.and_eq_true, beq_iff_eq] at h1; exact h1.1
    have hinj : Set.InjOn (modeOf ohOne) (M2 : Set (ℕ × ℕ × ℕ)) :=
      fun e1 h1 e2 h2 heq => modeOf_inj ohOne (hM2_even e1 h1) (hM2_even e2 h2) heq
    let F : Finset Mode := M2.image (modeOf ohOne)
    have hF_card : 137 ≤ 2 * F.card := by
      rw [Finset.card_image_of_injOn hinj, Finset.card_union_of_disjoint hdisj,
        List.toFinset_card_of_nodup partB_lists_ok.1,
        List.toFinset_card_of_nodup partB_lists_ok.2.2.1,
        partB_lists_ok.2.1, partB_lists_ok.2.2.2.1]
      omega
    have hle := minMax_le_of_modes hε (by omega : 0 < 137)
      (fun m _ => qVec_k2_ne_zero ohOne m) hF_card (M := 242 / 25) ?_
    · linarith
    · intro m hm
      rcases Finset.mem_image.mp hm with ⟨e, he, rfl⟩
      rw [qNormSq_k2_modeOf ohOne (hM2_even e he)]
      have hcast := norm5Sq_cast e
      rcases Finset.mem_union.mp he with hL | hT
      · have h1 := List.all_eq_true.mp L2N_T2N_ok.1 e (List.mem_toFinset.mp hL)
        simp only [Bool.and_eq_true, decide_eq_true_eq] at h1
        have hleR : ((norm5Sq e : ℕ) : ℝ) ≤ 222 := by exact_mod_cast h1.2
        linarith
      · have h1 := List.all_eq_true.mp L2N_T2N_ok.2.1 e (List.mem_toFinset.mp hT)
        simp only [Bool.and_eq_true, beq_iff_eq] at h1
        rw [h1.2] at hcast; push_cast at hcast; linarith
  have hlo_ge : (1067 / 100 : ℝ) / (9 / 8) ≤ lower ^ 2 := by
    have hg := (gap_minMax_bounds hε hlo hlu hbands (qVec_k3_ne_zero ohOne)).1
    let F : Finset Mode := below3N.toFinset.image (modeOf ohOne)
    have hcard : 2 * F.card < 136 := by
      have h1 : F.card ≤ below3N.toFinset.card := Finset.card_image_le
      have h2 : below3N.toFinset.card ≤ below3N.length := List.toFinset_card_le _
      have h3 := partB_lists_ok.2.2.2.2.2.1
      omega
    have hge := le_minMax_of_excluded_modes hε (k := k3 ohOne) (j := 136)
      (fun m _ => qVec_k3_ne_zero ohOne m) hcard (M := 1067 / 100)
      (fun m hm => mode_not_below3_ge ohOne m hm)
    linarith
  refine ⟨hratio_sq, hup_le, hlo_ge, ?_, ?_⟩
  · nlinarith
  · nlinarith

/-!
## Section 6.3B: Side 1 — Upper Bound on `upper ^ 2` via `O_h`-Orbit Averaging at `v₂`
-/

/-- Abstract per-`g` Side 1 Schur-complement + zero-diagonal HS bound, parameterized by opaque
`L T : Finset (ℕ × ℕ × ℕ)` so Lean never unfolds concrete mode lists during typechecking. -/
lemma side1_per_g {ε : Coordinates → ℝ}
    (hε : PermittivityWithin ε (9 / 8))
    {Λ : ℝ} (hΛ_ge : (19 / 2 : ℝ) ≤ Λ)
    (g : OhElem) (hgap_g : Λ ≤ minMax ε (k2 g) 137)
    (L T : Finset (ℕ × ℕ × ℕ))
    (hL_card : L.card = 62) (hT_card : T.card = 9) (hdisjLT : Disjoint L T)
    (hL_even : ∀ e ∈ L, (e.1 + e.2.1 + e.2.2) % 2 = 0)
    (hL_norm : ∀ e ∈ L, normSqR (v2R + fun i => (decodeD3 e i : ℝ)) ≤ 222 / 25)
    (hT_even : ∀ e ∈ T, (e.1 + e.2.1 + e.2.2) % 2 = 0)
    (hT_norm : ∀ e ∈ T, normSqR (v2R + fun i => (decodeD3 e i : ℝ)) = 242 / 25) :
    6 * (Λ - (242 / 25 : ℝ) * (∫ x in unitCell, (ε x)⁻¹)) ≤
      2 * Real.sqrt (∑ m ∈ T, ∑ n ∈ T,
        (if m ≠ n then
          (normSqR (v2R + fun i => (decodeD3 m i : ℝ)) * normSqR (v2R + fun i => (decodeD3 n i : ℝ)) +
           dotR (v2R + fun i => (decodeD3 m i : ℝ)) (v2R + fun i => (decodeD3 n i : ℝ)) ^ 2)
        else 0) * hatSq (fun x => (ε x)⁻¹) (ohActZ g (decodeD3 m - decodeD3 n))) +
      ∑ m ∈ T, ∑ n ∈ L,
        ((normSqR (v2R + fun i => (decodeD3 m i : ℝ)) * normSqR (v2R + fun i => (decodeD3 n i : ℝ)) +
          dotR (v2R + fun i => (decodeD3 m i : ℝ)) (v2R + fun i => (decodeD3 n i : ℝ)) ^ 2) /
         (19 / 2 - normSqR (v2R + fun i => (decodeD3 n i : ℝ)))) *
        hatSq (fun x => (ε x)⁻¹) (ohActZ g (decodeD3 m - decodeD3 n)) := by
  let w : Coordinates → ℝ := fun x => (ε x)⁻¹
  set w0 : ℝ := ∫ x in unitCell, w x
  have hw_meas : AEMeasurable w (volume.restrict unitCell) := hε.2.1.inv
  have hw_bdd : ∀ᵐ x ∂volume.restrict unitCell, (8 / 9 : ℝ) ≤ w x ∧ w x ≤ 1 := by
    filter_upwards [hε.2.2] with x ⟨h1, h2⟩
    have hpos : 0 < ε x := by linarith
    refine ⟨?_, inv_le_one_of_one_le₀ h1⟩
    rw [show (8 / 9 : ℝ) = (9 / 8 : ℝ)⁻¹ by norm_num]
    exact inv_anti₀ hpos h2
  set k := k2 g
  let M2 : Finset (ℕ × ℕ × ℕ) := L ∪ T
  have hM2_even : ∀ e ∈ M2, (e.1 + e.2.1 + e.2.2) % 2 = 0 := by
    intro e he
    rcases Finset.mem_union.mp he with hL | hT
    · exact hL_even e hL
    · exact hT_even e hT
  have hM2_card : M2.card = 71 := by
    rw [Finset.card_union_of_disjoint hdisjLT, hL_card, hT_card]
  have hmode_inj : Set.InjOn (modeOf g) (M2 : Set (ℕ × ℕ × ℕ)) :=
    fun e1 h1 e2 h2 heq => modeOf_inj g (hM2_even e1 h1) (hM2_even e2 h2) heq
  let eBasis (e : ℕ × ℕ × ℕ) (p : Fin 2) : Amplitude :=
    ofRealVec (transBasis (qVec k (modeOf g e)) p)
  let uBasis (e : ℕ × ℕ × ℕ) (p : Fin 2) : Amplitude :=
    crossProduct (wavevector k (modeOf g e)) (eBasis e p)
  let Φ : (M2 × Fin 2 → ℂ) →ₗ[ℂ] FourierField :=
    { toFun := fun x => ∑ e : M2, Finsupp.single (modeOf g e.val) (∑ p : Fin 2, x (e, p) • eBasis e.val p)
      map_add' := fun x y => by
        rw [← Finset.sum_add_distrib]
        refine Finset.sum_congr rfl fun e _ => ?_
        rw [← Finsupp.single_add]; congr 1
        rw [← Finset.sum_add_distrib]
        refine Finset.sum_congr rfl fun p _ => by simp [add_smul]
      map_smul' := fun z x => by
        simp only [RingHom.id_apply, Finset.smul_sum]
        refine Finset.sum_congr rfl fun e _ => ?_
        rw [Finsupp.smul_single]; congr 1
        rw [Finset.smul_sum]
        refine Finset.sum_congr rfl fun p _ => by simp [smul_smul] }
  have hΦ_apply : ∀ (x : M2 × Fin 2 → ℂ) (e : M2),
      Φ x (modeOf g e.val) = ∑ p : Fin 2, x (e, p) • eBasis e.val p := by
    intro x e
    simp only [Φ, LinearMap.coe_mk, AddHom.coe_mk, Finsupp.coe_finsetSum, Finset.sum_apply]
    rw [Finset.sum_eq_single e]
    · exact Finsupp.single_eq_same
    · intro e' _ hne
      have hmne : modeOf g e'.val ≠ modeOf g e.val := fun heq =>
        hne (Subtype.ext (hmode_inj e'.property e.property heq))
      exact Finsupp.single_eq_of_ne hmne.symm
    · intro hnot; exact absurd (Finset.mem_univ e) hnot
  have hΦ_apply_out : ∀ (x : M2 × Fin 2 → ℂ) (m : Mode),
      m ∉ M2.image (modeOf g) → Φ x m = 0 := by
    intro x m hm
    simp only [Φ, LinearMap.coe_mk, AddHom.coe_mk, Finsupp.coe_finsetSum, Finset.sum_apply]
    refine Finset.sum_eq_zero fun e _ => ?_
    have hmne : modeOf g e.val ≠ m := fun heq =>
      hm (heq ▸ Finset.mem_image_of_mem (modeOf g) e.property)
    exact Finsupp.single_eq_of_ne hmne.symm
  have hΦ_trans : ∀ x : M2 × Fin 2 → ℂ, Φ x ∈ transverse k := by
    intro x
    rw [transverse_mem_iff]
    intro m
    by_cases hm : m ∈ M2.image (modeOf g)
    · rcases Finset.mem_image.mp hm with ⟨e, he, rfl⟩
      rw [hΦ_apply x ⟨e, he⟩]
      simp only [Finset.sum_apply, Pi.smul_apply, smul_eq_mul, Finset.mul_sum]
      rw [Finset.sum_comm]
      refine Finset.sum_eq_zero fun p _ => ?_
      have hdot : ∑ i : Fin 3, wavevector k (modeOf g e) i * eBasis e p i = 0 := by
        have h1 : ∑ i : Fin 3, wavevector k (modeOf g e) i * eBasis e p i =
            (dotR (qVec k (modeOf g e)) (transBasis (qVec k (modeOf g e)) p) : ℂ) := by
          simp only [wavevector_eq_ofRealVec, ofRealVec, eBasis, dotR]
          push_cast; rfl
        rw [h1]
        have h0R : dotR (qVec k (modeOf g e)) (transBasis (qVec k (modeOf g e)) p) = 0 := by
          fin_cases p
          · exact dotR_q_transE1
          · exact dotR_q_transE2 (qVec_k2_ne_zero g _)
        rw [h0R, Complex.ofReal_zero]
      calc ∑ i : Fin 3, wavevector k (modeOf g e) i * (x (⟨e, he⟩, p) * eBasis e p i)
          = x (⟨e, he⟩, p) * ∑ i : Fin 3, wavevector k (modeOf g e) i * eBasis e p i := by
            rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun i _ => by ring
        _ = 0 := by rw [hdot, mul_zero]
    · rw [hΦ_apply_out x m hm]; simp
  have hΦ_norm : ∀ x : M2 × Fin 2 → ℂ,
      (Φ x).sum (fun _ a => normSquared a) = ∑ i : M2 × Fin 2, Complex.normSq (x i) := by
    intro x
    have hsupp : (Φ x).support ⊆ M2.image (modeOf g) := by
      intro m hm
      by_contra hnot
      exact Finsupp.mem_support_iff.mp hm (hΦ_apply_out x m hnot)
    rw [Finsupp.sum_of_support_subset (Φ x) hsupp (fun _ a => normSquared a) (fun _ _ => by simp [normSquared])]
    rw [Finset.sum_image hmode_inj, ← Finset.sum_coe_sort, Fintype.sum_prod_type]
    refine Finset.sum_congr rfl fun e _ => ?_
    rw [hΦ_apply x e, normSquared_eq_innerC]
    have hinner : innerC (∑ p : Fin 2, x (e, p) • eBasis e.val p)
        (∑ r : Fin 2, x (e, r) • eBasis e.val r) =
        ∑ p : Fin 2, star (x (e, p)) * x (e, p) := by
      simp only [innerC, Finset.sum_apply, Pi.smul_apply, smul_eq_mul, star_sum, star_mul',
        Finset.sum_mul, Finset.mul_sum]
      calc ∑ i : Fin 3, ∑ r : Fin 2, ∑ p : Fin 2,
              (star (x (e, p)) * star (eBasis e.val p i)) * (x (e, r) * eBasis e.val r i)
          = ∑ p : Fin 2, ∑ r : Fin 2, (star (x (e, p)) * x (e, r)) *
              innerC (eBasis e.val p) (eBasis e.val r) := by
            have hswap : ∀ i : Fin 3,
                ∑ r : Fin 2, ∑ p : Fin 2,
                  (star (x (e, p)) * star (eBasis e.val p i)) * (x (e, r) * eBasis e.val r i) =
                ∑ p : Fin 2, ∑ r : Fin 2,
                  (star (x (e, p)) * star (eBasis e.val p i)) * (x (e, r) * eBasis e.val r i) :=
              fun _ => Finset.sum_comm
            simp_rw [hswap]
            rw [Finset.sum_comm]
            refine Finset.sum_congr rfl fun p _ => ?_
            rw [Finset.sum_comm]
            refine Finset.sum_congr rfl fun r _ => ?_
            simp only [innerC, Finset.mul_sum]
            exact Finset.sum_congr rfl fun i _ => by ring
        _ = ∑ p : Fin 2, ∑ r : Fin 2, (star (x (e, p)) * x (e, r)) * (if p = r then (1 : ℂ) else 0) := by
            refine Finset.sum_congr rfl fun p _ => Finset.sum_congr rfl fun r _ => ?_
            rw [innerC_transBasis (qVec_k2_ne_zero g _)]
        _ = ∑ p : Fin 2, star (x (e, p)) * x (e, p) := by simp
    rw [hinner, Complex.re_sum]
    refine Finset.sum_congr rfl fun p _ => by simp [Complex.normSq_apply, Complex.mul_re]
  have hΦ_inj : Function.Injective Φ := by
    intro x1 x2 heq
    have hdiff : Φ (x1 - x2) = 0 := by rw [map_sub, heq, sub_self]
    have hnorm := hΦ_norm (x1 - x2)
    rw [hdiff, Finsupp.sum_zero_index] at hnorm
    ext i
    have hle : Complex.normSq ((x1 - x2) i) ≤ 0 := by
      rw [hnorm]
      exact Finset.single_le_sum (fun j _ => Complex.normSq_nonneg _) (Finset.mem_univ i)
    have h0 : Complex.normSq ((x1 - x2) i) = 0 := le_antisymm hle (Complex.normSq_nonneg _)
    exact sub_eq_zero.mp (Complex.normSq_eq_zero.mp h0)
  let Wmat : Matrix (M2 × Fin 2) (M2 × Fin 2) ℂ := fun i j =>
    fourierCoeff w (modeOf g i.1.val - modeOf g j.1.val) * innerC (uBasis i.1.val i.2) (uBasis j.1.val j.2)
  let Hmat : Matrix (M2 × Fin 2) (M2 × Fin 2) ℂ := fun i j =>
    Wmat i j - if i = j then (Λ : ℂ) else 0
  have hW_herm : ∀ i j, star (Wmat j i) = Wmat i j := by
    intro i j
    simp only [Wmat, star_mul', star_innerC]
    rw [← fourierCoeff_neg, neg_sub, mul_comm]
  have hH_herm : Hmat.IsHermitian := by
    ext i j
    change star (Hmat j i) = Hmat i j
    simp only [Hmat, star_sub]
    rw [hW_herm i j]
    by_cases hij : i = j
    · subst hij; simp
    · have hji : j ≠ i := Ne.symm hij
      simp [hij, hji]
  have hquad_W : ∀ x : M2 × Fin 2 → ℂ,
      ∫ x' in unitCell, w x' * normSquared (blochCurl k (Φ x) x') =
        ∑ i : M2 × Fin 2, ∑ j : M2 × Fin 2, (star (x i) * Wmat i j * x j).re := by
    intro x
    let F : Finset Mode := M2.image (modeOf g)
    let uMap : Mode → Amplitude := fun m => crossProduct (wavevector k m) (Φ x m)
    have hcurl_eq : ∀ x', blochCurl k (Φ x) x' = ∑ m ∈ F, planeWave m x' • uMap m := by
      intro x'
      unfold blochCurl
      have hsupp : (Φ x).support ⊆ F := by
        intro m hm
        by_contra hnot
        exact Finsupp.mem_support_iff.mp hm (hΦ_apply_out x m hnot)
      exact Finsupp.sum_of_support_subset (Φ x) hsupp
        (fun m a => planeWave m x' • crossProduct (wavevector k m) a)
        (fun _ _ => by simp [crossProduct])
    simp_rw [hcurl_eq]
    rw [integral_weighted_normSquared_sum hw_meas hw_bdd F uMap]
    rw [Finset.sum_image hmode_inj, ← Finset.sum_coe_sort]
    have hinner_m : ∀ e1 : M2, ∑ m2 ∈ F, (fourierCoeff w (modeOf g e1.val - m2) * innerC (uMap (modeOf g e1.val)) (uMap m2)).re =
        ∑ e2 : M2, (fourierCoeff w (modeOf g e1.val - modeOf g e2.val) *
          innerC (uMap (modeOf g e1.val)) (uMap (modeOf g e2.val))).re := by
      intro e1
      rw [Finset.sum_image hmode_inj, ← Finset.sum_coe_sort]
    simp_rw [hinner_m]
    have huMap : ∀ e : M2, uMap (modeOf g e.val) = ∑ p : Fin 2, x (e, p) • uBasis e.val p := by
      intro e
      simp only [uMap, hΦ_apply x e, uBasis]
      rw [map_sum]
      refine Finset.sum_congr rfl fun p _ => map_smul _ _ _
    rw [Fintype.sum_prod_type]
    refine Finset.sum_congr rfl fun e1 _ => ?_
    have hterm : ∑ e2 : M2, (fourierCoeff w (modeOf g e1.val - modeOf g e2.val) *
        innerC (uMap (modeOf g e1.val)) (uMap (modeOf g e2.val))).re =
        ∑ p1 : Fin 2, ∑ e2 : M2, ∑ p2 : Fin 2,
          (star (x (e1, p1)) * Wmat (e1, p1) (e2, p2) * x (e2, p2)).re := by
      calc ∑ e2 : M2, (fourierCoeff w (modeOf g e1.val - modeOf g e2.val) *
              innerC (uMap (modeOf g e1.val)) (uMap (modeOf g e2.val))).re
          = ∑ e2 : M2, ∑ p1 : Fin 2, ∑ p2 : Fin 2,
              (star (x (e1, p1)) * Wmat (e1, p1) (e2, p2) * x (e2, p2)).re := by
            refine Finset.sum_congr rfl fun e2 _ => ?_
            rw [huMap e1, huMap e2]
            have hC : fourierCoeff w (modeOf g e1.val - modeOf g e2.val) *
                innerC (∑ p1 : Fin 2, x (e1, p1) • uBasis e1.val p1)
                       (∑ p2 : Fin 2, x (e2, p2) • uBasis e2.val p2) =
                ∑ p1 : Fin 2, ∑ p2 : Fin 2,
                  star (x (e1, p1)) * Wmat (e1, p1) (e2, p2) * x (e2, p2) := by
              simp only [innerC, Wmat, Finset.sum_apply, Pi.smul_apply, smul_eq_mul,
                star_sum, star_mul', Finset.sum_mul, Finset.mul_sum]
              have hswap : ∀ i : Fin 3,
                  ∑ p2 : Fin 2, ∑ p1 : Fin 2,
                    fourierCoeff w (modeOf g e1.val - modeOf g e2.val) *
                      (star (x (e1, p1)) * star (uBasis e1.val p1 i) * (x (e2, p2) * uBasis e2.val p2 i)) =
                  ∑ p1 : Fin 2, ∑ p2 : Fin 2,
                    fourierCoeff w (modeOf g e1.val - modeOf g e2.val) *
                      (star (x (e1, p1)) * star (uBasis e1.val p1 i) * (x (e2, p2) * uBasis e2.val p2 i)) :=
                fun _ => Finset.sum_comm
              simp_rw [hswap]
              rw [Finset.sum_comm]
              refine Finset.sum_congr rfl fun p1 _ => ?_
              rw [Finset.sum_comm]
              refine Finset.sum_congr rfl fun p2 _ => ?_
              exact Finset.sum_congr rfl fun i _ => by ring
            rw [hC, Complex.re_sum]
            exact Finset.sum_congr rfl fun p1 _ => Complex.re_sum _ _
        _ = ∑ p1 : Fin 2, ∑ e2 : M2, ∑ p2 : Fin 2,
              (star (x (e1, p1)) * Wmat (e1, p1) (e2, p2) * x (e2, p2)).re := Finset.sum_comm
    rw [hterm]
    refine Finset.sum_congr rfl fun p1 _ =>
      (Fintype.sum_prod_type (fun j : M2 × Fin 2 =>
        (star (x (e1, p1)) * Wmat (e1, p1) j * x j).re)).symm
  have hquad_H : ∀ x : M2 × Fin 2 → ℂ,
      (∑ i : M2 × Fin 2, ∑ j : M2 × Fin 2, (star (x i) * Hmat i j * x j)).re =
        (∫ x' in unitCell, w x' * normSquared (blochCurl k (Φ x) x')) -
          Λ * ∑ i : M2 × Fin 2, Complex.normSq (x i) := by
    intro x
    have hexp : ∀ i j : M2 × Fin 2,
        star (x i) * Hmat i j * x j =
          star (x i) * Wmat i j * x j - if i = j then (Λ : ℂ) * (star (x i) * x i) else 0 := by
      intro i j
      by_cases hij : i = j
      · subst hij; simp only [Hmat, ↓reduceIte]; ring
      · simp only [Hmat, hij, ↓reduceIte, sub_zero]
    simp only [hexp, Finset.sum_sub_distrib, Finset.sum_ite_eq, Finset.mem_univ, ↓reduceIte]
    rw [Complex.sub_re, Complex.re_sum, Complex.re_sum]
    have h1 : ∑ i : M2 × Fin 2, (∑ j : M2 × Fin 2, star (x i) * Wmat i j * x j).re =
        ∫ x' in unitCell, w x' * normSquared (blochCurl k (Φ x) x') := by
      rw [hquad_W x]
      exact Finset.sum_congr rfl fun i _ => Complex.re_sum _ _
    have h2 : ∑ i : M2 × Fin 2, ((Λ : ℂ) * (star (x i) * x i)).re =
        Λ * ∑ i : M2 × Fin 2, Complex.normSq (x i) := by
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun i _ => ?_
      rw [Complex.re_ofReal_mul]
      congr 1; simp [Complex.normSq_apply, Complex.mul_re]
    rw [h1, h2]
  have hcard142 : Fintype.card (M2 × Fin 2) + 1 = 137 + 6 := by
    rw [Fintype.card_prod, Fintype.card_coe, Fintype.card_fin, hM2_card]
  have hdich := hermitian_dichotomy Hmat hH_herm hcard142 (by omega)
  rcases hdich with ⟨S, hS_rank, η, hη_pos, hS_neg⟩ | ⟨U, hU_rank, hU_nn⟩
  · exfalso
    let S' : Submodule ℂ FourierField := S.map Φ
    have hS'_trans : S' ≤ transverse k := by
      rintro _ ⟨x, _, rfl⟩; exact hΦ_trans x
    have : Module.Finite ℂ S' := Module.Finite.map S Φ
    have hS'_rank : Module.finrank ℂ S' = 137 := by
      have hmap : S' = LinearMap.range (Φ.comp S.subtype) := by ext y; simp [S']
      have hinj : Function.Injective (Φ.comp S.subtype) :=
        fun a b h => S.subtype_injective (hΦ_inj h)
      rw [hmap, LinearMap.finrank_range_of_inj hinj, hS_rank]
    have hray_le : ∀ h ∈ S', h ≠ 0 → rayleigh ε k h ≤ Λ - η := by
      rintro _ ⟨x, hxS, rfl⟩ hne
      have hnorm_pos : 0 < (Φ x).sum (fun _ a => normSquared a) := field_norm_pos hne
      have hqx := hS_neg x hxS
      rw [hquad_H x] at hqx
      rw [rayleigh, div_le_iff₀ hnorm_pos, hΦ_norm x]
      linarith
    have hminMax_le := minMax_le_of_subspace hε (by omega : 0 < 137) hS'_trans hS'_rank hray_le
    linarith
  · let inL : L → M2 := fun e => ⟨e.val, Finset.mem_union_left _ e.property⟩
    let inT : T → M2 := fun e => ⟨e.val, Finset.mem_union_right _ e.property⟩
    have hsum_M2 : ∀ (f : M2 → ℝ),
        ∑ e : M2, f e = (∑ e : L, f (inL e)) + ∑ e : T, f (inT e) := by
      intro f
      let f' : ℕ × ℕ × ℕ → ℝ := fun e => if he : e ∈ M2 then f ⟨e, he⟩ else 0
      have h1 : ∑ e : M2, f e = ∑ e ∈ M2, f' e := by
        rw [← Finset.sum_coe_sort M2 f']
        exact Finset.sum_congr rfl fun e _ => by simp [f', e.property]
      have h2 : ∑ e ∈ L, f' e = ∑ e : L, f (inL e) := by
        rw [← Finset.sum_coe_sort L f']
        exact Finset.sum_congr rfl fun e _ => by simp [f', inL, (inL e).property]
      have h3 : ∑ e ∈ T, f' e = ∑ e : T, f (inT e) := by
        rw [← Finset.sum_coe_sort T f']
        exact Finset.sum_congr rfl fun e _ => by simp [f', inT, (inT e).property]
      rw [h1, Finset.sum_union hdisjLT, h2, h3]
    let ΔTT : (T × Fin 2) → (T × Fin 2) → ℂ := fun i j =>
      if i.1 = j.1 then 0 else Wmat (inT i.1, i.2) (inT j.1, j.2)
    let B_LT (x : T × Fin 2 → ℂ) (e : L) (p : Fin 2) : ℂ :=
      ∑ j : T × Fin 2, Wmat (inL e, p) (inT j.1, j.2) * x j
    let projT : (M2 × Fin 2 → ℂ) →ₗ[ℂ] (T × Fin 2 → ℂ) :=
      { toFun := fun x j => x (inT j.1, j.2)
        map_add' := fun _ _ => rfl
        map_smul' := fun _ _ => rfl }
    have hschur_pre : ∀ x ∈ U,
        (Λ - (242 / 25 : ℝ) * w0) * (∑ j : T × Fin 2, Complex.normSq (projT x j)) +
          ∑ e : L, (Λ - qNormSq k (modeOf g e.val)) *
            (∑ p : Fin 2, Complex.normSq (x (inL e, p))) ≤
        (∑ i : T × Fin 2, ∑ j : T × Fin 2,
            (star (projT x i) * ΔTT i j * projT x j).re) +
          2 * ∑ e : L, ∑ p : Fin 2,
            (star (x (inL e, p)) * B_LT (projT x) e p).re := by
      intro x hxU
      have hqx := hU_nn x hxU
      rw [hquad_H x, hquad_W x] at hqx
      have hnorm_split : ∑ i : M2 × Fin 2, Complex.normSq (x i) =
          (∑ e : L, ∑ p : Fin 2, Complex.normSq (x (inL e, p))) +
          ∑ j : T × Fin 2, Complex.normSq (projT x j) := by
        calc ∑ i : M2 × Fin 2, Complex.normSq (x i)
            = ∑ e : M2, ∑ p : Fin 2, Complex.normSq (x (e, p)) := Fintype.sum_prod_type _
          _ = (∑ e : L, ∑ p : Fin 2, Complex.normSq (x (inL e, p))) +
              ∑ e : T, ∑ p : Fin 2, Complex.normSq (x (inT e, p)) := hsum_M2 _
          _ = (∑ e : L, ∑ p : Fin 2, Complex.normSq (x (inL e, p))) +
              ∑ j : T × Fin 2, Complex.normSq (projT x j) := by
            congr 1
            exact (Fintype.sum_prod_type (fun j : T × Fin 2 => Complex.normSq (projT x j))).symm
      have hW_split : ∑ i : M2 × Fin 2, ∑ j : M2 × Fin 2, (star (x i) * Wmat i j * x j).re =
          (∑ e1 : L, ∑ p1 : Fin 2, ∑ e2 : L, ∑ p2 : Fin 2,
            (star (x (inL e1, p1)) * Wmat (inL e1, p1) (inL e2, p2) * x (inL e2, p2)).re) +
          2 * (∑ e1 : L, ∑ p1 : Fin 2, (star (x (inL e1, p1)) * B_LT (projT x) e1 p1).re) +
          (∑ i : T × Fin 2, ∑ j : T × Fin 2,
            (star (projT x i) * Wmat (inT i.1, i.2) (inT j.1, j.2) * projT x j).re) := by
        have h1 : ∀ i : M2 × Fin 2, ∑ j : M2 × Fin 2, (star (x i) * Wmat i j * x j).re =
            (∑ e2 : L, ∑ p2 : Fin 2, (star (x i) * Wmat i (inL e2, p2) * x (inL e2, p2)).re) +
            (∑ j : T × Fin 2, (star (x i) * Wmat i (inT j.1, j.2) * projT x j).re) := by
          intro i
          rw [Fintype.sum_prod_type,
            hsum_M2 (fun e2 => ∑ p2 : Fin 2, (star (x i) * Wmat i (e2, p2) * x (e2, p2)).re),
            Fintype.sum_prod_type]; rfl
        simp_rw [h1]
        rw [Fintype.sum_prod_type,
          hsum_M2 (fun e1 => ∑ p1 : Fin 2,
            ((∑ e2 : L, ∑ p2 : Fin 2, (star (x (e1, p1)) * Wmat (e1, p1) (inL e2, p2) * x (inL e2, p2)).re) +
             ∑ j : T × Fin 2, (star (x (e1, p1)) * Wmat (e1, p1) (inT j.1, j.2) * projT x j).re))]
        simp only [Finset.sum_add_distrib]
        have hTL_eq : ∑ e1 : T, ∑ p1 : Fin 2, ∑ e2 : L, ∑ p2 : Fin 2,
            (star (x (inT e1, p1)) * Wmat (inT e1, p1) (inL e2, p2) * x (inL e2, p2)).re =
            ∑ e2 : L, ∑ p2 : Fin 2, ∑ j : T × Fin 2,
              (star (x (inL e2, p2)) * Wmat (inL e2, p2) (inT j.1, j.2) * projT x j).re := by
          trans (∑ j : T × Fin 2, ∑ e2 : L, ∑ p2 : Fin 2,
            (star (x (inL e2, p2)) * Wmat (inL e2, p2) (inT j.1, j.2) * projT x j).re)
          · rw [Fintype.sum_prod_type]
            refine Finset.sum_congr rfl fun e1 _ => Finset.sum_congr rfl fun p1 _ =>
              Finset.sum_congr rfl fun e2 _ => Finset.sum_congr rfl fun p2 _ => ?_
            have hconj : star (star (x (inT e1, p1)) * Wmat (inT e1, p1) (inL e2, p2) * x (inL e2, p2)) =
                star (x (inL e2, p2)) * Wmat (inL e2, p2) (inT e1, p1) * projT x (e1, p1) := by
              simp only [star_mul', star_star, hW_herm, projT, LinearMap.coe_mk, AddHom.coe_mk]
              ring
            rw [← Complex.conj_re]
            exact congr_arg Complex.re hconj
          · rw [Finset.sum_comm]
            exact Finset.sum_congr rfl fun e2 _ => Finset.sum_comm
        have hLT_eq : ∑ e1 : L, ∑ p1 : Fin 2, ∑ j : T × Fin 2,
            (star (x (inL e1, p1)) * Wmat (inL e1, p1) (inT j.1, j.2) * projT x j).re =
            ∑ e1 : L, ∑ p1 : Fin 2, (star (x (inL e1, p1)) * B_LT (projT x) e1 p1).re := by
          refine Finset.sum_congr rfl fun e1 _ => Finset.sum_congr rfl fun p1 _ => ?_
          simp only [B_LT, Finset.mul_sum, Complex.re_sum]
          refine Finset.sum_congr rfl fun j _ => by congr 1; ring
        have hTT_eq : ∑ e1 : T, ∑ p1 : Fin 2, ∑ j : T × Fin 2,
            (star (x (inT e1, p1)) * Wmat (inT e1, p1) (inT j.1, j.2) * projT x j).re =
            ∑ i : T × Fin 2, ∑ j : T × Fin 2,
              (star (projT x i) * Wmat (inT i.1, i.2) (inT j.1, j.2) * projT x j).re :=
          (Fintype.sum_prod_type (fun i : T × Fin 2 =>
            ∑ j : T × Fin 2, (star (projT x i) * Wmat (inT i.1, i.2) (inT j.1, j.2) * projT x j).re)).symm
        rw [hTL_eq, hLT_eq, hTT_eq]
        ring
      have hLL_le : ∑ e1 : L, ∑ p1 : Fin 2, ∑ e2 : L, ∑ p2 : Fin 2,
          (star (x (inL e1, p1)) * Wmat (inL e1, p1) (inL e2, p2) * x (inL e2, p2)).re ≤
          ∑ e : L, qNormSq k (modeOf g e.val) * ∑ p : Fin 2, Complex.normSq (x (inL e, p)) := by
        let xL : M2 × Fin 2 → ℂ := fun i =>
          if h : i.1.val ∈ L then x i else 0
        have hxL_W : ∑ e1 : L, ∑ p1 : Fin 2, ∑ e2 : L, ∑ p2 : Fin 2,
            (star (x (inL e1, p1)) * Wmat (inL e1, p1) (inL e2, p2) * x (inL e2, p2)).re =
            ∫ x' in unitCell, w x' * normSquared (blochCurl k (Φ xL) x') := by
          rw [hquad_W xL, Fintype.sum_prod_type,
            hsum_M2 (fun e1 => ∑ p1 : Fin 2, ∑ j : M2 × Fin 2,
              (star (xL (e1, p1)) * Wmat (e1, p1) j * xL j).re)]
          have hT_zero : ∀ e1 : T, ∑ p1 : Fin 2, ∑ j : M2 × Fin 2,
              (star (xL (inT e1, p1)) * Wmat (inT e1, p1) j * xL j).re = 0 := by
            intro e1
            have hnot : e1.val ∉ L := Finset.disjoint_right.mp hdisjLT e1.property
            simp [xL, inT, hnot]
          rw [Finset.sum_eq_zero (fun e1 _ => hT_zero e1), add_zero]
          refine Finset.sum_congr rfl fun e1 _ => Finset.sum_congr rfl fun p1 _ => ?_
          rw [Fintype.sum_prod_type,
            hsum_M2 (fun e2 => ∑ p2 : Fin 2,
              (star (xL (inL e1, p1)) * Wmat (inL e1, p1) (e2, p2) * xL (e2, p2)).re)]
          have hT_zero2 : ∀ e2 : T, ∑ p2 : Fin 2,
              (star (xL (inL e1, p1)) * Wmat (inL e1, p1) (inT e2, p2) * xL (inT e2, p2)).re = 0 := by
            intro e2
            have hnot : e2.val ∉ L := Finset.disjoint_right.mp hdisjLT e2.property
            simp [xL, inT, hnot]
          rw [Finset.sum_eq_zero (fun e2 _ => hT_zero2 e2), add_zero]
          refine Finset.sum_congr rfl fun e2 _ => Finset.sum_congr rfl fun p2 _ => ?_
          simp [xL, inL, e1.property, e2.property]
        rw [hxL_W]
        have hint_w := integrable_weighted_blochCurl hε k (Φ xL)
        have hint_1 := integrable_weighted_blochCurl permittivity_one k (Φ xL)
        simp only [inv_one, one_mul] at hint_1
        have hle_int : ∫ x' in unitCell, w x' * normSquared (blochCurl k (Φ xL) x') ≤
            ∫ x' in unitCell, normSquared (blochCurl k (Φ xL) x') := by
          refine integral_mono_ae hint_w hint_1 ?_
          filter_upwards [hw_bdd] with x' ⟨_, hle1⟩
          calc w x' * normSquared (blochCurl k (Φ xL) x')
              ≤ 1 * normSquared (blochCurl k (Φ xL) x') :=
                mul_le_mul_of_nonneg_right hle1 (normSquared_nonneg _)
            _ = normSquared (blochCurl k (Φ xL) x') := one_mul _
        rw [integral_normSquared_blochCurl (hΦ_trans xL)] at hle_int
        have hsupp_L : (Φ xL).support ⊆ L.image (modeOf g) := by
          intro m hm
          have hm_mem : m ∈ M2.image (modeOf g) := by
            by_contra hnot
            exact Finsupp.mem_support_iff.mp hm (hΦ_apply_out xL m hnot)
          rcases Finset.mem_image.mp hm_mem with ⟨e, he, rfl⟩
          by_cases hL : e ∈ L
          · exact Finset.mem_image_of_mem (modeOf g) hL
          · exfalso
            apply Finsupp.mem_support_iff.mp hm
            rw [hΦ_apply xL ⟨e, he⟩]
            simp [xL, hL]
        have hsum_L : (Φ xL).sum (fun m a => qNormSq k m * normSquared a) =
            ∑ e : L, qNormSq k (modeOf g e.val) * ∑ p : Fin 2, Complex.normSq (x (inL e, p)) := by
          rw [Finsupp.sum_of_support_subset (Φ xL) hsupp_L (fun m a => qNormSq k m * normSquared a)
            (fun _ _ => by simp [normSquared])]
          have hinjL : Set.InjOn (modeOf g) (L : Set (ℕ × ℕ × ℕ)) :=
            fun e1 h1 e2 h2 heq => modeOf_inj g (hL_even e1 h1) (hL_even e2 h2) heq
          rw [Finset.sum_image hinjL, ← Finset.sum_coe_sort]
          refine Finset.sum_congr rfl fun e _ => ?_
          congr 1
          rw [hΦ_apply xL (inL e), normSquared_eq_innerC]
          have hxLe : ∀ p : Fin 2, xL (inL e, p) = x (inL e, p) := fun p => by simp [xL, inL, e.property]
          simp_rw [hxLe]
          have hinner : innerC (∑ p : Fin 2, x (inL e, p) • eBasis e.val p)
              (∑ r : Fin 2, x (inL e, r) • eBasis e.val r) =
              ∑ p : Fin 2, star (x (inL e, p)) * x (inL e, p) := by
            simp only [innerC, Finset.sum_apply, Pi.smul_apply, smul_eq_mul, star_sum, star_mul',
              Finset.sum_mul, Finset.mul_sum]
            have hswap : ∀ i : Fin 3,
                ∑ r : Fin 2, ∑ p : Fin 2,
                  (star (x (inL e, p)) * star (eBasis e.val p i)) * (x (inL e, r) * eBasis e.val r i) =
                ∑ p : Fin 2, ∑ r : Fin 2,
                  (star (x (inL e, p)) * star (eBasis e.val p i)) * (x (inL e, r) * eBasis e.val r i) :=
              fun _ => Finset.sum_comm
            simp_rw [hswap]
            calc ∑ i : Fin 3, ∑ p : Fin 2, ∑ r : Fin 2,
                    (star (x (inL e, p)) * star (eBasis e.val p i)) * (x (inL e, r) * eBasis e.val r i)
                = ∑ p : Fin 2, ∑ r : Fin 2, (star (x (inL e, p)) * x (inL e, r)) *
                    innerC (eBasis e.val p) (eBasis e.val r) := by
                  rw [Finset.sum_comm]
                  refine Finset.sum_congr rfl fun p _ => ?_
                  rw [Finset.sum_comm]
                  refine Finset.sum_congr rfl fun r _ => ?_
                  simp only [innerC, Finset.mul_sum]
                  exact Finset.sum_congr rfl fun i _ => by ring
              _ = ∑ p : Fin 2, ∑ r : Fin 2, (star (x (inL e, p)) * x (inL e, r)) * (if p = r then (1 : ℂ) else 0) := by
                  refine Finset.sum_congr rfl fun p _ => Finset.sum_congr rfl fun r _ => ?_
                  rw [innerC_transBasis (qVec_k2_ne_zero g _)]
              _ = ∑ p : Fin 2, star (x (inL e, p)) * x (inL e, p) := by simp
          rw [hinner, Complex.re_sum]
          refine Finset.sum_congr rfl fun p _ => by simp [Complex.normSq_apply, Complex.mul_re]
        rw [← hsum_L]
        exact hle_int
      have hTT_split : ∑ i : T × Fin 2, ∑ j : T × Fin 2,
          (star (projT x i) * Wmat (inT i.1, i.2) (inT j.1, j.2) * projT x j).re =
          (242 / 25 : ℝ) * w0 * (∑ j : T × Fin 2, Complex.normSq (projT x j)) +
          ∑ i : T × Fin 2, ∑ j : T × Fin 2,
            (star (projT x i) * ΔTT i j * projT x j).re := by
        have hterm : ∀ i j : T × Fin 2,
            (star (projT x i) * Wmat (inT i.1, i.2) (inT j.1, j.2) * projT x j).re =
            (if i = j then (242 / 25 : ℝ) * w0 * Complex.normSq (projT x i) else 0) +
            (star (projT x i) * ΔTT i j * projT x j).re := by
          intro i j
          by_cases he : i.1 = j.1
          · have hΔ0 : ΔTT i j = 0 := by simp [ΔTT, he]
            rw [hΔ0, mul_zero, zero_mul, Complex.zero_re, add_zero]
            simp only [Wmat, inT, he, sub_self, fourierCoeff_zero]
            have hu_same : innerC (uBasis j.1.val i.2) (uBasis j.1.val j.2) =
                if i.2 = j.2 then (qNormSq k (modeOf g j.1.val) : ℂ) else 0 := by
              simp only [uBasis, eBasis, wavevector_eq_ofRealVec]
              exact innerC_curlBasis_same (qVec_k2_ne_zero g _) i.2 j.2
            rw [hu_same]
            by_cases hp : i.2 = j.2
            · have hij : i = j := Prod.ext he hp
              subst hij
              simp only [↓reduceIte]
              have hq242 : qNormSq k (modeOf g i.1.val) = 242 / 25 := by
                rw [qNormSq_k2_modeOf g (hT_even i.1.val i.1.property)]
                exact hT_norm i.1.val i.1.property
              rw [hq242]
              have hmul : star (projT x i) * ((w0 : ℂ) * ((242 / 25 : ℝ) : ℂ)) * projT x i =
                  (((242 / 25 : ℝ) * w0 : ℝ) : ℂ) * (star (projT x i) * projT x i) := by
                push_cast; ring
              rw [hmul, Complex.re_ofReal_mul]
              congr 1; simp [Complex.normSq_apply, Complex.mul_re]
            · have hij : i ≠ j := fun h => hp (congr_arg Prod.snd h)
              simp [hp, hij]
          · have hij : i ≠ j := fun h => he (congr_arg Prod.fst h)
            simp [ΔTT, he, hij]
        simp only [hterm, Finset.sum_add_distrib, Finset.sum_ite_eq, Finset.mem_univ, ↓reduceIte,
          ← Finset.mul_sum]
      rw [hW_split, hnorm_split, hTT_split] at hqx
      have hL_diff : Λ * (∑ e : L, ∑ p : Fin 2, Complex.normSq (x (inL e, p))) -
          (∑ e : L, qNormSq k (modeOf g e.val) * ∑ p : Fin 2, Complex.normSq (x (inL e, p))) =
          ∑ e : L, (Λ - qNormSq k (modeOf g e.val)) * ∑ p : Fin 2, Complex.normSq (x (inL e, p)) := by
        rw [Finset.mul_sum, ← Finset.sum_sub_distrib]
        refine Finset.sum_congr rfl fun e _ => by ring
      linarith
    let projU : U →ₗ[ℂ] (T × Fin 2 → ℂ) := projT.comp U.subtype
    have hprojU_inj : Function.Injective projU := by
      rw [injective_iff_map_eq_zero]
      rintro ⟨x, hxU⟩ h0
      have hT0 : projT x = 0 := h0
      have hpre := hschur_pre x hxU
      have hB0 : ∀ e p, B_LT 0 e p = 0 := fun e p => by simp [B_LT]
      simp only [hT0, Pi.zero_apply, map_zero, zero_mul, star_zero, Complex.zero_re,
        Finset.sum_const_zero, mul_zero, zero_add] at hpre
      have hL0 : ∀ e : L, ∀ p : Fin 2, x (inL e, p) = 0 := by
        intro e p
        have hdn : 0 < Λ - qNormSq k (modeOf g e.val) := by
          rw [qNormSq_k2_modeOf g (hL_even e.val e.property)]
          linarith [hL_norm e.val e.property]
        have hterm_nn : ∀ e' : L,
            0 ≤ (Λ - qNormSq k (modeOf g e'.val)) * ∑ r : Fin 2, Complex.normSq (x (inL e', r)) := by
          intro e'
          have hd' : 0 < Λ - qNormSq k (modeOf g e'.val) := by
            rw [qNormSq_k2_modeOf g (hL_even e'.val e'.property)]
            linarith [hL_norm e'.val e'.property]
          exact mul_nonneg hd'.le (Finset.sum_nonneg fun _ _ => Complex.normSq_nonneg _)
        have hpre' : ∑ e' : L, (Λ - qNormSq k (modeOf g e'.val)) * ∑ r : Fin 2, Complex.normSq (x (inL e', r)) ≤ 0 := by
          simpa [hB0] using hpre
        have hle : (Λ - qNormSq k (modeOf g e.val)) * ∑ r : Fin 2, Complex.normSq (x (inL e, r)) ≤ 0 :=
          le_trans (Finset.single_le_sum (fun e' _ => hterm_nn e') (Finset.mem_univ e)) hpre'
        have hsum_le : ∑ r : Fin 2, Complex.normSq (x (inL e, r)) ≤ 0 := by nlinarith
        have hp_le : Complex.normSq (x (inL e, p)) ≤ 0 :=
          le_trans (Finset.single_le_sum (f := fun r : Fin 2 => Complex.normSq (x (inL e, r)))
            (fun _ _ => Complex.normSq_nonneg _) (Finset.mem_univ p)) hsum_le
        exact Complex.normSq_eq_zero.mp (le_antisymm hp_le (Complex.normSq_nonneg _))
      apply Subtype.ext
      ext ⟨e, p⟩
      rcases Finset.mem_union.mp e.property with hL | hT
      · exact hL0 ⟨e.val, hL⟩ p
      · exact congr_fun hT0 (⟨e.val, hT⟩, p)
    let UT : Submodule ℂ (T × Fin 2 → ℂ) := LinearMap.range projU
    have hUT_rank : Module.finrank ℂ UT = 6 := by
      rw [LinearMap.finrank_range_of_inj hprojU_inj, hU_rank]
    have hUT_ineq : ∀ y ∈ UT,
        (Λ - (242 / 25 : ℝ) * w0) * (∑ j : T × Fin 2, Complex.normSq (y j)) ≤
        (∑ i : T × Fin 2, ∑ j : T × Fin 2,
            (star (y i) * ΔTT i j * y j).re) +
        ∑ e : L, (∑ p : Fin 2, Complex.normSq (B_LT y e p)) /
          (19 / 2 - normSqR (v2R + fun i => (decodeD3 e.val i : ℝ))) := by
      rintro y ⟨⟨x, hxU⟩, rfl⟩
      have hpre := hschur_pre x hxU
      have hsq_sum : 2 * (∑ e : L, ∑ p : Fin 2, (star (x (inL e, p)) * B_LT (projT x) e p).re) -
          (∑ e : L, (Λ - qNormSq k (modeOf g e.val)) * ∑ p : Fin 2, Complex.normSq (x (inL e, p))) ≤
          ∑ e : L, (∑ p : Fin 2, Complex.normSq (B_LT (projT x) e p)) /
            (19 / 2 - normSqR (v2R + fun i => (decodeD3 e.val i : ℝ))) := by
        rw [Finset.mul_sum, ← Finset.sum_sub_distrib]
        refine Finset.sum_le_sum fun e _ => ?_
        have hqe : qNormSq k (modeOf g e.val) = normSqR (v2R + fun i => (decodeD3 e.val i : ℝ)) :=
          qNormSq_k2_modeOf g (hL_even e.val e.property)
        have hd0 : 0 < 19 / 2 - normSqR (v2R + fun i => (decodeD3 e.val i : ℝ)) := by
          linarith [hL_norm e.val e.property]
        have hd : 0 < Λ - qNormSq k (modeOf g e.val) := by rw [hqe]; linarith
        have hcs := complete_square_fin2 hd (fun p => x (inL e, p)) (fun p => B_LT (projT x) e p)
        rw [Complex.re_sum] at hcs
        have hmono : (∑ p : Fin 2, Complex.normSq (B_LT (projT x) e p)) / (Λ - qNormSq k (modeOf g e.val)) ≤
            (∑ p : Fin 2, Complex.normSq (B_LT (projT x) e p)) /
              (19 / 2 - normSqR (v2R + fun i => (decodeD3 e.val i : ℝ))) :=
          div_le_div_of_nonneg_left (Finset.sum_nonneg fun _ _ => Complex.normSq_nonneg _) hd0
            (by rw [hqe]; linarith)
        linarith
      dsimp only [projU, LinearMap.comp_apply, Submodule.coe_subtype]
      linarith
    obtain ⟨v, hv_mem, hv_orth⟩ := exists_orthonormal_fin6 UT hUT_rank
    have hv_norm1 : ∀ r : Fin 6, ∑ j : T × Fin 2, Complex.normSq (v r j) = 1 := by
      intro r
      have h1 := hv_orth r r
      simp only [↓reduceIte] at h1
      have hns : ∀ z : ℂ, Complex.normSq z = (star z * z).re := fun z => by
        simp [Complex.normSq_apply, Complex.mul_re]
      simp_rw [hns]
      rw [← Complex.re_sum, h1, Complex.one_re]
    have hsum6 : 6 * (Λ - (242 / 25 : ℝ) * w0) ≤
        (∑ r : Fin 6, (∑ i : T × Fin 2, ∑ j : T × Fin 2,
          star (v r i) * ΔTT i j * v r j).re) +
        ∑ e : L, (∑ p : Fin 2, ∑ r : Fin 6, Complex.normSq (B_LT (v r) e p)) /
          (19 / 2 - normSqR (v2R + fun i => (decodeD3 e.val i : ℝ))) := by
      have hle := Finset.sum_le_sum fun r (_ : r ∈ Finset.univ) => hUT_ineq (v r) (hv_mem r)
      simp_rw [hv_norm1, mul_one, Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul,
        Nat.cast_ofNat] at hle
      rw [Finset.sum_add_distrib] at hle
      have hre_eq : ∀ r : Fin 6,
          ∑ i : T × Fin 2, ∑ j : T × Fin 2, (star (v r i) * ΔTT i j * v r j).re =
          (∑ i : T × Fin 2, ∑ j : T × Fin 2, star (v r i) * ΔTT i j * v r j).re := by
        intro r; rw [Complex.re_sum]
        exact Finset.sum_congr rfl fun i _ => (Complex.re_sum _ _).symm
      simp_rw [hre_eq] at hle
      have htail_eq : ∑ r : Fin 6, ∑ e : L,
          (∑ p : Fin 2, Complex.normSq (B_LT (v r) e p)) /
            (19 / 2 - normSqR (v2R + fun i => (decodeD3 e.val i : ℝ))) =
          ∑ e : L, (∑ p : Fin 2, ∑ r : Fin 6, Complex.normSq (B_LT (v r) e p)) /
            (19 / 2 - normSqR (v2R + fun i => (decodeD3 e.val i : ℝ))) := by
        rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun e _ => ?_
        rw [← Finset.sum_div, Finset.sum_comm]
      rw [htail_eq] at hle
      exact hle
    have hcard18 : Fintype.card (T × Fin 2) = 18 := by
      rw [Fintype.card_prod, Fintype.card_coe, Fintype.card_fin, hT_card]
    have hterm1 : ∑ r : Fin 6, (∑ i : T × Fin 2, ∑ j : T × Fin 2,
        star (v r i) * ΔTT i j * v r j).re ≤
        2 * Real.sqrt (∑ m ∈ T, ∑ n ∈ T,
          (if m ≠ n then
            (normSqR (v2R + fun i => (decodeD3 m i : ℝ)) * normSqR (v2R + fun i => (decodeD3 n i : ℝ)) +
             dotR (v2R + fun i => (decodeD3 m i : ℝ)) (v2R + fun i => (decodeD3 n i : ℝ)) ^ 2)
          else 0) * hatSq w (ohActZ g (decodeD3 m - decodeD3 n))) := by
      have hhs := le_trans (le_abs_self _)
        (zero_diag_proj_hs_bound hcard18 ΔTT (fun i => by simp [ΔTT]) v hv_orth)
      have hnorm_eq : ∑ i : T × Fin 2, ∑ j : T × Fin 2, Complex.normSq (ΔTT i j) =
          ∑ m ∈ T, ∑ n ∈ T,
            (if m ≠ n then
              (normSqR (v2R + fun i => (decodeD3 m i : ℝ)) * normSqR (v2R + fun i => (decodeD3 n i : ℝ)) +
               dotR (v2R + fun i => (decodeD3 m i : ℝ)) (v2R + fun i => (decodeD3 n i : ℝ)) ^ 2)
            else 0) * hatSq w (ohActZ g (decodeD3 m - decodeD3 n)) := by
        rw [Fintype.sum_prod_type]
        simp_rw [Fintype.sum_prod_type]
        calc ∑ m : T, ∑ α : Fin 2, ∑ n : T, ∑ β : Fin 2,
                Complex.normSq (ΔTT (m, α) (n, β))
            = ∑ m : T, ∑ n : T, ∑ α : Fin 2, ∑ β : Fin 2,
                Complex.normSq (ΔTT (m, α) (n, β)) :=
              Finset.sum_congr rfl fun m _ => Finset.sum_comm
          _ = ∑ m ∈ T, ∑ n ∈ T,
                (if m ≠ n then
                  (normSqR (v2R + fun i => (decodeD3 m i : ℝ)) * normSqR (v2R + fun i => (decodeD3 n i : ℝ)) +
                   dotR (v2R + fun i => (decodeD3 m i : ℝ)) (v2R + fun i => (decodeD3 n i : ℝ)) ^ 2)
                else 0) * hatSq w (ohActZ g (decodeD3 m - decodeD3 n)) := by
              rw [← Finset.sum_coe_sort T (fun m => ∑ n ∈ T,
                (if m ≠ n then
                  (normSqR (v2R + fun i => (decodeD3 m i : ℝ)) * normSqR (v2R + fun i => (decodeD3 n i : ℝ)) +
                   dotR (v2R + fun i => (decodeD3 m i : ℝ)) (v2R + fun i => (decodeD3 n i : ℝ)) ^ 2)
                else 0) * hatSq w (ohActZ g (decodeD3 m - decodeD3 n)))]
              refine Finset.sum_congr rfl fun m _ => ?_
              rw [← Finset.sum_coe_sort T (fun n =>
                (if m.val ≠ n then
                  (normSqR (v2R + fun i => (decodeD3 m.val i : ℝ)) * normSqR (v2R + fun i => (decodeD3 n i : ℝ)) +
                   dotR (v2R + fun i => (decodeD3 m.val i : ℝ)) (v2R + fun i => (decodeD3 n i : ℝ)) ^ 2)
                else 0) * hatSq w (ohActZ g (decodeD3 m.val - decodeD3 n)))]
              refine Finset.sum_congr rfl fun n _ => ?_
              by_cases hmn : m = n
              · subst hmn; simp [ΔTT]
              · have hval_ne : m.val ≠ n.val := fun h => hmn (Subtype.ext h)
                simp only [ΔTT, hmn, hval_ne, ne_eq, not_false_eq_true, ↓reduceIte, Wmat, inT,
                  map_mul, ← Finset.mul_sum]
                have hcurl : ∑ α : Fin 2, ∑ β : Fin 2,
                    Complex.normSq (innerC (uBasis m.val α) (uBasis n.val β)) =
                    normSqR (v2R + fun i => (decodeD3 m.val i : ℝ)) * normSqR (v2R + fun i => (decodeD3 n.val i : ℝ)) +
                    dotR (v2R + fun i => (decodeD3 m.val i : ℝ)) (v2R + fun i => (decodeD3 n.val i : ℝ)) ^ 2 := by
                  simp only [uBasis, eBasis, wavevector_eq_ofRealVec]
                  rw [curl_pol_trace_identity (qVec_k2_ne_zero g _) (qVec_k2_ne_zero g _)]
                  have hm_sq : normSqR (qVec k (modeOf g m.val)) = normSqR (v2R + fun i => (decodeD3 m.val i : ℝ)) :=
                    qNormSq_k2_modeOf g (hT_even m.val m.property)
                  have hn_sq : normSqR (qVec k (modeOf g n.val)) = normSqR (v2R + fun i => (decodeD3 n.val i : ℝ)) :=
                    qNormSq_k2_modeOf g (hT_even n.val n.property)
                  rw [hm_sq, hn_sq, dotR_qVec_k2_modeOf g (hT_even m.val m.property) (hT_even n.val n.property)]
                rw [hcurl, modeOf_sub g (hT_even m.val m.property) (hT_even n.val n.property), hatSq, mul_comm]
      rwa [hnorm_eq] at hhs
    have hterm2 : ∑ e : L, (∑ p : Fin 2, ∑ r : Fin 6, Complex.normSq (B_LT (v r) e p)) /
        (19 / 2 - normSqR (v2R + fun i => (decodeD3 e.val i : ℝ))) ≤
        ∑ m ∈ T, ∑ n ∈ L,
          ((normSqR (v2R + fun i => (decodeD3 m i : ℝ)) * normSqR (v2R + fun i => (decodeD3 n i : ℝ)) +
            dotR (v2R + fun i => (decodeD3 m i : ℝ)) (v2R + fun i => (decodeD3 n i : ℝ)) ^ 2) /
           (19 / 2 - normSqR (v2R + fun i => (decodeD3 n i : ℝ)))) *
          hatSq w (ohActZ g (decodeD3 m - decodeD3 n)) := by
      have hstep : ∀ e : L,
          ∑ p : Fin 2, ∑ r : Fin 6, Complex.normSq (B_LT (v r) e p) ≤
          ∑ m ∈ T,
            (normSqR (v2R + fun i => (decodeD3 m i : ℝ)) * normSqR (v2R + fun i => (decodeD3 e.val i : ℝ)) +
             dotR (v2R + fun i => (decodeD3 m i : ℝ)) (v2R + fun i => (decodeD3 e.val i : ℝ)) ^ 2) *
            hatSq w (ohActZ g (decodeD3 m - decodeD3 e.val)) := by
        intro e
        have hp_le : ∀ p : Fin 2, ∑ r : Fin 6, Complex.normSq (B_LT (v r) e p) ≤
            ∑ j : T × Fin 2, Complex.normSq (Wmat (inL e, p) (inT j.1, j.2)) := by
          intro p
          have hconj : ∀ r : Fin 6,
              Complex.normSq (B_LT (v r) e p) =
              Complex.normSq (∑ j : T × Fin 2, star (v r j) * star (Wmat (inL e, p) (inT j.1, j.2))) := by
            intro r
            rw [← Complex.normSq_conj]
            congr 1
            simp only [B_LT, map_sum, map_mul, Complex.star_def]
            refine Finset.sum_congr rfl fun j _ => mul_comm _ _
          simp_rw [hconj]
          have hb := orthonormal_bessel v hv_orth (fun j => star (Wmat (inL e, p) (inT j.1, j.2)))
          simpa [Complex.normSq_conj] using hb
        calc ∑ p : Fin 2, ∑ r : Fin 6, Complex.normSq (B_LT (v r) e p)
            ≤ ∑ p : Fin 2, ∑ j : T × Fin 2, Complex.normSq (Wmat (inL e, p) (inT j.1, j.2)) :=
              Finset.sum_le_sum fun p _ => hp_le p
          _ = ∑ m : T, ∑ p : Fin 2, ∑ α : Fin 2,
                Complex.normSq (Wmat (inL e, p) (inT m, α)) := by
              simp_rw [Fintype.sum_prod_type]
              rw [Finset.sum_comm]
          _ = ∑ m ∈ T,
                (normSqR (v2R + fun i => (decodeD3 m i : ℝ)) * normSqR (v2R + fun i => (decodeD3 e.val i : ℝ)) +
                 dotR (v2R + fun i => (decodeD3 m i : ℝ)) (v2R + fun i => (decodeD3 e.val i : ℝ)) ^ 2) *
                hatSq w (ohActZ g (decodeD3 m - decodeD3 e.val)) := by
              rw [← Finset.sum_coe_sort T (fun m =>
                (normSqR (v2R + fun i => (decodeD3 m i : ℝ)) * normSqR (v2R + fun i => (decodeD3 e.val i : ℝ)) +
                 dotR (v2R + fun i => (decodeD3 m i : ℝ)) (v2R + fun i => (decodeD3 e.val i : ℝ)) ^ 2) *
                hatSq w (ohActZ g (decodeD3 m - decodeD3 e.val)))]
              refine Finset.sum_congr rfl fun m _ => ?_
              simp only [Wmat, inL, inT, map_mul, ← Finset.mul_sum]
              have hcurl : ∑ p : Fin 2, ∑ α : Fin 2,
                  Complex.normSq (innerC (uBasis e.val p) (uBasis m.val α)) =
                  normSqR (v2R + fun i => (decodeD3 m.val i : ℝ)) * normSqR (v2R + fun i => (decodeD3 e.val i : ℝ)) +
                  dotR (v2R + fun i => (decodeD3 m.val i : ℝ)) (v2R + fun i => (decodeD3 e.val i : ℝ)) ^ 2 := by
                simp only [uBasis, eBasis, wavevector_eq_ofRealVec]
                rw [curl_pol_trace_identity (qVec_k2_ne_zero g _) (qVec_k2_ne_zero g _)]
                have he_sq : normSqR (qVec k (modeOf g e.val)) = normSqR (v2R + fun i => (decodeD3 e.val i : ℝ)) :=
                  qNormSq_k2_modeOf g (hL_even e.val e.property)
                have hm_sq : normSqR (qVec k (modeOf g m.val)) = normSqR (v2R + fun i => (decodeD3 m.val i : ℝ)) :=
                  qNormSq_k2_modeOf g (hT_even m.val m.property)
                rw [he_sq, hm_sq, dotR_qVec_k2_modeOf g (hL_even e.val e.property) (hT_even m.val m.property)]
                have hdot_sym : dotR (v2R + fun i => (decodeD3 e.val i : ℝ)) (v2R + fun i => (decodeD3 m.val i : ℝ)) =
                    dotR (v2R + fun i => (decodeD3 m.val i : ℝ)) (v2R + fun i => (decodeD3 e.val i : ℝ)) := by
                  simp only [dotR, Fin.sum_univ_three]; ring
                rw [hdot_sym, mul_comm]
              have hhat : Complex.normSq (fourierCoeff w (modeOf g e.val - modeOf g m.val)) =
                  hatSq w (ohActZ g (decodeD3 m.val - decodeD3 e.val)) := by
                rw [← normSq_fourierCoeff_neg, neg_sub,
                  modeOf_sub g (hT_even m.val m.property) (hL_even e.val e.property), hatSq]
              rw [hcurl, hhat, mul_comm]
      calc ∑ e : L, (∑ p : Fin 2, ∑ r : Fin 6, Complex.normSq (B_LT (v r) e p)) /
              (19 / 2 - normSqR (v2R + fun i => (decodeD3 e.val i : ℝ)))
          ≤ ∑ e : L, (∑ m ∈ T,
              (normSqR (v2R + fun i => (decodeD3 m i : ℝ)) * normSqR (v2R + fun i => (decodeD3 e.val i : ℝ)) +
               dotR (v2R + fun i => (decodeD3 m i : ℝ)) (v2R + fun i => (decodeD3 e.val i : ℝ)) ^ 2) *
              hatSq w (ohActZ g (decodeD3 m - decodeD3 e.val))) /
              (19 / 2 - normSqR (v2R + fun i => (decodeD3 e.val i : ℝ))) := by
            refine Finset.sum_le_sum fun e _ => ?_
            have hd0 : 0 < 19 / 2 - normSqR (v2R + fun i => (decodeD3 e.val i : ℝ)) := by
              linarith [hL_norm e.val e.property]
            exact div_le_div_of_nonneg_right (hstep e) hd0.le
        _ = ∑ e ∈ L, ∑ m ∈ T,
              ((normSqR (v2R + fun i => (decodeD3 m i : ℝ)) * normSqR (v2R + fun i => (decodeD3 e i : ℝ)) +
                dotR (v2R + fun i => (decodeD3 m i : ℝ)) (v2R + fun i => (decodeD3 e i : ℝ)) ^ 2) /
               (19 / 2 - normSqR (v2R + fun i => (decodeD3 e i : ℝ)))) *
              hatSq w (ohActZ g (decodeD3 m - decodeD3 e)) := by
            rw [← Finset.sum_coe_sort L (fun e => ∑ m ∈ T,
              ((normSqR (v2R + fun i => (decodeD3 m i : ℝ)) * normSqR (v2R + fun i => (decodeD3 e i : ℝ)) +
                dotR (v2R + fun i => (decodeD3 m i : ℝ)) (v2R + fun i => (decodeD3 e i : ℝ)) ^ 2) /
               (19 / 2 - normSqR (v2R + fun i => (decodeD3 e i : ℝ)))) *
              hatSq w (ohActZ g (decodeD3 m - decodeD3 e)))]
            refine Finset.sum_congr rfl fun e _ => ?_
            rw [Finset.sum_div]
            exact Finset.sum_congr rfl fun m _ => by ring
        _ = _ := Finset.sum_comm
    linarith

/-- Side 1 main bound: `upper ^ 2 ≤ (242/25) * w₀ + (16/3)*(1/18) + (154/6)*(1/324)`. -/
lemma upper_bound_v2 {ε : Coordinates → ℝ}
    (hε : PermittivityWithin ε (9 / 8))
    {lower upper : ℝ} (hlo : 0 < lower) (hlu : lower < upper)
    (hup_ge : (19 / 2 : ℝ) ≤ upper ^ 2)
    (hbands : ∀ k ∈ reciprocalCell, bandFrequency ε 136 k ≤ lower ∧ upper ≤ bandFrequency ε 137 k) :
    upper ^ 2 ≤ (242 / 25 : ℝ) * (∫ x in unitCell, (ε x)⁻¹) +
      (16 / 3 : ℝ) * (1 / 18) + (154 / 6 : ℝ) * (1 / 324) := by
  let w : Coordinates → ℝ := fun x => (ε x)⁻¹
  set w0 : ℝ := ∫ x in unitCell, w x
  set varW : ℝ := ∫ x in unitCell, (w x - w0) ^ 2
  have hw_meas : AEMeasurable w (volume.restrict unitCell) := hε.2.1.inv
  have hw_bdd : ∀ᵐ x ∂volume.restrict unitCell, (8 / 9 : ℝ) ≤ w x ∧ w x ≤ 1 := by
    filter_upwards [hε.2.2] with x ⟨h1, h2⟩
    have hpos : 0 < ε x := by linarith
    refine ⟨?_, inv_le_one_of_one_le₀ h1⟩
    rw [show (8 / 9 : ℝ) = (9 / 8 : ℝ)⁻¹ by norm_num]
    exact inv_anti₀ hpos h2
  have hstats := permittivity_nine_eighths_stats hε
  have hvarW_le : varW ≤ 1 / 324 := hstats.2.2.2.2.2.2
  have hL2_card : L2N.toFinset.card = 62 := by
    rw [List.toFinset_card_of_nodup partB_lists_ok.1, partB_lists_ok.2.1]
  have hT2_card : T2N.toFinset.card = 9 := by
    rw [List.toFinset_card_of_nodup partB_lists_ok.2.2.1, partB_lists_ok.2.2.2.1]
  have hdisjLT : Disjoint L2N.toFinset T2N.toFinset := by
    rw [Finset.disjoint_left]
    intro e he1 he2
    have h1 := List.all_eq_true.mp L2N_T2N_ok.2.2 e (List.mem_toFinset.mp he1)
    simp only [Bool.not_eq_true', List.contains_eq_mem, decide_eq_false_iff_not] at h1
    exact h1 (List.mem_toFinset.mp he2)
  have hL2_even : ∀ e ∈ L2N.toFinset, (e.1 + e.2.1 + e.2.2) % 2 = 0 := by
    intro e he
    have h1 := List.all_eq_true.mp L2N_T2N_ok.1 e (List.mem_toFinset.mp he)
    simp only [Bool.and_eq_true, beq_iff_eq] at h1; exact h1.1
  have hL2_norm : ∀ e ∈ L2N.toFinset, normSqR (v2R + fun i => (decodeD3 e i : ℝ)) ≤ 222 / 25 := by
    intro e he
    have h1 := List.all_eq_true.mp L2N_T2N_ok.1 e (List.mem_toFinset.mp he)
    simp only [Bool.and_eq_true, decide_eq_true_eq] at h1
    have hcast := norm5Sq_cast e
    have hleR : ((norm5Sq e : ℕ) : ℝ) ≤ 222 := by exact_mod_cast h1.2
    linarith
  have hT2_even : ∀ e ∈ T2N.toFinset, (e.1 + e.2.1 + e.2.2) % 2 = 0 := by
    intro e he
    have h1 := List.all_eq_true.mp L2N_T2N_ok.2.1 e (List.mem_toFinset.mp he)
    simp only [Bool.and_eq_true, beq_iff_eq] at h1; exact h1.1
  have hT2_norm : ∀ e ∈ T2N.toFinset, normSqR (v2R + fun i => (decodeD3 e i : ℝ)) = 242 / 25 := by
    intro e he
    have h1 := List.all_eq_true.mp L2N_T2N_ok.2.1 e (List.mem_toFinset.mp he)
    simp only [Bool.and_eq_true, beq_iff_eq] at h1
    have hcast := norm5Sq_cast e; rw [h1.2] at hcast; push_cast at hcast; linarith
  let hsTT (g : OhElem) : ℝ :=
    ∑ m ∈ T2N.toFinset, ∑ n ∈ T2N.toFinset,
      (if m ≠ n then
        (normSqR (v2R + fun i => (decodeD3 m i : ℝ)) * normSqR (v2R + fun i => (decodeD3 n i : ℝ)) +
         dotR (v2R + fun i => (decodeD3 m i : ℝ)) (v2R + fun i => (decodeD3 n i : ℝ)) ^ 2)
      else 0) * hatSq w (ohActZ g (decodeD3 m - decodeD3 n))
  let tailTL (g : OhElem) : ℝ :=
    ∑ m ∈ T2N.toFinset, ∑ n ∈ L2N.toFinset,
      ((normSqR (v2R + fun i => (decodeD3 m i : ℝ)) * normSqR (v2R + fun i => (decodeD3 n i : ℝ)) +
        dotR (v2R + fun i => (decodeD3 m i : ℝ)) (v2R + fun i => (decodeD3 n i : ℝ)) ^ 2) /
       (19 / 2 - normSqR (v2R + fun i => (decodeD3 n i : ℝ)))) *
      hatSq w (ohActZ g (decodeD3 m - decodeD3 n))
  have hper_g : ∀ g : OhElem, 6 * (upper ^ 2 - (242 / 25 : ℝ) * w0) ≤ 2 * Real.sqrt (hsTT g) + tailTL g :=
    fun g => side1_per_g hε hup_ge g (gap_minMax_bounds hε hlo hlu hbands (qVec_k2_ne_zero g)).2
      L2N.toFinset T2N.toFinset hL2_card hT2_card hdisjLT hL2_even hL2_norm hT2_even hT2_norm
  have hsum48 := Finset.sum_le_sum fun g (_ : g ∈ Finset.univ) => hper_g g
  simp only [Finset.sum_const, Finset.card_univ, ohCard, nsmul_eq_mul, Nat.cast_ofNat,
    Finset.sum_add_distrib, ← Finset.mul_sum] at hsum48
  have hhsTT_nn : ∀ g : OhElem, 0 ≤ hsTT g := by
    intro g
    refine Finset.sum_nonneg fun m _ => Finset.sum_nonneg fun n _ => mul_nonneg ?_ (hatSq_nonneg _ _)
    split_ifs
    · exact add_nonneg (mul_nonneg (normSqR_nonneg _) (normSqR_nonneg _)) (sq_nonneg _)
    · exact le_rfl
  have hcs48 := sum_sqrt_le_sqrt_card_mul hhsTT_nn
  rw [ohCard] at hcs48
  have horbTT := orbit_bound_TT hw_meas hw_bdd
  have horbTL := orbit_bound_TL hw_meas hw_bdd
  have hsqrt_TT : ∑ g : OhElem, Real.sqrt (hsTT g) ≤ 48 * 16 * Real.sqrt varW := by
    calc ∑ g : OhElem, Real.sqrt (hsTT g)
        ≤ Real.sqrt (48 : ℝ) * Real.sqrt (∑ g : OhElem, hsTT g) := by simpa using hcs48
      _ ≤ Real.sqrt (48 : ℝ) * Real.sqrt (48 * 256 * varW) :=
          mul_le_mul_of_nonneg_left (Real.sqrt_le_sqrt horbTT) (Real.sqrt_nonneg _)
      _ = 48 * 16 * Real.sqrt varW := by
          rw [show (48 * 256 * varW : ℝ) = (48 : ℝ) * ((16 : ℝ) ^ 2 * varW) by ring,
            Real.sqrt_mul (by norm_num : (0 : ℝ) ≤ 48),
            Real.sqrt_mul (by norm_num : (0 : ℝ) ≤ (16 : ℝ) ^ 2),
            Real.sqrt_sq (by norm_num : (0 : ℝ) ≤ 16)]
          have h48 : Real.sqrt (48 : ℝ) * Real.sqrt (48 : ℝ) = 48 := Real.mul_self_sqrt (by norm_num)
          calc Real.sqrt 48 * (Real.sqrt 48 * (16 * Real.sqrt varW))
              = (Real.sqrt 48 * Real.sqrt 48) * (16 * Real.sqrt varW) := by ring
            _ = 48 * 16 * Real.sqrt varW := by rw [h48]; ring
  have hsqrt_varW : Real.sqrt varW ≤ 1 / 18 := by
    rw [show (1 / 18 : ℝ) = Real.sqrt (1 / 324) by
      rw [show (1 / 324 : ℝ) = (1 / 18) ^ 2 by norm_num, Real.sqrt_sq (by norm_num)]]
    exact Real.sqrt_le_sqrt hvarW_le
  linarith

/-!
## Section 6.3C: Side 2 — Dual Lower Bound on `lower ^ 2` via `O_h`-Orbit Averaging at `v₃`
-/

lemma innerC_ofRealVec_crossProduct_zero (q : Fin 3 → ℝ) (a : Amplitude) :
    innerC (ofRealVec q) (crossProduct (ofRealVec q) a) = 0 := by
  simp only [innerC, ofRealVec, crossProduct, Fin.sum_univ_three, Complex.star_def,
    Complex.conj_ofReal, LinearMap.mk₂_apply, Matrix.cons_val_zero, Matrix.cons_val_one,
    Matrix.cons_val_two, Matrix.head_cons, Matrix.tail_cons]
  ring

lemma transBasis_normSquared_of_orth {q : Fin 3 → ℝ} (hq : q ≠ 0) {a : Amplitude}
    (horth : innerC (ofRealVec q) a = 0) :
    normSquared a = ∑ p : Fin 2, Complex.normSq (innerC (ofRealVec (transBasis q p)) a) := by
  have hcomp := transBasis_completeness hq a
  have hqhat : innerC (ofRealVec (qHat q)) a = 0 := by
    have h1 : innerC (ofRealVec (qHat q)) a =
        ((Real.sqrt (normSqR q))⁻¹ : ℂ) * innerC (ofRealVec q) a := by
      simp only [innerC, ofRealVec, qHat, Pi.smul_apply, smul_eq_mul, Complex.star_def,
        Complex.conj_ofReal, Finset.mul_sum]
      refine Finset.sum_congr rfl fun i _ => by push_cast; ring
    rw [h1, horth, mul_zero]
  rw [hqhat, map_zero, add_zero] at hcomp
  exact hcomp.symm

lemma transBasis_expansion {q : Fin 3 → ℝ} (hq : q ≠ 0) {a : Amplitude}
    (horth : innerC (ofRealVec q) a = 0) :
    a = ∑ p : Fin 2, innerC (ofRealVec (transBasis q p)) a • ofRealVec (transBasis q p) := by
  let r : Amplitude := a - ∑ p : Fin 2, innerC (ofRealVec (transBasis q p)) a • ofRealVec (transBasis q p)
  have hr_orth : innerC (ofRealVec q) r = 0 := by
    have h1 : innerC (ofRealVec q) r =
        innerC (ofRealVec q) a - ∑ p : Fin 2,
          innerC (ofRealVec (transBasis q p)) a * innerC (ofRealVec q) (ofRealVec (transBasis q p)) := by
      simp only [r, innerC, Pi.sub_apply, Finset.sum_apply, Pi.smul_apply, smul_eq_mul,
        mul_sub, Finset.sum_sub_distrib, Finset.mul_sum]
      congr 1
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun p _ => ?_
      exact Finset.sum_congr rfl fun i _ => by ring
    rw [h1, horth, zero_sub, neg_eq_zero]
    refine Finset.sum_eq_zero fun p _ => ?_
    rw [innerC_ofRealVec]
    have h0 : dotR q (transBasis q p) = 0 := by
      fin_cases p
      · exact dotR_q_transE1
      · exact dotR_q_transE2 hq
    rw [h0, Complex.ofReal_zero, mul_zero]
  have hr_e : ∀ p : Fin 2, innerC (ofRealVec (transBasis q p)) r = 0 := by
    intro p
    have h1 : innerC (ofRealVec (transBasis q p)) r =
        innerC (ofRealVec (transBasis q p)) a - ∑ p' : Fin 2,
          innerC (ofRealVec (transBasis q p')) a *
            innerC (ofRealVec (transBasis q p)) (ofRealVec (transBasis q p')) := by
      simp only [r, innerC, Pi.sub_apply, Finset.sum_apply, Pi.smul_apply, smul_eq_mul,
        mul_sub, Finset.sum_sub_distrib, Finset.mul_sum]
      congr 1
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun p' _ => ?_
      exact Finset.sum_congr rfl fun i _ => by ring
    rw [h1]
    have h2 : ∑ p' : Fin 2,
        innerC (ofRealVec (transBasis q p')) a *
          innerC (ofRealVec (transBasis q p)) (ofRealVec (transBasis q p')) =
        innerC (ofRealVec (transBasis q p)) a := by
      simp_rw [innerC_transBasis hq]
      simp
    rw [h2, sub_self]
  have hr_ns : normSquared r = 0 := by
    rw [transBasis_normSquared_of_orth hq hr_orth]
    simp [hr_e]
  exact sub_eq_zero.mp ((normSquared_eq_zero_iff r).mp hr_ns)

lemma integrable_weighted_normSquared_sum {f : Coordinates → ℝ} {a b : ℝ}
    (hmeas : AEMeasurable f (volume.restrict unitCell))
    (hbdd : ∀ᵐ x ∂volume.restrict unitCell, a ≤ f x ∧ f x ≤ b)
    (F : Finset Mode) (u : Mode → Amplitude) :
    Integrable (fun x => f x * normSquared (∑ m ∈ F, planeWave m x • u m)) (volume.restrict unitCell) := by
  have hexp : ∀ x : Coordinates,
      f x * normSquared (∑ m ∈ F, planeWave m x • u m) =
        ∑ m ∈ F, ∑ n ∈ F, (((f x : ℂ) * planeWave (-(m - n)) x) * innerC (u m) (u n)).re := by
    intro x
    have hns : normSquared (∑ m ∈ F, planeWave m x • u m) =
        ∑ m ∈ F, ∑ n ∈ F, (planeWave (-(m - n)) x * innerC (u m) (u n)).re := by
      rw [normSquared_eq_innerC]
      have h1 : innerC (∑ m ∈ F, planeWave m x • u m) (∑ n ∈ F, planeWave n x • u n) =
          ∑ m ∈ F, ∑ n ∈ F, planeWave (-(m - n)) x * innerC (u m) (u n) := by
        simp only [innerC, Finset.sum_apply, Pi.smul_apply, smul_eq_mul, star_sum, star_mul',
          Finset.sum_mul, Finset.mul_sum]
        calc ∑ i : Fin 3, ∑ n ∈ F, ∑ m ∈ F,
                (star (planeWave m x) * star (u m i)) * (planeWave n x * u n i)
            = ∑ i : Fin 3, ∑ m ∈ F, ∑ n ∈ F,
                (star (planeWave m x) * star (u m i)) * (planeWave n x * u n i) :=
              Finset.sum_congr rfl fun i _ => Finset.sum_comm
          _ = ∑ m ∈ F, ∑ n ∈ F, ∑ i : Fin 3,
                (star (planeWave m x) * star (u m i)) * (planeWave n x * u n i) := by
              rw [Finset.sum_comm]
              refine Finset.sum_congr rfl fun m _ => Finset.sum_comm
          _ = ∑ m ∈ F, ∑ n ∈ F, ∑ i : Fin 3,
                planeWave (-(m - n)) x * (star (u m i) * u n i) := by
              refine Finset.sum_congr rfl fun m _ => Finset.sum_congr rfl fun n _ =>
                Finset.sum_congr rfl fun i _ => ?_
              rw [neg_sub, ← star_planeWave_mul_planeWave]; ring
      rw [h1, Complex.re_sum]
      exact Finset.sum_congr rfl fun m _ => Complex.re_sum _ _
    rw [hns, Finset.mul_sum]
    refine Finset.sum_congr rfl fun m _ => ?_
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun n _ => ?_
    have : ((f x : ℂ) * planeWave (-(m - n)) x) * innerC (u m) (u n) =
        (f x : ℂ) * (planeWave (-(m - n)) x * innerC (u m) (u n)) := by ring
    rw [this, Complex.re_ofReal_mul]
  simp_rw [hexp]
  refine integrable_finsetSum F fun m _ => integrable_finsetSum F fun n _ => ?_
  exact Complex.reCLM.integrable_comp
    ((integrable_ofReal_mul_planeWave hmeas hbdd (-(m - n))).mul_const _)

lemma integral_innerC_sum_re (F : Finset Mode) (v w : Mode → Amplitude) :
    ∫ x in unitCell, (innerC (∑ m ∈ F, planeWave m x • v m) (∑ n ∈ F, planeWave n x • w n)).re =
      ∑ m ∈ F, (innerC (v m) (w m)).re := by
  have hexp : ∀ x : Coordinates,
      (innerC (∑ m ∈ F, planeWave m x • v m) (∑ n ∈ F, planeWave n x • w n)).re =
        ∑ m ∈ F, ∑ n ∈ F, (planeWave (-(m - n)) x * innerC (v m) (w n)).re := by
    intro x
    have h1 : innerC (∑ m ∈ F, planeWave m x • v m) (∑ n ∈ F, planeWave n x • w n) =
        ∑ m ∈ F, ∑ n ∈ F, planeWave (-(m - n)) x * innerC (v m) (w n) := by
      simp only [innerC, Finset.sum_apply, Pi.smul_apply, smul_eq_mul, star_sum, star_mul',
        Finset.sum_mul, Finset.mul_sum]
      calc ∑ i : Fin 3, ∑ n ∈ F, ∑ m ∈ F,
              (star (planeWave m x) * star (v m i)) * (planeWave n x * w n i)
          = ∑ i : Fin 3, ∑ m ∈ F, ∑ n ∈ F,
              (star (planeWave m x) * star (v m i)) * (planeWave n x * w n i) :=
            Finset.sum_congr rfl fun i _ => Finset.sum_comm
        _ = ∑ m ∈ F, ∑ n ∈ F, ∑ i : Fin 3,
              (star (planeWave m x) * star (v m i)) * (planeWave n x * w n i) := by
            rw [Finset.sum_comm]
            refine Finset.sum_congr rfl fun m _ => Finset.sum_comm
        _ = ∑ m ∈ F, ∑ n ∈ F, ∑ i : Fin 3,
              planeWave (-(m - n)) x * (star (v m i) * w n i) := by
            refine Finset.sum_congr rfl fun m _ => Finset.sum_congr rfl fun n _ =>
              Finset.sum_congr rfl fun i _ => ?_
            rw [neg_sub, ← star_planeWave_mul_planeWave]; ring
    rw [h1, Complex.re_sum]
    exact Finset.sum_congr rfl fun m _ => Complex.re_sum _ _
  simp_rw [hexp]
  have hint : ∀ m ∈ F, ∀ n ∈ F,
      Integrable (fun x => (planeWave (-(m - n)) x * innerC (v m) (w n)).re)
        (volume.restrict unitCell) := by
    intro m _ n _
    have h1 := (integrable_ofReal_mul_planeWave (f := fun _ => (1 : ℝ)) (a := 1) (b := 1)
      aemeasurable_const (Filter.Eventually.of_forall fun _ => ⟨le_rfl, le_rfl⟩) (-(m - n))).mul_const
      (innerC (v m) (w n))
    simp only [Complex.ofReal_one, one_mul] at h1
    exact Complex.reCLM.integrable_comp h1
  rw [integral_finsetSum F (fun m hm => integrable_finsetSum F (fun n hn => hint m hm n hn))]
  refine Finset.sum_congr rfl fun m hm => ?_
  rw [integral_finsetSum F (fun n hn => hint m hm n hn)]
  have hterm : ∀ n ∈ F,
      ∫ x in unitCell, (planeWave (-(m - n)) x * innerC (v m) (w n)).re =
        if m = n then (innerC (v m) (w m)).re else 0 := by
    intro n _
    have hc : Integrable (fun x => planeWave (-(m - n)) x * innerC (v m) (w n))
        (volume.restrict unitCell) := by
      have h1 := (integrable_ofReal_mul_planeWave (f := fun _ => (1 : ℝ)) (a := 1) (b := 1)
        aemeasurable_const (Filter.Eventually.of_forall fun _ => ⟨le_rfl, le_rfl⟩) (-(m - n))).mul_const
        (innerC (v m) (w n))
      simpa using h1
    have hre := Complex.reCLM.integral_comp_comm hc
    change ∫ x in unitCell, (planeWave (-(m - n)) x * innerC (v m) (w n)).re =
      (∫ x in unitCell, planeWave (-(m - n)) x * innerC (v m) (w n)).re at hre
    rw [hre, integral_mul_const, integral_planeWave]
    by_cases hmn : m = n
    · subst hmn; simp
    · have hne : n - m ≠ 0 := sub_ne_zero.mpr (Ne.symm hmn)
      simp [hmn, hne]
  rw [Finset.sum_congr rfl hterm]
  simp [hm]

/-- Pointwise `ε`-dual energy bound: from `∫ ε⁻¹ |C h|² ≤ Λ' ‖h‖²`, setting
`u_m = |q_m|⁻² (q_m × h_m)` gives `∑ (|q_m|² / Λ') |u_m|² ≤ ∫ ε |∑ e^{2πi m·x} u_m|²`. -/
lemma dual_energy_bound_of_rayleigh {ε : Coordinates → ℝ}
    (hε : PermittivityWithin ε (9 / 8))
    {k : Coordinates} (hnz : ∀ m : Mode, qVec k m ≠ 0)
    {h : FourierField} (ht : h ∈ transverse k)
    {Λ' : ℝ} (hΛ'_pos : 0 < Λ')
    (hray : ∫ x in unitCell, (ε x)⁻¹ * normSquared (blochCurl k h x) ≤
      Λ' * h.sum (fun _ a => normSquared a))
    (F : Finset Mode) (hF : h.support ⊆ F) :
    let u : Mode → Amplitude := fun m => ((qNormSq k m)⁻¹ : ℂ) • crossProduct (wavevector k m) (h m)
    ∑ m ∈ F, (qNormSq k m / Λ') * normSquared (u m) ≤
      ∫ x in unitCell, ε x * normSquared (∑ m ∈ F, planeWave m x • u m) := by
  intro u
  have hq_pos : ∀ m : Mode, 0 < qNormSq k m := fun m => (normSqR_pos_iff _).mpr (hnz m)
  have hu_norm : ∀ m : Mode, qNormSq k m * normSquared (u m) = normSquared (h m) := by
    intro m
    simp only [u, normSquared_smul, Complex.normSq_inv, Complex.normSq_ofReal]
    rw [normSquared_cross_of_transverse ht m]
    have hq0 : qNormSq k m ≠ 0 := (hq_pos m).ne'
    field_simp [hq0]
  have hcurl_F : ∀ x : Coordinates,
      blochCurl k h x = ∑ m ∈ F, planeWave m x • crossProduct (wavevector k m) (h m) := by
    intro x
    unfold blochCurl
    exact Finsupp.sum_of_support_subset h hF
      (fun m a => planeWave m x • crossProduct (wavevector k m) a)
      (fun _ _ => by simp [crossProduct])
  have hnorm_F : h.sum (fun _ a => normSquared a) = ∑ m ∈ F, normSquared (h m) :=
    Finsupp.sum_of_support_subset h hF (fun _ a => normSquared a) (fun _ _ => by simp [normSquared])
  let aF : Coordinates → Amplitude := fun x =>
    ∑ m ∈ F, planeWave m x • crossProduct (wavevector k m) (h m)
  let bF : Coordinates → Amplitude := fun x => ∑ m ∈ F, planeWave m x • u m
  have hpt : ∀ᵐ x ∂volume.restrict unitCell,
      2 * Λ' * (innerC (aF x) (bF x)).re ≤
        (ε x)⁻¹ * normSquared (blochCurl k h x) + Λ' ^ 2 * (ε x * normSquared (bF x)) := by
    filter_upwards [hε.2.2] with x ⟨h1, _⟩
    have hε_pos : 0 < ε x := by linarith
    have hsq_nn : 0 ≤ normSquared (aF x - ((Λ' * ε x : ℝ) : ℂ) • bF x) := normSquared_nonneg _
    have hexp : normSquared (aF x - ((Λ' * ε x : ℝ) : ℂ) • bF x) =
        normSquared (aF x) - 2 * (Λ' * ε x) * (innerC (aF x) (bF x)).re +
          (Λ' * ε x) ^ 2 * normSquared (bF x) := by
      rw [normSquared_eq_innerC, normSquared_eq_innerC, normSquared_eq_innerC]
      have hC : innerC (aF x - ((Λ' * ε x : ℝ) : ℂ) • bF x) (aF x - ((Λ' * ε x : ℝ) : ℂ) • bF x) =
          innerC (aF x) (aF x) - ((Λ' * ε x : ℝ) : ℂ) * innerC (aF x) (bF x) -
            ((Λ' * ε x : ℝ) : ℂ) * innerC (bF x) (aF x) +
            (((Λ' * ε x) ^ 2 : ℝ) : ℂ) * innerC (bF x) (bF x) := by
        simp only [innerC, Pi.sub_apply, Pi.smul_apply, smul_eq_mul, star_sub, star_mul',
          Complex.star_def, Complex.conj_ofReal, Finset.mul_sum]
        rw [← Finset.sum_sub_distrib, ← Finset.sum_sub_distrib, ← Finset.sum_add_distrib]
        refine Finset.sum_congr rfl fun i _ => by push_cast; ring
      rw [hC, Complex.add_re, Complex.sub_re, Complex.sub_re, Complex.re_ofReal_mul,
        Complex.re_ofReal_mul, Complex.re_ofReal_mul]
      have hsym : (innerC (bF x) (aF x)).re = (innerC (aF x) (bF x)).re := by
        rw [← star_innerC]; exact Complex.conj_re _
      rw [hsym]; ring
    rw [hexp] at hsq_nn
    have hdiv := mul_nonneg (inv_nonneg.mpr hε_pos.le) hsq_nn
    have hmul : (ε x)⁻¹ * (normSquared (aF x) - 2 * (Λ' * ε x) * (innerC (aF x) (bF x)).re +
          (Λ' * ε x) ^ 2 * normSquared (bF x)) =
        (ε x)⁻¹ * normSquared (aF x) - 2 * Λ' * (innerC (aF x) (bF x)).re +
          Λ' ^ 2 * (ε x * normSquared (bF x)) := by
      field_simp [hε_pos.ne']
    have haF : aF x = blochCurl k h x := (hcurl_F x).symm
    rw [hmul] at hdiv
    rw [← haF]
    linarith
  have hint_lhs : Integrable (fun x => 2 * Λ' * (innerC (aF x) (bF x)).re) (volume.restrict unitCell) := by
    have hcont : Continuous (fun x => 2 * Λ' * (innerC (aF x) (bF x)).re) := by
      refine continuous_const.mul (Complex.continuous_re.comp ?_)
      simp only [innerC]
      refine continuous_finsetSum _ fun i _ => Continuous.mul ?_ ?_
      · refine continuous_star.comp ?_
        simp only [aF, Finset.sum_apply, Pi.smul_apply, smul_eq_mul]
        exact continuous_finsetSum _ fun m _ => (continuous_planeWave m).mul continuous_const
      · simp only [bF, Finset.sum_apply, Pi.smul_apply, smul_eq_mul]
        exact continuous_finsetSum _ fun m _ => (continuous_planeWave m).mul continuous_const
    exact hcont.continuousOn.integrableOn_compact isCompact_Icc
  have hint_rhs1 := integrable_weighted_blochCurl hε k h
  have hint_rhs2 := (integrable_weighted_normSquared_sum hε.2.1 hε.2.2 F u).const_mul (Λ' ^ 2)
  have hint_mono := integral_mono_ae hint_lhs (hint_rhs1.add hint_rhs2) hpt
  simp only [Pi.add_apply] at hint_mono
  have hadd : ∫ x in unitCell, ((ε x)⁻¹ * normSquared (blochCurl k h x) + Λ' ^ 2 * (ε x * normSquared (bF x))) =
      (∫ x in unitCell, (ε x)⁻¹ * normSquared (blochCurl k h x)) +
        ∫ x in unitCell, Λ' ^ 2 * (ε x * normSquared (bF x)) :=
    integral_add hint_rhs1 hint_rhs2
  rw [integral_const_mul, hadd, integral_const_mul] at hint_mono
  have hmid : ∫ x in unitCell, (innerC (aF x) (bF x)).re = ∑ m ∈ F, normSquared (h m) := by
    rw [integral_innerC_sum_re]
    refine Finset.sum_congr rfl fun m _ => ?_
    simp only [u]
    have hsmul : innerC (crossProduct (wavevector k m) (h m))
        (((qNormSq k m)⁻¹ : ℂ) • crossProduct (wavevector k m) (h m)) =
        ((qNormSq k m)⁻¹ : ℂ) * innerC (crossProduct (wavevector k m) (h m)) (crossProduct (wavevector k m) (h m)) := by
      simp only [innerC, Pi.smul_apply, smul_eq_mul, Finset.mul_sum]
      exact Finset.sum_congr rfl fun i _ => by ring
    rw [hsmul, ← Complex.ofReal_inv, Complex.re_ofReal_mul, ← normSquared_eq_innerC,
      normSquared_cross_of_transverse ht m]
    field_simp [(hq_pos m).ne']
  rw [hmid] at hint_mono
  rw [hnorm_F] at hray
  have hstep : Λ' * ∑ m ∈ F, normSquared (h m) ≤ Λ' ^ 2 * ∫ x in unitCell, ε x * normSquared (bF x) := by
    linarith
  have hdiv : ∑ m ∈ F, (qNormSq k m / Λ') * normSquared (u m) =
      (∑ m ∈ F, normSquared (h m)) / Λ' := by
    rw [Finset.sum_div]
    refine Finset.sum_congr rfl fun m _ => ?_
    rw [← hu_norm m]; ring
  rw [hdiv, div_le_iff₀ hΛ'_pos]
  nlinarith

/-- Abstract per-`g` Side 2 dual Schur-complement + zero-diagonal HS + far-tail bound,
parameterized by opaque `B S H : Finset (ℕ × ℕ × ℕ)`. -/
lemma side2_per_g {ε : Coordinates → ℝ}
    (hε : PermittivityWithin ε (9 / 8))
    {Λ' : ℝ} (hΛ'_pos : 0 < Λ') (hΛ'_le : Λ' ≤ 963 / 100)
    (g : OhElem) (hmin_lt : minMax ε (k3 g) 136 < Λ')
    (B S H : Finset (ℕ × ℕ × ℕ))
    (hB_card : B.card = 65) (hS_card : S.card = 9)
    (hdisjBS : Disjoint B S) (hdisjBH : Disjoint B H) (hdisjSH : Disjoint S H)
    (hB_even : ∀ e ∈ B, (e.1 + e.2.1 + e.2.2) % 2 = 0)
    (hS_even : ∀ e ∈ S, (e.1 + e.2.1 + e.2.2) % 2 = 0)
    (hS_norm : ∀ e ∈ S, normSqR (v3R + fun i => (decodeD3 e i : ℝ)) = 1067 / 100)
    (hH_even : ∀ e ∈ H, (e.1 + e.2.1 + e.2.2) % 2 = 0)
    (hH_norm : ∀ e ∈ H, 1107 / 100 ≤ normSqR (v3R + fun i => (decodeD3 e i : ℝ)))
    (hfar_gt : ∀ m : Mode,
      m ∉ B.image (modeOf g) → m ∉ S.image (modeOf g) → m ∉ H.image (modeOf g) →
      20 < qNormSq (k3 g) m) :
    6 * ((1067 / 100 : ℝ) / Λ' - ∫ x in unitCell, ε x) ≤
      2 * Real.sqrt (∑ m ∈ S, ∑ n ∈ S,
        (if m ≠ n then
          (1 + dotR (v3R + fun i => (decodeD3 m i : ℝ)) (v3R + fun i => (decodeD3 n i : ℝ)) ^ 2 /
            (normSqR (v3R + fun i => (decodeD3 m i : ℝ)) * normSqR (v3R + fun i => (decodeD3 n i : ℝ))))
        else 0) * hatSq ε (ohActZ g (decodeD3 m - decodeD3 n))) +
      (∑ m ∈ S, ∑ n ∈ H,
        ((1 + dotR (v3R + fun i => (decodeD3 m i : ℝ)) (v3R + fun i => (decodeD3 n i : ℝ)) ^ 2 /
            (normSqR (v3R + fun i => (decodeD3 m i : ℝ)) * normSqR (v3R + fun i => (decodeD3 n i : ℝ)))) /
         (normSqR (v3R + fun i => (decodeD3 n i : ℝ)) / (963 / 100) - 9 / 8)) *
        hatSq ε (ohActZ g (decodeD3 m - decodeD3 n))) +
      19 * ∫ x in unitCell, (ε x - ∫ y in unitCell, ε y) ^ 2 := by
  set k := k3 g
  set ε0 : ℝ := ∫ x in unitCell, ε x
  set varE : ℝ := ∫ x in unitCell, (ε x - ε0) ^ 2
  have hε_meas := hε.2.1
  have hε_bdd := hε.2.2
  have hnz : ∀ m : Mode, qVec k m ≠ 0 := qVec_k3_ne_zero g
  -- Obtain 136-dim subspace `Ssub ≤ transverse k` with Rayleigh energy ≤ Λ'
  obtain ⟨Ssub, hSsub_trans, hSsub_fin, hSsub_rank, hSsub_ray⟩ :=
    exists_subspace_of_minMax_le hε (M := minMax ε k 136) (δ := Λ' - minMax ε k 136)
      le_rfl (by linarith)
  have hray_all : ∀ h ∈ Ssub,
      ∫ x in unitCell, (ε x)⁻¹ * normSquared (blochCurl k h x) ≤
        Λ' * h.sum (fun _ a => normSquared a) := by
    intro h hh; simpa [add_sub_cancel] using hSsub_ray h hh
  -- Mode sets `F_B`, `F_S`, `F_H`
  let F_B : Finset Mode := B.image (modeOf g)
  let F_S : Finset Mode := S.image (modeOf g)
  let F_H : Finset Mode := H.image (modeOf g)
  have hinjS : Set.InjOn (modeOf g) (S : Set (ℕ × ℕ × ℕ)) :=
    fun e1 h1 e2 h2 heq => modeOf_inj g (hS_even e1 h1) (hS_even e2 h2) heq
  have hinjH : Set.InjOn (modeOf g) (H : Set (ℕ × ℕ × ℕ)) :=
    fun e1 h1 e2 h2 heq => modeOf_inj g (hH_even e1 h1) (hH_even e2 h2) heq
  have hdisj_FS_FB : Disjoint F_S F_B := by
    rw [Finset.disjoint_left]
    intro m hmS hmB
    rcases Finset.mem_image.mp hmS with ⟨e1, h1, rfl⟩
    rcases Finset.mem_image.mp hmB with ⟨e2, h2, heq⟩
    have := modeOf_inj g (hB_even e2 h2) (hS_even e1 h1) heq
    subst this
    exact Finset.disjoint_left.mp hdisjBS h2 h1
  have hdisj_FH_FS : Disjoint F_H F_S := by
    rw [Finset.disjoint_left]
    intro m hmH hmS
    rcases Finset.mem_image.mp hmH with ⟨e1, h1, rfl⟩
    rcases Finset.mem_image.mp hmS with ⟨e2, h2, heq⟩
    have := modeOf_inj g (hS_even e2 h2) (hH_even e1 h1) heq
    subst this
    exact Finset.disjoint_left.mp hdisjSH h2 h1
  have hdisj_FH_FB : Disjoint F_H F_B := by
    rw [Finset.disjoint_left]
    intro m hmH hmB
    rcases Finset.mem_image.mp hmH with ⟨e1, h1, rfl⟩
    rcases Finset.mem_image.mp hmB with ⟨e2, h2, heq⟩
    have := modeOf_inj g (hB_even e2 h2) (hH_even e1 h1) heq
    subst this
    exact Finset.disjoint_left.mp hdisjBH h2 h1
  -- Kernel `Ksub` of `transCoordMap k F_B` inside `Ssub`: `6 ≤ finrank Ksub`
  let Ksub := LinearMap.ker ((transCoordMap k F_B).comp Ssub.subtype)
  have hK_rank : 6 ≤ Module.finrank ℂ Ksub := by
    have hge := @finrank_vanishing_ge k F_B Ssub hSsub_fin
    rw [hSsub_rank] at hge
    change 136 - 2 * F_B.card ≤ Module.finrank ℂ Ksub at hge
    have hFB_card : F_B.card ≤ 65 := le_trans Finset.card_image_le (by omega)
    omega
  have hK_van : ∀ z : Ksub, ∀ m ∈ F_B, z.1.1 m = 0 := fun z =>
    (mem_ker_transCoordMap_iff (fun m _ => hnz m) (hSsub_trans z.1.2)).mp z.2
  -- Dual field `uMap h m` and transverse basis `eBasis m p`
  let eBasis (m : Mode) (p : Fin 2) : Amplitude := ofRealVec (transBasis (qVec k m) p)
  let uMap (h : FourierField) (m : Mode) : Amplitude :=
    ((qNormSq k m)⁻¹ : ℂ) • crossProduct (wavevector k m) (h m)
  let dualCoord (m : Mode) (p : Fin 2) (h : FourierField) : ℂ :=
    innerC (eBasis m p) (uMap h m)
  have hu_orth : ∀ (h : FourierField) (m : Mode), innerC (ofRealVec (qVec k m)) (uMap h m) = 0 := by
    intro h m
    simp only [uMap, wavevector_eq_ofRealVec]
    have hsmul : innerC (ofRealVec (qVec k m))
        (((qNormSq k m)⁻¹ : ℂ) • crossProduct (ofRealVec (qVec k m)) (h m)) =
        ((qNormSq k m)⁻¹ : ℂ) * innerC (ofRealVec (qVec k m)) (crossProduct (ofRealVec (qVec k m)) (h m)) := by
      simp only [innerC, Pi.smul_apply, smul_eq_mul, Finset.mul_sum]
      exact Finset.sum_congr rfl fun i _ => by ring
    rw [hsmul, innerC_ofRealVec_crossProduct_zero, mul_zero]
  have hu_expand : ∀ (h : FourierField) (m : Mode),
      uMap h m = ∑ p : Fin 2, dualCoord m p h • eBasis m p :=
    fun h m => transBasis_expansion (hnz m) (hu_orth h m)
  have hu_ns : ∀ (h : FourierField) (m : Mode),
      normSquared (uMap h m) = ∑ p : Fin 2, Complex.normSq (dualCoord m p h) :=
    fun h m => transBasis_normSquared_of_orth (hnz m) (hu_orth h m)
  -- Linear map `ψ_S : Ksub →ₗ[ℂ] (S × Fin 2 → ℂ)`
  let ψ_S : Ksub →ₗ[ℂ] (S × Fin 2 → ℂ) :=
    { toFun := fun z j => dualCoord (modeOf g j.1.val) j.2 z.1.1
      map_add' := fun z1 z2 => by
        ext ⟨e, p⟩
        simp only [Pi.add_apply, dualCoord, uMap, Submodule.coe_add, Finsupp.coe_add,
          map_add, smul_add, innerC, Finset.sum_add_distrib, mul_add]
      map_smul' := fun c z => by
        ext ⟨e, p⟩
        simp only [Pi.smul_apply, smul_eq_mul, RingHom.id_apply, dualCoord, uMap,
          Submodule.coe_smul, Finsupp.coe_smul, map_smul, innerC, Finset.mul_sum]
        refine Finset.sum_congr rfl fun i _ => by ring }
  -- Zero-diagonal shell matrix `ΔSS` and cross-coupling `B_HS`
  let ΔSS : (S × Fin 2) → (S × Fin 2) → ℂ := fun i j =>
    if i.1 = j.1 then 0 else
      fourierCoeff ε (modeOf g i.1.val - modeOf g j.1.val) *
        innerC (eBasis (modeOf g i.1.val) i.2) (eBasis (modeOf g j.1.val) j.2)
  let B_HS (y : S × Fin 2 → ℂ) (n : Mode) (p : Fin 2) : ℂ :=
    ∑ j : S × Fin 2, fourierCoeff ε (n - modeOf g j.1.val) *
      innerC (eBasis n p) (eBasis (modeOf g j.1.val) j.2) * y j
  -- Master Schur pre-inequality for any `z : Ksub` and any finite `M_H` disjoint from `F_S`
  -- covering `z.1.1.support \ F_S` with `Disjoint M_H F_B`:
  have hschur_pre : ∀ (z : Ksub) (M_H : Finset Mode),
      Disjoint F_S M_H → z.1.1.support ⊆ F_S ∪ M_H →
      ((1067 / 100 : ℝ) / Λ' - ε0) * (∑ j : S × Fin 2, Complex.normSq (ψ_S z j)) +
        ∑ n ∈ M_H, (qNormSq k n / Λ' - 9 / 8) * (∑ p : Fin 2, Complex.normSq (dualCoord n p z.1.1)) ≤
      (∑ i : S × Fin 2, ∑ j : S × Fin 2, (star (ψ_S z i) * ΔSS i j * ψ_S z j).re) +
        2 * ∑ n ∈ M_H, ∑ p : Fin 2, (star (dualCoord n p z.1.1) * B_HS (ψ_S z) n p).re := by
    intro z M_H hdisj_SM hsupp
    set h := z.1.1
    have hdual := dual_energy_bound_of_rayleigh hε hnz (hSsub_trans z.1.2) hΛ'_pos
      (hray_all h z.1.2) (F_S ∪ M_H) hsupp
    dsimp only at hdual
    -- LHS split into `F_S` (`(1067/100)/Λ' * ‖ψ_S z‖²`) + `M_H`
    have hlhs : ∑ m ∈ F_S ∪ M_H, (qNormSq k m / Λ') * normSquared (uMap h m) =
        ((1067 / 100 : ℝ) / Λ') * (∑ j : S × Fin 2, Complex.normSq (ψ_S z j)) +
        ∑ n ∈ M_H, (qNormSq k n / Λ') * ∑ p : Fin 2, Complex.normSq (dualCoord n p h) := by
      rw [Finset.sum_union hdisj_SM]
      congr 1
      · rw [Finset.sum_image hinjS, ← Finset.sum_coe_sort S,
          Fintype.sum_prod_type (fun j : S × Fin 2 => Complex.normSq (ψ_S z j)), Finset.mul_sum]
        refine Finset.sum_congr rfl fun e _ => ?_
        rw [qNormSq_k3_modeOf g (hS_even e.val e.property), hS_norm e.val e.property, hu_ns h]
        rfl
      · refine Finset.sum_congr rfl fun n _ => by rw [hu_ns h n]
    -- RHS expansion via `integral_weighted_normSquared_sum`
    have hrhs_exp := integral_weighted_normSquared_sum hε_meas hε_bdd (F_S ∪ M_H) (uMap h)
    -- Split RHS double sum into SS + HS + SH + HH
    have hrhs_split : ∑ m ∈ F_S ∪ M_H, ∑ n ∈ F_S ∪ M_H,
          (fourierCoeff ε (m - n) * innerC (uMap h m) (uMap h n)).re =
        (∑ m ∈ F_S, ∑ n ∈ F_S, (fourierCoeff ε (m - n) * innerC (uMap h m) (uMap h n)).re) +
        2 * (∑ n ∈ M_H, ∑ m ∈ F_S, (fourierCoeff ε (n - m) * innerC (uMap h n) (uMap h m)).re) +
        (∑ m ∈ M_H, ∑ n ∈ M_H, (fourierCoeff ε (m - n) * innerC (uMap h m) (uMap h n)).re) := by
      have h1 : ∀ m ∈ F_S ∪ M_H, ∑ n ∈ F_S ∪ M_H, (fourierCoeff ε (m - n) * innerC (uMap h m) (uMap h n)).re =
          (∑ n ∈ F_S, (fourierCoeff ε (m - n) * innerC (uMap h m) (uMap h n)).re) +
          (∑ n ∈ M_H, (fourierCoeff ε (m - n) * innerC (uMap h m) (uMap h n)).re) :=
        fun m _ => Finset.sum_union hdisj_SM
      rw [Finset.sum_congr rfl h1, Finset.sum_union hdisj_SM, Finset.sum_add_distrib, Finset.sum_add_distrib]
      have hSH : ∑ m ∈ F_S, ∑ n ∈ M_H, (fourierCoeff ε (m - n) * innerC (uMap h m) (uMap h n)).re =
          ∑ n ∈ M_H, ∑ m ∈ F_S, (fourierCoeff ε (n - m) * innerC (uMap h n) (uMap h m)).re := by
        rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun n _ => Finset.sum_congr rfl fun m _ => ?_
        have hconj : star (fourierCoeff ε (m - n) * innerC (uMap h m) (uMap h n)) =
            fourierCoeff ε (n - m) * innerC (uMap h n) (uMap h m) := by
          rw [star_mul', star_innerC, ← fourierCoeff_neg, neg_sub, mul_comm]
        rw [← Complex.conj_re]
        exact congr_arg Complex.re hconj
      rw [hSH]; ring
    -- Bound HH block by `(9/8) * ∑ n ∈ M_H, |uMap h n|²`
    have hHH_le : ∑ m ∈ M_H, ∑ n ∈ M_H, (fourierCoeff ε (m - n) * innerC (uMap h m) (uMap h n)).re ≤
        (9 / 8 : ℝ) * ∑ n ∈ M_H, ∑ p : Fin 2, Complex.normSq (dualCoord n p h) := by
      rw [← integral_weighted_normSquared_sum hε_meas hε_bdd M_H (uMap h)]
      have hint1 := integrable_weighted_normSquared_sum hε_meas hε_bdd M_H (uMap h)
      have hint2 := (integrable_weighted_normSquared_sum (f := fun _ => (1 : ℝ)) (a := 1) (b := 1)
        aemeasurable_const (Filter.Eventually.of_forall fun _ => ⟨le_rfl, le_rfl⟩) M_H (uMap h)).const_mul (9 / 8)
      simp only [one_mul] at hint2
      have hle_int : ∫ x in unitCell, ε x * normSquared (∑ m ∈ M_H, planeWave m x • uMap h m) ≤
          ∫ x in unitCell, (9 / 8 : ℝ) * normSquared (∑ m ∈ M_H, planeWave m x • uMap h m) := by
        refine integral_mono_ae hint1 hint2 ?_
        filter_upwards [hε_bdd] with x ⟨_, hle98⟩
        exact mul_le_mul_of_nonneg_right hle98 (normSquared_nonneg _)
      rw [integral_const_mul, integral_normSquared_sum] at hle_int
      have hns_eq : ∑ n ∈ M_H, normSquared (uMap h n) = ∑ n ∈ M_H, ∑ p : Fin 2, Complex.normSq (dualCoord n p h) :=
        Finset.sum_congr rfl fun n _ => hu_ns h n
      rwa [← hns_eq]
    -- Expand HS block in transverse coordinates
    have hHS_eq : ∑ n ∈ M_H, ∑ m ∈ F_S, (fourierCoeff ε (n - m) * innerC (uMap h n) (uMap h m)).re =
        ∑ n ∈ M_H, ∑ p : Fin 2, (star (dualCoord n p h) * B_HS (ψ_S z) n p).re := by
      refine Finset.sum_congr rfl fun n _ => ?_
      rw [Finset.sum_image hinjS, ← Finset.sum_coe_sort S]
      have hterm : ∀ e : S,
          (fourierCoeff ε (n - modeOf g e.val) * innerC (uMap h n) (uMap h (modeOf g e.val))).re =
          ∑ p : Fin 2, ∑ r : Fin 2,
            (star (dualCoord n p h) *
              (fourierCoeff ε (n - modeOf g e.val) * innerC (eBasis n p) (eBasis (modeOf g e.val) r) *
                ψ_S z (e, r))).re := by
        intro e
        have hC : fourierCoeff ε (n - modeOf g e.val) * innerC (uMap h n) (uMap h (modeOf g e.val)) =
            ∑ p : Fin 2, ∑ r : Fin 2,
              star (dualCoord n p h) *
                (fourierCoeff ε (n - modeOf g e.val) * innerC (eBasis n p) (eBasis (modeOf g e.val) r) *
                  ψ_S z (e, r)) := by
          conv_lhs => rw [hu_expand h n, hu_expand h (modeOf g e.val)]
          simp only [innerC, ψ_S, LinearMap.coe_mk, AddHom.coe_mk, Finset.sum_apply,
            Pi.smul_apply, smul_eq_mul, star_sum, star_mul', Finset.sum_mul, Finset.mul_sum]
          have hswap : ∀ i : Fin 3,
              ∑ r : Fin 2, ∑ p : Fin 2,
                fourierCoeff ε (n - modeOf g e.val) *
                  (star (dualCoord n p h) * star (eBasis n p i) *
                    (dualCoord (modeOf g e.val) r h * eBasis (modeOf g e.val) r i)) =
              ∑ p : Fin 2, ∑ r : Fin 2,
                fourierCoeff ε (n - modeOf g e.val) *
                  (star (dualCoord n p h) * star (eBasis n p i) *
                    (dualCoord (modeOf g e.val) r h * eBasis (modeOf g e.val) r i)) :=
            fun _ => Finset.sum_comm
          simp_rw [hswap]
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun p _ => ?_
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun r _ => ?_
          exact Finset.sum_congr rfl fun i _ => by ring
        rw [hC, Complex.re_sum]
        exact Finset.sum_congr rfl fun p _ => Complex.re_sum _ _
      simp_rw [hterm]
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun p _ => ?_
      simp only [B_HS, Finset.mul_sum, Complex.re_sum]
      exact (Fintype.sum_prod_type (fun j : S × Fin 2 =>
        (star (dualCoord n p h) * (fourierCoeff ε (n - modeOf g j.1.val) *
          innerC (eBasis n p) (eBasis (modeOf g j.1.val) j.2) * ψ_S z j)).re)).symm
    -- Expand SS block into `ε0 * ‖ψ_S z‖² + ΔSS`
    have hSS_eq : ∑ m ∈ F_S, ∑ n ∈ F_S, (fourierCoeff ε (m - n) * innerC (uMap h m) (uMap h n)).re =
        ε0 * (∑ j : S × Fin 2, Complex.normSq (ψ_S z j)) +
        ∑ i : S × Fin 2, ∑ j : S × Fin 2, (star (ψ_S z i) * ΔSS i j * ψ_S z j).re := by
      rw [Finset.sum_image hinjS, ← Finset.sum_coe_sort S]
      have hinner_n : ∀ e1 : S, ∑ n ∈ F_S, (fourierCoeff ε (modeOf g e1.val - n) * innerC (uMap h (modeOf g e1.val)) (uMap h n)).re =
          ∑ e2 : S, (fourierCoeff ε (modeOf g e1.val - modeOf g e2.val) * innerC (uMap h (modeOf g e1.val)) (uMap h (modeOf g e2.val))).re := by
        intro e1; rw [Finset.sum_image hinjS, ← Finset.sum_coe_sort S]
      simp_rw [hinner_n]
      have hexp_pair : ∀ e1 e2 : S,
          (fourierCoeff ε (modeOf g e1.val - modeOf g e2.val) *
            innerC (uMap h (modeOf g e1.val)) (uMap h (modeOf g e2.val))).re =
          ∑ p1 : Fin 2, ∑ p2 : Fin 2,
            ((if (e1, p1) = (e2, p2) then ε0 * Complex.normSq (ψ_S z (e1, p1)) else 0) +
             (star (ψ_S z (e1, p1)) * ΔSS (e1, p1) (e2, p2) * ψ_S z (e2, p2)).re) := by
        intro e1 e2
        have hC : fourierCoeff ε (modeOf g e1.val - modeOf g e2.val) *
            innerC (uMap h (modeOf g e1.val)) (uMap h (modeOf g e2.val)) =
            ∑ p1 : Fin 2, ∑ p2 : Fin 2,
              star (ψ_S z (e1, p1)) *
                (fourierCoeff ε (modeOf g e1.val - modeOf g e2.val) *
                  innerC (eBasis (modeOf g e1.val) p1) (eBasis (modeOf g e2.val) p2)) *
                ψ_S z (e2, p2) := by
          conv_lhs => rw [hu_expand h (modeOf g e1.val), hu_expand h (modeOf g e2.val)]
          simp only [innerC, ψ_S, LinearMap.coe_mk, AddHom.coe_mk, Finset.sum_apply,
            Pi.smul_apply, smul_eq_mul, star_sum, star_mul', Finset.sum_mul, Finset.mul_sum]
          have hswap : ∀ i : Fin 3,
              ∑ p2 : Fin 2, ∑ p1 : Fin 2,
                fourierCoeff ε (modeOf g e1.val - modeOf g e2.val) *
                  (star (dualCoord (modeOf g e1.val) p1 h) * star (eBasis (modeOf g e1.val) p1 i) *
                    (dualCoord (modeOf g e2.val) p2 h * eBasis (modeOf g e2.val) p2 i)) =
              ∑ p1 : Fin 2, ∑ p2 : Fin 2,
                fourierCoeff ε (modeOf g e1.val - modeOf g e2.val) *
                  (star (dualCoord (modeOf g e1.val) p1 h) * star (eBasis (modeOf g e1.val) p1 i) *
                    (dualCoord (modeOf g e2.val) p2 h * eBasis (modeOf g e2.val) p2 i)) :=
            fun _ => Finset.sum_comm
          simp_rw [hswap]
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun p1 _ => ?_
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun p2 _ => ?_
          exact Finset.sum_congr rfl fun i _ => by ring
        rw [hC, Complex.re_sum]
        refine Finset.sum_congr rfl fun p1 _ => ?_
        rw [Complex.re_sum]
        refine Finset.sum_congr rfl fun p2 _ => ?_
        by_cases he : e1 = e2
        · subst he
          simp only [ΔSS, ↓reduceIte, sub_self, fourierCoeff_zero, mul_zero, zero_mul,
            Complex.zero_re, add_zero]
          rw [innerC_transBasis (hnz _)]
          by_cases hp : p1 = p2
          · subst hp
            simp only [↓reduceIte, mul_one]
            have hmul : star (ψ_S z (e1, p1)) * (ε0 : ℂ) * ψ_S z (e1, p1) =
                (ε0 : ℂ) * (star (ψ_S z (e1, p1)) * ψ_S z (e1, p1)) := by ring
            rw [hmul, Complex.re_ofReal_mul]
            congr 1; simp [Complex.normSq_apply, Complex.mul_re]
          · have hne : (e1, p1) ≠ (e1, p2) := fun h' => hp (congr_arg Prod.snd h')
            simp [hp, hne]
        · have hne : (e1, p1) ≠ (e2, p2) := fun h' => he (congr_arg Prod.fst h')
          simp [ΔSS, he, hne]
      simp_rw [hexp_pair]
      calc ∑ e1 : S, ∑ e2 : S, ∑ p1 : Fin 2, ∑ p2 : Fin 2,
              ((if (e1, p1) = (e2, p2) then ε0 * Complex.normSq (ψ_S z (e1, p1)) else 0) +
               (star (ψ_S z (e1, p1)) * ΔSS (e1, p1) (e2, p2) * ψ_S z (e2, p2)).re)
          = ∑ e1 : S, ∑ p1 : Fin 2, ∑ e2 : S, ∑ p2 : Fin 2,
              ((if (e1, p1) = (e2, p2) then ε0 * Complex.normSq (ψ_S z (e1, p1)) else 0) +
               (star (ψ_S z (e1, p1)) * ΔSS (e1, p1) (e2, p2) * ψ_S z (e2, p2)).re) :=
            Finset.sum_congr rfl fun e1 _ => Finset.sum_comm
        _ = ∑ i : S × Fin 2, ∑ j : S × Fin 2,
              ((if i = j then ε0 * Complex.normSq (ψ_S z i) else 0) +
               (star (ψ_S z i) * ΔSS i j * ψ_S z j).re) := by
            rw [Fintype.sum_prod_type]
            refine Finset.sum_congr rfl fun e1 _ => Finset.sum_congr rfl fun p1 _ =>
              (Fintype.sum_prod_type (fun j : S × Fin 2 =>
                (if (e1, p1) = j then ε0 * Complex.normSq (ψ_S z (e1, p1)) else 0) +
                (star (ψ_S z (e1, p1)) * ΔSS (e1, p1) j * ψ_S z j).re)).symm
        _ = ε0 * (∑ j : S × Fin 2, Complex.normSq (ψ_S z j)) +
            ∑ i : S × Fin 2, ∑ j : S × Fin 2, (star (ψ_S z i) * ΔSS i j * ψ_S z j).re := by
            simp only [Finset.sum_add_distrib, Finset.sum_ite_eq, Finset.mem_univ, ↓reduceIte,
              ← Finset.mul_sum]
    have hMH_diff : (∑ n ∈ M_H, (qNormSq k n / Λ') * ∑ p : Fin 2, Complex.normSq (dualCoord n p h)) -
        (9 / 8 : ℝ) * ∑ n ∈ M_H, ∑ p : Fin 2, Complex.normSq (dualCoord n p h) =
        ∑ n ∈ M_H, (qNormSq k n / Λ' - 9 / 8) * ∑ p : Fin 2, Complex.normSq (dualCoord n p h) := by
      rw [Finset.mul_sum, ← Finset.sum_sub_distrib]
      refine Finset.sum_congr rfl fun n _ => by ring
    rw [hlhs, hrhs_exp, hrhs_split, hSS_eq, hHS_eq] at hdual
    linarith [hdual, hHH_le, hMH_diff]
  -- Helper: any `n ∉ F_B ∪ F_S` satisfies `1107 / 100 ≤ qNormSq k n`, hence `0 < qNormSq k n / Λ' - 9/8`
  have hdn_pos : ∀ n : Mode, n ∉ F_B → n ∉ F_S → 0 < qNormSq k n / Λ' - 9 / 8 := by
    intro n hnb hns
    have hge : 1107 / 100 ≤ qNormSq k n := by
      by_cases hnh : n ∈ F_H
      · rcases Finset.mem_image.mp hnh with ⟨e, he, rfl⟩
        rw [qNormSq_k3_modeOf g (hH_even e he)]
        exact hH_norm e he
      · linarith [hfar_gt n hnb hns hnh]
    have hdiv : (1107 / 100 : ℝ) / (963 / 100) ≤ qNormSq k n / Λ' := by
      calc (1107 / 100 : ℝ) / (963 / 100)
          ≤ (1107 / 100 : ℝ) / Λ' := div_le_div_of_nonneg_left (by norm_num) hΛ'_pos hΛ'_le
        _ ≤ qNormSq k n / Λ' := div_le_div_of_nonneg_right hge hΛ'_pos.le
    linarith
  -- Step 1: `ψ_S : Ksub →ₗ[ℂ] (S × Fin 2 → ℂ)` is INJECTIVE!
  have hψ_ker : ∀ z : Ksub, ψ_S z = 0 → z = 0 := by
    intro z h0
    set h := z.1.1
    let M_H : Finset Mode := h.support \ F_S
    have hdisj_SM : Disjoint F_S M_H := Finset.disjoint_sdiff
    have hsupp : h.support ⊆ F_S ∪ M_H := by
      intro m hm; by_cases hs : m ∈ F_S
      · exact Finset.mem_union_left _ hs
      · exact Finset.mem_union_right _ (Finset.mem_sdiff.mpr ⟨hm, hs⟩)
    have hpre := hschur_pre z M_H hdisj_SM hsupp
    have hB0 : ∀ n p, B_HS 0 n p = 0 := fun n p => by simp [B_HS]
    simp only [h0, Pi.zero_apply, map_zero, zero_mul, star_zero, Complex.zero_re,
      Finset.sum_const_zero, mul_zero, zero_add] at hpre
    have hpre' : ∑ n ∈ M_H, (qNormSq k n / Λ' - 9 / 8) * ∑ p : Fin 2, Complex.normSq (dualCoord n p h) ≤ 0 := by
      simpa [hB0] using hpre
    have hM_nn : ∀ n ∈ M_H, 0 ≤ (qNormSq k n / Λ' - 9 / 8) * ∑ p : Fin 2, Complex.normSq (dualCoord n p h) := by
      intro n hn
      have hmem := Finset.mem_sdiff.mp hn
      have hnb : n ∉ F_B := fun hnb => Finsupp.mem_support_iff.mp hmem.1 (hK_van z n hnb)
      exact mul_nonneg (hdn_pos n hnb hmem.2).le (Finset.sum_nonneg fun _ _ => Complex.normSq_nonneg _)
    have hzero_all : ∀ m : Mode, h m = 0 := by
      intro m
      by_cases hm : m ∈ h.support
      · have hu0 : normSquared (uMap h m) = 0 := by
          rw [hu_ns h m]
          by_cases hs : m ∈ F_S
          · rcases Finset.mem_image.mp hs with ⟨e, he, rfl⟩
            refine Finset.sum_eq_zero fun p _ => ?_
            have hzp : dualCoord (modeOf g e) p h = 0 := congr_fun h0 (⟨e, he⟩, p)
            rw [hzp, map_zero]
          · have hmMH : m ∈ M_H := Finset.mem_sdiff.mpr ⟨hm, hs⟩
            have hnb : m ∉ F_B := fun hnb => Finsupp.mem_support_iff.mp hm (hK_van z m hnb)
            have hd := hdn_pos m hnb hs
            have hle := le_trans (Finset.single_le_sum hM_nn hmMH) hpre'
            have hsum_nn : 0 ≤ ∑ p : Fin 2, Complex.normSq (dualCoord m p h) :=
              Finset.sum_nonneg fun _ _ => Complex.normSq_nonneg _
            nlinarith
        have hh_ns : normSquared (h m) = 0 := by
          have hq0 : qNormSq k m ≠ 0 := ((normSqR_pos_iff _).mpr (hnz m)).ne'
          have h1 : qNormSq k m * normSquared (uMap h m) = normSquared (h m) := by
            simp only [uMap, normSquared_smul, Complex.normSq_inv, Complex.normSq_ofReal]
            rw [normSquared_cross_of_transverse (hSsub_trans z.1.2) m]
            field_simp [hq0]; rfl
          rw [← h1, hu0, mul_zero]
        exact (normSquared_eq_zero_iff _).mp hh_ns
      · exact Finsupp.notMem_support_iff.mp hm
    exact Subtype.ext (Subtype.ext (Finsupp.ext hzero_all))
  have hψ_inj : Function.Injective ψ_S := by
    intro z1 z2 h12
    have hmemS : z1.1.1 - z2.1.1 ∈ Ssub := Ssub.sub_mem z1.1.2 z2.1.2
    have hmemK : (⟨z1.1.1 - z2.1.1, hmemS⟩ : Ssub) ∈ Ksub := by
      have hk1 : transCoordMap k F_B z1.1.1 = 0 := z1.2
      have hk2 : transCoordMap k F_B z2.1.1 = 0 := z2.2
      change transCoordMap k F_B (z1.1.1 - z2.1.1) = 0
      rw [map_sub, hk1, hk2, sub_self]
    let zdiff : Ksub := ⟨⟨z1.1.1 - z2.1.1, hmemS⟩, hmemK⟩
    have hzdiff0 : ψ_S zdiff = 0 := by
      ext ⟨e, p⟩
      have hsub_eq : ψ_S zdiff (e, p) = ψ_S z1 (e, p) - ψ_S z2 (e, p) := by
        simp only [ψ_S, LinearMap.coe_mk, AddHom.coe_mk, zdiff, dualCoord, uMap,
          Finsupp.coe_sub, Pi.sub_apply, map_sub, smul_sub, innerC, mul_sub,
          Finset.sum_sub_distrib]
      rw [hsub_eq, congr_fun h12 (e, p), sub_self]; rfl
    have h0 := hψ_ker zdiff hzdiff0
    have hval0 : z1.1.1 - z2.1.1 = 0 := congr_arg (fun w : Ksub => w.1.1) h0
    exact Subtype.ext (Subtype.ext (sub_eq_zero.mp hval0))
  -- Step 2: `6 ≤ Module.finrank ℂ (LinearMap.range ψ_S)` via `LinearEquiv.ofInjective`!
  have hrange_ge : 6 ≤ Module.finrank ℂ (LinearMap.range ψ_S) := by
    rw [← LinearEquiv.finrank_eq (LinearEquiv.ofInjective ψ_S hψ_inj)]
    exact hK_rank
  -- Step 3: Orthonormal family `v : Fin 6 → (S × Fin 2 → ℂ)` in `LinearMap.range ψ_S`
  obtain ⟨v, hv_mem, hv_orth⟩ := exists_orthonormal_fin6_of_ge (LinearMap.range ψ_S) hrange_ge
  have hv_pre : ∀ r : Fin 6, ∃ z : Ksub, ψ_S z = v r := fun r => hv_mem r
  choose z_vec hz_vec using hv_pre
  -- Common finite far-mode set covering all 6 basis vectors!
  let M_far : Finset Mode :=
    (Finset.univ.biUnion fun r : Fin 6 => (z_vec r).1.1.support) \ (F_S ∪ F_H ∪ F_B)
  let M_H_all : Finset Mode := F_H ∪ M_far
  have hdisj_FH_far : Disjoint F_H M_far := by
    rw [Finset.disjoint_left]
    intro m hmH hmFar
    have hnot := (Finset.mem_sdiff.mp hmFar).2
    exact hnot (Finset.mem_union_left _ (Finset.mem_union_right _ hmH))
  have hdisj_FS_all : Disjoint F_S M_H_all := by
    rw [Finset.disjoint_union_right]
    refine ⟨hdisj_FH_FS.symm, ?_⟩
    rw [Finset.disjoint_left]
    intro m hmS hmFar
    have hnot := (Finset.mem_sdiff.mp hmFar).2
    exact hnot (Finset.mem_union_left _ (Finset.mem_union_left _ hmS))
  have hfar_gt_mem : ∀ n ∈ M_far, 20 < qNormSq k n := by
    intro n hn
    have hnot := (Finset.mem_sdiff.mp hn).2
    have hnb : n ∉ F_B := fun h1 => hnot (Finset.mem_union_right _ h1)
    have hns : n ∉ F_S := fun h1 => hnot (Finset.mem_union_left _ (Finset.mem_union_left _ h1))
    have hnh : n ∉ F_H := fun h1 => hnot (Finset.mem_union_left _ (Finset.mem_union_right _ h1))
    exact hfar_gt n hnb hns hnh
  have hsupp_all : ∀ r : Fin 6, (z_vec r).1.1.support ⊆ F_S ∪ M_H_all := by
    intro r m hm
    by_cases h1 : m ∈ F_S
    · exact Finset.mem_union_left _ h1
    · by_cases h2 : m ∈ F_H
      · exact Finset.mem_union_right _ (Finset.mem_union_left _ h2)
      · have hnb : m ∉ F_B := fun hb => Finsupp.mem_support_iff.mp hm (hK_van (z_vec r) m hb)
        refine Finset.mem_union_right _ (Finset.mem_union_right _ ?_)
        refine Finset.mem_sdiff.mpr ⟨Finset.mem_biUnion.mpr ⟨r, Finset.mem_univ r, hm⟩, ?_⟩
        intro hu
        rcases Finset.mem_union.mp hu with h12 | hb
        · rcases Finset.mem_union.mp h12 with hs | hh
          · exact h1 hs
          · exact h2 hh
        · exact hnb hb
  -- Step 4: Complete the square on `M_H_all = F_H ∪ M_far` for each `r : Fin 6`
  have hper_r : ∀ r : Fin 6,
      (1067 / 100 : ℝ) / Λ' - ε0 ≤
      (∑ i : S × Fin 2, ∑ j : S × Fin 2, (star (v r i) * ΔSS i j * v r j).re) +
      (∑ e : H, (∑ p : Fin 2, Complex.normSq (B_HS (v r) (modeOf g e.val) p)) /
        (normSqR (v3R + fun i => (decodeD3 e.val i : ℝ)) / (963 / 100) - 9 / 8)) +
      (∑ n ∈ M_far, (∑ p : Fin 2, Complex.normSq (B_HS (v r) n p)) /
        (20 / (963 / 100) - 9 / 8)) := by
    intro r
    have hpre := hschur_pre (z_vec r) M_H_all hdisj_FS_all (hsupp_all r)
    rw [hz_vec r] at hpre
    have hv_norm1 : ∑ j : S × Fin 2, Complex.normSq (v r j) = 1 := by
      have h1 := hv_orth r r
      simp only [↓reduceIte] at h1
      have hns : ∀ c : ℂ, Complex.normSq c = (star c * c).re := fun c => by
        simp [Complex.normSq_apply, Complex.mul_re]
      simp_rw [hns]
      rw [← Complex.re_sum, h1, Complex.one_re]
    rw [hv_norm1, mul_one] at hpre
    have hcs_all : 2 * (∑ n ∈ M_H_all, ∑ p : Fin 2, (star (dualCoord n p (z_vec r).1.1) * B_HS (v r) n p).re) -
        (∑ n ∈ M_H_all, (qNormSq k n / Λ' - 9 / 8) * ∑ p : Fin 2, Complex.normSq (dualCoord n p (z_vec r).1.1)) ≤
        (∑ e : H, (∑ p : Fin 2, Complex.normSq (B_HS (v r) (modeOf g e.val) p)) /
          (normSqR (v3R + fun i => (decodeD3 e.val i : ℝ)) / (963 / 100) - 9 / 8)) +
        (∑ n ∈ M_far, (∑ p : Fin 2, Complex.normSq (B_HS (v r) n p)) /
          (20 / (963 / 100) - 9 / 8)) := by
      rw [Finset.mul_sum, ← Finset.sum_sub_distrib, Finset.sum_union hdisj_FH_far]
      refine add_le_add ?_ ?_
      · rw [Finset.sum_image hinjH, ← Finset.sum_coe_sort H]
        refine Finset.sum_le_sum fun e _ => ?_
        have hqe : qNormSq k (modeOf g e.val) = normSqR (v3R + fun i => (decodeD3 e.val i : ℝ)) :=
          qNormSq_k3_modeOf g (hH_even e.val e.property)
        have hge : 1107 / 100 ≤ normSqR (v3R + fun i => (decodeD3 e.val i : ℝ)) :=
          hH_norm e.val e.property
        have hd0 : 0 < normSqR (v3R + fun i => (decodeD3 e.val i : ℝ)) / (963 / 100) - 9 / 8 := by linarith
        have hd_ge : normSqR (v3R + fun i => (decodeD3 e.val i : ℝ)) / (963 / 100) - 9 / 8 ≤
            qNormSq k (modeOf g e.val) / Λ' - 9 / 8 := by
          rw [hqe]
          have := div_le_div_of_nonneg_left (normSqR_nonneg (v3R + fun i => (decodeD3 e.val i : ℝ))) hΛ'_pos hΛ'_le
          linarith
        have hcs := complete_square_fin2 (lt_of_lt_of_le hd0 hd_ge)
          (fun p => dualCoord (modeOf g e.val) p (z_vec r).1.1) (fun p => B_HS (v r) (modeOf g e.val) p)
        rw [Complex.re_sum] at hcs
        exact le_trans hcs (div_le_div_of_nonneg_left
          (Finset.sum_nonneg fun _ _ => Complex.normSq_nonneg _) hd0 hd_ge)
      · refine Finset.sum_le_sum fun n hn => ?_
        have hgt20 := hfar_gt_mem n hn
        have hd0 : 0 < (20 : ℝ) / (963 / 100) - 9 / 8 := by norm_num
        have hd_ge : (20 : ℝ) / (963 / 100) - 9 / 8 ≤ qNormSq k n / Λ' - 9 / 8 := by
          have h1 : (20 : ℝ) / (963 / 100) ≤ (20 : ℝ) / Λ' :=
            div_le_div_of_nonneg_left (by norm_num) hΛ'_pos hΛ'_le
          have h2 : (20 : ℝ) / Λ' ≤ qNormSq k n / Λ' :=
            div_le_div_of_nonneg_right hgt20.le hΛ'_pos.le
          linarith
        have hcs := complete_square_fin2 (lt_of_lt_of_le hd0 hd_ge)
          (fun p => dualCoord n p (z_vec r).1.1) (fun p => B_HS (v r) n p)
        rw [Complex.re_sum] at hcs
        exact le_trans hcs (div_le_div_of_nonneg_left
          (Finset.sum_nonneg fun _ _ => Complex.normSq_nonneg _) hd0 hd_ge)
    linarith
  -- Step 5: Sum `hper_r` over `r : Fin 6` and bound the 3 terms!
  have hsum6 := Finset.sum_le_sum fun r (_ : r ∈ Finset.univ) => hper_r r
  simp only [Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul, Nat.cast_ofNat,
    Finset.sum_add_distrib] at hsum6
  -- Term 1: `ΔSS` via `zero_diag_proj_hs_bound` + `pol_trace_identity`
  have hcard18 : Fintype.card (S × Fin 2) = 18 := by
    rw [Fintype.card_prod, Fintype.card_coe, Fintype.card_fin, hS_card]
  have hterm1 : ∑ r : Fin 6, ∑ i : S × Fin 2, ∑ j : S × Fin 2, (star (v r i) * ΔSS i j * v r j).re ≤
      2 * Real.sqrt (∑ m ∈ S, ∑ n ∈ S,
        (if m ≠ n then
          (1 + dotR (v3R + fun i => (decodeD3 m i : ℝ)) (v3R + fun i => (decodeD3 n i : ℝ)) ^ 2 /
            (normSqR (v3R + fun i => (decodeD3 m i : ℝ)) * normSqR (v3R + fun i => (decodeD3 n i : ℝ))))
        else 0) * hatSq ε (ohActZ g (decodeD3 m - decodeD3 n))) := by
    have hre_eq : ∀ r : Fin 6,
        ∑ i : S × Fin 2, ∑ j : S × Fin 2, (star (v r i) * ΔSS i j * v r j).re =
        (∑ i : S × Fin 2, ∑ j : S × Fin 2, star (v r i) * ΔSS i j * v r j).re := by
      intro r; rw [Complex.re_sum]
      exact Finset.sum_congr rfl fun i _ => (Complex.re_sum _ _).symm
    simp_rw [hre_eq]
    have hhs := le_trans (le_abs_self _)
      (zero_diag_proj_hs_bound hcard18 ΔSS (fun i => by simp [ΔSS]) v hv_orth)
    have hnorm_eq : ∑ i : S × Fin 2, ∑ j : S × Fin 2, Complex.normSq (ΔSS i j) =
        ∑ m ∈ S, ∑ n ∈ S,
          (if m ≠ n then
            (1 + dotR (v3R + fun i => (decodeD3 m i : ℝ)) (v3R + fun i => (decodeD3 n i : ℝ)) ^ 2 /
              (normSqR (v3R + fun i => (decodeD3 m i : ℝ)) * normSqR (v3R + fun i => (decodeD3 n i : ℝ))))
          else 0) * hatSq ε (ohActZ g (decodeD3 m - decodeD3 n)) := by
      rw [Fintype.sum_prod_type]
      simp_rw [Fintype.sum_prod_type]
      calc ∑ m : S, ∑ α : Fin 2, ∑ n : S, ∑ β : Fin 2, Complex.normSq (ΔSS (m, α) (n, β))
          = ∑ m : S, ∑ n : S, ∑ α : Fin 2, ∑ β : Fin 2, Complex.normSq (ΔSS (m, α) (n, β)) :=
            Finset.sum_congr rfl fun m _ => Finset.sum_comm
        _ = ∑ m ∈ S, ∑ n ∈ S,
              (if m ≠ n then
                (1 + dotR (v3R + fun i => (decodeD3 m i : ℝ)) (v3R + fun i => (decodeD3 n i : ℝ)) ^ 2 /
                  (normSqR (v3R + fun i => (decodeD3 m i : ℝ)) * normSqR (v3R + fun i => (decodeD3 n i : ℝ))))
              else 0) * hatSq ε (ohActZ g (decodeD3 m - decodeD3 n)) := by
            rw [← Finset.sum_coe_sort S (fun m => ∑ n ∈ S,
              (if m ≠ n then
                (1 + dotR (v3R + fun i => (decodeD3 m i : ℝ)) (v3R + fun i => (decodeD3 n i : ℝ)) ^ 2 /
                  (normSqR (v3R + fun i => (decodeD3 m i : ℝ)) * normSqR (v3R + fun i => (decodeD3 n i : ℝ))))
              else 0) * hatSq ε (ohActZ g (decodeD3 m - decodeD3 n)))]
            refine Finset.sum_congr rfl fun m _ => ?_
            rw [← Finset.sum_coe_sort S (fun n =>
              (if m.val ≠ n then
                (1 + dotR (v3R + fun i => (decodeD3 m.val i : ℝ)) (v3R + fun i => (decodeD3 n i : ℝ)) ^ 2 /
                  (normSqR (v3R + fun i => (decodeD3 m.val i : ℝ)) * normSqR (v3R + fun i => (decodeD3 n i : ℝ))))
              else 0) * hatSq ε (ohActZ g (decodeD3 m.val - decodeD3 n)))]
            refine Finset.sum_congr rfl fun n _ => ?_
            by_cases hmn : m = n
            · subst hmn; simp [ΔSS]
            · have hval_ne : m.val ≠ n.val := fun h' => hmn (Subtype.ext h')
              simp only [ΔSS, hmn, hval_ne, ne_eq, not_false_eq_true, ↓reduceIte, map_mul,
                ← Finset.mul_sum]
              have hpol : ∑ α : Fin 2, ∑ β : Fin 2,
                  Complex.normSq (innerC (eBasis (modeOf g m.val) α) (eBasis (modeOf g n.val) β)) =
                  1 + dotR (v3R + fun i => (decodeD3 m.val i : ℝ)) (v3R + fun i => (decodeD3 n.val i : ℝ)) ^ 2 /
                    (normSqR (v3R + fun i => (decodeD3 m.val i : ℝ)) * normSqR (v3R + fun i => (decodeD3 n.val i : ℝ))) := by
                simp only [eBasis]
                rw [pol_trace_identity (hnz _) (hnz _)]
                have hm_sq : normSqR (qVec k (modeOf g m.val)) = normSqR (v3R + fun i => (decodeD3 m.val i : ℝ)) :=
                  qNormSq_k3_modeOf g (hS_even m.val m.property)
                have hn_sq : normSqR (qVec k (modeOf g n.val)) = normSqR (v3R + fun i => (decodeD3 n.val i : ℝ)) :=
                  qNormSq_k3_modeOf g (hS_even n.val n.property)
                rw [hm_sq, hn_sq, dotR_qVec_k3_modeOf g (hS_even m.val m.property) (hS_even n.val n.property)]
              rw [hpol, modeOf_sub g (hS_even m.val m.property) (hS_even n.val n.property), hatSq, mul_comm]
    rwa [hnorm_eq] at hhs
  -- Helper Bessel bound for ANY mode `n : Mode`:
  have hB_bessel : ∀ n : Mode,
      ∑ r : Fin 6, ∑ p : Fin 2, Complex.normSq (B_HS (v r) n p) ≤
      ∑ m : S,
        (1 + dotR (qVec k n) (qVec k (modeOf g m.val)) ^ 2 /
          (normSqR (qVec k n) * normSqR (qVec k (modeOf g m.val)))) *
        Complex.normSq (fourierCoeff ε (n - modeOf g m.val)) := by
    intro n
    rw [Finset.sum_comm]
    have hp_le : ∀ p : Fin 2, ∑ r : Fin 6, Complex.normSq (B_HS (v r) n p) ≤
        ∑ j : S × Fin 2, Complex.normSq (fourierCoeff ε (n - modeOf g j.1.val) *
          innerC (eBasis n p) (eBasis (modeOf g j.1.val) j.2)) := by
      intro p
      have hconj : ∀ r : Fin 6,
          Complex.normSq (B_HS (v r) n p) =
          Complex.normSq (∑ j : S × Fin 2, star (v r j) *
            star (fourierCoeff ε (n - modeOf g j.1.val) *
              innerC (eBasis n p) (eBasis (modeOf g j.1.val) j.2))) := by
        intro r
        rw [← Complex.normSq_conj]
        congr 1
        simp only [B_HS, map_sum, map_mul, Complex.star_def]
        refine Finset.sum_congr rfl fun j _ => by ring
      simp_rw [hconj]
      have hb := orthonormal_bessel v hv_orth (fun j =>
        star (fourierCoeff ε (n - modeOf g j.1.val) * innerC (eBasis n p) (eBasis (modeOf g j.1.val) j.2)))
      simpa [Complex.normSq_conj] using hb
    calc ∑ p : Fin 2, ∑ r : Fin 6, Complex.normSq (B_HS (v r) n p)
        ≤ ∑ p : Fin 2, ∑ j : S × Fin 2, Complex.normSq (fourierCoeff ε (n - modeOf g j.1.val) *
            innerC (eBasis n p) (eBasis (modeOf g j.1.val) j.2)) :=
          Finset.sum_le_sum fun p _ => hp_le p
      _ = ∑ m : S, ∑ p : Fin 2, ∑ α : Fin 2, Complex.normSq (fourierCoeff ε (n - modeOf g m.val) *
            innerC (eBasis n p) (eBasis (modeOf g m.val) α)) := by
          simp_rw [Fintype.sum_prod_type]
          exact Finset.sum_comm
      _ = ∑ m : S,
            (1 + dotR (qVec k n) (qVec k (modeOf g m.val)) ^ 2 /
              (normSqR (qVec k n) * normSqR (qVec k (modeOf g m.val)))) *
            Complex.normSq (fourierCoeff ε (n - modeOf g m.val)) := by
          refine Finset.sum_congr rfl fun m _ => ?_
          simp only [map_mul, ← Finset.mul_sum]
          rw [pol_trace_identity (hnz n) (hnz (modeOf g m.val)), mul_comm]
  -- Term 2: `H` block ≤ `tailSH g`
  have hterm2 : ∑ r : Fin 6, ∑ e : H,
      (∑ p : Fin 2, Complex.normSq (B_HS (v r) (modeOf g e.val) p)) /
        (normSqR (v3R + fun i => (decodeD3 e.val i : ℝ)) / (963 / 100) - 9 / 8) ≤
      ∑ m ∈ S, ∑ n ∈ H,
        ((1 + dotR (v3R + fun i => (decodeD3 m i : ℝ)) (v3R + fun i => (decodeD3 n i : ℝ)) ^ 2 /
            (normSqR (v3R + fun i => (decodeD3 m i : ℝ)) * normSqR (v3R + fun i => (decodeD3 n i : ℝ)))) /
         (normSqR (v3R + fun i => (decodeD3 n i : ℝ)) / (963 / 100) - 9 / 8)) *
        hatSq ε (ohActZ g (decodeD3 m - decodeD3 n)) := by
    rw [Finset.sum_comm]
    calc ∑ e : H, ∑ r : Fin 6,
            (∑ p : Fin 2, Complex.normSq (B_HS (v r) (modeOf g e.val) p)) /
              (normSqR (v3R + fun i => (decodeD3 e.val i : ℝ)) / (963 / 100) - 9 / 8)
        = ∑ e : H, (∑ r : Fin 6, ∑ p : Fin 2, Complex.normSq (B_HS (v r) (modeOf g e.val) p)) /
            (normSqR (v3R + fun i => (decodeD3 e.val i : ℝ)) / (963 / 100) - 9 / 8) :=
          Finset.sum_congr rfl fun e _ => (Finset.sum_div _ _ _).symm
      _ ≤ ∑ e : H, (∑ m ∈ S,
            (1 + dotR (v3R + fun i => (decodeD3 m i : ℝ)) (v3R + fun i => (decodeD3 e.val i : ℝ)) ^ 2 /
              (normSqR (v3R + fun i => (decodeD3 m i : ℝ)) * normSqR (v3R + fun i => (decodeD3 e.val i : ℝ)))) *
            hatSq ε (ohActZ g (decodeD3 m - decodeD3 e.val))) /
            (normSqR (v3R + fun i => (decodeD3 e.val i : ℝ)) / (963 / 100) - 9 / 8) := by
          refine Finset.sum_le_sum fun e _ => ?_
          have hd0 : 0 < normSqR (v3R + fun i => (decodeD3 e.val i : ℝ)) / (963 / 100) - 9 / 8 := by
            linarith [hH_norm e.val e.property]
          refine div_le_div_of_nonneg_right ?_ hd0.le
          refine le_trans (hB_bessel (modeOf g e.val)) ?_
          rw [← Finset.sum_coe_sort S (fun m =>
            (1 + dotR (v3R + fun i => (decodeD3 m i : ℝ)) (v3R + fun i => (decodeD3 e.val i : ℝ)) ^ 2 /
              (normSqR (v3R + fun i => (decodeD3 m i : ℝ)) * normSqR (v3R + fun i => (decodeD3 e.val i : ℝ)))) *
            hatSq ε (ohActZ g (decodeD3 m - decodeD3 e.val)))]
          refine Finset.sum_le_sum fun m _ => le_of_eq ?_
          have he_sq : normSqR (qVec k (modeOf g e.val)) = normSqR (v3R + fun i => (decodeD3 e.val i : ℝ)) :=
            qNormSq_k3_modeOf g (hH_even e.val e.property)
          have hm_sq : normSqR (qVec k (modeOf g m.val)) = normSqR (v3R + fun i => (decodeD3 m.val i : ℝ)) :=
            qNormSq_k3_modeOf g (hS_even m.val m.property)
          have hdot : dotR (qVec k (modeOf g e.val)) (qVec k (modeOf g m.val)) =
              dotR (v3R + fun i => (decodeD3 m.val i : ℝ)) (v3R + fun i => (decodeD3 e.val i : ℝ)) := by
            rw [dotR_qVec_k3_modeOf g (hH_even e.val e.property) (hS_even m.val m.property)]
            simp only [dotR, Fin.sum_univ_three]; ring
          have hhat : Complex.normSq (fourierCoeff ε (modeOf g e.val - modeOf g m.val)) =
              hatSq ε (ohActZ g (decodeD3 m.val - decodeD3 e.val)) := by
            rw [← normSq_fourierCoeff_neg, neg_sub,
              modeOf_sub g (hS_even m.val m.property) (hH_even e.val e.property), hatSq]
          rw [he_sq, hm_sq, hdot, hhat, mul_comm (normSqR (v3R + fun i => (decodeD3 e.val i : ℝ)))]
      _ = ∑ e ∈ H, ∑ m ∈ S,
            ((1 + dotR (v3R + fun i => (decodeD3 m i : ℝ)) (v3R + fun i => (decodeD3 e i : ℝ)) ^ 2 /
                (normSqR (v3R + fun i => (decodeD3 m i : ℝ)) * normSqR (v3R + fun i => (decodeD3 e i : ℝ)))) /
             (normSqR (v3R + fun i => (decodeD3 e i : ℝ)) / (963 / 100) - 9 / 8)) *
            hatSq ε (ohActZ g (decodeD3 m - decodeD3 e)) := by
          rw [← Finset.sum_coe_sort H (fun e => ∑ m ∈ S,
            ((1 + dotR (v3R + fun i => (decodeD3 m i : ℝ)) (v3R + fun i => (decodeD3 e i : ℝ)) ^ 2 /
                (normSqR (v3R + fun i => (decodeD3 m i : ℝ)) * normSqR (v3R + fun i => (decodeD3 e i : ℝ)))) /
             (normSqR (v3R + fun i => (decodeD3 e i : ℝ)) / (963 / 100) - 9 / 8)) *
            hatSq ε (ohActZ g (decodeD3 m - decodeD3 e)))]
          refine Finset.sum_congr rfl fun e _ => ?_
          rw [Finset.sum_div]
          exact Finset.sum_congr rfl fun m _ => by ring
      _ = _ := Finset.sum_comm
  -- Term 3: `M_far` block ≤ `19 * varE` via `orthonormal_bessel` + `dotR_sq_le` + `bessel_variance`
  have hterm3 : ∑ r : Fin 6, ∑ n ∈ M_far,
      (∑ p : Fin 2, Complex.normSq (B_HS (v r) n p)) / (20 / (963 / 100) - 9 / 8) ≤
      19 * varE := by
    have hd_far : 0 < (20 : ℝ) / (963 / 100) - 9 / 8 := by norm_num
    rw [Finset.sum_comm]
    calc ∑ n ∈ M_far, ∑ r : Fin 6,
            (∑ p : Fin 2, Complex.normSq (B_HS (v r) n p)) / (20 / (963 / 100) - 9 / 8)
        = ∑ n ∈ M_far, (∑ r : Fin 6, ∑ p : Fin 2, Complex.normSq (B_HS (v r) n p)) /
            (20 / (963 / 100) - 9 / 8) :=
          Finset.sum_congr rfl fun n _ => (Finset.sum_div _ _ _).symm
      _ ≤ ∑ n ∈ M_far, (∑ m : S, 2 * Complex.normSq (fourierCoeff ε (n - modeOf g m.val))) /
            (20 / (963 / 100) - 9 / 8) := by
          refine Finset.sum_le_sum fun n _ => div_le_div_of_nonneg_right ?_ hd_far.le
          refine le_trans (hB_bessel n) (Finset.sum_le_sum fun m _ => ?_)
          refine mul_le_mul_of_nonneg_right ?_ (Complex.normSq_nonneg _)
          have hpos_prod : 0 < normSqR (qVec k n) * normSqR (qVec k (modeOf g m.val)) :=
            mul_pos ((normSqR_pos_iff _).mpr (hnz _)) ((normSqR_pos_iff _).mpr (hnz _))
          have hdiv1 : dotR (qVec k n) (qVec k (modeOf g m.val)) ^ 2 /
              (normSqR (qVec k n) * normSqR (qVec k (modeOf g m.val))) ≤ 1 := by
            rw [div_le_one hpos_prod]
            exact dotR_sq_le _ _
          linarith
      _ = (2 / (20 / (963 / 100) - 9 / 8)) *
            ∑ m : S, ∑ n ∈ M_far, Complex.normSq (fourierCoeff ε (n - modeOf g m.val)) := by
          rw [← Finset.sum_div, Finset.sum_comm]
          have h2 : ∑ m : S, ∑ n ∈ M_far, 2 * Complex.normSq (fourierCoeff ε (n - modeOf g m.val)) =
              2 * ∑ m : S, ∑ n ∈ M_far, Complex.normSq (fourierCoeff ε (n - modeOf g m.val)) := by
            rw [Finset.mul_sum]; exact Finset.sum_congr rfl fun m _ => (Finset.mul_sum _ _ _).symm
          rw [h2]; ring
      _ ≤ (2 / (20 / (963 / 100) - 9 / 8)) * ∑ _m : S, varE := by
          refine mul_le_mul_of_nonneg_left (Finset.sum_le_sum fun m _ => ?_) (by norm_num)
          let Fm : Finset Mode := M_far.image (fun n => n - modeOf g m.val)
          have hinj_sub : Set.InjOn (fun n : Mode => n - modeOf g m.val) (M_far : Set Mode) :=
            fun n1 _ n2 _ heq => sub_left_inj.mp heq
          have h0_not : (0 : Mode) ∉ Fm := by
            intro h0
            rcases Finset.mem_image.mp h0 with ⟨n, hn, hsub0⟩
            have heq : n = modeOf g m.val := sub_eq_zero.mp hsub0
            have hnot := (Finset.mem_sdiff.mp hn).2
            exact hnot (Finset.mem_union_left _ (Finset.mem_union_left _
              (heq ▸ Finset.mem_image_of_mem (modeOf g) m.property)))
          have hsum_Fm : ∑ n ∈ M_far, Complex.normSq (fourierCoeff ε (n - modeOf g m.val)) =
              ∑ d ∈ Fm, Complex.normSq (fourierCoeff ε d) :=
            (Finset.sum_image (f := fun d => Complex.normSq (fourierCoeff ε d)) hinj_sub).symm
          rw [hsum_Fm]
          exact bessel_variance hε_meas hε_bdd Fm h0_not
      _ ≤ 19 * varE := by
          rw [Finset.sum_const, Finset.card_univ, Fintype.card_coe, hS_card, nsmul_eq_mul]
          have hvarE_nn : 0 ≤ varE := integral_nonneg fun _ => sq_nonneg _
          nlinarith
  linarith

/-- Side 2 main bound: `(1067/100) / lower ^ 2 ≤ ε₀ + (27/60)*(1/16) + (45/6)*(1/256)`. -/
lemma lower_bound_v3 {ε : Coordinates → ℝ}
    (hε : PermittivityWithin ε (9 / 8))
    {lower upper : ℝ} (hlo : 0 < lower) (hlu : lower < upper)
    (hlo_lt : lower ^ 2 < 963 / 100)
    (hbands : ∀ k ∈ reciprocalCell, bandFrequency ε 136 k ≤ lower ∧ upper ≤ bandFrequency ε 137 k) :
    (1067 / 100 : ℝ) / lower ^ 2 ≤ (∫ x in unitCell, ε x) +
      (27 / 60 : ℝ) * (1 / 16) + (45 / 6 : ℝ) * (1 / 256) := by
  set ε0 : ℝ := ∫ x in unitCell, ε x
  set varE : ℝ := ∫ x in unitCell, (ε x - ε0) ^ 2
  set RHS : ℝ := ε0 + (27 / 60 : ℝ) * (1 / 16) + (45 / 6 : ℝ) * (1 / 256) with hRHS_def
  have hstats := permittivity_nine_eighths_stats hε
  have hε0_ge1 : 1 ≤ ε0 := hstats.2.2.1.1
  have hvarE_le : varE ≤ 1 / 256 := hstats.2.2.2.2.2.1
  have hRHS_pos : 0 < RHS := by linarith [hRHS_def]
  have hB_card : below3N.toFinset.card = 65 := by
    rw [List.toFinset_card_of_nodup partB_lists_ok.2.2.2.2.1, partB_lists_ok.2.2.2.2.2.1]
  have hS_card : S3N.toFinset.card = 9 := by
    rw [List.toFinset_card_of_nodup partB_lists_ok.2.2.2.2.2.2.1, partB_lists_ok.2.2.2.2.2.2.2.1]
  have hdisjBS : Disjoint below3N.toFinset S3N.toFinset := by
    rw [Finset.disjoint_left]
    intro e he1 he2
    have h1 := List.all_eq_true.mp below3_S3_H3_disj.1 e (List.mem_toFinset.mp he1)
    simp only [Bool.and_eq_true, Bool.not_eq_true', List.contains_eq_mem,
      decide_eq_false_iff_not] at h1
    exact h1.1 (List.mem_toFinset.mp he2)
  have hdisjBH : Disjoint below3N.toFinset H3N.toFinset := by
    rw [Finset.disjoint_left]
    intro e he1 he2
    have h1 := List.all_eq_true.mp below3_S3_H3_disj.1 e (List.mem_toFinset.mp he1)
    simp only [Bool.and_eq_true, Bool.not_eq_true', List.contains_eq_mem,
      decide_eq_false_iff_not] at h1
    exact h1.2 (List.mem_toFinset.mp he2)
  have hdisjSH : Disjoint S3N.toFinset H3N.toFinset := by
    rw [Finset.disjoint_left]
    intro e he1 he2
    have h1 := List.all_eq_true.mp below3_S3_H3_disj.2 e (List.mem_toFinset.mp he1)
    simp only [Bool.not_eq_true', List.contains_eq_mem, decide_eq_false_iff_not] at h1
    exact h1 (List.mem_toFinset.mp he2)
  have hB_even : ∀ e ∈ below3N.toFinset, (e.1 + e.2.1 + e.2.2) % 2 = 0 := by
    intro e he
    have h1 := List.all_eq_true.mp below3_S3_H3_ok.1 e (List.mem_toFinset.mp he)
    simp only [Bool.and_eq_true, beq_iff_eq] at h1; exact h1.1
  have hS_even : ∀ e ∈ S3N.toFinset, (e.1 + e.2.1 + e.2.2) % 2 = 0 := by
    intro e he
    have h1 := List.all_eq_true.mp below3_S3_H3_ok.2.1 e (List.mem_toFinset.mp he)
    simp only [Bool.and_eq_true, beq_iff_eq] at h1; exact h1.1
  have hS_norm : ∀ e ∈ S3N.toFinset, normSqR (v3R + fun i => (decodeD3 e i : ℝ)) = 1067 / 100 := by
    intro e he
    have h1 := List.all_eq_true.mp below3_S3_H3_ok.2.1 e (List.mem_toFinset.mp he)
    simp only [Bool.and_eq_true, beq_iff_eq] at h1
    have hcast := norm10Sq_cast e; rw [h1.2] at hcast; push_cast at hcast; linarith
  have hH_even : ∀ e ∈ H3N.toFinset, (e.1 + e.2.1 + e.2.2) % 2 = 0 := by
    intro e he
    have h1 := List.all_eq_true.mp below3_S3_H3_ok.2.2 e (List.mem_toFinset.mp he)
    simp only [Bool.and_eq_true, beq_iff_eq] at h1; exact h1.1.1
  have hH_norm : ∀ e ∈ H3N.toFinset, 1107 / 100 ≤ normSqR (v3R + fun i => (decodeD3 e i : ℝ)) := by
    intro e he
    have h1 := List.all_eq_true.mp below3_S3_H3_ok.2.2 e (List.mem_toFinset.mp he)
    simp only [Bool.and_eq_true, decide_eq_true_eq] at h1
    have hcast := norm10Sq_cast e
    have hgeR : (1107 : ℝ) ≤ ((norm10Sq e : ℕ) : ℝ) := by exact_mod_cast h1.1.2
    linarith
  -- Prove `(1067/100) / Λ' ≤ RHS` for every `Λ' ∈ (lower^2, 963/100]`
  have hfor_any : ∀ Λ' : ℝ, lower ^ 2 < Λ' → Λ' ≤ 963 / 100 → (1067 / 100 : ℝ) / Λ' ≤ RHS := by
    intro Λ' hgt hle963
    have hΛ'_pos : 0 < Λ' := lt_trans (sq_pos_of_pos hlo) hgt
    let hsSS (g : OhElem) : ℝ :=
      ∑ m ∈ S3N.toFinset, ∑ n ∈ S3N.toFinset,
        (if m ≠ n then
          (1 + dotR (v3R + fun i => (decodeD3 m i : ℝ)) (v3R + fun i => (decodeD3 n i : ℝ)) ^ 2 /
            (normSqR (v3R + fun i => (decodeD3 m i : ℝ)) * normSqR (v3R + fun i => (decodeD3 n i : ℝ))))
        else 0) * hatSq ε (ohActZ g (decodeD3 m - decodeD3 n))
    let tailSH (g : OhElem) : ℝ :=
      ∑ m ∈ S3N.toFinset, ∑ n ∈ H3N.toFinset,
        ((1 + dotR (v3R + fun i => (decodeD3 m i : ℝ)) (v3R + fun i => (decodeD3 n i : ℝ)) ^ 2 /
            (normSqR (v3R + fun i => (decodeD3 m i : ℝ)) * normSqR (v3R + fun i => (decodeD3 n i : ℝ)))) /
         (normSqR (v3R + fun i => (decodeD3 n i : ℝ)) / (963 / 100) - 9 / 8)) *
        hatSq ε (ohActZ g (decodeD3 m - decodeD3 n))
    have hper_g : ∀ g : OhElem,
        6 * ((1067 / 100 : ℝ) / Λ' - ε0) ≤ 2 * Real.sqrt (hsSS g) + tailSH g + 19 * varE := by
      intro g
      have hmin_lt : minMax ε (k3 g) 136 < Λ' :=
        lt_of_le_of_lt (gap_minMax_bounds hε hlo hlu hbands (qVec_k3_ne_zero g)).1 hgt
      exact side2_per_g hε hΛ'_pos hle963 g hmin_lt
        below3N.toFinset S3N.toFinset H3N.toFinset hB_card hS_card hdisjBS hdisjBH hdisjSH
        hB_even hS_even hS_norm hH_even hH_norm (mode_out_v3_gt_20 g)
    have hsum48 := Finset.sum_le_sum fun g (_ : g ∈ Finset.univ) => hper_g g
    simp only [Finset.sum_const, Finset.card_univ, ohCard, nsmul_eq_mul, Nat.cast_ofNat,
      Finset.sum_add_distrib, ← Finset.mul_sum] at hsum48
    have hhsSS_nn : ∀ g : OhElem, 0 ≤ hsSS g := by
      intro g
      refine Finset.sum_nonneg fun m _ => Finset.sum_nonneg fun n _ => mul_nonneg ?_ (hatSq_nonneg _ _)
      split_ifs
      · exact add_nonneg zero_le_one
          (div_nonneg (sq_nonneg _) (mul_nonneg (normSqR_nonneg _) (normSqR_nonneg _)))
      · exact le_rfl
    have hcs48 := sum_sqrt_le_sqrt_card_mul hhsSS_nn
    rw [ohCard] at hcs48
    have horbSS := orbit_bound_SS hε.2.1 hε.2.2
    have horbSH := orbit_bound_SH hε.2.1 hε.2.2
    have hsqrt_SS : ∑ g : OhElem, Real.sqrt (hsSS g) ≤ 48 * (27 / 20) * Real.sqrt varE := by
      calc ∑ g : OhElem, Real.sqrt (hsSS g)
          ≤ Real.sqrt (48 : ℝ) * Real.sqrt (∑ g : OhElem, hsSS g) := by simpa using hcs48
        _ ≤ Real.sqrt (48 : ℝ) * Real.sqrt (48 * (729 / 400) * varE) :=
            mul_le_mul_of_nonneg_left (Real.sqrt_le_sqrt horbSS) (Real.sqrt_nonneg _)
        _ = 48 * (27 / 20) * Real.sqrt varE := by
            rw [show (48 * (729 / 400) * varE : ℝ) = (48 : ℝ) * ((27 / 20 : ℝ) ^ 2 * varE) by ring,
              Real.sqrt_mul (by norm_num : (0 : ℝ) ≤ 48),
              Real.sqrt_mul (by norm_num : (0 : ℝ) ≤ (27 / 20 : ℝ) ^ 2),
              Real.sqrt_sq (by norm_num : (0 : ℝ) ≤ 27 / 20)]
            have h48 : Real.sqrt (48 : ℝ) * Real.sqrt (48 : ℝ) = 48 := Real.mul_self_sqrt (by norm_num)
            calc Real.sqrt 48 * (Real.sqrt 48 * (27 / 20 * Real.sqrt varE))
                = (Real.sqrt 48 * Real.sqrt 48) * (27 / 20 * Real.sqrt varE) := by ring
              _ = 48 * (27 / 20) * Real.sqrt varE := by rw [h48]; ring
    have htail_le : ∑ g : OhElem, tailSH g ≤ 48 * 26 * varE := horbSH
    have hsqrt_varE : Real.sqrt varE ≤ 1 / 16 := by
      rw [show (1 / 16 : ℝ) = Real.sqrt (1 / 256) by
        rw [show (1 / 256 : ℝ) = (1 / 16) ^ 2 by norm_num, Real.sqrt_sq (by norm_num)]]
      exact Real.sqrt_le_sqrt hvarE_le
    linarith [hRHS_def, hsum48, hsqrt_SS, hsqrt_varE, htail_le, hvarE_le]
  -- Let `Λ' ↓ lower ^ 2` by contradiction!
  by_contra hgt_goal
  push Not at hgt_goal
  have hlo2_pos : 0 < lower ^ 2 := sq_pos_of_pos hlo
  have hlo2_lt_quot : lower ^ 2 < (1067 / 100 : ℝ) / RHS := by
    rw [lt_div_iff₀ hRHS_pos]
    have := (lt_div_iff₀ hlo2_pos).mp hgt_goal
    linarith
  set Λ' : ℝ := (lower ^ 2 + min (963 / 100) ((1067 / 100 : ℝ) / RHS)) / 2 with hΛ'_def
  have hmin_gt : lower ^ 2 < min (963 / 100) ((1067 / 100 : ℝ) / RHS) :=
    lt_min hlo_lt hlo2_lt_quot
  have hΛ'_gt : lower ^ 2 < Λ' := by linarith [hΛ'_def]
  have hΛ'_le : Λ' ≤ 963 / 100 := by
    have : min (963 / 100) ((1067 / 100 : ℝ) / RHS) ≤ 963 / 100 := min_le_left _ _
    linarith [hΛ'_def]
  have hΛ'_lt_quot : Λ' < (1067 / 100 : ℝ) / RHS := by
    have : min (963 / 100) ((1067 / 100 : ℝ) / RHS) ≤ (1067 / 100 : ℝ) / RHS := min_le_right _ _
    linarith [hΛ'_def]
  have hbound := hfor_any Λ' hΛ'_gt hΛ'_le
  have hΛ'_pos : 0 < Λ' := lt_trans hlo2_pos hΛ'_gt
  have h1 : (1067 / 100 : ℝ) ≤ RHS * Λ' := by
    have := (div_le_iff₀ hΛ'_pos).mp hbound; linarith
  have h2 : RHS * Λ' < 1067 / 100 := by
    have := (lt_div_iff₀ hRHS_pos).mp hΛ'_lt_quot; linarith
  linarith

/-!
## Section 6.3D: Part B Main Contradiction (`PermittivityWithin ε (9/8) → HasCompleteGap ε → False`)
-/

theorem partB_no_gap_nine_eighths {ε : Coordinates → ℝ}
    (hε : PermittivityWithin ε (9 / 8)) (hgap : HasCompleteGap ε) : False := by
  rcases hgap with ⟨lower, upper, hlo, hlu, hratio, hbands⟩
  obtain ⟨hratio_sq, _, _, hup_ge, hlo_lt⟩ := trivial_gap_bounds hε hlo hlu hratio hbands
  have hside1 := upper_bound_v2 hε hlo hlu hup_ge hbands
  have hside2 := lower_bound_v3 hε hlo hlu hlo_lt hbands
  have hstats := permittivity_nine_eighths_stats hε
  set ε0 : ℝ := ∫ x in unitCell, ε x
  set w0 : ℝ := ∫ x in unitCell, (ε x)⁻¹
  have hε0_le : ε0 ≤ 9 / 8 := hstats.2.2.1.2
  have hw0_le : w0 ≤ 1 := hstats.2.2.2.1.2
  have hw0_nn : 0 ≤ w0 := by linarith [hstats.2.2.2.1.1]
  have hε0_nn : 0 ≤ ε0 := by linarith [hstats.2.2.1.1]
  have hkant : w0 * ε0 ≤ 289 / 288 := hstats.2.2.2.2.1
  set dU : ℝ := (16 / 3 : ℝ) * (1 / 18) + (154 / 6 : ℝ) * (1 / 324) with hdU_def
  set dL : ℝ := (27 / 60 : ℝ) * (1 / 16) + (45 / 6 : ℝ) * (1 / 256) with hdL_def
  have hside1' : upper ^ 2 ≤ (242 / 25 : ℝ) * w0 + dU := by linarith [hside1, hdU_def]
  have hside2' : (1067 / 100 : ℝ) / lower ^ 2 ≤ ε0 + dL := by linarith [hside2, hdL_def]
  have hprod_lb : (1067 / 100 : ℝ) * (2003 / 1997 : ℝ) ^ 2 ≤
      upper ^ 2 * ((1067 / 100 : ℝ) / lower ^ 2) := by
    have hlo2_pos : 0 < lower ^ 2 := sq_pos_of_pos hlo
    rw [mul_div_assoc', le_div_iff₀ hlo2_pos]
    linarith [mul_le_mul_of_nonneg_left hratio_sq (by norm_num : (0 : ℝ) ≤ 1067 / 100)]
  have hprod_ub : upper ^ 2 * ((1067 / 100 : ℝ) / lower ^ 2) ≤
      ((242 / 25 : ℝ) * w0 + dU) * (ε0 + dL) :=
    mul_le_mul hside1' hside2' (div_nonneg (by norm_num) (sq_nonneg _)) (by linarith [hw0_nn, hdU_def])
  have hkant_ub : ((242 / 25 : ℝ) * w0 + dU) * (ε0 + dL) ≤
      (242 / 25 : ℝ) * (289 / 288) + (242 / 25 : ℝ) * dL + (9 / 8 : ℝ) * dU + dU * dL := by
    have h1 : (242 / 25 : ℝ) * (w0 * ε0) ≤ (242 / 25 : ℝ) * (289 / 288) := by nlinarith
    have h2 : (242 / 25 : ℝ) * w0 * dL ≤ (242 / 25 : ℝ) * 1 * dL := by nlinarith
    have h3 : dU * ε0 ≤ dU * (9 / 8) := by nlinarith
    nlinarith
  have hcontra : (242 / 25 : ℝ) * (289 / 288) + (242 / 25 : ℝ) * dL + (9 / 8 : ℝ) * dU + dU * dL <
      (1067 / 100 : ℝ) * (2003 / 1997 : ℝ) ^ 2 := by
    norm_num [dU, dL]
  linarith


end PC001936Proof

open PC001936 in
theorem bcc136_sharper_contrast :
    ∃ bound : ℝ, emptyLatticeBound < bound ∧
      ∀ (ε : Coordinates → ℝ) (c : ℝ), PermittivityWithin ε c →
        HasCompleteGap ε → bound ≤ Real.sqrt c := by
  refine ⟨Real.sqrt (9 / 8), PC001936Proof.emptyLatticeBound_lt_sqrt_nine_eighths, ?_⟩
  intro ε c hε hgap
  refine Real.sqrt_le_sqrt ?_
  by_contra hlt
  push Not at hlt
  have hε98 : PermittivityWithin ε (9 / 8) := by
    refine ⟨by norm_num, hε.2.1, ?_⟩
    filter_upwards [hε.2.2] with x ⟨h1, h2⟩
    exact ⟨h1, le_trans h2 hlt.le⟩
  exact PC001936Proof.partB_no_gap_nine_eighths hε98 hgap
