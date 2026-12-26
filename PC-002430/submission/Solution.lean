import Mathlib

open scoped BigOperators ENNReal NNReal
open MeasureTheory

noncomputable section

namespace PC002430

abbrev Mode := ℤ × ℤ
abbrev FourierVector := EuclideanSpace ℂ (Fin 2)
abbrev FourierSequence := lp (fun _ : Mode => FourierVector) 2

def eigenvalue (k : Mode) : ℝ :=
  (k.1 : ℝ) ^ 2 + (k.2 : ℝ) ^ 2

/-- Bilinear dot product of a wavevector and a Fourier coefficient. -/
def modeDot (k : Mode) (z : FourierVector) : ℂ :=
  (k.1 : ℂ) * z 0 + (k.2 : ℂ) * z 1

/-- Real, mean-zero, divergence-free velocity in normalized Fourier coordinates. -/
def velocitySpace : Submodule ℝ FourierSequence where
  carrier := {a | a 0 = 0 ∧
    (∀ k : Mode, ∀ j : Fin 2, a (-k) j = star (a k j)) ∧
    (∀ k : Mode, modeDot k (a k) = 0)}
  zero_mem' := by simp [modeDot]
  add_mem' := by
    rintro a b ⟨ha₀, haReal, haDiv⟩ ⟨hb₀, hbReal, hbDiv⟩
    refine ⟨?_, ?_, ?_⟩
    · simp [ha₀, hb₀]
    · intro k j
      simp [haReal, hbReal]
    · intro k
      have h := congrArg₂ (· + ·) (haDiv k) (hbDiv k)
      simpa [modeDot, mul_add, add_assoc, add_left_comm, add_comm] using h
  smul_mem' := by
    rintro c a ⟨ha₀, haReal, haDiv⟩
    refine ⟨?_, ?_, ?_⟩
    · simp [ha₀]
    · intro k j
      simp [haReal]
    · intro k
      have h := congrArg (c • ·) (haDiv k)
      simpa [modeDot, mul_add, mul_assoc, mul_left_comm, mul_comm] using h

abbrev Velocity := ↥velocitySpace

def hasForceRegularity (f : Velocity) : Prop :=
  Summable (fun k : Mode => eigenvalue k ^ (1 / 6 : ℝ) * ‖f.val k‖ ^ 2)

abbrev Advection := Velocity → Mode → Fin 2 → ℂ

/-- Coefficients of the Leray projection of div (u ⊗ u). -/
noncomputable def advection (u : Velocity) (k : Mode) (j : Fin 2) : ℂ :=
  if k = 0 then 0 else
    let kComponent : Fin 2 → ℂ := fun r => if r = 0 then (k.1 : ℂ) else (k.2 : ℂ)
    let raw : Fin 2 → ℂ := fun r =>
      Complex.I * ∑' l : Mode, modeDot k (u.val l) * u.val (k - l) r
    raw j - kComponent j * (kComponent 0 * raw 0 + kComponent 1 * raw 1) /
      (eigenvalue k : ℂ)

/-- Recover the advection from a map representing A^(-1/2) times that advection. -/
noncomputable def preparedAdvection (F : Velocity → Velocity) : Advection :=
  fun u k j => (Real.sqrt (eigenvalue k) : ℂ) * (F u).val k j

def IsTrajectory (ν β : ℝ) (f : Velocity) (B : Advection)
    (u₀ : Velocity) (u : ℝ≥0 → Velocity) : Prop :=
  Continuous u ∧ u 0 = u₀ ∧
    ∀ (t : ℝ≥0) (k : Mode) (j : Fin 2),
      let rhs : ℝ → ℂ := fun s =>
        let v := u s.toNNReal
        f.val k j - ((ν * eigenvalue k ^ β : ℝ) : ℂ) * v.val k j - B v k j
      IntervalIntegrable rhs volume 0 (t : ℝ) ∧
        (u t).val k j = u₀.val k j + ∫ s in (0 : ℝ)..(t : ℝ), rhs s

abbrev Flow := ℝ≥0 → Velocity → Velocity

structure IsSolutionSemigroup (ν β : ℝ) (f : Velocity) (B : Advection) (S : Flow) : Prop where
  continuous : Continuous (fun x : ℝ≥0 × Velocity => S x.1 x.2)
  zero_time : ∀ u, S 0 u = u
  add_time : ∀ t s u, S (t + s) u = S t (S s u)
  solves : ∀ u, IsTrajectory ν β f B u (fun t => S t u)
  unique : ∀ u v, IsTrajectory ν β f B u v → v = fun t => S t u

structure IsAbsorbingSet (S : Flow) (K : Set Velocity) : Prop where
  bounded : Bornology.IsBounded K
  forward_invariant : ∀ t u, u ∈ K → S t u ∈ K
  absorbs : ∀ R : ℝ, 0 < R → ∃ T : ℝ≥0, ∀ u : Velocity,
    ‖u‖ ≤ R → ∀ t : ℝ≥0, T ≤ t → S t u ∈ K

abbrev LowModes (N : ℕ) :=
  {u : Velocity // ∀ k : Mode, (N : ℝ) < eigenvalue k → u.val k = 0}

abbrev HighModes (N : ℕ) :=
  {u : Velocity // ∀ k : Mode, eigenvalue k ≤ (N : ℝ) → u.val k = 0}

def graph {N : ℕ} (Φ : LowModes N → HighModes N) : Set Velocity :=
  Set.range (fun p => p.val + (Φ p).val)

def HasInertialManifold (S : Flow) : Prop :=
  ∃ (N : ℕ) (Φ : LowModes N → HighModes N) (L : ℝ≥0),
    0 < N ∧ LipschitzWith L Φ ∧
    (∀ t : ℝ≥0, S t '' graph Φ = graph Φ) ∧
    ∃ C α : ℝ, 0 < C ∧ 0 < α ∧
      ∀ u : Velocity, ∃ v ∈ graph Φ, ∀ t : ℝ≥0,
        dist (S t u) (S t v) ≤ C * Real.exp (-α * (t : ℝ)) * dist u v

end PC002430

/-! ===========================================================================
    Module: ChordAvoidance
    =========================================================================== -/
section Mod_ChordAvoidance
open scoped BigOperators ENNReal NNReal


namespace PC002430

/-- Integer squared norm of a 2D Fourier mode. -/
def normSq (z : Mode) : ℤ := z.1 ^ 2 + z.2 ^ 2

lemma normSq_coe (z : Mode) : (normSq z : ℝ) = eigenvalue z := by
  simp [normSq, eigenvalue]

lemma normSq_nonneg (z : Mode) : 0 ≤ normSq z := by
  unfold normSq; positivity

lemma normSq_neg (z : Mode) : normSq (-z) = normSq z := by
  simp [normSq]

/-- L∞ norm of a 2D Fourier mode in ℕ. -/
def modeMax (z : Mode) : ℕ := max z.1.natAbs z.2.natAbs

lemma modeMax_sq_le_normSq (z : Mode) : ((modeMax z : ℤ) ^ 2) ≤ normSq z := by
  unfold modeMax normSq
  rcases le_total z.1.natAbs z.2.natAbs with h | h
  · rw [max_eq_right h]
    have h2 : (z.2.natAbs : ℤ) ^ 2 = z.2 ^ 2 := Int.natAbs_sq z.2
    rw [h2]
    linarith [sq_nonneg z.1]
  · rw [max_eq_left h]
    have h1 : (z.1.natAbs : ℤ) ^ 2 = z.1 ^ 2 := Int.natAbs_sq z.1
    rw [h1]
    linarith [sq_nonneg z.2]

lemma modeMax_pos_of_normSq_pos {z : Mode} (hz : 0 < normSq z) : 0 < modeMax z := by
  by_contra h
  push Not at h
  have h0 : modeMax z = 0 := Nat.eq_zero_of_le_zero h
  have h1 : z.1.natAbs = 0 := Nat.eq_zero_of_le_zero (le_trans (le_max_left _ _) (le_of_eq h0))
  have h2 : z.2.natAbs = 0 := Nat.eq_zero_of_le_zero (le_trans (le_max_right _ _) (le_of_eq h0))
  have hz1 : z.1 = 0 := Int.natAbs_eq_zero.mp h1
  have hz2 : z.2 = 0 := Int.natAbs_eq_zero.mp h2
  simp [normSq, hz1, hz2] at hz

lemma modeMax_le_of_normSq_le {z : Mode} {B : ℕ} (h : normSq z ≤ (B : ℤ) ^ 2) :
    modeMax z ≤ B := by
  have hsq : ((modeMax z : ℤ) ^ 2) ≤ (B : ℤ) ^ 2 := le_trans (modeMax_sq_le_normSq z) h
  have hsq' : (modeMax z) ^ 2 ≤ B ^ 2 := by exact_mod_cast hsq
  nlinarith

/-- Any finite set of integers with pairwise difference ≤ D has card ≤ D + 1. -/
lemma finset_int_card_le_of_dist_le (A : Finset ℤ) (D : ℕ)
    (hD : ∀ x ∈ A, ∀ y ∈ A, |x - y| ≤ (D : ℤ)) : A.card ≤ D + 1 := by
  by_cases hne : A.Nonempty
  · let a := A.min' hne
    have ha : a ∈ A := Finset.min'_mem A hne
    have hsub : A ⊆ Finset.Icc a (a + D) := by
      intro x hx
      rw [Finset.mem_Icc]
      have hge : a ≤ x := Finset.min'_le A x hx
      have hdiff : |x - a| ≤ (D : ℤ) := hD x hx a ha
      rw [abs_of_nonneg (sub_nonneg.mpr hge)] at hdiff
      exact ⟨hge, by linarith⟩
    calc A.card ≤ (Finset.Icc a (a + D)).card := Finset.card_le_card hsub
      _ = D + 1 := by
        rw [Int.card_Icc]
        omega
  · rw [Finset.not_nonempty_iff_eq_empty] at hne
    simp [hne]

/-- Two integer points with the same primitive dot product differ by an integer multiple of (-l₂', l₁'). -/
lemma exists_int_mul_perp_of_coprime {a b dx dy : ℤ}
    (hcop : Int.gcd a b = 1) (heq : a * dx + b * dy = 0) :
    ∃ t : ℤ, dx = -t * b ∧ dy = t * a := by
  by_cases ha : a = 0
  · subst ha
    have hbabs : b.natAbs = 1 := by simpa using hcop
    have hsq : b * b = 1 := by
      have h1 : (b.natAbs : ℤ) ^ 2 = b ^ 2 := Int.natAbs_sq b
      rw [hbabs] at h1
      have h2 : (1 : ℤ) = b ^ 2 := by simpa using h1
      nlinarith
    have hb0 : b ≠ 0 := by intro h0; rw [h0] at hsq; norm_num at hsq
    have hdy : dy = 0 := by
      simp only [zero_mul, zero_add] at heq
      exact (mul_eq_zero.mp heq).resolve_left hb0
    refine ⟨-dx * b, ?_, ?_⟩
    · calc dx = dx * (b * b) := by rw [hsq, mul_one]
        _ = -(-dx * b) * b := by ring
    · simp [hdy]
  · have hdvd_prod : a ∣ b * dy := by
      refine ⟨-dx, ?_⟩
      linarith
    have hcop_nat : Nat.Coprime a.natAbs b.natAbs := hcop
    have hdvd_nat : a.natAbs ∣ dy.natAbs := by
      have h1 : a.natAbs ∣ (b * dy).natAbs := Int.natAbs_dvd_natAbs.mpr hdvd_prod
      rw [Int.natAbs_mul] at h1
      exact hcop_nat.dvd_of_dvd_mul_left h1
    have hdvd : a ∣ dy := Int.natAbs_dvd_natAbs.mp hdvd_nat
    rcases hdvd with ⟨t, ht⟩
    refine ⟨t, ?_, by linarith⟩
    have h1 : a * (dx + t * b) = 0 := by
      calc a * (dx + t * b) = a * dx + b * (a * t) := by ring
        _ = a * dx + b * dy := by rw [← ht]
        _ = 0 := heq
    have h2 : dx + t * b = 0 := (mul_eq_zero.mp h1).resolve_left ha
    linarith

/-- Number of modes `l` with `modeMax l = r` (for `r ≥ 1`) is at most `12 * r`. -/
lemma card_modeMax_eq_le (r : ℕ) (hr : 1 ≤ r) :
    ((Finset.Icc (-(r : ℤ)) r ×ˢ Finset.Icc (-(r : ℤ)) r).filter (fun l : Mode => modeMax l = r)).card
      ≤ 12 * r := by
  let S := Finset.Icc (-(r : ℤ)) r
  let A : Finset Mode := ({(r : ℤ), -(r : ℤ)} : Finset ℤ) ×ˢ S
  let B : Finset Mode := S ×ˢ ({(r : ℤ), -(r : ℤ)} : Finset ℤ)
  have hsub : (S ×ˢ S).filter (fun l : Mode => modeMax l = r) ⊆ A ∪ B := by
    intro l hl
    rw [Finset.mem_filter, Finset.mem_product] at hl
    rcases hl with ⟨⟨hl1, hl2⟩, hmax⟩
    rw [Finset.mem_union]
    unfold modeMax at hmax
    rcases max_choice l.1.natAbs l.2.natAbs with h1 | h2
    · left
      rw [h1] at hmax
      rw [Finset.mem_product]
      refine ⟨?_, hl2⟩
      rw [Finset.mem_insert, Finset.mem_singleton]
      rcases Int.natAbs_eq l.1 with heq | heq
      · left; rw [hmax] at heq; exact heq
      · right; rw [hmax] at heq; linarith
    · right
      rw [h2] at hmax
      rw [Finset.mem_product]
      refine ⟨hl1, ?_⟩
      rw [Finset.mem_insert, Finset.mem_singleton]
      rcases Int.natAbs_eq l.2 with heq | heq
      · left; rw [hmax] at heq; exact heq
      · right; rw [hmax] at heq; linarith
  have hScard : S.card = 2 * r + 1 := by
    dsimp [S]
    rw [Int.card_Icc]
    omega
  have h2card : ({(r : ℤ), -(r : ℤ)} : Finset ℤ).card ≤ 2 := Finset.card_le_two
  calc ((S ×ˢ S).filter (fun l : Mode => modeMax l = r)).card
      ≤ (A ∪ B).card := Finset.card_le_card hsub
    _ ≤ A.card + B.card := Finset.card_union_le A B
    _ = ({(r : ℤ), -(r : ℤ)} : Finset ℤ).card * S.card +
          S.card * ({(r : ℤ), -(r : ℤ)} : Finset ℤ).card := by
        simp [A, B, Finset.card_product]
    _ ≤ 2 * (2 * r + 1) + (2 * r + 1) * 2 := by
        rw [hScard]; gcongr
    _ ≤ 12 * r := by omega

/-- For a fixed nonzero `l`, count of `m` with `normSq m < 2*M` and `1 ≤ normSq (m+l) - normSq m ≤ 2*ρ`. -/
lemma card_bad_m_for_l (K_sqrt ρ : ℕ) (l : Mode) (hl : 0 < normSq l) :
    let M := K_sqrt ^ 2
    let boxM := Finset.Icc (-(2 * (K_sqrt : ℤ))) (2 * (K_sqrt : ℤ))
    let goodM := (boxM ×ˢ boxM).filter (fun m : Mode =>
      normSq m < 2 * (M : ℤ) ∧
      1 ≤ normSq (m + l) - normSq m ∧
      normSq (m + l) - normSq m ≤ 2 * (ρ : ℤ))
    goodM.card ≤ (3 * ρ * K_sqrt) / modeMax l + 3 * K_sqrt + ρ + 1 := by
  intro M boxM goodM
  have hr_pos : 0 < modeMax l := modeMax_pos_of_normSq_pos hl
  let g : ℕ := Int.gcd l.1 l.2
  have hg_pos : 0 < g := by
    by_contra h0
    have hg0 : g = 0 := Nat.eq_zero_of_le_zero (by omega)
    have h1 : l.1 = 0 ∧ l.2 = 0 := Int.gcd_eq_zero_iff.mp hg0
    simp [normSq, h1.1, h1.2] at hl
  let l1' : ℤ := l.1 / (g : ℤ)
  let l2' : ℤ := l.2 / (g : ℤ)
  have hdvd1 : (g : ℤ) ∣ l.1 := Int.gcd_dvd_left l.1 l.2
  have hdvd2 : (g : ℤ) ∣ l.2 := Int.gcd_dvd_right l.1 l.2
  have hl1_eq : l.1 = (g : ℤ) * l1' := (Int.mul_ediv_cancel' hdvd1).symm
  have hl2_eq : l.2 = (g : ℤ) * l2' := (Int.mul_ediv_cancel' hdvd2).symm
  have hcop : Int.gcd l1' l2' = 1 := by
    have hnat1 : l1'.natAbs = l.1.natAbs / g := by
      have := congrArg Int.natAbs hl1_eq
      rw [Int.natAbs_mul, Int.natAbs_natCast] at this
      exact Nat.eq_div_of_mul_eq_right (Nat.ne_of_gt hg_pos) this.symm
    have hnat2 : l2'.natAbs = l.2.natAbs / g := by
      have := congrArg Int.natAbs hl2_eq
      rw [Int.natAbs_mul, Int.natAbs_natCast] at this
      exact Nat.eq_div_of_mul_eq_right (Nat.ne_of_gt hg_pos) this.symm
    change Nat.gcd l1'.natAbs l2'.natAbs = 1
    rw [hnat1, hnat2]
    exact Nat.coprime_div_gcd_div_gcd hg_pos
  let r' : ℕ := max l1'.natAbs l2'.natAbs
  have hgr'_eq : g * r' = modeMax l := by
    have hnat1 : g * l1'.natAbs = l.1.natAbs := by
      have := congrArg Int.natAbs hl1_eq
      rw [Int.natAbs_mul, Int.natAbs_natCast] at this
      exact this.symm
    have hnat2 : g * l2'.natAbs = l.2.natAbs := by
      have := congrArg Int.natAbs hl2_eq
      rw [Int.natAbs_mul, Int.natAbs_natCast] at this
      exact this.symm
    dsimp [r', modeMax]
    rw [← Nat.mul_max_mul_left, hnat1, hnat2]
  have hr'_pos : 0 < r' := by
    by_contra h0
    have hr'0 : r' = 0 := Nat.eq_zero_of_le_zero (by omega)
    rw [hr'0, mul_zero] at hgr'_eq
    omega
  -- Map each m ∈ goodM to its primitive dot product c = m.1 * l1' + m.2 * l2'
  let dot' : Mode → ℤ := fun m => m.1 * l1' + m.2 * l2'
  let Cset : Finset ℤ := goodM.image dot'
  -- Step 1: Bound Cset.card ≤ ρ / g + 1
  have hC_card : Cset.card ≤ ρ / g + 1 := by
    apply finset_int_card_le_of_dist_le
    intro x hx y hy
    rcases Finset.mem_image.mp hx with ⟨m₁, hm₁, rfl⟩
    rcases Finset.mem_image.mp hy with ⟨m₂, hm₂, rfl⟩
    rw [Finset.mem_filter] at hm₁ hm₂
    have hdiff1 : normSq (m₁ + l) - normSq m₁ = 2 * (g : ℤ) * dot' m₁ + normSq l := by
      simp only [normSq, Prod.fst_add, Prod.snd_add, dot']
      rw [hl1_eq, hl2_eq]; ring
    have hdiff2 : normSq (m₂ + l) - normSq m₂ = 2 * (g : ℤ) * dot' m₂ + normSq l := by
      simp only [normSq, Prod.fst_add, Prod.snd_add, dot']
      rw [hl1_eq, hl2_eq]; ring
    have h1a := hm₁.2.2.1
    have h1b := hm₁.2.2.2
    have h2a := hm₂.2.2.1
    have h2b := hm₂.2.2.2
    rw [hdiff1] at h1a h1b
    rw [hdiff2] at h2a h2b
    have hsub_le : |2 * (g : ℤ) * (dot' m₁ - dot' m₂)| ≤ 2 * (ρ : ℤ) := by
      rw [abs_le]
      constructor <;> linarith
    have hg_le : (g : ℤ) * |dot' m₁ - dot' m₂| ≤ (ρ : ℤ) := by
      have hpos : (0 : ℤ) < 2 * (g : ℤ) := by positivity
      rw [abs_mul, abs_of_pos hpos] at hsub_le
      linarith
    have hnat : g * (dot' m₁ - dot' m₂).natAbs ≤ ρ := by
      have : ((g * (dot' m₁ - dot' m₂).natAbs : ℕ) : ℤ) ≤ (ρ : ℤ) := by
        push_cast
        exact hg_le
      exact_mod_cast this
    have hdiv : (dot' m₁ - dot' m₂).natAbs ≤ ρ / g :=
      (Nat.le_div_iff_mul_le hg_pos).mpr (by rwa [mul_comm])
    have : |(dot' m₁ - dot' m₂)| = ((dot' m₁ - dot' m₂).natAbs : ℤ) := (Int.natCast_natAbs _).symm
    rw [this]
    exact_mod_cast hdiv
  -- Step 2: For each c ∈ Cset, bound the fiber card ≤ (3 * K_sqrt) / r' + 1
  have hfiber_card : ∀ c ∈ Cset, (goodM.filter (fun m => dot' m = c)).card ≤ (3 * K_sqrt) / r' + 1 := by
    intro c hc
    let F := goodM.filter (fun m => dot' m = c)
    by_cases hne : F.Nonempty
    · rcases hne with ⟨m₀, hm₀⟩
      have hm₀_good : m₀ ∈ goodM := (Finset.mem_filter.mp hm₀).1
      have hm₀_dot : dot' m₀ = c := (Finset.mem_filter.mp hm₀).2
      have hm₀_norm : normSq m₀ < 2 * (M : ℤ) := (Finset.mem_filter.mp hm₀_good).2.1
      -- Each m ∈ F determines a unique t : ℤ via m - m₀ = (-t * l2', t * l1')
      have hex : ∀ m ∈ F, ∃ t : ℤ, m.1 - m₀.1 = -t * l2' ∧ m.2 - m₀.2 = t * l1' := by
        intro m hm
        have hm_dot : dot' m = c := (Finset.mem_filter.mp hm).2
        have hzero : l1' * (m.1 - m₀.1) + l2' * (m.2 - m₀.2) = 0 := by
          dsimp [dot'] at hm_dot hm₀_dot
          linarith
        exact exists_int_mul_perp_of_coprime hcop hzero
      -- Choose t(m) for m ∈ F
      let tOf : Mode → ℤ := fun m =>
        if h : m ∈ F then Classical.choose (hex m h) else 0
      have htOf_spec : ∀ m (hm : m ∈ F),
          m.1 - m₀.1 = -(tOf m) * l2' ∧ m.2 - m₀.2 = (tOf m) * l1' := by
        intro m hm
        have ht : tOf m = Classical.choose (hex m hm) := by simp [tOf, hm]
        rw [ht]
        exact Classical.choose_spec (hex m hm)
      have hinj : Set.InjOn tOf (F : Set Mode) := by
        intro m₁ hm₁ m₂ hm₂ hteq
        have h1 := htOf_spec m₁ hm₁
        have h2 := htOf_spec m₂ hm₂
        rw [hteq] at h1
        ext <;> omega
      have hcard_eq : F.card = (F.image tOf).card := (Finset.card_image_of_injOn hinj).symm
      rw [hcard_eq]
      apply finset_int_card_le_of_dist_le
      intro t₁ ht₁ t₂ ht₂
      rcases Finset.mem_image.mp ht₁ with ⟨m₁, hm₁, rfl⟩
      rcases Finset.mem_image.mp ht₂ with ⟨m₂, hm₂, rfl⟩
      have h1 := htOf_spec m₁ hm₁
      have h2 := htOf_spec m₂ hm₂
      have hm₁_norm : normSq m₁ < 2 * (M : ℤ) := (Finset.mem_filter.mp (Finset.mem_filter.mp hm₁).1).2.1
      have hm₂_norm : normSq m₂ < 2 * (M : ℤ) := (Finset.mem_filter.mp (Finset.mem_filter.mp hm₂).1).2.1
      have hdx : m₁.1 - m₂.1 = -(tOf m₁ - tOf m₂) * l2' := by
        calc m₁.1 - m₂.1 = (m₁.1 - m₀.1) - (m₂.1 - m₀.1) := by ring
          _ = -(tOf m₁) * l2' - (-(tOf m₂) * l2') := by rw [h1.1, h2.1]
          _ = -(tOf m₁ - tOf m₂) * l2' := by ring
      have hdy : m₁.2 - m₂.2 = (tOf m₁ - tOf m₂) * l1' := by
        calc m₁.2 - m₂.2 = (m₁.2 - m₀.2) - (m₂.2 - m₀.2) := by ring
          _ = (tOf m₁) * l1' - (tOf m₂) * l1' := by rw [h1.2, h2.2]
          _ = (tOf m₁ - tOf m₂) * l1' := by ring
      have hsq_eq : (m₁.1 - m₂.1) ^ 2 + (m₁.2 - m₂.2) ^ 2 =
          (tOf m₁ - tOf m₂) ^ 2 * (l1' ^ 2 + l2' ^ 2) := by
        rw [hdx, hdy]; ring
      have hsq_le : (m₁.1 - m₂.1) ^ 2 + (m₁.2 - m₂.2) ^ 2 ≤ 2 * (normSq m₁ + normSq m₂) := by
        have hident : 2 * ((m₁.1 ^ 2 + m₁.2 ^ 2) + (m₂.1 ^ 2 + m₂.2 ^ 2)) -
            ((m₁.1 - m₂.1) ^ 2 + (m₁.2 - m₂.2) ^ 2) =
            (m₁.1 + m₂.1) ^ 2 + (m₁.2 + m₂.2) ^ 2 := by ring
        unfold normSq
        have hnn : 0 ≤ (m₁.1 + m₂.1) ^ 2 + (m₁.2 + m₂.2) ^ 2 := by positivity
        omega
      have hl'_ge : (r' : ℤ) ^ 2 ≤ l1' ^ 2 + l2' ^ 2 := by
        have := modeMax_sq_le_normSq (l1', l2')
        simpa [modeMax, normSq, r'] using this
      have hprod_sq : ((tOf m₁ - tOf m₂) * (r' : ℤ)) ^ 2 ≤ (3 * (K_sqrt : ℤ)) ^ 2 := by
        have h3' : 2 * (normSq m₁ + normSq m₂) ≤ 8 * (M : ℤ) := by omega
        have h4' : 8 * (M : ℤ) ≤ (3 * (K_sqrt : ℤ)) ^ 2 := by
          dsimp [M]
          have : (3 * (K_sqrt : ℤ)) ^ 2 - 8 * ((K_sqrt ^ 2 : ℕ) : ℤ) = (K_sqrt : ℤ) ^ 2 := by
            push_cast; ring
          have hnn : (0 : ℤ) ≤ (K_sqrt : ℤ) ^ 2 := sq_nonneg _
          linarith
        calc ((tOf m₁ - tOf m₂) * (r' : ℤ)) ^ 2
            = (tOf m₁ - tOf m₂) ^ 2 * (r' : ℤ) ^ 2 := by ring
          _ ≤ (tOf m₁ - tOf m₂) ^ 2 * (l1' ^ 2 + l2' ^ 2) :=
              mul_le_mul_of_nonneg_left hl'_ge (sq_nonneg _)
          _ = (m₁.1 - m₂.1) ^ 2 + (m₁.2 - m₂.2) ^ 2 := hsq_eq.symm
          _ ≤ 2 * (normSq m₁ + normSq m₂) := hsq_le
          _ ≤ 8 * (M : ℤ) := h3'
          _ ≤ (3 * (K_sqrt : ℤ)) ^ 2 := h4'
      have hnat_sq : ((tOf m₁ - tOf m₂).natAbs * r') ^ 2 ≤ (3 * K_sqrt) ^ 2 := by
        have hcast : (((tOf m₁ - tOf m₂).natAbs * r' : ℕ) : ℤ) ^ 2 ≤ ((3 * K_sqrt : ℕ) : ℤ) ^ 2 := by
          push_cast
          calc (|tOf m₁ - tOf m₂| * (r' : ℤ)) ^ 2
              = |tOf m₁ - tOf m₂| ^ 2 * (r' : ℤ) ^ 2 := by ring
            _ = (tOf m₁ - tOf m₂) ^ 2 * (r' : ℤ) ^ 2 := by rw [sq_abs]
            _ = ((tOf m₁ - tOf m₂) * (r' : ℤ)) ^ 2 := by ring
            _ ≤ (3 * (K_sqrt : ℤ)) ^ 2 := hprod_sq
        exact_mod_cast hcast
      have hnat_le : (tOf m₁ - tOf m₂).natAbs * r' ≤ 3 * K_sqrt := by nlinarith
      have hdiv : (tOf m₁ - tOf m₂).natAbs ≤ (3 * K_sqrt) / r' :=
        (Nat.le_div_iff_mul_le hr'_pos).mpr hnat_le
      have : |tOf m₁ - tOf m₂| = ((tOf m₁ - tOf m₂).natAbs : ℤ) := (Int.natCast_natAbs _).symm
      rw [this]
      exact_mod_cast hdiv
    · rw [Finset.not_nonempty_iff_eq_empty] at hne
      change F.card ≤ (3 * K_sqrt) / r' + 1
      simp [hne]
  -- Step 3: Combine Cset.card and fiber bound
  have hfib_sum : goodM.card = ∑ c ∈ Cset, (goodM.filter (fun m => dot' m = c)).card := by
    rw [Finset.card_eq_sum_card_fiberwise (fun m hm => Finset.mem_image_of_mem dot' hm)]
  have hprod : goodM.card ≤ (ρ / g + 1) * ((3 * K_sqrt) / r' + 1) := by
    calc goodM.card
        = ∑ c ∈ Cset, (goodM.filter (fun m => dot' m = c)).card := hfib_sum
      _ ≤ ∑ _c ∈ Cset, ((3 * K_sqrt) / r' + 1) := Finset.sum_le_sum hfiber_card
      _ = Cset.card * ((3 * K_sqrt) / r' + 1) := by simp
      _ ≤ (ρ / g + 1) * ((3 * K_sqrt) / r' + 1) := Nat.mul_le_mul_right _ hC_card
  -- Step 4: Simplify the product using g * r' = modeMax l
  have hterm1 : (ρ / g) * ((3 * K_sqrt) / r') ≤ (3 * ρ * K_sqrt) / modeMax l := by
    rw [Nat.le_div_iff_mul_le hr_pos, ← hgr'_eq]
    calc (ρ / g) * ((3 * K_sqrt) / r') * (g * r')
        = ((ρ / g) * g) * (((3 * K_sqrt) / r') * r') := by ring
      _ ≤ ρ * (3 * K_sqrt) := Nat.mul_le_mul (Nat.div_mul_le_self ρ g) (Nat.div_mul_le_self _ r')
      _ = 3 * ρ * K_sqrt := by ring
  have hterm2 : (3 * K_sqrt) / r' ≤ 3 * K_sqrt := Nat.div_le_self _ _
  have hterm3 : ρ / g ≤ ρ := Nat.div_le_self _ _
  calc goodM.card
      ≤ (ρ / g + 1) * ((3 * K_sqrt) / r' + 1) := hprod
    _ = (ρ / g) * ((3 * K_sqrt) / r') + (3 * K_sqrt) / r' + ρ / g + 1 := by ring
    _ ≤ (3 * ρ * K_sqrt) / modeMax l + 3 * K_sqrt + ρ + 1 := by omega

/-- Elementary 2D lattice chord-avoidance cut theorem (log-free). -/
theorem exists_chord_avoiding_cut (k : ℕ) (hk : 10 ≤ k) :
    ∃ N : ℕ, k ^ 48 ≤ N ∧ N < 2 * k ^ 48 ∧
      (∀ m l : Mode, 0 < eigenvalue l → eigenvalue l ≤ ((k ^ 3 : ℕ) : ℝ) ^ 2 →
        eigenvalue m ≤ (N : ℝ) → (N : ℝ) < eigenvalue (m + l) →
        eigenvalue m < (N : ℝ) - (k ^ 9 : ℕ) ∨ (N : ℝ) + (k ^ 9 : ℕ) < eigenvalue (m + l)) ∧
      (∀ m l : Mode, 0 < eigenvalue l → eigenvalue l ≤ ((k ^ 3 : ℕ) : ℝ) ^ 2 →
        (N : ℝ) < eigenvalue m → eigenvalue (m + l) ≤ (N : ℝ) →
        (N : ℝ) + (k ^ 9 : ℕ) < eigenvalue m ∨ eigenvalue (m + l) < (N : ℝ) - (k ^ 9 : ℕ)) := by
  let K_sqrt : ℕ := k ^ 24
  let M : ℕ := k ^ 48
  let ρ : ℕ := k ^ 9
  let K₀ : ℕ := k ^ 3
  have hM_eq : M = K_sqrt ^ 2 := by dsimp [M, K_sqrt]; ring
  let boxK := Finset.Icc (-(K₀ : ℤ)) (K₀ : ℤ)
  let boxM := Finset.Icc (-(2 * (K_sqrt : ℤ))) (2 * (K_sqrt : ℤ))
  let Lset : Finset Mode := (boxK ×ˢ boxK).filter (fun l : Mode => 0 < normSq l ∧ normSq l ≤ (K₀ : ℤ) ^ 2)
  let goodM (l : Mode) : Finset Mode := (boxM ×ˢ boxM).filter (fun m : Mode =>
    normSq m < 2 * (M : ℤ) ∧
    1 ≤ normSq (m + l) - normSq m ∧
    normSq (m + l) - normSq m ≤ 2 * (ρ : ℤ))
  let badN_pair (m l : Mode) : Finset ℕ :=
    Finset.Ico ((normSq (m + l) - (ρ : ℤ)).toNat) ((normSq (m + l)).toNat)
  let badN : Finset ℕ :=
    Lset.biUnion (fun l => (goodM l).biUnion (fun m => badN_pair m l))
  -- Step 1: Bound badN.card
  have hpair_card : ∀ m l : Mode, (badN_pair m l).card ≤ ρ := by
    intro m l
    dsimp [badN_pair]
    rw [Nat.card_Ico]
    have hnn : 0 ≤ normSq (m + l) := normSq_nonneg (m + l)
    omega
  have hbad_le_sum : badN.card ≤ ρ * ∑ l ∈ Lset, (goodM l).card := by
    calc badN.card
        ≤ ∑ l ∈ Lset, ((goodM l).biUnion (fun m => badN_pair m l)).card := Finset.card_biUnion_le
      _ ≤ ∑ l ∈ Lset, ∑ m ∈ goodM l, (badN_pair m l).card :=
          Finset.sum_le_sum (fun l _ => Finset.card_biUnion_le)
      _ ≤ ∑ l ∈ Lset, ∑ _m ∈ goodM l, ρ :=
          Finset.sum_le_sum (fun l _ => Finset.sum_le_sum (fun m _ => hpair_card m l))
      _ = ∑ l ∈ Lset, (goodM l).card * ρ := by simp
      _ = ρ * ∑ l ∈ Lset, (goodM l).card := by rw [← Finset.sum_mul, mul_comm]
  -- Bound ∑ l ∈ Lset, (goodM l).card
  have hLset_card : Lset.card ≤ 9 * K₀ ^ 2 := by
    have hsub : Lset ⊆ boxK ×ˢ boxK := Finset.filter_subset _ _
    have hbox : boxK.card = 2 * K₀ + 1 := by
      dsimp [boxK]; rw [Int.card_Icc]; omega
    have hK0_pos : 1 ≤ K₀ := by
      dsimp [K₀]
      exact Nat.one_le_pow 3 k (by omega)
    calc Lset.card ≤ (boxK ×ˢ boxK).card := Finset.card_le_card hsub
      _ = (2 * K₀ + 1) * (2 * K₀ + 1) := by rw [Finset.card_product, hbox]
      _ ≤ 9 * K₀ ^ 2 := by nlinarith
  have hdiv_sum : ∑ l ∈ Lset, (3 * ρ * K_sqrt) / modeMax l ≤ 36 * ρ * K₀ * K_sqrt := by
    have hL_range : ∀ l ∈ Lset, modeMax l ∈ Finset.Icc 1 K₀ := by
      intro l hl
      rw [Finset.mem_filter] at hl
      rw [Finset.mem_Icc]
      exact ⟨modeMax_pos_of_normSq_pos hl.2.1, modeMax_le_of_normSq_le hl.2.2⟩
    rw [← Finset.sum_fiberwise_of_maps_to hL_range]
    calc ∑ r ∈ Finset.Icc 1 K₀, ∑ l ∈ Lset.filter (fun l => modeMax l = r),
            (3 * ρ * K_sqrt) / modeMax l
        = ∑ r ∈ Finset.Icc 1 K₀,
            (Lset.filter (fun l => modeMax l = r)).card * ((3 * ρ * K_sqrt) / r) := by
          apply Finset.sum_congr rfl
          intro r _
          rw [Finset.sum_congr rfl (fun l hl => by rw [(Finset.mem_filter.mp hl).2])]
          simp
      _ ≤ ∑ r ∈ Finset.Icc 1 K₀, (12 * r) * ((3 * ρ * K_sqrt) / r) := by
          apply Finset.sum_le_sum
          intro r hr
          rw [Finset.mem_Icc] at hr
          apply Nat.mul_le_mul_right
          have hsub : Lset.filter (fun l => modeMax l = r) ⊆
              (Finset.Icc (-(r : ℤ)) r ×ˢ Finset.Icc (-(r : ℤ)) r).filter (fun l : Mode => modeMax l = r) := by
            intro l hl
            rw [Finset.mem_filter] at hl ⊢
            refine ⟨?_, hl.2⟩
            rw [Finset.mem_product, Finset.mem_Icc, Finset.mem_Icc]
            have h1 : l.1.natAbs ≤ r := by
              rw [← hl.2]; exact le_max_left _ _
            have h2 : l.2.natAbs ≤ r := by
              rw [← hl.2]; exact le_max_right _ _
            constructor <;> constructor <;> omega
          exact le_trans (Finset.card_le_card hsub) (card_modeMax_eq_le r hr.1)
      _ ≤ ∑ _r ∈ Finset.Icc 1 K₀, 36 * ρ * K_sqrt := by
          apply Finset.sum_le_sum
          intro r _
          calc (12 * r) * ((3 * ρ * K_sqrt) / r)
              = 12 * (r * ((3 * ρ * K_sqrt) / r)) := by ring
            _ ≤ 12 * (3 * ρ * K_sqrt) := Nat.mul_le_mul_left 12 (Nat.mul_div_le _ _)
            _ = 36 * ρ * K_sqrt := by ring
      _ = K₀ * (36 * ρ * K_sqrt) := by simp
      _ = 36 * ρ * K₀ * K_sqrt := by ring
  have hsum_goodM : ∑ l ∈ Lset, (goodM l).card ≤
      36 * ρ * K₀ * K_sqrt + 9 * K₀ ^ 2 * (3 * K_sqrt + ρ + 1) := by
    calc ∑ l ∈ Lset, (goodM l).card
        ≤ ∑ l ∈ Lset, ((3 * ρ * K_sqrt) / modeMax l + (3 * K_sqrt + ρ + 1)) := by
          apply Finset.sum_le_sum
          intro l hl
          have hlpos : 0 < normSq l := (Finset.mem_filter.mp hl).2.1
          have h := card_bad_m_for_l K_sqrt ρ l hlpos
          simpa only [← hM_eq, add_assoc] using h
      _ = (∑ l ∈ Lset, (3 * ρ * K_sqrt) / modeMax l) + Lset.card * (3 * K_sqrt + ρ + 1) := by
          rw [Finset.sum_add_distrib, Finset.sum_const, smul_eq_mul]
      _ ≤ 36 * ρ * K₀ * K_sqrt + 9 * K₀ ^ 2 * (3 * K_sqrt + ρ + 1) := by
          gcongr
  -- Show badN.card < M for k ≥ 10
  have hbad_lt_M : badN.card < M := by
    have hk_pos : 1 ≤ k := by omega
    have hpow_le : ∀ a b : ℕ, a ≤ b → k ^ a ≤ k ^ b := fun a b hab => Nat.pow_le_pow_right hk_pos hab
    have h39 : k ^ 39 ≤ k ^ 45 := hpow_le 39 45 (by omega)
    have h24 : k ^ 24 ≤ k ^ 45 := hpow_le 24 45 (by omega)
    have h15 : k ^ 15 ≤ k ^ 45 := hpow_le 15 45 (by omega)
    have h45_lt : 100 * k ^ 45 < k ^ 48 := by
      have hk3 : 100 < k ^ 3 :=
        lt_of_lt_of_le (by norm_num : 100 < 10 ^ 3) (Nat.pow_le_pow_left hk 3)
      calc 100 * k ^ 45 < k ^ 3 * k ^ 45 := Nat.mul_lt_mul_of_pos_right hk3 (Nat.pow_pos (by omega))
        _ = k ^ 48 := by ring
    have hcalc : ρ * (36 * ρ * K₀ * K_sqrt + 9 * K₀ ^ 2 * (3 * K_sqrt + ρ + 1))
        = 36 * k ^ 45 + 27 * k ^ 39 + 9 * k ^ 24 + 9 * k ^ 15 := by
      dsimp [ρ, K₀, K_sqrt]; ring
    calc badN.card
        ≤ ρ * ∑ l ∈ Lset, (goodM l).card := hbad_le_sum
      _ ≤ ρ * (36 * ρ * K₀ * K_sqrt + 9 * K₀ ^ 2 * (3 * K_sqrt + ρ + 1)) :=
          Nat.mul_le_mul_left ρ hsum_goodM
      _ = 36 * k ^ 45 + 27 * k ^ 39 + 9 * k ^ 24 + 9 * k ^ 15 := hcalc
      _ ≤ 36 * k ^ 45 + 27 * k ^ 45 + 9 * k ^ 45 + 9 * k ^ 45 := by omega
      _ = 81 * k ^ 45 := by ring
      _ < 100 * k ^ 45 := by
          have : 0 < k ^ 45 := Nat.pow_pos (by omega)
          omega
      _ < M := h45_lt
  -- Step 2: Pigeonhole in Ico M (2 * M)
  have hdiff_ne : (Finset.Ico M (2 * M) \ badN).Nonempty := by
    rw [Finset.nonempty_iff_ne_empty]
    intro hemp
    have hsub : Finset.Ico M (2 * M) ⊆ badN := Finset.sdiff_eq_empty_iff_subset.mp hemp
    have hle : (Finset.Ico M (2 * M)).card ≤ badN.card := Finset.card_le_card hsub
    rw [Nat.card_Ico] at hle
    omega
  rcases hdiff_ne with ⟨N, hN_mem⟩
  rw [Finset.mem_sdiff, Finset.mem_Ico] at hN_mem
  rcases hN_mem with ⟨⟨hMN, hN2M⟩, hN_not_bad⟩
  -- Prove the forward chord-avoidance property for N
  have hfwd : ∀ m l : Mode, 0 < eigenvalue l → eigenvalue l ≤ ((K₀ : ℕ) : ℝ) ^ 2 →
      eigenvalue m ≤ (N : ℝ) → (N : ℝ) < eigenvalue (m + l) →
      eigenvalue m < (N : ℝ) - (ρ : ℕ) ∨ (N : ℝ) + (ρ : ℕ) < eigenvalue (m + l) := by
    intro m l hl_pos hl_le hm_le hml_gt
    by_contra hcontra
    push Not at hcontra
    rcases hcontra with ⟨hm_ge, hml_le⟩
    -- Convert to ℤ inequalities via normSq_coe
    rw [← normSq_coe] at hl_pos hl_le hm_le hml_gt hm_ge hml_le
    have hl_pos_z : 0 < normSq l := by exact_mod_cast hl_pos
    have hl_le_z : normSq l ≤ (K₀ : ℤ) ^ 2 := by exact_mod_cast hl_le
    have hm_le_z : normSq m ≤ (N : ℤ) := by exact_mod_cast hm_le
    have hml_gt_z : (N : ℤ) < normSq (m + l) := by exact_mod_cast hml_gt
    have hm_ge_z : (N : ℤ) - (ρ : ℤ) ≤ normSq m := by
      have : ((N : ℤ) - (ρ : ℤ) : ℝ) ≤ (normSq m : ℝ) := by exact_mod_cast hm_ge
      exact_mod_cast this
    have hml_le_z : normSq (m + l) ≤ (N : ℤ) + (ρ : ℤ) := by
      have : (normSq (m + l) : ℝ) ≤ ((N : ℤ) + (ρ : ℤ) : ℝ) := by exact_mod_cast hml_le
      exact_mod_cast this
    -- Show l ∈ Lset
    have hl_mem : l ∈ Lset := by
      rw [Finset.mem_filter, Finset.mem_product]
      have hmax : modeMax l ≤ K₀ := modeMax_le_of_normSq_le hl_le_z
      have h1 : l.1.natAbs ≤ K₀ := le_trans (le_max_left _ _) hmax
      have h2 : l.2.natAbs ≤ K₀ := le_trans (le_max_right _ _) hmax
      refine ⟨⟨?_, ?_⟩, hl_pos_z, hl_le_z⟩ <;> (rw [Finset.mem_Icc]; omega)
    -- Show m ∈ goodM l
    have hm_mem : m ∈ goodM l := by
      rw [Finset.mem_filter, Finset.mem_product]
      have hm_lt2M : normSq m < 2 * (M : ℤ) := by omega
      have hmax_m : modeMax m ≤ 2 * K_sqrt := by
        apply modeMax_le_of_normSq_le
        have : 2 * (M : ℤ) ≤ ((2 * K_sqrt : ℕ) : ℤ) ^ 2 := by
          rw [hM_eq]; push_cast; nlinarith
        omega
      have h1 : m.1.natAbs ≤ 2 * K_sqrt := le_trans (le_max_left _ _) hmax_m
      have h2 : m.2.natAbs ≤ 2 * K_sqrt := le_trans (le_max_right _ _) hmax_m
      refine ⟨⟨?_, ?_⟩, hm_lt2M, by omega, by omega⟩ <;> (rw [Finset.mem_Icc]; omega)
    -- Show N ∈ badN_pair m l
    have hN_pair : N ∈ badN_pair m l := by
      rw [Finset.mem_Ico]
      omega
    -- Contradiction with hN_not_bad
    apply hN_not_bad
    exact Finset.mem_biUnion.mpr ⟨l, hl_mem, Finset.mem_biUnion.mpr ⟨m, hm_mem, hN_pair⟩⟩
  refine ⟨N, hMN, hN2M, hfwd, ?_⟩
  -- Symmetric direction: substitute m' = m + l, l' = -l
  intro m l hl_pos hl_le hm_gt hml_le
  have hl_neg : eigenvalue (-l) = eigenvalue l := by
    rw [← normSq_coe, ← normSq_coe, normSq_neg]
  have hadd : (m + l) + (-l) = m := add_neg_cancel_right m l
  have hres := hfwd (m + l) (-l) (by rwa [hl_neg]) (by rwa [hl_neg]) hml_le (by rwa [hadd])
  rw [hadd] at hres
  exact hres.symm

end PC002430
end Mod_ChordAvoidance

/-! ===========================================================================
    Module: RadialCutoff
    =========================================================================== -/
section Mod_RadialCutoff
open scoped BigOperators ENNReal NNReal Topology


namespace PC002430

/-- Cubic Hermite C¹ ramp on [0, 1]. -/
def smoothRamp (t : ℝ) : ℝ := 3 * t ^ 2 - 2 * t ^ 3

def smoothRamp' (t : ℝ) : ℝ := 6 * t * (1 - t)

lemma hasDerivAt_smoothRamp (t : ℝ) : HasDerivAt smoothRamp (smoothRamp' t) t := by
  unfold smoothRamp smoothRamp'
  have h1 : HasDerivAt (fun x : ℝ => 3 * x ^ 2) (3 * (2 * t ^ 1)) t :=
    (hasDerivAt_pow 2 t).const_mul 3
  have h2 : HasDerivAt (fun x : ℝ => 2 * x ^ 3) (2 * (3 * t ^ 2)) t :=
    (hasDerivAt_pow 3 t).const_mul 2
  convert h1.sub h2 using 1
  ring

lemma smoothRamp_zero : smoothRamp 0 = 0 := by simp [smoothRamp]
lemma smoothRamp_one : smoothRamp 1 = 1 := by norm_num [smoothRamp]
lemma smoothRamp'_zero : smoothRamp' 0 = 0 := by simp [smoothRamp']
lemma smoothRamp'_one : smoothRamp' 1 = 0 := by simp [smoothRamp']

lemma smoothRamp_mem_Icc {t : ℝ} (h0 : 0 ≤ t) (h1 : t ≤ 1) :
    0 ≤ smoothRamp t ∧ smoothRamp t ≤ 1 := by
  unfold smoothRamp
  constructor
  · nlinarith [sq_nonneg t]
  · have : 1 - (3 * t ^ 2 - 2 * t ^ 3) = (1 - t) ^ 2 * (1 + 2 * t) := by ring
    nlinarith [sq_nonneg (1 - t)]

lemma smoothRamp'_mem_Icc {t : ℝ} (h0 : 0 ≤ t) (h1 : t ≤ 1) :
    0 ≤ smoothRamp' t ∧ smoothRamp' t ≤ 3 / 2 := by
  unfold smoothRamp'
  constructor
  · nlinarith
  · nlinarith [sq_nonneg (2 * t - 1)]

/-- Gluing lemma for `HasDerivAt` of a piecewise `if x ≤ a then f x else g x` function. -/
lemma hasDerivAt_ite_le {f g : ℝ → ℝ} {a f' : ℝ}
    (hfg : f a = g a) (hf : HasDerivAt f f' a) (hg : HasDerivAt g f' a) :
    HasDerivAt (fun x => if x ≤ a then f x else g x) f' a := by
  rw [hasDerivAt_iff_tendsto_slope]
  have h1 : Filter.Tendsto (slope (fun x => if x ≤ a then f x else g x) a)
      (𝓝[<] a) (𝓝 f') := by
    have hfl : Filter.Tendsto (slope f a) (𝓝[<] a) (𝓝 f') :=
      (hasDerivAt_iff_tendsto_slope.mp hf).mono_left (nhdsWithin_mono _ fun _ h => ne_of_lt h)
    refine hfl.congr' ?_
    filter_upwards [self_mem_nhdsWithin] with x hx
    simp only [Set.mem_Iio] at hx
    simp [slope, le_of_lt hx]
  have h2 : Filter.Tendsto (slope (fun x => if x ≤ a then f x else g x) a)
      (𝓝[>] a) (𝓝 f') := by
    have hgr : Filter.Tendsto (slope g a) (𝓝[>] a) (𝓝 f') :=
      (hasDerivAt_iff_tendsto_slope.mp hg).mono_left (nhdsWithin_mono _ fun _ h => ne_of_gt h)
    refine hgr.congr' ?_
    filter_upwards [self_mem_nhdsWithin] with x hx
    simp only [Set.mem_Ioi] at hx
    simp [slope, not_le.mpr hx, hfg]
  have hsup : 𝓝[<] a ⊔ 𝓝[>] a = 𝓝[≠] a := by
    rw [← nhdsWithin_union]
    congr 1
    exact Set.Iio_union_Ioi
  rw [← hsup]
  exact h1.sup h2

lemma hasDerivAt_ite_lt_left {f g : ℝ → ℝ} {a x f' : ℝ}
    (hx : x < a) (hf : HasDerivAt f f' x) :
    HasDerivAt (fun y => if y ≤ a then f y else g y) f' x := by
  refine hf.congr_of_eventuallyEq ?_
  filter_upwards [eventually_lt_nhds hx] with y hy
  simp [le_of_lt hy]

lemma hasDerivAt_ite_gt_right {f g : ℝ → ℝ} {a x g' : ℝ}
    (hx : a < x) (hg : HasDerivAt g g' x) :
    HasDerivAt (fun y => if y ≤ a then f y else g y) g' x := by
  refine hg.congr_of_eventuallyEq ?_
  filter_upwards [eventually_gt_nhds hx] with y hy
  simp [not_le.mpr hy]

/-- C¹ radial cutoff `φ(r)`: 1 on `r ≤ 2 r₀`, smooth drop on `[2 r₀, 4 r₀]`, 0 for `r ≥ 4 r₀`. -/
def cutoffPhi (r₀ : ℝ) (r : ℝ) : ℝ :=
  if r ≤ 2 * r₀ then 1
  else if r ≤ 4 * r₀ then 1 - smoothRamp ((r - 2 * r₀) / (2 * r₀))
  else 0

def cutoffPhi' (r₀ : ℝ) (r : ℝ) : ℝ :=
  if r ≤ 2 * r₀ then 0
  else if r ≤ 4 * r₀ then -(smoothRamp' ((r - 2 * r₀) / (2 * r₀)) / (2 * r₀))
  else 0

/-- C¹ signed radial damping amplitude `h(r)` (with `ψ(r) = h(r) / r`). -/
def cutoffH (r₀ ε : ℝ) (r : ℝ) : ℝ :=
  if r ≤ r₀ then 0
  else if r ≤ 2 * r₀ then 4 * r * smoothRamp ((r - r₀) / r₀)
  else if r ≤ 4 * r₀ then 4 * r
  else if r ≤ 5 * r₀ then 16 * r₀ + 4 * (r - 4 * r₀) - (2 / r₀) * (r - 4 * r₀) ^ 2
  else if r ≤ 5 * r₀ + 36 * r₀ / ε then 18 * r₀ * (1 - smoothRamp ((r - 5 * r₀) / (36 * r₀ / ε)))
  else 0

def cutoffH' (r₀ ε : ℝ) (r : ℝ) : ℝ :=
  if r ≤ r₀ then 0
  else if r ≤ 2 * r₀ then
    4 * smoothRamp ((r - r₀) / r₀) + 4 * r * (smoothRamp' ((r - r₀) / r₀) / r₀)
  else if r ≤ 4 * r₀ then 4
  else if r ≤ 5 * r₀ then 4 - (4 / r₀) * (r - 4 * r₀)
  else if r ≤ 5 * r₀ + 36 * r₀ / ε then
    -(18 * r₀ * (smoothRamp' ((r - 5 * r₀) / (36 * r₀ / ε)) / (36 * r₀ / ε)))
  else 0

/-- C¹ damping coefficient `ψ(r) = h(r) / r` (0 for `r ≤ r₀`). -/
def cutoffPsi (r₀ ε : ℝ) (r : ℝ) : ℝ :=
  if r ≤ r₀ then 0 else cutoffH r₀ ε r / r

def cutoffPsi' (r₀ ε : ℝ) (r : ℝ) : ℝ :=
  if r ≤ r₀ then 0 else (cutoffH' r₀ ε r * r - cutoffH r₀ ε r) / r ^ 2

lemma cutoffPhi_eq_one {r₀ r : ℝ} (hr₀ : 0 < r₀) (hr : r ≤ r₀) : cutoffPhi r₀ r = 1 := by
  unfold cutoffPhi; rw [if_pos (by linarith)]

lemma cutoffPhi_eq_zero {r₀ r : ℝ} (hr₀ : 0 < r₀) (hr : 4 * r₀ ≤ r) : cutoffPhi r₀ r = 0 := by
  unfold cutoffPhi
  rw [if_neg (by linarith)]
  by_cases h : r ≤ 4 * r₀
  · have heq : r = 4 * r₀ := le_antisymm h hr
    rw [if_pos h, heq]
    have hdiv : (4 * r₀ - 2 * r₀) / (2 * r₀) = 1 := by field_simp; ring
    rw [hdiv, smoothRamp_one]; ring
  · rw [if_neg h]

lemma cutoffPhi_mem_Icc {r₀ : ℝ} (hr₀ : 0 < r₀) (r : ℝ) :
    0 ≤ cutoffPhi r₀ r ∧ cutoffPhi r₀ r ≤ 1 := by
  unfold cutoffPhi
  split_ifs with h1 h2
  · exact ⟨by norm_num, le_rfl⟩
  · have ht0 : 0 ≤ (r - 2 * r₀) / (2 * r₀) := div_nonneg (by linarith) (by linarith)
    have ht1 : (r - 2 * r₀) / (2 * r₀) ≤ 1 := (div_le_one (by linarith)).mpr (by linarith)
    have hm := smoothRamp_mem_Icc ht0 ht1
    exact ⟨by linarith, by linarith⟩
  · exact ⟨le_rfl, by norm_num⟩

lemma cutoffPsi_eq_zero_le {r₀ ε r : ℝ} (_hr₀ : 0 < r₀) (hr : r ≤ r₀) :
    cutoffPsi r₀ ε r = 0 := by
  unfold cutoffPsi; rw [if_pos hr]

lemma hasDerivAt_cutoffPhi {r₀ : ℝ} (hr₀ : 0 < r₀) (r : ℝ) :
    HasDerivAt (cutoffPhi r₀) (cutoffPhi' r₀ r) r := by
  let g1 : ℝ → ℝ := fun x => 1 - smoothRamp ((x - 2 * r₀) / (2 * r₀))
  let g1' : ℝ → ℝ := fun x => -(smoothRamp' ((x - 2 * r₀) / (2 * r₀)) / (2 * r₀))
  have hg1 : ∀ x, HasDerivAt g1 (g1' x) x := by
    intro x
    have haff : HasDerivAt (fun y : ℝ => (y - 2 * r₀) / (2 * r₀)) (1 / (2 * r₀)) x := by
      simpa using ((hasDerivAt_id x).sub_const (2 * r₀)).div_const (2 * r₀)
    have hcomp := (hasDerivAt_smoothRamp ((x - 2 * r₀) / (2 * r₀))).comp x haff
    have hsub := (hasDerivAt_const x (1 : ℝ)).sub hcomp
    refine hsub.congr_of_eventuallyEq (Filter.Eventually.of_forall fun y => by simp [g1]) |>.congr_deriv ?_
    dsimp [g1']; ring
  let tail : ℝ → ℝ := fun x => if x ≤ 4 * r₀ then g1 x else 0
  have htail : ∀ x, HasDerivAt tail (if x ≤ 4 * r₀ then g1' x else 0) x := by
    intro x
    rcases lt_trichotomy x (4 * r₀) with hlt | rfl | hgt
    · rw [if_pos (le_of_lt hlt)]
      exact hasDerivAt_ite_lt_left hlt (hg1 x)
    · rw [if_pos le_rfl]
      have hdiv : (4 * r₀ - 2 * r₀) / (2 * r₀) = 1 := by field_simp; ring
      have hval : g1 (4 * r₀) = 0 := by dsimp [g1]; rw [hdiv, smoothRamp_one]; ring
      have hder : g1' (4 * r₀) = 0 := by dsimp [g1']; rw [hdiv, smoothRamp'_one]; ring
      rw [hder]
      exact hasDerivAt_ite_le hval (by rw [← hder]; exact hg1 _) (hasDerivAt_const _ _)
    · rw [if_neg (not_le.mpr hgt)]
      exact hasDerivAt_ite_gt_right hgt (hasDerivAt_const _ _)
  have hEq : cutoffPhi r₀ = fun x => if x ≤ 2 * r₀ then 1 else tail x := rfl
  rw [hEq]
  rcases lt_trichotomy r (2 * r₀) with hlt | rfl | hgt
  · unfold cutoffPhi'; rw [if_pos (le_of_lt hlt)]
    exact hasDerivAt_ite_lt_left hlt (hasDerivAt_const r 1)
  · unfold cutoffPhi'; rw [if_pos le_rfl]
    have hdiv : (2 * r₀ - 2 * r₀) / (2 * r₀) = 0 := by simp
    have hval : (1 : ℝ) = tail (2 * r₀) := by
      dsimp [tail, g1]; rw [if_pos (by linarith), hdiv, smoothRamp_zero]; ring
    have hder : (if 2 * r₀ ≤ 4 * r₀ then g1' (2 * r₀) else 0) = 0 := by
      rw [if_pos (by linarith)]; dsimp [g1']; rw [hdiv, smoothRamp'_zero]; ring
    exact hasDerivAt_ite_le hval (hasDerivAt_const _ _) (by rw [← hder]; exact htail _)
  · unfold cutoffPhi'; rw [if_neg (not_le.mpr hgt)]
    exact hasDerivAt_ite_gt_right hgt (htail r)

lemma hasDerivAt_cutoffH {r₀ ε : ℝ} (hr₀ : 0 < r₀) (hε : 0 < ε) (r : ℝ) :
    HasDerivAt (cutoffH r₀ ε) (cutoffH' r₀ ε r) r := by
  let L := 36 * r₀ / ε
  have hL : 0 < L := by positivity
  let f1 : ℝ → ℝ := fun x => 4 * x * smoothRamp ((x - r₀) / r₀)
  let f1' : ℝ → ℝ := fun x => 4 * smoothRamp ((x - r₀) / r₀) + 4 * x * (smoothRamp' ((x - r₀) / r₀) / r₀)
  have hf1 : ∀ x, HasDerivAt f1 (f1' x) x := by
    intro x
    have ha : HasDerivAt (fun y : ℝ => 4 * y) 4 x := by simpa using (hasDerivAt_id x).const_mul 4
    have haff : HasDerivAt (fun y : ℝ => (y - r₀) / r₀) (1 / r₀) x := by
      simpa using ((hasDerivAt_id x).sub_const r₀).div_const r₀
    have hb := (hasDerivAt_smoothRamp ((x - r₀) / r₀)).comp x haff
    refine (ha.mul hb).congr_of_eventuallyEq (Filter.Eventually.of_forall fun y => by simp [f1]) |>.congr_deriv ?_
    dsimp [f1']; ring
  let f2 : ℝ → ℝ := fun x => 4 * x
  have hf2 : ∀ x, HasDerivAt f2 4 x := fun x => by simpa using (hasDerivAt_id x).const_mul 4
  let f3 : ℝ → ℝ := fun x => 16 * r₀ + 4 * (x - 4 * r₀) - (2 / r₀) * (x - 4 * r₀) ^ 2
  let f3' : ℝ → ℝ := fun x => 4 - (4 / r₀) * (x - 4 * r₀)
  have hf3 : ∀ x, HasDerivAt f3 (f3' x) x := by
    intro x
    have hsub : HasDerivAt (fun y : ℝ => y - 4 * r₀) 1 x := by
      simpa using (hasDerivAt_id x).sub_const (4 * r₀)
    have h1 := (hasDerivAt_const x (16 * r₀)).add (hsub.const_mul 4)
    have h2 := ((hasDerivAt_pow 2 (x - 4 * r₀)).comp x hsub).const_mul (2 / r₀)
    refine (h1.sub h2).congr_of_eventuallyEq (Filter.Eventually.of_forall fun y => by simp [f3]) |>.congr_deriv ?_
    dsimp [f3']; ring
  let f4 : ℝ → ℝ := fun x => 18 * r₀ * (1 - smoothRamp ((x - 5 * r₀) / L))
  let f4' : ℝ → ℝ := fun x => -(18 * r₀ * (smoothRamp' ((x - 5 * r₀) / L) / L))
  have hf4 : ∀ x, HasDerivAt f4 (f4' x) x := by
    intro x
    have haff : HasDerivAt (fun y : ℝ => (y - 5 * r₀) / L) (1 / L) x := by
      simpa using ((hasDerivAt_id x).sub_const (5 * r₀)).div_const L
    have hc := (hasDerivAt_smoothRamp ((x - 5 * r₀) / L)).comp x haff
    have hd := ((hasDerivAt_const x (1 : ℝ)).sub hc).const_mul (18 * r₀)
    refine hd.congr_of_eventuallyEq (Filter.Eventually.of_forall fun y => by simp [f4]) |>.congr_deriv ?_
    dsimp [f4']; ring
  -- Glue from right to left
  let t4 : ℝ → ℝ := fun x => if x ≤ 5 * r₀ + L then f4 x else 0
  have ht4 : ∀ x, HasDerivAt t4 (if x ≤ 5 * r₀ + L then f4' x else 0) x := by
    intro x
    rcases lt_trichotomy x (5 * r₀ + L) with hlt | rfl | hgt
    · rw [if_pos (le_of_lt hlt)]; exact hasDerivAt_ite_lt_left hlt (hf4 x)
    · rw [if_pos le_rfl]
      have hdiv : (5 * r₀ + L - 5 * r₀) / L = 1 := by field_simp; ring
      have hval : f4 (5 * r₀ + L) = 0 := by dsimp [f4]; rw [hdiv, smoothRamp_one]; ring
      have hder : f4' (5 * r₀ + L) = 0 := by dsimp [f4']; rw [hdiv, smoothRamp'_one]; ring
      rw [hder]
      exact hasDerivAt_ite_le hval (by rw [← hder]; exact hf4 _) (hasDerivAt_const _ _)
    · rw [if_neg (not_le.mpr hgt)]; exact hasDerivAt_ite_gt_right hgt (hasDerivAt_const _ _)
  let t3 : ℝ → ℝ := fun x => if x ≤ 5 * r₀ then f3 x else t4 x
  have ht3 : ∀ x, HasDerivAt t3 (if x ≤ 5 * r₀ then f3' x else if x ≤ 5 * r₀ + L then f4' x else 0) x := by
    intro x
    rcases lt_trichotomy x (5 * r₀) with hlt | rfl | hgt
    · rw [if_pos (le_of_lt hlt)]; exact hasDerivAt_ite_lt_left hlt (hf3 x)
    · rw [if_pos le_rfl]
      have hval : f3 (5 * r₀) = t4 (5 * r₀) := by
        dsimp [t4, f3, f4]; rw [if_pos (by linarith)]; simp [smoothRamp_zero]; field_simp; ring
      have hder3 : f3' (5 * r₀) = 0 := by dsimp [f3']; field_simp; ring
      have hder4 : (if 5 * r₀ ≤ 5 * r₀ + L then f4' (5 * r₀) else 0) = 0 := by
        rw [if_pos (by linarith)]; dsimp [f4']; simp [smoothRamp'_zero]
      rw [hder3]
      exact hasDerivAt_ite_le hval (by rw [← hder3]; exact hf3 _) (by rw [← hder4]; exact ht4 _)
    · rw [if_neg (not_le.mpr hgt)]; exact hasDerivAt_ite_gt_right hgt (ht4 x)
  let t2 : ℝ → ℝ := fun x => if x ≤ 4 * r₀ then f2 x else t3 x
  have ht2 : ∀ x, HasDerivAt t2 (if x ≤ 4 * r₀ then 4 else if x ≤ 5 * r₀ then f3' x else if x ≤ 5 * r₀ + L then f4' x else 0) x := by
    intro x
    rcases lt_trichotomy x (4 * r₀) with hlt | rfl | hgt
    · rw [if_pos (le_of_lt hlt)]; exact hasDerivAt_ite_lt_left hlt (hf2 x)
    · rw [if_pos le_rfl]
      have hval : f2 (4 * r₀) = t3 (4 * r₀) := by
        dsimp [t3, f2, f3]; rw [if_pos (by linarith)]; ring
      have hder3 : (if 4 * r₀ ≤ 5 * r₀ then f3' (4 * r₀) else if 4 * r₀ ≤ 5 * r₀ + L then f4' (4 * r₀) else 0) = 4 := by
        rw [if_pos (by linarith)]; dsimp [f3']; ring
      exact hasDerivAt_ite_le hval (hf2 (4 * r₀)) ((ht3 (4 * r₀)).congr_deriv hder3)
    · rw [if_neg (not_le.mpr hgt)]; exact hasDerivAt_ite_gt_right hgt (ht3 x)
  let t1 : ℝ → ℝ := fun x => if x ≤ 2 * r₀ then f1 x else t2 x
  have ht1 : ∀ x, HasDerivAt t1 (if x ≤ 2 * r₀ then f1' x else if x ≤ 4 * r₀ then 4 else if x ≤ 5 * r₀ then f3' x else if x ≤ 5 * r₀ + L then f4' x else 0) x := by
    intro x
    rcases lt_trichotomy x (2 * r₀) with hlt | rfl | hgt
    · rw [if_pos (le_of_lt hlt)]; exact hasDerivAt_ite_lt_left hlt (hf1 x)
    · rw [if_pos le_rfl]
      have hdiv : (2 * r₀ - r₀) / r₀ = 1 := by field_simp; ring
      have hval : f1 (2 * r₀) = t2 (2 * r₀) := by
        dsimp [t2, f1, f2]; rw [if_pos (by linarith), hdiv, smoothRamp_one]; ring
      have hder1 : f1' (2 * r₀) = 4 := by
        dsimp [f1']; rw [hdiv, smoothRamp_one, smoothRamp'_one]; ring
      have hder2 : (if 2 * r₀ ≤ 4 * r₀ then (4 : ℝ) else if 2 * r₀ ≤ 5 * r₀ then f3' (2 * r₀) else if 2 * r₀ ≤ 5 * r₀ + L then f4' (2 * r₀) else 0) = 4 := by
        rw [if_pos (by linarith)]
      rw [hder1]
      exact hasDerivAt_ite_le hval (by rw [← hder1]; exact hf1 _) (by rw [← hder2]; exact ht2 _)
    · rw [if_neg (not_le.mpr hgt)]; exact hasDerivAt_ite_gt_right hgt (ht2 x)
  have hEq : cutoffH r₀ ε = fun x => if x ≤ r₀ then 0 else t1 x := rfl
  rw [hEq]
  rcases lt_trichotomy r r₀ with hlt | heq | hgt
  · unfold cutoffH'; rw [if_pos (le_of_lt hlt)]
    exact hasDerivAt_ite_lt_left hlt (hasDerivAt_const r 0)
  · subst heq
    unfold cutoffH'; rw [if_pos le_rfl]
    have hdiv : (r - r) / r = 0 := by simp
    have hval : (0 : ℝ) = t1 r := by
      dsimp [t1, f1]; rw [if_pos (by linarith), hdiv, smoothRamp_zero]; ring
    have hder1 : (if r ≤ 2 * r then f1' r else if r ≤ 4 * r then 4 else if r ≤ 5 * r then f3' r else if r ≤ 5 * r + L then f4' r else 0) = 0 := by
      rw [if_pos (by linarith)]; dsimp [f1']; rw [hdiv, smoothRamp_zero, smoothRamp'_zero]; ring
    exact hasDerivAt_ite_le hval (hasDerivAt_const r 0) (by rw [← hder1]; exact ht1 r)
  · unfold cutoffH'; rw [if_neg (not_le.mpr hgt)]
    exact hasDerivAt_ite_gt_right hgt (ht1 r)

lemma hasDerivAt_cutoffPsi {r₀ ε : ℝ} (hr₀ : 0 < r₀) (hε : 0 < ε) (r : ℝ) :
    HasDerivAt (cutoffPsi r₀ ε) (cutoffPsi' r₀ ε r) r := by
  have hdiv : ∀ x, 0 < x → HasDerivAt (fun y => cutoffH r₀ ε y / y)
      ((cutoffH' r₀ ε x * x - cutoffH r₀ ε x) / x ^ 2) x := by
    intro x hx
    have h := (hasDerivAt_cutoffH hr₀ hε x).div (hasDerivAt_id x) (ne_of_gt hx)
    refine h.congr_of_eventuallyEq (Filter.Eventually.of_forall fun y => by simp) |>.congr_deriv ?_
    dsimp; ring
  unfold cutoffPsi cutoffPsi'
  rcases lt_trichotomy r r₀ with hlt | heq | hgt
  · rw [if_pos (le_of_lt hlt)]
    exact hasDerivAt_ite_lt_left hlt (hasDerivAt_const r 0)
  · subst heq
    rw [if_pos le_rfl]
    have hH0 : cutoffH r ε r = 0 := by unfold cutoffH; rw [if_pos le_rfl]
    have hH'0 : cutoffH' r ε r = 0 := by unfold cutoffH'; rw [if_pos le_rfl]
    have hval : (0 : ℝ) = cutoffH r ε r / r := by rw [hH0, zero_div]
    have hder : (cutoffH' r ε r * r - cutoffH r ε r) / r ^ 2 = 0 := by
      rw [hH0, hH'0]; ring
    exact hasDerivAt_ite_le hval (hasDerivAt_const r 0) (by rw [← hder]; exact hdiv r hr₀)
  · rw [if_neg (not_le.mpr hgt)]
    exact hasDerivAt_ite_gt_right hgt (hdiv r (lt_trans hr₀ hgt))

lemma cutoffH_bounds {r₀ ε : ℝ} (hr₀ : 0 < r₀) (hε : 0 < ε) (r : ℝ) :
    0 ≤ cutoffH r₀ ε r ∧ cutoffH r₀ ε r ≤ 18 * r₀ := by
  unfold cutoffH
  split_ifs with h1 h2 h3 h4 h5
  · exact ⟨le_rfl, by linarith⟩
  · have ht0 : 0 ≤ (r - r₀) / r₀ := div_nonneg (by linarith) (le_of_lt hr₀)
    have ht1 : (r - r₀) / r₀ ≤ 1 := (div_le_one hr₀).mpr (by linarith)
    have hm := smoothRamp_mem_Icc ht0 ht1
    exact ⟨by nlinarith, by nlinarith⟩
  · exact ⟨by linarith, by linarith⟩
  · have hd0 : 0 ≤ r - 4 * r₀ := by linarith
    have hd1 : r - 4 * r₀ ≤ r₀ := by linarith
    have hsq1 : (2 / r₀) * (r - 4 * r₀) ^ 2 ≤ 2 * (r - 4 * r₀) := by
      have : (2 / r₀) * (r - 4 * r₀) ^ 2 = 2 * (r - 4 * r₀) * ((r - 4 * r₀) / r₀) := by ring
      rw [this]
      have hle : (r - 4 * r₀) / r₀ ≤ 1 := (div_le_one hr₀).mpr hd1
      nlinarith
    have hq : 18 * r₀ - (16 * r₀ + 4 * (r - 4 * r₀) - (2 / r₀) * (r - 4 * r₀) ^ 2) =
        (2 / r₀) * (r - 5 * r₀) ^ 2 := by field_simp; ring
    have hq_nn : 0 ≤ (2 / r₀) * (r - 5 * r₀) ^ 2 := by positivity
    exact ⟨by linarith, by linarith⟩
  · have hL : 0 < 36 * r₀ / ε := by positivity
    have ht0 : 0 ≤ (r - 5 * r₀) / (36 * r₀ / ε) := div_nonneg (by linarith) (le_of_lt hL)
    have ht1 : (r - 5 * r₀) / (36 * r₀ / ε) ≤ 1 := (div_le_one hL).mpr (by linarith)
    have hm := smoothRamp_mem_Icc ht0 ht1
    exact ⟨by nlinarith, by nlinarith⟩
  · exact ⟨le_rfl, by linarith⟩

lemma cutoffH_eq_zero_of_ge {r₀ ε r : ℝ} (hr₀ : 0 < r₀) (hε : 0 < ε)
    (hr : 5 * r₀ + 36 * r₀ / ε ≤ r) : cutoffH r₀ ε r = 0 := by
  have hL : 0 < 36 * r₀ / ε := by positivity
  unfold cutoffH
  rw [if_neg (by linarith), if_neg (by linarith), if_neg (by linarith), if_neg (by linarith)]
  by_cases h5 : r ≤ 5 * r₀ + 36 * r₀ / ε
  · have heq : r = 5 * r₀ + 36 * r₀ / ε := le_antisymm h5 hr
    rw [if_pos h5, heq]
    have hdiv : (5 * r₀ + 36 * r₀ / ε - 5 * r₀) / (36 * r₀ / ε) = 1 := by field_simp; ring
    rw [hdiv, smoothRamp_one]; ring
  · rw [if_neg h5]

lemma cutoffPhi'_abs_le {r₀ : ℝ} (hr₀ : 0 < r₀) (r : ℝ) :
    |cutoffPhi' r₀ r| ≤ 3 / (4 * r₀) := by
  unfold cutoffPhi'
  split_ifs with h1 h2
  · simp; positivity
  · have ht0 : 0 ≤ (r - 2 * r₀) / (2 * r₀) := div_nonneg (by linarith) (by linarith)
    have ht1 : (r - 2 * r₀) / (2 * r₀) ≤ 1 := (div_le_one (by linarith)).mpr (by linarith)
    have hm := smoothRamp'_mem_Icc ht0 ht1
    rw [abs_neg, abs_of_nonneg (div_nonneg hm.1 (by linarith))]
    rw [div_le_div_iff₀ (by linarith) (by linarith)]
    nlinarith
  · simp; positivity

/-- Key quadratic-form inequality for `cutoffPhi'` and `cutoffH'`. -/
lemma cutoff_quadratic_ineq {r₀ ε : ℝ} (hr₀ : 0 < r₀) (hε : 0 < ε)
    {r a b : ℝ} (hr : 0 < r) (ha : 0 ≤ a) (hb : 0 ≤ b) :
    -(cutoffH' r₀ ε r) * a ^ 2 + r * |cutoffPhi' r₀ r| * a * b - (cutoffH r₀ ε r / r) * b ^ 2
      ≤ ε * (a ^ 2 + b ^ 2) := by
  have hHnn : 0 ≤ cutoffH r₀ ε r / r := div_nonneg (cutoffH_bounds hr₀ hε r).1 (le_of_lt hr)
  by_cases h1 : r ≤ r₀
  · have hφ : cutoffPhi' r₀ r = 0 := by unfold cutoffPhi'; rw [if_pos (by linarith)]
    have hH' : cutoffH' r₀ ε r = 0 := by unfold cutoffH'; rw [if_pos h1]
    rw [hφ, hH', abs_zero]
    nlinarith [sq_nonneg a, sq_nonneg b]
  · by_cases h2 : r ≤ 2 * r₀
    · have hφ : cutoffPhi' r₀ r = 0 := by unfold cutoffPhi'; rw [if_pos h2]
      have ht0 : 0 ≤ (r - r₀) / r₀ := div_nonneg (by linarith) (le_of_lt hr₀)
      have ht1 : (r - r₀) / r₀ ≤ 1 := (div_le_one hr₀).mpr (by linarith)
      have hH'_nn : 0 ≤ cutoffH' r₀ ε r := by
        unfold cutoffH'; rw [if_neg h1, if_pos h2]
        have hm := smoothRamp_mem_Icc ht0 ht1
        have hm' := smoothRamp'_mem_Icc ht0 ht1
        have : 0 ≤ smoothRamp' ((r - r₀) / r₀) / r₀ := div_nonneg hm'.1 (le_of_lt hr₀)
        nlinarith
      rw [hφ, abs_zero]
      nlinarith [sq_nonneg a, sq_nonneg b]
    · by_cases h3 : r ≤ 4 * r₀
      · have hH' : cutoffH' r₀ ε r = 4 := by
          unfold cutoffH'; rw [if_neg h1, if_neg h2, if_pos h3]
        have hH : cutoffH r₀ ε r = 4 * r := by
          unfold cutoffH; rw [if_neg h1, if_neg h2, if_pos h3]
        have hHdiv : cutoffH r₀ ε r / r = 4 := by rw [hH]; field_simp
        have hrφ : r * |cutoffPhi' r₀ r| ≤ 3 := by
          calc r * |cutoffPhi' r₀ r|
              ≤ (4 * r₀) * (3 / (4 * r₀)) :=
                mul_le_mul h3 (cutoffPhi'_abs_le hr₀ r) (abs_nonneg _) (by linarith)
            _ = 3 := by field_simp
        rw [hH', hHdiv]
        have hab : r * |cutoffPhi' r₀ r| * a * b ≤ 3 * (a * b) := by
          have : r * |cutoffPhi' r₀ r| * (a * b) ≤ 3 * (a * b) :=
            mul_le_mul_of_nonneg_right hrφ (mul_nonneg ha hb)
          linarith
        nlinarith [sq_nonneg (a - b), sq_nonneg a, sq_nonneg b]
      · have hφ : cutoffPhi' r₀ r = 0 := by
          unfold cutoffPhi'; rw [if_neg h2, if_neg h3]
        rw [hφ, abs_zero]
        by_cases h4 : r ≤ 5 * r₀
        · have hH'_nn : 0 ≤ cutoffH' r₀ ε r := by
            unfold cutoffH'; rw [if_neg h1, if_neg h2, if_neg h3, if_pos h4]
            have : (r - 4 * r₀) / r₀ ≤ 1 := (div_le_one hr₀).mpr (by linarith)
            have : (4 / r₀) * (r - 4 * r₀) = 4 * ((r - 4 * r₀) / r₀) := by ring
            linarith
          nlinarith [sq_nonneg a, sq_nonneg b]
        · by_cases h5 : r ≤ 5 * r₀ + 36 * r₀ / ε
          · have hL : 0 < 36 * r₀ / ε := by positivity
            have ht0 : 0 ≤ (r - 5 * r₀) / (36 * r₀ / ε) := div_nonneg (by linarith) (le_of_lt hL)
            have ht1 : (r - 5 * r₀) / (36 * r₀ / ε) ≤ 1 := (div_le_one hL).mpr (by linarith)
            have hm' := smoothRamp'_mem_Icc ht0 ht1
            have hnegH' : -(cutoffH' r₀ ε r) ≤ ε := by
              unfold cutoffH'
              rw [if_neg h1, if_neg h2, if_neg h3, if_neg h4, if_pos h5]
              have hsimp : 18 * r₀ * (smoothRamp' ((r - 5 * r₀) / (36 * r₀ / ε)) / (36 * r₀ / ε)) =
                  (ε / 2) * smoothRamp' ((r - 5 * r₀) / (36 * r₀ / ε)) := by
                field_simp; ring
              rw [neg_neg, hsimp]
              nlinarith
            nlinarith [sq_nonneg a, sq_nonneg b]
          · have hH' : cutoffH' r₀ ε r = 0 := by
              unfold cutoffH'
              rw [if_neg h1, if_neg h2, if_neg h3, if_neg h4, if_neg h5]
            rw [hH']
            nlinarith [sq_nonneg a, sq_nonneg b]

/-- Radial cutoff map `p ↦ φ(‖p‖) • p`. -/
def radialCutPhiMap {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]
    (r₀ : ℝ) (p : E) : E :=
  cutoffPhi r₀ ‖p‖ • p

/-- Radial damping map `p ↦ ψ(‖p‖) • p`. -/
def radialCutPsiMap {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]
    (r₀ ε : ℝ) (p : E) : E :=
  cutoffPsi r₀ ε ‖p‖ • p

/-- Signed radial cutoff of skew-symmetric linear operator `T` (minus sign, for low modes `P`). -/
def radialCutMap {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]
    (r₀ ε L : ℝ) (T : E →L[ℝ] E) (p : E) : E :=
  cutoffPhi r₀ ‖p‖ • T p - (L * cutoffPsi r₀ ε ‖p‖) • p

/-- Signed radial cutoff of skew-symmetric linear operator `T` (plus sign, for high modes `Q`). -/
def radialCutMapPlus {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]
    (r₀ ε L : ℝ) (T : E →L[ℝ] E) (p : E) : E :=
  cutoffPhi r₀ ‖p‖ • T p + (L * cutoffPsi r₀ ε ‖p‖) • p

lemma radialCutMap_eq_on_ball {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]
    {r₀ ε L : ℝ} (hr₀ : 0 < r₀) (T : E →L[ℝ] E) {p : E} (hp : ‖p‖ ≤ r₀) :
    radialCutMap r₀ ε L T p = T p := by
  unfold radialCutMap
  rw [cutoffPhi_eq_one hr₀ hp, cutoffPsi_eq_zero_le hr₀ hp]
  simp

lemma radialCutMapPlus_eq_on_ball {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]
    {r₀ ε L : ℝ} (hr₀ : 0 < r₀) (T : E →L[ℝ] E) {p : E} (hp : ‖p‖ ≤ r₀) :
    radialCutMapPlus r₀ ε L T p = T p := by
  unfold radialCutMapPlus
  rw [cutoffPhi_eq_one hr₀ hp, cutoffPsi_eq_zero_le hr₀ hp]
  simp

lemma radialCutPhiMap_norm_le {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]
    {r₀ : ℝ} (hr₀ : 0 < r₀) (p : E) :
    ‖radialCutPhiMap r₀ p‖ ≤ 4 * r₀ := by
  unfold radialCutPhiMap
  rw [norm_smul, Real.norm_eq_abs]
  by_cases h : 4 * r₀ ≤ ‖p‖
  · rw [cutoffPhi_eq_zero hr₀ h]; simp; linarith
  · push Not at h
    have hm := cutoffPhi_mem_Icc hr₀ ‖p‖
    rw [abs_of_nonneg hm.1]
    nlinarith [norm_nonneg p]

lemma radialCutPsiMap_norm_le {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]
    {r₀ ε : ℝ} (hr₀ : 0 < r₀) (hε : 0 < ε) (p : E) :
    ‖radialCutPsiMap r₀ ε p‖ ≤ 18 * r₀ := by
  unfold radialCutPsiMap cutoffPsi
  by_cases h : ‖p‖ ≤ r₀
  · rw [if_pos h]; simp; linarith
  · rw [if_neg h, norm_smul, Real.norm_eq_abs]
    have hpos : 0 < ‖p‖ := lt_of_lt_of_le hr₀ (le_of_not_ge h)
    have hH := cutoffH_bounds hr₀ hε ‖p‖
    rw [abs_of_nonneg (div_nonneg hH.1 (le_of_lt hpos)), div_mul_cancel₀ _ (ne_of_gt hpos)]
    exact hH.2

lemma radialCutMap_norm_le {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]
    {r₀ ε L : ℝ} (hr₀ : 0 < r₀) (hε : 0 < ε) (hL : 0 < L)
    {T : E →L[ℝ] E} (hT : ‖T‖ ≤ L) (p : E) :
    ‖radialCutMap r₀ ε L T p‖ ≤ 22 * L * r₀ := by
  unfold radialCutMap
  have h1 : ‖cutoffPhi r₀ ‖p‖ • T p‖ ≤ 4 * L * r₀ := by
    have heq : cutoffPhi r₀ ‖p‖ • T p = T (radialCutPhiMap r₀ p) := by
      unfold radialCutPhiMap; rw [map_smul]
    rw [heq]
    calc ‖T (radialCutPhiMap r₀ p)‖ ≤ ‖T‖ * ‖radialCutPhiMap r₀ p‖ := T.le_opNorm _
      _ ≤ L * (4 * r₀) := mul_le_mul hT (radialCutPhiMap_norm_le hr₀ p) (norm_nonneg _) (le_of_lt hL)
      _ = 4 * L * r₀ := by ring
  have h2 : ‖(L * cutoffPsi r₀ ε ‖p‖) • p‖ ≤ 18 * L * r₀ := by
    have heq : (L * cutoffPsi r₀ ε ‖p‖) • p = L • radialCutPsiMap r₀ ε p := by
      unfold radialCutPsiMap; rw [mul_smul]
    rw [heq, norm_smul, Real.norm_eq_abs, abs_of_pos hL]
    have := radialCutPsiMap_norm_le hr₀ hε p
    nlinarith
  calc ‖cutoffPhi r₀ ‖p‖ • T p - (L * cutoffPsi r₀ ε ‖p‖) • p‖
      ≤ ‖cutoffPhi r₀ ‖p‖ • T p‖ + ‖(L * cutoffPsi r₀ ε ‖p‖) • p‖ := norm_sub_le _ _
    _ ≤ 4 * L * r₀ + 18 * L * r₀ := add_le_add h1 h2
    _ = 22 * L * r₀ := by ring

lemma radialCutMapPlus_norm_le {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]
    {r₀ ε L : ℝ} (hr₀ : 0 < r₀) (hε : 0 < ε) (hL : 0 < L)
    {T : E →L[ℝ] E} (hT : ‖T‖ ≤ L) (p : E) :
    ‖radialCutMapPlus r₀ ε L T p‖ ≤ 22 * L * r₀ := by
  have heq : radialCutMapPlus r₀ ε L T p = -radialCutMap r₀ ε L (-T) p := by
    unfold radialCutMapPlus radialCutMap
    simp [sub_eq_add_neg, add_comm]
  rw [heq, norm_neg]
  exact radialCutMap_norm_le hr₀ hε hL (by simpa using hT) p

/-- General Lipschitz helper for compactly supported radial maps `p ↦ f(‖p‖) • p`. -/
lemma radial_smul_lipschitz {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]
    {f : ℝ → ℝ} {M Lf R : ℝ} (hM : 0 ≤ M) (hLf : 0 ≤ Lf) (hR : 0 ≤ R)
    (hf_bdd : ∀ r, |f r| ≤ M)
    (hf_lip : ∀ r₁ r₂, |f r₁ - f r₂| ≤ Lf * |r₁ - r₂|)
    (hf_supp : ∀ r, R ≤ r → f r = 0) :
    ∃ C : ℝ≥0, LipschitzWith C (fun p : E => f ‖p‖ • p) := by
  refine ⟨⟨M + Lf * R, by positivity⟩, LipschitzWith.of_dist_le_mul fun p₁ p₂ => ?_⟩
  rw [dist_eq_norm, dist_eq_norm]
  change ‖f ‖p₁‖ • p₁ - f ‖p₂‖ • p₂‖ ≤ (M + Lf * R) * ‖p₁ - p₂‖
  by_cases h1 : R ≤ ‖p₁‖
  · by_cases h2 : R ≤ ‖p₂‖
    · rw [hf_supp _ h1, hf_supp _ h2]; simp; positivity
    · push Not at h2
      have hdecomp : f ‖p₁‖ • p₁ - f ‖p₂‖ • p₂ =
          f ‖p₁‖ • (p₁ - p₂) + (f ‖p₁‖ - f ‖p₂‖) • p₂ := by
        rw [smul_sub, sub_smul]; abel
      rw [hdecomp]
      have ha : ‖f ‖p₁‖ • (p₁ - p₂)‖ ≤ M * ‖p₁ - p₂‖ := by
        rw [norm_smul, Real.norm_eq_abs]
        exact mul_le_mul_of_nonneg_right (hf_bdd _) (norm_nonneg _)
      have hb : ‖(f ‖p₁‖ - f ‖p₂‖) • p₂‖ ≤ Lf * R * ‖p₁ - p₂‖ := by
        rw [norm_smul, Real.norm_eq_abs]
        calc |f ‖p₁‖ - f ‖p₂‖| * ‖p₂‖
            ≤ (Lf * |‖p₁‖ - ‖p₂‖|) * R :=
              mul_le_mul (hf_lip _ _) (le_of_lt h2) (norm_nonneg _) (by positivity)
          _ ≤ (Lf * ‖p₁ - p₂‖) * R :=
              mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left (abs_norm_sub_norm_le p₁ p₂) hLf) hR
          _ = Lf * R * ‖p₁ - p₂‖ := by ring
      calc ‖f ‖p₁‖ • (p₁ - p₂) + (f ‖p₁‖ - f ‖p₂‖) • p₂‖
          ≤ ‖f ‖p₁‖ • (p₁ - p₂)‖ + ‖(f ‖p₁‖ - f ‖p₂‖) • p₂‖ := norm_add_le _ _
        _ ≤ M * ‖p₁ - p₂‖ + Lf * R * ‖p₁ - p₂‖ := add_le_add ha hb
        _ = (M + Lf * R) * ‖p₁ - p₂‖ := by ring
  · push Not at h1
    have hdecomp : f ‖p₁‖ • p₁ - f ‖p₂‖ • p₂ =
        f ‖p₂‖ • (p₁ - p₂) + (f ‖p₁‖ - f ‖p₂‖) • p₁ := by
      rw [smul_sub, sub_smul]; abel
    rw [hdecomp]
    have ha : ‖f ‖p₂‖ • (p₁ - p₂)‖ ≤ M * ‖p₁ - p₂‖ := by
      rw [norm_smul, Real.norm_eq_abs]
      exact mul_le_mul_of_nonneg_right (hf_bdd _) (norm_nonneg _)
    have hb : ‖(f ‖p₁‖ - f ‖p₂‖) • p₁‖ ≤ Lf * R * ‖p₁ - p₂‖ := by
      rw [norm_smul, Real.norm_eq_abs]
      calc |f ‖p₁‖ - f ‖p₂‖| * ‖p₁‖
          ≤ (Lf * |‖p₁‖ - ‖p₂‖|) * R :=
            mul_le_mul (hf_lip _ _) (le_of_lt h1) (norm_nonneg _) (by positivity)
        _ ≤ (Lf * ‖p₁ - p₂‖) * R :=
            mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left (abs_norm_sub_norm_le p₁ p₂) hLf) hR
        _ = Lf * R * ‖p₁ - p₂‖ := by ring
    calc ‖f ‖p₂‖ • (p₁ - p₂) + (f ‖p₁‖ - f ‖p₂‖) • p₁‖
        ≤ ‖f ‖p₂‖ • (p₁ - p₂)‖ + ‖(f ‖p₁‖ - f ‖p₂‖) • p₁‖ := norm_add_le _ _
      _ ≤ M * ‖p₁ - p₂‖ + Lf * R * ‖p₁ - p₂‖ := add_le_add ha hb
      _ = (M + Lf * R) * ‖p₁ - p₂‖ := by ring

/-- MVT Lipschitz bound for a differentiable `f : ℝ → ℝ` with `|f' x| ≤ K`. -/
lemma lipschitz_of_hasDerivAt_bound {f f' : ℝ → ℝ} {K : ℝ} (hK : 0 ≤ K)
    (hd : ∀ x, HasDerivAt f (f' x) x) (hb : ∀ x, |f' x| ≤ K) (x y : ℝ) :
    |f x - f y| ≤ K * |x - y| := by
  have hle : ∀ a b : ℝ, a ≤ b → |f b - f a| ≤ K * (b - a) := by
    intro a b hab
    rcases eq_or_lt_of_le hab with rfl | hlt
    · simp
    · have hcont : ContinuousOn f (Set.Icc a b) :=
        fun z _ => (hd z).continuousAt.continuousWithinAt
      have hdiff : ∀ z ∈ Set.Ioo a b, HasDerivAt f (f' z) z := fun z _ => hd z
      rcases exists_hasDerivAt_eq_slope f f' hlt hcont hdiff with ⟨c, _, hc⟩
      have hfb : f b - f a = f' c * (b - a) := by
        have hne : b - a ≠ 0 := sub_ne_zero.mpr (ne_of_gt hlt)
        field_simp at hc
        linarith
      rw [hfb, abs_mul, abs_of_pos (sub_pos.mpr hlt)]
      exact mul_le_mul_of_nonneg_right (hb c) (sub_nonneg.mpr hab)
  rcases le_total x y with hxy | hyx
  · rw [abs_sub_comm (f x), abs_sub_comm x, abs_of_nonneg (sub_nonneg.mpr hxy)]
    exact hle x y hxy
  · rw [abs_of_nonneg (sub_nonneg.mpr hyx)]
    exact hle y x hyx

lemma radialCutPhiMap_lipschitz {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]
    {r₀ : ℝ} (hr₀ : 0 < r₀) :
    ∃ C : ℝ≥0, LipschitzWith C (radialCutPhiMap (E := E) r₀) := by
  apply radial_smul_lipschitz (M := 1) (Lf := 3 / (4 * r₀)) (R := 4 * r₀)
    (by norm_num) (by positivity) (by positivity)
  · intro r
    have hm := cutoffPhi_mem_Icc hr₀ r
    rw [abs_of_nonneg hm.1]; exact hm.2
  · intro r₁ r₂
    exact lipschitz_of_hasDerivAt_bound (by positivity)
      (hasDerivAt_cutoffPhi hr₀) (cutoffPhi'_abs_le hr₀) r₁ r₂
  · intro r hr
    exact cutoffPhi_eq_zero hr₀ hr

lemma cutoffH'_abs_le {r₀ ε : ℝ} (hr₀ : 0 < r₀) (hε : 0 < ε) (r : ℝ) :
    |cutoffH' r₀ ε r| ≤ 16 + ε := by
  unfold cutoffH'
  split_ifs with h1 h2 h3 h4 h5
  · simp; positivity
  · have ht0 : 0 ≤ (r - r₀) / r₀ := div_nonneg (by linarith) (le_of_lt hr₀)
    have ht1 : (r - r₀) / r₀ ≤ 1 := (div_le_one hr₀).mpr (by linarith)
    have hm := smoothRamp_mem_Icc ht0 ht1
    have hm' := smoothRamp'_mem_Icc ht0 ht1
    have hnn : 0 ≤ 4 * smoothRamp ((r - r₀) / r₀) + 4 * r * (smoothRamp' ((r - r₀) / r₀) / r₀) := by
      have : 0 ≤ smoothRamp' ((r - r₀) / r₀) / r₀ := div_nonneg hm'.1 (le_of_lt hr₀)
      nlinarith
    rw [abs_of_nonneg hnn]
    have hterm : 4 * r * (smoothRamp' ((r - r₀) / r₀) / r₀) ≤ 12 := by
      have hdiv : r / r₀ ≤ 2 := (div_le_iff₀ hr₀).mpr (by linarith)
      have heq : 4 * r * (smoothRamp' ((r - r₀) / r₀) / r₀) = 4 * (r / r₀) * smoothRamp' ((r - r₀) / r₀) := by ring
      rw [heq]
      nlinarith
    linarith
  · rw [abs_of_pos (by norm_num : (0 : ℝ) < 4)]; linarith
  · have hnn : 0 ≤ 4 - (4 / r₀) * (r - 4 * r₀) := by
      have : (r - 4 * r₀) / r₀ ≤ 1 := (div_le_one hr₀).mpr (by linarith)
      have : (4 / r₀) * (r - 4 * r₀) = 4 * ((r - 4 * r₀) / r₀) := by ring
      linarith
    have hle : 4 - (4 / r₀) * (r - 4 * r₀) ≤ 4 := by
      have : 0 ≤ (4 / r₀) * (r - 4 * r₀) := mul_nonneg (by positivity) (by linarith)
      linarith
    rw [abs_of_nonneg hnn]; linarith
  · have hL : 0 < 36 * r₀ / ε := by positivity
    have ht0 : 0 ≤ (r - 5 * r₀) / (36 * r₀ / ε) := div_nonneg (by linarith) (le_of_lt hL)
    have ht1 : (r - 5 * r₀) / (36 * r₀ / ε) ≤ 1 := (div_le_one hL).mpr (by linarith)
    have hm' := smoothRamp'_mem_Icc ht0 ht1
    have hsimp : 18 * r₀ * (smoothRamp' ((r - 5 * r₀) / (36 * r₀ / ε)) / (36 * r₀ / ε)) =
        (ε / 2) * smoothRamp' ((r - 5 * r₀) / (36 * r₀ / ε)) := by
      field_simp; ring
    rw [abs_neg, hsimp, abs_of_nonneg (by nlinarith)]
    nlinarith
  · simp; positivity

lemma radialCutPsiMap_lipschitz {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]
    {r₀ ε : ℝ} (hr₀ : 0 < r₀) (hε : 0 < ε) :
    ∃ C : ℝ≥0, LipschitzWith C (radialCutPsiMap (E := E) r₀ ε) := by
  let R₁ := 5 * r₀ + 36 * r₀ / ε
  have hR₁ : 0 ≤ R₁ := by positivity
  apply radial_smul_lipschitz (M := 18) (Lf := (34 + ε) / r₀) (R := R₁)
    (by norm_num) (by positivity) hR₁
  · intro r
    unfold cutoffPsi
    split_ifs with h
    · simp
    · have hpos : r₀ < r := lt_of_not_ge h
      have hH := cutoffH_bounds hr₀ hε r
      rw [abs_of_nonneg (div_nonneg hH.1 (lt_trans hr₀ hpos).le)]
      rw [div_le_iff₀ (lt_trans hr₀ hpos)]
      nlinarith
  · intro r₁ r₂
    refine lipschitz_of_hasDerivAt_bound (by positivity) (hasDerivAt_cutoffPsi hr₀ hε) ?_ r₁ r₂
    intro r
    unfold cutoffPsi'
    split_ifs with h
    · simp; positivity
    · have hgt : r₀ < r := lt_of_not_ge h
      have hpos : 0 < r := lt_trans hr₀ hgt
      have hH := cutoffH_bounds hr₀ hε r
      have hH' := cutoffH'_abs_le hr₀ hε r
      rw [abs_div, abs_of_pos (sq_pos_of_pos hpos)]
      have hnum : |cutoffH' r₀ ε r * r - cutoffH r₀ ε r| ≤ (16 + ε) * r + 18 * r₀ := by
        calc |cutoffH' r₀ ε r * r - cutoffH r₀ ε r|
            ≤ |cutoffH' r₀ ε r * r| + |cutoffH r₀ ε r| := abs_sub _ _
          _ = |cutoffH' r₀ ε r| * r + cutoffH r₀ ε r := by
              rw [abs_mul, abs_of_pos hpos, abs_of_nonneg hH.1]
          _ ≤ (16 + ε) * r + 18 * r₀ := by nlinarith
      rw [div_le_div_iff₀ (sq_pos_of_pos hpos) hr₀]
      have hr1 : r₀ * r ≤ r ^ 2 := by nlinarith
      have hr2 : r₀ ^ 2 ≤ r ^ 2 := by nlinarith
      have h1 : ((16 + ε) * r + 18 * r₀) * r₀ ≤ (34 + ε) * r ^ 2 := by nlinarith
      nlinarith
  · intro r hr
    unfold cutoffPsi
    have hgt : r₀ < r := by
      dsimp [R₁] at hr
      have : 0 < 36 * r₀ / ε := by positivity
      linarith
    rw [if_neg (not_le.mpr hgt)]
    rw [cutoffH_eq_zero_of_ge hr₀ hε hr, zero_div]

/-- Main one-sided monotonicity theorem for `radialCutMap` (minus sign, low modes). -/
theorem radialCutMap_monotone_bound {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]
    {r₀ ε L : ℝ} (hr₀ : 0 < r₀) (hε : 0 < ε) (hL : 0 < L)
    {T : E →L[ℝ] E} (hSkew : ∀ x : E, inner ℝ (T x) x = 0) (hT : ‖T‖ ≤ L)
    (p₁ p₂ : E) :
    inner ℝ (radialCutMap r₀ ε L T p₁ - radialCutMap r₀ ε L T p₂) (p₁ - p₂)
      ≤ ε * L * ‖p₁ - p₂‖ ^ 2 := by
  let v : E := p₁ - p₂
  let p : ℝ → E := fun t => p₂ + t • v
  let g : ℝ → ℝ := fun t => inner ℝ (radialCutMap r₀ ε L T (p t)) v
  have hg10 : inner ℝ (radialCutMap r₀ ε L T p₁ - radialCutMap r₀ ε L T p₂) v = g 1 - g 0 := by
    dsimp [g, p, v]
    rw [inner_sub_left]
    simp
  rw [hg10]
  -- Define explicit derivative g' on ℝ
  let g' : ℝ → ℝ := fun t =>
    if ‖p t‖ ≤ r₀ then 0
    else
      cutoffPhi' r₀ ‖p t‖ * (inner ℝ (p t) v / ‖p t‖) * inner ℝ (T (p t)) v -
      L * (cutoffPsi' r₀ ε ‖p t‖ * (inner ℝ (p t) v / ‖p t‖) * inner ℝ (p t) v +
           cutoffPsi r₀ ε ‖p t‖ * ‖v‖ ^ 2)
  -- Show HasDerivAt g (g' t) t for every t : ℝ
  have hdg : ∀ t : ℝ, HasDerivAt g (g' t) t := by
    intro t
    by_cases hlt : ‖p t‖ < r₀
    · -- On the open ball ‖p s‖ < r₀, radialCutMap = T, so g is affine with slope ⟪T v, v⟫ = 0
      have hcont_p : Continuous p := continuous_const.add (continuous_id.smul continuous_const)
      have hev : ∀ᶠ s in 𝓝 t, ‖p s‖ < r₀ :=
        (hcont_p.norm.continuousAt.eventually (Iio_mem_nhds hlt))
      have hcongr : g =ᶠ[𝓝 t] fun s => inner ℝ (T (p₂)) v + s * inner ℝ (T v) v := by
        filter_upwards [hev] with s hs
        dsimp [g, p]
        rw [radialCutMap_eq_on_ball hr₀ T (le_of_lt hs), map_add, map_smul,
          inner_add_left, inner_smul_left]
        simp
      have hder : HasDerivAt (fun s => inner ℝ (T p₂) v + s * inner ℝ (T v) v) (inner ℝ (T v) v) t := by
        simpa using ((hasDerivAt_id t).mul_const (inner ℝ (T v) v)).const_add (inner ℝ (T p₂) v)
      rw [hSkew v] at hder hcongr
      have hgt : g' t = 0 := by dsimp [g']; rw [if_pos (le_of_lt hlt)]
      rw [hgt]
      exact hder.congr_of_eventuallyEq hcongr
    · -- Here ‖p t‖ ≥ r₀ > 0, so r(s) = ‖p s‖ is C¹ near t!
      push Not at hlt
      have hr_pos : 0 < ‖p t‖ := lt_of_lt_of_le hr₀ hlt
      have hp_ne : p t ≠ 0 := norm_ne_zero_iff.mp (ne_of_gt hr_pos)
      -- Derivative of s ↦ ‖p s‖^2 is 2 * ⟪p t, v⟫
      have hsq : HasDerivAt (fun s => ‖p s‖ ^ 2) (2 * inner ℝ (p t) v) t := by
        have hform : (fun s => ‖p s‖ ^ 2) =
            fun s => ‖p₂‖ ^ 2 + 2 * inner ℝ p₂ v * s + ‖v‖ ^ 2 * s ^ 2 := by
          ext s; dsimp [p]
          rw [norm_add_sq_real, norm_smul, Real.norm_eq_abs, inner_smul_right]
          have : |s| ^ 2 = s ^ 2 := sq_abs s
          rw [mul_pow, this]; ring
        rw [hform]
        have h1 := ((hasDerivAt_id t).const_mul (2 * inner ℝ p₂ v)).const_add (‖p₂‖ ^ 2)
        have h2 := (hasDerivAt_pow 2 t).const_mul (‖v‖ ^ 2)
        refine (h1.add h2).congr_of_eventuallyEq (Filter.Eventually.of_forall fun s => by simp) |>.congr_deriv ?_
        dsimp [p]
        rw [inner_add_left, inner_smul_left, real_inner_self_eq_norm_sq]
        simp; ring
      -- Derivative of r(s) = ‖p s‖ = √(‖p s‖^2) is ⟪p t, v⟫ / ‖p t‖
      have hr_deriv : HasDerivAt (fun s => ‖p s‖) (inner ℝ (p t) v / ‖p t‖) t := by
        have hsqrt := (Real.hasDerivAt_sqrt (ne_of_gt (sq_pos_of_pos hr_pos))).comp t hsq
        refine hsqrt.congr_of_eventuallyEq
          (Filter.Eventually.of_forall fun s => by simp [Real.sqrt_sq (norm_nonneg _)]) |>.congr_deriv ?_
        rw [Real.sqrt_sq (le_of_lt hr_pos)]
        field_simp
      -- Derivative of s ↦ inner ℝ (T (p s)) v is ⟪T v, v⟫ = 0
      have hTp : HasDerivAt (fun s => inner ℝ (T (p s)) v) 0 t := by
        have hEq : (fun s => inner ℝ (T (p s)) v) = fun s => inner ℝ (T p₂) v + s * inner ℝ (T v) v := by
          ext s; dsimp [p]
          rw [map_add, map_smul, inner_add_left, inner_smul_left]; simp
        rw [hEq, hSkew v]
        simpa using hasDerivAt_const t (inner ℝ (T p₂) v)
      -- Derivative of s ↦ inner ℝ (p s) v is ‖v‖^2
      have hIp : HasDerivAt (fun s => inner ℝ (p s) v) (‖v‖ ^ 2) t := by
        have hEq : (fun s => inner ℝ (p s) v) = fun s => inner ℝ p₂ v + s * ‖v‖ ^ 2 := by
          ext s; dsimp [p]
          rw [inner_add_left, inner_smul_left, real_inner_self_eq_norm_sq]; simp
        rw [hEq]
        simpa using ((hasDerivAt_id t).mul_const (‖v‖ ^ 2)).const_add (inner ℝ p₂ v)
      -- Combine via product rule!
      have hphi_comp := (hasDerivAt_cutoffPhi hr₀ ‖p t‖).comp t hr_deriv
      have hpsi_comp := (hasDerivAt_cutoffPsi hr₀ hε ‖p t‖).comp t hr_deriv
      have hterm1 := hphi_comp.mul hTp
      have hterm2 := (hpsi_comp.mul hIp).const_mul L
      have hg_eq : g = fun s =>
          cutoffPhi r₀ ‖p s‖ * inner ℝ (T (p s)) v -
          L * (cutoffPsi r₀ ε ‖p s‖ * inner ℝ (p s) v) := by
        ext s; dsimp [g, radialCutMap]
        rw [inner_sub_left, inner_smul_left, inner_smul_left]
        simp [mul_assoc]
      rw [hg_eq]
      have hcomb := hterm1.sub hterm2
      refine hcomb.congr_of_eventuallyEq (Filter.Eventually.of_forall fun s => by simp) |>.congr_deriv ?_
      dsimp [g']
      by_cases heq : ‖p t‖ ≤ r₀
      · have hr_eq : ‖p t‖ = r₀ := le_antisymm heq hlt
        rw [if_pos heq]
        have hφ'0 : cutoffPhi' r₀ ‖p t‖ = 0 := by unfold cutoffPhi'; rw [if_pos (by linarith)]
        have hψ0 : cutoffPsi r₀ ε ‖p t‖ = 0 := cutoffPsi_eq_zero_le hr₀ heq
        have hψ'0 : cutoffPsi' r₀ ε ‖p t‖ = 0 := by unfold cutoffPsi'; rw [if_pos heq]
        rw [hφ'0, hψ0, hψ'0]; ring
      · rw [if_neg heq]; ring
  -- Show g' t ≤ ε * L * ‖v‖^2 for every t : ℝ
  have hgb : ∀ t : ℝ, g' t ≤ ε * L * ‖v‖ ^ 2 := by
    intro t
    dsimp [g']
    split_ifs with hle
    · positivity
    · push Not at hle
      have hr : 0 < ‖p t‖ := lt_trans hr₀ hle
      set r := ‖p t‖
      set x := inner ℝ (p t) v
      set a := |x| / r
      have ha : 0 ≤ a := div_nonneg (abs_nonneg _) (le_of_lt hr)
      -- Orthogonal decomposition v = (x / r^2) p(t) + v_perp
      let v_perp : E := v - (x / r ^ 2) • p t
      set b := ‖v_perp‖
      have hb : 0 ≤ b := norm_nonneg _
      have horth : inner ℝ (p t) v_perp = 0 := by
        dsimp [v_perp]
        rw [inner_sub_right, inner_smul_right, real_inner_self_eq_norm_sq]
        have hrne : r ≠ 0 := ne_of_gt hr
        field_simp; ring
      have hpyth : a ^ 2 + b ^ 2 = ‖v‖ ^ 2 := by
        have hv_eq : v = (x / r ^ 2) • p t + v_perp := by dsimp [v_perp]; abel
        have h1 : ‖v‖ ^ 2 = ‖(x / r ^ 2) • p t‖ ^ 2 + ‖v_perp‖ ^ 2 := by
          conv_lhs => rw [hv_eq]
          rw [norm_add_sq_real, inner_smul_left, horth]
          simp
        rw [h1, norm_smul, Real.norm_eq_abs]
        have h2 : (|x / r ^ 2| * r) ^ 2 = a ^ 2 := by
          dsimp [a]
          rw [abs_div, abs_of_pos (sq_pos_of_pos hr)]
          have hrne : r ≠ 0 := ne_of_gt hr
          field_simp
        rw [h2]
      -- Bound |⟪T(p t), v⟫| ≤ L * r * b using ⟪T(p t), p t⟫ = 0
      have hTpv : |inner ℝ (T (p t)) v| ≤ L * r * b := by
        have hv_eq : v = (x / r ^ 2) • p t + v_perp := by dsimp [v_perp]; abel
        have h1 : inner ℝ (T (p t)) v = inner ℝ (T (p t)) v_perp := by
          conv_lhs => rw [hv_eq]
          rw [inner_add_right, inner_smul_right, hSkew (p t)]
          simp
        rw [h1]
        calc |inner ℝ (T (p t)) v_perp|
            ≤ ‖T (p t)‖ * ‖v_perp‖ := abs_real_inner_le_norm _ _
          _ ≤ (‖T‖ * r) * b := mul_le_mul_of_nonneg_right (T.le_opNorm (p t)) hb
          _ ≤ (L * r) * b := mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_right hT (le_of_lt hr)) hb
      -- Express the cutoffPsi terms in terms of cutoffH and cutoffH'
      have hpsi_val : cutoffPsi r₀ ε r = cutoffH r₀ ε r / r := by
        unfold cutoffPsi; rw [if_neg (not_le.mpr hle)]
      have hpsi'_val : cutoffPsi' r₀ ε r = (cutoffH' r₀ ε r * r - cutoffH r₀ ε r) / r ^ 2 := by
        unfold cutoffPsi'; rw [if_neg (not_le.mpr hle)]
      have hterm1 : cutoffPhi' r₀ r * (x / r) * inner ℝ (T (p t)) v ≤ L * (r * |cutoffPhi' r₀ r| * a * b) := by
        calc cutoffPhi' r₀ r * (x / r) * inner ℝ (T (p t)) v
            ≤ |cutoffPhi' r₀ r * (x / r) * inner ℝ (T (p t)) v| := le_abs_self _
          _ = |cutoffPhi' r₀ r| * a * |inner ℝ (T (p t)) v| := by
              rw [abs_mul, abs_mul, abs_div, abs_of_pos hr]
          _ ≤ |cutoffPhi' r₀ r| * a * (L * r * b) :=
              mul_le_mul_of_nonneg_left hTpv (mul_nonneg (abs_nonneg _) ha)
          _ = L * (r * |cutoffPhi' r₀ r| * a * b) := by ring
      have hterm2 : cutoffPsi' r₀ ε r * (x / r) * x + cutoffPsi r₀ ε r * ‖v‖ ^ 2 =
          cutoffH' r₀ ε r * a ^ 2 + (cutoffH r₀ ε r / r) * b ^ 2 := by
        rw [hpsi_val, hpsi'_val, ← hpyth]
        have hxsq : x ^ 2 = a ^ 2 * r ^ 2 := by
          dsimp [a]; rw [div_pow, sq_abs]
          have hrne : r ≠ 0 := ne_of_gt hr
          field_simp
        have hrne : r ≠ 0 := ne_of_gt hr
        calc (cutoffH' r₀ ε r * r - cutoffH r₀ ε r) / r ^ 2 * (x / r) * x +
              cutoffH r₀ ε r / r * (a ^ 2 + b ^ 2)
            = (cutoffH' r₀ ε r * r - cutoffH r₀ ε r) * x ^ 2 / r ^ 3 +
              cutoffH r₀ ε r / r * (a ^ 2 + b ^ 2) := by ring
          _ = (cutoffH' r₀ ε r * r - cutoffH r₀ ε r) * (a ^ 2 * r ^ 2) / r ^ 3 +
              cutoffH r₀ ε r / r * (a ^ 2 + b ^ 2) := by rw [hxsq]
          _ = cutoffH' r₀ ε r * a ^ 2 + (cutoffH r₀ ε r / r) * b ^ 2 := by field_simp; ring
      have hquad := cutoff_quadratic_ineq hr₀ hε hr ha hb
      rw [hterm2]
      calc cutoffPhi' r₀ r * (x / r) * inner ℝ (T (p t)) v -
              L * (cutoffH' r₀ ε r * a ^ 2 + cutoffH r₀ ε r / r * b ^ 2)
          ≤ L * (r * |cutoffPhi' r₀ r| * a * b) -
              L * (cutoffH' r₀ ε r * a ^ 2 + cutoffH r₀ ε r / r * b ^ 2) := by linarith
        _ = L * (-(cutoffH' r₀ ε r) * a ^ 2 + r * |cutoffPhi' r₀ r| * a * b -
              (cutoffH r₀ ε r / r) * b ^ 2) := by ring
        _ ≤ L * (ε * (a ^ 2 + b ^ 2)) := mul_le_mul_of_nonneg_left hquad (le_of_lt hL)
        _ = ε * L * ‖v‖ ^ 2 := by rw [hpyth]; ring
  -- Apply MVT on [0, 1]
  have hcont : ContinuousOn g (Set.Icc 0 1) :=
    fun t _ => (hdg t).continuousAt.continuousWithinAt
  rcases exists_hasDerivAt_eq_slope g g' (by norm_num : (0 : ℝ) < 1) hcont
      (fun t _ => hdg t) with ⟨c, _, hc⟩
  have hsub : g 1 - g 0 = g' c := by linarith
  rw [hsub]
  exact hgb c

/-- Main one-sided monotonicity theorem for `radialCutMapPlus` (plus sign, high modes). -/
theorem radialCutMapPlus_monotone_bound {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]
    {r₀ ε L : ℝ} (hr₀ : 0 < r₀) (hε : 0 < ε) (hL : 0 < L)
    {T : E →L[ℝ] E} (hSkew : ∀ x : E, inner ℝ (T x) x = 0) (hT : ‖T‖ ≤ L)
    (p₁ p₂ : E) :
    -inner ℝ (radialCutMapPlus r₀ ε L T p₁ - radialCutMapPlus r₀ ε L T p₂) (p₁ - p₂)
      ≤ ε * L * ‖p₁ - p₂‖ ^ 2 := by
  have heq : ∀ p, -radialCutMapPlus r₀ ε L T p = radialCutMap r₀ ε L (-T) p := by
    intro p; unfold radialCutMapPlus radialCutMap; simp [sub_eq_add_neg, add_comm]
  have hsub : -(radialCutMapPlus r₀ ε L T p₁ - radialCutMapPlus r₀ ε L T p₂) =
      radialCutMap r₀ ε L (-T) p₁ - radialCutMap r₀ ε L (-T) p₂ := by
    rw [← heq p₁, ← heq p₂]; abel
  rw [← inner_neg_left, hsub]
  exact radialCutMap_monotone_bound hr₀ hε hL
    (fun x => by simp [hSkew x]) (by simpa using hT) p₁ p₂

end PC002430
end Mod_RadialCutoff

/-! ===========================================================================
    Module: FourierCore
    =========================================================================== -/
section Mod_FourierCore
open scoped BigOperators ENNReal NNReal Topology


namespace PC002430

/-! ### Section 1: Real Hilbert Space Structure and Completeness of `Velocity` -/

/-- Real inner product space structure on `Velocity` with the exact same norm (zero diamonds). -/
instance instInnerRealVelocity : InnerProductSpace ℝ Velocity :=
  letI : InnerProductSpace ℝ FourierSequence := InnerProductSpace.rclikeToReal ℂ FourierSequence
  Submodule.innerProductSpace velocitySpace

lemma vel_coe_norm (u : Velocity) : ‖u‖ = ‖u.val‖ := rfl

lemma vel_inner_eq_re (u v : Velocity) : inner ℝ u v = (inner ℂ u.val v.val).re := rfl

lemma vel_mode_norm_le (u : Velocity) (k : Mode) : ‖u.val k‖ ≤ ‖u‖ :=
  lp.norm_apply_le_norm (by norm_num : (2 : ENNReal) ≠ 0) u.val k

lemma vel_coord_norm_le (u : Velocity) (k : Mode) (j : Fin 2) : ‖u.val k j‖ ≤ ‖u‖ := by
  calc ‖u.val k j‖ ≤ ‖u.val k‖ := PiLp.norm_apply_le (u.val k) j
    _ ≤ ‖u‖ := vel_mode_norm_le u k

lemma vel_summable_norm_sq (u : Velocity) : Summable (fun k : Mode => ‖u.val k‖ ^ 2) := by
  have h := (lp.memℓp u.val).summable (by norm_num : 0 < (2 : ENNReal).toReal)
  have h2 : (2 : ENNReal).toReal = 2 := by norm_num
  rw [h2] at h
  simpa only [Real.rpow_two] using h

lemma vel_norm_sq (u : Velocity) : ‖u‖ ^ 2 = ∑' k : Mode, ‖u.val k‖ ^ 2 := by
  have h := lp.norm_rpow_eq_tsum (by norm_num : 0 < (2 : ENNReal).toReal) u.val
  have h2 : (2 : ENNReal).toReal = 2 := by norm_num
  rw [h2] at h
  simpa only [vel_coe_norm, Real.rpow_two] using h

lemma vel_inner_eq_tsum (u v : Velocity) :
    inner ℝ u v = ∑' k : Mode, (inner ℂ (u.val k) (v.val k)).re := by
  rw [vel_inner_eq_re, lp.inner_eq_tsum]
  have hsum : Summable (fun k : Mode => inner ℂ (u.val k) (v.val k)) := by
    refine Summable.of_norm_bounded (g := fun k => (‖u.val k‖ ^ 2 + ‖v.val k‖ ^ 2) / 2) ?_ ?_
    · exact ((vel_summable_norm_sq u).add (vel_summable_norm_sq v)).div_const 2
    · intro k
      calc ‖inner ℂ (u.val k) (v.val k)‖
          ≤ ‖u.val k‖ * ‖v.val k‖ := norm_inner_le_norm _ _
        _ ≤ (‖u.val k‖ ^ 2 + ‖v.val k‖ ^ 2) / 2 := by
            nlinarith [sq_nonneg (‖u.val k‖ - ‖v.val k‖)]
  exact Complex.re_tsum hsum

lemma vel_ext {u v : Velocity} (h : ∀ k : Mode, ∀ j : Fin 2, u.val k j = v.val k j) : u = v := by
  apply Subtype.ext
  apply lp.ext
  funext k
  apply PiLp.ext
  intro j
  exact h k j

lemma vel_ext_mode {u v : Velocity} (h : ∀ k : Mode, u.val k = v.val k) : u = v := by
  apply Subtype.ext
  apply lp.ext
  funext k
  exact h k

lemma continuous_fourier_eval (k : Mode) :
    Continuous (fun a : FourierSequence => a k) := by
  refine continuous_iff_continuousAt.mpr fun a => Metric.continuousAt_iff.mpr fun ε hε => ?_
  refine ⟨ε, hε, fun b hb => ?_⟩
  rw [dist_eq_norm] at hb ⊢
  calc ‖b k - a k‖ = ‖(b - a) k‖ := rfl
    _ ≤ ‖b - a‖ := lp.norm_apply_le_norm (by norm_num : (2 : ENNReal) ≠ 0) (b - a) k
    _ < ε := hb

lemma continuous_fourier_coord (k : Mode) (j : Fin 2) :
    Continuous (fun a : FourierSequence => a k j) :=
  (PiLp.continuous_apply 2 (fun _ : Fin 2 => ℂ) j).comp (continuous_fourier_eval k)

lemma continuous_vel_coord (k : Mode) (j : Fin 2) :
    Continuous (fun u : Velocity => u.val k j) :=
  (continuous_fourier_coord k j).comp continuous_subtype_val

lemma isClosed_velocitySpace : IsClosed (velocitySpace : Set FourierSequence) := by
  have h1 : IsClosed {a : FourierSequence | a 0 = 0} :=
    isClosed_eq (continuous_fourier_eval 0) continuous_const
  have h2 : IsClosed {a : FourierSequence | ∀ k : Mode, ∀ j : Fin 2, a (-k) j = star (a k j)} := by
    have : {a : FourierSequence | ∀ k : Mode, ∀ j : Fin 2, a (-k) j = star (a k j)} =
        ⋂ (k : Mode) (j : Fin 2), {a : FourierSequence | a (-k) j = star (a k j)} := by
      ext a; simp
    rw [this]
    refine isClosed_iInter fun k => isClosed_iInter fun j => ?_
    exact isClosed_eq (continuous_fourier_coord (-k) j)
      (continuous_star.comp (continuous_fourier_coord k j))
  have h3 : IsClosed {a : FourierSequence | ∀ k : Mode, modeDot k (a k) = 0} := by
    have : {a : FourierSequence | ∀ k : Mode, modeDot k (a k) = 0} =
        ⋂ k : Mode, {a : FourierSequence | modeDot k (a k) = 0} := by
      ext a; simp
    rw [this]
    refine isClosed_iInter fun k => ?_
    have hdot : Continuous (fun a : FourierSequence => modeDot k (a k)) := by
      unfold modeDot
      exact (continuous_const.mul (continuous_fourier_coord k 0)).add
        (continuous_const.mul (continuous_fourier_coord k 1))
    exact isClosed_eq hdot continuous_const
  have hcar : (velocitySpace : Set FourierSequence) =
      {a | a 0 = 0} ∩ ({a | ∀ k j, a (-k) j = star (a k j)} ∩ {a | ∀ k, modeDot k (a k) = 0}) := by
    ext a; simp [velocitySpace]
  rw [hcar]
  exact h1.inter (h2.inter h3)

instance instCompleteSpaceVelocity : CompleteSpace Velocity :=
  isClosed_velocitySpace.completeSpace_coe

/-- Construct a `Velocity` from mode coefficients with square-summable norms. -/
def mkVelocity (a : Mode → FourierVector)
    (hsum : Summable (fun k : Mode => ‖a k‖ ^ 2))
    (h0 : a 0 = 0)
    (hReal : ∀ k : Mode, ∀ j : Fin 2, a (-k) j = star (a k j))
    (hDiv : ∀ k : Mode, modeDot k (a k) = 0) : Velocity :=
  ⟨⟨a, memℓp_gen (by
    have h2 : (2 : ENNReal).toReal = 2 := by norm_num
    rw [h2]
    simpa only [Real.rpow_two] using hsum)⟩, ⟨h0, hReal, hDiv⟩⟩

@[simp] lemma mkVelocity_apply (a : Mode → FourierVector)
    (hsum h0 hReal hDiv) (k : Mode) :
    (mkVelocity a hsum h0 hReal hDiv).val k = a k := rfl

lemma fourierVec_norm_sq (z : FourierVector) :
    ‖z‖ ^ 2 = ‖z 0‖ ^ 2 + ‖z 1‖ ^ 2 := by
  have h := PiLp.norm_sq_eq_of_L2 (β := fun _ : Fin 2 => ℂ) z
  simpa [Fin.sum_univ_two] using h

lemma eigenvalue_nonneg (k : Mode) : 0 ≤ eigenvalue k := by
  unfold eigenvalue; positivity

lemma eigenvalue_neg (k : Mode) : eigenvalue (-k) = eigenvalue k := by
  unfold eigenvalue; simp

lemma eigenvalue_zero : eigenvalue 0 = 0 := by
  unfold eigenvalue; simp

lemma eigenvalue_ge_one {k : Mode} (hk : k ≠ 0) : 1 ≤ eigenvalue k := by
  unfold eigenvalue
  have hne : k.1 ≠ 0 ∨ k.2 ≠ 0 := by
    by_contra h
    push Not at h
    apply hk
    exact Prod.ext h.1 h.2
  rcases hne with h1 | h2
  · have h1sq : (1 : ℝ) ≤ (k.1 : ℝ) ^ 2 := by
      have habs : 1 ≤ |k.1| := Int.one_le_abs h1
      have : (1 : ℤ) ≤ k.1 ^ 2 := by nlinarith [sq_abs k.1]
      exact_mod_cast this
    linarith [sq_nonneg (k.2 : ℝ)]
  · have h2sq : (1 : ℝ) ≤ (k.2 : ℝ) ^ 2 := by
      have habs : 1 ≤ |k.2| := Int.one_le_abs h2
      have : (1 : ℤ) ≤ k.2 ^ 2 := by nlinarith [sq_abs k.2]
      exact_mod_cast this
    linarith [sq_nonneg (k.1 : ℝ)]

lemma eigenvalue_pos {k : Mode} (hk : k ≠ 0) : 0 < eigenvalue k :=
  lt_of_lt_of_le one_pos (eigenvalue_ge_one hk)

lemma eigenvalue_eq_zero_iff (k : Mode) : eigenvalue k = 0 ↔ k = 0 := by
  constructor
  · intro h
    by_contra hk
    linarith [eigenvalue_ge_one hk]
  · rintro rfl; exact eigenvalue_zero

lemma modeDot_le (k : Mode) (z : FourierVector) :
    ‖modeDot k z‖ ≤ Real.sqrt (eigenvalue k) * ‖z‖ := by
  unfold modeDot
  have h1 : ‖(k.1 : ℂ) * z 0 + (k.2 : ℂ) * z 1‖ ≤ |↑k.1| * ‖z 0‖ + |↑k.2| * ‖z 1‖ := by
    calc ‖(k.1 : ℂ) * z 0 + (k.2 : ℂ) * z 1‖
        ≤ ‖(k.1 : ℂ) * z 0‖ + ‖(k.2 : ℂ) * z 1‖ := norm_add_le _ _
      _ = ‖(k.1 : ℂ)‖ * ‖z 0‖ + ‖(k.2 : ℂ)‖ * ‖z 1‖ := by rw [norm_mul, norm_mul]
      _ = |(k.1 : ℝ)| * ‖z 0‖ + |(k.2 : ℝ)| * ‖z 1‖ := by simp
  have hcs : (|(k.1 : ℝ)| * ‖z 0‖ + |(k.2 : ℝ)| * ‖z 1‖) ^ 2 ≤
      eigenvalue k * ‖z‖ ^ 2 := by
    rw [fourierVec_norm_sq, eigenvalue]
    have ha : |(k.1 : ℝ)| ^ 2 = (k.1 : ℝ) ^ 2 := sq_abs _
    have hb : |(k.2 : ℝ)| ^ 2 = (k.2 : ℝ) ^ 2 := sq_abs _
    nlinarith [sq_nonneg (|(k.1 : ℝ)| * ‖z 1‖ - |(k.2 : ℝ)| * ‖z 0‖)]
  have hrhs_nn : 0 ≤ Real.sqrt (eigenvalue k) * ‖z‖ := by positivity
  have hsq : (|(k.1 : ℝ)| * ‖z 0‖ + |(k.2 : ℝ)| * ‖z 1‖) ^ 2 ≤
      (Real.sqrt (eigenvalue k) * ‖z‖) ^ 2 := by
    rw [mul_pow, Real.sq_sqrt (eigenvalue_nonneg k)]
    exact hcs
  have h2 : |(k.1 : ℝ)| * ‖z 0‖ + |(k.2 : ℝ)| * ‖z 1‖ ≤ Real.sqrt (eigenvalue k) * ‖z‖ := by
    nlinarith [abs_nonneg (k.1 : ℝ), abs_nonneg (k.2 : ℝ), norm_nonneg (z 0), norm_nonneg (z 1)]
  exact le_trans h1 h2

lemma modeDot_sub_eq {u : Velocity} (k l : Mode) :
    modeDot k (u.val l) = modeDot (k - l) (u.val l) := by
  have hdiv := u.prop.2.2 l
  unfold modeDot at hdiv ⊢
  simp only [Prod.fst_sub, Prod.snd_sub, Int.cast_sub]
  linear_combination hdiv

lemma modeDot_neg (k : Mode) (z : FourierVector) : modeDot (-k) z = -modeDot k z := by
  unfold modeDot; simp; ring

/-! ### Section 2: Symmetric Frequency-Mask Projections & `LowModes`/`HighModes` -/

/-- Orthogonal frequency-mask projection onto any symmetric mode predicate `P`. -/
def maskProjFun (P : Mode → Prop) [DecidablePred P] (hSymm : ∀ k, P (-k) ↔ P k)
    (u : Velocity) : Velocity :=
  mkVelocity (fun k => if P k then u.val k else 0)
    (by
      refine Summable.of_nonneg_of_le (fun _ => sq_nonneg _) (fun k => ?_) (vel_summable_norm_sq u)
      split_ifs <;> simp [sq_nonneg])
    (by split_ifs <;> simp [u.prop.1])
    (by
      intro k j
      by_cases h : P k
      · have hneg : P (-k) := (hSymm k).mpr h
        simp [h, hneg, u.prop.2.1 k j]
      · have hneg : ¬P (-k) := fun hn => h ((hSymm k).mp hn)
        simp [h, hneg])
    (by
      intro k
      by_cases h : P k
      · simp [h, u.prop.2.2 k]
      · simp [h, modeDot])

lemma maskProjFun_apply (P : Mode → Prop) [DecidablePred P] (hSymm : ∀ k, P (-k) ↔ P k)
    (u : Velocity) (k : Mode) :
    (maskProjFun P hSymm u).val k = if P k then u.val k else 0 := rfl

lemma maskProjFun_norm_le (P : Mode → Prop) [DecidablePred P] (hSymm : ∀ k, P (-k) ↔ P k)
    (u : Velocity) : ‖maskProjFun P hSymm u‖ ≤ ‖u‖ := by
  have hsq : ‖maskProjFun P hSymm u‖ ^ 2 ≤ ‖u‖ ^ 2 := by
    rw [vel_norm_sq, vel_norm_sq]
    refine Summable.tsum_le_tsum (fun k => ?_)
      (vel_summable_norm_sq _) (vel_summable_norm_sq _)
    rw [maskProjFun_apply]
    split_ifs <;> simp [sq_nonneg]
  nlinarith [norm_nonneg (maskProjFun P hSymm u), norm_nonneg u]

/-- Continuous linear map version of `maskProjFun`. -/
def maskProj (P : Mode → Prop) [DecidablePred P] (hSymm : ∀ k, P (-k) ↔ P k) :
    Velocity →L[ℝ] Velocity :=
  LinearMap.mkContinuous
    { toFun := maskProjFun P hSymm
      map_add' := fun u v => by
        apply vel_ext_mode; intro k
        change (if P k then (u + v).val k else 0) =
          (if P k then u.val k else 0) + (if P k then v.val k else 0)
        by_cases h : P k
        · rw [if_pos h, if_pos h, if_pos h]; rfl
        · rw [if_neg h, if_neg h, if_neg h, add_zero]
      map_smul' := fun c u => by
        apply vel_ext_mode; intro k
        change (if P k then (c • u).val k else 0) = c • (if P k then u.val k else 0)
        by_cases h : P k
        · rw [if_pos h, if_pos h]; rfl
        · rw [if_neg h, if_neg h, smul_zero] }
    1 (fun u => by rw [one_mul]; exact maskProjFun_norm_le P hSymm u)

@[simp] lemma maskProj_apply (P : Mode → Prop) [DecidablePred P] (hSymm : ∀ k, P (-k) ↔ P k)
    (u : Velocity) (k : Mode) :
    (maskProj P hSymm u).val k = if P k then u.val k else 0 := rfl

lemma maskProj_norm_le (P : Mode → Prop) [DecidablePred P] (hSymm : ∀ k, P (-k) ↔ P k)
    (u : Velocity) : ‖maskProj P hSymm u‖ ≤ ‖u‖ :=
  maskProjFun_norm_le P hSymm u

lemma maskProj_idem (P : Mode → Prop) [DecidablePred P] (hSymm : ∀ k, P (-k) ↔ P k)
    (u : Velocity) : maskProj P hSymm (maskProj P hSymm u) = maskProj P hSymm u := by
  apply vel_ext_mode; intro k
  rw [maskProj_apply, maskProj_apply]
  by_cases h : P k <;> simp [h]

lemma maskProj_selfAdjoint (P : Mode → Prop) [DecidablePred P] (hSymm : ∀ k, P (-k) ↔ P k)
    (u v : Velocity) :
    inner ℝ (maskProj P hSymm u) v = inner ℝ u (maskProj P hSymm v) := by
  rw [vel_inner_eq_tsum, vel_inner_eq_tsum]
  congr 1; funext k
  rw [maskProj_apply, maskProj_apply]
  by_cases h : P k <;> simp [h]

lemma maskProj_add_compl (P : Mode → Prop) [DecidablePred P] (hSymm : ∀ k, P (-k) ↔ P k)
    (u : Velocity) :
    maskProj P hSymm u + maskProj (fun k => ¬P k) (fun k => not_congr (hSymm k)) u = u := by
  apply vel_ext_mode; intro k
  change (if P k then u.val k else 0) + (if ¬P k then u.val k else 0) = u.val k
  by_cases h : P k <;> simp [h]

lemma maskProj_inner_compl (P : Mode → Prop) [DecidablePred P] (hSymm : ∀ k, P (-k) ↔ P k)
    (u v : Velocity) :
    inner ℝ (maskProj P hSymm u)
      (maskProj (fun k => ¬P k) (fun k => not_congr (hSymm k)) v) = 0 := by
  rw [vel_inner_eq_tsum]
  have hzero : ∀ k : Mode, (inner ℂ ((maskProj P hSymm u).val k)
      ((maskProj (fun k => ¬P k) (fun k => not_congr (hSymm k)) v).val k)).re = 0 := by
    intro k
    rw [maskProj_apply, maskProj_apply]
    by_cases h : P k
    · rw [if_pos h, if_neg (not_not.mpr h), inner_zero_right, Complex.zero_re]
    · rw [if_neg h, inner_zero_left, Complex.zero_re]
  simp_rw [hzero]
  exact tsum_zero

lemma maskProj_pythag (P : Mode → Prop) [DecidablePred P] (hSymm : ∀ k, P (-k) ↔ P k)
    (u : Velocity) :
    ‖u‖ ^ 2 = ‖maskProj P hSymm u‖ ^ 2 +
      ‖maskProj (fun k => ¬P k) (fun k => not_congr (hSymm k)) u‖ ^ 2 := by
  conv_lhs => rw [← maskProj_add_compl P hSymm u]
  rw [norm_add_sq_real, maskProj_inner_compl P hSymm u u]
  ring

/-- Projection onto `LowModes N` (`eigenvalue k ≤ N`). -/
def lowProjCLM (N : ℕ) : Velocity →L[ℝ] Velocity :=
  maskProj (fun k => eigenvalue k ≤ (N : ℝ)) (fun k => by rw [eigenvalue_neg])

/-- Projection onto `HighModes N` (`N < eigenvalue k`). -/
def highProjCLM (N : ℕ) : Velocity →L[ℝ] Velocity :=
  maskProj (fun k => (N : ℝ) < eigenvalue k) (fun k => by rw [eigenvalue_neg])

def lowProj (N : ℕ) (u : Velocity) : LowModes N :=
  ⟨lowProjCLM N u, fun k hk => by
    change (if eigenvalue k ≤ (N : ℝ) then u.val k else 0) = 0
    exact if_neg (not_le.mpr hk)⟩

def highProj (N : ℕ) (u : Velocity) : HighModes N :=
  ⟨highProjCLM N u, fun k hk => by
    change (if (N : ℝ) < eigenvalue k then u.val k else 0) = 0
    exact if_neg (not_lt.mpr hk)⟩

lemma lowProj_add_highProj (N : ℕ) (u : Velocity) :
    (lowProj N u).val + (highProj N u).val = u := by
  apply vel_ext_mode; intro k
  change (if eigenvalue k ≤ (N : ℝ) then u.val k else 0) +
    (if (N : ℝ) < eigenvalue k then u.val k else 0) = u.val k
  by_cases h : eigenvalue k ≤ (N : ℝ)
  · simp [h, not_lt.mpr h]
  · simp [h, lt_of_not_ge h]

lemma lowProj_pythag (N : ℕ) (u : Velocity) :
    ‖u‖ ^ 2 = ‖(lowProj N u).val‖ ^ 2 + ‖(highProj N u).val‖ ^ 2 := by
  have h := maskProj_pythag (fun k => eigenvalue k ≤ (N : ℝ)) (fun k => by rw [eigenvalue_neg]) u
  have hEq : maskProj (fun k => ¬eigenvalue k ≤ (N : ℝ))
      (fun k => not_congr (by rw [eigenvalue_neg])) u = (highProj N u).val := by
    apply vel_ext_mode; intro k
    change (if ¬eigenvalue k ≤ (N : ℝ) then u.val k else 0) =
      (if (N : ℝ) < eigenvalue k then u.val k else 0)
    simp [not_le]
  rw [hEq] at h
  exact h

lemma lowProj_of_low (N : ℕ) (p : LowModes N) : lowProj N p.val = p := by
  apply Subtype.ext; apply vel_ext_mode; intro k
  change (if eigenvalue k ≤ (N : ℝ) then p.val.val k else 0) = p.val.val k
  by_cases h : eigenvalue k ≤ (N : ℝ)
  · simp [h]
  · simp [h, p.prop k (lt_of_not_ge h)]

lemma highProj_of_high (N : ℕ) (q : HighModes N) : highProj N q.val = q := by
  apply Subtype.ext; apply vel_ext_mode; intro k
  change (if (N : ℝ) < eigenvalue k then q.val.val k else 0) = q.val.val k
  by_cases h : (N : ℝ) < eigenvalue k
  · simp [h]
  · simp [h, q.prop k (le_of_not_gt h)]

lemma lowProj_of_high (N : ℕ) (q : HighModes N) : (lowProj N q.val).val = 0 := by
  apply vel_ext_mode; intro k
  change (if eigenvalue k ≤ (N : ℝ) then q.val.val k else 0) = 0
  split_ifs with h
  · exact q.prop k h
  · rfl

lemma highProj_of_low (N : ℕ) (p : LowModes N) : (highProj N p.val).val = 0 := by
  apply vel_ext_mode; intro k
  change (if (N : ℝ) < eigenvalue k then p.val.val k else 0) = 0
  split_ifs with h
  · exact p.prop k h
  · rfl

lemma lowProj_add_high (N : ℕ) (p : LowModes N) (q : HighModes N) :
    lowProj N (p.val + q.val) = p ∧ highProj N (p.val + q.val) = q := by
  constructor
  · apply Subtype.ext
    change lowProjCLM N (p.val + q.val) = p.val
    rw [map_add]
    have h1 : lowProjCLM N p.val = p.val := congrArg Subtype.val (lowProj_of_low N p)
    have h2 : lowProjCLM N q.val = 0 := lowProj_of_high N q
    rw [h1, h2, add_zero]
  · apply Subtype.ext
    change highProjCLM N (p.val + q.val) = q.val
    rw [map_add]
    have h1 : highProjCLM N p.val = 0 := highProj_of_low N p
    have h2 : highProjCLM N q.val = q.val := congrArg Subtype.val (highProj_of_high N q)
    rw [h1, h2, zero_add]

lemma isClosed_lowModes (N : ℕ) :
    IsClosed {u : Velocity | ∀ k : Mode, (N : ℝ) < eigenvalue k → u.val k = 0} := by
  have : {u : Velocity | ∀ k : Mode, (N : ℝ) < eigenvalue k → u.val k = 0} =
      ⋂ (k : Mode) (_ : (N : ℝ) < eigenvalue k), {u : Velocity | u.val k = 0} := by
    ext u; simp
  rw [this]
  refine isClosed_iInter fun k => isClosed_iInter fun _ => ?_
  exact isClosed_eq ((continuous_fourier_eval k).comp continuous_subtype_val) continuous_const

lemma isClosed_highModes (N : ℕ) :
    IsClosed {u : Velocity | ∀ k : Mode, eigenvalue k ≤ (N : ℝ) → u.val k = 0} := by
  have : {u : Velocity | ∀ k : Mode, eigenvalue k ≤ (N : ℝ) → u.val k = 0} =
      ⋂ (k : Mode) (_ : eigenvalue k ≤ (N : ℝ)), {u : Velocity | u.val k = 0} := by
    ext u; simp
  rw [this]
  refine isClosed_iInter fun k => isClosed_iInter fun _ => ?_
  exact isClosed_eq ((continuous_fourier_eval k).comp continuous_subtype_val) continuous_const

instance instCompleteSpaceLowModes (N : ℕ) : CompleteSpace (LowModes N) :=
  (isClosed_lowModes N).completeSpace_coe

instance instCompleteSpaceHighModes (N : ℕ) : CompleteSpace (HighModes N) :=
  (isClosed_highModes N).completeSpace_coe

/-- Finite set of modes with `eigenvalue k ≤ N`. -/
def lowModeFinset (N : ℕ) : Finset Mode :=
  let box := Finset.Icc (-(N : ℤ)) (N : ℤ)
  (box ×ˢ box).filter (fun k : Mode => eigenvalue k ≤ (N : ℝ))

lemma mem_lowModeFinset {N : ℕ} {k : Mode} :
    k ∈ lowModeFinset N ↔ eigenvalue k ≤ (N : ℝ) := by
  unfold lowModeFinset
  rw [Finset.mem_filter, Finset.mem_product, Finset.mem_Icc, Finset.mem_Icc]
  constructor
  · exact fun h => h.2
  · intro hle
    refine ⟨⟨?_, ?_⟩, hle⟩
    · have hsq : (k.1 : ℝ) ^ 2 ≤ (N : ℝ) := by
        unfold eigenvalue at hle; linarith [sq_nonneg (k.2 : ℝ)]
      have hsqz : k.1 ^ 2 ≤ (N : ℤ) := by exact_mod_cast hsq
      have habs : |k.1| ≤ (N : ℤ) := by nlinarith [abs_nonneg k.1, sq_abs k.1]
      exact abs_le.mp habs
    · have hsq : (k.2 : ℝ) ^ 2 ≤ (N : ℝ) := by
        unfold eigenvalue at hle; linarith [sq_nonneg (k.1 : ℝ)]
      have hsqz : k.2 ^ 2 ≤ (N : ℤ) := by exact_mod_cast hsq
      have habs : |k.2| ≤ (N : ℤ) := by nlinarith [abs_nonneg k.2, sq_abs k.2]
      exact abs_le.mp habs

/-- Submodule version of `LowModes N` for finite-dimensionality and compactness. -/
def lowSubmodule (N : ℕ) : Submodule ℝ Velocity where
  carrier := {u : Velocity | ∀ k : Mode, (N : ℝ) < eigenvalue k → u.val k = 0}
  zero_mem' := fun _ _ => rfl
  add_mem' := fun {a b} ha hb k hk => by
    change a.val k + b.val k = 0; rw [ha k hk, hb k hk, add_zero]
  smul_mem' := fun c {a} ha k hk => by
    change c • a.val k = 0; rw [ha k hk, smul_zero]

lemma finiteDimensional_lowSubmodule (N : ℕ) : FiniteDimensional ℝ (lowSubmodule N) := by
  let e : lowSubmodule N →ₗ[ℝ] (lowModeFinset N → FourierVector) :=
    { toFun := fun p k => p.val.val k.val
      map_add' := fun _ _ => rfl
      map_smul' := fun _ _ => rfl }
  have hinj : Function.Injective e := by
    intro p₁ p₂ h
    apply Subtype.ext
    apply vel_ext_mode
    intro k
    by_cases hk : eigenvalue k ≤ (N : ℝ)
    · exact congrFun h ⟨k, mem_lowModeFinset.mpr hk⟩
    · rw [p₁.prop k (lt_of_not_ge hk), p₂.prop k (lt_of_not_ge hk)]
  exact FiniteDimensional.of_injective e hinj

/-- Any bounded sequence in `LowModes N` has a convergent subsequence (Bolzano–Weierstrass). -/
lemma lowModes_bounded_seq_has_subseq {N : ℕ} {R : ℝ} (p : ℕ → LowModes N)
    (hbdd : ∀ n, ‖(p n).val‖ ≤ R) :
    ∃ (p_inf : LowModes N) (φ : ℕ → ℕ), StrictMono φ ∧
      Filter.Tendsto (fun n => p (φ n)) Filter.atTop (𝓝 p_inf) := by
  letI : FiniteDimensional ℝ (lowSubmodule N) := finiteDimensional_lowSubmodule N
  letI : ProperSpace (lowSubmodule N) := FiniteDimensional.proper ℝ (lowSubmodule N)
  let q : ℕ → lowSubmodule N := fun n => ⟨(p n).val, (p n).prop⟩
  have hmem : ∀ n, q n ∈ Metric.closedBall (0 : lowSubmodule N) R := by
    intro n
    rw [Metric.mem_closedBall]
    change dist (p n).val 0 ≤ R
    rw [dist_zero_right]
    exact hbdd n
  have hcomp : IsCompact (Metric.closedBall (0 : lowSubmodule N) R) := isCompact_closedBall _ _
  rcases hcomp.tendsto_subseq hmem with ⟨q_inf, _, φ, hmono, htend⟩
  refine ⟨⟨q_inf.val, q_inf.prop⟩, φ, hmono, ?_⟩
  rw [tendsto_subtype_rng]
  exact ((continuous_subtype_val : Continuous (fun x : lowSubmodule N => x.val)).tendsto q_inf).comp htend

/-- Additional projections for the 7-block preparation. -/
def midProj (N M : ℕ) : Velocity →L[ℝ] Velocity :=
  maskProj (fun k => (N : ℝ) < eigenvalue k ∧ eigenvalue k ≤ (M : ℝ))
    (fun k => by rw [eigenvalue_neg])

def hiProj (M : ℕ) : Velocity →L[ℝ] Velocity :=
  maskProj (fun k => (M : ℝ) < eigenvalue k) (fun k => by rw [eigenvalue_neg])

def cutLowProj (K₀ : ℕ) : Velocity →L[ℝ] Velocity :=
  maskProj (fun k => eigenvalue k ≤ ((K₀ : ℝ) ^ 2)) (fun k => by rw [eigenvalue_neg])

def cutHighProj (K₀ : ℕ) : Velocity →L[ℝ] Velocity :=
  maskProj (fun k => ((K₀ : ℝ) ^ 2) < eigenvalue k) (fun k => by rw [eigenvalue_neg])

/-! ### Section 3: 2D Lattice Summability, Sobolev Spaces `H^s`, and Embeddings -/

/-- L∞ radius of a mode in `ℕ`. -/
def fModeMax (k : Mode) : ℕ := max k.1.natAbs k.2.natAbs

lemma fModeMax_sq_le (k : Mode) : ((fModeMax k : ℝ) ^ 2) ≤ eigenvalue k := by
  unfold fModeMax eigenvalue
  rcases le_total k.1.natAbs k.2.natAbs with h | h
  · rw [max_eq_right h]
    have h2 : ((k.2.natAbs : ℕ) : ℝ) ^ 2 = (k.2 : ℝ) ^ 2 := by
      have hz : ((k.2.natAbs : ℕ) : ℤ) ^ 2 = k.2 ^ 2 := Int.natAbs_sq k.2
      have hr := congrArg (Int.cast (R := ℝ)) hz
      simpa using hr
    rw [h2]; linarith [sq_nonneg (k.1 : ℝ)]
  · rw [max_eq_left h]
    have h1 : ((k.1.natAbs : ℕ) : ℝ) ^ 2 = (k.1 : ℝ) ^ 2 := by
      have hz : ((k.1.natAbs : ℕ) : ℤ) ^ 2 = k.1 ^ 2 := Int.natAbs_sq k.1
      have hr := congrArg (Int.cast (R := ℝ)) hz
      simpa using hr
    rw [h1]; linarith [sq_nonneg (k.2 : ℝ)]

lemma fModeMax_pos_iff (k : Mode) : 0 < fModeMax k ↔ k ≠ 0 := by
  unfold fModeMax
  constructor
  · intro h hk; subst hk; simp at h
  · intro hk
    by_contra h
    push Not at h
    have h0 : max k.1.natAbs k.2.natAbs = 0 := Nat.eq_zero_of_le_zero h
    have h1 : k.1 = 0 := Int.natAbs_eq_zero.mp (Nat.eq_zero_of_le_zero (le_trans (le_max_left _ _) (le_of_eq h0)))
    have h2 : k.2 = 0 := Int.natAbs_eq_zero.mp (Nat.eq_zero_of_le_zero (le_trans (le_max_right _ _) (le_of_eq h0)))
    exact hk (Prod.ext h1 h2)

lemma fModeMax_shell_card (r : ℕ) (hr : 1 ≤ r) :
    ((Finset.Icc (-(r : ℤ)) r ×ˢ Finset.Icc (-(r : ℤ)) r).filter (fun k : Mode => fModeMax k = r)).card
      ≤ 12 * r := by
  let S := Finset.Icc (-(r : ℤ)) r
  let A : Finset Mode := ({(r : ℤ), -(r : ℤ)} : Finset ℤ) ×ˢ S
  let B : Finset Mode := S ×ˢ ({(r : ℤ), -(r : ℤ)} : Finset ℤ)
  have hsub : (S ×ˢ S).filter (fun k : Mode => fModeMax k = r) ⊆ A ∪ B := by
    intro l hl
    rw [Finset.mem_filter, Finset.mem_product] at hl
    rcases hl with ⟨⟨hl1, hl2⟩, hmax⟩
    rw [Finset.mem_union]
    unfold fModeMax at hmax
    rcases max_choice l.1.natAbs l.2.natAbs with h1 | h2
    · left; rw [h1] at hmax; rw [Finset.mem_product]
      refine ⟨?_, hl2⟩; rw [Finset.mem_insert, Finset.mem_singleton]
      rcases Int.natAbs_eq l.1 with heq | heq
      · left; rw [hmax] at heq; exact heq
      · right; rw [hmax] at heq; linarith
    · right; rw [h2] at hmax; rw [Finset.mem_product]
      refine ⟨hl1, ?_⟩; rw [Finset.mem_insert, Finset.mem_singleton]
      rcases Int.natAbs_eq l.2 with heq | heq
      · left; rw [hmax] at heq; exact heq
      · right; rw [hmax] at heq; linarith
  have hScard : S.card = 2 * r + 1 := by dsimp [S]; rw [Int.card_Icc]; omega
  calc ((S ×ˢ S).filter (fun k : Mode => fModeMax k = r)).card
      ≤ (A ∪ B).card := Finset.card_le_card hsub
    _ ≤ A.card + B.card := Finset.card_union_le A B
    _ = ({(r : ℤ), -(r : ℤ)} : Finset ℤ).card * S.card +
          S.card * ({(r : ℤ), -(r : ℤ)} : Finset ℤ).card := by simp [A, B, Finset.card_product]
    _ ≤ 2 * (2 * r + 1) + (2 * r + 1) * 2 := by
        rw [hScard]; have h2 := Finset.card_le_two (a := (r : ℤ)) (b := -(r : ℤ)); gcongr
    _ ≤ 12 * r := by omega

/-- Helper: sum over a biUnion of nonnegative terms is bounded by the double sum. -/
lemma finset_sum_biUnion_le {α β : Type*} [DecidableEq β]
    (s : Finset α) (t : α → Finset β) {f : β → ℝ} (hf : ∀ b, 0 ≤ f b) :
    ∑ b ∈ s.biUnion t, f b ≤ ∑ a ∈ s, ∑ b ∈ t a, f b := by
  classical
  induction s using Finset.induction_on with
  | empty => simp
  | insert a s ha ih =>
    rw [Finset.biUnion_insert, Finset.sum_insert ha]
    have hunion : ∑ b ∈ t a ∪ s.biUnion t, f b ≤ ∑ b ∈ t a, f b + ∑ b ∈ s.biUnion t, f b := by
      have := Finset.sum_union_inter (s₁ := t a) (s₂ := s.biUnion t) (f := f)
      have hinter : 0 ≤ ∑ b ∈ t a ∩ s.biUnion t, f b := Finset.sum_nonneg fun b _ => hf b
      linarith
    linarith

/-- Any nonnegative radial function on 2D modes is summable if `∑ r * g(r) < ∞`. -/
lemma summable_mode_of_shell_bound {f : Mode → ℝ} {g : ℕ → ℝ}
    (hf0 : f 0 = 0) (hf_nn : ∀ k, 0 ≤ f k)
    (hbound : ∀ k, k ≠ 0 → f k ≤ g (fModeMax k))
    (hg_nn : ∀ r, 0 ≤ g r)
    (hg_sum : Summable (fun r : ℕ => (12 * (r : ℝ)) * g r)) :
    Summable f := by
  refine summable_of_sum_le (c := ∑' r : ℕ, (12 * (r : ℝ)) * g r) hf_nn fun s => ?_
  let R := s.sup fModeMax
  have hsub : s \ {0} ⊆ (Finset.Icc 1 R).biUnion (fun r =>
      (Finset.Icc (-(r : ℤ)) r ×ˢ Finset.Icc (-(r : ℤ)) r).filter (fun k : Mode => fModeMax k = r)) := by
    intro k hk
    rw [Finset.mem_sdiff, Finset.mem_singleton] at hk
    rw [Finset.mem_biUnion]
    refine ⟨fModeMax k, Finset.mem_Icc.mpr ⟨(fModeMax_pos_iff k).mpr hk.2, Finset.le_sup hk.1⟩, ?_⟩
    rw [Finset.mem_filter, Finset.mem_product, Finset.mem_Icc, Finset.mem_Icc]
    have h1 : k.1.natAbs ≤ fModeMax k := le_max_left _ _
    have h2 : k.2.natAbs ≤ fModeMax k := le_max_right _ _
    exact ⟨⟨by omega, by omega⟩, rfl⟩
  have hsum_s : ∑ k ∈ s, f k = ∑ k ∈ s \ {0}, f k := by
    by_cases h0 : (0 : Mode) ∈ s
    · rw [← Finset.sum_sdiff (Finset.singleton_subset_iff.mpr h0), Finset.sum_singleton, hf0, add_zero]
    · simp [Finset.sdiff_singleton_eq_erase, Finset.erase_eq_of_notMem h0]
  rw [hsum_s]
  calc ∑ k ∈ s \ {0}, f k
      ≤ ∑ k ∈ (Finset.Icc 1 R).biUnion (fun r =>
          (Finset.Icc (-(r : ℤ)) r ×ˢ Finset.Icc (-(r : ℤ)) r).filter (fun k : Mode => fModeMax k = r)),
          f k := Finset.sum_le_sum_of_subset_of_nonneg hsub (fun k _ _ => hf_nn k)
    _ ≤ ∑ r ∈ Finset.Icc 1 R, ∑ k ∈
          (Finset.Icc (-(r : ℤ)) r ×ˢ Finset.Icc (-(r : ℤ)) r).filter (fun k : Mode => fModeMax k = r),
          f k := finset_sum_biUnion_le _ _ hf_nn
    _ ≤ ∑ r ∈ Finset.Icc 1 R, (12 * (r : ℝ)) * g r := by
        apply Finset.sum_le_sum
        intro r hr
        rw [Finset.mem_Icc] at hr
        calc ∑ k ∈ (Finset.Icc (-(r : ℤ)) r ×ˢ Finset.Icc (-(r : ℤ)) r).filter
              (fun k : Mode => fModeMax k = r), f k
            ≤ ∑ _k ∈ (Finset.Icc (-(r : ℤ)) r ×ˢ Finset.Icc (-(r : ℤ)) r).filter
              (fun k : Mode => fModeMax k = r), g r := by
              apply Finset.sum_le_sum
              intro k hk
              have hmax : fModeMax k = r := (Finset.mem_filter.mp hk).2
              have hkne : k ≠ 0 := (fModeMax_pos_iff k).mp (by omega)
              rw [← hmax]; exact hbound k hkne
          _ = (((Finset.Icc (-(r : ℤ)) r ×ˢ Finset.Icc (-(r : ℤ)) r).filter
              (fun k : Mode => fModeMax k = r)).card : ℝ) * g r := by simp
          _ ≤ (12 * (r : ℝ)) * g r := by
              have hcard : (((Finset.Icc (-(r : ℤ)) r ×ˢ Finset.Icc (-(r : ℤ)) r).filter
                  (fun k : Mode => fModeMax k = r)).card : ℝ) ≤ 12 * (r : ℝ) := by
                exact_mod_cast fModeMax_shell_card r hr.1
              exact mul_le_mul_of_nonneg_right hcard (hg_nn r)
    _ ≤ ∑' r : ℕ, (12 * (r : ℝ)) * g r :=
        hg_sum.sum_le_tsum (Finset.Icc 1 R) (fun r _ => mul_nonneg (by positivity) (hg_nn r))

/-- 2D lattice summability: `∑_{k ≠ 0} (eigenvalue k)^(-p) < ∞` for all `p > 1`. -/
lemma summable_eigenvalue_rpow_neg {p : ℝ} (hp : 1 < p) :
    Summable (fun k : Mode => if k = 0 then (0 : ℝ) else eigenvalue k ^ (-p)) := by
  refine summable_mode_of_shell_bound (g := fun r => if r = 0 then 0 else ((r : ℝ) ^ (-(2 * p))))
    (by simp)
    (fun k => if hk : k = 0 then by simp [hk] else by rw [if_neg hk]; exact Real.rpow_nonneg (eigenvalue_nonneg k) _)
    ?_
    (fun r => if hr : r = 0 then by simp [hr] else by rw [if_neg hr]; positivity)
    ?_
  · intro k hk
    have hr_pos : 0 < fModeMax k := (fModeMax_pos_iff k).mpr hk
    rw [if_neg hk, if_neg (Nat.ne_of_gt hr_pos)]
    have hge : ((fModeMax k : ℝ) ^ 2) ≤ eigenvalue k := fModeMax_sq_le k
    have hr_r : (0 : ℝ) < (fModeMax k : ℝ) := Nat.cast_pos.mpr hr_pos
    calc eigenvalue k ^ (-p)
        ≤ ((fModeMax k : ℝ) ^ 2) ^ (-p) :=
          Real.rpow_le_rpow_of_nonpos (sq_pos_of_pos hr_r) hge (by linarith)
      _ = (fModeMax k : ℝ) ^ (-(2 * p)) := by
          rw [← Real.rpow_natCast, ← Real.rpow_mul (le_of_lt hr_r)]
          congr 1; push_cast; ring
  · have hsum : Summable (fun r : ℕ => ((r : ℝ) ^ (2 * p - 1))⁻¹) :=
      Real.summable_nat_rpow_inv.mpr (by linarith)
    refine Summable.of_nonneg_of_le
      (fun r => if hr : r = 0 then by simp [hr] else by rw [if_neg hr]; positivity)
      (fun r => ?_) (hsum.mul_left 12)
    by_cases hr : r = 0
    · subst hr; simp only [Nat.cast_zero, mul_zero, ↓reduceIte]; positivity
    · rw [if_neg hr]
      have hr_pos : (0 : ℝ) < (r : ℝ) := Nat.cast_pos.mpr (Nat.pos_of_ne_zero hr)
      have heq : (r : ℝ) * (r : ℝ) ^ (-(2 * p)) = ((r : ℝ) ^ (2 * p - 1))⁻¹ := by
        rw [← Real.rpow_neg (le_of_lt hr_pos)]
        calc (r : ℝ) * (r : ℝ) ^ (-(2 * p))
            = (r : ℝ) ^ (1 : ℝ) * (r : ℝ) ^ (-(2 * p)) := by rw [Real.rpow_one]
          _ = (r : ℝ) ^ (1 + -(2 * p)) := (Real.rpow_add hr_pos _ _).symm
          _ = (r : ℝ) ^ (-(2 * p - 1)) := by congr 1; ring
      calc 12 * (r : ℝ) * (r : ℝ) ^ (-(2 * p))
          = 12 * ((r : ℝ) * (r : ℝ) ^ (-(2 * p))) := by ring
        _ = 12 * ((r : ℝ) ^ (2 * p - 1))⁻¹ := by rw [heq]
        _ ≤ 12 * ((r : ℝ) ^ (2 * p - 1))⁻¹ := le_rfl

/-- Explicit `H^3` lattice tail sum bound: `∑_{|k|^2 > K₀^2} |k|^{-6} ≤ 144 / K₀^4`. -/
lemma tsum_eigenvalue_neg3_tail_le (K₀ : ℕ) (hK₀ : 1 ≤ K₀) :
    ∑' k : Mode, (if ((K₀ : ℝ) ^ 2) < eigenvalue k then eigenvalue k ^ (-3 : ℝ) else 0)
      ≤ 144 / (K₀ : ℝ) ^ 4 := by
  -- Note: if K₀^2 < k₁^2 + k₂^2, then max |k₁| |k₂| ≥ K₀ / √2; in fact 2 * (fModeMax k)^2 ≥ eigenvalue k > K₀^2
  -- Even simpler: bound over all k with 2 * (fModeMax k)^2 > K₀^2, i.e., fModeMax k ≥ K₀ / 2 + 1?
  -- Better: use shell bound directly! For each shell r = fModeMax k:
  -- if eigenvalue k > K₀^2, then 2 * r^2 ≥ eigenvalue k > K₀^2, so (r : ℝ)^2 > K₀^2 / 2.
  -- Thus eigenvalue k ^ (-3) ≤ max(K₀^2, r^2)^(-3) — or just use:
  -- for r ≥ 1, if eigenvalue k > K₀^2, then eigenvalue k ≥ max(K₀^2, r^2) ≥ (K₀^2 + r^2) / 2!
  -- Actually, split into r ≤ K₀ (at most (2*K₀+1)^2 ≤ 9*K₀^2 modes, each ≤ K₀^(-6), total ≤ 9 / K₀^4!)
  -- and r > K₀ (shell r has ≤ 12*r modes, each ≤ r^(-6), so ∑_{r > K₀} 12 / r^5 ≤ 12 / K₀^4!).
  -- Total ≤ (9 + 12) / K₀^4 = 21 / K₀^4 ≤ 144 / K₀^4!!
  let f : Mode → ℝ := fun k => if ((K₀ : ℝ) ^ 2) < eigenvalue k then eigenvalue k ^ (-3 : ℝ) else 0
  have hf_nn : ∀ k, 0 ≤ f k := fun k => by
    dsimp [f]; split_ifs
    · exact Real.rpow_nonneg (eigenvalue_nonneg k) _
    · exact le_rfl
  have hf_sum : Summable f := by
    refine Summable.of_nonneg_of_le hf_nn (fun k => ?_)
      (summable_eigenvalue_rpow_neg (by norm_num : (1 : ℝ) < 3))
    dsimp [f]
    split_ifs with h1 h2
    · subst h2; exfalso; rw [eigenvalue_zero] at h1; linarith [sq_nonneg (K₀ : ℝ)]
    · exact le_rfl
    · exact le_rfl
    · exact Real.rpow_nonneg (eigenvalue_nonneg k) _
  refine hf_sum.tsum_le_of_sum_le fun s => ?_
  let s1 := s.filter (fun k => fModeMax k ≤ K₀)
  let s2 := s.filter (fun k => K₀ < fModeMax k)
  have hsplit : ∑ k ∈ s, f k = ∑ k ∈ s1, f k + ∑ k ∈ s2, f k := by
    rw [← Finset.sum_filter_add_sum_filter_not s (fun k => fModeMax k ≤ K₀)]
    congr 2; ext k; simp [s2]
  rw [hsplit]
  have hK_pos : (0 : ℝ) < (K₀ : ℝ) := Nat.cast_pos.mpr (by omega)
  -- Bound s1: at most (2*K₀+1)^2 ≤ 9*K₀^2 terms, each ≤ K₀^(-6)
  have hs1 : ∑ k ∈ s1, f k ≤ 9 / (K₀ : ℝ) ^ 4 := by
    have hsub : s1 ⊆ Finset.Icc (-(K₀ : ℤ)) (K₀ : ℤ) ×ˢ Finset.Icc (-(K₀ : ℤ)) (K₀ : ℤ) := by
      intro k hk
      have hm : fModeMax k ≤ K₀ := (Finset.mem_filter.mp hk).2
      rw [Finset.mem_product, Finset.mem_Icc, Finset.mem_Icc]
      have h1 : k.1.natAbs ≤ K₀ := le_trans (le_max_left _ _) hm
      have h2 : k.2.natAbs ≤ K₀ := le_trans (le_max_right _ _) hm
      exact ⟨by omega, by omega⟩
    have hcard : s1.card ≤ 9 * K₀ ^ 2 := by
      have hbox_card : (Finset.Icc (-(K₀ : ℤ)) (K₀ : ℤ)).card = 2 * K₀ + 1 := by
        rw [Int.card_Icc]; omega
      calc s1.card ≤ (Finset.Icc (-(K₀ : ℤ)) (K₀ : ℤ) ×ˢ Finset.Icc (-(K₀ : ℤ)) (K₀ : ℤ)).card :=
            Finset.card_le_card hsub
        _ = (2 * K₀ + 1) * (2 * K₀ + 1) := by rw [Finset.card_product, hbox_card]
        _ ≤ 9 * K₀ ^ 2 := by nlinarith
    calc ∑ k ∈ s1, f k
        ≤ ∑ _k ∈ s1, ((K₀ : ℝ) ^ 2) ^ (-3 : ℝ) := by
          apply Finset.sum_le_sum; intro k _
          dsimp [f]; split_ifs with hlt
          · exact Real.rpow_le_rpow_of_nonpos (sq_pos_of_pos hK_pos) (le_of_lt hlt) (by norm_num)
          · positivity
      _ = (s1.card : ℝ) * ((K₀ : ℝ) ^ 2) ^ (-3 : ℝ) := by simp
      _ ≤ (9 * (K₀ : ℝ) ^ 2) * ((K₀ : ℝ) ^ 2) ^ (-3 : ℝ) := by
          have : (s1.card : ℝ) ≤ 9 * (K₀ : ℝ) ^ 2 := by exact_mod_cast hcard
          exact mul_le_mul_of_nonneg_right this (by positivity)
      _ = 9 / (K₀ : ℝ) ^ 4 := by
          have hrpow : ((K₀ : ℝ) ^ 2) ^ (-3 : ℝ) = ((K₀ : ℝ) ^ 6)⁻¹ := by
            rw [Real.rpow_neg (sq_nonneg _), show (3 : ℝ) = ((3 : ℕ) : ℝ) by norm_num,
              Real.rpow_natCast]
            ring
          rw [hrpow]; field_simp
  -- Bound s2: group by shell r = fModeMax k ∈ [K₀ + 1, R]
  have hs2 : ∑ k ∈ s2, f k ≤ 12 / (K₀ : ℝ) ^ 4 := by
    let R := max K₀ (s2.sup fModeMax)
    have hsub : s2 ⊆ (Finset.Icc (K₀ + 1) R).biUnion (fun r =>
        (Finset.Icc (-(r : ℤ)) r ×ˢ Finset.Icc (-(r : ℤ)) r).filter (fun k : Mode => fModeMax k = r)) := by
      intro k hk
      have hgt : K₀ < fModeMax k := (Finset.mem_filter.mp hk).2
      rw [Finset.mem_biUnion]
      refine ⟨fModeMax k, Finset.mem_Icc.mpr ⟨by omega, le_trans (Finset.le_sup hk) (le_max_right _ _)⟩, ?_⟩
      rw [Finset.mem_filter, Finset.mem_product, Finset.mem_Icc, Finset.mem_Icc]
      have h1 : k.1.natAbs ≤ fModeMax k := le_max_left _ _
      have h2 : k.2.natAbs ≤ fModeMax k := le_max_right _ _
      exact ⟨⟨by omega, by omega⟩, rfl⟩
    -- Telescoping bound: 1 / r^5 ≤ (1 / (r-1)^4 - 1 / r^4) for r ≥ 2!
    have htele : ∀ r : ℕ, 2 ≤ r → (1 : ℝ) / (r : ℝ) ^ 5 ≤ 1 / ((r - 1 : ℕ) : ℝ) ^ 4 - 1 / (r : ℝ) ^ 4 := by
      intro r hr
      have hr_pos : (0 : ℝ) < (r : ℝ) := Nat.cast_pos.mpr (by omega)
      have hrm_pos : (0 : ℝ) < ((r - 1 : ℕ) : ℝ) := Nat.cast_pos.mpr (by omega)
      have hcast : ((r - 1 : ℕ) : ℝ) = (r : ℝ) - 1 := by
        rw [Nat.cast_sub (by omega : 1 ≤ r)]; simp
      rw [hcast]
      rw [div_sub_div _ _ (ne_of_gt (pow_pos (by linarith) 4)) (ne_of_gt (pow_pos hr_pos 4))]
      rw [div_le_div_iff₀ (pow_pos hr_pos 5) (mul_pos (pow_pos (by linarith) 4) (pow_pos hr_pos 4))]
      have h4 : (r : ℝ) ^ 4 - ((r : ℝ) - 1) ^ 4 ≥ 4 * ((r : ℝ) - 1) ^ 3 := by
        have hident : (r : ℝ) ^ 4 - ((r : ℝ) - 1) ^ 4 - 4 * ((r : ℝ) - 1) ^ 3 =
            6 * ((r : ℝ) - 1) ^ 2 + 4 * ((r : ℝ) - 1) + 1 := by ring
        nlinarith [sq_nonneg ((r : ℝ) - 1)]
      have h5 : (r : ℝ) * (((r : ℝ) ^ 4 - ((r : ℝ) - 1) ^ 4)) ≥ ((r : ℝ) - 1) ^ 4 := by
        nlinarith [pow_nonneg (show 0 ≤ (r : ℝ) - 1 by linarith) 3]
      nlinarith [pow_pos hr_pos 4]
    calc ∑ k ∈ s2, f k
        ≤ ∑ k ∈ (Finset.Icc (K₀ + 1) R).biUnion (fun r =>
            (Finset.Icc (-(r : ℤ)) r ×ˢ Finset.Icc (-(r : ℤ)) r).filter (fun k : Mode => fModeMax k = r)),
            f k := Finset.sum_le_sum_of_subset_of_nonneg hsub (fun k _ _ => hf_nn k)
      _ ≤ ∑ r ∈ Finset.Icc (K₀ + 1) R, ∑ k ∈
            (Finset.Icc (-(r : ℤ)) r ×ˢ Finset.Icc (-(r : ℤ)) r).filter (fun k : Mode => fModeMax k = r),
            f k := finset_sum_biUnion_le _ _ hf_nn
      _ ≤ ∑ r ∈ Finset.Icc (K₀ + 1) R, 12 * (1 / ((r - 1 : ℕ) : ℝ) ^ 4 - 1 / (r : ℝ) ^ 4) := by
          apply Finset.sum_le_sum
          intro r hr
          rw [Finset.mem_Icc] at hr
          have hr_pos : (0 : ℝ) < (r : ℝ) := Nat.cast_pos.mpr (by omega)
          have hterm : ∀ k ∈ (Finset.Icc (-(r : ℤ)) r ×ˢ Finset.Icc (-(r : ℤ)) r).filter
              (fun k : Mode => fModeMax k = r), f k ≤ 1 / (r : ℝ) ^ 6 := by
            intro k hk
            have hmax : fModeMax k = r := (Finset.mem_filter.mp hk).2
            dsimp [f]; split_ifs
            · have hge : (r : ℝ) ^ 2 ≤ eigenvalue k := by rw [← hmax]; exact fModeMax_sq_le k
              calc eigenvalue k ^ (-3 : ℝ)
                  ≤ ((r : ℝ) ^ 2) ^ (-3 : ℝ) :=
                    Real.rpow_le_rpow_of_nonpos (sq_pos_of_pos hr_pos) hge (by norm_num)
                _ = 1 / (r : ℝ) ^ 6 := by
                    rw [Real.rpow_neg (sq_nonneg _), show (3 : ℝ) = ((3 : ℕ) : ℝ) by norm_num,
                      Real.rpow_natCast, one_div]; ring
            · positivity
          calc ∑ k ∈ (Finset.Icc (-(r : ℤ)) r ×ˢ Finset.Icc (-(r : ℤ)) r).filter
                (fun k : Mode => fModeMax k = r), f k
              ≤ ∑ _k ∈ (Finset.Icc (-(r : ℤ)) r ×ˢ Finset.Icc (-(r : ℤ)) r).filter
                (fun k : Mode => fModeMax k = r), (1 / (r : ℝ) ^ 6) := Finset.sum_le_sum hterm
            _ = (((Finset.Icc (-(r : ℤ)) r ×ˢ Finset.Icc (-(r : ℤ)) r).filter
                (fun k : Mode => fModeMax k = r)).card : ℝ) * (1 / (r : ℝ) ^ 6) := by simp
            _ ≤ (12 * (r : ℝ)) * (1 / (r : ℝ) ^ 6) := by
                have hcard : (((Finset.Icc (-(r : ℤ)) r ×ˢ Finset.Icc (-(r : ℤ)) r).filter
                    (fun k : Mode => fModeMax k = r)).card : ℝ) ≤ 12 * (r : ℝ) := by
                  exact_mod_cast fModeMax_shell_card r (by omega)
                exact mul_le_mul_of_nonneg_right hcard (by positivity)
            _ = 12 * (1 / (r : ℝ) ^ 5) := by field_simp
            _ ≤ 12 * (1 / ((r - 1 : ℕ) : ℝ) ^ 4 - 1 / (r : ℝ) ^ 4) :=
                mul_le_mul_of_nonneg_left (htele r (by omega)) (by norm_num)
      _ ≤ 12 / (K₀ : ℝ) ^ 4 := by
          rw [← Finset.mul_sum]
          have hsum_tele : ∑ r ∈ Finset.Icc (K₀ + 1) R,
              (1 / ((r - 1 : ℕ) : ℝ) ^ 4 - 1 / (r : ℝ) ^ 4) ≤ 1 / (K₀ : ℝ) ^ 4 := by
            have hIcc : Finset.Icc (K₀ + 1) R = (Finset.range (R - K₀)).image (fun i => K₀ + 1 + i) := by
              ext x; simp only [Finset.mem_Icc, Finset.mem_image, Finset.mem_range]
              constructor
              · intro ⟨h1, h2⟩; exact ⟨x - (K₀ + 1), by omega, by omega⟩
              · rintro ⟨i, hi, rfl⟩; omega
            rw [hIcc, Finset.sum_image (fun a _ b _ h => by omega)]
            have heq : ∀ i, 1 / (((K₀ + 1 + i) - 1 : ℕ) : ℝ) ^ 4 - 1 / ((K₀ + 1 + i : ℕ) : ℝ) ^ 4 =
                (fun n : ℕ => 1 / ((K₀ + n : ℕ) : ℝ) ^ 4) i -
                (fun n : ℕ => 1 / ((K₀ + n : ℕ) : ℝ) ^ 4) (i + 1) := by
              intro i
              have h1 : (K₀ + 1 + i) - 1 = K₀ + i := by omega
              have h2 : K₀ + 1 + i = K₀ + (i + 1) := by omega
              rw [h1, h2]
            simp_rw [heq]
            rw [Finset.sum_range_sub' (fun n : ℕ => 1 / ((K₀ + n : ℕ) : ℝ) ^ 4) (R - K₀)]
            simp only [add_zero]
            have hnn : 0 ≤ 1 / ((K₀ + (R - K₀) : ℕ) : ℝ) ^ 4 := by positivity
            linarith
          have h12 : 12 * (1 / (K₀ : ℝ) ^ 4) = 12 / (K₀ : ℝ) ^ 4 := by ring
          linarith
  have h144 : 9 / (K₀ : ℝ) ^ 4 + 12 / (K₀ : ℝ) ^ 4 ≤ 144 / (K₀ : ℝ) ^ 4 := by
    have : (0 : ℝ) ≤ 1 / (K₀ : ℝ) ^ 4 := by positivity
    have h1 : 9 / (K₀ : ℝ) ^ 4 + 12 / (K₀ : ℝ) ^ 4 = 21 * (1 / (K₀ : ℝ) ^ 4) := by ring
    have h2 : 144 / (K₀ : ℝ) ^ 4 = 144 * (1 / (K₀ : ℝ) ^ 4) := by ring
    linarith
  linarith

/-- Sobolev regularity predicate `u ∈ H^s`. -/
def HasSobolev (s : ℝ) (u : Velocity) : Prop :=
  Summable (fun k : Mode => eigenvalue k ^ s * ‖u.val k‖ ^ 2)

/-- Squared Sobolev norm `‖u‖_{H^s}^2 = ∑ |k|^{2s} ‖u_k‖^2`. -/
def sobolevSq (s : ℝ) (u : Velocity) : ℝ :=
  ∑' k : Mode, eigenvalue k ^ s * ‖u.val k‖ ^ 2

/-- Sobolev norm `‖u‖_{H^s}`. -/
def sobolevNorm (s : ℝ) (u : Velocity) : ℝ :=
  Real.sqrt (sobolevSq s u)

/-- Fourier `ℓ¹` norm `∑ ‖u_k‖`. -/
def l1Norm (u : Velocity) : ℝ := ∑' k : Mode, ‖u.val k‖

/-- Fourier `ℓ¹₁` gradient norm `∑ |k| ‖u_k‖`. -/
def l1GradNorm (u : Velocity) : ℝ := ∑' k : Mode, Real.sqrt (eigenvalue k) * ‖u.val k‖

lemma sobolevSq_nonneg (s : ℝ) (u : Velocity) : 0 ≤ sobolevSq s u :=
  tsum_nonneg fun k => mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg k) s) (sq_nonneg _)

lemma sobolevNorm_nonneg (s : ℝ) (u : Velocity) : 0 ≤ sobolevNorm s u :=
  Real.sqrt_nonneg _

lemma sobolevNorm_sq (s : ℝ) (u : Velocity) : sobolevNorm s u ^ 2 = sobolevSq s u :=
  Real.sq_sqrt (sobolevSq_nonneg s u)

lemma hasSobolev_mono {s₁ s₂ : ℝ} (hs : s₁ ≤ s₂) {u : Velocity} (hu : HasSobolev s₂ u) :
    HasSobolev s₁ u := by
  refine Summable.of_nonneg_of_le (fun k => mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg k) _) (sq_nonneg _))
    (fun k => ?_) hu
  by_cases hk : k = 0
  · subst hk; simp [u.prop.1]
  · exact mul_le_mul_of_nonneg_right
      (Real.rpow_le_rpow_of_exponent_le (eigenvalue_ge_one hk) hs) (sq_nonneg _)

lemma sobolevSq_mono {s₁ s₂ : ℝ} (hs : s₁ ≤ s₂) {u : Velocity} (hu : HasSobolev s₂ u) :
    sobolevSq s₁ u ≤ sobolevSq s₂ u := by
  refine Summable.tsum_le_tsum (fun k => ?_) (hasSobolev_mono hs hu) hu
  by_cases hk : k = 0
  · subst hk; simp [u.prop.1]
  · exact mul_le_mul_of_nonneg_right
      (Real.rpow_le_rpow_of_exponent_le (eigenvalue_ge_one hk) hs) (sq_nonneg _)

lemma norm_sq_le_sobolevSq {s : ℝ} (hs : 0 ≤ s) {u : Velocity} (hu : HasSobolev s u) :
    ‖u‖ ^ 2 ≤ sobolevSq s u := by
  rw [vel_norm_sq]
  refine Summable.tsum_le_tsum (fun k => ?_) (vel_summable_norm_sq u) hu
  by_cases hk : k = 0
  · subst hk; simp [u.prop.1]
  · have h1 : (1 : ℝ) ≤ eigenvalue k ^ s := Real.one_le_rpow (eigenvalue_ge_one hk) hs
    nlinarith [sq_nonneg ‖u.val k‖]

/-- Cauchy-Schwarz for infinite nonnegative sums. -/
lemma tsum_mul_le_sqrt_tsum_sq {ι : Type*} {a b : ι → ℝ}
    (ha : ∀ i, 0 ≤ a i) (hb : ∀ i, 0 ≤ b i)
    (hsa : Summable (fun i => a i ^ 2)) (hsb : Summable (fun i => b i ^ 2)) :
    Summable (fun i => a i * b i) ∧
      (∑' i, a i * b i) ≤ Real.sqrt (∑' i, a i ^ 2) * Real.sqrt (∑' i, b i ^ 2) := by
  have hab : Summable (fun i => a i * b i) := by
    refine Summable.of_nonneg_of_le (fun i => mul_nonneg (ha i) (hb i)) (fun i => ?_)
      ((hsa.add hsb).div_const 2)
    nlinarith [sq_nonneg (a i - b i)]
  refine ⟨hab, ?_⟩
  refine hab.tsum_le_of_sum_le fun s => ?_
  have hfin : (∑ i ∈ s, a i * b i) ^ 2 ≤ (∑ i ∈ s, a i ^ 2) * (∑ i ∈ s, b i ^ 2) :=
    Finset.sum_mul_sq_le_sq_mul_sq s a b
  have ha_le : ∑ i ∈ s, a i ^ 2 ≤ ∑' i, a i ^ 2 := hsa.sum_le_tsum s (fun i _ => sq_nonneg _)
  have hb_le : ∑ i ∈ s, b i ^ 2 ≤ ∑' i, b i ^ 2 := hsb.sum_le_tsum s (fun i _ => sq_nonneg _)
  have h1 : (∑ i ∈ s, a i * b i) ^ 2 ≤ (∑' i, a i ^ 2) * (∑' i, b i ^ 2) :=
    le_trans hfin (mul_le_mul ha_le hb_le (Finset.sum_nonneg fun _ _ => sq_nonneg _)
      (tsum_nonneg fun _ => sq_nonneg _))
  have h2 : (∑ i ∈ s, a i * b i) ^ 2 ≤
      (Real.sqrt (∑' i, a i ^ 2) * Real.sqrt (∑' i, b i ^ 2)) ^ 2 := by
    rw [mul_pow, Real.sq_sqrt (tsum_nonneg fun _ => sq_nonneg _),
      Real.sq_sqrt (tsum_nonneg fun _ => sq_nonneg _)]
    exact h1
  have hnn : 0 ≤ Real.sqrt (∑' i, a i ^ 2) * Real.sqrt (∑' i, b i ^ 2) := by positivity
  have hsum_nn : 0 ≤ ∑ i ∈ s, a i * b i := Finset.sum_nonneg fun i _ => mul_nonneg (ha i) (hb i)
  nlinarith

/-- Constant `C_{lat}(p) = √(∑_{k ≠ 0} |k|^{-2p})`. -/
def latConst (p : ℝ) : ℝ :=
  Real.sqrt (∑' k : Mode, if k = 0 then (0 : ℝ) else eigenvalue k ^ (-p))

lemma latConst_nonneg (p : ℝ) : 0 ≤ latConst p := Real.sqrt_nonneg _

/-- Embedding `H^s ↪ ℓ¹` for any `s > 1`. -/
lemma summable_l1_of_hasSobolev {s : ℝ} (hs : 1 < s) {u : Velocity} (hu : HasSobolev s u) :
    Summable (fun k : Mode => ‖u.val k‖) ∧ l1Norm u ≤ latConst s * sobolevNorm s u := by
  let a : Mode → ℝ := fun k => if k = 0 then 0 else eigenvalue k ^ (-s / 2)
  let b : Mode → ℝ := fun k => eigenvalue k ^ (s / 2) * ‖u.val k‖
  have hsa_eq : (fun k => a k ^ 2) = (fun k => if k = 0 then (0 : ℝ) else eigenvalue k ^ (-s)) := by
    ext k; dsimp [a]; split_ifs with hk
    · simp
    · rw [← Real.rpow_natCast, ← Real.rpow_mul (eigenvalue_nonneg k)]
      congr 1; push_cast; ring
  have hsa : Summable (fun k => a k ^ 2) := by
    rw [hsa_eq]; exact summable_eigenvalue_rpow_neg hs
  have hsb_eq : (fun k => b k ^ 2) = (fun k => eigenvalue k ^ s * ‖u.val k‖ ^ 2) := by
    ext k; dsimp [b]
    rw [mul_pow, ← Real.rpow_natCast, ← Real.rpow_mul (eigenvalue_nonneg k)]
    congr 1; push_cast; ring
  have hsb : Summable (fun k => b k ^ 2) := by rw [hsb_eq]; exact hu
  have hcs := tsum_mul_le_sqrt_tsum_sq
    (fun k => if hk : k = 0 then by simp [a, hk] else by dsimp [a]; rw [if_neg hk]; exact Real.rpow_nonneg (eigenvalue_nonneg k) _)
    (fun k => mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg k) _) (norm_nonneg _)) hsa hsb
  have hmul : (fun k => a k * b k) = (fun k => ‖u.val k‖) := by
    ext k; dsimp [a, b]; by_cases hk : k = 0
    · subst hk; simp [u.prop.1]
    · rw [if_neg hk]
      have hpos := eigenvalue_pos hk
      calc eigenvalue k ^ (-s / 2) * (eigenvalue k ^ (s / 2) * ‖u.val k‖)
          = (eigenvalue k ^ (-s / 2) * eigenvalue k ^ (s / 2)) * ‖u.val k‖ := by ring
        _ = eigenvalue k ^ (-s / 2 + s / 2) * ‖u.val k‖ := by rw [← Real.rpow_add hpos]
        _ = ‖u.val k‖ := by rw [show -s / 2 + s / 2 = 0 by ring, Real.rpow_zero, one_mul]
  rw [hmul, hsa_eq, hsb_eq] at hcs
  exact ⟨hcs.1, hcs.2⟩

/-- Embedding `H^3 ↪ ℓ¹₁` (for `‖∇u‖_{L^∞} ≤ ‖u‖_{ℓ¹₁}`). -/
lemma summable_l1Grad_of_hasSobolev3 {u : Velocity} (hu : HasSobolev 3 u) :
    Summable (fun k : Mode => Real.sqrt (eigenvalue k) * ‖u.val k‖) ∧
      l1GradNorm u ≤ latConst 2 * sobolevNorm 3 u := by
  let a : Mode → ℝ := fun k => if k = 0 then 0 else eigenvalue k ^ (-1 : ℝ)
  let b : Mode → ℝ := fun k => eigenvalue k ^ (3 / 2 : ℝ) * ‖u.val k‖
  have hsa_eq : (fun k => a k ^ 2) = (fun k => if k = 0 then (0 : ℝ) else eigenvalue k ^ (-2 : ℝ)) := by
    ext k; dsimp [a]; split_ifs with hk
    · simp
    · rw [← Real.rpow_natCast, ← Real.rpow_mul (eigenvalue_nonneg k)]; congr 1; norm_num
  have hsa : Summable (fun k => a k ^ 2) := by
    rw [hsa_eq]; exact summable_eigenvalue_rpow_neg (by norm_num)
  have hsb_eq : (fun k => b k ^ 2) = (fun k => eigenvalue k ^ (3 : ℝ) * ‖u.val k‖ ^ 2) := by
    ext k; dsimp [b]
    rw [mul_pow, ← Real.rpow_natCast, ← Real.rpow_mul (eigenvalue_nonneg k)]; congr 1; norm_num
  have hsb : Summable (fun k => b k ^ 2) := by rw [hsb_eq]; exact hu
  have hcs := tsum_mul_le_sqrt_tsum_sq
    (fun k => if hk : k = 0 then by simp [a, hk] else by dsimp [a]; rw [if_neg hk]; exact Real.rpow_nonneg (eigenvalue_nonneg k) _)
    (fun k => mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg k) _) (norm_nonneg _)) hsa hsb
  have hmul : (fun k => a k * b k) = (fun k => Real.sqrt (eigenvalue k) * ‖u.val k‖) := by
    ext k; dsimp [a, b]; by_cases hk : k = 0
    · subst hk; simp [u.prop.1]
    · rw [if_neg hk]
      have hpos := eigenvalue_pos hk
      calc eigenvalue k ^ (-1 : ℝ) * (eigenvalue k ^ (3 / 2 : ℝ) * ‖u.val k‖)
          = (eigenvalue k ^ (-1 : ℝ) * eigenvalue k ^ (3 / 2 : ℝ)) * ‖u.val k‖ := by ring
        _ = eigenvalue k ^ ((-1 : ℝ) + 3 / 2) * ‖u.val k‖ := by rw [← Real.rpow_add hpos]
        _ = Real.sqrt (eigenvalue k) * ‖u.val k‖ := by
            rw [show (-1 : ℝ) + 3 / 2 = 1 / 2 by norm_num, Real.sqrt_eq_rpow]
  rw [hmul, hsa_eq, hsb_eq] at hcs
  exact ⟨hcs.1, hcs.2⟩

/-- `H^3` high-frequency `ℓ¹` tail bound: `‖Q_{K₀} u‖_{ℓ¹} ≤ (12 / K₀^2) * ‖u‖_{H³}`. -/
lemma l1Norm_cutHighProj_le {u : Velocity} (hu : HasSobolev 3 u) (K₀ : ℕ) (hK₀ : 1 ≤ K₀) :
    l1Norm (cutHighProj K₀ u) ≤ (12 / (K₀ : ℝ) ^ 2) * sobolevNorm 3 u := by
  let a : Mode → ℝ := fun k =>
    if ((K₀ : ℝ) ^ 2) < eigenvalue k then eigenvalue k ^ (-3 / 2 : ℝ) else 0
  let b : Mode → ℝ := fun k => eigenvalue k ^ (3 / 2 : ℝ) * ‖u.val k‖
  have hsa_eq : (fun k => a k ^ 2) =
      fun k => if ((K₀ : ℝ) ^ 2) < eigenvalue k then eigenvalue k ^ (-3 : ℝ) else 0 := by
    ext k; dsimp [a]; split_ifs
    · rw [← Real.rpow_natCast, ← Real.rpow_mul (eigenvalue_nonneg k)]; congr 1; norm_num
    · simp
  have hsa : Summable (fun k => a k ^ 2) := by
    rw [hsa_eq]
    refine Summable.of_nonneg_of_le
      (fun k => if h : ((K₀ : ℝ) ^ 2) < eigenvalue k then by rw [if_pos h]; exact Real.rpow_nonneg (eigenvalue_nonneg k) _ else by rw [if_neg h])
      (fun k => ?_) (summable_eigenvalue_rpow_neg (by norm_num : (1 : ℝ) < 3))
    split_ifs with h1 h2
    · subst h2; exfalso; rw [eigenvalue_zero] at h1; linarith [sq_nonneg (K₀ : ℝ)]
    · exact le_rfl
    · exact le_rfl
    · exact Real.rpow_nonneg (eigenvalue_nonneg k) _
  have hsb_eq : (fun k => b k ^ 2) = (fun k => eigenvalue k ^ (3 : ℝ) * ‖u.val k‖ ^ 2) := by
    ext k; dsimp [b]
    rw [mul_pow, ← Real.rpow_natCast, ← Real.rpow_mul (eigenvalue_nonneg k)]; congr 1; norm_num
  have hsb : Summable (fun k => b k ^ 2) := by rw [hsb_eq]; exact hu
  have hcs := tsum_mul_le_sqrt_tsum_sq
    (fun k => if h : ((K₀ : ℝ) ^ 2) < eigenvalue k then by dsimp [a]; rw [if_pos h]; exact Real.rpow_nonneg (eigenvalue_nonneg k) _ else by dsimp [a]; rw [if_neg h])
    (fun k => mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg k) _) (norm_nonneg _)) hsa hsb
  have hmul : (fun k => a k * b k) = (fun k => ‖(cutHighProj K₀ u).val k‖) := by
    ext k; dsimp [a, b]
    have hval : (cutHighProj K₀ u).val k = if ((K₀ : ℝ) ^ 2) < eigenvalue k then u.val k else 0 := rfl
    rw [hval]
    by_cases hgt : ((K₀ : ℝ) ^ 2) < eigenvalue k
    · rw [if_pos hgt, if_pos hgt]
      have hpos : 0 < eigenvalue k := lt_of_le_of_lt (sq_nonneg _) hgt
      calc eigenvalue k ^ (-3 / 2 : ℝ) * (eigenvalue k ^ (3 / 2 : ℝ) * ‖u.val k‖)
          = (eigenvalue k ^ (-3 / 2 : ℝ) * eigenvalue k ^ (3 / 2 : ℝ)) * ‖u.val k‖ := by ring
        _ = eigenvalue k ^ ((-3 / 2 : ℝ) + 3 / 2) * ‖u.val k‖ := by rw [← Real.rpow_add hpos]
        _ = ‖u.val k‖ := by rw [show (-3 / 2 : ℝ) + 3 / 2 = 0 by norm_num, Real.rpow_zero, one_mul]
    · rw [if_neg hgt, if_neg hgt]; simp
  rw [hmul, hsa_eq, hsb_eq] at hcs
  have htail := tsum_eigenvalue_neg3_tail_le K₀ hK₀
  have hsqrt_a : Real.sqrt (∑' k, if ((K₀ : ℝ) ^ 2) < eigenvalue k then eigenvalue k ^ (-3 : ℝ) else 0) ≤
      12 / (K₀ : ℝ) ^ 2 := by
    calc Real.sqrt (∑' k, if ((K₀ : ℝ) ^ 2) < eigenvalue k then eigenvalue k ^ (-3 : ℝ) else 0)
        ≤ Real.sqrt (144 / (K₀ : ℝ) ^ 4) := Real.sqrt_le_sqrt htail
      _ = 12 / (K₀ : ℝ) ^ 2 := by
          have h1 : 144 / (K₀ : ℝ) ^ 4 = (12 / (K₀ : ℝ) ^ 2) ^ 2 := by ring
          rw [h1, Real.sqrt_sq (by positivity)]
  calc l1Norm (cutHighProj K₀ u)
      ≤ Real.sqrt (∑' k, if ((K₀ : ℝ) ^ 2) < eigenvalue k then eigenvalue k ^ (-3 : ℝ) else 0) *
          sobolevNorm 3 u := hcs.2
    _ ≤ (12 / (K₀ : ℝ) ^ 2) * sobolevNorm 3 u :=
        mul_le_mul_of_nonneg_right hsqrt_a (sobolevNorm_nonneg 3 u)

/-- Finite-dimensional `ℓ¹` bound on `cutLowProj K₀ u`: `‖P_{K₀} u‖_{ℓ¹} ≤ (2*K₀+1) * ‖P_{K₀} u‖`. -/
lemma l1Norm_cutLowProj_le (K₀ : ℕ) (u : Velocity) :
    Summable (fun k => ‖(cutLowProj K₀ u).val k‖) ∧
      l1Norm (cutLowProj K₀ u) ≤ (2 * (K₀ : ℝ) + 1) * ‖cutLowProj K₀ u‖ := by
  let S := lowModeFinset (K₀ ^ 2)
  have hsupp : ∀ k, k ∉ S → ‖(cutLowProj K₀ u).val k‖ = 0 := by
    intro k hk
    dsimp [S] at hk
    rw [mem_lowModeFinset] at hk
    push Not at hk
    have hval : (cutLowProj K₀ u).val k = if eigenvalue k ≤ ((K₀ : ℝ) ^ 2) then u.val k else 0 := rfl
    rw [hval, if_neg (by push_cast at hk; linarith)]; simp
  have hsum : Summable (fun k => ‖(cutLowProj K₀ u).val k‖) :=
    summable_of_ne_finset_zero (s := S) hsupp
  refine ⟨hsum, ?_⟩
  unfold l1Norm
  rw [tsum_eq_sum hsupp]
  have hbox : S ⊆ Finset.Icc (-(K₀ : ℤ)) (K₀ : ℤ) ×ˢ Finset.Icc (-(K₀ : ℤ)) (K₀ : ℤ) := by
    intro k hk
    dsimp [S] at hk
    rw [mem_lowModeFinset] at hk
    have hsq : ((fModeMax k : ℝ) ^ 2) ≤ ((K₀ : ℝ) ^ 2) := by
      have := fModeMax_sq_le k; push_cast at hk; linarith
    have hm : fModeMax k ≤ K₀ := by
      have : (fModeMax k : ℝ) ≤ (K₀ : ℝ) := by nlinarith [Nat.cast_nonneg (α := ℝ) (fModeMax k), Nat.cast_nonneg (α := ℝ) K₀]
      exact_mod_cast this
    rw [Finset.mem_product, Finset.mem_Icc, Finset.mem_Icc]
    have h1 : k.1.natAbs ≤ K₀ := le_trans (le_max_left _ _) hm
    have h2 : k.2.natAbs ≤ K₀ := le_trans (le_max_right _ _) hm
    exact ⟨by omega, by omega⟩
  have hcard : (S.card : ℝ) ≤ (2 * (K₀ : ℝ) + 1) ^ 2 := by
    have hbox_card : (Finset.Icc (-(K₀ : ℤ)) (K₀ : ℤ)).card = 2 * K₀ + 1 := by
      rw [Int.card_Icc]; omega
    have hnat : S.card ≤ (2 * K₀ + 1) * (2 * K₀ + 1) := by
      calc S.card ≤ (Finset.Icc (-(K₀ : ℤ)) (K₀ : ℤ) ×ˢ Finset.Icc (-(K₀ : ℤ)) (K₀ : ℤ)).card :=
            Finset.card_le_card hbox
        _ = (2 * K₀ + 1) * (2 * K₀ + 1) := by rw [Finset.card_product, hbox_card]
    have : (S.card : ℝ) ≤ ((2 * K₀ + 1) * (2 * K₀ + 1) : ℕ) := by exact_mod_cast hnat
    push_cast at this; linarith
  have hcs := Finset.sum_mul_sq_le_sq_mul_sq S (fun _ => (1 : ℝ)) (fun k => ‖(cutLowProj K₀ u).val k‖)
  simp only [one_mul, one_pow, Finset.sum_const, nsmul_eq_mul, mul_one] at hcs
  have hnorm_sq : ∑ k ∈ S, ‖(cutLowProj K₀ u).val k‖ ^ 2 ≤ ‖cutLowProj K₀ u‖ ^ 2 := by
    rw [vel_norm_sq]
    exact (vel_summable_norm_sq _).sum_le_tsum S (fun _ _ => sq_nonneg _)
  have hsq : (∑ k ∈ S, ‖(cutLowProj K₀ u).val k‖) ^ 2 ≤ ((2 * (K₀ : ℝ) + 1) * ‖cutLowProj K₀ u‖) ^ 2 := by
    rw [mul_pow]
    exact le_trans hcs (mul_le_mul hcard hnorm_sq (Finset.sum_nonneg fun _ _ => sq_nonneg _) (by positivity))
  have hsum_nn : 0 ≤ ∑ k ∈ S, ‖(cutLowProj K₀ u).val k‖ := Finset.sum_nonneg fun _ _ => norm_nonneg _
  have hrhs_nn : 0 ≤ (2 * (K₀ : ℝ) + 1) * ‖cutLowProj K₀ u‖ := by positivity
  nlinarith

/-! ### Section 4: Hilbert Metric Projection onto Closed Convex Sets -/

/-- Orthogonal metric projection onto a nonempty closed convex set in a complete real Hilbert space. -/
def hilbertProj {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E] [CompleteSpace E]
    (C : Set E) (hne : C.Nonempty) (hclosed : IsClosed C) (hconv : Convex ℝ C) (u : E) : E :=
  Classical.choose (exists_norm_eq_iInf_of_complete_convex hne hclosed.isComplete hconv u)

lemma hilbertProj_mem {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E] [CompleteSpace E]
    (C : Set E) (hne : C.Nonempty) (hclosed : IsClosed C) (hconv : Convex ℝ C) (u : E) :
    hilbertProj C hne hclosed hconv u ∈ C :=
  (Classical.choose_spec (exists_norm_eq_iInf_of_complete_convex hne hclosed.isComplete hconv u)).1

lemma hilbertProj_var_ineq {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E] [CompleteSpace E]
    (C : Set E) (hne : C.Nonempty) (hclosed : IsClosed C) (hconv : Convex ℝ C) (u : E)
    {w : E} (hw : w ∈ C) :
    inner ℝ (u - hilbertProj C hne hclosed hconv u) (w - hilbertProj C hne hclosed hconv u) ≤ 0 := by
  have hspec := Classical.choose_spec
    (exists_norm_eq_iInf_of_complete_convex hne hclosed.isComplete hconv u)
  exact (norm_eq_iInf_iff_real_inner_le_zero hconv hspec.1).mp hspec.2 w hw

lemma hilbertProj_eq_self {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E] [CompleteSpace E]
    (C : Set E) (hne : C.Nonempty) (hclosed : IsClosed C) (hconv : Convex ℝ C)
    {u : E} (hu : u ∈ C) :
    hilbertProj C hne hclosed hconv u = u := by
  have h := hilbertProj_var_ineq C hne hclosed hconv u hu
  rw [real_inner_self_eq_norm_sq] at h
  have h0 : ‖u - hilbertProj C hne hclosed hconv u‖ = 0 := by
    nlinarith [norm_nonneg (u - hilbertProj C hne hclosed hconv u)]
  exact (sub_eq_zero.mp (norm_eq_zero.mp h0)).symm

lemma hilbertProj_lipschitz {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E] [CompleteSpace E]
    (C : Set E) (hne : C.Nonempty) (hclosed : IsClosed C) (hconv : Convex ℝ C) :
    LipschitzWith 1 (hilbertProj C hne hclosed hconv) := by
  refine LipschitzWith.of_dist_le_mul fun u₁ u₂ => ?_
  rw [NNReal.coe_one, one_mul, dist_eq_norm, dist_eq_norm]
  set v₁ := hilbertProj C hne hclosed hconv u₁
  set v₂ := hilbertProj C hne hclosed hconv u₂
  have h1 := hilbertProj_var_ineq C hne hclosed hconv u₁ (hilbertProj_mem C hne hclosed hconv u₂)
  have h2 := hilbertProj_var_ineq C hne hclosed hconv u₂ (hilbertProj_mem C hne hclosed hconv u₁)
  have hsum : ‖v₁ - v₂‖ ^ 2 ≤ inner ℝ (u₁ - u₂) (v₁ - v₂) := by
    have hident : inner ℝ (u₁ - u₂) (v₁ - v₂) - ‖v₁ - v₂‖ ^ 2 =
        -(inner ℝ (u₁ - v₁) (v₂ - v₁) + inner ℝ (u₂ - v₂) (v₁ - v₂)) := by
      rw [← real_inner_self_eq_norm_sq]
      have ha : u₁ - u₂ = (u₁ - v₁) - (u₂ - v₂) + (v₁ - v₂) := by abel
      rw [ha, inner_add_left, inner_sub_left]
      have hb : v₂ - v₁ = -(v₁ - v₂) := by abel
      rw [hb, inner_neg_right]
      ring
    linarith
  have hcs : inner ℝ (u₁ - u₂) (v₁ - v₂) ≤ ‖u₁ - u₂‖ * ‖v₁ - v₂‖ := real_inner_le_norm _ _
  nlinarith [norm_nonneg (v₁ - v₂), norm_nonneg (u₁ - u₂)]

/-- Closed convex Sobolev ball `{u ∈ Velocity | HasSobolev s u ∧ sobolevSq s u ≤ R^2}`. -/
def sobolevBall (s R : ℝ) : Set Velocity :=
  {u : Velocity | HasSobolev s u ∧ sobolevSq s u ≤ R ^ 2}

lemma sobolevBall_iff_finset (s R : ℝ) (u : Velocity) :
    u ∈ sobolevBall s R ↔
      ∀ F : Finset Mode, ∑ k ∈ F, eigenvalue k ^ s * ‖u.val k‖ ^ 2 ≤ R ^ 2 := by
  constructor
  · rintro ⟨hsum, hle⟩ F
    exact le_trans (hsum.sum_le_tsum F (fun k _ => mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg k) s) (sq_nonneg _))) hle
  · intro hF
    have hsum : HasSobolev s u :=
      summable_of_sum_le (fun k => mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg k) s) (sq_nonneg _)) hF
    exact ⟨hsum, hsum.tsum_le_of_sum_le hF⟩

lemma nonempty_sobolevBall (s R : ℝ) : (sobolevBall s R).Nonempty := by
  refine ⟨0, ?_⟩
  rw [sobolevBall_iff_finset]
  intro F
  simp [sq_nonneg]

lemma isClosed_sobolevBall (s R : ℝ) : IsClosed (sobolevBall s R) := by
  have heq : sobolevBall s R =
      ⋂ F : Finset Mode, {u : Velocity | ∑ k ∈ F, eigenvalue k ^ s * ‖u.val k‖ ^ 2 ≤ R ^ 2} := by
    ext u; simp [sobolevBall_iff_finset]
  rw [heq]
  refine isClosed_iInter fun F => isClosed_le ?_ continuous_const
  refine continuous_finsetSum F fun k _ => continuous_const.mul ?_
  exact (((continuous_fourier_eval k).comp continuous_subtype_val).norm).pow 2

lemma convex_sobolevBall (s R : ℝ) : Convex ℝ (sobolevBall s R) := by
  intro u hu v hv a b ha hb hab
  rw [sobolevBall_iff_finset] at hu hv ⊢
  intro F
  have hpt : ∀ k : Mode, ‖(a • u + b • v).val k‖ ^ 2 ≤ a * ‖u.val k‖ ^ 2 + b * ‖v.val k‖ ^ 2 := by
    intro k
    have htri : ‖(a • u + b • v).val k‖ ≤ a * ‖u.val k‖ + b * ‖v.val k‖ := by
      change ‖a • u.val k + b • v.val k‖ ≤ a * ‖u.val k‖ + b * ‖v.val k‖
      calc ‖a • u.val k + b • v.val k‖
          ≤ ‖a • u.val k‖ + ‖b • v.val k‖ := norm_add_le _ _
        _ = |a| * ‖u.val k‖ + |b| * ‖v.val k‖ := by rw [norm_smul, norm_smul, Real.norm_eq_abs, Real.norm_eq_abs]
        _ = a * ‖u.val k‖ + b * ‖v.val k‖ := by rw [abs_of_nonneg ha, abs_of_nonneg hb]
    have hconv_sq : (a * ‖u.val k‖ + b * ‖v.val k‖) ^ 2 ≤ a * ‖u.val k‖ ^ 2 + b * ‖v.val k‖ ^ 2 := by
      have : a * ‖u.val k‖ ^ 2 + b * ‖v.val k‖ ^ 2 - (a * ‖u.val k‖ + b * ‖v.val k‖) ^ 2 =
          a * b * (‖u.val k‖ - ‖v.val k‖) ^ 2 := by
        have ha1 : a = 1 - b := by linarith
        rw [ha1]; ring
      nlinarith [mul_nonneg ha hb, sq_nonneg (‖u.val k‖ - ‖v.val k‖)]
    nlinarith [norm_nonneg ((a • u + b • v).val k)]
  calc ∑ k ∈ F, eigenvalue k ^ s * ‖(a • u + b • v).val k‖ ^ 2
      ≤ ∑ k ∈ F, eigenvalue k ^ s * (a * ‖u.val k‖ ^ 2 + b * ‖v.val k‖ ^ 2) :=
        Finset.sum_le_sum fun k _ => mul_le_mul_of_nonneg_left (hpt k) (Real.rpow_nonneg (eigenvalue_nonneg k) s)
    _ = a * (∑ k ∈ F, eigenvalue k ^ s * ‖u.val k‖ ^ 2) +
          b * (∑ k ∈ F, eigenvalue k ^ s * ‖v.val k‖ ^ 2) := by
        simp_rw [mul_add, Finset.sum_add_distrib]
        rw [Finset.mul_sum, Finset.mul_sum]
        congr 1 <;> (refine Finset.sum_congr rfl fun k _ => by ring)
    _ ≤ a * R ^ 2 + b * R ^ 2 := add_le_add (mul_le_mul_of_nonneg_left (hu F) ha) (mul_le_mul_of_nonneg_left (hv F) hb)
    _ = R ^ 2 := by rw [← add_mul, hab, one_mul]

/-- Global 1-Lipschitz `L²`-projection onto the Sobolev ball `sobolevBall s R`. -/
def sobolevProj (s R : ℝ) : Velocity → Velocity :=
  hilbertProj (sobolevBall s R) (nonempty_sobolevBall s R) (isClosed_sobolevBall s R) (convex_sobolevBall s R)

lemma sobolevProj_mem (s R : ℝ) (u : Velocity) : sobolevProj s R u ∈ sobolevBall s R :=
  hilbertProj_mem _ _ _ _ u

lemma sobolevProj_eq_self (s R : ℝ) {u : Velocity} (hu : u ∈ sobolevBall s R) :
    sobolevProj s R u = u :=
  hilbertProj_eq_self _ _ _ _ hu

lemma sobolevProj_lipschitz (s R : ℝ) : LipschitzWith 1 (sobolevProj s R) :=
  hilbertProj_lipschitz _ _ _ _

/-! ### Section 5: Leray Projection, Bilinear Advection `b(u, v)`, Young Bounds, Skew-Symmetry -/

/-- Leray projection on a single Fourier mode `k ≠ 0` (identity-orthogonal onto `k^⊥`). -/
def lerayProj (k : Mode) (z : FourierVector) : FourierVector :=
  if k = 0 then 0 else
    let kc : Fin 2 → ℂ := fun r => if r = 0 then (k.1 : ℂ) else (k.2 : ℂ)
    let dot : ℂ := kc 0 * z 0 + kc 1 * z 1
    WithLp.toLp 2 (fun j : Fin 2 => z j - kc j * dot / (eigenvalue k : ℂ))

lemma lerayProj_apply_ne {k : Mode} (hk : k ≠ 0) (z : FourierVector) (j : Fin 2) :
    lerayProj k z j = z j - (if j = 0 then (k.1 : ℂ) else (k.2 : ℂ)) *
      ((k.1 : ℂ) * z 0 + (k.2 : ℂ) * z 1) / (eigenvalue k : ℂ) := by
  unfold lerayProj; rw [if_neg hk]; rfl

lemma lerayProj_modeDot (k : Mode) (z : FourierVector) : modeDot k (lerayProj k z) = 0 := by
  by_cases hk : k = 0
  · subst hk; simp [lerayProj, modeDot]
  · unfold modeDot
    rw [lerayProj_apply_ne hk, lerayProj_apply_ne hk]
    have h10 : ¬((1 : Fin 2) = 0) := by decide
    simp only [↓reduceIte, h10]
    have hne : (eigenvalue k : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr (ne_of_gt (eigenvalue_pos hk))
    have heig : (eigenvalue k : ℂ) = (k.1 : ℂ) ^ 2 + (k.2 : ℂ) ^ 2 := by
      unfold eigenvalue; push_cast; ring
    field_simp
    rw [heig]; ring

lemma lerayProj_norm_le (k : Mode) (z : FourierVector) : ‖lerayProj k z‖ ≤ ‖z‖ := by
  by_cases hk : k = 0
  · subst hk; simp [lerayProj]
  · have hsq : ‖lerayProj k z‖ ^ 2 ≤ ‖z‖ ^ 2 := by
      rw [fourierVec_norm_sq, fourierVec_norm_sq, lerayProj_apply_ne hk, lerayProj_apply_ne hk]
      have h10 : ¬((1 : Fin 2) = 0) := by decide
      simp only [↓reduceIte, h10]
      set lam : ℝ := eigenvalue k
      have hlam_pos : 0 < lam := eigenvalue_pos hk
      set d : ℂ := (k.1 : ℂ) * z 0 + (k.2 : ℂ) * z 1
      have hlam_eq : (k.1 : ℝ) ^ 2 + (k.2 : ℝ) ^ 2 = lam := rfl
      have hident : ‖z 0 - (k.1 : ℂ) * d / (lam : ℂ)‖ ^ 2 +
          ‖z 1 - (k.2 : ℂ) * d / (lam : ℂ)‖ ^ 2 =
          ‖z 0‖ ^ 2 + ‖z 1‖ ^ 2 - ‖d‖ ^ 2 / lam := by
        have hnormSq : ∀ w : ℂ, ‖w‖ ^ 2 = Complex.normSq w := fun w => by
          rw [Complex.normSq_eq_norm_sq]
        simp_rw [hnormSq]
        have hre : ∀ a b : ℂ, Complex.normSq (a - b) =
            Complex.normSq a - 2 * (a * star b).re + Complex.normSq b := by
          intro a b
          rw [sub_eq_add_neg, Complex.normSq_add, Complex.normSq_neg]
          simp [Complex.mul_re]
          ring
        rw [hre, hre]
        have hlam_ne : lam ≠ 0 := ne_of_gt hlam_pos
        have hb0 : Complex.normSq ((k.1 : ℂ) * d / (lam : ℂ)) =
            (k.1 : ℝ) ^ 2 * Complex.normSq d / lam ^ 2 := by
          rw [Complex.normSq_div, Complex.normSq_mul, Complex.normSq_ofReal, Complex.normSq_intCast]
          ring
        have hb1 : Complex.normSq ((k.2 : ℂ) * d / (lam : ℂ)) =
            (k.2 : ℝ) ^ 2 * Complex.normSq d / lam ^ 2 := by
          rw [Complex.normSq_div, Complex.normSq_mul, Complex.normSq_ofReal, Complex.normSq_intCast]
          ring
        have hcross : (z 0 * star ((k.1 : ℂ) * d / (lam : ℂ))).re +
            (z 1 * star ((k.2 : ℂ) * d / (lam : ℂ))).re = Complex.normSq d / lam := by
          have hk1s : star (k.1 : ℂ) = (k.1 : ℂ) := by simp
          have hk2s : star (k.2 : ℂ) = (k.2 : ℂ) := by simp
          have hlams : star (lam : ℂ) = (lam : ℂ) := by simp
          have h1 : z 0 * star ((k.1 : ℂ) * d / (lam : ℂ)) +
              z 1 * star ((k.2 : ℂ) * d / (lam : ℂ)) =
              d * star d / (lam : ℂ) := by
            simp only [star_div₀, star_mul', hk1s, hk2s, hlams, d]
            ring
          rw [← Complex.add_re, h1, Complex.star_def, Complex.mul_conj,
            Complex.div_ofReal_re, Complex.ofReal_re]
        rw [hb0, hb1]
        have hsum_b : (k.1 : ℝ) ^ 2 * Complex.normSq d / lam ^ 2 +
            (k.2 : ℝ) ^ 2 * Complex.normSq d / lam ^ 2 = Complex.normSq d / lam := by
          have : (k.1 : ℝ) ^ 2 * Complex.normSq d + (k.2 : ℝ) ^ 2 * Complex.normSq d =
              lam * Complex.normSq d := by rw [← add_mul, hlam_eq]
          rw [← add_div, this]; field_simp
        linarith
      rw [hident]
      have hnn : 0 ≤ ‖d‖ ^ 2 / lam := div_nonneg (sq_nonneg _) (le_of_lt hlam_pos)
      linarith
    nlinarith [norm_nonneg (lerayProj k z), norm_nonneg z]

lemma lerayProj_inner_eq {k : Mode} {z w : FourierVector} (hk : k ≠ 0) (hw : modeDot k w = 0) :
    inner ℂ (lerayProj k z) w = inner ℂ z w := by
  rw [PiLp.inner_apply, PiLp.inner_apply, Fin.sum_univ_two, Fin.sum_univ_two]
  have h10 : ¬((1 : Fin 2) = 0) := by decide
  simp only [RCLike.inner_apply, lerayProj_apply_ne hk, ↓reduceIte, h10]
  have hstar_k1 : (starRingEnd ℂ) (k.1 : ℂ) = (k.1 : ℂ) := by simp
  have hstar_k2 : (starRingEnd ℂ) (k.2 : ℂ) = (k.2 : ℂ) := by simp
  have hstar_lam : (starRingEnd ℂ) (eigenvalue k : ℂ) = (eigenvalue k : ℂ) := by simp
  simp only [map_sub, map_div₀, map_mul, hstar_k1, hstar_k2, hstar_lam]
  unfold modeDot at hw
  linear_combination -((starRingEnd ℂ) ((k.1 : ℂ) * z 0 + (k.2 : ℂ) * z 1) / (eigenvalue k : ℂ)) * hw

lemma lerayProj_neg_star (k : Mode) (z w : FourierVector)
    (hstar : ∀ j : Fin 2, w j = star (z j)) (j : Fin 2) :
    lerayProj (-k) w j = star (lerayProj k z j) := by
  by_cases hk : k = 0
  · subst hk; simp [lerayProj]
  · have hnk : -k ≠ 0 := neg_ne_zero.mpr hk
    rw [lerayProj_apply_ne hnk, lerayProj_apply_ne hk, hstar 0, hstar 1, hstar j, eigenvalue_neg]
    fin_cases j <;> simp [sub_eq_add_neg] <;> ring

/-- Raw bilinear Fourier coefficient `i * ∑_l (k · u_l) v_{k-l}` for any `u, v : Velocity`. -/
def rawBilinCoeff (u v : Velocity) (k : Mode) : FourierVector :=
  WithLp.toLp 2 (fun r : Fin 2 =>
    Complex.I * ∑' l : Mode, modeDot k (u.val l) * v.val (k - l) r)

/-- Leray-projected bilinear advection coefficient `b(u, v)_k`. -/
def advBilinCoeff (u v : Velocity) (k : Mode) : FourierVector :=
  if k = 0 then 0 else lerayProj k (rawBilinCoeff u v k)

lemma advBilinCoeff_diag (u : Velocity) (k : Mode) (j : Fin 2) :
    advBilinCoeff u u k j = advection u k j := by
  unfold advBilinCoeff advection
  by_cases hk : k = 0
  · subst hk; simp
  · rw [if_neg hk, if_neg hk, lerayProj_apply_ne hk]
    rfl

lemma rawBilinCoeff_summable (u v : Velocity) (k : Mode) (r : Fin 2) :
    Summable (fun l : Mode => modeDot k (u.val l) * v.val (k - l) r) := by
  refine Summable.of_norm_bounded
    (g := fun l => Real.sqrt (eigenvalue k) * ((‖u.val l‖ ^ 2 + ‖v.val (k - l)‖ ^ 2) / 2)) ?_ ?_
  · have h1 := vel_summable_norm_sq u
    have h2 : Summable (fun l : Mode => ‖v.val (k - l)‖ ^ 2) :=
      (vel_summable_norm_sq v).comp_injective (fun a b h => by
        have : k - (k - a) = k - (k - b) := congrArg (k - ·) h
        simpa using this)
    exact ((h1.add h2).div_const 2).mul_left _
  · intro l
    rw [norm_mul]
    have h1 := modeDot_le k (u.val l)
    have h2 : ‖v.val (k - l) r‖ ≤ ‖v.val (k - l)‖ := PiLp.norm_apply_le _ r
    have h3 : ‖u.val l‖ * ‖v.val (k - l)‖ ≤ (‖u.val l‖ ^ 2 + ‖v.val (k - l)‖ ^ 2) / 2 := by
      nlinarith [sq_nonneg (‖u.val l‖ - ‖v.val (k - l)‖)]
    calc ‖modeDot k (u.val l)‖ * ‖v.val (k - l) r‖
        ≤ (Real.sqrt (eigenvalue k) * ‖u.val l‖) * ‖v.val (k - l)‖ :=
          mul_le_mul h1 h2 (norm_nonneg _) (by positivity)
      _ = Real.sqrt (eigenvalue k) * (‖u.val l‖ * ‖v.val (k - l)‖) := by ring
      _ ≤ Real.sqrt (eigenvalue k) * ((‖u.val l‖ ^ 2 + ‖v.val (k - l)‖ ^ 2) / 2) :=
          mul_le_mul_of_nonneg_left h3 (Real.sqrt_nonneg _)

lemma rawBilinCoeff_norm_le_conv (u v : Velocity) (k : Mode) :
    ‖rawBilinCoeff u v k‖ ≤ Real.sqrt (eigenvalue k) * ∑' l : Mode, ‖u.val l‖ * ‖v.val (k - l)‖ := by
  have hsum_uv : Summable (fun l : Mode => ‖u.val l‖ * ‖v.val (k - l)‖) := by
    have hv_shift : Summable (fun l : Mode => ‖v.val (k - l)‖ ^ 2) :=
      (vel_summable_norm_sq v).comp_injective (fun a b h => by
        have : k - (k - a) = k - (k - b) := congrArg (k - ·) h; simpa using this)
    refine Summable.of_nonneg_of_le (fun l => mul_nonneg (norm_nonneg _) (norm_nonneg _)) (fun l => ?_)
      (((vel_summable_norm_sq u).add hv_shift).div_const 2)
    change ‖u.val l‖ * ‖v.val (k - l)‖ ≤ (‖u.val l‖ ^ 2 + ‖v.val (k - l)‖ ^ 2) / 2
    nlinarith [sq_nonneg (‖u.val l‖ - ‖v.val (k - l)‖)]
  have hsum_vec : Summable (fun l : Mode => modeDot k (u.val l) • v.val (k - l)) := by
    refine Summable.of_norm_bounded (g := fun l => Real.sqrt (eigenvalue k) * (‖u.val l‖ * ‖v.val (k - l)‖))
      (hsum_uv.mul_left _) fun l => ?_
    rw [norm_smul]
    calc ‖modeDot k (u.val l)‖ * ‖v.val (k - l)‖
        ≤ (Real.sqrt (eigenvalue k) * ‖u.val l‖) * ‖v.val (k - l)‖ :=
          mul_le_mul_of_nonneg_right (modeDot_le k (u.val l)) (norm_nonneg _)
      _ = Real.sqrt (eigenvalue k) * (‖u.val l‖ * ‖v.val (k - l)‖) := by ring
  have hvec_eq : rawBilinCoeff u v k = Complex.I • ∑' l : Mode, modeDot k (u.val l) • v.val (k - l) := by
    apply PiLp.ext; intro r
    change Complex.I * ∑' l : Mode, modeDot k (u.val l) * v.val (k - l) r =
      Complex.I * (∑' l : Mode, modeDot k (u.val l) • v.val (k - l)) r
    congr 1
    exact (ContinuousLinearMap.map_tsum (PiLp.proj (𝕜 := ℂ) (p := 2) (fun _ : Fin 2 => ℂ) r) hsum_vec).symm
  rw [hvec_eq, norm_smul, Complex.norm_I, one_mul]
  calc ‖∑' l : Mode, modeDot k (u.val l) • v.val (k - l)‖
      ≤ ∑' l : Mode, ‖modeDot k (u.val l) • v.val (k - l)‖ := norm_tsum_le_tsum_norm hsum_vec.norm
    _ ≤ ∑' l : Mode, Real.sqrt (eigenvalue k) * (‖u.val l‖ * ‖v.val (k - l)‖) := by
        refine Summable.tsum_le_tsum (fun l => ?_) hsum_vec.norm (hsum_uv.mul_left _)
        rw [norm_smul]
        calc ‖modeDot k (u.val l)‖ * ‖v.val (k - l)‖
            ≤ (Real.sqrt (eigenvalue k) * ‖u.val l‖) * ‖v.val (k - l)‖ :=
              mul_le_mul_of_nonneg_right (modeDot_le k (u.val l)) (norm_nonneg _)
          _ = Real.sqrt (eigenvalue k) * (‖u.val l‖ * ‖v.val (k - l)‖) := by ring
    _ = Real.sqrt (eigenvalue k) * ∑' l : Mode, ‖u.val l‖ * ‖v.val (k - l)‖ := tsum_mul_left

/-- Mode-wise bound using `k · u_l = (k - l) · u_l`: `‖b(u,v)_k‖ ≤ ∑_l ‖u_l‖ * |k-l| * ‖v_{k-l}‖`. -/
lemma advBilinCoeff_norm_le_grad_conv (u v : Velocity) (k : Mode)
    (hsum : Summable (fun l : Mode => ‖u.val l‖ * (Real.sqrt (eigenvalue (k - l)) * ‖v.val (k - l)‖))) :
    ‖advBilinCoeff u v k‖ ≤ ∑' l : Mode, ‖u.val l‖ * (Real.sqrt (eigenvalue (k - l)) * ‖v.val (k - l)‖) := by
  unfold advBilinCoeff
  split_ifs with hk
  · simp; exact tsum_nonneg fun _ => by positivity
  · refine le_trans (lerayProj_norm_le k _) ?_
    have hsum_vec : Summable (fun l : Mode => modeDot k (u.val l) • v.val (k - l)) := by
      refine Summable.of_norm_bounded hsum fun l => ?_
      rw [norm_smul, modeDot_sub_eq k l]
      calc ‖modeDot (k - l) (u.val l)‖ * ‖v.val (k - l)‖
          ≤ (Real.sqrt (eigenvalue (k - l)) * ‖u.val l‖) * ‖v.val (k - l)‖ :=
            mul_le_mul_of_nonneg_right (modeDot_le (k - l) (u.val l)) (norm_nonneg _)
        _ = ‖u.val l‖ * (Real.sqrt (eigenvalue (k - l)) * ‖v.val (k - l)‖) := by ring
    have hvec_eq : rawBilinCoeff u v k = Complex.I • ∑' l : Mode, modeDot k (u.val l) • v.val (k - l) := by
      apply PiLp.ext; intro r
      change Complex.I * ∑' l : Mode, modeDot k (u.val l) * v.val (k - l) r =
        Complex.I * (∑' l : Mode, modeDot k (u.val l) • v.val (k - l)) r
      congr 1
      exact (ContinuousLinearMap.map_tsum (PiLp.proj (𝕜 := ℂ) (p := 2) (fun _ : Fin 2 => ℂ) r) hsum_vec).symm
    rw [hvec_eq, norm_smul, Complex.norm_I, one_mul]
    calc ‖∑' l : Mode, modeDot k (u.val l) • v.val (k - l)‖
        ≤ ∑' l : Mode, ‖modeDot k (u.val l) • v.val (k - l)‖ := norm_tsum_le_tsum_norm hsum_vec.norm
      _ ≤ ∑' l : Mode, ‖u.val l‖ * (Real.sqrt (eigenvalue (k - l)) * ‖v.val (k - l)‖) := by
          refine Summable.tsum_le_tsum (fun l => ?_) hsum_vec.norm hsum
          rw [norm_smul, modeDot_sub_eq k l]
          calc ‖modeDot (k - l) (u.val l)‖ * ‖v.val (k - l)‖
              ≤ (Real.sqrt (eigenvalue (k - l)) * ‖u.val l‖) * ‖v.val (k - l)‖ :=
                mul_le_mul_of_nonneg_right (modeDot_le (k - l) (u.val l)) (norm_nonneg _)
            _ = ‖u.val l‖ * (Real.sqrt (eigenvalue (k - l)) * ‖v.val (k - l)‖) := by ring

lemma advBilinCoeff_norm_le_L2 (u v : Velocity) (k : Mode) :
    ‖advBilinCoeff u v k‖ ≤ Real.sqrt (eigenvalue k) * (‖u‖ * ‖v‖) := by
  unfold advBilinCoeff
  by_cases hk : k = 0
  · rw [if_pos hk, norm_zero]; positivity
  · rw [if_neg hk]
    refine le_trans (lerayProj_norm_le k _) (le_trans (rawBilinCoeff_norm_le_conv u v k) ?_)
    refine mul_le_mul_of_nonneg_left ?_ (Real.sqrt_nonneg _)
    have hcs := tsum_mul_le_sqrt_tsum_sq
      (fun l => norm_nonneg (u.val l)) (fun l => norm_nonneg (v.val (k - l)))
      (vel_summable_norm_sq u)
      ((vel_summable_norm_sq v).comp_injective (fun a b h => by
        have : k - (k - a) = k - (k - b) := congrArg (k - ·) h; simpa using this))
    have hshift : ∑' l : Mode, ‖v.val (k - l)‖ ^ 2 = ‖v‖ ^ 2 := by
      rw [vel_norm_sq]
      exact Equiv.tsum_eq (Equiv.subLeft k) (fun m => ‖v.val m‖ ^ 2)
    calc ∑' l : Mode, ‖u.val l‖ * ‖v.val (k - l)‖
        ≤ Real.sqrt (∑' l, ‖u.val l‖ ^ 2) * Real.sqrt (∑' l, ‖v.val (k - l)‖ ^ 2) := hcs.2
      _ = ‖u‖ * ‖v‖ := by
          rw [← vel_norm_sq u, hshift, Real.sqrt_sq (norm_nonneg u), Real.sqrt_sq (norm_nonneg v)]

lemma advBilinCoeff_real (u v : Velocity) (k : Mode) (j : Fin 2) :
    advBilinCoeff u v (-k) j = star (advBilinCoeff u v k j) := by
  unfold advBilinCoeff
  by_cases hk : k = 0
  · subst hk; simp
  · have hnk : -k ≠ 0 := neg_ne_zero.mpr hk
    rw [if_neg hnk, if_neg hk]
    apply lerayProj_neg_star
    intro r
    change Complex.I * ∑' l : Mode, modeDot (-k) (u.val l) * v.val (-k - l) r =
      star (Complex.I * ∑' l : Mode, modeDot k (u.val l) * v.val (k - l) r)
    rw [star_mul', Complex.star_def, Complex.conj_I, Complex.conj_tsum]
    have hreidx : ∑' l : Mode, modeDot (-k) (u.val l) * v.val (-k - l) r =
        ∑' l : Mode, modeDot (-k) (u.val (-l)) * v.val (-k - (-l)) r :=
      (Equiv.tsum_eq (Equiv.neg Mode) _).symm
    rw [hreidx]
    have hterm : ∀ l : Mode,
        modeDot (-k) (u.val (-l)) * v.val (-k - (-l)) r =
        -((starRingEnd ℂ) (modeDot k (u.val l) * v.val (k - l) r)) := by
      intro l
      have hv_eq : -k - (-l) = -(k - l) := by abel
      rw [hv_eq, v.prop.2.1 (k - l) r]
      have hmd : modeDot (-k) (u.val (-l)) = -(starRingEnd ℂ) (modeDot k (u.val l)) := by
        unfold modeDot
        rw [u.prop.2.1 l 0, u.prop.2.1 l 1]
        simp [Complex.star_def, sub_eq_add_neg]; ring
      rw [hmd, map_mul, Complex.star_def]; ring
    simp_rw [hterm, tsum_neg]
    ring

/-- Young's convolution inequality `ℓ¹ * ℓ² → ℓ²` for nonnegative sequences on `Mode`. -/
lemma young_l1_l2 {a b : Mode → ℝ}
    (ha_nn : ∀ k, 0 ≤ a k) (hb_nn : ∀ k, 0 ≤ b k)
    (ha_sum : Summable a) (hb_sq : Summable (fun k => b k ^ 2)) :
    (∀ k, Summable (fun l => a l * b (k - l))) ∧
    Summable (fun k => (∑' l, a l * b (k - l)) ^ 2) ∧
    (∑' k, (∑' l, a l * b (k - l)) ^ 2) ≤ (∑' l, a l) ^ 2 * (∑' m, b m ^ 2) := by
  have hconv_sum : ∀ k, Summable (fun l => a l * b (k - l)) := by
    intro k
    have h1 : Summable (fun l => (Real.sqrt (a l)) ^ 2) := by
      simpa [Real.sq_sqrt (ha_nn _)] using ha_sum
    have h2 : Summable (fun l => (Real.sqrt (a l) * b (k - l)) ^ 2) := by
      refine Summable.of_nonneg_of_le (fun _ => sq_nonneg _) (fun l => ?_)
        ((hb_sq.comp_injective (fun x y h => by
          have : k - (k - x) = k - (k - y) := congrArg (k - ·) h; simpa using this)).mul_left (∑' m, a m))
      rw [mul_pow, Real.sq_sqrt (ha_nn l)]
      exact mul_le_mul_of_nonneg_right (ha_sum.le_tsum l (fun _ _ => ha_nn _)) (sq_nonneg _)
    have hcs := tsum_mul_le_sqrt_tsum_sq
      (fun l => Real.sqrt_nonneg (a l))
      (fun l => mul_nonneg (Real.sqrt_nonneg (a l)) (hb_nn (k - l))) h1 h2
    convert hcs.1 using 1
    ext l; rw [← mul_assoc, Real.mul_self_sqrt (ha_nn l)]
  -- Pointwise Cauchy-Schwarz: (∑_l a_l b_{k-l})^2 ≤ (∑_l a_l) * (∑_l a_l b_{k-l}^2)
  have hpt : ∀ k, (∑' l, a l * b (k - l)) ^ 2 ≤ (∑' l, a l) * ∑' l, a l * b (k - l) ^ 2 := by
    intro k
    have h1 : Summable (fun l => (Real.sqrt (a l)) ^ 2) := by
      simpa [Real.sq_sqrt (ha_nn _)] using ha_sum
    have h2 : Summable (fun l => (Real.sqrt (a l) * b (k - l)) ^ 2) := by
      refine Summable.of_nonneg_of_le (fun _ => sq_nonneg _) (fun l => ?_)
        ((hb_sq.comp_injective (fun x y h => by
          have : k - (k - x) = k - (k - y) := congrArg (k - ·) h; simpa using this)).mul_left (∑' m, a m))
      rw [mul_pow, Real.sq_sqrt (ha_nn l)]
      exact mul_le_mul_of_nonneg_right (ha_sum.le_tsum l (fun _ _ => ha_nn _)) (sq_nonneg _)
    have hcs := tsum_mul_le_sqrt_tsum_sq
      (fun l => Real.sqrt_nonneg (a l))
      (fun l => mul_nonneg (Real.sqrt_nonneg (a l)) (hb_nn (k - l))) h1 h2
    have hprod : (fun l => Real.sqrt (a l) * (Real.sqrt (a l) * b (k - l))) = fun l => a l * b (k - l) := by
      ext l; rw [← mul_assoc, Real.mul_self_sqrt (ha_nn l)]
    rw [hprod] at hcs
    have hsq1 : (fun l => Real.sqrt (a l) ^ 2) = a := by ext l; exact Real.sq_sqrt (ha_nn l)
    have hsq2 : (fun l => (Real.sqrt (a l) * b (k - l)) ^ 2) = fun l => a l * b (k - l) ^ 2 := by
      ext l; rw [mul_pow, Real.sq_sqrt (ha_nn l)]
    rw [hsq1, hsq2] at hcs
    have hnn_lhs : 0 ≤ ∑' l, a l * b (k - l) := tsum_nonneg fun l => mul_nonneg (ha_nn l) (hb_nn _)
    calc (∑' l, a l * b (k - l)) ^ 2
        ≤ (Real.sqrt (∑' l, a l) * Real.sqrt (∑' l, a l * b (k - l) ^ 2)) ^ 2 :=
          pow_le_pow_left₀ hnn_lhs hcs.2 2
      _ = (∑' l, a l) * ∑' l, a l * b (k - l) ^ 2 := by
          rw [mul_pow, Real.sq_sqrt (tsum_nonneg ha_nn),
            Real.sq_sqrt (tsum_nonneg fun l => mul_nonneg (ha_nn l) (sq_nonneg _))]
  -- Tonelli on finite sums over k: ∑_{k ∈ F} (∑_l a_l b_{k-l}^2) ≤ (∑_l a_l) * (∑_m b_m^2)
  have hfin_bound : ∀ F : Finset Mode,
      ∑ k ∈ F, (∑' l, a l * b (k - l)) ^ 2 ≤ (∑' l, a l) ^ 2 * (∑' m, b m ^ 2) := by
    intro F
    have hinner : ∀ k, Summable (fun l => a l * b (k - l) ^ 2) := by
      intro k
      refine Summable.of_nonneg_of_le (fun l => mul_nonneg (ha_nn l) (sq_nonneg _)) (fun l => ?_)
        ((hb_sq.comp_injective (fun x y h => by
          have : k - (k - x) = k - (k - y) := congrArg (k - ·) h; simpa using this)).mul_left (∑' m, a m))
      exact mul_le_mul_of_nonneg_right (ha_sum.le_tsum l (fun _ _ => ha_nn _)) (sq_nonneg _)
    have hsum_F : ∑ k ∈ F, ∑' l, a l * b (k - l) ^ 2 ≤ (∑' l, a l) * (∑' m, b m ^ 2) := by
      rw [← Summable.tsum_finsetSum (fun k _ => hinner k), ← tsum_mul_right]
      refine Summable.tsum_le_tsum (fun l => ?_)
        (summable_sum fun k _ => hinner k) (ha_sum.mul_right (∑' m, b m ^ 2))
      rw [← Finset.mul_sum]
      refine mul_le_mul_of_nonneg_left ?_ (ha_nn l)
      have hinj : Set.InjOn (fun k : Mode => k - l) (F : Set Mode) :=
        fun x _ y _ h => sub_left_inj.mp h
      rw [← Finset.sum_image (f := fun m => b m ^ 2) hinj]
      exact hb_sq.sum_le_tsum _ (fun _ _ => sq_nonneg _)
    calc ∑ k ∈ F, (∑' l, a l * b (k - l)) ^ 2
        ≤ ∑ k ∈ F, (∑' l, a l) * ∑' l, a l * b (k - l) ^ 2 := Finset.sum_le_sum fun k _ => hpt k
      _ = (∑' l, a l) * ∑ k ∈ F, ∑' l, a l * b (k - l) ^ 2 := (Finset.mul_sum _ _ _).symm
      _ ≤ (∑' l, a l) * ((∑' l, a l) * ∑' m, b m ^ 2) :=
          mul_le_mul_of_nonneg_left hsum_F (tsum_nonneg ha_nn)
      _ = (∑' l, a l) ^ 2 * (∑' m, b m ^ 2) := by ring
  have hsq_sum : Summable (fun k => (∑' l, a l * b (k - l)) ^ 2) :=
    summable_of_sum_le (fun _ => sq_nonneg _) hfin_bound
  exact ⟨hconv_sum, hsq_sum, hsq_sum.tsum_le_of_sum_le hfin_bound⟩

/-- Bilinear `A^{-1/2} b(u, v) : Velocity` (given square-summability of `|k|^{-1} ‖b(u,v)_k‖`). -/
def invSqrtAdvBilin (u v : Velocity)
    (hsum : Summable (fun k : Mode =>
      ‖if k = 0 then (0 : FourierVector) else ((Real.sqrt (eigenvalue k))⁻¹ : ℂ) • advBilinCoeff u v k‖ ^ 2)) :
    Velocity :=
  mkVelocity
    (fun k => if k = 0 then 0 else ((Real.sqrt (eigenvalue k))⁻¹ : ℂ) • advBilinCoeff u v k)
    hsum
    (by simp)
    (by
      intro k j
      by_cases hk : k = 0
      · subst hk; simp
      · have hnk : -k ≠ 0 := neg_ne_zero.mpr hk
        rw [if_neg hnk, if_neg hk]
        change ((Real.sqrt (eigenvalue (-k)))⁻¹ : ℂ) * advBilinCoeff u v (-k) j =
          star (((Real.sqrt (eigenvalue k))⁻¹ : ℂ) * advBilinCoeff u v k j)
        rw [eigenvalue_neg, advBilinCoeff_real, star_mul']
        simp [Complex.star_def, mul_comm])
    (by
      intro k
      by_cases hk : k = 0
      · subst hk; simp [modeDot]
      · rw [if_neg hk]
        unfold modeDot
        have hdiv : modeDot k (advBilinCoeff u v k) = 0 := by
          unfold advBilinCoeff; rw [if_neg hk]; exact lerayProj_modeDot k _
        unfold modeDot at hdiv
        change (k.1 : ℂ) * (((Real.sqrt (eigenvalue k))⁻¹ : ℂ) * advBilinCoeff u v k 0) +
          (k.2 : ℂ) * (((Real.sqrt (eigenvalue k))⁻¹ : ℂ) * advBilinCoeff u v k 1) = 0
        linear_combination ((Real.sqrt (eigenvalue k))⁻¹ : ℂ) * hdiv)

lemma preparedAdvection_invSqrtAdvBilin (u v : Velocity) (hsum) (k : Mode) (j : Fin 2) :
    (Real.sqrt (eigenvalue k) : ℂ) * (invSqrtAdvBilin u v hsum).val k j = advBilinCoeff u v k j := by
  unfold invSqrtAdvBilin
  rw [mkVelocity_apply]
  by_cases hk : k = 0
  · subst hk; simp [advBilinCoeff]
  · rw [if_neg hk]
    change (Real.sqrt (eigenvalue k) : ℂ) * (((Real.sqrt (eigenvalue k))⁻¹ : ℂ) * advBilinCoeff u v k j) =
      advBilinCoeff u v k j
    have hne : (Real.sqrt (eigenvalue k) : ℂ) ≠ 0 :=
      Complex.ofReal_ne_zero.mpr (ne_of_gt (Real.sqrt_pos.mpr (eigenvalue_pos hk)))
    rw [← mul_assoc, mul_inv_cancel₀ hne, one_mul]

/-- Summability and norm bound for `A^{-1/2} b(u, v)` when `u ∈ ℓ¹`. -/
lemma invSqrtAdvBilin_summable_of_l1_left {u : Velocity} (hu : Summable (fun l => ‖u.val l‖))
    (v : Velocity) :
    Summable (fun k : Mode =>
      ‖if k = 0 then (0 : FourierVector) else ((Real.sqrt (eigenvalue k))⁻¹ : ℂ) • advBilinCoeff u v k‖ ^ 2) ∧
    (∑' k : Mode,
      ‖if k = 0 then (0 : FourierVector) else ((Real.sqrt (eigenvalue k))⁻¹ : ℂ) • advBilinCoeff u v k‖ ^ 2)
      ≤ (l1Norm u * ‖v‖) ^ 2 := by
  have hy := young_l1_l2 (fun l => norm_nonneg (u.val l)) (fun l => norm_nonneg (v.val l))
    hu (vel_summable_norm_sq v)
  have hpt : ∀ k : Mode,
      ‖if k = 0 then (0 : FourierVector) else ((Real.sqrt (eigenvalue k))⁻¹ : ℂ) • advBilinCoeff u v k‖ ^ 2 ≤
      (∑' l, ‖u.val l‖ * ‖v.val (k - l)‖) ^ 2 := by
    intro k
    by_cases hk : k = 0
    · subst hk; simp [sq_nonneg]
    · rw [if_neg hk, norm_smul, norm_inv, Complex.norm_real, Real.norm_eq_abs,
        abs_of_pos (Real.sqrt_pos.mpr (eigenvalue_pos hk))]
      have h1 : ‖advBilinCoeff u v k‖ ≤ Real.sqrt (eigenvalue k) * ∑' l, ‖u.val l‖ * ‖v.val (k - l)‖ := by
        unfold advBilinCoeff; rw [if_neg hk]
        exact le_trans (lerayProj_norm_le k _) (rawBilinCoeff_norm_le_conv u v k)
      have h2 : (Real.sqrt (eigenvalue k))⁻¹ * ‖advBilinCoeff u v k‖ ≤ ∑' l, ‖u.val l‖ * ‖v.val (k - l)‖ := by
        have hpos := Real.sqrt_pos.mpr (eigenvalue_pos hk)
        calc (Real.sqrt (eigenvalue k))⁻¹ * ‖advBilinCoeff u v k‖
            ≤ (Real.sqrt (eigenvalue k))⁻¹ * (Real.sqrt (eigenvalue k) * ∑' l, ‖u.val l‖ * ‖v.val (k - l)‖) :=
              mul_le_mul_of_nonneg_left h1 (le_of_lt (inv_pos.mpr hpos))
          _ = ∑' l, ‖u.val l‖ * ‖v.val (k - l)‖ := inv_mul_cancel_left₀ (ne_of_gt hpos) _
      exact pow_le_pow_left₀ (by positivity) h2 2
  have hsum : Summable (fun k : Mode =>
      ‖if k = 0 then (0 : FourierVector) else ((Real.sqrt (eigenvalue k))⁻¹ : ℂ) • advBilinCoeff u v k‖ ^ 2) :=
    Summable.of_nonneg_of_le (fun _ => sq_nonneg _) hpt hy.2.1
  refine ⟨hsum, ?_⟩
  calc ∑' k : Mode, ‖if k = 0 then (0 : FourierVector) else ((Real.sqrt (eigenvalue k))⁻¹ : ℂ) • advBilinCoeff u v k‖ ^ 2
      ≤ ∑' k, (∑' l, ‖u.val l‖ * ‖v.val (k - l)‖) ^ 2 := Summable.tsum_le_tsum hpt hsum hy.2.1
    _ ≤ (l1Norm u) ^ 2 * ‖v‖ ^ 2 := by rw [vel_norm_sq]; exact hy.2.2
    _ = (l1Norm u * ‖v‖) ^ 2 := by ring

/-- Summability and norm bound for `A^{-1/2} b(u, v)` when `v ∈ ℓ¹`. -/
lemma invSqrtAdvBilin_summable_of_l1_right (u : Velocity)
    {v : Velocity} (hv : Summable (fun l => ‖v.val l‖)) :
    Summable (fun k : Mode =>
      ‖if k = 0 then (0 : FourierVector) else ((Real.sqrt (eigenvalue k))⁻¹ : ℂ) • advBilinCoeff u v k‖ ^ 2) ∧
    (∑' k : Mode,
      ‖if k = 0 then (0 : FourierVector) else ((Real.sqrt (eigenvalue k))⁻¹ : ℂ) • advBilinCoeff u v k‖ ^ 2)
      ≤ (‖u‖ * l1Norm v) ^ 2 := by
  have hy := young_l1_l2 (fun l => norm_nonneg (v.val l)) (fun l => norm_nonneg (u.val l))
    hv (vel_summable_norm_sq u)
  have hcomm : ∀ k : Mode, ∑' l, ‖u.val l‖ * ‖v.val (k - l)‖ = ∑' l, ‖v.val l‖ * ‖u.val (k - l)‖ := by
    intro k
    calc ∑' l, ‖u.val l‖ * ‖v.val (k - l)‖
        = ∑' l, ‖u.val (k - l)‖ * ‖v.val (k - (k - l))‖ :=
          (Equiv.tsum_eq (Equiv.subLeft k) (fun l => ‖u.val l‖ * ‖v.val (k - l)‖)).symm
      _ = ∑' l, ‖v.val l‖ * ‖u.val (k - l)‖ := by
          congr 1; funext l; simp [mul_comm]
  have hpt : ∀ k : Mode,
      ‖if k = 0 then (0 : FourierVector) else ((Real.sqrt (eigenvalue k))⁻¹ : ℂ) • advBilinCoeff u v k‖ ^ 2 ≤
      (∑' l, ‖v.val l‖ * ‖u.val (k - l)‖) ^ 2 := by
    intro k
    rw [← hcomm k]
    by_cases hk : k = 0
    · subst hk; simp [sq_nonneg]
    · rw [if_neg hk, norm_smul, norm_inv, Complex.norm_real, Real.norm_eq_abs,
        abs_of_pos (Real.sqrt_pos.mpr (eigenvalue_pos hk))]
      have h1 : ‖advBilinCoeff u v k‖ ≤ Real.sqrt (eigenvalue k) * ∑' l, ‖u.val l‖ * ‖v.val (k - l)‖ := by
        unfold advBilinCoeff; rw [if_neg hk]
        exact le_trans (lerayProj_norm_le k _) (rawBilinCoeff_norm_le_conv u v k)
      have h2 : (Real.sqrt (eigenvalue k))⁻¹ * ‖advBilinCoeff u v k‖ ≤ ∑' l, ‖u.val l‖ * ‖v.val (k - l)‖ := by
        have hpos := Real.sqrt_pos.mpr (eigenvalue_pos hk)
        calc (Real.sqrt (eigenvalue k))⁻¹ * ‖advBilinCoeff u v k‖
            ≤ (Real.sqrt (eigenvalue k))⁻¹ * (Real.sqrt (eigenvalue k) * ∑' l, ‖u.val l‖ * ‖v.val (k - l)‖) :=
              mul_le_mul_of_nonneg_left h1 (le_of_lt (inv_pos.mpr hpos))
          _ = ∑' l, ‖u.val l‖ * ‖v.val (k - l)‖ := inv_mul_cancel_left₀ (ne_of_gt hpos) _
      exact pow_le_pow_left₀ (by positivity) h2 2
  have hsum : Summable (fun k : Mode =>
      ‖if k = 0 then (0 : FourierVector) else ((Real.sqrt (eigenvalue k))⁻¹ : ℂ) • advBilinCoeff u v k‖ ^ 2) :=
    Summable.of_nonneg_of_le (fun _ => sq_nonneg _) hpt hy.2.1
  refine ⟨hsum, ?_⟩
  calc ∑' k : Mode, ‖if k = 0 then (0 : FourierVector) else ((Real.sqrt (eigenvalue k))⁻¹ : ℂ) • advBilinCoeff u v k‖ ^ 2
      ≤ ∑' k, (∑' l, ‖v.val l‖ * ‖u.val (k - l)‖) ^ 2 := Summable.tsum_le_tsum hpt hsum hy.2.1
    _ ≤ (l1Norm v) ^ 2 * ‖u‖ ^ 2 := by rw [vel_norm_sq]; exact hy.2.2
    _ = (‖u‖ * l1Norm v) ^ 2 := by ring

/-- Bilinear `b(u, v) : Velocity` (given square-summability of `‖b(u,v)_k‖`). -/
def advBilin (u v : Velocity)
    (hsum : Summable (fun k : Mode => ‖advBilinCoeff u v k‖ ^ 2)) : Velocity :=
  mkVelocity (advBilinCoeff u v) hsum
    (by simp [advBilinCoeff])
    (advBilinCoeff_real u v)
    (fun k => by
      unfold advBilinCoeff
      by_cases hk : k = 0
      · rw [if_pos hk]; simp [modeDot]
      · rw [if_neg hk]; exact lerayProj_modeDot k _)

lemma advBilin_summable_of_l1_H1 {u v : Velocity}
    (hu : Summable (fun l => ‖u.val l‖)) (hv : HasSobolev 1 v) :
    Summable (fun k : Mode => ‖advBilinCoeff u v k‖ ^ 2) ∧
    (∑' k : Mode, ‖advBilinCoeff u v k‖ ^ 2) ≤ (l1Norm u * sobolevNorm 1 v) ^ 2 := by
  have hb_sq : Summable (fun m : Mode => (Real.sqrt (eigenvalue m) * ‖v.val m‖) ^ 2) := by
    have heq : (fun m : Mode => (Real.sqrt (eigenvalue m) * ‖v.val m‖) ^ 2) =
        fun m => eigenvalue m ^ (1 : ℝ) * ‖v.val m‖ ^ 2 := by
      ext m; rw [mul_pow, Real.sq_sqrt (eigenvalue_nonneg m), Real.rpow_one]
    rw [heq]; exact hv
  have hy := young_l1_l2 (fun l => norm_nonneg (u.val l))
    (fun m => mul_nonneg (Real.sqrt_nonneg (eigenvalue m)) (norm_nonneg (v.val m))) hu hb_sq
  have hpt : ∀ k : Mode,
      ‖advBilinCoeff u v k‖ ^ 2 ≤ (∑' l, ‖u.val l‖ * (Real.sqrt (eigenvalue (k - l)) * ‖v.val (k - l)‖)) ^ 2 :=
    fun k => pow_le_pow_left₀ (norm_nonneg _) (advBilinCoeff_norm_le_grad_conv u v k (hy.1 k)) 2
  have hsum : Summable (fun k : Mode => ‖advBilinCoeff u v k‖ ^ 2) :=
    Summable.of_nonneg_of_le (fun _ => sq_nonneg _) hpt hy.2.1
  refine ⟨hsum, ?_⟩
  have hsob : (∑' m : Mode, (Real.sqrt (eigenvalue m) * ‖v.val m‖) ^ 2) = sobolevSq 1 v := by
    unfold sobolevSq; congr 1; ext m
    rw [mul_pow, Real.sq_sqrt (eigenvalue_nonneg m), Real.rpow_one]
  calc ∑' k, ‖advBilinCoeff u v k‖ ^ 2
      ≤ ∑' k, (∑' l, ‖u.val l‖ * (Real.sqrt (eigenvalue (k - l)) * ‖v.val (k - l)‖)) ^ 2 :=
        Summable.tsum_le_tsum hpt hsum hy.2.1
    _ ≤ (l1Norm u) ^ 2 * sobolevSq 1 v := by rw [← hsob]; exact hy.2.2
    _ = (l1Norm u * sobolevNorm 1 v) ^ 2 := by rw [mul_pow, sobolevNorm_sq]

lemma advBilin_summable_of_L2_l1Grad (u : Velocity) {v : Velocity}
    (hv : Summable (fun m => Real.sqrt (eigenvalue m) * ‖v.val m‖)) :
    Summable (fun k : Mode => ‖advBilinCoeff u v k‖ ^ 2) ∧
    (∑' k : Mode, ‖advBilinCoeff u v k‖ ^ 2) ≤ (‖u‖ * l1GradNorm v) ^ 2 := by
  have hy := young_l1_l2
    (fun m => mul_nonneg (Real.sqrt_nonneg (eigenvalue m)) (norm_nonneg (v.val m)))
    (fun l => norm_nonneg (u.val l)) hv (vel_summable_norm_sq u)
  have hcomm : ∀ k : Mode,
      (fun l => ‖u.val l‖ * (Real.sqrt (eigenvalue (k - l)) * ‖v.val (k - l)‖)) =
      (fun m => (Real.sqrt (eigenvalue m) * ‖v.val m‖) * ‖u.val (k - m)‖) ∘ (Equiv.subLeft k) := by
    intro k; ext l; simp [Equiv.subLeft, mul_comm]
  have hpt : ∀ k : Mode,
      ‖advBilinCoeff u v k‖ ^ 2 ≤ (∑' m, (Real.sqrt (eigenvalue m) * ‖v.val m‖) * ‖u.val (k - m)‖) ^ 2 := by
    intro k
    have hs : Summable (fun l => ‖u.val l‖ * (Real.sqrt (eigenvalue (k - l)) * ‖v.val (k - l)‖)) := by
      rw [hcomm k]; exact (hy.1 k).comp_injective (Equiv.subLeft k).injective
    have heq : ∑' l, ‖u.val l‖ * (Real.sqrt (eigenvalue (k - l)) * ‖v.val (k - l)‖) =
        ∑' m, (Real.sqrt (eigenvalue m) * ‖v.val m‖) * ‖u.val (k - m)‖ := by
      rw [hcomm k]; exact Equiv.tsum_eq (Equiv.subLeft k) (fun m => (Real.sqrt (eigenvalue m) * ‖v.val m‖) * ‖u.val (k - m)‖)
    rw [← heq]
    exact pow_le_pow_left₀ (norm_nonneg _) (advBilinCoeff_norm_le_grad_conv u v k hs) 2
  have hsum : Summable (fun k : Mode => ‖advBilinCoeff u v k‖ ^ 2) :=
    Summable.of_nonneg_of_le (fun _ => sq_nonneg _) hpt hy.2.1
  refine ⟨hsum, ?_⟩
  calc ∑' k, ‖advBilinCoeff u v k‖ ^ 2
      ≤ ∑' k, (∑' m, (Real.sqrt (eigenvalue m) * ‖v.val m‖) * ‖u.val (k - m)‖) ^ 2 :=
        Summable.tsum_le_tsum hpt hsum hy.2.1
    _ ≤ (l1GradNorm v) ^ 2 * ‖u‖ ^ 2 := by rw [vel_norm_sq]; exact hy.2.2
    _ = (‖u‖ * l1GradNorm v) ^ 2 := by ring

/-- Helper for product summability avoiding `lp` unfolding. -/
lemma summable_mode_prod_mul {f g : Mode → ℝ}
    (hf : Summable f) (hg : Summable g) (hf0 : ∀ x, 0 ≤ f x) (hg0 : ∀ x, 0 ≤ g x) :
    Summable (fun p : Mode × Mode => f p.1 * g p.2) :=
  hf.mul_of_nonneg hg hf0 hg0

lemma summable_mode_prod_mul_add {f g : Mode → ℝ}
    (hf : Summable f) (hg : Summable g) (hf0 : ∀ x, 0 ≤ f x) (hg0 : ∀ x, 0 ≤ g x) :
    Summable (fun p : Mode × Mode => f p.1 * g (p.2 + p.1)) := by
  have hinj : Function.Injective (fun p : Mode × Mode => (p.1, p.2 + p.1)) := by
    intro ⟨l₁, m₁⟩ ⟨l₂, m₂⟩ h
    have h1 : l₁ = l₂ := (Prod.mk.inj h).1
    have h2 : m₁ + l₁ = m₂ + l₂ := (Prod.mk.inj h).2
    subst h1
    exact Prod.ext rfl (add_right_cancel h2)
  exact (summable_mode_prod_mul hf hg hf0 hg0).comp_injective hinj

lemma tsum_prod_eq_tsum_snd_fst {f : Mode × Mode → ℂ} (hf : Summable f) :
    ∑' p : Mode × Mode, f p = ∑' k : Mode, ∑' l : Mode, f (l, k) := by
  have hcomm : ∑' p : Mode × Mode, f p = ∑' p : Mode × Mode, f (p.2, p.1) :=
    (Equiv.tsum_eq (Equiv.prodComm Mode Mode) f).symm
  rw [hcomm]
  have hf' : Summable (fun p : Mode × Mode => f (p.2, p.1)) :=
    hf.comp_injective (Equiv.prodComm Mode Mode).injective
  exact hf'.tsum_prod' (fun k => hf'.comp_injective (fun l₁ l₂ h => (Prod.mk.inj h).2))

/-- Exact skew-symmetry of `advBilin`: `⟪b(u, v), w⟫_ℝ + ⟪v, b(u, w)⟫_ℝ = 0`. -/
theorem advBilin_skew {u v w : Velocity}
    (hu : Summable (fun l => ‖u.val l‖))
    (hv : HasSobolev 1 v) (hw : HasSobolev 1 w) :
    inner ℝ (advBilin u v (advBilin_summable_of_l1_H1 hu hv).1) w +
      inner ℝ v (advBilin u w (advBilin_summable_of_l1_H1 hu hw).1) = 0 := by
  have hsymm : inner ℝ (advBilin u v (advBilin_summable_of_l1_H1 hu hv).1) w =
      (inner ℂ w.val (advBilin u v (advBilin_summable_of_l1_H1 hu hv).1).val).re := by
    rw [real_inner_comm]; rfl
  rw [hsymm, vel_inner_eq_re, lp.inner_eq_tsum, lp.inner_eq_tsum]
  let S : Velocity → Velocity → Mode × Mode → ℂ := fun a b p =>
    Complex.I * modeDot p.2 (u.val p.1) * inner ℂ (b.val (p.2 + p.1)) (a.val p.2)
  have hS_sum : ∀ (a b : Velocity), HasSobolev 1 a → Summable (S a b) := by
    intro a b ha
    have ha_norm : Summable (fun m : Mode => (Real.sqrt (eigenvalue m) * ‖a.val m‖) ^ 2) := by
      have heq : (fun m : Mode => (Real.sqrt (eigenvalue m) * ‖a.val m‖) ^ 2) =
          fun m => eigenvalue m ^ (1 : ℝ) * ‖a.val m‖ ^ 2 := by
        ext m; rw [mul_pow, Real.sq_sqrt (eigenvalue_nonneg m), Real.rpow_one]
      rw [heq]; exact ha
    have h1 : Summable (fun p : Mode × Mode => ‖u.val p.1‖ * (Real.sqrt (eigenvalue p.2) * ‖a.val p.2‖) ^ 2) :=
      summable_mode_prod_mul hu ha_norm (fun _ => norm_nonneg _) (fun _ => sq_nonneg _)
    have h2 : Summable (fun p : Mode × Mode => ‖u.val p.1‖ * ‖b.val (p.2 + p.1)‖ ^ 2) :=
      summable_mode_prod_mul_add (f := fun l => ‖u.val l‖) (g := fun m => ‖b.val m‖ ^ 2)
        hu (vel_summable_norm_sq b) (fun _ => norm_nonneg _) (fun _ => sq_nonneg _)
    have hprod_sum : Summable (fun p : Mode × Mode =>
        (‖u.val p.1‖ * (Real.sqrt (eigenvalue p.2) * ‖a.val p.2‖) ^ 2 + ‖u.val p.1‖ * ‖b.val (p.2 + p.1)‖ ^ 2) / 2) :=
      (h1.add h2).div_const 2
    refine Summable.of_norm_bounded hprod_sum fun p => ?_
    dsimp [S]
    rw [norm_mul, norm_mul, Complex.norm_I, one_mul]
    have h1' := modeDot_le p.2 (u.val p.1)
    have h2' := norm_inner_le_norm (𝕜 := ℂ) (b.val (p.2 + p.1)) (a.val p.2)
    have hamgm : (Real.sqrt (eigenvalue p.2) * ‖a.val p.2‖) * ‖b.val (p.2 + p.1)‖ ≤
        ((Real.sqrt (eigenvalue p.2) * ‖a.val p.2‖) ^ 2 + ‖b.val (p.2 + p.1)‖ ^ 2) / 2 := by
      nlinarith [sq_nonneg (Real.sqrt (eigenvalue p.2) * ‖a.val p.2‖ - ‖b.val (p.2 + p.1)‖)]
    calc ‖modeDot p.2 (u.val p.1)‖ * ‖inner ℂ (b.val (p.2 + p.1)) (a.val p.2)‖
        ≤ (Real.sqrt (eigenvalue p.2) * ‖u.val p.1‖) * (‖b.val (p.2 + p.1)‖ * ‖a.val p.2‖) :=
          mul_le_mul h1' h2' (norm_nonneg _) (by positivity)
      _ = ‖u.val p.1‖ * ((Real.sqrt (eigenvalue p.2) * ‖a.val p.2‖) * ‖b.val (p.2 + p.1)‖) := by ring
      _ ≤ ‖u.val p.1‖ * (((Real.sqrt (eigenvalue p.2) * ‖a.val p.2‖) ^ 2 + ‖b.val (p.2 + p.1)‖ ^ 2) / 2) :=
          mul_le_mul_of_nonneg_left hamgm (norm_nonneg _)
      _ = (‖u.val p.1‖ * (Real.sqrt (eigenvalue p.2) * ‖a.val p.2‖) ^ 2 + ‖u.val p.1‖ * ‖b.val (p.2 + p.1)‖ ^ 2) / 2 := by ring
  -- Show ∑_k inner ℂ (b_k) (b(u, a)_k) = ∑_{l, m} S a b (l, m)
  have htsum_eq : ∀ (a b : Velocity) (ha : HasSobolev 1 a),
      (∑' k : Mode, inner ℂ (b.val k) ((advBilin u a (advBilin_summable_of_l1_H1 hu ha).1).val k)) =
        ∑' p : Mode × Mode, S a b p := by
    intro a b ha
    have hS := hS_sum a b ha
    let e : Mode × Mode ≃ Mode × Mode :=
      { toFun := fun p => (p.1, p.2 - p.1)
        invFun := fun p => (p.1, p.2 + p.1)
        left_inv := fun ⟨l, k⟩ => Prod.ext rfl (sub_add_cancel k l)
        right_inv := fun ⟨l, m⟩ => Prod.ext rfl (add_sub_cancel_right m l) }
    have hreidx : ∑' p : Mode × Mode, S a b p = ∑' p : Mode × Mode, S a b (e p) :=
      (Equiv.tsum_eq e (S a b)).symm
    have hSe : Summable (fun p : Mode × Mode => S a b (e p)) := hS.comp_injective e.injective
    rw [hreidx, tsum_prod_eq_tsum_snd_fst hSe]
    congr 1; funext k
    by_cases hk : k = 0
    · subst hk
      have hb0 : b.val 0 = 0 := b.prop.1
      have hterm0 : ∀ l : Mode, S a b (e (l, 0)) = 0 := by
        intro l; dsimp [S, e]; rw [sub_add_cancel, hb0, inner_zero_left, mul_zero]
      simp_rw [hterm0, tsum_zero]
      change inner ℂ (b.val 0) (advBilinCoeff u a 0) = 0
      rw [hb0, inner_zero_left]
    · have hleray : inner ℂ (b.val k) (advBilinCoeff u a k) = inner ℂ (b.val k) (rawBilinCoeff u a k) := by
        unfold advBilinCoeff; rw [if_neg hk]
        have h1 := lerayProj_inner_eq (k := k) (z := rawBilinCoeff u a k) (w := b.val k) hk (b.prop.2.2 k)
        have := congrArg (starRingEnd ℂ) h1
        simpa [inner_conj_symm] using this
      change inner ℂ (b.val k) (advBilinCoeff u a k) = _
      rw [hleray]
      have hsum_vec : Summable (fun l : Mode => modeDot k (u.val l) • a.val (k - l)) := by
        have hy := young_l1_l2 (fun l => norm_nonneg (u.val l))
          (fun m => mul_nonneg (Real.sqrt_nonneg (eigenvalue m)) (norm_nonneg (a.val m))) hu (by
            have heq : (fun m : Mode => (Real.sqrt (eigenvalue m) * ‖a.val m‖) ^ 2) =
                fun m => eigenvalue m ^ (1 : ℝ) * ‖a.val m‖ ^ 2 := by
              ext m; rw [mul_pow, Real.sq_sqrt (eigenvalue_nonneg m), Real.rpow_one]
            rw [heq]; exact ha)
        refine Summable.of_norm_bounded (hy.1 k) fun l => ?_
        rw [norm_smul, modeDot_sub_eq k l]
        calc ‖modeDot (k - l) (u.val l)‖ * ‖a.val (k - l)‖
            ≤ (Real.sqrt (eigenvalue (k - l)) * ‖u.val l‖) * ‖a.val (k - l)‖ :=
              mul_le_mul_of_nonneg_right (modeDot_le (k - l) (u.val l)) (norm_nonneg _)
          _ = ‖u.val l‖ * (Real.sqrt (eigenvalue (k - l)) * ‖a.val (k - l)‖) := by ring
      have hvec_eq : rawBilinCoeff u a k = Complex.I • ∑' l : Mode, modeDot k (u.val l) • a.val (k - l) := by
        apply PiLp.ext; intro r
        change Complex.I * ∑' l : Mode, modeDot k (u.val l) * a.val (k - l) r =
          Complex.I * (∑' l : Mode, modeDot k (u.val l) • a.val (k - l)) r
        congr 1
        exact (ContinuousLinearMap.map_tsum (PiLp.proj (𝕜 := ℂ) (p := 2) (fun _ : Fin 2 => ℂ) r) hsum_vec).symm
      rw [hvec_eq, inner_smul_right]
      have hclm := ContinuousLinearMap.map_tsum (innerSL ℂ (b.val k)) hsum_vec
      change Complex.I * (innerSL ℂ (b.val k) (∑' l, modeDot k (u.val l) • a.val (k - l))) = _
      rw [hclm, ← tsum_mul_left]
      congr 1; funext l
      change Complex.I * inner ℂ (b.val k) (modeDot k (u.val l) • a.val (k - l)) =
        Complex.I * modeDot (k - l) (u.val l) * inner ℂ (b.val (k - l + l)) (a.val (k - l))
      rw [inner_smul_right, modeDot_sub_eq k l, sub_add_cancel]
      ring
  rw [htsum_eq v w hv, htsum_eq w v hw]
  let swapE : Mode × Mode ≃ Mode × Mode :=
    { toFun := fun p => (-p.1, p.2 + p.1)
      invFun := fun p => (-p.1, p.2 + p.1)
      left_inv := fun ⟨l, m⟩ => Prod.ext (neg_neg l) (add_neg_cancel_right m l)
      right_inv := fun ⟨l, m⟩ => Prod.ext (neg_neg l) (add_neg_cancel_right m l) }
  have hS2 : ∑' p : Mode × Mode, S w v p = ∑' p : Mode × Mode, S w v (swapE p) :=
    (Equiv.tsum_eq swapE (S w v)).symm
  rw [hS2]
  have hpt_conj : ∀ p : Mode × Mode, S w v (swapE p) = -((starRingEnd ℂ) (S v w p)) := by
    intro ⟨l, m⟩
    dsimp [S, swapE]
    have hadd : m + l + -l = m := by abel
    rw [hadd]
    have hmd : modeDot (m + l) (u.val (-l)) = (starRingEnd ℂ) (modeDot m (u.val l)) := by
      have h1 : modeDot (m + l) (u.val (-l)) = modeDot m (u.val (-l)) := by
        have hdiv := u.prop.2.2 (-l)
        unfold modeDot at hdiv ⊢
        simp only [Prod.fst_add, Prod.snd_add, Int.cast_add, Prod.fst_neg, Prod.snd_neg, Int.cast_neg] at hdiv ⊢
        linear_combination -hdiv
      rw [h1]
      unfold modeDot
      rw [u.prop.2.1 l 0, u.prop.2.1 l 1]
      simp [Complex.star_def]
    rw [hmd, map_mul, map_mul, Complex.conj_I, inner_conj_symm]
    ring
  simp_rw [hpt_conj, tsum_neg, ← Complex.conj_tsum]
  simp

lemma advBilin_self_inner_zero {u v : Velocity}
    (hu : Summable (fun l => ‖u.val l‖)) (hv : HasSobolev 1 v) :
    inner ℝ (advBilin u v (advBilin_summable_of_l1_H1 hu hv).1) v = 0 := by
  have h := advBilin_skew hu hv hv
  rw [real_inner_comm v] at h
  rw [real_inner_comm]
  linarith

end PC002430
end Mod_FourierCore

/-! ===========================================================================
    Module: AbstractManifold
    =========================================================================== -/
section Mod_AbstractManifold
open scoped BigOperators ENNReal NNReal Topology
open MeasureTheory


namespace PC002430

/-! ### Section 1: Mode-wise Duhamel Formula for `IsTrajectory` with `preparedAdvection F` -/

lemma mode_duhamel_prepared
    {ν β : ℝ} {f : Velocity} {F : Velocity → Velocity} {L_F : ℝ≥0} {S : Flow}
    (hS : IsSolutionSemigroup ν β f (preparedAdvection F) S)
    (hLipF : LipschitzWith L_F F)
    (u : Velocity) (t : ℝ≥0) (k : Mode) (j : Fin 2) :
    let lam : ℝ := ν * eigenvalue k ^ β
    (Real.exp (lam * (t : ℝ)) : ℂ) * (S t u).val k j =
      u.val k j + ∫ s in (0 : ℝ)..(t : ℝ),
        (Real.exp (lam * s) : ℂ) *
          (f.val k j - (Real.sqrt (eigenvalue k) : ℂ) * (F (S s.toNNReal u)).val k j) := by
  intro lam
  have hcont_traj : Continuous (fun s : ℝ => S s.toNNReal u) :=
    (hS.solves u).1.comp continuous_real_toNNReal
  let rhs : ℝ → ℂ := fun s =>
    let v := S s.toNNReal u
    f.val k j - (lam : ℂ) * v.val k j - (Real.sqrt (eigenvalue k) : ℂ) * (F v).val k j
  have hcont_rhs : Continuous rhs := by
    have hv : Continuous (fun s : ℝ => (S s.toNNReal u).val k j) :=
      (continuous_vel_coord k j).comp hcont_traj
    have hFv : Continuous (fun s : ℝ => (F (S s.toNNReal u)).val k j) :=
      (continuous_vel_coord k j).comp (hLipF.continuous.comp hcont_traj)
    exact (continuous_const.sub (continuous_const.mul hv)).sub (continuous_const.mul hFv)
  let y : ℝ → ℂ := fun s => u.val k j + ∫ τ in (0 : ℝ)..s, rhs τ
  have hy_eq : ∀ s : ℝ, 0 ≤ s → y s = (S s.toNNReal u).val k j := by
    intro s hs
    have hsol := ((hS.solves u).2.2 s.toNNReal k j).2
    have hcoe : ((s.toNNReal : ℝ≥0) : ℝ) = s := Real.coe_toNNReal s hs
    rw [hcoe] at hsol
    exact hsol.symm
  have hy_deriv : ∀ s : ℝ, HasDerivAt y (rhs s) s := by
    intro s
    have hint : IntervalIntegrable rhs volume 0 s := hcont_rhs.intervalIntegrable 0 s
    have hsm : StronglyMeasurableAtFilter rhs (𝓝 s) volume :=
      hcont_rhs.stronglyMeasurable.stronglyMeasurableAtFilter
    have h1 := intervalIntegral.integral_hasDerivAt_right hint hsm hcont_rhs.continuousAt
    exact (hasDerivAt_const s (u.val k j)).add h1 |>.congr_deriv (by ring)
  let g : ℝ → ℂ := fun s =>
    (Real.exp (lam * s) : ℂ) *
      (f.val k j - (Real.sqrt (eigenvalue k) : ℂ) * (F (S s.toNNReal u)).val k j)
  have hcont_g : Continuous g := by
    have hexp : Continuous (fun s : ℝ => (Real.exp (lam * s) : ℂ)) :=
      Complex.continuous_ofReal.comp (Real.continuous_exp.comp (continuous_const.mul continuous_id))
    have hFv : Continuous (fun s : ℝ => (F (S s.toNNReal u)).val k j) :=
      (continuous_vel_coord k j).comp (hLipF.continuous.comp hcont_traj)
    exact hexp.mul (continuous_const.sub (continuous_const.mul hFv))
  let z : ℝ → ℂ := fun s => (Real.exp (lam * s) : ℂ) * y s
  have hz_deriv : ∀ s ∈ Set.uIcc (0 : ℝ) (t : ℝ), HasDerivAt z (g s) s := by
    intro s hs
    have hs0 : 0 ≤ s := by
      rw [Set.uIcc_of_le (NNReal.coe_nonneg t)] at hs
      exact hs.1
    have hexp_r : HasDerivAt (fun x : ℝ => Real.exp (lam * x)) (Real.exp (lam * s) * lam) s := by
      have hlin : HasDerivAt (fun x : ℝ => lam * x) lam s := by
        simpa using (hasDerivAt_id s).const_mul lam
      have := (Real.hasDerivAt_exp (lam * s)).comp s hlin
      exact this
    have hexp_c : HasDerivAt (fun x : ℝ => (Real.exp (lam * x) : ℂ))
        ((Real.exp (lam * s) * lam : ℝ) : ℂ) s :=
      hexp_r.ofReal_comp
    have hmul := hexp_c.mul (hy_deriv s)
    refine hmul.congr_deriv ?_
    dsimp [g, rhs]
    rw [hy_eq s hs0]
    push_cast
    ring
  have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt hz_deriv (hcont_g.intervalIntegrable 0 (t : ℝ))
  have hz_t : z (t : ℝ) = (Real.exp (lam * (t : ℝ)) : ℂ) * (S t u).val k j := by
    dsimp [z]
    rw [hy_eq (t : ℝ) (NNReal.coe_nonneg t), Real.toNNReal_coe]
  have hz_0 : z 0 = u.val k j := by
    dsimp [z, y]; simp
  rw [hz_t, hz_0] at hftc
  linear_combination -hftc

/-! ### Section 2: Complete Metric Space of `1/2`-Lipschitz Bounded Graphs -/

/-- Space of `1/2`-Lipschitz graphs `Φ : LowModes N → HighModes N` bounded by `R_Q`. -/
structure GraphMap (N : ℕ) (R_Q : ℝ) where
  toFun : LowModes N → HighModes N
  lip : LipschitzWith (1 / 2 : ℝ≥0) toFun
  bdd : ∀ p : LowModes N, ‖(toFun p).val‖ ≤ R_Q

instance (N : ℕ) (R_Q : ℝ) : CoeFun (GraphMap N R_Q) (fun _ => LowModes N → HighModes N) where
  coe := GraphMap.toFun

lemma GraphMap.ext {N : ℕ} {R_Q : ℝ} {Φ₁ Φ₂ : GraphMap N R_Q}
    (h : ∀ p, Φ₁ p = Φ₂ p) : Φ₁ = Φ₂ := by
  cases Φ₁; cases Φ₂; congr; funext p; exact h p

/-- Zero graph in `GraphMap N R_Q` (for `0 ≤ R_Q`). -/
def zeroGraphMap (N : ℕ) {R_Q : ℝ} (hRQ : 0 ≤ R_Q) : GraphMap N R_Q where
  toFun := fun _ => ⟨0, fun _ _ => rfl⟩
  lip := (LipschitzWith.const _).weaken (by positivity)
  bdd := fun _ => by simpa using hRQ

lemma graphMap_dist_bddAbove {N : ℕ} {R_Q : ℝ} (Φ₁ Φ₂ : GraphMap N R_Q) :
    BddAbove (Set.range (fun p : LowModes N => dist (Φ₁ p) (Φ₂ p))) := by
  refine ⟨2 * max R_Q 0, ?_⟩
  rintro _ ⟨p, rfl⟩
  dsimp only
  rw [Subtype.dist_eq, dist_eq_norm]
  calc ‖(Φ₁ p).val - (Φ₂ p).val‖
      ≤ ‖(Φ₁ p).val‖ + ‖(Φ₂ p).val‖ := norm_sub_le _ _
    _ ≤ R_Q + R_Q := add_le_add (Φ₁.bdd p) (Φ₂.bdd p)
    _ ≤ 2 * max R_Q 0 := by linarith [le_max_left R_Q 0]

/-- Sup metric on `GraphMap N R_Q`. -/
instance instMetricSpaceGraphMap (N : ℕ) (R_Q : ℝ) : MetricSpace (GraphMap N R_Q) where
  dist Φ₁ Φ₂ := ⨆ p : LowModes N, dist (Φ₁ p) (Φ₂ p)
  dist_self Φ := by simp
  dist_comm Φ₁ Φ₂ := by
    congr 1; funext p; exact dist_comm (Φ₁ p) (Φ₂ p)
  dist_triangle Φ₁ Φ₂ Φ₃ := by
    haveI : Nonempty (LowModes N) := ⟨⟨0, fun _ _ => rfl⟩⟩
    refine ciSup_le fun p => ?_
    calc dist (Φ₁ p) (Φ₃ p)
        ≤ dist (Φ₁ p) (Φ₂ p) + dist (Φ₂ p) (Φ₃ p) := dist_triangle _ _ _
      _ ≤ (⨆ q, dist (Φ₁ q) (Φ₂ q)) + (⨆ q, dist (Φ₂ q) (Φ₃ q)) :=
          add_le_add (le_ciSup (graphMap_dist_bddAbove Φ₁ Φ₂) p)
            (le_ciSup (graphMap_dist_bddAbove Φ₂ Φ₃) p)
  eq_of_dist_eq_zero := by
    intro Φ₁ Φ₂ h
    apply GraphMap.ext
    intro p
    have hle : dist (Φ₁ p) (Φ₂ p) ≤ 0 := by
      rw [← h]; exact le_ciSup (graphMap_dist_bddAbove Φ₁ Φ₂) p
    exact dist_le_zero.mp hle

lemma graphMap_dist_apply_le {N : ℕ} {R_Q : ℝ} (Φ₁ Φ₂ : GraphMap N R_Q) (p : LowModes N) :
    dist (Φ₁ p) (Φ₂ p) ≤ dist Φ₁ Φ₂ :=
  le_ciSup (graphMap_dist_bddAbove Φ₁ Φ₂) p

lemma graphMap_dist_le_iff {N : ℕ} {R_Q : ℝ} (Φ₁ Φ₂ : GraphMap N R_Q) {c : ℝ} (hc : 0 ≤ c) :
    dist Φ₁ Φ₂ ≤ c ↔ ∀ p : LowModes N, dist (Φ₁ p) (Φ₂ p) ≤ c := by
  haveI : Nonempty (LowModes N) := ⟨⟨0, fun _ _ => rfl⟩⟩
  constructor
  · intro h p; exact le_trans (graphMap_dist_apply_le Φ₁ Φ₂ p) h
  · intro h; exact ciSup_le h

instance instCompleteSpaceGraphMap (N : ℕ) (R_Q : ℝ) : CompleteSpace (GraphMap N R_Q) := by
  refine Metric.complete_of_cauchySeq_tendsto fun u hu => ?_
  have hpt_cauchy : ∀ p : LowModes N, CauchySeq (fun n => u n p) := by
    intro p
    rw [Metric.cauchySeq_iff] at hu ⊢
    intro ε hε
    rcases hu ε hε with ⟨M, hM⟩
    exact ⟨M, fun m hm n hn => lt_of_le_of_lt (graphMap_dist_apply_le (u m) (u n) p) (hM m hm n hn)⟩
  have hpt_lim : ∀ p : LowModes N, ∃ q : HighModes N, Filter.Tendsto (fun n => u n p) Filter.atTop (𝓝 q) :=
    fun p => cauchySeq_tendsto_of_complete (hpt_cauchy p)
  let Φlim_fun : LowModes N → HighModes N := fun p => Classical.choose (hpt_lim p)
  have hΦlim_tend : ∀ p : LowModes N, Filter.Tendsto (fun n => u n p) Filter.atTop (𝓝 (Φlim_fun p)) :=
    fun p => Classical.choose_spec (hpt_lim p)
  have hlip : LipschitzWith (1 / 2 : ℝ≥0) Φlim_fun := by
    refine LipschitzWith.of_dist_le_mul fun p₁ p₂ => ?_
    have h1 : Filter.Tendsto (fun n => dist (u n p₁) (u n p₂)) Filter.atTop
        (𝓝 (dist (Φlim_fun p₁) (Φlim_fun p₂))) :=
      (hΦlim_tend p₁).dist (hΦlim_tend p₂)
    refine le_of_tendsto h1 (Filter.Eventually.of_forall fun n => ?_)
    exact (u n).lip.dist_le_mul p₁ p₂
  have hbdd : ∀ p : LowModes N, ‖(Φlim_fun p).val‖ ≤ R_Q := by
    intro p
    have h1 : Filter.Tendsto (fun n => ‖(u n p).val‖) Filter.atTop (𝓝 ‖(Φlim_fun p).val‖) :=
      ((continuous_subtype_val.tendsto _).comp (hΦlim_tend p)).norm
    exact le_of_tendsto h1 (Filter.Eventually.of_forall fun n => (u n).bdd p)
  let Φlim : GraphMap N R_Q := ⟨Φlim_fun, hlip, hbdd⟩
  refine ⟨Φlim, ?_⟩
  rw [Metric.tendsto_atTop]
  intro ε hε
  rw [Metric.cauchySeq_iff] at hu
  rcases hu (ε / 2) (half_pos hε) with ⟨M, hM⟩
  refine ⟨M, fun n hn => ?_⟩
  have hle : dist (u n) Φlim ≤ ε / 2 := by
    rw [graphMap_dist_le_iff _ _ (le_of_lt (half_pos hε))]
    intro p
    have htend : Filter.Tendsto (fun m => dist (u n p) (u m p)) Filter.atTop (𝓝 (dist (u n p) (Φlim p))) :=
      tendsto_const_nhds.dist (hΦlim_tend p)
    refine le_of_tendsto htend ?_
    filter_upwards [Filter.eventually_ge_atTop M] with m hm
    exact le_of_lt (lt_of_le_of_lt (graphMap_dist_apply_le (u n) (u m) p) (hM n hn m hm))
  linarith

/-! ### Section 3: Inverting `g_t Φ p = lowProj N (S t (p + Φ p))` via `ContractingWith` -/

/-- Auxiliary contraction operator on `LowModes N` whose fixed points solve `lowProj N (S t (p + Φ p)) = pbar`. -/
def invertLowMap
    {ν β : ℝ} {N : ℕ} {R_Q : ℝ}
    {f : Velocity} {F : Velocity → Velocity} {L_F : ℝ≥0} {S : Flow}
    (hS : IsSolutionSemigroup ν β f (preparedAdvection F) S)
    (hLipF : LipschitzWith L_F F)
    (t : ℝ≥0) (Φ : GraphMap N R_Q) (pbar : LowModes N) (p : LowModes N) : LowModes N := by
  let coeff : Mode → FourierVector := fun k =>
    if eigenvalue k ≤ (N : ℝ) then
      let lam : ℝ := ν * eigenvalue k ^ β
      WithLp.toLp 2 (fun j : Fin 2 =>
        (Real.exp (lam * (t : ℝ)) : ℂ) * pbar.val.val k j -
        ∫ s in (0 : ℝ)..(t : ℝ),
          (Real.exp (lam * s) : ℂ) *
            (f.val k j - (Real.sqrt (eigenvalue k) : ℂ) *
              (F (S s.toNNReal (p.val + (Φ p).val))).val k j))
    else 0
  have hsupp : ∀ k, k ∉ lowModeFinset N → coeff k = 0 := by
    intro k hk
    rw [mem_lowModeFinset] at hk
    dsimp [coeff]; rw [if_neg hk]
  have hsum : Summable (fun k : Mode => ‖coeff k‖ ^ 2) :=
    summable_of_ne_finset_zero (s := lowModeFinset N) (fun k hk => by rw [hsupp k hk]; simp)
  have h0 : coeff 0 = 0 := by
    dsimp [coeff]
    split_ifs with hle
    · apply PiLp.ext; intro j
      change (Real.exp (ν * eigenvalue 0 ^ β * (t : ℝ)) : ℂ) * pbar.val.val 0 j -
        ∫ s in (0 : ℝ)..(t : ℝ), (Real.exp (ν * eigenvalue 0 ^ β * s) : ℂ) *
          (f.val 0 j - (Real.sqrt (eigenvalue 0) : ℂ) *
            (F (S s.toNNReal (p.val + (Φ p).val))).val 0 j) = 0
      have hp0 : pbar.val.val 0 = 0 := pbar.val.prop.1
      have hf0 : f.val 0 = 0 := f.prop.1
      have hF0 : ∀ s : ℝ, (F (S s.toNNReal (p.val + (Φ p).val))).val 0 = 0 :=
        fun s => (F _).prop.1
      simp [hp0, hf0, hF0]
    · rfl
  have hcont_traj : Continuous (fun s : ℝ => S s.toNNReal (p.val + (Φ p).val)) :=
    (hS.solves _).1.comp continuous_real_toNNReal
  have hReal : ∀ k : Mode, ∀ j : Fin 2, coeff (-k) j = star (coeff k j) := by
    intro k j
    dsimp [coeff]
    rw [eigenvalue_neg]
    by_cases hle : eigenvalue k ≤ (N : ℝ)
    · rw [if_pos hle, if_pos hle]
      set lam : ℝ := ν * eigenvalue k ^ β
      let integrand : Mode → ℝ → ℂ := fun m s =>
        (Real.exp (ν * eigenvalue m ^ β * s) : ℂ) *
          (f.val m j - (Real.sqrt (eigenvalue m) : ℂ) *
            (F (S s.toNNReal (p.val + (Φ p).val))).val m j)
      have hint_k : IntervalIntegrable (integrand k) volume 0 (t : ℝ) := by
        refine Continuous.intervalIntegrable ?_ 0 (t : ℝ)
        have hexp : Continuous (fun s : ℝ => (Real.exp (ν * eigenvalue k ^ β * s) : ℂ)) :=
          Complex.continuous_ofReal.comp (Real.continuous_exp.comp (continuous_const.mul continuous_id))
        have hFv : Continuous (fun s : ℝ => (F (S s.toNNReal (p.val + (Φ p).val))).val k j) :=
          (continuous_vel_coord k j).comp (hLipF.continuous.comp hcont_traj)
        exact hexp.mul (continuous_const.sub (continuous_const.mul hFv))
      have hconj_int : star (∫ s in (0 : ℝ)..(t : ℝ), integrand k s) =
          ∫ s in (0 : ℝ)..(t : ℝ), star (integrand k s) := by
        have hcomm := Complex.conjCLE.toContinuousLinearMap.intervalIntegral_comp_comm hint_k
        simpa [Complex.conjCLE_apply, Complex.star_def] using hcomm.symm
      change (Real.exp (ν * eigenvalue k ^ β * (t : ℝ)) : ℂ) * pbar.val.val (-k) j -
          ∫ s in (0 : ℝ)..(t : ℝ), (Real.exp (ν * eigenvalue k ^ β * s) : ℂ) *
            (f.val (-k) j - (Real.sqrt (eigenvalue k) : ℂ) *
              (F (S s.toNNReal (p.val + (Φ p).val))).val (-k) j) =
        star ((Real.exp (ν * eigenvalue k ^ β * (t : ℝ)) : ℂ) * pbar.val.val k j -
          ∫ s in (0 : ℝ)..(t : ℝ), integrand k s)
      rw [star_sub, hconj_int, star_mul', pbar.val.prop.2.1 k j]
      have hexp_star : star (Real.exp (ν * eigenvalue k ^ β * (t : ℝ)) : ℂ) =
          (Real.exp (ν * eigenvalue k ^ β * (t : ℝ)) : ℂ) := by
        rw [Complex.star_def, Complex.conj_ofReal]
      rw [hexp_star]
      congr 1
      refine intervalIntegral.integral_congr fun s _ => ?_
      dsimp [integrand]
      rw [f.prop.2.1 k j, (F _).prop.2.1 k j, Complex.star_def, map_mul, map_sub, map_mul,
        Complex.conj_ofReal, Complex.conj_ofReal]
    · rw [if_neg hle, if_neg hle]; simp
  have hDiv : ∀ k : Mode, modeDot k (coeff k) = 0 := by
    intro k
    dsimp [coeff]
    by_cases hle : eigenvalue k ≤ (N : ℝ)
    · rw [if_pos hle]
      set lam : ℝ := ν * eigenvalue k ^ β
      let g : Fin 2 → ℝ → ℂ := fun j s =>
        (Real.exp (lam * s) : ℂ) *
          (f.val k j - (Real.sqrt (eigenvalue k) : ℂ) *
            (F (S s.toNNReal (p.val + (Φ p).val))).val k j)
      have hint : ∀ j : Fin 2, IntervalIntegrable (g j) volume 0 (t : ℝ) := by
        intro j
        refine Continuous.intervalIntegrable ?_ 0 (t : ℝ)
        have hexp : Continuous (fun s : ℝ => (Real.exp (lam * s) : ℂ)) :=
          Complex.continuous_ofReal.comp (Real.continuous_exp.comp (continuous_const.mul continuous_id))
        have hFv : Continuous (fun s : ℝ => (F (S s.toNNReal (p.val + (Φ p).val))).val k j) :=
          (continuous_vel_coord k j).comp (hLipF.continuous.comp hcont_traj)
        exact hexp.mul (continuous_const.sub (continuous_const.mul hFv))
      unfold modeDot
      change (k.1 : ℂ) * ((Real.exp (lam * (t : ℝ)) : ℂ) * pbar.val.val k 0 - ∫ s in (0 : ℝ)..(t : ℝ), g 0 s) +
        (k.2 : ℂ) * ((Real.exp (lam * (t : ℝ)) : ℂ) * pbar.val.val k 1 - ∫ s in (0 : ℝ)..(t : ℝ), g 1 s) = 0
      have hpbar_div : (k.1 : ℂ) * pbar.val.val k 0 + (k.2 : ℂ) * pbar.val.val k 1 = 0 := pbar.val.prop.2.2 k
      have hint_zero : (k.1 : ℂ) * (∫ s in (0 : ℝ)..(t : ℝ), g 0 s) +
          (k.2 : ℂ) * (∫ s in (0 : ℝ)..(t : ℝ), g 1 s) = 0 := by
        rw [← intervalIntegral.integral_const_mul, ← intervalIntegral.integral_const_mul,
          ← intervalIntegral.integral_add ((hint 0).const_mul _) ((hint 1).const_mul _)]
        have hpt : ∀ s : ℝ, (k.1 : ℂ) * g 0 s + (k.2 : ℂ) * g 1 s = 0 := by
          intro s; dsimp [g]
          have hf_div : (k.1 : ℂ) * f.val k 0 + (k.2 : ℂ) * f.val k 1 = 0 := f.prop.2.2 k
          have hF_div : (k.1 : ℂ) * (F (S s.toNNReal (p.val + (Φ p).val))).val k 0 +
              (k.2 : ℂ) * (F (S s.toNNReal (p.val + (Φ p).val))).val k 1 = 0 := (F _).prop.2.2 k
          linear_combination (Real.exp (lam * s) : ℂ) * hf_div -
            (Real.exp (lam * s) : ℂ) * (Real.sqrt (eigenvalue k) : ℂ) * hF_div
        simp_rw [hpt, intervalIntegral.integral_zero]
      linear_combination (Real.exp (lam * (t : ℝ)) : ℂ) * hpbar_div - hint_zero
    · rw [if_neg hle]; simp [modeDot]
  exact ⟨mkVelocity coeff hsum h0 hReal hDiv, fun k hk => by
    change coeff k = 0; dsimp [coeff]; rw [if_neg (not_le.mpr hk)]⟩

lemma invertLowMap_apply_le
    {ν β : ℝ} {N : ℕ} {R_Q : ℝ}
    {f : Velocity} {F : Velocity → Velocity} {L_F : ℝ≥0} {S : Flow}
    (hS : IsSolutionSemigroup ν β f (preparedAdvection F) S)
    (hLipF : LipschitzWith L_F F)
    (t : ℝ≥0) (Φ : GraphMap N R_Q) (pbar p : LowModes N)
    {k : Mode} (hk : eigenvalue k ≤ (N : ℝ)) (j : Fin 2) :
    (invertLowMap hS hLipF t Φ pbar p).val.val k j =
      (Real.exp (ν * eigenvalue k ^ β * (t : ℝ)) : ℂ) * pbar.val.val k j -
      ∫ s in (0 : ℝ)..(t : ℝ), (Real.exp (ν * eigenvalue k ^ β * s) : ℂ) *
        (f.val k j - (Real.sqrt (eigenvalue k) : ℂ) *
          (F (S s.toNNReal (p.val + (Φ p).val))).val k j) := by
  unfold invertLowMap
  change (if eigenvalue k ≤ (N : ℝ) then _ else (0 : FourierVector)) j = _
  rw [if_pos hk]

lemma invertLowMap_fixed_iff
    {ν β : ℝ} {N : ℕ} {R_Q : ℝ}
    {f : Velocity} {F : Velocity → Velocity} {L_F : ℝ≥0} {S : Flow}
    (hS : IsSolutionSemigroup ν β f (preparedAdvection F) S)
    (hLipF : LipschitzWith L_F F)
    (t : ℝ≥0) (Φ : GraphMap N R_Q) (pbar p : LowModes N) :
    invertLowMap hS hLipF t Φ pbar p = p ↔ lowProj N (S t (p.val + (Φ p).val)) = pbar := by
  constructor
  · intro hfix
    apply Subtype.ext; apply vel_ext; intro k j
    by_cases hle : eigenvalue k ≤ (N : ℝ)
    · have h1 := congrArg (fun q : LowModes N => q.val.val k j) hfix
      rw [invertLowMap_apply_le hS hLipF t Φ pbar p hle j] at h1
      have hduh := mode_duhamel_prepared hS hLipF (p.val + (Φ p).val) t k j
      have hq0 : (Φ p).val.val k = 0 := (Φ p).prop k hle
      have hu0 : (p.val + (Φ p).val).val k j = p.val.val k j := by
        change p.val.val k j + (Φ p).val.val k j = p.val.val k j
        rw [hq0]; simp
      rw [hu0] at hduh
      have heq : (Real.exp (ν * eigenvalue k ^ β * (t : ℝ)) : ℂ) * (S t (p.val + (Φ p).val)).val k j =
          (Real.exp (ν * eigenvalue k ^ β * (t : ℝ)) : ℂ) * pbar.val.val k j := by
        linear_combination hduh - h1
      have hne : (Real.exp (ν * eigenvalue k ^ β * (t : ℝ)) : ℂ) ≠ 0 :=
        Complex.ofReal_ne_zero.mpr (ne_of_gt (Real.exp_pos _))
      have hkj := mul_left_cancel₀ hne heq
      change (if eigenvalue k ≤ (N : ℝ) then (S t (p.val + (Φ p).val)).val k else 0) j = pbar.val.val k j
      rw [if_pos hle]
      exact hkj
    · have hgt : (N : ℝ) < eigenvalue k := lt_of_not_ge hle
      rw [(lowProj N _).prop k hgt, pbar.prop k hgt]
  · intro hproj
    apply Subtype.ext; apply vel_ext; intro k j
    by_cases hle : eigenvalue k ≤ (N : ℝ)
    · have hkj : (S t (p.val + (Φ p).val)).val k j = pbar.val.val k j := by
        have h := congrArg (fun q : LowModes N => q.val.val k j) hproj
        change (if eigenvalue k ≤ (N : ℝ) then (S t (p.val + (Φ p).val)).val k else 0) j = pbar.val.val k j at h
        rwa [if_pos hle] at h
      have hduh := mode_duhamel_prepared hS hLipF (p.val + (Φ p).val) t k j
      have hq0 : (Φ p).val.val k = 0 := (Φ p).prop k hle
      have hu0 : (p.val + (Φ p).val).val k j = p.val.val k j := by
        change p.val.val k j + (Φ p).val.val k j = p.val.val k j
        rw [hq0]; simp
      rw [hu0, hkj] at hduh
      rw [invertLowMap_apply_le hS hLipF t Φ pbar p hle j]
      linear_combination hduh
    · have hgt : (N : ℝ) < eigenvalue k := lt_of_not_ge hle
      rw [(invertLowMap hS hLipF t Φ pbar p).prop k hgt, p.prop k hgt]

/-- For small `t ≤ t₀`, `invertLowMap` is a `1/2`-contraction on `LowModes N`, so `g_t Φ` is bijective. -/
lemma exists_small_time_low_bijective
    {ν β : ℝ} (hν : 0 < ν) (hβ : 1 < β) {N : ℕ} {R_Q : ℝ}
    {f : Velocity} {F : Velocity → Velocity} {L_F : ℝ≥0} {S : Flow}
    (hS : IsSolutionSemigroup ν β f (preparedAdvection F) S)
    (hLipF : LipschitzWith L_F F)
    (hSLip : ∀ T : ℝ≥0, ∃ C : ℝ≥0, ∀ t ≤ T, LipschitzWith C (S t)) :
    ∃ t₀ : ℝ≥0, 0 < t₀ ∧
      ∀ (t : ℝ≥0), t ≤ t₀ → ∀ (Φ : GraphMap N R_Q),
        Function.Bijective (fun p : LowModes N => lowProj N (S t (p.val + (Φ p).val))) := by
  rcases hSLip 1 with ⟨C_S, hC_S⟩
  let M_card : ℝ := Real.sqrt (2 * ((lowModeFinset N).card : ℝ))
  let E_max : ℝ := Real.exp (ν * (N : ℝ) ^ β)
  let K_tot : ℝ := M_card * E_max * Real.sqrt (N : ℝ) * (L_F : ℝ) * (C_S : ℝ) * 2
  have hK_nn : 0 ≤ K_tot := by positivity
  let t₀_r : ℝ := min 1 (1 / (2 * (K_tot + 1)))
  have ht₀_pos : 0 < t₀_r := lt_min one_pos (by positivity)
  let t₀ : ℝ≥0 := ⟨t₀_r, le_of_lt ht₀_pos⟩
  refine ⟨t₀, ht₀_pos, fun t ht Φ => ?_⟩
  have ht_r : (t : ℝ) ≤ t₀_r := ht
  have ht_le1 : t ≤ 1 := by
    change (t : ℝ) ≤ 1
    exact le_trans ht_r (min_le_left _ _)
  have ht_K : (t : ℝ) * K_tot ≤ 1 / 2 := by
    have h1 : (t : ℝ) ≤ 1 / (2 * (K_tot + 1)) := le_trans ht_r (min_le_right _ _)
    have hpos : 0 < 2 * (K_tot + 1) := by positivity
    calc (t : ℝ) * K_tot ≤ (1 / (2 * (K_tot + 1))) * K_tot := mul_le_mul_of_nonneg_right h1 hK_nn
      _ ≤ (1 / (2 * (K_tot + 1))) * (K_tot + 1) := by gcongr; linarith
      _ = 1 / 2 := by field_simp
  -- For any pbar : LowModes N, invertLowMap is ContractingWith (1/2)
  have hcontract : ∀ pbar : LowModes N, ContractingWith (1 / 2 : ℝ≥0) (invertLowMap hS hLipF t Φ pbar) := by
    intro pbar
    refine ⟨by norm_num, LipschitzWith.of_dist_le_mul fun p₁ p₂ => ?_⟩
    rw [NNReal.coe_div, NNReal.coe_one, NNReal.coe_ofNat]
    simp only [Subtype.dist_eq, dist_eq_norm]
    have hdiff_u : ‖(p₁.val + (Φ p₁).val) - (p₂.val + (Φ p₂).val)‖ ≤ 2 * ‖p₁.val - p₂.val‖ := by
      calc ‖(p₁.val + (Φ p₁).val) - (p₂.val + (Φ p₂).val)‖
          = ‖(p₁.val - p₂.val) + ((Φ p₁).val - (Φ p₂).val)‖ := by congr 1; abel
        _ ≤ ‖p₁.val - p₂.val‖ + ‖(Φ p₁).val - (Φ p₂).val‖ := norm_add_le _ _
        _ ≤ ‖p₁.val - p₂.val‖ + (1 / 2 : ℝ) * ‖p₁.val - p₂.val‖ := by
            have h := Φ.lip.dist_le_mul p₁ p₂
            simp only [NNReal.coe_div, NNReal.coe_one, NNReal.coe_ofNat, Subtype.dist_eq, dist_eq_norm] at h
            exact add_le_add le_rfl h
        _ ≤ 2 * ‖p₁.val - p₂.val‖ := by linarith [norm_nonneg (p₁.val - p₂.val)]
    -- Mode-by-mode bound on lowModeFinset N
    have hcoord : ∀ k ∈ lowModeFinset N, ∀ j : Fin 2,
        ‖(invertLowMap hS hLipF t Φ pbar p₁).val.val k j - (invertLowMap hS hLipF t Φ pbar p₂).val.val k j‖ ≤
          (t : ℝ) * E_max * Real.sqrt (N : ℝ) * (L_F : ℝ) * (C_S : ℝ) * 2 * ‖p₁.val - p₂.val‖ := by
      intro k hk j
      have hle : eigenvalue k ≤ (N : ℝ) := mem_lowModeFinset.mp hk
      set lam : ℝ := ν * eigenvalue k ^ β
      let u₁ := p₁.val + (Φ p₁).val
      let u₂ := p₂.val + (Φ p₂).val
      let g₁ : ℝ → ℂ := fun s => (Real.exp (lam * s) : ℂ) *
        (f.val k j - (Real.sqrt (eigenvalue k) : ℂ) * (F (S s.toNNReal u₁)).val k j)
      let g₂ : ℝ → ℂ := fun s => (Real.exp (lam * s) : ℂ) *
        (f.val k j - (Real.sqrt (eigenvalue k) : ℂ) * (F (S s.toNNReal u₂)).val k j)
      have hcont_g : ∀ u : Velocity, Continuous (fun s : ℝ => (Real.exp (lam * s) : ℂ) *
          (f.val k j - (Real.sqrt (eigenvalue k) : ℂ) * (F (S s.toNNReal u)).val k j)) := by
        intro u
        have hexp : Continuous (fun s : ℝ => (Real.exp (lam * s) : ℂ)) :=
          Complex.continuous_ofReal.comp (Real.continuous_exp.comp (continuous_const.mul continuous_id))
        have hFv : Continuous (fun s : ℝ => (F (S s.toNNReal u)).val k j) :=
          (continuous_vel_coord k j).comp (hLipF.continuous.comp ((hS.solves u).1.comp continuous_real_toNNReal))
        exact hexp.mul (continuous_const.sub (continuous_const.mul hFv))
      have hsub_eq : (invertLowMap hS hLipF t Φ pbar p₁).val.val k j -
          (invertLowMap hS hLipF t Φ pbar p₂).val.val k j =
          ∫ s in (0 : ℝ)..(t : ℝ), (g₂ s - g₁ s) := by
        rw [invertLowMap_apply_le hS hLipF t Φ pbar p₁ hle j,
          invertLowMap_apply_le hS hLipF t Φ pbar p₂ hle j]
        have hsub1 : ((Real.exp (lam * (t : ℝ)) : ℂ) * pbar.val.val k j - ∫ s in (0 : ℝ)..(t : ℝ), g₁ s) -
            ((Real.exp (lam * (t : ℝ)) : ℂ) * pbar.val.val k j - ∫ s in (0 : ℝ)..(t : ℝ), g₂ s) =
            (∫ s in (0 : ℝ)..(t : ℝ), g₂ s) - (∫ s in (0 : ℝ)..(t : ℝ), g₁ s) := by ring
        change ((Real.exp (lam * (t : ℝ)) : ℂ) * pbar.val.val k j - ∫ s in (0 : ℝ)..(t : ℝ), g₁ s) -
          ((Real.exp (lam * (t : ℝ)) : ℂ) * pbar.val.val k j - ∫ s in (0 : ℝ)..(t : ℝ), g₂ s) = _
        rw [hsub1]
        exact (intervalIntegral.integral_sub ((hcont_g u₂).intervalIntegrable 0 (t : ℝ))
          ((hcont_g u₁).intervalIntegrable 0 (t : ℝ))).symm
      rw [hsub_eq]
      have hbound_pt : ∀ s ∈ Set.uIoc (0 : ℝ) (t : ℝ),
          ‖g₂ s - g₁ s‖ ≤ E_max * Real.sqrt (N : ℝ) * (L_F : ℝ) * (C_S : ℝ) * 2 * ‖p₁.val - p₂.val‖ := by
        intro s hs
        rw [Set.uIoc_of_le (NNReal.coe_nonneg t)] at hs
        have hs0 : 0 ≤ s := le_of_lt hs.1
        have hst : s ≤ (t : ℝ) := hs.2
        have hs1 : s.toNNReal ≤ 1 := by
          change (s.toNNReal : ℝ) ≤ 1
          rw [Real.coe_toNNReal s hs0]
          exact le_trans hst (by exact_mod_cast ht_le1)
        have hdiff_g : g₂ s - g₁ s = (Real.exp (lam * s) : ℂ) * (Real.sqrt (eigenvalue k) : ℂ) *
            ((F (S s.toNNReal u₁)).val k j - (F (S s.toNNReal u₂)).val k j) := by
          dsimp [g₁, g₂]; ring
        rw [hdiff_g, norm_mul, norm_mul, Complex.norm_real, Complex.norm_real,
          Real.norm_eq_abs, Real.norm_eq_abs, abs_of_pos (Real.exp_pos _),
          abs_of_nonneg (Real.sqrt_nonneg _)]
        have hexp_le : Real.exp (lam * s) ≤ E_max := by
          apply Real.exp_le_exp.mpr
          have hlam_le : lam ≤ ν * (N : ℝ) ^ β := by
            dsimp [lam]
            exact mul_le_mul_of_nonneg_left
              (Real.rpow_le_rpow (eigenvalue_nonneg k) hle (by linarith)) (le_of_lt hν)
          have hs_le1 : s ≤ 1 := le_trans hst (by exact_mod_cast ht_le1)
          have hlam_nn : 0 ≤ lam := mul_nonneg (le_of_lt hν) (Real.rpow_nonneg (eigenvalue_nonneg k) _)
          calc lam * s ≤ lam * 1 := mul_le_mul_of_nonneg_left hs_le1 hlam_nn
            _ = lam := mul_one _
            _ ≤ ν * (N : ℝ) ^ β := hlam_le
        have hsqrt_le : Real.sqrt (eigenvalue k) ≤ Real.sqrt (N : ℝ) := Real.sqrt_le_sqrt hle
        have hF_le : ‖(F (S s.toNNReal u₁)).val k j - (F (S s.toNNReal u₂)).val k j‖ ≤
            (L_F : ℝ) * (C_S : ℝ) * 2 * ‖p₁.val - p₂.val‖ := by
          have hLF : ‖F (S s.toNNReal u₁) - F (S s.toNNReal u₂)‖ ≤ (L_F : ℝ) * ‖S s.toNNReal u₁ - S s.toNNReal u₂‖ := by
            have h := hLipF.dist_le_mul (S s.toNNReal u₁) (S s.toNNReal u₂)
            rwa [dist_eq_norm, dist_eq_norm] at h
          have hCS : ‖S s.toNNReal u₁ - S s.toNNReal u₂‖ ≤ (C_S : ℝ) * ‖u₁ - u₂‖ := by
            have h := (hC_S s.toNNReal hs1).dist_le_mul u₁ u₂
            rwa [dist_eq_norm, dist_eq_norm] at h
          calc ‖(F (S s.toNNReal u₁) - F (S s.toNNReal u₂)).val k j‖
              ≤ ‖F (S s.toNNReal u₁) - F (S s.toNNReal u₂)‖ := vel_coord_norm_le _ k j
            _ ≤ (L_F : ℝ) * ‖S s.toNNReal u₁ - S s.toNNReal u₂‖ := hLF
            _ ≤ (L_F : ℝ) * ((C_S : ℝ) * ‖u₁ - u₂‖) :=
                mul_le_mul_of_nonneg_left hCS (NNReal.coe_nonneg L_F)
            _ ≤ (L_F : ℝ) * ((C_S : ℝ) * (2 * ‖p₁.val - p₂.val‖)) :=
                mul_le_mul_of_nonneg_left (mul_le_mul_of_nonneg_left hdiff_u (NNReal.coe_nonneg C_S))
                  (NNReal.coe_nonneg L_F)
            _ = (L_F : ℝ) * (C_S : ℝ) * 2 * ‖p₁.val - p₂.val‖ := by ring
        calc Real.exp (lam * s) * Real.sqrt (eigenvalue k) *
              ‖(F (S s.toNNReal u₁)).val k j - (F (S s.toNNReal u₂)).val k j‖
            ≤ (E_max * Real.sqrt (N : ℝ)) * ((L_F : ℝ) * (C_S : ℝ) * 2 * ‖p₁.val - p₂.val‖) :=
              mul_le_mul (mul_le_mul hexp_le hsqrt_le (Real.sqrt_nonneg _) (le_of_lt (Real.exp_pos _)))
                hF_le (norm_nonneg _) (by positivity)
          _ = E_max * Real.sqrt (N : ℝ) * (L_F : ℝ) * (C_S : ℝ) * 2 * ‖p₁.val - p₂.val‖ := by ring
      have hint_le := intervalIntegral.norm_integral_le_of_norm_le_const hbound_pt
      rw [sub_zero, abs_of_nonneg (NNReal.coe_nonneg t)] at hint_le
      linarith
    -- Sum squares over k ∈ lowModeFinset N
    set B : ℝ := (t : ℝ) * E_max * Real.sqrt (N : ℝ) * (L_F : ℝ) * (C_S : ℝ) * 2 * ‖p₁.val - p₂.val‖
    have hB_nn : 0 ≤ B := by positivity
    have hsq : ‖(invertLowMap hS hLipF t Φ pbar p₁).val - (invertLowMap hS hLipF t Φ pbar p₂).val‖ ^ 2 ≤
        ((t : ℝ) * K_tot * ‖p₁.val - p₂.val‖) ^ 2 := by
      rw [vel_norm_sq]
      have hsupp : ∀ k, k ∉ lowModeFinset N →
          ‖((invertLowMap hS hLipF t Φ pbar p₁).val - (invertLowMap hS hLipF t Φ pbar p₂).val).val k‖ ^ 2 = 0 := by
        intro k hk
        rw [mem_lowModeFinset] at hk
        have hgt : (N : ℝ) < eigenvalue k := lt_of_not_ge hk
        change ‖(invertLowMap hS hLipF t Φ pbar p₁).val.val k - (invertLowMap hS hLipF t Φ pbar p₂).val.val k‖ ^ 2 = 0
        rw [(invertLowMap hS hLipF t Φ pbar p₁).prop k hgt, (invertLowMap hS hLipF t Φ pbar p₂).prop k hgt]; simp
      rw [tsum_eq_sum hsupp]
      calc ∑ k ∈ lowModeFinset N,
            ‖((invertLowMap hS hLipF t Φ pbar p₁).val - (invertLowMap hS hLipF t Φ pbar p₂).val).val k‖ ^ 2
          ≤ ∑ _k ∈ lowModeFinset N, (2 * B ^ 2) := by
            apply Finset.sum_le_sum; intro k hk
            rw [fourierVec_norm_sq]
            have h0 := hcoord k hk 0
            have h1 := hcoord k hk 1
            have hsq0 : ‖((invertLowMap hS hLipF t Φ pbar p₁).val - (invertLowMap hS hLipF t Φ pbar p₂).val).val k 0‖ ^ 2 ≤ B ^ 2 :=
              pow_le_pow_left₀ (norm_nonneg _) h0 2
            have hsq1 : ‖((invertLowMap hS hLipF t Φ pbar p₁).val - (invertLowMap hS hLipF t Φ pbar p₂).val).val k 1‖ ^ 2 ≤ B ^ 2 :=
              pow_le_pow_left₀ (norm_nonneg _) h1 2
            linarith
        _ = ((lowModeFinset N).card : ℝ) * (2 * B ^ 2) := by rw [Finset.sum_const, nsmul_eq_mul]
        _ = ((t : ℝ) * K_tot * ‖p₁.val - p₂.val‖) ^ 2 := by
            have hmsq : M_card ^ 2 = 2 * ((lowModeFinset N).card : ℝ) := Real.sq_sqrt (by positivity)
            calc ((lowModeFinset N).card : ℝ) * (2 * B ^ 2)
                = (2 * ((lowModeFinset N).card : ℝ)) * B ^ 2 := by ring
              _ = M_card ^ 2 * B ^ 2 := by rw [hmsq]
              _ = (M_card * B) ^ 2 := by ring
              _ = ((t : ℝ) * K_tot * ‖p₁.val - p₂.val‖) ^ 2 := by
                  have hMB : M_card * B = (t : ℝ) * K_tot * ‖p₁.val - p₂.val‖ := by
                    dsimp only [K_tot, B]; ring
                  rw [hMB]
    have hle1 : ‖(invertLowMap hS hLipF t Φ pbar p₁).val - (invertLowMap hS hLipF t Φ pbar p₂).val‖ ≤
        (t : ℝ) * K_tot * ‖p₁.val - p₂.val‖ := by
      have hnn1 : 0 ≤ (t : ℝ) * K_tot * ‖p₁.val - p₂.val‖ := by positivity
      exact le_trans (le_abs_self _) (abs_le_of_sq_le_sq hsq hnn1)
    calc ‖(invertLowMap hS hLipF t Φ pbar p₁).val - (invertLowMap hS hLipF t Φ pbar p₂).val‖
        ≤ (t : ℝ) * K_tot * ‖p₁.val - p₂.val‖ := hle1
      _ ≤ (1 / 2 : ℝ) * ‖p₁.val - p₂.val‖ := mul_le_mul_of_nonneg_right ht_K (norm_nonneg _)
  -- Conclude bijectivity from unique fixed point of ContractingWith
  haveI : Nonempty (LowModes N) := ⟨⟨0, fun _ _ => rfl⟩⟩
  constructor
  · intro p₁ p₂ heq
    set pbar := lowProj N (S t (p₁.val + (Φ p₁).val))
    have hf1 : Function.IsFixedPt (invertLowMap hS hLipF t Φ pbar) p₁ :=
      (invertLowMap_fixed_iff hS hLipF t Φ pbar p₁).mpr rfl
    have hf2 : Function.IsFixedPt (invertLowMap hS hLipF t Φ pbar) p₂ :=
      (invertLowMap_fixed_iff hS hLipF t Φ pbar p₂).mpr heq.symm
    rw [(hcontract pbar).fixedPoint_unique hf1, (hcontract pbar).fixedPoint_unique hf2]
  · intro pbar
    refine ⟨(hcontract pbar).fixedPoint (invertLowMap hS hLipF t Φ pbar), ?_⟩
    exact (invertLowMap_fixed_iff hS hLipF t Φ pbar _).mp ((hcontract pbar).fixedPoint_isFixedPt)

/-! ### Section 4: Global Cone Condition ⟹ `HasInertialManifold` -/

lemma tendsto_graph_apply {N : ℕ} {R_Q : ℝ} (Φ : GraphMap N R_Q)
    {p : ℕ → LowModes N} {p_inf : LowModes N}
    (hp : Filter.Tendsto p Filter.atTop (𝓝 p_inf)) :
    Filter.Tendsto (fun k => (p k).val + (Φ (p k)).val) Filter.atTop (𝓝 (p_inf.val + (Φ p_inf).val)) := by
  have h1 : Filter.Tendsto (fun k => (p k).val) Filter.atTop (𝓝 p_inf.val) :=
    (continuous_subtype_val.tendsto p_inf).comp hp
  have h2 : Filter.Tendsto (fun k => (Φ (p k)).val) Filter.atTop (𝓝 (Φ p_inf).val) :=
    (continuous_subtype_val.tendsto (Φ p_inf)).comp ((Φ.lip.continuous.tendsto p_inf).comp hp)
  exact h1.add h2

set_option maxHeartbeats 800000 in
/-- Main abstract inertial manifold theorem from the global cone condition (`η ∈ {1/2, 1, 2}`). -/
theorem hasInertialManifold_of_cone_condition
    {ν β μ R_Q : ℝ} (hν : 0 < ν) (hβ : 1 < β) (hμ : 0 < μ) (hRQ : 0 < R_Q)
    {N : ℕ} (hN : 0 < N)
    {f : Velocity} {F : Velocity → Velocity} {L_F : ℝ≥0} {S : Flow}
    (hS : IsSolutionSemigroup ν β f (preparedAdvection F) S)
    (hLipF : LipschitzWith L_F F)
    (_hBddF : Bornology.IsBounded (Set.range F))
    (hSLip : ∀ T : ℝ≥0, ∃ C : ℝ≥0, ∀ t ≤ T, LipschitzWith C (S t))
    (hRQ_inv : ∀ (t : ℝ≥0) (u : Velocity), ‖(highProj N u).val‖ ≤ R_Q → ‖(highProj N (S t u)).val‖ ≤ R_Q)
    (hCone : ∀ η ∈ ({(1 / 2 : ℝ), 1, 2} : Set ℝ),
      ∀ (u₁ u₂ : Velocity) (s t : ℝ≥0), s ≤ t →
        Real.exp (2 * μ * (t : ℝ)) *
          (‖(highProj N (S t u₁ - S t u₂)).val‖ ^ 2 - η ^ 2 * ‖(lowProj N (S t u₁ - S t u₂)).val‖ ^ 2) ≤
        Real.exp (2 * μ * (s : ℝ)) *
          (‖(highProj N (S s u₁ - S s u₂)).val‖ ^ 2 - η ^ 2 * ‖(lowProj N (S s u₁ - S s u₂)).val‖ ^ 2)) :
    HasInertialManifold S := by
  -- Helper: cone invariance for η = 1/2
  have hCone_half : ∀ (u₁ u₂ : Velocity) (t : ℝ≥0),
      ‖(highProj N (u₁ - u₂)).val‖ ≤ (1 / 2 : ℝ) * ‖(lowProj N (u₁ - u₂)).val‖ →
      ‖(highProj N (S t u₁ - S t u₂)).val‖ ≤ (1 / 2 : ℝ) * ‖(lowProj N (S t u₁ - S t u₂)).val‖ := by
    intro u₁ u₂ t h0
    have hc := hCone (1 / 2) (by simp) u₁ u₂ 0 t bot_le
    rw [hS.zero_time, hS.zero_time] at hc
    simp only [NNReal.coe_zero, mul_zero, Real.exp_zero, one_mul] at hc
    have h0_sq : ‖(highProj N (u₁ - u₂)).val‖ ^ 2 - (1 / 2 : ℝ) ^ 2 * ‖(lowProj N (u₁ - u₂)).val‖ ^ 2 ≤ 0 := by
      have hsq := pow_le_pow_left₀ (norm_nonneg _) h0 2
      rw [mul_pow] at hsq; linarith
    have ht_le : Real.exp (2 * μ * (t : ℝ)) *
        (‖(highProj N (S t u₁ - S t u₂)).val‖ ^ 2 - (1 / 2 : ℝ) ^ 2 * ‖(lowProj N (S t u₁ - S t u₂)).val‖ ^ 2) ≤ 0 :=
      le_trans hc h0_sq
    have ht_sq : ‖(highProj N (S t u₁ - S t u₂)).val‖ ^ 2 ≤
        ((1 / 2 : ℝ) * ‖(lowProj N (S t u₁ - S t u₂)).val‖) ^ 2 := by
      have hpos : 0 < Real.exp (2 * μ * (t : ℝ)) := Real.exp_pos _
      have hnonpos : ‖(highProj N (S t u₁ - S t u₂)).val‖ ^ 2 -
          (1 / 2 : ℝ) ^ 2 * ‖(lowProj N (S t u₁ - S t u₂)).val‖ ^ 2 ≤ 0 :=
        nonpos_of_mul_nonpos_right ht_le hpos
      rw [mul_pow]; linarith
    nlinarith [norm_nonneg (highProj N (S t u₁ - S t u₂)).val,
      norm_nonneg (lowProj N (S t u₁ - S t u₂)).val]
  -- Helper: given bijectivity of g_t Φ, build graph transform 𝒢_t Φ ∈ GraphMap N R_Q
  let gMap (t : ℝ≥0) (Φ : GraphMap N R_Q) (p : LowModes N) : LowModes N :=
    lowProj N (S t (p.val + (Φ p).val))
  have hmk_graph : ∀ (t : ℝ≥0) (Φ : GraphMap N R_Q),
      Function.Bijective (gMap t Φ) →
      ∃ Ψ : GraphMap N R_Q, ∀ p : LowModes N,
        S t (p.val + (Φ p).val) = (gMap t Φ p).val + (Ψ (gMap t Φ p)).val := by
    intro t Φ hbij
    let e := Equiv.ofBijective (gMap t Φ) hbij
    let Ψfun : LowModes N → HighModes N := fun pbar =>
      highProj N (S t ((e.symm pbar).val + (Φ (e.symm pbar)).val))
    have hΨ_lip : LipschitzWith (1 / 2 : ℝ≥0) Ψfun := by
      refine LipschitzWith.of_dist_le_mul fun pbar₁ pbar₂ => ?_
      rw [NNReal.coe_div, NNReal.coe_one, NNReal.coe_ofNat]
      let p₁ := e.symm pbar₁
      let p₂ := e.symm pbar₂
      let u₁ := p₁.val + (Φ p₁).val
      let u₂ := p₂.val + (Φ p₂).val
      have hlow0 : (lowProj N (u₁ - u₂)).val = p₁.val - p₂.val := by
        have : u₁ - u₂ = (p₁.val - p₂.val) + ((Φ p₁).val - (Φ p₂).val) := by dsimp [u₁, u₂]; abel
        change lowProjCLM N (u₁ - u₂) = p₁.val - p₂.val
        rw [this, map_add, map_sub, map_sub]
        have h1 : lowProjCLM N p₁.val = p₁.val := congrArg Subtype.val (lowProj_of_low N p₁)
        have h2 : lowProjCLM N p₂.val = p₂.val := congrArg Subtype.val (lowProj_of_low N p₂)
        have h3 : lowProjCLM N (Φ p₁).val = 0 := lowProj_of_high N (Φ p₁)
        have h4 : lowProjCLM N (Φ p₂).val = 0 := lowProj_of_high N (Φ p₂)
        rw [h1, h2, h3, h4, sub_self, add_zero]
      have hhigh0 : (highProj N (u₁ - u₂)).val = (Φ p₁).val - (Φ p₂).val := by
        have : u₁ - u₂ = (p₁.val - p₂.val) + ((Φ p₁).val - (Φ p₂).val) := by dsimp [u₁, u₂]; abel
        change highProjCLM N (u₁ - u₂) = (Φ p₁).val - (Φ p₂).val
        rw [this, map_add, map_sub, map_sub]
        have h1 : highProjCLM N p₁.val = 0 := highProj_of_low N p₁
        have h2 : highProjCLM N p₂.val = 0 := highProj_of_low N p₂
        have h3 : highProjCLM N (Φ p₁).val = (Φ p₁).val := congrArg Subtype.val (highProj_of_high N (Φ p₁))
        have h4 : highProjCLM N (Φ p₂).val = (Φ p₂).val := congrArg Subtype.val (highProj_of_high N (Φ p₂))
        rw [h1, h2, h3, h4, sub_self, zero_add]
      have h0 : ‖(highProj N (u₁ - u₂)).val‖ ≤ (1 / 2 : ℝ) * ‖(lowProj N (u₁ - u₂)).val‖ := by
        rw [hhigh0, hlow0]
        have h := Φ.lip.dist_le_mul p₁ p₂
        simp only [NNReal.coe_div, NNReal.coe_one, NNReal.coe_ofNat, Subtype.dist_eq, dist_eq_norm] at h
        exact h
      have ht := hCone_half u₁ u₂ t h0
      have hlowt : (lowProj N (S t u₁ - S t u₂)).val = pbar₁.val - pbar₂.val := by
        change lowProjCLM N (S t u₁ - S t u₂) = pbar₁.val - pbar₂.val
        rw [map_sub]
        have h1 : lowProjCLM N (S t u₁) = pbar₁.val := congrArg Subtype.val (e.apply_symm_apply pbar₁)
        have h2 : lowProjCLM N (S t u₂) = pbar₂.val := congrArg Subtype.val (e.apply_symm_apply pbar₂)
        rw [h1, h2]
      have hhight : (highProj N (S t u₁ - S t u₂)).val = (Ψfun pbar₁).val - (Ψfun pbar₂).val := by
        change highProjCLM N (S t u₁ - S t u₂) = highProjCLM N (S t u₁) - highProjCLM N (S t u₂)
        exact map_sub _ _ _
      rw [hhight, hlowt] at ht
      simp only [Subtype.dist_eq, dist_eq_norm]
      exact ht
    have hΨ_bdd : ∀ pbar : LowModes N, ‖(Ψfun pbar).val‖ ≤ R_Q := by
      intro pbar
      apply hRQ_inv t
      rw [(lowProj_add_high N (e.symm pbar) (Φ (e.symm pbar))).2]
      exact Φ.bdd _
    refine ⟨⟨Ψfun, hΨ_lip, hΨ_bdd⟩, fun p => ?_⟩
    have heq : e.symm (gMap t Φ p) = p := e.symm_apply_apply p
    change S t (p.val + (Φ p).val) = (lowProj N (S t (p.val + (Φ p).val))).val +
      (highProj N (S t ((e.symm (gMap t Φ p)).val + (Φ (e.symm (gMap t Φ p))).val))).val
    rw [heq, lowProj_add_highProj]
  -- Step 1: Extend bijectivity of gMap t Φ from small t ≤ t₀ to ALL t : ℝ≥0!
  rcases exists_small_time_low_bijective hν hβ hS hLipF hSLip with ⟨t₀, ht₀_pos, hsmall_bij⟩
  have hall_bij : ∀ (t : ℝ≥0) (Φ : GraphMap N R_Q), Function.Bijective (gMap t Φ) := by
    -- Induction on m : ℕ for t ≤ m • t₀
    have hstep : ∀ (m : ℕ) (t : ℝ≥0), t ≤ m * t₀ → ∀ Φ : GraphMap N R_Q, Function.Bijective (gMap t Φ) := by
      intro m
      induction m with
      | zero =>
        intro t ht Φ
        have ht0 : t = 0 := by simpa using ht
        subst ht0
        have heq : gMap 0 Φ = id := by
          funext p; dsimp [gMap]; rw [hS.zero_time]; exact (lowProj_add_high N p (Φ p)).1
        rw [heq]; exact Function.bijective_id
      | succ m ih =>
        intro t ht Φ
        by_cases hle : t ≤ t₀
        · exact hsmall_bij t hle Φ
        · push Not at hle
          let t₁ : ℝ≥0 := t₀
          let t₂ : ℝ≥0 := t - t₀
          have hsum_t : t₂ + t₁ = t := tsub_add_cancel_of_le (le_of_lt hle)
          have ht₂_le : t₂ ≤ m * t₀ := by
            dsimp [t₂]
            have h1 : t ≤ (m : ℝ≥0) * t₀ + t₀ := by
              have : ((m + 1 : ℕ) : ℝ≥0) * t₀ = (m : ℝ≥0) * t₀ + t₀ := by push_cast; ring
              rwa [← this]
            exact tsub_le_iff_right.mpr h1
          have hbij1 : Function.Bijective (gMap t₁ Φ) := hsmall_bij t₁ le_rfl Φ
          rcases hmk_graph t₁ Φ hbij1 with ⟨Ψ₁, hΨ₁⟩
          have hbij2 : Function.Bijective (gMap t₂ Ψ₁) := ih t₂ ht₂_le Ψ₁
          have hcomp : gMap t Φ = gMap t₂ Ψ₁ ∘ gMap t₁ Φ := by
            funext p
            change lowProj N (S t (p.val + (Φ p).val)) =
              lowProj N (S t₂ ((gMap t₁ Φ p).val + (Ψ₁ (gMap t₁ Φ p)).val))
            rw [← hsum_t, hS.add_time, hΨ₁ p]
          rw [hcomp]
          exact hbij2.comp hbij1
    intro t Φ
    rcases exists_nat_gt ((t : ℝ) / (t₀ : ℝ)) with ⟨m, hm⟩
    refine hstep m t ?_ Φ
    change (t : ℝ) ≤ (m : ℝ) * (t₀ : ℝ)
    exact le_of_lt ((div_lt_iff₀ (show (0 : ℝ) < (t₀ : ℝ) from ht₀_pos)).mp hm)
  -- Step 2: Define global graph transform 𝒢 t : GraphMap N R_Q → GraphMap N R_Q
  let 𝒢 (t : ℝ≥0) (Φ : GraphMap N R_Q) : GraphMap N R_Q :=
    Classical.choose (hmk_graph t Φ (hall_bij t Φ))
  have h𝒢_spec : ∀ (t : ℝ≥0) (Φ : GraphMap N R_Q) (p : LowModes N),
      S t (p.val + (Φ p).val) = (gMap t Φ p).val + (𝒢 t Φ (gMap t Φ p)).val :=
    fun t Φ => Classical.choose_spec (hmk_graph t Φ (hall_bij t Φ))
  -- Semigroup law for 𝒢
  have h𝒢_add : ∀ (t₁ t₂ : ℝ≥0) (Φ : GraphMap N R_Q),
      𝒢 (t₁ + t₂) Φ = 𝒢 t₁ (𝒢 t₂ Φ) := by
    intro t₁ t₂ Φ
    apply GraphMap.ext
    intro pbar
    -- Since gMap (t₁ + t₂) Φ is surjective, pick p with gMap (t₁ + t₂) Φ p = pbar
    rcases (hall_bij (t₁ + t₂) Φ).2 pbar with ⟨p, hp⟩
    have h1 := h𝒢_spec (t₁ + t₂) Φ p
    have h2 : S (t₁ + t₂) (p.val + (Φ p).val) =
        (gMap t₁ (𝒢 t₂ Φ) (gMap t₂ Φ p)).val + (𝒢 t₁ (𝒢 t₂ Φ) (gMap t₁ (𝒢 t₂ Φ) (gMap t₂ Φ p))).val := by
      rw [hS.add_time, h𝒢_spec t₂ Φ p, h𝒢_spec t₁ (𝒢 t₂ Φ) (gMap t₂ Φ p)]
    have hlow_eq : gMap (t₁ + t₂) Φ p = gMap t₁ (𝒢 t₂ Φ) (gMap t₂ Φ p) := by
      have hL1 := (lowProj_add_high N (gMap (t₁ + t₂) Φ p) (𝒢 (t₁ + t₂) Φ (gMap (t₁ + t₂) Φ p))).1
      have hL2 := (lowProj_add_high N (gMap t₁ (𝒢 t₂ Φ) (gMap t₂ Φ p))
        (𝒢 t₁ (𝒢 t₂ Φ) (gMap t₁ (𝒢 t₂ Φ) (gMap t₂ Φ p)))).1
      rw [← h1] at hL1; rw [← h2] at hL2
      exact hL1.symm.trans hL2
    have hhigh_eq : 𝒢 (t₁ + t₂) Φ (gMap (t₁ + t₂) Φ p) =
        𝒢 t₁ (𝒢 t₂ Φ) (gMap t₁ (𝒢 t₂ Φ) (gMap t₂ Φ p)) := by
      have hH1 := (lowProj_add_high N (gMap (t₁ + t₂) Φ p) (𝒢 (t₁ + t₂) Φ (gMap (t₁ + t₂) Φ p))).2
      have hH2 := (lowProj_add_high N (gMap t₁ (𝒢 t₂ Φ) (gMap t₂ Φ p))
        (𝒢 t₁ (𝒢 t₂ Φ) (gMap t₁ (𝒢 t₂ Φ) (gMap t₂ Φ p)))).2
      rw [← h1] at hH1; rw [← h2] at hH2
      exact hH1.symm.trans hH2
    rw [← hlow_eq, hp] at hhigh_eq
    exact hhigh_eq
  -- Step 3: Strict contraction of 𝒢 T₁ for T₁ = 1 / μ (rate (2 / √3) * e⁻¹ < 1/2!)
  let T₁ : ℝ≥0 := ⟨1 / μ, by positivity⟩
  have h𝒢_contract : ContractingWith (1 / 2 : ℝ≥0) (𝒢 T₁) := by
    refine ⟨by norm_num, LipschitzWith.of_dist_le_mul fun Φ₁ Φ₂ => ?_⟩
    rw [NNReal.coe_div, NNReal.coe_one, NNReal.coe_ofNat]
    rw [graphMap_dist_le_iff _ _ (by positivity)]
    intro pbar
    rcases (hall_bij T₁ Φ₁).2 pbar with ⟨p₁, hp₁⟩
    rcases (hall_bij T₁ Φ₂).2 pbar with ⟨p₂, hp₂⟩
    let u₁ := p₁.val + (Φ₁ p₁).val
    let u₂ := p₂.val + (Φ₂ p₂).val
    have hlow_T : (lowProj N (S T₁ u₁ - S T₁ u₂)).val = 0 := by
      change lowProjCLM N (S T₁ u₁ - S T₁ u₂) = 0
      rw [map_sub]
      have h1 : lowProjCLM N (S T₁ u₁) = pbar.val := congrArg Subtype.val hp₁
      have h2 : lowProjCLM N (S T₁ u₂) = pbar.val := congrArg Subtype.val hp₂
      rw [h1, h2, sub_self]
    have hhigh_T : (highProj N (S T₁ u₁ - S T₁ u₂)).val = (𝒢 T₁ Φ₁ pbar).val - (𝒢 T₁ Φ₂ pbar).val := by
      change highProjCLM N (S T₁ u₁ - S T₁ u₂) = _
      rw [map_sub]
      have h1 : highProjCLM N (S T₁ u₁) = (𝒢 T₁ Φ₁ pbar).val := by
        have := congrArg Subtype.val (lowProj_add_high N (gMap T₁ Φ₁ p₁) (𝒢 T₁ Φ₁ (gMap T₁ Φ₁ p₁))).2
        rw [← h𝒢_spec T₁ Φ₁ p₁, hp₁] at this; exact this
      have h2 : highProjCLM N (S T₁ u₂) = (𝒢 T₁ Φ₂ pbar).val := by
        have := congrArg Subtype.val (lowProj_add_high N (gMap T₁ Φ₂ p₂) (𝒢 T₁ Φ₂ (gMap T₁ Φ₂ p₂))).2
        rw [← h𝒢_spec T₁ Φ₂ p₂, hp₂] at this; exact this
      rw [h1, h2]
    have hlow0 : (lowProj N (u₁ - u₂)).val = p₁.val - p₂.val := by
      have : u₁ - u₂ = (p₁.val - p₂.val) + ((Φ₁ p₁).val - (Φ₂ p₂).val) := by dsimp [u₁, u₂]; abel
      change lowProjCLM N (u₁ - u₂) = p₁.val - p₂.val
      rw [this, map_add, map_sub, map_sub]
      have h1 : lowProjCLM N p₁.val = p₁.val := congrArg Subtype.val (lowProj_of_low N p₁)
      have h2 : lowProjCLM N p₂.val = p₂.val := congrArg Subtype.val (lowProj_of_low N p₂)
      have h3 : lowProjCLM N (Φ₁ p₁).val = 0 := lowProj_of_high N (Φ₁ p₁)
      have h4 : lowProjCLM N (Φ₂ p₂).val = 0 := lowProj_of_high N (Φ₂ p₂)
      rw [h1, h2, h3, h4, sub_self, add_zero]
    have hhigh0 : (highProj N (u₁ - u₂)).val = (Φ₁ p₁).val - (Φ₂ p₂).val := by
      have : u₁ - u₂ = (p₁.val - p₂.val) + ((Φ₁ p₁).val - (Φ₂ p₂).val) := by dsimp [u₁, u₂]; abel
      change highProjCLM N (u₁ - u₂) = (Φ₁ p₁).val - (Φ₂ p₂).val
      rw [this, map_add, map_sub, map_sub]
      have h1 : highProjCLM N p₁.val = 0 := highProj_of_low N p₁
      have h2 : highProjCLM N p₂.val = 0 := highProj_of_low N p₂
      have h3 : highProjCLM N (Φ₁ p₁).val = (Φ₁ p₁).val := congrArg Subtype.val (highProj_of_high N (Φ₁ p₁))
      have h4 : highProjCLM N (Φ₂ p₂).val = (Φ₂ p₂).val := congrArg Subtype.val (highProj_of_high N (Φ₂ p₂))
      rw [h1, h2, h3, h4, sub_self, zero_add]
    have hc := hCone 1 (by simp) u₁ u₂ 0 T₁ bot_le
    rw [hS.zero_time, hS.zero_time, hlow_T, hhigh_T, hlow0, hhigh0] at hc
    rw [NNReal.coe_zero, mul_zero, Real.exp_zero, one_mul, one_pow, one_mul, one_mul,
      norm_zero, zero_pow (by norm_num), sub_zero] at hc
    set d := dist Φ₁ Φ₂
    set x := ‖p₁.val - p₂.val‖
    have hq0_le : ‖(Φ₁ p₁).val - (Φ₂ p₂).val‖ ≤ (1 / 2 : ℝ) * x + d := by
      calc ‖(Φ₁ p₁).val - (Φ₂ p₂).val‖
          = dist (Φ₁ p₁) (Φ₂ p₂) := by rw [Subtype.dist_eq, dist_eq_norm]
        _ ≤ dist (Φ₁ p₁) (Φ₁ p₂) + dist (Φ₁ p₂) (Φ₂ p₂) := dist_triangle _ _ _
        _ ≤ (1 / 2 : ℝ) * x + d := by
            have h1 := Φ₁.lip.dist_le_mul p₁ p₂
            rw [NNReal.coe_div, NNReal.coe_one, NNReal.coe_ofNat, Subtype.dist_eq (x := p₁), dist_eq_norm] at h1
            exact add_le_add h1 (graphMap_dist_apply_le Φ₁ Φ₂ p₂)
    have hdiff_sq : ‖(Φ₁ p₁).val - (Φ₂ p₂).val‖ ^ 2 - x ^ 2 ≤ (4 / 3 : ℝ) * d ^ 2 := by
      have hsq := pow_le_pow_left₀ (norm_nonneg _) hq0_le 2
      have hcomp : ((1 / 2 : ℝ) * x + d) ^ 2 - x ^ 2 =
          -(3 / 4 : ℝ) * (x - (2 / 3 : ℝ) * d) ^ 2 + (4 / 3 : ℝ) * d ^ 2 := by ring
      nlinarith [sq_nonneg (x - (2 / 3 : ℝ) * d)]
    have hexp2 : Real.exp (2 * μ * (T₁ : ℝ)) = Real.exp 2 := by
      congr 1; change 2 * μ * (1 / μ) = 2; have hμne : μ ≠ 0 := ne_of_gt hμ; field_simp
    rw [hexp2] at hc
    have he2_ge : (16 / 3 : ℝ) ≤ Real.exp 2 := by
      have h1 : (5 / 2 : ℝ) ≤ Real.exp 1 := by
        have h2 := Real.sum_le_exp_of_nonneg (by norm_num : (0 : ℝ) ≤ 1) 4
        simp [Finset.sum_range_succ, Nat.factorial] at h2
        linarith
      calc (16 / 3 : ℝ) ≤ (5 / 2 : ℝ) ^ 2 := by norm_num
        _ ≤ Real.exp 1 ^ 2 := pow_le_pow_left₀ (by norm_num) h1 2
        _ = Real.exp 2 := by rw [← Real.exp_nat_mul]; norm_num
    have hfinal_sq : dist (𝒢 T₁ Φ₁ pbar) (𝒢 T₁ Φ₂ pbar) ^ 2 ≤ ((1 / 2 : ℝ) * d) ^ 2 := by
      rw [Subtype.dist_eq, dist_eq_norm]
      have hsq_g : Real.exp 2 * ‖(𝒢 T₁ Φ₁ pbar).val - (𝒢 T₁ Φ₂ pbar).val‖ ^ 2 ≤ (4 / 3 : ℝ) * d ^ 2 :=
        le_trans hc hdiff_sq
      nlinarith [sq_nonneg ‖(𝒢 T₁ Φ₁ pbar).val - (𝒢 T₁ Φ₂ pbar).val‖]
    nlinarith [dist_nonneg (x := 𝒢 T₁ Φ₁ pbar) (y := 𝒢 T₁ Φ₂ pbar), dist_nonneg (x := Φ₁) (y := Φ₂)]
  -- Step 4: Unique fixed point Φ_* and invariance for ALL t : ℝ≥0
  haveI : Nonempty (GraphMap N R_Q) := ⟨zeroGraphMap N (le_of_lt hRQ)⟩
  let Φstar : GraphMap N R_Q := h𝒢_contract.fixedPoint (𝒢 T₁)
  have hΦstar_T₁ : 𝒢 T₁ Φstar = Φstar := h𝒢_contract.fixedPoint_isFixedPt
  have hΦstar_all : ∀ t : ℝ≥0, 𝒢 t Φstar = Φstar := by
    intro t
    have hfp : Function.IsFixedPt (𝒢 T₁) (𝒢 t Φstar) := by
      change 𝒢 T₁ (𝒢 t Φstar) = 𝒢 t Φstar
      rw [← h𝒢_add T₁ t Φstar, add_comm, h𝒢_add t T₁ Φstar, hΦstar_T₁]
    exact h𝒢_contract.fixedPoint_unique hfp
  have hinv : ∀ t : ℝ≥0, S t '' graph Φstar.toFun = graph Φstar.toFun := by
    intro t
    ext w
    simp only [Set.mem_image, graph, Set.mem_range]
    constructor
    · rintro ⟨_, ⟨p, rfl⟩, rfl⟩
      refine ⟨gMap t Φstar p, ?_⟩
      have hs := h𝒢_spec t Φstar p
      rw [hΦstar_all t] at hs
      exact hs.symm
    · rintro ⟨pbar, rfl⟩
      rcases (hall_bij t Φstar).2 pbar with ⟨p, hp⟩
      refine ⟨p.val + (Φstar p).val, ⟨p, rfl⟩, ?_⟩
      have hs := h𝒢_spec t Φstar p
      rw [hΦstar_all t, hp] at hs
      exact hs
  -- Step 5: Global exponential tracking (C = 2, α = μ) via V_2 + V_1 + Bolzano-Weierstrass
  refine ⟨N, Φstar.toFun, (1 / 2 : ℝ≥0), hN, Φstar.lip, hinv, 2, μ, by norm_num, hμ, ?_⟩
  intro u
  -- For each n : ℕ, choose p_n such that gMap n Φstar p_n = lowProj N (S n u)
  let p_seq : ℕ → LowModes N := fun n =>
    Classical.choose ((hall_bij (n : ℝ≥0) Φstar).2 (lowProj N (S (n : ℝ≥0) u)))
  have hp_seq_spec : ∀ n : ℕ, gMap (n : ℝ≥0) Φstar (p_seq n) = lowProj N (S (n : ℝ≥0) u) :=
    fun n => Classical.choose_spec ((hall_bij (n : ℝ≥0) Φstar).2 (lowProj N (S (n : ℝ≥0) u)))
  let v_seq : ℕ → Velocity := fun n => (p_seq n).val + (Φstar (p_seq n)).val
  -- For all n : ℕ and t ≤ n:
  -- (a) from V_2: 4 * ‖low(t)‖^2 ≤ ‖high(t)‖^2
  have hV2 : ∀ (n : ℕ) (t : ℝ≥0), t ≤ (n : ℝ≥0) →
      4 * ‖(lowProj N (S t u - S t (v_seq n))).val‖ ^ 2 ≤
        ‖(highProj N (S t u - S t (v_seq n))).val‖ ^ 2 := by
    intro n t htn
    have hc := hCone 2 (by simp) u (v_seq n) t (n : ℝ≥0) htn
    have hlow_n : (lowProj N (S (n : ℝ≥0) u - S (n : ℝ≥0) (v_seq n))).val = 0 := by
      change lowProjCLM N (S (n : ℝ≥0) u - S (n : ℝ≥0) (v_seq n)) = 0
      rw [map_sub]
      have h := congrArg Subtype.val (hp_seq_spec n)
      change lowProjCLM N (S (n : ℝ≥0) (v_seq n)) = lowProjCLM N (S (n : ℝ≥0) u) at h
      rw [h, sub_self]
    rw [hlow_n] at hc
    have hnn_lhs : 0 ≤ Real.exp (2 * μ * ((n : ℝ≥0) : ℝ)) *
        (‖(highProj N (S (n : ℝ≥0) u - S (n : ℝ≥0) (v_seq n))).val‖ ^ 2 - (2 : ℝ) ^ 2 * ‖(0 : Velocity)‖ ^ 2) := by
      rw [norm_zero, zero_pow (by norm_num), mul_zero, sub_zero]
      positivity
    have hnn_rhs : 0 ≤ Real.exp (2 * μ * (t : ℝ)) *
        (‖(highProj N (S t u - S t (v_seq n))).val‖ ^ 2 - (2 : ℝ) ^ 2 * ‖(lowProj N (S t u - S t (v_seq n))).val‖ ^ 2) :=
      le_trans hnn_lhs hc
    have hpos : 0 < Real.exp (2 * μ * (t : ℝ)) := Real.exp_pos _
    have hdiff : 0 ≤ ‖(highProj N (S t u - S t (v_seq n))).val‖ ^ 2 -
        (2 : ℝ) ^ 2 * ‖(lowProj N (S t u - S t (v_seq n))).val‖ ^ 2 :=
      nonneg_of_mul_nonneg_right hnn_rhs hpos
    linarith
  -- (b) from V_1 + V_2: ‖S t u - S t (v_seq n)‖ ≤ 2 * exp(-μ t) * ‖u - v_seq n‖ for t ≤ n
  have htrack_n : ∀ (n : ℕ) (t : ℝ≥0), t ≤ (n : ℝ≥0) →
      dist (S t u) (S t (v_seq n)) ≤ 2 * Real.exp (-μ * (t : ℝ)) * dist u (v_seq n) := by
    intro n t htn
    rw [dist_eq_norm, dist_eq_norm]
    have h2 := hV2 n t htn
    have hc1 := hCone 1 (by simp) u (v_seq n) 0 t bot_le
    rw [hS.zero_time, hS.zero_time] at hc1
    simp only [NNReal.coe_zero, mul_zero, Real.exp_zero, one_mul, one_pow] at hc1
    have hnorm0 : ‖(highProj N (u - v_seq n)).val‖ ^ 2 - ‖(lowProj N (u - v_seq n)).val‖ ^ 2 ≤ ‖u - v_seq n‖ ^ 2 := by
      have hp := lowProj_pythag N (u - v_seq n)
      nlinarith [sq_nonneg ‖(lowProj N (u - v_seq n)).val‖]
    have hhigh_t : (3 / 4 : ℝ) * ‖(highProj N (S t u - S t (v_seq n))).val‖ ^ 2 ≤
        ‖(highProj N (S t u - S t (v_seq n))).val‖ ^ 2 - ‖(lowProj N (S t u - S t (v_seq n))).val‖ ^ 2 := by
      linarith
    have hexp_pos : 0 < Real.exp (2 * μ * (t : ℝ)) := Real.exp_pos _
    have h1 : Real.exp (2 * μ * (t : ℝ)) * ((3 / 4 : ℝ) * ‖(highProj N (S t u - S t (v_seq n))).val‖ ^ 2) ≤
        ‖u - v_seq n‖ ^ 2 := by
      calc Real.exp (2 * μ * (t : ℝ)) * ((3 / 4 : ℝ) * ‖(highProj N (S t u - S t (v_seq n))).val‖ ^ 2)
          ≤ Real.exp (2 * μ * (t : ℝ)) *
              (‖(highProj N (S t u - S t (v_seq n))).val‖ ^ 2 - ‖(lowProj N (S t u - S t (v_seq n))).val‖ ^ 2) :=
            mul_le_mul_of_nonneg_left hhigh_t (le_of_lt hexp_pos)
        _ ≤ ‖(highProj N (u - v_seq n)).val‖ ^ 2 - ‖(lowProj N (u - v_seq n)).val‖ ^ 2 := hc1
        _ ≤ ‖u - v_seq n‖ ^ 2 := hnorm0
    have htot_sq : ‖S t u - S t (v_seq n)‖ ^ 2 ≤ (5 / 4 : ℝ) * ‖(highProj N (S t u - S t (v_seq n))).val‖ ^ 2 := by
      rw [lowProj_pythag N (S t u - S t (v_seq n))]
      linarith
    have hexp_inv : (Real.exp (-μ * (t : ℝ))) ^ 2 = (Real.exp (2 * μ * (t : ℝ)))⁻¹ := by
      rw [← Real.exp_nat_mul, ← Real.exp_neg]; congr 1; ring
    have hsq_final : ‖S t u - S t (v_seq n)‖ ^ 2 ≤ (2 * Real.exp (-μ * (t : ℝ)) * ‖u - v_seq n‖) ^ 2 := by
      have hmul : Real.exp (2 * μ * (t : ℝ)) * ‖S t u - S t (v_seq n)‖ ^ 2 ≤ 4 * ‖u - v_seq n‖ ^ 2 := by
        calc Real.exp (2 * μ * (t : ℝ)) * ‖S t u - S t (v_seq n)‖ ^ 2
            ≤ Real.exp (2 * μ * (t : ℝ)) * ((5 / 4 : ℝ) * ‖(highProj N (S t u - S t (v_seq n))).val‖ ^ 2) :=
              mul_le_mul_of_nonneg_left htot_sq (le_of_lt hexp_pos)
          _ = (5 / 3 : ℝ) * (Real.exp (2 * μ * (t : ℝ)) *
                ((3 / 4 : ℝ) * ‖(highProj N (S t u - S t (v_seq n))).val‖ ^ 2)) := by ring
          _ ≤ (5 / 3 : ℝ) * ‖u - v_seq n‖ ^ 2 := mul_le_mul_of_nonneg_left h1 (by norm_num)
          _ ≤ 4 * ‖u - v_seq n‖ ^ 2 := mul_le_mul_of_nonneg_right (by norm_num) (sq_nonneg _)
      have hdiv : ‖S t u - S t (v_seq n)‖ ^ 2 ≤ (Real.exp (2 * μ * (t : ℝ)))⁻¹ * (4 * ‖u - v_seq n‖ ^ 2) := by
        rw [inv_mul_eq_div, le_div_iff₀ hexp_pos]; linarith
      calc ‖S t u - S t (v_seq n)‖ ^ 2
          ≤ (Real.exp (2 * μ * (t : ℝ)))⁻¹ * (4 * ‖u - v_seq n‖ ^ 2) := hdiv
        _ = (Real.exp (-μ * (t : ℝ))) ^ 2 * (4 * ‖u - v_seq n‖ ^ 2) := by rw [← hexp_inv]
        _ = (2 * Real.exp (-μ * (t : ℝ)) * ‖u - v_seq n‖) ^ 2 := by ring
    have hrhs_nn : 0 ≤ 2 * Real.exp (-μ * (t : ℝ)) * ‖u - v_seq n‖ := by positivity
    exact le_trans (le_abs_self _) (abs_le_of_sq_le_sq hsq_final hrhs_nn)
  -- (c) Boundedness of p_seq in LowModes N from hV2 at t = 0
  have hp_bdd : ∀ n : ℕ, ‖(p_seq n).val‖ ≤ ‖(lowProj N u).val‖ + (‖(highProj N u).val‖ + R_Q) / 2 := by
    intro n
    have h0 := hV2 n 0 bot_le
    rw [hS.zero_time, hS.zero_time] at h0
    have hlow : (lowProj N (u - v_seq n)).val = (lowProj N u).val - (p_seq n).val := by
      change lowProjCLM N (u - ((p_seq n).val + (Φstar (p_seq n)).val)) = (lowProjCLM N u) - (p_seq n).val
      rw [map_sub, map_add]
      have h1 : lowProjCLM N (p_seq n).val = (p_seq n).val := congrArg Subtype.val (lowProj_of_low N (p_seq n))
      have h2 : lowProjCLM N (Φstar (p_seq n)).val = 0 := lowProj_of_high N (Φstar (p_seq n))
      rw [h1, h2, add_zero]
    have hhigh : (highProj N (u - v_seq n)).val = (highProj N u).val - (Φstar (p_seq n)).val := by
      change highProjCLM N (u - ((p_seq n).val + (Φstar (p_seq n)).val)) = (highProjCLM N u) - (Φstar (p_seq n)).val
      rw [map_sub, map_add]
      have h1 : highProjCLM N (p_seq n).val = 0 := highProj_of_low N (p_seq n)
      have h2 : highProjCLM N (Φstar (p_seq n)).val = (Φstar (p_seq n)).val :=
        congrArg Subtype.val (highProj_of_high N (Φstar (p_seq n)))
      rw [h1, h2, zero_add]
    rw [hlow, hhigh] at h0
    have hdiff : 2 * ‖(lowProj N u).val - (p_seq n).val‖ ≤ ‖(highProj N u).val - (Φstar (p_seq n)).val‖ := by
      have hsq : (2 * ‖(lowProj N u).val - (p_seq n).val‖) ^ 2 ≤ ‖(highProj N u).val - (Φstar (p_seq n)).val‖ ^ 2 := by
        linarith
      exact le_trans (le_abs_self _) (abs_le_of_sq_le_sq hsq (norm_nonneg _))
    have hhi_le : ‖(highProj N u).val - (Φstar (p_seq n)).val‖ ≤ ‖(highProj N u).val‖ + R_Q :=
      le_trans (norm_sub_le _ _) (add_le_add le_rfl (Φstar.bdd _))
    have htri : ‖(p_seq n).val‖ ≤ ‖(lowProj N u).val‖ + ‖(lowProj N u).val - (p_seq n).val‖ := by
      have hsub_eq : (p_seq n).val = (lowProj N u).val - ((lowProj N u).val - (p_seq n).val) := by abel
      calc ‖(p_seq n).val‖ = ‖(lowProj N u).val - ((lowProj N u).val - (p_seq n).val)‖ := congrArg norm hsub_eq
        _ ≤ ‖(lowProj N u).val‖ + ‖(lowProj N u).val - (p_seq n).val‖ := norm_sub_le _ _
    linarith
  -- (d) Extract convergent subsequence p_seq (φ k) → p_inf and pass to limit!
  rcases lowModes_bounded_seq_has_subseq p_seq hp_bdd with ⟨p_inf, φ, hmono, htend_p⟩
  let v_inf : Velocity := p_inf.val + (Φstar p_inf).val
  refine ⟨v_inf, ⟨p_inf, rfl⟩, fun t => ?_⟩
  have htend_v : Filter.Tendsto (fun k => v_seq (φ k)) Filter.atTop (𝓝 v_inf) :=
    tendsto_graph_apply Φstar htend_p
  have hS_cont_t : Continuous (fun v : Velocity => S t v) :=
    hS.continuous.comp (continuous_const.prodMk continuous_id)
  have htend_lhs : Filter.Tendsto (fun k => dist (S t u) (S t (v_seq (φ k)))) Filter.atTop
      (𝓝 (dist (S t u) (S t v_inf))) :=
    tendsto_const_nhds.dist ((hS_cont_t.tendsto v_inf).comp htend_v)
  have htend_rhs : Filter.Tendsto (fun k => 2 * Real.exp (-μ * (t : ℝ)) * dist u (v_seq (φ k))) Filter.atTop
      (𝓝 (2 * Real.exp (-μ * (t : ℝ)) * dist u v_inf)) :=
    tendsto_const_nhds.mul (tendsto_const_nhds.dist htend_v)
  refine le_of_tendsto_of_tendsto htend_lhs htend_rhs ?_
  rcases exists_nat_ge (t : ℝ) with ⟨K, hK⟩
  filter_upwards [Filter.eventually_ge_atTop K] with k hk
  have htn : t ≤ ((φ k : ℕ) : ℝ≥0) := by
    change (t : ℝ) ≤ ((φ k : ℕ) : ℝ)
    have hkle : K ≤ φ k := le_trans hk (hmono.id_le k)
    exact le_trans hK (Nat.cast_le.mpr hkle)
  exact htrack_n (φ k) t htn

end PC002430
end Mod_AbstractManifold

/-! ===========================================================================
    Module: HeatAndDuhamel
    =========================================================================== -/
section Mod_HeatAndDuhamel
open scoped BigOperators ENNReal NNReal
open MeasureTheory Filter Topology


namespace PC002430

/-! ### Section 1: Elementary Real, Beta-Integral, and Finite-Sum Minkowski Lemmas -/

lemma rpow_mul_exp_neg_le {p x : ℝ} (hp : 0 < p) (hx : 0 ≤ x) :
    x ^ p * Real.exp (-x) ≤ p ^ p := by
  rcases eq_or_lt_of_le hx with rfl | hxpos
  · rw [Real.zero_rpow (ne_of_gt hp), zero_mul]
    exact Real.rpow_nonneg (le_of_lt hp) p
  · have h1 : x / p ≤ Real.exp (x / p) := by
      have := Real.add_one_le_exp (x / p)
      linarith
    have h2 : (x / p) ^ p ≤ (Real.exp (x / p)) ^ p :=
      Real.rpow_le_rpow (div_nonneg hx (le_of_lt hp)) h1 (le_of_lt hp)
    rw [Real.div_rpow hx (le_of_lt hp), ← Real.exp_mul, div_mul_cancel₀ _ (ne_of_gt hp)] at h2
    have h3 : x ^ p ≤ p ^ p * Real.exp x := by
      have hppos : 0 < p ^ p := Real.rpow_pos_of_pos hp p
      rw [mul_comm]
      exact (div_le_iff₀ hppos).mp h2
    calc x ^ p * Real.exp (-x)
        ≤ (p ^ p * Real.exp x) * Real.exp (-x) :=
          mul_le_mul_of_nonneg_right h3 (le_of_lt (Real.exp_pos _))
      _ = p ^ p * (Real.exp x * Real.exp (-x)) := by ring
      _ = p ^ p := by rw [← Real.exp_add, add_neg_cancel, Real.exp_zero, mul_one]

lemma rpow_mul_exp_neg_le_nonneg {p x : ℝ} (hp : 0 ≤ p) (hx : 0 ≤ x) :
    x ^ p * Real.exp (-x) ≤ max 1 (p ^ p) := by
  rcases eq_or_lt_of_le hp with rfl | hppos
  · rw [Real.rpow_zero, one_mul]
    have hle : Real.exp (-x) ≤ 1 := Real.exp_le_one_iff.mpr (by linarith)
    exact le_trans hle (le_max_left _ _)
  · exact le_trans (rpow_mul_exp_neg_le hppos hx) (le_max_right _ _)

lemma intervalIntegrable_rpow_neg {a T : ℝ} (ha : a < 1) :
    IntervalIntegrable (fun s : ℝ => s ^ (-a)) volume 0 T :=
  intervalIntegral.intervalIntegrable_rpow' (by linarith)

lemma integral_rpow_neg_eq {a T : ℝ} (ha : a < 1) (_hT : 0 ≤ T) :
    ∫ s in (0 : ℝ)..T, s ^ (-a) = T ^ (1 - a) / (1 - a) := by
  have h1 : (-1 : ℝ) < -a := by linarith
  rw [integral_rpow (Or.inl h1)]
  have hpos : 0 < -a + 1 := by linarith
  rw [Real.zero_rpow (ne_of_gt hpos), sub_zero]
  have heq : -a + 1 = 1 - a := by ring
  rw [heq]

lemma intervalIntegrable_sub_rpow_neg {a t : ℝ} (ha : a < 1) :
    IntervalIntegrable (fun s : ℝ => (t - s) ^ (-a)) volume 0 t := by
  have h := (intervalIntegrable_rpow_neg (a := a) (T := t) ha).comp_sub_left t
  simpa using h.symm

lemma integral_sub_rpow_neg_eq {a t : ℝ} (ha : a < 1) (ht : 0 ≤ t) :
    ∫ s in (0 : ℝ)..t, (t - s) ^ (-a) = t ^ (1 - a) / (1 - a) := by
  rw [intervalIntegral.integral_comp_sub_left (fun x => x ^ (-a)) t]
  simp only [sub_self, sub_zero]
  exact integral_rpow_neg_eq ha ht

/-- Elementary split-at-`t/2` Beta convolution bound:
`∫_0^t (t - s)^{-a} s^{-b} ds ≤ 2^{a+b-1} (1/(1-a) + 1/(1-b)) t^{1-a-b}`. -/
lemma integral_beta_bound {a b t : ℝ} (ha0 : 0 ≤ a) (ha1 : a < 1)
    (hb0 : 0 ≤ b) (hb1 : b < 1) (ht : 0 < t) :
    IntervalIntegrable (fun s : ℝ => (t - s) ^ (-a) * s ^ (-b)) volume 0 t ∧
    ∫ s in (0 : ℝ)..t, (t - s) ^ (-a) * s ^ (-b) ≤
      2 ^ (a + b - 1) * (1 / (1 - a) + 1 / (1 - b)) * t ^ (1 - a - b) := by
  have ht2_pos : 0 < t / 2 := half_pos ht
  have hsub_t2 : t - t / 2 = t / 2 := by ring
  have hint1 : IntervalIntegrable (fun s : ℝ => (t - s) ^ (-a) * s ^ (-b)) volume 0 (t / 2) := by
    have hcont : ContinuousOn (fun s : ℝ => (t - s) ^ (-a)) (Set.uIcc 0 (t / 2)) := by
      intro s hs
      rw [Set.uIcc_of_le (le_of_lt ht2_pos)] at hs
      have hpos : 0 < t - s := by linarith [hs.2]
      exact ((continuousAt_const.sub continuousAt_id).rpow_const (Or.inl (ne_of_gt hpos))).continuousWithinAt
    exact (intervalIntegrable_rpow_neg (a := b) (T := t / 2) hb1).continuousOn_mul hcont
  have hint2 : IntervalIntegrable (fun s : ℝ => (t - s) ^ (-a) * s ^ (-b)) volume (t / 2) t := by
    have hcont : ContinuousOn (fun s : ℝ => s ^ (-b)) (Set.uIcc (t / 2) t) := by
      intro s hs
      rw [Set.uIcc_of_le (by linarith)] at hs
      have hpos : 0 < s := by linarith [hs.1]
      exact (continuousAt_id.rpow_const (Or.inl (ne_of_gt hpos))).continuousWithinAt
    have h1 : IntervalIntegrable (fun s : ℝ => (t - s) ^ (-a)) volume (t / 2) t :=
      (intervalIntegrable_sub_rpow_neg (a := a) (t := t) ha1).mono_set
        (by rw [Set.uIcc_of_le (by linarith), Set.uIcc_of_le (le_of_lt ht)]
            exact Set.Icc_subset_Icc (le_of_lt ht2_pos) le_rfl)
    exact h1.mul_continuousOn hcont
  have hint : IntervalIntegrable (fun s : ℝ => (t - s) ^ (-a) * s ^ (-b)) volume 0 t :=
    hint1.trans hint2
  refine ⟨hint, ?_⟩
  rw [← intervalIntegral.integral_add_adjacent_intervals hint1 hint2]
  have hI1 : ∫ s in (0 : ℝ)..(t / 2), (t - s) ^ (-a) * s ^ (-b) ≤
      (t / 2) ^ (-a) * ((t / 2) ^ (1 - b) / (1 - b)) := by
    have hdom : IntervalIntegrable (fun s : ℝ => (t / 2) ^ (-a) * s ^ (-b)) volume 0 (t / 2) :=
      (intervalIntegrable_rpow_neg hb1).const_mul _
    calc ∫ s in (0 : ℝ)..(t / 2), (t - s) ^ (-a) * s ^ (-b)
        ≤ ∫ s in (0 : ℝ)..(t / 2), (t / 2) ^ (-a) * s ^ (-b) := by
          apply intervalIntegral.integral_mono_on (le_of_lt ht2_pos) hint1 hdom
          intro s hs
          have hts : t / 2 ≤ t - s := by linarith [hs.2]
          have hrp : (t - s) ^ (-a) ≤ (t / 2) ^ (-a) :=
            Real.rpow_le_rpow_of_nonpos ht2_pos hts (by linarith)
          exact mul_le_mul_of_nonneg_right hrp (Real.rpow_nonneg hs.1 _)
      _ = (t / 2) ^ (-a) * ∫ s in (0 : ℝ)..(t / 2), s ^ (-b) :=
          intervalIntegral.integral_const_mul _ _
      _ = (t / 2) ^ (-a) * ((t / 2) ^ (1 - b) / (1 - b)) := by
          rw [integral_rpow_neg_eq hb1 (le_of_lt ht2_pos)]
  have hI2 : ∫ s in (t / 2)..t, (t - s) ^ (-a) * s ^ (-b) ≤
      (t / 2) ^ (-b) * ((t / 2) ^ (1 - a) / (1 - a)) := by
    have hsub_int : IntervalIntegrable (fun s : ℝ => (t - s) ^ (-a)) volume (t / 2) t :=
      (intervalIntegrable_sub_rpow_neg (a := a) (t := t) ha1).mono_set
        (by rw [Set.uIcc_of_le (by linarith), Set.uIcc_of_le (le_of_lt ht)]
            exact Set.Icc_subset_Icc (le_of_lt ht2_pos) le_rfl)
    have hdom : IntervalIntegrable (fun s : ℝ => (t - s) ^ (-a) * (t / 2) ^ (-b)) volume (t / 2) t :=
      hsub_int.mul_const _
    calc ∫ s in (t / 2)..t, (t - s) ^ (-a) * s ^ (-b)
        ≤ ∫ s in (t / 2)..t, (t - s) ^ (-a) * (t / 2) ^ (-b) := by
          apply intervalIntegral.integral_mono_on (by linarith) hint2 hdom
          intro s hs
          have hrp : s ^ (-b) ≤ (t / 2) ^ (-b) :=
            Real.rpow_le_rpow_of_nonpos ht2_pos hs.1 (by linarith)
          exact mul_le_mul_of_nonneg_left hrp (Real.rpow_nonneg (by linarith [hs.2]) _)
      _ = (∫ s in (t / 2)..t, (t - s) ^ (-a)) * (t / 2) ^ (-b) :=
          intervalIntegral.integral_mul_const _ _
      _ = (t / 2) ^ (-b) * ((t / 2) ^ (1 - a) / (1 - a)) := by
          rw [mul_comm, intervalIntegral.integral_comp_sub_left (fun x => x ^ (-a)) t,
            sub_self, hsub_t2, integral_rpow_neg_eq ha1 (le_of_lt ht2_pos)]
  have hpow : (t / 2) ^ (1 - a - b) = 2 ^ (a + b - 1) * t ^ (1 - a - b) := by
    rw [Real.div_rpow (le_of_lt ht) (by norm_num : (0 : ℝ) ≤ 2), div_eq_mul_inv,
      ← Real.rpow_neg (by norm_num : (0 : ℝ) ≤ 2), mul_comm]
    congr 2; ring
  have h1eq : (t / 2) ^ (-a) * ((t / 2) ^ (1 - b) / (1 - b)) =
      (1 / (1 - b)) * (t / 2) ^ (1 - a - b) := by
    have hm : (t / 2) ^ (-a) * (t / 2) ^ (1 - b) = (t / 2) ^ (1 - a - b) := by
      rw [← Real.rpow_add ht2_pos]; congr 1; ring
    calc (t / 2) ^ (-a) * ((t / 2) ^ (1 - b) / (1 - b))
        = (1 / (1 - b)) * ((t / 2) ^ (-a) * (t / 2) ^ (1 - b)) := by ring
      _ = (1 / (1 - b)) * (t / 2) ^ (1 - a - b) := by rw [hm]
  have h2eq : (t / 2) ^ (-b) * ((t / 2) ^ (1 - a) / (1 - a)) =
      (1 / (1 - a)) * (t / 2) ^ (1 - a - b) := by
    have hm : (t / 2) ^ (-b) * (t / 2) ^ (1 - a) = (t / 2) ^ (1 - a - b) := by
      rw [← Real.rpow_add ht2_pos]; congr 1; ring
    calc (t / 2) ^ (-b) * ((t / 2) ^ (1 - a) / (1 - a))
        = (1 / (1 - a)) * ((t / 2) ^ (-b) * (t / 2) ^ (1 - a)) := by ring
      _ = (1 / (1 - a)) * (t / 2) ^ (1 - a - b) := by rw [hm]
  rw [h1eq, hpow] at hI1
  rw [h2eq, hpow] at hI2
  linarith

/-- Universal finite-sum Minkowski integral inequality for 1D `ℂ`-valued `intervalIntegral`s.
Completely avoids Hilbert-space Bochner integrals. -/
lemma finset_l2_integral_le {F : Finset Mode} {T : ℝ} (hT : 0 ≤ T)
    (φ : Mode → Fin 2 → ℝ → ℂ) (B : ℝ → ℝ)
    (hφ_int : ∀ k ∈ F, ∀ j : Fin 2, IntervalIntegrable (φ k j) volume 0 T)
    (hB_int : IntervalIntegrable B volume 0 T)
    (hB_nn : ∀ s ∈ Set.Ioo (0 : ℝ) T, 0 ≤ B s)
    (hbound : ∀ s ∈ Set.Ioo (0 : ℝ) T,
      Real.sqrt (∑ k ∈ F, ∑ j : Fin 2, ‖φ k j s‖ ^ 2) ≤ B s) :
    Real.sqrt (∑ k ∈ F, ∑ j : Fin 2, ‖∫ s in (0 : ℝ)..T, φ k j s‖ ^ 2) ≤
      ∫ s in (0 : ℝ)..T, B s := by
  let v : Mode → Fin 2 → ℂ := fun k j => ∫ s in (0 : ℝ)..T, φ k j s
  set S : ℝ := Real.sqrt (∑ k ∈ F, ∑ j : Fin 2, ‖v k j‖ ^ 2)
  have hS_nn : 0 ≤ S := Real.sqrt_nonneg _
  have hsum_nn : 0 ≤ ∑ k ∈ F, ∑ j : Fin 2, ‖v k j‖ ^ 2 :=
    Finset.sum_nonneg fun k _ => Finset.sum_nonneg fun j _ => sq_nonneg _
  have hS_sq : S ^ 2 = ∑ k ∈ F, ∑ j : Fin 2, ‖v k j‖ ^ 2 := Real.sq_sqrt hsum_nn
  rcases eq_or_lt_of_le hS_nn with hS0 | hSpos
  · rw [← hS0, intervalIntegral.integral_of_le hT, ← setIntegral_congr_set Ioo_ae_eq_Ioc]
    exact setIntegral_nonneg measurableSet_Ioo hB_nn
  · have hre_eq : ∀ k ∈ F, ∀ j : Fin 2,
        ‖v k j‖ ^ 2 = ∫ s in (0 : ℝ)..T, (star (v k j) * φ k j s).re := by
      intro k hk j
      have hnorm : ‖v k j‖ ^ 2 = (star (v k j) * v k j).re := by
        rw [Complex.star_def, Complex.conj_mul', ← Complex.ofReal_pow, Complex.ofReal_re]
      rw [hnorm]
      change ((star (v k j)) * ∫ s in (0 : ℝ)..T, φ k j s).re = _
      rw [← intervalIntegral.integral_const_mul]
      have hcomm := Complex.reCLM.intervalIntegral_comp_comm ((hφ_int k hk j).const_mul (star (v k j)))
      simpa [Complex.reCLM_apply] using hcomm.symm
    have hinner_int : ∀ k ∈ F, ∀ j : Fin 2,
        IntervalIntegrable (fun s => (star (v k j) * φ k j s).re) volume 0 T := fun k hk j =>
      ⟨Complex.reCLM.integrable_comp ((hφ_int k hk j).const_mul (star (v k j))).1,
       Complex.reCLM.integrable_comp ((hφ_int k hk j).const_mul (star (v k j))).2⟩
    have hinner_j_int : ∀ k ∈ F,
        IntervalIntegrable (fun s => ∑ j : Fin 2, (star (v k j) * φ k j s).re) volume 0 T := fun k hk => by
      simp_rw [Fin.sum_univ_two]
      exact (hinner_int k hk 0).add (hinner_int k hk 1)
    have hsum_int : IntervalIntegrable
        (fun s => ∑ k ∈ F, ∑ j : Fin 2, (star (v k j) * φ k j s).re) volume 0 T := by
      have hgen : ∀ (S : Finset Mode), (∀ k ∈ S, IntervalIntegrable
          (fun s => ∑ j : Fin 2, (star (v k j) * φ k j s).re) volume 0 T) →
          IntervalIntegrable (fun s => ∑ k ∈ S, ∑ j : Fin 2, (star (v k j) * φ k j s).re) volume 0 T := by
        intro S
        induction S using Finset.induction_on with
        | empty => intro _; simpa using intervalIntegrable_const (c := (0 : ℝ))
        | insert a s ha ih =>
          intro hS
          simp_rw [Finset.sum_insert ha]
          exact (hS a (Finset.mem_insert_self a s)).add
            (ih fun k hk => hS k (Finset.mem_insert_of_mem hk))
      exact hgen F hinner_j_int
    have hS2_int : S ^ 2 = ∫ s in (0 : ℝ)..T,
        ∑ k ∈ F, ∑ j : Fin 2, (star (v k j) * φ k j s).re := by
      rw [hS_sq]
      calc ∑ k ∈ F, ∑ j : Fin 2, ‖v k j‖ ^ 2
          = ∑ k ∈ F, ∑ j : Fin 2, ∫ s in (0 : ℝ)..T, (star (v k j) * φ k j s).re :=
            Finset.sum_congr rfl fun k hk => Finset.sum_congr rfl fun j _ => hre_eq k hk j
        _ = ∑ k ∈ F, ∫ s in (0 : ℝ)..T, ∑ j : Fin 2, (star (v k j) * φ k j s).re :=
            Finset.sum_congr rfl fun k hk =>
              (intervalIntegral.integral_finset_sum fun j _ => hinner_int k hk j).symm
        _ = ∫ s in (0 : ℝ)..T, ∑ k ∈ F, ∑ j : Fin 2, (star (v k j) * φ k j s).re :=
            (intervalIntegral.integral_finset_sum fun k hk => hinner_j_int k hk).symm
    have hpt_le : ∀ s ∈ Set.Ioo (0 : ℝ) T,
        ∑ k ∈ F, ∑ j : Fin 2, (star (v k j) * φ k j s).re ≤ S * B s := by
      intro s hs
      have h1 : ∑ k ∈ F, ∑ j : Fin 2, (star (v k j) * φ k j s).re ≤
          ∑ p ∈ F ×ˢ (Finset.univ : Finset (Fin 2)), ‖v p.1 p.2‖ * ‖φ p.1 p.2 s‖ := by
        rw [Finset.sum_product]
        refine Finset.sum_le_sum fun k _ => Finset.sum_le_sum fun j _ => ?_
        calc (star (v k j) * φ k j s).re
            ≤ ‖star (v k j) * φ k j s‖ := Complex.re_le_norm _
          _ = ‖v k j‖ * ‖φ k j s‖ := by rw [norm_mul, norm_star]
      have hcs := Finset.sum_mul_sq_le_sq_mul_sq (F ×ˢ (Finset.univ : Finset (Fin 2)))
        (fun p => ‖v p.1 p.2‖) (fun p => ‖φ p.1 p.2 s‖)
      have hsum_v : ∑ p ∈ F ×ˢ (Finset.univ : Finset (Fin 2)), ‖v p.1 p.2‖ ^ 2 = S ^ 2 := by
        rw [Finset.sum_product, hS_sq]
      have hsum_φ_nn : 0 ≤ ∑ k ∈ F, ∑ j : Fin 2, ‖φ k j s‖ ^ 2 :=
        Finset.sum_nonneg fun _ _ => Finset.sum_nonneg fun _ _ => sq_nonneg _
      have hsum_φ : ∑ p ∈ F ×ˢ (Finset.univ : Finset (Fin 2)), ‖φ p.1 p.2 s‖ ^ 2 =
          (Real.sqrt (∑ k ∈ F, ∑ j : Fin 2, ‖φ k j s‖ ^ 2)) ^ 2 := by
        rw [Finset.sum_product, Real.sq_sqrt hsum_φ_nn]
      rw [hsum_v, hsum_φ] at hcs
      have hcs2 : ∑ p ∈ F ×ˢ (Finset.univ : Finset (Fin 2)), ‖v p.1 p.2‖ * ‖φ p.1 p.2 s‖ ≤
          S * Real.sqrt (∑ k ∈ F, ∑ j : Fin 2, ‖φ k j s‖ ^ 2) := by
        have hsq : (∑ p ∈ F ×ˢ (Finset.univ : Finset (Fin 2)), ‖v p.1 p.2‖ * ‖φ p.1 p.2 s‖) ^ 2 ≤
            (S * Real.sqrt (∑ k ∈ F, ∑ j : Fin 2, ‖φ k j s‖ ^ 2)) ^ 2 := by
          rw [mul_pow]; exact hcs
        exact le_trans (le_abs_self _) (abs_le_of_sq_le_sq hsq (mul_nonneg hS_nn (Real.sqrt_nonneg _)))
      exact le_trans (le_trans h1 hcs2) (mul_le_mul_of_nonneg_left (hbound s hs) hS_nn)
    have hS2_le : S ^ 2 ≤ S * ∫ s in (0 : ℝ)..T, B s := by
      rw [hS2_int, ← intervalIntegral.integral_const_mul,
        intervalIntegral.integral_of_le hT, intervalIntegral.integral_of_le hT,
        ← setIntegral_congr_set Ioo_ae_eq_Ioc, ← setIntegral_congr_set Ioo_ae_eq_Ioc]
      have h1_int : IntegrableOn (fun s => ∑ k ∈ F, ∑ j : Fin 2, (star (v k j) * φ k j s).re)
          (Set.Ioo 0 T) volume :=
        (hsum_int.1).mono_set Set.Ioo_subset_Ioc_self
      have h2_int : IntegrableOn (fun s => S * B s) (Set.Ioo 0 T) volume :=
        ((hB_int.const_mul S).1).mono_set Set.Ioo_subset_Ioc_self
      exact setIntegral_mono_on h1_int h2_int measurableSet_Ioo hpt_le
    nlinarith

/-! ### Section 2: 1D Complex ODE Duhamel (Fubini & HasDerivAt) & Energy FTC -/

/-- Any `IntervalIntegrable` solution to the 1D integral ODE `z t = z 0 + ∫_0^t (-λ z + g)`
satisfies the 1D Duhamel formula (proved via Fubini, requiring NO continuity of `g`). -/
lemma ode_integral_to_duhamel_of_integrable {lam T : ℝ} (hT : 0 ≤ T)
    {z g : ℝ → ℂ} (hz : ContinuousOn z (Set.Icc 0 T))
    (hg : IntervalIntegrable g volume 0 T)
    (hode : ∀ t ∈ Set.Icc 0 T,
      z t = z 0 + ∫ s in (0 : ℝ)..t, (-(lam : ℂ) * z s + g s)) :
    ∀ t ∈ Set.Icc 0 T,
      z t = (Real.exp (-lam * t) : ℂ) * z 0 +
        ∫ s in (0 : ℝ)..t, (Real.exp (-lam * (t - s)) : ℂ) * g s := by
  intro t ht
  have ht0 : 0 ≤ t := ht.1
  let h : ℝ → ℂ := fun r => -(lam : ℂ) * z r + g r
  have hz_int : IntervalIntegrable z volume 0 t :=
    (hz.mono (Set.Icc_subset_Icc_right ht.2)).intervalIntegrable_of_Icc ht0
  have hg_int : IntervalIntegrable g volume 0 t :=
    hg.mono_set (by rw [Set.uIcc_of_le ht0, Set.uIcc_of_le hT]; exact Set.Icc_subset_Icc_right ht.2)
  have hh_int : IntervalIntegrable h volume 0 t := (hz_int.const_mul _).add hg_int
  let μ : Measure ℝ := volume.restrict (Set.Ioc 0 t)
  have : IsFiniteMeasure μ := by
    constructor
    dsimp [μ]
    rw [Measure.restrict_apply_univ, Real.volume_Ioc]
    exact ENNReal.ofReal_lt_top
  let efun : ℝ → ℂ := fun s => (lam : ℂ) * (Real.exp (lam * s) : ℂ)
  have hefun_cont : Continuous efun :=
    continuous_const.mul (Complex.continuous_ofReal.comp (Real.continuous_exp.comp (continuous_const.mul continuous_id)))
  have hefun_int : Integrable efun μ :=
    (hefun_cont.continuousOn.integrableOn_Icc).mono_set Set.Ioc_subset_Icc_self
  have hh_int_μ : Integrable h μ := hh_int.1
  let G : ℝ × ℝ → ℂ := fun p => efun p.1 * h p.2
  have hG_int : Integrable G (μ.prod μ) := hefun_int.mul_prod hh_int_μ
  let S : Set (ℝ × ℝ) := {p : ℝ × ℝ | p.2 ≤ p.1}
  have hS_meas : MeasurableSet S := (isClosed_le continuous_snd continuous_fst).measurableSet
  let F : ℝ → ℝ → ℂ := fun s r => S.indicator G (s, r)
  have hF_int : Integrable (Function.uncurry F) (μ.prod μ) := by
    have heq : Function.uncurry F = S.indicator G := by ext ⟨s, r⟩; rfl
    rw [heq]
    exact hG_int.indicator hS_meas
  have hswap := MeasureTheory.integral_integral_swap hF_int
  -- Evaluate LHS of hswap: ∫ s ∈ Ioc 0 t, efun s * (z s - z 0)
  have hLHS : (∫ s, (∫ r, F s r ∂μ) ∂μ) =
      ∫ s in (0 : ℝ)..t, efun s * (z s - z 0) := by
    rw [intervalIntegral.integral_of_le ht0]
    refine setIntegral_congr_fun measurableSet_Ioc fun s hs => ?_
    have hset : Set.Ioc 0 t ∩ Set.Iic s = Set.Ioc 0 s := by
      ext r; simp only [Set.mem_inter_iff, Set.mem_Iic, Set.mem_Ioc]
      constructor
      · rintro ⟨⟨h2, _⟩, h1⟩; exact ⟨h2, h1⟩
      · rintro ⟨h1, h2⟩; exact ⟨⟨h1, le_trans h2 hs.2⟩, h2⟩
    have hInd : (fun r => F s r) = Set.indicator (Set.Iic s) (fun r => efun s * h r) := by
      ext r; by_cases hr : r ≤ s <;> simp [F, S, G, hr]
    rw [hInd]
    change ∫ r in Set.Ioc 0 t, Set.indicator (Set.Iic s) (fun r => efun s * h r) r = _
    rw [setIntegral_indicator measurableSet_Iic,
      hset, integral_const_mul, ← intervalIntegral.integral_of_le (le_of_lt hs.1)]
    have hz_s := hode s ⟨le_of_lt hs.1, le_trans hs.2 ht.2⟩
    have hsub : ∫ r in (0 : ℝ)..s, h r = z s - z 0 := by
      change ∫ r in (0 : ℝ)..s, (-(lam : ℂ) * z r + g r) = z s - z 0
      rw [hz_s]; ring
    rw [hsub]
  -- Evaluate RHS of hswap: ∫ r ∈ Ioc 0 t, (exp(lam * t) - exp(lam * r)) * h r
  have hRHS : (∫ r, (∫ s, F s r ∂μ) ∂μ) =
      ∫ r in (0 : ℝ)..t, ((Real.exp (lam * t) : ℂ) - (Real.exp (lam * r) : ℂ)) * h r := by
    rw [intervalIntegral.integral_of_le ht0]
    refine setIntegral_congr_fun measurableSet_Ioc fun r hr => ?_
    have hset : Set.Ioc 0 t ∩ Set.Ici r = Set.Icc r t := by
      ext s; simp only [Set.mem_inter_iff, Set.mem_Ici, Set.mem_Ioc, Set.mem_Icc]
      constructor
      · rintro ⟨⟨_, h2⟩, h1⟩; exact ⟨h1, h2⟩
      · rintro ⟨h1, h2⟩; exact ⟨⟨lt_of_lt_of_le hr.1 h1, h2⟩, h1⟩
    have hInd : (fun s => F s r) = Set.indicator (Set.Ici r) (fun s => efun s * h r) := by
      ext s; by_cases hs : r ≤ s <;> simp [F, S, G, hs]
    rw [hInd]
    change ∫ s in Set.Ioc 0 t, Set.indicator (Set.Ici r) (fun s => efun s * h r) s = _
    rw [setIntegral_indicator measurableSet_Ici,
      hset, integral_mul_const, setIntegral_congr_set Ioc_ae_eq_Icc.symm,
      ← intervalIntegral.integral_of_le hr.2]
    have hftc : ∫ s in r..t, efun s = (Real.exp (lam * t) : ℂ) - (Real.exp (lam * r) : ℂ) := by
      have hd : ∀ s ∈ Set.uIcc r t,
          HasDerivAt (fun x : ℝ => (Real.exp (lam * x) : ℂ)) (efun s) s := by
        intro s _
        have h1 : HasDerivAt (fun x : ℝ => Real.exp (lam * x)) (Real.exp (lam * s) * lam) s := by
          have := (hasDerivAt_id s).const_mul lam
          simpa [mul_comm] using this.exp
        have h2 := h1.ofReal_comp
        convert h2 using 1
        dsimp [efun]; push_cast; ring
      exact intervalIntegral.integral_eq_sub_of_hasDerivAt hd (hefun_cont.intervalIntegrable r t)
    rw [hftc]
  rw [hLHS, hRHS] at hswap
  -- Simplify both sides of hswap
  have hexp_cont : Continuous (fun r : ℝ => (Real.exp (lam * r) : ℂ)) :=
    Complex.continuous_ofReal.comp (Real.continuous_exp.comp (continuous_const.mul continuous_id))
  have h1_int : IntervalIntegrable (fun s => efun s * z s) volume 0 t :=
    hz_int.continuousOn_mul hefun_cont.continuousOn
  have h2_int : IntervalIntegrable (fun s => efun s * z 0) volume 0 t :=
    (hefun_cont.mul continuous_const).intervalIntegrable 0 t
  have h3_int : IntervalIntegrable (fun r => (Real.exp (lam * t) : ℂ) * h r) volume 0 t :=
    hh_int.const_mul _
  have h4_int : IntervalIntegrable (fun r => (Real.exp (lam * r) : ℂ) * h r) volume 0 t :=
    hh_int.continuousOn_mul hexp_cont.continuousOn
  have h5_int : IntervalIntegrable (fun r => (Real.exp (lam * r) : ℂ) * (-(lam : ℂ) * z r)) volume 0 t :=
    (hz_int.const_mul _).continuousOn_mul hexp_cont.continuousOn
  have h6_int : IntervalIntegrable (fun r => (Real.exp (lam * r) : ℂ) * g r) volume 0 t :=
    hg_int.continuousOn_mul hexp_cont.continuousOn
  have hL_split : ∫ s in (0 : ℝ)..t, efun s * (z s - z 0) =
      (∫ s in (0 : ℝ)..t, efun s * z s) - ((Real.exp (lam * t) : ℂ) - 1) * z 0 := by
    have hsub : (fun s => efun s * (z s - z 0)) = fun s => efun s * z s - efun s * z 0 := by
      ext s; ring
    rw [hsub, intervalIntegral.integral_sub h1_int h2_int, intervalIntegral.integral_mul_const]
    have hftc0 : ∫ s in (0 : ℝ)..t, efun s = (Real.exp (lam * t) : ℂ) - 1 := by
      have hd : ∀ s ∈ Set.uIcc 0 t,
          HasDerivAt (fun x : ℝ => (Real.exp (lam * x) : ℂ)) (efun s) s := by
        intro s _
        have h1 : HasDerivAt (fun x : ℝ => Real.exp (lam * x)) (Real.exp (lam * s) * lam) s := by
          have := (hasDerivAt_id s).const_mul lam
          simpa [mul_comm] using this.exp
        convert h1.ofReal_comp using 1
        dsimp [efun]; push_cast; ring
      have hres := intervalIntegral.integral_eq_sub_of_hasDerivAt hd (hefun_cont.intervalIntegrable 0 t)
      simpa using hres
    rw [hftc0]
  have hR_split : ∫ r in (0 : ℝ)..t, ((Real.exp (lam * t) : ℂ) - (Real.exp (lam * r) : ℂ)) * h r =
      (Real.exp (lam * t) : ℂ) * (z t - z 0) +
      (∫ r in (0 : ℝ)..t, efun r * z r) -
      ∫ r in (0 : ℝ)..t, (Real.exp (lam * r) : ℂ) * g r := by
    have hsub1 : (fun r => ((Real.exp (lam * t) : ℂ) - (Real.exp (lam * r) : ℂ)) * h r) =
        fun r => (Real.exp (lam * t) : ℂ) * h r - (Real.exp (lam * r) : ℂ) * h r := by
      ext r; ring
    rw [hsub1, intervalIntegral.integral_sub h3_int h4_int, intervalIntegral.integral_const_mul]
    have hzt : ∫ r in (0 : ℝ)..t, h r = z t - z 0 := by
      have := hode t ht; dsimp [h]; rw [this]; ring
    rw [hzt]
    have hadd : (fun r => (Real.exp (lam * r) : ℂ) * h r) =
        fun r => (Real.exp (lam * r) : ℂ) * (-(lam : ℂ) * z r) + (Real.exp (lam * r) : ℂ) * g r := by
      ext r; dsimp [h]; ring
    rw [hadd, intervalIntegral.integral_add h5_int h6_int]
    have hneg : (fun r => (Real.exp (lam * r) : ℂ) * (-(lam : ℂ) * z r)) =
        fun r => -(efun r * z r) := by
      ext r; dsimp [efun]; ring
    rw [hneg, intervalIntegral.integral_neg]
    ring
  rw [hL_split, hR_split] at hswap
  have heq_pos : (Real.exp (lam * t) : ℂ) * z t =
      z 0 + ∫ r in (0 : ℝ)..t, (Real.exp (lam * r) : ℂ) * g r := by
    linear_combination -hswap
  have hexp_mul : (Real.exp (-lam * t) : ℂ) * (Real.exp (lam * t) : ℂ) = 1 := by
    rw [← Complex.ofReal_mul, ← Real.exp_add]
    have : -lam * t + lam * t = 0 := by ring
    rw [this, Real.exp_zero, Complex.ofReal_one]
  calc z t = (Real.exp (-lam * t) : ℂ) * ((Real.exp (lam * t) : ℂ) * z t) := by
        rw [← mul_assoc, hexp_mul, one_mul]
    _ = (Real.exp (-lam * t) : ℂ) * (z 0 + ∫ r in (0 : ℝ)..t, (Real.exp (lam * r) : ℂ) * g r) := by
        rw [heq_pos]
    _ = (Real.exp (-lam * t) : ℂ) * z 0 +
          ∫ r in (0 : ℝ)..t, (Real.exp (-lam * t) : ℂ) * ((Real.exp (lam * r) : ℂ) * g r) := by
        rw [mul_add, ← intervalIntegral.integral_const_mul]
    _ = (Real.exp (-lam * t) : ℂ) * z 0 +
          ∫ r in (0 : ℝ)..t, (Real.exp (-lam * (t - r)) : ℂ) * g r := by
        congr 1
        refine intervalIntegral.integral_congr fun r _ => ?_
        rw [← mul_assoc, ← Complex.ofReal_mul, ← Real.exp_add]
        congr 2; ring

/-- Converse: any Duhamel formula with continuous `g` satisfies the 1D integral ODE. -/
lemma duhamel_to_ode_integral_of_continuous {lam T : ℝ} (hT : 0 ≤ T)
    {z g : ℝ → ℂ} (hg : ContinuousOn g (Set.Icc 0 T))
    (hduh : ∀ t ∈ Set.Icc 0 T,
      z t = (Real.exp (-lam * t) : ℂ) * z 0 +
        ∫ s in (0 : ℝ)..t, (Real.exp (-lam * (t - s)) : ℂ) * g s) :
    ∀ t ∈ Set.Icc 0 T,
      z t = z 0 + ∫ s in (0 : ℝ)..t, (-(lam : ℂ) * z s + g s) := by
  -- Define smooth global extension gExt of g on [0, T] via clamping to [0, T]
  let clamp : ℝ → ℝ := fun s => max 0 (min T s)
  have hclamp_cont : Continuous clamp :=
    continuous_const.max (continuous_const.min continuous_id)
  have hclamp_mem : ∀ s : ℝ, clamp s ∈ Set.Icc 0 T := fun s =>
    ⟨le_max_left _ _, max_le hT (min_le_left _ _)⟩
  have hclamp_eq : ∀ s ∈ Set.Icc 0 T, clamp s = s := fun s hs => by
    dsimp [clamp]; rw [min_eq_right hs.2, max_eq_right hs.1]
  let gExt : ℝ → ℂ := fun s => g (clamp s)
  have hgExt_cont : Continuous gExt := hg.comp_continuous hclamp_cont hclamp_mem
  let I : ℝ → ℂ := fun t => z 0 + ∫ s in (0 : ℝ)..t, (Real.exp (lam * s) : ℂ) * gExt s
  let w : ℝ → ℂ := fun t => (Real.exp (-lam * t) : ℂ) * I t
  have he_cont : Continuous (fun s : ℝ => (Real.exp (lam * s) : ℂ) * gExt s) :=
    (Complex.continuous_ofReal.comp (Real.continuous_exp.comp (continuous_const.mul continuous_id))).mul hgExt_cont
  have hw_eq : ∀ t ∈ Set.Icc 0 T, w t = z t := by
    intro t ht
    rw [hduh t ht]
    dsimp [w, I]
    rw [mul_add, ← intervalIntegral.integral_const_mul]
    congr 1
    refine intervalIntegral.integral_congr fun s hs => ?_
    rw [Set.uIcc_of_le ht.1] at hs
    have hsT : s ∈ Set.Icc 0 T := ⟨hs.1, le_trans hs.2 ht.2⟩
    dsimp [gExt]; rw [hclamp_eq s hsT, ← mul_assoc, ← Complex.ofReal_mul, ← Real.exp_add]
    congr 2; ring
  have hw_deriv : ∀ t : ℝ, HasDerivAt w (-(lam : ℂ) * w t + gExt t) t := by
    intro t
    have hI : HasDerivAt I ((Real.exp (lam * t) : ℂ) * gExt t) t := by
      have hint := intervalIntegral.integral_hasDerivAt_right
        (he_cont.intervalIntegrable 0 t)
        (he_cont.stronglyMeasurableAtFilter volume (𝓝 t))
        he_cont.continuousAt
      simpa [I] using hint.const_add (z 0)
    have hexp : HasDerivAt (fun x : ℝ => (Real.exp (-lam * x) : ℂ))
        ((Real.exp (-lam * t) * (-lam) : ℝ) : ℂ) t := by
      have h1 : HasDerivAt (fun x : ℝ => Real.exp (-lam * x)) (Real.exp (-lam * t) * (-lam)) t := by
        have := (hasDerivAt_id t).const_mul (-lam)
        simpa [mul_comm] using this.exp
      exact h1.ofReal_comp
    have hprod := hexp.mul hI
    convert hprod using 1
    dsimp [w]
    have hcan : (Real.exp (-lam * t) : ℂ) * (Real.exp (lam * t) : ℂ) = 1 := by
      rw [← Complex.ofReal_mul, ← Real.exp_add]
      have : -lam * t + lam * t = 0 := by ring
      rw [this, Real.exp_zero, Complex.ofReal_one]
    rw [← mul_assoc (Real.exp (-lam * t) : ℂ) (Real.exp (lam * t) : ℂ), hcan, one_mul]
    push_cast
    ring
  have hw_cont : Continuous w := continuous_iff_continuousAt.mpr fun t => (hw_deriv t).continuousAt
  intro t ht
  have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt
    (fun s _ => hw_deriv s)
    (((continuous_const.mul hw_cont).add hgExt_cont).intervalIntegrable 0 t)
  have hw0 : w 0 = z 0 := by simp [w, I]
  rw [hw0, hw_eq t ht] at hftc
  have hcongr : ∫ s in (0 : ℝ)..t, (-(lam : ℂ) * z s + g s) =
      ∫ s in (0 : ℝ)..t, (-(lam : ℂ) * w s + gExt s) := by
    refine intervalIntegral.integral_congr fun s hs => ?_
    rw [Set.uIcc_of_le ht.1] at hs
    have hsT : s ∈ Set.Icc 0 T := ⟨hs.1, le_trans hs.2 ht.2⟩
    rw [hw_eq s hsT]; dsimp [gExt]; rw [hclamp_eq s hsT]
  rw [hcongr, hftc]; ring

/-- 1D FTC identity for weighted squared norm `exp(2 μ t) * ‖z t‖^2` along a continuous-RHS ODE. -/
lemma complex_ode_weighted_norm_sq_ftc {lam μ s₀ t₀ : ℝ} (hs₀t₀ : s₀ ≤ t₀)
    {z g : ℝ → ℂ} (hz : ContinuousOn z (Set.Icc s₀ t₀))
    (hg : ContinuousOn g (Set.Icc s₀ t₀))
    (hode : ∀ t ∈ Set.Icc s₀ t₀,
      z t = z s₀ + ∫ s in s₀..t, (-(lam : ℂ) * z s + g s)) :
    Real.exp (2 * μ * t₀) * ‖z t₀‖ ^ 2 - Real.exp (2 * μ * s₀) * ‖z s₀‖ ^ 2 =
      ∫ s in s₀..t₀, 2 * Real.exp (2 * μ * s) *
        ((μ - lam) * ‖z s‖ ^ 2 + (star (z s) * g s).re) := by
  -- Clamp to [s₀, t₀] to get global continuous extension so HasDerivAt holds on uIcc
  let clamp : ℝ → ℝ := fun s => max s₀ (min t₀ s)
  have hclamp_cont : Continuous clamp :=
    continuous_const.max (continuous_const.min continuous_id)
  have hclamp_mem : ∀ s : ℝ, clamp s ∈ Set.Icc s₀ t₀ := fun s =>
    ⟨le_max_left _ _, max_le hs₀t₀ (min_le_left _ _)⟩
  have hclamp_eq : ∀ s ∈ Set.Icc s₀ t₀, clamp s = s := fun s hs => by
    dsimp [clamp]; rw [min_eq_right hs.2, max_eq_right hs.1]
  let rhsExt : ℝ → ℂ := fun s => -(lam : ℂ) * z (clamp s) + g (clamp s)
  have hrhs_cont : Continuous rhsExt :=
    (continuous_const.mul (hz.comp_continuous hclamp_cont hclamp_mem)).add
      (hg.comp_continuous hclamp_cont hclamp_mem)
  let zExt : ℝ → ℂ := fun t => z s₀ + ∫ s in s₀..t, rhsExt s
  have hzExt_eq : ∀ t ∈ Set.Icc s₀ t₀, zExt t = z t := by
    intro t ht
    rw [hode t ht]; dsimp [zExt]; congr 1
    refine intervalIntegral.integral_congr fun s hs => ?_
    rw [Set.uIcc_of_le ht.1] at hs
    have hs' : s ∈ Set.Icc s₀ t₀ := ⟨hs.1, le_trans hs.2 ht.2⟩
    dsimp [rhsExt]; rw [hclamp_eq s hs']
  have hzExt_deriv : ∀ t : ℝ, HasDerivAt zExt (rhsExt t) t := by
    intro t
    have h := intervalIntegral.integral_hasDerivAt_right
      (hrhs_cont.intervalIntegrable s₀ t)
      (hrhs_cont.stronglyMeasurableAtFilter volume (𝓝 t))
      hrhs_cont.continuousAt
    simpa [zExt] using h.const_add (z s₀)
  have hnorm_deriv : ∀ t : ℝ,
      HasDerivAt (fun x => ‖zExt x‖ ^ 2) (2 * (star (zExt t) * rhsExt t).re) t := by
    intro t
    have hre : HasDerivAt (fun x => (zExt x).re) (rhsExt t).re t :=
      Complex.reCLM.hasFDerivAt.comp_hasDerivAt t (hzExt_deriv t)
    have him : HasDerivAt (fun x => (zExt x).im) (rhsExt t).im t :=
      Complex.imCLM.hasFDerivAt.comp_hasDerivAt t (hzExt_deriv t)
    have hsq_eq : (fun x => ‖zExt x‖ ^ 2) = fun x => (zExt x).re ^ 2 + (zExt x).im ^ 2 := by
      ext x; rw [← Complex.normSq_eq_norm_sq, Complex.normSq_apply]; ring
    rw [hsq_eq]
    have hd := (hre.pow 2).add (him.pow 2)
    convert hd using 1
    simp [Complex.star_def, Complex.mul_re]; ring
  have htot_deriv : ∀ t : ℝ,
      HasDerivAt (fun x => Real.exp (2 * μ * x) * ‖zExt x‖ ^ 2)
        (2 * Real.exp (2 * μ * t) * (μ * ‖zExt t‖ ^ 2 + (star (zExt t) * rhsExt t).re)) t := by
    intro t
    have hexp : HasDerivAt (fun x => Real.exp (2 * μ * x)) (Real.exp (2 * μ * t) * (2 * μ)) t := by
      have := (hasDerivAt_id t).const_mul (2 * μ)
      simpa [mul_comm] using this.exp
    have hprod := hexp.mul (hnorm_deriv t)
    convert hprod using 1; ring
  have hzExt_cont : Continuous zExt := continuous_iff_continuousAt.mpr fun t => (hzExt_deriv t).continuousAt
  have hint_cont : Continuous (fun t => 2 * Real.exp (2 * μ * t) *
      (μ * ‖zExt t‖ ^ 2 + (star (zExt t) * rhsExt t).re)) :=
    (continuous_const.mul (Real.continuous_exp.comp (continuous_const.mul continuous_id))).mul
      ((continuous_const.mul (hzExt_cont.norm.pow 2)).add
        (Complex.continuous_re.comp ((continuous_star.comp hzExt_cont).mul hrhs_cont)))
  have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt
    (fun t _ => htot_deriv t) (hint_cont.intervalIntegrable s₀ t₀)
  rw [hzExt_eq t₀ ⟨hs₀t₀, le_rfl⟩, hzExt_eq s₀ ⟨le_rfl, hs₀t₀⟩] at hftc
  rw [← hftc]
  refine intervalIntegral.integral_congr fun s hs => ?_
  rw [Set.uIcc_of_le hs₀t₀] at hs
  rw [hzExt_eq s hs]
  dsimp [rhsExt]; rw [hclamp_eq s hs]
  have hsplit : ((starRingEnd ℂ) (z s) * (-(lam : ℂ) * z s + g s)).re =
      -lam * ‖z s‖ ^ 2 + ((starRingEnd ℂ) (z s) * g s).re := by
    rw [mul_add, Complex.add_re]
    congr 1
    have hnorm : ((starRingEnd ℂ) (z s) * z s).re = ‖z s‖ ^ 2 := by
      rw [Complex.conj_mul', ← Complex.ofReal_pow, Complex.ofReal_re]
    have h1 : (starRingEnd ℂ) (z s) * (-(lam : ℂ) * z s) =
        ((-lam : ℝ) : ℂ) * ((starRingEnd ℂ) (z s) * z s) := by
      push_cast; ring
    rw [h1, Complex.re_ofReal_mul, hnorm]
  rw [hsplit]; ring

/-! ### Section 3: Heat Semigroup, Forcing Duhamel, Advection Duhamel, & Continuity -/

/-- General continuity criterion on `ℝ≥0 → Velocity`: mode-wise continuity plus local uniform
`HasSobolev s` bound (`s > 0`) implies norm continuity in `Velocity`. -/
lemma continuous_of_mode_continuous_and_sobolev_bdd {s : ℝ} (hs : 0 < s)
    {u : ℝ≥0 → Velocity}
    (hmode : ∀ k : Mode, ∀ j : Fin 2, Continuous (fun t : ℝ≥0 => (u t).val k j))
    (hsob : ∀ T : ℝ≥0, ∃ C : ℝ, ∀ t ≤ T, HasSobolev s (u t) ∧ sobolevSq s (u t) ≤ C) :
    Continuous u := by
  rw [continuous_iff_continuousAt]
  intro t₀
  rw [Metric.continuousAt_iff]
  intro ε hε
  rcases hsob (t₀ + 1) with ⟨C, hC⟩
  have hC_nn : 0 ≤ C := le_trans (sobolevSq_nonneg s (u 0)) (hC 0 bot_le).2
  -- Pick R : ℕ such that 4 * (C + 1) / R^s < ε^2 / 2
  have hR_exists : ∃ R : ℕ, 0 < R ∧ 4 * (C + 1) / (R : ℝ) ^ s < ε ^ 2 / 2 := by
    have hpos : 0 < (8 * (C + 1) / ε ^ 2) ^ (1 / s) := by positivity
    rcases exists_nat_gt ((8 * (C + 1) / ε ^ 2) ^ (1 / s)) with ⟨R, hR⟩
    have hR_pos : 0 < R := by
      by_contra h0
      have : R = 0 := by omega
      subst this; rw [Nat.cast_zero] at hR; linarith [hpos]
    refine ⟨R, hR_pos, ?_⟩
    have hpow : 8 * (C + 1) / ε ^ 2 < (R : ℝ) ^ s := by
      have h1 := Real.rpow_lt_rpow (le_of_lt hpos) hR hs
      rw [← Real.rpow_mul (by positivity), one_div_mul_cancel (ne_of_gt hs), Real.rpow_one] at h1
      exact h1
    have hRs_pos : 0 < (R : ℝ) ^ s := Real.rpow_pos_of_pos (Nat.cast_pos.mpr hR_pos) s
    rw [div_lt_iff₀ hRs_pos]
    have hε2 : 0 < ε ^ 2 := sq_pos_of_pos hε
    have h2 : 8 * (C + 1) < (R : ℝ) ^ s * ε ^ 2 := by
      have := (div_lt_iff₀ hε2).mp hpow
      linarith
    linarith
  rcases hR_exists with ⟨R, hR_pos, hR_lt⟩
  -- Head finite sum is continuous and vanishes at t₀
  let headFun : ℝ≥0 → ℝ := fun t => ∑ k ∈ lowModeFinset R, ‖(u t - u t₀).val k‖ ^ 2
  have hhead_cont : Continuous headFun := by
    refine continuous_finset_sum (lowModeFinset R) fun k _ => ?_
    have hnorm_eq : (fun t : ℝ≥0 => ‖(u t - u t₀).val k‖ ^ 2) =
        fun t => ‖(u t).val k 0 - (u t₀).val k 0‖ ^ 2 + ‖(u t).val k 1 - (u t₀).val k 1‖ ^ 2 := by
      ext t; exact fourierVec_norm_sq ((u t - u t₀).val k)
    rw [hnorm_eq]
    exact (((hmode k 0).sub continuous_const).norm.pow 2).add
      (((hmode k 1).sub continuous_const).norm.pow 2)
  have hhead0 : headFun t₀ = 0 := by simp [headFun]
  have hhead_nhds : ∀ᶠ t in 𝓝 t₀, headFun t < ε ^ 2 / 2 := by
    have h := (hhead_cont.tendsto t₀).eventually (gt_mem_nhds (by rw [hhead0]; positivity : headFun t₀ < ε ^ 2 / 2))
    exact h
  rw [Metric.eventually_nhds_iff] at hhead_nhds
  rcases hhead_nhds with ⟨δ₁, hδ₁_pos, hδ₁⟩
  refine ⟨min δ₁ 1, lt_min hδ₁_pos one_pos, fun {t} ht => ?_⟩
  have ht_le : t ≤ t₀ + 1 := by
    have h1 : dist t t₀ < 1 := lt_of_lt_of_le ht (min_le_right _ _)
    rw [NNReal.dist_eq, abs_lt] at h1
    change (t : ℝ) ≤ (t₀ : ℝ) + 1
    linarith
  have hhead_lt : headFun t < ε ^ 2 / 2 := hδ₁ (lt_of_lt_of_le ht (min_le_left _ _))
  have ht_sob := hC t ht_le
  have ht0_sob := hC t₀ (by change (t₀ : ℝ) ≤ (t₀ : ℝ) + 1; linarith)
  -- Split ‖u t - u t₀‖^2 into head + tail
  rw [dist_eq_norm]
  have hsq_lt : ‖u t - u t₀‖ ^ 2 < ε ^ 2 := by
    rw [vel_norm_sq]
    have hsplit : ∑' k : Mode, ‖(u t - u t₀).val k‖ ^ 2 =
        headFun t + ∑' k : Mode, if (R : ℝ) < eigenvalue k then ‖(u t - u t₀).val k‖ ^ 2 else 0 := by
      have h1 : ∀ k : Mode, ‖(u t - u t₀).val k‖ ^ 2 =
          (if eigenvalue k ≤ (R : ℝ) then ‖(u t - u t₀).val k‖ ^ 2 else 0) +
          (if (R : ℝ) < eigenvalue k then ‖(u t - u t₀).val k‖ ^ 2 else 0) := by
        intro k; by_cases h : eigenvalue k ≤ (R : ℝ)
        · rw [if_pos h, if_neg (not_lt_of_ge h), add_zero]
        · rw [if_neg h, if_pos (lt_of_not_ge h), zero_add]
      have hs1 : Summable (fun k : Mode => if eigenvalue k ≤ (R : ℝ) then ‖(u t - u t₀).val k‖ ^ 2 else 0) :=
        Summable.of_nonneg_of_le (fun _ => by split_ifs <;> positivity)
          (fun _ => by split_ifs <;> simp) (vel_summable_norm_sq (u t - u t₀))
      have hs2 : Summable (fun k : Mode => if (R : ℝ) < eigenvalue k then ‖(u t - u t₀).val k‖ ^ 2 else 0) :=
        Summable.of_nonneg_of_le (fun _ => by split_ifs <;> positivity)
          (fun _ => by split_ifs <;> simp) (vel_summable_norm_sq (u t - u t₀))
      conv_lhs => arg 1; ext k; rw [h1 k]
      rw [hs1.tsum_add hs2]
      congr 1
      rw [tsum_eq_sum (s := lowModeFinset R)]
      · refine Finset.sum_congr rfl fun k hk => ?_
        rw [if_pos (mem_lowModeFinset.mp hk)]
      · intro k hk; rw [mem_lowModeFinset] at hk; rw [if_neg hk]
    rw [hsplit]
    have htail_le : (∑' k : Mode, if (R : ℝ) < eigenvalue k then ‖(u t - u t₀).val k‖ ^ 2 else 0) ≤
        4 * (C + 1) / (R : ℝ) ^ s := by
      have hRs_pos : 0 < (R : ℝ) ^ s := Real.rpow_pos_of_pos (Nat.cast_pos.mpr hR_pos) s
      have hdom_sum : Summable (fun k : Mode =>
          (2 / (R : ℝ) ^ s) * (eigenvalue k ^ s * ‖(u t).val k‖ ^ 2 + eigenvalue k ^ s * ‖(u t₀).val k‖ ^ 2)) :=
        (ht_sob.1.add ht0_sob.1).mul_left _
      have hterm : ∀ k : Mode,
          (if (R : ℝ) < eigenvalue k then ‖(u t - u t₀).val k‖ ^ 2 else 0) ≤
          (2 / (R : ℝ) ^ s) * (eigenvalue k ^ s * ‖(u t).val k‖ ^ 2 + eigenvalue k ^ s * ‖(u t₀).val k‖ ^ 2) := by
        intro k
        by_cases hk : (R : ℝ) < eigenvalue k
        · rw [if_pos hk]
          have hpow_le : (R : ℝ) ^ s ≤ eigenvalue k ^ s :=
            Real.rpow_le_rpow (Nat.cast_nonneg R) (le_of_lt hk) (le_of_lt hs)
          have hsub_sq : ‖(u t - u t₀).val k‖ ^ 2 ≤ 2 * (‖(u t).val k‖ ^ 2 + ‖(u t₀).val k‖ ^ 2) := by
            have htri : ‖(u t - u t₀).val k‖ ≤ ‖(u t).val k‖ + ‖(u t₀).val k‖ := norm_sub_le _ _
            nlinarith [sq_nonneg (‖(u t).val k‖ - ‖(u t₀).val k‖), norm_nonneg ((u t - u t₀).val k)]
          have h1 : 1 ≤ eigenvalue k ^ s / (R : ℝ) ^ s := (one_le_div hRs_pos).mpr hpow_le
          calc ‖(u t - u t₀).val k‖ ^ 2
              ≤ 2 * (‖(u t).val k‖ ^ 2 + ‖(u t₀).val k‖ ^ 2) := hsub_sq
            _ ≤ (eigenvalue k ^ s / (R : ℝ) ^ s) * (2 * (‖(u t).val k‖ ^ 2 + ‖(u t₀).val k‖ ^ 2)) :=
                le_mul_of_one_le_left (by positivity) h1
            _ = (2 / (R : ℝ) ^ s) * (eigenvalue k ^ s * ‖(u t).val k‖ ^ 2 + eigenvalue k ^ s * ‖(u t₀).val k‖ ^ 2) := by
                ring
        · rw [if_neg hk]
          exact mul_nonneg (by positivity) (add_nonneg
            (mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg k) s) (sq_nonneg _))
            (mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg k) s) (sq_nonneg _)))
      have hs2 : Summable (fun k : Mode => if (R : ℝ) < eigenvalue k then ‖(u t - u t₀).val k‖ ^ 2 else 0) :=
        Summable.of_nonneg_of_le (fun _ => by split_ifs <;> positivity)
          (fun _ => by split_ifs <;> simp) (vel_summable_norm_sq (u t - u t₀))
      calc (∑' k : Mode, if (R : ℝ) < eigenvalue k then ‖(u t - u t₀).val k‖ ^ 2 else 0)
          ≤ ∑' k : Mode, (2 / (R : ℝ) ^ s) *
              (eigenvalue k ^ s * ‖(u t).val k‖ ^ 2 + eigenvalue k ^ s * ‖(u t₀).val k‖ ^ 2) :=
            hs2.tsum_le_tsum hterm hdom_sum
        _ = (2 / (R : ℝ) ^ s) * (sobolevSq s (u t) + sobolevSq s (u t₀)) := by
            rw [tsum_mul_left, ht_sob.1.tsum_add ht0_sob.1]; rfl
        _ ≤ (2 / (R : ℝ) ^ s) * (C + C) :=
            mul_le_mul_of_nonneg_left (add_le_add ht_sob.2 ht0_sob.2) (by positivity)
        _ = 4 * C / (R : ℝ) ^ s := by ring
        _ ≤ 4 * (C + 1) / (R : ℝ) ^ s := by
            apply div_le_div_of_nonneg_right (by linarith) (le_of_lt hRs_pos)
    linarith
  nlinarith [norm_nonneg (u t - u t₀)]

/-- Linear heat semigroup `exp(-ν t (-Δ)^β)` on `Velocity` for `0 ≤ ν, 0 ≤ t`. -/
def heatSemigroupFun (ν β t : ℝ) (hν : 0 ≤ ν) (ht : 0 ≤ t) (u : Velocity) : Velocity :=
  mkVelocity (fun k => (Real.exp (-ν * eigenvalue k ^ β * t) : ℂ) • u.val k)
    (by
      refine Summable.of_nonneg_of_le (fun _ => sq_nonneg _) (fun k => ?_) (vel_summable_norm_sq u)
      rw [norm_smul, Complex.norm_real, Real.norm_of_nonneg (le_of_lt (Real.exp_pos _)), mul_pow]
      have hexp : Real.exp (-ν * eigenvalue k ^ β * t) ≤ 1 := by
        rw [Real.exp_le_one_iff]
        have : 0 ≤ ν * eigenvalue k ^ β * t :=
          mul_nonneg (mul_nonneg hν (Real.rpow_nonneg (eigenvalue_nonneg k) β)) ht
        linarith
      have hsq : Real.exp (-ν * eigenvalue k ^ β * t) ^ 2 ≤ 1 := by
        nlinarith [Real.exp_pos (-ν * eigenvalue k ^ β * t)]
      nlinarith [sq_nonneg ‖u.val k‖])
    (by simp [u.prop.1])
    (by
      intro k j
      change ((Real.exp (-ν * eigenvalue (-k) ^ β * t) : ℂ) * u.val (-k) j) =
        star ((Real.exp (-ν * eigenvalue k ^ β * t) : ℂ) * u.val k j)
      rw [eigenvalue_neg, u.prop.2.1 k j, star_mul', Complex.star_def, Complex.conj_ofReal])
    (by
      intro k
      have hdiv := u.prop.2.2 k
      unfold modeDot at hdiv ⊢
      change (k.1 : ℂ) * ((Real.exp (-ν * eigenvalue k ^ β * t) : ℂ) * u.val k 0) +
        (k.2 : ℂ) * ((Real.exp (-ν * eigenvalue k ^ β * t) : ℂ) * u.val k 1) = 0
      linear_combination (Real.exp (-ν * eigenvalue k ^ β * t) : ℂ) * hdiv)

lemma heatSemigroupFun_apply (ν β t : ℝ) (hν : 0 ≤ ν) (ht : 0 ≤ t) (u : Velocity) (k : Mode) :
    (heatSemigroupFun ν β t hν ht u).val k = (Real.exp (-ν * eigenvalue k ^ β * t) : ℂ) • u.val k := rfl

lemma heatSemigroupFun_norm_le (ν β t : ℝ) (hν : 0 ≤ ν) (ht : 0 ≤ t) (u : Velocity) :
    ‖heatSemigroupFun ν β t hν ht u‖ ≤ ‖u‖ := by
  have hsq : ‖heatSemigroupFun ν β t hν ht u‖ ^ 2 ≤ ‖u‖ ^ 2 := by
    rw [vel_norm_sq, vel_norm_sq]
    refine Summable.tsum_le_tsum (fun k => ?_)
      (vel_summable_norm_sq _) (vel_summable_norm_sq _)
    rw [heatSemigroupFun_apply, norm_smul, Complex.norm_real,
      Real.norm_of_nonneg (le_of_lt (Real.exp_pos _)), mul_pow]
    have hexp : Real.exp (-ν * eigenvalue k ^ β * t) ≤ 1 := by
      rw [Real.exp_le_one_iff]
      have : 0 ≤ ν * eigenvalue k ^ β * t :=
        mul_nonneg (mul_nonneg hν (Real.rpow_nonneg (eigenvalue_nonneg k) β)) ht
      linarith
    have hsq1 : Real.exp (-ν * eigenvalue k ^ β * t) ^ 2 ≤ 1 := by
      nlinarith [Real.exp_pos (-ν * eigenvalue k ^ β * t)]
    nlinarith [sq_nonneg ‖u.val k‖]
  nlinarith [norm_nonneg (heatSemigroupFun ν β t hν ht u), norm_nonneg u]

/-- Continuous linear map version of the heat semigroup on `Velocity`. -/
def heatSemigroup (ν β : ℝ) (hν : 0 ≤ ν) (t : ℝ≥0) : Velocity →L[ℝ] Velocity :=
  LinearMap.mkContinuous
    { toFun := heatSemigroupFun ν β (t : ℝ) hν t.coe_nonneg
      map_add' := fun u v => by
        apply vel_ext_mode; intro k
        change (Real.exp (-ν * eigenvalue k ^ β * (t : ℝ)) : ℂ) • (u.val k + v.val k) =
          (Real.exp (-ν * eigenvalue k ^ β * (t : ℝ)) : ℂ) • u.val k +
          (Real.exp (-ν * eigenvalue k ^ β * (t : ℝ)) : ℂ) • v.val k
        rw [smul_add]
      map_smul' := fun c u => by
        apply vel_ext_mode; intro k
        change (Real.exp (-ν * eigenvalue k ^ β * (t : ℝ)) : ℂ) • (c • u.val k) =
          c • ((Real.exp (-ν * eigenvalue k ^ β * (t : ℝ)) : ℂ) • u.val k)
        rw [smul_comm] }
    1 (fun u => by rw [one_mul]; exact heatSemigroupFun_norm_le ν β (t : ℝ) hν t.coe_nonneg u)

@[simp] lemma heatSemigroup_apply_mode (ν β : ℝ) (hν : 0 ≤ ν) (t : ℝ≥0) (u : Velocity) (k : Mode) :
    (heatSemigroup ν β hν t u).val k = (Real.exp (-ν * eigenvalue k ^ β * (t : ℝ)) : ℂ) • u.val k := rfl

lemma heatSemigroup_norm_le (ν β : ℝ) (hν : 0 ≤ ν) (t : ℝ≥0) (u : Velocity) :
    ‖heatSemigroup ν β hν t u‖ ≤ ‖u‖ :=
  heatSemigroupFun_norm_le ν β (t : ℝ) hν t.coe_nonneg u

lemma heatSemigroup_zero (ν β : ℝ) (hν : 0 ≤ ν) (u : Velocity) :
    heatSemigroup ν β hν 0 u = u := by
  apply vel_ext_mode; intro k
  simp [heatSemigroup_apply_mode]

lemma heatSemigroup_add (ν β : ℝ) (hν : 0 ≤ ν) (t s : ℝ≥0) (u : Velocity) :
    heatSemigroup ν β hν (t + s) u = heatSemigroup ν β hν t (heatSemigroup ν β hν s u) := by
  apply vel_ext_mode; intro k
  rw [heatSemigroup_apply_mode, heatSemigroup_apply_mode, heatSemigroup_apply_mode,
    smul_smul, ← Complex.ofReal_mul, ← Real.exp_add]
  congr 2; push_cast; ring

/-- Joint continuity of `(t, u) ↦ heatSemigroup ν β hν t u`. -/
lemma heatSemigroup_continuous (ν β : ℝ) (hν : 0 ≤ ν) :
    Continuous (fun x : ℝ≥0 × Velocity => heatSemigroup ν β hν x.1 x.2) := by
  rw [continuous_iff_continuousAt]
  intro ⟨t₀, u₀⟩
  rw [Metric.continuousAt_iff]
  intro ε hε
  -- Choose finite set F so tail of u₀ has squared norm < (ε/4)^2 / 4
  have hsum := vel_summable_norm_sq u₀
  have htail_exists : ∃ F : Finset Mode,
      (∑' k : Mode, if k ∉ F then ‖u₀.val k‖ ^ 2 else 0) < (ε / 4) ^ 2 / 4 := by
    have h1 := Metric.tendsto_atTop.mp hsum.hasSum ((ε / 4) ^ 2 / 4) (by positivity)
    rcases h1 with ⟨F, hF⟩
    refine ⟨F, ?_⟩
    have hsplit : ∑' k : Mode, ‖u₀.val k‖ ^ 2 =
        (∑ k ∈ F, ‖u₀.val k‖ ^ 2) + ∑' k : Mode, if k ∉ F then ‖u₀.val k‖ ^ 2 else 0 := by
      have hdecomp : ∀ k : Mode, ‖u₀.val k‖ ^ 2 =
          (if k ∈ F then ‖u₀.val k‖ ^ 2 else 0) + (if k ∉ F then ‖u₀.val k‖ ^ 2 else 0) := by
        intro k; by_cases hk : k ∈ F <;> simp [hk]
      have hs1 : Summable (fun k : Mode => if k ∈ F then ‖u₀.val k‖ ^ 2 else 0) :=
        Summable.of_nonneg_of_le (fun _ => by split_ifs <;> positivity)
          (fun _ => by split_ifs <;> simp [sq_nonneg]) hsum
      have hs2 : Summable (fun k : Mode => if k ∉ F then ‖u₀.val k‖ ^ 2 else 0) :=
        Summable.of_nonneg_of_le (fun _ => by split_ifs <;> positivity)
          (fun _ => by split_ifs <;> simp [sq_nonneg]) hsum
      conv_lhs => arg 1; ext k; rw [hdecomp k]
      rw [hs1.tsum_add hs2]
      congr 1
      rw [tsum_eq_sum (s := F)]
      · refine Finset.sum_congr rfl fun k hk => by rw [if_pos hk]
      · intro k hk; rw [if_neg hk]
    have hF_dist := hF F Finset.Subset.rfl
    rw [Real.dist_eq, abs_lt] at hF_dist
    linarith
  rcases htail_exists with ⟨F, hF⟩
  let headDiff : ℝ≥0 → ℝ := fun t =>
    ∑ k ∈ F, (Real.exp (-ν * eigenvalue k ^ β * (t : ℝ)) -
      Real.exp (-ν * eigenvalue k ^ β * (t₀ : ℝ))) ^ 2 * ‖u₀.val k‖ ^ 2
  have hhead_cont : Continuous headDiff :=
    continuous_finset_sum F fun k _ =>
      (((Real.continuous_exp.comp (continuous_const.mul NNReal.continuous_coe)).sub
        continuous_const).pow 2).mul continuous_const
  have hhead0 : headDiff t₀ = 0 := by simp [headDiff]
  have hnhds : ∀ᶠ t in 𝓝 t₀, headDiff t < (ε / 4) ^ 2 / 2 :=
    (hhead_cont.tendsto t₀).eventually (gt_mem_nhds (by rw [hhead0]; positivity : headDiff t₀ < (ε / 4) ^ 2 / 2))
  rw [Metric.eventually_nhds_iff] at hnhds
  rcases hnhds with ⟨δ₁, hδ₁_pos, hδ₁⟩
  refine ⟨min δ₁ (ε / 2), lt_min hδ₁_pos (by positivity), fun {x} hx => ?_⟩
  rcases x with ⟨t, u⟩
  have ht_dist : dist t t₀ < δ₁ := lt_of_le_of_lt (le_max_left _ _) (lt_of_lt_of_le hx (min_le_left _ _))
  have hu_dist : dist u u₀ < ε / 2 := lt_of_le_of_lt (le_max_right _ _) (lt_of_lt_of_le hx (min_le_right _ _))
  have hhead_lt : headDiff t < (ε / 4) ^ 2 / 2 := hδ₁ ht_dist
  -- Triangle inequality: ‖H t u - H t₀ u₀‖ ≤ ‖H t (u - u₀)‖ + ‖(H t - H t₀) u₀‖
  rw [dist_eq_norm]
  have htri : ‖heatSemigroup ν β hν t u - heatSemigroup ν β hν t₀ u₀‖ ≤
      ‖heatSemigroup ν β hν t (u - u₀)‖ + ‖heatSemigroup ν β hν t u₀ - heatSemigroup ν β hν t₀ u₀‖ := by
    have heq : heatSemigroup ν β hν t u - heatSemigroup ν β hν t₀ u₀ =
        heatSemigroup ν β hν t (u - u₀) + (heatSemigroup ν β hν t u₀ - heatSemigroup ν β hν t₀ u₀) := by
      rw [map_sub]; abel
    rw [heq]; exact norm_add_le _ _
  have hterm1 : ‖heatSemigroup ν β hν t (u - u₀)‖ < ε / 2 := by
    have := heatSemigroup_norm_le ν β hν t (u - u₀)
    rw [dist_eq_norm] at hu_dist
    linarith
  have hterm2 : ‖heatSemigroup ν β hν t u₀ - heatSemigroup ν β hν t₀ u₀‖ < ε / 2 := by
    have hsq_lt : ‖heatSemigroup ν β hν t u₀ - heatSemigroup ν β hν t₀ u₀‖ ^ 2 < (ε / 2) ^ 2 := by
      rw [vel_norm_sq]
      have hterm_eq : ∀ k : Mode,
          ‖(heatSemigroup ν β hν t u₀ - heatSemigroup ν β hν t₀ u₀).val k‖ ^ 2 =
          (Real.exp (-ν * eigenvalue k ^ β * (t : ℝ)) -
            Real.exp (-ν * eigenvalue k ^ β * (t₀ : ℝ))) ^ 2 * ‖u₀.val k‖ ^ 2 := by
        intro k
        change ‖(Real.exp (-ν * eigenvalue k ^ β * (t : ℝ)) : ℂ) • u₀.val k -
          (Real.exp (-ν * eigenvalue k ^ β * (t₀ : ℝ)) : ℂ) • u₀.val k‖ ^ 2 = _
        rw [← sub_smul, ← Complex.ofReal_sub, norm_smul, Complex.norm_real, mul_pow,
          Real.norm_eq_abs, sq_abs]
      simp_rw [hterm_eq]
      have hsplit : ∑' k : Mode, (Real.exp (-ν * eigenvalue k ^ β * (t : ℝ)) -
            Real.exp (-ν * eigenvalue k ^ β * (t₀ : ℝ))) ^ 2 * ‖u₀.val k‖ ^ 2 =
          headDiff t + ∑' k : Mode, if k ∉ F then
            (Real.exp (-ν * eigenvalue k ^ β * (t : ℝ)) -
              Real.exp (-ν * eigenvalue k ^ β * (t₀ : ℝ))) ^ 2 * ‖u₀.val k‖ ^ 2 else 0 := by
        have hsum_all : Summable (fun k : Mode => (Real.exp (-ν * eigenvalue k ^ β * (t : ℝ)) -
            Real.exp (-ν * eigenvalue k ^ β * (t₀ : ℝ))) ^ 2 * ‖u₀.val k‖ ^ 2) := by
          simpa only [← hterm_eq] using vel_summable_norm_sq (heatSemigroup ν β hν t u₀ - heatSemigroup ν β hν t₀ u₀)
        have hs1 : Summable (fun k : Mode => if k ∈ F then (Real.exp (-ν * eigenvalue k ^ β * (t : ℝ)) -
            Real.exp (-ν * eigenvalue k ^ β * (t₀ : ℝ))) ^ 2 * ‖u₀.val k‖ ^ 2 else 0) :=
          Summable.of_nonneg_of_le (fun _ => by split_ifs <;> positivity)
            (fun _ => by split_ifs <;> simp [mul_nonneg, sq_nonneg]) hsum_all
        have hs2 : Summable (fun k : Mode => if k ∉ F then (Real.exp (-ν * eigenvalue k ^ β * (t : ℝ)) -
            Real.exp (-ν * eigenvalue k ^ β * (t₀ : ℝ))) ^ 2 * ‖u₀.val k‖ ^ 2 else 0) :=
          Summable.of_nonneg_of_le (fun _ => by split_ifs <;> positivity)
            (fun _ => by split_ifs <;> simp [mul_nonneg, sq_nonneg]) hsum_all
        have hdecomp : ∀ k : Mode, (Real.exp (-ν * eigenvalue k ^ β * (t : ℝ)) -
            Real.exp (-ν * eigenvalue k ^ β * (t₀ : ℝ))) ^ 2 * ‖u₀.val k‖ ^ 2 =
            (if k ∈ F then (Real.exp (-ν * eigenvalue k ^ β * (t : ℝ)) -
              Real.exp (-ν * eigenvalue k ^ β * (t₀ : ℝ))) ^ 2 * ‖u₀.val k‖ ^ 2 else 0) +
            (if k ∉ F then (Real.exp (-ν * eigenvalue k ^ β * (t : ℝ)) -
              Real.exp (-ν * eigenvalue k ^ β * (t₀ : ℝ))) ^ 2 * ‖u₀.val k‖ ^ 2 else 0) := by
          intro k; by_cases hk : k ∈ F <;> simp [hk]
        conv_lhs => arg 1; ext k; rw [hdecomp k]
        rw [hs1.tsum_add hs2]
        congr 1
        rw [tsum_eq_sum (s := F)]
        · refine Finset.sum_congr rfl fun k hk => by rw [if_pos hk]
        · intro k hk; rw [if_neg hk]
      rw [hsplit]
      have htail_le : (∑' k : Mode, if k ∉ F then
            (Real.exp (-ν * eigenvalue k ^ β * (t : ℝ)) -
              Real.exp (-ν * eigenvalue k ^ β * (t₀ : ℝ))) ^ 2 * ‖u₀.val k‖ ^ 2 else 0) ≤
          4 * ∑' k : Mode, if k ∉ F then ‖u₀.val k‖ ^ 2 else 0 := by
        rw [← tsum_mul_left]
        have hs_rhs : Summable (fun k : Mode => 4 * if k ∉ F then ‖u₀.val k‖ ^ 2 else 0) :=
          (Summable.of_nonneg_of_le (fun _ => by split_ifs <;> positivity)
            (fun _ => by split_ifs <;> simp [sq_nonneg]) hsum).mul_left 4
        have hs_lhs : Summable (fun k : Mode => if k ∉ F then
            (Real.exp (-ν * eigenvalue k ^ β * (t : ℝ)) -
              Real.exp (-ν * eigenvalue k ^ β * (t₀ : ℝ))) ^ 2 * ‖u₀.val k‖ ^ 2 else 0) :=
          Summable.of_nonneg_of_le (fun _ => by split_ifs <;> positivity)
            (fun k => by
              by_cases hk : k ∉ F
              · rw [if_pos hk, if_pos hk]
                have heig_nn : 0 ≤ eigenvalue k ^ β := Real.rpow_nonneg (eigenvalue_nonneg k) β
                have he1 : Real.exp (-ν * eigenvalue k ^ β * (t : ℝ)) ≤ 1 :=
                  Real.exp_le_one_iff.mpr (by
                    have h0 : 0 ≤ ν * eigenvalue k ^ β * (t : ℝ) := mul_nonneg (mul_nonneg hν heig_nn) t.coe_nonneg
                    linarith)
                have he2 : Real.exp (-ν * eigenvalue k ^ β * (t₀ : ℝ)) ≤ 1 :=
                  Real.exp_le_one_iff.mpr (by
                    have h0 : 0 ≤ ν * eigenvalue k ^ β * (t₀ : ℝ) := mul_nonneg (mul_nonneg hν heig_nn) t₀.coe_nonneg
                    linarith)
                have hdiff : (Real.exp (-ν * eigenvalue k ^ β * (t : ℝ)) -
                    Real.exp (-ν * eigenvalue k ^ β * (t₀ : ℝ))) ^ 2 ≤ 4 := by
                  nlinarith [Real.exp_pos (-ν * eigenvalue k ^ β * (t : ℝ)),
                    Real.exp_pos (-ν * eigenvalue k ^ β * (t₀ : ℝ))]
                nlinarith [sq_nonneg ‖u₀.val k‖]
              · simp [hk]) hs_rhs
        refine hs_lhs.tsum_le_tsum (fun k => ?_) hs_rhs
        by_cases hk : k ∉ F
        · rw [if_pos hk, if_pos hk]
          have heig_nn : 0 ≤ eigenvalue k ^ β := Real.rpow_nonneg (eigenvalue_nonneg k) β
          have he1 : Real.exp (-ν * eigenvalue k ^ β * (t : ℝ)) ≤ 1 :=
            Real.exp_le_one_iff.mpr (by
              have h0 : 0 ≤ ν * eigenvalue k ^ β * (t : ℝ) := mul_nonneg (mul_nonneg hν heig_nn) t.coe_nonneg
              linarith)
          have he2 : Real.exp (-ν * eigenvalue k ^ β * (t₀ : ℝ)) ≤ 1 :=
            Real.exp_le_one_iff.mpr (by
              have h0 : 0 ≤ ν * eigenvalue k ^ β * (t₀ : ℝ) := mul_nonneg (mul_nonneg hν heig_nn) t₀.coe_nonneg
              linarith)
          have hdiff : (Real.exp (-ν * eigenvalue k ^ β * (t : ℝ)) -
              Real.exp (-ν * eigenvalue k ^ β * (t₀ : ℝ))) ^ 2 ≤ 4 := by
            nlinarith [Real.exp_pos (-ν * eigenvalue k ^ β * (t : ℝ)),
              Real.exp_pos (-ν * eigenvalue k ^ β * (t₀ : ℝ))]
          nlinarith [sq_nonneg ‖u₀.val k‖]
        · simp [hk]
      nlinarith
    nlinarith [norm_nonneg (heatSemigroup ν β hν t u₀ - heatSemigroup ν β hν t₀ u₀)]
  linarith

/-- Sobolev smoothing of the heat semigroup for `t > 0`. -/
lemma heatSemigroup_sobolev {ν β s : ℝ} (hν : 0 < ν) (hβ : 0 < β) (hs : 0 ≤ s)
    {t : ℝ≥0} (ht : 0 < (t : ℝ)) (u : Velocity) :
    HasSobolev s (heatSemigroup ν β (le_of_lt hν) t u) ∧
    sobolevNorm s (heatSemigroup ν β (le_of_lt hν) t u) ≤
      Real.sqrt (max 1 ((s / β) ^ (s / β))) * (2 * ν * (t : ℝ)) ^ (-s / (2 * β)) * ‖u‖ := by
  set p : ℝ := s / β
  set C : ℝ := max 1 (p ^ p)
  have hp_nn : 0 ≤ p := div_nonneg hs (le_of_lt hβ)
  have hC_nn : 0 ≤ C := le_trans zero_le_one (le_max_left _ _)
  have h2νt_pos : 0 < 2 * ν * (t : ℝ) := by positivity
  have hpt : ∀ k : Mode,
      eigenvalue k ^ s * ‖(heatSemigroup ν β (le_of_lt hν) t u).val k‖ ^ 2 ≤
        C * (2 * ν * (t : ℝ)) ^ (-p) * ‖u.val k‖ ^ 2 := by
    intro k
    rw [heatSemigroup_apply_mode, norm_smul, Complex.norm_real,
      Real.norm_of_nonneg (le_of_lt (Real.exp_pos _)), mul_pow, ← Real.exp_nat_mul]
    have hexp_eq : (2 : ℕ) * (-ν * eigenvalue k ^ β * (t : ℝ)) = -(2 * ν * (t : ℝ) * eigenvalue k ^ β) := by
      push_cast; ring
    rw [hexp_eq]
    set x : ℝ := 2 * ν * (t : ℝ) * eigenvalue k ^ β
    have hx_nn : 0 ≤ x := mul_nonneg (le_of_lt h2νt_pos) (Real.rpow_nonneg (eigenvalue_nonneg k) β)
    have hpeak := rpow_mul_exp_neg_le_nonneg hp_nn hx_nn
    have hxp : x ^ p = (2 * ν * (t : ℝ)) ^ p * eigenvalue k ^ s := by
      dsimp only [x]
      rw [Real.mul_rpow (le_of_lt h2νt_pos) (Real.rpow_nonneg (eigenvalue_nonneg k) β),
        ← Real.rpow_mul (eigenvalue_nonneg k)]
      have hβp : β * p = s := mul_div_cancel₀ s (ne_of_gt hβ)
      rw [hβp]
    have hbound : eigenvalue k ^ s * Real.exp (-x) ≤ C * (2 * ν * (t : ℝ)) ^ (-p) := by
      have hpos : 0 < (2 * ν * (t : ℝ)) ^ p := Real.rpow_pos_of_pos h2νt_pos p
      have hmul : (2 * ν * (t : ℝ)) ^ p * (eigenvalue k ^ s * Real.exp (-x)) ≤ C := by
        calc (2 * ν * (t : ℝ)) ^ p * (eigenvalue k ^ s * Real.exp (-x))
            = x ^ p * Real.exp (-x) := by rw [hxp]; ring
          _ ≤ C := hpeak
      calc eigenvalue k ^ s * Real.exp (-x)
          ≤ C / (2 * ν * (t : ℝ)) ^ p := (le_div_iff₀' hpos).mpr hmul
        _ = C * (2 * ν * (t : ℝ)) ^ (-p) := by
            rw [div_eq_mul_inv, ← Real.rpow_neg (le_of_lt h2νt_pos)]
    calc eigenvalue k ^ s * (Real.exp (-x) * ‖u.val k‖ ^ 2)
        = (eigenvalue k ^ s * Real.exp (-x)) * ‖u.val k‖ ^ 2 := by ring
      _ ≤ (C * (2 * ν * (t : ℝ)) ^ (-p)) * ‖u.val k‖ ^ 2 :=
          mul_le_mul_of_nonneg_right hbound (sq_nonneg _)
  have hsum : HasSobolev s (heatSemigroup ν β (le_of_lt hν) t u) :=
    Summable.of_nonneg_of_le
      (fun k => mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg k) s) (sq_nonneg _))
      hpt ((vel_summable_norm_sq u).mul_left _)
  refine ⟨hsum, ?_⟩
  have hsq : sobolevSq s (heatSemigroup ν β (le_of_lt hν) t u) ≤
      C * (2 * ν * (t : ℝ)) ^ (-p) * ‖u‖ ^ 2 := by
    unfold sobolevSq
    rw [vel_norm_sq, ← tsum_mul_left]
    exact hsum.tsum_le_tsum hpt ((vel_summable_norm_sq u).mul_left _)
  have hrhs_sq : (Real.sqrt C * (2 * ν * (t : ℝ)) ^ (-s / (2 * β)) * ‖u‖) ^ 2 =
      C * (2 * ν * (t : ℝ)) ^ (-p) * ‖u‖ ^ 2 := by
    rw [mul_pow, mul_pow, Real.sq_sqrt hC_nn, ← Real.rpow_natCast ((2 * ν * (t : ℝ)) ^ (-s / (2 * β))) 2,
      ← Real.rpow_mul (le_of_lt h2νt_pos)]
    congr 2; dsimp only [p]; push_cast; field_simp
  have hle : sobolevNorm s (heatSemigroup ν β (le_of_lt hν) t u) ^ 2 ≤
      (Real.sqrt C * (2 * ν * (t : ℝ)) ^ (-s / (2 * β)) * ‖u‖) ^ 2 := by
    rw [sobolevNorm_sq, hrhs_sq]; exact hsq
  exact le_trans (le_abs_self _) (abs_le_of_sq_le_sq hle (by positivity))

/-- Heat semigroup does not increase any Sobolev norm. -/
lemma heatSemigroup_sobolev_le {ν β s : ℝ} (hν : 0 ≤ ν) (t : ℝ≥0) {u : Velocity}
    (hu : HasSobolev s u) :
    HasSobolev s (heatSemigroup ν β hν t u) ∧
    sobolevSq s (heatSemigroup ν β hν t u) ≤ sobolevSq s u := by
  have hpt : ∀ k : Mode,
      eigenvalue k ^ s * ‖(heatSemigroup ν β hν t u).val k‖ ^ 2 ≤
        eigenvalue k ^ s * ‖u.val k‖ ^ 2 := by
    intro k
    rw [heatSemigroup_apply_mode, norm_smul, Complex.norm_real,
      Real.norm_of_nonneg (le_of_lt (Real.exp_pos _)), mul_pow]
    have hexp : Real.exp (-ν * eigenvalue k ^ β * (t : ℝ)) ≤ 1 :=
      Real.exp_le_one_iff.mpr (by
        have : 0 ≤ ν * eigenvalue k ^ β * (t : ℝ) :=
          mul_nonneg (mul_nonneg hν (Real.rpow_nonneg (eigenvalue_nonneg k) β)) t.coe_nonneg
        linarith)
    have hsq1 : Real.exp (-ν * eigenvalue k ^ β * (t : ℝ)) ^ 2 ≤ 1 := by
      nlinarith [Real.exp_pos (-ν * eigenvalue k ^ β * (t : ℝ))]
    refine mul_le_mul_of_nonneg_left ?_ (Real.rpow_nonneg (eigenvalue_nonneg k) s)
    nlinarith [sq_nonneg ‖u.val k‖]
  have hsum : HasSobolev s (heatSemigroup ν β hν t u) :=
    Summable.of_nonneg_of_le
      (fun k => mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg k) s) (sq_nonneg _))
      hpt hu
  exact ⟨hsum, hsum.tsum_le_tsum hpt hu⟩

/-- Closed-form Duhamel integral of time-independent forcing `f`:
`∫_0^t exp(-(t-s) λ_k) f_k ds = ((1 - exp(-λ_k t)) / λ_k) f_k`. -/
def duhamelForce (ν β : ℝ) (hν : 0 < ν) (hβ : 0 ≤ β) (f : Velocity) (t : ℝ≥0) : Velocity :=
  mkVelocity
    (fun k => if k = 0 then 0 else
      (((1 - Real.exp (-ν * eigenvalue k ^ β * (t : ℝ))) / (ν * eigenvalue k ^ β) : ℝ) : ℂ) • f.val k)
    (by
      refine Summable.of_nonneg_of_le (fun _ => sq_nonneg _) (fun k => ?_)
        ((vel_summable_norm_sq f).mul_left (1 / ν ^ 2))
      by_cases hk : k = 0
      · simp [hk]; positivity
      · rw [if_neg hk, norm_smul, Complex.norm_real, mul_pow]
        have hlam_ge : ν ≤ ν * eigenvalue k ^ β :=
          le_mul_of_one_le_right (le_of_lt hν) (Real.one_le_rpow (eigenvalue_ge_one hk) hβ)
        have hlam_pos : 0 < ν * eigenvalue k ^ β := lt_of_lt_of_le hν hlam_ge
        have hnum_nn : 0 ≤ 1 - Real.exp (-ν * eigenvalue k ^ β * (t : ℝ)) := by
          have : Real.exp (-ν * eigenvalue k ^ β * (t : ℝ)) ≤ 1 :=
            Real.exp_le_one_iff.mpr (by
              have : 0 ≤ ν * eigenvalue k ^ β * (t : ℝ) := by positivity
              linarith)
          linarith
        have hnum_le : 1 - Real.exp (-ν * eigenvalue k ^ β * (t : ℝ)) ≤ 1 := by
          linarith [Real.exp_pos (-ν * eigenvalue k ^ β * (t : ℝ))]
        have hfrac : ‖(1 - Real.exp (-ν * eigenvalue k ^ β * (t : ℝ))) / (ν * eigenvalue k ^ β)‖ ≤ 1 / ν := by
          rw [Real.norm_of_nonneg (div_nonneg hnum_nn (le_of_lt hlam_pos))]
          exact div_le_div₀ zero_le_one hnum_le hν hlam_ge
        have hsq : ‖(1 - Real.exp (-ν * eigenvalue k ^ β * (t : ℝ))) / (ν * eigenvalue k ^ β)‖ ^ 2 ≤ 1 / ν ^ 2 := by
          have := pow_le_pow_left₀ (norm_nonneg _) hfrac 2
          rwa [div_pow, one_pow] at this
        exact mul_le_mul_of_nonneg_right hsq (sq_nonneg _))
    (by simp)
    (by
      intro k j
      by_cases hk : k = 0
      · subst hk; simp
      · have hneg : -k ≠ 0 := neg_ne_zero.mpr hk
        rw [if_neg hneg, if_neg hk]
        change (((1 - Real.exp (-ν * eigenvalue (-k) ^ β * (t : ℝ))) / (ν * eigenvalue (-k) ^ β) : ℝ) : ℂ) * f.val (-k) j =
          star ((((1 - Real.exp (-ν * eigenvalue k ^ β * (t : ℝ))) / (ν * eigenvalue k ^ β) : ℝ) : ℂ) * f.val k j)
        rw [eigenvalue_neg, f.prop.2.1 k j, star_mul', Complex.star_def, Complex.conj_ofReal])
    (by
      intro k
      by_cases hk : k = 0
      · simp [hk, modeDot]
      · rw [if_neg hk]
        have hdiv := f.prop.2.2 k
        unfold modeDot at hdiv ⊢
        change (k.1 : ℂ) * ((((1 - Real.exp (-ν * eigenvalue k ^ β * (t : ℝ))) / (ν * eigenvalue k ^ β) : ℝ) : ℂ) * f.val k 0) +
          (k.2 : ℂ) * ((((1 - Real.exp (-ν * eigenvalue k ^ β * (t : ℝ))) / (ν * eigenvalue k ^ β) : ℝ) : ℂ) * f.val k 1) = 0
        linear_combination (((1 - Real.exp (-ν * eigenvalue k ^ β * (t : ℝ))) / (ν * eigenvalue k ^ β) : ℝ) : ℂ) * hdiv)

lemma duhamelForce_apply_mode {ν β : ℝ} (hν : 0 < ν) (hβ : 0 ≤ β) (f : Velocity) (t : ℝ≥0) (k : Mode) :
    (duhamelForce ν β hν hβ f t).val k =
      if k = 0 then 0 else
        (((1 - Real.exp (-ν * eigenvalue k ^ β * (t : ℝ))) / (ν * eigenvalue k ^ β) : ℝ) : ℂ) • f.val k := rfl

lemma duhamelForce_zero {ν β : ℝ} (hν : 0 < ν) (hβ : 0 ≤ β) (f : Velocity) :
    duhamelForce ν β hν hβ f 0 = 0 := by
  apply vel_ext_mode; intro k
  rw [duhamelForce_apply_mode]; split_ifs <;> simp

lemma duhamelForce_mode_eq_integral {ν β : ℝ} (hν : 0 < ν) (hβ : 0 ≤ β) (f : Velocity) (t : ℝ≥0)
    (k : Mode) (j : Fin 2) :
    (duhamelForce ν β hν hβ f t).val k j =
      ∫ s in (0 : ℝ)..(t : ℝ), (Real.exp (-ν * eigenvalue k ^ β * ((t : ℝ) - s)) : ℂ) * f.val k j := by
  by_cases hk : k = 0
  · subst hk
    rw [duhamelForce_apply_mode, if_pos rfl]
    simp [f.prop.1]
  · rw [duhamelForce_apply_mode, if_neg hk]
    set lam : ℝ := ν * eigenvalue k ^ β
    have hlam_pos : 0 < lam := mul_pos hν (Real.rpow_pos_of_pos (eigenvalue_pos hk) β)
    have hneg_lam : -ν * eigenvalue k ^ β = -lam := by dsimp only [lam]; ring
    rw [hneg_lam]
    change (((1 - Real.exp (-lam * (t : ℝ))) / lam : ℝ) : ℂ) * f.val k j =
      ∫ s in (0 : ℝ)..(t : ℝ), (Real.exp (-lam * ((t : ℝ) - s)) : ℂ) * f.val k j
    rw [intervalIntegral.integral_mul_const]
    congr 1
    have hftc : ∫ s in (0 : ℝ)..(t : ℝ), (Real.exp (-lam * ((t : ℝ) - s)) : ℂ) =
        (((1 - Real.exp (-lam * (t : ℝ))) / lam : ℝ) : ℂ) := by
      have hd : ∀ s ∈ Set.uIcc (0 : ℝ) (t : ℝ),
          HasDerivAt (fun x : ℝ => ((Real.exp (-lam * ((t : ℝ) - x)) / lam : ℝ) : ℂ))
            (Real.exp (-lam * ((t : ℝ) - s)) : ℂ) s := by
        intro s _
        have h1 : HasDerivAt (fun x : ℝ => -lam * ((t : ℝ) - x)) lam s :=
          (((hasDerivAt_const s (t : ℝ)).sub (hasDerivAt_id s)).const_mul (-lam)).congr_deriv (by ring)
        have h2 : HasDerivAt (fun x : ℝ => Real.exp (-lam * ((t : ℝ) - x)) / lam)
            (Real.exp (-lam * ((t : ℝ) - s))) s :=
          ((h1.exp).div_const lam).congr_deriv (mul_div_cancel_right₀ _ (ne_of_gt hlam_pos))
        exact h2.ofReal_comp
      have hcont : Continuous (fun s : ℝ => (Real.exp (-lam * ((t : ℝ) - s)) : ℂ)) :=
        Complex.continuous_ofReal.comp
          (Real.continuous_exp.comp (continuous_const.mul (continuous_const.sub continuous_id)))
      have hres := intervalIntegral.integral_eq_sub_of_hasDerivAt hd (hcont.intervalIntegrable 0 (t : ℝ))
      rw [hres]
      simp only [sub_self, mul_zero, Real.exp_zero, sub_zero]
      push_cast; ring
    rw [hftc]

/-- `duhamelForce` gains `2β` derivatives on top of any `HasSobolev s f`! -/
lemma duhamelForce_sobolev {ν β s : ℝ} (hν : 0 < ν) (hβ : 0 ≤ β) {f : Velocity}
    (hf : HasSobolev s f) (t : ℝ≥0) :
    HasSobolev (s + 2 * β) (duhamelForce ν β hν hβ f t) ∧
    sobolevSq (s + 2 * β) (duhamelForce ν β hν hβ f t) ≤ (1 / ν ^ 2) * sobolevSq s f := by
  have hpt : ∀ k : Mode,
      eigenvalue k ^ (s + 2 * β) * ‖(duhamelForce ν β hν hβ f t).val k‖ ^ 2 ≤
        (1 / ν ^ 2) * (eigenvalue k ^ s * ‖f.val k‖ ^ 2) := by
    intro k
    by_cases hk : k = 0
    · subst hk; rw [duhamelForce_apply_mode, if_pos rfl]; simp [f.prop.1]
    · rw [duhamelForce_apply_mode, if_neg hk, norm_smul, Complex.norm_real, mul_pow]
      have heig_pos : 0 < eigenvalue k := eigenvalue_pos hk
      have hlam_pos : 0 < ν * eigenvalue k ^ β := mul_pos hν (Real.rpow_pos_of_pos heig_pos β)
      have hnum_nn : 0 ≤ 1 - Real.exp (-ν * eigenvalue k ^ β * (t : ℝ)) := by
        have : Real.exp (-ν * eigenvalue k ^ β * (t : ℝ)) ≤ 1 :=
          Real.exp_le_one_iff.mpr (by
            have h0 : 0 ≤ ν * eigenvalue k ^ β * (t : ℝ) := mul_nonneg (le_of_lt hlam_pos) t.coe_nonneg
            linarith)
        linarith
      have hnum_le : 1 - Real.exp (-ν * eigenvalue k ^ β * (t : ℝ)) ≤ 1 := by
        linarith [Real.exp_pos (-ν * eigenvalue k ^ β * (t : ℝ))]
      have hfrac_sq : ‖(1 - Real.exp (-ν * eigenvalue k ^ β * (t : ℝ))) / (ν * eigenvalue k ^ β)‖ ^ 2 ≤
          1 / (ν ^ 2 * eigenvalue k ^ (2 * β)) := by
        rw [Real.norm_of_nonneg (div_nonneg hnum_nn (le_of_lt hlam_pos)), div_pow]
        have h1 : (1 - Real.exp (-ν * eigenvalue k ^ β * (t : ℝ))) ^ 2 ≤ 1 := by nlinarith
        have h2 : (ν * eigenvalue k ^ β) ^ 2 = ν ^ 2 * eigenvalue k ^ (2 * β) := by
          rw [mul_pow, ← Real.rpow_natCast (eigenvalue k ^ β) 2, ← Real.rpow_mul (le_of_lt heig_pos)]
          congr 2; push_cast; ring
        rw [h2]
        exact div_le_div_of_nonneg_right h1 (by positivity)
      have hpow_add : eigenvalue k ^ (s + 2 * β) = eigenvalue k ^ s * eigenvalue k ^ (2 * β) :=
        Real.rpow_add heig_pos s (2 * β)
      calc eigenvalue k ^ (s + 2 * β) *
            (‖(1 - Real.exp (-ν * eigenvalue k ^ β * (t : ℝ))) / (ν * eigenvalue k ^ β)‖ ^ 2 * ‖f.val k‖ ^ 2)
          ≤ eigenvalue k ^ (s + 2 * β) * ((1 / (ν ^ 2 * eigenvalue k ^ (2 * β))) * ‖f.val k‖ ^ 2) :=
            mul_le_mul_of_nonneg_left (mul_le_mul_of_nonneg_right hfrac_sq (sq_nonneg _))
              (Real.rpow_nonneg (le_of_lt heig_pos) _)
        _ = (1 / ν ^ 2) * (eigenvalue k ^ s * ‖f.val k‖ ^ 2) := by
            rw [hpow_add]
            have hne : eigenvalue k ^ (2 * β) ≠ 0 := ne_of_gt (Real.rpow_pos_of_pos heig_pos _)
            field_simp [hne, ne_of_gt hν]
  have hsum : HasSobolev (s + 2 * β) (duhamelForce ν β hν hβ f t) :=
    Summable.of_nonneg_of_le
      (fun k => mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg k) _) (sq_nonneg _))
      hpt (hf.mul_left _)
  refine ⟨hsum, ?_⟩
  unfold sobolevSq
  rw [← tsum_mul_left]
  exact hsum.tsum_le_tsum hpt (hf.mul_left _)

lemma duhamelForce_continuous {ν β : ℝ} (hν : 0 < ν) (hβ : 0 < β) (f : Velocity) :
    Continuous (duhamelForce ν β hν (le_of_lt hβ) f) := by
  have hf0 : HasSobolev 0 f := by
    unfold HasSobolev
    simpa only [Real.rpow_zero, one_mul] using vel_summable_norm_sq f
  refine continuous_of_mode_continuous_and_sobolev_bdd (s := 2 * β) (by positivity) ?_ ?_
  · intro k j
    by_cases hk : k = 0
    · simp only [duhamelForce_apply_mode, if_pos hk]; exact continuous_const
    · simp only [duhamelForce_apply_mode, if_neg hk]
      change Continuous (fun t : ℝ≥0 =>
        (((1 - Real.exp (-ν * eigenvalue k ^ β * (t : ℝ))) / (ν * eigenvalue k ^ β) : ℝ) : ℂ) * f.val k j)
      exact (Complex.continuous_ofReal.comp
        ((continuous_const.sub (Real.continuous_exp.comp
          (continuous_const.mul NNReal.continuous_coe))).div_const _)).mul continuous_const
  · intro _
    refine ⟨(1 / ν ^ 2) * sobolevSq 0 f, fun t _ => ?_⟩
    have h := duhamelForce_sobolev hν (le_of_lt hβ) hf0 t
    simpa only [zero_add] using h

lemma duhamelForce_norm_le {ν β : ℝ} (hν : 0 < ν) (hβ : 0 ≤ β) (f : Velocity) (t : ℝ≥0) :
    ‖duhamelForce ν β hν hβ f t‖ ≤ (t : ℝ) * ‖f‖ := by
  have hsq : ‖duhamelForce ν β hν hβ f t‖ ^ 2 ≤ ((t : ℝ) * ‖f‖) ^ 2 := by
    rw [vel_norm_sq, mul_pow, vel_norm_sq, ← tsum_mul_left]
    refine Summable.tsum_le_tsum (fun k => ?_)
      (vel_summable_norm_sq _) ((vel_summable_norm_sq f).mul_left _)
    by_cases hk : k = 0
    · subst hk; rw [duhamelForce_apply_mode, if_pos rfl]; simp [f.prop.1]
    · rw [duhamelForce_apply_mode, if_neg hk, norm_smul, Complex.norm_real, mul_pow]
      set lam : ℝ := ν * eigenvalue k ^ β
      have hlam_pos : 0 < lam := mul_pos hν (Real.rpow_pos_of_pos (eigenvalue_pos hk) β)
      have hneg_lam : -ν * eigenvalue k ^ β = -lam := by dsimp only [lam]; ring
      rw [hneg_lam]
      have hnum_nn : 0 ≤ 1 - Real.exp (-lam * (t : ℝ)) := by
        have : Real.exp (-lam * (t : ℝ)) ≤ 1 :=
          Real.exp_le_one_iff.mpr (by
            have h0 : 0 ≤ lam * (t : ℝ) := mul_nonneg (le_of_lt hlam_pos) t.coe_nonneg
            linarith)
        linarith
      have hnum_le : 1 - Real.exp (-lam * (t : ℝ)) ≤ lam * (t : ℝ) := by
        have := Real.add_one_le_exp (-lam * (t : ℝ))
        linarith
      have hfrac : ‖(1 - Real.exp (-lam * (t : ℝ))) / lam‖ ≤ (t : ℝ) := by
        rw [Real.norm_of_nonneg (div_nonneg hnum_nn (le_of_lt hlam_pos)), div_le_iff₀ hlam_pos]
        linarith
      exact mul_le_mul_of_nonneg_right (pow_le_pow_left₀ (norm_nonneg _) hfrac 2) (sq_nonneg _)
  exact le_trans (le_abs_self _) (abs_le_of_sq_le_sq hsq (by positivity))

/-- Core Sobolev estimate for general weighted Duhamel mode integrals via `finset_l2_integral_le`:
for `a = (γ + δ) / (2β) < 1`, if `g` has `HasSobolev σ (g s)` with `sobolevNorm σ (g s) ≤ M * s^{-b}`
(where `0 ≤ b < 1`) and `γ + δ - σ ≥ 0`, then the Duhamel vector
`k ↦ ∫_0^t exp(-(t-s) λ_k) (eigenvalue k)^{δ/2} g(s)_k ds`
satisfies `HasSobolev γ` with explicit `t^{1 - a - b}` bound! -/
lemma duhamel_weighted_sobolev_bound
    {ν β γ δ σ b M t : ℝ}
    (hν : 0 < ν) (hβ : 0 < β) (hγ_nn : 0 ≤ γ) (hδ_nn : 0 ≤ δ) (hgap_nn : 0 ≤ γ + δ - σ)
    (ha_lt : (γ + δ - σ) / (2 * β) < 1)
    (hb0 : 0 ≤ b) (hb1 : b < 1) (hM : 0 ≤ M) (ht : 0 < t)
    (g : ℝ → Velocity)
    (hg_int : ∀ k : Mode, ∀ j : Fin 2,
      IntervalIntegrable (fun s => (Real.exp (-ν * eigenvalue k ^ β * (t - s)) : ℂ) *
        ((eigenvalue k ^ (δ / 2) : ℝ) : ℂ) * (g s).val k j) volume 0 t)
    (hg_bdd : ∀ s ∈ Set.Ioo (0 : ℝ) t,
      HasSobolev σ (g s) ∧ sobolevNorm σ (g s) ≤ M * s ^ (-b)) :
    let coeff : Mode → FourierVector := fun k =>
      WithLp.toLp 2 (fun j : Fin 2 =>
        ∫ s in (0 : ℝ)..t, (Real.exp (-ν * eigenvalue k ^ β * (t - s)) : ℂ) *
          ((eigenvalue k ^ (δ / 2) : ℝ) : ℂ) * (g s).val k j)
    let p : ℝ := (γ + δ - σ) / β
    let a : ℝ := (γ + δ - σ) / (2 * β)
    let C_peak : ℝ := Real.sqrt (max 1 (p ^ p)) * (2 * ν) ^ (-a)
    let C_beta : ℝ := 2 ^ (a + b - 1) * (1 / (1 - a) + 1 / (1 - b))
    Summable (fun k : Mode => eigenvalue k ^ γ * ‖coeff k‖ ^ 2) ∧
    Real.sqrt (∑' k : Mode, eigenvalue k ^ γ * ‖coeff k‖ ^ 2) ≤
      C_peak * C_beta * M * t ^ (1 - a - b) := by
  intro coeff p a C_peak C_beta
  have hp_nn : 0 ≤ p := div_nonneg hgap_nn (le_of_lt hβ)
  have ha0 : 0 ≤ a := div_nonneg hgap_nn (by positivity)
  have hCpeak_nn : 0 ≤ C_peak := by positivity
  have hCbeta_nn : 0 ≤ C_beta := by
    dsimp only [C_beta]
    have h1 : 0 < 1 - a := by linarith
    have h2 : 0 < 1 - b := by linarith
    positivity
  have hR_nn : 0 ≤ C_peak * C_beta * M * t ^ (1 - a - b) := by positivity
  -- Bound every finite sum over F : Finset Mode using finset_l2_integral_le
  have hfin : ∀ F : Finset Mode,
      ∑ k ∈ F, eigenvalue k ^ γ * ‖coeff k‖ ^ 2 ≤ (C_peak * C_beta * M * t ^ (1 - a - b)) ^ 2 := by
    intro F
    let φ : Mode → Fin 2 → ℝ → ℂ := fun k j s =>
      ((eigenvalue k ^ (γ / 2) : ℝ) : ℂ) *
        ((Real.exp (-ν * eigenvalue k ^ β * (t - s)) : ℂ) *
          ((eigenvalue k ^ (δ / 2) : ℝ) : ℂ) * (g s).val k j)
    have hφ_int : ∀ k ∈ F, ∀ j : Fin 2, IntervalIntegrable (φ k j) volume 0 t := fun k _ j =>
      (hg_int k j).const_mul _
    have hbeta := integral_beta_bound ha0 ha_lt hb0 hb1 ht
    let B : ℝ → ℝ := fun s => C_peak * M * ((t - s) ^ (-a) * s ^ (-b))
    have hB_int : IntervalIntegrable B volume 0 t := hbeta.1.const_mul _
    have hB_nn : ∀ s ∈ Set.Ioo (0 : ℝ) t, 0 ≤ B s := fun s hs => by
      dsimp only [B]
      have : 0 ≤ (t - s) ^ (-a) := Real.rpow_nonneg (by linarith [hs.2]) _
      have : 0 ≤ s ^ (-b) := Real.rpow_nonneg (le_of_lt hs.1) _
      positivity
    have hpt : ∀ s ∈ Set.Ioo (0 : ℝ) t,
        Real.sqrt (∑ k ∈ F, ∑ j : Fin 2, ‖φ k j s‖ ^ 2) ≤ B s := by
      intro s hs
      have hts_pos : 0 < t - s := by linarith [hs.2]
      have h2νts_pos : 0 < 2 * ν * (t - s) := by positivity
      have hsq_le : ∑ k ∈ F, ∑ j : Fin 2, ‖φ k j s‖ ^ 2 ≤ (B s) ^ 2 := by
        have hterm : ∀ k ∈ F, ∑ j : Fin 2, ‖φ k j s‖ ^ 2 ≤
            (C_peak * (t - s) ^ (-a)) ^ 2 * (eigenvalue k ^ σ * ‖(g s).val k‖ ^ 2) := by
          intro k _
          by_cases hk : k = 0
          · subst hk
            have hg0 : (g s).val 0 = 0 := (g s).prop.1
            have h0 : ∀ j : Fin 2, φ 0 j s = 0 := fun j => by
              dsimp [φ]; rw [hg0]; simp
            simp [h0, hg0]
          · have heig_pos : 0 < eigenvalue k := eigenvalue_pos hk
            have hsum_j : ∑ j : Fin 2, ‖φ k j s‖ ^ 2 =
                eigenvalue k ^ (γ + δ) * Real.exp (-(2 * ν * (t - s) * eigenvalue k ^ β)) * ‖(g s).val k‖ ^ 2 := by
              rw [Fin.sum_univ_two, fourierVec_norm_sq]
              have hc : ∀ j : Fin 2, ‖φ k j s‖ ^ 2 =
                  eigenvalue k ^ (γ + δ) * Real.exp (-(2 * ν * (t - s) * eigenvalue k ^ β)) *
                    ‖(g s).val k j‖ ^ 2 := by
                intro j
                dsimp [φ]
                rw [norm_mul, norm_mul, norm_mul, Complex.norm_real, Complex.norm_real, Complex.norm_real,
                  Real.norm_of_nonneg (Real.rpow_nonneg (le_of_lt heig_pos) _),
                  Real.norm_of_nonneg (le_of_lt (Real.exp_pos _)),
                  Real.norm_of_nonneg (Real.rpow_nonneg (le_of_lt heig_pos) _),
                  mul_pow, mul_pow, mul_pow, ← Real.exp_nat_mul]
                have hp1 : (eigenvalue k ^ (γ / 2)) ^ 2 = eigenvalue k ^ γ := by
                  rw [← Real.rpow_natCast _ 2, ← Real.rpow_mul (le_of_lt heig_pos)]
                  congr 1; push_cast; ring
                have hp2 : (eigenvalue k ^ (δ / 2)) ^ 2 = eigenvalue k ^ δ := by
                  rw [← Real.rpow_natCast _ 2, ← Real.rpow_mul (le_of_lt heig_pos)]
                  congr 1; push_cast; ring
                have hexp : (2 : ℕ) * (-ν * eigenvalue k ^ β * (t - s)) =
                    -(2 * ν * (t - s) * eigenvalue k ^ β) := by push_cast; ring
                rw [hp1, hp2, hexp]
                calc eigenvalue k ^ γ * (Real.exp (-(2 * ν * (t - s) * eigenvalue k ^ β)) *
                      eigenvalue k ^ δ * ‖(g s).val k j‖ ^ 2)
                    = (eigenvalue k ^ γ * eigenvalue k ^ δ) *
                        Real.exp (-(2 * ν * (t - s) * eigenvalue k ^ β)) * ‖(g s).val k j‖ ^ 2 := by ring
                  _ = eigenvalue k ^ (γ + δ) *
                        Real.exp (-(2 * ν * (t - s) * eigenvalue k ^ β)) * ‖(g s).val k j‖ ^ 2 := by
                      rw [Real.rpow_add heig_pos]
              rw [hc 0, hc 1]; ring
            rw [hsum_j]
            set x : ℝ := 2 * ν * (t - s) * eigenvalue k ^ β
            have hpeak := rpow_mul_exp_neg_le_nonneg hp_nn (by positivity : 0 ≤ x)
            have hxp : x ^ p = (2 * ν * (t - s)) ^ p * eigenvalue k ^ (γ + δ - σ) := by
              dsimp only [x]
              rw [Real.mul_rpow (le_of_lt h2νts_pos) (Real.rpow_nonneg (le_of_lt heig_pos) β),
                ← Real.rpow_mul (le_of_lt heig_pos)]
              have hβp : β * p = γ + δ - σ := mul_div_cancel₀ _ (ne_of_gt hβ)
              rw [hβp]
            have hbound_k : eigenvalue k ^ (γ + δ - σ) * Real.exp (-x) ≤
                (C_peak * (t - s) ^ (-a)) ^ 2 := by
              have hpos : 0 < (2 * ν * (t - s)) ^ p := Real.rpow_pos_of_pos h2νts_pos p
              have hmul : (2 * ν * (t - s)) ^ p * (eigenvalue k ^ (γ + δ - σ) * Real.exp (-x)) ≤
                  max 1 (p ^ p) := by
                calc (2 * ν * (t - s)) ^ p * (eigenvalue k ^ (γ + δ - σ) * Real.exp (-x))
                    = x ^ p * Real.exp (-x) := by rw [hxp]; ring
                  _ ≤ max 1 (p ^ p) := hpeak
              have hdiv : eigenvalue k ^ (γ + δ - σ) * Real.exp (-x) ≤
                  max 1 (p ^ p) * (2 * ν * (t - s)) ^ (-p) := by
                calc eigenvalue k ^ (γ + δ - σ) * Real.exp (-x)
                    ≤ max 1 (p ^ p) / (2 * ν * (t - s)) ^ p := (le_div_iff₀' hpos).mpr hmul
                  _ = max 1 (p ^ p) * (2 * ν * (t - s)) ^ (-p) := by
                      rw [div_eq_mul_inv, ← Real.rpow_neg (le_of_lt h2νts_pos)]
              have hCsq : (C_peak * (t - s) ^ (-a)) ^ 2 =
                  max 1 (p ^ p) * (2 * ν * (t - s)) ^ (-p) := by
                dsimp only [C_peak]
                rw [mul_pow, mul_pow, Real.sq_sqrt (le_trans zero_le_one (le_max_left _ _)),
                  ← Real.rpow_natCast ((2 * ν) ^ (-a)) 2, ← Real.rpow_mul (by positivity),
                  ← Real.rpow_natCast ((t - s) ^ (-a)) 2, ← Real.rpow_mul (le_of_lt hts_pos)]
                have ha2 : -a * (2 : ℕ) = -p := by dsimp only [a, p]; push_cast; field_simp
                rw [ha2, mul_assoc, ← Real.mul_rpow (by positivity) (le_of_lt hts_pos)]
              rw [hCsq]; exact hdiv
            have hpow_split : eigenvalue k ^ (γ + δ) = eigenvalue k ^ (γ + δ - σ) * eigenvalue k ^ σ := by
              rw [← Real.rpow_add heig_pos]; congr 1; ring
            rw [hpow_split]
            calc eigenvalue k ^ (γ + δ - σ) * eigenvalue k ^ σ * Real.exp (-x) * ‖(g s).val k‖ ^ 2
                = (eigenvalue k ^ (γ + δ - σ) * Real.exp (-x)) * (eigenvalue k ^ σ * ‖(g s).val k‖ ^ 2) := by ring
              _ ≤ (C_peak * (t - s) ^ (-a)) ^ 2 * (eigenvalue k ^ σ * ‖(g s).val k‖ ^ 2) :=
                  mul_le_mul_of_nonneg_right hbound_k (by positivity)
        calc ∑ k ∈ F, ∑ j : Fin 2, ‖φ k j s‖ ^ 2
            ≤ ∑ k ∈ F, (C_peak * (t - s) ^ (-a)) ^ 2 * (eigenvalue k ^ σ * ‖(g s).val k‖ ^ 2) :=
              Finset.sum_le_sum hterm
          _ = (C_peak * (t - s) ^ (-a)) ^ 2 * ∑ k ∈ F, eigenvalue k ^ σ * ‖(g s).val k‖ ^ 2 := by
              rw [← Finset.mul_sum]
          _ ≤ (C_peak * (t - s) ^ (-a)) ^ 2 * sobolevSq σ (g s) := by
              refine mul_le_mul_of_nonneg_left ?_ (sq_nonneg _)
              exact Summable.sum_le_tsum F (fun k _ => mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg k) σ) (sq_nonneg _))
                (hg_bdd s hs).1
          _ ≤ (C_peak * (t - s) ^ (-a)) ^ 2 * (M * s ^ (-b)) ^ 2 := by
              refine mul_le_mul_of_nonneg_left ?_ (sq_nonneg _)
              rw [← sobolevNorm_sq]
              exact pow_le_pow_left₀ (sobolevNorm_nonneg _ _) (hg_bdd s hs).2 2
          _ = (B s) ^ 2 := by dsimp only [B]; ring
      exact Real.sqrt_le_iff.mpr ⟨hB_nn s hs, hsq_le⟩
    have hmink := finset_l2_integral_le (le_of_lt ht) φ B hφ_int hB_int hB_nn hpt
    have hlhs_eq : ∑ k ∈ F, eigenvalue k ^ γ * ‖coeff k‖ ^ 2 =
        ∑ k ∈ F, ∑ j : Fin 2, ‖∫ s in (0 : ℝ)..t, φ k j s‖ ^ 2 := by
      refine Finset.sum_congr rfl fun k _ => ?_
      rw [fourierVec_norm_sq, Fin.sum_univ_two]
      have hcoord : ∀ j : Fin 2, ‖∫ s in (0 : ℝ)..t, φ k j s‖ ^ 2 =
          eigenvalue k ^ γ * ‖coeff k j‖ ^ 2 := by
        intro j
        have heq : ∫ s in (0 : ℝ)..t, φ k j s = ((eigenvalue k ^ (γ / 2) : ℝ) : ℂ) * coeff k j := by
          dsimp [φ, coeff]
          exact intervalIntegral.integral_const_mul _ _
        rw [heq, norm_mul, Complex.norm_real, Real.norm_of_nonneg (Real.rpow_nonneg (eigenvalue_nonneg k) _),
          mul_pow, ← Real.rpow_natCast (eigenvalue k ^ (γ / 2)) 2,
          ← Real.rpow_mul (eigenvalue_nonneg k)]
        congr 2; push_cast; ring
      rw [hcoord 0, hcoord 1]; ring
    have hint_le : ∫ s in (0 : ℝ)..t, B s ≤ C_peak * C_beta * M * t ^ (1 - a - b) := by
      dsimp only [B]
      rw [intervalIntegral.integral_const_mul]
      calc C_peak * M * ∫ s in (0 : ℝ)..t, (t - s) ^ (-a) * s ^ (-b)
          ≤ C_peak * M * (C_beta * t ^ (1 - a - b)) :=
            mul_le_mul_of_nonneg_left hbeta.2 (by positivity)
        _ = C_peak * C_beta * M * t ^ (1 - a - b) := by ring
    have hsqrt_le : Real.sqrt (∑ k ∈ F, eigenvalue k ^ γ * ‖coeff k‖ ^ 2) ≤
        C_peak * C_beta * M * t ^ (1 - a - b) := by
      rw [hlhs_eq]; exact le_trans hmink hint_le
    exact (Real.sqrt_le_iff.mp hsqrt_le).2
  have hsum : Summable (fun k : Mode => eigenvalue k ^ γ * ‖coeff k‖ ^ 2) :=
    summable_of_sum_le (fun k => mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg k) γ) (sq_nonneg _)) hfin
  refine ⟨hsum, ?_⟩
  exact Real.sqrt_le_iff.mpr ⟨hR_nn, hsum.tsum_le_of_sum_le hfin⟩

/-- Mode-by-mode Duhamel operator `duhamelSqrt ν β g t = ∫_0^t e^{-(t-s) ν A^β} A^{1/2} g(s) ds`
for a continuous curve `g : ℝ≥0 → Velocity`. -/
def duhamelSqrt (ν β : ℝ) (hν : 0 < ν) (hβ : 1 < β)
    (g : ℝ≥0 → Velocity) (hg : Continuous g) (t : ℝ≥0) : Velocity :=
  let coeff : Mode → FourierVector := fun k =>
    WithLp.toLp 2 (fun j : Fin 2 =>
      ∫ s in (0 : ℝ)..(t : ℝ), (Real.exp (-ν * eigenvalue k ^ β * ((t : ℝ) - s)) : ℂ) *
        (Real.sqrt (eigenvalue k) : ℂ) * (g s.toNNReal).val k j)
  mkVelocity coeff
    (by
      rcases eq_or_lt_of_le (NNReal.coe_nonneg t) with ht0 | htpos
      · have hzero : ∀ k : Mode, ‖coeff k‖ ^ 2 = 0 := fun k => by
          rw [fourierVec_norm_sq]; dsimp [coeff]; rw [← ht0]; simp
        simp_rw [hzero]; exact summable_zero
      · have hg_comp : Continuous (fun s : ℝ => g s.toNNReal) := hg.comp continuous_real_toNNReal
        have hcomp : IsCompact (Set.Icc (0 : ℝ) (t : ℝ)) := isCompact_Icc
        obtain ⟨M, hM⟩ : ∃ M : ℝ, 0 ≤ M ∧ ∀ s ∈ Set.Icc (0 : ℝ) (t : ℝ), ‖g s.toNNReal‖ ≤ M := by
          obtain ⟨s_max, _, hmax⟩ := hcomp.exists_isMaxOn ⟨0, le_rfl, le_of_lt htpos⟩
            hg_comp.norm.continuousOn
          exact ⟨‖g s_max.toNNReal‖, norm_nonneg _, fun s hs => hmax hs⟩
        have hsqrt_eq : ∀ k : Mode, (eigenvalue k ^ ((1 : ℝ) / 2) : ℝ) = Real.sqrt (eigenvalue k) := fun k =>
          (Real.sqrt_eq_rpow (eigenvalue k)).symm
        have hbound := duhamel_weighted_sobolev_bound
          (ν := ν) (β := β) (γ := 0) (δ := 1) (σ := 0) (b := 0) (M := M) (t := (t : ℝ))
          hν (by linarith) le_rfl zero_le_one (by norm_num)
          (by rw [div_lt_one (by positivity)]; linarith)
          le_rfl zero_lt_one hM.1 htpos (fun s => g s.toNNReal)
          (fun k j => ((Complex.continuous_ofReal.comp
            (Real.continuous_exp.comp (continuous_const.mul (continuous_const.sub continuous_id)))).mul
            continuous_const |>.mul ((continuous_vel_coord k j).comp hg_comp)).intervalIntegrable 0 (t : ℝ))
          (fun s hs => by
            refine ⟨by unfold HasSobolev; simpa only [Real.rpow_zero, one_mul] using vel_summable_norm_sq _, ?_⟩
            have h0 : sobolevNorm 0 (g s.toNNReal) = ‖g s.toNNReal‖ := by
              unfold sobolevNorm sobolevSq
              simp only [Real.rpow_zero, one_mul, ← vel_norm_sq, Real.sqrt_sq (norm_nonneg _)]
            rw [h0, neg_zero, Real.rpow_zero, mul_one]
            exact hM.2 s ⟨le_of_lt hs.1, le_of_lt hs.2⟩)
        simpa only [Real.rpow_zero, one_mul, hsqrt_eq] using hbound.1)
    (by
      apply PiLp.ext; intro j
      change (∫ s in (0 : ℝ)..(t : ℝ), (Real.exp (-ν * eigenvalue 0 ^ β * ((t : ℝ) - s)) : ℂ) *
        (Real.sqrt (eigenvalue 0) : ℂ) * (g s.toNNReal).val 0 j) = 0
      simp [eigenvalue_zero])
    (by
      intro k j
      have hcont_g : Continuous (fun s : ℝ => (g s.toNNReal).val k j) :=
        (continuous_vel_coord k j).comp (hg.comp continuous_real_toNNReal)
      have hint : IntervalIntegrable (fun s : ℝ =>
          (Real.exp (-ν * eigenvalue k ^ β * ((t : ℝ) - s)) : ℂ) *
            (Real.sqrt (eigenvalue k) : ℂ) * (g s.toNNReal).val k j) volume 0 (t : ℝ) :=
        (((Complex.continuous_ofReal.comp
          (Real.continuous_exp.comp (continuous_const.mul (continuous_const.sub continuous_id)))).mul
          continuous_const).mul hcont_g).intervalIntegrable 0 (t : ℝ)
      have hconj := (Complex.conjCLE : ℂ →L[ℝ] ℂ).intervalIntegral_comp_comm hint
      change (∫ s in (0 : ℝ)..(t : ℝ), (Real.exp (-ν * eigenvalue (-k) ^ β * ((t : ℝ) - s)) : ℂ) *
        (Real.sqrt (eigenvalue (-k)) : ℂ) * (g s.toNNReal).val (-k) j) =
        star (∫ s in (0 : ℝ)..(t : ℝ), (Real.exp (-ν * eigenvalue k ^ β * ((t : ℝ) - s)) : ℂ) *
          (Real.sqrt (eigenvalue k) : ℂ) * (g s.toNNReal).val k j)
      have hstar : star (∫ s in (0 : ℝ)..(t : ℝ), (Real.exp (-ν * eigenvalue k ^ β * ((t : ℝ) - s)) : ℂ) *
            (Real.sqrt (eigenvalue k) : ℂ) * (g s.toNNReal).val k j) =
          ∫ s in (0 : ℝ)..(t : ℝ), star ((Real.exp (-ν * eigenvalue k ^ β * ((t : ℝ) - s)) : ℂ) *
            (Real.sqrt (eigenvalue k) : ℂ) * (g s.toNNReal).val k j) := by
        simpa [Complex.conjCLE_apply, Complex.star_def] using hconj.symm
      rw [hstar]
      refine intervalIntegral.integral_congr fun s _ => ?_
      rw [eigenvalue_neg, (g s.toNNReal).prop.2.1 k j, Complex.star_def, map_mul, map_mul,
        Complex.conj_ofReal, Complex.conj_ofReal])
    (by
      intro k
      have hint : ∀ j : Fin 2, IntervalIntegrable (fun s : ℝ =>
          (Real.exp (-ν * eigenvalue k ^ β * ((t : ℝ) - s)) : ℂ) *
            (Real.sqrt (eigenvalue k) : ℂ) * (g s.toNNReal).val k j) volume 0 (t : ℝ) := fun j =>
        (((Complex.continuous_ofReal.comp
          (Real.continuous_exp.comp (continuous_const.mul (continuous_const.sub continuous_id)))).mul
          continuous_const).mul ((continuous_vel_coord k j).comp (hg.comp continuous_real_toNNReal))).intervalIntegrable 0 (t : ℝ)
      unfold modeDot
      change (k.1 : ℂ) * (∫ s in (0 : ℝ)..(t : ℝ), _) + (k.2 : ℂ) * (∫ s in (0 : ℝ)..(t : ℝ), _) = 0
      rw [← intervalIntegral.integral_const_mul, ← intervalIntegral.integral_const_mul,
        ← intervalIntegral.integral_add ((hint 0).const_mul _) ((hint 1).const_mul _)]
      have hzero : ∀ s : ℝ,
          (k.1 : ℂ) * ((Real.exp (-ν * eigenvalue k ^ β * ((t : ℝ) - s)) : ℂ) *
            (Real.sqrt (eigenvalue k) : ℂ) * (g s.toNNReal).val k 0) +
          (k.2 : ℂ) * ((Real.exp (-ν * eigenvalue k ^ β * ((t : ℝ) - s)) : ℂ) *
            (Real.sqrt (eigenvalue k) : ℂ) * (g s.toNNReal).val k 1) = 0 := by
        intro s
        have hdiv := (g s.toNNReal).prop.2.2 k
        unfold modeDot at hdiv
        linear_combination (Real.exp (-ν * eigenvalue k ^ β * ((t : ℝ) - s)) : ℂ) *
          (Real.sqrt (eigenvalue k) : ℂ) * hdiv
      simp_rw [hzero]
      exact intervalIntegral.integral_zero)

lemma duhamelSqrt_apply_coord {ν β : ℝ} (hν : 0 < ν) (hβ : 1 < β)
    (g : ℝ≥0 → Velocity) (hg : Continuous g) (t : ℝ≥0) (k : Mode) (j : Fin 2) :
    (duhamelSqrt ν β hν hβ g hg t).val k j =
      ∫ s in (0 : ℝ)..(t : ℝ), (Real.exp (-ν * eigenvalue k ^ β * ((t : ℝ) - s)) : ℂ) *
        (Real.sqrt (eigenvalue k) : ℂ) * (g s.toNNReal).val k j := rfl

lemma duhamelSqrt_zero {ν β : ℝ} (hν : 0 < ν) (hβ : 1 < β)
    (g : ℝ≥0 → Velocity) (hg : Continuous g) :
    duhamelSqrt ν β hν hβ g hg 0 = 0 := by
  apply vel_ext; intro k j
  rw [duhamelSqrt_apply_coord]; simp

lemma duhamelSqrt_sub {ν β : ℝ} (hν : 0 < ν) (hβ : 1 < β)
    (g₁ g₂ : ℝ≥0 → Velocity) (hg₁ : Continuous g₁) (hg₂ : Continuous g₂) (t : ℝ≥0) :
    duhamelSqrt ν β hν hβ g₁ hg₁ t - duhamelSqrt ν β hν hβ g₂ hg₂ t =
      duhamelSqrt ν β hν hβ (fun s => g₁ s - g₂ s) (hg₁.sub hg₂) t := by
  apply vel_ext; intro k j
  change (duhamelSqrt ν β hν hβ g₁ hg₁ t).val k j - (duhamelSqrt ν β hν hβ g₂ hg₂ t).val k j =
    (duhamelSqrt ν β hν hβ (fun s => g₁ s - g₂ s) (hg₁.sub hg₂) t).val k j
  rw [duhamelSqrt_apply_coord, duhamelSqrt_apply_coord, duhamelSqrt_apply_coord]
  have hint : ∀ (g : ℝ≥0 → Velocity), Continuous g →
      IntervalIntegrable (fun s : ℝ => (Real.exp (-ν * eigenvalue k ^ β * ((t : ℝ) - s)) : ℂ) *
        (Real.sqrt (eigenvalue k) : ℂ) * (g s.toNNReal).val k j) volume 0 (t : ℝ) := fun g hg =>
    (((Complex.continuous_ofReal.comp
      (Real.continuous_exp.comp (continuous_const.mul (continuous_const.sub continuous_id)))).mul
      continuous_const).mul ((continuous_vel_coord k j).comp (hg.comp continuous_real_toNNReal))).intervalIntegrable 0 (t : ℝ)
  rw [← intervalIntegral.integral_sub (hint g₁ hg₁) (hint g₂ hg₂)]
  refine intervalIntegral.integral_congr fun s _ => ?_
  change _ - _ = _ * ((g₁ s.toNNReal).val k j - (g₂ s.toNNReal).val k j)
  ring

/-- Clean `L²` norm bound `‖duhamelSqrt g t‖ ≤ √(t / ν) * M` via 1D Cauchy-Schwarz! -/
lemma duhamelSqrt_norm_le {ν β M : ℝ} (hν : 0 < ν) (hβ : 1 < β) (hM : 0 ≤ M)
    {g : ℝ≥0 → Velocity} (hg : Continuous g) {t : ℝ≥0}
    (hg_bdd : ∀ s : ℝ≥0, s ≤ t → ‖g s‖ ≤ M) :
    ‖duhamelSqrt ν β hν hβ g hg t‖ ≤ Real.sqrt ((t : ℝ) / ν) * M := by
  have hsq : ‖duhamelSqrt ν β hν hβ g hg t‖ ^ 2 ≤ (Real.sqrt ((t : ℝ) / ν) * M) ^ 2 := by
    rw [mul_pow, Real.sq_sqrt (div_nonneg t.coe_nonneg (le_of_lt hν)), vel_norm_sq]
    refine (vel_summable_norm_sq _).tsum_le_of_sum_le fun F => ?_
    -- Bound ∑_{k ∈ F} ‖coeff k‖^2 via 1D Cauchy-Schwarz in time
    have hmode : ∀ k ∈ F, ‖(duhamelSqrt ν β hν hβ g hg t).val k‖ ^ 2 ≤
        (1 / ν) * ∫ s in (0 : ℝ)..(t : ℝ), ‖(g s.toNNReal).val k‖ ^ 2 := by
      intro k _
      by_cases hk : k = 0
      · subst hk
        rw [(duhamelSqrt ν β hν hβ g hg t).prop.1]
        have h0 : ∀ s : ℝ, ‖(g s.toNNReal).val 0‖ ^ 2 = 0 := fun s => by rw [(g s.toNNReal).prop.1]; simp
        simp [h0]
      · set lam : ℝ := ν * eigenvalue k ^ β
        have hlam_pos : 0 < lam := mul_pos hν (Real.rpow_pos_of_pos (eigenvalue_pos hk) β)
        have hlam_ge : ν * eigenvalue k ≤ lam := by
          dsimp only [lam]
          refine mul_le_mul_of_nonneg_left ?_ (le_of_lt hν)
          have := Real.rpow_le_rpow_of_exponent_le (eigenvalue_ge_one hk) (le_of_lt hβ)
          simpa only [Real.rpow_one] using this
        have hcoord : ∀ j : Fin 2, ‖(duhamelSqrt ν β hν hβ g hg t).val k j‖ ^ 2 ≤
            (1 / ν) * ∫ s in (0 : ℝ)..(t : ℝ), ‖(g s.toNNReal).val k j‖ ^ 2 := by
          intro j
          rw [duhamelSqrt_apply_coord]
          have hneg_lam : -ν * eigenvalue k ^ β = -lam := by dsimp only [lam]; ring
          rw [hneg_lam]
          have hcont_g : Continuous (fun s : ℝ => ‖(g s.toNNReal).val k j‖) :=
            ((continuous_vel_coord k j).comp (hg.comp continuous_real_toNNReal)).norm
          have hcont_e : Continuous (fun s : ℝ => Real.exp (-lam * ((t : ℝ) - s))) :=
            Real.continuous_exp.comp (continuous_const.mul (continuous_const.sub continuous_id))
          have hnorm_le : ‖∫ s in (0 : ℝ)..(t : ℝ), (Real.exp (-lam * ((t : ℝ) - s)) : ℂ) *
                (Real.sqrt (eigenvalue k) : ℂ) * (g s.toNNReal).val k j‖ ≤
              Real.sqrt (eigenvalue k) * ∫ s in (0 : ℝ)..(t : ℝ),
                Real.exp (-lam * ((t : ℝ) - s)) * ‖(g s.toNNReal).val k j‖ := by
            rw [← intervalIntegral.integral_const_mul]
            refine le_trans (intervalIntegral.norm_integral_le_integral_norm t.coe_nonneg) ?_
            refine le_of_eq (intervalIntegral.integral_congr fun s _ => ?_)
            rw [norm_mul, norm_mul, Complex.norm_real, Complex.norm_real,
              Real.norm_of_nonneg (le_of_lt (Real.exp_pos _)),
              Real.norm_of_nonneg (Real.sqrt_nonneg _)]
            ring
          -- Cauchy-Schwarz: (∫ u1 * u2)^2 ≤ (∫ u1^2) * (∫ u2^2)
          let u1 : ℝ → ℝ := fun s => Real.exp (-lam * ((t : ℝ) - s) / 2)
          let u2 : ℝ → ℝ := fun s => Real.exp (-lam * ((t : ℝ) - s) / 2) * ‖(g s.toNNReal).val k j‖
          have hu1_cont : Continuous u1 :=
            Real.continuous_exp.comp ((continuous_const.mul (continuous_const.sub continuous_id)).div_const 2)
          have hu2_cont : Continuous u2 := hu1_cont.mul hcont_g
          have hcs : (∫ s in (0 : ℝ)..(t : ℝ), u1 s * u2 s) ^ 2 ≤
              (∫ s in (0 : ℝ)..(t : ℝ), u1 s ^ 2) * (∫ s in (0 : ℝ)..(t : ℝ), u2 s ^ 2) := by
            set A := ∫ s in (0 : ℝ)..(t : ℝ), u1 s ^ 2
            set B := ∫ s in (0 : ℝ)..(t : ℝ), u1 s * u2 s
            set C := ∫ s in (0 : ℝ)..(t : ℝ), u2 s ^ 2
            have hA_nn : 0 ≤ A := intervalIntegral.integral_nonneg t.coe_nonneg fun s _ => sq_nonneg _
            have hquad : ∀ α : ℝ, 0 ≤ A * α ^ 2 - 2 * B * α + C := by
              intro α
              have hnn : 0 ≤ ∫ s in (0 : ℝ)..(t : ℝ), (α * u1 s - u2 s) ^ 2 :=
                intervalIntegral.integral_nonneg t.coe_nonneg fun s _ => sq_nonneg _
              have hexp : (fun s => (α * u1 s - u2 s) ^ 2) =
                  fun s => (α ^ 2 * u1 s ^ 2 - 2 * α * (u1 s * u2 s)) + u2 s ^ 2 := by ext s; ring
              have hi1 : IntervalIntegrable (fun s => α ^ 2 * u1 s ^ 2) volume 0 (t : ℝ) :=
                (continuous_const.mul (hu1_cont.pow 2)).intervalIntegrable 0 (t : ℝ)
              have hi2 : IntervalIntegrable (fun s => 2 * α * (u1 s * u2 s)) volume 0 (t : ℝ) :=
                (continuous_const.mul (hu1_cont.mul hu2_cont)).intervalIntegrable 0 (t : ℝ)
              have hi3 : IntervalIntegrable (fun s => u2 s ^ 2) volume 0 (t : ℝ) :=
                (hu2_cont.pow 2).intervalIntegrable 0 (t : ℝ)
              rw [hexp, intervalIntegral.integral_add (hi1.sub hi2) hi3,
                intervalIntegral.integral_sub hi1 hi2,
                intervalIntegral.integral_const_mul, intervalIntegral.integral_const_mul] at hnn
              linarith
            rcases eq_or_lt_of_le hA_nn with hA0 | hApos
            · have hB0 : B = 0 := by
                by_contra hBne
                have hq := hquad (-(C + 1) / (-2 * B))
                rw [← hA0] at hq
                have hne : (-2 * B) ≠ 0 := by intro h; exact hBne (by linarith)
                have hsimpl : -(2 * B * (-(C + 1) / (-2 * B))) + C = -1 := by field_simp [hne]; ring
                linarith
              rw [hB0, ← hA0]; simp
            · have hq := hquad (B / A)
              have hne : A ≠ 0 := ne_of_gt hApos
              have hmul := mul_nonneg (le_of_lt hApos) hq
              have heq : A * (A * (B / A) ^ 2 - 2 * B * (B / A) + C) = A * C - B ^ 2 := by
                field_simp [hne]; ring
              linarith
          have hprod_eq : (fun s => u1 s * u2 s) =
              fun s => Real.exp (-lam * ((t : ℝ) - s)) * ‖(g s.toNNReal).val k j‖ := by
            ext s; dsimp [u1, u2]; rw [← mul_assoc, ← Real.exp_add]; congr 2; ring
          have hu1_sq : (fun s => u1 s ^ 2) = fun s => Real.exp (-lam * ((t : ℝ) - s)) := by
            ext s; dsimp [u1]; rw [sq, ← Real.exp_add]; congr 1; ring
          have hu2_sq : (fun s => u2 s ^ 2) =
              fun s => Real.exp (-lam * ((t : ℝ) - s)) * ‖(g s.toNNReal).val k j‖ ^ 2 := by
            ext s; dsimp [u2]; rw [mul_pow, sq, ← Real.exp_add]; congr 2; ring
          rw [hprod_eq, hu1_sq, hu2_sq] at hcs
          have hint_e : ∫ s in (0 : ℝ)..(t : ℝ), Real.exp (-lam * ((t : ℝ) - s)) ≤ 1 / lam := by
            have hd : ∀ s ∈ Set.uIcc (0 : ℝ) (t : ℝ),
                HasDerivAt (fun x : ℝ => Real.exp (-lam * ((t : ℝ) - x)) / lam)
                  (Real.exp (-lam * ((t : ℝ) - s))) s := by
              intro s _
              have h1 : HasDerivAt (fun x : ℝ => -lam * ((t : ℝ) - x)) lam s :=
                (((hasDerivAt_const s (t : ℝ)).sub (hasDerivAt_id s)).const_mul (-lam)).congr_deriv (by ring)
              exact ((h1.exp).div_const lam).congr_deriv (mul_div_cancel_right₀ _ (ne_of_gt hlam_pos))
            rw [intervalIntegral.integral_eq_sub_of_hasDerivAt hd (hcont_e.intervalIntegrable 0 (t : ℝ))]
            simp only [sub_self, mul_zero, Real.exp_zero, sub_zero]
            have : 0 ≤ Real.exp (-lam * (t : ℝ)) / lam := by positivity
            linarith
          have hint_g : ∫ s in (0 : ℝ)..(t : ℝ), Real.exp (-lam * ((t : ℝ) - s)) * ‖(g s.toNNReal).val k j‖ ^ 2 ≤
              ∫ s in (0 : ℝ)..(t : ℝ), ‖(g s.toNNReal).val k j‖ ^ 2 := by
            have hi_lhs : IntervalIntegrable
                (fun s => Real.exp (-lam * ((t : ℝ) - s)) * ‖(g s.toNNReal).val k j‖ ^ 2) volume 0 (t : ℝ) :=
              (hcont_e.mul (hcont_g.pow 2)).intervalIntegrable 0 (t : ℝ)
            have hi_rhs : IntervalIntegrable (fun s => ‖(g s.toNNReal).val k j‖ ^ 2) volume 0 (t : ℝ) :=
              (hcont_g.pow 2).intervalIntegrable 0 (t : ℝ)
            apply intervalIntegral.integral_mono_on t.coe_nonneg hi_lhs hi_rhs
            intro s hs
            have hexp1 : Real.exp (-lam * ((t : ℝ) - s)) ≤ 1 :=
              Real.exp_le_one_iff.mpr (by have : 0 ≤ lam * ((t : ℝ) - s) := mul_nonneg (le_of_lt hlam_pos) (by linarith [hs.2]); linarith)
            nlinarith [sq_nonneg ‖(g s.toNNReal).val k j‖]
          have hnn1 : 0 ≤ ∫ s in (0 : ℝ)..(t : ℝ), Real.exp (-lam * ((t : ℝ) - s)) :=
            intervalIntegral.integral_nonneg t.coe_nonneg fun s _ => le_of_lt (Real.exp_pos _)
          have hnn2 : 0 ≤ ∫ s in (0 : ℝ)..(t : ℝ), Real.exp (-lam * ((t : ℝ) - s)) * ‖(g s.toNNReal).val k j‖ ^ 2 :=
            intervalIntegral.integral_nonneg t.coe_nonneg fun s _ => mul_nonneg (le_of_lt (Real.exp_pos _)) (sq_nonneg _)
          have hratio : eigenvalue k / lam ≤ 1 / ν := by
            rw [div_le_div_iff₀ hlam_pos hν]; linarith
          calc ‖∫ s in (0 : ℝ)..(t : ℝ), (Real.exp (-lam * ((t : ℝ) - s)) : ℂ) *
                (Real.sqrt (eigenvalue k) : ℂ) * (g s.toNNReal).val k j‖ ^ 2
              ≤ (Real.sqrt (eigenvalue k) * ∫ s in (0 : ℝ)..(t : ℝ),
                  Real.exp (-lam * ((t : ℝ) - s)) * ‖(g s.toNNReal).val k j‖) ^ 2 :=
                pow_le_pow_left₀ (norm_nonneg _) hnorm_le 2
            _ = eigenvalue k * (∫ s in (0 : ℝ)..(t : ℝ),
                  Real.exp (-lam * ((t : ℝ) - s)) * ‖(g s.toNNReal).val k j‖) ^ 2 := by
                rw [mul_pow, Real.sq_sqrt (eigenvalue_nonneg k)]
            _ ≤ eigenvalue k * ((∫ s in (0 : ℝ)..(t : ℝ), Real.exp (-lam * ((t : ℝ) - s))) *
                  (∫ s in (0 : ℝ)..(t : ℝ), Real.exp (-lam * ((t : ℝ) - s)) * ‖(g s.toNNReal).val k j‖ ^ 2)) :=
                mul_le_mul_of_nonneg_left hcs (eigenvalue_nonneg k)
            _ ≤ eigenvalue k * ((1 / lam) * ∫ s in (0 : ℝ)..(t : ℝ), ‖(g s.toNNReal).val k j‖ ^ 2) :=
                mul_le_mul_of_nonneg_left (mul_le_mul hint_e hint_g hnn2 (by positivity)) (eigenvalue_nonneg k)
            _ = (eigenvalue k / lam) * ∫ s in (0 : ℝ)..(t : ℝ), ‖(g s.toNNReal).val k j‖ ^ 2 := by ring
            _ ≤ (1 / ν) * ∫ s in (0 : ℝ)..(t : ℝ), ‖(g s.toNNReal).val k j‖ ^ 2 :=
                mul_le_mul_of_nonneg_right hratio
                  (intervalIntegral.integral_nonneg t.coe_nonneg fun s _ => sq_nonneg _)
        rw [fourierVec_norm_sq]
        have hsum_int : ∫ s in (0 : ℝ)..(t : ℝ), ‖(g s.toNNReal).val k‖ ^ 2 =
            (∫ s in (0 : ℝ)..(t : ℝ), ‖(g s.toNNReal).val k 0‖ ^ 2) +
            (∫ s in (0 : ℝ)..(t : ℝ), ‖(g s.toNNReal).val k 1‖ ^ 2) := by
          have hc0 : Continuous (fun s : ℝ => ‖(g s.toNNReal).val k 0‖ ^ 2) :=
            (((continuous_vel_coord k 0).comp (hg.comp continuous_real_toNNReal)).norm).pow 2
          have hc1 : Continuous (fun s : ℝ => ‖(g s.toNNReal).val k 1‖ ^ 2) :=
            (((continuous_vel_coord k 1).comp (hg.comp continuous_real_toNNReal)).norm).pow 2
          rw [← intervalIntegral.integral_add (hc0.intervalIntegrable 0 (t : ℝ)) (hc1.intervalIntegrable 0 (t : ℝ))]
          refine intervalIntegral.integral_congr fun s _ => fourierVec_norm_sq _
        rw [hsum_int]
        linarith [hcoord 0, hcoord 1]
    have hcont_k : ∀ k : Mode, Continuous (fun s : ℝ => ‖(g s.toNNReal).val k‖ ^ 2) := fun k => by
      have heq : (fun s : ℝ => ‖(g s.toNNReal).val k‖ ^ 2) =
          fun s => ‖(g s.toNNReal).val k 0‖ ^ 2 + ‖(g s.toNNReal).val k 1‖ ^ 2 := by
        ext s; exact fourierVec_norm_sq _
      rw [heq]
      exact ((((continuous_vel_coord k 0).comp (hg.comp continuous_real_toNNReal)).norm).pow 2).add
        ((((continuous_vel_coord k 1).comp (hg.comp continuous_real_toNNReal)).norm).pow 2)
    calc ∑ k ∈ F, ‖(duhamelSqrt ν β hν hβ g hg t).val k‖ ^ 2
        ≤ ∑ k ∈ F, (1 / ν) * ∫ s in (0 : ℝ)..(t : ℝ), ‖(g s.toNNReal).val k‖ ^ 2 := Finset.sum_le_sum hmode
      _ = (1 / ν) * ∫ s in (0 : ℝ)..(t : ℝ), ∑ k ∈ F, ‖(g s.toNNReal).val k‖ ^ 2 := by
          rw [← Finset.mul_sum, intervalIntegral.integral_finset_sum fun k _ => (hcont_k k).intervalIntegrable 0 (t : ℝ)]
      _ ≤ (1 / ν) * ∫ _s in (0 : ℝ)..(t : ℝ), M ^ 2 := by
          refine mul_le_mul_of_nonneg_left ?_ (by positivity)
          apply intervalIntegral.integral_mono_on t.coe_nonneg
            ((continuous_finset_sum F fun k _ => hcont_k k).intervalIntegrable 0 (t : ℝ))
            (continuous_const.intervalIntegrable 0 (t : ℝ))
          intro s hs
          have hst : s.toNNReal ≤ t := by
            change (s.toNNReal : ℝ) ≤ (t : ℝ)
            rw [Real.coe_toNNReal s hs.1]; exact hs.2
          calc ∑ k ∈ F, ‖(g s.toNNReal).val k‖ ^ 2
              ≤ ‖g s.toNNReal‖ ^ 2 := by
                rw [vel_norm_sq]
                exact (vel_summable_norm_sq _).sum_le_tsum F (fun _ _ => sq_nonneg _)
            _ ≤ M ^ 2 := pow_le_pow_left₀ (norm_nonneg _) (hg_bdd s.toNNReal hst) 2
      _ = (t : ℝ) / ν * M ^ 2 := by
          rw [intervalIntegral.integral_const, smul_eq_mul, sub_zero]; ring
  exact le_trans (le_abs_self _) (abs_le_of_sq_le_sq hsq (by positivity))

/-- Sobolev regularity `HasSobolev γ` (`0 ≤ γ < 2β - 1`) of `duhamelSqrt` with explicit bound! -/
lemma duhamelSqrt_sobolev {ν β γ M : ℝ} (hν : 0 < ν) (hβ : 1 < β)
    (hγ0 : 0 ≤ γ) (hγ1 : γ < 2 * β - 1) (hM : 0 ≤ M)
    {g : ℝ≥0 → Velocity} (hg : Continuous g) {t : ℝ≥0}
    (hg_bdd : ∀ s : ℝ≥0, s ≤ t → ‖g s‖ ≤ M) :
    let p : ℝ := (γ + 1) / β
    let a : ℝ := (γ + 1) / (2 * β)
    let C : ℝ := Real.sqrt (max 1 (p ^ p)) * (2 * ν) ^ (-a) * (2 ^ (a - 1) * (1 / (1 - a) + 1))
    HasSobolev γ (duhamelSqrt ν β hν hβ g hg t) ∧
    sobolevNorm γ (duhamelSqrt ν β hν hβ g hg t) ≤ C * M * (t : ℝ) ^ (1 - a) := by
  intro p a C
  have ha_lt : a < 1 := by
    dsimp only [a]; rw [div_lt_one (by positivity)]; linarith
  have hC_nn : 0 ≤ C := by
    dsimp only [C]
    have h1 : 0 < 1 - a := by linarith
    positivity
  rcases eq_or_lt_of_le t.coe_nonneg with ht0 | htpos
  · have ht_eq : t = 0 := NNReal.coe_eq_zero.mp ht0.symm
    subst ht_eq
    rw [duhamelSqrt_zero]
    refine ⟨by unfold HasSobolev; simp, ?_⟩
    have h0 : sobolevNorm γ (0 : Velocity) = 0 := by unfold sobolevNorm sobolevSq; simp
    rw [h0, NNReal.coe_zero]
    exact mul_nonneg (mul_nonneg hC_nn hM) (Real.rpow_nonneg le_rfl _)
  · have hg_comp : Continuous (fun s : ℝ => g s.toNNReal) := hg.comp continuous_real_toNNReal
    have hsqrt_eq : ∀ k : Mode, (eigenvalue k ^ ((1 : ℝ) / 2) : ℝ) = Real.sqrt (eigenvalue k) := fun k =>
      (Real.sqrt_eq_rpow (eigenvalue k)).symm
    have hbound := duhamel_weighted_sobolev_bound
      (ν := ν) (β := β) (γ := γ) (δ := 1) (σ := 0) (b := 0) (M := M) (t := (t : ℝ))
      hν (by linarith) hγ0 zero_le_one (by linarith) (by simpa only [sub_zero] using ha_lt)
      le_rfl zero_lt_one hM htpos (fun s => g s.toNNReal)
      (fun k j => (((Complex.continuous_ofReal.comp
        (Real.continuous_exp.comp (continuous_const.mul (continuous_const.sub continuous_id)))).mul
        continuous_const).mul ((continuous_vel_coord k j).comp hg_comp)).intervalIntegrable 0 (t : ℝ))
      (fun s hs => by
        refine ⟨by unfold HasSobolev; simpa only [Real.rpow_zero, one_mul] using vel_summable_norm_sq _, ?_⟩
        have h0 : sobolevNorm 0 (g s.toNNReal) = ‖g s.toNNReal‖ := by
          unfold sobolevNorm sobolevSq
          simp only [Real.rpow_zero, one_mul, ← vel_norm_sq, Real.sqrt_sq (norm_nonneg _)]
        rw [h0, neg_zero, Real.rpow_zero, mul_one]
        have hst : s.toNNReal ≤ t := by
          change (s.toNNReal : ℝ) ≤ (t : ℝ)
          rw [Real.coe_toNNReal s (le_of_lt hs.1)]; exact le_of_lt hs.2
        exact hg_bdd s.toNNReal hst)
    have hcoeff_eq : ∀ k : Mode,
        WithLp.toLp 2 (fun j : Fin 2 =>
          ∫ s in (0 : ℝ)..(t : ℝ), (Real.exp (-ν * eigenvalue k ^ β * ((t : ℝ) - s)) : ℂ) *
            ((eigenvalue k ^ ((1 : ℝ) / 2) : ℝ) : ℂ) * (g s.toNNReal).val k j) =
        (duhamelSqrt ν β hν hβ g hg t).val k := by
      intro k; apply PiLp.ext; intro j
      rw [duhamelSqrt_apply_coord]; simp only [WithLp.ofLp_toLp, hsqrt_eq]
    have hsum : HasSobolev γ (duhamelSqrt ν β hν hβ g hg t) := by
      unfold HasSobolev
      simpa only [hcoeff_eq] using hbound.1
    refine ⟨hsum, ?_⟩
    unfold sobolevNorm sobolevSq
    have hnorm := hbound.2
    simp only [hcoeff_eq, sub_zero, add_zero, div_one] at hnorm
    exact hnorm

/-- Continuity of `t ↦ duhamelSqrt ν β hν hβ g hg t` via `continuous_of_mode_continuous_and_sobolev_bdd`. -/
lemma duhamelSqrt_continuous {ν β : ℝ} (hν : 0 < ν) (hβ : 1 < β)
    (g : ℝ≥0 → Velocity) (hg : Continuous g) :
    Continuous (fun t : ℝ≥0 => duhamelSqrt ν β hν hβ g hg t) := by
  refine continuous_of_mode_continuous_and_sobolev_bdd (s := β) (by linarith) ?_ ?_
  · intro k j
    have heq : (fun t : ℝ≥0 => (duhamelSqrt ν β hν hβ g hg t).val k j) =
        fun t : ℝ≥0 => (Real.exp (-ν * eigenvalue k ^ β * (t : ℝ)) : ℂ) *
          ∫ s in (0 : ℝ)..(t : ℝ), (Real.exp (ν * eigenvalue k ^ β * s) : ℂ) *
            ((Real.sqrt (eigenvalue k) : ℂ) * (g s.toNNReal).val k j) := by
      ext t
      rw [duhamelSqrt_apply_coord, ← intervalIntegral.integral_const_mul]
      refine intervalIntegral.integral_congr fun s _ => ?_
      have hexp_split : (Real.exp (-ν * eigenvalue k ^ β * ((t : ℝ) - s)) : ℂ) =
          (Real.exp (-ν * eigenvalue k ^ β * (t : ℝ)) : ℂ) * (Real.exp (ν * eigenvalue k ^ β * s) : ℂ) := by
        rw [← Complex.ofReal_mul, ← Real.exp_add]; congr 2; ring
      rw [hexp_split]; ring
    rw [heq]
    have hinner_cont : Continuous (fun s : ℝ => (Real.exp (ν * eigenvalue k ^ β * s) : ℂ) *
        ((Real.sqrt (eigenvalue k) : ℂ) * (g s.toNNReal).val k j)) :=
      (Complex.continuous_ofReal.comp (Real.continuous_exp.comp (continuous_const.mul continuous_id))).mul
        (continuous_const.mul ((continuous_vel_coord k j).comp (hg.comp continuous_real_toNNReal)))
    have hint_cont : Continuous (fun r : ℝ => ∫ s in (0 : ℝ)..r, (Real.exp (ν * eigenvalue k ^ β * s) : ℂ) *
        ((Real.sqrt (eigenvalue k) : ℂ) * (g s.toNNReal).val k j)) :=
      intervalIntegral.continuous_primitive (fun a b => hinner_cont.intervalIntegrable a b) 0
    exact (Complex.continuous_ofReal.comp
      (Real.continuous_exp.comp (continuous_const.mul NNReal.continuous_coe))).mul
      (hint_cont.comp NNReal.continuous_coe)
  · intro T
    have hcomp : IsCompact (Set.Icc (0 : ℝ≥0) T) := isCompact_Icc
    obtain ⟨s_max, _, hmax⟩ := hcomp.exists_isMaxOn ⟨0, le_rfl, bot_le⟩ hg.norm.continuousOn
    set M : ℝ := ‖g s_max‖
    have hM_nn : 0 ≤ M := norm_nonneg _
    set p : ℝ := (β + 1) / β
    set a : ℝ := (β + 1) / (2 * β)
    set C : ℝ := Real.sqrt (max 1 (p ^ p)) * (2 * ν) ^ (-a) * (2 ^ (a - 1) * (1 / (1 - a) + 1))
    have ha_lt : a < 1 := by dsimp only [a]; rw [div_lt_one (by positivity)]; linarith
    refine ⟨(C * M * ((T : ℝ) + 1) ^ (1 - a)) ^ 2, fun t ht => ?_⟩
    have hsob := duhamelSqrt_sobolev (γ := β) hν hβ (by linarith) (by linarith) hM_nn hg
      (t := t) (fun s hs => hmax ⟨bot_le, le_trans hs ht⟩)
    refine ⟨hsob.1, ?_⟩
    rw [← sobolevNorm_sq]
    have hle : sobolevNorm β (duhamelSqrt ν β hν hβ g hg t) ≤ C * M * ((T : ℝ) + 1) ^ (1 - a) := by
      have hpow : (t : ℝ) ^ (1 - a) ≤ ((T : ℝ) + 1) ^ (1 - a) :=
        Real.rpow_le_rpow t.coe_nonneg (by change (t : ℝ) ≤ (T : ℝ) + 1; linarith [show (t : ℝ) ≤ (T : ℝ) from ht])
          (by linarith)
      have hC_nn : 0 ≤ C := by
        dsimp only [C]
        have h1 : 0 < 1 - a := by linarith
        have h2 : 0 ≤ max 1 (p ^ p) := le_trans zero_le_one (le_max_left _ _)
        positivity
      calc sobolevNorm β (duhamelSqrt ν β hν hβ g hg t)
          ≤ C * M * (t : ℝ) ^ (1 - a) := hsob.2
        _ ≤ C * M * ((T : ℝ) + 1) ^ (1 - a) := mul_le_mul_of_nonneg_left hpow (mul_nonneg hC_nn hM_nn)
    exact pow_le_pow_left₀ (sobolevNorm_nonneg _ _) hle 2

end PC002430
end Mod_HeatAndDuhamel

/-! ===========================================================================
    Module: PreparedWP
    =========================================================================== -/
section Mod_PreparedWP
open scoped BigOperators ENNReal NNReal
open MeasureTheory Filter Topology


namespace PC002430

/-! ### Section 1: Cofinal Convergence along `lowModeFinset M`, Sobolev Helpers, & `advection` Continuity -/

lemma tendsto_lowModeFinset_atTop :
    Tendsto lowModeFinset atTop atTop := by
  rw [tendsto_atTop_atTop]
  intro F
  refine ⟨F.sup (fun k : Mode => k.1.natAbs ^ 2 + k.2.natAbs ^ 2), fun M hM k hk => ?_⟩
  rw [mem_lowModeFinset]
  have hle : k.1.natAbs ^ 2 + k.2.natAbs ^ 2 ≤ M :=
    le_trans (Finset.le_sup (f := fun k : Mode => k.1.natAbs ^ 2 + k.2.natAbs ^ 2) hk) hM
  have heig : eigenvalue k = ((k.1.natAbs ^ 2 + k.2.natAbs ^ 2 : ℕ) : ℝ) := by
    unfold eigenvalue
    have h1 : ((k.1.natAbs : ℕ) : ℝ) ^ 2 = (k.1 : ℝ) ^ 2 := by
      have hz : ((k.1.natAbs : ℕ) : ℤ) ^ 2 = k.1 ^ 2 := Int.natAbs_sq k.1
      have hr := congrArg (Int.cast (R := ℝ)) hz
      simpa using hr
    have h2 : ((k.2.natAbs : ℕ) : ℝ) ^ 2 = (k.2 : ℝ) ^ 2 := by
      have hz : ((k.2.natAbs : ℕ) : ℤ) ^ 2 = k.2 ^ 2 := Int.natAbs_sq k.2
      have hr := congrArg (Int.cast (R := ℝ)) hz
      simpa using hr
    push_cast; rw [h1, h2]
  rw [heig]
  exact_mod_cast hle

lemma tendsto_sum_lowModeFinset {g : Mode → ℝ} (hg : Summable g) :
    Tendsto (fun M : ℕ => ∑ k ∈ lowModeFinset M, g k) atTop (𝓝 (∑' k : Mode, g k)) :=
  hg.hasSum.comp tendsto_lowModeFinset_atTop

lemma hasSobolev_add {s : ℝ} {u v : Velocity} (hu : HasSobolev s u) (hv : HasSobolev s v) :
    HasSobolev s (u + v) ∧ sobolevSq s (u + v) ≤ 2 * (sobolevSq s u + sobolevSq s v) := by
  have hpt : ∀ k : Mode,
      eigenvalue k ^ s * ‖(u + v).val k‖ ^ 2 ≤
        2 * (eigenvalue k ^ s * ‖u.val k‖ ^ 2 + eigenvalue k ^ s * ‖v.val k‖ ^ 2) := by
    intro k
    have h1 : ‖(u + v).val k‖ ≤ ‖u.val k‖ + ‖v.val k‖ := norm_add_le _ _
    have hsq : ‖(u + v).val k‖ ^ 2 ≤ 2 * (‖u.val k‖ ^ 2 + ‖v.val k‖ ^ 2) := by
      nlinarith [sq_nonneg (‖u.val k‖ - ‖v.val k‖), norm_nonneg ((u + v).val k)]
    have hmul := mul_le_mul_of_nonneg_left hsq (Real.rpow_nonneg (eigenvalue_nonneg k) s)
    linarith
  have hdom : Summable (fun k : Mode =>
      2 * (eigenvalue k ^ s * ‖u.val k‖ ^ 2 + eigenvalue k ^ s * ‖v.val k‖ ^ 2)) :=
    (hu.add hv).mul_left 2
  have hsum : HasSobolev s (u + v) :=
    Summable.of_nonneg_of_le
      (fun k => mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg k) s) (sq_nonneg _))
      hpt hdom
  refine ⟨hsum, ?_⟩
  unfold sobolevSq
  calc ∑' k, eigenvalue k ^ s * ‖(u + v).val k‖ ^ 2
      ≤ ∑' k, 2 * (eigenvalue k ^ s * ‖u.val k‖ ^ 2 + eigenvalue k ^ s * ‖v.val k‖ ^ 2) :=
        hsum.tsum_le_tsum hpt hdom
    _ = 2 * (sobolevSq s u + sobolevSq s v) := by
        rw [tsum_mul_left, hu.tsum_add hv]; rfl

lemma hasSobolev_neg {s : ℝ} {u : Velocity} (hu : HasSobolev s u) :
    HasSobolev s (-u) ∧ sobolevSq s (-u) = sobolevSq s u := by
  have heq : (fun k : Mode => eigenvalue k ^ s * ‖(-u).val k‖ ^ 2) =
      fun k => eigenvalue k ^ s * ‖u.val k‖ ^ 2 := by
    ext k; change eigenvalue k ^ s * ‖-(u.val k)‖ ^ 2 = _; rw [norm_neg]
  exact ⟨by unfold HasSobolev; rw [heq]; exact hu, by unfold sobolevSq; rw [heq]⟩

lemma hasSobolev_sub {s : ℝ} {u v : Velocity} (hu : HasSobolev s u) (hv : HasSobolev s v) :
    HasSobolev s (u - v) ∧ sobolevSq s (u - v) ≤ 2 * (sobolevSq s u + sobolevSq s v) := by
  rw [sub_eq_add_neg]
  have h := hasSobolev_add hu (hasSobolev_neg hv).1
  rw [(hasSobolev_neg hv).2] at h
  exact h

/-- Bilinearity of `advBilinCoeff` in the first and second slots. -/
lemma advBilinCoeff_add_left (u₁ u₂ v : Velocity) (k : Mode) :
    advBilinCoeff (u₁ + u₂) v k = advBilinCoeff u₁ v k + advBilinCoeff u₂ v k := by
  have hsum : ∀ (a b : Velocity) (r : Fin 2),
      Summable (fun l : Mode => modeDot k (a.val l) * b.val (k - l) r) := by
    intro a b r
    have hcs := tsum_mul_le_sqrt_tsum_sq
      (fun l => norm_nonneg (a.val l)) (fun l => norm_nonneg (b.val (k - l)))
      (vel_summable_norm_sq a)
      ((vel_summable_norm_sq b).comp_injective (fun x y h => by
        have : k - (k - x) = k - (k - y) := congrArg (k - ·) h; simpa using this))
    refine Summable.of_norm_bounded (hcs.1.mul_left (Real.sqrt (eigenvalue k))) fun l => ?_
    rw [norm_mul]
    have h1 := modeDot_le k (a.val l)
    have h2 : ‖b.val (k - l) r‖ ≤ ‖b.val (k - l)‖ := PiLp.norm_apply_le _ r
    calc ‖modeDot k (a.val l)‖ * ‖b.val (k - l) r‖
        ≤ (Real.sqrt (eigenvalue k) * ‖a.val l‖) * ‖b.val (k - l)‖ :=
          mul_le_mul h1 h2 (norm_nonneg _) (by positivity)
      _ = Real.sqrt (eigenvalue k) * (‖a.val l‖ * ‖b.val (k - l)‖) := by ring
  have hraw : rawBilinCoeff (u₁ + u₂) v k = rawBilinCoeff u₁ v k + rawBilinCoeff u₂ v k := by
    apply PiLp.ext; intro r
    change Complex.I * ∑' l : Mode, modeDot k (u₁.val l + u₂.val l) * v.val (k - l) r =
      Complex.I * (∑' l : Mode, modeDot k (u₁.val l) * v.val (k - l) r) +
      Complex.I * (∑' l : Mode, modeDot k (u₂.val l) * v.val (k - l) r)
    rw [← mul_add, ← (hsum u₁ v r).tsum_add (hsum u₂ v r)]
    congr 2; ext l; unfold modeDot; simp only [PiLp.add_apply]; ring
  unfold advBilinCoeff
  by_cases hk : k = 0
  · simp [hk]
  · simp only [hk, ↓reduceIte]
    rw [hraw]
    apply PiLp.ext; intro j
    rw [PiLp.add_apply, lerayProj_apply_ne hk, lerayProj_apply_ne hk, lerayProj_apply_ne hk]
    simp only [PiLp.add_apply]; ring

lemma advBilinCoeff_add_right (u v₁ v₂ : Velocity) (k : Mode) :
    advBilinCoeff u (v₁ + v₂) k = advBilinCoeff u v₁ k + advBilinCoeff u v₂ k := by
  have hsum : ∀ (a b : Velocity) (r : Fin 2),
      Summable (fun l : Mode => modeDot k (a.val l) * b.val (k - l) r) := by
    intro a b r
    have hcs := tsum_mul_le_sqrt_tsum_sq
      (fun l => norm_nonneg (a.val l)) (fun l => norm_nonneg (b.val (k - l)))
      (vel_summable_norm_sq a)
      ((vel_summable_norm_sq b).comp_injective (fun x y h => by
        have : k - (k - x) = k - (k - y) := congrArg (k - ·) h; simpa using this))
    refine Summable.of_norm_bounded (hcs.1.mul_left (Real.sqrt (eigenvalue k))) fun l => ?_
    rw [norm_mul]
    have h1 := modeDot_le k (a.val l)
    have h2 : ‖b.val (k - l) r‖ ≤ ‖b.val (k - l)‖ := PiLp.norm_apply_le _ r
    calc ‖modeDot k (a.val l)‖ * ‖b.val (k - l) r‖
        ≤ (Real.sqrt (eigenvalue k) * ‖a.val l‖) * ‖b.val (k - l)‖ :=
          mul_le_mul h1 h2 (norm_nonneg _) (by positivity)
      _ = Real.sqrt (eigenvalue k) * (‖a.val l‖ * ‖b.val (k - l)‖) := by ring
  have hraw : rawBilinCoeff u (v₁ + v₂) k = rawBilinCoeff u v₁ k + rawBilinCoeff u v₂ k := by
    apply PiLp.ext; intro r
    change Complex.I * ∑' l : Mode, modeDot k (u.val l) * (v₁.val (k - l) + v₂.val (k - l)) r =
      Complex.I * (∑' l : Mode, modeDot k (u.val l) * v₁.val (k - l) r) +
      Complex.I * (∑' l : Mode, modeDot k (u.val l) * v₂.val (k - l) r)
    rw [← mul_add, ← (hsum u v₁ r).tsum_add (hsum u v₂ r)]
    congr 2; ext l; simp only [PiLp.add_apply]; ring
  unfold advBilinCoeff
  by_cases hk : k = 0
  · simp [hk]
  · simp only [hk, ↓reduceIte]
    rw [hraw]
    apply PiLp.ext; intro j
    rw [PiLp.add_apply, lerayProj_apply_ne hk, lerayProj_apply_ne hk, lerayProj_apply_ne hk]
    simp only [PiLp.add_apply]; ring

lemma advBilinCoeff_sub_diag (u v : Velocity) (k : Mode) :
    advBilinCoeff u u k - advBilinCoeff v v k =
      advBilinCoeff (u - v) u k + advBilinCoeff v (u - v) k := by
  have hu : u = (u - v) + v := by abel
  have h1 : advBilinCoeff u u k = advBilinCoeff (u - v) u k + advBilinCoeff v u k := by
    conv_lhs => arg 1; rw [hu]
    exact advBilinCoeff_add_left (u - v) v u k
  have h2 : advBilinCoeff v u k = advBilinCoeff v (u - v) k + advBilinCoeff v v k := by
    conv_lhs => arg 2; rw [hu]
    exact advBilinCoeff_add_right v (u - v) v k
  rw [h1, h2]; abel

/-- Each Fourier mode of true advection `advection u k j` is continuous on `Velocity` (`L²`)! -/
lemma continuous_advection_coord (k : Mode) (j : Fin 2) :
    Continuous (fun u : Velocity => advection u k j) := by
  rw [continuous_iff_continuousAt]
  intro u₀
  rw [Metric.continuousAt_iff]
  intro ε hε
  set M : ℝ := Real.sqrt (eigenvalue k) * (2 * ‖u₀‖ + 1) + 1
  have hM_pos : 0 < M := by positivity
  refine ⟨min 1 (ε / M), lt_min one_pos (div_pos hε hM_pos), fun {u} hu => ?_⟩
  rw [dist_eq_norm] at hu ⊢
  have hu1 : ‖u - u₀‖ < 1 := lt_of_lt_of_le hu (min_le_left _ _)
  have hu_le : ‖u‖ ≤ ‖u₀‖ + 1 := by
    have : u = (u - u₀) + u₀ := by abel
    rw [this]; linarith [norm_add_le (u - u₀) u₀]
  rw [← advBilinCoeff_diag u k j, ← advBilinCoeff_diag u₀ k j]
  have hcoord : ‖advBilinCoeff u u k j - advBilinCoeff u₀ u₀ k j‖ ≤
      ‖advBilinCoeff u u k - advBilinCoeff u₀ u₀ k‖ :=
    PiLp.norm_apply_le (advBilinCoeff u u k - advBilinCoeff u₀ u₀ k) j
  have hbound : ‖advBilinCoeff u u k - advBilinCoeff u₀ u₀ k‖ ≤
      Real.sqrt (eigenvalue k) * (‖u‖ + ‖u₀‖) * ‖u - u₀‖ := by
    rw [advBilinCoeff_sub_diag]
    calc ‖advBilinCoeff (u - u₀) u k + advBilinCoeff u₀ (u - u₀) k‖
        ≤ ‖advBilinCoeff (u - u₀) u k‖ + ‖advBilinCoeff u₀ (u - u₀) k‖ := norm_add_le _ _
      _ ≤ Real.sqrt (eigenvalue k) * (‖u - u₀‖ * ‖u‖) +
            Real.sqrt (eigenvalue k) * (‖u₀‖ * ‖u - u₀‖) :=
          add_le_add (advBilinCoeff_norm_le_L2 _ _ _) (advBilinCoeff_norm_le_L2 _ _ _)
      _ = Real.sqrt (eigenvalue k) * (‖u‖ + ‖u₀‖) * ‖u - u₀‖ := by ring
  have hM_ge : Real.sqrt (eigenvalue k) * (‖u‖ + ‖u₀‖) ≤ M := by
    dsimp only [M]
    have hsum : ‖u‖ + ‖u₀‖ ≤ 2 * ‖u₀‖ + 1 := by linarith
    have := mul_le_mul_of_nonneg_left hsum (Real.sqrt_nonneg (eigenvalue k))
    linarith
  have hu_eps : ‖u - u₀‖ < ε / M := lt_of_lt_of_le hu (min_le_right _ _)
  calc ‖advBilinCoeff u u k j - advBilinCoeff u₀ u₀ k j‖
      ≤ Real.sqrt (eigenvalue k) * (‖u‖ + ‖u₀‖) * ‖u - u₀‖ := le_trans hcoord hbound
    _ ≤ M * ‖u - u₀‖ := mul_le_mul_of_nonneg_right hM_ge (norm_nonneg _)
    _ < M * (ε / M) := mul_lt_mul_of_pos_left hu_eps hM_pos
    _ = ε := mul_div_cancel₀ ε (ne_of_gt hM_pos)

/-! ### Section 2: Global Well-Posedness for Globally Lipschitz Prepared Equations -/

/-- Step duration `T₀ > 0` chosen so `√(T₀ / ν) * L_F ≤ 1 / 2`. -/
def prepStepTime {ν : ℝ} (hν : 0 < ν) (L_F : ℝ≥0) : ℝ≥0 :=
  ⟨ν / (4 * ((L_F : ℝ) + 1) ^ 2), by positivity⟩

lemma prepStepTime_pos {ν : ℝ} (hν : 0 < ν) (L_F : ℝ≥0) :
    (0 : ℝ) < (prepStepTime hν L_F : ℝ) := by
  change 0 < ν / (4 * ((L_F : ℝ) + 1) ^ 2); positivity

lemma prepStepTime_contract {ν : ℝ} (hν : 0 < ν) (L_F : ℝ≥0) :
    Real.sqrt ((prepStepTime hν L_F : ℝ) / ν) * (L_F : ℝ) ≤ 1 / 2 := by
  have hdiv : (prepStepTime hν L_F : ℝ) / ν = (1 / (2 * ((L_F : ℝ) + 1))) ^ 2 := by
    change (ν / (4 * ((L_F : ℝ) + 1) ^ 2)) / ν = _
    have hνne : ν ≠ 0 := ne_of_gt hν
    field_simp [hνne]; ring
  rw [hdiv, Real.sqrt_sq (by positivity)]
  have hpos : 0 < 2 * ((L_F : ℝ) + 1) := by positivity
  rw [one_div_mul_eq_div, div_le_iff₀ hpos]
  linarith

abbrev PathSpace (T₀ : ℝ≥0) := C(Set.Icc (0 : ℝ) (T₀ : ℝ), Velocity)

/-- Extend a path on `[0, T₀]` continuously to `ℝ≥0` by clamping at `T₀`. -/
def extendPath (T₀ : ℝ≥0) (u : PathSpace T₀) (t : ℝ≥0) : Velocity :=
  u ⟨min (T₀ : ℝ) (t : ℝ), ⟨le_min T₀.coe_nonneg t.coe_nonneg, min_le_left _ _⟩⟩

lemma extendPath_continuous (T₀ : ℝ≥0) (u : PathSpace T₀) :
    Continuous (extendPath T₀ u) := by
  refine u.continuous.comp (Continuous.subtype_mk ?_ _)
  exact continuous_const.min NNReal.continuous_coe

lemma extendPath_eq_of_le (T₀ : ℝ≥0) (u : PathSpace T₀) {t : ℝ≥0} (ht : t ≤ T₀) :
    extendPath T₀ u t = u ⟨(t : ℝ), ⟨t.coe_nonneg, ht⟩⟩ := by
  unfold extendPath; congr 1; apply Subtype.ext; exact min_eq_right ht

/-- Local Duhamel operator on `PathSpace (prepStepTime hν L_F)`. -/
def prepDuhamelOp {ν β : ℝ} (hν : 0 < ν) (hβ : 1 < β)
    (f : Velocity) (F : Velocity → Velocity) {L_F : ℝ≥0} (hLipF : LipschitzWith L_F F)
    (u₀ : Velocity) (u : PathSpace (prepStepTime hν L_F)) :
    PathSpace (prepStepTime hν L_F) :=
  ⟨fun t =>
    heatSemigroup ν β (le_of_lt hν) t.1.toNNReal u₀ +
    duhamelForce ν β hν (by linarith) f t.1.toNNReal -
    duhamelSqrt ν β hν hβ (fun s => F (extendPath (prepStepTime hν L_F) u s))
      (hLipF.continuous.comp (extendPath_continuous _ u)) t.1.toNNReal,
  by
    have hto : Continuous (fun t : Set.Icc (0 : ℝ) (prepStepTime hν L_F : ℝ) => t.1.toNNReal) :=
      continuous_real_toNNReal.comp continuous_subtype_val
    have h1 : Continuous (fun t : Set.Icc (0 : ℝ) (prepStepTime hν L_F : ℝ) =>
        heatSemigroup ν β (le_of_lt hν) t.1.toNNReal u₀) :=
      (heatSemigroup_continuous ν β (le_of_lt hν)).comp (hto.prodMk continuous_const)
    have h2 : Continuous (fun t : Set.Icc (0 : ℝ) (prepStepTime hν L_F : ℝ) =>
        duhamelForce ν β hν (by linarith) f t.1.toNNReal) :=
      (duhamelForce_continuous hν (by linarith) f).comp hto
    have h3 : Continuous (fun t : Set.Icc (0 : ℝ) (prepStepTime hν L_F : ℝ) =>
        duhamelSqrt ν β hν hβ (fun s => F (extendPath (prepStepTime hν L_F) u s))
          (hLipF.continuous.comp (extendPath_continuous _ u)) t.1.toNNReal) :=
      (duhamelSqrt_continuous hν hβ (fun s => F (extendPath (prepStepTime hν L_F) u s))
        (hLipF.continuous.comp (extendPath_continuous _ u))).comp hto
    exact (h1.add h2).sub h3⟩

lemma prepDuhamelOp_contracting {ν β : ℝ} (hν : 0 < ν) (hβ : 1 < β)
    (f : Velocity) (F : Velocity → Velocity) {L_F : ℝ≥0} (hLipF : LipschitzWith L_F F)
    (u₀ : Velocity) :
    ContractingWith (1 / 2 : ℝ≥0) (prepDuhamelOp hν hβ f F hLipF u₀) := by
  refine ⟨by norm_num, LipschitzWith.of_dist_le_mul fun u₁ u₂ => ?_⟩
  rw [ContinuousMap.dist_le (by positivity)]
  intro t
  rw [dist_eq_norm]
  have hsub : prepDuhamelOp hν hβ f F hLipF u₀ u₁ t - prepDuhamelOp hν hβ f F hLipF u₀ u₂ t =
      -(duhamelSqrt ν β hν hβ
        (fun s => F (extendPath (prepStepTime hν L_F) u₁ s) - F (extendPath (prepStepTime hν L_F) u₂ s))
        ((hLipF.continuous.comp (extendPath_continuous _ u₁)).sub
          (hLipF.continuous.comp (extendPath_continuous _ u₂))) t.1.toNNReal) := by
    dsimp only [prepDuhamelOp, ContinuousMap.coe_mk]
    have hds := duhamelSqrt_sub hν hβ
      (fun s => F (extendPath (prepStepTime hν L_F) u₁ s))
      (fun s => F (extendPath (prepStepTime hν L_F) u₂ s))
      (hLipF.continuous.comp (extendPath_continuous _ u₁))
      (hLipF.continuous.comp (extendPath_continuous _ u₂)) t.1.toNNReal
    rw [← hds]
    abel
  rw [hsub, norm_neg]
  have hbdd : ∀ s : ℝ≥0, s ≤ t.1.toNNReal →
      ‖F (extendPath (prepStepTime hν L_F) u₁ s) - F (extendPath (prepStepTime hν L_F) u₂ s)‖ ≤ (L_F : ℝ) * dist u₁ u₂ := by
    intro s _
    rw [← dist_eq_norm]
    calc dist (F (extendPath (prepStepTime hν L_F) u₁ s)) (F (extendPath (prepStepTime hν L_F) u₂ s))
        ≤ (L_F : ℝ) * dist (extendPath (prepStepTime hν L_F) u₁ s) (extendPath (prepStepTime hν L_F) u₂ s) := hLipF.dist_le_mul _ _
      _ ≤ (L_F : ℝ) * dist u₁ u₂ :=
          mul_le_mul_of_nonneg_left (ContinuousMap.dist_apply_le_dist _) L_F.coe_nonneg
  have hdiff_cont : Continuous (fun s =>
      F (extendPath (prepStepTime hν L_F) u₁ s) - F (extendPath (prepStepTime hν L_F) u₂ s)) :=
    (hLipF.continuous.comp (extendPath_continuous _ u₁)).sub
      (hLipF.continuous.comp (extendPath_continuous _ u₂))
  have hnorm := duhamelSqrt_norm_le hν hβ (mul_nonneg L_F.coe_nonneg dist_nonneg) hdiff_cont hbdd
  have ht_le : (t.1.toNNReal : ℝ) ≤ (prepStepTime hν L_F : ℝ) := by
    rw [Real.coe_toNNReal t.1 t.2.1]; exact t.2.2
  have hsqrt_le : Real.sqrt ((t.1.toNNReal : ℝ) / ν) ≤ Real.sqrt ((prepStepTime hν L_F : ℝ) / ν) :=
    Real.sqrt_le_sqrt (div_le_div_of_nonneg_right ht_le (le_of_lt hν))
  have hhalf_coe : ((1 / 2 : ℝ≥0) : ℝ) = (1 / 2 : ℝ) := by norm_num
  rw [hhalf_coe]
  calc ‖duhamelSqrt ν β hν hβ _ _ t.1.toNNReal‖
      ≤ Real.sqrt ((t.1.toNNReal : ℝ) / ν) * ((L_F : ℝ) * dist u₁ u₂) := hnorm
    _ ≤ Real.sqrt ((prepStepTime hν L_F : ℝ) / ν) * ((L_F : ℝ) * dist u₁ u₂) :=
        mul_le_mul_of_nonneg_right hsqrt_le (by positivity)
    _ = (Real.sqrt ((prepStepTime hν L_F : ℝ) / ν) * (L_F : ℝ)) * dist u₁ u₂ := by ring
    _ ≤ (1 / 2 : ℝ) * dist u₁ u₂ :=
        mul_le_mul_of_nonneg_right (prepStepTime_contract hν L_F) dist_nonneg

/-- Unique local fixed point on `[0, prepStepTime hν L_F]`. -/
def prepLocalSol {ν β : ℝ} (hν : 0 < ν) (hβ : 1 < β)
    (f : Velocity) (F : Velocity → Velocity) {L_F : ℝ≥0} (hLipF : LipschitzWith L_F F)
    (u₀ : Velocity) : PathSpace (prepStepTime hν L_F) :=
  letI : Nonempty (PathSpace (prepStepTime hν L_F)) := ⟨ContinuousMap.const _ 0⟩
  (prepDuhamelOp_contracting hν hβ f F hLipF u₀).fixedPoint (prepDuhamelOp hν hβ f F hLipF u₀)

lemma prepLocalSol_isFixedPt {ν β : ℝ} (hν : 0 < ν) (hβ : 1 < β)
    (f : Velocity) (F : Velocity → Velocity) {L_F : ℝ≥0} (hLipF : LipschitzWith L_F F)
    (u₀ : Velocity) :
    prepDuhamelOp hν hβ f F hLipF u₀ (prepLocalSol hν hβ f F hLipF u₀) =
      prepLocalSol hν hβ f F hLipF u₀ := by
  letI : Nonempty (PathSpace (prepStepTime hν L_F)) := ⟨ContinuousMap.const _ 0⟩
  exact (prepDuhamelOp_contracting hν hβ f F hLipF u₀).fixedPoint_isFixedPt

lemma prepLocalSol_zero {ν β : ℝ} (hν : 0 < ν) (hβ : 1 < β)
    (f : Velocity) (F : Velocity → Velocity) {L_F : ℝ≥0} (hLipF : LipschitzWith L_F F)
    (u₀ : Velocity) :
    prepLocalSol hν hβ f F hLipF u₀ ⟨0, ⟨le_rfl, (prepStepTime hν L_F).coe_nonneg⟩⟩ = u₀ := by
  rw [← prepLocalSol_isFixedPt hν hβ f F hLipF u₀]
  change heatSemigroup ν β (le_of_lt hν) (0 : ℝ).toNNReal u₀ +
    duhamelForce ν β hν (by linarith) f (0 : ℝ).toNNReal -
    duhamelSqrt ν β hν hβ _ _ (0 : ℝ).toNNReal = u₀
  rw [Real.toNNReal_zero, heatSemigroup_zero, duhamelForce_zero, duhamelSqrt_zero]
  simp

lemma prepLocalSol_dist_le {ν β : ℝ} (hν : 0 < ν) (hβ : 1 < β)
    (f : Velocity) (F : Velocity → Velocity) {L_F : ℝ≥0} (hLipF : LipschitzWith L_F F)
    (u₁ u₂ : Velocity) :
    dist (prepLocalSol hν hβ f F hLipF u₁) (prepLocalSol hν hβ f F hLipF u₂) ≤ 2 * dist u₁ u₂ := by
  set p₁ := prepLocalSol hν hβ f F hLipF u₁
  set p₂ := prepLocalSol hν hβ f F hLipF u₂
  have h1 : dist p₁ p₂ ≤ dist u₁ u₂ + (1 / 2 : ℝ) * dist p₁ p₂ := by
    have hfix1 : p₁ = prepDuhamelOp hν hβ f F hLipF u₁ p₁ := (prepLocalSol_isFixedPt hν hβ f F hLipF u₁).symm
    have hfix2 : p₂ = prepDuhamelOp hν hβ f F hLipF u₂ p₂ := (prepLocalSol_isFixedPt hν hβ f F hLipF u₂).symm
    have hmid : dist (prepDuhamelOp hν hβ f F hLipF u₁ p₁) (prepDuhamelOp hν hβ f F hLipF u₂ p₁) ≤ dist u₁ u₂ := by
      rw [ContinuousMap.dist_le dist_nonneg]
      intro t
      rw [dist_eq_norm]
      have hdiff : prepDuhamelOp hν hβ f F hLipF u₁ p₁ t - prepDuhamelOp hν hβ f F hLipF u₂ p₁ t =
          heatSemigroup ν β (le_of_lt hν) t.1.toNNReal (u₁ - u₂) := by
        dsimp [prepDuhamelOp]; rw [map_sub]; abel
      rw [hdiff, dist_eq_norm]
      exact heatSemigroup_norm_le ν β (le_of_lt hν) _ _
    have hcon := (prepDuhamelOp_contracting hν hβ f F hLipF u₂).2.dist_le_mul p₁ p₂
    calc dist p₁ p₂
        = dist (prepDuhamelOp hν hβ f F hLipF u₁ p₁) (prepDuhamelOp hν hβ f F hLipF u₂ p₂) := by
          conv_lhs => rw [hfix1, hfix2]
      _ ≤ dist (prepDuhamelOp hν hβ f F hLipF u₁ p₁) (prepDuhamelOp hν hβ f F hLipF u₂ p₁) +
            dist (prepDuhamelOp hν hβ f F hLipF u₂ p₁) (prepDuhamelOp hν hβ f F hLipF u₂ p₂) :=
          dist_triangle _ _ _
      _ ≤ dist u₁ u₂ + (1 / 2 : ℝ) * dist p₁ p₂ := by
          have hcon' : dist (prepDuhamelOp hν hβ f F hLipF u₂ p₁) (prepDuhamelOp hν hβ f F hLipF u₂ p₂) ≤
              (1 / 2 : ℝ) * dist p₁ p₂ := by simpa using hcon
          linarith
  linarith

lemma prepLocalSol_ode {ν β : ℝ} (hν : 0 < ν) (hβ : 1 < β)
    (f : Velocity) (F : Velocity → Velocity) {L_F : ℝ≥0} (hLipF : LipschitzWith L_F F)
    (u₀ : Velocity) (t : Set.Icc (0 : ℝ) (prepStepTime hν L_F : ℝ)) (k : Mode) (j : Fin 2) :
    let u := extendPath (prepStepTime hν L_F) (prepLocalSol hν hβ f F hLipF u₀)
    (u t.1.toNNReal).val k j = u₀.val k j +
      ∫ s in (0 : ℝ)..t.1,
        (f.val k j - ((ν * eigenvalue k ^ β : ℝ) : ℂ) * (u s.toNNReal).val k j -
          preparedAdvection F (u s.toNNReal) k j) := by
  intro u
  let T₀ := prepStepTime hν L_F
  let z : ℝ → ℂ := fun s => (u s.toNNReal).val k j
  let g : ℝ → ℂ := fun s => f.val k j - preparedAdvection F (u s.toNNReal) k j
  have hg_cont : Continuous g := by
    dsimp [g, preparedAdvection]
    exact continuous_const.sub (continuous_const.mul
      ((continuous_vel_coord k j).comp (hLipF.continuous.comp ((extendPath_continuous T₀ _).comp continuous_real_toNNReal))))
  have hduh : ∀ r ∈ Set.Icc (0 : ℝ) (T₀ : ℝ),
      z r = (Real.exp (-(ν * eigenvalue k ^ β) * r) : ℂ) * z 0 +
        ∫ s in (0 : ℝ)..r, (Real.exp (-(ν * eigenvalue k ^ β) * (r - s)) : ℂ) * g s := by
    intro r hr
    have hr_nn : (r.toNNReal : ℝ) = r := Real.coe_toNNReal r hr.1
    have hr_le : r.toNNReal ≤ T₀ := by change (r.toNNReal : ℝ) ≤ (T₀ : ℝ); rw [hr_nn]; exact hr.2
    have hfix := congrArg (fun p : PathSpace T₀ => (p ⟨r, hr⟩).val k j)
      (prepLocalSol_isFixedPt hν hβ f F hLipF u₀).symm
    have hz_eq : z r = (prepLocalSol hν hβ f F hLipF u₀ ⟨r, hr⟩).val k j := by
      dsimp only [z, u]; rw [extendPath_eq_of_le (prepStepTime hν L_F) _ hr_le]; simp only [hr_nn]
    have hz0 : z 0 = u₀.val k j := by
      dsimp only [z, u]; rw [Real.toNNReal_zero, extendPath_eq_of_le (prepStepTime hν L_F) _ (prepStepTime hν L_F).coe_nonneg]
      exact congrArg (fun v : Velocity => v.val k j) (prepLocalSol_zero hν hβ f F hLipF u₀)
    rw [hz_eq, hz0, hfix]
    dsimp only [prepDuhamelOp, ContinuousMap.coe_mk]
    have hval_split : ∀ a b c : Velocity, (a + b - c).val k j = a.val k j + b.val k j - c.val k j :=
      fun _ _ _ => rfl
    rw [hval_split, heatSemigroup_apply_mode, duhamelForce_mode_eq_integral, duhamelSqrt_apply_coord]
    have hsmul_apply : ∀ (c : ℂ) (v : FourierVector), (c • v) j = c * v j := fun _ _ => rfl
    rw [hsmul_apply]
    have hneg : -ν * eigenvalue k ^ β = -(ν * eigenvalue k ^ β) := by ring
    simp only [hr_nn, hneg]
    have h1_int : IntervalIntegrable (fun s : ℝ =>
        (Real.exp (-(ν * eigenvalue k ^ β) * (r - s)) : ℂ) * f.val k j) volume 0 r :=
      ((Complex.continuous_ofReal.comp
        (Real.continuous_exp.comp (continuous_const.mul (continuous_const.sub continuous_id)))).mul
        continuous_const).intervalIntegrable 0 r
    have h2_int : IntervalIntegrable (fun s : ℝ =>
        (Real.exp (-(ν * eigenvalue k ^ β) * (r - s)) : ℂ) * (Real.sqrt (eigenvalue k) : ℂ) *
          (F (u s.toNNReal)).val k j) volume 0 r :=
      (((Complex.continuous_ofReal.comp
        (Real.continuous_exp.comp (continuous_const.mul (continuous_const.sub continuous_id)))).mul
        continuous_const).mul
        ((continuous_vel_coord k j).comp (hLipF.continuous.comp ((extendPath_continuous T₀ _).comp continuous_real_toNNReal)))).intervalIntegrable 0 r
    rw [add_sub_assoc, ← intervalIntegral.integral_sub h1_int h2_int]
    congr 1
    refine intervalIntegral.integral_congr fun s _ => ?_
    dsimp only [g, u, preparedAdvection]; ring
  have hode := duhamel_to_ode_integral_of_continuous T₀.coe_nonneg hg_cont.continuousOn hduh t.1 t.2
  have hz0 : z 0 = u₀.val k j := by
    dsimp only [z, u]; rw [Real.toNNReal_zero, extendPath_eq_of_le (prepStepTime hν L_F) _ (prepStepTime hν L_F).coe_nonneg]
    exact congrArg (fun v : Velocity => v.val k j) (prepLocalSol_zero hν hβ f F hLipF u₀)
  rw [hz0] at hode
  dsimp only [z, g] at hode
  rw [hode]
  congr 1
  refine intervalIntegral.integral_congr fun s _ => ?_
  ring

lemma prepLocalSol_unique {ν β : ℝ} (hν : 0 < ν) (hβ : 1 < β)
    (f : Velocity) (F : Velocity → Velocity) {L_F : ℝ≥0} (hLipF : LipschitzWith L_F F)
    (u₀ : Velocity) {v : ℝ≥0 → Velocity} (hv_cont : Continuous v) (hv0 : v 0 = u₀)
    (hv_ode : ∀ (t : ℝ≥0), t ≤ prepStepTime hν L_F → ∀ (k : Mode) (j : Fin 2),
      (v t).val k j = u₀.val k j + ∫ s in (0 : ℝ)..(t : ℝ),
        (f.val k j - ((ν * eigenvalue k ^ β : ℝ) : ℂ) * (v s.toNNReal).val k j -
          preparedAdvection F (v s.toNNReal) k j)) :
    ∀ t : Set.Icc (0 : ℝ) (prepStepTime hν L_F : ℝ),
      v t.1.toNNReal = prepLocalSol hν hβ f F hLipF u₀ t := by
  set T₀ := prepStepTime hν L_F
  let vp : PathSpace T₀ := ⟨fun t => v t.1.toNNReal, hv_cont.comp (continuous_real_toNNReal.comp continuous_subtype_val)⟩
  have hfix : Function.IsFixedPt (prepDuhamelOp hν hβ f F hLipF u₀) vp := by
    ext1 t
    apply vel_ext; intro k j
    let z : ℝ → ℂ := fun s => (v s.toNNReal).val k j
    let g : ℝ → ℂ := fun s => f.val k j - preparedAdvection F (v s.toNNReal) k j
    have hz_cont : Continuous z :=
      (continuous_vel_coord k j).comp (hv_cont.comp continuous_real_toNNReal)
    have hg_cont : Continuous g := by
      dsimp [g, preparedAdvection]
      exact continuous_const.sub (continuous_const.mul
        ((continuous_vel_coord k j).comp (hLipF.continuous.comp (hv_cont.comp continuous_real_toNNReal))))
    have hode : ∀ r ∈ Set.Icc (0 : ℝ) (T₀ : ℝ),
        z r = z 0 + ∫ s in (0 : ℝ)..r, (-((ν * eigenvalue k ^ β : ℝ) : ℂ) * z s + g s) := by
      intro r hr
      have hr_nn : (r.toNNReal : ℝ) = r := Real.coe_toNNReal r hr.1
      have hr_le : r.toNNReal ≤ T₀ := by change (r.toNNReal : ℝ) ≤ (T₀ : ℝ); rw [hr_nn]; exact hr.2
      have h := hv_ode r.toNNReal hr_le k j
      rw [hr_nn] at h
      have hz0 : z 0 = u₀.val k j := by dsimp [z]; rw [Real.toNNReal_zero, hv0]
      rw [hz0]; dsimp [z]
      rw [h]; congr 1
      refine intervalIntegral.integral_congr fun s _ => ?_
      dsimp [g]; ring
    have hduh := ode_integral_to_duhamel_of_integrable T₀.coe_nonneg hz_cont.continuousOn
      (hg_cont.intervalIntegrable 0 (T₀ : ℝ)) hode t.1 t.2
    have hz0 : z 0 = u₀.val k j := by dsimp [z]; rw [Real.toNNReal_zero, hv0]
    rw [hz0] at hduh
    dsimp only [prepDuhamelOp, ContinuousMap.coe_mk]
    have hval_split : ∀ a b c : Velocity, (a + b - c).val k j = a.val k j + b.val k j - c.val k j :=
      fun _ _ _ => rfl
    rw [hval_split, heatSemigroup_apply_mode, duhamelForce_mode_eq_integral, duhamelSqrt_apply_coord]
    have hsmul_apply : ∀ (c : ℂ) (v : FourierVector), (c • v) j = c * v j := fun _ _ => rfl
    rw [hsmul_apply]
    have ht_nn : (t.1.toNNReal : ℝ) = t.1 := Real.coe_toNNReal t.1 t.2.1
    have hneg : -ν * eigenvalue k ^ β = -(ν * eigenvalue k ^ β) := by ring
    simp only [ht_nn, hneg]
    have h1_int : IntervalIntegrable (fun s : ℝ =>
        (Real.exp (-(ν * eigenvalue k ^ β) * (t.1 - s)) : ℂ) * f.val k j) volume 0 t.1 :=
      ((Complex.continuous_ofReal.comp
        (Real.continuous_exp.comp (continuous_const.mul (continuous_const.sub continuous_id)))).mul
        continuous_const).intervalIntegrable 0 t.1
    have h2_int : IntervalIntegrable (fun s : ℝ =>
        (Real.exp (-(ν * eigenvalue k ^ β) * (t.1 - s)) : ℂ) * (Real.sqrt (eigenvalue k) : ℂ) *
          (F (extendPath T₀ vp s.toNNReal)).val k j) volume 0 t.1 :=
      (((Complex.continuous_ofReal.comp
        (Real.continuous_exp.comp (continuous_const.mul (continuous_const.sub continuous_id)))).mul
        continuous_const).mul
        ((continuous_vel_coord k j).comp (hLipF.continuous.comp ((extendPath_continuous T₀ vp).comp continuous_real_toNNReal)))).intervalIntegrable 0 t.1
    rw [add_sub_assoc, ← intervalIntegral.integral_sub h1_int h2_int]
    change (Real.exp (-(ν * eigenvalue k ^ β) * t.1) : ℂ) * u₀.val k j + _ = z t.1
    rw [hduh]; congr 1
    refine intervalIntegral.integral_congr fun s hs => ?_
    rw [Set.uIcc_of_le t.2.1] at hs
    have hs_le : s.toNNReal ≤ T₀ := by
      change (s.toNNReal : ℝ) ≤ (T₀ : ℝ)
      rw [Real.coe_toNNReal s hs.1]; exact le_trans hs.2 t.2.2
    have hext : extendPath T₀ vp s.toNNReal = v s.toNNReal := by
      rw [extendPath_eq_of_le T₀ vp hs_le]
      change v (s.toNNReal : ℝ).toNNReal = v s.toNNReal
      rw [Real.toNNReal_coe]
    rw [hext]; dsimp [g, preparedAdvection]; ring
  letI : Nonempty (PathSpace T₀) := ⟨ContinuousMap.const _ 0⟩
  have heq := (prepDuhamelOp_contracting hν hβ f F hLipF u₀).fixedPoint_unique hfix
  intro t
  exact congrArg (fun p : PathSpace T₀ => p t) heq

/-- Single step map `u ↦ prepLocalSol u T₀`. -/
def prepStep {ν β : ℝ} (hν : 0 < ν) (hβ : 1 < β)
    (f : Velocity) (F : Velocity → Velocity) {L_F : ℝ≥0} (hLipF : LipschitzWith L_F F)
    (u : Velocity) : Velocity :=
  prepLocalSol hν hβ f F hLipF u ⟨(prepStepTime hν L_F : ℝ), ⟨(prepStepTime hν L_F).coe_nonneg, le_rfl⟩⟩

lemma prepStep_lipschitz {ν β : ℝ} (hν : 0 < ν) (hβ : 1 < β)
    (f : Velocity) (F : Velocity → Velocity) {L_F : ℝ≥0} (hLipF : LipschitzWith L_F F) :
    LipschitzWith 2 (prepStep hν hβ f F hLipF) := by
  refine LipschitzWith.of_dist_le_mul fun u₁ u₂ => ?_
  calc dist (prepStep hν hβ f F hLipF u₁) (prepStep hν hβ f F hLipF u₂)
      ≤ dist (prepLocalSol hν hβ f F hLipF u₁) (prepLocalSol hν hβ f F hLipF u₂) :=
        ContinuousMap.dist_apply_le_dist _
    _ ≤ 2 * dist u₁ u₂ := prepLocalSol_dist_le hν hβ f F hLipF u₁ u₂

/-- Global flow defined by iterating `prepStep` and evaluating `prepLocalSol` on the remainder. -/
def prepFlow {ν β : ℝ} (hν : 0 < ν) (hβ : 1 < β)
    (f : Velocity) (F : Velocity → Velocity) {L_F : ℝ≥0} (hLipF : LipschitzWith L_F F) : Flow :=
  fun t u =>
    let T₀ := prepStepTime hν L_F
    let n := Nat.floor ((t : ℝ) / (T₀ : ℝ))
    let r : ℝ := (t : ℝ) - (n : ℝ) * (T₀ : ℝ)
    have hT₀ : 0 < (T₀ : ℝ) := prepStepTime_pos hν L_F
    have hr1 : 0 ≤ r := by
      have hle : (n : ℝ) ≤ (t : ℝ) / (T₀ : ℝ) := Nat.floor_le (div_nonneg t.coe_nonneg (le_of_lt hT₀))
      have := (le_div_iff₀ hT₀).mp hle
      dsimp [r]; linarith
    have hr2 : r ≤ (T₀ : ℝ) := by
      have hlt : (t : ℝ) / (T₀ : ℝ) < (n : ℝ) + 1 := Nat.lt_floor_add_one _
      have := (div_lt_iff₀ hT₀).mp hlt
      dsimp [r]; linarith
    prepLocalSol hν hβ f F hLipF ((prepStep hν hβ f F hLipF)^[n] u) ⟨r, ⟨hr1, hr2⟩⟩

lemma prepFlow_on_interval {ν β : ℝ} (hν : 0 < ν) (hβ : 1 < β)
    (f : Velocity) (F : Velocity → Velocity) {L_F : ℝ≥0} (hLipF : LipschitzWith L_F F)
    (u : Velocity) (n : ℕ) (t : ℝ≥0)
    (h1 : (n : ℝ) * (prepStepTime hν L_F : ℝ) ≤ (t : ℝ))
    (h2 : (t : ℝ) ≤ ((n + 1 : ℕ) : ℝ) * (prepStepTime hν L_F : ℝ)) :
    prepFlow hν hβ f F hLipF t u =
      prepLocalSol hν hβ f F hLipF ((prepStep hν hβ f F hLipF)^[n] u)
        ⟨(t : ℝ) - (n : ℝ) * (prepStepTime hν L_F : ℝ),
          ⟨by linarith, by push_cast at h2; linarith⟩⟩ := by
  set T₀ := prepStepTime hν L_F
  have hT₀ : 0 < (T₀ : ℝ) := prepStepTime_pos hν L_F
  have harg : ∀ (m₁ m₂ : ℕ) (_ : m₁ = m₂) (r₁ r₂ : ℝ)
      (hr₁ : r₁ ∈ Set.Icc (0 : ℝ) (T₀ : ℝ)) (hr₂ : r₂ ∈ Set.Icc (0 : ℝ) (T₀ : ℝ)),
      r₁ = r₂ → prepLocalSol hν hβ f F hLipF ((prepStep hν hβ f F hLipF)^[m₁] u) ⟨r₁, hr₁⟩ =
        prepLocalSol hν hβ f F hLipF ((prepStep hν hβ f F hLipF)^[m₂] u) ⟨r₂, hr₂⟩ := by
    rintro m₁ _ rfl r₁ _ hr₁ hr₂ rfl; rfl
  rcases lt_or_eq_of_le h2 with hlt | heq
  · have hfl : Nat.floor ((t : ℝ) / (T₀ : ℝ)) = n := by
      rw [Nat.floor_eq_iff (div_nonneg t.coe_nonneg (le_of_lt hT₀))]
      refine ⟨(le_div_iff₀ hT₀).mpr h1, (div_lt_iff₀ hT₀).mpr ?_⟩
      push_cast at hlt; linarith
    exact harg _ n hfl _ _ _ _ (by rw [hfl])
  · have hfl : Nat.floor ((t : ℝ) / (T₀ : ℝ)) = n + 1 := by
      rw [Nat.floor_eq_iff (div_nonneg t.coe_nonneg (le_of_lt hT₀))]
      rw [heq, mul_div_cancel_right₀ _ (ne_of_gt hT₀)]
      exact ⟨le_rfl, by push_cast; linarith⟩
    have hr0 : (t : ℝ) - ((Nat.floor ((t : ℝ) / (T₀ : ℝ)) : ℕ) : ℝ) * (T₀ : ℝ) = 0 := by
      rw [hfl, heq]; ring
    have h1eq := harg _ (n + 1) hfl _ 0
      (by rw [hr0]; exact ⟨le_rfl, T₀.coe_nonneg⟩) ⟨le_rfl, T₀.coe_nonneg⟩ hr0
    have h2eq := harg n n rfl (T₀ : ℝ) ((t : ℝ) - (n : ℝ) * (T₀ : ℝ))
      ⟨T₀.coe_nonneg, le_rfl⟩ ⟨by linarith, by push_cast at h2; linarith⟩
      (by rw [heq]; push_cast; ring)
    calc prepFlow hν hβ f F hLipF t u
        = prepLocalSol hν hβ f F hLipF ((prepStep hν hβ f F hLipF)^[n + 1] u)
            ⟨0, ⟨le_rfl, T₀.coe_nonneg⟩⟩ := h1eq
      _ = (prepStep hν hβ f F hLipF)^[n + 1] u := prepLocalSol_zero hν hβ f F hLipF _
      _ = prepLocalSol hν hβ f F hLipF ((prepStep hν hβ f F hLipF)^[n] u)
            ⟨(T₀ : ℝ), ⟨T₀.coe_nonneg, le_rfl⟩⟩ := Function.iterate_succ_apply' _ n u
      _ = _ := h2eq

/-- Main global well-posedness theorem for any globally Lipschitz prepared nonlinearity `F`. -/
theorem exists_prepared_semigroup
    {ν β : ℝ} (hν : 0 < ν) (hβ : 1 < β)
    (f : Velocity) (F : Velocity → Velocity) {L_F : ℝ≥0}
    (hLipF : LipschitzWith L_F F) :
    ∃ S : Flow,
      IsSolutionSemigroup ν β f (preparedAdvection F) S ∧
      (∀ T : ℝ≥0, ∃ C : ℝ≥0, ∀ t ≤ T, LipschitzWith C (S t)) := by
  set T₀ := prepStepTime hν L_F
  have hT₀ : 0 < (T₀ : ℝ) := prepStepTime_pos hν L_F
  let S : Flow := prepFlow hν hβ f F hLipF
  -- 1. Lipschitz bound on [0, T]
  have hSLip : ∀ T : ℝ≥0, ∃ C : ℝ≥0, ∀ t ≤ T, LipschitzWith C (S t) := by
    intro T
    set N := Nat.floor ((T : ℝ) / (T₀ : ℝ))
    refine ⟨2 ^ (N + 1), fun t ht => ?_⟩
    set n := Nat.floor ((t : ℝ) / (T₀ : ℝ))
    have hn_le : n ≤ N := Nat.floor_mono (div_le_div_of_nonneg_right ht (le_of_lt hT₀))
    have hstep_n : LipschitzWith (2 ^ n) ((prepStep hν hβ f F hLipF)^[n]) :=
      (prepStep_lipschitz hν hβ f F hLipF).iterate n
    refine LipschitzWith.of_dist_le_mul fun u₁ u₂ => ?_
    have hr1 : 0 ≤ (t : ℝ) - (n : ℝ) * (T₀ : ℝ) := by
      have := (le_div_iff₀ hT₀).mp (Nat.floor_le (div_nonneg t.coe_nonneg (le_of_lt hT₀)))
      linarith
    have hr2 : (t : ℝ) - (n : ℝ) * (T₀ : ℝ) ≤ (T₀ : ℝ) := by
      have := (div_lt_iff₀ hT₀).mp (Nat.lt_floor_add_one ((t : ℝ) / (T₀ : ℝ)))
      linarith
    have hpt : dist (S t u₁) (S t u₂) ≤
        dist (prepLocalSol hν hβ f F hLipF ((prepStep hν hβ f F hLipF)^[n] u₁))
             (prepLocalSol hν hβ f F hLipF ((prepStep hν hβ f F hLipF)^[n] u₂)) :=
      ContinuousMap.dist_apply_le_dist _
    have hpow_le : ((2 : ℝ≥0) ^ (n + 1) : ℝ) ≤ ((2 : ℝ≥0) ^ (N + 1) : ℝ) := by
      exact_mod_cast pow_le_pow_right₀ (by norm_num : (1 : ℝ≥0) ≤ 2) (Nat.add_le_add_right hn_le 1)
    calc dist (S t u₁) (S t u₂)
        ≤ 2 * dist ((prepStep hν hβ f F hLipF)^[n] u₁) ((prepStep hν hβ f F hLipF)^[n] u₂) :=
          le_trans hpt (prepLocalSol_dist_le hν hβ f F hLipF _ _)
      _ ≤ 2 * (((2 : ℝ≥0) ^ n : ℝ) * dist u₁ u₂) :=
          mul_le_mul_of_nonneg_left (hstep_n.dist_le_mul u₁ u₂) (by norm_num)
      _ = ((2 : ℝ≥0) ^ (n + 1) : ℝ) * dist u₁ u₂ := by push_cast; ring
      _ ≤ ((2 : ℝ≥0) ^ (N + 1) : ℝ) * dist u₁ u₂ :=
          mul_le_mul_of_nonneg_right hpow_le dist_nonneg
  -- 2. Time continuity of t ↦ S t u
  have htime_cont : ∀ u : Velocity, Continuous (fun t : ℝ≥0 => S t u) := by
    intro u
    -- Show ContinuousOn on [0, N * T₀] for every N by induction on N
    have hon : ∀ N : ℕ, ContinuousOn (fun t : ℝ≥0 => S t u) {t : ℝ≥0 | (t : ℝ) ≤ (N : ℝ) * (T₀ : ℝ)} := by
      intro N
      induction N with
      | zero =>
        intro t ht
        have ht0 : t = 0 := by
          apply Subtype.ext; change (t : ℝ) = 0
          have : (t : ℝ) ≤ 0 := by simpa using ht
          linarith [t.coe_nonneg]
        subst ht0
        exact continuousWithinAt_singleton.mono (fun x hx => by
          apply Subtype.ext; change (x : ℝ) = 0
          have hx0 : (x : ℝ) ≤ 0 := by simpa using hx
          linarith [x.coe_nonneg])
      | succ n ih =>
        let A : Set ℝ≥0 := {t : ℝ≥0 | (t : ℝ) ≤ (n : ℝ) * (T₀ : ℝ)}
        let B : Set ℝ≥0 := {t : ℝ≥0 | (n : ℝ) * (T₀ : ℝ) ≤ (t : ℝ) ∧ (t : ℝ) ≤ ((n + 1 : ℕ) : ℝ) * (T₀ : ℝ)}
        have hA_closed : IsClosed A := isClosed_le NNReal.continuous_coe continuous_const
        have hB_closed : IsClosed B :=
          (isClosed_le continuous_const NNReal.continuous_coe).inter
            (isClosed_le NNReal.continuous_coe continuous_const)
        have hB_cont : ContinuousOn (fun t : ℝ≥0 => S t u) B := by
          let g : ℝ≥0 → Velocity := fun t =>
            extendPath T₀ (prepLocalSol hν hβ f F hLipF ((prepStep hν hβ f F hLipF)^[n] u))
              (((t : ℝ) - (n : ℝ) * (T₀ : ℝ)).toNNReal)
          have hg_cont : Continuous g :=
            (extendPath_continuous T₀ _).comp
              (continuous_real_toNNReal.comp (NNReal.continuous_coe.sub continuous_const))
          refine hg_cont.continuousOn.congr fun t ht => ?_
          dsimp only [S]
          rw [prepFlow_on_interval hν hβ f F hLipF u n t ht.1 ht.2]
          dsimp [g]
          have hsub_nn : 0 ≤ (t : ℝ) - (n : ℝ) * (T₀ : ℝ) := by linarith [ht.1]
          have hsub_le : ((t : ℝ) - (n : ℝ) * (T₀ : ℝ)).toNNReal ≤ T₀ := by
            change (((t : ℝ) - (n : ℝ) * (T₀ : ℝ)).toNNReal : ℝ) ≤ (T₀ : ℝ)
            have ht2 := ht.2; push_cast at ht2
            rw [Real.coe_toNNReal _ hsub_nn]; linarith
          rw [extendPath_eq_of_le T₀ _ hsub_le]
          congr 1; apply Subtype.ext; exact (Real.coe_toNNReal _ hsub_nn).symm
        have hunion : {t : ℝ≥0 | (t : ℝ) ≤ ((n + 1 : ℕ) : ℝ) * (T₀ : ℝ)} ⊆ A ∪ B := by
          intro t ht
          by_cases h : (t : ℝ) ≤ (n : ℝ) * (T₀ : ℝ)
          · exact Or.inl h
          · exact Or.inr ⟨le_of_not_ge h, ht⟩
        exact (ih.union_of_isClosed hB_cont hA_closed hB_closed).mono hunion
    rw [continuous_iff_continuousAt]
    intro t₀
    obtain ⟨N, hN⟩ := exists_nat_gt ((t₀ : ℝ) / (T₀ : ℝ))
    have hlt : (t₀ : ℝ) < (N : ℝ) * (T₀ : ℝ) := (div_lt_iff₀ hT₀).mp hN
    have hmem : {t : ℝ≥0 | (t : ℝ) ≤ (N : ℝ) * (T₀ : ℝ)} ∈ 𝓝 t₀ := by
      have hopen : IsOpen {t : ℝ≥0 | (t : ℝ) < (N : ℝ) * (T₀ : ℝ)} :=
        isOpen_lt NNReal.continuous_coe continuous_const
      exact Filter.mem_of_superset (hopen.mem_nhds hlt) fun t (ht : (t : ℝ) < (N : ℝ) * (T₀ : ℝ)) => le_of_lt ht
    exact (hon N t₀ (le_of_lt hlt)).continuousAt hmem
  -- 3. `solves`: S t u is an IsTrajectory for every u
  have hsolves : ∀ u : Velocity, IsTrajectory ν β f (preparedAdvection F) u (fun t => S t u) := by
    intro u
    have hu0 : S 0 u = u := by
      have h := prepFlow_on_interval hν hβ f F hLipF u 0 0 (by simp) (by simp [T₀.coe_nonneg])
      simpa [prepLocalSol_zero] using h
    refine ⟨htime_cont u, hu0, fun t k j => ?_⟩
    let rhs : ℝ → ℂ := fun s =>
      let v := S s.toNNReal u
      f.val k j - ((ν * eigenvalue k ^ β : ℝ) : ℂ) * v.val k j - preparedAdvection F v k j
    have hrhs_cont : Continuous rhs := by
      dsimp [rhs, preparedAdvection]
      have hS_c : Continuous (fun s : ℝ => S s.toNNReal u) := (htime_cont u).comp continuous_real_toNNReal
      exact (continuous_const.sub (continuous_const.mul ((continuous_vel_coord k j).comp hS_c))).sub
        (continuous_const.mul ((continuous_vel_coord k j).comp (hLipF.continuous.comp hS_c)))
    refine ⟨hrhs_cont.intervalIntegrable 0 (t : ℝ), ?_⟩
    -- Prove the integral identity for all t ≤ N * T₀ by induction on N
    have hind : ∀ N : ℕ, ∀ t : ℝ≥0, (t : ℝ) ≤ (N : ℝ) * (T₀ : ℝ) →
        (S t u).val k j = u.val k j + ∫ s in (0 : ℝ)..(t : ℝ), rhs s := by
      intro N
      induction N with
      | zero =>
        intro t ht
        have ht0 : t = 0 := by
          apply Subtype.ext; change (t : ℝ) = 0
          have ht_le0 : (t : ℝ) ≤ 0 := by simpa using ht
          linarith [t.coe_nonneg]
        subst ht0; simp [hu0]
      | succ n ih =>
        intro t ht
        by_cases hle : (t : ℝ) ≤ (n : ℝ) * (T₀ : ℝ)
        · exact ih t hle
        · have hge : (n : ℝ) * (T₀ : ℝ) ≤ (t : ℝ) := le_of_not_ge hle
          set tn : ℝ≥0 := ⟨(n : ℝ) * (T₀ : ℝ), by positivity⟩
          have htn_eq : (S tn u).val k j = u.val k j + ∫ s in (0 : ℝ)..(tn : ℝ), rhs s :=
            ih tn le_rfl
          have hSn : S tn u = (prepStep hν hβ f F hLipF)^[n] u := by
            dsimp only [S]
            have h := prepFlow_on_interval hν hβ f F hLipF u n tn le_rfl
              (by change (n : ℝ) * (T₀ : ℝ) ≤ ((n + 1 : ℕ) : ℝ) * (T₀ : ℝ); push_cast; nlinarith)
            calc prepFlow hν hβ f F hLipF tn u
                = prepLocalSol hν hβ f F hLipF ((prepStep hν hβ f F hLipF)^[n] u)
                    ⟨(tn : ℝ) - (n : ℝ) * (prepStepTime hν L_F : ℝ), _⟩ := h
              _ = prepLocalSol hν hβ f F hLipF ((prepStep hν hβ f F hLipF)^[n] u)
                    ⟨0, ⟨le_rfl, (prepStepTime hν L_F).coe_nonneg⟩⟩ :=
                  congrArg _ (Subtype.ext (by change (n : ℝ) * (T₀ : ℝ) - (n : ℝ) * (T₀ : ℝ) = 0; ring))
              _ = (prepStep hν hβ f F hLipF)^[n] u := prepLocalSol_zero hν hβ f F hLipF _
          set r : ℝ := (t : ℝ) - (n : ℝ) * (T₀ : ℝ)
          have hr_mem : r ∈ Set.Icc (0 : ℝ) (T₀ : ℝ) := ⟨by linarith, by push_cast at ht; linarith⟩
          have hloc := prepLocalSol_ode hν hβ f F hLipF ((prepStep hν hβ f F hLipF)^[n] u) ⟨r, hr_mem⟩ k j
          have hSt_eq : S t u = extendPath T₀ (prepLocalSol hν hβ f F hLipF ((prepStep hν hβ f F hLipF)^[n] u)) r.toNNReal := by
            dsimp only [S]
            rw [prepFlow_on_interval hν hβ f F hLipF u n t hge ht]
            have hr_le : r.toNNReal ≤ T₀ := by
              change (r.toNNReal : ℝ) ≤ (T₀ : ℝ); rw [Real.coe_toNNReal r hr_mem.1]; exact hr_mem.2
            rw [extendPath_eq_of_le T₀ _ hr_le]
            congr 1; apply Subtype.ext; exact (Real.coe_toNNReal r hr_mem.1).symm
          have hshift_int : ∫ s in (0 : ℝ)..r,
                (f.val k j - ((ν * eigenvalue k ^ β : ℝ) : ℂ) *
                  (extendPath T₀ (prepLocalSol hν hβ f F hLipF ((prepStep hν hβ f F hLipF)^[n] u)) s.toNNReal).val k j -
                  preparedAdvection F
                    (extendPath T₀ (prepLocalSol hν hβ f F hLipF ((prepStep hν hβ f F hLipF)^[n] u)) s.toNNReal) k j) =
              ∫ s in (tn : ℝ)..(t : ℝ), rhs s := by
            have hcomp := intervalIntegral.integral_comp_add_left rhs ((n : ℝ) * (T₀ : ℝ)) (a := (0 : ℝ)) (b := r)
            have hhi : (n : ℝ) * (T₀ : ℝ) + r = (t : ℝ) := by dsimp [r]; ring
            rw [add_zero, hhi] at hcomp
            have htn_coe : (tn : ℝ) = (n : ℝ) * (T₀ : ℝ) := rfl
            rw [htn_coe, ← hcomp]
            refine intervalIntegral.integral_congr fun s hs => ?_
            rw [Set.uIcc_of_le hr_mem.1] at hs
            have hs_le : s.toNNReal ≤ T₀ := by
              change (s.toNNReal : ℝ) ≤ (T₀ : ℝ); rw [Real.coe_toNNReal s hs.1]; exact le_trans hs.2 hr_mem.2
            have heq_s : extendPath T₀ (prepLocalSol hν hβ f F hLipF ((prepStep hν hβ f F hLipF)^[n] u)) s.toNNReal =
                S ((n : ℝ) * (T₀ : ℝ) + s).toNNReal u := by
              dsimp only [S]
              have harg_nn : 0 ≤ (n : ℝ) * (T₀ : ℝ) + s := by linarith [hs.1, mul_nonneg (Nat.cast_nonneg n) T₀.coe_nonneg]
              have h1' : (n : ℝ) * (T₀ : ℝ) ≤ (((n : ℝ) * (T₀ : ℝ) + s).toNNReal : ℝ) := by
                rw [Real.coe_toNNReal _ harg_nn]; linarith [hs.1]
              have h2' : (((n : ℝ) * (T₀ : ℝ) + s).toNNReal : ℝ) ≤ ((n + 1 : ℕ) : ℝ) * (T₀ : ℝ) := by
                rw [Real.coe_toNNReal _ harg_nn]; push_cast; linarith [hs.2, hr_mem.2]
              rw [prepFlow_on_interval hν hβ f F hLipF u n _ h1' h2', extendPath_eq_of_le T₀ _ hs_le]
              congr 1; apply Subtype.ext
              change (s.toNNReal : ℝ) = (((n : ℝ) * (T₀ : ℝ) + s).toNNReal : ℝ) - (n : ℝ) * (T₀ : ℝ)
              rw [Real.coe_toNNReal _ hs.1, Real.coe_toNNReal _ harg_nn]; ring
            dsimp [rhs]; rw [heq_s]
          rw [hSt_eq, hloc, hshift_int, ← hSn, htn_eq, add_assoc,
            intervalIntegral.integral_add_adjacent_intervals
              (hrhs_cont.intervalIntegrable 0 (tn : ℝ)) (hrhs_cont.intervalIntegrable (tn : ℝ) (t : ℝ))]
    obtain ⟨N, hN⟩ := exists_nat_ge ((t : ℝ) / (T₀ : ℝ))
    exact hind N t ((div_le_iff₀ hT₀).mp hN)
  -- 4. `unique`: any IsTrajectory equals fun t => S t u
  have hunique : ∀ u v, IsTrajectory ν β f (preparedAdvection F) u v → v = fun t => S t u := by
    intro u v ⟨hv_cont, hv0, hv_int⟩
    have hind : ∀ N : ℕ, ∀ t : ℝ≥0, (t : ℝ) ≤ (N : ℝ) * (T₀ : ℝ) → v t = S t u := by
      intro N
      induction N with
      | zero =>
        intro t ht
        have ht0 : t = 0 := by
          apply Subtype.ext; change (t : ℝ) = 0
          have ht_le0 : (t : ℝ) ≤ 0 := by simpa using ht
          linarith [t.coe_nonneg]
        subst ht0
        have hS0 : S 0 u = u := (hsolves u).2.1
        rw [hv0, hS0]
      | succ n ih =>
        intro t ht
        by_cases hle : (t : ℝ) ≤ (n : ℝ) * (T₀ : ℝ)
        · exact ih t hle
        · have hge : (n : ℝ) * (T₀ : ℝ) ≤ (t : ℝ) := le_of_not_ge hle
          set tn : ℝ≥0 := ⟨(n : ℝ) * (T₀ : ℝ), by positivity⟩
          have hv_tn : v tn = (prepStep hν hβ f F hLipF)^[n] u := by
            rw [ih tn le_rfl]
            dsimp only [S]
            have h := prepFlow_on_interval hν hβ f F hLipF u n tn le_rfl
              (by change (n : ℝ) * (T₀ : ℝ) ≤ ((n + 1 : ℕ) : ℝ) * (T₀ : ℝ); push_cast; nlinarith)
            calc prepFlow hν hβ f F hLipF tn u
                = prepLocalSol hν hβ f F hLipF ((prepStep hν hβ f F hLipF)^[n] u)
                    ⟨(tn : ℝ) - (n : ℝ) * (prepStepTime hν L_F : ℝ), _⟩ := h
              _ = prepLocalSol hν hβ f F hLipF ((prepStep hν hβ f F hLipF)^[n] u)
                    ⟨0, ⟨le_rfl, (prepStepTime hν L_F).coe_nonneg⟩⟩ :=
                  congrArg _ (Subtype.ext (by change (n : ℝ) * (T₀ : ℝ) - (n : ℝ) * (T₀ : ℝ) = 0; ring))
              _ = (prepStep hν hβ f F hLipF)^[n] u := prepLocalSol_zero hν hβ f F hLipF _
          let w : ℝ≥0 → Velocity := fun r => v (tn + r)
          have hw_cont : Continuous w := hv_cont.comp (continuous_const.add continuous_id)
          have hw0 : w 0 = (prepStep hν hβ f F hLipF)^[n] u := by dsimp [w]; rw [add_zero, hv_tn]
          have hw_ode : ∀ r : ℝ≥0, r ≤ T₀ → ∀ k j,
              (w r).val k j = ((prepStep hν hβ f F hLipF)^[n] u).val k j +
                ∫ s in (0 : ℝ)..(r : ℝ),
                  (f.val k j - ((ν * eigenvalue k ^ β : ℝ) : ℂ) * (w s.toNNReal).val k j -
                    preparedAdvection F (w s.toNNReal) k j) := by
            intro r _ k j
            have h1 := (hv_int tn k j).2
            have h2 := (hv_int (tn + r) k j).2
            have hi1 := (hv_int tn k j).1
            have hi2 := (hv_int (tn + r) k j).1
            have hsub_int : ∫ s in (tn : ℝ)..((tn + r : ℝ≥0) : ℝ),
                (f.val k j - ((ν * eigenvalue k ^ β : ℝ) : ℂ) * (v s.toNNReal).val k j -
                  preparedAdvection F (v s.toNNReal) k j) =
                (v (tn + r)).val k j - (v tn).val k j := by
              have hmid : IntervalIntegrable (fun s : ℝ =>
                  f.val k j - ((ν * eigenvalue k ^ β : ℝ) : ℂ) * (v s.toNNReal).val k j -
                    preparedAdvection F (v s.toNNReal) k j) volume (tn : ℝ) ((tn + r : ℝ≥0) : ℝ) :=
                hi2.mono_set (by
                  rw [Set.uIcc_of_le (by push_cast; linarith [r.coe_nonneg]),
                    Set.uIcc_of_le (NNReal.coe_nonneg (tn + r))]
                  exact Set.Icc_subset_Icc_left tn.coe_nonneg)
              have hadd := intervalIntegral.integral_add_adjacent_intervals hi1 hmid
              dsimp only at h1 h2 hadd
              linear_combination hadd + h1 - h2
            rw [← hv_tn]; dsimp [w]
            have hshift := intervalIntegral.integral_comp_add_left
              (fun s : ℝ => f.val k j - ((ν * eigenvalue k ^ β : ℝ) : ℂ) * (v s.toNNReal).val k j -
                preparedAdvection F (v s.toNNReal) k j) (tn : ℝ) (a := (0 : ℝ)) (b := (r : ℝ))
            rw [add_zero] at hshift
            have hup : (tn : ℝ) + (r : ℝ) = ((tn + r : ℝ≥0) : ℝ) := by push_cast; rfl
            rw [hup, hsub_int] at hshift
            have hcongr : ∫ s in (0 : ℝ)..(r : ℝ),
                  (f.val k j - ((ν * eigenvalue k ^ β : ℝ) : ℂ) * (v (tn + s.toNNReal)).val k j -
                    preparedAdvection F (v (tn + s.toNNReal)) k j) =
                ∫ s in (0 : ℝ)..(r : ℝ),
                  (f.val k j - ((ν * eigenvalue k ^ β : ℝ) : ℂ) * (v ((tn : ℝ) + s).toNNReal).val k j -
                    preparedAdvection F (v ((tn : ℝ) + s).toNNReal) k j) := by
              refine intervalIntegral.integral_congr fun s hs => ?_
              rw [Set.uIcc_of_le r.coe_nonneg] at hs
              have hnn : tn + s.toNNReal = ((tn : ℝ) + s).toNNReal := by
                rw [← NNReal.coe_inj, NNReal.coe_add, Real.coe_toNNReal s hs.1,
                  Real.coe_toNNReal _ (by linarith [tn.coe_nonneg, hs.1])]
              rw [hnn]
            rw [hcongr, hshift]; ring
          set r : ℝ := (t : ℝ) - (n : ℝ) * (T₀ : ℝ)
          have hr_mem : r ∈ Set.Icc (0 : ℝ) (T₀ : ℝ) := ⟨by linarith, by push_cast at ht; linarith⟩
          have heq := prepLocalSol_unique hν hβ f F hLipF ((prepStep hν hβ f F hLipF)^[n] u)
            hw_cont hw0 hw_ode ⟨r, hr_mem⟩
          have ht_eq : tn + r.toNNReal = t := by
            rw [← NNReal.coe_inj, NNReal.coe_add, Real.coe_toNNReal r hr_mem.1]
            change (n : ℝ) * (T₀ : ℝ) + r = (t : ℝ)
            dsimp only [r]; ring
          dsimp only [S]
          rw [prepFlow_on_interval hν hβ f F hLipF u n t hge ht]
          dsimp only [w] at heq
          rw [ht_eq] at heq
          exact heq
    funext t
    obtain ⟨N, hN⟩ := exists_nat_ge ((t : ℝ) / (T₀ : ℝ))
    exact hind N t ((div_le_iff₀ hT₀).mp hN)
  -- 5. Joint continuity & semigroup law
  have hzero : ∀ u, S 0 u = u := fun u => (hsolves u).2.1
  have hadd : ∀ t s u, S (t + s) u = S t (S s u) := by
    intro t s u
    let w : ℝ≥0 → Velocity := fun r => S (r + s) u
    have hw_traj : IsTrajectory ν β f (preparedAdvection F) (S s u) w := by
      refine ⟨(htime_cont u).comp (continuous_id.add continuous_const), by simp [w], fun r k j => ?_⟩
      have h1 := (hsolves u).2.2 s k j
      have h2 := (hsolves u).2.2 (r + s) k j
      have hmid : IntervalIntegrable (fun τ : ℝ =>
          f.val k j - ((ν * eigenvalue k ^ β : ℝ) : ℂ) * (S τ.toNNReal u).val k j -
            preparedAdvection F (S τ.toNNReal u) k j) volume (s : ℝ) ((r + s : ℝ≥0) : ℝ) :=
        h2.1.mono_set (by
          rw [Set.uIcc_of_le (by push_cast; linarith [r.coe_nonneg]),
            Set.uIcc_of_le (NNReal.coe_nonneg (r + s))]
          exact Set.Icc_subset_Icc_left s.coe_nonneg)
      have hcomp := intervalIntegral.integral_comp_add_right
        (fun τ : ℝ => f.val k j - ((ν * eigenvalue k ^ β : ℝ) : ℂ) * (S τ.toNNReal u).val k j -
          preparedAdvection F (S τ.toNNReal u) k j) (s : ℝ) (a := (0 : ℝ)) (b := (r : ℝ))
      have hshift_int : IntervalIntegrable (fun τ : ℝ =>
          f.val k j - ((ν * eigenvalue k ^ β : ℝ) : ℂ) * (w τ.toNNReal).val k j -
            preparedAdvection F (w τ.toNNReal) k j) volume 0 (r : ℝ) := by
        have hcont_w : Continuous (fun τ : ℝ => w τ.toNNReal) :=
          ((htime_cont u).comp (continuous_id.add continuous_const)).comp continuous_real_toNNReal
        dsimp [preparedAdvection]
        exact ((continuous_const.sub (continuous_const.mul ((continuous_vel_coord k j).comp hcont_w))).sub
          (continuous_const.mul ((continuous_vel_coord k j).comp (hLipF.continuous.comp hcont_w)))).intervalIntegrable 0 (r : ℝ)
      refine ⟨hshift_int, ?_⟩
      have hcongr : ∫ τ in (0 : ℝ)..(r : ℝ),
            (f.val k j - ((ν * eigenvalue k ^ β : ℝ) : ℂ) * (w τ.toNNReal).val k j -
              preparedAdvection F (w τ.toNNReal) k j) =
          ∫ τ in (0 : ℝ)..(r : ℝ),
            (f.val k j - ((ν * eigenvalue k ^ β : ℝ) : ℂ) * (S (τ + (s : ℝ)).toNNReal u).val k j -
              preparedAdvection F (S (τ + (s : ℝ)).toNNReal u) k j) := by
        refine intervalIntegral.integral_congr fun τ hτ => ?_
        rw [Set.uIcc_of_le r.coe_nonneg] at hτ
        have hnn : τ.toNNReal + s = (τ + (s : ℝ)).toNNReal := by
          rw [← NNReal.coe_inj, NNReal.coe_add, Real.coe_toNNReal τ hτ.1,
            Real.coe_toNNReal _ (by linarith [s.coe_nonneg, hτ.1])]
        dsimp [w]; rw [hnn]
      rw [hcongr, hcomp, zero_add]
      have hup : (r : ℝ) + (s : ℝ) = ((r + s : ℝ≥0) : ℝ) := by push_cast; rfl
      rw [hup]
      have hadd_i := intervalIntegral.integral_add_adjacent_intervals h1.1 hmid
      dsimp only [w] at h1 h2 hadd_i ⊢
      linear_combination h2.2 - h1.2 - hadd_i
    exact congrFun (hunique (S s u) w hw_traj) t
  have hjoint : Continuous (fun x : ℝ≥0 × Velocity => S x.1 x.2) := by
    rw [continuous_iff_continuousAt]
    intro ⟨t₀, u₀⟩
    rw [Metric.continuousAt_iff]
    intro ε hε
    rcases hSLip (t₀ + 1) with ⟨C, hC⟩
    have hC1 : (0 : ℝ) < (C : ℝ) + 1 := by positivity
    have hcont_t := Metric.continuousAt_iff.mp ((htime_cont u₀).continuousAt (x := t₀)) (ε / 2) (half_pos hε)
    rcases hcont_t with ⟨δ₁, hδ₁_pos, hδ₁⟩
    refine ⟨min (min δ₁ 1) (ε / (2 * ((C : ℝ) + 1))),
      lt_min (lt_min hδ₁_pos one_pos) (by positivity), fun {x} hx => ?_⟩
    rcases x with ⟨t, u⟩
    have ht_d1 : dist t t₀ < δ₁ :=
      lt_of_le_of_lt (le_max_left _ _) (lt_of_lt_of_le hx (le_trans (min_le_left _ _) (min_le_left _ _)))
    have ht_1 : dist t t₀ < 1 :=
      lt_of_le_of_lt (le_max_left _ _) (lt_of_lt_of_le hx (le_trans (min_le_left _ _) (min_le_right _ _)))
    have hu_d : dist u u₀ < ε / (2 * ((C : ℝ) + 1)) :=
      lt_of_le_of_lt (le_max_right _ _) (lt_of_lt_of_le hx (min_le_right _ _))
    have ht_le : t ≤ t₀ + 1 := by
      rw [NNReal.dist_eq, abs_lt] at ht_1
      change (t : ℝ) ≤ (t₀ : ℝ) + 1; linarith
    calc dist (S t u) (S t₀ u₀)
        ≤ dist (S t u) (S t u₀) + dist (S t u₀) (S t₀ u₀) := dist_triangle _ _ _
      _ ≤ (C : ℝ) * dist u u₀ + dist (S t u₀) (S t₀ u₀) :=
          add_le_add ((hC t ht_le).dist_le_mul u u₀) le_rfl
      _ < ((C : ℝ) + 1) * (ε / (2 * ((C : ℝ) + 1))) + ε / 2 := by
          have h1 : (C : ℝ) * dist u u₀ < ((C : ℝ) + 1) * (ε / (2 * ((C : ℝ) + 1))) := by
            calc (C : ℝ) * dist u u₀
                ≤ ((C : ℝ) + 1) * dist u u₀ := mul_le_mul_of_nonneg_right (by linarith) dist_nonneg
              _ < ((C : ℝ) + 1) * (ε / (2 * ((C : ℝ) + 1))) := mul_lt_mul_of_pos_left hu_d hC1
          linarith [hδ₁ ht_d1]
      _ = ε := by field_simp [ne_of_gt hC1]; ring
  exact ⟨S, ⟨hjoint, hzero, hadd, hsolves, hunique⟩, hSLip⟩

/-! ### Section 3: Uniform `HasSobolev β` Regularity on `[s₀, t₀]` & Finite-Mode FTC + DCT -/

/-- Any trajectory of a prepared equation satisfies the Duhamel identity on `[0, T]` and is
uniformly bounded in `HasSobolev β` on `[s₀, t₀]` for every `0 < s₀ ≤ t₀`. -/
lemma prepared_trajectory_sobolev_bdd
    {ν β : ℝ} (hν : 0 < ν) (hβ : 1 < β)
    {f : Velocity} {F : Velocity → Velocity} {L_F : ℝ≥0} (hLipF : LipschitzWith L_F F)
    {u₀ : Velocity} {u : ℝ≥0 → Velocity}
    (hu : IsTrajectory ν β f (preparedAdvection F) u₀ u)
    {s₀ t₀ : ℝ} (hs₀ : 0 < s₀) (hs₀t₀ : s₀ ≤ t₀) :
    ∃ C : ℝ, 0 ≤ C ∧ ∀ t : ℝ≥0, s₀ ≤ (t : ℝ) → (t : ℝ) ≤ t₀ →
      HasSobolev β (u t) ∧ sobolevSq β (u t) ≤ C := by
  have ht₀_nn : 0 ≤ t₀ := le_trans (le_of_lt hs₀) hs₀t₀
  have hcomp : IsCompact (Set.Icc (0 : ℝ≥0) t₀.toNNReal) := isCompact_Icc
  have hFu_cont : Continuous (fun s : ℝ≥0 => F (u s)) := hLipF.continuous.comp hu.1
  obtain ⟨s_max, _, hmax⟩ := hcomp.exists_isMaxOn ⟨0, le_rfl, bot_le⟩ hFu_cont.norm.continuousOn
  set M_F : ℝ := ‖F (u s_max)‖
  have hMF_nn : 0 ≤ M_F := norm_nonneg _
  -- Duhamel formula for u t (t ≤ t₀)
  have hduh : ∀ t : ℝ≥0, (t : ℝ) ≤ t₀ →
      u t = heatSemigroup ν β (le_of_lt hν) t u₀ +
        duhamelForce ν β hν (by linarith) f t -
        duhamelSqrt ν β hν hβ (fun s => F (u s)) hFu_cont t := by
    intro t ht
    apply vel_ext; intro k j
    let z : ℝ → ℂ := fun s => (u s.toNNReal).val k j
    let g : ℝ → ℂ := fun s => f.val k j - preparedAdvection F (u s.toNNReal) k j
    have hz_cont : Continuous z := (continuous_vel_coord k j).comp (hu.1.comp continuous_real_toNNReal)
    have hg_cont : Continuous g := by
      dsimp [g, preparedAdvection]
      exact continuous_const.sub (continuous_const.mul ((continuous_vel_coord k j).comp (hFu_cont.comp continuous_real_toNNReal)))
    have hode : ∀ r ∈ Set.Icc (0 : ℝ) t₀,
        z r = z 0 + ∫ s in (0 : ℝ)..r, (-((ν * eigenvalue k ^ β : ℝ) : ℂ) * z s + g s) := by
      intro r hr
      have hr_nn : (r.toNNReal : ℝ) = r := Real.coe_toNNReal r hr.1
      have h := (hu.2.2 r.toNNReal k j).2
      rw [hr_nn] at h
      have hz0 : z 0 = u₀.val k j := by dsimp [z]; rw [Real.toNNReal_zero, hu.2.1]
      rw [hz0]; dsimp [z]; rw [h]; congr 1
      refine intervalIntegral.integral_congr fun s _ => ?_
      dsimp [g]; ring
    have hd := ode_integral_to_duhamel_of_integrable ht₀_nn hz_cont.continuousOn
      (hg_cont.intervalIntegrable 0 t₀) hode (t : ℝ) ⟨t.coe_nonneg, ht⟩
    have hz0 : z 0 = u₀.val k j := by dsimp [z]; rw [Real.toNNReal_zero, hu.2.1]
    have hzt : z (t : ℝ) = (u t).val k j := by dsimp [z]; rw [Real.toNNReal_coe]
    rw [hz0, hzt] at hd
    rw [hd]
    change _ = (heatSemigroup ν β (le_of_lt hν) t u₀).val k j +
      (duhamelForce ν β hν (by linarith) f t).val k j -
      (duhamelSqrt ν β hν hβ (fun s => F (u s)) hFu_cont t).val k j
    rw [heatSemigroup_apply_mode, duhamelForce_mode_eq_integral, duhamelSqrt_apply_coord]
    have hneg : -ν * eigenvalue k ^ β = -(ν * eigenvalue k ^ β) := by ring
    simp only [hneg]
    have h1_int : IntervalIntegrable (fun s : ℝ =>
        (Real.exp (-(ν * eigenvalue k ^ β) * ((t : ℝ) - s)) : ℂ) * f.val k j) volume 0 (t : ℝ) :=
      ((Complex.continuous_ofReal.comp
        (Real.continuous_exp.comp (continuous_const.mul (continuous_const.sub continuous_id)))).mul
        continuous_const).intervalIntegrable 0 (t : ℝ)
    have h2_int : IntervalIntegrable (fun s : ℝ =>
        (Real.exp (-(ν * eigenvalue k ^ β) * ((t : ℝ) - s)) : ℂ) * (Real.sqrt (eigenvalue k) : ℂ) *
          (F (u s.toNNReal)).val k j) volume 0 (t : ℝ) :=
      (((Complex.continuous_ofReal.comp
        (Real.continuous_exp.comp (continuous_const.mul (continuous_const.sub continuous_id)))).mul
        continuous_const).mul ((continuous_vel_coord k j).comp (hFu_cont.comp continuous_real_toNNReal))).intervalIntegrable 0 (t : ℝ)
    rw [add_sub_assoc, ← intervalIntegral.integral_sub h1_int h2_int]
    congr 1
    refine intervalIntegral.integral_congr fun s _ => ?_
    dsimp [g, preparedAdvection]; ring
  -- Bound each of the 3 terms uniformly in HasSobolev β on [s₀, t₀]
  set C₁ : ℝ := (Real.sqrt (max 1 ((β / β) ^ (β / β))) * (2 * ν * s₀) ^ (-β / (2 * β)) * ‖u₀‖) ^ 2
  set C₂ : ℝ := (1 / ν ^ 2) * ‖f‖ ^ 2
  set p : ℝ := (β + 1) / β
  set a : ℝ := (β + 1) / (2 * β)
  set C_d : ℝ := Real.sqrt (max 1 (p ^ p)) * (2 * ν) ^ (-a) * (2 ^ (a - 1) * (1 / (1 - a) + 1))
  set C₃ : ℝ := (C_d * M_F * (t₀ + 1) ^ (1 - a)) ^ 2
  refine ⟨2 * (2 * (C₁ + C₂) + C₃), by positivity, fun t ht1 ht2 => ?_⟩
  rw [hduh t ht2]
  have ht_pos : 0 < (t : ℝ) := lt_of_lt_of_le hs₀ ht1
  -- Term 1: heat semigroup
  have h1 := heatSemigroup_sobolev (β := β) (s := β) hν (by linarith) (by linarith) ht_pos u₀
  have h1_sq : sobolevSq β (heatSemigroup ν β (le_of_lt hν) t u₀) ≤ C₁ := by
    rw [← sobolevNorm_sq]
    have hpow : (2 * ν * (t : ℝ)) ^ (-β / (2 * β)) ≤ (2 * ν * s₀) ^ (-β / (2 * β)) :=
      Real.rpow_le_rpow_of_nonpos (by positivity) (by nlinarith) (by
        have : 0 < β / (2 * β) := by positivity
        linarith [show -β / (2 * β) = -(β / (2 * β)) by ring])
    have hnorm_le : sobolevNorm β (heatSemigroup ν β (le_of_lt hν) t u₀) ≤
        Real.sqrt (max 1 ((β / β) ^ (β / β))) * (2 * ν * s₀) ^ (-β / (2 * β)) * ‖u₀‖ := by
      calc sobolevNorm β (heatSemigroup ν β (le_of_lt hν) t u₀)
          ≤ Real.sqrt (max 1 ((β / β) ^ (β / β))) * (2 * ν * (t : ℝ)) ^ (-β / (2 * β)) * ‖u₀‖ := h1.2
        _ ≤ Real.sqrt (max 1 ((β / β) ^ (β / β))) * (2 * ν * s₀) ^ (-β / (2 * β)) * ‖u₀‖ :=
            mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left hpow (Real.sqrt_nonneg _)) (norm_nonneg _)
    exact pow_le_pow_left₀ (sobolevNorm_nonneg _ _) hnorm_le 2
  -- Term 2: forcing
  have hf0 : HasSobolev 0 f := by unfold HasSobolev; simpa only [Real.rpow_zero, one_mul] using vel_summable_norm_sq f
  have h2_raw := duhamelForce_sobolev hν (by linarith : 0 ≤ β) hf0 t
  have h2_sum : HasSobolev β (duhamelForce ν β hν (by linarith) f t) :=
    hasSobolev_mono (by linarith : β ≤ 0 + 2 * β) h2_raw.1
  have h2_sq : sobolevSq β (duhamelForce ν β hν (by linarith) f t) ≤ C₂ := by
    have h0eq : sobolevSq 0 f = ‖f‖ ^ 2 := by
      unfold sobolevSq; simp only [Real.rpow_zero, one_mul, ← vel_norm_sq]
    calc sobolevSq β (duhamelForce ν β hν (by linarith) f t)
        ≤ sobolevSq (0 + 2 * β) (duhamelForce ν β hν (by linarith) f t) :=
          sobolevSq_mono (by linarith) h2_raw.1
      _ ≤ (1 / ν ^ 2) * sobolevSq 0 f := h2_raw.2
      _ = C₂ := by rw [h0eq]
  -- Term 3: duhamelSqrt
  have h3 := duhamelSqrt_sobolev (γ := β) hν hβ (by linarith) (by linarith) hMF_nn hFu_cont (t := t)
    (fun s hs => hmax ⟨bot_le, by
      change (s : ℝ) ≤ (t₀.toNNReal : ℝ)
      rw [Real.coe_toNNReal t₀ ht₀_nn]; exact le_trans hs ht2⟩)
  have h3_sq : sobolevSq β (duhamelSqrt ν β hν hβ (fun s => F (u s)) hFu_cont t) ≤ C₃ := by
    rw [← sobolevNorm_sq]
    have ha_lt : a < 1 := by dsimp only [a]; rw [div_lt_one (by positivity)]; linarith
    have hCd_nn : 0 ≤ C_d := by
      dsimp only [C_d]; have : 0 < 1 - a := by linarith
      have : 0 ≤ max 1 (p ^ p) := le_trans zero_le_one (le_max_left _ _)
      positivity
    have hpow : (t : ℝ) ^ (1 - a) ≤ (t₀ + 1) ^ (1 - a) :=
      Real.rpow_le_rpow t.coe_nonneg (by linarith) (by linarith)
    have hle : sobolevNorm β (duhamelSqrt ν β hν hβ (fun s => F (u s)) hFu_cont t) ≤
        C_d * M_F * (t₀ + 1) ^ (1 - a) :=
      le_trans h3.2 (mul_le_mul_of_nonneg_left hpow (mul_nonneg hCd_nn hMF_nn))
    exact pow_le_pow_left₀ (sobolevNorm_nonneg _ _) hle 2
  have h12 := hasSobolev_add h1.1 h2_sum
  have h123 := hasSobolev_sub h12.1 h3.1
  refine ⟨h123.1, ?_⟩
  linarith [h12.2, h123.2]

/-- Helper: mode-wise weighted squared norm FTC summed over `Fin 2`. -/
lemma mode_weighted_norm_sq_ftc {lam μ s₀ t₀ : ℝ} (hs₀t₀ : s₀ ≤ t₀)
    {z g : ℝ → FourierVector}
    (hz : ∀ j : Fin 2, ContinuousOn (fun s => z s j) (Set.Icc s₀ t₀))
    (hg : ∀ j : Fin 2, ContinuousOn (fun s => g s j) (Set.Icc s₀ t₀))
    (hode : ∀ t ∈ Set.Icc s₀ t₀, ∀ j : Fin 2,
      z t j = z s₀ j + ∫ s in s₀..t, (-(lam : ℂ) * z s j + g s j)) :
    Real.exp (2 * μ * t₀) * ‖z t₀‖ ^ 2 - Real.exp (2 * μ * s₀) * ‖z s₀‖ ^ 2 =
      ∫ s in s₀..t₀, 2 * Real.exp (2 * μ * s) *
        ((μ - lam) * ‖z s‖ ^ 2 + (inner ℂ (z s) (g s)).re) := by
  have h0 := complex_ode_weighted_norm_sq_ftc (lam := lam) (μ := μ) hs₀t₀ (hz 0) (hg 0) (fun t ht => hode t ht 0)
  have h1 := complex_ode_weighted_norm_sq_ftc (lam := lam) (μ := μ) hs₀t₀ (hz 1) (hg 1) (fun t ht => hode t ht 1)
  have hi : ∀ j : Fin 2, IntervalIntegrable (fun s => 2 * Real.exp (2 * μ * s) *
      ((μ - lam) * ‖z s j‖ ^ 2 + (star (z s j) * g s j).re)) volume s₀ t₀ := fun j => by
    refine ContinuousOn.intervalIntegrable_of_Icc hs₀t₀ ?_
    exact ((continuousOn_const.mul (Real.continuous_exp.comp (continuous_const.mul continuous_id)).continuousOn).mul
      ((continuousOn_const.mul ((hz j).norm.pow 2)).add
        (Complex.continuous_re.comp_continuousOn ((continuous_star.comp_continuousOn (hz j)).mul (hg j)))))
  have hsum : (Real.exp (2 * μ * t₀) * ‖z t₀‖ ^ 2 - Real.exp (2 * μ * s₀) * ‖z s₀‖ ^ 2) =
      (Real.exp (2 * μ * t₀) * ‖z t₀ 0‖ ^ 2 - Real.exp (2 * μ * s₀) * ‖z s₀ 0‖ ^ 2) +
      (Real.exp (2 * μ * t₀) * ‖z t₀ 1‖ ^ 2 - Real.exp (2 * μ * s₀) * ‖z s₀ 1‖ ^ 2) := by
    rw [fourierVec_norm_sq, fourierVec_norm_sq]; ring
  rw [hsum, h0, h1, ← intervalIntegral.integral_add (hi 0) (hi 1)]
  refine intervalIntegral.integral_congr fun s _ => ?_
  have hinner : (inner ℂ (z s) (g s)).re = (star (z s 0) * g s 0).re + (star (z s 1) * g s 1).re := by
    rw [PiLp.inner_apply, Fin.sum_univ_two, Complex.add_re]
    simp only [RCLike.inner_apply, Complex.star_def, mul_comm]
  rw [fourierVec_norm_sq, hinner]; ring

/-- High-mode absorbing ball invariance `hRQ_inv` for ANY bounded globally Lipschitz `F`! -/
theorem prepared_highMode_ball_invariant
    {ν β : ℝ} (hν : 0 < ν) (hβ : 1 < β) (N : ℕ)
    {f : Velocity} {F : Velocity → Velocity} {L_F : ℝ≥0} {S : Flow}
    (hLipF : LipschitzWith L_F F)
    (hBddF : Bornology.IsBounded (Set.range F))
    (hS : IsSolutionSemigroup ν β f (preparedAdvection F) S) :
    ∃ R_Q : ℝ, 0 < R_Q ∧
      ∀ (t : ℝ≥0) (u : Velocity), ‖(highProj N u).val‖ ≤ R_Q → ‖(highProj N (S t u)).val‖ ≤ R_Q := by
  -- Extract uniform bound M_F on ‖F v‖
  obtain ⟨M_F, hMF⟩ : ∃ M_F : ℝ, 0 ≤ M_F ∧ ∀ v : Velocity, ‖F v‖ ≤ M_F := by
    rw [Metric.isBounded_iff_subset_closedBall 0] at hBddF
    rcases hBddF with ⟨C, hC⟩
    refine ⟨max C 0, le_max_right _ _, fun v => ?_⟩
    have hv := hC ⟨v, rfl⟩
    rw [Metric.mem_closedBall, dist_zero_right] at hv
    exact le_trans hv (le_max_left _ _)
  set R_Q : ℝ := Real.sqrt (2 / ν ^ 2 * (‖f‖ ^ 2 + M_F ^ 2) + 1)
  have hRQ_pos : 0 < R_Q := Real.sqrt_pos.mpr (by positivity)
  have hRQ_sq : R_Q ^ 2 = 2 / ν ^ 2 * (‖f‖ ^ 2 + M_F ^ 2) + 1 := Real.sq_sqrt (by positivity)
  refine ⟨R_Q, hRQ_pos, fun t₀ u₀ hu₀ => ?_⟩
  -- For 0 < s₀ ≤ t₀, show exp(ν t₀) (‖Q(S t₀ u₀)‖^2 - R_Q^2) ≤ exp(ν s₀) (‖Q(S s₀ u₀)‖^2 - R_Q^2)
  have hdecay : ∀ s₀ : ℝ≥0, 0 < (s₀ : ℝ) → s₀ ≤ t₀ →
      Real.exp (ν * (t₀ : ℝ)) * (‖(highProj N (S t₀ u₀)).val‖ ^ 2 - R_Q ^ 2) ≤
      Real.exp (ν * (s₀ : ℝ)) * (‖(highProj N (S s₀ u₀)).val‖ ^ 2 - R_Q ^ 2) := by
    intro s₀ hs₀_pos hs₀t₀
    have hu_traj := hS.solves u₀
    obtain ⟨C_sob, hCsob_nn, hCsob⟩ := prepared_trajectory_sobolev_bdd hν hβ hLipF hu_traj hs₀_pos hs₀t₀
    -- Finite-mode truncated functional V_M(t) = exp(ν t) * ∑_{N < |k|^2 ≤ M} ‖u(t)_k‖^2
    let S_set (M : ℕ) : Finset Mode := (lowModeFinset M).filter (fun k => (N : ℝ) < eigenvalue k)
    let V (M : ℕ) (t : ℝ) : ℝ :=
      Real.exp (ν * t) * ∑ k ∈ S_set M, ‖(S t.toNNReal u₀).val k‖ ^ 2
    let I_term (k : Mode) (s : ℝ) : ℝ :=
      2 * Real.exp (ν * s) *
        ((ν / 2 - ν * eigenvalue k ^ β) * ‖(S s.toNNReal u₀).val k‖ ^ 2 +
          (inner ℂ ((S s.toNNReal u₀).val k)
            (f.val k - (Real.sqrt (eigenvalue k) : ℂ) • (F (S s.toNNReal u₀)).val k)).re)
    -- Mode-wise FTC on [s₀, t₀] for each k ∈ S_set M
    have hV_ftc : ∀ M : ℕ, V M (t₀ : ℝ) - V M (s₀ : ℝ) =
        ∫ s in (s₀ : ℝ)..(t₀ : ℝ), ∑ k ∈ S_set M, I_term k s := by
      intro M
      have hmode : ∀ k ∈ S_set M,
          Real.exp (ν * (t₀ : ℝ)) * ‖(S t₀ u₀).val k‖ ^ 2 -
          Real.exp (ν * (s₀ : ℝ)) * ‖(S s₀ u₀).val k‖ ^ 2 =
          ∫ s in (s₀ : ℝ)..(t₀ : ℝ), I_term k s := by
        intro k _
        let z : ℝ → FourierVector := fun s => (S s.toNNReal u₀).val k
        let g : ℝ → FourierVector := fun s =>
          f.val k - (Real.sqrt (eigenvalue k) : ℂ) • (F (S s.toNNReal u₀)).val k
        have hz_c : ∀ j : Fin 2, Continuous (fun s => z s j) := fun j =>
          (continuous_vel_coord k j).comp (hu_traj.1.comp continuous_real_toNNReal)
        have hg_c : ∀ j : Fin 2, Continuous (fun s => g s j) := fun j => by
          change Continuous (fun s : ℝ => f.val k j - (Real.sqrt (eigenvalue k) : ℂ) * (F (S s.toNNReal u₀)).val k j)
          exact continuous_const.sub (continuous_const.mul
            ((continuous_vel_coord k j).comp (hLipF.continuous.comp (hu_traj.1.comp continuous_real_toNNReal))))
        have hode : ∀ t ∈ Set.Icc (s₀ : ℝ) (t₀ : ℝ), ∀ j : Fin 2,
            z t j = z (s₀ : ℝ) j + ∫ s in (s₀ : ℝ)..t,
              (-((ν * eigenvalue k ^ β : ℝ) : ℂ) * z s j + g s j) := by
          intro t ht j
          have h1 := hu_traj.2.2 s₀ k j
          have h2 := hu_traj.2.2 t.toNNReal k j
          have ht_nn : (t.toNNReal : ℝ) = t := Real.coe_toNNReal t (le_trans s₀.coe_nonneg ht.1)
          have hmid : IntervalIntegrable (fun s : ℝ =>
              f.val k j - ((ν * eigenvalue k ^ β : ℝ) : ℂ) * (S s.toNNReal u₀).val k j -
                preparedAdvection F (S s.toNNReal u₀) k j) volume (s₀ : ℝ) t :=
            h2.1.mono_set (by
              rw [ht_nn, Set.uIcc_of_le ht.1, Set.uIcc_of_le (le_trans s₀.coe_nonneg ht.1)]
              exact Set.Icc_subset_Icc_left s₀.coe_nonneg)
          have hadd := intervalIntegral.integral_add_adjacent_intervals h1.1 hmid
          have hcongr : ∫ s in (s₀ : ℝ)..t, (-((ν * eigenvalue k ^ β : ℝ) : ℂ) * z s j + g s j) =
              ∫ s in (s₀ : ℝ)..t, (f.val k j - ((ν * eigenvalue k ^ β : ℝ) : ℂ) * (S s.toNNReal u₀).val k j -
                preparedAdvection F (S s.toNNReal u₀) k j) := by
            refine intervalIntegral.integral_congr fun s _ => ?_
            change _ = f.val k j - _ - (Real.sqrt (eigenvalue k) : ℂ) * (F (S s.toNNReal u₀)).val k j
            dsimp [z, g]; ring
          have hz_s0 : z (s₀ : ℝ) j = (S s₀ u₀).val k j := by dsimp [z]; rw [Real.toNNReal_coe]
          rw [hcongr, hz_s0]
          dsimp [z]
          rw [ht_nn] at h2
          linear_combination h2.2 - h1.2 - hadd
        have hftc := mode_weighted_norm_sq_ftc (lam := ν * eigenvalue k ^ β) (μ := ν / 2)
          (NNReal.coe_le_coe.mpr hs₀t₀) (fun j => (hz_c j).continuousOn) (fun j => (hg_c j).continuousOn) hode
        have h2mu : 2 * (ν / 2) = ν := by ring
        simp only [h2mu] at hftc
        dsimp only [z, g] at hftc
        rw [Real.toNNReal_coe, Real.toNNReal_coe] at hftc
        exact hftc
      have hV_sub : V M (t₀ : ℝ) - V M (s₀ : ℝ) =
          ∑ k ∈ S_set M, (Real.exp (ν * (t₀ : ℝ)) * ‖(S t₀ u₀).val k‖ ^ 2 -
            Real.exp (ν * (s₀ : ℝ)) * ‖(S s₀ u₀).val k‖ ^ 2) := by
        dsimp [V]
        rw [Real.toNNReal_coe, Real.toNNReal_coe, Finset.mul_sum, Finset.mul_sum, ← Finset.sum_sub_distrib]
      rw [hV_sub]
      have hcont_I : ∀ k : Mode, Continuous (I_term k) := by
        intro k
        have hS_c : Continuous (fun s : ℝ => (S s.toNNReal u₀).val k) :=
          (continuous_fourier_eval k).comp (continuous_subtype_val.comp (hu_traj.1.comp continuous_real_toNNReal))
        have hF_c : Continuous (fun s : ℝ => (F (S s.toNNReal u₀)).val k) :=
          (continuous_fourier_eval k).comp (continuous_subtype_val.comp (hLipF.continuous.comp (hu_traj.1.comp continuous_real_toNNReal)))
        dsimp [I_term]
        exact (continuous_const.mul (Real.continuous_exp.comp (continuous_const.mul continuous_id))).mul
          ((continuous_const.mul (hS_c.norm.pow 2)).add
            (Complex.continuous_re.comp (hS_c.inner (continuous_const.sub (continuous_const.smul hF_c)))))
      rw [Finset.sum_congr rfl hmode,
        ← intervalIntegral.integral_finset_sum fun k _ => (hcont_I k).intervalIntegrable (s₀ : ℝ) (t₀ : ℝ)]
    -- Pointwise upper bound on ∑_{k ∈ S_set M} I_term k s (independent of M!)
    have hpt_le : ∀ M : ℕ, ∀ s ∈ Set.Icc (s₀ : ℝ) (t₀ : ℝ),
        ∑ k ∈ S_set M, I_term k s ≤ 2 * Real.exp (ν * s) * ((1 / ν) * (‖f‖ ^ 2 + M_F ^ 2)) := by
      intro M s _
      have hterm : ∀ k ∈ S_set M,
          I_term k s ≤ 2 * Real.exp (ν * s) * ((1 / ν) * (‖f.val k‖ ^ 2 + ‖(F (S s.toNNReal u₀)).val k‖ ^ 2)) := by
        intro k hk
        have hk_gt : (N : ℝ) < eigenvalue k := (Finset.mem_filter.mp hk).2
        have hk_ne : k ≠ 0 := by intro h0; subst h0; rw [eigenvalue_zero] at hk_gt; linarith [Nat.cast_nonneg (α := ℝ) N]
        have heig1 : 1 ≤ eigenvalue k := eigenvalue_ge_one hk_ne
        have heig_le : eigenvalue k ≤ eigenvalue k ^ β := by
          have := Real.rpow_le_rpow_of_exponent_le heig1 (le_of_lt hβ)
          simpa only [Real.rpow_one] using this
        have hlam_ge : ν ≤ ν * eigenvalue k ^ β :=
          le_mul_of_one_le_right (le_of_lt hν) (le_trans heig1 heig_le)
        set v := (S s.toNNReal u₀).val k
        set fk := f.val k
        set Fk := (F (S s.toNNReal u₀)).val k
        set lam := ν * eigenvalue k ^ β
        have hlam_pos : 0 < lam := lt_of_lt_of_le hν hlam_ge
        have h1 : (inner ℂ v fk).re ≤ (lam / 4) * ‖v‖ ^ 2 + (1 / lam) * ‖fk‖ ^ 2 := by
          have hcs : (inner ℂ v fk).re ≤ ‖v‖ * ‖fk‖ :=
            le_trans (Complex.re_le_norm _) (norm_inner_le_norm v fk)
          have ham : 0 ≤ (Real.sqrt (lam / 4) * ‖v‖ - (1 / Real.sqrt lam) * ‖fk‖) ^ 2 := sq_nonneg _
          have hsq1 : (Real.sqrt (lam / 4)) ^ 2 = lam / 4 := Real.sq_sqrt (by positivity)
          have hsq2 : (1 / Real.sqrt lam) ^ 2 = 1 / lam := by rw [div_pow, one_pow, Real.sq_sqrt (le_of_lt hlam_pos)]
          have hprod : Real.sqrt (lam / 4) * (1 / Real.sqrt lam) = 1 / 2 := by
            rw [Real.sqrt_div (le_of_lt hlam_pos), show Real.sqrt 4 = 2 by norm_num]
            have hne : Real.sqrt lam ≠ 0 := ne_of_gt (Real.sqrt_pos.mpr hlam_pos)
            field_simp [hne]
          have ham_exp : (Real.sqrt (lam / 4) * ‖v‖ - (1 / Real.sqrt lam) * ‖fk‖) ^ 2 =
              (Real.sqrt (lam / 4)) ^ 2 * ‖v‖ ^ 2 - 2 * (Real.sqrt (lam / 4) * (1 / Real.sqrt lam)) * (‖v‖ * ‖fk‖) +
                (1 / Real.sqrt lam) ^ 2 * ‖fk‖ ^ 2 := by ring
          rw [ham_exp, hsq1, hsq2, hprod] at ham
          linarith
        have h2 : -(inner ℂ v ((Real.sqrt (eigenvalue k) : ℂ) • Fk)).re ≤
            (lam / 4) * ‖v‖ ^ 2 + (eigenvalue k / lam) * ‖Fk‖ ^ 2 := by
          have hcs : -(inner ℂ v ((Real.sqrt (eigenvalue k) : ℂ) • Fk)).re ≤
              ‖v‖ * (Real.sqrt (eigenvalue k) * ‖Fk‖) := by
            have hnorm := norm_inner_le_norm (𝕜 := ℂ) v ((Real.sqrt (eigenvalue k) : ℂ) • Fk)
            rw [norm_smul, Complex.norm_real, Real.norm_of_nonneg (Real.sqrt_nonneg _)] at hnorm
            have hre := abs_le.mp (le_trans (Complex.abs_re_le_norm _) hnorm)
            linarith [hre.1]
          have ham : 0 ≤ (Real.sqrt (lam / 4) * ‖v‖ - (Real.sqrt (eigenvalue k) / Real.sqrt lam) * ‖Fk‖) ^ 2 := sq_nonneg _
          have hsq1 : (Real.sqrt (lam / 4)) ^ 2 = lam / 4 := Real.sq_sqrt (by positivity)
          have hsq2 : (Real.sqrt (eigenvalue k) / Real.sqrt lam) ^ 2 = eigenvalue k / lam := by
            rw [div_pow, Real.sq_sqrt (eigenvalue_nonneg k), Real.sq_sqrt (le_of_lt hlam_pos)]
          have hprod : Real.sqrt (lam / 4) * (Real.sqrt (eigenvalue k) / Real.sqrt lam) =
              Real.sqrt (eigenvalue k) / 2 := by
            rw [Real.sqrt_div (le_of_lt hlam_pos), show Real.sqrt 4 = 2 by norm_num]
            have hne : Real.sqrt lam ≠ 0 := ne_of_gt (Real.sqrt_pos.mpr hlam_pos)
            field_simp [hne]
          have ham_exp : (Real.sqrt (lam / 4) * ‖v‖ - (Real.sqrt (eigenvalue k) / Real.sqrt lam) * ‖Fk‖) ^ 2 =
              (Real.sqrt (lam / 4)) ^ 2 * ‖v‖ ^ 2 -
                2 * (Real.sqrt (lam / 4) * (Real.sqrt (eigenvalue k) / Real.sqrt lam)) * (‖v‖ * ‖Fk‖) +
                (Real.sqrt (eigenvalue k) / Real.sqrt lam) ^ 2 * ‖Fk‖ ^ 2 := by ring
          rw [ham_exp, hsq1, hsq2, hprod] at ham
          have hmul_eq : ‖v‖ * (Real.sqrt (eigenvalue k) * ‖Fk‖) = Real.sqrt (eigenvalue k) * (‖v‖ * ‖Fk‖) := by ring
          linarith
        have hinner_split : (inner ℂ v (fk - (Real.sqrt (eigenvalue k) : ℂ) • Fk)).re =
            (inner ℂ v fk).re - (inner ℂ v ((Real.sqrt (eigenvalue k) : ℂ) • Fk)).re := by
          rw [inner_sub_right (𝕜 := ℂ), Complex.sub_re]
        have hr1 : 1 / lam ≤ 1 / ν := one_div_le_one_div_of_le hν hlam_ge
        have hr2 : eigenvalue k / lam ≤ 1 / ν := by
          rw [div_le_div_iff₀ hlam_pos hν]; dsimp only [lam]; nlinarith
        change 2 * Real.exp (ν * s) * ((ν / 2 - lam) * ‖v‖ ^ 2 +
            (inner ℂ v (fk - (Real.sqrt (eigenvalue k) : ℂ) • Fk)).re) ≤ _
        rw [hinner_split]
        refine mul_le_mul_of_nonneg_left ?_ (by positivity)
        have hsub1 : (ν / 2 - lam) * ‖v‖ ^ 2 + (lam / 4) * ‖v‖ ^ 2 + (lam / 4) * ‖v‖ ^ 2 ≤ 0 := by
          have : ν / 2 - lam + lam / 4 + lam / 4 ≤ 0 := by linarith
          nlinarith [sq_nonneg ‖v‖]
        have hsub2 : (1 / lam) * ‖fk‖ ^ 2 ≤ (1 / ν) * ‖fk‖ ^ 2 := mul_le_mul_of_nonneg_right hr1 (sq_nonneg _)
        have hsub3 : (eigenvalue k / lam) * ‖Fk‖ ^ 2 ≤ (1 / ν) * ‖Fk‖ ^ 2 := mul_le_mul_of_nonneg_right hr2 (sq_nonneg _)
        linarith
      calc ∑ k ∈ S_set M, I_term k s
          ≤ ∑ k ∈ S_set M, 2 * Real.exp (ν * s) * ((1 / ν) * (‖f.val k‖ ^ 2 + ‖(F (S s.toNNReal u₀)).val k‖ ^ 2)) :=
            Finset.sum_le_sum hterm
        _ = 2 * Real.exp (ν * s) * ((1 / ν) *
              ((∑ k ∈ S_set M, ‖f.val k‖ ^ 2) + (∑ k ∈ S_set M, ‖(F (S s.toNNReal u₀)).val k‖ ^ 2))) := by
            rw [← Finset.mul_sum, ← Finset.mul_sum, Finset.sum_add_distrib]
        _ ≤ 2 * Real.exp (ν * s) * ((1 / ν) * (‖f‖ ^ 2 + M_F ^ 2)) := by
            refine mul_le_mul_of_nonneg_left (mul_le_mul_of_nonneg_left ?_ (by positivity)) (by positivity)
            have hf_le : ∑ k ∈ S_set M, ‖f.val k‖ ^ 2 ≤ ‖f‖ ^ 2 := by
              rw [vel_norm_sq]; exact (vel_summable_norm_sq f).sum_le_tsum _ (fun _ _ => sq_nonneg _)
            have hF_le : ∑ k ∈ S_set M, ‖(F (S s.toNNReal u₀)).val k‖ ^ 2 ≤ M_F ^ 2 := by
              calc ∑ k ∈ S_set M, ‖(F (S s.toNNReal u₀)).val k‖ ^ 2
                  ≤ ‖F (S s.toNNReal u₀)‖ ^ 2 := by
                    rw [vel_norm_sq]; exact (vel_summable_norm_sq _).sum_le_tsum _ (fun _ _ => sq_nonneg _)
                _ ≤ M_F ^ 2 := pow_le_pow_left₀ (norm_nonneg _) (hMF.2 _) 2
            linarith
    -- Integrate the upper bound for EVERY M, then take M → ∞!
    have hVM_le : ∀ M : ℕ, V M (t₀ : ℝ) - V M (s₀ : ℝ) ≤
        (Real.exp (ν * (t₀ : ℝ)) - Real.exp (ν * (s₀ : ℝ))) * R_Q ^ 2 := by
      intro M
      rw [hV_ftc M]
      have hcont_sum : Continuous (fun s => ∑ k ∈ S_set M, I_term k s) := by
        refine continuous_finset_sum (S_set M) fun k _ => ?_
        have hS_c : Continuous (fun s : ℝ => (S s.toNNReal u₀).val k) :=
          (continuous_fourier_eval k).comp (continuous_subtype_val.comp (hu_traj.1.comp continuous_real_toNNReal))
        have hF_c : Continuous (fun s : ℝ => (F (S s.toNNReal u₀)).val k) :=
          (continuous_fourier_eval k).comp (continuous_subtype_val.comp (hLipF.continuous.comp (hu_traj.1.comp continuous_real_toNNReal)))
        dsimp [I_term]
        exact (continuous_const.mul (Real.continuous_exp.comp (continuous_const.mul continuous_id))).mul
          ((continuous_const.mul (hS_c.norm.pow 2)).add
            (Complex.continuous_re.comp (hS_c.inner (continuous_const.sub (continuous_const.smul hF_c)))))
      have hcont_rhs : Continuous (fun s => 2 * Real.exp (ν * s) * ((1 / ν) * (‖f‖ ^ 2 + M_F ^ 2))) :=
        (continuous_const.mul (Real.continuous_exp.comp (continuous_const.mul continuous_id))).mul continuous_const
      have hle_int : ∫ s in (s₀ : ℝ)..(t₀ : ℝ), ∑ k ∈ S_set M, I_term k s ≤
          ∫ s in (s₀ : ℝ)..(t₀ : ℝ), 2 * Real.exp (ν * s) * ((1 / ν) * (‖f‖ ^ 2 + M_F ^ 2)) :=
        intervalIntegral.integral_mono_on hs₀t₀
          (hcont_sum.intervalIntegrable _ _) (hcont_rhs.intervalIntegrable _ _) (hpt_le M)
      have hint_exp : ∫ s in (s₀ : ℝ)..(t₀ : ℝ), Real.exp (ν * s) =
          (Real.exp (ν * (t₀ : ℝ)) - Real.exp (ν * (s₀ : ℝ))) / ν := by
        have hd : ∀ s ∈ Set.uIcc (s₀ : ℝ) (t₀ : ℝ),
            HasDerivAt (fun x => Real.exp (ν * x) / ν) (Real.exp (ν * s)) s := fun s _ => by
          have h1 : HasDerivAt (fun x => ν * x) ν s := by simpa using (hasDerivAt_id s).const_mul ν
          exact ((h1.exp).div_const ν).congr_deriv (mul_div_cancel_right₀ _ (ne_of_gt hν))
        have he_cont : Continuous (fun s => Real.exp (ν * s)) :=
          Real.continuous_exp.comp (continuous_const.mul continuous_id)
        rw [intervalIntegral.integral_eq_sub_of_hasDerivAt hd (he_cont.intervalIntegrable _ _)]
        ring
      have hrhs_eval : ∫ s in (s₀ : ℝ)..(t₀ : ℝ), 2 * Real.exp (ν * s) * ((1 / ν) * (‖f‖ ^ 2 + M_F ^ 2)) =
          (Real.exp (ν * (t₀ : ℝ)) - Real.exp (ν * (s₀ : ℝ))) * (2 / ν ^ 2 * (‖f‖ ^ 2 + M_F ^ 2)) := by
        have heq : (fun s => 2 * Real.exp (ν * s) * ((1 / ν) * (‖f‖ ^ 2 + M_F ^ 2))) =
            fun s => (2 * ((1 / ν) * (‖f‖ ^ 2 + M_F ^ 2))) * Real.exp (ν * s) := by ext s; ring
        rw [heq, intervalIntegral.integral_const_mul, hint_exp]
        ring
      have hexp_ge : 0 ≤ Real.exp (ν * (t₀ : ℝ)) - Real.exp (ν * (s₀ : ℝ)) := by
        have := Real.exp_le_exp.mpr (mul_le_mul_of_nonneg_left (NNReal.coe_le_coe.mpr hs₀t₀) (le_of_lt hν))
        linarith
      calc ∫ s in (s₀ : ℝ)..(t₀ : ℝ), ∑ k ∈ S_set M, I_term k s
          ≤ (Real.exp (ν * (t₀ : ℝ)) - Real.exp (ν * (s₀ : ℝ))) * (2 / ν ^ 2 * (‖f‖ ^ 2 + M_F ^ 2)) := by
            rw [← hrhs_eval]; exact hle_int
        _ ≤ (Real.exp (ν * (t₀ : ℝ)) - Real.exp (ν * (s₀ : ℝ))) * R_Q ^ 2 := by
            rw [hRQ_sq]; nlinarith
    -- Pass M → ∞ in V M (t₀) and V M (s₀)!
    have hV_tend : ∀ t : ℝ≥0, Tendsto (fun M => V M (t : ℝ)) atTop
        (𝓝 (Real.exp (ν * (t : ℝ)) * ‖(highProj N (S t u₀)).val‖ ^ 2)) := by
      intro t
      have hterm_eq : ∀ M : ℕ, V M (t : ℝ) = Real.exp (ν * (t : ℝ)) *
          ∑ k ∈ lowModeFinset M, ‖(highProj N (S t u₀)).val.val k‖ ^ 2 := by
        intro M
        dsimp [V, S_set]; rw [Real.toNNReal_coe]; congr 1
        rw [Finset.sum_filter]
        refine Finset.sum_congr rfl fun k _ => ?_
        change (if (N : ℝ) < eigenvalue k then ‖(S t u₀).val k‖ ^ 2 else 0) =
          ‖if (N : ℝ) < eigenvalue k then (S t u₀).val k else 0‖ ^ 2
        by_cases hk : (N : ℝ) < eigenvalue k <;> simp [hk]
      simp_rw [hterm_eq]
      rw [vel_norm_sq]
      exact tendsto_const_nhds.mul (tendsto_sum_lowModeFinset (vel_summable_norm_sq (highProj N (S t u₀)).val))
    have hlim := le_of_tendsto ((hV_tend t₀).sub (hV_tend s₀)) (Eventually.of_forall hVM_le)
    linarith
  -- Pass s₀ → 0⁺ by continuity!
  rcases eq_or_lt_of_le t₀.coe_nonneg with ht0 | ht0_pos
  · have : t₀ = 0 := NNReal.coe_eq_zero.mp ht0.symm
    subst this; rw [hS.zero_time]; exact hu₀
  · have hlim0 : Real.exp (ν * (t₀ : ℝ)) * (‖(highProj N (S t₀ u₀)).val‖ ^ 2 - R_Q ^ 2) ≤
        ‖(highProj N u₀).val‖ ^ 2 - R_Q ^ 2 := by
      let seq : ℕ → ℝ≥0 := fun n => ⟨(t₀ : ℝ) / ((n : ℝ) + 1), by positivity⟩
      have hseq_tend : Tendsto seq atTop (𝓝 0) := by
        rw [← NNReal.tendsto_coe]
        change Tendsto (fun n : ℕ => (t₀ : ℝ) / ((n : ℝ) + 1)) atTop (𝓝 0)
        simpa using tendsto_const_nhds.div_atTop
          (tendsto_natCast_atTop_atTop.atTop_add tendsto_const_nhds)
      have hcont_rhs : Continuous (fun s : ℝ≥0 =>
          Real.exp (ν * (s : ℝ)) * (‖(highProj N (S s u₀)).val‖ ^ 2 - R_Q ^ 2)) := by
        have hQ_c : Continuous (fun s : ℝ≥0 => (highProj N (S s u₀)).val) :=
          (highProjCLM N).continuous.comp (hS.solves u₀).1
        exact (Real.continuous_exp.comp (continuous_const.mul NNReal.continuous_coe)).mul
          ((hQ_c.norm.pow 2).sub continuous_const)
      have hrhs_tend : Tendsto (fun n : ℕ =>
            Real.exp (ν * (seq n : ℝ)) * (‖(highProj N (S (seq n) u₀)).val‖ ^ 2 - R_Q ^ 2))
          atTop (𝓝 (‖(highProj N u₀).val‖ ^ 2 - R_Q ^ 2)) := by
        have h := (hcont_rhs.tendsto 0).comp hseq_tend
        rw [hS.zero_time, NNReal.coe_zero, mul_zero, Real.exp_zero, one_mul] at h
        exact h
      refine ge_of_tendsto hrhs_tend (Eventually.of_forall fun n => ?_)
      have hpos : 0 < (seq n : ℝ) := by change 0 < (t₀ : ℝ) / ((n : ℝ) + 1); positivity
      have hle : seq n ≤ t₀ := by
        change (t₀ : ℝ) / ((n : ℝ) + 1) ≤ (t₀ : ℝ)
        exact div_le_self (le_of_lt ht0_pos) (by linarith [Nat.cast_nonneg (α := ℝ) n])
      exact hdecay (seq n) hpos hle
    have h0_le : ‖(highProj N u₀).val‖ ^ 2 - R_Q ^ 2 ≤ 0 := by
      have := pow_le_pow_left₀ (norm_nonneg _) hu₀ 2; linarith
    have hexp_pos : 0 < Real.exp (ν * (t₀ : ℝ)) := Real.exp_pos _
    have ht_le : ‖(highProj N (S t₀ u₀)).val‖ ^ 2 - R_Q ^ 2 ≤ 0 := by nlinarith
    have hsq : ‖(highProj N (S t₀ u₀)).val‖ ^ 2 ≤ R_Q ^ 2 := by linarith
    exact le_trans (le_abs_self _) (abs_le_of_sq_le_sq hsq (le_of_lt hRQ_pos))

/-- Cone condition transfer: pointwise dissipation inequality for all `u₁, u₂` with
`HasSobolev β (u₁ - u₂)` implies the integrated cone inequality along trajectories of `S`
via finite-mode FTC + Dominated Convergence (`MeasureTheory.tendsto_integral_of_dominated_convergence`)! -/
theorem prepared_cone_of_pointwise
    {ν β μ η : ℝ} (hν : 0 < ν) (hβ : 1 < β) (_hμ : 0 < μ)
    {N : ℕ} {f : Velocity} {F : Velocity → Velocity} {L_F : ℝ≥0} {S : Flow}
    (hLipF : LipschitzWith L_F F)
    (hS : IsSolutionSemigroup ν β f (preparedAdvection F) S)
    (hpt : ∀ (u₁ u₂ : Velocity), HasSobolev β (u₁ - u₂) →
      (∑' k : Mode, if (N : ℝ) < eigenvalue k then
          (μ - ν * eigenvalue k ^ β) * ‖(u₁ - u₂).val k‖ ^ 2 -
          (inner ℂ ((u₁ - u₂).val k) ((Real.sqrt (eigenvalue k) : ℂ) • (F u₁ - F u₂).val k)).re
        else 0) -
      η ^ 2 * (∑' k : Mode, if eigenvalue k ≤ (N : ℝ) then
          (μ - ν * eigenvalue k ^ β) * ‖(u₁ - u₂).val k‖ ^ 2 -
          (inner ℂ ((u₁ - u₂).val k) ((Real.sqrt (eigenvalue k) : ℂ) • (F u₁ - F u₂).val k)).re
        else 0) ≤ 0) :
    ∀ (u₁ u₂ : Velocity) (s t : ℝ≥0), s ≤ t →
      Real.exp (2 * μ * (t : ℝ)) *
        (‖(highProj N (S t u₁ - S t u₂)).val‖ ^ 2 - η ^ 2 * ‖(lowProj N (S t u₁ - S t u₂)).val‖ ^ 2) ≤
      Real.exp (2 * μ * (s : ℝ)) *
        (‖(highProj N (S s u₁ - S s u₂)).val‖ ^ 2 - η ^ 2 * ‖(lowProj N (S s u₁ - S s u₂)).val‖ ^ 2) := by
  intro u₁ u₂ s_in t_in hst_in
  -- First prove for 0 < s₀ ≤ t₀
  have hpos_case : ∀ s₀ t₀ : ℝ≥0, 0 < (s₀ : ℝ) → s₀ ≤ t₀ →
      Real.exp (2 * μ * (t₀ : ℝ)) *
        (‖(highProj N (S t₀ u₁ - S t₀ u₂)).val‖ ^ 2 - η ^ 2 * ‖(lowProj N (S t₀ u₁ - S t₀ u₂)).val‖ ^ 2) ≤
      Real.exp (2 * μ * (s₀ : ℝ)) *
        (‖(highProj N (S s₀ u₁ - S s₀ u₂)).val‖ ^ 2 - η ^ 2 * ‖(lowProj N (S s₀ u₁ - S s₀ u₂)).val‖ ^ 2) := by
    intro s₀ t₀ hs₀_pos hs₀t₀
    have hu1 := hS.solves u₁
    have hu2 := hS.solves u₂
    obtain ⟨C1, hC1_nn, hC1⟩ := prepared_trajectory_sobolev_bdd hν hβ hLipF hu1 hs₀_pos hs₀t₀
    obtain ⟨C2, hC2_nn, hC2⟩ := prepared_trajectory_sobolev_bdd hν hβ hLipF hu2 hs₀_pos hs₀t₀
    let w : ℝ → Velocity := fun s => S s.toNNReal u₁ - S s.toNNReal u₂
    let ΔF : ℝ → Velocity := fun s => F (S s.toNNReal u₁) - F (S s.toNNReal u₂)
    have hw_cont : Continuous w :=
      (hu1.1.comp continuous_real_toNNReal).sub (hu2.1.comp continuous_real_toNNReal)
    have hΔF_cont : Continuous ΔF :=
      (hLipF.continuous.comp (hu1.1.comp continuous_real_toNNReal)).sub
        (hLipF.continuous.comp (hu2.1.comp continuous_real_toNNReal))
    have hw_sob : ∀ s ∈ Set.Icc (s₀ : ℝ) (t₀ : ℝ),
        HasSobolev β (w s) ∧ sobolevSq β (w s) ≤ 2 * (C1 + C2) := by
      intro s hs
      have hs_nn : (s.toNNReal : ℝ) = s := Real.coe_toNNReal s (le_trans s₀.coe_nonneg hs.1)
      have h1 := hC1 s.toNNReal (by rw [hs_nn]; exact hs.1) (by rw [hs_nn]; exact hs.2)
      have h2 := hC2 s.toNNReal (by rw [hs_nn]; exact hs.1) (by rw [hs_nn]; exact hs.2)
      have hsub := hasSobolev_sub h1.1 h2.1
      exact ⟨hsub.1, by linarith [hsub.2, h1.2, h2.2]⟩
    -- Uniform bound on ‖ΔF s‖ on [s₀, t₀]
    obtain ⟨M_ΔF, hMΔF_nn, hMΔF⟩ : ∃ M : ℝ, 0 ≤ M ∧ ∀ s ∈ Set.Icc (s₀ : ℝ) (t₀ : ℝ), ‖ΔF s‖ ≤ M := by
      obtain ⟨s_m, _, hm⟩ := isCompact_Icc.exists_isMaxOn ⟨(s₀ : ℝ), le_rfl, hs₀t₀⟩ hΔF_cont.norm.continuousOn
      exact ⟨‖ΔF s_m‖, norm_nonneg _, fun s hs => hm hs⟩
    -- Mode-wise term
    let term (k : Mode) (s : ℝ) : ℝ :=
      (μ - ν * eigenvalue k ^ β) * ‖(w s).val k‖ ^ 2 -
      (inner ℂ ((w s).val k) ((Real.sqrt (eigenvalue k) : ℂ) • (ΔF s).val k)).re
    -- Truncated functionals for M ≥ N
    let hiSet (M : ℕ) : Finset Mode := (lowModeFinset M).filter (fun k => (N : ℝ) < eigenvalue k)
    let loSet : Finset Mode := lowModeFinset N
    let V (M : ℕ) (t : ℝ) : ℝ :=
      Real.exp (2 * μ * t) *
        ((∑ k ∈ hiSet M, ‖(w t).val k‖ ^ 2) - η ^ 2 * (∑ k ∈ loSet, ‖(w t).val k‖ ^ 2))
    let I_M (M : ℕ) (s : ℝ) : ℝ :=
      2 * Real.exp (2 * μ * s) *
        ((∑ k ∈ hiSet M, term k s) - η ^ 2 * (∑ k ∈ loSet, term k s))
    let I_inf (s : ℝ) : ℝ :=
      2 * Real.exp (2 * μ * s) *
        ((∑' k : Mode, if (N : ℝ) < eigenvalue k then term k s else 0) -
          η ^ 2 * (∑' k : Mode, if eigenvalue k ≤ (N : ℝ) then term k s else 0))
    -- Mode-wise FTC for every k : Mode
    have hmode_ftc : ∀ k : Mode,
        Real.exp (2 * μ * (t₀ : ℝ)) * ‖(w (t₀ : ℝ)).val k‖ ^ 2 -
        Real.exp (2 * μ * (s₀ : ℝ)) * ‖(w (s₀ : ℝ)).val k‖ ^ 2 =
        ∫ s in (s₀ : ℝ)..(t₀ : ℝ), 2 * Real.exp (2 * μ * s) * term k s := by
      intro k
      let z : ℝ → FourierVector := fun s => (w s).val k
      let g : ℝ → FourierVector := fun s => -((Real.sqrt (eigenvalue k) : ℂ) • (ΔF s).val k)
      have hz_c : ∀ j : Fin 2, Continuous (fun s => z s j) := fun j =>
        (continuous_vel_coord k j).comp hw_cont
      have hg_c : ∀ j : Fin 2, Continuous (fun s => g s j) := fun j => by
        change Continuous (fun s : ℝ => -((Real.sqrt (eigenvalue k) : ℂ) * (ΔF s).val k j))
        exact (continuous_const.mul ((continuous_vel_coord k j).comp hΔF_cont)).neg
      have hode : ∀ t ∈ Set.Icc (s₀ : ℝ) (t₀ : ℝ), ∀ j : Fin 2,
          z t j = z (s₀ : ℝ) j + ∫ s in (s₀ : ℝ)..t,
            (-((ν * eigenvalue k ^ β : ℝ) : ℂ) * z s j + g s j) := by
        intro t ht j
        have ht_nn : (t.toNNReal : ℝ) = t := Real.coe_toNNReal t (le_trans s₀.coe_nonneg ht.1)
        have h1_s := hu1.2.2 s₀ k j
        have h1_t := hu1.2.2 t.toNNReal k j
        have h2_s := hu2.2.2 s₀ k j
        have h2_t := hu2.2.2 t.toNNReal k j
        have hmid1 : IntervalIntegrable (fun s : ℝ =>
            f.val k j - ((ν * eigenvalue k ^ β : ℝ) : ℂ) * (S s.toNNReal u₁).val k j -
              preparedAdvection F (S s.toNNReal u₁) k j) volume (s₀ : ℝ) t :=
          h1_t.1.mono_set (by
            rw [ht_nn, Set.uIcc_of_le ht.1, Set.uIcc_of_le (le_trans s₀.coe_nonneg ht.1)]
            exact Set.Icc_subset_Icc_left s₀.coe_nonneg)
        have hmid2 : IntervalIntegrable (fun s : ℝ =>
            f.val k j - ((ν * eigenvalue k ^ β : ℝ) : ℂ) * (S s.toNNReal u₂).val k j -
              preparedAdvection F (S s.toNNReal u₂) k j) volume (s₀ : ℝ) t :=
          h2_t.1.mono_set (by
            rw [ht_nn, Set.uIcc_of_le ht.1, Set.uIcc_of_le (le_trans s₀.coe_nonneg ht.1)]
            exact Set.Icc_subset_Icc_left s₀.coe_nonneg)
        have hadd1 := intervalIntegral.integral_add_adjacent_intervals h1_s.1 hmid1
        have hadd2 := intervalIntegral.integral_add_adjacent_intervals h2_s.1 hmid2
        rw [ht_nn] at h1_t h2_t
        have hsub_int : ∫ s in (s₀ : ℝ)..t, (-((ν * eigenvalue k ^ β : ℝ) : ℂ) * z s j + g s j) =
            (∫ s in (s₀ : ℝ)..t, (f.val k j - ((ν * eigenvalue k ^ β : ℝ) : ℂ) * (S s.toNNReal u₁).val k j -
              preparedAdvection F (S s.toNNReal u₁) k j)) -
            (∫ s in (s₀ : ℝ)..t, (f.val k j - ((ν * eigenvalue k ^ β : ℝ) : ℂ) * (S s.toNNReal u₂).val k j -
              preparedAdvection F (S s.toNNReal u₂) k j)) := by
          rw [← intervalIntegral.integral_sub hmid1 hmid2]
          refine intervalIntegral.integral_congr fun s _ => ?_
          change _ + -((Real.sqrt (eigenvalue k) : ℂ) * ((F (S s.toNNReal u₁)).val k j - (F (S s.toNNReal u₂)).val k j)) = _
          dsimp [z, w, preparedAdvection]
          change -((ν * eigenvalue k ^ β : ℝ) : ℂ) * ((S s.toNNReal u₁).val k j - (S s.toNNReal u₂).val k j) + _ = _
          ring
        rw [hsub_int]
        have hz_t : z t j = (S t.toNNReal u₁).val k j - (S t.toNNReal u₂).val k j := rfl
        have hz_s : z (s₀ : ℝ) j = (S s₀ u₁).val k j - (S s₀ u₂).val k j := by
          dsimp [z, w]; rw [Real.toNNReal_coe]
        rw [hz_t, hz_s]
        linear_combination (h1_t.2 - h1_s.2 - hadd1) - (h2_t.2 - h2_s.2 - hadd2)
      have hftc := mode_weighted_norm_sq_ftc (lam := ν * eigenvalue k ^ β) (μ := μ)
        (NNReal.coe_le_coe.mpr hs₀t₀) (fun j => (hz_c j).continuousOn) (fun j => (hg_c j).continuousOn) hode
      dsimp only [z, g] at hftc
      rw [hftc]
      refine intervalIntegral.integral_congr fun s _ => ?_
      dsimp only [term]
      rw [inner_neg_right, Complex.neg_re]; ring
    -- Continuity of term k
    have hterm_cont : ∀ k : Mode, Continuous (fun s => 2 * Real.exp (2 * μ * s) * term k s) := by
      intro k
      have hw_k : Continuous (fun s => (w s).val k) :=
        (continuous_fourier_eval k).comp (continuous_subtype_val.comp hw_cont)
      have hF_k : Continuous (fun s => (ΔF s).val k) :=
        (continuous_fourier_eval k).comp (continuous_subtype_val.comp hΔF_cont)
      dsimp [term]
      exact (continuous_const.mul (Real.continuous_exp.comp (continuous_const.mul continuous_id))).mul
        ((continuous_const.mul (hw_k.norm.pow 2)).sub
          (Complex.continuous_re.comp (hw_k.inner (continuous_const.smul hF_k))))
    -- Sum hmode_ftc to get V M (t₀) - V M (s₀) = ∫_{s₀}^{t₀} I_M M s ds
    have hV_ftc : ∀ M : ℕ, V M (t₀ : ℝ) - V M (s₀ : ℝ) =
        ∫ s in (s₀ : ℝ)..(t₀ : ℝ), I_M M s := by
      intro M
      have hhi : Real.exp (2 * μ * (t₀ : ℝ)) * (∑ k ∈ hiSet M, ‖(w (t₀ : ℝ)).val k‖ ^ 2) -
          Real.exp (2 * μ * (s₀ : ℝ)) * (∑ k ∈ hiSet M, ‖(w (s₀ : ℝ)).val k‖ ^ 2) =
          ∫ s in (s₀ : ℝ)..(t₀ : ℝ), 2 * Real.exp (2 * μ * s) * ∑ k ∈ hiSet M, term k s := by
        rw [Finset.mul_sum, Finset.mul_sum, ← Finset.sum_sub_distrib]
        have hsum_eq : ∑ k ∈ hiSet M, (Real.exp (2 * μ * (t₀ : ℝ)) * ‖(w (t₀ : ℝ)).val k‖ ^ 2 -
            Real.exp (2 * μ * (s₀ : ℝ)) * ‖(w (s₀ : ℝ)).val k‖ ^ 2) =
            ∑ k ∈ hiSet M, ∫ s in (s₀ : ℝ)..(t₀ : ℝ), 2 * Real.exp (2 * μ * s) * term k s :=
          Finset.sum_congr rfl fun k _ => hmode_ftc k
        rw [hsum_eq, ← intervalIntegral.integral_finset_sum fun k _ => (hterm_cont k).intervalIntegrable _ _]
        refine intervalIntegral.integral_congr fun s _ => (Finset.mul_sum _ _ _).symm
      have hlo : Real.exp (2 * μ * (t₀ : ℝ)) * (∑ k ∈ loSet, ‖(w (t₀ : ℝ)).val k‖ ^ 2) -
          Real.exp (2 * μ * (s₀ : ℝ)) * (∑ k ∈ loSet, ‖(w (s₀ : ℝ)).val k‖ ^ 2) =
          ∫ s in (s₀ : ℝ)..(t₀ : ℝ), 2 * Real.exp (2 * μ * s) * ∑ k ∈ loSet, term k s := by
        rw [Finset.mul_sum, Finset.mul_sum, ← Finset.sum_sub_distrib]
        have hsum_eq : ∑ k ∈ loSet, (Real.exp (2 * μ * (t₀ : ℝ)) * ‖(w (t₀ : ℝ)).val k‖ ^ 2 -
            Real.exp (2 * μ * (s₀ : ℝ)) * ‖(w (s₀ : ℝ)).val k‖ ^ 2) =
            ∑ k ∈ loSet, ∫ s in (s₀ : ℝ)..(t₀ : ℝ), 2 * Real.exp (2 * μ * s) * term k s :=
          Finset.sum_congr rfl fun k _ => hmode_ftc k
        rw [hsum_eq, ← intervalIntegral.integral_finset_sum fun k _ => (hterm_cont k).intervalIntegrable _ _]
        refine intervalIntegral.integral_congr fun s _ => (Finset.mul_sum _ _ _).symm
      have hi_hi : IntervalIntegrable (fun s => 2 * Real.exp (2 * μ * s) * ∑ k ∈ hiSet M, term k s) volume (s₀ : ℝ) (t₀ : ℝ) := by
        have heq : (fun s => 2 * Real.exp (2 * μ * s) * ∑ k ∈ hiSet M, term k s) =
            fun s => ∑ k ∈ hiSet M, 2 * Real.exp (2 * μ * s) * term k s := by ext s; rw [Finset.mul_sum]
        rw [heq]; exact (continuous_finset_sum _ fun k _ => hterm_cont k).intervalIntegrable _ _
      have hi_lo : IntervalIntegrable (fun s => η ^ 2 * (2 * Real.exp (2 * μ * s) * ∑ k ∈ loSet, term k s)) volume (s₀ : ℝ) (t₀ : ℝ) := by
        have heq : (fun s => η ^ 2 * (2 * Real.exp (2 * μ * s) * ∑ k ∈ loSet, term k s)) =
            fun s => η ^ 2 * ∑ k ∈ loSet, 2 * Real.exp (2 * μ * s) * term k s := by
          ext s; rw [Finset.mul_sum]
        rw [heq]; exact ((continuous_finset_sum _ fun k _ => hterm_cont k).const_mul _).intervalIntegrable _ _
      have hV_sub : V M (t₀ : ℝ) - V M (s₀ : ℝ) =
          (Real.exp (2 * μ * (t₀ : ℝ)) * (∑ k ∈ hiSet M, ‖(w (t₀ : ℝ)).val k‖ ^ 2) -
            Real.exp (2 * μ * (s₀ : ℝ)) * (∑ k ∈ hiSet M, ‖(w (s₀ : ℝ)).val k‖ ^ 2)) -
          η ^ 2 * (Real.exp (2 * μ * (t₀ : ℝ)) * (∑ k ∈ loSet, ‖(w (t₀ : ℝ)).val k‖ ^ 2) -
            Real.exp (2 * μ * (s₀ : ℝ)) * (∑ k ∈ loSet, ‖(w (s₀ : ℝ)).val k‖ ^ 2)) := by
        dsimp [V]; ring
      rw [hV_sub, hhi, hlo, ← intervalIntegral.integral_const_mul, ← intervalIntegral.integral_sub hi_hi hi_lo]
      refine intervalIntegral.integral_congr fun s _ => by dsimp [I_M]; ring
    -- Summability & uniform dominating bound of |term k s| on [s₀, t₀]
    have hterm_abs_bound : ∀ s ∈ Set.Icc (s₀ : ℝ) (t₀ : ℝ),
        Summable (fun k : Mode => |term k s|) ∧
        (∑' k : Mode, |term k s|) ≤
          (|μ| + ν + 1) * (2 * (C1 + C2)) + M_ΔF ^ 2 := by
      intro s hs
      have hws := hw_sob s hs
      have hpt_abs : ∀ k : Mode, |term k s| ≤
          (|μ| + ν + 1) * (eigenvalue k ^ β * ‖(w s).val k‖ ^ 2) + ‖(ΔF s).val k‖ ^ 2 := by
        intro k
        by_cases hk : k = 0
        · subst hk; dsimp [term]; rw [(w s).prop.1]; simp
        · have heig1 : 1 ≤ eigenvalue k := eigenvalue_ge_one hk
          have heig_le : eigenvalue k ≤ eigenvalue k ^ β := by
            have := Real.rpow_le_rpow_of_exponent_le heig1 (le_of_lt hβ)
            simpa only [Real.rpow_one] using this
          have h1_le : 1 ≤ eigenvalue k ^ β := le_trans heig1 heig_le
          dsimp only [term]
          have htri : |(μ - ν * eigenvalue k ^ β) * ‖(w s).val k‖ ^ 2 -
              (inner ℂ ((w s).val k) ((Real.sqrt (eigenvalue k) : ℂ) • (ΔF s).val k)).re| ≤
              (|μ| + ν * eigenvalue k ^ β) * ‖(w s).val k‖ ^ 2 +
              Real.sqrt (eigenvalue k) * ‖(w s).val k‖ * ‖(ΔF s).val k‖ := by
            have ha := abs_sub ((μ - ν * eigenvalue k ^ β) * ‖(w s).val k‖ ^ 2)
              ((inner ℂ ((w s).val k) ((Real.sqrt (eigenvalue k) : ℂ) • (ΔF s).val k)).re)
            have hfirst : |(μ - ν * eigenvalue k ^ β) * ‖(w s).val k‖ ^ 2| ≤
                (|μ| + ν * eigenvalue k ^ β) * ‖(w s).val k‖ ^ 2 := by
              rw [abs_mul, abs_of_nonneg (sq_nonneg ‖(w s).val k‖)]
              refine mul_le_mul_of_nonneg_right ?_ (sq_nonneg _)
              calc |μ - ν * eigenvalue k ^ β|
                  ≤ |μ| + |ν * eigenvalue k ^ β| := abs_sub _ _
                _ = |μ| + ν * eigenvalue k ^ β := by
                    rw [abs_of_nonneg (mul_nonneg (le_of_lt hν) (Real.rpow_nonneg (eigenvalue_nonneg k) β))]
            have hsec : |(inner ℂ ((w s).val k) ((Real.sqrt (eigenvalue k) : ℂ) • (ΔF s).val k)).re| ≤
                Real.sqrt (eigenvalue k) * ‖(w s).val k‖ * ‖(ΔF s).val k‖ := by
              calc |(inner ℂ ((w s).val k) ((Real.sqrt (eigenvalue k) : ℂ) • (ΔF s).val k)).re|
                  ≤ ‖inner ℂ ((w s).val k) ((Real.sqrt (eigenvalue k) : ℂ) • (ΔF s).val k)‖ :=
                    Complex.abs_re_le_norm _
                _ ≤ ‖(w s).val k‖ * ‖(Real.sqrt (eigenvalue k) : ℂ) • (ΔF s).val k‖ :=
                    norm_inner_le_norm _ _
                _ = Real.sqrt (eigenvalue k) * ‖(w s).val k‖ * ‖(ΔF s).val k‖ := by
                    rw [norm_smul, Complex.norm_real, Real.norm_of_nonneg (Real.sqrt_nonneg _)]; ring
            linarith
          have ham : Real.sqrt (eigenvalue k) * ‖(w s).val k‖ * ‖(ΔF s).val k‖ ≤
              eigenvalue k * ‖(w s).val k‖ ^ 2 + ‖(ΔF s).val k‖ ^ 2 := by
            have hsq := sq_nonneg (Real.sqrt (eigenvalue k) * ‖(w s).val k‖ - ‖(ΔF s).val k‖)
            have hsr : (Real.sqrt (eigenvalue k) * ‖(w s).val k‖) ^ 2 = eigenvalue k * ‖(w s).val k‖ ^ 2 := by
              rw [mul_pow, Real.sq_sqrt (eigenvalue_nonneg k)]
            have hexp : (Real.sqrt (eigenvalue k) * ‖(w s).val k‖ - ‖(ΔF s).val k‖) ^ 2 =
                (Real.sqrt (eigenvalue k) * ‖(w s).val k‖) ^ 2 -
                2 * (Real.sqrt (eigenvalue k) * ‖(w s).val k‖ * ‖(ΔF s).val k‖) + ‖(ΔF s).val k‖ ^ 2 := by ring
            rw [hexp, hsr] at hsq
            nlinarith [mul_nonneg (eigenvalue_nonneg k) (sq_nonneg ‖(w s).val k‖), sq_nonneg ‖(ΔF s).val k‖]
          have hcomb : (|μ| + ν * eigenvalue k ^ β) * ‖(w s).val k‖ ^ 2 + eigenvalue k * ‖(w s).val k‖ ^ 2 ≤
              (|μ| + ν + 1) * (eigenvalue k ^ β * ‖(w s).val k‖ ^ 2) := by
            have hmu_le : |μ| ≤ |μ| * eigenvalue k ^ β := le_mul_of_one_le_right (abs_nonneg _) h1_le
            nlinarith [sq_nonneg ‖(w s).val k‖]
          linarith
      have hdom : Summable (fun k : Mode =>
          (|μ| + ν + 1) * (eigenvalue k ^ β * ‖(w s).val k‖ ^ 2) + ‖(ΔF s).val k‖ ^ 2) :=
        (hws.1.mul_left _).add (vel_summable_norm_sq (ΔF s))
      have hsum : Summable (fun k : Mode => |term k s|) :=
        Summable.of_nonneg_of_le (fun _ => abs_nonneg _) hpt_abs hdom
      refine ⟨hsum, ?_⟩
      calc ∑' k : Mode, |term k s|
          ≤ ∑' k : Mode, ((|μ| + ν + 1) * (eigenvalue k ^ β * ‖(w s).val k‖ ^ 2) + ‖(ΔF s).val k‖ ^ 2) :=
            hsum.tsum_le_tsum hpt_abs hdom
        _ = (|μ| + ν + 1) * sobolevSq β (w s) + ‖ΔF s‖ ^ 2 := by
            rw [(hws.1.mul_left _).tsum_add (vel_summable_norm_sq _), tsum_mul_left, ← vel_norm_sq]; rfl
        _ ≤ (|μ| + ν + 1) * (2 * (C1 + C2)) + M_ΔF ^ 2 := by
            have h1 := mul_le_mul_of_nonneg_left hws.2 (by positivity : 0 ≤ |μ| + ν + 1)
            have h2 := pow_le_pow_left₀ (norm_nonneg _) (hMΔF s hs) 2
            linarith
    -- Dominated convergence on Ioc s₀ t₀!
    set C_dom : ℝ := 2 * Real.exp (2 * |μ| * (t₀ : ℝ)) *
      (1 + η ^ 2) * ((|μ| + ν + 1) * (2 * (C1 + C2)) + M_ΔF ^ 2)
    have hIM_cont : ∀ M : ℕ, Continuous (I_M M) := by
      intro M
      have heq : I_M M = fun s => (∑ k ∈ hiSet M, 2 * Real.exp (2 * μ * s) * term k s) -
          η ^ 2 * (∑ k ∈ loSet, 2 * Real.exp (2 * μ * s) * term k s) := by
        ext s; dsimp [I_M]; rw [← Finset.mul_sum, ← Finset.mul_sum]; ring
      rw [heq]
      exact (continuous_finset_sum _ fun k _ => hterm_cont k).sub
        (continuous_const.mul (continuous_finset_sum _ fun k _ => hterm_cont k))
    have hIM_bound : ∀ M : ℕ, ∀ s ∈ Set.Icc (s₀ : ℝ) (t₀ : ℝ), ‖I_M M s‖ ≤ C_dom := by
      intro M s hs
      have habs := hterm_abs_bound s hs
      have h1 : |∑ k ∈ hiSet M, term k s| ≤ ∑' k : Mode, |term k s| :=
        le_trans (Finset.abs_sum_le_sum_abs _ _)
          (habs.1.sum_le_tsum (hiSet M) (fun _ _ => abs_nonneg _))
      have h2 : |∑ k ∈ loSet, term k s| ≤ ∑' k : Mode, |term k s| :=
        le_trans (Finset.abs_sum_le_sum_abs _ _)
          (habs.1.sum_le_tsum loSet (fun _ _ => abs_nonneg _))
      have hexp_le : Real.exp (2 * μ * s) ≤ Real.exp (2 * |μ| * (t₀ : ℝ)) := by
        apply Real.exp_le_exp.mpr
        have hs_nn : 0 ≤ s := le_trans s₀.coe_nonneg hs.1
        calc 2 * μ * s ≤ 2 * |μ| * s := by nlinarith [le_abs_self μ]
          _ ≤ 2 * |μ| * (t₀ : ℝ) := by nlinarith [abs_nonneg μ, hs.2]
      rw [Real.norm_eq_abs]
      dsimp only [I_M]
      rw [abs_mul, abs_mul, abs_of_nonneg (by norm_num : (0 : ℝ) ≤ 2),
        abs_of_nonneg (le_of_lt (Real.exp_pos _))]
      have hinner : |(∑ k ∈ hiSet M, term k s) - η ^ 2 * ∑ k ∈ loSet, term k s| ≤
          (1 + η ^ 2) * ((|μ| + ν + 1) * (2 * (C1 + C2)) + M_ΔF ^ 2) := by
        calc |(∑ k ∈ hiSet M, term k s) - η ^ 2 * ∑ k ∈ loSet, term k s|
            ≤ |∑ k ∈ hiSet M, term k s| + |η ^ 2 * ∑ k ∈ loSet, term k s| := abs_sub _ _
          _ = |∑ k ∈ hiSet M, term k s| + η ^ 2 * |∑ k ∈ loSet, term k s| := by
              rw [abs_mul, abs_of_nonneg (sq_nonneg η)]
          _ ≤ (∑' k : Mode, |term k s|) + η ^ 2 * (∑' k : Mode, |term k s|) := by
              nlinarith [sq_nonneg η]
          _ = (1 + η ^ 2) * (∑' k : Mode, |term k s|) := by ring
          _ ≤ (1 + η ^ 2) * ((|μ| + ν + 1) * (2 * (C1 + C2)) + M_ΔF ^ 2) :=
              mul_le_mul_of_nonneg_left habs.2 (by positivity)
      calc 2 * Real.exp (2 * μ * s) * |(∑ k ∈ hiSet M, term k s) - η ^ 2 * ∑ k ∈ loSet, term k s|
          ≤ 2 * Real.exp (2 * |μ| * (t₀ : ℝ)) *
              ((1 + η ^ 2) * ((|μ| + ν + 1) * (2 * (C1 + C2)) + M_ΔF ^ 2)) :=
            mul_le_mul (mul_le_mul_of_nonneg_left hexp_le (by norm_num)) hinner
              (abs_nonneg _) (by positivity)
        _ = C_dom := by dsimp only [C_dom]; ring
    have hIM_tend : ∀ s ∈ Set.Icc (s₀ : ℝ) (t₀ : ℝ), Tendsto (fun M => I_M M s) atTop (𝓝 (I_inf s)) := by
      intro s hs
      have habs := hterm_abs_bound s hs
      have hhi_sum : Summable (fun k : Mode => if (N : ℝ) < eigenvalue k then term k s else 0) :=
        Summable.of_norm_bounded habs.1 fun k => by
          by_cases hk : (N : ℝ) < eigenvalue k
          · rw [if_pos hk, Real.norm_eq_abs]
          · rw [if_neg hk, norm_zero]; exact abs_nonneg _
      have hhi_eq : ∀ M : ℕ, ∑ k ∈ hiSet M, term k s =
          ∑ k ∈ lowModeFinset M, if (N : ℝ) < eigenvalue k then term k s else 0 := fun M => by
        dsimp [hiSet]; rw [Finset.sum_filter]
      have hlo_eq : ∑ k ∈ loSet, term k s =
          ∑' k : Mode, if eigenvalue k ≤ (N : ℝ) then term k s else 0 := by
        rw [tsum_eq_sum (s := loSet)]
        · refine Finset.sum_congr rfl fun k hk => by rw [if_pos (mem_lowModeFinset.mp hk)]
        · intro k hk; rw [mem_lowModeFinset] at hk; rw [if_neg hk]
      have hhi_tend : Tendsto (fun M => ∑ k ∈ hiSet M, term k s) atTop
          (𝓝 (∑' k : Mode, if (N : ℝ) < eigenvalue k then term k s else 0)) := by
        simp_rw [hhi_eq]; exact tendsto_sum_lowModeFinset hhi_sum
      dsimp only [I_M, I_inf]
      rw [← hlo_eq]
      exact tendsto_const_nhds.mul (hhi_tend.sub tendsto_const_nhds)
    -- Apply DCT on μ_int = volume.restrict (Ioc s₀ t₀)
    have hDCT : Tendsto (fun M => ∫ s in (s₀ : ℝ)..(t₀ : ℝ), I_M M s) atTop
        (𝓝 (∫ s in (s₀ : ℝ)..(t₀ : ℝ), I_inf s)) := by
      simp_rw [intervalIntegral.integral_of_le (NNReal.coe_le_coe.mpr hs₀t₀)]
      refine MeasureTheory.tendsto_integral_of_dominated_convergence (fun _ => C_dom) ?_ ?_ ?_ ?_
      · intro M; exact (hIM_cont M).aestronglyMeasurable
      · exact integrableOn_const (by rw [Real.volume_Ioc]; exact ENNReal.ofReal_ne_top)
      · intro M
        filter_upwards [ae_restrict_mem measurableSet_Ioc] with s hs
        exact hIM_bound M s ⟨le_of_lt hs.1, hs.2⟩
      · filter_upwards [ae_restrict_mem measurableSet_Ioc] with s hs
        exact hIM_tend s ⟨le_of_lt hs.1, hs.2⟩
    -- Pointwise I_inf s ≤ 0 on [s₀, t₀] by hypothesis hpt!
    have hIinf_le : ∀ s ∈ Set.Icc (s₀ : ℝ) (t₀ : ℝ), I_inf s ≤ 0 := by
      intro s hs
      have hsob := (hw_sob s hs).1
      have hp := hpt (S s.toNNReal u₁) (S s.toNNReal u₂) hsob
      exact mul_nonpos_of_nonneg_of_nonpos (by positivity) hp
    have hint_le_zero : ∫ s in (s₀ : ℝ)..(t₀ : ℝ), I_inf s ≤ 0 := by
      rw [intervalIntegral.integral_of_le (NNReal.coe_le_coe.mpr hs₀t₀)]
      refine setIntegral_nonpos measurableSet_Ioc fun s hs => hIinf_le s ⟨le_of_lt hs.1, hs.2⟩
    -- Limit of V M (t₀) - V M (s₀) as M → ∞
    have hV_tend : ∀ t : ℝ≥0, Tendsto (fun M => V M (t : ℝ)) atTop
        (𝓝 (Real.exp (2 * μ * (t : ℝ)) *
          (‖(highProj N (S t u₁ - S t u₂)).val‖ ^ 2 - η ^ 2 * ‖(lowProj N (S t u₁ - S t u₂)).val‖ ^ 2))) := by
      intro t
      have hwt : w (t : ℝ) = S t u₁ - S t u₂ := by dsimp [w]; rw [Real.toNNReal_coe]
      have hlo_eq : ∑ k ∈ loSet, ‖(w (t : ℝ)).val k‖ ^ 2 = ‖(lowProj N (S t u₁ - S t u₂)).val‖ ^ 2 := by
        rw [hwt, vel_norm_sq, tsum_eq_sum (s := loSet)]
        · refine Finset.sum_congr rfl fun k hk => ?_
          change ‖(S t u₁ - S t u₂).val k‖ ^ 2 = ‖if eigenvalue k ≤ (N : ℝ) then (S t u₁ - S t u₂).val k else 0‖ ^ 2
          rw [if_pos (mem_lowModeFinset.mp hk)]
        · intro k hk
          rw [mem_lowModeFinset] at hk
          change ‖if eigenvalue k ≤ (N : ℝ) then (S t u₁ - S t u₂).val k else 0‖ ^ 2 = 0
          rw [if_neg hk]; simp
      have hhi_eq : ∀ M : ℕ, ∑ k ∈ hiSet M, ‖(w (t : ℝ)).val k‖ ^ 2 =
          ∑ k ∈ lowModeFinset M, ‖(highProj N (S t u₁ - S t u₂)).val.val k‖ ^ 2 := fun M => by
        rw [hwt]; dsimp [hiSet]; rw [Finset.sum_filter]
        refine Finset.sum_congr rfl fun k _ => ?_
        change (if (N : ℝ) < eigenvalue k then ‖(S t u₁ - S t u₂).val k‖ ^ 2 else 0) =
          ‖if (N : ℝ) < eigenvalue k then (S t u₁ - S t u₂).val k else 0‖ ^ 2
        by_cases hk : (N : ℝ) < eigenvalue k <;> simp [hk]
      have hhi_tend : Tendsto (fun M => ∑ k ∈ hiSet M, ‖(w (t : ℝ)).val k‖ ^ 2) atTop
          (𝓝 (‖(highProj N (S t u₁ - S t u₂)).val‖ ^ 2)) := by
        simp_rw [hhi_eq]; rw [vel_norm_sq]
        exact tendsto_sum_lowModeFinset (vel_summable_norm_sq _)
      dsimp only [V]
      rw [hlo_eq]
      exact tendsto_const_nhds.mul (hhi_tend.sub tendsto_const_nhds)
    have hV_sub_tend : Tendsto (fun M => V M (t₀ : ℝ) - V M (s₀ : ℝ)) atTop
        (𝓝 (Real.exp (2 * μ * (t₀ : ℝ)) *
            (‖(highProj N (S t₀ u₁ - S t₀ u₂)).val‖ ^ 2 - η ^ 2 * ‖(lowProj N (S t₀ u₁ - S t₀ u₂)).val‖ ^ 2) -
          Real.exp (2 * μ * (s₀ : ℝ)) *
            (‖(highProj N (S s₀ u₁ - S s₀ u₂)).val‖ ^ 2 - η ^ 2 * ‖(lowProj N (S s₀ u₁ - S s₀ u₂)).val‖ ^ 2))) :=
      (hV_tend t₀).sub (hV_tend s₀)
    have hV_sub_eq : (fun M => V M (t₀ : ℝ) - V M (s₀ : ℝ)) = fun M => ∫ s in (s₀ : ℝ)..(t₀ : ℝ), I_M M s :=
      funext hV_ftc
    rw [hV_sub_eq] at hV_sub_tend
    have huniq := tendsto_nhds_unique hV_sub_tend hDCT
    linarith
  -- Handle s_in = 0 by taking s₀ → 0⁺!
  rcases eq_or_lt_of_le s_in.coe_nonneg with hs0 | hs0_pos
  · have hs_eq : s_in = 0 := NNReal.coe_eq_zero.mp hs0.symm
    subst hs_eq
    rcases eq_or_lt_of_le t_in.coe_nonneg with ht0 | ht0_pos
    · have ht_eq : t_in = 0 := NNReal.coe_eq_zero.mp ht0.symm
      subst ht_eq; exact le_rfl
    · let seq : ℕ → ℝ≥0 := fun n => ⟨(t_in : ℝ) / ((n : ℝ) + 1), by positivity⟩
      have hseq_tend : Tendsto seq atTop (𝓝 0) := by
        rw [← NNReal.tendsto_coe]
        change Tendsto (fun n : ℕ => (t_in : ℝ) / ((n : ℝ) + 1)) atTop (𝓝 0)
        simpa using tendsto_const_nhds.div_atTop
          (tendsto_natCast_atTop_atTop.atTop_add tendsto_const_nhds)
      have hcont_rhs : Continuous (fun s : ℝ≥0 =>
          Real.exp (2 * μ * (s : ℝ)) *
            (‖(highProj N (S s u₁ - S s u₂)).val‖ ^ 2 - η ^ 2 * ‖(lowProj N (S s u₁ - S s u₂)).val‖ ^ 2)) := by
        have hw_c : Continuous (fun s : ℝ≥0 => S s u₁ - S s u₂) := (hS.solves u₁).1.sub (hS.solves u₂).1
        exact (Real.continuous_exp.comp (continuous_const.mul NNReal.continuous_coe)).mul
          ((((highProjCLM N).continuous.comp hw_c).norm.pow 2).sub
            (continuous_const.mul (((lowProjCLM N).continuous.comp hw_c).norm.pow 2)))
      have hrhs_tend := (hcont_rhs.tendsto 0).comp hseq_tend
      refine ge_of_tendsto hrhs_tend (Eventually.of_forall fun n => ?_)
      have hpos : 0 < (seq n : ℝ) := by change 0 < (t_in : ℝ) / ((n : ℝ) + 1); positivity
      have hle : seq n ≤ t_in := by
        change (t_in : ℝ) / ((n : ℝ) + 1) ≤ (t_in : ℝ)
        exact div_le_self (le_of_lt ht0_pos) (by linarith [Nat.cast_nonneg (α := ℝ) n])
      exact hpos_case (seq n) t_in hpos hle
  · exact hpos_case s_in t_in hs0_pos hst_in

set_option maxHeartbeats 800000 in
/-- Global `L²` energy decay along ANY true-NS trajectory on `[0, T]` that has a uniform
`HasSobolev β` (`β > 1`) bound on every compact subinterval `[s₀, t₀] ⊂ (0, T]`.
Uses finite-mode FTC + DCT + `advBilin_self_inner_zero`! -/
theorem trajectory_l2_energy_decay
    {ν β : ℝ} (hν : 0 < ν) (hβ : 1 < β)
    {f u₀ : Velocity} {T : ℝ≥0} {u : ℝ≥0 → Velocity}
    (hu_cont : Continuous u) (hu0 : u 0 = u₀)
    (hu_ode : ∀ (t : ℝ≥0), t ≤ T → ∀ (k : Mode) (j : Fin 2),
      (u t).val k j = u₀.val k j + ∫ s in (0 : ℝ)..(t : ℝ),
        (f.val k j - ((ν * eigenvalue k ^ β : ℝ) : ℂ) * (u s.toNNReal).val k j -
          advection (u s.toNNReal) k j))
    (hu_sob : ∀ s₀ t₀ : ℝ, 0 < s₀ → s₀ ≤ t₀ → t₀ ≤ (T : ℝ) →
      ∃ C : ℝ, ∀ t : ℝ≥0, s₀ ≤ (t : ℝ) → (t : ℝ) ≤ t₀ →
        HasSobolev β (u t) ∧ sobolevSq β (u t) ≤ C) :
    ∀ t : ℝ≥0, t ≤ T →
      ‖u t‖ ^ 2 ≤ Real.exp (-ν * (t : ℝ)) * ‖u₀‖ ^ 2 +
        (1 - Real.exp (-ν * (t : ℝ))) * (‖f‖ ^ 2 / ν ^ 2) := by
  intro t₀ ht₀T
  -- Prove weighted form for 0 < s₀ ≤ t₀
  have hdecay : ∀ s₀ : ℝ≥0, 0 < (s₀ : ℝ) → s₀ ≤ t₀ →
      Real.exp (ν * (t₀ : ℝ)) * ‖u t₀‖ ^ 2 - Real.exp (ν * (s₀ : ℝ)) * ‖u s₀‖ ^ 2 ≤
        (Real.exp (ν * (t₀ : ℝ)) - Real.exp (ν * (s₀ : ℝ))) * (‖f‖ ^ 2 / ν ^ 2) := by
    intro s₀ hs₀_pos hs₀t₀
    obtain ⟨C_sob, hCsob⟩ := hu_sob (s₀ : ℝ) (t₀ : ℝ) hs₀_pos hs₀t₀ ht₀T
    have hCsob_nn : 0 ≤ C_sob :=
      le_trans (sobolevSq_nonneg β (u s₀)) (hCsob s₀ le_rfl hs₀t₀).2
    let term (k : Mode) (s : ℝ) : ℝ :=
      (ν / 2 - ν * eigenvalue k ^ β) * ‖(u s.toNNReal).val k‖ ^ 2 +
      (inner ℂ ((u s.toNNReal).val k) (f.val k - advBilinCoeff (u s.toNNReal) (u s.toNNReal) k)).re
    let I_M (M : ℕ) (s : ℝ) : ℝ := 2 * Real.exp (ν * s) * ∑ k ∈ lowModeFinset M, term k s
    let I_inf (s : ℝ) : ℝ := 2 * Real.exp (ν * s) * ∑' k : Mode, term k s
    have hterm_cont : ∀ k : Mode, Continuous (fun s : ℝ => 2 * Real.exp (ν * s) * term k s) := by
      intro k
      have hu_k : Continuous (fun s : ℝ => (u s.toNNReal).val k) :=
        (continuous_fourier_eval k).comp (continuous_subtype_val.comp (hu_cont.comp continuous_real_toNNReal))
      have hadv_k : Continuous (fun s : ℝ => advBilinCoeff (u s.toNNReal) (u s.toNNReal) k) := by
        have hc0 : Continuous (fun s : ℝ => advBilinCoeff (u s.toNNReal) (u s.toNNReal) k 0) := by
          simp_rw [advBilinCoeff_diag]; exact (continuous_advection_coord k 0).comp (hu_cont.comp continuous_real_toNNReal)
        have hc1 : Continuous (fun s : ℝ => advBilinCoeff (u s.toNNReal) (u s.toNNReal) k 1) := by
          simp_rw [advBilinCoeff_diag]; exact (continuous_advection_coord k 1).comp (hu_cont.comp continuous_real_toNNReal)
        rw [continuous_iff_continuousAt]
        intro s
        have heq : (fun x : ℝ => advBilinCoeff (u x.toNNReal) (u x.toNNReal) k) =
            (WithLp.equiv 2 (Fin 2 → ℂ)).symm ∘
              (fun (x : ℝ) j => advBilinCoeff (u x.toNNReal) (u x.toNNReal) k j) := rfl
        rw [heq]
        refine ((PiLp.continuous_toLp 2 (fun _ : Fin 2 => ℂ)).comp (continuous_pi fun j => ?_)).continuousAt
        fin_cases j <;> assumption
      dsimp [term]
      exact (continuous_const.mul (Real.continuous_exp.comp (continuous_const.mul continuous_id))).mul
        ((continuous_const.mul (hu_k.norm.pow 2)).add
          (Complex.continuous_re.comp (hu_k.inner (continuous_const.sub hadv_k))))
    -- Mode-wise FTC on [s₀, t₀]
    have hmode_ftc : ∀ k : Mode,
        Real.exp (ν * (t₀ : ℝ)) * ‖(u t₀).val k‖ ^ 2 - Real.exp (ν * (s₀ : ℝ)) * ‖(u s₀).val k‖ ^ 2 =
        ∫ s in (s₀ : ℝ)..(t₀ : ℝ), 2 * Real.exp (ν * s) * term k s := by
      intro k
      let z : ℝ → FourierVector := fun s => (u s.toNNReal).val k
      let g : ℝ → FourierVector := fun s => f.val k - advBilinCoeff (u s.toNNReal) (u s.toNNReal) k
      have hz_c : ∀ j : Fin 2, Continuous (fun s => z s j) := fun j =>
        (continuous_vel_coord k j).comp (hu_cont.comp continuous_real_toNNReal)
      have hg_c : ∀ j : Fin 2, Continuous (fun s => g s j) := fun j => by
        change Continuous (fun s : ℝ => f.val k j - advBilinCoeff (u s.toNNReal) (u s.toNNReal) k j)
        simp_rw [advBilinCoeff_diag]
        exact continuous_const.sub ((continuous_advection_coord k j).comp (hu_cont.comp continuous_real_toNNReal))
      have hode : ∀ t ∈ Set.Icc (s₀ : ℝ) (t₀ : ℝ), ∀ j : Fin 2,
          z t j = z (s₀ : ℝ) j + ∫ s in (s₀ : ℝ)..t,
            (-((ν * eigenvalue k ^ β : ℝ) : ℂ) * z s j + g s j) := by
        intro t ht j
        have ht_nn : (t.toNNReal : ℝ) = t := Real.coe_toNNReal t (le_trans s₀.coe_nonneg ht.1)
        have ht_T : t.toNNReal ≤ T := by
          change (t.toNNReal : ℝ) ≤ (T : ℝ); rw [ht_nn]; exact le_trans ht.2 ht₀T
        have h1 := hu_ode s₀ (le_trans hs₀t₀ ht₀T) k j
        have h2 := hu_ode t.toNNReal ht_T k j
        rw [ht_nn] at h2
        have hrhs_c : Continuous (fun s : ℝ =>
            f.val k j - ((ν * eigenvalue k ^ β : ℝ) : ℂ) * (u s.toNNReal).val k j -
              advection (u s.toNNReal) k j) :=
          (continuous_const.sub (continuous_const.mul (hz_c j))).sub
            ((continuous_advection_coord k j).comp (hu_cont.comp continuous_real_toNNReal))
        have hadd := intervalIntegral.integral_add_adjacent_intervals
          (hrhs_c.intervalIntegrable (μ := volume) 0 (s₀ : ℝ))
          (hrhs_c.intervalIntegrable (μ := volume) (s₀ : ℝ) t)
        have hcongr : ∫ s in (s₀ : ℝ)..t, (-((ν * eigenvalue k ^ β : ℝ) : ℂ) * z s j + g s j) =
            ∫ s in (s₀ : ℝ)..t, (f.val k j - ((ν * eigenvalue k ^ β : ℝ) : ℂ) * (u s.toNNReal).val k j -
              advection (u s.toNNReal) k j) := by
          refine intervalIntegral.integral_congr fun s _ => ?_
          change _ + (f.val k j - advBilinCoeff (u s.toNNReal) (u s.toNNReal) k j) = _
          rw [advBilinCoeff_diag]; dsimp [z]; ring
        have hz_s0 : z (s₀ : ℝ) j = (u s₀).val k j := by dsimp [z]; rw [Real.toNNReal_coe]
        rw [hcongr, hz_s0]; dsimp [z]
        linear_combination h2 - h1 - hadd
      have hftc := mode_weighted_norm_sq_ftc (lam := ν * eigenvalue k ^ β) (μ := ν / 2)
        (NNReal.coe_le_coe.mpr hs₀t₀) (fun j => (hz_c j).continuousOn) (fun j => (hg_c j).continuousOn) hode
      have h2mu : 2 * (ν / 2) = ν := by ring
      simp only [h2mu] at hftc
      dsimp only [z, g] at hftc
      rw [Real.toNNReal_coe, Real.toNNReal_coe] at hftc
      exact hftc
    have hV_ftc : ∀ M : ℕ,
        Real.exp (ν * (t₀ : ℝ)) * (∑ k ∈ lowModeFinset M, ‖(u t₀).val k‖ ^ 2) -
        Real.exp (ν * (s₀ : ℝ)) * (∑ k ∈ lowModeFinset M, ‖(u s₀).val k‖ ^ 2) =
        ∫ s in (s₀ : ℝ)..(t₀ : ℝ), I_M M s := by
      intro M
      rw [Finset.mul_sum, Finset.mul_sum, ← Finset.sum_sub_distrib]
      have hsum_eq := Finset.sum_congr rfl fun k (_ : k ∈ lowModeFinset M) => hmode_ftc k
      rw [hsum_eq, ← intervalIntegral.integral_finset_sum fun k _ => (hterm_cont k).intervalIntegrable _ _]
      refine intervalIntegral.integral_congr fun s _ => by dsimp [I_M]; rw [Finset.mul_sum]
    -- Uniform dominating bound on ∑' k, |term k s| on [s₀, t₀] using H^β ↪ ℓ¹ ∩ H^1!
    set C_l1 : ℝ := latConst β
    have hCl1_nn : 0 ≤ C_l1 := Real.sqrt_nonneg _
    have hterm_abs : ∀ s ∈ Set.Icc (s₀ : ℝ) (t₀ : ℝ),
        Summable (fun k : Mode => |term k s|) ∧
        (∑' k : Mode, |term k s|) ≤
          (ν + 1) * C_sob + ‖f‖ ^ 2 + (C_l1 * C_sob) ^ 2 ∧
        (∑' k : Mode, term k s) ≤ (1 / (2 * ν)) * ‖f‖ ^ 2 := by
      intro s hs
      have hs_nn : (s.toNNReal : ℝ) = s := Real.coe_toNNReal s (le_trans s₀.coe_nonneg hs.1)
      have hus := hCsob s.toNNReal (by rw [hs_nn]; exact hs.1) (by rw [hs_nn]; exact hs.2)
      set v : Velocity := u s.toNNReal
      have hv_l1 := summable_l1_of_hasSobolev hβ hus.1
      have hv_H1 : HasSobolev 1 v := hasSobolev_mono (le_of_lt hβ) hus.1
      have hadv_sum := advBilin_summable_of_l1_H1 hv_l1.1 hv_H1
      have hv_norm_sq : ‖v‖ ^ 2 ≤ C_sob :=
        le_trans (norm_sq_le_sobolevSq (by linarith) hus.1) hus.2
      have hadv_norm_sq : ∑' k : Mode, ‖advBilinCoeff v v k‖ ^ 2 ≤ (C_l1 * C_sob) ^ 2 := by
        have hl1_le : l1Norm v ≤ C_l1 * sobolevNorm β v := hv_l1.2
        have hH1_le : sobolevNorm 1 v ≤ sobolevNorm β v := by
          unfold sobolevNorm; exact Real.sqrt_le_sqrt (sobolevSq_mono (le_of_lt hβ) hus.1)
        have hprod : l1Norm v * sobolevNorm 1 v ≤ C_l1 * C_sob := by
          calc l1Norm v * sobolevNorm 1 v
              ≤ (C_l1 * sobolevNorm β v) * sobolevNorm β v :=
                mul_le_mul hl1_le hH1_le (sobolevNorm_nonneg _ _) (mul_nonneg hCl1_nn (sobolevNorm_nonneg _ _))
            _ = C_l1 * sobolevSq β v := by rw [mul_assoc, ← sq, sobolevNorm_sq]
            _ ≤ C_l1 * C_sob := mul_le_mul_of_nonneg_left hus.2 hCl1_nn
        calc ∑' k : Mode, ‖advBilinCoeff v v k‖ ^ 2
            ≤ (l1Norm v * sobolevNorm 1 v) ^ 2 := hadv_sum.2
          _ ≤ (C_l1 * C_sob) ^ 2 := pow_le_pow_left₀ (mul_nonneg (tsum_nonneg fun _ => norm_nonneg _) (sobolevNorm_nonneg _ _)) hprod 2
      have hpt_abs : ∀ k : Mode, |term k s| ≤
          (ν + 1) * (eigenvalue k ^ β * ‖v.val k‖ ^ 2) + ‖f.val k‖ ^ 2 + ‖advBilinCoeff v v k‖ ^ 2 := by
        intro k
        by_cases hk : k = 0
        · subst hk; dsimp [term]; rw [v.prop.1]; simp; positivity
        · have heig1 : 1 ≤ eigenvalue k ^ β := Real.one_le_rpow (eigenvalue_ge_one hk) (by linarith)
          dsimp [term]
          have h1 : |(ν / 2 - ν * eigenvalue k ^ β) * ‖v.val k‖ ^ 2| ≤
              ν * (eigenvalue k ^ β * ‖v.val k‖ ^ 2) := by
            rw [abs_mul, abs_of_nonneg (sq_nonneg ‖v.val k‖)]
            have habs : |ν / 2 - ν * eigenvalue k ^ β| ≤ ν * eigenvalue k ^ β := by
              rw [abs_le]; constructor <;> nlinarith
            nlinarith [sq_nonneg ‖v.val k‖]
          have h2 : |(inner ℂ (v.val k) (f.val k - advBilinCoeff v v k)).re| ≤
              ‖v.val k‖ ^ 2 + ‖f.val k‖ ^ 2 + ‖advBilinCoeff v v k‖ ^ 2 := by
            have hc : |(inner ℂ (v.val k) (f.val k - advBilinCoeff v v k)).re| ≤
                ‖v.val k‖ * (‖f.val k‖ + ‖advBilinCoeff v v k‖) :=
              le_trans (le_trans (Complex.abs_re_le_norm _) (norm_inner_le_norm _ _))
                (mul_le_mul_of_nonneg_left (norm_sub_le _ _) (norm_nonneg _))
            nlinarith [sq_nonneg (‖v.val k‖ - ‖f.val k‖), sq_nonneg (‖v.val k‖ - ‖advBilinCoeff v v k‖)]
          have htri := abs_add_le ((ν / 2 - ν * eigenvalue k ^ β) * ‖v.val k‖ ^ 2)
            ((inner ℂ (v.val k) (f.val k - advBilinCoeff v v k)).re)
          have hv1 : ‖v.val k‖ ^ 2 ≤ eigenvalue k ^ β * ‖v.val k‖ ^ 2 :=
            le_mul_of_one_le_left (sq_nonneg _) heig1
          linarith
      have hdom : Summable (fun k : Mode =>
          (ν + 1) * (eigenvalue k ^ β * ‖v.val k‖ ^ 2) + ‖f.val k‖ ^ 2 + ‖advBilinCoeff v v k‖ ^ 2) :=
        ((hus.1.mul_left _).add (vel_summable_norm_sq f)).add hadv_sum.1
      have hsum_abs : Summable (fun k : Mode => |term k s|) :=
        Summable.of_nonneg_of_le (fun _ => abs_nonneg _) hpt_abs hdom
      have hsum_abs_le : (∑' k : Mode, |term k s|) ≤ (ν + 1) * C_sob + ‖f‖ ^ 2 + (C_l1 * C_sob) ^ 2 := by
        calc ∑' k : Mode, |term k s|
            ≤ ∑' k : Mode, ((ν + 1) * (eigenvalue k ^ β * ‖v.val k‖ ^ 2) + ‖f.val k‖ ^ 2 + ‖advBilinCoeff v v k‖ ^ 2) :=
              hsum_abs.tsum_le_tsum hpt_abs hdom
          _ = (ν + 1) * sobolevSq β v + ‖f‖ ^ 2 + ∑' k : Mode, ‖advBilinCoeff v v k‖ ^ 2 := by
              rw [((hus.1.mul_left _).add (vel_summable_norm_sq f)).tsum_add hadv_sum.1,
                (hus.1.mul_left _).tsum_add (vel_summable_norm_sq f), tsum_mul_left, ← vel_norm_sq]; rfl
          _ ≤ (ν + 1) * C_sob + ‖f‖ ^ 2 + (C_l1 * C_sob) ^ 2 := by
              have := mul_le_mul_of_nonneg_left hus.2 (by positivity : 0 ≤ ν + 1)
              linarith
      -- Now evaluate ∑' k, term k s using skew-symmetry advBilin_self_inner_zero!
      have hterm_le : ∑' k : Mode, term k s ≤ (1 / (2 * ν)) * ‖f‖ ^ 2 := by
        let g1 : Mode → ℝ := fun k => (ν / 2 - ν * eigenvalue k ^ β) * ‖v.val k‖ ^ 2 + (inner ℂ (v.val k) (f.val k)).re
        let g2 : Mode → ℝ := fun k => (inner ℂ (v.val k) (advBilinCoeff v v k)).re
        have hg1_sum : Summable g1 := by
          refine Summable.of_norm_bounded ((hus.1.mul_left (ν + 1)).add (vel_summable_norm_sq f)) fun k => ?_
          rw [Real.norm_eq_abs]; dsimp [g1]
          by_cases hk : k = 0
          · subst hk; rw [v.prop.1]; simp
          · have heig1 : 1 ≤ eigenvalue k ^ β := Real.one_le_rpow (eigenvalue_ge_one hk) (by linarith)
            have h1 : |(ν / 2 - ν * eigenvalue k ^ β) * ‖v.val k‖ ^ 2| ≤ ν * (eigenvalue k ^ β * ‖v.val k‖ ^ 2) := by
              rw [abs_mul, abs_of_nonneg (sq_nonneg ‖v.val k‖)]
              have : |ν / 2 - ν * eigenvalue k ^ β| ≤ ν * eigenvalue k ^ β := by rw [abs_le]; constructor <;> nlinarith
              nlinarith [sq_nonneg ‖v.val k‖]
            have h2 : |(inner ℂ (v.val k) (f.val k)).re| ≤ ‖v.val k‖ ^ 2 + ‖f.val k‖ ^ 2 := by
              have := le_trans (Complex.abs_re_le_norm _) (norm_inner_le_norm (v.val k) (f.val k))
              nlinarith [sq_nonneg (‖v.val k‖ - ‖f.val k‖)]
            have hv1 : ‖v.val k‖ ^ 2 ≤ eigenvalue k ^ β * ‖v.val k‖ ^ 2 := le_mul_of_one_le_left (sq_nonneg _) heig1
            linarith [abs_add_le ((ν / 2 - ν * eigenvalue k ^ β) * ‖v.val k‖ ^ 2) ((inner ℂ (v.val k) (f.val k)).re)]
        have hg2_sum : Summable g2 := by
          refine Summable.of_norm_bounded ((vel_summable_norm_sq v).add hadv_sum.1) fun k => ?_
          rw [Real.norm_eq_abs]; dsimp [g2]
          have := le_trans (Complex.abs_re_le_norm _) (norm_inner_le_norm (v.val k) (advBilinCoeff v v k))
          nlinarith [sq_nonneg (‖v.val k‖ - ‖advBilinCoeff v v k‖)]
        have hdecomp : (fun k => term k s) = fun k => g1 k - g2 k := by
          ext k; dsimp [term, g1, g2]; rw [inner_sub_right, Complex.sub_re]; ring
        have hg2_zero : ∑' k : Mode, g2 k = 0 := by
          have hskew := advBilin_self_inner_zero hv_l1.1 hv_H1
          rw [real_inner_comm, vel_inner_eq_tsum] at hskew
          exact hskew
        rw [hdecomp, hg1_sum.tsum_sub hg2_sum, hg2_zero, sub_zero]
        have hg1_pt : ∀ k : Mode, g1 k ≤ (1 / (2 * ν)) * ‖f.val k‖ ^ 2 := by
          intro k
          by_cases hk : k = 0
          · subst hk; dsimp [g1]; rw [v.prop.1, f.prop.1]; simp
          · have heig1 : 1 ≤ eigenvalue k ^ β := Real.one_le_rpow (eigenvalue_ge_one hk) (by linarith)
            have hlam_ge : ν ≤ ν * eigenvalue k ^ β := le_mul_of_one_le_right (le_of_lt hν) heig1
            have hcs : (inner ℂ (v.val k) (f.val k)).re ≤ ‖v.val k‖ * ‖f.val k‖ :=
              le_trans (Complex.re_le_norm _) (norm_inner_le_norm _ _)
            have haux : ∀ a b lam : ℝ, ν ≤ lam → a * b ≤ (ν / 2) * a ^ 2 + (1 / (2 * ν)) * b ^ 2 →
                (ν / 2 - lam) * a ^ 2 + a * b ≤ (1 / (2 * ν)) * b ^ 2 := fun a b lam hlam hab => by
              have h1 : (ν / 2 - lam) * a ^ 2 + (ν / 2) * a ^ 2 = (ν - lam) * a ^ 2 := by ring
              have h2 : (ν - lam) * a ^ 2 ≤ 0 := mul_nonpos_of_nonpos_of_nonneg (by linarith) (sq_nonneg a)
              linarith
            have ham : ‖v.val k‖ * ‖f.val k‖ ≤ (ν / 2) * ‖v.val k‖ ^ 2 + (1 / (2 * ν)) * ‖f.val k‖ ^ 2 := by
              have hsq : 0 ≤ (ν * ‖v.val k‖ - ‖f.val k‖) ^ 2 := sq_nonneg _
              have hdiv := div_nonneg hsq (show (0 : ℝ) ≤ 2 * ν by positivity)
              have hexp : (ν * ‖v.val k‖ - ‖f.val k‖) ^ 2 / (2 * ν) =
                  (ν / 2) * ‖v.val k‖ ^ 2 - ‖v.val k‖ * ‖f.val k‖ + (1 / (2 * ν)) * ‖f.val k‖ ^ 2 := by
                have hνne : ν ≠ 0 := ne_of_gt hν
                have h1 : (ν * ‖v.val k‖ - ‖f.val k‖) ^ 2 =
                    ν ^ 2 * ‖v.val k‖ ^ 2 - 2 * ν * (‖v.val k‖ * ‖f.val k‖) + ‖f.val k‖ ^ 2 := by ring
                rw [h1, add_div, sub_div]
                have ha : ν ^ 2 * ‖v.val k‖ ^ 2 / (2 * ν) = (ν / 2) * ‖v.val k‖ ^ 2 := by
                  rw [show 2 * ν = ν * 2 by ring, sq, mul_assoc, mul_div_mul_left _ _ hνne]; ring
                have hb : 2 * ν * (‖v.val k‖ * ‖f.val k‖) / (2 * ν) = ‖v.val k‖ * ‖f.val k‖ :=
                  mul_div_cancel_left₀ _ (by positivity)
                have hc : ‖f.val k‖ ^ 2 / (2 * ν) = (1 / (2 * ν)) * ‖f.val k‖ ^ 2 := by ring
                rw [ha, hb, hc]
              linarith
            have hfin := haux ‖v.val k‖ ‖f.val k‖ (ν * eigenvalue k ^ β) hlam_ge ham
            dsimp only [g1]
            linarith
        calc ∑' k : Mode, g1 k
            ≤ ∑' k : Mode, (1 / (2 * ν)) * ‖f.val k‖ ^ 2 :=
              hg1_sum.tsum_le_tsum hg1_pt ((vel_summable_norm_sq f).mul_left _)
          _ = (1 / (2 * ν)) * ‖f‖ ^ 2 := by rw [tsum_mul_left, ← vel_norm_sq]
      exact ⟨hsum_abs, hsum_abs_le, hterm_le⟩
    -- DCT on Ioc s₀ t₀!
    set C_dom : ℝ := 2 * Real.exp (ν * (t₀ : ℝ)) * ((ν + 1) * C_sob + ‖f‖ ^ 2 + (C_l1 * C_sob) ^ 2)
    have hIM_cont : ∀ M : ℕ, Continuous (I_M M) := fun M => by
      have heq : I_M M = fun s => ∑ k ∈ lowModeFinset M, 2 * Real.exp (ν * s) * term k s := by
        ext s; dsimp [I_M]; rw [Finset.mul_sum]
      rw [heq]; exact continuous_finset_sum _ fun k _ => hterm_cont k
    have hDCT : Tendsto (fun M => ∫ s in (s₀ : ℝ)..(t₀ : ℝ), I_M M s) atTop
        (𝓝 (∫ s in (s₀ : ℝ)..(t₀ : ℝ), I_inf s)) := by
      simp_rw [intervalIntegral.integral_of_le (NNReal.coe_le_coe.mpr hs₀t₀)]
      refine MeasureTheory.tendsto_integral_of_dominated_convergence (fun _ => C_dom) ?_ ?_ ?_ ?_
      · intro M; exact (hIM_cont M).aestronglyMeasurable
      · exact integrableOn_const (by rw [Real.volume_Ioc]; exact ENNReal.ofReal_ne_top)
      · intro M
        filter_upwards [ae_restrict_mem measurableSet_Ioc] with s hs
        have ha := hterm_abs s ⟨le_of_lt hs.1, hs.2⟩
        rw [Real.norm_eq_abs]; dsimp only [I_M]
        rw [abs_mul, abs_mul, abs_of_nonneg (by norm_num : (0 : ℝ) ≤ 2),
          abs_of_nonneg (le_of_lt (Real.exp_pos _))]
        have hsum_le : |∑ k ∈ lowModeFinset M, term k s| ≤ (ν + 1) * C_sob + ‖f‖ ^ 2 + (C_l1 * C_sob) ^ 2 :=
          le_trans (Finset.abs_sum_le_sum_abs _ _)
            (le_trans (ha.1.sum_le_tsum _ (fun _ _ => abs_nonneg _)) ha.2.1)
        have hexp_le : Real.exp (ν * s) ≤ Real.exp (ν * (t₀ : ℝ)) :=
          Real.exp_le_exp.mpr (mul_le_mul_of_nonneg_left hs.2 (le_of_lt hν))
        calc 2 * Real.exp (ν * s) * |∑ k ∈ lowModeFinset M, term k s|
            ≤ 2 * Real.exp (ν * (t₀ : ℝ)) * ((ν + 1) * C_sob + ‖f‖ ^ 2 + (C_l1 * C_sob) ^ 2) :=
              mul_le_mul (mul_le_mul_of_nonneg_left hexp_le (by norm_num)) hsum_le (abs_nonneg _) (by positivity)
          _ = C_dom := rfl
      · filter_upwards [ae_restrict_mem measurableSet_Ioc] with s hs
        have ha := hterm_abs s ⟨le_of_lt hs.1, hs.2⟩
        dsimp only [I_M, I_inf]
        exact tendsto_const_nhds.mul (tendsto_sum_lowModeFinset ha.1.of_abs)
    -- Bound ∫ I_inf ≤ (exp(ν t₀) - exp(ν s₀)) * (‖f‖^2 / ν^2)
    have hIinf_int_le : ∫ s in (s₀ : ℝ)..(t₀ : ℝ), I_inf s ≤
        (Real.exp (ν * (t₀ : ℝ)) - Real.exp (ν * (s₀ : ℝ))) * (‖f‖ ^ 2 / ν ^ 2) := by
      have hIinf_int : IntegrableOn I_inf (Set.Ioc (s₀ : ℝ) (t₀ : ℝ)) volume := by
        have hmeas : AEStronglyMeasurable I_inf (volume.restrict (Set.Ioc (s₀ : ℝ) (t₀ : ℝ))) :=
          aestronglyMeasurable_of_tendsto_ae atTop (fun M => (hIM_cont M).aestronglyMeasurable)
            (by filter_upwards [ae_restrict_mem measurableSet_Ioc] with s hs
                exact tendsto_const_nhds.mul (tendsto_sum_lowModeFinset (hterm_abs s ⟨le_of_lt hs.1, hs.2⟩).1.of_abs))
        refine Integrable.mono' (integrableOn_const (by rw [Real.volume_Ioc]; exact ENNReal.ofReal_ne_top) :
          Integrable (fun _ => C_dom) _) hmeas ?_
        filter_upwards [ae_restrict_mem measurableSet_Ioc] with s hs
        have ha := hterm_abs s ⟨le_of_lt hs.1, hs.2⟩
        rw [Real.norm_eq_abs]; dsimp only [I_inf]
        rw [abs_mul, abs_mul, abs_of_nonneg (by norm_num : (0 : ℝ) ≤ 2),
          abs_of_nonneg (le_of_lt (Real.exp_pos _))]
        have htsum_abs : |∑' k : Mode, term k s| ≤ (ν + 1) * C_sob + ‖f‖ ^ 2 + (C_l1 * C_sob) ^ 2 := by
          have h1 : ‖∑' k : Mode, term k s‖ ≤ ∑' k : Mode, ‖term k s‖ := norm_tsum_le_tsum_norm ha.1
          simpa only [Real.norm_eq_abs] using le_trans h1 ha.2.1
        have hexp_le : Real.exp (ν * s) ≤ Real.exp (ν * (t₀ : ℝ)) :=
          Real.exp_le_exp.mpr (mul_le_mul_of_nonneg_left hs.2 (le_of_lt hν))
        exact mul_le_mul (mul_le_mul_of_nonneg_left hexp_le (by norm_num)) htsum_abs (abs_nonneg _) (by positivity)
      have hrhs_cont : Continuous (fun s => Real.exp (ν * s) * (‖f‖ ^ 2 / ν)) :=
        (Real.continuous_exp.comp (continuous_const.mul continuous_id)).mul continuous_const
      have hle_int : ∫ s in (s₀ : ℝ)..(t₀ : ℝ), I_inf s ≤
          ∫ s in (s₀ : ℝ)..(t₀ : ℝ), Real.exp (ν * s) * (‖f‖ ^ 2 / ν) := by
        rw [intervalIntegral.integral_of_le (NNReal.coe_le_coe.mpr hs₀t₀),
          intervalIntegral.integral_of_le (NNReal.coe_le_coe.mpr hs₀t₀)]
        refine setIntegral_mono_on hIinf_int
          ((hrhs_cont.continuousOn.integrableOn_Icc).mono_set Set.Ioc_subset_Icc_self) measurableSet_Ioc fun s hs => ?_
        have h1 := (hterm_abs s ⟨le_of_lt hs.1, hs.2⟩).2.2
        dsimp only [I_inf]
        calc 2 * Real.exp (ν * s) * ∑' k : Mode, term k s
            ≤ 2 * Real.exp (ν * s) * ((1 / (2 * ν)) * ‖f‖ ^ 2) :=
              mul_le_mul_of_nonneg_left h1 (by positivity)
          _ = Real.exp (ν * s) * (‖f‖ ^ 2 / ν) := by ring
      have hint_exp : ∫ s in (s₀ : ℝ)..(t₀ : ℝ), Real.exp (ν * s) * (‖f‖ ^ 2 / ν) =
          (Real.exp (ν * (t₀ : ℝ)) - Real.exp (ν * (s₀ : ℝ))) * (‖f‖ ^ 2 / ν ^ 2) := by
        rw [intervalIntegral.integral_mul_const]
        have hd : ∀ s ∈ Set.uIcc (s₀ : ℝ) (t₀ : ℝ),
            HasDerivAt (fun x => Real.exp (ν * x) / ν) (Real.exp (ν * s)) s := fun s _ => by
          have h1 : HasDerivAt (fun x => ν * x) ν s := by simpa using (hasDerivAt_id s).const_mul ν
          exact ((h1.exp).div_const ν).congr_deriv (mul_div_cancel_right₀ _ (ne_of_gt hν))
        have he_cont : Continuous (fun s => Real.exp (ν * s)) :=
          Real.continuous_exp.comp (continuous_const.mul continuous_id)
        rw [intervalIntegral.integral_eq_sub_of_hasDerivAt hd (he_cont.intervalIntegrable _ _)]
        ring
      linarith
    -- Pass M → ∞ on LHS
    have hLHS_tend : Tendsto (fun M =>
        Real.exp (ν * (t₀ : ℝ)) * (∑ k ∈ lowModeFinset M, ‖(u t₀).val k‖ ^ 2) -
        Real.exp (ν * (s₀ : ℝ)) * (∑ k ∈ lowModeFinset M, ‖(u s₀).val k‖ ^ 2)) atTop
        (𝓝 (Real.exp (ν * (t₀ : ℝ)) * ‖u t₀‖ ^ 2 - Real.exp (ν * (s₀ : ℝ)) * ‖u s₀‖ ^ 2)) := by
      rw [vel_norm_sq (u t₀), vel_norm_sq (u s₀)]
      exact (tendsto_const_nhds.mul (tendsto_sum_lowModeFinset (vel_summable_norm_sq (u t₀)))).sub
        (tendsto_const_nhds.mul (tendsto_sum_lowModeFinset (vel_summable_norm_sq (u s₀))))
    have hV_eq : (fun M => Real.exp (ν * (t₀ : ℝ)) * (∑ k ∈ lowModeFinset M, ‖(u t₀).val k‖ ^ 2) -
        Real.exp (ν * (s₀ : ℝ)) * (∑ k ∈ lowModeFinset M, ‖(u s₀).val k‖ ^ 2)) =
        fun M => ∫ s in (s₀ : ℝ)..(t₀ : ℝ), I_M M s := funext hV_ftc
    rw [hV_eq] at hLHS_tend
    have huniq := tendsto_nhds_unique hLHS_tend hDCT
    linarith
  -- Pass s₀ → 0⁺ and divide by exp(ν t₀)!
  rcases eq_or_lt_of_le t₀.coe_nonneg with ht0 | ht0_pos
  · have : t₀ = 0 := NNReal.coe_eq_zero.mp ht0.symm
    subst this; rw [hu0]
    simp only [NNReal.coe_zero, mul_zero, Real.exp_zero, one_mul, sub_self, zero_mul, add_zero, le_rfl]
  · have hlim0 : Real.exp (ν * (t₀ : ℝ)) * ‖u t₀‖ ^ 2 - ‖u₀‖ ^ 2 ≤
        (Real.exp (ν * (t₀ : ℝ)) - 1) * (‖f‖ ^ 2 / ν ^ 2) := by
      let seq : ℕ → ℝ≥0 := fun n => ⟨(t₀ : ℝ) / ((n : ℝ) + 1), by positivity⟩
      have hseq_tend : Tendsto seq atTop (𝓝 0) := by
        rw [← NNReal.tendsto_coe]
        change Tendsto (fun n : ℕ => (t₀ : ℝ) / ((n : ℝ) + 1)) atTop (𝓝 0)
        simpa using tendsto_const_nhds.div_atTop
          (tendsto_natCast_atTop_atTop.atTop_add tendsto_const_nhds)
      have hcont_exp : Continuous (fun s : ℝ≥0 => Real.exp (ν * (s : ℝ))) :=
        Real.continuous_exp.comp ((continuous_const : Continuous fun _ : ℝ≥0 => ν).mul NNReal.continuous_coe)
      have hcont_norm : Continuous (fun s : ℝ≥0 => ‖u s‖ ^ 2 - ‖f‖ ^ 2 / ν ^ 2) :=
        ((continuous_norm.comp hu_cont).pow 2).sub continuous_const
      have hcont_fn : Continuous (fun s : ℝ≥0 =>
          Real.exp (ν * (s : ℝ)) * (‖u s‖ ^ 2 - ‖f‖ ^ 2 / ν ^ 2)) :=
        hcont_exp.mul hcont_norm
      have hrhs_tend : Tendsto (fun n : ℕ =>
            Real.exp (ν * (seq n : ℝ)) * (‖u (seq n)‖ ^ 2 - ‖f‖ ^ 2 / ν ^ 2))
          atTop (𝓝 (‖u₀‖ ^ 2 - ‖f‖ ^ 2 / ν ^ 2)) := by
        have h := (hcont_fn.tendsto 0).comp hseq_tend
        rw [hu0, NNReal.coe_zero, mul_zero, Real.exp_zero, one_mul] at h
        exact h
      have hle_const : Real.exp (ν * (t₀ : ℝ)) * (‖u t₀‖ ^ 2 - ‖f‖ ^ 2 / ν ^ 2) ≤
          ‖u₀‖ ^ 2 - ‖f‖ ^ 2 / ν ^ 2 := by
        refine ge_of_tendsto hrhs_tend (Eventually.of_forall fun n => ?_)
        have hpos : 0 < (seq n : ℝ) := by change 0 < (t₀ : ℝ) / ((n : ℝ) + 1); positivity
        have hle : seq n ≤ t₀ := by
          change (t₀ : ℝ) / ((n : ℝ) + 1) ≤ (t₀ : ℝ)
          exact div_le_self (le_of_lt ht0_pos) (by linarith [Nat.cast_nonneg (α := ℝ) n])
        have hd := hdecay (seq n) hpos hle
        linarith
      linarith
    have hmul := mul_le_mul_of_nonneg_left hlim0 (le_of_lt (Real.exp_pos (-ν * (t₀ : ℝ))))
    have hcan : Real.exp (-ν * (t₀ : ℝ)) * Real.exp (ν * (t₀ : ℝ)) = 1 := by
      rw [← Real.exp_add]
      have h0 : -ν * (t₀ : ℝ) + ν * (t₀ : ℝ) = 0 := by ring
      rw [h0, Real.exp_zero]
    have hL : Real.exp (-ν * (t₀ : ℝ)) * (Real.exp (ν * (t₀ : ℝ)) * ‖u t₀‖ ^ 2 - ‖u₀‖ ^ 2) =
        ‖u t₀‖ ^ 2 - Real.exp (-ν * (t₀ : ℝ)) * ‖u₀‖ ^ 2 := by
      calc Real.exp (-ν * (t₀ : ℝ)) * (Real.exp (ν * (t₀ : ℝ)) * ‖u t₀‖ ^ 2 - ‖u₀‖ ^ 2)
          = (Real.exp (-ν * (t₀ : ℝ)) * Real.exp (ν * (t₀ : ℝ))) * ‖u t₀‖ ^ 2 -
              Real.exp (-ν * (t₀ : ℝ)) * ‖u₀‖ ^ 2 := by ring
        _ = ‖u t₀‖ ^ 2 - Real.exp (-ν * (t₀ : ℝ)) * ‖u₀‖ ^ 2 := by rw [hcan, one_mul]
    have hR : Real.exp (-ν * (t₀ : ℝ)) * ((Real.exp (ν * (t₀ : ℝ)) - 1) * (‖f‖ ^ 2 / ν ^ 2)) =
        (1 - Real.exp (-ν * (t₀ : ℝ))) * (‖f‖ ^ 2 / ν ^ 2) := by
      calc Real.exp (-ν * (t₀ : ℝ)) * ((Real.exp (ν * (t₀ : ℝ)) - 1) * (‖f‖ ^ 2 / ν ^ 2))
          = (Real.exp (-ν * (t₀ : ℝ)) * Real.exp (ν * (t₀ : ℝ)) - Real.exp (-ν * (t₀ : ℝ))) *
              (‖f‖ ^ 2 / ν ^ 2) := by ring
        _ = (1 - Real.exp (-ν * (t₀ : ℝ))) * (‖f‖ ^ 2 / ν ^ 2) := by rw [hcan]
    rw [hL, hR] at hmul
    linarith

end PC002430
end Mod_PreparedWP

/-! ===========================================================================
    Module: SevenBlockPrep
    =========================================================================== -/
section Mod_SevenBlockPrep
open scoped NNReal BigOperators
open MeasureTheory Filter Topology

namespace PC002430


/-! ### Section 1: Spectral Gap & Dissipation Weights at `β = 17/12` -/

/-- Spectral cut midpoint `μ = ν * (N + 1/2)^(17/12)`. -/
def specMu (ν : ℝ) (N : ℕ) : ℝ :=
  ν * ((N : ℝ) + 1 / 2) ^ (17 / 12 : ℝ)

lemma specMu_pos {ν : ℝ} (hν : 0 < ν) (N : ℕ) : 0 < specMu ν N := by
  unfold specMu
  have h1 : (0 : ℝ) < (N : ℝ) + 1 / 2 := by positivity
  exact mul_pos hν (Real.rpow_pos_of_pos h1 _)

/-- Spectral weight `ω_m = |ν * |m|^(17/6) - μ|`. -/
def specWeight (ν : ℝ) (N : ℕ) (m : Mode) : ℝ :=
  |ν * eigenvalue m ^ (17 / 12 : ℝ) - specMu ν N|

lemma specWeight_nonneg (ν : ℝ) (N : ℕ) (m : Mode) : 0 ≤ specWeight ν N m :=
  abs_nonneg _

lemma specWeight_neg (ν : ℝ) (N : ℕ) (m : Mode) : specWeight ν N (-m) = specWeight ν N m := by
  unfold specWeight; rw [eigenvalue_neg]

/-- MVT lower bound on `x^(17/12) - y^(17/12)` for `0 < y ≤ x`. -/
lemma rpow_17_12_sub_ge {x y : ℝ} (hy : 0 < y) (hyx : y ≤ x) :
    (17 / 12 : ℝ) * y ^ (5 / 12 : ℝ) * (x - y) ≤ x ^ (17 / 12 : ℝ) - y ^ (17 / 12 : ℝ) := by
  rcases eq_or_lt_of_le hyx with rfl | hlt
  · simp
  · have hcont : ContinuousOn (fun t : ℝ => t ^ (17 / 12 : ℝ)) (Set.Icc y x) :=
      fun t ht => (Real.continuousAt_rpow_const t (17 / 12) (Or.inl (ne_of_gt (lt_of_lt_of_le hy ht.1)))).continuousWithinAt
    have hdiff : ∀ t ∈ Set.Ioo y x,
        HasDerivAt (fun s : ℝ => s ^ (17 / 12 : ℝ)) ((17 / 12 : ℝ) * t ^ (5 / 12 : ℝ)) t := by
      intro t ht
      have ht_pos : 0 < t := lt_trans hy ht.1
      have hd := Real.hasDerivAt_rpow_const (p := (17 / 12 : ℝ)) (Or.inl (ne_of_gt ht_pos))
      rwa [show (17 / 12 : ℝ) - 1 = 5 / 12 by norm_num] at hd
    rcases exists_hasDerivAt_eq_slope (fun t : ℝ => t ^ (17 / 12 : ℝ))
        (fun t : ℝ => (17 / 12 : ℝ) * t ^ (5 / 12 : ℝ)) hlt hcont hdiff with ⟨c, hc, hslope⟩
    have hsub_pos : 0 < x - y := sub_pos.mpr hlt
    have hEq : x ^ (17 / 12 : ℝ) - y ^ (17 / 12 : ℝ) = (17 / 12 : ℝ) * c ^ (5 / 12 : ℝ) * (x - y) := by
      rw [eq_div_iff (ne_of_gt hsub_pos)] at hslope; linarith
    rw [hEq]
    have hc_ge : y ^ (5 / 12 : ℝ) ≤ c ^ (5 / 12 : ℝ) :=
      Real.rpow_le_rpow (le_of_lt hy) (le_of_lt hc.1) (by norm_num)
    exact mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left hc_ge (by norm_num)) (le_of_lt hsub_pos)

/-- Integer gap: if `(N : ℝ) < eigenvalue m`, then `(N : ℝ) + 1 ≤ eigenvalue m`. -/
lemma eigenvalue_ge_add_one_of_gt {N : ℕ} {m : Mode} (h : (N : ℝ) < eigenvalue m) :
    (N : ℝ) + 1 ≤ eigenvalue m := by
  have hz : (N : ℤ) < m.1 ^ 2 + m.2 ^ 2 := by
    have : ((N : ℤ) : ℝ) < ((m.1 ^ 2 + m.2 ^ 2 : ℤ) : ℝ) := by
      unfold eigenvalue at h; push_cast; exact h
    exact_mod_cast this
  have hge : (N : ℤ) + 1 ≤ m.1 ^ 2 + m.2 ^ 2 := by omega
  have hr : (((N : ℤ) + 1 : ℤ) : ℝ) ≤ ((m.1 ^ 2 + m.2 ^ 2 : ℤ) : ℝ) := by exact_mod_cast hge
  unfold eigenvalue; push_cast at hr; linarith

lemma specWeight_eq_of_gt {ν : ℝ} (hν : 0 < ν) {N : ℕ} {m : Mode} (hm : (N : ℝ) < eigenvalue m) :
    specWeight ν N m = ν * eigenvalue m ^ (17 / 12 : ℝ) - specMu ν N := by
  unfold specWeight specMu
  have h1 : (N : ℝ) + 1 / 2 < eigenvalue m := by linarith [eigenvalue_ge_add_one_of_gt hm]
  have h2 : ((N : ℝ) + 1 / 2) ^ (17 / 12 : ℝ) < eigenvalue m ^ (17 / 12 : ℝ) :=
    Real.rpow_lt_rpow (by positivity) h1 (by norm_num)
  exact abs_of_nonneg (by nlinarith)

lemma specWeight_eq_of_le {ν : ℝ} (hν : 0 < ν) {N : ℕ} {m : Mode} (hm : eigenvalue m ≤ (N : ℝ)) :
    specWeight ν N m = specMu ν N - ν * eigenvalue m ^ (17 / 12 : ℝ) := by
  unfold specWeight specMu
  have h1 : eigenvalue m < (N : ℝ) + 1 / 2 := by linarith
  have h2 : eigenvalue m ^ (17 / 12 : ℝ) < ((N : ℝ) + 1 / 2) ^ (17 / 12 : ℝ) :=
    Real.rpow_lt_rpow (eigenvalue_nonneg m) h1 (by norm_num)
  rw [abs_sub_comm]
  exact abs_of_nonneg (by nlinarith)

/-- High modes `|m|^2 > N`: `ω_m ≥ ν * N^(5/12) * (|m|^2 - (N + 1/2))`. -/
lemma specWeight_ge_lin_of_gt {ν : ℝ} (hν : 0 < ν) {N : ℕ} {m : Mode}
    (hm : (N : ℝ) < eigenvalue m) :
    ν * (N : ℝ) ^ (5 / 12 : ℝ) * (eigenvalue m - ((N : ℝ) + 1 / 2)) ≤ specWeight ν N m := by
  rw [specWeight_eq_of_gt hν hm]
  unfold specMu
  have h1 : (N : ℝ) + 1 / 2 ≤ eigenvalue m := by linarith [eigenvalue_ge_add_one_of_gt hm]
  have hmvt := rpow_17_12_sub_ge (by positivity : (0 : ℝ) < (N : ℝ) + 1 / 2) h1
  have hbase : (N : ℝ) ^ (5 / 12 : ℝ) ≤ ((N : ℝ) + 1 / 2) ^ (5 / 12 : ℝ) :=
    Real.rpow_le_rpow (Nat.cast_nonneg N) (by linarith) (by norm_num)
  have h17 : (N : ℝ) ^ (5 / 12 : ℝ) ≤ (17 / 12 : ℝ) * ((N : ℝ) + 1 / 2) ^ (5 / 12 : ℝ) := by
    have : 0 ≤ ((N : ℝ) + 1 / 2) ^ (5 / 12 : ℝ) := by positivity
    linarith
  have hstep : (N : ℝ) ^ (5 / 12 : ℝ) * (eigenvalue m - ((N : ℝ) + 1 / 2)) ≤
      eigenvalue m ^ (17 / 12 : ℝ) - ((N : ℝ) + 1 / 2) ^ (17 / 12 : ℝ) :=
    le_trans (mul_le_mul_of_nonneg_right h17 (by linarith)) hmvt
  have hmul := mul_le_mul_of_nonneg_left hstep (le_of_lt hν)
  linarith

/-- High modes `|m|^2 > N`: `ω_m ≥ (ν / 2) * N^(5/12)`. -/
lemma specWeight_ge_of_gt {ν : ℝ} (hν : 0 < ν) {N : ℕ} {m : Mode}
    (hm : (N : ℝ) < eigenvalue m) :
    (ν / 2) * (N : ℝ) ^ (5 / 12 : ℝ) ≤ specWeight ν N m := by
  have h1 : (1 / 2 : ℝ) ≤ eigenvalue m - ((N : ℝ) + 1 / 2) := by
    linarith [eigenvalue_ge_add_one_of_gt hm]
  have h2 := specWeight_ge_lin_of_gt hν hm
  have hnn : 0 ≤ ν * (N : ℝ) ^ (5 / 12 : ℝ) := by positivity
  nlinarith

/-- Far-high modes `|m|^2 > N + ρ` (`ρ ≥ 1`): `ω_m ≥ (ν / 2) * N^(5/12) * ρ`. -/
lemma specWeight_ge_far_hi {ν : ℝ} (hν : 0 < ν) {N : ℕ} {ρ : ℝ} (hρ : 1 ≤ ρ) {m : Mode}
    (hm : (N : ℝ) + ρ < eigenvalue m) :
    (ν / 2) * (N : ℝ) ^ (5 / 12 : ℝ) * ρ ≤ specWeight ν N m := by
  have hgt : (N : ℝ) < eigenvalue m := by linarith
  have h2 := specWeight_ge_lin_of_gt hν hgt
  have hgap : ρ / 2 ≤ eigenvalue m - ((N : ℝ) + 1 / 2) := by linarith
  have hnn : 0 ≤ ν * (N : ℝ) ^ (5 / 12 : ℝ) := by positivity
  nlinarith

/-- Very-high modes `|m|^2 > 2*N` (`N ≥ 10`): `ω_m ≥ (ν / 4) * |m|^(17/6)`. -/
lemma specWeight_ge_hi {ν : ℝ} (hν : 0 < ν) {N : ℕ} (hN : 10 ≤ N) {m : Mode}
    (hm : (2 * N : ℕ) < eigenvalue m) :
    (ν / 4) * eigenvalue m ^ (17 / 12 : ℝ) ≤ specWeight ν N m := by
  have hN_r : (10 : ℝ) ≤ (N : ℝ) := by exact_mod_cast hN
  have h2N : 2 * (N : ℝ) < eigenvalue m := by push_cast at hm; linarith
  have hgt : (N : ℝ) < eigenvalue m := by linarith
  rw [specWeight_eq_of_gt hν hgt]
  unfold specMu
  have hratio : (N : ℝ) + 1 / 2 ≤ (3 / 5 : ℝ) * eigenvalue m := by linarith
  have hpow1 : ((N : ℝ) + 1 / 2) ^ (17 / 12 : ℝ) ≤ ((3 / 5 : ℝ) * eigenvalue m) ^ (17 / 12 : ℝ) :=
    Real.rpow_le_rpow (by positivity) hratio (by norm_num)
  have h35 : (3 / 5 : ℝ) ^ (17 / 12 : ℝ) ≤ (3 / 5 : ℝ) := by
    calc (3 / 5 : ℝ) ^ (17 / 12 : ℝ) ≤ (3 / 5 : ℝ) ^ (1 : ℝ) :=
          Real.rpow_le_rpow_of_exponent_ge (by norm_num) (by norm_num) (by norm_num)
      _ = 3 / 5 := Real.rpow_one _
  have hpow2 : ((3 / 5 : ℝ) * eigenvalue m) ^ (17 / 12 : ℝ) ≤ (3 / 5 : ℝ) * eigenvalue m ^ (17 / 12 : ℝ) := by
    rw [Real.mul_rpow (by norm_num) (eigenvalue_nonneg m)]
    exact mul_le_mul_of_nonneg_right h35 (Real.rpow_nonneg (eigenvalue_nonneg m) _)
  have hpow : ((N : ℝ) + 1 / 2) ^ (17 / 12 : ℝ) ≤ (3 / 5 : ℝ) * eigenvalue m ^ (17 / 12 : ℝ) :=
    le_trans hpow1 hpow2
  have heig_nn : 0 ≤ eigenvalue m ^ (17 / 12 : ℝ) := Real.rpow_nonneg (eigenvalue_nonneg m) _
  nlinarith

/-- Very-low modes `|m|^2 ≤ N / 2`: `ω_m ≥ (ν / 2) * N^(17/12)`. -/
lemma specWeight_ge_half_lo {ν : ℝ} (hν : 0 < ν) {N : ℕ} {m : Mode}
    (hm : eigenvalue m ≤ (N : ℝ) / 2) :
    (ν / 2) * (N : ℝ) ^ (17 / 12 : ℝ) ≤ specWeight ν N m := by
  have hle : eigenvalue m ≤ (N : ℝ) := by linarith [Nat.cast_nonneg (α := ℝ) N]
  rw [specWeight_eq_of_le hν hle]
  unfold specMu
  have hhalf : (1 / 2 : ℝ) ^ (17 / 12 : ℝ) ≤ 1 / 2 := by
    calc (1 / 2 : ℝ) ^ (17 / 12 : ℝ) ≤ (1 / 2 : ℝ) ^ (1 : ℝ) :=
          Real.rpow_le_rpow_of_exponent_ge (by norm_num) (by norm_num) (by norm_num)
      _ = 1 / 2 := Real.rpow_one _
  have h1 : eigenvalue m ^ (17 / 12 : ℝ) ≤ (1 / 2 : ℝ) * (N : ℝ) ^ (17 / 12 : ℝ) := by
    calc eigenvalue m ^ (17 / 12 : ℝ)
        ≤ ((1 / 2 : ℝ) * (N : ℝ)) ^ (17 / 12 : ℝ) :=
          Real.rpow_le_rpow (eigenvalue_nonneg m) (by linarith) (by norm_num)
      _ = (1 / 2 : ℝ) ^ (17 / 12 : ℝ) * (N : ℝ) ^ (17 / 12 : ℝ) :=
          Real.mul_rpow (by norm_num) (Nat.cast_nonneg N)
      _ ≤ (1 / 2 : ℝ) * (N : ℝ) ^ (17 / 12 : ℝ) :=
          mul_le_mul_of_nonneg_right hhalf (Real.rpow_nonneg (Nat.cast_nonneg N) _)
  have h2 : (N : ℝ) ^ (17 / 12 : ℝ) ≤ ((N : ℝ) + 1 / 2) ^ (17 / 12 : ℝ) :=
    Real.rpow_le_rpow (Nat.cast_nonneg N) (by linarith) (by norm_num)
  nlinarith

/-- Low modes `|m|^2 ≤ N` (`N ≥ 1`): `ω_m ≥ (ν / 4) * N^(5/12) * (N + 1/2 - |m|^2)`. -/
lemma specWeight_ge_lin_of_le {ν : ℝ} (hν : 0 < ν) {N : ℕ} (hN : 1 ≤ N) {m : Mode}
    (hm : eigenvalue m ≤ (N : ℝ)) :
    (ν / 4) * (N : ℝ) ^ (5 / 12 : ℝ) * ((N : ℝ) + 1 / 2 - eigenvalue m) ≤ specWeight ν N m := by
  have hN_pos : (0 : ℝ) < (N : ℝ) := Nat.cast_pos.mpr (by omega)
  have hN_ge1 : (1 : ℝ) ≤ (N : ℝ) := by exact_mod_cast hN
  by_cases hhalf : eigenvalue m ≤ (N : ℝ) / 2
  · have h1 := specWeight_ge_half_lo hν hhalf
    have hNpow : (N : ℝ) ^ (5 / 12 : ℝ) * (N : ℝ) = (N : ℝ) ^ (17 / 12 : ℝ) := by
      calc (N : ℝ) ^ (5 / 12 : ℝ) * (N : ℝ)
          = (N : ℝ) ^ (5 / 12 : ℝ) * (N : ℝ) ^ (1 : ℝ) := by rw [Real.rpow_one]
        _ = (N : ℝ) ^ ((5 / 12 : ℝ) + 1) := (Real.rpow_add hN_pos _ _).symm
        _ = (N : ℝ) ^ (17 / 12 : ℝ) := by norm_num
    have hgap : (N : ℝ) + 1 / 2 - eigenvalue m ≤ 2 * (N : ℝ) := by linarith [eigenvalue_nonneg m]
    have h2 : (ν / 4) * (N : ℝ) ^ (5 / 12 : ℝ) * ((N : ℝ) + 1 / 2 - eigenvalue m) ≤
        (ν / 2) * (N : ℝ) ^ (17 / 12 : ℝ) := by
      calc (ν / 4) * (N : ℝ) ^ (5 / 12 : ℝ) * ((N : ℝ) + 1 / 2 - eigenvalue m)
          ≤ (ν / 4) * (N : ℝ) ^ (5 / 12 : ℝ) * (2 * (N : ℝ)) :=
            mul_le_mul_of_nonneg_left hgap (by positivity)
        _ = (ν / 2) * ((N : ℝ) ^ (5 / 12 : ℝ) * (N : ℝ)) := by ring
        _ = (ν / 2) * (N : ℝ) ^ (17 / 12 : ℝ) := by rw [hNpow]
    exact le_trans h2 h1
  · push Not at hhalf
    rw [specWeight_eq_of_le hν hm]
    unfold specMu
    have hm_pos : 0 < eigenvalue m := lt_trans (by positivity) hhalf
    have hmvt := rpow_17_12_sub_ge hm_pos (by linarith : eigenvalue m ≤ (N : ℝ) + 1 / 2)
    have hhalf_pow : (1 / 2 : ℝ) ≤ (1 / 2 : ℝ) ^ (5 / 12 : ℝ) := by
      calc (1 / 2 : ℝ) = (1 / 2 : ℝ) ^ (1 : ℝ) := (Real.rpow_one _).symm
        _ ≤ (1 / 2 : ℝ) ^ (5 / 12 : ℝ) :=
          Real.rpow_le_rpow_of_exponent_ge (by norm_num) (by norm_num) (by norm_num)
    have hbase : (1 / 2 : ℝ) * (N : ℝ) ^ (5 / 12 : ℝ) ≤ eigenvalue m ^ (5 / 12 : ℝ) := by
      calc (1 / 2 : ℝ) * (N : ℝ) ^ (5 / 12 : ℝ)
          ≤ (1 / 2 : ℝ) ^ (5 / 12 : ℝ) * (N : ℝ) ^ (5 / 12 : ℝ) :=
            mul_le_mul_of_nonneg_right hhalf_pow (by positivity)
        _ = ((1 / 2 : ℝ) * (N : ℝ)) ^ (5 / 12 : ℝ) := (Real.mul_rpow (by norm_num) (le_of_lt hN_pos)).symm
        _ ≤ eigenvalue m ^ (5 / 12 : ℝ) := Real.rpow_le_rpow (by positivity) (by linarith) (by norm_num)
    have hgap_nn : 0 ≤ (N : ℝ) + 1 / 2 - eigenvalue m := by linarith
    have hstep : (1 / 4 : ℝ) * (N : ℝ) ^ (5 / 12 : ℝ) * ((N : ℝ) + 1 / 2 - eigenvalue m) ≤
        ((N : ℝ) + 1 / 2) ^ (17 / 12 : ℝ) - eigenvalue m ^ (17 / 12 : ℝ) := by
      have hcoef : (1 / 4 : ℝ) * (N : ℝ) ^ (5 / 12 : ℝ) ≤ (17 / 12 : ℝ) * eigenvalue m ^ (5 / 12 : ℝ) := by
        nlinarith [Real.rpow_nonneg (le_of_lt hN_pos) (5 / 12 : ℝ)]
      exact le_trans (mul_le_mul_of_nonneg_right hcoef hgap_nn) hmvt
    have hmul := mul_le_mul_of_nonneg_left hstep (le_of_lt hν)
    linarith

/-- Low modes `|m|^2 ≤ N` (`N ≥ 1`): `ω_m ≥ (ν / 8) * N^(5/12)`. -/
lemma specWeight_ge_of_le {ν : ℝ} (hν : 0 < ν) {N : ℕ} (hN : 1 ≤ N) {m : Mode}
    (hm : eigenvalue m ≤ (N : ℝ)) :
    (ν / 8) * (N : ℝ) ^ (5 / 12 : ℝ) ≤ specWeight ν N m := by
  have h1 := specWeight_ge_lin_of_le hν hN hm
  have hgap : (1 / 2 : ℝ) ≤ (N : ℝ) + 1 / 2 - eigenvalue m := by linarith
  have hnn : 0 ≤ (ν / 4) * (N : ℝ) ^ (5 / 12 : ℝ) := by positivity
  nlinarith

/-- Universal lower bound for ALL modes `m` (`N ≥ 1`): `ω_m ≥ (ν / 8) * N^(5/12)`. -/
lemma specWeight_ge_all {ν : ℝ} (hν : 0 < ν) {N : ℕ} (hN : 1 ≤ N) (m : Mode) :
    (ν / 8) * (N : ℝ) ^ (5 / 12 : ℝ) ≤ specWeight ν N m := by
  by_cases hm : eigenvalue m ≤ (N : ℝ)
  · exact specWeight_ge_of_le hν hN hm
  · push Not at hm
    have h1 := specWeight_ge_of_gt hν hm
    have hnn : 0 ≤ ν * (N : ℝ) ^ (5 / 12 : ℝ) := by positivity
    linarith

/-- Far-low modes `|m|^2 < N - ρ` (`N ≥ 1`, `ρ ≥ 0`): `ω_m ≥ (ν / 4) * N^(5/12) * ρ`. -/
lemma specWeight_ge_far_lo {ν : ℝ} (hν : 0 < ν) {N : ℕ} (hN : 1 ≤ N) {ρ : ℝ} (hρ : 0 ≤ ρ)
    {m : Mode} (hm : eigenvalue m < (N : ℝ) - ρ) :
    (ν / 4) * (N : ℝ) ^ (5 / 12 : ℝ) * ρ ≤ specWeight ν N m := by
  have hle : eigenvalue m ≤ (N : ℝ) := by linarith
  have h1 := specWeight_ge_lin_of_le hν hN hle
  have hgap : ρ ≤ (N : ℝ) + 1 / 2 - eigenvalue m := by linarith
  have hnn : 0 ≤ (ν / 4) * (N : ℝ) ^ (5 / 12 : ℝ) := by positivity
  nlinarith

/-- Strictly positive spectral weight for every mode (`N ≥ 1`). -/
lemma specWeight_pos {ν : ℝ} (hν : 0 < ν) {N : ℕ} (hN : 1 ≤ N) (m : Mode) :
    0 < specWeight ν N m := by
  have hN_pos : (0 : ℝ) < (N : ℝ) := Nat.cast_pos.mpr (by omega)
  have h := specWeight_ge_all hν hN m
  have hpos : 0 < (ν / 8) * (N : ℝ) ^ (5 / 12 : ℝ) := mul_pos (by positivity) (Real.rpow_pos_of_pos hN_pos _)
  linarith

/-- Unweighted dissipation quadratic form `D(w) = ∑' m, ω_m * ‖w_m‖^2`. -/
def dissForm (ν : ℝ) (N : ℕ) (w : Velocity) : ℝ :=
  ∑' m : Mode, specWeight ν N m * ‖w.val m‖ ^ 2

lemma dissForm_summable {ν : ℝ} (hν : 0 < ν) (N : ℕ) {w : Velocity} (hw : HasSobolev (17 / 12) w) :
    Summable (fun m : Mode => specWeight ν N m * ‖w.val m‖ ^ 2) := by
  refine Summable.of_nonneg_of_le
    (fun m => mul_nonneg (specWeight_nonneg ν N m) (sq_nonneg _))
    (fun m => ?_)
    ((hw.mul_left ν).add ((vel_summable_norm_sq w).mul_left (specMu ν N)))
  have hle : specWeight ν N m ≤ ν * eigenvalue m ^ (17 / 12 : ℝ) + specMu ν N := by
    unfold specWeight
    have h1 : 0 ≤ ν * eigenvalue m ^ (17 / 12 : ℝ) :=
      mul_nonneg (le_of_lt hν) (Real.rpow_nonneg (eigenvalue_nonneg m) _)
    have h2 : 0 ≤ specMu ν N := le_of_lt (specMu_pos hν N)
    rw [abs_le]; constructor <;> linarith
  have hmul := mul_le_mul_of_nonneg_right hle (sq_nonneg ‖w.val m‖)
  linarith

lemma dissForm_nonneg (ν : ℝ) (N : ℕ) (w : Velocity) : 0 ≤ dissForm ν N w :=
  tsum_nonneg fun m => mul_nonneg (specWeight_nonneg ν N m) (sq_nonneg _)

/-- Generic masked norm bound from a lower bound `c ≤ specWeight ν N m` on `P m`. -/
lemma mask_norm_sq_le_dissForm {ν c : ℝ} (hν : 0 < ν) (hc : 0 < c) {N : ℕ}
    (P : Mode → Prop) [DecidablePred P] (hSymm : ∀ m, P (-m) ↔ P m)
    (hω : ∀ m, P m → c ≤ specWeight ν N m)
    {w : Velocity} (hw : HasSobolev (17 / 12) w) :
    ‖maskProj P hSymm w‖ ^ 2 ≤ dissForm ν N w / c := by
  rw [le_div_iff₀ hc, vel_norm_sq, ← tsum_mul_right]
  refine Summable.tsum_le_tsum (fun m => ?_)
    ((vel_summable_norm_sq _).mul_right c) (dissForm_summable hν N hw)
  have hval : (maskProj P hSymm w).val m = if P m then w.val m else 0 := rfl
  rw [hval]
  by_cases hm : P m
  · rw [if_pos hm, mul_comm]
    exact mul_le_mul_of_nonneg_right (hω m hm) (sq_nonneg _)
  · rw [if_neg hm, norm_zero, zero_pow two_ne_zero, zero_mul]
    exact mul_nonneg (specWeight_nonneg ν N m) (sq_nonneg _)

/-- Global `L²` bound from `dissForm`: `‖w‖^2 ≤ (8 / ν) * N^(-5/12) * D(w)`. -/
lemma norm_sq_le_dissForm {ν : ℝ} (hν : 0 < ν) {N : ℕ} (hN : 1 ≤ N)
    {w : Velocity} (hw : HasSobolev (17 / 12) w) :
    ‖w‖ ^ 2 ≤ (8 / ν) * (N : ℝ) ^ (-(5 / 12 : ℝ)) * dissForm ν N w := by
  have hN_pos : (0 : ℝ) < (N : ℝ) := Nat.cast_pos.mpr (by omega)
  have hc_pos : 0 < (ν / 8) * (N : ℝ) ^ (5 / 12 : ℝ) :=
    mul_pos (by positivity) (Real.rpow_pos_of_pos hN_pos _)
  have hmul : ((ν / 8) * (N : ℝ) ^ (5 / 12 : ℝ)) * ‖w‖ ^ 2 ≤ dissForm ν N w := by
    rw [vel_norm_sq, ← tsum_mul_left]
    refine Summable.tsum_le_tsum (fun m => ?_)
      ((vel_summable_norm_sq w).mul_left _) (dissForm_summable hν N hw)
    exact mul_le_mul_of_nonneg_right (specWeight_ge_all hν hN m) (sq_nonneg _)
  have hinv : ((ν / 8) * (N : ℝ) ^ (5 / 12 : ℝ))⁻¹ = (8 / ν) * (N : ℝ) ^ (-(5 / 12 : ℝ)) := by
    rw [mul_inv, Real.rpow_neg (le_of_lt hN_pos)]
    field_simp
  have hdiv : ‖w‖ ^ 2 ≤ dissForm ν N w / ((ν / 8) * (N : ℝ) ^ (5 / 12 : ℝ)) :=
    (le_div_iff₀ hc_pos).mpr (by linarith)
  rw [div_eq_inv_mul, hinv] at hdiv
  exact hdiv

/-- `cutLowProj K₀ w` bound from `dissForm` when `K₀^2 ≤ N / 2`. -/
lemma cutLowProj_norm_sq_le_dissForm {ν : ℝ} (hν : 0 < ν) {N K₀ : ℕ} (hN : 1 ≤ N)
    (hK : ((K₀ : ℝ) ^ 2) ≤ (N : ℝ) / 2)
    {w : Velocity} (hw : HasSobolev (17 / 12) w) :
    ‖cutLowProj K₀ w‖ ^ 2 ≤ (2 / ν) * (N : ℝ) ^ (-(17 / 12 : ℝ)) * dissForm ν N w := by
  have hN_pos : (0 : ℝ) < (N : ℝ) := Nat.cast_pos.mpr (by omega)
  have hc_pos : 0 < (ν / 2) * (N : ℝ) ^ (17 / 12 : ℝ) :=
    mul_pos (by positivity) (Real.rpow_pos_of_pos hN_pos _)
  have h := mask_norm_sq_le_dissForm hν hc_pos (fun k => eigenvalue k ≤ ((K₀ : ℝ) ^ 2))
    (fun k => by rw [eigenvalue_neg]) (fun m hm => specWeight_ge_half_lo hν (le_trans hm hK)) hw
  have hinv : ((ν / 2) * (N : ℝ) ^ (17 / 12 : ℝ))⁻¹ = (2 / ν) * (N : ℝ) ^ (-(17 / 12 : ℝ)) := by
    rw [mul_inv, Real.rpow_neg (le_of_lt hN_pos)]; field_simp
  change ‖cutLowProj K₀ w‖ ^ 2 ≤ _ at h
  rw [div_eq_inv_mul, hinv] at h
  exact h

/-- Very-high `hiProj (2*N) w` `H^1` bound from `dissForm`: `sobolevSq 1 (hiProj (2*N) w) ≤ (4/ν) * N^(-5/12) * D(w)`. -/
lemma hiProj_sobolevSq1_le_dissForm {ν : ℝ} (hν : 0 < ν) {N : ℕ} (hN : 10 ≤ N)
    {w : Velocity} (hw : HasSobolev (17 / 12) w) :
    sobolevSq 1 (hiProj (2 * N) w) ≤ (4 / ν) * (N : ℝ) ^ (-(5 / 12 : ℝ)) * dissForm ν N w := by
  have hN_pos : (0 : ℝ) < (N : ℝ) := Nat.cast_pos.mpr (by omega)
  have hsum1 : HasSobolev 1 (hiProj (2 * N) w) := by
    refine Summable.of_nonneg_of_le
      (fun m => mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg m) _) (sq_nonneg _))
      (fun m => ?_) (hasSobolev_mono (by norm_num : (1 : ℝ) ≤ 17 / 12) hw)
    have hval : (hiProj (2 * N) w).val m = if ((2 * N : ℕ) : ℝ) < eigenvalue m then w.val m else 0 := rfl
    rw [hval]; split_ifs
    · exact le_rfl
    · rw [norm_zero, zero_pow two_ne_zero, mul_zero]
      exact mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg m) _) (sq_nonneg _)
  unfold sobolevSq dissForm
  rw [← tsum_mul_left]
  refine Summable.tsum_le_tsum (fun m => ?_) hsum1 ((dissForm_summable hν N hw).mul_left _)
  have hval : (hiProj (2 * N) w).val m = if ((2 * N : ℕ) : ℝ) < eigenvalue m then w.val m else 0 := rfl
  rw [hval]
  by_cases hm : ((2 * N : ℕ) : ℝ) < eigenvalue m
  · rw [if_pos hm]
    have hω := specWeight_ge_hi hν hN hm
    have hN_le : (N : ℝ) ≤ eigenvalue m := by push_cast at hm; linarith
    have heig_pos : 0 < eigenvalue m := lt_of_lt_of_le hN_pos hN_le
    have hpow_le : (N : ℝ) ^ (5 / 12 : ℝ) ≤ eigenvalue m ^ (5 / 12 : ℝ) :=
      Real.rpow_le_rpow (le_of_lt hN_pos) hN_le (by norm_num)
    have hsplit : eigenvalue m ^ (17 / 12 : ℝ) = eigenvalue m ^ (5 / 12 : ℝ) * eigenvalue m ^ (1 : ℝ) := by
      rw [← Real.rpow_add heig_pos]; norm_num
    have hcoef : eigenvalue m ^ (1 : ℝ) ≤ (4 / ν) * (N : ℝ) ^ (-(5 / 12 : ℝ)) * specWeight ν N m := by
      have h1 : (N : ℝ) ^ (5 / 12 : ℝ) * eigenvalue m ^ (1 : ℝ) ≤ eigenvalue m ^ (17 / 12 : ℝ) := by
        rw [hsplit]; exact mul_le_mul_of_nonneg_right hpow_le (Real.rpow_nonneg (le_of_lt heig_pos) _)
      have h2 : (ν / 4) * (N : ℝ) ^ (5 / 12 : ℝ) * eigenvalue m ^ (1 : ℝ) ≤ specWeight ν N m := by
        calc (ν / 4) * (N : ℝ) ^ (5 / 12 : ℝ) * eigenvalue m ^ (1 : ℝ)
            = (ν / 4) * ((N : ℝ) ^ (5 / 12 : ℝ) * eigenvalue m ^ (1 : ℝ)) := by ring
          _ ≤ (ν / 4) * eigenvalue m ^ (17 / 12 : ℝ) := mul_le_mul_of_nonneg_left h1 (by positivity)
          _ ≤ specWeight ν N m := hω
      have hmul := mul_le_mul_of_nonneg_left h2 (show 0 ≤ (4 / ν) * (N : ℝ) ^ (-(5 / 12 : ℝ)) by positivity)
      have hcan : (4 / ν) * (N : ℝ) ^ (-(5 / 12 : ℝ)) * ((ν / 4) * (N : ℝ) ^ (5 / 12 : ℝ)) = 1 := by
        rw [Real.rpow_neg (le_of_lt hN_pos)]
        have h1' : (N : ℝ) ^ (5 / 12 : ℝ) ≠ 0 := ne_of_gt (Real.rpow_pos_of_pos hN_pos _)
        have h2' : ν ≠ 0 := ne_of_gt hν
        field_simp
      calc eigenvalue m ^ (1 : ℝ)
          = ((4 / ν) * (N : ℝ) ^ (-(5 / 12 : ℝ)) * ((ν / 4) * (N : ℝ) ^ (5 / 12 : ℝ))) * eigenvalue m ^ (1 : ℝ) := by
            rw [hcan, one_mul]
        _ = (4 / ν) * (N : ℝ) ^ (-(5 / 12 : ℝ)) * ((ν / 4) * (N : ℝ) ^ (5 / 12 : ℝ) * eigenvalue m ^ (1 : ℝ)) := by ring
        _ ≤ (4 / ν) * (N : ℝ) ^ (-(5 / 12 : ℝ)) * specWeight ν N m := hmul
    have hmul := mul_le_mul_of_nonneg_right hcoef (sq_nonneg ‖w.val m‖)
    linarith
  · rw [if_neg hm, norm_zero, zero_pow two_ne_zero, mul_zero]
    exact mul_nonneg (by positivity) (mul_nonneg (specWeight_nonneg ν N m) (sq_nonneg _))

/-- Very-high `hiProj (2*N) w` `L²` bound from `dissForm`: `‖hiProj (2*N) w‖^2 ≤ (4/ν) * N^(-17/12) * D(w)`. -/
lemma hiProj_norm_sq_le_dissForm {ν : ℝ} (hν : 0 < ν) {N : ℕ} (hN : 10 ≤ N)
    {w : Velocity} (hw : HasSobolev (17 / 12) w) :
    ‖hiProj (2 * N) w‖ ^ 2 ≤ (4 / ν) * (N : ℝ) ^ (-(17 / 12 : ℝ)) * dissForm ν N w := by
  have hN_pos : (0 : ℝ) < (N : ℝ) := Nat.cast_pos.mpr (by omega)
  have hc_pos : 0 < (ν / 4) * (N : ℝ) ^ (17 / 12 : ℝ) :=
    mul_pos (by positivity) (Real.rpow_pos_of_pos hN_pos _)
  have h := mask_norm_sq_le_dissForm hν hc_pos (fun k => ((2 * N : ℕ) : ℝ) < eigenvalue k)
    (fun k => by rw [eigenvalue_neg]) (fun m hm => by
      have hω := specWeight_ge_hi hν hN hm
      have hN_le : (N : ℝ) ≤ eigenvalue m := by push_cast at hm; linarith
      have hpow : (N : ℝ) ^ (17 / 12 : ℝ) ≤ eigenvalue m ^ (17 / 12 : ℝ) :=
        Real.rpow_le_rpow (le_of_lt hN_pos) hN_le (by norm_num)
      exact le_trans (mul_le_mul_of_nonneg_left hpow (by positivity)) hω) hw
  have hinv : ((ν / 4) * (N : ℝ) ^ (17 / 12 : ℝ))⁻¹ = (4 / ν) * (N : ℝ) ^ (-(17 / 12 : ℝ)) := by
    rw [mul_inv, Real.rpow_neg (le_of_lt hN_pos)]; field_simp
  change ‖hiProj (2 * N) w‖ ^ 2 ≤ _ at h
  rw [div_eq_inv_mul, hinv] at h
  exact h

/-- Global `H^1` bound from `dissForm`: `sobolevSq 1 w ≤ (16 / ν) * N^(7/12) * D(w)`. -/
lemma sobolevSq1_le_dissForm {ν : ℝ} (hν : 0 < ν) {N : ℕ} (hN : 10 ≤ N)
    {w : Velocity} (hw : HasSobolev (17 / 12) w) :
    sobolevSq 1 w ≤ (16 / ν) * (N : ℝ) ^ (7 / 12 : ℝ) * dissForm ν N w := by
  have hN_pos : (0 : ℝ) < (N : ℝ) := Nat.cast_pos.mpr (by omega)
  have hN_ge1 : (1 : ℝ) ≤ (N : ℝ) := by exact_mod_cast (by omega : 1 ≤ N)
  have hsum1 : HasSobolev 1 w := hasSobolev_mono (by norm_num : (1 : ℝ) ≤ 17 / 12) hw
  unfold sobolevSq dissForm
  rw [← tsum_mul_left]
  refine Summable.tsum_le_tsum (fun m => ?_) hsum1 ((dissForm_summable hν N hw).mul_left _)
  have hcoef : eigenvalue m ^ (1 : ℝ) ≤ (16 / ν) * (N : ℝ) ^ (7 / 12 : ℝ) * specWeight ν N m := by
    rw [Real.rpow_one]
    by_cases hm : ((2 * N : ℕ) : ℝ) < eigenvalue m
    · have hω := specWeight_ge_hi hν hN hm
      have hN_le : (N : ℝ) ≤ eigenvalue m := by push_cast at hm; linarith
      have heig_pos : 0 < eigenvalue m := lt_of_lt_of_le hN_pos hN_le
      have hpow_le : (N : ℝ) ^ (5 / 12 : ℝ) ≤ eigenvalue m ^ (5 / 12 : ℝ) :=
        Real.rpow_le_rpow (le_of_lt hN_pos) hN_le (by norm_num)
      have hsplit : eigenvalue m ^ (17 / 12 : ℝ) = eigenvalue m ^ (5 / 12 : ℝ) * eigenvalue m := by
        calc eigenvalue m ^ (17 / 12 : ℝ) = eigenvalue m ^ ((5 / 12 : ℝ) + 1) := by norm_num
          _ = eigenvalue m ^ (5 / 12 : ℝ) * eigenvalue m ^ (1 : ℝ) := Real.rpow_add heig_pos _ _
          _ = eigenvalue m ^ (5 / 12 : ℝ) * eigenvalue m := by rw [Real.rpow_one]
      have h1 : (ν / 4) * (N : ℝ) ^ (5 / 12 : ℝ) * eigenvalue m ≤ specWeight ν N m := by
        calc (ν / 4) * (N : ℝ) ^ (5 / 12 : ℝ) * eigenvalue m
            = (ν / 4) * ((N : ℝ) ^ (5 / 12 : ℝ) * eigenvalue m) := by ring
          _ ≤ (ν / 4) * (eigenvalue m ^ (5 / 12 : ℝ) * eigenvalue m) :=
            mul_le_mul_of_nonneg_left (mul_le_mul_of_nonneg_right hpow_le (le_of_lt heig_pos)) (by positivity)
          _ = (ν / 4) * eigenvalue m ^ (17 / 12 : ℝ) := by rw [hsplit]
          _ ≤ specWeight ν N m := hω
      have hN5 : 1 ≤ (N : ℝ) ^ (5 / 12 : ℝ) := Real.one_le_rpow hN_ge1 (by norm_num)
      have hN7 : 1 ≤ (N : ℝ) ^ (7 / 12 : ℝ) := Real.one_le_rpow hN_ge1 (by norm_num)
      have hmul := mul_le_mul_of_nonneg_left h1 (show 0 ≤ (16 / ν) * (N : ℝ) ^ (7 / 12 : ℝ) by positivity)
      have h4 : (16 / ν) * (N : ℝ) ^ (7 / 12 : ℝ) * ((ν / 4) * (N : ℝ) ^ (5 / 12 : ℝ)) = 4 * (N : ℝ) := by
        have hsum_exp : (N : ℝ) ^ (7 / 12 : ℝ) * (N : ℝ) ^ (5 / 12 : ℝ) = (N : ℝ) := by
          rw [← Real.rpow_add hN_pos, show (7 / 12 : ℝ) + 5 / 12 = 1 by norm_num, Real.rpow_one]
        have hν_ne : ν ≠ 0 := ne_of_gt hν
        calc (16 / ν) * (N : ℝ) ^ (7 / 12 : ℝ) * ((ν / 4) * (N : ℝ) ^ (5 / 12 : ℝ))
            = (16 / ν * (ν / 4)) * ((N : ℝ) ^ (7 / 12 : ℝ) * (N : ℝ) ^ (5 / 12 : ℝ)) := by ring
          _ = 4 * (N : ℝ) := by rw [hsum_exp]; field_simp; ring
      have hge1 : 1 ≤ 4 * (N : ℝ) := by linarith
      calc eigenvalue m
          ≤ (4 * (N : ℝ)) * eigenvalue m := le_mul_of_one_le_left (le_of_lt heig_pos) hge1
        _ = (16 / ν) * (N : ℝ) ^ (7 / 12 : ℝ) * ((ν / 4) * (N : ℝ) ^ (5 / 12 : ℝ) * eigenvalue m) := by
            rw [← h4]; ring
        _ ≤ (16 / ν) * (N : ℝ) ^ (7 / 12 : ℝ) * specWeight ν N m := hmul
    · push Not at hm
      have hle2N : eigenvalue m ≤ 2 * (N : ℝ) := by push_cast at hm; linarith
      have hω := specWeight_ge_all hν (by omega : 1 ≤ N) m
      have hNsum : (N : ℝ) ^ (7 / 12 : ℝ) * (N : ℝ) ^ (5 / 12 : ℝ) = (N : ℝ) := by
        rw [← Real.rpow_add hN_pos, show (7 / 12 : ℝ) + 5 / 12 = 1 by norm_num, Real.rpow_one]
      have hν_ne : ν ≠ 0 := ne_of_gt hν
      calc eigenvalue m ≤ 2 * (N : ℝ) := hle2N
        _ = (16 / ν) * (N : ℝ) ^ (7 / 12 : ℝ) * ((ν / 8) * (N : ℝ) ^ (5 / 12 : ℝ)) := by
            calc 2 * (N : ℝ) = (16 / ν * (ν / 8)) * ((N : ℝ) ^ (7 / 12 : ℝ) * (N : ℝ) ^ (5 / 12 : ℝ)) := by
                  rw [hNsum]; field_simp; ring
              _ = (16 / ν) * (N : ℝ) ^ (7 / 12 : ℝ) * ((ν / 8) * (N : ℝ) ^ (5 / 12 : ℝ)) := by ring
        _ ≤ (16 / ν) * (N : ℝ) ^ (7 / 12 : ℝ) * specWeight ν N m :=
            mul_le_mul_of_nonneg_left hω (by positivity)
  have hmul := mul_le_mul_of_nonneg_right hcoef (sq_nonneg ‖w.val m‖)
  linarith

/-! ### Section 2: `invSqrtScale` and `coneNonlin` Decomposition Helpers -/

lemma invSqrtScaleFun_summable (u : Velocity) :
    Summable (fun k : Mode =>
      ‖if k = 0 then (0 : FourierVector) else (((Real.sqrt (eigenvalue k))⁻¹ : ℝ) : ℂ) • u.val k‖ ^ 2) := by
  have hle : ∀ k, ‖if k = 0 then (0 : FourierVector) else (((Real.sqrt (eigenvalue k))⁻¹ : ℝ) : ℂ) • u.val k‖ ^ 2 ≤
      ‖u.val k‖ ^ 2 := by
    intro k
    by_cases hk : k = 0
    · rw [if_pos hk, norm_zero, zero_pow two_ne_zero]; exact sq_nonneg _
    · rw [if_neg hk, norm_smul, Complex.norm_real, Real.norm_eq_abs,
        abs_of_nonneg (inv_nonneg.mpr (Real.sqrt_nonneg _))]
      have h1 : (Real.sqrt (eigenvalue k))⁻¹ ≤ 1 :=
        inv_le_one_of_one_le₀ (Real.one_le_sqrt.mpr (eigenvalue_ge_one hk))
      exact pow_le_pow_left₀ (by positivity) (mul_le_of_le_one_left (norm_nonneg _) h1) 2
  exact (vel_summable_norm_sq u).of_nonneg_of_le (fun _ => sq_nonneg _) hle

/-- Bounded linear operator `A^{-1/2} : Velocity →L[ℝ] Velocity` (`‖invSqrtScale‖ ≤ 1`). -/
def invSqrtScaleFun (u : Velocity) : Velocity :=
  mkVelocity
    (fun k => if k = 0 then 0 else (((Real.sqrt (eigenvalue k))⁻¹ : ℝ) : ℂ) • u.val k)
    (invSqrtScaleFun_summable u)
    (by simp)
    (fun k j => by
      by_cases hk : k = 0
      · subst hk; simp
      · have hnk : -k ≠ 0 := neg_ne_zero.mpr hk
        rw [if_neg hnk, if_neg hk]
        change (((Real.sqrt (eigenvalue (-k)))⁻¹ : ℝ) : ℂ) * u.val (-k) j =
          star ((((Real.sqrt (eigenvalue k))⁻¹ : ℝ) : ℂ) * u.val k j)
        rw [eigenvalue_neg, u.prop.2.1 k j, star_mul']
        simp only [Complex.star_def, Complex.conj_ofReal, mul_comm])
    (fun k => by
      by_cases hk : k = 0
      · simp [hk, modeDot]
      · rw [if_neg hk]
        unfold modeDot
        have h0 := u.prop.2.2 k
        unfold modeDot at h0
        change (k.1 : ℂ) * ((((Real.sqrt (eigenvalue k))⁻¹ : ℝ) : ℂ) * u.val k 0) +
               (k.2 : ℂ) * ((((Real.sqrt (eigenvalue k))⁻¹ : ℝ) : ℂ) * u.val k 1) = 0
        calc (k.1 : ℂ) * ((((Real.sqrt (eigenvalue k))⁻¹ : ℝ) : ℂ) * u.val k 0) +
               (k.2 : ℂ) * ((((Real.sqrt (eigenvalue k))⁻¹ : ℝ) : ℂ) * u.val k 1)
            = (((Real.sqrt (eigenvalue k))⁻¹ : ℝ) : ℂ) * ((k.1 : ℂ) * u.val k 0 + (k.2 : ℂ) * u.val k 1) := by ring
          _ = 0 := by rw [h0, mul_zero])

lemma invSqrtScaleFun_norm_le (u : Velocity) : ‖invSqrtScaleFun u‖ ≤ ‖u‖ := by
  have hsq : ‖invSqrtScaleFun u‖ ^ 2 ≤ ‖u‖ ^ 2 := by
    rw [vel_norm_sq, vel_norm_sq]
    refine Summable.tsum_le_tsum (fun k => ?_) (vel_summable_norm_sq _) (vel_summable_norm_sq _)
    change ‖if k = 0 then (0 : FourierVector) else (((Real.sqrt (eigenvalue k))⁻¹ : ℝ) : ℂ) • u.val k‖ ^ 2 ≤ ‖u.val k‖ ^ 2
    by_cases hk : k = 0
    · rw [if_pos hk, norm_zero, zero_pow two_ne_zero]; exact sq_nonneg _
    · rw [if_neg hk, norm_smul, Complex.norm_real, Real.norm_eq_abs,
        abs_of_nonneg (inv_nonneg.mpr (Real.sqrt_nonneg _))]
      have h1 : (Real.sqrt (eigenvalue k))⁻¹ ≤ 1 :=
        inv_le_one_of_one_le₀ (Real.one_le_sqrt.mpr (eigenvalue_ge_one hk))
      exact pow_le_pow_left₀ (by positivity) (mul_le_of_le_one_left (norm_nonneg _) h1) 2
  nlinarith [norm_nonneg (invSqrtScaleFun u), norm_nonneg u]

def invSqrtScale : Velocity →L[ℝ] Velocity :=
  LinearMap.mkContinuous
    { toFun := invSqrtScaleFun
      map_add' := fun u v => vel_ext_mode fun k => by
        change (if k = 0 then 0 else (((Real.sqrt (eigenvalue k))⁻¹ : ℝ) : ℂ) • (u.val k + v.val k)) =
          (if k = 0 then 0 else (((Real.sqrt (eigenvalue k))⁻¹ : ℝ) : ℂ) • u.val k) +
          (if k = 0 then 0 else (((Real.sqrt (eigenvalue k))⁻¹ : ℝ) : ℂ) • v.val k)
        split_ifs
        · simp
        · exact smul_add _ _ _
      map_smul' := fun c u => vel_ext_mode fun k => by
        change (if k = 0 then 0 else (((Real.sqrt (eigenvalue k))⁻¹ : ℝ) : ℂ) • (c • u.val k)) =
          c • (if k = 0 then 0 else (((Real.sqrt (eigenvalue k))⁻¹ : ℝ) : ℂ) • u.val k)
        split_ifs
        · simp
        · rw [smul_comm] }
    1
    (fun u => by rw [one_mul]; exact invSqrtScaleFun_norm_le u)

lemma invSqrtScale_norm_le (u : Velocity) : ‖invSqrtScale u‖ ≤ ‖u‖ :=
  invSqrtScaleFun_norm_le u

lemma invSqrtScale_lipschitz : LipschitzWith 1 invSqrtScale :=
  LipschitzWith.of_dist_le_mul fun u v => by
    rw [NNReal.coe_one, one_mul, dist_eq_norm, dist_eq_norm, ← map_sub]
    exact invSqrtScale_norm_le (u - v)

lemma sqrt_smul_invSqrtScale (u : Velocity) (k : Mode) :
    ((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • (invSqrtScale u).val k = u.val k := by
  change ((Real.sqrt (eigenvalue k) : ℝ) : ℂ) •
    (if k = 0 then (0 : FourierVector) else (((Real.sqrt (eigenvalue k))⁻¹ : ℝ) : ℂ) • u.val k) = u.val k
  by_cases hk : k = 0
  · subst hk; simp [u.prop.1]
  · rw [if_neg hk, smul_smul]
    have hne : (Real.sqrt (eigenvalue k) : ℝ) ≠ 0 := ne_of_gt (Real.sqrt_pos.mpr (eigenvalue_pos hk))
    have h1 : ((Real.sqrt (eigenvalue k) : ℝ) : ℂ) * (((Real.sqrt (eigenvalue k))⁻¹ : ℝ) : ℂ) = 1 := by
      exact_mod_cast mul_inv_cancel₀ hne
    rw [h1, one_smul]

lemma preparedAdvection_invSqrtScale (u : Velocity) (k : Mode) (j : Fin 2) :
    preparedAdvection (fun v => invSqrtScale v) u k j = u.val k j := by
  unfold preparedAdvection
  have h := congrArg (fun z : FourierVector => z j) (sqrt_smul_invSqrtScale u k)
  exact h

/-- Nonlinear cone pairing `-(∑_{λ_k > N} Re⟪w_k, √λ_k g_k⟫) + η^2 * (∑_{λ_k ≤ N} Re⟪w_k, √λ_k g_k⟫)`. -/
def coneNonlin (N : ℕ) (η : ℝ) (w g : Velocity) : ℝ :=
  -(∑' k : Mode, if (N : ℝ) < eigenvalue k then
      (inner ℂ (w.val k) (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • g.val k)).re else 0) +
  η ^ 2 * (∑' k : Mode, if eigenvalue k ≤ (N : ℝ) then
      (inner ℂ (w.val k) (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • g.val k)).re else 0)

lemma summable_cone_inner {w : Velocity} (hw : HasSobolev 1 w) (g : Velocity) :
    Summable (fun k : Mode =>
      (inner ℂ (w.val k) (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • g.val k)).re) := by
  have habs : Summable (fun k : Mode =>
      |(inner ℂ (w.val k) (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • g.val k)).re|) := by
    refine Summable.of_nonneg_of_le (fun _ => abs_nonneg _) (fun k => ?_)
      (((hw.add (vel_summable_norm_sq g)).div_const 2))
    have h1 : |(inner ℂ (w.val k) (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • g.val k)).re| ≤
        (Real.sqrt (eigenvalue k) * ‖w.val k‖) * ‖g.val k‖ := by
      calc |(inner ℂ (w.val k) (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • g.val k)).re|
          ≤ ‖inner ℂ (w.val k) (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • g.val k)‖ := Complex.abs_re_le_norm _
        _ ≤ ‖w.val k‖ * ‖((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • g.val k‖ := norm_inner_le_norm (𝕜 := ℂ) _ _
        _ = ‖w.val k‖ * (Real.sqrt (eigenvalue k) * ‖g.val k‖) := by
            rw [norm_smul, Complex.norm_real, Real.norm_eq_abs, abs_of_nonneg (Real.sqrt_nonneg _)]
        _ = (Real.sqrt (eigenvalue k) * ‖w.val k‖) * ‖g.val k‖ := by ring
    have hsq : (Real.sqrt (eigenvalue k) * ‖w.val k‖) ^ 2 = eigenvalue k ^ (1 : ℝ) * ‖w.val k‖ ^ 2 := by
      rw [mul_pow, Real.sq_sqrt (eigenvalue_nonneg k), Real.rpow_one]
    have h2 : (Real.sqrt (eigenvalue k) * ‖w.val k‖) * ‖g.val k‖ ≤
        (eigenvalue k ^ (1 : ℝ) * ‖w.val k‖ ^ 2 + ‖g.val k‖ ^ 2) / 2 := by
      rw [← hsq]; nlinarith [sq_nonneg (Real.sqrt (eigenvalue k) * ‖w.val k‖ - ‖g.val k‖)]
    exact le_trans h1 h2
  exact Summable.of_abs habs

lemma summable_cone_inner_ite {w : Velocity} (hw : HasSobolev 1 w) (g : Velocity)
    (P : Mode → Prop) [DecidablePred P] :
    Summable (fun k : Mode => if P k then
      (inner ℂ (w.val k) (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • g.val k)).re else 0) := by
  have habs := (summable_cone_inner hw g).abs
  refine Summable.of_abs (Summable.of_nonneg_of_le (fun _ => abs_nonneg _) (fun k => ?_) habs)
  split_ifs
  · exact le_rfl
  · rw [abs_zero]; exact abs_nonneg _

lemma coneNonlin_add (N : ℕ) (η : ℝ) {w : Velocity} (hw : HasSobolev 1 w) (g₁ g₂ : Velocity) :
    coneNonlin N η w (g₁ + g₂) = coneNonlin N η w g₁ + coneNonlin N η w g₂ := by
  unfold coneNonlin
  have hpt : ∀ k, (inner ℂ (w.val k) (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • (g₁ + g₂).val k)).re =
      (inner ℂ (w.val k) (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • g₁.val k)).re +
      (inner ℂ (w.val k) (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • g₂.val k)).re := by
    intro k
    have hadd : (g₁ + g₂).val k = g₁.val k + g₂.val k := rfl
    rw [hadd, smul_add, inner_add_right, Complex.add_re]
  have h1 : (∑' k : Mode, if (N : ℝ) < eigenvalue k then
        (inner ℂ (w.val k) (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • (g₁ + g₂).val k)).re else 0) =
      (∑' k : Mode, if (N : ℝ) < eigenvalue k then
        (inner ℂ (w.val k) (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • g₁.val k)).re else 0) +
      (∑' k : Mode, if (N : ℝ) < eigenvalue k then
        (inner ℂ (w.val k) (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • g₂.val k)).re else 0) := by
    rw [← (summable_cone_inner_ite hw g₁ _).tsum_add (summable_cone_inner_ite hw g₂ _)]
    congr 1; ext k; split_ifs
    · exact hpt k
    · ring
  have h2 : (∑' k : Mode, if eigenvalue k ≤ (N : ℝ) then
        (inner ℂ (w.val k) (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • (g₁ + g₂).val k)).re else 0) =
      (∑' k : Mode, if eigenvalue k ≤ (N : ℝ) then
        (inner ℂ (w.val k) (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • g₁.val k)).re else 0) +
      (∑' k : Mode, if eigenvalue k ≤ (N : ℝ) then
        (inner ℂ (w.val k) (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • g₂.val k)).re else 0) := by
    rw [← (summable_cone_inner_ite hw g₁ _).tsum_add (summable_cone_inner_ite hw g₂ _)]
    congr 1; ext k; split_ifs
    · exact hpt k
    · ring
  rw [h1, h2]; ring

/-- Reduction of `prepared_cone_of_pointwise`'s LHS to `coneNonlin - D_η`. -/
lemma pointwise_cone_eq {ν η : ℝ} (hν : 0 < ν) (N : ℕ)
    {w g : Velocity} (hw : HasSobolev (17 / 12) w) :
    (∑' k : Mode, if (N : ℝ) < eigenvalue k then
        (specMu ν N - ν * eigenvalue k ^ (17 / 12 : ℝ)) * ‖w.val k‖ ^ 2 -
        (inner ℂ (w.val k) (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • g.val k)).re
      else 0) -
    η ^ 2 * (∑' k : Mode, if eigenvalue k ≤ (N : ℝ) then
        (specMu ν N - ν * eigenvalue k ^ (17 / 12 : ℝ)) * ‖w.val k‖ ^ 2 -
        (inner ℂ (w.val k) (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • g.val k)).re
      else 0) =
    coneNonlin N η w g -
      ((∑' k : Mode, if (N : ℝ) < eigenvalue k then specWeight ν N k * ‖w.val k‖ ^ 2 else 0) +
       η ^ 2 * (∑' k : Mode, if eigenvalue k ≤ (N : ℝ) then specWeight ν N k * ‖w.val k‖ ^ 2 else 0)) := by
  have hw1 : HasSobolev 1 w := hasSobolev_mono (by norm_num : (1 : ℝ) ≤ 17 / 12) hw
  have hω_sum := dissForm_summable hν N hw
  have hω_hi : Summable (fun k : Mode => if (N : ℝ) < eigenvalue k then specWeight ν N k * ‖w.val k‖ ^ 2 else 0) :=
    Summable.of_nonneg_of_le (fun k => by split_ifs; exact mul_nonneg (specWeight_nonneg ν N k) (sq_nonneg _); exact le_rfl)
      (fun k => by split_ifs; exact le_rfl; exact mul_nonneg (specWeight_nonneg ν N k) (sq_nonneg _)) hω_sum
  have hω_lo : Summable (fun k : Mode => if eigenvalue k ≤ (N : ℝ) then specWeight ν N k * ‖w.val k‖ ^ 2 else 0) :=
    Summable.of_nonneg_of_le (fun k => by split_ifs; exact mul_nonneg (specWeight_nonneg ν N k) (sq_nonneg _); exact le_rfl)
      (fun k => by split_ifs; exact le_rfl; exact mul_nonneg (specWeight_nonneg ν N k) (sq_nonneg _)) hω_sum
  have hhi_eq : (fun k : Mode => if (N : ℝ) < eigenvalue k then
        (specMu ν N - ν * eigenvalue k ^ (17 / 12 : ℝ)) * ‖w.val k‖ ^ 2 -
        (inner ℂ (w.val k) (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • g.val k)).re else 0) =
      fun k => -(if (N : ℝ) < eigenvalue k then specWeight ν N k * ‖w.val k‖ ^ 2 else 0) -
        (if (N : ℝ) < eigenvalue k then
          (inner ℂ (w.val k) (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • g.val k)).re else 0) := by
    ext k; by_cases hk : (N : ℝ) < eigenvalue k
    · rw [if_pos hk, if_pos hk, if_pos hk, specWeight_eq_of_gt hν hk]; ring
    · rw [if_neg hk, if_neg hk, if_neg hk]; ring
  have hlo_eq : (fun k : Mode => if eigenvalue k ≤ (N : ℝ) then
        (specMu ν N - ν * eigenvalue k ^ (17 / 12 : ℝ)) * ‖w.val k‖ ^ 2 -
        (inner ℂ (w.val k) (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • g.val k)).re else 0) =
      fun k => (if eigenvalue k ≤ (N : ℝ) then specWeight ν N k * ‖w.val k‖ ^ 2 else 0) -
        (if eigenvalue k ≤ (N : ℝ) then
          (inner ℂ (w.val k) (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • g.val k)).re else 0) := by
    ext k; by_cases hk : eigenvalue k ≤ (N : ℝ)
    · rw [if_pos hk, if_pos hk, if_pos hk, specWeight_eq_of_le hν hk]
    · rw [if_neg hk, if_neg hk, if_neg hk]; ring
  rw [hhi_eq, hlo_eq,
    hω_hi.neg.tsum_sub (summable_cone_inner_ite hw1 g _), tsum_neg,
    hω_lo.tsum_sub (summable_cone_inner_ite hw1 g _)]
  unfold coneNonlin; ring

/-- Weighted dissipation lower bound for `1/4 ≤ η^2`: `(1/4) * D(w) ≤ D_η(w)`. -/
lemma dissForm_eta_ge {ν η : ℝ} (hν : 0 < ν) (hη : 1 / 4 ≤ η ^ 2) (N : ℕ)
    {w : Velocity} (hw : HasSobolev (17 / 12) w) :
    (1 / 4 : ℝ) * dissForm ν N w ≤
      (∑' k : Mode, if (N : ℝ) < eigenvalue k then specWeight ν N k * ‖w.val k‖ ^ 2 else 0) +
      η ^ 2 * (∑' k : Mode, if eigenvalue k ≤ (N : ℝ) then specWeight ν N k * ‖w.val k‖ ^ 2 else 0) := by
  have hω_sum := dissForm_summable hν N hw
  have hω_hi : Summable (fun k : Mode => if (N : ℝ) < eigenvalue k then specWeight ν N k * ‖w.val k‖ ^ 2 else 0) :=
    Summable.of_nonneg_of_le (fun k => by split_ifs; exact mul_nonneg (specWeight_nonneg ν N k) (sq_nonneg _); exact le_rfl)
      (fun k => by split_ifs; exact le_rfl; exact mul_nonneg (specWeight_nonneg ν N k) (sq_nonneg _)) hω_sum
  have hω_lo : Summable (fun k : Mode => if eigenvalue k ≤ (N : ℝ) then specWeight ν N k * ‖w.val k‖ ^ 2 else 0) :=
    Summable.of_nonneg_of_le (fun k => by split_ifs; exact mul_nonneg (specWeight_nonneg ν N k) (sq_nonneg _); exact le_rfl)
      (fun k => by split_ifs; exact le_rfl; exact mul_nonneg (specWeight_nonneg ν N k) (sq_nonneg _)) hω_sum
  have hsplit : dissForm ν N w =
      (∑' k : Mode, if (N : ℝ) < eigenvalue k then specWeight ν N k * ‖w.val k‖ ^ 2 else 0) +
      (∑' k : Mode, if eigenvalue k ≤ (N : ℝ) then specWeight ν N k * ‖w.val k‖ ^ 2 else 0) := by
    unfold dissForm
    rw [← hω_hi.tsum_add hω_lo]
    congr 1; ext k
    by_cases hk : eigenvalue k ≤ (N : ℝ)
    · rw [if_neg (not_lt.mpr hk), if_pos hk, zero_add]
    · rw [if_pos (lt_of_not_ge hk), if_neg hk, add_zero]
  have hhi_nn : 0 ≤ ∑' k : Mode, if (N : ℝ) < eigenvalue k then specWeight ν N k * ‖w.val k‖ ^ 2 else 0 :=
    tsum_nonneg fun k => by split_ifs; exact mul_nonneg (specWeight_nonneg ν N k) (sq_nonneg _); exact le_rfl
  have hlo_nn : 0 ≤ ∑' k : Mode, if eigenvalue k ≤ (N : ℝ) then specWeight ν N k * ‖w.val k‖ ^ 2 else 0 :=
    tsum_nonneg fun k => by split_ifs; exact mul_nonneg (specWeight_nonneg ν N k) (sq_nonneg _); exact le_rfl
  rw [hsplit]
  nlinarith

/-- `coneNonlin` on a low-mode vector `v = lowProjCLM N v`: equals `η^2 * inner ℝ v (lowProjCLM N w)`. -/
lemma coneNonlin_invSqrtScale_low (N : ℕ) (η : ℝ) (w v : Velocity)
    (hv : ∀ k, (N : ℝ) < eigenvalue k → v.val k = 0) :
    coneNonlin N η w (invSqrtScale v) = η ^ 2 * inner ℝ v (lowProjCLM N w) := by
  unfold coneNonlin
  have hhi : (∑' k : Mode, if (N : ℝ) < eigenvalue k then
      (inner ℂ (w.val k) (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • (invSqrtScale v).val k)).re else 0) = 0 := by
    have h0 : (fun k : Mode => if (N : ℝ) < eigenvalue k then
        (inner ℂ (w.val k) (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • (invSqrtScale v).val k)).re else 0) = fun _ => 0 := by
      ext k; split_ifs with hk
      · rw [sqrt_smul_invSqrtScale, hv k hk, inner_zero_right, Complex.zero_re]
      · rfl
    rw [h0, tsum_zero]
  have hlo : (∑' k : Mode, if eigenvalue k ≤ (N : ℝ) then
      (inner ℂ (w.val k) (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • (invSqrtScale v).val k)).re else 0) =
      inner ℝ v (lowProjCLM N w) := by
    rw [real_inner_comm, vel_inner_eq_tsum]
    congr 1; ext k
    have hlow : (lowProjCLM N w).val k = if eigenvalue k ≤ (N : ℝ) then w.val k else 0 := rfl
    rw [hlow, sqrt_smul_invSqrtScale]
    by_cases hk : eigenvalue k ≤ (N : ℝ)
    · rw [if_pos hk, if_pos hk]
    · rw [if_neg hk, if_neg hk, inner_zero_left, Complex.zero_re]
  rw [hhi, hlo, neg_zero, zero_add]

/-- `coneNonlin` on a mid-mode vector `v` (`N < λ_k ≤ 2*N`): equals `-inner ℝ v (midProj N (2*N) w)`. -/
lemma coneNonlin_invSqrtScale_mid (N M : ℕ) (η : ℝ) (w v : Velocity)
    (hv : ∀ k, ¬((N : ℝ) < eigenvalue k ∧ eigenvalue k ≤ (M : ℝ)) → v.val k = 0) :
    coneNonlin N η w (invSqrtScale v) = -inner ℝ v (midProj N M w) := by
  unfold coneNonlin
  have hlo : (∑' k : Mode, if eigenvalue k ≤ (N : ℝ) then
      (inner ℂ (w.val k) (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • (invSqrtScale v).val k)).re else 0) = 0 := by
    have h0 : (fun k : Mode => if eigenvalue k ≤ (N : ℝ) then
        (inner ℂ (w.val k) (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • (invSqrtScale v).val k)).re else 0) = fun _ => 0 := by
      ext k; split_ifs with hk
      · rw [sqrt_smul_invSqrtScale, hv k (by intro h; linarith [h.1]), inner_zero_right, Complex.zero_re]
      · rfl
    rw [h0, tsum_zero]
  have hhi : (∑' k : Mode, if (N : ℝ) < eigenvalue k then
      (inner ℂ (w.val k) (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • (invSqrtScale v).val k)).re else 0) =
      inner ℝ v (midProj N M w) := by
    rw [real_inner_comm, vel_inner_eq_tsum]
    congr 1; ext k
    have hmid : (midProj N M w).val k = if (N : ℝ) < eigenvalue k ∧ eigenvalue k ≤ (M : ℝ) then w.val k else 0 := rfl
    rw [hmid, sqrt_smul_invSqrtScale]
    by_cases hm : (N : ℝ) < eigenvalue k ∧ eigenvalue k ≤ (M : ℝ)
    · rw [if_pos hm.1, if_pos hm]
    · rw [if_neg hm, inner_zero_left, Complex.zero_re]
      split_ifs
      · rw [hv k hm, inner_zero_right, Complex.zero_re]
      · rfl
  rw [hhi, hlo, mul_zero, add_zero]

/-- `coneNonlin` on a very-high vector `g` (`λ_k > 2*N`): bounded by `sobolevNorm 1 (hiProj (2*N) w) * ‖g‖`. -/
lemma coneNonlin_le_hi (N : ℕ) (η : ℝ) {w : Velocity} (hw : HasSobolev 1 w) (g : Velocity)
    (hg : ∀ k, eigenvalue k ≤ ((2 * N : ℕ) : ℝ) → g.val k = 0) :
    coneNonlin N η w g ≤ sobolevNorm 1 (hiProj (2 * N) w) * ‖g‖ := by
  unfold coneNonlin
  have hlo : (∑' k : Mode, if eigenvalue k ≤ (N : ℝ) then
      (inner ℂ (w.val k) (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • g.val k)).re else 0) = 0 := by
    have h0 : (fun k : Mode => if eigenvalue k ≤ (N : ℝ) then
        (inner ℂ (w.val k) (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • g.val k)).re else 0) = fun _ => 0 := by
      ext k; split_ifs with hk
      · have hle2 : eigenvalue k ≤ ((2 * N : ℕ) : ℝ) := by push_cast; linarith [Nat.cast_nonneg (α := ℝ) N]
        rw [hg k hle2, smul_zero, inner_zero_right, Complex.zero_re]
      · rfl
    rw [h0, tsum_zero]
  rw [hlo, mul_zero, add_zero]
  let a : Mode → ℝ := fun k => Real.sqrt (eigenvalue k) * ‖(hiProj (2 * N) w).val k‖
  let b : Mode → ℝ := fun k => ‖g.val k‖
  have hsa_eq : (fun k => a k ^ 2) = fun k => eigenvalue k ^ (1 : ℝ) * ‖(hiProj (2 * N) w).val k‖ ^ 2 := by
    ext k; dsimp [a]; rw [mul_pow, Real.sq_sqrt (eigenvalue_nonneg k), Real.rpow_one]
  have hsa : Summable (fun k => a k ^ 2) := by
    rw [hsa_eq]
    refine Summable.of_nonneg_of_le
      (fun k => mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg k) _) (sq_nonneg _)) (fun k => ?_) hw
    have hval : (hiProj (2 * N) w).val k = if ((2 * N : ℕ) : ℝ) < eigenvalue k then w.val k else 0 := rfl
    rw [hval]; split_ifs
    · exact le_rfl
    · rw [norm_zero, zero_pow two_ne_zero, mul_zero]
      exact mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg k) _) (sq_nonneg _)
  have hcs := tsum_mul_le_sqrt_tsum_sq (fun k => mul_nonneg (Real.sqrt_nonneg _) (norm_nonneg _))
    (fun k => norm_nonneg _) hsa (vel_summable_norm_sq g)
  rw [← tsum_neg]
  have hle : (∑' k : Mode, -(if (N : ℝ) < eigenvalue k then
      (inner ℂ (w.val k) (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • g.val k)).re else 0)) ≤ ∑' k, a k * b k := by
    refine Summable.tsum_le_tsum (fun k => ?_) (summable_cone_inner_ite hw g _).neg hcs.1
    by_cases hm : ((2 * N : ℕ) : ℝ) < eigenvalue k
    · have hgtN : (N : ℝ) < eigenvalue k := by push_cast at hm; linarith [Nat.cast_nonneg (α := ℝ) N]
      rw [if_pos hgtN]
      have hval : (hiProj (2 * N) w).val k = w.val k := by
        change (if ((2 * N : ℕ) : ℝ) < eigenvalue k then w.val k else 0) = w.val k
        rw [if_pos hm]
      dsimp [a, b]; rw [hval]
      calc -((inner ℂ (w.val k) (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • g.val k)).re)
          ≤ |(inner ℂ (w.val k) (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • g.val k)).re| := neg_le_abs _
        _ ≤ ‖inner ℂ (w.val k) (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • g.val k)‖ := Complex.abs_re_le_norm _
        _ ≤ ‖w.val k‖ * ‖((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • g.val k‖ := norm_inner_le_norm (𝕜 := ℂ) _ _
        _ = Real.sqrt (eigenvalue k) * ‖w.val k‖ * ‖g.val k‖ := by
            rw [norm_smul, Complex.norm_real, Real.norm_eq_abs, abs_of_nonneg (Real.sqrt_nonneg _)]; ring
    · push Not at hm
      split_ifs
      · rw [hg k hm, smul_zero, inner_zero_right, Complex.zero_re, neg_zero]
        exact mul_nonneg (mul_nonneg (Real.sqrt_nonneg _) (norm_nonneg _)) (norm_nonneg _)
      · rw [neg_zero]; exact mul_nonneg (mul_nonneg (Real.sqrt_nonneg _) (norm_nonneg _)) (norm_nonneg _)
  have hrhs : Real.sqrt (∑' k, a k ^ 2) * Real.sqrt (∑' k, b k ^ 2) = sobolevNorm 1 (hiProj (2 * N) w) * ‖g‖ := by
    have h1 : ∑' k, a k ^ 2 = sobolevSq 1 (hiProj (2 * N) w) := by rw [hsa_eq]; rfl
    have h2 : ∑' k, b k ^ 2 = ‖g‖ ^ 2 := (vel_norm_sq g).symm
    rw [h1, h2, Real.sqrt_sq (norm_nonneg g)]; rfl
  exact le_trans hle (by rw [← hrhs]; exact hcs.2)

/-- General `coneNonlin` bound for `η^2 ≤ 4`: `coneNonlin N η w g ≤ 4 * sobolevNorm 1 w * ‖g‖`. -/
lemma coneNonlin_le_H1 {N : ℕ} {η : ℝ} (hη : η ^ 2 ≤ 4) {w : Velocity} (hw : HasSobolev 1 w) (g : Velocity) :
    coneNonlin N η w g ≤ 4 * sobolevNorm 1 w * ‖g‖ := by
  unfold coneNonlin
  let a : Mode → ℝ := fun k => Real.sqrt (eigenvalue k) * ‖w.val k‖
  let b : Mode → ℝ := fun k => ‖g.val k‖
  have hsa_eq : (fun k => a k ^ 2) = fun k => eigenvalue k ^ (1 : ℝ) * ‖w.val k‖ ^ 2 := by
    ext k; dsimp [a]; rw [mul_pow, Real.sq_sqrt (eigenvalue_nonneg k), Real.rpow_one]
  have hsa : Summable (fun k => a k ^ 2) := by rw [hsa_eq]; exact hw
  have hcs := tsum_mul_le_sqrt_tsum_sq (fun k => mul_nonneg (Real.sqrt_nonneg _) (norm_nonneg _))
    (fun k => norm_nonneg _) hsa (vel_summable_norm_sq g)
  have h1 := summable_cone_inner_ite hw g (fun k => (N : ℝ) < eigenvalue k)
  have h2 := summable_cone_inner_ite hw g (fun k => eigenvalue k ≤ (N : ℝ))
  rw [← tsum_neg, ← tsum_mul_left, ← h1.neg.tsum_add (h2.mul_left (η ^ 2))]
  have hle : (∑' k : Mode,
      (-(if (N : ℝ) < eigenvalue k then
          (inner ℂ (w.val k) (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • g.val k)).re else 0) +
       η ^ 2 * (if eigenvalue k ≤ (N : ℝ) then
          (inner ℂ (w.val k) (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • g.val k)).re else 0))) ≤
      ∑' k : Mode, 4 * (a k * b k) := by
    refine Summable.tsum_le_tsum (fun k => ?_) (h1.neg.add (h2.mul_left (η ^ 2))) (hcs.1.mul_left 4)
    have hpt : |(inner ℂ (w.val k) (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • g.val k)).re| ≤ a k * b k := by
      dsimp [a, b]
      calc |(inner ℂ (w.val k) (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • g.val k)).re|
          ≤ ‖inner ℂ (w.val k) (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • g.val k)‖ := Complex.abs_re_le_norm _
        _ ≤ ‖w.val k‖ * ‖((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • g.val k‖ := norm_inner_le_norm (𝕜 := ℂ) _ _
        _ = Real.sqrt (eigenvalue k) * ‖w.val k‖ * ‖g.val k‖ := by
            rw [norm_smul, Complex.norm_real, Real.norm_eq_abs, abs_of_nonneg (Real.sqrt_nonneg _)]; ring
    have hab_nn : 0 ≤ a k * b k := mul_nonneg (mul_nonneg (Real.sqrt_nonneg _) (norm_nonneg _)) (norm_nonneg _)
    by_cases hk : eigenvalue k ≤ (N : ℝ)
    · rw [if_neg (not_lt.mpr hk), if_pos hk, neg_zero, zero_add]
      calc η ^ 2 * (inner ℂ (w.val k) (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • g.val k)).re
          ≤ η ^ 2 * (a k * b k) := mul_le_mul_of_nonneg_left (le_trans (le_abs_self _) hpt) (sq_nonneg η)
        _ ≤ 4 * (a k * b k) := mul_le_mul_of_nonneg_right hη hab_nn
    · rw [if_pos (lt_of_not_ge hk), if_neg hk, mul_zero, add_zero]
      have hneg := le_trans (neg_le_abs _) hpt
      linarith
  rw [tsum_mul_left] at hle
  have hrhs : Real.sqrt (∑' k, a k ^ 2) * Real.sqrt (∑' k, b k ^ 2) = sobolevNorm 1 w * ‖g‖ := by
    have h1 : ∑' k, a k ^ 2 = sobolevSq 1 w := by rw [hsa_eq]; rfl
    have h2 : ∑' k, b k ^ 2 = ‖g‖ ^ 2 := (vel_norm_sq g).symm
    rw [h1, h2, Real.sqrt_sq (norm_nonneg g)]; rfl
  calc _ ≤ 4 * (∑' k, a k * b k) := hle
    _ ≤ 4 * (sobolevNorm 1 w * ‖g‖) := mul_le_mul_of_nonneg_left (by rw [← hrhs]; exact hcs.2) (by norm_num)
    _ = 4 * sobolevNorm 1 w * ‖g‖ := by ring

/-- `L²` `coneNonlin` bound for `g = invSqrtScale B` when `η^2 ≤ 4`: `coneNonlin N η w (invSqrtScale B) ≤ 4 * ‖w‖ * ‖B‖`. -/
lemma coneNonlin_invSqrtScale_le_L2 {N : ℕ} {η : ℝ} (hη : η ^ 2 ≤ 4) {w : Velocity}
    (hw : HasSobolev 1 w) (B : Velocity) :
    coneNonlin N η w (invSqrtScale B) ≤ 4 * ‖w‖ * ‖B‖ := by
  unfold coneNonlin
  let a : Mode → ℝ := fun k => ‖w.val k‖
  let b : Mode → ℝ := fun k => ‖B.val k‖
  have hcs := tsum_mul_le_sqrt_tsum_sq (fun _ => norm_nonneg _) (fun _ => norm_nonneg _)
    (vel_summable_norm_sq w) (vel_summable_norm_sq B)
  have h1 := summable_cone_inner_ite hw (invSqrtScale B) (fun k => (N : ℝ) < eigenvalue k)
  have h2 := summable_cone_inner_ite hw (invSqrtScale B) (fun k => eigenvalue k ≤ (N : ℝ))
  rw [← tsum_neg, ← tsum_mul_left, ← h1.neg.tsum_add (h2.mul_left (η ^ 2))]
  have hle : (∑' k : Mode,
      (-(if (N : ℝ) < eigenvalue k then
          (inner ℂ (w.val k) (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • (invSqrtScale B).val k)).re else 0) +
       η ^ 2 * (if eigenvalue k ≤ (N : ℝ) then
          (inner ℂ (w.val k) (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • (invSqrtScale B).val k)).re else 0))) ≤
      ∑' k : Mode, 4 * (a k * b k) := by
    refine Summable.tsum_le_tsum (fun k => ?_) (h1.neg.add (h2.mul_left (η ^ 2))) (hcs.1.mul_left 4)
    rw [sqrt_smul_invSqrtScale]
    have hpt : |(inner ℂ (w.val k) (B.val k)).re| ≤ a k * b k := by
      dsimp [a, b]
      exact le_trans (Complex.abs_re_le_norm _) (norm_inner_le_norm (𝕜 := ℂ) _ _)
    have hab_nn : 0 ≤ a k * b k := mul_nonneg (norm_nonneg _) (norm_nonneg _)
    by_cases hk : eigenvalue k ≤ (N : ℝ)
    · rw [if_neg (not_lt.mpr hk), if_pos hk, neg_zero, zero_add]
      calc η ^ 2 * (inner ℂ (w.val k) (B.val k)).re
          ≤ η ^ 2 * (a k * b k) := mul_le_mul_of_nonneg_left (le_trans (le_abs_self _) hpt) (sq_nonneg η)
        _ ≤ 4 * (a k * b k) := mul_le_mul_of_nonneg_right hη hab_nn
    · rw [if_pos (lt_of_not_ge hk), if_neg hk, mul_zero, add_zero]
      have hneg := le_trans (neg_le_abs _) hpt
      linarith
  rw [tsum_mul_left] at hle
  have hrhs : Real.sqrt (∑' k, a k ^ 2) * Real.sqrt (∑' k, b k ^ 2) = ‖w‖ * ‖B‖ := by
    have h1 : ∑' k, a k ^ 2 = ‖w‖ ^ 2 := (vel_norm_sq w).symm
    have h2 : ∑' k, b k ^ 2 = ‖B‖ ^ 2 := (vel_norm_sq B).symm
    rw [h1, h2, Real.sqrt_sq (norm_nonneg w), Real.sqrt_sq (norm_nonneg B)]
  calc _ ≤ 4 * (∑' k, a k * b k) := hle
    _ ≤ 4 * (‖w‖ * ‖B‖) := mul_le_mul_of_nonneg_left (by rw [← hrhs]; exact hcs.2) (by norm_num)
    _ = 4 * ‖w‖ * ‖B‖ := by ring

/-! ### Section 3: Auxiliary Projections `tildeA`, `tildeH`, and `ω`-Weighted `weightedSobolevProj` -/

lemma maskProj_mem_sobolevBall {P : Mode → Prop} [DecidablePred P] (hSymm : ∀ k, P (-k) ↔ P k)
    {s R : ℝ} {u : Velocity} (hu : u ∈ sobolevBall s R) :
    maskProj P hSymm u ∈ sobolevBall s R := by
  rw [sobolevBall_iff_finset] at hu ⊢
  intro F
  calc ∑ k ∈ F, eigenvalue k ^ s * ‖(maskProj P hSymm u).val k‖ ^ 2
      ≤ ∑ k ∈ F, eigenvalue k ^ s * ‖u.val k‖ ^ 2 := by
        apply Finset.sum_le_sum; intro k _
        have hval : (maskProj P hSymm u).val k = if P k then u.val k else 0 := rfl
        rw [hval]; split_ifs
        · exact le_rfl
        · rw [norm_zero, zero_pow two_ne_zero, mul_zero]
          exact mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg k) s) (sq_nonneg _)
    _ ≤ R ^ 2 := hu F

lemma norm_le_of_mem_sobolevBall {s R : ℝ} (hs : 0 ≤ s) (hR : 0 ≤ R)
    {u : Velocity} (hu : u ∈ sobolevBall s R) : ‖u‖ ≤ R := by
  have hsq : ‖u‖ ^ 2 ≤ R ^ 2 := le_trans (norm_sq_le_sobolevSq hs hu.1) hu.2
  nlinarith [norm_nonneg u]

lemma sobolevNorm_le_of_mem_sobolevBall {s R : ℝ} (hR : 0 ≤ R)
    {u : Velocity} (hu : u ∈ sobolevBall s R) : sobolevNorm s u ≤ R := by
  unfold sobolevNorm
  calc Real.sqrt (sobolevSq s u) ≤ Real.sqrt (R ^ 2) := Real.sqrt_le_sqrt hu.2
    _ = R := Real.sqrt_sq hR

/-- Low-frequency projected advection velocity `ã(u) = P_{K₀}(Π_{H^3(R)}(P_{K₀} u))`. -/
def tildeA (K₀ : ℕ) (R : ℝ) (u : Velocity) : Velocity :=
  cutLowProj K₀ (sobolevProj 3 R (cutLowProj K₀ u))

lemma tildeA_mem_sobolevBall (K₀ : ℕ) (R : ℝ) (u : Velocity) :
    tildeA K₀ R u ∈ sobolevBall 3 R :=
  maskProj_mem_sobolevBall _ (sobolevProj_mem 3 R _)

lemma tildeA_supp (K₀ : ℕ) (R : ℝ) (u : Velocity) {k : Mode} (hk : ((K₀ : ℝ) ^ 2) < eigenvalue k) :
    (tildeA K₀ R u).val k = 0 := by
  change (if eigenvalue k ≤ ((K₀ : ℝ) ^ 2) then _ else 0) = 0
  rw [if_neg (not_le.mpr hk)]

lemma tildeA_eq_on_ball (K₀ : ℕ) (R : ℝ) {u : Velocity} (hu : u ∈ sobolevBall 3 R) :
    tildeA K₀ R u = cutLowProj K₀ u := by
  unfold tildeA cutLowProj
  rw [sobolevProj_eq_self 3 R (maskProj_mem_sobolevBall _ hu)]
  exact maskProj_idem _ _ u

lemma tildeA_norm_sub_le (K₀ : ℕ) (R : ℝ) (u₁ u₂ : Velocity) :
    ‖tildeA K₀ R u₁ - tildeA K₀ R u₂‖ ≤ ‖cutLowProj K₀ (u₁ - u₂)‖ := by
  unfold tildeA
  rw [← map_sub (cutLowProj K₀)]
  calc ‖cutLowProj K₀ (sobolevProj 3 R (cutLowProj K₀ u₁) - sobolevProj 3 R (cutLowProj K₀ u₂))‖
      ≤ ‖sobolevProj 3 R (cutLowProj K₀ u₁) - sobolevProj 3 R (cutLowProj K₀ u₂)‖ :=
        maskProj_norm_le _ _ _
    _ ≤ ‖cutLowProj K₀ u₁ - cutLowProj K₀ u₂‖ := by
        have h := (sobolevProj_lipschitz 3 R).dist_le_mul (cutLowProj K₀ u₁) (cutLowProj K₀ u₂)
        rwa [NNReal.coe_one, one_mul, dist_eq_norm, dist_eq_norm] at h
    _ = ‖cutLowProj K₀ (u₁ - u₂)‖ := by rw [← map_sub]

lemma tildeA_l1_sub_le (K₀ : ℕ) (R : ℝ) (u₁ u₂ : Velocity) :
    Summable (fun k => ‖(tildeA K₀ R u₁ - tildeA K₀ R u₂).val k‖) ∧
      l1Norm (tildeA K₀ R u₁ - tildeA K₀ R u₂) ≤ (2 * (K₀ : ℝ) + 1) * ‖cutLowProj K₀ (u₁ - u₂)‖ := by
  have hid : cutLowProj K₀ (tildeA K₀ R u₁ - tildeA K₀ R u₂) = tildeA K₀ R u₁ - tildeA K₀ R u₂ := by
    unfold tildeA cutLowProj
    rw [map_sub, maskProj_idem, maskProj_idem]
  have h := l1Norm_cutLowProj_le K₀ (tildeA K₀ R u₁ - tildeA K₀ R u₂)
  rw [hid] at h
  refine ⟨h.1, le_trans h.2 (mul_le_mul_of_nonneg_left (tildeA_norm_sub_le K₀ R u₁ u₂) (by positivity))⟩

lemma tildeA_l1_le (K₀ : ℕ) {R : ℝ} (hR : 0 ≤ R) (u : Velocity) :
    Summable (fun k => ‖(tildeA K₀ R u).val k‖) ∧ l1Norm (tildeA K₀ R u) ≤ latConst 3 * R := by
  have hm := tildeA_mem_sobolevBall K₀ R u
  have h := summable_l1_of_hasSobolev (by norm_num : (1 : ℝ) < 3) hm.1
  exact ⟨h.1, le_trans h.2 (mul_le_mul_of_nonneg_left (sobolevNorm_le_of_mem_sobolevBall hR hm) (latConst_nonneg 3))⟩

/-- High-frequency projected velocity `h̃(u) = Q_{2N}(Π_{H^3(R)}(Q_{2N} u))` (1-Lip in `Q_{2N}` norm!). -/
def tildeH (M : ℕ) (R : ℝ) (u : Velocity) : Velocity :=
  hiProj M (sobolevProj 3 R (hiProj M u))

lemma tildeH_mem_sobolevBall (M : ℕ) (R : ℝ) (u : Velocity) :
    tildeH M R u ∈ sobolevBall 3 R :=
  maskProj_mem_sobolevBall _ (sobolevProj_mem 3 R _)

lemma tildeH_eq_on_ball (M : ℕ) (R : ℝ) {u : Velocity} (hu : u ∈ sobolevBall 3 R) :
    tildeH M R u = hiProj M u := by
  unfold tildeH hiProj
  rw [sobolevProj_eq_self 3 R (maskProj_mem_sobolevBall _ hu)]
  exact maskProj_idem _ _ u

lemma tildeH_norm_sub_le (M : ℕ) (R : ℝ) (u₁ u₂ : Velocity) :
    ‖tildeH M R u₁ - tildeH M R u₂‖ ≤ ‖hiProj M (u₁ - u₂)‖ := by
  unfold tildeH
  rw [← map_sub]
  calc ‖hiProj M (sobolevProj 3 R (hiProj M u₁) - sobolevProj 3 R (hiProj M u₂))‖
      ≤ ‖sobolevProj 3 R (hiProj M u₁) - sobolevProj 3 R (hiProj M u₂)‖ := maskProj_norm_le _ _ _
    _ ≤ ‖hiProj M u₁ - hiProj M u₂‖ := by
        have h := (sobolevProj_lipschitz 3 R).dist_le_mul (hiProj M u₁) (hiProj M u₂)
        rwa [NNReal.coe_one, one_mul, dist_eq_norm, dist_eq_norm] at h
    _ = ‖hiProj M (u₁ - u₂)‖ := by rw [← map_sub]

/-- Diagonal `√ω`-scaling on a finite symmetric mode set `S` (zero outside `S`). -/
def finWeightScale (S : Finset Mode) (w : Mode → ℝ) (hSymm : ∀ k, -k ∈ S ↔ k ∈ S)
    (hw_symm : ∀ k, w (-k) = w k) (u : Velocity) : Velocity :=
  mkVelocity
    (fun k => if k ∈ S then ((w k : ℝ) : ℂ) • u.val k else 0)
    (summable_of_ne_finset_zero (s := S) fun k hk => by rw [if_neg hk, norm_zero, zero_pow two_ne_zero])
    (by
      split_ifs
      · simp [u.prop.1]
      · rfl)
    (fun k j => by
      by_cases hk : k ∈ S
      · rw [if_pos ((hSymm k).mpr hk), if_pos hk]
        change (w (-k) : ℂ) * u.val (-k) j = star ((w k : ℂ) * u.val k j)
        rw [hw_symm k, u.prop.2.1 k j, star_mul']
        simp only [Complex.star_def, Complex.conj_ofReal, mul_comm]
      · rw [if_neg (fun h => hk ((hSymm k).mp h)), if_neg hk]; simp)
    (fun k => by
      split_ifs
      · unfold modeDot
        have h0 := u.prop.2.2 k; unfold modeDot at h0
        change (k.1 : ℂ) * ((w k : ℂ) * u.val k 0) + (k.2 : ℂ) * ((w k : ℂ) * u.val k 1) = 0
        calc (k.1 : ℂ) * ((w k : ℂ) * u.val k 0) + (k.2 : ℂ) * ((w k : ℂ) * u.val k 1)
            = (w k : ℂ) * ((k.1 : ℂ) * u.val k 0 + (k.2 : ℂ) * u.val k 1) := by ring
          _ = 0 := by rw [h0, mul_zero]
      · simp [modeDot])

lemma finWeightScale_norm_sq (S : Finset Mode) (w : Mode → ℝ) (hSymm : ∀ k, -k ∈ S ↔ k ∈ S)
    (hw_symm : ∀ k, w (-k) = w k) (u : Velocity) :
    ‖finWeightScale S w hSymm hw_symm u‖ ^ 2 = ∑ k ∈ S, (w k) ^ 2 * ‖u.val k‖ ^ 2 := by
  rw [vel_norm_sq, tsum_eq_sum (s := S) (fun k hk => by
    change ‖if k ∈ S then _ else (0 : FourierVector)‖ ^ 2 = 0
    rw [if_neg hk, norm_zero, zero_pow two_ne_zero])]
  refine Finset.sum_congr rfl fun k hk => ?_
  change ‖if k ∈ S then ((w k : ℝ) : ℂ) • u.val k else 0‖ ^ 2 = _
  rw [if_pos hk, norm_smul, Complex.norm_real, Real.norm_eq_abs, mul_pow, sq_abs]

lemma finWeightScale_sub (S : Finset Mode) (w : Mode → ℝ) (hSymm : ∀ k, -k ∈ S ↔ k ∈ S)
    (hw_symm : ∀ k, w (-k) = w k) (u₁ u₂ : Velocity) :
    finWeightScale S w hSymm hw_symm (u₁ - u₂) =
      finWeightScale S w hSymm hw_symm u₁ - finWeightScale S w hSymm hw_symm u₂ :=
  vel_ext_mode fun k => by
    change (if k ∈ S then ((w k : ℝ) : ℂ) • (u₁.val k - u₂.val k) else 0) =
      (if k ∈ S then ((w k : ℝ) : ℂ) • u₁.val k else 0) -
      (if k ∈ S then ((w k : ℝ) : ℂ) • u₂.val k else 0)
    split_ifs
    · exact smul_sub _ _ _
    · simp

/-- Transformed closed convex Sobolev ball `C_W` in standard `Velocity` for `ω`-weighted projection. -/
def weightedBallSet (S : Finset Mode) (ω : Mode → ℝ) (R : ℝ) : Set Velocity :=
  {v : Velocity | (∀ k, k ∉ S → v.val k = 0) ∧
    ∑ k ∈ S, (eigenvalue k ^ (3 : ℝ) / ω k) * ‖v.val k‖ ^ 2 ≤ R ^ 2}

lemma nonempty_weightedBallSet (S : Finset Mode) (ω : Mode → ℝ) (R : ℝ) :
    (weightedBallSet S ω R).Nonempty :=
  ⟨0, fun _ _ => rfl, by simp [sq_nonneg]⟩

lemma isClosed_weightedBallSet (S : Finset Mode) (ω : Mode → ℝ) (R : ℝ) :
    IsClosed (weightedBallSet S ω R) := by
  have heq : weightedBallSet S ω R =
      (⋂ k ∈ {k : Mode | k ∉ S}, {v : Velocity | v.val k = 0}) ∩
      {v : Velocity | ∑ k ∈ S, (eigenvalue k ^ (3 : ℝ) / ω k) * ‖v.val k‖ ^ 2 ≤ R ^ 2} := by
    ext v; simp [weightedBallSet]
  rw [heq]
  refine IsClosed.inter (isClosed_biInter fun k _ => isClosed_eq ((continuous_fourier_eval k).comp continuous_subtype_val) continuous_const) ?_
  refine isClosed_le ?_ continuous_const
  refine continuous_finsetSum S fun k _ => continuous_const.mul ?_
  exact (((continuous_fourier_eval k).comp continuous_subtype_val).norm).pow 2

lemma convex_weightedBallSet (S : Finset Mode) (ω : Mode → ℝ) (hω_pos : ∀ k ∈ S, 0 < ω k) (R : ℝ) :
    Convex ℝ (weightedBallSet S ω R) := by
  intro u hu v hv a b ha hb hab
  refine ⟨fun k hk => ?_, ?_⟩
  · change a • u.val k + b • v.val k = 0
    rw [hu.1 k hk, hv.1 k hk, smul_zero, smul_zero, add_zero]
  · have hpt : ∀ k : Mode, ‖(a • u + b • v).val k‖ ^ 2 ≤ a * ‖u.val k‖ ^ 2 + b * ‖v.val k‖ ^ 2 := by
      intro k
      have htri : ‖(a • u + b • v).val k‖ ≤ a * ‖u.val k‖ + b * ‖v.val k‖ := by
        change ‖a • u.val k + b • v.val k‖ ≤ a * ‖u.val k‖ + b * ‖v.val k‖
        calc ‖a • u.val k + b • v.val k‖
            ≤ ‖a • u.val k‖ + ‖b • v.val k‖ := norm_add_le _ _
          _ = |a| * ‖u.val k‖ + |b| * ‖v.val k‖ := by rw [norm_smul, norm_smul, Real.norm_eq_abs, Real.norm_eq_abs]
          _ = a * ‖u.val k‖ + b * ‖v.val k‖ := by rw [abs_of_nonneg ha, abs_of_nonneg hb]
      have hconv_sq : (a * ‖u.val k‖ + b * ‖v.val k‖) ^ 2 ≤ a * ‖u.val k‖ ^ 2 + b * ‖v.val k‖ ^ 2 := by
        have : a * ‖u.val k‖ ^ 2 + b * ‖v.val k‖ ^ 2 - (a * ‖u.val k‖ + b * ‖v.val k‖) ^ 2 =
            a * b * (‖u.val k‖ - ‖v.val k‖) ^ 2 := by
          have ha1 : a = 1 - b := by linarith
          rw [ha1]; ring
        nlinarith [mul_nonneg ha hb, sq_nonneg (‖u.val k‖ - ‖v.val k‖)]
      nlinarith [norm_nonneg ((a • u + b • v).val k)]
    calc ∑ k ∈ S, (eigenvalue k ^ (3 : ℝ) / ω k) * ‖(a • u + b • v).val k‖ ^ 2
        ≤ ∑ k ∈ S, (eigenvalue k ^ (3 : ℝ) / ω k) * (a * ‖u.val k‖ ^ 2 + b * ‖v.val k‖ ^ 2) :=
          Finset.sum_le_sum fun k hk => mul_le_mul_of_nonneg_left (hpt k)
            (div_nonneg (Real.rpow_nonneg (eigenvalue_nonneg k) _) (le_of_lt (hω_pos k hk)))
      _ = a * (∑ k ∈ S, (eigenvalue k ^ (3 : ℝ) / ω k) * ‖u.val k‖ ^ 2) +
          b * (∑ k ∈ S, (eigenvalue k ^ (3 : ℝ) / ω k) * ‖v.val k‖ ^ 2) := by
          simp_rw [mul_add, Finset.sum_add_distrib, Finset.mul_sum]
          congr 1 <;> (refine Finset.sum_congr rfl fun k _ => by ring)
      _ ≤ a * R ^ 2 + b * R ^ 2 :=
          add_le_add (mul_le_mul_of_nonneg_left hu.2 ha) (mul_le_mul_of_nonneg_left hv.2 hb)
      _ = R ^ 2 := by rw [← add_mul, hab, one_mul]

/-- `ω`-weighted metric projection onto `sobolevBall 3 R` on finite mode set `S`,
constructed via `W⁻¹ ∘ hilbertProj C_W ∘ W` in standard `Velocity` (diamond-free!). -/
def weightedSobolevProj (S : Finset Mode) (ω : Mode → ℝ)
    (hSymm : ∀ k, -k ∈ S ↔ k ∈ S) (hω_symm : ∀ k, ω (-k) = ω k)
    (hω_pos : ∀ k ∈ S, 0 < ω k) (R : ℝ) (u : Velocity) : Velocity :=
  let Wu := finWeightScale S (fun k => Real.sqrt (ω k)) hSymm (fun k => by rw [hω_symm]) u
  let v := hilbertProj (weightedBallSet S ω R) (nonempty_weightedBallSet S ω R)
    (isClosed_weightedBallSet S ω R) (convex_weightedBallSet S ω hω_pos R) Wu
  finWeightScale S (fun k => (Real.sqrt (ω k))⁻¹) hSymm (fun k => by rw [hω_symm]) v

lemma weightedSobolevProj_supp (S : Finset Mode) (ω : Mode → ℝ)
    (hSymm : ∀ k, -k ∈ S ↔ k ∈ S) (hω_symm : ∀ k, ω (-k) = ω k)
    (hω_pos : ∀ k ∈ S, 0 < ω k) (R : ℝ) (u : Velocity) {k : Mode} (hk : k ∉ S) :
    (weightedSobolevProj S ω hSymm hω_symm hω_pos R u).val k = 0 := by
  unfold weightedSobolevProj
  change (if k ∈ S then _ else 0) = 0
  rw [if_neg hk]

lemma weightedSobolevProj_mem_sobolevBall (S : Finset Mode) (ω : Mode → ℝ)
    (hSymm : ∀ k, -k ∈ S ↔ k ∈ S) (hω_symm : ∀ k, ω (-k) = ω k)
    (hω_pos : ∀ k ∈ S, 0 < ω k) (R : ℝ) (u : Velocity) :
    weightedSobolevProj S ω hSymm hω_symm hω_pos R u ∈ sobolevBall 3 R := by
  let Wu := finWeightScale S (fun k => Real.sqrt (ω k)) hSymm (fun k => by rw [hω_symm]) u
  let v := hilbertProj (weightedBallSet S ω R) (nonempty_weightedBallSet S ω R)
    (isClosed_weightedBallSet S ω R) (convex_weightedBallSet S ω hω_pos R) Wu
  have hv : v ∈ weightedBallSet S ω R := hilbertProj_mem _ _ _ _ Wu
  rw [sobolevBall_iff_finset]
  intro F
  have hsum_le : ∑ k ∈ F, eigenvalue k ^ (3 : ℝ) * ‖(weightedSobolevProj S ω hSymm hω_symm hω_pos R u).val k‖ ^ 2 ≤
      ∑ k ∈ S, (eigenvalue k ^ (3 : ℝ) / ω k) * ‖v.val k‖ ^ 2 := by
    have hsplit : ∑ k ∈ F, eigenvalue k ^ (3 : ℝ) * ‖(weightedSobolevProj S ω hSymm hω_symm hω_pos R u).val k‖ ^ 2 =
        ∑ k ∈ F ∩ S, eigenvalue k ^ (3 : ℝ) * ‖(weightedSobolevProj S ω hSymm hω_symm hω_pos R u).val k‖ ^ 2 := by
      symm; refine Finset.sum_subset Finset.inter_subset_left fun k _ hk => ?_
      have hnot : k ∉ S := fun h => hk (Finset.mem_inter.mpr ⟨‹_›, h⟩)
      rw [weightedSobolevProj_supp S ω hSymm hω_symm hω_pos R u hnot, norm_zero, zero_pow two_ne_zero, mul_zero]
    rw [hsplit]
    have hpt : ∀ k ∈ F ∩ S,
        eigenvalue k ^ (3 : ℝ) * ‖(weightedSobolevProj S ω hSymm hω_symm hω_pos R u).val k‖ ^ 2 =
        (eigenvalue k ^ (3 : ℝ) / ω k) * ‖v.val k‖ ^ 2 := by
      intro k hk
      have hkS : k ∈ S := (Finset.mem_inter.mp hk).2
      have hval : (weightedSobolevProj S ω hSymm hω_symm hω_pos R u).val k =
          (((Real.sqrt (ω k))⁻¹ : ℝ) : ℂ) • v.val k := by
        unfold weightedSobolevProj
        change (if k ∈ S then (((Real.sqrt (ω k))⁻¹ : ℝ) : ℂ) • v.val k else 0) = _
        rw [if_pos hkS]
      rw [hval, norm_smul, Complex.norm_real, Real.norm_eq_abs, mul_pow, sq_abs,
        inv_pow, Real.sq_sqrt (le_of_lt (hω_pos k hkS))]
      ring
    rw [Finset.sum_congr rfl hpt]
    exact Finset.sum_le_sum_of_subset_of_nonneg Finset.inter_subset_right fun k hk _ =>
      mul_nonneg (div_nonneg (Real.rpow_nonneg (eigenvalue_nonneg k) _) (le_of_lt (hω_pos k hk))) (sq_nonneg _)
  exact le_trans hsum_le hv.2

lemma weightedSobolevProj_eq_on_ball (S : Finset Mode) (ω : Mode → ℝ)
    (hSymm : ∀ k, -k ∈ S ↔ k ∈ S) (hω_symm : ∀ k, ω (-k) = ω k)
    (hω_pos : ∀ k ∈ S, 0 < ω k) (R : ℝ) {u : Velocity} (hu : u ∈ sobolevBall 3 R) :
    ∀ k : Mode, (weightedSobolevProj S ω hSymm hω_symm hω_pos R u).val k =
      if k ∈ S then u.val k else 0 := by
  let Wu := finWeightScale S (fun k => Real.sqrt (ω k)) hSymm (fun k => by rw [hω_symm]) u
  have hWu_mem : Wu ∈ weightedBallSet S ω R := by
    refine ⟨fun k hk => ?_, ?_⟩
    · change (if k ∈ S then _ else 0) = 0; rw [if_neg hk]
    · have hpt : ∀ k ∈ S, (eigenvalue k ^ (3 : ℝ) / ω k) * ‖Wu.val k‖ ^ 2 =
          eigenvalue k ^ (3 : ℝ) * ‖u.val k‖ ^ 2 := by
        intro k hk
        have hval : Wu.val k = ((Real.sqrt (ω k) : ℝ) : ℂ) • u.val k := by
          change (if k ∈ S then _ else 0) = _; rw [if_pos hk]
        rw [hval, norm_smul, Complex.norm_real, Real.norm_eq_abs, mul_pow, sq_abs,
          Real.sq_sqrt (le_of_lt (hω_pos k hk))]
        have hne : ω k ≠ 0 := ne_of_gt (hω_pos k hk)
        field_simp
      rw [Finset.sum_congr rfl hpt]
      exact (sobolevBall_iff_finset 3 R u).mp hu S
  have hproj : hilbertProj (weightedBallSet S ω R) (nonempty_weightedBallSet S ω R)
      (isClosed_weightedBallSet S ω R) (convex_weightedBallSet S ω hω_pos R) Wu = Wu :=
    hilbertProj_eq_self _ _ _ _ hWu_mem
  intro k
  unfold weightedSobolevProj
  dsimp only
  rw [show hilbertProj (weightedBallSet S ω R) (nonempty_weightedBallSet S ω R)
      (isClosed_weightedBallSet S ω R) (convex_weightedBallSet S ω hω_pos R)
      (finWeightScale S (fun k => Real.sqrt (ω k)) hSymm (fun k => by rw [hω_symm]) u) = Wu from hproj]
  change (if k ∈ S then (((Real.sqrt (ω k))⁻¹ : ℝ) : ℂ) • Wu.val k else 0) = if k ∈ S then u.val k else 0
  by_cases hk : k ∈ S
  · rw [if_pos hk, if_pos hk]
    have hval : Wu.val k = ((Real.sqrt (ω k) : ℝ) : ℂ) • u.val k := by
      change (if k ∈ S then _ else 0) = _; rw [if_pos hk]
    rw [hval, smul_smul]
    have hne : Real.sqrt (ω k) ≠ 0 := ne_of_gt (Real.sqrt_pos.mpr (hω_pos k hk))
    have h1 : (((Real.sqrt (ω k))⁻¹ : ℝ) : ℂ) * ((Real.sqrt (ω k) : ℝ) : ℂ) = 1 := by
      exact_mod_cast inv_mul_cancel₀ hne
    rw [h1, one_smul]
  · rw [if_neg hk, if_neg hk]

/-- KEY PROPERTY: `weightedSobolevProj` is 1-Lipschitz in the `ω`-weighted norm! -/
lemma weightedSobolevProj_weighted_lip (S : Finset Mode) (ω : Mode → ℝ)
    (hSymm : ∀ k, -k ∈ S ↔ k ∈ S) (hω_symm : ∀ k, ω (-k) = ω k)
    (hω_pos : ∀ k ∈ S, 0 < ω k) (R : ℝ) (u₁ u₂ : Velocity) :
    ∑ k ∈ S, ω k * ‖(weightedSobolevProj S ω hSymm hω_symm hω_pos R u₁ -
        weightedSobolevProj S ω hSymm hω_symm hω_pos R u₂).val k‖ ^ 2 ≤
      ∑ k ∈ S, ω k * ‖(u₁ - u₂).val k‖ ^ 2 := by
  let W := finWeightScale S (fun k => Real.sqrt (ω k)) hSymm (fun k => by rw [hω_symm])
  let v₁ := hilbertProj (weightedBallSet S ω R) (nonempty_weightedBallSet S ω R)
    (isClosed_weightedBallSet S ω R) (convex_weightedBallSet S ω hω_pos R) (W u₁)
  let v₂ := hilbertProj (weightedBallSet S ω R) (nonempty_weightedBallSet S ω R)
    (isClosed_weightedBallSet S ω R) (convex_weightedBallSet S ω hω_pos R) (W u₂)
  have h1 : W (weightedSobolevProj S ω hSymm hω_symm hω_pos R u₁) = v₁ := by
    have hv₁ := hilbertProj_mem (weightedBallSet S ω R) (nonempty_weightedBallSet S ω R)
      (isClosed_weightedBallSet S ω R) (convex_weightedBallSet S ω hω_pos R) (W u₁)
    refine vel_ext_mode fun k => ?_
    change (if k ∈ S then ((Real.sqrt (ω k) : ℝ) : ℂ) •
      (if k ∈ S then (((Real.sqrt (ω k))⁻¹ : ℝ) : ℂ) • v₁.val k else 0) else 0) = v₁.val k
    by_cases hk : k ∈ S
    · rw [if_pos hk, if_pos hk, smul_smul]
      have hne : Real.sqrt (ω k) ≠ 0 := ne_of_gt (Real.sqrt_pos.mpr (hω_pos k hk))
      have hcan : ((Real.sqrt (ω k) : ℝ) : ℂ) * (((Real.sqrt (ω k))⁻¹ : ℝ) : ℂ) = 1 := by
        exact_mod_cast mul_inv_cancel₀ hne
      rw [hcan, one_smul]
    · rw [if_neg hk]; exact (hv₁.1 k hk).symm
  have h2 : W (weightedSobolevProj S ω hSymm hω_symm hω_pos R u₂) = v₂ := by
    have hv₂ := hilbertProj_mem (weightedBallSet S ω R) (nonempty_weightedBallSet S ω R)
      (isClosed_weightedBallSet S ω R) (convex_weightedBallSet S ω hω_pos R) (W u₂)
    refine vel_ext_mode fun k => ?_
    change (if k ∈ S then ((Real.sqrt (ω k) : ℝ) : ℂ) •
      (if k ∈ S then (((Real.sqrt (ω k))⁻¹ : ℝ) : ℂ) • v₂.val k else 0) else 0) = v₂.val k
    by_cases hk : k ∈ S
    · rw [if_pos hk, if_pos hk, smul_smul]
      have hne : Real.sqrt (ω k) ≠ 0 := ne_of_gt (Real.sqrt_pos.mpr (hω_pos k hk))
      have hcan : ((Real.sqrt (ω k) : ℝ) : ℂ) * (((Real.sqrt (ω k))⁻¹ : ℝ) : ℂ) = 1 := by
        exact_mod_cast mul_inv_cancel₀ hne
      rw [hcan, one_smul]
    · rw [if_neg hk]; exact (hv₂.1 k hk).symm
  have hlip := (hilbertProj_lipschitz (weightedBallSet S ω R) (nonempty_weightedBallSet S ω R)
    (isClosed_weightedBallSet S ω R) (convex_weightedBallSet S ω hω_pos R)).dist_le_mul (W u₁) (W u₂)
  rw [NNReal.coe_one, one_mul, dist_eq_norm, dist_eq_norm] at hlip
  have hsq : ‖v₁ - v₂‖ ^ 2 ≤ ‖W u₁ - W u₂‖ ^ 2 :=
    pow_le_pow_left₀ (norm_nonneg _) hlip 2
  rw [← h1, ← h2, ← finWeightScale_sub, ← finWeightScale_sub,
    finWeightScale_norm_sq, finWeightScale_norm_sq] at hsq
  have hlhs : ∑ k ∈ S, Real.sqrt (ω k) ^ 2 * ‖(weightedSobolevProj S ω hSymm hω_symm hω_pos R u₁ -
      weightedSobolevProj S ω hSymm hω_symm hω_pos R u₂).val k‖ ^ 2 =
      ∑ k ∈ S, ω k * ‖(weightedSobolevProj S ω hSymm hω_symm hω_pos R u₁ -
      weightedSobolevProj S ω hSymm hω_symm hω_pos R u₂).val k‖ ^ 2 :=
    Finset.sum_congr rfl fun k hk => by rw [Real.sq_sqrt (le_of_lt (hω_pos k hk))]
  have hrhs : ∑ k ∈ S, Real.sqrt (ω k) ^ 2 * ‖(u₁ - u₂).val k‖ ^ 2 =
      ∑ k ∈ S, ω k * ‖(u₁ - u₂).val k‖ ^ 2 :=
    Finset.sum_congr rfl fun k hk => by rw [Real.sq_sqrt (le_of_lt (hω_pos k hk))]
  rwa [hlhs, hrhs] at hsq

/-- Global `L²`-Lipschitzness of `weightedSobolevProj` from positive uniform bounds on `ω` on `S`. -/
lemma weightedSobolevProj_lipschitz (S : Finset Mode) (ω : Mode → ℝ)
    (hSymm : ∀ k, -k ∈ S ↔ k ∈ S) (hω_symm : ∀ k, ω (-k) = ω k)
    (hω_pos : ∀ k ∈ S, 0 < ω k) (R : ℝ)
    {c_min c_max : ℝ} (hc_min : 0 < c_min) (hc_max : 0 ≤ c_max)
    (hmin : ∀ k ∈ S, c_min ≤ ω k) (hmax : ∀ k ∈ S, ω k ≤ c_max) :
    ∃ L : ℝ≥0, LipschitzWith L (weightedSobolevProj S ω hSymm hω_symm hω_pos R) := by
  refine ⟨⟨Real.sqrt (c_max / c_min), Real.sqrt_nonneg _⟩, LipschitzWith.of_dist_le_mul fun u₁ u₂ => ?_⟩
  rw [dist_eq_norm, dist_eq_norm]
  change ‖weightedSobolevProj S ω hSymm hω_symm hω_pos R u₁ -
      weightedSobolevProj S ω hSymm hω_symm hω_pos R u₂‖ ≤
    Real.sqrt (c_max / c_min) * ‖u₁ - u₂‖
  have hw := weightedSobolevProj_weighted_lip S ω hSymm hω_symm hω_pos R u₁ u₂
  have h1 : c_min * ‖weightedSobolevProj S ω hSymm hω_symm hω_pos R u₁ -
      weightedSobolevProj S ω hSymm hω_symm hω_pos R u₂‖ ^ 2 ≤
      ∑ k ∈ S, ω k * ‖(weightedSobolevProj S ω hSymm hω_symm hω_pos R u₁ -
      weightedSobolevProj S ω hSymm hω_symm hω_pos R u₂).val k‖ ^ 2 := by
    rw [vel_norm_sq, tsum_eq_sum (s := S) (fun k hk => by
      change ‖(weightedSobolevProj S ω hSymm hω_symm hω_pos R u₁).val k -
        (weightedSobolevProj S ω hSymm hω_symm hω_pos R u₂).val k‖ ^ 2 = 0
      rw [weightedSobolevProj_supp _ _ _ _ _ _ _ hk, weightedSobolevProj_supp _ _ _ _ _ _ _ hk,
        sub_self, norm_zero, zero_pow two_ne_zero]), Finset.mul_sum]
    exact Finset.sum_le_sum fun k hk => mul_le_mul_of_nonneg_right (hmin k hk) (sq_nonneg _)
  have h2 : ∑ k ∈ S, ω k * ‖(u₁ - u₂).val k‖ ^ 2 ≤ c_max * ‖u₁ - u₂‖ ^ 2 := by
    calc ∑ k ∈ S, ω k * ‖(u₁ - u₂).val k‖ ^ 2
        ≤ ∑ k ∈ S, c_max * ‖(u₁ - u₂).val k‖ ^ 2 :=
          Finset.sum_le_sum fun k hk => mul_le_mul_of_nonneg_right (hmax k hk) (sq_nonneg _)
      _ = c_max * ∑ k ∈ S, ‖(u₁ - u₂).val k‖ ^ 2 := (Finset.mul_sum _ _ _).symm
      _ ≤ c_max * ‖u₁ - u₂‖ ^ 2 := by
          rw [vel_norm_sq]
          exact mul_le_mul_of_nonneg_left ((vel_summable_norm_sq _).sum_le_tsum S (fun _ _ => sq_nonneg _)) hc_max
  have hsq : ‖weightedSobolevProj S ω hSymm hω_symm hω_pos R u₁ -
      weightedSobolevProj S ω hSymm hω_symm hω_pos R u₂‖ ^ 2 ≤ (c_max / c_min) * ‖u₁ - u₂‖ ^ 2 := by
    rw [div_mul_eq_mul_div, le_div_iff₀ hc_min]; linarith
  have hsq2 : ‖weightedSobolevProj S ω hSymm hω_symm hω_pos R u₁ -
      weightedSobolevProj S ω hSymm hω_symm hω_pos R u₂‖ ^ 2 ≤
      (Real.sqrt (c_max / c_min) * ‖u₁ - u₂‖) ^ 2 := by
    rw [mul_pow, Real.sq_sqrt (div_nonneg hc_max (le_of_lt hc_min))]; exact hsq
  nlinarith [norm_nonneg (weightedSobolevProj S ω hSymm hω_symm hω_pos R u₁ -
    weightedSobolevProj S ω hSymm hω_symm hω_pos R u₂),
    mul_nonneg (Real.sqrt_nonneg (c_max / c_min)) (norm_nonneg (u₁ - u₂))]

/-! ### Section 4: Skew-Symmetric Finite-Dimensional Advection Operators `T_P(a)` and `T_Q(a)` -/

/-- Closed subspace of mid-frequency modes `N < eigenvalue k ≤ M`. -/
def midSubmodule (N M : ℕ) : Submodule ℝ Velocity where
  carrier := {u : Velocity | ∀ k : Mode, ¬((N : ℝ) < eigenvalue k ∧ eigenvalue k ≤ (M : ℝ)) → u.val k = 0}
  add_mem' := fun {u v} hu hv k hk => by
    change u.val k + v.val k = 0; rw [hu k hk, hv k hk, add_zero]
  zero_mem' := fun _ _ => rfl
  smul_mem' := fun c {u} hu k hk => by
    change c • u.val k = 0; rw [hu k hk, smul_zero]

def midProjSub (N M : ℕ) (u : Velocity) : midSubmodule N M :=
  ⟨midProj N M u, fun k hk => by
    change (if (N : ℝ) < eigenvalue k ∧ eigenvalue k ≤ (M : ℝ) then u.val k else 0) = 0
    rw [if_neg hk]⟩

lemma midProjSub_norm_le (N M : ℕ) (u : Velocity) : ‖midProjSub N M u‖ ≤ ‖u‖ := by
  change ‖midProj N M u‖ ≤ ‖u‖
  unfold midProj
  exact maskProj_norm_le _ _ u

lemma midProjSub_sub (N M : ℕ) (u₁ u₂ : Velocity) :
    midProjSub N M u₁ - midProjSub N M u₂ = midProjSub N M (u₁ - u₂) := by
  apply Subtype.ext; exact (map_sub (midProj N M) u₁ u₂).symm

/-- Masked advection `maskProj P (advBilin a v)` for any finite-mode mask `P` bounded by `M`
and any `ℓ¹` velocity `a`! Notice `v` ONLY needs `v ∈ Velocity` (no `H^1` needed!). -/
lemma mask_advBilin_summable {P : Mode → Prop} [DecidablePred P] {M : ℕ}
    (hPM : ∀ k, P k → eigenvalue k ≤ (M : ℝ))
    {a : Velocity} (ha : Summable (fun l => ‖a.val l‖)) (v : Velocity) :
    Summable (fun k : Mode => ‖if P k then advBilinCoeff a v k else 0‖ ^ 2) ∧
      (∑' k : Mode, ‖if P k then advBilinCoeff a v k else 0‖ ^ 2) ≤ (M : ℝ) * (l1Norm a * ‖v‖) ^ 2 := by
  have hinv := invSqrtAdvBilin_summable_of_l1_left ha v
  have hpt : ∀ k : Mode, ‖if P k then advBilinCoeff a v k else 0‖ ^ 2 ≤
      (M : ℝ) * ‖(invSqrtAdvBilin a v hinv.1).val k‖ ^ 2 := by
    intro k
    by_cases hkP : P k
    · rw [if_pos hkP]
      by_cases hk0 : k = 0
      · subst hk0; simp [advBilinCoeff]; positivity
      · have hval : (invSqrtAdvBilin a v hinv.1).val k = ((Real.sqrt (eigenvalue k))⁻¹ : ℂ) • advBilinCoeff a v k := by
          unfold invSqrtAdvBilin
          change (if k = 0 then 0 else ((Real.sqrt (eigenvalue k))⁻¹ : ℂ) • advBilinCoeff a v k) = _
          rw [if_neg hk0]
        rw [hval, norm_smul, norm_inv, Complex.norm_real, Real.norm_eq_abs,
          abs_of_nonneg (Real.sqrt_nonneg _), mul_pow, inv_pow,
          Real.sq_sqrt (eigenvalue_nonneg k)]
        have hle := hPM k hkP
        have hpos := eigenvalue_pos hk0
        have h1 : (eigenvalue k)⁻¹ * (M : ℝ) ≥ 1 := by
          rw [ge_iff_le, inv_mul_eq_div, one_le_div hpos]; exact hle
        calc ‖advBilinCoeff a v k‖ ^ 2
            ≤ ((eigenvalue k)⁻¹ * (M : ℝ)) * ‖advBilinCoeff a v k‖ ^ 2 :=
              le_mul_of_one_le_left (sq_nonneg _) h1
          _ = (M : ℝ) * ((eigenvalue k)⁻¹ * ‖advBilinCoeff a v k‖ ^ 2) := by ring
    · rw [if_neg hkP, norm_zero, zero_pow two_ne_zero]
      exact mul_nonneg (Nat.cast_nonneg M) (sq_nonneg _)
  have hsum : Summable (fun k => ‖if P k then advBilinCoeff a v k else 0‖ ^ 2) :=
    Summable.of_nonneg_of_le (fun _ => sq_nonneg _) hpt ((vel_summable_norm_sq _).mul_left (M : ℝ))
  refine ⟨hsum, ?_⟩
  calc ∑' k, ‖if P k then advBilinCoeff a v k else 0‖ ^ 2
      ≤ ∑' k, (M : ℝ) * ‖(invSqrtAdvBilin a v hinv.1).val k‖ ^ 2 :=
        Summable.tsum_le_tsum hpt hsum ((vel_summable_norm_sq _).mul_left (M : ℝ))
    _ = (M : ℝ) * (∑' k, ‖(invSqrtAdvBilin a v hinv.1).val k‖ ^ 2) := tsum_mul_left
    _ ≤ (M : ℝ) * (l1Norm a * ‖v‖) ^ 2 :=
        mul_le_mul_of_nonneg_left hinv.2 (Nat.cast_nonneg M)

/-- Masked advection vector `P_mask b(a, v) ∈ Velocity` for bounded mask `P` and `ℓ¹` velocity `a`. -/
def maskAdvBilin (P : Mode → Prop) [DecidablePred P] (hSymm : ∀ k, P (-k) ↔ P k)
    {M : ℕ} (hPM : ∀ k, P k → eigenvalue k ≤ (M : ℝ))
    (a : Velocity) (ha : Summable (fun l => ‖a.val l‖)) (v : Velocity) : Velocity :=
  mkVelocity
    (fun k => if P k then advBilinCoeff a v k else 0)
    (mask_advBilin_summable hPM ha v).1
    (by
      split_ifs
      · simp [advBilinCoeff]
      · rfl)
    (fun k j => by
      by_cases hk : P k
      · rw [if_pos ((hSymm k).mpr hk), if_pos hk]; exact advBilinCoeff_real a v k j
      · rw [if_neg (fun h => hk ((hSymm k).mp h)), if_neg hk]; simp)
    (fun k => by
      split_ifs
      · by_cases hk0 : k = 0
        · subst hk0; simp [advBilinCoeff, modeDot]
        · unfold advBilinCoeff; rw [if_neg hk0]; exact lerayProj_modeDot k _
      · simp [modeDot])

lemma maskAdvBilin_norm_le (P : Mode → Prop) [DecidablePred P] (hSymm : ∀ k, P (-k) ↔ P k)
    {M : ℕ} (hPM : ∀ k, P k → eigenvalue k ≤ (M : ℝ))
    (a : Velocity) (ha : Summable (fun l => ‖a.val l‖)) (v : Velocity) :
    ‖maskAdvBilin P hSymm hPM a ha v‖ ≤ Real.sqrt (M : ℝ) * l1Norm a * ‖v‖ := by
  have hsq : ‖maskAdvBilin P hSymm hPM a ha v‖ ^ 2 ≤ (Real.sqrt (M : ℝ) * l1Norm a * ‖v‖) ^ 2 := by
    rw [vel_norm_sq]
    have h := (mask_advBilin_summable hPM ha v).2
    have hrhs : (Real.sqrt (M : ℝ) * l1Norm a * ‖v‖) ^ 2 = (M : ℝ) * (l1Norm a * ‖v‖) ^ 2 := by
      rw [mul_assoc, mul_pow, Real.sq_sqrt (Nat.cast_nonneg M)]
    rw [hrhs]; exact h
  have hnn : 0 ≤ Real.sqrt (M : ℝ) * l1Norm a * ‖v‖ :=
    mul_nonneg (mul_nonneg (Real.sqrt_nonneg _) (tsum_nonneg fun _ => norm_nonneg _)) (norm_nonneg v)
  nlinarith [norm_nonneg (maskAdvBilin P hSymm hPM a ha v)]

lemma maskAdvBilin_add_right (P : Mode → Prop) [DecidablePred P] (hSymm : ∀ k, P (-k) ↔ P k)
    {M : ℕ} (hPM : ∀ k, P k → eigenvalue k ≤ (M : ℝ))
    (a : Velocity) (ha : Summable (fun l => ‖a.val l‖)) (v₁ v₂ : Velocity) :
    maskAdvBilin P hSymm hPM a ha (v₁ + v₂) =
      maskAdvBilin P hSymm hPM a ha v₁ + maskAdvBilin P hSymm hPM a ha v₂ :=
  vel_ext_mode fun k => by
    change (if P k then advBilinCoeff a (v₁ + v₂) k else 0) =
      (if P k then advBilinCoeff a v₁ k else 0) + (if P k then advBilinCoeff a v₂ k else 0)
    split_ifs
    · exact advBilinCoeff_add_right a v₁ v₂ k
    · simp

lemma maskAdvBilin_smul_right (P : Mode → Prop) [DecidablePred P] (hSymm : ∀ k, P (-k) ↔ P k)
    {M : ℕ} (hPM : ∀ k, P k → eigenvalue k ≤ (M : ℝ))
    (a : Velocity) (ha : Summable (fun l => ‖a.val l‖)) (c : ℝ) (v : Velocity) :
    maskAdvBilin P hSymm hPM a ha (c • v) = c • maskAdvBilin P hSymm hPM a ha v :=
  vel_ext_mode fun k => by
    change (if P k then advBilinCoeff a (c • v) k else 0) =
      c • (if P k then advBilinCoeff a v k else 0)
    split_ifs
    · unfold advBilinCoeff rawBilinCoeff
      ext j
      by_cases hk : k = 0
      · subst hk; simp
      · rw [if_neg hk, if_neg hk, lerayProj_apply_ne hk]
        change _ = (c : ℂ) * (lerayProj k _ j)
        rw [lerayProj_apply_ne hk]
        have hraw : ∀ r : Fin 2,
            (WithLp.toLp 2 (fun j : Fin 2 =>
              Complex.I * ∑' l : Mode, modeDot k (a.val l) * (c • v).val (k - l) j)) r =
            (c : ℂ) * (WithLp.toLp 2 (fun j : Fin 2 =>
              Complex.I * ∑' l : Mode, modeDot k (a.val l) * v.val (k - l) j)) r := by
          intro r
          change (Complex.I * ∑' l : Mode, modeDot k (a.val l) * ((c : ℂ) * v.val (k - l) r)) =
            (c : ℂ) * (Complex.I * ∑' l : Mode, modeDot k (a.val l) * v.val (k - l) r)
          have hpull : (∑' l : Mode, modeDot k (a.val l) * ((c : ℂ) * v.val (k - l) r)) =
              (c : ℂ) * (∑' l : Mode, modeDot k (a.val l) * v.val (k - l) r) := by
            rw [← tsum_mul_left]; congr 1; ext l; ring
          rw [hpull]; ring
        rw [hraw j, hraw 0, hraw 1]; ring
    · simp

lemma maskAdvBilin_add_left (P : Mode → Prop) [DecidablePred P] (hSymm : ∀ k, P (-k) ↔ P k)
    {M : ℕ} (hPM : ∀ k, P k → eigenvalue k ≤ (M : ℝ))
    {a₁ a₂ : Velocity} (ha₁ : Summable (fun l => ‖a₁.val l‖)) (ha₂ : Summable (fun l => ‖a₂.val l‖))
    (ha12 : Summable (fun l => ‖(a₁ + a₂).val l‖)) (v : Velocity) :
    maskAdvBilin P hSymm hPM (a₁ + a₂) ha12 v =
      maskAdvBilin P hSymm hPM a₁ ha₁ v + maskAdvBilin P hSymm hPM a₂ ha₂ v :=
  vel_ext_mode fun k => by
    change (if P k then advBilinCoeff (a₁ + a₂) v k else 0) =
      (if P k then advBilinCoeff a₁ v k else 0) + (if P k then advBilinCoeff a₂ v k else 0)
    split_ifs
    · exact advBilinCoeff_add_left a₁ a₂ v k
    · simp

lemma maskAdvBilin_sub_left (P : Mode → Prop) [DecidablePred P] (hSymm : ∀ k, P (-k) ↔ P k)
    {M : ℕ} (hPM : ∀ k, P k → eigenvalue k ≤ (M : ℝ))
    {a₁ a₂ : Velocity} (ha₁ : Summable (fun l => ‖a₁.val l‖)) (ha₂ : Summable (fun l => ‖a₂.val l‖))
    (hsub : Summable (fun l => ‖(a₁ - a₂).val l‖)) (v : Velocity) :
    maskAdvBilin P hSymm hPM a₁ ha₁ v - maskAdvBilin P hSymm hPM a₂ ha₂ v =
      maskAdvBilin P hSymm hPM (a₁ - a₂) hsub v := by
  have heq : a₁ = (a₁ - a₂) + a₂ := by abel
  have h := maskAdvBilin_add_left P hSymm hPM hsub ha₂ (by rwa [← heq]) v
  have h' : maskAdvBilin P hSymm hPM a₁ ha₁ v =
      maskAdvBilin P hSymm hPM (a₁ - a₂) hsub v + maskAdvBilin P hSymm hPM a₂ ha₂ v := by
    convert h using 1
    exact vel_ext_mode fun k => by
      change (if P k then advBilinCoeff a₁ v k else 0) = (if P k then advBilinCoeff (a₁ - a₂ + a₂) v k else 0)
      rw [sub_add_cancel]
  exact (eq_sub_of_add_eq h'.symm).symm

/-- Skew-symmetry of `maskAdvBilin P a v` for any `v` supported on `P`! -/
lemma maskAdvBilin_skew (P : Mode → Prop) [DecidablePred P] (hSymm : ∀ k, P (-k) ↔ P k)
    {M : ℕ} (hPM : ∀ k, P k → eigenvalue k ≤ (M : ℝ))
    {a : Velocity} (ha : Summable (fun l => ‖a.val l‖))
    {v : Velocity} (hv : ∀ k, ¬P k → v.val k = 0) :
    inner ℝ (maskAdvBilin P hSymm hPM a ha v) v = 0 := by
  have hv_H1 : HasSobolev 1 v := by
    refine summable_of_ne_finset_zero (s := lowModeFinset M) fun k hk => ?_
    rw [mem_lowModeFinset] at hk
    have hnot : ¬P k := fun h => hk (hPM k h)
    rw [hv k hnot, norm_zero, zero_pow two_ne_zero, mul_zero]
  have hsum := (advBilin_summable_of_l1_H1 ha hv_H1).1
  have hskew := advBilin_skew ha hv_H1 hv_H1
  have hinner_eq : inner ℝ (maskAdvBilin P hSymm hPM a ha v) v = inner ℝ (advBilin a v hsum) v := by
    rw [vel_inner_eq_tsum, vel_inner_eq_tsum]
    congr 1; ext k
    change (inner ℂ (if P k then advBilinCoeff a v k else 0) (v.val k)).re =
      (inner ℂ (advBilinCoeff a v k) (v.val k)).re
    by_cases hk : P k
    · rw [if_pos hk]
    · rw [if_neg hk, hv k hk, inner_zero_right, inner_zero_right]
  rw [hinner_eq]
  exact advBilin_self_inner_zero ha hv_H1

/-- Skew-symmetric linear operator `T_P(a) : Velocity →L[ℝ] Velocity`, `v ↦ P_N b(a, P_N v)`. -/
def lowAdvOp (N : ℕ) (a : Velocity) (ha : Summable (fun l => ‖a.val l‖)) :
    Velocity →L[ℝ] Velocity :=
  LinearMap.mkContinuous
    ({ toFun := fun v => maskAdvBilin (fun k => eigenvalue k ≤ (N : ℝ))
        (fun k => by rw [eigenvalue_neg]) (fun _ h => h) a ha (lowProjCLM N v)
       map_add' := fun v₁ v₂ => by
         rw [map_add, maskAdvBilin_add_right]
       map_smul' := fun c v => by
         rw [map_smul, maskAdvBilin_smul_right]; rfl } :
      Velocity →ₗ[ℝ] Velocity)
    (Real.sqrt (N : ℝ) * l1Norm a)
    (fun v => by
      have h1 := maskAdvBilin_norm_le (fun k => eigenvalue k ≤ (N : ℝ))
        (fun k => by rw [eigenvalue_neg]) (fun _ h => h) a ha (lowProjCLM N v)
      have h2 : ‖lowProjCLM N v‖ ≤ ‖v‖ := maskProj_norm_le _ _ v
      have hnn : 0 ≤ Real.sqrt (N : ℝ) * l1Norm a :=
        mul_nonneg (Real.sqrt_nonneg _) (tsum_nonneg fun _ => norm_nonneg _)
      exact le_trans h1 (mul_le_mul_of_nonneg_left h2 hnn))

lemma lowAdvOp_supp (N : ℕ) (a : Velocity) (ha : Summable (fun l => ‖a.val l‖)) (v : Velocity)
    {k : Mode} (hk : (N : ℝ) < eigenvalue k) :
    (lowAdvOp N a ha v).val k = 0 := by
  change (if eigenvalue k ≤ (N : ℝ) then _ else 0) = 0
  rw [if_neg (not_le.mpr hk)]

lemma lowAdvOp_norm_le (N : ℕ) (a : Velocity) (ha : Summable (fun l => ‖a.val l‖)) :
    ‖lowAdvOp N a ha‖ ≤ Real.sqrt (N : ℝ) * l1Norm a := by
  unfold lowAdvOp
  exact LinearMap.mkContinuous_norm_le _
    (mul_nonneg (Real.sqrt_nonneg _) (tsum_nonneg fun _ => norm_nonneg _)) _

lemma lowAdvOp_skew (N : ℕ) (a : Velocity) (ha : Summable (fun l => ‖a.val l‖))
    (v : Velocity) : inner ℝ (lowAdvOp N a ha v) v = 0 := by
  have heq : inner ℝ (lowAdvOp N a ha v) v = inner ℝ (lowAdvOp N a ha v) (lowProjCLM N v) := by
    rw [vel_inner_eq_tsum, vel_inner_eq_tsum]
    congr 1; ext k
    have hlow : (lowProjCLM N v).val k = if eigenvalue k ≤ (N : ℝ) then v.val k else 0 := rfl
    rw [hlow]
    by_cases hk : eigenvalue k ≤ (N : ℝ)
    · rw [if_pos hk]
    · rw [if_neg hk, lowAdvOp_supp N a ha v (lt_of_not_ge hk), inner_zero_left, inner_zero_left]
  rw [heq]
  exact maskAdvBilin_skew (fun k => eigenvalue k ≤ (N : ℝ)) (fun k => by rw [eigenvalue_neg])
    (fun _ h => h) ha (fun k hk => by
      change (if eigenvalue k ≤ (N : ℝ) then v.val k else 0) = 0; rw [if_neg hk])

/-- Skew-symmetric linear operator `T_Q(a) : Velocity →L[ℝ] Velocity`, `v ↦ P_mid b(a, P_mid v)`. -/
def midAdvOp (N : ℕ) (a : Velocity) (ha : Summable (fun l => ‖a.val l‖)) :
    Velocity →L[ℝ] Velocity :=
  LinearMap.mkContinuous
    ({ toFun := fun v => maskAdvBilin
        (fun k => (N : ℝ) < eigenvalue k ∧ eigenvalue k ≤ ((2 * N : ℕ) : ℝ))
        (fun k => by rw [eigenvalue_neg]) (fun _ h => h.2) a ha (midProj N (2 * N) v)
       map_add' := fun v₁ v₂ => by
         rw [map_add, maskAdvBilin_add_right]
       map_smul' := fun c v => by
         rw [map_smul, maskAdvBilin_smul_right]; rfl } :
      Velocity →ₗ[ℝ] Velocity)
    (Real.sqrt ((2 * N : ℕ) : ℝ) * l1Norm a)
    (fun v => by
      have h1 := maskAdvBilin_norm_le
        (fun k => (N : ℝ) < eigenvalue k ∧ eigenvalue k ≤ ((2 * N : ℕ) : ℝ))
        (fun k => by rw [eigenvalue_neg]) (fun _ h => h.2) a ha (midProj N (2 * N) v)
      have h2 : ‖midProj N (2 * N) v‖ ≤ ‖v‖ := by unfold midProj; exact maskProj_norm_le _ _ v
      have hnn : 0 ≤ Real.sqrt ((2 * N : ℕ) : ℝ) * l1Norm a :=
        mul_nonneg (Real.sqrt_nonneg _) (tsum_nonneg fun _ => norm_nonneg _)
      exact le_trans h1 (mul_le_mul_of_nonneg_left h2 hnn))

lemma midAdvOp_supp (N : ℕ) (a : Velocity) (ha : Summable (fun l => ‖a.val l‖)) (v : Velocity)
    {k : Mode} (hk : ¬((N : ℝ) < eigenvalue k ∧ eigenvalue k ≤ ((2 * N : ℕ) : ℝ))) :
    (midAdvOp N a ha v).val k = 0 := by
  change (if (N : ℝ) < eigenvalue k ∧ eigenvalue k ≤ ((2 * N : ℕ) : ℝ) then _ else 0) = 0
  rw [if_neg hk]

lemma midAdvOp_norm_le (N : ℕ) (a : Velocity) (ha : Summable (fun l => ‖a.val l‖)) :
    ‖midAdvOp N a ha‖ ≤ Real.sqrt ((2 * N : ℕ) : ℝ) * l1Norm a := by
  unfold midAdvOp
  exact LinearMap.mkContinuous_norm_le _
    (mul_nonneg (Real.sqrt_nonneg _) (tsum_nonneg fun _ => norm_nonneg _)) _

lemma midAdvOp_skew (N : ℕ) (a : Velocity) (ha : Summable (fun l => ‖a.val l‖))
    (v : Velocity) : inner ℝ (midAdvOp N a ha v) v = 0 := by
  have heq : inner ℝ (midAdvOp N a ha v) v = inner ℝ (midAdvOp N a ha v) (midProj N (2 * N) v) := by
    rw [vel_inner_eq_tsum, vel_inner_eq_tsum]
    congr 1; ext k
    have hmid : (midProj N (2 * N) v).val k =
        if (N : ℝ) < eigenvalue k ∧ eigenvalue k ≤ ((2 * N : ℕ) : ℝ) then v.val k else 0 := rfl
    rw [hmid]
    by_cases hk : (N : ℝ) < eigenvalue k ∧ eigenvalue k ≤ ((2 * N : ℕ) : ℝ)
    · rw [if_pos hk]
    · rw [if_neg hk, midAdvOp_supp N a ha v hk, inner_zero_left, inner_zero_left]
  rw [heq]
  exact maskAdvBilin_skew
    (fun k => (N : ℝ) < eigenvalue k ∧ eigenvalue k ≤ ((2 * N : ℕ) : ℝ))
    (fun k => by rw [eigenvalue_neg]) (fun _ h => h.2) ha (fun k hk => by
      change (if (N : ℝ) < eigenvalue k ∧ eigenvalue k ≤ ((2 * N : ℕ) : ℝ) then v.val k else 0) = 0
      rw [if_neg hk])

/-! ### Section 5: The Seven-Block Preparation `sevenBlockF` (Bounded, Lipschitz, Exact on `sobolevBall 3 R`) -/

/-- Parameter bundle for a chord-avoiding 7-block preparation at `β = 17/12`. -/
structure PrepParams where
  ν : ℝ
  hν : 0 < ν
  R : ℝ
  hR : 0 < R
  k : ℕ
  hk : 10 ≤ k
  N : ℕ
  hN_lo : k ^ 48 ≤ N
  hN_hi : N < 2 * k ^ 48
  hChordUp : ∀ m l : Mode, 0 < eigenvalue l → eigenvalue l ≤ ((k ^ 3 : ℕ) : ℝ) ^ 2 →
    eigenvalue m ≤ (N : ℝ) → (N : ℝ) < eigenvalue (m + l) →
    eigenvalue m < (N : ℝ) - (k ^ 9 : ℕ) ∨ (N : ℝ) + (k ^ 9 : ℕ) < eigenvalue (m + l)
  hChordDown : ∀ m l : Mode, 0 < eigenvalue l → eigenvalue l ≤ ((k ^ 3 : ℕ) : ℝ) ^ 2 →
    (N : ℝ) < eigenvalue m → eigenvalue (m + l) ≤ (N : ℝ) →
    (N : ℝ) + (k ^ 9 : ℕ) < eigenvalue m ∨ eigenvalue (m + l) < (N : ℝ) - (k ^ 9 : ℕ)

namespace PrepParams

def K₀ (P : PrepParams) : ℕ := P.k ^ 3
def ρ (P : PrepParams) : ℕ := P.k ^ 9

lemma hN_ge10 (P : PrepParams) : 10 ≤ P.N :=
  le_trans (by norm_num : 10 ≤ 10 ^ 48) (le_trans (Nat.pow_le_pow_left P.hk 48) P.hN_lo)

lemma hN_ge1 (P : PrepParams) : 1 ≤ P.N := by have := P.hN_ge10; omega

lemma hK₀_ge1 (P : PrepParams) : 1 ≤ P.K₀ := by
  unfold K₀; have : 1 ≤ P.k := by have := P.hk; omega
  exact Nat.one_le_pow 3 P.k (by omega)

lemma hρ_ge1 (P : PrepParams) : 1 ≤ P.ρ := by
  unfold ρ; have := P.hk; exact Nat.one_le_pow 9 P.k (by omega)

lemma hK_half (P : PrepParams) : ((P.K₀ : ℝ) ^ 2) ≤ (P.N : ℝ) / 2 := by
  have hk_r : (10 : ℝ) ≤ (P.k : ℝ) := by exact_mod_cast P.hk
  have hN_r : (P.k : ℝ) ^ 48 ≤ (P.N : ℝ) := by exact_mod_cast P.hN_lo
  have hK_eq : ((P.K₀ : ℝ) ^ 2) = (P.k : ℝ) ^ 6 := by unfold K₀; push_cast; ring
  rw [hK_eq]
  have hpow : 2 * (P.k : ℝ) ^ 6 ≤ (P.k : ℝ) ^ 48 := by
    have hk42 : (2 : ℝ) ≤ (P.k : ℝ) ^ 42 := by
      have : (10 : ℝ) ^ 42 ≤ (P.k : ℝ) ^ 42 := pow_le_pow_left₀ (by norm_num) hk_r 42
      have : (2 : ℝ) ≤ (10 : ℝ) ^ 42 := by norm_num
      linarith
    calc 2 * (P.k : ℝ) ^ 6 ≤ (P.k : ℝ) ^ 42 * (P.k : ℝ) ^ 6 :=
          mul_le_mul_of_nonneg_right hk42 (by positivity)
      _ = (P.k : ℝ) ^ 48 := by ring
  linarith

/-- Triangle-like bound: `|l|^2 ≤ K₀^2` and `|m|^2 ≤ N` imply `|m + l|^2 ≤ 2 * N`. -/
lemma hK_add (P : PrepParams) {m l : Mode}
    (hl : eigenvalue l ≤ ((P.K₀ : ℝ) ^ 2)) (hm : eigenvalue m ≤ (P.N : ℝ)) :
    eigenvalue (m + l) ≤ ((2 * P.N : ℕ) : ℝ) := by
  have hk_r : (10 : ℝ) ≤ (P.k : ℝ) := by exact_mod_cast P.hk
  have hN_r : (P.k : ℝ) ^ 48 ≤ (P.N : ℝ) := by exact_mod_cast P.hN_lo
  have hK_eq : ((P.K₀ : ℝ) ^ 2) = (P.k : ℝ) ^ 6 := by unfold K₀; push_cast; ring
  have h6K : 6 * ((P.K₀ : ℝ) ^ 2) ≤ (P.N : ℝ) := by
    rw [hK_eq]
    have hk42 : (6 : ℝ) ≤ (P.k : ℝ) ^ 42 := by
      have : (10 : ℝ) ^ 42 ≤ (P.k : ℝ) ^ 42 := pow_le_pow_left₀ (by norm_num) hk_r 42
      have : (6 : ℝ) ≤ (10 : ℝ) ^ 42 := by norm_num
      linarith
    calc 6 * (P.k : ℝ) ^ 6 ≤ (P.k : ℝ) ^ 42 * (P.k : ℝ) ^ 6 :=
          mul_le_mul_of_nonneg_right hk42 (by positivity)
      _ = (P.k : ℝ) ^ 48 := by ring
      _ ≤ (P.N : ℝ) := hN_r
  have hquad : eigenvalue (m + l) ≤ (3 / 2 : ℝ) * eigenvalue m + 3 * eigenvalue l := by
    unfold eigenvalue
    change ((m.1 + l.1 : ℤ) : ℝ) ^ 2 + ((m.2 + l.2 : ℤ) : ℝ) ^ 2 ≤
      (3 / 2 : ℝ) * ((m.1 : ℝ) ^ 2 + (m.2 : ℝ) ^ 2) + 3 * ((l.1 : ℝ) ^ 2 + (l.2 : ℝ) ^ 2)
    push_cast
    nlinarith [sq_nonneg ((m.1 : ℝ) - 2 * (l.1 : ℝ)), sq_nonneg ((m.2 : ℝ) - 2 * (l.2 : ℝ))]
  push_cast
  linarith

def LP (P : PrepParams) : ℝ := (latConst 3 * P.R + 1) * Real.sqrt (P.N : ℝ)
def LQ (P : PrepParams) : ℝ := (latConst 3 * P.R + 1) * Real.sqrt ((2 * P.N : ℕ) : ℝ)
def epsP (P : PrepParams) : ℝ := P.ν * (P.N : ℝ) ^ (5 / 12 : ℝ) / (2000 * P.LP)
def epsQ (P : PrepParams) : ℝ := P.ν * (P.N : ℝ) ^ (5 / 12 : ℝ) / (2000 * P.LQ)

lemma hLP_pos (P : PrepParams) : 0 < P.LP := by
  unfold LP
  have h1 : 0 < latConst 3 * P.R + 1 := by
    have := mul_nonneg (latConst_nonneg 3) (le_of_lt P.hR); linarith
  have h2 : 0 < Real.sqrt (P.N : ℝ) := Real.sqrt_pos.mpr (Nat.cast_pos.mpr (by have := P.hN_ge1; omega))
  exact mul_pos h1 h2

lemma hLQ_pos (P : PrepParams) : 0 < P.LQ := by
  unfold LQ
  have h1 : 0 < latConst 3 * P.R + 1 := by
    have := mul_nonneg (latConst_nonneg 3) (le_of_lt P.hR); linarith
  have h2 : 0 < Real.sqrt ((2 * P.N : ℕ) : ℝ) := Real.sqrt_pos.mpr (Nat.cast_pos.mpr (by have := P.hN_ge1; omega))
  exact mul_pos h1 h2

lemma hepsP_pos (P : PrepParams) : 0 < P.epsP := by
  unfold epsP
  have hN_pos : (0 : ℝ) < (P.N : ℝ) := Nat.cast_pos.mpr (by have := P.hN_ge1; omega)
  exact div_pos (mul_pos P.hν (Real.rpow_pos_of_pos hN_pos _)) (mul_pos (by norm_num) P.hLP_pos)

lemma hepsQ_pos (P : PrepParams) : 0 < P.epsQ := by
  unfold epsQ
  have hN_pos : (0 : ℝ) < (P.N : ℝ) := Nat.cast_pos.mpr (by have := P.hN_ge1; omega)
  exact div_pos (mul_pos P.hν (Real.rpow_pos_of_pos hN_pos _)) (mul_pos (by norm_num) P.hLQ_pos)

def SP (P : PrepParams) : Finset Mode := lowModeFinset P.N
def SQ (P : PrepParams) : Finset Mode := (lowModeFinset (2 * P.N)) \ (lowModeFinset P.N)

lemma mem_SP (P : PrepParams) (m : Mode) : m ∈ P.SP ↔ eigenvalue m ≤ (P.N : ℝ) :=
  mem_lowModeFinset

lemma mem_SQ (P : PrepParams) (m : Mode) :
    m ∈ P.SQ ↔ (P.N : ℝ) < eigenvalue m ∧ eigenvalue m ≤ ((2 * P.N : ℕ) : ℝ) := by
  unfold SQ
  rw [Finset.mem_sdiff, mem_lowModeFinset, mem_lowModeFinset, not_le, and_comm]

lemma SP_symm (P : PrepParams) (m : Mode) : -m ∈ P.SP ↔ m ∈ P.SP := by
  rw [mem_SP, mem_SP, eigenvalue_neg]

lemma SQ_symm (P : PrepParams) (m : Mode) : -m ∈ P.SQ ↔ m ∈ P.SQ := by
  rw [mem_SQ, mem_SQ, eigenvalue_neg]

def psiP (P : PrepParams) : Velocity → Velocity :=
  weightedSobolevProj P.SP (specWeight P.ν P.N) P.SP_symm (specWeight_neg P.ν P.N)
    (fun m _ => specWeight_pos P.hν P.hN_ge1 m) P.R

def psiQ (P : PrepParams) : Velocity → Velocity :=
  weightedSobolevProj P.SQ (specWeight P.ν P.N) P.SQ_symm (specWeight_neg P.ν P.N)
    (fun m _ => specWeight_pos P.hν P.hN_ge1 m) P.R

lemma psiP_lipschitz (P : PrepParams) : ∃ L : ℝ≥0, LipschitzWith L P.psiP := by
  have hN_pos : (0 : ℝ) < (P.N : ℝ) := Nat.cast_pos.mpr (by have := P.hN_ge1; omega)
  refine weightedSobolevProj_lipschitz P.SP (specWeight P.ν P.N) P.SP_symm (specWeight_neg P.ν P.N)
    (fun m _ => specWeight_pos P.hν P.hN_ge1 m) P.R
    (c_min := (P.ν / 8) * (P.N : ℝ) ^ (5 / 12 : ℝ))
    (c_max := P.ν * (P.N : ℝ) ^ (17 / 12 : ℝ) + specMu P.ν P.N)
    (mul_pos (by have := P.hν; positivity) (Real.rpow_pos_of_pos hN_pos _))
    (add_nonneg (mul_nonneg (le_of_lt P.hν) (Real.rpow_nonneg (le_of_lt hN_pos) _)) (le_of_lt (specMu_pos P.hν P.N)))
    (fun m _ => specWeight_ge_all P.hν P.hN_ge1 m)
    (fun m hm => by
      have hle : eigenvalue m ≤ (P.N : ℝ) := (P.mem_SP m).mp hm
      unfold specWeight
      have h1 : 0 ≤ P.ν * eigenvalue m ^ (17 / 12 : ℝ) :=
        mul_nonneg (le_of_lt P.hν) (Real.rpow_nonneg (eigenvalue_nonneg m) _)
      have h2 : eigenvalue m ^ (17 / 12 : ℝ) ≤ (P.N : ℝ) ^ (17 / 12 : ℝ) :=
        Real.rpow_le_rpow (eigenvalue_nonneg m) hle (by norm_num)
      have h3 : 0 ≤ specMu P.ν P.N := le_of_lt (specMu_pos P.hν P.N)
      rw [abs_le]; constructor <;> nlinarith [P.hν])

lemma psiQ_lipschitz (P : PrepParams) : ∃ L : ℝ≥0, LipschitzWith L P.psiQ := by
  have hN_pos : (0 : ℝ) < (P.N : ℝ) := Nat.cast_pos.mpr (by have := P.hN_ge1; omega)
  refine weightedSobolevProj_lipschitz P.SQ (specWeight P.ν P.N) P.SQ_symm (specWeight_neg P.ν P.N)
    (fun m _ => specWeight_pos P.hν P.hN_ge1 m) P.R
    (c_min := (P.ν / 8) * (P.N : ℝ) ^ (5 / 12 : ℝ))
    (c_max := P.ν * ((2 * P.N : ℕ) : ℝ) ^ (17 / 12 : ℝ) + specMu P.ν P.N)
    (mul_pos (by have := P.hν; positivity) (Real.rpow_pos_of_pos hN_pos _))
    (add_nonneg (mul_nonneg (le_of_lt P.hν) (Real.rpow_nonneg (Nat.cast_nonneg _) _)) (le_of_lt (specMu_pos P.hν P.N)))
    (fun m _ => specWeight_ge_all P.hν P.hN_ge1 m)
    (fun m hm => by
      have hle : eigenvalue m ≤ ((2 * P.N : ℕ) : ℝ) := ((P.mem_SQ m).mp hm).2
      unfold specWeight
      have h1 : 0 ≤ P.ν * eigenvalue m ^ (17 / 12 : ℝ) :=
        mul_nonneg (le_of_lt P.hν) (Real.rpow_nonneg (eigenvalue_nonneg m) _)
      have h2 : eigenvalue m ^ (17 / 12 : ℝ) ≤ ((2 * P.N : ℕ) : ℝ) ^ (17 / 12 : ℝ) :=
        Real.rpow_le_rpow (eigenvalue_nonneg m) hle (by norm_num)
      have h3 : 0 ≤ specMu P.ν P.N := le_of_lt (specMu_pos P.hν P.N)
      rw [abs_le]; constructor <;> nlinarith [P.hν])

/-- Block 1 (`PP`): signed radial cutoff of `P_N b(ã(u), P_N u)`. -/
def blockB1 (P : PrepParams) (u : Velocity) : Velocity :=
  radialCutMap P.R P.epsP P.LP
    (lowAdvOp P.N (tildeA P.K₀ P.R u) (tildeA_l1_le P.K₀ (le_of_lt P.hR) u).1)
    (lowProjCLM P.N u)

def blockF1 (P : PrepParams) (u : Velocity) : Velocity := invSqrtScale (P.blockB1 u)

/-- Block 2 (`QQ`): plus-signed radial cutoff of `P_mid b(ã(u), P_mid u)`. -/
def blockB2 (P : PrepParams) (u : Velocity) : Velocity :=
  radialCutMapPlus P.R P.epsQ P.LQ
    (midAdvOp P.N (tildeA P.K₀ P.R u) (tildeA_l1_le P.K₀ (le_of_lt P.hR) u).1)
    (midProj P.N (2 * P.N) u)

def blockF2 (P : PrepParams) (u : Velocity) : Velocity := invSqrtScale (P.blockB2 u)

/-- Block 3 (`QP`): cross-cut `P_N b(ã(u), Ψ_Q(u))`. -/
def blockB3 (P : PrepParams) (u : Velocity) : Velocity :=
  maskAdvBilin (fun m => eigenvalue m ≤ (P.N : ℝ)) (fun m => by rw [eigenvalue_neg]) (fun _ h => h)
    (tildeA P.K₀ P.R u) (tildeA_l1_le P.K₀ (le_of_lt P.hR) u).1 (P.psiQ u)

def blockF3 (P : PrepParams) (u : Velocity) : Velocity := invSqrtScale (P.blockB3 u)

/-- Block 4 (`PQ`): cross-cut `P_mid b(ã(u), Ψ_P(u))`. -/
def blockB4 (P : PrepParams) (u : Velocity) : Velocity :=
  maskAdvBilin (fun m => (P.N : ℝ) < eigenvalue m ∧ eigenvalue m ≤ ((2 * P.N : ℕ) : ℝ))
    (fun m => by rw [eigenvalue_neg]) (fun _ h => h.2)
    (tildeA P.K₀ P.R u) (tildeA_l1_le P.K₀ (le_of_lt P.hR) u).1 (P.psiP u)

def blockF4 (P : PrepParams) (u : Velocity) : Velocity := invSqrtScale (P.blockB4 u)

/-- Block 5 (`QH`): `Q_{2N} A^{-1/2} b(ã(u), P_mid ũ)`. -/
def blockF5 (P : PrepParams) (u : Velocity) : Velocity :=
  hiProj (2 * P.N)
    (invSqrtAdvBilin (tildeA P.K₀ P.R u) (midProj P.N (2 * P.N) (sobolevProj 3 P.R u))
      (invSqrtAdvBilin_summable_of_l1_left (tildeA_l1_le P.K₀ (le_of_lt P.hR) u).1 _).1)

/-- Block 6 (`H2`): `A^{-1/2} b(ã(u), h̃(u))`. -/
def blockF6 (P : PrepParams) (u : Velocity) : Velocity :=
  invSqrtAdvBilin (tildeA P.K₀ P.R u) (tildeH (2 * P.N) P.R u)
    (invSqrtAdvBilin_summable_of_l1_left (tildeA_l1_le P.K₀ (le_of_lt P.hR) u).1 _).1

/-- Block 7 (`Tail`): `A^{-1/2} b(Q_{K₀} ũ, ũ)`. -/
def blockF7 (P : PrepParams) (u : Velocity) : Velocity :=
  invSqrtAdvBilin (cutHighProj P.K₀ (sobolevProj 3 P.R u)) (sobolevProj 3 P.R u)
    (invSqrtAdvBilin_summable_of_l1_left
      (summable_l1_of_hasSobolev (by norm_num : (1 : ℝ) < 3)
        (maskProj_mem_sobolevBall _ (sobolevProj_mem 3 P.R u)).1).1 _).1

/-- Complete 7-block prepared nonlinearity `F = F_1 + ... + F_7`. -/
def sevenBlockF (P : PrepParams) (u : Velocity) : Velocity :=
  P.blockF1 u + P.blockF2 u + P.blockF3 u + P.blockF4 u + P.blockF5 u + P.blockF6 u + P.blockF7 u

lemma lowAdvOp_tildeA_opNorm_le (P : PrepParams) (u : Velocity) :
    ‖lowAdvOp P.N (tildeA P.K₀ P.R u) (tildeA_l1_le P.K₀ (le_of_lt P.hR) u).1‖ ≤ P.LP := by
  have h1 := lowAdvOp_norm_le P.N (tildeA P.K₀ P.R u) (tildeA_l1_le P.K₀ (le_of_lt P.hR) u).1
  have h2 := (tildeA_l1_le P.K₀ (le_of_lt P.hR) u).2
  unfold LP
  have hsq : 0 ≤ Real.sqrt (P.N : ℝ) := Real.sqrt_nonneg _
  nlinarith

lemma midAdvOp_tildeA_opNorm_le (P : PrepParams) (u : Velocity) :
    ‖midAdvOp P.N (tildeA P.K₀ P.R u) (tildeA_l1_le P.K₀ (le_of_lt P.hR) u).1‖ ≤ P.LQ := by
  have h1 := midAdvOp_norm_le P.N (tildeA P.K₀ P.R u) (tildeA_l1_le P.K₀ (le_of_lt P.hR) u).1
  have h2 := (tildeA_l1_le P.K₀ (le_of_lt P.hR) u).2
  unfold LQ
  have hsq : 0 ≤ Real.sqrt ((2 * P.N : ℕ) : ℝ) := Real.sqrt_nonneg _
  nlinarith

lemma blockB1_supp (P : PrepParams) (u : Velocity) {k : Mode} (hk : (P.N : ℝ) < eigenvalue k) :
    (P.blockB1 u).val k = 0 := by
  unfold blockB1 radialCutMap
  have ha := (tildeA_l1_le P.K₀ (le_of_lt P.hR) u).1
  change (cutoffPhi P.R ‖lowProjCLM P.N u‖ •
      (lowAdvOp P.N (tildeA P.K₀ P.R u) ha (lowProjCLM P.N u)).val k) -
      ((P.LP * cutoffPsi P.R P.epsP ‖lowProjCLM P.N u‖) • (lowProjCLM P.N u).val k) = 0
  have h1 : (lowAdvOp P.N (tildeA P.K₀ P.R u) ha (lowProjCLM P.N u)).val k = 0 :=
    lowAdvOp_supp P.N _ ha _ hk
  have h2 : (lowProjCLM P.N u).val k = 0 := by
    change (if eigenvalue k ≤ (P.N : ℝ) then u.val k else 0) = 0
    rw [if_neg (not_le.mpr hk)]
  rw [h1, h2, smul_zero, smul_zero, sub_self]

lemma blockB2_supp (P : PrepParams) (u : Velocity) {k : Mode}
    (hk : ¬((P.N : ℝ) < eigenvalue k ∧ eigenvalue k ≤ ((2 * P.N : ℕ) : ℝ))) :
    (P.blockB2 u).val k = 0 := by
  unfold blockB2 radialCutMapPlus
  have ha := (tildeA_l1_le P.K₀ (le_of_lt P.hR) u).1
  change (cutoffPhi P.R ‖midProj P.N (2 * P.N) u‖ •
      (midAdvOp P.N (tildeA P.K₀ P.R u) ha (midProj P.N (2 * P.N) u)).val k) +
      ((P.LQ * cutoffPsi P.R P.epsQ ‖midProj P.N (2 * P.N) u‖) • (midProj P.N (2 * P.N) u).val k) = 0
  have h1 : (midAdvOp P.N (tildeA P.K₀ P.R u) ha (midProj P.N (2 * P.N) u)).val k = 0 :=
    midAdvOp_supp P.N _ ha _ hk
  have h2 : (midProj P.N (2 * P.N) u).val k = 0 := by
    change (if (P.N : ℝ) < eigenvalue k ∧ eigenvalue k ≤ ((2 * P.N : ℕ) : ℝ) then u.val k else 0) = 0
    rw [if_neg hk]
  rw [h1, h2, smul_zero, smul_zero, add_zero]

lemma blockB3_supp (P : PrepParams) (u : Velocity) {k : Mode} (hk : (P.N : ℝ) < eigenvalue k) :
    (P.blockB3 u).val k = 0 := by
  unfold blockB3
  change (if eigenvalue k ≤ (P.N : ℝ) then _ else 0) = 0
  rw [if_neg (not_le.mpr hk)]

lemma blockB4_supp (P : PrepParams) (u : Velocity) {k : Mode}
    (hk : ¬((P.N : ℝ) < eigenvalue k ∧ eigenvalue k ≤ ((2 * P.N : ℕ) : ℝ))) :
    (P.blockB4 u).val k = 0 := by
  unfold blockB4
  change (if (P.N : ℝ) < eigenvalue k ∧ eigenvalue k ≤ ((2 * P.N : ℕ) : ℝ) then _ else 0) = 0
  rw [if_neg hk]

lemma blockF5_supp (P : PrepParams) (u : Velocity) {k : Mode} (hk : eigenvalue k ≤ ((2 * P.N : ℕ) : ℝ)) :
    (P.blockF5 u).val k = 0 := by
  unfold blockF5
  change (if ((2 * P.N : ℕ) : ℝ) < eigenvalue k then _ else 0) = 0
  rw [if_neg (not_lt.mpr hk)]

/-- Helper: `‖invSqrtAdvBilin a v hsum‖ ≤ l1Norm a * ‖v‖`. -/
lemma invSqrtAdvBilin_norm_le_l1_left {a : Velocity} (ha : Summable (fun l => ‖a.val l‖))
    (v : Velocity) (hsum) :
    ‖invSqrtAdvBilin a v hsum‖ ≤ l1Norm a * ‖v‖ := by
  have h := (invSqrtAdvBilin_summable_of_l1_left ha v).2
  have hsq : ‖invSqrtAdvBilin a v hsum‖ ^ 2 ≤ (l1Norm a * ‖v‖) ^ 2 := by
    rw [vel_norm_sq]; exact h
  have hnn : 0 ≤ l1Norm a * ‖v‖ := mul_nonneg (tsum_nonneg fun _ => norm_nonneg _) (norm_nonneg v)
  nlinarith [norm_nonneg (invSqrtAdvBilin a v hsum)]

/-- Helper: `‖invSqrtAdvBilin u v hsum‖ ≤ ‖u‖ * l1Norm v`. -/
lemma invSqrtAdvBilin_norm_le_l1_right (u : Velocity) {v : Velocity}
    (hv : Summable (fun l => ‖v.val l‖)) (hsum) :
    ‖invSqrtAdvBilin u v hsum‖ ≤ ‖u‖ * l1Norm v := by
  have h := (invSqrtAdvBilin_summable_of_l1_right u hv).2
  have hsq : ‖invSqrtAdvBilin u v hsum‖ ^ 2 ≤ (‖u‖ * l1Norm v) ^ 2 := by
    rw [vel_norm_sq]; exact h
  have hnn : 0 ≤ ‖u‖ * l1Norm v := mul_nonneg (norm_nonneg u) (tsum_nonneg fun _ => norm_nonneg _)
  nlinarith [norm_nonneg (invSqrtAdvBilin u v hsum)]

/-- Helper: `invSqrtAdvBilin` bilinear subtraction identity. -/
lemma invSqrtAdvBilin_sub_split {a₁ a₂ v₁ v₂ : Velocity} (h1 h2 hda hdv) :
    invSqrtAdvBilin a₁ v₁ h1 - invSqrtAdvBilin a₂ v₂ h2 =
      invSqrtAdvBilin (a₁ - a₂) v₁ hda + invSqrtAdvBilin a₂ (v₁ - v₂) hdv := by
  refine vel_ext_mode fun k => ?_
  change (if k = 0 then (0 : FourierVector) else ((Real.sqrt (eigenvalue k))⁻¹ : ℂ) • advBilinCoeff a₁ v₁ k) -
      (if k = 0 then 0 else ((Real.sqrt (eigenvalue k))⁻¹ : ℂ) • advBilinCoeff a₂ v₂ k) =
    (if k = 0 then 0 else ((Real.sqrt (eigenvalue k))⁻¹ : ℂ) • advBilinCoeff (a₁ - a₂) v₁ k) +
      (if k = 0 then 0 else ((Real.sqrt (eigenvalue k))⁻¹ : ℂ) • advBilinCoeff a₂ (v₁ - v₂) k)
  by_cases hk : k = 0
  · subst hk; simp
  · rw [if_neg hk, if_neg hk, if_neg hk, if_neg hk, ← smul_sub, ← smul_add]
    congr 1
    have hL : advBilinCoeff a₁ v₁ k = advBilinCoeff (a₁ - a₂) v₁ k + advBilinCoeff a₂ v₁ k := by
      have := advBilinCoeff_add_left (a₁ - a₂) a₂ v₁ k
      rwa [sub_add_cancel] at this
    have hR : advBilinCoeff a₂ v₁ k = advBilinCoeff a₂ (v₁ - v₂) k + advBilinCoeff a₂ v₂ k := by
      have := advBilinCoeff_add_right a₂ (v₁ - v₂) v₂ k
      rwa [sub_add_cancel] at this
    rw [hL, hR]; abel

/-- Global uniform norm bound on `sevenBlockF`. -/
lemma sevenBlockF_bounded (P : PrepParams) : Bornology.IsBounded (Set.range P.sevenBlockF) := by
  have hRnn : 0 ≤ P.R := le_of_lt P.hR
  have h1 : ∀ u, ‖P.blockF1 u‖ ≤ 22 * P.LP * P.R := fun u =>
    le_trans (invSqrtScale_norm_le _)
      (radialCutMap_norm_le P.hR P.hepsP_pos P.hLP_pos (P.lowAdvOp_tildeA_opNorm_le u) _)
  have h2 : ∀ u, ‖P.blockF2 u‖ ≤ 22 * P.LQ * P.R := fun u =>
    le_trans (invSqrtScale_norm_le _)
      (radialCutMapPlus_norm_le P.hR P.hepsQ_pos P.hLQ_pos (P.midAdvOp_tildeA_opNorm_le u) _)
  have h3 : ∀ u, ‖P.blockF3 u‖ ≤ Real.sqrt (P.N : ℝ) * (latConst 3 * P.R) * P.R := fun u => by
    have ha := (tildeA_l1_le P.K₀ hRnn u).2
    have hq : ‖P.psiQ u‖ ≤ P.R :=
      norm_le_of_mem_sobolevBall (by norm_num) hRnn (weightedSobolevProj_mem_sobolevBall _ _ _ _ _ _ u)
    calc ‖P.blockF3 u‖ ≤ ‖P.blockB3 u‖ := invSqrtScale_norm_le _
      _ ≤ Real.sqrt (P.N : ℝ) * l1Norm (tildeA P.K₀ P.R u) * ‖P.psiQ u‖ := maskAdvBilin_norm_le _ _ _ _ _ _
      _ ≤ Real.sqrt (P.N : ℝ) * (latConst 3 * P.R) * P.R :=
          mul_le_mul (mul_le_mul_of_nonneg_left ha (Real.sqrt_nonneg _)) hq (norm_nonneg _)
            (mul_nonneg (Real.sqrt_nonneg _) (mul_nonneg (latConst_nonneg 3) hRnn))
  have h4 : ∀ u, ‖P.blockF4 u‖ ≤ Real.sqrt ((2 * P.N : ℕ) : ℝ) * (latConst 3 * P.R) * P.R := fun u => by
    have ha := (tildeA_l1_le P.K₀ hRnn u).2
    have hp : ‖P.psiP u‖ ≤ P.R :=
      norm_le_of_mem_sobolevBall (by norm_num) hRnn (weightedSobolevProj_mem_sobolevBall _ _ _ _ _ _ u)
    calc ‖P.blockF4 u‖ ≤ ‖P.blockB4 u‖ := invSqrtScale_norm_le _
      _ ≤ Real.sqrt ((2 * P.N : ℕ) : ℝ) * l1Norm (tildeA P.K₀ P.R u) * ‖P.psiP u‖ := maskAdvBilin_norm_le _ _ _ _ _ _
      _ ≤ Real.sqrt ((2 * P.N : ℕ) : ℝ) * (latConst 3 * P.R) * P.R :=
          mul_le_mul (mul_le_mul_of_nonneg_left ha (Real.sqrt_nonneg _)) hp (norm_nonneg _)
            (mul_nonneg (Real.sqrt_nonneg _) (mul_nonneg (latConst_nonneg 3) hRnn))
  have h5 : ∀ u, ‖P.blockF5 u‖ ≤ (latConst 3 * P.R) * P.R := fun u => by
    have ha := (tildeA_l1_le P.K₀ hRnn u).2
    have ha1 := (tildeA_l1_le P.K₀ hRnn u).1
    have hu : ‖midProj P.N (2 * P.N) (sobolevProj 3 P.R u)‖ ≤ P.R := by
      have hm : ‖midProj P.N (2 * P.N) (sobolevProj 3 P.R u)‖ ≤ ‖sobolevProj 3 P.R u‖ := by
        unfold midProj; exact maskProj_norm_le _ _ _
      exact le_trans hm (norm_le_of_mem_sobolevBall (by norm_num) hRnn (sobolevProj_mem 3 P.R u))
    have hhi : ‖P.blockF5 u‖ ≤
        ‖invSqrtAdvBilin (tildeA P.K₀ P.R u) (midProj P.N (2 * P.N) (sobolevProj 3 P.R u))
          (invSqrtAdvBilin_summable_of_l1_left ha1 _).1‖ := by
      unfold blockF5 hiProj; exact maskProj_norm_le _ _ _
    exact le_trans hhi (le_trans (invSqrtAdvBilin_norm_le_l1_left ha1 _ _)
      (mul_le_mul ha hu (norm_nonneg _) (mul_nonneg (latConst_nonneg 3) hRnn)))
  have h6 : ∀ u, ‖P.blockF6 u‖ ≤ (latConst 3 * P.R) * P.R := fun u => by
    have ha := (tildeA_l1_le P.K₀ hRnn u).2
    have ha1 := (tildeA_l1_le P.K₀ hRnn u).1
    have hh : ‖tildeH (2 * P.N) P.R u‖ ≤ P.R :=
      norm_le_of_mem_sobolevBall (by norm_num) hRnn (tildeH_mem_sobolevBall _ _ u)
    exact le_trans (invSqrtAdvBilin_norm_le_l1_left ha1 _ _)
      (mul_le_mul ha hh (norm_nonneg _) (mul_nonneg (latConst_nonneg 3) hRnn))
  have h7 : ∀ u, ‖P.blockF7 u‖ ≤ (latConst 3 * P.R) * P.R := fun u => by
    have hm := maskProj_mem_sobolevBall (P := fun k => ((P.K₀ : ℝ) ^ 2) < eigenvalue k)
      (fun k => by rw [eigenvalue_neg]) (sobolevProj_mem 3 P.R u)
    have hl1_pair := summable_l1_of_hasSobolev (by norm_num : (1 : ℝ) < 3) hm.1
    have hl1 : l1Norm (cutHighProj P.K₀ (sobolevProj 3 P.R u)) ≤ latConst 3 * P.R :=
      le_trans hl1_pair.2
        (mul_le_mul_of_nonneg_left (sobolevNorm_le_of_mem_sobolevBall hRnn hm) (latConst_nonneg 3))
    have hu : ‖sobolevProj 3 P.R u‖ ≤ P.R :=
      norm_le_of_mem_sobolevBall (by norm_num) hRnn (sobolevProj_mem 3 P.R u)
    exact le_trans (invSqrtAdvBilin_norm_le_l1_left hl1_pair.1 _ _)
      (mul_le_mul hl1 hu (norm_nonneg _) (mul_nonneg (latConst_nonneg 3) hRnn))
  rw [Metric.isBounded_iff_subset_closedBall 0]
  refine ⟨22 * P.LP * P.R + 22 * P.LQ * P.R + Real.sqrt (P.N : ℝ) * (latConst 3 * P.R) * P.R +
      Real.sqrt ((2 * P.N : ℕ) : ℝ) * (latConst 3 * P.R) * P.R + 3 * ((latConst 3 * P.R) * P.R), ?_⟩
  rintro _ ⟨u, rfl⟩
  rw [Metric.mem_closedBall, dist_zero_right]
  unfold sevenBlockF
  have ht1 := norm_add_le (P.blockF1 u + P.blockF2 u + P.blockF3 u + P.blockF4 u + P.blockF5 u + P.blockF6 u) (P.blockF7 u)
  have ht2 := norm_add_le (P.blockF1 u + P.blockF2 u + P.blockF3 u + P.blockF4 u + P.blockF5 u) (P.blockF6 u)
  have ht3 := norm_add_le (P.blockF1 u + P.blockF2 u + P.blockF3 u + P.blockF4 u) (P.blockF5 u)
  have ht4 := norm_add_le (P.blockF1 u + P.blockF2 u + P.blockF3 u) (P.blockF4 u)
  have ht5 := norm_add_le (P.blockF1 u + P.blockF2 u) (P.blockF3 u)
  have ht6 := norm_add_le (P.blockF1 u) (P.blockF2 u)
  linarith [h1 u, h2 u, h3 u, h4 u, h5 u, h6 u, h7 u]

lemma radialCutMap_sub_split {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]
    (r₀ ε L : ℝ) (T₁ T₂ : E →L[ℝ] E) (p₁ p₂ : E) :
    radialCutMap r₀ ε L T₁ p₁ - radialCutMap r₀ ε L T₂ p₂ =
      (radialCutMap r₀ ε L T₁ p₁ - radialCutMap r₀ ε L T₁ p₂) +
      (T₁ (radialCutPhiMap r₀ p₂) - T₂ (radialCutPhiMap r₀ p₂)) := by
  unfold radialCutMap radialCutPhiMap
  rw [map_smul, map_smul]; abel

lemma radialCutMapPlus_sub_split {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]
    (r₀ ε L : ℝ) (T₁ T₂ : E →L[ℝ] E) (p₁ p₂ : E) :
    radialCutMapPlus r₀ ε L T₁ p₁ - radialCutMapPlus r₀ ε L T₂ p₂ =
      (radialCutMapPlus r₀ ε L T₁ p₁ - radialCutMapPlus r₀ ε L T₁ p₂) +
      (T₁ (radialCutPhiMap r₀ p₂) - T₂ (radialCutPhiMap r₀ p₂)) := by
  unfold radialCutMapPlus radialCutPhiMap
  rw [map_smul, map_smul]; abel

lemma radialCutMap_sub_same {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]
    (r₀ ε L : ℝ) (T : E →L[ℝ] E) (p₁ p₂ : E) :
    radialCutMap r₀ ε L T p₁ - radialCutMap r₀ ε L T p₂ =
      T (radialCutPhiMap r₀ p₁ - radialCutPhiMap r₀ p₂) -
      L • (radialCutPsiMap r₀ ε p₁ - radialCutPsiMap r₀ ε p₂) := by
  unfold radialCutMap radialCutPhiMap radialCutPsiMap
  rw [map_sub, map_smul, map_smul, smul_sub, mul_smul, mul_smul]; abel

lemma radialCutMapPlus_sub_same {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]
    (r₀ ε L : ℝ) (T : E →L[ℝ] E) (p₁ p₂ : E) :
    radialCutMapPlus r₀ ε L T p₁ - radialCutMapPlus r₀ ε L T p₂ =
      T (radialCutPhiMap r₀ p₁ - radialCutPhiMap r₀ p₂) +
      L • (radialCutPsiMap r₀ ε p₁ - radialCutPsiMap r₀ ε p₂) := by
  unfold radialCutMapPlus radialCutPhiMap radialCutPsiMap
  rw [map_sub, map_smul, map_smul, smul_sub, mul_smul, mul_smul]; abel

set_option maxHeartbeats 800000 in
/-- Global Lipschitzness of `sevenBlockF`. -/
lemma sevenBlockF_lipschitz (P : PrepParams) : ∃ L : ℝ≥0, LipschitzWith L P.sevenBlockF := by
  have hRnn : 0 ≤ P.R := le_of_lt P.hR
  obtain ⟨Cφ, hCφ⟩ := radialCutPhiMap_lipschitz (E := Velocity) P.hR
  obtain ⟨CψP, hCψP⟩ := radialCutPsiMap_lipschitz (E := Velocity) P.hR P.hepsP_pos
  obtain ⟨CψQ, hCψQ⟩ := radialCutPsiMap_lipschitz (E := Velocity) P.hR P.hepsQ_pos
  obtain ⟨LψP, hLψP⟩ := P.psiP_lipschitz
  obtain ⟨LψQ, hLψQ⟩ := P.psiQ_lipschitz
  -- Block 1 Lipschitz
  have hL1 : ∃ L : ℝ≥0, LipschitzWith L P.blockF1 := by
    let C1 : ℝ := P.LP * (Cφ : ℝ) + P.LP * (CψP : ℝ) + Real.sqrt (P.N : ℝ) * (2 * (P.K₀ : ℝ) + 1) * (4 * P.R)
    refine ⟨⟨C1, by have := P.hLP_pos; positivity⟩, LipschitzWith.of_dist_le_mul fun u₁ u₂ => ?_⟩
    rw [dist_eq_norm, dist_eq_norm]
    change ‖P.blockF1 u₁ - P.blockF1 u₂‖ ≤ C1 * ‖u₁ - u₂‖
    have hinv : ‖P.blockF1 u₁ - P.blockF1 u₂‖ ≤ ‖P.blockB1 u₁ - P.blockB1 u₂‖ := by
      unfold blockF1; rw [← map_sub]; exact invSqrtScale_norm_le _
    set p₁ := lowProjCLM P.N u₁
    set p₂ := lowProjCLM P.N u₂
    set a₁ := tildeA P.K₀ P.R u₁
    set a₂ := tildeA P.K₀ P.R u₂
    have ha₁ := (tildeA_l1_le P.K₀ hRnn u₁).1
    have ha₂ := (tildeA_l1_le P.K₀ hRnn u₂).1
    have hda := (tildeA_l1_sub_le P.K₀ P.R u₁ u₂).1
    have hdecomp : P.blockB1 u₁ - P.blockB1 u₂ =
        (lowAdvOp P.N a₁ ha₁ (radialCutPhiMap P.R p₁ - radialCutPhiMap P.R p₂) -
          P.LP • (radialCutPsiMap P.R P.epsP p₁ - radialCutPsiMap P.R P.epsP p₂)) +
        lowAdvOp P.N (a₁ - a₂) hda (radialCutPhiMap P.R p₂) := by
      have h1 := radialCutMap_sub_split P.R P.epsP P.LP (lowAdvOp P.N a₁ ha₁) (lowAdvOp P.N a₂ ha₂) p₁ p₂
      have h2 := radialCutMap_sub_same P.R P.epsP P.LP (lowAdvOp P.N a₁ ha₁) p₁ p₂
      have h3 : lowAdvOp P.N a₁ ha₁ (radialCutPhiMap P.R p₂) - lowAdvOp P.N a₂ ha₂ (radialCutPhiMap P.R p₂) =
          lowAdvOp P.N (a₁ - a₂) hda (radialCutPhiMap P.R p₂) :=
        maskAdvBilin_sub_left (fun k => eigenvalue k ≤ (P.N : ℝ)) (fun k => by rw [eigenvalue_neg])
          (fun _ h => h) ha₁ ha₂ hda (lowProjCLM P.N (radialCutPhiMap P.R p₂))
      change radialCutMap P.R P.epsP P.LP (lowAdvOp P.N a₁ ha₁) p₁ -
        radialCutMap P.R P.epsP P.LP (lowAdvOp P.N a₂ ha₂) p₂ = _
      exact h1.trans (congrArg₂ (· + ·) h2 h3)
    have hp_diff : ‖p₁ - p₂‖ ≤ ‖u₁ - u₂‖ := by
      rw [← map_sub]; exact maskProj_norm_le _ _ _
    have hta : ‖lowAdvOp P.N a₁ ha₁ (radialCutPhiMap P.R p₁ - radialCutPhiMap P.R p₂)‖ ≤
        P.LP * (Cφ : ℝ) * ‖u₁ - u₂‖ := by
      have hφ := hCφ.dist_le_mul p₁ p₂
      rw [dist_eq_norm, dist_eq_norm] at hφ
      calc ‖lowAdvOp P.N a₁ ha₁ (radialCutPhiMap P.R p₁ - radialCutPhiMap P.R p₂)‖
          ≤ ‖lowAdvOp P.N a₁ ha₁‖ * ‖radialCutPhiMap P.R p₁ - radialCutPhiMap P.R p₂‖ := (lowAdvOp P.N a₁ ha₁).le_opNorm _
        _ ≤ P.LP * ((Cφ : ℝ) * ‖p₁ - p₂‖) :=
            mul_le_mul (P.lowAdvOp_tildeA_opNorm_le u₁) hφ (norm_nonneg _) (le_of_lt P.hLP_pos)
        _ ≤ P.LP * ((Cφ : ℝ) * ‖u₁ - u₂‖) :=
            mul_le_mul_of_nonneg_left (mul_le_mul_of_nonneg_left hp_diff Cφ.coe_nonneg) (le_of_lt P.hLP_pos)
        _ = P.LP * (Cφ : ℝ) * ‖u₁ - u₂‖ := by ring
    have htb : ‖P.LP • (radialCutPsiMap P.R P.epsP p₁ - radialCutPsiMap P.R P.epsP p₂)‖ ≤
        P.LP * (CψP : ℝ) * ‖u₁ - u₂‖ := by
      have hψ := hCψP.dist_le_mul p₁ p₂
      rw [dist_eq_norm, dist_eq_norm] at hψ
      rw [norm_smul, Real.norm_eq_abs, abs_of_pos P.hLP_pos]
      calc P.LP * ‖radialCutPsiMap P.R P.epsP p₁ - radialCutPsiMap P.R P.epsP p₂‖
          ≤ P.LP * ((CψP : ℝ) * ‖p₁ - p₂‖) := mul_le_mul_of_nonneg_left hψ (le_of_lt P.hLP_pos)
        _ ≤ P.LP * ((CψP : ℝ) * ‖u₁ - u₂‖) :=
            mul_le_mul_of_nonneg_left (mul_le_mul_of_nonneg_left hp_diff CψP.coe_nonneg) (le_of_lt P.hLP_pos)
        _ = P.LP * (CψP : ℝ) * ‖u₁ - u₂‖ := by ring
    have htc : ‖lowAdvOp P.N (a₁ - a₂) hda (radialCutPhiMap P.R p₂)‖ ≤
        Real.sqrt (P.N : ℝ) * (2 * (P.K₀ : ℝ) + 1) * (4 * P.R) * ‖u₁ - u₂‖ := by
      have hl1 : l1Norm (a₁ - a₂) ≤ (2 * (P.K₀ : ℝ) + 1) * ‖u₁ - u₂‖ :=
        le_trans (tildeA_l1_sub_le P.K₀ P.R u₁ u₂).2
          (mul_le_mul_of_nonneg_left (maskProj_norm_le _ _ _) (by positivity))
      calc ‖lowAdvOp P.N (a₁ - a₂) hda (radialCutPhiMap P.R p₂)‖
          ≤ ‖lowAdvOp P.N (a₁ - a₂) hda‖ * ‖radialCutPhiMap P.R p₂‖ := (lowAdvOp P.N (a₁ - a₂) hda).le_opNorm _
        _ ≤ (Real.sqrt (P.N : ℝ) * l1Norm (a₁ - a₂)) * (4 * P.R) :=
            mul_le_mul (lowAdvOp_norm_le P.N _ hda) (radialCutPhiMap_norm_le P.hR p₂) (norm_nonneg _)
              (mul_nonneg (Real.sqrt_nonneg _) (tsum_nonneg fun _ => norm_nonneg _))
        _ ≤ (Real.sqrt (P.N : ℝ) * ((2 * (P.K₀ : ℝ) + 1) * ‖u₁ - u₂‖)) * (4 * P.R) :=
            mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left hl1 (Real.sqrt_nonneg _)) (by positivity)
        _ = Real.sqrt (P.N : ℝ) * (2 * (P.K₀ : ℝ) + 1) * (4 * P.R) * ‖u₁ - u₂‖ := by ring
    have hB : ‖P.blockB1 u₁ - P.blockB1 u₂‖ ≤ C1 * ‖u₁ - u₂‖ := by
      rw [hdecomp]
      have htri1 := norm_add_le
        (lowAdvOp P.N a₁ ha₁ (radialCutPhiMap P.R p₁ - radialCutPhiMap P.R p₂) -
          P.LP • (radialCutPsiMap P.R P.epsP p₁ - radialCutPsiMap P.R P.epsP p₂))
        (lowAdvOp P.N (a₁ - a₂) hda (radialCutPhiMap P.R p₂))
      have htri2 := norm_sub_le
        (lowAdvOp P.N a₁ ha₁ (radialCutPhiMap P.R p₁ - radialCutPhiMap P.R p₂))
        (P.LP • (radialCutPsiMap P.R P.epsP p₁ - radialCutPsiMap P.R P.epsP p₂))
      dsimp only [C1]; linarith
    exact le_trans hinv hB
  -- Block 2 Lipschitz
  have hL2 : ∃ L : ℝ≥0, LipschitzWith L P.blockF2 := by
    let C2 : ℝ := P.LQ * (Cφ : ℝ) + P.LQ * (CψQ : ℝ) + Real.sqrt ((2 * P.N : ℕ) : ℝ) * (2 * (P.K₀ : ℝ) + 1) * (4 * P.R)
    refine ⟨⟨C2, by have := P.hLQ_pos; positivity⟩, LipschitzWith.of_dist_le_mul fun u₁ u₂ => ?_⟩
    rw [dist_eq_norm, dist_eq_norm]
    change ‖P.blockF2 u₁ - P.blockF2 u₂‖ ≤ C2 * ‖u₁ - u₂‖
    have hinv : ‖P.blockF2 u₁ - P.blockF2 u₂‖ ≤ ‖P.blockB2 u₁ - P.blockB2 u₂‖ := by
      unfold blockF2; rw [← map_sub]; exact invSqrtScale_norm_le _
    set q₁ := midProj P.N (2 * P.N) u₁
    set q₂ := midProj P.N (2 * P.N) u₂
    set a₁ := tildeA P.K₀ P.R u₁
    set a₂ := tildeA P.K₀ P.R u₂
    have ha₁ := (tildeA_l1_le P.K₀ hRnn u₁).1
    have ha₂ := (tildeA_l1_le P.K₀ hRnn u₂).1
    have hda := (tildeA_l1_sub_le P.K₀ P.R u₁ u₂).1
    have hdecomp : P.blockB2 u₁ - P.blockB2 u₂ =
        (midAdvOp P.N a₁ ha₁ (radialCutPhiMap P.R q₁ - radialCutPhiMap P.R q₂) +
          P.LQ • (radialCutPsiMap P.R P.epsQ q₁ - radialCutPsiMap P.R P.epsQ q₂)) +
        midAdvOp P.N (a₁ - a₂) hda (radialCutPhiMap P.R q₂) := by
      have h1 := radialCutMapPlus_sub_split P.R P.epsQ P.LQ (midAdvOp P.N a₁ ha₁) (midAdvOp P.N a₂ ha₂) q₁ q₂
      have h2 := radialCutMapPlus_sub_same P.R P.epsQ P.LQ (midAdvOp P.N a₁ ha₁) q₁ q₂
      have h3 : midAdvOp P.N a₁ ha₁ (radialCutPhiMap P.R q₂) - midAdvOp P.N a₂ ha₂ (radialCutPhiMap P.R q₂) =
          midAdvOp P.N (a₁ - a₂) hda (radialCutPhiMap P.R q₂) :=
        maskAdvBilin_sub_left (fun k => (P.N : ℝ) < eigenvalue k ∧ eigenvalue k ≤ ((2 * P.N : ℕ) : ℝ))
          (fun k => by rw [eigenvalue_neg]) (fun _ h => h.2) ha₁ ha₂ hda (midProj P.N (2 * P.N) (radialCutPhiMap P.R q₂))
      change radialCutMapPlus P.R P.epsQ P.LQ (midAdvOp P.N a₁ ha₁) q₁ -
        radialCutMapPlus P.R P.epsQ P.LQ (midAdvOp P.N a₂ ha₂) q₂ = _
      exact h1.trans (congrArg₂ (· + ·) h2 h3)
    have hq_diff : ‖q₁ - q₂‖ ≤ ‖u₁ - u₂‖ := by
      rw [← map_sub]; unfold midProj; exact maskProj_norm_le _ _ _
    have hta : ‖midAdvOp P.N a₁ ha₁ (radialCutPhiMap P.R q₁ - radialCutPhiMap P.R q₂)‖ ≤
        P.LQ * (Cφ : ℝ) * ‖u₁ - u₂‖ := by
      have hφ := hCφ.dist_le_mul q₁ q₂
      rw [dist_eq_norm, dist_eq_norm] at hφ
      calc ‖midAdvOp P.N a₁ ha₁ (radialCutPhiMap P.R q₁ - radialCutPhiMap P.R q₂)‖
          ≤ ‖midAdvOp P.N a₁ ha₁‖ * ‖radialCutPhiMap P.R q₁ - radialCutPhiMap P.R q₂‖ := (midAdvOp P.N a₁ ha₁).le_opNorm _
        _ ≤ P.LQ * ((Cφ : ℝ) * ‖q₁ - q₂‖) :=
            mul_le_mul (P.midAdvOp_tildeA_opNorm_le u₁) hφ (norm_nonneg _) (le_of_lt P.hLQ_pos)
        _ ≤ P.LQ * ((Cφ : ℝ) * ‖u₁ - u₂‖) :=
            mul_le_mul_of_nonneg_left (mul_le_mul_of_nonneg_left hq_diff Cφ.coe_nonneg) (le_of_lt P.hLQ_pos)
        _ = P.LQ * (Cφ : ℝ) * ‖u₁ - u₂‖ := by ring
    have htb : ‖P.LQ • (radialCutPsiMap P.R P.epsQ q₁ - radialCutPsiMap P.R P.epsQ q₂)‖ ≤
        P.LQ * (CψQ : ℝ) * ‖u₁ - u₂‖ := by
      have hψ := hCψQ.dist_le_mul q₁ q₂
      rw [dist_eq_norm, dist_eq_norm] at hψ
      rw [norm_smul, Real.norm_eq_abs, abs_of_pos P.hLQ_pos]
      calc P.LQ * ‖radialCutPsiMap P.R P.epsQ q₁ - radialCutPsiMap P.R P.epsQ q₂‖
          ≤ P.LQ * ((CψQ : ℝ) * ‖q₁ - q₂‖) := mul_le_mul_of_nonneg_left hψ (le_of_lt P.hLQ_pos)
        _ ≤ P.LQ * ((CψQ : ℝ) * ‖u₁ - u₂‖) :=
            mul_le_mul_of_nonneg_left (mul_le_mul_of_nonneg_left hq_diff CψQ.coe_nonneg) (le_of_lt P.hLQ_pos)
        _ = P.LQ * (CψQ : ℝ) * ‖u₁ - u₂‖ := by ring
    have htc : ‖midAdvOp P.N (a₁ - a₂) hda (radialCutPhiMap P.R q₂)‖ ≤
        Real.sqrt ((2 * P.N : ℕ) : ℝ) * (2 * (P.K₀ : ℝ) + 1) * (4 * P.R) * ‖u₁ - u₂‖ := by
      have hl1 : l1Norm (a₁ - a₂) ≤ (2 * (P.K₀ : ℝ) + 1) * ‖u₁ - u₂‖ :=
        le_trans (tildeA_l1_sub_le P.K₀ P.R u₁ u₂).2
          (mul_le_mul_of_nonneg_left (maskProj_norm_le _ _ _) (by positivity))
      calc ‖midAdvOp P.N (a₁ - a₂) hda (radialCutPhiMap P.R q₂)‖
          ≤ ‖midAdvOp P.N (a₁ - a₂) hda‖ * ‖radialCutPhiMap P.R q₂‖ := (midAdvOp P.N (a₁ - a₂) hda).le_opNorm _
        _ ≤ (Real.sqrt ((2 * P.N : ℕ) : ℝ) * l1Norm (a₁ - a₂)) * (4 * P.R) :=
            mul_le_mul (midAdvOp_norm_le P.N _ hda) (radialCutPhiMap_norm_le P.hR q₂) (norm_nonneg _)
              (mul_nonneg (Real.sqrt_nonneg _) (tsum_nonneg fun _ => norm_nonneg _))
        _ ≤ (Real.sqrt ((2 * P.N : ℕ) : ℝ) * ((2 * (P.K₀ : ℝ) + 1) * ‖u₁ - u₂‖)) * (4 * P.R) :=
            mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left hl1 (Real.sqrt_nonneg _)) (by positivity)
        _ = Real.sqrt ((2 * P.N : ℕ) : ℝ) * (2 * (P.K₀ : ℝ) + 1) * (4 * P.R) * ‖u₁ - u₂‖ := by ring
    have hB : ‖P.blockB2 u₁ - P.blockB2 u₂‖ ≤ C2 * ‖u₁ - u₂‖ := by
      rw [hdecomp]
      have htri1 := norm_add_le
        (midAdvOp P.N a₁ ha₁ (radialCutPhiMap P.R q₁ - radialCutPhiMap P.R q₂) +
          P.LQ • (radialCutPsiMap P.R P.epsQ q₁ - radialCutPsiMap P.R P.epsQ q₂))
        (midAdvOp P.N (a₁ - a₂) hda (radialCutPhiMap P.R q₂))
      have htri2 := norm_add_le
        (midAdvOp P.N a₁ ha₁ (radialCutPhiMap P.R q₁ - radialCutPhiMap P.R q₂))
        (P.LQ • (radialCutPsiMap P.R P.epsQ q₁ - radialCutPsiMap P.R P.epsQ q₂))
      dsimp only [C2]; linarith
    exact le_trans hinv hB
  -- Block 3 Lipschitz
  have hL3 : ∃ L : ℝ≥0, LipschitzWith L P.blockF3 := by
    let C3 : ℝ := Real.sqrt (P.N : ℝ) * ((2 * (P.K₀ : ℝ) + 1) * P.R + (latConst 3 * P.R) * (LψQ : ℝ))
    refine ⟨⟨C3, mul_nonneg (Real.sqrt_nonneg _) (add_nonneg (by positivity)
      (mul_nonneg (mul_nonneg (latConst_nonneg 3) hRnn) LψQ.coe_nonneg))⟩,
      LipschitzWith.of_dist_le_mul fun u₁ u₂ => ?_⟩
    rw [dist_eq_norm, dist_eq_norm]
    change ‖P.blockF3 u₁ - P.blockF3 u₂‖ ≤ C3 * ‖u₁ - u₂‖
    have hinv : ‖P.blockF3 u₁ - P.blockF3 u₂‖ ≤ ‖P.blockB3 u₁ - P.blockB3 u₂‖ := by
      unfold blockF3; rw [← map_sub]; exact invSqrtScale_norm_le _
    set a₁ := tildeA P.K₀ P.R u₁; set a₂ := tildeA P.K₀ P.R u₂
    have ha₁ := (tildeA_l1_le P.K₀ hRnn u₁).1; have ha₂ := (tildeA_l1_le P.K₀ hRnn u₂).1
    have hda := (tildeA_l1_sub_le P.K₀ P.R u₁ u₂).1
    have hdecomp : P.blockB3 u₁ - P.blockB3 u₂ =
        maskAdvBilin (fun m => eigenvalue m ≤ (P.N : ℝ)) (fun m => by rw [eigenvalue_neg]) (fun _ h => h)
          (a₁ - a₂) hda (P.psiQ u₁) +
        maskAdvBilin (fun m => eigenvalue m ≤ (P.N : ℝ)) (fun m => by rw [eigenvalue_neg]) (fun _ h => h)
          a₂ ha₂ (P.psiQ u₁ - P.psiQ u₂) := by
      unfold blockB3
      have hL := maskAdvBilin_sub_left (fun m => eigenvalue m ≤ (P.N : ℝ)) (fun m => by rw [eigenvalue_neg])
        (fun _ h => h) ha₁ ha₂ hda (P.psiQ u₁)
      have hR : maskAdvBilin (fun m => eigenvalue m ≤ (P.N : ℝ)) (fun m => by rw [eigenvalue_neg])
          (fun _ h => h) a₂ ha₂ (P.psiQ u₁) -
          maskAdvBilin (fun m => eigenvalue m ≤ (P.N : ℝ)) (fun m => by rw [eigenvalue_neg])
          (fun _ h => h) a₂ ha₂ (P.psiQ u₂) =
          maskAdvBilin (fun m => eigenvalue m ≤ (P.N : ℝ)) (fun m => by rw [eigenvalue_neg])
          (fun _ h => h) a₂ ha₂ (P.psiQ u₁ - P.psiQ u₂) := by
        have := maskAdvBilin_add_right (fun m => eigenvalue m ≤ (P.N : ℝ)) (fun m => by rw [eigenvalue_neg])
          (fun _ h => h) a₂ ha₂ (P.psiQ u₁ - P.psiQ u₂) (P.psiQ u₂)
        rw [sub_add_cancel] at this; exact eq_sub_of_add_eq this.symm |>.symm
      rw [← hL, ← hR]; abel
    have ht1 : ‖maskAdvBilin (fun m => eigenvalue m ≤ (P.N : ℝ)) (fun m => by rw [eigenvalue_neg])
        (fun _ h => h) (a₁ - a₂) hda (P.psiQ u₁)‖ ≤
        Real.sqrt (P.N : ℝ) * (2 * (P.K₀ : ℝ) + 1) * P.R * ‖u₁ - u₂‖ := by
      have hl1 : l1Norm (a₁ - a₂) ≤ (2 * (P.K₀ : ℝ) + 1) * ‖u₁ - u₂‖ :=
        le_trans (tildeA_l1_sub_le P.K₀ P.R u₁ u₂).2
          (mul_le_mul_of_nonneg_left (maskProj_norm_le _ _ _) (by positivity))
      have hq : ‖P.psiQ u₁‖ ≤ P.R :=
        norm_le_of_mem_sobolevBall (by norm_num) hRnn (weightedSobolevProj_mem_sobolevBall _ _ _ _ _ _ u₁)
      calc _ ≤ Real.sqrt (P.N : ℝ) * l1Norm (a₁ - a₂) * ‖P.psiQ u₁‖ := maskAdvBilin_norm_le _ _ _ _ _ _
        _ ≤ Real.sqrt (P.N : ℝ) * ((2 * (P.K₀ : ℝ) + 1) * ‖u₁ - u₂‖) * P.R :=
            mul_le_mul (mul_le_mul_of_nonneg_left hl1 (Real.sqrt_nonneg _)) hq (norm_nonneg _)
              (by positivity)
        _ = Real.sqrt (P.N : ℝ) * (2 * (P.K₀ : ℝ) + 1) * P.R * ‖u₁ - u₂‖ := by ring
    have ht2 : ‖maskAdvBilin (fun m => eigenvalue m ≤ (P.N : ℝ)) (fun m => by rw [eigenvalue_neg])
        (fun _ h => h) a₂ ha₂ (P.psiQ u₁ - P.psiQ u₂)‖ ≤
        Real.sqrt (P.N : ℝ) * (latConst 3 * P.R) * (LψQ : ℝ) * ‖u₁ - u₂‖ := by
      have hq := hLψQ.dist_le_mul u₁ u₂; rw [dist_eq_norm, dist_eq_norm] at hq
      calc _ ≤ Real.sqrt (P.N : ℝ) * l1Norm a₂ * ‖P.psiQ u₁ - P.psiQ u₂‖ := maskAdvBilin_norm_le _ _ _ _ _ _
        _ ≤ Real.sqrt (P.N : ℝ) * (latConst 3 * P.R) * ((LψQ : ℝ) * ‖u₁ - u₂‖) :=
            mul_le_mul (mul_le_mul_of_nonneg_left (tildeA_l1_le P.K₀ hRnn u₂).2 (Real.sqrt_nonneg _))
              hq (norm_nonneg _) (mul_nonneg (Real.sqrt_nonneg _) (mul_nonneg (latConst_nonneg 3) hRnn))
        _ = Real.sqrt (P.N : ℝ) * (latConst 3 * P.R) * (LψQ : ℝ) * ‖u₁ - u₂‖ := by ring
    have hB : ‖P.blockB3 u₁ - P.blockB3 u₂‖ ≤ C3 * ‖u₁ - u₂‖ := by
      rw [hdecomp]
      have htri := norm_add_le
        (maskAdvBilin (fun m => eigenvalue m ≤ (P.N : ℝ)) (fun m => by rw [eigenvalue_neg]) (fun _ h => h) (a₁ - a₂) hda (P.psiQ u₁))
        (maskAdvBilin (fun m => eigenvalue m ≤ (P.N : ℝ)) (fun m => by rw [eigenvalue_neg]) (fun _ h => h) a₂ ha₂ (P.psiQ u₁ - P.psiQ u₂))
      dsimp only [C3]; linarith
    exact le_trans hinv hB
  -- Block 4 Lipschitz
  have hL4 : ∃ L : ℝ≥0, LipschitzWith L P.blockF4 := by
    let C4 : ℝ := Real.sqrt ((2 * P.N : ℕ) : ℝ) * ((2 * (P.K₀ : ℝ) + 1) * P.R + (latConst 3 * P.R) * (LψP : ℝ))
    refine ⟨⟨C4, mul_nonneg (Real.sqrt_nonneg _) (add_nonneg (by positivity)
      (mul_nonneg (mul_nonneg (latConst_nonneg 3) hRnn) LψP.coe_nonneg))⟩,
      LipschitzWith.of_dist_le_mul fun u₁ u₂ => ?_⟩
    rw [dist_eq_norm, dist_eq_norm]
    change ‖P.blockF4 u₁ - P.blockF4 u₂‖ ≤ C4 * ‖u₁ - u₂‖
    have hinv : ‖P.blockF4 u₁ - P.blockF4 u₂‖ ≤ ‖P.blockB4 u₁ - P.blockB4 u₂‖ := by
      unfold blockF4; rw [← map_sub]; exact invSqrtScale_norm_le _
    set a₁ := tildeA P.K₀ P.R u₁; set a₂ := tildeA P.K₀ P.R u₂
    have ha₁ := (tildeA_l1_le P.K₀ hRnn u₁).1; have ha₂ := (tildeA_l1_le P.K₀ hRnn u₂).1
    have hda := (tildeA_l1_sub_le P.K₀ P.R u₁ u₂).1
    have hdecomp : P.blockB4 u₁ - P.blockB4 u₂ =
        maskAdvBilin (fun m => (P.N : ℝ) < eigenvalue m ∧ eigenvalue m ≤ ((2 * P.N : ℕ) : ℝ))
          (fun m => by rw [eigenvalue_neg]) (fun _ h => h.2) (a₁ - a₂) hda (P.psiP u₁) +
        maskAdvBilin (fun m => (P.N : ℝ) < eigenvalue m ∧ eigenvalue m ≤ ((2 * P.N : ℕ) : ℝ))
          (fun m => by rw [eigenvalue_neg]) (fun _ h => h.2) a₂ ha₂ (P.psiP u₁ - P.psiP u₂) := by
      unfold blockB4
      have hL := maskAdvBilin_sub_left
        (fun m => (P.N : ℝ) < eigenvalue m ∧ eigenvalue m ≤ ((2 * P.N : ℕ) : ℝ))
        (fun m => by rw [eigenvalue_neg]) (fun _ h => h.2) ha₁ ha₂ hda (P.psiP u₁)
      have hR : maskAdvBilin (fun m => (P.N : ℝ) < eigenvalue m ∧ eigenvalue m ≤ ((2 * P.N : ℕ) : ℝ))
          (fun m => by rw [eigenvalue_neg]) (fun _ h => h.2) a₂ ha₂ (P.psiP u₁) -
          maskAdvBilin (fun m => (P.N : ℝ) < eigenvalue m ∧ eigenvalue m ≤ ((2 * P.N : ℕ) : ℝ))
          (fun m => by rw [eigenvalue_neg]) (fun _ h => h.2) a₂ ha₂ (P.psiP u₂) =
          maskAdvBilin (fun m => (P.N : ℝ) < eigenvalue m ∧ eigenvalue m ≤ ((2 * P.N : ℕ) : ℝ))
          (fun m => by rw [eigenvalue_neg]) (fun _ h => h.2) a₂ ha₂ (P.psiP u₁ - P.psiP u₂) := by
        have := maskAdvBilin_add_right
          (fun m => (P.N : ℝ) < eigenvalue m ∧ eigenvalue m ≤ ((2 * P.N : ℕ) : ℝ))
          (fun m => by rw [eigenvalue_neg]) (fun _ h => h.2) a₂ ha₂ (P.psiP u₁ - P.psiP u₂) (P.psiP u₂)
        rw [sub_add_cancel] at this; exact eq_sub_of_add_eq this.symm |>.symm
      rw [← hL, ← hR]; abel
    have ht1 : ‖maskAdvBilin (fun m => (P.N : ℝ) < eigenvalue m ∧ eigenvalue m ≤ ((2 * P.N : ℕ) : ℝ))
        (fun m => by rw [eigenvalue_neg]) (fun _ h => h.2) (a₁ - a₂) hda (P.psiP u₁)‖ ≤
        Real.sqrt ((2 * P.N : ℕ) : ℝ) * (2 * (P.K₀ : ℝ) + 1) * P.R * ‖u₁ - u₂‖ := by
      have hl1 : l1Norm (a₁ - a₂) ≤ (2 * (P.K₀ : ℝ) + 1) * ‖u₁ - u₂‖ :=
        le_trans (tildeA_l1_sub_le P.K₀ P.R u₁ u₂).2
          (mul_le_mul_of_nonneg_left (maskProj_norm_le _ _ _) (by positivity))
      have hp : ‖P.psiP u₁‖ ≤ P.R :=
        norm_le_of_mem_sobolevBall (by norm_num) hRnn (weightedSobolevProj_mem_sobolevBall _ _ _ _ _ _ u₁)
      calc _ ≤ Real.sqrt ((2 * P.N : ℕ) : ℝ) * l1Norm (a₁ - a₂) * ‖P.psiP u₁‖ := maskAdvBilin_norm_le _ _ _ _ _ _
        _ ≤ Real.sqrt ((2 * P.N : ℕ) : ℝ) * ((2 * (P.K₀ : ℝ) + 1) * ‖u₁ - u₂‖) * P.R :=
            mul_le_mul (mul_le_mul_of_nonneg_left hl1 (Real.sqrt_nonneg _)) hp (norm_nonneg _)
              (by positivity)
        _ = Real.sqrt ((2 * P.N : ℕ) : ℝ) * (2 * (P.K₀ : ℝ) + 1) * P.R * ‖u₁ - u₂‖ := by ring
    have ht2 : ‖maskAdvBilin (fun m => (P.N : ℝ) < eigenvalue m ∧ eigenvalue m ≤ ((2 * P.N : ℕ) : ℝ))
        (fun m => by rw [eigenvalue_neg]) (fun _ h => h.2) a₂ ha₂ (P.psiP u₁ - P.psiP u₂)‖ ≤
        Real.sqrt ((2 * P.N : ℕ) : ℝ) * (latConst 3 * P.R) * (LψP : ℝ) * ‖u₁ - u₂‖ := by
      have hp := hLψP.dist_le_mul u₁ u₂; rw [dist_eq_norm, dist_eq_norm] at hp
      calc _ ≤ Real.sqrt ((2 * P.N : ℕ) : ℝ) * l1Norm a₂ * ‖P.psiP u₁ - P.psiP u₂‖ := maskAdvBilin_norm_le _ _ _ _ _ _
        _ ≤ Real.sqrt ((2 * P.N : ℕ) : ℝ) * (latConst 3 * P.R) * ((LψP : ℝ) * ‖u₁ - u₂‖) :=
            mul_le_mul (mul_le_mul_of_nonneg_left (tildeA_l1_le P.K₀ hRnn u₂).2 (Real.sqrt_nonneg _))
              hp (norm_nonneg _) (mul_nonneg (Real.sqrt_nonneg _) (mul_nonneg (latConst_nonneg 3) hRnn))
        _ = Real.sqrt ((2 * P.N : ℕ) : ℝ) * (latConst 3 * P.R) * (LψP : ℝ) * ‖u₁ - u₂‖ := by ring
    have hB : ‖P.blockB4 u₁ - P.blockB4 u₂‖ ≤ C4 * ‖u₁ - u₂‖ := by
      rw [hdecomp]
      have htri := norm_add_le
        (maskAdvBilin (fun m => (P.N : ℝ) < eigenvalue m ∧ eigenvalue m ≤ ((2 * P.N : ℕ) : ℝ))
          (fun m => by rw [eigenvalue_neg]) (fun _ h => h.2) (a₁ - a₂) hda (P.psiP u₁))
        (maskAdvBilin (fun m => (P.N : ℝ) < eigenvalue m ∧ eigenvalue m ≤ ((2 * P.N : ℕ) : ℝ))
          (fun m => by rw [eigenvalue_neg]) (fun _ h => h.2) a₂ ha₂ (P.psiP u₁ - P.psiP u₂))
      dsimp only [C4]; linarith
    exact le_trans hinv hB
  -- Block 5 Lipschitz
  have hL5 : ∃ L : ℝ≥0, LipschitzWith L P.blockF5 := by
    let C5 : ℝ := (2 * (P.K₀ : ℝ) + 1) * P.R + latConst 3 * P.R
    refine ⟨⟨C5, add_nonneg (by positivity) (mul_nonneg (latConst_nonneg 3) hRnn)⟩,
      LipschitzWith.of_dist_le_mul fun u₁ u₂ => ?_⟩
    rw [dist_eq_norm, dist_eq_norm]
    change ‖P.blockF5 u₁ - P.blockF5 u₂‖ ≤ C5 * ‖u₁ - u₂‖
    set a₁ := tildeA P.K₀ P.R u₁; set a₂ := tildeA P.K₀ P.R u₂
    set v₁ := midProj P.N (2 * P.N) (sobolevProj 3 P.R u₁)
    set v₂ := midProj P.N (2 * P.N) (sobolevProj 3 P.R u₂)
    have hda := (tildeA_l1_sub_le P.K₀ P.R u₁ u₂).1
    have ha₂ := (tildeA_l1_le P.K₀ hRnn u₂).1
    have hhi : ‖P.blockF5 u₁ - P.blockF5 u₂‖ ≤
        ‖invSqrtAdvBilin a₁ v₁ (invSqrtAdvBilin_summable_of_l1_left (tildeA_l1_le P.K₀ hRnn u₁).1 v₁).1 -
          invSqrtAdvBilin a₂ v₂ (invSqrtAdvBilin_summable_of_l1_left ha₂ v₂).1‖ := by
      unfold blockF5; rw [← map_sub]; unfold hiProj; exact maskProj_norm_le _ _ _
    rw [invSqrtAdvBilin_sub_split _ _ (invSqrtAdvBilin_summable_of_l1_left hda v₁).1
      (invSqrtAdvBilin_summable_of_l1_left ha₂ (v₁ - v₂)).1] at hhi
    have ht1 : ‖invSqrtAdvBilin (a₁ - a₂) v₁ (invSqrtAdvBilin_summable_of_l1_left hda v₁).1‖ ≤
        (2 * (P.K₀ : ℝ) + 1) * P.R * ‖u₁ - u₂‖ := by
      have hl1 : l1Norm (a₁ - a₂) ≤ (2 * (P.K₀ : ℝ) + 1) * ‖u₁ - u₂‖ :=
        le_trans (tildeA_l1_sub_le P.K₀ P.R u₁ u₂).2
          (mul_le_mul_of_nonneg_left (maskProj_norm_le _ _ _) (by positivity))
      have hv1 : ‖v₁‖ ≤ P.R := by
        have hm : ‖v₁‖ ≤ ‖sobolevProj 3 P.R u₁‖ := by unfold v₁ midProj; exact maskProj_norm_le _ _ _
        exact le_trans hm (norm_le_of_mem_sobolevBall (by norm_num) hRnn (sobolevProj_mem 3 P.R u₁))
      calc _ ≤ l1Norm (a₁ - a₂) * ‖v₁‖ := invSqrtAdvBilin_norm_le_l1_left hda v₁ _
        _ ≤ ((2 * (P.K₀ : ℝ) + 1) * ‖u₁ - u₂‖) * P.R := mul_le_mul hl1 hv1 (norm_nonneg _) (by positivity)
        _ = (2 * (P.K₀ : ℝ) + 1) * P.R * ‖u₁ - u₂‖ := by ring
    have ht2 : ‖invSqrtAdvBilin a₂ (v₁ - v₂) (invSqrtAdvBilin_summable_of_l1_left ha₂ (v₁ - v₂)).1‖ ≤
        (latConst 3 * P.R) * ‖u₁ - u₂‖ := by
      have hdv : ‖v₁ - v₂‖ ≤ ‖u₁ - u₂‖ := by
        have h1 : ‖v₁ - v₂‖ ≤ ‖sobolevProj 3 P.R u₁ - sobolevProj 3 P.R u₂‖ := by
          dsimp only [v₁, v₂]; rw [← map_sub]; unfold midProj; exact maskProj_norm_le _ _ _
        have h2 := (sobolevProj_lipschitz 3 P.R).dist_le_mul u₁ u₂
        rw [NNReal.coe_one, one_mul, dist_eq_norm, dist_eq_norm] at h2
        exact le_trans h1 h2
      calc _ ≤ l1Norm a₂ * ‖v₁ - v₂‖ := invSqrtAdvBilin_norm_le_l1_left ha₂ (v₁ - v₂) _
        _ ≤ (latConst 3 * P.R) * ‖u₁ - u₂‖ :=
            mul_le_mul (tildeA_l1_le P.K₀ hRnn u₂).2 hdv (norm_nonneg _) (mul_nonneg (latConst_nonneg 3) hRnn)
    have htri := norm_add_le
      (invSqrtAdvBilin (a₁ - a₂) v₁ (invSqrtAdvBilin_summable_of_l1_left hda v₁).1)
      (invSqrtAdvBilin a₂ (v₁ - v₂) (invSqrtAdvBilin_summable_of_l1_left ha₂ (v₁ - v₂)).1)
    dsimp only [C5]; linarith
  -- Block 6 Lipschitz
  have hL6 : ∃ L : ℝ≥0, LipschitzWith L P.blockF6 := by
    let C6 : ℝ := (2 * (P.K₀ : ℝ) + 1) * P.R + latConst 3 * P.R
    refine ⟨⟨C6, add_nonneg (by positivity) (mul_nonneg (latConst_nonneg 3) hRnn)⟩,
      LipschitzWith.of_dist_le_mul fun u₁ u₂ => ?_⟩
    rw [dist_eq_norm, dist_eq_norm]
    change ‖P.blockF6 u₁ - P.blockF6 u₂‖ ≤ C6 * ‖u₁ - u₂‖
    set a₁ := tildeA P.K₀ P.R u₁; set a₂ := tildeA P.K₀ P.R u₂
    set v₁ := tildeH (2 * P.N) P.R u₁; set v₂ := tildeH (2 * P.N) P.R u₂
    have hda := (tildeA_l1_sub_le P.K₀ P.R u₁ u₂).1
    have ha₂ := (tildeA_l1_le P.K₀ hRnn u₂).1
    have heq : P.blockF6 u₁ - P.blockF6 u₂ =
        invSqrtAdvBilin (a₁ - a₂) v₁ (invSqrtAdvBilin_summable_of_l1_left hda v₁).1 +
        invSqrtAdvBilin a₂ (v₁ - v₂) (invSqrtAdvBilin_summable_of_l1_left ha₂ (v₁ - v₂)).1 :=
      invSqrtAdvBilin_sub_split _ _ _ _
    have ht1 : ‖invSqrtAdvBilin (a₁ - a₂) v₁ (invSqrtAdvBilin_summable_of_l1_left hda v₁).1‖ ≤
        (2 * (P.K₀ : ℝ) + 1) * P.R * ‖u₁ - u₂‖ := by
      have hl1 : l1Norm (a₁ - a₂) ≤ (2 * (P.K₀ : ℝ) + 1) * ‖u₁ - u₂‖ :=
        le_trans (tildeA_l1_sub_le P.K₀ P.R u₁ u₂).2
          (mul_le_mul_of_nonneg_left (maskProj_norm_le _ _ _) (by positivity))
      have hv1 : ‖v₁‖ ≤ P.R :=
        norm_le_of_mem_sobolevBall (by norm_num) hRnn (tildeH_mem_sobolevBall _ _ u₁)
      calc _ ≤ l1Norm (a₁ - a₂) * ‖v₁‖ := invSqrtAdvBilin_norm_le_l1_left hda v₁ _
        _ ≤ ((2 * (P.K₀ : ℝ) + 1) * ‖u₁ - u₂‖) * P.R := mul_le_mul hl1 hv1 (norm_nonneg _) (by positivity)
        _ = (2 * (P.K₀ : ℝ) + 1) * P.R * ‖u₁ - u₂‖ := by ring
    have ht2 : ‖invSqrtAdvBilin a₂ (v₁ - v₂) (invSqrtAdvBilin_summable_of_l1_left ha₂ (v₁ - v₂)).1‖ ≤
        (latConst 3 * P.R) * ‖u₁ - u₂‖ := by
      have hdv : ‖v₁ - v₂‖ ≤ ‖u₁ - u₂‖ :=
        le_trans (tildeH_norm_sub_le (2 * P.N) P.R u₁ u₂) (by unfold hiProj; exact maskProj_norm_le _ _ _)
      calc _ ≤ l1Norm a₂ * ‖v₁ - v₂‖ := invSqrtAdvBilin_norm_le_l1_left ha₂ (v₁ - v₂) _
        _ ≤ (latConst 3 * P.R) * ‖u₁ - u₂‖ :=
            mul_le_mul (tildeA_l1_le P.K₀ hRnn u₂).2 hdv (norm_nonneg _) (mul_nonneg (latConst_nonneg 3) hRnn)
    rw [heq]
    have htri := norm_add_le
      (invSqrtAdvBilin (a₁ - a₂) v₁ (invSqrtAdvBilin_summable_of_l1_left hda v₁).1)
      (invSqrtAdvBilin a₂ (v₁ - v₂) (invSqrtAdvBilin_summable_of_l1_left ha₂ (v₁ - v₂)).1)
    dsimp only [C6]; linarith
  -- Block 7 Lipschitz
  have hL7 : ∃ L : ℝ≥0, LipschitzWith L P.blockF7 := by
    let C7 : ℝ := 2 * (latConst 3 * P.R)
    refine ⟨⟨C7, mul_nonneg (by norm_num) (mul_nonneg (latConst_nonneg 3) hRnn)⟩,
      LipschitzWith.of_dist_le_mul fun u₁ u₂ => ?_⟩
    rw [dist_eq_norm, dist_eq_norm]
    change ‖P.blockF7 u₁ - P.blockF7 u₂‖ ≤ C7 * ‖u₁ - u₂‖
    set v₁ := sobolevProj 3 P.R u₁; set v₂ := sobolevProj 3 P.R u₂
    set a₁ := cutHighProj P.K₀ v₁; set a₂ := cutHighProj P.K₀ v₂
    have hv1_l1 := summable_l1_of_hasSobolev (by norm_num : (1 : ℝ) < 3) (sobolevProj_mem 3 P.R u₁).1
    have ha2_mem := maskProj_mem_sobolevBall (P := fun k => ((P.K₀ : ℝ) ^ 2) < eigenvalue k)
      (fun k => by rw [eigenvalue_neg]) (sobolevProj_mem 3 P.R u₂)
    have ha2_l1 := summable_l1_of_hasSobolev (by norm_num : (1 : ℝ) < 3) ha2_mem.1
    have heq : P.blockF7 u₁ - P.blockF7 u₂ =
        invSqrtAdvBilin (a₁ - a₂) v₁ (invSqrtAdvBilin_summable_of_l1_right (a₁ - a₂) hv1_l1.1).1 +
        invSqrtAdvBilin a₂ (v₁ - v₂) (invSqrtAdvBilin_summable_of_l1_left ha2_l1.1 (v₁ - v₂)).1 :=
      invSqrtAdvBilin_sub_split _ _ _ _
    have hdv : ‖v₁ - v₂‖ ≤ ‖u₁ - u₂‖ := by
      have h := (sobolevProj_lipschitz 3 P.R).dist_le_mul u₁ u₂
      rwa [NNReal.coe_one, one_mul, dist_eq_norm, dist_eq_norm] at h
    have hda : ‖a₁ - a₂‖ ≤ ‖u₁ - u₂‖ := by
      have h1 : ‖a₁ - a₂‖ ≤ ‖v₁ - v₂‖ := by
        dsimp only [a₁, a₂]; rw [← map_sub]; unfold cutHighProj; exact maskProj_norm_le _ _ _
      exact le_trans h1 hdv
    have ht1 : ‖invSqrtAdvBilin (a₁ - a₂) v₁ (invSqrtAdvBilin_summable_of_l1_right (a₁ - a₂) hv1_l1.1).1‖ ≤
        (latConst 3 * P.R) * ‖u₁ - u₂‖ := by
      have hl1 : l1Norm v₁ ≤ latConst 3 * P.R :=
        le_trans hv1_l1.2 (mul_le_mul_of_nonneg_left
          (sobolevNorm_le_of_mem_sobolevBall hRnn (sobolevProj_mem 3 P.R u₁)) (latConst_nonneg 3))
      calc _ ≤ ‖a₁ - a₂‖ * l1Norm v₁ := invSqrtAdvBilin_norm_le_l1_right (a₁ - a₂) hv1_l1.1 _
        _ ≤ ‖u₁ - u₂‖ * (latConst 3 * P.R) := mul_le_mul hda hl1 (tsum_nonneg fun _ => norm_nonneg _) (norm_nonneg _)
        _ = (latConst 3 * P.R) * ‖u₁ - u₂‖ := by ring
    have ht2 : ‖invSqrtAdvBilin a₂ (v₁ - v₂) (invSqrtAdvBilin_summable_of_l1_left ha2_l1.1 (v₁ - v₂)).1‖ ≤
        (latConst 3 * P.R) * ‖u₁ - u₂‖ := by
      have hl1 : l1Norm a₂ ≤ latConst 3 * P.R :=
        le_trans ha2_l1.2 (mul_le_mul_of_nonneg_left
          (sobolevNorm_le_of_mem_sobolevBall hRnn ha2_mem) (latConst_nonneg 3))
      calc _ ≤ l1Norm a₂ * ‖v₁ - v₂‖ := invSqrtAdvBilin_norm_le_l1_left ha2_l1.1 (v₁ - v₂) _
        _ ≤ (latConst 3 * P.R) * ‖u₁ - u₂‖ := mul_le_mul hl1 hdv (norm_nonneg _) (mul_nonneg (latConst_nonneg 3) hRnn)
    rw [heq]
    have htri := norm_add_le
      (invSqrtAdvBilin (a₁ - a₂) v₁ (invSqrtAdvBilin_summable_of_l1_right (a₁ - a₂) hv1_l1.1).1)
      (invSqrtAdvBilin a₂ (v₁ - v₂) (invSqrtAdvBilin_summable_of_l1_left ha2_l1.1 (v₁ - v₂)).1)
    dsimp only [C7]; linarith
  -- Sum all 7 Lipschitz constants
  rcases hL1 with ⟨L1, h1⟩; rcases hL2 with ⟨L2, h2⟩; rcases hL3 with ⟨L3, h3⟩
  rcases hL4 with ⟨L4, h4⟩; rcases hL5 with ⟨L5, h5⟩; rcases hL6 with ⟨L6, h6⟩; rcases hL7 with ⟨L7, h7⟩
  exact ⟨L1 + L2 + L3 + L4 + L5 + L6 + L7,
    ((((((h1.add h2).add h3).add h4).add h5).add h6).add h7)⟩

/-- Exact agreement of `preparedAdvection P.sevenBlockF` with `advection` on `sobolevBall 3 P.R`! -/
lemma sevenBlockF_eq_on_sobolevBall (P : PrepParams) {u : Velocity} (hu : u ∈ sobolevBall 3 P.R) :
    preparedAdvection P.sevenBlockF u = advection u := by
  have hRnn : 0 ≤ P.R := le_of_lt P.hR
  have hu_norm : ‖u‖ ≤ P.R := norm_le_of_mem_sobolevBall (by norm_num) hRnn hu
  have ha_eq : tildeA P.K₀ P.R u = cutLowProj P.K₀ u := tildeA_eq_on_ball P.K₀ P.R hu
  have hu_proj : sobolevProj 3 P.R u = u := sobolevProj_eq_self 3 P.R hu
  have hh_eq : tildeH (2 * P.N) P.R u = hiProj (2 * P.N) u := tildeH_eq_on_ball (2 * P.N) P.R hu
  have hp_eq : P.psiP u = lowProjCLM P.N u := vel_ext_mode fun k => by
    unfold psiP
    rw [weightedSobolevProj_eq_on_ball _ _ _ _ _ _ hu k]
    change (if k ∈ P.SP then u.val k else 0) = if eigenvalue k ≤ (P.N : ℝ) then u.val k else 0
    by_cases hk : eigenvalue k ≤ (P.N : ℝ)
    · rw [if_pos ((P.mem_SP k).mpr hk), if_pos hk]
    · rw [if_neg (fun h => hk ((P.mem_SP k).mp h)), if_neg hk]
  have hq_eq : P.psiQ u = midProj P.N (2 * P.N) u := vel_ext_mode fun k => by
    unfold psiQ
    rw [weightedSobolevProj_eq_on_ball _ _ _ _ _ _ hu k]
    change (if k ∈ P.SQ then u.val k else 0) =
      if (P.N : ℝ) < eigenvalue k ∧ eigenvalue k ≤ ((2 * P.N : ℕ) : ℝ) then u.val k else 0
    by_cases hk : (P.N : ℝ) < eigenvalue k ∧ eigenvalue k ≤ ((2 * P.N : ℕ) : ℝ)
    · rw [if_pos ((P.mem_SQ k).mpr hk), if_pos hk]
    · rw [if_neg (fun h => hk ((P.mem_SQ k).mp h)), if_neg hk]
  have hB1_eq : ∀ k j, (Real.sqrt (eigenvalue k) : ℂ) * (P.blockF1 u).val k j =
      if eigenvalue k ≤ (P.N : ℝ) then advBilinCoeff (cutLowProj P.K₀ u) (lowProjCLM P.N u) k j else 0 := by
    intro k j
    have hinv := preparedAdvection_invSqrtScale (P.blockB1 u) k j
    unfold preparedAdvection at hinv
    change (Real.sqrt (eigenvalue k) : ℂ) * (P.blockF1 u).val k j = (P.blockB1 u).val k j at hinv
    rw [hinv]
    have hnormP : ‖lowProjCLM P.N u‖ ≤ P.R := le_trans (maskProj_norm_le _ _ u) hu_norm
    have hrc : P.blockB1 u = lowAdvOp P.N (tildeA P.K₀ P.R u) (tildeA_l1_le P.K₀ hRnn u).1 (lowProjCLM P.N u) :=
      radialCutMap_eq_on_ball P.hR _ hnormP
    rw [hrc]
    change (if eigenvalue k ≤ (P.N : ℝ) then
      advBilinCoeff (tildeA P.K₀ P.R u) (lowProjCLM P.N (lowProjCLM P.N u)) k else 0) j = _
    have hid : lowProjCLM P.N (lowProjCLM P.N u) = lowProjCLM P.N u := by unfold lowProjCLM; exact maskProj_idem _ _ u
    rw [ha_eq, hid]
    split_ifs <;> rfl
  have hB2_eq : ∀ k j, (Real.sqrt (eigenvalue k) : ℂ) * (P.blockF2 u).val k j =
      if (P.N : ℝ) < eigenvalue k ∧ eigenvalue k ≤ ((2 * P.N : ℕ) : ℝ) then
        advBilinCoeff (cutLowProj P.K₀ u) (midProj P.N (2 * P.N) u) k j else 0 := by
    intro k j
    have hinv := preparedAdvection_invSqrtScale (P.blockB2 u) k j
    unfold preparedAdvection at hinv
    change (Real.sqrt (eigenvalue k) : ℂ) * (P.blockF2 u).val k j = (P.blockB2 u).val k j at hinv
    rw [hinv]
    have hnormQ : ‖midProj P.N (2 * P.N) u‖ ≤ P.R :=
      le_trans (by unfold midProj; exact maskProj_norm_le _ _ u) hu_norm
    have hrc : P.blockB2 u = midAdvOp P.N (tildeA P.K₀ P.R u) (tildeA_l1_le P.K₀ hRnn u).1 (midProj P.N (2 * P.N) u) :=
      radialCutMapPlus_eq_on_ball P.hR _ hnormQ
    rw [hrc]
    change (if (P.N : ℝ) < eigenvalue k ∧ eigenvalue k ≤ ((2 * P.N : ℕ) : ℝ) then
      advBilinCoeff (tildeA P.K₀ P.R u) (midProj P.N (2 * P.N) (midProj P.N (2 * P.N) u)) k else 0) j = _
    have hid : midProj P.N (2 * P.N) (midProj P.N (2 * P.N) u) = midProj P.N (2 * P.N) u := by
      unfold midProj; exact maskProj_idem _ _ u
    rw [ha_eq, hid]
    split_ifs <;> rfl
  have hB3_eq : ∀ k j, (Real.sqrt (eigenvalue k) : ℂ) * (P.blockF3 u).val k j =
      if eigenvalue k ≤ (P.N : ℝ) then advBilinCoeff (cutLowProj P.K₀ u) (midProj P.N (2 * P.N) u) k j else 0 := by
    intro k j
    have hinv := preparedAdvection_invSqrtScale (P.blockB3 u) k j
    unfold preparedAdvection at hinv
    change (Real.sqrt (eigenvalue k) : ℂ) * (P.blockF3 u).val k j = (P.blockB3 u).val k j at hinv
    rw [hinv]
    change (if eigenvalue k ≤ (P.N : ℝ) then advBilinCoeff (tildeA P.K₀ P.R u) (P.psiQ u) k else 0) j = _
    rw [ha_eq, hq_eq]
    split_ifs <;> rfl
  have hB4_eq : ∀ k j, (Real.sqrt (eigenvalue k) : ℂ) * (P.blockF4 u).val k j =
      if (P.N : ℝ) < eigenvalue k ∧ eigenvalue k ≤ ((2 * P.N : ℕ) : ℝ) then
        advBilinCoeff (cutLowProj P.K₀ u) (lowProjCLM P.N u) k j else 0 := by
    intro k j
    have hinv := preparedAdvection_invSqrtScale (P.blockB4 u) k j
    unfold preparedAdvection at hinv
    change (Real.sqrt (eigenvalue k) : ℂ) * (P.blockF4 u).val k j = (P.blockB4 u).val k j at hinv
    rw [hinv]
    change (if (P.N : ℝ) < eigenvalue k ∧ eigenvalue k ≤ ((2 * P.N : ℕ) : ℝ) then
      advBilinCoeff (tildeA P.K₀ P.R u) (P.psiP u) k else 0) j = _
    rw [ha_eq, hp_eq]
    split_ifs <;> rfl
  have hB5_eq : ∀ k j, (Real.sqrt (eigenvalue k) : ℂ) * (P.blockF5 u).val k j =
      if ((2 * P.N : ℕ) : ℝ) < eigenvalue k then
        advBilinCoeff (cutLowProj P.K₀ u) (midProj P.N (2 * P.N) u) k j else 0 := by
    intro k j
    unfold blockF5
    change (Real.sqrt (eigenvalue k) : ℂ) *
      (if ((2 * P.N : ℕ) : ℝ) < eigenvalue k then
        (invSqrtAdvBilin (tildeA P.K₀ P.R u) (midProj P.N (2 * P.N) (sobolevProj 3 P.R u)) _).val k else 0) j = _
    split_ifs with hk
    · rw [preparedAdvection_invSqrtAdvBilin, ha_eq, hu_proj]
    · simp
  have hB6_eq : ∀ k j, (Real.sqrt (eigenvalue k) : ℂ) * (P.blockF6 u).val k j =
      advBilinCoeff (cutLowProj P.K₀ u) (hiProj (2 * P.N) u) k j := by
    intro k j
    unfold blockF6
    rw [preparedAdvection_invSqrtAdvBilin, ha_eq, hh_eq]
  have hB7_eq : ∀ k j, (Real.sqrt (eigenvalue k) : ℂ) * (P.blockF7 u).val k j =
      advBilinCoeff (cutHighProj P.K₀ u) u k j := by
    intro k j
    unfold blockF7
    exact (preparedAdvection_invSqrtAdvBilin _ _ _ k j).trans (by rw [hu_proj])
  -- High-high vanishing: for `|k|^2 > 2 * N`, `advBilinCoeff (cutLowProj K₀ u) (lowProjCLM N u) k = 0`!
  have hzero_hi : ∀ k : Mode, ((2 * P.N : ℕ) : ℝ) < eigenvalue k →
      advBilinCoeff (cutLowProj P.K₀ u) (lowProjCLM P.N u) k = 0 := by
    intro k hk
    by_cases hk0 : k = 0
    · subst hk0; simp [advBilinCoeff]
    · unfold advBilinCoeff; rw [if_neg hk0]
      have hraw : rawBilinCoeff (cutLowProj P.K₀ u) (lowProjCLM P.N u) k = 0 := by
        ext r; unfold rawBilinCoeff
        change Complex.I * ∑' l : Mode, modeDot k ((cutLowProj P.K₀ u).val l) * (lowProjCLM P.N u).val (k - l) r = 0
        have h0 : (fun l : Mode => modeDot k ((cutLowProj P.K₀ u).val l) * (lowProjCLM P.N u).val (k - l) r) =
            fun _ => 0 := by
          ext l
          by_cases hl : eigenvalue l ≤ ((P.K₀ : ℝ) ^ 2)
          · have hkl : (P.N : ℝ) < eigenvalue (k - l) := by
              by_contra hle; push Not at hle
              have htri := P.hK_add hl hle
              have heq : (k - l) + l = k := sub_add_cancel k l
              rw [heq] at htri; linarith
            have hv0 : (lowProjCLM P.N u).val (k - l) = 0 := by
              change (if eigenvalue (k - l) ≤ (P.N : ℝ) then u.val (k - l) else 0) = 0
              rw [if_neg (not_le.mpr hkl)]
            rw [hv0]; simp
          · have ha0 : (cutLowProj P.K₀ u).val l = 0 := by
              change (if eigenvalue l ≤ ((P.K₀ : ℝ) ^ 2) then u.val l else 0) = 0
              rw [if_neg hl]
            rw [ha0, show modeDot k 0 = 0 by simp [modeDot], zero_mul]
        rw [h0, tsum_zero, mul_zero]
      rw [hraw]; ext j; rw [lerayProj_apply_ne hk0]; simp
  -- Partition of unity: `lowProjCLM N u + midProj N (2*N) u + hiProj (2*N) u = u` and `cutLowProj K₀ u + cutHighProj K₀ u = u`
  have hu_split3 : lowProjCLM P.N u + midProj P.N (2 * P.N) u + hiProj (2 * P.N) u = u := by
    refine vel_ext_mode fun k => ?_
    change (if eigenvalue k ≤ (P.N : ℝ) then u.val k else 0) +
      (if (P.N : ℝ) < eigenvalue k ∧ eigenvalue k ≤ ((2 * P.N : ℕ) : ℝ) then u.val k else 0) +
      (if ((2 * P.N : ℕ) : ℝ) < eigenvalue k then u.val k else 0) = u.val k
    by_cases h1 : eigenvalue k ≤ (P.N : ℝ)
    · have h2 : ¬((P.N : ℝ) < eigenvalue k ∧ eigenvalue k ≤ ((2 * P.N : ℕ) : ℝ)) := fun h => by linarith [h.1]
      have h3 : ¬(((2 * P.N : ℕ) : ℝ) < eigenvalue k) := by push_cast; linarith [Nat.cast_nonneg (α := ℝ) P.N]
      rw [if_pos h1, if_neg h2, if_neg h3, add_zero, add_zero]
    · push Not at h1
      by_cases h2 : eigenvalue k ≤ ((2 * P.N : ℕ) : ℝ)
      · rw [if_neg (not_le.mpr h1), if_pos ⟨h1, h2⟩, if_neg (not_lt.mpr h2), zero_add, add_zero]
      · push Not at h2
        rw [if_neg (not_le.mpr h1), if_neg (fun h => by linarith [h.2]), if_pos h2, zero_add, zero_add]
  have hu_split2 : cutLowProj P.K₀ u + cutHighProj P.K₀ u = u := by
    refine vel_ext_mode fun k => ?_
    change (if eigenvalue k ≤ ((P.K₀ : ℝ) ^ 2) then u.val k else 0) +
      (if ((P.K₀ : ℝ) ^ 2) < eigenvalue k then u.val k else 0) = u.val k
    by_cases h : eigenvalue k ≤ ((P.K₀ : ℝ) ^ 2)
    · rw [if_pos h, if_neg (not_lt.mpr h), add_zero]
    · rw [if_neg h, if_pos (lt_of_not_ge h), zero_add]
  funext k j
  unfold preparedAdvection sevenBlockF
  have hval_add : (P.blockF1 u + P.blockF2 u + P.blockF3 u + P.blockF4 u + P.blockF5 u + P.blockF6 u + P.blockF7 u).val k j =
      (P.blockF1 u).val k j + (P.blockF2 u).val k j + (P.blockF3 u).val k j +
      (P.blockF4 u).val k j + (P.blockF5 u).val k j + (P.blockF6 u).val k j + (P.blockF7 u).val k j := rfl
  rw [hval_add]
  have hdist : (Real.sqrt (eigenvalue k) : ℂ) *
      ((P.blockF1 u).val k j + (P.blockF2 u).val k j + (P.blockF3 u).val k j +
       (P.blockF4 u).val k j + (P.blockF5 u).val k j + (P.blockF6 u).val k j + (P.blockF7 u).val k j) =
      (Real.sqrt (eigenvalue k) : ℂ) * (P.blockF1 u).val k j +
      (Real.sqrt (eigenvalue k) : ℂ) * (P.blockF2 u).val k j +
      (Real.sqrt (eigenvalue k) : ℂ) * (P.blockF3 u).val k j +
      (Real.sqrt (eigenvalue k) : ℂ) * (P.blockF4 u).val k j +
      (Real.sqrt (eigenvalue k) : ℂ) * (P.blockF5 u).val k j +
      (Real.sqrt (eigenvalue k) : ℂ) * (P.blockF6 u).val k j +
      (Real.sqrt (eigenvalue k) : ℂ) * (P.blockF7 u).val k j := by ring
  rw [hdist, hB1_eq k j, hB2_eq k j, hB3_eq k j, hB4_eq k j, hB5_eq k j, hB6_eq k j, hB7_eq k j]
  have h14 : (if eigenvalue k ≤ (P.N : ℝ) then advBilinCoeff (cutLowProj P.K₀ u) (lowProjCLM P.N u) k j else 0) +
      (if (P.N : ℝ) < eigenvalue k ∧ eigenvalue k ≤ ((2 * P.N : ℕ) : ℝ) then
        advBilinCoeff (cutLowProj P.K₀ u) (lowProjCLM P.N u) k j else 0) =
      advBilinCoeff (cutLowProj P.K₀ u) (lowProjCLM P.N u) k j := by
    by_cases h1 : eigenvalue k ≤ (P.N : ℝ)
    · rw [if_pos h1, if_neg (fun h => by linarith [h.1]), add_zero]
    · push Not at h1
      by_cases h2 : eigenvalue k ≤ ((2 * P.N : ℕ) : ℝ)
      · rw [if_neg (not_le.mpr h1), if_pos ⟨h1, h2⟩, zero_add]
      · push Not at h2
        rw [if_neg (not_le.mpr h1), if_neg (fun h => by linarith [h.2]), add_zero, hzero_hi k h2]; rfl
  have h235 : (if (P.N : ℝ) < eigenvalue k ∧ eigenvalue k ≤ ((2 * P.N : ℕ) : ℝ) then
        advBilinCoeff (cutLowProj P.K₀ u) (midProj P.N (2 * P.N) u) k j else 0) +
      (if eigenvalue k ≤ (P.N : ℝ) then advBilinCoeff (cutLowProj P.K₀ u) (midProj P.N (2 * P.N) u) k j else 0) +
      (if ((2 * P.N : ℕ) : ℝ) < eigenvalue k then
        advBilinCoeff (cutLowProj P.K₀ u) (midProj P.N (2 * P.N) u) k j else 0) =
      advBilinCoeff (cutLowProj P.K₀ u) (midProj P.N (2 * P.N) u) k j := by
    by_cases h1 : eigenvalue k ≤ (P.N : ℝ)
    · have h3 : ¬(((2 * P.N : ℕ) : ℝ) < eigenvalue k) := by push_cast; linarith [Nat.cast_nonneg (α := ℝ) P.N]
      rw [if_neg (fun h => by linarith [h.1]), if_pos h1, if_neg h3, zero_add, add_zero]
    · push Not at h1
      by_cases h2 : eigenvalue k ≤ ((2 * P.N : ℕ) : ℝ)
      · rw [if_pos ⟨h1, h2⟩, if_neg (not_le.mpr h1), if_neg (not_lt.mpr h2), add_zero, add_zero]
      · push Not at h2
        rw [if_neg (fun h => by linarith [h.2]), if_neg (not_le.mpr h1), if_pos h2, add_zero, zero_add]
  have hsum_all :
      advBilinCoeff (cutLowProj P.K₀ u) (lowProjCLM P.N u) k j +
      advBilinCoeff (cutLowProj P.K₀ u) (midProj P.N (2 * P.N) u) k j +
      advBilinCoeff (cutLowProj P.K₀ u) (hiProj (2 * P.N) u) k j +
      advBilinCoeff (cutHighProj P.K₀ u) u k j = advection u k j := by
    have hR1 := congrArg (fun z : FourierVector => z j)
      (advBilinCoeff_add_right (cutLowProj P.K₀ u) (lowProjCLM P.N u) (midProj P.N (2 * P.N) u) k)
    have hR2 := congrArg (fun z : FourierVector => z j)
      (advBilinCoeff_add_right (cutLowProj P.K₀ u) (lowProjCLM P.N u + midProj P.N (2 * P.N) u) (hiProj (2 * P.N) u) k)
    have hL := congrArg (fun z : FourierVector => z j)
      (advBilinCoeff_add_left (cutLowProj P.K₀ u) (cutHighProj P.K₀ u) u k)
    change advBilinCoeff (cutLowProj P.K₀ u) (lowProjCLM P.N u + midProj P.N (2 * P.N) u) k j =
      advBilinCoeff (cutLowProj P.K₀ u) (lowProjCLM P.N u) k j +
      advBilinCoeff (cutLowProj P.K₀ u) (midProj P.N (2 * P.N) u) k j at hR1
    change advBilinCoeff (cutLowProj P.K₀ u) (lowProjCLM P.N u + midProj P.N (2 * P.N) u + hiProj (2 * P.N) u) k j =
      advBilinCoeff (cutLowProj P.K₀ u) (lowProjCLM P.N u + midProj P.N (2 * P.N) u) k j +
      advBilinCoeff (cutLowProj P.K₀ u) (hiProj (2 * P.N) u) k j at hR2
    change advBilinCoeff (cutLowProj P.K₀ u + cutHighProj P.K₀ u) u k j =
      advBilinCoeff (cutLowProj P.K₀ u) u k j + advBilinCoeff (cutHighProj P.K₀ u) u k j at hL
    rw [hu_split3] at hR2
    rw [hu_split2] at hL
    rw [← hR1, ← hR2, ← hL, advBilinCoeff_diag]
  calc _ = ((if eigenvalue k ≤ (P.N : ℝ) then advBilinCoeff (cutLowProj P.K₀ u) (lowProjCLM P.N u) k j else 0) +
          (if (P.N : ℝ) < eigenvalue k ∧ eigenvalue k ≤ ((2 * P.N : ℕ) : ℝ) then
            advBilinCoeff (cutLowProj P.K₀ u) (lowProjCLM P.N u) k j else 0)) +
          ((if (P.N : ℝ) < eigenvalue k ∧ eigenvalue k ≤ ((2 * P.N : ℕ) : ℝ) then
            advBilinCoeff (cutLowProj P.K₀ u) (midProj P.N (2 * P.N) u) k j else 0) +
          (if eigenvalue k ≤ (P.N : ℝ) then advBilinCoeff (cutLowProj P.K₀ u) (midProj P.N (2 * P.N) u) k j else 0) +
          (if ((2 * P.N : ℕ) : ℝ) < eigenvalue k then
            advBilinCoeff (cutLowProj P.K₀ u) (midProj P.N (2 * P.N) u) k j else 0)) +
          advBilinCoeff (cutLowProj P.K₀ u) (hiProj (2 * P.N) u) k j +
          advBilinCoeff (cutHighProj P.K₀ u) u k j := by ring
    _ = advBilinCoeff (cutLowProj P.K₀ u) (lowProjCLM P.N u) k j +
          advBilinCoeff (cutLowProj P.K₀ u) (midProj P.N (2 * P.N) u) k j +
          advBilinCoeff (cutLowProj P.K₀ u) (hiProj (2 * P.N) u) k j +
          advBilinCoeff (cutHighProj P.K₀ u) u k j := by rw [h14, h235]
    _ = advection u k j := hsum_all

/-! ### Section 6: Individual Cone Bounds for All 7 Blocks -/

/-- Convenience decay quantity `sk = (√k)⁻¹`. -/
def sk (P : PrepParams) : ℝ := (Real.sqrt (P.k : ℝ))⁻¹

lemma sk_pos (P : PrepParams) : 0 < P.sk := by
  unfold sk; exact inv_pos.mpr (Real.sqrt_pos.mpr (Nat.cast_pos.mpr (by have := P.hk; omega)))

lemma hN_neg512_le_sk (P : PrepParams) : (P.N : ℝ) ^ (-(5 / 12 : ℝ)) ≤ P.sk := by
  have hk_ge1 : (1 : ℝ) ≤ (P.k : ℝ) := by exact_mod_cast (by have := P.hk; omega : 1 ≤ P.k)
  have hk_pos : (0 : ℝ) < (P.k : ℝ) := by linarith
  have hN_ge : (P.k : ℝ) ^ 48 ≤ (P.N : ℝ) := by exact_mod_cast P.hN_lo
  have h1 : (P.N : ℝ) ^ (-(5 / 12 : ℝ)) ≤ ((P.k : ℝ) ^ 48) ^ (-(5 / 12 : ℝ)) :=
    Real.rpow_le_rpow_of_nonpos (by positivity) hN_ge (by norm_num)
  have h2 : ((P.k : ℝ) ^ 48) ^ (-(5 / 12 : ℝ)) = (P.k : ℝ) ^ (-20 : ℝ) := by
    rw [← Real.rpow_natCast, ← Real.rpow_mul (le_of_lt hk_pos)]; norm_num
  have h3 : (P.k : ℝ) ^ (-20 : ℝ) ≤ (P.k : ℝ) ^ (-(1 / 2 : ℝ)) :=
    Real.rpow_le_rpow_of_exponent_le hk_ge1 (by norm_num)
  have h4 : (P.k : ℝ) ^ (-(1 / 2 : ℝ)) = P.sk := by
    unfold sk; rw [Real.rpow_neg (le_of_lt hk_pos), Real.sqrt_eq_rpow]
  linarith

lemma hK_N_neg512_le_sk (P : PrepParams) : (P.K₀ : ℝ) * (P.N : ℝ) ^ (-(5 / 12 : ℝ)) ≤ P.sk := by
  have hk_ge1 : (1 : ℝ) ≤ (P.k : ℝ) := by exact_mod_cast (by have := P.hk; omega : 1 ≤ P.k)
  have hk_pos : (0 : ℝ) < (P.k : ℝ) := by linarith
  have hN_ge : (P.k : ℝ) ^ 48 ≤ (P.N : ℝ) := by exact_mod_cast P.hN_lo
  have h1 : (P.N : ℝ) ^ (-(5 / 12 : ℝ)) ≤ (P.k : ℝ) ^ (-20 : ℝ) := by
    calc (P.N : ℝ) ^ (-(5 / 12 : ℝ)) ≤ ((P.k : ℝ) ^ 48) ^ (-(5 / 12 : ℝ)) :=
          Real.rpow_le_rpow_of_nonpos (by positivity) hN_ge (by norm_num)
      _ = (P.k : ℝ) ^ (-20 : ℝ) := by rw [← Real.rpow_natCast, ← Real.rpow_mul (le_of_lt hk_pos)]; norm_num
  have hK : (P.K₀ : ℝ) = (P.k : ℝ) ^ (3 : ℝ) := by
    unfold K₀; push_cast; rw [← Real.rpow_natCast]; norm_num
  have hmul : (P.K₀ : ℝ) * (P.N : ℝ) ^ (-(5 / 12 : ℝ)) ≤ (P.k : ℝ) ^ (-17 : ℝ) := by
    calc (P.K₀ : ℝ) * (P.N : ℝ) ^ (-(5 / 12 : ℝ))
        ≤ (P.k : ℝ) ^ (3 : ℝ) * (P.k : ℝ) ^ (-20 : ℝ) := by
          rw [← hK]; exact mul_le_mul_of_nonneg_left h1 (Nat.cast_nonneg _)
      _ = (P.k : ℝ) ^ (-17 : ℝ) := by rw [← Real.rpow_add hk_pos]; norm_num
  have h3 : (P.k : ℝ) ^ (-17 : ℝ) ≤ (P.k : ℝ) ^ (-(1 / 2 : ℝ)) :=
    Real.rpow_le_rpow_of_exponent_le hk_ge1 (by norm_num)
  have h4 : (P.k : ℝ) ^ (-(1 / 2 : ℝ)) = P.sk := by
    unfold sk; rw [Real.rpow_neg (le_of_lt hk_pos), Real.sqrt_eq_rpow]
  linarith

lemma hN_pow_1_12_le (P : PrepParams) : (P.N : ℝ) ^ (1 / 12 : ℝ) ≤ 2 * (P.k : ℝ) ^ (4 : ℝ) := by
  have hk_pos : (0 : ℝ) < (P.k : ℝ) := Nat.cast_pos.mpr (by have := P.hk; omega)
  have hN_le : (P.N : ℝ) ≤ 2 * (P.k : ℝ) ^ 48 := by exact_mod_cast le_of_lt P.hN_hi
  have h2_le : (2 : ℝ) ^ (1 / 12 : ℝ) ≤ 2 := by
    calc (2 : ℝ) ^ (1 / 12 : ℝ) ≤ (2 : ℝ) ^ (1 : ℝ) :=
          Real.rpow_le_rpow_of_exponent_le (by norm_num) (by norm_num)
      _ = 2 := Real.rpow_one 2
  calc (P.N : ℝ) ^ (1 / 12 : ℝ)
      ≤ (2 * (P.k : ℝ) ^ 48) ^ (1 / 12 : ℝ) :=
        Real.rpow_le_rpow (Nat.cast_nonneg _) hN_le (by norm_num)
    _ = (2 : ℝ) ^ (1 / 12 : ℝ) * ((P.k : ℝ) ^ 48) ^ (1 / 12 : ℝ) :=
        Real.mul_rpow (by norm_num) (by positivity)
    _ = (2 : ℝ) ^ (1 / 12 : ℝ) * (P.k : ℝ) ^ (4 : ℝ) := by
        rw [← Real.rpow_natCast, ← Real.rpow_mul (le_of_lt hk_pos)]; norm_num
    _ ≤ 2 * (P.k : ℝ) ^ (4 : ℝ) := mul_le_mul_of_nonneg_right h2_le (by positivity)

lemma hN_rho_le_sk (P : PrepParams) : (P.N : ℝ) ^ (1 / 12 : ℝ) * (P.ρ : ℝ) ^ (-(1 / 2 : ℝ)) ≤ 2 * P.sk := by
  have hk_pos : (0 : ℝ) < (P.k : ℝ) := Nat.cast_pos.mpr (by have := P.hk; omega)
  have hρ_eq : (P.ρ : ℝ) ^ (-(1 / 2 : ℝ)) = (P.k : ℝ) ^ (-(9 / 2 : ℝ)) := by
    unfold ρ; push_cast; rw [← Real.rpow_natCast, ← Real.rpow_mul (le_of_lt hk_pos)]; norm_num
  have h4 : (P.k : ℝ) ^ (-(1 / 2 : ℝ)) = P.sk := by
    unfold sk; rw [Real.rpow_neg (le_of_lt hk_pos), Real.sqrt_eq_rpow]
  calc (P.N : ℝ) ^ (1 / 12 : ℝ) * (P.ρ : ℝ) ^ (-(1 / 2 : ℝ))
      ≤ (2 * (P.k : ℝ) ^ (4 : ℝ)) * (P.k : ℝ) ^ (-(9 / 2 : ℝ)) := by
        rw [← hρ_eq]; exact mul_le_mul_of_nonneg_right P.hN_pow_1_12_le (by positivity)
    _ = 2 * ((P.k : ℝ) ^ (4 : ℝ) * (P.k : ℝ) ^ (-(9 / 2 : ℝ))) := by ring
    _ = 2 * (P.k : ℝ) ^ (-(1 / 2 : ℝ)) := by rw [← Real.rpow_add hk_pos]; norm_num
    _ = 2 * P.sk := by rw [h4]

lemma hN_K2_le_sk (P : PrepParams) : (P.N : ℝ) ^ (1 / 12 : ℝ) / ((P.K₀ : ℝ) ^ 2) ≤ 2 * P.sk := by
  have hk_ge1 : (1 : ℝ) ≤ (P.k : ℝ) := by exact_mod_cast (by have := P.hk; omega : 1 ≤ P.k)
  have hk_pos : (0 : ℝ) < (P.k : ℝ) := by linarith
  have hK2 : ((P.K₀ : ℝ) ^ 2)⁻¹ = (P.k : ℝ) ^ (-6 : ℝ) := by
    unfold K₀; push_cast
    rw [show ((P.k : ℝ) ^ 3) ^ 2 = (P.k : ℝ) ^ (6 : ℕ) by ring,
      ← Real.rpow_natCast, ← Real.rpow_neg (le_of_lt hk_pos)]; norm_num
  have h3 : (P.k : ℝ) ^ (-2 : ℝ) ≤ (P.k : ℝ) ^ (-(1 / 2 : ℝ)) :=
    Real.rpow_le_rpow_of_exponent_le hk_ge1 (by norm_num)
  have h4 : (P.k : ℝ) ^ (-(1 / 2 : ℝ)) = P.sk := by
    unfold sk; rw [Real.rpow_neg (le_of_lt hk_pos), Real.sqrt_eq_rpow]
  rw [div_eq_mul_inv, hK2]
  calc (P.N : ℝ) ^ (1 / 12 : ℝ) * (P.k : ℝ) ^ (-6 : ℝ)
      ≤ (2 * (P.k : ℝ) ^ (4 : ℝ)) * (P.k : ℝ) ^ (-6 : ℝ) :=
        mul_le_mul_of_nonneg_right P.hN_pow_1_12_le (by positivity)
    _ = 2 * ((P.k : ℝ) ^ (4 : ℝ) * (P.k : ℝ) ^ (-6 : ℝ)) := by ring
    _ = 2 * (P.k : ℝ) ^ (-2 : ℝ) := by rw [← Real.rpow_add hk_pos]; norm_num
    _ ≤ 2 * (P.k : ℝ) ^ (-(1 / 2 : ℝ)) := mul_le_mul_of_nonneg_left h3 (by norm_num)
    _ = 2 * P.sk := by rw [h4]

/-- Reusable helper: turn `x^2 ≤ A * N^(2*p) * D` into `x ≤ √A * N^p * √D`. -/
lemma norm_le_sqrt_rpow_diss {x A p D : ℝ} (hx : 0 ≤ x) (hA : 0 ≤ A) (hD : 0 ≤ D)
    {N : ℕ} (hN : 1 ≤ N)
    (hsq : x ^ 2 ≤ A * (N : ℝ) ^ (2 * p) * D) :
    x ≤ Real.sqrt A * (N : ℝ) ^ p * Real.sqrt D := by
  have hN_nn : (0 : ℝ) ≤ (N : ℝ) := Nat.cast_nonneg N
  have hrhs_nn : 0 ≤ Real.sqrt A * (N : ℝ) ^ p * Real.sqrt D :=
    mul_nonneg (mul_nonneg (Real.sqrt_nonneg A) (Real.rpow_nonneg hN_nn p)) (Real.sqrt_nonneg D)
  have hsq2 : x ^ 2 ≤ (Real.sqrt A * (N : ℝ) ^ p * Real.sqrt D) ^ 2 := by
    rw [mul_pow, mul_pow, Real.sq_sqrt hA, Real.sq_sqrt hD,
      ← Real.rpow_natCast ((N : ℝ) ^ p), ← Real.rpow_mul hN_nn]
    have heq : p * ((2 : ℕ) : ℝ) = 2 * p := by push_cast; ring
    rw [heq]; exact hsq
  nlinarith

lemma norm_le_sD (P : PrepParams) {w : Velocity} (hw : HasSobolev (17 / 12) w) :
    ‖w‖ ≤ Real.sqrt (8 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * Real.sqrt (dissForm P.ν P.N w) := by
  refine norm_le_sqrt_rpow_diss (norm_nonneg w) (by have := P.hν; positivity) (dissForm_nonneg _ _ _) P.hN_ge1 ?_
  have h := norm_sq_le_dissForm P.hν P.hN_ge1 hw
  rwa [show 2 * (-(5 / 24 : ℝ)) = -(5 / 12 : ℝ) by norm_num]

lemma tildeA_l1_diff_le_sD (P : PrepParams) {u₁ u₂ : Velocity} (hw : HasSobolev (17 / 12) (u₁ - u₂)) :
    l1Norm (tildeA P.K₀ P.R u₁ - tildeA P.K₀ P.R u₂) ≤
      3 * (P.K₀ : ℝ) * Real.sqrt (2 / P.ν) * (P.N : ℝ) ^ (-(17 / 24 : ℝ)) *
        Real.sqrt (dissForm P.ν P.N (u₁ - u₂)) := by
  have hcut : ‖cutLowProj P.K₀ (u₁ - u₂)‖ ≤
      Real.sqrt (2 / P.ν) * (P.N : ℝ) ^ (-(17 / 24 : ℝ)) * Real.sqrt (dissForm P.ν P.N (u₁ - u₂)) := by
    refine norm_le_sqrt_rpow_diss (norm_nonneg _) (by have := P.hν; positivity) (dissForm_nonneg _ _ _) P.hN_ge1 ?_
    have h := cutLowProj_norm_sq_le_dissForm P.hν P.hN_ge1 P.hK_half hw
    rwa [show 2 * (-(17 / 24 : ℝ)) = -(17 / 12 : ℝ) by norm_num]
  have h2K : 2 * (P.K₀ : ℝ) + 1 ≤ 3 * (P.K₀ : ℝ) := by
    have : (1 : ℝ) ≤ (P.K₀ : ℝ) := by exact_mod_cast P.hK₀_ge1
    linarith
  calc l1Norm (tildeA P.K₀ P.R u₁ - tildeA P.K₀ P.R u₂)
      ≤ (2 * (P.K₀ : ℝ) + 1) * ‖cutLowProj P.K₀ (u₁ - u₂)‖ := (tildeA_l1_sub_le P.K₀ P.R u₁ u₂).2
    _ ≤ (3 * (P.K₀ : ℝ)) * (Real.sqrt (2 / P.ν) * (P.N : ℝ) ^ (-(17 / 24 : ℝ)) *
          Real.sqrt (dissForm P.ν P.N (u₁ - u₂))) :=
        mul_le_mul h2K hcut (norm_nonneg _) (by positivity)
    _ = 3 * (P.K₀ : ℝ) * Real.sqrt (2 / P.ν) * (P.N : ℝ) ^ (-(17 / 24 : ℝ)) *
          Real.sqrt (dissForm P.ν P.N (u₁ - u₂)) := by ring

/-- Block 1 cone bound (`PP`). -/
lemma block1_cone_le (P : PrepParams) {η : ℝ} (hη4 : η ^ 2 ≤ 4)
    {u₁ u₂ : Velocity} (hw : HasSobolev (17 / 12) (u₁ - u₂)) :
    coneNonlin P.N η (u₁ - u₂) (P.blockF1 u₁ - P.blockF1 u₂) ≤
      (1 / 60 + 192 * P.R / P.ν * P.sk) * dissForm P.ν P.N (u₁ - u₂) := by
  have hRnn : 0 ≤ P.R := le_of_lt P.hR
  have hN_pos : (0 : ℝ) < (P.N : ℝ) := Nat.cast_pos.mpr (by have := P.hN_ge1; omega)
  set w := u₁ - u₂; set D := dissForm P.ν P.N w; set sD := Real.sqrt D
  have hD_nn : 0 ≤ D := dissForm_nonneg _ _ _
  have hsub_supp : ∀ k, (P.N : ℝ) < eigenvalue k → (P.blockB1 u₁ - P.blockB1 u₂).val k = 0 := fun k hk => by
    change (P.blockB1 u₁).val k - (P.blockB1 u₂).val k = 0
    rw [P.blockB1_supp u₁ hk, P.blockB1_supp u₂ hk, sub_self]
  have hF_eq : P.blockF1 u₁ - P.blockF1 u₂ = invSqrtScale (P.blockB1 u₁ - P.blockB1 u₂) := by
    unfold blockF1; exact (map_sub invSqrtScale _ _).symm
  rw [hF_eq, coneNonlin_invSqrtScale_low P.N η w _ hsub_supp]
  set p₁ := lowProjCLM P.N u₁; set p₂ := lowProjCLM P.N u₂
  set a₁ := tildeA P.K₀ P.R u₁; set a₂ := tildeA P.K₀ P.R u₂
  have ha₁ := (tildeA_l1_le P.K₀ hRnn u₁).1; have ha₂ := (tildeA_l1_le P.K₀ hRnn u₂).1
  have hda := (tildeA_l1_sub_le P.K₀ P.R u₁ u₂).1
  have hp_sub : lowProjCLM P.N w = p₁ - p₂ := map_sub (lowProjCLM P.N) u₁ u₂
  have hsplit : P.blockB1 u₁ - P.blockB1 u₂ =
      (radialCutMap P.R P.epsP P.LP (lowAdvOp P.N a₁ ha₁) p₁ -
       radialCutMap P.R P.epsP P.LP (lowAdvOp P.N a₁ ha₁) p₂) +
      lowAdvOp P.N (a₁ - a₂) hda (radialCutPhiMap P.R p₂) := by
    have h1 := radialCutMap_sub_split P.R P.epsP P.LP (lowAdvOp P.N a₁ ha₁) (lowAdvOp P.N a₂ ha₂) p₁ p₂
    have h2 : lowAdvOp P.N a₁ ha₁ (radialCutPhiMap P.R p₂) - lowAdvOp P.N a₂ ha₂ (radialCutPhiMap P.R p₂) =
        lowAdvOp P.N (a₁ - a₂) hda (radialCutPhiMap P.R p₂) :=
      maskAdvBilin_sub_left (fun k => eigenvalue k ≤ (P.N : ℝ)) (fun k => by rw [eigenvalue_neg])
        (fun _ h => h) ha₁ ha₂ hda (lowProjCLM P.N (radialCutPhiMap P.R p₂))
    change radialCutMap P.R P.epsP P.LP (lowAdvOp P.N a₁ ha₁) p₁ -
      radialCutMap P.R P.epsP P.LP (lowAdvOp P.N a₂ ha₂) p₂ = _
    exact h1.trans (congrArg (fun x => (radialCutMap P.R P.epsP P.LP (lowAdvOp P.N a₁ ha₁) p₁ -
      radialCutMap P.R P.epsP P.LP (lowAdvOp P.N a₁ ha₁) p₂) + x) h2)
  rw [hsplit, hp_sub, inner_add_left, mul_add]
  -- Term 1a: radialCutMap monotonicity
  have h1a : η ^ 2 * inner ℝ (radialCutMap P.R P.epsP P.LP (lowAdvOp P.N a₁ ha₁) p₁ -
      radialCutMap P.R P.epsP P.LP (lowAdvOp P.N a₁ ha₁) p₂) (p₁ - p₂) ≤ (1 / 60) * D := by
    have hmon := radialCutMap_monotone_bound P.hR P.hepsP_pos P.hLP_pos
      (lowAdvOp_skew P.N a₁ ha₁) (P.lowAdvOp_tildeA_opNorm_le u₁) p₁ p₂
    have hp_norm : ‖p₁ - p₂‖ ^ 2 ≤ (8 / P.ν) * (P.N : ℝ) ^ (-(5 / 12 : ℝ)) * D := by
      rw [← hp_sub]
      exact le_trans (pow_le_pow_left₀ (norm_nonneg _) (maskProj_norm_le _ _ w) 2)
        (norm_sq_le_dissForm P.hν P.hN_ge1 hw)
    have hepsL : P.epsP * P.LP = P.ν * (P.N : ℝ) ^ (5 / 12 : ℝ) / 2000 := by
      unfold epsP; have hne : P.LP ≠ 0 := ne_of_gt P.hLP_pos; field_simp
    have hcan : (P.ν * (P.N : ℝ) ^ (5 / 12 : ℝ) / 2000) * ((8 / P.ν) * (P.N : ℝ) ^ (-(5 / 12 : ℝ))) = 8 / 2000 := by
      rw [Real.rpow_neg (le_of_lt hN_pos)]
      have hν_ne : P.ν ≠ 0 := ne_of_gt P.hν
      have hNp_ne : (P.N : ℝ) ^ (5 / 12 : ℝ) ≠ 0 := ne_of_gt (Real.rpow_pos_of_pos hN_pos _)
      field_simp
    have hinner_le : inner ℝ (radialCutMap P.R P.epsP P.LP (lowAdvOp P.N a₁ ha₁) p₁ -
        radialCutMap P.R P.epsP P.LP (lowAdvOp P.N a₁ ha₁) p₂) (p₁ - p₂) ≤ (8 / 2000) * D := by
      calc _ ≤ P.epsP * P.LP * ‖p₁ - p₂‖ ^ 2 := hmon
        _ = (P.ν * (P.N : ℝ) ^ (5 / 12 : ℝ) / 2000) * ‖p₁ - p₂‖ ^ 2 := by rw [hepsL]
        _ ≤ (P.ν * (P.N : ℝ) ^ (5 / 12 : ℝ) / 2000) * ((8 / P.ν) * (P.N : ℝ) ^ (-(5 / 12 : ℝ)) * D) :=
            mul_le_mul_of_nonneg_left hp_norm (by have := P.hν; positivity)
        _ = ((P.ν * (P.N : ℝ) ^ (5 / 12 : ℝ) / 2000) * ((8 / P.ν) * (P.N : ℝ) ^ (-(5 / 12 : ℝ)))) * D := by ring
        _ = (8 / 2000) * D := by rw [hcan]
    calc η ^ 2 * inner ℝ _ (p₁ - p₂) ≤ η ^ 2 * ((8 / 2000) * D) :=
          mul_le_mul_of_nonneg_left hinner_le (sq_nonneg η)
      _ ≤ 4 * ((8 / 2000) * D) := mul_le_mul_of_nonneg_right hη4 (by positivity)
      _ ≤ (1 / 60) * D := by nlinarith
  -- Term 1b: Δã
  have h1b : η ^ 2 * inner ℝ (lowAdvOp P.N (a₁ - a₂) hda (radialCutPhiMap P.R p₂)) (p₁ - p₂) ≤
      (192 * P.R / P.ν * P.sk) * D := by
    have hw_le := P.norm_le_sD hw
    have hp_le : ‖p₁ - p₂‖ ≤ Real.sqrt (8 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * sD := by
      rw [← hp_sub]; exact le_trans (maskProj_norm_le _ _ w) hw_le
    have hda_le := P.tildeA_l1_diff_le_sD hw
    have hcs : inner ℝ (lowAdvOp P.N (a₁ - a₂) hda (radialCutPhiMap P.R p₂)) (p₁ - p₂) ≤
        (Real.sqrt (P.N : ℝ) * l1Norm (a₁ - a₂) * (4 * P.R)) * ‖p₁ - p₂‖ := by
      have h1 := real_inner_le_norm (lowAdvOp P.N (a₁ - a₂) hda (radialCutPhiMap P.R p₂)) (p₁ - p₂)
      have h2 : ‖lowAdvOp P.N (a₁ - a₂) hda (radialCutPhiMap P.R p₂)‖ ≤
          Real.sqrt (P.N : ℝ) * l1Norm (a₁ - a₂) * (4 * P.R) := by
        calc _ ≤ ‖lowAdvOp P.N (a₁ - a₂) hda‖ * ‖radialCutPhiMap P.R p₂‖ := (lowAdvOp P.N (a₁ - a₂) hda).le_opNorm _
          _ ≤ (Real.sqrt (P.N : ℝ) * l1Norm (a₁ - a₂)) * (4 * P.R) :=
              mul_le_mul (lowAdvOp_norm_le P.N _ hda) (radialCutPhiMap_norm_le P.hR p₂) (norm_nonneg _)
                (mul_nonneg (Real.sqrt_nonneg _) (tsum_nonneg fun _ => norm_nonneg _))
      exact le_trans h1 (mul_le_mul_of_nonneg_right h2 (norm_nonneg _))
    have hsqrt_prod : Real.sqrt (2 / P.ν) * Real.sqrt (8 / P.ν) = 4 / P.ν := by
      rw [← Real.sqrt_mul (by have := P.hν; positivity)]
      have heq : (2 / P.ν) * (8 / P.ν) = (4 / P.ν) ^ 2 := by ring
      rw [heq, Real.sqrt_sq (by have := P.hν; positivity)]
    have hNpow : Real.sqrt (P.N : ℝ) * (P.N : ℝ) ^ (-(17 / 24 : ℝ)) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) =
        (P.N : ℝ) ^ (-(5 / 12 : ℝ)) := by
      rw [Real.sqrt_eq_rpow, ← Real.rpow_add hN_pos, ← Real.rpow_add hN_pos]; norm_num
    have hprod_le : (Real.sqrt (P.N : ℝ) * l1Norm (a₁ - a₂) * (4 * P.R)) * ‖p₁ - p₂‖ ≤
        (48 * P.R / P.ν) * ((P.K₀ : ℝ) * (P.N : ℝ) ^ (-(5 / 12 : ℝ))) * D := by
      calc (Real.sqrt (P.N : ℝ) * l1Norm (a₁ - a₂) * (4 * P.R)) * ‖p₁ - p₂‖
          ≤ (Real.sqrt (P.N : ℝ) * (3 * (P.K₀ : ℝ) * Real.sqrt (2 / P.ν) * (P.N : ℝ) ^ (-(17 / 24 : ℝ)) * sD) * (4 * P.R)) *
              (Real.sqrt (8 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * sD) :=
            mul_le_mul (mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left hda_le (Real.sqrt_nonneg _)) (by positivity))
              hp_le (norm_nonneg _) (by positivity)
        _ = 12 * P.R * (Real.sqrt (2 / P.ν) * Real.sqrt (8 / P.ν)) * (P.K₀ : ℝ) *
              (Real.sqrt (P.N : ℝ) * (P.N : ℝ) ^ (-(17 / 24 : ℝ)) * (P.N : ℝ) ^ (-(5 / 24 : ℝ))) * sD ^ 2 := by ring
        _ = (48 * P.R / P.ν) * ((P.K₀ : ℝ) * (P.N : ℝ) ^ (-(5 / 12 : ℝ))) * D := by
            rw [hsqrt_prod, hNpow, Real.sq_sqrt hD_nn]; ring
    have hinner_le := le_trans hcs hprod_le
    have hstep : (48 * P.R / P.ν) * ((P.K₀ : ℝ) * (P.N : ℝ) ^ (-(5 / 12 : ℝ))) * D ≤ (48 * P.R / P.ν * P.sk) * D := by
      have := mul_le_mul_of_nonneg_left P.hK_N_neg512_le_sk (show 0 ≤ 48 * P.R / P.ν by have := P.hν; positivity)
      exact mul_le_mul_of_nonneg_right this hD_nn
    calc η ^ 2 * inner ℝ _ (p₁ - p₂) ≤ η ^ 2 * ((48 * P.R / P.ν * P.sk) * D) :=
          mul_le_mul_of_nonneg_left (le_trans hinner_le hstep) (sq_nonneg η)
      _ ≤ 4 * ((48 * P.R / P.ν * P.sk) * D) :=
          mul_le_mul_of_nonneg_right hη4 (by have := P.hν; have := P.sk_pos; positivity)
      _ = (192 * P.R / P.ν * P.sk) * D := by ring
  linarith

/-- Block 2 cone bound (`QQ`). -/
lemma block2_cone_le (P : PrepParams) (η : ℝ)
    {u₁ u₂ : Velocity} (hw : HasSobolev (17 / 12) (u₁ - u₂)) :
    coneNonlin P.N η (u₁ - u₂) (P.blockF2 u₁ - P.blockF2 u₂) ≤
      (1 / 60 + 96 * P.R / P.ν * P.sk) * dissForm P.ν P.N (u₁ - u₂) := by
  have hRnn : 0 ≤ P.R := le_of_lt P.hR
  have hN_pos : (0 : ℝ) < (P.N : ℝ) := Nat.cast_pos.mpr (by have := P.hN_ge1; omega)
  set w := u₁ - u₂; set D := dissForm P.ν P.N w; set sD := Real.sqrt D
  have hD_nn : 0 ≤ D := dissForm_nonneg _ _ _
  have hsub_supp : ∀ k, ¬((P.N : ℝ) < eigenvalue k ∧ eigenvalue k ≤ ((2 * P.N : ℕ) : ℝ)) →
      (P.blockB2 u₁ - P.blockB2 u₂).val k = 0 := fun k hk => by
    change (P.blockB2 u₁).val k - (P.blockB2 u₂).val k = 0
    rw [P.blockB2_supp u₁ hk, P.blockB2_supp u₂ hk, sub_self]
  have hF_eq : P.blockF2 u₁ - P.blockF2 u₂ = invSqrtScale (P.blockB2 u₁ - P.blockB2 u₂) := by
    unfold blockF2; exact (map_sub invSqrtScale _ _).symm
  rw [hF_eq, coneNonlin_invSqrtScale_mid P.N (2 * P.N) η w _ hsub_supp]
  set q₁ := midProj P.N (2 * P.N) u₁; set q₂ := midProj P.N (2 * P.N) u₂
  set a₁ := tildeA P.K₀ P.R u₁; set a₂ := tildeA P.K₀ P.R u₂
  have ha₁ := (tildeA_l1_le P.K₀ hRnn u₁).1; have ha₂ := (tildeA_l1_le P.K₀ hRnn u₂).1
  have hda := (tildeA_l1_sub_le P.K₀ P.R u₁ u₂).1
  have hq_sub : midProj P.N (2 * P.N) w = q₁ - q₂ := map_sub (midProj P.N (2 * P.N)) u₁ u₂
  have hsplit : P.blockB2 u₁ - P.blockB2 u₂ =
      (radialCutMapPlus P.R P.epsQ P.LQ (midAdvOp P.N a₁ ha₁) q₁ -
       radialCutMapPlus P.R P.epsQ P.LQ (midAdvOp P.N a₁ ha₁) q₂) +
      midAdvOp P.N (a₁ - a₂) hda (radialCutPhiMap P.R q₂) := by
    have h1 := radialCutMapPlus_sub_split P.R P.epsQ P.LQ (midAdvOp P.N a₁ ha₁) (midAdvOp P.N a₂ ha₂) q₁ q₂
    have h2 : midAdvOp P.N a₁ ha₁ (radialCutPhiMap P.R q₂) - midAdvOp P.N a₂ ha₂ (radialCutPhiMap P.R q₂) =
        midAdvOp P.N (a₁ - a₂) hda (radialCutPhiMap P.R q₂) :=
      maskAdvBilin_sub_left (fun k => (P.N : ℝ) < eigenvalue k ∧ eigenvalue k ≤ ((2 * P.N : ℕ) : ℝ))
        (fun k => by rw [eigenvalue_neg]) (fun _ h => h.2) ha₁ ha₂ hda (midProj P.N (2 * P.N) (radialCutPhiMap P.R q₂))
    change radialCutMapPlus P.R P.epsQ P.LQ (midAdvOp P.N a₁ ha₁) q₁ -
      radialCutMapPlus P.R P.epsQ P.LQ (midAdvOp P.N a₂ ha₂) q₂ = _
    exact h1.trans (congrArg (fun x => (radialCutMapPlus P.R P.epsQ P.LQ (midAdvOp P.N a₁ ha₁) q₁ -
      radialCutMapPlus P.R P.epsQ P.LQ (midAdvOp P.N a₁ ha₁) q₂) + x) h2)
  rw [hsplit, hq_sub, inner_add_left, neg_add]
  -- Term 2a: radialCutMapPlus monotonicity
  have h2a : -inner ℝ (radialCutMapPlus P.R P.epsQ P.LQ (midAdvOp P.N a₁ ha₁) q₁ -
      radialCutMapPlus P.R P.epsQ P.LQ (midAdvOp P.N a₁ ha₁) q₂) (q₁ - q₂) ≤ (1 / 60) * D := by
    have hmon := radialCutMapPlus_monotone_bound P.hR P.hepsQ_pos P.hLQ_pos
      (midAdvOp_skew P.N a₁ ha₁) (P.midAdvOp_tildeA_opNorm_le u₁) q₁ q₂
    have hq_norm : ‖q₁ - q₂‖ ^ 2 ≤ (8 / P.ν) * (P.N : ℝ) ^ (-(5 / 12 : ℝ)) * D := by
      rw [← hq_sub]
      have hm : ‖midProj P.N (2 * P.N) w‖ ≤ ‖w‖ := by unfold midProj; exact maskProj_norm_le _ _ w
      exact le_trans (pow_le_pow_left₀ (norm_nonneg _) hm 2) (norm_sq_le_dissForm P.hν P.hN_ge1 hw)
    have hepsL : P.epsQ * P.LQ = P.ν * (P.N : ℝ) ^ (5 / 12 : ℝ) / 2000 := by
      unfold epsQ; have hne : P.LQ ≠ 0 := ne_of_gt P.hLQ_pos; field_simp
    have hcan : (P.ν * (P.N : ℝ) ^ (5 / 12 : ℝ) / 2000) * ((8 / P.ν) * (P.N : ℝ) ^ (-(5 / 12 : ℝ))) = 8 / 2000 := by
      rw [Real.rpow_neg (le_of_lt hN_pos)]
      have hν_ne : P.ν ≠ 0 := ne_of_gt P.hν
      have hNp_ne : (P.N : ℝ) ^ (5 / 12 : ℝ) ≠ 0 := ne_of_gt (Real.rpow_pos_of_pos hN_pos _)
      field_simp
    calc _ ≤ P.epsQ * P.LQ * ‖q₁ - q₂‖ ^ 2 := hmon
      _ = (P.ν * (P.N : ℝ) ^ (5 / 12 : ℝ) / 2000) * ‖q₁ - q₂‖ ^ 2 := by rw [hepsL]
      _ ≤ (P.ν * (P.N : ℝ) ^ (5 / 12 : ℝ) / 2000) * ((8 / P.ν) * (P.N : ℝ) ^ (-(5 / 12 : ℝ)) * D) :=
          mul_le_mul_of_nonneg_left hq_norm (by have := P.hν; positivity)
      _ = ((P.ν * (P.N : ℝ) ^ (5 / 12 : ℝ) / 2000) * ((8 / P.ν) * (P.N : ℝ) ^ (-(5 / 12 : ℝ)))) * D := by ring
      _ = (8 / 2000) * D := by rw [hcan]
      _ ≤ (1 / 60) * D := by nlinarith
  -- Term 2b: Δã
  have h2b : -inner ℝ (midAdvOp P.N (a₁ - a₂) hda (radialCutPhiMap P.R q₂)) (q₁ - q₂) ≤
      (96 * P.R / P.ν * P.sk) * D := by
    have hw_le := P.norm_le_sD hw
    have hq_le : ‖q₁ - q₂‖ ≤ Real.sqrt (8 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * sD := by
      rw [← hq_sub]; unfold midProj; exact le_trans (maskProj_norm_le _ _ w) hw_le
    have hda_le := P.tildeA_l1_diff_le_sD hw
    have hsqrt2N : Real.sqrt ((2 * P.N : ℕ) : ℝ) ≤ 2 * Real.sqrt (P.N : ℝ) := by
      have h1 : ((2 * P.N : ℕ) : ℝ) = 2 * (P.N : ℝ) := by push_cast; ring
      rw [h1, Real.sqrt_mul (by norm_num)]
      have h2 : Real.sqrt 2 ≤ 2 := by nlinarith [Real.sq_sqrt (by norm_num : (0 : ℝ) ≤ 2), Real.sqrt_nonneg 2]
      exact mul_le_mul_of_nonneg_right h2 (Real.sqrt_nonneg _)
    have hcs : -inner ℝ (midAdvOp P.N (a₁ - a₂) hda (radialCutPhiMap P.R q₂)) (q₁ - q₂) ≤
        (2 * Real.sqrt (P.N : ℝ) * l1Norm (a₁ - a₂) * (4 * P.R)) * ‖q₁ - q₂‖ := by
      have h1 : -inner ℝ (midAdvOp P.N (a₁ - a₂) hda (radialCutPhiMap P.R q₂)) (q₁ - q₂) ≤
          ‖midAdvOp P.N (a₁ - a₂) hda (radialCutPhiMap P.R q₂)‖ * ‖q₁ - q₂‖ := by
        rw [← inner_neg_left]
        calc inner ℝ (-midAdvOp P.N (a₁ - a₂) hda (radialCutPhiMap P.R q₂)) (q₁ - q₂)
            ≤ ‖-midAdvOp P.N (a₁ - a₂) hda (radialCutPhiMap P.R q₂)‖ * ‖q₁ - q₂‖ := real_inner_le_norm _ _
          _ = ‖midAdvOp P.N (a₁ - a₂) hda (radialCutPhiMap P.R q₂)‖ * ‖q₁ - q₂‖ := by rw [norm_neg]
      have h2 : ‖midAdvOp P.N (a₁ - a₂) hda (radialCutPhiMap P.R q₂)‖ ≤
          2 * Real.sqrt (P.N : ℝ) * l1Norm (a₁ - a₂) * (4 * P.R) := by
        calc _ ≤ ‖midAdvOp P.N (a₁ - a₂) hda‖ * ‖radialCutPhiMap P.R q₂‖ := (midAdvOp P.N (a₁ - a₂) hda).le_opNorm _
          _ ≤ (Real.sqrt ((2 * P.N : ℕ) : ℝ) * l1Norm (a₁ - a₂)) * (4 * P.R) :=
              mul_le_mul (midAdvOp_norm_le P.N _ hda) (radialCutPhiMap_norm_le P.hR q₂) (norm_nonneg _)
                (mul_nonneg (Real.sqrt_nonneg _) (tsum_nonneg fun _ => norm_nonneg _))
          _ ≤ (2 * Real.sqrt (P.N : ℝ) * l1Norm (a₁ - a₂)) * (4 * P.R) :=
              mul_le_mul_of_nonneg_right
                (mul_le_mul_of_nonneg_right hsqrt2N (tsum_nonneg fun _ => norm_nonneg _)) (by positivity)
      exact le_trans h1 (mul_le_mul_of_nonneg_right h2 (norm_nonneg _))
    have hsqrt_prod : Real.sqrt (2 / P.ν) * Real.sqrt (8 / P.ν) = 4 / P.ν := by
      rw [← Real.sqrt_mul (by have := P.hν; positivity)]
      have heq : (2 / P.ν) * (8 / P.ν) = (4 / P.ν) ^ 2 := by ring
      rw [heq, Real.sqrt_sq (by have := P.hν; positivity)]
    have hNpow : Real.sqrt (P.N : ℝ) * (P.N : ℝ) ^ (-(17 / 24 : ℝ)) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) =
        (P.N : ℝ) ^ (-(5 / 12 : ℝ)) := by
      rw [Real.sqrt_eq_rpow, ← Real.rpow_add hN_pos, ← Real.rpow_add hN_pos]; norm_num
    calc _ ≤ (2 * Real.sqrt (P.N : ℝ) * (3 * (P.K₀ : ℝ) * Real.sqrt (2 / P.ν) * (P.N : ℝ) ^ (-(17 / 24 : ℝ)) * sD) * (4 * P.R)) *
              (Real.sqrt (8 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * sD) :=
            le_trans hcs (mul_le_mul
              (mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left hda_le (by positivity)) (by positivity))
              hq_le (norm_nonneg _) (by positivity))
      _ = 24 * P.R * (Real.sqrt (2 / P.ν) * Real.sqrt (8 / P.ν)) * (P.K₀ : ℝ) *
            (Real.sqrt (P.N : ℝ) * (P.N : ℝ) ^ (-(17 / 24 : ℝ)) * (P.N : ℝ) ^ (-(5 / 24 : ℝ))) * sD ^ 2 := by ring
      _ = (96 * P.R / P.ν) * ((P.K₀ : ℝ) * (P.N : ℝ) ^ (-(5 / 12 : ℝ))) * D := by
          rw [hsqrt_prod, hNpow, Real.sq_sqrt hD_nn]; ring
      _ ≤ (96 * P.R / P.ν * P.sk) * D := by
          have := mul_le_mul_of_nonneg_left P.hK_N_neg512_le_sk (show 0 ≤ 96 * P.R / P.ν by have := P.hν; positivity)
          exact mul_le_mul_of_nonneg_right this hD_nn
  linarith

/-- Chord-avoidance near-near vanishing for `Q → P` (Block 3). -/
lemma chord_vanish_QP (P : PrepParams) {a v : Velocity}
    (ha : ∀ l, ((P.K₀ : ℝ) ^ 2) < eigenvalue l → a.val l = 0)
    (hv : ∀ m, ¬((P.N : ℝ) < eigenvalue m ∧ eigenvalue m ≤ (P.N : ℝ) + (P.ρ : ℝ)) → v.val m = 0)
    {j : Mode} (hj1 : (P.N : ℝ) - (P.ρ : ℝ) ≤ eigenvalue j) (hj2 : eigenvalue j ≤ (P.N : ℝ)) :
    advBilinCoeff a v j = 0 := by
  by_cases hj0 : j = 0
  · subst hj0; simp [advBilinCoeff]
  · unfold advBilinCoeff; rw [if_neg hj0]
    have hraw : rawBilinCoeff a v j = 0 := by
      ext r; unfold rawBilinCoeff
      change Complex.I * ∑' l : Mode, modeDot j (a.val l) * v.val (j - l) r = 0
      have h0 : (fun l : Mode => modeDot j (a.val l) * v.val (j - l) r) = fun _ => 0 := by
        ext l
        by_cases hl0 : l = 0
        · subst hl0; rw [a.prop.1, show modeDot j 0 = 0 by simp [modeDot], zero_mul]
        · by_cases hlK : ((P.K₀ : ℝ) ^ 2) < eigenvalue l
          · rw [ha l hlK, show modeDot j 0 = 0 by simp [modeDot], zero_mul]
          · push Not at hlK
            by_cases hvm : (P.N : ℝ) < eigenvalue (j - l) ∧ eigenvalue (j - l) ≤ (P.N : ℝ) + (P.ρ : ℝ)
            · exfalso
              have hch := P.hChordDown (j - l) l (eigenvalue_pos hl0)
                (by unfold K₀ at hlK; push_cast at hlK ⊢; exact hlK) hvm.1
                (by rw [sub_add_cancel]; exact hj2)
              rw [sub_add_cancel] at hch
              unfold ρ at hvm hj1
              rcases hch with h1 | h2 <;> linarith
            · rw [hv (j - l) hvm]; simp
      rw [h0, tsum_zero, mul_zero]
    rw [hraw]; ext r; rw [lerayProj_apply_ne hj0]; simp

/-- Chord-avoidance near-near vanishing for `P → Q` (Block 4). -/
lemma chord_vanish_PQ (P : PrepParams) {a v : Velocity}
    (ha : ∀ l, ((P.K₀ : ℝ) ^ 2) < eigenvalue l → a.val l = 0)
    (hv : ∀ m, ¬((P.N : ℝ) - (P.ρ : ℝ) ≤ eigenvalue m ∧ eigenvalue m ≤ (P.N : ℝ)) → v.val m = 0)
    {j : Mode} (hj1 : (P.N : ℝ) < eigenvalue j) (hj2 : eigenvalue j ≤ (P.N : ℝ) + (P.ρ : ℝ)) :
    advBilinCoeff a v j = 0 := by
  by_cases hj0 : j = 0
  · subst hj0; simp [advBilinCoeff]
  · unfold advBilinCoeff; rw [if_neg hj0]
    have hraw : rawBilinCoeff a v j = 0 := by
      ext r; unfold rawBilinCoeff
      change Complex.I * ∑' l : Mode, modeDot j (a.val l) * v.val (j - l) r = 0
      have h0 : (fun l : Mode => modeDot j (a.val l) * v.val (j - l) r) = fun _ => 0 := by
        ext l
        by_cases hl0 : l = 0
        · subst hl0; rw [a.prop.1, show modeDot j 0 = 0 by simp [modeDot], zero_mul]
        · by_cases hlK : ((P.K₀ : ℝ) ^ 2) < eigenvalue l
          · rw [ha l hlK, show modeDot j 0 = 0 by simp [modeDot], zero_mul]
          · push Not at hlK
            by_cases hvm : (P.N : ℝ) - (P.ρ : ℝ) ≤ eigenvalue (j - l) ∧ eigenvalue (j - l) ≤ (P.N : ℝ)
            · exfalso
              have hch := P.hChordUp (j - l) l (eigenvalue_pos hl0)
                (by unfold K₀ at hlK; push_cast at hlK ⊢; exact hlK) hvm.2
                (by rw [sub_add_cancel]; exact hj1)
              rw [sub_add_cancel] at hch
              unfold ρ at hvm hj2
              rcases hch with h1 | h2 <;> linarith
            · rw [hv (j - l) hvm]; simp
      rw [h0, tsum_zero, mul_zero]
    rw [hraw]; ext r; rw [lerayProj_apply_ne hj0]; simp

/-- Helper: bound a masked piece of `v` supported on `S` from `∑_{m ∈ S} ω_m ‖v_m‖^2 ≤ D`. -/
lemma finset_mask_norm_sq_le {S : Finset Mode} {ω : Mode → ℝ} (hω_nn : ∀ m, 0 ≤ ω m)
    {M : Mode → Prop} [DecidablePred M] (hSymm : ∀ m, M (-m) ↔ M m)
    {c D : ℝ} (hc : 0 < c) (hMS : ∀ m, M m → m ∈ S) (hMω : ∀ m, M m → c ≤ ω m)
    {v : Velocity} (hD : ∑ m ∈ S, ω m * ‖v.val m‖ ^ 2 ≤ D) :
    ‖maskProj M hSymm v‖ ^ 2 ≤ D / c := by
  rw [le_div_iff₀ hc, vel_norm_sq]
  have hsupp : ∀ m, m ∉ S → ‖(maskProj M hSymm v).val m‖ ^ 2 = 0 := fun m hm => by
    change ‖if M m then v.val m else 0‖ ^ 2 = 0
    rw [if_neg (fun h => hm (hMS m h)), norm_zero, zero_pow two_ne_zero]
  rw [tsum_eq_sum hsupp, Finset.sum_mul]
  calc ∑ m ∈ S, ‖(maskProj M hSymm v).val m‖ ^ 2 * c
      ≤ ∑ m ∈ S, ω m * ‖v.val m‖ ^ 2 := by
        apply Finset.sum_le_sum; intro m _
        change ‖if M m then v.val m else 0‖ ^ 2 * c ≤ ω m * ‖v.val m‖ ^ 2
        by_cases hM : M m
        · rw [if_pos hM, mul_comm]; exact mul_le_mul_of_nonneg_right (hMω m hM) (sq_nonneg _)
        · rw [if_neg hM, norm_zero, zero_pow two_ne_zero, zero_mul]
          exact mul_nonneg (hω_nn m) (sq_nonneg _)
    _ ≤ D := hD

set_option maxHeartbeats 600000 in
/-- Block 3 cone bound (`QP` cross-cut, using chord avoidance + `ω`-Lipschitz `Ψ_Q`). -/
lemma block3_cone_le (P : PrepParams) {η : ℝ} (hη4 : η ^ 2 ≤ 4)
    {u₁ u₂ : Velocity} (hw : HasSobolev (17 / 12) (u₁ - u₂)) :
    coneNonlin P.N η (u₁ - u₂) (P.blockF3 u₁ - P.blockF3 u₂) ≤
      ((64 * latConst 3 + 48) * P.R / P.ν * P.sk) * dissForm P.ν P.N (u₁ - u₂) := by
  have hRnn : 0 ≤ P.R := le_of_lt P.hR
  have hN_pos : (0 : ℝ) < (P.N : ℝ) := Nat.cast_pos.mpr (by have := P.hN_ge1; omega)
  have hρ_ge1 : (1 : ℝ) ≤ (P.ρ : ℝ) := by exact_mod_cast P.hρ_ge1
  have hρ_pos : (0 : ℝ) < (P.ρ : ℝ) := by linarith
  set w := u₁ - u₂; set D := dissForm P.ν P.N w; set sD := Real.sqrt D
  have hD_nn : 0 ≤ D := dissForm_nonneg _ _ _
  have hsub_supp : ∀ k, (P.N : ℝ) < eigenvalue k → (P.blockB3 u₁ - P.blockB3 u₂).val k = 0 := fun k hk => by
    change (P.blockB3 u₁).val k - (P.blockB3 u₂).val k = 0
    rw [P.blockB3_supp u₁ hk, P.blockB3_supp u₂ hk, sub_self]
  have hF_eq : P.blockF3 u₁ - P.blockF3 u₂ = invSqrtScale (P.blockB3 u₁ - P.blockB3 u₂) := by
    unfold blockF3; exact (map_sub invSqrtScale _ _).symm
  rw [hF_eq, coneNonlin_invSqrtScale_low P.N η w _ hsub_supp]
  set a₁ := tildeA P.K₀ P.R u₁; set a₂ := tildeA P.K₀ P.R u₂
  have ha₁ := (tildeA_l1_le P.K₀ hRnn u₁).1; have ha₂ := (tildeA_l1_le P.K₀ hRnn u₂).1
  have hda := (tildeA_l1_sub_le P.K₀ P.R u₁ u₂).1
  set v := P.psiQ u₁ - P.psiQ u₂
  set p := lowProjCLM P.N w
  have hsplit : P.blockB3 u₁ - P.blockB3 u₂ =
      maskAdvBilin (fun m => eigenvalue m ≤ (P.N : ℝ)) (fun m => by rw [eigenvalue_neg]) (fun _ h => h)
        (a₁ - a₂) hda (P.psiQ u₁) +
      maskAdvBilin (fun m => eigenvalue m ≤ (P.N : ℝ)) (fun m => by rw [eigenvalue_neg]) (fun _ h => h)
        a₂ ha₂ v := by
    unfold blockB3
    have hL := maskAdvBilin_sub_left (fun m => eigenvalue m ≤ (P.N : ℝ)) (fun m => by rw [eigenvalue_neg])
      (fun _ h => h) ha₁ ha₂ hda (P.psiQ u₁)
    have hR : maskAdvBilin (fun m => eigenvalue m ≤ (P.N : ℝ)) (fun m => by rw [eigenvalue_neg])
        (fun _ h => h) a₂ ha₂ (P.psiQ u₁) -
        maskAdvBilin (fun m => eigenvalue m ≤ (P.N : ℝ)) (fun m => by rw [eigenvalue_neg])
        (fun _ h => h) a₂ ha₂ (P.psiQ u₂) =
        maskAdvBilin (fun m => eigenvalue m ≤ (P.N : ℝ)) (fun m => by rw [eigenvalue_neg])
        (fun _ h => h) a₂ ha₂ v := by
      have := maskAdvBilin_add_right (fun m => eigenvalue m ≤ (P.N : ℝ)) (fun m => by rw [eigenvalue_neg])
        (fun _ h => h) a₂ ha₂ v (P.psiQ u₂)
      dsimp only [v] at this; rw [sub_add_cancel] at this; exact (eq_sub_of_add_eq this.symm).symm
    rw [← hL, ← hR]; abel
  rw [hsplit, inner_add_left, mul_add]
  -- Term 3b (Δã)
  have h3b : η ^ 2 * inner ℝ (maskAdvBilin (fun m => eigenvalue m ≤ (P.N : ℝ)) (fun m => by rw [eigenvalue_neg])
      (fun _ h => h) (a₁ - a₂) hda (P.psiQ u₁)) p ≤ (48 * P.R / P.ν * P.sk) * D := by
    have hp_le : ‖p‖ ≤ Real.sqrt (8 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * sD :=
      le_trans (maskProj_norm_le _ _ w) (P.norm_le_sD hw)
    have hq_le : ‖P.psiQ u₁‖ ≤ P.R :=
      norm_le_of_mem_sobolevBall (by norm_num) hRnn (weightedSobolevProj_mem_sobolevBall _ _ _ _ _ _ u₁)
    have hda_le := P.tildeA_l1_diff_le_sD hw
    have hsqrt_prod : Real.sqrt (2 / P.ν) * Real.sqrt (8 / P.ν) = 4 / P.ν := by
      rw [← Real.sqrt_mul (by have := P.hν; positivity)]
      have heq : (2 / P.ν) * (8 / P.ν) = (4 / P.ν) ^ 2 := by ring
      rw [heq, Real.sqrt_sq (by have := P.hν; positivity)]
    have hNpow : Real.sqrt (P.N : ℝ) * (P.N : ℝ) ^ (-(17 / 24 : ℝ)) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) =
        (P.N : ℝ) ^ (-(5 / 12 : ℝ)) := by
      rw [Real.sqrt_eq_rpow, ← Real.rpow_add hN_pos, ← Real.rpow_add hN_pos]; norm_num
    have hinner : inner ℝ (maskAdvBilin (fun m => eigenvalue m ≤ (P.N : ℝ)) (fun m => by rw [eigenvalue_neg])
        (fun _ h => h) (a₁ - a₂) hda (P.psiQ u₁)) p ≤ (12 * P.R / P.ν * P.sk) * D := by
      calc _ ≤ ‖maskAdvBilin (fun m => eigenvalue m ≤ (P.N : ℝ)) (fun m => by rw [eigenvalue_neg])
              (fun _ h => h) (a₁ - a₂) hda (P.psiQ u₁)‖ * ‖p‖ := real_inner_le_norm _ _
        _ ≤ (Real.sqrt (P.N : ℝ) * l1Norm (a₁ - a₂) * ‖P.psiQ u₁‖) * ‖p‖ :=
            mul_le_mul_of_nonneg_right (maskAdvBilin_norm_le _ _ _ _ _ _) (norm_nonneg _)
        _ ≤ (Real.sqrt (P.N : ℝ) * (3 * (P.K₀ : ℝ) * Real.sqrt (2 / P.ν) * (P.N : ℝ) ^ (-(17 / 24 : ℝ)) * sD) * P.R) *
              (Real.sqrt (8 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * sD) :=
            mul_le_mul (mul_le_mul (mul_le_mul_of_nonneg_left hda_le (Real.sqrt_nonneg _)) hq_le (norm_nonneg _) (by positivity))
              hp_le (norm_nonneg _) (by positivity)
        _ = 3 * P.R * (Real.sqrt (2 / P.ν) * Real.sqrt (8 / P.ν)) * (P.K₀ : ℝ) *
              (Real.sqrt (P.N : ℝ) * (P.N : ℝ) ^ (-(17 / 24 : ℝ)) * (P.N : ℝ) ^ (-(5 / 24 : ℝ))) * sD ^ 2 := by ring
        _ = (12 * P.R / P.ν) * ((P.K₀ : ℝ) * (P.N : ℝ) ^ (-(5 / 12 : ℝ))) * D := by
            rw [hsqrt_prod, hNpow, Real.sq_sqrt hD_nn]; ring
        _ ≤ (12 * P.R / P.ν * P.sk) * D := by
            have := mul_le_mul_of_nonneg_left P.hK_N_neg512_le_sk (show 0 ≤ 12 * P.R / P.ν by have := P.hν; positivity)
            exact mul_le_mul_of_nonneg_right this hD_nn
    calc η ^ 2 * inner ℝ _ p ≤ η ^ 2 * ((12 * P.R / P.ν * P.sk) * D) :=
          mul_le_mul_of_nonneg_left hinner (sq_nonneg η)
      _ ≤ 4 * ((12 * P.R / P.ν * P.sk) * D) :=
          mul_le_mul_of_nonneg_right hη4 (by have := P.hν; have := P.sk_pos; positivity)
      _ = (48 * P.R / P.ν * P.sk) * D := by ring
  -- Term 3a (chord avoidance split of v and p!)
  have hv_D : ∑ m ∈ P.SQ, specWeight P.ν P.N m * ‖v.val m‖ ^ 2 ≤ D := by
    calc ∑ m ∈ P.SQ, specWeight P.ν P.N m * ‖v.val m‖ ^ 2
        ≤ ∑ m ∈ P.SQ, specWeight P.ν P.N m * ‖w.val m‖ ^ 2 :=
          weightedSobolevProj_weighted_lip P.SQ (specWeight P.ν P.N) P.SQ_symm (specWeight_neg P.ν P.N)
            (fun m _ => specWeight_pos P.hν P.hN_ge1 m) P.R u₁ u₂
      _ ≤ D := (dissForm_summable P.hν P.N hw).sum_le_tsum P.SQ
            (fun m _ => mul_nonneg (specWeight_nonneg _ _ _) (sq_nonneg _))
  let v_near := maskProj (fun m => (P.N : ℝ) < eigenvalue m ∧ eigenvalue m ≤ (P.N : ℝ) + (P.ρ : ℝ))
    (fun m => by rw [eigenvalue_neg]) v
  let v_far := maskProj (fun m => (P.N : ℝ) + (P.ρ : ℝ) < eigenvalue m ∧ eigenvalue m ≤ ((2 * P.N : ℕ) : ℝ))
    (fun m => by rw [eigenvalue_neg]) v
  let p_near := maskProj (fun j => (P.N : ℝ) - (P.ρ : ℝ) ≤ eigenvalue j ∧ eigenvalue j ≤ (P.N : ℝ))
    (fun j => by rw [eigenvalue_neg]) p
  let p_far := maskProj (fun j => eigenvalue j < (P.N : ℝ) - (P.ρ : ℝ))
    (fun j => by rw [eigenvalue_neg]) p
  have hv_split : v = v_near + v_far := vel_ext_mode fun m => by
    change v.val m = (if (P.N : ℝ) < eigenvalue m ∧ eigenvalue m ≤ (P.N : ℝ) + (P.ρ : ℝ) then v.val m else 0) +
      (if (P.N : ℝ) + (P.ρ : ℝ) < eigenvalue m ∧ eigenvalue m ≤ ((2 * P.N : ℕ) : ℝ) then v.val m else 0)
    by_cases hm : m ∈ P.SQ
    · have hmq := (P.mem_SQ m).mp hm
      by_cases h1 : eigenvalue m ≤ (P.N : ℝ) + (P.ρ : ℝ)
      · rw [if_pos ⟨hmq.1, h1⟩, if_neg (fun h => by linarith [h.1]), add_zero]
      · push Not at h1
        rw [if_neg (fun h => by linarith [h.2]), if_pos ⟨h1, hmq.2⟩, zero_add]
    · have hv0 : v.val m = 0 := by
        change (P.psiQ u₁).val m - (P.psiQ u₂).val m = 0
        unfold psiQ
        rw [weightedSobolevProj_supp _ _ _ _ _ _ _ hm, weightedSobolevProj_supp _ _ _ _ _ _ _ hm, sub_self]
      rw [hv0]; split_ifs <;> simp
  have hp_split : p = p_near + p_far := vel_ext_mode fun j => by
    change p.val j = (if (P.N : ℝ) - (P.ρ : ℝ) ≤ eigenvalue j ∧ eigenvalue j ≤ (P.N : ℝ) then p.val j else 0) +
      (if eigenvalue j < (P.N : ℝ) - (P.ρ : ℝ) then p.val j else 0)
    by_cases hj : eigenvalue j ≤ (P.N : ℝ)
    · by_cases h1 : (P.N : ℝ) - (P.ρ : ℝ) ≤ eigenvalue j
      · rw [if_pos ⟨h1, hj⟩, if_neg (not_lt.mpr h1), add_zero]
      · push Not at h1
        rw [if_neg (fun h => by linarith [h.1]), if_pos h1, zero_add]
    · have hp0 : p.val j = 0 := by
        change (if eigenvalue j ≤ (P.N : ℝ) then w.val j else 0) = 0; rw [if_neg hj]
      rw [hp0]; split_ifs <;> simp
  have hvan : inner ℝ (maskAdvBilin (fun m => eigenvalue m ≤ (P.N : ℝ)) (fun m => by rw [eigenvalue_neg])
      (fun _ h => h) a₂ ha₂ v_near) p_near = 0 := by
    rw [vel_inner_eq_tsum]
    have h0 : (fun j : Mode => (inner ℂ ((maskAdvBilin (fun m => eigenvalue m ≤ (P.N : ℝ))
        (fun m => by rw [eigenvalue_neg]) (fun _ h => h) a₂ ha₂ v_near).val j) (p_near.val j)).re) =
        fun _ => 0 := by
      ext j
      change (inner ℂ (if eigenvalue j ≤ (P.N : ℝ) then advBilinCoeff a₂ v_near j else 0)
        (if (P.N : ℝ) - (P.ρ : ℝ) ≤ eigenvalue j ∧ eigenvalue j ≤ (P.N : ℝ) then p.val j else 0)).re = 0
      by_cases hj : (P.N : ℝ) - (P.ρ : ℝ) ≤ eigenvalue j ∧ eigenvalue j ≤ (P.N : ℝ)
      · rw [if_pos hj.2, if_pos hj]
        have hch := P.chord_vanish_QP (a := a₂) (v := v_near) (fun l hl => tildeA_supp P.K₀ P.R u₂ hl)
          (fun m hm => by
            change (if (P.N : ℝ) < eigenvalue m ∧ eigenvalue m ≤ (P.N : ℝ) + (P.ρ : ℝ) then v.val m else 0) = 0
            rw [if_neg hm]) hj.1 hj.2
        rw [hch, inner_zero_left, Complex.zero_re]
      · rw [if_neg hj, inner_zero_right, Complex.zero_re]
    rw [h0, tsum_zero]
  have hvfar_le : ‖v_far‖ ≤ Real.sqrt (2 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * (P.ρ : ℝ) ^ (-(1 / 2 : ℝ)) * sD := by
    have hsq := finset_mask_norm_sq_le (specWeight_nonneg P.ν P.N)
      (M := fun m => (P.N : ℝ) + (P.ρ : ℝ) < eigenvalue m ∧ eigenvalue m ≤ ((2 * P.N : ℕ) : ℝ))
      (fun m => by rw [eigenvalue_neg])
      (c := (P.ν / 2) * (P.N : ℝ) ^ (5 / 12 : ℝ) * (P.ρ : ℝ))
      (mul_pos (mul_pos (by have := P.hν; positivity) (Real.rpow_pos_of_pos hN_pos _)) hρ_pos)
      (fun m hm => (P.mem_SQ m).mpr ⟨by linarith [hm.1], hm.2⟩)
      (fun m hm => specWeight_ge_far_hi P.hν hρ_ge1 hm.1) hv_D
    have hsq2 : ‖v_far‖ ^ 2 ≤ (Real.sqrt (2 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * (P.ρ : ℝ) ^ (-(1 / 2 : ℝ)) * sD) ^ 2 := by
      have hdiv : D / ((P.ν / 2) * (P.N : ℝ) ^ (5 / 12 : ℝ) * (P.ρ : ℝ)) =
          (Real.sqrt (2 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * (P.ρ : ℝ) ^ (-(1 / 2 : ℝ)) * sD) ^ 2 := by
        rw [mul_pow, mul_pow, mul_pow, Real.sq_sqrt (by have := P.hν; positivity), Real.sq_sqrt hD_nn,
          ← Real.rpow_natCast ((P.N : ℝ) ^ _), ← Real.rpow_mul (le_of_lt hN_pos),
          ← Real.rpow_natCast ((P.ρ : ℝ) ^ _), ← Real.rpow_mul (le_of_lt hρ_pos)]
        rw [show (-(5 / 24 : ℝ)) * ((2 : ℕ) : ℝ) = -(5 / 12 : ℝ) by push_cast; ring,
          show (-(1 / 2 : ℝ)) * ((2 : ℕ) : ℝ) = -1 by push_cast; ring,
          Real.rpow_neg (le_of_lt hN_pos), Real.rpow_neg (le_of_lt hρ_pos), Real.rpow_one]
        have hν_ne : P.ν ≠ 0 := ne_of_gt P.hν
        have hNp_ne : (P.N : ℝ) ^ (5 / 12 : ℝ) ≠ 0 := ne_of_gt (Real.rpow_pos_of_pos hN_pos _)
        have hρ_ne : (P.ρ : ℝ) ≠ 0 := ne_of_gt hρ_pos
        field_simp
      rw [← hdiv]; exact hsq
    have hrhs_nn : 0 ≤ Real.sqrt (2 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * (P.ρ : ℝ) ^ (-(1 / 2 : ℝ)) * sD := by
      positivity
    nlinarith [norm_nonneg v_far]
  have hvnear_le : ‖v_near‖ ≤ Real.sqrt (2 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * sD := by
    have hρ_le_N : (P.ρ : ℝ) ≤ (P.N : ℝ) := by
      have hk_r : (10 : ℝ) ≤ (P.k : ℝ) := by exact_mod_cast P.hk
      have hN_r : (P.k : ℝ) ^ 48 ≤ (P.N : ℝ) := by exact_mod_cast P.hN_lo
      unfold ρ; push_cast
      have : (P.k : ℝ) ^ 9 ≤ (P.k : ℝ) ^ 48 := by
        have hk1 : (1 : ℝ) ≤ (P.k : ℝ) := by linarith
        exact pow_le_pow_right₀ hk1 (by norm_num)
      linarith
    have hsq := finset_mask_norm_sq_le (specWeight_nonneg P.ν P.N)
      (M := fun m => (P.N : ℝ) < eigenvalue m ∧ eigenvalue m ≤ (P.N : ℝ) + (P.ρ : ℝ))
      (fun m => by rw [eigenvalue_neg])
      (c := (P.ν / 2) * (P.N : ℝ) ^ (5 / 12 : ℝ))
      (mul_pos (by have := P.hν; positivity) (Real.rpow_pos_of_pos hN_pos _))
      (fun m hm => (P.mem_SQ m).mpr ⟨hm.1, by push_cast; linarith [hm.2]⟩)
      (fun m hm => specWeight_ge_of_gt P.hν hm.1) hv_D
    refine norm_le_sqrt_rpow_diss (norm_nonneg v_near) (by have := P.hν; positivity) hD_nn P.hN_ge1 ?_
    have hdiv : D / ((P.ν / 2) * (P.N : ℝ) ^ (5 / 12 : ℝ)) =
        (2 / P.ν) * (P.N : ℝ) ^ (2 * (-(5 / 24 : ℝ))) * D := by
      rw [show 2 * (-(5 / 24 : ℝ)) = -(5 / 12 : ℝ) by norm_num, Real.rpow_neg (le_of_lt hN_pos)]
      have hν_ne : P.ν ≠ 0 := ne_of_gt P.hν
      have hNp_ne : (P.N : ℝ) ^ (5 / 12 : ℝ) ≠ 0 := ne_of_gt (Real.rpow_pos_of_pos hN_pos _)
      field_simp
    rwa [← hdiv]
  have hpfar_le : ‖p_far‖ ≤ Real.sqrt (4 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * (P.ρ : ℝ) ^ (-(1 / 2 : ℝ)) * sD := by
    have hpeq : p_far = maskProj (fun j => eigenvalue j < (P.N : ℝ) - (P.ρ : ℝ))
        (fun j => by rw [eigenvalue_neg]) w := vel_ext_mode fun j => by
      change (if eigenvalue j < (P.N : ℝ) - (P.ρ : ℝ) then
        (if eigenvalue j ≤ (P.N : ℝ) then w.val j else 0) else 0) =
        if eigenvalue j < (P.N : ℝ) - (P.ρ : ℝ) then w.val j else 0
      by_cases h : eigenvalue j < (P.N : ℝ) - (P.ρ : ℝ)
      · rw [if_pos h, if_pos (by linarith), if_pos h]
      · rw [if_neg h, if_neg h]
    rw [hpeq]
    have hsq := mask_norm_sq_le_dissForm P.hν
      (c := (P.ν / 4) * (P.N : ℝ) ^ (5 / 12 : ℝ) * (P.ρ : ℝ))
      (mul_pos (mul_pos (by have := P.hν; positivity) (Real.rpow_pos_of_pos hN_pos _)) hρ_pos)
      (fun j => eigenvalue j < (P.N : ℝ) - (P.ρ : ℝ)) (fun j => by rw [eigenvalue_neg])
      (fun j hj => specWeight_ge_far_lo P.hν P.hN_ge1 (le_of_lt hρ_pos) hj) hw
    have hdiv : D / ((P.ν / 4) * (P.N : ℝ) ^ (5 / 12 : ℝ) * (P.ρ : ℝ)) =
        (Real.sqrt (4 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * (P.ρ : ℝ) ^ (-(1 / 2 : ℝ)) * sD) ^ 2 := by
      rw [mul_pow, mul_pow, mul_pow, Real.sq_sqrt (by have := P.hν; positivity), Real.sq_sqrt hD_nn,
        ← Real.rpow_natCast ((P.N : ℝ) ^ _), ← Real.rpow_mul (le_of_lt hN_pos),
        ← Real.rpow_natCast ((P.ρ : ℝ) ^ _), ← Real.rpow_mul (le_of_lt hρ_pos)]
      rw [show (-(5 / 24 : ℝ)) * ((2 : ℕ) : ℝ) = -(5 / 12 : ℝ) by push_cast; ring,
        show (-(1 / 2 : ℝ)) * ((2 : ℕ) : ℝ) = -1 by push_cast; ring,
        Real.rpow_neg (le_of_lt hN_pos), Real.rpow_neg (le_of_lt hρ_pos), Real.rpow_one]
      have hν_ne : P.ν ≠ 0 := ne_of_gt P.hν
      have hNp_ne : (P.N : ℝ) ^ (5 / 12 : ℝ) ≠ 0 := ne_of_gt (Real.rpow_pos_of_pos hN_pos _)
      have hρ_ne : (P.ρ : ℝ) ≠ 0 := ne_of_gt hρ_pos
      field_simp
    have hsq2 : ‖maskProj (fun j => eigenvalue j < (P.N : ℝ) - (P.ρ : ℝ))
        (fun j => by rw [eigenvalue_neg]) w‖ ^ 2 ≤
        (Real.sqrt (4 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * (P.ρ : ℝ) ^ (-(1 / 2 : ℝ)) * sD) ^ 2 := by
      rw [← hdiv]; exact hsq
    have hrhs_nn : 0 ≤ Real.sqrt (4 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * (P.ρ : ℝ) ^ (-(1 / 2 : ℝ)) * sD := by
      positivity
    nlinarith [norm_nonneg (maskProj (fun j => eigenvalue j < (P.N : ℝ) - (P.ρ : ℝ))
      (fun j => by rw [eigenvalue_neg]) w)]
  have h3a : η ^ 2 * inner ℝ (maskAdvBilin (fun m => eigenvalue m ≤ (P.N : ℝ)) (fun m => by rw [eigenvalue_neg])
      (fun _ h => h) a₂ ha₂ v) p ≤ (64 * latConst 3 * P.R / P.ν * P.sk) * D := by
    have hde : inner ℝ (maskAdvBilin (fun m => eigenvalue m ≤ (P.N : ℝ)) (fun m => by rw [eigenvalue_neg])
        (fun _ h => h) a₂ ha₂ v) p =
        inner ℝ (maskAdvBilin (fun m => eigenvalue m ≤ (P.N : ℝ)) (fun m => by rw [eigenvalue_neg])
          (fun _ h => h) a₂ ha₂ v_far) p +
        inner ℝ (maskAdvBilin (fun m => eigenvalue m ≤ (P.N : ℝ)) (fun m => by rw [eigenvalue_neg])
          (fun _ h => h) a₂ ha₂ v_near) p_far := by
      conv_lhs => rw [hv_split, maskAdvBilin_add_right, inner_add_left]
      conv_lhs => arg 1; rw [hp_split, inner_add_right, hvan, zero_add]
      ring
    rw [hde]
    have hNpow : Real.sqrt (P.N : ℝ) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) =
        (P.N : ℝ) ^ (1 / 12 : ℝ) := by
      rw [Real.sqrt_eq_rpow, ← Real.rpow_add hN_pos, ← Real.rpow_add hN_pos]; norm_num
    have ha2_l1 := (tildeA_l1_le P.K₀ hRnn u₂).2
    have hp_le : ‖p‖ ≤ Real.sqrt (8 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * sD :=
      le_trans (maskProj_norm_le _ _ w) (P.norm_le_sD hw)
    have hsq28 : Real.sqrt (2 / P.ν) * Real.sqrt (8 / P.ν) = 4 / P.ν := by
      rw [← Real.sqrt_mul (by have := P.hν; positivity)]
      have heq : (2 / P.ν) * (8 / P.ν) = (4 / P.ν) ^ 2 := by ring
      rw [heq, Real.sqrt_sq (by have := P.hν; positivity)]
    have hsq24 : Real.sqrt (2 / P.ν) * Real.sqrt (4 / P.ν) ≤ 4 / P.ν := by
      have : Real.sqrt (4 / P.ν) ≤ Real.sqrt (8 / P.ν) :=
        Real.sqrt_le_sqrt (div_le_div_of_nonneg_right (by norm_num) (le_of_lt P.hν))
      calc _ ≤ Real.sqrt (2 / P.ν) * Real.sqrt (8 / P.ν) := mul_le_mul_of_nonneg_left this (Real.sqrt_nonneg _)
        _ = 4 / P.ν := hsq28
    have ht1 : inner ℝ (maskAdvBilin (fun m => eigenvalue m ≤ (P.N : ℝ)) (fun m => by rw [eigenvalue_neg])
        (fun _ h => h) a₂ ha₂ v_far) p ≤ (8 * latConst 3 * P.R / P.ν * P.sk) * D := by
      calc _ ≤ ‖maskAdvBilin (fun m => eigenvalue m ≤ (P.N : ℝ)) (fun m => by rw [eigenvalue_neg])
              (fun _ h => h) a₂ ha₂ v_far‖ * ‖p‖ := real_inner_le_norm _ _
        _ ≤ (Real.sqrt (P.N : ℝ) * l1Norm a₂ * ‖v_far‖) * ‖p‖ :=
            mul_le_mul_of_nonneg_right (maskAdvBilin_norm_le _ _ _ _ _ _) (norm_nonneg _)
        _ ≤ (Real.sqrt (P.N : ℝ) * (latConst 3 * P.R) *
              (Real.sqrt (2 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * (P.ρ : ℝ) ^ (-(1 / 2 : ℝ)) * sD)) *
              (Real.sqrt (8 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * sD) :=
            mul_le_mul (mul_le_mul (mul_le_mul_of_nonneg_left ha2_l1 (Real.sqrt_nonneg _)) hvfar_le (norm_nonneg _)
              (mul_nonneg (Real.sqrt_nonneg _) (mul_nonneg (latConst_nonneg 3) hRnn)))
              hp_le (norm_nonneg _) (by have := latConst_nonneg 3; positivity)
        _ = (latConst 3 * P.R) * (Real.sqrt (2 / P.ν) * Real.sqrt (8 / P.ν)) *
              ((Real.sqrt (P.N : ℝ) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * (P.N : ℝ) ^ (-(5 / 24 : ℝ))) *
                (P.ρ : ℝ) ^ (-(1 / 2 : ℝ))) * sD ^ 2 := by ring
        _ = (4 * latConst 3 * P.R / P.ν) * ((P.N : ℝ) ^ (1 / 12 : ℝ) * (P.ρ : ℝ) ^ (-(1 / 2 : ℝ))) * D := by
            rw [hsq28, hNpow, Real.sq_sqrt hD_nn]; ring
        _ ≤ (4 * latConst 3 * P.R / P.ν) * (2 * P.sk) * D :=
            mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left P.hN_rho_le_sk
              (by have := latConst_nonneg 3; have := P.hν; positivity)) hD_nn
        _ = (8 * latConst 3 * P.R / P.ν * P.sk) * D := by ring
    have ht2 : inner ℝ (maskAdvBilin (fun m => eigenvalue m ≤ (P.N : ℝ)) (fun m => by rw [eigenvalue_neg])
        (fun _ h => h) a₂ ha₂ v_near) p_far ≤ (8 * latConst 3 * P.R / P.ν * P.sk) * D := by
      calc _ ≤ ‖maskAdvBilin (fun m => eigenvalue m ≤ (P.N : ℝ)) (fun m => by rw [eigenvalue_neg])
              (fun _ h => h) a₂ ha₂ v_near‖ * ‖p_far‖ := real_inner_le_norm _ _
        _ ≤ (Real.sqrt (P.N : ℝ) * l1Norm a₂ * ‖v_near‖) * ‖p_far‖ :=
            mul_le_mul_of_nonneg_right (maskAdvBilin_norm_le _ _ _ _ _ _) (norm_nonneg _)
        _ ≤ (Real.sqrt (P.N : ℝ) * (latConst 3 * P.R) *
              (Real.sqrt (2 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * sD)) *
              (Real.sqrt (4 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * (P.ρ : ℝ) ^ (-(1 / 2 : ℝ)) * sD) :=
            mul_le_mul (mul_le_mul (mul_le_mul_of_nonneg_left ha2_l1 (Real.sqrt_nonneg _)) hvnear_le (norm_nonneg _)
              (mul_nonneg (Real.sqrt_nonneg _) (mul_nonneg (latConst_nonneg 3) hRnn)))
              hpfar_le (norm_nonneg _) (by have := latConst_nonneg 3; positivity)
        _ = (latConst 3 * P.R) * (Real.sqrt (2 / P.ν) * Real.sqrt (4 / P.ν)) *
              ((Real.sqrt (P.N : ℝ) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * (P.N : ℝ) ^ (-(5 / 24 : ℝ))) *
                (P.ρ : ℝ) ^ (-(1 / 2 : ℝ))) * sD ^ 2 := by ring
        _ ≤ (latConst 3 * P.R) * (4 / P.ν) * ((P.N : ℝ) ^ (1 / 12 : ℝ) * (P.ρ : ℝ) ^ (-(1 / 2 : ℝ))) * D := by
            rw [hNpow, Real.sq_sqrt hD_nn]
            have h1 := mul_le_mul_of_nonneg_left hsq24 (mul_nonneg (latConst_nonneg 3) hRnn)
            exact mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_right h1 (by positivity)) hD_nn
        _ ≤ (latConst 3 * P.R) * (4 / P.ν) * (2 * P.sk) * D :=
            mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left P.hN_rho_le_sk
              (by have := latConst_nonneg 3; have := P.hν; positivity)) hD_nn
        _ = (8 * latConst 3 * P.R / P.ν * P.sk) * D := by ring
    have hsum12 : (8 * latConst 3 * P.R / P.ν * P.sk) * D + (8 * latConst 3 * P.R / P.ν * P.sk) * D =
        (16 * latConst 3 * P.R / P.ν * P.sk) * D := by ring
    calc η ^ 2 * (_ + _) ≤ η ^ 2 * ((16 * latConst 3 * P.R / P.ν * P.sk) * D) :=
          mul_le_mul_of_nonneg_left (by linarith) (sq_nonneg η)
      _ ≤ 4 * ((16 * latConst 3 * P.R / P.ν * P.sk) * D) :=
          mul_le_mul_of_nonneg_right hη4 (by have := latConst_nonneg 3; have := P.hν; have := P.sk_pos; positivity)
      _ = (64 * latConst 3 * P.R / P.ν * P.sk) * D := by ring
  have hsum_ab : (48 * P.R / P.ν * P.sk) * D + (64 * latConst 3 * P.R / P.ν * P.sk) * D =
      ((64 * latConst 3 + 48) * P.R / P.ν * P.sk) * D := by ring
  linarith

set_option maxHeartbeats 600000 in
/-- Block 4 cone bound (`PQ` cross-cut, using chord avoidance + `ω`-Lipschitz `Ψ_P`). -/
lemma block4_cone_le (P : PrepParams) (η : ℝ)
    {u₁ u₂ : Velocity} (hw : HasSobolev (17 / 12) (u₁ - u₂)) :
    coneNonlin P.N η (u₁ - u₂) (P.blockF4 u₁ - P.blockF4 u₂) ≤
      ((48 * latConst 3 + 24) * P.R / P.ν * P.sk) * dissForm P.ν P.N (u₁ - u₂) := by
  have hRnn : 0 ≤ P.R := le_of_lt P.hR
  have hN_pos : (0 : ℝ) < (P.N : ℝ) := Nat.cast_pos.mpr (by have := P.hN_ge1; omega)
  have hρ_ge1 : (1 : ℝ) ≤ (P.ρ : ℝ) := by exact_mod_cast P.hρ_ge1
  have hρ_pos : (0 : ℝ) < (P.ρ : ℝ) := by linarith
  set w := u₁ - u₂; set D := dissForm P.ν P.N w; set sD := Real.sqrt D
  have hD_nn : 0 ≤ D := dissForm_nonneg _ _ _
  have hsub_supp : ∀ k, ¬((P.N : ℝ) < eigenvalue k ∧ eigenvalue k ≤ ((2 * P.N : ℕ) : ℝ)) →
      (P.blockB4 u₁ - P.blockB4 u₂).val k = 0 := fun k hk => by
    change (P.blockB4 u₁).val k - (P.blockB4 u₂).val k = 0
    rw [P.blockB4_supp u₁ hk, P.blockB4_supp u₂ hk, sub_self]
  have hF_eq : P.blockF4 u₁ - P.blockF4 u₂ = invSqrtScale (P.blockB4 u₁ - P.blockB4 u₂) := by
    unfold blockF4; exact (map_sub invSqrtScale _ _).symm
  rw [hF_eq, coneNonlin_invSqrtScale_mid P.N (2 * P.N) η w _ hsub_supp]
  set a₁ := tildeA P.K₀ P.R u₁; set a₂ := tildeA P.K₀ P.R u₂
  have ha₁ := (tildeA_l1_le P.K₀ hRnn u₁).1; have ha₂ := (tildeA_l1_le P.K₀ hRnn u₂).1
  have hda := (tildeA_l1_sub_le P.K₀ P.R u₁ u₂).1
  set v := P.psiP u₁ - P.psiP u₂
  set q := midProj P.N (2 * P.N) w
  have hsplit : P.blockB4 u₁ - P.blockB4 u₂ =
      maskAdvBilin (fun m => (P.N : ℝ) < eigenvalue m ∧ eigenvalue m ≤ ((2 * P.N : ℕ) : ℝ))
        (fun m => by rw [eigenvalue_neg]) (fun _ h => h.2) (a₁ - a₂) hda (P.psiP u₁) +
      maskAdvBilin (fun m => (P.N : ℝ) < eigenvalue m ∧ eigenvalue m ≤ ((2 * P.N : ℕ) : ℝ))
        (fun m => by rw [eigenvalue_neg]) (fun _ h => h.2) a₂ ha₂ v := by
    unfold blockB4
    have hL := maskAdvBilin_sub_left
      (fun m => (P.N : ℝ) < eigenvalue m ∧ eigenvalue m ≤ ((2 * P.N : ℕ) : ℝ))
      (fun m => by rw [eigenvalue_neg]) (fun _ h => h.2) ha₁ ha₂ hda (P.psiP u₁)
    have hR : maskAdvBilin (fun m => (P.N : ℝ) < eigenvalue m ∧ eigenvalue m ≤ ((2 * P.N : ℕ) : ℝ))
        (fun m => by rw [eigenvalue_neg]) (fun _ h => h.2) a₂ ha₂ (P.psiP u₁) -
        maskAdvBilin (fun m => (P.N : ℝ) < eigenvalue m ∧ eigenvalue m ≤ ((2 * P.N : ℕ) : ℝ))
        (fun m => by rw [eigenvalue_neg]) (fun _ h => h.2) a₂ ha₂ (P.psiP u₂) =
        maskAdvBilin (fun m => (P.N : ℝ) < eigenvalue m ∧ eigenvalue m ≤ ((2 * P.N : ℕ) : ℝ))
        (fun m => by rw [eigenvalue_neg]) (fun _ h => h.2) a₂ ha₂ v := by
      have := maskAdvBilin_add_right
        (fun m => (P.N : ℝ) < eigenvalue m ∧ eigenvalue m ≤ ((2 * P.N : ℕ) : ℝ))
        (fun m => by rw [eigenvalue_neg]) (fun _ h => h.2) a₂ ha₂ v (P.psiP u₂)
      dsimp only [v] at this; rw [sub_add_cancel] at this; exact (eq_sub_of_add_eq this.symm).symm
    rw [← hL, ← hR]; abel
  rw [hsplit, inner_add_left, neg_add]
  have hsqrt2N : Real.sqrt ((2 * P.N : ℕ) : ℝ) ≤ 2 * Real.sqrt (P.N : ℝ) := by
    have h1 : ((2 * P.N : ℕ) : ℝ) = 2 * (P.N : ℝ) := by push_cast; ring
    rw [h1, Real.sqrt_mul (by norm_num)]
    have h2 : Real.sqrt 2 ≤ 2 := by nlinarith [Real.sq_sqrt (by norm_num : (0 : ℝ) ≤ 2), Real.sqrt_nonneg 2]
    exact mul_le_mul_of_nonneg_right h2 (Real.sqrt_nonneg _)
  have hq_le : ‖q‖ ≤ Real.sqrt (8 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * sD := by
    have hm : ‖q‖ ≤ ‖w‖ := by unfold q midProj; exact maskProj_norm_le _ _ w
    exact le_trans hm (P.norm_le_sD hw)
  -- Term 4b (Δã)
  have h4b : -inner ℝ (maskAdvBilin (fun m => (P.N : ℝ) < eigenvalue m ∧ eigenvalue m ≤ ((2 * P.N : ℕ) : ℝ))
      (fun m => by rw [eigenvalue_neg]) (fun _ h => h.2) (a₁ - a₂) hda (P.psiP u₁)) q ≤
      (24 * P.R / P.ν * P.sk) * D := by
    have hp1_le : ‖P.psiP u₁‖ ≤ P.R :=
      norm_le_of_mem_sobolevBall (by norm_num) hRnn (weightedSobolevProj_mem_sobolevBall _ _ _ _ _ _ u₁)
    have hda_le := P.tildeA_l1_diff_le_sD hw
    have hsqrt_prod : Real.sqrt (2 / P.ν) * Real.sqrt (8 / P.ν) = 4 / P.ν := by
      rw [← Real.sqrt_mul (by have := P.hν; positivity)]
      have heq : (2 / P.ν) * (8 / P.ν) = (4 / P.ν) ^ 2 := by ring
      rw [heq, Real.sqrt_sq (by have := P.hν; positivity)]
    have hNpow : Real.sqrt (P.N : ℝ) * (P.N : ℝ) ^ (-(17 / 24 : ℝ)) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) =
        (P.N : ℝ) ^ (-(5 / 12 : ℝ)) := by
      rw [Real.sqrt_eq_rpow, ← Real.rpow_add hN_pos, ← Real.rpow_add hN_pos]; norm_num
    have hneg : -inner ℝ (maskAdvBilin (fun m => (P.N : ℝ) < eigenvalue m ∧ eigenvalue m ≤ ((2 * P.N : ℕ) : ℝ))
        (fun m => by rw [eigenvalue_neg]) (fun _ h => h.2) (a₁ - a₂) hda (P.psiP u₁)) q ≤
        ‖maskAdvBilin (fun m => (P.N : ℝ) < eigenvalue m ∧ eigenvalue m ≤ ((2 * P.N : ℕ) : ℝ))
        (fun m => by rw [eigenvalue_neg]) (fun _ h => h.2) (a₁ - a₂) hda (P.psiP u₁)‖ * ‖q‖ := by
      rw [← inner_neg_left]
      exact (real_inner_le_norm _ _).trans (by rw [norm_neg])
    calc _ ≤ (Real.sqrt ((2 * P.N : ℕ) : ℝ) * l1Norm (a₁ - a₂) * ‖P.psiP u₁‖) * ‖q‖ :=
          le_trans hneg (mul_le_mul_of_nonneg_right (maskAdvBilin_norm_le _ _ _ _ _ _) (norm_nonneg _))
      _ ≤ (2 * Real.sqrt (P.N : ℝ) * (3 * (P.K₀ : ℝ) * Real.sqrt (2 / P.ν) * (P.N : ℝ) ^ (-(17 / 24 : ℝ)) * sD) * P.R) *
            (Real.sqrt (8 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * sD) :=
          mul_le_mul (mul_le_mul (mul_le_mul hsqrt2N hda_le (tsum_nonneg fun _ => norm_nonneg _) (by positivity))
            hp1_le (norm_nonneg _) (by positivity)) hq_le (norm_nonneg _) (by positivity)
      _ = 6 * P.R * (Real.sqrt (2 / P.ν) * Real.sqrt (8 / P.ν)) * (P.K₀ : ℝ) *
            (Real.sqrt (P.N : ℝ) * (P.N : ℝ) ^ (-(17 / 24 : ℝ)) * (P.N : ℝ) ^ (-(5 / 24 : ℝ))) * sD ^ 2 := by ring
      _ = (24 * P.R / P.ν) * ((P.K₀ : ℝ) * (P.N : ℝ) ^ (-(5 / 12 : ℝ))) * D := by
          rw [hsqrt_prod, hNpow, Real.sq_sqrt hD_nn]; ring
      _ ≤ (24 * P.R / P.ν * P.sk) * D := by
          have := mul_le_mul_of_nonneg_left P.hK_N_neg512_le_sk (show 0 ≤ 24 * P.R / P.ν by have := P.hν; positivity)
          exact mul_le_mul_of_nonneg_right this hD_nn
  -- Term 4a (chord avoidance split of v and q)
  have hv_D : ∑ m ∈ P.SP, specWeight P.ν P.N m * ‖v.val m‖ ^ 2 ≤ D := by
    calc ∑ m ∈ P.SP, specWeight P.ν P.N m * ‖v.val m‖ ^ 2
        ≤ ∑ m ∈ P.SP, specWeight P.ν P.N m * ‖w.val m‖ ^ 2 :=
          weightedSobolevProj_weighted_lip P.SP (specWeight P.ν P.N) P.SP_symm (specWeight_neg P.ν P.N)
            (fun m _ => specWeight_pos P.hν P.hN_ge1 m) P.R u₁ u₂
      _ ≤ D := (dissForm_summable P.hν P.N hw).sum_le_tsum P.SP
            (fun m _ => mul_nonneg (specWeight_nonneg _ _ _) (sq_nonneg _))
  let v_near := maskProj (fun m => (P.N : ℝ) - (P.ρ : ℝ) ≤ eigenvalue m ∧ eigenvalue m ≤ (P.N : ℝ))
    (fun m => by rw [eigenvalue_neg]) v
  let v_far := maskProj (fun m => eigenvalue m < (P.N : ℝ) - (P.ρ : ℝ))
    (fun m => by rw [eigenvalue_neg]) v
  let q_near := maskProj (fun j => (P.N : ℝ) < eigenvalue j ∧ eigenvalue j ≤ (P.N : ℝ) + (P.ρ : ℝ))
    (fun j => by rw [eigenvalue_neg]) q
  let q_far := maskProj (fun j => (P.N : ℝ) + (P.ρ : ℝ) < eigenvalue j ∧ eigenvalue j ≤ ((2 * P.N : ℕ) : ℝ))
    (fun j => by rw [eigenvalue_neg]) q
  have hv_split : v = v_near + v_far := vel_ext_mode fun m => by
    change v.val m = (if (P.N : ℝ) - (P.ρ : ℝ) ≤ eigenvalue m ∧ eigenvalue m ≤ (P.N : ℝ) then v.val m else 0) +
      (if eigenvalue m < (P.N : ℝ) - (P.ρ : ℝ) then v.val m else 0)
    by_cases hm : m ∈ P.SP
    · have hmp := (P.mem_SP m).mp hm
      by_cases h1 : (P.N : ℝ) - (P.ρ : ℝ) ≤ eigenvalue m
      · rw [if_pos ⟨h1, hmp⟩, if_neg (not_lt.mpr h1), add_zero]
      · push Not at h1
        rw [if_neg (fun h => by linarith [h.1]), if_pos h1, zero_add]
    · have hv0 : v.val m = 0 := by
        change (P.psiP u₁).val m - (P.psiP u₂).val m = 0
        unfold psiP
        rw [weightedSobolevProj_supp _ _ _ _ _ _ _ hm, weightedSobolevProj_supp _ _ _ _ _ _ _ hm, sub_self]
      rw [hv0]; split_ifs <;> simp
  have hq_split : q = q_near + q_far := vel_ext_mode fun j => by
    change q.val j = (if (P.N : ℝ) < eigenvalue j ∧ eigenvalue j ≤ (P.N : ℝ) + (P.ρ : ℝ) then q.val j else 0) +
      (if (P.N : ℝ) + (P.ρ : ℝ) < eigenvalue j ∧ eigenvalue j ≤ ((2 * P.N : ℕ) : ℝ) then q.val j else 0)
    by_cases hj : (P.N : ℝ) < eigenvalue j ∧ eigenvalue j ≤ ((2 * P.N : ℕ) : ℝ)
    · by_cases h1 : eigenvalue j ≤ (P.N : ℝ) + (P.ρ : ℝ)
      · rw [if_pos ⟨hj.1, h1⟩, if_neg (fun h => by linarith [h.1]), add_zero]
      · push Not at h1
        rw [if_neg (fun h => by linarith [h.2]), if_pos ⟨h1, hj.2⟩, zero_add]
    · have hq0 : q.val j = 0 := by
        change (if (P.N : ℝ) < eigenvalue j ∧ eigenvalue j ≤ ((2 * P.N : ℕ) : ℝ) then w.val j else 0) = 0
        rw [if_neg hj]
      rw [hq0]; split_ifs <;> simp
  have hvan : inner ℝ (maskAdvBilin (fun m => (P.N : ℝ) < eigenvalue m ∧ eigenvalue m ≤ ((2 * P.N : ℕ) : ℝ))
      (fun m => by rw [eigenvalue_neg]) (fun _ h => h.2) a₂ ha₂ v_near) q_near = 0 := by
    rw [vel_inner_eq_tsum]
    have h0 : (fun j : Mode => (inner ℂ ((maskAdvBilin
        (fun m => (P.N : ℝ) < eigenvalue m ∧ eigenvalue m ≤ ((2 * P.N : ℕ) : ℝ))
        (fun m => by rw [eigenvalue_neg]) (fun _ h => h.2) a₂ ha₂ v_near).val j) (q_near.val j)).re) =
        fun _ => 0 := by
      ext j
      change (inner ℂ (if (P.N : ℝ) < eigenvalue j ∧ eigenvalue j ≤ ((2 * P.N : ℕ) : ℝ) then advBilinCoeff a₂ v_near j else 0)
        (if (P.N : ℝ) < eigenvalue j ∧ eigenvalue j ≤ (P.N : ℝ) + (P.ρ : ℝ) then q.val j else 0)).re = 0
      by_cases hj : (P.N : ℝ) < eigenvalue j ∧ eigenvalue j ≤ (P.N : ℝ) + (P.ρ : ℝ)
      · rw [if_pos hj]
        split_ifs
        · have hch := P.chord_vanish_PQ (a := a₂) (v := v_near) (fun l hl => tildeA_supp P.K₀ P.R u₂ hl)
            (fun m hm => by
              change (if (P.N : ℝ) - (P.ρ : ℝ) ≤ eigenvalue m ∧ eigenvalue m ≤ (P.N : ℝ) then v.val m else 0) = 0
              rw [if_neg hm]) hj.1 hj.2
          rw [hch, inner_zero_left, Complex.zero_re]
        · rw [inner_zero_left, Complex.zero_re]
      · rw [if_neg hj, inner_zero_right, Complex.zero_re]
    rw [h0, tsum_zero]
  have hvfar_le : ‖v_far‖ ≤ Real.sqrt (4 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * (P.ρ : ℝ) ^ (-(1 / 2 : ℝ)) * sD := by
    have hsq := finset_mask_norm_sq_le (specWeight_nonneg P.ν P.N)
      (M := fun m => eigenvalue m < (P.N : ℝ) - (P.ρ : ℝ)) (fun m => by rw [eigenvalue_neg])
      (c := (P.ν / 4) * (P.N : ℝ) ^ (5 / 12 : ℝ) * (P.ρ : ℝ))
      (mul_pos (mul_pos (by have := P.hν; positivity) (Real.rpow_pos_of_pos hN_pos _)) hρ_pos)
      (fun m hm => (P.mem_SP m).mpr (by linarith))
      (fun m hm => specWeight_ge_far_lo P.hν P.hN_ge1 (le_of_lt hρ_pos) hm) hv_D
    have hdiv : D / ((P.ν / 4) * (P.N : ℝ) ^ (5 / 12 : ℝ) * (P.ρ : ℝ)) =
        (Real.sqrt (4 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * (P.ρ : ℝ) ^ (-(1 / 2 : ℝ)) * sD) ^ 2 := by
      rw [mul_pow, mul_pow, mul_pow, Real.sq_sqrt (by have := P.hν; positivity), Real.sq_sqrt hD_nn,
        ← Real.rpow_natCast ((P.N : ℝ) ^ _), ← Real.rpow_mul (le_of_lt hN_pos),
        ← Real.rpow_natCast ((P.ρ : ℝ) ^ _), ← Real.rpow_mul (le_of_lt hρ_pos)]
      rw [show (-(5 / 24 : ℝ)) * ((2 : ℕ) : ℝ) = -(5 / 12 : ℝ) by push_cast; ring,
        show (-(1 / 2 : ℝ)) * ((2 : ℕ) : ℝ) = -1 by push_cast; ring,
        Real.rpow_neg (le_of_lt hN_pos), Real.rpow_neg (le_of_lt hρ_pos), Real.rpow_one]
      have hν_ne : P.ν ≠ 0 := ne_of_gt P.hν
      have hNp_ne : (P.N : ℝ) ^ (5 / 12 : ℝ) ≠ 0 := ne_of_gt (Real.rpow_pos_of_pos hN_pos _)
      have hρ_ne : (P.ρ : ℝ) ≠ 0 := ne_of_gt hρ_pos
      field_simp
    have hsq2 : ‖v_far‖ ^ 2 ≤ (Real.sqrt (4 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * (P.ρ : ℝ) ^ (-(1 / 2 : ℝ)) * sD) ^ 2 := by
      rw [← hdiv]; exact hsq
    have hrhs_nn : 0 ≤ Real.sqrt (4 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * (P.ρ : ℝ) ^ (-(1 / 2 : ℝ)) * sD := by
      positivity
    nlinarith [norm_nonneg v_far]
  have hvnear_le : ‖v_near‖ ≤ Real.sqrt (8 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * sD := by
    have hsq := finset_mask_norm_sq_le (specWeight_nonneg P.ν P.N)
      (M := fun m => (P.N : ℝ) - (P.ρ : ℝ) ≤ eigenvalue m ∧ eigenvalue m ≤ (P.N : ℝ))
      (fun m => by rw [eigenvalue_neg])
      (c := (P.ν / 8) * (P.N : ℝ) ^ (5 / 12 : ℝ))
      (mul_pos (by have := P.hν; positivity) (Real.rpow_pos_of_pos hN_pos _))
      (fun m hm => (P.mem_SP m).mpr hm.2)
      (fun m hm => specWeight_ge_of_le P.hν P.hN_ge1 hm.2) hv_D
    refine norm_le_sqrt_rpow_diss (norm_nonneg v_near) (by have := P.hν; positivity) hD_nn P.hN_ge1 ?_
    have hdiv : D / ((P.ν / 8) * (P.N : ℝ) ^ (5 / 12 : ℝ)) =
        (8 / P.ν) * (P.N : ℝ) ^ (2 * (-(5 / 24 : ℝ))) * D := by
      rw [show 2 * (-(5 / 24 : ℝ)) = -(5 / 12 : ℝ) by norm_num, Real.rpow_neg (le_of_lt hN_pos)]
      have hν_ne : P.ν ≠ 0 := ne_of_gt P.hν
      have hNp_ne : (P.N : ℝ) ^ (5 / 12 : ℝ) ≠ 0 := ne_of_gt (Real.rpow_pos_of_pos hN_pos _)
      field_simp
    rwa [← hdiv]
  have hqfar_le : ‖q_far‖ ≤ Real.sqrt (2 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * (P.ρ : ℝ) ^ (-(1 / 2 : ℝ)) * sD := by
    have hqeq : q_far = maskProj (fun j => (P.N : ℝ) + (P.ρ : ℝ) < eigenvalue j ∧ eigenvalue j ≤ ((2 * P.N : ℕ) : ℝ))
        (fun j => by rw [eigenvalue_neg]) w := vel_ext_mode fun j => by
      change (if (P.N : ℝ) + (P.ρ : ℝ) < eigenvalue j ∧ eigenvalue j ≤ ((2 * P.N : ℕ) : ℝ) then
        (if (P.N : ℝ) < eigenvalue j ∧ eigenvalue j ≤ ((2 * P.N : ℕ) : ℝ) then w.val j else 0) else 0) =
        if (P.N : ℝ) + (P.ρ : ℝ) < eigenvalue j ∧ eigenvalue j ≤ ((2 * P.N : ℕ) : ℝ) then w.val j else 0
      by_cases h : (P.N : ℝ) + (P.ρ : ℝ) < eigenvalue j ∧ eigenvalue j ≤ ((2 * P.N : ℕ) : ℝ)
      · rw [if_pos h, if_pos ⟨by linarith [h.1], h.2⟩, if_pos h]
      · rw [if_neg h, if_neg h]
    rw [hqeq]
    have hsq := mask_norm_sq_le_dissForm P.hν
      (c := (P.ν / 2) * (P.N : ℝ) ^ (5 / 12 : ℝ) * (P.ρ : ℝ))
      (mul_pos (mul_pos (by have := P.hν; positivity) (Real.rpow_pos_of_pos hN_pos _)) hρ_pos)
      (fun j => (P.N : ℝ) + (P.ρ : ℝ) < eigenvalue j ∧ eigenvalue j ≤ ((2 * P.N : ℕ) : ℝ))
      (fun j => by rw [eigenvalue_neg]) (fun j hj => specWeight_ge_far_hi P.hν hρ_ge1 hj.1) hw
    have hdiv : D / ((P.ν / 2) * (P.N : ℝ) ^ (5 / 12 : ℝ) * (P.ρ : ℝ)) =
        (Real.sqrt (2 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * (P.ρ : ℝ) ^ (-(1 / 2 : ℝ)) * sD) ^ 2 := by
      rw [mul_pow, mul_pow, mul_pow, Real.sq_sqrt (by have := P.hν; positivity), Real.sq_sqrt hD_nn,
        ← Real.rpow_natCast ((P.N : ℝ) ^ _), ← Real.rpow_mul (le_of_lt hN_pos),
        ← Real.rpow_natCast ((P.ρ : ℝ) ^ _), ← Real.rpow_mul (le_of_lt hρ_pos)]
      rw [show (-(5 / 24 : ℝ)) * ((2 : ℕ) : ℝ) = -(5 / 12 : ℝ) by push_cast; ring,
        show (-(1 / 2 : ℝ)) * ((2 : ℕ) : ℝ) = -1 by push_cast; ring,
        Real.rpow_neg (le_of_lt hN_pos), Real.rpow_neg (le_of_lt hρ_pos), Real.rpow_one]
      have hν_ne : P.ν ≠ 0 := ne_of_gt P.hν
      have hNp_ne : (P.N : ℝ) ^ (5 / 12 : ℝ) ≠ 0 := ne_of_gt (Real.rpow_pos_of_pos hN_pos _)
      have hρ_ne : (P.ρ : ℝ) ≠ 0 := ne_of_gt hρ_pos
      field_simp
    have hsq2 : ‖maskProj (fun j => (P.N : ℝ) + (P.ρ : ℝ) < eigenvalue j ∧ eigenvalue j ≤ ((2 * P.N : ℕ) : ℝ))
        (fun j => by rw [eigenvalue_neg]) w‖ ^ 2 ≤
        (Real.sqrt (2 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * (P.ρ : ℝ) ^ (-(1 / 2 : ℝ)) * sD) ^ 2 := by
      rw [← hdiv]; exact hsq
    have hrhs_nn : 0 ≤ Real.sqrt (2 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * (P.ρ : ℝ) ^ (-(1 / 2 : ℝ)) * sD := by
      positivity
    nlinarith [norm_nonneg (maskProj (fun j => (P.N : ℝ) + (P.ρ : ℝ) < eigenvalue j ∧ eigenvalue j ≤ ((2 * P.N : ℕ) : ℝ))
      (fun j => by rw [eigenvalue_neg]) w)]
  have h4a : -inner ℝ (maskAdvBilin (fun m => (P.N : ℝ) < eigenvalue m ∧ eigenvalue m ≤ ((2 * P.N : ℕ) : ℝ))
      (fun m => by rw [eigenvalue_neg]) (fun _ h => h.2) a₂ ha₂ v) q ≤
      (48 * latConst 3 * P.R / P.ν * P.sk) * D := by
    have hde : inner ℝ (maskAdvBilin (fun m => (P.N : ℝ) < eigenvalue m ∧ eigenvalue m ≤ ((2 * P.N : ℕ) : ℝ))
        (fun m => by rw [eigenvalue_neg]) (fun _ h => h.2) a₂ ha₂ v) q =
        inner ℝ (maskAdvBilin (fun m => (P.N : ℝ) < eigenvalue m ∧ eigenvalue m ≤ ((2 * P.N : ℕ) : ℝ))
          (fun m => by rw [eigenvalue_neg]) (fun _ h => h.2) a₂ ha₂ v_far) q +
        inner ℝ (maskAdvBilin (fun m => (P.N : ℝ) < eigenvalue m ∧ eigenvalue m ≤ ((2 * P.N : ℕ) : ℝ))
          (fun m => by rw [eigenvalue_neg]) (fun _ h => h.2) a₂ ha₂ v_near) q_far := by
      conv_lhs => rw [hv_split, maskAdvBilin_add_right, inner_add_left]
      conv_lhs => arg 1; rw [hq_split, inner_add_right, hvan, zero_add]
      ring
    rw [hde, neg_add]
    have hNpow : Real.sqrt (P.N : ℝ) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) =
        (P.N : ℝ) ^ (1 / 12 : ℝ) := by
      rw [Real.sqrt_eq_rpow, ← Real.rpow_add hN_pos, ← Real.rpow_add hN_pos]; norm_num
    have ha2_l1 := (tildeA_l1_le P.K₀ hRnn u₂).2
    have hsq48 : Real.sqrt (4 / P.ν) * Real.sqrt (8 / P.ν) ≤ 8 / P.ν := by
      rw [← Real.sqrt_mul (by have := P.hν; positivity)]
      have hle : (4 / P.ν) * (8 / P.ν) ≤ (8 / P.ν) ^ 2 := by
        have hdiff : (8 / P.ν) ^ 2 - (4 / P.ν) * (8 / P.ν) = 32 * (1 / P.ν) ^ 2 := by ring
        linarith [sq_nonneg (1 / P.ν)]
      exact (Real.sqrt_le_sqrt hle).trans (by rw [Real.sqrt_sq (by have := P.hν; positivity)])
    have hsq82 : Real.sqrt (8 / P.ν) * Real.sqrt (2 / P.ν) = 4 / P.ν := by
      rw [← Real.sqrt_mul (by have := P.hν; positivity)]
      have heq : (8 / P.ν) * (2 / P.ν) = (4 / P.ν) ^ 2 := by ring
      rw [heq, Real.sqrt_sq (by have := P.hν; positivity)]
    have ht1 : -inner ℝ (maskAdvBilin (fun m => (P.N : ℝ) < eigenvalue m ∧ eigenvalue m ≤ ((2 * P.N : ℕ) : ℝ))
        (fun m => by rw [eigenvalue_neg]) (fun _ h => h.2) a₂ ha₂ v_far) q ≤
        (32 * latConst 3 * P.R / P.ν * P.sk) * D := by
      have hneg : -inner ℝ (maskAdvBilin (fun m => (P.N : ℝ) < eigenvalue m ∧ eigenvalue m ≤ ((2 * P.N : ℕ) : ℝ))
            (fun m => by rw [eigenvalue_neg]) (fun _ h => h.2) a₂ ha₂ v_far) q ≤
          ‖maskAdvBilin (fun m => (P.N : ℝ) < eigenvalue m ∧ eigenvalue m ≤ ((2 * P.N : ℕ) : ℝ))
            (fun m => by rw [eigenvalue_neg]) (fun _ h => h.2) a₂ ha₂ v_far‖ * ‖q‖ := by
        rw [← inner_neg_left]; exact (real_inner_le_norm _ _).trans (by rw [norm_neg])
      calc _ ≤ (Real.sqrt ((2 * P.N : ℕ) : ℝ) * l1Norm a₂ * ‖v_far‖) * ‖q‖ :=
            le_trans hneg (mul_le_mul_of_nonneg_right (maskAdvBilin_norm_le _ _ _ _ _ _) (norm_nonneg _))
        _ ≤ (2 * Real.sqrt (P.N : ℝ) * (latConst 3 * P.R) *
              (Real.sqrt (4 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * (P.ρ : ℝ) ^ (-(1 / 2 : ℝ)) * sD)) *
              (Real.sqrt (8 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * sD) :=
            mul_le_mul (mul_le_mul (mul_le_mul hsqrt2N ha2_l1 (tsum_nonneg fun _ => norm_nonneg _) (by positivity))
              hvfar_le (norm_nonneg _) (by have := latConst_nonneg 3; positivity))
              hq_le (norm_nonneg _) (by have := latConst_nonneg 3; positivity)
        _ = (2 * latConst 3 * P.R) * (Real.sqrt (4 / P.ν) * Real.sqrt (8 / P.ν)) *
              ((Real.sqrt (P.N : ℝ) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * (P.N : ℝ) ^ (-(5 / 24 : ℝ))) *
                (P.ρ : ℝ) ^ (-(1 / 2 : ℝ))) * sD ^ 2 := by ring
        _ ≤ (2 * latConst 3 * P.R) * (8 / P.ν) * ((P.N : ℝ) ^ (1 / 12 : ℝ) * (P.ρ : ℝ) ^ (-(1 / 2 : ℝ))) * D := by
            rw [hNpow, Real.sq_sqrt hD_nn]
            have h1 := mul_le_mul_of_nonneg_left hsq48
              (show 0 ≤ 2 * latConst 3 * P.R by have := latConst_nonneg 3; positivity)
            exact mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_right h1 (by positivity)) hD_nn
        _ ≤ (2 * latConst 3 * P.R) * (8 / P.ν) * (2 * P.sk) * D :=
            mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left P.hN_rho_le_sk
              (by have := latConst_nonneg 3; have := P.hν; positivity)) hD_nn
        _ = (32 * latConst 3 * P.R / P.ν * P.sk) * D := by ring
    have ht2 : -inner ℝ (maskAdvBilin (fun m => (P.N : ℝ) < eigenvalue m ∧ eigenvalue m ≤ ((2 * P.N : ℕ) : ℝ))
        (fun m => by rw [eigenvalue_neg]) (fun _ h => h.2) a₂ ha₂ v_near) q_far ≤
        (16 * latConst 3 * P.R / P.ν * P.sk) * D := by
      have hneg : -inner ℝ (maskAdvBilin (fun m => (P.N : ℝ) < eigenvalue m ∧ eigenvalue m ≤ ((2 * P.N : ℕ) : ℝ))
            (fun m => by rw [eigenvalue_neg]) (fun _ h => h.2) a₂ ha₂ v_near) q_far ≤
          ‖maskAdvBilin (fun m => (P.N : ℝ) < eigenvalue m ∧ eigenvalue m ≤ ((2 * P.N : ℕ) : ℝ))
            (fun m => by rw [eigenvalue_neg]) (fun _ h => h.2) a₂ ha₂ v_near‖ * ‖q_far‖ := by
        rw [← inner_neg_left]; exact (real_inner_le_norm _ _).trans (by rw [norm_neg])
      calc _ ≤ (Real.sqrt ((2 * P.N : ℕ) : ℝ) * l1Norm a₂ * ‖v_near‖) * ‖q_far‖ :=
            le_trans hneg (mul_le_mul_of_nonneg_right (maskAdvBilin_norm_le _ _ _ _ _ _) (norm_nonneg _))
        _ ≤ (2 * Real.sqrt (P.N : ℝ) * (latConst 3 * P.R) *
              (Real.sqrt (8 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * sD)) *
              (Real.sqrt (2 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * (P.ρ : ℝ) ^ (-(1 / 2 : ℝ)) * sD) :=
            mul_le_mul (mul_le_mul (mul_le_mul hsqrt2N ha2_l1 (tsum_nonneg fun _ => norm_nonneg _) (by positivity))
              hvnear_le (norm_nonneg _) (by have := latConst_nonneg 3; positivity))
              hqfar_le (norm_nonneg _) (by have := latConst_nonneg 3; positivity)
        _ = (2 * latConst 3 * P.R) * (Real.sqrt (8 / P.ν) * Real.sqrt (2 / P.ν)) *
              ((Real.sqrt (P.N : ℝ) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * (P.N : ℝ) ^ (-(5 / 24 : ℝ))) *
                (P.ρ : ℝ) ^ (-(1 / 2 : ℝ))) * sD ^ 2 := by ring
        _ = (8 * latConst 3 * P.R / P.ν) * ((P.N : ℝ) ^ (1 / 12 : ℝ) * (P.ρ : ℝ) ^ (-(1 / 2 : ℝ))) * D := by
            rw [hsq82, hNpow, Real.sq_sqrt hD_nn]; ring
        _ ≤ (8 * latConst 3 * P.R / P.ν) * (2 * P.sk) * D :=
            mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left P.hN_rho_le_sk
              (by have := latConst_nonneg 3; have := P.hν; positivity)) hD_nn
        _ = (16 * latConst 3 * P.R / P.ν * P.sk) * D := by ring
    have hsum12 : (32 * latConst 3 * P.R / P.ν * P.sk) * D + (16 * latConst 3 * P.R / P.ν * P.sk) * D =
        (48 * latConst 3 * P.R / P.ν * P.sk) * D := by ring
    linarith
  have hsum_ab : (24 * P.R / P.ν * P.sk) * D + (48 * latConst 3 * P.R / P.ν * P.sk) * D =
      ((48 * latConst 3 + 24) * P.R / P.ν * P.sk) * D := by ring
  linarith

/-- Block 5 cone bound (`QH`). -/
lemma block5_cone_le (P : PrepParams) (η : ℝ)
    {u₁ u₂ : Velocity} (hw : HasSobolev (17 / 12) (u₁ - u₂)) :
    coneNonlin P.N η (u₁ - u₂) (P.blockF5 u₁ - P.blockF5 u₂) ≤
      ((8 * latConst 3 + 12) * P.R / P.ν * P.sk) * dissForm P.ν P.N (u₁ - u₂) := by
  have hRnn : 0 ≤ P.R := le_of_lt P.hR
  have hN_pos : (0 : ℝ) < (P.N : ℝ) := Nat.cast_pos.mpr (by have := P.hN_ge1; omega)
  have hN_ge1 : (1 : ℝ) ≤ (P.N : ℝ) := by exact_mod_cast P.hN_ge1
  set w := u₁ - u₂; set D := dissForm P.ν P.N w; set sD := Real.sqrt D
  have hD_nn : 0 ≤ D := dissForm_nonneg _ _ _
  have hw1 : HasSobolev 1 w := hasSobolev_mono (by norm_num : (1 : ℝ) ≤ 17 / 12) hw
  have hsupp : ∀ k, eigenvalue k ≤ ((2 * P.N : ℕ) : ℝ) → (P.blockF5 u₁ - P.blockF5 u₂).val k = 0 := fun k hk => by
    change (P.blockF5 u₁).val k - (P.blockF5 u₂).val k = 0
    rw [P.blockF5_supp u₁ hk, P.blockF5_supp u₂ hk, sub_self]
  have hcone := coneNonlin_le_hi P.N η hw1 (P.blockF5 u₁ - P.blockF5 u₂) hsupp
  have hhi1 : sobolevNorm 1 (hiProj (2 * P.N) w) ≤
      Real.sqrt (4 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * sD := by
    refine norm_le_sqrt_rpow_diss (sobolevNorm_nonneg _ _) (by have := P.hν; positivity) hD_nn P.hN_ge1 ?_
    rw [sobolevNorm_sq]
    have h := hiProj_sobolevSq1_le_dissForm P.hν P.hN_ge10 hw
    rwa [show 2 * (-(5 / 24 : ℝ)) = -(5 / 12 : ℝ) by norm_num]
  set a₁ := tildeA P.K₀ P.R u₁; set a₂ := tildeA P.K₀ P.R u₂
  set v₁ := midProj P.N (2 * P.N) (sobolevProj 3 P.R u₁)
  set v₂ := midProj P.N (2 * P.N) (sobolevProj 3 P.R u₂)
  have hda := (tildeA_l1_sub_le P.K₀ P.R u₁ u₂).1
  have ha₂ := (tildeA_l1_le P.K₀ hRnn u₂).1
  have hF5_norm : ‖P.blockF5 u₁ - P.blockF5 u₂‖ ≤
      (3 * (P.K₀ : ℝ) * Real.sqrt (2 / P.ν) * (P.N : ℝ) ^ (-(17 / 24 : ℝ)) * P.R +
       latConst 3 * P.R * Real.sqrt (8 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ))) * sD := by
    have h1 : ‖P.blockF5 u₁ - P.blockF5 u₂‖ ≤
        ‖invSqrtAdvBilin a₁ v₁ (invSqrtAdvBilin_summable_of_l1_left (tildeA_l1_le P.K₀ hRnn u₁).1 v₁).1 -
          invSqrtAdvBilin a₂ v₂ (invSqrtAdvBilin_summable_of_l1_left ha₂ v₂).1‖ := by
      unfold blockF5; rw [← map_sub]; unfold hiProj; exact maskProj_norm_le _ _ _
    rw [invSqrtAdvBilin_sub_split _ _ (invSqrtAdvBilin_summable_of_l1_left hda v₁).1
      (invSqrtAdvBilin_summable_of_l1_left ha₂ (v₁ - v₂)).1] at h1
    have hv1 : ‖v₁‖ ≤ P.R := by
      have hm : ‖v₁‖ ≤ ‖sobolevProj 3 P.R u₁‖ := by unfold v₁ midProj; exact maskProj_norm_le _ _ _
      exact le_trans hm (norm_le_of_mem_sobolevBall (by norm_num) hRnn (sobolevProj_mem 3 P.R u₁))
    have hdv : ‖v₁ - v₂‖ ≤ ‖w‖ := by
      have hm : ‖v₁ - v₂‖ ≤ ‖sobolevProj 3 P.R u₁ - sobolevProj 3 P.R u₂‖ := by
        dsimp only [v₁, v₂]; rw [← map_sub]; unfold midProj; exact maskProj_norm_le _ _ _
      have hl := (sobolevProj_lipschitz 3 P.R).dist_le_mul u₁ u₂
      rw [NNReal.coe_one, one_mul, dist_eq_norm, dist_eq_norm] at hl
      exact le_trans hm hl
    have ht1 : ‖invSqrtAdvBilin (a₁ - a₂) v₁ (invSqrtAdvBilin_summable_of_l1_left hda v₁).1‖ ≤
        3 * (P.K₀ : ℝ) * Real.sqrt (2 / P.ν) * (P.N : ℝ) ^ (-(17 / 24 : ℝ)) * P.R * sD := by
      calc _ ≤ l1Norm (a₁ - a₂) * ‖v₁‖ := invSqrtAdvBilin_norm_le_l1_left hda v₁ _
        _ ≤ (3 * (P.K₀ : ℝ) * Real.sqrt (2 / P.ν) * (P.N : ℝ) ^ (-(17 / 24 : ℝ)) * sD) * P.R :=
            mul_le_mul (P.tildeA_l1_diff_le_sD hw) hv1 (norm_nonneg _) (by positivity)
        _ = 3 * (P.K₀ : ℝ) * Real.sqrt (2 / P.ν) * (P.N : ℝ) ^ (-(17 / 24 : ℝ)) * P.R * sD := by ring
    have ht2 : ‖invSqrtAdvBilin a₂ (v₁ - v₂) (invSqrtAdvBilin_summable_of_l1_left ha₂ (v₁ - v₂)).1‖ ≤
        latConst 3 * P.R * Real.sqrt (8 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * sD := by
      calc _ ≤ l1Norm a₂ * ‖v₁ - v₂‖ := invSqrtAdvBilin_norm_le_l1_left ha₂ (v₁ - v₂) _
        _ ≤ (latConst 3 * P.R) * (Real.sqrt (8 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * sD) :=
            mul_le_mul (tildeA_l1_le P.K₀ hRnn u₂).2 (le_trans hdv (P.norm_le_sD hw)) (norm_nonneg _)
              (mul_nonneg (latConst_nonneg 3) hRnn)
        _ = latConst 3 * P.R * Real.sqrt (8 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * sD := by ring
    have htri := norm_add_le
      (invSqrtAdvBilin (a₁ - a₂) v₁ (invSqrtAdvBilin_summable_of_l1_left hda v₁).1)
      (invSqrtAdvBilin a₂ (v₁ - v₂) (invSqrtAdvBilin_summable_of_l1_left ha₂ (v₁ - v₂)).1)
    linarith
  have hsq42 : Real.sqrt (4 / P.ν) * Real.sqrt (2 / P.ν) ≤ 4 / P.ν := by
    rw [← Real.sqrt_mul (by have := P.hν; positivity)]
    have hle : (4 / P.ν) * (2 / P.ν) ≤ (4 / P.ν) ^ 2 := by
      have hdiff : (4 / P.ν) ^ 2 - (4 / P.ν) * (2 / P.ν) = 8 * (1 / P.ν) ^ 2 := by ring
      linarith [sq_nonneg (1 / P.ν)]
    exact (Real.sqrt_le_sqrt hle).trans (by rw [Real.sqrt_sq (by have := P.hν; positivity)])
  have hsq48 : Real.sqrt (4 / P.ν) * Real.sqrt (8 / P.ν) ≤ 8 / P.ν := by
    rw [← Real.sqrt_mul (by have := P.hν; positivity)]
    have hle : (4 / P.ν) * (8 / P.ν) ≤ (8 / P.ν) ^ 2 := by
      have hdiff : (8 / P.ν) ^ 2 - (4 / P.ν) * (8 / P.ν) = 32 * (1 / P.ν) ^ 2 := by ring
      linarith [sq_nonneg (1 / P.ν)]
    exact (Real.sqrt_le_sqrt hle).trans (by rw [Real.sqrt_sq (by have := P.hν; positivity)])
  have hN11 : (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * (P.N : ℝ) ^ (-(17 / 24 : ℝ)) ≤ (P.N : ℝ) ^ (-(5 / 12 : ℝ)) := by
    rw [← Real.rpow_add hN_pos]
    exact Real.rpow_le_rpow_of_exponent_le hN_ge1 (by norm_num)
  have hN5 : (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) = (P.N : ℝ) ^ (-(5 / 12 : ℝ)) := by
    rw [← Real.rpow_add hN_pos]; norm_num
  have hmul := mul_le_mul hhi1 hF5_norm (norm_nonneg _) (by positivity)
  have hexp : (Real.sqrt (4 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * sD) *
      ((3 * (P.K₀ : ℝ) * Real.sqrt (2 / P.ν) * (P.N : ℝ) ^ (-(17 / 24 : ℝ)) * P.R +
        latConst 3 * P.R * Real.sqrt (8 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ))) * sD) =
      (3 * P.R * (Real.sqrt (4 / P.ν) * Real.sqrt (2 / P.ν)) *
        ((P.K₀ : ℝ) * ((P.N : ℝ) ^ (-(5 / 24 : ℝ)) * (P.N : ℝ) ^ (-(17 / 24 : ℝ)))) +
       latConst 3 * P.R * (Real.sqrt (4 / P.ν) * Real.sqrt (8 / P.ν)) *
        ((P.N : ℝ) ^ (-(5 / 24 : ℝ)) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)))) * sD ^ 2 := by ring
  rw [hexp, Real.sq_sqrt hD_nn, hN5] at hmul
  have ha_bd : 3 * P.R * (Real.sqrt (4 / P.ν) * Real.sqrt (2 / P.ν)) *
      ((P.K₀ : ℝ) * ((P.N : ℝ) ^ (-(5 / 24 : ℝ)) * (P.N : ℝ) ^ (-(17 / 24 : ℝ)))) ≤ 12 * P.R / P.ν * P.sk := by
    calc _ ≤ 3 * P.R * (4 / P.ν) * ((P.K₀ : ℝ) * (P.N : ℝ) ^ (-(5 / 12 : ℝ))) :=
          mul_le_mul (mul_le_mul_of_nonneg_left hsq42 (by positivity))
            (mul_le_mul_of_nonneg_left hN11 (Nat.cast_nonneg _)) (by positivity) (by have := P.hν; positivity)
      _ ≤ 3 * P.R * (4 / P.ν) * P.sk :=
          mul_le_mul_of_nonneg_left P.hK_N_neg512_le_sk (by have := P.hν; positivity)
      _ = 12 * P.R / P.ν * P.sk := by ring
  have hb_bd : latConst 3 * P.R * (Real.sqrt (4 / P.ν) * Real.sqrt (8 / P.ν)) * (P.N : ℝ) ^ (-(5 / 12 : ℝ)) ≤
      8 * latConst 3 * P.R / P.ν * P.sk := by
    calc _ ≤ latConst 3 * P.R * (8 / P.ν) * P.sk :=
          mul_le_mul (mul_le_mul_of_nonneg_left hsq48 (mul_nonneg (latConst_nonneg 3) hRnn))
            P.hN_neg512_le_sk (by positivity) (by have := latConst_nonneg 3; have := P.hν; positivity)
      _ = 8 * latConst 3 * P.R / P.ν * P.sk := by ring
  have hadd : 12 * P.R / P.ν * P.sk + 8 * latConst 3 * P.R / P.ν * P.sk =
      (8 * latConst 3 + 12) * P.R / P.ν * P.sk := by ring
  exact le_trans hcone (le_trans hmul (mul_le_mul_of_nonneg_right (by linarith) hD_nn))

/-- Block 6 cone bound (`H2`, using `Q_{2N}`-1-Lipschitzness of `tildeH`!). -/
lemma block6_cone_le (P : PrepParams) {η : ℝ} (hη4 : η ^ 2 ≤ 4)
    {u₁ u₂ : Velocity} (hw : HasSobolev (17 / 12) (u₁ - u₂)) :
    coneNonlin P.N η (u₁ - u₂) (P.blockF6 u₁ - P.blockF6 u₂) ≤
      ((32 * latConst 3 + 96) * P.R / P.ν * P.sk) * dissForm P.ν P.N (u₁ - u₂) := by
  have hRnn : 0 ≤ P.R := le_of_lt P.hR
  have hN_pos : (0 : ℝ) < (P.N : ℝ) := Nat.cast_pos.mpr (by have := P.hN_ge1; omega)
  set w := u₁ - u₂; set D := dissForm P.ν P.N w; set sD := Real.sqrt D
  have hD_nn : 0 ≤ D := dissForm_nonneg _ _ _
  have hw1 : HasSobolev 1 w := hasSobolev_mono (by norm_num : (1 : ℝ) ≤ 17 / 12) hw
  have hcone := coneNonlin_le_H1 (N := P.N) hη4 hw1 (P.blockF6 u₁ - P.blockF6 u₂)
  have hH1 : sobolevNorm 1 w ≤ Real.sqrt (16 / P.ν) * (P.N : ℝ) ^ (7 / 24 : ℝ) * sD := by
    refine norm_le_sqrt_rpow_diss (sobolevNorm_nonneg _ _) (by have := P.hν; positivity) hD_nn P.hN_ge1 ?_
    rw [sobolevNorm_sq]
    have h := sobolevSq1_le_dissForm P.hν P.hN_ge10 hw
    rwa [show 2 * (7 / 24 : ℝ) = 7 / 12 by norm_num]
  have hhi2 : ‖hiProj (2 * P.N) w‖ ≤ Real.sqrt (4 / P.ν) * (P.N : ℝ) ^ (-(17 / 24 : ℝ)) * sD := by
    refine norm_le_sqrt_rpow_diss (norm_nonneg _) (by have := P.hν; positivity) hD_nn P.hN_ge1 ?_
    have h := hiProj_norm_sq_le_dissForm P.hν P.hN_ge10 hw
    rwa [show 2 * (-(17 / 24 : ℝ)) = -(17 / 12 : ℝ) by norm_num]
  set a₁ := tildeA P.K₀ P.R u₁; set a₂ := tildeA P.K₀ P.R u₂
  set v₁ := tildeH (2 * P.N) P.R u₁; set v₂ := tildeH (2 * P.N) P.R u₂
  have hda := (tildeA_l1_sub_le P.K₀ P.R u₁ u₂).1
  have ha₂ := (tildeA_l1_le P.K₀ hRnn u₂).1
  have hF6_norm : ‖P.blockF6 u₁ - P.blockF6 u₂‖ ≤
      (3 * (P.K₀ : ℝ) * Real.sqrt (2 / P.ν) * P.R + latConst 3 * P.R * Real.sqrt (4 / P.ν)) *
        (P.N : ℝ) ^ (-(17 / 24 : ℝ)) * sD := by
    have heq : P.blockF6 u₁ - P.blockF6 u₂ =
        invSqrtAdvBilin (a₁ - a₂) v₁ (invSqrtAdvBilin_summable_of_l1_left hda v₁).1 +
        invSqrtAdvBilin a₂ (v₁ - v₂) (invSqrtAdvBilin_summable_of_l1_left ha₂ (v₁ - v₂)).1 :=
      invSqrtAdvBilin_sub_split _ _ _ _
    have hv1 : ‖v₁‖ ≤ P.R := norm_le_of_mem_sobolevBall (by norm_num) hRnn (tildeH_mem_sobolevBall _ _ u₁)
    have hdv : ‖v₁ - v₂‖ ≤ ‖hiProj (2 * P.N) w‖ := tildeH_norm_sub_le (2 * P.N) P.R u₁ u₂
    have ht1 : ‖invSqrtAdvBilin (a₁ - a₂) v₁ (invSqrtAdvBilin_summable_of_l1_left hda v₁).1‖ ≤
        3 * (P.K₀ : ℝ) * Real.sqrt (2 / P.ν) * P.R * (P.N : ℝ) ^ (-(17 / 24 : ℝ)) * sD := by
      calc _ ≤ l1Norm (a₁ - a₂) * ‖v₁‖ := invSqrtAdvBilin_norm_le_l1_left hda v₁ _
        _ ≤ (3 * (P.K₀ : ℝ) * Real.sqrt (2 / P.ν) * (P.N : ℝ) ^ (-(17 / 24 : ℝ)) * sD) * P.R :=
            mul_le_mul (P.tildeA_l1_diff_le_sD hw) hv1 (norm_nonneg _) (by positivity)
        _ = 3 * (P.K₀ : ℝ) * Real.sqrt (2 / P.ν) * P.R * (P.N : ℝ) ^ (-(17 / 24 : ℝ)) * sD := by ring
    have ht2 : ‖invSqrtAdvBilin a₂ (v₁ - v₂) (invSqrtAdvBilin_summable_of_l1_left ha₂ (v₁ - v₂)).1‖ ≤
        latConst 3 * P.R * Real.sqrt (4 / P.ν) * (P.N : ℝ) ^ (-(17 / 24 : ℝ)) * sD := by
      calc _ ≤ l1Norm a₂ * ‖v₁ - v₂‖ := invSqrtAdvBilin_norm_le_l1_left ha₂ (v₁ - v₂) _
        _ ≤ (latConst 3 * P.R) * (Real.sqrt (4 / P.ν) * (P.N : ℝ) ^ (-(17 / 24 : ℝ)) * sD) :=
            mul_le_mul (tildeA_l1_le P.K₀ hRnn u₂).2 (le_trans hdv hhi2) (norm_nonneg _)
              (mul_nonneg (latConst_nonneg 3) hRnn)
        _ = latConst 3 * P.R * Real.sqrt (4 / P.ν) * (P.N : ℝ) ^ (-(17 / 24 : ℝ)) * sD := by ring
    rw [heq]
    have htri := norm_add_le
      (invSqrtAdvBilin (a₁ - a₂) v₁ (invSqrtAdvBilin_summable_of_l1_left hda v₁).1)
      (invSqrtAdvBilin a₂ (v₁ - v₂) (invSqrtAdvBilin_summable_of_l1_left ha₂ (v₁ - v₂)).1)
    linarith
  have hsq162 : Real.sqrt (16 / P.ν) * Real.sqrt (2 / P.ν) ≤ 8 / P.ν := by
    rw [← Real.sqrt_mul (by have := P.hν; positivity)]
    have hle : (16 / P.ν) * (2 / P.ν) ≤ (8 / P.ν) ^ 2 := by
      have hdiff : (8 / P.ν) ^ 2 - (16 / P.ν) * (2 / P.ν) = 32 * (1 / P.ν) ^ 2 := by ring
      linarith [sq_nonneg (1 / P.ν)]
    exact (Real.sqrt_le_sqrt hle).trans (by rw [Real.sqrt_sq (by have := P.hν; positivity)])
  have hsq164 : Real.sqrt (16 / P.ν) * Real.sqrt (4 / P.ν) = 8 / P.ν := by
    rw [← Real.sqrt_mul (by have := P.hν; positivity)]
    have heq : (16 / P.ν) * (4 / P.ν) = (8 / P.ν) ^ 2 := by ring
    rw [heq, Real.sqrt_sq (by have := P.hν; positivity)]
  have hN5 : (P.N : ℝ) ^ (7 / 24 : ℝ) * (P.N : ℝ) ^ (-(17 / 24 : ℝ)) = (P.N : ℝ) ^ (-(5 / 12 : ℝ)) := by
    rw [← Real.rpow_add hN_pos]; norm_num
  have hmul := mul_le_mul_of_nonneg_left (mul_le_mul hH1 hF6_norm (norm_nonneg _) (by positivity))
    (by norm_num : (0 : ℝ) ≤ 4)
  have hexp : 4 * ((Real.sqrt (16 / P.ν) * (P.N : ℝ) ^ (7 / 24 : ℝ) * sD) *
      ((3 * (P.K₀ : ℝ) * Real.sqrt (2 / P.ν) * P.R + latConst 3 * P.R * Real.sqrt (4 / P.ν)) *
        (P.N : ℝ) ^ (-(17 / 24 : ℝ)) * sD)) =
      (12 * P.R * (Real.sqrt (16 / P.ν) * Real.sqrt (2 / P.ν)) *
        ((P.K₀ : ℝ) * ((P.N : ℝ) ^ (7 / 24 : ℝ) * (P.N : ℝ) ^ (-(17 / 24 : ℝ)))) +
       4 * latConst 3 * P.R * (Real.sqrt (16 / P.ν) * Real.sqrt (4 / P.ν)) *
        ((P.N : ℝ) ^ (7 / 24 : ℝ) * (P.N : ℝ) ^ (-(17 / 24 : ℝ)))) * sD ^ 2 := by ring
  rw [hexp, Real.sq_sqrt hD_nn, hN5] at hmul
  have ha_bd : 12 * P.R * (Real.sqrt (16 / P.ν) * Real.sqrt (2 / P.ν)) *
      ((P.K₀ : ℝ) * (P.N : ℝ) ^ (-(5 / 12 : ℝ))) ≤ 96 * P.R / P.ν * P.sk := by
    calc _ ≤ 12 * P.R * (8 / P.ν) * P.sk :=
          mul_le_mul (mul_le_mul_of_nonneg_left hsq162 (by positivity))
            P.hK_N_neg512_le_sk (by positivity) (by have := P.hν; positivity)
      _ = 96 * P.R / P.ν * P.sk := by ring
  have hb_bd : 4 * latConst 3 * P.R * (Real.sqrt (16 / P.ν) * Real.sqrt (4 / P.ν)) * (P.N : ℝ) ^ (-(5 / 12 : ℝ)) ≤
      32 * latConst 3 * P.R / P.ν * P.sk := by
    rw [hsq164]
    calc _ ≤ 4 * latConst 3 * P.R * (8 / P.ν) * P.sk :=
          mul_le_mul_of_nonneg_left P.hN_neg512_le_sk (by have := latConst_nonneg 3; have := P.hν; positivity)
      _ = 32 * latConst 3 * P.R / P.ν * P.sk := by ring
  have hadd : 96 * P.R / P.ν * P.sk + 32 * latConst 3 * P.R / P.ν * P.sk =
      (32 * latConst 3 + 96) * P.R / P.ν * P.sk := by ring
  calc coneNonlin P.N η w (P.blockF6 u₁ - P.blockF6 u₂)
      ≤ 4 * sobolevNorm 1 w * ‖P.blockF6 u₁ - P.blockF6 u₂‖ := hcone
    _ = 4 * (sobolevNorm 1 w * ‖P.blockF6 u₁ - P.blockF6 u₂‖) := by ring
    _ ≤ ((32 * latConst 3 + 96) * P.R / P.ν * P.sk) * D :=
        le_trans hmul (mul_le_mul_of_nonneg_right (by linarith) hD_nn)

/-- Block 7 cone bound (`Tail`, using `advBilin_summable_of_L2_l1Grad` for slot 1 and `l1Norm_cutHighProj_le` for slot 2!). -/
lemma block7_cone_le (P : PrepParams) {η : ℝ} (hη4 : η ^ 2 ≤ 4)
    {u₁ u₂ : Velocity} (hw : HasSobolev (17 / 12) (u₁ - u₂)) :
    coneNonlin P.N η (u₁ - u₂) (P.blockF7 u₁ - P.blockF7 u₂) ≤
      ((32 * latConst 2 + 1200) * P.R / P.ν * P.sk) * dissForm P.ν P.N (u₁ - u₂) := by
  have hRnn : 0 ≤ P.R := le_of_lt P.hR
  have hN_pos : (0 : ℝ) < (P.N : ℝ) := Nat.cast_pos.mpr (by have := P.hN_ge1; omega)
  set w := u₁ - u₂; set D := dissForm P.ν P.N w; set sD := Real.sqrt D
  have hD_nn : 0 ≤ D := dissForm_nonneg _ _ _
  have hw1 : HasSobolev 1 w := hasSobolev_mono (by norm_num : (1 : ℝ) ≤ 17 / 12) hw
  set v₁ := sobolevProj 3 P.R u₁; set v₂ := sobolevProj 3 P.R u₂
  set a₁ := cutHighProj P.K₀ v₁; set a₂ := cutHighProj P.K₀ v₂
  have hv1_l1 := summable_l1_of_hasSobolev (by norm_num : (1 : ℝ) < 3) (sobolevProj_mem 3 P.R u₁).1
  have hv1_grad := summable_l1Grad_of_hasSobolev3 (sobolevProj_mem 3 P.R u₁).1
  have ha2_mem := maskProj_mem_sobolevBall (P := fun k => ((P.K₀ : ℝ) ^ 2) < eigenvalue k)
    (fun k => by rw [eigenvalue_neg]) (sobolevProj_mem 3 P.R u₂)
  have ha2_l1 := summable_l1_of_hasSobolev (by norm_num : (1 : ℝ) < 3) ha2_mem.1
  have h7a_sum := advBilin_summable_of_L2_l1Grad (a₁ - a₂) hv1_grad.1
  have h7a_eq : invSqrtAdvBilin (a₁ - a₂) v₁ (invSqrtAdvBilin_summable_of_l1_right (a₁ - a₂) hv1_l1.1).1 =
      invSqrtScale (advBilin (a₁ - a₂) v₁ h7a_sum.1) := vel_ext_mode fun k => by
    change (if k = 0 then (0 : FourierVector) else ((Real.sqrt (eigenvalue k))⁻¹ : ℂ) • advBilinCoeff (a₁ - a₂) v₁ k) =
      if k = 0 then 0 else (((Real.sqrt (eigenvalue k))⁻¹ : ℝ) : ℂ) • advBilinCoeff (a₁ - a₂) v₁ k
    by_cases hk : k = 0
    · rw [if_pos hk, if_pos hk]
    · rw [if_neg hk, if_neg hk]; simp [Complex.ofReal_inv]
  have heq : P.blockF7 u₁ - P.blockF7 u₂ =
      invSqrtScale (advBilin (a₁ - a₂) v₁ h7a_sum.1) +
      invSqrtAdvBilin a₂ (v₁ - v₂) (invSqrtAdvBilin_summable_of_l1_left ha2_l1.1 (v₁ - v₂)).1 := by
    rw [← h7a_eq]; exact invSqrtAdvBilin_sub_split _ _ _ _
  rw [heq, coneNonlin_add P.N η hw1]
  have hdv : ‖v₁ - v₂‖ ≤ ‖w‖ := by
    have h := (sobolevProj_lipschitz 3 P.R).dist_le_mul u₁ u₂
    rwa [NNReal.coe_one, one_mul, dist_eq_norm, dist_eq_norm] at h
  have hda : ‖a₁ - a₂‖ ≤ ‖w‖ := by
    have h1 : ‖a₁ - a₂‖ ≤ ‖v₁ - v₂‖ := by
      dsimp only [a₁, a₂]; rw [← map_sub]; unfold cutHighProj; exact maskProj_norm_le _ _ _
    exact le_trans h1 hdv
  -- Term 7a: L² pairing with `advBilin (a₁ - a₂) v₁`!
  have h7a : coneNonlin P.N η w (invSqrtScale (advBilin (a₁ - a₂) v₁ h7a_sum.1)) ≤
      (32 * latConst 2 * P.R / P.ν * P.sk) * D := by
    have hB_norm : ‖advBilin (a₁ - a₂) v₁ h7a_sum.1‖ ≤ ‖a₁ - a₂‖ * l1GradNorm v₁ := by
      have hsq : ‖advBilin (a₁ - a₂) v₁ h7a_sum.1‖ ^ 2 ≤ (‖a₁ - a₂‖ * l1GradNorm v₁) ^ 2 := by
        rw [vel_norm_sq]; exact h7a_sum.2
      have hnn : 0 ≤ ‖a₁ - a₂‖ * l1GradNorm v₁ :=
        mul_nonneg (norm_nonneg _) (tsum_nonneg fun k => mul_nonneg (Real.sqrt_nonneg _) (norm_nonneg _))
      nlinarith [norm_nonneg (advBilin (a₁ - a₂) v₁ h7a_sum.1)]
    have hgrad : l1GradNorm v₁ ≤ latConst 2 * P.R :=
      le_trans hv1_grad.2 (mul_le_mul_of_nonneg_left
        (sobolevNorm_le_of_mem_sobolevBall hRnn (sobolevProj_mem 3 P.R u₁)) (latConst_nonneg 2))
    have hw_sq := norm_sq_le_dissForm P.hν P.hN_ge1 hw
    calc coneNonlin P.N η w (invSqrtScale (advBilin (a₁ - a₂) v₁ h7a_sum.1))
        ≤ 4 * ‖w‖ * ‖advBilin (a₁ - a₂) v₁ h7a_sum.1‖ := coneNonlin_invSqrtScale_le_L2 hη4 hw1 _
      _ ≤ 4 * ‖w‖ * (‖w‖ * (latConst 2 * P.R)) :=
          mul_le_mul_of_nonneg_left (le_trans hB_norm (mul_le_mul hda hgrad
            (tsum_nonneg fun k => mul_nonneg (Real.sqrt_nonneg _) (norm_nonneg _)) (norm_nonneg _))) (by positivity)
      _ = 4 * (latConst 2 * P.R) * ‖w‖ ^ 2 := by ring
      _ ≤ 4 * (latConst 2 * P.R) * ((8 / P.ν) * (P.N : ℝ) ^ (-(5 / 12 : ℝ)) * D) :=
          mul_le_mul_of_nonneg_left hw_sq (by have := latConst_nonneg 2; positivity)
      _ = (32 * latConst 2 * P.R / P.ν) * (P.N : ℝ) ^ (-(5 / 12 : ℝ)) * D := by ring
      _ ≤ (32 * latConst 2 * P.R / P.ν * P.sk) * D :=
          mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left P.hN_neg512_le_sk
            (by have := latConst_nonneg 2; have := P.hν; positivity)) hD_nn
  -- Term 7b: H^1 pairing with `l1Norm (cutHighProj K₀ v₂) ≤ (12 / K₀^2) * R`!
  have h7b : coneNonlin P.N η w
      (invSqrtAdvBilin a₂ (v₁ - v₂) (invSqrtAdvBilin_summable_of_l1_left ha2_l1.1 (v₁ - v₂)).1) ≤
      (1200 * P.R / P.ν * P.sk) * D := by
    have hH1 : sobolevNorm 1 w ≤ Real.sqrt (16 / P.ν) * (P.N : ℝ) ^ (7 / 24 : ℝ) * sD := by
      refine norm_le_sqrt_rpow_diss (sobolevNorm_nonneg _ _) (by have := P.hν; positivity) hD_nn P.hN_ge1 ?_
      rw [sobolevNorm_sq]
      have h := sobolevSq1_le_dissForm P.hν P.hN_ge10 hw
      rwa [show 2 * (7 / 24 : ℝ) = 7 / 12 by norm_num]
    have ha2_tail : l1Norm a₂ ≤ (12 / (P.K₀ : ℝ) ^ 2) * P.R :=
      le_trans (l1Norm_cutHighProj_le (sobolevProj_mem 3 P.R u₂).1 P.K₀ P.hK₀_ge1)
        (mul_le_mul_of_nonneg_left (sobolevNorm_le_of_mem_sobolevBall hRnn (sobolevProj_mem 3 P.R u₂)) (by positivity))
    have hsq168 : Real.sqrt (16 / P.ν) * Real.sqrt (8 / P.ν) ≤ 12 / P.ν := by
      rw [← Real.sqrt_mul (by have := P.hν; positivity)]
      have hle : (16 / P.ν) * (8 / P.ν) ≤ (12 / P.ν) ^ 2 := by
        have : 0 ≤ (1 / P.ν) ^ 2 := sq_nonneg _
        have hdiff : (12 / P.ν) ^ 2 - (16 / P.ν) * (8 / P.ν) = 16 * (1 / P.ν) ^ 2 := by ring
        linarith
      exact (Real.sqrt_le_sqrt hle).trans (by rw [Real.sqrt_sq (by have := P.hν; positivity)])
    have hN112 : (P.N : ℝ) ^ (7 / 24 : ℝ) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) = (P.N : ℝ) ^ (1 / 12 : ℝ) := by
      rw [← Real.rpow_add hN_pos]; norm_num
    have hinv_le : ‖invSqrtAdvBilin a₂ (v₁ - v₂) (invSqrtAdvBilin_summable_of_l1_left ha2_l1.1 (v₁ - v₂)).1‖ ≤
        (12 / (P.K₀ : ℝ) ^ 2) * P.R * (Real.sqrt (8 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * sD) :=
      le_trans (invSqrtAdvBilin_norm_le_l1_left ha2_l1.1 (v₁ - v₂) _)
        (mul_le_mul ha2_tail (le_trans hdv (P.norm_le_sD hw)) (norm_nonneg _) (by positivity))
    calc coneNonlin P.N η w _ ≤ 4 * sobolevNorm 1 w * ‖invSqrtAdvBilin a₂ (v₁ - v₂) _‖ :=
          coneNonlin_le_H1 hη4 hw1 _
      _ ≤ 4 * (Real.sqrt (16 / P.ν) * (P.N : ℝ) ^ (7 / 24 : ℝ) * sD) *
            ((12 / (P.K₀ : ℝ) ^ 2) * P.R * (Real.sqrt (8 / P.ν) * (P.N : ℝ) ^ (-(5 / 24 : ℝ)) * sD)) :=
          mul_le_mul (mul_le_mul_of_nonneg_left hH1 (by norm_num)) hinv_le (norm_nonneg _) (by positivity)
      _ = 48 * P.R * (Real.sqrt (16 / P.ν) * Real.sqrt (8 / P.ν)) *
            (((P.N : ℝ) ^ (7 / 24 : ℝ) * (P.N : ℝ) ^ (-(5 / 24 : ℝ))) / (P.K₀ : ℝ) ^ 2) * sD ^ 2 := by ring
      _ ≤ 48 * P.R * (12 / P.ν) * ((P.N : ℝ) ^ (1 / 12 : ℝ) / (P.K₀ : ℝ) ^ 2) * D := by
          rw [hN112, Real.sq_sqrt hD_nn]
          have h1 := mul_le_mul_of_nonneg_left hsq168 (by positivity : (0 : ℝ) ≤ 48 * P.R)
          exact mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_right h1 (by positivity)) hD_nn
      _ ≤ 48 * P.R * (12 / P.ν) * (2 * P.sk) * D :=
          mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left P.hN_K2_le_sk (by have := P.hν; positivity)) hD_nn
      _ ≤ (1200 * P.R / P.ν * P.sk) * D := by
          have h1 : 48 * P.R * (12 / P.ν) * (2 * P.sk) * D = 1152 * (P.R / P.ν * P.sk * D) := by ring
          have h2 : (1200 * P.R / P.ν * P.sk) * D = 1200 * (P.R / P.ν * P.sk * D) := by ring
          rw [h1, h2]
          have hnn : 0 ≤ P.R / P.ν * P.sk * D := by have := P.hν; have := P.sk_pos; positivity
          linarith
  have hsum_ab : (32 * latConst 2 * P.R / P.ν * P.sk) * D + (1200 * P.R / P.ν * P.sk) * D =
      ((32 * latConst 2 + 1200) * P.R / P.ν * P.sk) * D := by ring
  linarith

/-- Total decay coefficient `C_tot` across all 7 blocks. -/
def decayConst (ν R : ℝ) : ℝ :=
  ((152 * latConst 3 + 32 * latConst 2 + 1668) * R) / ν

lemma decayConst_pos {ν R : ℝ} (hν : 0 < ν) (hR : 0 < R) : 0 < decayConst ν R := by
  unfold decayConst
  have h1 : 0 < 152 * latConst 3 + 32 * latConst 2 + 1668 := by
    have := latConst_nonneg 3; have := latConst_nonneg 2; linarith
  exact div_pos (mul_pos h1 hR) hν

/-- Complete pointwise cone inequality for `sevenBlockF` whenever `decayConst P.ν P.R * P.sk ≤ 1/10`! -/
lemma sevenBlockF_pointwise_cone (P : PrepParams)
    (hk_big : decayConst P.ν P.R * P.sk ≤ 1 / 10)
    {η : ℝ} (hη_lo : 1 / 4 ≤ η ^ 2) (hη_hi : η ^ 2 ≤ 4)
    (u₁ u₂ : Velocity) (hw : HasSobolev (17 / 12) (u₁ - u₂)) :
    (∑' k : Mode, if (P.N : ℝ) < eigenvalue k then
        (specMu P.ν P.N - P.ν * eigenvalue k ^ (17 / 12 : ℝ)) * ‖(u₁ - u₂).val k‖ ^ 2 -
        (inner ℂ ((u₁ - u₂).val k)
          (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • (P.sevenBlockF u₁ - P.sevenBlockF u₂).val k)).re
      else 0) -
    η ^ 2 * (∑' k : Mode, if eigenvalue k ≤ (P.N : ℝ) then
        (specMu P.ν P.N - P.ν * eigenvalue k ^ (17 / 12 : ℝ)) * ‖(u₁ - u₂).val k‖ ^ 2 -
        (inner ℂ ((u₁ - u₂).val k)
          (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) • (P.sevenBlockF u₁ - P.sevenBlockF u₂).val k)).re
      else 0) ≤ 0 := by
  rw [pointwise_cone_eq P.hν P.N hw]
  have hw1 : HasSobolev 1 (u₁ - u₂) := hasSobolev_mono (by norm_num : (1 : ℝ) ≤ 17 / 12) hw
  have hsplit : P.sevenBlockF u₁ - P.sevenBlockF u₂ =
      (P.blockF1 u₁ - P.blockF1 u₂) + (P.blockF2 u₁ - P.blockF2 u₂) +
      (P.blockF3 u₁ - P.blockF3 u₂) + (P.blockF4 u₁ - P.blockF4 u₂) +
      (P.blockF5 u₁ - P.blockF5 u₂) + (P.blockF6 u₁ - P.blockF6 u₂) +
      (P.blockF7 u₁ - P.blockF7 u₂) := by unfold sevenBlockF; abel
  rw [hsplit,
    coneNonlin_add P.N η hw1, coneNonlin_add P.N η hw1, coneNonlin_add P.N η hw1,
    coneNonlin_add P.N η hw1, coneNonlin_add P.N η hw1, coneNonlin_add P.N η hw1]
  have hb1 := P.block1_cone_le hη_hi hw
  have hb2 := P.block2_cone_le η hw
  have hb3 := P.block3_cone_le hη_hi hw
  have hb4 := P.block4_cone_le η hw
  have hb5 := P.block5_cone_le η hw
  have hb6 := P.block6_cone_le hη_hi hw
  have hb7 := P.block7_cone_le hη_hi hw
  have hD_eta := dissForm_eta_ge P.hν hη_lo P.N hw
  have hD_nn : 0 ≤ dissForm P.ν P.N (u₁ - u₂) := dissForm_nonneg _ _ _
  have hsum_coeff :
      (1 / 60 + 192 * P.R / P.ν * P.sk) +
      (1 / 60 + 96 * P.R / P.ν * P.sk) +
      ((64 * latConst 3 + 48) * P.R / P.ν * P.sk) +
      ((48 * latConst 3 + 24) * P.R / P.ν * P.sk) +
      ((8 * latConst 3 + 12) * P.R / P.ν * P.sk) +
      ((32 * latConst 3 + 96) * P.R / P.ν * P.sk) +
      ((32 * latConst 2 + 1200) * P.R / P.ν * P.sk) =
      1 / 30 + decayConst P.ν P.R * P.sk := by
    unfold decayConst; ring
  have hle_D : coneNonlin P.N η (u₁ - u₂) (P.blockF1 u₁ - P.blockF1 u₂) +
      coneNonlin P.N η (u₁ - u₂) (P.blockF2 u₁ - P.blockF2 u₂) +
      coneNonlin P.N η (u₁ - u₂) (P.blockF3 u₁ - P.blockF3 u₂) +
      coneNonlin P.N η (u₁ - u₂) (P.blockF4 u₁ - P.blockF4 u₂) +
      coneNonlin P.N η (u₁ - u₂) (P.blockF5 u₁ - P.blockF5 u₂) +
      coneNonlin P.N η (u₁ - u₂) (P.blockF6 u₁ - P.blockF6 u₂) +
      coneNonlin P.N η (u₁ - u₂) (P.blockF7 u₁ - P.blockF7 u₂) ≤
      (1 / 30 + decayConst P.ν P.R * P.sk) * dissForm P.ν P.N (u₁ - u₂) := by
    rw [← hsum_coeff]; linarith
  have hquarter : (1 / 30 + decayConst P.ν P.R * P.sk) * dissForm P.ν P.N (u₁ - u₂) ≤
      (1 / 4 : ℝ) * dissForm P.ν P.N (u₁ - u₂) :=
    mul_le_mul_of_nonneg_right (by linarith) hD_nn
  linarith

end PrepParams

/-! ### Section 7: Existence of Prepared Semigroup & Inertial Manifold at `β = 17/12` -/

/-- Main Theorem of `SevenBlockPrep`: for ANY `ν > 0`, `f : Velocity`, and `R > 0`, there exist
globally Lipschitz bounded `F : Velocity → Velocity` agreeing with `advection` on `sobolevBall 3 R`
and a prepared solution semigroup `SPrepared` admitting a finite-dimensional inertial manifold! -/
theorem exists_prepared_inertial_manifold
    {ν : ℝ} (hν : 0 < ν) (f : Velocity) {R : ℝ} (hR : 0 < R) :
    ∃ (F : Velocity → Velocity) (L : ℝ≥0) (SPrepared : Flow),
      LipschitzWith L F ∧
      Bornology.IsBounded (Set.range F) ∧
      (∀ u ∈ sobolevBall 3 R, preparedAdvection F u = advection u) ∧
      IsSolutionSemigroup ν (17 / 12) f (preparedAdvection F) SPrepared ∧
      HasInertialManifold SPrepared := by
  let Ctot := PrepParams.decayConst ν R
  have hCtot_pos : 0 < Ctot := PrepParams.decayConst_pos hν hR
  let k : ℕ := max 10 (Nat.ceil ((10 * Ctot) ^ 2) + 1)
  have hk10 : 10 ≤ k := le_max_left _ _
  have hk_ge : (10 * Ctot) ^ 2 ≤ (k : ℝ) := by
    have h1 : Nat.ceil ((10 * Ctot) ^ 2) ≤ k := le_trans (Nat.le_succ _) (le_max_right _ _)
    exact le_trans (Nat.le_ceil _) (by exact_mod_cast h1)
  obtain ⟨N, hN_lo, hN_hi, hChordUp, hChordDown⟩ := exists_chord_avoiding_cut k hk10
  let P : PrepParams :=
    { ν := ν, hν := hν, R := R, hR := hR, k := k, hk := hk10, N := N,
      hN_lo := hN_lo, hN_hi := hN_hi, hChordUp := hChordUp, hChordDown := hChordDown }
  have hk_big : PrepParams.decayConst P.ν P.R * P.sk ≤ 1 / 10 := by
    have hsqrt_ge : 10 * Ctot ≤ Real.sqrt (P.k : ℝ) := by
      calc 10 * Ctot = Real.sqrt ((10 * Ctot) ^ 2) := (Real.sqrt_sq (by positivity)).symm
        _ ≤ Real.sqrt (P.k : ℝ) := Real.sqrt_le_sqrt hk_ge
    have hsqrt_pos : 0 < Real.sqrt (P.k : ℝ) :=
      Real.sqrt_pos.mpr (Nat.cast_pos.mpr (lt_of_lt_of_le (by norm_num) P.hk))
    unfold PrepParams.sk
    change Ctot * (Real.sqrt (P.k : ℝ))⁻¹ ≤ 1 / 10
    rw [← div_eq_mul_inv, div_le_iff₀ hsqrt_pos]
    linarith
  obtain ⟨L_F, hLipF⟩ := P.sevenBlockF_lipschitz
  have hBddF := P.sevenBlockF_bounded
  have hAgree : ∀ u ∈ sobolevBall 3 R, preparedAdvection P.sevenBlockF u = advection u :=
    fun u hu => P.sevenBlockF_eq_on_sobolevBall hu
  have hβ : (1 : ℝ) < 17 / 12 := by norm_num
  obtain ⟨SPrepared, hSPrepared, hSLip⟩ :=
    exists_prepared_semigroup hν hβ f P.sevenBlockF hLipF
  obtain ⟨R_Q, hRQ_pos, hRQ_inv⟩ :=
    prepared_highMode_ball_invariant hν hβ P.N hLipF hBddF hSPrepared
  have hμ_pos : 0 < specMu ν P.N := specMu_pos hν P.N
  have hCone : ∀ η ∈ ({(1 / 2 : ℝ), 1, 2} : Set ℝ),
      ∀ (u₁ u₂ : Velocity) (s t : ℝ≥0), s ≤ t →
        Real.exp (2 * specMu ν P.N * (t : ℝ)) *
          (‖(highProj P.N (SPrepared t u₁ - SPrepared t u₂)).val‖ ^ 2 -
            η ^ 2 * ‖(lowProj P.N (SPrepared t u₁ - SPrepared t u₂)).val‖ ^ 2) ≤
        Real.exp (2 * specMu ν P.N * (s : ℝ)) *
          (‖(highProj P.N (SPrepared s u₁ - SPrepared s u₂)).val‖ ^ 2 -
            η ^ 2 * ‖(lowProj P.N (SPrepared s u₁ - SPrepared s u₂)).val‖ ^ 2) := by
    intro η hη
    have hη_bounds : 1 / 4 ≤ η ^ 2 ∧ η ^ 2 ≤ 4 := by
      rcases hη with rfl | rfl | rfl <;> norm_num
    exact prepared_cone_of_pointwise hν hβ hμ_pos hLipF hSPrepared
      (fun u₁ u₂ hw => P.sevenBlockF_pointwise_cone hk_big hη_bounds.1 hη_bounds.2 u₁ u₂ hw)
  have hIM : HasInertialManifold SPrepared :=
    hasInertialManifold_of_cone_condition hν hβ hμ_pos hRQ_pos (by have := P.hN_ge1; omega)
      hSPrepared hLipF hBddF hSLip hRQ_inv hCone
  exact ⟨P.sevenBlockF, L_F, SPrepared, hLipF, hBddF, hAgree, hSPrepared, hIM⟩


end PC002430
end Mod_SevenBlockPrep

/-! ===========================================================================
    Module: TrueNS
    =========================================================================== -/
section Mod_TrueNS
open scoped NNReal BigOperators
open MeasureTheory Filter Topology

namespace PC002430


/-! ### Section 1: Sobolev Triangle Inequality, `young_sobolev34`, and Bilinear Estimates -/

lemma sobolevNorm_mono {s₁ s₂ : ℝ} (hs : s₁ ≤ s₂) {u : Velocity} (hu : HasSobolev s₂ u) :
    sobolevNorm s₁ u ≤ sobolevNorm s₂ u :=
  Real.sqrt_le_sqrt (sobolevSq_mono hs hu)

lemma sobolevNorm_neg (s : ℝ) (u : Velocity) : sobolevNorm s (-u) = sobolevNorm s u := by
  unfold sobolevNorm sobolevSq
  congr 1; congr 1; ext k
  change eigenvalue k ^ s * ‖-u.val k‖ ^ 2 = eigenvalue k ^ s * ‖u.val k‖ ^ 2
  rw [norm_neg]

lemma sobolevNorm_add_le {s : ℝ} {u v : Velocity} (hu : HasSobolev s u) (hv : HasSobolev s v) :
    sobolevNorm s (u + v) ≤ sobolevNorm s u + sobolevNorm s v := by
  have huv := hasSobolev_add hu hv
  have hsq : sobolevSq s (u + v) ≤ (sobolevNorm s u + sobolevNorm s v) ^ 2 := by
    let a : Mode → ℝ := fun k => eigenvalue k ^ (s / 2) * ‖u.val k‖
    let b : Mode → ℝ := fun k => eigenvalue k ^ (s / 2) * ‖v.val k‖
    have hsa_eq : (fun k => a k ^ 2) = fun k => eigenvalue k ^ s * ‖u.val k‖ ^ 2 := by
      ext k; dsimp only [a]
      rw [mul_pow, ← Real.rpow_natCast (eigenvalue k ^ (s / 2)), ← Real.rpow_mul (eigenvalue_nonneg k)]
      congr 2; push_cast; ring
    have hsb_eq : (fun k => b k ^ 2) = fun k => eigenvalue k ^ s * ‖v.val k‖ ^ 2 := by
      ext k; dsimp only [b]
      rw [mul_pow, ← Real.rpow_natCast (eigenvalue k ^ (s / 2)), ← Real.rpow_mul (eigenvalue_nonneg k)]
      congr 2; push_cast; ring
    have hsa : Summable (fun k => a k ^ 2) := by rw [hsa_eq]; exact hu
    have hsb : Summable (fun k => b k ^ 2) := by rw [hsb_eq]; exact hv
    have hcs := tsum_mul_le_sqrt_tsum_sq
      (fun k => mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg k) _) (norm_nonneg _))
      (fun k => mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg k) _) (norm_nonneg _)) hsa hsb
    have hpt : ∀ k, eigenvalue k ^ s * ‖(u + v).val k‖ ^ 2 ≤ a k ^ 2 + 2 * (a k * b k) + b k ^ 2 := by
      intro k
      have htri : ‖(u + v).val k‖ ≤ ‖u.val k‖ + ‖v.val k‖ := norm_add_le (u.val k) (v.val k)
      have hsq_k : ‖(u + v).val k‖ ^ 2 ≤ ‖u.val k‖ ^ 2 + 2 * (‖u.val k‖ * ‖v.val k‖) + ‖v.val k‖ ^ 2 := by
        have := pow_le_pow_left₀ (norm_nonneg _) htri 2; linarith
      have ha2 : a k ^ 2 = eigenvalue k ^ s * ‖u.val k‖ ^ 2 := congrFun hsa_eq k
      have hb2 : b k ^ 2 = eigenvalue k ^ s * ‖v.val k‖ ^ 2 := congrFun hsb_eq k
      have hab : a k * b k = eigenvalue k ^ s * (‖u.val k‖ * ‖v.val k‖) := by
        by_cases hk : k = 0
        · subst hk; simp [a, b, u.prop.1]
        · dsimp only [a, b]
          calc eigenvalue k ^ (s / 2) * ‖u.val k‖ * (eigenvalue k ^ (s / 2) * ‖v.val k‖)
              = (eigenvalue k ^ (s / 2) * eigenvalue k ^ (s / 2)) * (‖u.val k‖ * ‖v.val k‖) := by ring
            _ = eigenvalue k ^ s * (‖u.val k‖ * ‖v.val k‖) := by rw [← Real.rpow_add (eigenvalue_pos hk)]; congr 2; ring
      rw [ha2, hb2, hab]
      have hmul := mul_le_mul_of_nonneg_left hsq_k (Real.rpow_nonneg (eigenvalue_nonneg k) s)
      linarith
    have hsum_rhs : Summable (fun k => a k ^ 2 + 2 * (a k * b k) + b k ^ 2) :=
      (hsa.add (hcs.1.mul_left 2)).add hsb
    have hle := Summable.tsum_le_tsum hpt huv.1 hsum_rhs
    rw [(hsa.add (hcs.1.mul_left 2)).tsum_add hsb, hsa.tsum_add (hcs.1.mul_left 2), tsum_mul_left] at hle
    have h1 : ∑' k, a k ^ 2 = sobolevSq s u := by rw [hsa_eq]; rfl
    have h2 : ∑' k, b k ^ 2 = sobolevSq s v := by rw [hsb_eq]; rfl
    have hcs2 : ∑' k, a k * b k ≤ sobolevNorm s u * sobolevNorm s v := by
      have h := hcs.2; rw [h1, h2] at h; exact h
    rw [h1, h2] at hle
    have hexp : (sobolevNorm s u + sobolevNorm s v) ^ 2 =
        sobolevSq s u + 2 * (sobolevNorm s u * sobolevNorm s v) + sobolevSq s v := by
      rw [add_sq, sobolevNorm_sq, sobolevNorm_sq]; ring
    rw [hexp]
    dsimp only [sobolevSq] at hle ⊢
    dsimp only [a, b] at hcs2
    linarith
  have hsq2 : sobolevNorm s (u + v) ^ 2 ≤ (sobolevNorm s u + sobolevNorm s v) ^ 2 := by
    rw [sobolevNorm_sq]; exact hsq
  nlinarith [sobolevNorm_nonneg s (u + v), sobolevNorm_nonneg s u, sobolevNorm_nonneg s v]

lemma sobolevNorm_sub_le {s : ℝ} {u v : Velocity} (hu : HasSobolev s u) (hv : HasSobolev s v) :
    sobolevNorm s (u - v) ≤ sobolevNorm s u + sobolevNorm s v := by
  rw [sub_eq_add_neg]
  exact (sobolevNorm_add_le hu (hasSobolev_neg hv).1).trans (by rw [sobolevNorm_neg])

/-- Constant `K_bil = latConst (3/2) = √(∑_{m ≠ 0} |m|^{-3})`. -/
def sobolev34Const : ℝ := latConst (3 / 2)

lemma sobolev34Const_nonneg : 0 ≤ sobolev34Const := latConst_nonneg (3 / 2)

/-- Universal 2D Sobolev convolution lemma (`H^{3/4} × H^{3/4} → L²`):
`∑_k (∑_l a_l b_{k-l})^2 ≤ (sobolev34Const)^2 * (∑ |l|^{3/2} a_l^2) * (∑ |m|^{3/2} b_m^2)`. -/
lemma young_sobolev34 {a b : Mode → ℝ}
    (ha0 : a 0 = 0) (hb0 : b 0 = 0)
    (ha_nn : ∀ l, 0 ≤ a l) (hb_nn : ∀ m, 0 ≤ b m)
    (hsa : Summable (fun l => eigenvalue l ^ (3 / 4 : ℝ) * a l ^ 2))
    (hsb : Summable (fun m => eigenvalue m ^ (3 / 4 : ℝ) * b m ^ 2)) :
    (∀ k : Mode, Summable (fun l : Mode => a l * b (k - l))) ∧
    Summable (fun k : Mode => (∑' l : Mode, a l * b (k - l)) ^ 2) ∧
    (∑' k : Mode, (∑' l : Mode, a l * b (k - l)) ^ 2) ≤
      sobolev34Const ^ 2 * (∑' l : Mode, eigenvalue l ^ (3 / 4 : ℝ) * a l ^ 2) *
        (∑' m : Mode, eigenvalue m ^ (3 / 4 : ℝ) * b m ^ 2) := by
  have hCsum : Summable (fun m : Mode => if m = 0 then (0 : ℝ) else eigenvalue m ^ (-(3 / 2 : ℝ))) :=
    summable_eigenvalue_rpow_neg (by norm_num : (1 : ℝ) < 3 / 2)
  set C32 : ℝ := ∑' m : Mode, if m = 0 then (0 : ℝ) else eigenvalue m ^ (-(3 / 2 : ℝ))
  have hC32_nn : 0 ≤ C32 := tsum_nonneg fun m => by
    split_ifs
    · exact le_rfl
    · exact Real.rpow_nonneg (eigenvalue_nonneg m) _
  have hC32_eq : sobolev34Const ^ 2 = C32 := Real.sq_sqrt hC32_nn
  -- Pointwise bound for every fixed k : Mode
  have hpt : ∀ k : Mode,
      Summable (fun l : Mode => a l * b (k - l)) ∧
      (∑' l : Mode, a l * b (k - l)) ^ 2 ≤
        C32 * ∑' l : Mode, (eigenvalue l ^ (3 / 4 : ℝ) * a l ^ 2) *
          (eigenvalue (k - l) ^ (3 / 4 : ℝ) * b (k - l) ^ 2) := by
    intro k
    let f : Mode → ℝ := fun l =>
      if l = 0 ∨ k - l = 0 then 0 else eigenvalue l ^ (-(3 / 8 : ℝ)) * eigenvalue (k - l) ^ (-(3 / 8 : ℝ))
    let g : Mode → ℝ := fun l =>
      (eigenvalue l ^ (3 / 8 : ℝ) * a l) * (eigenvalue (k - l) ^ (3 / 8 : ℝ) * b (k - l))
    have hshift : Summable (fun l : Mode => if k - l = 0 then (0 : ℝ) else eigenvalue (k - l) ^ (-(3 / 2 : ℝ))) := by
      have heq : (fun l : Mode => if k - l = 0 then (0 : ℝ) else eigenvalue (k - l) ^ (-(3 / 2 : ℝ))) =
          (fun m : Mode => if m = 0 then (0 : ℝ) else eigenvalue m ^ (-(3 / 2 : ℝ))) ∘ (Equiv.subLeft k) := rfl
      rw [heq]
      exact (Equiv.subLeft k).summable_iff.mpr hCsum
    have hshift_tsum : (∑' l : Mode, if k - l = 0 then (0 : ℝ) else eigenvalue (k - l) ^ (-(3 / 2 : ℝ))) = C32 :=
      Equiv.tsum_eq (Equiv.subLeft k) (fun m : Mode => if m = 0 then (0 : ℝ) else eigenvalue m ^ (-(3 / 2 : ℝ)))
    have hf2_le : ∀ l : Mode, f l ^ 2 ≤
        ((if l = 0 then (0 : ℝ) else eigenvalue l ^ (-(3 / 2 : ℝ))) +
         (if k - l = 0 then (0 : ℝ) else eigenvalue (k - l) ^ (-(3 / 2 : ℝ)))) / 2 := by
      intro l
      dsimp only [f]
      by_cases h0 : l = 0 ∨ k - l = 0
      · rw [if_pos h0, zero_pow two_ne_zero]
        have h1 : 0 ≤ if l = 0 then (0 : ℝ) else eigenvalue l ^ (-(3 / 2 : ℝ)) := by
          split_ifs
          · exact le_rfl
          · exact Real.rpow_nonneg (eigenvalue_nonneg l) _
        have h2 : 0 ≤ if k - l = 0 then (0 : ℝ) else eigenvalue (k - l) ^ (-(3 / 2 : ℝ)) := by
          split_ifs
          · exact le_rfl
          · exact Real.rpow_nonneg (eigenvalue_nonneg _) _
        linarith
      · rw [if_neg h0]
        push Not at h0
        rw [if_neg h0.1, if_neg h0.2, mul_pow,
          ← Real.rpow_natCast (eigenvalue l ^ _), ← Real.rpow_mul (eigenvalue_nonneg l),
          ← Real.rpow_natCast (eigenvalue (k - l) ^ _), ← Real.rpow_mul (eigenvalue_nonneg (k - l))]
        have he1 : -(3 / 8 : ℝ) * ((2 : ℕ) : ℝ) = -(3 / 4 : ℝ) := by push_cast; ring
        rw [he1]
        have hsq1 : (eigenvalue l ^ (-(3 / 4 : ℝ))) ^ 2 = eigenvalue l ^ (-(3 / 2 : ℝ)) := by
          rw [← Real.rpow_natCast, ← Real.rpow_mul (eigenvalue_nonneg l)]; norm_num
        have hsq2 : (eigenvalue (k - l) ^ (-(3 / 4 : ℝ))) ^ 2 = eigenvalue (k - l) ^ (-(3 / 2 : ℝ)) := by
          rw [← Real.rpow_natCast, ← Real.rpow_mul (eigenvalue_nonneg _)]; norm_num
        nlinarith [sq_nonneg (eigenvalue l ^ (-(3 / 4 : ℝ)) - eigenvalue (k - l) ^ (-(3 / 4 : ℝ)))]
    have hsf : Summable (fun l => f l ^ 2) :=
      Summable.of_nonneg_of_le (fun _ => sq_nonneg _) hf2_le ((hCsum.add hshift).div_const 2)
    have hsf_le : ∑' l, f l ^ 2 ≤ C32 := by
      calc ∑' l, f l ^ 2
          ≤ ∑' l, ((if l = 0 then (0 : ℝ) else eigenvalue l ^ (-(3 / 2 : ℝ))) +
              (if k - l = 0 then (0 : ℝ) else eigenvalue (k - l) ^ (-(3 / 2 : ℝ)))) / 2 :=
            Summable.tsum_le_tsum hf2_le hsf ((hCsum.add hshift).div_const 2)
        _ = (C32 + C32) / 2 := by rw [tsum_div_const, hCsum.tsum_add hshift, hshift_tsum]
        _ = C32 := by ring
    have hg2_eq : (fun l => g l ^ 2) = fun l =>
        (eigenvalue l ^ (3 / 4 : ℝ) * a l ^ 2) * (eigenvalue (k - l) ^ (3 / 4 : ℝ) * b (k - l) ^ 2) := by
      ext l; dsimp only [g]
      rw [mul_pow, mul_pow, mul_pow,
        ← Real.rpow_natCast (eigenvalue l ^ _), ← Real.rpow_mul (eigenvalue_nonneg l),
        ← Real.rpow_natCast (eigenvalue (k - l) ^ _), ← Real.rpow_mul (eigenvalue_nonneg _)]
      have he : (3 / 8 : ℝ) * ((2 : ℕ) : ℝ) = 3 / 4 := by push_cast; ring
      rw [he]
    have hgb_bdd : ∀ l, eigenvalue (k - l) ^ (3 / 4 : ℝ) * b (k - l) ^ 2 ≤
        ∑' m, eigenvalue m ^ (3 / 4 : ℝ) * b m ^ 2 := fun l =>
      hsb.le_tsum (k - l) (fun m _ => mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg m) _) (sq_nonneg _))
    have hsg : Summable (fun l => g l ^ 2) := by
      rw [hg2_eq]
      refine Summable.of_nonneg_of_le
        (fun l => mul_nonneg (mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg l) _) (sq_nonneg _))
          (mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg _) _) (sq_nonneg _)))
        (fun l => mul_le_mul_of_nonneg_left (hgb_bdd l)
          (mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg l) _) (sq_nonneg _)))
        (hsa.mul_right _)
    have hfg_eq : (fun l => f l * g l) = fun l => a l * b (k - l) := by
      ext l; dsimp only [f, g]
      by_cases h0 : l = 0 ∨ k - l = 0
      · rw [if_pos h0, zero_mul]
        rcases h0 with hl | hkl
        · rw [hl, ha0, zero_mul]
        · rw [hkl, hb0, mul_zero]
      · rw [if_neg h0]
        push Not at h0
        have h1 : eigenvalue l ^ (-(3 / 8 : ℝ)) * eigenvalue l ^ (3 / 8 : ℝ) = 1 := by
          rw [← Real.rpow_add (eigenvalue_pos h0.1)]; norm_num
        have h2 : eigenvalue (k - l) ^ (-(3 / 8 : ℝ)) * eigenvalue (k - l) ^ (3 / 8 : ℝ) = 1 := by
          rw [← Real.rpow_add (eigenvalue_pos h0.2)]; norm_num
        calc eigenvalue l ^ (-(3 / 8 : ℝ)) * eigenvalue (k - l) ^ (-(3 / 8 : ℝ)) *
              (eigenvalue l ^ (3 / 8 : ℝ) * a l * (eigenvalue (k - l) ^ (3 / 8 : ℝ) * b (k - l)))
            = (eigenvalue l ^ (-(3 / 8 : ℝ)) * eigenvalue l ^ (3 / 8 : ℝ)) *
              (eigenvalue (k - l) ^ (-(3 / 8 : ℝ)) * eigenvalue (k - l) ^ (3 / 8 : ℝ)) * (a l * b (k - l)) := by ring
          _ = a l * b (k - l) := by rw [h1, h2, one_mul, one_mul]
    have hcs := tsum_mul_le_sqrt_tsum_sq
      (fun l => by
        dsimp only [f]; split_ifs
        · exact le_rfl
        · exact mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg l) _) (Real.rpow_nonneg (eigenvalue_nonneg _) _))
      (fun l => mul_nonneg (mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg l) _) (ha_nn l))
        (mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg _) _) (hb_nn (k - l))))
      hsf hsg
    rw [hfg_eq] at hcs
    refine ⟨hcs.1, ?_⟩
    have hnn_sum : 0 ≤ ∑' l, a l * b (k - l) := tsum_nonneg fun l => mul_nonneg (ha_nn l) (hb_nn (k - l))
    calc (∑' l, a l * b (k - l)) ^ 2
        ≤ (Real.sqrt (∑' l, f l ^ 2) * Real.sqrt (∑' l, g l ^ 2)) ^ 2 :=
          pow_le_pow_left₀ hnn_sum hcs.2 2
      _ = (∑' l, f l ^ 2) * (∑' l, g l ^ 2) := by
          rw [mul_pow, Real.sq_sqrt (tsum_nonneg fun _ => sq_nonneg _),
            Real.sq_sqrt (tsum_nonneg fun _ => sq_nonneg _)]
      _ ≤ C32 * (∑' l, g l ^ 2) := mul_le_mul_of_nonneg_right hsf_le (tsum_nonneg fun _ => sq_nonneg _)
      _ = C32 * ∑' l, (eigenvalue l ^ (3 / 4 : ℝ) * a l ^ 2) *
            (eigenvalue (k - l) ^ (3 / 4 : ℝ) * b (k - l) ^ 2) := by rw [hg2_eq]
  -- Sum over any finite Finset F : Finset Mode
  have hfin : ∀ F : Finset Mode,
      ∑ k ∈ F, (∑' l : Mode, a l * b (k - l)) ^ 2 ≤
        C32 * (∑' l : Mode, eigenvalue l ^ (3 / 4 : ℝ) * a l ^ 2) *
          (∑' m : Mode, eigenvalue m ^ (3 / 4 : ℝ) * b m ^ 2) := by
    intro F
    have hsum_k : ∀ k ∈ F, Summable (fun l : Mode =>
        (eigenvalue l ^ (3 / 4 : ℝ) * a l ^ 2) * (eigenvalue (k - l) ^ (3 / 4 : ℝ) * b (k - l) ^ 2)) := by
      intro k _
      refine Summable.of_nonneg_of_le
        (fun l => mul_nonneg (mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg l) _) (sq_nonneg _))
          (mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg _) _) (sq_nonneg _)))
        (fun l => mul_le_mul_of_nonneg_left
          (hsb.le_tsum (k - l) (fun m _ => mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg m) _) (sq_nonneg _)))
          (mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg l) _) (sq_nonneg _)))
        (hsa.mul_right _)
    have hswap : ∑ k ∈ F, ∑' l : Mode, (eigenvalue l ^ (3 / 4 : ℝ) * a l ^ 2) *
          (eigenvalue (k - l) ^ (3 / 4 : ℝ) * b (k - l) ^ 2) =
        ∑' l : Mode, (eigenvalue l ^ (3 / 4 : ℝ) * a l ^ 2) *
          (∑ k ∈ F, eigenvalue (k - l) ^ (3 / 4 : ℝ) * b (k - l) ^ 2) := by
      rw [← Summable.tsum_finsetSum hsum_k]
      congr 1; ext l; rw [Finset.mul_sum]
    have hinner : ∀ l : Mode, ∑ k ∈ F, eigenvalue (k - l) ^ (3 / 4 : ℝ) * b (k - l) ^ 2 ≤
        ∑' m : Mode, eigenvalue m ^ (3 / 4 : ℝ) * b m ^ 2 := by
      intro l
      have hinj : Function.Injective (fun k : Mode => k - l) := sub_left_injective
      rw [← Finset.sum_image (f := fun m : Mode => eigenvalue m ^ (3 / 4 : ℝ) * b m ^ 2)
        (g := fun k : Mode => k - l) (fun _ _ _ _ h => hinj h)]
      exact hsb.sum_le_tsum _ (fun m _ => mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg m) _) (sq_nonneg _))
    have hsum_inner : Summable (fun l : Mode => (eigenvalue l ^ (3 / 4 : ℝ) * a l ^ 2) *
        (∑ k ∈ F, eigenvalue (k - l) ^ (3 / 4 : ℝ) * b (k - l) ^ 2)) :=
      Summable.of_nonneg_of_le
        (fun l => mul_nonneg (mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg l) _) (sq_nonneg _))
          (Finset.sum_nonneg fun k _ => mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg _) _) (sq_nonneg _)))
        (fun l => mul_le_mul_of_nonneg_left (hinner l)
          (mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg l) _) (sq_nonneg _)))
        (hsa.mul_right _)
    calc ∑ k ∈ F, (∑' l, a l * b (k - l)) ^ 2
        ≤ ∑ k ∈ F, C32 * ∑' l, (eigenvalue l ^ (3 / 4 : ℝ) * a l ^ 2) *
            (eigenvalue (k - l) ^ (3 / 4 : ℝ) * b (k - l) ^ 2) :=
          Finset.sum_le_sum fun k _ => (hpt k).2
      _ = C32 * ∑ k ∈ F, ∑' l, (eigenvalue l ^ (3 / 4 : ℝ) * a l ^ 2) *
            (eigenvalue (k - l) ^ (3 / 4 : ℝ) * b (k - l) ^ 2) := (Finset.mul_sum _ _ _).symm
      _ = C32 * ∑' l, (eigenvalue l ^ (3 / 4 : ℝ) * a l ^ 2) *
            (∑ k ∈ F, eigenvalue (k - l) ^ (3 / 4 : ℝ) * b (k - l) ^ 2) := by rw [hswap]
      _ ≤ C32 * ∑' l, (eigenvalue l ^ (3 / 4 : ℝ) * a l ^ 2) *
            (∑' m, eigenvalue m ^ (3 / 4 : ℝ) * b m ^ 2) :=
          mul_le_mul_of_nonneg_left (Summable.tsum_le_tsum (fun l => mul_le_mul_of_nonneg_left (hinner l)
            (mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg l) _) (sq_nonneg _)))
            hsum_inner (hsa.mul_right _)) hC32_nn
      _ = C32 * (∑' l, eigenvalue l ^ (3 / 4 : ℝ) * a l ^ 2) *
            (∑' m, eigenvalue m ^ (3 / 4 : ℝ) * b m ^ 2) := by rw [tsum_mul_right, mul_assoc]
  have hsum_all : Summable (fun k : Mode => (∑' l : Mode, a l * b (k - l)) ^ 2) :=
    summable_of_sum_le (fun _ => sq_nonneg _) hfin
  refine ⟨fun k => (hpt k).1, hsum_all, ?_⟩
  rw [hC32_eq]
  exact hsum_all.tsum_le_of_sum_le hfin

/-- `A^{-1/2} b(u, v) ∈ L²` from `u, v ∈ H^{3/4}` with `‖A^{-1/2} b(u, v)‖ ≤ sobolev34Const * ‖u‖_{H^{3/4}} * ‖v‖_{H^{3/4}}`. -/
lemma invSqrtAdvBilin_summable_of_H34 {u v : Velocity}
    (hu : HasSobolev (3 / 4) u) (hv : HasSobolev (3 / 4) v) :
    Summable (fun k : Mode =>
      ‖if k = 0 then (0 : FourierVector) else ((Real.sqrt (eigenvalue k))⁻¹ : ℂ) • advBilinCoeff u v k‖ ^ 2) ∧
    (∑' k : Mode,
      ‖if k = 0 then (0 : FourierVector) else ((Real.sqrt (eigenvalue k))⁻¹ : ℂ) • advBilinCoeff u v k‖ ^ 2) ≤
      (sobolev34Const * sobolevNorm (3 / 4) u * sobolevNorm (3 / 4) v) ^ 2 := by
  have hy := young_sobolev34 (a := fun l => ‖u.val l‖) (b := fun m => ‖v.val m‖)
    (by simp [u.prop.1]) (by simp [v.prop.1])
    (fun _ => norm_nonneg _) (fun _ => norm_nonneg _) hu hv
  have hpt : ∀ k : Mode,
      ‖if k = 0 then (0 : FourierVector) else ((Real.sqrt (eigenvalue k))⁻¹ : ℂ) • advBilinCoeff u v k‖ ^ 2 ≤
        (∑' l : Mode, ‖u.val l‖ * ‖v.val (k - l)‖) ^ 2 := by
    intro k
    by_cases hk : k = 0
    · rw [if_pos hk, norm_zero, zero_pow two_ne_zero]; exact sq_nonneg _
    · rw [if_neg hk, norm_smul, norm_inv, Complex.norm_real, Real.norm_eq_abs,
        abs_of_nonneg (Real.sqrt_nonneg _)]
      have hconv : ‖advBilinCoeff u v k‖ ≤ Real.sqrt (eigenvalue k) * ∑' l, ‖u.val l‖ * ‖v.val (k - l)‖ := by
        unfold advBilinCoeff; rw [if_neg hk]
        exact le_trans (lerayProj_norm_le k _) (rawBilinCoeff_norm_le_conv u v k)
      have hpos : 0 < Real.sqrt (eigenvalue k) := Real.sqrt_pos.mpr (eigenvalue_pos hk)
      have hle : (Real.sqrt (eigenvalue k))⁻¹ * ‖advBilinCoeff u v k‖ ≤ ∑' l, ‖u.val l‖ * ‖v.val (k - l)‖ := by
        calc _ ≤ (Real.sqrt (eigenvalue k))⁻¹ * (Real.sqrt (eigenvalue k) * ∑' l, ‖u.val l‖ * ‖v.val (k - l)‖) :=
              mul_le_mul_of_nonneg_left hconv (inv_nonneg.mpr (le_of_lt hpos))
          _ = ∑' l, ‖u.val l‖ * ‖v.val (k - l)‖ := by rw [← mul_assoc, inv_mul_cancel₀ (ne_of_gt hpos), one_mul]
      exact pow_le_pow_left₀ (by positivity) hle 2
  have hsum : Summable (fun k : Mode =>
      ‖if k = 0 then (0 : FourierVector) else ((Real.sqrt (eigenvalue k))⁻¹ : ℂ) • advBilinCoeff u v k‖ ^ 2) :=
    Summable.of_nonneg_of_le (fun _ => sq_nonneg _) hpt hy.2.1
  refine ⟨hsum, ?_⟩
  have hrhs : (sobolev34Const * sobolevNorm (3 / 4) u * sobolevNorm (3 / 4) v) ^ 2 =
      sobolev34Const ^ 2 * sobolevSq (3 / 4) u * sobolevSq (3 / 4) v := by
    rw [mul_pow, mul_pow, sobolevNorm_sq, sobolevNorm_sq]
  rw [hrhs]
  exact le_trans (Summable.tsum_le_tsum hpt hsum hy.2.1) hy.2.2

lemma invSqrtAdvBilin_norm_le_H34 {u v : Velocity}
    (hu : HasSobolev (3 / 4) u) (hv : HasSobolev (3 / 4) v) (hsum) :
    ‖invSqrtAdvBilin u v hsum‖ ≤ sobolev34Const * sobolevNorm (3 / 4) u * sobolevNorm (3 / 4) v := by
  have hsq : ‖invSqrtAdvBilin u v hsum‖ ^ 2 ≤ (sobolev34Const * sobolevNorm (3 / 4) u * sobolevNorm (3 / 4) v) ^ 2 := by
    rw [vel_norm_sq]; exact (invSqrtAdvBilin_summable_of_H34 hu hv).2
  have hnn : 0 ≤ sobolev34Const * sobolevNorm (3 / 4) u * sobolevNorm (3 / 4) v :=
    mul_nonneg (mul_nonneg sobolev34Const_nonneg (sobolevNorm_nonneg _ _)) (sobolevNorm_nonneg _ _)
  nlinarith [norm_nonneg (invSqrtAdvBilin u v hsum)]

/-- For Step 2 of `H^3` absorbing-ball smoothing: `u, v ∈ H^{7/4} ⟹ b(u, v) ∈ H^{3/4}`
with `sobolevNorm (3/4) (advBilin u v _) ≤ 8 * latConst (7/4) * ‖u‖_{H^{7/4}} * ‖v‖_{H^{7/4}}`! -/
lemma advBilin_sobolev34_of_H74 {u v : Velocity}
    (hu : HasSobolev (7 / 4) u) (hv : HasSobolev (7 / 4) v) :
    let hsum := (advBilin_summable_of_l1_H1
      (summable_l1_of_hasSobolev (by norm_num : (1 : ℝ) < 7 / 4) hu).1
      (hasSobolev_mono (by norm_num : (1 : ℝ) ≤ 7 / 4) hv)).1
    HasSobolev (3 / 4) (advBilin u v hsum) ∧
    sobolevNorm (3 / 4) (advBilin u v hsum) ≤
      8 * latConst (7 / 4) * sobolevNorm (7 / 4) u * sobolevNorm (7 / 4) v := by
  intro hsum
  have hu_l1 := summable_l1_of_hasSobolev (by norm_num : (1 : ℝ) < 7 / 4) hu
  have hv_l1 := summable_l1_of_hasSobolev (by norm_num : (1 : ℝ) < 7 / 4) hv
  let u78 : Mode → ℝ := fun l => eigenvalue l ^ (7 / 8 : ℝ) * ‖u.val l‖
  let v78 : Mode → ℝ := fun m => eigenvalue m ^ (7 / 8 : ℝ) * ‖v.val m‖
  have hu78_sq : (fun l => u78 l ^ 2) = fun l => eigenvalue l ^ (7 / 4 : ℝ) * ‖u.val l‖ ^ 2 := by
    ext l; dsimp only [u78]
    rw [mul_pow, ← Real.rpow_natCast (eigenvalue l ^ _), ← Real.rpow_mul (eigenvalue_nonneg l)]
    congr 2; push_cast; ring
  have hv78_sq : (fun m => v78 m ^ 2) = fun m => eigenvalue m ^ (7 / 4 : ℝ) * ‖v.val m‖ ^ 2 := by
    ext m; dsimp only [v78]
    rw [mul_pow, ← Real.rpow_natCast (eigenvalue m ^ _), ← Real.rpow_mul (eigenvalue_nonneg m)]
    congr 2; push_cast; ring
  have hy1 := young_l1_l2 (a := fun l => ‖u.val l‖) (b := v78)
    (fun _ => norm_nonneg _) (fun m => mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg m) _) (norm_nonneg _))
    hu_l1.1 (by rw [hv78_sq]; exact hv)
  have hy2 := young_l1_l2 (a := fun m => ‖v.val m‖) (b := u78)
    (fun _ => norm_nonneg _) (fun l => mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg l) _) (norm_nonneg _))
    hv_l1.1 (by rw [hu78_sq]; exact hu)
  -- Key triangle bound: `eigenvalue k ^ (7/8) ≤ 4 * (eigenvalue l ^ (7/8) + eigenvalue (k - l) ^ (7/8))`
  have htri78 : ∀ k l : Mode,
      eigenvalue k ^ (7 / 8 : ℝ) ≤ 4 * (eigenvalue l ^ (7 / 8 : ℝ) + eigenvalue (k - l) ^ (7 / 8 : ℝ)) := by
    intro k l
    have hquad : eigenvalue k ≤ 2 * (eigenvalue l + eigenvalue (k - l)) := by
      unfold eigenvalue
      have h1 : (k.1 : ℝ) = (l.1 : ℝ) + ((k - l).1 : ℝ) := by
        change (k.1 : ℝ) = (l.1 : ℝ) + ((k.1 - l.1 : ℤ) : ℝ); push_cast; ring
      have h2 : (k.2 : ℝ) = (l.2 : ℝ) + ((k - l).2 : ℝ) := by
        change (k.2 : ℝ) = (l.2 : ℝ) + ((k.2 - l.2 : ℤ) : ℝ); push_cast; ring
      rw [h1, h2]
      nlinarith [sq_nonneg ((l.1 : ℝ) - ((k - l).1 : ℝ)), sq_nonneg ((l.2 : ℝ) - ((k - l).2 : ℝ))]
    have hmax : eigenvalue k ≤ 4 * max (eigenvalue l) (eigenvalue (k - l)) := by
      have h1 := le_max_left (eigenvalue l) (eigenvalue (k - l))
      have h2 := le_max_right (eigenvalue l) (eigenvalue (k - l))
      linarith
    have h4 : (4 : ℝ) ^ (7 / 8 : ℝ) ≤ 4 := by
      calc (4 : ℝ) ^ (7 / 8 : ℝ) ≤ (4 : ℝ) ^ (1 : ℝ) :=
            Real.rpow_le_rpow_of_exponent_le (by norm_num) (by norm_num)
        _ = 4 := Real.rpow_one 4
    have hmax_nn : 0 ≤ max (eigenvalue l) (eigenvalue (k - l)) :=
      le_trans (eigenvalue_nonneg l) (le_max_left _ _)
    calc eigenvalue k ^ (7 / 8 : ℝ)
        ≤ (4 * max (eigenvalue l) (eigenvalue (k - l))) ^ (7 / 8 : ℝ) :=
          Real.rpow_le_rpow (eigenvalue_nonneg k) hmax (by norm_num)
      _ = (4 : ℝ) ^ (7 / 8 : ℝ) * (max (eigenvalue l) (eigenvalue (k - l))) ^ (7 / 8 : ℝ) :=
          Real.mul_rpow (by norm_num) hmax_nn
      _ ≤ 4 * (max (eigenvalue l) (eigenvalue (k - l))) ^ (7 / 8 : ℝ) :=
          mul_le_mul_of_nonneg_right h4 (Real.rpow_nonneg hmax_nn _)
      _ ≤ 4 * (eigenvalue l ^ (7 / 8 : ℝ) + eigenvalue (k - l) ^ (7 / 8 : ℝ)) := by
          apply mul_le_mul_of_nonneg_left _ (by norm_num)
          rcases le_total (eigenvalue l) (eigenvalue (k - l)) with hle | hle
          · rw [max_eq_right hle]; linarith [Real.rpow_nonneg (eigenvalue_nonneg l) (7 / 8 : ℝ)]
          · rw [max_eq_left hle]; linarith [Real.rpow_nonneg (eigenvalue_nonneg (k - l)) (7 / 8 : ℝ)]
  -- Pointwise mode bound
  have hpt : ∀ k : Mode,
      eigenvalue k ^ (3 / 4 : ℝ) * ‖(advBilin u v hsum).val k‖ ^ 2 ≤
        32 * ((∑' l, ‖u.val l‖ * v78 (k - l)) ^ 2 + (∑' m, ‖v.val m‖ * u78 (k - m)) ^ 2) := by
    intro k
    by_cases hk : k = 0
    · subst hk
      have h0 : (advBilin u v hsum).val 0 = 0 := (advBilin u v hsum).prop.1
      rw [h0, norm_zero, zero_pow two_ne_zero, mul_zero]; positivity
    · have hconv : ‖(advBilin u v hsum).val k‖ ≤ Real.sqrt (eigenvalue k) * ∑' l, ‖u.val l‖ * ‖v.val (k - l)‖ := by
        change ‖advBilinCoeff u v k‖ ≤ _
        unfold advBilinCoeff; rw [if_neg hk]
        exact le_trans (lerayProj_norm_le k _) (rawBilinCoeff_norm_le_conv u v k)
      have hconv_sum : Summable (fun l => ‖u.val l‖ * ‖v.val (k - l)‖) :=
        Summable.of_nonneg_of_le (fun l => mul_nonneg (norm_nonneg _) (norm_nonneg _))
          (fun l => mul_le_mul_of_nonneg_left (vel_mode_norm_le v (k - l)) (norm_nonneg _))
          (hu_l1.1.mul_right ‖v‖)
      have hsum_flip : (∑' l, u78 l * ‖v.val (k - l)‖) = ∑' m, ‖v.val m‖ * u78 (k - m) := by
        have h1 := Equiv.tsum_eq (Equiv.subLeft k) (fun m : Mode => ‖v.val m‖ * u78 (k - m))
        rw [← h1]; congr 1; ext l
        change u78 l * ‖v.val (k - l)‖ = ‖v.val (k - l)‖ * u78 (k - (k - l))
        rw [sub_sub_cancel, mul_comm]
      have hsum2_l : Summable (fun l => u78 l * ‖v.val (k - l)‖) := by
        have heq : (fun l => u78 l * ‖v.val (k - l)‖) = (fun m => ‖v.val m‖ * u78 (k - m)) ∘ (Equiv.subLeft k) := by
          ext l; change _ = ‖v.val (k - l)‖ * u78 (k - (k - l)); rw [sub_sub_cancel, mul_comm]
        rw [heq]; exact (Equiv.subLeft k).summable_iff.mpr (hy2.1 k)
      have h38 : eigenvalue k ^ (3 / 8 : ℝ) * ‖(advBilin u v hsum).val k‖ ≤
          4 * ((∑' l, ‖u.val l‖ * v78 (k - l)) + (∑' m, ‖v.val m‖ * u78 (k - m))) := by
        have hpow_mul : eigenvalue k ^ (3 / 8 : ℝ) * Real.sqrt (eigenvalue k) = eigenvalue k ^ (7 / 8 : ℝ) := by
          rw [Real.sqrt_eq_rpow, ← Real.rpow_add (eigenvalue_pos hk)]; norm_num
        calc eigenvalue k ^ (3 / 8 : ℝ) * ‖(advBilin u v hsum).val k‖
            ≤ eigenvalue k ^ (3 / 8 : ℝ) * (Real.sqrt (eigenvalue k) * ∑' l, ‖u.val l‖ * ‖v.val (k - l)‖) :=
              mul_le_mul_of_nonneg_left hconv (Real.rpow_nonneg (eigenvalue_nonneg k) _)
          _ = eigenvalue k ^ (7 / 8 : ℝ) * ∑' l, ‖u.val l‖ * ‖v.val (k - l)‖ := by rw [← mul_assoc, hpow_mul]
          _ = ∑' l, eigenvalue k ^ (7 / 8 : ℝ) * (‖u.val l‖ * ‖v.val (k - l)‖) := tsum_mul_left.symm
          _ ≤ ∑' l, 4 * (‖u.val l‖ * v78 (k - l) + u78 l * ‖v.val (k - l)‖) := by
              refine Summable.tsum_le_tsum (fun l => ?_) (hconv_sum.mul_left _) (((hy1.1 k).add hsum2_l).mul_left 4)
              have hle := mul_le_mul_of_nonneg_right (htri78 k l) (mul_nonneg (norm_nonneg (u.val l)) (norm_nonneg (v.val (k - l))))
              dsimp only [u78, v78]; linarith
          _ = 4 * ((∑' l, ‖u.val l‖ * v78 (k - l)) + (∑' m, ‖v.val m‖ * u78 (k - m))) := by
              rw [tsum_mul_left, (hy1.1 k).tsum_add hsum2_l, hsum_flip]
      have hsq : eigenvalue k ^ (3 / 4 : ℝ) * ‖(advBilin u v hsum).val k‖ ^ 2 =
          (eigenvalue k ^ (3 / 8 : ℝ) * ‖(advBilin u v hsum).val k‖) ^ 2 := by
        rw [mul_pow, ← Real.rpow_natCast (eigenvalue k ^ _), ← Real.rpow_mul (eigenvalue_nonneg k)]
        congr 2; push_cast; ring
      rw [hsq]
      calc (eigenvalue k ^ (3 / 8 : ℝ) * ‖(advBilin u v hsum).val k‖) ^ 2
          ≤ (4 * ((∑' l, ‖u.val l‖ * v78 (k - l)) + (∑' m, ‖v.val m‖ * u78 (k - m)))) ^ 2 :=
            pow_le_pow_left₀ (mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg k) _) (norm_nonneg _)) h38 2
        _ ≤ 32 * ((∑' l, ‖u.val l‖ * v78 (k - l)) ^ 2 + (∑' m, ‖v.val m‖ * u78 (k - m)) ^ 2) := by
            nlinarith [sq_nonneg ((∑' l, ‖u.val l‖ * v78 (k - l)) - (∑' m, ‖v.val m‖ * u78 (k - m)))]
  have hsum34 : HasSobolev (3 / 4) (advBilin u v hsum) :=
    Summable.of_nonneg_of_le
      (fun k => mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg k) _) (sq_nonneg _))
      hpt ((hy1.2.1.add hy2.2.1).mul_left 32)
  refine ⟨hsum34, ?_⟩
  have hsq_le : sobolevSq (3 / 4) (advBilin u v hsum) ≤
      (8 * latConst (7 / 4) * sobolevNorm (7 / 4) u * sobolevNorm (7 / 4) v) ^ 2 := by
    have h1 : (∑' k, (∑' l, ‖u.val l‖ * v78 (k - l)) ^ 2) ≤
        (latConst (7 / 4) * sobolevNorm (7 / 4) u * sobolevNorm (7 / 4) v) ^ 2 := by
      calc _ ≤ (l1Norm u) ^ 2 * (∑' m, v78 m ^ 2) := hy1.2.2
        _ = (l1Norm u) ^ 2 * sobolevSq (7 / 4) v := by rw [hv78_sq]; rfl
        _ ≤ (latConst (7 / 4) * sobolevNorm (7 / 4) u) ^ 2 * sobolevSq (7 / 4) v :=
            mul_le_mul_of_nonneg_right (pow_le_pow_left₀ (tsum_nonneg fun _ => norm_nonneg _) hu_l1.2 2)
              (sobolevSq_nonneg _ _)
        _ = (latConst (7 / 4) * sobolevNorm (7 / 4) u * sobolevNorm (7 / 4) v) ^ 2 := by
            rw [mul_pow, mul_pow, mul_pow, sobolevNorm_sq, sobolevNorm_sq]
    have h2 : (∑' k, (∑' m, ‖v.val m‖ * u78 (k - m)) ^ 2) ≤
        (latConst (7 / 4) * sobolevNorm (7 / 4) u * sobolevNorm (7 / 4) v) ^ 2 := by
      calc _ ≤ (l1Norm v) ^ 2 * (∑' l, u78 l ^ 2) := hy2.2.2
        _ = (l1Norm v) ^ 2 * sobolevSq (7 / 4) u := by rw [hu78_sq]; rfl
        _ ≤ (latConst (7 / 4) * sobolevNorm (7 / 4) v) ^ 2 * sobolevSq (7 / 4) u :=
            mul_le_mul_of_nonneg_right (pow_le_pow_left₀ (tsum_nonneg fun _ => norm_nonneg _) hv_l1.2 2)
              (sobolevSq_nonneg _ _)
        _ = (latConst (7 / 4) * sobolevNorm (7 / 4) u * sobolevNorm (7 / 4) v) ^ 2 := by
            rw [mul_pow, mul_pow, mul_pow, sobolevNorm_sq, sobolevNorm_sq]; ring
    calc sobolevSq (3 / 4) (advBilin u v hsum)
        ≤ ∑' k, 32 * ((∑' l, ‖u.val l‖ * v78 (k - l)) ^ 2 + (∑' m, ‖v.val m‖ * u78 (k - m)) ^ 2) :=
          Summable.tsum_le_tsum hpt hsum34 ((hy1.2.1.add hy2.2.1).mul_left 32)
      _ = 32 * ((∑' k, (∑' l, ‖u.val l‖ * v78 (k - l)) ^ 2) + (∑' k, (∑' m, ‖v.val m‖ * u78 (k - m)) ^ 2)) := by
          rw [tsum_mul_left, hy1.2.1.tsum_add hy2.2.1]
      _ ≤ 32 * ((latConst (7 / 4) * sobolevNorm (7 / 4) u * sobolevNorm (7 / 4) v) ^ 2 +
            (latConst (7 / 4) * sobolevNorm (7 / 4) u * sobolevNorm (7 / 4) v) ^ 2) := by linarith
      _ = (8 * latConst (7 / 4) * sobolevNorm (7 / 4) u * sobolevNorm (7 / 4) v) ^ 2 := by ring
  have hnn : 0 ≤ 8 * latConst (7 / 4) * sobolevNorm (7 / 4) u * sobolevNorm (7 / 4) v :=
    mul_nonneg (mul_nonneg (mul_nonneg (by norm_num) (latConst_nonneg _)) (sobolevNorm_nonneg _ _))
      (sobolevNorm_nonneg _ _)
  have hsq2 : sobolevNorm (3 / 4) (advBilin u v hsum) ^ 2 ≤
      (8 * latConst (7 / 4) * sobolevNorm (7 / 4) u * sobolevNorm (7 / 4) v) ^ 2 := by
    rw [sobolevNorm_sq]; exact hsq_le
  nlinarith [sobolevNorm_nonneg (3 / 4) (advBilin u v hsum)]

/-! ### Section 2: Complete Kato Metric Space `KatoBall` & Local Fixed Point at `β = 17/12` -/

/-- Closed Kato ball in `C([0, T], Velocity)` with `sup ‖u(t)‖ ≤ M₀` and `sup_{t>0} t^{9/34} ‖u(t)‖_{H^{3/4}} ≤ M_K`. -/
@[ext]
structure KatoBall (T : ℝ≥0) (M₀ M_K : ℝ) where
  toFun : C(Set.Icc (0 : ℝ) (T : ℝ), Velocity)
  norm_le : ∀ t : Set.Icc (0 : ℝ) (T : ℝ), ‖toFun t‖ ≤ M₀
  sob34 : ∀ t : Set.Icc (0 : ℝ) (T : ℝ), 0 < t.1 →
    HasSobolev (3 / 4) (toFun t) ∧ t.1 ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) (toFun t) ≤ M_K

def katoZero (T : ℝ≥0) {M₀ M_K : ℝ} (hM₀ : 0 ≤ M₀) (hMK : 0 ≤ M_K) : KatoBall T M₀ M_K where
  toFun := ContinuousMap.const _ 0
  norm_le := fun _ => by simp [hM₀]
  sob34 := fun _ _ => ⟨by
    have h0 : (fun k : Mode => eigenvalue k ^ (3 / 4 : ℝ) * ‖(0 : Velocity).val k‖ ^ 2) = fun _ => 0 := by
      ext k; change eigenvalue k ^ (3 / 4 : ℝ) * ‖(0 : FourierVector)‖ ^ 2 = 0; simp
    change Summable (fun k : Mode => eigenvalue k ^ (3 / 4 : ℝ) * ‖(0 : Velocity).val k‖ ^ 2)
    rw [h0]; exact summable_zero, by
    have h0 : sobolevNorm (3 / 4) (0 : Velocity) = 0 := by
      unfold sobolevNorm sobolevSq
      have : (fun k : Mode => eigenvalue k ^ (3 / 4 : ℝ) * ‖(0 : Velocity).val k‖ ^ 2) = fun _ => 0 := by
        ext k; change eigenvalue k ^ (3 / 4 : ℝ) * ‖(0 : FourierVector)‖ ^ 2 = 0; simp
      rw [this, tsum_zero, Real.sqrt_zero]
    change _ * sobolevNorm (3 / 4) (0 : Velocity) ≤ M_K
    rw [h0, mul_zero]; exact hMK⟩

/-- Weighted `H^{3/4}` distance component on `KatoBall T M₀ M_K`. -/
def katoSobDist {T : ℝ≥0} {M₀ M_K : ℝ} (u v : KatoBall T M₀ M_K) : ℝ :=
  sSup (Set.range fun t : Set.Icc (0 : ℝ) (T : ℝ) =>
    if 0 < t.1 then t.1 ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) (u.toFun t - v.toFun t) else 0)

lemma katoSobDist_bddAbove {T : ℝ≥0} {M₀ M_K : ℝ} (u v : KatoBall T M₀ M_K) :
    BddAbove (Set.range fun t : Set.Icc (0 : ℝ) (T : ℝ) =>
      if 0 < t.1 then t.1 ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) (u.toFun t - v.toFun t) else 0) := by
  refine ⟨max (2 * M_K) 0, ?_⟩
  rintro _ ⟨t, rfl⟩
  dsimp only
  by_cases ht : 0 < t.1
  · simp only [ht, ↓reduceIte]
    have hu := u.sob34 t ht
    have hv := v.sob34 t ht
    have htri := sobolevNorm_sub_le hu.1 hv.1
    have hpow : 0 ≤ t.1 ^ (9 / 34 : ℝ) := Real.rpow_nonneg (le_of_lt ht) _
    have hle : t.1 ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) (u.toFun t - v.toFun t) ≤ 2 * M_K := by
      calc _ ≤ t.1 ^ (9 / 34 : ℝ) * (sobolevNorm (3 / 4) (u.toFun t) + sobolevNorm (3 / 4) (v.toFun t)) :=
            mul_le_mul_of_nonneg_left htri hpow
        _ = t.1 ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) (u.toFun t) +
            t.1 ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) (v.toFun t) := by ring
        _ ≤ M_K + M_K := add_le_add hu.2 hv.2
        _ = 2 * M_K := by ring
    exact le_trans hle (le_max_left _ _)
  · simp only [ht, ↓reduceIte]; exact le_max_right _ _

lemma katoSobDist_nonneg {T : ℝ≥0} {M₀ M_K : ℝ} (u v : KatoBall T M₀ M_K) :
    0 ≤ katoSobDist u v := by
  have h0 : (0 : ℝ) ∈ Set.range (fun t : Set.Icc (0 : ℝ) (T : ℝ) =>
      if 0 < t.1 then t.1 ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) (u.toFun t - v.toFun t) else 0) :=
    ⟨⟨0, ⟨le_rfl, T.coe_nonneg⟩⟩, by simp⟩
  exact le_csSup (katoSobDist_bddAbove u v) h0

lemma katoSobDist_apply_le {T : ℝ≥0} {M₀ M_K : ℝ} (u v : KatoBall T M₀ M_K)
    (t : Set.Icc (0 : ℝ) (T : ℝ)) (ht : 0 < t.1) :
    t.1 ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) (u.toFun t - v.toFun t) ≤ katoSobDist u v := by
  have hmem : t.1 ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) (u.toFun t - v.toFun t) ∈
      Set.range (fun s : Set.Icc (0 : ℝ) (T : ℝ) =>
        if 0 < s.1 then s.1 ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) (u.toFun s - v.toFun s) else 0) :=
    ⟨t, by dsimp only; simp only [ht, ↓reduceIte]⟩
  exact le_csSup (katoSobDist_bddAbove u v) hmem

lemma katoSobDist_le_iff {T : ℝ≥0} {M₀ M_K : ℝ} (u v : KatoBall T M₀ M_K) {c : ℝ} (hc : 0 ≤ c) :
    katoSobDist u v ≤ c ↔
      ∀ t : Set.Icc (0 : ℝ) (T : ℝ), 0 < t.1 →
        t.1 ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) (u.toFun t - v.toFun t) ≤ c := by
  constructor
  · intro h t ht; exact le_trans (katoSobDist_apply_le u v t ht) h
  · intro h
    refine csSup_le ⟨0, ⟨⟨0, ⟨le_rfl, T.coe_nonneg⟩⟩, by simp⟩⟩ ?_
    rintro _ ⟨t, rfl⟩
    dsimp only
    by_cases ht : 0 < t.1
    · simp only [ht, ↓reduceIte]; exact h t ht
    · simp only [ht, ↓reduceIte]; exact hc

instance instMetricSpaceKatoBall (T : ℝ≥0) (M₀ M_K : ℝ) : MetricSpace (KatoBall T M₀ M_K) where
  dist u v := max (dist u.toFun v.toFun) (katoSobDist u v)
  dist_self u := by
    have h0 : katoSobDist u u = 0 := by
      apply le_antisymm _ (katoSobDist_nonneg u u)
      rw [katoSobDist_le_iff u u le_rfl]
      intro t _
      rw [sub_self]
      have hz : sobolevNorm (3 / 4) (0 : Velocity) = 0 := by
        unfold sobolevNorm sobolevSq
        have : (fun k : Mode => eigenvalue k ^ (3 / 4 : ℝ) * ‖(0 : Velocity).val k‖ ^ 2) = fun _ => 0 := by
          ext k; change eigenvalue k ^ (3 / 4 : ℝ) * ‖(0 : FourierVector)‖ ^ 2 = 0; simp
        rw [this, tsum_zero, Real.sqrt_zero]
      rw [hz, mul_zero]
    rw [dist_self, h0, max_self]
  dist_comm u v := by
    congr 1
    · exact dist_comm u.toFun v.toFun
    · unfold katoSobDist; congr 1; ext x
      constructor
      · rintro ⟨t, rfl⟩; refine ⟨t, ?_⟩; dsimp only
        split_ifs
        · rw [← neg_sub (u.toFun t), sobolevNorm_neg]
        · rfl
      · rintro ⟨t, rfl⟩; refine ⟨t, ?_⟩; dsimp only
        split_ifs
        · rw [← neg_sub (u.toFun t), sobolevNorm_neg]
        · rfl
  dist_triangle u v w := by
    refine max_le ?_ ?_
    · exact le_trans (dist_triangle u.toFun v.toFun w.toFun)
        (add_le_add (le_max_left _ _) (le_max_left _ _))
    · rw [katoSobDist_le_iff u w (add_nonneg (le_trans dist_nonneg (le_max_left _ _))
        (le_trans dist_nonneg (le_max_left _ _)))]
      intro t ht
      have heq : u.toFun t - w.toFun t = (u.toFun t - v.toFun t) + (v.toFun t - w.toFun t) := by abel
      rw [heq]
      have htri := sobolevNorm_add_le
        (hasSobolev_sub (u.sob34 t ht).1 (v.sob34 t ht).1).1
        (hasSobolev_sub (v.sob34 t ht).1 (w.sob34 t ht).1).1
      have hpow : 0 ≤ t.1 ^ (9 / 34 : ℝ) := Real.rpow_nonneg (le_of_lt ht) _
      calc t.1 ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) ((u.toFun t - v.toFun t) + (v.toFun t - w.toFun t))
          ≤ t.1 ^ (9 / 34 : ℝ) * (sobolevNorm (3 / 4) (u.toFun t - v.toFun t) +
              sobolevNorm (3 / 4) (v.toFun t - w.toFun t)) := mul_le_mul_of_nonneg_left htri hpow
        _ = t.1 ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) (u.toFun t - v.toFun t) +
            t.1 ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) (v.toFun t - w.toFun t) := by ring
        _ ≤ katoSobDist u v + katoSobDist v w :=
            add_le_add (katoSobDist_apply_le u v t ht) (katoSobDist_apply_le v w t ht)
        _ ≤ max (dist u.toFun v.toFun) (katoSobDist u v) + max (dist v.toFun w.toFun) (katoSobDist v w) :=
            add_le_add (le_max_right _ _) (le_max_right _ _)
  eq_of_dist_eq_zero {u v} h := by
    have h1 : dist u.toFun v.toFun ≤ 0 := by
      calc dist u.toFun v.toFun ≤ max (dist u.toFun v.toFun) (katoSobDist u v) := le_max_left _ _
        _ = 0 := h
    exact KatoBall.ext (dist_le_zero.mp h1)

lemma katoBall_dist_toFun_le {T : ℝ≥0} {M₀ M_K : ℝ} (u v : KatoBall T M₀ M_K) :
    dist u.toFun v.toFun ≤ dist u v := le_max_left _ _

lemma katoBall_dist_sob_le {T : ℝ≥0} {M₀ M_K : ℝ} (u v : KatoBall T M₀ M_K)
    (t : Set.Icc (0 : ℝ) (T : ℝ)) (ht : 0 < t.1) :
    t.1 ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) (u.toFun t - v.toFun t) ≤ dist u v :=
  le_trans (katoSobDist_apply_le u v t ht) (le_max_right _ _)

lemma katoBall_dist_le_iff {T : ℝ≥0} {M₀ M_K : ℝ} (u v : KatoBall T M₀ M_K) {c : ℝ} (hc : 0 ≤ c) :
    dist u v ≤ c ↔
      (∀ t : Set.Icc (0 : ℝ) (T : ℝ), ‖u.toFun t - v.toFun t‖ ≤ c) ∧
      (∀ t : Set.Icc (0 : ℝ) (T : ℝ), 0 < t.1 →
        t.1 ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) (u.toFun t - v.toFun t) ≤ c) := by
  change max (dist u.toFun v.toFun) (katoSobDist u v) ≤ c ↔ _
  rw [max_le_iff, ContinuousMap.dist_le hc, katoSobDist_le_iff u v hc]
  simp only [dist_eq_norm]

instance instCompleteSpaceKatoBall (T : ℝ≥0) (M₀ M_K : ℝ) : CompleteSpace (KatoBall T M₀ M_K) := by
  refine Metric.complete_of_cauchySeq_tendsto fun u hu => ?_
  have hfun_cauchy : CauchySeq (fun n => (u n).toFun) := by
    rw [Metric.cauchySeq_iff] at hu ⊢
    intro ε hε
    obtain ⟨N, hN⟩ := hu ε hε
    exact ⟨N, fun n hn m hm => lt_of_le_of_lt (katoBall_dist_toFun_le (u n) (u m)) (hN n hn m hm)⟩
  obtain ⟨f_lim, hf_lim⟩ := cauchySeq_tendsto_of_complete hfun_cauchy
  have hpt_tend : ∀ t : Set.Icc (0 : ℝ) (T : ℝ), Tendsto (fun n => (u n).toFun t) atTop (𝓝 (f_lim t)) := fun t => by
    rw [Metric.tendsto_atTop] at hf_lim ⊢
    intro ε hε
    obtain ⟨N, hN⟩ := hf_lim ε hε
    exact ⟨N, fun n hn => lt_of_le_of_lt ((ContinuousMap.dist_le dist_nonneg).mp le_rfl t) (hN n hn)⟩
  have hnorm_lim : ∀ t : Set.Icc (0 : ℝ) (T : ℝ), ‖f_lim t‖ ≤ M₀ := fun t =>
    le_of_tendsto ((continuous_norm.tendsto _).comp (hpt_tend t))
      (Eventually.of_forall fun n => (u n).norm_le t)
  have hsob_lim : ∀ t : Set.Icc (0 : ℝ) (T : ℝ), 0 < t.1 →
      HasSobolev (3 / 4) (f_lim t) ∧ t.1 ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) (f_lim t) ≤ M_K := by
    intro t ht
    have hpow_pos : 0 < t.1 ^ (9 / 34 : ℝ) := Real.rpow_pos_of_pos ht _
    have hfin : ∀ F : Finset Mode,
        ∑ k ∈ F, eigenvalue k ^ (3 / 4 : ℝ) * ‖(f_lim t).val k‖ ^ 2 ≤ (M_K / t.1 ^ (9 / 34 : ℝ)) ^ 2 := by
      intro F
      have hcont : Continuous (fun v : Velocity => ∑ k ∈ F, eigenvalue k ^ (3 / 4 : ℝ) * ‖v.val k‖ ^ 2) :=
        continuous_finsetSum F fun k _ => continuous_const.mul
          ((((continuous_fourier_eval k).comp continuous_subtype_val).norm).pow 2)
      refine le_of_tendsto ((hcont.tendsto _).comp (hpt_tend t)) (Eventually.of_forall fun n => ?_)
      have hn := (u n).sob34 t ht
      have hle : sobolevNorm (3 / 4) ((u n).toFun t) ≤ M_K / t.1 ^ (9 / 34 : ℝ) :=
        (le_div_iff₀' hpow_pos).mpr hn.2
      calc ∑ k ∈ F, eigenvalue k ^ (3 / 4 : ℝ) * ‖((u n).toFun t).val k‖ ^ 2
          ≤ sobolevSq (3 / 4) ((u n).toFun t) :=
            hn.1.sum_le_tsum F (fun k _ => mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg k) _) (sq_nonneg _))
        _ = sobolevNorm (3 / 4) ((u n).toFun t) ^ 2 := (sobolevNorm_sq _ _).symm
        _ ≤ (M_K / t.1 ^ (9 / 34 : ℝ)) ^ 2 := pow_le_pow_left₀ (sobolevNorm_nonneg _ _) hle 2
    have hmem := (sobolevBall_iff_finset (3 / 4) (M_K / t.1 ^ (9 / 34 : ℝ)) (f_lim t)).mpr hfin
    refine ⟨hmem.1, ?_⟩
    have hMK_nn : 0 ≤ M_K := by
      have h0 := ((u 0).sob34 t ht).2
      exact le_trans (mul_nonneg (le_of_lt hpow_pos) (sobolevNorm_nonneg _ _)) h0
    have hsn : sobolevNorm (3 / 4) (f_lim t) ≤ M_K / t.1 ^ (9 / 34 : ℝ) :=
      Real.sqrt_le_iff.mpr ⟨div_nonneg hMK_nn (le_of_lt hpow_pos), hmem.2⟩
    exact (le_div_iff₀' hpow_pos).mp hsn
  let u_lim : KatoBall T M₀ M_K := ⟨f_lim, hnorm_lim, hsob_lim⟩
  refine ⟨u_lim, ?_⟩
  rw [Metric.tendsto_atTop]
  intro ε hε
  obtain ⟨N, hN⟩ := Metric.cauchySeq_iff.mp hu (ε / 2) (by linarith)
  refine ⟨N, fun n hn => ?_⟩
  have hle : dist (u n) u_lim ≤ ε / 2 := by
    rw [katoBall_dist_le_iff (u n) u_lim (by linarith)]
    refine ⟨fun t => ?_, fun t ht => ?_⟩
    · have hcont : Continuous (fun v : Velocity => ‖(u n).toFun t - v‖) :=
        continuous_norm.comp (continuous_const.sub continuous_id)
      refine le_of_tendsto ((hcont.tendsto _).comp (hpt_tend t))
        (Filter.eventually_atTop.mpr ⟨N, fun m hm => ?_⟩)
      have hd := le_of_lt (hN n hn m hm)
      exact (katoBall_dist_le_iff (u n) (u m) (by linarith)).mp hd |>.1 t
    · have hpow_pos : 0 < t.1 ^ (9 / 34 : ℝ) := Real.rpow_pos_of_pos ht _
      have hfin : ∀ F : Finset Mode,
          ∑ k ∈ F, eigenvalue k ^ (3 / 4 : ℝ) * ‖((u n).toFun t - f_lim t).val k‖ ^ 2 ≤
            ((ε / 2) / t.1 ^ (9 / 34 : ℝ)) ^ 2 := by
        intro F
        have hcont : Continuous (fun v : Velocity =>
            ∑ k ∈ F, eigenvalue k ^ (3 / 4 : ℝ) * ‖((u n).toFun t - v).val k‖ ^ 2) :=
          continuous_finsetSum F fun k _ => continuous_const.mul
            ((((continuous_fourier_eval k).comp continuous_subtype_val).comp
              (continuous_const.sub continuous_id)).norm.pow 2)
        refine le_of_tendsto ((hcont.tendsto _).comp (hpt_tend t))
          (Filter.eventually_atTop.mpr ⟨N, fun m hm => ?_⟩)
        have hd := ((katoBall_dist_le_iff (u n) (u m) (by linarith)).mp (le_of_lt (hN n hn m hm))).2 t ht
        have hle' : sobolevNorm (3 / 4) ((u n).toFun t - (u m).toFun t) ≤ (ε / 2) / t.1 ^ (9 / 34 : ℝ) :=
          (le_div_iff₀' hpow_pos).mpr hd
        have hsub_sob := hasSobolev_sub ((u n).sob34 t ht).1 ((u m).sob34 t ht).1
        calc ∑ k ∈ F, eigenvalue k ^ (3 / 4 : ℝ) * ‖((u n).toFun t - (u m).toFun t).val k‖ ^ 2
            ≤ sobolevSq (3 / 4) ((u n).toFun t - (u m).toFun t) :=
              hsub_sob.1.sum_le_tsum F (fun k _ => mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg k) _) (sq_nonneg _))
          _ = sobolevNorm (3 / 4) ((u n).toFun t - (u m).toFun t) ^ 2 := (sobolevNorm_sq _ _).symm
          _ ≤ ((ε / 2) / t.1 ^ (9 / 34 : ℝ)) ^ 2 := pow_le_pow_left₀ (sobolevNorm_nonneg _ _) hle' 2
      have hmem := (sobolevBall_iff_finset (3 / 4) ((ε / 2) / t.1 ^ (9 / 34 : ℝ)) ((u n).toFun t - f_lim t)).mpr hfin
      have hsn : sobolevNorm (3 / 4) ((u n).toFun t - f_lim t) ≤ (ε / 2) / t.1 ^ (9 / 34 : ℝ) :=
        Real.sqrt_le_iff.mpr ⟨div_nonneg (by linarith) (le_of_lt hpow_pos), hmem.2⟩
      exact (le_div_iff₀' hpow_pos).mp hsn
  linarith

/-- Modewise Duhamel integral of `advection` along a continuous path `u : ℝ≥0 → Velocity` at `β = 17/12`. -/
def advDuhamelCoeff (ν : ℝ) (u : ℝ≥0 → Velocity) (t : ℝ) (k : Mode) : FourierVector :=
  WithLp.toLp 2 (fun j : Fin 2 =>
    ∫ s in (0 : ℝ)..t, (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * (t - s)) : ℂ) *
      advection (u s.toNNReal) k j)

lemma advDuhamelCoeff_zero_mode (ν : ℝ) (u : ℝ≥0 → Velocity) (t : ℝ) :
    advDuhamelCoeff ν u t 0 = 0 := by
  ext j; unfold advDuhamelCoeff
  change (∫ s in (0 : ℝ)..t, (Real.exp (-ν * eigenvalue 0 ^ (17 / 12 : ℝ) * (t - s)) : ℂ) *
    advection (u s.toNNReal) 0 j) = 0
  have h0 : ∀ s : ℝ, advection (u s.toNNReal) 0 j = 0 := fun s => by
    rw [← advBilinCoeff_diag]; simp [advBilinCoeff]
  simp_rw [h0, mul_zero]; exact intervalIntegral.integral_zero

lemma advDuhamelCoeff_real (ν : ℝ) {u : ℝ≥0 → Velocity} (hu_cont : Continuous u) (t : ℝ) (k : Mode) (j : Fin 2) :
    advDuhamelCoeff ν u t (-k) j = star (advDuhamelCoeff ν u t k j) := by
  unfold advDuhamelCoeff
  change (∫ s in (0 : ℝ)..t, (Real.exp (-ν * eigenvalue (-k) ^ (17 / 12 : ℝ) * (t - s)) : ℂ) *
      advection (u s.toNNReal) (-k) j) =
    star (∫ s in (0 : ℝ)..t, (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * (t - s)) : ℂ) *
      advection (u s.toNNReal) k j)
  have hcont : Continuous (fun s : ℝ => (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * (t - s)) : ℂ) *
      advection (u s.toNNReal) k j) :=
    (Complex.continuous_ofReal.comp (Real.continuous_exp.comp (continuous_const.mul (continuous_const.sub continuous_id)))).mul
      ((continuous_advection_coord k j).comp (hu_cont.comp continuous_real_toNNReal))
  rw [Complex.star_def]
  have hcomm := Complex.conjCLE.toContinuousLinearMap.intervalIntegral_comp_comm (hcont.intervalIntegrable (μ := volume) 0 t)
  change _ = Complex.conjCLE.toContinuousLinearMap (∫ s in (0 : ℝ)..t, _)
  rw [← hcomm]
  refine intervalIntegral.integral_congr fun s _ => ?_
  change _ = star ((Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * (t - s)) : ℂ) * advection (u s.toNNReal) k j)
  rw [eigenvalue_neg, ← advBilinCoeff_diag, ← advBilinCoeff_diag, advBilinCoeff_real, star_mul']
  simp only [Complex.star_def, Complex.conj_ofReal, mul_comm]

lemma advDuhamelCoeff_div (ν : ℝ) {u : ℝ≥0 → Velocity} (hu_cont : Continuous u) (t : ℝ) (k : Mode) :
    modeDot k (advDuhamelCoeff ν u t k) = 0 := by
  unfold modeDot advDuhamelCoeff
  change (k.1 : ℂ) * (∫ s in (0 : ℝ)..t, (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * (t - s)) : ℂ) *
      advection (u s.toNNReal) k 0) +
    (k.2 : ℂ) * (∫ s in (0 : ℝ)..t, (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * (t - s)) : ℂ) *
      advection (u s.toNNReal) k 1) = 0
  have hint : ∀ r : Fin 2, IntervalIntegrable (fun s : ℝ =>
      (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * (t - s)) : ℂ) * advection (u s.toNNReal) k r) volume 0 t :=
    fun r => ((Complex.continuous_ofReal.comp (Real.continuous_exp.comp
      (continuous_const.mul (continuous_const.sub continuous_id)))).mul
      ((continuous_advection_coord k r).comp (hu_cont.comp continuous_real_toNNReal))).intervalIntegrable 0 t
  rw [← intervalIntegral.integral_const_mul, ← intervalIntegral.integral_const_mul,
    ← intervalIntegral.integral_add ((hint 0).const_mul _) ((hint 1).const_mul _)]
  have hzero : ∀ s : ℝ,
      (k.1 : ℂ) * ((Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * (t - s)) : ℂ) * advection (u s.toNNReal) k 0) +
      (k.2 : ℂ) * ((Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * (t - s)) : ℂ) * advection (u s.toNNReal) k 1) = 0 := by
    intro s
    have hdiv : modeDot k (advBilinCoeff (u s.toNNReal) (u s.toNNReal) k) = 0 := by
      by_cases hk : k = 0
      · subst hk; simp [advBilinCoeff, modeDot]
      · unfold advBilinCoeff; rw [if_neg hk]; exact lerayProj_modeDot k _
    unfold modeDot at hdiv
    rw [advBilinCoeff_diag, advBilinCoeff_diag] at hdiv
    linear_combination (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * (t - s)) : ℂ) * hdiv
  simp_rw [hzero]
  exact intervalIntegral.integral_zero

/-- Core weighted Sobolev estimate for `advDuhamelCoeff` from an `H^{3/4}` bound `s^{9/34} ‖u(s)‖_{H^{3/4}} ≤ M_K`!
Works for ANY `γ ∈ [0, 11/6)` (in particular `γ = 0`, `γ = 3/4`, and `γ = 17/12`)! -/
lemma advDuhamelCoeff_sobolev_bound {ν γ M_K t : ℝ} (hν : 0 < ν)
    (hγ0 : 0 ≤ γ) (hγ_lt : (γ + 1) / (17 / 6 : ℝ) < 1) (hMK : 0 ≤ M_K) (ht : 0 < t)
    {u : ℝ≥0 → Velocity} (hu_cont : Continuous u)
    (hu34 : ∀ s ∈ Set.Ioo (0 : ℝ) t,
      HasSobolev (3 / 4) (u s.toNNReal) ∧ s ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) (u s.toNNReal) ≤ M_K) :
    let p : ℝ := (γ + 1) / (17 / 12 : ℝ)
    let a : ℝ := (γ + 1) / (17 / 6 : ℝ)
    let C_peak : ℝ := Real.sqrt (max 1 (p ^ p)) * (2 * ν) ^ (-a)
    let C_beta : ℝ := 2 ^ (a + (9 / 17 : ℝ) - 1) * (1 / (1 - a) + 1 / (1 - (9 / 17 : ℝ)))
    Summable (fun k : Mode => eigenvalue k ^ γ * ‖advDuhamelCoeff ν u t k‖ ^ 2) ∧
    Real.sqrt (∑' k : Mode, eigenvalue k ^ γ * ‖advDuhamelCoeff ν u t k‖ ^ 2) ≤
      C_peak * C_beta * (sobolev34Const * M_K ^ 2) * t ^ (1 - a - 9 / 17) := by
  classical
  let g : ℝ → Velocity := fun s =>
    if hs : s ∈ Set.Ioo (0 : ℝ) t then
      invSqrtAdvBilin (u s.toNNReal) (u s.toNNReal)
        (invSqrtAdvBilin_summable_of_H34 (hu34 s hs).1 (hu34 s hs).1).1
    else 0
  have hge_eq : ∀ k j, ∀ s ∈ Set.Ioo (0 : ℝ) t,
      (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * (t - s)) : ℂ) *
        ((eigenvalue k ^ ((1 : ℝ) / 2) : ℝ) : ℂ) * (g s).val k j =
      (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * (t - s)) : ℂ) * advection (u s.toNNReal) k j := by
    intro k j s hs
    dsimp only [g]; rw [dif_pos hs, ← Real.sqrt_eq_rpow]
    calc _ = (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * (t - s)) : ℂ) *
          (((Real.sqrt (eigenvalue k) : ℝ) : ℂ) * (invSqrtAdvBilin (u s.toNNReal) (u s.toNNReal) _).val k j) := by ring
      _ = (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * (t - s)) : ℂ) * advection (u s.toNNReal) k j := by
          rw [preparedAdvection_invSqrtAdvBilin, advBilinCoeff_diag]
  have hae : ∀ k j, (fun s => (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * (t - s)) : ℂ) *
        ((eigenvalue k ^ ((1 : ℝ) / 2) : ℝ) : ℂ) * (g s).val k j) =ᶠ[ae (volume.restrict (Set.uIoc 0 t))]
      (fun s => (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * (t - s)) : ℂ) * advection (u s.toNNReal) k j) := by
    intro k j
    rw [Set.uIoc_of_le (le_of_lt ht)]
    have hdiff : (Set.Ioc (0 : ℝ) t) \ (Set.Ioo (0 : ℝ) t) ⊆ ({t} : Set ℝ) := by
      intro s hs; rcases hs with ⟨⟨h1, h2⟩, hnot⟩
      have : s = t := by
        by_contra hne; exact hnot ⟨h1, lt_of_le_of_ne h2 hne⟩
      exact Set.mem_singleton_iff.mpr this
    have hnull : volume ((Set.Ioc (0 : ℝ) t) \ (Set.Ioo (0 : ℝ) t)) = 0 :=
      measure_mono_null hdiff (measure_singleton t)
    filter_upwards [ae_restrict_mem measurableSet_Ioc,
      ae_restrict_of_ae (compl_mem_ae_iff.mpr hnull)] with s hs_ioc hs_not
    have hs_ioo : s ∈ Set.Ioo (0 : ℝ) t := by
      by_contra h; exact hs_not ⟨hs_ioc, h⟩
    exact hge_eq k j s hs_ioo
  have hcont_adv : ∀ k j, Continuous (fun s : ℝ =>
      (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * (t - s)) : ℂ) * advection (u s.toNNReal) k j) := fun k j =>
    (Complex.continuous_ofReal.comp (Real.continuous_exp.comp
      (continuous_const.mul (continuous_const.sub continuous_id)))).mul
      ((continuous_advection_coord k j).comp (hu_cont.comp continuous_real_toNNReal))
  have hg_int : ∀ k j, IntervalIntegrable (fun s =>
      (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * (t - s)) : ℂ) *
        ((eigenvalue k ^ ((1 : ℝ) / 2) : ℝ) : ℂ) * (g s).val k j) volume 0 t := by
    intro k j
    have h1 := (hcont_adv k j).intervalIntegrable (μ := volume) 0 t
    rw [intervalIntegrable_iff] at h1 ⊢
    exact h1.congr (hae k j).symm
  have hg_bdd : ∀ s ∈ Set.Ioo (0 : ℝ) t,
      HasSobolev 0 (g s) ∧ sobolevNorm 0 (g s) ≤ (sobolev34Const * M_K ^ 2) * s ^ (-(9 / 17 : ℝ)) := by
    intro s hs
    have h0 : HasSobolev 0 (g s) := by
      unfold HasSobolev; simp_rw [Real.rpow_zero, one_mul]; exact vel_summable_norm_sq (g s)
    refine ⟨h0, ?_⟩
    have hnorm0 : sobolevNorm 0 (g s) = ‖g s‖ := by
      unfold sobolevNorm sobolevSq; simp_rw [Real.rpow_zero, one_mul]; rw [← vel_norm_sq, Real.sqrt_sq (norm_nonneg _)]
    rw [hnorm0]
    dsimp only [g]; rw [dif_pos hs]
    have hpow_pos : 0 < s ^ (9 / 34 : ℝ) := Real.rpow_pos_of_pos hs.1 _
    have hu_le : sobolevNorm (3 / 4) (u s.toNNReal) ≤ M_K * s ^ (-(9 / 34 : ℝ)) := by
      have h1 := (le_div_iff₀' hpow_pos).mpr (hu34 s hs).2
      rw [div_eq_mul_inv M_K, ← Real.rpow_neg (le_of_lt hs.1)] at h1
      exact h1
    calc ‖invSqrtAdvBilin (u s.toNNReal) (u s.toNNReal) _‖
        ≤ sobolev34Const * sobolevNorm (3 / 4) (u s.toNNReal) * sobolevNorm (3 / 4) (u s.toNNReal) :=
          invSqrtAdvBilin_norm_le_H34 (hu34 s hs).1 (hu34 s hs).1 _
      _ ≤ sobolev34Const * (M_K * s ^ (-(9 / 34 : ℝ))) * (M_K * s ^ (-(9 / 34 : ℝ))) :=
          mul_le_mul (mul_le_mul_of_nonneg_left hu_le sobolev34Const_nonneg) hu_le
            (sobolevNorm_nonneg _ _) (mul_nonneg sobolev34Const_nonneg
              (mul_nonneg hMK (Real.rpow_nonneg (le_of_lt hs.1) _)))
      _ = (sobolev34Const * M_K ^ 2) * (s ^ (-(9 / 34 : ℝ)) * s ^ (-(9 / 34 : ℝ))) := by ring
      _ = (sobolev34Const * M_K ^ 2) * s ^ (-(9 / 17 : ℝ)) := by
          rw [← Real.rpow_add hs.1]; norm_num
  have hbound := duhamel_weighted_sobolev_bound (ν := ν) (β := 17 / 12) (γ := γ) (δ := 1) (σ := 0)
    (b := 9 / 17) (M := sobolev34Const * M_K ^ 2) (t := t)
    hν (by norm_num) hγ0 (by norm_num) (by linarith)
    (by convert hγ_lt using 1; ring) (by norm_num) (by norm_num)
    (mul_nonneg sobolev34Const_nonneg (sq_nonneg M_K)) ht g hg_int hg_bdd
  have hcoeff_eq : ∀ k : Mode, (WithLp.toLp 2 (fun j : Fin 2 =>
      ∫ s in (0 : ℝ)..t, (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * (t - s)) : ℂ) *
        ((eigenvalue k ^ ((1 : ℝ) / 2) : ℝ) : ℂ) * (g s).val k j)) = advDuhamelCoeff ν u t k := by
    intro k; ext j; unfold advDuhamelCoeff
    exact intervalIntegral.integral_congr_ae (by
      have h := hae k j
      rw [Set.uIoc_of_le (le_of_lt ht)] at h
      filter_upwards [ae_imp_of_ae_restrict h] with s hs hmem
      rw [Set.uIoc_of_le (le_of_lt ht)] at hmem
      exact hs hmem)
  simp_rw [hcoeff_eq] at hbound
  convert hbound using 2 <;> ring

/-- Difference estimate for `advDuhamelCoeff ν u₁ t - advDuhamelCoeff ν u₂ t` from `H^{3/4}` bounds! -/
lemma advDuhamelCoeff_sub_sobolev_bound {ν γ M_K D_K t : ℝ} (hν : 0 < ν)
    (hγ0 : 0 ≤ γ) (hγ_lt : (γ + 1) / (17 / 6 : ℝ) < 1) (hMK : 0 ≤ M_K) (hDK : 0 ≤ D_K) (ht : 0 < t)
    {u₁ u₂ : ℝ≥0 → Velocity} (hu₁_cont : Continuous u₁) (hu₂_cont : Continuous u₂)
    (hu₁34 : ∀ s ∈ Set.Ioo (0 : ℝ) t,
      HasSobolev (3 / 4) (u₁ s.toNNReal) ∧ s ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) (u₁ s.toNNReal) ≤ M_K)
    (hu₂34 : ∀ s ∈ Set.Ioo (0 : ℝ) t,
      HasSobolev (3 / 4) (u₂ s.toNNReal) ∧ s ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) (u₂ s.toNNReal) ≤ M_K)
    (hdiff : ∀ s ∈ Set.Ioo (0 : ℝ) t,
      s ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) (u₁ s.toNNReal - u₂ s.toNNReal) ≤ D_K) :
    let p : ℝ := (γ + 1) / (17 / 12 : ℝ)
    let a : ℝ := (γ + 1) / (17 / 6 : ℝ)
    let C_peak : ℝ := Real.sqrt (max 1 (p ^ p)) * (2 * ν) ^ (-a)
    let C_beta : ℝ := 2 ^ (a + (9 / 17 : ℝ) - 1) * (1 / (1 - a) + 1 / (1 - (9 / 17 : ℝ)))
    Summable (fun k : Mode => eigenvalue k ^ γ * ‖advDuhamelCoeff ν u₁ t k - advDuhamelCoeff ν u₂ t k‖ ^ 2) ∧
    Real.sqrt (∑' k : Mode, eigenvalue k ^ γ * ‖advDuhamelCoeff ν u₁ t k - advDuhamelCoeff ν u₂ t k‖ ^ 2) ≤
      C_peak * C_beta * (2 * sobolev34Const * M_K * D_K) * t ^ (1 - a - 9 / 17) := by
  classical
  let g : ℝ → Velocity := fun s =>
    if hs : s ∈ Set.Ioo (0 : ℝ) t then
      invSqrtAdvBilin (u₁ s.toNNReal - u₂ s.toNNReal) (u₁ s.toNNReal)
        (invSqrtAdvBilin_summable_of_H34 (hasSobolev_sub (hu₁34 s hs).1 (hu₂34 s hs).1).1 (hu₁34 s hs).1).1 +
      invSqrtAdvBilin (u₂ s.toNNReal) (u₁ s.toNNReal - u₂ s.toNNReal)
        (invSqrtAdvBilin_summable_of_H34 (hu₂34 s hs).1 (hasSobolev_sub (hu₁34 s hs).1 (hu₂34 s hs).1).1).1
    else 0
  have hge_eq : ∀ k j, ∀ s ∈ Set.Ioo (0 : ℝ) t,
      (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * (t - s)) : ℂ) *
        ((eigenvalue k ^ ((1 : ℝ) / 2) : ℝ) : ℂ) * (g s).val k j =
      (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * (t - s)) : ℂ) *
        (advection (u₁ s.toNNReal) k j - advection (u₂ s.toNNReal) k j) := by
    intro k j s hs
    dsimp only [g]; rw [dif_pos hs, ← Real.sqrt_eq_rpow]
    have hval : ∀ x y : Velocity, (x + y).val k j = x.val k j + y.val k j := fun _ _ => rfl
    rw [hval]
    have h1 := preparedAdvection_invSqrtAdvBilin (u₁ s.toNNReal - u₂ s.toNNReal) (u₁ s.toNNReal)
      (invSqrtAdvBilin_summable_of_H34 (hasSobolev_sub (hu₁34 s hs).1 (hu₂34 s hs).1).1 (hu₁34 s hs).1).1 k j
    have h2 := preparedAdvection_invSqrtAdvBilin (u₂ s.toNNReal) (u₁ s.toNNReal - u₂ s.toNNReal)
      (invSqrtAdvBilin_summable_of_H34 (hu₂34 s hs).1 (hasSobolev_sub (hu₁34 s hs).1 (hu₂34 s hs).1).1).1 k j
    have hsub := congrArg (fun z : FourierVector => z j) (advBilinCoeff_sub_diag (u₁ s.toNNReal) (u₂ s.toNNReal) k)
    change advBilinCoeff (u₁ s.toNNReal) (u₁ s.toNNReal) k j - advBilinCoeff (u₂ s.toNNReal) (u₂ s.toNNReal) k j =
      advBilinCoeff (u₁ s.toNNReal - u₂ s.toNNReal) (u₁ s.toNNReal) k j +
      advBilinCoeff (u₂ s.toNNReal) (u₁ s.toNNReal - u₂ s.toNNReal) k j at hsub
    rw [advBilinCoeff_diag, advBilinCoeff_diag] at hsub
    rw [mul_assoc, mul_add, h1, h2, ← hsub]
  have hae : ∀ k j, (fun s => (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * (t - s)) : ℂ) *
        ((eigenvalue k ^ ((1 : ℝ) / 2) : ℝ) : ℂ) * (g s).val k j) =ᶠ[ae (volume.restrict (Set.uIoc 0 t))]
      (fun s => (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * (t - s)) : ℂ) *
        (advection (u₁ s.toNNReal) k j - advection (u₂ s.toNNReal) k j)) := by
    intro k j
    rw [Set.uIoc_of_le (le_of_lt ht)]
    have hdiff_null : volume ((Set.Ioc (0 : ℝ) t) \ (Set.Ioo (0 : ℝ) t)) = 0 :=
      measure_mono_null (fun s ⟨⟨h1, h2⟩, hnot⟩ =>
        Set.mem_singleton_iff.mpr (by by_contra hne; exact hnot ⟨h1, lt_of_le_of_ne h2 hne⟩))
        (measure_singleton t)
    filter_upwards [ae_restrict_mem measurableSet_Ioc,
      ae_restrict_of_ae (compl_mem_ae_iff.mpr hdiff_null)] with s hs_ioc hs_not
    have hs_ioo : s ∈ Set.Ioo (0 : ℝ) t := by by_contra h; exact hs_not ⟨hs_ioc, h⟩
    exact hge_eq k j s hs_ioo
  have hcont1 : ∀ k j, Continuous (fun s : ℝ =>
      (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * (t - s)) : ℂ) * advection (u₁ s.toNNReal) k j) := fun k j =>
    (Complex.continuous_ofReal.comp (Real.continuous_exp.comp
      (continuous_const.mul (continuous_const.sub continuous_id)))).mul
      ((continuous_advection_coord k j).comp (hu₁_cont.comp continuous_real_toNNReal))
  have hcont2 : ∀ k j, Continuous (fun s : ℝ =>
      (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * (t - s)) : ℂ) * advection (u₂ s.toNNReal) k j) := fun k j =>
    (Complex.continuous_ofReal.comp (Real.continuous_exp.comp
      (continuous_const.mul (continuous_const.sub continuous_id)))).mul
      ((continuous_advection_coord k j).comp (hu₂_cont.comp continuous_real_toNNReal))
  have hg_int : ∀ k j, IntervalIntegrable (fun s =>
      (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * (t - s)) : ℂ) *
        ((eigenvalue k ^ ((1 : ℝ) / 2) : ℝ) : ℂ) * (g s).val k j) volume 0 t := by
    intro k j
    have hsub_c : Continuous (fun s : ℝ => (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * (t - s)) : ℂ) *
        (advection (u₁ s.toNNReal) k j - advection (u₂ s.toNNReal) k j)) := by
      have heq : (fun s : ℝ => (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * (t - s)) : ℂ) *
          (advection (u₁ s.toNNReal) k j - advection (u₂ s.toNNReal) k j)) =
          fun s => (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * (t - s)) : ℂ) * advection (u₁ s.toNNReal) k j -
            (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * (t - s)) : ℂ) * advection (u₂ s.toNNReal) k j := by
        ext s; ring
      rw [heq]; exact (hcont1 k j).sub (hcont2 k j)
    have h1 := hsub_c.intervalIntegrable (μ := volume) 0 t
    rw [intervalIntegrable_iff] at h1 ⊢
    exact h1.congr (hae k j).symm
  have hg_bdd : ∀ s ∈ Set.Ioo (0 : ℝ) t,
      HasSobolev 0 (g s) ∧ sobolevNorm 0 (g s) ≤ (2 * sobolev34Const * M_K * D_K) * s ^ (-(9 / 17 : ℝ)) := by
    intro s hs
    have h0 : HasSobolev 0 (g s) := by
      unfold HasSobolev; simp_rw [Real.rpow_zero, one_mul]; exact vel_summable_norm_sq (g s)
    refine ⟨h0, ?_⟩
    have hnorm0 : sobolevNorm 0 (g s) = ‖g s‖ := by
      unfold sobolevNorm sobolevSq; simp_rw [Real.rpow_zero, one_mul]; rw [← vel_norm_sq, Real.sqrt_sq (norm_nonneg _)]
    rw [hnorm0]; dsimp only [g]; rw [dif_pos hs]
    have hpow_pos : 0 < s ^ (9 / 34 : ℝ) := Real.rpow_pos_of_pos hs.1 _
    have hu1_le : sobolevNorm (3 / 4) (u₁ s.toNNReal) ≤ M_K * s ^ (-(9 / 34 : ℝ)) := by
      have h1 := (le_div_iff₀' hpow_pos).mpr (hu₁34 s hs).2
      rw [div_eq_mul_inv M_K, ← Real.rpow_neg (le_of_lt hs.1)] at h1; exact h1
    have hu2_le : sobolevNorm (3 / 4) (u₂ s.toNNReal) ≤ M_K * s ^ (-(9 / 34 : ℝ)) := by
      have h1 := (le_div_iff₀' hpow_pos).mpr (hu₂34 s hs).2
      rw [div_eq_mul_inv M_K, ← Real.rpow_neg (le_of_lt hs.1)] at h1; exact h1
    have hd_le : sobolevNorm (3 / 4) (u₁ s.toNNReal - u₂ s.toNNReal) ≤ D_K * s ^ (-(9 / 34 : ℝ)) := by
      have h1 := (le_div_iff₀' hpow_pos).mpr (hdiff s hs)
      rw [div_eq_mul_inv D_K, ← Real.rpow_neg (le_of_lt hs.1)] at h1; exact h1
    have hsum1 := (invSqrtAdvBilin_summable_of_H34 (hasSobolev_sub (hu₁34 s hs).1 (hu₂34 s hs).1).1 (hu₁34 s hs).1).1
    have hsum2 := (invSqrtAdvBilin_summable_of_H34 (hu₂34 s hs).1 (hasSobolev_sub (hu₁34 s hs).1 (hu₂34 s hs).1).1).1
    have htri := norm_add_le
      (invSqrtAdvBilin (u₁ s.toNNReal - u₂ s.toNNReal) (u₁ s.toNNReal) hsum1)
      (invSqrtAdvBilin (u₂ s.toNNReal) (u₁ s.toNNReal - u₂ s.toNNReal) hsum2)
    have ht1 : ‖invSqrtAdvBilin (u₁ s.toNNReal - u₂ s.toNNReal) (u₁ s.toNNReal) hsum1‖ ≤
        (sobolev34Const * M_K * D_K) * s ^ (-(9 / 17 : ℝ)) := by
      calc _ ≤ sobolev34Const * sobolevNorm (3 / 4) (u₁ s.toNNReal - u₂ s.toNNReal) * sobolevNorm (3 / 4) (u₁ s.toNNReal) :=
            invSqrtAdvBilin_norm_le_H34 (hasSobolev_sub (hu₁34 s hs).1 (hu₂34 s hs).1).1 (hu₁34 s hs).1 hsum1
        _ ≤ sobolev34Const * (D_K * s ^ (-(9 / 34 : ℝ))) * (M_K * s ^ (-(9 / 34 : ℝ))) :=
            mul_le_mul (mul_le_mul_of_nonneg_left hd_le sobolev34Const_nonneg) hu1_le
              (sobolevNorm_nonneg _ _) (mul_nonneg sobolev34Const_nonneg
                (mul_nonneg hDK (Real.rpow_nonneg (le_of_lt hs.1) _)))
        _ = (sobolev34Const * M_K * D_K) * (s ^ (-(9 / 34 : ℝ)) * s ^ (-(9 / 34 : ℝ))) := by ring
        _ = (sobolev34Const * M_K * D_K) * s ^ (-(9 / 17 : ℝ)) := by rw [← Real.rpow_add hs.1]; norm_num
    have ht2 : ‖invSqrtAdvBilin (u₂ s.toNNReal) (u₁ s.toNNReal - u₂ s.toNNReal) hsum2‖ ≤
        (sobolev34Const * M_K * D_K) * s ^ (-(9 / 17 : ℝ)) := by
      calc _ ≤ sobolev34Const * sobolevNorm (3 / 4) (u₂ s.toNNReal) * sobolevNorm (3 / 4) (u₁ s.toNNReal - u₂ s.toNNReal) :=
            invSqrtAdvBilin_norm_le_H34 (hu₂34 s hs).1 (hasSobolev_sub (hu₁34 s hs).1 (hu₂34 s hs).1).1 hsum2
        _ ≤ sobolev34Const * (M_K * s ^ (-(9 / 34 : ℝ))) * (D_K * s ^ (-(9 / 34 : ℝ))) :=
            mul_le_mul (mul_le_mul_of_nonneg_left hu2_le sobolev34Const_nonneg) hd_le
              (sobolevNorm_nonneg _ _) (mul_nonneg sobolev34Const_nonneg
                (mul_nonneg hMK (Real.rpow_nonneg (le_of_lt hs.1) _)))
        _ = (sobolev34Const * M_K * D_K) * (s ^ (-(9 / 34 : ℝ)) * s ^ (-(9 / 34 : ℝ))) := by ring
        _ = (sobolev34Const * M_K * D_K) * s ^ (-(9 / 17 : ℝ)) := by rw [← Real.rpow_add hs.1]; norm_num
    linarith
  have hbound := duhamel_weighted_sobolev_bound (ν := ν) (β := 17 / 12) (γ := γ) (δ := 1) (σ := 0)
    (b := 9 / 17) (M := 2 * sobolev34Const * M_K * D_K) (t := t)
    hν (by norm_num) hγ0 (by norm_num) (by linarith)
    (by convert hγ_lt using 1; ring) (by norm_num) (by norm_num)
    (mul_nonneg (mul_nonneg (mul_nonneg (by norm_num) sobolev34Const_nonneg) hMK) hDK) ht g hg_int hg_bdd
  have hcoeff_eq : ∀ k : Mode, (WithLp.toLp 2 (fun j : Fin 2 =>
      ∫ s in (0 : ℝ)..t, (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * (t - s)) : ℂ) *
        ((eigenvalue k ^ ((1 : ℝ) / 2) : ℝ) : ℂ) * (g s).val k j)) =
      advDuhamelCoeff ν u₁ t k - advDuhamelCoeff ν u₂ t k := by
    intro k; ext j; unfold advDuhamelCoeff
    dsimp only [PiLp.sub_apply, WithLp.ofLp_toLp]
    rw [← intervalIntegral.integral_sub ((hcont1 k j).intervalIntegrable (μ := volume) 0 t)
      ((hcont2 k j).intervalIntegrable (μ := volume) 0 t)]
    exact intervalIntegral.integral_congr_ae (by
      have h := hae k j
      rw [Set.uIoc_of_le (le_of_lt ht)] at h
      filter_upwards [ae_imp_of_ae_restrict h] with s hs hmem
      rw [Set.uIoc_of_le (le_of_lt ht)] at hmem
      calc _ = (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * (t - s)) : ℂ) *
            (advection (u₁ s.toNNReal) k j - advection (u₂ s.toNNReal) k j) := hs hmem
        _ = _ := by ring)
  simp_rw [hcoeff_eq] at hbound
  convert hbound using 2 <;> ring

lemma katoBall_extendPath_sob34 {T : ℝ≥0} {M₀ M_K : ℝ} (u : KatoBall T M₀ M_K)
    (t : Set.Icc (0 : ℝ) (T : ℝ)) {s : ℝ} (hs : s ∈ Set.Ioo (0 : ℝ) t.1) :
    HasSobolev (3 / 4) (extendPath T u.toFun s.toNNReal) ∧
    s ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) (extendPath T u.toFun s.toNNReal) ≤ M_K := by
  have hcoe : (s.toNNReal : ℝ) = s := Real.coe_toNNReal s (le_of_lt hs.1)
  have hs_le : s.toNNReal ≤ T := by
    change (s.toNNReal : ℝ) ≤ (T : ℝ); rw [hcoe]; exact le_trans (le_of_lt hs.2) t.2.2
  rw [extendPath_eq_of_le T u.toFun hs_le]
  have hmem : (s.toNNReal : ℝ) ∈ Set.Icc (0 : ℝ) (T : ℝ) := ⟨s.toNNReal.coe_nonneg, NNReal.coe_le_coe.mpr hs_le⟩
  have hpos : 0 < (⟨(s.toNNReal : ℝ), hmem⟩ : Set.Icc (0 : ℝ) (T : ℝ)).1 := by
    change 0 < (s.toNNReal : ℝ); rw [hcoe]; exact hs.1
  have h := u.sob34 ⟨(s.toNNReal : ℝ), hmem⟩ hpos
  change HasSobolev (3 / 4) _ ∧ (s.toNNReal : ℝ) ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) _ ≤ M_K at h
  simpa only [hcoe] using h

/-- Duhamel advection velocity vector `duhamelAdv` for a path in `KatoBall T M₀ M_K`. -/
def katoDuhamelAdv {ν : ℝ} (hν : 0 < ν) {T : ℝ≥0} {M₀ M_K : ℝ} (hMK : 0 ≤ M_K)
    (u : KatoBall T M₀ M_K) (t : Set.Icc (0 : ℝ) (T : ℝ)) : Velocity :=
  if ht : 0 < t.1 then
    mkVelocity (advDuhamelCoeff ν (extendPath T u.toFun) t.1)
      (by
        have hb := advDuhamelCoeff_sobolev_bound (ν := ν) (γ := 0) (M_K := M_K) (t := t.1)
          hν le_rfl (by norm_num) hMK ht (extendPath_continuous T u.toFun)
          (fun _ hs => katoBall_extendPath_sob34 u t hs)
        simpa only [Real.rpow_zero, one_mul] using hb.1)
      (advDuhamelCoeff_zero_mode ν _ t.1)
      (advDuhamelCoeff_real ν (extendPath_continuous T u.toFun) t.1)
      (advDuhamelCoeff_div ν (extendPath_continuous T u.toFun) t.1)
  else 0

lemma katoDuhamelAdv_apply_coord {ν : ℝ} (hν : 0 < ν) {T : ℝ≥0} {M₀ M_K : ℝ} (hMK : 0 ≤ M_K)
    (u : KatoBall T M₀ M_K) (t : Set.Icc (0 : ℝ) (T : ℝ)) (k : Mode) (j : Fin 2) :
    (katoDuhamelAdv hν hMK u t).val k j = advDuhamelCoeff ν (extendPath T u.toFun) t.1 k j := by
  unfold katoDuhamelAdv
  by_cases ht : 0 < t.1
  · rw [dif_pos ht]; rfl
  · rw [dif_neg ht]
    have ht0 : t.1 = 0 := le_antisymm (le_of_not_gt ht) t.2.1
    rw [ht0]; unfold advDuhamelCoeff; change 0 = ∫ s in (0 : ℝ)..0, _; simp

/-- Explicit constants for Kato fixed point in `L²` (`γ = 0`) and `H^{3/4}` (`γ = 3/4`) and heat smoothing (`s = 3/4`). -/
def katoC0 (ν : ℝ) : ℝ :=
  Real.sqrt (max 1 ((12 / 17 : ℝ) ^ (12 / 17 : ℝ))) * (2 * ν) ^ (-(6 / 17 : ℝ)) *
    (2 ^ ((6 / 17 : ℝ) + (9 / 17 : ℝ) - 1) * (1 / (1 - (6 / 17 : ℝ)) + 1 / (1 - (9 / 17 : ℝ))))

def katoC34 (ν : ℝ) : ℝ :=
  Real.sqrt (max 1 ((21 / 17 : ℝ) ^ (21 / 17 : ℝ))) * (2 * ν) ^ (-(21 / 34 : ℝ)) *
    (2 ^ ((21 / 34 : ℝ) + (9 / 17 : ℝ) - 1) * (1 / (1 - (21 / 34 : ℝ)) + 1 / (1 - (9 / 17 : ℝ))))

def katoCHeat (ν : ℝ) : ℝ :=
  Real.sqrt (max 1 ((9 / 17 : ℝ) ^ (9 / 17 : ℝ))) * (2 * ν) ^ (-(9 / 34 : ℝ))

lemma katoC0_pos {ν : ℝ} (hν : 0 < ν) : 0 < katoC0 ν := by
  unfold katoC0
  have h1 : 0 < Real.sqrt (max 1 ((12 / 17 : ℝ) ^ (12 / 17 : ℝ))) := Real.sqrt_pos.mpr (lt_of_lt_of_le zero_lt_one (le_max_left _ _))
  have h2 : 0 < (2 * ν) ^ (-(6 / 17 : ℝ)) := Real.rpow_pos_of_pos (by positivity) _
  have h3 : 0 < (2 : ℝ) ^ ((6 / 17 : ℝ) + (9 / 17 : ℝ) - 1) := Real.rpow_pos_of_pos (by norm_num) _
  have h4 : 0 < 1 / (1 - (6 / 17 : ℝ)) + 1 / (1 - (9 / 17 : ℝ)) := by norm_num
  positivity

lemma katoC34_pos {ν : ℝ} (hν : 0 < ν) : 0 < katoC34 ν := by
  unfold katoC34
  have h1 : 0 < Real.sqrt (max 1 ((21 / 17 : ℝ) ^ (21 / 17 : ℝ))) := Real.sqrt_pos.mpr (lt_of_lt_of_le zero_lt_one (le_max_left _ _))
  have h2 : 0 < (2 * ν) ^ (-(21 / 34 : ℝ)) := Real.rpow_pos_of_pos (by positivity) _
  have h3 : 0 < (2 : ℝ) ^ ((21 / 34 : ℝ) + (9 / 17 : ℝ) - 1) := Real.rpow_pos_of_pos (by norm_num) _
  have h4 : 0 < 1 / (1 - (21 / 34 : ℝ)) + 1 / (1 - (9 / 17 : ℝ)) := by norm_num
  positivity

lemma katoCHeat_pos {ν : ℝ} (hν : 0 < ν) : 0 < katoCHeat ν := by
  unfold katoCHeat
  have h1 : 0 < Real.sqrt (max 1 ((9 / 17 : ℝ) ^ (9 / 17 : ℝ))) := Real.sqrt_pos.mpr (lt_of_lt_of_le zero_lt_one (le_max_left _ _))
  have h2 : 0 < (2 * ν) ^ (-(9 / 34 : ℝ)) := Real.rpow_pos_of_pos (by positivity) _
  positivity

lemma katoDuhamelAdv_norm_le {ν : ℝ} (hν : 0 < ν) {T : ℝ≥0} {M₀ M_K : ℝ} (hMK : 0 ≤ M_K)
    (u : KatoBall T M₀ M_K) (t : Set.Icc (0 : ℝ) (T : ℝ)) :
    ‖katoDuhamelAdv hν hMK u t‖ ≤ katoC0 ν * (sobolev34Const * M_K ^ 2) * t.1 ^ (2 / 17 : ℝ) := by
  by_cases ht : 0 < t.1
  · have hb := advDuhamelCoeff_sobolev_bound (ν := ν) (γ := 0) (M_K := M_K) (t := t.1)
      hν le_rfl (by norm_num) hMK ht (extendPath_continuous T u.toFun)
      (fun _ hs => katoBall_extendPath_sob34 u t hs)
    have hnorm : ‖katoDuhamelAdv hν hMK u t‖ = Real.sqrt (∑' k, eigenvalue k ^ (0 : ℝ) * ‖advDuhamelCoeff ν (extendPath T u.toFun) t.1 k‖ ^ 2) := by
      rw [← Real.sqrt_sq (norm_nonneg _), vel_norm_sq]
      congr 1; congr 1; ext k
      rw [Real.rpow_zero, one_mul]
      have hval : (katoDuhamelAdv hν hMK u t).val k = advDuhamelCoeff ν (extendPath T u.toFun) t.1 k := by
        ext j; exact katoDuhamelAdv_apply_coord hν hMK u t k j
      rw [hval]
    rw [hnorm]
    have hle := hb.2
    have h1 : ((0 : ℝ) + 1) / (17 / 12 : ℝ) = 12 / 17 := by norm_num
    have h2 : ((0 : ℝ) + 1) / (17 / 6 : ℝ) = 6 / 17 := by norm_num
    have h3 : (1 : ℝ) - 6 / 17 - 9 / 17 = 2 / 17 := by norm_num
    rw [h1, h2, h3] at hle
    unfold katoC0; exact hle
  · unfold katoDuhamelAdv; rw [dif_neg ht, norm_zero]
    have h0 := katoC0_pos hν; have := sobolev34Const_nonneg
    have := Real.rpow_nonneg t.2.1 (2 / 17 : ℝ)
    positivity

lemma katoDuhamelAdv_sob34_le {ν : ℝ} (hν : 0 < ν) {T : ℝ≥0} {M₀ M_K : ℝ} (hMK : 0 ≤ M_K)
    (u : KatoBall T M₀ M_K) (t : Set.Icc (0 : ℝ) (T : ℝ)) (ht : 0 < t.1) :
    HasSobolev (3 / 4) (katoDuhamelAdv hν hMK u t) ∧
    t.1 ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) (katoDuhamelAdv hν hMK u t) ≤
      katoC34 ν * (sobolev34Const * M_K ^ 2) * t.1 ^ (2 / 17 : ℝ) := by
  have hb := advDuhamelCoeff_sobolev_bound (ν := ν) (γ := 3 / 4) (M_K := M_K) (t := t.1)
    hν (by norm_num) (by norm_num) hMK ht (extendPath_continuous T u.toFun)
    (fun _ hs => katoBall_extendPath_sob34 u t hs)
  have hval : ∀ k, (katoDuhamelAdv hν hMK u t).val k = advDuhamelCoeff ν (extendPath T u.toFun) t.1 k := fun k => by
    ext j; exact katoDuhamelAdv_apply_coord hν hMK u t k j
  refine ⟨by unfold HasSobolev; simp_rw [hval]; exact hb.1, ?_⟩
  have hsn : sobolevNorm (3 / 4) (katoDuhamelAdv hν hMK u t) =
      Real.sqrt (∑' k, eigenvalue k ^ (3 / 4 : ℝ) * ‖advDuhamelCoeff ν (extendPath T u.toFun) t.1 k‖ ^ 2) := by
    unfold sobolevNorm sobolevSq; simp_rw [hval]
  rw [hsn]
  have hle := hb.2
  have h1 : ((3 / 4 : ℝ) + 1) / (17 / 12 : ℝ) = 21 / 17 := by norm_num
  have h2 : ((3 / 4 : ℝ) + 1) / (17 / 6 : ℝ) = 21 / 34 := by norm_num
  have h3 : (1 : ℝ) - 21 / 34 - 9 / 17 = -(5 / 34 : ℝ) := by norm_num
  rw [h1, h2, h3] at hle
  have hpow : t.1 ^ (9 / 34 : ℝ) * t.1 ^ (-(5 / 34 : ℝ)) = t.1 ^ (2 / 17 : ℝ) := by
    rw [← Real.rpow_add ht]; norm_num
  calc t.1 ^ (9 / 34 : ℝ) * _
      ≤ t.1 ^ (9 / 34 : ℝ) * (katoC34 ν * (sobolev34Const * M_K ^ 2) * t.1 ^ (-(5 / 34 : ℝ))) :=
        mul_le_mul_of_nonneg_left hle (Real.rpow_nonneg (le_of_lt ht) _)
    _ = katoC34 ν * (sobolev34Const * M_K ^ 2) * (t.1 ^ (9 / 34 : ℝ) * t.1 ^ (-(5 / 34 : ℝ))) := by ring
    _ = katoC34 ν * (sobolev34Const * M_K ^ 2) * t.1 ^ (2 / 17 : ℝ) := by rw [hpow]

lemma katoDuhamelAdv_sub_bounds {ν : ℝ} (hν : 0 < ν) {T : ℝ≥0} {M₀ M_K : ℝ} (hMK : 0 ≤ M_K)
    (u₁ u₂ : KatoBall T M₀ M_K) (t : Set.Icc (0 : ℝ) (T : ℝ)) :
    ‖katoDuhamelAdv hν hMK u₁ t - katoDuhamelAdv hν hMK u₂ t‖ ≤
      katoC0 ν * (2 * sobolev34Const * M_K * dist u₁ u₂) * t.1 ^ (2 / 17 : ℝ) ∧
    (0 < t.1 → t.1 ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) (katoDuhamelAdv hν hMK u₁ t - katoDuhamelAdv hν hMK u₂ t) ≤
      katoC34 ν * (2 * sobolev34Const * M_K * dist u₁ u₂) * t.1 ^ (2 / 17 : ℝ)) := by
  by_cases ht : 0 < t.1
  · have h34_1 : ∀ s ∈ Set.Ioo (0 : ℝ) t.1,
        HasSobolev (3 / 4) (extendPath T u₁.toFun s.toNNReal) ∧
        s ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) (extendPath T u₁.toFun s.toNNReal) ≤ M_K :=
      fun _ hs => katoBall_extendPath_sob34 u₁ t hs
    have h34_2 : ∀ s ∈ Set.Ioo (0 : ℝ) t.1,
        HasSobolev (3 / 4) (extendPath T u₂.toFun s.toNNReal) ∧
        s ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) (extendPath T u₂.toFun s.toNNReal) ≤ M_K :=
      fun _ hs => katoBall_extendPath_sob34 u₂ t hs
    have hdiff : ∀ s ∈ Set.Ioo (0 : ℝ) t.1,
        s ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) (extendPath T u₁.toFun s.toNNReal - extendPath T u₂.toFun s.toNNReal) ≤
          dist u₁ u₂ := fun s hs => by
      have hcoe : (s.toNNReal : ℝ) = s := Real.coe_toNNReal s (le_of_lt hs.1)
      have hs_le : s.toNNReal ≤ T := by
        change (s.toNNReal : ℝ) ≤ (T : ℝ); rw [hcoe]; exact le_trans (le_of_lt hs.2) t.2.2
      rw [extendPath_eq_of_le T u₁.toFun hs_le, extendPath_eq_of_le T u₂.toFun hs_le]
      have hmem : (s.toNNReal : ℝ) ∈ Set.Icc (0 : ℝ) (T : ℝ) := ⟨s.toNNReal.coe_nonneg, NNReal.coe_le_coe.mpr hs_le⟩
      have hpos : 0 < (⟨(s.toNNReal : ℝ), hmem⟩ : Set.Icc (0 : ℝ) (T : ℝ)).1 := by
        change 0 < (s.toNNReal : ℝ); rw [hcoe]; exact hs.1
      have h := katoBall_dist_sob_le u₁ u₂ ⟨(s.toNNReal : ℝ), hmem⟩ hpos
      change (s.toNNReal : ℝ) ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) _ ≤ dist u₁ u₂ at h
      simpa only [hcoe] using h
    have hval : ∀ k, (katoDuhamelAdv hν hMK u₁ t - katoDuhamelAdv hν hMK u₂ t).val k =
        advDuhamelCoeff ν (extendPath T u₁.toFun) t.1 k - advDuhamelCoeff ν (extendPath T u₂.toFun) t.1 k := fun k => by
      ext j
      change (katoDuhamelAdv hν hMK u₁ t).val k j - (katoDuhamelAdv hν hMK u₂ t).val k j = _
      rw [katoDuhamelAdv_apply_coord, katoDuhamelAdv_apply_coord]; rfl
    refine ⟨?_, fun _ => ?_⟩
    · have hb0 := advDuhamelCoeff_sub_sobolev_bound (ν := ν) (γ := 0) (M_K := M_K) (D_K := dist u₁ u₂) (t := t.1)
        hν le_rfl (by norm_num) hMK dist_nonneg ht (extendPath_continuous T u₁.toFun) (extendPath_continuous T u₂.toFun)
        h34_1 h34_2 hdiff
      have hnorm : ‖katoDuhamelAdv hν hMK u₁ t - katoDuhamelAdv hν hMK u₂ t‖ =
          Real.sqrt (∑' k, eigenvalue k ^ (0 : ℝ) *
            ‖advDuhamelCoeff ν (extendPath T u₁.toFun) t.1 k - advDuhamelCoeff ν (extendPath T u₂.toFun) t.1 k‖ ^ 2) := by
        rw [← Real.sqrt_sq (norm_nonneg _), vel_norm_sq]
        congr 1; congr 1; ext k; rw [Real.rpow_zero, one_mul, hval]
      rw [hnorm]
      have hle := hb0.2
      rw [show ((0 : ℝ) + 1) / (17 / 12 : ℝ) = 12 / 17 by norm_num,
        show ((0 : ℝ) + 1) / (17 / 6 : ℝ) = 6 / 17 by norm_num,
        show (1 : ℝ) - 6 / 17 - 9 / 17 = 2 / 17 by norm_num] at hle
      unfold katoC0; exact hle
    · have hb34 := advDuhamelCoeff_sub_sobolev_bound (ν := ν) (γ := 3 / 4) (M_K := M_K) (D_K := dist u₁ u₂) (t := t.1)
        hν (by norm_num) (by norm_num) hMK dist_nonneg ht (extendPath_continuous T u₁.toFun) (extendPath_continuous T u₂.toFun)
        h34_1 h34_2 hdiff
      have hsn : sobolevNorm (3 / 4) (katoDuhamelAdv hν hMK u₁ t - katoDuhamelAdv hν hMK u₂ t) =
          Real.sqrt (∑' k, eigenvalue k ^ (3 / 4 : ℝ) *
            ‖advDuhamelCoeff ν (extendPath T u₁.toFun) t.1 k - advDuhamelCoeff ν (extendPath T u₂.toFun) t.1 k‖ ^ 2) := by
        unfold sobolevNorm sobolevSq; simp_rw [hval]
      rw [hsn]
      have hle := hb34.2
      rw [show ((3 / 4 : ℝ) + 1) / (17 / 12 : ℝ) = 21 / 17 by norm_num,
        show ((3 / 4 : ℝ) + 1) / (17 / 6 : ℝ) = 21 / 34 by norm_num,
        show (1 : ℝ) - 21 / 34 - 9 / 17 = -(5 / 34 : ℝ) by norm_num] at hle
      have hpow : t.1 ^ (9 / 34 : ℝ) * t.1 ^ (-(5 / 34 : ℝ)) = t.1 ^ (2 / 17 : ℝ) := by
        rw [← Real.rpow_add ht]; norm_num
      calc t.1 ^ (9 / 34 : ℝ) * _
          ≤ t.1 ^ (9 / 34 : ℝ) * (katoC34 ν * (2 * sobolev34Const * M_K * dist u₁ u₂) * t.1 ^ (-(5 / 34 : ℝ))) :=
            mul_le_mul_of_nonneg_left hle (Real.rpow_nonneg (le_of_lt ht) _)
        _ = katoC34 ν * (2 * sobolev34Const * M_K * dist u₁ u₂) * (t.1 ^ (9 / 34 : ℝ) * t.1 ^ (-(5 / 34 : ℝ))) := by ring
        _ = katoC34 ν * (2 * sobolev34Const * M_K * dist u₁ u₂) * t.1 ^ (2 / 17 : ℝ) := by rw [hpow]
  · refine ⟨?_, fun hpos => (ht hpos).elim⟩
    unfold katoDuhamelAdv; rw [dif_neg ht, dif_neg ht, sub_self, norm_zero]
    have := katoC0_pos hν; have := sobolev34Const_nonneg; have := dist_nonneg (x := u₁) (y := u₂)
    have := Real.rpow_nonneg t.2.1 (2 / 17 : ℝ)
    positivity

lemma katoDuhamelAdv_continuous {ν : ℝ} (hν : 0 < ν) {T : ℝ≥0} {M₀ M_K : ℝ} (hMK : 0 ≤ M_K)
    (u : KatoBall T M₀ M_K) :
    Continuous (katoDuhamelAdv hν hMK u) := by
  rw [continuous_iff_continuousAt]
  intro t₀
  by_cases ht₀ : 0 < t₀.1
  · -- On a neighborhood `[t₀/2, T]`, we have coordinatewise continuity + uniform `H^{3/4}` bound!
    let U : Set (Set.Icc (0 : ℝ) (T : ℝ)) := {t | t₀.1 / 2 < t.1}
    have hU_open : IsOpen U := isOpen_lt continuous_const continuous_subtype_val
    have ht₀_mem : t₀ ∈ U := by change t₀.1 / 2 < t₀.1; linarith
    have hcont_U : ContinuousOn (katoDuhamelAdv hν hMK u) U := by
      have hcoord_cont : ∀ k j, Continuous (fun t : Set.Icc (0 : ℝ) (T : ℝ) => (katoDuhamelAdv hν hMK u t).val k j) := by
        intro k j
        have heq : (fun t : Set.Icc (0 : ℝ) (T : ℝ) => (katoDuhamelAdv hν hMK u t).val k j) =
            fun t => (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * t.1) : ℂ) *
              ∫ s in (0 : ℝ)..t.1, (Real.exp (ν * eigenvalue k ^ (17 / 12 : ℝ) * s) : ℂ) *
                advection (extendPath T u.toFun s.toNNReal) k j := by
          ext t
          rw [katoDuhamelAdv_apply_coord]; unfold advDuhamelCoeff
          change (∫ s in (0 : ℝ)..t.1, _) = _
          rw [← intervalIntegral.integral_const_mul]
          refine intervalIntegral.integral_congr fun s _ => ?_
          rw [← mul_assoc, ← Complex.ofReal_mul, ← Real.exp_add]
          congr 2; ring
        rw [heq]
        have h1 : Continuous (fun t : Set.Icc (0 : ℝ) (T : ℝ) =>
            (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * t.1) : ℂ)) :=
          Complex.continuous_ofReal.comp (Real.continuous_exp.comp (continuous_const.mul continuous_subtype_val))
        have hinner_c : Continuous (fun s : ℝ =>
            (Real.exp (ν * eigenvalue k ^ (17 / 12 : ℝ) * s) : ℂ) *
              advection (extendPath T u.toFun s.toNNReal) k j) :=
          (Complex.continuous_ofReal.comp (Real.continuous_exp.comp (continuous_const.mul continuous_id))).mul
            ((continuous_advection_coord k j).comp ((extendPath_continuous T u.toFun).comp continuous_real_toNNReal))
        have h2 : Continuous (fun t : ℝ => ∫ s in (0 : ℝ)..t,
            (Real.exp (ν * eigenvalue k ^ (17 / 12 : ℝ) * s) : ℂ) *
              advection (extendPath T u.toFun s.toNNReal) k j) :=
          intervalIntegral.continuous_primitive (fun a b => hinner_c.intervalIntegrable a b) 0
        exact h1.mul (h2.comp continuous_subtype_val)
      -- Clamp `r : ℝ≥0` into `[t₀/2, T] ⊆ [0, T]` to invoke `continuous_of_mode_continuous_and_sobolev_bdd`
      have ht₀_half_le : t₀.1 / 2 ≤ (T : ℝ) := by linarith [t₀.2.2]
      let clampU : ℝ≥0 → Set.Icc (0 : ℝ) (T : ℝ) := fun r =>
        ⟨max (t₀.1 / 2) (min (T : ℝ) (r : ℝ)),
          ⟨le_trans (by linarith) (le_max_left _ _), max_le ht₀_half_le (min_le_left _ _)⟩⟩
      have hclamp_cont : Continuous clampU :=
        Continuous.subtype_mk (continuous_const.max (continuous_const.min NNReal.continuous_coe)) _
      let v : ℝ≥0 → Velocity := fun r => katoDuhamelAdv hν hMK u (clampU r)
      have hv_cont : Continuous v := by
        refine continuous_of_mode_continuous_and_sobolev_bdd (s := 3 / 4) (by norm_num)
          (fun k j => (hcoord_cont k j).comp hclamp_cont) (fun _ => ?_)
        set M_bd := katoC34 ν * (sobolev34Const * M_K ^ 2) * (T : ℝ) ^ (2 / 17 : ℝ) / (t₀.1 / 2) ^ (9 / 34 : ℝ)
        refine ⟨M_bd ^ 2, fun r _ => ?_⟩
        have hr_ge : t₀.1 / 2 ≤ (clampU r).1 := le_max_left _ _
        have hr_pos : 0 < (clampU r).1 := lt_of_lt_of_le (by linarith) hr_ge
        have h34 := katoDuhamelAdv_sob34_le hν hMK u (clampU r) hr_pos
        refine ⟨h34.1, ?_⟩
        have hpow_le : (t₀.1 / 2) ^ (9 / 34 : ℝ) ≤ (clampU r).1 ^ (9 / 34 : ℝ) :=
          Real.rpow_le_rpow (by linarith) hr_ge (by norm_num)
        have hT_le : (clampU r).1 ^ (2 / 17 : ℝ) ≤ (T : ℝ) ^ (2 / 17 : ℝ) :=
          Real.rpow_le_rpow (clampU r).2.1 (clampU r).2.2 (by norm_num)
        have hden_pos : 0 < (t₀.1 / 2) ^ (9 / 34 : ℝ) := Real.rpow_pos_of_pos (by linarith) _
        have hsn_le : sobolevNorm (3 / 4) (v r) ≤ M_bd := by
          dsimp only [M_bd, v]
          rw [le_div_iff₀' hden_pos]
          calc (t₀.1 / 2) ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) (katoDuhamelAdv hν hMK u (clampU r))
              ≤ (clampU r).1 ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) (katoDuhamelAdv hν hMK u (clampU r)) :=
                mul_le_mul_of_nonneg_right hpow_le (sobolevNorm_nonneg _ _)
            _ ≤ katoC34 ν * (sobolev34Const * M_K ^ 2) * (clampU r).1 ^ (2 / 17 : ℝ) := h34.2
            _ ≤ katoC34 ν * (sobolev34Const * M_K ^ 2) * (T : ℝ) ^ (2 / 17 : ℝ) :=
                mul_le_mul_of_nonneg_left hT_le (mul_nonneg (le_of_lt (katoC34_pos hν))
                  (mul_nonneg sobolev34Const_nonneg (sq_nonneg M_K)))
        rw [← sobolevNorm_sq]
        exact pow_le_pow_left₀ (sobolevNorm_nonneg _ _) hsn_le 2
      have hcont_v : ContinuousOn (fun t : Set.Icc (0 : ℝ) (T : ℝ) => v t.1.toNNReal) U :=
        (hv_cont.comp (continuous_real_toNNReal.comp continuous_subtype_val)).continuousOn
      refine hcont_v.congr fun t ht => ?_
      have hcl : clampU t.1.toNNReal = t := by
        apply Subtype.ext
        change max (t₀.1 / 2) (min (T : ℝ) (t.1.toNNReal : ℝ)) = t.1
        rw [Real.coe_toNNReal t.1 t.2.1, min_eq_right t.2.2, max_eq_right (le_of_lt ht)]
      change katoDuhamelAdv hν hMK u t = katoDuhamelAdv hν hMK u (clampU t.1.toNNReal)
      rw [hcl]
    exact hcont_U.continuousAt (hU_open.mem_nhds ht₀_mem)
  · -- At `t₀ = 0`, `‖katoDuhamelAdv u t‖ ≤ C * t^{2/17} → 0 = katoDuhamelAdv u t₀`!
    have ht₀_zero : t₀.1 = 0 := le_antisymm (le_of_not_gt ht₀) t₀.2.1
    have hval0 : katoDuhamelAdv hν hMK u t₀ = 0 := by unfold katoDuhamelAdv; rw [dif_neg ht₀]
    rw [ContinuousAt, hval0, Metric.tendsto_nhds]
    intro ε hε
    set C := katoC0 ν * (sobolev34Const * M_K ^ 2) + 1
    have hC_pos : 0 < C := by
      have := katoC0_pos hν; have := sobolev34Const_nonneg; positivity
    have htend : Tendsto (fun t : Set.Icc (0 : ℝ) (T : ℝ) => C * t.1 ^ (2 / 17 : ℝ)) (𝓝 t₀) (𝓝 0) := by
      have h1 : Continuous (fun t : Set.Icc (0 : ℝ) (T : ℝ) => C * t.1 ^ (2 / 17 : ℝ)) :=
        continuous_const.mul ((Real.continuous_rpow_const (by norm_num : (0 : ℝ) ≤ 2 / 17)).comp continuous_subtype_val)
      have h2 := h1.tendsto t₀
      rw [ht₀_zero, Real.zero_rpow (by norm_num), mul_zero] at h2
      exact h2
    filter_upwards [htend.eventually (gt_mem_nhds hε)] with t ht_lt
    rw [dist_zero_right]
    have hle := katoDuhamelAdv_norm_le hν hMK u t
    have hC_le : katoC0 ν * (sobolev34Const * M_K ^ 2) * t.1 ^ (2 / 17 : ℝ) ≤ C * t.1 ^ (2 / 17 : ℝ) :=
      mul_le_mul_of_nonneg_right (by dsimp only [C]; linarith) (Real.rpow_nonneg t.2.1 _)
    linarith

/-- Uniform Kato ball parameters `(M₀, M_K)` for initial radius `R_in ≥ 0`, and generic step time `katoTimeOf`. -/
def katoM0 (ν : ℝ) (f : Velocity) (R_in : ℝ) : ℝ :=
  2 * (R_in + ‖f‖ / ν + 1)

def katoMK (ν : ℝ) (f : Velocity) (R_in : ℝ) : ℝ :=
  2 * (katoCHeat ν * R_in + ‖f‖ / ν + 1)

def katoTimeOf {ν : ℝ} (hν : 0 < ν) (M_K : ℝ) : ℝ≥0 :=
  let C_big := max (katoC0 ν) (katoC34 ν)
  let denom := 4 * C_big * (sobolev34Const + 1) * (max M_K 1 + 1) ^ 2 + 1
  ⟨min (min 1 (1 / ν)) ((1 / (2 * denom)) ^ (17 / 2 : ℝ)), by
    have h1 : 0 ≤ min 1 (1 / ν) := le_min zero_le_one (div_nonneg zero_le_one (le_of_lt hν))
    have hC_pos : 0 < C_big := lt_of_lt_of_le (katoC0_pos hν) (le_max_left _ _)
    have hden_pos : 0 < denom := by dsimp only [denom]; have := sobolev34Const_nonneg; positivity
    exact le_min h1 (Real.rpow_nonneg (div_nonneg zero_le_one (by positivity)) _)⟩

lemma katoM0_ge_two {ν : ℝ} (hν : 0 < ν) (f : Velocity) {R_in : ℝ} (hR : 0 ≤ R_in) :
    2 ≤ katoM0 ν f R_in := by
  unfold katoM0
  have : 0 ≤ ‖f‖ / ν := by positivity
  linarith

lemma katoMK_ge_two {ν : ℝ} (hν : 0 < ν) (f : Velocity) {R_in : ℝ} (hR : 0 ≤ R_in) :
    2 ≤ katoMK ν f R_in := by
  unfold katoMK; have := katoCHeat_pos hν
  have : 0 ≤ katoCHeat ν * R_in := by positivity
  have : 0 ≤ ‖f‖ / ν := by positivity
  linarith

lemma katoTimeOf_pos {ν : ℝ} (hν : 0 < ν) (M_K : ℝ) : 0 < (katoTimeOf hν M_K : ℝ) := by
  unfold katoTimeOf; dsimp only [Subtype.coe_mk]
  have hC_pos : 0 < max (katoC0 ν) (katoC34 ν) := lt_of_lt_of_le (katoC0_pos hν) (le_max_left _ _)
  have hden_pos : 0 < 4 * max (katoC0 ν) (katoC34 ν) * (sobolev34Const + 1) * (max M_K 1 + 1) ^ 2 + 1 := by
    have := sobolev34Const_nonneg; positivity
  exact lt_min (lt_min zero_lt_one (div_pos zero_lt_one hν))
    (Real.rpow_pos_of_pos (div_pos zero_lt_one (by positivity)) _)

lemma katoTimeOf_le_one {ν : ℝ} (hν : 0 < ν) (M_K : ℝ) : (katoTimeOf hν M_K : ℝ) ≤ 1 :=
  le_trans (min_le_left _ _) (min_le_left _ _)

lemma katoTimeOf_le_inv_nu {ν : ℝ} (hν : 0 < ν) (M_K : ℝ) : (katoTimeOf hν M_K : ℝ) ≤ 1 / ν :=
  le_trans (min_le_left _ _) (min_le_right _ _)

lemma katoTimeOf_bounds {ν : ℝ} (hν : 0 < ν) {M_K : ℝ} (hMK : 0 ≤ M_K)
    {T : ℝ≥0} (hT_le : T ≤ katoTimeOf hν M_K) :
    katoC0 ν * (sobolev34Const * M_K ^ 2) * (T : ℝ) ^ (2 / 17 : ℝ) ≤ 1 / 2 ∧
    katoC34 ν * (sobolev34Const * M_K ^ 2) * (T : ℝ) ^ (2 / 17 : ℝ) ≤ 1 / 2 ∧
    katoC0 ν * (2 * sobolev34Const * M_K) * (T : ℝ) ^ (2 / 17 : ℝ) ≤ 1 / 2 ∧
    katoC34 ν * (2 * sobolev34Const * M_K) * (T : ℝ) ^ (2 / 17 : ℝ) ≤ 1 / 2 := by
  set C_big := max (katoC0 ν) (katoC34 ν)
  set denom := 4 * C_big * (sobolev34Const + 1) * (max M_K 1 + 1) ^ 2 + 1
  have hC_pos : 0 < C_big := lt_of_lt_of_le (katoC0_pos hν) (le_max_left _ _)
  have hden_pos : 0 < denom := by dsimp only [denom]; have := sobolev34Const_nonneg; positivity
  have hT_pow : (T : ℝ) ^ (2 / 17 : ℝ) ≤ 1 / (2 * denom) := by
    have hT1 : (T : ℝ) ≤ (1 / (2 * denom)) ^ (17 / 2 : ℝ) :=
      le_trans (NNReal.coe_le_coe.mpr hT_le) (min_le_right _ _)
    calc (T : ℝ) ^ (2 / 17 : ℝ)
        ≤ ((1 / (2 * denom)) ^ (17 / 2 : ℝ)) ^ (2 / 17 : ℝ) :=
          Real.rpow_le_rpow T.coe_nonneg hT1 (by norm_num)
      _ = 1 / (2 * denom) := by rw [← Real.rpow_mul (by positivity)]; norm_num
  have hM1 : M_K ≤ max M_K 1 := le_max_left _ _
  have hM1_ge1 : 1 ≤ max M_K 1 := le_max_right _ _
  have hsq : M_K ^ 2 ≤ (max M_K 1 + 1) ^ 2 := pow_le_pow_left₀ hMK (by linarith) 2
  have h2M : 2 * M_K ≤ 4 * (max M_K 1 + 1) ^ 2 := by nlinarith
  have hsob : sobolev34Const ≤ sobolev34Const + 1 := by linarith
  have hden_nn : 0 ≤ (1 / (2 * denom)) := by positivity
  have hprod_le : ∀ C : ℝ, 0 ≤ C → C ≤ C_big → ∀ X : ℝ, 0 ≤ X → X ≤ 4 * (max M_K 1 + 1) ^ 2 →
      C * (sobolev34Const * X) * (T : ℝ) ^ (2 / 17 : ℝ) ≤ 1 / 2 := by
    intro C hC_nn hC_le X hX_nn hX_le
    have h1 : C * (sobolev34Const * X) ≤ denom := by
      have hsub : C * (sobolev34Const * X) ≤ C_big * ((sobolev34Const + 1) * (4 * (max M_K 1 + 1) ^ 2)) :=
        mul_le_mul hC_le (mul_le_mul hsob hX_le hX_nn (by have := sobolev34Const_nonneg; positivity))
          (mul_nonneg sobolev34Const_nonneg hX_nn) (le_of_lt hC_pos)
      dsimp only [denom]; linarith
    calc C * (sobolev34Const * X) * (T : ℝ) ^ (2 / 17 : ℝ)
        ≤ denom * (1 / (2 * denom)) := mul_le_mul h1 hT_pow (Real.rpow_nonneg T.coe_nonneg _) (le_of_lt hden_pos)
      _ = 1 / 2 := by field_simp
  refine ⟨?_, ?_, ?_, ?_⟩
  · exact hprod_le (katoC0 ν) (le_of_lt (katoC0_pos hν)) (le_max_left _ _) (M_K ^ 2) (sq_nonneg _) (by nlinarith)
  · exact hprod_le (katoC34 ν) (le_of_lt (katoC34_pos hν)) (le_max_right _ _) (M_K ^ 2) (sq_nonneg _) (by nlinarith)
  · have := hprod_le (katoC0 ν) (le_of_lt (katoC0_pos hν)) (le_max_left _ _) (2 * M_K) (by positivity) h2M
    convert this using 1; ring
  · have := hprod_le (katoC34 ν) (le_of_lt (katoC34_pos hν)) (le_max_right _ _) (2 * M_K) (by positivity) h2M
    convert this using 1; ring

/-- Linear part `heatSemigroup t u₀ + duhamelForce f t` bounds in `L²` and `t^{9/34} H^{3/4}`! -/
lemma kato_linear_bounds {ν : ℝ} (hν : 0 < ν) (f u₀ : Velocity)
    {t : ℝ≥0} (ht1 : (t : ℝ) ≤ 1) (htν : (t : ℝ) ≤ 1 / ν) :
    ‖heatSemigroup ν (17 / 12) (le_of_lt hν) t u₀ + duhamelForce ν (17 / 12) hν (by norm_num) f t‖ ≤
      ‖u₀‖ + ‖f‖ / ν ∧
    (0 < (t : ℝ) →
      HasSobolev (3 / 4) (heatSemigroup ν (17 / 12) (le_of_lt hν) t u₀ + duhamelForce ν (17 / 12) hν (by norm_num) f t) ∧
      (t : ℝ) ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4)
        (heatSemigroup ν (17 / 12) (le_of_lt hν) t u₀ + duhamelForce ν (17 / 12) hν (by norm_num) f t) ≤
        katoCHeat ν * ‖u₀‖ + ‖f‖ / ν) := by
  refine ⟨?_, fun ht_pos => ?_⟩
  · have h1 := heatSemigroup_norm_le ν (17 / 12) (le_of_lt hν) t u₀
    have h2 := duhamelForce_norm_le (ν := ν) (β := 17 / 12) hν (by norm_num) f t
    have h2' : (t : ℝ) * ‖f‖ ≤ ‖f‖ / ν := by
      calc (t : ℝ) * ‖f‖ ≤ (1 / ν) * ‖f‖ := mul_le_mul_of_nonneg_right htν (norm_nonneg f)
        _ = ‖f‖ / ν := by ring
    exact le_trans (norm_add_le _ _) (by linarith)
  · have hh := heatSemigroup_sobolev (ν := ν) (β := 17 / 12) (s := 3 / 4) hν (by norm_num) (by norm_num) ht_pos u₀
    have hf0 : HasSobolev 0 f := by
      unfold HasSobolev; simp_rw [Real.rpow_zero, one_mul]; exact vel_summable_norm_sq f
    have hforce := duhamelForce_sobolev (ν := ν) (β := 17 / 12) (s := 0) hν (by norm_num) hf0 t
    have hforce34 : HasSobolev (3 / 4) (duhamelForce ν (17 / 12) hν (by norm_num) f t) :=
      hasSobolev_mono (by norm_num : (3 / 4 : ℝ) ≤ 0 + 2 * (17 / 12)) hforce.1
    refine ⟨(hasSobolev_add hh.1 hforce34).1, ?_⟩
    have hheat_bd : (t : ℝ) ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) (heatSemigroup ν (17 / 12) (le_of_lt hν) t u₀) ≤
        katoCHeat ν * ‖u₀‖ := by
      have h1 := hh.2
      have hexp1 : (3 / 4 : ℝ) / (17 / 12 : ℝ) = 9 / 17 := by norm_num
      have hexp2 : -(3 / 4 : ℝ) / (2 * (17 / 12 : ℝ)) = -(9 / 34 : ℝ) := by norm_num
      rw [hexp1, hexp2, Real.mul_rpow (by positivity : (0 : ℝ) ≤ 2 * ν) (le_of_lt ht_pos)] at h1
      have hcan : (t : ℝ) ^ (9 / 34 : ℝ) * (t : ℝ) ^ (-(9 / 34 : ℝ)) = 1 := by
        rw [← Real.rpow_add ht_pos, add_neg_cancel, Real.rpow_zero]
      calc (t : ℝ) ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) (heatSemigroup ν (17 / 12) (le_of_lt hν) t u₀)
          ≤ (t : ℝ) ^ (9 / 34 : ℝ) * (Real.sqrt (max 1 ((9 / 17 : ℝ) ^ (9 / 17 : ℝ))) *
              ((2 * ν) ^ (-(9 / 34 : ℝ)) * (t : ℝ) ^ (-(9 / 34 : ℝ))) * ‖u₀‖) :=
            mul_le_mul_of_nonneg_left h1 (Real.rpow_nonneg (le_of_lt ht_pos) _)
        _ = (Real.sqrt (max 1 ((9 / 17 : ℝ) ^ (9 / 17 : ℝ))) * (2 * ν) ^ (-(9 / 34 : ℝ))) *
              ((t : ℝ) ^ (9 / 34 : ℝ) * (t : ℝ) ^ (-(9 / 34 : ℝ))) * ‖u₀‖ := by ring
        _ = katoCHeat ν * ‖u₀‖ := by rw [hcan, mul_one]; rfl
    have hforce_bd : (t : ℝ) ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) (duhamelForce ν (17 / 12) hν (by norm_num) f t) ≤
        ‖f‖ / ν := by
      have ht_pow1 : (t : ℝ) ^ (9 / 34 : ℝ) ≤ 1 := by
        calc (t : ℝ) ^ (9 / 34 : ℝ) ≤ (1 : ℝ) ^ (9 / 34 : ℝ) := Real.rpow_le_rpow (le_of_lt ht_pos) ht1 (by norm_num)
          _ = 1 := Real.one_rpow _
      have hf_norm0 : sobolevNorm 0 f = ‖f‖ := by
        unfold sobolevNorm sobolevSq; simp_rw [Real.rpow_zero, one_mul]; rw [← vel_norm_sq, Real.sqrt_sq (norm_nonneg _)]
      have hforce_sn : sobolevNorm (0 + 2 * (17 / 12)) (duhamelForce ν (17 / 12) hν (by norm_num) f t) ≤ sobolevNorm 0 f / ν := by
        unfold sobolevNorm
        calc Real.sqrt (sobolevSq (0 + 2 * (17 / 12)) _)
            ≤ Real.sqrt (1 / ν ^ 2 * sobolevSq 0 f) := Real.sqrt_le_sqrt hforce.2
          _ = Real.sqrt (1 / ν ^ 2) * Real.sqrt (sobolevSq 0 f) := Real.sqrt_mul (by positivity) _
          _ = (1 / ν) * Real.sqrt (sobolevSq 0 f) := by rw [one_div, Real.sqrt_inv, Real.sqrt_sq (le_of_lt hν), one_div]
          _ = Real.sqrt (sobolevSq 0 f) / ν := by ring
      have hsn : sobolevNorm (3 / 4) (duhamelForce ν (17 / 12) hν (by norm_num) f t) ≤ ‖f‖ / ν := by
        calc _ ≤ sobolevNorm (0 + 2 * (17 / 12)) (duhamelForce ν (17 / 12) hν (by norm_num) f t) :=
              sobolevNorm_mono (by norm_num) hforce.1
          _ ≤ sobolevNorm 0 f / ν := hforce_sn
          _ = ‖f‖ / ν := by rw [hf_norm0]
      calc (t : ℝ) ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) (duhamelForce ν (17 / 12) hν (by norm_num) f t)
          ≤ 1 * (‖f‖ / ν) := mul_le_mul ht_pow1 hsn (sobolevNorm_nonneg _ _) zero_le_one
        _ = ‖f‖ / ν := one_mul _
    have htri := sobolevNorm_add_le hh.1 hforce34
    calc (t : ℝ) ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) _
        ≤ (t : ℝ) ^ (9 / 34 : ℝ) * (sobolevNorm (3 / 4) (heatSemigroup ν (17 / 12) (le_of_lt hν) t u₀) +
            sobolevNorm (3 / 4) (duhamelForce ν (17 / 12) hν (by norm_num) f t)) :=
          mul_le_mul_of_nonneg_left htri (Real.rpow_nonneg (le_of_lt ht_pos) _)
      _ = (t : ℝ) ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) (heatSemigroup ν (17 / 12) (le_of_lt hν) t u₀) +
          (t : ℝ) ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) (duhamelForce ν (17 / 12) hν (by norm_num) f t) := by ring
      _ ≤ katoCHeat ν * ‖u₀‖ + ‖f‖ / ν := add_le_add hheat_bd hforce_bd

/-- Duhamel fixed-point operator `katoOp` on `KatoBall T M₀ M_K` whenever `M₀, M_K` dominate the linear part and `T ≤ katoTimeOf hν M_K`. -/
def katoOp {ν : ℝ} (hν : 0 < ν) (f u₀ : Velocity) {M₀ M_K : ℝ} {T : ℝ≥0}
    (hM0 : ‖u₀‖ + ‖f‖ / ν + 1 / 2 ≤ M₀)
    (hMK : katoCHeat ν * ‖u₀‖ + ‖f‖ / ν + 1 / 2 ≤ M_K)
    (hT_le : T ≤ katoTimeOf hν M_K)
    (u : KatoBall T M₀ M_K) : KatoBall T M₀ M_K :=
  have hMK_nn : 0 ≤ M_K := by
    have := katoCHeat_pos hν
    have : 0 ≤ katoCHeat ν * ‖u₀‖ := by positivity
    have : 0 ≤ ‖f‖ / ν := by positivity
    linarith
  have hT1 : (T : ℝ) ≤ 1 := le_trans (NNReal.coe_le_coe.mpr hT_le) (katoTimeOf_le_one hν M_K)
  have hTν : (T : ℝ) ≤ 1 / ν := le_trans (NNReal.coe_le_coe.mpr hT_le) (katoTimeOf_le_inv_nu hν M_K)
  { toFun :=
      ⟨fun t => heatSemigroup ν (17 / 12) (le_of_lt hν) t.1.toNNReal u₀ +
          duhamelForce ν (17 / 12) hν (by norm_num) f t.1.toNNReal -
          katoDuhamelAdv hν hMK_nn u t,
        by
          have hto : Continuous (fun t : Set.Icc (0 : ℝ) (T : ℝ) => t.1.toNNReal) :=
            continuous_real_toNNReal.comp continuous_subtype_val
          have h1 : Continuous (fun t : Set.Icc (0 : ℝ) (T : ℝ) =>
              heatSemigroup ν (17 / 12) (le_of_lt hν) t.1.toNNReal u₀) :=
            (heatSemigroup_continuous ν (17 / 12) (le_of_lt hν)).comp (hto.prodMk continuous_const)
          have h2 : Continuous (fun t : Set.Icc (0 : ℝ) (T : ℝ) =>
              duhamelForce ν (17 / 12) hν (by norm_num) f t.1.toNNReal) :=
            (duhamelForce_continuous hν (by norm_num) f).comp hto
          have h3 : Continuous (katoDuhamelAdv hν hMK_nn u) := katoDuhamelAdv_continuous hν hMK_nn u
          exact (h1.add h2).sub h3⟩
    norm_le := fun t => by
      dsimp only [ContinuousMap.coe_mk]
      have ht_coe : (t.1.toNNReal : ℝ) = t.1 := Real.coe_toNNReal t.1 t.2.1
      have hlin := (kato_linear_bounds hν f u₀ (t := t.1.toNNReal)
        (by rw [ht_coe]; exact le_trans t.2.2 hT1) (by rw [ht_coe]; exact le_trans t.2.2 hTν)).1
      have hadv := katoDuhamelAdv_norm_le hν hMK_nn u t
      have ht_pow : t.1 ^ (2 / 17 : ℝ) ≤ (T : ℝ) ^ (2 / 17 : ℝ) := Real.rpow_le_rpow t.2.1 t.2.2 (by norm_num)
      have hb := (katoTimeOf_bounds hν hMK_nn hT_le).1
      have hadv2 : ‖katoDuhamelAdv hν hMK_nn u t‖ ≤ 1 / 2 := by
        calc ‖katoDuhamelAdv hν hMK_nn u t‖
            ≤ katoC0 ν * (sobolev34Const * M_K ^ 2) * t.1 ^ (2 / 17 : ℝ) := hadv
          _ ≤ katoC0 ν * (sobolev34Const * M_K ^ 2) * (T : ℝ) ^ (2 / 17 : ℝ) :=
              mul_le_mul_of_nonneg_left ht_pow (mul_nonneg (le_of_lt (katoC0_pos hν))
                (mul_nonneg sobolev34Const_nonneg (sq_nonneg M_K)))
          _ ≤ 1 / 2 := hb
      exact le_trans (norm_sub_le _ _) (by linarith)
    sob34 := fun t ht => by
      dsimp only [ContinuousMap.coe_mk]
      have ht_coe : (t.1.toNNReal : ℝ) = t.1 := Real.coe_toNNReal t.1 t.2.1
      have hlin := (kato_linear_bounds hν f u₀ (t := t.1.toNNReal)
        (by rw [ht_coe]; exact le_trans t.2.2 hT1) (by rw [ht_coe]; exact le_trans t.2.2 hTν)).2 (by rw [ht_coe]; exact ht)
      rw [ht_coe] at hlin
      have hadv := katoDuhamelAdv_sob34_le hν hMK_nn u t ht
      refine ⟨(hasSobolev_sub hlin.1 hadv.1).1, ?_⟩
      have ht_pow : t.1 ^ (2 / 17 : ℝ) ≤ (T : ℝ) ^ (2 / 17 : ℝ) := Real.rpow_le_rpow t.2.1 t.2.2 (by norm_num)
      have hb := (katoTimeOf_bounds hν hMK_nn hT_le).2.1
      have hadv2 : t.1 ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) (katoDuhamelAdv hν hMK_nn u t) ≤ 1 / 2 := by
        calc _ ≤ katoC34 ν * (sobolev34Const * M_K ^ 2) * t.1 ^ (2 / 17 : ℝ) := hadv.2
          _ ≤ katoC34 ν * (sobolev34Const * M_K ^ 2) * (T : ℝ) ^ (2 / 17 : ℝ) :=
              mul_le_mul_of_nonneg_left ht_pow (mul_nonneg (le_of_lt (katoC34_pos hν))
                (mul_nonneg sobolev34Const_nonneg (sq_nonneg M_K)))
          _ ≤ 1 / 2 := hb
      have htri := sobolevNorm_sub_le hlin.1 hadv.1
      calc t.1 ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) _
          ≤ t.1 ^ (9 / 34 : ℝ) * (sobolevNorm (3 / 4) _ + sobolevNorm (3 / 4) (katoDuhamelAdv hν hMK_nn u t)) :=
            mul_le_mul_of_nonneg_left htri (Real.rpow_nonneg (le_of_lt ht) _)
        _ = t.1 ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) _ +
            t.1 ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) (katoDuhamelAdv hν hMK_nn u t) := by ring
        _ ≤ (katoCHeat ν * ‖u₀‖ + ‖f‖ / ν) + 1 / 2 := add_le_add hlin.2 hadv2
        _ ≤ M_K := hMK }

lemma katoOp_contracting {ν : ℝ} (hν : 0 < ν) (f u₀ : Velocity) {M₀ M_K : ℝ} {T : ℝ≥0}
    (hM0 : ‖u₀‖ + ‖f‖ / ν + 1 / 2 ≤ M₀)
    (hMK : katoCHeat ν * ‖u₀‖ + ‖f‖ / ν + 1 / 2 ≤ M_K)
    (hT_le : T ≤ katoTimeOf hν M_K) :
    ContractingWith (1 / 2 : ℝ≥0) (katoOp hν f u₀ hM0 hMK hT_le) := by
  have hMK_nn : 0 ≤ M_K := by
    have := katoCHeat_pos hν
    have : 0 ≤ katoCHeat ν * ‖u₀‖ := by positivity
    have : 0 ≤ ‖f‖ / ν := by positivity
    linarith
  refine ⟨by norm_num, LipschitzWith.of_dist_le_mul fun u₁ u₂ => ?_⟩
  have hhalf_coe : ((1 / 2 : ℝ≥0) : ℝ) = (1 / 2 : ℝ) := by norm_num
  rw [hhalf_coe, katoBall_dist_le_iff _ _ (by positivity)]
  have hb := katoTimeOf_bounds hν hMK_nn hT_le
  refine ⟨fun t => ?_, fun t ht => ?_⟩
  · have hsub : (katoOp hν f u₀ hM0 hMK hT_le u₁).toFun t - (katoOp hν f u₀ hM0 hMK hT_le u₂).toFun t =
        -(katoDuhamelAdv hν hMK_nn u₁ t - katoDuhamelAdv hν hMK_nn u₂ t) := by
      dsimp only [katoOp, ContinuousMap.coe_mk]; abel
    rw [hsub, norm_neg]
    have h1 := (katoDuhamelAdv_sub_bounds hν hMK_nn u₁ u₂ t).1
    have ht_pow : t.1 ^ (2 / 17 : ℝ) ≤ (T : ℝ) ^ (2 / 17 : ℝ) := Real.rpow_le_rpow t.2.1 t.2.2 (by norm_num)
    calc ‖katoDuhamelAdv hν hMK_nn u₁ t - katoDuhamelAdv hν hMK_nn u₂ t‖
        ≤ katoC0 ν * (2 * sobolev34Const * M_K * dist u₁ u₂) * t.1 ^ (2 / 17 : ℝ) := h1
      _ = (katoC0 ν * (2 * sobolev34Const * M_K) * t.1 ^ (2 / 17 : ℝ)) * dist u₁ u₂ := by ring
      _ ≤ (katoC0 ν * (2 * sobolev34Const * M_K) * (T : ℝ) ^ (2 / 17 : ℝ)) * dist u₁ u₂ :=
          mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left ht_pow
            (mul_nonneg (le_of_lt (katoC0_pos hν))
              (mul_nonneg (mul_nonneg (by norm_num) sobolev34Const_nonneg) hMK_nn))) dist_nonneg
      _ ≤ (1 / 2 : ℝ) * dist u₁ u₂ := mul_le_mul_of_nonneg_right hb.2.2.1 dist_nonneg
  · have hsub : (katoOp hν f u₀ hM0 hMK hT_le u₁).toFun t - (katoOp hν f u₀ hM0 hMK hT_le u₂).toFun t =
        -(katoDuhamelAdv hν hMK_nn u₁ t - katoDuhamelAdv hν hMK_nn u₂ t) := by
      dsimp only [katoOp, ContinuousMap.coe_mk]; abel
    rw [hsub, sobolevNorm_neg]
    have h1 := (katoDuhamelAdv_sub_bounds hν hMK_nn u₁ u₂ t).2 ht
    have ht_pow : t.1 ^ (2 / 17 : ℝ) ≤ (T : ℝ) ^ (2 / 17 : ℝ) := Real.rpow_le_rpow t.2.1 t.2.2 (by norm_num)
    calc t.1 ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) (katoDuhamelAdv hν hMK_nn u₁ t - katoDuhamelAdv hν hMK_nn u₂ t)
        ≤ katoC34 ν * (2 * sobolev34Const * M_K * dist u₁ u₂) * t.1 ^ (2 / 17 : ℝ) := h1
      _ = (katoC34 ν * (2 * sobolev34Const * M_K) * t.1 ^ (2 / 17 : ℝ)) * dist u₁ u₂ := by ring
      _ ≤ (katoC34 ν * (2 * sobolev34Const * M_K) * (T : ℝ) ^ (2 / 17 : ℝ)) * dist u₁ u₂ :=
          mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left ht_pow
            (mul_nonneg (le_of_lt (katoC34_pos hν))
              (mul_nonneg (mul_nonneg (by norm_num) sobolev34Const_nonneg) hMK_nn))) dist_nonneg
      _ ≤ (1 / 2 : ℝ) * dist u₁ u₂ := mul_le_mul_of_nonneg_right hb.2.2.2 dist_nonneg

/-- Unique local Kato fixed point on `[0, T]`! -/
def katoFixedPt {ν : ℝ} (hν : 0 < ν) (f u₀ : Velocity) {M₀ M_K : ℝ} {T : ℝ≥0}
    (hM0 : ‖u₀‖ + ‖f‖ / ν + 1 / 2 ≤ M₀)
    (hMK : katoCHeat ν * ‖u₀‖ + ‖f‖ / ν + 1 / 2 ≤ M_K)
    (hT_le : T ≤ katoTimeOf hν M_K) : KatoBall T M₀ M_K :=
  have hM0_nn : 0 ≤ M₀ := by
    have : 0 ≤ ‖f‖ / ν := by positivity
    linarith [norm_nonneg u₀]
  have hMK_nn : 0 ≤ M_K := by
    have := katoCHeat_pos hν
    have : 0 ≤ katoCHeat ν * ‖u₀‖ := by positivity
    have : 0 ≤ ‖f‖ / ν := by positivity
    linarith
  letI : Nonempty (KatoBall T M₀ M_K) := ⟨katoZero T hM0_nn hMK_nn⟩
  (katoOp_contracting hν f u₀ hM0 hMK hT_le).fixedPoint (katoOp hν f u₀ hM0 hMK hT_le)

lemma katoFixedPt_isFixedPt {ν : ℝ} (hν : 0 < ν) (f u₀ : Velocity) {M₀ M_K : ℝ} {T : ℝ≥0}
    (hM0 : ‖u₀‖ + ‖f‖ / ν + 1 / 2 ≤ M₀)
    (hMK : katoCHeat ν * ‖u₀‖ + ‖f‖ / ν + 1 / 2 ≤ M_K)
    (hT_le : T ≤ katoTimeOf hν M_K) :
    katoOp hν f u₀ hM0 hMK hT_le (katoFixedPt hν f u₀ hM0 hMK hT_le) =
      katoFixedPt hν f u₀ hM0 hMK hT_le := by
  have hM0_nn : 0 ≤ M₀ := by
    have : 0 ≤ ‖f‖ / ν := by positivity
    linarith [norm_nonneg u₀]
  have hMK_nn : 0 ≤ M_K := by
    have := katoCHeat_pos hν
    have : 0 ≤ katoCHeat ν * ‖u₀‖ := by positivity
    have : 0 ≤ ‖f‖ / ν := by positivity
    linarith
  letI : Nonempty (KatoBall T M₀ M_K) := ⟨katoZero T hM0_nn hMK_nn⟩
  exact (katoOp_contracting hν f u₀ hM0 hMK hT_le).fixedPoint_isFixedPt

lemma katoFixedPt_zero {ν : ℝ} (hν : 0 < ν) (f u₀ : Velocity) {M₀ M_K : ℝ} {T : ℝ≥0}
    (hM0 : ‖u₀‖ + ‖f‖ / ν + 1 / 2 ≤ M₀)
    (hMK : katoCHeat ν * ‖u₀‖ + ‖f‖ / ν + 1 / 2 ≤ M_K)
    (hT_le : T ≤ katoTimeOf hν M_K) :
    (katoFixedPt hν f u₀ hM0 hMK hT_le).toFun ⟨0, ⟨le_rfl, T.coe_nonneg⟩⟩ = u₀ := by
  have hMK_nn : 0 ≤ M_K := by
    have := katoCHeat_pos hν
    have : 0 ≤ katoCHeat ν * ‖u₀‖ := by positivity
    have : 0 ≤ ‖f‖ / ν := by positivity
    linarith
  have hfix := congrArg (fun x : KatoBall T M₀ M_K => x.toFun ⟨0, ⟨le_rfl, T.coe_nonneg⟩⟩)
    (katoFixedPt_isFixedPt hν f u₀ hM0 hMK hT_le)
  rw [← hfix]
  change heatSemigroup ν (17 / 12) (le_of_lt hν) (0 : ℝ).toNNReal u₀ +
      duhamelForce ν (17 / 12) hν (by norm_num) f (0 : ℝ).toNNReal -
      katoDuhamelAdv hν hMK_nn (katoFixedPt hν f u₀ hM0 hMK hT_le) ⟨0, ⟨le_rfl, T.coe_nonneg⟩⟩ = u₀
  have hadv0 : katoDuhamelAdv hν hMK_nn (katoFixedPt hν f u₀ hM0 hMK hT_le) ⟨0, ⟨le_rfl, T.coe_nonneg⟩⟩ = 0 := by
    unfold katoDuhamelAdv; simp
  rw [Real.toNNReal_zero, heatSemigroup_zero, duhamelForce_zero, hadv0, add_zero, sub_zero]

lemma katoFixedPt_ode {ν : ℝ} (hν : 0 < ν) (f u₀ : Velocity) {M₀ M_K : ℝ} {T : ℝ≥0}
    (hM0 : ‖u₀‖ + ‖f‖ / ν + 1 / 2 ≤ M₀)
    (hMK : katoCHeat ν * ‖u₀‖ + ‖f‖ / ν + 1 / 2 ≤ M_K)
    (hT_le : T ≤ katoTimeOf hν M_K)
    (t : Set.Icc (0 : ℝ) (T : ℝ)) (k : Mode) (j : Fin 2) :
    ((katoFixedPt hν f u₀ hM0 hMK hT_le).toFun t).val k j =
      u₀.val k j + ∫ s in (0 : ℝ)..t.1,
        (f.val k j - ((ν * eigenvalue k ^ (17 / 12 : ℝ) : ℝ) : ℂ) *
          (extendPath T (katoFixedPt hν f u₀ hM0 hMK hT_le).toFun s.toNNReal).val k j -
          advection (extendPath T (katoFixedPt hν f u₀ hM0 hMK hT_le).toFun s.toNNReal) k j) := by
  set u := katoFixedPt hν f u₀ hM0 hMK hT_le
  set extU := extendPath T u.toFun
  have hext_cont : Continuous extU := extendPath_continuous T u.toFun
  have hcont_g : Continuous (fun s : ℝ => f.val k j - advection (extU s.toNNReal) k j) :=
    continuous_const.sub ((continuous_advection_coord k j).comp (hext_cont.comp continuous_real_toNNReal))
  have hcont_y : Continuous (fun s : ℝ => (extU s.toNNReal).val k j) :=
    (continuous_vel_coord k j).comp (hext_cont.comp continuous_real_toNNReal)
  have hduh : ∀ r ∈ Set.Icc (0 : ℝ) t.1,
      (extU r.toNNReal).val k j = (Real.exp (-(ν * eigenvalue k ^ (17 / 12 : ℝ)) * r) : ℂ) * u₀.val k j +
        ∫ s in (0 : ℝ)..r, (Real.exp (-(ν * eigenvalue k ^ (17 / 12 : ℝ)) * (r - s)) : ℂ) *
          (f.val k j - advection (extU s.toNNReal) k j) := by
    intro r hr
    have hr_le : r.toNNReal ≤ T := by
      change (r.toNNReal : ℝ) ≤ (T : ℝ); rw [Real.coe_toNNReal r hr.1]; exact le_trans hr.2 t.2.2
    have hr_coe : (r.toNNReal : ℝ) = r := Real.coe_toNNReal r hr.1
    dsimp only [extU]
    rw [extendPath_eq_of_le T u.toFun hr_le]
    have hMK_nn : 0 ≤ M_K := by
      have := katoCHeat_pos hν
      have : 0 ≤ katoCHeat ν * ‖u₀‖ := by positivity
      have : 0 ≤ ‖f‖ / ν := by positivity
      linarith
    have hfix := congrArg (fun x : KatoBall T M₀ M_K => (x.toFun ⟨(r.toNNReal : ℝ), ⟨r.toNNReal.coe_nonneg, NNReal.coe_le_coe.mpr hr_le⟩⟩).val k j)
      (katoFixedPt_isFixedPt hν f u₀ hM0 hMK hT_le)
    rw [← hfix]
    change (heatSemigroup ν (17 / 12) (le_of_lt hν) (r.toNNReal : ℝ).toNNReal u₀).val k j +
        (duhamelForce ν (17 / 12) hν (by norm_num) f (r.toNNReal : ℝ).toNNReal).val k j -
        (katoDuhamelAdv hν hMK_nn u ⟨(r.toNNReal : ℝ), ⟨r.toNNReal.coe_nonneg, NNReal.coe_le_coe.mpr hr_le⟩⟩).val k j = _
    have hnn : (r.toNNReal : ℝ).toNNReal = r.toNNReal := Real.toNNReal_coe
    rw [hnn, katoDuhamelAdv_apply_coord]
    have hheat : (heatSemigroup ν (17 / 12) (le_of_lt hν) r.toNNReal u₀).val k j =
        (Real.exp (-(ν * eigenvalue k ^ (17 / 12 : ℝ)) * r) : ℂ) * u₀.val k j := by
      change (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * (r.toNNReal : ℝ)) : ℂ) * u₀.val k j = _
      rw [hr_coe]; congr 2; ring
    have hforce := duhamelForce_mode_eq_integral (ν := ν) (β := 17 / 12) hν (by norm_num) f r.toNNReal k j
    rw [hr_coe] at hforce
    have hadv : advDuhamelCoeff ν extU (r.toNNReal : ℝ) k j =
        ∫ s in (0 : ℝ)..r, (Real.exp (-(ν * eigenvalue k ^ (17 / 12 : ℝ)) * (r - s)) : ℂ) *
          advection (extU s.toNNReal) k j := by
      rw [hr_coe]; unfold advDuhamelCoeff
      change (∫ s in (0 : ℝ)..r, _) = _
      refine intervalIntegral.integral_congr fun s _ => ?_
      congr 2; ring
    rw [hheat, hforce, hadv]
    have hint1 : IntervalIntegrable (fun s : ℝ =>
        (Real.exp (-(ν * eigenvalue k ^ (17 / 12 : ℝ)) * (r - s)) : ℂ) * f.val k j) volume 0 r :=
      ((Complex.continuous_ofReal.comp (Real.continuous_exp.comp
        (continuous_const.mul (continuous_const.sub continuous_id)))).mul continuous_const).intervalIntegrable 0 r
    have hint2 : IntervalIntegrable (fun s : ℝ =>
        (Real.exp (-(ν * eigenvalue k ^ (17 / 12 : ℝ)) * (r - s)) : ℂ) * advection (extU s.toNNReal) k j) volume 0 r :=
      ((Complex.continuous_ofReal.comp (Real.continuous_exp.comp
        (continuous_const.mul (continuous_const.sub continuous_id)))).mul
        ((continuous_advection_coord k j).comp (hext_cont.comp continuous_real_toNNReal))).intervalIntegrable 0 r
    have hforce2 : (∫ s in (0 : ℝ)..r, (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * (r - s)) : ℂ) * f.val k j) =
        ∫ s in (0 : ℝ)..r, (Real.exp (-(ν * eigenvalue k ^ (17 / 12 : ℝ)) * (r - s)) : ℂ) * f.val k j :=
      intervalIntegral.integral_congr fun s _ => by congr 2; ring
    rw [hforce2, add_sub_assoc, ← intervalIntegral.integral_sub hint1 hint2]
    congr 1; refine intervalIntegral.integral_congr fun s _ => by ring
  have h0_eq : (extU (0 : ℝ).toNNReal).val k j = u₀.val k j := by
    dsimp only [extU]
    rw [Real.toNNReal_zero, extendPath_eq_of_le T u.toFun (zero_le' : (0 : ℝ≥0) ≤ T)]
    have h0 := katoFixedPt_zero hν f u₀ hM0 hMK hT_le
    exact congrArg (fun v : Velocity => v.val k j) h0
  have hduh' : ∀ r ∈ Set.Icc (0 : ℝ) t.1,
      (extU r.toNNReal).val k j = (Real.exp (-(ν * eigenvalue k ^ (17 / 12 : ℝ)) * r) : ℂ) * (extU (0 : ℝ).toNNReal).val k j +
        ∫ s in (0 : ℝ)..r, (Real.exp (-(ν * eigenvalue k ^ (17 / 12 : ℝ)) * (r - s)) : ℂ) *
          (f.val k j - advection (extU s.toNNReal) k j) := fun r hr => by rw [h0_eq]; exact hduh r hr
  have hode := duhamel_to_ode_integral_of_continuous (lam := ν * eigenvalue k ^ (17 / 12 : ℝ))
    (T := t.1) t.2.1 (z := fun s => (extU s.toNNReal).val k j)
    (g := fun s => f.val k j - advection (extU s.toNNReal) k j)
    hcont_g.continuousOn hduh' t.1 ⟨t.2.1, le_rfl⟩
  have ht_eq : extU t.1.toNNReal = u.toFun t := by
    have ht_le : t.1.toNNReal ≤ T := by
      change (t.1.toNNReal : ℝ) ≤ (T : ℝ); rw [Real.coe_toNNReal t.1 t.2.1]; exact t.2.2
    dsimp only [extU]
    rw [extendPath_eq_of_le T u.toFun ht_le]
    congr 1; apply Subtype.ext; exact Real.coe_toNNReal t.1 t.2.1
  rw [← ht_eq, hode, h0_eq]
  congr 1; refine intervalIntegral.integral_congr fun s _ => by ring

/-! ### Section 3: 1-Step `H^{3/4}` Regularity & Global Uniqueness of True-NS Trajectories -/

/-- ANY continuous trajectory `v` satisfying the coordinatewise integral ODE on `[0, T]` with
`‖v s‖ ≤ M_v` automatically lies in `H^{3/4}` on `(0, min T 1]` with an explicit `t^{-9/34}` bound!
Uses `ode_integral_to_duhamel_of_integrable` + `advBilinCoeff_norm_le_L2` + `summable_eigenvalue_rpow_neg (13/12 > 1)`! -/
lemma trajectory_mem_kato_H34 {ν : ℝ} (hν : 0 < ν) {f u₀ : Velocity} {T : ℝ≥0}
    {v : ℝ≥0 → Velocity} (hv_cont : Continuous v) (hv0 : v 0 = u₀)
    (hv_ode : ∀ (t : ℝ≥0), t ≤ T → ∀ (k : Mode) (j : Fin 2),
      (v t).val k j = u₀.val k j + ∫ s in (0 : ℝ)..(t : ℝ),
        (f.val k j - ((ν * eigenvalue k ^ (17 / 12 : ℝ) : ℝ) : ℂ) * (v s.toNNReal).val k j -
          advection (v s.toNNReal) k j))
    {M_v : ℝ} (hMv_nn : 0 ≤ M_v) (hMv : ∀ t : ℝ≥0, t ≤ T → ‖v t‖ ≤ M_v) :
    ∀ t : ℝ≥0, 0 < (t : ℝ) → t ≤ T → (t : ℝ) ≤ 1 → (t : ℝ) ≤ 1 / ν →
      HasSobolev (3 / 4) (v t) ∧
      (t : ℝ) ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) (v t) ≤
        katoCHeat ν * ‖u₀‖ + ‖f‖ / ν + Real.sqrt 2 * latConst (13 / 12) / ν * M_v ^ 2 := by
  intro t ht_pos htT ht1 htν
  -- Express (v t).val k j via Duhamel using ode_integral_to_duhamel_of_integrable!
  have hduh : ∀ k j, (v t).val k j =
      (heatSemigroup ν (17 / 12) (le_of_lt hν) t u₀ + duhamelForce ν (17 / 12) hν (by norm_num) f t).val k j -
      advDuhamelCoeff ν v (t : ℝ) k j := by
    intro k j
    have hy_cont : Continuous (fun s : ℝ => (v s.toNNReal).val k j) :=
      (continuous_vel_coord k j).comp (hv_cont.comp continuous_real_toNNReal)
    have hg_cont : Continuous (fun s : ℝ => f.val k j - advection (v s.toNNReal) k j) :=
      continuous_const.sub ((continuous_advection_coord k j).comp (hv_cont.comp continuous_real_toNNReal))
    have hode_r : ∀ r ∈ Set.Icc (0 : ℝ) (t : ℝ),
        (v r.toNNReal).val k j = (v (0 : ℝ).toNNReal).val k j +
          ∫ s in (0 : ℝ)..r, (-((ν * eigenvalue k ^ (17 / 12 : ℝ) : ℝ) : ℂ) * (v s.toNNReal).val k j +
            (f.val k j - advection (v s.toNNReal) k j)) := by
      intro r hr
      have hr_le : r.toNNReal ≤ T := by
        change (r.toNNReal : ℝ) ≤ (T : ℝ); rw [Real.coe_toNNReal r hr.1]; exact le_trans hr.2 (NNReal.coe_le_coe.mpr htT)
      have h := hv_ode r.toNNReal hr_le k j
      rw [Real.coe_toNNReal r hr.1] at h
      rw [Real.toNNReal_zero, hv0, h]
      congr 1; refine intervalIntegral.integral_congr fun s _ => by ring
    have hd := ode_integral_to_duhamel_of_integrable (lam := ν * eigenvalue k ^ (17 / 12 : ℝ))
      (T := (t : ℝ)) (le_of_lt ht_pos) (z := fun s => (v s.toNNReal).val k j)
      (g := fun s => f.val k j - advection (v s.toNNReal) k j)
      hy_cont.continuousOn (hg_cont.intervalIntegrable (μ := volume) 0 (t : ℝ)) hode_r (t : ℝ) ⟨le_of_lt ht_pos, le_rfl⟩
    rw [Real.toNNReal_coe, Real.toNNReal_zero, hv0] at hd
    have hheat : (heatSemigroup ν (17 / 12) (le_of_lt hν) t u₀).val k j =
        (Real.exp (-(ν * eigenvalue k ^ (17 / 12 : ℝ)) * (t : ℝ)) : ℂ) * u₀.val k j := by
      change (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * (t : ℝ)) : ℂ) * u₀.val k j = _
      congr 2; ring
    have hforce := duhamelForce_mode_eq_integral (ν := ν) (β := 17 / 12) hν (by norm_num) f t k j
    have hint1 : IntervalIntegrable (fun s : ℝ =>
        (Real.exp (-(ν * eigenvalue k ^ (17 / 12 : ℝ)) * ((t : ℝ) - s)) : ℂ) * f.val k j) volume 0 (t : ℝ) :=
      ((Complex.continuous_ofReal.comp (Real.continuous_exp.comp
        (continuous_const.mul (continuous_const.sub continuous_id)))).mul continuous_const).intervalIntegrable 0 (t : ℝ)
    have hint2 : IntervalIntegrable (fun s : ℝ =>
        (Real.exp (-(ν * eigenvalue k ^ (17 / 12 : ℝ)) * ((t : ℝ) - s)) : ℂ) * advection (v s.toNNReal) k j) volume 0 (t : ℝ) :=
      ((Complex.continuous_ofReal.comp (Real.continuous_exp.comp
        (continuous_const.mul (continuous_const.sub continuous_id)))).mul
        ((continuous_advection_coord k j).comp (hv_cont.comp continuous_real_toNNReal))).intervalIntegrable 0 (t : ℝ)
    rw [hd]
    change _ = (heatSemigroup ν (17 / 12) (le_of_lt hν) t u₀).val k j +
      (duhamelForce ν (17 / 12) hν (by norm_num) f t).val k j - advDuhamelCoeff ν v (t : ℝ) k j
    rw [hheat, hforce]; unfold advDuhamelCoeff
    have h1 : (∫ s in (0 : ℝ)..(t : ℝ), (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * ((t : ℝ) - s)) : ℂ) * f.val k j) =
        ∫ s in (0 : ℝ)..(t : ℝ), (Real.exp (-(ν * eigenvalue k ^ (17 / 12 : ℝ)) * ((t : ℝ) - s)) : ℂ) * f.val k j :=
      intervalIntegral.integral_congr fun s _ => by congr 2; ring
    have h2 : (∫ s in (0 : ℝ)..(t : ℝ), (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * ((t : ℝ) - s)) : ℂ) * advection (v s.toNNReal) k j) =
        ∫ s in (0 : ℝ)..(t : ℝ), (Real.exp (-(ν * eigenvalue k ^ (17 / 12 : ℝ)) * ((t : ℝ) - s)) : ℂ) * advection (v s.toNNReal) k j :=
      intervalIntegral.integral_congr fun s _ => by congr 2; ring
    change _ = _ + _ - (∫ s in (0 : ℝ)..(t : ℝ), _)
    rw [h1, h2, add_sub_assoc, ← intervalIntegral.integral_sub hint1 hint2]
    congr 1; refine intervalIntegral.integral_congr fun s _ => by ring
  -- Bound the nonlinear Duhamel term `w_k = advDuhamelCoeff ν v t k` directly in `H^{3/4}`!
  have hw_pt : ∀ k : Mode,
      eigenvalue k ^ (3 / 4 : ℝ) * ‖advDuhamelCoeff ν v (t : ℝ) k‖ ^ 2 ≤
        (2 * M_v ^ 4 / ν ^ 2) * (if k = 0 then (0 : ℝ) else eigenvalue k ^ (-(13 / 12 : ℝ))) := by
    intro k
    by_cases hk : k = 0
    · subst hk; rw [advDuhamelCoeff_zero_mode, norm_zero, zero_pow two_ne_zero, mul_zero, if_pos rfl, mul_zero]
    · rw [if_neg hk]
      have heig_pos : 0 < eigenvalue k := eigenvalue_pos hk
      have hlam_pos : 0 < ν * eigenvalue k ^ (17 / 12 : ℝ) := mul_pos hν (Real.rpow_pos_of_pos heig_pos _)
      have hcoord : ∀ j : Fin 2, ‖advDuhamelCoeff ν v (t : ℝ) k j‖ ≤
          M_v ^ 2 / ν * eigenvalue k ^ (-(11 / 12 : ℝ)) := by
        intro j
        unfold advDuhamelCoeff
        change ‖∫ s in (0 : ℝ)..(t : ℝ), (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * ((t : ℝ) - s)) : ℂ) *
          advection (v s.toNNReal) k j‖ ≤ _
        have hB_le : ∀ s ∈ Set.Ioc (0 : ℝ) (t : ℝ),
            ‖(Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * ((t : ℝ) - s)) : ℂ) * advection (v s.toNNReal) k j‖ ≤
              Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * ((t : ℝ) - s)) * (Real.sqrt (eigenvalue k) * M_v ^ 2) := by
          intro s hs
          rw [norm_mul, Complex.norm_real, Real.norm_of_nonneg (le_of_lt (Real.exp_pos _))]
          apply mul_le_mul_of_nonneg_left _ (le_of_lt (Real.exp_pos _))
          have hs_le : s.toNNReal ≤ T := by
            change (s.toNNReal : ℝ) ≤ (T : ℝ); rw [Real.coe_toNNReal s (le_of_lt hs.1)]
            exact le_trans hs.2 (NNReal.coe_le_coe.mpr htT)
          have hnorm_adv : ‖advection (v s.toNNReal) k j‖ ≤ Real.sqrt (eigenvalue k) * (‖v s.toNNReal‖ * ‖v s.toNNReal‖) := by
            rw [← advBilinCoeff_diag]
            exact le_trans (PiLp.norm_apply_le (advBilinCoeff (v s.toNNReal) (v s.toNNReal) k) j)
              (advBilinCoeff_norm_le_L2 (v s.toNNReal) (v s.toNNReal) k)
          calc ‖advection (v s.toNNReal) k j‖
              ≤ Real.sqrt (eigenvalue k) * (‖v s.toNNReal‖ * ‖v s.toNNReal‖) := hnorm_adv
            _ = Real.sqrt (eigenvalue k) * ‖v s.toNNReal‖ * ‖v s.toNNReal‖ := by ring
            _ ≤ Real.sqrt (eigenvalue k) * M_v * M_v :=
                mul_le_mul (mul_le_mul_of_nonneg_left (hMv _ hs_le) (Real.sqrt_nonneg _))
                  (hMv _ hs_le) (norm_nonneg _) (mul_nonneg (Real.sqrt_nonneg _) hMv_nn)
            _ = Real.sqrt (eigenvalue k) * M_v ^ 2 := by ring
        have hint_rhs : IntervalIntegrable (fun s : ℝ =>
            Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * ((t : ℝ) - s)) * (Real.sqrt (eigenvalue k) * M_v ^ 2)) volume 0 (t : ℝ) :=
          ((Real.continuous_exp.comp (continuous_const.mul (continuous_const.sub continuous_id))).mul
            continuous_const).intervalIntegrable 0 (t : ℝ)
        have hnorm_int := intervalIntegral.norm_integral_le_of_norm_le (le_of_lt ht_pos)
          (ae_of_all _ hB_le) hint_rhs
        -- Evaluate ∫_0^t exp(-lam * (t - s)) ds = (1 - exp(-lam * t)) / lam ≤ 1 / lam!
        have hexp_int : ∫ s in (0 : ℝ)..(t : ℝ), Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * ((t : ℝ) - s)) ≤
            1 / (ν * eigenvalue k ^ (17 / 12 : ℝ)) := by
          set lam := ν * eigenvalue k ^ (17 / 12 : ℝ)
          have hderiv : ∀ s ∈ Set.uIcc (0 : ℝ) (t : ℝ),
              HasDerivAt (fun x => Real.exp (-lam * ((t : ℝ) - x)) / lam)
                (Real.exp (-lam * ((t : ℝ) - s))) s := by
            intro s _
            have h1 : HasDerivAt (fun x => -lam * ((t : ℝ) - x)) lam s :=
              (((hasDerivAt_const s (t : ℝ)).sub (hasDerivAt_id s)).const_mul (-lam)).congr_deriv (by ring)
            have h2 := h1.exp
            exact (h2.div_const lam).congr_deriv (mul_div_cancel_right₀ _ (ne_of_gt hlam_pos))
          have heval := intervalIntegral.integral_eq_sub_of_hasDerivAt hderiv
            ((Real.continuous_exp.comp (continuous_const.mul (continuous_const.sub continuous_id))).intervalIntegrable 0 (t : ℝ))
          have hcongr : (∫ s in (0 : ℝ)..(t : ℝ), Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * ((t : ℝ) - s))) =
              ∫ s in (0 : ℝ)..(t : ℝ), Real.exp (-lam * ((t : ℝ) - s)) :=
            intervalIntegral.integral_congr fun s _ => by congr 1; dsimp only [lam]; ring
          rw [hcongr, heval, sub_self, mul_zero, Real.exp_zero, sub_zero]
          have hnn : 0 ≤ Real.exp (-lam * (t : ℝ)) / lam := div_nonneg (le_of_lt (Real.exp_pos _)) (le_of_lt hlam_pos)
          linarith
        have hpow : Real.sqrt (eigenvalue k) * (eigenvalue k ^ (17 / 12 : ℝ))⁻¹ = eigenvalue k ^ (-(11 / 12 : ℝ)) := by
          rw [Real.sqrt_eq_rpow, ← Real.rpow_neg (le_of_lt heig_pos), ← Real.rpow_add heig_pos]; norm_num
        calc ‖∫ s in (0 : ℝ)..(t : ℝ), _‖
            ≤ ∫ s in (0 : ℝ)..(t : ℝ), Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * ((t : ℝ) - s)) *
                (Real.sqrt (eigenvalue k) * M_v ^ 2) := hnorm_int
          _ = (∫ s in (0 : ℝ)..(t : ℝ), Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * ((t : ℝ) - s))) *
                (Real.sqrt (eigenvalue k) * M_v ^ 2) := intervalIntegral.integral_mul_const _ _
          _ ≤ (1 / (ν * eigenvalue k ^ (17 / 12 : ℝ))) * (Real.sqrt (eigenvalue k) * M_v ^ 2) :=
              mul_le_mul_of_nonneg_right hexp_int (by positivity)
          _ = M_v ^ 2 / ν * (Real.sqrt (eigenvalue k) * (eigenvalue k ^ (17 / 12 : ℝ))⁻¹) := by
              rw [one_div, mul_inv]; ring
          _ = M_v ^ 2 / ν * eigenvalue k ^ (-(11 / 12 : ℝ)) := by rw [hpow]
      rw [fourierVec_norm_sq]
      have hsq_j : ∀ j : Fin 2, ‖advDuhamelCoeff ν v (t : ℝ) k j‖ ^ 2 ≤
          (M_v ^ 2 / ν) ^ 2 * eigenvalue k ^ (-(11 / 6 : ℝ)) := fun j => by
        have h1 := pow_le_pow_left₀ (norm_nonneg _) (hcoord j) 2
        rw [mul_pow, ← Real.rpow_natCast (eigenvalue k ^ _), ← Real.rpow_mul (le_of_lt heig_pos)] at h1
        rwa [show (-(11 / 12 : ℝ)) * ((2 : ℕ) : ℝ) = -(11 / 6 : ℝ) by push_cast; ring] at h1
      have hpow2 : eigenvalue k ^ (3 / 4 : ℝ) * eigenvalue k ^ (-(11 / 6 : ℝ)) = eigenvalue k ^ (-(13 / 12 : ℝ)) := by
        rw [← Real.rpow_add heig_pos]; norm_num
      calc eigenvalue k ^ (3 / 4 : ℝ) * (‖advDuhamelCoeff ν v (t : ℝ) k 0‖ ^ 2 + ‖advDuhamelCoeff ν v (t : ℝ) k 1‖ ^ 2)
          ≤ eigenvalue k ^ (3 / 4 : ℝ) *
              ((M_v ^ 2 / ν) ^ 2 * eigenvalue k ^ (-(11 / 6 : ℝ)) +
               (M_v ^ 2 / ν) ^ 2 * eigenvalue k ^ (-(11 / 6 : ℝ))) :=
            mul_le_mul_of_nonneg_left (add_le_add (hsq_j 0) (hsq_j 1)) (Real.rpow_nonneg (le_of_lt heig_pos) _)
        _ = (2 * M_v ^ 4 / ν ^ 2) * (eigenvalue k ^ (3 / 4 : ℝ) * eigenvalue k ^ (-(11 / 6 : ℝ))) := by ring
        _ = (2 * M_v ^ 4 / ν ^ 2) * eigenvalue k ^ (-(13 / 12 : ℝ)) := by rw [hpow2]
  have hw_sum34 : Summable (fun k : Mode => eigenvalue k ^ (3 / 4 : ℝ) * ‖advDuhamelCoeff ν v (t : ℝ) k‖ ^ 2) :=
    Summable.of_nonneg_of_le (fun k => mul_nonneg (Real.rpow_nonneg (eigenvalue_nonneg k) _) (sq_nonneg _))
      hw_pt ((summable_eigenvalue_rpow_neg (by norm_num : (1 : ℝ) < 13 / 12)).mul_left _)
  have hw_sum0 : Summable (fun k : Mode => ‖advDuhamelCoeff ν v (t : ℝ) k‖ ^ 2) := by
    refine Summable.of_nonneg_of_le (fun _ => sq_nonneg _) (fun k => ?_) hw_sum34
    by_cases hk : k = 0
    · subst hk; rw [advDuhamelCoeff_zero_mode, norm_zero, zero_pow two_ne_zero, mul_zero]
    · exact le_mul_of_one_le_left (sq_nonneg _) (Real.one_le_rpow (eigenvalue_ge_one hk) (by norm_num))
  let w : Velocity := mkVelocity (advDuhamelCoeff ν v (t : ℝ)) hw_sum0
    (advDuhamelCoeff_zero_mode ν v (t : ℝ)) (advDuhamelCoeff_real ν hv_cont (t : ℝ)) (advDuhamelCoeff_div ν hv_cont (t : ℝ))
  have hv_eq : v t = (heatSemigroup ν (17 / 12) (le_of_lt hν) t u₀ +
      duhamelForce ν (17 / 12) hν (by norm_num) f t) - w :=
    vel_ext fun k j => hduh k j
  have hlin := (kato_linear_bounds hν f u₀ ht1 htν).2 ht_pos
  have hw_sob : HasSobolev (3 / 4) w := hw_sum34
  have hw_norm : sobolevNorm (3 / 4) w ≤ Real.sqrt 2 * latConst (13 / 12) / ν * M_v ^ 2 := by
    have htsum := Summable.tsum_le_tsum hw_pt hw_sum34
      ((summable_eigenvalue_rpow_neg (by norm_num : (1 : ℝ) < 13 / 12)).mul_left _)
    rw [tsum_mul_left] at htsum
    have hlat_sq : latConst (13 / 12) ^ 2 =
        ∑' k : Mode, if k = 0 then (0 : ℝ) else eigenvalue k ^ (-(13 / 12 : ℝ)) :=
      Real.sq_sqrt (tsum_nonneg fun k => by
        split_ifs
        · exact le_rfl
        · exact Real.rpow_nonneg (eigenvalue_nonneg k) _)
    have hrhs_sq : (Real.sqrt 2 * latConst (13 / 12) / ν * M_v ^ 2) ^ 2 =
        (2 * M_v ^ 4 / ν ^ 2) * (∑' k : Mode, if k = 0 then (0 : ℝ) else eigenvalue k ^ (-(13 / 12 : ℝ))) := by
      rw [← hlat_sq]; ring_nf; rw [Real.sq_sqrt (by norm_num : (0 : ℝ) ≤ 2)]; ring
    have hsq : sobolevNorm (3 / 4) w ^ 2 ≤ (Real.sqrt 2 * latConst (13 / 12) / ν * M_v ^ 2) ^ 2 := by
      rw [sobolevNorm_sq, hrhs_sq]; exact htsum
    have hnn : 0 ≤ Real.sqrt 2 * latConst (13 / 12) / ν * M_v ^ 2 :=
      mul_nonneg (div_nonneg (mul_nonneg (Real.sqrt_nonneg 2) (latConst_nonneg _)) (le_of_lt hν)) (sq_nonneg _)
    nlinarith [sobolevNorm_nonneg (3 / 4) w]
  rw [hv_eq]
  refine ⟨(hasSobolev_sub hlin.1 hw_sob).1, ?_⟩
  have ht_pow1 : (t : ℝ) ^ (9 / 34 : ℝ) ≤ 1 := by
    calc (t : ℝ) ^ (9 / 34 : ℝ) ≤ (1 : ℝ) ^ (9 / 34 : ℝ) := Real.rpow_le_rpow (le_of_lt ht_pos) ht1 (by norm_num)
      _ = 1 := Real.one_rpow _
  have htri := sobolevNorm_sub_le hlin.1 hw_sob
  calc (t : ℝ) ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) _
      ≤ (t : ℝ) ^ (9 / 34 : ℝ) * (sobolevNorm (3 / 4) _ + sobolevNorm (3 / 4) w) :=
        mul_le_mul_of_nonneg_left htri (Real.rpow_nonneg (le_of_lt ht_pos) _)
    _ = (t : ℝ) ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) _ + (t : ℝ) ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) w := by ring
    _ ≤ (katoCHeat ν * ‖u₀‖ + ‖f‖ / ν) + 1 * (Real.sqrt 2 * latConst (13 / 12) / ν * M_v ^ 2) :=
        add_le_add hlin.2 (mul_le_mul ht_pow1 hw_norm (sobolevNorm_nonneg _ _) zero_le_one)
    _ = katoCHeat ν * ‖u₀‖ + ‖f‖ / ν + Real.sqrt 2 * latConst (13 / 12) / ν * M_v ^ 2 := by ring

/-- Local uniqueness of ANY two continuous trajectories on `[0, T₀]` (`T₀ > 0`) starting from the SAME `u₀`! -/
lemma trueNS_local_unique {ν : ℝ} (hν : 0 < ν) {f u₀ : Velocity}
    {v₁ v₂ : ℝ≥0 → Velocity}
    (h1 : IsTrajectory ν (17 / 12) f advection u₀ v₁)
    (h2 : IsTrajectory ν (17 / 12) f advection u₀ v₂) :
    ∃ τ : ℝ≥0, 0 < (τ : ℝ) ∧ ∀ t : ℝ≥0, t ≤ τ → v₁ t = v₂ t := by
  have hcomp : IsCompact (Set.Icc (0 : ℝ≥0) 1) := isCompact_Icc
  have hne : (Set.Icc (0 : ℝ≥0) 1).Nonempty := ⟨0, ⟨le_rfl, zero_le_one⟩⟩
  obtain ⟨t₁, _, ht₁⟩ := hcomp.exists_isMaxOn hne (continuous_norm.comp h1.1).continuousOn
  obtain ⟨t₂, _, ht₂⟩ := hcomp.exists_isMaxOn hne (continuous_norm.comp h2.1).continuousOn
  set M_v := max (max ‖v₁ t₁‖ ‖v₂ t₂‖) ‖u₀‖
  have hMv_nn : 0 ≤ M_v := le_trans (norm_nonneg u₀) (le_max_right _ _)
  have hMv1 : ∀ t : ℝ≥0, t ≤ 1 → ‖v₁ t‖ ≤ M_v := fun t ht =>
    le_trans (ht₁ ⟨bot_le, ht⟩) (le_trans (le_max_left _ _) (le_max_left _ _))
  have hMv2 : ∀ t : ℝ≥0, t ≤ 1 → ‖v₂ t‖ ≤ M_v := fun t ht =>
    le_trans (ht₂ ⟨bot_le, ht⟩) (le_trans (le_max_right _ _) (le_max_left _ _))
  set M₀ := max M_v (‖u₀‖ + ‖f‖ / ν + 1)
  set M_K := katoCHeat ν * ‖u₀‖ + ‖f‖ / ν + Real.sqrt 2 * latConst (13 / 12) / ν * M_v ^ 2 + 1
  have hM0_cond : ‖u₀‖ + ‖f‖ / ν + 1 / 2 ≤ M₀ := le_trans (by linarith) (le_max_right _ _)
  have hMK_cond : katoCHeat ν * ‖u₀‖ + ‖f‖ / ν + 1 / 2 ≤ M_K := by
    have : 0 ≤ Real.sqrt 2 * latConst (13 / 12) / ν * M_v ^ 2 :=
      mul_nonneg (div_nonneg (mul_nonneg (Real.sqrt_nonneg 2) (latConst_nonneg _)) (le_of_lt hν)) (sq_nonneg _)
    dsimp only [M_K]; linarith
  set τ : ℝ≥0 := katoTimeOf hν M_K
  have hτ_pos : 0 < (τ : ℝ) := katoTimeOf_pos hν M_K
  have hτ1 : τ ≤ 1 := by exact_mod_cast katoTimeOf_le_one hν M_K
  have hτν : (τ : ℝ) ≤ 1 / ν := katoTimeOf_le_inv_nu hν M_K
  have hMK_nn : 0 ≤ M_K := by
    have := katoCHeat_pos hν
    have : 0 ≤ katoCHeat ν * ‖u₀‖ := by positivity
    have : 0 ≤ ‖f‖ / ν := by positivity
    linarith
  -- Embed v₁, v₂ into KatoBall τ M₀ M_K and show both are fixed points of katoOp!
  have hmk : ∀ (v : ℝ≥0 → Velocity), IsTrajectory ν (17 / 12) f advection u₀ v →
      (∀ t : ℝ≥0, t ≤ 1 → ‖v t‖ ≤ M_v) →
      ∃ b : KatoBall τ M₀ M_K, (∀ t : Set.Icc (0 : ℝ) (τ : ℝ), b.toFun t = v t.1.toNNReal) ∧
        katoOp hν f u₀ hM0_cond hMK_cond le_rfl b = b := by
    intro v hv hvbdd
    have hv_ode : ∀ t : ℝ≥0, t ≤ (1 : ℝ≥0) → ∀ k j, (v t).val k j = u₀.val k j +
        ∫ s in (0 : ℝ)..(t : ℝ), (f.val k j - ((ν * eigenvalue k ^ (17 / 12 : ℝ) : ℝ) : ℂ) * (v s.toNNReal).val k j -
          advection (v s.toNNReal) k j) := fun t _ k j => (hv.2.2 t k j).2
    let b : KatoBall τ M₀ M_K :=
      { toFun := ⟨fun t => v t.1.toNNReal, hv.1.comp (continuous_real_toNNReal.comp continuous_subtype_val)⟩
        norm_le := fun t => by
          have ht1 : t.1.toNNReal ≤ 1 := by
            change (t.1.toNNReal : ℝ) ≤ (1 : ℝ); rw [Real.coe_toNNReal t.1 t.2.1]
            exact le_trans t.2.2 (katoTimeOf_le_one hν M_K)
          exact le_trans (hvbdd _ ht1) (le_max_left _ _)
        sob34 := fun t ht => by
          have ht_coe : (t.1.toNNReal : ℝ) = t.1 := Real.coe_toNNReal t.1 t.2.1
          have ht1 : t.1.toNNReal ≤ 1 := by
            change (t.1.toNNReal : ℝ) ≤ (1 : ℝ); rw [ht_coe]; exact le_trans t.2.2 (katoTimeOf_le_one hν M_K)
          have h34 := trajectory_mem_kato_H34 hν hv.1 hv.2.1 hv_ode hMv_nn hvbdd t.1.toNNReal
            (by rw [ht_coe]; exact ht) ht1 (by rw [ht_coe]; exact le_trans t.2.2 (katoTimeOf_le_one hν M_K))
            (by rw [ht_coe]; exact le_trans t.2.2 hτν)
          rw [ht_coe] at h34
          exact ⟨h34.1, by dsimp only [M_K, ContinuousMap.coe_mk]; linarith [h34.2]⟩ }
    refine ⟨b, fun _ => rfl, ?_⟩
    refine KatoBall.ext (ContinuousMap.ext fun t => vel_ext fun k j => ?_)
    dsimp only [katoOp, ContinuousMap.coe_mk]
    have ht_coe : (t.1.toNNReal : ℝ) = t.1 := Real.coe_toNNReal t.1 t.2.1
    have hy_cont : Continuous (fun s : ℝ => (v s.toNNReal).val k j) :=
      (continuous_vel_coord k j).comp (hv.1.comp continuous_real_toNNReal)
    have hg_cont : Continuous (fun s : ℝ => f.val k j - advection (v s.toNNReal) k j) :=
      continuous_const.sub ((continuous_advection_coord k j).comp (hv.1.comp continuous_real_toNNReal))
    have hode_r : ∀ r ∈ Set.Icc (0 : ℝ) t.1,
        (v r.toNNReal).val k j = (v (0 : ℝ).toNNReal).val k j +
          ∫ s in (0 : ℝ)..r, (-((ν * eigenvalue k ^ (17 / 12 : ℝ) : ℝ) : ℂ) * (v s.toNNReal).val k j +
            (f.val k j - advection (v s.toNNReal) k j)) := by
      intro r hr
      have h := (hv.2.2 r.toNNReal k j).2
      rw [Real.coe_toNNReal r hr.1] at h
      rw [Real.toNNReal_zero, hv.2.1, h]
      congr 1; refine intervalIntegral.integral_congr fun s _ => by ring
    have hd := ode_integral_to_duhamel_of_integrable (lam := ν * eigenvalue k ^ (17 / 12 : ℝ))
      (T := t.1) t.2.1 (z := fun s => (v s.toNNReal).val k j)
      (g := fun s => f.val k j - advection (v s.toNNReal) k j)
      hy_cont.continuousOn (hg_cont.intervalIntegrable (μ := volume) 0 t.1) hode_r t.1 ⟨t.2.1, le_rfl⟩
    rw [Real.toNNReal_zero, hv.2.1] at hd
    change (heatSemigroup ν (17 / 12) (le_of_lt hν) t.1.toNNReal u₀).val k j +
      (duhamelForce ν (17 / 12) hν (by norm_num) f t.1.toNNReal).val k j -
      (katoDuhamelAdv hν hMK_nn b t).val k j = (v t.1.toNNReal).val k j
    rw [katoDuhamelAdv_apply_coord, hd]
    have hheat : (heatSemigroup ν (17 / 12) (le_of_lt hν) t.1.toNNReal u₀).val k j =
        (Real.exp (-(ν * eigenvalue k ^ (17 / 12 : ℝ)) * t.1) : ℂ) * u₀.val k j := by
      change (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * (t.1.toNNReal : ℝ)) : ℂ) * u₀.val k j = _
      rw [ht_coe]; congr 2; ring
    have hforce := duhamelForce_mode_eq_integral (ν := ν) (β := 17 / 12) hν (by norm_num) f t.1.toNNReal k j
    rw [ht_coe] at hforce
    have hadv : advDuhamelCoeff ν (extendPath τ b.toFun) t.1 k j =
        ∫ s in (0 : ℝ)..t.1, (Real.exp (-(ν * eigenvalue k ^ (17 / 12 : ℝ)) * (t.1 - s)) : ℂ) *
          advection (v s.toNNReal) k j := by
      unfold advDuhamelCoeff; change (∫ s in (0 : ℝ)..t.1, _) = _
      refine intervalIntegral.integral_congr fun s hs => ?_
      rw [Set.uIcc_of_le t.2.1] at hs
      have hs_le : s.toNNReal ≤ τ := by
        change (s.toNNReal : ℝ) ≤ (τ : ℝ); rw [Real.coe_toNNReal s hs.1]; exact le_trans hs.2 t.2.2
      rw [extendPath_eq_of_le τ b.toFun hs_le]
      have harg : (b.toFun ⟨(s.toNNReal : ℝ), ⟨s.toNNReal.coe_nonneg, NNReal.coe_le_coe.mpr hs_le⟩⟩) = v s.toNNReal := by
        change v (s.toNNReal : ℝ).toNNReal = v s.toNNReal; rw [Real.toNNReal_coe]
      rw [harg]; congr 2; ring
    have hint1 : IntervalIntegrable (fun s : ℝ =>
        (Real.exp (-(ν * eigenvalue k ^ (17 / 12 : ℝ)) * (t.1 - s)) : ℂ) * f.val k j) volume 0 t.1 :=
      ((Complex.continuous_ofReal.comp (Real.continuous_exp.comp
        (continuous_const.mul (continuous_const.sub continuous_id)))).mul continuous_const).intervalIntegrable 0 t.1
    have hint2 : IntervalIntegrable (fun s : ℝ =>
        (Real.exp (-(ν * eigenvalue k ^ (17 / 12 : ℝ)) * (t.1 - s)) : ℂ) * advection (v s.toNNReal) k j) volume 0 t.1 :=
      ((Complex.continuous_ofReal.comp (Real.continuous_exp.comp
        (continuous_const.mul (continuous_const.sub continuous_id)))).mul
        ((continuous_advection_coord k j).comp (hv.1.comp continuous_real_toNNReal))).intervalIntegrable 0 t.1
    have hforce2 : (∫ s in (0 : ℝ)..t.1, (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * (t.1 - s)) : ℂ) * f.val k j) =
        ∫ s in (0 : ℝ)..t.1, (Real.exp (-(ν * eigenvalue k ^ (17 / 12 : ℝ)) * (t.1 - s)) : ℂ) * f.val k j :=
      intervalIntegral.integral_congr fun s _ => by congr 2; ring
    rw [hheat, hforce, hforce2, hadv, add_sub_assoc, ← intervalIntegral.integral_sub hint1 hint2]
    congr 1; refine intervalIntegral.integral_congr fun s _ => by ring
  obtain ⟨b₁, hb₁_val, hb₁_fix⟩ := hmk v₁ h1 hMv1
  obtain ⟨b₂, hb₂_val, hb₂_fix⟩ := hmk v₂ h2 hMv2
  letI : Nonempty (KatoBall τ M₀ M_K) := ⟨b₁⟩
  have huniq := (katoOp_contracting hν f u₀ hM0_cond hMK_cond le_rfl).fixedPoint_unique hb₁_fix
  have huniq2 := (katoOp_contracting hν f u₀ hM0_cond hMK_cond le_rfl).fixedPoint_unique hb₂_fix
  have hbeq : b₁ = b₂ := huniq.trans huniq2.symm
  refine ⟨τ, hτ_pos, fun t ht => ?_⟩
  have ht_mem : (t : ℝ) ∈ Set.Icc (0 : ℝ) (τ : ℝ) := ⟨t.coe_nonneg, NNReal.coe_le_coe.mpr ht⟩
  have hval := congrArg (fun x : KatoBall τ M₀ M_K => x.toFun ⟨(t : ℝ), ht_mem⟩) hbeq
  rw [hb₁_val, hb₂_val, Real.toNNReal_coe] at hval
  exact hval

/-- Helper: shifting a true-NS trajectory forward by `t₀` gives a true-NS trajectory from `v t₀`. -/
lemma isTrajectory_shift {ν : ℝ} {f u₀ : Velocity} {v : ℝ≥0 → Velocity}
    (hv : IsTrajectory ν (17 / 12) f advection u₀ v) (t₀ : ℝ≥0) :
    IsTrajectory ν (17 / 12) f advection (v t₀) (fun r => v (t₀ + r)) := by
  refine ⟨hv.1.comp (continuous_const.add continuous_id), by dsimp only; rw [add_zero], fun r k j => ?_⟩
  let rhs : ℝ → ℂ := fun s =>
    f.val k j - ((ν * eigenvalue k ^ (17 / 12 : ℝ) : ℝ) : ℂ) * (v s.toNNReal).val k j -
      advection (v s.toNNReal) k j
  have hrhs_cont : Continuous rhs :=
    (continuous_const.sub (continuous_const.mul ((continuous_vel_coord k j).comp (hv.1.comp continuous_real_toNNReal)))).sub
      ((continuous_advection_coord k j).comp (hv.1.comp continuous_real_toNNReal))
  have hrhs_shift_cont : Continuous (fun s : ℝ =>
      f.val k j - ((ν * eigenvalue k ^ (17 / 12 : ℝ) : ℝ) : ℂ) * (v (t₀ + s.toNNReal)).val k j -
        advection (v (t₀ + s.toNNReal)) k j) :=
    (continuous_const.sub (continuous_const.mul ((continuous_vel_coord k j).comp
      (hv.1.comp (continuous_const.add continuous_real_toNNReal))))).sub
      ((continuous_advection_coord k j).comp (hv.1.comp (continuous_const.add continuous_real_toNNReal)))
  refine ⟨hrhs_shift_cont.intervalIntegrable 0 (r : ℝ), ?_⟩
  have h1 := (hv.2.2 t₀ k j).2
  have h2 := (hv.2.2 (t₀ + r) k j).2
  have hadd : ((t₀ + r : ℝ≥0) : ℝ) = (t₀ : ℝ) + (r : ℝ) := NNReal.coe_add t₀ r
  rw [hadd] at h2
  have hsplit := intervalIntegral.integral_add_adjacent_intervals
    (hrhs_cont.intervalIntegrable (μ := volume) 0 (t₀ : ℝ))
    (hrhs_cont.intervalIntegrable (μ := volume) (t₀ : ℝ) ((t₀ : ℝ) + (r : ℝ)))
  have hcomp := intervalIntegral.integral_comp_add_left rhs (t₀ : ℝ) (a := (0 : ℝ)) (b := (r : ℝ))
  rw [add_zero] at hcomp
  have hcongr : (∫ s in (0 : ℝ)..(r : ℝ), rhs ((t₀ : ℝ) + s)) =
      ∫ s in (0 : ℝ)..(r : ℝ), (f.val k j - ((ν * eigenvalue k ^ (17 / 12 : ℝ) : ℝ) : ℂ) *
        (v (t₀ + s.toNNReal)).val k j - advection (v (t₀ + s.toNNReal)) k j) := by
    refine intervalIntegral.integral_congr fun s hs => ?_
    rw [Set.uIcc_of_le r.coe_nonneg] at hs
    have hnn : ((t₀ : ℝ) + s).toNNReal = t₀ + s.toNNReal := by
      apply Subtype.ext; change (((t₀ : ℝ) + s).toNNReal : ℝ) = (t₀ : ℝ) + (s.toNNReal : ℝ)
      rw [Real.coe_toNNReal _ (add_nonneg t₀.coe_nonneg hs.1), Real.coe_toNNReal _ hs.1]
    dsimp only [rhs]; rw [hnn]
  have h1' : (v t₀).val k j = u₀.val k j + ∫ s in (0 : ℝ)..(t₀ : ℝ), rhs s := h1
  have h2' : (v (t₀ + r)).val k j = u₀.val k j + ∫ s in (0 : ℝ)..((t₀ : ℝ) + (r : ℝ)), rhs s := h2
  change (v (t₀ + r)).val k j = (v t₀).val k j + ∫ s in (0 : ℝ)..(r : ℝ), _
  rw [← hcongr, hcomp, h2', h1', add_assoc, hsplit]

/-- GLOBAL UNIQUENESS: any two true-NS trajectories from `u₀` are identical for all `t : ℝ≥0`! -/
theorem trueNS_global_unique {ν : ℝ} (hν : 0 < ν) {f u₀ : Velocity}
    {v₁ v₂ : ℝ≥0 → Velocity}
    (h1 : IsTrajectory ν (17 / 12) f advection u₀ v₁)
    (h2 : IsTrajectory ν (17 / 12) f advection u₀ v₂) :
    v₁ = v₂ := by
  by_contra hne
  have hex : ∃ t : ℝ≥0, v₁ t ≠ v₂ t := by
    by_contra hall; push Not at hall; exact hne (funext hall)
  let S_diff : Set ℝ := {t : ℝ | 0 ≤ t ∧ v₁ t.toNNReal ≠ v₂ t.toNNReal}
  have hS_ne : S_diff.Nonempty := by
    rcases hex with ⟨t, ht⟩
    exact ⟨(t : ℝ), t.coe_nonneg, by rwa [Real.toNNReal_coe]⟩
  have hS_bdd : BddBelow S_diff := ⟨0, fun _ ht => ht.1⟩
  set t₀_r : ℝ := sInf S_diff
  have ht₀_nn : 0 ≤ t₀_r := le_csInf hS_ne fun _ ht => ht.1
  set t₀ : ℝ≥0 := ⟨t₀_r, ht₀_nn⟩
  -- For all s < t₀_r (with 0 ≤ s), v₁ s = v₂ s
  have hbefore : ∀ s : ℝ≥0, (s : ℝ) < t₀_r → v₁ s = v₂ s := by
    intro s hs
    by_contra hns
    have hmem : (s : ℝ) ∈ S_diff := ⟨s.coe_nonneg, by rwa [Real.toNNReal_coe]⟩
    linarith [csInf_le hS_bdd hmem]
  -- Hence v₁ t₀ = v₂ t₀ (either t₀ = 0, or by continuity from left!)
  have heq_t₀ : v₁ t₀ = v₂ t₀ := by
    rcases eq_or_lt_of_le ht₀_nn with ht0 | ht0_pos
    · have : t₀ = 0 := Subtype.ext ht0.symm
      rw [this, h1.2.1, h2.2.1]
    · let seq : ℕ → ℝ≥0 := fun n => ⟨t₀_r * (1 - 1 / ((n : ℝ) + 2)), by
        have h1 : 1 / ((n : ℝ) + 2) ≤ 1 := (div_le_one (by positivity)).mpr (by linarith [Nat.cast_nonneg (α := ℝ) n])
        exact mul_nonneg (le_of_lt ht0_pos) (by linarith)⟩
      have hseq_lt : ∀ n, (seq n : ℝ) < t₀_r := fun n => by
        change t₀_r * (1 - 1 / ((n : ℝ) + 2)) < t₀_r
        have hpos : 0 < 1 / ((n : ℝ) + 2) := by positivity
        nlinarith
      have hseq_tend : Tendsto seq atTop (𝓝 t₀) := by
        rw [← NNReal.tendsto_coe]
        change Tendsto (fun n : ℕ => t₀_r * (1 - 1 / ((n : ℝ) + 2))) atTop (𝓝 t₀_r)
        have h0 : Tendsto (fun n : ℕ => (1 : ℝ) / ((n : ℝ) + 2)) atTop (𝓝 0) :=
          tendsto_const_nhds.div_atTop (tendsto_natCast_atTop_atTop.atTop_add tendsto_const_nhds)
        have hlim : Tendsto (fun n : ℕ => t₀_r * (1 - (1 : ℝ) / ((n : ℝ) + 2))) atTop (𝓝 (t₀_r * (1 - 0))) :=
          tendsto_const_nhds.mul (tendsto_const_nhds.sub h0)
        simpa only [sub_zero, mul_one] using hlim
      have ht1 := (h1.1.tendsto t₀).comp hseq_tend
      have ht2 := (h2.1.tendsto t₀).comp hseq_tend
      have heq_seq : v₁ ∘ seq = v₂ ∘ seq := funext fun n => hbefore (seq n) (hseq_lt n)
      rw [heq_seq] at ht1
      exact tendsto_nhds_unique ht1 ht2
  -- Shift both trajectories to t₀ and apply local uniqueness!
  have hs1 := isTrajectory_shift h1 t₀
  have hs2 := isTrajectory_shift h2 t₀
  rw [← heq_t₀] at hs2
  obtain ⟨τ, hτ_pos, hloc⟩ := trueNS_local_unique hν hs1 hs2
  -- Contradiction: no element of S_diff can lie in [t₀_r, t₀_r + τ]
  have hge : t₀_r + (τ : ℝ) ≤ t₀_r := by
    refine le_csInf hS_ne fun s hs => ?_
    by_contra hlt; push Not at hlt
    by_cases hle : s < t₀_r
    · exact hs.2 (hbefore s.toNNReal (by rw [Real.coe_toNNReal s hs.1]; exact hle))
    · push Not at hle
      set r : ℝ≥0 := ⟨s - t₀_r, sub_nonneg.mpr hle⟩
      have hr_le : r ≤ τ := by change s - t₀_r ≤ (τ : ℝ); linarith
      have hs_eq : s.toNNReal = t₀ + r := by
        apply Subtype.ext; change (s.toNNReal : ℝ) = t₀_r + (s - t₀_r)
        rw [Real.coe_toNNReal s hs.1]; ring
      exact hs.2 (by rw [hs_eq]; exact hloc r hr_le)
  linarith

/-! ### Section 4: Global True-NS Semigroup, `L²` Energy Decay & Joint Continuity -/

/-- On any compact subinterval `[s₀, t₀] ⊂ (0, T]`, the local Kato fixed point lies uniformly
in `H^{17/12}` (`γ = 17/12, δ = 1, σ = 0, b = 9/17 ⇒ a = 29/34 < 1`). -/
lemma katoFixedPt_sobolev_17_12 {ν : ℝ} (hν : 0 < ν) (f u₀ : Velocity) {M₀ M_K : ℝ} {T : ℝ≥0}
    (hM0 : ‖u₀‖ + ‖f‖ / ν + 1 / 2 ≤ M₀)
    (hMK : katoCHeat ν * ‖u₀‖ + ‖f‖ / ν + 1 / 2 ≤ M_K)
    (hT_le : T ≤ katoTimeOf hν M_K) :
    ∀ s₀ t₀ : ℝ, 0 < s₀ → s₀ ≤ t₀ → t₀ ≤ (T : ℝ) →
      ∃ C : ℝ, ∀ t : ℝ≥0, s₀ ≤ (t : ℝ) → (t : ℝ) ≤ t₀ →
        HasSobolev (17 / 12) (extendPath T (katoFixedPt hν f u₀ hM0 hMK hT_le).toFun t) ∧
        sobolevSq (17 / 12) (extendPath T (katoFixedPt hν f u₀ hM0 hMK hT_le).toFun t) ≤ C := by
  intro s₀ t₀ hs₀ hs₀t₀ ht₀T
  have hMK_nn : 0 ≤ M_K := by
    have := katoCHeat_pos hν
    have : 0 ≤ katoCHeat ν * ‖u₀‖ := by positivity
    have : 0 ≤ ‖f‖ / ν := by positivity
    linarith
  set u := katoFixedPt hν f u₀ hM0 hMK hT_le
  set p17 : ℝ := ((17 / 12 : ℝ) + 1) / (17 / 12 : ℝ)
  set a17 : ℝ := ((17 / 12 : ℝ) + 1) / (17 / 6 : ℝ)
  set C_peak17 : ℝ := Real.sqrt (max 1 (p17 ^ p17)) * (2 * ν) ^ (-a17)
  set C_beta17 : ℝ := 2 ^ (a17 + (9 / 17 : ℝ) - 1) * (1 / (1 - a17) + 1 / (1 - (9 / 17 : ℝ)))
  set C_heat : ℝ := Real.sqrt (max 1 (((17 / 12 : ℝ) / (17 / 12 : ℝ)) ^ ((17 / 12 : ℝ) / (17 / 12 : ℝ)))) *
    (2 * ν * s₀) ^ (-(17 / 12 : ℝ) / (2 * (17 / 12 : ℝ))) * ‖u₀‖
  set C_adv : ℝ := C_peak17 * C_beta17 * (sobolev34Const * M_K ^ 2) * s₀ ^ ((1 : ℝ) - a17 - 9 / 17)
  set B : ℝ := C_heat + ‖f‖ / ν + C_adv
  refine ⟨B ^ 2, fun t ht1 ht2 => ?_⟩
  have ht_pos : 0 < (t : ℝ) := lt_of_lt_of_le hs₀ ht1
  have ht_le_T : t ≤ T := by change (t : ℝ) ≤ (T : ℝ); exact le_trans ht2 ht₀T
  have ht_mem : (t : ℝ) ∈ Set.Icc (0 : ℝ) (T : ℝ) := ⟨t.coe_nonneg, le_trans ht2 ht₀T⟩
  rw [extendPath_eq_of_le T u.toFun ht_le_T]
  have hfix := congrArg (fun x : KatoBall T M₀ M_K => x.toFun ⟨(t : ℝ), ht_mem⟩)
    (katoFixedPt_isFixedPt hν f u₀ hM0 hMK hT_le)
  have hdecomp : u.toFun ⟨(t : ℝ), ht_mem⟩ =
      heatSemigroup ν (17 / 12) (le_of_lt hν) t u₀ +
      duhamelForce ν (17 / 12) hν (by norm_num) f t -
      katoDuhamelAdv hν hMK_nn u ⟨(t : ℝ), ht_mem⟩ := by
    rw [← hfix]
    change heatSemigroup ν (17 / 12) (le_of_lt hν) (t : ℝ).toNNReal u₀ +
      duhamelForce ν (17 / 12) hν (by norm_num) f (t : ℝ).toNNReal -
      katoDuhamelAdv hν hMK_nn u ⟨(t : ℝ), ht_mem⟩ = _
    rw [Real.toNNReal_coe]
  rw [hdecomp]
  -- 1. Heat semigroup term in H^{17/12}
  have hh := heatSemigroup_sobolev (ν := ν) (β := 17 / 12) (s := 17 / 12)
    hν (by norm_num) (by norm_num) ht_pos u₀
  have hh_bd : sobolevNorm (17 / 12) (heatSemigroup ν (17 / 12) (le_of_lt hν) t u₀) ≤ C_heat := by
    have hpow_le : (2 * ν * (t : ℝ)) ^ (-(17 / 12 : ℝ) / (2 * (17 / 12 : ℝ))) ≤
        (2 * ν * s₀) ^ (-(17 / 12 : ℝ) / (2 * (17 / 12 : ℝ))) :=
      Real.rpow_le_rpow_of_nonpos (by positivity) (by nlinarith) (by norm_num)
    calc sobolevNorm (17 / 12) (heatSemigroup ν (17 / 12) (le_of_lt hν) t u₀)
        ≤ Real.sqrt (max 1 (((17 / 12 : ℝ) / (17 / 12 : ℝ)) ^ ((17 / 12 : ℝ) / (17 / 12 : ℝ)))) *
            (2 * ν * (t : ℝ)) ^ (-(17 / 12 : ℝ) / (2 * (17 / 12 : ℝ))) * ‖u₀‖ := hh.2
      _ ≤ C_heat := mul_le_mul_of_nonneg_right
            (mul_le_mul_of_nonneg_left hpow_le (Real.sqrt_nonneg _)) (norm_nonneg u₀)
  -- 2. Forcing Duhamel term in H^{17/12}
  have hf0 : HasSobolev 0 f := by
    unfold HasSobolev; simp_rw [Real.rpow_zero, one_mul]; exact vel_summable_norm_sq f
  have hforce := duhamelForce_sobolev (ν := ν) (β := 17 / 12) (s := 0) hν (by norm_num) hf0 t
  have hforce17 : HasSobolev (17 / 12) (duhamelForce ν (17 / 12) hν (by norm_num) f t) :=
    hasSobolev_mono (by norm_num : (17 / 12 : ℝ) ≤ 0 + 2 * (17 / 12)) hforce.1
  have hforce_bd : sobolevNorm (17 / 12) (duhamelForce ν (17 / 12) hν (by norm_num) f t) ≤ ‖f‖ / ν := by
    have hf_norm0 : sobolevNorm 0 f = ‖f‖ := by
      unfold sobolevNorm sobolevSq; simp_rw [Real.rpow_zero, one_mul]; rw [← vel_norm_sq, Real.sqrt_sq (norm_nonneg _)]
    have hsn : sobolevNorm (0 + 2 * (17 / 12)) (duhamelForce ν (17 / 12) hν (by norm_num) f t) ≤ sobolevNorm 0 f / ν := by
      unfold sobolevNorm
      calc Real.sqrt (sobolevSq (0 + 2 * (17 / 12)) _)
          ≤ Real.sqrt (1 / ν ^ 2 * sobolevSq 0 f) := Real.sqrt_le_sqrt hforce.2
        _ = Real.sqrt (1 / ν ^ 2) * Real.sqrt (sobolevSq 0 f) := Real.sqrt_mul (by positivity) _
        _ = (1 / ν) * Real.sqrt (sobolevSq 0 f) := by rw [one_div, Real.sqrt_inv, Real.sqrt_sq (le_of_lt hν), one_div]
        _ = Real.sqrt (sobolevSq 0 f) / ν := by ring
    exact le_trans (sobolevNorm_mono (by norm_num) hforce.1) (by rwa [hf_norm0] at hsn)
  -- 3. Nonlinear Duhamel term in H^{17/12}
  have hb := advDuhamelCoeff_sobolev_bound (ν := ν) (γ := 17 / 12) (M_K := M_K) (t := (t : ℝ))
    hν (by norm_num) (by norm_num) hMK_nn ht_pos (extendPath_continuous T u.toFun)
    (fun _ hs => katoBall_extendPath_sob34 u ⟨(t : ℝ), ht_mem⟩ hs)
  have hval : ∀ k, (katoDuhamelAdv hν hMK_nn u ⟨(t : ℝ), ht_mem⟩).val k =
      advDuhamelCoeff ν (extendPath T u.toFun) (t : ℝ) k := fun k => by
    ext j; exact katoDuhamelAdv_apply_coord hν hMK_nn u ⟨(t : ℝ), ht_mem⟩ k j
  have hadv17 : HasSobolev (17 / 12) (katoDuhamelAdv hν hMK_nn u ⟨(t : ℝ), ht_mem⟩) := by
    unfold HasSobolev; simp_rw [hval]; exact hb.1
  have hadv_bd : sobolevNorm (17 / 12) (katoDuhamelAdv hν hMK_nn u ⟨(t : ℝ), ht_mem⟩) ≤ C_adv := by
    have hsn : sobolevNorm (17 / 12) (katoDuhamelAdv hν hMK_nn u ⟨(t : ℝ), ht_mem⟩) =
        Real.sqrt (∑' k, eigenvalue k ^ (17 / 12 : ℝ) * ‖advDuhamelCoeff ν (extendPath T u.toFun) (t : ℝ) k‖ ^ 2) := by
      unfold sobolevNorm sobolevSq; simp_rw [hval]
    rw [hsn]
    have hpow_le : (t : ℝ) ^ ((1 : ℝ) - a17 - 9 / 17) ≤ s₀ ^ ((1 : ℝ) - a17 - 9 / 17) :=
      Real.rpow_le_rpow_of_nonpos hs₀ ht1 (by dsimp only [a17]; norm_num)
    have hC1_nn : 0 ≤ C_peak17 * C_beta17 * (sobolev34Const * M_K ^ 2) := by
      have h1 : 0 ≤ C_peak17 := mul_nonneg (Real.sqrt_nonneg _) (Real.rpow_nonneg (by positivity) _)
      have h2 : 0 ≤ C_beta17 := mul_nonneg (Real.rpow_nonneg (by norm_num) _)
        (add_nonneg (div_nonneg zero_le_one (by dsimp only [a17]; norm_num)) (by norm_num))
      exact mul_nonneg (mul_nonneg h1 h2) (mul_nonneg sobolev34Const_nonneg (sq_nonneg M_K))
    exact le_trans hb.2 (mul_le_mul_of_nonneg_left hpow_le hC1_nn)
  -- Combine all three terms
  have hlin17 := (hasSobolev_add hh.1 hforce17).1
  refine ⟨(hasSobolev_sub hlin17 hadv17).1, ?_⟩
  have hnorm_le : sobolevNorm (17 / 12)
      (heatSemigroup ν (17 / 12) (le_of_lt hν) t u₀ +
        duhamelForce ν (17 / 12) hν (by norm_num) f t -
        katoDuhamelAdv hν hMK_nn u ⟨(t : ℝ), ht_mem⟩) ≤ B := by
    have h1 := sobolevNorm_sub_le hlin17 hadv17
    have h2 := sobolevNorm_add_le hh.1 hforce17
    dsimp only [B]; linarith
  rw [← sobolevNorm_sq]
  exact pow_le_pow_left₀ (sobolevNorm_nonneg _ _) hnorm_le 2

/-- Local `L²` energy decay along `katoFixedPt` on `[0, T]`, directly from `trajectory_l2_energy_decay`! -/
lemma katoFixedPt_l2_decay {ν : ℝ} (hν : 0 < ν) (f u₀ : Velocity) {M₀ M_K : ℝ} {T : ℝ≥0}
    (hM0 : ‖u₀‖ + ‖f‖ / ν + 1 / 2 ≤ M₀)
    (hMK : katoCHeat ν * ‖u₀‖ + ‖f‖ / ν + 1 / 2 ≤ M_K)
    (hT_le : T ≤ katoTimeOf hν M_K) :
    ∀ t : ℝ≥0, t ≤ T →
      ‖extendPath T (katoFixedPt hν f u₀ hM0 hMK hT_le).toFun t‖ ^ 2 ≤
        Real.exp (-ν * (t : ℝ)) * ‖u₀‖ ^ 2 +
          (1 - Real.exp (-ν * (t : ℝ))) * (‖f‖ ^ 2 / ν ^ 2) := by
  set u := katoFixedPt hν f u₀ hM0 hMK hT_le
  refine trajectory_l2_energy_decay hν (by norm_num : (1 : ℝ) < 17 / 12)
    (extendPath_continuous T u.toFun)
    (by rw [extendPath_eq_of_le T u.toFun (zero_le' : (0 : ℝ≥0) ≤ T)]; exact katoFixedPt_zero hν f u₀ hM0 hMK hT_le)
    (fun t ht k j => by
      rw [extendPath_eq_of_le T u.toFun ht]
      exact katoFixedPt_ode hν f u₀ hM0 hMK hT_le ⟨(t : ℝ), ⟨t.coe_nonneg, NNReal.coe_le_coe.mpr ht⟩⟩ k j)
    (katoFixedPt_sobolev_17_12 hν f u₀ hM0 hMK hT_le)

/-- Canonical `L²` absorbing ball radius `R₀ = √(‖f‖² / ν² + 1) ≥ 1`. -/
def trueNSAbsRad (ν : ℝ) (f : Velocity) : ℝ :=
  Real.sqrt (‖f‖ ^ 2 / ν ^ 2 + 1)

lemma trueNSAbsRad_ge_one (ν : ℝ) (f : Velocity) : 1 ≤ trueNSAbsRad ν f := by
  unfold trueNSAbsRad
  rw [← Real.sqrt_one]
  refine Real.sqrt_le_sqrt ?_
  have : 0 ≤ ‖f‖ ^ 2 / ν ^ 2 := by positivity
  linarith

lemma trueNSAbsRad_pos (ν : ℝ) (f : Velocity) : 0 < trueNSAbsRad ν f :=
  lt_of_lt_of_le zero_lt_one (trueNSAbsRad_ge_one ν f)

lemma trueNSAbsRad_sq (ν : ℝ) (f : Velocity) :
    trueNSAbsRad ν f ^ 2 = ‖f‖ ^ 2 / ν ^ 2 + 1 := by
  refine Real.sq_sqrt ?_
  have : 0 ≤ ‖f‖ ^ 2 / ν ^ 2 := by positivity
  linarith

lemma katoM0_of_ball {ν : ℝ} (hν : 0 < ν) (f : Velocity) {R : ℝ} (hR : trueNSAbsRad ν f ≤ R)
    {v : Velocity} (hv : ‖v‖ ≤ R) :
    ‖v‖ + ‖f‖ / ν + 1 / 2 ≤ katoM0 ν f R := by
  unfold katoM0
  have hR_nn : 0 ≤ R := le_trans (le_of_lt (trueNSAbsRad_pos ν f)) hR
  have : 0 ≤ ‖f‖ / ν := by positivity
  linarith

lemma katoMK_of_ball {ν : ℝ} (hν : 0 < ν) (f : Velocity) {R : ℝ} (hR : trueNSAbsRad ν f ≤ R)
    {v : Velocity} (hv : ‖v‖ ≤ R) :
    katoCHeat ν * ‖v‖ + ‖f‖ / ν + 1 / 2 ≤ katoMK ν f R := by
  unfold katoMK
  have hR_nn : 0 ≤ R := le_trans (le_of_lt (trueNSAbsRad_pos ν f)) hR
  have hC := katoCHeat_pos hν
  have hCv : katoCHeat ν * ‖v‖ ≤ katoCHeat ν * R := mul_le_mul_of_nonneg_left hv (le_of_lt hC)
  have : 0 ≤ katoCHeat ν * R := by positivity
  have : 0 ≤ ‖f‖ / ν := by positivity
  linarith

/-- Local Kato fixed point on a ball of radius `R ≥ trueNSAbsRad ν f`, with uniform step time `T(R)`. -/
def katoLocalOfBall {ν : ℝ} (hν : 0 < ν) (f : Velocity) {R : ℝ} (hR : trueNSAbsRad ν f ≤ R)
    (v : Velocity) (hv : ‖v‖ ≤ R) :
    KatoBall (katoTimeOf hν (katoMK ν f R)) (katoM0 ν f R) (katoMK ν f R) :=
  katoFixedPt hν f v (katoM0_of_ball hν f hR hv) (katoMK_of_ball hν f hR hv) le_rfl

lemma katoLocalOfBall_zero {ν : ℝ} (hν : 0 < ν) (f : Velocity) {R : ℝ} (hR : trueNSAbsRad ν f ≤ R)
    (v : Velocity) (hv : ‖v‖ ≤ R) :
    (katoLocalOfBall hν f hR v hv).toFun ⟨0, ⟨le_rfl, (katoTimeOf hν (katoMK ν f R)).coe_nonneg⟩⟩ = v :=
  katoFixedPt_zero hν f v (katoM0_of_ball hν f hR hv) (katoMK_of_ball hν f hR hv) le_rfl

lemma katoLocalOfBall_l2_decay {ν : ℝ} (hν : 0 < ν) (f : Velocity) {R : ℝ} (hR : trueNSAbsRad ν f ≤ R)
    (v : Velocity) (hv : ‖v‖ ≤ R) (t : ℝ≥0) (ht : t ≤ katoTimeOf hν (katoMK ν f R)) :
    ‖extendPath (katoTimeOf hν (katoMK ν f R)) (katoLocalOfBall hν f hR v hv).toFun t‖ ^ 2 ≤
      Real.exp (-ν * (t : ℝ)) * ‖v‖ ^ 2 +
        (1 - Real.exp (-ν * (t : ℝ))) * (‖f‖ ^ 2 / ν ^ 2) :=
  katoFixedPt_l2_decay hν f v (katoM0_of_ball hν f hR hv) (katoMK_of_ball hν f hR hv) le_rfl t ht

lemma katoLocalOfBall_ode {ν : ℝ} (hν : 0 < ν) (f : Velocity) {R : ℝ} (hR : trueNSAbsRad ν f ≤ R)
    (v : Velocity) (hv : ‖v‖ ≤ R)
    (t : Set.Icc (0 : ℝ) (katoTimeOf hν (katoMK ν f R) : ℝ)) (k : Mode) (j : Fin 2) :
    ((katoLocalOfBall hν f hR v hv).toFun t).val k j =
      v.val k j + ∫ s in (0 : ℝ)..t.1,
        (f.val k j - ((ν * eigenvalue k ^ (17 / 12 : ℝ) : ℝ) : ℂ) *
          (extendPath (katoTimeOf hν (katoMK ν f R)) (katoLocalOfBall hν f hR v hv).toFun s.toNNReal).val k j -
          advection (extendPath (katoTimeOf hν (katoMK ν f R)) (katoLocalOfBall hν f hR v hv).toFun s.toNNReal) k j) :=
  katoFixedPt_ode hν f v (katoM0_of_ball hν f hR hv) (katoMK_of_ball hν f hR hv) le_rfl t k j

lemma katoLocalOfBall_norm_le_R {ν : ℝ} (hν : 0 < ν) (f : Velocity) {R : ℝ} (hR : trueNSAbsRad ν f ≤ R)
    (v : Velocity) (hv : ‖v‖ ≤ R) (t : Set.Icc (0 : ℝ) (katoTimeOf hν (katoMK ν f R) : ℝ)) :
    ‖(katoLocalOfBall hν f hR v hv).toFun t‖ ≤ R := by
  have hR_nn : 0 ≤ R := le_trans (le_of_lt (trueNSAbsRad_pos ν f)) hR
  have ht_le : t.1.toNNReal ≤ katoTimeOf hν (katoMK ν f R) := by
    change (t.1.toNNReal : ℝ) ≤ _; rw [Real.coe_toNNReal t.1 t.2.1]; exact t.2.2
  have hdec := katoLocalOfBall_l2_decay hν f hR v hv t.1.toNNReal ht_le
  have heq : extendPath (katoTimeOf hν (katoMK ν f R)) (katoLocalOfBall hν f hR v hv).toFun t.1.toNNReal =
      (katoLocalOfBall hν f hR v hv).toFun t := by
    rw [extendPath_eq_of_le _ _ ht_le]
    congr 1; apply Subtype.ext; exact Real.coe_toNNReal t.1 t.2.1
  rw [heq] at hdec
  have hv2 : ‖v‖ ^ 2 ≤ R ^ 2 := pow_le_pow_left₀ (norm_nonneg v) hv 2
  have hf2 : ‖f‖ ^ 2 / ν ^ 2 ≤ R ^ 2 := by
    have h1 : trueNSAbsRad ν f ^ 2 ≤ R ^ 2 := pow_le_pow_left₀ (le_of_lt (trueNSAbsRad_pos ν f)) hR 2
    rw [trueNSAbsRad_sq] at h1; linarith
  have hexp_pos : 0 ≤ Real.exp (-ν * (t.1.toNNReal : ℝ)) := le_of_lt (Real.exp_pos _)
  have hexp_le1 : Real.exp (-ν * (t.1.toNNReal : ℝ)) ≤ 1 :=
    Real.exp_le_one_iff.mpr (by nlinarith [t.1.toNNReal.coe_nonneg])
  have hsq : ‖(katoLocalOfBall hν f hR v hv).toFun t‖ ^ 2 ≤ R ^ 2 := by
    calc ‖(katoLocalOfBall hν f hR v hv).toFun t‖ ^ 2
        ≤ Real.exp (-ν * (t.1.toNNReal : ℝ)) * ‖v‖ ^ 2 +
            (1 - Real.exp (-ν * (t.1.toNNReal : ℝ))) * (‖f‖ ^ 2 / ν ^ 2) := hdec
      _ ≤ Real.exp (-ν * (t.1.toNNReal : ℝ)) * R ^ 2 +
            (1 - Real.exp (-ν * (t.1.toNNReal : ℝ))) * R ^ 2 :=
          add_le_add (mul_le_mul_of_nonneg_left hv2 hexp_pos)
            (mul_le_mul_of_nonneg_left hf2 (by linarith))
      _ = R ^ 2 := by ring
  nlinarith [norm_nonneg ((katoLocalOfBall hν f hR v hv).toFun t)]

/-- Lipschitz dependence of `katoLocalOfBall` on initial data `v₁, v₂` in the ball of radius `R`! -/
lemma katoLocalOfBall_dist_le {ν : ℝ} (hν : 0 < ν) (f : Velocity) {R : ℝ} (hR : trueNSAbsRad ν f ≤ R)
    {v₁ v₂ : Velocity} (hv₁ : ‖v₁‖ ≤ R) (hv₂ : ‖v₂‖ ≤ R) :
    dist (katoLocalOfBall hν f hR v₁ hv₁) (katoLocalOfBall hν f hR v₂ hv₂) ≤
      (2 * max 1 (katoCHeat ν)) * dist v₁ v₂ := by
  set M₀ := katoM0 ν f R
  set M_K := katoMK ν f R
  set T := katoTimeOf hν M_K
  have hR_nn : 0 ≤ R := le_trans (le_of_lt (trueNSAbsRad_pos ν f)) hR
  have hM0_1 : ‖v₁‖ + ‖f‖ / ν + 1 / 2 ≤ M₀ := katoM0_of_ball hν f hR hv₁
  have hM0_2 : ‖v₂‖ + ‖f‖ / ν + 1 / 2 ≤ M₀ := katoM0_of_ball hν f hR hv₂
  have hMK_1 : katoCHeat ν * ‖v₁‖ + ‖f‖ / ν + 1 / 2 ≤ M_K := katoMK_of_ball hν f hR hv₁
  have hMK_2 : katoCHeat ν * ‖v₂‖ + ‖f‖ / ν + 1 / 2 ≤ M_K := katoMK_of_ball hν f hR hv₂
  set b₁ := katoLocalOfBall hν f hR v₁ hv₁
  set b₂ := katoLocalOfBall hν f hR v₂ hv₂
  have hfix1 : katoOp hν f v₁ hM0_1 hMK_1 le_rfl b₁ = b₁ := katoFixedPt_isFixedPt hν f v₁ hM0_1 hMK_1 le_rfl
  have hfix2 : katoOp hν f v₂ hM0_2 hMK_2 le_rfl b₂ = b₂ := katoFixedPt_isFixedPt hν f v₂ hM0_2 hMK_2 le_rfl
  have hmid : dist (katoOp hν f v₁ hM0_1 hMK_1 le_rfl b₁) (katoOp hν f v₂ hM0_2 hMK_2 le_rfl b₁) ≤
      max 1 (katoCHeat ν) * dist v₁ v₂ := by
    have hc_nn : 0 ≤ max 1 (katoCHeat ν) * dist v₁ v₂ :=
      mul_nonneg (le_trans zero_le_one (le_max_left _ _)) dist_nonneg
    rw [katoBall_dist_le_iff _ _ hc_nn]
    have hdiff_eq : ∀ t : Set.Icc (0 : ℝ) (T : ℝ),
        (katoOp hν f v₁ hM0_1 hMK_1 le_rfl b₁).toFun t -
          (katoOp hν f v₂ hM0_2 hMK_2 le_rfl b₁).toFun t =
        heatSemigroup ν (17 / 12) (le_of_lt hν) t.1.toNNReal (v₁ - v₂) := fun t => by
      dsimp only [katoOp, ContinuousMap.coe_mk]
      rw [map_sub]; abel
    refine ⟨fun t => ?_, fun t ht => ?_⟩
    · rw [hdiff_eq t]
      calc ‖heatSemigroup ν (17 / 12) (le_of_lt hν) t.1.toNNReal (v₁ - v₂)‖
          ≤ ‖v₁ - v₂‖ := heatSemigroup_norm_le ν (17 / 12) (le_of_lt hν) _ _
        _ = 1 * dist v₁ v₂ := by rw [one_mul, dist_eq_norm]
        _ ≤ max 1 (katoCHeat ν) * dist v₁ v₂ := mul_le_mul_of_nonneg_right (le_max_left _ _) dist_nonneg
    · rw [hdiff_eq t]
      have ht_coe : (t.1.toNNReal : ℝ) = t.1 := Real.coe_toNNReal t.1 t.2.1
      have ht_pos : 0 < (t.1.toNNReal : ℝ) := by rw [ht_coe]; exact ht
      have hh := heatSemigroup_sobolev (ν := ν) (β := 17 / 12) (s := 3 / 4)
        hν (by norm_num) (by norm_num) ht_pos (v₁ - v₂)
      have h1 := hh.2
      rw [show (3 / 4 : ℝ) / (17 / 12 : ℝ) = 9 / 17 by norm_num,
        show -(3 / 4 : ℝ) / (2 * (17 / 12 : ℝ)) = -(9 / 34 : ℝ) by norm_num,
        Real.mul_rpow (by positivity : (0 : ℝ) ≤ 2 * ν) (le_of_lt ht_pos), ht_coe] at h1
      have hcan : t.1 ^ (9 / 34 : ℝ) * t.1 ^ (-(9 / 34 : ℝ)) = 1 := by
        rw [← Real.rpow_add ht, add_neg_cancel, Real.rpow_zero]
      calc t.1 ^ (9 / 34 : ℝ) * sobolevNorm (3 / 4) (heatSemigroup ν (17 / 12) (le_of_lt hν) t.1.toNNReal (v₁ - v₂))
          ≤ t.1 ^ (9 / 34 : ℝ) * (Real.sqrt (max 1 ((9 / 17 : ℝ) ^ (9 / 17 : ℝ))) *
              ((2 * ν) ^ (-(9 / 34 : ℝ)) * t.1 ^ (-(9 / 34 : ℝ))) * ‖v₁ - v₂‖) :=
            mul_le_mul_of_nonneg_left h1 (Real.rpow_nonneg (le_of_lt ht) _)
        _ = (Real.sqrt (max 1 ((9 / 17 : ℝ) ^ (9 / 17 : ℝ))) * (2 * ν) ^ (-(9 / 34 : ℝ))) *
              (t.1 ^ (9 / 34 : ℝ) * t.1 ^ (-(9 / 34 : ℝ))) * dist v₁ v₂ := by rw [dist_eq_norm]; ring
        _ = katoCHeat ν * dist v₁ v₂ := by rw [hcan, mul_one]; rfl
        _ ≤ max 1 (katoCHeat ν) * dist v₁ v₂ := mul_le_mul_of_nonneg_right (le_max_right _ _) dist_nonneg
  have hcon := (katoOp_contracting hν f v₂ hM0_2 hMK_2 le_rfl).2.dist_le_mul b₁ b₂
  have hhalf : ((1 / 2 : ℝ≥0) : ℝ) = 1 / 2 := by norm_num
  rw [hhalf] at hcon
  have htri : dist b₁ b₂ ≤ max 1 (katoCHeat ν) * dist v₁ v₂ + (1 / 2 : ℝ) * dist b₁ b₂ := by
    calc dist b₁ b₂
        = dist (katoOp hν f v₁ hM0_1 hMK_1 le_rfl b₁) (katoOp hν f v₂ hM0_2 hMK_2 le_rfl b₂) := by
          rw [hfix1, hfix2]
      _ ≤ dist (katoOp hν f v₁ hM0_1 hMK_1 le_rfl b₁) (katoOp hν f v₂ hM0_2 hMK_2 le_rfl b₁) +
          dist (katoOp hν f v₂ hM0_2 hMK_2 le_rfl b₁) (katoOp hν f v₂ hM0_2 hMK_2 le_rfl b₂) :=
          dist_triangle _ _ _
      _ ≤ max 1 (katoCHeat ν) * dist v₁ v₂ + (1 / 2 : ℝ) * dist b₁ b₂ := add_le_add hmid hcon
  linarith

/-- Single step map on `{v : Velocity // ‖v‖ ≤ R}` advancing by `T(R) = katoTimeOf hν (katoMK ν f R)`. -/
def ballStep {ν : ℝ} (hν : 0 < ν) (f : Velocity) {R : ℝ} (hR : trueNSAbsRad ν f ≤ R) :
    {v : Velocity // ‖v‖ ≤ R} → {v : Velocity // ‖v‖ ≤ R} :=
  fun x =>
    ⟨(katoLocalOfBall hν f hR x.1 x.2).toFun
        ⟨(katoTimeOf hν (katoMK ν f R) : ℝ), ⟨(katoTimeOf hν (katoMK ν f R)).coe_nonneg, le_rfl⟩⟩,
      katoLocalOfBall_norm_le_R hν f hR x.1 x.2 _⟩

lemma ballStep_iterate_dist_le {ν : ℝ} (hν : 0 < ν) (f : Velocity) {R : ℝ} (hR : trueNSAbsRad ν f ≤ R)
    (n : ℕ) (x y : {v : Velocity // ‖v‖ ≤ R}) :
    dist (((ballStep hν f hR)^[n] x).1) (((ballStep hν f hR)^[n] y).1) ≤
      (2 * max 1 (katoCHeat ν)) ^ n * dist x.1 y.1 := by
  induction n with
  | zero =>
    simp only [Function.iterate_zero, id_eq, pow_zero, one_mul, le_rfl]
  | succ k ih =>
    rw [Function.iterate_succ_apply', Function.iterate_succ_apply', pow_succ', mul_assoc]
    have hstep : dist ((ballStep hν f hR ((ballStep hν f hR)^[k] x)).1)
        ((ballStep hν f hR ((ballStep hν f hR)^[k] y)).1) ≤
        (2 * max 1 (katoCHeat ν)) * dist (((ballStep hν f hR)^[k] x).1) (((ballStep hν f hR)^[k] y).1) := by
      calc dist _ _
          ≤ dist (katoLocalOfBall hν f hR ((ballStep hν f hR)^[k] x).1 ((ballStep hν f hR)^[k] x).2).toFun
              (katoLocalOfBall hν f hR ((ballStep hν f hR)^[k] y).1 ((ballStep hν f hR)^[k] y).2).toFun :=
            ContinuousMap.dist_apply_le_dist _
        _ ≤ dist (katoLocalOfBall hν f hR ((ballStep hν f hR)^[k] x).1 ((ballStep hν f hR)^[k] x).2)
              (katoLocalOfBall hν f hR ((ballStep hν f hR)^[k] y).1 ((ballStep hν f hR)^[k] y).2) :=
            katoBall_dist_toFun_le _ _
        _ ≤ (2 * max 1 (katoCHeat ν)) * dist (((ballStep hν f hR)^[k] x).1) (((ballStep hν f hR)^[k] y).1) :=
            katoLocalOfBall_dist_le hν f hR _ _
    exact le_trans hstep (mul_le_mul_of_nonneg_left ih
      (mul_nonneg (by norm_num) (le_trans zero_le_one (le_max_left _ _))))

/-- Global glued trajectory starting at `u₀` with `‖u₀‖ ≤ R` (`R ≥ trueNSAbsRad ν f`). -/
def ballTraj {ν : ℝ} (hν : 0 < ν) (f : Velocity) {R : ℝ} (hR : trueNSAbsRad ν f ≤ R)
    (u₀ : Velocity) (hu₀ : ‖u₀‖ ≤ R) : ℝ≥0 → Velocity :=
  fun t =>
    let T_R := katoTimeOf hν (katoMK ν f R)
    let n := Nat.floor ((t : ℝ) / (T_R : ℝ))
    let r : ℝ := (t : ℝ) - (n : ℝ) * (T_R : ℝ)
    have hT_R : 0 < (T_R : ℝ) := katoTimeOf_pos hν (katoMK ν f R)
    have hr1 : 0 ≤ r := by
      have hle : (n : ℝ) ≤ (t : ℝ) / (T_R : ℝ) := Nat.floor_le (div_nonneg t.coe_nonneg (le_of_lt hT_R))
      have := (le_div_iff₀ hT_R).mp hle; dsimp [r]; linarith
    have hr2 : r ≤ (T_R : ℝ) := by
      have hlt : (t : ℝ) / (T_R : ℝ) < (n : ℝ) + 1 := Nat.lt_floor_add_one _
      have := (div_lt_iff₀ hT_R).mp hlt; dsimp [r]; linarith
    let xn := (ballStep hν f hR)^[n] ⟨u₀, hu₀⟩
    (katoLocalOfBall hν f hR xn.1 xn.2).toFun ⟨r, ⟨hr1, hr2⟩⟩

lemma ballTraj_on_interval {ν : ℝ} (hν : 0 < ν) (f : Velocity) {R : ℝ} (hR : trueNSAbsRad ν f ≤ R)
    (u₀ : Velocity) (hu₀ : ‖u₀‖ ≤ R) (n : ℕ) (t : ℝ≥0)
    (h1 : (n : ℝ) * (katoTimeOf hν (katoMK ν f R) : ℝ) ≤ (t : ℝ))
    (h2 : (t : ℝ) ≤ ((n + 1 : ℕ) : ℝ) * (katoTimeOf hν (katoMK ν f R) : ℝ)) :
    ballTraj hν f hR u₀ hu₀ t =
      (katoLocalOfBall hν f hR (((ballStep hν f hR)^[n] ⟨u₀, hu₀⟩).1)
        (((ballStep hν f hR)^[n] ⟨u₀, hu₀⟩).2)).toFun
        ⟨(t : ℝ) - (n : ℝ) * (katoTimeOf hν (katoMK ν f R) : ℝ),
          ⟨by linarith, by push_cast at h2; linarith⟩⟩ := by
  set T_R := katoTimeOf hν (katoMK ν f R)
  have hT_R : 0 < (T_R : ℝ) := katoTimeOf_pos hν (katoMK ν f R)
  have harg : ∀ (m₁ m₂ : ℕ) (_ : m₁ = m₂) (r₁ r₂ : ℝ)
      (hr₁ : r₁ ∈ Set.Icc (0 : ℝ) (T_R : ℝ)) (hr₂ : r₂ ∈ Set.Icc (0 : ℝ) (T_R : ℝ)),
      r₁ = r₂ →
        (katoLocalOfBall hν f hR (((ballStep hν f hR)^[m₁] ⟨u₀, hu₀⟩).1)
          (((ballStep hν f hR)^[m₁] ⟨u₀, hu₀⟩).2)).toFun ⟨r₁, hr₁⟩ =
        (katoLocalOfBall hν f hR (((ballStep hν f hR)^[m₂] ⟨u₀, hu₀⟩).1)
          (((ballStep hν f hR)^[m₂] ⟨u₀, hu₀⟩).2)).toFun ⟨r₂, hr₂⟩ := by
    rintro m₁ _ rfl r₁ _ hr₁ hr₂ rfl; rfl
  rcases lt_or_eq_of_le h2 with hlt | heq
  · have hfl : Nat.floor ((t : ℝ) / (T_R : ℝ)) = n := by
      rw [Nat.floor_eq_iff (div_nonneg t.coe_nonneg (le_of_lt hT_R))]
      refine ⟨(le_div_iff₀ hT_R).mpr h1, (div_lt_iff₀ hT_R).mpr ?_⟩
      push_cast at hlt; linarith
    exact harg _ n hfl _ _ _ _ (by rw [hfl])
  · have hfl : Nat.floor ((t : ℝ) / (T_R : ℝ)) = n + 1 := by
      rw [Nat.floor_eq_iff (div_nonneg t.coe_nonneg (le_of_lt hT_R))]
      rw [heq, mul_div_cancel_right₀ _ (ne_of_gt hT_R)]
      exact ⟨le_rfl, by push_cast; linarith⟩
    have hr0 : (t : ℝ) - ((Nat.floor ((t : ℝ) / (T_R : ℝ)) : ℕ) : ℝ) * (T_R : ℝ) = 0 := by
      rw [hfl, heq]; ring
    have h1eq := harg _ (n + 1) hfl _ 0
      (by rw [hr0]; exact ⟨le_rfl, T_R.coe_nonneg⟩) ⟨le_rfl, T_R.coe_nonneg⟩ hr0
    have h2eq := harg n n rfl (T_R : ℝ) ((t : ℝ) - (n : ℝ) * (T_R : ℝ))
      ⟨T_R.coe_nonneg, le_rfl⟩ ⟨by linarith, by push_cast at h2; linarith⟩
      (by rw [heq]; push_cast; ring)
    calc ballTraj hν f hR u₀ hu₀ t
        = (katoLocalOfBall hν f hR (((ballStep hν f hR)^[n + 1] ⟨u₀, hu₀⟩).1)
            (((ballStep hν f hR)^[n + 1] ⟨u₀, hu₀⟩).2)).toFun ⟨0, ⟨le_rfl, T_R.coe_nonneg⟩⟩ := h1eq
      _ = (((ballStep hν f hR)^[n + 1] ⟨u₀, hu₀⟩).1) := katoLocalOfBall_zero hν f hR _ _
      _ = (katoLocalOfBall hν f hR (((ballStep hν f hR)^[n] ⟨u₀, hu₀⟩).1)
            (((ballStep hν f hR)^[n] ⟨u₀, hu₀⟩).2)).toFun ⟨(T_R : ℝ), ⟨T_R.coe_nonneg, le_rfl⟩⟩ :=
          congrArg Subtype.val (Function.iterate_succ_apply' (ballStep hν f hR) n ⟨u₀, hu₀⟩)
      _ = _ := h2eq

lemma ballTraj_isTrajectory {ν : ℝ} (hν : 0 < ν) (f : Velocity) {R : ℝ} (hR : trueNSAbsRad ν f ≤ R)
    (u₀ : Velocity) (hu₀ : ‖u₀‖ ≤ R) :
    IsTrajectory ν (17 / 12) f advection u₀ (ballTraj hν f hR u₀ hu₀) := by
  set T_R := katoTimeOf hν (katoMK ν f R)
  have hT_R : 0 < (T_R : ℝ) := katoTimeOf_pos hν (katoMK ν f R)
  -- 1. Continuity on [0, ∞)
  have hcont : Continuous (ballTraj hν f hR u₀ hu₀) := by
    have hon : ∀ N : ℕ, ContinuousOn (ballTraj hν f hR u₀ hu₀) {t : ℝ≥0 | (t : ℝ) ≤ (N : ℝ) * (T_R : ℝ)} := by
      intro N
      induction N with
      | zero =>
        intro t ht
        have ht0 : t = 0 := by
          apply Subtype.ext; change (t : ℝ) = 0
          have : (t : ℝ) ≤ 0 := by simpa using ht
          linarith [t.coe_nonneg]
        subst ht0
        exact continuousWithinAt_singleton.mono fun x hx => by
          apply Subtype.ext; change (x : ℝ) = 0
          have hx0 : (x : ℝ) ≤ 0 := by simpa using hx
          linarith [x.coe_nonneg]
      | succ n ih =>
        let A : Set ℝ≥0 := {t : ℝ≥0 | (t : ℝ) ≤ (n : ℝ) * (T_R : ℝ)}
        let B : Set ℝ≥0 := {t : ℝ≥0 | (n : ℝ) * (T_R : ℝ) ≤ (t : ℝ) ∧ (t : ℝ) ≤ ((n + 1 : ℕ) : ℝ) * (T_R : ℝ)}
        have hA_closed : IsClosed A := isClosed_le NNReal.continuous_coe continuous_const
        have hB_closed : IsClosed B :=
          (isClosed_le continuous_const NNReal.continuous_coe).inter
            (isClosed_le NNReal.continuous_coe continuous_const)
        have hB_cont : ContinuousOn (ballTraj hν f hR u₀ hu₀) B := by
          let xn := (ballStep hν f hR)^[n] ⟨u₀, hu₀⟩
          let g : ℝ≥0 → Velocity := fun t =>
            extendPath T_R (katoLocalOfBall hν f hR xn.1 xn.2).toFun (((t : ℝ) - (n : ℝ) * (T_R : ℝ)).toNNReal)
          have hg_cont : Continuous g :=
            (extendPath_continuous T_R _).comp
              (continuous_real_toNNReal.comp (NNReal.continuous_coe.sub continuous_const))
          refine hg_cont.continuousOn.congr fun t ht => ?_
          rw [ballTraj_on_interval hν f hR u₀ hu₀ n t ht.1 ht.2]
          dsimp only [g]
          have hsub_nn : 0 ≤ (t : ℝ) - (n : ℝ) * (T_R : ℝ) := by linarith [ht.1]
          have hsub_le : ((t : ℝ) - (n : ℝ) * (T_R : ℝ)).toNNReal ≤ T_R := by
            change (((t : ℝ) - (n : ℝ) * (T_R : ℝ)).toNNReal : ℝ) ≤ (T_R : ℝ)
            have ht2 := ht.2; push_cast at ht2
            rw [Real.coe_toNNReal _ hsub_nn]; linarith
          rw [extendPath_eq_of_le T_R _ hsub_le]
          congr 1; apply Subtype.ext; exact (Real.coe_toNNReal _ hsub_nn).symm
        have hunion : {t : ℝ≥0 | (t : ℝ) ≤ ((n + 1 : ℕ) : ℝ) * (T_R : ℝ)} ⊆ A ∪ B := fun t ht => by
          by_cases h : (t : ℝ) ≤ (n : ℝ) * (T_R : ℝ)
          · exact Or.inl h
          · exact Or.inr ⟨le_of_not_ge h, ht⟩
        exact (ih.union_of_isClosed hB_cont hA_closed hB_closed).mono hunion
    rw [continuous_iff_continuousAt]
    intro t₀
    obtain ⟨N, hN⟩ := exists_nat_gt ((t₀ : ℝ) / (T_R : ℝ))
    have hlt : (t₀ : ℝ) < (N : ℝ) * (T_R : ℝ) := (div_lt_iff₀ hT_R).mp hN
    have hmem : {t : ℝ≥0 | (t : ℝ) ≤ (N : ℝ) * (T_R : ℝ)} ∈ 𝓝 t₀ :=
      Filter.mem_of_superset ((isOpen_lt NNReal.continuous_coe continuous_const).mem_nhds hlt)
        fun t (ht : (t : ℝ) < (N : ℝ) * (T_R : ℝ)) => le_of_lt ht
    exact (hon N t₀ (le_of_lt hlt)).continuousAt hmem
  -- 2. Initial condition
  have hu0 : ballTraj hν f hR u₀ hu₀ 0 = u₀ := by
    have h := ballTraj_on_interval hν f hR u₀ hu₀ 0 0 (by simp) (by simp)
    refine h.trans ?_
    exact (congrArg (katoLocalOfBall hν f hR u₀ hu₀).toFun
      (Subtype.ext (by simp))).trans (katoLocalOfBall_zero hν f hR u₀ hu₀)
  -- 3. Coordinatewise integral ODE
  refine ⟨hcont, hu0, fun t k j => ?_⟩
  let rhs : ℝ → ℂ := fun s =>
    let v := ballTraj hν f hR u₀ hu₀ s.toNNReal
    f.val k j - ((ν * eigenvalue k ^ (17 / 12 : ℝ) : ℝ) : ℂ) * v.val k j - advection v k j
  have hrhs_cont : Continuous rhs := by
    have hS_c : Continuous (fun s : ℝ => ballTraj hν f hR u₀ hu₀ s.toNNReal) :=
      hcont.comp continuous_real_toNNReal
    exact (continuous_const.sub (continuous_const.mul ((continuous_vel_coord k j).comp hS_c))).sub
      ((continuous_advection_coord k j).comp hS_c)
  refine ⟨hrhs_cont.intervalIntegrable 0 (t : ℝ), ?_⟩
  have hind : ∀ N : ℕ, ∀ t : ℝ≥0, (t : ℝ) ≤ (N : ℝ) * (T_R : ℝ) →
      (ballTraj hν f hR u₀ hu₀ t).val k j = u₀.val k j + ∫ s in (0 : ℝ)..(t : ℝ), rhs s := by
    intro N
    induction N with
    | zero =>
      intro t ht
      have ht0 : t = 0 := by
        apply Subtype.ext; change (t : ℝ) = 0
        have : (t : ℝ) ≤ 0 := by simpa using ht
        linarith [t.coe_nonneg]
      subst ht0; simp [hu0]
    | succ n ih =>
      intro t ht
      by_cases hle : (t : ℝ) ≤ (n : ℝ) * (T_R : ℝ)
      · exact ih t hle
      · have hge : (n : ℝ) * (T_R : ℝ) ≤ (t : ℝ) := le_of_not_ge hle
        set tn : ℝ≥0 := ⟨(n : ℝ) * (T_R : ℝ), by positivity⟩
        have htn_eq : (ballTraj hν f hR u₀ hu₀ tn).val k j = u₀.val k j + ∫ s in (0 : ℝ)..(tn : ℝ), rhs s :=
          ih tn le_rfl
        set xn := (ballStep hν f hR)^[n] ⟨u₀, hu₀⟩
        have hSn : ballTraj hν f hR u₀ hu₀ tn = xn.1 := by
          have h := ballTraj_on_interval hν f hR u₀ hu₀ n tn le_rfl
            (by change (n : ℝ) * (T_R : ℝ) ≤ ((n + 1 : ℕ) : ℝ) * (T_R : ℝ); push_cast; nlinarith)
          calc ballTraj hν f hR u₀ hu₀ tn
              = (katoLocalOfBall hν f hR xn.1 xn.2).toFun ⟨(tn : ℝ) - (n : ℝ) * (T_R : ℝ), _⟩ := h
            _ = (katoLocalOfBall hν f hR xn.1 xn.2).toFun ⟨0, ⟨le_rfl, T_R.coe_nonneg⟩⟩ :=
                congrArg _ (Subtype.ext (by change (n : ℝ) * (T_R : ℝ) - (n : ℝ) * (T_R : ℝ) = 0; ring))
            _ = xn.1 := katoLocalOfBall_zero hν f hR xn.1 xn.2
        set r : ℝ := (t : ℝ) - (n : ℝ) * (T_R : ℝ)
        have hr_mem : r ∈ Set.Icc (0 : ℝ) (T_R : ℝ) := ⟨by linarith, by push_cast at ht; linarith⟩
        have hloc := katoLocalOfBall_ode hν f hR xn.1 xn.2 ⟨r, hr_mem⟩ k j
        have hSt_eq : ballTraj hν f hR u₀ hu₀ t = (katoLocalOfBall hν f hR xn.1 xn.2).toFun ⟨r, hr_mem⟩ :=
          ballTraj_on_interval hν f hR u₀ hu₀ n t hge ht
        have hshift_int : ∫ s in (0 : ℝ)..r,
              (f.val k j - ((ν * eigenvalue k ^ (17 / 12 : ℝ) : ℝ) : ℂ) *
                (extendPath T_R (katoLocalOfBall hν f hR xn.1 xn.2).toFun s.toNNReal).val k j -
                advection (extendPath T_R (katoLocalOfBall hν f hR xn.1 xn.2).toFun s.toNNReal) k j) =
            ∫ s in (tn : ℝ)..(t : ℝ), rhs s := by
          have hcomp := intervalIntegral.integral_comp_add_left rhs ((n : ℝ) * (T_R : ℝ)) (a := (0 : ℝ)) (b := r)
          have hhi : (n : ℝ) * (T_R : ℝ) + r = (t : ℝ) := by dsimp [r]; ring
          rw [add_zero, hhi] at hcomp
          have htn_coe : (tn : ℝ) = (n : ℝ) * (T_R : ℝ) := rfl
          rw [htn_coe, ← hcomp]
          refine intervalIntegral.integral_congr fun s hs => ?_
          rw [Set.uIcc_of_le hr_mem.1] at hs
          have hs_le : s.toNNReal ≤ T_R := by
            change (s.toNNReal : ℝ) ≤ (T_R : ℝ); rw [Real.coe_toNNReal s hs.1]; exact le_trans hs.2 hr_mem.2
          have heq_s : extendPath T_R (katoLocalOfBall hν f hR xn.1 xn.2).toFun s.toNNReal =
              ballTraj hν f hR u₀ hu₀ ((n : ℝ) * (T_R : ℝ) + s).toNNReal := by
            have harg_nn : 0 ≤ (n : ℝ) * (T_R : ℝ) + s := by
              linarith [hs.1, mul_nonneg (Nat.cast_nonneg (α := ℝ) n) T_R.coe_nonneg]
            have harg_coe : (((n : ℝ) * (T_R : ℝ) + s).toNNReal : ℝ) = (n : ℝ) * (T_R : ℝ) + s :=
              Real.coe_toNNReal _ harg_nn
            have h1' : (n : ℝ) * (T_R : ℝ) ≤ (((n : ℝ) * (T_R : ℝ) + s).toNNReal : ℝ) := by
              rw [harg_coe]; linarith [hs.1]
            have h2' : (((n : ℝ) * (T_R : ℝ) + s).toNNReal : ℝ) ≤ ((n + 1 : ℕ) : ℝ) * (T_R : ℝ) := by
              rw [harg_coe]; push_cast; linarith [hs.2, hr_mem.2]
            rw [ballTraj_on_interval hν f hR u₀ hu₀ n _ h1' h2', extendPath_eq_of_le T_R _ hs_le]
            congr 1; apply Subtype.ext
            change (s.toNNReal : ℝ) = (((n : ℝ) * (T_R : ℝ) + s).toNNReal : ℝ) - (n : ℝ) * (T_R : ℝ)
            rw [Real.coe_toNNReal s hs.1, harg_coe]; ring
          dsimp only [rhs]; rw [heq_s]
        have hadd_int := intervalIntegral.integral_add_adjacent_intervals
          (hrhs_cont.intervalIntegrable (μ := volume) 0 (tn : ℝ))
          (hrhs_cont.intervalIntegrable (μ := volume) (tn : ℝ) (t : ℝ))
        rw [hSt_eq, hloc, hshift_int, ← hSn, htn_eq, add_assoc, hadd_int]
  obtain ⟨N, hN⟩ := exists_nat_gt ((t : ℝ) / (T_R : ℝ))
  exact hind N t (le_of_lt ((div_lt_iff₀ hT_R).mp hN))

/-- Global `L²` energy decay along `ballTraj` for ALL `t : ℝ≥0`! -/
lemma ballTraj_l2_decay {ν : ℝ} (hν : 0 < ν) (f : Velocity) {R : ℝ} (hR : trueNSAbsRad ν f ≤ R)
    (u₀ : Velocity) (hu₀ : ‖u₀‖ ≤ R) (t : ℝ≥0) :
    ‖ballTraj hν f hR u₀ hu₀ t‖ ^ 2 ≤
      Real.exp (-ν * (t : ℝ)) * ‖u₀‖ ^ 2 +
        (1 - Real.exp (-ν * (t : ℝ))) * (‖f‖ ^ 2 / ν ^ 2) := by
  set T_R := katoTimeOf hν (katoMK ν f R)
  have hT_R : 0 < (T_R : ℝ) := katoTimeOf_pos hν (katoMK ν f R)
  have hstep_dec : ∀ n : ℕ,
      ‖((ballStep hν f hR)^[n] ⟨u₀, hu₀⟩).1‖ ^ 2 ≤
        Real.exp (-ν * ((n : ℝ) * (T_R : ℝ))) * ‖u₀‖ ^ 2 +
          (1 - Real.exp (-ν * ((n : ℝ) * (T_R : ℝ)))) * (‖f‖ ^ 2 / ν ^ 2) := by
    intro n
    induction n with
    | zero =>
      simp only [Function.iterate_zero, id_eq, Nat.cast_zero, zero_mul, mul_zero,
        Real.exp_zero, one_mul, sub_self, add_zero, le_rfl]
    | succ k ih =>
      set xk := (ballStep hν f hR)^[k] ⟨u₀, hu₀⟩
      have h1 := katoLocalOfBall_l2_decay hν f hR xk.1 xk.2 T_R le_rfl
      have hval : extendPath T_R (katoLocalOfBall hν f hR xk.1 xk.2).toFun T_R =
          ((ballStep hν f hR)^[k + 1] ⟨u₀, hu₀⟩).1 := by
        rw [extendPath_eq_of_le T_R _ le_rfl]
        exact (congrArg Subtype.val (Function.iterate_succ_apply' (ballStep hν f hR) k ⟨u₀, hu₀⟩)).symm
      rw [hval] at h1
      have hexp_mul : Real.exp (-ν * (T_R : ℝ)) * Real.exp (-ν * ((k : ℝ) * (T_R : ℝ))) =
          Real.exp (-ν * (((k + 1 : ℕ) : ℝ) * (T_R : ℝ))) := by
        rw [← Real.exp_add]; congr 1; push_cast; ring
      have he_nn : 0 ≤ Real.exp (-ν * (T_R : ℝ)) := le_of_lt (Real.exp_pos _)
      calc ‖((ballStep hν f hR)^[k + 1] ⟨u₀, hu₀⟩).1‖ ^ 2
          ≤ Real.exp (-ν * (T_R : ℝ)) * ‖xk.1‖ ^ 2 +
              (1 - Real.exp (-ν * (T_R : ℝ))) * (‖f‖ ^ 2 / ν ^ 2) := h1
        _ ≤ Real.exp (-ν * (T_R : ℝ)) * (Real.exp (-ν * ((k : ℝ) * (T_R : ℝ))) * ‖u₀‖ ^ 2 +
              (1 - Real.exp (-ν * ((k : ℝ) * (T_R : ℝ)))) * (‖f‖ ^ 2 / ν ^ 2)) +
              (1 - Real.exp (-ν * (T_R : ℝ))) * (‖f‖ ^ 2 / ν ^ 2) :=
            add_le_add (mul_le_mul_of_nonneg_left ih he_nn) le_rfl
        _ = (Real.exp (-ν * (T_R : ℝ)) * Real.exp (-ν * ((k : ℝ) * (T_R : ℝ)))) * ‖u₀‖ ^ 2 +
              (1 - Real.exp (-ν * (T_R : ℝ)) * Real.exp (-ν * ((k : ℝ) * (T_R : ℝ)))) * (‖f‖ ^ 2 / ν ^ 2) := by ring
        _ = Real.exp (-ν * (((k + 1 : ℕ) : ℝ) * (T_R : ℝ))) * ‖u₀‖ ^ 2 +
              (1 - Real.exp (-ν * (((k + 1 : ℕ) : ℝ) * (T_R : ℝ)))) * (‖f‖ ^ 2 / ν ^ 2) := by rw [hexp_mul]
  set n := Nat.floor ((t : ℝ) / (T_R : ℝ))
  have h1 : (n : ℝ) * (T_R : ℝ) ≤ (t : ℝ) := (le_div_iff₀ hT_R).mp (Nat.floor_le (div_nonneg t.coe_nonneg (le_of_lt hT_R)))
  have h2 : (t : ℝ) ≤ ((n + 1 : ℕ) : ℝ) * (T_R : ℝ) := by
    have hlt := (div_lt_iff₀ hT_R).mp (Nat.lt_floor_add_one ((t : ℝ) / (T_R : ℝ)))
    push_cast; linarith
  set r : ℝ := (t : ℝ) - (n : ℝ) * (T_R : ℝ)
  have hr_nn : 0 ≤ r := by linarith
  have hr_le : r.toNNReal ≤ T_R := by
    change (r.toNNReal : ℝ) ≤ (T_R : ℝ); rw [Real.coe_toNNReal r hr_nn]; push_cast at h2; linarith
  set xn := (ballStep hν f hR)^[n] ⟨u₀, hu₀⟩
  have hloc := katoLocalOfBall_l2_decay hν f hR xn.1 xn.2 r.toNNReal hr_le
  have hval : extendPath T_R (katoLocalOfBall hν f hR xn.1 xn.2).toFun r.toNNReal =
      ballTraj hν f hR u₀ hu₀ t := by
    rw [ballTraj_on_interval hν f hR u₀ hu₀ n t h1 h2, extendPath_eq_of_le T_R _ hr_le]
    congr 1; apply Subtype.ext; exact Real.coe_toNNReal r hr_nn
  rw [hval, Real.coe_toNNReal r hr_nn] at hloc
  have hexp_mul : Real.exp (-ν * r) * Real.exp (-ν * ((n : ℝ) * (T_R : ℝ))) = Real.exp (-ν * (t : ℝ)) := by
    rw [← Real.exp_add]; congr 1; dsimp [r]; ring
  have he_nn : 0 ≤ Real.exp (-ν * r) := le_of_lt (Real.exp_pos _)
  calc ‖ballTraj hν f hR u₀ hu₀ t‖ ^ 2
      ≤ Real.exp (-ν * r) * ‖xn.1‖ ^ 2 + (1 - Real.exp (-ν * r)) * (‖f‖ ^ 2 / ν ^ 2) := hloc
    _ ≤ Real.exp (-ν * r) * (Real.exp (-ν * ((n : ℝ) * (T_R : ℝ))) * ‖u₀‖ ^ 2 +
          (1 - Real.exp (-ν * ((n : ℝ) * (T_R : ℝ)))) * (‖f‖ ^ 2 / ν ^ 2)) +
          (1 - Real.exp (-ν * r)) * (‖f‖ ^ 2 / ν ^ 2) :=
        add_le_add (mul_le_mul_of_nonneg_left (hstep_dec n) he_nn) le_rfl
    _ = (Real.exp (-ν * r) * Real.exp (-ν * ((n : ℝ) * (T_R : ℝ)))) * ‖u₀‖ ^ 2 +
          (1 - Real.exp (-ν * r) * Real.exp (-ν * ((n : ℝ) * (T_R : ℝ)))) * (‖f‖ ^ 2 / ν ^ 2) := by ring
    _ = Real.exp (-ν * (t : ℝ)) * ‖u₀‖ ^ 2 + (1 - Real.exp (-ν * (t : ℝ))) * (‖f‖ ^ 2 / ν ^ 2) := by rw [hexp_mul]

/-- Local-in-time Lipschitz bound for `ballTraj` in initial data on `{‖u‖ ≤ R}`! -/
lemma ballTraj_dist_le {ν : ℝ} (hν : 0 < ν) (f : Velocity) {R : ℝ} (hR : trueNSAbsRad ν f ≤ R)
    {u₁ u₂ : Velocity} (hu₁ : ‖u₁‖ ≤ R) (hu₂ : ‖u₂‖ ≤ R) (N : ℕ) (t : ℝ≥0)
    (ht : (t : ℝ) ≤ ((N + 1 : ℕ) : ℝ) * (katoTimeOf hν (katoMK ν f R) : ℝ)) :
    dist (ballTraj hν f hR u₁ hu₁ t) (ballTraj hν f hR u₂ hu₂ t) ≤
      (2 * max 1 (katoCHeat ν)) ^ (N + 1) * dist u₁ u₂ := by
  set T_R := katoTimeOf hν (katoMK ν f R)
  have hT_R : 0 < (T_R : ℝ) := katoTimeOf_pos hν (katoMK ν f R)
  set n := Nat.floor ((t : ℝ) / (T_R : ℝ))
  have hC1 : 1 ≤ 2 * max 1 (katoCHeat ν) := by linarith [le_max_left (1 : ℝ) (katoCHeat ν)]
  -- Split case t = (N + 1) * T_R vs t < (N + 1) * T_R
  rcases lt_or_eq_of_le ht with hlt | heq
  · have hn_le : n ≤ N := by
      have hdiv : (t : ℝ) / (T_R : ℝ) < (N : ℝ) + 1 := by
        rw [div_lt_iff₀ hT_R]; push_cast at hlt; linarith
      exact Nat.lt_succ_iff.mp (Nat.floor_lt (div_nonneg t.coe_nonneg (le_of_lt hT_R)) |>.mpr (by exact_mod_cast hdiv))
    have h1 : (n : ℝ) * (T_R : ℝ) ≤ (t : ℝ) := (le_div_iff₀ hT_R).mp (Nat.floor_le (div_nonneg t.coe_nonneg (le_of_lt hT_R)))
    have h2 : (t : ℝ) ≤ ((n + 1 : ℕ) : ℝ) * (T_R : ℝ) := by
      have := (div_lt_iff₀ hT_R).mp (Nat.lt_floor_add_one ((t : ℝ) / (T_R : ℝ))); push_cast; linarith
    rw [ballTraj_on_interval hν f hR u₁ hu₁ n t h1 h2, ballTraj_on_interval hν f hR u₂ hu₂ n t h1 h2]
    set x₁ := (ballStep hν f hR)^[n] ⟨u₁, hu₁⟩
    set x₂ := (ballStep hν f hR)^[n] ⟨u₂, hu₂⟩
    set t_sub : Set.Icc (0 : ℝ) (T_R : ℝ) := ⟨(t : ℝ) - (n : ℝ) * (T_R : ℝ), ⟨by linarith, by push_cast at h2; linarith⟩⟩
    have hpt : dist ((katoLocalOfBall hν f hR x₁.1 x₁.2).toFun t_sub) ((katoLocalOfBall hν f hR x₂.1 x₂.2).toFun t_sub) ≤
        (2 * max 1 (katoCHeat ν)) * dist x₁.1 x₂.1 :=
      le_trans (ContinuousMap.dist_apply_le_dist t_sub)
        (le_trans (katoBall_dist_toFun_le _ _) (katoLocalOfBall_dist_le hν f hR x₁.2 x₂.2))
    have hpow_le : (2 * max 1 (katoCHeat ν)) ^ (n + 1) ≤ (2 * max 1 (katoCHeat ν)) ^ (N + 1) :=
      pow_le_pow_right₀ hC1 (Nat.add_le_add_right hn_le 1)
    calc dist _ _
        ≤ (2 * max 1 (katoCHeat ν)) * dist x₁.1 x₂.1 := hpt
      _ ≤ (2 * max 1 (katoCHeat ν)) * ((2 * max 1 (katoCHeat ν)) ^ n * dist u₁ u₂) :=
          mul_le_mul_of_nonneg_left (ballStep_iterate_dist_le hν f hR n ⟨u₁, hu₁⟩ ⟨u₂, hu₂⟩) (by linarith)
      _ = (2 * max 1 (katoCHeat ν)) ^ (n + 1) * dist u₁ u₂ := by ring
      _ ≤ (2 * max 1 (katoCHeat ν)) ^ (N + 1) * dist u₁ u₂ := mul_le_mul_of_nonneg_right hpow_le dist_nonneg
  · have h1 : ((N + 1 : ℕ) : ℝ) * (T_R : ℝ) ≤ (t : ℝ) := by linarith
    have h2 : (t : ℝ) ≤ ((N + 2 : ℕ) : ℝ) * (T_R : ℝ) := by push_cast at heq ⊢; nlinarith
    rw [ballTraj_on_interval hν f hR u₁ hu₁ (N + 1) t h1 h2, ballTraj_on_interval hν f hR u₂ hu₂ (N + 1) t h1 h2]
    set x₁ := (ballStep hν f hR)^[N + 1] ⟨u₁, hu₁⟩
    set x₂ := (ballStep hν f hR)^[N + 1] ⟨u₂, hu₂⟩
    have harg0 : (t : ℝ) - ((N + 1 : ℕ) : ℝ) * (T_R : ℝ) = 0 := by linarith
    set t0 : Set.Icc (0 : ℝ) (T_R : ℝ) := ⟨(t : ℝ) - ((N + 1 : ℕ) : ℝ) * (T_R : ℝ), ⟨by linarith, by push_cast at h2; linarith⟩⟩
    have ht0_eq : t0 = ⟨0, ⟨le_rfl, T_R.coe_nonneg⟩⟩ := Subtype.ext harg0
    have heq1 : (katoLocalOfBall hν f hR x₁.1 x₁.2).toFun t0 = x₁.1 :=
      (congrArg (katoLocalOfBall hν f hR x₁.1 x₁.2).toFun ht0_eq).trans (katoLocalOfBall_zero hν f hR x₁.1 x₁.2)
    have heq2 : (katoLocalOfBall hν f hR x₂.1 x₂.2).toFun t0 = x₂.1 :=
      (congrArg (katoLocalOfBall hν f hR x₂.1 x₂.2).toFun ht0_eq).trans (katoLocalOfBall_zero hν f hR x₂.1 x₂.2)
    rw [heq1, heq2]
    exact ballStep_iterate_dist_le hν f hR (N + 1) ⟨u₁, hu₁⟩ ⟨u₂, hu₂⟩

/-- Global true 2D hyperviscous Navier–Stokes solution semigroup at `β = 17/12`! -/
def trueNSFlow {ν : ℝ} (hν : 0 < ν) (f : Velocity) : Flow :=
  fun t u₀ =>
    ballTraj hν f (le_max_right ‖u₀‖ (trueNSAbsRad ν f)) u₀ (le_max_left ‖u₀‖ (trueNSAbsRad ν f)) t

lemma trueNSFlow_solves {ν : ℝ} (hν : 0 < ν) (f : Velocity) (u₀ : Velocity) :
    IsTrajectory ν (17 / 12) f advection u₀ (fun t => trueNSFlow hν f t u₀) :=
  ballTraj_isTrajectory hν f (le_max_right ‖u₀‖ (trueNSAbsRad ν f)) u₀ (le_max_left ‖u₀‖ (trueNSAbsRad ν f))

lemma ballTraj_eq_trueNSFlow {ν : ℝ} (hν : 0 < ν) (f : Velocity) {R : ℝ} (hR : trueNSAbsRad ν f ≤ R)
    (u₀ : Velocity) (hu₀ : ‖u₀‖ ≤ R) :
    ballTraj hν f hR u₀ hu₀ = fun t => trueNSFlow hν f t u₀ :=
  trueNS_global_unique hν (ballTraj_isTrajectory hν f hR u₀ hu₀) (trueNSFlow_solves hν f u₀)

lemma trueNSFlow_l2_decay {ν : ℝ} (hν : 0 < ν) (f : Velocity) (u₀ : Velocity) (t : ℝ≥0) :
    ‖trueNSFlow hν f t u₀‖ ^ 2 ≤
      Real.exp (-ν * (t : ℝ)) * ‖u₀‖ ^ 2 +
        (1 - Real.exp (-ν * (t : ℝ))) * (‖f‖ ^ 2 / ν ^ 2) :=
  ballTraj_l2_decay hν f (le_max_right ‖u₀‖ (trueNSAbsRad ν f)) u₀ (le_max_left ‖u₀‖ (trueNSAbsRad ν f)) t

/-- Full `IsSolutionSemigroup ν (17/12) f advection (trueNSFlow hν f)` (including joint continuity!). -/
theorem trueNSFlow_isSolutionSemigroup {ν : ℝ} (hν : 0 < ν) (f : Velocity) :
    IsSolutionSemigroup ν (17 / 12) f advection (trueNSFlow hν f) where
  continuous := by
    rw [continuous_iff_continuousAt]
    rintro ⟨t₀, u₀⟩
    set R := max (‖u₀‖ + 1) (trueNSAbsRad ν f)
    have hR : trueNSAbsRad ν f ≤ R := le_max_right _ _
    have hu₀R : ‖u₀‖ ≤ R := le_trans (by linarith) (le_max_left _ _)
    set T_R := katoTimeOf hν (katoMK ν f R)
    have hT_R : 0 < (T_R : ℝ) := katoTimeOf_pos hν (katoMK ν f R)
    obtain ⟨N, hN⟩ := exists_nat_gt (((t₀ : ℝ) + 1) / (T_R : ℝ))
    have ht_bd : (t₀ : ℝ) + 1 < ((N + 1 : ℕ) : ℝ) * (T_R : ℝ) := by
      have h1 := (div_lt_iff₀ hT_R).mp hN; push_cast; linarith
    set C_lip := (2 * max 1 (katoCHeat ν)) ^ (N + 1)
    have hClip_pos : 0 < C_lip := pow_pos (by linarith [le_max_left (1 : ℝ) (katoCHeat ν)]) _
    rw [Metric.continuousAt_iff]
    intro ε hε
    -- Time continuity at t₀ along u₀
    have htime := Metric.continuousAt_iff.mp ((trueNSFlow_solves hν f u₀).1.continuousAt (x := t₀)) (ε / 2) (by linarith)
    obtain ⟨δ₁, hδ₁_pos, hδ₁⟩ := htime
    set δ := min (min δ₁ 1) (ε / (2 * C_lip))
    have hδ_pos : 0 < δ := lt_min (lt_min hδ₁_pos zero_lt_one) (by positivity)
    refine ⟨δ, hδ_pos, fun ⟨t, v⟩ hdist => ?_⟩
    have hdt : dist t t₀ < δ := lt_of_le_of_lt (le_max_left _ _) hdist
    have hdv : dist v u₀ < δ := lt_of_le_of_lt (le_max_right _ _) hdist
    have hdt1 : dist t t₀ < 1 := lt_of_lt_of_le hdt (le_trans (min_le_left _ _) (min_le_right _ _))
    have hdv1 : dist v u₀ < 1 := lt_of_lt_of_le hdv (le_trans (min_le_left _ _) (min_le_right _ _))
    have hdtδ₁ : dist t t₀ < δ₁ := lt_of_lt_of_le hdt (le_trans (min_le_left _ _) (min_le_left _ _))
    have hdvε : dist v u₀ < ε / (2 * C_lip) := lt_of_lt_of_le hdv (min_le_right _ _)
    have hvR : ‖v‖ ≤ R := by
      have hsub : ‖v - u₀‖ < 1 := by rwa [← dist_eq_norm]
      have h1 : ‖v‖ ≤ ‖u₀‖ + 1 := by
        have := norm_sub_norm_le v u₀; linarith
      exact le_trans h1 (le_max_left _ _)
    have ht_le : (t : ℝ) ≤ ((N + 1 : ℕ) : ℝ) * (T_R : ℝ) := by
      have habs : |(t : ℝ) - (t₀ : ℝ)| < 1 := by rwa [NNReal.dist_eq] at hdt1
      linarith [(abs_lt.mp habs).2]
    have hlip : dist (trueNSFlow hν f t v) (trueNSFlow hν f t u₀) < ε / 2 := by
      have heq1 := congrFun (ballTraj_eq_trueNSFlow hν f hR v hvR) t
      have heq2 := congrFun (ballTraj_eq_trueNSFlow hν f hR u₀ hu₀R) t
      rw [← heq1, ← heq2]
      calc dist (ballTraj hν f hR v hvR t) (ballTraj hν f hR u₀ hu₀R t)
          ≤ C_lip * dist v u₀ := ballTraj_dist_le hν f hR hvR hu₀R N t ht_le
        _ < C_lip * (ε / (2 * C_lip)) := mul_lt_mul_of_pos_left hdvε hClip_pos
        _ = ε / 2 := by field_simp
    have htc : dist (trueNSFlow hν f t u₀) (trueNSFlow hν f t₀ u₀) < ε / 2 := hδ₁ hdtδ₁
    calc dist (trueNSFlow hν f t v) (trueNSFlow hν f t₀ u₀)
        ≤ dist (trueNSFlow hν f t v) (trueNSFlow hν f t u₀) +
          dist (trueNSFlow hν f t u₀) (trueNSFlow hν f t₀ u₀) := dist_triangle _ _ _
      _ < ε / 2 + ε / 2 := add_lt_add hlip htc
      _ = ε := by ring
  zero_time := fun u => (trueNSFlow_solves hν f u).2.1
  add_time := fun t s u => by
    have hs := isTrajectory_shift (trueNSFlow_solves hν f u) s
    have huniq := trueNS_global_unique hν hs (trueNSFlow_solves hν f (trueNSFlow hν f s u))
    have hval := congrFun huniq t
    rwa [add_comm] at hval
  solves := fun u => trueNSFlow_solves hν f u
  unique := fun u v hv => trueNS_global_unique hν hv (trueNSFlow_solves hν f u)

/-! ### Section 5: 2-Step `H³` Smoothing (`H^{3/4} → H^{7/4} → H³`) & Absorbing Set `K ⊆ sobolevBall 3 R` -/

/-- Any true-NS trajectory satisfies the coordinatewise Duhamel identity at every `t > 0`. -/
lemma isTrajectory_duhamel_coord {ν : ℝ} (hν : 0 < ν) {f u₀ : Velocity}
    {v : ℝ≥0 → Velocity} (hv : IsTrajectory ν (17 / 12) f advection u₀ v)
    (t : ℝ≥0) (ht_pos : 0 < (t : ℝ)) (k : Mode) (j : Fin 2) :
    (v t).val k j =
      (heatSemigroup ν (17 / 12) (le_of_lt hν) t u₀ +
        duhamelForce ν (17 / 12) hν (by norm_num) f t).val k j -
      advDuhamelCoeff ν v (t : ℝ) k j := by
  have hy_cont : Continuous (fun s : ℝ => (v s.toNNReal).val k j) :=
    (continuous_vel_coord k j).comp (hv.1.comp continuous_real_toNNReal)
  have hg_cont : Continuous (fun s : ℝ => f.val k j - advection (v s.toNNReal) k j) :=
    continuous_const.sub ((continuous_advection_coord k j).comp (hv.1.comp continuous_real_toNNReal))
  have hode_r : ∀ r ∈ Set.Icc (0 : ℝ) (t : ℝ),
      (v r.toNNReal).val k j = (v (0 : ℝ).toNNReal).val k j +
        ∫ s in (0 : ℝ)..r, (-((ν * eigenvalue k ^ (17 / 12 : ℝ) : ℝ) : ℂ) * (v s.toNNReal).val k j +
          (f.val k j - advection (v s.toNNReal) k j)) := by
    intro r hr
    have h := (hv.2.2 r.toNNReal k j).2
    rw [Real.coe_toNNReal r hr.1] at h
    rw [Real.toNNReal_zero, hv.2.1, h]
    congr 1; refine intervalIntegral.integral_congr fun s _ => by ring
  have hd := ode_integral_to_duhamel_of_integrable (lam := ν * eigenvalue k ^ (17 / 12 : ℝ))
    (T := (t : ℝ)) (le_of_lt ht_pos) (z := fun s => (v s.toNNReal).val k j)
    (g := fun s => f.val k j - advection (v s.toNNReal) k j)
    hy_cont.continuousOn (hg_cont.intervalIntegrable (μ := volume) 0 (t : ℝ)) hode_r (t : ℝ) ⟨le_of_lt ht_pos, le_rfl⟩
  rw [Real.toNNReal_coe, Real.toNNReal_zero, hv.2.1] at hd
  have hheat : (heatSemigroup ν (17 / 12) (le_of_lt hν) t u₀).val k j =
      (Real.exp (-(ν * eigenvalue k ^ (17 / 12 : ℝ)) * (t : ℝ)) : ℂ) * u₀.val k j := by
    change (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * (t : ℝ)) : ℂ) * u₀.val k j = _
    congr 2; ring
  have hforce := duhamelForce_mode_eq_integral (ν := ν) (β := 17 / 12) hν (by norm_num) f t k j
  have hint1 : IntervalIntegrable (fun s : ℝ =>
      (Real.exp (-(ν * eigenvalue k ^ (17 / 12 : ℝ)) * ((t : ℝ) - s)) : ℂ) * f.val k j) volume 0 (t : ℝ) :=
    ((Complex.continuous_ofReal.comp (Real.continuous_exp.comp
      (continuous_const.mul (continuous_const.sub continuous_id)))).mul continuous_const).intervalIntegrable 0 (t : ℝ)
  have hint2 : IntervalIntegrable (fun s : ℝ =>
      (Real.exp (-(ν * eigenvalue k ^ (17 / 12 : ℝ)) * ((t : ℝ) - s)) : ℂ) * advection (v s.toNNReal) k j) volume 0 (t : ℝ) :=
    ((Complex.continuous_ofReal.comp (Real.continuous_exp.comp
      (continuous_const.mul (continuous_const.sub continuous_id)))).mul
      ((continuous_advection_coord k j).comp (hv.1.comp continuous_real_toNNReal))).intervalIntegrable 0 (t : ℝ)
  have h1 : (∫ s in (0 : ℝ)..(t : ℝ), (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * ((t : ℝ) - s)) : ℂ) * f.val k j) =
      ∫ s in (0 : ℝ)..(t : ℝ), (Real.exp (-(ν * eigenvalue k ^ (17 / 12 : ℝ)) * ((t : ℝ) - s)) : ℂ) * f.val k j :=
    intervalIntegral.integral_congr fun s _ => by congr 2; ring
  have h2 : (∫ s in (0 : ℝ)..(t : ℝ), (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * ((t : ℝ) - s)) : ℂ) * advection (v s.toNNReal) k j) =
      ∫ s in (0 : ℝ)..(t : ℝ), (Real.exp (-(ν * eigenvalue k ^ (17 / 12 : ℝ)) * ((t : ℝ) - s)) : ℂ) * advection (v s.toNNReal) k j :=
    intervalIntegral.integral_congr fun s _ => by congr 2; ring
  rw [hd]
  change _ = (heatSemigroup ν (17 / 12) (le_of_lt hν) t u₀).val k j +
    (duhamelForce ν (17 / 12) hν (by norm_num) f t).val k j - advDuhamelCoeff ν v (t : ℝ) k j
  rw [hheat, hforce]; unfold advDuhamelCoeff
  change _ = _ + _ - (∫ s in (0 : ℝ)..(t : ℝ), _)
  rw [h1, h2, add_sub_assoc, ← intervalIntegral.integral_sub hint1 hint2]
  congr 1; refine intervalIntegral.integral_congr fun s _ => by ring

/-- Step 1 smoothing (`H^{3/4} → H^{7/4}`): uniform `H^{7/4}` bound on `[τ₀/2, τ₀]` for all `u₀`
in the absorbing `L²` ball `‖u₀‖ ≤ trueNSAbsRad ν f`! -/
lemma trueNS_smooth_H74 {ν : ℝ} (hν : 0 < ν) (f : Velocity) :
    let R₀ := trueNSAbsRad ν f
    let τ₀ := katoTimeOf hν (katoMK ν f R₀)
    ∃ M74 : ℝ, 0 ≤ M74 ∧
      ∀ u₀ : Velocity, ‖u₀‖ ≤ R₀ → ∀ t : ℝ≥0, (τ₀ : ℝ) / 2 ≤ (t : ℝ) → t ≤ τ₀ →
        HasSobolev (7 / 4) (trueNSFlow hν f t u₀) ∧ sobolevNorm (7 / 4) (trueNSFlow hν f t u₀) ≤ M74 := by
  set R₀ := trueNSAbsRad ν f
  set M_K := katoMK ν f R₀
  set τ₀ := katoTimeOf hν M_K
  have hτ₀_pos : 0 < (τ₀ : ℝ) := katoTimeOf_pos hν M_K
  have hMK_nn : 0 ≤ M_K := by
    have := katoMK_ge_two hν f (le_of_lt (trueNSAbsRad_pos ν f)); linarith
  set M34 : ℝ := M_K / ((τ₀ : ℝ) / 4) ^ (9 / 34 : ℝ)
  have hM34_nn : 0 ≤ M34 := div_nonneg hMK_nn (Real.rpow_nonneg (by positivity) _)
  -- Constants for Step 1 Duhamel bound (`γ = 7/4, δ = 1, σ = 0, b = 0 ⇒ a = 33/34 < 1`)
  set p1 : ℝ := ((7 / 4 : ℝ) + 1 - 0) / (17 / 12 : ℝ)
  set a1 : ℝ := ((7 / 4 : ℝ) + 1 - 0) / (2 * (17 / 12 : ℝ))
  set C_peak1 : ℝ := Real.sqrt (max 1 (p1 ^ p1)) * (2 * ν) ^ (-a1)
  set C_beta1 : ℝ := 2 ^ (a1 + (0 : ℝ) - 1) * (1 / (1 - a1) + 1 / (1 - (0 : ℝ)))
  set C_heat1 : ℝ := Real.sqrt (max 1 (((7 / 4 : ℝ) / (17 / 12 : ℝ)) ^ ((7 / 4 : ℝ) / (17 / 12 : ℝ)))) *
    (2 * ν * ((τ₀ : ℝ) / 4)) ^ (-(7 / 4 : ℝ) / (2 * (17 / 12 : ℝ))) * R₀
  set C_adv1 : ℝ := C_peak1 * C_beta1 * (sobolev34Const * M34 ^ 2) * (τ₀ : ℝ) ^ ((1 : ℝ) - a1 - 0)
  set M74 : ℝ := C_heat1 + ‖f‖ / ν + C_adv1
  have hM74_nn : 0 ≤ M74 := by
    have h1 : 0 ≤ C_heat1 := mul_nonneg (mul_nonneg (Real.sqrt_nonneg _) (Real.rpow_nonneg (by positivity) _))
      (le_of_lt (trueNSAbsRad_pos ν f))
    have h2 : 0 ≤ ‖f‖ / ν := by positivity
    have h3 : 0 ≤ C_peak1 := mul_nonneg (Real.sqrt_nonneg _) (Real.rpow_nonneg (by positivity) _)
    have h4 : 0 ≤ C_beta1 := mul_nonneg (Real.rpow_nonneg (by norm_num) _)
      (add_nonneg (div_nonneg zero_le_one (by dsimp only [a1]; norm_num)) (by norm_num))
    have h5 : 0 ≤ C_adv1 := mul_nonneg (mul_nonneg (mul_nonneg h3 h4)
      (mul_nonneg sobolev34Const_nonneg (sq_nonneg M34))) (Real.rpow_nonneg τ₀.coe_nonneg _)
    dsimp only [M74]; linarith
  refine ⟨M74, hM74_nn, fun u₀ hu₀ t ht_lo ht_hi => ?_⟩
  -- Uniform H^{3/4} bound on [τ₀/4, τ₀] from katoLocalOfBall!
  have hS_eq_loc : ∀ (s : ℝ≥0) (hs : s ≤ τ₀),
      trueNSFlow hν f s u₀ = (katoLocalOfBall hν f le_rfl u₀ hu₀).toFun ⟨(s : ℝ), ⟨s.coe_nonneg, NNReal.coe_le_coe.mpr hs⟩⟩ := by
    intro s hs
    rw [← congrFun (ballTraj_eq_trueNSFlow hν f le_rfl u₀ hu₀) s]
    have h := ballTraj_on_interval hν f le_rfl u₀ hu₀ 0 s (by simp [s.coe_nonneg])
      (by simpa [one_mul] using NNReal.coe_le_coe.mpr hs)
    refine h.trans (congrArg (katoLocalOfBall hν f le_rfl u₀ hu₀).toFun (Subtype.ext (by simp)))
  have h34_on : ∀ s : ℝ≥0, (τ₀ : ℝ) / 4 ≤ (s : ℝ) → s ≤ τ₀ →
      HasSobolev (3 / 4) (trueNSFlow hν f s u₀) ∧ sobolevNorm (3 / 4) (trueNSFlow hν f s u₀) ≤ M34 := by
    intro s hs1 hs2
    rw [hS_eq_loc s hs2]
    have hs_pos : 0 < (s : ℝ) := lt_of_lt_of_le (by positivity) hs1
    have h := (katoLocalOfBall hν f le_rfl u₀ hu₀).sob34 ⟨(s : ℝ), ⟨s.coe_nonneg, NNReal.coe_le_coe.mpr hs2⟩⟩ hs_pos
    refine ⟨h.1, ?_⟩
    have hpow_le : ((τ₀ : ℝ) / 4) ^ (9 / 34 : ℝ) ≤ (s : ℝ) ^ (9 / 34 : ℝ) :=
      Real.rpow_le_rpow (by positivity) hs1 (by norm_num)
    have hden_pos : 0 < ((τ₀ : ℝ) / 4) ^ (9 / 34 : ℝ) := Real.rpow_pos_of_pos (by positivity) _
    dsimp only [M34]
    rw [le_div_iff₀' hden_pos]
    exact le_trans (mul_le_mul_of_nonneg_right hpow_le (sobolevNorm_nonneg _ _)) h.2
  -- Shift to t₁ = τ₀/4, r = t - τ₀/4 ∈ [τ₀/4, τ₀]
  set t₁ : ℝ≥0 := ⟨(τ₀ : ℝ) / 4, by positivity⟩
  set r : ℝ≥0 := ⟨(t : ℝ) - (τ₀ : ℝ) / 4, by linarith⟩
  have hr_pos : 0 < (r : ℝ) := by change 0 < (t : ℝ) - (τ₀ : ℝ) / 4; linarith
  have hr_ge : (τ₀ : ℝ) / 4 ≤ (r : ℝ) := by change (τ₀ : ℝ) / 4 ≤ (t : ℝ) - (τ₀ : ℝ) / 4; linarith
  have hr_le : (r : ℝ) ≤ (τ₀ : ℝ) := by
    change (t : ℝ) - (τ₀ : ℝ) / 4 ≤ (τ₀ : ℝ)
    linarith [NNReal.coe_le_coe.mpr ht_hi]
  have ht_eq : t₁ + r = t := by
    apply Subtype.ext; change (τ₀ : ℝ) / 4 + ((t : ℝ) - (τ₀ : ℝ) / 4) = (t : ℝ); ring
  let v : ℝ≥0 → Velocity := fun s => trueNSFlow hν f (t₁ + s) u₀
  have hv_traj : IsTrajectory ν (17 / 12) f advection (trueNSFlow hν f t₁ u₀) v :=
    isTrajectory_shift (trueNSFlow_solves hν f u₀) t₁
  have hv0_norm : ‖trueNSFlow hν f t₁ u₀‖ ≤ R₀ := by
    have ht1_le : t₁ ≤ τ₀ := by change (τ₀ : ℝ) / 4 ≤ (τ₀ : ℝ); linarith
    rw [hS_eq_loc t₁ ht1_le]
    exact katoLocalOfBall_norm_le_R hν f le_rfl u₀ hu₀ _
  -- Build g(s) = invSqrtAdvBilin (v s) (v s) on (0, r)
  classical
  have hv34_ioo : ∀ s ∈ Set.Ioo (0 : ℝ) (r : ℝ),
      HasSobolev (3 / 4) (v s.toNNReal) ∧ sobolevNorm (3 / 4) (v s.toNNReal) ≤ M34 := by
    intro s hs
    have hs_coe : (s.toNNReal : ℝ) = s := Real.coe_toNNReal s (le_of_lt hs.1)
    have hlo : (τ₀ : ℝ) / 4 ≤ ((t₁ + s.toNNReal : ℝ≥0) : ℝ) := by
      rw [NNReal.coe_add, hs_coe]; change (τ₀ : ℝ) / 4 ≤ (τ₀ : ℝ) / 4 + s; linarith [hs.1]
    have hhi : t₁ + s.toNNReal ≤ τ₀ := by
      change (τ₀ : ℝ) / 4 + (s.toNNReal : ℝ) ≤ (τ₀ : ℝ)
      rw [hs_coe]
      have hs2 : s < (t : ℝ) - (τ₀ : ℝ) / 4 := hs.2
      linarith [NNReal.coe_le_coe.mpr ht_hi]
    exact h34_on (t₁ + s.toNNReal) hlo hhi
  let g : ℝ → Velocity := fun s =>
    if hs : s ∈ Set.Ioo (0 : ℝ) (r : ℝ) then
      invSqrtAdvBilin (v s.toNNReal) (v s.toNNReal)
        (invSqrtAdvBilin_summable_of_H34 (hv34_ioo s hs).1 (hv34_ioo s hs).1).1
    else 0
  have hge_eq : ∀ k j, ∀ s ∈ Set.Ioo (0 : ℝ) (r : ℝ),
      (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * ((r : ℝ) - s)) : ℂ) *
        ((eigenvalue k ^ ((1 : ℝ) / 2) : ℝ) : ℂ) * (g s).val k j =
      (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * ((r : ℝ) - s)) : ℂ) * advection (v s.toNNReal) k j := by
    intro k j s hs
    dsimp only [g]; rw [dif_pos hs, ← Real.sqrt_eq_rpow]
    rw [mul_assoc, preparedAdvection_invSqrtAdvBilin, advBilinCoeff_diag]
  have hae : ∀ k j, (fun s => (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * ((r : ℝ) - s)) : ℂ) *
        ((eigenvalue k ^ ((1 : ℝ) / 2) : ℝ) : ℂ) * (g s).val k j) =ᶠ[ae (volume.restrict (Set.uIoc 0 (r : ℝ)))]
      (fun s => (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * ((r : ℝ) - s)) : ℂ) * advection (v s.toNNReal) k j) := by
    intro k j
    rw [Set.uIoc_of_le (le_of_lt hr_pos)]
    have hnull : volume ((Set.Ioc (0 : ℝ) (r : ℝ)) \ (Set.Ioo (0 : ℝ) (r : ℝ))) = 0 :=
      measure_mono_null (fun s ⟨⟨h1, h2⟩, hnot⟩ =>
        Set.mem_singleton_iff.mpr (by by_contra hne; exact hnot ⟨h1, lt_of_le_of_ne h2 hne⟩))
        (measure_singleton (r : ℝ))
    filter_upwards [ae_restrict_mem measurableSet_Ioc,
      ae_restrict_of_ae (compl_mem_ae_iff.mpr hnull)] with s hs_ioc hs_not
    have hs_ioo : s ∈ Set.Ioo (0 : ℝ) (r : ℝ) := by by_contra h; exact hs_not ⟨hs_ioc, h⟩
    exact hge_eq k j s hs_ioo
  have hcont_adv : ∀ k j, Continuous (fun s : ℝ =>
      (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * ((r : ℝ) - s)) : ℂ) * advection (v s.toNNReal) k j) := fun k j =>
    (Complex.continuous_ofReal.comp (Real.continuous_exp.comp
      (continuous_const.mul (continuous_const.sub continuous_id)))).mul
      ((continuous_advection_coord k j).comp (hv_traj.1.comp continuous_real_toNNReal))
  have hg_int : ∀ k j, IntervalIntegrable (fun s =>
      (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * ((r : ℝ) - s)) : ℂ) *
        ((eigenvalue k ^ ((1 : ℝ) / 2) : ℝ) : ℂ) * (g s).val k j) volume 0 (r : ℝ) := by
    intro k j
    have h1 := (hcont_adv k j).intervalIntegrable (μ := volume) 0 (r : ℝ)
    rw [intervalIntegrable_iff] at h1 ⊢
    exact h1.congr (hae k j).symm
  have hg_bdd : ∀ s ∈ Set.Ioo (0 : ℝ) (r : ℝ),
      HasSobolev 0 (g s) ∧ sobolevNorm 0 (g s) ≤ (sobolev34Const * M34 ^ 2) * s ^ (-(0 : ℝ)) := by
    intro s hs
    have h0 : HasSobolev 0 (g s) := by
      unfold HasSobolev; simp_rw [Real.rpow_zero, one_mul]; exact vel_summable_norm_sq (g s)
    refine ⟨h0, ?_⟩
    have hnorm0 : sobolevNorm 0 (g s) = ‖g s‖ := by
      unfold sobolevNorm sobolevSq; simp_rw [Real.rpow_zero, one_mul]; rw [← vel_norm_sq, Real.sqrt_sq (norm_nonneg _)]
    rw [hnorm0, neg_zero, Real.rpow_zero, mul_one]; dsimp only [g]; rw [dif_pos hs]
    have h1 := invSqrtAdvBilin_norm_le_H34 (hv34_ioo s hs).1 (hv34_ioo s hs).1
      (invSqrtAdvBilin_summable_of_H34 (hv34_ioo s hs).1 (hv34_ioo s hs).1).1
    calc ‖invSqrtAdvBilin (v s.toNNReal) (v s.toNNReal) _‖
        ≤ sobolev34Const * sobolevNorm (3 / 4) (v s.toNNReal) * sobolevNorm (3 / 4) (v s.toNNReal) := h1
      _ ≤ sobolev34Const * M34 * M34 :=
          mul_le_mul (mul_le_mul_of_nonneg_left (hv34_ioo s hs).2 sobolev34Const_nonneg)
            (hv34_ioo s hs).2 (sobolevNorm_nonneg _ _) (mul_nonneg sobolev34Const_nonneg hM34_nn)
      _ = sobolev34Const * M34 ^ 2 := by ring
  have hbound := duhamel_weighted_sobolev_bound (ν := ν) (β := 17 / 12) (γ := 7 / 4) (δ := 1) (σ := 0)
    (b := 0) (M := sobolev34Const * M34 ^ 2) (t := (r : ℝ))
    hν (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)
    (mul_nonneg sobolev34Const_nonneg (sq_nonneg M34)) hr_pos g hg_int hg_bdd
  have hcoeff_eq : ∀ k : Mode, (WithLp.toLp 2 (fun j : Fin 2 =>
      ∫ s in (0 : ℝ)..(r : ℝ), (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * ((r : ℝ) - s)) : ℂ) *
        ((eigenvalue k ^ ((1 : ℝ) / 2) : ℝ) : ℂ) * (g s).val k j)) = advDuhamelCoeff ν v (r : ℝ) k := by
    intro k; ext j; unfold advDuhamelCoeff
    exact intervalIntegral.integral_congr_ae (by
      have h := hae k j
      rw [Set.uIoc_of_le (le_of_lt hr_pos)] at h
      filter_upwards [ae_imp_of_ae_restrict h] with s hs hmem
      rw [Set.uIoc_of_le (le_of_lt hr_pos)] at hmem
      exact hs hmem)
  simp_rw [hcoeff_eq] at hbound
  -- Assemble w = mkVelocity (advDuhamelCoeff ν v r) ∈ H^{7/4}
  have hw_sum0 : Summable (fun k : Mode => ‖advDuhamelCoeff ν v (r : ℝ) k‖ ^ 2) := by
    refine Summable.of_nonneg_of_le (fun _ => sq_nonneg _) (fun k => ?_) hbound.1
    by_cases hk : k = 0
    · subst hk; rw [advDuhamelCoeff_zero_mode, norm_zero, zero_pow two_ne_zero, mul_zero]
    · exact le_mul_of_one_le_left (sq_nonneg _) (Real.one_le_rpow (eigenvalue_ge_one hk) (by norm_num))
  let w : Velocity := mkVelocity (advDuhamelCoeff ν v (r : ℝ)) hw_sum0
    (advDuhamelCoeff_zero_mode ν v (r : ℝ)) (advDuhamelCoeff_real ν hv_traj.1 (r : ℝ))
    (advDuhamelCoeff_div ν hv_traj.1 (r : ℝ))
  have hvr_eq : trueNSFlow hν f t u₀ =
      heatSemigroup ν (17 / 12) (le_of_lt hν) r (trueNSFlow hν f t₁ u₀) +
      duhamelForce ν (17 / 12) hν (by norm_num) f r - w := by
    rw [← ht_eq]
    exact vel_ext fun k j => isTrajectory_duhamel_coord hν hv_traj r hr_pos k j
  rw [hvr_eq]
  -- Heat term in H^{7/4}
  have hh := heatSemigroup_sobolev (ν := ν) (β := 17 / 12) (s := 7 / 4)
    hν (by norm_num) (by norm_num) hr_pos (trueNSFlow hν f t₁ u₀)
  have hh_bd : sobolevNorm (7 / 4) (heatSemigroup ν (17 / 12) (le_of_lt hν) r (trueNSFlow hν f t₁ u₀)) ≤ C_heat1 := by
    have hpow_le : (2 * ν * (r : ℝ)) ^ (-(7 / 4 : ℝ) / (2 * (17 / 12 : ℝ))) ≤
        (2 * ν * ((τ₀ : ℝ) / 4)) ^ (-(7 / 4 : ℝ) / (2 * (17 / 12 : ℝ))) :=
      Real.rpow_le_rpow_of_nonpos (by positivity) (by nlinarith) (by norm_num)
    calc sobolevNorm (7 / 4) _
        ≤ Real.sqrt (max 1 (((7 / 4 : ℝ) / (17 / 12 : ℝ)) ^ ((7 / 4 : ℝ) / (17 / 12 : ℝ)))) *
            (2 * ν * (r : ℝ)) ^ (-(7 / 4 : ℝ) / (2 * (17 / 12 : ℝ))) * ‖trueNSFlow hν f t₁ u₀‖ := hh.2
      _ ≤ C_heat1 := mul_le_mul (mul_le_mul_of_nonneg_left hpow_le (Real.sqrt_nonneg _))
            hv0_norm (norm_nonneg _) (mul_nonneg (Real.sqrt_nonneg _) (Real.rpow_nonneg (by positivity) _))
  -- Forcing term in H^{7/4}
  have hf0 : HasSobolev 0 f := by
    unfold HasSobolev; simp_rw [Real.rpow_zero, one_mul]; exact vel_summable_norm_sq f
  have hforce := duhamelForce_sobolev (ν := ν) (β := 17 / 12) (s := 0) hν (by norm_num) hf0 r
  have hforce74 : HasSobolev (7 / 4) (duhamelForce ν (17 / 12) hν (by norm_num) f r) :=
    hasSobolev_mono (by norm_num : (7 / 4 : ℝ) ≤ 0 + 2 * (17 / 12)) hforce.1
  have hforce_bd : sobolevNorm (7 / 4) (duhamelForce ν (17 / 12) hν (by norm_num) f r) ≤ ‖f‖ / ν := by
    have hf_norm0 : sobolevNorm 0 f = ‖f‖ := by
      unfold sobolevNorm sobolevSq; simp_rw [Real.rpow_zero, one_mul]; rw [← vel_norm_sq, Real.sqrt_sq (norm_nonneg _)]
    have hsn : sobolevNorm (0 + 2 * (17 / 12)) (duhamelForce ν (17 / 12) hν (by norm_num) f r) ≤ sobolevNorm 0 f / ν := by
      unfold sobolevNorm
      calc Real.sqrt (sobolevSq (0 + 2 * (17 / 12)) _)
          ≤ Real.sqrt (1 / ν ^ 2 * sobolevSq 0 f) := Real.sqrt_le_sqrt hforce.2
        _ = Real.sqrt (1 / ν ^ 2) * Real.sqrt (sobolevSq 0 f) := Real.sqrt_mul (by positivity) _
        _ = (1 / ν) * Real.sqrt (sobolevSq 0 f) := by rw [one_div, Real.sqrt_inv, Real.sqrt_sq (le_of_lt hν), one_div]
        _ = Real.sqrt (sobolevSq 0 f) / ν := by ring
    exact le_trans (sobolevNorm_mono (by norm_num) hforce.1) (by rwa [hf_norm0] at hsn)
  -- Advection term w in H^{7/4}
  have hw74 : HasSobolev (7 / 4) w := hbound.1
  have hw_bd : sobolevNorm (7 / 4) w ≤ C_adv1 := by
    have hpow_le : (r : ℝ) ^ ((1 : ℝ) - a1 - 0) ≤ (τ₀ : ℝ) ^ ((1 : ℝ) - a1 - 0) :=
      Real.rpow_le_rpow r.coe_nonneg hr_le (by dsimp only [a1]; norm_num)
    have hC1_nn : 0 ≤ C_peak1 * C_beta1 * (sobolev34Const * M34 ^ 2) := by
      have h1 : 0 ≤ C_peak1 := mul_nonneg (Real.sqrt_nonneg _) (Real.rpow_nonneg (by positivity) _)
      have h2 : 0 ≤ C_beta1 := mul_nonneg (Real.rpow_nonneg (by norm_num) _)
        (add_nonneg (div_nonneg zero_le_one (by dsimp only [a1]; norm_num)) (by norm_num))
      exact mul_nonneg (mul_nonneg h1 h2) (mul_nonneg sobolev34Const_nonneg (sq_nonneg M34))
    exact le_trans hbound.2 (mul_le_mul_of_nonneg_left hpow_le hC1_nn)
  have hlin74 := (hasSobolev_add hh.1 hforce74).1
  refine ⟨(hasSobolev_sub hlin74 hw74).1, ?_⟩
  have h1 := sobolevNorm_sub_le hlin74 hw74
  have h2 := sobolevNorm_add_le hh.1 hforce74
  dsimp only [M74]; linarith

/-- Step 2 smoothing (`H^{7/4} → H³` using `hf : hasForceRegularity f` and `advBilin_sobolev34_of_H74`!):
every `u₀` with `‖u₀‖ ≤ trueNSAbsRad ν f` is mapped by `trueNSFlow hν f τ₀` into `sobolevBall 3 R₃`! -/
lemma trueNS_smooth_H3 {ν : ℝ} (hν : 0 < ν) {f : Velocity} (hf : hasForceRegularity f) :
    let R₀ := trueNSAbsRad ν f
    let τ₀ := katoTimeOf hν (katoMK ν f R₀)
    ∃ R₃ : ℝ, 0 < R₃ ∧ ∀ u₀ : Velocity, ‖u₀‖ ≤ R₀ → trueNSFlow hν f τ₀ u₀ ∈ sobolevBall 3 R₃ := by
  set R₀ := trueNSAbsRad ν f
  set τ₀ := katoTimeOf hν (katoMK ν f R₀)
  have hτ₀_pos : 0 < (τ₀ : ℝ) := katoTimeOf_pos hν (katoMK ν f R₀)
  obtain ⟨M74, hM74_nn, h74⟩ := trueNS_smooth_H74 hν f
  -- Constants for Step 2 Duhamel bound (`γ = 3, δ = 0, σ = 3/4, b = 0 ⇒ a = 27/34 < 1`)
  set r : ℝ≥0 := ⟨(τ₀ : ℝ) / 2, by positivity⟩
  have hr_pos : 0 < (r : ℝ) := by change 0 < (τ₀ : ℝ) / 2; positivity
  set M_bil : ℝ := 8 * latConst (7 / 4) * M74 ^ 2
  have hMbil_nn : 0 ≤ M_bil := mul_nonneg (mul_nonneg (by norm_num) (latConst_nonneg _)) (sq_nonneg M74)
  set p2 : ℝ := ((3 : ℝ) + 0 - 3 / 4) / (17 / 12 : ℝ)
  set a2 : ℝ := ((3 : ℝ) + 0 - 3 / 4) / (2 * (17 / 12 : ℝ))
  set C_peak2 : ℝ := Real.sqrt (max 1 (p2 ^ p2)) * (2 * ν) ^ (-a2)
  set C_beta2 : ℝ := 2 ^ (a2 + (0 : ℝ) - 1) * (1 / (1 - a2) + 1 / (1 - (0 : ℝ)))
  set C_heat2 : ℝ := Real.sqrt (max 1 (((3 : ℝ) / (17 / 12 : ℝ)) ^ ((3 : ℝ) / (17 / 12 : ℝ)))) *
    (2 * ν * (r : ℝ)) ^ (-(3 : ℝ) / (2 * (17 / 12 : ℝ))) * R₀
  set C_force2 : ℝ := sobolevNorm (1 / 6) f / ν
  set C_adv2 : ℝ := C_peak2 * C_beta2 * M_bil * (r : ℝ) ^ ((1 : ℝ) - a2 - 0)
  set R₃ : ℝ := C_heat2 + C_force2 + C_adv2 + 1
  have hR₃_pos : 0 < R₃ := by
    have h1 : 0 ≤ C_heat2 := mul_nonneg (mul_nonneg (Real.sqrt_nonneg _) (Real.rpow_nonneg (by positivity) _))
      (le_of_lt (trueNSAbsRad_pos ν f))
    have h2 : 0 ≤ C_force2 := div_nonneg (sobolevNorm_nonneg _ _) (le_of_lt hν)
    have h3 : 0 ≤ C_peak2 := mul_nonneg (Real.sqrt_nonneg _) (Real.rpow_nonneg (by positivity) _)
    have h4 : 0 ≤ C_beta2 := mul_nonneg (Real.rpow_nonneg (by norm_num) _)
      (add_nonneg (div_nonneg zero_le_one (by dsimp only [a2]; norm_num)) (by norm_num))
    have h5 : 0 ≤ C_adv2 := mul_nonneg (mul_nonneg (mul_nonneg h3 h4) hMbil_nn) (Real.rpow_nonneg r.coe_nonneg _)
    dsimp only [R₃]; linarith
  refine ⟨R₃, hR₃_pos, fun u₀ hu₀ => ?_⟩
  have hrr : r + r = τ₀ := by
    apply Subtype.ext; change (τ₀ : ℝ) / 2 + (τ₀ : ℝ) / 2 = (τ₀ : ℝ); ring
  let v : ℝ≥0 → Velocity := fun s => trueNSFlow hν f (r + s) u₀
  have hv_traj : IsTrajectory ν (17 / 12) f advection (trueNSFlow hν f r u₀) v :=
    isTrajectory_shift (trueNSFlow_solves hν f u₀) r
  have hv0_norm : ‖trueNSFlow hν f r u₀‖ ≤ R₀ := by
    have hdec := trueNSFlow_l2_decay hν f u₀ r
    have hv2 : ‖u₀‖ ^ 2 ≤ R₀ ^ 2 := pow_le_pow_left₀ (norm_nonneg u₀) hu₀ 2
    have hf2 : ‖f‖ ^ 2 / ν ^ 2 ≤ R₀ ^ 2 := by rw [trueNSAbsRad_sq]; linarith
    have he_nn : 0 ≤ Real.exp (-ν * (r : ℝ)) := le_of_lt (Real.exp_pos _)
    have he_le1 : Real.exp (-ν * (r : ℝ)) ≤ 1 := Real.exp_le_one_iff.mpr (by nlinarith [r.coe_nonneg])
    have hsq : ‖trueNSFlow hν f r u₀‖ ^ 2 ≤ R₀ ^ 2 := by
      calc _ ≤ Real.exp (-ν * (r : ℝ)) * R₀ ^ 2 + (1 - Real.exp (-ν * (r : ℝ))) * R₀ ^ 2 :=
            le_trans hdec (add_le_add (mul_le_mul_of_nonneg_left hv2 he_nn)
              (mul_le_mul_of_nonneg_left hf2 (by linarith)))
        _ = R₀ ^ 2 := by ring
    nlinarith [norm_nonneg (trueNSFlow hν f r u₀), trueNSAbsRad_pos ν f]
  -- Build g(s) = advBilin (v s) (v s) ∈ H^{3/4} on (0, r)
  classical
  have hv74_ioo : ∀ s ∈ Set.Ioo (0 : ℝ) (r : ℝ),
      HasSobolev (7 / 4) (v s.toNNReal) ∧ sobolevNorm (7 / 4) (v s.toNNReal) ≤ M74 := by
    intro s hs
    have hs_coe : (s.toNNReal : ℝ) = s := Real.coe_toNNReal s (le_of_lt hs.1)
    have hlo : (τ₀ : ℝ) / 2 ≤ ((r + s.toNNReal : ℝ≥0) : ℝ) := by
      rw [NNReal.coe_add, hs_coe]; change (τ₀ : ℝ) / 2 ≤ (τ₀ : ℝ) / 2 + s; linarith [hs.1]
    have hhi : r + s.toNNReal ≤ τ₀ := by
      change (τ₀ : ℝ) / 2 + (s.toNNReal : ℝ) ≤ (τ₀ : ℝ)
      rw [hs_coe]; have hs2 : s < (τ₀ : ℝ) / 2 := hs.2; linarith
    exact h74 u₀ hu₀ (r + s.toNNReal) hlo hhi
  have hv_sum_adv : ∀ s (hs : s ∈ Set.Ioo (0 : ℝ) (r : ℝ)),
      Summable (fun k : Mode => ‖advBilinCoeff (v s.toNNReal) (v s.toNNReal) k‖ ^ 2) := fun s hs =>
    (advBilin_summable_of_l1_H1 (summable_l1_of_hasSobolev (by norm_num : (1 : ℝ) < 7 / 4) (hv74_ioo s hs).1).1
      (hasSobolev_mono (by norm_num : (1 : ℝ) ≤ 7 / 4) (hv74_ioo s hs).1)).1
  let g : ℝ → Velocity := fun s =>
    if hs : s ∈ Set.Ioo (0 : ℝ) (r : ℝ) then
      advBilin (v s.toNNReal) (v s.toNNReal) (hv_sum_adv s hs)
    else 0
  have hge_eq : ∀ k j, ∀ s ∈ Set.Ioo (0 : ℝ) (r : ℝ),
      (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * ((r : ℝ) - s)) : ℂ) *
        ((eigenvalue k ^ ((0 : ℝ) / 2) : ℝ) : ℂ) * (g s).val k j =
      (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * ((r : ℝ) - s)) : ℂ) * advection (v s.toNNReal) k j := by
    intro k j s hs
    dsimp only [g]; rw [dif_pos hs]
    rw [zero_div, Real.rpow_zero, Complex.ofReal_one, mul_one]
    change _ * advBilinCoeff (v s.toNNReal) (v s.toNNReal) k j = _
    rw [advBilinCoeff_diag]
  have hae : ∀ k j, (fun s => (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * ((r : ℝ) - s)) : ℂ) *
        ((eigenvalue k ^ ((0 : ℝ) / 2) : ℝ) : ℂ) * (g s).val k j) =ᶠ[ae (volume.restrict (Set.uIoc 0 (r : ℝ)))]
      (fun s => (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * ((r : ℝ) - s)) : ℂ) * advection (v s.toNNReal) k j) := by
    intro k j
    rw [Set.uIoc_of_le (le_of_lt hr_pos)]
    have hnull : volume ((Set.Ioc (0 : ℝ) (r : ℝ)) \ (Set.Ioo (0 : ℝ) (r : ℝ))) = 0 :=
      measure_mono_null (fun s ⟨⟨h1, h2⟩, hnot⟩ =>
        Set.mem_singleton_iff.mpr (by by_contra hne; exact hnot ⟨h1, lt_of_le_of_ne h2 hne⟩))
        (measure_singleton (r : ℝ))
    filter_upwards [ae_restrict_mem measurableSet_Ioc,
      ae_restrict_of_ae (compl_mem_ae_iff.mpr hnull)] with s hs_ioc hs_not
    have hs_ioo : s ∈ Set.Ioo (0 : ℝ) (r : ℝ) := by by_contra h; exact hs_not ⟨hs_ioc, h⟩
    exact hge_eq k j s hs_ioo
  have hcont_adv : ∀ k j, Continuous (fun s : ℝ =>
      (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * ((r : ℝ) - s)) : ℂ) * advection (v s.toNNReal) k j) := fun k j =>
    (Complex.continuous_ofReal.comp (Real.continuous_exp.comp
      (continuous_const.mul (continuous_const.sub continuous_id)))).mul
      ((continuous_advection_coord k j).comp (hv_traj.1.comp continuous_real_toNNReal))
  have hg_int : ∀ k j, IntervalIntegrable (fun s =>
      (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * ((r : ℝ) - s)) : ℂ) *
        ((eigenvalue k ^ ((0 : ℝ) / 2) : ℝ) : ℂ) * (g s).val k j) volume 0 (r : ℝ) := by
    intro k j
    have h1 := (hcont_adv k j).intervalIntegrable (μ := volume) 0 (r : ℝ)
    rw [intervalIntegrable_iff] at h1 ⊢
    exact h1.congr (hae k j).symm
  have hg_bdd : ∀ s ∈ Set.Ioo (0 : ℝ) (r : ℝ),
      HasSobolev (3 / 4) (g s) ∧ sobolevNorm (3 / 4) (g s) ≤ M_bil * s ^ (-(0 : ℝ)) := by
    intro s hs
    have hb34 := advBilin_sobolev34_of_H74 (hv74_ioo s hs).1 (hv74_ioo s hs).1
    dsimp only [g]; rw [dif_pos hs, neg_zero, Real.rpow_zero, mul_one]
    refine ⟨hb34.1, ?_⟩
    have h1 := hb34.2
    calc sobolevNorm (3 / 4) (advBilin (v s.toNNReal) (v s.toNNReal) (hv_sum_adv s hs))
        ≤ 8 * latConst (7 / 4) * sobolevNorm (7 / 4) (v s.toNNReal) * sobolevNorm (7 / 4) (v s.toNNReal) := h1
      _ ≤ 8 * latConst (7 / 4) * M74 * M74 :=
          mul_le_mul (mul_le_mul_of_nonneg_left (hv74_ioo s hs).2 (mul_nonneg (by norm_num) (latConst_nonneg _)))
            (hv74_ioo s hs).2 (sobolevNorm_nonneg _ _)
            (mul_nonneg (mul_nonneg (by norm_num) (latConst_nonneg _)) hM74_nn)
      _ = M_bil := by dsimp only [M_bil]; ring
  have hbound := duhamel_weighted_sobolev_bound (ν := ν) (β := 17 / 12) (γ := 3) (δ := 0) (σ := 3 / 4)
    (b := 0) (M := M_bil) (t := (r : ℝ))
    hν (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)
    hMbil_nn hr_pos g hg_int hg_bdd
  have hcoeff_eq : ∀ k : Mode, (WithLp.toLp 2 (fun j : Fin 2 =>
      ∫ s in (0 : ℝ)..(r : ℝ), (Real.exp (-ν * eigenvalue k ^ (17 / 12 : ℝ) * ((r : ℝ) - s)) : ℂ) *
        ((eigenvalue k ^ ((0 : ℝ) / 2) : ℝ) : ℂ) * (g s).val k j)) = advDuhamelCoeff ν v (r : ℝ) k := by
    intro k; ext j; unfold advDuhamelCoeff
    exact intervalIntegral.integral_congr_ae (by
      have h := hae k j
      rw [Set.uIoc_of_le (le_of_lt hr_pos)] at h
      filter_upwards [ae_imp_of_ae_restrict h] with s hs hmem
      rw [Set.uIoc_of_le (le_of_lt hr_pos)] at hmem
      exact hs hmem)
  simp_rw [hcoeff_eq] at hbound
  have hw_sum0 : Summable (fun k : Mode => ‖advDuhamelCoeff ν v (r : ℝ) k‖ ^ 2) := by
    refine Summable.of_nonneg_of_le (fun _ => sq_nonneg _) (fun k => ?_) hbound.1
    by_cases hk : k = 0
    · subst hk; rw [advDuhamelCoeff_zero_mode, norm_zero, zero_pow two_ne_zero, mul_zero]
    · exact le_mul_of_one_le_left (sq_nonneg _) (Real.one_le_rpow (eigenvalue_ge_one hk) (by norm_num))
  let w : Velocity := mkVelocity (advDuhamelCoeff ν v (r : ℝ)) hw_sum0
    (advDuhamelCoeff_zero_mode ν v (r : ℝ)) (advDuhamelCoeff_real ν hv_traj.1 (r : ℝ))
    (advDuhamelCoeff_div ν hv_traj.1 (r : ℝ))
  have hvr_eq : trueNSFlow hν f τ₀ u₀ =
      heatSemigroup ν (17 / 12) (le_of_lt hν) r (trueNSFlow hν f r u₀) +
      duhamelForce ν (17 / 12) hν (by norm_num) f r - w := by
    rw [← hrr]
    exact vel_ext fun k j => isTrajectory_duhamel_coord hν hv_traj r hr_pos k j
  rw [hvr_eq]
  -- 1. Heat term in H³
  have hh := heatSemigroup_sobolev (ν := ν) (β := 17 / 12) (s := 3)
    hν (by norm_num) (by norm_num) hr_pos (trueNSFlow hν f r u₀)
  have hh_bd : sobolevNorm 3 (heatSemigroup ν (17 / 12) (le_of_lt hν) r (trueNSFlow hν f r u₀)) ≤ C_heat2 :=
    le_trans hh.2 (mul_le_mul_of_nonneg_left hv0_norm
      (mul_nonneg (Real.sqrt_nonneg _) (Real.rpow_nonneg (by positivity) _)))
  -- 2. Forcing term in H³ using `hf : hasForceRegularity f` (`1/6 + 2 * 17/12 = 3`)!
  have hforce := duhamelForce_sobolev (ν := ν) (β := 17 / 12) (s := 1 / 6) hν (by norm_num) hf r
  have hexp3 : (1 / 6 : ℝ) + 2 * (17 / 12 : ℝ) = 3 := by norm_num
  rw [hexp3] at hforce
  have hforce_bd : sobolevNorm 3 (duhamelForce ν (17 / 12) hν (by norm_num) f r) ≤ C_force2 := by
    unfold sobolevNorm; dsimp only [C_force2, sobolevNorm]
    calc Real.sqrt (sobolevSq 3 _)
        ≤ Real.sqrt (1 / ν ^ 2 * sobolevSq (1 / 6) f) := Real.sqrt_le_sqrt hforce.2
      _ = Real.sqrt (1 / ν ^ 2) * Real.sqrt (sobolevSq (1 / 6) f) := Real.sqrt_mul (by positivity) _
      _ = Real.sqrt (sobolevSq (1 / 6) f) / ν := by
          rw [one_div, Real.sqrt_inv, Real.sqrt_sq (le_of_lt hν)]; ring
  -- 3. Advection term w in H³
  have hw3 : HasSobolev 3 w := hbound.1
  have hw_bd : sobolevNorm 3 w ≤ C_adv2 := hbound.2
  have hlin3 := (hasSobolev_add hh.1 hforce.1).1
  refine ⟨(hasSobolev_sub hlin3 hw3).1, ?_⟩
  have hnorm_le : sobolevNorm 3
      (heatSemigroup ν (17 / 12) (le_of_lt hν) r (trueNSFlow hν f r u₀) +
        duhamelForce ν (17 / 12) hν (by norm_num) f r - w) ≤ R₃ := by
    have h1 := sobolevNorm_sub_le hlin3 hw3
    have h2 := sobolevNorm_add_le hh.1 hforce.1
    dsimp only [R₃]; linarith
  rw [← sobolevNorm_sq]
  exact pow_le_pow_left₀ (sobolevNorm_nonneg _ _) hnorm_le 2

/-- **MAIN EXPORTED THEOREM OF `TrueNS.lean`**:
For every `ν > 0` and `f` with `hasForceRegularity f`, there exist a global true-NS solution semigroup
`S` at `β = 17/12`, an absorbing set `K`, and a radius `R > 0` with `K ⊆ sobolevBall 3 R`! -/
theorem exists_true_ns_semigroup_and_absorbing_set
    {ν : ℝ} (hν : 0 < ν) {f : Velocity} (hf : hasForceRegularity f) :
    ∃ (S : Flow) (K : Set Velocity) (R : ℝ),
      0 < R ∧
      IsSolutionSemigroup ν (17 / 12) f advection S ∧
      IsAbsorbingSet S K ∧
      K ⊆ sobolevBall 3 R := by
  set S := trueNSFlow hν f
  have hSem := trueNSFlow_isSolutionSemigroup hν f
  set R₀ := trueNSAbsRad ν f
  set τ₀ := katoTimeOf hν (katoMK ν f R₀)
  obtain ⟨R₃, hR₃_pos, hH3⟩ := trueNS_smooth_H3 hν hf
  let B₀ : Set Velocity := {u : Velocity | ‖u‖ ≤ R₀}
  let K : Set Velocity := S τ₀ '' B₀
  have hB₀_inv : ∀ (t : ℝ≥0) (u : Velocity), u ∈ B₀ → S t u ∈ B₀ := by
    intro t u hu
    change ‖trueNSFlow hν f t u‖ ≤ R₀
    have hdec := trueNSFlow_l2_decay hν f u t
    have hu2 : ‖u‖ ^ 2 ≤ R₀ ^ 2 := pow_le_pow_left₀ (norm_nonneg u) hu 2
    have hf2 : ‖f‖ ^ 2 / ν ^ 2 ≤ R₀ ^ 2 := by rw [trueNSAbsRad_sq]; linarith
    have he_nn : 0 ≤ Real.exp (-ν * (t : ℝ)) := le_of_lt (Real.exp_pos _)
    have he_le1 : Real.exp (-ν * (t : ℝ)) ≤ 1 := Real.exp_le_one_iff.mpr (by nlinarith [t.coe_nonneg])
    have hsq : ‖trueNSFlow hν f t u‖ ^ 2 ≤ R₀ ^ 2 := by
      calc _ ≤ Real.exp (-ν * (t : ℝ)) * R₀ ^ 2 + (1 - Real.exp (-ν * (t : ℝ))) * R₀ ^ 2 :=
            le_trans hdec (add_le_add (mul_le_mul_of_nonneg_left hu2 he_nn)
              (mul_le_mul_of_nonneg_left hf2 (by linarith)))
        _ = R₀ ^ 2 := by ring
    nlinarith [norm_nonneg (trueNSFlow hν f t u), trueNSAbsRad_pos ν f]
  have hK_sub : K ⊆ sobolevBall 3 R₃ := by
    rintro _ ⟨u, hu, rfl⟩
    exact hH3 u hu
  refine ⟨S, K, R₃, hR₃_pos, hSem, ?_, hK_sub⟩
  refine ⟨?_, ?_, ?_⟩
  · -- Boundedness of K (subset of closedBall 0 R₃)
    refine (Metric.isBounded_closedBall (x := (0 : Velocity)) (r := R₃)).subset fun w hw => ?_
    have hmem := hK_sub hw
    rw [Metric.mem_closedBall, dist_zero_right]
    have hsq : ‖w‖ ^ 2 ≤ R₃ ^ 2 := le_trans (norm_sq_le_sobolevSq (by norm_num) hmem.1) hmem.2
    nlinarith [norm_nonneg w]
  · -- Forward invariance of K = S τ₀ '' B₀
    rintro t _ ⟨u, hu, rfl⟩
    refine ⟨S t u, hB₀_inv t u hu, ?_⟩
    dsimp only [S]
    rw [← hSem.add_time t τ₀ u, add_comm, hSem.add_time τ₀ t u]
  · -- Absorption of every ball {‖u‖ ≤ R} into K
    intro R hR
    set T_abs : ℝ≥0 := ⟨Real.log (R ^ 2 + 1) / ν + 1, by
      have hlog : 0 ≤ Real.log (R ^ 2 + 1) := Real.log_nonneg (by nlinarith)
      positivity⟩
    refine ⟨T_abs + τ₀, fun u hu t ht => ?_⟩
    set s : ℝ≥0 := ⟨(t : ℝ) - (τ₀ : ℝ), by
      have ht' : (T_abs : ℝ) + (τ₀ : ℝ) ≤ (t : ℝ) := by exact_mod_cast ht
      linarith [T_abs.coe_nonneg]⟩
    have hs_ge : T_abs ≤ s := by
      change (T_abs : ℝ) ≤ (t : ℝ) - (τ₀ : ℝ)
      have ht' : (T_abs : ℝ) + (τ₀ : ℝ) ≤ (t : ℝ) := by exact_mod_cast ht
      linarith
    have ht_eq : τ₀ + s = t := by
      apply Subtype.ext; change (τ₀ : ℝ) + ((t : ℝ) - (τ₀ : ℝ)) = (t : ℝ); ring
    have hs_mem : S s u ∈ B₀ := by
      change ‖trueNSFlow hν f s u‖ ≤ R₀
      have hdec := trueNSFlow_l2_decay hν f u s
      have hνs : Real.log (R ^ 2 + 1) ≤ ν * (s : ℝ) := by
        have h1 : Real.log (R ^ 2 + 1) / ν ≤ (s : ℝ) :=
          le_trans (by change Real.log (R ^ 2 + 1) / ν ≤ Real.log (R ^ 2 + 1) / ν + 1; linarith)
            (NNReal.coe_le_coe.mpr hs_ge)
        linarith [(div_le_iff₀ hν).mp h1]
      have hexp_le : Real.exp (-ν * (s : ℝ)) ≤ (R ^ 2 + 1)⁻¹ := by
        rw [show -ν * (s : ℝ) = -(ν * (s : ℝ)) by ring, Real.exp_neg]
        have hpos : 0 < R ^ 2 + 1 := by positivity
        have h2 : R ^ 2 + 1 ≤ Real.exp (ν * (s : ℝ)) := by
          calc R ^ 2 + 1 = Real.exp (Real.log (R ^ 2 + 1)) := (Real.exp_log hpos).symm
            _ ≤ Real.exp (ν * (s : ℝ)) := Real.exp_le_exp.mpr hνs
        exact inv_anti₀ hpos h2
      have hterm1 : Real.exp (-ν * (s : ℝ)) * ‖u‖ ^ 2 ≤ 1 := by
        have hu2 : ‖u‖ ^ 2 ≤ R ^ 2 := pow_le_pow_left₀ (norm_nonneg u) hu 2
        calc Real.exp (-ν * (s : ℝ)) * ‖u‖ ^ 2
            ≤ (R ^ 2 + 1)⁻¹ * R ^ 2 :=
              mul_le_mul hexp_le hu2 (sq_nonneg _) (by positivity)
          _ ≤ (R ^ 2 + 1)⁻¹ * (R ^ 2 + 1) :=
              mul_le_mul_of_nonneg_left (by linarith) (by positivity)
          _ = 1 := inv_mul_cancel₀ (by positivity)
      have hterm2 : (1 - Real.exp (-ν * (s : ℝ))) * (‖f‖ ^ 2 / ν ^ 2) ≤ ‖f‖ ^ 2 / ν ^ 2 := by
        have h1 : 1 - Real.exp (-ν * (s : ℝ)) ≤ 1 := by linarith [Real.exp_pos (-ν * (s : ℝ))]
        exact le_trans (mul_le_mul_of_nonneg_right h1 (by positivity)) (by rw [one_mul])
      have hsq : ‖trueNSFlow hν f s u‖ ^ 2 ≤ R₀ ^ 2 := by
        rw [trueNSAbsRad_sq]; linarith
      nlinarith [norm_nonneg (trueNSFlow hν f s u), trueNSAbsRad_pos ν f]
    refine ⟨S s u, hs_mem, ?_⟩
    dsimp only [S]
    rw [← hSem.add_time τ₀ s u, ht_eq]


end PC002430
end Mod_TrueNS

open PC002430 in
theorem lower_hyperviscosity :
    ∃ β : ℝ, 1 < β ∧ β ≤ 17 / 12 ∧
      ∀ ν : ℝ, 0 < ν → ∀ f : Velocity, hasForceRegularity f →
        ∃ (S SPrepared : Flow) (K : Set Velocity) (F : Velocity → Velocity) (L : ℝ≥0),
          IsSolutionSemigroup ν β f advection S ∧
          IsAbsorbingSet S K ∧
          LipschitzWith L F ∧ Bornology.IsBounded (Set.range F) ∧
          (∀ u ∈ K, preparedAdvection F u = advection u) ∧
          IsSolutionSemigroup ν β f (preparedAdvection F) SPrepared ∧
          (∀ u ∈ K, ∀ t : ℝ≥0, SPrepared t u = S t u) ∧
          HasInertialManifold SPrepared := by 
  refine ⟨17 / 12, by norm_num, le_rfl, fun ν hν f hf => ?_⟩
  obtain ⟨S, K, R, hR_pos, hS, hAbs, hK_sub⟩ :=
    exists_true_ns_semigroup_and_absorbing_set hν hf
  obtain ⟨F, L, SPrepared, hLipF, hBddF, hAgreeBall, hSPrep, hIM⟩ :=
    exists_prepared_inertial_manifold hν f hR_pos
  have hAgreeK : ∀ u ∈ K, preparedAdvection F u = advection u :=
    fun u hu => hAgreeBall u (hK_sub hu)
  have hFlowEq : ∀ u ∈ K, ∀ t : ℝ≥0, SPrepared t u = S t u := by
    intro u hu
    have htraj : IsTrajectory ν (17 / 12) f (preparedAdvection F) u (fun t => S t u) := by
      have hSu := hS.solves u
      refine ⟨hSu.1, hSu.2.1, fun t k j => ?_⟩
      have hode := hSu.2.2 t k j
      have hfn :
          (fun s : ℝ =>
            let v := S s.toNNReal u
            f.val k j - ((ν * eigenvalue k ^ (17 / 12 : ℝ) : ℝ) : ℂ) * v.val k j -
              preparedAdvection F v k j) =
          (fun s : ℝ =>
            let v := S s.toNNReal u
            f.val k j - ((ν * eigenvalue k ^ (17 / 12 : ℝ) : ℝ) : ℂ) * v.val k j -
              advection v k j) :=
        funext fun s => by
          dsimp only
          rw [hAgreeK (S s.toNNReal u) (hAbs.forward_invariant s.toNNReal u hu)]
      simpa only [hfn] using hode
    have heq := hSPrep.unique u (fun t => S t u) htraj
    intro t
    exact (congrFun heq t).symm
  exact ⟨S, SPrepared, K, F, L, hS, hAbs, hLipF, hBddF, hAgreeK, hSPrep, hFlowEq, hIM⟩
