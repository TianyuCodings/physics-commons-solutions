import Mathlib

open Function Set

namespace PC001578

abbrev Plane := ℝ × ℝ

/-- The polynomial coefficients in ascending order of powers, and the Jacobians. -/
abbrev Coefficients {k : ℕ} (degrees : Fin k → ℕ) :=
  (∀ i : Fin k, Fin (degrees i + 1) → ℝ) × (Fin k → ℝ)

/-- Fixed degrees and the absolute Jacobian of the composition. -/
def IsConservative {k : ℕ} {degrees : Fin k → ℕ} (p : Coefficients degrees) : Prop :=
  (∀ i, p.1 i (Fin.last (degrees i)) ≠ 0) ∧
    (∀ i, p.2 i ≠ 0) ∧ |∏ i : Fin k, p.2 i| = 1

abbrev ConservativeCoefficients {k : ℕ} (degrees : Fin k → ℕ) :=
  {p : Coefficients degrees // IsConservative p}

def factor {k : ℕ} {degrees : Fin k → ℕ}
    (p : Coefficients degrees) (i : Fin k) (z : Plane) : Plane :=
  ((∑ m : Fin (degrees i + 1), p.1 i m * z.1 ^ (m : ℕ)) - p.2 i * z.2, z.1)

/-- Compose the factors with the lowest index on the outside. -/
def henon {k : ℕ} {degrees : Fin k → ℕ}
    (p : ConservativeCoefficients degrees) (z : Plane) : Plane :=
  (List.finRange k).foldr (fun i w => factor p.val i w) z

abbrev OpenAnnulus := {z : Plane // 1 < z.1 ^ 2 + z.2 ^ 2 ∧ z.1 ^ 2 + z.2 ^ 2 < 4}

def HasAnnularRotationDomain (f : Plane → Plane) : Prop :=
  ∃ A : Set Plane, IsOpen A ∧ Nonempty (OpenAnnulus ≃ₜ ↥A) ∧ f '' A = A ∧
    ∀ z ∈ A, ∀ n : ℕ, 0 < n → f^[n] z ≠ z

private abbrev cubicDegrees : Fin 1 → ℕ := fun _ => 3

private def goodCubicSet : Set (ConservativeCoefficients cubicDegrees) :=
  {p | 0 < p.val.2 0 ∧ 0 < p.val.1 0 3 ∧
    (p.val.1 0 2) ^ 2 < 3 * p.val.1 0 3 * (p.val.1 0 1 - 2)}

private lemma isOpen_goodCubicSet : IsOpen goodCubicSet := by
  have hb : Continuous (fun p : ConservativeCoefficients cubicDegrees => p.val.2 0) :=
    (continuous_apply 0).comp (continuous_snd.comp continuous_subtype_val)
  have ha : ∀ m : Fin 4, Continuous (fun p : ConservativeCoefficients cubicDegrees => p.val.1 0 m) :=
    fun m => (continuous_apply m).comp ((continuous_apply 0).comp (continuous_fst.comp continuous_subtype_val))
  have h1 : IsOpen {p : ConservativeCoefficients cubicDegrees | 0 < p.val.2 0} :=
    isOpen_lt continuous_const hb
  have h2 : IsOpen {p : ConservativeCoefficients cubicDegrees | 0 < p.val.1 0 3} :=
    isOpen_lt continuous_const (ha 3)
  have h3 : IsOpen {p : ConservativeCoefficients cubicDegrees |
      (p.val.1 0 2) ^ 2 < 3 * p.val.1 0 3 * (p.val.1 0 1 - 2)} :=
    isOpen_lt ((ha 2).pow 2)
      ((continuous_const.mul (ha 3)).mul ((ha 1).sub continuous_const))
  exact h1.inter (h2.inter h3)

private lemma nonempty_goodCubicSet : goodCubicSet.Nonempty := by
  let coeff : Coefficients cubicDegrees :=
    (fun _ m =>
      match m with
      | ⟨0, _⟩ => 0
      | ⟨1, _⟩ => 3
      | ⟨2, _⟩ => 0
      | ⟨3, _⟩ => 1,
     fun _ => 1)
  have hcons : IsConservative coeff := by
    refine ⟨?_, ?_, ?_⟩
    · intro i
      change (1 : ℝ) ≠ 0
      norm_num
    · intro i
      change (1 : ℝ) ≠ 0
      norm_num
    · simp [coeff]
  refine ⟨⟨coeff, hcons⟩, ?_⟩
  refine ⟨?_, ?_, ?_⟩
  · change (0 : ℝ) < 1; norm_num
  · change (0 : ℝ) < 1; norm_num
  · change (0 : ℝ) ^ 2 < 3 * 1 * (3 - 2); norm_num

private lemma jacobian_eq_one {p : ConservativeCoefficients cubicDegrees}
    (hp : p ∈ goodCubicSet) : p.val.2 0 = 1 := by
  have habs : |p.val.2 0| = 1 := by
    simpa [Fin.prod_univ_one] using p.property.2.2
  have hpos : 0 < p.val.2 0 := hp.1
  rwa [abs_of_pos hpos] at habs

private def cubicPoly (p : ConservativeCoefficients cubicDegrees) (x : ℝ) : ℝ :=
  p.val.1 0 3 * x ^ 3 + p.val.1 0 2 * x ^ 2 + p.val.1 0 1 * x + p.val.1 0 0

private lemma henon_cubic_eq {p : ConservativeCoefficients cubicDegrees}
    (hp : p ∈ goodCubicSet) (z : Plane) :
    henon p z = (cubicPoly p z.1 - z.2, z.1) := by
  have hb : p.val.2 0 = 1 := jacobian_eq_one hp
  have hfold : henon p z = factor p.val 0 z := by
    simp [henon, List.finRange_succ]
  rw [hfold]
  unfold factor cubicPoly
  rw [Fin.sum_univ_four, hb]
  ext
  · simp
    ring
  · rfl

private lemma exists_cubic_fixed_point {p : ConservativeCoefficients cubicDegrees}
    (hp : p ∈ goodCubicSet) : ∃ x₀ : ℝ, cubicPoly p x₀ - 2 * x₀ = 0 := by
  set a0 := p.val.1 0 0
  set a1 := p.val.1 0 1
  set a2 := p.val.1 0 2
  set a3 := p.val.1 0 3
  have ha3 : 0 < a3 := hp.2.1
  let g : ℝ → ℝ := fun x => cubicPoly p x - 2 * x
  have hg_cont : Continuous g := by
    unfold g cubicPoly
    fun_prop
  set M : ℝ := 1 + (|a2| + |a1 - 2| + |a0|) / a3
  have hM1 : 1 ≤ M := by
    have hnum : 0 ≤ |a2| + |a1 - 2| + |a0| := by positivity
    have hdiv : 0 ≤ (|a2| + |a1 - 2| + |a0|) / a3 := div_nonneg hnum ha3.le
    linarith
  have ha3M : a3 * M = a3 + |a2| + |a1 - 2| + |a0| := by
    dsimp only [M]
    field_simp [ha3.ne']
    ring
  have hM_sq_ge_M : M ≤ M ^ 2 := by nlinarith
  have hM_sq_ge_one : 1 ≤ M ^ 2 := by nlinarith
  have h_a2_lo : -|a2| ≤ a2 := neg_abs_le a2
  have h_a2_hi : a2 ≤ |a2| := le_abs_self a2
  have h_a1_lo : -|a1 - 2| ≤ a1 - 2 := neg_abs_le (a1 - 2)
  have h_a1_hi : a1 - 2 ≤ |a1 - 2| := le_abs_self (a1 - 2)
  have h_a0_lo : -|a0| ≤ a0 := neg_abs_le a0
  have h_a0_hi : a0 ≤ |a0| := le_abs_self a0
  have hg_pos : 0 ≤ g M := by
    have h1 : g M = (a3 * M) * M ^ 2 + a2 * M ^ 2 + (a1 - 2) * M + a0 := by
      dsimp only [g, cubicPoly]
      ring
    rw [h1, ha3M]
    nlinarith [abs_nonneg a2, abs_nonneg (a1 - 2), abs_nonneg a0]
  have hg_neg : g (-M) ≤ 0 := by
    have h1 : g (-M) = -((a3 * M) * M ^ 2) + a2 * M ^ 2 - (a1 - 2) * M + a0 := by
      dsimp only [g, cubicPoly]
      ring
    rw [h1, ha3M]
    nlinarith [abs_nonneg a2, abs_nonneg (a1 - 2), abs_nonneg a0]
  have hmem : (0 : ℝ) ∈ g '' Icc (-M) M :=
    intermediate_value_Icc (by linarith) hg_cont.continuousOn ⟨hg_neg, hg_pos⟩
  rcases hmem with ⟨x₀, _, hx₀⟩
  exact ⟨x₀, hx₀⟩

private lemma cubic_unique_periodic {p : ConservativeCoefficients cubicDegrees}
    (hp : p ∈ goodCubicSet) {x₀ : ℝ} (hx₀ : cubicPoly p x₀ - 2 * x₀ = 0)
    {z : Plane} {n : ℕ} (hn : 0 < n) (hper : (henon p)^[n] z = z) :
    z = (x₀, x₀) := by
  set a0 := p.val.1 0 0
  set a1 := p.val.1 0 1
  set a2 := p.val.1 0 2
  set a3 := p.val.1 0 3
  have ha3 : 0 < a3 := hp.2.1
  have hdisc : a2 ^ 2 < 3 * a3 * (a1 - 2) := hp.2.2
  let x : ℕ → ℝ := fun j => ((henon p)^[j] z).1
  let y : ℕ → ℝ := fun j => ((henon p)^[j] z).2
  let u : ℕ → ℝ := fun j => x j - x₀
  let Q : ℝ → ℝ := fun t =>
    a3 * t ^ 2 + (3 * a3 * x₀ + a2) * t + (3 * a3 * x₀ ^ 2 + 2 * a2 * x₀ + a1 - 2)
  have hQ_pos : ∀ t : ℝ, 0 < Q t := by
    intro t
    have hident :
        12 * a3 * Q t =
          3 * (2 * a3 * t + 3 * a3 * x₀ + a2) ^ 2 +
          (3 * a3 * x₀ + a2) ^ 2 +
          4 * (3 * a3 * (a1 - 2) - a2 ^ 2) := by
      dsimp only [Q]
      ring
    have h12 : 0 < 12 * a3 * Q t := by
      rw [hident]
      nlinarith [sq_nonneg (2 * a3 * t + 3 * a3 * x₀ + a2), sq_nonneg (3 * a3 * x₀ + a2)]
    nlinarith
  have hstep_x : ∀ j : ℕ, x (j + 1) = cubicPoly p (x j) - y j := by
    intro j
    change ((henon p)^[j + 1] z).1 = cubicPoly p (x j) - y j
    rw [Function.iterate_succ_apply', henon_cubic_eq hp]
  have hstep_y : ∀ j : ℕ, y (j + 1) = x j := by
    intro j
    change ((henon p)^[j + 1] z).2 = x j
    rw [Function.iterate_succ_apply', henon_cubic_eq hp]
  have hrec : ∀ j : ℕ, u (j + 2) + u j - 2 * u (j + 1) = u (j + 1) * Q (u (j + 1)) := by
    intro j
    have hx2 : x (j + 2) + x j = cubicPoly p (x (j + 1)) := by
      have h1 := hstep_x (j + 1)
      have h2 := hstep_y j
      linarith
    have hdiff :
        u (j + 2) + u j - 2 * u (j + 1) =
          (cubicPoly p (x (j + 1)) - 2 * x (j + 1)) - (cubicPoly p x₀ - 2 * x₀) := by
      dsimp only [u]
      linarith
    rw [hdiff]
    have hx1_eq : x (j + 1) = x₀ + u (j + 1) := by dsimp only [u]; ring
    rw [hx1_eq]
    dsimp only [cubicPoly, Q]
    ring
  have hper_x : ∀ j : ℕ, x (j + n) = x j := by
    intro j
    dsimp only [x]
    rw [Function.iterate_add_apply, hper]
  have hper_u : ∀ j : ℕ, u (j + n) = u j := by
    intro j
    dsimp only [u]
    rw [hper_x j]
  let F : ℕ → ℝ := fun j => u j * (u (j + 1) - u j)
  have hterm : ∀ j : ℕ,
      u (j + 1) ^ 2 * Q (u (j + 1)) = (F (j + 1) - F j) - (u (j + 1) - u j) ^ 2 := by
    intro j
    have h1 := congrArg (fun t => u (j + 1) * t) (hrec j)
    have h2 :
        u (j + 1) * (u (j + 2) + u j - 2 * u (j + 1)) =
          (F (j + 1) - F j) - (u (j + 1) - u j) ^ 2 := by
      dsimp only [F]
      ring
    linarith
  have hsum_eq :
      ∑ j ∈ Finset.range n, u (j + 1) ^ 2 * Q (u (j + 1)) =
        - ∑ j ∈ Finset.range n, (u (j + 1) - u j) ^ 2 := by
    calc
      ∑ j ∈ Finset.range n, u (j + 1) ^ 2 * Q (u (j + 1))
          = ∑ j ∈ Finset.range n, ((F (j + 1) - F j) - (u (j + 1) - u j) ^ 2) := by
              refine Finset.sum_congr rfl ?_
              intro j _
              exact hterm j
      _ = (∑ j ∈ Finset.range n, (F (j + 1) - F j)) -
            ∑ j ∈ Finset.range n, (u (j + 1) - u j) ^ 2 := by
              rw [Finset.sum_sub_distrib]
      _ = (F n - F 0) - ∑ j ∈ Finset.range n, (u (j + 1) - u j) ^ 2 := by
              rw [Finset.sum_range_sub]
      _ = - ∑ j ∈ Finset.range n, (u (j + 1) - u j) ^ 2 := by
              have hFn : F n = F 0 := by
                dsimp only [F]
                have h0 : u n = u 0 := by simpa using hper_u 0
                have h1 : u (n + 1) = u 1 := by
                  have := hper_u 1
                  simpa [Nat.add_comm] using this
                rw [h0, h1]
              rw [hFn]
              ring
  have hnonneg : ∀ j ∈ Finset.range n, 0 ≤ u (j + 1) ^ 2 * Q (u (j + 1)) := by
    intro j _
    exact mul_nonneg (sq_nonneg _) (hQ_pos _).le
  have hsum_le : ∑ j ∈ Finset.range n, u (j + 1) ^ 2 * Q (u (j + 1)) ≤ 0 := by
    rw [hsum_eq]
    have hsq : 0 ≤ ∑ j ∈ Finset.range n, (u (j + 1) - u j) ^ 2 :=
      Finset.sum_nonneg fun j _ => sq_nonneg _
    linarith
  have hsum_zero : ∑ j ∈ Finset.range n, u (j + 1) ^ 2 * Q (u (j + 1)) = 0 :=
    le_antisymm hsum_le (Finset.sum_nonneg hnonneg)
  have hu_succ_zero : ∀ j < n, u (j + 1) = 0 := by
    intro j hj
    have hterm0 : u (j + 1) ^ 2 * Q (u (j + 1)) = 0 :=
      (Finset.sum_eq_zero_iff_of_nonneg hnonneg).mp hsum_zero j (Finset.mem_range.mpr hj)
    rcases mul_eq_zero.mp hterm0 with hsq | hq
    · exact sq_eq_zero_iff.mp hsq
    · exact absurd hq (hQ_pos _).ne'
  have hu_le_zero : ∀ k ≤ n, u k = 0 := by
    intro k hk
    rcases Nat.eq_zero_or_pos k with rfl | hkpos
    · have h0 : u 0 = u n := (by simpa using hper_u 0 : u n = u 0).symm
      rw [h0]
      have hn1 : n - 1 + 1 = n := Nat.sub_add_cancel hn
      rw [← hn1]
      exact hu_succ_zero (n - 1) (Nat.sub_lt hn Nat.zero_lt_one)
    · have hk1 : k - 1 + 1 = k := Nat.sub_add_cancel hkpos
      rw [← hk1]
      exact hu_succ_zero (k - 1) (by omega)
  have hz1 : z.1 = x₀ := by
    have h0 : u 0 = 0 := hu_le_zero 0 (Nat.zero_le n)
    dsimp only [u, x] at h0
    simp only [Function.iterate_zero, id_eq] at h0
    linarith
  have hz2 : z.2 = x₀ := by
    have hyn : y n = z.2 := by
      dsimp only [y]
      rw [hper]
    have hyn' : y n = x (n - 1) := by
      have hn1 : n - 1 + 1 = n := Nat.sub_add_cancel hn
      rw [← hn1]
      exact hstep_y (n - 1)
    have hun1 : u (n - 1) = 0 := hu_le_zero (n - 1) (Nat.sub_le n 1)
    dsimp only [u] at hun1
    linarith
  exact Prod.ext hz1 hz2

private abbrev complOrigin : Set Plane := ({((0 : ℝ), (0 : ℝ))} : Set Plane)ᶜ

private lemma norm_sq_pos_of_mem_complOrigin (w : ↥complOrigin) :
    0 < w.1.1 ^ 2 + w.1.2 ^ 2 := by
  by_contra hle
  push Not at hle
  have h0 : w.1.1 ^ 2 + w.1.2 ^ 2 = 0 := le_antisymm hle (by positivity)
  have hw1 : w.1.1 = 0 := by nlinarith [sq_nonneg w.1.1, sq_nonneg w.1.2]
  have hw2 : w.1.2 = 0 := by nlinarith [sq_nonneg w.1.1, sq_nonneg w.1.2]
  exact w.2 (Prod.ext hw1 hw2)

private noncomputable def openAnnulusHomeoComplZero :
    OpenAnnulus ≃ₜ ↥complOrigin where
  toFun z :=
    let r := Real.sqrt (z.1.1 ^ 2 + z.1.2 ^ 2)
    let c := (r - 1) / ((2 - r) * r)
    ⟨(c * z.1.1, c * z.1.2), by
      have hsq : z.1.1 ^ 2 + z.1.2 ^ 2 = r ^ 2 :=
        (Real.sq_sqrt (by positivity)).symm
      have hr0 : 0 ≤ r := Real.sqrt_nonneg _
      have hr1 : 1 < r := by nlinarith [z.2.1]
      have hr2 : r < 2 := by nlinarith [z.2.2]
      have hc : 0 < c := by
        dsimp only [c]
        positivity
      intro heq
      have h1 : c * z.1.1 = 0 := congrArg Prod.fst heq
      have h2 : c * z.1.2 = 0 := congrArg Prod.snd heq
      have hz1 : z.1.1 = 0 := (mul_eq_zero.mp h1).resolve_left hc.ne'
      have hz2 : z.1.2 = 0 := (mul_eq_zero.mp h2).resolve_left hc.ne'
      have : z.1.1 ^ 2 + z.1.2 ^ 2 = 0 := by simp [hz1, hz2]
      linarith [z.2.1]⟩
  invFun w :=
    let s := Real.sqrt (w.1.1 ^ 2 + w.1.2 ^ 2)
    let d := (2 * s + 1) / ((s + 1) * s)
    ⟨(d * w.1.1, d * w.1.2), by
      have hne : 0 < w.1.1 ^ 2 + w.1.2 ^ 2 := norm_sq_pos_of_mem_complOrigin w
      have hs : 0 < s := Real.sqrt_pos.mpr hne
      have hsq : w.1.1 ^ 2 + w.1.2 ^ 2 = s ^ 2 := (Real.sq_sqrt hne.le).symm
      have hnorm : (d * w.1.1) ^ 2 + (d * w.1.2) ^ 2 = ((2 * s + 1) / (s + 1)) ^ 2 := by
        calc
          (d * w.1.1) ^ 2 + (d * w.1.2) ^ 2 = d ^ 2 * (w.1.1 ^ 2 + w.1.2 ^ 2) := by ring
          _ = d ^ 2 * s ^ 2 := by rw [hsq]
          _ = ((2 * s + 1) / (s + 1)) ^ 2 := by
              dsimp only [d]
              field_simp [hs.ne', (show s + 1 ≠ 0 by linarith)]
      rw [hnorm]
      have hgt1 : 1 < (2 * s + 1) / (s + 1) := by
        rw [one_lt_div (by linarith)]
        linarith
      have hlt2 : (2 * s + 1) / (s + 1) < 2 := by
        rw [div_lt_iff₀ (by linarith)]
        linarith
      constructor <;> nlinarith⟩
  left_inv z := by
    apply Subtype.ext
    dsimp only
    set r := Real.sqrt (z.1.1 ^ 2 + z.1.2 ^ 2)
    set c := (r - 1) / ((2 - r) * r)
    have hsq : z.1.1 ^ 2 + z.1.2 ^ 2 = r ^ 2 := (Real.sq_sqrt (by positivity)).symm
    have hr0 : 0 ≤ r := Real.sqrt_nonneg _
    have hr1 : 1 < r := by nlinarith [z.2.1]
    have hr2 : r < 2 := by nlinarith [z.2.2]
    have h2r : 0 < 2 - r := by linarith
    have hr_pos : 0 < r := by linarith
    have hnorm : (c * z.1.1) ^ 2 + (c * z.1.2) ^ 2 = ((r - 1) / (2 - r)) ^ 2 := by
      calc
        (c * z.1.1) ^ 2 + (c * z.1.2) ^ 2 = c ^ 2 * (z.1.1 ^ 2 + z.1.2 ^ 2) := by ring
        _ = c ^ 2 * r ^ 2 := by rw [hsq]
        _ = ((r - 1) / (2 - r)) ^ 2 := by
            dsimp only [c]
            field_simp [hr_pos.ne', h2r.ne']
    have hs_eq : Real.sqrt ((c * z.1.1) ^ 2 + (c * z.1.2) ^ 2) = (r - 1) / (2 - r) := by
      rw [hnorm, Real.sqrt_sq (by positivity)]
    rw [hs_eq]
    have hdc : ((2 * ((r - 1) / (2 - r)) + 1) / (((r - 1) / (2 - r) + 1) * ((r - 1) / (2 - r)))) * c = 1 := by
      dsimp only [c]
      have hrm1 : r - 1 ≠ 0 := by linarith
      field_simp [h2r.ne', hr_pos.ne', hrm1]
      ring
    ext
    · change _ * (c * z.1.1) = z.1.1
      rw [← mul_assoc, hdc, one_mul]
    · change _ * (c * z.1.2) = z.1.2
      rw [← mul_assoc, hdc, one_mul]
  right_inv w := by
    apply Subtype.ext
    dsimp only
    set s := Real.sqrt (w.1.1 ^ 2 + w.1.2 ^ 2)
    set d := (2 * s + 1) / ((s + 1) * s)
    have hne : 0 < w.1.1 ^ 2 + w.1.2 ^ 2 := norm_sq_pos_of_mem_complOrigin w
    have hs : 0 < s := Real.sqrt_pos.mpr hne
    have hsq : w.1.1 ^ 2 + w.1.2 ^ 2 = s ^ 2 := (Real.sq_sqrt hne.le).symm
    have hnorm : (d * w.1.1) ^ 2 + (d * w.1.2) ^ 2 = ((2 * s + 1) / (s + 1)) ^ 2 := by
      calc
        (d * w.1.1) ^ 2 + (d * w.1.2) ^ 2 = d ^ 2 * (w.1.1 ^ 2 + w.1.2 ^ 2) := by ring
        _ = d ^ 2 * s ^ 2 := by rw [hsq]
        _ = ((2 * s + 1) / (s + 1)) ^ 2 := by
            dsimp only [d]
            field_simp [hs.ne', (show s + 1 ≠ 0 by linarith)]
    have hr_eq : Real.sqrt ((d * w.1.1) ^ 2 + (d * w.1.2) ^ 2) = (2 * s + 1) / (s + 1) := by
      rw [hnorm, Real.sqrt_sq (by positivity)]
    rw [hr_eq]
    have hcd : ((((2 * s + 1) / (s + 1)) - 1) / ((2 - (2 * s + 1) / (s + 1)) * ((2 * s + 1) / (s + 1)))) * d = 1 := by
      dsimp only [d]
      have hs1 : s + 1 ≠ 0 := by linarith
      have h2s1 : 2 * s + 1 ≠ 0 := by linarith
      field_simp [hs.ne', hs1, h2s1]
      ring
    ext
    · change _ * (d * w.1.1) = w.1.1
      rw [← mul_assoc, hcd, one_mul]
    · change _ * (d * w.1.2) = w.1.2
      rw [← mul_assoc, hcd, one_mul]
  continuous_toFun := by
    have hx : Continuous (fun z : OpenAnnulus => z.1.1) :=
      continuous_fst.comp continuous_subtype_val
    have hy : Continuous (fun z : OpenAnnulus => z.1.2) :=
      continuous_snd.comp continuous_subtype_val
    have hr : Continuous (fun z : OpenAnnulus => Real.sqrt (z.1.1 ^ 2 + z.1.2 ^ 2)) :=
      Real.continuous_sqrt.comp ((hx.pow 2).add (hy.pow 2))
    have hdenom : ∀ z : OpenAnnulus,
        (2 - Real.sqrt (z.1.1 ^ 2 + z.1.2 ^ 2)) * Real.sqrt (z.1.1 ^ 2 + z.1.2 ^ 2) ≠ 0 := by
      intro z
      set r := Real.sqrt (z.1.1 ^ 2 + z.1.2 ^ 2)
      have hsq : z.1.1 ^ 2 + z.1.2 ^ 2 = r ^ 2 := (Real.sq_sqrt (by positivity)).symm
      have hr0 : 0 ≤ r := Real.sqrt_nonneg _
      have hr1 : 1 < r := by nlinarith [z.2.1]
      have hr2 : r < 2 := by nlinarith [z.2.2]
      exact mul_ne_zero (by linarith) (by linarith)
    have hc : Continuous (fun z : OpenAnnulus =>
        (Real.sqrt (z.1.1 ^ 2 + z.1.2 ^ 2) - 1) /
          ((2 - Real.sqrt (z.1.1 ^ 2 + z.1.2 ^ 2)) * Real.sqrt (z.1.1 ^ 2 + z.1.2 ^ 2))) :=
      (hr.sub continuous_const).div ((continuous_const.sub hr).mul hr) hdenom
    exact Continuous.subtype_mk ((hc.mul hx).prodMk (hc.mul hy)) _
  continuous_invFun := by
    have hx : Continuous (fun w : ↥complOrigin => w.1.1) :=
      continuous_fst.comp continuous_subtype_val
    have hy : Continuous (fun w : ↥complOrigin => w.1.2) :=
      continuous_snd.comp continuous_subtype_val
    have hs : Continuous (fun w : ↥complOrigin =>
        Real.sqrt (w.1.1 ^ 2 + w.1.2 ^ 2)) :=
      Real.continuous_sqrt.comp ((hx.pow 2).add (hy.pow 2))
    have hdenom : ∀ w : ↥complOrigin,
        (Real.sqrt (w.1.1 ^ 2 + w.1.2 ^ 2) + 1) * Real.sqrt (w.1.1 ^ 2 + w.1.2 ^ 2) ≠ 0 := by
      intro w
      have hne : 0 < w.1.1 ^ 2 + w.1.2 ^ 2 := norm_sq_pos_of_mem_complOrigin w
      have hspos : 0 < Real.sqrt (w.1.1 ^ 2 + w.1.2 ^ 2) := Real.sqrt_pos.mpr hne
      exact mul_ne_zero (by linarith) hspos.ne'
    have hd : Continuous (fun w : ↥complOrigin =>
        (2 * Real.sqrt (w.1.1 ^ 2 + w.1.2 ^ 2) + 1) /
          ((Real.sqrt (w.1.1 ^ 2 + w.1.2 ^ 2) + 1) * Real.sqrt (w.1.1 ^ 2 + w.1.2 ^ 2))) :=
      ((continuous_const.mul hs).add continuous_const).div ((hs.add continuous_const).mul hs) hdenom
    exact Continuous.subtype_mk ((hd.mul hx).prodMk (hd.mul hy)) _

private def complZeroHomeoComplPoint (z₀ : Plane) :
    ↥complOrigin ≃ₜ ↥(({z₀} : Set Plane)ᶜ) where
  toFun w := ⟨(w.1.1 + z₀.1, w.1.2 + z₀.2), by
    intro h
    apply w.2
    have h1 : w.1.1 + z₀.1 = z₀.1 := congrArg Prod.fst h
    have h2 : w.1.2 + z₀.2 = z₀.2 := congrArg Prod.snd h
    exact Prod.ext (by linarith) (by linarith)⟩
  invFun a := ⟨(a.1.1 - z₀.1, a.1.2 - z₀.2), by
    intro h
    apply a.2
    have h1 : a.1.1 - z₀.1 = 0 := congrArg Prod.fst h
    have h2 : a.1.2 - z₀.2 = 0 := congrArg Prod.snd h
    exact Prod.ext (by linarith) (by linarith)⟩
  left_inv w := by
    apply Subtype.ext
    ext <;> dsimp <;> ring
  right_inv a := by
    apply Subtype.ext
    ext <;> dsimp <;> ring
  continuous_toFun := by
    have hx : Continuous (fun w : ↥complOrigin => w.1.1) :=
      continuous_fst.comp continuous_subtype_val
    have hy : Continuous (fun w : ↥complOrigin => w.1.2) :=
      continuous_snd.comp continuous_subtype_val
    exact Continuous.subtype_mk ((hx.add continuous_const).prodMk (hy.add continuous_const)) _
  continuous_invFun := by
    have hx : Continuous (fun a : ↥(({z₀} : Set Plane)ᶜ) => a.1.1) :=
      continuous_fst.comp continuous_subtype_val
    have hy : Continuous (fun a : ↥(({z₀} : Set Plane)ᶜ) => a.1.2) :=
      continuous_snd.comp continuous_subtype_val
    exact Continuous.subtype_mk ((hx.sub continuous_const).prodMk (hy.sub continuous_const)) _

private lemma hasAnnularRotationDomain_of_mem {p : ConservativeCoefficients cubicDegrees}
    (hp : p ∈ goodCubicSet) : HasAnnularRotationDomain (henon p) := by
  rcases exists_cubic_fixed_point hp with ⟨x₀, hx₀⟩
  let z₀ : Plane := (x₀, x₀)
  refine ⟨({z₀} : Set Plane)ᶜ, isClosed_singleton.isOpen_compl,
    ⟨openAnnulusHomeoComplZero.trans (complZeroHomeoComplPoint z₀)⟩, ?_, ?_⟩
  · have hfix : henon p z₀ = z₀ := by
      rw [henon_cubic_eq hp]
      ext
      · dsimp [z₀]
        linarith
      · rfl
    let finv : Plane → Plane := fun w => (w.2, cubicPoly p w.2 - w.1)
    have hleft : ∀ z : Plane, finv (henon p z) = z := by
      intro z
      rw [henon_cubic_eq hp]
      dsimp only [finv]
      ext <;> simp
    have hright : ∀ w : Plane, henon p (finv w) = w := by
      intro w
      rw [henon_cubic_eq hp]
      dsimp only [finv]
      ext <;> simp
    ext w
    constructor
    · rintro ⟨z, hz, rfl⟩
      intro heq
      apply hz
      have := congrArg finv heq
      rw [hleft, ← hfix, hleft] at this
      exact this
    · intro hw
      refine ⟨finv w, ?_, hright w⟩
      intro heq
      apply hw
      have := congrArg (henon p) heq
      rw [hright, hfix] at this
      exact this
  · intro z hz n hn hper
    exact hz (cubic_unique_periodic hp hx₀ hn hper)

private lemma exists_open_annular_rotation_domain_family_aux :
    ∃ (k : ℕ) (degrees : Fin k → ℕ), 0 < k ∧ (∀ i, 2 ≤ degrees i) ∧
      ∃ U : Set (ConservativeCoefficients degrees), IsOpen U ∧ U.Nonempty ∧
        ∀ p ∈ U, HasAnnularRotationDomain (henon p) :=
  ⟨1, cubicDegrees, Nat.zero_lt_one, fun _ => by simp [cubicDegrees],
    goodCubicSet, isOpen_goodCubicSet, nonempty_goodCubicSet,
    fun _ hp => hasAnnularRotationDomain_of_mem hp⟩

theorem exists_annular_rotation_domain :
    ∃ (k : ℕ) (degrees : Fin k → ℕ), 0 < k ∧ (∀ i, 2 ≤ degrees i) ∧
      ∃ p : ConservativeCoefficients degrees, HasAnnularRotationDomain (henon p) := by
  rcases exists_open_annular_rotation_domain_family_aux with
    ⟨k, degrees, hk, hdeg, U, _, ⟨p, hp⟩, hU⟩
  exact ⟨k, degrees, hk, hdeg, p, hU p hp⟩

theorem exists_open_annular_rotation_domain_family :
    ∃ (k : ℕ) (degrees : Fin k → ℕ), 0 < k ∧ (∀ i, 2 ≤ degrees i) ∧
      ∃ U : Set (ConservativeCoefficients degrees), IsOpen U ∧ U.Nonempty ∧
        ∀ p ∈ U, HasAnnularRotationDomain (henon p) :=
  exists_open_annular_rotation_domain_family_aux

end PC001578
