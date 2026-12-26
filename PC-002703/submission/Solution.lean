import Mathlib

namespace PC002703

open scoped BigOperators ComplexOrder ContDiff

noncomputable section

abbrev Site (D L : ℕ) := Fin D → Fin L
abbrev Configuration (D L q : ℕ) := Site D L → Fin q

abbrev Operator (D L q : ℕ) :=
  CStarMatrix (Configuration D L q) (Configuration D L q) ℂ

abbrev LocalOperator {D L : ℕ} (q : ℕ) (X : Finset (Site D L)) :=
  CStarMatrix (↥X → Fin q) (↥X → Fin q) ℂ

abbrev Interaction (D L q : ℕ) :=
  (X : Finset (Site D L)) → ℝ → LocalOperator q X

def parameterInterval : Set ℝ := Set.Icc 0 1

def latticeDistance {D L : ℕ} (x y : Site D L) : ℕ :=
  ∑ i, ((x i : ℤ) - (y i : ℤ)).natAbs

def diameter {D L : ℕ} (X : Finset (Site D L)) : ℕ :=
  X.sup fun x => X.sup fun y => latticeDistance x y

/-- Extend a local operator by the identity on the complement of its support. -/
def embed {D L q : ℕ} (X : Finset (Site D L)) (A : LocalOperator q X) : Operator D L q :=
  CStarMatrix.ofMatrix fun a b =>
    if ∀ x ∉ X, a x = b x then A (fun x => a x.val) (fun x => b x.val) else 0

def hamiltonian {D L q : ℕ} (Φ : Interaction D L q) (s : ℝ) : Operator D L q :=
  ∑ X : Finset (Site D L), embed X (Φ X s)

def TwoBodyPath {D L q : ℕ} (α J : ℝ) (Φ : Interaction D L q) : Prop :=
  (∀ X, ContDiffOn ℝ ∞ (Φ X) parameterInterval) ∧
    ∀ s ∈ parameterInterval, ∀ X,
      IsSelfAdjoint (Φ X s) ∧
      ((X = ∅ ∨ 2 < X.card) → Φ X s = 0) ∧
      max ‖Φ X s‖ ‖derivWithin (Φ X) parameterInterval s‖ ≤
        J * (1 + (diameter X : ℝ)) ^ (-α)

/-- A rank-one ground projection, with the spectrum on its orthogonal complement
at least `Δ` above the ground energy. -/
def IsGappedGroundProjection {D L q : ℕ} (Δ : ℝ) (H P : Operator D L q) : Prop :=
  ∃ E : ℝ, IsSelfAdjoint P ∧ P * P = P ∧ (CStarMatrix.ofMatrix.symm P).trace = 1 ∧
    H * P = (E : ℂ) • P ∧
    (CStarMatrix.ofMatrix.symm (H - (E : ℂ) • 1 - (Δ : ℂ) • (1 - P))).PosSemidef

/-- The bound on the interaction norm in Eq. (5) of arXiv:2507.03319, with `n = 1`. -/
def HasPolynomialMoment {D L q : ℕ} (β C : ℝ) (Ψ : Interaction D L q) : Prop :=
  ∀ s ∈ parameterInterval, ∀ x : Site D L,
    ∑ X ∈ (Finset.univ : Finset (Finset (Site D L))).filter (fun X => x ∈ X),
      (X.card : ℝ) * (1 + (diameter X : ℝ)) ^ β * ‖Ψ X s‖ ≤ C

def HasSpectralFlow {D L q : ℕ} (β C : ℝ) (P : ℝ → Operator D L q) : Prop :=
  ∃ (Ψ : Interaction D L q) (U : ℝ → Operator D L q),
    U 0 = 1 ∧
    (∀ X, ContinuousOn (Ψ X) parameterInterval) ∧
    HasPolynomialMoment β C Ψ ∧
    ∀ s ∈ parameterInterval,
      Ψ ∅ s = 0 ∧ (∀ X, IsSelfAdjoint (Ψ X s)) ∧
      U s ∈ unitary (Operator D L q) ∧
      HasDerivWithinAt U ((-Complex.I) • (hamiltonian Ψ s * U s)) parameterInterval s ∧
      P s = U s * P 0 * star (U s)

end

end PC002703

/-! ### Inlined from Lattice.lean -/
section Module_Lattice
namespace PC002703.Lattice

open scoped BigOperators
open PC002703

section Metric

variable {D L : ℕ}

lemma dist_self (x : Site D L) : latticeDistance x x = 0 := by
  simp [latticeDistance]

lemma dist_comm (x y : Site D L) : latticeDistance x y = latticeDistance y x := by
  simp only [latticeDistance]
  congr 1 with i
  rw [← Int.natAbs_neg, neg_sub]

lemma dist_triangle (x y z : Site D L) :
    latticeDistance x z ≤ latticeDistance x y + latticeDistance y z := by
  simp only [latticeDistance, ← Finset.sum_add_distrib]
  refine Finset.sum_le_sum fun i _ => ?_
  have h : ((x i : ℤ) - (z i : ℤ)) = ((x i : ℤ) - (y i : ℤ)) + ((y i : ℤ) - (z i : ℤ)) := by
    ring
  rw [h]
  exact Int.natAbs_add_le _ _

lemma dist_eq_zero_iff (x y : Site D L) : latticeDistance x y = 0 ↔ x = y := by
  constructor
  · intro h
    simp only [latticeDistance, Finset.sum_eq_zero_iff] at h
    ext i
    have hi := h i (Finset.mem_univ i)
    rw [Int.natAbs_eq_zero, sub_eq_zero] at hi
    exact_mod_cast hi
  · rintro rfl
    exact dist_self x

lemma dist_le_dim_mul (x y : Site D L) : latticeDistance x y ≤ D * L := by
  simp only [latticeDistance]
  calc
    ∑ i : Fin D, ((x i : ℤ) - (y i : ℤ)).natAbs ≤ ∑ _i : Fin D, L := by
      refine Finset.sum_le_sum fun i _ => ?_
      have hx : (x i : ℕ) < L := (x i).isLt
      have hy : (y i : ℕ) < L := (y i).isLt
      omega
    _ = D * L := by simp

end Metric

section Diameter

variable {D L : ℕ}

lemma dist_le_diameter {X : Finset (Site D L)} {x y : Site D L} (hx : x ∈ X) (hy : y ∈ X) :
    latticeDistance x y ≤ diameter X := by
  unfold diameter
  exact le_trans (Finset.le_sup (f := fun y => latticeDistance x y) hy)
    (Finset.le_sup (f := fun x => X.sup fun y => latticeDistance x y) hx)

lemma diameter_le_iff {X : Finset (Site D L)} {r : ℕ} :
    diameter X ≤ r ↔ ∀ x ∈ X, ∀ y ∈ X, latticeDistance x y ≤ r := by
  unfold diameter
  simp [Finset.sup_le_iff]

lemma diameter_mono {X Y : Finset (Site D L)} (h : X ⊆ Y) : diameter X ≤ diameter Y := by
  rw [diameter_le_iff]
  intro x hx y hy
  exact dist_le_diameter (h hx) (h hy)

@[simp]
lemma diameter_empty : diameter (∅ : Finset (Site D L)) = 0 := by
  simp [diameter]

@[simp]
lemma diameter_singleton (x : Site D L) : diameter ({x} : Finset (Site D L)) = 0 := by
  simp [diameter, dist_self]

lemma diameter_pair (x y : Site D L) :
    diameter ({x, y} : Finset (Site D L)) = latticeDistance x y := by
  apply le_antisymm
  · rw [diameter_le_iff]
    intro a ha b hb
    simp only [Finset.mem_insert, Finset.mem_singleton] at ha hb
    rcases ha with rfl | rfl <;> rcases hb with rfl | rfl
    · simp [dist_self]
    · exact le_rfl
    · rw [dist_comm]
    · simp [dist_self]
  · exact dist_le_diameter (by simp) (by simp)

lemma diameter_union_of_nonempty_inter {X Y : Finset (Site D L)} (h : (X ∩ Y).Nonempty) :
    diameter (X ∪ Y) ≤ diameter X + diameter Y := by
  obtain ⟨w, hw⟩ := h
  rw [Finset.mem_inter] at hw
  rw [diameter_le_iff]
  intro a ha b hb
  rw [Finset.mem_union] at ha hb
  rcases ha with ha | ha <;> rcases hb with hb | hb
  · exact le_trans (dist_le_diameter ha hb) (Nat.le_add_right _ _)
  · exact le_trans (dist_triangle a w b)
      (Nat.add_le_add (dist_le_diameter ha hw.1) (dist_le_diameter hw.2 hb))
  · exact le_trans (dist_triangle a w b)
      (by rw [add_comm]; exact Nat.add_le_add (dist_le_diameter hw.1 hb) (dist_le_diameter ha hw.2))
  · exact le_trans (dist_le_diameter ha hb) (Nat.le_add_left _ _)

lemma diameter_le_dim_mul (X : Finset (Site D L)) : diameter X ≤ D * L := by
  rw [diameter_le_iff]
  intro x _ y _
  exact dist_le_dim_mul x y

end Diameter

section Balls

variable {D L : ℕ}

def ball (x : Site D L) (R : ℕ) : Finset (Site D L) :=
  Finset.univ.filter fun y => latticeDistance x y ≤ R

def ballSet (X : Finset (Site D L)) (R : ℕ) : Finset (Site D L) :=
  Finset.univ.filter fun y => ∃ x ∈ X, latticeDistance x y ≤ R

@[simp]
lemma mem_ball {x y : Site D L} {R : ℕ} : y ∈ ball x R ↔ latticeDistance x y ≤ R := by
  simp [ball]

@[simp]
lemma mem_ballSet {X : Finset (Site D L)} {y : Site D L} {R : ℕ} :
    y ∈ ballSet X R ↔ ∃ x ∈ X, latticeDistance x y ≤ R := by
  simp [ballSet]

lemma self_mem_ball (x : Site D L) (R : ℕ) : x ∈ ball x R := by
  simp [dist_self]

lemma subset_ballSet (X : Finset (Site D L)) (R : ℕ) : X ⊆ ballSet X R := by
  intro x hx
  rw [mem_ballSet]
  exact ⟨x, hx, by simp [dist_self]⟩

lemma ballSet_mono {X Y : Finset (Site D L)} {R₁ R₂ : ℕ} (hXY : X ⊆ Y) (hR : R₁ ≤ R₂) :
    ballSet X R₁ ⊆ ballSet Y R₂ := by
  intro y hy
  rw [mem_ballSet] at hy ⊢
  rcases hy with ⟨x, hx, hxy⟩
  exact ⟨x, hXY hx, le_trans hxy hR⟩

lemma ballSet_union (X Y : Finset (Site D L)) (R : ℕ) :
    ballSet (X ∪ Y) R = ballSet X R ∪ ballSet Y R := by
  ext y
  simp only [mem_ballSet, Finset.mem_union]
  constructor
  · rintro ⟨x, hx | hx, hxy⟩
    · exact Or.inl ⟨x, hx, hxy⟩
    · exact Or.inr ⟨x, hx, hxy⟩
  · rintro (⟨x, hx, hxy⟩ | ⟨x, hx, hxy⟩)
    · exact ⟨x, Or.inl hx, hxy⟩
    · exact ⟨x, Or.inr hx, hxy⟩

lemma ballSet_eq_biUnion (X : Finset (Site D L)) (R : ℕ) :
    ballSet X R = X.biUnion fun x => ball x R := by
  ext y
  simp [mem_ballSet, mem_ball]

lemma ballSet_ballSet (X : Finset (Site D L)) (R₁ R₂ : ℕ) :
    ballSet (ballSet X R₁) R₂ ⊆ ballSet X (R₁ + R₂) := by
  intro z hz
  rw [mem_ballSet] at hz ⊢
  rcases hz with ⟨y, hy, hyz⟩
  rw [mem_ballSet] at hy
  rcases hy with ⟨x, hx, hxy⟩
  exact ⟨x, hx, le_trans (dist_triangle x y z) (Nat.add_le_add hxy hyz)⟩

lemma ballSet_eq_univ_of_le {X : Finset (Site D L)} (hX : X.Nonempty) {R : ℕ} (hR : D * L ≤ R) :
    ballSet X R = Finset.univ := by
  ext y
  simp only [mem_ballSet, Finset.mem_univ, iff_true]
  obtain ⟨x, hx⟩ := hX
  exact ⟨x, hx, le_trans (dist_le_dim_mul x y) hR⟩

lemma diameter_ballSet (X : Finset (Site D L)) (R : ℕ) :
    diameter (ballSet X R) ≤ diameter X + 2 * R := by
  rw [diameter_le_iff]
  intro a ha b hb
  rw [mem_ballSet] at ha hb
  rcases ha with ⟨x, hx, hxa⟩
  rcases hb with ⟨y, hy, hyb⟩
  calc
    latticeDistance a b ≤ latticeDistance a x + latticeDistance x b := dist_triangle a x b
    _ ≤ latticeDistance a x + (latticeDistance x y + latticeDistance y b) :=
      Nat.add_le_add_left (dist_triangle x y b) _
    _ = latticeDistance x a + latticeDistance x y + latticeDistance y b := by
      rw [dist_comm a x]; omega
    _ ≤ R + diameter X + R := by
      have h1 := dist_le_diameter hx hy
      omega
    _ = diameter X + 2 * R := by omega

lemma card_ball_le (x : Site D L) (R : ℕ) : (ball x R).card ≤ (2 * R + 1) ^ D := by
  let S : Finset (Fin D → ℤ) := Fintype.piFinset fun _ : Fin D => Finset.Icc (-(R : ℤ)) (R : ℤ)
  have hS : S.card = (2 * R + 1) ^ D := by
    simp only [S, Fintype.card_piFinset, Finset.prod_const, Finset.card_univ, Fintype.card_fin]
    congr 1
    rw [Int.card_Icc]
    omega
  rw [← hS]
  refine Finset.card_le_card_of_injOn (fun y i => (y i : ℤ) - (x i : ℤ)) ?_ ?_
  · intro y hy
    rw [Finset.mem_coe, mem_ball] at hy
    rw [Finset.mem_coe]
    simp only [S, Fintype.mem_piFinset, Finset.mem_Icc]
    intro i
    have hi : ((x i : ℤ) - (y i : ℤ)).natAbs ≤ R := by
      calc
        ((x i : ℤ) - (y i : ℤ)).natAbs ≤ ∑ j : Fin D, ((x j : ℤ) - (y j : ℤ)).natAbs :=
          Finset.single_le_sum (f := fun j => ((x j : ℤ) - (y j : ℤ)).natAbs)
            (fun _ _ => Nat.zero_le _) (Finset.mem_univ i)
        _ = latticeDistance x y := rfl
        _ ≤ R := hy
    omega
  · intro y₁ _ y₂ _ h
    ext i
    have hi : ((y₁ i : ℤ) - (x i : ℤ)) = ((y₂ i : ℤ) - (x i : ℤ)) := congr_fun h i
    omega

lemma card_ballSet_le (X : Finset (Site D L)) (R : ℕ) :
    (ballSet X R).card ≤ X.card * (2 * R + 1) ^ D := by
  rw [ballSet_eq_biUnion]
  calc
    (X.biUnion fun x => ball x R).card ≤ ∑ x ∈ X, (ball x R).card := Finset.card_biUnion_le
    _ ≤ ∑ _x ∈ X, (2 * R + 1) ^ D := Finset.sum_le_sum fun x _ => card_ball_le x R
    _ = X.card * (2 * R + 1) ^ D := by simp

lemma dist_from_inter {Z W S : Finset (Site D L)} {w : Site D L}
    (hwZ : w ∈ Z) (hwW : w ∈ W) {a b : ℕ}
    (hW : ∀ u ∈ W, ∀ s ∈ S, a ≤ latticeDistance u s)
    (hZ : diameter Z ≤ b) :
    ∀ z ∈ Z, ∀ s ∈ S, a - b ≤ latticeDistance z s := by
  intro z hz s hs
  have h1 : a ≤ latticeDistance w s := hW w hwW s hs
  have h2 : latticeDistance w z ≤ b := le_trans (dist_le_diameter hwZ hz) hZ
  have h3 : latticeDistance w s ≤ latticeDistance w z + latticeDistance z s := dist_triangle w z s
  omega

end Balls

section PowerLawSums

private lemma rpow_sub_rpow_eq_integral {γ : ℝ} (r : ℕ) :
    (1 + (r : ℝ)) ^ (-γ) - (1 + ((r + 1 : ℕ) : ℝ)) ^ (-γ) =
      γ * ∫ t in (r : ℝ)..((r + 1 : ℕ) : ℝ), (1 + t) ^ (-(γ + 1)) := by
  have hderiv : ∀ t ∈ Set.uIcc (r : ℝ) ((r + 1 : ℕ) : ℝ),
      HasDerivAt (fun x : ℝ => -(1 + x) ^ (-γ)) (γ * (1 + t) ^ (-(γ + 1))) t := by
    intro t ht
    have hpos : 0 < 1 + t := by
      have h1 : (r : ℝ) ≤ t := by
        rw [Set.uIcc_of_le (by exact_mod_cast Nat.le_succ r)] at ht
        exact ht.1
      linarith [Nat.cast_nonneg (α := ℝ) r]
    have h1 : HasDerivAt (fun x : ℝ => 1 + x) 1 t := (hasDerivAt_id t).const_add 1
    have h2 := h1.rpow_const (p := -γ) (Or.inl hpos.ne')
    have h3 := h2.neg
    convert h3 using 1
    have hexp : -(γ + 1) = -γ - 1 := by ring
    rw [hexp]
    ring
  have hint : IntervalIntegrable (fun t : ℝ => γ * (1 + t) ^ (-(γ + 1)))
      MeasureTheory.volume (r : ℝ) ((r + 1 : ℕ) : ℝ) := by
    refine ContinuousOn.intervalIntegrable ?_
    intro t ht
    have hpos : 0 < 1 + t := by
      rw [Set.uIcc_of_le (by exact_mod_cast Nat.le_succ r)] at ht
      linarith [ht.1, Nat.cast_nonneg (α := ℝ) r]
    exact (continuousAt_const.mul ((continuousAt_const.add continuousAt_id).rpow_const
      (Or.inl hpos.ne'))).continuousWithinAt
  have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt hderiv hint
  rw [intervalIntegral.integral_const_mul] at hftc
  linarith

private lemma integral_rpow_shift_le {p : ℝ} (hp : 0 < p) {a b : ℝ} (ha : 0 ≤ a) (hab : a ≤ b) :
    ∫ t in a..b, (1 + t) ^ (-(p + 1)) ≤ (1 / p) * (1 + a) ^ (-p) := by
  have hderiv : ∀ t ∈ Set.uIcc a b,
      HasDerivAt (fun x : ℝ => -(1 / p) * (1 + x) ^ (-p)) ((1 + t) ^ (-(p + 1))) t := by
    intro t ht
    rw [Set.uIcc_of_le hab] at ht
    have hpos : 0 < 1 + t := by linarith [ht.1]
    have h1 : HasDerivAt (fun x : ℝ => 1 + x) 1 t := (hasDerivAt_id t).const_add 1
    have h2 := h1.rpow_const (p := -p) (Or.inl hpos.ne')
    have h3 := h2.const_mul (-(1 / p))
    convert h3 using 1
    have hexp : -(p + 1) = -p - 1 := by ring
    rw [hexp]
    field_simp [hp.ne']
  have hint : IntervalIntegrable (fun t : ℝ => (1 + t) ^ (-(p + 1))) MeasureTheory.volume a b := by
    refine ContinuousOn.intervalIntegrable ?_
    intro t ht
    rw [Set.uIcc_of_le hab] at ht
    have hpos : 0 < 1 + t := by linarith [ht.1]
    exact ((continuousAt_const.add continuousAt_id).rpow_const (Or.inl hpos.ne')).continuousWithinAt
  rw [intervalIntegral.integral_eq_sub_of_hasDerivAt hderiv hint]
  have hposb : 0 < 1 + b := by linarith
  have hnonneg : 0 ≤ (1 / p) * (1 + b) ^ (-p) := by positivity
  linarith

private lemma step_bound (D : ℕ) {γ : ℝ} (hγ : (D : ℝ) < γ) (r : ℕ) :
    ((2 * r + 1 : ℕ) : ℝ) ^ D * ((1 + (r : ℝ)) ^ (-γ) - (1 + ((r + 1 : ℕ) : ℝ)) ^ (-γ)) ≤
      (2 : ℝ) ^ D * γ * ∫ t in (r : ℝ)..((r + 1 : ℕ) : ℝ), (1 + t) ^ (-(γ - (D : ℝ) + 1)) := by
  have hγpos : 0 < γ := lt_of_le_of_lt (Nat.cast_nonneg D) hγ
  rw [rpow_sub_rpow_eq_integral r]
  have hrle : (r : ℝ) ≤ ((r + 1 : ℕ) : ℝ) := by exact_mod_cast Nat.le_succ r
  rw [← mul_assoc, ← intervalIntegral.integral_const_mul, ← intervalIntegral.integral_const_mul]
  refine intervalIntegral.integral_mono_on hrle ?_ ?_ ?_
  · refine ContinuousOn.intervalIntegrable ?_
    intro t ht
    rw [Set.uIcc_of_le hrle] at ht
    have hpos : 0 < 1 + t := by linarith [ht.1, Nat.cast_nonneg (α := ℝ) r]
    exact (continuousAt_const.mul ((continuousAt_const.add continuousAt_id).rpow_const
      (Or.inl hpos.ne'))).continuousWithinAt
  · refine ContinuousOn.intervalIntegrable ?_
    intro t ht
    rw [Set.uIcc_of_le hrle] at ht
    have hpos : 0 < 1 + t := by linarith [ht.1, Nat.cast_nonneg (α := ℝ) r]
    exact (continuousAt_const.mul ((continuousAt_const.add continuousAt_id).rpow_const
      (Or.inl hpos.ne'))).continuousWithinAt
  · intro t ht
    have hpos : 0 < 1 + t := by linarith [ht.1, Nat.cast_nonneg (α := ℝ) r]
    have hbase : ((2 * r + 1 : ℕ) : ℝ) ≤ 2 * (1 + t) := by
      push_cast
      linarith [ht.1]
    have hpow : ((2 * r + 1 : ℕ) : ℝ) ^ D ≤ (2 * (1 + t)) ^ D :=
      pow_le_pow_left₀ (by positivity) hbase D
    rw [mul_pow] at hpow
    have h1 : ((2 * r + 1 : ℕ) : ℝ) ^ D * γ * (1 + t) ^ (-(γ + 1)) ≤
        ((2 : ℝ) ^ D * (1 + t) ^ D) * γ * (1 + t) ^ (-(γ + 1)) := by
      gcongr
    refine le_trans h1 ?_
    have hrp : (1 + t) ^ (D : ℝ) * (1 + t) ^ (-(γ + 1)) = (1 + t) ^ (-(γ - (D : ℝ) + 1)) := by
      rw [← Real.rpow_add hpos]
      congr 1
      ring
    rw [← Real.rpow_natCast (1 + t) D]
    calc
      (2 : ℝ) ^ D * (1 + t) ^ (D : ℝ) * γ * (1 + t) ^ (-(γ + 1))
          = (2 : ℝ) ^ D * γ * ((1 + t) ^ (D : ℝ) * (1 + t) ^ (-(γ + 1))) := by ring
      _ = (2 : ℝ) ^ D * γ * (1 + t) ^ (-(γ - (D : ℝ) + 1)) := by rw [hrp]
      _ ≤ _ := le_rfl

lemma sum_site_pow_tail_le (D : ℕ) (γ : ℝ) (hγ : (D : ℝ) < γ) :
    ∃ C > 0, ∀ (L : ℕ) (x : Site D L) (ℓ : ℕ),
      ∑ y ∈ (Finset.univ : Finset (Site D L)).filter (fun y => ℓ ≤ latticeDistance x y),
        (1 + (latticeDistance x y : ℝ)) ^ (-γ) ≤
        C * (1 + (ℓ : ℝ)) ^ (-(γ - (D : ℝ))) := by
  have hγD : 0 < γ - (D : ℝ) := sub_pos.mpr hγ
  have hγpos : 0 < γ := lt_of_le_of_lt (Nat.cast_nonneg D) hγ
  refine ⟨(2 : ℝ) ^ D * (1 + γ / (γ - (D : ℝ))), by positivity, ?_⟩
  intro L x ℓ
  set M := D * L
  by_cases hℓM : M < ℓ
  · have hempty : (Finset.univ : Finset (Site D L)).filter
        (fun y => ℓ ≤ latticeDistance x y) = ∅ := by
      rw [Finset.filter_eq_empty_iff]
      intro y _
      have := dist_le_dim_mul x y
      omega
    rw [hempty, Finset.sum_empty]
    positivity
  have hℓM : ℓ ≤ M := Nat.le_of_not_lt hℓM
  set f : ℕ → ℝ := fun k => (1 + (k : ℝ)) ^ (-γ)
  have htelescope : ∀ k ≤ M,
      f k = f (M + 1) + ∑ r ∈ Finset.Icc k M, (f r - f (r + 1)) := by
    intro k hk
    have hrec : ∀ n : ℕ, k ≤ n → f k = f (n + 1) + ∑ r ∈ Finset.Icc k n, (f r - f (r + 1)) := by
      intro n
      induction n with
      | zero =>
        intro hk0
        have hk' : k = 0 := Nat.eq_zero_of_le_zero hk0
        subst hk'
        simp
      | succ n ih =>
        intro hkn
        by_cases hkn' : k ≤ n
        · rw [Finset.sum_Icc_succ_top (by omega)]
          have := ih hkn'
          linarith
        · have hk' : k = n + 1 := by omega
          subst hk'
          simp
    exact hrec M hk
  have hfn_nonneg : ∀ r : ℕ, 0 ≤ f r - f (r + 1) := by
    intro r
    rw [sub_nonneg]
    exact Real.rpow_le_rpow_of_nonpos (by positivity)
      (by push_cast; linarith) (by linarith)
  set S_tail := (Finset.univ : Finset (Site D L)).filter (fun y => ℓ ≤ latticeDistance x y)
  have hrewrite : ∑ y ∈ S_tail, f (latticeDistance x y) =
      (S_tail.card : ℝ) * f (M + 1) +
        ∑ r ∈ Finset.Icc ℓ M,
          ((S_tail.filter (fun y => latticeDistance x y ≤ r)).card : ℝ) * (f r - f (r + 1)) := by
    calc
      ∑ y ∈ S_tail, f (latticeDistance x y)
          = ∑ y ∈ S_tail, (f (M + 1) +
              ∑ r ∈ Finset.Icc (latticeDistance x y) M, (f r - f (r + 1))) := by
            refine Finset.sum_congr rfl fun y _ => htelescope _ (dist_le_dim_mul x y)
      _ = ∑ y ∈ S_tail, f (M + 1) +
            ∑ y ∈ S_tail, ∑ r ∈ Finset.Icc (latticeDistance x y) M, (f r - f (r + 1)) := by
            rw [Finset.sum_add_distrib]
      _ = (S_tail.card : ℝ) * f (M + 1) +
            ∑ y ∈ S_tail, ∑ r ∈ Finset.Icc ℓ M,
              if latticeDistance x y ≤ r then (f r - f (r + 1)) else 0 := by
            congr 1
            · simp
            · refine Finset.sum_congr rfl fun y hy => ?_
              have hℓy : ℓ ≤ latticeDistance x y := (Finset.mem_filter.mp hy).2
              rw [← Finset.sum_filter]
              refine Finset.sum_congr ?_ (fun _ _ => rfl)
              ext r
              simp only [Finset.mem_Icc, Finset.mem_filter]
              omega
      _ = (S_tail.card : ℝ) * f (M + 1) +
            ∑ r ∈ Finset.Icc ℓ M, ∑ y ∈ S_tail,
              if latticeDistance x y ≤ r then (f r - f (r + 1)) else 0 := by
            rw [Finset.sum_comm]
      _ = (S_tail.card : ℝ) * f (M + 1) +
            ∑ r ∈ Finset.Icc ℓ M,
              ((S_tail.filter (fun y => latticeDistance x y ≤ r)).card : ℝ) *
                (f r - f (r + 1)) := by
            congr 1
            refine Finset.sum_congr rfl fun r _ => ?_
            rw [← Finset.sum_filter, Finset.sum_const, nsmul_eq_mul]
  have hterm1 : (S_tail.card : ℝ) * f (M + 1) ≤ (2 : ℝ) ^ D * (1 + (ℓ : ℝ)) ^ (-(γ - (D : ℝ))) := by
    have hcard : S_tail.card ≤ (2 * M + 1) ^ D := by
      calc
        S_tail.card ≤ (ball x M).card := by
          refine Finset.card_le_card fun y _ => ?_
          rw [mem_ball]
          exact dist_le_dim_mul x y
        _ ≤ (2 * M + 1) ^ D := card_ball_le x M
    have hcardR : (S_tail.card : ℝ) ≤ (2 : ℝ) ^ D * (1 + ((M + 1 : ℕ) : ℝ)) ^ (D : ℝ) := by
      have h1 : (S_tail.card : ℝ) ≤ ((2 * M + 1 : ℕ) : ℝ) ^ D := by exact_mod_cast hcard
      have h2 : ((2 * M + 1 : ℕ) : ℝ) ≤ 2 * (1 + ((M + 1 : ℕ) : ℝ)) := by
        push_cast; linarith
      calc
        (S_tail.card : ℝ) ≤ ((2 * M + 1 : ℕ) : ℝ) ^ D := h1
        _ ≤ (2 * (1 + ((M + 1 : ℕ) : ℝ))) ^ D := pow_le_pow_left₀ (by positivity) h2 D
        _ = (2 : ℝ) ^ D * (1 + ((M + 1 : ℕ) : ℝ)) ^ (D : ℝ) := by
          rw [mul_pow, Real.rpow_natCast]
    have hposM : (0 : ℝ) < 1 + ((M + 1 : ℕ) : ℝ) := by positivity
    calc
      (S_tail.card : ℝ) * f (M + 1)
          ≤ ((2 : ℝ) ^ D * (1 + ((M + 1 : ℕ) : ℝ)) ^ (D : ℝ)) *
              (1 + ((M + 1 : ℕ) : ℝ)) ^ (-γ) := by
            gcongr
      _ = (2 : ℝ) ^ D * ((1 + ((M + 1 : ℕ) : ℝ)) ^ (D : ℝ) *
            (1 + ((M + 1 : ℕ) : ℝ)) ^ (-γ)) := by ring
      _ = (2 : ℝ) ^ D * (1 + ((M + 1 : ℕ) : ℝ)) ^ (-(γ - (D : ℝ))) := by
            rw [← Real.rpow_add hposM]
            congr 2; ring
      _ ≤ (2 : ℝ) ^ D * (1 + (ℓ : ℝ)) ^ (-(γ - (D : ℝ))) := by
            have hle : (1 + ((M + 1 : ℕ) : ℝ)) ^ (-(γ - (D : ℝ))) ≤
                (1 + (ℓ : ℝ)) ^ (-(γ - (D : ℝ))) := by
              refine Real.rpow_le_rpow_of_nonpos (by positivity) ?_ (by linarith)
              have : (ℓ : ℝ) ≤ (M : ℝ) := by exact_mod_cast hℓM
              push_cast
              linarith
            exact mul_le_mul_of_nonneg_left hle (by positivity)
  have hterm2 :
      ∑ r ∈ Finset.Icc ℓ M,
        ((S_tail.filter (fun y => latticeDistance x y ≤ r)).card : ℝ) * (f r - f (r + 1)) ≤
        (2 : ℝ) ^ D * (γ / (γ - (D : ℝ))) * (1 + (ℓ : ℝ)) ^ (-(γ - (D : ℝ))) := by
    have hstep1 :
        ∑ r ∈ Finset.Icc ℓ M,
          ((S_tail.filter (fun y => latticeDistance x y ≤ r)).card : ℝ) * (f r - f (r + 1)) ≤
        ∑ r ∈ Finset.Icc ℓ M,
          (2 : ℝ) ^ D * γ *
            ∫ t in (r : ℝ)..((r + 1 : ℕ) : ℝ), (1 + t) ^ (-(γ - (D : ℝ) + 1)) := by
      refine Finset.sum_le_sum fun r _ => ?_
      have hcard : (S_tail.filter (fun y => latticeDistance x y ≤ r)).card ≤ (2 * r + 1) ^ D := by
        calc
          (S_tail.filter (fun y => latticeDistance x y ≤ r)).card ≤ (ball x r).card := by
            refine Finset.card_le_card fun y hy => ?_
            rw [mem_ball]
            exact (Finset.mem_filter.mp hy).2
          _ ≤ (2 * r + 1) ^ D := card_ball_le x r
      have hcardR : ((S_tail.filter (fun y => latticeDistance x y ≤ r)).card : ℝ) ≤
          ((2 * r + 1 : ℕ) : ℝ) ^ D := by exact_mod_cast hcard
      calc
        ((S_tail.filter (fun y => latticeDistance x y ≤ r)).card : ℝ) * (f r - f (r + 1))
            ≤ ((2 * r + 1 : ℕ) : ℝ) ^ D * (f r - f (r + 1)) :=
              mul_le_mul_of_nonneg_right hcardR (hfn_nonneg r)
        _ ≤ (2 : ℝ) ^ D * γ *
              ∫ t in (r : ℝ)..((r + 1 : ℕ) : ℝ), (1 + t) ^ (-(γ - (D : ℝ) + 1)) :=
              step_bound D hγ r
    have hsum_int :
        ∑ r ∈ Finset.Icc ℓ M, ∫ t in (r : ℝ)..((r + 1 : ℕ) : ℝ), (1 + t) ^ (-(γ - (D : ℝ) + 1)) =
        ∫ t in (ℓ : ℝ)..((M + 1 : ℕ) : ℝ), (1 + t) ^ (-(γ - (D : ℝ) + 1)) := by
      have hrec : ∀ n : ℕ, ℓ ≤ n →
          ∑ r ∈ Finset.Icc ℓ n,
            ∫ t in (r : ℝ)..((r + 1 : ℕ) : ℝ), (1 + t) ^ (-(γ - (D : ℝ) + 1)) =
          ∫ t in (ℓ : ℝ)..((n + 1 : ℕ) : ℝ), (1 + t) ^ (-(γ - (D : ℝ) + 1)) := by
        intro n
        induction n with
        | zero =>
          intro h0
          have hℓ0 : ℓ = 0 := Nat.eq_zero_of_le_zero h0
          subst hℓ0
          simp
        | succ n ih =>
          intro hℓn
          by_cases hℓn' : ℓ ≤ n
          · rw [Finset.sum_Icc_succ_top (by omega), ih hℓn']
            have hint1 : IntervalIntegrable (fun t : ℝ => (1 + t) ^ (-(γ - (D : ℝ) + 1)))
                MeasureTheory.volume (ℓ : ℝ) ((n + 1 : ℕ) : ℝ) := by
              refine ContinuousOn.intervalIntegrable ?_
              intro t ht
              rw [Set.uIcc_of_le (by exact_mod_cast Nat.le_succ_of_le hℓn')] at ht
              have hpos : 0 < 1 + t := by linarith [ht.1, Nat.cast_nonneg (α := ℝ) ℓ]
              exact ((continuousAt_const.add continuousAt_id).rpow_const
                (Or.inl hpos.ne')).continuousWithinAt
            have hint2 : IntervalIntegrable (fun t : ℝ => (1 + t) ^ (-(γ - (D : ℝ) + 1)))
                MeasureTheory.volume ((n + 1 : ℕ) : ℝ) ((n + 2 : ℕ) : ℝ) := by
              refine ContinuousOn.intervalIntegrable ?_
              intro t ht
              rw [Set.uIcc_of_le (by exact_mod_cast Nat.le_succ (n + 1))] at ht
              have hpos : 0 < 1 + t := by linarith [ht.1, Nat.cast_nonneg (α := ℝ) (n + 1)]
              exact ((continuousAt_const.add continuousAt_id).rpow_const
                (Or.inl hpos.ne')).continuousWithinAt
            exact intervalIntegral.integral_add_adjacent_intervals hint1 hint2
          · have hℓ' : ℓ = n + 1 := by omega
            subst hℓ'
            simp
      exact hrec M hℓM
    calc
      ∑ r ∈ Finset.Icc ℓ M,
        ((S_tail.filter (fun y => latticeDistance x y ≤ r)).card : ℝ) * (f r - f (r + 1))
          ≤ ∑ r ∈ Finset.Icc ℓ M,
              (2 : ℝ) ^ D * γ *
                ∫ t in (r : ℝ)..((r + 1 : ℕ) : ℝ), (1 + t) ^ (-(γ - (D : ℝ) + 1)) := hstep1
      _ = (2 : ℝ) ^ D * γ *
            ∑ r ∈ Finset.Icc ℓ M,
              ∫ t in (r : ℝ)..((r + 1 : ℕ) : ℝ), (1 + t) ^ (-(γ - (D : ℝ) + 1)) := by
            rw [← Finset.mul_sum]
      _ = (2 : ℝ) ^ D * γ *
            ∫ t in (ℓ : ℝ)..((M + 1 : ℕ) : ℝ), (1 + t) ^ (-(γ - (D : ℝ) + 1)) := by
            rw [hsum_int]
      _ ≤ (2 : ℝ) ^ D * γ * ((1 / (γ - (D : ℝ))) * (1 + (ℓ : ℝ)) ^ (-(γ - (D : ℝ)))) := by
            gcongr
            exact integral_rpow_shift_le hγD (Nat.cast_nonneg ℓ)
              (by exact_mod_cast Nat.le_succ_of_le hℓM)
      _ = (2 : ℝ) ^ D * (γ / (γ - (D : ℝ))) * (1 + (ℓ : ℝ)) ^ (-(γ - (D : ℝ))) := by ring
  calc
    ∑ y ∈ S_tail, (1 + (latticeDistance x y : ℝ)) ^ (-γ)
        = (S_tail.card : ℝ) * f (M + 1) +
            ∑ r ∈ Finset.Icc ℓ M,
              ((S_tail.filter (fun y => latticeDistance x y ≤ r)).card : ℝ) * (f r - f (r + 1)) :=
          hrewrite
    _ ≤ (2 : ℝ) ^ D * (1 + (ℓ : ℝ)) ^ (-(γ - (D : ℝ))) +
          (2 : ℝ) ^ D * (γ / (γ - (D : ℝ))) * (1 + (ℓ : ℝ)) ^ (-(γ - (D : ℝ))) :=
          add_le_add hterm1 hterm2
    _ = (2 : ℝ) ^ D * (1 + γ / (γ - (D : ℝ))) * (1 + (ℓ : ℝ)) ^ (-(γ - (D : ℝ))) := by ring

lemma sum_site_pow_le (D : ℕ) (γ : ℝ) (hγ : (D : ℝ) < γ) :
    ∃ C > 0, ∀ (L : ℕ) (x : Site D L),
      ∑ y : Site D L, (1 + (latticeDistance x y : ℝ)) ^ (-γ) ≤ C := by
  obtain ⟨C, hC, hbound⟩ := sum_site_pow_tail_le D γ hγ
  refine ⟨C, hC, fun L x => ?_⟩
  have h1 := hbound L x 0
  simp only [Nat.zero_le, Finset.filter_true, Nat.cast_zero, add_zero, Real.one_rpow, mul_one] at h1
  exact h1

lemma sum_twoBody_containing_tail_le (D : ℕ) (γ : ℝ) (hγ : (D : ℝ) < γ) :
    ∃ C > 0, ∀ (L : ℕ) (x : Site D L) (ℓ : ℕ),
      ∑ X ∈ (Finset.univ : Finset (Finset (Site D L))).filter
          (fun X => x ∈ X ∧ X.card ≤ 2 ∧ ℓ ≤ diameter X),
        (1 + (diameter X : ℝ)) ^ (-γ) ≤
        C * (1 + (ℓ : ℝ)) ^ (-(γ - (D : ℝ))) := by
  obtain ⟨C, hC, hbound⟩ := sum_site_pow_tail_le D γ hγ
  refine ⟨C, hC, fun L x ℓ => ?_⟩
  set S_X := (Finset.univ : Finset (Finset (Site D L))).filter
    (fun X => x ∈ X ∧ X.card ≤ 2 ∧ ℓ ≤ diameter X)
  set S_y := (Finset.univ : Finset (Site D L)).filter (fun y => ℓ ≤ latticeDistance x y)
  have hsub : S_X ⊆ S_y.image (fun y => ({x, y} : Finset (Site D L))) := by
    intro X hX
    simp only [S_X, Finset.mem_filter, Finset.mem_univ, true_and] at hX
    rcases hX with ⟨hxX, hcard, hdiam⟩
    rw [Finset.mem_image]
    by_cases h1 : X.card = 1
    · obtain ⟨a, rfl⟩ := Finset.card_eq_one.mp h1
      have ha : x = a := Finset.mem_singleton.mp hxX
      subst ha
      refine ⟨x, ?_, by simp⟩
      simp only [S_y, Finset.mem_filter, Finset.mem_univ, true_and]
      simpa [diameter_singleton, dist_self] using hdiam
    · have h2 : X.card = 2 := by
        have hpos : 1 ≤ X.card := Finset.one_le_card.mpr ⟨x, hxX⟩
        omega
      obtain ⟨a, b, hab, rfl⟩ := Finset.card_eq_two.mp h2
      simp only [Finset.mem_insert, Finset.mem_singleton] at hxX
      rcases hxX with rfl | rfl
      · refine ⟨b, ?_, rfl⟩
        simp only [S_y, Finset.mem_filter, Finset.mem_univ, true_and]
        rwa [← diameter_pair x b]
      · refine ⟨a, ?_, by rw [Finset.pair_comm]⟩
        simp only [S_y, Finset.mem_filter, Finset.mem_univ, true_and]
        rw [dist_comm, ← diameter_pair a x]
        exact hdiam
  calc
    ∑ X ∈ S_X, (1 + (diameter X : ℝ)) ^ (-γ)
        ≤ ∑ X ∈ S_y.image (fun y => ({x, y} : Finset (Site D L))),
            (1 + (diameter X : ℝ)) ^ (-γ) :=
          Finset.sum_le_sum_of_subset_of_nonneg hsub (fun _ _ _ => by positivity)
    _ ≤ ∑ y ∈ S_y, (1 + (diameter ({x, y} : Finset (Site D L)) : ℝ)) ^ (-γ) :=
          Finset.sum_image_le_of_nonneg (fun _ _ => by positivity)
    _ = ∑ y ∈ S_y, (1 + (latticeDistance x y : ℝ)) ^ (-γ) := by
          refine Finset.sum_congr rfl fun y _ => by rw [diameter_pair]
    _ ≤ C * (1 + (ℓ : ℝ)) ^ (-(γ - (D : ℝ))) := hbound L x ℓ

lemma sum_twoBody_containing_strict_tail_le (D : ℕ) (γ : ℝ) (hγ : (D : ℝ) < γ) :
    ∃ C > 0, ∀ (L : ℕ) (x : Site D L) (ℓ : ℕ),
      ∑ X ∈ (Finset.univ : Finset (Finset (Site D L))).filter
          (fun X => x ∈ X ∧ X.card ≤ 2 ∧ ℓ < diameter X),
        (1 + (diameter X : ℝ)) ^ (-γ) ≤
        C * (1 + (ℓ : ℝ)) ^ (-(γ - (D : ℝ))) := by
  obtain ⟨C, hC, hbound⟩ := sum_twoBody_containing_tail_le D γ hγ
  refine ⟨C, hC, fun L x ℓ => ?_⟩
  refine le_trans ?_ (hbound L x ℓ)
  refine Finset.sum_le_sum_of_subset_of_nonneg ?_ (fun _ _ _ => by positivity)
  intro X hX
  simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hX ⊢
  exact ⟨hX.1, hX.2.1, le_of_lt hX.2.2⟩

lemma sum_twoBody_containing_le (D : ℕ) (γ : ℝ) (hγ : (D : ℝ) < γ) :
    ∃ C > 0, ∀ (L : ℕ) (x : Site D L),
      ∑ X ∈ (Finset.univ : Finset (Finset (Site D L))).filter
          (fun X => x ∈ X ∧ X.card ≤ 2),
        (1 + (diameter X : ℝ)) ^ (-γ) ≤ C := by
  obtain ⟨C, hC, hbound⟩ := sum_twoBody_containing_tail_le D γ hγ
  refine ⟨C, hC, fun L x => ?_⟩
  have h := hbound L x 0
  simp only [Nat.zero_le, and_true, Nat.cast_zero, add_zero, Real.one_rpow, mul_one] at h
  exact h

end PowerLawSums

end PC002703.Lattice
end Module_Lattice

/-! ### Inlined from Filter.lean -/
section Module_Filter
namespace PC002703.Filter

open scoped BigOperators FourierTransform SchwartzMap
open MeasureTheory Real

noncomputable section

private def bumpFn (Δ : ℝ) (hΔ : 0 < Δ) : ContDiffBump (0 : ℝ) where
  rIn := Δ / (4 * Real.pi)
  rOut := Δ / (2 * Real.pi)
  rIn_pos := by positivity
  rIn_lt_rOut := by
    have h1 : (2 * Real.pi) < (4 * Real.pi) := by linarith [Real.pi_pos]
    exact div_lt_div_of_pos_left hΔ (by positivity) h1

private def bumpSchwartz (Δ : ℝ) (hΔ : 0 < Δ) : 𝓢(ℝ, ℂ) :=
  have hc : HasCompactSupport (fun ξ : ℝ => ((bumpFn Δ hΔ ξ : ℝ) : ℂ)) :=
    (bumpFn Δ hΔ).hasCompactSupport.comp_left Complex.ofReal_zero
  have hs : ContDiff ℝ (⊤ : ℕ∞) (fun ξ : ℝ => ((bumpFn Δ hΔ ξ : ℝ) : ℂ)) :=
    Complex.ofRealCLM.contDiff.comp (bumpFn Δ hΔ).contDiff
  hc.toSchwartzMap hs

private def kernelSchwartz (Δ : ℝ) (hΔ : 0 < Δ) : 𝓢(ℝ, ℂ) :=
  𝓕 (bumpSchwartz Δ hΔ)

private lemma bumpSchwartz_neg (Δ : ℝ) (hΔ : 0 < Δ) (ξ : ℝ) :
    bumpSchwartz Δ hΔ (-ξ) = bumpSchwartz Δ hΔ ξ := by
  change ((bumpFn Δ hΔ (-ξ) : ℝ) : ℂ) = ((bumpFn Δ hΔ ξ : ℝ) : ℂ)
  rw [(bumpFn Δ hΔ).neg ξ]

private lemma kernelSchwartz_even (Δ : ℝ) (hΔ : 0 < Δ) (t : ℝ) :
    kernelSchwartz Δ hΔ (-t) = kernelSchwartz Δ hΔ t := by
  change 𝓕 (bumpSchwartz Δ hΔ : ℝ → ℂ) (-t) = 𝓕 (bumpSchwartz Δ hΔ : ℝ → ℂ) t
  have hneg := Real.fourier_comp_linearIsometry (LinearIsometryEquiv.neg ℝ)
    (bumpSchwartz Δ hΔ : ℝ → ℂ) t
  change 𝓕 ((bumpSchwartz Δ hΔ : ℝ → ℂ) ∘ (fun x : ℝ => -x)) t =
    𝓕 (bumpSchwartz Δ hΔ : ℝ → ℂ) (-t) at hneg
  rw [← hneg]
  have heq : (bumpSchwartz Δ hΔ : ℝ → ℂ) ∘ (fun x : ℝ => -x) = (bumpSchwartz Δ hΔ : ℝ → ℂ) :=
    funext (bumpSchwartz_neg Δ hΔ)
  rw [heq]

private lemma kernelSchwartz_im_zero (Δ : ℝ) (hΔ : 0 < Δ) (t : ℝ) :
    (kernelSchwartz Δ hΔ t).im = 0 := by
  have hstar : starRingEnd ℂ (kernelSchwartz Δ hΔ t) = kernelSchwartz Δ hΔ (-t) := by
    change starRingEnd ℂ (𝓕 (bumpSchwartz Δ hΔ : ℝ → ℂ) t) = 𝓕 (bumpSchwartz Δ hΔ : ℝ → ℂ) (-t)
    rw [Real.fourier_eq', Real.fourier_eq', ← integral_conj]
    refine integral_congr_ae (Filter.Eventually.of_forall fun v => ?_)
    dsimp only
    simp only [smul_eq_mul, RCLike.inner_apply, conj_trivial]
    have hb : (bumpSchwartz Δ hΔ : ℝ → ℂ) v = ((bumpFn Δ hΔ v : ℝ) : ℂ) := rfl
    rw [hb, map_mul, Complex.conj_ofReal, ← Complex.exp_conj]
    congr 1
    congr 1
    simp only [map_mul, Complex.conj_ofReal, Complex.conj_I]
    push_cast
    ring
  rw [kernelSchwartz_even Δ hΔ t] at hstar
  exact Complex.conj_eq_iff_im.mp hstar

def filterKernel (Δ : ℝ) : ℝ → ℝ :=
  if hΔ : 0 < Δ then fun t => (kernelSchwartz Δ hΔ t).re else fun _ => 0

private lemma ofReal_filterKernel {Δ : ℝ} (hΔ : 0 < Δ) (t : ℝ) :
    (filterKernel Δ t : ℂ) = kernelSchwartz Δ hΔ t := by
  simp only [filterKernel, hΔ, ↓reduceDIte]
  apply Complex.ext
  · simp
  · simp [kernelSchwartz_im_zero Δ hΔ t]

lemma filterKernel_even {Δ : ℝ} (hΔ : 0 < Δ) (t : ℝ) :
    filterKernel Δ (-t) = filterKernel Δ t := by
  simp only [filterKernel, hΔ, ↓reduceDIte, kernelSchwartz_even Δ hΔ t]

lemma filterKernel_continuous {Δ : ℝ} (hΔ : 0 < Δ) : Continuous (filterKernel Δ) := by
  simp only [filterKernel, hΔ, ↓reduceDIte]
  exact Complex.continuous_re.comp (kernelSchwartz Δ hΔ).continuous

lemma filterKernel_integrable {Δ : ℝ} (hΔ : 0 < Δ) : Integrable (filterKernel Δ) := by
  have h1 : Integrable (kernelSchwartz Δ hΔ : ℝ → ℂ) := (kernelSchwartz Δ hΔ).integrable
  have h2 := Complex.reCLM.integrable_comp h1
  simpa [filterKernel, hΔ] using h2

lemma filterKernel_decay {Δ : ℝ} (hΔ : 0 < Δ) (M : ℕ) :
    ∃ C > 0, ∀ t : ℝ, (1 + |t|) ^ M * |filterKernel Δ t| ≤ C := by
  let S := (2 : ℝ) ^ M *
    (Finset.Iic (M, 0)).sup (fun m => SchwartzMap.seminorm ℝ m.1 m.2) (kernelSchwartz Δ hΔ)
  refine ⟨S + 1, by positivity, fun t => ?_⟩
  have hnorm : |filterKernel Δ t| = ‖kernelSchwartz Δ hΔ t‖ := by
    rw [← ofReal_filterKernel hΔ t, Complex.norm_real, Real.norm_eq_abs]
  rw [hnorm]
  have h1 := SchwartzMap.one_add_le_sup_seminorm_apply (𝕜 := ℝ) (m := (M, 0))
    (k := M) (n := 0) le_rfl le_rfl (kernelSchwartz Δ hΔ) t
  simp only [Real.norm_eq_abs, norm_iteratedFDeriv_zero] at h1
  linarith

lemma filterKernel_fourier {Δ : ℝ} (hΔ : 0 < Δ) (ω : ℝ) :
    ∫ t : ℝ, (filterKernel Δ t : ℂ) * Complex.exp (Complex.I * (ω : ℂ) * (t : ℂ)) =
      bumpSchwartz Δ hΔ (ω / (2 * Real.pi)) := by
  have hinv_eq : 𝓕⁻ (kernelSchwartz Δ hΔ) = bumpSchwartz Δ hΔ :=
    FourierPair.fourierInv_fourier_eq (E := 𝓢(ℝ, ℂ)) (F := 𝓢(ℝ, ℂ)) (bumpSchwartz Δ hΔ)
  have hinv : (𝓕⁻ (kernelSchwartz Δ hΔ : ℝ → ℂ)) (ω / (2 * Real.pi)) =
      bumpSchwartz Δ hΔ (ω / (2 * Real.pi)) := by
    rw [← SchwartzMap.fourierInv_coe, hinv_eq]
  rw [← hinv, Real.fourierInv_eq']
  refine integral_congr_ae (Filter.Eventually.of_forall fun t => ?_)
  dsimp only
  rw [ofReal_filterKernel hΔ t, smul_eq_mul, mul_comm]
  congr 2
  simp only [RCLike.inner_apply, conj_trivial]
  have hpi : (2 * Real.pi : ℂ) ≠ 0 := by
    have : (0 : ℝ) < 2 * Real.pi := by positivity
    exact_mod_cast this.ne'
  push_cast
  field_simp [hpi]

lemma filterKernel_integral_one {Δ : ℝ} (hΔ : 0 < Δ) :
    ∫ t : ℝ, filterKernel Δ t = 1 := by
  have h := filterKernel_fourier hΔ 0
  simp only [Complex.ofReal_zero, mul_zero, zero_mul, Complex.exp_zero, mul_one, zero_div] at h
  have hbump : bumpSchwartz Δ hΔ 0 = 1 := by
    change ((bumpFn Δ hΔ 0 : ℝ) : ℂ) = 1
    rw [(bumpFn Δ hΔ).one_of_mem_closedBall (Metric.mem_closedBall_self (bumpFn Δ hΔ).rIn_pos.le)]
    simp
  rw [hbump] at h
  have hre := congr_arg Complex.re h
  rw [Complex.one_re] at hre
  have hcomm : (∫ t : ℝ, (filterKernel Δ t : ℂ)).re = ∫ t : ℝ, filterKernel Δ t := by
    simpa using (Complex.reCLM.integral_comp_comm (filterKernel_integrable hΔ).ofReal).symm
  linarith

lemma filterKernel_fourier_eq_zero {Δ : ℝ} (hΔ : 0 < Δ) {ω : ℝ} (hω : Δ ≤ |ω|) :
    ∫ t : ℝ, (filterKernel Δ t : ℂ) * Complex.exp (Complex.I * (ω : ℂ) * (t : ℂ)) = 0 := by
  rw [filterKernel_fourier hΔ ω]
  change ((bumpFn Δ hΔ (ω / (2 * Real.pi)) : ℝ) : ℂ) = 0
  have hdist : (bumpFn Δ hΔ).rOut ≤ dist (ω / (2 * Real.pi)) 0 := by
    rw [Real.dist_eq, sub_zero, abs_div, abs_of_pos (by positivity : (0 : ℝ) < 2 * Real.pi)]
    exact div_le_div_of_nonneg_right hω (by positivity)
  rw [(bumpFn Δ hΔ).zero_of_le_dist hdist]
  simp

private def filterWPos (Δ : ℝ) (t : ℝ) : ℝ :=
  - ∫ u in Set.Ioi t, filterKernel Δ u

def filterW (Δ : ℝ) (t : ℝ) : ℝ :=
  if 0 < t then filterWPos Δ t
  else if t < 0 then - filterWPos Δ (-t)
  else 0

lemma filterW_odd (Δ : ℝ) (t : ℝ) : filterW Δ (-t) = - filterW Δ t := by
  unfold filterW
  rcases lt_trichotomy t 0 with ht | rfl | ht
  · have hnt : 0 < -t := neg_pos.mpr ht
    simp [ht, hnt, not_lt.mpr ht.le]
  · simp
  · have hnt : -t < 0 := neg_lt_zero.mpr ht
    simp [ht, hnt, not_lt.mpr hnt.le]

private lemma filterWPos_eq_sub {Δ : ℝ} (hΔ : 0 < Δ) (t : ℝ) :
    filterWPos Δ t = filterWPos Δ 0 + ∫ u in (0 : ℝ)..t, filterKernel Δ u := by
  unfold filterWPos
  have hint : Integrable (filterKernel Δ) := filterKernel_integrable hΔ
  have hsplit : ∫ u in Set.Ioi (0 : ℝ), filterKernel Δ u =
      (∫ u in (0 : ℝ)..t, filterKernel Δ u) + ∫ u in Set.Ioi t, filterKernel Δ u := by
    rcases le_total 0 t with ht | ht
    · rw [intervalIntegral.integral_of_le ht]
      have hdisj : Disjoint (Set.Ioc 0 t) (Set.Ioi t) :=
        Set.disjoint_left.mpr fun _ h1 h2 => not_lt.mpr h1.2 h2
      have hunion : Set.Ioc 0 t ∪ Set.Ioi t = Set.Ioi (0 : ℝ) := Set.Ioc_union_Ioi_eq_Ioi ht
      rw [← setIntegral_union hdisj measurableSet_Ioi hint.integrableOn hint.integrableOn, hunion]
    · rw [intervalIntegral.integral_symm, intervalIntegral.integral_of_le ht]
      have hdisj : Disjoint (Set.Ioc t 0) (Set.Ioi 0) :=
        Set.disjoint_left.mpr fun _ h1 h2 => not_lt.mpr h1.2 h2
      have hunion : Set.Ioc t 0 ∪ Set.Ioi 0 = Set.Ioi t := Set.Ioc_union_Ioi_eq_Ioi ht
      have := setIntegral_union hdisj measurableSet_Ioi hint.integrableOn hint.integrableOn
      rw [hunion] at this
      linarith
  linarith

private lemma filterWPos_hasDerivAt {Δ : ℝ} (hΔ : 0 < Δ) (t : ℝ) :
    HasDerivAt (filterWPos Δ) (filterKernel Δ t) t := by
  have hfn : filterWPos Δ = fun x => filterWPos Δ 0 + ∫ u in (0 : ℝ)..x, filterKernel Δ u :=
    funext (filterWPos_eq_sub hΔ)
  rw [hfn]
  exact (intervalIntegral.integral_hasDerivAt_right
    ((filterKernel_continuous hΔ).intervalIntegrable 0 t)
    ((filterKernel_continuous hΔ).stronglyMeasurableAtFilter _ _)
    (filterKernel_continuous hΔ).continuousAt).const_add (filterWPos Δ 0)

private lemma integral_Iio_add_integral_Ioi {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
    {f : ℝ → E} (hf : Integrable f) :
    (∫ u in Set.Iio (0 : ℝ), f u) + (∫ u in Set.Ioi (0 : ℝ), f u) = ∫ u : ℝ, f u := by
  rw [← integral_Iic_eq_integral_Iio]
  have hdisj : Disjoint (Set.Iic (0 : ℝ)) (Set.Ioi (0 : ℝ)) :=
    Set.disjoint_left.mpr fun x h1 h2 => not_lt.mpr h1.out h2.out
  have hunion : Set.Iic (0 : ℝ) ∪ Set.Ioi (0 : ℝ) = Set.univ := Set.Iic_union_Ioi
  rw [← setIntegral_union hdisj measurableSet_Ioi hf.integrableOn hf.integrableOn, hunion,
    setIntegral_univ]

private lemma filterWPos_zero {Δ : ℝ} (hΔ : 0 < Δ) :
    filterWPos Δ 0 = -(1 / 2 : ℝ) := by
  unfold filterWPos
  have hint : Integrable (filterKernel Δ) := filterKernel_integrable hΔ
  have hcomp : ∫ u in Set.Iio (0 : ℝ), filterKernel Δ u = ∫ u in Set.Ioi (0 : ℝ), filterKernel Δ u := by
    rw [← integral_Iic_eq_integral_Iio]
    have h1 := integral_comp_neg_Ioi (f := filterKernel Δ) (c := (0 : ℝ))
    simp only [neg_zero] at h1
    rw [← h1]
    refine setIntegral_congr_fun measurableSet_Ioi fun u _ => filterKernel_even hΔ u
  have hsum := integral_Iio_add_integral_Ioi hint
  rw [hcomp, filterKernel_integral_one hΔ] at hsum
  linarith

private lemma integrableOn_Ioi_one_add_rpow {M : ℕ} {t : ℝ} (ht : 0 ≤ t) :
    IntegrableOn (fun u : ℝ => (1 + u) ^ (-(M + 2 : ℝ))) (Set.Ioi t) := by
  have h1 : Integrable (fun u : ℝ => (1 + ‖u‖) ^ (-(M + 2 : ℝ))) := by
    have hgt : (1 : ℝ) < (M + 2 : ℝ) := by linarith [Nat.cast_nonneg (α := ℝ) M]
    simpa [Real.norm_eq_abs] using
      integrable_one_add_norm (E := ℝ) (r := (M + 2 : ℝ)) (by simpa using hgt)
  refine h1.integrableOn.congr_fun ?_ measurableSet_Ioi
  intro u hu
  have hu0 : 0 ≤ u := le_trans ht (le_of_lt hu.out)
  simp [Real.norm_eq_abs, abs_of_nonneg hu0]

private lemma integral_Ioi_one_add_inv_pow {M : ℕ} (t : ℝ) (ht : 0 ≤ t) :
    ∫ u in Set.Ioi t, (1 + u) ^ (-(M + 2 : ℝ)) =
      (1 / ((M + 1 : ℕ) : ℝ)) * (1 + t) ^ (-(M + 1 : ℝ)) := by
  have hderiv : ∀ x ∈ Set.Ici t,
      HasDerivAt (fun y : ℝ => -(1 / ((M + 1 : ℕ) : ℝ)) * (1 + y) ^ (-(M + 1 : ℝ)))
        ((1 + x) ^ (-(M + 2 : ℝ))) x := by
    intro x hx
    have htx : t ≤ x := hx
    have hxpos : 0 < 1 + x := by linarith
    have h1 : HasDerivAt (fun y : ℝ => 1 + y) 1 x := (hasDerivAt_id x).const_add 1
    have h2 := h1.rpow_const (p := -(M + 1 : ℝ)) (Or.inl hxpos.ne')
    have h3 := h2.const_mul (-(1 / ((M + 1 : ℕ) : ℝ)))
    convert h3 using 1
    have hne : ((M + 1 : ℕ) : ℝ) ≠ 0 := by positivity
    have hexp : -(M + 2 : ℝ) = -(M + 1 : ℝ) - 1 := by ring
    rw [hexp]
    push_cast at hne ⊢
    field_simp [hne]
  have hint : IntegrableOn (fun u : ℝ => (1 + u) ^ (-(M + 2 : ℝ))) (Set.Ioi t) :=
    integrableOn_Ioi_one_add_rpow ht
  have htend : Filter.Tendsto
      (fun y : ℝ => -(1 / ((M + 1 : ℕ) : ℝ)) * (1 + y) ^ (-(M + 1 : ℝ)))
      Filter.atTop (nhds 0) := by
    have h1 : Filter.Tendsto (fun y : ℝ => 1 + y) Filter.atTop Filter.atTop :=
      Filter.tendsto_atTop_add_const_left Filter.atTop 1 Filter.tendsto_id
    have h2 : Filter.Tendsto (fun y : ℝ => (1 + y) ^ (-(M + 1 : ℝ))) Filter.atTop (nhds 0) :=
      (tendsto_rpow_neg_atTop (by positivity : (0 : ℝ) < M + 1)).comp h1
    simpa using h2.const_mul (-(1 / ((M + 1 : ℕ) : ℝ)))
  have hres := integral_Ioi_of_hasDerivAt_of_tendsto' hderiv hint htend
  linarith

lemma filterW_decay {Δ : ℝ} (hΔ : 0 < Δ) (M : ℕ) :
    ∃ C > 0, ∀ t : ℝ, (1 + |t|) ^ M * |filterW Δ t| ≤ C := by
  obtain ⟨C₀, hC₀, hdec⟩ := filterKernel_decay hΔ (M + 2)
  refine ⟨C₀, hC₀, fun t => ?_⟩
  have hpos_bound : ∀ s : ℝ, 0 < s → (1 + s) ^ M * |filterWPos Δ s| ≤ C₀ := by
    intro s hs
    have h1 : |filterWPos Δ s| ≤ ∫ u in Set.Ioi s, |filterKernel Δ u| := by
      unfold filterWPos
      rw [abs_neg]
      exact abs_integral_le_integral_abs
    have h2 : ∫ u in Set.Ioi s, |filterKernel Δ u| ≤
        ∫ u in Set.Ioi s, C₀ * (1 + u) ^ (-(M + 2 : ℝ)) := by
      refine setIntegral_mono_on (filterKernel_integrable hΔ).abs.integrableOn
        ((integrableOn_Ioi_one_add_rpow hs.le).const_mul C₀)
        measurableSet_Ioi fun u hu => ?_
      have hu0 : 0 < u := lt_trans hs hu.out
      have hupos : 0 < 1 + u := by linarith
      have hdu := hdec u
      rw [abs_of_pos hu0] at hdu
      have hpow : (1 + u) ^ (M + 2) * (1 + u) ^ (-(M + 2 : ℝ)) = 1 := by
        rw [← Real.rpow_natCast (1 + u) (M + 2), ← Real.rpow_add hupos]
        push_cast; simp
      calc
        |filterKernel Δ u| = |filterKernel Δ u| * 1 := (mul_one _).symm
        _ = |filterKernel Δ u| * ((1 + u) ^ (M + 2) * (1 + u) ^ (-(M + 2 : ℝ))) := by rw [hpow]
        _ = ((1 + u) ^ (M + 2) * |filterKernel Δ u|) * (1 + u) ^ (-(M + 2 : ℝ)) := by ring
        _ ≤ C₀ * (1 + u) ^ (-(M + 2 : ℝ)) := by gcongr
    rw [integral_const_mul, integral_Ioi_one_add_inv_pow (M := M) s hs.le] at h2
    have hspos : 0 < 1 + s := by linarith
    have hle1 : (1 / ((M + 1 : ℕ) : ℝ)) ≤ 1 := by
      rw [div_le_one (by positivity)]
      exact_mod_cast Nat.succ_pos M
    have hpowM : (1 + s) ^ M * (1 + s) ^ (-(M + 1 : ℝ)) ≤ 1 := by
      rw [← Real.rpow_natCast (1 + s) M, ← Real.rpow_add hspos]
      have hexp : (M : ℝ) + -(M + 1 : ℝ) = -1 := by ring
      rw [hexp]
      exact Real.rpow_le_one_of_one_le_of_nonpos (by linarith) (by norm_num)
    calc
      (1 + s) ^ M * |filterWPos Δ s|
          ≤ (1 + s) ^ M * (C₀ * ((1 / ((M + 1 : ℕ) : ℝ)) * (1 + s) ^ (-(M + 1 : ℝ)))) := by
            gcongr; exact le_trans h1 h2
      _ = C₀ * (1 / ((M + 1 : ℕ) : ℝ)) * ((1 + s) ^ M * (1 + s) ^ (-(M + 1 : ℝ))) := by ring
      _ ≤ C₀ * 1 * 1 := by gcongr
      _ = C₀ := by ring
  rcases lt_trichotomy t 0 with ht | rfl | ht
  · have hnt : 0 < -t := neg_pos.mpr ht
    rw [abs_of_neg ht]
    have hW : filterW Δ t = - filterWPos Δ (-t) := by
      simp [filterW, ht, not_lt.mpr ht.le]
    rw [hW, abs_neg]
    exact hpos_bound (-t) hnt
  · simp [filterW, hC₀.le]
  · rw [abs_of_pos ht]
    have hW : filterW Δ t = filterWPos Δ t := by simp [filterW, ht]
    rw [hW]
    exact hpos_bound t ht

lemma filterW_measurable {Δ : ℝ} (hΔ : 0 < Δ) : Measurable (filterW Δ) := by
  have hcont : Continuous (filterWPos Δ) :=
    continuous_iff_continuousAt.mpr fun t => (filterWPos_hasDerivAt hΔ t).continuousAt
  unfold filterW
  refine Measurable.ite measurableSet_Ioi hcont.measurable ?_
  refine Measurable.ite measurableSet_Iio (hcont.measurable.comp measurable_neg).neg measurable_const

lemma filterW_integrable {Δ : ℝ} (hΔ : 0 < Δ) : Integrable (filterW Δ) := by
  obtain ⟨C, hC, hdec⟩ := filterW_decay hΔ 2
  have hdom : Integrable (fun t : ℝ => C * (1 + |t|) ^ (-(2 : ℝ))) := by
    have h1 : Integrable (fun t : ℝ => (1 + ‖t‖) ^ (-(2 : ℝ))) := by
      simpa using integrable_one_add_norm (E := ℝ) (r := 2) (by norm_num)
    simpa [Real.norm_eq_abs] using h1.const_mul C
  refine hdom.mono' (filterW_measurable hΔ).aestronglyMeasurable (Filter.Eventually.of_forall fun t => ?_)
  rw [Real.norm_eq_abs]
  have hpos : 0 < 1 + |t| := by positivity
  have hpow : (1 + |t|) ^ (2 : ℕ) * (1 + |t|) ^ (-(2 : ℝ)) = 1 := by
    rw [← Real.rpow_natCast (1 + |t|) 2, ← Real.rpow_add hpos]
    norm_num
  have hdt := hdec t
  calc
    |filterW Δ t| = |filterW Δ t| * 1 := (mul_one _).symm
    _ = |filterW Δ t| * ((1 + |t|) ^ (2 : ℕ) * (1 + |t|) ^ (-(2 : ℝ))) := by rw [hpow]
    _ = ((1 + |t|) ^ (2 : ℕ) * |filterW Δ t|) * (1 + |t|) ^ (-(2 : ℝ)) := by ring
    _ ≤ C * (1 + |t|) ^ (-(2 : ℝ)) := by gcongr

lemma filterW_tail_bound {Δ : ℝ} (hΔ : 0 < Δ) (M : ℕ) :
    ∃ C > 0, ∀ T : ℝ, 1 ≤ T →
      ∫ t in {t : ℝ | T < |t|}, |filterW Δ t| ≤ C * T ^ (-(M : ℝ)) := by
  obtain ⟨C₀, hC₀, hdec⟩ := filterW_decay hΔ (M + 2)
  refine ⟨2 * C₀, by positivity, fun T hT => ?_⟩
  have hset : {t : ℝ | T < |t|} = Set.Iio (-T) ∪ Set.Ioi T := by
    ext t
    simp only [Set.mem_ofPred_eq, Set.mem_union, Set.mem_Iio, Set.mem_Ioi, lt_abs, lt_neg]
    tauto
  have hdisj : Disjoint (Set.Iio (-T)) (Set.Ioi T) :=
    Set.disjoint_left.mpr fun t h1 h2 => by linarith [h1.out, h2.out]
  rw [hset, setIntegral_union hdisj measurableSet_Ioi
    (filterW_integrable hΔ).abs.integrableOn (filterW_integrable hΔ).abs.integrableOn]
  have hsymm : ∫ t in Set.Iio (-T), |filterW Δ t| = ∫ t in Set.Ioi T, |filterW Δ t| := by
    rw [← integral_Iic_eq_integral_Iio, ← integral_comp_neg_Ioi]
    refine setIntegral_congr_fun measurableSet_Ioi fun t _ => by
      rw [filterW_odd, abs_neg]
  rw [hsymm, ← two_mul]
  have hpos_int : ∫ t in Set.Ioi T, |filterW Δ t| ≤
      ∫ t in Set.Ioi T, C₀ * (1 + t) ^ (-(M + 2 : ℝ)) := by
    refine setIntegral_mono_on (filterW_integrable hΔ).abs.integrableOn
      ((integrableOn_Ioi_one_add_rpow (by linarith)).const_mul C₀)
      measurableSet_Ioi fun t ht => ?_
    have htpos : 0 < t := lt_trans (by linarith) ht.out
    have h1pos : 0 < 1 + t := by linarith
    have hdt := hdec t
    rw [abs_of_pos htpos] at hdt
    have hpow : (1 + t) ^ (M + 2) * (1 + t) ^ (-(M + 2 : ℝ)) = 1 := by
      rw [← Real.rpow_natCast (1 + t) (M + 2), ← Real.rpow_add h1pos]
      push_cast; simp
    calc
      |filterW Δ t| = |filterW Δ t| * 1 := (mul_one _).symm
      _ = |filterW Δ t| * ((1 + t) ^ (M + 2) * (1 + t) ^ (-(M + 2 : ℝ))) := by rw [hpow]
      _ = ((1 + t) ^ (M + 2) * |filterW Δ t|) * (1 + t) ^ (-(M + 2 : ℝ)) := by ring
      _ ≤ C₀ * (1 + t) ^ (-(M + 2 : ℝ)) := by gcongr
  rw [integral_const_mul, integral_Ioi_one_add_inv_pow (M := M) T (by linarith)] at hpos_int
  have hle1 : (1 / ((M + 1 : ℕ) : ℝ)) ≤ 1 := by
    rw [div_le_one (by positivity)]
    exact_mod_cast Nat.succ_pos M
  have hrpow : (1 + T) ^ (-(M + 1 : ℝ)) ≤ T ^ (-(M : ℝ)) := by
    calc
      (1 + T) ^ (-(M + 1 : ℝ)) ≤ T ^ (-(M + 1 : ℝ)) :=
        Real.rpow_le_rpow_of_nonpos (by linarith) (by linarith) (by linarith)
      _ ≤ T ^ (-(M : ℝ)) :=
        Real.rpow_le_rpow_of_exponent_le hT (by linarith)
  calc
    2 * ∫ t in Set.Ioi T, |filterW Δ t|
        ≤ 2 * (C₀ * ((1 / ((M + 1 : ℕ) : ℝ)) * (1 + T) ^ (-(M + 1 : ℝ)))) := by gcongr
    _ ≤ 2 * (C₀ * (1 * T ^ (-(M : ℝ)))) := by gcongr
    _ = 2 * C₀ * T ^ (-(M : ℝ)) := by ring

lemma filterW_fourier_ibp {Δ : ℝ} (hΔ : 0 < Δ) {ω : ℝ} (hω : Δ ≤ |ω|) :
    ∫ t : ℝ, (filterW Δ t : ℂ) *
      (Complex.I * (ω : ℂ) * Complex.exp (Complex.I * (ω : ℂ) * (t : ℂ))) = 1 := by
  have hpos_ibp : ∀ α : ℝ,
      ∫ t in Set.Ioi (0 : ℝ),
        ((filterKernel Δ t : ℂ) * Complex.exp (Complex.I * (α : ℂ) * (t : ℂ)) +
          (filterWPos Δ t : ℂ) *
            (Complex.I * (α : ℂ) * Complex.exp (Complex.I * (α : ℂ) * (t : ℂ)))) =
        (1 / 2 : ℂ) := by
    intro α
    let F : ℝ → ℂ := fun t => (filterWPos Δ t : ℂ) * Complex.exp (Complex.I * (α : ℂ) * (t : ℂ))
    have hderiv : ∀ t ∈ Set.Ici (0 : ℝ),
        HasDerivAt F
          ((filterKernel Δ t : ℂ) * Complex.exp (Complex.I * (α : ℂ) * (t : ℂ)) +
            (filterWPos Δ t : ℂ) *
              (Complex.I * (α : ℂ) * Complex.exp (Complex.I * (α : ℂ) * (t : ℂ)))) t := by
      intro t _
      have h1 : HasDerivAt (fun x : ℝ => (filterWPos Δ x : ℂ)) (filterKernel Δ t : ℂ) t :=
        (filterWPos_hasDerivAt hΔ t).ofReal_comp
      have h2 : HasDerivAt (fun x : ℝ => Complex.exp (Complex.I * (α : ℂ) * (x : ℂ)))
          (Complex.I * (α : ℂ) * Complex.exp (Complex.I * (α : ℂ) * (t : ℂ))) t := by
        have hlin : HasDerivAt (fun x : ℝ => Complex.I * (α : ℂ) * (x : ℂ))
            (Complex.I * (α : ℂ)) t := by
          simpa using ((hasDerivAt_id t).ofReal_comp).const_mul (Complex.I * (α : ℂ))
        simpa [mul_comm] using hlin.cexp
      exact h1.mul h2
    have hint1 : IntegrableOn (fun t : ℝ =>
        (filterKernel Δ t : ℂ) * Complex.exp (Complex.I * (α : ℂ) * (t : ℂ))) (Set.Ioi 0) := by
      refine (filterKernel_integrable hΔ).norm.integrableOn.mono' ?_
        (Filter.Eventually.of_forall fun t => ?_)
      · exact ((Complex.continuous_ofReal.comp (filterKernel_continuous hΔ)).mul
          (Complex.continuous_exp.comp
            (continuous_const.mul Complex.continuous_ofReal))).aestronglyMeasurable
      · rw [norm_mul, Complex.norm_real]
        have hexp : ‖Complex.exp (Complex.I * (α : ℂ) * (t : ℂ))‖ = 1 := by
          rw [show Complex.I * (α : ℂ) * (t : ℂ) = ((α * t : ℝ) : ℂ) * Complex.I by push_cast; ring]
          exact Complex.norm_exp_ofReal_mul_I (α * t)
        rw [hexp, mul_one, Real.norm_eq_abs]
    have hint2 : IntegrableOn (fun t : ℝ =>
        (filterWPos Δ t : ℂ) *
          (Complex.I * (α : ℂ) * Complex.exp (Complex.I * (α : ℂ) * (t : ℂ)))) (Set.Ioi 0) := by
      have hcongr : Set.EqOn
          (fun t : ℝ => (filterWPos Δ t : ℂ) *
            (Complex.I * (α : ℂ) * Complex.exp (Complex.I * (α : ℂ) * (t : ℂ))))
          (fun t : ℝ => (filterW Δ t : ℂ) *
            (Complex.I * (α : ℂ) * Complex.exp (Complex.I * (α : ℂ) * (t : ℂ))))
          (Set.Ioi 0) := fun t ht => by simp [filterW, ht.out]
      rw [integrableOn_congr_fun hcongr measurableSet_Ioi]
      refine ((filterW_integrable hΔ).norm.const_mul |α|).integrableOn.mono' ?_
        (Filter.Eventually.of_forall fun t => ?_)
      · exact ((Complex.continuous_ofReal.measurable.comp (filterW_measurable hΔ)).mul
          (continuous_const.mul (Complex.continuous_exp.comp
            (continuous_const.mul Complex.continuous_ofReal))).measurable).aestronglyMeasurable
      · rw [norm_mul, norm_mul, norm_mul, Complex.norm_real, Complex.norm_real, Complex.norm_I,
          one_mul, Real.norm_eq_abs, Real.norm_eq_abs]
        have hexp : ‖Complex.exp (Complex.I * (α : ℂ) * (t : ℂ))‖ = 1 := by
          rw [show Complex.I * (α : ℂ) * (t : ℂ) = ((α * t : ℝ) : ℂ) * Complex.I by push_cast; ring]
          exact Complex.norm_exp_ofReal_mul_I (α * t)
        rw [hexp, mul_one, mul_comm]
    have htend : Filter.Tendsto F Filter.atTop (nhds 0) := by
      obtain ⟨C, hC, hdec⟩ := filterW_decay hΔ 1
      rw [tendsto_zero_iff_norm_tendsto_zero]
      refine squeeze_zero_norm' ?_ (by
        have h1 : Filter.Tendsto (fun t : ℝ => 1 + t) Filter.atTop Filter.atTop :=
          Filter.tendsto_atTop_add_const_left Filter.atTop 1 Filter.tendsto_id
        simpa using (tendsto_const_nhds.div_atTop h1 :
          Filter.Tendsto (fun t : ℝ => C / (1 + t)) Filter.atTop (nhds 0)))
      filter_upwards [Filter.eventually_gt_atTop (0 : ℝ)] with t ht
      rw [norm_norm]
      change ‖(filterWPos Δ t : ℂ) * Complex.exp (Complex.I * (α : ℂ) * (t : ℂ))‖ ≤ C / (1 + t)
      rw [norm_mul, Complex.norm_real]
      have hexp : ‖Complex.exp (Complex.I * (α : ℂ) * (t : ℂ))‖ = 1 := by
        rw [show Complex.I * (α : ℂ) * (t : ℂ) = ((α * t : ℝ) : ℂ) * Complex.I by push_cast; ring]
        exact Complex.norm_exp_ofReal_mul_I (α * t)
      rw [hexp, mul_one, Real.norm_eq_abs]
      have hdt := hdec t
      rw [pow_one, abs_of_pos ht] at hdt
      have hW : filterW Δ t = filterWPos Δ t := by simp [filterW, ht]
      rw [hW] at hdt
      rw [le_div_iff₀ (by linarith)]
      linarith
    have hres := integral_Ioi_of_hasDerivAt_of_tendsto' hderiv (hint1.add hint2) htend
    simp only [F, filterWPos_zero hΔ, Complex.ofReal_zero, mul_zero, Complex.exp_zero, mul_one,
      zero_sub, Complex.ofReal_neg, neg_neg] at hres
    simpa using hres
  have h1 := hpos_ibp ω
  have h2 := hpos_ibp (-ω)
  have hneg : ∫ t in Set.Iio (0 : ℝ),
      ((filterKernel Δ t : ℂ) * Complex.exp (Complex.I * (ω : ℂ) * (t : ℂ)) +
        (filterW Δ t : ℂ) * (Complex.I * (ω : ℂ) * Complex.exp (Complex.I * (ω : ℂ) * (t : ℂ)))) =
      (1 / 2 : ℂ) := by
    rw [← h2, ← integral_Iic_eq_integral_Iio]
    have hcomp := integral_comp_neg_Ioi (c := (0 : ℝ))
      (f := fun t : ℝ =>
        (filterKernel Δ t : ℂ) * Complex.exp (Complex.I * (ω : ℂ) * (t : ℂ)) +
          (filterW Δ t : ℂ) *
            (Complex.I * (ω : ℂ) * Complex.exp (Complex.I * (ω : ℂ) * (t : ℂ))))
    simp only [neg_zero] at hcomp
    rw [← hcomp]
    refine setIntegral_congr_fun measurableSet_Ioi fun t ht => ?_
    have hnt : -t < 0 := neg_lt_zero.mpr ht.out
    have hW : filterW Δ (-t) = -filterWPos Δ t := by
      simp [filterW, hnt, not_lt.mpr hnt.le]
    rw [filterKernel_even hΔ t, hW]
    push_cast
    have hexp : Complex.I * (ω : ℂ) * (-(t : ℂ)) = Complex.I * (-(ω : ℂ)) * (t : ℂ) := by ring
    rw [hexp]
    ring
  have hpos' : ∫ t in Set.Ioi (0 : ℝ),
      ((filterKernel Δ t : ℂ) * Complex.exp (Complex.I * (ω : ℂ) * (t : ℂ)) +
        (filterW Δ t : ℂ) * (Complex.I * (ω : ℂ) * Complex.exp (Complex.I * (ω : ℂ) * (t : ℂ)))) =
      (1 / 2 : ℂ) := by
    rw [← h1]
    refine setIntegral_congr_fun measurableSet_Ioi fun t ht => by
      simp [filterW, ht.out]
  have hint_k : Integrable (fun t : ℝ =>
      (filterKernel Δ t : ℂ) * Complex.exp (Complex.I * (ω : ℂ) * (t : ℂ))) := by
    refine (filterKernel_integrable hΔ).norm.mono' ?_ (Filter.Eventually.of_forall fun t => ?_)
    · exact ((Complex.continuous_ofReal.comp (filterKernel_continuous hΔ)).mul
        (Complex.continuous_exp.comp
          (continuous_const.mul Complex.continuous_ofReal))).aestronglyMeasurable
    · rw [norm_mul, Complex.norm_real]
      have hexp : ‖Complex.exp (Complex.I * (ω : ℂ) * (t : ℂ))‖ = 1 := by
        rw [show Complex.I * (ω : ℂ) * (t : ℂ) = ((ω * t : ℝ) : ℂ) * Complex.I by push_cast; ring]
        exact Complex.norm_exp_ofReal_mul_I (ω * t)
      rw [hexp, mul_one, Real.norm_eq_abs]
  have hint_w : Integrable (fun t : ℝ =>
      (filterW Δ t : ℂ) *
        (Complex.I * (ω : ℂ) * Complex.exp (Complex.I * (ω : ℂ) * (t : ℂ)))) := by
    refine ((filterW_integrable hΔ).norm.const_mul |ω|).mono' ?_
      (Filter.Eventually.of_forall fun t => ?_)
    · exact ((Complex.continuous_ofReal.measurable.comp (filterW_measurable hΔ)).mul
        (continuous_const.mul (Complex.continuous_exp.comp
          (continuous_const.mul Complex.continuous_ofReal))).measurable).aestronglyMeasurable
    · rw [norm_mul, norm_mul, norm_mul, Complex.norm_real, Complex.norm_real, Complex.norm_I,
        one_mul, Real.norm_eq_abs, Real.norm_eq_abs]
      have hexp : ‖Complex.exp (Complex.I * (ω : ℂ) * (t : ℂ))‖ = 1 := by
        rw [show Complex.I * (ω : ℂ) * (t : ℂ) = ((ω * t : ℝ) : ℂ) * Complex.I by push_cast; ring]
        exact Complex.norm_exp_ofReal_mul_I (ω * t)
      rw [hexp, mul_one, mul_comm]
  have htot : ∫ t : ℝ,
      ((filterKernel Δ t : ℂ) * Complex.exp (Complex.I * (ω : ℂ) * (t : ℂ)) +
        (filterW Δ t : ℂ) * (Complex.I * (ω : ℂ) * Complex.exp (Complex.I * (ω : ℂ) * (t : ℂ)))) = 1 := by
    have hsplit := integral_Iio_add_integral_Ioi (hint_k.add hint_w)
    simp only [Pi.add_apply] at hsplit
    rw [hneg, hpos'] at hsplit
    rw [← hsplit]
    norm_num
  rw [integral_add hint_k hint_w, filterKernel_fourier_eq_zero hΔ hω, zero_add] at htot
  exact htot

lemma filterW_fourier_eq {Δ : ℝ} (hΔ : 0 < Δ) {ω : ℝ} (hω : Δ ≤ |ω|) :
    ∫ t : ℝ, (filterW Δ t : ℂ) * Complex.exp (Complex.I * (ω : ℂ) * (t : ℂ)) =
      -Complex.I / (ω : ℂ) := by
  have hω0 : (ω : ℂ) ≠ 0 := by
    have : ω ≠ 0 := fun h => by rw [h, abs_zero] at hω; linarith
    exact_mod_cast this
  have hibp := filterW_fourier_ibp hΔ hω
  have hpull : ∫ t : ℝ, (filterW Δ t : ℂ) *
      (Complex.I * (ω : ℂ) * Complex.exp (Complex.I * (ω : ℂ) * (t : ℂ))) =
      (∫ t : ℝ, (filterW Δ t : ℂ) * Complex.exp (Complex.I * (ω : ℂ) * (t : ℂ))) *
        (Complex.I * (ω : ℂ)) := by
    rw [← integral_mul_const]
    refine integral_congr_ae (Filter.Eventually.of_forall fun t => by ring)
  rw [hpull] at hibp
  have hiω : Complex.I * (ω : ℂ) ≠ 0 := mul_ne_zero Complex.I_ne_zero hω0
  have hdiv : ∫ t : ℝ, (filterW Δ t : ℂ) * Complex.exp (Complex.I * (ω : ℂ) * (t : ℂ)) =
      1 / (Complex.I * (ω : ℂ)) := eq_div_of_mul_eq hiω hibp
  rw [hdiv]
  field_simp [Complex.I_ne_zero, hω0]
  simp

end

end PC002703.Filter
end Module_Filter

/-! ### Inlined from CStar.lean -/
section Module_CStar
namespace PC002703.CStar

open scoped BigOperators ComplexOrder
open PC002703

noncomputable section

variable {D L q : ℕ}

instance instNormedAlgebraRat {n : Type*} [Fintype n] [DecidableEq n] :
    NormedAlgebra ℚ (CStarMatrix n n ℂ) :=
  NormedAlgebra.restrictScalars ℚ ℂ (CStarMatrix n n ℂ)

instance instNormedSpaceReal {m n : Type*} [Fintype m] [Fintype n] :
    NormedSpace ℝ (CStarMatrix m n ℂ) where
  norm_smul_le r M := by
    have h : r • M = (r : ℂ) • M := by ext a b; simp [CStarMatrix.smul_apply, Complex.real_smul]
    rw [h, norm_smul, Complex.norm_real]

instance instNormedAlgebraReal {n : Type*} [Fintype n] [DecidableEq n] :
    NormedAlgebra ℝ (CStarMatrix n n ℂ) where
  norm_smul_le r M := norm_smul_le r M

instance instFiniteDimensional {m n : Type*} [Fintype m] [Fintype n] :
    FiniteDimensional ℂ (CStarMatrix m n ℂ) :=
  (CStarMatrix.ofMatrixL (m := m) (n := n) (A := ℂ)).toLinearEquiv.finiteDimensional

section EmbedRestrict

lemma embed_apply (X : Finset (Site D L)) (A : LocalOperator q X) (a b : Configuration D L q) :
    embed X A a b =
      if ∀ x ∉ X, a x = b x then A (fun x => a x.val) (fun x => b x.val) else 0 := rfl

lemma embed_zero (X : Finset (Site D L)) : embed X (0 : LocalOperator q X) = 0 := by
  ext a b
  simp [embed_apply]

lemma embed_one (X : Finset (Site D L)) : embed X (1 : LocalOperator q X) = 1 := by
  ext a b
  change (if ∀ x ∉ X, a x = b x then (1 : Matrix (↥X → Fin q) (↥X → Fin q) ℂ)
      (fun x => a x.val) (fun x => b x.val) else 0) =
    (1 : Matrix (Configuration D L q) (Configuration D L q) ℂ) a b
  simp only [Matrix.one_apply]
  by_cases h1 : ∀ x ∉ X, a x = b x
  · rw [if_pos h1]
    by_cases h2 : (fun x : ↥X => a x.val) = (fun x : ↥X => b x.val)
    · have hab : a = b := by
        funext x
        by_cases hx : x ∈ X
        · exact congr_fun h2 ⟨x, hx⟩
        · exact h1 x hx
      rw [if_pos h2, if_pos hab]
    · have hab : a ≠ b := fun h => h2 (by subst h; rfl)
      rw [if_neg h2, if_neg hab]
  · have hab : a ≠ b := fun h => h1 (by subst h; intro _ _; rfl)
    rw [if_neg h1, if_neg hab]

lemma embed_add (X : Finset (Site D L)) (A B : LocalOperator q X) :
    embed X (A + B) = embed X A + embed X B := by
  ext a b
  simp only [CStarMatrix.add_apply, embed_apply]
  by_cases h : ∀ x ∉ X, a x = b x
  · rw [if_pos h, if_pos h, if_pos h]
  · rw [if_neg h, if_neg h, if_neg h, add_zero]

lemma embed_sub (X : Finset (Site D L)) (A B : LocalOperator q X) :
    embed X (A - B) = embed X A - embed X B := by
  ext a b
  simp only [CStarMatrix.sub_apply, embed_apply]
  by_cases h : ∀ x ∉ X, a x = b x
  · rw [if_pos h, if_pos h, if_pos h]
  · rw [if_neg h, if_neg h, if_neg h, sub_zero]

lemma embed_neg (X : Finset (Site D L)) (A : LocalOperator q X) :
    embed X (-A) = -embed X A := by
  ext a b
  simp only [CStarMatrix.neg_apply, embed_apply]
  by_cases h : ∀ x ∉ X, a x = b x
  · rw [if_pos h, if_pos h]
  · rw [if_neg h, if_neg h, neg_zero]

lemma embed_smul (X : Finset (Site D L)) (c : ℂ) (A : LocalOperator q X) :
    embed X (c • A) = c • embed X A := by
  ext a b
  simp only [CStarMatrix.smul_apply, embed_apply]
  by_cases h : ∀ x ∉ X, a x = b x
  · rw [if_pos h, if_pos h]
  · rw [if_neg h, if_neg h, smul_zero]

lemma embed_star (X : Finset (Site D L)) (A : LocalOperator q X) :
    embed X (star A) = star (embed X A) := by
  ext a b
  simp only [CStarMatrix.star_apply, embed_apply]
  by_cases h1 : ∀ x ∉ X, a x = b x
  · have h2 : ∀ x ∉ X, b x = a x := fun x hx => (h1 x hx).symm
    rw [if_pos h1, if_pos h2]
  · have h2 : ¬ ∀ x ∉ X, b x = a x := fun h => h1 fun x hx => (h x hx).symm
    rw [if_neg h1, if_neg h2, star_zero]

lemma embed_mul (X : Finset (Site D L)) (A B : LocalOperator q X) :
    embed X (A * B) = embed X A * embed X B := by
  ext a b
  change (if ∀ x ∉ X, a x = b x then ∑ u : ↥X → Fin q, A (fun x => a x.val) u * B u (fun x => b x.val) else 0) =
    ∑ c : Configuration D L q, embed X A a c * embed X B c b
  by_cases hab : ∀ x ∉ X, a x = b x
  · rw [if_pos hab]
    let extend : (↥X → Fin q) → Configuration D L q :=
      fun u x => if hx : x ∈ X then u ⟨x, hx⟩ else a x
    have hext_inj : Function.Injective extend := by
      intro u₁ u₂ h
      funext ⟨x, hx⟩
      have := congr_fun h x
      simp [extend, hx] at this
      exact this
    symm
    rw [← Finset.sum_subset (s₁ := Finset.univ.image extend) (Finset.subset_univ _)]
    · rw [Finset.sum_image (fun _ _ _ _ h => hext_inj h)]
      refine Finset.sum_congr rfl fun u _ => ?_
      have h1 : ∀ x ∉ X, a x = extend u x := fun x hx => by simp [extend, hx]
      have h2 : ∀ x ∉ X, extend u x = b x := fun x hx => by simp [extend, hx, hab x hx]
      have h3 : (fun x : ↥X => extend u x.val) = u := by funext ⟨x, hx⟩; simp [extend, hx]
      rw [embed_apply, embed_apply, if_pos h1, if_pos h2, h3]
    · intro c _ hc
      have hnot : ¬ (∀ x ∉ X, a x = c x) := by
        intro h
        apply hc
        rw [Finset.mem_image]
        refine ⟨fun x => c x.val, Finset.mem_univ _, ?_⟩
        funext x
        by_cases hx : x ∈ X
        · simp [extend, hx]
        · simp [extend, hx, h x hx]
      rw [embed_apply, if_neg hnot, zero_mul]
  · rw [if_neg hab]
    symm
    refine Finset.sum_eq_zero fun c _ => ?_
    by_cases h1 : ∀ x ∉ X, a x = c x
    · have h2 : ¬ (∀ x ∉ X, c x = b x) := fun h2 => hab fun x hx => (h1 x hx).trans (h2 x hx)
      rw [embed_apply, embed_apply, if_neg h2, mul_zero]
    · rw [embed_apply, if_neg h1, zero_mul]

def embedStarAlgHom (X : Finset (Site D L)) :
    LocalOperator q X →⋆ₐ[ℂ] Operator D L q where
  toFun := embed X
  map_one' := embed_one X
  map_mul' := embed_mul X
  map_zero' := embed_zero X
  map_add' := embed_add X
  commutes' c := by
    rw [Algebra.algebraMap_eq_smul_one, Algebra.algebraMap_eq_smul_one, embed_smul, embed_one]
  map_star' := embed_star X

@[simp]
lemma embedStarAlgHom_apply (X : Finset (Site D L)) (A : LocalOperator q X) :
    embedStarAlgHom X A = embed X A := rfl

lemma embed_continuous (X : Finset (Site D L)) :
    Continuous (embed (D := D) (L := L) (q := q) X) :=
  (embedStarAlgHom X).toLinearMap.continuous_of_finiteDimensional

def embedCLM (X : Finset (Site D L)) : LocalOperator q X →L[ℂ] Operator D L q :=
  (embedStarAlgHom X).toLinearMap.toContinuousLinearMap

@[simp]
lemma embedCLM_apply (X : Finset (Site D L)) (A : LocalOperator q X) :
    embedCLM X A = embed X A := rfl

lemma embed_isSelfAdjoint {X : Finset (Site D L)} {A : LocalOperator q X}
    (hA : IsSelfAdjoint A) : IsSelfAdjoint (embed X A) := by
  rw [IsSelfAdjoint, ← embed_star, hA.star_eq]

def extendConfig (hq : 0 < q) (X : Finset (Site D L)) (u : ↥X → Fin q) :
    Configuration D L q :=
  fun x => if hx : x ∈ X then u ⟨x, hx⟩ else ⟨0, hq⟩

def restrictRaw (hq : 0 < q) (X : Finset (Site D L)) (T : Operator D L q) :
    LocalOperator q X :=
  CStarMatrix.ofMatrix fun u v => T (extendConfig hq X u) (extendConfig hq X v)

lemma restrictRaw_apply (hq : 0 < q) (X : Finset (Site D L)) (T : Operator D L q)
    (u v : ↥X → Fin q) :
    restrictRaw hq X T u v = T (extendConfig hq X u) (extendConfig hq X v) := rfl

lemma restrictRaw_embed (hq : 0 < q) (X : Finset (Site D L)) (A : LocalOperator q X) :
    restrictRaw hq X (embed X A) = A := by
  ext u v
  rw [restrictRaw_apply, embed_apply]
  have h1 : ∀ x ∉ X, extendConfig hq X u x = extendConfig hq X v x := by
    intro x hx; simp [extendConfig, hx]
  have hu : (fun x : ↥X => extendConfig hq X u x.val) = u := by
    funext ⟨x, hx⟩; simp [extendConfig, hx]
  have hv : (fun x : ↥X => extendConfig hq X v x.val) = v := by
    funext ⟨x, hx⟩; simp [extendConfig, hx]
  rw [if_pos h1, hu, hv]

lemma embed_injective (hq : 0 < q) (X : Finset (Site D L)) :
    Function.Injective (embed (D := D) (L := L) (q := q) X) :=
  Function.LeftInverse.injective (restrictRaw_embed hq X)

def restrictCLM (hq : 0 < q) (X : Finset (Site D L)) :
    Operator D L q →L[ℂ] LocalOperator q X :=
  LinearMap.toContinuousLinearMap
    { toFun := restrictRaw hq X
      map_add' := fun _ _ => by ext u v; rfl
      map_smul' := fun _ _ => by ext u v; rfl }

@[simp]
lemma restrictCLM_apply (hq : 0 < q) (X : Finset (Site D L)) (T : Operator D L q) :
    restrictCLM hq X T = restrictRaw hq X T := rfl

lemma restrictRaw_star (hq : 0 < q) (X : Finset (Site D L)) (T : Operator D L q) :
    restrictRaw hq X (star T) = star (restrictRaw hq X T) := by
  ext u v
  simp [restrictRaw_apply, CStarMatrix.star_apply]

lemma restrictRaw_isSelfAdjoint (hq : 0 < q) (X : Finset (Site D L)) {T : Operator D L q}
    (hT : IsSelfAdjoint T) : IsSelfAdjoint (restrictRaw hq X T) := by
  rw [IsSelfAdjoint, ← restrictRaw_star, hT.star_eq]

private lemma cstarModule_norm_sq {ι : Type*} [Fintype ι] (v : WithCStarModule ℂ (ι → ℂ)) :
    ‖v‖ ^ 2 = ∑ i : ι, ‖v i‖ ^ 2 := by
  have h := CStarModule.norm_sq_eq (A := ℂ) (x := v)
  rw [h, WithCStarModule.pi_inner]
  change ‖∑ i : ι, v i * star (v i)‖ = ∑ i : ι, ‖v i‖ ^ 2
  have hsum' : ∑ i : ι, v i * star (v i) = ((∑ i : ι, ‖v i‖ ^ 2 : ℝ) : ℂ) := by
    rw [Complex.ofReal_sum]
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [Complex.star_def, Complex.mul_conj']
    push_cast
    rfl
  rw [hsum', Complex.norm_real, Real.norm_eq_abs,
    abs_of_nonneg (Finset.sum_nonneg fun _ _ => sq_nonneg _)]

lemma norm_restrictRaw_le (hq : 0 < q) (X : Finset (Site D L)) (T : Operator D L q) :
    ‖restrictRaw hq X T‖ ≤ ‖T‖ := by
  rw [CStarMatrix.norm_def]
  refine (CStarMatrix.toCLM (restrictRaw hq X T)).opNorm_le_bound (norm_nonneg T) fun v => ?_
  have hext_inj : Function.Injective (extendConfig (D := D) (L := L) hq X) := by
    intro u₁ u₂ h
    funext ⟨x, hx⟩
    have := congr_fun h x
    simp [extendConfig, hx] at this
    exact this
  let w : WithCStarModule ℂ (Configuration D L q → ℂ) :=
    (WithCStarModule.equiv ℂ _).symm fun a =>
      if ∀ x ∉ X, a x = ⟨0, hq⟩ then v (fun x => a x.val) else 0
  have hw_norm : ‖w‖ = ‖v‖ := by
    have hsq : ‖w‖ ^ 2 = ‖v‖ ^ 2 := by
      rw [cstarModule_norm_sq, cstarModule_norm_sq]
      rw [← Finset.sum_subset (s₁ := Finset.univ.image (extendConfig hq X)) (Finset.subset_univ _)]
      · rw [Finset.sum_image (fun _ _ _ _ h => hext_inj h)]
        refine Finset.sum_congr rfl fun u _ => ?_
        have h1 : ∀ x ∉ X, extendConfig hq X u x = ⟨0, hq⟩ := fun x hx => by simp [extendConfig, hx]
        have h2 : (fun x : ↥X => extendConfig hq X u x.val) = u := by
          funext ⟨x, hx⟩; simp [extendConfig, hx]
        change ‖if ∀ x ∉ X, extendConfig hq X u x = ⟨0, hq⟩ then v (fun x => extendConfig hq X u x.val) else 0‖ ^ 2 = ‖v u‖ ^ 2
        rw [if_pos h1, h2]
      · intro a _ ha
        have hnot : ¬ (∀ x ∉ X, a x = ⟨0, hq⟩) := by
          intro h
          apply ha
          rw [Finset.mem_image]
          refine ⟨fun x => a x.val, Finset.mem_univ _, ?_⟩
          funext x
          by_cases hx : x ∈ X
          · simp [extendConfig, hx]
          · simp [extendConfig, hx, h x hx]
        change ‖if ∀ x ∉ X, a x = ⟨0, hq⟩ then v (fun x => a x.val) else 0‖ ^ 2 = 0
        rw [if_neg hnot, norm_zero, zero_pow (by norm_num)]
    nlinarith [norm_nonneg w, norm_nonneg v]
  have hout : ‖CStarMatrix.toCLM (restrictRaw hq X T) v‖ ^ 2 ≤ ‖CStarMatrix.toCLM T w‖ ^ 2 := by
    rw [cstarModule_norm_sq, cstarModule_norm_sq]
    have hsub : Finset.univ.image (extendConfig (D := D) (L := L) hq X) ⊆ Finset.univ :=
      Finset.subset_univ _
    calc
      ∑ u : ↥X → Fin q, ‖CStarMatrix.toCLM (restrictRaw hq X T) v u‖ ^ 2
          = ∑ u : ↥X → Fin q, ‖CStarMatrix.toCLM T w (extendConfig hq X u)‖ ^ 2 := by
            refine Finset.sum_congr rfl fun u _ => ?_
            congr 1
            simp only [CStarMatrix.toCLM_apply_eq_sum, WithCStarModule.equiv_symm_pi_apply]
            symm
            rw [← Finset.sum_subset (f := fun a => w a * T a (extendConfig hq X u))
              (s₁ := Finset.univ.image (extendConfig hq X)) (Finset.subset_univ _)]
            · have himg : ∑ a ∈ Finset.univ.image (extendConfig hq X),
                  w a * T a (extendConfig hq X u) =
                  ∑ u' : ↥X → Fin q,
                    w (extendConfig hq X u') * T (extendConfig hq X u') (extendConfig hq X u) :=
                Finset.sum_image (fun _ _ _ _ h => hext_inj h)
              rw [himg]
              congr 1
              refine Finset.sum_congr rfl fun u' _ => ?_
              have h1 : ∀ x ∉ X, extendConfig hq X u' x = ⟨0, hq⟩ := fun x hx => by simp [extendConfig, hx]
              have h2 : (fun x : ↥X => extendConfig hq X u' x.val) = u' := by
                funext ⟨x, hx⟩; simp [extendConfig, hx]
              change (if ∀ x ∉ X, extendConfig hq X u' x = ⟨0, hq⟩ then v (fun x => extendConfig hq X u' x.val) else 0) *
                T (extendConfig hq X u') (extendConfig hq X u) = v u' * restrictRaw hq X T u' u
              rw [if_pos h1, h2, restrictRaw_apply]
            · intro a _ ha
              have hnot : ¬ (∀ x ∉ X, a x = ⟨0, hq⟩) := by
                intro h; apply ha; rw [Finset.mem_image]
                refine ⟨fun x => a x.val, Finset.mem_univ _, ?_⟩
                funext x; by_cases hx : x ∈ X <;> simp [extendConfig, hx, h]
              change (if ∀ x ∉ X, a x = ⟨0, hq⟩ then v (fun x => a x.val) else 0) * T a _ = 0
              rw [if_neg hnot, zero_mul]
      _ = ∑ a ∈ Finset.univ.image (extendConfig hq X), ‖CStarMatrix.toCLM T w a‖ ^ 2 := by
            symm
            exact Finset.sum_image (f := fun a => ‖CStarMatrix.toCLM T w a‖ ^ 2)
              (fun _ _ _ _ h => hext_inj h)
      _ ≤ ∑ a : Configuration D L q, ‖CStarMatrix.toCLM T w a‖ ^ 2 :=
            Finset.sum_le_sum_of_subset_of_nonneg hsub (fun _ _ _ => sq_nonneg _)
  have hstep : ‖CStarMatrix.toCLM (restrictRaw hq X T) v‖ ≤ ‖CStarMatrix.toCLM T w‖ := by
    nlinarith [norm_nonneg (CStarMatrix.toCLM (restrictRaw hq X T) v),
      norm_nonneg (CStarMatrix.toCLM T w)]
  calc
    ‖CStarMatrix.toCLM (restrictRaw hq X T) v‖ ≤ ‖CStarMatrix.toCLM T w‖ := hstep
    _ ≤ ‖CStarMatrix.toCLM T‖ * ‖w‖ := (CStarMatrix.toCLM T).le_opNorm w
    _ = ‖T‖ * ‖v‖ := by rw [← CStarMatrix.norm_def, hw_norm]

lemma norm_embed_le (X : Finset (Site D L)) (A : LocalOperator q X) :
    ‖embed X A‖ ≤ ‖A‖ := by
  rw [CStarMatrix.norm_def]
  refine (CStarMatrix.toCLM (embed X A)).opNorm_le_bound (norm_nonneg A) fun v => ?_
  let combine : (↥X → Fin q) × ({x : Site D L // x ∉ X} → Fin q) → Configuration D L q :=
    fun p x => if hx : x ∈ X then p.1 ⟨x, hx⟩ else p.2 ⟨x, hx⟩
  let split : Configuration D L q → (↥X → Fin q) × ({x : Site D L // x ∉ X} → Fin q) :=
    fun a => (fun x => a x.val, fun x => a x.val)
  let e : (↥X → Fin q) × ({x : Site D L // x ∉ X} → Fin q) ≃ Configuration D L q :=
    { toFun := combine
      invFun := split
      left_inv := fun ⟨u, w⟩ => by
        ext ⟨x, hx⟩ <;> simp [combine, split, hx]
      right_inv := fun a => by
        funext x; by_cases hx : x ∈ X <;> simp [combine, split, hx] }
  have hsq : ‖CStarMatrix.toCLM (embed X A) v‖ ^ 2 ≤ (‖A‖ * ‖v‖) ^ 2 := by
    rw [mul_pow, cstarModule_norm_sq, cstarModule_norm_sq]
    rw [← e.sum_comp, ← e.sum_comp, Fintype.sum_prod_type_right, Fintype.sum_prod_type_right,
      Finset.mul_sum]
    refine Finset.sum_le_sum fun ext _ => ?_
    let v_slice : WithCStarModule ℂ ((↥X → Fin q) → ℂ) :=
      (WithCStarModule.equiv ℂ _).symm fun u => v (e (u, ext))
    have hslice_eq : ∀ u : ↥X → Fin q,
        CStarMatrix.toCLM (embed X A) v (e (u, ext)) = CStarMatrix.toCLM A v_slice u := by
      intro u
      simp only [CStarMatrix.toCLM_apply_eq_sum, WithCStarModule.equiv_symm_pi_apply]
      rw [← e.sum_comp, Fintype.sum_prod_type_right]
      rw [Finset.sum_eq_single ext]
      · refine Finset.sum_congr rfl fun u' _ => ?_
        have h1 : ∀ x ∉ X, e (u', ext) x = e (u, ext) x := fun x hx => by
          change combine (u', ext) x = combine (u, ext) x
          simp [combine, hx]
        have hu' : (fun x : ↥X => e (u', ext) x.val) = u' := by
          funext ⟨x, hx⟩; change combine (u', ext) x = u' ⟨x, hx⟩; simp [combine, hx]
        have hu : (fun x : ↥X => e (u, ext) x.val) = u := by
          funext ⟨x, hx⟩; change combine (u, ext) x = u ⟨x, hx⟩; simp [combine, hx]
        rw [embed_apply, if_pos h1, hu', hu]
        rfl
      · intro ext' _ hne
        refine Finset.sum_eq_zero fun u' _ => ?_
        have hnot : ¬ (∀ x ∉ X, e (u', ext') x = e (u, ext) x) := by
          intro h
          apply hne
          funext ⟨x, hx⟩
          have hx' := h x hx
          change combine (u', ext') x = combine (u, ext) x at hx'
          simpa [combine, hx] using hx'
        rw [embed_apply, if_neg hnot, mul_zero]
      · intro h; exact absurd (Finset.mem_univ ext) h
    have hbound : ‖CStarMatrix.toCLM A v_slice‖ ^ 2 ≤ ‖A‖ ^ 2 * ‖v_slice‖ ^ 2 := by
      have h1 : ‖CStarMatrix.toCLM A v_slice‖ ≤ ‖A‖ * ‖v_slice‖ := (CStarMatrix.toCLM A).le_opNorm v_slice
      nlinarith [norm_nonneg (CStarMatrix.toCLM A v_slice), norm_nonneg A, norm_nonneg v_slice]
    simp_rw [hslice_eq]
    simpa [cstarModule_norm_sq, v_slice] using hbound
  have h0 : 0 ≤ ‖A‖ * ‖v‖ := mul_nonneg (norm_nonneg A) (norm_nonneg v)
  nlinarith [norm_nonneg (CStarMatrix.toCLM (embed X A) v)]

lemma norm_embed (hq : 0 < q) (X : Finset (Site D L)) (A : LocalOperator q X) :
    ‖embed X A‖ = ‖A‖ := by
  apply le_antisymm (norm_embed_le X A)
  have h := norm_restrictRaw_le hq X (embed X A)
  rwa [restrictRaw_embed] at h

lemma commute_embed_of_disjoint {X Y : Finset (Site D L)} (hXY : Disjoint X Y)
    (A : LocalOperator q X) (B : LocalOperator q Y) :
    embed X A * embed Y B = embed Y B * embed X A := by
  ext a b
  change (∑ c : Configuration D L q, embed X A a c * embed Y B c b) =
    ∑ c : Configuration D L q, embed Y B a c * embed X A c b
  let c₁ : Configuration D L q := fun x => if x ∈ X then b x else a x
  let c₂ : Configuration D L q := fun x => if x ∈ Y then b x else a x
  have hLHS : ∑ c : Configuration D L q, embed X A a c * embed Y B c b =
      embed X A a c₁ * embed Y B c₁ b := by
    refine Finset.sum_eq_single c₁ (fun c _ hc => ?_) (fun h => absurd (Finset.mem_univ _) h)
    by_cases h1 : ∀ x ∉ X, a x = c x
    · by_cases h2 : ∀ x ∉ Y, c x = b x
      · exfalso; apply hc; funext x
        by_cases hx : x ∈ X
        · have hxY : x ∉ Y := Finset.disjoint_left.mp hXY hx
          simp [c₁, hx, h2 x hxY]
        · simp [c₁, hx, (h1 x hx).symm]
      · rw [embed_apply, embed_apply, if_neg h2, mul_zero]
    · rw [embed_apply, if_neg h1, zero_mul]
  have hRHS : ∑ c : Configuration D L q, embed Y B a c * embed X A c b =
      embed Y B a c₂ * embed X A c₂ b := by
    refine Finset.sum_eq_single c₂ (fun c _ hc => ?_) (fun h => absurd (Finset.mem_univ _) h)
    by_cases h1 : ∀ x ∉ Y, a x = c x
    · by_cases h2 : ∀ x ∉ X, c x = b x
      · exfalso; apply hc; funext x
        by_cases hy : x ∈ Y
        · have hyX : x ∉ X := Finset.disjoint_right.mp hXY hy
          simp [c₂, hy, h2 x hyX]
        · simp [c₂, hy, (h1 x hy).symm]
      · rw [embed_apply, embed_apply, if_neg h2, mul_zero]
    · rw [embed_apply, if_neg h1, zero_mul]
  rw [hLHS, hRHS]
  by_cases hout : ∀ x, x ∉ X → x ∉ Y → a x = b x
  · have hA1 : ∀ x ∉ X, a x = c₁ x := fun x hx => by simp [c₁, hx]
    have hB1 : ∀ x ∉ Y, c₁ x = b x := fun x hx => by
      by_cases hxX : x ∈ X
      · simp [c₁, hxX]
      · simp [c₁, hxX, hout x hxX hx]
    have hB2 : ∀ x ∉ Y, a x = c₂ x := fun x hx => by simp [c₂, hx]
    have hA2 : ∀ x ∉ X, c₂ x = b x := fun x hx => by
      by_cases hxY : x ∈ Y
      · simp [c₂, hxY]
      · simp [c₂, hxY, hout x hx hxY]
    have hc1X : (fun x : ↥X => c₁ x.val) = fun x : ↥X => b x.val := by
      funext ⟨x, hx⟩; simp [c₁, hx]
    have hc1Y : (fun x : ↥Y => c₁ x.val) = fun x : ↥Y => a x.val := by
      funext ⟨x, hx⟩; simp [c₁, Finset.disjoint_right.mp hXY hx]
    have hc2Y : (fun x : ↥Y => c₂ x.val) = fun x : ↥Y => b x.val := by
      funext ⟨x, hx⟩; simp [c₂, hx]
    have hc2X : (fun x : ↥X => c₂ x.val) = fun x : ↥X => a x.val := by
      funext ⟨x, hx⟩; simp [c₂, Finset.disjoint_left.mp hXY hx]
    rw [embed_apply, embed_apply, embed_apply, embed_apply,
      if_pos hA1, if_pos hB1, if_pos hB2, if_pos hA2, hc1X, hc1Y, hc2Y, hc2X, mul_comm]
  · push Not at hout
    obtain ⟨x, hxX, hxY, hne⟩ := hout
    have hB1 : ¬ (∀ u ∉ Y, c₁ u = b u) := fun h => hne (by simpa [c₁, hxX] using h x hxY)
    have hA2 : ¬ (∀ u ∉ X, c₂ u = b u) := fun h => hne (by simpa [c₂, hxY] using h x hxX)
    rw [embed_apply, embed_apply, embed_apply, embed_apply, if_neg hB1, if_neg hA2, mul_zero, mul_zero]

end EmbedRestrict

section Support

def IsSupportedOn (X : Finset (Site D L)) (T : Operator D L q) : Prop :=
  ∃ A : LocalOperator q X, T = embed X A

lemma isSupportedOn_embed (X : Finset (Site D L)) (A : LocalOperator q X) :
    IsSupportedOn X (embed X A) := ⟨A, rfl⟩

lemma isSupportedOn_iff (hq : 0 < q) {X : Finset (Site D L)} {T : Operator D L q} :
    IsSupportedOn X T ↔ embed X (restrictRaw hq X T) = T := by
  constructor
  · rintro ⟨A, rfl⟩
    rw [restrictRaw_embed]
  · intro h
    exact ⟨restrictRaw hq X T, h.symm⟩

lemma isSupportedOn_zero (X : Finset (Site D L)) :
    IsSupportedOn X (0 : Operator D L q) := ⟨0, (embed_zero X).symm⟩

lemma isSupportedOn_one (X : Finset (Site D L)) :
    IsSupportedOn X (1 : Operator D L q) := ⟨1, (embed_one X).symm⟩

lemma isSupportedOn_add {X : Finset (Site D L)} {T₁ T₂ : Operator D L q}
    (h₁ : IsSupportedOn X T₁) (h₂ : IsSupportedOn X T₂) :
    IsSupportedOn X (T₁ + T₂) := by
  rcases h₁ with ⟨A₁, rfl⟩; rcases h₂ with ⟨A₂, rfl⟩
  exact ⟨A₁ + A₂, (embed_add X A₁ A₂).symm⟩

lemma isSupportedOn_sub {X : Finset (Site D L)} {T₁ T₂ : Operator D L q}
    (h₁ : IsSupportedOn X T₁) (h₂ : IsSupportedOn X T₂) :
    IsSupportedOn X (T₁ - T₂) := by
  rcases h₁ with ⟨A₁, rfl⟩; rcases h₂ with ⟨A₂, rfl⟩
  exact ⟨A₁ - A₂, (embed_sub X A₁ A₂).symm⟩

lemma isSupportedOn_neg {X : Finset (Site D L)} {T : Operator D L q}
    (h : IsSupportedOn X T) : IsSupportedOn X (-T) := by
  rcases h with ⟨A, rfl⟩
  exact ⟨-A, (embed_neg X A).symm⟩

lemma isSupportedOn_smul {X : Finset (Site D L)} {T : Operator D L q} (c : ℂ)
    (h : IsSupportedOn X T) : IsSupportedOn X (c • T) := by
  rcases h with ⟨A, rfl⟩
  exact ⟨c • A, (embed_smul X c A).symm⟩

lemma isSupportedOn_mul {X : Finset (Site D L)} {T₁ T₂ : Operator D L q}
    (h₁ : IsSupportedOn X T₁) (h₂ : IsSupportedOn X T₂) :
    IsSupportedOn X (T₁ * T₂) := by
  rcases h₁ with ⟨A₁, rfl⟩; rcases h₂ with ⟨A₂, rfl⟩
  exact ⟨A₁ * A₂, (embed_mul X A₁ A₂).symm⟩

lemma isSupportedOn_star {X : Finset (Site D L)} {T : Operator D L q}
    (h : IsSupportedOn X T) : IsSupportedOn X (star T) := by
  rcases h with ⟨A, rfl⟩
  exact ⟨star A, (embed_star X A).symm⟩

lemma isSupportedOn_sum {ι : Type*} (s : Finset ι) {X : Finset (Site D L)}
    {f : ι → Operator D L q} (h : ∀ i ∈ s, IsSupportedOn X (f i)) :
    IsSupportedOn X (∑ i ∈ s, f i) := by
  classical
  induction s using Finset.induction_on with
  | empty => simpa using isSupportedOn_zero X
  | insert a s ha ih =>
    rw [Finset.sum_insert ha]
    exact isSupportedOn_add (h a (Finset.mem_insert_self a s))
      (ih fun i hi => h i (Finset.mem_insert_of_mem hi))

lemma isSupportedOn_mono {X Y : Finset (Site D L)} (hXY : X ⊆ Y) {T : Operator D L q}
    (hT : IsSupportedOn X T) : IsSupportedOn Y T := by
  rcases hT with ⟨A, rfl⟩
  refine ⟨CStarMatrix.ofMatrix fun u v =>
    if ∀ y : ↥Y, y.val ∉ X → u y = v y
    then A (fun x => u ⟨x.val, hXY x.prop⟩) (fun x => v ⟨x.val, hXY x.prop⟩)
    else 0, ?_⟩
  ext a b
  rw [embed_apply, embed_apply]
  by_cases hX : ∀ x ∉ X, a x = b x
  · have hY : ∀ y ∉ Y, a y = b y := fun y hy => hX y (fun hx => hy (hXY hx))
    have hYX : ∀ y : ↥Y, y.val ∉ X → a y.val = b y.val := fun y hy => hX y.val hy
    rw [if_pos hX, if_pos hY]
    change A (fun x => a x.val) (fun x => b x.val) =
      if ∀ y : ↥Y, y.val ∉ X → a y.val = b y.val
      then A (fun x => a x.val) (fun x => b x.val) else 0
    rw [if_pos hYX]
  · rw [if_neg hX]
    by_cases hY : ∀ y ∉ Y, a y = b y
    · have hnot : ¬ ∀ y : ↥Y, y.val ∉ X → a y.val = b y.val := by
        intro hYX
        apply hX
        intro x hx
        by_cases hxY : x ∈ Y
        · exact hYX ⟨x, hxY⟩ hx
        · exact hY x hxY
      rw [if_pos hY]
      change (0 : ℂ) = if ∀ y : ↥Y, y.val ∉ X → a y.val = b y.val
        then A (fun x => a x.val) (fun x => b x.val) else 0
      rw [if_neg hnot]
    · rw [if_neg hY]

lemma isSupportedOn_exp {X : Finset (Site D L)} {T : Operator D L q}
    (hT : IsSupportedOn X T) : IsSupportedOn X (NormedSpace.exp T) := by
  rcases hT with ⟨A, rfl⟩
  refine ⟨NormedSpace.exp A, ?_⟩
  have hmap := NormedSpace.map_exp (f := (embedStarAlgHom X).toAlgHom.restrictScalars ℚ)
    (embed_continuous X) A
  simpa using hmap.symm

lemma isSupportedOn_integral {α : Type*} [MeasurableSpace α] {μ : MeasureTheory.Measure α}
    (hq : 0 < q) {X : Finset (Site D L)} {f : α → Operator D L q}
    (hf : MeasureTheory.Integrable f μ) (hsupp : ∀ a, IsSupportedOn X (f a)) :
    IsSupportedOn X (∫ a, f a ∂μ) := by
  rw [isSupportedOn_iff hq]
  let P : Operator D L q →L[ℝ] Operator D L q :=
    ((embedCLM X).comp (restrictCLM hq X)).restrictScalars ℝ
  have hcomm := P.integral_comp_comm hf
  have hfix : ∀ a, P (f a) = f a := fun a => (isSupportedOn_iff hq).mp (hsupp a)
  exact hcomm.symm.trans (MeasureTheory.integral_congr_ae (Filter.Eventually.of_forall hfix))

lemma isSupportedOn_intervalIntegral (hq : 0 < q) {X : Finset (Site D L)}
    {f : ℝ → Operator D L q} {a b : ℝ}
    (hf : IntervalIntegrable f MeasureTheory.volume a b) (hsupp : ∀ t, IsSupportedOn X (f t)) :
    IsSupportedOn X (∫ t in a..b, f t) := by
  rw [isSupportedOn_iff hq]
  let P : Operator D L q →L[ℝ] Operator D L q :=
    ((embedCLM X).comp (restrictCLM hq X)).restrictScalars ℝ
  have hcomm := P.intervalIntegral_comp_comm hf
  have hfix : ∀ t, P (f t) = f t := fun t => (isSupportedOn_iff hq).mp (hsupp t)
  exact hcomm.symm.trans (intervalIntegral.integral_congr fun t _ => hfix t)

lemma commute_of_isSupportedOn_disjoint {X Y : Finset (Site D L)} (hXY : Disjoint X Y)
    {A B : Operator D L q} (hA : IsSupportedOn X A) (hB : IsSupportedOn Y B) :
    A * B = B * A := by
  rcases hA with ⟨A', rfl⟩; rcases hB with ⟨B', rfl⟩
  exact commute_embed_of_disjoint hXY A' B'

end Support

section Evolution

def comm (A B : Operator D L q) : Operator D L q := A * B - B * A

lemma norm_comm_le (A B : Operator D L q) : ‖comm A B‖ ≤ 2 * ‖A‖ * ‖B‖ := by
  calc
    ‖A * B - B * A‖ ≤ ‖A * B‖ + ‖B * A‖ := norm_sub_le _ _
    _ ≤ ‖A‖ * ‖B‖ + ‖B‖ * ‖A‖ := add_le_add (norm_mul_le _ _) (norm_mul_le _ _)
    _ = 2 * ‖A‖ * ‖B‖ := by ring

lemma comm_comm_le (A B C : Operator D L q) :
    ‖comm A (comm B C)‖ ≤ 2 * ‖C‖ * ‖comm A B‖ + 2 * ‖B‖ * ‖comm A C‖ := by
  have hid : comm A (comm B C) = comm A B * C - C * comm A B + (B * comm A C - comm A C * B) := by
    simp only [comm]; noncomm_ring
  rw [hid]
  calc
    ‖comm A B * C - C * comm A B + (B * comm A C - comm A C * B)‖
        ≤ ‖comm A B * C - C * comm A B‖ + ‖B * comm A C - comm A C * B‖ := norm_add_le _ _
    _ ≤ (‖comm A B‖ * ‖C‖ + ‖C‖ * ‖comm A B‖) + (‖B‖ * ‖comm A C‖ + ‖comm A C‖ * ‖B‖) := by
          gcongr
          · exact le_trans (norm_sub_le _ _) (add_le_add (norm_mul_le _ _) (norm_mul_le _ _))
          · exact le_trans (norm_sub_le _ _) (add_le_add (norm_mul_le _ _) (norm_mul_le _ _))
    _ = 2 * ‖C‖ * ‖comm A B‖ + 2 * ‖B‖ * ‖comm A C‖ := by ring

lemma isSelfAdjoint_I_smul_comm {A B : Operator D L q}
    (hA : IsSelfAdjoint A) (hB : IsSelfAdjoint B) :
    IsSelfAdjoint (Complex.I • comm A B) := by
  rw [IsSelfAdjoint, star_smul, Complex.star_def, Complex.conj_I, neg_smul]
  simp only [comm, star_sub, star_mul, hA.star_eq, hB.star_eq, smul_sub, neg_sub]

def evolve (H : Operator D L q) (t : ℝ) (A : Operator D L q) : Operator D L q :=
  NormedSpace.exp ((Complex.I * (t : ℂ)) • H) * A * NormedSpace.exp ((-(Complex.I * (t : ℂ))) • H)

lemma star_exp_I_smul {H : Operator D L q} (hH : IsSelfAdjoint H) (t : ℝ) :
    star (NormedSpace.exp ((Complex.I * (t : ℂ)) • H)) =
      NormedSpace.exp ((-(Complex.I * (t : ℂ))) • H) := by
  rw [NormedSpace.star_exp, star_smul, hH.star_eq]
  congr 1
  simp [Complex.star_def]

private lemma commute_smul_self (c₁ c₂ : ℂ) (H : Operator D L q) :
    Commute (c₁ • H) (c₂ • H) := by
  rw [Commute, SemiconjBy, smul_mul_smul_comm, smul_mul_smul_comm, mul_comm c₁ c₂]

lemma exp_I_smul_mul_neg (H : Operator D L q) (t : ℝ) :
    NormedSpace.exp ((Complex.I * (t : ℂ)) • H) * NormedSpace.exp ((-(Complex.I * (t : ℂ))) • H) = 1 := by
  rw [← NormedSpace.exp_add_of_commute (commute_smul_self _ _ H), ← add_smul,
    add_neg_cancel, zero_smul, NormedSpace.exp_zero]

lemma exp_neg_I_smul_mul (H : Operator D L q) (t : ℝ) :
    NormedSpace.exp ((-(Complex.I * (t : ℂ))) • H) * NormedSpace.exp ((Complex.I * (t : ℂ)) • H) = 1 := by
  rw [← NormedSpace.exp_add_of_commute (commute_smul_self _ _ H), ← add_smul,
    neg_add_cancel, zero_smul, NormedSpace.exp_zero]

lemma exp_I_smul_mem_unitary {H : Operator D L q} (hH : IsSelfAdjoint H) (t : ℝ) :
    NormedSpace.exp ((Complex.I * (t : ℂ)) • H) ∈ unitary (Operator D L q) := by
  rw [Unitary.mem_iff, star_exp_I_smul hH t]
  exact ⟨exp_neg_I_smul_mul H t, exp_I_smul_mul_neg H t⟩

lemma norm_exp_I_smul_le {H : Operator D L q} (hH : IsSelfAdjoint H) (t : ℝ) :
    ‖NormedSpace.exp ((Complex.I * (t : ℂ)) • H)‖ ≤ 1 := by
  have h := CStarRing.norm_star_mul_self (x := NormedSpace.exp ((Complex.I * (t : ℂ)) • H))
  rw [star_exp_I_smul hH t, exp_neg_I_smul_mul H t] at h
  have h1 : ‖(1 : Operator D L q)‖ ≤ 1 := by
    by_cases hnt : Nontrivial (Operator D L q)
    · haveI := hnt; simp
    · rw [not_nontrivial_iff_subsingleton] at hnt
      haveI := hnt
      rw [Subsingleton.elim (1 : Operator D L q) 0, norm_zero]
      norm_num
  nlinarith [norm_nonneg (NormedSpace.exp ((Complex.I * (t : ℂ)) • H))]

lemma norm_exp_neg_I_smul_le {H : Operator D L q} (hH : IsSelfAdjoint H) (t : ℝ) :
    ‖NormedSpace.exp ((-(Complex.I * (t : ℂ))) • H)‖ ≤ 1 := by
  have h := CStarRing.norm_star_mul_self (x := NormedSpace.exp ((-(Complex.I * (t : ℂ))) • H))
  have hstar : star (NormedSpace.exp ((-(Complex.I * (t : ℂ))) • H)) =
      NormedSpace.exp ((Complex.I * (t : ℂ)) • H) := by
    rw [← star_exp_I_smul hH t, star_star]
  rw [hstar, exp_I_smul_mul_neg H t] at h
  have h1 : ‖(1 : Operator D L q)‖ ≤ 1 := by
    by_cases hnt : Nontrivial (Operator D L q)
    · have := hnt; simp
    · rw [not_nontrivial_iff_subsingleton] at hnt
      have := hnt
      rw [Subsingleton.elim (1 : Operator D L q) 0, norm_zero]
      norm_num
  nlinarith [norm_nonneg (NormedSpace.exp ((-(Complex.I * (t : ℂ))) • H))]

lemma norm_evolve {H : Operator D L q} (hH : IsSelfAdjoint H) (t : ℝ) (A : Operator D L q) :
    ‖evolve H t A‖ = ‖A‖ := by
  apply le_antisymm
  · calc
      ‖evolve H t A‖ ≤ ‖NormedSpace.exp ((Complex.I * (t : ℂ)) • H) * A‖ *
          ‖NormedSpace.exp ((-(Complex.I * (t : ℂ))) • H)‖ := norm_mul_le _ _
      _ ≤ (‖NormedSpace.exp ((Complex.I * (t : ℂ)) • H)‖ * ‖A‖) *
          ‖NormedSpace.exp ((-(Complex.I * (t : ℂ))) • H)‖ := by gcongr; exact norm_mul_le _ _
      _ ≤ (1 * ‖A‖) * 1 := by gcongr; exact norm_exp_I_smul_le hH t; exact norm_exp_neg_I_smul_le hH t
      _ = ‖A‖ := by ring
  · have hinv : A = NormedSpace.exp ((-(Complex.I * (t : ℂ))) • H) * evolve H t A *
        NormedSpace.exp ((Complex.I * (t : ℂ)) • H) := by
      unfold evolve
      calc
        A = 1 * A * 1 := by simp
        _ = (NormedSpace.exp ((-(Complex.I * (t : ℂ))) • H) *
              NormedSpace.exp ((Complex.I * (t : ℂ)) • H)) * A *
            (NormedSpace.exp ((-(Complex.I * (t : ℂ))) • H) *
              NormedSpace.exp ((Complex.I * (t : ℂ)) • H)) := by
              rw [exp_neg_I_smul_mul]
        _ = NormedSpace.exp ((-(Complex.I * (t : ℂ))) • H) *
              (NormedSpace.exp ((Complex.I * (t : ℂ)) • H) * A *
                NormedSpace.exp ((-(Complex.I * (t : ℂ))) • H)) *
              NormedSpace.exp ((Complex.I * (t : ℂ)) • H) := by noncomm_ring
    conv_lhs => rw [hinv]
    calc
      ‖NormedSpace.exp ((-(Complex.I * (t : ℂ))) • H) * evolve H t A *
          NormedSpace.exp ((Complex.I * (t : ℂ)) • H)‖
          ≤ ‖NormedSpace.exp ((-(Complex.I * (t : ℂ))) • H)‖ * ‖evolve H t A‖ *
            ‖NormedSpace.exp ((Complex.I * (t : ℂ)) • H)‖ :=
            le_trans (norm_mul_le _ _) (by gcongr; exact norm_mul_le _ _)
      _ ≤ 1 * ‖evolve H t A‖ * 1 := by
            gcongr; exact norm_exp_neg_I_smul_le hH t; exact norm_exp_I_smul_le hH t
      _ = ‖evolve H t A‖ := by ring

lemma evolve_zero (H A : Operator D L q) : evolve H 0 A = A := by
  simp [evolve, NormedSpace.exp_zero]

lemma evolve_add (H : Operator D L q) (t₁ t₂ : ℝ) (A : Operator D L q) :
    evolve H (t₁ + t₂) A = evolve H t₁ (evolve H t₂ A) := by
  simp only [evolve]
  have h1 : (Complex.I * ((t₁ + t₂ : ℝ) : ℂ)) • H =
      (Complex.I * (t₁ : ℂ)) • H + (Complex.I * (t₂ : ℂ)) • H := by
    rw [← add_smul]; congr 1; push_cast; ring
  have h2 : (-(Complex.I * ((t₁ + t₂ : ℝ) : ℂ))) • H =
      (-(Complex.I * (t₂ : ℂ))) • H + (-(Complex.I * (t₁ : ℂ))) • H := by
    rw [← add_smul]; congr 1; push_cast; ring
  rw [h1, h2, NormedSpace.exp_add_of_commute (commute_smul_self _ _ H),
    NormedSpace.exp_add_of_commute (commute_smul_self _ _ H)]
  noncomm_ring

lemma isSelfAdjoint_evolve {H A : Operator D L q} (hH : IsSelfAdjoint H) (hA : IsSelfAdjoint A)
    (t : ℝ) : IsSelfAdjoint (evolve H t A) := by
  rw [IsSelfAdjoint]
  unfold evolve
  rw [star_mul, star_mul, hA.star_eq]
  have h1 : star (NormedSpace.exp ((-(Complex.I * (t : ℂ))) • H)) =
      NormedSpace.exp ((Complex.I * (t : ℂ)) • H) := by
    rw [← star_exp_I_smul hH t, star_star]
  rw [h1, star_exp_I_smul hH t, mul_assoc]

lemma isSupportedOn_evolve {B : Finset (Site D L)} {H A : Operator D L q}
    (hH : IsSupportedOn B H) (hA : IsSupportedOn B A) (t : ℝ) :
    IsSupportedOn B (evolve H t A) := by
  unfold evolve
  exact isSupportedOn_mul
    (isSupportedOn_mul (isSupportedOn_exp (isSupportedOn_smul _ hH)) hA)
    (isSupportedOn_exp (isSupportedOn_smul _ hH))

lemma real_smul_eq_complex_smul (r : ℝ) (M : Operator D L q) :
    r • M = (r : ℂ) • M := by
  ext a b
  simp [CStarMatrix.smul_apply, Complex.real_smul]

lemma hasDerivAt_exp_smul_real (C : Operator D L q) (t : ℝ) :
    HasDerivAt (fun s : ℝ => NormedSpace.exp ((s : ℂ) • C))
      (NormedSpace.exp ((t : ℂ) • C) * C) t := by
  have h1 := hasDerivAt_exp_smul_const (𝕂 := ℝ) C t
  simpa only [← real_smul_eq_complex_smul] using h1

lemma hasDerivAt_exp_I_smul (H : Operator D L q) (t : ℝ) :
    HasDerivAt (fun s : ℝ => NormedSpace.exp ((Complex.I * (s : ℂ)) • H))
      ((Complex.I • H) * NormedSpace.exp ((Complex.I * (t : ℂ)) • H)) t := by
  have h := hasDerivAt_exp_smul_real (Complex.I • H) t
  have hcomm : NormedSpace.exp ((t : ℂ) • (Complex.I • H)) * (Complex.I • H) =
      (Complex.I • H) * NormedSpace.exp ((t : ℂ) • (Complex.I • H)) := by
    have hc : Commute ((t : ℂ) • (Complex.I • H)) (Complex.I • H) :=
      (Commute.refl (Complex.I • H)).smul_left (t : ℂ)
    exact (Commute.exp_left hc).eq
  rw [hcomm] at h
  have hfun : (fun s : ℝ => NormedSpace.exp ((Complex.I * (s : ℂ)) • H)) =
      (fun s : ℝ => NormedSpace.exp ((s : ℂ) • (Complex.I • H))) := by
    ext s; congr 1; rw [smul_smul, mul_comm]
  rw [hfun]
  have hval : (Complex.I • H) * NormedSpace.exp ((Complex.I * (t : ℂ)) • H) =
      (Complex.I • H) * NormedSpace.exp ((t : ℂ) • (Complex.I • H)) := by
    congr 2; rw [smul_smul, mul_comm]
  rw [hval]
  exact h

lemma hasDerivAt_exp_neg_I_smul (H : Operator D L q) (t : ℝ) :
    HasDerivAt (fun s : ℝ => NormedSpace.exp ((-(Complex.I * (s : ℂ))) • H))
      (NormedSpace.exp ((-(Complex.I * (t : ℂ))) • H) * (-(Complex.I • H))) t := by
  have h := hasDerivAt_exp_smul_real (-(Complex.I • H)) t
  have hfun : (fun s : ℝ => NormedSpace.exp ((-(Complex.I * (s : ℂ))) • H)) =
      (fun s : ℝ => NormedSpace.exp ((s : ℂ) • (-(Complex.I • H)))) := by
    ext s; congr 1; rw [smul_neg, smul_smul, ← neg_smul, mul_comm]
  rw [hfun]
  have hval : NormedSpace.exp ((-(Complex.I * (t : ℂ))) • H) * (-(Complex.I • H)) =
      NormedSpace.exp ((t : ℂ) • (-(Complex.I • H))) * (-(Complex.I • H)) := by
    congr 2; rw [smul_neg, smul_smul, ← neg_smul, mul_comm]
  rw [hval]
  exact h

lemma hasDerivAt_evolve (H A : Operator D L q) (t : ℝ) :
    HasDerivAt (fun s : ℝ => evolve H s A) (Complex.I • comm H (evolve H t A)) t := by
  unfold evolve
  have h1 := (hasDerivAt_exp_I_smul H t).mul_const A
  have h2 := h1.mul (hasDerivAt_exp_neg_I_smul H t)
  have heq :
      (Complex.I • H) * NormedSpace.exp ((Complex.I * (t : ℂ)) • H) * A *
          NormedSpace.exp ((-(Complex.I * (t : ℂ))) • H) +
        NormedSpace.exp ((Complex.I * (t : ℂ)) • H) * A *
          (NormedSpace.exp ((-(Complex.I * (t : ℂ))) • H) * (-(Complex.I • H))) =
      Complex.I • comm H (NormedSpace.exp ((Complex.I * (t : ℂ)) • H) * A *
        NormedSpace.exp ((-(Complex.I * (t : ℂ))) • H)) := by
    simp only [comm, smul_sub, smul_add, smul_neg, smul_mul_assoc, mul_neg, neg_mul, mul_smul_comm,
      sub_eq_add_neg, mul_assoc]
  rwa [heq] at h2

lemma continuous_evolve :
    Continuous (fun p : Operator D L q × ℝ × Operator D L q => evolve p.1 p.2.1 p.2.2) := by
  unfold evolve
  have h1 : Continuous (fun p : Operator D L q × ℝ × Operator D L q =>
      NormedSpace.exp ((Complex.I * (p.2.1 : ℂ)) • p.1)) :=
    NormedSpace.exp_continuous.comp
      ((continuous_const.mul (Complex.continuous_ofReal.comp
        (continuous_fst.comp continuous_snd))).smul continuous_fst)
  have h2 : Continuous (fun p : Operator D L q × ℝ × Operator D L q =>
      NormedSpace.exp ((-(Complex.I * (p.2.1 : ℂ))) • p.1)) :=
    NormedSpace.exp_continuous.comp
      (((continuous_const.mul (Complex.continuous_ofReal.comp
        (continuous_fst.comp continuous_snd))).neg).smul continuous_fst)
  exact (h1.mul (continuous_snd.comp continuous_snd)).mul h2

lemma continuous_mul_op_left (A : Operator D L q) :
    Continuous (fun X : Operator D L q => A * X) :=
  (ContinuousLinearMap.mul ℂ (Operator D L q) A).continuous

lemma continuous_mul_op_right (A : Operator D L q) :
    Continuous (fun X : Operator D L q => X * A) :=
  ((ContinuousLinearMap.mul ℂ (Operator D L q)).flip A).continuous

lemma continuous_comm_left (A : Operator D L q) :
    Continuous (fun X : Operator D L q => comm A X) :=
  (continuous_mul_op_left A).sub (continuous_mul_op_right A)

lemma hasDerivAt_evolve_neg (H A : Operator D L q) (t : ℝ) :
    HasDerivAt (fun s : ℝ => evolve H (-s) A) (-(Complex.I • comm H (evolve H (-t) A))) t := by
  have hfun : (fun s : ℝ => evolve H (-s) A) = (fun s : ℝ => evolve (-H) s A) := by
    ext s; unfold evolve
    have h1 : (Complex.I * ((-s : ℝ) : ℂ)) • H = (Complex.I * (s : ℂ)) • (-H) := by
      push_cast; rw [mul_neg, neg_smul, smul_neg]
    have h2 : (-(Complex.I * ((-s : ℝ) : ℂ))) • H = (-(Complex.I * (s : ℂ))) • (-H) := by
      push_cast; rw [mul_neg, neg_neg, neg_smul, smul_neg, neg_neg]
    rw [h1, h2]
  rw [hfun]
  have h := hasDerivAt_evolve (-H) A t
  refine h.congr_deriv ?_
  have hev : evolve (-H) t A = evolve H (-t) A := (congr_fun hfun t).symm
  rw [hev]
  simp [comm, neg_mul, mul_neg, sub_eq_add_neg, add_comm]

lemma hasDerivAt_exp_I_sub (H : Operator D L q) (t u : ℝ) :
    HasDerivAt (fun s : ℝ => NormedSpace.exp ((Complex.I * ((t - s : ℝ) : ℂ)) • H))
      (-((Complex.I • H) * NormedSpace.exp ((Complex.I * ((t - u : ℝ) : ℂ)) • H))) u := by
  have hsplit : ∀ s : ℝ, NormedSpace.exp ((Complex.I * ((t - s : ℝ) : ℂ)) • H) =
      NormedSpace.exp ((Complex.I * (t : ℂ)) • H) * NormedSpace.exp ((-(Complex.I * (s : ℂ))) • H) := by
    intro s
    have harg : (Complex.I * ((t - s : ℝ) : ℂ)) • H =
        (Complex.I * (t : ℂ)) • H + (-(Complex.I * (s : ℂ))) • H := by
      rw [← add_smul]; congr 1; push_cast; ring
    rw [harg, NormedSpace.exp_add_of_commute (commute_smul_self _ _ H)]
  have hfun : (fun s : ℝ => NormedSpace.exp ((Complex.I * ((t - s : ℝ) : ℂ)) • H)) =
      (fun s : ℝ => NormedSpace.exp ((Complex.I * (t : ℂ)) • H) *
        NormedSpace.exp ((-(Complex.I * (s : ℂ))) • H)) := funext hsplit
  rw [hfun]
  have h := (hasDerivAt_exp_neg_I_smul H u).const_mul (NormedSpace.exp ((Complex.I * (t : ℂ)) • H))
  refine h.congr_deriv ?_
  rw [← mul_assoc, ← hsplit u]
  have hcomm : NormedSpace.exp ((Complex.I * ((t - u : ℝ) : ℂ)) • H) * (Complex.I • H) =
      (Complex.I • H) * NormedSpace.exp ((Complex.I * ((t - u : ℝ) : ℂ)) • H) :=
    (Commute.exp_left ((Commute.refl H).smul_left _ |>.smul_right Complex.I)).eq
  rw [mul_neg, hcomm]

lemma hasDerivAt_exp_neg_I_sub (H : Operator D L q) (t u : ℝ) :
    HasDerivAt (fun s : ℝ => NormedSpace.exp ((-(Complex.I * ((t - s : ℝ) : ℂ))) • H))
      (NormedSpace.exp ((-(Complex.I * ((t - u : ℝ) : ℂ))) • H) * (Complex.I • H)) u := by
  have hsplit : ∀ s : ℝ, NormedSpace.exp ((-(Complex.I * ((t - s : ℝ) : ℂ))) • H) =
      NormedSpace.exp ((-(Complex.I * (t : ℂ))) • H) * NormedSpace.exp ((Complex.I * (s : ℂ)) • H) := by
    intro s
    have harg : (-(Complex.I * ((t - s : ℝ) : ℂ))) • H =
        (-(Complex.I * (t : ℂ))) • H + (Complex.I * (s : ℂ)) • H := by
      rw [← add_smul]; congr 1; push_cast; ring
    rw [harg, NormedSpace.exp_add_of_commute (commute_smul_self _ _ H)]
  have hfun : (fun s : ℝ => NormedSpace.exp ((-(Complex.I * ((t - s : ℝ) : ℂ))) • H)) =
      (fun s : ℝ => NormedSpace.exp ((-(Complex.I * (t : ℂ))) • H) *
        NormedSpace.exp ((Complex.I * (s : ℂ)) • H)) := funext hsplit
  rw [hfun]
  have h := (hasDerivAt_exp_I_smul H u).const_mul (NormedSpace.exp ((-(Complex.I * (t : ℂ))) • H))
  refine h.congr_deriv ?_
  have hcomm : (Complex.I • H) * NormedSpace.exp ((Complex.I * (u : ℂ)) • H) =
      NormedSpace.exp ((Complex.I * (u : ℂ)) • H) * (Complex.I • H) :=
    (Commute.exp_right ((Commute.refl H).smul_left Complex.I |>.smul_right _)).eq
  rw [hcomm, ← mul_assoc, ← hsplit u]

end Evolution

end

end PC002703.CStar
end Module_CStar

/-! ### Inlined from LiebRobinson.lean -/
section Module_LiebRobinson
namespace PC002703.LiebRobinson

open scoped BigOperators ComplexOrder
open PC002703 PC002703.Lattice PC002703.CStar

noncomputable section

section Gronwall

private lemma gronwall_zero {T μ : ℝ} (hT : 0 ≤ T) (hμ : 0 ≤ μ) {u : ℝ → ℝ}
    (hcont : Continuous u) (hnonneg : ∀ t ∈ Set.Icc 0 T, 0 ≤ u t)
    (hle : ∀ t ∈ Set.Icc 0 T, u t ≤ μ * ∫ s in (0 : ℝ)..t, u s) :
    ∀ t ∈ Set.Icc 0 T, u t = 0 := by
  let I : ℝ → ℝ := fun t => ∫ s in (0 : ℝ)..t, u s
  let F : ℝ → ℝ := fun t => Real.exp (-μ * t) * I t
  have hI_deriv : ∀ t : ℝ, HasDerivAt I (u t) t := fun t =>
    intervalIntegral.integral_hasDerivAt_right (hcont.intervalIntegrable 0 t)
      (hcont.stronglyMeasurableAtFilter _ _) hcont.continuousAt
  have hF_deriv : ∀ t : ℝ, HasDerivAt F (Real.exp (-μ * t) * (u t - μ * I t)) t := by
    intro t
    have h1 : HasDerivAt (fun x : ℝ => Real.exp (-μ * x)) ((-μ) * Real.exp (-μ * t)) t := by
      have hlin : HasDerivAt (fun x : ℝ => -μ * x) (-μ) t := by
        simpa using (hasDerivAt_id t).const_mul (-μ)
      simpa [mul_comm] using hlin.exp
    have h2 := h1.mul (hI_deriv t)
    convert h2 using 1
    ring
  have hF_anti : AntitoneOn F (Set.Icc 0 T) := by
    refine antitoneOn_of_hasDerivWithinAt_nonpos (convex_Icc 0 T)
      (fun t _ => (hF_deriv t).continuousAt.continuousWithinAt)
      (fun t ht => (hF_deriv t).hasDerivWithinAt) ?_
    intro t ht
    have htIcc : t ∈ Set.Icc 0 T := interior_subset ht
    exact mul_nonpos_of_nonneg_of_nonpos (Real.exp_pos _).le (sub_nonpos.mpr (hle t htIcc))
  intro t ht
  have hF_le : F t ≤ F 0 := hF_anti (Set.left_mem_Icc.mpr hT) ht ht.1
  have hF0 : F 0 = 0 := by simp [F, I]
  rw [hF0] at hF_le
  have hI_nonpos : I t ≤ 0 := by
    have hpos : 0 < Real.exp (-μ * t) := Real.exp_pos _
    nlinarith
  have hu_le : u t ≤ 0 := le_trans (hle t ht) (mul_nonpos_of_nonneg_of_nonpos hμ hI_nonpos)
  exact le_antisymm hu_le (hnonneg t ht)

private lemma gronwall_compare {T μ : ℝ} (hT : 0 ≤ T) (hμ : 0 ≤ μ) {y h b : ℝ → ℝ}
    (hy : Continuous y) (hh : Continuous h) (hb : Continuous b)
    (hy_le : ∀ t ∈ Set.Icc 0 T, y t ≤ ∫ s in (0 : ℝ)..t, (μ * y s + b s))
    (hh_eq : ∀ t ∈ Set.Icc 0 T, h t = ∫ s in (0 : ℝ)..t, (μ * h s + b s)) :
    ∀ t ∈ Set.Icc 0 T, y t ≤ h t := by
  let u : ℝ → ℝ := fun t => max (y t - h t) 0
  have hu_cont : Continuous u := (hy.sub hh).max continuous_const
  have hu_zero : ∀ t ∈ Set.Icc 0 T, u t = 0 := by
    refine gronwall_zero hT hμ hu_cont (fun t _ => le_max_right _ _) ?_
    intro t ht
    have h1 : y t - h t ≤ μ * ∫ s in (0 : ℝ)..t, u s := by
      have hsub : y t - h t ≤
          (∫ s in (0 : ℝ)..t, (μ * y s + b s)) - (∫ s in (0 : ℝ)..t, (μ * h s + b s)) := by
        linarith [hy_le t ht, hh_eq t ht]
      have hdiff : (∫ s in (0 : ℝ)..t, (μ * y s + b s)) - (∫ s in (0 : ℝ)..t, (μ * h s + b s)) =
          ∫ s in (0 : ℝ)..t, μ * (y s - h s) := by
        have hint1 : IntervalIntegrable (fun s => μ * y s + b s) MeasureTheory.volume 0 t :=
          ((continuous_const.mul hy).add hb).intervalIntegrable 0 t
        have hint2 : IntervalIntegrable (fun s => μ * h s + b s) MeasureTheory.volume 0 t :=
          ((continuous_const.mul hh).add hb).intervalIntegrable 0 t
        rw [← intervalIntegral.integral_sub hint1 hint2]
        refine intervalIntegral.integral_congr fun s _ => by ring
      rw [hdiff, intervalIntegral.integral_const_mul] at hsub
      refine le_trans hsub ?_
      refine mul_le_mul_of_nonneg_left ?_ hμ
      exact intervalIntegral.integral_mono_on ht.1 (hy.sub hh |>.intervalIntegrable 0 t)
        (hu_cont.intervalIntegrable 0 t) (fun s _ => le_max_left _ _)
    have h2 : 0 ≤ μ * ∫ s in (0 : ℝ)..t, u s :=
      mul_nonneg hμ (intervalIntegral.integral_nonneg ht.1 fun s _ => le_max_right _ _)
    exact max_le h1 h2
  intro t ht
  have := hu_zero t ht
  simp only [u, max_eq_right_iff, sub_nonpos] at this
  exact this

end Gronwall

section Duhamel

variable {D L q : ℕ}

lemma evolve_sub_evolve (H₁ H₂ A : Operator D L q) (t : ℝ) :
    evolve H₁ t A - evolve H₂ t A =
      ∫ u in (0 : ℝ)..t, evolve H₁ (t - u) (Complex.I • CStar.comm (H₁ - H₂) (evolve H₂ u A)) := by
  let f : ℝ → Operator D L q := fun u => evolve H₁ (t - u) (evolve H₂ u A)
  have hf_deriv : ∀ u : ℝ,
      HasDerivAt f (- evolve H₁ (t - u) (Complex.I • CStar.comm (H₁ - H₂) (evolve H₂ u A))) u := by
    intro u
    have hL := hasDerivAt_exp_I_sub H₁ t u
    have hR := hasDerivAt_exp_neg_I_sub H₁ t u
    have hM : HasDerivAt (fun s : ℝ => evolve H₂ s A) (Complex.I • CStar.comm H₂ (evolve H₂ u A)) u :=
      hasDerivAt_evolve H₂ A u
    have hprod := (hL.mul hM).mul hR
    refine hprod.congr_deriv ?_
    set E₁ := NormedSpace.exp ((Complex.I * ((t - u : ℝ) : ℂ)) • H₁)
    set E₂ := NormedSpace.exp ((-(Complex.I * ((t - u : ℝ) : ℂ))) • H₁)
    set B := evolve H₂ u A
    have hcommH₁ : H₁ * E₁ = E₁ * H₁ :=
      (Commute.exp_right ((Commute.refl H₁).smul_right _)).eq
    have hcommH₁' : E₂ * H₁ = H₁ * E₂ :=
      (Commute.exp_left ((Commute.refl H₁).smul_left _)).eq
    change (-((Complex.I • H₁) * E₁) * B + E₁ * (Complex.I • CStar.comm H₂ B)) * E₂ +
        E₁ * B * (E₂ * (Complex.I • H₁)) =
      -(E₁ * (Complex.I • CStar.comm (H₁ - H₂) B) * E₂)
    simp only [CStar.comm, smul_sub, sub_mul, mul_sub, smul_mul_assoc, mul_smul_comm,
      neg_mul, mul_neg, neg_neg, add_mul]
    rw [hcommH₁, hcommH₁']
    simp only [mul_assoc]
    abel
  have hcont : Continuous (fun u : ℝ =>
      - evolve H₁ (t - u) (Complex.I • CStar.comm (H₁ - H₂) (evolve H₂ u A))) := by
    have hev2 : Continuous (fun u : ℝ => evolve H₂ u A) :=
      continuous_iff_continuousAt.mpr fun u => (hasDerivAt_evolve H₂ A u).continuousAt
    have hL : Continuous (fun u : ℝ => NormedSpace.exp ((Complex.I * ((t - u : ℝ) : ℂ)) • H₁)) :=
      continuous_iff_continuousAt.mpr fun u => (hasDerivAt_exp_I_sub H₁ t u).continuousAt
    have hR : Continuous (fun u : ℝ => NormedSpace.exp ((-(Complex.I * ((t - u : ℝ) : ℂ))) • H₁)) :=
      continuous_iff_continuousAt.mpr fun u => (hasDerivAt_exp_neg_I_sub H₁ t u).continuousAt
    have hcomm_cont : Continuous (fun u : ℝ => Complex.I • CStar.comm (H₁ - H₂) (evolve H₂ u A)) :=
      ((continuous_comm_left (H₁ - H₂)).comp hev2).const_smul Complex.I
    exact ((hL.mul hcomm_cont).mul hR).neg
  have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt (fun u _ => hf_deriv u)
    (hcont.intervalIntegrable 0 t)
  simp only [f, sub_self, sub_zero, evolve_zero, intervalIntegral.integral_neg] at hftc
  calc
    evolve H₁ t A - evolve H₂ t A = -(evolve H₂ t A - evolve H₁ t A) := by abel
    _ = -(-∫ u in (0 : ℝ)..t,
          evolve H₁ (t - u) (Complex.I • CStar.comm (H₁ - H₂) (evolve H₂ u A))) := by rw [hftc]
    _ = ∫ u in (0 : ℝ)..t,
          evolve H₁ (t - u) (Complex.I • CStar.comm (H₁ - H₂) (evolve H₂ u A)) := neg_neg _

end Duhamel

section FiniteRangeLR

variable {D L q : ℕ}

lemma finite_range_lr_pow_nonneg
    {ℱ : Finset (Finset (Site D L))} {h : Finset (Site D L) → Operator D L q}
    {ℓ : ℕ} (hℓ : 1 ≤ ℓ) {μ₀ : ℝ} (hμ₀ : 0 ≤ μ₀)
    (hsupp_h : ∀ Z ∈ ℱ, IsSupportedOn Z (h Z))
    (hsa_h : ∀ Z ∈ ℱ, IsSelfAdjoint (h Z))
    (hcard_h : ∀ Z ∈ ℱ, Z.card ≤ 2)
    (hdiam_h : ∀ Z ∈ ℱ, diameter Z ≤ ℓ)
    (hbound_h : ∀ W : Finset (Site D L), W.card ≤ 2 →
      2 * ∑ Z ∈ ℱ.filter (fun Z => ¬ Disjoint Z W), ‖h Z‖ ≤ μ₀)
    {S : Finset (Site D L)} {O : Operator D L q} (hO : IsSupportedOn S O) :
    ∀ (k : ℕ) (t : ℝ), 0 ≤ t →
      ∀ (W : Finset (Site D L)), W.card ≤ 2 →
        (∀ w ∈ W, ∀ s ∈ S, k * ℓ ≤ latticeDistance w s) →
        ∀ (V : Operator D L q), IsSupportedOn W V →
          ‖CStar.comm (evolve (∑ Z ∈ ℱ, h Z) t O) V‖ ≤
            2 * ‖O‖ * ‖V‖ * Real.exp (μ₀ * t) * (μ₀ * t) ^ k / (k.factorial : ℝ) := by
  set H₀ : Operator D L q := ∑ Z ∈ ℱ, h Z
  have hH₀_sa : IsSelfAdjoint H₀ := by
    rw [IsSelfAdjoint, star_sum]
    exact Finset.sum_congr rfl fun Z hZ => (hsa_h Z hZ).star_eq
  intro k
  induction k with
  | zero =>
    intro t ht W _ _ V _
    simp only [pow_zero, mul_one, Nat.factorial_zero, Nat.cast_one, div_one]
    have h1 : ‖CStar.comm (evolve H₀ t O) V‖ ≤ 2 * ‖O‖ * ‖V‖ := by
      have := norm_comm_le (evolve H₀ t O) V
      rwa [norm_evolve hH₀_sa t O] at this
    have hexp : 1 ≤ Real.exp (μ₀ * t) := Real.one_le_exp (mul_nonneg hμ₀ ht)
    calc
      ‖CStar.comm (evolve H₀ t O) V‖ ≤ 2 * ‖O‖ * ‖V‖ := h1
      _ = 2 * ‖O‖ * ‖V‖ * 1 := by ring
      _ ≤ 2 * ‖O‖ * ‖V‖ * Real.exp (μ₀ * t) := by gcongr
  | succ k ih =>
    intro T hT W hWcard hWdist V hV
    have hdisj_WS : Disjoint W S := by
      rw [Finset.disjoint_left]
      intro w hwW hwS
      have h1 := hWdist w hwW w hwS
      rw [dist_self] at h1
      have hpos : 0 < (k + 1) * ℓ := Nat.mul_pos (Nat.succ_pos k) (by omega)
      omega
    let g : ℝ → Operator D L q := fun s => CStar.comm O (evolve H₀ (-s) V)
    have hg0 : g 0 = 0 := by
      simp only [g, neg_zero, evolve_zero, CStar.comm]
      rw [commute_of_isSupportedOn_disjoint hdisj_WS.symm hO hV, sub_self]
    have hevolve_comm : ∀ (s : ℝ) (X : Operator D L q),
        evolve H₀ s (CStar.comm O (evolve H₀ (-s) X)) = CStar.comm (evolve H₀ s O) X := by
      intro s X
      have hneg1 : (Complex.I * ((-s : ℝ) : ℂ)) • H₀ = (-(Complex.I * (s : ℂ))) • H₀ := by
        push_cast; rw [mul_neg, neg_smul]
      have hneg2 : (-(Complex.I * ((-s : ℝ) : ℂ))) • H₀ = (Complex.I * (s : ℂ)) • H₀ := by
        push_cast; rw [mul_neg, neg_neg]
      unfold evolve CStar.comm
      rw [hneg1, hneg2]
      set E₁ := NormedSpace.exp ((Complex.I * (s : ℂ)) • H₀)
      set E₂ := NormedSpace.exp ((-(Complex.I * (s : ℂ))) • H₀)
      have h12 : E₁ * E₂ = 1 := exp_I_smul_mul_neg H₀ s
      calc
        E₁ * (O * (E₂ * X * E₁) - E₂ * X * E₁ * O) * E₂
            = E₁ * O * E₂ * X * (E₁ * E₂) - (E₁ * E₂) * X * E₁ * O * E₂ := by noncomm_ring
        _ = E₁ * O * E₂ * X - X * (E₁ * O * E₂) := by rw [h12]; noncomm_ring
    have hgnorm : ∀ s : ℝ, ‖g s‖ = ‖CStar.comm (evolve H₀ s O) V‖ := by
      intro s
      rw [← norm_evolve hH₀_sa s (g s)]
      exact congr_arg norm (hevolve_comm s V)
    have hg_deriv : ∀ s : ℝ,
        HasDerivAt g (- (Complex.I • CStar.comm O (evolve H₀ (-s) (CStar.comm H₀ V)))) s := by
      intro s
      have hev := hasDerivAt_evolve_neg H₀ V s
      have hcommH₀ : CStar.comm H₀ (evolve H₀ (-s) V) = evolve H₀ (-s) (CStar.comm H₀ V) := by
        have hc1 : H₀ * NormedSpace.exp ((Complex.I * ((-s : ℝ) : ℂ)) • H₀) =
            NormedSpace.exp ((Complex.I * ((-s : ℝ) : ℂ)) • H₀) * H₀ :=
          (Commute.exp_right ((Commute.refl H₀).smul_right _)).eq
        have hc2 : NormedSpace.exp ((-(Complex.I * ((-s : ℝ) : ℂ))) • H₀) * H₀ =
            H₀ * NormedSpace.exp ((-(Complex.I * ((-s : ℝ) : ℂ))) • H₀) :=
          (Commute.exp_left ((Commute.refl H₀).smul_left _)).eq
        unfold CStar.comm evolve
        set E₁ := NormedSpace.exp ((Complex.I * ((-s : ℝ) : ℂ)) • H₀)
        set E₂ := NormedSpace.exp ((-(Complex.I * ((-s : ℝ) : ℂ))) • H₀)
        calc
          H₀ * (E₁ * V * E₂) - E₁ * V * E₂ * H₀
              = (H₀ * E₁) * V * E₂ - E₁ * V * (E₂ * H₀) := by noncomm_ring
          _ = (E₁ * H₀) * V * E₂ - E₁ * V * (H₀ * E₂) := by rw [hc1, hc2]
          _ = E₁ * (H₀ * V - V * H₀) * E₂ := by noncomm_ring
      rw [hcommH₀] at hev
      have hL := (hasDerivAt_const s O).mul hev
      have hR := hev.mul_const O
      have hsub := hL.sub hR
      refine hsub.congr_deriv ?_
      set X := evolve H₀ (-s) (CStar.comm H₀ V)
      simp only [CStar.comm, zero_mul, zero_add, smul_sub, smul_mul_assoc, mul_smul_comm,
        neg_mul, mul_neg, smul_neg]
      abel
    have hcomm_sum : CStar.comm H₀ V = ∑ Z ∈ ℱ.filter (fun Z => ¬ Disjoint Z W), CStar.comm (h Z) V := by
      have hall : CStar.comm H₀ V = ∑ Z ∈ ℱ, CStar.comm (h Z) V := by
        simp only [H₀, CStar.comm, Finset.sum_mul, Finset.mul_sum, Finset.sum_sub_distrib]
      rw [hall, Finset.sum_filter]
      refine Finset.sum_congr rfl fun Z hZ => ?_
      by_cases hdisj : Disjoint Z W
      · rw [if_neg (not_not.mpr hdisj)]
        simp only [CStar.comm]
        rw [commute_of_isSupportedOn_disjoint hdisj (hsupp_h Z hZ) hV, sub_self]
      · rw [if_pos hdisj]
    have hg'_norm : ∀ s : ℝ, 0 ≤ s →
        ‖- (Complex.I • CStar.comm O (evolve H₀ (-s) (CStar.comm H₀ V)))‖ ≤
          μ₀ * ‖g s‖ +
            μ₀ * (2 * ‖O‖ * ‖V‖ * Real.exp (μ₀ * s) * (μ₀ * s) ^ k / (k.factorial : ℝ)) := by
      intro s hs
      rw [norm_neg, norm_smul, Complex.norm_I, one_mul]
      rw [← norm_evolve hH₀_sa s, hevolve_comm s (CStar.comm H₀ V), hcomm_sum]
      have hcomm_fin : CStar.comm (evolve H₀ s O)
          (∑ Z ∈ ℱ.filter (fun Z => ¬ Disjoint Z W), CStar.comm (h Z) V) =
          ∑ Z ∈ ℱ.filter (fun Z => ¬ Disjoint Z W), CStar.comm (evolve H₀ s O) (CStar.comm (h Z) V) := by
        rw [CStar.comm, Finset.mul_sum, Finset.sum_mul, ← Finset.sum_sub_distrib]
        rfl
      rw [hcomm_fin]
      calc
        ‖∑ Z ∈ ℱ.filter (fun Z => ¬ Disjoint Z W), CStar.comm (evolve H₀ s O) (CStar.comm (h Z) V)‖
            ≤ ∑ Z ∈ ℱ.filter (fun Z => ¬ Disjoint Z W), ‖CStar.comm (evolve H₀ s O) (CStar.comm (h Z) V)‖ :=
              norm_sum_le _ _
        _ ≤ ∑ Z ∈ ℱ.filter (fun Z => ¬ Disjoint Z W),
              (2 * ‖V‖ * ‖CStar.comm (evolve H₀ s O) (h Z)‖ + 2 * ‖h Z‖ * ‖CStar.comm (evolve H₀ s O) V‖) := by
              refine Finset.sum_le_sum fun Z _ => comm_comm_le _ _ _
        _ ≤ ∑ Z ∈ ℱ.filter (fun Z => ¬ Disjoint Z W),
              (2 * ‖h Z‖ * (2 * ‖O‖ * ‖V‖ * Real.exp (μ₀ * s) * (μ₀ * s) ^ k / (k.factorial : ℝ)) +
                2 * ‖h Z‖ * ‖g s‖) := by
              refine Finset.sum_le_sum fun Z hZ => ?_
              rw [Finset.mem_filter] at hZ
              rcases hZ with ⟨hZℱ, hnotdisj⟩
              rw [← hgnorm s]
              have hne : (Z ∩ W).Nonempty := Finset.not_disjoint_iff_nonempty_inter.mp hnotdisj
              obtain ⟨w, hw⟩ := hne
              rw [Finset.mem_inter] at hw
              have hZdist : ∀ z ∈ Z, ∀ x ∈ S, k * ℓ ≤ latticeDistance z x := by
                have hsub := dist_from_inter hw.1 hw.2 hWdist (hdiam_h Z hZℱ)
                intro z hz x hx
                have := hsub z hz x hx
                have hkl : (k + 1) * ℓ - ℓ = k * ℓ := by
                  rw [Nat.add_mul, one_mul, Nat.add_sub_cancel]
                rwa [hkl] at this
              have hih := ih s hs Z (hcard_h Z hZℱ) hZdist (h Z) (hsupp_h Z hZℱ)
              have hterm : 2 * ‖V‖ * ‖CStar.comm (evolve H₀ s O) (h Z)‖ ≤
                  2 * ‖h Z‖ * (2 * ‖O‖ * ‖V‖ * Real.exp (μ₀ * s) * (μ₀ * s) ^ k / (k.factorial : ℝ)) := by
                calc
                  2 * ‖V‖ * ‖CStar.comm (evolve H₀ s O) (h Z)‖
                      ≤ 2 * ‖V‖ * (2 * ‖O‖ * ‖h Z‖ * Real.exp (μ₀ * s) * (μ₀ * s) ^ k / (k.factorial : ℝ)) := by
                        gcongr
                  _ = 2 * ‖h Z‖ * (2 * ‖O‖ * ‖V‖ * Real.exp (μ₀ * s) * (μ₀ * s) ^ k / (k.factorial : ℝ)) := by
                        ring
              linarith
        _ = (2 * ∑ Z ∈ ℱ.filter (fun Z => ¬ Disjoint Z W), ‖h Z‖) *
              (2 * ‖O‖ * ‖V‖ * Real.exp (μ₀ * s) * (μ₀ * s) ^ k / (k.factorial : ℝ)) +
            (2 * ∑ Z ∈ ℱ.filter (fun Z => ¬ Disjoint Z W), ‖h Z‖) * ‖g s‖ := by
              rw [Finset.sum_add_distrib, ← Finset.sum_mul, ← Finset.sum_mul, ← Finset.mul_sum]
        _ ≤ μ₀ * (2 * ‖O‖ * ‖V‖ * Real.exp (μ₀ * s) * (μ₀ * s) ^ k / (k.factorial : ℝ)) +
            μ₀ * ‖g s‖ := by
              have hμ := hbound_h W hWcard
              have hpos1 : 0 ≤ 2 * ‖O‖ * ‖V‖ * Real.exp (μ₀ * s) * (μ₀ * s) ^ k / (k.factorial : ℝ) := by
                positivity
              gcongr
        _ = μ₀ * ‖g s‖ +
            μ₀ * (2 * ‖O‖ * ‖V‖ * Real.exp (μ₀ * s) * (μ₀ * s) ^ k / (k.factorial : ℝ)) := by ring
    let y : ℝ → ℝ := fun s => ‖g s‖
    let b : ℝ → ℝ := fun s =>
      μ₀ * (2 * ‖O‖ * ‖V‖ * Real.exp (μ₀ * s) * (μ₀ * s) ^ k / (k.factorial : ℝ))
    let hfun : ℝ → ℝ := fun s =>
      2 * ‖O‖ * ‖V‖ * Real.exp (μ₀ * s) * (μ₀ * s) ^ (k + 1) / ((k + 1).factorial : ℝ)
    have hg'_cont : Continuous (fun s : ℝ => - (Complex.I • CStar.comm O (evolve H₀ (-s) (CStar.comm H₀ V)))) := by
      have hev : Continuous (fun s : ℝ => evolve H₀ (-s) (CStar.comm H₀ V)) :=
        continuous_iff_continuousAt.mpr fun s => (hasDerivAt_evolve_neg H₀ (CStar.comm H₀ V) s).continuousAt
      exact (((continuous_comm_left O).comp hev).const_smul Complex.I).neg
    have hy_cont : Continuous y := by
      have hev : Continuous (fun s : ℝ => evolve H₀ (-s) V) :=
        continuous_iff_continuousAt.mpr fun s => (hasDerivAt_evolve_neg H₀ V s).continuousAt
      exact ((continuous_comm_left O).comp hev).norm
    have hb_cont : Continuous b := by
      unfold b
      fun_prop
    have hh_cont : Continuous hfun := by
      unfold hfun
      fun_prop
    have hy_le : ∀ t ∈ Set.Icc 0 T, y t ≤ ∫ s in (0 : ℝ)..t, (μ₀ * y s + b s) := by
      intro t ht
      have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt (fun s _ => hg_deriv s)
        (hg'_cont.intervalIntegrable 0 t)
      rw [hg0, sub_zero] at hftc
      calc
        y t = ‖∫ s in (0 : ℝ)..t, - (Complex.I • CStar.comm O (evolve H₀ (-s) (CStar.comm H₀ V)))‖ := by
              rw [hftc]
        _ ≤ ∫ s in (0 : ℝ)..t, ‖- (Complex.I • CStar.comm O (evolve H₀ (-s) (CStar.comm H₀ V)))‖ :=
              intervalIntegral.norm_integral_le_integral_norm ht.1
        _ ≤ ∫ s in (0 : ℝ)..t, (μ₀ * y s + b s) := by
              refine intervalIntegral.integral_mono_on ht.1
                (hg'_cont.norm.intervalIntegrable 0 t)
                (((continuous_const.mul hy_cont).add hb_cont).intervalIntegrable 0 t) ?_
              intro s hs
              exact hg'_norm s hs.1
    have hh_eq : ∀ t ∈ Set.Icc 0 T, hfun t = ∫ s in (0 : ℝ)..t, (μ₀ * hfun s + b s) := by
      intro t _
      have hh_deriv : ∀ s : ℝ, HasDerivAt hfun (μ₀ * hfun s + b s) s := by
        intro s
        unfold hfun b
        have h1 : HasDerivAt (fun x : ℝ => Real.exp (μ₀ * x)) (μ₀ * Real.exp (μ₀ * s)) s := by
          have hlin : HasDerivAt (fun x : ℝ => μ₀ * x) μ₀ s := by
            simpa using (hasDerivAt_id s).const_mul μ₀
          simpa [mul_comm] using hlin.exp
        have h2 : HasDerivAt (fun x : ℝ => (μ₀ * x) ^ (k + 1))
            (((k + 1 : ℕ) : ℝ) * (μ₀ * s) ^ k * μ₀) s := by
          have hlin : HasDerivAt (fun x : ℝ => μ₀ * x) μ₀ s := by
            simpa using (hasDerivAt_id s).const_mul μ₀
          have hpow := (hasDerivAt_pow (k + 1) (μ₀ * s)).comp s hlin
          exact hpow
        have h3 := (h1.mul h2).const_mul (2 * ‖O‖ * ‖V‖ / ((k + 1).factorial : ℝ))
        have hfun_eq : (fun y : ℝ => 2 * ‖O‖ * ‖V‖ / ((k + 1).factorial : ℝ) *
            ((fun x => Real.exp (μ₀ * x)) * fun x => (μ₀ * x) ^ (k + 1)) y) = hfun := by
          ext x; simp only [Pi.mul_apply, hfun]; ring
        have hval_eq : 2 * ‖O‖ * ‖V‖ / ((k + 1).factorial : ℝ) *
            (μ₀ * Real.exp (μ₀ * s) * (μ₀ * s) ^ (k + 1) +
              Real.exp (μ₀ * s) * (((k + 1 : ℕ) : ℝ) * (μ₀ * s) ^ k * μ₀)) =
            μ₀ * hfun s + b s := by
          unfold hfun b
          have hfac : ((k + 1).factorial : ℝ) = ((k + 1 : ℕ) : ℝ) * (k.factorial : ℝ) := by
            rw [Nat.factorial_succ]; push_cast; ring
          have hk1 : ((k + 1 : ℕ) : ℝ) ≠ 0 := by positivity
          have hkfac : (k.factorial : ℝ) ≠ 0 := by positivity
          rw [hfac]
          field_simp [hk1, hkfac]
        rw [hfun_eq, hval_eq] at h3
        exact h3
      have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt (fun s _ => hh_deriv s)
        (((continuous_const.mul hh_cont).add hb_cont).intervalIntegrable 0 t)
      have hh0 : hfun 0 = 0 := by simp [hfun]
      rw [hh0, sub_zero] at hftc
      exact hftc.symm
    have hcomp := gronwall_compare hT hμ₀ hy_cont hh_cont hb_cont hy_le hh_eq T (Set.right_mem_Icc.mpr hT)
    simpa [y, hfun, hgnorm T] using hcomp

lemma finite_range_lr_exp
    {ℱ : Finset (Finset (Site D L))} {h : Finset (Site D L) → Operator D L q}
    {ℓ : ℕ} (hℓ : 1 ≤ ℓ) {μ₀ : ℝ} (hμ₀ : 0 ≤ μ₀)
    (hsupp_h : ∀ Z ∈ ℱ, IsSupportedOn Z (h Z))
    (hsa_h : ∀ Z ∈ ℱ, IsSelfAdjoint (h Z))
    (hcard_h : ∀ Z ∈ ℱ, Z.card ≤ 2)
    (hdiam_h : ∀ Z ∈ ℱ, diameter Z ≤ ℓ)
    (hbound_h : ∀ W : Finset (Site D L), W.card ≤ 2 →
      2 * ∑ Z ∈ ℱ.filter (fun Z => ¬ Disjoint Z W), ‖h Z‖ ≤ μ₀)
    {S : Finset (Site D L)} {O : Operator D L q} (hO : IsSupportedOn S O)
    (k : ℕ) (t : ℝ)
    {W : Finset (Site D L)} (hWcard : W.card ≤ 2)
    (hWdist : ∀ w ∈ W, ∀ s ∈ S, k * ℓ ≤ latticeDistance w s)
    {V : Operator D L q} (hV : IsSupportedOn W V) :
    ‖CStar.comm (evolve (∑ Z ∈ ℱ, h Z) t O) V‖ ≤
      2 * ‖O‖ * ‖V‖ * (2 : ℝ) ^ (-(k : ℤ)) * Real.exp (3 * μ₀ * |t|) := by
  have hpow_bound : ‖CStar.comm (evolve (∑ Z ∈ ℱ, h Z) t O) V‖ ≤
      2 * ‖O‖ * ‖V‖ * Real.exp (μ₀ * |t|) * (μ₀ * |t|) ^ k / (k.factorial : ℝ) := by
    rcases le_total 0 t with ht | ht
    · rw [abs_of_nonneg ht]
      exact finite_range_lr_pow_nonneg hℓ hμ₀ hsupp_h hsa_h hcard_h hdiam_h hbound_h hO
        k t ht W hWcard hWdist V hV
    · rw [abs_of_nonpos ht]
      have hneg_ev : evolve (∑ Z ∈ ℱ, h Z) t O = evolve (∑ Z ∈ ℱ, (-h Z)) (-t) O := by
        simp only [evolve, Finset.sum_neg_distrib]
        congr 2 <;> simp [smul_neg, neg_smul]
      rw [hneg_ev]
      refine finite_range_lr_pow_nonneg hℓ hμ₀
        (fun Z hZ => isSupportedOn_neg (hsupp_h Z hZ))
        (fun Z hZ => (hsa_h Z hZ).neg)
        hcard_h hdiam_h
        (fun W' hW' => by simpa [norm_neg] using hbound_h W' hW')
        hO k (-t) (neg_nonneg.mpr ht) W hWcard hWdist V hV
  have htail : (μ₀ * |t|) ^ k / (k.factorial : ℝ) ≤ (2 : ℝ) ^ (-(k : ℤ)) * Real.exp (2 * μ₀ * |t|) := by
    have hx : 0 ≤ 2 * (μ₀ * |t|) := by positivity
    have hexp := Real.pow_div_factorial_le_exp (2 * (μ₀ * |t|)) hx k
    rw [mul_pow, mul_div_assoc] at hexp
    have h2pos : (0 : ℝ) < (2 : ℝ) ^ k := by positivity
    have h1 : (μ₀ * |t|) ^ k / (k.factorial : ℝ) ≤ Real.exp (2 * (μ₀ * |t|)) / (2 : ℝ) ^ k := by
      rw [le_div_iff₀ h2pos]
      linarith
    have h2 : Real.exp (2 * (μ₀ * |t|)) / (2 : ℝ) ^ k =
        (2 : ℝ) ^ (-(k : ℤ)) * Real.exp (2 * μ₀ * |t|) := by
      rw [zpow_neg, zpow_natCast, div_eq_inv_mul, mul_assoc]
    linarith
  calc
    ‖CStar.comm (evolve (∑ Z ∈ ℱ, h Z) t O) V‖
        ≤ 2 * ‖O‖ * ‖V‖ * Real.exp (μ₀ * |t|) * ((μ₀ * |t|) ^ k / (k.factorial : ℝ)) := by
          simpa [mul_div_assoc] using hpow_bound
    _ ≤ 2 * ‖O‖ * ‖V‖ * Real.exp (μ₀ * |t|) * ((2 : ℝ) ^ (-(k : ℤ)) * Real.exp (2 * μ₀ * |t|)) := by
          gcongr
    _ = 2 * ‖O‖ * ‖V‖ * (2 : ℝ) ^ (-(k : ℤ)) * (Real.exp (μ₀ * |t|) * Real.exp (2 * μ₀ * |t|)) := by
          ring
    _ = 2 * ‖O‖ * ‖V‖ * (2 : ℝ) ^ (-(k : ℤ)) * Real.exp (3 * μ₀ * |t|) := by
          rw [← Real.exp_add]; congr 2; ring

lemma evolve_trunc_error
    {ℱ₁ ℱ₂ : Finset (Finset (Site D L))} (hsub : ℱ₁ ⊆ ℱ₂)
    {h : Finset (Site D L) → Operator D L q}
    {ℓ : ℕ} (hℓ : 1 ≤ ℓ) {μ₀ : ℝ} (hμ₀ : 0 ≤ μ₀)
    (hsupp_h : ∀ Z ∈ ℱ₂, IsSupportedOn Z (h Z))
    (hsa_h : ∀ Z ∈ ℱ₂, IsSelfAdjoint (h Z))
    (hcard_h : ∀ Z ∈ ℱ₂, Z.card ≤ 2)
    (hdiam_h : ∀ Z ∈ ℱ₂, diameter Z ≤ ℓ)
    (hbound_h : ∀ W : Finset (Site D L), W.card ≤ 2 →
      2 * ∑ Z ∈ ℱ₂.filter (fun Z => ¬ Disjoint Z W), ‖h Z‖ ≤ μ₀)
    {S : Finset (Site D L)} {O : Operator D L q} (hO : IsSupportedOn S O)
    (k : ℕ) (t : ℝ)
    (hfar : ∀ Z ∈ ℱ₂ \ ℱ₁, ∀ z ∈ Z, ∀ s ∈ S, k * ℓ ≤ latticeDistance z s) :
    ‖evolve (∑ Z ∈ ℱ₂, h Z) t O - evolve (∑ Z ∈ ℱ₁, h Z) t O‖ ≤
      2 * |t| * ‖O‖ * (∑ Z ∈ ℱ₂ \ ℱ₁, ‖h Z‖) * (2 : ℝ) ^ (-(k : ℤ)) * Real.exp (3 * μ₀ * |t|) := by
  set H₁ := ∑ Z ∈ ℱ₁, h Z
  set H₂ := ∑ Z ∈ ℱ₂, h Z
  have hH₂_sa : IsSelfAdjoint H₂ := by
    rw [IsSelfAdjoint, star_sum]
    exact Finset.sum_congr rfl fun Z hZ => (hsa_h Z hZ).star_eq
  have hdiff : H₂ - H₁ = ∑ Z ∈ ℱ₂ \ ℱ₁, h Z := by
    have h1 := Finset.sum_sdiff (f := h) hsub
    exact (eq_sub_of_add_eq' (by simpa [H₁, H₂, add_comm] using h1)).symm
  have hbound₁ : ∀ W : Finset (Site D L), W.card ≤ 2 →
      2 * ∑ Z ∈ ℱ₁.filter (fun Z => ¬ Disjoint Z W), ‖h Z‖ ≤ μ₀ := by
    intro W hW
    refine le_trans ?_ (hbound_h W hW)
    refine mul_le_mul_of_nonneg_left ?_ (by norm_num)
    exact Finset.sum_le_sum_of_subset_of_nonneg (Finset.filter_subset_filter _ hsub)
      (fun _ _ _ => norm_nonneg _)
  rw [evolve_sub_evolve H₂ H₁ O t]
  have hint_norm : ∀ u ∈ Set.uIoc (0 : ℝ) t,
      ‖evolve H₂ (t - u) (Complex.I • CStar.comm (H₂ - H₁) (evolve H₁ u O))‖ ≤
        2 * ‖O‖ * (∑ Z ∈ ℱ₂ \ ℱ₁, ‖h Z‖) * (2 : ℝ) ^ (-(k : ℤ)) * Real.exp (3 * μ₀ * |t|) := by
    intro u hu
    rw [norm_evolve hH₂_sa, norm_smul, Complex.norm_I, one_mul, hdiff]
    have hcomm_sum : CStar.comm (∑ Z ∈ ℱ₂ \ ℱ₁, h Z) (evolve H₁ u O) =
        ∑ Z ∈ ℱ₂ \ ℱ₁, CStar.comm (h Z) (evolve H₁ u O) := by
      simp only [CStar.comm, Finset.sum_mul, Finset.mul_sum, Finset.sum_sub_distrib]
    rw [hcomm_sum]
    have hu_le : |u| ≤ |t| := by
      rcases le_total 0 t with ht | ht
      · rw [Set.uIoc_of_le ht] at hu
        rw [abs_of_nonneg ht, abs_of_pos hu.1]; exact hu.2
      · rw [Set.uIoc_of_ge ht] at hu
        rw [abs_of_nonpos ht, abs_of_nonpos hu.2]; linarith [hu.1]
    calc
      ‖∑ Z ∈ ℱ₂ \ ℱ₁, CStar.comm (h Z) (evolve H₁ u O)‖
          ≤ ∑ Z ∈ ℱ₂ \ ℱ₁, ‖CStar.comm (h Z) (evolve H₁ u O)‖ := norm_sum_le _ _
      _ = ∑ Z ∈ ℱ₂ \ ℱ₁, ‖CStar.comm (evolve H₁ u O) (h Z)‖ := by
            refine Finset.sum_congr rfl fun Z _ => ?_
            have : CStar.comm (h Z) (evolve H₁ u O) = -CStar.comm (evolve H₁ u O) (h Z) := by
              simp [CStar.comm]
            rw [this, norm_neg]
      _ ≤ ∑ Z ∈ ℱ₂ \ ℱ₁,
            2 * ‖O‖ * ‖h Z‖ * (2 : ℝ) ^ (-(k : ℤ)) * Real.exp (3 * μ₀ * |u|) := by
            refine Finset.sum_le_sum fun Z hZ => ?_
            have hZ₂ : Z ∈ ℱ₂ := (Finset.mem_sdiff.mp hZ).1
            exact finite_range_lr_exp hℓ hμ₀
              (fun W hW => hsupp_h W (hsub hW)) (fun W hW => hsa_h W (hsub hW))
              (fun W hW => hcard_h W (hsub hW)) (fun W hW => hdiam_h W (hsub hW))
              hbound₁ hO k u (hcard_h Z hZ₂) (hfar Z hZ) (hsupp_h Z hZ₂)
      _ ≤ ∑ Z ∈ ℱ₂ \ ℱ₁,
            2 * ‖O‖ * ‖h Z‖ * (2 : ℝ) ^ (-(k : ℤ)) * Real.exp (3 * μ₀ * |t|) := by
            refine Finset.sum_le_sum fun Z _ => ?_
            gcongr
      _ = 2 * ‖O‖ * (∑ Z ∈ ℱ₂ \ ℱ₁, ‖h Z‖) * (2 : ℝ) ^ (-(k : ℤ)) * Real.exp (3 * μ₀ * |t|) := by
            rw [← Finset.sum_mul, ← Finset.sum_mul, ← Finset.mul_sum]
  have hle := intervalIntegral.norm_integral_le_of_norm_le_const hint_norm
  calc
    ‖∫ u in (0 : ℝ)..t, evolve H₂ (t - u) (Complex.I • CStar.comm (H₂ - H₁) (evolve H₁ u O))‖
        ≤ (2 * ‖O‖ * (∑ Z ∈ ℱ₂ \ ℱ₁, ‖h Z‖) * (2 : ℝ) ^ (-(k : ℤ)) * Real.exp (3 * μ₀ * |t|)) * |t - 0| := hle
    _ = 2 * |t| * ‖O‖ * (∑ Z ∈ ℱ₂ \ ℱ₁, ‖h Z‖) * (2 : ℝ) ^ (-(k : ℤ)) * Real.exp (3 * μ₀ * |t|) := by
          rw [sub_zero]; ring

end FiniteRangeLR

end

end PC002703.LiebRobinson
end Module_LiebRobinson

/-! ### Inlined from SpectralFlow.lean -/
section Module_SpectralFlow
namespace PC002703.SpectralFlow

open scoped BigOperators ComplexOrder Matrix InnerProductSpace
open PC002703 PC002703.CStar PC002703.Filter

noncomputable section

variable {D L q : ℕ}

section MatrixBridge

private lemma norm_sq_withCStar {ι : Type*} [Fintype ι] (v : WithCStarModule ℂ (ι → ℂ)) :
    ‖v‖ ^ 2 = ∑ i : ι, ‖v i‖ ^ 2 := by
  have h := CStarModule.norm_sq_eq (A := ℂ) (x := v)
  rw [h, WithCStarModule.pi_inner]
  change ‖∑ i : ι, v i * star (v i)‖ = ∑ i : ι, ‖v i‖ ^ 2
  have hsum : ∑ i : ι, v i * star (v i) = ((∑ i : ι, ‖v i‖ ^ 2 : ℝ) : ℂ) := by
    rw [Complex.ofReal_sum]
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [Complex.star_def, Complex.mul_conj']
    push_cast
    rfl
  rw [hsum, Complex.norm_real, Real.norm_eq_abs,
    abs_of_nonneg (Finset.sum_nonneg fun _ _ => sq_nonneg _)]

private lemma re_star_dotProduct_self (v : Configuration D L q → ℂ) :
    (star v ⬝ᵥ v).re = ∑ i, ‖v i‖ ^ 2 := by
  simp only [dotProduct, Pi.star_apply, Complex.re_sum]
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [Complex.star_def, mul_comm, Complex.mul_conj']
  norm_cast

lemma norm_dotProduct_mulVec_le (M : Operator D L q) (y : Configuration D L q → ℂ) :
    ‖star y ⬝ᵥ ((CStarMatrix.ofMatrix.symm M) *ᵥ y)‖ ≤ ‖M‖ * ∑ i, ‖y i‖ ^ 2 := by
  let v : WithCStarModule ℂ (Configuration D L q → ℂ) := (WithCStarModule.equiv ℂ _).symm (star y)
  have hinner : star y ⬝ᵥ ((CStarMatrix.ofMatrix.symm M) *ᵥ y) =
      ⟪v, CStarMatrix.toCLM M v⟫_ℂ := by
    rw [WithCStarModule.pi_inner]
    change ∑ i, star (y i) * ∑ j, M i j * y j =
      ∑ j, (CStarMatrix.toCLM M v j) * star (v j)
    simp only [CStarMatrix.toCLM_apply_eq_sum, WithCStarModule.equiv_symm_pi_apply, v, Pi.star_apply,
      star_star, Finset.mul_sum, Finset.sum_mul]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => by ring
  rw [hinner]
  have h1 : ‖⟪v, CStarMatrix.toCLM M v⟫_ℂ‖ ≤ ‖v‖ * ‖CStarMatrix.toCLM M v‖ :=
    CStarModule.norm_inner_le _
  have h2 : ‖CStarMatrix.toCLM M v‖ ≤ ‖M‖ * ‖v‖ := (CStarMatrix.toCLM M).le_opNorm v
  have hv_sq : ‖v‖ ^ 2 = ∑ i, ‖y i‖ ^ 2 := by
    rw [norm_sq_withCStar]
    refine Finset.sum_congr rfl fun i _ => ?_
    change ‖star (y i)‖ ^ 2 = ‖y i‖ ^ 2
    rw [Complex.star_def, Complex.norm_conj]
  calc
    ‖⟪v, CStarMatrix.toCLM M v⟫_ℂ‖
        ≤ ‖v‖ * ‖CStarMatrix.toCLM M v‖ := h1
    _ ≤ ‖v‖ * (‖M‖ * ‖v‖) := mul_le_mul_of_nonneg_left h2 (norm_nonneg v)
    _ = ‖M‖ * ‖v‖ ^ 2 := by ring
    _ = ‖M‖ * ∑ i, ‖y i‖ ^ 2 := by rw [hv_sq]

lemma norm_star_eq (M : Operator D L q) : ‖star M‖ = ‖M‖ := by
  have h1 := CStarRing.norm_self_mul_star (x := M)
  have h2 := CStarRing.norm_star_mul_self (x := star M)
  rw [star_star] at h2
  nlinarith [norm_nonneg M, norm_nonneg (star M)]

lemma sum_norm_mulVec_sq_le (M : Operator D L q) (y : Configuration D L q → ℂ) :
    ∑ i, ‖((CStarMatrix.ofMatrix.symm M) *ᵥ y) i‖ ^ 2 ≤ ‖M‖ ^ 2 * ∑ i, ‖y i‖ ^ 2 := by
  let v : WithCStarModule ℂ (Configuration D L q → ℂ) := (WithCStarModule.equiv ℂ _).symm (star y)
  have hvec : ∀ j, ‖((CStarMatrix.ofMatrix.symm M) *ᵥ y) j‖ = ‖CStarMatrix.toCLM (star M) v j‖ := by
    intro j
    have hconj : star (((CStarMatrix.ofMatrix.symm M) *ᵥ y) j) = CStarMatrix.toCLM (star M) v j := by
      simp only [Matrix.mulVec, dotProduct, CStarMatrix.toCLM_apply_eq_sum,
        WithCStarModule.equiv_symm_pi_apply, v, Pi.star_apply, CStarMatrix.star_apply,
        CStarMatrix.ofMatrix_symm_apply, star_sum, star_mul]
    rw [← hconj, Complex.star_def, Complex.norm_conj]
  simp_rw [hvec, ← norm_sq_withCStar]
  have h1 : ‖CStarMatrix.toCLM (star M) v‖ ≤ ‖star M‖ * ‖v‖ := (CStarMatrix.toCLM (star M)).le_opNorm v
  rw [norm_star_eq] at h1
  have hv_sq : ‖v‖ ^ 2 = ∑ i, ‖y i‖ ^ 2 := by
    rw [norm_sq_withCStar]
    refine Finset.sum_congr rfl fun i _ => ?_
    change ‖star (y i)‖ ^ 2 = ‖y i‖ ^ 2
    rw [Complex.star_def, Complex.norm_conj]
  have hsq : ‖CStarMatrix.toCLM (star M) v‖ ^ 2 ≤ (‖M‖ * ‖v‖) ^ 2 :=
    pow_le_pow_left₀ (norm_nonneg _) h1 2
  rw [mul_pow, hv_sq] at hsq
  exact hsq

lemma norm_le_of_mulVec_bound (M : Operator D L q) {C : ℝ} (hC : 0 ≤ C)
    (h : ∀ y : Configuration D L q → ℂ,
      ∑ i, ‖((CStarMatrix.ofMatrix.symm M) *ᵥ y) i‖ ^ 2 ≤ C ^ 2 * ∑ i, ‖y i‖ ^ 2) :
    ‖M‖ ≤ C := by
  rw [← norm_star_eq M, CStarMatrix.norm_def]
  refine (CStarMatrix.toCLM (star M)).opNorm_le_bound hC fun v => ?_
  let y : Configuration D L q → ℂ := fun i => star (v i)
  have hvec : ∀ j, ‖CStarMatrix.toCLM (star M) v j‖ = ‖((CStarMatrix.ofMatrix.symm M) *ᵥ y) j‖ := by
    intro j
    have hconj : star (((CStarMatrix.ofMatrix.symm M) *ᵥ y) j) = CStarMatrix.toCLM (star M) v j := by
      simp only [Matrix.mulVec, dotProduct, CStarMatrix.toCLM_apply_eq_sum,
        WithCStarModule.equiv_symm_pi_apply, y, CStarMatrix.star_apply,
        CStarMatrix.ofMatrix_symm_apply, star_sum, star_mul, star_star]
    rw [← hconj, Complex.star_def, Complex.norm_conj]
  have hsq : ‖CStarMatrix.toCLM (star M) v‖ ^ 2 ≤ (C * ‖v‖) ^ 2 := by
    rw [norm_sq_withCStar, mul_pow, norm_sq_withCStar]
    simp_rw [hvec]
    have hy : ∑ i, ‖y i‖ ^ 2 = ∑ i, ‖v i‖ ^ 2 := by
      refine Finset.sum_congr rfl fun i _ => ?_
      change ‖star (v i)‖ ^ 2 = ‖v i‖ ^ 2
      rw [Complex.star_def, Complex.norm_conj]
    rw [← hy]
    exact h y
  have h0 : 0 ≤ C * ‖v‖ := mul_nonneg hC (norm_nonneg v)
  nlinarith [norm_nonneg (CStarMatrix.toCLM (star M) v)]

lemma isSelfAdjoint_iff_isHermitian (M : Operator D L q) :
    IsSelfAdjoint M ↔ (CStarMatrix.ofMatrix.symm M).IsHermitian := by
  constructor
  · intro h
    ext i j
    have hij := congr_fun (congr_fun (congr_arg CStarMatrix.ofMatrix.symm h.star_eq) i) j
    simpa [Matrix.conjTranspose_apply, CStarMatrix.star_apply] using hij
  · intro h
    rw [IsSelfAdjoint]
    ext i j
    have hij := congr_fun (congr_fun h i) j
    simpa [Matrix.conjTranspose_apply, CStarMatrix.star_apply] using hij

lemma norm_proj_le_one {P : Operator D L q} (hsa : IsSelfAdjoint P) (hidem : P * P = P) :
    ‖P‖ ≤ 1 := by
  have h := CStarRing.norm_star_mul_self (x := P)
  rw [hsa.star_eq, hidem] at h
  nlinarith [norm_nonneg P]

lemma norm_one_sub_proj_le_one {P : Operator D L q} (hsa : IsSelfAdjoint P) (hidem : P * P = P) :
    ‖1 - P‖ ≤ 1 := by
  refine norm_proj_le_one ?_ ?_
  · rw [IsSelfAdjoint, star_sub, star_one, hsa.star_eq]
  · simp only [sub_mul, mul_sub, one_mul, mul_one, hidem]; abel

end MatrixBridge

section GapResolvent

lemma exists_ground_vec {H P : Operator D L q} {E : ℝ}
    (htr : (CStarMatrix.ofMatrix.symm P).trace = 1)
    (hidem : P * P = P) (hHP : H * P = (E : ℂ) • P) :
    ∃ v : Configuration D L q → ℂ,
      0 < ∑ i, ‖v i‖ ^ 2 ∧
      (CStarMatrix.ofMatrix.symm P) *ᵥ v = v ∧
      (CStarMatrix.ofMatrix.symm H) *ᵥ v = (E : ℂ) • v := by
  have hPne : CStarMatrix.ofMatrix.symm P ≠ 0 := by
    intro h0
    rw [h0, Matrix.trace_zero] at htr
    exact zero_ne_one htr
  have hex : ∃ a b : Configuration D L q, (CStarMatrix.ofMatrix.symm P) a b ≠ 0 := by
    by_contra h
    push Not at h
    apply hPne
    ext a b
    exact h a b
  obtain ⟨a, b, hab⟩ := hex
  let v : Configuration D L q → ℂ := (CStarMatrix.ofMatrix.symm P) *ᵥ Pi.single b 1
  have hvb : v a ≠ 0 := by
    simpa [v, Matrix.mulVec_single] using hab
  have hpos : 0 < ∑ i, ‖v i‖ ^ 2 := by
    have h1 : 0 < ‖v a‖ ^ 2 := sq_pos_of_pos (norm_pos_iff.mpr hvb)
    have h2 : ‖v a‖ ^ 2 ≤ ∑ i, ‖v i‖ ^ 2 :=
      Finset.single_le_sum (f := fun i => ‖v i‖ ^ 2) (fun _ _ => sq_nonneg _) (Finset.mem_univ a)
    linarith
  have hPv : (CStarMatrix.ofMatrix.symm P) *ᵥ v = v := by
    simp only [v, Matrix.mulVec_mulVec]
    have hmul : CStarMatrix.ofMatrix.symm P * CStarMatrix.ofMatrix.symm P = CStarMatrix.ofMatrix.symm P :=
      congr_arg CStarMatrix.ofMatrix.symm hidem
    rw [hmul]
  have hHv : (CStarMatrix.ofMatrix.symm H) *ᵥ v = (E : ℂ) • v := by
    simp only [v, Matrix.mulVec_mulVec]
    have hmul : CStarMatrix.ofMatrix.symm H * CStarMatrix.ofMatrix.symm P =
        (E : ℂ) • CStarMatrix.ofMatrix.symm P := congr_arg CStarMatrix.ofMatrix.symm hHP
    rw [hmul, Matrix.smul_mulVec]
  exact ⟨v, hpos, hPv, hHv⟩

lemma ground_energy_lipschitz {Δ : ℝ} (hΔ : 0 < Δ) {H₁ H₂ P₁ P₂ : Operator D L q} {E₁ E₂ : ℝ}
    (h1_sa : IsSelfAdjoint P₁) (h1_id : P₁ * P₁ = P₁)
    (h1_tr : (CStarMatrix.ofMatrix.symm P₁).trace = 1) (h1_HP : H₁ * P₁ = (E₁ : ℂ) • P₁)
    (h1_psd : (CStarMatrix.ofMatrix.symm (H₁ - (E₁ : ℂ) • 1 - (Δ : ℂ) • (1 - P₁))).PosSemidef)
    (h2_sa : IsSelfAdjoint P₂) (h2_id : P₂ * P₂ = P₂)
    (h2_tr : (CStarMatrix.ofMatrix.symm P₂).trace = 1) (h2_HP : H₂ * P₂ = (E₂ : ℂ) • P₂)
    (h2_psd : (CStarMatrix.ofMatrix.symm (H₂ - (E₂ : ℂ) • 1 - (Δ : ℂ) • (1 - P₂))).PosSemidef) :
    |E₁ - E₂| ≤ ‖H₁ - H₂‖ := by
  have hone : ∀ (HA HB PA PB : Operator D L q) (EA EB : ℝ),
      IsSelfAdjoint PB → PB * PB = PB →
      (CStarMatrix.ofMatrix.symm PA).trace = 1 → PA * PA = PA → HA * PA = (EA : ℂ) • PA →
      (CStarMatrix.ofMatrix.symm (HB - (EB : ℂ) • 1 - (Δ : ℂ) • (1 - PB))).PosSemidef →
      EB - EA ≤ ‖HA - HB‖ := by
    intro HA HB PA PB EA EB hPB_sa hPB_id hPA_tr hPA_id hHA_PA hHB_psd
    obtain ⟨v, hv_pos, _, hHAv⟩ := exists_ground_vec hPA_tr hPA_id hHA_PA
    have hpsd_v : 0 ≤ (star v ⬝ᵥ (CStarMatrix.ofMatrix.symm (HB - (EB : ℂ) • 1 - (Δ : ℂ) • (1 - PB)) *ᵥ v)).re :=
      hHB_psd.re_dotProduct_nonneg v
    have hQ_nonneg : 0 ≤ (star v ⬝ᵥ (CStarMatrix.ofMatrix.symm (1 - PB) *ᵥ v)).re := by
      have hQ_id : (1 - PB) * (1 - PB) = 1 - PB := by
        simp only [sub_mul, mul_sub, one_mul, mul_one, hPB_id]; abel
      have hQ_sa : IsSelfAdjoint (1 - PB) := by
        rw [IsSelfAdjoint, star_sub, star_one, hPB_sa.star_eq]
      let Q := CStarMatrix.ofMatrix.symm (1 - PB)
      have hQ_herm : Qᴴ = Q := (isSelfAdjoint_iff_isHermitian _).mp hQ_sa
      have hQ_sq : Qᴴ * Q = Q := by
        rw [hQ_herm]
        exact congr_arg CStarMatrix.ofMatrix.symm hQ_id
      have hpsdQ : Q.PosSemidef := by
        rw [← hQ_sq]
        exact Matrix.posSemidef_conjTranspose_mul_self Q
      exact hpsdQ.re_dotProduct_nonneg v
    have hdot_v := re_star_dotProduct_self v
    have hlin : star v ⬝ᵥ (CStarMatrix.ofMatrix.symm (HB - (EB : ℂ) • 1 - (Δ : ℂ) • (1 - PB)) *ᵥ v) =
        star v ⬝ᵥ (CStarMatrix.ofMatrix.symm (HB - HA) *ᵥ v) +
          ((EA - EB : ℝ) : ℂ) * (star v ⬝ᵥ v) -
          (Δ : ℂ) * (star v ⬝ᵥ (CStarMatrix.ofMatrix.symm (1 - PB) *ᵥ v)) := by
      have hsplit : CStarMatrix.ofMatrix.symm (HB - (EB : ℂ) • 1 - (Δ : ℂ) • (1 - PB)) *ᵥ v =
          CStarMatrix.ofMatrix.symm (HB - HA) *ᵥ v +
            ((EA - EB : ℝ) : ℂ) • v -
            (Δ : ℂ) • (CStarMatrix.ofMatrix.symm (1 - PB) *ᵥ v) := by
        have hmat : CStarMatrix.ofMatrix.symm (HB - (EB : ℂ) • 1 - (Δ : ℂ) • (1 - PB)) =
            CStarMatrix.ofMatrix.symm (HB - HA) + CStarMatrix.ofMatrix.symm HA -
              (EB : ℂ) • (1 : Matrix _ _ ℂ) - (Δ : ℂ) • CStarMatrix.ofMatrix.symm (1 - PB) := by
          ext i j
          change HB i j - (EB : ℂ) * (1 : Matrix _ _ ℂ) i j - (Δ : ℂ) * (1 - PB) i j =
            (HB i j - HA i j) + HA i j - (EB : ℂ) * (1 : Matrix _ _ ℂ) i j - (Δ : ℂ) * (1 - PB) i j
          ring
        rw [hmat, Matrix.sub_mulVec, Matrix.sub_mulVec, Matrix.add_mulVec, hHAv,
          Matrix.smul_mulVec, Matrix.one_mulVec, Matrix.smul_mulVec]
        ext i; simp; push_cast; ring
      rw [hsplit, dotProduct_sub, dotProduct_add, dotProduct_smul, dotProduct_smul]
      simp [smul_eq_mul]
    have hre : (star v ⬝ᵥ (CStarMatrix.ofMatrix.symm (HB - (EB : ℂ) • 1 - (Δ : ℂ) • (1 - PB)) *ᵥ v)).re =
        (star v ⬝ᵥ (CStarMatrix.ofMatrix.symm (HB - HA) *ᵥ v)).re +
          (EA - EB) * (∑ i, ‖v i‖ ^ 2) -
          Δ * (star v ⬝ᵥ (CStarMatrix.ofMatrix.symm (1 - PB) *ᵥ v)).re := by
      rw [hlin, Complex.sub_re, Complex.add_re, Complex.mul_re, Complex.mul_re]
      simp [hdot_v]
    have hbound : (star v ⬝ᵥ (CStarMatrix.ofMatrix.symm (HB - HA) *ᵥ v)).re ≤
        ‖HA - HB‖ * ∑ i, ‖v i‖ ^ 2 := by
      calc
        (star v ⬝ᵥ (CStarMatrix.ofMatrix.symm (HB - HA) *ᵥ v)).re
            ≤ ‖star v ⬝ᵥ (CStarMatrix.ofMatrix.symm (HB - HA) *ᵥ v)‖ := Complex.re_le_norm _
        _ ≤ ‖HB - HA‖ * ∑ i, ‖v i‖ ^ 2 := norm_dotProduct_mulVec_le (HB - HA) v
        _ = ‖HA - HB‖ * ∑ i, ‖v i‖ ^ 2 := by rw [norm_sub_rev]
    have hΔQ : 0 ≤ Δ * (star v ⬝ᵥ (CStarMatrix.ofMatrix.symm (1 - PB) *ᵥ v)).re :=
      mul_nonneg hΔ.le hQ_nonneg
    have hmul : (EB - EA) * ∑ i, ‖v i‖ ^ 2 ≤ ‖HA - HB‖ * ∑ i, ‖v i‖ ^ 2 := by linarith
    exact le_of_mul_le_mul_right hmul hv_pos
  rw [abs_le]
  constructor
  · have := hone H₁ H₂ P₁ P₂ E₁ E₂ h2_sa h2_id h1_tr h1_id h1_HP h2_psd
    linarith
  · have := hone H₂ H₁ P₂ P₁ E₂ E₁ h1_sa h1_id h2_tr h2_id h2_HP h1_psd
    rw [norm_sub_rev] at this
    linarith

lemma resolvent_exists {Δ : ℝ} (hΔ : 0 < Δ) {H P : Operator D L q} {E : ℝ}
    (hH_sa : IsSelfAdjoint H) (hP_sa : IsSelfAdjoint P) (hP_id : P * P = P)
    (hHP : H * P = (E : ℂ) • P)
    (hpsd : (CStarMatrix.ofMatrix.symm (H - (E : ℂ) • 1 - (Δ : ℂ) • (1 - P))).PosSemidef) :
    ∃ R : Operator D L q,
      IsSelfAdjoint R ∧
      (H - (E : ℂ) • 1 + (Δ : ℂ) • P) * R = 1 ∧
      R * (H - (E : ℂ) • 1 + (Δ : ℂ) • P) = 1 ∧
      ‖R‖ ≤ 1 / Δ ∧
      R * (1 - P) = (1 - P) * R ∧
      (H - (E : ℂ) • 1) * R * (1 - P) = 1 - P ∧
      R * (H - (E : ℂ) • 1) * (1 - P) = 1 - P := by
  let A : Operator D L q := H - (E : ℂ) • 1 + (Δ : ℂ) • P
  let A₀ : Matrix (Configuration D L q) (Configuration D L q) ℂ := CStarMatrix.ofMatrix.symm A
  have hA_sa : IsSelfAdjoint A := by
    rw [IsSelfAdjoint, star_add, star_sub, star_smul, star_smul, star_one, hH_sa.star_eq, hP_sa.star_eq]
    simp [A]
  have hA_ge : ∀ y : Configuration D L q → ℂ,
      Δ * ∑ i, ‖y i‖ ^ 2 ≤ (star y ⬝ᵥ (A₀ *ᵥ y)).re := by
    intro y
    have hdiff : A - (Δ : ℂ) • 1 = H - (E : ℂ) • 1 - (Δ : ℂ) • (1 - P) := by
      simp only [A, smul_sub]; abel
    have hpsd' : (CStarMatrix.ofMatrix.symm (A - (Δ : ℂ) • 1)).PosSemidef := by
      rwa [hdiff]
    have hre := hpsd'.re_dotProduct_nonneg y
    have hdot_y := re_star_dotProduct_self y
    have hsplit : star y ⬝ᵥ (CStarMatrix.ofMatrix.symm (A - (Δ : ℂ) • 1) *ᵥ y) =
        star y ⬝ᵥ (A₀ *ᵥ y) - (Δ : ℂ) * (star y ⬝ᵥ y) := by
      have hmat : CStarMatrix.ofMatrix.symm (A - (Δ : ℂ) • 1) = A₀ - (Δ : ℂ) • (1 : Matrix _ _ ℂ) := by
        ext i j; rfl
      rw [hmat, Matrix.sub_mulVec, Matrix.smul_mulVec, Matrix.one_mulVec, dotProduct_sub, dotProduct_smul]
      simp [smul_eq_mul]
    change 0 ≤ (star y ⬝ᵥ (CStarMatrix.ofMatrix.symm (A - (Δ : ℂ) • 1) *ᵥ y)).re at hre
    rw [hsplit, Complex.sub_re, Complex.mul_re] at hre
    simp [hdot_y] at hre
    linarith
  have hA_norm_ge : ∀ y : Configuration D L q → ℂ,
      Δ ^ 2 * ∑ i, ‖y i‖ ^ 2 ≤ ∑ i, ‖(A₀ *ᵥ y) i‖ ^ 2 := by
    intro y
    have h1 := hA_ge y
    have hcs : ‖star y ⬝ᵥ (A₀ *ᵥ y)‖ ^ 2 ≤ (∑ i, ‖y i‖ ^ 2) * (∑ i, ‖(A₀ *ᵥ y) i‖ ^ 2) := by
      have htri : ‖star y ⬝ᵥ (A₀ *ᵥ y)‖ ≤ ∑ i, ‖y i‖ * ‖(A₀ *ᵥ y) i‖ := by
        simp only [dotProduct, Pi.star_apply]
        calc
          ‖∑ i, star (y i) * (A₀ *ᵥ y) i‖ ≤ ∑ i, ‖star (y i) * (A₀ *ᵥ y) i‖ := norm_sum_le _ _
          _ = ∑ i, ‖y i‖ * ‖(A₀ *ᵥ y) i‖ := by
                refine Finset.sum_congr rfl fun i _ => ?_
                rw [norm_mul, Complex.star_def, Complex.norm_conj]
      have hsq1 : ‖star y ⬝ᵥ (A₀ *ᵥ y)‖ ^ 2 ≤ (∑ i, ‖y i‖ * ‖(A₀ *ᵥ y) i‖) ^ 2 :=
        pow_le_pow_left₀ (norm_nonneg _) htri 2
      exact le_trans hsq1 (Finset.sum_mul_sq_le_sq_mul_sq Finset.univ (fun i => ‖y i‖)
        (fun i => ‖(A₀ *ᵥ y) i‖))
    have h2 : (Δ * ∑ i, ‖y i‖ ^ 2) ^ 2 ≤ ‖star y ⬝ᵥ (A₀ *ᵥ y)‖ ^ 2 := by
      have hre_le : Δ * ∑ i, ‖y i‖ ^ 2 ≤ ‖star y ⬝ᵥ (A₀ *ᵥ y)‖ :=
        le_trans h1 (Complex.re_le_norm _)
      exact pow_le_pow_left₀ (by positivity) hre_le 2
    have h3 : Δ ^ 2 * (∑ i, ‖y i‖ ^ 2) ^ 2 ≤ (∑ i, ‖y i‖ ^ 2) * (∑ i, ‖(A₀ *ᵥ y) i‖ ^ 2) := by
      calc
        Δ ^ 2 * (∑ i, ‖y i‖ ^ 2) ^ 2 = (Δ * ∑ i, ‖y i‖ ^ 2) ^ 2 := by ring
        _ ≤ (∑ i, ‖y i‖ ^ 2) * (∑ i, ‖(A₀ *ᵥ y) i‖ ^ 2) := le_trans h2 hcs
    by_cases hy0 : ∑ i, ‖y i‖ ^ 2 = 0
    · rw [hy0, mul_zero]
      exact Finset.sum_nonneg fun _ _ => sq_nonneg _
    · have hypos : 0 < ∑ i, ‖y i‖ ^ 2 :=
        lt_of_le_of_ne (Finset.sum_nonneg fun _ _ => sq_nonneg _) (Ne.symm hy0)
      nlinarith
  have hA_inj : Function.Injective A₀.mulVec := by
    intro y₁ y₂ h
    have h0 : A₀ *ᵥ (y₁ - y₂) = 0 := by rw [Matrix.mulVec_sub, h, sub_self]
    have hge := hA_norm_ge (y₁ - y₂)
    rw [h0] at hge
    simp only [Pi.zero_apply, norm_zero, zero_pow (by norm_num : 2 ≠ 0), Finset.sum_const_zero] at hge
    have hsum0 : ∑ i, ‖(y₁ - y₂) i‖ ^ 2 = 0 := by
      have hnn : 0 ≤ ∑ i, ‖(y₁ - y₂) i‖ ^ 2 := Finset.sum_nonneg fun _ _ => sq_nonneg _
      have hΔ2 : 0 < Δ ^ 2 := sq_pos_of_pos hΔ
      nlinarith
    funext i
    have hi : ‖(y₁ - y₂) i‖ ^ 2 = 0 :=
      (Finset.sum_eq_zero_iff_of_nonneg fun j (_ : j ∈ Finset.univ) => sq_nonneg ‖(y₁ - y₂) j‖).mp
        hsum0 i (Finset.mem_univ i)
    have hi' : (y₁ - y₂) i = 0 := norm_eq_zero.mp (sq_eq_zero_iff.mp hi)
    exact sub_eq_zero.mp hi'
  have hdet : IsUnit A₀.det := by
    rw [isUnit_iff_ne_zero]
    intro hdet0
    obtain ⟨v, hv_ne, hv0⟩ := Matrix.exists_mulVec_eq_zero_iff.mpr hdet0
    exact hv_ne (hA_inj (by simpa using hv0))
  let R₀ : Matrix (Configuration D L q) (Configuration D L q) ℂ := A₀⁻¹
  let R : Operator D L q := CStarMatrix.ofMatrix R₀
  have hAR : A * R = 1 := by
    change CStarMatrix.ofMatrix (A₀ * R₀) = CStarMatrix.ofMatrix 1
    rw [Matrix.mul_nonsing_inv A₀ hdet]
  have hRA : R * A = 1 := by
    change CStarMatrix.ofMatrix (R₀ * A₀) = CStarMatrix.ofMatrix 1
    rw [Matrix.nonsing_inv_mul A₀ hdet]
  have hR_sa : IsSelfAdjoint R := by
    rw [IsSelfAdjoint]
    have hstar : A * star R = 1 := by
      have := congr_arg star hRA
      rwa [star_mul, star_one, hA_sa.star_eq] at this
    calc
      star R = 1 * star R := (one_mul _).symm
      _ = (R * A) * star R := by rw [hRA]
      _ = R * (A * star R) := mul_assoc _ _ _
      _ = R * 1 := by rw [hstar]
      _ = R := mul_one _
  have hR_norm : ‖R‖ ≤ 1 / Δ := by
    refine norm_le_of_mulVec_bound R (by positivity) fun y => ?_
    have hA_Ry : A₀ *ᵥ (R₀ *ᵥ y) = y := by
      rw [Matrix.mulVec_mulVec, Matrix.mul_nonsing_inv A₀ hdet, Matrix.one_mulVec]
    have hge := hA_norm_ge (R₀ *ᵥ y)
    rw [hA_Ry] at hge
    have hΔ2 : 0 < Δ ^ 2 := sq_pos_of_pos hΔ
    change ∑ i, ‖(R₀ *ᵥ y) i‖ ^ 2 ≤ (1 / Δ) ^ 2 * ∑ i, ‖y i‖ ^ 2
    rw [div_pow, one_pow, one_div, inv_mul_eq_div, le_div_iff₀ hΔ2]
    linarith
  have hPH : P * H = (E : ℂ) • P := by
    have := congr_arg star hHP
    rw [star_mul, star_smul, hP_sa.star_eq, hH_sa.star_eq] at this
    simpa using this
  have hA_comm : A * (1 - P) = (1 - P) * A := by
    simp only [A, add_mul, mul_add, sub_mul, mul_sub, one_mul, mul_one, smul_mul_assoc,
      mul_smul_comm, smul_sub, hHP, hPH, hP_id]
    abel
  have hR_comm : R * (1 - P) = (1 - P) * R := by
    calc
      R * (1 - P) = R * (1 - P) * (A * R) := by rw [hAR, mul_one]
      _ = R * ((1 - P) * A) * R := by simp only [mul_assoc]
      _ = R * (A * (1 - P)) * R := by rw [hA_comm]
      _ = (R * A) * (1 - P) * R := by simp only [mul_assoc]
      _ = (1 - P) * R := by rw [hRA, one_mul]
  have hAP : (H - (E : ℂ) • 1) * (1 - P) = A * (1 - P) := by
    simp only [A, add_mul, smul_mul_assoc, mul_sub, mul_one, hP_id]; abel
  have hHR : (H - (E : ℂ) • 1) * R * (1 - P) = 1 - P := by
    calc
      (H - (E : ℂ) • 1) * R * (1 - P)
          = (H - (E : ℂ) • 1) * ((1 - P) * R) := by rw [mul_assoc, hR_comm]
      _ = ((H - (E : ℂ) • 1) * (1 - P)) * R := by rw [← mul_assoc]
      _ = (A * (1 - P)) * R := by rw [hAP]
      _ = ((1 - P) * A) * R := by rw [hA_comm]
      _ = (1 - P) * (A * R) := by rw [mul_assoc]
      _ = 1 - P := by rw [hAR, mul_one]
  have hRH : R * (H - (E : ℂ) • 1) * (1 - P) = 1 - P := by
    rw [mul_assoc, hAP, ← mul_assoc, hRA, one_mul]
  exact ⟨R, hR_sa, hAR, hRA, hR_norm, hR_comm, hHR, hRH⟩

lemma proj_offdiag_le {Δ : ℝ} (hΔ : 0 < Δ) {H₁ H₂ P₁ P₂ : Operator D L q} {E₁ E₂ : ℝ}
    (hH₁_sa : IsSelfAdjoint H₁)
    (h1_sa : IsSelfAdjoint P₁) (h1_id : P₁ * P₁ = P₁)
    (h1_tr : (CStarMatrix.ofMatrix.symm P₁).trace = 1) (h1_HP : H₁ * P₁ = (E₁ : ℂ) • P₁)
    (h1_psd : (CStarMatrix.ofMatrix.symm (H₁ - (E₁ : ℂ) • 1 - (Δ : ℂ) • (1 - P₁))).PosSemidef)
    (h2_sa : IsSelfAdjoint P₂) (h2_id : P₂ * P₂ = P₂)
    (h2_tr : (CStarMatrix.ofMatrix.symm P₂).trace = 1) (h2_HP : H₂ * P₂ = (E₂ : ℂ) • P₂)
    (h2_psd : (CStarMatrix.ofMatrix.symm (H₂ - (E₂ : ℂ) • 1 - (Δ : ℂ) • (1 - P₂))).PosSemidef) :
    ‖(1 - P₁) * P₂‖ ≤ (2 / Δ) * ‖H₁ - H₂‖ := by
  obtain ⟨R₁, _, _, _, hR₁_norm, _, _, hR₁H₁⟩ :=
    resolvent_exists hΔ hH₁_sa h1_sa h1_id h1_HP h1_psd
  have hE := ground_energy_lipschitz hΔ h1_sa h1_id h1_tr h1_HP h1_psd h2_sa h2_id h2_tr h2_HP h2_psd
  have hid : (1 - P₁) * P₂ = R₁ * (1 - P₁) * ((H₁ - H₂) + ((E₂ - E₁ : ℝ) : ℂ) • 1) * P₂ := by
    have hP₁H₁ : P₁ * H₁ = (E₁ : ℂ) • P₁ := by
      have := congr_arg star h1_HP
      rw [star_mul, star_smul, h1_sa.star_eq, hH₁_sa.star_eq] at this
      simpa using this
    have hcomm : (1 - P₁) * (H₁ - (E₁ : ℂ) • 1) = (H₁ - (E₁ : ℂ) • 1) * (1 - P₁) := by
      simp only [sub_mul, mul_sub, one_mul, mul_one, smul_mul_assoc, mul_smul_comm, smul_sub, h1_HP, hP₁H₁]
      abel
    have hH₂P₂ : ((H₁ - H₂) + ((E₂ - E₁ : ℝ) : ℂ) • 1) * P₂ = (H₁ - (E₁ : ℂ) • 1) * P₂ := by
      rw [add_mul, sub_mul, h2_HP, smul_mul_assoc, one_mul, sub_mul, smul_mul_assoc, one_mul]
      push_cast
      rw [sub_smul]
      abel
    calc
      (1 - P₁) * P₂ = (R₁ * (H₁ - (E₁ : ℂ) • 1) * (1 - P₁)) * P₂ := by rw [hR₁H₁]
      _ = R₁ * ((H₁ - (E₁ : ℂ) • 1) * (1 - P₁)) * P₂ := by simp only [mul_assoc]
      _ = R₁ * ((1 - P₁) * (H₁ - (E₁ : ℂ) • 1)) * P₂ := by rw [← hcomm]
      _ = R₁ * (1 - P₁) * ((H₁ - (E₁ : ℂ) • 1) * P₂) := by simp only [mul_assoc]
      _ = R₁ * (1 - P₁) * (((H₁ - H₂) + ((E₂ - E₁ : ℝ) : ℂ) • 1) * P₂) := by rw [← hH₂P₂]
      _ = R₁ * (1 - P₁) * ((H₁ - H₂) + ((E₂ - E₁ : ℝ) : ℂ) • 1) * P₂ := by simp only [mul_assoc]
  rw [hid]
  have h1 : ‖1 - P₁‖ ≤ 1 := norm_one_sub_proj_le_one h1_sa h1_id
  have h2 : ‖P₂‖ ≤ 1 := norm_proj_le_one h2_sa h2_id
  have h3 : ‖(H₁ - H₂) + ((E₂ - E₁ : ℝ) : ℂ) • (1 : Operator D L q)‖ ≤ 2 * ‖H₁ - H₂‖ := by
    have hnorm1 : ‖(1 : Operator D L q)‖ ≤ 1 := by
      by_cases hnt : Nontrivial (Operator D L q)
      · have := hnt; simp
      · rw [not_nontrivial_iff_subsingleton] at hnt
        have := hnt; rw [Subsingleton.elim (1 : Operator D L q) 0, norm_zero]; norm_num
    calc
      ‖(H₁ - H₂) + ((E₂ - E₁ : ℝ) : ℂ) • (1 : Operator D L q)‖
          ≤ ‖H₁ - H₂‖ + ‖((E₂ - E₁ : ℝ) : ℂ) • (1 : Operator D L q)‖ := norm_add_le _ _
      _ = ‖H₁ - H₂‖ + |E₂ - E₁| * ‖(1 : Operator D L q)‖ := by
            rw [norm_smul, Complex.norm_real, Real.norm_eq_abs]
      _ ≤ ‖H₁ - H₂‖ + |E₁ - E₂| * 1 := by rw [abs_sub_comm]; gcongr
      _ ≤ ‖H₁ - H₂‖ + ‖H₁ - H₂‖ := by linarith
      _ = 2 * ‖H₁ - H₂‖ := by ring
  calc
    ‖R₁ * (1 - P₁) * ((H₁ - H₂) + ((E₂ - E₁ : ℝ) : ℂ) • 1) * P₂‖
        ≤ ‖R₁ * (1 - P₁) * ((H₁ - H₂) + ((E₂ - E₁ : ℝ) : ℂ) • 1)‖ * ‖P₂‖ := norm_mul_le _ _
    _ ≤ (‖R₁ * (1 - P₁)‖ * ‖(H₁ - H₂) + ((E₂ - E₁ : ℝ) : ℂ) • 1‖) * ‖P₂‖ := by
          gcongr; exact norm_mul_le _ _
    _ ≤ ((‖R₁‖ * ‖1 - P₁‖) * ‖(H₁ - H₂) + ((E₂ - E₁ : ℝ) : ℂ) • 1‖) * ‖P₂‖ := by
          gcongr; exact norm_mul_le _ _
    _ ≤ ((1 / Δ * 1) * (2 * ‖H₁ - H₂‖)) * 1 := by gcongr
    _ = (2 / Δ) * ‖H₁ - H₂‖ := by ring

lemma proj_lipschitz {Δ : ℝ} (hΔ : 0 < Δ) {H₁ H₂ P₁ P₂ : Operator D L q}
    (hH₁_sa : IsSelfAdjoint H₁) (hH₂_sa : IsSelfAdjoint H₂)
    (hP₁ : IsGappedGroundProjection Δ H₁ P₁) (hP₂ : IsGappedGroundProjection Δ H₂ P₂) :
    ‖P₂ - P₁‖ ≤ (4 / Δ) * ‖H₂ - H₁‖ := by
  obtain ⟨E₁, h1_sa, h1_id, h1_tr, h1_HP, h1_psd⟩ := hP₁
  obtain ⟨E₂, h2_sa, h2_id, h2_tr, h2_HP, h2_psd⟩ := hP₂
  have h12 := proj_offdiag_le hΔ hH₁_sa h1_sa h1_id h1_tr h1_HP h1_psd h2_sa h2_id h2_tr h2_HP h2_psd
  have h21 := proj_offdiag_le hΔ hH₂_sa h2_sa h2_id h2_tr h2_HP h2_psd h1_sa h1_id h1_tr h1_HP h1_psd
  have hsplit : P₂ - P₁ = (1 - P₁) * P₂ - P₁ * (1 - P₂) := by
    simp only [sub_mul, mul_sub, one_mul, mul_one]; abel
  have hstar : ‖P₁ * (1 - P₂)‖ = ‖(1 - P₂) * P₁‖ := by
    rw [← norm_star_eq (P₁ * (1 - P₂)), star_mul, star_sub, star_one, h1_sa.star_eq, h2_sa.star_eq]
  rw [hsplit]
  calc
    ‖(1 - P₁) * P₂ - P₁ * (1 - P₂)‖ ≤ ‖(1 - P₁) * P₂‖ + ‖P₁ * (1 - P₂)‖ := norm_sub_le _ _
    _ = ‖(1 - P₁) * P₂‖ + ‖(1 - P₂) * P₁‖ := by rw [hstar]
    _ ≤ (2 / Δ) * ‖H₁ - H₂‖ + (2 / Δ) * ‖H₂ - H₁‖ := add_le_add h12 h21
    _ = (4 / Δ) * ‖H₂ - H₁‖ := by rw [norm_sub_rev H₁ H₂]; ring

end GapResolvent

section SpectralGenerator

lemma hasDerivWithinAt_proj {Δ : ℝ} (hΔ : 0 < Δ)
    {H P : ℝ → Operator D L q} {H' : Operator D L q} {s : ℝ} (hs : s ∈ parameterInterval)
    (hH_sa : ∀ t ∈ parameterInterval, IsSelfAdjoint (H t))
    (hH_deriv : HasDerivWithinAt H H' parameterInterval s)
    (hP : ∀ t ∈ parameterInterval, IsGappedGroundProjection Δ (H t) (P t))
    {E : ℝ} {R : Operator D L q}
    (hPs_sa : IsSelfAdjoint (P s)) (hPs_id : P s * P s = P s)
    (hPs_tr : (CStarMatrix.ofMatrix.symm (P s)).trace = 1)
    (hHsPs : H s * P s = (E : ℂ) • P s)
    (hPs_psd : (CStarMatrix.ofMatrix.symm (H s - (E : ℂ) • 1 - (Δ : ℂ) • (1 - P s))).PosSemidef)
    (hR_sa : IsSelfAdjoint R)
    (hRH : R * (H s - (E : ℂ) • 1) * (1 - P s) = 1 - P s) :
    HasDerivWithinAt P
      (- R * (1 - P s) * H' * P s - P s * H' * (1 - P s) * R) parameterInterval s := by
  have hP_cont : ContinuousWithinAt P parameterInterval s := by
    rw [Metric.continuousWithinAt_iff]
    intro ε hε
    have hH_cont := hH_deriv.continuousWithinAt
    rw [Metric.continuousWithinAt_iff] at hH_cont
    obtain ⟨δ, hδ, hHδ⟩ := hH_cont (ε * Δ / 4) (by positivity)
    refine ⟨δ, hδ, fun t ht htd => ?_⟩
    rw [dist_eq_norm]
    have hlip := proj_lipschitz hΔ (hH_sa s hs) (hH_sa t ht) (hP s hs) (hP t ht)
    have hd : ‖H t - H s‖ < ε * Δ / 4 := by
      simpa [dist_eq_norm] using hHδ ht htd
    have h4 : (4 / Δ) * ‖H t - H s‖ < ε := by
      have : (4 / Δ) * (ε * Δ / 4) = ε := by field_simp [hΔ.ne']
      nlinarith [div_pos (by norm_num : (0 : ℝ) < 4) hΔ]
    exact lt_of_le_of_lt hlip h4
  have hblock1 : HasDerivWithinAt (fun t => (1 - P s) * P t)
      (- R * (1 - P s) * H' * P s) parameterInterval s := by
    rw [hasDerivWithinAt_iff_tendsto_slope]
    have hHs_P : P s * H s = (E : ℂ) • P s := by
      have := congr_arg star hHsPs
      rw [star_mul, star_smul, hPs_sa.star_eq, (hH_sa s hs).star_eq] at this
      simpa using this
    have hcomm_Hs : (1 - P s) * (H s - (E : ℂ) • 1) = (H s - (E : ℂ) • 1) * (1 - P s) := by
      simp only [sub_mul, mul_sub, one_mul, mul_one, smul_mul_assoc, mul_smul_comm, smul_sub, hHsPs, hHs_P]
      abel
    have hH_slope : Filter.Tendsto (slope H s) (nhdsWithin s (parameterInterval \ {s})) (nhds H') :=
      hasDerivWithinAt_iff_tendsto_slope.mp hH_deriv
    have hP_lim : Filter.Tendsto P (nhdsWithin s (parameterInterval \ {s})) (nhds (P s)) :=
      hP_cont.tendsto.mono_left (nhdsWithin_mono s Set.sdiff_subset)
    have ht1 : Filter.Tendsto (fun t => (- R * (1 - P s)) * slope H s t * P t)
        (nhdsWithin s (parameterInterval \ {s})) (nhds (- R * (1 - P s) * H' * P s)) :=
      ((tendsto_const_nhds.mul hH_slope).mul hP_lim)
    have hdiff_zero : Filter.Tendsto
        (fun t => slope (fun u => (1 - P s) * P u) s t - (- R * (1 - P s)) * slope H s t * P t)
        (nhdsWithin s (parameterInterval \ {s})) (nhds 0) := by
      rw [tendsto_zero_iff_norm_tendsto_zero]
      have hbound_lim : Filter.Tendsto
          (fun t => ‖R‖ * ‖slope H s t‖ * ‖(1 - P s) * P t‖)
          (nhdsWithin s (parameterInterval \ {s})) (nhds 0) := by
        have h1 : Filter.Tendsto (fun t => ‖(1 - P s) * P t‖)
            (nhdsWithin s (parameterInterval \ {s})) (nhds 0) := by
          have hmul := (tendsto_const_nhds (x := 1 - P s)).mul hP_lim
          have h0 : (1 - P s) * P s = 0 := by rw [sub_mul, one_mul, hPs_id, sub_self]
          rw [h0] at hmul
          simpa using hmul.norm
        have h2 : Filter.Tendsto (fun t => ‖R‖ * ‖slope H s t‖ * ‖(1 - P s) * P t‖)
            (nhdsWithin s (parameterInterval \ {s})) (nhds (‖R‖ * ‖H'‖ * 0)) :=
          (tendsto_const_nhds.mul hH_slope.norm).mul h1
        simpa using h2
      refine squeeze_zero_norm' ?_ hbound_lim
      filter_upwards [self_mem_nhdsWithin] with t ht
      rw [Set.mem_sdiff, Set.mem_singleton_iff] at ht
      rcases ht with ⟨htI, _⟩
      obtain ⟨Et, ht_sa, ht_id, ht_tr, ht_HP, ht_psd⟩ := hP t htI
      have hEt_lip : |Et - E| ≤ ‖H t - H s‖ :=
        ground_energy_lipschitz hΔ ht_sa ht_id ht_tr ht_HP ht_psd hPs_sa hPs_id hPs_tr hHsPs hPs_psd
      have hid_t : (1 - P s) * P t =
          - R * (1 - P s) * (H t - H s) * P t + ((Et - E : ℝ) : ℂ) • (R * (1 - P s) * P t) := by
        have hinner : (H s - (E : ℂ) • 1) * P t =
            -(H t - H s) * P t + ((Et - E : ℝ) : ℂ) • P t := by
          rw [sub_mul, neg_mul, sub_mul, ht_HP, smul_mul_assoc, one_mul]
          push_cast; rw [sub_smul]; abel
        have hstep : (1 - P s) * (H s - (E : ℂ) • 1) * P t =
            - (1 - P s) * (H t - H s) * P t + ((Et - E : ℝ) : ℂ) • ((1 - P s) * P t) := by
          rw [mul_assoc, hinner]
          simp only [mul_add, neg_mul, mul_neg, mul_smul_comm, mul_assoc]
        calc
          (1 - P s) * P t = (R * (H s - (E : ℂ) • 1) * (1 - P s)) * P t := by rw [hRH]
          _ = R * ((1 - P s) * (H s - (E : ℂ) • 1) * P t) := by
                simp only [mul_assoc]
                rw [← mul_assoc (H s - (E : ℂ) • 1), ← hcomm_Hs]
                simp only [mul_assoc]
          _ = R * (- (1 - P s) * (H t - H s) * P t + ((Et - E : ℝ) : ℂ) • ((1 - P s) * P t)) := by
                rw [hstep]
          _ = - R * (1 - P s) * (H t - H s) * P t + ((Et - E : ℝ) : ℂ) • (R * (1 - P s) * P t) := by
                rw [mul_add, mul_smul_comm]
                simp only [neg_mul, mul_neg, mul_assoc]
      have hPs0 : (1 - P s) * P s = 0 := by rw [sub_mul, one_mul, hPs_id, sub_self]
      have hslope_eq : slope (fun u => (1 - P s) * P u) s t - (- R * (1 - P s)) * slope H s t * P t =
          ((t - s)⁻¹ * (Et - E)) • (R * (1 - P s) * P t) := by
        simp only [slope_def_module, hPs0, sub_zero]
        rw [hid_t, smul_add]
        simp only [real_smul_eq_complex_smul, mul_smul_comm, smul_mul_assoc, smul_smul]
        push_cast
        abel
      rw [hslope_eq, norm_norm, real_smul_eq_complex_smul, norm_smul, Complex.norm_real,
        Real.norm_eq_abs, abs_mul]
      have hslopeH_norm : ‖slope H s t‖ = |(t - s)⁻¹| * ‖H t - H s‖ := by
        rw [slope_def_module, real_smul_eq_complex_smul, norm_smul,
          Complex.norm_real, Real.norm_eq_abs]
      rw [hslopeH_norm]
      calc
        |(t - s)⁻¹| * |Et - E| * ‖R * (1 - P s) * P t‖
            ≤ |(t - s)⁻¹| * ‖H t - H s‖ * (‖R‖ * ‖(1 - P s) * P t‖) := by
              gcongr
              rw [mul_assoc]
              exact norm_mul_le R ((1 - P s) * P t)
        _ = ‖R‖ * (|(t - s)⁻¹| * ‖H t - H s‖) * ‖(1 - P s) * P t‖ := by ring
    have hadd := hdiff_zero.add ht1
    simp only [zero_add, sub_add_cancel] at hadd
    exact hadd
  have hH'_sa : IsSelfAdjoint H' := by
    have hstar : HasDerivWithinAt (fun t => star (H t)) (star H') parameterInterval s :=
      hH_deriv.star
    have heq : ∀ t ∈ parameterInterval, H t = star (H t) := fun t ht => (hH_sa t ht).star_eq.symm
    have hstar' : HasDerivWithinAt H (star H') parameterInterval s := hstar.congr heq (heq s hs)
    have huniq : UniqueDiffWithinAt ℝ parameterInterval s :=
      uniqueDiffOn_Icc (by norm_num : (0 : ℝ) < 1) s hs
    exact huniq.eq_deriv _ hstar' hH_deriv
  have hblock2 : HasDerivWithinAt (fun t => P t * (1 - P s))
      (- P s * H' * (1 - P s) * R) parameterInterval s := by
    have hstar := hblock1.star
    have heq : ∀ t ∈ parameterInterval, P t * (1 - P s) = star ((1 - P s) * P t) := by
      intro t ht
      obtain ⟨_, ht_sa, _, _, _, _⟩ := hP t ht
      rw [star_mul, star_sub, star_one, hPs_sa.star_eq, ht_sa.star_eq]
    have hstar' := hstar.congr heq (heq s hs)
    have hd_eq : star (- R * (1 - P s) * H' * P s) = - P s * H' * (1 - P s) * R := by
      simp only [neg_mul, star_neg, star_mul, star_sub, star_one, hR_sa.star_eq, hPs_sa.star_eq,
        hH'_sa.star_eq, mul_assoc]
    rwa [hd_eq] at hstar'
  have hblock3 : HasDerivWithinAt (fun t => (1 - P s) * P t * (1 - P s)) 0 parameterInterval s := by
    have h1 := hblock1.mul hblock2
    have heq : ∀ t ∈ parameterInterval,
        (1 - P s) * P t * (1 - P s) = ((1 - P s) * P t) * (P t * (1 - P s)) := by
      intro t ht
      obtain ⟨_, _, ht_id, _, _, _⟩ := hP t ht
      calc
        (1 - P s) * P t * (1 - P s) = (1 - P s) * (P t * P t) * (1 - P s) := by rw [ht_id]
        _ = ((1 - P s) * P t) * (P t * (1 - P s)) := by simp only [mul_assoc]
    have h2 := h1.congr heq (heq s hs)
    have h0L : (1 - P s) * P s = 0 := by rw [sub_mul, one_mul, hPs_id, sub_self]
    have h0R : P s * (1 - P s) = 0 := by rw [mul_sub, mul_one, hPs_id, sub_self]
    simpa [h0L, h0R] using h2
  have hblock4 : HasDerivWithinAt (fun t => P s * (P t - P s) * P s) 0 parameterInterval s := by
    rw [hasDerivWithinAt_iff_tendsto_slope, tendsto_zero_iff_norm_tendsto_zero]
    have hH_slope : Filter.Tendsto (slope H s) (nhdsWithin s (parameterInterval \ {s})) (nhds H') :=
      hasDerivWithinAt_iff_tendsto_slope.mp hH_deriv
    have hH_diff : Filter.Tendsto (fun t => ‖H t - H s‖)
        (nhdsWithin s (parameterInterval \ {s})) (nhds 0) := by
      have h1 := hH_deriv.continuousWithinAt.tendsto.mono_left
        (nhdsWithin_mono s (Set.sdiff_subset (t := {s})))
      simpa using (h1.sub (tendsto_const_nhds (x := H s))).norm
    have hlim : Filter.Tendsto (fun t => (16 / Δ ^ 2) * ‖slope H s t‖ * ‖H t - H s‖)
        (nhdsWithin s (parameterInterval \ {s})) (nhds 0) := by
      simpa using ((tendsto_const_nhds.mul hH_slope.norm).mul hH_diff)
    refine squeeze_zero_norm' ?_ hlim
    filter_upwards [self_mem_nhdsWithin] with t ht
    rw [Set.mem_sdiff, Set.mem_singleton_iff] at ht
    rcases ht with ⟨htI, _⟩
    obtain ⟨_, ht_sa, ht_id, _, _, _⟩ := hP t htI
    have hPs0 : P s * (P s - P s) * P s = 0 := by simp
    have hquad : P s * (P t - P s) * P s = - ((P s - P t) * (1 - P t)) * ((1 - P t) * (P s - P t)) := by
      have hq : (1 - P t) * (1 - P t) = 1 - P t := by
        simp only [sub_mul, mul_sub, one_mul, mul_one, ht_id]; abel
      have h1 : P t * (1 - P t) = 0 := by rw [mul_sub, mul_one, ht_id, sub_self]
      have h2 : (1 - P t) * P t = 0 := by rw [sub_mul, one_mul, ht_id, sub_self]
      have ha : (P s - P t) * (1 - P t) = P s * (1 - P t) := by rw [sub_mul, h1, sub_zero]
      have hb : (1 - P t) * (P s - P t) = (1 - P t) * P s := by rw [mul_sub, h2, sub_zero]
      rw [ha, hb, neg_mul]
      have hmid : (P s * (1 - P t)) * ((1 - P t) * P s) = P s * (1 - P t) * P s := by
        calc
          (P s * (1 - P t)) * ((1 - P t) * P s)
              = P s * ((1 - P t) * (1 - P t)) * P s := by simp only [mul_assoc]
          _ = P s * (1 - P t) * P s := by rw [hq]
      rw [hmid]
      simp only [mul_sub, sub_mul, mul_one, one_mul, hPs_id, mul_assoc]
      abel
    have hlip := proj_lipschitz hΔ (hH_sa s hs) (hH_sa t htI) (hP s hs) (hP t htI)
    have h1m : ‖1 - P t‖ ≤ 1 := norm_one_sub_proj_le_one ht_sa ht_id
    have hnorm_quad : ‖P s * (P t - P s) * P s‖ ≤ (16 / Δ ^ 2) * ‖H t - H s‖ * ‖H t - H s‖ := by
      rw [hquad, neg_mul, norm_neg]
      have hA : ‖(P s - P t) * (1 - P t)‖ ≤ (4 / Δ) * ‖H t - H s‖ := by
        calc
          ‖(P s - P t) * (1 - P t)‖ ≤ ‖P s - P t‖ * ‖1 - P t‖ := norm_mul_le _ _
          _ ≤ ‖P t - P s‖ * 1 := by rw [norm_sub_rev (P s) (P t)]; gcongr
          _ ≤ (4 / Δ) * ‖H t - H s‖ := by linarith
      have hB : ‖(1 - P t) * (P s - P t)‖ ≤ (4 / Δ) * ‖H t - H s‖ := by
        calc
          ‖(1 - P t) * (P s - P t)‖ ≤ ‖1 - P t‖ * ‖P s - P t‖ := norm_mul_le _ _
          _ ≤ 1 * ‖P t - P s‖ := by rw [norm_sub_rev (P s) (P t)]; gcongr
          _ ≤ (4 / Δ) * ‖H t - H s‖ := by linarith
      calc
        ‖((P s - P t) * (1 - P t)) * ((1 - P t) * (P s - P t))‖
            ≤ ‖(P s - P t) * (1 - P t)‖ * ‖(1 - P t) * (P s - P t)‖ := norm_mul_le _ _
        _ ≤ ((4 / Δ) * ‖H t - H s‖) * ((4 / Δ) * ‖H t - H s‖) := by gcongr
        _ = (16 / Δ ^ 2) * ‖H t - H s‖ * ‖H t - H s‖ := by ring
    rw [norm_norm, slope_def_module, hPs0, sub_zero, real_smul_eq_complex_smul,
      norm_smul, Complex.norm_real, Real.norm_eq_abs]
    have hslopeH : ‖slope H s t‖ = |(t - s)⁻¹| * ‖H t - H s‖ := by
      rw [slope_def_module, real_smul_eq_complex_smul, norm_smul,
        Complex.norm_real, Real.norm_eq_abs]
    rw [hslopeH]
    calc
      |(t - s)⁻¹| * ‖P s * (P t - P s) * P s‖
          ≤ |(t - s)⁻¹| * ((16 / Δ ^ 2) * ‖H t - H s‖ * ‖H t - H s‖) := by gcongr
      _ = (16 / Δ ^ 2) * (|(t - s)⁻¹| * ‖H t - H s‖) * ‖H t - H s‖ := by ring
  have hcomb := ((hblock1.add hblock2).sub hblock3).add hblock4
  have hP_eq : ∀ t ∈ parameterInterval, P t - P s =
      (1 - P s) * P t + P t * (1 - P s) -
        (1 - P s) * P t * (1 - P s) + P s * (P t - P s) * P s := by
    intro t _
    simp only [sub_mul, mul_sub, one_mul, mul_one, mul_assoc, hPs_id]
    abel
  have hcomb' := hcomb.congr hP_eq (hP_eq s hs)
  have hfinal := hcomb'.add_const (P s)
  have hfinal' : HasDerivWithinAt P
      (-R * (1 - P s) * H' * P s - P s * H' * (1 - P s) * R) parameterInterval s := by
    refine (hfinal.congr (fun t _ => by simp) (by simp)).congr_deriv ?_
    simp only [add_zero, neg_mul, sub_eq_add_neg]; abel
  exact hfinal'

private lemma exp_diagonal (d : Configuration D L q → ℂ) :
    NormedSpace.exp (CStarMatrix.ofMatrix (Matrix.diagonal d)) =
      CStarMatrix.ofMatrix (Matrix.diagonal fun a => Complex.exp (d a)) := by
  let M : Operator D L q := CStarMatrix.ofMatrix (Matrix.diagonal d)
  have hpow : ∀ n : ℕ, M ^ n =
      CStarMatrix.ofMatrix (Matrix.diagonal fun a => (d a) ^ n) := by
    intro n
    induction n with
    | zero =>
      ext a b
      change (1 : Matrix _ _ ℂ) a b = Matrix.diagonal (fun _ => (1 : ℂ)) a b
      rw [Matrix.one_apply, Matrix.diagonal_apply]
    | succ n ih =>
      rw [pow_succ, ih]
      ext a b
      change (Matrix.diagonal (fun a => d a ^ n) * Matrix.diagonal d) a b =
        Matrix.diagonal (fun a => d a ^ (n + 1)) a b
      rw [Matrix.diagonal_mul_diagonal]
      simp [pow_succ]
  have hexp_eq : NormedSpace.exp M = ∑' n : ℕ, ((n.factorial : ℂ)⁻¹) • M ^ n := by
    rw [NormedSpace.exp_eq_tsum (𝕂 := ℂ)]
  change NormedSpace.exp M = _
  rw [hexp_eq]
  ext a b
  let Lmapℂ : Operator D L q →ₗ[ℂ] ℂ :=
    { toFun := fun X => X a b
      map_add' := fun _ _ => rfl
      map_smul' := fun _ _ => rfl }
  let Lmap : Operator D L q →L[ℂ] ℂ := LinearMap.toContinuousLinearMap Lmapℂ
  have hsum : Summable (fun n : ℕ => ((n.factorial : ℂ)⁻¹) • M ^ n) := by
    refine Summable.of_norm_bounded (g := fun n : ℕ => ‖M‖ ^ n / (n.factorial : ℝ))
      (Real.summable_pow_div_factorial ‖M‖) fun n => ?_
    rw [norm_smul, norm_inv, Complex.norm_natCast]
    calc
      (n.factorial : ℝ)⁻¹ * ‖M ^ n‖ ≤ (n.factorial : ℝ)⁻¹ * ‖M‖ ^ n := by
        gcongr
        cases n with
        | zero => simp only [pow_zero]; exact norm_proj_le_one (IsSelfAdjoint.one _) (one_mul 1)
        | succ n => exact norm_pow_le' M (Nat.succ_pos n)
      _ = ‖M‖ ^ n / (n.factorial : ℝ) := by rw [div_eq_inv_mul]
  have hmap := Lmap.map_tsum hsum
  change Lmap (∑' n : ℕ, ((n.factorial : ℂ)⁻¹) • M ^ n) =
    Matrix.diagonal (fun a => Complex.exp (d a)) a b
  rw [hmap]
  change (∑' n : ℕ, (((n.factorial : ℂ)⁻¹) • M ^ n) a b) =
    Matrix.diagonal (fun a => Complex.exp (d a)) a b
  have hent : ∀ n : ℕ, (((n.factorial : ℂ)⁻¹) • M ^ n) a b =
      if a = b then ((n.factorial : ℂ)⁻¹) • (d a) ^ n else 0 := by
    intro n
    rw [CStarMatrix.smul_apply, hpow n, CStarMatrix.ofMatrix_apply, Matrix.diagonal_apply]
    by_cases hab : a = b
    · simp [hab]
    · simp [hab]
  simp_rw [hent, Matrix.diagonal_apply]
  by_cases hab : a = b
  · subst hab
    simp only [↓reduceIte, Complex.exp_eq_exp_ℂ]
    rw [NormedSpace.exp_eq_tsum (𝕂 := ℂ)]
  · simp [hab]

lemma spectral_flow_integrable {Δ : ℝ} (hΔ : 0 < Δ) {H H' : Operator D L q}
    (hH_sa : IsSelfAdjoint H) :
    MeasureTheory.Integrable (fun t : ℝ => (filterW Δ t : ℂ) • evolve H t H') := by
  refine ((filterW_integrable hΔ).norm.const_mul ‖H'‖).mono' ?_
    (Filter.Eventually.of_forall fun t => ?_)
  · have h1 : MeasureTheory.AEStronglyMeasurable (fun t : ℝ => (filterW Δ t : ℂ)) MeasureTheory.volume :=
      (Complex.continuous_ofReal.measurable.comp (filterW_measurable hΔ)).aestronglyMeasurable
    have h2 : Continuous (fun t : ℝ => evolve H t H') :=
      continuous_iff_continuousAt.mpr fun t => (hasDerivAt_evolve H H' t).continuousAt
    exact h1.smul h2.aestronglyMeasurable
  · rw [norm_smul, Complex.norm_real, norm_evolve hH_sa, mul_comm]

lemma spectral_flow_generator_eq {Δ : ℝ} (hΔ : 0 < Δ) {H H' P : Operator D L q} {E : ℝ}
    {R : Operator D L q}
    (hH_sa : IsSelfAdjoint H) (hH'_sa : IsSelfAdjoint H')
    (hP_sa : IsSelfAdjoint P) (hP_id : P * P = P)
    (hHP : H * P = (E : ℂ) • P)
    (hpsd : (CStarMatrix.ofMatrix.symm (H - (E : ℂ) • 1 - (Δ : ℂ) • (1 - P))).PosSemidef)
    (hR_sa : IsSelfAdjoint R)
    (hRH : R * (H - (E : ℂ) • 1) * (1 - P) = 1 - P) :
    let K := ∫ t : ℝ, (filterW Δ t : ℂ) • evolve H t H'
    (-Complex.I) • (K * P - P * K) = - R * (1 - P) * H' * P - P * H' * (1 - P) * R := by
  intro K
  let H₀ := CStarMatrix.ofMatrix.symm H
  have hH₀ : H₀.IsHermitian := (isSelfAdjoint_iff_isHermitian H).mp hH_sa
  let U₀ : Matrix (Configuration D L q) (Configuration D L q) ℂ := (hH₀.eigenvectorUnitary : Matrix _ _ ℂ)
  let U : Operator D L q := CStarMatrix.ofMatrix U₀
  let lam : Configuration D L q → ℝ := hH₀.eigenvalues
  let Dmat : Operator D L q := CStarMatrix.ofMatrix (Matrix.diagonal fun a => (lam a : ℂ))
  have hU_unit := Unitary.mem_iff.mp hH₀.eigenvectorUnitary.prop
  have hUUstar : U * star U = 1 := congr_arg CStarMatrix.ofMatrix hU_unit.2
  have hUstarU : star U * U = 1 := congr_arg CStarMatrix.ofMatrix hU_unit.1
  have hH_diag : H = U * Dmat * star U := by
    have hspec := hH₀.spectral_theorem
    have hmat : H₀ = U₀ * Matrix.diagonal (fun a => (lam a : ℂ)) * U₀ᴴ := by
      simpa [U₀, lam, Matrix.star_eq_conjTranspose, Function.comp_def] using hspec
    exact congr_arg CStarMatrix.ofMatrix hmat
  have hD_eq : star U * H * U = Dmat := by
    rw [hH_diag]
    calc
      star U * (U * Dmat * star U) * U = (star U * U) * Dmat * (star U * U) := by simp only [mul_assoc]
      _ = Dmat := by rw [hUstarU, one_mul, mul_one]
  let Ptilde : Operator D L q := star U * P * U
  let Qtilde : Operator D L q := star U * (1 - P) * U
  let H'tilde : Operator D L q := star U * H' * U
  let Ktilde : Operator D L q := star U * K * U
  have hQ_eq : Qtilde = 1 - Ptilde := by
    simp only [Qtilde, Ptilde, mul_sub, sub_mul, mul_one, hUstarU]
  have hD_Ptilde : Dmat * Ptilde = (E : ℂ) • Ptilde := by
    calc
      Dmat * Ptilde = (star U * H * U) * (star U * P * U) := by rw [hD_eq]
      _ = star U * H * (U * star U) * P * U := by simp only [mul_assoc]
      _ = star U * (H * P) * U := by rw [hUUstar, mul_one]; simp only [mul_assoc]
      _ = star U * ((E : ℂ) • P) * U := by rw [hHP]
      _ = (E : ℂ) • Ptilde := by simp only [Ptilde, smul_mul_assoc, mul_smul_comm]
  have hPtilde_spec : ∀ b c, Ptilde b c ≠ 0 → lam b = E := by
    intro b c hbc
    have hent := congr_fun (congr_fun hD_Ptilde b) c
    have hLHS : (Dmat * Ptilde) b c = (lam b : ℂ) * Ptilde b c := by
      change (Matrix.diagonal (fun a => (lam a : ℂ)) * CStarMatrix.ofMatrix.symm Ptilde) b c = _
      rw [Matrix.diagonal_mul]; rfl
    rw [hLHS, CStarMatrix.smul_apply, smul_eq_mul] at hent
    have hsub : ((lam b : ℂ) - (E : ℂ)) * Ptilde b c = 0 := by linear_combination hent
    rcases mul_eq_zero.mp hsub with h0 | h0
    · exact_mod_cast sub_eq_zero.mp h0
    · exact absurd h0 hbc
  have hD_Qtilde_comm : Dmat * Qtilde = Qtilde * Dmat := by
    have hPH : P * H = (E : ℂ) • P := by
      have := congr_arg star hHP
      rw [star_mul, star_smul, hP_sa.star_eq, hH_sa.star_eq] at this
      simpa using this
    have hPtilde_D : Ptilde * Dmat = (E : ℂ) • Ptilde := by
      calc
        Ptilde * Dmat = (star U * P * U) * (star U * H * U) := by rw [hD_eq]
        _ = star U * P * (U * star U) * H * U := by simp only [mul_assoc]
        _ = star U * (P * H) * U := by rw [hUUstar, mul_one]; simp only [mul_assoc]
        _ = star U * ((E : ℂ) • P) * U := by rw [hPH]
        _ = (E : ℂ) • Ptilde := by simp only [Ptilde, smul_mul_assoc, mul_smul_comm]
    rw [hQ_eq, mul_sub, sub_mul, mul_one, one_mul, hD_Ptilde, hPtilde_D]
  have hQtilde_diag : ∀ a b, Qtilde a b ≠ 0 → lam a = lam b := by
    intro a b hab
    have hent := congr_fun (congr_fun hD_Qtilde_comm a) b
    have hL : (Dmat * Qtilde) a b = (lam a : ℂ) * Qtilde a b := by
      change (Matrix.diagonal (fun i => (lam i : ℂ)) * CStarMatrix.ofMatrix.symm Qtilde) a b = _
      rw [Matrix.diagonal_mul]; rfl
    have hR : (Qtilde * Dmat) a b = Qtilde a b * (lam b : ℂ) := by
      change (CStarMatrix.ofMatrix.symm Qtilde * Matrix.diagonal (fun i => (lam i : ℂ))) a b = _
      rw [Matrix.mul_diagonal]; rfl
    rw [hL, hR] at hent
    have hsub : ((lam a : ℂ) - (lam b : ℂ)) * Qtilde a b = 0 := by linear_combination hent
    rcases mul_eq_zero.mp hsub with h0 | h0
    · exact_mod_cast sub_eq_zero.mp h0
    · exact absurd h0 hab
  have hQtilde_sa : IsSelfAdjoint Qtilde := by
    rw [IsSelfAdjoint]
    simp only [Qtilde, star_mul, star_sub, star_one, star_star, hP_sa.star_eq, mul_assoc]
  have hQtilde_id : Qtilde * Qtilde = Qtilde := by
    have hQ_id : (1 - P) * (1 - P) = 1 - P := by
      simp only [sub_mul, mul_sub, one_mul, mul_one, hP_id]; abel
    calc
      Qtilde * Qtilde = star U * (1 - P) * (U * star U) * (1 - P) * U := by
        simp only [Qtilde, mul_assoc]
      _ = star U * ((1 - P) * (1 - P)) * U := by rw [hUUstar, mul_one]; simp only [mul_assoc]
      _ = Qtilde := by rw [hQ_id]
  have hQtilde_spec : ∀ a b, Qtilde a b ≠ 0 → E + Δ ≤ lam a := by
    intro a b hab
    by_contra hlt
    push Not at hlt
    let v : Configuration D L q → ℂ := (CStarMatrix.ofMatrix.symm Qtilde) *ᵥ Pi.single a 1
    have hva : v b ≠ 0 := by
      have hba : Qtilde b a ≠ 0 := by
        intro h0
        have := congr_arg star h0
        rw [← CStarMatrix.star_apply, hQtilde_sa.star_eq, star_zero] at this
        exact hab this
      simpa [v, Matrix.mulVec_single] using hba
    have hv_pos : 0 < ∑ i, ‖v i‖ ^ 2 := by
      have h1 : 0 < ‖v b‖ ^ 2 := sq_pos_of_pos (norm_pos_iff.mpr hva)
      have h2 : ‖v b‖ ^ 2 ≤ ∑ i, ‖v i‖ ^ 2 :=
        Finset.single_le_sum (f := fun i => ‖v i‖ ^ 2) (fun _ _ => sq_nonneg _) (Finset.mem_univ b)
      linarith
    have hpsd_tilde : (CStarMatrix.ofMatrix.symm (Dmat - (E : ℂ) • 1 - (Δ : ℂ) • Qtilde)).PosSemidef := by
      have hconj_eq : CStarMatrix.ofMatrix.symm (Dmat - (E : ℂ) • 1 - (Δ : ℂ) • Qtilde) =
          U₀ᴴ * CStarMatrix.ofMatrix.symm (H - (E : ℂ) • 1 - (Δ : ℂ) • (1 - P)) * U₀ := by
        have h1 : Dmat - (E : ℂ) • 1 - (Δ : ℂ) • Qtilde =
            star U * (H - (E : ℂ) • 1 - (Δ : ℂ) • (1 - P)) * U := by
          rw [← hD_eq]
          simp only [Qtilde, mul_sub, sub_mul, mul_smul_comm, smul_mul_assoc, mul_one, hUstarU]
        exact congr_arg CStarMatrix.ofMatrix.symm h1
      rw [hconj_eq]
      exact hpsd.conjTranspose_mul_mul_same U₀
    have hre := hpsd_tilde.re_dotProduct_nonneg v
    have hQv : CStarMatrix.ofMatrix.symm Qtilde *ᵥ v = v := by
      simp only [v, Matrix.mulVec_mulVec]
      rw [show CStarMatrix.ofMatrix.symm Qtilde * CStarMatrix.ofMatrix.symm Qtilde =
        CStarMatrix.ofMatrix.symm Qtilde from congr_arg CStarMatrix.ofMatrix.symm hQtilde_id]
    have hDv : CStarMatrix.ofMatrix.symm Dmat *ᵥ v = (lam a : ℂ) • v := by
      simp only [v, Matrix.mulVec_mulVec]
      rw [show CStarMatrix.ofMatrix.symm Dmat * CStarMatrix.ofMatrix.symm Qtilde =
        CStarMatrix.ofMatrix.symm Qtilde * CStarMatrix.ofMatrix.symm Dmat from
        congr_arg CStarMatrix.ofMatrix.symm hD_Qtilde_comm]
      rw [← Matrix.mulVec_mulVec]
      have hde : CStarMatrix.ofMatrix.symm Dmat *ᵥ Pi.single a (1 : ℂ) = (lam a : ℂ) • Pi.single a 1 := by
        ext i
        change (Matrix.diagonal (fun k => (lam k : ℂ)) *ᵥ Pi.single a 1) i = _
        rw [Matrix.mulVec_diagonal]
        by_cases hi : i = a <;> simp [hi]
      rw [hde, Matrix.mulVec_smul]
    have hdot_v := re_star_dotProduct_self v
    have hvec : CStarMatrix.ofMatrix.symm (Dmat - (E : ℂ) • 1 - (Δ : ℂ) • Qtilde) *ᵥ v =
        ((lam a - E - Δ : ℝ) : ℂ) • v := by
      have hmat : CStarMatrix.ofMatrix.symm (Dmat - (E : ℂ) • 1 - (Δ : ℂ) • Qtilde) =
          CStarMatrix.ofMatrix.symm Dmat - (E : ℂ) • (1 : Matrix _ _ ℂ) -
            (Δ : ℂ) • CStarMatrix.ofMatrix.symm Qtilde := by ext i j; rfl
      rw [hmat, Matrix.sub_mulVec, Matrix.sub_mulVec, hDv, Matrix.smul_mulVec, Matrix.one_mulVec,
        Matrix.smul_mulVec, hQv]
      ext i; simp; push_cast; ring
    change 0 ≤ (star v ⬝ᵥ (CStarMatrix.ofMatrix.symm (Dmat - (E : ℂ) • 1 - (Δ : ℂ) • Qtilde) *ᵥ v)).re at hre
    rw [hvec, dotProduct_smul, smul_eq_mul, Complex.mul_re] at hre
    simp [hdot_v] at hre
    nlinarith
  have hKtilde_entry : ∀ b₁ b₂,
      Ktilde b₁ b₂ =
        (∫ t : ℝ, (filterW Δ t : ℂ) *
          Complex.exp (Complex.I * ((lam b₁ - lam b₂ : ℝ) : ℂ) * (t : ℂ))) * H'tilde b₁ b₂ := by
    intro b₁ b₂
    let Lmapℂ : Operator D L q →ₗ[ℂ] ℂ :=
      { toFun := fun M => (star U * M * U) b₁ b₂
        map_add' := fun M₁ M₂ => by simp [mul_add, add_mul]
        map_smul' := fun c M => by
          change (star U * (c • M) * U) b₁ b₂ = c • (star U * M * U) b₁ b₂
          rw [mul_smul_comm, smul_mul_assoc]; rfl }
    let Lmap : Operator D L q →L[ℝ] ℂ := (LinearMap.toContinuousLinearMap Lmapℂ).restrictScalars ℝ
    have hcomm := Lmap.integral_comp_comm (spectral_flow_integrable hΔ hH_sa (H' := H'))
    have hK_eq : Ktilde b₁ b₂ = Lmap K := rfl
    rw [hK_eq, ← hcomm]
    have hterm : ∀ t : ℝ, Lmap ((filterW Δ t : ℂ) • evolve H t H') =
        ((filterW Δ t : ℂ) * Complex.exp (Complex.I * ((lam b₁ - lam b₂ : ℝ) : ℂ) * (t : ℂ))) *
          H'tilde b₁ b₂ := by
      intro t
      have hexp_conj : ∀ s : ℝ, star U * NormedSpace.exp ((Complex.I * (s : ℂ)) • H) * U =
          CStarMatrix.ofMatrix (Matrix.diagonal fun a => Complex.exp (Complex.I * (s : ℂ) * (lam a : ℂ))) := by
        intro s
        let φ : Operator D L q →ₐ[ℂ] Operator D L q :=
          { toFun := fun M => star U * M * U
            map_one' := by simp [hUstarU]
            map_mul' := fun M₁ M₂ => by
              calc
                star U * (M₁ * M₂) * U = star U * M₁ * (U * star U) * M₂ * U := by
                  rw [hUUstar, mul_one]; simp only [mul_assoc]
                _ = (star U * M₁ * U) * (star U * M₂ * U) := by simp only [mul_assoc]
            map_zero' := by simp
            map_add' := fun M₁ M₂ => by simp [mul_add, add_mul]
            commutes' := fun c => by
              rw [Algebra.algebraMap_eq_smul_one, mul_smul_comm, smul_mul_assoc, mul_one, hUstarU] }
        have hcont_φ : Continuous φ :=
          (continuous_mul_op_right U).comp (continuous_mul_op_left (star U))
        have hmap := NormedSpace.map_exp (f := φ.restrictScalars ℚ) hcont_φ ((Complex.I * (s : ℂ)) • H)
        change (φ.restrictScalars ℚ) (NormedSpace.exp ((Complex.I * (s : ℂ)) • H)) = _
        rw [hmap]
        have harg : φ ((Complex.I * (s : ℂ)) • H) =
            CStarMatrix.ofMatrix (Matrix.diagonal fun a => Complex.I * (s : ℂ) * (lam a : ℂ)) := by
          change star U * ((Complex.I * (s : ℂ)) • H) * U = _
          rw [mul_smul_comm, smul_mul_assoc, hD_eq]
          ext i j
          simp only [CStarMatrix.smul_apply, Dmat, CStarMatrix.ofMatrix_apply, Matrix.diagonal_apply,
            smul_eq_mul]
          by_cases hij : i = j <;> simp [hij]
        change NormedSpace.exp (φ ((Complex.I * (s : ℂ)) • H)) = _
        rw [harg, exp_diagonal]
      have hev_conj : star U * evolve H t H' * U =
          CStarMatrix.ofMatrix (Matrix.diagonal fun a => Complex.exp (Complex.I * (t : ℂ) * (lam a : ℂ))) *
            H'tilde *
          CStarMatrix.ofMatrix (Matrix.diagonal fun a => Complex.exp (Complex.I * ((-t : ℝ) : ℂ) * (lam a : ℂ))) := by
        have hneg : (-(Complex.I * (t : ℂ))) • H = (Complex.I * ((-t : ℝ) : ℂ)) • H := by
          congr 1; push_cast; ring
        set E₁ := NormedSpace.exp ((Complex.I * (t : ℂ)) • H)
        set E₂ := NormedSpace.exp ((Complex.I * ((-t : ℝ) : ℂ)) • H)
        have h1 : star U * evolve H t H' * U = (star U * E₁ * U) * (star U * H' * U) * (star U * E₂ * U) := by
          unfold evolve
          rw [hneg]
          calc
            star U * (E₁ * H' * E₂) * U
                = star U * E₁ * (U * star U) * H' * (U * star U) * E₂ * U := by
                  rw [hUUstar, mul_one, mul_one]; simp only [mul_assoc]
            _ = (star U * E₁ * U) * (star U * H' * U) * (star U * E₂ * U) := by simp only [mul_assoc]
        rw [h1, hexp_conj t, hexp_conj (-t)]
      change (star U * ((filterW Δ t : ℂ) • evolve H t H') * U) b₁ b₂ = _
      rw [mul_smul_comm, smul_mul_assoc, CStarMatrix.smul_apply, smul_eq_mul, hev_conj]
      change (filterW Δ t : ℂ) *
        ((Matrix.diagonal (fun a => Complex.exp (Complex.I * (t : ℂ) * (lam a : ℂ))) *
          CStarMatrix.ofMatrix.symm H'tilde) *
          Matrix.diagonal (fun a => Complex.exp (Complex.I * ((-t : ℝ) : ℂ) * (lam a : ℂ)))) b₁ b₂ = _
      rw [Matrix.mul_diagonal, Matrix.diagonal_mul]
      have hexp_mul : Complex.exp (Complex.I * (t : ℂ) * (lam b₁ : ℂ)) *
          Complex.exp (Complex.I * ((-t : ℝ) : ℂ) * (lam b₂ : ℂ)) =
          Complex.exp (Complex.I * ((lam b₁ - lam b₂ : ℝ) : ℂ) * (t : ℂ)) := by
        rw [← Complex.exp_add]
        congr 1; push_cast; ring
      calc
        (filterW Δ t : ℂ) * (Complex.exp (Complex.I * ↑t * ↑(lam b₁)) * H'tilde b₁ b₂ *
            Complex.exp (Complex.I * ↑(-t) * ↑(lam b₂)))
            = (filterW Δ t : ℂ) * (Complex.exp (Complex.I * ↑t * ↑(lam b₁)) *
                Complex.exp (Complex.I * ↑(-t) * ↑(lam b₂))) * H'tilde b₁ b₂ := by ring
        _ = (filterW Δ t : ℂ) * Complex.exp (Complex.I * ((lam b₁ - lam b₂ : ℝ) : ℂ) * (t : ℂ)) *
              H'tilde b₁ b₂ := by rw [hexp_mul]
    simp_rw [hterm]
    exact MeasureTheory.integral_mul_const _ _
  have hdiag_eq : (Dmat - (E : ℂ) • 1) * ((-Complex.I) • (Qtilde * Ktilde * Ptilde)) =
      - Qtilde * H'tilde * Ptilde := by
    ext a c
    have hLHS : ((Dmat - (E : ℂ) • 1) * ((-Complex.I) • (Qtilde * Ktilde * Ptilde))) a c =
        ((lam a - E : ℝ) : ℂ) * (-Complex.I) * ∑ b₁, ∑ b₂, Qtilde a b₁ * Ktilde b₁ b₂ * Ptilde b₂ c := by
      have hDmE : CStarMatrix.ofMatrix.symm (Dmat - (E : ℂ) • 1) =
          Matrix.diagonal fun i => ((lam i - E : ℝ) : ℂ) := by
        ext i j
        change (Matrix.diagonal (fun k => (lam k : ℂ)) i j) - (E : ℂ) * (1 : Matrix _ _ ℂ) i j =
          Matrix.diagonal (fun k => ((lam k - E : ℝ) : ℂ)) i j
        by_cases hij : i = j
        · subst hij; simp
        · simp [hij]
      have hmul_eq : ((Dmat - (E : ℂ) • 1) * ((-Complex.I) • (Qtilde * Ktilde * Ptilde))) a c =
          ((CStarMatrix.ofMatrix.symm (Dmat - (E : ℂ) • 1) :
              Matrix (Configuration D L q) (Configuration D L q) ℂ) *
            (CStarMatrix.ofMatrix.symm ((-Complex.I) • (Qtilde * Ktilde * Ptilde)) :
              Matrix (Configuration D L q) (Configuration D L q) ℂ)) a c := rfl
      rw [hmul_eq, hDmE, Matrix.diagonal_mul]
      change ((lam a - E : ℝ) : ℂ) * ((-Complex.I) *
        ∑ b₂, (∑ b₁, Qtilde a b₁ * Ktilde b₁ b₂) * Ptilde b₂ c) = _
      simp_rw [Finset.sum_mul]
      rw [Finset.sum_comm]
      ring
    have hRHS : (- Qtilde * H'tilde * Ptilde) a c =
        - ∑ b₁, ∑ b₂, Qtilde a b₁ * H'tilde b₁ b₂ * Ptilde b₂ c := by
      rw [neg_mul, neg_mul, CStarMatrix.neg_apply]
      congr 1
      change ∑ b₂, (∑ b₁, Qtilde a b₁ * H'tilde b₁ b₂) * Ptilde b₂ c = _
      simp_rw [Finset.sum_mul]
      rw [Finset.sum_comm]
    rw [hLHS, hRHS, Finset.mul_sum, ← Finset.sum_neg_distrib]
    refine Finset.sum_congr rfl fun b₁ _ => ?_
    rw [Finset.mul_sum, ← Finset.sum_neg_distrib]
    refine Finset.sum_congr rfl fun b₂ _ => ?_
    by_cases hQ0 : Qtilde a b₁ = 0
    · simp [hQ0]
    by_cases hP0 : Ptilde b₂ c = 0
    · simp [hP0]
    have hlam_eq : lam a = lam b₁ := hQtilde_diag a b₁ hQ0
    have hlam_ge : E + Δ ≤ lam a := hQtilde_spec a b₁ hQ0
    have hlam_b2 : lam b₂ = E := hPtilde_spec b₂ c hP0
    have hω_ge : Δ ≤ |lam b₁ - lam b₂| := by
      rw [← hlam_eq, hlam_b2, abs_of_nonneg (by linarith)]
      linarith
    rw [hKtilde_entry b₁ b₂, filterW_fourier_eq hΔ hω_ge, ← hlam_eq, hlam_b2]
    have hne : ((lam a - E : ℝ) : ℂ) ≠ 0 := by
      have : lam a - E ≠ 0 := by linarith
      exact_mod_cast this
    field_simp [hne]
    ring_nf
    simp
  have hback : (H - (E : ℂ) • 1) * ((-Complex.I) • ((1 - P) * K * P)) = - (1 - P) * H' * P := by
    have hconj := congr_arg (fun M => U * M * star U) hdiag_eq
    have h1 : U * (Dmat - (E : ℂ) • 1) * star U = H - (E : ℂ) • 1 := by
      rw [hH_diag]; simp only [mul_sub, sub_mul, mul_smul_comm, smul_mul_assoc, mul_one, hUUstar]
    have h2 : U * (Qtilde * Ktilde * Ptilde) * star U = (1 - P) * K * P := by
      calc
        U * (Qtilde * Ktilde * Ptilde) * star U
            = (U * star U) * (1 - P) * (U * star U) * K * (U * star U) * P * (U * star U) := by
              simp only [Qtilde, Ktilde, Ptilde, mul_assoc]
        _ = (1 - P) * K * P := by rw [hUUstar]; simp only [one_mul, mul_one]
    have hL : U * ((Dmat - (E : ℂ) • 1) * ((-Complex.I) • (Qtilde * Ktilde * Ptilde))) * star U =
        (H - (E : ℂ) • 1) * ((-Complex.I) • ((1 - P) * K * P)) := by
      rw [mul_smul_comm, mul_smul_comm, smul_mul_assoc, mul_smul_comm]
      apply congr_arg ((-Complex.I) • ·)
      calc
        U * ((Dmat - (E : ℂ) • 1) * (Qtilde * Ktilde * Ptilde)) * star U
            = U * (Dmat - (E : ℂ) • 1) * (star U * U) * (Qtilde * Ktilde * Ptilde) * star U := by
              rw [hUstarU, mul_one]; simp only [mul_assoc]
        _ = (U * (Dmat - (E : ℂ) • 1) * star U) * (U * (Qtilde * Ktilde * Ptilde) * star U) := by
              simp only [mul_assoc]
        _ = (H - (E : ℂ) • 1) * ((1 - P) * K * P) := by rw [h1, h2]
    have hR : U * (- Qtilde * H'tilde * Ptilde) * star U = - (1 - P) * H' * P := by
      simp only [neg_mul, mul_neg]
      apply congr_arg Neg.neg
      calc
        U * (Qtilde * H'tilde * Ptilde) * star U
            = (U * star U) * (1 - P) * (U * star U) * H' * (U * star U) * P * (U * star U) := by
              simp only [Qtilde, H'tilde, Ptilde, mul_assoc]
        _ = (1 - P) * H' * P := by rw [hUUstar]; simp only [one_mul, mul_one]
    exact hL.symm.trans (hconj.trans hR)
  have hpart1 : (-Complex.I) • ((1 - P) * K * P) = - R * (1 - P) * H' * P := by
    have hQ_id : (1 - P) * (1 - P) = 1 - P := by
      simp only [sub_mul, mul_sub, one_mul, mul_one, hP_id]; abel
    calc
      (-Complex.I) • ((1 - P) * K * P)
          = (1 - P) * ((-Complex.I) • ((1 - P) * K * P)) := by
            rw [mul_smul_comm]
            apply congr_arg ((-Complex.I) • ·)
            rw [← mul_assoc (1 - P), ← mul_assoc (1 - P), hQ_id]
      _ = (R * (H - (E : ℂ) • 1) * (1 - P)) * ((-Complex.I) • ((1 - P) * K * P)) := by rw [hRH]
      _ = R * ((H - (E : ℂ) • 1) * ((-Complex.I) • ((1 - P) * K * P))) := by
            rw [mul_smul_comm, mul_smul_comm, mul_smul_comm]
            apply congr_arg ((-Complex.I) • ·)
            calc
              R * (H - (E : ℂ) • 1) * (1 - P) * ((1 - P) * K * P)
                  = R * (H - (E : ℂ) • 1) * ((1 - P) * (1 - P)) * K * P := by simp only [mul_assoc]
              _ = R * (H - (E : ℂ) • 1) * (1 - P) * K * P := by rw [hQ_id]
              _ = R * ((H - (E : ℂ) • 1) * ((1 - P) * K * P)) := by simp only [mul_assoc]
      _ = R * (- (1 - P) * H' * P) := by rw [hback]
      _ = - R * (1 - P) * H' * P := by simp only [neg_mul, mul_neg, mul_assoc]
  have hK_sa : IsSelfAdjoint K := by
    rw [IsSelfAdjoint]
    let starLin : Operator D L q →ₗ[ℝ] Operator D L q :=
      { toFun := star
        map_add' := star_add
        map_smul' := fun r M => by
          change star (r • M) = r • star M
          rw [real_smul_eq_complex_smul, real_smul_eq_complex_smul, star_smul, Complex.star_def,
            Complex.conj_ofReal] }
    let starCLM : Operator D L q →L[ℝ] Operator D L q :=
      { toLinearMap := starLin
        cont := continuous_star }
    have hcomm := starCLM.integral_comp_comm (spectral_flow_integrable hΔ hH_sa (H' := H'))
    change starCLM K = K
    rw [← hcomm]
    refine MeasureTheory.integral_congr_ae (Filter.Eventually.of_forall fun t => ?_)
    change star ((filterW Δ t : ℂ) • evolve H t H') = (filterW Δ t : ℂ) • evolve H t H'
    rw [star_smul, Complex.star_def, Complex.conj_ofReal, (isSelfAdjoint_evolve hH_sa hH'_sa t).star_eq]
  have hpart2 : (-Complex.I) • (-(P * K * (1 - P))) = - P * H' * (1 - P) * R := by
    have hstar := congr_arg star hpart1
    simp only [star_smul, star_neg, star_mul, star_sub, star_one, Complex.star_def, Complex.conj_I,
      neg_neg, hK_sa.star_eq, hP_sa.star_eq, hR_sa.star_eq, hH'_sa.star_eq, mul_neg, neg_mul,
      mul_assoc] at hstar
    rw [smul_neg, neg_smul, neg_neg]
    simp only [neg_mul, mul_assoc]
    exact hstar
  have hsum : (-Complex.I) • ((1 - P) * K * P) + (-Complex.I) • (-(P * K * (1 - P))) =
      (-Complex.I) • (K * P - P * K) := by
    rw [← smul_add]
    apply congr_arg ((-Complex.I) • ·)
    simp only [sub_mul, mul_sub, one_mul, mul_one, mul_assoc]
    abel
  rw [← hsum, hpart1, hpart2]
  simp only [neg_mul, sub_eq_add_neg]

end SpectralGenerator

section UnitaryODE

private def picardIter (K : ℝ → Operator D L q) : ℕ → ℝ → Operator D L q
  | 0, _ => 1
  | n + 1, s => 1 + ∫ u in (0 : ℝ)..s, (-Complex.I) • (K u * picardIter K n u)

lemma exists_unitary_spectral_flow
    {K P : ℝ → Operator D L q}
    (hK_cont : ContinuousOn K parameterInterval)
    (hK_sa : ∀ s ∈ parameterInterval, IsSelfAdjoint (K s))
    (hP_deriv : ∀ s ∈ parameterInterval,
      HasDerivWithinAt P ((-Complex.I) • (K s * P s - P s * K s)) parameterInterval s) :
    ∃ U : ℝ → Operator D L q,
      U 0 = 1 ∧
      ∀ s ∈ parameterInterval,
        U s ∈ unitary (Operator D L q) ∧
        HasDerivWithinAt U ((-Complex.I) • (K s * U s)) parameterInterval s ∧
        P s = U s * P 0 * star (U s) := by
  obtain ⟨M₀, hM₀⟩ := isCompact_Icc.exists_bound_of_continuousOn hK_cont
  let M : ℝ := max M₀ 1
  have hM_pos : 0 < M := lt_of_lt_of_le zero_lt_one (le_max_right _ _)
  have hK_bound : ∀ s ∈ parameterInterval, ‖K s‖ ≤ M := fun s hs =>
    le_trans (hM₀ s hs) (le_max_left _ _)
  have hpicard_cont : ∀ n, ContinuousOn (picardIter K n) parameterInterval := by
    intro n
    induction n with
    | zero => exact continuousOn_const
    | succ n ih =>
      refine continuousOn_const.add ?_
      have hprod : ContinuousOn (fun u => (-Complex.I) • (K u * picardIter K n u)) parameterInterval :=
        (hK_cont.mul ih).const_smul (-Complex.I)
      intro s hs
      have hint : ∀ x ∈ parameterInterval,
          IntervalIntegrable (fun u => (-Complex.I) • (K u * picardIter K n u)) MeasureTheory.volume 0 x := by
        intro x hx
        refine (hprod.mono ?_).intervalIntegrable
        rw [Set.uIcc_of_le hx.1]
        exact Set.Icc_subset_Icc_right hx.2
      obtain ⟨B, hB⟩ := isCompact_Icc.exists_bound_of_continuousOn hprod
      rw [Metric.continuousWithinAt_iff]
      intro ε hε
      let B' : ℝ := max B 1
      have hB'_pos : 0 < B' := lt_of_lt_of_le zero_lt_one (le_max_right _ _)
      refine ⟨ε / B', by positivity, fun t ht htd => ?_⟩
      rw [dist_eq_norm]
      have hsub : (∫ u in (0 : ℝ)..t, (-Complex.I) • (K u * picardIter K n u)) -
          (∫ u in (0 : ℝ)..s, (-Complex.I) • (K u * picardIter K n u)) =
          ∫ u in s..t, (-Complex.I) • (K u * picardIter K n u) := by
        have hst : IntervalIntegrable (fun u => (-Complex.I) • (K u * picardIter K n u))
            MeasureTheory.volume s t :=
          (hprod.mono (Set.uIcc_subset_Icc hs ht)).intervalIntegrable
        exact (eq_sub_of_add_eq' (intervalIntegral.integral_add_adjacent_intervals (hint s hs) hst)).symm
      rw [hsub]
      have hnorm_le : ‖∫ u in s..t, (-Complex.I) • (K u * picardIter K n u)‖ ≤ B' * |t - s| := by
        refine intervalIntegral.norm_integral_le_of_norm_le_const fun u hu => ?_
        have huI : u ∈ parameterInterval := Set.uIcc_subset_Icc hs ht (Set.uIoc_subset_uIcc hu)
        exact le_trans (hB u huI) (le_max_left _ _)
      have hts : |t - s| < ε / B' := by simpa [Real.dist_eq] using htd
      calc
        ‖∫ u in s..t, (-Complex.I) • (K u * picardIter K n u)‖ ≤ B' * |t - s| := hnorm_le
        _ < B' * (ε / B') := mul_lt_mul_of_pos_left hts hB'_pos
        _ = ε := mul_div_cancel₀ ε hB'_pos.ne'
  have hpicard_diff : ∀ n (s : ℝ), s ∈ parameterInterval →
      ‖picardIter K (n + 1) s - picardIter K n s‖ ≤ M ^ (n + 1) * s ^ (n + 1) / ((n + 1).factorial : ℝ) := by
    intro n
    induction n with
    | zero =>
      intro s hs
      simp only [picardIter, add_sub_cancel_left]
      have hnorm : ‖∫ u in (0 : ℝ)..s, (-Complex.I) • (K u * 1)‖ ≤ M * |s - 0| := by
        refine intervalIntegral.norm_integral_le_of_norm_le_const fun u hu => ?_
        rw [Set.uIoc_of_le hs.1] at hu
        have huI : u ∈ parameterInterval := ⟨hu.1.le, le_trans hu.2 hs.2⟩
        rw [mul_one, norm_smul, norm_neg, Complex.norm_I, one_mul]
        exact hK_bound u huI
      rw [sub_zero, abs_of_nonneg hs.1] at hnorm
      simpa using hnorm
    | succ n ih =>
      intro s hs
      have hstep : picardIter K (n + 2) s - picardIter K (n + 1) s =
          ∫ u in (0 : ℝ)..s, (-Complex.I) • (K u * (picardIter K (n + 1) u - picardIter K n u)) := by
        change (1 + ∫ u in (0 : ℝ)..s, (-Complex.I) • (K u * picardIter K (n + 1) u)) -
          (1 + ∫ u in (0 : ℝ)..s, (-Complex.I) • (K u * picardIter K n u)) = _
        have hint1 : IntervalIntegrable (fun u => (-Complex.I) • (K u * picardIter K (n + 1) u))
            MeasureTheory.volume 0 s :=
          (((hK_cont.mul (hpicard_cont (n + 1))).const_smul (-Complex.I)).mono
            (by rw [Set.uIcc_of_le hs.1]; exact Set.Icc_subset_Icc_right hs.2)).intervalIntegrable
        have hint0 : IntervalIntegrable (fun u => (-Complex.I) • (K u * picardIter K n u))
            MeasureTheory.volume 0 s :=
          (((hK_cont.mul (hpicard_cont n)).const_smul (-Complex.I)).mono
            (by rw [Set.uIcc_of_le hs.1]; exact Set.Icc_subset_Icc_right hs.2)).intervalIntegrable
        rw [add_sub_add_left_eq_sub, ← intervalIntegral.integral_sub hint1 hint0]
        refine intervalIntegral.integral_congr fun u _ => ?_
        rw [mul_sub, smul_sub]
      rw [hstep]
      have hint_diff : IntervalIntegrable (fun u => ‖(-Complex.I) • (K u * (picardIter K (n + 1) u - picardIter K n u))‖)
          MeasureTheory.volume 0 s :=
        ((((hK_cont.mul ((hpicard_cont (n + 1)).sub (hpicard_cont n))).const_smul (-Complex.I)).norm).mono
          (by rw [Set.uIcc_of_le hs.1]; exact Set.Icc_subset_Icc_right hs.2)).intervalIntegrable
      have hint_pow : IntervalIntegrable (fun u : ℝ => M ^ (n + 2) * u ^ (n + 1) / ((n + 1).factorial : ℝ))
          MeasureTheory.volume 0 s :=
        ((continuous_const.mul (continuous_pow (n + 1))).div_const _).intervalIntegrable 0 s
      calc
        ‖∫ u in (0 : ℝ)..s, (-Complex.I) • (K u * (picardIter K (n + 1) u - picardIter K n u))‖
            ≤ ∫ u in (0 : ℝ)..s, ‖(-Complex.I) • (K u * (picardIter K (n + 1) u - picardIter K n u))‖ :=
              intervalIntegral.norm_integral_le_integral_norm hs.1
        _ ≤ ∫ u in (0 : ℝ)..s, M ^ (n + 2) * u ^ (n + 1) / ((n + 1).factorial : ℝ) := by
              refine intervalIntegral.integral_mono_on hs.1 hint_diff hint_pow fun u hu => ?_
              have huI : u ∈ parameterInterval := ⟨hu.1, le_trans hu.2 hs.2⟩
              rw [norm_smul, norm_neg, Complex.norm_I, one_mul]
              calc
                ‖K u * (picardIter K (n + 1) u - picardIter K n u)‖
                    ≤ ‖K u‖ * ‖picardIter K (n + 1) u - picardIter K n u‖ := norm_mul_le _ _
                _ ≤ M * (M ^ (n + 1) * u ^ (n + 1) / ((n + 1).factorial : ℝ)) := by
                      gcongr
                      · exact hK_bound u huI
                      · exact ih u huI
                _ = M ^ (n + 2) * u ^ (n + 1) / ((n + 1).factorial : ℝ) := by
                      rw [pow_succ']; ring
        _ = M ^ (n + 2) * s ^ (n + 2) / ((n + 2).factorial : ℝ) := by
              simp_rw [mul_div_assoc, intervalIntegral.integral_const_mul, div_eq_mul_inv,
                intervalIntegral.integral_mul_const]
              rw [integral_pow]
              have hfac : ((n + 2).factorial : ℝ) = ((n + 2 : ℕ) : ℝ) * ((n + 1).factorial : ℝ) := by
                rw [Nat.factorial_succ]; push_cast; ring
              have hn2 : ((n + 2 : ℕ) : ℝ) ≠ 0 := by positivity
              have hnf : ((n + 1).factorial : ℝ) ≠ 0 := by positivity
              rw [hfac, zero_pow (Nat.succ_ne_zero _), sub_zero]
              push_cast at hn2 hnf ⊢
              field_simp [hn2, hnf]
              ring
  let diff : ℕ → ℝ → Operator D L q := fun n s => picardIter K (n + 1) s - picardIter K n s
  let U : ℝ → Operator D L q := fun s => 1 + ∑' n : ℕ, diff n s
  have hsum_bound : ∀ n (s : ℝ), s ∈ parameterInterval → ‖diff n s‖ ≤ M ^ (n + 1) / ((n + 1).factorial : ℝ) := by
    intro n s hs
    have h1 := hpicard_diff n s hs
    have hspow : s ^ (n + 1) ≤ 1 := pow_le_one₀ hs.1 hs.2
    calc
      ‖diff n s‖ ≤ M ^ (n + 1) * s ^ (n + 1) / ((n + 1).factorial : ℝ) := h1
      _ ≤ M ^ (n + 1) * 1 / ((n + 1).factorial : ℝ) := by gcongr
      _ = M ^ (n + 1) / ((n + 1).factorial : ℝ) := by ring
  have hsummable_bound : Summable (fun n : ℕ => M ^ (n + 1) / ((n + 1).factorial : ℝ)) :=
    (Real.summable_pow_div_factorial M).comp_injective Nat.succ_injective
  have htend_unif : TendstoUniformlyOn (fun N s => picardIter K N s) U Filter.atTop parameterInterval := by
    have hsum_unif := tendstoUniformlyOn_tsum_nat hsummable_bound hsum_bound
    have hshift : TendstoUniformlyOn (fun N s => 1 + ∑ n ∈ Finset.range N, diff n s) U
        Filter.atTop parameterInterval := by
      rw [Metric.tendstoUniformlyOn_iff] at hsum_unif ⊢
      intro ε hε
      filter_upwards [hsum_unif ε hε] with N hN s hs
      simpa [U, dist_eq_norm] using hN s hs
    refine hshift.congr ?_
    filter_upwards with N s _
    dsimp only
    induction N with
    | zero => simp [picardIter]
    | succ N ih =>
      rw [Finset.sum_range_succ, ← add_assoc, ih]
      simp [diff]
  have hU_cont : ContinuousOn U parameterInterval :=
    htend_unif.continuousOn (Filter.Eventually.of_forall hpicard_cont).frequently
  have hU0 : U 0 = 1 := by
    have h0 : ∀ n, diff n 0 = 0 := by
      intro n
      have h := hpicard_diff n 0 ⟨le_rfl, zero_le_one⟩
      simp only [zero_pow (Nat.succ_ne_zero n), mul_zero, zero_div] at h
      exact norm_le_zero_iff.mp h
    simp [U, h0]
  have hU_int : ∀ s ∈ parameterInterval,
      U s = 1 + ∫ u in (0 : ℝ)..s, (-Complex.I) • (K u * U u) := by
    intro s hs
    have hlimL : Filter.Tendsto (fun N => picardIter K (N + 1) s) Filter.atTop (nhds (U s)) :=
      (htend_unif.tendsto_at hs).comp (Filter.tendsto_add_atTop_nat 1)
    have hlimR : Filter.Tendsto
        (fun N => 1 + ∫ u in (0 : ℝ)..s, (-Complex.I) • (K u * picardIter K N u))
        Filter.atTop (nhds (1 + ∫ u in (0 : ℝ)..s, (-Complex.I) • (K u * U u))) := by
      refine tendsto_const_nhds.add ?_
      rw [Metric.tendsto_atTop]
      intro ε hε
      rw [Metric.tendstoUniformlyOn_iff] at htend_unif
      obtain ⟨N₀, hN₀⟩ := Filter.eventually_atTop.mp (htend_unif (ε / (2 * M)) (by positivity))
      refine ⟨N₀, fun N hN => ?_⟩
      rw [dist_eq_norm]
      have hintN : IntervalIntegrable (fun u => (-Complex.I) • (K u * picardIter K N u))
          MeasureTheory.volume 0 s :=
        (((hK_cont.mul (hpicard_cont N)).const_smul (-Complex.I)).mono
          (by rw [Set.uIcc_of_le hs.1]; exact Set.Icc_subset_Icc_right hs.2)).intervalIntegrable
      have hintU : IntervalIntegrable (fun u => (-Complex.I) • (K u * U u))
          MeasureTheory.volume 0 s :=
        (((hK_cont.mul hU_cont).const_smul (-Complex.I)).mono
          (by rw [Set.uIcc_of_le hs.1]; exact Set.Icc_subset_Icc_right hs.2)).intervalIntegrable
      rw [← intervalIntegral.integral_sub hintN hintU]
      have hsub_le : ‖∫ u in (0 : ℝ)..s, ((-Complex.I) • (K u * picardIter K N u) - (-Complex.I) • (K u * U u))‖ ≤
          (M * (ε / (2 * M))) * |s - 0| := by
        refine intervalIntegral.norm_integral_le_of_norm_le_const fun u hu => ?_
        rw [Set.uIoc_of_le hs.1] at hu
        have huI : u ∈ parameterInterval := ⟨hu.1.le, le_trans hu.2 hs.2⟩
        rw [← smul_sub, ← mul_sub, norm_smul, norm_neg, Complex.norm_I, one_mul]
        have hdist : ‖picardIter K N u - U u‖ < ε / (2 * M) := by
          have := hN₀ N hN u huI
          rwa [dist_comm, dist_eq_norm] at this
        calc
          ‖K u * (picardIter K N u - U u)‖ ≤ ‖K u‖ * ‖picardIter K N u - U u‖ := norm_mul_le _ _
          _ ≤ M * (ε / (2 * M)) := mul_le_mul (hK_bound u huI) hdist.le (norm_nonneg _) hM_pos.le
      rw [sub_zero, abs_of_nonneg hs.1] at hsub_le
      have hsimp : M * (ε / (2 * M)) = ε / 2 := by field_simp [hM_pos.ne']
      rw [hsimp] at hsub_le
      have hle1 : (ε / 2) * s ≤ ε / 2 := by nlinarith [hs.2]
      linarith
    exact tendsto_nhds_unique hlimL hlimR
  have hU_deriv : ∀ s ∈ parameterInterval,
      HasDerivWithinAt U ((-Complex.I) • (K s * U s)) parameterInterval s := by
    intro s hs
    have hprod_cont : ContinuousOn (fun u => (-Complex.I) • (K u * U u)) parameterInterval :=
      (hK_cont.mul hU_cont).const_smul (-Complex.I)
    rw [hasDerivWithinAt_iff_tendsto_slope, Metric.tendsto_nhds]
    intro ε hε
    obtain ⟨δ, hδ, hδ_bound⟩ := Metric.continuousWithinAt_iff.mp (hprod_cont s hs) (ε / 2) (by positivity)
    have hev : ∀ᶠ t in nhdsWithin s (parameterInterval \ {s}), t ∈ parameterInterval \ {s} ∧ dist t s < δ :=
      Filter.eventually_and.mpr ⟨self_mem_nhdsWithin,
        nhdsWithin_le_nhds (Metric.ball_mem_nhds s hδ)⟩
    filter_upwards [hev] with t ⟨⟨htI, hts⟩, htd⟩
    rw [dist_eq_norm]
    have hts_ne : t - s ≠ 0 := sub_ne_zero.mpr hts
    have hU_sub : U t - U s = ∫ u in s..t, (-Complex.I) • (K u * U u) := by
      rw [hU_int t htI, hU_int s hs, add_sub_add_left_eq_sub]
      have hint_s : IntervalIntegrable (fun u => (-Complex.I) • (K u * U u)) MeasureTheory.volume 0 s :=
        (hprod_cont.mono (by rw [Set.uIcc_of_le hs.1]; exact Set.Icc_subset_Icc_right hs.2)).intervalIntegrable
      have hint_st : IntervalIntegrable (fun u => (-Complex.I) • (K u * U u)) MeasureTheory.volume s t :=
        (hprod_cont.mono (Set.uIcc_subset_Icc hs htI)).intervalIntegrable
      exact (eq_sub_of_add_eq' (intervalIntegral.integral_add_adjacent_intervals hint_s hint_st)).symm
    have hconst_int : ∫ _u in s..t, ((-Complex.I) • (K s * U s)) = (t - s) • ((-Complex.I) • (K s * U s)) := by
      rw [intervalIntegral.integral_const]
    have hdiff_eq : slope U s t - (-Complex.I) • (K s * U s) =
        (t - s)⁻¹ • ∫ u in s..t, ((-Complex.I) • (K u * U u) - (-Complex.I) • (K s * U s)) := by
      have hint_st : IntervalIntegrable (fun u => (-Complex.I) • (K u * U u)) MeasureTheory.volume s t :=
        (hprod_cont.mono (Set.uIcc_subset_Icc hs htI)).intervalIntegrable
      rw [slope_def_module, hU_sub,
        intervalIntegral.integral_sub hint_st intervalIntegrable_const, hconst_int, smul_sub,
        inv_smul_smul₀ hts_ne]
    rw [hdiff_eq, norm_smul, Real.norm_eq_abs, abs_inv]
    have hint_le : ‖∫ u in s..t, ((-Complex.I) • (K u * U u) - (-Complex.I) • (K s * U s))‖ ≤
        (ε / 2) * |t - s| := by
      refine intervalIntegral.norm_integral_le_of_norm_le_const fun u hu => ?_
      have hu_uIcc : u ∈ Set.uIcc s t := Set.uIoc_subset_uIcc hu
      have huI : u ∈ parameterInterval := Set.uIcc_subset_Icc hs htI hu_uIcc
      have hud : dist u s < δ := by
        rw [Real.dist_eq] at htd ⊢
        rcases le_total s t with hst | hst
        · rw [Set.uIcc_of_le hst] at hu_uIcc
          rw [abs_of_nonneg (sub_nonneg.mpr hu_uIcc.1)]
          rw [abs_of_nonneg (sub_nonneg.mpr hst)] at htd
          linarith [hu_uIcc.2]
        · rw [Set.uIcc_of_ge hst] at hu_uIcc
          rw [abs_of_nonpos (sub_nonpos.mpr hu_uIcc.2)]
          rw [abs_of_nonpos (sub_nonpos.mpr hst)] at htd
          linarith [hu_uIcc.1]
      have := hδ_bound huI hud
      rw [dist_eq_norm] at this
      exact this.le
    calc
      |t - s|⁻¹ * ‖∫ u in s..t, ((-Complex.I) • (K u * U u) - (-Complex.I) • (K s * U s))‖
          ≤ |t - s|⁻¹ * ((ε / 2) * |t - s|) := by gcongr
      _ = ε / 2 := by
            have habs : |t - s| ≠ 0 := abs_ne_zero.mpr hts_ne
            field_simp [habs]
      _ < ε := by linarith
  have hU_unit : ∀ s ∈ parameterInterval, U s ∈ unitary (Operator D L q) := by
    intro s hs
    have hderiv_star : ∀ t ∈ parameterInterval,
        HasDerivWithinAt (fun u => star (U u) * U u) 0 parameterInterval t := by
      intro t ht
      have h1 := (hU_deriv t ht).star
      have h2 := h1.mul (hU_deriv t ht)
      refine h2.congr_deriv ?_
      rw [star_smul, star_neg, Complex.star_def, Complex.conj_I, neg_neg, star_mul,
        (hK_sa t ht).star_eq]
      simp only [smul_mul_assoc, neg_smul, mul_neg, mul_smul_comm, mul_assoc]
      abel
    have hUstarU : star (U s) * U s = 1 := by
      have h1 := (convex_Icc (0 : ℝ) 1).is_const_of_fderivWithin_eq_zero
        (fun t ht => (hderiv_star t ht).differentiableWithinAt)
        (fun t ht => by
          change fderivWithin ℝ (fun u => star (U u) * U u) parameterInterval t = 0
          rw [(hderiv_star t ht).hasFDerivWithinAt.fderivWithin
            (uniqueDiffOn_Icc (by norm_num : (0 : ℝ) < 1) t ht)]
          simp)
        hs ⟨le_rfl, zero_le_one⟩
      simpa [hU0] using h1
    have hUUstar : U s * star (U s) = 1 := by
      change CStarMatrix.ofMatrix (CStarMatrix.ofMatrix.symm (U s) * (CStarMatrix.ofMatrix.symm (U s))ᴴ) =
        CStarMatrix.ofMatrix 1
      have h1 : (CStarMatrix.ofMatrix.symm (U s))ᴴ * CStarMatrix.ofMatrix.symm (U s) = 1 :=
        congr_arg CStarMatrix.ofMatrix.symm hUstarU
      exact congr_arg CStarMatrix.ofMatrix (mul_eq_one_comm.mp h1)
    rw [Unitary.mem_iff]
    exact ⟨hUstarU, hUUstar⟩
  have hU_flow : ∀ s ∈ parameterInterval, P s = U s * P 0 * star (U s) := by
    intro s hs
    have hderiv_Q : ∀ t ∈ parameterInterval,
        HasDerivWithinAt (fun u => star (U u) * P u * U u) 0 parameterInterval t := by
      intro t ht
      have h1 := ((hU_deriv t ht).star.mul (hP_deriv t ht)).mul (hU_deriv t ht)
      refine h1.congr_deriv ?_
      rw [star_smul, star_neg, Complex.star_def, Complex.conj_I, neg_neg, star_mul,
        (hK_sa t ht).star_eq]
      simp only [Pi.mul_apply, smul_mul_assoc, mul_smul_comm, smul_sub, neg_smul, mul_neg,
        neg_mul, sub_mul, mul_sub, add_mul, mul_assoc]
      abel
    have hconst := (convex_Icc (0 : ℝ) 1).is_const_of_fderivWithin_eq_zero
      (fun t ht => (hderiv_Q t ht).differentiableWithinAt)
      (fun t ht => by
        change fderivWithin ℝ (fun u => star (U u) * P u * U u) parameterInterval t = 0
        rw [(hderiv_Q t ht).hasFDerivWithinAt.fderivWithin
          (uniqueDiffOn_Icc (by norm_num : (0 : ℝ) < 1) t ht)]
        simp)
      hs ⟨le_rfl, zero_le_one⟩
    simp only [hU0, star_one, one_mul, mul_one] at hconst
    have ⟨_, hUUstar⟩ := Unitary.mem_iff.mp (hU_unit s hs)
    calc
      P s = (U s * star (U s)) * P s * (U s * star (U s)) := by rw [hUUstar, one_mul, mul_one]
      _ = U s * (star (U s) * P s * U s) * star (U s) := by simp only [mul_assoc]
      _ = U s * P 0 * star (U s) := by rw [hconst]
  exact ⟨U, hU0, fun s hs => ⟨hU_unit s hs, hU_deriv s hs, hU_flow s hs⟩⟩

end UnitaryODE

end

end PC002703.SpectralFlow
end Module_SpectralFlow

/-! ### Inlined from TreeSum.lean -/
section Module_TreeSum
namespace PC002703.TreeSum

open scoped BigOperators
open PC002703 PC002703.Lattice

noncomputable section

variable {D L : ℕ}

/-- Sum over a `biUnion` is bounded by the double sum for nonnegative terms. -/
lemma sum_biUnion_le_of_nonneg {α β : Type*} [DecidableEq β]
    {s : Finset α} {t : α → Finset β} {f : β → ℝ} (hf : ∀ b, 0 ≤ f b) :
    ∑ b ∈ s.biUnion t, f b ≤ ∑ a ∈ s, ∑ b ∈ t a, f b := by
  classical
  induction s using Finset.induction_on with
  | empty => simp
  | @insert a s ha ih =>
    rw [Finset.biUnion_insert, Finset.sum_insert ha]
    have h1 : ∑ b ∈ t a ∪ s.biUnion t, f b ≤
        (∑ b ∈ t a, f b) + ∑ b ∈ s.biUnion t, f b := by
      have h2 := Finset.sum_union_inter (s₁ := t a) (s₂ := s.biUnion t) (f := f)
      have h3 : 0 ≤ ∑ b ∈ t a ∩ s.biUnion t, f b := Finset.sum_nonneg fun b _ => hf b
      linarith
    linarith

/-- Two subsets of sites are within lattice distance `R` if some pair of points in them is. -/
def SetsWithinDist (R : ℕ) (X Y : Finset (Site D L)) : Prop :=
  ∃ x ∈ X, ∃ y ∈ Y, latticeDistance x y ≤ R

instance (R : ℕ) (X Y : Finset (Site D L)) : Decidable (SetsWithinDist R X Y) := by
  unfold SetsWithinDist; infer_instance

lemma setsWithinDist_symm {R : ℕ} {X Y : Finset (Site D L)}
    (h : SetsWithinDist R X Y) : SetsWithinDist R Y X := by
  rcases h with ⟨x, hx, y, hy, hd⟩
  exact ⟨y, hy, x, hx, by rwa [Lattice.dist_comm]⟩

/-- Given a parent function `p : Fin k → Fin (k + 1)` with `(p i).val ≤ i.val` (so every vertex
`i.succ` connects to an earlier vertex `p i`), and any chosen root `q : Fin (k + 1)`, we can
re-root the tree at `q`: there exist `par : Fin (k + 1) → Fin (k + 1)` and
`depth : Fin (k + 1) → ℕ` such that `depth q = 0`, `depth (par v) < depth v` for every `v ≠ q`,
and every undirected edge `{v, par v}` (`v ≠ q`) is one of the original edges `{i.succ, p i}`. -/
lemma reroot_parent_tree : ∀ (k : ℕ) (p : Fin k → Fin (k + 1))
    (_hp : ∀ i : Fin k, (p i).val ≤ i.val) (q : Fin (k + 1)),
    ∃ (par : Fin (k + 1) → Fin (k + 1)) (depth : Fin (k + 1) → ℕ),
      depth q = 0 ∧
      (∀ v : Fin (k + 1), v ≠ q → depth (par v) < depth v) ∧
      (∀ v : Fin (k + 1), v ≠ q →
        ∃ i : Fin k, (v = i.succ ∧ par v = p i) ∨ (par v = i.succ ∧ v = p i))
  | 0, _, _, q => by
    refine ⟨fun _ => q, fun _ => 0, rfl, ?_, ?_⟩
    · intro v hv; exact absurd (Fin.ext (by omega)) hv
    · intro v hv; exact absurd (Fin.ext (by omega)) hv
  | k + 1, p, hp, q => by
    let p₀ : Fin k → Fin (k + 1) := fun i =>
      ⟨(p i.castSucc).val, Nat.lt_of_le_of_lt (hp i.castSucc) (Nat.lt_trans i.isLt (Nat.lt_succ_self k))⟩
    have hp₀ : ∀ i : Fin k, (p₀ i).val ≤ i.val := fun i => hp i.castSucc
    let lastIdx : Fin (k + 1) := Fin.last k
    let lastV : Fin (k + 2) := Fin.last (k + 1)
    let parentLast : Fin (k + 1) :=
      ⟨(p lastIdx).val, Nat.lt_of_le_of_lt (hp lastIdx) (Nat.lt_succ_self k)⟩
    have hparentLast_cast : parentLast.castSucc = p lastIdx := Fin.ext rfl
    have hp₀_cast : ∀ i : Fin k, (p₀ i).castSucc = p i.castSucc := fun _ => Fin.ext rfl
    have hlast_eq : lastIdx.succ = lastV := Fin.ext (by simp [lastIdx, lastV])
    by_cases hq : q = lastV
    · subst hq
      obtain ⟨par₀, depth₀, hroot₀, hdec₀, hedge₀⟩ :=
        reroot_parent_tree k p₀ hp₀ parentLast
      let par : Fin (k + 2) → Fin (k + 2) := fun v =>
        if h : v.val < k + 1 then
          let v₀ : Fin (k + 1) := ⟨v.val, h⟩
          if v₀ = parentLast then lastV else (par₀ v₀).castSucc
        else lastV
      let depth : Fin (k + 2) → ℕ := fun v =>
        if h : v.val < k + 1 then depth₀ ⟨v.val, h⟩ + 1 else 0
      refine ⟨par, depth, ?_, ?_, ?_⟩
      · simp [depth, lastV]
      · intro v hv
        have hv_lt : v.val < k + 1 := by
          have hle := Nat.lt_succ_iff.mp v.isLt
          refine lt_of_le_of_ne hle ?_
          intro heq
          exact hv (Fin.ext heq)
        let v₀ : Fin (k + 1) := ⟨v.val, hv_lt⟩
        have hdepth_v : depth v = depth₀ v₀ + 1 := by
          simp only [depth, dif_pos hv_lt, v₀]
        by_cases hv_pl : v₀ = parentLast
        · have hpar_v : par v = lastV := by
            simp only [par, dif_pos hv_lt, v₀, if_pos hv_pl]
          rw [hpar_v, hdepth_v]
          have hdl : depth lastV = 0 := by simp [depth, lastV]
          rw [hdl]; omega
        · have hpar_v : par v = (par₀ v₀).castSucc := by
            simp only [par, dif_pos hv_lt, v₀, if_neg hv_pl]
          have hpar_lt : (par₀ v₀).castSucc.val < k + 1 := (par₀ v₀).isLt
          have hdepth_p : depth (par v) = depth₀ (par₀ v₀) + 1 := by
            rw [hpar_v]
            simp only [depth, dif_pos hpar_lt]
            have hfin : (⟨(par₀ v₀).castSucc.val, hpar_lt⟩ : Fin (k + 1)) = par₀ v₀ := Fin.ext rfl
            rw [hfin]
          rw [hdepth_p, hdepth_v]
          have hlt := hdec₀ v₀ hv_pl
          omega
      · intro v hv
        have hv_lt : v.val < k + 1 := by
          have hle := Nat.lt_succ_iff.mp v.isLt
          refine lt_of_le_of_ne hle ?_
          intro heq
          exact hv (Fin.ext heq)
        let v₀ : Fin (k + 1) := ⟨v.val, hv_lt⟩
        by_cases hv_pl : v₀ = parentLast
        · refine ⟨lastIdx, Or.inr ⟨?_, ?_⟩⟩
          · have hpar_v : par v = lastV := by simp only [par, dif_pos hv_lt, v₀, if_pos hv_pl]
            rw [hpar_v, hlast_eq]
          · rw [← hparentLast_cast, ← hv_pl]
            exact Fin.ext rfl
        · obtain ⟨i, hi⟩ := hedge₀ v₀ hv_pl
          refine ⟨i.castSucc, ?_⟩
          have hpar_eq : par v = (par₀ v₀).castSucc := by
            simp only [par, dif_pos hv_lt, v₀, if_neg hv_pl]
          have hv_eq : v = v₀.castSucc := Fin.ext rfl
          rw [hpar_eq, hv_eq, ← hp₀_cast i]
          rcases hi with ⟨h1, h2⟩ | ⟨h1, h2⟩
          · refine Or.inl ⟨?_, by rw [h2]⟩
            rw [h1]; exact Fin.ext rfl
          · refine Or.inr ⟨?_, by rw [h2]⟩
            rw [h1]; exact Fin.ext rfl
    · have hq_lt : q.val < k + 1 := by
        have hle := Nat.lt_succ_iff.mp q.isLt
        refine lt_of_le_of_ne hle ?_
        intro heq
        exact hq (Fin.ext heq)
      let q₀ : Fin (k + 1) := ⟨q.val, hq_lt⟩
      obtain ⟨par₀, depth₀, hroot₀, hdec₀, hedge₀⟩ :=
        reroot_parent_tree k p₀ hp₀ q₀
      let par : Fin (k + 2) → Fin (k + 2) := fun v =>
        if h : v.val < k + 1 then (par₀ ⟨v.val, h⟩).castSucc else parentLast.castSucc
      let depth : Fin (k + 2) → ℕ := fun v =>
        if h : v.val < k + 1 then depth₀ ⟨v.val, h⟩ else depth₀ parentLast + 1
      refine ⟨par, depth, ?_, ?_, ?_⟩
      · simp only [depth, dif_pos hq_lt, q₀]
        exact hroot₀
      · intro v hv
        by_cases hv_lt : v.val < k + 1
        · let v₀ : Fin (k + 1) := ⟨v.val, hv_lt⟩
          have hv₀_ne : v₀ ≠ q₀ := by
            intro heq
            apply hv
            exact Fin.ext (by simpa [v₀, q₀] using congr_arg Fin.val heq)
          have hpar_v : par v = (par₀ v₀).castSucc := by simp only [par, dif_pos hv_lt, v₀]
          have hdepth_v : depth v = depth₀ v₀ := by simp only [depth, dif_pos hv_lt, v₀]
          have hpar_lt : (par₀ v₀).castSucc.val < k + 1 := (par₀ v₀).isLt
          have hdepth_p : depth (par v) = depth₀ (par₀ v₀) := by
            rw [hpar_v]
            simp only [depth, dif_pos hpar_lt]
            have hfin : (⟨(par₀ v₀).castSucc.val, hpar_lt⟩ : Fin (k + 1)) = par₀ v₀ := Fin.ext rfl
            rw [hfin]
          rw [hdepth_p, hdepth_v]
          exact hdec₀ v₀ hv₀_ne
        · have hpar_v : par v = parentLast.castSucc := by simp only [par, dif_neg hv_lt]
          have hdepth_v : depth v = depth₀ parentLast + 1 := by simp only [depth, dif_neg hv_lt]
          have hpl_lt : parentLast.castSucc.val < k + 1 := parentLast.isLt
          have hdepth_p : depth (par v) = depth₀ parentLast := by
            rw [hpar_v]
            simp only [depth, dif_pos hpl_lt]
            have hfin : (⟨parentLast.castSucc.val, hpl_lt⟩ : Fin (k + 1)) = parentLast := Fin.ext rfl
            rw [hfin]
          rw [hdepth_p, hdepth_v]
          omega
      · intro v hv
        by_cases hv_lt : v.val < k + 1
        · let v₀ : Fin (k + 1) := ⟨v.val, hv_lt⟩
          have hv₀_ne : v₀ ≠ q₀ := by
            intro heq
            apply hv
            exact Fin.ext (by simpa [v₀, q₀] using congr_arg Fin.val heq)
          obtain ⟨i, hi⟩ := hedge₀ v₀ hv₀_ne
          refine ⟨i.castSucc, ?_⟩
          have hpar_eq : par v = (par₀ v₀).castSucc := by simp only [par, dif_pos hv_lt, v₀]
          have hv_eq : v = v₀.castSucc := Fin.ext rfl
          rw [hpar_eq, hv_eq, ← hp₀_cast i]
          rcases hi with ⟨h1, h2⟩ | ⟨h1, h2⟩
          · refine Or.inl ⟨?_, by rw [h2]⟩
            rw [h1]; exact Fin.ext rfl
          · refine Or.inr ⟨?_, by rw [h2]⟩
            rw [h1]; exact Fin.ext rfl
        · refine ⟨lastIdx, Or.inl ⟨?_, ?_⟩⟩
          · have hv_eq : v = lastV := by
              apply Fin.ext
              have := v.isLt
              simp only [lastV, Fin.val_last]
              omega
            rw [hv_eq, hlast_eq]
          · simp only [par, dif_neg hv_lt, hparentLast_cast]

/-- Single-vertex anchor sum bound: summing a nonnegative weight over all sets within distance
`R` of a site `x` gives at most `(2 * R + 1) ^ D * B`. -/
lemma sum_within_dist_site_le (R : ℕ) (x : Site D L)
    (w : Finset (Site D L) → ℝ) (hw_nn : ∀ X, 0 ≤ w X)
    {B : ℝ} (hB : ∀ u : Site D L, ∑ X ∈ Finset.univ.filter (fun X => u ∈ X), w X ≤ B) :
    ∑ X ∈ Finset.univ.filter (fun X => ∃ a ∈ X, latticeDistance x a ≤ R), w X ≤
      ((2 * R + 1 : ℝ) ^ D) * B := by
  have hB_nn : 0 ≤ B := le_trans (Finset.sum_nonneg fun _ _ => hw_nn _) (hB x)
  calc
    ∑ X ∈ Finset.univ.filter (fun X => ∃ a ∈ X, latticeDistance x a ≤ R), w X
        ≤ ∑ X ∈ (ball x R).biUnion (fun u => Finset.univ.filter (fun X => u ∈ X)), w X := by
          refine Finset.sum_le_sum_of_subset_of_nonneg ?_ (fun _ _ _ => hw_nn _)
          intro X hX
          rw [Finset.mem_filter] at hX
          rcases hX.2 with ⟨a, haX, hda⟩
          rw [Finset.mem_biUnion]
          exact ⟨a, mem_ball.mpr hda, Finset.mem_filter.mpr ⟨Finset.mem_univ X, haX⟩⟩
    _ ≤ ∑ u ∈ ball x R, ∑ X ∈ Finset.univ.filter (fun X => u ∈ X), w X :=
          sum_biUnion_le_of_nonneg hw_nn
    _ ≤ ∑ _u ∈ ball x R, B := Finset.sum_le_sum fun u _ => hB u
    _ = ((ball x R).card : ℝ) * B := by simp
    _ ≤ ((2 * R + 1 : ℝ) ^ D) * B := by
          gcongr
          exact_mod_cast card_ball_le x R

/-- Single-edge anchor sum bound: summing a nonnegative weight over all `X` within distance `R`
of a set `Y` with `Y.card ≤ 2` gives at most `2 * (2 * R + 1) ^ D * B`. -/
lemma sum_within_dist_set_le (R : ℕ) {Y : Finset (Site D L)} (hY : Y.card ≤ 2)
    (w : Finset (Site D L) → ℝ) (hw_nn : ∀ X, 0 ≤ w X)
    {B : ℝ} (hB_nn : 0 ≤ B)
    (hB : ∀ u : Site D L, ∑ X ∈ Finset.univ.filter (fun X => u ∈ X), w X ≤ B) :
    ∑ X ∈ Finset.univ.filter (fun X => SetsWithinDist R X Y), w X ≤
      2 * ((2 * R + 1 : ℝ) ^ D) * B := by
  calc
    ∑ X ∈ Finset.univ.filter (fun X => SetsWithinDist R X Y), w X
        ≤ ∑ X ∈ Y.biUnion (fun y => Finset.univ.filter (fun X => ∃ a ∈ X, latticeDistance y a ≤ R)), w X := by
          refine Finset.sum_le_sum_of_subset_of_nonneg ?_ (fun _ _ _ => hw_nn _)
          intro X hX
          rw [Finset.mem_filter] at hX
          rcases hX.2 with ⟨a, haX, y, hyY, hd⟩
          rw [Finset.mem_biUnion]
          exact ⟨y, hyY, Finset.mem_filter.mpr ⟨Finset.mem_univ X, ⟨a, haX, by rwa [Lattice.dist_comm]⟩⟩⟩
    _ ≤ ∑ y ∈ Y, ∑ X ∈ Finset.univ.filter (fun X => ∃ a ∈ X, latticeDistance y a ≤ R), w X :=
          sum_biUnion_le_of_nonneg hw_nn
    _ ≤ ∑ _y ∈ Y, ((2 * R + 1 : ℝ) ^ D) * B :=
          Finset.sum_le_sum fun y _ => sum_within_dist_site_le R y w hw_nn hB
    _ = (Y.card : ℝ) * (((2 * R + 1 : ℝ) ^ D) * B) := by simp
    _ ≤ 2 * (((2 * R + 1 : ℝ) ^ D) * B) := by
          gcongr
          exact_mod_cast hY
    _ = 2 * ((2 * R + 1 : ℝ) ^ D) * B := by ring

/-- Tuples `V : Fin (k + 1) → Finset (Site D L)` supported on a rooted subtree `S` with root `q`
anchored within `R` of `x` and every non-root `v ∈ S` within `R` of `par v`. -/
def TreeTuples {k : ℕ} (R : ℕ) (x : Site D L) (q : Fin (k + 1))
    (par : Fin (k + 1) → Fin (k + 1)) (S : Finset (Fin (k + 1))) :
    Finset (Fin (k + 1) → Finset (Site D L)) :=
  Finset.univ.filter fun V =>
    (∀ v, v ∉ S → V v = ∅) ∧
    (∃ a ∈ V q, latticeDistance x a ≤ R) ∧
    (∀ v ∈ S, v ≠ q → SetsWithinDist R (V v) (V (par v)))

/-- Abstract rooted-tree summation bound: peeling off a maximum-depth leaf at each step. -/
lemma rooted_tree_sum_le {k : ℕ} (R : ℕ) (x : Site D L)
    (w : Fin (k + 1) → Finset (Site D L) → ℝ)
    (hw_nn : ∀ v X, 0 ≤ w v X)
    (hw_card : ∀ v X, 2 < X.card → w v X = 0)
    (B : Fin (k + 1) → ℝ)
    (hB_nn : ∀ v, 0 ≤ B v)
    (hB : ∀ v (u : Site D L), ∑ X ∈ Finset.univ.filter (fun X => u ∈ X), w v X ≤ B v)
    (q : Fin (k + 1)) (par : Fin (k + 1) → Fin (k + 1)) (depth : Fin (k + 1) → ℕ)
    (hroot : depth q = 0) :
    ∀ (n : ℕ) (S : Finset (Fin (k + 1))), S.card = n → q ∈ S →
      (∀ v ∈ S, v ≠ q → par v ∈ S ∧ depth (par v) < depth v) →
      ∑ V ∈ TreeTuples R x q par S, ∏ v ∈ S, w v (V v) ≤
        (2 : ℝ) ^ (n - 1) * ((2 * R + 1 : ℝ) ^ D) ^ n * ∏ v ∈ S, B v := by
  intro n
  induction n with
  | zero =>
    intro S hcard hqS _
    exact absurd (Finset.card_eq_zero.mp hcard ▸ hqS) (Finset.notMem_empty q)
  | succ m ih =>
    intro S hcard hqS hpar
    cases m with
    | zero =>
      have hSq : S = {q} := by
        have h1 : ({q} : Finset (Fin (k + 1))) ⊆ S := Finset.singleton_subset_iff.mpr hqS
        exact (Finset.eq_of_subset_of_card_le h1 (by simp [hcard])).symm
      subst hSq
      simp only [zero_add, Nat.sub_self, pow_zero, one_mul, pow_one, Finset.prod_singleton]
      have hinj : ∀ V₁ ∈ TreeTuples R x q par {q}, ∀ V₂ ∈ TreeTuples R x q par {q},
          V₁ q = V₂ q → V₁ = V₂ := by
        intro V₁ hV₁ V₂ hV₂ heq
        rw [TreeTuples, Finset.mem_filter] at hV₁ hV₂
        funext v
        by_cases hv : v = q
        · subst hv; exact heq
        · have hv' : v ∉ ({q} : Finset (Fin (k + 1))) := Finset.notMem_singleton.mpr hv
          rw [hV₁.2.1 v hv', hV₂.2.1 v hv']
      have hsub : (TreeTuples R x q par {q}).image (fun V => V q) ⊆
          Finset.univ.filter (fun X => ∃ a ∈ X, latticeDistance x a ≤ R) := by
        intro X hX
        rw [Finset.mem_image] at hX
        rcases hX with ⟨V, hV, rfl⟩
        rw [TreeTuples, Finset.mem_filter] at hV
        exact Finset.mem_filter.mpr ⟨Finset.mem_univ _, hV.2.2.1⟩
      calc
        ∑ V ∈ TreeTuples R x q par {q}, w q (V q)
            = ∑ X ∈ (TreeTuples R x q par {q}).image (fun V => V q), w q X :=
              (Finset.sum_image (f := w q) hinj).symm
        _ ≤ ∑ X ∈ Finset.univ.filter (fun X => ∃ a ∈ X, latticeDistance x a ≤ R), w q X :=
              Finset.sum_le_sum_of_subset_of_nonneg hsub (fun _ _ _ => hw_nn q _)
        _ ≤ ((2 * R + 1 : ℝ) ^ D) * B q :=
              sum_within_dist_site_le R x (w q) (hw_nn q) (hB q)
    | succ m' =>
      have hSne : S.Nonempty := ⟨q, hqS⟩
      obtain ⟨vstar, hvstarS, hvstar_max⟩ := S.exists_max_image depth hSne
      have hvstar_ne_q : vstar ≠ q := by
        have hgt1 : 1 < S.card := by omega
        obtain ⟨u, huS, huq⟩ := Finset.exists_mem_ne hgt1 q
        have hdu_pos : 0 < depth u := lt_of_le_of_lt (Nat.zero_le _) (hpar u huS huq).2
        have hd_pos : 0 < depth vstar := lt_of_lt_of_le hdu_pos (hvstar_max u huS)
        intro heq
        rw [heq, hroot] at hd_pos
        exact lt_irrefl 0 hd_pos
      let S' : Finset (Fin (k + 1)) := S.erase vstar
      have hcard' : S'.card = m' + 1 := by
        rw [Finset.card_erase_of_mem hvstarS, hcard]; omega
      have hqS' : q ∈ S' := Finset.mem_erase.mpr ⟨hvstar_ne_q.symm, hqS⟩
      have hpar' : ∀ v ∈ S', v ≠ q → par v ∈ S' ∧ depth (par v) < depth v := by
        intro v hv hvq
        have hvS : v ∈ S := Finset.mem_of_mem_erase hv
        obtain ⟨hpS, hp_lt⟩ := hpar v hvS hvq
        refine ⟨Finset.mem_erase.mpr ⟨?_, hpS⟩, hp_lt⟩
        intro heq
        have hle := hvstar_max v hvS
        rw [← heq] at hle
        omega
      have hpstarS' : par vstar ∈ S' := by
        obtain ⟨hpS, hp_lt⟩ := hpar vstar hvstarS hvstar_ne_q
        refine Finset.mem_erase.mpr ⟨?_, hpS⟩
        intro heq; rw [heq] at hp_lt; exact lt_irrefl _ hp_lt
      let pairFn : (Fin (k + 1) → Finset (Site D L)) →
          (Fin (k + 1) → Finset (Site D L)) × Finset (Site D L) :=
        fun V => (Function.update V vstar ∅, V vstar)
      have hpair_inj : Function.Injective pairFn := by
        intro V₁ V₂ h
        have h1 : Function.update V₁ vstar ∅ = Function.update V₂ vstar ∅ := congr_arg Prod.fst h
        have h2 : V₁ vstar = V₂ vstar := congr_arg Prod.snd h
        funext v
        by_cases hv : v = vstar
        · subst hv; exact h2
        · have := congr_fun h1 v
          simpa [Function.update, hv] using this
      let Tpairs : Finset ((Fin (k + 1) → Finset (Site D L)) × Finset (Site D L)) :=
        (TreeTuples R x q par S').biUnion fun V' =>
          (Finset.univ.filter fun X => SetsWithinDist R X (V' (par vstar))).image fun X => (V', X)
      have hsub_pairs : (TreeTuples R x q par S).image pairFn ⊆ Tpairs := by
        intro p hp
        rw [Finset.mem_image] at hp
        rcases hp with ⟨V, hV, rfl⟩
        rw [TreeTuples, Finset.mem_filter] at hV
        rcases hV.2 with ⟨hV_out, hV_q, hV_edge⟩
        let V' := Function.update V vstar ∅
        have hV'_mem : V' ∈ TreeTuples R x q par S' := by
          rw [TreeTuples, Finset.mem_filter]
          refine ⟨Finset.mem_univ _, ?_, ?_, ?_⟩
          · intro v hv
            by_cases hvv : v = vstar
            · subst hvv; simp [V']
            · have hvS : v ∉ S := fun h => hv (Finset.mem_erase.mpr ⟨hvv, h⟩)
              simp [V', hvv, hV_out v hvS]
          · simpa [V', hvstar_ne_q.symm] using hV_q
          · intro v hv hvq
            have hvv : v ≠ vstar := (Finset.mem_erase.mp hv).1
            have hvS : v ∈ S := Finset.mem_of_mem_erase hv
            have hpv : par v ≠ vstar := (Finset.mem_erase.mp (hpar' v hv hvq).1).1
            simpa [V', hvv, hpv] using hV_edge v hvS hvq
        have hV'_pstar : V' (par vstar) = V (par vstar) := by
          have hne : par vstar ≠ vstar := (Finset.mem_erase.mp hpstarS').1
          simp [V', hne]
        rw [Finset.mem_biUnion]
        refine ⟨V', hV'_mem, Finset.mem_image.mpr ⟨V vstar, ?_, rfl⟩⟩
        rw [Finset.mem_filter]
        refine ⟨Finset.mem_univ _, ?_⟩
        rw [hV'_pstar]
        exact hV_edge vstar hvstarS hvstar_ne_q
      have hprod_split : ∀ V ∈ TreeTuples R x q par S,
          (∏ v ∈ S, w v (V v)) = (∏ v ∈ S', w v ((pairFn V).1 v)) * w vstar (pairFn V).2 := by
        intro V _
        rw [← Finset.mul_prod_erase S _ hvstarS, mul_comm]
        congr 1
        refine Finset.prod_congr rfl fun v hv => ?_
        have hvv : v ≠ vstar := (Finset.mem_erase.mp hv).1
        simp [pairFn, hvv]
      let g : ((Fin (k + 1) → Finset (Site D L)) × Finset (Site D L)) → ℝ :=
        fun p => (∏ v ∈ S', w v (p.1 v)) * w vstar p.2
      have hg_nn : ∀ p, 0 ≤ g p := fun _ =>
        mul_nonneg (Finset.prod_nonneg fun _ _ => hw_nn _ _) (hw_nn _ _)
      have hstep_sum :
          ∑ V ∈ TreeTuples R x q par S, ∏ v ∈ S, w v (V v) ≤
            ∑ V' ∈ TreeTuples R x q par S',
              (∏ v ∈ S', w v (V' v)) *
                ∑ X ∈ Finset.univ.filter (fun X => SetsWithinDist R X (V' (par vstar))), w vstar X := by
        calc
          ∑ V ∈ TreeTuples R x q par S, ∏ v ∈ S, w v (V v)
              = ∑ V ∈ TreeTuples R x q par S, g (pairFn V) :=
                Finset.sum_congr rfl hprod_split
          _ = ∑ p ∈ (TreeTuples R x q par S).image pairFn, g p :=
                (Finset.sum_image (f := g) fun _ _ _ _ h => hpair_inj h).symm
          _ ≤ ∑ p ∈ Tpairs, g p :=
                Finset.sum_le_sum_of_subset_of_nonneg hsub_pairs fun p _ _ => hg_nn p
          _ ≤ ∑ V' ∈ TreeTuples R x q par S',
                ∑ p ∈ (Finset.univ.filter (fun X => SetsWithinDist R X (V' (par vstar)))).image (fun X => (V', X)), g p :=
                sum_biUnion_le_of_nonneg hg_nn
          _ = ∑ V' ∈ TreeTuples R x q par S',
                (∏ v ∈ S', w v (V' v)) *
                  ∑ X ∈ Finset.univ.filter (fun X => SetsWithinDist R X (V' (par vstar))), w vstar X := by
                refine Finset.sum_congr rfl fun V' _ => ?_
                rw [Finset.sum_image (f := g) (fun _ _ _ _ h => congr_arg Prod.snd h)]
                dsimp only [g]
                rw [← Finset.mul_sum]
      have hinner : ∀ V' ∈ TreeTuples R x q par S',
          (∏ v ∈ S', w v (V' v)) *
            ∑ X ∈ Finset.univ.filter (fun X => SetsWithinDist R X (V' (par vstar))), w vstar X ≤
          (∏ v ∈ S', w v (V' v)) * (2 * ((2 * R + 1 : ℝ) ^ D) * B vstar) := by
        intro V' _
        by_cases hcardY : (V' (par vstar)).card ≤ 2
        · refine mul_le_mul_of_nonneg_left
            (sum_within_dist_set_le R hcardY (w vstar) (hw_nn vstar) (hB_nn vstar) (hB vstar))
            (Finset.prod_nonneg fun _ _ => hw_nn _ _)
        · push Not at hcardY
          have hzero : w (par vstar) (V' (par vstar)) = 0 := hw_card (par vstar) _ hcardY
          have hprod0 : (∏ v ∈ S', w v (V' v)) = 0 := Finset.prod_eq_zero hpstarS' hzero
          simp [hprod0]
      have hIH := ih S' hcard' hqS' hpar'
      have hprodB : ∏ v ∈ S, B v = (∏ v ∈ S', B v) * B vstar := by
        rw [← Finset.mul_prod_erase S B hvstarS, mul_comm]
      calc
        ∑ V ∈ TreeTuples R x q par S, ∏ v ∈ S, w v (V v)
            ≤ ∑ V' ∈ TreeTuples R x q par S',
                (∏ v ∈ S', w v (V' v)) * (2 * ((2 * R + 1 : ℝ) ^ D) * B vstar) :=
              le_trans hstep_sum (Finset.sum_le_sum hinner)
        _ = (∑ V' ∈ TreeTuples R x q par S', ∏ v ∈ S', w v (V' v)) *
              (2 * ((2 * R + 1 : ℝ) ^ D) * B vstar) := by rw [← Finset.sum_mul]
        _ ≤ ((2 : ℝ) ^ (m' + 1 - 1) * ((2 * R + 1 : ℝ) ^ D) ^ (m' + 1) * ∏ v ∈ S', B v) *
              (2 * ((2 * R + 1 : ℝ) ^ D) * B vstar) := by
              refine mul_le_mul_of_nonneg_right hIH ?_
              have := hB_nn vstar
              positivity
        _ = (2 : ℝ) ^ (m' + 1) * ((2 * R + 1 : ℝ) ^ D) ^ (m' + 2) * ∏ v ∈ S, B v := by
              rw [hprodB]
              simp only [Nat.add_sub_cancel, pow_succ]
              ring

/-- Main tree-summation theorem for a parent map `p : Fin k → Fin (k + 1)` with `(p i).val ≤ i.val`
and any anchor root `q : Fin (k + 1)`. -/
lemma parent_tree_sum_le {k : ℕ} (R : ℕ) (x : Site D L)
    (w : Fin (k + 1) → Finset (Site D L) → ℝ)
    (hw_nn : ∀ v X, 0 ≤ w v X)
    (hw_card : ∀ v X, 2 < X.card → w v X = 0)
    (B : Fin (k + 1) → ℝ)
    (hB_nn : ∀ v, 0 ≤ B v)
    (hB : ∀ v (u : Site D L), ∑ X ∈ Finset.univ.filter (fun X => u ∈ X), w v X ≤ B v)
    (p : Fin k → Fin (k + 1)) (hp : ∀ i : Fin k, (p i).val ≤ i.val)
    (q : Fin (k + 1)) :
    ∑ V ∈ (Finset.univ : Finset (Fin (k + 1) → Finset (Site D L))).filter (fun V =>
        (∃ a ∈ V q, latticeDistance x a ≤ R) ∧
        (∀ i : Fin k, SetsWithinDist R (V i.succ) (V (p i)))),
      ∏ v : Fin (k + 1), w v (V v) ≤
      (2 : ℝ) ^ k * ((2 * R + 1 : ℝ) ^ D) ^ (k + 1) * ∏ v : Fin (k + 1), B v := by
  obtain ⟨par, depth, hroot, hdec, hedge⟩ := reroot_parent_tree k p hp q
  have hsub : (Finset.univ : Finset (Fin (k + 1) → Finset (Site D L))).filter (fun V =>
        (∃ a ∈ V q, latticeDistance x a ≤ R) ∧
        (∀ i : Fin k, SetsWithinDist R (V i.succ) (V (p i)))) ⊆
      TreeTuples R x q par Finset.univ := by
    intro V hV
    rw [Finset.mem_filter] at hV
    rw [TreeTuples, Finset.mem_filter]
    refine ⟨Finset.mem_univ _, fun v hv => absurd (Finset.mem_univ v) hv, hV.2.1, ?_⟩
    intro v _ hvq
    obtain ⟨i, hi⟩ := hedge v hvq
    rcases hi with ⟨h1, h2⟩ | ⟨h1, h2⟩
    · rw [h2, h1]; exact hV.2.2 i
    · rw [h1, h2]; exact setsWithinDist_symm (hV.2.2 i)
  have hle := rooted_tree_sum_le R x w hw_nn hw_card B hB_nn hB q par depth hroot (k + 1)
    Finset.univ (by simp) (Finset.mem_univ q) (fun v _ hvq => ⟨Finset.mem_univ _, hdec v hvq⟩)
  simp only [Nat.add_sub_cancel] at hle
  exact le_trans (Finset.sum_le_sum_of_subset_of_nonneg hsub fun _ _ _ =>
    Finset.prod_nonneg fun _ _ => hw_nn _ _) hle

/-- Subadditivity of `x ↦ x ^ β` for `0 < β ≤ 1` on nonnegative reals. -/
lemma rpow_add_le_add_rpow {a b β : ℝ} (ha : 0 ≤ a) (hb : 0 ≤ b) (hβ0 : 0 < β) (hβ1 : β ≤ 1) :
    (a + b) ^ β ≤ a ^ β + b ^ β := by
  by_cases hab : a + b = 0
  · have ha0 : a = 0 := by linarith
    have hb0 : b = 0 := by linarith
    subst ha0; subst hb0
    simp [Real.zero_rpow hβ0.ne']
  · have hpos : 0 < a + b := lt_of_le_of_ne (by linarith) (Ne.symm hab)
    have h1 : a / (a + b) ≤ (a / (a + b)) ^ β :=
      Real.self_le_rpow_of_le_one (div_nonneg ha hpos.le) ((div_le_one hpos).mpr (by linarith)) hβ1
    have h2 : b / (a + b) ≤ (b / (a + b)) ^ β :=
      Real.self_le_rpow_of_le_one (div_nonneg hb hpos.le) ((div_le_one hpos).mpr (by linarith)) hβ1
    have hsum : (a / (a + b)) ^ β + (b / (a + b)) ^ β ≥ 1 := by
      have : a / (a + b) + b / (a + b) = 1 := by rw [← add_div, div_self hpos.ne']
      linarith
    have hmul : (a + b) ^ β * 1 ≤ (a + b) ^ β * ((a / (a + b)) ^ β + (b / (a + b)) ^ β) :=
      mul_le_mul_of_nonneg_left hsum (Real.rpow_nonneg hpos.le β)
    rw [mul_one, mul_add, Real.div_rpow ha hpos.le, Real.div_rpow hb hpos.le,
      mul_div_cancel₀ _ (Real.rpow_pos_of_pos hpos β).ne',
      mul_div_cancel₀ _ (Real.rpow_pos_of_pos hpos β).ne'] at hmul
    exact hmul

/-- Subadditivity of `x ↦ x ^ β` over finite sums for `0 < β ≤ 1`. -/
lemma rpow_sum_le_sum_rpow {ι : Type*} (s : Finset ι) (f : ι → ℝ)
    (hf : ∀ i ∈ s, 0 ≤ f i) {β : ℝ} (hβ0 : 0 < β) (hβ1 : β ≤ 1) :
    (∑ i ∈ s, f i) ^ β ≤ ∑ i ∈ s, (f i) ^ β := by
  classical
  induction s using Finset.induction_on with
  | empty => simp [Real.zero_rpow hβ0.ne']
  | @insert a t ha ih =>
    rw [Finset.sum_insert ha, Finset.sum_insert ha]
    have ha0 : 0 ≤ f a := hf a (Finset.mem_insert_self a t)
    have ht0 : 0 ≤ ∑ i ∈ t, f i :=
      Finset.sum_nonneg fun i hi => hf i (Finset.mem_insert_of_mem hi)
    have h1 := rpow_add_le_add_rpow ha0 ht0 hβ0 hβ1
    have h2 := ih fun i hi => hf i (Finset.mem_insert_of_mem hi)
    linarith

end

end PC002703.TreeSum
end Module_TreeSum

/-! ### Inlined from ScaleParams.lean -/
section Module_ScaleParams
namespace PC002703.ScaleParams

open scoped BigOperators
open PC002703 PC002703.Lattice PC002703.Filter

noncomputable section

/-- All uniform-in-`L` parameters for the dyadic Duhamel decomposition at `(D, α, J, Δ)`. -/
structure DyadicParams (D : ℕ) (α J Δ : ℝ) where
  β : ℝ
  hβ_eq : β = 1 / 2
  δ : ℝ
  hδ_pos : 0 < δ
  η₀ : ℝ
  hη₀_pos : 0 < η₀
  ε : ℝ
  hε_pos : 0 < ε
  N : ℕ
  hN_pos : 1 ≤ N
  M_W : ℕ
  C_α : ℝ
  hC_α_pos : 0 < C_α
  hC_α : ∀ (L : ℕ) (x : Site D L),
    ∑ X ∈ (Finset.univ : Finset (Finset (Site D L))).filter (fun X => x ∈ X ∧ X.card ≤ 2),
      (1 + (diameter X : ℝ)) ^ (-α) ≤ C_α
  C_α_tail : ℝ
  hC_α_tail_pos : 0 < C_α_tail
  hC_α_tail : ∀ (L : ℕ) (x : Site D L) (R : ℕ), 1 ≤ R →
    ∑ X ∈ (Finset.univ : Finset (Finset (Site D L))).filter
      (fun X => x ∈ X ∧ X.card ≤ 2 ∧ R < diameter X),
      (1 + (diameter X : ℝ)) ^ (-α) ≤ C_α_tail * (R : ℝ) ^ (-(α - (D : ℝ)))
  C_αβ : ℝ
  hC_αβ_pos : 0 < C_αβ
  hC_αβ : ∀ (L : ℕ) (x : Site D L),
    ∑ X ∈ (Finset.univ : Finset (Finset (Site D L))).filter (fun X => x ∈ X ∧ X.card ≤ 2),
      (1 + (diameter X : ℝ)) ^ (-(α - β)) ≤ C_αβ
  C_αβ_tail : ℝ
  hC_αβ_tail_pos : 0 < C_αβ_tail
  hC_αβ_tail : ∀ (L : ℕ) (x : Site D L) (R : ℕ), 1 ≤ R →
    ∑ X ∈ (Finset.univ : Finset (Finset (Site D L))).filter
      (fun X => x ∈ X ∧ X.card ≤ 2 ∧ R < diameter X),
      (1 + (diameter X : ℝ)) ^ (-(α - β)) ≤ C_αβ_tail * (R : ℝ) ^ (-(α - β - (D : ℝ)))
  C_W_tail : ℝ
  hC_W_tail_pos : 0 < C_W_tail
  hC_W_tail : ∀ T : ℝ, 1 ≤ T →
    ∫ t in {t : ℝ | T < |t|}, |filterW Δ t| ≤ C_W_tail * T ^ (-(M_W : ℝ))
  W_L1 : ℝ
  hW_L1_eq : W_L1 = ∫ t : ℝ, |filterW Δ t|
  hW_L1_nn : 0 ≤ W_L1
  μ₀ : ℝ
  hμ₀_eq : μ₀ = 4 * J * C_α
  hμ₀_pos : 0 < μ₀
  C2 : ℕ
  m₀ : ℕ
  -- Key exponent inequalities
  hstep_exp : (D : ℝ) * (δ + ε) + ε - δ * (α - (D : ℝ)) ≤ -η₀
  hchain_base_exp : (3 * (D : ℝ) + β) * (δ + ε) + ε - (α - (D : ℝ) - β) ≤ -1
  hrem_exp : (2 * (D : ℝ) + β) - (N : ℝ) * η₀ ≤ -1
  htail_exp : (2 * (D : ℝ) + β) - ε * (M_W : ℝ) ≤ -1
  hloc_exp : (2 * (D : ℝ) + β) + ((N + 1 : ℕ) : ℝ) * ((D : ℝ) + ε) - (C2 : ℝ) ≤ -1
  -- Scale bounds for all m ≥ m₀
  hscale_ℓ_lb : ∀ m : ℕ, m₀ ≤ m → (2 : ℝ) ≤ (2 : ℝ) ^ ((m : ℝ) * δ)
  hscale_kLR : ∀ m : ℕ, m₀ ≤ m →
    ((Nat.ceil (5 * μ₀ * (2 : ℝ) ^ ((m : ℝ) * ε)) + C2 * m + 1 + 1 : ℕ) : ℝ) ≤
      (5 * μ₀ + 1) * (2 : ℝ) ^ ((m : ℝ) * ε)
  hscale_R_half : ∀ m : ℕ, m₀ ≤ m →
    2 * (N + 1) * ((Nat.ceil (5 * μ₀ * (2 : ℝ) ^ ((m : ℝ) * ε)) + C2 * m + 1 + 1) *
      max 1 (Nat.floor ((2 : ℝ) ^ ((m : ℝ) * δ)))) ≤ (2 ^ m) / 2
  hscale_ℓ_le_div : ∀ m : ℕ, m₀ ≤ m →
    max 1 (Nat.floor ((2 : ℝ) ^ ((m : ℝ) * δ))) ≤ (2 ^ m) / (2 * N) ∧
    1 ≤ (2 ^ m) / (2 * N)

namespace DyadicParams

variable {D : ℕ} {α J Δ : ℝ} (p : DyadicParams D α J Δ)

def r (m : ℕ) : ℕ := 2 ^ m

def ℓ (m : ℕ) : ℕ := max 1 (Nat.floor ((2 : ℝ) ^ ((m : ℝ) * p.δ)))

def T (m : ℕ) : ℝ := (2 : ℝ) ^ ((m : ℝ) * p.ε)

def k_LR (m : ℕ) : ℕ := Nat.ceil (5 * p.μ₀ * p.T m) + p.C2 * m + 1

def R (m : ℕ) : ℕ := (p.k_LR m + 1) * p.ℓ m

lemma ℓ_ge_one (m : ℕ) : 1 ≤ p.ℓ m := le_max_left _ _

lemma T_ge_one (m : ℕ) : 1 ≤ p.T m := by
  unfold T
  exact Real.one_le_rpow (by norm_num) (mul_nonneg (Nat.cast_nonneg m) p.hε_pos.le)

lemma T_pos (m : ℕ) : 0 < p.T m := lt_of_lt_of_le zero_lt_one (p.T_ge_one m)

lemma r_pos (m : ℕ) : (0 : ℝ) < (r m : ℝ) := by unfold r; positivity

lemma r_ge_one (m : ℕ) : (1 : ℝ) ≤ (r m : ℝ) := by
  unfold r; exact_mod_cast Nat.one_le_two_pow

lemma r_cast (m : ℕ) : (r m : ℝ) = (2 : ℝ) ^ (m : ℝ) := by
  unfold r; rw [Nat.cast_pow, Nat.cast_ofNat, Real.rpow_natCast]

lemma T_eq_r_rpow (m : ℕ) : p.T m = (r m : ℝ) ^ p.ε := by
  rw [T, r_cast, ← Real.rpow_mul (by norm_num : (0 : ℝ) ≤ 2)]

lemma ℓ_le_r_rpow {m : ℕ} (hm : p.m₀ ≤ m) : (p.ℓ m : ℝ) ≤ (r m : ℝ) ^ p.δ := by
  have h2 := p.hscale_ℓ_lb m hm
  have hfl : 1 ≤ Nat.floor ((2 : ℝ) ^ ((m : ℝ) * p.δ)) :=
    Nat.le_floor (by norm_num; linarith)
  have heq : p.ℓ m = Nat.floor ((2 : ℝ) ^ ((m : ℝ) * p.δ)) := max_eq_right hfl
  rw [heq, r_cast, ← Real.rpow_mul (by norm_num : (0 : ℝ) ≤ 2)]
  exact Nat.floor_le (by positivity)

lemma r_rpow_le_two_mul_ℓ {m : ℕ} (hm : p.m₀ ≤ m) :
    (1 / 2 : ℝ) * (r m : ℝ) ^ p.δ ≤ (p.ℓ m : ℝ) := by
  have h2 := p.hscale_ℓ_lb m hm
  have hfl : 1 ≤ Nat.floor ((2 : ℝ) ^ ((m : ℝ) * p.δ)) := Nat.le_floor (by norm_num; linarith)
  have heq : p.ℓ m = Nat.floor ((2 : ℝ) ^ ((m : ℝ) * p.δ)) := max_eq_right hfl
  have hlt := Nat.lt_floor_add_one ((2 : ℝ) ^ ((m : ℝ) * p.δ))
  rw [heq, r_cast, ← Real.rpow_mul (by norm_num : (0 : ℝ) ≤ 2)]
  linarith

lemma R_le {m : ℕ} (hm : p.m₀ ≤ m) :
    (p.R m : ℝ) ≤ (5 * p.μ₀ + 1) * (r m : ℝ) ^ (p.δ + p.ε) := by
  have hk := p.hscale_kLR m hm
  have hℓ := p.ℓ_le_r_rpow hm
  have h1 : (p.R m : ℝ) = ((p.k_LR m + 1 : ℕ) : ℝ) * (p.ℓ m : ℝ) := by
    unfold R; push_cast; rfl
  rw [h1]
  have hT : (2 : ℝ) ^ ((m : ℝ) * p.ε) = (r m : ℝ) ^ p.ε := p.T_eq_r_rpow m
  have hμ := p.hμ₀_pos
  calc
    ((p.k_LR m + 1 : ℕ) : ℝ) * (p.ℓ m : ℝ)
        ≤ ((5 * p.μ₀ + 1) * (2 : ℝ) ^ ((m : ℝ) * p.ε)) * (r m : ℝ) ^ p.δ :=
          mul_le_mul (by simpa [k_LR, T] using hk) hℓ (Nat.cast_nonneg _) (by positivity)
    _ = (5 * p.μ₀ + 1) * ((r m : ℝ) ^ p.δ * (r m : ℝ) ^ p.ε) := by rw [hT]; ring
    _ = (5 * p.μ₀ + 1) * (r m : ℝ) ^ (p.δ + p.ε) := by
          rw [← Real.rpow_add (r_pos m)]

lemma two_pow_neg_kLR_mul_exp_le (m : ℕ) {t : ℝ} (ht : |t| ≤ p.T m) :
    (2 : ℝ) ^ (-(p.k_LR m : ℤ)) * Real.exp (3 * p.μ₀ * |t|) ≤ (r m : ℝ) ^ (-(p.C2 : ℝ)) := by
  have hexp3 : Real.exp 3 ≤ (2 : ℝ) ^ (5 : ℕ) := by
    have h1 : Real.exp 1 < 3 := lt_trans Real.exp_one_lt_d9 (by norm_num)
    have h2 : Real.exp 3 = (Real.exp 1) ^ 3 := by
      rw [← Real.exp_nat_mul]; norm_num
    rw [h2]
    have h3 : (Real.exp 1) ^ 3 ≤ (3 : ℝ) ^ 3 := pow_le_pow_left₀ (Real.exp_pos 1).le h1.le 3
    linarith [show (3 : ℝ) ^ 3 ≤ (2 : ℝ) ^ (5 : ℕ) by norm_num]
  have hlog : (3 : ℝ) ≤ 5 * Real.log 2 := by
    have h := Real.log_le_log (Real.exp_pos 3) hexp3
    rw [Real.log_exp, Real.log_pow] at h
    simpa using h
  have h1 : 3 * p.μ₀ * |t| ≤ Real.log 2 * (Nat.ceil (5 * p.μ₀ * p.T m) : ℝ) := by
    have hceil : 5 * p.μ₀ * p.T m ≤ (Nat.ceil (5 * p.μ₀ * p.T m) : ℝ) := Nat.le_ceil _
    have hlog_pos : 0 < Real.log 2 := Real.log_pos (by norm_num)
    have hμt : 0 ≤ p.μ₀ * |t| := mul_nonneg p.hμ₀_pos.le (abs_nonneg t)
    calc
      3 * p.μ₀ * |t| = 3 * (p.μ₀ * |t|) := by ring
      _ ≤ (5 * Real.log 2) * (p.μ₀ * |t|) := mul_le_mul_of_nonneg_right hlog hμt
      _ = Real.log 2 * (5 * p.μ₀ * |t|) := by ring
      _ ≤ Real.log 2 * (5 * p.μ₀ * p.T m) :=
            mul_le_mul_of_nonneg_left
              (mul_le_mul_of_nonneg_left ht (by have := p.hμ₀_pos; positivity)) hlog_pos.le
      _ ≤ Real.log 2 * (Nat.ceil (5 * p.μ₀ * p.T m) : ℝ) :=
            mul_le_mul_of_nonneg_left hceil hlog_pos.le
  have hexp_le : Real.exp (3 * p.μ₀ * |t|) ≤ (2 : ℝ) ^ (Nat.ceil (5 * p.μ₀ * p.T m)) := by
    calc
      Real.exp (3 * p.μ₀ * |t|)
          ≤ Real.exp (Real.log 2 * (Nat.ceil (5 * p.μ₀ * p.T m) : ℝ)) := Real.exp_le_exp.mpr h1
      _ = (2 : ℝ) ^ (Nat.ceil (5 * p.μ₀ * p.T m) : ℝ) := by
            rw [Real.rpow_def_of_pos (by norm_num : (0 : ℝ) < 2)]
      _ = (2 : ℝ) ^ (Nat.ceil (5 * p.μ₀ * p.T m)) := Real.rpow_natCast 2 _
  have hpow_split : (2 : ℝ) ^ (-(p.k_LR m : ℤ)) * (2 : ℝ) ^ (Nat.ceil (5 * p.μ₀ * p.T m)) ≤
      (2 : ℝ) ^ (-(p.C2 * m : ℤ)) := by
    unfold k_LR
    rw [← zpow_natCast (2 : ℝ) (Nat.ceil (5 * p.μ₀ * p.T m)),
      ← zpow_add₀ (by norm_num : (2 : ℝ) ≠ 0)]
    have hexp_le_z : -((Nat.ceil (5 * p.μ₀ * p.T m) + p.C2 * m + 1 : ℕ) : ℤ) +
        (Nat.ceil (5 * p.μ₀ * p.T m) : ℤ) ≤ -((p.C2 * m : ℕ) : ℤ) := by omega
    exact zpow_le_zpow_right₀ (by norm_num : (1 : ℝ) ≤ 2) hexp_le_z
  have hr_eq : (2 : ℝ) ^ (-((p.C2 * m : ℕ) : ℤ)) = (r m : ℝ) ^ (-(p.C2 : ℝ)) := by
    rw [r_cast, ← Real.rpow_mul (by norm_num : (0 : ℝ) ≤ 2), ← Real.rpow_intCast]
    congr 1
    push_cast; ring
  calc
    (2 : ℝ) ^ (-(p.k_LR m : ℤ)) * Real.exp (3 * p.μ₀ * |t|)
        ≤ (2 : ℝ) ^ (-(p.k_LR m : ℤ)) * (2 : ℝ) ^ (Nat.ceil (5 * p.μ₀ * p.T m)) := by gcongr
    _ ≤ (2 : ℝ) ^ (-((p.C2 * m : ℕ) : ℤ)) := hpow_split
    _ = (r m : ℝ) ^ (-(p.C2 : ℝ)) := hr_eq

end DyadicParams

/-- Elementary dyadic geometric series bound: `∑_{m ∈ [m₀, M)} (2^m)^{-1} ≤ 2`. -/
lemma geom_sum_dyadic_le_two (m₀ M : ℕ) :
    ∑ m ∈ Finset.Ico m₀ M, ((2 ^ m : ℕ) : ℝ) ^ (-(1 : ℝ)) ≤ 2 := by
  have hterm : ∀ m : ℕ, ((2 ^ m : ℕ) : ℝ) ^ (-(1 : ℝ)) = (1 / 2 : ℝ) ^ m := by
    intro m
    rw [Nat.cast_pow, Nat.cast_ofNat, Real.rpow_neg_one, ← inv_pow, one_div]
  simp_rw [hterm]
  have hsub : Finset.Ico m₀ M ⊆ Finset.range M := fun m hm =>
    Finset.mem_range.mpr (Finset.mem_Ico.mp hm).2
  calc
    ∑ m ∈ Finset.Ico m₀ M, (1 / 2 : ℝ) ^ m
        ≤ ∑ m ∈ Finset.range M, (1 / 2 : ℝ) ^ m :=
          Finset.sum_le_sum_of_subset_of_nonneg hsub (fun _ _ _ => by positivity)
    _ = ((1 / 2 : ℝ) ^ M - 1) / (1 / 2 - 1) := geom_sum_eq (by norm_num) M
    _ = 2 * (1 - (1 / 2 : ℝ) ^ M) := by ring
    _ ≤ 2 := by
          have : 0 ≤ (1 / 2 : ℝ) ^ M := by positivity
          linarith

/-- For any `c > 0`, `(2 : ℝ) ^ (m * c) ≥ (m * (c * Real.log 2)) ^ 2 / 2`. -/
private lemma two_rpow_ge_quad {c : ℝ} (hc : 0 < c) (m : ℕ) :
    ((m : ℝ) * (c * Real.log 2)) ^ 2 / 2 ≤ (2 : ℝ) ^ ((m : ℝ) * c) := by
  have hlog : 0 < Real.log 2 := Real.log_pos (by norm_num)
  have harg : 0 ≤ (m : ℝ) * (c * Real.log 2) := by positivity
  have hexp := Real.pow_div_factorial_le_exp ((m : ℝ) * (c * Real.log 2)) harg 2
  have heq : Real.exp ((m : ℝ) * (c * Real.log 2)) = (2 : ℝ) ^ ((m : ℝ) * c) := by
    rw [Real.rpow_def_of_pos (by norm_num : (0 : ℝ) < 2)]
    congr 1; ring
  rw [heq] at hexp
  simpa [Nat.factorial] using hexp

/-- For any `c > 0` and any `A B : ℝ`, eventually `A * m + B ≤ (2 : ℝ) ^ (m * c)`. -/
private lemma eventually_linear_le_two_rpow {c : ℝ} (hc : 0 < c) (A B : ℝ) :
    ∀ᶠ m : ℕ in Filter.atTop, A * (m : ℝ) + B ≤ (2 : ℝ) ^ ((m : ℝ) * c) := by
  have hlog : 0 < Real.log 2 := Real.log_pos (by norm_num)
  let a : ℝ := c * Real.log 2
  have ha : 0 < a := mul_pos hc hlog
  let M : ℕ := Nat.ceil (max 1 ((2 * (|A| + |B| + 1)) / a ^ 2)) + 1
  rw [Filter.eventually_atTop]
  refine ⟨M, fun m hm => ?_⟩
  have hm_ge : (1 : ℝ) ≤ (m : ℝ) := by
    have : 1 ≤ M := Nat.succ_le_succ (Nat.zero_le _)
    exact_mod_cast le_trans this hm
  have hm_big : 2 * (|A| + |B| + 1) / a ^ 2 ≤ (m : ℝ) := by
    have h1 : (2 * (|A| + |B| + 1)) / a ^ 2 ≤ (M : ℝ) := by
      have hc1 : max 1 ((2 * (|A| + |B| + 1)) / a ^ 2) ≤ (Nat.ceil (max 1 ((2 * (|A| + |B| + 1)) / a ^ 2)) : ℝ) :=
        Nat.le_ceil _
      have hc2 : (Nat.ceil (max 1 ((2 * (|A| + |B| + 1)) / a ^ 2)) : ℝ) ≤ (M : ℝ) := by
        exact_mod_cast Nat.le_succ _
      exact le_trans (le_max_right _ _) (le_trans hc1 hc2)
    exact le_trans h1 (by exact_mod_cast hm)
  have hquad := two_rpow_ge_quad hc m
  have ha2 : 0 < a ^ 2 := sq_pos_of_pos ha
  have hmul : 2 * (|A| + |B| + 1) ≤ (m : ℝ) * a ^ 2 := by
    rwa [div_le_iff₀ ha2] at hm_big
  have hlin : A * (m : ℝ) + B ≤ (|A| + |B| + 1) * (m : ℝ) := by
    have hA : A * (m : ℝ) ≤ |A| * (m : ℝ) :=
      mul_le_mul_of_nonneg_right (le_abs_self A) (Nat.cast_nonneg m)
    have hB : B ≤ |B| * (m : ℝ) := by
      calc
        B ≤ |B| := le_abs_self B
        _ = |B| * 1 := (mul_one _).symm
        _ ≤ |B| * (m : ℝ) := mul_le_mul_of_nonneg_left hm_ge (abs_nonneg B)
    nlinarith
  have hq : (|A| + |B| + 1) * (m : ℝ) ≤ ((m : ℝ) * a) ^ 2 / 2 := by
    have : 2 * ((|A| + |B| + 1) * (m : ℝ)) ≤ ((m : ℝ) * a) ^ 2 := by
      have := mul_le_mul_of_nonneg_right hmul (Nat.cast_nonneg (α := ℝ) m)
      nlinarith
    linarith
  exact le_trans hlin (le_trans hq hquad)

/-- Existence of uniform-in-`L` dyadic parameters whenever `D ≥ 1`, `α > 2D + 2`, `J > 0`, `Δ > 0`. -/
lemma exists_dyadicParams (D : ℕ) (hD : 0 < D) (α J Δ : ℝ)
    (hα : 2 * (D : ℝ) + 2 < α) (hJ : 0 < J) (hΔ : 0 < Δ) :
    Nonempty (DyadicParams D α J Δ) := by
  have hD_pos : (0 : ℝ) < (D : ℝ) := Nat.cast_pos.mpr hD
  have hD_ge1 : (1 : ℝ) ≤ (D : ℝ) := by exact_mod_cast hD
  let β : ℝ := 1 / 2
  let δ : ℝ := 1 / (10 * (D : ℝ))
  have hδ_pos : 0 < δ := by positivity
  have hα2D : 2 < α - 2 * (D : ℝ) := by linarith
  let η₀ : ℝ := (1 / 2) * δ * (α - 2 * (D : ℝ))
  have hη₀_pos : 0 < η₀ := by positivity
  let ε : ℝ := min (η₀ / (2 * (D : ℝ) + 2)) (1 / (40 * (D : ℝ) + 10))
  have hε_pos : 0 < ε := by positivity
  have hε_le1 : ε ≤ η₀ / (2 * (D : ℝ) + 2) := min_le_left _ _
  have hε_le2 : ε ≤ 1 / (40 * (D : ℝ) + 10) := min_le_right _ _
  have hstep_exp : (D : ℝ) * (δ + ε) + ε - δ * (α - (D : ℝ)) ≤ -η₀ := by
    have h1 : ((D : ℝ) + 1) * ε ≤ η₀ := by
      have hpos : (0 : ℝ) < 2 * (D : ℝ) + 2 := by positivity
      have hmul : (2 * (D : ℝ) + 2) * ε ≤ η₀ := (le_div_iff₀' hpos).mp hε_le1
      nlinarith
    have hid : (D : ℝ) * (δ + ε) + ε - δ * (α - (D : ℝ)) =
        -2 * η₀ + ((D : ℝ) + 1) * ε := by
      dsimp only [η₀]; ring
    linarith
  have hchain_base_exp : (3 * (D : ℝ) + β) * (δ + ε) + ε - (α - (D : ℝ) - β) ≤ -1 := by
    have h1 : (3 * (D : ℝ) + β) * δ ≤ 7 / 20 := by
      dsimp only [β, δ]
      have hden : (0 : ℝ) < 10 * (D : ℝ) := by positivity
      rw [mul_one_div, div_le_iff₀ hden]
      linarith
    have h2 : (3 * (D : ℝ) + β + 1) * ε ≤ 1 / 5 := by
      have hden : (0 : ℝ) < 40 * (D : ℝ) + 10 := by positivity
      have hmul : (40 * (D : ℝ) + 10) * ε ≤ 1 := by
        have := mul_le_mul_of_nonneg_left hε_le2 hden.le
        rwa [mul_one_div_cancel hden.ne'] at this
      dsimp only [β]
      nlinarith
    dsimp only [β] at h1 h2 ⊢
    nlinarith
  let N : ℕ := Nat.ceil ((2 * (D : ℝ) + β + 1) / η₀) + 1
  have hN_pos : 1 ≤ N := Nat.succ_le_succ (Nat.zero_le _)
  have hrem_exp : (2 * (D : ℝ) + β) - (N : ℝ) * η₀ ≤ -1 := by
    have hc : (2 * (D : ℝ) + β + 1) / η₀ ≤ (N : ℝ) :=
      le_trans (Nat.le_ceil _) (Nat.cast_le.mpr (Nat.le_succ _))
    have hmul : 2 * (D : ℝ) + β + 1 ≤ (N : ℝ) * η₀ := (div_le_iff₀ hη₀_pos).mp hc
    linarith
  let M_W : ℕ := Nat.ceil ((2 * (D : ℝ) + β + 1) / ε) + 1
  have htail_exp : (2 * (D : ℝ) + β) - ε * (M_W : ℝ) ≤ -1 := by
    have hc : (2 * (D : ℝ) + β + 1) / ε ≤ (M_W : ℝ) :=
      le_trans (Nat.le_ceil _) (Nat.cast_le.mpr (Nat.le_succ _))
    have hmul : 2 * (D : ℝ) + β + 1 ≤ ε * (M_W : ℝ) := by
      have := (div_le_iff₀ hε_pos).mp hc; linarith
    linarith
  obtain ⟨C_α, hC_α_pos, hC_α⟩ := sum_twoBody_containing_le D α (by linarith)
  obtain ⟨C_α_tail, hC_α_tail_pos, hC_α_tail⟩ := sum_twoBody_containing_strict_tail_le D α (by linarith)
  obtain ⟨C_αβ, hC_αβ_pos, hC_αβ⟩ := sum_twoBody_containing_le D (α - β) (by dsimp only [β]; linarith)
  obtain ⟨C_αβ_tail, hC_αβ_tail_pos, hC_αβ_tail⟩ :=
    sum_twoBody_containing_strict_tail_le D (α - β) (by dsimp only [β]; linarith)
  obtain ⟨C_W_tail, hC_W_tail_pos, hC_W_tail⟩ := filterW_tail_bound hΔ M_W
  let W_L1 : ℝ := ∫ t : ℝ, |filterW Δ t|
  have hW_L1_nn : 0 ≤ W_L1 := MeasureTheory.integral_nonneg fun _ => abs_nonneg _
  let μ₀ : ℝ := 4 * J * C_α
  have hμ₀_pos : 0 < μ₀ := by positivity
  let C2 : ℕ := Nat.ceil ((2 * (D : ℝ) + β) + ((N + 1 : ℕ) : ℝ) * ((D : ℝ) + ε) + 1) + 1
  have hloc_exp : (2 * (D : ℝ) + β) + ((N + 1 : ℕ) : ℝ) * ((D : ℝ) + ε) - (C2 : ℝ) ≤ -1 := by
    have hc : (2 * (D : ℝ) + β) + ((N + 1 : ℕ) : ℝ) * ((D : ℝ) + ε) + 1 ≤ (C2 : ℝ) :=
      le_trans (Nat.le_ceil _) (Nat.cast_le.mpr (Nat.le_succ _))
    linarith
  -- Find m₀ large enough for all 4 asymptotic scale inequalities!
  have hδ_lt : δ + ε < 1 / 2 := by
    have hδ_le : δ ≤ 1 / 10 := by
      dsimp only [δ]; rw [one_div_le (by positivity) (by norm_num)]; linarith
    have hε_le : ε ≤ 1 / 50 := by
      refine le_trans hε_le2 ?_
      rw [one_div_le (by positivity) (by norm_num)]; linarith
    linarith
  have hev1 : ∀ᶠ m : ℕ in Filter.atTop, (2 : ℝ) ≤ (2 : ℝ) ^ ((m : ℝ) * δ) := by
    filter_upwards [eventually_linear_le_two_rpow hδ_pos 0 2] with m hm
    simpa using hm
  have hev2 : ∀ᶠ m : ℕ in Filter.atTop,
      ((Nat.ceil (5 * μ₀ * (2 : ℝ) ^ ((m : ℝ) * ε)) + C2 * m + 1 + 1 : ℕ) : ℝ) ≤
        (5 * μ₀ + 1) * (2 : ℝ) ^ ((m : ℝ) * ε) := by
    filter_upwards [eventually_linear_le_two_rpow hε_pos (C2 : ℝ) 3] with m hm
    have hceil : (Nat.ceil (5 * μ₀ * (2 : ℝ) ^ ((m : ℝ) * ε)) : ℝ) <
        5 * μ₀ * (2 : ℝ) ^ ((m : ℝ) * ε) + 1 := Nat.ceil_lt_add_one (by positivity)
    push_cast
    linarith
  have hev3 : ∀ᶠ m : ℕ in Filter.atTop,
      (8 * ((N + 1 : ℕ) : ℝ) * (5 * μ₀ + 1)) + 4 ≤ (2 : ℝ) ^ ((m : ℝ) * (1 - (δ + ε))) := by
    have hc : 0 < 1 - (δ + ε) := by linarith
    filter_upwards [eventually_linear_le_two_rpow hc 0 (8 * ((N + 1 : ℕ) : ℝ) * (5 * μ₀ + 1) + 4)] with m hm
    simpa using hm
  have hev4 : ∀ᶠ m : ℕ in Filter.atTop,
      (4 * (N : ℝ)) ≤ (2 : ℝ) ^ ((m : ℝ) * (1 - δ)) := by
    have hc : 0 < 1 - δ := by linarith
    filter_upwards [eventually_linear_le_two_rpow hc 0 (4 * (N : ℝ))] with m hm
    simpa using hm
  have hall := (hev1.and hev2).and (hev3.and hev4)
  rw [Filter.eventually_atTop] at hall
  obtain ⟨m₀, hm₀⟩ := hall
  refine ⟨{
    β := β, hβ_eq := rfl
    δ := δ, hδ_pos := hδ_pos
    η₀ := η₀, hη₀_pos := hη₀_pos
    ε := ε, hε_pos := hε_pos
    N := N, hN_pos := hN_pos
    M_W := M_W
    C_α := C_α, hC_α_pos := hC_α_pos, hC_α := hC_α
    C_α_tail := C_α_tail, hC_α_tail_pos := hC_α_tail_pos
    hC_α_tail := fun L x R hR => le_trans (hC_α_tail L x R) (by
      refine mul_le_mul_of_nonneg_left ?_ hC_α_tail_pos.le
      have hRpos : (0 : ℝ) < (R : ℝ) := by exact_mod_cast Nat.lt_of_lt_of_le Nat.zero_lt_one hR
      exact Real.rpow_le_rpow_of_nonpos hRpos (by linarith) (by linarith))
    C_αβ := C_αβ, hC_αβ_pos := hC_αβ_pos, hC_αβ := hC_αβ
    C_αβ_tail := C_αβ_tail, hC_αβ_tail_pos := hC_αβ_tail_pos
    hC_αβ_tail := fun L x R hR => le_trans (hC_αβ_tail L x R) (by
      refine mul_le_mul_of_nonneg_left ?_ hC_αβ_tail_pos.le
      have hRpos : (0 : ℝ) < (R : ℝ) := by exact_mod_cast Nat.lt_of_lt_of_le Nat.zero_lt_one hR
      exact Real.rpow_le_rpow_of_nonpos hRpos (by linarith) (by dsimp only [β]; linarith))
    C_W_tail := C_W_tail, hC_W_tail_pos := hC_W_tail_pos, hC_W_tail := hC_W_tail
    W_L1 := W_L1, hW_L1_eq := rfl, hW_L1_nn := hW_L1_nn
    μ₀ := μ₀, hμ₀_eq := rfl, hμ₀_pos := hμ₀_pos
    C2 := C2, m₀ := m₀
    hstep_exp := hstep_exp, hchain_base_exp := hchain_base_exp
    hrem_exp := hrem_exp, htail_exp := htail_exp, hloc_exp := hloc_exp
    hscale_ℓ_lb := fun m hm => (hm₀ m hm).1.1
    hscale_kLR := fun m hm => (hm₀ m hm).1.2
    hscale_R_half := fun m hm => ?_
    hscale_ℓ_le_div := fun m hm => ?_ }⟩
  · have ⟨⟨h1, h2⟩, ⟨h3, _⟩⟩ := hm₀ m hm
    set L_m : ℕ := max 1 (Nat.floor ((2 : ℝ) ^ ((m : ℝ) * δ)))
    set K_m : ℕ := Nat.ceil (5 * μ₀ * (2 : ℝ) ^ ((m : ℝ) * ε)) + C2 * m + 1 + 1
    have hfl : L_m = Nat.floor ((2 : ℝ) ^ ((m : ℝ) * δ)) :=
      max_eq_right (Nat.le_floor (by norm_num; linarith))
    have hℓ_le : (L_m : ℝ) ≤ (2 : ℝ) ^ ((m : ℝ) * δ) := by
      rw [hfl]; exact Nat.floor_le (by positivity)
    have hK_le : (K_m : ℝ) ≤ (5 * μ₀ + 1) * (2 : ℝ) ^ ((m : ℝ) * ε) := h2
    have hreal : ((4 * (N + 1) * (K_m * L_m) + 2 : ℕ) : ℝ) ≤ ((2 ^ m : ℕ) : ℝ) := by
      have hprod : ((2 : ℝ) ^ ((m : ℝ) * (δ + ε))) * (2 : ℝ) ^ ((m : ℝ) * (1 - (δ + ε))) = ((2 ^ m : ℕ) : ℝ) := by
        rw [← Real.rpow_add (by norm_num : (0 : ℝ) < 2)]
        have : (m : ℝ) * (δ + ε) + (m : ℝ) * (1 - (δ + ε)) = (m : ℝ) := by ring
        rw [this, Real.rpow_natCast, Nat.cast_pow, Nat.cast_ofNat]
      have hge1 : (1 : ℝ) ≤ (2 : ℝ) ^ ((m : ℝ) * (δ + ε)) :=
        Real.one_le_rpow (by norm_num) (by positivity)
      have hKL : (K_m : ℝ) * (L_m : ℝ) ≤
          ((5 * μ₀ + 1) * (2 : ℝ) ^ ((m : ℝ) * ε)) * (2 : ℝ) ^ ((m : ℝ) * δ) :=
        mul_le_mul hK_le hℓ_le (Nat.cast_nonneg _) (by positivity)
      have hexp : (2 : ℝ) ^ ((m : ℝ) * ε) * (2 : ℝ) ^ ((m : ℝ) * δ) = (2 : ℝ) ^ ((m : ℝ) * (δ + ε)) := by
        rw [← Real.rpow_add (by norm_num : (0 : ℝ) < 2)]; congr 1; ring
      have hA : (4 * ((N + 1 : ℕ) : ℝ) * (5 * μ₀ + 1)) ≥ 0 := by positivity
      calc
        ((4 * (N + 1) * (K_m * L_m) + 2 : ℕ) : ℝ)
            = 4 * ((N + 1 : ℕ) : ℝ) * ((K_m : ℝ) * (L_m : ℝ)) + 2 := by push_cast; ring
        _ ≤ 4 * ((N + 1 : ℕ) : ℝ) * (((5 * μ₀ + 1) * (2 : ℝ) ^ ((m : ℝ) * ε)) * (2 : ℝ) ^ ((m : ℝ) * δ)) + 2 := by
              have := mul_le_mul_of_nonneg_left hKL (show (0 : ℝ) ≤ 4 * ((N + 1 : ℕ) : ℝ) by positivity)
              linarith
        _ = (4 * ((N + 1 : ℕ) : ℝ) * (5 * μ₀ + 1)) * (2 : ℝ) ^ ((m : ℝ) * (δ + ε)) + 2 := by
              rw [mul_assoc (5 * μ₀ + 1), hexp]; ring
        _ ≤ (8 * ((N + 1 : ℕ) : ℝ) * (5 * μ₀ + 1) + 4) * (2 : ℝ) ^ ((m : ℝ) * (δ + ε)) := by
              nlinarith
        _ ≤ (2 : ℝ) ^ ((m : ℝ) * (1 - (δ + ε))) * (2 : ℝ) ^ ((m : ℝ) * (δ + ε)) :=
              mul_le_mul_of_nonneg_right h3 (by positivity)
        _ = ((2 ^ m : ℕ) : ℝ) := by rw [mul_comm, hprod]
    have hnat : 4 * (N + 1) * (K_m * L_m) + 2 ≤ 2 ^ m := by exact_mod_cast hreal
    refine (Nat.le_div_iff_mul_le (by norm_num : 0 < 2)).mpr ?_
    have : 2 * (N + 1) * (K_m * L_m) * 2 = 4 * (N + 1) * (K_m * L_m) := by ring
    omega
  · have ⟨⟨h1, _⟩, ⟨_, h4⟩⟩ := hm₀ m hm
    set L_m : ℕ := max 1 (Nat.floor ((2 : ℝ) ^ ((m : ℝ) * δ)))
    have hfl : L_m = Nat.floor ((2 : ℝ) ^ ((m : ℝ) * δ)) :=
      max_eq_right (Nat.le_floor (by norm_num; linarith))
    have hℓ_le : (L_m : ℝ) ≤ (2 : ℝ) ^ ((m : ℝ) * δ) := by
      rw [hfl]; exact Nat.floor_le (by positivity)
    have hprod : (2 : ℝ) ^ ((m : ℝ) * δ) * (2 : ℝ) ^ ((m : ℝ) * (1 - δ)) = ((2 ^ m : ℕ) : ℝ) := by
      rw [← Real.rpow_add (by norm_num : (0 : ℝ) < 2)]
      have : (m : ℝ) * δ + (m : ℝ) * (1 - δ) = (m : ℝ) := by ring
      rw [this, Real.rpow_natCast, Nat.cast_pow, Nat.cast_ofNat]
    have hreal : ((2 * N * L_m + 2 * N : ℕ) : ℝ) ≤ ((2 ^ m : ℕ) : ℝ) := by
      have hge1 : (1 : ℝ) ≤ (2 : ℝ) ^ ((m : ℝ) * δ) := by linarith
      have hterm1 : (2 * (N : ℝ)) * (L_m : ℝ) ≤ (2 * (N : ℝ)) * (2 : ℝ) ^ ((m : ℝ) * δ) :=
        mul_le_mul_of_nonneg_left hℓ_le (by positivity)
      have hterm2 : (2 * (N : ℝ)) ≤ (2 * (N : ℝ)) * (2 : ℝ) ^ ((m : ℝ) * δ) := by
        calc
          (2 * (N : ℝ)) = (2 * (N : ℝ)) * 1 := (mul_one _).symm
          _ ≤ (2 * (N : ℝ)) * (2 : ℝ) ^ ((m : ℝ) * δ) :=
                mul_le_mul_of_nonneg_left hge1 (by positivity)
      calc
        ((2 * N * L_m + 2 * N : ℕ) : ℝ)
            = (2 * (N : ℝ)) * (L_m : ℝ) + (2 * (N : ℝ)) := by push_cast; ring
        _ ≤ (2 * (N : ℝ)) * (2 : ℝ) ^ ((m : ℝ) * δ) + (2 * (N : ℝ)) * (2 : ℝ) ^ ((m : ℝ) * δ) :=
              add_le_add hterm1 hterm2
        _ = (4 * (N : ℝ)) * (2 : ℝ) ^ ((m : ℝ) * δ) := by ring
        _ ≤ (2 : ℝ) ^ ((m : ℝ) * (1 - δ)) * (2 : ℝ) ^ ((m : ℝ) * δ) :=
              mul_le_mul_of_nonneg_right h4 (by positivity)
        _ = ((2 ^ m : ℕ) : ℝ) := by rw [mul_comm, hprod]
    have hnat : 2 * N * L_m + 2 * N ≤ 2 ^ m := by exact_mod_cast hreal
    have h2N : 0 < 2 * N := by omega
    constructor
    · refine (Nat.le_div_iff_mul_le h2N).mpr ?_
      calc
        L_m * (2 * N) = 2 * N * L_m := mul_comm _ _
        _ ≤ 2 * N * L_m + 2 * N := Nat.le_add_right _ _
        _ ≤ 2 ^ m := hnat
    · refine (Nat.le_div_iff_mul_le h2N).mpr ?_
      calc
        1 * (2 * N) = 2 * N := one_mul _
        _ ≤ 2 * N * L_m + 2 * N := Nat.le_add_left _ _
        _ ≤ 2 ^ m := hnat

end

end PC002703.ScaleParams
end Module_ScaleParams

/-! ### Inlined from Duhamel.lean -/
section Module_Duhamel
namespace PC002703.Duhamel

open scoped BigOperators ComplexOrder
open PC002703 PC002703.Lattice PC002703.CStar PC002703.LiebRobinson PC002703.TreeSum

noncomputable section

variable {D L q : ℕ}

section BasisAndParamContinuity

/-- Entrywise evaluation of a finite sum of `Operator D L q`. -/
lemma cstar_sum_apply {ι : Type*} (s : Finset ι) (f : ι → Operator D L q)
    (i j : Configuration D L q) :
    (∑ x ∈ s, f x) i j = ∑ x ∈ s, (f x) i j := by
  classical
  induction s using Finset.induction_on with
  | empty => simp [CStarMatrix.zero_apply]
  | @insert a s ha ih =>
    rw [Finset.sum_insert ha, Finset.sum_insert ha, CStarMatrix.add_apply, ih]

/-- Matrix entry of an `Operator D L q` (avoids coercion unfolding issues). -/
def opEntry (a b : Configuration D L q) (A : Operator D L q) : ℂ :=
  (CStarMatrix.ofMatrix.symm A) a b

/-- Standard matrix-unit basis element of `Operator D L q`. -/
def basisOp (a b : Configuration D L q) : Operator D L q :=
  CStarMatrix.ofMatrix (Matrix.of fun i j => if i = a ∧ j = b then (1 : ℂ) else 0)

lemma op_eq_sum_basisOp (A : Operator D L q) :
    A = ∑ a : Configuration D L q, ∑ b : Configuration D L q, (opEntry a b A) • basisOp a b := by
  ext i j
  have h1 : (∑ a : Configuration D L q, ∑ b : Configuration D L q,
      (opEntry a b A) • basisOp a b) i j =
      ∑ a : Configuration D L q, ∑ b : Configuration D L q,
        if i = a ∧ j = b then opEntry a b A else 0 := by
    rw [cstar_sum_apply]
    refine Finset.sum_congr rfl fun a _ => ?_
    rw [cstar_sum_apply]
    refine Finset.sum_congr rfl fun b _ => ?_
    rw [CStarMatrix.smul_apply, basisOp, CStarMatrix.ofMatrix_apply, Matrix.of_apply, smul_eq_mul]
    split_ifs <;> simp
  rw [h1]
  rw [Finset.sum_eq_single i]
  · rw [Finset.sum_eq_single j]
    · simp [opEntry]
    · intro b _ hbj
      have hne : ¬ (i = i ∧ j = b) := fun h => hbj h.2.symm
      rw [if_neg hne]
    · intro hj; exact absurd (Finset.mem_univ j) hj
  · intro a _ hai
    refine Finset.sum_eq_zero fun b _ => ?_
    have hne : ¬ (i = a ∧ j = b) := fun h => hai h.1.symm
    rw [if_neg hne]
  · intro hi; exact absurd (Finset.mem_univ i) hi

lemma continuous_entry (a b : Configuration D L q) :
    Continuous (opEntry a b : Operator D L q → ℂ) := by
  let Lmapℂ : Operator D L q →ₗ[ℂ] ℂ :=
    { toFun := opEntry a b
      map_add' := fun _ _ => rfl
      map_smul' := fun _ _ => rfl }
  exact (LinearMap.toContinuousLinearMap Lmapℂ).continuous

lemma continuousOn_evolve_param {S : Set ℝ} {H A : ℝ → Operator D L q}
    (hH : ContinuousOn H S) (hA : ContinuousOn A S) :
    ContinuousOn (fun p : ℝ × ℝ => evolve (H p.1) p.2 (A p.1)) (S ×ˢ Set.univ) := by
  have hH1 : ContinuousOn (fun p : ℝ × ℝ => H p.1) (S ×ˢ Set.univ) :=
    hH.comp continuous_fst.continuousOn (fun _ hp => hp.1)
  have hA1 : ContinuousOn (fun p : ℝ × ℝ => A p.1) (S ×ˢ Set.univ) :=
    hA.comp continuous_fst.continuousOn (fun _ hp => hp.1)
  have ht : ContinuousOn (fun p : ℝ × ℝ => Complex.I * (p.2 : ℂ)) (S ×ˢ Set.univ) :=
    (continuous_const.mul (Complex.continuous_ofReal.comp continuous_snd)).continuousOn
  have h1 : ContinuousOn (fun p : ℝ × ℝ => NormedSpace.exp ((Complex.I * (p.2 : ℂ)) • H p.1))
      (S ×ˢ Set.univ) :=
    (NormedSpace.exp_continuous (𝔸 := Operator D L q)).comp_continuousOn (ht.smul hH1)
  have h2 : ContinuousOn (fun p : ℝ × ℝ => NormedSpace.exp ((-(Complex.I * (p.2 : ℂ))) • H p.1))
      (S ×ˢ Set.univ) :=
    (NormedSpace.exp_continuous (𝔸 := Operator D L q)).comp_continuousOn (ht.neg.smul hH1)
  exact (h1.mul hA1).mul h2

lemma continuousOn_evolve_triple {S : Set ℝ} {H A : ℝ → Operator D L q}
    (hH : ContinuousOn H S) (hA : ContinuousOn A S) :
    ContinuousOn (fun z : (ℝ × ℝ) × ℝ => evolve (H z.1.1) z.2 (A z.1.1))
      ((S ×ˢ Set.univ) ×ˢ Set.univ) := by
  have hH1 : ContinuousOn (fun z : (ℝ × ℝ) × ℝ => H z.1.1) ((S ×ˢ Set.univ) ×ˢ Set.univ) :=
    hH.comp (continuous_fst.comp continuous_fst).continuousOn (fun _ hz => hz.1.1)
  have hA1 : ContinuousOn (fun z : (ℝ × ℝ) × ℝ => A z.1.1) ((S ×ˢ Set.univ) ×ˢ Set.univ) :=
    hA.comp (continuous_fst.comp continuous_fst).continuousOn (fun _ hz => hz.1.1)
  have ht : ContinuousOn (fun z : (ℝ × ℝ) × ℝ => Complex.I * (z.2 : ℂ)) ((S ×ˢ Set.univ) ×ˢ Set.univ) :=
    (continuous_const.mul (Complex.continuous_ofReal.comp continuous_snd)).continuousOn
  have h1 : ContinuousOn (fun z : (ℝ × ℝ) × ℝ => NormedSpace.exp ((Complex.I * (z.2 : ℂ)) • H z.1.1))
      ((S ×ˢ Set.univ) ×ˢ Set.univ) :=
    (NormedSpace.exp_continuous (𝔸 := Operator D L q)).comp_continuousOn (ht.smul hH1)
  have h2 : ContinuousOn (fun z : (ℝ × ℝ) × ℝ => NormedSpace.exp ((-(Complex.I * (z.2 : ℂ))) • H z.1.1))
      ((S ×ˢ Set.univ) ×ˢ Set.univ) :=
    (NormedSpace.exp_continuous (𝔸 := Operator D L q)).comp_continuousOn (ht.neg.smul hH1)
  exact (h1.mul hA1).mul h2

lemma continuousOn_intervalIntegral_param {S : Set ℝ} (hS : IsCompact S)
    {F : ℝ → ℝ → ℝ → Operator D L q}
    (hF : ContinuousOn (fun p : (ℝ × ℝ) × ℝ => F p.1.1 p.1.2 p.2) ((S ×ˢ Set.univ) ×ˢ Set.univ)) :
    ContinuousOn (fun p : ℝ × ℝ => ∫ u in (0 : ℝ)..p.2, F p.1 p.2 u) (S ×ˢ Set.univ) := by
  intro p₀ hp₀
  rcases p₀ with ⟨s₀, t₀⟩
  let M : ℝ := |t₀| + 1
  have hM_pos : 0 < M := by positivity
  let K_t : Set ℝ := Set.Icc (-M) M
  have hKt_comp : IsCompact K_t := isCompact_Icc
  let K : Set ((ℝ × ℝ) × ℝ) := (S ×ˢ K_t) ×ˢ K_t
  have hK_comp : IsCompact K := (hS.prod hKt_comp).prod hKt_comp
  have hK_sub : K ⊆ (S ×ˢ Set.univ) ×ˢ Set.univ := fun _ h => ⟨⟨h.1.1, trivial⟩, trivial⟩
  have hF_K : ContinuousOn (fun z : (ℝ × ℝ) × ℝ => F z.1.1 z.1.2 z.2) K := hF.mono hK_sub
  obtain ⟨B₀, hB₀⟩ := hK_comp.exists_bound_of_continuousOn hF_K
  let B : ℝ := max B₀ 1
  have hB_pos : 0 < B := lt_of_lt_of_le zero_lt_one (le_max_right _ _)
  have hF_bound : ∀ z ∈ K, ‖F z.1.1 z.1.2 z.2‖ ≤ B := fun z hz =>
    le_trans (hB₀ z hz) (le_max_left _ _)
  have hF_unif : UniformContinuousOn (fun z : (ℝ × ℝ) × ℝ => F z.1.1 z.1.2 z.2) K :=
    hK_comp.uniformContinuousOn_of_continuous hF_K
  rw [Metric.continuousWithinAt_iff]
  intro ε hε
  rw [Metric.uniformContinuousOn_iff] at hF_unif
  obtain ⟨δ₁, hδ₁, hδ₁_bound⟩ := hF_unif (ε / (2 * M)) (by positivity)
  let δ : ℝ := min (min δ₁ (ε / (2 * B))) (1 / 2)
  have hδ_pos : 0 < δ := by positivity
  refine ⟨δ, hδ_pos, fun p hp hpd => ?_⟩
  rcases p with ⟨s, t⟩
  have hdist_t : dist t t₀ < δ := lt_of_le_of_lt (le_max_right _ _) hpd
  have hdt_half : |t - t₀| < 1 / 2 := by
    rw [Real.dist_eq] at hdist_t
    exact lt_of_lt_of_le hdist_t (min_le_right _ _)
  have ht₀_mem : t₀ ∈ K_t := by
    refine ⟨?_, ?_⟩
    · have := neg_abs_le t₀; dsimp only [M]; linarith
    · have := le_abs_self t₀; dsimp only [M]; linarith
  have ht_mem : t ∈ K_t := by
    have ht_abs : |t| ≤ M := by
      have : |t| ≤ |t - t₀| + |t₀| := by
        simpa [sub_eq_add_neg] using abs_add_le (t - t₀) t₀
      dsimp only [M]; linarith
    exact abs_le.mp ht_abs
  have h0_mem : (0 : ℝ) ∈ K_t := ⟨by linarith, by linarith⟩
  have hF_int_0t0 : IntervalIntegrable (fun u => F s t u) MeasureTheory.volume 0 t₀ := by
    refine ContinuousOn.intervalIntegrable ?_
    have hsub : Set.uIcc 0 t₀ ⊆ K_t := Set.uIcc_subset_Icc h0_mem ht₀_mem
    have hcomp : ContinuousOn (fun u => ((s, t), u)) (Set.uIcc 0 t₀) :=
      (continuousOn_const.prodMk continuousOn_id)
    exact hF_K.comp hcomp fun u hu => ⟨⟨hp.1, ht_mem⟩, hsub hu⟩
  have hF_int_t0t : IntervalIntegrable (fun u => F s t u) MeasureTheory.volume t₀ t := by
    refine ContinuousOn.intervalIntegrable ?_
    have hsub : Set.uIcc t₀ t ⊆ K_t := Set.uIcc_subset_Icc ht₀_mem ht_mem
    have hcomp : ContinuousOn (fun u => ((s, t), u)) (Set.uIcc t₀ t) :=
      (continuousOn_const.prodMk continuousOn_id)
    exact hF_K.comp hcomp fun u hu => ⟨⟨hp.1, ht_mem⟩, hsub hu⟩
  have hF0_int_0t0 : IntervalIntegrable (fun u => F s₀ t₀ u) MeasureTheory.volume 0 t₀ := by
    refine ContinuousOn.intervalIntegrable ?_
    have hsub : Set.uIcc 0 t₀ ⊆ K_t := Set.uIcc_subset_Icc h0_mem ht₀_mem
    have hcomp : ContinuousOn (fun u => ((s₀, t₀), u)) (Set.uIcc 0 t₀) :=
      (continuousOn_const.prodMk continuousOn_id)
    exact hF_K.comp hcomp fun u hu => ⟨⟨hp₀.1, ht₀_mem⟩, hsub hu⟩
  have hsplit : (∫ u in (0 : ℝ)..t, F s t u) - (∫ u in (0 : ℝ)..t₀, F s₀ t₀ u) =
      (∫ u in (0 : ℝ)..t₀, (F s t u - F s₀ t₀ u)) + (∫ u in t₀..t, F s t u) := by
    rw [← intervalIntegral.integral_add_adjacent_intervals hF_int_0t0 hF_int_t0t,
      intervalIntegral.integral_sub hF_int_0t0 hF0_int_0t0]
    abel
  rw [dist_eq_norm, hsplit]
  have hpart1 : ‖∫ u in (0 : ℝ)..t₀, (F s t u - F s₀ t₀ u)‖ ≤ (ε / (2 * M)) * |t₀ - 0| := by
    refine intervalIntegral.norm_integral_le_of_norm_le_const fun u hu => ?_
    have huKt : u ∈ K_t := Set.uIcc_subset_Icc h0_mem ht₀_mem (Set.uIoc_subset_uIcc hu)
    have hdist_z : dist ((s, t), u) ((s₀, t₀), u) < δ₁ := by
      have h1 : dist ((s, t), u) ((s₀, t₀), u) = dist (s, t) (s₀, t₀) := by simp [Prod.dist_eq]
      rw [h1]
      exact lt_of_lt_of_le hpd (le_trans (min_le_left _ _) (min_le_left _ _))
    have hbd := hδ₁_bound ((s, t), u) ⟨⟨hp.1, ht_mem⟩, huKt⟩
      ((s₀, t₀), u) ⟨⟨hp₀.1, ht₀_mem⟩, huKt⟩ hdist_z
    rw [dist_eq_norm] at hbd
    exact hbd.le
  have hpart2 : ‖∫ u in t₀..t, F s t u‖ ≤ B * |t - t₀| := by
    refine intervalIntegral.norm_integral_le_of_norm_le_const fun u hu => ?_
    have huKt : u ∈ K_t := Set.uIcc_subset_Icc ht₀_mem ht_mem (Set.uIoc_subset_uIcc hu)
    exact hF_bound ((s, t), u) ⟨⟨hp.1, ht_mem⟩, huKt⟩
  have h1_lt : (ε / (2 * M)) * |t₀ - 0| < ε / 2 := by
    rw [sub_zero]
    have hltM : |t₀| < M := by dsimp only [M]; linarith
    calc
      (ε / (2 * M)) * |t₀| < (ε / (2 * M)) * M :=
        mul_lt_mul_of_pos_left hltM (by positivity)
      _ = ε / 2 := by field_simp [hM_pos.ne']
  have h2_lt : B * |t - t₀| < ε / 2 := by
    have hdt : |t - t₀| < ε / (2 * B) := by
      rw [Real.dist_eq] at hdist_t
      exact lt_of_lt_of_le hdist_t (le_trans (min_le_left _ _) (min_le_right _ _))
    calc
      B * |t - t₀| < B * (ε / (2 * B)) := mul_lt_mul_of_pos_left hdt hB_pos
      _ = ε / 2 := by field_simp [hB_pos.ne']
  calc
    ‖(∫ u in (0 : ℝ)..t₀, (F s t u - F s₀ t₀ u)) + ∫ u in t₀..t, F s t u‖
        ≤ ‖∫ u in (0 : ℝ)..t₀, (F s t u - F s₀ t₀ u)‖ + ‖∫ u in t₀..t, F s t u‖ := norm_add_le _ _
    _ ≤ (ε / (2 * M)) * |t₀ - 0| + B * |t - t₀| := add_le_add hpart1 hpart2
    _ < ε / 2 + ε / 2 := add_lt_add h1_lt h2_lt
    _ = ε := add_halves ε

def starCLM : Operator D L q →L[ℝ] Operator D L q :=
  { toLinearMap :=
      { toFun := star
        map_add' := star_add
        map_smul' := fun r M => by
          change star (r • M) = r • star M
          rw [real_smul_eq_complex_smul, real_smul_eq_complex_smul, star_smul, Complex.star_def,
            Complex.conj_ofReal] }
    cont := continuous_star }

lemma isSelfAdjoint_intervalIntegral {f : ℝ → Operator D L q} {a b : ℝ}
    (hint : IntervalIntegrable f MeasureTheory.volume a b)
    (hf : ∀ u, IsSelfAdjoint (f u)) :
    IsSelfAdjoint (∫ u in a..b, f u) := by
  rw [IsSelfAdjoint]
  change (starCLM (D := D) (L := L) (q := q)) (∫ u in a..b, f u) = ∫ u in a..b, f u
  rw [← starCLM.intervalIntegral_comp_comm hint]
  refine intervalIntegral.integral_congr fun u _ => (hf u).star_eq

lemma isSelfAdjoint_integral {μ : MeasureTheory.Measure ℝ} {f : ℝ → Operator D L q}
    (hint : MeasureTheory.Integrable f μ)
    (hf : ∀ u, IsSelfAdjoint (f u)) :
    IsSelfAdjoint (∫ u, f u ∂μ) := by
  rw [IsSelfAdjoint]
  change (starCLM (D := D) (L := L) (q := q)) (∫ u, f u ∂μ) = ∫ u, f u ∂μ
  rw [← starCLM.integral_comp_comm hint]
  refine MeasureTheory.integral_congr_ae (Filter.Eventually.of_forall fun u => (hf u).star_eq)

lemma isSelfAdjoint_setIntegral {s : Set ℝ} {f : ℝ → Operator D L q}
    (hint : MeasureTheory.IntegrableOn f s)
    (hf : ∀ u, IsSelfAdjoint (f u)) :
    IsSelfAdjoint (∫ u in s, f u) :=
  isSelfAdjoint_integral hint hf

lemma isSupportedOn_setIntegral (hq : 0 < q) {X : Finset (Site D L)} {s : Set ℝ}
    {f : ℝ → Operator D L q}
    (hint : MeasureTheory.IntegrableOn f s)
    (hf : ∀ u, IsSupportedOn X (f u)) :
    IsSupportedOn X (∫ u in s, f u) :=
  isSupportedOn_integral hq hint hf

end BasisAndParamContinuity

section DuhamelRecursion

def duhamelStep (H_short H_long : Operator D L q)
    (F : ℝ → Operator D L q → Operator D L q) (t : ℝ) (A : Operator D L q) : Operator D L q :=
  ∫ u in (0 : ℝ)..t, F (t - u) (Complex.I • CStar.comm H_long (evolve H_short u A))

def duhamelTerm (H_short H_long : Operator D L q) :
    ℕ → ℝ → Operator D L q → Operator D L q
  | 0 => evolve H_short
  | k + 1 => duhamelStep H_short H_long (duhamelTerm H_short H_long k)

def duhamelRem (H_short H_long : Operator D L q) :
    ℕ → ℝ → Operator D L q → Operator D L q
  | 0 => evolve (H_short + H_long)
  | k + 1 => duhamelStep H_short H_long (duhamelRem H_short H_long k)

private lemma evolve_add_op (H : Operator D L q) (t : ℝ) (A B : Operator D L q) :
    evolve H t (A + B) = evolve H t A + evolve H t B := by
  simp only [evolve, mul_add, add_mul]

private lemma evolve_smul_op (H : Operator D L q) (t : ℝ) (c : ℂ) (A : Operator D L q) :
    evolve H t (c • A) = c • evolve H t A := by
  simp only [evolve, mul_smul_comm, smul_mul_assoc]

private lemma comm_add_right (H A B : Operator D L q) :
    CStar.comm H (A + B) = CStar.comm H A + CStar.comm H B := by
  simp only [CStar.comm, mul_add, add_mul]; abel

private lemma comm_smul_right (H : Operator D L q) (c : ℂ) (A : Operator D L q) :
    CStar.comm H (c • A) = c • CStar.comm H A := by
  simp only [CStar.comm, mul_smul_comm, smul_mul_assoc, smul_sub]

/-- Simultaneous continuity in `(s, t)` on `S ×ˢ Set.univ` (compact `S`) and linearity in `A`
for `duhamelTerm`. -/
lemma duhamelTerm_param_props (k : ℕ) :
    (∀ (S : Set ℝ), IsCompact S →
      ∀ (H_short H_long A : ℝ → Operator D L q),
        ContinuousOn H_short S → ContinuousOn H_long S → ContinuousOn A S →
        ContinuousOn (fun p : ℝ × ℝ => duhamelTerm (H_short p.1) (H_long p.1) k p.2 (A p.1))
          (S ×ˢ Set.univ)) ∧
    (∀ (H_short H_long : Operator D L q) (t : ℝ) (A B : Operator D L q),
      duhamelTerm H_short H_long k t (A + B) =
        duhamelTerm H_short H_long k t A + duhamelTerm H_short H_long k t B) ∧
    (∀ (H_short H_long : Operator D L q) (t : ℝ) (c : ℂ) (A : Operator D L q),
      duhamelTerm H_short H_long k t (c • A) = c • duhamelTerm H_short H_long k t A) := by
  induction k with
  | zero =>
    refine ⟨?_, ?_, ?_⟩
    · intro S _ H_short _ A hHs _ hA
      exact continuousOn_evolve_param hHs hA
    · intro H_short _ t A B; exact evolve_add_op H_short t A B
    · intro H_short _ t c A; exact evolve_smul_op H_short t c A
  | succ k ih =>
    rcases ih with ⟨ih_cont, ih_add, ih_smul⟩
    have ih_sum : ∀ (s : Finset (Configuration D L q)) (H_short H_long : Operator D L q) (t : ℝ)
        (f : Configuration D L q → Operator D L q),
        duhamelTerm H_short H_long k t (∑ i ∈ s, f i) =
          ∑ i ∈ s, duhamelTerm H_short H_long k t (f i) := by
      intro s H_short H_long t f
      induction s using Finset.induction_on with
      | empty =>
        have h0 : duhamelTerm H_short H_long k t 0 = 0 := by
          have := ih_smul H_short H_long t 0 0
          simpa using this
        simpa using h0
      | @insert i s hi ihs =>
        rw [Finset.sum_insert hi, Finset.sum_insert hi, ih_add, ihs]
    have hcont : ∀ (S : Set ℝ), IsCompact S →
        ∀ (H_short H_long A : ℝ → Operator D L q),
          ContinuousOn H_short S → ContinuousOn H_long S → ContinuousOn A S →
          ContinuousOn (fun p : ℝ × ℝ => duhamelTerm (H_short p.1) (H_long p.1) (k + 1) p.2 (A p.1))
            (S ×ˢ Set.univ) := by
      intro S hS H_short H_long A hHs hHl hA
      have hF : ContinuousOn (fun z : (ℝ × ℝ) × ℝ =>
          duhamelTerm (H_short z.1.1) (H_long z.1.1) k (z.1.2 - z.2)
            (Complex.I • CStar.comm (H_long z.1.1) (evolve (H_short z.1.1) z.2 (A z.1.1))))
          ((S ×ˢ Set.univ) ×ˢ Set.univ) := by
        have hdecomp : (fun z : (ℝ × ℝ) × ℝ =>
            duhamelTerm (H_short z.1.1) (H_long z.1.1) k (z.1.2 - z.2)
              (Complex.I • CStar.comm (H_long z.1.1) (evolve (H_short z.1.1) z.2 (A z.1.1)))) =
          (fun z : (ℝ × ℝ) × ℝ =>
            ∑ a : Configuration D L q, ∑ b : Configuration D L q,
              (opEntry a b (Complex.I • CStar.comm (H_long z.1.1) (evolve (H_short z.1.1) z.2 (A z.1.1)))) •
                duhamelTerm (H_short z.1.1) (H_long z.1.1) k (z.1.2 - z.2) (basisOp a b)) := by
          funext z
          conv_lhs => rw [op_eq_sum_basisOp (Complex.I • CStar.comm (H_long z.1.1) (evolve (H_short z.1.1) z.2 (A z.1.1)))]
          rw [ih_sum]
          refine Finset.sum_congr rfl fun a _ => ?_
          rw [ih_sum]
          refine Finset.sum_congr rfl fun b _ => ?_
          rw [ih_smul]
        rw [hdecomp]
        have hinner_cont : ContinuousOn (fun z : (ℝ × ℝ) × ℝ =>
            Complex.I • CStar.comm (H_long z.1.1) (evolve (H_short z.1.1) z.2 (A z.1.1)))
            ((S ×ˢ Set.univ) ×ˢ Set.univ) := by
          have hev := continuousOn_evolve_triple hHs hA
          have hHl' : ContinuousOn (fun z : (ℝ × ℝ) × ℝ => H_long z.1.1)
              ((S ×ˢ Set.univ) ×ˢ Set.univ) :=
            hHl.comp (continuous_fst.comp continuous_fst).continuousOn (fun _ hz => hz.1.1)
          exact ((hHl'.mul hev).sub (hev.mul hHl')).const_smul Complex.I
        refine continuousOn_finset_sum _ fun a _ => continuousOn_finset_sum _ fun b _ => ?_
        have hcoeff : ContinuousOn (fun z : (ℝ × ℝ) × ℝ =>
            opEntry a b (Complex.I • CStar.comm (H_long z.1.1) (evolve (H_short z.1.1) z.2 (A z.1.1))))
            ((S ×ˢ Set.univ) ×ˢ Set.univ) :=
          (continuous_entry a b).comp_continuousOn hinner_cont
        have hbasis : ContinuousOn (fun z : (ℝ × ℝ) × ℝ =>
            duhamelTerm (H_short z.1.1) (H_long z.1.1) k (z.1.2 - z.2) (basisOp a b))
            ((S ×ˢ Set.univ) ×ˢ Set.univ) :=
          (ih_cont S hS H_short H_long (fun _ => basisOp a b) hHs hHl continuousOn_const).comp
            ((continuous_fst.comp continuous_fst).prodMk
              ((continuous_snd.comp continuous_fst).sub continuous_snd)).continuousOn
            (fun _ hz => ⟨hz.1.1, trivial⟩)
        exact hcoeff.smul hbasis
      exact continuousOn_intervalIntegral_param (F := fun s t u =>
        duhamelTerm (H_short s) (H_long s) k (t - u)
          (Complex.I • CStar.comm (H_long s) (evolve (H_short s) u (A s)))) hS hF
    have hcont_u : ∀ (H_short H_long A : Operator D L q) (t : ℝ),
        Continuous (fun u : ℝ =>
          duhamelTerm H_short H_long k (t - u) (Complex.I • CStar.comm H_long (evolve H_short u A))) := by
      intro H_short H_long A t
      have hdecomp : (fun u : ℝ =>
          duhamelTerm H_short H_long k (t - u) (Complex.I • CStar.comm H_long (evolve H_short u A))) =
        (fun u : ℝ => ∑ a : Configuration D L q, ∑ b : Configuration D L q,
          (opEntry a b (Complex.I • CStar.comm H_long (evolve H_short u A))) •
            duhamelTerm H_short H_long k (t - u) (basisOp a b)) := by
        funext u
        conv_lhs => rw [op_eq_sum_basisOp (Complex.I • CStar.comm H_long (evolve H_short u A))]
        rw [ih_sum]
        refine Finset.sum_congr rfl fun a _ => ?_
        rw [ih_sum]
        refine Finset.sum_congr rfl fun b _ => ?_
        rw [ih_smul]
      rw [hdecomp]
      have hev : Continuous (fun u : ℝ => evolve H_short u A) :=
        continuous_iff_continuousAt.mpr fun u => (hasDerivAt_evolve H_short A u).continuousAt
      have hcomm : Continuous (fun u : ℝ => Complex.I • CStar.comm H_long (evolve H_short u A)) :=
        (((continuous_mul_op_left H_long).comp hev).sub ((continuous_mul_op_right H_long).comp hev)).const_smul Complex.I
      refine continuous_finsetSum _ fun a _ => continuous_finsetSum _ fun b _ => ?_
      have hcoeff : Continuous (fun u : ℝ => opEntry a b (Complex.I • CStar.comm H_long (evolve H_short u A))) :=
        (continuous_entry a b).comp hcomm
      have hbas_on := ih_cont ({0} : Set ℝ) isCompact_singleton (fun _ => H_short) (fun _ => H_long)
        (fun _ => basisOp a b) continuousOn_const continuousOn_const continuousOn_const
      have hbas : Continuous (fun u : ℝ => duhamelTerm H_short H_long k (t - u) (basisOp a b)) :=
        continuousOn_univ.mp (hbas_on.comp
          (continuousOn_const.prodMk (continuous_const.sub continuous_id).continuousOn)
          (fun _ _ => ⟨rfl, trivial⟩))
      exact hcoeff.smul hbas
    refine ⟨hcont, ?_, ?_⟩
    · intro H_short H_long t A B
      unfold duhamelTerm duhamelStep
      have hfun : (fun u => duhamelTerm H_short H_long k (t - u)
          (Complex.I • CStar.comm H_long (evolve H_short u (A + B)))) =
        (fun u => duhamelTerm H_short H_long k (t - u)
            (Complex.I • CStar.comm H_long (evolve H_short u A)) +
          duhamelTerm H_short H_long k (t - u)
            (Complex.I • CStar.comm H_long (evolve H_short u B))) := by
        funext u
        rw [evolve_add_op, comm_add_right, smul_add, ih_add]
      rw [hfun]
      exact intervalIntegral.integral_add
        ((hcont_u H_short H_long A t).intervalIntegrable 0 t)
        ((hcont_u H_short H_long B t).intervalIntegrable 0 t)
    · intro H_short H_long t c A
      unfold duhamelTerm duhamelStep
      have hfun : (fun u => duhamelTerm H_short H_long k (t - u)
          (Complex.I • CStar.comm H_long (evolve H_short u (c • A)))) =
        (fun u => c • duhamelTerm H_short H_long k (t - u)
          (Complex.I • CStar.comm H_long (evolve H_short u A))) := by
        funext u
        rw [evolve_smul_op, comm_smul_right, smul_comm Complex.I c, ih_smul]
      rw [hfun, intervalIntegral.integral_smul]

lemma duhamelRem_param_props (k : ℕ) :
    (∀ (S : Set ℝ), IsCompact S →
      ∀ (H_short H_long A : ℝ → Operator D L q),
        ContinuousOn H_short S → ContinuousOn H_long S → ContinuousOn A S →
        ContinuousOn (fun p : ℝ × ℝ => duhamelRem (H_short p.1) (H_long p.1) k p.2 (A p.1))
          (S ×ˢ Set.univ)) ∧
    (∀ (H_short H_long : Operator D L q) (t : ℝ) (A B : Operator D L q),
      duhamelRem H_short H_long k t (A + B) =
        duhamelRem H_short H_long k t A + duhamelRem H_short H_long k t B) ∧
    (∀ (H_short H_long : Operator D L q) (t : ℝ) (c : ℂ) (A : Operator D L q),
      duhamelRem H_short H_long k t (c • A) = c • duhamelRem H_short H_long k t A) := by
  induction k with
  | zero =>
    refine ⟨?_, ?_, ?_⟩
    · intro S _ H_short H_long A hHs hHl hA
      exact continuousOn_evolve_param (H := fun s => H_short s + H_long s) (hHs.add hHl) hA
    · intro H_short H_long t A B; exact evolve_add_op (H_short + H_long) t A B
    · intro H_short H_long t c A; exact evolve_smul_op (H_short + H_long) t c A
  | succ k ih =>
    rcases ih with ⟨ih_cont, ih_add, ih_smul⟩
    have ih_sum : ∀ (s : Finset (Configuration D L q)) (H_short H_long : Operator D L q) (t : ℝ)
        (f : Configuration D L q → Operator D L q),
        duhamelRem H_short H_long k t (∑ i ∈ s, f i) =
          ∑ i ∈ s, duhamelRem H_short H_long k t (f i) := by
      intro s H_short H_long t f
      induction s using Finset.induction_on with
      | empty =>
        have h0 : duhamelRem H_short H_long k t 0 = 0 := by
          have := ih_smul H_short H_long t 0 0
          simpa using this
        simpa using h0
      | @insert i s hi ihs =>
        rw [Finset.sum_insert hi, Finset.sum_insert hi, ih_add, ihs]
    have hcont : ∀ (S : Set ℝ), IsCompact S →
        ∀ (H_short H_long A : ℝ → Operator D L q),
          ContinuousOn H_short S → ContinuousOn H_long S → ContinuousOn A S →
          ContinuousOn (fun p : ℝ × ℝ => duhamelRem (H_short p.1) (H_long p.1) (k + 1) p.2 (A p.1))
            (S ×ˢ Set.univ) := by
      intro S hS H_short H_long A hHs hHl hA
      have hF : ContinuousOn (fun z : (ℝ × ℝ) × ℝ =>
          duhamelRem (H_short z.1.1) (H_long z.1.1) k (z.1.2 - z.2)
            (Complex.I • CStar.comm (H_long z.1.1) (evolve (H_short z.1.1) z.2 (A z.1.1))))
          ((S ×ˢ Set.univ) ×ˢ Set.univ) := by
        have hdecomp : (fun z : (ℝ × ℝ) × ℝ =>
            duhamelRem (H_short z.1.1) (H_long z.1.1) k (z.1.2 - z.2)
              (Complex.I • CStar.comm (H_long z.1.1) (evolve (H_short z.1.1) z.2 (A z.1.1)))) =
          (fun z : (ℝ × ℝ) × ℝ =>
            ∑ a : Configuration D L q, ∑ b : Configuration D L q,
              (opEntry a b (Complex.I • CStar.comm (H_long z.1.1) (evolve (H_short z.1.1) z.2 (A z.1.1)))) •
                duhamelRem (H_short z.1.1) (H_long z.1.1) k (z.1.2 - z.2) (basisOp a b)) := by
          funext z
          conv_lhs => rw [op_eq_sum_basisOp (Complex.I • CStar.comm (H_long z.1.1) (evolve (H_short z.1.1) z.2 (A z.1.1)))]
          rw [ih_sum]
          refine Finset.sum_congr rfl fun a _ => ?_
          rw [ih_sum]
          refine Finset.sum_congr rfl fun b _ => ?_
          rw [ih_smul]
        rw [hdecomp]
        have hinner_cont : ContinuousOn (fun z : (ℝ × ℝ) × ℝ =>
            Complex.I • CStar.comm (H_long z.1.1) (evolve (H_short z.1.1) z.2 (A z.1.1)))
            ((S ×ˢ Set.univ) ×ˢ Set.univ) := by
          have hev := continuousOn_evolve_triple hHs hA
          have hHl' : ContinuousOn (fun z : (ℝ × ℝ) × ℝ => H_long z.1.1)
              ((S ×ˢ Set.univ) ×ˢ Set.univ) :=
            hHl.comp (continuous_fst.comp continuous_fst).continuousOn (fun _ hz => hz.1.1)
          exact ((hHl'.mul hev).sub (hev.mul hHl')).const_smul Complex.I
        refine continuousOn_finset_sum _ fun a _ => continuousOn_finset_sum _ fun b _ => ?_
        have hcoeff : ContinuousOn (fun z : (ℝ × ℝ) × ℝ =>
            opEntry a b (Complex.I • CStar.comm (H_long z.1.1) (evolve (H_short z.1.1) z.2 (A z.1.1))))
            ((S ×ˢ Set.univ) ×ˢ Set.univ) :=
          (continuous_entry a b).comp_continuousOn hinner_cont
        have hbasis : ContinuousOn (fun z : (ℝ × ℝ) × ℝ =>
            duhamelRem (H_short z.1.1) (H_long z.1.1) k (z.1.2 - z.2) (basisOp a b))
            ((S ×ˢ Set.univ) ×ˢ Set.univ) :=
          (ih_cont S hS H_short H_long (fun _ => basisOp a b) hHs hHl continuousOn_const).comp
            ((continuous_fst.comp continuous_fst).prodMk
              ((continuous_snd.comp continuous_fst).sub continuous_snd)).continuousOn
            (fun _ hz => ⟨hz.1.1, trivial⟩)
        exact hcoeff.smul hbasis
      exact continuousOn_intervalIntegral_param (F := fun s t u =>
        duhamelRem (H_short s) (H_long s) k (t - u)
          (Complex.I • CStar.comm (H_long s) (evolve (H_short s) u (A s)))) hS hF
    have hcont_u : ∀ (H_short H_long A : Operator D L q) (t : ℝ),
        Continuous (fun u : ℝ =>
          duhamelRem H_short H_long k (t - u) (Complex.I • CStar.comm H_long (evolve H_short u A))) := by
      intro H_short H_long A t
      have hdecomp : (fun u : ℝ =>
          duhamelRem H_short H_long k (t - u) (Complex.I • CStar.comm H_long (evolve H_short u A))) =
        (fun u : ℝ => ∑ a : Configuration D L q, ∑ b : Configuration D L q,
          (opEntry a b (Complex.I • CStar.comm H_long (evolve H_short u A))) •
            duhamelRem H_short H_long k (t - u) (basisOp a b)) := by
        funext u
        conv_lhs => rw [op_eq_sum_basisOp (Complex.I • CStar.comm H_long (evolve H_short u A))]
        rw [ih_sum]
        refine Finset.sum_congr rfl fun a _ => ?_
        rw [ih_sum]
        refine Finset.sum_congr rfl fun b _ => ?_
        rw [ih_smul]
      rw [hdecomp]
      have hev : Continuous (fun u : ℝ => evolve H_short u A) :=
        continuous_iff_continuousAt.mpr fun u => (hasDerivAt_evolve H_short A u).continuousAt
      have hcomm : Continuous (fun u : ℝ => Complex.I • CStar.comm H_long (evolve H_short u A)) :=
        (((continuous_mul_op_left H_long).comp hev).sub ((continuous_mul_op_right H_long).comp hev)).const_smul Complex.I
      refine continuous_finsetSum _ fun a _ => continuous_finsetSum _ fun b _ => ?_
      have hcoeff : Continuous (fun u : ℝ => opEntry a b (Complex.I • CStar.comm H_long (evolve H_short u A))) :=
        (continuous_entry a b).comp hcomm
      have hbas_on := ih_cont ({0} : Set ℝ) isCompact_singleton (fun _ => H_short) (fun _ => H_long)
        (fun _ => basisOp a b) continuousOn_const continuousOn_const continuousOn_const
      have hbas : Continuous (fun u : ℝ => duhamelRem H_short H_long k (t - u) (basisOp a b)) :=
        continuousOn_univ.mp (hbas_on.comp
          (continuousOn_const.prodMk (continuous_const.sub continuous_id).continuousOn)
          (fun _ _ => ⟨rfl, trivial⟩))
      exact hcoeff.smul hbas
    refine ⟨hcont, ?_, ?_⟩
    · intro H_short H_long t A B
      unfold duhamelRem duhamelStep
      have hfun : (fun u => duhamelRem H_short H_long k (t - u)
          (Complex.I • CStar.comm H_long (evolve H_short u (A + B)))) =
        (fun u => duhamelRem H_short H_long k (t - u)
            (Complex.I • CStar.comm H_long (evolve H_short u A)) +
          duhamelRem H_short H_long k (t - u)
            (Complex.I • CStar.comm H_long (evolve H_short u B))) := by
        funext u
        rw [evolve_add_op, comm_add_right, smul_add, ih_add]
      rw [hfun]
      exact intervalIntegral.integral_add
        ((hcont_u H_short H_long A t).intervalIntegrable 0 t)
        ((hcont_u H_short H_long B t).intervalIntegrable 0 t)
    · intro H_short H_long t c A
      unfold duhamelRem duhamelStep
      have hfun : (fun u => duhamelRem H_short H_long k (t - u)
          (Complex.I • CStar.comm H_long (evolve H_short u (c • A)))) =
        (fun u => c • duhamelRem H_short H_long k (t - u)
          (Complex.I • CStar.comm H_long (evolve H_short u A))) := by
        funext u
        rw [evolve_smul_op, comm_smul_right, smul_comm Complex.I c, ih_smul]
      rw [hfun, intervalIntegral.integral_smul]

lemma duhamelTerm_continuousOn_param {S : Set ℝ} (hS : IsCompact S)
    {H_short H_long A : ℝ → Operator D L q}
    (hHs : ContinuousOn H_short S) (hHl : ContinuousOn H_long S) (hA : ContinuousOn A S)
    (k : ℕ) :
    ContinuousOn (fun p : ℝ × ℝ => duhamelTerm (H_short p.1) (H_long p.1) k p.2 (A p.1))
      (S ×ˢ Set.univ) :=
  (duhamelTerm_param_props k).1 S hS H_short H_long A hHs hHl hA

lemma duhamelRem_continuousOn_param {S : Set ℝ} (hS : IsCompact S)
    {H_short H_long A : ℝ → Operator D L q}
    (hHs : ContinuousOn H_short S) (hHl : ContinuousOn H_long S) (hA : ContinuousOn A S)
    (k : ℕ) :
    ContinuousOn (fun p : ℝ × ℝ => duhamelRem (H_short p.1) (H_long p.1) k p.2 (A p.1))
      (S ×ˢ Set.univ) :=
  (duhamelRem_param_props k).1 S hS H_short H_long A hHs hHl hA

lemma duhamelTerm_add (H_short H_long : Operator D L q) (k : ℕ) (t : ℝ) (A B : Operator D L q) :
    duhamelTerm H_short H_long k t (A + B) =
      duhamelTerm H_short H_long k t A + duhamelTerm H_short H_long k t B :=
  (duhamelTerm_param_props k).2.1 H_short H_long t A B

lemma duhamelTerm_smul (H_short H_long : Operator D L q) (k : ℕ) (t : ℝ) (c : ℂ) (A : Operator D L q) :
    duhamelTerm H_short H_long k t (c • A) = c • duhamelTerm H_short H_long k t A :=
  (duhamelTerm_param_props k).2.2 H_short H_long t c A

lemma duhamelTerm_sub (H_short H_long : Operator D L q) (k : ℕ) (t : ℝ) (A B : Operator D L q) :
    duhamelTerm H_short H_long k t (A - B) =
      duhamelTerm H_short H_long k t A - duhamelTerm H_short H_long k t B := by
  rw [sub_eq_add_neg, duhamelTerm_add, ← neg_one_smul ℂ B, duhamelTerm_smul, neg_one_smul, sub_eq_add_neg]

lemma duhamelTerm_sum {ι : Type*} (s : Finset ι) (H_short H_long : Operator D L q) (k : ℕ)
    (t : ℝ) (f : ι → Operator D L q) :
    duhamelTerm H_short H_long k t (∑ i ∈ s, f i) =
      ∑ i ∈ s, duhamelTerm H_short H_long k t (f i) := by
  classical
  induction s using Finset.induction_on with
  | empty =>
    have := duhamelTerm_smul H_short H_long k t 0 0
    simpa using this
  | @insert i s hi ih =>
    rw [Finset.sum_insert hi, Finset.sum_insert hi, duhamelTerm_add, ih]

lemma duhamelRem_add (H_short H_long : Operator D L q) (k : ℕ) (t : ℝ) (A B : Operator D L q) :
    duhamelRem H_short H_long k t (A + B) =
      duhamelRem H_short H_long k t A + duhamelRem H_short H_long k t B :=
  (duhamelRem_param_props k).2.1 H_short H_long t A B

lemma duhamelRem_smul (H_short H_long : Operator D L q) (k : ℕ) (t : ℝ) (c : ℂ) (A : Operator D L q) :
    duhamelRem H_short H_long k t (c • A) = c • duhamelRem H_short H_long k t A :=
  (duhamelRem_param_props k).2.2 H_short H_long t c A

lemma duhamelRem_sub (H_short H_long : Operator D L q) (k : ℕ) (t : ℝ) (A B : Operator D L q) :
    duhamelRem H_short H_long k t (A - B) =
      duhamelRem H_short H_long k t A - duhamelRem H_short H_long k t B := by
  rw [sub_eq_add_neg, duhamelRem_add, ← neg_one_smul ℂ B, duhamelRem_smul, neg_one_smul, sub_eq_add_neg]

lemma duhamelRem_sum {ι : Type*} (s : Finset ι) (H_short H_long : Operator D L q) (k : ℕ)
    (t : ℝ) (f : ι → Operator D L q) :
    duhamelRem H_short H_long k t (∑ i ∈ s, f i) =
      ∑ i ∈ s, duhamelRem H_short H_long k t (f i) := by
  classical
  induction s using Finset.induction_on with
  | empty =>
    have := duhamelRem_smul H_short H_long k t 0 0
    simpa using this
  | @insert i s hi ih =>
    rw [Finset.sum_insert hi, Finset.sum_insert hi, duhamelRem_add, ih]

private lemma duhamelTerm_integrand_continuous (H_short H_long A : Operator D L q) (k : ℕ) (t : ℝ) :
    Continuous (fun u : ℝ =>
      duhamelTerm H_short H_long k (t - u) (Complex.I • CStar.comm H_long (evolve H_short u A))) := by
  have hdecomp : (fun u : ℝ =>
      duhamelTerm H_short H_long k (t - u) (Complex.I • CStar.comm H_long (evolve H_short u A))) =
    (fun u : ℝ => ∑ a : Configuration D L q, ∑ b : Configuration D L q,
      (opEntry a b (Complex.I • CStar.comm H_long (evolve H_short u A))) •
        duhamelTerm H_short H_long k (t - u) (basisOp a b)) := by
    funext u
    conv_lhs => rw [op_eq_sum_basisOp (Complex.I • CStar.comm H_long (evolve H_short u A))]
    rw [duhamelTerm_sum]
    refine Finset.sum_congr rfl fun a _ => ?_
    rw [duhamelTerm_sum]
    refine Finset.sum_congr rfl fun b _ => ?_
    rw [duhamelTerm_smul]
  rw [hdecomp]
  have hev : Continuous (fun u : ℝ => evolve H_short u A) :=
    continuous_iff_continuousAt.mpr fun u => (hasDerivAt_evolve H_short A u).continuousAt
  have hcomm : Continuous (fun u : ℝ => Complex.I • CStar.comm H_long (evolve H_short u A)) :=
    (((continuous_mul_op_left H_long).comp hev).sub ((continuous_mul_op_right H_long).comp hev)).const_smul Complex.I
  refine continuous_finsetSum _ fun a _ => continuous_finsetSum _ fun b _ => ?_
  have hcoeff := (continuous_entry a b).comp hcomm
  have hbas_on := duhamelTerm_continuousOn_param (S := ({0} : Set ℝ)) isCompact_singleton
    (H_short := fun _ => H_short) (H_long := fun _ => H_long) (A := fun _ => basisOp a b)
    continuousOn_const continuousOn_const continuousOn_const k
  have hbas : Continuous (fun u : ℝ => duhamelTerm H_short H_long k (t - u) (basisOp a b)) :=
    continuousOn_univ.mp (hbas_on.comp (continuousOn_const.prodMk (continuous_const.sub continuous_id).continuousOn)
      (fun _ _ => ⟨rfl, trivial⟩))
  exact hcoeff.smul hbas

private lemma duhamelRem_integrand_continuous (H_short H_long A : Operator D L q) (k : ℕ) (t : ℝ) :
    Continuous (fun u : ℝ =>
      duhamelRem H_short H_long k (t - u) (Complex.I • CStar.comm H_long (evolve H_short u A))) := by
  have hdecomp : (fun u : ℝ =>
      duhamelRem H_short H_long k (t - u) (Complex.I • CStar.comm H_long (evolve H_short u A))) =
    (fun u : ℝ => ∑ a : Configuration D L q, ∑ b : Configuration D L q,
      (opEntry a b (Complex.I • CStar.comm H_long (evolve H_short u A))) •
        duhamelRem H_short H_long k (t - u) (basisOp a b)) := by
    funext u
    conv_lhs => rw [op_eq_sum_basisOp (Complex.I • CStar.comm H_long (evolve H_short u A))]
    rw [duhamelRem_sum]
    refine Finset.sum_congr rfl fun a _ => ?_
    rw [duhamelRem_sum]
    refine Finset.sum_congr rfl fun b _ => ?_
    rw [duhamelRem_smul]
  rw [hdecomp]
  have hev : Continuous (fun u : ℝ => evolve H_short u A) :=
    continuous_iff_continuousAt.mpr fun u => (hasDerivAt_evolve H_short A u).continuousAt
  have hcomm : Continuous (fun u : ℝ => Complex.I • CStar.comm H_long (evolve H_short u A)) :=
    (((continuous_mul_op_left H_long).comp hev).sub ((continuous_mul_op_right H_long).comp hev)).const_smul Complex.I
  refine continuous_finsetSum _ fun a _ => continuous_finsetSum _ fun b _ => ?_
  have hcoeff := (continuous_entry a b).comp hcomm
  have hbas_on := duhamelRem_continuousOn_param (S := ({0} : Set ℝ)) isCompact_singleton
    (H_short := fun _ => H_short) (H_long := fun _ => H_long) (A := fun _ => basisOp a b)
    continuousOn_const continuousOn_const continuousOn_const k
  have hbas : Continuous (fun u : ℝ => duhamelRem H_short H_long k (t - u) (basisOp a b)) :=
    continuousOn_univ.mp (hbas_on.comp (continuousOn_const.prodMk (continuous_const.sub continuous_id).continuousOn)
      (fun _ _ => ⟨rfl, trivial⟩))
  exact hcoeff.smul hbas

lemma duhamelRem_eq_add_succ (H_short H_long : Operator D L q) (k : ℕ) (t : ℝ)
    (A : Operator D L q) :
    duhamelRem H_short H_long k t A =
      duhamelTerm H_short H_long k t A + duhamelRem H_short H_long (k + 1) t A := by
  induction k generalizing t A with
  | zero =>
    unfold duhamelRem duhamelTerm duhamelStep
    have h := evolve_sub_evolve (H_short + H_long) H_short A t
    rw [add_sub_cancel_left] at h
    exact eq_add_of_sub_eq' h
  | succ k ih =>
    unfold duhamelRem duhamelTerm duhamelStep
    have hfun : (fun u => duhamelRem H_short H_long k (t - u)
        (Complex.I • CStar.comm H_long (evolve H_short u A))) =
      (fun u => duhamelTerm H_short H_long k (t - u)
          (Complex.I • CStar.comm H_long (evolve H_short u A)) +
        duhamelRem H_short H_long (k + 1) (t - u)
          (Complex.I • CStar.comm H_long (evolve H_short u A))) := by
      funext u; exact ih (t - u) _
    rw [hfun]
    exact intervalIntegral.integral_add
      ((duhamelTerm_integrand_continuous H_short H_long A k t).intervalIntegrable 0 t)
      ((duhamelRem_integrand_continuous H_short H_long A (k + 1) t).intervalIntegrable 0 t)

lemma duhamel_expand (H_short H_long : Operator D L q) (N : ℕ) (t : ℝ) (A : Operator D L q) :
    evolve (H_short + H_long) t A =
      (∑ k ∈ Finset.range N, duhamelTerm H_short H_long k t A) +
        duhamelRem H_short H_long N t A := by
  induction N with
  | zero => simp [duhamelRem]
  | succ N ih =>
    rw [Finset.sum_range_succ, add_assoc, ← duhamelRem_eq_add_succ, ih]

lemma duhamelTerm_isSelfAdjoint {H_short H_long : Operator D L q}
    (hHs : IsSelfAdjoint H_short) (hHl : IsSelfAdjoint H_long) (k : ℕ) :
    ∀ (t : ℝ) {A : Operator D L q}, IsSelfAdjoint A →
      IsSelfAdjoint (duhamelTerm H_short H_long k t A) := by
  induction k with
  | zero => intro t A hA; exact isSelfAdjoint_evolve hHs hA t
  | succ k ih =>
    intro t A hA
    unfold duhamelTerm duhamelStep
    refine isSelfAdjoint_intervalIntegral
      ((duhamelTerm_integrand_continuous H_short H_long A k t).intervalIntegrable 0 t) fun u => ?_
    exact ih (t - u) (isSelfAdjoint_I_smul_comm hHl (isSelfAdjoint_evolve hHs hA u))

lemma duhamelRem_isSelfAdjoint {H_short H_long : Operator D L q}
    (hHs : IsSelfAdjoint H_short) (hHl : IsSelfAdjoint H_long) (k : ℕ) :
    ∀ (t : ℝ) {A : Operator D L q}, IsSelfAdjoint A →
      IsSelfAdjoint (duhamelRem H_short H_long k t A) := by
  induction k with
  | zero => intro t A hA; exact isSelfAdjoint_evolve (hHs.add hHl) hA t
  | succ k ih =>
    intro t A hA
    unfold duhamelRem duhamelStep
    refine isSelfAdjoint_intervalIntegral
      ((duhamelRem_integrand_continuous H_short H_long A k t).intervalIntegrable 0 t) fun u => ?_
    exact ih (t - u) (isSelfAdjoint_I_smul_comm hHl (isSelfAdjoint_evolve hHs hA u))

lemma duhamelTerm_isSupportedOn (hq : 0 < q) {B : Finset (Site D L)} {H_short H_long : Operator D L q}
    (hHs : IsSupportedOn B H_short) (hHl : IsSupportedOn B H_long) (k : ℕ) :
    ∀ (t : ℝ) {A : Operator D L q}, IsSupportedOn B A →
      IsSupportedOn B (duhamelTerm H_short H_long k t A) := by
  induction k with
  | zero => intro t A hA; exact isSupportedOn_evolve hHs hA t
  | succ k ih =>
    intro t A hA
    unfold duhamelTerm duhamelStep
    refine isSupportedOn_intervalIntegral hq
      ((duhamelTerm_integrand_continuous H_short H_long A k t).intervalIntegrable 0 t) fun u => ?_
    have hev := isSupportedOn_evolve hHs hA u
    have hcomm : IsSupportedOn B (Complex.I • CStar.comm H_long (evolve H_short u A)) :=
      isSupportedOn_smul Complex.I (isSupportedOn_sub (isSupportedOn_mul hHl hev) (isSupportedOn_mul hev hHl))
    exact ih (t - u) hcomm

lemma duhamelRem_isSupportedOn (hq : 0 < q) {B : Finset (Site D L)} {H_short H_long : Operator D L q}
    (hHs : IsSupportedOn B H_short) (hHl : IsSupportedOn B H_long) (k : ℕ) :
    ∀ (t : ℝ) {A : Operator D L q}, IsSupportedOn B A →
      IsSupportedOn B (duhamelRem H_short H_long k t A) := by
  induction k with
  | zero => intro t A hA; exact isSupportedOn_evolve (isSupportedOn_add hHs hHl) hA t
  | succ k ih =>
    intro t A hA
    unfold duhamelRem duhamelStep
    refine isSupportedOn_intervalIntegral hq
      ((duhamelRem_integrand_continuous H_short H_long A k t).intervalIntegrable 0 t) fun u => ?_
    have hev := isSupportedOn_evolve hHs hA u
    have hcomm : IsSupportedOn B (Complex.I • CStar.comm H_long (evolve H_short u A)) :=
      isSupportedOn_smul Complex.I (isSupportedOn_sub (isSupportedOn_mul hHl hev) (isSupportedOn_mul hev hHl))
    exact ih (t - u) hcomm

lemma abs_sub_le_of_mem_uIoc {t u : ℝ} (hu : u ∈ Set.uIoc (0 : ℝ) t) :
    |t - u| ≤ |t| ∧ |u| ≤ |t| := by
  rcases le_total 0 t with ht | ht
  · rw [Set.uIoc_of_le ht] at hu
    rw [abs_of_nonneg ht, abs_of_nonneg (sub_nonneg.mpr hu.2), abs_of_pos hu.1]
    exact ⟨by linarith [hu.1], hu.2⟩
  · rw [Set.uIoc_of_ge ht] at hu
    rw [abs_of_nonpos ht, abs_of_nonpos (sub_nonpos.mpr hu.1.le), abs_of_nonpos hu.2]
    exact ⟨by linarith [hu.2], by linarith [hu.1]⟩

lemma duhamelTerm_norm_le {H_short H_long : Operator D L q}
    (hHs : IsSelfAdjoint H_short) {L_tot : ℝ} (hL : ‖H_long‖ ≤ L_tot) (k : ℕ) :
    ∀ (t : ℝ) (A : Operator D L q),
      ‖duhamelTerm H_short H_long k t A‖ ≤ (2 * |t| * L_tot) ^ k * ‖A‖ := by
  have hL_nn : 0 ≤ L_tot := le_trans (norm_nonneg _) hL
  induction k with
  | zero =>
    intro t A
    simp [duhamelTerm, norm_evolve hHs]
  | succ k ih =>
    intro t A
    unfold duhamelTerm duhamelStep
    have hle := intervalIntegral.norm_integral_le_of_norm_le_const (a := (0 : ℝ)) (b := t)
      (C := (2 * |t| * L_tot) ^ k * (2 * L_tot * ‖A‖)) fun u hu => by
        have htu := (abs_sub_le_of_mem_uIoc hu).1
        calc
          ‖duhamelTerm H_short H_long k (t - u) (Complex.I • CStar.comm H_long (evolve H_short u A))‖
              ≤ (2 * |t - u| * L_tot) ^ k * ‖Complex.I • CStar.comm H_long (evolve H_short u A)‖ := ih _ _
          _ ≤ (2 * |t| * L_tot) ^ k * (2 * L_tot * ‖A‖) := by
                have hcomm : ‖Complex.I • CStar.comm H_long (evolve H_short u A)‖ ≤ 2 * L_tot * ‖A‖ := by
                  rw [norm_smul, Complex.norm_I, one_mul]
                  calc
                    ‖CStar.comm H_long (evolve H_short u A)‖
                        ≤ 2 * ‖H_long‖ * ‖evolve H_short u A‖ := norm_comm_le _ _
                    _ = 2 * ‖H_long‖ * ‖A‖ := by rw [norm_evolve hHs]
                    _ ≤ 2 * L_tot * ‖A‖ := by gcongr
                gcongr
    rw [sub_zero] at hle
    calc
      ‖∫ u in (0 : ℝ)..t, duhamelTerm H_short H_long k (t - u)
          (Complex.I • CStar.comm H_long (evolve H_short u A))‖
          ≤ (2 * |t| * L_tot) ^ k * (2 * L_tot * ‖A‖) * |t| := hle
      _ = (2 * |t| * L_tot) ^ (k + 1) * ‖A‖ := by rw [pow_succ]; ring

lemma duhamelRem_norm_le {H_short H_long : Operator D L q}
    (hHs : IsSelfAdjoint H_short) (hHl : IsSelfAdjoint H_long)
    {L_tot : ℝ} (hL : ‖H_long‖ ≤ L_tot) (k : ℕ) :
    ∀ (t : ℝ) (A : Operator D L q),
      ‖duhamelRem H_short H_long k t A‖ ≤ (2 * |t| * L_tot) ^ k * ‖A‖ := by
  have hL_nn : 0 ≤ L_tot := le_trans (norm_nonneg _) hL
  induction k with
  | zero =>
    intro t A
    simp [duhamelRem, norm_evolve (hHs.add hHl)]
  | succ k ih =>
    intro t A
    unfold duhamelRem duhamelStep
    have hle := intervalIntegral.norm_integral_le_of_norm_le_const (a := (0 : ℝ)) (b := t)
      (C := (2 * |t| * L_tot) ^ k * (2 * L_tot * ‖A‖)) fun u hu => by
        have htu := (abs_sub_le_of_mem_uIoc hu).1
        calc
          ‖duhamelRem H_short H_long k (t - u) (Complex.I • CStar.comm H_long (evolve H_short u A))‖
              ≤ (2 * |t - u| * L_tot) ^ k * ‖Complex.I • CStar.comm H_long (evolve H_short u A)‖ := ih _ _
          _ ≤ (2 * |t| * L_tot) ^ k * (2 * L_tot * ‖A‖) := by
                have hcomm : ‖Complex.I • CStar.comm H_long (evolve H_short u A)‖ ≤ 2 * L_tot * ‖A‖ := by
                  rw [norm_smul, Complex.norm_I, one_mul]
                  calc
                    ‖CStar.comm H_long (evolve H_short u A)‖
                        ≤ 2 * ‖H_long‖ * ‖evolve H_short u A‖ := norm_comm_le _ _
                    _ = 2 * ‖H_long‖ * ‖A‖ := by rw [norm_evolve hHs]
                    _ ≤ 2 * L_tot * ‖A‖ := by gcongr
                gcongr
    rw [sub_zero] at hle
    calc
      ‖∫ u in (0 : ℝ)..t, duhamelRem H_short H_long k (t - u)
          (Complex.I • CStar.comm H_long (evolve H_short u A))‖
          ≤ (2 * |t| * L_tot) ^ k * (2 * L_tot * ‖A‖) * |t| := hle
      _ = (2 * |t| * L_tot) ^ (k + 1) * ‖A‖ := by rw [pow_succ]; ring

end DuhamelRecursion

section ChainDecomp

def twoBodyBonds (B : Finset (Site D L)) : Finset (Finset (Site D L)) :=
  (Finset.univ : Finset (Finset (Site D L))).filter fun X => X ⊆ B ∧ 1 ≤ X.card ∧ X.card ≤ 2

def shortBonds (B : Finset (Site D L)) (ℓ : ℕ) : Finset (Finset (Site D L)) :=
  (twoBodyBonds B).filter fun X => diameter X ≤ ℓ

def longBonds (B : Finset (Site D L)) (ℓ : ℕ) : Finset (Finset (Site D L)) :=
  (twoBodyBonds B).filter fun X => ℓ < diameter X

def ballHam (h : Finset (Site D L) → Operator D L q) (B : Finset (Site D L)) : Operator D L q :=
  ∑ X ∈ twoBodyBonds B, h X

def shortHam (h : Finset (Site D L) → Operator D L q) (B : Finset (Site D L)) (ℓ : ℕ) :
    Operator D L q :=
  ∑ X ∈ shortBonds B ℓ, h X

def longHam (h : Finset (Site D L) → Operator D L q) (B : Finset (Site D L)) (ℓ : ℕ) :
    Operator D L q :=
  ∑ X ∈ longBonds B ℓ, h X

def locShortHam (h : Finset (Site D L) → Operator D L q) (B : Finset (Site D L)) (ℓ : ℕ)
    (S : Finset (Site D L)) (R : ℕ) : Operator D L q :=
  shortHam h (B ∩ ballSet S R) ℓ

lemma ballHam_eq_shortHam_add_longHam (h : Finset (Site D L) → Operator D L q)
    (B : Finset (Site D L)) (ℓ : ℕ) :
    ballHam h B = shortHam h B ℓ + longHam h B ℓ := by
  unfold ballHam shortHam longHam shortBonds longBonds
  have h1 := Finset.sum_filter_add_sum_filter_not (twoBodyBonds B) (fun X => diameter X ≤ ℓ) h
  rw [← h1]
  congr 2
  ext X
  simp [not_le]

lemma shortBonds_inter_subset (B S : Finset (Site D L)) (ℓ R : ℕ) :
    shortBonds (B ∩ ballSet S R) ℓ ⊆ shortBonds B ℓ := by
  intro X hX
  simp only [shortBonds, twoBodyBonds, Finset.mem_filter, Finset.mem_univ, true_and] at hX ⊢
  exact ⟨⟨Finset.Subset.trans hX.1.1 Finset.inter_subset_left, hX.1.2⟩, hX.2⟩

lemma shortHam_isSupportedOn {h : Finset (Site D L) → Operator D L q}
    (hsupp : ∀ X, IsSupportedOn X (h X)) (B : Finset (Site D L)) (ℓ : ℕ) :
    IsSupportedOn B (shortHam h B ℓ) := by
  refine isSupportedOn_sum _ fun X hX => ?_
  simp only [shortBonds, twoBodyBonds, Finset.mem_filter, Finset.mem_univ, true_and] at hX
  exact isSupportedOn_mono hX.1.1 (hsupp X)

lemma longHam_isSupportedOn {h : Finset (Site D L) → Operator D L q}
    (hsupp : ∀ X, IsSupportedOn X (h X)) (B : Finset (Site D L)) (ℓ : ℕ) :
    IsSupportedOn B (longHam h B ℓ) := by
  refine isSupportedOn_sum _ fun X hX => ?_
  simp only [longBonds, twoBodyBonds, Finset.mem_filter, Finset.mem_univ, true_and] at hX
  exact isSupportedOn_mono hX.1.1 (hsupp X)

lemma ballHam_isSupportedOn {h : Finset (Site D L) → Operator D L q}
    (hsupp : ∀ X, IsSupportedOn X (h X)) (B : Finset (Site D L)) :
    IsSupportedOn B (ballHam h B) := by
  refine isSupportedOn_sum _ fun X hX => ?_
  simp only [twoBodyBonds, Finset.mem_filter, Finset.mem_univ, true_and] at hX
  exact isSupportedOn_mono hX.1 (hsupp X)

lemma locShortHam_isSupportedOn_ballSet {h : Finset (Site D L) → Operator D L q}
    (hsupp : ∀ X, IsSupportedOn X (h X)) (B S : Finset (Site D L)) (ℓ R : ℕ) :
    IsSupportedOn (ballSet S R) (locShortHam h B ℓ S R) :=
  isSupportedOn_mono Finset.inter_subset_right (shortHam_isSupportedOn hsupp _ ℓ)

lemma locShortHam_isSupportedOn_B {h : Finset (Site D L) → Operator D L q}
    (hsupp : ∀ X, IsSupportedOn X (h X)) (B S : Finset (Site D L)) (ℓ R : ℕ) :
    IsSupportedOn B (locShortHam h B ℓ S R) :=
  isSupportedOn_mono Finset.inter_subset_left (shortHam_isSupportedOn hsupp _ ℓ)

lemma shortHam_isSelfAdjoint {h : Finset (Site D L) → Operator D L q}
    (hsa : ∀ X, IsSelfAdjoint (h X)) (B : Finset (Site D L)) (ℓ : ℕ) :
    IsSelfAdjoint (shortHam h B ℓ) := by
  rw [IsSelfAdjoint, shortHam, star_sum]
  exact Finset.sum_congr rfl fun X _ => (hsa X).star_eq

lemma locShortHam_isSelfAdjoint {h : Finset (Site D L) → Operator D L q}
    (hsa : ∀ X, IsSelfAdjoint (h X)) (B S : Finset (Site D L)) (ℓ R : ℕ) :
    IsSelfAdjoint (locShortHam h B ℓ S R) :=
  shortHam_isSelfAdjoint hsa _ ℓ

lemma longHam_isSelfAdjoint {h : Finset (Site D L) → Operator D L q}
    (hsa : ∀ X, IsSelfAdjoint (h X)) (B : Finset (Site D L)) (ℓ : ℕ) :
    IsSelfAdjoint (longHam h B ℓ) := by
  rw [IsSelfAdjoint, longHam, star_sum]
  exact Finset.sum_congr rfl fun X _ => (hsa X).star_eq

lemma ballHam_isSelfAdjoint {h : Finset (Site D L) → Operator D L q}
    (hsa : ∀ X, IsSelfAdjoint (h X)) (B : Finset (Site D L)) :
    IsSelfAdjoint (ballHam h B) := by
  rw [IsSelfAdjoint, ballHam, star_sum]
  exact Finset.sum_congr rfl fun X _ => (hsa X).star_eq

/-- Support set accumulated along a chain of long bonds `ws`. -/
def chainSupport (R : ℕ) (S : Finset (Site D L)) : List (Finset (Site D L)) → Finset (Site D L)
  | [] => ballSet S R
  | W :: ws => chainSupport R (ballSet S R ∪ W) ws

/-- Validity predicate for a chain of long bonds `ws` inside region `B`. -/
def chainValid (B : Finset (Site D L)) (ℓ R : ℕ) (S : Finset (Site D L)) :
    List (Finset (Site D L)) → Prop
  | [] => True
  | W :: ws => W ∈ longBonds B ℓ ∧ ¬ Disjoint W (ballSet S R) ∧ chainValid B ℓ R (ballSet S R ∪ W) ws

instance (B : Finset (Site D L)) (ℓ R : ℕ) (S : Finset (Site D L))
    (ws : List (Finset (Site D L))) : Decidable (chainValid B ℓ R S ws) := by
  induction ws generalizing S with
  | nil => unfold chainValid; infer_instance
  | cons W ws ih => unfold chainValid; exact instDecidableAnd

lemma ballSet_subset_chainSupport (R : ℕ) (S : Finset (Site D L)) (ws : List (Finset (Site D L))) :
    ballSet S R ⊆ chainSupport R S ws := by
  induction ws generalizing S with
  | nil => exact Finset.Subset.refl _
  | cons W ws ih =>
    exact Finset.Subset.trans (Finset.Subset.trans Finset.subset_union_left (subset_ballSet _ R)) (ih _)

lemma subset_chainSupport (R : ℕ) (S : Finset (Site D L)) (ws : List (Finset (Site D L))) :
    S ⊆ chainSupport R S ws :=
  Finset.Subset.trans (subset_ballSet S R) (ballSet_subset_chainSupport R S ws)

lemma mem_list_subset_chainSupport (R : ℕ) (S : Finset (Site D L)) (ws : List (Finset (Site D L))) :
    ∀ W ∈ ws, W ⊆ chainSupport R S ws := by
  induction ws generalizing S with
  | nil => intro _ h; cases h
  | cons W₀ ws ih =>
    intro W hW
    simp only [List.mem_cons] at hW
    rcases hW with rfl | hW'
    · exact Finset.Subset.trans Finset.subset_union_right (subset_chainSupport R (ballSet S R ∪ W) ws)
    · exact ih (ballSet S R ∪ W₀) W hW'

lemma chainSupport_subset_ballSet_union (R : ℕ) (S : Finset (Site D L))
    (ws : List (Finset (Site D L))) :
    chainSupport R S ws ⊆ ballSet (S ∪ ws.foldr (· ∪ ·) ∅) ((ws.length + 1) * R) := by
  induction ws generalizing S with
  | nil => simp [chainSupport]
  | cons W ws ih =>
    simp only [chainSupport, List.foldr_cons, List.length_cons]
    refine Finset.Subset.trans (ih (ballSet S R ∪ W)) ?_
    have hsub1 : (ballSet S R ∪ W) ∪ ws.foldr (· ∪ ·) ∅ ⊆ ballSet (S ∪ (W ∪ ws.foldr (· ∪ ·) ∅)) R := by
      intro x hx
      simp only [Finset.mem_union] at hx
      rcases hx with (hx | hx) | hx
      · exact ballSet_mono Finset.subset_union_left le_rfl hx
      · exact subset_ballSet _ R (Finset.mem_union_right _ (Finset.mem_union_left _ hx))
      · exact subset_ballSet _ R (Finset.mem_union_right _ (Finset.mem_union_right _ hx))
    refine Finset.Subset.trans (ballSet_mono hsub1 le_rfl) ?_
    refine Finset.Subset.trans (ballSet_ballSet _ R ((ws.length + 1) * R)) ?_
    have heq : R + (ws.length + 1) * R = (ws.length + 1 + 1) * R := by ring
    rw [heq]

lemma card_foldr_union_le (ws : List (Finset (Site D L))) (hcard : ∀ W ∈ ws, W.card ≤ 2) :
    (ws.foldr (· ∪ ·) ∅).card ≤ 2 * ws.length := by
  induction ws with
  | nil => simp
  | cons W ws ih =>
    simp only [List.foldr_cons, List.length_cons]
    have h1 := Finset.card_union_le W (ws.foldr (· ∪ ·) ∅)
    have hW := hcard W (by simp)
    have hws := ih fun U hU => hcard U (by simp [hU])
    omega

lemma chainSupport_card_le (R : ℕ) {S : Finset (Site D L)} (hS : S.card ≤ 2)
    {ws : List (Finset (Site D L))} (hws : ∀ W ∈ ws, W.card ≤ 2) :
    (chainSupport R S ws).card ≤
      2 * (ws.length + 1) * (2 * ((ws.length + 1) * R) + 1) ^ D := by
  have hsub := chainSupport_subset_ballSet_union R S ws
  have h1 := Finset.card_le_card hsub
  have h2 := card_ballSet_le (S ∪ ws.foldr (· ∪ ·) ∅) ((ws.length + 1) * R)
  have h3 : (S ∪ ws.foldr (· ∪ ·) ∅).card ≤ 2 * (ws.length + 1) := by
    have := Finset.card_union_le S (ws.foldr (· ∪ ·) ∅)
    have := card_foldr_union_le ws hws
    omega
  exact le_trans (le_trans h1 h2) (Nat.mul_le_mul_right _ h3)

lemma chainSupport_diam_le {B : Finset (Site D L)} {ℓ R : ℕ} {S : Finset (Site D L)}
    {ws : List (Finset (Site D L))} (hv : chainValid B ℓ R S ws) :
    diameter (chainSupport R S ws) ≤
      diameter S + (ws.map diameter).sum + 2 * (ws.length + 1) * R := by
  induction ws generalizing S with
  | nil =>
    simp only [chainSupport, List.map_nil, List.sum_nil, List.length_nil, add_zero, zero_add]
    exact diameter_ballSet S R
  | cons W ws ih =>
    rcases hv with ⟨_, hnd, hv'⟩
    simp only [chainSupport, List.map_cons, List.sum_cons, List.length_cons]
    have hih := ih hv'
    have hinter : (ballSet S R ∩ W).Nonempty := by
      rw [Finset.not_disjoint_iff] at hnd
      rcases hnd with ⟨w, hwW, hwB⟩
      exact ⟨w, Finset.mem_inter.mpr ⟨hwB, hwW⟩⟩
    have hunion := diameter_union_of_nonempty_inter hinter
    have hball := diameter_ballSet S R
    have hmul : 2 * (ws.length + 1 + 1) * R = 2 * (ws.length + 1) * R + 2 * R := by ring
    omega

lemma chainSupport_dist_to_start {B : Finset (Site D L)} {ℓ R : ℕ} {S : Finset (Site D L)}
    {ws : List (Finset (Site D L))} (hv : chainValid B ℓ R S ws) :
    ∀ y ∈ chainSupport R S ws,
      ∃ s ∈ S, latticeDistance y s ≤ (ws.length + 1) * R + (ws.map diameter).sum := by
  induction ws generalizing S with
  | nil =>
    intro y hy
    simp only [chainSupport, mem_ballSet] at hy
    rcases hy with ⟨s, hs, hd⟩
    exact ⟨s, hs, by simpa [Lattice.dist_comm] using hd⟩
  | cons W ws ih =>
    rcases hv with ⟨_, hnd, hv'⟩
    intro y hy
    obtain ⟨z, hz, hdyz⟩ := ih hv' y hy
    have hmul : (ws.length + 1 + 1) * R = (ws.length + 1) * R + R := by ring
    rw [Finset.mem_union] at hz
    rcases hz with hzB | hzW
    · rw [mem_ballSet] at hzB
      rcases hzB with ⟨s, hs, hdsz⟩
      refine ⟨s, hs, ?_⟩
      have htri := dist_triangle y z s
      rw [Lattice.dist_comm s z] at hdsz
      simp only [List.length_cons, List.map_cons, List.sum_cons]
      omega
    · rw [Finset.not_disjoint_iff] at hnd
      rcases hnd with ⟨w₀, hw₀W, hw₀B⟩
      rw [mem_ballSet] at hw₀B
      rcases hw₀B with ⟨s, hs, hdsw⟩
      refine ⟨s, hs, ?_⟩
      have htri1 := dist_triangle y z s
      have htri2 := dist_triangle z w₀ s
      have hdzw : latticeDistance z w₀ ≤ diameter W := dist_le_diameter hzW hw₀W
      rw [Lattice.dist_comm s w₀] at hdsw
      simp only [List.length_cons, List.map_cons, List.sum_cons]
      omega

lemma chainValid_escape_exists_long {B : Finset (Site D L)} {ℓ R r N : ℕ}
    {S : Finset (Site D L)} {ws : List (Finset (Site D L))}
    (hv : chainValid B ℓ R S ws)
    (hnot : ¬ chainSupport R S ws ⊆ ballSet S r)
    (hR : (ws.length + 1) * R ≤ r / 2)
    (hN : ws.length ≤ N) :
    ∃ i : Fin ws.length, r / (2 * N) < diameter (ws.get i) := by
  have hex : ∃ y ∈ chainSupport R S ws, y ∉ ballSet S r := Finset.not_subset.mp hnot
  rcases hex with ⟨y, hy, hy_not⟩
  obtain ⟨s, hs, hd⟩ := chainSupport_dist_to_start hv y hy
  have hr_lt : r < latticeDistance y s := by
    by_contra hle
    push Not at hle
    apply hy_not
    rw [mem_ballSet]
    exact ⟨s, hs, by rwa [Lattice.dist_comm]⟩
  have hsum_gt : r / 2 < (ws.map diameter).sum := by omega
  by_contra hall
  push Not at hall
  have hsum_le : (ws.map diameter).sum ≤ ws.length * (r / (2 * N)) := by
    have h1 : (ws.map diameter).sum = ∑ i : Fin ws.length, diameter (ws.get i) := by
      rw [← List.sum_ofFn]
      congr 1
      apply List.ext_getElem (by simp)
      intro i h1 h2
      simp
    rw [h1]
    calc
      ∑ i : Fin ws.length, diameter (ws.get i) ≤ ∑ _i : Fin ws.length, (r / (2 * N)) :=
        Finset.sum_le_sum fun i _ => hall i
      _ = ws.length * (r / (2 * N)) := by simp
  have hmul : ws.length * (r / (2 * N)) ≤ r / 2 := by
    by_cases hN0 : N = 0
    · subst hN0; have : ws.length = 0 := Nat.le_zero.mp hN; simp [this]
    · calc
        ws.length * (r / (2 * N)) ≤ N * (r / (2 * N)) := Nat.mul_le_mul_right _ hN
        _ ≤ r / 2 := by
            have h1 : 2 * (N * (r / (2 * N))) = (2 * N) * (r / (2 * N)) := by ring
            have h2 : (2 * N) * (r / (2 * N)) ≤ r := Nat.mul_div_le r (2 * N)
            omega
  omega

/-- Every site in `chainSupport R S ws` lies within distance `(ws.length + 1) * R` of either `S`
or one of the sets in `ws`. -/
lemma mem_chainSupport_exists_near (R : ℕ) (S : Finset (Site D L)) (ws : List (Finset (Site D L)))
    {y : Site D L} (hy : y ∈ chainSupport R S ws) :
    (∃ s ∈ S, latticeDistance y s ≤ (ws.length + 1) * R) ∨
      ∃ i : Fin ws.length, ∃ w ∈ ws.get i, latticeDistance y w ≤ (ws.length + 1) * R := by
  have hsub := chainSupport_subset_ballSet_union R S ws hy
  rw [mem_ballSet] at hsub
  rcases hsub with ⟨z, hz, hd⟩
  rw [Lattice.dist_comm] at hd
  rw [Finset.mem_union] at hz
  rcases hz with hzS | hzws
  · exact Or.inl ⟨z, hzS, hd⟩
  · right
    have hex : ∀ (l : List (Finset (Site D L))), z ∈ l.foldr (· ∪ ·) ∅ →
        ∃ i : Fin l.length, z ∈ l.get i := by
      intro l hl
      induction l with
      | nil => simp at hl
      | cons W l' ihl =>
        simp only [List.foldr_cons, Finset.mem_union] at hl
        rcases hl with hzW | hzl'
        · exact ⟨⟨0, Nat.succ_pos _⟩, hzW⟩
        · obtain ⟨j, hj⟩ := ihl hzl'
          exact ⟨j.succ, hj⟩
    obtain ⟨i, hi⟩ := hex ws hzws
    exact ⟨i, z, hi, hd⟩

/-- Prefix tree connectivity for any valid list of long bonds. -/
private lemma chainValid_prefix_tree {B : Finset (Site D L)} {ℓ R : ℕ} :
    ∀ (ws : List (Finset (Site D L))) (S : Finset (Site D L)),
      chainValid B ℓ R S ws →
      ∀ (i : Fin ws.length),
        (∃ a ∈ ws.get i, ∃ s ∈ S, latticeDistance a s ≤ (ws.length + 1) * R) ∨
        ∃ j : Fin ws.length, j.val < i.val ∧
          ∃ a ∈ ws.get i, ∃ b ∈ ws.get j,
            latticeDistance a b ≤ (ws.length + 1) * R
  | [], _, _, i => Fin.elim0 i
  | W :: ws', S, hv, i => by
    rcases hv with ⟨_, hnd, hv'⟩
    refine Fin.cases ?_ ?_ i
    · left
      rw [Finset.not_disjoint_iff] at hnd
      rcases hnd with ⟨a, haW, haB⟩
      rw [mem_ballSet] at haB
      rcases haB with ⟨s, hsS, hdsa⟩
      refine ⟨a, ?_, s, hsS, ?_⟩
      · simpa using haW
      · rw [Lattice.dist_comm] at hdsa
        have hle : R ≤ ((W :: ws').length + 1) * R := Nat.le_mul_of_pos_left R (by simp)
        exact le_trans hdsa hle
    · intro i'
      have hsub := chainValid_prefix_tree ws' (ballSet S R ∪ W) hv' i'
      rcases hsub with ⟨a, ha, u, hu, hd⟩ | ⟨j', hj', a, ha, b, hb, hd⟩
      · rw [Finset.mem_union] at hu
        rcases hu with huB | huW
        · left
          rw [mem_ballSet] at huB
          rcases huB with ⟨s, hsS, hdsu⟩
          refine ⟨a, ?_, s, hsS, ?_⟩
          · simpa using ha
          · have htri := dist_triangle a u s
            rw [Lattice.dist_comm] at hdsu
            have hstep : (ws'.length + 1) * R + R = ((W :: ws').length + 1) * R := by
              simp only [List.length_cons]; ring
            omega
        · right
          refine ⟨⟨0, Nat.succ_pos _⟩, Nat.succ_pos i'.val, a, ?_, u, ?_, ?_⟩
          · simpa using ha
          · simpa using huW
          · exact le_trans hd (Nat.mul_le_mul_right R (by simp))
      · right
        refine ⟨j'.succ, Nat.succ_lt_succ hj', a, ?_, b, ?_, ?_⟩
        · simpa using ha
        · simpa using hb
        · exact le_trans hd (Nat.mul_le_mul_right R (by simp))

/-- Extract a tree parent map `p : Fin k → Fin (k + 1)` with `(p i).val ≤ i.val` and a root
`q : Fin (k + 1)` anchored at `x` from any valid chain `f : Fin k → Finset (Site D L)` with
`x ∈ chainSupport R Z (List.ofFn f)`. -/
lemma chainValid_extract_tree {B : Finset (Site D L)} {ℓ R : ℕ} {Z : Finset (Site D L)}
    {k : ℕ} {f : Fin k → Finset (Site D L)}
    (hv : chainValid B ℓ R Z (List.ofFn f))
    {x : Site D L} (hx : x ∈ chainSupport R Z (List.ofFn f)) :
    let V : Fin (k + 1) → Finset (Site D L) := Fin.cons Z f
    ∃ (p : Fin k → Fin (k + 1)) (q : Fin (k + 1)),
      (∀ i : Fin k, (p i).val ≤ i.val) ∧
      (∃ a ∈ V q, latticeDistance x a ≤ (k + 1) * R) ∧
      (∀ i : Fin k, SetsWithinDist ((k + 1) * R) (V i.succ) (V (p i))) := by
  intro V
  have hlen : (List.ofFn f).length = k := List.length_ofFn
  have hnear := mem_chainSupport_exists_near R Z (List.ofFn f) hx
  have hq_ex : ∃ q : Fin (k + 1), ∃ a ∈ V q, latticeDistance x a ≤ (k + 1) * R := by
    rcases hnear with ⟨s, hsZ, hd⟩ | ⟨i, w, hw, hd⟩
    · exact ⟨0, s, hsZ, by rwa [hlen] at hd⟩
    · let i' : Fin k := ⟨i.val, by omega⟩
      have hget : (List.ofFn f).get i = f i' := by
        simpa [i'] using List.getElem_ofFn (f := f) (i := i.val) i'.isLt
      rw [hget] at hw
      rw [hlen] at hd
      exact ⟨i'.succ, w, by simpa [V] using hw, hd⟩
  obtain ⟨q, hq⟩ := hq_ex
  have hp_ex : ∀ i : Fin k, ∃ j : Fin (k + 1), j.val ≤ i.val ∧
      SetsWithinDist ((k + 1) * R) (V i.succ) (V j) := by
    intro i
    let iL : Fin (List.ofFn f).length := ⟨i.val, by omega⟩
    have hi := chainValid_prefix_tree (List.ofFn f) Z hv iL
    have hget_i : (List.ofFn f).get iL = f i := by
      simpa [iL] using List.getElem_ofFn (f := f) (i := i.val) i.isLt
    rcases hi with ⟨a, ha, s, hsZ, hd⟩ | ⟨jL, hjL, a, ha, b, hb, hd⟩
    · rw [hget_i] at ha
      rw [hlen] at hd
      exact ⟨0, Nat.zero_le _, a, by simpa [V] using ha, s, hsZ, hd⟩
    · let j : Fin k := ⟨jL.val, by omega⟩
      have hget_j : (List.ofFn f).get jL = f j := by
        simpa [j] using List.getElem_ofFn (f := f) (i := jL.val) j.isLt
      rw [hget_i] at ha
      rw [hget_j] at hb
      rw [hlen] at hd
      refine ⟨j.succ, ?_, a, by simpa [V] using ha, b, by simpa [V] using hb, hd⟩
      simp only [Fin.val_succ, j]
      have : jL.val < i.val := hjL
      omega
  choose p hp_le hp_dist using hp_ex
  exact ⟨p, q, hp_le, hq, hp_dist⟩

/-- Localized chain operator for a fixed list of long bonds `ws`. -/
def chainOp (h : Finset (Site D L) → Operator D L q)
    (B : Finset (Site D L)) (ℓ R : ℕ) :
    List (Finset (Site D L)) → ℝ → Finset (Site D L) → Operator D L q → Operator D L q
  | [], t, S, A => evolve (locShortHam h B ℓ S R) t A
  | W :: ws, t, S, A =>
      if W ∈ longBonds B ℓ ∧ ¬ Disjoint W (ballSet S R) then
        ∫ u in (0 : ℝ)..t,
          chainOp h B ℓ R ws (t - u) (ballSet S R ∪ W)
            (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A))
      else 0

lemma chainOp_param_props (B : Finset (Site D L)) (ℓ R : ℕ) (ws : List (Finset (Site D L))) :
    (∀ (T : Set ℝ), IsCompact T →
      ∀ (h : ℝ → Finset (Site D L) → Operator D L q) (A : ℝ → Operator D L q)
        (S : Finset (Site D L)),
        (∀ X, ContinuousOn (fun s => h s X) T) → ContinuousOn A T →
        ContinuousOn (fun p : ℝ × ℝ => chainOp (h p.1) B ℓ R ws p.2 S (A p.1))
          (T ×ˢ Set.univ)) ∧
    (∀ (h : Finset (Site D L) → Operator D L q) (t : ℝ) (S : Finset (Site D L))
      (A₁ A₂ : Operator D L q),
      chainOp h B ℓ R ws t S (A₁ + A₂) =
        chainOp h B ℓ R ws t S A₁ + chainOp h B ℓ R ws t S A₂) ∧
    (∀ (h : Finset (Site D L) → Operator D L q) (t : ℝ) (S : Finset (Site D L))
      (c : ℂ) (A : Operator D L q),
      chainOp h B ℓ R ws t S (c • A) = c • chainOp h B ℓ R ws t S A) := by
  induction ws with
  | nil =>
    refine ⟨?_, ?_, ?_⟩
    · intro T _ h A S hh hA
      have hH : ContinuousOn (fun s => locShortHam (h s) B ℓ S R) T :=
        continuousOn_finsetSum _ fun X _ => hh X
      exact continuousOn_evolve_param (H := fun s => locShortHam (h s) B ℓ S R) hH hA
    · intro h t S A₁ A₂; exact evolve_add_op _ t A₁ A₂
    · intro h t S c A; exact evolve_smul_op _ t c A
  | cons W ws ih =>
    rcases ih with ⟨ih_cont, ih_add, ih_smul⟩
    have ih_sum : ∀ (s : Finset (Configuration D L q)) (h : Finset (Site D L) → Operator D L q) (t : ℝ)
        (S : Finset (Site D L)) (f : Configuration D L q → Operator D L q),
        chainOp h B ℓ R ws t S (∑ i ∈ s, f i) = ∑ i ∈ s, chainOp h B ℓ R ws t S (f i) := by
      intro s h t S f
      induction s using Finset.induction_on with
      | empty =>
        have := ih_smul h t S 0 0; simpa using this
      | @insert i s hi ihs =>
        rw [Finset.sum_insert hi, Finset.sum_insert hi, ih_add, ihs]
    have hcont : ∀ (T : Set ℝ), IsCompact T →
        ∀ (h : ℝ → Finset (Site D L) → Operator D L q) (A : ℝ → Operator D L q)
          (S : Finset (Site D L)),
          (∀ X, ContinuousOn (fun s => h s X) T) → ContinuousOn A T →
          ContinuousOn (fun p : ℝ × ℝ => chainOp (h p.1) B ℓ R (W :: ws) p.2 S (A p.1))
            (T ×ˢ Set.univ) := by
      intro T hT h A S hh hA
      unfold chainOp
      by_cases hcond : W ∈ longBonds B ℓ ∧ ¬ Disjoint W (ballSet S R)
      · simp only [hcond, and_self, ite_true]
        have hF : ContinuousOn (fun z : (ℝ × ℝ) × ℝ =>
            chainOp (h z.1.1) B ℓ R ws (z.1.2 - z.2) (ballSet S R ∪ W)
              (Complex.I • CStar.comm (h z.1.1 W) (evolve (locShortHam (h z.1.1) B ℓ S R) z.2 (A z.1.1))))
            ((T ×ˢ Set.univ) ×ˢ Set.univ) := by
          have hdecomp : (fun z : (ℝ × ℝ) × ℝ =>
              chainOp (h z.1.1) B ℓ R ws (z.1.2 - z.2) (ballSet S R ∪ W)
                (Complex.I • CStar.comm (h z.1.1 W) (evolve (locShortHam (h z.1.1) B ℓ S R) z.2 (A z.1.1)))) =
            (fun z : (ℝ × ℝ) × ℝ =>
              ∑ a : Configuration D L q, ∑ b : Configuration D L q,
                (opEntry a b (Complex.I • CStar.comm (h z.1.1 W) (evolve (locShortHam (h z.1.1) B ℓ S R) z.2 (A z.1.1)))) •
                  chainOp (h z.1.1) B ℓ R ws (z.1.2 - z.2) (ballSet S R ∪ W) (basisOp a b)) := by
            funext z
            conv_lhs => rw [op_eq_sum_basisOp (Complex.I • CStar.comm (h z.1.1 W) (evolve (locShortHam (h z.1.1) B ℓ S R) z.2 (A z.1.1)))]
            rw [ih_sum]
            refine Finset.sum_congr rfl fun a _ => ?_
            rw [ih_sum]
            refine Finset.sum_congr rfl fun b _ => ?_
            rw [ih_smul]
          rw [hdecomp]
          have hH : ContinuousOn (fun s => locShortHam (h s) B ℓ S R) T :=
            continuousOn_finset_sum _ fun X _ => hh X
          have hinner_cont : ContinuousOn (fun z : (ℝ × ℝ) × ℝ =>
              Complex.I • CStar.comm (h z.1.1 W) (evolve (locShortHam (h z.1.1) B ℓ S R) z.2 (A z.1.1)))
              ((T ×ˢ Set.univ) ×ˢ Set.univ) := by
            have hev := continuousOn_evolve_triple hH hA
            have hhW : ContinuousOn (fun z : (ℝ × ℝ) × ℝ => h z.1.1 W)
                ((T ×ˢ Set.univ) ×ˢ Set.univ) :=
              (hh W).comp (continuous_fst.comp continuous_fst).continuousOn (fun _ hz => hz.1.1)
            exact ((hhW.mul hev).sub (hev.mul hhW)).const_smul Complex.I
          refine continuousOn_finset_sum _ fun a _ => continuousOn_finset_sum _ fun b _ => ?_
          have hcoeff := (continuous_entry a b).comp_continuousOn hinner_cont
          have hbasis : ContinuousOn (fun z : (ℝ × ℝ) × ℝ =>
              chainOp (h z.1.1) B ℓ R ws (z.1.2 - z.2) (ballSet S R ∪ W) (basisOp a b))
              ((T ×ˢ Set.univ) ×ˢ Set.univ) :=
            (ih_cont T hT h (fun _ => basisOp a b) (ballSet S R ∪ W) hh continuousOn_const).comp
              ((continuous_fst.comp continuous_fst).prodMk
                ((continuous_snd.comp continuous_fst).sub continuous_snd)).continuousOn
              (fun _ hz => ⟨hz.1.1, trivial⟩)
          exact hcoeff.smul hbasis
        exact continuousOn_intervalIntegral_param (F := fun s t u =>
          chainOp (h s) B ℓ R ws (t - u) (ballSet S R ∪ W)
            (Complex.I • CStar.comm (h s W) (evolve (locShortHam (h s) B ℓ S R) u (A s)))) hT hF
      · simp only [hcond, ite_false]
        exact continuousOn_const
    have hcont_u : ∀ (h : Finset (Site D L) → Operator D L q) (t : ℝ)
        (S : Finset (Site D L)) (A : Operator D L q),
        Continuous (fun u : ℝ =>
          chainOp h B ℓ R ws (t - u) (ballSet S R ∪ W)
            (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A))) := by
      intro h t S A
      have hdecomp : (fun u : ℝ =>
          chainOp h B ℓ R ws (t - u) (ballSet S R ∪ W)
            (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A))) =
        (fun u : ℝ => ∑ a : Configuration D L q, ∑ b : Configuration D L q,
          (opEntry a b (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A))) •
            chainOp h B ℓ R ws (t - u) (ballSet S R ∪ W) (basisOp a b)) := by
        funext u
        conv_lhs => rw [op_eq_sum_basisOp (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A))]
        rw [ih_sum]
        refine Finset.sum_congr rfl fun a _ => ?_
        rw [ih_sum]
        refine Finset.sum_congr rfl fun b _ => ?_
        rw [ih_smul]
      rw [hdecomp]
      have hev : Continuous (fun u : ℝ => evolve (locShortHam h B ℓ S R) u A) :=
        continuous_iff_continuousAt.mpr fun u => (hasDerivAt_evolve _ A u).continuousAt
      have hcomm : Continuous (fun u : ℝ => Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A)) :=
        (((continuous_mul_op_left (h W)).comp hev).sub ((continuous_mul_op_right (h W)).comp hev)).const_smul Complex.I
      refine continuous_finsetSum _ fun a _ => continuous_finsetSum _ fun b _ => ?_
      have hcoeff := (continuous_entry a b).comp hcomm
      have hbas_on := ih_cont ({0} : Set ℝ) isCompact_singleton (fun _ => h) (fun _ => basisOp a b)
        (ballSet S R ∪ W) (fun _ => continuousOn_const) continuousOn_const
      have hbas : Continuous (fun u : ℝ => chainOp h B ℓ R ws (t - u) (ballSet S R ∪ W) (basisOp a b)) :=
        continuousOn_univ.mp (hbas_on.comp (continuousOn_const.prodMk (continuous_const.sub continuous_id).continuousOn)
          (fun _ _ => ⟨rfl, trivial⟩))
      exact hcoeff.smul hbas
    refine ⟨hcont, ?_, ?_⟩
    · intro h t S A₁ A₂
      unfold chainOp
      by_cases hcond : W ∈ longBonds B ℓ ∧ ¬ Disjoint W (ballSet S R)
      · simp only [hcond, and_self, ite_true]
        have hfun : (fun u => chainOp h B ℓ R ws (t - u) (ballSet S R ∪ W)
            (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u (A₁ + A₂)))) =
          (fun u => chainOp h B ℓ R ws (t - u) (ballSet S R ∪ W)
              (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A₁)) +
            chainOp h B ℓ R ws (t - u) (ballSet S R ∪ W)
              (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A₂))) := by
          funext u; rw [evolve_add_op, comm_add_right, smul_add, ih_add]
        rw [hfun]
        exact intervalIntegral.integral_add
          ((hcont_u h t S A₁).intervalIntegrable 0 t)
          ((hcont_u h t S A₂).intervalIntegrable 0 t)
      · simp [hcond]
    · intro h t S c A
      unfold chainOp
      by_cases hcond : W ∈ longBonds B ℓ ∧ ¬ Disjoint W (ballSet S R)
      · rw [if_pos hcond, if_pos hcond]
        have hfun : (fun u => chainOp h B ℓ R ws (t - u) (ballSet S R ∪ W)
            (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u (c • A)))) =
          (fun u => c • chainOp h B ℓ R ws (t - u) (ballSet S R ∪ W)
            (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A))) := by
          funext u; rw [evolve_smul_op, comm_smul_right, smul_comm Complex.I c, ih_smul]
        rw [hfun, intervalIntegral.integral_smul]
      · simp [hcond]

lemma chainOp_continuousOn_param {T : Set ℝ} (hT : IsCompact T)
    {h : ℝ → Finset (Site D L) → Operator D L q} {A : ℝ → Operator D L q}
    (hh : ∀ X, ContinuousOn (fun s => h s X) T) (hA : ContinuousOn A T)
    (B : Finset (Site D L)) (ℓ R : ℕ) (ws : List (Finset (Site D L))) (S : Finset (Site D L)) :
    ContinuousOn (fun p : ℝ × ℝ => chainOp (h p.1) B ℓ R ws p.2 S (A p.1)) (T ×ˢ Set.univ) :=
  (chainOp_param_props B ℓ R ws).1 T hT h A S hh hA

private lemma chainOp_integrand_continuous (h : Finset (Site D L) → Operator D L q)
    (B : Finset (Site D L)) (ℓ R : ℕ) (W : Finset (Site D L)) (ws : List (Finset (Site D L)))
    (t : ℝ) (S : Finset (Site D L)) (A : Operator D L q) :
    Continuous (fun u : ℝ =>
      chainOp h B ℓ R ws (t - u) (ballSet S R ∪ W)
        (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A))) := by
  have ih_add := (chainOp_param_props (q := q) B ℓ R ws).2.1
  have ih_smul := (chainOp_param_props (q := q) B ℓ R ws).2.2
  have ih_sum : ∀ (s : Finset (Configuration D L q)) (t' : ℝ) (S' : Finset (Site D L))
      (f : Configuration D L q → Operator D L q),
      chainOp h B ℓ R ws t' S' (∑ i ∈ s, f i) = ∑ i ∈ s, chainOp h B ℓ R ws t' S' (f i) := by
    intro s t' S' f
    induction s using Finset.induction_on with
    | empty => have := ih_smul h t' S' 0 0; simpa using this
    | @insert i s hi ihs => rw [Finset.sum_insert hi, Finset.sum_insert hi, ih_add, ihs]
  have hdecomp : (fun u : ℝ =>
      chainOp h B ℓ R ws (t - u) (ballSet S R ∪ W)
        (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A))) =
    (fun u : ℝ => ∑ a : Configuration D L q, ∑ b : Configuration D L q,
      (opEntry a b (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A))) •
        chainOp h B ℓ R ws (t - u) (ballSet S R ∪ W) (basisOp a b)) := by
    funext u
    conv_lhs => rw [op_eq_sum_basisOp (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A))]
    rw [ih_sum]
    refine Finset.sum_congr rfl fun a _ => ?_
    rw [ih_sum]
    refine Finset.sum_congr rfl fun b _ => ?_
    rw [ih_smul]
  rw [hdecomp]
  have hev : Continuous (fun u : ℝ => evolve (locShortHam h B ℓ S R) u A) :=
    continuous_iff_continuousAt.mpr fun u => (hasDerivAt_evolve _ A u).continuousAt
  have hcomm : Continuous (fun u : ℝ => Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A)) :=
    (((continuous_mul_op_left (h W)).comp hev).sub ((continuous_mul_op_right (h W)).comp hev)).const_smul Complex.I
  refine continuous_finsetSum _ fun a _ => continuous_finsetSum _ fun b _ => ?_
  have hcoeff := (continuous_entry a b).comp hcomm
  have hbas_on := chainOp_continuousOn_param (T := ({0} : Set ℝ)) isCompact_singleton
    (h := fun _ => h) (A := fun _ => basisOp a b) (fun _ => continuousOn_const) continuousOn_const
    B ℓ R ws (ballSet S R ∪ W)
  have hbas : Continuous (fun u : ℝ => chainOp h B ℓ R ws (t - u) (ballSet S R ∪ W) (basisOp a b)) :=
    continuousOn_univ.mp (hbas_on.comp (continuousOn_const.prodMk (continuous_const.sub continuous_id).continuousOn)
      (fun _ _ => ⟨rfl, trivial⟩))
  exact hcoeff.smul hbas

lemma chainOp_isSupportedOn (hq : 0 < q) {h : Finset (Site D L) → Operator D L q}
    (hsupp : ∀ X, IsSupportedOn X (h X)) (B : Finset (Site D L)) (ℓ R : ℕ)
    (ws : List (Finset (Site D L))) :
    ∀ (t : ℝ) (S : Finset (Site D L)) {A : Operator D L q}, IsSupportedOn S A →
      IsSupportedOn (chainSupport R S ws) (chainOp h B ℓ R ws t S A) := by
  induction ws with
  | nil =>
    intro t S A hA
    exact isSupportedOn_evolve (locShortHam_isSupportedOn_ballSet hsupp B S ℓ R)
      (isSupportedOn_mono (subset_ballSet S R) hA) t
  | cons W ws ih =>
    intro t S A hA
    unfold chainOp chainSupport
    by_cases hcond : W ∈ longBonds B ℓ ∧ ¬ Disjoint W (ballSet S R)
    · simp only [hcond, and_self, ite_true]
      refine isSupportedOn_intervalIntegral hq
        ((chainOp_integrand_continuous h B ℓ R W ws t S A).intervalIntegrable 0 t) fun u => ?_
      have hev : IsSupportedOn (ballSet S R ∪ W) (evolve (locShortHam h B ℓ S R) u A) :=
        isSupportedOn_mono Finset.subset_union_left
          (isSupportedOn_evolve (locShortHam_isSupportedOn_ballSet hsupp B S ℓ R)
            (isSupportedOn_mono (subset_ballSet S R) hA) u)
      have hhW : IsSupportedOn (ballSet S R ∪ W) (h W) :=
        isSupportedOn_mono Finset.subset_union_right (hsupp W)
      have hcomm : IsSupportedOn (ballSet S R ∪ W)
          (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A)) :=
        isSupportedOn_smul Complex.I (isSupportedOn_sub (isSupportedOn_mul hhW hev) (isSupportedOn_mul hev hhW))
      exact ih (t - u) (ballSet S R ∪ W) hcomm
    · simp only [hcond, ite_false]
      exact isSupportedOn_zero _

lemma chainOp_isSupportedOn_B (hq : 0 < q) {h : Finset (Site D L) → Operator D L q}
    (hsupp : ∀ X, IsSupportedOn X (h X)) (B : Finset (Site D L)) (ℓ R : ℕ)
    (ws : List (Finset (Site D L))) :
    ∀ (t : ℝ) (S : Finset (Site D L)) {A : Operator D L q}, IsSupportedOn B A →
      IsSupportedOn B (chainOp h B ℓ R ws t S A) := by
  induction ws with
  | nil =>
    intro t S A hA
    exact isSupportedOn_evolve (locShortHam_isSupportedOn_B hsupp B S ℓ R) hA t
  | cons W ws ih =>
    intro t S A hA
    unfold chainOp
    by_cases hcond : W ∈ longBonds B ℓ ∧ ¬ Disjoint W (ballSet S R)
    · simp only [hcond, and_self, ite_true]
      refine isSupportedOn_intervalIntegral hq
        ((chainOp_integrand_continuous h B ℓ R W ws t S A).intervalIntegrable 0 t) fun u => ?_
      have hev : IsSupportedOn B (evolve (locShortHam h B ℓ S R) u A) :=
        isSupportedOn_evolve (locShortHam_isSupportedOn_B hsupp B S ℓ R) hA u
      have hWB : W ⊆ B := by
        have hW := hcond.1
        simp only [longBonds, twoBodyBonds, Finset.mem_filter, Finset.mem_univ, true_and] at hW
        exact hW.1.1
      have hhW : IsSupportedOn B (h W) := isSupportedOn_mono hWB (hsupp W)
      have hcomm : IsSupportedOn B
          (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A)) :=
        isSupportedOn_smul Complex.I (isSupportedOn_sub (isSupportedOn_mul hhW hev) (isSupportedOn_mul hev hhW))
      exact ih (t - u) (ballSet S R ∪ W) hcomm
    · simp only [hcond, ite_false]
      exact isSupportedOn_zero _

lemma chainOp_isSelfAdjoint {h : Finset (Site D L) → Operator D L q}
    (hsa : ∀ X, IsSelfAdjoint (h X)) (B : Finset (Site D L)) (ℓ R : ℕ)
    (ws : List (Finset (Site D L))) :
    ∀ (t : ℝ) (S : Finset (Site D L)) {A : Operator D L q}, IsSelfAdjoint A →
      IsSelfAdjoint (chainOp h B ℓ R ws t S A) := by
  induction ws with
  | nil =>
    intro t S A hA
    exact isSelfAdjoint_evolve (locShortHam_isSelfAdjoint hsa B S ℓ R) hA t
  | cons W ws ih =>
    intro t S A hA
    unfold chainOp
    by_cases hcond : W ∈ longBonds B ℓ ∧ ¬ Disjoint W (ballSet S R)
    · simp only [hcond, and_self, ite_true]
      refine isSelfAdjoint_intervalIntegral
        ((chainOp_integrand_continuous h B ℓ R W ws t S A).intervalIntegrable 0 t) fun u => ?_
      exact ih (t - u) (ballSet S R ∪ W)
        (isSelfAdjoint_I_smul_comm (hsa W)
          (isSelfAdjoint_evolve (locShortHam_isSelfAdjoint hsa B S ℓ R) hA u))
    · simp only [hcond, ite_false]
      exact IsSelfAdjoint.zero _

lemma chainOp_eq_zero_of_not_valid (h : Finset (Site D L) → Operator D L q)
    (B : Finset (Site D L)) (ℓ R : ℕ) (ws : List (Finset (Site D L))) :
    ∀ (t : ℝ) (S : Finset (Site D L)) (A : Operator D L q),
      ¬ chainValid B ℓ R S ws → chainOp h B ℓ R ws t S A = 0 := by
  induction ws with
  | nil => intro _ _ _ h; exact absurd trivial h
  | cons W ws ih =>
    intro t S A hnv
    unfold chainOp
    by_cases hcond : W ∈ longBonds B ℓ ∧ ¬ Disjoint W (ballSet S R)
    · simp only [hcond, and_self, ite_true]
      have hnv' : ¬ chainValid B ℓ R (ballSet S R ∪ W) ws := fun hv => hnv ⟨hcond.1, hcond.2, hv⟩
      have h0 : ∀ u : ℝ, chainOp h B ℓ R ws (t - u) (ballSet S R ∪ W)
          (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A)) = 0 :=
        fun u => ih (t - u) (ballSet S R ∪ W) _ hnv'
      simp [h0]
    · simp [hcond]

lemma chainOp_norm_le {h : Finset (Site D L) → Operator D L q}
    (hsa : ∀ X, IsSelfAdjoint (h X)) (B : Finset (Site D L)) (ℓ R : ℕ)
    (ws : List (Finset (Site D L))) :
    ∀ (t : ℝ) (S : Finset (Site D L)) (A : Operator D L q),
      ‖chainOp h B ℓ R ws t S A‖ ≤
        (2 * |t|) ^ ws.length * (ws.map fun W => ‖h W‖).prod * ‖A‖ := by
  induction ws with
  | nil =>
    intro t S A
    simp [chainOp, norm_evolve (locShortHam_isSelfAdjoint hsa B S ℓ R)]
  | cons W ws ih =>
    intro t S A
    unfold chainOp
    by_cases hcond : W ∈ longBonds B ℓ ∧ ¬ Disjoint W (ballSet S R)
    · simp only [hcond, and_self, ite_true, List.length_cons, List.map_cons, List.prod_cons]
      have hle := intervalIntegral.norm_integral_le_of_norm_le_const (a := (0 : ℝ)) (b := t)
        (C := (2 * |t|) ^ ws.length * (ws.map fun U => ‖h U‖).prod * (2 * ‖h W‖ * ‖A‖)) fun u hu => by
          have htu := (abs_sub_le_of_mem_uIoc hu).1
          have hcomm : ‖Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A)‖ ≤
              2 * ‖h W‖ * ‖A‖ := by
            rw [norm_smul, Complex.norm_I, one_mul]
            calc
              ‖CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A)‖
                  ≤ 2 * ‖h W‖ * ‖evolve (locShortHam h B ℓ S R) u A‖ := norm_comm_le _ _
              _ = 2 * ‖h W‖ * ‖A‖ := by rw [norm_evolve (locShortHam_isSelfAdjoint hsa B S ℓ R)]
          have hprod_nn : 0 ≤ (ws.map fun U => ‖h U‖).prod :=
            List.prod_nonneg fun x hx => by
              rw [List.mem_map] at hx
              rcases hx with ⟨U, _, rfl⟩
              exact norm_nonneg _
          calc
            ‖chainOp h B ℓ R ws (t - u) (ballSet S R ∪ W)
                (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A))‖
                ≤ (2 * |t - u|) ^ ws.length * (ws.map fun U => ‖h U‖).prod *
                    ‖Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A)‖ := ih _ _ _
            _ ≤ (2 * |t|) ^ ws.length * (ws.map fun U => ‖h U‖).prod * (2 * ‖h W‖ * ‖A‖) := by
                  gcongr
      rw [sub_zero] at hle
      calc
        ‖∫ u in (0 : ℝ)..t, chainOp h B ℓ R ws (t - u) (ballSet S R ∪ W)
            (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A))‖
            ≤ (2 * |t|) ^ ws.length * (ws.map fun U => ‖h U‖).prod * (2 * ‖h W‖ * ‖A‖) * |t| := hle
        _ = (2 * |t|) ^ (ws.length + 1) * (‖h W‖ * (ws.map fun U => ‖h U‖).prod) * ‖A‖ := by
              rw [pow_succ]; ring
    · simp only [hcond, ite_false, norm_zero]
      have hprod_nn : 0 ≤ ((W :: ws).map fun U => ‖h U‖).prod :=
        List.prod_nonneg fun x hx => by
          rw [List.mem_map] at hx
          rcases hx with ⟨U, _, rfl⟩
          exact norm_nonneg _
      positivity

/-- Exact cancellation: if `B₁ ⊆ B₂` and the chain's full support lies inside `B₁`, then
`chainOp` is IDENTICAL for `B₁` and `B₂`! -/
lemma chainOp_cancel (h : Finset (Site D L) → Operator D L q)
    {B₁ B₂ : Finset (Site D L)} (hB : B₁ ⊆ B₂) (ℓ R : ℕ)
    (ws : List (Finset (Site D L))) :
    ∀ (t : ℝ) (S : Finset (Site D L)) (A : Operator D L q),
      chainSupport R S ws ⊆ B₁ →
      chainOp h B₁ ℓ R ws t S A = chainOp h B₂ ℓ R ws t S A := by
  induction ws with
  | nil =>
    intro t S A hsub
    simp only [chainSupport] at hsub
    have hinter1 : B₁ ∩ ballSet S R = ballSet S R := Finset.inter_eq_right.mpr hsub
    have hinter2 : B₂ ∩ ballSet S R = ballSet S R :=
      Finset.inter_eq_right.mpr (Finset.Subset.trans hsub hB)
    simp [chainOp, locShortHam, hinter1, hinter2]
  | cons W ws ih =>
    intro t S A hsub
    have hball_sub : ballSet S R ⊆ B₁ :=
      Finset.Subset.trans (ballSet_subset_chainSupport R S (W :: ws)) hsub
    have hW_sub : W ⊆ B₁ :=
      Finset.Subset.trans (mem_list_subset_chainSupport R S (W :: ws) W (by simp)) hsub
    have hinter1 : B₁ ∩ ballSet S R = ballSet S R := Finset.inter_eq_right.mpr hball_sub
    have hinter2 : B₂ ∩ ballSet S R = ballSet S R :=
      Finset.inter_eq_right.mpr (Finset.Subset.trans hball_sub hB)
    have hloc_eq : locShortHam h B₁ ℓ S R = locShortHam h B₂ ℓ S R := by
      simp [locShortHam, hinter1, hinter2]
    have hW_iff : W ∈ longBonds B₁ ℓ ↔ W ∈ longBonds B₂ ℓ := by
      simp only [longBonds, twoBodyBonds, Finset.mem_filter, Finset.mem_univ, true_and]
      exact ⟨fun ⟨⟨_, h1⟩, h2⟩ => ⟨⟨Finset.Subset.trans hW_sub hB, h1⟩, h2⟩,
        fun ⟨⟨_, h1⟩, h2⟩ => ⟨⟨hW_sub, h1⟩, h2⟩⟩
    unfold chainOp
    simp only [hW_iff, hloc_eq]
    by_cases hcond : W ∈ longBonds B₂ ℓ ∧ ¬ Disjoint W (ballSet S R)
    · simp only [hcond, and_self, ite_true]
      refine intervalIntegral.integral_congr fun u _ => ?_
      exact ih (t - u) (ballSet S R ∪ W) _ hsub
    · simp [hcond]

/-- Localized `k`-th Duhamel term (recursive sum of `chainOp`). -/
def locDuhamel (h : Finset (Site D L) → Operator D L q)
    (B : Finset (Site D L)) (ℓ R : ℕ) :
    ℕ → ℝ → Finset (Site D L) → Operator D L q → Operator D L q
  | 0, t, S, A => evolve (locShortHam h B ℓ S R) t A
  | k + 1, t, S, A =>
      ∑ W ∈ (longBonds B ℓ).filter (fun W => ¬ Disjoint W (ballSet S R)),
        ∫ u in (0 : ℝ)..t,
          locDuhamel h B ℓ R k (t - u) (ballSet S R ∪ W)
            (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A))

/-- Localized `k`-th Duhamel remainder. -/
def locRem (h : Finset (Site D L) → Operator D L q)
    (B : Finset (Site D L)) (ℓ R : ℕ) :
    ℕ → ℝ → Finset (Site D L) → Operator D L q → Operator D L q
  | 0, t, _, A => evolve (ballHam h B) t A
  | k + 1, t, S, A =>
      ∑ W ∈ (longBonds B ℓ).filter (fun W => ¬ Disjoint W (ballSet S R)),
        ∫ u in (0 : ℝ)..t,
          locRem h B ℓ R k (t - u) (ballSet S R ∪ W)
            (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A))

lemma locDuhamel_eq_sum_chainOp (h : Finset (Site D L) → Operator D L q)
    (B : Finset (Site D L)) (ℓ R : ℕ) (k : ℕ) :
    ∀ (t : ℝ) (S : Finset (Site D L)) (A : Operator D L q),
      locDuhamel h B ℓ R k t S A =
        ∑ f : Fin k → Finset (Site D L), chainOp h B ℓ R (List.ofFn f) t S A := by
  induction k with
  | zero =>
    intro t S A
    simp [locDuhamel, chainOp]
  | succ k ih =>
    intro t S A
    unfold locDuhamel
    let e : (Fin (k + 1) → Finset (Site D L)) ≃
        Finset (Site D L) × (Fin k → Finset (Site D L)) :=
      { toFun := fun f => (f 0, fun i => f i.succ)
        invFun := fun p => Fin.cons p.1 p.2
        left_inv := fun f => by funext i; refine Fin.cases rfl (fun _ => rfl) i
        right_inv := fun p => Prod.ext rfl (funext fun _ => rfl) }
    have hsplit : ∑ f : Fin (k + 1) → Finset (Site D L),
        chainOp h B ℓ R (List.ofFn f) t S A =
      ∑ W : Finset (Site D L), ∑ g : Fin k → Finset (Site D L),
        chainOp h B ℓ R (W :: List.ofFn g) t S A := by
      rw [← Equiv.sum_comp e.symm, Fintype.sum_prod_type]
      refine Finset.sum_congr rfl fun W _ => Finset.sum_congr rfl fun g _ => ?_
      have hof : List.ofFn (Fin.cons W g) = W :: List.ofFn g := by
        rw [List.ofFn_succ]; simp
      simpa [e] using congr_arg (fun l => chainOp h B ℓ R l t S A) hof
    rw [hsplit]
    have hfilt : ∑ W : Finset (Site D L), ∑ g : Fin k → Finset (Site D L),
        chainOp h B ℓ R (W :: List.ofFn g) t S A =
      ∑ W ∈ (longBonds B ℓ).filter (fun W => ¬ Disjoint W (ballSet S R)),
        ∑ g : Fin k → Finset (Site D L), chainOp h B ℓ R (W :: List.ofFn g) t S A := by
      symm
      refine Finset.sum_subset (Finset.subset_univ _) fun W _ hW => ?_
      have hcond : ¬ (W ∈ longBonds B ℓ ∧ ¬ Disjoint W (ballSet S R)) := by
        simpa [Finset.mem_filter] using hW
      refine Finset.sum_eq_zero fun g _ => ?_
      simp [chainOp, hcond]
    rw [hfilt]
    refine Finset.sum_congr rfl fun W hW => ?_
    have hcond : W ∈ longBonds B ℓ ∧ ¬ Disjoint W (ballSet S R) := by
      simpa [Finset.mem_filter] using hW
    simp only [chainOp, hcond, and_self, ite_true, not_false_eq_true]
    have hint_g : ∀ g ∈ (Finset.univ : Finset (Fin k → Finset (Site D L))),
        IntervalIntegrable (fun u : ℝ =>
          chainOp h B ℓ R (List.ofFn g) (t - u) (ballSet S R ∪ W)
            (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A)))
          MeasureTheory.volume 0 t :=
      fun g _ => (chainOp_integrand_continuous h B ℓ R W (List.ofFn g) t S A).intervalIntegrable 0 t
    have hsum_int := intervalIntegral.integral_finsetSum hint_g
    rw [← hsum_int]
    refine intervalIntegral.integral_congr fun u _ => ?_
    exact ih (t - u) (ballSet S R ∪ W) _

lemma locDuhamel_continuousOn_param {T : Set ℝ} (hT : IsCompact T)
    {h : ℝ → Finset (Site D L) → Operator D L q} {A : ℝ → Operator D L q}
    (hh : ∀ X, ContinuousOn (fun s => h s X) T) (hA : ContinuousOn A T)
    (B : Finset (Site D L)) (ℓ R k : ℕ) (S : Finset (Site D L)) :
    ContinuousOn (fun p : ℝ × ℝ => locDuhamel (h p.1) B ℓ R k p.2 S (A p.1)) (T ×ˢ Set.univ) := by
  have heq : (fun p : ℝ × ℝ => locDuhamel (h p.1) B ℓ R k p.2 S (A p.1)) =
      (fun p : ℝ × ℝ => ∑ f : Fin k → Finset (Site D L),
        chainOp (h p.1) B ℓ R (List.ofFn f) p.2 S (A p.1)) := by
    funext p; exact locDuhamel_eq_sum_chainOp _ B ℓ R k p.2 S _
  rw [heq]
  exact continuousOn_finset_sum _ fun f _ =>
    chainOp_continuousOn_param hT hh hA B ℓ R (List.ofFn f) S

lemma locDuhamel_isSelfAdjoint {h : Finset (Site D L) → Operator D L q}
    (hsa : ∀ X, IsSelfAdjoint (h X)) (B : Finset (Site D L)) (ℓ R k : ℕ)
    (t : ℝ) (S : Finset (Site D L)) {A : Operator D L q} (hA : IsSelfAdjoint A) :
    IsSelfAdjoint (locDuhamel h B ℓ R k t S A) := by
  rw [locDuhamel_eq_sum_chainOp, IsSelfAdjoint, star_sum]
  exact Finset.sum_congr rfl fun f _ => (chainOp_isSelfAdjoint hsa B ℓ R (List.ofFn f) t S hA).star_eq

lemma locDuhamel_isSupportedOn_B (hq : 0 < q) {h : Finset (Site D L) → Operator D L q}
    (hsupp : ∀ X, IsSupportedOn X (h X)) (B : Finset (Site D L)) (ℓ R k : ℕ)
    (t : ℝ) (S : Finset (Site D L)) {A : Operator D L q} (hA : IsSupportedOn B A) :
    IsSupportedOn B (locDuhamel h B ℓ R k t S A) := by
  rw [locDuhamel_eq_sum_chainOp]
  exact isSupportedOn_sum _ fun f _ => chainOp_isSupportedOn_B hq hsupp B ℓ R (List.ofFn f) t S hA

lemma locRem_param_props (B : Finset (Site D L)) (ℓ R : ℕ) (k : ℕ) :
    (∀ (T : Set ℝ), IsCompact T →
      ∀ (h : ℝ → Finset (Site D L) → Operator D L q) (A : ℝ → Operator D L q)
        (S : Finset (Site D L)),
        (∀ X, ContinuousOn (fun s => h s X) T) → ContinuousOn A T →
        ContinuousOn (fun p : ℝ × ℝ => locRem (h p.1) B ℓ R k p.2 S (A p.1))
          (T ×ˢ Set.univ)) ∧
    (∀ (h : Finset (Site D L) → Operator D L q) (t : ℝ) (S : Finset (Site D L))
      (A₁ A₂ : Operator D L q),
      locRem h B ℓ R k t S (A₁ + A₂) =
        locRem h B ℓ R k t S A₁ + locRem h B ℓ R k t S A₂) ∧
    (∀ (h : Finset (Site D L) → Operator D L q) (t : ℝ) (S : Finset (Site D L))
      (c : ℂ) (A : Operator D L q),
      locRem h B ℓ R k t S (c • A) = c • locRem h B ℓ R k t S A) := by
  induction k with
  | zero =>
    refine ⟨?_, ?_, ?_⟩
    · intro T _ h A _ hh hA
      have hH : ContinuousOn (fun s => ballHam (h s) B) T :=
        continuousOn_finsetSum _ fun X _ => hh X
      exact continuousOn_evolve_param (H := fun s => ballHam (h s) B) hH hA
    · intro h t _ A₁ A₂; exact evolve_add_op _ t A₁ A₂
    · intro h t _ c A; exact evolve_smul_op _ t c A
  | succ k ih =>
    rcases ih with ⟨ih_cont, ih_add, ih_smul⟩
    have ih_sum : ∀ (s : Finset (Configuration D L q)) (h : Finset (Site D L) → Operator D L q) (t : ℝ)
        (S : Finset (Site D L)) (f : Configuration D L q → Operator D L q),
        locRem h B ℓ R k t S (∑ i ∈ s, f i) = ∑ i ∈ s, locRem h B ℓ R k t S (f i) := by
      intro s h t S f
      induction s using Finset.induction_on with
      | empty => have := ih_smul h t S 0 0; simpa using this
      | @insert i s hi ihs => rw [Finset.sum_insert hi, Finset.sum_insert hi, ih_add, ihs]
    have hcont : ∀ (T : Set ℝ), IsCompact T →
        ∀ (h : ℝ → Finset (Site D L) → Operator D L q) (A : ℝ → Operator D L q)
          (S : Finset (Site D L)),
          (∀ X, ContinuousOn (fun s => h s X) T) → ContinuousOn A T →
          ContinuousOn (fun p : ℝ × ℝ => locRem (h p.1) B ℓ R (k + 1) p.2 S (A p.1))
            (T ×ˢ Set.univ) := by
      intro T hT h A S hh hA
      unfold locRem
      refine continuousOn_finset_sum _ fun W _ => ?_
      have hF : ContinuousOn (fun z : (ℝ × ℝ) × ℝ =>
          locRem (h z.1.1) B ℓ R k (z.1.2 - z.2) (ballSet S R ∪ W)
            (Complex.I • CStar.comm (h z.1.1 W) (evolve (locShortHam (h z.1.1) B ℓ S R) z.2 (A z.1.1))))
          ((T ×ˢ Set.univ) ×ˢ Set.univ) := by
        have hdecomp : (fun z : (ℝ × ℝ) × ℝ =>
            locRem (h z.1.1) B ℓ R k (z.1.2 - z.2) (ballSet S R ∪ W)
              (Complex.I • CStar.comm (h z.1.1 W) (evolve (locShortHam (h z.1.1) B ℓ S R) z.2 (A z.1.1)))) =
          (fun z : (ℝ × ℝ) × ℝ =>
            ∑ a : Configuration D L q, ∑ b : Configuration D L q,
              (opEntry a b (Complex.I • CStar.comm (h z.1.1 W) (evolve (locShortHam (h z.1.1) B ℓ S R) z.2 (A z.1.1)))) •
                locRem (h z.1.1) B ℓ R k (z.1.2 - z.2) (ballSet S R ∪ W) (basisOp a b)) := by
          funext z
          conv_lhs => rw [op_eq_sum_basisOp (Complex.I • CStar.comm (h z.1.1 W) (evolve (locShortHam (h z.1.1) B ℓ S R) z.2 (A z.1.1)))]
          rw [ih_sum]
          refine Finset.sum_congr rfl fun a _ => ?_
          rw [ih_sum]
          refine Finset.sum_congr rfl fun b _ => ?_
          rw [ih_smul]
        rw [hdecomp]
        have hH : ContinuousOn (fun s => locShortHam (h s) B ℓ S R) T :=
          continuousOn_finset_sum _ fun X _ => hh X
        have hinner_cont : ContinuousOn (fun z : (ℝ × ℝ) × ℝ =>
            Complex.I • CStar.comm (h z.1.1 W) (evolve (locShortHam (h z.1.1) B ℓ S R) z.2 (A z.1.1)))
            ((T ×ˢ Set.univ) ×ˢ Set.univ) := by
          have hev := continuousOn_evolve_triple hH hA
          have hhW : ContinuousOn (fun z : (ℝ × ℝ) × ℝ => h z.1.1 W)
              ((T ×ˢ Set.univ) ×ˢ Set.univ) :=
            (hh W).comp (continuous_fst.comp continuous_fst).continuousOn (fun _ hz => hz.1.1)
          exact ((hhW.mul hev).sub (hev.mul hhW)).const_smul Complex.I
        refine continuousOn_finset_sum _ fun a _ => continuousOn_finset_sum _ fun b _ => ?_
        have hcoeff := (continuous_entry a b).comp_continuousOn hinner_cont
        have hbasis : ContinuousOn (fun z : (ℝ × ℝ) × ℝ =>
            locRem (h z.1.1) B ℓ R k (z.1.2 - z.2) (ballSet S R ∪ W) (basisOp a b))
            ((T ×ˢ Set.univ) ×ˢ Set.univ) :=
          (ih_cont T hT h (fun _ => basisOp a b) (ballSet S R ∪ W) hh continuousOn_const).comp
            ((continuous_fst.comp continuous_fst).prodMk
              ((continuous_snd.comp continuous_fst).sub continuous_snd)).continuousOn
            (fun _ hz => ⟨hz.1.1, trivial⟩)
        exact hcoeff.smul hbasis
      exact continuousOn_intervalIntegral_param (F := fun s t u =>
        locRem (h s) B ℓ R k (t - u) (ballSet S R ∪ W)
          (Complex.I • CStar.comm (h s W) (evolve (locShortHam (h s) B ℓ S R) u (A s)))) hT hF
    have hcont_u : ∀ (h : Finset (Site D L) → Operator D L q) (t : ℝ)
        (S W : Finset (Site D L)) (A : Operator D L q),
        Continuous (fun u : ℝ =>
          locRem h B ℓ R k (t - u) (ballSet S R ∪ W)
            (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A))) := by
      intro h t S W A
      have hdecomp : (fun u : ℝ =>
          locRem h B ℓ R k (t - u) (ballSet S R ∪ W)
            (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A))) =
        (fun u : ℝ => ∑ a : Configuration D L q, ∑ b : Configuration D L q,
          (opEntry a b (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A))) •
            locRem h B ℓ R k (t - u) (ballSet S R ∪ W) (basisOp a b)) := by
        funext u
        conv_lhs => rw [op_eq_sum_basisOp (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A))]
        rw [ih_sum]
        refine Finset.sum_congr rfl fun a _ => ?_
        rw [ih_sum]
        refine Finset.sum_congr rfl fun b _ => ?_
        rw [ih_smul]
      rw [hdecomp]
      have hev : Continuous (fun u : ℝ => evolve (locShortHam h B ℓ S R) u A) :=
        continuous_iff_continuousAt.mpr fun u => (hasDerivAt_evolve _ A u).continuousAt
      have hcomm : Continuous (fun u : ℝ => Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A)) :=
        (((continuous_mul_op_left (h W)).comp hev).sub ((continuous_mul_op_right (h W)).comp hev)).const_smul Complex.I
      refine continuous_finsetSum _ fun a _ => continuous_finsetSum _ fun b _ => ?_
      have hcoeff := (continuous_entry a b).comp hcomm
      have hbas_on := ih_cont ({0} : Set ℝ) isCompact_singleton (fun _ => h) (fun _ => basisOp a b)
        (ballSet S R ∪ W) (fun _ => continuousOn_const) continuousOn_const
      have hbas : Continuous (fun u : ℝ => locRem h B ℓ R k (t - u) (ballSet S R ∪ W) (basisOp a b)) :=
        continuousOn_univ.mp (hbas_on.comp (continuousOn_const.prodMk (continuous_const.sub continuous_id).continuousOn)
          (fun _ _ => ⟨rfl, trivial⟩))
      exact hcoeff.smul hbas
    refine ⟨hcont, ?_, ?_⟩
    · intro h t S A₁ A₂
      unfold locRem
      rw [← Finset.sum_add_distrib]
      refine Finset.sum_congr rfl fun W _ => ?_
      have hfun : (fun u => locRem h B ℓ R k (t - u) (ballSet S R ∪ W)
          (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u (A₁ + A₂)))) =
        (fun u => locRem h B ℓ R k (t - u) (ballSet S R ∪ W)
            (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A₁)) +
          locRem h B ℓ R k (t - u) (ballSet S R ∪ W)
            (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A₂))) := by
        funext u; rw [evolve_add_op, comm_add_right, smul_add, ih_add]
      rw [hfun]
      exact intervalIntegral.integral_add
        ((hcont_u h t S W A₁).intervalIntegrable 0 t)
        ((hcont_u h t S W A₂).intervalIntegrable 0 t)
    · intro h t S c A
      unfold locRem
      rw [Finset.smul_sum]
      refine Finset.sum_congr rfl fun W _ => ?_
      have hfun : (fun u => locRem h B ℓ R k (t - u) (ballSet S R ∪ W)
          (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u (c • A)))) =
        (fun u => c • locRem h B ℓ R k (t - u) (ballSet S R ∪ W)
          (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A))) := by
        funext u; rw [evolve_smul_op, comm_smul_right, smul_comm Complex.I c, ih_smul]
      rw [hfun, intervalIntegral.integral_smul]

lemma locRem_continuousOn_param {T : Set ℝ} (hT : IsCompact T)
    {h : ℝ → Finset (Site D L) → Operator D L q} {A : ℝ → Operator D L q}
    (hh : ∀ X, ContinuousOn (fun s => h s X) T) (hA : ContinuousOn A T)
    (B : Finset (Site D L)) (ℓ R k : ℕ) (S : Finset (Site D L)) :
    ContinuousOn (fun p : ℝ × ℝ => locRem (h p.1) B ℓ R k p.2 S (A p.1)) (T ×ˢ Set.univ) :=
  (locRem_param_props B ℓ R k).1 T hT h A S hh hA

private lemma locRem_integrand_continuous (h : Finset (Site D L) → Operator D L q)
    (B : Finset (Site D L)) (ℓ R k : ℕ) (t : ℝ) (S W : Finset (Site D L)) (A : Operator D L q) :
    Continuous (fun u : ℝ =>
      locRem h B ℓ R k (t - u) (ballSet S R ∪ W)
        (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A))) := by
  have ih_add := (locRem_param_props (q := q) B ℓ R k).2.1
  have ih_smul := (locRem_param_props (q := q) B ℓ R k).2.2
  have ih_sum : ∀ (s : Finset (Configuration D L q)) (t' : ℝ) (S' : Finset (Site D L))
      (f : Configuration D L q → Operator D L q),
      locRem h B ℓ R k t' S' (∑ i ∈ s, f i) = ∑ i ∈ s, locRem h B ℓ R k t' S' (f i) := by
    intro s t' S' f
    induction s using Finset.induction_on with
    | empty => have := ih_smul h t' S' 0 0; simpa using this
    | @insert i s hi ihs => rw [Finset.sum_insert hi, Finset.sum_insert hi, ih_add, ihs]
  have hdecomp : (fun u : ℝ =>
      locRem h B ℓ R k (t - u) (ballSet S R ∪ W)
        (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A))) =
    (fun u : ℝ => ∑ a : Configuration D L q, ∑ b : Configuration D L q,
      (opEntry a b (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A))) •
        locRem h B ℓ R k (t - u) (ballSet S R ∪ W) (basisOp a b)) := by
    funext u
    conv_lhs => rw [op_eq_sum_basisOp (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A))]
    rw [ih_sum]
    refine Finset.sum_congr rfl fun a _ => ?_
    rw [ih_sum]
    refine Finset.sum_congr rfl fun b _ => ?_
    rw [ih_smul]
  rw [hdecomp]
  have hev : Continuous (fun u : ℝ => evolve (locShortHam h B ℓ S R) u A) :=
    continuous_iff_continuousAt.mpr fun u => (hasDerivAt_evolve _ A u).continuousAt
  have hcomm : Continuous (fun u : ℝ => Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A)) :=
    (((continuous_mul_op_left (h W)).comp hev).sub ((continuous_mul_op_right (h W)).comp hev)).const_smul Complex.I
  refine continuous_finsetSum _ fun a _ => continuous_finsetSum _ fun b _ => ?_
  have hcoeff := (continuous_entry a b).comp hcomm
  have hbas_on := locRem_continuousOn_param (T := ({0} : Set ℝ)) isCompact_singleton
    (h := fun _ => h) (A := fun _ => basisOp a b) (fun _ => continuousOn_const) continuousOn_const
    B ℓ R k (ballSet S R ∪ W)
  have hbas : Continuous (fun u : ℝ => locRem h B ℓ R k (t - u) (ballSet S R ∪ W) (basisOp a b)) :=
    continuousOn_univ.mp (hbas_on.comp (continuousOn_const.prodMk (continuous_const.sub continuous_id).continuousOn)
      (fun _ _ => ⟨rfl, trivial⟩))
  exact hcoeff.smul hbas

lemma locRem_isSelfAdjoint {h : Finset (Site D L) → Operator D L q}
    (hsa : ∀ X, IsSelfAdjoint (h X)) (B : Finset (Site D L)) (ℓ R k : ℕ) :
    ∀ (t : ℝ) (S : Finset (Site D L)) {A : Operator D L q}, IsSelfAdjoint A →
      IsSelfAdjoint (locRem h B ℓ R k t S A) := by
  induction k with
  | zero =>
    intro t _ A hA
    exact isSelfAdjoint_evolve (ballHam_isSelfAdjoint hsa B) hA t
  | succ k ih =>
    intro t S A hA
    rw [locRem, IsSelfAdjoint, star_sum]
    refine Finset.sum_congr rfl fun W _ => ?_
    exact (isSelfAdjoint_intervalIntegral
      ((locRem_integrand_continuous h B ℓ R k t S W A).intervalIntegrable 0 t) fun u =>
        ih (t - u) (ballSet S R ∪ W)
          (isSelfAdjoint_I_smul_comm (hsa W)
            (isSelfAdjoint_evolve (locShortHam_isSelfAdjoint hsa B S ℓ R) hA u))).star_eq

lemma locRem_isSupportedOn_B (hq : 0 < q) {h : Finset (Site D L) → Operator D L q}
    (hsupp : ∀ X, IsSupportedOn X (h X)) (B : Finset (Site D L)) (ℓ R k : ℕ) :
    ∀ (t : ℝ) (S : Finset (Site D L)) {A : Operator D L q}, IsSupportedOn B A →
      IsSupportedOn B (locRem h B ℓ R k t S A) := by
  induction k with
  | zero =>
    intro t _ A hA
    exact isSupportedOn_evolve (ballHam_isSupportedOn hsupp B) hA t
  | succ k ih =>
    intro t S A hA
    unfold locRem
    refine isSupportedOn_sum _ fun W hW => ?_
    have hWB : W ⊆ B := by
      simp only [Finset.mem_filter, longBonds, twoBodyBonds, Finset.mem_univ, true_and] at hW
      exact hW.1.1.1
    refine isSupportedOn_intervalIntegral hq
      ((locRem_integrand_continuous h B ℓ R k t S W A).intervalIntegrable 0 t) fun u => ?_
    have hev := isSupportedOn_evolve (locShortHam_isSupportedOn_B hsupp B S ℓ R) hA u
    have hhW := isSupportedOn_mono hWB (hsupp W)
    exact ih (t - u) (ballSet S R ∪ W)
      (isSupportedOn_smul Complex.I (isSupportedOn_sub (isSupportedOn_mul hhW hev) (isSupportedOn_mul hev hhW)))

/-- Helper applying `evolve_trunc_error` to `locShortHam h B ℓ S R` vs `shortHam h B ℓ`. -/
lemma evolve_shortHam_sub_locShortHam_norm_le
    {h : Finset (Site D L) → Operator D L q}
    {B : Finset (Site D L)} {ℓ k_LR : ℕ} (hℓ : 1 ≤ ℓ)
    {μ₀ : ℝ} (hμ₀ : 0 ≤ μ₀)
    (hsupp : ∀ X, IsSupportedOn X (h X))
    (hsa : ∀ X, IsSelfAdjoint (h X))
    (hbound : ∀ W : Finset (Site D L), W.card ≤ 2 →
      2 * ∑ Z ∈ (shortBonds B ℓ).filter (fun Z => ¬ Disjoint Z W), ‖h Z‖ ≤ μ₀)
    {S : Finset (Site D L)} {A : Operator D L q} (hA : IsSupportedOn S A) (t : ℝ) :
    ‖evolve (shortHam h B ℓ) t A - evolve (locShortHam h B ℓ S ((k_LR + 1) * ℓ)) t A‖ ≤
      2 * |t| * ‖A‖ * (∑ Z ∈ shortBonds B ℓ, ‖h Z‖) * (2 : ℝ) ^ (-(k_LR : ℤ)) *
        Real.exp (3 * μ₀ * |t|) := by
  have hsub := shortBonds_inter_subset B S ℓ ((k_LR + 1) * ℓ)
  have hfar : ∀ Z ∈ shortBonds B ℓ \ shortBonds (B ∩ ballSet S ((k_LR + 1) * ℓ)) ℓ,
      ∀ z ∈ Z, ∀ s ∈ S, k_LR * ℓ ≤ latticeDistance z s := by
    intro Z hZ z hz s hs
    rw [Finset.mem_sdiff] at hZ
    rcases hZ with ⟨hZ1, hZ2⟩
    simp only [shortBonds, twoBodyBonds, Finset.mem_filter, Finset.mem_univ, true_and] at hZ1 hZ2
    have hnot_ball : ¬ Z ⊆ ballSet S ((k_LR + 1) * ℓ) := by
      intro hsb
      apply hZ2
      exact ⟨⟨Finset.subset_inter hZ1.1.1 hsb, hZ1.1.2⟩, hZ1.2⟩
    obtain ⟨z₀, hz₀Z, hz₀_not⟩ := Finset.not_subset.mp hnot_ball
    have hgt : (k_LR + 1) * ℓ < latticeDistance z₀ s := by
      by_contra hle
      push Not at hle
      apply hz₀_not
      rw [mem_ballSet]
      exact ⟨s, hs, by rwa [Lattice.dist_comm]⟩
    have hdz : latticeDistance z₀ z ≤ ℓ := le_trans (dist_le_diameter hz₀Z hz) hZ1.2
    have htri := dist_triangle z₀ z s
    have hmul : (k_LR + 1) * ℓ = k_LR * ℓ + ℓ := by ring
    omega
  have hlr := evolve_trunc_error hsub hℓ hμ₀
    (fun Z _ => hsupp Z) (fun Z _ => hsa Z)
    (fun Z hZ => by
      simp only [shortBonds, twoBodyBonds, Finset.mem_filter, Finset.mem_univ, true_and] at hZ
      exact hZ.1.2.2)
    (fun Z hZ => by
      simp only [shortBonds, twoBodyBonds, Finset.mem_filter, Finset.mem_univ, true_and] at hZ
      exact hZ.2)
    hbound hA k_LR t hfar
  have hsum_le : ∑ Z ∈ shortBonds B ℓ \ shortBonds (B ∩ ballSet S ((k_LR + 1) * ℓ)) ℓ, ‖h Z‖ ≤
      ∑ Z ∈ shortBonds B ℓ, ‖h Z‖ :=
    Finset.sum_le_sum_of_subset_of_nonneg Finset.sdiff_subset (fun _ _ _ => norm_nonneg _)
  calc
    ‖evolve (shortHam h B ℓ) t A - evolve (locShortHam h B ℓ S ((k_LR + 1) * ℓ)) t A‖
        ≤ 2 * |t| * ‖A‖ * (∑ Z ∈ shortBonds B ℓ \ shortBonds (B ∩ ballSet S ((k_LR + 1) * ℓ)) ℓ, ‖h Z‖) *
            (2 : ℝ) ^ (-(k_LR : ℤ)) * Real.exp (3 * μ₀ * |t|) := hlr
    _ ≤ 2 * |t| * ‖A‖ * (∑ Z ∈ shortBonds B ℓ, ‖h Z‖) * (2 : ℝ) ^ (-(k_LR : ℤ)) *
          Real.exp (3 * μ₀ * |t|) := by gcongr

/-- Localization error bound between `duhamelTerm` and `locDuhamel`. -/
lemma duhamelTerm_sub_locDuhamel_norm_le
    {h : Finset (Site D L) → Operator D L q}
    {B : Finset (Site D L)} {ℓ k_LR : ℕ} (hℓ : 1 ≤ ℓ)
    {μ₀ : ℝ} (hμ₀ : 0 ≤ μ₀)
    (hsupp : ∀ X, IsSupportedOn X (h X))
    (hsa : ∀ X, IsSelfAdjoint (h X))
    (hbound : ∀ W : Finset (Site D L), W.card ≤ 2 →
      2 * ∑ Z ∈ (shortBonds B ℓ).filter (fun Z => ¬ Disjoint Z W), ‖h Z‖ ≤ μ₀)
    (k : ℕ) :
    ∀ (t : ℝ) (S : Finset (Site D L)) {A : Operator D L q}, IsSupportedOn S A →
      ‖duhamelTerm (shortHam h B ℓ) (longHam h B ℓ) k t A -
        locDuhamel h B ℓ ((k_LR + 1) * ℓ) k t S A‖ ≤
      ((k + 1 : ℕ) : ℝ) * (2 * |t| * (∑ W ∈ longBonds B ℓ, ‖h W‖)) ^ k *
        (2 * |t| * (∑ Z ∈ shortBonds B ℓ, ‖h Z‖) * (2 : ℝ) ^ (-(k_LR : ℤ)) *
          Real.exp (3 * μ₀ * |t|)) * ‖A‖ := by
  let R := (k_LR + 1) * ℓ
  let L_tot := ∑ W ∈ longBonds B ℓ, ‖h W‖
  let S_tot := ∑ Z ∈ shortBonds B ℓ, ‖h Z‖
  have hL_nn : 0 ≤ L_tot := Finset.sum_nonneg fun _ _ => norm_nonneg _
  have hS_nn : 0 ≤ S_tot := Finset.sum_nonneg fun _ _ => norm_nonneg _
  have hL_norm : ‖longHam h B ℓ‖ ≤ L_tot := norm_sum_le _ _
  have hHs_sa : IsSelfAdjoint (shortHam h B ℓ) := shortHam_isSelfAdjoint hsa B ℓ
  induction k with
  | zero =>
    intro t S A hA
    have h1 := evolve_shortHam_sub_locShortHam_norm_le (B := B) (k_LR := k_LR) hℓ hμ₀ hsupp hsa hbound hA t
    simpa [duhamelTerm, locDuhamel, R, S_tot, mul_assoc, mul_comm, mul_left_comm] using h1
  | succ k ih =>
    intro t S A hA
    set E := 2 * |t| * S_tot * (2 : ℝ) ^ (-(k_LR : ℤ)) * Real.exp (3 * μ₀ * |t|)
    have hE_nn : 0 ≤ E := by positivity
    have hcont_W : ∀ W ∈ (longBonds B ℓ).filter (fun W => ¬ Disjoint W (ballSet S R)),
        Continuous (fun u : ℝ =>
          locDuhamel h B ℓ R k (t - u) (ballSet S R ∪ W)
            (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A))) := by
      intro W _
      have hsum_eq : (fun u : ℝ =>
          locDuhamel h B ℓ R k (t - u) (ballSet S R ∪ W)
            (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A))) =
        (fun u : ℝ => ∑ f : Fin k → Finset (Site D L),
          chainOp h B ℓ R (List.ofFn f) (t - u) (ballSet S R ∪ W)
            (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A))) := by
        funext u; exact locDuhamel_eq_sum_chainOp h B ℓ R k _ _ _
      rw [hsum_eq]
      exact continuous_finsetSum _ fun f _ =>
        chainOp_integrand_continuous h B ℓ R W (List.ofFn f) t S A
    have hloc_int : locDuhamel h B ℓ R (k + 1) t S A =
        ∫ u in (0 : ℝ)..t,
          ∑ W ∈ (longBonds B ℓ).filter (fun W => ¬ Disjoint W (ballSet S R)),
            locDuhamel h B ℓ R k (t - u) (ballSet S R ∪ W)
              (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A)) := by
      change (∑ W ∈ (longBonds B ℓ).filter (fun W => ¬ Disjoint W (ballSet S R)),
        ∫ u in (0 : ℝ)..t,
          locDuhamel h B ℓ R k (t - u) (ballSet S R ∪ W)
            (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A))) = _
      exact (intervalIntegral.integral_finsetSum (fun W hW => (hcont_W W hW).intervalIntegrable 0 t)).symm
    have hint_loc : IntervalIntegrable (fun u : ℝ =>
        ∑ W ∈ (longBonds B ℓ).filter (fun W => ¬ Disjoint W (ballSet S R)),
          locDuhamel h B ℓ R k (t - u) (ballSet S R ∪ W)
            (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A)))
        MeasureTheory.volume 0 t :=
      (continuous_finsetSum _ hcont_W).intervalIntegrable 0 t
    have hsub_int : duhamelTerm (shortHam h B ℓ) (longHam h B ℓ) (k + 1) t A -
        locDuhamel h B ℓ R (k + 1) t S A =
        ∫ u in (0 : ℝ)..t,
          (duhamelTerm (shortHam h B ℓ) (longHam h B ℓ) k (t - u)
              (Complex.I • CStar.comm (longHam h B ℓ) (evolve (shortHam h B ℓ) u A)) -
            ∑ W ∈ (longBonds B ℓ).filter (fun W => ¬ Disjoint W (ballSet S R)),
              locDuhamel h B ℓ R k (t - u) (ballSet S R ∪ W)
                (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A))) := by
      rw [hloc_int]
      change (∫ u in (0 : ℝ)..t,
          duhamelTerm (shortHam h B ℓ) (longHam h B ℓ) k (t - u)
            (Complex.I • CStar.comm (longHam h B ℓ) (evolve (shortHam h B ℓ) u A))) -
        (∫ u in (0 : ℝ)..t,
          ∑ W ∈ (longBonds B ℓ).filter (fun W => ¬ Disjoint W (ballSet S R)),
            locDuhamel h B ℓ R k (t - u) (ballSet S R ∪ W)
              (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A))) = _
      exact (intervalIntegral.integral_sub
        ((duhamelTerm_integrand_continuous (shortHam h B ℓ) (longHam h B ℓ) A k t).intervalIntegrable 0 t)
        hint_loc).symm
    rw [hsub_int]
    have hpt : ∀ u ∈ Set.uIoc (0 : ℝ) t,
        ‖duhamelTerm (shortHam h B ℓ) (longHam h B ℓ) k (t - u)
            (Complex.I • CStar.comm (longHam h B ℓ) (evolve (shortHam h B ℓ) u A)) -
          ∑ W ∈ (longBonds B ℓ).filter (fun W => ¬ Disjoint W (ballSet S R)),
            locDuhamel h B ℓ R k (t - u) (ballSet S R ∪ W)
              (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A))‖ ≤
        ((k + 2 : ℕ) : ℝ) * (2 * |t| * L_tot) ^ k * (2 * L_tot) * E * ‖A‖ := by
      intro u hu
      obtain ⟨htu, hu_le⟩ := abs_sub_le_of_mem_uIoc hu
      set X_full := evolve (shortHam h B ℓ) u A
      set X_loc := evolve (locShortHam h B ℓ S R) u A
      have hX_loc_supp : IsSupportedOn (ballSet S R) X_loc :=
        isSupportedOn_evolve (locShortHam_isSupportedOn_ballSet hsupp B S ℓ R)
          (isSupportedOn_mono (subset_ballSet S R) hA) u
      have hX_diff : ‖X_full - X_loc‖ ≤ E * ‖A‖ := by
        have h1 := evolve_shortHam_sub_locShortHam_norm_le (B := B) (k_LR := k_LR) hℓ hμ₀ hsupp hsa hbound hA u
        calc
          ‖X_full - X_loc‖ ≤ 2 * |u| * ‖A‖ * S_tot * (2 : ℝ) ^ (-(k_LR : ℤ)) * Real.exp (3 * μ₀ * |u|) := h1
          _ ≤ 2 * |t| * ‖A‖ * S_tot * (2 : ℝ) ^ (-(k_LR : ℤ)) * Real.exp (3 * μ₀ * |t|) := by gcongr
          _ = E * ‖A‖ := by dsimp only [E]; ring
      have hcomm_loc : Complex.I • CStar.comm (longHam h B ℓ) X_loc =
          ∑ W ∈ (longBonds B ℓ).filter (fun W => ¬ Disjoint W (ballSet S R)),
            Complex.I • CStar.comm (h W) X_loc := by
        have h1 : CStar.comm (longHam h B ℓ) X_loc = ∑ W ∈ longBonds B ℓ, CStar.comm (h W) X_loc := by
          simp only [CStar.comm, longHam, Finset.sum_mul, Finset.mul_sum, Finset.sum_sub_distrib]
        rw [h1, Finset.smul_sum]
        symm
        refine Finset.sum_subset (Finset.filter_subset _ _) fun W hW hnot => ?_
        have hdisj : Disjoint W (ballSet S R) := by
          simp only [Finset.mem_filter, not_and, not_not] at hnot
          exact hnot hW
        have hc := commute_of_isSupportedOn_disjoint hdisj (hsupp W) hX_loc_supp
        simp [CStar.comm, hc]
      have hsplit_u :
          duhamelTerm (shortHam h B ℓ) (longHam h B ℓ) k (t - u) (Complex.I • CStar.comm (longHam h B ℓ) X_full) -
            ∑ W ∈ (longBonds B ℓ).filter (fun W => ¬ Disjoint W (ballSet S R)),
              locDuhamel h B ℓ R k (t - u) (ballSet S R ∪ W) (Complex.I • CStar.comm (h W) X_loc) =
          duhamelTerm (shortHam h B ℓ) (longHam h B ℓ) k (t - u)
              (Complex.I • CStar.comm (longHam h B ℓ) (X_full - X_loc)) +
            ∑ W ∈ (longBonds B ℓ).filter (fun W => ¬ Disjoint W (ballSet S R)),
              (duhamelTerm (shortHam h B ℓ) (longHam h B ℓ) k (t - u) (Complex.I • CStar.comm (h W) X_loc) -
                locDuhamel h B ℓ R k (t - u) (ballSet S R ∪ W) (Complex.I • CStar.comm (h W) X_loc)) := by
        rw [Finset.sum_sub_distrib, ← duhamelTerm_sum, ← hcomm_loc]
        have hdiff_c : Complex.I • CStar.comm (longHam h B ℓ) (X_full - X_loc) =
            Complex.I • CStar.comm (longHam h B ℓ) X_full - Complex.I • CStar.comm (longHam h B ℓ) X_loc := by
          simp only [CStar.comm, mul_sub, sub_mul, smul_sub]; abel
        rw [hdiff_c, duhamelTerm_sub]
        abel
      rw [hsplit_u]
      have hp1 : ‖duhamelTerm (shortHam h B ℓ) (longHam h B ℓ) k (t - u)
          (Complex.I • CStar.comm (longHam h B ℓ) (X_full - X_loc))‖ ≤
          (2 * |t| * L_tot) ^ k * (2 * L_tot) * E * ‖A‖ := by
        calc
          ‖duhamelTerm (shortHam h B ℓ) (longHam h B ℓ) k (t - u)
              (Complex.I • CStar.comm (longHam h B ℓ) (X_full - X_loc))‖
              ≤ (2 * |t - u| * L_tot) ^ k * ‖Complex.I • CStar.comm (longHam h B ℓ) (X_full - X_loc)‖ :=
                duhamelTerm_norm_le hHs_sa hL_norm k _ _
          _ ≤ (2 * |t| * L_tot) ^ k * (2 * L_tot * (E * ‖A‖)) := by
                have hcm : ‖Complex.I • CStar.comm (longHam h B ℓ) (X_full - X_loc)‖ ≤ 2 * L_tot * (E * ‖A‖) := by
                  rw [norm_smul, Complex.norm_I, one_mul]
                  calc
                    ‖CStar.comm (longHam h B ℓ) (X_full - X_loc)‖
                        ≤ 2 * ‖longHam h B ℓ‖ * ‖X_full - X_loc‖ := norm_comm_le _ _
                    _ ≤ 2 * L_tot * (E * ‖A‖) := by gcongr
                gcongr
          _ = (2 * |t| * L_tot) ^ k * (2 * L_tot) * E * ‖A‖ := by ring
      have hp2 : ‖∑ W ∈ (longBonds B ℓ).filter (fun W => ¬ Disjoint W (ballSet S R)),
          (duhamelTerm (shortHam h B ℓ) (longHam h B ℓ) k (t - u) (Complex.I • CStar.comm (h W) X_loc) -
            locDuhamel h B ℓ R k (t - u) (ballSet S R ∪ W) (Complex.I • CStar.comm (h W) X_loc))‖ ≤
          ((k + 1 : ℕ) : ℝ) * (2 * |t| * L_tot) ^ k * (2 * L_tot) * E * ‖A‖ := by
        calc
          ‖∑ W ∈ (longBonds B ℓ).filter (fun W => ¬ Disjoint W (ballSet S R)),
              (duhamelTerm (shortHam h B ℓ) (longHam h B ℓ) k (t - u) (Complex.I • CStar.comm (h W) X_loc) -
                locDuhamel h B ℓ R k (t - u) (ballSet S R ∪ W) (Complex.I • CStar.comm (h W) X_loc))‖
              ≤ ∑ W ∈ (longBonds B ℓ).filter (fun W => ¬ Disjoint W (ballSet S R)),
                  ‖duhamelTerm (shortHam h B ℓ) (longHam h B ℓ) k (t - u) (Complex.I • CStar.comm (h W) X_loc) -
                    locDuhamel h B ℓ R k (t - u) (ballSet S R ∪ W) (Complex.I • CStar.comm (h W) X_loc)‖ :=
                norm_sum_le _ _
          _ ≤ ∑ W ∈ (longBonds B ℓ).filter (fun W => ¬ Disjoint W (ballSet S R)),
                ((k + 1 : ℕ) : ℝ) * (2 * |t| * L_tot) ^ k * E * (2 * ‖h W‖ * ‖A‖) := by
                refine Finset.sum_le_sum fun W _ => ?_
                have hsuppW : IsSupportedOn (ballSet S R ∪ W) (Complex.I • CStar.comm (h W) X_loc) :=
                  isSupportedOn_smul Complex.I (isSupportedOn_sub
                    (isSupportedOn_mul (isSupportedOn_mono Finset.subset_union_right (hsupp W))
                      (isSupportedOn_mono Finset.subset_union_left hX_loc_supp))
                    (isSupportedOn_mul (isSupportedOn_mono Finset.subset_union_left hX_loc_supp)
                      (isSupportedOn_mono Finset.subset_union_right (hsupp W))))
                have hih := ih (t - u) (ballSet S R ∪ W) hsuppW
                have hnormW : ‖Complex.I • CStar.comm (h W) X_loc‖ ≤ 2 * ‖h W‖ * ‖A‖ := by
                  rw [norm_smul, Complex.norm_I, one_mul]
                  calc
                    ‖CStar.comm (h W) X_loc‖ ≤ 2 * ‖h W‖ * ‖X_loc‖ := norm_comm_le _ _
                    _ = 2 * ‖h W‖ * ‖A‖ := by rw [norm_evolve (locShortHam_isSelfAdjoint hsa B S ℓ R)]
                have hE_u : 2 * |t - u| * S_tot * (2 : ℝ) ^ (-(k_LR : ℤ)) * Real.exp (3 * μ₀ * |t - u|) ≤ E := by
                  dsimp only [E]; gcongr
                calc
                  ‖duhamelTerm (shortHam h B ℓ) (longHam h B ℓ) k (t - u) (Complex.I • CStar.comm (h W) X_loc) -
                      locDuhamel h B ℓ R k (t - u) (ballSet S R ∪ W) (Complex.I • CStar.comm (h W) X_loc)‖
                      ≤ ((k + 1 : ℕ) : ℝ) * (2 * |t - u| * L_tot) ^ k *
                          (2 * |t - u| * S_tot * (2 : ℝ) ^ (-(k_LR : ℤ)) * Real.exp (3 * μ₀ * |t - u|)) *
                          ‖Complex.I • CStar.comm (h W) X_loc‖ := hih
                  _ ≤ ((k + 1 : ℕ) : ℝ) * (2 * |t| * L_tot) ^ k * E * (2 * ‖h W‖ * ‖A‖) := by gcongr
          _ = ((k + 1 : ℕ) : ℝ) * (2 * |t| * L_tot) ^ k * E *
                (2 * (∑ W ∈ (longBonds B ℓ).filter (fun W => ¬ Disjoint W (ballSet S R)), ‖h W‖) * ‖A‖) := by
                rw [← Finset.mul_sum]
                congr 1
                rw [Finset.mul_sum, Finset.sum_mul]
          _ ≤ ((k + 1 : ℕ) : ℝ) * (2 * |t| * L_tot) ^ k * E * (2 * L_tot * ‖A‖) := by
                gcongr
                exact Finset.sum_le_sum_of_subset_of_nonneg (Finset.filter_subset _ _) (fun _ _ _ => norm_nonneg _)
          _ = ((k + 1 : ℕ) : ℝ) * (2 * |t| * L_tot) ^ k * (2 * L_tot) * E * ‖A‖ := by ring
      calc
        ‖duhamelTerm (shortHam h B ℓ) (longHam h B ℓ) k (t - u)
            (Complex.I • CStar.comm (longHam h B ℓ) (X_full - X_loc)) +
          ∑ W ∈ (longBonds B ℓ).filter (fun W => ¬ Disjoint W (ballSet S R)),
            (duhamelTerm (shortHam h B ℓ) (longHam h B ℓ) k (t - u) (Complex.I • CStar.comm (h W) X_loc) -
              locDuhamel h B ℓ R k (t - u) (ballSet S R ∪ W) (Complex.I • CStar.comm (h W) X_loc))‖
            ≤ (2 * |t| * L_tot) ^ k * (2 * L_tot) * E * ‖A‖ +
              ((k + 1 : ℕ) : ℝ) * (2 * |t| * L_tot) ^ k * (2 * L_tot) * E * ‖A‖ :=
              le_trans (norm_add_le _ _) (add_le_add hp1 hp2)
        _ = ((k + 2 : ℕ) : ℝ) * (2 * |t| * L_tot) ^ k * (2 * L_tot) * E * ‖A‖ := by
              push_cast; ring
    have hle := intervalIntegral.norm_integral_le_of_norm_le_const hpt
    rw [sub_zero] at hle
    calc
      ‖∫ u in (0 : ℝ)..t, _‖
          ≤ ((k + 2 : ℕ) : ℝ) * (2 * |t| * L_tot) ^ k * (2 * L_tot) * E * ‖A‖ * |t| := hle
      _ = ((k + 1 + 1 : ℕ) : ℝ) * (2 * |t| * L_tot) ^ (k + 1) * E * ‖A‖ := by
            rw [pow_succ]; push_cast; ring

/-- Localization error bound between `duhamelRem` and `locRem`. -/
lemma duhamelRem_sub_locRem_norm_le
    {h : Finset (Site D L) → Operator D L q}
    {B : Finset (Site D L)} {ℓ k_LR : ℕ} (hℓ : 1 ≤ ℓ)
    {μ₀ : ℝ} (hμ₀ : 0 ≤ μ₀)
    (hsupp : ∀ X, IsSupportedOn X (h X))
    (hsa : ∀ X, IsSelfAdjoint (h X))
    (hbound : ∀ W : Finset (Site D L), W.card ≤ 2 →
      2 * ∑ Z ∈ (shortBonds B ℓ).filter (fun Z => ¬ Disjoint Z W), ‖h Z‖ ≤ μ₀)
    (k : ℕ) :
    ∀ (t : ℝ) (S : Finset (Site D L)) {A : Operator D L q}, IsSupportedOn S A →
      ‖duhamelRem (shortHam h B ℓ) (longHam h B ℓ) k t A -
        locRem h B ℓ ((k_LR + 1) * ℓ) k t S A‖ ≤
      (k : ℝ) * (2 * |t| * (∑ W ∈ longBonds B ℓ, ‖h W‖)) ^ k *
        (2 * |t| * (∑ Z ∈ shortBonds B ℓ, ‖h Z‖) * (2 : ℝ) ^ (-(k_LR : ℤ)) *
          Real.exp (3 * μ₀ * |t|)) * ‖A‖ := by
  let R := (k_LR + 1) * ℓ
  let L_tot := ∑ W ∈ longBonds B ℓ, ‖h W‖
  let S_tot := ∑ Z ∈ shortBonds B ℓ, ‖h Z‖
  have hL_nn : 0 ≤ L_tot := Finset.sum_nonneg fun _ _ => norm_nonneg _
  have hS_nn : 0 ≤ S_tot := Finset.sum_nonneg fun _ _ => norm_nonneg _
  have hL_norm : ‖longHam h B ℓ‖ ≤ L_tot := norm_sum_le _ _
  have hHs_sa : IsSelfAdjoint (shortHam h B ℓ) := shortHam_isSelfAdjoint hsa B ℓ
  have hHl_sa : IsSelfAdjoint (longHam h B ℓ) := longHam_isSelfAdjoint hsa B ℓ
  induction k with
  | zero =>
    intro t S A _
    simp [duhamelRem, locRem, ballHam_eq_shortHam_add_longHam h B ℓ]
  | succ k ih =>
    intro t S A hA
    set E := 2 * |t| * S_tot * (2 : ℝ) ^ (-(k_LR : ℤ)) * Real.exp (3 * μ₀ * |t|)
    have hE_nn : 0 ≤ E := by positivity
    have hcont_W : ∀ W ∈ (longBonds B ℓ).filter (fun W => ¬ Disjoint W (ballSet S R)),
        Continuous (fun u : ℝ =>
          locRem h B ℓ R k (t - u) (ballSet S R ∪ W)
            (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A))) :=
      fun W _ => locRem_integrand_continuous h B ℓ R k t S W A
    have hloc_int : locRem h B ℓ R (k + 1) t S A =
        ∫ u in (0 : ℝ)..t,
          ∑ W ∈ (longBonds B ℓ).filter (fun W => ¬ Disjoint W (ballSet S R)),
            locRem h B ℓ R k (t - u) (ballSet S R ∪ W)
              (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A)) := by
      change (∑ W ∈ (longBonds B ℓ).filter (fun W => ¬ Disjoint W (ballSet S R)),
        ∫ u in (0 : ℝ)..t,
          locRem h B ℓ R k (t - u) (ballSet S R ∪ W)
            (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A))) = _
      exact (intervalIntegral.integral_finsetSum (fun W hW => (hcont_W W hW).intervalIntegrable 0 t)).symm
    have hint_loc : IntervalIntegrable (fun u : ℝ =>
        ∑ W ∈ (longBonds B ℓ).filter (fun W => ¬ Disjoint W (ballSet S R)),
          locRem h B ℓ R k (t - u) (ballSet S R ∪ W)
            (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A)))
        MeasureTheory.volume 0 t :=
      (continuous_finsetSum _ hcont_W).intervalIntegrable 0 t
    have hsub_int : duhamelRem (shortHam h B ℓ) (longHam h B ℓ) (k + 1) t A -
        locRem h B ℓ R (k + 1) t S A =
        ∫ u in (0 : ℝ)..t,
          (duhamelRem (shortHam h B ℓ) (longHam h B ℓ) k (t - u)
              (Complex.I • CStar.comm (longHam h B ℓ) (evolve (shortHam h B ℓ) u A)) -
            ∑ W ∈ (longBonds B ℓ).filter (fun W => ¬ Disjoint W (ballSet S R)),
              locRem h B ℓ R k (t - u) (ballSet S R ∪ W)
                (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A))) := by
      rw [hloc_int]
      change (∫ u in (0 : ℝ)..t,
          duhamelRem (shortHam h B ℓ) (longHam h B ℓ) k (t - u)
            (Complex.I • CStar.comm (longHam h B ℓ) (evolve (shortHam h B ℓ) u A))) -
        (∫ u in (0 : ℝ)..t,
          ∑ W ∈ (longBonds B ℓ).filter (fun W => ¬ Disjoint W (ballSet S R)),
            locRem h B ℓ R k (t - u) (ballSet S R ∪ W)
              (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A))) = _
      exact (intervalIntegral.integral_sub
        ((duhamelRem_integrand_continuous (shortHam h B ℓ) (longHam h B ℓ) A k t).intervalIntegrable 0 t)
        hint_loc).symm
    rw [hsub_int]
    have hpt : ∀ u ∈ Set.uIoc (0 : ℝ) t,
        ‖duhamelRem (shortHam h B ℓ) (longHam h B ℓ) k (t - u)
            (Complex.I • CStar.comm (longHam h B ℓ) (evolve (shortHam h B ℓ) u A)) -
          ∑ W ∈ (longBonds B ℓ).filter (fun W => ¬ Disjoint W (ballSet S R)),
            locRem h B ℓ R k (t - u) (ballSet S R ∪ W)
              (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A))‖ ≤
        ((k + 1 : ℕ) : ℝ) * (2 * |t| * L_tot) ^ k * (2 * L_tot) * E * ‖A‖ := by
      intro u hu
      obtain ⟨htu, hu_le⟩ := abs_sub_le_of_mem_uIoc hu
      set X_full := evolve (shortHam h B ℓ) u A
      set X_loc := evolve (locShortHam h B ℓ S R) u A
      have hX_loc_supp : IsSupportedOn (ballSet S R) X_loc :=
        isSupportedOn_evolve (locShortHam_isSupportedOn_ballSet hsupp B S ℓ R)
          (isSupportedOn_mono (subset_ballSet S R) hA) u
      have hX_diff : ‖X_full - X_loc‖ ≤ E * ‖A‖ := by
        have h1 := evolve_shortHam_sub_locShortHam_norm_le (B := B) (k_LR := k_LR) hℓ hμ₀ hsupp hsa hbound hA u
        calc
          ‖X_full - X_loc‖ ≤ 2 * |u| * ‖A‖ * S_tot * (2 : ℝ) ^ (-(k_LR : ℤ)) * Real.exp (3 * μ₀ * |u|) := h1
          _ ≤ 2 * |t| * ‖A‖ * S_tot * (2 : ℝ) ^ (-(k_LR : ℤ)) * Real.exp (3 * μ₀ * |t|) := by gcongr
          _ = E * ‖A‖ := by dsimp only [E]; ring
      have hcomm_loc : Complex.I • CStar.comm (longHam h B ℓ) X_loc =
          ∑ W ∈ (longBonds B ℓ).filter (fun W => ¬ Disjoint W (ballSet S R)),
            Complex.I • CStar.comm (h W) X_loc := by
        have h1 : CStar.comm (longHam h B ℓ) X_loc = ∑ W ∈ longBonds B ℓ, CStar.comm (h W) X_loc := by
          simp only [CStar.comm, longHam, Finset.sum_mul, Finset.mul_sum, Finset.sum_sub_distrib]
        rw [h1, Finset.smul_sum]
        symm
        refine Finset.sum_subset (Finset.filter_subset _ _) fun W hW hnot => ?_
        have hdisj : Disjoint W (ballSet S R) := by
          simp only [Finset.mem_filter, not_and, not_not] at hnot
          exact hnot hW
        have hc := commute_of_isSupportedOn_disjoint hdisj (hsupp W) hX_loc_supp
        simp [CStar.comm, hc]
      have hsplit_u :
          duhamelRem (shortHam h B ℓ) (longHam h B ℓ) k (t - u) (Complex.I • CStar.comm (longHam h B ℓ) X_full) -
            ∑ W ∈ (longBonds B ℓ).filter (fun W => ¬ Disjoint W (ballSet S R)),
              locRem h B ℓ R k (t - u) (ballSet S R ∪ W) (Complex.I • CStar.comm (h W) X_loc) =
          duhamelRem (shortHam h B ℓ) (longHam h B ℓ) k (t - u)
              (Complex.I • CStar.comm (longHam h B ℓ) (X_full - X_loc)) +
            ∑ W ∈ (longBonds B ℓ).filter (fun W => ¬ Disjoint W (ballSet S R)),
              (duhamelRem (shortHam h B ℓ) (longHam h B ℓ) k (t - u) (Complex.I • CStar.comm (h W) X_loc) -
                locRem h B ℓ R k (t - u) (ballSet S R ∪ W) (Complex.I • CStar.comm (h W) X_loc)) := by
        rw [Finset.sum_sub_distrib, ← duhamelRem_sum, ← hcomm_loc]
        have hdiff_c : Complex.I • CStar.comm (longHam h B ℓ) (X_full - X_loc) =
            Complex.I • CStar.comm (longHam h B ℓ) X_full - Complex.I • CStar.comm (longHam h B ℓ) X_loc := by
          simp only [CStar.comm, mul_sub, sub_mul, smul_sub]; abel
        rw [hdiff_c, duhamelRem_sub]
        abel
      rw [hsplit_u]
      have hp1 : ‖duhamelRem (shortHam h B ℓ) (longHam h B ℓ) k (t - u)
          (Complex.I • CStar.comm (longHam h B ℓ) (X_full - X_loc))‖ ≤
          (2 * |t| * L_tot) ^ k * (2 * L_tot) * E * ‖A‖ := by
        calc
          ‖duhamelRem (shortHam h B ℓ) (longHam h B ℓ) k (t - u)
              (Complex.I • CStar.comm (longHam h B ℓ) (X_full - X_loc))‖
              ≤ (2 * |t - u| * L_tot) ^ k * ‖Complex.I • CStar.comm (longHam h B ℓ) (X_full - X_loc)‖ :=
                duhamelRem_norm_le hHs_sa hHl_sa hL_norm k _ _
          _ ≤ (2 * |t| * L_tot) ^ k * (2 * L_tot * (E * ‖A‖)) := by
                have hcm : ‖Complex.I • CStar.comm (longHam h B ℓ) (X_full - X_loc)‖ ≤ 2 * L_tot * (E * ‖A‖) := by
                  rw [norm_smul, Complex.norm_I, one_mul]
                  calc
                    ‖CStar.comm (longHam h B ℓ) (X_full - X_loc)‖
                        ≤ 2 * ‖longHam h B ℓ‖ * ‖X_full - X_loc‖ := norm_comm_le _ _
                    _ ≤ 2 * L_tot * (E * ‖A‖) := by gcongr
                gcongr
          _ = (2 * |t| * L_tot) ^ k * (2 * L_tot) * E * ‖A‖ := by ring
      have hp2 : ‖∑ W ∈ (longBonds B ℓ).filter (fun W => ¬ Disjoint W (ballSet S R)),
          (duhamelRem (shortHam h B ℓ) (longHam h B ℓ) k (t - u) (Complex.I • CStar.comm (h W) X_loc) -
            locRem h B ℓ R k (t - u) (ballSet S R ∪ W) (Complex.I • CStar.comm (h W) X_loc))‖ ≤
          (k : ℝ) * (2 * |t| * L_tot) ^ k * (2 * L_tot) * E * ‖A‖ := by
        calc
          ‖∑ W ∈ (longBonds B ℓ).filter (fun W => ¬ Disjoint W (ballSet S R)),
              (duhamelRem (shortHam h B ℓ) (longHam h B ℓ) k (t - u) (Complex.I • CStar.comm (h W) X_loc) -
                locRem h B ℓ R k (t - u) (ballSet S R ∪ W) (Complex.I • CStar.comm (h W) X_loc))‖
              ≤ ∑ W ∈ (longBonds B ℓ).filter (fun W => ¬ Disjoint W (ballSet S R)),
                  ‖duhamelRem (shortHam h B ℓ) (longHam h B ℓ) k (t - u) (Complex.I • CStar.comm (h W) X_loc) -
                    locRem h B ℓ R k (t - u) (ballSet S R ∪ W) (Complex.I • CStar.comm (h W) X_loc)‖ :=
                norm_sum_le _ _
          _ ≤ ∑ W ∈ (longBonds B ℓ).filter (fun W => ¬ Disjoint W (ballSet S R)),
                (k : ℝ) * (2 * |t| * L_tot) ^ k * E * (2 * ‖h W‖ * ‖A‖) := by
                refine Finset.sum_le_sum fun W _ => ?_
                have hsuppW : IsSupportedOn (ballSet S R ∪ W) (Complex.I • CStar.comm (h W) X_loc) :=
                  isSupportedOn_smul Complex.I (isSupportedOn_sub
                    (isSupportedOn_mul (isSupportedOn_mono Finset.subset_union_right (hsupp W))
                      (isSupportedOn_mono Finset.subset_union_left hX_loc_supp))
                    (isSupportedOn_mul (isSupportedOn_mono Finset.subset_union_left hX_loc_supp)
                      (isSupportedOn_mono Finset.subset_union_right (hsupp W))))
                have hih := ih (t - u) (ballSet S R ∪ W) hsuppW
                have hnormW : ‖Complex.I • CStar.comm (h W) X_loc‖ ≤ 2 * ‖h W‖ * ‖A‖ := by
                  rw [norm_smul, Complex.norm_I, one_mul]
                  calc
                    ‖CStar.comm (h W) X_loc‖ ≤ 2 * ‖h W‖ * ‖X_loc‖ := norm_comm_le _ _
                    _ = 2 * ‖h W‖ * ‖A‖ := by rw [norm_evolve (locShortHam_isSelfAdjoint hsa B S ℓ R)]
                have hE_u : 2 * |t - u| * S_tot * (2 : ℝ) ^ (-(k_LR : ℤ)) * Real.exp (3 * μ₀ * |t - u|) ≤ E := by
                  dsimp only [E]; gcongr
                calc
                  ‖duhamelRem (shortHam h B ℓ) (longHam h B ℓ) k (t - u) (Complex.I • CStar.comm (h W) X_loc) -
                      locRem h B ℓ R k (t - u) (ballSet S R ∪ W) (Complex.I • CStar.comm (h W) X_loc)‖
                      ≤ (k : ℝ) * (2 * |t - u| * L_tot) ^ k *
                          (2 * |t - u| * S_tot * (2 : ℝ) ^ (-(k_LR : ℤ)) * Real.exp (3 * μ₀ * |t - u|)) *
                          ‖Complex.I • CStar.comm (h W) X_loc‖ := hih
                  _ ≤ (k : ℝ) * (2 * |t| * L_tot) ^ k * E * (2 * ‖h W‖ * ‖A‖) := by gcongr
          _ = (k : ℝ) * (2 * |t| * L_tot) ^ k * E *
                (2 * (∑ W ∈ (longBonds B ℓ).filter (fun W => ¬ Disjoint W (ballSet S R)), ‖h W‖) * ‖A‖) := by
                rw [← Finset.mul_sum]
                congr 1
                rw [Finset.mul_sum, Finset.sum_mul]
          _ ≤ (k : ℝ) * (2 * |t| * L_tot) ^ k * E * (2 * L_tot * ‖A‖) := by
                gcongr
                exact Finset.sum_le_sum_of_subset_of_nonneg (Finset.filter_subset _ _) (fun _ _ _ => norm_nonneg _)
          _ = (k : ℝ) * (2 * |t| * L_tot) ^ k * (2 * L_tot) * E * ‖A‖ := by ring
      calc
        ‖_ + _‖ ≤ (2 * |t| * L_tot) ^ k * (2 * L_tot) * E * ‖A‖ +
            (k : ℝ) * (2 * |t| * L_tot) ^ k * (2 * L_tot) * E * ‖A‖ :=
              le_trans (norm_add_le _ _) (add_le_add hp1 hp2)
        _ = ((k + 1 : ℕ) : ℝ) * (2 * |t| * L_tot) ^ k * (2 * L_tot) * E * ‖A‖ := by
              push_cast; ring
    have hle := intervalIntegral.norm_integral_le_of_norm_le_const hpt
    rw [sub_zero] at hle
    calc
      ‖∫ u in (0 : ℝ)..t, _‖
          ≤ ((k + 1 : ℕ) : ℝ) * (2 * |t| * L_tot) ^ k * (2 * L_tot) * E * ‖A‖ * |t| := hle
      _ = ((k + 1 : ℕ) : ℝ) * (2 * |t| * L_tot) ^ (k + 1) * E * ‖A‖ := by
            rw [pow_succ]; ring

/-- Norm bound on the localized remainder `locRem`. -/
lemma locRem_norm_le_aux
    {h : Finset (Site D L) → Operator D L q}
    {B : Finset (Site D L)} {ℓ R : ℕ}
    (hsa : ∀ X, IsSelfAdjoint (h X))
    {M_long : ℝ} (hM_nn : 0 ≤ M_long)
    (hM_long : ∀ x : Site D L, ∑ W ∈ (longBonds B ℓ).filter (fun W => x ∈ W), ‖h W‖ ≤ M_long)
    (k : ℕ) :
    ∀ (d : ℕ) (t : ℝ) (S U : Finset (Site D L)) (A : Operator D L q),
      S ⊆ ballSet U (d * R) → U.card ≤ 2 * (d + 1) →
      ‖locRem h B ℓ R k t S A‖ ≤
        (2 * |t| * (2 * ((d + k : ℕ) : ℝ) * ((2 * (((d + k : ℕ) : ℝ) * (R : ℝ)) + 1) ^ D) * M_long)) ^ k * ‖A‖ := by
  induction k with
  | zero =>
    intro _ t _ _ A _ _
    simp [locRem, norm_evolve (ballHam_isSelfAdjoint hsa B)]
  | succ k ih =>
    intro d t S U A hSU hUcard
    unfold locRem
    have hball_sub : ballSet S R ⊆ ballSet U ((d + 1) * R) := by
      refine Finset.Subset.trans (ballSet_mono hSU le_rfl) ?_
      have heq : d * R + R = (d + 1) * R := by ring
      rw [← heq]
      exact ballSet_ballSet U (d * R) R
    have hball_card : ((ballSet S R).card : ℝ) ≤
        2 * ((d + 1 : ℕ) : ℝ) * ((2 * (((d + 1 : ℕ) : ℝ) * (R : ℝ)) + 1) ^ D) := by
      have h1 : (ballSet S R).card ≤ (ballSet U ((d + 1) * R)).card := Finset.card_le_card hball_sub
      have h2 := card_ballSet_le U ((d + 1) * R)
      have h3 : (ballSet S R).card ≤ 2 * (d + 1) * (2 * ((d + 1) * R) + 1) ^ D :=
        le_trans (le_trans h1 h2) (Nat.mul_le_mul_right _ hUcard)
      exact_mod_cast h3
    have hsum_long : ∑ W ∈ (longBonds B ℓ).filter (fun W => ¬ Disjoint W (ballSet S R)), ‖h W‖ ≤
        2 * ((d + 1 : ℕ) : ℝ) * ((2 * (((d + 1 : ℕ) : ℝ) * (R : ℝ)) + 1) ^ D) * M_long := by
      calc
        ∑ W ∈ (longBonds B ℓ).filter (fun W => ¬ Disjoint W (ballSet S R)), ‖h W‖
            ≤ ∑ W ∈ (ballSet S R).biUnion (fun x => (longBonds B ℓ).filter (fun W => x ∈ W)), ‖h W‖ := by
              refine Finset.sum_le_sum_of_subset_of_nonneg ?_ (fun _ _ _ => norm_nonneg _)
              intro W hW
              rw [Finset.mem_filter, Finset.not_disjoint_iff] at hW
              rcases hW.2 with ⟨x, hxW, hxB⟩
              exact Finset.mem_biUnion.mpr ⟨x, hxB, Finset.mem_filter.mpr ⟨hW.1, hxW⟩⟩
        _ ≤ ∑ x ∈ ballSet S R, ∑ W ∈ (longBonds B ℓ).filter (fun W => x ∈ W), ‖h W‖ :=
              sum_biUnion_le_of_nonneg (fun _ => norm_nonneg _)
        _ ≤ ∑ _x ∈ ballSet S R, M_long := Finset.sum_le_sum fun x _ => hM_long x
        _ = ((ballSet S R).card : ℝ) * M_long := by simp
        _ ≤ (2 * ((d + 1 : ℕ) : ℝ) * ((2 * (((d + 1 : ℕ) : ℝ) * (R : ℝ)) + 1) ^ D)) * M_long := by gcongr
    set stepB : ℝ := 2 * |t| *
      (2 * ((d + (k + 1) : ℕ) : ℝ) * ((2 * (((d + (k + 1) : ℕ) : ℝ) * (R : ℝ)) + 1) ^ D) * M_long)
    have hstepB_nn : 0 ≤ stepB := by positivity
    have hstep_mono : 2 * ((d + 1 : ℕ) : ℝ) * ((2 * (((d + 1 : ℕ) : ℝ) * (R : ℝ)) + 1) ^ D) * M_long ≤
        2 * ((d + (k + 1) : ℕ) : ℝ) * ((2 * (((d + (k + 1) : ℕ) : ℝ) * (R : ℝ)) + 1) ^ D) * M_long := by
      have h1 : ((d + 1 : ℕ) : ℝ) ≤ ((d + (k + 1) : ℕ) : ℝ) := by
        exact_mod_cast (show d + 1 ≤ d + (k + 1) by omega)
      gcongr
    have hdk_eq : d + 1 + k = d + (k + 1) := by omega
    calc
      ‖∑ W ∈ (longBonds B ℓ).filter (fun W => ¬ Disjoint W (ballSet S R)),
          ∫ u in (0 : ℝ)..t, locRem h B ℓ R k (t - u) (ballSet S R ∪ W)
            (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A))‖
          ≤ ∑ W ∈ (longBonds B ℓ).filter (fun W => ¬ Disjoint W (ballSet S R)),
              ‖∫ u in (0 : ℝ)..t, locRem h B ℓ R k (t - u) (ballSet S R ∪ W)
                (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A))‖ := norm_sum_le _ _
      _ ≤ ∑ W ∈ (longBonds B ℓ).filter (fun W => ¬ Disjoint W (ballSet S R)),
            (stepB ^ k * (2 * ‖h W‖ * ‖A‖)) * |t| := by
            refine Finset.sum_le_sum fun W hW => ?_
            have hWcard : W.card ≤ 2 := by
              simp only [Finset.mem_filter, longBonds, twoBodyBonds, Finset.mem_univ, true_and] at hW
              exact hW.1.1.2.2
            have hSU' : ballSet S R ∪ W ⊆ ballSet (U ∪ W) ((d + 1) * R) := by
              rw [ballSet_union]
              exact Finset.union_subset_union hball_sub (subset_ballSet W _)
            have hUcard' : (U ∪ W).card ≤ 2 * (d + 1 + 1) := by
              have := Finset.card_union_le U W
              omega
            have hle := intervalIntegral.norm_integral_le_of_norm_le_const (a := (0 : ℝ)) (b := t)
              (C := stepB ^ k * (2 * ‖h W‖ * ‖A‖)) fun u hu => by
                have htu := (abs_sub_le_of_mem_uIoc hu).1
                have hih := ih (d + 1) (t - u) (ballSet S R ∪ W) (U ∪ W)
                  (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A)) hSU' hUcard'
                rw [hdk_eq] at hih
                have hnormW : ‖Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A)‖ ≤
                    2 * ‖h W‖ * ‖A‖ := by
                  rw [norm_smul, Complex.norm_I, one_mul]
                  calc
                    ‖CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A)‖
                        ≤ 2 * ‖h W‖ * ‖evolve (locShortHam h B ℓ S R) u A‖ := norm_comm_le _ _
                    _ = 2 * ‖h W‖ * ‖A‖ := by rw [norm_evolve (locShortHam_isSelfAdjoint hsa B S ℓ R)]
                calc
                  ‖locRem h B ℓ R k (t - u) (ballSet S R ∪ W)
                      (Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A))‖
                      ≤ (2 * |t - u| * (2 * ((d + (k + 1) : ℕ) : ℝ) *
                          ((2 * (((d + (k + 1) : ℕ) : ℝ) * (R : ℝ)) + 1) ^ D) * M_long)) ^ k *
                          ‖Complex.I • CStar.comm (h W) (evolve (locShortHam h B ℓ S R) u A)‖ := hih
                  _ ≤ stepB ^ k * (2 * ‖h W‖ * ‖A‖) := by
                        dsimp only [stepB]; gcongr
            simpa [sub_zero] using hle
      _ = stepB ^ k * (2 * |t| *
            (∑ W ∈ (longBonds B ℓ).filter (fun W => ¬ Disjoint W (ballSet S R)), ‖h W‖)) * ‖A‖ := by
            rw [Finset.mul_sum, Finset.mul_sum, Finset.sum_mul]
            refine Finset.sum_congr rfl fun W _ => by ring
      _ ≤ stepB ^ k * stepB * ‖A‖ := by
            gcongr
            dsimp only [stepB]
            gcongr
            exact le_trans hsum_long hstep_mono
      _ = stepB ^ (k + 1) * ‖A‖ := by rw [pow_succ]

lemma locRem_norm_le
    {h : Finset (Site D L) → Operator D L q}
    {B : Finset (Site D L)} {ℓ R : ℕ}
    (hsa : ∀ X, IsSelfAdjoint (h X))
    {M_long : ℝ} (hM_nn : 0 ≤ M_long)
    (hM_long : ∀ x : Site D L, ∑ W ∈ (longBonds B ℓ).filter (fun W => x ∈ W), ‖h W‖ ≤ M_long)
    (N : ℕ) (t : ℝ) {Z : Finset (Site D L)} (hZ : Z.card ≤ 2) (A : Operator D L q) :
    ‖locRem h B ℓ R N t Z A‖ ≤
      (2 * |t| * (2 * (N : ℝ) * ((2 * ((N : ℝ) * (R : ℝ)) + 1) ^ D) * M_long)) ^ N * ‖A‖ := by
  have h1 := locRem_norm_le_aux (B := B) (ℓ := ℓ) (R := R) hsa hM_nn hM_long N 0 t Z Z A
    (by simp [subset_ballSet]) (by simpa using hZ)
  simpa using h1

end ChainDecomp

end

end PC002703.Duhamel
end Module_Duhamel

/-! ### Inlined from MainChainBound.lean -/
section Module_MainChainBound
namespace PC002703.MainChainBound

open scoped BigOperators ComplexOrder
open PC002703 PC002703.Lattice PC002703.Filter PC002703.CStar
open PC002703.TreeSum PC002703.Duhamel PC002703.ScaleParams

noncomputable section

section Helpers

variable {D L q : ℕ}

private lemma longBonds_mono {B₁ B₂ : Finset (Site D L)} (hB : B₁ ⊆ B₂) (ℓ : ℕ) :
    longBonds B₁ ℓ ⊆ longBonds B₂ ℓ := by
  intro W hW
  simp only [longBonds, twoBodyBonds, Finset.mem_filter, Finset.mem_univ, true_and] at hW ⊢
  exact ⟨⟨Finset.Subset.trans hW.1.1 hB, hW.1.2⟩, hW.2⟩

private lemma chainValid_mono {B₁ B₂ : Finset (Site D L)} (hB : B₁ ⊆ B₂) (ℓ R : ℕ) :
    ∀ (ws : List (Finset (Site D L))) (S : Finset (Site D L)),
      chainValid B₁ ℓ R S ws → chainValid B₂ ℓ R S ws
  | [], _, _ => trivial
  | W :: ws, S, ⟨hW, hnd, hv⟩ =>
      ⟨longBonds_mono hB ℓ hW, hnd, chainValid_mono hB ℓ R ws (ballSet S R ∪ W) hv⟩

private lemma chainValid_mem_longBonds {B : Finset (Site D L)} {ℓ R : ℕ} :
    ∀ (ws : List (Finset (Site D L))) (S : Finset (Site D L)),
      chainValid B ℓ R S ws → ∀ W ∈ ws, W ∈ longBonds B ℓ
  | [], _, _, _, hW => nomatch hW
  | W₀ :: ws, S, ⟨hW₀, _, hv⟩, W, hW => by
      simp only [List.mem_cons] at hW
      rcases hW with rfl | hW'
      · exact hW₀
      · exact chainValid_mem_longBonds ws (ballSet S R ∪ W₀) hv W hW'

private lemma prod_map_ofFn {k : ℕ} {α : Type*} (f : Fin k → α) (g : α → ℝ) :
    ((List.ofFn f).map g).prod = ∏ i : Fin k, g (f i) := by
  rw [List.map_ofFn, List.prod_ofFn]
  rfl

private lemma sum_map_ofFn {k : ℕ} {α : Type*} (f : Fin k → α) (g : α → ℕ) :
    ((List.ofFn f).map g).sum = ∑ i : Fin k, g (f i) := by
  rw [List.map_ofFn, List.sum_ofFn]
  rfl

private lemma norm_integral_filterW_chainOp_diff_le
    {Δ : ℝ} (hΔ : 0 < Δ)
    {h h' : Finset (Site D L) → Operator D L q}
    (hh_sa : ∀ X, IsSelfAdjoint (h X))
    {B₁ B₂ : Finset (Site D L)} {ℓ R k : ℕ}
    {T : ℝ} (hT : 0 ≤ T)
    (Z : Finset (Site D L)) (f : Fin k → Finset (Site D L)) :
    ‖∫ t in Set.Icc (-T) T, (filterW Δ t : ℂ) •
      (chainOp h B₂ ℓ R (List.ofFn f) t Z (h' Z) -
       chainOp h B₁ ℓ R (List.ofFn f) t Z (h' Z))‖ ≤
      2 * (∫ t : ℝ, |filterW Δ t|) * (2 * T) ^ k *
        (∏ i : Fin k, ‖h (f i)‖) * ‖h' Z‖ := by
  set M : ℝ := 2 * (2 * T) ^ k * (∏ i : Fin k, ‖h (f i)‖) * ‖h' Z‖
  have hprod_nn : 0 ≤ ∏ i : Fin k, ‖h (f i)‖ := Finset.prod_nonneg fun _ _ => norm_nonneg _
  have hM_nn : 0 ≤ M := by positivity
  have hdom_all : MeasureTheory.Integrable (fun t : ℝ => M * |filterW Δ t|) :=
    (filterW_integrable hΔ).abs.const_mul M
  have hbound : ∀ t ∈ Set.Icc (-T) T,
      ‖(filterW Δ t : ℂ) •
        (chainOp h B₂ ℓ R (List.ofFn f) t Z (h' Z) -
         chainOp h B₁ ℓ R (List.ofFn f) t Z (h' Z))‖ ≤ M * |filterW Δ t| := by
    intro t ht
    have habs : |t| ≤ T := abs_le.mpr ht
    have h1 := chainOp_norm_le hh_sa B₂ ℓ R (List.ofFn f) t Z (h' Z)
    have h2 := chainOp_norm_le hh_sa B₁ ℓ R (List.ofFn f) t Z (h' Z)
    rw [List.length_ofFn, prod_map_ofFn] at h1 h2
    have hpow : (2 * |t|) ^ k ≤ (2 * T) ^ k :=
      pow_le_pow_left₀ (by positivity) (by linarith) k
    have hdiff : ‖chainOp h B₂ ℓ R (List.ofFn f) t Z (h' Z) -
        chainOp h B₁ ℓ R (List.ofFn f) t Z (h' Z)‖ ≤ M := by
      calc
        ‖chainOp h B₂ ℓ R (List.ofFn f) t Z (h' Z) -
            chainOp h B₁ ℓ R (List.ofFn f) t Z (h' Z)‖
            ≤ ‖chainOp h B₂ ℓ R (List.ofFn f) t Z (h' Z)‖ +
              ‖chainOp h B₁ ℓ R (List.ofFn f) t Z (h' Z)‖ := norm_sub_le _ _
        _ ≤ (2 * |t|) ^ k * (∏ i : Fin k, ‖h (f i)‖) * ‖h' Z‖ +
            (2 * |t|) ^ k * (∏ i : Fin k, ‖h (f i)‖) * ‖h' Z‖ := add_le_add h1 h2
        _ ≤ (2 * T) ^ k * (∏ i : Fin k, ‖h (f i)‖) * ‖h' Z‖ +
            (2 * T) ^ k * (∏ i : Fin k, ‖h (f i)‖) * ‖h' Z‖ := by
              have hle : (2 * |t|) ^ k * (∏ i : Fin k, ‖h (f i)‖) * ‖h' Z‖ ≤
                  (2 * T) ^ k * (∏ i : Fin k, ‖h (f i)‖) * ‖h' Z‖ := by gcongr
              linarith
        _ = M := by dsimp only [M]; ring
    rw [norm_smul, Complex.norm_real, Real.norm_eq_abs, mul_comm]
    exact mul_le_mul_of_nonneg_right hdiff (abs_nonneg _)
  have hle1 : ‖∫ t in Set.Icc (-T) T, (filterW Δ t : ℂ) •
      (chainOp h B₂ ℓ R (List.ofFn f) t Z (h' Z) -
       chainOp h B₁ ℓ R (List.ofFn f) t Z (h' Z))‖ ≤
      ∫ t in Set.Icc (-T) T, M * |filterW Δ t| :=
    MeasureTheory.norm_integral_le_of_norm_le hdom_all.integrableOn
      (MeasureTheory.ae_restrict_of_forall_mem measurableSet_Icc hbound)
  have hle2 : ∫ t in Set.Icc (-T) T, M * |filterW Δ t| ≤ ∫ t : ℝ, M * |filterW Δ t| :=
    MeasureTheory.setIntegral_le_integral hdom_all
      (Filter.Eventually.of_forall fun _ => mul_nonneg hM_nn (abs_nonneg _))
  calc
    ‖∫ t in Set.Icc (-T) T, (filterW Δ t : ℂ) •
        (chainOp h B₂ ℓ R (List.ofFn f) t Z (h' Z) -
         chainOp h B₁ ℓ R (List.ofFn f) t Z (h' Z))‖
        ≤ ∫ t : ℝ, M * |filterW Δ t| := le_trans hle1 hle2
    _ = M * ∫ t : ℝ, |filterW Δ t| := MeasureTheory.integral_const_mul M _
    _ = 2 * (∫ t : ℝ, |filterW Δ t|) * (2 * T) ^ k * (∏ i : Fin k, ‖h (f i)‖) * ‖h' Z‖ := by
          dsimp only [M]; ring

private lemma div_two_mul_N_ge {r N : ℕ} (hN : 1 ≤ N) (hdiv : 1 ≤ r / (2 * N)) :
    (r : ℝ) / (4 * (N : ℝ)) ≤ ((r / (2 * N) : ℕ) : ℝ) := by
  have h2N : 0 < 2 * N := by omega
  have hmod : r % (2 * N) < 2 * N := Nat.mod_lt r h2N
  have hdm : 2 * N * (r / (2 * N)) + r % (2 * N) = r := Nat.div_add_mod r (2 * N)
  have hnat : r ≤ 4 * N * (r / (2 * N)) := by
    have h1 : r ≤ 2 * N * (r / (2 * N)) + 2 * N := by omega
    have h2 : 2 * N ≤ 2 * N * (r / (2 * N)) := Nat.le_mul_of_pos_right (2 * N) (by omega)
    have h3 : 2 * N * (r / (2 * N)) + 2 * N * (r / (2 * N)) = 4 * N * (r / (2 * N)) := by ring
    omega
  have hreal : (r : ℝ) ≤ (4 * (N : ℝ)) * ((r / (2 * N) : ℕ) : ℝ) := by
    exact_mod_cast hnat
  have h4N : (0 : ℝ) < 4 * (N : ℝ) := by
    have : (0 : ℝ) < (N : ℝ) := Nat.cast_pos.mpr (by omega)
    positivity
  exact (div_le_iff₀' h4N).mpr hreal

private lemma rpow_neg_div_two_mul_N_le {r N : ℕ} (hN : 1 ≤ N) (hr : 0 < r)
    (hdiv : 1 ≤ r / (2 * N)) {γ : ℝ} (hγ : 0 ≤ γ) :
    ((r / (2 * N) : ℕ) : ℝ) ^ (-γ) ≤ (4 * (N : ℝ)) ^ γ * (r : ℝ) ^ (-γ) := by
  have hr_pos : (0 : ℝ) < (r : ℝ) := Nat.cast_pos.mpr hr
  have h4N_pos : (0 : ℝ) < 4 * (N : ℝ) := by
    have : (0 : ℝ) < (N : ℝ) := Nat.cast_pos.mpr (by omega)
    positivity
  have hge := div_two_mul_N_ge hN hdiv
  have h1 := Real.rpow_le_rpow_of_nonpos (div_pos hr_pos h4N_pos) hge (neg_nonpos.mpr hγ)
  have heq : ((r : ℝ) / (4 * (N : ℝ))) ^ (-γ) = (4 * (N : ℝ)) ^ γ * (r : ℝ) ^ (-γ) := by
    rw [Real.div_rpow hr_pos.le h4N_pos.le, Real.rpow_neg h4N_pos.le, div_inv_eq_mul, mul_comm]
  rwa [heq] at h1

private lemma rpow_neg_ℓ_le {D : ℕ} {α J Δ : ℝ} (p : DyadicParams D α J Δ)
    {m : ℕ} (hm : p.m₀ ≤ m) {γ : ℝ} (hγ : 0 ≤ γ) :
    (p.ℓ m : ℝ) ^ (-γ) ≤ (2 : ℝ) ^ γ * (DyadicParams.r m : ℝ) ^ (-(p.δ * γ)) := by
  have hr_pos : (0 : ℝ) < (DyadicParams.r m : ℝ) := DyadicParams.r_pos m
  have hge := p.r_rpow_le_two_mul_ℓ hm
  have hpos : (0 : ℝ) < (1 / 2 : ℝ) * (DyadicParams.r m : ℝ) ^ p.δ := by positivity
  have h1 := Real.rpow_le_rpow_of_nonpos hpos hge (neg_nonpos.mpr hγ)
  have heq : ((1 / 2 : ℝ) * (DyadicParams.r m : ℝ) ^ p.δ) ^ (-γ) =
      (2 : ℝ) ^ γ * (DyadicParams.r m : ℝ) ^ (-(p.δ * γ)) := by
    rw [Real.mul_rpow (by norm_num) (Real.rpow_nonneg hr_pos.le _)]
    rw [← Real.rpow_mul hr_pos.le]
    have hhalf : (1 / 2 : ℝ) ^ (-γ) = (2 : ℝ) ^ γ := by
      rw [one_div, Real.inv_rpow (by norm_num : (0 : ℝ) ≤ 2), Real.rpow_neg (by norm_num : (0 : ℝ) ≤ 2),
        inv_inv]
    rw [hhalf]
    congr 2; ring
  rwa [heq] at h1

private lemma two_mul_R_tree_add_one_le {D : ℕ} {α J Δ : ℝ} (p : DyadicParams D α J Δ)
    {k m : ℕ} (hk : k < p.N) (hm : p.m₀ ≤ m) :
    (2 * (((k + 1) * p.R m : ℕ) : ℝ) + 1) ≤
      (2 * (p.N : ℝ) * (5 * p.μ₀ + 1) + 1) * (DyadicParams.r m : ℝ) ^ (p.δ + p.ε) := by
  have hr_ge : (1 : ℝ) ≤ (DyadicParams.r m : ℝ) := DyadicParams.r_ge_one m
  have hpow_ge : (1 : ℝ) ≤ (DyadicParams.r m : ℝ) ^ (p.δ + p.ε) :=
    Real.one_le_rpow hr_ge (add_nonneg p.hδ_pos.le p.hε_pos.le)
  have hR := p.R_le hm
  have hkN : ((k + 1 : ℕ) : ℝ) ≤ (p.N : ℝ) := by exact_mod_cast (show k + 1 ≤ p.N by omega)
  have hμ₀ := p.hμ₀_pos
  have hmul : 2 * (((k + 1) * p.R m : ℕ) : ℝ) ≤
      2 * (p.N : ℝ) * ((5 * p.μ₀ + 1) * (DyadicParams.r m : ℝ) ^ (p.δ + p.ε)) := by
    rw [Nat.cast_mul]
    have h1 : ((k + 1 : ℕ) : ℝ) * (p.R m : ℝ) ≤
        (p.N : ℝ) * ((5 * p.μ₀ + 1) * (DyadicParams.r m : ℝ) ^ (p.δ + p.ε)) :=
      mul_le_mul hkN hR (Nat.cast_nonneg _) (Nat.cast_nonneg _)
    linarith
  linarith

private lemma mul_prod_rpow_shift {k : ℕ} {V : Fin (k + 1) → Finset (Site D L)}
    (α β : ℝ) (u : Fin (k + 1)) :
    (1 + (diameter (V u) : ℝ)) ^ β * (∏ v : Fin (k + 1), (1 + (diameter (V v) : ℝ)) ^ (-α)) =
      ∏ v : Fin (k + 1), (1 + (diameter (V v) : ℝ)) ^ (if v = u then -(α - β) else -α) := by
  rw [← Finset.mul_prod_erase Finset.univ (fun v => (1 + (diameter (V v) : ℝ)) ^ (-α)) (Finset.mem_univ u)]
  rw [← Finset.mul_prod_erase Finset.univ
    (fun v => (1 + (diameter (V v) : ℝ)) ^ (if v = u then -(α - β) else -α)) (Finset.mem_univ u)]
  rw [← mul_assoc]
  congr 1
  · simp only [↓reduceIte]
    rw [← Real.rpow_add (by positivity : (0 : ℝ) < 1 + (diameter (V u) : ℝ))]
    congr 1; ring
  · refine Finset.prod_congr rfl fun v hv => ?_
    have hne : v ≠ u := (Finset.mem_erase.mp hv).1
    simp [hne]

end Helpers

section MainBound

/-- Helper index set of valid parent maps `Fin k → Fin (k + 1)` with `(pt i).val ≤ i.val`. -/
private def validParents (k : ℕ) : Finset (Fin k → Fin (k + 1)) :=
  Finset.univ.filter fun pt => ∀ i : Fin k, (pt i).val ≤ i.val

/-- Combined index set `(j_star, p_tree, q_root)` depending only on `k`. -/
private def treeIndices (k : ℕ) :
    Finset (Fin k × ((Fin k → Fin (k + 1)) × Fin (k + 1))) :=
  Finset.univ ×ˢ (validParents k ×ˢ Finset.univ)

/-- Vertex admissibility condition for a chain tuple `V : Fin (k + 1) → Finset (Site D L)`
whose `j_star.succ`-th bond exceeds `q_cut = r / (2 * N)`. -/
private def vertCond {D L : ℕ} {k : ℕ} (ℓ q_cut : ℕ) (j_star : Fin k)
    (v : Fin (k + 1)) (X : Finset (Site D L)) : Prop :=
  if v = 0 then X.card ≤ 2
  else if v = j_star.succ then X.card ≤ 2 ∧ q_cut < diameter X
  else X.card ≤ 2 ∧ ℓ < diameter X

private instance {D L k : ℕ} (ℓ q_cut : ℕ) (j_star : Fin k)
    (v : Fin (k + 1)) (X : Finset (Site D L)) :
    Decidable (vertCond ℓ q_cut j_star v X) := by
  unfold vertCond
  infer_instance

/-- Unified vertex weight for `parent_tree_sum_le`, parameterized by optional `β`-shift vertex `u?`. -/
private def vertWeight {D L k : ℕ} (α β : ℝ) (ℓ q_cut : ℕ) (j_star : Fin k)
    (u? : Option (Fin (k + 1))) (v : Fin (k + 1)) (X : Finset (Site D L)) : ℝ :=
  if vertCond ℓ q_cut j_star v X then
    (1 + (diameter X : ℝ)) ^ (if u? = some v then -(α - β) else -α)
  else 0

/-- Base exponent of `r` at vertex `v` (without `β`-shift). -/
private def vertExpBase {D k : ℕ} (α δ : ℝ) (j_star : Fin k) (v : Fin (k + 1)) : ℝ :=
  if v = 0 then 0
  else if v = j_star.succ then -(α - (D : ℝ))
  else -(δ * (α - (D : ℝ)))

/-- Extra exponent of `r` at vertex `v` due to optional `β`-shift `u?`. -/
private def vertExpExtra {k : ℕ} (β δ : ℝ) (j_star : Fin k)
    (u? : Option (Fin (k + 1))) (v : Fin (k + 1)) : ℝ :=
  if u? = some v then
    if v = 0 then 0
    else if v = j_star.succ then β
    else δ * β
  else 0

private lemma sum_vertExpBase {D k : ℕ} (α δ : ℝ) (j_star : Fin k) :
    ∑ v : Fin (k + 1), vertExpBase (D := D) α δ j_star v =
      -(α - (D : ℝ)) + ((k - 1 : ℕ) : ℝ) * (-(δ * (α - (D : ℝ)))) := by
  rw [Fin.sum_univ_succ]
  have h0 : vertExpBase (D := D) α δ j_star 0 = 0 := by simp [vertExpBase]
  rw [h0, zero_add]
  rw [← Finset.add_sum_erase Finset.univ _ (Finset.mem_univ j_star)]
  have hj : vertExpBase (D := D) α δ j_star j_star.succ = -(α - (D : ℝ)) := by
    simp [vertExpBase, Fin.succ_ne_zero]
  rw [hj]
  congr 1
  have hconst : ∀ i ∈ Finset.univ.erase j_star,
      vertExpBase (D := D) α δ j_star i.succ = -(δ * (α - (D : ℝ))) := by
    intro i hi
    have hne : i ≠ j_star := (Finset.mem_erase.mp hi).1
    have hne' : i.succ ≠ j_star.succ := fun h => hne (Fin.succ_injective _ h)
    simp [vertExpBase, Fin.succ_ne_zero, hne']
  rw [Finset.sum_congr rfl hconst, Finset.sum_const, Finset.card_erase_of_mem (Finset.mem_univ j_star),
    Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]

private lemma sum_vertExpExtra_none {k : ℕ} (β δ : ℝ) (j_star : Fin k) :
    ∑ v : Fin (k + 1), vertExpExtra β δ j_star none v = 0 := by
  refine Finset.sum_eq_zero fun v _ => ?_
  simp [vertExpExtra]

private lemma sum_vertExpExtra_some_le {k : ℕ} {β δ ε : ℝ}
    (hβ : 0 < β) (hδ : 0 < δ) (hε : 0 < ε) (j_star : Fin k) (u : Fin (k + 1)) :
    ∑ v : Fin (k + 1), vertExpExtra β δ j_star (some u) v ≤ β + β * (δ + ε) := by
  rw [Finset.sum_eq_single u]
  · simp only [vertExpExtra, ↓reduceIte]
    split_ifs
    · positivity
    · nlinarith
    · nlinarith
  · intro v _ hvu
    have hne : some u ≠ some v := fun h => hvu (Option.some.inj h).symm
    simp [vertExpExtra, hne]
  · intro hu; exact absurd (Finset.mem_univ u) hu

/-- Maximum single-vertex prefactor independent of `L, m, k`. -/
private def vertConstMax {D : ℕ} {α J Δ : ℝ} (p : DyadicParams D α J Δ) : ℝ :=
  max (max p.C_α p.C_αβ)
    (max
      (max (p.C_α_tail * (4 * (p.N : ℝ)) ^ (α - (D : ℝ)))
           (p.C_αβ_tail * (4 * (p.N : ℝ)) ^ (α - p.β - (D : ℝ))))
      (max (p.C_α_tail * (2 : ℝ) ^ (α - (D : ℝ)))
           (p.C_αβ_tail * (2 : ℝ) ^ (α - p.β - (D : ℝ)))))

private lemma vertConstMax_nonneg {D : ℕ} {α J Δ : ℝ} (p : DyadicParams D α J Δ) :
    0 ≤ vertConstMax p :=
  le_trans p.hC_α_pos.le (le_trans (le_max_left _ _) (le_max_left _ _))

private lemma vertWeight_sum_le
    {D L : ℕ} {α J Δ : ℝ} (hα : 2 * (D : ℝ) + 2 < α)
    (p : DyadicParams D α J Δ)
    {k m : ℕ} (hm : p.m₀ ≤ m) (j_star : Fin k) (u? : Option (Fin (k + 1)))
    (v : Fin (k + 1)) (site : Site D L) :
    ∑ X ∈ (Finset.univ : Finset (Finset (Site D L))).filter (fun X => site ∈ X),
      vertWeight α p.β (p.ℓ m) (DyadicParams.r m / (2 * p.N)) j_star u? v X ≤
      vertConstMax p * (DyadicParams.r m : ℝ) ^
        (vertExpBase (D := D) α p.δ j_star v + vertExpExtra p.β p.δ j_star u? v) := by
  have hβ : p.β = 1 / 2 := p.hβ_eq
  have hαD_nn : 0 ≤ α - (D : ℝ) := by linarith
  have hαβD_nn : 0 ≤ α - p.β - (D : ℝ) := by rw [hβ]; linarith
  have hr_pos : 0 < DyadicParams.r m := by unfold DyadicParams.r; positivity
  have hr_rpos : (0 : ℝ) < (DyadicParams.r m : ℝ) := DyadicParams.r_pos m
  have hdiv : 1 ≤ DyadicParams.r m / (2 * p.N) := (p.hscale_ℓ_le_div m hm).2
  have hℓ : 1 ≤ p.ℓ m := p.ℓ_ge_one m
  unfold vertWeight
  rw [Finset.sum_filter]
  have hfilt : ∀ (P : Finset (Site D L) → Prop) [DecidablePred P] (f : Finset (Site D L) → ℝ),
      ∑ X : Finset (Site D L), (if site ∈ X then if P X then f X else 0 else 0) =
      ∑ X ∈ Finset.univ.filter (fun X => site ∈ X ∧ P X), f X := by
    intro P _ f
    rw [Finset.sum_filter]
    refine Finset.sum_congr rfl fun X _ => ?_
    by_cases h1 : site ∈ X <;> by_cases h2 : P X <;> simp [h1, h2]
  rw [hfilt]
  by_cases hv0 : v = 0
  · subst hv0
    by_cases hu : u? = some 0
    · simp only [vertCond, vertExpBase, vertExpExtra, hu, ↓reduceIte, add_zero, Real.rpow_zero, mul_one]
      have hC : p.C_αβ ≤ vertConstMax p :=
        le_trans (le_max_right _ _) (le_max_left _ _)
      exact le_trans (p.hC_αβ L site) hC
    · simp only [vertCond, vertExpBase, vertExpExtra, hu, ↓reduceIte, add_zero, Real.rpow_zero, mul_one]
      have hC : p.C_α ≤ vertConstMax p :=
        le_trans (le_max_left _ _) (le_max_left _ _)
      exact le_trans (p.hC_α L site) hC
  · by_cases hvj : v = j_star.succ
    · subst hvj
      have hne0 : j_star.succ ≠ 0 := Fin.succ_ne_zero _
      by_cases hu : u? = some j_star.succ
      · simp only [vertCond, vertExpBase, vertExpExtra, hne0, hu, ↓reduceIte]
        have hexp : -(α - (D : ℝ)) + p.β = -(α - p.β - (D : ℝ)) := by ring
        rw [hexp]
        have h1 : ∑ X ∈ Finset.univ.filter (fun X => site ∈ X ∧ X.card ≤ 2 ∧
              DyadicParams.r m / (2 * p.N) < diameter X),
            (1 + (diameter X : ℝ)) ^ (-(α - p.β)) ≤
            p.C_αβ_tail * ((DyadicParams.r m / (2 * p.N) : ℕ) : ℝ) ^ (-(α - p.β - (D : ℝ))) :=
          p.hC_αβ_tail L site (DyadicParams.r m / (2 * p.N)) hdiv
        have h2 := rpow_neg_div_two_mul_N_le p.hN_pos hr_pos hdiv hαβD_nn
        have hC : p.C_αβ_tail * (4 * (p.N : ℝ)) ^ (α - p.β - (D : ℝ)) ≤ vertConstMax p :=
          le_trans (le_max_right _ _) (le_trans (le_max_left _ _) (le_max_right _ _))
        calc
          ∑ X ∈ Finset.univ.filter (fun X => site ∈ X ∧ X.card ≤ 2 ∧
                DyadicParams.r m / (2 * p.N) < diameter X),
              (1 + (diameter X : ℝ)) ^ (-(α - p.β))
              ≤ p.C_αβ_tail * ((DyadicParams.r m / (2 * p.N) : ℕ) : ℝ) ^ (-(α - p.β - (D : ℝ))) := h1
          _ ≤ p.C_αβ_tail * ((4 * (p.N : ℝ)) ^ (α - p.β - (D : ℝ)) *
                (DyadicParams.r m : ℝ) ^ (-(α - p.β - (D : ℝ)))) :=
                mul_le_mul_of_nonneg_left h2 p.hC_αβ_tail_pos.le
          _ = (p.C_αβ_tail * (4 * (p.N : ℝ)) ^ (α - p.β - (D : ℝ))) *
                (DyadicParams.r m : ℝ) ^ (-(α - p.β - (D : ℝ))) := by ring
          _ ≤ vertConstMax p * (DyadicParams.r m : ℝ) ^ (-(α - p.β - (D : ℝ))) :=
                mul_le_mul_of_nonneg_right hC (Real.rpow_nonneg hr_rpos.le _)
      · simp only [vertCond, vertExpBase, vertExpExtra, hne0, hu, ↓reduceIte, add_zero]
        have h1 : ∑ X ∈ Finset.univ.filter (fun X => site ∈ X ∧ X.card ≤ 2 ∧
              DyadicParams.r m / (2 * p.N) < diameter X),
            (1 + (diameter X : ℝ)) ^ (-α) ≤
            p.C_α_tail * ((DyadicParams.r m / (2 * p.N) : ℕ) : ℝ) ^ (-(α - (D : ℝ))) :=
          p.hC_α_tail L site (DyadicParams.r m / (2 * p.N)) hdiv
        have h2 := rpow_neg_div_two_mul_N_le p.hN_pos hr_pos hdiv hαD_nn
        have hC : p.C_α_tail * (4 * (p.N : ℝ)) ^ (α - (D : ℝ)) ≤ vertConstMax p :=
          le_trans (le_max_left _ _) (le_trans (le_max_left _ _) (le_max_right _ _))
        calc
          ∑ X ∈ Finset.univ.filter (fun X => site ∈ X ∧ X.card ≤ 2 ∧
                DyadicParams.r m / (2 * p.N) < diameter X),
              (1 + (diameter X : ℝ)) ^ (-α)
              ≤ p.C_α_tail * ((DyadicParams.r m / (2 * p.N) : ℕ) : ℝ) ^ (-(α - (D : ℝ))) := h1
          _ ≤ p.C_α_tail * ((4 * (p.N : ℝ)) ^ (α - (D : ℝ)) *
                (DyadicParams.r m : ℝ) ^ (-(α - (D : ℝ)))) :=
                mul_le_mul_of_nonneg_left h2 p.hC_α_tail_pos.le
          _ = (p.C_α_tail * (4 * (p.N : ℝ)) ^ (α - (D : ℝ))) *
                (DyadicParams.r m : ℝ) ^ (-(α - (D : ℝ))) := by ring
          _ ≤ vertConstMax p * (DyadicParams.r m : ℝ) ^ (-(α - (D : ℝ))) :=
                mul_le_mul_of_nonneg_right hC (Real.rpow_nonneg hr_rpos.le _)
    · by_cases hu : u? = some v
      · simp only [vertCond, vertExpBase, vertExpExtra, hv0, hvj, hu, ↓reduceIte]
        have hexp : -(p.δ * (α - (D : ℝ))) + p.δ * p.β = -(p.δ * (α - p.β - (D : ℝ))) := by ring
        rw [hexp]
        have h1 : ∑ X ∈ Finset.univ.filter (fun X => site ∈ X ∧ X.card ≤ 2 ∧
              p.ℓ m < diameter X),
            (1 + (diameter X : ℝ)) ^ (-(α - p.β)) ≤
            p.C_αβ_tail * (p.ℓ m : ℝ) ^ (-(α - p.β - (D : ℝ))) :=
          p.hC_αβ_tail L site (p.ℓ m) hℓ
        have h2 := rpow_neg_ℓ_le p hm hαβD_nn
        have hC : p.C_αβ_tail * (2 : ℝ) ^ (α - p.β - (D : ℝ)) ≤ vertConstMax p :=
          le_trans (le_max_right _ _) (le_trans (le_max_right _ _) (le_max_right _ _))
        calc
          ∑ X ∈ Finset.univ.filter (fun X => site ∈ X ∧ X.card ≤ 2 ∧
                p.ℓ m < diameter X),
              (1 + (diameter X : ℝ)) ^ (-(α - p.β))
              ≤ p.C_αβ_tail * (p.ℓ m : ℝ) ^ (-(α - p.β - (D : ℝ))) := h1
          _ ≤ p.C_αβ_tail * ((2 : ℝ) ^ (α - p.β - (D : ℝ)) *
                (DyadicParams.r m : ℝ) ^ (-(p.δ * (α - p.β - (D : ℝ))))) :=
                mul_le_mul_of_nonneg_left h2 p.hC_αβ_tail_pos.le
          _ = (p.C_αβ_tail * (2 : ℝ) ^ (α - p.β - (D : ℝ))) *
                (DyadicParams.r m : ℝ) ^ (-(p.δ * (α - p.β - (D : ℝ)))) := by ring
          _ ≤ vertConstMax p * (DyadicParams.r m : ℝ) ^ (-(p.δ * (α - p.β - (D : ℝ)))) :=
                mul_le_mul_of_nonneg_right hC (Real.rpow_nonneg hr_rpos.le _)
      · simp only [vertCond, vertExpBase, vertExpExtra, hv0, hvj, hu, ↓reduceIte, add_zero]
        have h1 : ∑ X ∈ Finset.univ.filter (fun X => site ∈ X ∧ X.card ≤ 2 ∧
              p.ℓ m < diameter X),
            (1 + (diameter X : ℝ)) ^ (-α) ≤
            p.C_α_tail * (p.ℓ m : ℝ) ^ (-(α - (D : ℝ))) :=
          p.hC_α_tail L site (p.ℓ m) hℓ
        have h2 := rpow_neg_ℓ_le p hm hαD_nn
        have hC : p.C_α_tail * (2 : ℝ) ^ (α - (D : ℝ)) ≤ vertConstMax p :=
          le_trans (le_max_left _ _) (le_trans (le_max_right _ _) (le_max_right _ _))
        calc
          ∑ X ∈ Finset.univ.filter (fun X => site ∈ X ∧ X.card ≤ 2 ∧
                p.ℓ m < diameter X),
              (1 + (diameter X : ℝ)) ^ (-α)
              ≤ p.C_α_tail * (p.ℓ m : ℝ) ^ (-(α - (D : ℝ))) := h1
          _ ≤ p.C_α_tail * ((2 : ℝ) ^ (α - (D : ℝ)) *
                (DyadicParams.r m : ℝ) ^ (-(p.δ * (α - (D : ℝ))))) :=
                mul_le_mul_of_nonneg_left h2 p.hC_α_tail_pos.le
          _ = (p.C_α_tail * (2 : ℝ) ^ (α - (D : ℝ))) *
                (DyadicParams.r m : ℝ) ^ (-(p.δ * (α - (D : ℝ)))) := by ring
          _ ≤ vertConstMax p * (DyadicParams.r m : ℝ) ^ (-(p.δ * (α - (D : ℝ)))) :=
                mul_le_mul_of_nonneg_right hC (Real.rpow_nonneg hr_rpos.le _)

private lemma total_exponent_le_neg_one
    {D : ℕ} {α J Δ : ℝ} (p : DyadicParams D α J Δ)
    {k : ℕ} (hk : 1 ≤ k) (j_star : Fin k)
    (extra_rpow : ℝ) (u? : Option (Fin (k + 1)))
    (hextra : extra_rpow + ∑ v : Fin (k + 1), vertExpExtra p.β p.δ j_star u? v ≤
      p.β + p.β * (p.δ + p.ε)) :
    (D : ℝ) * (p.δ + p.ε) + (k : ℝ) * p.ε + extra_rpow +
      ((k + 1 : ℕ) : ℝ) * (D : ℝ) * (p.δ + p.ε) +
      ∑ v : Fin (k + 1), (vertExpBase (D := D) α p.δ j_star v + vertExpExtra p.β p.δ j_star u? v) ≤
      -(1 : ℝ) := by
  rw [Finset.sum_add_distrib, sum_vertExpBase]
  have hk_cast : ((k - 1 : ℕ) : ℝ) = (k : ℝ) - 1 := by
    rw [Nat.cast_sub hk, Nat.cast_one]
  have hstep : ((k - 1 : ℕ) : ℝ) * ((D : ℝ) * (p.δ + p.ε) + p.ε - p.δ * (α - (D : ℝ))) ≤
      ((k - 1 : ℕ) : ℝ) * (-p.η₀) :=
    mul_le_mul_of_nonneg_left p.hstep_exp (Nat.cast_nonneg _)
  have hstep0 : ((k - 1 : ℕ) : ℝ) * (-p.η₀) ≤ 0 :=
    mul_nonpos_of_nonneg_of_nonpos (Nat.cast_nonneg _) (neg_nonpos.mpr p.hη₀_pos.le)
  have hbase := p.hchain_base_exp
  have hid :
      (D : ℝ) * (p.δ + p.ε) + (k : ℝ) * p.ε + (p.β + p.β * (p.δ + p.ε)) +
        ((k + 1 : ℕ) : ℝ) * (D : ℝ) * (p.δ + p.ε) +
        (-(α - (D : ℝ)) + ((k - 1 : ℕ) : ℝ) * (-(p.δ * (α - (D : ℝ))))) =
      ((3 * (D : ℝ) + p.β) * (p.δ + p.ε) + p.ε - (α - (D : ℝ) - p.β)) +
        ((k - 1 : ℕ) : ℝ) * ((D : ℝ) * (p.δ + p.ε) + p.ε - p.δ * (α - (D : ℝ))) := by
    rw [Nat.cast_add, Nat.cast_one, hk_cast]
    ring
  linarith

private def K_R_const {D : ℕ} {α J Δ : ℝ} (p : DyadicParams D α J Δ) : ℝ :=
  2 * (p.N : ℝ) * (5 * p.μ₀ + 1) + 1

private lemma K_R_const_nonneg {D : ℕ} {α J Δ : ℝ} (p : DyadicParams D α J Δ) :
    0 ≤ K_R_const p := by
  unfold K_R_const
  have := p.hμ₀_pos
  positivity

private lemma single_tree_sum_bound
    {D L : ℕ} {α J Δ : ℝ} (hα : 2 * (D : ℝ) + 2 < α)
    (p : DyadicParams D α J Δ)
    {k m : ℕ} (hk1 : 1 ≤ k) (hkN : k < p.N) (hm : p.m₀ ≤ m)
    (x : Site D L)
    (j_star : Fin k) (p_tree : Fin k → Fin (k + 1)) (hp : ∀ i : Fin k, (p_tree i).val ≤ i.val)
    (q_root : Fin (k + 1))
    (S : Finset (Fin (k + 1) → Finset (Site D L)))
    (hS : ∀ V ∈ S,
      (∃ a ∈ V q_root, latticeDistance x a ≤ (k + 1) * p.R m) ∧
      (∀ i : Fin k, SetsWithinDist ((k + 1) * p.R m) (V i.succ) (V (p_tree i))))
    (u? : Option (Fin (k + 1))) (extra_rpow : ℝ)
    (hextra : extra_rpow + ∑ v : Fin (k + 1), vertExpExtra p.β p.δ j_star u? v ≤
      p.β + p.β * (p.δ + p.ε)) :
    (DyadicParams.r m : ℝ) ^ ((D : ℝ) * (p.δ + p.ε) + (k : ℝ) * p.ε + extra_rpow) *
      ∑ V ∈ S,
        ∏ v : Fin (k + 1), vertWeight α p.β (p.ℓ m) (DyadicParams.r m / (2 * p.N)) j_star u? v (V v) ≤
      (2 : ℝ) ^ k * ((K_R_const p) ^ D) ^ (k + 1) * (vertConstMax p) ^ (k + 1) *
        (DyadicParams.r m : ℝ) ^ (-(1 : ℝ)) := by
  have hr_pos : (0 : ℝ) < (DyadicParams.r m : ℝ) := DyadicParams.r_pos m
  have hr_ge : (1 : ℝ) ≤ (DyadicParams.r m : ℝ) := DyadicParams.r_ge_one m
  have hK_R_nn : 0 ≤ K_R_const p := K_R_const_nonneg p
  have hCmax_nn : 0 ≤ vertConstMax p := vertConstMax_nonneg p
  let E : Fin (k + 1) → ℝ := fun v =>
    vertExpBase (D := D) α p.δ j_star v + vertExpExtra p.β p.δ j_star u? v
  have htree := parent_tree_sum_le (D := D) (L := L) ((k + 1) * p.R m) x
    (vertWeight α p.β (p.ℓ m) (DyadicParams.r m / (2 * p.N)) j_star u?)
    (fun v X => by
      unfold vertWeight
      split_ifs <;> positivity)
    (fun v X hcard => by
      unfold vertWeight
      refine ite_eq_right_iff.mpr fun hvc => ?_
      exfalso
      unfold vertCond at hvc
      split_ifs at hvc
      · omega
      · exact absurd hvc.1 (by omega)
      · exact absurd hvc.1 (by omega))
    (fun v => vertConstMax p * (DyadicParams.r m : ℝ) ^ (E v))
    (fun v => mul_nonneg hCmax_nn (Real.rpow_nonneg hr_pos.le _))
    (fun v site => vertWeight_sum_le hα p hm j_star u? v site)
    p_tree hp q_root
  have hS_le : ∑ V ∈ S,
        ∏ v : Fin (k + 1), vertWeight α p.β (p.ℓ m) (DyadicParams.r m / (2 * p.N)) j_star u? v (V v) ≤
      (2 : ℝ) ^ k * ((2 * (((k + 1) * p.R m : ℕ) : ℝ) + 1) ^ D) ^ (k + 1) *
        ∏ v : Fin (k + 1), (vertConstMax p * (DyadicParams.r m : ℝ) ^ (E v)) := by
    refine le_trans (Finset.sum_le_sum_of_subset_of_nonneg (fun V hV => ?_) (fun V _ _ => ?_)) htree
    · exact Finset.mem_filter.mpr ⟨Finset.mem_univ V, hS V hV⟩
    · refine Finset.prod_nonneg fun v _ => ?_
      unfold vertWeight; split_ifs <;> positivity
  have hR_le : (2 * (((k + 1) * p.R m : ℕ) : ℝ) + 1) ≤
      K_R_const p * (DyadicParams.r m : ℝ) ^ (p.δ + p.ε) :=
    two_mul_R_tree_add_one_le p hkN hm
  have hR_pow : (((2 * (((k + 1) * p.R m : ℕ) : ℝ) + 1) ^ D) ^ (k + 1)) ≤
      ((K_R_const p) ^ D) ^ (k + 1) *
        (DyadicParams.r m : ℝ) ^ (((k + 1 : ℕ) : ℝ) * (D : ℝ) * (p.δ + p.ε)) := by
    have h1 : (2 * (((k + 1) * p.R m : ℕ) : ℝ) + 1) ^ D ≤
        (K_R_const p) ^ D * (DyadicParams.r m : ℝ) ^ ((D : ℝ) * (p.δ + p.ε)) := by
      calc
        (2 * (((k + 1) * p.R m : ℕ) : ℝ) + 1) ^ D
            ≤ (K_R_const p * (DyadicParams.r m : ℝ) ^ (p.δ + p.ε)) ^ D :=
              pow_le_pow_left₀ (by positivity) hR_le D
        _ = (K_R_const p) ^ D * ((DyadicParams.r m : ℝ) ^ (p.δ + p.ε)) ^ D := mul_pow _ _ _
        _ = (K_R_const p) ^ D * (DyadicParams.r m : ℝ) ^ ((D : ℝ) * (p.δ + p.ε)) := by
              rw [← Real.rpow_natCast ((DyadicParams.r m : ℝ) ^ (p.δ + p.ε)) D,
                ← Real.rpow_mul hr_pos.le]
              congr 2; ring
    calc
      ((2 * (((k + 1) * p.R m : ℕ) : ℝ) + 1) ^ D) ^ (k + 1)
          ≤ ((K_R_const p) ^ D * (DyadicParams.r m : ℝ) ^ ((D : ℝ) * (p.δ + p.ε))) ^ (k + 1) :=
            pow_le_pow_left₀ (by positivity) h1 (k + 1)
      _ = ((K_R_const p) ^ D) ^ (k + 1) * ((DyadicParams.r m : ℝ) ^ ((D : ℝ) * (p.δ + p.ε))) ^ (k + 1) :=
            mul_pow _ _ _
      _ = ((K_R_const p) ^ D) ^ (k + 1) *
            (DyadicParams.r m : ℝ) ^ (((k + 1 : ℕ) : ℝ) * (D : ℝ) * (p.δ + p.ε)) := by
            rw [← Real.rpow_natCast ((DyadicParams.r m : ℝ) ^ ((D : ℝ) * (p.δ + p.ε))) (k + 1),
              ← Real.rpow_mul hr_pos.le]
            congr 2; ring
  have hprod_B : ∏ v : Fin (k + 1), (vertConstMax p * (DyadicParams.r m : ℝ) ^ (E v)) =
      (vertConstMax p) ^ (k + 1) * (DyadicParams.r m : ℝ) ^ (∑ v : Fin (k + 1), E v) := by
    rw [Finset.prod_mul_distrib, Finset.prod_const, Finset.card_univ, Fintype.card_fin,
      Real.rpow_sum_of_pos hr_pos]
  have hexp_le : (D : ℝ) * (p.δ + p.ε) + (k : ℝ) * p.ε + extra_rpow +
      ((k + 1 : ℕ) : ℝ) * (D : ℝ) * (p.δ + p.ε) + ∑ v : Fin (k + 1), E v ≤ -(1 : ℝ) :=
    total_exponent_le_neg_one p hk1 j_star extra_rpow u? hextra
  set rR : ℝ := (DyadicParams.r m : ℝ)
  set a1 : ℝ := rR ^ ((D : ℝ) * (p.δ + p.ε) + (k : ℝ) * p.ε + extra_rpow)
  set a2 : ℝ := rR ^ (((k + 1 : ℕ) : ℝ) * (D : ℝ) * (p.δ + p.ε))
  set a3 : ℝ := rR ^ (∑ v : Fin (k + 1), E v)
  have hmid :
      (2 : ℝ) ^ k * ((2 * (((k + 1) * p.R m : ℕ) : ℝ) + 1) ^ D) ^ (k + 1) *
        ∏ v : Fin (k + 1), (vertConstMax p * rR ^ (E v)) ≤
      (2 : ℝ) ^ k * (((K_R_const p) ^ D) ^ (k + 1) * a2) * ((vertConstMax p) ^ (k + 1) * a3) := by
    rw [hprod_B]
    refine mul_le_mul_of_nonneg_right
      (mul_le_mul_of_nonneg_left hR_pow (by positivity))
      (mul_nonneg (pow_nonneg hCmax_nn _) (Real.rpow_nonneg hr_pos.le _))
  have hr_comb : a1 * a2 * a3 =
      rR ^ ((D : ℝ) * (p.δ + p.ε) + (k : ℝ) * p.ε + extra_rpow +
        ((k + 1 : ℕ) : ℝ) * (D : ℝ) * (p.δ + p.ε) + ∑ v : Fin (k + 1), E v) := by
    dsimp only [a1, a2, a3]
    rw [← Real.rpow_add hr_pos, ← Real.rpow_add hr_pos]
  calc
    a1 * ∑ V ∈ S,
          ∏ v : Fin (k + 1), vertWeight α p.β (p.ℓ m) (DyadicParams.r m / (2 * p.N)) j_star u? v (V v)
        ≤ a1 * ((2 : ℝ) ^ k * ((2 * (((k + 1) * p.R m : ℕ) : ℝ) + 1) ^ D) ^ (k + 1) *
              ∏ v : Fin (k + 1), (vertConstMax p * rR ^ (E v))) :=
          mul_le_mul_of_nonneg_left hS_le (Real.rpow_nonneg hr_pos.le _)
    _ ≤ a1 * ((2 : ℝ) ^ k * (((K_R_const p) ^ D) ^ (k + 1) * a2) * ((vertConstMax p) ^ (k + 1) * a3)) :=
          mul_le_mul_of_nonneg_left hmid (Real.rpow_nonneg hr_pos.le _)
    _ = (2 : ℝ) ^ k * ((K_R_const p) ^ D) ^ (k + 1) * (vertConstMax p) ^ (k + 1) * (a1 * a2 * a3) := by ring
    _ ≤ (2 : ℝ) ^ k * ((K_R_const p) ^ D) ^ (k + 1) * (vertConstMax p) ^ (k + 1) * rR ^ (-(1 : ℝ)) := by
          rw [hr_comb]
          exact mul_le_mul_of_nonneg_left (Real.rpow_le_rpow_of_exponent_le hr_ge hexp_le) (by positivity)

private lemma chain_moment_bound_fixed_k
    {D q : ℕ} (hD : 0 < D) (hq : 2 ≤ q)
    {α J Δ : ℝ} (hα : 2 * (D : ℝ) + 2 < α) (hJ : 0 < J) (hΔ : 0 < Δ)
    (p : DyadicParams D α J Δ)
    (k : ℕ) (hk1 : 1 ≤ k) (hkN : k < p.N) :
    ∃ C_k : ℝ, 0 ≤ C_k ∧
      ∀ (L : ℕ) (hL : 0 < L)
        (h h' : Finset (Site D L) → Operator D L q)
        (hh_sa : ∀ X, IsSelfAdjoint (h X))
        (hh_norm : ∀ X, ‖h X‖ ≤ J * (1 + (diameter X : ℝ)) ^ (-α))
        (hh'_norm : ∀ X, ‖h' X‖ ≤ J * (1 + (diameter X : ℝ)) ^ (-α))
        (m : ℕ) (hm : p.m₀ ≤ m) (x : Site D L),
        ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)),
          ∑ f : Fin k → Finset (Site D L),
            (if x ∈ chainSupport (p.R m) Z (List.ofFn f) ∧
                ¬ chainSupport (p.R m) Z (List.ofFn f) ⊆ ballSet Z (DyadicParams.r m) then
              ((chainSupport (p.R m) Z (List.ofFn f)).card : ℝ) *
                (1 + (diameter (chainSupport (p.R m) Z (List.ofFn f)) : ℝ)) ^ p.β *
                ‖∫ t in Set.Icc (-p.T m) (p.T m), (filterW Δ t : ℂ) •
                  (chainOp h (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m) (p.R m) (List.ofFn f) t Z (h' Z) -
                   chainOp h (ballSet Z (DyadicParams.r m)) (p.ℓ m) (p.R m) (List.ofFn f) t Z (h' Z))‖
            else 0) ≤
        C_k * (DyadicParams.r m : ℝ) ^ (-(1 : ℝ)) := by
  let K_R : ℝ := K_R_const p
  have hK_R_nn : 0 ≤ K_R := K_R_const_nonneg p
  let C_card : ℝ := 2 * (p.N : ℝ) * K_R ^ D
  have hC_card_nn : 0 ≤ C_card := by positivity
  let C_pre : ℝ := C_card * (2 * p.W_L1 * (2 : ℝ) ^ k * J ^ (k + 1))
  have hW_nn : 0 ≤ p.W_L1 := p.hW_L1_nn
  have hC_pre_nn : 0 ≤ C_pre := by positivity
  let C_tree : ℝ := (2 : ℝ) ^ k * (K_R ^ D) ^ (k + 1) * (vertConstMax p) ^ (k + 1)
  have hCmax_nn : 0 ≤ vertConstMax p := vertConstMax_nonneg p
  have hC_tree_nn : 0 ≤ C_tree := by positivity
  let C_k : ℝ := ((treeIndices k).card : ℝ) * C_pre * (K_R ^ p.β + ((k + 1 : ℕ) : ℝ)) * C_tree
  refine ⟨C_k, by positivity, ?_⟩
  intro L hL h h' hh_sa hh_norm hh'_norm m hm x
  have hβ_eq : p.β = 1 / 2 := p.hβ_eq
  have hβ0 : 0 < p.β := by rw [hβ_eq]; norm_num
  have hβ1 : p.β ≤ 1 := by rw [hβ_eq]; norm_num
  have hr_pos : (0 : ℝ) < (DyadicParams.r m : ℝ) := DyadicParams.r_pos m
  have hr_ge : (1 : ℝ) ≤ (DyadicParams.r m : ℝ) := DyadicParams.r_ge_one m
  set r : ℕ := DyadicParams.r m
  set ℓ : ℕ := p.ℓ m
  set T : ℝ := p.T m
  set R : ℕ := p.R m
  set R_tree : ℕ := (k + 1) * R
  set q_cut : ℕ := r / (2 * p.N)
  -- Equivalence between `(Z, f)` and `V : Fin (k + 1) → Finset (Site D L)`
  let eCons : Finset (Site D L) × (Fin k → Finset (Site D L)) ≃
      (Fin (k + 1) → Finset (Site D L)) :=
    { toFun := fun Zf => Fin.cons Zf.1 Zf.2
      invFun := fun V => (V 0, fun i => V i.succ)
      left_inv := fun Zf => Prod.ext rfl (funext fun _ => rfl)
      right_inv := fun V => by funext v; refine Fin.cases rfl (fun _ => rfl) v }
  let term : Finset (Site D L) → (Fin k → Finset (Site D L)) → ℝ := fun Z f =>
    if x ∈ chainSupport R Z (List.ofFn f) ∧ ¬ chainSupport R Z (List.ofFn f) ⊆ ballSet Z r then
      ((chainSupport R Z (List.ofFn f)).card : ℝ) *
        (1 + (diameter (chainSupport R Z (List.ofFn f)) : ℝ)) ^ p.β *
        ‖∫ t in Set.Icc (-T) T, (filterW Δ t : ℂ) •
          (chainOp h (ballSet Z (2 * r)) ℓ R (List.ofFn f) t Z (h' Z) -
           chainOp h (ballSet Z r) ℓ R (List.ofFn f) t Z (h' Z))‖
    else 0
  have hterm_nn : ∀ Z f, 0 ≤ term Z f := by
    intro Z f; dsimp only [term]; split_ifs <;> positivity
  let Good : Finset (Fin (k + 1) → Finset (Site D L)) :=
    Finset.univ.filter fun V =>
      V 0 ∈ twoBodyBonds (Finset.univ : Finset (Site D L)) ∧
      x ∈ chainSupport R (V 0) (List.ofFn fun i : Fin k => V i.succ) ∧
      ¬ chainSupport R (V 0) (List.ofFn fun i : Fin k => V i.succ) ⊆ ballSet (V 0) r ∧
      chainValid (ballSet (V 0) (2 * r)) ℓ R (V 0) (List.ofFn fun i : Fin k => V i.succ)
  -- Rewrite the double sum as a sum over `Good`
  have hsum_eq_good :
      ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)), ∑ f : Fin k → Finset (Site D L), term Z f =
      ∑ V ∈ Good, term (V 0) (fun i => V i.succ) := by
    have h1 : ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)), ∑ f : Fin k → Finset (Site D L), term Z f =
        ∑ Z : Finset (Site D L), ∑ f : Fin k → Finset (Site D L),
          (if Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)) then term Z f else 0) := by
      have h0 : ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)), ∑ f : Fin k → Finset (Site D L), term Z f =
          ∑ Z : Finset (Site D L),
            if Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)) then
              ∑ f : Fin k → Finset (Site D L), term Z f
            else 0 := by
        rw [← Finset.sum_filter]
        congr 1
        ext Z; simp
      rw [h0]
      refine Finset.sum_congr rfl fun Z _ => ?_
      by_cases hZ : Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)) <;> simp [hZ]
    rw [h1, ← Fintype.sum_prod_type', ← Equiv.sum_comp eCons.symm]
    have h2 : ∑ V ∈ Good, term (V 0) (fun i => V i.succ) =
        ∑ V ∈ Good, (if (eCons.symm V).1 ∈ twoBodyBonds (Finset.univ : Finset (Site D L)) then
          term (eCons.symm V).1 (eCons.symm V).2 else 0) := by
      refine Finset.sum_congr rfl fun V hV => ?_
      have hZ : V 0 ∈ twoBodyBonds (Finset.univ : Finset (Site D L)) :=
        (Finset.mem_filter.mp hV).2.1
      simp [eCons, hZ]
    rw [h2]
    symm
    refine Finset.sum_subset (Finset.subset_univ Good) fun V _ hVnot => ?_
    simp only [eCons, Equiv.coe_fn_symm_mk]
    by_cases hZ : V 0 ∈ twoBodyBonds (Finset.univ : Finset (Site D L))
    · simp only [hZ, ↓reduceIte]
      by_cases hxnot : x ∈ chainSupport R (V 0) (List.ofFn fun i : Fin k => V i.succ) ∧
          ¬ chainSupport R (V 0) (List.ofFn fun i : Fin k => V i.succ) ⊆ ballSet (V 0) r
      · have hnv2 : ¬ chainValid (ballSet (V 0) (2 * r)) ℓ R (V 0) (List.ofFn fun i : Fin k => V i.succ) := by
          intro hv2
          apply hVnot
          simp only [Good, Finset.mem_filter, Finset.mem_univ, true_and]
          exact ⟨hZ, hxnot.1, hxnot.2, hv2⟩
        have hsubB : ballSet (V 0) r ⊆ ballSet (V 0) (2 * r) :=
          ballSet_mono Finset.Subset.rfl (by omega)
        have hnv1 : ¬ chainValid (ballSet (V 0) r) ℓ R (V 0) (List.ofFn fun i : Fin k => V i.succ) :=
          fun hv1 => hnv2 (chainValid_mono hsubB ℓ R _ _ hv1)
        have hzero : ∀ t : ℝ,
            chainOp h (ballSet (V 0) (2 * r)) ℓ R (List.ofFn fun i : Fin k => V i.succ) t (V 0) (h' (V 0)) -
            chainOp h (ballSet (V 0) r) ℓ R (List.ofFn fun i : Fin k => V i.succ) t (V 0) (h' (V 0)) = 0 := by
          intro t
          rw [chainOp_eq_zero_of_not_valid h (ballSet (V 0) (2 * r)) ℓ R _ t (V 0) (h' (V 0)) hnv2,
              chainOp_eq_zero_of_not_valid h (ballSet (V 0) r) ℓ R _ t (V 0) (h' (V 0)) hnv1, sub_zero]
        dsimp only [term]
        simp [hxnot, hzero]
      · dsimp only [term]; simp [hxnot]
    · simp [hZ]
  rw [hsum_eq_good]
  -- Define covering subsets indexed by `(j_star, p_tree, q_root) ∈ treeIndices k`
  let TreeSet : Fin k × ((Fin k → Fin (k + 1)) × Fin (k + 1)) →
      Finset (Fin (k + 1) → Finset (Site D L)) := fun idx =>
    Finset.univ.filter fun V =>
      (∃ a ∈ V idx.2.2, latticeDistance x a ≤ R_tree) ∧
      (∀ i : Fin k, SetsWithinDist R_tree (V i.succ) (V (idx.2.1 i)))
  let GoodSub : Fin k × ((Fin k → Fin (k + 1)) × Fin (k + 1)) →
      Finset (Fin (k + 1) → Finset (Site D L)) := fun idx =>
    Good.filter fun V => V ∈ TreeSet idx ∧ ∀ v : Fin (k + 1), vertCond ℓ q_cut idx.1 v (V v)
  have hcover : Good ⊆ (treeIndices k).biUnion GoodSub := by
    intro V hV
    simp only [Good, Finset.mem_filter, Finset.mem_univ, true_and] at hV
    rcases hV with ⟨hZ, hx, hnot, hv⟩
    let f : Fin k → Finset (Site D L) := fun i => V i.succ
    have hR_half : ((List.ofFn f).length + 1) * R ≤ r / 2 := by
      rw [List.length_ofFn]
      have hsc := p.hscale_R_half m hm
      have hle : k + 1 ≤ 2 * (p.N + 1) := by omega
      exact le_trans (Nat.mul_le_mul_right R hle) hsc
    have hN_le : (List.ofFn f).length ≤ p.N := by rw [List.length_ofFn]; omega
    obtain ⟨iL, hiL⟩ := chainValid_escape_exists_long hv hnot hR_half hN_le
    let j_star : Fin k := ⟨iL.val, by simpa using iL.isLt⟩
    have hj_long : q_cut < diameter (V j_star.succ) := by
      have hget : (List.ofFn f).get iL = f j_star := by
        simp [j_star]
      rw [hget] at hiL
      exact hiL
    obtain ⟨p_tree, q_root, hp_le, hq_near, htree_dist⟩ := chainValid_extract_tree hv hx
    have hcons : Fin.cons (V 0) f = V := by
      funext v; refine Fin.cases rfl (fun _ => rfl) v
    rw [hcons] at hq_near htree_dist
    rw [Finset.mem_biUnion]
    refine ⟨(j_star, (p_tree, q_root)), ?_, ?_⟩
    · simp only [treeIndices, validParents, Finset.mem_product, Finset.mem_filter, Finset.mem_univ, true_and]
      exact ⟨hp_le, trivial⟩
    · simp only [GoodSub, Finset.mem_filter]
      refine ⟨?_, ?_, ?_⟩
      · simp only [Good, Finset.mem_filter, Finset.mem_univ, true_and]
        exact ⟨hZ, hx, hnot, hv⟩
      · simp only [TreeSet, Finset.mem_filter, Finset.mem_univ, true_and]
        exact ⟨hq_near, htree_dist⟩
      · intro v
        refine Fin.cases ?_ ?_ v
        · simp only [vertCond, ↓reduceIte]
          simp only [twoBodyBonds, Finset.mem_filter, Finset.mem_univ, true_and] at hZ
          exact hZ.2.2
        · intro i
          have hmem : f i ∈ List.ofFn f := List.mem_ofFn.mpr ⟨i, rfl⟩
          have hlb := chainValid_mem_longBonds (List.ofFn f) (V 0) hv (f i) hmem
          simp only [longBonds, twoBodyBonds, Finset.mem_filter, Finset.mem_univ, true_and] at hlb
          simp only [vertCond, Fin.succ_ne_zero, ↓reduceIte]
          split_ifs with hij
          · have : i = j_star := Fin.succ_injective _ hij
            subst this
            exact ⟨hlb.1.2.2, hj_long⟩
          · exact ⟨hlb.1.2.2, hlb.2⟩
  -- Pointwise upper bound on `term (V 0) (fun i => V i.succ)` for `V ∈ GoodSub idx`
  have hpointwise : ∀ idx ∈ treeIndices k, ∀ V ∈ GoodSub idx,
      term (V 0) (fun i => V i.succ) ≤
        C_pre * (r : ℝ) ^ ((D : ℝ) * (p.δ + p.ε) + (k : ℝ) * p.ε) *
          (K_R ^ p.β * (r : ℝ) ^ (p.β * (p.δ + p.ε)) *
            (∏ v : Fin (k + 1), vertWeight α p.β ℓ q_cut idx.1 none v (V v)) +
           ∑ u : Fin (k + 1),
            ∏ v : Fin (k + 1), vertWeight α p.β ℓ q_cut idx.1 (some u) v (V v)) := by
    intro idx _ V hV
    simp only [GoodSub, Good, Finset.mem_filter, Finset.mem_univ, true_and] at hV
    rcases hV with ⟨⟨hZ, hx, hnot, hv⟩, _, hcond⟩
    let Z := V 0
    let f : Fin k → Finset (Site D L) := fun i => V i.succ
    let Y := chainSupport R Z (List.ofFn f)
    have hZ_card : Z.card ≤ 2 := by
      simp only [twoBodyBonds, Finset.mem_filter, Finset.mem_univ, true_and] at hZ
      exact hZ.2.2
    have hws_card : ∀ W ∈ List.ofFn f, W.card ≤ 2 := by
      intro W hW
      have hlb := chainValid_mem_longBonds (List.ofFn f) Z hv W hW
      simp only [longBonds, twoBodyBonds, Finset.mem_filter, Finset.mem_univ, true_and] at hlb
      exact hlb.1.2.2
    -- 1. Cardinality bound
    have hY_card : (Y.card : ℝ) ≤ C_card * (r : ℝ) ^ ((D : ℝ) * (p.δ + p.ε)) := by
      have hc1 := chainSupport_card_le R hZ_card hws_card
      rw [List.length_ofFn] at hc1
      have hc1r : (Y.card : ℝ) ≤ 2 * ((k + 1 : ℕ) : ℝ) * (2 * (R_tree : ℝ) + 1) ^ D := by
        exact_mod_cast hc1
      have hkN_r : ((k + 1 : ℕ) : ℝ) ≤ (p.N : ℝ) := by exact_mod_cast (show k + 1 ≤ p.N by omega)
      have hR_le : (2 * (R_tree : ℝ) + 1) ≤ K_R * (r : ℝ) ^ (p.δ + p.ε) :=
        two_mul_R_tree_add_one_le p hkN hm
      have hR_pow : (2 * (R_tree : ℝ) + 1) ^ D ≤ K_R ^ D * (r : ℝ) ^ ((D : ℝ) * (p.δ + p.ε)) := by
        calc
          (2 * (R_tree : ℝ) + 1) ^ D
              ≤ (K_R * (r : ℝ) ^ (p.δ + p.ε)) ^ D := pow_le_pow_left₀ (by positivity) hR_le D
          _ = K_R ^ D * ((r : ℝ) ^ (p.δ + p.ε)) ^ D := mul_pow _ _ _
          _ = K_R ^ D * (r : ℝ) ^ ((D : ℝ) * (p.δ + p.ε)) := by
                rw [← Real.rpow_natCast ((r : ℝ) ^ (p.δ + p.ε)) D, ← Real.rpow_mul hr_pos.le]
                congr 2; ring
      calc
        (Y.card : ℝ) ≤ 2 * ((k + 1 : ℕ) : ℝ) * (2 * (R_tree : ℝ) + 1) ^ D := hc1r
        _ ≤ 2 * (p.N : ℝ) * (K_R ^ D * (r : ℝ) ^ ((D : ℝ) * (p.δ + p.ε))) := by gcongr
        _ = C_card * (r : ℝ) ^ ((D : ℝ) * (p.δ + p.ε)) := by dsimp only [C_card]; ring
    -- 2. Diameter bound
    have hY_diam : (1 + (diameter Y : ℝ)) ^ p.β ≤
        K_R ^ p.β * (r : ℝ) ^ (p.β * (p.δ + p.ε)) +
          ∑ u : Fin (k + 1), (1 + (diameter (V u) : ℝ)) ^ p.β := by
      have hd1 : diameter Y ≤ diameter Z + ∑ i : Fin k, diameter (f i) + 2 * (k + 1) * R := by
        have h0 := chainSupport_diam_le hv
        rwa [List.length_ofFn, sum_map_ofFn] at h0
      have hd_sum : diameter Z + ∑ i : Fin k, diameter (f i) = ∑ u : Fin (k + 1), diameter (V u) :=
        (Fin.sum_univ_succ (fun u => diameter (V u))).symm
      have hd2 : (1 + (diameter Y : ℝ)) ≤
          (2 * (R_tree : ℝ) + 1) + ∑ u : Fin (k + 1), (diameter (V u) : ℝ) := by
        have hnat : 1 + diameter Y ≤ (2 * R_tree + 1) + ∑ u : Fin (k + 1), diameter (V u) := by
          have : 2 * (k + 1) * R = 2 * R_tree := by dsimp only [R_tree]; ring
          omega
        exact_mod_cast hnat
      have hR_le : (2 * (R_tree : ℝ) + 1) ≤ K_R * (r : ℝ) ^ (p.δ + p.ε) :=
        two_mul_R_tree_add_one_le p hkN hm
      calc
        (1 + (diameter Y : ℝ)) ^ p.β
            ≤ ((2 * (R_tree : ℝ) + 1) + ∑ u : Fin (k + 1), (diameter (V u) : ℝ)) ^ p.β :=
              Real.rpow_le_rpow (by positivity) hd2 hβ0.le
        _ ≤ (2 * (R_tree : ℝ) + 1) ^ p.β + (∑ u : Fin (k + 1), (diameter (V u) : ℝ)) ^ p.β :=
              rpow_add_le_add_rpow (by positivity)
                (Finset.sum_nonneg fun _ _ => Nat.cast_nonneg _) hβ0 hβ1
        _ ≤ (K_R * (r : ℝ) ^ (p.δ + p.ε)) ^ p.β +
              ∑ u : Fin (k + 1), (diameter (V u) : ℝ) ^ p.β := by
              refine add_le_add (Real.rpow_le_rpow (by positivity) hR_le hβ0.le) ?_
              exact rpow_sum_le_sum_rpow Finset.univ _ (fun _ _ => Nat.cast_nonneg _) hβ0 hβ1
        _ ≤ K_R ^ p.β * (r : ℝ) ^ (p.β * (p.δ + p.ε)) +
              ∑ u : Fin (k + 1), (1 + (diameter (V u) : ℝ)) ^ p.β := by
              refine add_le_add ?_ (Finset.sum_le_sum fun u _ =>
                Real.rpow_le_rpow (Nat.cast_nonneg _) (by linarith) hβ0.le)
              rw [Real.mul_rpow hK_R_nn (Real.rpow_nonneg hr_pos.le _),
                ← Real.rpow_mul hr_pos.le, mul_comm p.β]
    -- 3. Integral norm bound
    have hint_le : ‖∫ t in Set.Icc (-T) T, (filterW Δ t : ℂ) •
        (chainOp h (ballSet Z (2 * r)) ℓ R (List.ofFn f) t Z (h' Z) -
         chainOp h (ballSet Z r) ℓ R (List.ofFn f) t Z (h' Z))‖ ≤
        (2 * p.W_L1 * (2 : ℝ) ^ k * J ^ (k + 1)) * (r : ℝ) ^ ((k : ℝ) * p.ε) *
          ∏ v : Fin (k + 1), (1 + (diameter (V v) : ℝ)) ^ (-α) := by
      have h1 := norm_integral_filterW_chainOp_diff_le hΔ (h' := h') hh_sa (B₁ := ballSet Z r)
        (B₂ := ballSet Z (2 * r)) (ℓ := ℓ) (R := R) (p.T_pos m).le Z f
      rw [← p.hW_L1_eq] at h1
      have hprod_le : (∏ i : Fin k, ‖h (f i)‖) * ‖h' Z‖ ≤
          J ^ (k + 1) * ∏ v : Fin (k + 1), (1 + (diameter (V v) : ℝ)) ^ (-α) := by
        have h1f : ∏ i : Fin k, ‖h (f i)‖ ≤
            ∏ i : Fin k, (J * (1 + (diameter (f i) : ℝ)) ^ (-α)) := by
          gcongr with i
          exact hh_norm (f i)
        have h2z := hh'_norm Z
        calc
          (∏ i : Fin k, ‖h (f i)‖) * ‖h' Z‖
              ≤ (∏ i : Fin k, (J * (1 + (diameter (f i) : ℝ)) ^ (-α))) *
                  (J * (1 + (diameter Z : ℝ)) ^ (-α)) :=
                mul_le_mul h1f h2z (norm_nonneg _)
                  (Finset.prod_nonneg fun _ _ => by positivity)
          _ = (J * (1 + (diameter (V 0) : ℝ)) ^ (-α)) *
                ∏ i : Fin k, (J * (1 + (diameter (V i.succ) : ℝ)) ^ (-α)) := by
                rw [mul_comm]
          _ = ∏ v : Fin (k + 1), (J * (1 + (diameter (V v) : ℝ)) ^ (-α)) :=
                (Fin.prod_univ_succ fun v => J * (1 + (diameter (V v) : ℝ)) ^ (-α)).symm
          _ = J ^ (k + 1) * ∏ v : Fin (k + 1), (1 + (diameter (V v) : ℝ)) ^ (-α) := by
                rw [Finset.prod_mul_distrib, Finset.prod_const, Finset.card_univ, Fintype.card_fin]
      have hTk : (2 * T) ^ k = (2 : ℝ) ^ k * (r : ℝ) ^ ((k : ℝ) * p.ε) := by
        rw [mul_pow]
        congr 1
        dsimp only [T]
        rw [p.T_eq_r_rpow m, ← Real.rpow_natCast ((r : ℝ) ^ p.ε) k, ← Real.rpow_mul hr_pos.le, mul_comm]
      calc
        ‖∫ t in Set.Icc (-T) T, (filterW Δ t : ℂ) •
            (chainOp h (ballSet Z (2 * r)) ℓ R (List.ofFn f) t Z (h' Z) -
             chainOp h (ballSet Z r) ℓ R (List.ofFn f) t Z (h' Z))‖
            ≤ 2 * p.W_L1 * (2 * T) ^ k * ((∏ i : Fin k, ‖h (f i)‖) * ‖h' Z‖) := by
              simpa [mul_assoc] using h1
        _ ≤ 2 * p.W_L1 * ((2 : ℝ) ^ k * (r : ℝ) ^ ((k : ℝ) * p.ε)) *
              (J ^ (k + 1) * ∏ v : Fin (k + 1), (1 + (diameter (V v) : ℝ)) ^ (-α)) := by
              rw [hTk]; gcongr
        _ = (2 * p.W_L1 * (2 : ℝ) ^ k * J ^ (k + 1)) * (r : ℝ) ^ ((k : ℝ) * p.ε) *
              ∏ v : Fin (k + 1), (1 + (diameter (V v) : ℝ)) ^ (-α) := by ring
    -- 4. Identify products with `vertWeight` using `hcond`
    have hprod_none : ∏ v : Fin (k + 1), (1 + (diameter (V v) : ℝ)) ^ (-α) =
        ∏ v : Fin (k + 1), vertWeight α p.β ℓ q_cut idx.1 none v (V v) := by
      refine Finset.prod_congr rfl fun v _ => ?_
      simp [vertWeight, hcond v]
    have hprod_some : ∀ u : Fin (k + 1),
        (1 + (diameter (V u) : ℝ)) ^ p.β *
          (∏ v : Fin (k + 1), (1 + (diameter (V v) : ℝ)) ^ (-α)) =
        ∏ v : Fin (k + 1), vertWeight α p.β ℓ q_cut idx.1 (some u) v (V v) := by
      intro u
      rw [mul_prod_rpow_shift α p.β u]
      refine Finset.prod_congr rfl fun v _ => ?_
      have heq_opt : (some u = some v) ↔ (v = u) := by
        constructor <;> intro h <;> simp_all
      simp [vertWeight, hcond v, heq_opt]
    -- 5. Combine all 3 factors
    dsimp only [term]
    rw [ite_eq_left_iff.mpr (fun h => absurd ⟨hx, hnot⟩ h)]
    have h12 : (Y.card : ℝ) * (1 + (diameter Y : ℝ)) ^ p.β *
        ‖∫ t in Set.Icc (-T) T, (filterW Δ t : ℂ) •
          (chainOp h (ballSet Z (2 * r)) ℓ R (List.ofFn f) t Z (h' Z) -
           chainOp h (ballSet Z r) ℓ R (List.ofFn f) t Z (h' Z))‖ ≤
        (C_card * (r : ℝ) ^ ((D : ℝ) * (p.δ + p.ε))) *
        (K_R ^ p.β * (r : ℝ) ^ (p.β * (p.δ + p.ε)) +
          ∑ u : Fin (k + 1), (1 + (diameter (V u) : ℝ)) ^ p.β) *
        ((2 * p.W_L1 * (2 : ℝ) ^ k * J ^ (k + 1)) * (r : ℝ) ^ ((k : ℝ) * p.ε) *
          ∏ v : Fin (k + 1), (1 + (diameter (V v) : ℝ)) ^ (-α)) := by
      gcongr
    have hr_mul : (r : ℝ) ^ ((D : ℝ) * (p.δ + p.ε)) * (r : ℝ) ^ ((k : ℝ) * p.ε) =
        (r : ℝ) ^ ((D : ℝ) * (p.δ + p.ε) + (k : ℝ) * p.ε) :=
      (Real.rpow_add hr_pos _ _).symm
    have halg :
        (C_card * (r : ℝ) ^ ((D : ℝ) * (p.δ + p.ε))) *
        (K_R ^ p.β * (r : ℝ) ^ (p.β * (p.δ + p.ε)) +
          ∑ u : Fin (k + 1), (1 + (diameter (V u) : ℝ)) ^ p.β) *
        ((2 * p.W_L1 * (2 : ℝ) ^ k * J ^ (k + 1)) * (r : ℝ) ^ ((k : ℝ) * p.ε) *
          ∏ v : Fin (k + 1), (1 + (diameter (V v) : ℝ)) ^ (-α)) =
        C_pre * (r : ℝ) ^ ((D : ℝ) * (p.δ + p.ε) + (k : ℝ) * p.ε) *
          (K_R ^ p.β * (r : ℝ) ^ (p.β * (p.δ + p.ε)) *
            (∏ v : Fin (k + 1), vertWeight α p.β ℓ q_cut idx.1 none v (V v)) +
           ∑ u : Fin (k + 1),
            ∏ v : Fin (k + 1), vertWeight α p.β ℓ q_cut idx.1 (some u) v (V v)) := by
      have hdist : (K_R ^ p.β * (r : ℝ) ^ (p.β * (p.δ + p.ε)) +
            ∑ u : Fin (k + 1), (1 + (diameter (V u) : ℝ)) ^ p.β) *
            (∏ v : Fin (k + 1), (1 + (diameter (V v) : ℝ)) ^ (-α)) =
          K_R ^ p.β * (r : ℝ) ^ (p.β * (p.δ + p.ε)) *
            (∏ v : Fin (k + 1), vertWeight α p.β ℓ q_cut idx.1 none v (V v)) +
          ∑ u : Fin (k + 1),
            ∏ v : Fin (k + 1), vertWeight α p.β ℓ q_cut idx.1 (some u) v (V v) := by
        rw [add_mul, Finset.sum_mul]
        refine congrArg₂ (· + ·) ?_ (Finset.sum_congr rfl fun u _ => hprod_some u)
        rw [hprod_none]
      calc
        (C_card * (r : ℝ) ^ ((D : ℝ) * (p.δ + p.ε))) *
            (K_R ^ p.β * (r : ℝ) ^ (p.β * (p.δ + p.ε)) +
              ∑ u : Fin (k + 1), (1 + (diameter (V u) : ℝ)) ^ p.β) *
            ((2 * p.W_L1 * (2 : ℝ) ^ k * J ^ (k + 1)) * (r : ℝ) ^ ((k : ℝ) * p.ε) *
              ∏ v : Fin (k + 1), (1 + (diameter (V v) : ℝ)) ^ (-α))
            = C_pre * ((r : ℝ) ^ ((D : ℝ) * (p.δ + p.ε)) * (r : ℝ) ^ ((k : ℝ) * p.ε)) *
                ((K_R ^ p.β * (r : ℝ) ^ (p.β * (p.δ + p.ε)) +
                  ∑ u : Fin (k + 1), (1 + (diameter (V u) : ℝ)) ^ p.β) *
                  (∏ v : Fin (k + 1), (1 + (diameter (V v) : ℝ)) ^ (-α))) := by
              dsimp only [C_pre]; ring
        _ = C_pre * (r : ℝ) ^ ((D : ℝ) * (p.δ + p.ε) + (k : ℝ) * p.ε) *
              (K_R ^ p.β * (r : ℝ) ^ (p.β * (p.δ + p.ε)) *
                (∏ v : Fin (k + 1), vertWeight α p.β ℓ q_cut idx.1 none v (V v)) +
               ∑ u : Fin (k + 1),
                ∏ v : Fin (k + 1), vertWeight α p.β ℓ q_cut idx.1 (some u) v (V v)) := by
              rw [hr_mul, hdist]
    exact le_trans h12 halg.le
  -- Bound each `idx ∈ treeIndices k` via `single_tree_sum_bound`
  have hidx_bound : ∀ idx ∈ treeIndices k,
      ∑ V ∈ GoodSub idx, term (V 0) (fun i => V i.succ) ≤
        C_pre * (K_R ^ p.β + ((k + 1 : ℕ) : ℝ)) * C_tree * (r : ℝ) ^ (-(1 : ℝ)) := by
    intro idx hidx
    have hp_le : ∀ i : Fin k, (idx.2.1 i).val ≤ i.val := by
      simp only [treeIndices, validParents, Finset.mem_product, Finset.mem_filter,
        Finset.mem_univ, true_and] at hidx
      exact hidx.1
    have hGoodSub_tree : ∀ V ∈ GoodSub idx,
        (∃ a ∈ V idx.2.2, latticeDistance x a ≤ (k + 1) * p.R m) ∧
        (∀ i : Fin k, SetsWithinDist ((k + 1) * p.R m) (V i.succ) (V (idx.2.1 i))) := by
      intro V hV
      have hT : V ∈ TreeSet idx := (Finset.mem_filter.mp hV).2.1
      exact (Finset.mem_filter.mp hT).2
    have hnone_le :
        (r : ℝ) ^ ((D : ℝ) * (p.δ + p.ε) + (k : ℝ) * p.ε) *
          (K_R ^ p.β * (r : ℝ) ^ (p.β * (p.δ + p.ε)) *
            ∑ V ∈ GoodSub idx, ∏ v : Fin (k + 1), vertWeight α p.β ℓ q_cut idx.1 none v (V v)) ≤
        K_R ^ p.β * C_tree * (r : ℝ) ^ (-(1 : ℝ)) := by
      have hex : p.β * (p.δ + p.ε) + ∑ v : Fin (k + 1), vertExpExtra p.β p.δ idx.1 none v ≤
          p.β + p.β * (p.δ + p.ε) := by
        rw [sum_vertExpExtra_none]; linarith
      have hs := single_tree_sum_bound hα p hk1 hkN hm x idx.1 idx.2.1 hp_le idx.2.2
        (GoodSub idx) hGoodSub_tree none (p.β * (p.δ + p.ε)) hex
      have hr_comb : (r : ℝ) ^ ((D : ℝ) * (p.δ + p.ε) + (k : ℝ) * p.ε) * (r : ℝ) ^ (p.β * (p.δ + p.ε)) =
          (r : ℝ) ^ ((D : ℝ) * (p.δ + p.ε) + (k : ℝ) * p.ε + p.β * (p.δ + p.ε)) :=
        (Real.rpow_add hr_pos _ _).symm
      calc
        (r : ℝ) ^ ((D : ℝ) * (p.δ + p.ε) + (k : ℝ) * p.ε) *
            (K_R ^ p.β * (r : ℝ) ^ (p.β * (p.δ + p.ε)) *
              ∑ V ∈ GoodSub idx, ∏ v : Fin (k + 1), vertWeight α p.β ℓ q_cut idx.1 none v (V v))
            = K_R ^ p.β *
                ((r : ℝ) ^ ((D : ℝ) * (p.δ + p.ε) + (k : ℝ) * p.ε + p.β * (p.δ + p.ε)) *
                  ∑ V ∈ GoodSub idx, ∏ v : Fin (k + 1), vertWeight α p.β ℓ q_cut idx.1 none v (V v)) := by
                rw [← hr_comb]; ring
        _ ≤ K_R ^ p.β * (C_tree * (r : ℝ) ^ (-(1 : ℝ))) :=
              mul_le_mul_of_nonneg_left hs (Real.rpow_nonneg hK_R_nn _)
        _ = K_R ^ p.β * C_tree * (r : ℝ) ^ (-(1 : ℝ)) := by ring
    have hsome_le : ∀ u : Fin (k + 1),
        (r : ℝ) ^ ((D : ℝ) * (p.δ + p.ε) + (k : ℝ) * p.ε) *
          (∑ V ∈ GoodSub idx, ∏ v : Fin (k + 1), vertWeight α p.β ℓ q_cut idx.1 (some u) v (V v)) ≤
        C_tree * (r : ℝ) ^ (-(1 : ℝ)) := by
      intro u
      have hex : (0 : ℝ) + ∑ v : Fin (k + 1), vertExpExtra p.β p.δ idx.1 (some u) v ≤
          p.β + p.β * (p.δ + p.ε) := by
        rw [zero_add]
        exact sum_vertExpExtra_some_le hβ0 p.hδ_pos p.hε_pos idx.1 u
      have hs := single_tree_sum_bound hα p hk1 hkN hm x idx.1 idx.2.1 hp_le idx.2.2
        (GoodSub idx) hGoodSub_tree (some u) 0 hex
      simpa only [add_zero] using hs
    calc
      ∑ V ∈ GoodSub idx, term (V 0) (fun i => V i.succ)
          ≤ ∑ V ∈ GoodSub idx,
              C_pre * (r : ℝ) ^ ((D : ℝ) * (p.δ + p.ε) + (k : ℝ) * p.ε) *
                (K_R ^ p.β * (r : ℝ) ^ (p.β * (p.δ + p.ε)) *
                  (∏ v : Fin (k + 1), vertWeight α p.β ℓ q_cut idx.1 none v (V v)) +
                 ∑ u : Fin (k + 1),
                  ∏ v : Fin (k + 1), vertWeight α p.β ℓ q_cut idx.1 (some u) v (V v)) :=
            Finset.sum_le_sum fun V hV => hpointwise idx hidx V hV
      _ = C_pre *
            ((r : ℝ) ^ ((D : ℝ) * (p.δ + p.ε) + (k : ℝ) * p.ε) *
              (K_R ^ p.β * (r : ℝ) ^ (p.β * (p.δ + p.ε)) *
                ∑ V ∈ GoodSub idx, ∏ v : Fin (k + 1), vertWeight α p.β ℓ q_cut idx.1 none v (V v)) +
             ∑ u : Fin (k + 1),
              (r : ℝ) ^ ((D : ℝ) * (p.δ + p.ε) + (k : ℝ) * p.ε) *
                ∑ V ∈ GoodSub idx, ∏ v : Fin (k + 1), vertWeight α p.β ℓ q_cut idx.1 (some u) v (V v)) := by
            rw [← Finset.mul_sum, Finset.sum_add_distrib, ← Finset.mul_sum, Finset.sum_comm,
              mul_assoc, mul_add]
            congr 1; congr 1
            exact Finset.mul_sum _ _ _
      _ ≤ C_pre *
            (K_R ^ p.β * C_tree * (r : ℝ) ^ (-(1 : ℝ)) +
             ∑ _u : Fin (k + 1), C_tree * (r : ℝ) ^ (-(1 : ℝ))) := by
            refine mul_le_mul_of_nonneg_left (add_le_add hnone_le ?_) hC_pre_nn
            exact Finset.sum_le_sum fun u _ => hsome_le u
      _ = C_pre * (K_R ^ p.β + ((k + 1 : ℕ) : ℝ)) * C_tree * (r : ℝ) ^ (-(1 : ℝ)) := by
            rw [Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]; ring
  -- Sum over `idx ∈ treeIndices k`
  calc
    ∑ V ∈ Good, term (V 0) (fun i => V i.succ)
        ≤ ∑ V ∈ (treeIndices k).biUnion GoodSub, term (V 0) (fun i => V i.succ) :=
          Finset.sum_le_sum_of_subset_of_nonneg hcover fun V _ _ => hterm_nn _ _
    _ ≤ ∑ idx ∈ treeIndices k, ∑ V ∈ GoodSub idx, term (V 0) (fun i => V i.succ) :=
          sum_biUnion_le_of_nonneg fun V => hterm_nn _ _
    _ ≤ ∑ _idx ∈ treeIndices k,
          C_pre * (K_R ^ p.β + ((k + 1 : ℕ) : ℝ)) * C_tree * (r : ℝ) ^ (-(1 : ℝ)) :=
          Finset.sum_le_sum fun idx hidx => hidx_bound idx hidx
    _ = C_k * (r : ℝ) ^ (-(1 : ℝ)) := by
          rw [Finset.sum_const, nsmul_eq_mul]; dsimp only [C_k]; ring

/-- Uniform-in-`L` polynomial moment bound for the dyadic localized chain terms `k ∈ [1, N)`. -/
lemma chain_moment_bound
    {D q : ℕ} (hD : 0 < D) (hq : 2 ≤ q)
    {α J Δ : ℝ} (hα : 2 * (D : ℝ) + 2 < α) (hJ : 0 < J) (hΔ : 0 < Δ)
    (p : DyadicParams D α J Δ) :
    ∃ C_chain : ℝ, 0 ≤ C_chain ∧
      ∀ (L : ℕ) (hL : 0 < L)
        (h h' : Finset (Site D L) → Operator D L q)
        (hh_sa : ∀ X, IsSelfAdjoint (h X))
        (hh_norm : ∀ X, ‖h X‖ ≤ J * (1 + (diameter X : ℝ)) ^ (-α))
        (hh'_norm : ∀ X, ‖h' X‖ ≤ J * (1 + (diameter X : ℝ)) ^ (-α))
        (m : ℕ) (hm : p.m₀ ≤ m) (x : Site D L),
        ∑ k ∈ Finset.Ico 1 p.N,
          ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)),
            ∑ f : Fin k → Finset (Site D L),
              (if x ∈ chainSupport (p.R m) Z (List.ofFn f) ∧
                  ¬ chainSupport (p.R m) Z (List.ofFn f) ⊆ ballSet Z (DyadicParams.r m) then
                ((chainSupport (p.R m) Z (List.ofFn f)).card : ℝ) *
                  (1 + (diameter (chainSupport (p.R m) Z (List.ofFn f)) : ℝ)) ^ p.β *
                  ‖∫ t in Set.Icc (-p.T m) (p.T m), (filterW Δ t : ℂ) •
                    (chainOp h (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m) (p.R m) (List.ofFn f) t Z (h' Z) -
                     chainOp h (ballSet Z (DyadicParams.r m)) (p.ℓ m) (p.R m) (List.ofFn f) t Z (h' Z))‖
              else 0) ≤
        C_chain * (DyadicParams.r m : ℝ) ^ (-(1 : ℝ)) := by
  have hex : ∀ k : ℕ, ∃ C_k : ℝ, 0 ≤ C_k ∧
      (1 ≤ k → k < p.N →
        ∀ (L : ℕ) (hL : 0 < L)
          (h h' : Finset (Site D L) → Operator D L q)
          (hh_sa : ∀ X, IsSelfAdjoint (h X))
          (hh_norm : ∀ X, ‖h X‖ ≤ J * (1 + (diameter X : ℝ)) ^ (-α))
          (hh'_norm : ∀ X, ‖h' X‖ ≤ J * (1 + (diameter X : ℝ)) ^ (-α))
          (m : ℕ) (hm : p.m₀ ≤ m) (x : Site D L),
          ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)),
            ∑ f : Fin k → Finset (Site D L),
              (if x ∈ chainSupport (p.R m) Z (List.ofFn f) ∧
                  ¬ chainSupport (p.R m) Z (List.ofFn f) ⊆ ballSet Z (DyadicParams.r m) then
                ((chainSupport (p.R m) Z (List.ofFn f)).card : ℝ) *
                  (1 + (diameter (chainSupport (p.R m) Z (List.ofFn f)) : ℝ)) ^ p.β *
                  ‖∫ t in Set.Icc (-p.T m) (p.T m), (filterW Δ t : ℂ) •
                    (chainOp h (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m) (p.R m) (List.ofFn f) t Z (h' Z) -
                     chainOp h (ballSet Z (DyadicParams.r m)) (p.ℓ m) (p.R m) (List.ofFn f) t Z (h' Z))‖
              else 0) ≤
          C_k * (DyadicParams.r m : ℝ) ^ (-(1 : ℝ))) := by
    intro k
    by_cases hk : 1 ≤ k ∧ k < p.N
    · obtain ⟨C_k, hC_nn, hC_le⟩ := chain_moment_bound_fixed_k hD hq hα hJ hΔ p k hk.1 hk.2
      exact ⟨C_k, hC_nn, fun _ _ => hC_le⟩
    · exact ⟨0, le_rfl, fun h1 h2 => absurd ⟨h1, h2⟩ hk⟩
  choose C_fn hC_nn hC_le using hex
  refine ⟨∑ k ∈ Finset.Ico 1 p.N, C_fn k, Finset.sum_nonneg fun k _ => hC_nn k, ?_⟩
  intro L hL h h' hh_sa hh_norm hh'_norm m hm x
  rw [Finset.sum_mul]
  refine Finset.sum_le_sum fun k hk => ?_
  rw [Finset.mem_Ico] at hk
  exact hC_le k hk.1 hk.2 L hL h h' hh_sa hh_norm hh'_norm m hm x

end MainBound

end

end PC002703.MainChainBound
end Module_MainChainBound

/-! ### Inlined from Main.lean -/
section Module_Main
namespace PC002703.Main

open scoped BigOperators ComplexOrder ContDiff
open PC002703 PC002703.Lattice PC002703.Filter PC002703.CStar
open PC002703.LiebRobinson PC002703.TreeSum PC002703.Duhamel
open PC002703.ScaleParams PC002703.SpectralFlow

noncomputable section

variable {D L q : ℕ}

section IntegralContinuity

lemma isSelfAdjoint_real_smul (r : ℝ) {A : Operator D L q} (hA : IsSelfAdjoint A) :
    IsSelfAdjoint ((r : ℂ) • A) := by
  rw [IsSelfAdjoint, star_smul, Complex.star_def, Complex.conj_ofReal, hA.star_eq]

lemma integrableOn_filterW_smul {Δ : ℝ} (hΔ : 0 < Δ) {A : Set ℝ} (hA : MeasurableSet A)
    {F : ℝ → Operator D L q} (hF_cont : Continuous F) {M : ℝ} (hM : ∀ t ∈ A, ‖F t‖ ≤ M) :
    MeasureTheory.IntegrableOn (fun t : ℝ => (filterW Δ t : ℂ) • F t) A := by
  have hdom : MeasureTheory.IntegrableOn (fun t : ℝ => (max M 0) * |filterW Δ t|) A :=
    ((filterW_integrable hΔ).abs.const_mul (max M 0)).integrableOn
  refine hdom.mono' ?_ ?_
  · have h1 : MeasureTheory.AEStronglyMeasurable (fun t : ℝ => (filterW Δ t : ℂ))
        (MeasureTheory.volume.restrict A) :=
      (Complex.continuous_ofReal.measurable.comp (filterW_measurable hΔ)).aestronglyMeasurable
    exact h1.smul hF_cont.aestronglyMeasurable
  · exact (MeasureTheory.ae_restrict_iff' hA).mpr (Filter.Eventually.of_forall fun t ht => by
      rw [norm_smul, Complex.norm_real, Real.norm_eq_abs, mul_comm]
      exact mul_le_mul_of_nonneg_right (le_trans (hM t ht) (le_max_left _ _)) (abs_nonneg _))

lemma integrableOn_filterW_smul_Icc {Δ : ℝ} (hΔ : 0 < Δ) (T : ℝ)
    {F : ℝ → Operator D L q} (hF_cont : Continuous F) :
    MeasureTheory.IntegrableOn (fun t : ℝ => (filterW Δ t : ℂ) • F t) (Set.Icc (-T) T) := by
  obtain ⟨M, hM⟩ := isCompact_Icc.exists_bound_of_continuousOn hF_cont.continuousOn
  exact integrableOn_filterW_smul hΔ measurableSet_Icc hF_cont hM

lemma continuousOn_setIntegral_filterW {Δ : ℝ} (hΔ : 0 < Δ) {A : Set ℝ} (hA : MeasurableSet A)
    {F : ℝ → ℝ → Operator D L q}
    (hF_cont : ContinuousOn (fun p : ℝ × ℝ => F p.1 p.2) (parameterInterval ×ˢ Set.univ))
    {M : ℝ} (hF_bound : ∀ s ∈ parameterInterval, ∀ t ∈ A, ‖F s t‖ ≤ M) :
    ContinuousOn (fun s : ℝ => ∫ t in A, (filterW Δ t : ℂ) • F s t) parameterInterval := by
  refine MeasureTheory.continuousOn_of_dominated
    (bound := fun t => (max M 0) * |filterW Δ t|) ?_ ?_ ?_ ?_
  · intro s hs
    have h1 : MeasureTheory.AEStronglyMeasurable (fun t : ℝ => (filterW Δ t : ℂ))
        (MeasureTheory.volume.restrict A) :=
      (Complex.continuous_ofReal.measurable.comp (filterW_measurable hΔ)).aestronglyMeasurable
    have h2 : Continuous (fun t : ℝ => F s t) :=
      continuousOn_univ.mp (hF_cont.comp (continuousOn_const.prodMk continuousOn_id)
        (fun t _ => ⟨hs, trivial⟩))
    exact h1.smul h2.aestronglyMeasurable
  · intro s hs
    exact (MeasureTheory.ae_restrict_iff' hA).mpr (Filter.Eventually.of_forall fun t ht => by
      rw [norm_smul, Complex.norm_real, Real.norm_eq_abs, mul_comm]
      exact mul_le_mul_of_nonneg_right (le_trans (hF_bound s hs t ht) (le_max_left _ _)) (abs_nonneg _))
  · exact ((filterW_integrable hΔ).abs.const_mul (max M 0)).integrableOn
  · refine Filter.Eventually.of_forall fun t => ?_
    have hFs : ContinuousOn (fun s : ℝ => F s t) parameterInterval :=
      hF_cont.comp (continuousOn_id.prodMk continuousOn_const) (fun s hs => ⟨hs, trivial⟩)
    exact hFs.const_smul (filterW Δ t : ℂ)

lemma continuous_snd_of_continuousOn_prod {F : ℝ → ℝ → Operator D L q}
    (hF : ContinuousOn (fun p : ℝ × ℝ => F p.1 p.2) (parameterInterval ×ˢ Set.univ))
    {s : ℝ} (hs : s ∈ parameterInterval) :
    Continuous (fun t : ℝ => F s t) :=
  continuousOn_univ.mp (hF.comp (continuousOn_const.prodMk continuousOn_id)
    (fun _ _ => ⟨hs, trivial⟩))

lemma isSelfAdjoint_finsetSum {ι : Type*} (t : Finset ι) (g : ι → Operator D L q)
    (hg : ∀ i ∈ t, IsSelfAdjoint (g i)) : IsSelfAdjoint (∑ i ∈ t, g i) := by
  rw [IsSelfAdjoint, star_sum]
  exact Finset.sum_congr rfl fun i hi => (hg i hi).star_eq

lemma continuousOn_setIntegral_filterW_Icc {Δ : ℝ} (hΔ : 0 < Δ) (T : ℝ)
    {F : ℝ → ℝ → Operator D L q}
    (hF_cont : ContinuousOn (fun p : ℝ × ℝ => F p.1 p.2) (parameterInterval ×ˢ Set.univ)) :
    ContinuousOn (fun s : ℝ => ∫ t in Set.Icc (-T) T, (filterW Δ t : ℂ) • F s t)
      parameterInterval := by
  have hcomp : IsCompact (parameterInterval ×ˢ Set.Icc (-T) T) := isCompact_Icc.prod isCompact_Icc
  have hsub : parameterInterval ×ˢ Set.Icc (-T) T ⊆ parameterInterval ×ˢ Set.univ :=
    Set.prod_mono Set.Subset.rfl (Set.subset_univ _)
  obtain ⟨M, hM⟩ := hcomp.exists_bound_of_continuousOn (hF_cont.mono hsub)
  exact continuousOn_setIntegral_filterW hΔ measurableSet_Icc hF_cont
    (fun s hs t ht => hM (s, t) ⟨hs, ht⟩)

lemma norm_setIntegral_filterW_le {Δ : ℝ} (hΔ : 0 < Δ) {A : Set ℝ} (hA : MeasurableSet A)
    {F : ℝ → Operator D L q} {M : ℝ} (hM : ∀ t ∈ A, ‖F t‖ ≤ M) :
    ‖∫ t in A, (filterW Δ t : ℂ) • F t‖ ≤ (∫ t in A, |filterW Δ t|) * M := by
  have hdom : MeasureTheory.IntegrableOn (fun t : ℝ => |filterW Δ t| * M) A :=
    ((filterW_integrable hΔ).abs.mul_const M).integrableOn
  have hae : ∀ᵐ t ∂(MeasureTheory.volume.restrict A),
      ‖(filterW Δ t : ℂ) • F t‖ ≤ |filterW Δ t| * M :=
    (MeasureTheory.ae_restrict_iff' hA).mpr (Filter.Eventually.of_forall fun t ht => by
      rw [norm_smul, Complex.norm_real, Real.norm_eq_abs]
      exact mul_le_mul_of_nonneg_left (hM t ht) (abs_nonneg _))
  calc
    ‖∫ t in A, (filterW Δ t : ℂ) • F t‖
        ≤ ∫ t in A, |filterW Δ t| * M := MeasureTheory.norm_integral_le_of_norm_le hdom hae
    _ = (∫ t in A, |filterW Δ t|) * M := MeasureTheory.integral_mul_const M _

lemma norm_setIntegral_filterW_le_W_L1 {Δ : ℝ} (hΔ : 0 < Δ) {A : Set ℝ} (hA : MeasurableSet A)
    {F : ℝ → Operator D L q} {M : ℝ} (hM_nn : 0 ≤ M) (hM : ∀ t ∈ A, ‖F t‖ ≤ M) :
    ‖∫ t in A, (filterW Δ t : ℂ) • F t‖ ≤ (∫ t : ℝ, |filterW Δ t|) * M := by
  calc
    ‖∫ t in A, (filterW Δ t : ℂ) • F t‖
        ≤ (∫ t in A, |filterW Δ t|) * M := norm_setIntegral_filterW_le hΔ hA hM
    _ ≤ (∫ t : ℝ, |filterW Δ t|) * M :=
          mul_le_mul_of_nonneg_right
            (MeasureTheory.setIntegral_le_integral (s := A) (filterW_integrable hΔ).abs
              (Filter.Eventually.of_forall fun _ => abs_nonneg _)) hM_nn

lemma measurableSet_tail (T : ℝ) : MeasurableSet {t : ℝ | T < |t|} := by
  have heq : {t : ℝ | T < |t|} = (Set.Icc (-T) T)ᶜ := by
    ext t
    simp only [Set.mem_setOf_eq, Set.mem_compl_iff, Set.mem_Icc, ← abs_le, not_le]
  rw [heq]
  exact measurableSet_Icc.compl

end IntegralContinuity

section TwoBodyHelpers

def hOp (Φ : Interaction D L q) (s : ℝ) (X : Finset (Site D L)) : Operator D L q :=
  embed X (Φ X s)

def hDerivOp (Φ : Interaction D L q) (s : ℝ) (X : Finset (Site D L)) : Operator D L q :=
  embed X (derivWithin (Φ X) parameterInterval s)

def M_L {α J Δ : ℝ} (p : DyadicParams D α J Δ) (L : ℕ) : ℕ :=
  max p.m₀ (D * L + 1)

lemma hOp_isSupportedOn (Φ : Interaction D L q) (s : ℝ) (X : Finset (Site D L)) :
    IsSupportedOn X (hOp Φ s X) :=
  isSupportedOn_embed X _

lemma hDerivOp_isSupportedOn (Φ : Interaction D L q) (s : ℝ) (X : Finset (Site D L)) :
    IsSupportedOn X (hDerivOp Φ s X) :=
  isSupportedOn_embed X _

lemma hOp_continuousOn {α J : ℝ} {Φ : Interaction D L q} (hΦ : TwoBodyPath α J Φ)
    (X : Finset (Site D L)) :
    ContinuousOn (fun s => hOp Φ s X) parameterInterval :=
  (embed_continuous X).comp_continuousOn (hΦ.1 X).continuousOn

lemma hDerivOp_continuousOn {α J : ℝ} {Φ : Interaction D L q} (hΦ : TwoBodyPath α J Φ)
    (X : Finset (Site D L)) :
    ContinuousOn (fun s => hDerivOp Φ s X) parameterInterval := by
  have hcont : ContinuousOn (derivWithin (Φ X) parameterInterval) parameterInterval :=
    (hΦ.1 X).continuousOn_derivWithin (uniqueDiffOn_Icc (by norm_num : (0 : ℝ) < 1)) (by simp)
  exact (embed_continuous X).comp_continuousOn hcont

lemma hOp_isSelfAdjoint {α J : ℝ} {Φ : Interaction D L q} (hΦ : TwoBodyPath α J Φ)
    {s : ℝ} (hs : s ∈ parameterInterval) (X : Finset (Site D L)) :
    IsSelfAdjoint (hOp Φ s X) :=
  embed_isSelfAdjoint (hΦ.2 s hs X).1

lemma hDerivOp_isSelfAdjoint {α J : ℝ} {Φ : Interaction D L q} (hΦ : TwoBodyPath α J Φ)
    {s : ℝ} (hs : s ∈ parameterInterval) (X : Finset (Site D L)) :
    IsSelfAdjoint (hDerivOp Φ s X) := by
  have hdiff : DifferentiableOn ℝ (Φ X) parameterInterval :=
    (hΦ.1 X).differentiableOn (by simp)
  have hd : HasDerivWithinAt (Φ X) (derivWithin (Φ X) parameterInterval s) parameterInterval s :=
    (hdiff s hs).hasDerivWithinAt
  have hstar : HasDerivWithinAt (fun t => star (Φ X t))
      (star (derivWithin (Φ X) parameterInterval s)) parameterInterval s := hd.star
  have heq : ∀ t ∈ parameterInterval, Φ X t = star (Φ X t) :=
    fun t ht => (hΦ.2 t ht X).1.star_eq.symm
  have hstar' : HasDerivWithinAt (Φ X) (star (derivWithin (Φ X) parameterInterval s))
      parameterInterval s := hstar.congr heq (heq s hs)
  have hsa_loc : IsSelfAdjoint (derivWithin (Φ X) parameterInterval s) :=
    (uniqueDiffOn_Icc (by norm_num : (0 : ℝ) < 1) s hs).eq_deriv _ hstar' hd
  exact embed_isSelfAdjoint hsa_loc

lemma hOp_norm_le {α J : ℝ} {Φ : Interaction D L q} (hΦ : TwoBodyPath α J Φ)
    {s : ℝ} (hs : s ∈ parameterInterval) (X : Finset (Site D L)) :
    ‖hOp Φ s X‖ ≤ J * (1 + (diameter X : ℝ)) ^ (-α) :=
  le_trans (norm_embed_le X _) (le_trans (le_max_left _ _) (hΦ.2 s hs X).2.2)

lemma hDerivOp_norm_le {α J : ℝ} {Φ : Interaction D L q} (hΦ : TwoBodyPath α J Φ)
    {s : ℝ} (hs : s ∈ parameterInterval) (X : Finset (Site D L)) :
    ‖hDerivOp Φ s X‖ ≤ J * (1 + (diameter X : ℝ)) ^ (-α) :=
  le_trans (norm_embed_le X _) (le_trans (le_max_right _ _) (hΦ.2 s hs X).2.2)

lemma hamiltonian_eq_ballHam_univ {α J : ℝ} {Φ : Interaction D L q} (hΦ : TwoBodyPath α J Φ)
    {s : ℝ} (hs : s ∈ parameterInterval) :
    hamiltonian Φ s = ballHam (hOp Φ s) Finset.univ := by
  unfold hamiltonian ballHam hOp
  symm
  refine Finset.sum_subset (Finset.subset_univ _) fun X _ hX => ?_
  have hbad : X = ∅ ∨ 2 < X.card := by
    simp only [twoBodyBonds, Finset.mem_filter, Finset.mem_univ, Finset.subset_univ,
      true_and] at hX
    by_cases h0 : X = ∅
    · exact Or.inl h0
    · right
      have h1 : 1 ≤ X.card := Finset.one_le_card.mpr (Finset.nonempty_iff_ne_empty.mpr h0)
      omega
  rw [(hΦ.2 s hs X).2.1 hbad, embed_zero]

lemma hasDerivWithinAt_hamiltonian {α J : ℝ} {Φ : Interaction D L q} (hΦ : TwoBodyPath α J Φ)
    {s : ℝ} (hs : s ∈ parameterInterval) :
    HasDerivWithinAt (hamiltonian Φ)
      (∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)), hDerivOp Φ s Z)
      parameterInterval s := by
  have hterm : ∀ X : Finset (Site D L),
      HasDerivWithinAt (fun t => embed X (Φ X t)) (hDerivOp Φ s X) parameterInterval s := by
    intro X
    have hdiff : DifferentiableOn ℝ (Φ X) parameterInterval := (hΦ.1 X).differentiableOn (by simp)
    have hd : HasDerivWithinAt (Φ X) (derivWithin (Φ X) parameterInterval s) parameterInterval s :=
      (hdiff s hs).hasDerivWithinAt
    have hclm := ((embedCLM (D := D) (L := L) (q := q) X).restrictScalars ℝ).hasFDerivAt (x := Φ X s)
    exact (hclm.comp_hasDerivWithinAt s hd)
  have hsum_gen : ∀ (S : Finset (Finset (Site D L))),
      HasDerivWithinAt (fun t => ∑ X ∈ S, embed X (Φ X t))
        (∑ X ∈ S, hDerivOp Φ s X) parameterInterval s := by
    intro S
    induction S using Finset.induction_on with
    | empty => simpa using hasDerivWithinAt_const s parameterInterval (0 : Operator D L q)
    | @insert X S hX ih =>
      have heq : (fun t => ∑ Y ∈ insert X S, embed Y (Φ Y t)) =
          (fun t => embed X (Φ X t) + ∑ Y ∈ S, embed Y (Φ Y t)) :=
        funext fun t => Finset.sum_insert hX
      rw [heq, Finset.sum_insert hX]
      exact (hterm X).add ih
  have hsum : HasDerivWithinAt (hamiltonian Φ) (∑ X : Finset (Site D L), hDerivOp Φ s X)
      parameterInterval s := hsum_gen Finset.univ
  have hfilt : ∑ X : Finset (Site D L), hDerivOp Φ s X =
      ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)), hDerivOp Φ s Z := by
    symm
    refine Finset.sum_subset (Finset.subset_univ _) fun X _ hX => ?_
    have hbad : X = ∅ ∨ 2 < X.card := by
      simp only [twoBodyBonds, Finset.mem_filter, Finset.mem_univ, Finset.subset_univ,
        true_and] at hX
      by_cases h0 : X = ∅
      · exact Or.inl h0
      · right
        have h1 : 1 ≤ X.card := Finset.one_le_card.mpr (Finset.nonempty_iff_ne_empty.mpr h0)
        omega
    have hzero : derivWithin (Φ X) parameterInterval s = 0 := by
      have hcongr : derivWithin (Φ X) parameterInterval s =
          derivWithin (fun _ : ℝ => (0 : LocalOperator q X)) parameterInterval s :=
        derivWithin_congr (fun t ht => (hΦ.2 t ht X).2.1 hbad) ((hΦ.2 s hs X).2.1 hbad)
      rw [hcongr]
      exact (hasDerivWithinAt_const s parameterInterval (0 : LocalOperator q X)).derivWithin
        (uniqueDiffOn_Icc (by norm_num : (0 : ℝ) < 1) s hs)
    simp [hDerivOp, hzero, embed_zero]
  rwa [hfilt] at hsum

lemma latticeDistance_le_D_mul_L (x y : Site D L) :
    latticeDistance x y ≤ D * L := by
  unfold latticeDistance
  calc
    ∑ i : Fin D, ((x i : ℤ) - (y i : ℤ)).natAbs
        ≤ ∑ _i : Fin D, L := by
          refine Finset.sum_le_sum fun i _ => ?_
          have hx := (x i).isLt
          have hy := (y i).isLt
          omega
    _ = D * L := by simp

lemma ballSet_r_M_L_eq_univ {α J Δ : ℝ} (p : DyadicParams D α J Δ)
    {Z : Finset (Site D L)} (hZ : Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L))) :
    ballSet Z (DyadicParams.r (M_L p L)) = Finset.univ := by
  have h1 : 1 ≤ Z.card := by
    simp only [twoBodyBonds, Finset.mem_filter, Finset.mem_univ, true_and] at hZ
    exact hZ.2.1
  obtain ⟨z, hz⟩ := Finset.one_le_card.mp h1
  ext y
  simp only [mem_ballSet, Finset.mem_univ, iff_true]
  refine ⟨z, hz, ?_⟩
  have h1 := latticeDistance_le_D_mul_L z y
  have h2 : D * L ≤ M_L p L := le_trans (Nat.le_succ _) (le_max_right _ _)
  have h3 : M_L p L < DyadicParams.r (M_L p L) := Nat.lt_two_pow_self
  omega

lemma shortBonds_sum_norm_le_mu0 {α J Δ : ℝ} (hJ : 0 < J) (p : DyadicParams D α J Δ)
    {h : Finset (Site D L) → Operator D L q}
    (hh_norm : ∀ X, ‖h X‖ ≤ J * (1 + (diameter X : ℝ)) ^ (-α))
    (B : Finset (Site D L)) (ℓ : ℕ) (W : Finset (Site D L)) (hW : W.card ≤ 2) :
    2 * ∑ Z ∈ (shortBonds B ℓ).filter (fun Z => ¬ Disjoint Z W), ‖h Z‖ ≤ p.μ₀ := by
  have hsub : (shortBonds B ℓ).filter (fun Z => ¬ Disjoint Z W) ⊆
      W.biUnion (fun u => (Finset.univ : Finset (Finset (Site D L))).filter
        (fun Z => u ∈ Z ∧ Z.card ≤ 2)) := by
    intro Z hZ
    rw [Finset.mem_filter, Finset.not_disjoint_iff] at hZ
    rcases hZ.2 with ⟨u, huZ, huW⟩
    have hZcard : Z.card ≤ 2 := by
      have h1 := hZ.1
      simp only [shortBonds, twoBodyBonds, Finset.mem_filter, Finset.mem_univ, true_and] at h1
      exact h1.1.2.2
    exact Finset.mem_biUnion.mpr ⟨u, huW, Finset.mem_filter.mpr ⟨Finset.mem_univ _, huZ, hZcard⟩⟩
  have hsum_le : ∑ Z ∈ (shortBonds B ℓ).filter (fun Z => ¬ Disjoint Z W), ‖h Z‖ ≤
      2 * (J * p.C_α) := by
    calc
      ∑ Z ∈ (shortBonds B ℓ).filter (fun Z => ¬ Disjoint Z W), ‖h Z‖
          ≤ ∑ Z ∈ W.biUnion (fun u => (Finset.univ : Finset (Finset (Site D L))).filter
              (fun Z => u ∈ Z ∧ Z.card ≤ 2)), ‖h Z‖ :=
            Finset.sum_le_sum_of_subset_of_nonneg hsub (fun _ _ _ => norm_nonneg _)
      _ ≤ ∑ u ∈ W, ∑ Z ∈ (Finset.univ : Finset (Finset (Site D L))).filter
            (fun Z => u ∈ Z ∧ Z.card ≤ 2), ‖h Z‖ :=
            sum_biUnion_le_of_nonneg (fun _ => norm_nonneg _)
      _ ≤ ∑ u ∈ W, ∑ Z ∈ (Finset.univ : Finset (Finset (Site D L))).filter
            (fun Z => u ∈ Z ∧ Z.card ≤ 2), J * (1 + (diameter Z : ℝ)) ^ (-α) :=
            Finset.sum_le_sum fun u _ => Finset.sum_le_sum fun Z _ => hh_norm Z
      _ = ∑ u ∈ W, J * ∑ Z ∈ (Finset.univ : Finset (Finset (Site D L))).filter
            (fun Z => u ∈ Z ∧ Z.card ≤ 2), (1 + (diameter Z : ℝ)) ^ (-α) := by
            refine Finset.sum_congr rfl fun u _ => (Finset.mul_sum _ _ _).symm
      _ ≤ ∑ _u ∈ W, J * p.C_α :=
            Finset.sum_le_sum fun u _ => mul_le_mul_of_nonneg_left (p.hC_α L u) hJ.le
      _ = (W.card : ℝ) * (J * p.C_α) := by simp
      _ ≤ 2 * (J * p.C_α) := by
            have hW' : (W.card : ℝ) ≤ 2 := by exact_mod_cast hW
            have := p.hC_α_pos
            gcongr
  rw [p.hμ₀_eq]
  linarith

lemma twoBodyBonds_sum_norm_le {α J Δ : ℝ} (hJ : 0 < J) (p : DyadicParams D α J Δ)
    {h : Finset (Site D L) → Operator D L q}
    (hh_norm : ∀ X, ‖h X‖ ≤ J * (1 + (diameter X : ℝ)) ^ (-α))
    (B : Finset (Site D L)) :
    ∑ X ∈ twoBodyBonds B, ‖h X‖ ≤ (B.card : ℝ) * (J * p.C_α) := by
  have hsub : twoBodyBonds B ⊆
      B.biUnion (fun u => (Finset.univ : Finset (Finset (Site D L))).filter
        (fun X => u ∈ X ∧ X.card ≤ 2)) := by
    intro X hX
    simp only [twoBodyBonds, Finset.mem_filter, Finset.mem_univ, true_and] at hX
    obtain ⟨u, huX⟩ := Finset.one_le_card.mp hX.2.1
    exact Finset.mem_biUnion.mpr ⟨u, hX.1 huX, Finset.mem_filter.mpr ⟨Finset.mem_univ _, huX, hX.2.2⟩⟩
  calc
    ∑ X ∈ twoBodyBonds B, ‖h X‖
        ≤ ∑ X ∈ B.biUnion (fun u => (Finset.univ : Finset (Finset (Site D L))).filter
            (fun X => u ∈ X ∧ X.card ≤ 2)), ‖h X‖ :=
          Finset.sum_le_sum_of_subset_of_nonneg hsub (fun _ _ _ => norm_nonneg _)
    _ ≤ ∑ u ∈ B, ∑ X ∈ (Finset.univ : Finset (Finset (Site D L))).filter
          (fun X => u ∈ X ∧ X.card ≤ 2), ‖h X‖ :=
          sum_biUnion_le_of_nonneg (fun _ => norm_nonneg _)
    _ ≤ ∑ u ∈ B, ∑ X ∈ (Finset.univ : Finset (Finset (Site D L))).filter
          (fun X => u ∈ X ∧ X.card ≤ 2), J * (1 + (diameter X : ℝ)) ^ (-α) :=
          Finset.sum_le_sum fun u _ => Finset.sum_le_sum fun X _ => hh_norm X
    _ = ∑ u ∈ B, J * ∑ X ∈ (Finset.univ : Finset (Finset (Site D L))).filter
          (fun X => u ∈ X ∧ X.card ≤ 2), (1 + (diameter X : ℝ)) ^ (-α) := by
          refine Finset.sum_congr rfl fun u _ => (Finset.mul_sum _ _ _).symm
    _ ≤ ∑ _u ∈ B, J * p.C_α :=
          Finset.sum_le_sum fun u _ => mul_le_mul_of_nonneg_left (p.hC_α L u) hJ.le
    _ = (B.card : ℝ) * (J * p.C_α) := by simp

end TwoBodyHelpers

section DyadicPieces

def basePiece {α J Δ : ℝ} (p : DyadicParams D α J Δ) (Φ : Interaction D L q)
    (Z : Finset (Site D L)) (s : ℝ) : Operator D L q :=
  ∫ t : ℝ, (filterW Δ t : ℂ) •
    evolve (ballHam (hOp Φ s) (ballSet Z (DyadicParams.r p.m₀))) t (hDerivOp Φ s Z)

def tailPiece {α J Δ : ℝ} (p : DyadicParams D α J Δ) (Φ : Interaction D L q)
    (Z : Finset (Site D L)) (m : ℕ) (s : ℝ) : Operator D L q :=
  ∫ t in {t : ℝ | p.T m < |t|}, (filterW Δ t : ℂ) •
    (evolve (ballHam (hOp Φ s) (ballSet Z (2 * DyadicParams.r m))) t (hDerivOp Φ s Z) -
     evolve (ballHam (hOp Φ s) (ballSet Z (DyadicParams.r m))) t (hDerivOp Φ s Z))

def locErrIntegrand {α J Δ : ℝ} (p : DyadicParams D α J Δ) (Φ : Interaction D L q)
    (Z : Finset (Site D L)) (m : ℕ) (s t : ℝ) : Operator D L q :=
  let h := hOp Φ s
  let A := hDerivOp Φ s Z
  let B₁ := ballSet Z (DyadicParams.r m)
  let B₂ := ballSet Z (2 * DyadicParams.r m)
  let ℓ := p.ℓ m
  let R := p.R m
  (∑ k ∈ Finset.range p.N,
    ((duhamelTerm (shortHam h B₂ ℓ) (longHam h B₂ ℓ) k t A - locDuhamel h B₂ ℓ R k t Z A) -
     (duhamelTerm (shortHam h B₁ ℓ) (longHam h B₁ ℓ) k t A - locDuhamel h B₁ ℓ R k t Z A))) +
  ((duhamelRem (shortHam h B₂ ℓ) (longHam h B₂ ℓ) p.N t A - locRem h B₂ ℓ R p.N t Z A) -
   (duhamelRem (shortHam h B₁ ℓ) (longHam h B₁ ℓ) p.N t A - locRem h B₁ ℓ R p.N t Z A))

def locErrPiece {α J Δ : ℝ} (p : DyadicParams D α J Δ) (Φ : Interaction D L q)
    (Z : Finset (Site D L)) (m : ℕ) (s : ℝ) : Operator D L q :=
  ∫ t in Set.Icc (-p.T m) (p.T m), (filterW Δ t : ℂ) • locErrIntegrand p Φ Z m s t

def remDiffPiece {α J Δ : ℝ} (p : DyadicParams D α J Δ) (Φ : Interaction D L q)
    (Z : Finset (Site D L)) (m : ℕ) (s : ℝ) : Operator D L q :=
  ∫ t in Set.Icc (-p.T m) (p.T m), (filterW Δ t : ℂ) •
    (locRem (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m) (p.R m) p.N t Z (hDerivOp Φ s Z) -
     locRem (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m) (p.R m) p.N t Z (hDerivOp Φ s Z))

def chainPiece {α J Δ : ℝ} (p : DyadicParams D α J Δ) (Φ : Interaction D L q)
    (Z : Finset (Site D L)) (m k : ℕ) (f : Fin k → Finset (Site D L)) (s : ℝ) : Operator D L q :=
  ∫ t in Set.Icc (-p.T m) (p.T m), (filterW Δ t : ℂ) •
    (chainOp (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m) (p.R m) (List.ofFn f) t Z (hDerivOp Φ s Z) -
     chainOp (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m) (p.R m) (List.ofFn f) t Z (hDerivOp Φ s Z))

private lemma locDuhamel_isSupportedOn_B (hq : 0 < q)
    {h : Finset (Site D L) → Operator D L q} (hsupp : ∀ X, IsSupportedOn X (h X))
    (B : Finset (Site D L)) (ℓ R k : ℕ) (t : ℝ) (S : Finset (Site D L))
    {A : Operator D L q} (hA : IsSupportedOn B A) :
    IsSupportedOn B (locDuhamel h B ℓ R k t S A) := by
  rw [locDuhamel_eq_sum_chainOp]
  exact isSupportedOn_sum _ fun f _ => chainOp_isSupportedOn_B hq hsupp B ℓ R (List.ofFn f) t S hA

private lemma ballSet_r_subset_two_r (Z : Finset (Site D L)) (m : ℕ) :
    ballSet Z (DyadicParams.r m) ⊆ ballSet Z (2 * DyadicParams.r m) :=
  ballSet_mono (Finset.Subset.refl Z) (by omega)

lemma locErrIntegrand_continuousOn_param {α J Δ : ℝ} (p : DyadicParams D α J Δ)
    {Φ : Interaction D L q} (hΦ : TwoBodyPath α J Φ) (Z : Finset (Site D L)) (m : ℕ) :
    ContinuousOn (fun q' : ℝ × ℝ => locErrIntegrand p Φ Z m q'.1 q'.2)
      (parameterInterval ×ˢ Set.univ) := by
  have hh := hOp_continuousOn hΦ
  have hA := hDerivOp_continuousOn hΦ Z
  have hS1 : ContinuousOn (fun s => shortHam (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m))
      parameterInterval := continuousOn_finsetSum _ fun X _ => hh X
  have hL1 : ContinuousOn (fun s => longHam (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m))
      parameterInterval := continuousOn_finsetSum _ fun X _ => hh X
  have hS2 : ContinuousOn (fun s => shortHam (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m))
      parameterInterval := continuousOn_finsetSum _ fun X _ => hh X
  have hL2 : ContinuousOn (fun s => longHam (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m))
      parameterInterval := continuousOn_finsetSum _ fun X _ => hh X
  have h1 : ContinuousOn (fun q' : ℝ × ℝ => ∑ k ∈ Finset.range p.N,
      ((duhamelTerm (shortHam (hOp Φ q'.1) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m))
          (longHam (hOp Φ q'.1) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m)) k q'.2 (hDerivOp Φ q'.1 Z) -
        locDuhamel (hOp Φ q'.1) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m) (p.R m) k q'.2 Z (hDerivOp Φ q'.1 Z)) -
       (duhamelTerm (shortHam (hOp Φ q'.1) (ballSet Z (DyadicParams.r m)) (p.ℓ m))
          (longHam (hOp Φ q'.1) (ballSet Z (DyadicParams.r m)) (p.ℓ m)) k q'.2 (hDerivOp Φ q'.1 Z) -
        locDuhamel (hOp Φ q'.1) (ballSet Z (DyadicParams.r m)) (p.ℓ m) (p.R m) k q'.2 Z (hDerivOp Φ q'.1 Z))))
      (parameterInterval ×ˢ Set.univ) := by
    refine continuousOn_finsetSum _ fun k _ => ?_
    have dt2 := duhamelTerm_continuousOn_param isCompact_Icc hS2 hL2 hA k
    have ld2 := locDuhamel_continuousOn_param isCompact_Icc hh hA (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m) (p.R m) k Z
    have dt1 := duhamelTerm_continuousOn_param isCompact_Icc hS1 hL1 hA k
    have ld1 := locDuhamel_continuousOn_param isCompact_Icc hh hA (ballSet Z (DyadicParams.r m)) (p.ℓ m) (p.R m) k Z
    exact (dt2.sub ld2).sub (dt1.sub ld1)
  have h2 : ContinuousOn (fun q' : ℝ × ℝ =>
      (duhamelRem (shortHam (hOp Φ q'.1) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m))
          (longHam (hOp Φ q'.1) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m)) p.N q'.2 (hDerivOp Φ q'.1 Z) -
        locRem (hOp Φ q'.1) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m) (p.R m) p.N q'.2 Z (hDerivOp Φ q'.1 Z)) -
       (duhamelRem (shortHam (hOp Φ q'.1) (ballSet Z (DyadicParams.r m)) (p.ℓ m))
          (longHam (hOp Φ q'.1) (ballSet Z (DyadicParams.r m)) (p.ℓ m)) p.N q'.2 (hDerivOp Φ q'.1 Z) -
        locRem (hOp Φ q'.1) (ballSet Z (DyadicParams.r m)) (p.ℓ m) (p.R m) p.N q'.2 Z (hDerivOp Φ q'.1 Z)))
      (parameterInterval ×ˢ Set.univ) := by
    have dr2 := duhamelRem_continuousOn_param isCompact_Icc hS2 hL2 hA p.N
    have lr2 := locRem_continuousOn_param isCompact_Icc hh hA (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m) (p.R m) p.N Z
    have dr1 := duhamelRem_continuousOn_param isCompact_Icc hS1 hL1 hA p.N
    have lr1 := locRem_continuousOn_param isCompact_Icc hh hA (ballSet Z (DyadicParams.r m)) (p.ℓ m) (p.R m) p.N Z
    exact (dr2.sub lr2).sub (dr1.sub lr1)
  exact h1.add h2

lemma basePiece_continuousOn {α J Δ : ℝ} (hΔ : 0 < Δ) (hJ : 0 < J) (p : DyadicParams D α J Δ)
    {Φ : Interaction D L q} (hΦ : TwoBodyPath α J Φ) (Z : Finset (Site D L)) :
    ContinuousOn (basePiece p Φ Z) parameterInterval := by
  have hH : ContinuousOn (fun s => ballHam (hOp Φ s) (ballSet Z (DyadicParams.r p.m₀)))
      parameterInterval := continuousOn_finsetSum _ fun X _ => hOp_continuousOn hΦ X
  have hA := hDerivOp_continuousOn hΦ Z
  have hev := continuousOn_evolve_param
    (H := fun s => ballHam (hOp Φ s) (ballSet Z (DyadicParams.r p.m₀))) hH hA
  have hbound : ∀ s ∈ parameterInterval, ∀ t ∈ (Set.univ : Set ℝ),
      ‖evolve (ballHam (hOp Φ s) (ballSet Z (DyadicParams.r p.m₀))) t (hDerivOp Φ s Z)‖ ≤
        J * (1 + (diameter Z : ℝ)) ^ (-α) := by
    intro s hs t _
    rw [norm_evolve (ballHam_isSelfAdjoint (hOp_isSelfAdjoint hΦ hs) _)]
    exact hDerivOp_norm_le hΦ hs Z
  have hcont := continuousOn_setIntegral_filterW hΔ MeasurableSet.univ hev hbound
  have heq : (fun s => ∫ t in (Set.univ : Set ℝ), (filterW Δ t : ℂ) •
      evolve (ballHam (hOp Φ s) (ballSet Z (DyadicParams.r p.m₀))) t (hDerivOp Φ s Z)) =
      basePiece p Φ Z := by
    funext s; simp only [basePiece, MeasureTheory.setIntegral_univ]
  rwa [heq] at hcont

lemma tailPiece_continuousOn {α J Δ : ℝ} (hΔ : 0 < Δ) (hJ : 0 < J) (p : DyadicParams D α J Δ)
    {Φ : Interaction D L q} (hΦ : TwoBodyPath α J Φ) (Z : Finset (Site D L)) (m : ℕ) :
    ContinuousOn (tailPiece p Φ Z m) parameterInterval := by
  have hH1 : ContinuousOn (fun s => ballHam (hOp Φ s) (ballSet Z (DyadicParams.r m)))
      parameterInterval := continuousOn_finsetSum _ fun X _ => hOp_continuousOn hΦ X
  have hH2 : ContinuousOn (fun s => ballHam (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)))
      parameterInterval := continuousOn_finsetSum _ fun X _ => hOp_continuousOn hΦ X
  have hA := hDerivOp_continuousOn hΦ Z
  have hev1 := continuousOn_evolve_param
    (H := fun s => ballHam (hOp Φ s) (ballSet Z (DyadicParams.r m))) hH1 hA
  have hev2 := continuousOn_evolve_param
    (H := fun s => ballHam (hOp Φ s) (ballSet Z (2 * DyadicParams.r m))) hH2 hA
  have hbound : ∀ s ∈ parameterInterval, ∀ t ∈ {t : ℝ | p.T m < |t|},
      ‖evolve (ballHam (hOp Φ s) (ballSet Z (2 * DyadicParams.r m))) t (hDerivOp Φ s Z) -
       evolve (ballHam (hOp Φ s) (ballSet Z (DyadicParams.r m))) t (hDerivOp Φ s Z)‖ ≤
        2 * (J * (1 + (diameter Z : ℝ)) ^ (-α)) := by
    intro s hs t _
    calc
      ‖evolve (ballHam (hOp Φ s) (ballSet Z (2 * DyadicParams.r m))) t (hDerivOp Φ s Z) -
        evolve (ballHam (hOp Φ s) (ballSet Z (DyadicParams.r m))) t (hDerivOp Φ s Z)‖
          ≤ ‖evolve (ballHam (hOp Φ s) (ballSet Z (2 * DyadicParams.r m))) t (hDerivOp Φ s Z)‖ +
            ‖evolve (ballHam (hOp Φ s) (ballSet Z (DyadicParams.r m))) t (hDerivOp Φ s Z)‖ :=
            norm_sub_le _ _
      _ = ‖hDerivOp Φ s Z‖ + ‖hDerivOp Φ s Z‖ := by
            rw [norm_evolve (ballHam_isSelfAdjoint (hOp_isSelfAdjoint hΦ hs) _),
              norm_evolve (ballHam_isSelfAdjoint (hOp_isSelfAdjoint hΦ hs) _)]
      _ ≤ 2 * (J * (1 + (diameter Z : ℝ)) ^ (-α)) := by
            have := hDerivOp_norm_le hΦ hs Z; linarith
  exact continuousOn_setIntegral_filterW hΔ (measurableSet_tail (p.T m)) (hev2.sub hev1) hbound

lemma locErrPiece_continuousOn {α J Δ : ℝ} (hΔ : 0 < Δ) (p : DyadicParams D α J Δ)
    {Φ : Interaction D L q} (hΦ : TwoBodyPath α J Φ) (Z : Finset (Site D L)) (m : ℕ) :
    ContinuousOn (locErrPiece p Φ Z m) parameterInterval :=
  continuousOn_setIntegral_filterW_Icc hΔ (p.T m) (locErrIntegrand_continuousOn_param p hΦ Z m)

lemma remDiffPiece_continuousOn {α J Δ : ℝ} (hΔ : 0 < Δ) (p : DyadicParams D α J Δ)
    {Φ : Interaction D L q} (hΦ : TwoBodyPath α J Φ) (Z : Finset (Site D L)) (m : ℕ) :
    ContinuousOn (remDiffPiece p Φ Z m) parameterInterval := by
  have hh := hOp_continuousOn hΦ
  have hA := hDerivOp_continuousOn hΦ Z
  have hr2 := locRem_continuousOn_param isCompact_Icc hh hA
    (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m) (p.R m) p.N Z
  have hr1 := locRem_continuousOn_param isCompact_Icc hh hA
    (ballSet Z (DyadicParams.r m)) (p.ℓ m) (p.R m) p.N Z
  exact continuousOn_setIntegral_filterW_Icc hΔ (p.T m) (hr2.sub hr1)

lemma chainPiece_continuousOn {α J Δ : ℝ} (hΔ : 0 < Δ) (p : DyadicParams D α J Δ)
    {Φ : Interaction D L q} (hΦ : TwoBodyPath α J Φ) (Z : Finset (Site D L)) (m k : ℕ)
    (f : Fin k → Finset (Site D L)) :
    ContinuousOn (chainPiece p Φ Z m k f) parameterInterval := by
  have hh := hOp_continuousOn hΦ
  have hA := hDerivOp_continuousOn hΦ Z
  have hc2 := chainOp_continuousOn_param isCompact_Icc hh hA
    (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m) (p.R m) (List.ofFn f) Z
  have hc1 := chainOp_continuousOn_param isCompact_Icc hh hA
    (ballSet Z (DyadicParams.r m)) (p.ℓ m) (p.R m) (List.ofFn f) Z
  exact continuousOn_setIntegral_filterW_Icc hΔ (p.T m) (hc2.sub hc1)

lemma basePiece_isSelfAdjoint {α J Δ : ℝ} (hΔ : 0 < Δ) (p : DyadicParams D α J Δ)
    {Φ : Interaction D L q} (hΦ : TwoBodyPath α J Φ) (Z : Finset (Site D L))
    {s : ℝ} (hs : s ∈ parameterInterval) :
    IsSelfAdjoint (basePiece p Φ Z s) := by
  have hsa := ballHam_isSelfAdjoint (hOp_isSelfAdjoint hΦ hs) (ballSet Z (DyadicParams.r p.m₀))
  refine isSelfAdjoint_integral (spectral_flow_integrable hΔ hsa) fun t => ?_
  exact isSelfAdjoint_real_smul _ (isSelfAdjoint_evolve hsa (hDerivOp_isSelfAdjoint hΦ hs Z) t)

lemma tailPiece_isSelfAdjoint {α J Δ : ℝ} (hΔ : 0 < Δ) (p : DyadicParams D α J Δ)
    {Φ : Interaction D L q} (hΦ : TwoBodyPath α J Φ) (Z : Finset (Site D L)) (m : ℕ)
    {s : ℝ} (hs : s ∈ parameterInterval) :
    IsSelfAdjoint (tailPiece p Φ Z m s) := by
  have hsa1 := ballHam_isSelfAdjoint (hOp_isSelfAdjoint hΦ hs) (ballSet Z (DyadicParams.r m))
  have hsa2 := ballHam_isSelfAdjoint (hOp_isSelfAdjoint hΦ hs) (ballSet Z (2 * DyadicParams.r m))
  have hint : MeasureTheory.IntegrableOn (fun t : ℝ => (filterW Δ t : ℂ) •
      (evolve (ballHam (hOp Φ s) (ballSet Z (2 * DyadicParams.r m))) t (hDerivOp Φ s Z) -
       evolve (ballHam (hOp Φ s) (ballSet Z (DyadicParams.r m))) t (hDerivOp Φ s Z)))
      {t : ℝ | p.T m < |t|} := by
    have hcont : Continuous (fun t : ℝ =>
        evolve (ballHam (hOp Φ s) (ballSet Z (2 * DyadicParams.r m))) t (hDerivOp Φ s Z) -
        evolve (ballHam (hOp Φ s) (ballSet Z (DyadicParams.r m))) t (hDerivOp Φ s Z)) :=
      (continuous_iff_continuousAt.mpr fun t => (hasDerivAt_evolve _ _ t).continuousAt).sub
        (continuous_iff_continuousAt.mpr fun t => (hasDerivAt_evolve _ _ t).continuousAt)
    refine integrableOn_filterW_smul hΔ (measurableSet_tail (p.T m)) hcont
      (M := 2 * ‖hDerivOp Φ s Z‖) fun t _ => ?_
    calc
      ‖evolve _ t (hDerivOp Φ s Z) - evolve _ t (hDerivOp Φ s Z)‖
          ≤ ‖evolve _ t (hDerivOp Φ s Z)‖ + ‖evolve _ t (hDerivOp Φ s Z)‖ := norm_sub_le _ _
      _ = ‖hDerivOp Φ s Z‖ + ‖hDerivOp Φ s Z‖ := by rw [norm_evolve hsa2, norm_evolve hsa1]
      _ = 2 * ‖hDerivOp Φ s Z‖ := by ring
  refine isSelfAdjoint_setIntegral hint fun t => ?_
  exact isSelfAdjoint_real_smul _ ((isSelfAdjoint_evolve hsa2 (hDerivOp_isSelfAdjoint hΦ hs Z) t).sub
    (isSelfAdjoint_evolve hsa1 (hDerivOp_isSelfAdjoint hΦ hs Z) t))

lemma locErrPiece_isSelfAdjoint {α J Δ : ℝ} (hΔ : 0 < Δ) (p : DyadicParams D α J Δ)
    {Φ : Interaction D L q} (hΦ : TwoBodyPath α J Φ) (Z : Finset (Site D L)) (m : ℕ)
    {s : ℝ} (hs : s ∈ parameterInterval) :
    IsSelfAdjoint (locErrPiece p Φ Z m s) := by
  unfold locErrPiece
  have hcont : Continuous (fun t : ℝ => locErrIntegrand p Φ Z m s t) :=
    continuous_snd_of_continuousOn_prod (F := fun s' t' => locErrIntegrand p Φ Z m s' t')
      (locErrIntegrand_continuousOn_param p hΦ Z m) hs
  refine isSelfAdjoint_setIntegral (integrableOn_filterW_smul_Icc hΔ (p.T m) hcont) fun t => ?_
  refine isSelfAdjoint_real_smul _ ?_
  have hhsa := hOp_isSelfAdjoint hΦ hs
  have hAsa := hDerivOp_isSelfAdjoint hΦ hs Z
  have h1 : IsSelfAdjoint (∑ k ∈ Finset.range p.N,
      ((duhamelTerm (shortHam (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m))
          (longHam (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m)) k t (hDerivOp Φ s Z) -
        locDuhamel (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m) (p.R m) k t Z (hDerivOp Φ s Z)) -
       (duhamelTerm (shortHam (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m))
          (longHam (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m)) k t (hDerivOp Φ s Z) -
        locDuhamel (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m) (p.R m) k t Z (hDerivOp Φ s Z)))) := by
    refine isSelfAdjoint_finsetSum _ _ fun k _ => ?_
    have dt2 := duhamelTerm_isSelfAdjoint
      (shortHam_isSelfAdjoint hhsa (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m))
      (longHam_isSelfAdjoint hhsa (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m)) k t hAsa
    have ld2 := locDuhamel_isSelfAdjoint hhsa (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m) (p.R m) k t Z hAsa
    have dt1 := duhamelTerm_isSelfAdjoint
      (shortHam_isSelfAdjoint hhsa (ballSet Z (DyadicParams.r m)) (p.ℓ m))
      (longHam_isSelfAdjoint hhsa (ballSet Z (DyadicParams.r m)) (p.ℓ m)) k t hAsa
    have ld1 := locDuhamel_isSelfAdjoint hhsa (ballSet Z (DyadicParams.r m)) (p.ℓ m) (p.R m) k t Z hAsa
    exact (dt2.sub ld2).sub (dt1.sub ld1)
  have h2 : IsSelfAdjoint
      ((duhamelRem (shortHam (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m))
          (longHam (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m)) p.N t (hDerivOp Φ s Z) -
        locRem (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m) (p.R m) p.N t Z (hDerivOp Φ s Z)) -
       (duhamelRem (shortHam (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m))
          (longHam (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m)) p.N t (hDerivOp Φ s Z) -
        locRem (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m) (p.R m) p.N t Z (hDerivOp Φ s Z))) := by
    have dr2 := duhamelRem_isSelfAdjoint
      (shortHam_isSelfAdjoint hhsa (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m))
      (longHam_isSelfAdjoint hhsa (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m)) p.N t hAsa
    have lr2 := locRem_isSelfAdjoint hhsa (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m) (p.R m) p.N t Z hAsa
    have dr1 := duhamelRem_isSelfAdjoint
      (shortHam_isSelfAdjoint hhsa (ballSet Z (DyadicParams.r m)) (p.ℓ m))
      (longHam_isSelfAdjoint hhsa (ballSet Z (DyadicParams.r m)) (p.ℓ m)) p.N t hAsa
    have lr1 := locRem_isSelfAdjoint hhsa (ballSet Z (DyadicParams.r m)) (p.ℓ m) (p.R m) p.N t Z hAsa
    exact (dr2.sub lr2).sub (dr1.sub lr1)
  exact h1.add h2

lemma remDiffPiece_isSelfAdjoint {α J Δ : ℝ} (hΔ : 0 < Δ) (p : DyadicParams D α J Δ)
    {Φ : Interaction D L q} (hΦ : TwoBodyPath α J Φ) (Z : Finset (Site D L)) (m : ℕ)
    {s : ℝ} (hs : s ∈ parameterInterval) :
    IsSelfAdjoint (remDiffPiece p Φ Z m s) := by
  unfold remDiffPiece
  have hh := hOp_continuousOn hΦ
  have hA := hDerivOp_continuousOn hΦ Z
  have hr2 := locRem_continuousOn_param isCompact_Icc hh hA
    (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m) (p.R m) p.N Z
  have hr1 := locRem_continuousOn_param isCompact_Icc hh hA
    (ballSet Z (DyadicParams.r m)) (p.ℓ m) (p.R m) p.N Z
  have hcont : Continuous (fun t : ℝ =>
      locRem (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m) (p.R m) p.N t Z (hDerivOp Φ s Z) -
      locRem (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m) (p.R m) p.N t Z (hDerivOp Φ s Z)) :=
    continuous_snd_of_continuousOn_prod
      (F := fun s' t' =>
        locRem (hOp Φ s') (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m) (p.R m) p.N t' Z (hDerivOp Φ s' Z) -
        locRem (hOp Φ s') (ballSet Z (DyadicParams.r m)) (p.ℓ m) (p.R m) p.N t' Z (hDerivOp Φ s' Z))
      (hr2.sub hr1) hs
  refine isSelfAdjoint_setIntegral (integrableOn_filterW_smul_Icc hΔ (p.T m) hcont) fun t => ?_
  have hhsa := hOp_isSelfAdjoint hΦ hs
  have hAsa := hDerivOp_isSelfAdjoint hΦ hs Z
  exact isSelfAdjoint_real_smul _ ((locRem_isSelfAdjoint hhsa _ _ _ p.N t Z hAsa).sub
    (locRem_isSelfAdjoint hhsa _ _ _ p.N t Z hAsa))

lemma chainPiece_isSelfAdjoint {α J Δ : ℝ} (hΔ : 0 < Δ) (p : DyadicParams D α J Δ)
    {Φ : Interaction D L q} (hΦ : TwoBodyPath α J Φ) (Z : Finset (Site D L)) (m k : ℕ)
    (f : Fin k → Finset (Site D L)) {s : ℝ} (hs : s ∈ parameterInterval) :
    IsSelfAdjoint (chainPiece p Φ Z m k f s) := by
  unfold chainPiece
  have hh := hOp_continuousOn hΦ
  have hA := hDerivOp_continuousOn hΦ Z
  have hc2 := chainOp_continuousOn_param isCompact_Icc hh hA
    (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m) (p.R m) (List.ofFn f) Z
  have hc1 := chainOp_continuousOn_param isCompact_Icc hh hA
    (ballSet Z (DyadicParams.r m)) (p.ℓ m) (p.R m) (List.ofFn f) Z
  have hcont : Continuous (fun t : ℝ =>
      chainOp (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m) (p.R m) (List.ofFn f) t Z (hDerivOp Φ s Z) -
      chainOp (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m) (p.R m) (List.ofFn f) t Z (hDerivOp Φ s Z)) :=
    continuous_snd_of_continuousOn_prod
      (F := fun s' t' =>
        chainOp (hOp Φ s') (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m) (p.R m) (List.ofFn f) t' Z (hDerivOp Φ s' Z) -
        chainOp (hOp Φ s') (ballSet Z (DyadicParams.r m)) (p.ℓ m) (p.R m) (List.ofFn f) t' Z (hDerivOp Φ s' Z))
      (hc2.sub hc1) hs
  refine isSelfAdjoint_setIntegral (integrableOn_filterW_smul_Icc hΔ (p.T m) hcont) fun t => ?_
  have hhsa := hOp_isSelfAdjoint hΦ hs
  have hAsa := hDerivOp_isSelfAdjoint hΦ hs Z
  exact isSelfAdjoint_real_smul _ ((chainOp_isSelfAdjoint hhsa _ _ _ (List.ofFn f) t Z hAsa).sub
    (chainOp_isSelfAdjoint hhsa _ _ _ (List.ofFn f) t Z hAsa))

lemma basePiece_isSupportedOn (hq : 0 < q) {α J Δ : ℝ} (hΔ : 0 < Δ) (p : DyadicParams D α J Δ)
    {Φ : Interaction D L q} (hΦ : TwoBodyPath α J Φ) (Z : Finset (Site D L))
    {s : ℝ} (hs : s ∈ parameterInterval) :
    IsSupportedOn (ballSet Z (DyadicParams.r p.m₀)) (basePiece p Φ Z s) := by
  have hsa := ballHam_isSelfAdjoint (hOp_isSelfAdjoint hΦ hs) (ballSet Z (DyadicParams.r p.m₀))
  refine isSupportedOn_integral hq (spectral_flow_integrable hΔ hsa) fun t => ?_
  exact isSupportedOn_smul _ (isSupportedOn_evolve
    (ballHam_isSupportedOn (hOp_isSupportedOn Φ s) _)
    (isSupportedOn_mono (subset_ballSet Z _) (hDerivOp_isSupportedOn Φ s Z)) t)

lemma tailPiece_isSupportedOn (hq : 0 < q) {α J Δ : ℝ} (hΔ : 0 < Δ) (p : DyadicParams D α J Δ)
    {Φ : Interaction D L q} (hΦ : TwoBodyPath α J Φ) (Z : Finset (Site D L)) (m : ℕ)
    {s : ℝ} (hs : s ∈ parameterInterval) :
    IsSupportedOn (ballSet Z (2 * DyadicParams.r m)) (tailPiece p Φ Z m s) := by
  have hsa1 := ballHam_isSelfAdjoint (hOp_isSelfAdjoint hΦ hs) (ballSet Z (DyadicParams.r m))
  have hsa2 := ballHam_isSelfAdjoint (hOp_isSelfAdjoint hΦ hs) (ballSet Z (2 * DyadicParams.r m))
  have hcont : Continuous (fun t : ℝ =>
      evolve (ballHam (hOp Φ s) (ballSet Z (2 * DyadicParams.r m))) t (hDerivOp Φ s Z) -
      evolve (ballHam (hOp Φ s) (ballSet Z (DyadicParams.r m))) t (hDerivOp Φ s Z)) :=
    (continuous_iff_continuousAt.mpr fun t => (hasDerivAt_evolve _ _ t).continuousAt).sub
      (continuous_iff_continuousAt.mpr fun t => (hasDerivAt_evolve _ _ t).continuousAt)
  have hint := integrableOn_filterW_smul hΔ (measurableSet_tail (p.T m)) hcont
    (M := 2 * ‖hDerivOp Φ s Z‖) fun t _ => by
      calc
        ‖evolve _ t (hDerivOp Φ s Z) - evolve _ t (hDerivOp Φ s Z)‖
            ≤ ‖evolve _ t (hDerivOp Φ s Z)‖ + ‖evolve _ t (hDerivOp Φ s Z)‖ := norm_sub_le _ _
        _ = ‖hDerivOp Φ s Z‖ + ‖hDerivOp Φ s Z‖ := by rw [norm_evolve hsa2, norm_evolve hsa1]
        _ = 2 * ‖hDerivOp Φ s Z‖ := by ring
  refine isSupportedOn_setIntegral hq hint fun t => ?_
  have hB12 := ballSet_r_subset_two_r Z m
  have hs2 := isSupportedOn_evolve
    (ballHam_isSupportedOn (hOp_isSupportedOn Φ s) (ballSet Z (2 * DyadicParams.r m)))
    (isSupportedOn_mono (subset_ballSet Z (2 * DyadicParams.r m)) (hDerivOp_isSupportedOn Φ s Z)) t
  have hs1 := isSupportedOn_mono hB12 (isSupportedOn_evolve
    (ballHam_isSupportedOn (hOp_isSupportedOn Φ s) (ballSet Z (DyadicParams.r m)))
    (isSupportedOn_mono (subset_ballSet Z (DyadicParams.r m)) (hDerivOp_isSupportedOn Φ s Z)) t)
  exact isSupportedOn_smul _ (isSupportedOn_sub hs2 hs1)

lemma locErrPiece_isSupportedOn (hq : 0 < q) {α J Δ : ℝ} (hΔ : 0 < Δ) (p : DyadicParams D α J Δ)
    {Φ : Interaction D L q} (hΦ : TwoBodyPath α J Φ) (Z : Finset (Site D L)) (m : ℕ)
    {s : ℝ} (hs : s ∈ parameterInterval) :
    IsSupportedOn (ballSet Z (2 * DyadicParams.r m)) (locErrPiece p Φ Z m s) := by
  unfold locErrPiece
  have hcont : Continuous (fun t : ℝ => locErrIntegrand p Φ Z m s t) :=
    continuous_snd_of_continuousOn_prod (F := fun s' t' => locErrIntegrand p Φ Z m s' t')
      (locErrIntegrand_continuousOn_param p hΦ Z m) hs
  refine isSupportedOn_setIntegral hq (integrableOn_filterW_smul_Icc hΔ (p.T m) hcont) fun t => ?_
  have hB12 := ballSet_r_subset_two_r Z m
  have hsupp := hOp_isSupportedOn Φ s
  have hA1 : IsSupportedOn (ballSet Z (DyadicParams.r m)) (hDerivOp Φ s Z) :=
    isSupportedOn_mono (subset_ballSet Z _) (hDerivOp_isSupportedOn Φ s Z)
  have hA2 : IsSupportedOn (ballSet Z (2 * DyadicParams.r m)) (hDerivOp Φ s Z) :=
    isSupportedOn_mono (subset_ballSet Z _) (hDerivOp_isSupportedOn Φ s Z)
  have hpart1 : IsSupportedOn (ballSet Z (2 * DyadicParams.r m)) (∑ k ∈ Finset.range p.N,
      ((duhamelTerm (shortHam (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m))
          (longHam (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m)) k t (hDerivOp Φ s Z) -
        locDuhamel (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m) (p.R m) k t Z (hDerivOp Φ s Z)) -
       (duhamelTerm (shortHam (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m))
          (longHam (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m)) k t (hDerivOp Φ s Z) -
        locDuhamel (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m) (p.R m) k t Z (hDerivOp Φ s Z)))) := by
    refine isSupportedOn_sum _ fun k _ => ?_
    have dt2 := duhamelTerm_isSupportedOn hq
      (shortHam_isSupportedOn hsupp (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m))
      (longHam_isSupportedOn hsupp (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m)) k t hA2
    have ld2 := locDuhamel_isSupportedOn_B hq hsupp (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m) (p.R m) k t Z hA2
    have dt1 := isSupportedOn_mono hB12 (duhamelTerm_isSupportedOn hq
      (shortHam_isSupportedOn hsupp (ballSet Z (DyadicParams.r m)) (p.ℓ m))
      (longHam_isSupportedOn hsupp (ballSet Z (DyadicParams.r m)) (p.ℓ m)) k t hA1)
    have ld1 := isSupportedOn_mono hB12 (locDuhamel_isSupportedOn_B hq hsupp
      (ballSet Z (DyadicParams.r m)) (p.ℓ m) (p.R m) k t Z hA1)
    exact isSupportedOn_sub (isSupportedOn_sub dt2 ld2) (isSupportedOn_sub dt1 ld1)
  have hpart2 : IsSupportedOn (ballSet Z (2 * DyadicParams.r m))
      ((duhamelRem (shortHam (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m))
          (longHam (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m)) p.N t (hDerivOp Φ s Z) -
        locRem (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m) (p.R m) p.N t Z (hDerivOp Φ s Z)) -
       (duhamelRem (shortHam (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m))
          (longHam (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m)) p.N t (hDerivOp Φ s Z) -
        locRem (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m) (p.R m) p.N t Z (hDerivOp Φ s Z))) := by
    have dr2 := duhamelRem_isSupportedOn hq
      (shortHam_isSupportedOn hsupp (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m))
      (longHam_isSupportedOn hsupp (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m)) p.N t hA2
    have lr2 := locRem_isSupportedOn_B hq hsupp (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m) (p.R m) p.N t Z hA2
    have dr1 := isSupportedOn_mono hB12 (duhamelRem_isSupportedOn hq
      (shortHam_isSupportedOn hsupp (ballSet Z (DyadicParams.r m)) (p.ℓ m))
      (longHam_isSupportedOn hsupp (ballSet Z (DyadicParams.r m)) (p.ℓ m)) p.N t hA1)
    have lr1 := isSupportedOn_mono hB12 (locRem_isSupportedOn_B hq hsupp
      (ballSet Z (DyadicParams.r m)) (p.ℓ m) (p.R m) p.N t Z hA1)
    exact isSupportedOn_sub (isSupportedOn_sub dr2 lr2) (isSupportedOn_sub dr1 lr1)
  exact isSupportedOn_smul _ (isSupportedOn_add hpart1 hpart2)

lemma remDiffPiece_isSupportedOn (hq : 0 < q) {α J Δ : ℝ} (hΔ : 0 < Δ) (p : DyadicParams D α J Δ)
    {Φ : Interaction D L q} (hΦ : TwoBodyPath α J Φ) (Z : Finset (Site D L)) (m : ℕ)
    {s : ℝ} (hs : s ∈ parameterInterval) :
    IsSupportedOn (ballSet Z (2 * DyadicParams.r m)) (remDiffPiece p Φ Z m s) := by
  unfold remDiffPiece
  have hh := hOp_continuousOn hΦ
  have hA := hDerivOp_continuousOn hΦ Z
  have hr2 := locRem_continuousOn_param isCompact_Icc hh hA
    (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m) (p.R m) p.N Z
  have hr1 := locRem_continuousOn_param isCompact_Icc hh hA
    (ballSet Z (DyadicParams.r m)) (p.ℓ m) (p.R m) p.N Z
  have hcont : Continuous (fun t : ℝ =>
      locRem (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m) (p.R m) p.N t Z (hDerivOp Φ s Z) -
      locRem (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m) (p.R m) p.N t Z (hDerivOp Φ s Z)) :=
    continuous_snd_of_continuousOn_prod
      (F := fun s' t' =>
        locRem (hOp Φ s') (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m) (p.R m) p.N t' Z (hDerivOp Φ s' Z) -
        locRem (hOp Φ s') (ballSet Z (DyadicParams.r m)) (p.ℓ m) (p.R m) p.N t' Z (hDerivOp Φ s' Z))
      (hr2.sub hr1) hs
  refine isSupportedOn_setIntegral hq (integrableOn_filterW_smul_Icc hΔ (p.T m) hcont) fun t => ?_
  have hB12 := ballSet_r_subset_two_r Z m
  have hsupp := hOp_isSupportedOn Φ s
  have hA1 : IsSupportedOn (ballSet Z (DyadicParams.r m)) (hDerivOp Φ s Z) :=
    isSupportedOn_mono (subset_ballSet Z _) (hDerivOp_isSupportedOn Φ s Z)
  have hA2 : IsSupportedOn (ballSet Z (2 * DyadicParams.r m)) (hDerivOp Φ s Z) :=
    isSupportedOn_mono (subset_ballSet Z _) (hDerivOp_isSupportedOn Φ s Z)
  exact isSupportedOn_smul _ (isSupportedOn_sub
    (locRem_isSupportedOn_B hq hsupp _ _ _ p.N t Z hA2)
    (isSupportedOn_mono hB12 (locRem_isSupportedOn_B hq hsupp _ _ _ p.N t Z hA1)))

lemma chainPiece_isSupportedOn (hq : 0 < q) {α J Δ : ℝ} (hΔ : 0 < Δ) (p : DyadicParams D α J Δ)
    {Φ : Interaction D L q} (hΦ : TwoBodyPath α J Φ) (Z : Finset (Site D L)) (m k : ℕ)
    (f : Fin k → Finset (Site D L)) {s : ℝ} (hs : s ∈ parameterInterval) :
    IsSupportedOn (chainSupport (p.R m) Z (List.ofFn f)) (chainPiece p Φ Z m k f s) := by
  unfold chainPiece
  have hh := hOp_continuousOn hΦ
  have hA := hDerivOp_continuousOn hΦ Z
  have hc2 := chainOp_continuousOn_param isCompact_Icc hh hA
    (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m) (p.R m) (List.ofFn f) Z
  have hc1 := chainOp_continuousOn_param isCompact_Icc hh hA
    (ballSet Z (DyadicParams.r m)) (p.ℓ m) (p.R m) (List.ofFn f) Z
  have hcont : Continuous (fun t : ℝ =>
      chainOp (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m) (p.R m) (List.ofFn f) t Z (hDerivOp Φ s Z) -
      chainOp (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m) (p.R m) (List.ofFn f) t Z (hDerivOp Φ s Z)) :=
    continuous_snd_of_continuousOn_prod
      (F := fun s' t' =>
        chainOp (hOp Φ s') (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m) (p.R m) (List.ofFn f) t' Z (hDerivOp Φ s' Z) -
        chainOp (hOp Φ s') (ballSet Z (DyadicParams.r m)) (p.ℓ m) (p.R m) (List.ofFn f) t' Z (hDerivOp Φ s' Z))
      (hc2.sub hc1) hs
  refine isSupportedOn_setIntegral hq (integrableOn_filterW_smul_Icc hΔ (p.T m) hcont) fun t => ?_
  have hsupp := hOp_isSupportedOn Φ s
  have hA_supp := hDerivOp_isSupportedOn Φ s Z
  exact isSupportedOn_smul _ (isSupportedOn_sub
    (chainOp_isSupportedOn hq hsupp _ _ _ (List.ofFn f) t Z hA_supp)
    (chainOp_isSupportedOn hq hsupp _ _ _ (List.ofFn f) t Z hA_supp))

/-- Exact telescoping step at scale `m ≥ p.m₀`. -/
lemma scale_diff_eq {α J Δ : ℝ} (hΔ : 0 < Δ) (p : DyadicParams D α J Δ)
    {Φ : Interaction D L q} (hΦ : TwoBodyPath α J Φ)
    (Z : Finset (Site D L)) {m : ℕ} (hm : p.m₀ ≤ m) {s : ℝ} (hs : s ∈ parameterInterval) :
    (∫ t : ℝ, (filterW Δ t : ℂ) •
      evolve (ballHam (hOp Φ s) (ballSet Z (DyadicParams.r (m + 1)))) t (hDerivOp Φ s Z)) -
    (∫ t : ℝ, (filterW Δ t : ℂ) •
      evolve (ballHam (hOp Φ s) (ballSet Z (DyadicParams.r m))) t (hDerivOp Φ s Z)) =
    tailPiece p Φ Z m s + locErrPiece p Φ Z m s + remDiffPiece p Φ Z m s +
      ∑ k ∈ Finset.Ico 1 p.N, ∑ f : Fin k → Finset (Site D L),
        if ¬ chainSupport (p.R m) Z (List.ofFn f) ⊆ ballSet Z (DyadicParams.r m) then
          chainPiece p Φ Z m k f s
        else 0 := by
  have hr_succ : DyadicParams.r (m + 1) = 2 * DyadicParams.r m := by
    unfold DyadicParams.r; rw [pow_succ']
  rw [hr_succ]
  set h := hOp Φ s
  set A := hDerivOp Φ s Z
  set B₁ := ballSet Z (DyadicParams.r m)
  set B₂ := ballSet Z (2 * DyadicParams.r m)
  set ℓ := p.ℓ m
  set R := p.R m
  have hsa1 := ballHam_isSelfAdjoint (hOp_isSelfAdjoint hΦ hs) B₁
  have hsa2 := ballHam_isSelfAdjoint (hOp_isSelfAdjoint hΦ hs) B₂
  have hint1 := spectral_flow_integrable hΔ hsa1 (H' := A)
  have hint2 := spectral_flow_integrable hΔ hsa2 (H' := A)
  have hsub_all : (∫ t : ℝ, (filterW Δ t : ℂ) • evolve (ballHam h B₂) t A) -
      (∫ t : ℝ, (filterW Δ t : ℂ) • evolve (ballHam h B₁) t A) =
      ∫ t : ℝ, (filterW Δ t : ℂ) • (evolve (ballHam h B₂) t A - evolve (ballHam h B₁) t A) := by
    rw [← MeasureTheory.integral_sub hint2 hint1]
    refine MeasureTheory.integral_congr_ae (Filter.Eventually.of_forall fun t => (smul_sub _ _ _).symm)
  rw [hsub_all]
  have hint_diff : MeasureTheory.Integrable (fun t : ℝ =>
      (filterW Δ t : ℂ) • (evolve (ballHam h B₂) t A - evolve (ballHam h B₁) t A)) := by
    have hfun : (fun t : ℝ => (filterW Δ t : ℂ) • (evolve (ballHam h B₂) t A - evolve (ballHam h B₁) t A)) =
        (fun t : ℝ => (filterW Δ t : ℂ) • evolve (ballHam h B₂) t A -
          (filterW Δ t : ℂ) • evolve (ballHam h B₁) t A) := funext fun t => smul_sub _ _ _
    rw [hfun]; exact hint2.sub hint1
  have hsplit := (MeasureTheory.integral_add_compl (s := Set.Icc (-p.T m) (p.T m)) measurableSet_Icc hint_diff).symm
  have hcompl : (Set.Icc (-p.T m) (p.T m))ᶜ = {t : ℝ | p.T m < |t|} := by
    ext t
    simp only [Set.mem_compl_iff, Set.mem_Icc, Set.mem_setOf_eq, ← abs_le, not_le]
  rw [hcompl] at hsplit
  rw [hsplit]
  have hIcc_eq : ∫ t in Set.Icc (-p.T m) (p.T m),
      (filterW Δ t : ℂ) • (evolve (ballHam h B₂) t A - evolve (ballHam h B₁) t A) =
      locErrPiece p Φ Z m s + remDiffPiece p Φ Z m s +
        ∑ k ∈ Finset.Ico 1 p.N, ∑ f : Fin k → Finset (Site D L),
          if ¬ chainSupport R Z (List.ofFn f) ⊆ B₁ then chainPiece p Φ Z m k f s else 0 := by
    have hpt : ∀ t : ℝ,
        evolve (ballHam h B₂) t A - evolve (ballHam h B₁) t A =
        locErrIntegrand p Φ Z m s t +
        (locRem h B₂ ℓ R p.N t Z A - locRem h B₁ ℓ R p.N t Z A) +
        ∑ k ∈ Finset.Ico 1 p.N, ∑ f : Fin k → Finset (Site D L),
          if ¬ chainSupport R Z (List.ofFn f) ⊆ B₁ then
            (chainOp h B₂ ℓ R (List.ofFn f) t Z A - chainOp h B₁ ℓ R (List.ofFn f) t Z A)
          else 0 := by
      intro t
      have he2 : evolve (ballHam h B₂) t A =
          (∑ k ∈ Finset.range p.N, duhamelTerm (shortHam h B₂ ℓ) (longHam h B₂ ℓ) k t A) +
            duhamelRem (shortHam h B₂ ℓ) (longHam h B₂ ℓ) p.N t A := by
        rw [ballHam_eq_shortHam_add_longHam h B₂ ℓ]; exact duhamel_expand _ _ p.N t A
      have he1 : evolve (ballHam h B₁) t A =
          (∑ k ∈ Finset.range p.N, duhamelTerm (shortHam h B₁ ℓ) (longHam h B₁ ℓ) k t A) +
            duhamelRem (shortHam h B₁ ℓ) (longHam h B₁ ℓ) p.N t A := by
        rw [ballHam_eq_shortHam_add_longHam h B₁ ℓ]; exact duhamel_expand _ _ p.N t A
      have hB12 : B₁ ⊆ B₂ := ballSet_r_subset_two_r Z m
      have hloc_split : ∑ k ∈ Finset.range p.N,
          (locDuhamel h B₂ ℓ R k t Z A - locDuhamel h B₁ ℓ R k t Z A) =
          ∑ k ∈ Finset.Ico 1 p.N, ∑ f : Fin k → Finset (Site D L),
            if ¬ chainSupport R Z (List.ofFn f) ⊆ B₁ then
              (chainOp h B₂ ℓ R (List.ofFn f) t Z A - chainOp h B₁ ℓ R (List.ofFn f) t Z A)
            else 0 := by
        have hrange : Finset.range p.N = insert 0 (Finset.Ico 1 p.N) := by
          ext k; simp only [Finset.mem_range, Finset.mem_insert, Finset.mem_Ico]
          have := p.hN_pos; omega
        rw [hrange, Finset.sum_insert (by simp)]
        have hk0 : locDuhamel h B₂ ℓ R 0 t Z A - locDuhamel h B₁ ℓ R 0 t Z A = 0 := by
          have hR_le : R ≤ DyadicParams.r m := by
            have hhalf := p.hscale_R_half m hm
            have hN := p.hN_pos
            have hR_def : R = (p.k_LR m + 1) * p.ℓ m := rfl
            have h1 : 2 * (p.N + 1) * R ≤ (DyadicParams.r m) / 2 := by
              dsimp only [R, DyadicParams.r, DyadicParams.R, DyadicParams.k_LR, DyadicParams.ℓ, DyadicParams.T]
              exact hhalf
            have h2 : R ≤ 2 * (p.N + 1) * R := Nat.le_mul_of_pos_left R (by omega)
            exact le_trans h2 (le_trans h1 (Nat.div_le_self _ _))
          have hsub0 : chainSupport R Z [] ⊆ B₁ := ballSet_mono (Finset.Subset.refl Z) hR_le
          have hcancel := chainOp_cancel h hB12 ℓ R [] t Z A hsub0
          change chainOp h B₂ ℓ R [] t Z A - chainOp h B₁ ℓ R [] t Z A = 0
          rw [hcancel, sub_self]
        rw [hk0, zero_add]
        refine Finset.sum_congr rfl fun k _ => ?_
        rw [locDuhamel_eq_sum_chainOp, locDuhamel_eq_sum_chainOp, ← Finset.sum_sub_distrib]
        refine Finset.sum_congr rfl fun f _ => ?_
        by_cases hsub : chainSupport R Z (List.ofFn f) ⊆ B₁
        · rw [if_neg (not_not.mpr hsub), chainOp_cancel h hB12 ℓ R (List.ofFn f) t Z A hsub, sub_self]
        · rw [if_pos hsub]
      rw [he2, he1, ← hloc_split]
      unfold locErrIntegrand
      simp only [Finset.sum_sub_distrib]
      dsimp only [h, A, B₁, B₂, ℓ, R]
      abel
    have hcont_loc : Continuous (fun t : ℝ => locErrIntegrand p Φ Z m s t) :=
      continuous_snd_of_continuousOn_prod (F := fun s' t' => locErrIntegrand p Φ Z m s' t')
        (locErrIntegrand_continuousOn_param p hΦ Z m) hs
    have hcont_rem : Continuous (fun t : ℝ =>
        locRem h B₂ ℓ R p.N t Z A - locRem h B₁ ℓ R p.N t Z A) := by
      have hh := hOp_continuousOn hΦ
      have hA := hDerivOp_continuousOn hΦ Z
      have hr2 := locRem_continuousOn_param isCompact_Icc hh hA B₂ ℓ R p.N Z
      have hr1 := locRem_continuousOn_param isCompact_Icc hh hA B₁ ℓ R p.N Z
      exact continuous_snd_of_continuousOn_prod
        (F := fun s' t' =>
          locRem (hOp Φ s') B₂ ℓ R p.N t' Z (hDerivOp Φ s' Z) -
          locRem (hOp Φ s') B₁ ℓ R p.N t' Z (hDerivOp Φ s' Z))
        (hr2.sub hr1) hs
    have hcont_chain : ∀ k (f : Fin k → Finset (Site D L)),
        Continuous (fun t : ℝ =>
          if ¬ chainSupport R Z (List.ofFn f) ⊆ B₁ then
            chainOp h B₂ ℓ R (List.ofFn f) t Z A - chainOp h B₁ ℓ R (List.ofFn f) t Z A
          else 0) := by
      intro k f
      by_cases hcond : ¬ chainSupport R Z (List.ofFn f) ⊆ B₁
      · simp only [hcond, ite_true]
        have hh := hOp_continuousOn hΦ
        have hA := hDerivOp_continuousOn hΦ Z
        have hc2 := chainOp_continuousOn_param isCompact_Icc hh hA B₂ ℓ R (List.ofFn f) Z
        have hc1 := chainOp_continuousOn_param isCompact_Icc hh hA B₁ ℓ R (List.ofFn f) Z
        exact continuous_snd_of_continuousOn_prod
          (F := fun s' t' =>
            chainOp (hOp Φ s') B₂ ℓ R (List.ofFn f) t' Z (hDerivOp Φ s' Z) -
            chainOp (hOp Φ s') B₁ ℓ R (List.ofFn f) t' Z (hDerivOp Φ s' Z))
          (hc2.sub hc1) hs
      · simp only [hcond, ite_false]; exact continuous_const
    have hint_loc := integrableOn_filterW_smul_Icc hΔ (p.T m) hcont_loc
    have hint_rem := integrableOn_filterW_smul_Icc hΔ (p.T m) hcont_rem
    have hint_chain_kf : ∀ k (f : Fin k → Finset (Site D L)),
        MeasureTheory.IntegrableOn (fun t : ℝ => (filterW Δ t : ℂ) •
          (if ¬ chainSupport R Z (List.ofFn f) ⊆ B₁ then
            chainOp h B₂ ℓ R (List.ofFn f) t Z A - chainOp h B₁ ℓ R (List.ofFn f) t Z A
          else 0)) (Set.Icc (-p.T m) (p.T m)) :=
      fun k f => integrableOn_filterW_smul_Icc hΔ (p.T m) (hcont_chain k f)
    have hint_chain_k : ∀ k ∈ Finset.Ico 1 p.N,
        MeasureTheory.IntegrableOn (fun t : ℝ => (filterW Δ t : ℂ) •
          ∑ f : Fin k → Finset (Site D L),
            if ¬ chainSupport R Z (List.ofFn f) ⊆ B₁ then
              chainOp h B₂ ℓ R (List.ofFn f) t Z A - chainOp h B₁ ℓ R (List.ofFn f) t Z A
            else 0) (Set.Icc (-p.T m) (p.T m)) :=
      fun k _ => integrableOn_filterW_smul_Icc hΔ (p.T m)
        (continuous_finsetSum _ fun f _ => hcont_chain k f)
    have hint_chain_all : MeasureTheory.IntegrableOn (fun t : ℝ => (filterW Δ t : ℂ) •
        ∑ k ∈ Finset.Ico 1 p.N, ∑ f : Fin k → Finset (Site D L),
          if ¬ chainSupport R Z (List.ofFn f) ⊆ B₁ then
            chainOp h B₂ ℓ R (List.ofFn f) t Z A - chainOp h B₁ ℓ R (List.ofFn f) t Z A
          else 0) (Set.Icc (-p.T m) (p.T m)) :=
      integrableOn_filterW_smul_Icc hΔ (p.T m)
        (continuous_finsetSum _ fun k _ => continuous_finsetSum _ fun f _ => hcont_chain k f)
    have hfun_eq : (fun t : ℝ => (filterW Δ t : ℂ) • (evolve (ballHam h B₂) t A - evolve (ballHam h B₁) t A)) =
        (fun t : ℝ =>
          ((filterW Δ t : ℂ) • locErrIntegrand p Φ Z m s t +
           (filterW Δ t : ℂ) • (locRem h B₂ ℓ R p.N t Z A - locRem h B₁ ℓ R p.N t Z A)) +
          (filterW Δ t : ℂ) • ∑ k ∈ Finset.Ico 1 p.N, ∑ f : Fin k → Finset (Site D L),
            if ¬ chainSupport R Z (List.ofFn f) ⊆ B₁ then
              chainOp h B₂ ℓ R (List.ofFn f) t Z A - chainOp h B₁ ℓ R (List.ofFn f) t Z A
            else 0) := by
      funext t; rw [hpt t, smul_add, smul_add]
    have hint_lr : MeasureTheory.IntegrableOn (fun t : ℝ =>
        (filterW Δ t : ℂ) • locErrIntegrand p Φ Z m s t +
        (filterW Δ t : ℂ) • (locRem h B₂ ℓ R p.N t Z A - locRem h B₁ ℓ R p.N t Z A))
        (Set.Icc (-p.T m) (p.T m)) := hint_loc.add hint_rem
    rw [hfun_eq, MeasureTheory.integral_add hint_lr hint_chain_all,
      MeasureTheory.integral_add hint_loc hint_rem]
    congr 1
    have hsum1 : (fun t : ℝ => (filterW Δ t : ℂ) • ∑ k ∈ Finset.Ico 1 p.N, ∑ f : Fin k → Finset (Site D L),
        if ¬ chainSupport R Z (List.ofFn f) ⊆ B₁ then
          chainOp h B₂ ℓ R (List.ofFn f) t Z A - chainOp h B₁ ℓ R (List.ofFn f) t Z A
        else 0) =
      (fun t : ℝ => ∑ k ∈ Finset.Ico 1 p.N, (filterW Δ t : ℂ) • ∑ f : Fin k → Finset (Site D L),
        if ¬ chainSupport R Z (List.ofFn f) ⊆ B₁ then
          chainOp h B₂ ℓ R (List.ofFn f) t Z A - chainOp h B₁ ℓ R (List.ofFn f) t Z A
        else 0) := funext fun t => Finset.smul_sum
    rw [hsum1, MeasureTheory.integral_finsetSum _ hint_chain_k]
    refine Finset.sum_congr rfl fun k _ => ?_
    have hsum2 : (fun t : ℝ => (filterW Δ t : ℂ) • ∑ f : Fin k → Finset (Site D L),
        if ¬ chainSupport R Z (List.ofFn f) ⊆ B₁ then
          chainOp h B₂ ℓ R (List.ofFn f) t Z A - chainOp h B₁ ℓ R (List.ofFn f) t Z A
        else 0) =
      (fun t : ℝ => ∑ f : Fin k → Finset (Site D L), (filterW Δ t : ℂ) •
        if ¬ chainSupport R Z (List.ofFn f) ⊆ B₁ then
          chainOp h B₂ ℓ R (List.ofFn f) t Z A - chainOp h B₁ ℓ R (List.ofFn f) t Z A
        else 0) := funext fun t => Finset.smul_sum
    rw [hsum2, MeasureTheory.integral_finsetSum _ (fun f _ => hint_chain_kf k f)]
    refine Finset.sum_congr rfl fun f _ => ?_
    by_cases hcond : ¬ chainSupport R Z (List.ofFn f) ⊆ B₁
    · simp only [hcond, ite_true]; rfl
    · simp [hcond]
  rw [hIcc_eq]
  change locErrPiece p Φ Z m s + remDiffPiece p Φ Z m s + _ + tailPiece p Φ Z m s = _
  abel

/-- Collected raw pieces supported on `Y`. -/
def rawBase {α J Δ : ℝ} (p : DyadicParams D α J Δ) (Φ : Interaction D L q)
    (Y : Finset (Site D L)) (s : ℝ) : Operator D L q :=
  ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)),
    if ballSet Z (DyadicParams.r p.m₀) = Y then basePiece p Φ Z s else 0

def rawTail {α J Δ : ℝ} (p : DyadicParams D α J Δ) (Φ : Interaction D L q)
    (Y : Finset (Site D L)) (s : ℝ) : Operator D L q :=
  ∑ m ∈ Finset.Ico p.m₀ (M_L p L),
    ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)),
      if ballSet Z (2 * DyadicParams.r m) = Y then tailPiece p Φ Z m s else 0

def rawLocErr {α J Δ : ℝ} (p : DyadicParams D α J Δ) (Φ : Interaction D L q)
    (Y : Finset (Site D L)) (s : ℝ) : Operator D L q :=
  ∑ m ∈ Finset.Ico p.m₀ (M_L p L),
    ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)),
      if ballSet Z (2 * DyadicParams.r m) = Y then locErrPiece p Φ Z m s else 0

def rawRemDiff {α J Δ : ℝ} (p : DyadicParams D α J Δ) (Φ : Interaction D L q)
    (Y : Finset (Site D L)) (s : ℝ) : Operator D L q :=
  ∑ m ∈ Finset.Ico p.m₀ (M_L p L),
    ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)),
      if ballSet Z (2 * DyadicParams.r m) = Y then remDiffPiece p Φ Z m s else 0

def rawChain {α J Δ : ℝ} (p : DyadicParams D α J Δ) (Φ : Interaction D L q)
    (Y : Finset (Site D L)) (s : ℝ) : Operator D L q :=
  ∑ m ∈ Finset.Ico p.m₀ (M_L p L),
    ∑ k ∈ Finset.Ico 1 p.N,
      ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)),
        ∑ f : Fin k → Finset (Site D L),
          if chainSupport (p.R m) Z (List.ofFn f) = Y ∧
              ¬ chainSupport (p.R m) Z (List.ofFn f) ⊆ ballSet Z (DyadicParams.r m) then
            chainPiece p Φ Z m k f s
          else 0

def rawGenerator {α J Δ : ℝ} (p : DyadicParams D α J Δ) (Φ : Interaction D L q)
    (Y : Finset (Site D L)) (s : ℝ) : Operator D L q :=
  rawBase p Φ Y s + rawTail p Φ Y s + rawLocErr p Φ Y s + rawRemDiff p Φ Y s + rawChain p Φ Y s

def dyadicInteraction (hq : 0 < q) {α J Δ : ℝ} (p : DyadicParams D α J Δ)
    (Φ : Interaction D L q) : Interaction D L q :=
  fun Y s => restrictRaw hq Y (rawGenerator p Φ Y s)

lemma dyadicInteraction_empty (hq : 0 < q) {α J Δ : ℝ} (p : DyadicParams D α J Δ)
    (Φ : Interaction D L q) (s : ℝ) :
    dyadicInteraction hq p Φ ∅ s = 0 := by
  have hZ_ne : ∀ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)), Z.Nonempty := by
    intro Z hZ
    simp only [twoBodyBonds, Finset.mem_filter, Finset.mem_univ, true_and] at hZ
    exact Finset.one_le_card.mp hZ.2.1
  have hball_ne : ∀ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)), ∀ R : ℕ,
      ballSet Z R ≠ ∅ := by
    intro Z hZ R h0
    obtain ⟨z, hz⟩ := hZ_ne Z hZ
    have hmem : z ∈ ballSet Z R := subset_ballSet Z R hz
    rw [h0] at hmem
    exact Finset.notMem_empty z hmem
  have hchain_ne : ∀ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)), ∀ R : ℕ,
      ∀ ws : List (Finset (Site D L)), chainSupport R Z ws ≠ ∅ := by
    intro Z hZ R ws h0
    obtain ⟨z, hz⟩ := hZ_ne Z hZ
    have hmem : z ∈ chainSupport R Z ws :=
      ballSet_subset_chainSupport R Z ws (subset_ballSet Z R hz)
    rw [h0] at hmem
    exact Finset.notMem_empty z hmem
  have h0 : rawGenerator p Φ ∅ s = 0 := by
    unfold rawGenerator rawBase rawTail rawLocErr rawRemDiff rawChain
    have hb : ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)),
        (if ballSet Z (DyadicParams.r p.m₀) = ∅ then basePiece p Φ Z s else 0) = 0 :=
      Finset.sum_eq_zero fun Z hZ => by rw [if_neg (hball_ne Z hZ _)]
    have ht : ∑ m ∈ Finset.Ico p.m₀ (M_L p L),
        ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)),
          (if ballSet Z (2 * DyadicParams.r m) = ∅ then tailPiece p Φ Z m s else 0) = 0 :=
      Finset.sum_eq_zero fun m _ => Finset.sum_eq_zero fun Z hZ => by rw [if_neg (hball_ne Z hZ _)]
    have hl : ∑ m ∈ Finset.Ico p.m₀ (M_L p L),
        ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)),
          (if ballSet Z (2 * DyadicParams.r m) = ∅ then locErrPiece p Φ Z m s else 0) = 0 :=
      Finset.sum_eq_zero fun m _ => Finset.sum_eq_zero fun Z hZ => by rw [if_neg (hball_ne Z hZ _)]
    have hr : ∑ m ∈ Finset.Ico p.m₀ (M_L p L),
        ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)),
          (if ballSet Z (2 * DyadicParams.r m) = ∅ then remDiffPiece p Φ Z m s else 0) = 0 :=
      Finset.sum_eq_zero fun m _ => Finset.sum_eq_zero fun Z hZ => by rw [if_neg (hball_ne Z hZ _)]
    have hc : ∑ m ∈ Finset.Ico p.m₀ (M_L p L), ∑ k ∈ Finset.Ico 1 p.N,
        ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)),
          ∑ f : Fin k → Finset (Site D L),
            (if chainSupport (p.R m) Z (List.ofFn f) = ∅ ∧
                ¬ chainSupport (p.R m) Z (List.ofFn f) ⊆ ballSet Z (DyadicParams.r m) then
              chainPiece p Φ Z m k f s else 0) = 0 :=
      Finset.sum_eq_zero fun m _ => Finset.sum_eq_zero fun k _ =>
        Finset.sum_eq_zero fun Z hZ => Finset.sum_eq_zero fun f _ => by
          rw [if_neg (fun h => hchain_ne Z hZ _ _ h.1)]
    rw [hb, ht, hl, hr, hc]; simp
  simp only [dyadicInteraction, h0]
  exact (restrictCLM hq ∅).map_zero

lemma dyadicInteraction_isSelfAdjoint (hq : 0 < q) {α J Δ : ℝ} (hΔ : 0 < Δ)
    (p : DyadicParams D α J Δ) {Φ : Interaction D L q} (hΦ : TwoBodyPath α J Φ)
    (Y : Finset (Site D L)) {s : ℝ} (hs : s ∈ parameterInterval) :
    IsSelfAdjoint (dyadicInteraction hq p Φ Y s) := by
  refine restrictRaw_isSelfAdjoint hq Y ?_
  have hb : IsSelfAdjoint (rawBase p Φ Y s) := by
    unfold rawBase
    refine isSelfAdjoint_finsetSum _ _ fun Z _ => ?_
    by_cases hcond : ballSet Z (DyadicParams.r p.m₀) = Y
    · rw [if_pos hcond]; exact basePiece_isSelfAdjoint hΔ p hΦ Z hs
    · rw [if_neg hcond]; exact IsSelfAdjoint.zero _
  have ht : IsSelfAdjoint (rawTail p Φ Y s) := by
    unfold rawTail
    refine isSelfAdjoint_finsetSum _ _ fun m _ => isSelfAdjoint_finsetSum _ _ fun Z _ => ?_
    by_cases hcond : ballSet Z (2 * DyadicParams.r m) = Y
    · rw [if_pos hcond]; exact tailPiece_isSelfAdjoint hΔ p hΦ Z m hs
    · rw [if_neg hcond]; exact IsSelfAdjoint.zero _
  have hl : IsSelfAdjoint (rawLocErr p Φ Y s) := by
    unfold rawLocErr
    refine isSelfAdjoint_finsetSum _ _ fun m _ => isSelfAdjoint_finsetSum _ _ fun Z _ => ?_
    by_cases hcond : ballSet Z (2 * DyadicParams.r m) = Y
    · rw [if_pos hcond]; exact locErrPiece_isSelfAdjoint hΔ p hΦ Z m hs
    · rw [if_neg hcond]; exact IsSelfAdjoint.zero _
  have hr : IsSelfAdjoint (rawRemDiff p Φ Y s) := by
    unfold rawRemDiff
    refine isSelfAdjoint_finsetSum _ _ fun m _ => isSelfAdjoint_finsetSum _ _ fun Z _ => ?_
    by_cases hcond : ballSet Z (2 * DyadicParams.r m) = Y
    · rw [if_pos hcond]; exact remDiffPiece_isSelfAdjoint hΔ p hΦ Z m hs
    · rw [if_neg hcond]; exact IsSelfAdjoint.zero _
  have hc : IsSelfAdjoint (rawChain p Φ Y s) := by
    unfold rawChain
    refine isSelfAdjoint_finsetSum _ _ fun m _ => isSelfAdjoint_finsetSum _ _ fun k _ =>
      isSelfAdjoint_finsetSum _ _ fun Z _ => isSelfAdjoint_finsetSum _ _ fun f _ => ?_
    by_cases hcond : chainSupport (p.R m) Z (List.ofFn f) = Y ∧
        ¬ chainSupport (p.R m) Z (List.ofFn f) ⊆ ballSet Z (DyadicParams.r m)
    · rw [if_pos hcond]; exact chainPiece_isSelfAdjoint hΔ p hΦ Z m k f hs
    · rw [if_neg hcond]; exact IsSelfAdjoint.zero _
  exact (((hb.add ht).add hl).add hr).add hc

lemma dyadicInteraction_continuousOn (hq : 0 < q) {α J Δ : ℝ} (hΔ : 0 < Δ) (hJ : 0 < J)
    (p : DyadicParams D α J Δ) {Φ : Interaction D L q} (hΦ : TwoBodyPath α J Φ)
    (Y : Finset (Site D L)) :
    ContinuousOn (dyadicInteraction hq p Φ Y) parameterInterval := by
  have hraw : ContinuousOn (rawGenerator p Φ Y) parameterInterval := by
    have hb : ContinuousOn (rawBase p Φ Y) parameterInterval :=
      continuousOn_finsetSum _ fun Z _ => by
        by_cases hcond : ballSet Z (DyadicParams.r p.m₀) = Y
        · simp only [if_pos hcond]; exact basePiece_continuousOn hΔ hJ p hΦ Z
        · simp only [if_neg hcond]; exact continuousOn_const
    have ht : ContinuousOn (rawTail p Φ Y) parameterInterval :=
      continuousOn_finsetSum _ fun m _ => continuousOn_finsetSum _ fun Z _ => by
        by_cases hcond : ballSet Z (2 * DyadicParams.r m) = Y
        · simp only [if_pos hcond]; exact tailPiece_continuousOn hΔ hJ p hΦ Z m
        · simp only [if_neg hcond]; exact continuousOn_const
    have hl : ContinuousOn (rawLocErr p Φ Y) parameterInterval :=
      continuousOn_finsetSum _ fun m _ => continuousOn_finsetSum _ fun Z _ => by
        by_cases hcond : ballSet Z (2 * DyadicParams.r m) = Y
        · simp only [if_pos hcond]; exact locErrPiece_continuousOn hΔ p hΦ Z m
        · simp only [if_neg hcond]; exact continuousOn_const
    have hr : ContinuousOn (rawRemDiff p Φ Y) parameterInterval :=
      continuousOn_finsetSum _ fun m _ => continuousOn_finsetSum _ fun Z _ => by
        by_cases hcond : ballSet Z (2 * DyadicParams.r m) = Y
        · simp only [if_pos hcond]; exact remDiffPiece_continuousOn hΔ p hΦ Z m
        · simp only [if_neg hcond]; exact continuousOn_const
    have hc : ContinuousOn (rawChain p Φ Y) parameterInterval :=
      continuousOn_finsetSum _ fun m _ => continuousOn_finsetSum _ fun k _ =>
        continuousOn_finsetSum _ fun Z _ => continuousOn_finsetSum _ fun f _ => by
          by_cases hcond : chainSupport (p.R m) Z (List.ofFn f) = Y ∧
              ¬ chainSupport (p.R m) Z (List.ofFn f) ⊆ ballSet Z (DyadicParams.r m)
          · simp only [if_pos hcond]; exact chainPiece_continuousOn hΔ p hΦ Z m k f
          · simp only [if_neg hcond]; exact continuousOn_const
    exact (((hb.add ht).add hl).add hr).add hc
  exact (restrictCLM hq Y).continuous.comp_continuousOn hraw

lemma rawGenerator_isSupportedOn (hq : 0 < q) {α J Δ : ℝ} (hΔ : 0 < Δ)
    (p : DyadicParams D α J Δ) {Φ : Interaction D L q} (hΦ : TwoBodyPath α J Φ)
    (Y : Finset (Site D L)) {s : ℝ} (hs : s ∈ parameterInterval) :
    IsSupportedOn Y (rawGenerator p Φ Y s) := by
  have hb : IsSupportedOn Y (rawBase p Φ Y s) := isSupportedOn_sum _ fun Z _ => by
    by_cases hcond : ballSet Z (DyadicParams.r p.m₀) = Y
    · rw [if_pos hcond, ← hcond]; exact basePiece_isSupportedOn hq hΔ p hΦ Z hs
    · rw [if_neg hcond]; exact isSupportedOn_zero Y
  have ht : IsSupportedOn Y (rawTail p Φ Y s) :=
    isSupportedOn_sum _ fun m _ => isSupportedOn_sum _ fun Z _ => by
      by_cases hcond : ballSet Z (2 * DyadicParams.r m) = Y
      · rw [if_pos hcond, ← hcond]; exact tailPiece_isSupportedOn hq hΔ p hΦ Z m hs
      · rw [if_neg hcond]; exact isSupportedOn_zero Y
  have hl : IsSupportedOn Y (rawLocErr p Φ Y s) :=
    isSupportedOn_sum _ fun m _ => isSupportedOn_sum _ fun Z _ => by
      by_cases hcond : ballSet Z (2 * DyadicParams.r m) = Y
      · rw [if_pos hcond, ← hcond]; exact locErrPiece_isSupportedOn hq hΔ p hΦ Z m hs
      · rw [if_neg hcond]; exact isSupportedOn_zero Y
  have hr : IsSupportedOn Y (rawRemDiff p Φ Y s) :=
    isSupportedOn_sum _ fun m _ => isSupportedOn_sum _ fun Z _ => by
      by_cases hcond : ballSet Z (2 * DyadicParams.r m) = Y
      · rw [if_pos hcond, ← hcond]; exact remDiffPiece_isSupportedOn hq hΔ p hΦ Z m hs
      · rw [if_neg hcond]; exact isSupportedOn_zero Y
  have hc : IsSupportedOn Y (rawChain p Φ Y s) :=
    isSupportedOn_sum _ fun m _ => isSupportedOn_sum _ fun k _ =>
      isSupportedOn_sum _ fun Z _ => isSupportedOn_sum _ fun f _ => by
        by_cases hcond : chainSupport (p.R m) Z (List.ofFn f) = Y ∧
            ¬ chainSupport (p.R m) Z (List.ofFn f) ⊆ ballSet Z (DyadicParams.r m)
        · rw [if_pos hcond, ← hcond.1]; exact chainPiece_isSupportedOn hq hΔ p hΦ Z m k f hs
        · rw [if_neg hcond]; exact isSupportedOn_zero Y
  exact isSupportedOn_add (isSupportedOn_add (isSupportedOn_add (isSupportedOn_add hb ht) hl) hr) hc

private lemma telescope_Ico {G : Type*} [AddCommGroup G] (F : ℕ → G) {a b : ℕ} (hab : a ≤ b) :
    F a + ∑ m ∈ Finset.Ico a b, (F (m + 1) - F m) = F b := by
  induction b with
  | zero =>
    have ha : a = 0 := Nat.eq_zero_of_le_zero hab
    subst ha; simp
  | succ b ih =>
    by_cases hle : a ≤ b
    · rw [Finset.sum_Ico_succ_top hle, ← add_assoc, ih hle]; abel
    · have ha : a = b + 1 := by omega
      subst ha; simp

lemma hamiltonian_dyadicInteraction_eq (hq : 0 < q) {α J Δ : ℝ} (hΔ : 0 < Δ)
    (p : DyadicParams D α J Δ) {Φ : Interaction D L q} (hΦ : TwoBodyPath α J Φ)
    {s : ℝ} (hs : s ∈ parameterInterval) :
    hamiltonian (dyadicInteraction hq p Φ) s =
      ∫ t : ℝ, (filterW Δ t : ℂ) •
        evolve (hamiltonian Φ s) t
          (∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)), hDerivOp Φ s Z) := by
  have hraw_eq : hamiltonian (dyadicInteraction hq p Φ) s =
      ∑ Y : Finset (Site D L), rawGenerator p Φ Y s := by
    unfold hamiltonian dyadicInteraction
    refine Finset.sum_congr rfl fun Y _ => ?_
    exact (isSupportedOn_iff hq).mp (rawGenerator_isSupportedOn hq hΔ p hΦ Y hs)
  rw [hraw_eq]
  unfold rawGenerator
  simp only [Finset.sum_add_distrib]
  have hS_base : ∑ Y : Finset (Site D L), rawBase p Φ Y s =
      ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)), basePiece p Φ Z s := by
    unfold rawBase
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun Z _ => by simp
  have hS_tail : ∑ Y : Finset (Site D L), rawTail p Φ Y s =
      ∑ m ∈ Finset.Ico p.m₀ (M_L p L),
        ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)), tailPiece p Φ Z m s := by
    unfold rawTail
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun m _ => ?_
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun Z _ => by simp
  have hS_loc : ∑ Y : Finset (Site D L), rawLocErr p Φ Y s =
      ∑ m ∈ Finset.Ico p.m₀ (M_L p L),
        ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)), locErrPiece p Φ Z m s := by
    unfold rawLocErr
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun m _ => ?_
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun Z _ => by simp
  have hS_rem : ∑ Y : Finset (Site D L), rawRemDiff p Φ Y s =
      ∑ m ∈ Finset.Ico p.m₀ (M_L p L),
        ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)), remDiffPiece p Φ Z m s := by
    unfold rawRemDiff
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun m _ => ?_
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun Z _ => by simp
  have hS_chain : ∑ Y : Finset (Site D L), rawChain p Φ Y s =
      ∑ m ∈ Finset.Ico p.m₀ (M_L p L),
        ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)),
          ∑ k ∈ Finset.Ico 1 p.N, ∑ f : Fin k → Finset (Site D L),
            if ¬ chainSupport (p.R m) Z (List.ofFn f) ⊆ ballSet Z (DyadicParams.r m) then
              chainPiece p Φ Z m k f s
            else 0 := by
    unfold rawChain
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun m _ => ?_
    rw [Finset.sum_comm]
    trans (∑ k ∈ Finset.Ico 1 p.N, ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)),
        ∑ f : Fin k → Finset (Site D L),
          if ¬ chainSupport (p.R m) Z (List.ofFn f) ⊆ ballSet Z (DyadicParams.r m) then
            chainPiece p Φ Z m k f s
          else 0)
    · refine Finset.sum_congr rfl fun k _ => ?_
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun Z _ => ?_
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun f _ => ?_
      by_cases hcond : ¬ chainSupport (p.R m) Z (List.ofFn f) ⊆ ballSet Z (DyadicParams.r m)
      · simp [hcond]
      · simp [hcond]
    · exact Finset.sum_comm
  rw [hS_base, hS_tail, hS_loc, hS_rem, hS_chain]
  have hcomb : (∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)), basePiece p Φ Z s) +
      (∑ m ∈ Finset.Ico p.m₀ (M_L p L), ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)), tailPiece p Φ Z m s) +
      (∑ m ∈ Finset.Ico p.m₀ (M_L p L), ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)), locErrPiece p Φ Z m s) +
      (∑ m ∈ Finset.Ico p.m₀ (M_L p L), ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)), remDiffPiece p Φ Z m s) +
      (∑ m ∈ Finset.Ico p.m₀ (M_L p L), ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)),
        ∑ k ∈ Finset.Ico 1 p.N, ∑ f : Fin k → Finset (Site D L),
          if ¬ chainSupport (p.R m) Z (List.ofFn f) ⊆ ballSet Z (DyadicParams.r m) then
            chainPiece p Φ Z m k f s
          else 0) =
      ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)),
        (basePiece p Φ Z s + ∑ m ∈ Finset.Ico p.m₀ (M_L p L),
          (tailPiece p Φ Z m s + locErrPiece p Φ Z m s + remDiffPiece p Φ Z m s +
            ∑ k ∈ Finset.Ico 1 p.N, ∑ f : Fin k → Finset (Site D L),
              if ¬ chainSupport (p.R m) Z (List.ofFn f) ⊆ ballSet Z (DyadicParams.r m) then
                chainPiece p Φ Z m k f s
              else 0)) := by
    simp only [Finset.sum_add_distrib]
    have hsw1 : ∑ m ∈ Finset.Ico p.m₀ (M_L p L), ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)),
        tailPiece p Φ Z m s =
        ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)), ∑ m ∈ Finset.Ico p.m₀ (M_L p L),
          tailPiece p Φ Z m s := Finset.sum_comm
    have hsw2 : ∑ m ∈ Finset.Ico p.m₀ (M_L p L), ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)),
        locErrPiece p Φ Z m s =
        ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)), ∑ m ∈ Finset.Ico p.m₀ (M_L p L),
          locErrPiece p Φ Z m s := Finset.sum_comm
    have hsw3 : ∑ m ∈ Finset.Ico p.m₀ (M_L p L), ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)),
        remDiffPiece p Φ Z m s =
        ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)), ∑ m ∈ Finset.Ico p.m₀ (M_L p L),
          remDiffPiece p Φ Z m s := Finset.sum_comm
    have hsw4 : ∑ m ∈ Finset.Ico p.m₀ (M_L p L), ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)),
        (∑ k ∈ Finset.Ico 1 p.N, ∑ f : Fin k → Finset (Site D L),
          if ¬ chainSupport (p.R m) Z (List.ofFn f) ⊆ ballSet Z (DyadicParams.r m) then
            chainPiece p Φ Z m k f s else 0) =
        ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)), ∑ m ∈ Finset.Ico p.m₀ (M_L p L),
          (∑ k ∈ Finset.Ico 1 p.N, ∑ f : Fin k → Finset (Site D L),
            if ¬ chainSupport (p.R m) Z (List.ofFn f) ⊆ ballSet Z (DyadicParams.r m) then
              chainPiece p Φ Z m k f s else 0) := Finset.sum_comm
    rw [hsw1, hsw2, hsw3, hsw4]
    abel
  rw [hcomb]
  have htele : ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)),
      (basePiece p Φ Z s + ∑ m ∈ Finset.Ico p.m₀ (M_L p L),
        (tailPiece p Φ Z m s + locErrPiece p Φ Z m s + remDiffPiece p Φ Z m s +
          ∑ k ∈ Finset.Ico 1 p.N, ∑ f : Fin k → Finset (Site D L),
            if ¬ chainSupport (p.R m) Z (List.ofFn f) ⊆ ballSet Z (DyadicParams.r m) then
              chainPiece p Φ Z m k f s
            else 0)) =
      ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)),
        ∫ t : ℝ, (filterW Δ t : ℂ) • evolve (hamiltonian Φ s) t (hDerivOp Φ s Z) := by
    refine Finset.sum_congr rfl fun Z hZ => ?_
    let F : ℕ → Operator D L q := fun m =>
      ∫ t : ℝ, (filterW Δ t : ℂ) •
        evolve (ballHam (hOp Φ s) (ballSet Z (DyadicParams.r m))) t (hDerivOp Φ s Z)
    have hstep : ∀ m ∈ Finset.Ico p.m₀ (M_L p L),
        tailPiece p Φ Z m s + locErrPiece p Φ Z m s + remDiffPiece p Φ Z m s +
          (∑ k ∈ Finset.Ico 1 p.N, ∑ f : Fin k → Finset (Site D L),
            if ¬ chainSupport (p.R m) Z (List.ofFn f) ⊆ ballSet Z (DyadicParams.r m) then
              chainPiece p Φ Z m k f s
            else 0) = F (m + 1) - F m :=
      fun m hm => (scale_diff_eq hΔ p hΦ Z (Finset.mem_Ico.mp hm).1 hs).symm
    rw [Finset.sum_congr rfl hstep]
    change F p.m₀ + ∑ m ∈ Finset.Ico p.m₀ (M_L p L), (F (m + 1) - F m) = _
    rw [telescope_Ico F (show p.m₀ ≤ M_L p L from le_max_left _ _)]
    dsimp only [F]
    rw [ballSet_r_M_L_eq_univ p hZ, hamiltonian_eq_ballHam_univ hΦ hs]
  rw [htele]
  have hH_sa : IsSelfAdjoint (hamiltonian Φ s) := by
    rw [hamiltonian_eq_ballHam_univ hΦ hs]
    exact ballHam_isSelfAdjoint (hOp_isSelfAdjoint hΦ hs) Finset.univ
  rw [← MeasureTheory.integral_finsetSum _ (fun Z _ => spectral_flow_integrable hΔ hH_sa)]
  refine MeasureTheory.integral_congr_ae (Filter.Eventually.of_forall fun t => ?_)
  dsimp only
  rw [← Finset.smul_sum]
  congr 1
  unfold evolve
  simp only [Finset.mul_sum, Finset.sum_mul]

end DyadicPieces

section MomentBounds

/-- Unified ball-piece polynomial moment bound for radius `R_ball ≥ 1`. -/
lemma ball_piece_moment_le {α J Δ : ℝ} (hJ : 0 < J) (p : DyadicParams D α J Δ)
    {h' : Finset (Site D L) → Operator D L q}
    (hh'_norm : ∀ X, ‖h' X‖ ≤ J * (1 + (diameter X : ℝ)) ^ (-α))
    {R_ball : ℕ} (hR : 1 ≤ R_ball) (x : Site D L)
    {a : Finset (Site D L) → ℝ} {E : ℝ} (hE_nn : 0 ≤ E)
    (ha : ∀ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)), a Z ≤ E * ‖h' Z‖) :
    ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)),
      (if x ∈ ballSet Z R_ball then
        ((ballSet Z R_ball).card : ℝ) * (1 + (diameter (ballSet Z R_ball) : ℝ)) ^ p.β * a Z
      else 0) ≤
    (2 * (3 : ℝ) ^ (2 * D) * (2 : ℝ) ^ p.β * J * (p.C_αβ + p.C_α)) *
      (R_ball : ℝ) ^ (2 * (D : ℝ) + p.β) * E := by
  have hβ_pos : 0 < p.β := by rw [p.hβ_eq]; norm_num
  have hβ_le1 : p.β ≤ 1 := by rw [p.hβ_eq]; norm_num
  have hR_ge1 : (1 : ℝ) ≤ (R_ball : ℝ) := by exact_mod_cast hR
  have hR_pos : (0 : ℝ) < (R_ball : ℝ) := lt_of_lt_of_le zero_lt_one hR_ge1
  have h2R1 : (2 * (R_ball : ℝ) + 1) ≤ 3 * (R_ball : ℝ) := by linarith
  have hball_x_card : ((ball x R_ball).card : ℝ) ≤ (3 * (R_ball : ℝ)) ^ D := by
    have h1 : ((ball x R_ball).card : ℝ) ≤ (2 * (R_ball : ℝ) + 1) ^ D := by
      exact_mod_cast card_ball_le x R_ball
    exact le_trans h1 (pow_le_pow_left₀ (by positivity) h2R1 D)
  set S_x := (twoBodyBonds (Finset.univ : Finset (Site D L))).filter (fun Z => x ∈ ballSet Z R_ball)
  have hS_sub : S_x ⊆ (ball x R_ball).biUnion (fun z =>
      (Finset.univ : Finset (Finset (Site D L))).filter (fun Z => z ∈ Z ∧ Z.card ≤ 2)) := by
    intro Z hZ
    rw [Finset.mem_filter] at hZ
    have hZcard : Z.card ≤ 2 := by
      have h1 := hZ.1
      simp only [twoBodyBonds, Finset.mem_filter, Finset.mem_univ, true_and] at h1
      exact h1.2.2
    rw [mem_ballSet] at hZ
    rcases hZ.2 with ⟨z, hzZ, hd⟩
    refine Finset.mem_biUnion.mpr ⟨z, ?_, Finset.mem_filter.mpr ⟨Finset.mem_univ _, hzZ, hZcard⟩⟩
    rw [mem_ball, Lattice.dist_comm]; exact hd
  have hsum_α : ∑ Z ∈ S_x, (1 + (diameter Z : ℝ)) ^ (-α) ≤ (3 * (R_ball : ℝ)) ^ D * p.C_α := by
    calc
      ∑ Z ∈ S_x, (1 + (diameter Z : ℝ)) ^ (-α)
          ≤ ∑ Z ∈ (ball x R_ball).biUnion (fun z =>
              (Finset.univ : Finset (Finset (Site D L))).filter (fun Z => z ∈ Z ∧ Z.card ≤ 2)),
              (1 + (diameter Z : ℝ)) ^ (-α) :=
            Finset.sum_le_sum_of_subset_of_nonneg hS_sub (fun _ _ _ => by positivity)
      _ ≤ ∑ z ∈ ball x R_ball, ∑ Z ∈ (Finset.univ : Finset (Finset (Site D L))).filter
            (fun Z => z ∈ Z ∧ Z.card ≤ 2), (1 + (diameter Z : ℝ)) ^ (-α) :=
            sum_biUnion_le_of_nonneg (fun _ => by positivity)
      _ ≤ ∑ _z ∈ ball x R_ball, p.C_α := Finset.sum_le_sum fun z _ => p.hC_α L z
      _ = ((ball x R_ball).card : ℝ) * p.C_α := by simp
      _ ≤ (3 * (R_ball : ℝ)) ^ D * p.C_α := mul_le_mul_of_nonneg_right hball_x_card p.hC_α_pos.le
  have hsum_αβ : ∑ Z ∈ S_x, (1 + (diameter Z : ℝ)) ^ (-(α - p.β)) ≤
      (3 * (R_ball : ℝ)) ^ D * p.C_αβ := by
    calc
      ∑ Z ∈ S_x, (1 + (diameter Z : ℝ)) ^ (-(α - p.β))
          ≤ ∑ Z ∈ (ball x R_ball).biUnion (fun z =>
              (Finset.univ : Finset (Finset (Site D L))).filter (fun Z => z ∈ Z ∧ Z.card ≤ 2)),
              (1 + (diameter Z : ℝ)) ^ (-(α - p.β)) :=
            Finset.sum_le_sum_of_subset_of_nonneg hS_sub (fun _ _ _ => by positivity)
      _ ≤ ∑ z ∈ ball x R_ball, ∑ Z ∈ (Finset.univ : Finset (Finset (Site D L))).filter
            (fun Z => z ∈ Z ∧ Z.card ≤ 2), (1 + (diameter Z : ℝ)) ^ (-(α - p.β)) :=
            sum_biUnion_le_of_nonneg (fun _ => by positivity)
      _ ≤ ∑ _z ∈ ball x R_ball, p.C_αβ := Finset.sum_le_sum fun z _ => p.hC_αβ L z
      _ = ((ball x R_ball).card : ℝ) * p.C_αβ := by simp
      _ ≤ (3 * (R_ball : ℝ)) ^ D * p.C_αβ := mul_le_mul_of_nonneg_right hball_x_card p.hC_αβ_pos.le
  rw [← Finset.sum_filter]
  have hterm : ∀ Z ∈ S_x,
      ((ballSet Z R_ball).card : ℝ) * (1 + (diameter (ballSet Z R_ball) : ℝ)) ^ p.β * a Z ≤
      (2 * (3 * (R_ball : ℝ)) ^ D * E * J) *
        ((1 + (diameter Z : ℝ)) ^ (-(α - p.β)) + (2 * (R_ball : ℝ)) ^ p.β * (1 + (diameter Z : ℝ)) ^ (-α)) := by
    intro Z hZ
    have hZtb : Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)) := (Finset.mem_filter.mp hZ).1
    have hZcard : Z.card ≤ 2 := by
      simp only [twoBodyBonds, Finset.mem_filter, Finset.mem_univ, true_and] at hZtb
      exact hZtb.2.2
    have hcard : ((ballSet Z R_ball).card : ℝ) ≤ 2 * (3 * (R_ball : ℝ)) ^ D := by
      have h1 : (ballSet Z R_ball).card ≤ 2 * (2 * R_ball + 1) ^ D :=
        le_trans (card_ballSet_le Z R_ball) (Nat.mul_le_mul_right _ hZcard)
      have h2 : ((ballSet Z R_ball).card : ℝ) ≤ 2 * (2 * (R_ball : ℝ) + 1) ^ D := by exact_mod_cast h1
      exact le_trans h2 (mul_le_mul_of_nonneg_left (pow_le_pow_left₀ (by positivity) h2R1 D) (by norm_num))
    have hdiam : (1 + (diameter (ballSet Z R_ball) : ℝ)) ^ p.β ≤
        (1 + (diameter Z : ℝ)) ^ p.β + (2 * (R_ball : ℝ)) ^ p.β := by
      have hd1 : (1 + (diameter (ballSet Z R_ball) : ℝ)) ≤
          (1 + (diameter Z : ℝ)) + 2 * (R_ball : ℝ) := by
        have hd0 : (diameter (ballSet Z R_ball) : ℝ) ≤ (diameter Z : ℝ) + 2 * (R_ball : ℝ) := by
          exact_mod_cast diameter_ballSet Z R_ball
        linarith
      exact le_trans (Real.rpow_le_rpow (by positivity) hd1 hβ_pos.le)
        (rpow_add_le_add_rpow (by positivity) (by positivity) hβ_pos hβ_le1)
    have haZ : a Z ≤ E * (J * (1 + (diameter Z : ℝ)) ^ (-α)) :=
      le_trans (ha Z hZtb) (mul_le_mul_of_nonneg_left (hh'_norm Z) hE_nn)
    have hprod_rpow : (1 + (diameter Z : ℝ)) ^ p.β * (1 + (diameter Z : ℝ)) ^ (-α) =
        (1 + (diameter Z : ℝ)) ^ (-(α - p.β)) := by
      rw [← Real.rpow_add (by positivity)]; congr 1; ring
    have h1 : ((ballSet Z R_ball).card : ℝ) * (1 + (diameter (ballSet Z R_ball) : ℝ)) ^ p.β * a Z ≤
        ((ballSet Z R_ball).card : ℝ) * (1 + (diameter (ballSet Z R_ball) : ℝ)) ^ p.β *
          (E * (J * (1 + (diameter Z : ℝ)) ^ (-α))) :=
      mul_le_mul_of_nonneg_left haZ (by positivity)
    have h2 : ((ballSet Z R_ball).card : ℝ) * (1 + (diameter (ballSet Z R_ball) : ℝ)) ^ p.β *
          (E * (J * (1 + (diameter Z : ℝ)) ^ (-α))) ≤
        (2 * (3 * (R_ball : ℝ)) ^ D) * ((1 + (diameter Z : ℝ)) ^ p.β + (2 * (R_ball : ℝ)) ^ p.β) *
          (E * (J * (1 + (diameter Z : ℝ)) ^ (-α))) :=
      mul_le_mul_of_nonneg_right
        (mul_le_mul hcard hdiam (by positivity) (by positivity)) (by positivity)
    refine le_trans h1 (le_trans h2 ?_)
    have heq : (2 * (3 * (R_ball : ℝ)) ^ D) * ((1 + (diameter Z : ℝ)) ^ p.β + (2 * (R_ball : ℝ)) ^ p.β) *
        (E * (J * (1 + (diameter Z : ℝ)) ^ (-α))) =
        (2 * (3 * (R_ball : ℝ)) ^ D * E * J) *
          ((1 + (diameter Z : ℝ)) ^ p.β * (1 + (diameter Z : ℝ)) ^ (-α) +
            (2 * (R_ball : ℝ)) ^ p.β * (1 + (diameter Z : ℝ)) ^ (-α)) := by ring
    rw [heq, hprod_rpow]
  have h2R_ge1 : (1 : ℝ) ≤ (2 * (R_ball : ℝ)) ^ p.β :=
    Real.one_le_rpow (by linarith) hβ_pos.le
  have hrpow_id : (R_ball : ℝ) ^ D * (R_ball : ℝ) ^ D * (R_ball : ℝ) ^ p.β =
      (R_ball : ℝ) ^ (2 * (D : ℝ) + p.β) := by
    rw [← Real.rpow_natCast (R_ball : ℝ) D, ← Real.rpow_add hR_pos, ← Real.rpow_add hR_pos]
    congr 1; ring
  calc
    ∑ Z ∈ S_x, ((ballSet Z R_ball).card : ℝ) * (1 + (diameter (ballSet Z R_ball) : ℝ)) ^ p.β * a Z
        ≤ ∑ Z ∈ S_x, (2 * (3 * (R_ball : ℝ)) ^ D * E * J) *
            ((1 + (diameter Z : ℝ)) ^ (-(α - p.β)) + (2 * (R_ball : ℝ)) ^ p.β * (1 + (diameter Z : ℝ)) ^ (-α)) :=
          Finset.sum_le_sum hterm
    _ = (2 * (3 * (R_ball : ℝ)) ^ D * E * J) *
          ((∑ Z ∈ S_x, (1 + (diameter Z : ℝ)) ^ (-(α - p.β))) +
            (2 * (R_ball : ℝ)) ^ p.β * (∑ Z ∈ S_x, (1 + (diameter Z : ℝ)) ^ (-α))) := by
          rw [← Finset.mul_sum, Finset.sum_add_distrib, ← Finset.mul_sum]
    _ ≤ (2 * (3 * (R_ball : ℝ)) ^ D * E * J) *
          ((3 * (R_ball : ℝ)) ^ D * p.C_αβ + (2 * (R_ball : ℝ)) ^ p.β * ((3 * (R_ball : ℝ)) ^ D * p.C_α)) := by
          gcongr
    _ ≤ (2 * (3 * (R_ball : ℝ)) ^ D * E * J) *
          ((2 * (R_ball : ℝ)) ^ p.β * ((3 * (R_ball : ℝ)) ^ D * p.C_αβ) +
            (2 * (R_ball : ℝ)) ^ p.β * ((3 * (R_ball : ℝ)) ^ D * p.C_α)) := by
          have hle1 : (3 * (R_ball : ℝ)) ^ D * p.C_αβ ≤
              (2 * (R_ball : ℝ)) ^ p.β * ((3 * (R_ball : ℝ)) ^ D * p.C_αβ) :=
            le_mul_of_one_le_left (by have := p.hC_αβ_pos; positivity) h2R_ge1
          gcongr
    _ = (2 * (3 : ℝ) ^ (2 * D) * (2 : ℝ) ^ p.β * J * (p.C_αβ + p.C_α)) *
          ((R_ball : ℝ) ^ D * (R_ball : ℝ) ^ D * (R_ball : ℝ) ^ p.β) * E := by
          have h3 : (3 : ℝ) ^ (2 * D) = (3 : ℝ) ^ D * (3 : ℝ) ^ D := by rw [two_mul, pow_add]
          rw [mul_pow, Real.mul_rpow (by norm_num : (0 : ℝ) ≤ 2) hR_pos.le, h3]
          ring
    _ = (2 * (3 : ℝ) ^ (2 * D) * (2 : ℝ) ^ p.β * J * (p.C_αβ + p.C_α)) *
          (R_ball : ℝ) ^ (2 * (D : ℝ) + p.β) * E := by rw [hrpow_id]

private lemma K_ball_nonneg {α J Δ : ℝ} (hJ : 0 < J) (p : DyadicParams D α J Δ) :
    0 ≤ 2 * (3 : ℝ) ^ (2 * D) * (2 : ℝ) ^ p.β * J * (p.C_αβ + p.C_α) := by
  have := p.hC_α_pos; have := p.hC_αβ_pos; positivity

lemma base_moment_bound {α J Δ : ℝ} (hJ : 0 < J) (hΔ : 0 < Δ) (p : DyadicParams D α J Δ) :
    ∃ C_base : ℝ, 0 ≤ C_base ∧
      ∀ (L : ℕ) (Φ : Interaction D L q) (_hΦ : TwoBodyPath α J Φ)
        (s : ℝ) (_hs : s ∈ parameterInterval) (x : Site D L),
        ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)),
          (if x ∈ ballSet Z (DyadicParams.r p.m₀) then
            ((ballSet Z (DyadicParams.r p.m₀)).card : ℝ) *
              (1 + (diameter (ballSet Z (DyadicParams.r p.m₀)) : ℝ)) ^ p.β *
              ‖basePiece p Φ Z s‖
          else 0) ≤ C_base := by
  let K_ball := 2 * (3 : ℝ) ^ (2 * D) * (2 : ℝ) ^ p.β * J * (p.C_αβ + p.C_α)
  refine ⟨K_ball * (DyadicParams.r p.m₀ : ℝ) ^ (2 * (D : ℝ) + p.β) * p.W_L1, ?_, ?_⟩
  · have := K_ball_nonneg hJ p; have := p.hW_L1_nn; positivity
  · intro L Φ hΦ s hs x
    refine ball_piece_moment_le hJ p (hDerivOp_norm_le hΦ hs) Nat.one_le_two_pow x p.hW_L1_nn ?_
    intro Z _
    have hsa := ballHam_isSelfAdjoint (hOp_isSelfAdjoint hΦ hs) (ballSet Z (DyadicParams.r p.m₀))
    have h1 := norm_setIntegral_filterW_le_W_L1 hΔ MeasurableSet.univ (norm_nonneg (hDerivOp Φ s Z))
      (F := fun t => evolve (ballHam (hOp Φ s) (ballSet Z (DyadicParams.r p.m₀))) t (hDerivOp Φ s Z))
      (fun t _ => by rw [norm_evolve hsa])
    simpa [basePiece, MeasureTheory.setIntegral_univ, p.hW_L1_eq] using h1

lemma tail_moment_bound {α J Δ : ℝ} (hJ : 0 < J) (hΔ : 0 < Δ) (p : DyadicParams D α J Δ) :
    ∃ C_tail : ℝ, 0 ≤ C_tail ∧
      ∀ (L : ℕ) (Φ : Interaction D L q) (_hΦ : TwoBodyPath α J Φ)
        (s : ℝ) (_hs : s ∈ parameterInterval) (m : ℕ) (_hm : p.m₀ ≤ m) (x : Site D L),
        ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)),
          (if x ∈ ballSet Z (2 * DyadicParams.r m) then
            ((ballSet Z (2 * DyadicParams.r m)).card : ℝ) *
              (1 + (diameter (ballSet Z (2 * DyadicParams.r m)) : ℝ)) ^ p.β *
              ‖tailPiece p Φ Z m s‖
          else 0) ≤ C_tail * (DyadicParams.r m : ℝ) ^ (-(1 : ℝ)) := by
  let K_ball := 2 * (3 : ℝ) ^ (2 * D) * (2 : ℝ) ^ p.β * J * (p.C_αβ + p.C_α)
  let C_tail := K_ball * (2 : ℝ) ^ (2 * (D : ℝ) + p.β) * (2 * p.C_W_tail)
  refine ⟨C_tail, ?_, ?_⟩
  · have := K_ball_nonneg hJ p; have := p.hC_W_tail_pos; positivity
  · intro L Φ hΦ s hs m _ x
    have hR1 : 1 ≤ 2 * DyadicParams.r m := by
      have : 1 ≤ DyadicParams.r m := Nat.one_le_two_pow; omega
    set E := 2 * p.C_W_tail * (DyadicParams.r m : ℝ) ^ (-(p.ε * (p.M_W : ℝ)))
    have hE_nn : 0 ≤ E := by have := p.hC_W_tail_pos; positivity
    have hha : ∀ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)),
        ‖tailPiece p Φ Z m s‖ ≤ E * ‖hDerivOp Φ s Z‖ := by
      intro Z _
      have hsa1 := ballHam_isSelfAdjoint (hOp_isSelfAdjoint hΦ hs) (ballSet Z (DyadicParams.r m))
      have hsa2 := ballHam_isSelfAdjoint (hOp_isSelfAdjoint hΦ hs) (ballSet Z (2 * DyadicParams.r m))
      have h1 := norm_setIntegral_filterW_le hΔ (measurableSet_tail (p.T m))
        (M := 2 * ‖hDerivOp Φ s Z‖)
        (F := fun t => evolve (ballHam (hOp Φ s) (ballSet Z (2 * DyadicParams.r m))) t (hDerivOp Φ s Z) -
          evolve (ballHam (hOp Φ s) (ballSet Z (DyadicParams.r m))) t (hDerivOp Φ s Z))
        (fun t _ => by
          calc
            ‖evolve _ t (hDerivOp Φ s Z) - evolve _ t (hDerivOp Φ s Z)‖
                ≤ ‖evolve _ t (hDerivOp Φ s Z)‖ + ‖evolve _ t (hDerivOp Φ s Z)‖ := norm_sub_le _ _
            _ = ‖hDerivOp Φ s Z‖ + ‖hDerivOp Φ s Z‖ := by rw [norm_evolve hsa2, norm_evolve hsa1]
            _ = 2 * ‖hDerivOp Φ s Z‖ := by ring)
      have hW := p.hC_W_tail (p.T m) (p.T_ge_one m)
      have hTr : (p.T m) ^ (-(p.M_W : ℝ)) = (DyadicParams.r m : ℝ) ^ (-(p.ε * (p.M_W : ℝ))) := by
        rw [p.T_eq_r_rpow m, ← Real.rpow_mul (DyadicParams.r_pos m).le]; congr 1; ring
      rw [hTr] at hW
      calc
        ‖tailPiece p Φ Z m s‖ ≤ (∫ t in {t : ℝ | p.T m < |t|}, |filterW Δ t|) * (2 * ‖hDerivOp Φ s Z‖) := h1
        _ ≤ (p.C_W_tail * (DyadicParams.r m : ℝ) ^ (-(p.ε * (p.M_W : ℝ)))) * (2 * ‖hDerivOp Φ s Z‖) := by gcongr
        _ = E * ‖hDerivOp Φ s Z‖ := by dsimp only [E]; ring
    have hbm := ball_piece_moment_le hJ p (hDerivOp_norm_le hΦ hs) hR1 x hE_nn hha
    have hr_pos := DyadicParams.r_pos m
    have hr_ge1 := DyadicParams.r_ge_one m
    have hcast : ((2 * DyadicParams.r m : ℕ) : ℝ) ^ (2 * (D : ℝ) + p.β) =
        (2 : ℝ) ^ (2 * (D : ℝ) + p.β) * (DyadicParams.r m : ℝ) ^ (2 * (D : ℝ) + p.β) := by
      push_cast
      exact Real.mul_rpow (by norm_num) hr_pos.le
    calc
      _ ≤ K_ball * ((2 * DyadicParams.r m : ℕ) : ℝ) ^ (2 * (D : ℝ) + p.β) * E := hbm
      _ = C_tail * ((DyadicParams.r m : ℝ) ^ (2 * (D : ℝ) + p.β) *
            (DyadicParams.r m : ℝ) ^ (-(p.ε * (p.M_W : ℝ)))) := by
            rw [hcast]; dsimp only [C_tail, E]; ring
      _ = C_tail * (DyadicParams.r m : ℝ) ^ ((2 * (D : ℝ) + p.β) - p.ε * (p.M_W : ℝ)) := by
            rw [← Real.rpow_add hr_pos, sub_eq_add_neg]
      _ ≤ C_tail * (DyadicParams.r m : ℝ) ^ (-(1 : ℝ)) := by
            have hC_nn : 0 ≤ C_tail := by have := K_ball_nonneg hJ p; have := p.hC_W_tail_pos; positivity
            exact mul_le_mul_of_nonneg_left (Real.rpow_le_rpow_of_exponent_le hr_ge1 p.htail_exp) hC_nn

lemma locErr_moment_bound {α J Δ : ℝ} (hJ : 0 < J) (hΔ : 0 < Δ) (p : DyadicParams D α J Δ) :
    ∃ C_loc : ℝ, 0 ≤ C_loc ∧
      ∀ (L : ℕ) (Φ : Interaction D L q) (_hΦ : TwoBodyPath α J Φ)
        (s : ℝ) (_hs : s ∈ parameterInterval) (m : ℕ) (_hm : p.m₀ ≤ m) (x : Site D L),
        ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)),
          (if x ∈ ballSet Z (2 * DyadicParams.r m) then
            ((ballSet Z (2 * DyadicParams.r m)).card : ℝ) *
              (1 + (diameter (ballSet Z (2 * DyadicParams.r m)) : ℝ)) ^ p.β *
              ‖locErrPiece p Φ Z m s‖
          else 0) ≤ C_loc * (DyadicParams.r m : ℝ) ^ (-(1 : ℝ)) := by
  let K_ball := 2 * (3 : ℝ) ^ (2 * D) * (2 : ℝ) ^ p.β * J * (p.C_αβ + p.C_α)
  let K_tot := max (2 * (5 : ℝ) ^ D * (J * p.C_α)) 1
  have hKtot_ge1 : 1 ≤ K_tot := le_max_right _ _
  let K_fac := 2 * p.W_L1 * (((p.N + 1 : ℕ) : ℝ) ^ 2) * (2 * K_tot) ^ (p.N + 1)
  let C_loc := K_ball * (2 : ℝ) ^ (2 * (D : ℝ) + p.β) * K_fac
  refine ⟨C_loc, ?_, ?_⟩
  · have := K_ball_nonneg hJ p; have := p.hW_L1_nn; positivity
  · intro L Φ hΦ s hs m _ x
    have hR1 : 1 ≤ 2 * DyadicParams.r m := by
      have : 1 ≤ DyadicParams.r m := Nat.one_le_two_pow; omega
    have hr_pos := DyadicParams.r_pos m
    have hr_ge1 := DyadicParams.r_ge_one m
    set E := K_fac * (DyadicParams.r m : ℝ) ^ ((((p.N + 1 : ℕ) : ℝ) * ((D : ℝ) + p.ε)) - (p.C2 : ℝ))
    have hE_nn : 0 ≤ E := by have := p.hW_L1_nn; positivity
    have hha : ∀ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)),
        ‖locErrPiece p Φ Z m s‖ ≤ E * ‖hDerivOp Φ s Z‖ := by
      intro Z hZ
      have hZcard : Z.card ≤ 2 := by
        simp only [twoBodyBonds, Finset.mem_filter, Finset.mem_univ, true_and] at hZ
        exact hZ.2.2
      have hB_tot : ∀ B : Finset (Site D L), B ⊆ ballSet Z (2 * DyadicParams.r m) →
          ∑ X ∈ twoBodyBonds B, ‖hOp Φ s X‖ ≤ K_tot * (DyadicParams.r m : ℝ) ^ D := by
        intro B hB
        have hBcard : (B.card : ℝ) ≤ 2 * (5 * (DyadicParams.r m : ℝ)) ^ D := by
          have h1 : B.card ≤ (ballSet Z (2 * DyadicParams.r m)).card := Finset.card_le_card hB
          have h2 : (ballSet Z (2 * DyadicParams.r m)).card ≤ 2 * (2 * (2 * DyadicParams.r m) + 1) ^ D :=
            le_trans (card_ballSet_le Z _) (Nat.mul_le_mul_right _ hZcard)
          have h3 : (B.card : ℝ) ≤ 2 * (4 * (DyadicParams.r m : ℝ) + 1) ^ D := by
            have h12 := le_trans h1 h2
            have hcastB : (B.card : ℝ) ≤ (2 * (2 * (2 * DyadicParams.r m) + 1) ^ D : ℕ) := by exact_mod_cast h12
            push_cast at hcastB
            have h22 : 2 * (2 * (DyadicParams.r m : ℝ)) + 1 = 4 * (DyadicParams.r m : ℝ) + 1 := by ring
            rwa [h22] at hcastB
          have h41 : 4 * (DyadicParams.r m : ℝ) + 1 ≤ 5 * (DyadicParams.r m : ℝ) := by linarith
          exact le_trans h3 (mul_le_mul_of_nonneg_left (pow_le_pow_left₀ (by positivity) h41 D) (by norm_num))
        calc
          ∑ X ∈ twoBodyBonds B, ‖hOp Φ s X‖ ≤ (B.card : ℝ) * (J * p.C_α) :=
            twoBodyBonds_sum_norm_le hJ p (hOp_norm_le hΦ hs) B
          _ ≤ (2 * (5 * (DyadicParams.r m : ℝ)) ^ D) * (J * p.C_α) := by
                have := p.hC_α_pos; gcongr
          _ = (2 * (5 : ℝ) ^ D * (J * p.C_α)) * (DyadicParams.r m : ℝ) ^ D := by rw [mul_pow]; ring
          _ ≤ K_tot * (DyadicParams.r m : ℝ) ^ D := by
                gcongr; exact le_max_left _ _
      set X_m : ℝ := (2 * K_tot) * (DyadicParams.r m : ℝ) ^ ((D : ℝ) + p.ε)
      have hXm_ge1 : 1 ≤ X_m := by
        have h1 : (1 : ℝ) ≤ 2 * K_tot := by linarith
        have h2 : (1 : ℝ) ≤ (DyadicParams.r m : ℝ) ^ ((D : ℝ) + p.ε) :=
          Real.one_le_rpow hr_ge1 (by have := p.hε_pos; positivity)
        have h3 : (1 : ℝ) * 1 ≤ (2 * K_tot) * (DyadicParams.r m : ℝ) ^ ((D : ℝ) + p.ε) :=
          mul_le_mul h1 h2 (by norm_num) (by linarith)
        simpa [X_m] using h3
      have hB_piece : ∀ (B : Finset (Site D L)), B ⊆ ballSet Z (2 * DyadicParams.r m) →
          ∀ t ∈ Set.Icc (-p.T m) (p.T m),
            (∑ k ∈ Finset.range p.N,
              ‖duhamelTerm (shortHam (hOp Φ s) B (p.ℓ m)) (longHam (hOp Φ s) B (p.ℓ m)) k t (hDerivOp Φ s Z) -
                locDuhamel (hOp Φ s) B (p.ℓ m) (p.R m) k t Z (hDerivOp Φ s Z)‖) +
            ‖duhamelRem (shortHam (hOp Φ s) B (p.ℓ m)) (longHam (hOp Φ s) B (p.ℓ m)) p.N t (hDerivOp Φ s Z) -
              locRem (hOp Φ s) B (p.ℓ m) (p.R m) p.N t Z (hDerivOp Φ s Z)‖ ≤
            (((p.N + 1 : ℕ) : ℝ) ^ 2) * (2 * K_tot) ^ (p.N + 1) *
              (DyadicParams.r m : ℝ) ^ ((((p.N + 1 : ℕ) : ℝ) * ((D : ℝ) + p.ε)) - (p.C2 : ℝ)) *
              ‖hDerivOp Φ s Z‖ := by
        intro B hB t ht
        have habs : |t| ≤ p.T m := abs_le.mpr ht
        have hL_le : ∑ W ∈ longBonds B (p.ℓ m), ‖hOp Φ s W‖ ≤ K_tot * (DyadicParams.r m : ℝ) ^ D :=
          le_trans (Finset.sum_le_sum_of_subset_of_nonneg (Finset.filter_subset _ _)
            (fun _ _ _ => norm_nonneg _)) (hB_tot B hB)
        have hS_le : ∑ W ∈ shortBonds B (p.ℓ m), ‖hOp Φ s W‖ ≤ K_tot * (DyadicParams.r m : ℝ) ^ D :=
          le_trans (Finset.sum_le_sum_of_subset_of_nonneg (Finset.filter_subset _ _)
            (fun _ _ _ => norm_nonneg _)) (hB_tot B hB)
        have h2tL : 2 * |t| * (∑ W ∈ longBonds B (p.ℓ m), ‖hOp Φ s W‖) ≤ X_m := by
          calc
            2 * |t| * (∑ W ∈ longBonds B (p.ℓ m), ‖hOp Φ s W‖)
                ≤ 2 * p.T m * (K_tot * (DyadicParams.r m : ℝ) ^ D) := by
                  have hnn : 0 ≤ ∑ W ∈ longBonds B (p.ℓ m), ‖hOp Φ s W‖ :=
                    Finset.sum_nonneg fun _ _ => norm_nonneg _
                  exact mul_le_mul (mul_le_mul_of_nonneg_left habs (by norm_num)) hL_le hnn (by have := p.T_pos m; positivity)
            _ = (2 * K_tot) * ((DyadicParams.r m : ℝ) ^ (D : ℝ) * (DyadicParams.r m : ℝ) ^ p.ε) := by
                  rw [p.T_eq_r_rpow m, Real.rpow_natCast]; ring
            _ = X_m := by rw [← Real.rpow_add hr_pos]
        have h2tS : 2 * |t| * (∑ W ∈ shortBonds B (p.ℓ m), ‖hOp Φ s W‖) ≤ X_m := by
          calc
            2 * |t| * (∑ W ∈ shortBonds B (p.ℓ m), ‖hOp Φ s W‖)
                ≤ 2 * p.T m * (K_tot * (DyadicParams.r m : ℝ) ^ D) := by
                  have hnn : 0 ≤ ∑ W ∈ shortBonds B (p.ℓ m), ‖hOp Φ s W‖ :=
                    Finset.sum_nonneg fun _ _ => norm_nonneg _
                  exact mul_le_mul (mul_le_mul_of_nonneg_left habs (by norm_num)) hS_le hnn (by have := p.T_pos m; positivity)
            _ = (2 * K_tot) * ((DyadicParams.r m : ℝ) ^ (D : ℝ) * (DyadicParams.r m : ℝ) ^ p.ε) := by
                  rw [p.T_eq_r_rpow m, Real.rpow_natCast]; ring
            _ = X_m := by rw [← Real.rpow_add hr_pos]
        have hexp_le := p.two_pow_neg_kLR_mul_exp_le m habs
        have hbd := shortBonds_sum_norm_le_mu0 hJ p (hOp_norm_le hΦ hs) B (p.ℓ m)
        have hXm_pow : X_m ^ (p.N + 1) * (DyadicParams.r m : ℝ) ^ (-(p.C2 : ℝ)) =
            (2 * K_tot) ^ (p.N + 1) *
              (DyadicParams.r m : ℝ) ^ ((((p.N + 1 : ℕ) : ℝ) * ((D : ℝ) + p.ε)) - (p.C2 : ℝ)) := by
          dsimp only [X_m]
          rw [mul_pow, ← Real.rpow_natCast ((DyadicParams.r m : ℝ) ^ _) (p.N + 1),
            ← Real.rpow_mul hr_pos.le, mul_assoc, ← Real.rpow_add hr_pos]
          congr 2; ring
        have hsum_k : ∑ k ∈ Finset.range p.N,
            ‖duhamelTerm (shortHam (hOp Φ s) B (p.ℓ m)) (longHam (hOp Φ s) B (p.ℓ m)) k t (hDerivOp Φ s Z) -
              locDuhamel (hOp Φ s) B (p.ℓ m) (p.R m) k t Z (hDerivOp Φ s Z)‖ ≤
            ((p.N : ℝ) * ((p.N + 1 : ℕ) : ℝ)) * (X_m ^ (p.N + 1) * (DyadicParams.r m : ℝ) ^ (-(p.C2 : ℝ))) *
              ‖hDerivOp Φ s Z‖ := by
          calc
            ∑ k ∈ Finset.range p.N, _
                ≤ ∑ _k ∈ Finset.range p.N,
                    ((p.N + 1 : ℕ) : ℝ) * (X_m ^ (p.N + 1) * (DyadicParams.r m : ℝ) ^ (-(p.C2 : ℝ))) *
                      ‖hDerivOp Φ s Z‖ := by
                  refine Finset.sum_le_sum fun k hk => ?_
                  have hklt : k < p.N := Finset.mem_range.mp hk
                  have hdt := duhamelTerm_sub_locDuhamel_norm_le (B := B) (k_LR := p.k_LR m)
                    (p.ℓ_ge_one m) p.hμ₀_pos.le (hOp_isSupportedOn Φ s) (hOp_isSelfAdjoint hΦ hs)
                    hbd k t Z (hDerivOp_isSupportedOn Φ s Z)
                  have hk1_le : ((k + 1 : ℕ) : ℝ) ≤ ((p.N + 1 : ℕ) : ℝ) := by exact_mod_cast (show k + 1 ≤ p.N + 1 by omega)
                  have hXpow : X_m ^ k * X_m ≤ X_m ^ (p.N + 1) := by
                    rw [← pow_succ]
                    exact pow_le_pow_right₀ hXm_ge1 (by omega)
                  have h1 : 2 * |t| * (∑ W ∈ shortBonds B (p.ℓ m), ‖hOp Φ s W‖) *
                      (2 : ℝ) ^ (-(p.k_LR m : ℤ)) * Real.exp (3 * p.μ₀ * |t|) ≤
                      X_m * (DyadicParams.r m : ℝ) ^ (-(p.C2 : ℝ)) := by
                    rw [mul_assoc (2 * |t| * _)]
                    exact mul_le_mul h2tS hexp_le (by positivity) (by positivity)
                  calc
                    ‖duhamelTerm _ _ k t _ - locDuhamel _ _ _ _ k t Z _‖
                        ≤ ((k + 1 : ℕ) : ℝ) * (2 * |t| * (∑ W ∈ longBonds B (p.ℓ m), ‖hOp Φ s W‖)) ^ k *
                            (2 * |t| * (∑ W ∈ shortBonds B (p.ℓ m), ‖hOp Φ s W‖) *
                              (2 : ℝ) ^ (-(p.k_LR m : ℤ)) * Real.exp (3 * p.μ₀ * |t|)) *
                            ‖hDerivOp Φ s Z‖ := hdt
                    _ ≤ ((p.N + 1 : ℕ) : ℝ) * X_m ^ k *
                          (X_m * (DyadicParams.r m : ℝ) ^ (-(p.C2 : ℝ))) * ‖hDerivOp Φ s Z‖ := by
                          have hnnL : 0 ≤ 2 * |t| * (∑ W ∈ longBonds B (p.ℓ m), ‖hOp Φ s W‖) :=
                            mul_nonneg (by positivity) (Finset.sum_nonneg fun _ _ => norm_nonneg _)
                          gcongr
                    _ = ((p.N + 1 : ℕ) : ℝ) * ((X_m ^ k * X_m) * (DyadicParams.r m : ℝ) ^ (-(p.C2 : ℝ))) *
                          ‖hDerivOp Φ s Z‖ := by ring
                    _ ≤ ((p.N + 1 : ℕ) : ℝ) * (X_m ^ (p.N + 1) * (DyadicParams.r m : ℝ) ^ (-(p.C2 : ℝ))) *
                          ‖hDerivOp Φ s Z‖ := by gcongr
            _ = ((p.N : ℝ) * ((p.N + 1 : ℕ) : ℝ)) * (X_m ^ (p.N + 1) * (DyadicParams.r m : ℝ) ^ (-(p.C2 : ℝ))) *
                  ‖hDerivOp Φ s Z‖ := by simp [mul_assoc]
        have hrem_k : ‖duhamelRem (shortHam (hOp Φ s) B (p.ℓ m)) (longHam (hOp Φ s) B (p.ℓ m)) p.N t (hDerivOp Φ s Z) -
              locRem (hOp Φ s) B (p.ℓ m) (p.R m) p.N t Z (hDerivOp Φ s Z)‖ ≤
            ((p.N + 1 : ℕ) : ℝ) * (X_m ^ (p.N + 1) * (DyadicParams.r m : ℝ) ^ (-(p.C2 : ℝ))) *
              ‖hDerivOp Φ s Z‖ := by
          have hdr := duhamelRem_sub_locRem_norm_le (B := B) (k_LR := p.k_LR m)
            (p.ℓ_ge_one m) p.hμ₀_pos.le (hOp_isSupportedOn Φ s) (hOp_isSelfAdjoint hΦ hs)
            hbd p.N t Z (hDerivOp_isSupportedOn Φ s Z)
          have h1 : 2 * |t| * (∑ W ∈ shortBonds B (p.ℓ m), ‖hOp Φ s W‖) *
              (2 : ℝ) ^ (-(p.k_LR m : ℤ)) * Real.exp (3 * p.μ₀ * |t|) ≤
              X_m * (DyadicParams.r m : ℝ) ^ (-(p.C2 : ℝ)) := by
            rw [mul_assoc (2 * |t| * _)]
            exact mul_le_mul h2tS hexp_le (by positivity) (by positivity)
          have hNle : (p.N : ℝ) ≤ ((p.N + 1 : ℕ) : ℝ) := by exact_mod_cast Nat.le_succ p.N
          calc
            ‖duhamelRem _ _ p.N t _ - locRem _ _ _ _ p.N t Z _‖
                ≤ (p.N : ℝ) * (2 * |t| * (∑ W ∈ longBonds B (p.ℓ m), ‖hOp Φ s W‖)) ^ p.N *
                    (2 * |t| * (∑ W ∈ shortBonds B (p.ℓ m), ‖hOp Φ s W‖) *
                      (2 : ℝ) ^ (-(p.k_LR m : ℤ)) * Real.exp (3 * p.μ₀ * |t|)) *
                    ‖hDerivOp Φ s Z‖ := hdr
            _ ≤ ((p.N + 1 : ℕ) : ℝ) * X_m ^ p.N *
                  (X_m * (DyadicParams.r m : ℝ) ^ (-(p.C2 : ℝ))) * ‖hDerivOp Φ s Z‖ := by
                  have hnnL : 0 ≤ 2 * |t| * (∑ W ∈ longBonds B (p.ℓ m), ‖hOp Φ s W‖) :=
                    mul_nonneg (by positivity) (Finset.sum_nonneg fun _ _ => norm_nonneg _)
                  gcongr
            _ = ((p.N + 1 : ℕ) : ℝ) * (X_m ^ (p.N + 1) * (DyadicParams.r m : ℝ) ^ (-(p.C2 : ℝ))) *
                  ‖hDerivOp Φ s Z‖ := by rw [pow_succ]; ring
        calc
          (∑ k ∈ Finset.range p.N, _) + _
              ≤ ((p.N : ℝ) * ((p.N + 1 : ℕ) : ℝ)) * (X_m ^ (p.N + 1) * (DyadicParams.r m : ℝ) ^ (-(p.C2 : ℝ))) *
                  ‖hDerivOp Φ s Z‖ +
                ((p.N + 1 : ℕ) : ℝ) * (X_m ^ (p.N + 1) * (DyadicParams.r m : ℝ) ^ (-(p.C2 : ℝ))) *
                  ‖hDerivOp Φ s Z‖ := add_le_add hsum_k hrem_k
          _ = (((p.N + 1 : ℕ) : ℝ) ^ 2) * (X_m ^ (p.N + 1) * (DyadicParams.r m : ℝ) ^ (-(p.C2 : ℝ))) *
                ‖hDerivOp Φ s Z‖ := by push_cast; ring
          _ = (((p.N + 1 : ℕ) : ℝ) ^ 2) * (2 * K_tot) ^ (p.N + 1) *
                (DyadicParams.r m : ℝ) ^ ((((p.N + 1 : ℕ) : ℝ) * ((D : ℝ) + p.ε)) - (p.C2 : ℝ)) *
                ‖hDerivOp Φ s Z‖ := by rw [hXm_pow]; ring
      have hpt_bound : ∀ t ∈ Set.Icc (-p.T m) (p.T m),
          ‖locErrIntegrand p Φ Z m s t‖ ≤
          2 * (((p.N + 1 : ℕ) : ℝ) ^ 2) * (2 * K_tot) ^ (p.N + 1) *
            (DyadicParams.r m : ℝ) ^ ((((p.N + 1 : ℕ) : ℝ) * ((D : ℝ) + p.ε)) - (p.C2 : ℝ)) *
            ‖hDerivOp Φ s Z‖ := by
        intro t ht
        unfold locErrIntegrand
        have htri : ‖(∑ k ∈ Finset.range p.N,
              ((duhamelTerm (shortHam (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m))
                  (longHam (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m)) k t (hDerivOp Φ s Z) -
                locDuhamel (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m) (p.R m) k t Z (hDerivOp Φ s Z)) -
               (duhamelTerm (shortHam (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m))
                  (longHam (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m)) k t (hDerivOp Φ s Z) -
                locDuhamel (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m) (p.R m) k t Z (hDerivOp Φ s Z)))) +
            ((duhamelRem (shortHam (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m))
                (longHam (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m)) p.N t (hDerivOp Φ s Z) -
              locRem (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m) (p.R m) p.N t Z (hDerivOp Φ s Z)) -
             (duhamelRem (shortHam (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m))
                (longHam (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m)) p.N t (hDerivOp Φ s Z) -
              locRem (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m) (p.R m) p.N t Z (hDerivOp Φ s Z)))‖ ≤
            ((∑ k ∈ Finset.range p.N,
                ‖duhamelTerm (shortHam (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m))
                    (longHam (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m)) k t (hDerivOp Φ s Z) -
                  locDuhamel (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m) (p.R m) k t Z (hDerivOp Φ s Z)‖) +
              ‖duhamelRem (shortHam (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m))
                  (longHam (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m)) p.N t (hDerivOp Φ s Z) -
                locRem (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m) (p.R m) p.N t Z (hDerivOp Φ s Z)‖) +
            ((∑ k ∈ Finset.range p.N,
                ‖duhamelTerm (shortHam (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m))
                    (longHam (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m)) k t (hDerivOp Φ s Z) -
                  locDuhamel (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m) (p.R m) k t Z (hDerivOp Φ s Z)‖) +
              ‖duhamelRem (shortHam (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m))
                  (longHam (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m)) p.N t (hDerivOp Φ s Z) -
                locRem (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m) (p.R m) p.N t Z (hDerivOp Φ s Z)‖) := by
          have hs1 : ‖∑ k ∈ Finset.range p.N,
              ((duhamelTerm (shortHam (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m))
                  (longHam (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m)) k t (hDerivOp Φ s Z) -
                locDuhamel (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m) (p.R m) k t Z (hDerivOp Φ s Z)) -
               (duhamelTerm (shortHam (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m))
                  (longHam (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m)) k t (hDerivOp Φ s Z) -
                locDuhamel (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m) (p.R m) k t Z (hDerivOp Φ s Z)))‖ ≤
              (∑ k ∈ Finset.range p.N,
                ‖duhamelTerm (shortHam (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m))
                    (longHam (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m)) k t (hDerivOp Φ s Z) -
                  locDuhamel (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m) (p.R m) k t Z (hDerivOp Φ s Z)‖) +
              (∑ k ∈ Finset.range p.N,
                ‖duhamelTerm (shortHam (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m))
                    (longHam (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m)) k t (hDerivOp Φ s Z) -
                  locDuhamel (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m) (p.R m) k t Z (hDerivOp Φ s Z)‖) := by
            rw [← Finset.sum_add_distrib]
            exact le_trans (norm_sum_le _ _) (Finset.sum_le_sum fun k _ => norm_sub_le _ _)
          have hs2 := norm_sub_le
            (duhamelRem (shortHam (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m))
                (longHam (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m)) p.N t (hDerivOp Φ s Z) -
              locRem (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m) (p.R m) p.N t Z (hDerivOp Φ s Z))
            (duhamelRem (shortHam (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m))
                (longHam (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m)) p.N t (hDerivOp Φ s Z) -
              locRem (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m) (p.R m) p.N t Z (hDerivOp Φ s Z))
          have hs0 := norm_add_le
            (∑ k ∈ Finset.range p.N,
              ((duhamelTerm (shortHam (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m))
                  (longHam (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m)) k t (hDerivOp Φ s Z) -
                locDuhamel (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m) (p.R m) k t Z (hDerivOp Φ s Z)) -
               (duhamelTerm (shortHam (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m))
                  (longHam (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m)) k t (hDerivOp Φ s Z) -
                locDuhamel (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m) (p.R m) k t Z (hDerivOp Φ s Z))))
            ((duhamelRem (shortHam (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m))
                (longHam (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m)) p.N t (hDerivOp Φ s Z) -
              locRem (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m) (p.R m) p.N t Z (hDerivOp Φ s Z)) -
             (duhamelRem (shortHam (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m))
                (longHam (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m)) p.N t (hDerivOp Φ s Z) -
              locRem (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m) (p.R m) p.N t Z (hDerivOp Φ s Z)))
          linarith
        have h2 := hB_piece (ballSet Z (2 * DyadicParams.r m)) (Finset.Subset.refl _) t ht
        have h1 := hB_piece (ballSet Z (DyadicParams.r m)) (ballSet_r_subset_two_r Z m) t ht
        linarith
      have hint := norm_setIntegral_filterW_le_W_L1 hΔ measurableSet_Icc (by positivity) hpt_bound
      rw [← p.hW_L1_eq] at hint
      calc
        ‖locErrPiece p Φ Z m s‖
            ≤ p.W_L1 * (2 * (((p.N + 1 : ℕ) : ℝ) ^ 2) * (2 * K_tot) ^ (p.N + 1) *
                (DyadicParams.r m : ℝ) ^ ((((p.N + 1 : ℕ) : ℝ) * ((D : ℝ) + p.ε)) - (p.C2 : ℝ)) *
                ‖hDerivOp Φ s Z‖) := hint
        _ = E * ‖hDerivOp Φ s Z‖ := by dsimp only [E, K_fac]; ring
    have hbm := ball_piece_moment_le hJ p (hDerivOp_norm_le hΦ hs) hR1 x hE_nn hha
    have hcast : ((2 * DyadicParams.r m : ℕ) : ℝ) ^ (2 * (D : ℝ) + p.β) =
        (2 : ℝ) ^ (2 * (D : ℝ) + p.β) * (DyadicParams.r m : ℝ) ^ (2 * (D : ℝ) + p.β) := by
      push_cast; exact Real.mul_rpow (by norm_num) hr_pos.le
    calc
      _ ≤ K_ball * ((2 * DyadicParams.r m : ℕ) : ℝ) ^ (2 * (D : ℝ) + p.β) * E := hbm
      _ = C_loc * ((DyadicParams.r m : ℝ) ^ (2 * (D : ℝ) + p.β) *
            (DyadicParams.r m : ℝ) ^ ((((p.N + 1 : ℕ) : ℝ) * ((D : ℝ) + p.ε)) - (p.C2 : ℝ))) := by
            rw [hcast]; dsimp only [C_loc, E]; ring
      _ = C_loc * (DyadicParams.r m : ℝ) ^ ((2 * (D : ℝ) + p.β) +
            (((p.N + 1 : ℕ) : ℝ) * ((D : ℝ) + p.ε)) - (p.C2 : ℝ)) := by
            rw [← Real.rpow_add hr_pos]; congr 2; ring
      _ ≤ C_loc * (DyadicParams.r m : ℝ) ^ (-(1 : ℝ)) := by
            have hC_nn : 0 ≤ C_loc := by have := K_ball_nonneg hJ p; have := p.hW_L1_nn; positivity
            exact mul_le_mul_of_nonneg_left (Real.rpow_le_rpow_of_exponent_le hr_ge1 p.hloc_exp) hC_nn

lemma remDiff_moment_bound {α J Δ : ℝ} (hα : 2 * (D : ℝ) + 2 < α) (hJ : 0 < J) (hΔ : 0 < Δ)
    (p : DyadicParams D α J Δ) :
    ∃ C_rem : ℝ, 0 ≤ C_rem ∧
      ∀ (L : ℕ) (Φ : Interaction D L q) (_hΦ : TwoBodyPath α J Φ)
        (s : ℝ) (_hs : s ∈ parameterInterval) (m : ℕ) (_hm : p.m₀ ≤ m) (x : Site D L),
        ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)),
          (if x ∈ ballSet Z (2 * DyadicParams.r m) then
            ((ballSet Z (2 * DyadicParams.r m)).card : ℝ) *
              (1 + (diameter (ballSet Z (2 * DyadicParams.r m)) : ℝ)) ^ p.β *
              ‖remDiffPiece p Φ Z m s‖
          else 0) ≤ C_rem * (DyadicParams.r m : ℝ) ^ (-(1 : ℝ)) := by
  let K_ball := 2 * (3 : ℝ) ^ (2 * D) * (2 : ℝ) ^ p.β * J * (p.C_αβ + p.C_α)
  let K_step := 4 * (p.N : ℝ) * (3 * (p.N : ℝ) * (5 * p.μ₀ + 1)) ^ D *
    (J * p.C_α_tail * (2 : ℝ) ^ (α - (D : ℝ)))
  let C_rem := K_ball * (2 : ℝ) ^ (2 * (D : ℝ) + p.β) * (2 * p.W_L1 * K_step ^ p.N)
  have hKstep_nn : 0 ≤ K_step := by
    have := p.hμ₀_pos; have := p.hC_α_tail_pos; positivity
  refine ⟨C_rem, ?_, ?_⟩
  · have := K_ball_nonneg hJ p; have := p.hW_L1_nn; positivity
  · intro L Φ hΦ s hs m hm x
    have hR1 : 1 ≤ 2 * DyadicParams.r m := by
      have : 1 ≤ DyadicParams.r m := Nat.one_le_two_pow; omega
    have hr_pos := DyadicParams.r_pos m
    have hr_ge1 := DyadicParams.r_ge_one m
    set M_long : ℝ := J * p.C_α_tail * (2 : ℝ) ^ (α - (D : ℝ)) *
      (DyadicParams.r m : ℝ) ^ (-p.δ * (α - (D : ℝ)))
    have hM_nn : 0 ≤ M_long := by have := p.hC_α_tail_pos; positivity
    have hM_long : ∀ (B : Finset (Site D L)) (u : Site D L),
        ∑ W ∈ (longBonds B (p.ℓ m)).filter (fun W => u ∈ W), ‖hOp Φ s W‖ ≤ M_long := by
      intro B u
      have hsub : (longBonds B (p.ℓ m)).filter (fun W => u ∈ W) ⊆
          (Finset.univ : Finset (Finset (Site D L))).filter
            (fun W => u ∈ W ∧ W.card ≤ 2 ∧ p.ℓ m < diameter W) := by
        intro W hW
        simp only [Finset.mem_filter, longBonds, twoBodyBonds, Finset.mem_univ, true_and] at hW ⊢
        exact ⟨hW.2, hW.1.1.2.2, hW.1.2⟩
      have hℓ_lb := p.r_rpow_le_two_mul_ℓ hm
      have hℓ_rpow : (p.ℓ m : ℝ) ^ (-(α - (D : ℝ))) ≤
          (2 : ℝ) ^ (α - (D : ℝ)) * (DyadicParams.r m : ℝ) ^ (-p.δ * (α - (D : ℝ))) := by
        have hpos : (0 : ℝ) < (1 / 2 : ℝ) * (DyadicParams.r m : ℝ) ^ p.δ := by positivity
        have h1 := Real.rpow_le_rpow_of_nonpos hpos hℓ_lb (show -(α - (D : ℝ)) ≤ 0 by linarith)
        rw [Real.mul_rpow (by norm_num : (0 : ℝ) ≤ 1 / 2) (by positivity),
          ← Real.rpow_mul hr_pos.le] at h1
        have h2 : (1 / 2 : ℝ) ^ (-(α - (D : ℝ))) = (2 : ℝ) ^ (α - (D : ℝ)) := by
          rw [one_div, Real.inv_rpow (by norm_num), ← Real.rpow_neg (by norm_num), neg_neg]
        have hexp : p.δ * -(α - (D : ℝ)) = -p.δ * (α - (D : ℝ)) := by ring
        rw [h2, hexp] at h1
        exact h1
      calc
        ∑ W ∈ (longBonds B (p.ℓ m)).filter (fun W => u ∈ W), ‖hOp Φ s W‖
            ≤ ∑ W ∈ (Finset.univ : Finset (Finset (Site D L))).filter
                (fun W => u ∈ W ∧ W.card ≤ 2 ∧ p.ℓ m < diameter W), ‖hOp Φ s W‖ :=
              Finset.sum_le_sum_of_subset_of_nonneg hsub (fun _ _ _ => norm_nonneg _)
        _ ≤ ∑ W ∈ (Finset.univ : Finset (Finset (Site D L))).filter
              (fun W => u ∈ W ∧ W.card ≤ 2 ∧ p.ℓ m < diameter W), J * (1 + (diameter W : ℝ)) ^ (-α) :=
              Finset.sum_le_sum fun W _ => hOp_norm_le hΦ hs W
        _ = J * ∑ W ∈ (Finset.univ : Finset (Finset (Site D L))).filter
              (fun W => u ∈ W ∧ W.card ≤ 2 ∧ p.ℓ m < diameter W), (1 + (diameter W : ℝ)) ^ (-α) :=
              (Finset.mul_sum _ _ _).symm
        _ ≤ J * (p.C_α_tail * (p.ℓ m : ℝ) ^ (-(α - (D : ℝ)))) :=
              mul_le_mul_of_nonneg_left (p.hC_α_tail L u (p.ℓ m) (p.ℓ_ge_one m)) hJ.le
        _ ≤ J * (p.C_α_tail * ((2 : ℝ) ^ (α - (D : ℝ)) * (DyadicParams.r m : ℝ) ^ (-p.δ * (α - (D : ℝ))))) := by
              have := p.hC_α_tail_pos; gcongr
        _ = M_long := by dsimp only [M_long]; ring
    set E := 2 * p.W_L1 * K_step ^ p.N * (DyadicParams.r m : ℝ) ^ (-((p.N : ℝ) * p.η₀))
    have hE_nn : 0 ≤ E := by have := p.hW_L1_nn; positivity
    have hha : ∀ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)),
        ‖remDiffPiece p Φ Z m s‖ ≤ E * ‖hDerivOp Φ s Z‖ := by
      intro Z hZ
      have hZcard : Z.card ≤ 2 := by
        simp only [twoBodyBonds, Finset.mem_filter, Finset.mem_univ, true_and] at hZ
        exact hZ.2.2
      have hstep_le : ∀ t ∈ Set.Icc (-p.T m) (p.T m),
          2 * |t| * (2 * (p.N : ℝ) * ((2 * ((p.N : ℝ) * (p.R m : ℝ)) + 1) ^ D) * M_long) ≤
          K_step * (DyadicParams.r m : ℝ) ^ (-p.η₀) := by
        intro t ht
        have habs : |t| ≤ p.T m := abs_le.mpr ht
        have hN1 : (1 : ℝ) ≤ (p.N : ℝ) := by exact_mod_cast p.hN_pos
        have hRle := p.R_le hm
        have hR_ge1 : (1 : ℝ) ≤ (p.R m : ℝ) := by
          have : 1 ≤ p.R m := Nat.mul_pos (Nat.succ_pos _) (p.ℓ_ge_one m)
          exact_mod_cast this
        have hNR1 : 2 * ((p.N : ℝ) * (p.R m : ℝ)) + 1 ≤
            (3 * (p.N : ℝ) * (5 * p.μ₀ + 1)) * (DyadicParams.r m : ℝ) ^ (p.δ + p.ε) := by
          have h1 : 2 * ((p.N : ℝ) * (p.R m : ℝ)) + 1 ≤ 3 * ((p.N : ℝ) * (p.R m : ℝ)) := by
            have : (1 : ℝ) ≤ (p.N : ℝ) * (p.R m : ℝ) := by nlinarith
            linarith
          have h2 : 3 * ((p.N : ℝ) * (p.R m : ℝ)) ≤
              3 * ((p.N : ℝ) * ((5 * p.μ₀ + 1) * (DyadicParams.r m : ℝ) ^ (p.δ + p.ε))) := by gcongr
          linarith
        have hpowD : (2 * ((p.N : ℝ) * (p.R m : ℝ)) + 1) ^ D ≤
            (3 * (p.N : ℝ) * (5 * p.μ₀ + 1)) ^ D * (DyadicParams.r m : ℝ) ^ ((D : ℝ) * (p.δ + p.ε)) := by
          calc
            (2 * ((p.N : ℝ) * (p.R m : ℝ)) + 1) ^ D
                ≤ ((3 * (p.N : ℝ) * (5 * p.μ₀ + 1)) * (DyadicParams.r m : ℝ) ^ (p.δ + p.ε)) ^ D :=
                  pow_le_pow_left₀ (by positivity) hNR1 D
            _ = (3 * (p.N : ℝ) * (5 * p.μ₀ + 1)) ^ D * ((DyadicParams.r m : ℝ) ^ (p.δ + p.ε)) ^ D := mul_pow _ _ D
            _ = (3 * (p.N : ℝ) * (5 * p.μ₀ + 1)) ^ D * (DyadicParams.r m : ℝ) ^ ((D : ℝ) * (p.δ + p.ε)) := by
                  rw [← Real.rpow_natCast ((DyadicParams.r m : ℝ) ^ _), ← Real.rpow_mul hr_pos.le]
                  congr 2; ring
        calc
          2 * |t| * (2 * (p.N : ℝ) * ((2 * ((p.N : ℝ) * (p.R m : ℝ)) + 1) ^ D) * M_long)
              ≤ 2 * p.T m * (2 * (p.N : ℝ) *
                  ((3 * (p.N : ℝ) * (5 * p.μ₀ + 1)) ^ D * (DyadicParams.r m : ℝ) ^ ((D : ℝ) * (p.δ + p.ε))) *
                  M_long) := by
                have hμ := p.hμ₀_pos; have hT := p.T_pos m; gcongr
          _ = K_step * ((DyadicParams.r m : ℝ) ^ p.ε *
                (DyadicParams.r m : ℝ) ^ ((D : ℝ) * (p.δ + p.ε)) *
                (DyadicParams.r m : ℝ) ^ (-p.δ * (α - (D : ℝ)))) := by
                rw [p.T_eq_r_rpow m]; dsimp only [K_step, M_long]; ring
          _ = K_step * (DyadicParams.r m : ℝ) ^ ((D : ℝ) * (p.δ + p.ε) + p.ε - p.δ * (α - (D : ℝ))) := by
                rw [← Real.rpow_add hr_pos, ← Real.rpow_add hr_pos]; congr 2; ring
          _ ≤ K_step * (DyadicParams.r m : ℝ) ^ (-p.η₀) :=
                mul_le_mul_of_nonneg_left (Real.rpow_le_rpow_of_exponent_le hr_ge1 p.hstep_exp) hKstep_nn
      have hpt : ∀ t ∈ Set.Icc (-p.T m) (p.T m),
          ‖locRem (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m) (p.R m) p.N t Z (hDerivOp Φ s Z) -
           locRem (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m) (p.R m) p.N t Z (hDerivOp Φ s Z)‖ ≤
          2 * K_step ^ p.N * (DyadicParams.r m : ℝ) ^ (-((p.N : ℝ) * p.η₀)) * ‖hDerivOp Φ s Z‖ := by
        intro t ht
        have hloc_each : ∀ B : Finset (Site D L),
            ‖locRem (hOp Φ s) B (p.ℓ m) (p.R m) p.N t Z (hDerivOp Φ s Z)‖ ≤
            K_step ^ p.N * (DyadicParams.r m : ℝ) ^ (-((p.N : ℝ) * p.η₀)) * ‖hDerivOp Φ s Z‖ := by
          intro B
          have h1 := locRem_norm_le (B := B) (ℓ := p.ℓ m) (R := p.R m)
            (hOp_isSelfAdjoint hΦ hs) hM_nn (hM_long B) p.N t hZcard (hDerivOp Φ s Z)
          have h2 : (2 * |t| * (2 * (p.N : ℝ) * ((2 * ((p.N : ℝ) * (p.R m : ℝ)) + 1) ^ D) * M_long)) ^ p.N ≤
              (K_step * (DyadicParams.r m : ℝ) ^ (-p.η₀)) ^ p.N :=
            pow_le_pow_left₀ (by positivity) (hstep_le t ht) p.N
          have h3 : (K_step * (DyadicParams.r m : ℝ) ^ (-p.η₀)) ^ p.N =
              K_step ^ p.N * (DyadicParams.r m : ℝ) ^ (-((p.N : ℝ) * p.η₀)) := by
            rw [mul_pow, ← Real.rpow_natCast ((DyadicParams.r m : ℝ) ^ _), ← Real.rpow_mul hr_pos.le]
            congr 2; ring
          exact le_trans h1 (by rw [← h3]; exact mul_le_mul_of_nonneg_right h2 (norm_nonneg _))
        have htri := norm_sub_le
          (locRem (hOp Φ s) (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m) (p.R m) p.N t Z (hDerivOp Φ s Z))
          (locRem (hOp Φ s) (ballSet Z (DyadicParams.r m)) (p.ℓ m) (p.R m) p.N t Z (hDerivOp Φ s Z))
        have hb2 := hloc_each (ballSet Z (2 * DyadicParams.r m))
        have hb1 := hloc_each (ballSet Z (DyadicParams.r m))
        linarith
      have hint := norm_setIntegral_filterW_le_W_L1 hΔ measurableSet_Icc (by positivity) hpt
      rw [← p.hW_L1_eq] at hint
      calc
        ‖remDiffPiece p Φ Z m s‖
            ≤ p.W_L1 * (2 * K_step ^ p.N * (DyadicParams.r m : ℝ) ^ (-((p.N : ℝ) * p.η₀)) * ‖hDerivOp Φ s Z‖) := hint
        _ = E * ‖hDerivOp Φ s Z‖ := by dsimp only [E]; ring
    have hbm := ball_piece_moment_le hJ p (hDerivOp_norm_le hΦ hs) hR1 x hE_nn hha
    have hcast : ((2 * DyadicParams.r m : ℕ) : ℝ) ^ (2 * (D : ℝ) + p.β) =
        (2 : ℝ) ^ (2 * (D : ℝ) + p.β) * (DyadicParams.r m : ℝ) ^ (2 * (D : ℝ) + p.β) := by
      push_cast; exact Real.mul_rpow (by norm_num) hr_pos.le
    calc
      _ ≤ K_ball * ((2 * DyadicParams.r m : ℕ) : ℝ) ^ (2 * (D : ℝ) + p.β) * E := hbm
      _ = C_rem * ((DyadicParams.r m : ℝ) ^ (2 * (D : ℝ) + p.β) *
            (DyadicParams.r m : ℝ) ^ (-((p.N : ℝ) * p.η₀))) := by
            rw [hcast]; dsimp only [C_rem, E]; ring
      _ = C_rem * (DyadicParams.r m : ℝ) ^ ((2 * (D : ℝ) + p.β) - (p.N : ℝ) * p.η₀) := by
            rw [← Real.rpow_add hr_pos, sub_eq_add_neg]
      _ ≤ C_rem * (DyadicParams.r m : ℝ) ^ (-(1 : ℝ)) := by
            have hC_nn : 0 ≤ C_rem := by have := K_ball_nonneg hJ p; have := p.hW_L1_nn; positivity
            exact mul_le_mul_of_nonneg_left (Real.rpow_le_rpow_of_exponent_le hr_ge1 p.hrem_exp) hC_nn

/-- Fiberwise summation helper for polynomial moments. -/
private lemma sum_moment_fiberwise {ι : Type*} (s : Finset ι)
    (supp : ι → Finset (Site D L)) (op : ι → Operator D L q) (β : ℝ) (x : Site D L) :
    ∑ Y ∈ (Finset.univ : Finset (Finset (Site D L))).filter (fun Y => x ∈ Y),
      (Y.card : ℝ) * (1 + (diameter Y : ℝ)) ^ β *
        ‖∑ i ∈ s, if supp i = Y then op i else 0‖ ≤
    ∑ i ∈ s, if x ∈ supp i then
      ((supp i).card : ℝ) * (1 + (diameter (supp i) : ℝ)) ^ β * ‖op i‖
    else 0 := by
  calc
    ∑ Y ∈ (Finset.univ : Finset (Finset (Site D L))).filter (fun Y => x ∈ Y),
      (Y.card : ℝ) * (1 + (diameter Y : ℝ)) ^ β *
        ‖∑ i ∈ s, if supp i = Y then op i else 0‖
        ≤ ∑ Y ∈ (Finset.univ : Finset (Finset (Site D L))).filter (fun Y => x ∈ Y),
            (Y.card : ℝ) * (1 + (diameter Y : ℝ)) ^ β *
              ∑ i ∈ s, ‖if supp i = Y then op i else 0‖ := by
          refine Finset.sum_le_sum fun Y _ =>
            mul_le_mul_of_nonneg_left (norm_sum_le _ _) (by positivity)
    _ = ∑ Y ∈ (Finset.univ : Finset (Finset (Site D L))).filter (fun Y => x ∈ Y),
          ∑ i ∈ s, (Y.card : ℝ) * (1 + (diameter Y : ℝ)) ^ β *
            ‖if supp i = Y then op i else 0‖ :=
          Finset.sum_congr rfl fun Y _ => Finset.mul_sum _ _ _
    _ = ∑ i ∈ s, ∑ Y ∈ (Finset.univ : Finset (Finset (Site D L))).filter (fun Y => x ∈ Y),
          (Y.card : ℝ) * (1 + (diameter Y : ℝ)) ^ β *
            ‖if supp i = Y then op i else 0‖ := Finset.sum_comm
    _ = ∑ i ∈ s, if x ∈ supp i then
          ((supp i).card : ℝ) * (1 + (diameter (supp i) : ℝ)) ^ β * ‖op i‖
        else 0 := by
          refine Finset.sum_congr rfl fun i _ => ?_
          by_cases hx : x ∈ supp i
          · rw [if_pos hx]
            rw [Finset.sum_eq_single (supp i)]
            · simp
            · intro Y _ hne
              rw [if_neg (Ne.symm hne), norm_zero, mul_zero]
            · intro hnot
              exact absurd (Finset.mem_filter.mpr ⟨Finset.mem_univ (supp i), hx⟩) hnot
          · rw [if_neg hx]
            refine Finset.sum_eq_zero fun Y hY => ?_
            have hne : supp i ≠ Y := fun heq => hx (heq ▸ (Finset.mem_filter.mp hY).2)
            rw [if_neg hne, norm_zero, mul_zero]

end MomentBounds

section MainTheorem

/-- Main theorem parameterized by the chain moment bound (Piece 5). -/
theorem polynomial_flow_above_twoD_plus_two_of_chain_bound
    (D q : ℕ) (hD : 0 < D) (hq : 2 ≤ q)
    (α J Δ : ℝ) (hα : 2 * (D : ℝ) + 2 < α) (hJ : 0 < J) (hΔ : 0 < Δ)
    (hchain : ∀ (p : DyadicParams D α J Δ),
      ∃ C_chain : ℝ, 0 ≤ C_chain ∧
        ∀ (L : ℕ) (_hL : 0 < L)
          (h h' : Finset (Site D L) → Operator D L q)
          (_hh_sa : ∀ X, IsSelfAdjoint (h X))
          (_hh_norm : ∀ X, ‖h X‖ ≤ J * (1 + (diameter X : ℝ)) ^ (-α))
          (_hh'_norm : ∀ X, ‖h' X‖ ≤ J * (1 + (diameter X : ℝ)) ^ (-α))
          (m : ℕ) (_hm : p.m₀ ≤ m) (x : Site D L),
          ∑ k ∈ Finset.Ico 1 p.N,
            ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)),
              ∑ f : Fin k → Finset (Site D L),
                (if x ∈ chainSupport (p.R m) Z (List.ofFn f) ∧
                    ¬ chainSupport (p.R m) Z (List.ofFn f) ⊆ ballSet Z (DyadicParams.r m) then
                  ((chainSupport (p.R m) Z (List.ofFn f)).card : ℝ) *
                    (1 + (diameter (chainSupport (p.R m) Z (List.ofFn f)) : ℝ)) ^ p.β *
                    ‖∫ t in Set.Icc (-p.T m) (p.T m), (filterW Δ t : ℂ) •
                      (chainOp h (ballSet Z (2 * DyadicParams.r m)) (p.ℓ m) (p.R m) (List.ofFn f) t Z (h' Z) -
                       chainOp h (ballSet Z (DyadicParams.r m)) (p.ℓ m) (p.R m) (List.ofFn f) t Z (h' Z))‖
                else 0) ≤
          C_chain * (DyadicParams.r m : ℝ) ^ (-(1 : ℝ))) :
    ∃ β C : ℝ, 0 < β ∧ 0 < C ∧
      ∀ L : ℕ, 0 < L → ∀ (Φ : Interaction D L q) (P : ℝ → Operator D L q),
        TwoBodyPath α J Φ →
        (∀ s ∈ parameterInterval, IsGappedGroundProjection Δ (hamiltonian Φ s) (P s)) →
        HasSpectralFlow β C P := by
  have hq_pos : 0 < q := by omega
  obtain ⟨p⟩ := exists_dyadicParams D hD α J Δ hα hJ hΔ
  obtain ⟨C_base, hC_base_nn, hC_base⟩ := base_moment_bound (q := q) hJ hΔ p
  obtain ⟨C_tail, hC_tail_nn, hC_tail⟩ := tail_moment_bound (q := q) hJ hΔ p
  obtain ⟨C_loc, hC_loc_nn, hC_loc⟩ := locErr_moment_bound (q := q) hJ hΔ p
  obtain ⟨C_rem, hC_rem_nn, hC_rem⟩ := remDiff_moment_bound (q := q) hα hJ hΔ p
  obtain ⟨C_chain, hC_chain_nn, hC_chain⟩ := hchain p
  let C : ℝ := C_base + 2 * (C_tail + C_loc + C_rem + C_chain) + 1
  have hβ_pos : 0 < p.β := by rw [p.hβ_eq]; norm_num
  have hC_pos : 0 < C := by dsimp only [C]; linarith
  refine ⟨p.β, C, hβ_pos, hC_pos, fun L hL Φ P hΦ hP => ?_⟩
  let Ψ : Interaction D L q := dyadicInteraction hq_pos p Φ
  have hΨ_cont : ∀ Y, ContinuousOn (Ψ Y) parameterInterval :=
    fun Y => dyadicInteraction_continuousOn hq_pos hΔ hJ p hΦ Y
  have hΨ_empty : ∀ s ∈ parameterInterval, Ψ ∅ s = 0 :=
    fun s _ => dyadicInteraction_empty hq_pos p Φ s
  have hΨ_sa : ∀ s ∈ parameterInterval, ∀ Y, IsSelfAdjoint (Ψ Y s) :=
    fun s hs Y => dyadicInteraction_isSelfAdjoint hq_pos hΔ p hΦ Y hs
  have hΨ_moment : HasPolynomialMoment p.β C Ψ := by
    intro s hs x
    set S_x := (Finset.univ : Finset (Finset (Site D L))).filter (fun Y => x ∈ Y)
    have hsplit_norm : ∀ Y ∈ S_x, ‖Ψ Y s‖ ≤
        ‖rawBase p Φ Y s‖ + ‖rawTail p Φ Y s‖ + ‖rawLocErr p Φ Y s‖ +
        ‖rawRemDiff p Φ Y s‖ + ‖rawChain p Φ Y s‖ := by
      intro Y _
      have h1 : ‖Ψ Y s‖ ≤ ‖rawGenerator p Φ Y s‖ := norm_restrictRaw_le hq_pos Y _
      unfold rawGenerator at h1
      have h2 := norm_add_le (rawBase p Φ Y s + rawTail p Φ Y s + rawLocErr p Φ Y s + rawRemDiff p Φ Y s) (rawChain p Φ Y s)
      have h3 := norm_add_le (rawBase p Φ Y s + rawTail p Φ Y s + rawLocErr p Φ Y s) (rawRemDiff p Φ Y s)
      have h4 := norm_add_le (rawBase p Φ Y s + rawTail p Φ Y s) (rawLocErr p Φ Y s)
      have h5 := norm_add_le (rawBase p Φ Y s) (rawTail p Φ Y s)
      linarith
    have htot_split : ∑ Y ∈ S_x, (Y.card : ℝ) * (1 + (diameter Y : ℝ)) ^ p.β * ‖Ψ Y s‖ ≤
        (∑ Y ∈ S_x, (Y.card : ℝ) * (1 + (diameter Y : ℝ)) ^ p.β * ‖rawBase p Φ Y s‖) +
        (∑ Y ∈ S_x, (Y.card : ℝ) * (1 + (diameter Y : ℝ)) ^ p.β * ‖rawTail p Φ Y s‖) +
        (∑ Y ∈ S_x, (Y.card : ℝ) * (1 + (diameter Y : ℝ)) ^ p.β * ‖rawLocErr p Φ Y s‖) +
        (∑ Y ∈ S_x, (Y.card : ℝ) * (1 + (diameter Y : ℝ)) ^ p.β * ‖rawRemDiff p Φ Y s‖) +
        (∑ Y ∈ S_x, (Y.card : ℝ) * (1 + (diameter Y : ℝ)) ^ p.β * ‖rawChain p Φ Y s‖) := by
      simp only [← Finset.sum_add_distrib]
      refine Finset.sum_le_sum fun Y hY => ?_
      have hw : 0 ≤ (Y.card : ℝ) * (1 + (diameter Y : ℝ)) ^ p.β := by positivity
      have := mul_le_mul_of_nonneg_left (hsplit_norm Y hY) hw
      linarith
    have hM1 : ∑ Y ∈ S_x, (Y.card : ℝ) * (1 + (diameter Y : ℝ)) ^ p.β * ‖rawBase p Φ Y s‖ ≤ C_base := by
      exact le_trans (sum_moment_fiberwise (twoBodyBonds Finset.univ)
        (fun Z => ballSet Z (DyadicParams.r p.m₀)) (fun Z => basePiece p Φ Z s) p.β x)
        (hC_base L Φ hΦ s hs x)
    have hM2 : ∑ Y ∈ S_x, (Y.card : ℝ) * (1 + (diameter Y : ℝ)) ^ p.β * ‖rawTail p Φ Y s‖ ≤ 2 * C_tail := by
      calc
        ∑ Y ∈ S_x, (Y.card : ℝ) * (1 + (diameter Y : ℝ)) ^ p.β * ‖rawTail p Φ Y s‖
            ≤ ∑ Y ∈ S_x, (Y.card : ℝ) * (1 + (diameter Y : ℝ)) ^ p.β *
                ∑ m ∈ Finset.Ico p.m₀ (M_L p L),
                  ‖∑ Z ∈ twoBodyBonds Finset.univ,
                    if ballSet Z (2 * DyadicParams.r m) = Y then tailPiece p Φ Z m s else 0‖ :=
              Finset.sum_le_sum fun Y _ =>
                mul_le_mul_of_nonneg_left (norm_sum_le _ _) (by positivity)
        _ = ∑ m ∈ Finset.Ico p.m₀ (M_L p L), ∑ Y ∈ S_x,
              (Y.card : ℝ) * (1 + (diameter Y : ℝ)) ^ p.β *
                ‖∑ Z ∈ twoBodyBonds Finset.univ,
                  if ballSet Z (2 * DyadicParams.r m) = Y then tailPiece p Φ Z m s else 0‖ := by
              simp_rw [Finset.mul_sum]; exact Finset.sum_comm
        _ ≤ ∑ m ∈ Finset.Ico p.m₀ (M_L p L), C_tail * (DyadicParams.r m : ℝ) ^ (-(1 : ℝ)) := by
              refine Finset.sum_le_sum fun m hm =>
                le_trans (sum_moment_fiberwise (twoBodyBonds Finset.univ)
                  (fun Z => ballSet Z (2 * DyadicParams.r m)) (fun Z => tailPiece p Φ Z m s) p.β x)
                  (hC_tail L Φ hΦ s hs m (Finset.mem_Ico.mp hm).1 x)
        _ = C_tail * ∑ m ∈ Finset.Ico p.m₀ (M_L p L), ((2 ^ m : ℕ) : ℝ) ^ (-(1 : ℝ)) :=
              (Finset.mul_sum _ _ _).symm
        _ ≤ C_tail * 2 := mul_le_mul_of_nonneg_left (geom_sum_dyadic_le_two p.m₀ (M_L p L)) hC_tail_nn
        _ = 2 * C_tail := by ring
    have hM3 : ∑ Y ∈ S_x, (Y.card : ℝ) * (1 + (diameter Y : ℝ)) ^ p.β * ‖rawLocErr p Φ Y s‖ ≤ 2 * C_loc := by
      calc
        ∑ Y ∈ S_x, (Y.card : ℝ) * (1 + (diameter Y : ℝ)) ^ p.β * ‖rawLocErr p Φ Y s‖
            ≤ ∑ Y ∈ S_x, (Y.card : ℝ) * (1 + (diameter Y : ℝ)) ^ p.β *
                ∑ m ∈ Finset.Ico p.m₀ (M_L p L),
                  ‖∑ Z ∈ twoBodyBonds Finset.univ,
                    if ballSet Z (2 * DyadicParams.r m) = Y then locErrPiece p Φ Z m s else 0‖ :=
              Finset.sum_le_sum fun Y _ =>
                mul_le_mul_of_nonneg_left (norm_sum_le _ _) (by positivity)
        _ = ∑ m ∈ Finset.Ico p.m₀ (M_L p L), ∑ Y ∈ S_x,
              (Y.card : ℝ) * (1 + (diameter Y : ℝ)) ^ p.β *
                ‖∑ Z ∈ twoBodyBonds Finset.univ,
                  if ballSet Z (2 * DyadicParams.r m) = Y then locErrPiece p Φ Z m s else 0‖ := by
              simp_rw [Finset.mul_sum]; exact Finset.sum_comm
        _ ≤ ∑ m ∈ Finset.Ico p.m₀ (M_L p L), C_loc * (DyadicParams.r m : ℝ) ^ (-(1 : ℝ)) := by
              refine Finset.sum_le_sum fun m hm =>
                le_trans (sum_moment_fiberwise (twoBodyBonds Finset.univ)
                  (fun Z => ballSet Z (2 * DyadicParams.r m)) (fun Z => locErrPiece p Φ Z m s) p.β x)
                  (hC_loc L Φ hΦ s hs m (Finset.mem_Ico.mp hm).1 x)
        _ = C_loc * ∑ m ∈ Finset.Ico p.m₀ (M_L p L), ((2 ^ m : ℕ) : ℝ) ^ (-(1 : ℝ)) :=
              (Finset.mul_sum _ _ _).symm
        _ ≤ C_loc * 2 := mul_le_mul_of_nonneg_left (geom_sum_dyadic_le_two p.m₀ (M_L p L)) hC_loc_nn
        _ = 2 * C_loc := by ring
    have hM4 : ∑ Y ∈ S_x, (Y.card : ℝ) * (1 + (diameter Y : ℝ)) ^ p.β * ‖rawRemDiff p Φ Y s‖ ≤ 2 * C_rem := by
      calc
        ∑ Y ∈ S_x, (Y.card : ℝ) * (1 + (diameter Y : ℝ)) ^ p.β * ‖rawRemDiff p Φ Y s‖
            ≤ ∑ Y ∈ S_x, (Y.card : ℝ) * (1 + (diameter Y : ℝ)) ^ p.β *
                ∑ m ∈ Finset.Ico p.m₀ (M_L p L),
                  ‖∑ Z ∈ twoBodyBonds Finset.univ,
                    if ballSet Z (2 * DyadicParams.r m) = Y then remDiffPiece p Φ Z m s else 0‖ :=
              Finset.sum_le_sum fun Y _ =>
                mul_le_mul_of_nonneg_left (norm_sum_le _ _) (by positivity)
        _ = ∑ m ∈ Finset.Ico p.m₀ (M_L p L), ∑ Y ∈ S_x,
              (Y.card : ℝ) * (1 + (diameter Y : ℝ)) ^ p.β *
                ‖∑ Z ∈ twoBodyBonds Finset.univ,
                  if ballSet Z (2 * DyadicParams.r m) = Y then remDiffPiece p Φ Z m s else 0‖ := by
              simp_rw [Finset.mul_sum]; exact Finset.sum_comm
        _ ≤ ∑ m ∈ Finset.Ico p.m₀ (M_L p L), C_rem * (DyadicParams.r m : ℝ) ^ (-(1 : ℝ)) := by
              refine Finset.sum_le_sum fun m hm =>
                le_trans (sum_moment_fiberwise (twoBodyBonds Finset.univ)
                  (fun Z => ballSet Z (2 * DyadicParams.r m)) (fun Z => remDiffPiece p Φ Z m s) p.β x)
                  (hC_rem L Φ hΦ s hs m (Finset.mem_Ico.mp hm).1 x)
        _ = C_rem * ∑ m ∈ Finset.Ico p.m₀ (M_L p L), ((2 ^ m : ℕ) : ℝ) ^ (-(1 : ℝ)) :=
              (Finset.mul_sum _ _ _).symm
        _ ≤ C_rem * 2 := mul_le_mul_of_nonneg_left (geom_sum_dyadic_le_two p.m₀ (M_L p L)) hC_rem_nn
        _ = 2 * C_rem := by ring
    have hM5 : ∑ Y ∈ S_x, (Y.card : ℝ) * (1 + (diameter Y : ℝ)) ^ p.β * ‖rawChain p Φ Y s‖ ≤ 2 * C_chain := by
      have hchain_norm : ∀ Y ∈ S_x, ‖rawChain p Φ Y s‖ ≤
          ∑ m ∈ Finset.Ico p.m₀ (M_L p L), ∑ k ∈ Finset.Ico 1 p.N,
            ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)),
              ∑ f : Fin k → Finset (Site D L),
                ‖if chainSupport (p.R m) Z (List.ofFn f) = Y ∧
                    ¬ chainSupport (p.R m) Z (List.ofFn f) ⊆ ballSet Z (DyadicParams.r m) then
                  chainPiece p Φ Z m k f s else 0‖ := by
        intro Y _
        unfold rawChain
        exact le_trans (norm_sum_le _ _) (Finset.sum_le_sum fun m _ =>
          le_trans (norm_sum_le _ _) (Finset.sum_le_sum fun k _ =>
            le_trans (norm_sum_le _ _) (Finset.sum_le_sum fun Z _ => norm_sum_le _ _)))
      have hM5_step : ∑ Y ∈ S_x, (Y.card : ℝ) * (1 + (diameter Y : ℝ)) ^ p.β * ‖rawChain p Φ Y s‖ ≤
          ∑ m ∈ Finset.Ico p.m₀ (M_L p L), ∑ k ∈ Finset.Ico 1 p.N,
            ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)),
              ∑ f : Fin k → Finset (Site D L),
                if x ∈ chainSupport (p.R m) Z (List.ofFn f) ∧
                    ¬ chainSupport (p.R m) Z (List.ofFn f) ⊆ ballSet Z (DyadicParams.r m) then
                  ((chainSupport (p.R m) Z (List.ofFn f)).card : ℝ) *
                    (1 + (diameter (chainSupport (p.R m) Z (List.ofFn f)) : ℝ)) ^ p.β *
                    ‖chainPiece p Φ Z m k f s‖
                else 0 := by
        calc
          ∑ Y ∈ S_x, (Y.card : ℝ) * (1 + (diameter Y : ℝ)) ^ p.β * ‖rawChain p Φ Y s‖
              ≤ ∑ Y ∈ S_x, (Y.card : ℝ) * (1 + (diameter Y : ℝ)) ^ p.β *
                  ∑ m ∈ Finset.Ico p.m₀ (M_L p L), ∑ k ∈ Finset.Ico 1 p.N,
                    ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)),
                      ∑ f : Fin k → Finset (Site D L),
                        ‖if chainSupport (p.R m) Z (List.ofFn f) = Y ∧
                            ¬ chainSupport (p.R m) Z (List.ofFn f) ⊆ ballSet Z (DyadicParams.r m) then
                          chainPiece p Φ Z m k f s else 0‖ :=
                Finset.sum_le_sum fun Y hY => mul_le_mul_of_nonneg_left (hchain_norm Y hY) (by positivity)
          _ = ∑ m ∈ Finset.Ico p.m₀ (M_L p L), ∑ k ∈ Finset.Ico 1 p.N,
                ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)),
                  ∑ f : Fin k → Finset (Site D L),
                    ∑ Y ∈ S_x, (Y.card : ℝ) * (1 + (diameter Y : ℝ)) ^ p.β *
                      ‖if chainSupport (p.R m) Z (List.ofFn f) = Y ∧
                          ¬ chainSupport (p.R m) Z (List.ofFn f) ⊆ ballSet Z (DyadicParams.r m) then
                        chainPiece p Φ Z m k f s else 0‖ := by
                simp_rw [Finset.mul_sum]
                rw [Finset.sum_comm]
                refine Finset.sum_congr rfl fun m _ => ?_
                rw [Finset.sum_comm]
                refine Finset.sum_congr rfl fun k _ => ?_
                rw [Finset.sum_comm]
                refine Finset.sum_congr rfl fun Z _ => ?_
                exact Finset.sum_comm
          _ = ∑ m ∈ Finset.Ico p.m₀ (M_L p L), ∑ k ∈ Finset.Ico 1 p.N,
                ∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)),
                  ∑ f : Fin k → Finset (Site D L),
                    if x ∈ chainSupport (p.R m) Z (List.ofFn f) ∧
                        ¬ chainSupport (p.R m) Z (List.ofFn f) ⊆ ballSet Z (DyadicParams.r m) then
                      ((chainSupport (p.R m) Z (List.ofFn f)).card : ℝ) *
                        (1 + (diameter (chainSupport (p.R m) Z (List.ofFn f)) : ℝ)) ^ p.β *
                        ‖chainPiece p Φ Z m k f s‖
                    else 0 := by
                refine Finset.sum_congr rfl fun m _ => Finset.sum_congr rfl fun k _ =>
                  Finset.sum_congr rfl fun Z _ => Finset.sum_congr rfl fun f _ => ?_
                by_cases hcond : x ∈ chainSupport (p.R m) Z (List.ofFn f) ∧
                    ¬ chainSupport (p.R m) Z (List.ofFn f) ⊆ ballSet Z (DyadicParams.r m)
                · rw [if_pos hcond]
                  rw [Finset.sum_eq_single (chainSupport (p.R m) Z (List.ofFn f))]
                  · simp [hcond.2]
                  · intro Y _ hne
                    rw [if_neg (fun h => hne h.1.symm), norm_zero, mul_zero]
                  · intro hnot
                    exact absurd (Finset.mem_filter.mpr ⟨Finset.mem_univ (chainSupport (p.R m) Z (List.ofFn f)), hcond.1⟩) hnot
                · rw [if_neg hcond]
                  refine Finset.sum_eq_zero fun Y hY => ?_
                  have hnot : ¬ (chainSupport (p.R m) Z (List.ofFn f) = Y ∧
                      ¬ chainSupport (p.R m) Z (List.ofFn f) ⊆ ballSet Z (DyadicParams.r m)) := by
                    rintro ⟨heq, hns⟩
                    exact hcond ⟨heq ▸ (Finset.mem_filter.mp hY).2, hns⟩
                  rw [if_neg hnot, norm_zero, mul_zero]
      calc
        ∑ Y ∈ S_x, (Y.card : ℝ) * (1 + (diameter Y : ℝ)) ^ p.β * ‖rawChain p Φ Y s‖
            ≤ ∑ m ∈ Finset.Ico p.m₀ (M_L p L), C_chain * (DyadicParams.r m : ℝ) ^ (-(1 : ℝ)) := by
              refine le_trans hM5_step (Finset.sum_le_sum fun m hm => ?_)
              exact hC_chain L hL (hOp Φ s) (hDerivOp Φ s)
                (hOp_isSelfAdjoint hΦ hs) (hOp_norm_le hΦ hs) (hDerivOp_norm_le hΦ hs)
                m (Finset.mem_Ico.mp hm).1 x
        _ = C_chain * ∑ m ∈ Finset.Ico p.m₀ (M_L p L), ((2 ^ m : ℕ) : ℝ) ^ (-(1 : ℝ)) :=
              (Finset.mul_sum _ _ _).symm
        _ ≤ C_chain * 2 := mul_le_mul_of_nonneg_left (geom_sum_dyadic_le_two p.m₀ (M_L p L)) hC_chain_nn
        _ = 2 * C_chain := by ring
    dsimp only [C]; linarith
  -- Wire into SpectralFlow ODE!
  have hK_cont : ContinuousOn (hamiltonian Ψ) parameterInterval :=
    continuousOn_finsetSum _ fun Y _ => (embed_continuous Y).comp_continuousOn (hΨ_cont Y)
  have hK_sa : ∀ s ∈ parameterInterval, IsSelfAdjoint (hamiltonian Ψ s) := by
    intro s hs
    rw [hamiltonian, IsSelfAdjoint, star_sum]
    exact Finset.sum_congr rfl fun Y _ => (embed_isSelfAdjoint (hΨ_sa s hs Y)).star_eq
  have hH_sa : ∀ s ∈ parameterInterval, IsSelfAdjoint (hamiltonian Φ s) := by
    intro s hs
    rw [hamiltonian_eq_ballHam_univ hΦ hs]
    exact ballHam_isSelfAdjoint (hOp_isSelfAdjoint hΦ hs) Finset.univ
  have hP_deriv : ∀ s ∈ parameterInterval,
      HasDerivWithinAt P ((-Complex.I) • (hamiltonian Ψ s * P s - P s * hamiltonian Ψ s))
        parameterInterval s := by
    intro s hs
    obtain ⟨E, hPs_sa, hPs_id, hPs_tr, hHsPs, hPs_psd⟩ := hP s hs
    obtain ⟨R, hR_sa, _, _, _, _, _, hRH⟩ :=
      resolvent_exists hΔ (hH_sa s hs) hPs_sa hPs_id hHsPs hPs_psd
    have hH_deriv := hasDerivWithinAt_hamiltonian hΦ hs
    have hP_d := hasDerivWithinAt_proj hΔ hs hH_sa hH_deriv hP
      hPs_sa hPs_id hPs_tr hHsPs hPs_psd hR_sa hRH
    have hH'_sa : IsSelfAdjoint (∑ Z ∈ twoBodyBonds (Finset.univ : Finset (Site D L)), hDerivOp Φ s Z) := by
      rw [IsSelfAdjoint, star_sum]
      exact Finset.sum_congr rfl fun Z _ => (hDerivOp_isSelfAdjoint hΦ hs Z).star_eq
    have hgen := spectral_flow_generator_eq hΔ (hH_sa s hs) hH'_sa hPs_sa hPs_id hHsPs hPs_psd hR_sa hRH
    have hKeq := hamiltonian_dyadicInteraction_eq hq_pos hΔ p hΦ hs
    change hamiltonian Ψ s = _ at hKeq
    rw [hKeq, hgen]
    exact hP_d
  obtain ⟨U, hU0, hU_props⟩ := exists_unitary_spectral_flow hK_cont hK_sa hP_deriv
  exact ⟨Ψ, U, hU0, hΨ_cont, hΨ_moment, fun s hs =>
    ⟨hΨ_empty s hs, hΨ_sa s hs, (hU_props s hs).1, (hU_props s hs).2.1, (hU_props s hs).2.2⟩⟩

end MainTheorem

end

end PC002703.Main
end Module_Main

open PC002703 in
theorem polynomial_flow_above_twoD_plus_two
    (D q : ℕ) (hD : 0 < D) (hq : 2 ≤ q)
    (α J Δ : ℝ) (hα : 2 * (D : ℝ) + 2 < α) (hJ : 0 < J) (hΔ : 0 < Δ) :
    ∃ β C : ℝ, 0 < β ∧ 0 < C ∧
      ∀ L : ℕ, 0 < L → ∀ (Φ : Interaction D L q) (P : ℝ → Operator D L q),
        TwoBodyPath α J Φ →
        (∀ s ∈ parameterInterval, IsGappedGroundProjection Δ (hamiltonian Φ s) (P s)) →
        HasSpectralFlow β C P := by
  exact PC002703.Main.polynomial_flow_above_twoD_plus_two_of_chain_bound D q hD hq α J Δ hα hJ hΔ (fun p => PC002703.MainChainBound.chain_moment_bound hD hq hα hJ hΔ p)
