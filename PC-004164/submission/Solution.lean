import Mathlib

open MeasureTheory Filter
open scoped BigOperators Classical NNReal Topology

namespace EAQuench

noncomputable section

abbrev Site (d : ℕ) := Fin d → ℤ
abbrev Bond (d : ℕ) := Site d × Fin d
abbrev Couplings (d : ℕ) := Bond d → ℝ
abbrev Spins (d : ℕ) := Site d → Bool
abbrev Pattern {d : ℕ} (region : Finset (Site d)) := region → Bool
abbrev SpinMeasure (d : ℕ) := ProbabilityMeasure (Spins d)

-- Use the Borel σ-algebra of the weak topology when a spin measure is an outcome.
local instance (d : ℕ) : MeasurableSpace (SpinMeasure d) := borel (SpinMeasure d)
local instance (d : ℕ) : BorelSpace (SpinMeasure d) := ⟨rfl⟩

-- The countable bond product supplies a countable basis for the product Borel instance.
local instance (d : ℕ) : SecondCountableTopologyEither (Couplings d) (SpinMeasure d) :=
  ⟨Or.inl inferInstance⟩

abbrev JointLaw (d : ℕ) := ProbabilityMeasure (Couplings d × SpinMeasure d)

variable {d : ℕ}

/-- The positive coordinate step indexed by `i`. -/
def step (i : Fin d) : Site d := fun j => if i = j then 1 else 0

def spin (s : Bool) : ℝ := if s then 1 else -1

def box (d n : ℕ) : Finset (Site d) :=
  Fintype.piFinset fun _ : Fin d => Finset.Icc (-(n : ℤ)) (n : ℤ)

def replace (region : Finset (Site d)) (a : Pattern region) (ω : Spins d) : Spins d :=
  fun x => if h : x ∈ region then a ⟨x, h⟩ else ω x

def cylinder (region : Finset (Site d)) (a : Pattern region) : Set (Spins d) :=
  {ω | ∀ x : region, ω x = a x}

def cylinderIndicator (region : Finset (Site d)) (a : Pattern region) (ω : Spins d) : ℝ :=
  (cylinder region a).indicator (fun _ => 1) ω

/-- Each bond is indexed by its lower endpoint and positive coordinate direction. -/
def touchingBonds (region : Finset (Site d)) : Finset (Bond d) :=
  let outgoing := region ×ˢ (Finset.univ : Finset (Fin d))
  outgoing ∪ outgoing.image (fun edge => (edge.1 - step edge.2, edge.2))

def boltzmannWeight (β : ℝ) (J : Couplings d) (region : Finset (Site d)) (ω : Spins d) : ℝ :=
  Real.exp (β * ∑ edge ∈ touchingBonds region,
    J edge * spin (ω edge.1) * spin (ω (edge.1 + step edge.2)))

def blockProbability (β : ℝ) (J : Couplings d) (region : Finset (Site d))
    (ω : Spins d) (a : Pattern region) : ℝ :=
  boltzmannWeight β J region (replace region a ω) /
    (∑ b : Pattern region, boltzmannWeight β J region (replace region b ω))

def siteProbability (β : ℝ) (J : Couplings d) (ω : Spins d) (x : Site d) (s : Bool) : ℝ :=
  blockProbability β J {x} ω (fun _ => s)

/-- Rows index initial patterns and columns index final patterns. The exterior is held at +1. -/
def boxGenerator (β : ℝ) (J : Couplings d) (region : Finset (Site d)) :
    Matrix (Pattern region) (Pattern region) ℝ :=
  fun a b =>
    (∑ x : region,
      if Function.update a x (b x) = b then
        siteProbability β J (replace region a (fun _ => true)) x (b x)
      else 0) - (if a = b then (region.card : ℝ) else 0)

/-- The finite-volume cylinder probability from independent fair spins inside the box. -/
def boxCylinderProbability (β : ℝ) (J : Couplings d) (t : ℝ≥0) (n : ℕ)
    (region : Finset (Site d)) (a : Pattern region) : ℝ :=
  let Λ := box d n
  let transition := NormedSpace.exp ((t : ℝ) • boxGenerator β J Λ)
  (∑ initial : Pattern Λ, ∑ final : Pattern Λ,
    transition initial final * cylinderIndicator region a (replace Λ final (fun _ => true))) /
    (Fintype.card (Pattern Λ) : ℝ)

/-- Cylinder marginals of the infinite-volume rate-one heat-bath quench. -/
structure Quench (d : ℕ) (β : ℝ) where
  atTime : ℝ≥0 → Couplings d → SpinMeasure d
  measurable_atTime : ∀ t, Measurable (atTime t)
  tendsto_cylinder : ∀ (t : ℝ≥0) (J : Couplings d) (region : Finset (Site d))
    (a : Pattern region),
    Tendsto (fun n => boxCylinderProbability β J t n region a) atTop
      (𝓝 ((atTime t J : Measure (Spins d)).real (cylinder region a)))

def disorderLaw (d : ℕ) (variance : ℝ≥0) : ProbabilityMeasure (Couplings d) :=
  ⟨Measure.infinitePi (fun _ : Bond d => ProbabilityTheory.gaussianReal 0 variance), inferInstance⟩

def jointLaw (variance : ℝ≥0) {β : ℝ} (q : Quench d β) (t : ℝ≥0) : JointLaw d :=
  (disorderLaw d variance).map (fun J => (J, q.atTime t J))

/-- Invariance under each finite-block Gibbs resampling kernel, tested on all cylinders. -/
def IsDLR (β : ℝ) (J : Couplings d) (ρ : SpinMeasure d) : Prop :=
  ∀ (region observed : Finset (Site d)) (a : Pattern observed),
    (∫ ω, ∑ b : Pattern region,
      blockProbability β J region ω b * cylinderIndicator observed a (replace region b ω)
      ∂(ρ : Measure (Spins d))) = (ρ : Measure (Spins d)).real (cylinder observed a)

/-- A weak limit along a deterministic sequence of times tending to infinity. -/
def IsTimeLimit (variance : ℝ≥0) {β : ℝ} (q : Quench d β) (μ : JointLaw d) : Prop :=
  ∃ times : ℕ → ℝ≥0, Tendsto times atTop atTop ∧
    Tendsto (fun n => jointLaw variance q (times n)) atTop (𝓝 μ)

/-! ### Section 1: Lattice geometry, local Gibbs kernels, cylinders, and shifts -/

section BasicDefs

private lemma step_apply_self (i : Fin d) : step i i = 1 := by
  simp [step]

private lemma step_apply_ne {i j : Fin d} (h : i ≠ j) : step i j = 0 := by
  simp [step, h]

private lemma step_ne_zero (i : Fin d) : step i ≠ 0 := by
  intro h
  have h1 := congr_fun h i
  simp [step] at h1

private def IsNeighbor (x y : Site d) : Prop :=
  ∃ i : Fin d, y = x + step i ∨ y = x - step i

private lemma isNeighbor_symm {x y : Site d} : IsNeighbor x y ↔ IsNeighbor y x := by
  constructor
  · rintro ⟨i, rfl | rfl⟩
    · exact ⟨i, Or.inr (by abel)⟩
    · exact ⟨i, Or.inl (by abel)⟩
  · rintro ⟨i, rfl | rfl⟩
    · exact ⟨i, Or.inr (by abel)⟩
    · exact ⟨i, Or.inl (by abel)⟩

private lemma not_isNeighbor_self (x : Site d) : ¬ IsNeighbor x x := by
  rintro ⟨i, h | h⟩
  · have : step i = 0 := by
      have := sub_eq_zero.mpr h.symm
      simpa using this
    exact step_ne_zero i this
  · have : step i = 0 := by
      have := sub_eq_zero.mpr h
      simpa [sub_eq_add_neg] using this
    exact step_ne_zero i this

private def neighborFinset (x : Site d) : Finset (Site d) :=
  (Finset.univ : Finset (Fin d)).image (fun i => x + step i) ∪
    (Finset.univ : Finset (Fin d)).image (fun i => x - step i)

private lemma mem_neighborFinset {x y : Site d} : y ∈ neighborFinset x ↔ IsNeighbor x y := by
  simp only [neighborFinset, Finset.mem_union, Finset.mem_image, Finset.mem_univ, true_and,
    IsNeighbor]
  constructor
  · rintro (⟨i, rfl⟩ | ⟨i, rfl⟩)
    · exact ⟨i, Or.inl rfl⟩
    · exact ⟨i, Or.inr rfl⟩
  · rintro ⟨i, rfl | rfl⟩
    · exact Or.inl ⟨i, rfl⟩
    · exact Or.inr ⟨i, rfl⟩

private lemma card_neighborFinset_le (x : Site d) : (neighborFinset x).card ≤ 2 * d := by
  calc
    (neighborFinset x).card ≤
        ((Finset.univ : Finset (Fin d)).image (fun i => x + step i)).card +
        ((Finset.univ : Finset (Fin d)).image (fun i => x - step i)).card :=
      Finset.card_union_le _ _
    _ ≤ (Finset.univ : Finset (Fin d)).card + (Finset.univ : Finset (Fin d)).card :=
      add_le_add Finset.card_image_le Finset.card_image_le
    _ = 2 * d := by simp [two_mul]

private def l1Dist (x y : Site d) : ℕ :=
  ∑ i : Fin d, (x i - y i).natAbs

private lemma l1Dist_self (x : Site d) : l1Dist x x = 0 := by
  simp [l1Dist]

private lemma l1Dist_symm (x y : Site d) : l1Dist x y = l1Dist y x := by
  simp only [l1Dist]
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [← Int.natAbs_neg, neg_sub]

private lemma l1Dist_triangle (x y z : Site d) : l1Dist x z ≤ l1Dist x y + l1Dist y z := by
  simp only [l1Dist, ← Finset.sum_add_distrib]
  refine Finset.sum_le_sum fun i _ => ?_
  have h : x i - z i = (x i - y i) + (y i - z i) := by ring
  rw [h]
  exact Int.natAbs_add_le _ _

private lemma l1Dist_eq_one_of_isNeighbor {x y : Site d} (h : IsNeighbor x y) : l1Dist x y = 1 := by
  rcases h with ⟨i, rfl | rfl⟩
  · simp only [l1Dist, Pi.add_apply, sub_add_cancel_left, Int.natAbs_neg]
    rw [Finset.sum_eq_single i]
    · simp [step]
    · intro j _ hj
      simp [step, Ne.symm hj]
    · simp
  · simp only [l1Dist, Pi.sub_apply, sub_sub_cancel]
    rw [Finset.sum_eq_single i]
    · simp [step]
    · intro j _ hj
      simp [step, Ne.symm hj]
    · simp

private lemma coord_diff_le_l1Dist (x y : Site d) (i : Fin d) :
    (x i - y i).natAbs ≤ l1Dist x y :=
  Finset.single_le_sum (f := fun j => (x j - y j).natAbs) (fun _ _ => Nat.zero_le _)
    (Finset.mem_univ i)

private lemma mem_box_iff {n : ℕ} {x : Site d} :
    x ∈ box d n ↔ ∀ i : Fin d, -(n : ℤ) ≤ x i ∧ x i ≤ (n : ℤ) := by
  simp [box, Fintype.mem_piFinset, Finset.mem_Icc]

private lemma box_mono {n m : ℕ} (h : n ≤ m) : box d n ⊆ box d m := by
  intro x hx
  rw [mem_box_iff] at hx ⊢
  intro i
  have hm : (n : ℤ) ≤ (m : ℤ) := Int.ofNat_le.mpr h
  exact ⟨by linarith [(hx i).1], by linarith [(hx i).2]⟩

private lemma card_box (d n : ℕ) : (box d n).card = (2 * n + 1) ^ d := by
  rw [box, Fintype.card_piFinset]
  simp only [Finset.prod_const, Finset.card_univ, Fintype.card_fin]
  congr 1
  rw [Int.card_Icc]
  omega

private lemma box_nonempty (d n : ℕ) : (box d n).Nonempty := by
  refine ⟨0, ?_⟩
  rw [mem_box_iff]
  intro i
  simp

private lemma exists_box_superset (S : Finset (Site d)) : ∃ n : ℕ, S ⊆ box d n := by
  by_cases hS : S.Nonempty
  · let M : ℕ := S.sup' hS (fun x => ∑ i : Fin d, (x i).natAbs)
    refine ⟨M, fun x hx => ?_⟩
    rw [mem_box_iff]
    intro i
    have hi : (x i).natAbs ≤ M := by
      calc
        (x i).natAbs ≤ ∑ j : Fin d, (x j).natAbs :=
          Finset.single_le_sum (f := fun j => (x j).natAbs) (fun _ _ => Nat.zero_le _)
            (Finset.mem_univ i)
        _ ≤ M := Finset.le_sup' (fun x => ∑ j : Fin d, (x j).natAbs) hx
    have hi' : |x i| ≤ (M : ℤ) := by
      have : (|x i| : ℤ) = ((x i).natAbs : ℤ) := Int.abs_eq_natAbs (x i)
      omega
    exact abs_le.mp hi'
  · rw [Finset.not_nonempty_iff_eq_empty] at hS
    exact ⟨0, by simp [hS]⟩

private lemma spin_sq (s : Bool) : spin s ^ 2 = 1 := by
  cases s <;> norm_num [spin]

private lemma abs_spin (s : Bool) : |spin s| = 1 := by
  cases s <;> norm_num [spin]

private lemma spin_not (s : Bool) : spin (!s) = -spin s := by
  cases s <;> norm_num [spin]

private lemma replace_of_mem {region : Finset (Site d)} {a : Pattern region} {ω : Spins d}
    {x : Site d} (hx : x ∈ region) : replace region a ω x = a ⟨x, hx⟩ := by
  simp [replace, hx]

private lemma replace_of_notMem {region : Finset (Site d)} {a : Pattern region} {ω : Spins d}
    {x : Site d} (hx : x ∉ region) : replace region a ω x = ω x := by
  simp [replace, hx]

private lemma replace_singleton (x : Site d) (s : Bool) (ω : Spins d) :
    replace {x} (fun _ => s) ω = Function.update ω x s := by
  funext y
  by_cases hy : y = x
  · subst hy; simp [replace]
  · simp [replace, hy]

private lemma replace_replace_same {region : Finset (Site d)} (a b : Pattern region) (ω : Spins d) :
    replace region a (replace region b ω) = replace region a ω := by
  funext x
  by_cases hx : x ∈ region <;> simp [replace, hx]

private lemma replace_update_singleton {region : Finset (Site d)} (a : Pattern region)
    (x : region) (s : Bool) (ω : Spins d) :
    replace {x.1} (fun _ => s) (replace region a ω) =
      replace region (Function.update a x s) ω := by
  funext y
  by_cases hy : y = x.1
  · subst hy
    simp [replace, x.2]
  · by_cases hyr : y ∈ region
    · have hne : (⟨y, hyr⟩ : region) ≠ x := fun h => hy (congr_arg Subtype.val h)
      simp [replace, hy, hyr, Function.update_of_ne hne]
    · simp [replace, hy, hyr]

private lemma mem_touchingBonds_iff {region : Finset (Site d)} {e : Bond d} :
    e ∈ touchingBonds region ↔ e.1 ∈ region ∨ e.1 + step e.2 ∈ region := by
  simp only [touchingBonds, Finset.mem_union, Finset.mem_product, Finset.mem_univ, and_true,
    Finset.mem_image, Prod.exists]
  constructor
  · rintro (h | ⟨x, i, hx, he⟩)
    · exact Or.inl h
    · right
      have h1 : e.1 = x - step i := congr_arg Prod.fst he.symm
      have h2 : e.2 = i := congr_arg Prod.snd he.symm
      rw [h1, h2, sub_add_cancel]
      exact hx
  · rintro (h | h)
    · exact Or.inl h
    · right
      refine ⟨e.1 + step e.2, e.2, h, ?_⟩
      ext <;> simp

private lemma touchingBonds_mono {Λ₁ Λ₂ : Finset (Site d)} (h : Λ₁ ⊆ Λ₂) :
    touchingBonds Λ₁ ⊆ touchingBonds Λ₂ := by
  intro e he
  rw [mem_touchingBonds_iff] at he ⊢
  exact he.imp (fun h1 => h h1) (fun h2 => h h2)

private lemma card_touchingBonds_le (region : Finset (Site d)) :
    (touchingBonds region).card ≤ 2 * d * region.card := by
  unfold touchingBonds
  calc
    (region ×ˢ (Finset.univ : Finset (Fin d)) ∪
        (region ×ˢ (Finset.univ : Finset (Fin d))).image
          (fun edge => (edge.1 - step edge.2, edge.2))).card
        ≤ (region ×ˢ (Finset.univ : Finset (Fin d))).card +
          ((region ×ˢ (Finset.univ : Finset (Fin d))).image
            (fun edge => (edge.1 - step edge.2, edge.2))).card :=
      Finset.card_union_le _ _
    _ ≤ (region ×ˢ (Finset.univ : Finset (Fin d))).card +
        (region ×ˢ (Finset.univ : Finset (Fin d))).card :=
      Nat.add_le_add_left Finset.card_image_le _
    _ = 2 * d * region.card := by
      simp only [Finset.card_product, Finset.card_univ, Fintype.card_fin]
      ring

private lemma boltzmannWeight_pos (β : ℝ) (J : Couplings d) (region : Finset (Site d))
    (ω : Spins d) : 0 < boltzmannWeight β J region ω :=
  Real.exp_pos _

private lemma sum_boltzmannWeight_pos (β : ℝ) (J : Couplings d) (region : Finset (Site d))
    (ω : Spins d) : 0 < ∑ b : Pattern region, boltzmannWeight β J region (replace region b ω) :=
  Finset.sum_pos (fun b _ => boltzmannWeight_pos β J region _) Finset.univ_nonempty

private lemma blockProbability_pos (β : ℝ) (J : Couplings d) (region : Finset (Site d))
    (ω : Spins d) (a : Pattern region) : 0 < blockProbability β J region ω a :=
  div_pos (boltzmannWeight_pos _ _ _ _) (sum_boltzmannWeight_pos _ _ _ _)

private lemma blockProbability_nonneg (β : ℝ) (J : Couplings d) (region : Finset (Site d))
    (ω : Spins d) (a : Pattern region) : 0 ≤ blockProbability β J region ω a :=
  (blockProbability_pos _ _ _ _ _).le

private lemma sum_blockProbability (β : ℝ) (J : Couplings d) (region : Finset (Site d))
    (ω : Spins d) : ∑ b : Pattern region, blockProbability β J region ω b = 1 := by
  simp only [blockProbability, ← Finset.sum_div]
  exact div_self (sum_boltzmannWeight_pos _ _ _ _).ne'

private lemma blockProbability_le_one (β : ℝ) (J : Couplings d) (region : Finset (Site d))
    (ω : Spins d) (a : Pattern region) : blockProbability β J region ω a ≤ 1 := by
  rw [← sum_blockProbability β J region ω]
  exact Finset.single_le_sum (fun b _ => blockProbability_nonneg β J region ω b) (Finset.mem_univ a)

private lemma siteProbability_pos (β : ℝ) (J : Couplings d) (ω : Spins d) (x : Site d) (s : Bool) :
    0 < siteProbability β J ω x s :=
  blockProbability_pos _ _ _ _ _

private lemma siteProbability_nonneg (β : ℝ) (J : Couplings d) (ω : Spins d) (x : Site d)
    (s : Bool) : 0 ≤ siteProbability β J ω x s :=
  (siteProbability_pos _ _ _ _ _).le

private lemma siteProbability_le_one (β : ℝ) (J : Couplings d) (ω : Spins d) (x : Site d)
    (s : Bool) : siteProbability β J ω x s ≤ 1 :=
  blockProbability_le_one _ _ _ _ _

private lemma siteProbability_true_add_false (β : ℝ) (J : Couplings d) (ω : Spins d) (x : Site d) :
    siteProbability β J ω x true + siteProbability β J ω x false = 1 := by
  have h := sum_blockProbability β J {x} ω
  let e : Bool ≃ Pattern ({x} : Finset (Site d)) :=
    { toFun := fun s _ => s
      invFun := fun p => p ⟨x, Finset.mem_singleton_self x⟩
      left_inv := fun _ => rfl
      right_inv := fun p => by
        funext ⟨y, hy⟩
        rw [Finset.mem_singleton] at hy
        subst hy
        rfl }
  rw [← Equiv.sum_comp e] at h
  simpa [siteProbability, e] using h

private lemma siteProbability_congr_neighbors (β : ℝ) (J : Couplings d) {ω ω' : Spins d}
    {x : Site d} (h : ∀ y ∈ neighborFinset x, ω y = ω' y) (s : Bool) :
    siteProbability β J ω x s = siteProbability β J ω' x s := by
  have hbw : ∀ b : Pattern ({x} : Finset (Site d)),
      boltzmannWeight β J {x} (replace {x} b ω) =
        boltzmannWeight β J {x} (replace {x} b ω') := by
    intro b
    unfold boltzmannWeight
    congr 2
    refine Finset.sum_congr rfl fun e he => ?_
    rw [mem_touchingBonds_iff] at he
    rcases he with h1 | h2
    · rw [Finset.mem_singleton] at h1
      have hnb : e.1 + step e.2 ∈ neighborFinset x := by
        rw [mem_neighborFinset]
        exact ⟨e.2, Or.inl (by rw [h1])⟩
      have hne : e.1 + step e.2 ≠ x := by
        intro heq
        rw [h1] at heq
        exact step_ne_zero e.2 (by simpa using sub_eq_zero.mpr heq)
      simp only [replace, h1, Finset.mem_singleton_self, ↓reduceDIte,
        show ¬ (x + step e.2 ∈ ({x} : Finset (Site d))) by
          rw [Finset.mem_singleton]; exact fun hh => hne (by simpa [h1] using hh)]
      have hnb' : x + step e.2 ∈ neighborFinset x := by simpa [h1] using hnb
      rw [h _ hnb']
    · rw [Finset.mem_singleton] at h2
      have h1_eq : e.1 = x - step e.2 := eq_sub_of_add_eq h2
      have hnb : e.1 ∈ neighborFinset x := by
        rw [mem_neighborFinset]
        exact ⟨e.2, Or.inr h1_eq⟩
      have hne : e.1 ≠ x := by
        intro heq
        rw [heq] at h2
        exact step_ne_zero e.2 (by simpa using sub_eq_zero.mpr h2)
      simp only [replace, h2, Finset.mem_singleton_self, ↓reduceDIte,
        show ¬ (e.1 ∈ ({x} : Finset (Site d))) by rw [Finset.mem_singleton]; exact hne]
      rw [h _ hnb]
  simp only [siteProbability, blockProbability, hbw]

private lemma siteProbability_lower_bound (β : ℝ) (J : Couplings d) (x : Site d) :
    ∃ η : ℝ, 0 < η ∧ ∀ (ω : Spins d) (s : Bool), η ≤ siteProbability β J ω x s := by
  let M : ℝ := |β| * ∑ e ∈ touchingBonds ({x} : Finset (Site d)), |J e|
  refine ⟨Real.exp (-2 * M) / 2, by positivity, fun ω s => ?_⟩
  have hbw : ∀ ω' : Spins d, Real.exp (-M) ≤ boltzmannWeight β J {x} ω' ∧
      boltzmannWeight β J {x} ω' ≤ Real.exp M := by
    intro ω'
    have habs : |β * ∑ e ∈ touchingBonds ({x} : Finset (Site d)),
        J e * spin (ω' e.1) * spin (ω' (e.1 + step e.2))| ≤ M := by
      rw [abs_mul]
      refine mul_le_mul_of_nonneg_left ?_ (abs_nonneg β)
      calc
        |∑ e ∈ touchingBonds ({x} : Finset (Site d)),
            J e * spin (ω' e.1) * spin (ω' (e.1 + step e.2))|
            ≤ ∑ e ∈ touchingBonds ({x} : Finset (Site d)),
              |J e * spin (ω' e.1) * spin (ω' (e.1 + step e.2))| :=
          Finset.abs_sum_le_sum_abs _ _
        _ = ∑ e ∈ touchingBonds ({x} : Finset (Site d)), |J e| := by
          refine Finset.sum_congr rfl fun e _ => ?_
          rw [abs_mul, abs_mul, abs_spin, abs_spin, mul_one, mul_one]
    have hbounds := abs_le.mp habs
    exact ⟨Real.exp_le_exp.mpr hbounds.1, Real.exp_le_exp.mpr hbounds.2⟩
  have hcard : Fintype.card (Pattern ({x} : Finset (Site d))) = 2 := by
    simp [Pattern]
  have hden_le : ∑ b : Pattern ({x} : Finset (Site d)),
      boltzmannWeight β J {x} (replace {x} b ω) ≤ 2 * Real.exp M := by
    calc
      ∑ b : Pattern ({x} : Finset (Site d)), boltzmannWeight β J {x} (replace {x} b ω)
          ≤ ∑ _b : Pattern ({x} : Finset (Site d)), Real.exp M :=
        Finset.sum_le_sum fun b _ => (hbw _).2
      _ = 2 * Real.exp M := by simp [hcard]
  have hden_pos := sum_boltzmannWeight_pos β J {x} ω
  have hnum_ge : Real.exp (-M) ≤ boltzmannWeight β J {x} (replace {x} (fun _ => s) ω) := (hbw _).1
  calc
    Real.exp (-2 * M) / 2 = Real.exp (-M) / (2 * Real.exp M) := by
      have : Real.exp (-2 * M) = Real.exp (-M) / Real.exp M := by
        rw [← Real.exp_sub]; ring_nf
      rw [this, div_div, mul_comm]
    _ ≤ boltzmannWeight β J {x} (replace {x} (fun _ => s) ω) / (2 * Real.exp M) :=
      div_le_div_of_nonneg_right hnum_ge (by positivity)
    _ ≤ boltzmannWeight β J {x} (replace {x} (fun _ => s) ω) /
          ∑ b : Pattern ({x} : Finset (Site d)), boltzmannWeight β J {x} (replace {x} b ω) :=
      div_le_div_of_nonneg_left (boltzmannWeight_pos _ _ _ _).le hden_pos hden_le

private lemma continuous_boltzmannWeight (β : ℝ) (region : Finset (Site d)) (ω : Spins d) :
    Continuous (fun J : Couplings d => boltzmannWeight β J region ω) := by
  unfold boltzmannWeight
  refine Real.continuous_exp.comp (continuous_const.mul ?_)
  refine continuous_finsetSum _ fun e _ => ?_
  exact ((continuous_apply e).mul continuous_const).mul continuous_const

private lemma continuous_blockProbability (β : ℝ) (region : Finset (Site d)) (ω : Spins d)
    (a : Pattern region) :
    Continuous (fun J : Couplings d => blockProbability β J region ω a) := by
  unfold blockProbability
  refine (continuous_boltzmannWeight β region _).div
    (continuous_finsetSum _ fun b _ => continuous_boltzmannWeight β region _)
    (fun J => (sum_boltzmannWeight_pos β J region ω).ne')

private lemma continuous_siteProbability (β : ℝ) (ω : Spins d) (x : Site d) (s : Bool) :
    Continuous (fun J : Couplings d => siteProbability β J ω x s) :=
  continuous_blockProbability β {x} ω (fun _ => s)

private lemma isClopen_cylinder (region : Finset (Site d)) (a : Pattern region) :
    IsClopen (cylinder region a) := by
  have heq : cylinder region a = ⋂ x : region, {ω : Spins d | ω x.1 = a x} := by
    ext ω; simp [cylinder]
  rw [heq]
  refine isClopen_iInter_of_finite fun x => ?_
  have hcont : Continuous (fun ω : Spins d => ω x.1) := continuous_apply x.1
  exact ⟨(isClosed_discrete {a x}).preimage hcont, (isOpen_discrete {a x}).preimage hcont⟩

private lemma continuous_cylinderIndicator (region : Finset (Site d)) (a : Pattern region) :
    Continuous (cylinderIndicator region a) := by
  refine continuous_indicator (fun _ h => ?_) continuousOn_const
  simp [(isClopen_cylinder region a).frontier_eq] at h

private lemma cylinderIndicator_nonneg (region : Finset (Site d)) (a : Pattern region)
    (ω : Spins d) : 0 ≤ cylinderIndicator region a ω := by
  unfold cylinderIndicator
  by_cases h : ω ∈ cylinder region a <;> simp [Set.indicator, h]

private lemma cylinderIndicator_le_one (region : Finset (Site d)) (a : Pattern region)
    (ω : Spins d) : cylinderIndicator region a ω ≤ 1 := by
  unfold cylinderIndicator
  by_cases h : ω ∈ cylinder region a <;> simp [Set.indicator, h]

private lemma integral_cylinderIndicator (ρ : SpinMeasure d) (region : Finset (Site d))
    (a : Pattern region) :
    (∫ ω, cylinderIndicator region a ω ∂(ρ : Measure (Spins d))) =
      (ρ : Measure (Spins d)).real (cylinder region a) := by
  unfold cylinderIndicator
  exact integral_indicator_one (isClopen_cylinder region a).isOpen.measurableSet

private def DependsOn (S : Finset (Site d)) (f : Spins d → ℝ) : Prop :=
  ∀ ω ω', (∀ x ∈ S, ω x = ω' x) → f ω = f ω'

private lemma dependsOn_mono {S₁ S₂ : Finset (Site d)} {f : Spins d → ℝ}
    (hsub : S₁ ⊆ S₂) (hf : DependsOn S₁ f) : DependsOn S₂ f :=
  fun ω ω' h => hf ω ω' fun x hx => h x (hsub hx)

private lemma dependsOn_cylinderIndicator (region : Finset (Site d)) (a : Pattern region) :
    DependsOn region (cylinderIndicator region a) := by
  intro ω ω' h
  have hmem : ω ∈ cylinder region a ↔ ω' ∈ cylinder region a := by
    simp only [cylinder, Set.mem_setOf_eq]
    exact ⟨fun hω x => (h x.1 x.2).symm.trans (hω x), fun hω' x => (h x.1 x.2).trans (hω' x)⟩
  simp only [cylinderIndicator, Set.indicator, hmem]

private lemma eq_sum_cylinderIndicator_of_dependsOn {S : Finset (Site d)} {f : Spins d → ℝ}
    (hf : DependsOn S f) (ω : Spins d) :
    f ω = ∑ c : Pattern S, f (replace S c (fun _ => true)) * cylinderIndicator S c ω := by
  let c₀ : Pattern S := fun x => ω x.1
  rw [Finset.sum_eq_single c₀]
  · have hmem : ω ∈ cylinder S c₀ := fun _ => rfl
    simp only [cylinderIndicator, Set.indicator_of_mem hmem, mul_one]
    exact hf ω (replace S c₀ (fun _ => true)) fun x hx => by simp [replace, hx, c₀]
  · intro c _ hc
    have hnot : ω ∉ cylinder S c := by
      intro hmem
      apply hc
      funext x
      exact (hmem x).symm
    simp [cylinderIndicator, Set.indicator_of_notMem hnot]
  · simp

private lemma continuous_of_dependsOn {S : Finset (Site d)} {f : Spins d → ℝ} (hf : DependsOn S f) :
    Continuous f := by
  have heq : f = fun ω => ∑ c : Pattern S,
      f (replace S c (fun _ => true)) * cylinderIndicator S c ω :=
    funext (eq_sum_cylinderIndicator_of_dependsOn hf)
  rw [heq]
  exact continuous_finsetSum _ fun c _ => continuous_const.mul (continuous_cylinderIndicator S c)

private lemma cylinderIndicator_eq_sum_superset {obs S : Finset (Site d)} (hsub : obs ⊆ S)
    (a : Pattern obs) (ω : Spins d) :
    cylinderIndicator obs a ω =
      ∑ c : Pattern S,
        (if ∀ x : obs, c ⟨x.1, hsub x.2⟩ = a x then (1 : ℝ) else 0) * cylinderIndicator S c ω := by
  have hdep := dependsOn_mono hsub (dependsOn_cylinderIndicator obs a)
  rw [eq_sum_cylinderIndicator_of_dependsOn hdep ω]
  refine Finset.sum_congr rfl fun c _ => ?_
  congr 1
  by_cases hc : ∀ x : obs, c ⟨x.1, hsub x.2⟩ = a x
  · have hmem : replace S c (fun _ => true) ∈ cylinder obs a := by
      intro x
      simp [replace, hsub x.2, hc x]
    simp [cylinderIndicator, Set.indicator_of_mem hmem, hc]
  · have hnot : replace S c (fun _ => true) ∉ cylinder obs a := by
      intro hmem
      apply hc
      intro x
      have hx := hmem x
      simpa [replace, hsub x.2] using hx
    rw [if_neg hc]
    simp [cylinderIndicator, Set.indicator_of_notMem hnot]

/-! Translations on sites, bonds, couplings, and spins. -/

private def shiftBond (z : Site d) : Bond d ≃ Bond d where
  toFun e := (e.1 + z, e.2)
  invFun e := (e.1 - z, e.2)
  left_inv e := by ext <;> simp
  right_inv e := by ext <;> simp

private def shiftCouplings (z : Site d) (J : Couplings d) : Couplings d :=
  fun e => J (shiftBond z e)

private def shiftSpins (z : Site d) (ω : Spins d) : Spins d :=
  fun x => ω (x + z)

private def shiftRegion (z : Site d) (region : Finset (Site d)) : Finset (Site d) :=
  region.map (Equiv.addRight z).toEmbedding

private lemma mem_shiftRegion_iff {z : Site d} {region : Finset (Site d)} {x : Site d} :
    x ∈ shiftRegion z region ↔ x - z ∈ region := by
  simp only [shiftRegion, Finset.mem_map, Equiv.coe_toEmbedding, Equiv.coe_addRight]
  constructor
  · rintro ⟨y, hy, rfl⟩; simpa using hy
  · intro h; exact ⟨x - z, h, sub_add_cancel x z⟩

private lemma touchingBonds_shiftRegion (z : Site d) (region : Finset (Site d)) :
    touchingBonds (shiftRegion z region) = (touchingBonds region).map (shiftBond z).toEmbedding := by
  ext e
  simp only [mem_touchingBonds_iff, Finset.mem_map, Equiv.coe_toEmbedding, mem_shiftRegion_iff]
  constructor
  · rintro (h1 | h2)
    · refine ⟨(e.1 - z, e.2), Or.inl h1, ?_⟩
      ext <;> simp [shiftBond]
    · refine ⟨(e.1 - z, e.2), Or.inr (by simpa [add_sub_right_comm] using h2), ?_⟩
      ext <;> simp [shiftBond]
  · rintro ⟨e', he', rfl⟩
    simpa [shiftBond, add_sub_right_comm] using he'

private lemma boltzmannWeight_shift (β : ℝ) (J : Couplings d) (z : Site d)
    (region : Finset (Site d)) (ω : Spins d) :
    boltzmannWeight β (shiftCouplings z J) region (shiftSpins z ω) =
      boltzmannWeight β J (shiftRegion z region) ω := by
  unfold boltzmannWeight
  rw [touchingBonds_shiftRegion, Finset.sum_map]
  congr 2
  refine Finset.sum_congr rfl fun e _ => ?_
  have hcoord : e.1 + step e.2 + z = e.1 + z + step e.2 := by abel
  simp [shiftBond, shiftCouplings, shiftSpins, hcoord]

private def shiftPattern (z : Site d) {region : Finset (Site d)} :
    Pattern region ≃ Pattern (shiftRegion z region) where
  toFun a x := a ⟨x.1 - z, mem_shiftRegion_iff.mp x.2⟩
  invFun b x := b ⟨x.1 + z, by rw [mem_shiftRegion_iff]; simpa using x.2⟩
  left_inv a := by
    funext x
    dsimp
    congr 1
    ext
    simp
  right_inv b := by
    funext x
    dsimp
    congr 1
    ext
    simp

private lemma shiftSpins_replace (z : Site d) (region : Finset (Site d)) (a : Pattern region)
    (ω : Spins d) :
    shiftSpins z (replace (shiftRegion z region) (shiftPattern z a) ω) =
      replace region a (shiftSpins z ω) := by
  funext x
  by_cases hx : x ∈ region
  · have hxz : x + z ∈ shiftRegion z region := by rw [mem_shiftRegion_iff]; simpa using hx
    simp [shiftSpins, replace, hx, hxz, shiftPattern]
  · have hxz : x + z ∉ shiftRegion z region := by rw [mem_shiftRegion_iff]; simpa using hx
    simp [shiftSpins, replace, hx, hxz]

private lemma blockProbability_shift (β : ℝ) (J : Couplings d) (z : Site d)
    (region : Finset (Site d)) (ω : Spins d) (a : Pattern region) :
    blockProbability β (shiftCouplings z J) region (shiftSpins z ω) a =
      blockProbability β J (shiftRegion z region) ω (shiftPattern z a) := by
  unfold blockProbability
  have hnum : boltzmannWeight β (shiftCouplings z J) region (replace region a (shiftSpins z ω)) =
      boltzmannWeight β J (shiftRegion z region)
        (replace (shiftRegion z region) (shiftPattern z a) ω) := by
    rw [← shiftSpins_replace, boltzmannWeight_shift]
  have hden : (∑ b : Pattern region,
        boltzmannWeight β (shiftCouplings z J) region (replace region b (shiftSpins z ω))) =
      ∑ b : Pattern (shiftRegion z region),
        boltzmannWeight β J (shiftRegion z region) (replace (shiftRegion z region) b ω) := by
    rw [← Equiv.sum_comp (shiftPattern z)]
    refine Finset.sum_congr rfl fun b _ => ?_
    rw [← shiftSpins_replace, boltzmannWeight_shift]
  rw [hnum, hden]

private lemma siteProbability_shift (β : ℝ) (J : Couplings d) (z : Site d) (ω : Spins d)
    (x : Site d) (s : Bool) :
    siteProbability β (shiftCouplings z J) (shiftSpins z ω) x s =
      siteProbability β J ω (x + z) s := by
  have hreg : shiftRegion z ({x} : Finset (Site d)) = {x + z} := by
    ext y; simp [mem_shiftRegion_iff, sub_eq_iff_eq_add]
  have h := blockProbability_shift β J z {x} ω (fun _ => s)
  unfold siteProbability
  rw [h]
  unfold blockProbability
  have hbw : ∀ c : Bool,
      boltzmannWeight β J (shiftRegion z {x}) (replace (shiftRegion z {x}) (fun _ => c) ω) =
        boltzmannWeight β J {x + z} (replace {x + z} (fun _ => c) ω) := by
    intro c
    have hrep : replace (shiftRegion z {x}) (fun _ => c) ω = replace {x + z} (fun _ => c) ω := by
      funext y
      by_cases hy : y = x + z
      · subst hy
        simp [replace, hreg]
      · simp [replace, hreg, hy]
    rw [hrep]
    unfold boltzmannWeight
    rw [hreg]
  have h1 : shiftPattern z (fun _ : ({x} : Finset (Site d)) => s) = (fun _ => s) := rfl
  rw [h1, hbw s]
  congr 1

private lemma cylinderIndicator_shift (z : Site d) (region : Finset (Site d)) (a : Pattern region)
    (ω : Spins d) :
    cylinderIndicator region a (shiftSpins z ω) =
      cylinderIndicator (shiftRegion z region) (shiftPattern z a) ω := by
  have hmem : shiftSpins z ω ∈ cylinder region a ↔
      ω ∈ cylinder (shiftRegion z region) (shiftPattern z a) := by
    simp only [cylinder, Set.mem_ofPred_eq, shiftSpins, shiftPattern]
    constructor
    · intro h y
      have := h ⟨y.1 - z, mem_shiftRegion_iff.mp y.2⟩
      simpa using this
    · intro h x
      have hx : x.1 + z ∈ shiftRegion z region := by rw [mem_shiftRegion_iff]; simp [x.2]
      have := h ⟨x.1 + z, hx⟩
      simpa using this
  simp [cylinderIndicator, Set.indicator, hmem]

end BasicDefs

/-! ### Section 2: Matrix exponential infrastructure and finite-volume Markov semigroups -/

section MatrixExp

set_option backward.isDefEq.respectTransparency false in
private lemma matrix_exp_smul_add {ι : Type*} [Fintype ι] [DecidableEq ι]
    (A : Matrix ι ι ℝ) (s t : ℝ) :
    NormedSpace.exp ((s + t) • A) = NormedSpace.exp (s • A) * NormedSpace.exp (t • A) := by
  rw [add_smul]
  exact Matrix.exp_add_of_commute _ _ ((Commute.refl A).smul_left s |>.smul_right t)

set_option backward.isDefEq.respectTransparency false in
private lemma matrix_exp_smul_one {ι : Type*} [Fintype ι] [DecidableEq ι] (r : ℝ) :
    NormedSpace.exp (r • (1 : Matrix ι ι ℝ)) = Real.exp r • (1 : Matrix ι ι ℝ) := by
  have hdiag : r • (1 : Matrix ι ι ℝ) = Matrix.diagonal (fun _ : ι => r) := by
    ext i j
    by_cases h : i = j <;> simp [h]
  rw [hdiag, Matrix.exp_diagonal]
  ext i j
  by_cases h : i = j
  · subst h
    simp [Real.exp_eq_exp_ℝ]
  · simp [h]

set_option backward.isDefEq.respectTransparency false in
private lemma matrix_hasDerivAt_exp_smul {ι : Type*} [Fintype ι] [DecidableEq ι]
    (A : Matrix ι ι ℝ) (t : ℝ) :
    open scoped Matrix.Norms.Operator in
    HasDerivAt (fun s : ℝ => NormedSpace.exp (s • A)) (NormedSpace.exp (t • A) * A) t := by
  open scoped Matrix.Norms.Operator in
  exact hasDerivAt_exp_smul_const A t

set_option backward.isDefEq.respectTransparency false in
private lemma matrix_hasDerivAt_exp_smul' {ι : Type*} [Fintype ι] [DecidableEq ι]
    (A : Matrix ι ι ℝ) (t : ℝ) :
    open scoped Matrix.Norms.Operator in
    HasDerivAt (fun s : ℝ => NormedSpace.exp (s • A)) (A * NormedSpace.exp (t • A)) t := by
  open scoped Matrix.Norms.Operator in
  exact hasDerivAt_exp_smul_const' A t

set_option backward.isDefEq.respectTransparency false in
private lemma matrix_exp_sub_exp_eq_integral {ι : Type*} [Fintype ι] [DecidableEq ι]
    (A B : Matrix ι ι ℝ) (t : ℝ) :
    open scoped Matrix.Norms.Operator in
    NormedSpace.exp (t • B) - NormedSpace.exp (t • A) =
      ∫ s in (0 : ℝ)..t, NormedSpace.exp ((t - s) • A) * (B - A) * NormedSpace.exp (s • B) := by
  open scoped Matrix.Norms.Operator in
  let g : ℝ → Matrix ι ι ℝ := fun s => NormedSpace.exp ((t - s) • A) * NormedSpace.exp (s • B)
  have hg : ∀ s ∈ Set.uIcc (0 : ℝ) t,
      HasDerivAt g (NormedSpace.exp ((t - s) • A) * (B - A) * NormedSpace.exp (s • B)) s := by
    intro s _
    have hsub : HasDerivAt (fun u : ℝ => t - u) (-1) s := by
      exact ((hasDerivAt_const s t).sub (hasDerivAt_id s)).congr_deriv (by norm_num)
    have h1 : HasDerivAt (fun u : ℝ => NormedSpace.exp ((t - u) • A))
        (-(NormedSpace.exp ((t - s) • A) * A)) s := by
      have hc := (hasDerivAt_exp_smul_const A (t - s)).scomp s hsub
      simpa [Function.comp_def] using hc
    have h2 : HasDerivAt (fun u : ℝ => NormedSpace.exp (u • B))
        (B * NormedSpace.exp (s • B)) s :=
      hasDerivAt_exp_smul_const' B s
    refine (h1.mul h2).congr_deriv ?_
    simp only [mul_sub, sub_mul, mul_assoc, neg_mul, mul_neg]
    abel
  have hcont : Continuous (fun s : ℝ =>
      NormedSpace.exp ((t - s) • A) * (B - A) * NormedSpace.exp (s • B)) := by
    have hA : Continuous (fun s : ℝ => NormedSpace.exp ((t - s) • A)) :=
      NormedSpace.exp_continuous.comp ((continuous_const.sub continuous_id).smul continuous_const)
    have hB : Continuous (fun s : ℝ => NormedSpace.exp (s • B)) :=
      NormedSpace.exp_continuous.comp (continuous_id.smul continuous_const)
    exact (hA.mul continuous_const).mul hB
  have hint := intervalIntegral.integral_eq_sub_of_hasDerivAt hg (hcont.intervalIntegrable 0 t)
  simpa [g] using hint.symm

set_option backward.isDefEq.respectTransparency false in
private lemma matrix_norm_exp_sub_one_sub_le {ι : Type*} [Fintype ι] [DecidableEq ι]
    (X : Matrix ι ι ℝ) :
    open scoped Matrix.Norms.Operator in
    ‖NormedSpace.exp X - (1 + X)‖ ≤ ‖X‖ ^ 2 * Real.exp ‖X‖ := by
  open scoped Matrix.Norms.Operator in
  have hsum : HasSum (fun n : ℕ => (n.factorial : ℝ)⁻¹ • X ^ n) (NormedSpace.exp X) := by
    rw [NormedSpace.exp_eq_tsum (𝕂 := ℝ)]
    exact (NormedSpace.expSeries_summable' X).hasSum
  have htail : HasSum (fun j : ℕ => ((j + 2).factorial : ℝ)⁻¹ • X ^ (j + 2))
      (NormedSpace.exp X - (1 + X)) := by
    have h2 := (hasSum_nat_add_iff' 2).mpr hsum
    simpa [Finset.sum_range_succ, add_assoc] using h2
  have hterm : ∀ j : ℕ, ‖((j + 2).factorial : ℝ)⁻¹ • X ^ (j + 2)‖ ≤
      ‖X‖ ^ 2 * (‖X‖ ^ j / (j.factorial : ℝ)) := by
    intro j
    rw [norm_smul, Real.norm_eq_abs, abs_inv, abs_of_nonneg (Nat.cast_nonneg _)]
    calc
      ((j + 2).factorial : ℝ)⁻¹ * ‖X ^ (j + 2)‖
          ≤ ((j + 2).factorial : ℝ)⁻¹ * ‖X‖ ^ (j + 2) :=
        mul_le_mul_of_nonneg_left (norm_pow_le' X (by omega)) (by positivity)
      _ ≤ (j.factorial : ℝ)⁻¹ * (‖X‖ ^ 2 * ‖X‖ ^ j) := by
        rw [pow_add, mul_comm (‖X‖ ^ j)]
        refine mul_le_mul_of_nonneg_right ?_ (by positivity)
        have hfac : (j.factorial : ℝ) ≤ ((j + 2).factorial : ℝ) := by
          exact_mod_cast Nat.factorial_le (by omega)
        exact inv_anti₀ (by positivity) hfac
      _ = ‖X‖ ^ 2 * (‖X‖ ^ j / (j.factorial : ℝ)) := by ring
  have hnorm_sum : Summable (fun j : ℕ => ‖((j + 2).factorial : ℝ)⁻¹ • X ^ (j + 2)‖) :=
    Summable.of_nonneg_of_le (fun _ => norm_nonneg _) hterm
      ((Real.summable_pow_div_factorial ‖X‖).mul_left (‖X‖ ^ 2))
  calc
    ‖NormedSpace.exp X - (1 + X)‖
        ≤ ∑' j : ℕ, ‖((j + 2).factorial : ℝ)⁻¹ • X ^ (j + 2)‖ := by
      rw [← htail.tsum_eq]
      exact norm_tsum_le_tsum_norm hnorm_sum
    _ ≤ ∑' j : ℕ, ‖X‖ ^ 2 * (‖X‖ ^ j / (j.factorial : ℝ)) :=
      hnorm_sum.tsum_le_tsum hterm ((Real.summable_pow_div_factorial ‖X‖).mul_left (‖X‖ ^ 2))
    _ = ‖X‖ ^ 2 * Real.exp ‖X‖ := by
      rw [tsum_mul_left, Real.exp_eq_exp_ℝ, NormedSpace.exp_eq_tsum_div]

set_option backward.isDefEq.respectTransparency false in
private lemma matrix_norm_one_le {ι : Type*} [Fintype ι] [DecidableEq ι] :
    open scoped Matrix.Norms.Operator in
    ‖(1 : Matrix ι ι ℝ)‖ ≤ 1 := by
  open scoped Matrix.Norms.Operator in
  rw [Matrix.linfty_opNorm_def]
  have hle : ((Finset.univ : Finset ι).sup fun i : ι => ∑ j : ι, ‖(1 : Matrix ι ι ℝ) i j‖₊) ≤ 1 := by
    refine Finset.sup_le fun i _ => ?_
    rw [Finset.sum_eq_single i]
    · simp [Matrix.one_apply]
    · intro j _ hji
      simp [Matrix.one_apply, Ne.symm hji]
    · simp
  exact_mod_cast hle

set_option backward.isDefEq.respectTransparency false in
private lemma matrix_norm_pow_le {ι : Type*} [Fintype ι] [DecidableEq ι]
    (X : Matrix ι ι ℝ) (n : ℕ) :
    open scoped Matrix.Norms.Operator in
    ‖X ^ n‖ ≤ ‖X‖ ^ n := by
  open scoped Matrix.Norms.Operator in
  cases n with
  | zero =>
    rw [pow_zero, pow_zero]
    exact matrix_norm_one_le (ι := ι)
  | succ n => exact norm_pow_le' X (Nat.succ_pos n)

set_option backward.isDefEq.respectTransparency false in
private lemma matrix_norm_exp_le {ι : Type*} [Fintype ι] [DecidableEq ι]
    (X : Matrix ι ι ℝ) :
    open scoped Matrix.Norms.Operator in
    ‖NormedSpace.exp X‖ ≤ Real.exp ‖X‖ := by
  open scoped Matrix.Norms.Operator in
  have hsum : HasSum (fun n : ℕ => (n.factorial : ℝ)⁻¹ • X ^ n) (NormedSpace.exp X) := by
    rw [NormedSpace.exp_eq_tsum (𝕂 := ℝ)]
    exact (NormedSpace.expSeries_summable' X).hasSum
  have hterm : ∀ n : ℕ, ‖(n.factorial : ℝ)⁻¹ • X ^ n‖ ≤ ‖X‖ ^ n / (n.factorial : ℝ) := by
    intro n
    rw [norm_smul, Real.norm_eq_abs, abs_inv, abs_of_nonneg (Nat.cast_nonneg _), div_eq_inv_mul]
    exact mul_le_mul_of_nonneg_left (matrix_norm_pow_le X n) (by positivity)
  have hnorm_sum : Summable (fun n : ℕ => ‖(n.factorial : ℝ)⁻¹ • X ^ n‖) :=
    Summable.of_nonneg_of_le (fun _ => norm_nonneg _) hterm (Real.summable_pow_div_factorial ‖X‖)
  calc
    ‖NormedSpace.exp X‖ ≤ ∑' n : ℕ, ‖(n.factorial : ℝ)⁻¹ • X ^ n‖ := by
      rw [← hsum.tsum_eq]
      exact norm_tsum_le_tsum_norm hnorm_sum
    _ ≤ ∑' n : ℕ, ‖X‖ ^ n / (n.factorial : ℝ) :=
      hnorm_sum.tsum_le_tsum hterm (Real.summable_pow_div_factorial ‖X‖)
    _ = Real.exp ‖X‖ := by
      rw [Real.exp_eq_exp_ℝ, NormedSpace.exp_eq_tsum_div]

set_option backward.isDefEq.respectTransparency false in
private lemma matrix_tendsto_one_add_div_pow_exp {ι : Type*} [Fintype ι] [DecidableEq ι]
    (A : Matrix ι ι ℝ) (t : ℝ) :
    Tendsto (fun N : ℕ => (1 + (t / (N : ℝ)) • A) ^ N) atTop (𝓝 (NormedSpace.exp (t • A))) := by
  open scoped Matrix.Norms.Operator in
  let X : Matrix ι ι ℝ := t • A
  let M : ℝ := ‖X‖
  rw [Metric.tendsto_nhds]
  intro ε hε
  have hlim : Tendsto (fun N : ℕ => (M ^ 2 * Real.exp (2 * M)) / (N : ℝ)) atTop (𝓝 0) :=
    tendsto_const_nhds.div_atTop tendsto_natCast_atTop_atTop
  have hev := (tendsto_order.mp hlim).2 ε hε
  filter_upwards [hev, eventually_ge_atTop 1] with N hN hN1
  rw [dist_eq_norm]
  have hNpos : (0 : ℝ) < (N : ℝ) := Nat.cast_pos.mpr hN1
  let Y : Matrix ι ι ℝ := ((N : ℝ)⁻¹) • X
  let B : Matrix ι ι ℝ := 1 + Y
  let E : Matrix ι ι ℝ := NormedSpace.exp Y
  have hB_eq : 1 + (t / (N : ℝ)) • A = B := by
    simp [B, Y, X, smul_smul, div_eq_inv_mul, mul_comm]
  have hEN : E ^ N = NormedSpace.exp X := by
    have : E ^ N = NormedSpace.exp ((N : ℕ) • Y) := (NormedSpace.exp_nsmul N Y).symm
    rw [this]
    congr 1
    rw [← Nat.cast_smul_eq_nsmul ℝ N Y]
    dsimp only [Y]
    rw [smul_smul, mul_inv_cancel₀ hNpos.ne', one_smul]
  have hcomm : Commute B E := by
    have hYX : Commute Y E := (Commute.refl Y).exp_right
    exact (Commute.one_left E).add_left hYX
  have hsub : B ^ N - E ^ N = ∑ k ∈ Finset.range N, B ^ k * (B - E) * E ^ (N - 1 - k) := by
    have htele : ∀ n : ℕ, B ^ n - E ^ n =
        ∑ k ∈ Finset.range n, B ^ k * (B - E) * E ^ (n - 1 - k) := by
      intro n
      induction n with
      | zero => simp
      | succ n ih =>
        rw [Finset.sum_range_succ, Nat.add_sub_cancel, Nat.sub_self, pow_zero, mul_one]
        have hsum_eq : ∑ k ∈ Finset.range n, B ^ k * (B - E) * E ^ (n - k) =
            (∑ k ∈ Finset.range n, B ^ k * (B - E) * E ^ (n - 1 - k)) * E := by
          rw [Finset.sum_mul]
          refine Finset.sum_congr rfl fun k hk => ?_
          rw [Finset.mem_range] at hk
          have : n - k = (n - 1 - k) + 1 := by omega
          rw [this, pow_succ]
          simp only [mul_assoc]
        rw [hsum_eq, ← ih, pow_succ, pow_succ, sub_mul, mul_sub, hcomm.pow_left n]
        abel
    exact htele N
  have hYnorm : ‖Y‖ = M / (N : ℝ) := by
    rw [norm_smul, Real.norm_eq_abs, abs_inv, abs_of_nonneg hNpos.le, div_eq_inv_mul]
  have hBnorm : ‖B‖ ≤ Real.exp (M / (N : ℝ)) := by
    calc
      ‖B‖ ≤ ‖(1 : Matrix ι ι ℝ)‖ + ‖Y‖ := norm_add_le _ _
      _ ≤ 1 + M / (N : ℝ) := by
        rw [hYnorm]
        linarith [matrix_norm_one_le (ι := ι)]
      _ ≤ Real.exp (M / (N : ℝ)) := by linarith [Real.add_one_le_exp (M / (N : ℝ))]
  have hEnorm : ‖E‖ ≤ Real.exp (M / (N : ℝ)) := by
    rw [← hYnorm]
    exact matrix_norm_exp_le Y
  have hBEnorm : ‖B - E‖ ≤ (M / (N : ℝ)) ^ 2 * Real.exp (M / (N : ℝ)) := by
    rw [← norm_neg, neg_sub, ← hYnorm]
    exact matrix_norm_exp_sub_one_sub_le Y
  have hMdiv : M / (N : ℝ) ≤ M := div_le_self (norm_nonneg X) (by exact_mod_cast hN1)
  rw [hB_eq, ← hEN, hsub]
  calc
    ‖∑ k ∈ Finset.range N, B ^ k * (B - E) * E ^ (N - 1 - k)‖
        ≤ ∑ k ∈ Finset.range N, ‖B ^ k * (B - E) * E ^ (N - 1 - k)‖ :=
      norm_sum_le _ _
    _ ≤ ∑ _k ∈ Finset.range N,
          Real.exp M * ((M / (N : ℝ)) ^ 2 * Real.exp M) := by
      refine Finset.sum_le_sum fun k hk => ?_
      rw [Finset.mem_range] at hk
      calc
        ‖B ^ k * (B - E) * E ^ (N - 1 - k)‖
            ≤ ‖B ^ k‖ * ‖B - E‖ * ‖E ^ (N - 1 - k)‖ :=
          (norm_mul_le _ _).trans (mul_le_mul_of_nonneg_right (norm_mul_le _ _) (norm_nonneg _))
        _ ≤ ‖B‖ ^ k * ‖B - E‖ * ‖E‖ ^ (N - 1 - k) := by
          gcongr
          · exact matrix_norm_pow_le B k
          · exact matrix_norm_pow_le E (N - 1 - k)
        _ ≤ Real.exp (M / (N : ℝ)) ^ k * ((M / (N : ℝ)) ^ 2 * Real.exp (M / (N : ℝ))) *
              Real.exp (M / (N : ℝ)) ^ (N - 1 - k) := by
          gcongr
        _ = (Real.exp (M / (N : ℝ)) ^ k * Real.exp (M / (N : ℝ)) ^ (N - 1 - k)) *
              ((M / (N : ℝ)) ^ 2 * Real.exp (M / (N : ℝ))) := by ring
        _ ≤ Real.exp M * ((M / (N : ℝ)) ^ 2 * Real.exp M) := by
          rw [← pow_add, ← Real.exp_nat_mul]
          have hle : ((k + (N - 1 - k) : ℕ) : ℝ) * (M / (N : ℝ)) ≤ M := by
            have hk_eq : k + (N - 1 - k) = N - 1 := by omega
            rw [hk_eq]
            have hleN : ((N - 1 : ℕ) : ℝ) ≤ (N : ℝ) := by exact_mod_cast Nat.sub_le N 1
            calc
              ((N - 1 : ℕ) : ℝ) * (M / (N : ℝ)) ≤ (N : ℝ) * (M / (N : ℝ)) :=
                mul_le_mul_of_nonneg_right hleN (by positivity)
              _ = M := mul_div_cancel₀ M hNpos.ne'
          gcongr
    _ = (M ^ 2 * Real.exp (2 * M)) / (N : ℝ) := by
      simp only [Finset.sum_const, Finset.card_range, nsmul_eq_mul]
      have : Real.exp (2 * M) = Real.exp M * Real.exp M := by rw [two_mul, Real.exp_add]
      rw [this]
      field_simp [hNpos.ne']
    _ < ε := hN

set_option backward.isDefEq.respectTransparency false in
private lemma matrix_exp_nonneg_of_nonneg {ι : Type*} [Fintype ι] [DecidableEq ι]
    {A : Matrix ι ι ℝ} (hA : ∀ i j, 0 ≤ A i j) (i j : ι) :
    0 ≤ NormedSpace.exp A i j := by
  open scoped Matrix.Norms.Operator in
  have hpow : ∀ n : ℕ, ∀ a b, 0 ≤ (A ^ n) a b := by
    intro n
    induction n with
    | zero =>
      intro a b
      by_cases hab : a = b <;> simp [hab]
    | succ n ih =>
      intro a b
      rw [pow_succ, Matrix.mul_apply]
      exact Finset.sum_nonneg fun k _ => mul_nonneg (ih a k) (hA k b)
  have hsum : HasSum (fun n : ℕ => (n.factorial : ℝ)⁻¹ • A ^ n) (NormedSpace.exp A) := by
    rw [NormedSpace.exp_eq_tsum (𝕂 := ℝ)]
    exact (NormedSpace.expSeries_summable' A).hasSum
  have heval : Continuous (fun M : Matrix ι ι ℝ => M i j) :=
    (continuous_apply j).comp (continuous_apply i)
  have hsum_ij : HasSum (fun n : ℕ => ((n.factorial : ℝ)⁻¹ • A ^ n) i j)
      (NormedSpace.exp A i j) :=
    hsum.map (⟨⟨fun M : Matrix ι ι ℝ => M i j, rfl⟩, fun _ _ => rfl⟩ : Matrix ι ι ℝ →+ ℝ) heval
  rw [← hsum_ij.tsum_eq]
  exact tsum_nonneg fun n => mul_nonneg (by positivity) (hpow n i j)

set_option backward.isDefEq.respectTransparency false in
private lemma matrix_exp_mulVec_const_of_rowSum_zero {ι : Type*} [Fintype ι] [DecidableEq ι]
    {A : Matrix ι ι ℝ} (hrow : ∀ i, ∑ j, A i j = 0) (t : ℝ) (i : ι) :
    ∑ j, NormedSpace.exp (t • A) i j = 1 := by
  open scoped Matrix.Norms.Operator in
  have hpow : ∀ n : ℕ, 1 ≤ n → ∀ a, ∑ b, ((t • A) ^ n) a b = 0 := by
    intro n hn
    induction n with
    | zero => omega
    | succ n ih =>
      intro a
      cases n with
      | zero =>
        simp [Matrix.smul_apply, ← Finset.mul_sum, hrow]
      | succ n =>
        rw [pow_succ]
        simp_rw [Matrix.mul_apply]
        calc
          ∑ b, ∑ k, ((t • A) ^ (n + 1)) a k * (t • A) k b
              = ∑ k, ((t • A) ^ (n + 1)) a k * ∑ b, (t • A) k b := by
            rw [Finset.sum_comm]
            refine Finset.sum_congr rfl fun k _ => (Finset.mul_sum _ _ _).symm
          _ = 0 := by
            refine Finset.sum_eq_zero fun k _ => ?_
            simp [Matrix.smul_apply, ← Finset.mul_sum, hrow]
  have hsum : HasSum (fun n : ℕ => (n.factorial : ℝ)⁻¹ • (t • A) ^ n)
      (NormedSpace.exp (t • A)) := by
    rw [NormedSpace.exp_eq_tsum (𝕂 := ℝ)]
    exact (NormedSpace.expSeries_summable' (t • A)).hasSum
  have heval : Continuous (fun M : Matrix ι ι ℝ => ∑ j, M i j) :=
    continuous_finsetSum _ fun j _ => (continuous_apply j).comp (continuous_apply i)
  have hsum_row : HasSum (fun n : ℕ => ∑ j, ((n.factorial : ℝ)⁻¹ • (t • A) ^ n) i j)
      (∑ j, NormedSpace.exp (t • A) i j) :=
    hsum.map
      (⟨⟨fun M : Matrix ι ι ℝ => ∑ j, M i j, by simp⟩,
        fun M N => by simp [Finset.sum_add_distrib]⟩ : Matrix ι ι ℝ →+ ℝ)
      heval
  rw [← hsum_row.tsum_eq, tsum_eq_single 0]
  · simp [Matrix.one_apply]
  · intro n hn
    simp only [Matrix.smul_apply, smul_eq_mul, ← Finset.mul_sum]
    rw [hpow n (Nat.pos_of_ne_zero hn) i, mul_zero]

/-- Generator updating only sites in `Λ₁ ⊆ Λ₂`, holding spins outside `Λ₂` at `+1`. -/
private def subGenerator (β : ℝ) (J : Couplings d) (Λ₁ Λ₂ : Finset (Site d)) (h : Λ₁ ⊆ Λ₂) :
    Matrix (Pattern Λ₂) (Pattern Λ₂) ℝ :=
  fun a b =>
    (∑ x : Λ₁,
      if Function.update a ⟨x.1, h x.2⟩ (b ⟨x.1, h x.2⟩) = b then
        siteProbability β J (replace Λ₂ a (fun _ => true)) x.1 (b ⟨x.1, h x.2⟩)
      else 0) - (if a = b then (Λ₁.card : ℝ) else 0)

private lemma subGenerator_self (β : ℝ) (J : Couplings d) (Λ : Finset (Site d)) :
    subGenerator β J Λ Λ (Finset.Subset.refl Λ) = boxGenerator β J Λ := by
  rfl

private lemma subGenerator_add_card_nonneg (β : ℝ) (J : Couplings d)
    {Λ₁ Λ₂ : Finset (Site d)} (h : Λ₁ ⊆ Λ₂) (a b : Pattern Λ₂) :
    0 ≤ (subGenerator β J Λ₁ Λ₂ h + (Λ₁.card : ℝ) • (1 : Matrix (Pattern Λ₂) (Pattern Λ₂) ℝ)) a b := by
  simp only [Matrix.add_apply, Matrix.smul_apply, Matrix.one_apply, smul_eq_mul, mul_ite, mul_one,
    mul_zero, subGenerator, sub_add_cancel]
  refine Finset.sum_nonneg fun x _ => ?_
  split_ifs
  · exact siteProbability_nonneg _ _ _ _ _
  · exact le_rfl

private lemma subGenerator_rowSum (β : ℝ) (J : Couplings d)
    {Λ₁ Λ₂ : Finset (Site d)} (h : Λ₁ ⊆ Λ₂) (a : Pattern Λ₂) :
    ∑ b : Pattern Λ₂, subGenerator β J Λ₁ Λ₂ h a b = 0 := by
  simp only [subGenerator, Finset.sum_sub_distrib, Finset.sum_ite_eq, Finset.mem_univ, ↓reduceIte]
  rw [Finset.sum_comm]
  have hterm : ∀ x : Λ₁,
      (∑ b : Pattern Λ₂,
        if Function.update a ⟨x.1, h x.2⟩ (b ⟨x.1, h x.2⟩) = b then
          siteProbability β J (replace Λ₂ a (fun _ => true)) x.1 (b ⟨x.1, h x.2⟩)
        else 0) = 1 := by
    intro x
    let x' : Λ₂ := ⟨x.1, h x.2⟩
    let aT : Pattern Λ₂ := Function.update a x' true
    let aF : Pattern Λ₂ := Function.update a x' false
    have hne : aT ≠ aF := by
      intro heq
      have := congr_fun heq x'
      simp [aT, aF] at this
    rw [Finset.sum_eq_add aT aF hne]
    · have h1 : aT x' = true := Function.update_self x' true a
      have h2 : aF x' = false := Function.update_self x' false a
      have h1' : Function.update a x' (aT x') = aT := by rw [h1]
      have h2' : Function.update a x' (aF x') = aF := by rw [h2]
      change (if Function.update a x' (aT x') = aT then
          siteProbability β J (replace Λ₂ a (fun _ => true)) x.1 (aT x') else 0) +
        (if Function.update a x' (aF x') = aF then
          siteProbability β J (replace Λ₂ a (fun _ => true)) x.1 (aF x') else 0) = 1
      rw [ite_eq_left_iff.mpr (fun hnot => absurd h1' hnot),
        ite_eq_left_iff.mpr (fun hnot => absurd h2' hnot), h1, h2]
      exact siteProbability_true_add_false β J _ x.1
    · intro b _ ⟨hb1, hb2⟩
      rw [ite_eq_right_iff]
      intro hupd
      cases hbx : b x' with
      | true => exact absurd (by rw [← hupd, hbx]) hb1
      | false => exact absurd (by rw [← hupd, hbx]) hb2
    · intro hnot; exact absurd (Finset.mem_univ _) hnot
    · intro hnot; exact absurd (Finset.mem_univ _) hnot
  simp [hterm]

set_option backward.isDefEq.respectTransparency false in
private lemma exp_subGenerator_nonneg (β : ℝ) (J : Couplings d)
    {Λ₁ Λ₂ : Finset (Site d)} (h : Λ₁ ⊆ Λ₂) {t : ℝ} (ht : 0 ≤ t) (a b : Pattern Λ₂) :
    0 ≤ NormedSpace.exp (t • subGenerator β J Λ₁ Λ₂ h) a b := by
  let L := subGenerator β J Λ₁ Λ₂ h
  let c : ℝ := Λ₁.card
  let M : Matrix (Pattern Λ₂) (Pattern Λ₂) ℝ := L + c • 1
  have hsplit : t • L = (-(t * c)) • (1 : Matrix (Pattern Λ₂) (Pattern Λ₂) ℝ) + t • M := by
    simp only [M, smul_add, smul_smul, neg_smul]
    abel
  have hcomm : Commute ((-(t * c)) • (1 : Matrix (Pattern Λ₂) (Pattern Λ₂) ℝ)) (t • M) :=
    ((Commute.one_left _).smul_left _).smul_right _
  rw [show t • subGenerator β J Λ₁ Λ₂ h = t • L from rfl, hsplit,
    Matrix.exp_add_of_commute _ _ hcomm, matrix_exp_smul_one, smul_mul_assoc, one_mul,
    Matrix.smul_apply, smul_eq_mul]
  refine mul_nonneg (Real.exp_pos _).le ?_
  exact matrix_exp_nonneg_of_nonneg (fun u v => mul_nonneg ht (subGenerator_add_card_nonneg β J h u v)) a b

set_option backward.isDefEq.respectTransparency false in
private lemma exp_subGenerator_diag_pos (β : ℝ) (J : Couplings d)
    {Λ₁ Λ₂ : Finset (Site d)} (h : Λ₁ ⊆ Λ₂) {t : ℝ} (ht : 0 ≤ t) (a : Pattern Λ₂) :
    Real.exp (-(t * Λ₁.card)) ≤ NormedSpace.exp (t • subGenerator β J Λ₁ Λ₂ h) a a := by
  open scoped Matrix.Norms.Operator in
  let L := subGenerator β J Λ₁ Λ₂ h
  let c : ℝ := Λ₁.card
  let M : Matrix (Pattern Λ₂) (Pattern Λ₂) ℝ := L + c • 1
  have hsplit : t • L = (-(t * c)) • (1 : Matrix (Pattern Λ₂) (Pattern Λ₂) ℝ) + t • M := by
    simp only [M, smul_add, smul_smul, neg_smul]
    abel
  have hcomm : Commute ((-(t * c)) • (1 : Matrix (Pattern Λ₂) (Pattern Λ₂) ℝ)) (t • M) :=
    ((Commute.one_left _).smul_left _).smul_right _
  rw [show t • subGenerator β J Λ₁ Λ₂ h = t • L from rfl, hsplit,
    Matrix.exp_add_of_commute _ _ hcomm, matrix_exp_smul_one, smul_mul_assoc, one_mul,
    Matrix.smul_apply, smul_eq_mul]
  suffices hge1 : 1 ≤ NormedSpace.exp (t • M) a a by
    simpa using mul_le_mul_of_nonneg_left hge1 (Real.exp_pos _).le
  have hMnn : ∀ u v, 0 ≤ (t • M) u v := fun u v =>
    mul_nonneg ht (subGenerator_add_card_nonneg β J h u v)
  have hpow : ∀ n : ℕ, ∀ u v, 0 ≤ ((t • M) ^ n) u v := by
    intro n
    induction n with
    | zero => intro u v; by_cases huv : u = v <;> simp [huv]
    | succ n ih =>
      intro u v
      rw [pow_succ, Matrix.mul_apply]
      exact Finset.sum_nonneg fun k _ => mul_nonneg (ih u k) (hMnn k v)
  have hsum : HasSum (fun n : ℕ => (n.factorial : ℝ)⁻¹ • (t • M) ^ n)
      (NormedSpace.exp (t • M)) := by
    rw [NormedSpace.exp_eq_tsum (𝕂 := ℝ)]
    exact (NormedSpace.expSeries_summable' (t • M)).hasSum
  have heval : Continuous (fun X : Matrix (Pattern Λ₂) (Pattern Λ₂) ℝ => X a a) :=
    (continuous_apply a).comp (continuous_apply a)
  have hsum_aa : HasSum (fun n : ℕ => ((n.factorial : ℝ)⁻¹ • (t • M) ^ n) a a)
      (NormedSpace.exp (t • M) a a) :=
    hsum.map (⟨⟨fun X : Matrix (Pattern Λ₂) (Pattern Λ₂) ℝ => X a a, rfl⟩,
      fun _ _ => rfl⟩ : Matrix (Pattern Λ₂) (Pattern Λ₂) ℝ →+ ℝ) heval
  rw [← hsum_aa.tsum_eq]
  have hle := hsum_aa.summable.le_tsum 0 (fun n _ => mul_nonneg (by positivity) (hpow n a a))
  simpa [Matrix.one_apply] using hle

private lemma exp_subGenerator_rowSum (β : ℝ) (J : Couplings d)
    {Λ₁ Λ₂ : Finset (Site d)} (h : Λ₁ ⊆ Λ₂) (t : ℝ) (a : Pattern Λ₂) :
    ∑ b : Pattern Λ₂, NormedSpace.exp (t • subGenerator β J Λ₁ Λ₂ h) a b = 1 :=
  matrix_exp_mulVec_const_of_rowSum_zero (subGenerator_rowSum β J h) t a

private lemma exp_boxGenerator_nonneg (β : ℝ) (J : Couplings d) (Λ : Finset (Site d))
    {t : ℝ} (ht : 0 ≤ t) (a b : Pattern Λ) :
    0 ≤ NormedSpace.exp (t • boxGenerator β J Λ) a b :=
  exp_subGenerator_nonneg β J (Finset.Subset.refl Λ) ht a b

private lemma exp_boxGenerator_rowSum (β : ℝ) (J : Couplings d) (Λ : Finset (Site d))
    (t : ℝ) (a : Pattern Λ) :
    ∑ b : Pattern Λ, NormedSpace.exp (t • boxGenerator β J Λ) a b = 1 :=
  exp_subGenerator_rowSum β J (Finset.Subset.refl Λ) t a

private def extTrue {Λ₁ Λ₂ : Finset (Site d)} (_h : Λ₁ ⊆ Λ₂) (a : Pattern Λ₁) : Pattern Λ₂ :=
  fun x => if hx : x.1 ∈ Λ₁ then a ⟨x.1, hx⟩ else true

private lemma replace_extTrue {Λ₁ Λ₂ : Finset (Site d)} (h : Λ₁ ⊆ Λ₂) (a : Pattern Λ₁) :
    replace Λ₂ (extTrue h a) (fun _ => true) = replace Λ₁ a (fun _ => true) := by
  funext x
  by_cases hx1 : x ∈ Λ₁
  · simp [replace, extTrue, hx1, h hx1]
  · by_cases hx2 : x ∈ Λ₂ <;> simp [replace, extTrue, hx1, hx2]

private lemma subGenerator_extTrue_apply {β : ℝ} {J : Couplings d}
    {Λ₁ Λ₂ : Finset (Site d)} (h : Λ₁ ⊆ Λ₂) (a₁ : Pattern Λ₁) (b : Pattern Λ₂) :
    subGenerator β J Λ₁ Λ₂ h (extTrue h a₁) b =
      if hb : ∀ x : Λ₂, x.1 ∉ Λ₁ → b x = true then
        boxGenerator β J Λ₁ a₁ (fun x => b ⟨x.1, h x.2⟩)
      else 0 := by
  by_cases hb : ∀ x : Λ₂, x.1 ∉ Λ₁ → b x = true
  · rw [dite_eq_left_iff.mpr (fun hnot => absurd hb hnot)]
    have hb_eq : b = extTrue h (fun x => b ⟨x.1, h x.2⟩) := by
      funext x
      by_cases hx : x.1 ∈ Λ₁
      · simp [extTrue, hx]
      · simp [extTrue, hx, hb x hx]
    have heq_iff : extTrue h a₁ = b ↔ a₁ = (fun x => b ⟨x.1, h x.2⟩) := by
      constructor
      · intro heq; funext x; have := congr_fun heq ⟨x.1, h x.2⟩; simpa [extTrue, x.2] using this
      · intro heq; rw [hb_eq, heq]
    unfold subGenerator boxGenerator
    rw [replace_extTrue]
    congr 1
    · refine Finset.sum_congr rfl fun x _ => ?_
      have hupd : Function.update (extTrue h a₁) ⟨x.1, h x.2⟩ (b ⟨x.1, h x.2⟩) = b ↔
          Function.update a₁ x (b ⟨x.1, h x.2⟩) = (fun y => b ⟨y.1, h y.2⟩) := by
        constructor
        · intro hu; funext y
          have := congr_fun hu ⟨y.1, h y.2⟩
          by_cases hyx : y = x
          · subst hyx; simp
          · have hne : (⟨y.1, h y.2⟩ : Λ₂) ≠ ⟨x.1, h x.2⟩ :=
              fun hc => hyx (Subtype.ext (congr_arg (Subtype.val : Λ₂ → Site d) hc))
            simpa [Function.update_of_ne hyx, Function.update_of_ne hne, extTrue, y.2] using this
        · intro hu; funext y
          by_cases hy : y.1 ∈ Λ₁
          · by_cases hyx : (⟨y.1, hy⟩ : Λ₁) = x
            · have hy_val : y.1 = x.1 := congr_arg Subtype.val hyx
              have hy_eq : y = ⟨x.1, h x.2⟩ := Subtype.ext hy_val
              subst hy_eq; simp
            · have hne : y ≠ ⟨x.1, h x.2⟩ := by
                intro hc
                apply hyx
                exact Subtype.ext (congr_arg (Subtype.val : Λ₂ → Site d) hc)
              have hval := congr_fun hu ⟨y.1, hy⟩
              simpa [Function.update_of_ne hne, Function.update_of_ne hyx, extTrue, hy] using hval
          · have hne : y ≠ ⟨x.1, h x.2⟩ := fun hc => hy (congr_arg Subtype.val hc ▸ x.2)
            simp [Function.update_of_ne hne, extTrue, hy, hb y hy]
      simp [hupd]
    · simp [heq_iff]
  · rw [dite_eq_right_iff.mpr (fun hyes => absurd hyes hb)]
    have hnot : ∃ y : Λ₂, y.1 ∉ Λ₁ ∧ b y ≠ true := by
      by_contra hall
      apply hb
      intro y hy
      by_contra hby
      exact hall ⟨y, hy, hby⟩
    rcases hnot with ⟨y, hy1, hyb⟩
    have hne_ab : extTrue h a₁ ≠ b := by
      intro heq
      have hval := congr_fun heq y
      simp only [extTrue, hy1, ↓reduceDIte] at hval
      exact hyb hval.symm
    unfold subGenerator
    rw [ite_eq_right_iff.mpr (fun heq => absurd heq hne_ab), sub_zero]
    refine Finset.sum_eq_zero fun x _ => ?_
    rw [ite_eq_right_iff]
    intro hu
    have hne : y ≠ ⟨x.1, h x.2⟩ := fun hc => hy1 (congr_arg Subtype.val hc ▸ x.2)
    have hval := congr_fun hu y
    simp only [Function.update_of_ne hne, extTrue, hy1, ↓reduceDIte] at hval
    exact absurd hval.symm hyb

set_option backward.isDefEq.respectTransparency false in
private lemma exp_subGenerator_mulVec_extTrue {β : ℝ} {J : Couplings d}
    {Λ₁ Λ₂ : Finset (Site d)} (h : Λ₁ ⊆ Λ₂) (t : ℝ) (f : Spins d → ℝ) (a₁ : Pattern Λ₁) :
    ((NormedSpace.exp (t • subGenerator β J Λ₁ Λ₂ h)).mulVec
        (fun b => f (replace Λ₂ b (fun _ => true)))) (extTrue h a₁) =
      ((NormedSpace.exp (t • boxGenerator β J Λ₁)).mulVec
        (fun b₁ => f (replace Λ₁ b₁ (fun _ => true)))) a₁ := by
  open scoped Matrix.Norms.Operator in
  have hpow : ∀ n : ℕ, ∀ u : Pattern Λ₁,
      (((t • subGenerator β J Λ₁ Λ₂ h) ^ n).mulVec
          (fun b => f (replace Λ₂ b (fun _ => true)))) (extTrue h u) =
        (((t • boxGenerator β J Λ₁) ^ n).mulVec
          (fun b₁ => f (replace Λ₁ b₁ (fun _ => true)))) u := by
    intro n
    induction n with
    | zero =>
      intro u
      simp [Matrix.one_mulVec, replace_extTrue]
    | succ n ih =>
      intro u
      rw [pow_succ', pow_succ', ← Matrix.mulVec_mulVec, ← Matrix.mulVec_mulVec]
      change ∑ b : Pattern Λ₂, (t * subGenerator β J Λ₁ Λ₂ h (extTrue h u) b) *
          (((t • subGenerator β J Λ₁ Λ₂ h) ^ n).mulVec
            (fun c => f (replace Λ₂ c (fun _ => true)))) b =
        ∑ b₁ : Pattern Λ₁, (t * boxGenerator β J Λ₁ u b₁) *
          (((t • boxGenerator β J Λ₁) ^ n).mulVec
            (fun c₁ => f (replace Λ₁ c₁ (fun _ => true)))) b₁
      rw [← Finset.sum_filter_add_sum_filter_not (s := Finset.univ)
        (p := fun b : Pattern Λ₂ => ∀ x : Λ₂, x.1 ∉ Λ₁ → b x = true)]
      have hzero : ∑ b ∈ Finset.univ.filter (fun b : Pattern Λ₂ =>
          ¬ ∀ x : Λ₂, x.1 ∉ Λ₁ → b x = true),
          t * subGenerator β J Λ₁ Λ₂ h (extTrue h u) b *
            (((t • subGenerator β J Λ₁ Λ₂ h) ^ n).mulVec
              (fun c => f (replace Λ₂ c (fun _ => true)))) b = 0 := by
        refine Finset.sum_eq_zero fun b hb => ?_
        rw [Finset.mem_filter] at hb
        rw [subGenerator_extTrue_apply h u b,
          dite_eq_right_iff.mpr (fun hyes => absurd hyes hb.2), mul_zero, zero_mul]
      rw [hzero, add_zero]
      refine Finset.sum_bij (fun b _ => (fun x : Λ₁ => b ⟨x.1, h x.2⟩))
        (fun _ _ => Finset.mem_univ _) ?_ ?_ ?_
      · intro b1 hb1 b2 hb2 hEq
        rw [Finset.mem_filter] at hb1 hb2
        funext x
        by_cases hx : x.1 ∈ Λ₁
        · exact congr_fun hEq ⟨x.1, hx⟩
        · rw [hb1.2 x hx, hb2.2 x hx]
      · intro b₁ _
        refine ⟨extTrue h b₁, Finset.mem_filter.mpr ⟨Finset.mem_univ _, fun x hx => by
          simp [extTrue, hx]⟩, ?_⟩
        funext x; simp [extTrue, x.2]
      · intro b hb
        rw [Finset.mem_filter] at hb
        have hb_eq : b = extTrue h (fun x : Λ₁ => b ⟨x.1, h x.2⟩) := by
          funext x
          by_cases hx : x.1 ∈ Λ₁
          · simp [extTrue, hx]
          · simp [extTrue, hx, hb.2 x hx]
        rw [subGenerator_extTrue_apply h u b,
          dite_eq_left_iff.mpr (fun hnot => absurd hb.2 hnot)]
        have hih : (((t • subGenerator β J Λ₁ Λ₂ h) ^ n).mulVec
            (fun c => f (replace Λ₂ c (fun _ => true)))) b =
            (((t • boxGenerator β J Λ₁) ^ n).mulVec
            (fun c₁ => f (replace Λ₁ c₁ (fun _ => true)))) (fun x : Λ₁ => b ⟨x.1, h x.2⟩) := by
          conv_lhs => rw [hb_eq]
          exact ih (fun x : Λ₁ => b ⟨x.1, h x.2⟩)
        rw [hih]
  have hsum2 : HasSum (fun n : ℕ => (n.factorial : ℝ)⁻¹ • (t • subGenerator β J Λ₁ Λ₂ h) ^ n)
      (NormedSpace.exp (t • subGenerator β J Λ₁ Λ₂ h)) := by
    rw [NormedSpace.exp_eq_tsum (𝕂 := ℝ)]
    exact (NormedSpace.expSeries_summable' _).hasSum
  have hsum1 : HasSum (fun n : ℕ => (n.factorial : ℝ)⁻¹ • (t • boxGenerator β J Λ₁) ^ n)
      (NormedSpace.exp (t • boxGenerator β J Λ₁)) := by
    rw [NormedSpace.exp_eq_tsum (𝕂 := ℝ)]
    exact (NormedSpace.expSeries_summable' _).hasSum
  have heval2 : Continuous (fun M : Matrix (Pattern Λ₂) (Pattern Λ₂) ℝ =>
      (M.mulVec (fun b => f (replace Λ₂ b (fun _ => true)))) (extTrue h a₁)) := by
    change Continuous (fun M : Matrix (Pattern Λ₂) (Pattern Λ₂) ℝ =>
      ∑ b : Pattern Λ₂, M (extTrue h a₁) b * f (replace Λ₂ b (fun _ => true)))
    refine continuous_finsetSum _ fun b _ => ?_
    have hcont_entry : Continuous (fun M : Matrix (Pattern Λ₂) (Pattern Λ₂) ℝ => M (extTrue h a₁) b) :=
      (continuous_apply b).comp (continuous_apply (extTrue h a₁))
    exact hcont_entry.mul continuous_const
  have heval1 : Continuous (fun M : Matrix (Pattern Λ₁) (Pattern Λ₁) ℝ =>
      (M.mulVec (fun b₁ => f (replace Λ₁ b₁ (fun _ => true)))) a₁) := by
    change Continuous (fun M : Matrix (Pattern Λ₁) (Pattern Λ₁) ℝ =>
      ∑ b₁ : Pattern Λ₁, M a₁ b₁ * f (replace Λ₁ b₁ (fun _ => true)))
    refine continuous_finsetSum _ fun b₁ _ => ?_
    have hcont_entry : Continuous (fun M : Matrix (Pattern Λ₁) (Pattern Λ₁) ℝ => M a₁ b₁) :=
      (continuous_apply b₁).comp (continuous_apply a₁)
    exact hcont_entry.mul continuous_const
  let φ2 : Matrix (Pattern Λ₂) (Pattern Λ₂) ℝ →+ ℝ :=
    ⟨⟨fun M => (M.mulVec (fun b => f (replace Λ₂ b (fun _ => true)))) (extTrue h a₁), by
      simp [Matrix.zero_mulVec]⟩, fun M N => by simp [Matrix.add_mulVec]⟩
  let φ1 : Matrix (Pattern Λ₁) (Pattern Λ₁) ℝ →+ ℝ :=
    ⟨⟨fun M => (M.mulVec (fun b₁ => f (replace Λ₁ b₁ (fun _ => true)))) a₁, by
      simp [Matrix.zero_mulVec]⟩, fun M N => by simp [Matrix.add_mulVec]⟩
  have hs2 := (hsum2.map φ2 heval2).tsum_eq
  have hs1 := (hsum1.map φ1 heval1).tsum_eq
  change φ2 (NormedSpace.exp (t • subGenerator β J Λ₁ Λ₂ h)) =
    φ1 (NormedSpace.exp (t • boxGenerator β J Λ₁))
  rw [← hs2, ← hs1]
  congr 1
  funext n
  simp only [Function.comp_apply, φ2, φ1, AddMonoidHom.coe_mk, ZeroHom.coe_mk, Matrix.smul_mulVec,
    Pi.smul_apply, smul_eq_mul]
  rw [hpow n a₁]

end MatrixExp

/-! ### Section 3: Finite-speed-of-propagation and existence of the infinite-volume quench -/

section FiniteSpeedAndQuench

private def osc {Λ : Finset (Site d)} (g : Pattern Λ → ℝ) (x : Λ) : ℝ :=
  Finset.univ.sup' Finset.univ_nonempty
    (fun a : Pattern Λ => |g a - g (Function.update a x (!(a x)))|)

private lemma osc_nonneg {Λ : Finset (Site d)} (g : Pattern Λ → ℝ) (x : Λ) : 0 ≤ osc g x := by
  let a₀ : Pattern Λ := fun _ => true
  exact (abs_nonneg _).trans (Finset.le_sup' (fun a : Pattern Λ =>
    |g a - g (Function.update a x (!(a x)))|) (Finset.mem_univ a₀))

private lemma abs_sub_le_osc_of_agree_ne {Λ : Finset (Site d)} (g : Pattern Λ → ℝ) (x : Λ)
    {a a' : Pattern Λ} (h : ∀ y : Λ, y ≠ x → a y = a' y) :
    |g a - g a'| ≤ osc g x := by
  by_cases hax : a x = a' x
  · have haa' : a = a' := by
      funext y
      by_cases hy : y = x
      · subst hy; exact hax
      · exact h y hy
    rw [haa', sub_self, abs_zero]
    exact osc_nonneg g x
  · have ha' : a' = Function.update a x (!(a x)) := by
      funext y
      by_cases hy : y = x
      · subst hy
        rw [Function.update_self]
        cases h1 : a y <;> cases h2 : a' y <;> simp_all
      · rw [Function.update_of_ne hy]
        exact (h y hy).symm
    rw [ha']
    exact Finset.le_sup' (fun u : Pattern Λ => |g u - g (Function.update u x (!(u x)))|)
      (Finset.mem_univ a)

private lemma osc_le_of_bound {Λ : Finset (Site d)} {g : Pattern Λ → ℝ} {M : ℝ}
    (hM : ∀ a, |g a| ≤ M) (x : Λ) : osc g x ≤ 2 * M := by
  conv_lhs => unfold osc
  refine Finset.sup'_le _ _ fun a _ => ?_
  calc
    |g a - g (Function.update a x (!(a x)))| ≤ |g a| + |g (Function.update a x (!(a x)))| :=
      abs_sub _ _
    _ ≤ M + M := add_le_add (hM a) (hM _)
    _ = 2 * M := by ring

private lemma osc_eq_zero_of_dependsOn {Λ B : Finset (Site d)} {f : Spins d → ℝ}
    (hf : DependsOn B f) {x : Λ} (hx : x.1 ∉ B) :
    osc (fun a : Pattern Λ => f (replace Λ a (fun _ => true))) x = 0 := by
  refine le_antisymm ?_ (osc_nonneg _ _)
  conv_lhs => unfold osc
  refine Finset.sup'_le _ _ fun a _ => ?_
  have heq : f (replace Λ a (fun _ => true)) =
      f (replace Λ (Function.update a x (!(a x))) (fun _ => true)) := by
    refine hf _ _ fun y hy => ?_
    have hyx : y ≠ x.1 := fun h => hx (h ▸ hy)
    by_cases hyΛ : y ∈ Λ
    · have hne : (⟨y, hyΛ⟩ : Λ) ≠ x := fun h => hyx (congr_arg Subtype.val h)
      simp [replace, hyΛ, Function.update_of_ne hne]
    · simp [replace, hyΛ]
  dsimp only
  rw [heq, sub_self, abs_zero]

private lemma abs_sub_le_sum_osc_finset {Λ : Finset (Site d)} (g : Pattern Λ → ℝ)
    (S : Finset Λ) :
    ∀ {a a' : Pattern Λ}, (∀ x : Λ, x ∉ S → a x = a' x) →
      |g a - g a'| ≤ ∑ x ∈ S, osc g x := by
  induction S using Finset.induction_on with
  | empty =>
    intro a a' h
    have heq : a = a' := funext fun x => h x (by simp)
    rw [heq, sub_self, abs_zero, Finset.sum_empty]
  | insert x s hxs ih =>
    intro a a' h
    let b : Pattern Λ := Function.update a x (a' x)
    have hab : ∀ y : Λ, y ≠ x → a y = b y := fun y hy => by simp [b, Function.update_of_ne hy]
    have hba' : ∀ y : Λ, y ∉ s → b y = a' y := by
      intro y hy
      by_cases hyx : y = x
      · subst hyx; simp [b]
      · simp only [b, Function.update_of_ne hyx]
        exact h y (by simp [hyx, hy])
    rw [Finset.sum_insert hxs]
    calc
      |g a - g a'| = |(g a - g b) + (g b - g a')| := by ring_nf
      _ ≤ |g a - g b| + |g b - g a'| := abs_add_le _ _
      _ ≤ osc g x + ∑ y ∈ s, osc g y :=
        add_le_add (abs_sub_le_osc_of_agree_ne g x hab) (ih hba')

private lemma abs_sub_le_sum_osc_outside {Λ₁ Λ₂ : Finset (Site d)} (g : Pattern Λ₂ → ℝ)
    {a a' : Pattern Λ₂} (hagree : ∀ x : Λ₂, x.1 ∈ Λ₁ → a x = a' x) :
    |g a - g a'| ≤ ∑ x : Λ₂, if x.1 ∉ Λ₁ then osc g x else 0 := by
  let S : Finset Λ₂ := Finset.univ.filter fun x : Λ₂ => x.1 ∉ Λ₁
  have h1 := abs_sub_le_sum_osc_finset g S (a := a) (a' := a') (fun x hx => by
    simp only [S, Finset.mem_filter, Finset.mem_univ, true_and, not_not] at hx
    exact hagree x hx)
  simpa [S, Finset.sum_filter] using h1

private lemma subGenerator_mulVec_eq {β : ℝ} {J : Couplings d}
    {Λ₁ Λ₂ : Finset (Site d)} (h : Λ₁ ⊆ Λ₂) (g : Pattern Λ₂ → ℝ) (a : Pattern Λ₂) :
    ((subGenerator β J Λ₁ Λ₂ h).mulVec g) a =
      ∑ x : Λ₁,
        ((siteProbability β J (replace Λ₂ a (fun _ => true)) x.1 true *
            g (Function.update a ⟨x.1, h x.2⟩ true) +
          siteProbability β J (replace Λ₂ a (fun _ => true)) x.1 false *
            g (Function.update a ⟨x.1, h x.2⟩ false)) - g a) := by
  change ∑ b : Pattern Λ₂, subGenerator β J Λ₁ Λ₂ h a b * g b = _
  simp only [subGenerator, sub_mul, Finset.sum_sub_distrib, ite_mul, zero_mul, Finset.sum_ite_eq,
    Finset.mem_univ, ↓reduceIte]
  simp_rw [Finset.sum_mul]
  rw [Finset.sum_comm]
  congr 1
  · refine Finset.sum_congr rfl fun x _ => ?_
    let x' : Λ₂ := ⟨x.1, h x.2⟩
    let aT : Pattern Λ₂ := Function.update a x' true
    let aF : Pattern Λ₂ := Function.update a x' false
    have hne : aT ≠ aF := by
      intro heq; have := congr_fun heq x'; simp [aT, aF] at this
    rw [Finset.sum_eq_add aT aF hne]
    · have h1 : aT x' = true := Function.update_self x' true a
      have h2 : aF x' = false := Function.update_self x' false a
      have h1' : Function.update a x' (aT x') = aT := by rw [h1]
      have h2' : Function.update a x' (aF x') = aF := by rw [h2]
      change (if Function.update a x' (aT x') = aT then
            siteProbability β J (replace Λ₂ a (fun _ => true)) x.1 (aT x') else 0) * g aT +
          (if Function.update a x' (aF x') = aF then
            siteProbability β J (replace Λ₂ a (fun _ => true)) x.1 (aF x') else 0) * g aF = _
      rw [ite_eq_left_iff.mpr (fun hn => absurd h1' hn),
        ite_eq_left_iff.mpr (fun hn => absurd h2' hn), h1, h2]
    · intro b _ ⟨hb1, hb2⟩
      have h0 : (if Function.update a x' (b x') = b then
          siteProbability β J (replace Λ₂ a (fun _ => true)) x.1 (b x') else 0) = 0 := by
        rw [ite_eq_right_iff]
        intro hupd
        cases hbx : b x' with
        | true => exact absurd (by rw [← hupd, hbx]) hb1
        | false => exact absurd (by rw [← hupd, hbx]) hb2
      change (if Function.update a x' (b x') = b then
          siteProbability β J (replace Λ₂ a (fun _ => true)) x.1 (b x') else 0) * g b = 0
      rw [h0, zero_mul]
    · intro hn; exact absurd (Finset.mem_univ _) hn
    · intro hn; exact absurd (Finset.mem_univ _) hn
  · simp [Finset.sum_const]

private lemma abs_siteUpdate_sub_le_osc {β : ℝ} {J : Couplings d} {Λ₂ : Finset (Site d)}
    (g : Pattern Λ₂ → ℝ) (a : Pattern Λ₂) (x : Λ₂) :
    |(siteProbability β J (replace Λ₂ a (fun _ => true)) x.1 true *
        g (Function.update a x true) +
      siteProbability β J (replace Λ₂ a (fun _ => true)) x.1 false *
        g (Function.update a x false)) - g a| ≤ osc g x := by
  let p := siteProbability β J (replace Λ₂ a (fun _ => true)) x.1 true
  let q := siteProbability β J (replace Λ₂ a (fun _ => true)) x.1 false
  have hpq : p + q = 1 := siteProbability_true_add_false β J _ x.1
  have hp0 : 0 ≤ p := siteProbability_nonneg β J _ x.1 true
  have hq0 : 0 ≤ q := siteProbability_nonneg β J _ x.1 false
  have hdiff : (p * g (Function.update a x true) + q * g (Function.update a x false)) - g a =
      p * (g (Function.update a x true) - g a) + q * (g (Function.update a x false) - g a) := by
    calc
      (p * g (Function.update a x true) + q * g (Function.update a x false)) - g a
          = p * g (Function.update a x true) + q * g (Function.update a x false) -
              (p + q) * g a := by rw [hpq, one_mul]
      _ = _ := by ring
  rw [hdiff]
  calc
    |p * (g (Function.update a x true) - g a) + q * (g (Function.update a x false) - g a)|
        ≤ |p * (g (Function.update a x true) - g a)| +
            |q * (g (Function.update a x false) - g a)| := abs_add_le _ _
    _ = p * |g (Function.update a x true) - g a| +
          q * |g (Function.update a x false) - g a| := by
      rw [abs_mul, abs_mul, abs_of_nonneg hp0, abs_of_nonneg hq0]
    _ ≤ p * osc g x + q * osc g x := by
      gcongr
      · exact abs_sub_le_osc_of_agree_ne g x fun y hy => by simp [Function.update_of_ne hy]
      · exact abs_sub_le_osc_of_agree_ne g x fun y hy => by simp [Function.update_of_ne hy]
    _ = osc g x := by rw [← add_mul, hpq, one_mul]

private lemma abs_subGenerator_diff_mulVec_le {β : ℝ} {J : Couplings d}
    {Λ₁ Λ₂ : Finset (Site d)} (h : Λ₁ ⊆ Λ₂) (g : Pattern Λ₂ → ℝ) (a : Pattern Λ₂) :
    |((boxGenerator β J Λ₂ - subGenerator β J Λ₁ Λ₂ h).mulVec g) a| ≤
      ∑ x : Λ₂, if x.1 ∉ Λ₁ then osc g x else 0 := by
  rw [Matrix.sub_mulVec, Pi.sub_apply, ← subGenerator_self, subGenerator_mulVec_eq,
    subGenerator_mulVec_eq]
  let term : Λ₂ → ℝ := fun x =>
    (siteProbability β J (replace Λ₂ a (fun _ => true)) x.1 true *
        g (Function.update a x true) +
      siteProbability β J (replace Λ₂ a (fun _ => true)) x.1 false *
        g (Function.update a x false)) - g a
  have hsum1 : (∑ x : Λ₁,
      ((siteProbability β J (replace Λ₂ a (fun _ => true)) x.1 true *
          g (Function.update a ⟨x.1, h x.2⟩ true) +
        siteProbability β J (replace Λ₂ a (fun _ => true)) x.1 false *
          g (Function.update a ⟨x.1, h x.2⟩ false)) - g a)) =
      ∑ x : Λ₂, if x.1 ∈ Λ₁ then term x else 0 := by
    rw [← Finset.sum_filter]
    refine Finset.sum_bij (fun (x : Λ₁) _ => (⟨x.1, h x.2⟩ : Λ₂))
      (fun x _ => Finset.mem_filter.mpr ⟨Finset.mem_univ _, x.2⟩) ?_ ?_ ?_
    · intro x1 _ x2 _ heq; exact Subtype.ext (congr_arg (Subtype.val : Λ₂ → Site d) heq)
    · intro y hy
      rw [Finset.mem_filter] at hy
      exact ⟨⟨y.1, hy.2⟩, Finset.mem_univ _, rfl⟩
    · intro _ _; rfl
  change |(∑ x : Λ₂, term x) - _| ≤ _
  rw [hsum1, ← Finset.sum_sub_distrib]
  have hsub : ∀ x : Λ₂, term x - (if x.1 ∈ Λ₁ then term x else 0) =
      if x.1 ∉ Λ₁ then term x else 0 := by
    intro x; by_cases hx : x.1 ∈ Λ₁ <;> simp [hx]
  simp_rw [hsub]
  calc
    |∑ x : Λ₂, if x.1 ∉ Λ₁ then term x else 0|
        ≤ ∑ x : Λ₂, |if x.1 ∉ Λ₁ then term x else 0| := Finset.abs_sum_le_sum_abs _ _
    _ ≤ ∑ x : Λ₂, if x.1 ∉ Λ₁ then osc g x else 0 := by
      refine Finset.sum_le_sum fun x _ => ?_
      by_cases hx : x.1 ∉ Λ₁
      · simp only [hx, ↓reduceIte]
        exact abs_siteUpdate_sub_le_osc g a x
      · simp [hx]

private def adjMatrix (Λ : Finset (Site d)) : Matrix Λ Λ ℝ :=
  fun x y => if IsNeighbor x.1 y.1 then 1 else 0

private lemma osc_one_add_smul_subGenerator_le {β : ℝ} {J : Couplings d}
    {Λ₁ Λ₂ : Finset (Site d)} (hsub : Λ₁ ⊆ Λ₂) {h : ℝ} (hh0 : 0 ≤ h)
    (hh1 : h * (Λ₁.card : ℝ) ≤ 1) (g : Pattern Λ₂ → ℝ) (x : Λ₂) :
    osc (((1 : Matrix (Pattern Λ₂) (Pattern Λ₂) ℝ) + h • subGenerator β J Λ₁ Λ₂ hsub).mulVec g) x ≤
      (((1 : Matrix Λ₂ Λ₂ ℝ) + h • adjMatrix Λ₂).mulVec (osc g)) x := by
  let T := ((1 : Matrix (Pattern Λ₂) (Pattern Λ₂) ℝ) + h • subGenerator β J Λ₁ Λ₂ hsub).mulVec g
  have hT_eq : ∀ a : Pattern Λ₂, T a = (1 - h * (Λ₁.card : ℝ)) * g a +
      h * ∑ y : Λ₁,
        (siteProbability β J (replace Λ₂ a (fun _ => true)) y.1 true *
            g (Function.update a ⟨y.1, hsub y.2⟩ true) +
          siteProbability β J (replace Λ₂ a (fun _ => true)) y.1 false *
            g (Function.update a ⟨y.1, hsub y.2⟩ false)) := by
    intro a
    simp only [T, Matrix.add_mulVec, Matrix.one_mulVec, Matrix.smul_mulVec, Pi.add_apply,
      Pi.smul_apply, smul_eq_mul, subGenerator_mulVec_eq, Finset.sum_sub_distrib,
      Finset.sum_const, Finset.card_univ, Fintype.card_coe, nsmul_eq_mul]
    ring
  conv_lhs => unfold osc
  refine Finset.sup'_le _ _ fun a _ => ?_
  let a' : Pattern Λ₂ := Function.update a x (!(a x))
  have hagree : ∀ w : Λ₂, w ≠ x → a w = a' w := fun w hw => by
    simp [a', Function.update_of_ne hw]
  have hsite_diff : ∀ y : Λ₁,
      |(siteProbability β J (replace Λ₂ a (fun _ => true)) y.1 true *
          g (Function.update a ⟨y.1, hsub y.2⟩ true) +
        siteProbability β J (replace Λ₂ a (fun _ => true)) y.1 false *
          g (Function.update a ⟨y.1, hsub y.2⟩ false)) -
       (siteProbability β J (replace Λ₂ a' (fun _ => true)) y.1 true *
          g (Function.update a' ⟨y.1, hsub y.2⟩ true) +
        siteProbability β J (replace Λ₂ a' (fun _ => true)) y.1 false *
          g (Function.update a' ⟨y.1, hsub y.2⟩ false))| ≤
        osc g x + (if IsNeighbor x.1 y.1 then osc g ⟨y.1, hsub y.2⟩ else 0) := by
    intro y
    let y' : Λ₂ := ⟨y.1, hsub y.2⟩
    let p := siteProbability β J (replace Λ₂ a (fun _ => true)) y.1 true
    let q := siteProbability β J (replace Λ₂ a (fun _ => true)) y.1 false
    let p' := siteProbability β J (replace Λ₂ a' (fun _ => true)) y.1 true
    let q' := siteProbability β J (replace Λ₂ a' (fun _ => true)) y.1 false
    have hp0 : 0 ≤ p := siteProbability_nonneg _ _ _ _ _
    have hq0 : 0 ≤ q := siteProbability_nonneg _ _ _ _ _
    have hpq : p + q = 1 := siteProbability_true_add_false _ _ _ _
    have hpq' : p' + q' = 1 := siteProbability_true_add_false _ _ _ _
    have hTdiff : |g (Function.update a y' true) - g (Function.update a' y' true)| ≤ osc g x :=
      abs_sub_le_osc_of_agree_ne g x fun w hw => by
        by_cases hwy : w = y'
        · subst hwy; simp
        · simp [Function.update_of_ne hwy, hagree w hw]
    have hFdiff : |g (Function.update a y' false) - g (Function.update a' y' false)| ≤ osc g x :=
      abs_sub_le_osc_of_agree_ne g x fun w hw => by
        by_cases hwy : w = y'
        · subst hwy; simp
        · simp [Function.update_of_ne hwy, hagree w hw]
    have hYdiff : |g (Function.update a' y' true) - g (Function.update a' y' false)| ≤ osc g y' :=
      abs_sub_le_osc_of_agree_ne g y' fun w hw => by simp [Function.update_of_ne hw]
    have halg : (p * g (Function.update a y' true) + q * g (Function.update a y' false)) -
        (p' * g (Function.update a' y' true) + q' * g (Function.update a' y' false)) =
        p * (g (Function.update a y' true) - g (Function.update a' y' true)) +
        q * (g (Function.update a y' false) - g (Function.update a' y' false)) +
        (p - p') * (g (Function.update a' y' true) - g (Function.update a' y' false)) := by
      have hq_eq : q = 1 - p := by linarith
      have hq'_eq : q' = 1 - p' := by linarith
      rw [hq_eq, hq'_eq]
      ring
    change |(p * g (Function.update a y' true) + q * g (Function.update a y' false)) -
        (p' * g (Function.update a' y' true) + q' * g (Function.update a' y' false))| ≤ _
    rw [halg]
    by_cases hnb : IsNeighbor x.1 y.1
    · rw [ite_eq_left_iff.mpr (fun hn => absurd hnb hn)]
      have hpp' : |p - p'| ≤ 1 := by
        rw [abs_le]
        have hp1 := siteProbability_le_one β J (replace Λ₂ a (fun _ => true)) y.1 true
        have hp'0 := siteProbability_nonneg β J (replace Λ₂ a' (fun _ => true)) y.1 true
        have hp'1 := siteProbability_le_one β J (replace Λ₂ a' (fun _ => true)) y.1 true
        constructor <;> linarith
      calc
        |p * (g (Function.update a y' true) - g (Function.update a' y' true)) +
          q * (g (Function.update a y' false) - g (Function.update a' y' false)) +
          (p - p') * (g (Function.update a' y' true) - g (Function.update a' y' false))|
        _ ≤ |p * (g (Function.update a y' true) - g (Function.update a' y' true))| +
              |q * (g (Function.update a y' false) - g (Function.update a' y' false))| +
              |(p - p') * (g (Function.update a' y' true) - g (Function.update a' y' false))| :=
          (abs_add_le _ _).trans (add_le_add_left (abs_add_le _ _) _)
        _ = p * |g (Function.update a y' true) - g (Function.update a' y' true)| +
            q * |g (Function.update a y' false) - g (Function.update a' y' false)| +
            |p - p'| * |g (Function.update a' y' true) - g (Function.update a' y' false)| := by
          rw [abs_mul, abs_mul, abs_mul, abs_of_nonneg hp0, abs_of_nonneg hq0]
        _ ≤ p * osc g x + q * osc g x + 1 * osc g y' := by
          gcongr
        _ = osc g x + osc g y' := by
          rw [← add_mul, hpq, one_mul, one_mul]
    · rw [ite_eq_right_iff.mpr (fun hyes => absurd hyes hnb), add_zero]
      have hpp' : p = p' := by
        refine siteProbability_congr_neighbors β J (fun w hw => ?_) true
        have hwx : w ≠ x.1 := by
          intro hEq
          rw [mem_neighborFinset, isNeighbor_symm] at hw
          exact hnb (hEq ▸ hw)
        by_cases hwΛ : w ∈ Λ₂
        · have hne : (⟨w, hwΛ⟩ : Λ₂) ≠ x := fun hc => hwx (congr_arg Subtype.val hc)
          simp [replace, hwΛ, hagree ⟨w, hwΛ⟩ hne]
        · simp [replace, hwΛ]
      rw [hpp', sub_self, zero_mul, add_zero]
      calc
        |p' * (g (Function.update a y' true) - g (Function.update a' y' true)) +
          q * (g (Function.update a y' false) - g (Function.update a' y' false))|
            ≤ |p' * (g (Function.update a y' true) - g (Function.update a' y' true))| +
              |q * (g (Function.update a y' false) - g (Function.update a' y' false))| :=
          abs_add_le _ _
        _ = p * |g (Function.update a y' true) - g (Function.update a' y' true)| +
            q * |g (Function.update a y' false) - g (Function.update a' y' false)| := by
          rw [← hpp', abs_mul, abs_mul, abs_of_nonneg hp0, abs_of_nonneg hq0]
        _ ≤ p * osc g x + q * osc g x := by gcongr
        _ = osc g x := by rw [← add_mul, hpq, one_mul]
  change |T a - T a'| ≤ _
  rw [hT_eq a, hT_eq a']
  have h1sub : 0 ≤ 1 - h * (Λ₁.card : ℝ) := by linarith
  have hre : ((1 - h * (Λ₁.card : ℝ)) * g a + h * ∑ y : Λ₁,
        (siteProbability β J (replace Λ₂ a (fun _ => true)) y.1 true *
            g (Function.update a ⟨y.1, hsub y.2⟩ true) +
          siteProbability β J (replace Λ₂ a (fun _ => true)) y.1 false *
            g (Function.update a ⟨y.1, hsub y.2⟩ false))) -
      ((1 - h * (Λ₁.card : ℝ)) * g a' + h * ∑ y : Λ₁,
        (siteProbability β J (replace Λ₂ a' (fun _ => true)) y.1 true *
            g (Function.update a' ⟨y.1, hsub y.2⟩ true) +
          siteProbability β J (replace Λ₂ a' (fun _ => true)) y.1 false *
            g (Function.update a' ⟨y.1, hsub y.2⟩ false))) =
      (1 - h * (Λ₁.card : ℝ)) * (g a - g a') +
        h * ∑ y : Λ₁,
          ((siteProbability β J (replace Λ₂ a (fun _ => true)) y.1 true *
              g (Function.update a ⟨y.1, hsub y.2⟩ true) +
            siteProbability β J (replace Λ₂ a (fun _ => true)) y.1 false *
              g (Function.update a ⟨y.1, hsub y.2⟩ false)) -
           (siteProbability β J (replace Λ₂ a' (fun _ => true)) y.1 true *
              g (Function.update a' ⟨y.1, hsub y.2⟩ true) +
            siteProbability β J (replace Λ₂ a' (fun _ => true)) y.1 false *
              g (Function.update a' ⟨y.1, hsub y.2⟩ false))) := by
    rw [Finset.sum_sub_distrib]; ring
  rw [hre]
  calc
    |(1 - h * (Λ₁.card : ℝ)) * (g a - g a') +
      h * ∑ y : Λ₁,
        ((siteProbability β J (replace Λ₂ a (fun _ => true)) y.1 true *
            g (Function.update a ⟨y.1, hsub y.2⟩ true) +
          siteProbability β J (replace Λ₂ a (fun _ => true)) y.1 false *
            g (Function.update a ⟨y.1, hsub y.2⟩ false)) -
         (siteProbability β J (replace Λ₂ a' (fun _ => true)) y.1 true *
            g (Function.update a' ⟨y.1, hsub y.2⟩ true) +
          siteProbability β J (replace Λ₂ a' (fun _ => true)) y.1 false *
            g (Function.update a' ⟨y.1, hsub y.2⟩ false)))|
        ≤ |(1 - h * (Λ₁.card : ℝ)) * (g a - g a')| +
            |h * ∑ y : Λ₁,
              ((siteProbability β J (replace Λ₂ a (fun _ => true)) y.1 true *
                  g (Function.update a ⟨y.1, hsub y.2⟩ true) +
                siteProbability β J (replace Λ₂ a (fun _ => true)) y.1 false *
                  g (Function.update a ⟨y.1, hsub y.2⟩ false)) -
               (siteProbability β J (replace Λ₂ a' (fun _ => true)) y.1 true *
                  g (Function.update a' ⟨y.1, hsub y.2⟩ true) +
                siteProbability β J (replace Λ₂ a' (fun _ => true)) y.1 false *
                  g (Function.update a' ⟨y.1, hsub y.2⟩ false)))| := abs_add_le _ _
    _ = (1 - h * (Λ₁.card : ℝ)) * |g a - g a'| +
          h * |∑ y : Λ₁,
            ((siteProbability β J (replace Λ₂ a (fun _ => true)) y.1 true *
                g (Function.update a ⟨y.1, hsub y.2⟩ true) +
              siteProbability β J (replace Λ₂ a (fun _ => true)) y.1 false *
                g (Function.update a ⟨y.1, hsub y.2⟩ false)) -
             (siteProbability β J (replace Λ₂ a' (fun _ => true)) y.1 true *
                g (Function.update a' ⟨y.1, hsub y.2⟩ true) +
              siteProbability β J (replace Λ₂ a' (fun _ => true)) y.1 false *
                g (Function.update a' ⟨y.1, hsub y.2⟩ false)))| := by
      rw [abs_mul, abs_mul, abs_of_nonneg h1sub, abs_of_nonneg hh0]
    _ ≤ (1 - h * (Λ₁.card : ℝ)) * osc g x +
          h * ∑ y : Λ₁, (osc g x + if IsNeighbor x.1 y.1 then osc g ⟨y.1, hsub y.2⟩ else 0) := by
      gcongr
      · exact abs_sub_le_osc_of_agree_ne g x hagree
      · exact (Finset.abs_sum_le_sum_abs _ _).trans (Finset.sum_le_sum fun y _ => hsite_diff y)
    _ = osc g x + h * ∑ y : Λ₁, if IsNeighbor x.1 y.1 then osc g ⟨y.1, hsub y.2⟩ else 0 := by
      rw [Finset.sum_add_distrib, Finset.sum_const, Finset.card_univ, Fintype.card_coe,
        nsmul_eq_mul]
      ring
    _ ≤ osc g x + h * ∑ y : Λ₂, if IsNeighbor x.1 y.1 then osc g y else 0 := by
      gcongr
      have hinj : (∑ y : Λ₁, if IsNeighbor x.1 y.1 then osc g ⟨y.1, hsub y.2⟩ else 0) =
          ∑ y ∈ Finset.univ.filter (fun y : Λ₂ => y.1 ∈ Λ₁),
            if IsNeighbor x.1 y.1 then osc g y else 0 := by
        refine Finset.sum_bij (fun (y : Λ₁) _ => (⟨y.1, hsub y.2⟩ : Λ₂))
          (fun y _ => Finset.mem_filter.mpr ⟨Finset.mem_univ _, y.2⟩) ?_ ?_ ?_
        · intro y1 _ y2 _ heq; exact Subtype.ext (congr_arg (Subtype.val : Λ₂ → Site d) heq)
        · intro y hy; rw [Finset.mem_filter] at hy; exact ⟨⟨y.1, hy.2⟩, Finset.mem_univ _, rfl⟩
        · intro _ _; rfl
      rw [hinj]
      refine Finset.sum_le_univ_sum_of_nonneg fun y => ?_
      split_ifs
      · exact osc_nonneg g y
      · exact le_rfl
    _ = (((1 : Matrix Λ₂ Λ₂ ℝ) + h • adjMatrix Λ₂).mulVec (osc g)) x := by
      rw [Matrix.add_mulVec, Matrix.one_mulVec, Matrix.smul_mulVec]
      simp [Matrix.mulVec, dotProduct, adjMatrix]

private lemma osc_pow_one_add_smul_subGenerator_le {β : ℝ} {J : Couplings d}
    {Λ₁ Λ₂ : Finset (Site d)} (hsub : Λ₁ ⊆ Λ₂) {h : ℝ} (hh0 : 0 ≤ h)
    (hh1 : h * (Λ₁.card : ℝ) ≤ 1) (g : Pattern Λ₂ → ℝ) (k : ℕ) :
    ∀ x : Λ₂,
      osc ((((1 : Matrix (Pattern Λ₂) (Pattern Λ₂) ℝ) +
          h • subGenerator β J Λ₁ Λ₂ hsub) ^ k).mulVec g) x ≤
        ((((1 : Matrix Λ₂ Λ₂ ℝ) + h • adjMatrix Λ₂) ^ k).mulVec (osc g)) x := by
  induction k with
  | zero =>
    intro x
    simp [Matrix.one_mulVec]
  | succ k ih =>
    intro x
    rw [pow_succ', pow_succ', ← Matrix.mulVec_mulVec, ← Matrix.mulVec_mulVec]
    calc
      osc (((1 + h • subGenerator β J Λ₁ Λ₂ hsub).mulVec
            (((1 + h • subGenerator β J Λ₁ Λ₂ hsub) ^ k).mulVec g))) x
          ≤ ((1 + h • adjMatrix Λ₂).mulVec
              (osc (((1 + h • subGenerator β J Λ₁ Λ₂ hsub) ^ k).mulVec g))) x :=
        osc_one_add_smul_subGenerator_le hsub hh0 hh1 _ x
      _ ≤ ((1 + h • adjMatrix Λ₂).mulVec
              ((((1 + h • adjMatrix Λ₂) ^ k).mulVec (osc g)))) x := by
        simp only [Matrix.mulVec, dotProduct]
        refine Finset.sum_le_sum fun y _ => ?_
        refine mul_le_mul_of_nonneg_left (ih y) ?_
        simp only [Matrix.add_apply, Matrix.one_apply, Matrix.smul_apply, smul_eq_mul, adjMatrix]
        split_ifs <;> linarith

private lemma continuous_finset_sup' {α β : Type*} [TopologicalSpace α]
    (s : Finset β) (hs : s.Nonempty) (f : β → α → ℝ) (hf : ∀ b ∈ s, Continuous (f b)) :
    Continuous (fun a => s.sup' hs (fun b => f b a)) := by
  induction s using Finset.cons_induction with
  | empty => exact absurd hs Finset.not_nonempty_empty
  | cons b s hbs ih =>
    by_cases hs' : s.Nonempty
    · have heq : (fun a => (Finset.cons b s hbs).sup' hs (fun c => f c a)) =
          fun a => max (f b a) (s.sup' hs' (fun c => f c a)) := by
        funext a
        exact Finset.sup'_cons hs' (fun c => f c a)
      rw [heq]
      exact (hf b (Finset.mem_cons_self b s)).max
        (ih hs' (fun c hc => hf c (Finset.mem_cons_of_mem hc)))
    · rw [Finset.not_nonempty_iff_eq_empty] at hs'
      subst hs'
      simpa using hf b (Finset.mem_cons_self b ∅)

private lemma continuous_osc_mulVec {Λ : Finset (Site d)} (g : Pattern Λ → ℝ) (x : Λ) :
    Continuous (fun M : Matrix (Pattern Λ) (Pattern Λ) ℝ => osc (M.mulVec g) x) := by
  unfold osc
  refine continuous_finset_sup' Finset.univ Finset.univ_nonempty
    (fun a (M : Matrix (Pattern Λ) (Pattern Λ) ℝ) =>
      |(M.mulVec g) a - (M.mulVec g) (Function.update a x (!(a x)))|) fun a _ => ?_
  have hrow : ∀ u : Pattern Λ,
      Continuous (fun M : Matrix (Pattern Λ) (Pattern Λ) ℝ => (M.mulVec g) u) := fun u => by
    change Continuous (fun M : Matrix (Pattern Λ) (Pattern Λ) ℝ => ∑ b : Pattern Λ, M u b * g b)
    exact continuous_finsetSum _ fun b _ =>
      ((continuous_apply b).comp (continuous_apply u) :
        Continuous (fun M : Matrix (Pattern Λ) (Pattern Λ) ℝ => M u b)).mul continuous_const
  exact ((hrow a).sub (hrow _)).abs

private lemma osc_exp_subGenerator_le {β : ℝ} {J : Couplings d}
    {Λ₁ Λ₂ : Finset (Site d)} (hsub : Λ₁ ⊆ Λ₂) {t : ℝ} (ht : 0 ≤ t)
    (g : Pattern Λ₂ → ℝ) (x : Λ₂) :
    osc ((NormedSpace.exp (t • subGenerator β J Λ₁ Λ₂ hsub)).mulVec g) x ≤
      ((NormedSpace.exp (t • adjMatrix Λ₂)).mulVec (osc g)) x := by
  have hlim1 : Tendsto (fun N : ℕ =>
      osc (((1 + (t / (N : ℝ)) • subGenerator β J Λ₁ Λ₂ hsub) ^ N).mulVec g) x)
      atTop (𝓝 (osc ((NormedSpace.exp (t • subGenerator β J Λ₁ Λ₂ hsub)).mulVec g) x)) :=
    ((continuous_osc_mulVec g x).tendsto _).comp
      (matrix_tendsto_one_add_div_pow_exp (subGenerator β J Λ₁ Λ₂ hsub) t)
  have hcont2 : Continuous (fun M : Matrix Λ₂ Λ₂ ℝ => (M.mulVec (osc g)) x) := by
    change Continuous (fun M : Matrix Λ₂ Λ₂ ℝ => ∑ y : Λ₂, M x y * osc g y)
    exact continuous_finsetSum _ fun y _ =>
      ((continuous_apply y).comp (continuous_apply x) :
        Continuous (fun M : Matrix Λ₂ Λ₂ ℝ => M x y)).mul continuous_const
  have hlim2 : Tendsto (fun N : ℕ =>
      (((1 + (t / (N : ℝ)) • adjMatrix Λ₂) ^ N).mulVec (osc g)) x)
      atTop (𝓝 (((NormedSpace.exp (t • adjMatrix Λ₂)).mulVec (osc g)) x)) :=
    (hcont2.tendsto _).comp (matrix_tendsto_one_add_div_pow_exp (adjMatrix Λ₂) t)
  refine le_of_tendsto_of_tendsto hlim1 hlim2 ?_
  filter_upwards [eventually_ge_atTop (Nat.ceil (t * (Λ₁.card : ℝ)) + 1)] with N hN
  have hNpos : (0 : ℝ) < (N : ℝ) := Nat.cast_pos.mpr (by omega)
  have hh0 : 0 ≤ t / (N : ℝ) := div_nonneg ht hNpos.le
  have hh1 : (t / (N : ℝ)) * (Λ₁.card : ℝ) ≤ 1 := by
    rw [div_mul_eq_mul_div, div_le_one hNpos]
    calc
      t * (Λ₁.card : ℝ) ≤ (Nat.ceil (t * (Λ₁.card : ℝ)) : ℝ) := Nat.le_ceil _
      _ ≤ (Nat.ceil (t * (Λ₁.card : ℝ)) + 1 : ℕ) := by exact_mod_cast Nat.le_succ _
      _ ≤ (N : ℝ) := by exact_mod_cast hN
  exact osc_pow_one_add_smul_subGenerator_le hsub hh0 hh1 g N x

private lemma adjMatrix_nonneg (Λ : Finset (Site d)) (x y : Λ) : 0 ≤ adjMatrix Λ x y := by
  unfold adjMatrix
  split_ifs <;> norm_num

private lemma adjMatrix_pow_nonneg (Λ : Finset (Site d)) (m : ℕ) (x y : Λ) :
    0 ≤ (adjMatrix Λ ^ m) x y := by
  induction m generalizing x with
  | zero =>
    by_cases h : x = y <;> simp [h]
  | succ m ih =>
    rw [pow_succ', Matrix.mul_apply]
    exact Finset.sum_nonneg fun z _ => mul_nonneg (adjMatrix_nonneg Λ x z) (ih z)

private lemma adjMatrix_pow_eq_zero_of_lt_l1Dist (Λ : Finset (Site d)) (m : ℕ) :
    ∀ x y : Λ, m < l1Dist x.1 y.1 → (adjMatrix Λ ^ m) x y = 0 := by
  induction m with
  | zero =>
    intro x y h
    have hne : x ≠ y := by
      intro heq
      subst heq
      simp [l1Dist_self] at h
    simp [Matrix.one_apply, hne]
  | succ m ih =>
    intro x y h
    rw [pow_succ', Matrix.mul_apply]
    refine Finset.sum_eq_zero fun z _ => ?_
    by_cases hnb : IsNeighbor x.1 z.1
    · have hd : l1Dist x.1 z.1 = 1 := l1Dist_eq_one_of_isNeighbor hnb
      have htri := l1Dist_triangle x.1 z.1 y.1
      have hlt : m < l1Dist z.1 y.1 := by omega
      rw [ih z y hlt, mul_zero]
    · simp [adjMatrix, hnb]

private lemma sum_adjMatrix_col_le (Λ : Finset (Site d)) (z : Λ) :
    ∑ x : Λ, adjMatrix Λ x z ≤ (2 * d : ℝ) := by
  have hle : (∑ x : Λ, adjMatrix Λ x z) ≤
      ((Finset.univ.filter (fun x : Λ => IsNeighbor x.1 z.1)).card : ℝ) := by
    simp [adjMatrix, Finset.sum_boole]
  calc
    ∑ x : Λ, adjMatrix Λ x z
        ≤ ((Finset.univ.filter (fun x : Λ => IsNeighbor x.1 z.1)).card : ℝ) := hle
    _ ≤ ((neighborFinset z.1).card : ℝ) := by
      exact_mod_cast Finset.card_le_card_of_injOn (fun x : Λ => x.1)
        (fun x hx => by
          simp only [Finset.mem_coe, Finset.mem_filter] at hx
          change x.1 ∈ neighborFinset z.1
          rw [mem_neighborFinset, isNeighbor_symm]
          exact hx.2)
        (fun x1 _ x2 _ heq => Subtype.ext heq)
    _ ≤ (2 * d : ℝ) := by exact_mod_cast card_neighborFinset_le z.1

private lemma sum_adjMatrix_pow_col_le (Λ : Finset (Site d)) (m : ℕ) :
    ∀ z : Λ, ∑ x : Λ, (adjMatrix Λ ^ m) x z ≤ (2 * d : ℝ) ^ m := by
  induction m with
  | zero =>
    intro z
    simp [Matrix.one_apply]
  | succ m ih =>
    intro z
    rw [pow_succ]
    simp_rw [Matrix.mul_apply]
    calc
      ∑ x : Λ, ∑ y : Λ, (adjMatrix Λ ^ m) x y * adjMatrix Λ y z
          = ∑ y : Λ, (∑ x : Λ, (adjMatrix Λ ^ m) x y) * adjMatrix Λ y z := by
        rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun y _ => (Finset.sum_mul _ _ _).symm
      _ ≤ ∑ y : Λ, (2 * d : ℝ) ^ m * adjMatrix Λ y z := by
        refine Finset.sum_le_sum fun y _ =>
          mul_le_mul_of_nonneg_right (ih y) (adjMatrix_nonneg Λ y z)
      _ = (2 * d : ℝ) ^ m * ∑ y : Λ, adjMatrix Λ y z := (Finset.mul_sum _ _ _).symm
      _ ≤ (2 * d : ℝ) ^ m * (2 * d : ℝ) :=
        mul_le_mul_of_nonneg_left (sum_adjMatrix_col_le Λ z) (by positivity)
      _ = (2 * d : ℝ) ^ (m + 1) := by rw [pow_succ]

private def fspTail (d : ℕ) (t : ℝ) (R : ℕ) : ℝ :=
  (2 * d * t) ^ (R + 1) / ((R + 1).factorial : ℝ) * Real.exp (2 * d * t)

private lemma fspTail_nonneg (d : ℕ) {t : ℝ} (ht : 0 ≤ t) (R : ℕ) : 0 ≤ fspTail d t R := by
  unfold fspTail
  positivity

private lemma fspTail_mono_time (d : ℕ) {s t : ℝ} (hs : 0 ≤ s) (hst : s ≤ t) (R : ℕ) :
    fspTail d s R ≤ fspTail d t R := by
  unfold fspTail
  have ht : 0 ≤ t := hs.trans hst
  have h1 : 0 ≤ 2 * (d : ℝ) * s := by positivity
  have h2 : 0 ≤ (2 * (d : ℝ) * t) ^ (R + 1) / ((R + 1).factorial : ℝ) := by positivity
  gcongr

private lemma tendsto_fspTail (d : ℕ) (t : ℝ) :
    Tendsto (fun R : ℕ => fspTail d t R) atTop (𝓝 0) := by
  unfold fspTail
  have h1 : Tendsto (fun R : ℕ => (2 * d * t) ^ R / (R.factorial : ℝ)) atTop (𝓝 0) :=
    FloorSemiring.tendsto_pow_div_factorial_atTop (2 * d * t)
  have h2 := (h1.comp (tendsto_add_atTop_nat 1)).mul_const (Real.exp (2 * d * t))
  simpa using h2

private lemma tsum_pow_div_factorial_tail_le {u : ℝ} (hu : 0 ≤ u) (R : ℕ) :
    ∑' j : ℕ, u ^ (R + 1 + j) / ((R + 1 + j).factorial : ℝ) ≤
      u ^ (R + 1) / ((R + 1).factorial : ℝ) * Real.exp u := by
  have hfac : ∀ j : ℕ, ((R + 1).factorial : ℝ) * (j.factorial : ℝ) ≤
      ((R + 1 + j).factorial : ℝ) := by
    intro j
    have hnat : (R + 1).factorial * j.factorial ≤ (R + 1 + j).factorial := by
      have hch := Nat.choose_mul_factorial_mul_factorial (Nat.le_add_right (R + 1) j)
      have hpos : 1 ≤ (R + 1 + j).choose (R + 1) := Nat.choose_pos (Nat.le_add_right (R + 1) j)
      have hsub : R + 1 + j - (R + 1) = j := Nat.add_sub_cancel_left (R + 1) j
      rw [hsub] at hch
      calc
        (R + 1).factorial * j.factorial = 1 * ((R + 1).factorial * j.factorial) := (one_mul _).symm
        _ ≤ (R + 1 + j).choose (R + 1) * ((R + 1).factorial * j.factorial) :=
          Nat.mul_le_mul_right _ hpos
        _ = (R + 1 + j).choose (R + 1) * (R + 1).factorial * j.factorial := by ring
        _ = (R + 1 + j).factorial := hch
    exact_mod_cast hnat
  have hterm : ∀ j : ℕ, u ^ (R + 1 + j) / ((R + 1 + j).factorial : ℝ) ≤
      (u ^ (R + 1) / ((R + 1).factorial : ℝ)) * (u ^ j / (j.factorial : ℝ)) := by
    intro j
    rw [pow_add, div_mul_div_comm]
    exact div_le_div_of_nonneg_left (by positivity) (by positivity) (hfac j)
  have hsum_rhs : Summable (fun j : ℕ =>
      (u ^ (R + 1) / ((R + 1).factorial : ℝ)) * (u ^ j / (j.factorial : ℝ))) :=
    (Real.summable_pow_div_factorial u).mul_left _
  have hsum_lhs : Summable (fun j : ℕ => u ^ (R + 1 + j) / ((R + 1 + j).factorial : ℝ)) :=
    Summable.of_nonneg_of_le (fun _ => by positivity) hterm hsum_rhs
  calc
    ∑' j : ℕ, u ^ (R + 1 + j) / ((R + 1 + j).factorial : ℝ)
        ≤ ∑' j : ℕ, (u ^ (R + 1) / ((R + 1).factorial : ℝ)) * (u ^ j / (j.factorial : ℝ)) :=
      hsum_lhs.tsum_le_tsum hterm hsum_rhs
    _ = u ^ (R + 1) / ((R + 1).factorial : ℝ) * Real.exp u := by
      rw [tsum_mul_left, Real.exp_eq_exp_ℝ, NormedSpace.exp_eq_tsum_div]

set_option backward.isDefEq.respectTransparency false in
private lemma sum_osc_exp_subGenerator_outside_le {β : ℝ} {J : Couplings d}
    {Λ₁ Λ₂ B : Finset (Site d)} (hsub : Λ₁ ⊆ Λ₂) {s : ℝ} (hs : 0 ≤ s) {R : ℕ}
    (hdist : ∀ y : Λ₂, y.1 ∉ Λ₁ → ∀ z ∈ B, R < l1Dist y.1 z)
    {g : Pattern Λ₂ → ℝ} (hsupp : ∀ z : Λ₂, z.1 ∉ B → osc g z = 0) :
    ∑ y : Λ₂, (if y.1 ∉ Λ₁ then
        osc ((NormedSpace.exp (s • subGenerator β J Λ₁ Λ₂ hsub)).mulVec g) y else 0) ≤
      (∑ z : Λ₂, if z.1 ∈ B then osc g z else 0) * fspTail d s R := by
  open scoped Matrix.Norms.Operator in
  have hstep1 : ∑ y : Λ₂, (if y.1 ∉ Λ₁ then
        osc ((NormedSpace.exp (s • subGenerator β J Λ₁ Λ₂ hsub)).mulVec g) y else 0) ≤
      ∑ y : Λ₂, (if y.1 ∉ Λ₁ then
        ((NormedSpace.exp (s • adjMatrix Λ₂)).mulVec (osc g)) y else 0) := by
    refine Finset.sum_le_sum fun y _ => ?_
    by_cases hy : y.1 ∉ Λ₁
    · simp only [hy, ↓reduceIte]
      exact osc_exp_subGenerator_le hsub hs g y
    · simp [hy]
  refine hstep1.trans ?_
  have hsum_exp : HasSum (fun n : ℕ => (n.factorial : ℝ)⁻¹ • (s • adjMatrix Λ₂) ^ n)
      (NormedSpace.exp (s • adjMatrix Λ₂)) := by
    rw [NormedSpace.exp_eq_tsum (𝕂 := ℝ)]
    exact (NormedSpace.expSeries_summable' (s • adjMatrix Λ₂)).hasSum
  let ψ : Matrix Λ₂ Λ₂ ℝ →+ ℝ :=
    ⟨⟨fun M => ∑ y : Λ₂, if y.1 ∉ Λ₁ then (M.mulVec (osc g)) y else 0, by
      simp [Matrix.zero_mulVec]⟩,
      fun M N => by
        simp only [Matrix.add_mulVec, Pi.add_apply, ← Finset.sum_add_distrib]
        refine Finset.sum_congr rfl fun y _ => by split_ifs <;> ring⟩
  have hψ_cont : Continuous ψ := by
    change Continuous (fun M : Matrix Λ₂ Λ₂ ℝ =>
      ∑ y : Λ₂, if y.1 ∉ Λ₁ then ∑ z : Λ₂, M y z * osc g z else 0)
    refine continuous_finsetSum _ fun y _ => ?_
    by_cases hy : y.1 ∉ Λ₁
    · simp only [hy, ↓reduceIte]
      refine continuous_finsetSum _ fun z _ => ?_
      exact ((continuous_apply z).comp (continuous_apply y) :
        Continuous (fun M : Matrix Λ₂ Λ₂ ℝ => M y z)).mul continuous_const
    · simp only [hy, ↓reduceIte]
      exact continuous_const
  have hhasSum := hsum_exp.map ψ hψ_cont
  have hterm_eq : ∀ n : ℕ, ψ ((n.factorial : ℝ)⁻¹ • (s • adjMatrix Λ₂) ^ n) =
      (s ^ n / (n.factorial : ℝ)) *
        ∑ z : Λ₂, (if z.1 ∈ B then osc g z else 0) *
          ∑ y : Λ₂, if y.1 ∉ Λ₁ then (adjMatrix Λ₂ ^ n) y z else 0 := by
    intro n
    simp only [ψ, AddMonoidHom.coe_mk, ZeroHom.coe_mk, smul_pow, smul_smul, Matrix.smul_mulVec]
    simp only [Pi.smul_apply, smul_eq_mul, Matrix.mulVec, dotProduct]
    have hpull : ∀ y : Λ₂,
        (if y.1 ∉ Λ₁ then ((n.factorial : ℝ)⁻¹ * s ^ n) *
            ∑ z : Λ₂, (adjMatrix Λ₂ ^ n) y z * osc g z else 0) =
        (s ^ n / (n.factorial : ℝ)) *
          ∑ z : Λ₂, (if y.1 ∉ Λ₁ then (adjMatrix Λ₂ ^ n) y z else 0) *
            (if z.1 ∈ B then osc g z else 0) := by
      intro y
      by_cases hy : y.1 ∉ Λ₁
      · rw [ite_eq_left_iff.mpr (fun hn => absurd hy hn), div_eq_inv_mul]
        congr 1
        refine Finset.sum_congr rfl fun z _ => ?_
        rw [ite_eq_left_iff.mpr (fun hn => absurd hy hn)]
        by_cases hz : z.1 ∈ B
        · simp [hz]
        · simp [hz, hsupp z hz]
      · simp [hy]
    simp_rw [hpull, ← Finset.mul_sum]
    congr 1
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun z _ => ?_
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun y _ => mul_comm _ _
  have hzero_le : ∀ n : ℕ, n ≤ R → ψ ((n.factorial : ℝ)⁻¹ • (s • adjMatrix Λ₂) ^ n) = 0 := by
    intro n hn
    rw [hterm_eq]
    suffices hsum0 : ∑ z : Λ₂, (if z.1 ∈ B then osc g z else 0) *
        ∑ y : Λ₂, (if y.1 ∉ Λ₁ then (adjMatrix Λ₂ ^ n) y z else 0) = 0 by
      rw [hsum0, mul_zero]
    refine Finset.sum_eq_zero fun z _ => ?_
    by_cases hz : z.1 ∈ B
    · simp only [hz, ↓reduceIte]
      suffices hinner : ∑ y : Λ₂, (if y.1 ∉ Λ₁ then (adjMatrix Λ₂ ^ n) y z else 0) = 0 by
        rw [hinner, mul_zero]
      refine Finset.sum_eq_zero fun y _ => ?_
      by_cases hy : y.1 ∉ Λ₁
      · simp only [hy, ↓reduceIte]
        exact adjMatrix_pow_eq_zero_of_lt_l1Dist Λ₂ n y z (lt_of_le_of_lt hn (hdist y hy z.1 hz))
      · simp [hy]
    · simp [hz]
  have hterm_le : ∀ n : ℕ, ψ ((n.factorial : ℝ)⁻¹ • (s • adjMatrix Λ₂) ^ n) ≤
      (∑ z : Λ₂, if z.1 ∈ B then osc g z else 0) * ((2 * d * s) ^ n / (n.factorial : ℝ)) := by
    intro n
    rw [hterm_eq]
    have hinner : ∀ z : Λ₂, ∑ y : Λ₂, (if y.1 ∉ Λ₁ then (adjMatrix Λ₂ ^ n) y z else 0) ≤
        (2 * d : ℝ) ^ n := by
      intro z
      calc
        ∑ y : Λ₂, (if y.1 ∉ Λ₁ then (adjMatrix Λ₂ ^ n) y z else 0)
            ≤ ∑ y : Λ₂, (adjMatrix Λ₂ ^ n) y z := by
          refine Finset.sum_le_sum fun y _ => ?_
          by_cases hy : y.1 ∉ Λ₁
          · simp [hy]
          · simp only [hy, ↓reduceIte]
            exact adjMatrix_pow_nonneg Λ₂ n y z
        _ ≤ (2 * d : ℝ) ^ n := sum_adjMatrix_pow_col_le Λ₂ n z
    have hsum_le : ∑ z : Λ₂, (if z.1 ∈ B then osc g z else 0) *
        ∑ y : Λ₂, (if y.1 ∉ Λ₁ then (adjMatrix Λ₂ ^ n) y z else 0) ≤
        (∑ z : Λ₂, if z.1 ∈ B then osc g z else 0) * (2 * d : ℝ) ^ n := by
      rw [Finset.sum_mul]
      refine Finset.sum_le_sum fun z _ => ?_
      refine mul_le_mul_of_nonneg_left (hinner z) ?_
      split_ifs
      · exact osc_nonneg g z
      · exact le_rfl
    calc
      (s ^ n / (n.factorial : ℝ)) *
          ∑ z : Λ₂, (if z.1 ∈ B then osc g z else 0) *
            ∑ y : Λ₂, (if y.1 ∉ Λ₁ then (adjMatrix Λ₂ ^ n) y z else 0)
          ≤ (s ^ n / (n.factorial : ℝ)) *
              ((∑ z : Λ₂, if z.1 ∈ B then osc g z else 0) * (2 * d : ℝ) ^ n) :=
        mul_le_mul_of_nonneg_left hsum_le (by positivity)
      _ = (∑ z : Λ₂, if z.1 ∈ B then osc g z else 0) * ((2 * d * s) ^ n / (n.factorial : ℝ)) := by
        rw [mul_pow]; ring
  have hshift : HasSum (fun j : ℕ => ψ (((R + 1 + j).factorial : ℝ)⁻¹ •
      (s • adjMatrix Λ₂) ^ (R + 1 + j))) (ψ (NormedSpace.exp (s • adjMatrix Λ₂))) := by
    have hinit : ∑ i ∈ Finset.range (R + 1), ψ ((i.factorial : ℝ)⁻¹ • (s • adjMatrix Λ₂) ^ i) = 0 :=
      Finset.sum_eq_zero fun i hi => hzero_le i (Nat.lt_succ_iff.mp (Finset.mem_range.mp hi))
    have h2 := (hasSum_nat_add_iff' (R + 1)).mpr hhasSum
    simpa [hinit, add_comm] using h2
  have hS_nn : 0 ≤ ∑ z : Λ₂, if z.1 ∈ B then osc g z else 0 :=
    Finset.sum_nonneg fun z _ => by split_ifs <;> [exact osc_nonneg g z; exact le_rfl]
  have hrhs_sum : Summable (fun j : ℕ =>
      (∑ z : Λ₂, if z.1 ∈ B then osc g z else 0) *
        ((2 * d * s) ^ (R + 1 + j) / ((R + 1 + j).factorial : ℝ))) :=
    ((Real.summable_pow_div_factorial (2 * d * s)).comp_injective
      (fun _ _ h => Nat.add_left_cancel h)).mul_left _
  change ψ (NormedSpace.exp (s • adjMatrix Λ₂)) ≤ _
  rw [← hshift.tsum_eq]
  calc
    ∑' j : ℕ, ψ (((R + 1 + j).factorial : ℝ)⁻¹ • (s • adjMatrix Λ₂) ^ (R + 1 + j))
        ≤ ∑' j : ℕ, (∑ z : Λ₂, if z.1 ∈ B then osc g z else 0) *
            ((2 * d * s) ^ (R + 1 + j) / ((R + 1 + j).factorial : ℝ)) :=
      hshift.summable.tsum_le_tsum (fun j => hterm_le (R + 1 + j)) hrhs_sum
    _ = (∑ z : Λ₂, if z.1 ∈ B then osc g z else 0) *
          ∑' j : ℕ, (2 * d * s) ^ (R + 1 + j) / ((R + 1 + j).factorial : ℝ) := tsum_mul_left
    _ ≤ (∑ z : Λ₂, if z.1 ∈ B then osc g z else 0) * fspTail d s R :=
      mul_le_mul_of_nonneg_left (tsum_pow_div_factorial_tail_le (by positivity) R) hS_nn

private def regionExpectation (β : ℝ) (J : Couplings d) (t : ℝ≥0) (Λ : Finset (Site d))
    (f : Spins d → ℝ) : ℝ :=
  (∑ initial : Pattern Λ, ∑ final : Pattern Λ,
    NormedSpace.exp ((t : ℝ) • boxGenerator β J Λ) initial final *
      f (replace Λ final (fun _ => true))) / (Fintype.card (Pattern Λ) : ℝ)

private lemma regionExpectation_cylinderIndicator (β : ℝ) (J : Couplings d) (t : ℝ≥0) (n : ℕ)
    (region : Finset (Site d)) (a : Pattern region) :
    regionExpectation β J t (box d n) (cylinderIndicator region a) =
      boxCylinderProbability β J t n region a := rfl

private lemma regionExpectation_avg_mulVec (β : ℝ) (J : Couplings d) (t : ℝ≥0)
    (Λ : Finset (Site d)) (f : Spins d → ℝ) :
    regionExpectation β J t Λ f =
      (∑ initial : Pattern Λ,
        ((NormedSpace.exp ((t : ℝ) • boxGenerator β J Λ)).mulVec
          (fun final => f (replace Λ final (fun _ => true)))) initial) /
        (Fintype.card (Pattern Λ) : ℝ) := rfl

set_option backward.isDefEq.respectTransparency false in
private lemma abs_regionExpectation_sub_le {β : ℝ} {J : Couplings d} {t : ℝ≥0}
    {Λ₁ Λ₂ B : Finset (Site d)} (h12 : Λ₁ ⊆ Λ₂) (hB1 : B ⊆ Λ₁)
    {f : Spins d → ℝ} (hdep : DependsOn B f) {M : ℝ} (hM0 : 0 ≤ M) (hM : ∀ ω, |f ω| ≤ M)
    {R : ℕ} (hdist : ∀ y ∈ Λ₂, y ∉ Λ₁ → ∀ z ∈ B, R < l1Dist y z) :
    |regionExpectation β J t Λ₂ f - regionExpectation β J t Λ₁ f| ≤
      (2 * M * (B.card : ℝ)) * (1 + (t : ℝ)) * fspTail d (t : ℝ) R := by
  open scoped Matrix.Norms.Operator in
  let g₂ : Pattern Λ₂ → ℝ := fun a => f (replace Λ₂ a (fun _ => true))
  let g₁ : Pattern Λ₁ → ℝ := fun a => f (replace Λ₁ a (fun _ => true))
  let L₂ := boxGenerator β J Λ₂
  let L₁ := subGenerator β J Λ₁ Λ₂ h12
  have hsupp : ∀ z : Λ₂, z.1 ∉ B → osc g₂ z = 0 := fun z hz =>
    osc_eq_zero_of_dependsOn hdep hz
  have hsum_osc_B : (∑ z : Λ₂, if z.1 ∈ B then osc g₂ z else 0) ≤ 2 * M * (B.card : ℝ) := by
    calc
      (∑ z : Λ₂, if z.1 ∈ B then osc g₂ z else 0)
          ≤ ∑ z : Λ₂, if z.1 ∈ B then 2 * M else 0 := by
        refine Finset.sum_le_sum fun z _ => ?_
        split_ifs
        · exact osc_le_of_bound (fun a => hM _) z
        · exact le_rfl
      _ = ((Finset.univ.filter (fun z : Λ₂ => z.1 ∈ B)).card : ℝ) * (2 * M) := by
        simp [Finset.sum_ite]
      _ ≤ (B.card : ℝ) * (2 * M) := by
        gcongr
        exact_mod_cast Finset.card_le_card_of_injOn (fun z : Λ₂ => z.1)
          (fun z hz => (Finset.mem_filter.mp hz).2)
          (fun z1 _ z2 _ heq => Subtype.ext heq)
      _ = 2 * M * (B.card : ℝ) := by ring
  have hstep_osc : ∀ s : ℝ, 0 ≤ s → s ≤ (t : ℝ) →
      ∑ y : Λ₂, (if y.1 ∉ Λ₁ then osc ((NormedSpace.exp (s • L₁)).mulVec g₂) y else 0) ≤
        (2 * M * (B.card : ℝ)) * fspTail d (t : ℝ) R := by
    intro s hs hst
    calc
      ∑ y : Λ₂, (if y.1 ∉ Λ₁ then osc ((NormedSpace.exp (s • L₁)).mulVec g₂) y else 0)
          ≤ (∑ z : Λ₂, if z.1 ∈ B then osc g₂ z else 0) * fspTail d s R :=
        sum_osc_exp_subGenerator_outside_le h12 hs (fun y hy z hz => hdist y.1 y.2 hy z hz) hsupp
      _ ≤ (2 * M * (B.card : ℝ)) * fspTail d (t : ℝ) R :=
        mul_le_mul hsum_osc_B (fspTail_mono_time d hs hst R) (fspTail_nonneg d hs R) (by positivity)
  have hduhamel : ∀ a : Pattern Λ₂,
      |((NormedSpace.exp ((t : ℝ) • L₂)).mulVec g₂) a -
        ((NormedSpace.exp ((t : ℝ) • L₁)).mulVec g₂) a| ≤
        (t : ℝ) * ((2 * M * (B.card : ℝ)) * fspTail d (t : ℝ) R) := by
    intro a
    let φ : Matrix (Pattern Λ₂) (Pattern Λ₂) ℝ →L[ℝ] ℝ :=
      LinearMap.toContinuousLinearMap
        { toFun := fun X => (X.mulVec g₂) a
          map_add' := fun X Y => by simp [Matrix.add_mulVec]
          map_smul' := fun c X => by simp [Matrix.smul_mulVec] }
    -- Use symmetric Duhamel: exp(t L₂) - exp(t L₁) = ∫_0^t exp((t-s) L₂) (L₂ - L₁) exp(s L₁) ds
    have hdiff' : NormedSpace.exp ((t : ℝ) • L₂) - NormedSpace.exp ((t : ℝ) • L₁) =
        ∫ s in (0 : ℝ)..(t : ℝ),
          NormedSpace.exp (((t : ℝ) - s) • L₂) * (L₂ - L₁) * NormedSpace.exp (s • L₁) := by
      have hneg := matrix_exp_sub_exp_eq_integral L₂ L₁ (t : ℝ)
      have := congr_arg Neg.neg hneg
      simp only [neg_sub, ← intervalIntegral.integral_neg] at this
      rw [this]
      refine intervalIntegral.integral_congr fun s _ => ?_
      simp only [mul_neg, neg_mul, neg_neg, mul_sub, sub_mul]
      abel
    have hcont' : Continuous (fun s : ℝ =>
        NormedSpace.exp (((t : ℝ) - s) • L₂) * (L₂ - L₁) * NormedSpace.exp (s • L₁)) := by
      have hA : Continuous (fun s : ℝ => NormedSpace.exp (((t : ℝ) - s) • L₂)) :=
        NormedSpace.exp_continuous.comp ((continuous_const.sub continuous_id).smul continuous_const)
      have hB : Continuous (fun s : ℝ => NormedSpace.exp (s • L₁)) :=
        NormedSpace.exp_continuous.comp (continuous_id.smul continuous_const)
      exact (hA.mul continuous_const).mul hB
    have happly : ((NormedSpace.exp ((t : ℝ) • L₂)).mulVec g₂) a -
        ((NormedSpace.exp ((t : ℝ) • L₁)).mulVec g₂) a =
        ∫ s in (0 : ℝ)..(t : ℝ),
          ((NormedSpace.exp (((t : ℝ) - s) • L₂) * (L₂ - L₁) *
            NormedSpace.exp (s • L₁)).mulVec g₂) a := by
      have h1 : ((NormedSpace.exp ((t : ℝ) • L₂)).mulVec g₂) a -
          ((NormedSpace.exp ((t : ℝ) • L₁)).mulVec g₂) a =
          φ (NormedSpace.exp ((t : ℝ) • L₂) - NormedSpace.exp ((t : ℝ) • L₁)) := by
        simp [φ, Matrix.sub_mulVec]
      rw [h1, hdiff', ← φ.intervalIntegral_comp_comm (hcont'.intervalIntegrable 0 (t : ℝ))]
      rfl
    rw [happly]
    have hbound_s : ∀ s ∈ Set.Icc (0 : ℝ) (t : ℝ),
        ‖((NormedSpace.exp (((t : ℝ) - s) • L₂) * (L₂ - L₁) *
            NormedSpace.exp (s • L₁)).mulVec g₂) a‖ ≤
          (2 * M * (B.card : ℝ)) * fspTail d (t : ℝ) R := by
      intro s hs
      rw [Real.norm_eq_abs, Matrix.mul_assoc, ← Matrix.mulVec_mulVec, ← Matrix.mulVec_mulVec]
      let v : Pattern Λ₂ → ℝ := ((L₂ - L₁).mulVec ((NormedSpace.exp (s • L₁)).mulVec g₂))
      have hv_bound : ∀ b : Pattern Λ₂, |v b| ≤ (2 * M * (B.card : ℝ)) * fspTail d (t : ℝ) R := by
        intro b
        exact (abs_subGenerator_diff_mulVec_le h12 _ b).trans (hstep_osc s hs.1 hs.2)
      change |∑ b : Pattern Λ₂, NormedSpace.exp (((t : ℝ) - s) • L₂) a b * v b| ≤ _
      calc
        |∑ b : Pattern Λ₂, NormedSpace.exp (((t : ℝ) - s) • L₂) a b * v b|
            ≤ ∑ b : Pattern Λ₂, |NormedSpace.exp (((t : ℝ) - s) • L₂) a b * v b| :=
          Finset.abs_sum_le_sum_abs _ _
        _ = ∑ b : Pattern Λ₂, NormedSpace.exp (((t : ℝ) - s) • L₂) a b * |v b| := by
          refine Finset.sum_congr rfl fun b _ => ?_
          rw [abs_mul, abs_of_nonneg (exp_boxGenerator_nonneg β J Λ₂ (sub_nonneg.mpr hs.2) a b)]
        _ ≤ ∑ b : Pattern Λ₂, NormedSpace.exp (((t : ℝ) - s) • L₂) a b *
              ((2 * M * (B.card : ℝ)) * fspTail d (t : ℝ) R) := by
          refine Finset.sum_le_sum fun b _ =>
            mul_le_mul_of_nonneg_left (hv_bound b)
              (exp_boxGenerator_nonneg β J Λ₂ (sub_nonneg.mpr hs.2) a b)
        _ = (∑ b : Pattern Λ₂, NormedSpace.exp (((t : ℝ) - s) • L₂) a b) *
              ((2 * M * (B.card : ℝ)) * fspTail d (t : ℝ) R) := (Finset.sum_mul _ _ _).symm
        _ = (2 * M * (B.card : ℝ)) * fspTail d (t : ℝ) R := by
          rw [exp_boxGenerator_rowSum, one_mul]
    have hnorm := intervalIntegral.norm_integral_le_of_norm_le_const (a := (0 : ℝ)) (b := (t : ℝ))
      (C := (2 * M * (B.card : ℝ)) * fspTail d (t : ℝ) R)
      (fun s hs => by
        rw [Set.uIoc_of_le t.coe_nonneg] at hs
        exact hbound_s s ⟨hs.1.le, hs.2⟩)
    simpa [Real.norm_eq_abs, abs_of_nonneg t.coe_nonneg, mul_comm] using hnorm
  have hstep2 : ∀ a : Pattern Λ₂,
      |((NormedSpace.exp ((t : ℝ) • L₁)).mulVec g₂) a -
        ((NormedSpace.exp ((t : ℝ) • boxGenerator β J Λ₁)).mulVec g₁) (fun x : Λ₁ => a ⟨x.1, h12 x.2⟩)| ≤
        (2 * M * (B.card : ℝ)) * fspTail d (t : ℝ) R := by
    intro a
    rw [← exp_subGenerator_mulVec_extTrue h12 (t : ℝ) f (fun x : Λ₁ => a ⟨x.1, h12 x.2⟩)]
    have hagree : ∀ x : Λ₂, x.1 ∈ Λ₁ → a x = extTrue h12 (fun y : Λ₁ => a ⟨y.1, h12 y.2⟩) x := by
      intro x hx
      simp [extTrue, hx]
    exact (abs_sub_le_sum_osc_outside _ hagree).trans (hstep_osc (t : ℝ) t.coe_nonneg le_rfl)
  -- Average over uniform initial configuration on Λ₂
  have havg1 : regionExpectation β J t Λ₁ f =
      (∑ a : Pattern Λ₂,
        ((NormedSpace.exp ((t : ℝ) • boxGenerator β J Λ₁)).mulVec g₁) (fun x : Λ₁ => a ⟨x.1, h12 x.2⟩)) /
        (Fintype.card (Pattern Λ₂) : ℝ) := by
    rw [regionExpectation_avg_mulVec]
    let e : Pattern Λ₂ ≃ Pattern Λ₁ × Pattern (Λ₂ \ Λ₁) :=
      { toFun := fun a => (fun x => a ⟨x.1, h12 x.2⟩, fun x => a ⟨x.1, (Finset.mem_sdiff.mp x.2).1⟩)
        invFun := fun p x =>
          if hx : x.1 ∈ Λ₁ then p.1 ⟨x.1, hx⟩
          else p.2 ⟨x.1, Finset.mem_sdiff.mpr ⟨x.2, hx⟩⟩
        left_inv := fun a => by funext x; by_cases hx : x.1 ∈ Λ₁ <;> simp [hx]
        right_inv := fun p => by
          ext x
          · simp [x.2]
          · have hnot : x.1 ∉ Λ₁ := (Finset.mem_sdiff.mp x.2).2
            simp [hnot] }
    have hcard : Fintype.card (Pattern Λ₂) =
        Fintype.card (Pattern Λ₁) * Fintype.card (Pattern (Λ₂ \ Λ₁)) := by
      rw [← Fintype.card_prod]
      exact Fintype.card_congr e
    have hsum : ∑ a : Pattern Λ₂,
        ((NormedSpace.exp ((t : ℝ) • boxGenerator β J Λ₁)).mulVec g₁) (fun x : Λ₁ => a ⟨x.1, h12 x.2⟩) =
        (Fintype.card (Pattern (Λ₂ \ Λ₁)) : ℝ) *
          ∑ a₁ : Pattern Λ₁, ((NormedSpace.exp ((t : ℝ) • boxGenerator β J Λ₁)).mulVec g₁) a₁ := by
      rw [← Equiv.sum_comp e.symm, Fintype.sum_prod_type]
      simp only [e, Equiv.coe_fn_symm_mk]
      have hconst : ∀ a₁ : Pattern Λ₁,
          (∑ _a₂ : Pattern (Λ₂ \ Λ₁),
            ((NormedSpace.exp ((t : ℝ) • boxGenerator β J Λ₁)).mulVec g₁)
              (fun x => if hx : x.1 ∈ Λ₁ then a₁ ⟨x.1, hx⟩ else _a₂ ⟨x.1, Finset.mem_sdiff.mpr ⟨h12 x.2, hx⟩⟩)) =
          (Fintype.card (Pattern (Λ₂ \ Λ₁)) : ℝ) *
            ((NormedSpace.exp ((t : ℝ) • boxGenerator β J Λ₁)).mulVec g₁) a₁ := by
        intro a₁
        have hsimp : ∀ a₂ : Pattern (Λ₂ \ Λ₁),
            (fun x : Λ₁ => if hx : x.1 ∈ Λ₁ then a₁ ⟨x.1, hx⟩ else a₂ ⟨x.1, Finset.mem_sdiff.mpr ⟨h12 x.2, hx⟩⟩) = a₁ := by
          intro a₂; funext x; simp [x.2]
        simp [hsimp, Finset.sum_const, nsmul_eq_mul]
      simp_rw [hconst, ← Finset.mul_sum]
    rw [hsum, hcard, Nat.cast_mul, mul_comm (Fintype.card (Pattern Λ₁) : ℝ)]
    have hpos : (Fintype.card (Pattern (Λ₂ \ Λ₁)) : ℝ) ≠ 0 := by positivity
    rw [mul_div_mul_left _ _ hpos]
  rw [regionExpectation_avg_mulVec, havg1, ← sub_div, ← Finset.sum_sub_distrib, abs_div,
    abs_of_pos (by positivity : (0 : ℝ) < (Fintype.card (Pattern Λ₂) : ℝ)),
    div_le_iff₀ (by positivity)]
  calc
    |∑ a : Pattern Λ₂,
        (((NormedSpace.exp ((t : ℝ) • L₂)).mulVec g₂) a -
          ((NormedSpace.exp ((t : ℝ) • boxGenerator β J Λ₁)).mulVec g₁) (fun x : Λ₁ => a ⟨x.1, h12 x.2⟩))|
        ≤ ∑ a : Pattern Λ₂,
          |((NormedSpace.exp ((t : ℝ) • L₂)).mulVec g₂) a -
            ((NormedSpace.exp ((t : ℝ) • boxGenerator β J Λ₁)).mulVec g₁) (fun x : Λ₁ => a ⟨x.1, h12 x.2⟩)| :=
      Finset.abs_sum_le_sum_abs _ _
    _ ≤ ∑ _a : Pattern Λ₂, ((2 * M * (B.card : ℝ)) * (1 + (t : ℝ)) * fspTail d (t : ℝ) R) := by
      refine Finset.sum_le_sum fun a _ => ?_
      have htri : |((NormedSpace.exp ((t : ℝ) • L₂)).mulVec g₂) a -
            ((NormedSpace.exp ((t : ℝ) • boxGenerator β J Λ₁)).mulVec g₁) (fun x : Λ₁ => a ⟨x.1, h12 x.2⟩)| ≤
          |((NormedSpace.exp ((t : ℝ) • L₂)).mulVec g₂) a -
            ((NormedSpace.exp ((t : ℝ) • L₁)).mulVec g₂) a| +
          |((NormedSpace.exp ((t : ℝ) • L₁)).mulVec g₂) a -
            ((NormedSpace.exp ((t : ℝ) • boxGenerator β J Λ₁)).mulVec g₁) (fun x : Λ₁ => a ⟨x.1, h12 x.2⟩)| :=
        abs_sub_le _ _ _
      calc
        _ ≤ (t : ℝ) * ((2 * M * (B.card : ℝ)) * fspTail d (t : ℝ) R) +
              (2 * M * (B.card : ℝ)) * fspTail d (t : ℝ) R :=
          htri.trans (add_le_add (hduhamel a) (hstep2 a))
        _ = (2 * M * (B.card : ℝ)) * (1 + (t : ℝ)) * fspTail d (t : ℝ) R := by ring
    _ = (2 * M * (B.card : ℝ)) * (1 + (t : ℝ)) * fspTail d (t : ℝ) R *
          (Fintype.card (Pattern Λ₂) : ℝ) := by
      simp [Finset.sum_const, nsmul_eq_mul, mul_comm]

private lemma boxGenerator_shift (β : ℝ) (J : Couplings d) (z : Site d) (Λ : Finset (Site d))
    (a b : Pattern Λ) :
    boxGenerator β (shiftCouplings z J) Λ a b =
      boxGenerator β J (shiftRegion z Λ) (shiftPattern z a) (shiftPattern z b) := by
  unfold boxGenerator
  have hcard : (shiftRegion z Λ).card = Λ.card := Finset.card_map _
  have heq_ab : a = b ↔ shiftPattern z a = shiftPattern z b :=
    (shiftPattern z).injective.eq_iff.symm
  simp only [hcard, heq_ab]
  congr 1
  let eΛ : Λ ≃ shiftRegion z Λ :=
    { toFun := fun x => ⟨x.1 + z, by rw [mem_shiftRegion_iff]; simp [x.2]⟩
      invFun := fun y => ⟨y.1 - z, mem_shiftRegion_iff.mp y.2⟩
      left_inv := fun x => by ext; simp
      right_inv := fun y => by ext; simp }
  rw [← Equiv.sum_comp eΛ]
  refine Finset.sum_congr rfl fun x _ => ?_
  have hbx : shiftPattern z b (eΛ x) = b x := by
    simp [shiftPattern, eΛ]
  have hupd : Function.update a x (b x) = b ↔
      Function.update (shiftPattern z a) (eΛ x) (shiftPattern z b (eΛ x)) = shiftPattern z b := by
    rw [hbx]
    constructor
    · intro hu; funext y
      by_cases hy : y = eΛ x
      · subst hy; simp [shiftPattern, eΛ]
      · have hne : eΛ.symm y ≠ x := fun hc => hy (by rw [← hc, Equiv.apply_symm_apply])
        have hval := congr_fun hu (eΛ.symm y)
        rw [Function.update_of_ne hne] at hval
        rw [Function.update_of_ne hy]
        exact hval
    · intro hu; funext y
      by_cases hy : y = x
      · subst hy; simp
      · have hne : eΛ y ≠ eΛ x := fun hc => hy (eΛ.injective hc)
        have hval := congr_fun hu (eΛ y)
        rw [Function.update_of_ne hne] at hval
        simpa [Function.update_of_ne hy, shiftPattern, eΛ] using hval
  have hsite : siteProbability β (shiftCouplings z J) (replace Λ a (fun _ => true)) x.1 (b x) =
      siteProbability β J (replace (shiftRegion z Λ) (shiftPattern z a) (fun _ => true))
        (eΛ x).1 (shiftPattern z b (eΛ x)) := by
    rw [hbx]
    have hrep : replace Λ a (fun _ => true) =
        shiftSpins z (replace (shiftRegion z Λ) (shiftPattern z a) (fun _ => true)) := by
      rw [shiftSpins_replace]; rfl
    rw [hrep, siteProbability_shift]
    rfl
  simp [hupd, hsite]

set_option backward.isDefEq.respectTransparency false in
private lemma regionExpectation_shift (β : ℝ) (J : Couplings d) (z : Site d) (t : ℝ≥0)
    (Λ : Finset (Site d)) (f : Spins d → ℝ) :
    regionExpectation β (shiftCouplings z J) t Λ f =
      regionExpectation β J t (shiftRegion z Λ) (fun ω => f (shiftSpins z ω)) := by
  open scoped Matrix.Norms.Operator in
  let e : Pattern Λ ≃ Pattern (shiftRegion z Λ) := shiftPattern z
  have hgen : ∀ a b : Pattern Λ,
      (t : ℝ) • boxGenerator β (shiftCouplings z J) Λ a b =
        ((t : ℝ) • boxGenerator β J (shiftRegion z Λ)) (e a) (e b) := fun a b => by
    simp [Matrix.smul_apply, boxGenerator_shift, e]
  have hpow : ∀ n : ℕ, ∀ a b : Pattern Λ,
      (((t : ℝ) • boxGenerator β (shiftCouplings z J) Λ) ^ n) a b =
        (((t : ℝ) • boxGenerator β J (shiftRegion z Λ)) ^ n) (e a) (e b) := by
    intro n
    induction n with
    | zero =>
      intro a b
      by_cases hab : a = b
      · subst hab; simp
      · have hne : e a ≠ e b := fun hc => hab (e.injective hc)
        simp [hab, hne]
    | succ n ih =>
      intro a b
      rw [pow_succ, pow_succ, Matrix.mul_apply, Matrix.mul_apply, ← Equiv.sum_comp e]
      refine Finset.sum_congr rfl fun c _ => ?_
      rw [ih a c]
      congr 1
      exact hgen c b
  have hexp : ∀ a b : Pattern Λ,
      NormedSpace.exp ((t : ℝ) • boxGenerator β (shiftCouplings z J) Λ) a b =
        NormedSpace.exp ((t : ℝ) • boxGenerator β J (shiftRegion z Λ)) (e a) (e b) := by
    intro a b
    have hs1 : HasSum (fun n : ℕ => ((n.factorial : ℝ)⁻¹ •
        ((t : ℝ) • boxGenerator β (shiftCouplings z J) Λ) ^ n) a b)
        (NormedSpace.exp ((t : ℝ) • boxGenerator β (shiftCouplings z J) Λ) a b) := by
      have h : HasSum (fun n : ℕ => (n.factorial : ℝ)⁻¹ •
          ((t : ℝ) • boxGenerator β (shiftCouplings z J) Λ) ^ n)
          (NormedSpace.exp ((t : ℝ) • boxGenerator β (shiftCouplings z J) Λ)) := by
        rw [NormedSpace.exp_eq_tsum (𝕂 := ℝ)]
        exact (NormedSpace.expSeries_summable' (𝕂 := ℝ)
          ((t : ℝ) • boxGenerator β (shiftCouplings z J) Λ)).hasSum
      exact h.map (⟨⟨fun M : Matrix (Pattern Λ) (Pattern Λ) ℝ => M a b, rfl⟩,
        fun _ _ => rfl⟩ : Matrix (Pattern Λ) (Pattern Λ) ℝ →+ ℝ)
        ((continuous_apply b).comp (continuous_apply a))
    have hs2 : HasSum (fun n : ℕ => ((n.factorial : ℝ)⁻¹ •
        ((t : ℝ) • boxGenerator β J (shiftRegion z Λ)) ^ n) (e a) (e b))
        (NormedSpace.exp ((t : ℝ) • boxGenerator β J (shiftRegion z Λ)) (e a) (e b)) := by
      have h : HasSum (fun n : ℕ => (n.factorial : ℝ)⁻¹ •
          ((t : ℝ) • boxGenerator β J (shiftRegion z Λ)) ^ n)
          (NormedSpace.exp ((t : ℝ) • boxGenerator β J (shiftRegion z Λ))) := by
        rw [NormedSpace.exp_eq_tsum (𝕂 := ℝ)]
        exact (NormedSpace.expSeries_summable' (𝕂 := ℝ)
          ((t : ℝ) • boxGenerator β J (shiftRegion z Λ))).hasSum
      exact h.map (⟨⟨fun M : Matrix (Pattern (shiftRegion z Λ)) (Pattern (shiftRegion z Λ)) ℝ =>
        M (e a) (e b), rfl⟩, fun _ _ => rfl⟩ : _ →+ ℝ)
        ((continuous_apply (e b)).comp (continuous_apply (e a)))
    rw [← hs1.tsum_eq, ← hs2.tsum_eq]
    congr 1
    funext n
    simp [Matrix.smul_apply, hpow n a b]
  unfold regionExpectation
  rw [← Fintype.card_congr e]
  congr 1
  rw [← Equiv.sum_comp e]
  refine Finset.sum_congr rfl fun init _ => ?_
  rw [← Equiv.sum_comp e]
  refine Finset.sum_congr rfl fun final _ => ?_
  rw [hexp init final]
  congr 1
  have hrep : shiftSpins z (replace (shiftRegion z Λ) (e final) (fun _ => true)) =
      replace Λ final (fun _ => true) := by
    rw [shiftSpins_replace]; rfl
  dsimp only
  rw [hrep]

set_option backward.isDefEq.respectTransparency false in
private lemma continuous_regionExpectation (β : ℝ) (Λ : Finset (Site d)) (f : Spins d → ℝ) :
    Continuous (fun p : ℝ≥0 × Couplings d => regionExpectation β p.2 p.1 Λ f) := by
  open scoped Matrix.Norms.Operator in
  unfold regionExpectation
  have hgen_cont : Continuous (fun J : Couplings d => boxGenerator β J Λ) := by
    refine continuous_pi fun a => continuous_pi fun b => ?_
    refine (continuous_finsetSum _ fun x _ => ?_).sub continuous_const
    by_cases h : Function.update a x (b x) = b
    · simp only [h, ↓reduceIte]
      exact continuous_siteProbability β _ x.1 (b x)
    · simp only [h, ↓reduceIte]
      exact continuous_const
  have hexp_cont : Continuous (fun p : ℝ≥0 × Couplings d =>
      NormedSpace.exp ((p.1 : ℝ) • boxGenerator β p.2 Λ)) :=
    NormedSpace.exp_continuous.comp
      ((NNReal.continuous_coe.comp continuous_fst).smul (hgen_cont.comp continuous_snd))
  refine (continuous_finsetSum _ fun init _ => continuous_finsetSum _ fun final _ => ?_).div_const _
  exact (((continuous_apply final).comp (continuous_apply init)).comp hexp_cont).mul continuous_const

/-- Finite-volume spin law at time `t` on `box d n` with `+1` exterior. -/
private def boxSpinWeight (β : ℝ) (J : Couplings d) (t : ℝ≥0) (Λ : Finset (Site d))
    (final : Pattern Λ) : ℝ :=
  (∑ initial : Pattern Λ, NormedSpace.exp ((t : ℝ) • boxGenerator β J Λ) initial final) /
    (Fintype.card (Pattern Λ) : ℝ)

private lemma boxSpinWeight_nonneg (β : ℝ) (J : Couplings d) (t : ℝ≥0) (Λ : Finset (Site d))
    (final : Pattern Λ) : 0 ≤ boxSpinWeight β J t Λ final := by
  unfold boxSpinWeight
  exact div_nonneg (Finset.sum_nonneg fun init _ =>
    exp_boxGenerator_nonneg β J Λ t.coe_nonneg init final) (by positivity)

private lemma sum_boxSpinWeight (β : ℝ) (J : Couplings d) (t : ℝ≥0) (Λ : Finset (Site d)) :
    ∑ final : Pattern Λ, boxSpinWeight β J t Λ final = 1 := by
  unfold boxSpinWeight
  rw [← Finset.sum_div, Finset.sum_comm]
  simp_rw [exp_boxGenerator_rowSum]
  simp [div_self (by positivity : (Fintype.card (Pattern Λ) : ℝ) ≠ 0)]

private def boxSpinMeasureRaw (β : ℝ) (J : Couplings d) (t : ℝ≥0) (n : ℕ) : Measure (Spins d) :=
  ∑ final : Pattern (box d n),
    ENNReal.ofReal (boxSpinWeight β J t (box d n) final) •
      Measure.dirac (replace (box d n) final (fun _ => true))

private instance isProbabilityMeasure_boxSpinMeasureRaw (β : ℝ) (J : Couplings d) (t : ℝ≥0)
    (n : ℕ) : IsProbabilityMeasure (boxSpinMeasureRaw β J t n) := by
  constructor
  unfold boxSpinMeasureRaw
  simp only [Measure.coe_finset_sum, Finset.sum_apply, Measure.coe_smul, Pi.smul_apply,
    Measure.dirac_apply' _ MeasurableSet.univ, Set.indicator_univ, Pi.one_apply, smul_eq_mul,
    mul_one]
  rw [← ENNReal.ofReal_sum_of_nonneg (fun final _ => boxSpinWeight_nonneg β J t (box d n) final),
    sum_boxSpinWeight, ENNReal.ofReal_one]

private def boxSpinMeasure (β : ℝ) (J : Couplings d) (t : ℝ≥0) (n : ℕ) : SpinMeasure d :=
  ⟨boxSpinMeasureRaw β J t n, inferInstance⟩

private lemma integral_boxSpinMeasure (β : ℝ) (J : Couplings d) (t : ℝ≥0) (n : ℕ)
    {f : Spins d → ℝ} (hf : Measurable f) :
    (∫ ω, f ω ∂(boxSpinMeasure β J t n : Measure (Spins d))) =
      regionExpectation β J t (box d n) f := by
  change (∫ ω, f ω ∂(boxSpinMeasureRaw β J t n)) = _
  unfold boxSpinMeasureRaw
  rw [integral_finsetSum_measure (fun final _ => by
    refine Integrable.smul_measure ?_ ENNReal.ofReal_ne_top
    exact integrable_dirac (by simp))]
  simp only [integral_smul_measure, ENNReal.toReal_ofReal (boxSpinWeight_nonneg β J t (box d n) _),
    integral_dirac' _ _ hf.stronglyMeasurable, smul_eq_mul]
  unfold boxSpinWeight regionExpectation
  simp_rw [div_mul_eq_mul_div, ← Finset.sum_div, Finset.sum_mul]
  rw [Finset.sum_comm]

private lemma exists_box_approx_of_continuous (f : BoundedContinuousFunction (Spins d) ℝ)
    {ε : ℝ} (hε : 0 < ε) :
    ∃ r : ℕ, ∀ ω ω' : Spins d, (∀ x ∈ box d r, ω x = ω' x) → |f ω - f ω'| ≤ ε := by
  have hnbhd : ∀ ω : Spins d, ∃ r : ℕ,
      ∀ ω' : Spins d, (∀ x ∈ box d r, ω' x = ω x) → |f ω' - f ω| < ε / 2 := by
    intro ω
    have hopen : IsOpen {ω' : Spins d | |f ω' - f ω| < ε / 2} :=
      isOpen_lt (f.continuous.sub continuous_const).abs continuous_const
    have hmem : {ω' : Spins d | |f ω' - f ω| < ε / 2} ∈ 𝓝 ω :=
      hopen.mem_nhds (by simp [hε])
    rw [nhds_pi, Filter.mem_pi] at hmem
    rcases hmem with ⟨I, hIfin, t, ht, hsub⟩
    let S : Finset (Site d) := hIfin.toFinset
    obtain ⟨r, hr⟩ := exists_box_superset S
    refine ⟨r, fun ω' hagree => ?_⟩
    have hpi : ω' ∈ Set.pi I t := by
      intro x hx
      have hxS : x ∈ S := hIfin.mem_toFinset.mpr hx
      have hxeq : ω' x = ω x := hagree x (hr hxS)
      rw [hxeq]
      exact mem_of_mem_nhds (ht x)
    exact hsub hpi
  choose r_of hr_of using hnbhd
  let U : Spins d → Set (Spins d) := fun ω => cylinder (box d (r_of ω)) (fun x => ω x.1)
  have hUopen : ∀ ω : Spins d, IsOpen (U ω) := fun ω => (isClopen_cylinder _ _).isOpen
  have hcov : (Set.univ : Set (Spins d)) ⊆ ⋃ ω : Spins d, U ω := by
    intro ω _
    exact Set.mem_iUnion.mpr ⟨ω, fun _ => rfl⟩
  obtain ⟨F, hFcov⟩ := isCompact_univ.elim_finite_subcover U hUopen hcov
  refine ⟨F.sup r_of, fun ω ω' hagree => ?_⟩
  have hmem : ω ∈ ⋃ ω₀ ∈ F, U ω₀ := hFcov (Set.mem_univ ω)
  rcases Set.mem_iUnion₂.mp hmem with ⟨ω₀, hω₀F, hωU⟩
  have hsub : box d (r_of ω₀) ⊆ box d (F.sup r_of) := box_mono (Finset.le_sup hω₀F)
  have h1 : |f ω - f ω₀| < ε / 2 := hr_of ω₀ ω (fun x hx => hωU ⟨x, hx⟩)
  have h2 : |f ω' - f ω₀| < ε / 2 := hr_of ω₀ ω' (fun x hx =>
    (hagree x (hsub hx)).symm.trans (hωU ⟨x, hx⟩))
  calc
    |f ω - f ω'| = |(f ω - f ω₀) - (f ω' - f ω₀)| := by ring_nf
    _ ≤ |f ω - f ω₀| + |f ω' - f ω₀| := abs_sub _ _
    _ ≤ ε / 2 + ε / 2 := add_le_add h1.le h2.le
    _ = ε := add_halves ε

private lemma box_l1Dist_gt_of_mem_sdiff {r R n₁ : ℕ} (hn1 : r + R + 1 ≤ n₁)
    {y z : Site d} (hy : y ∉ box d n₁) (hz : z ∈ box d r) : R < l1Dist y z := by
  rw [mem_box_iff] at hy hz
  have hex : ∃ i : Fin d, ¬ (-(n₁ : ℤ) ≤ y i ∧ y i ≤ (n₁ : ℤ)) := by
    by_contra hall
    apply hy
    intro i
    by_contra hi
    exact hall ⟨i, hi⟩
  rcases hex with ⟨i, hi⟩
  have hzi := hz i
  have hdiff : R + 1 ≤ (y i - z i).natAbs := by
    have h1 : (n₁ : ℤ) < |y i| := by
      rw [lt_abs]
      by_cases hle : -(n₁ : ℤ) ≤ y i
      · left; omega
      · right; omega
    have h2 : |z i| ≤ (r : ℤ) := abs_le.mpr hzi
    have h3 : (R + 1 : ℤ) ≤ |y i - z i| := by
      have habs : |y i| - |z i| ≤ |y i - z i| := abs_sub_abs_le_abs_sub (y i) (z i)
      omega
    have h4 : (|y i - z i| : ℤ) = ((y i - z i).natAbs : ℤ) := Int.abs_eq_natAbs (y i - z i)
    omega
  exact lt_of_lt_of_le (Nat.lt_succ_self R) (hdiff.trans (coord_diff_le_l1Dist y z i))

private lemma exists_quenchAtTime_limit (β : ℝ) (t : ℝ≥0) (J : Couplings d) :
    ∃ ρ : SpinMeasure d, Tendsto (fun n => boxSpinMeasure β J t n) atTop (𝓝 ρ) := by
  -- Every sequence in compact SpinMeasure d has a cluster point; we show all integrals converge
  -- so the cluster point is the limit of the full sequence.
  have hcauchy : ∀ f : BoundedContinuousFunction (Spins d) ℝ,
      CauchySeq (fun n => ∫ ω, f ω ∂(boxSpinMeasure β J t n : Measure (Spins d))) := by
    intro f
    rw [Metric.cauchySeq_iff]
    intro ε hε
    obtain ⟨r, hr⟩ := exists_box_approx_of_continuous f (by positivity : 0 < ε / 4)
    let f_r : Spins d → ℝ := fun ω => f (replace (box d r) (fun x => ω x.1) (fun _ => true))
    have hf_r_dep : DependsOn (box d r) f_r := by
      intro ω ω' h
      dsimp only [f_r]
      congr 1
      funext x
      by_cases hx : x ∈ box d r <;> simp [replace, hx]
      exact h x hx
    have hf_r_approx : ∀ ω : Spins d, |f ω - f_r ω| ≤ ε / 4 := fun ω =>
      hr ω (replace (box d r) (fun x => ω x.1) (fun _ => true))
        (fun x hx => by simp [replace, hx])
    have hf_r_bound : ∀ ω : Spins d, |f_r ω| ≤ ‖f‖ := fun ω => by
      simpa [Real.norm_eq_abs] using f.norm_coe_le_norm _
    have htail_lim : Tendsto (fun R : ℕ =>
        (2 * ‖f‖ * ((box d r).card : ℝ)) * (1 + (t : ℝ)) * fspTail d (t : ℝ) R) atTop (𝓝 0) := by
      simpa using (tendsto_fspTail d (t : ℝ)).const_mul ((2 * ‖f‖ * ((box d r).card : ℝ)) * (1 + (t : ℝ)))
    obtain ⟨R, hR⟩ := ((tendsto_order.mp htail_lim).2 (ε / 4) (by positivity)).exists
    refine ⟨r + R + 1, fun m hm n hn => ?_⟩
    rw [Real.dist_eq, integral_boxSpinMeasure β J t m f.continuous.measurable,
      integral_boxSpinMeasure β J t n f.continuous.measurable]
    have happrox_reg : ∀ k : ℕ, |regionExpectation β J t (box d k) f -
        regionExpectation β J t (box d k) f_r| ≤ ε / 4 := by
      intro k
      rw [← integral_boxSpinMeasure β J t k f.continuous.measurable,
        ← integral_boxSpinMeasure β J t k (continuous_of_dependsOn hf_r_dep).measurable,
        ← integral_sub (f.integrable _) ((continuous_of_dependsOn hf_r_dep).integrable_of_hasCompactSupport
          (HasCompactSupport.of_compactSpace _))]
      calc
        |∫ ω, (f ω - f_r ω) ∂(boxSpinMeasure β J t k : Measure (Spins d))|
            ≤ ∫ ω, |f ω - f_r ω| ∂(boxSpinMeasure β J t k : Measure (Spins d)) := by
          simpa [Real.norm_eq_abs] using
            norm_integral_le_integral_norm (μ := (boxSpinMeasure β J t k : Measure (Spins d)))
              (fun ω => f ω - f_r ω)
        _ ≤ ∫ _ω, (ε / 4) ∂(boxSpinMeasure β J t k : Measure (Spins d)) := by
          refine integral_mono_of_nonneg (ae_of_all _ fun _ => abs_nonneg _)
            (integrable_const (μ := (boxSpinMeasure β J t k : Measure (Spins d))) (ε / 4))
            (ae_of_all _ hf_r_approx)
        _ = ε / 4 := by simp
    have hcomp_big : ∀ k : ℕ, r + R + 1 ≤ k →
        |regionExpectation β J t (box d k) f_r - regionExpectation β J t (box d (r + R + 1)) f_r| < ε / 4 := by
      intro k hk
      have hle := abs_regionExpectation_sub_le (β := β) (J := J) (t := t)
        (box_mono hk) (box_mono (by omega : r ≤ r + R + 1)) hf_r_dep (norm_nonneg f) hf_r_bound
        (R := R) (fun y _ hy z hz => box_l1Dist_gt_of_mem_sdiff (le_refl _) hy hz)
      exact hle.trans_lt hR
    have h1 := happrox_reg m
    have h2 : |regionExpectation β J t (box d n) f_r - regionExpectation β J t (box d n) f| ≤ ε / 4 := by
      rw [abs_sub_comm]; exact happrox_reg n
    have h3 := hcomp_big m hm
    have h4 : |regionExpectation β J t (box d (r + R + 1)) f_r - regionExpectation β J t (box d n) f_r| < ε / 4 := by
      rw [abs_sub_comm]; exact hcomp_big n hn
    calc
      |regionExpectation β J t (box d m) f - regionExpectation β J t (box d n) f|
          ≤ |regionExpectation β J t (box d m) f - regionExpectation β J t (box d m) f_r| +
            |regionExpectation β J t (box d m) f_r - regionExpectation β J t (box d (r + R + 1)) f_r| +
            |regionExpectation β J t (box d (r + R + 1)) f_r - regionExpectation β J t (box d n) f_r| +
            |regionExpectation β J t (box d n) f_r - regionExpectation β J t (box d n) f| := by
        linarith [abs_sub_le (regionExpectation β J t (box d m) f)
            (regionExpectation β J t (box d m) f_r) (regionExpectation β J t (box d n) f),
          abs_sub_le (regionExpectation β J t (box d m) f_r)
            (regionExpectation β J t (box d (r + R + 1)) f_r) (regionExpectation β J t (box d n) f),
          abs_sub_le (regionExpectation β J t (box d (r + R + 1)) f_r)
            (regionExpectation β J t (box d n) f_r) (regionExpectation β J t (box d n) f)]
      _ < ε / 4 + ε / 4 + ε / 4 + ε / 4 := by linarith
      _ = ε := by ring
  obtain ⟨ρ, _, hclus⟩ := isCompact_univ.exists_clusterPt (f := Filter.map (fun n => boxSpinMeasure β J t n) atTop)
    (by simp)
  refine ⟨ρ, ?_⟩
  rw [ProbabilityMeasure.tendsto_iff_forall_integral_tendsto]
  intro f
  obtain ⟨L, hL⟩ := cauchySeq_tendsto_of_complete (hcauchy f)
  have hcont : Continuous (fun μ : SpinMeasure d => ∫ ω, f ω ∂(μ : Measure (Spins d))) :=
    ProbabilityMeasure.continuous_integral_boundedContinuousFunction f
  have hclus_f : ClusterPt (∫ ω, f ω ∂(ρ : Measure (Spins d)))
      (Filter.map (fun n => ∫ ω, f ω ∂(boxSpinMeasure β J t n : Measure (Spins d))) atTop) := by
    have := hclus.map hcont.continuousAt tendsto_map
    simpa [Filter.map_map, Function.comp_def] using this
  have hEq : ∫ ω, f ω ∂(ρ : Measure (Spins d)) = L :=
    eq_of_nhds_neBot (hclus_f.mono hL)
  rwa [hEq]

private def quenchAtTime (β : ℝ) (t : ℝ≥0) (J : Couplings d) : SpinMeasure d :=
  Classical.choose (exists_quenchAtTime_limit β t J)

private lemma tendsto_boxSpinMeasure_quenchAtTime (β : ℝ) (t : ℝ≥0) (J : Couplings d) :
    Tendsto (fun n => boxSpinMeasure β J t n) atTop (𝓝 (quenchAtTime β t J)) :=
  Classical.choose_spec (exists_quenchAtTime_limit β t J)

attribute [irreducible] quenchAtTime

private lemma tendsto_regionExpectation_quenchAtTime (β : ℝ) (t : ℝ≥0) (J : Couplings d)
    {f : Spins d → ℝ} (hf : Continuous f) :
    Tendsto (fun n => regionExpectation β J t (box d n) f) atTop
      (𝓝 (∫ ω, f ω ∂(quenchAtTime β t J : Measure (Spins d)))) := by
  let bf : BoundedContinuousFunction (Spins d) ℝ := BoundedContinuousFunction.mkOfCompact ⟨f, hf⟩
  have hlim := (ProbabilityMeasure.tendsto_iff_forall_integral_tendsto.mp
    (tendsto_boxSpinMeasure_quenchAtTime β t J)) bf
  refine hlim.congr fun n => ?_
  exact integral_boxSpinMeasure β J t n hf.measurable

private lemma abs_integral_quenchAtTime_sub_regionExpectation_le {β : ℝ} {J : Couplings d}
    {t : ℝ≥0} {Λ B : Finset (Site d)} (hB : B ⊆ Λ) {f : Spins d → ℝ}
    (hdep : DependsOn B f) {M : ℝ} (hM0 : 0 ≤ M) (hM : ∀ ω, |f ω| ≤ M) {R : ℕ}
    (hdist : ∀ y : Site d, y ∉ Λ → ∀ z ∈ B, R < l1Dist y z) :
    |(∫ ω, f ω ∂(quenchAtTime β t J : Measure (Spins d))) - regionExpectation β J t Λ f| ≤
      (2 * M * (B.card : ℝ)) * (1 + (t : ℝ)) * fspTail d (t : ℝ) R := by
  obtain ⟨n₀, hn₀⟩ := exists_box_superset Λ
  have hlim : Tendsto (fun n => |regionExpectation β J t (box d n) f - regionExpectation β J t Λ f|)
      atTop (𝓝 |(∫ ω, f ω ∂(quenchAtTime β t J : Measure (Spins d))) - regionExpectation β J t Λ f|) :=
    ((tendsto_regionExpectation_quenchAtTime β t J (continuous_of_dependsOn hdep)).sub_const _).abs
  refine le_of_tendsto hlim ?_
  filter_upwards [eventually_ge_atTop n₀] with n hn
  have hsub : Λ ⊆ box d n := hn₀.trans (box_mono hn)
  exact abs_regionExpectation_sub_le hsub hB hdep hM0 hM (fun y _ hy z hz => hdist y hy z hz)

private lemma continuous_quenchAtTime_joint (β : ℝ) :
    Continuous (fun p : ℝ≥0 × Couplings d => quenchAtTime β p.1 p.2) := by
  rw [ProbabilityMeasure.continuous_iff_forall_continuous_integral]
  intro f
  rw [continuous_iff_continuousAt]
  intro p₀
  rw [ContinuousAt, Metric.tendsto_nhds]
  intro ε hε
  obtain ⟨r, hr⟩ := exists_box_approx_of_continuous f (by positivity : 0 < ε / 6)
  let f_r : Spins d → ℝ := fun ω => f (replace (box d r) (fun x => ω x.1) (fun _ => true))
  have hf_r_dep : DependsOn (box d r) f_r := by
    intro ω ω' h
    dsimp only [f_r]
    congr 1
    funext x
    by_cases hx : x ∈ box d r <;> simp [replace, hx]
    exact h x hx
  have hf_r_approx : ∀ ω : Spins d, |f ω - f_r ω| ≤ ε / 6 := fun ω =>
    hr ω (replace (box d r) (fun x => ω x.1) (fun _ => true))
      (fun x hx => by simp [replace, hx])
  have hf_r_bound : ∀ ω : Spins d, |f_r ω| ≤ ‖f‖ := fun ω => by
    simpa [Real.norm_eq_abs] using f.norm_coe_le_norm _
  let T : ℝ := (p₀.1 : ℝ) + 1
  have hT_nn : 0 ≤ T := by positivity
  have htail_lim : Tendsto (fun R : ℕ =>
      (2 * ‖f‖ * ((box d r).card : ℝ)) * (1 + T) * fspTail d T R) atTop (𝓝 0) := by
    simpa using (tendsto_fspTail d T).const_mul ((2 * ‖f‖ * ((box d r).card : ℝ)) * (1 + T))
  obtain ⟨R, hR⟩ := ((tendsto_order.mp htail_lim).2 (ε / 6) (by positivity)).exists
  let N : ℕ := r + R + 1
  have hreg_cont := continuous_regionExpectation β (box d N) f_r
  have hnhds1 : {p : ℝ≥0 × Couplings d | (p.1 : ℝ) ≤ T} ∈ 𝓝 p₀ := by
    have hopen : IsOpen {p : ℝ≥0 × Couplings d | (p.1 : ℝ) < T} :=
      isOpen_lt (NNReal.continuous_coe.comp continuous_fst) continuous_const
    refine Filter.mem_of_superset (hopen.mem_nhds (by simp [T])) fun p hp => ?_
    exact le_of_lt (show (p.1 : ℝ) < T from hp)
  have hnhds2 : {p : ℝ≥0 × Couplings d |
      |regionExpectation β p.2 p.1 (box d N) f_r - regionExpectation β p₀.2 p₀.1 (box d N) f_r| < ε / 3} ∈
      𝓝 p₀ := by
    have hopen : IsOpen {p : ℝ≥0 × Couplings d |
        |regionExpectation β p.2 p.1 (box d N) f_r - regionExpectation β p₀.2 p₀.1 (box d N) f_r| < ε / 3} :=
      isOpen_lt (hreg_cont.sub continuous_const).abs continuous_const
    exact hopen.mem_nhds (by simp [hε])
  have happrox_p : ∀ p : ℝ≥0 × Couplings d, (p.1 : ℝ) ≤ T →
      |(∫ ω, f ω ∂(quenchAtTime β p.1 p.2 : Measure (Spins d))) -
        regionExpectation β p.2 p.1 (box d N) f_r| < ε / 3 := by
    intro p hpT
    have h1 : |(∫ ω, f ω ∂(quenchAtTime β p.1 p.2 : Measure (Spins d))) -
        (∫ ω, f_r ω ∂(quenchAtTime β p.1 p.2 : Measure (Spins d)))| ≤ ε / 6 := by
      rw [← integral_sub (f.integrable _) ((continuous_of_dependsOn hf_r_dep).integrable_of_hasCompactSupport
        (HasCompactSupport.of_compactSpace _))]
      calc
        |∫ ω, (f ω - f_r ω) ∂(quenchAtTime β p.1 p.2 : Measure (Spins d))|
            ≤ ∫ ω, |f ω - f_r ω| ∂(quenchAtTime β p.1 p.2 : Measure (Spins d)) := by
          simpa [Real.norm_eq_abs] using
            norm_integral_le_integral_norm (μ := (quenchAtTime β p.1 p.2 : Measure (Spins d)))
              (fun ω => f ω - f_r ω)
        _ ≤ ∫ _ω, (ε / 6) ∂(quenchAtTime β p.1 p.2 : Measure (Spins d)) :=
          integral_mono_of_nonneg (ae_of_all _ fun _ => abs_nonneg _)
            (integrable_const _) (ae_of_all _ hf_r_approx)
        _ = ε / 6 := by simp
    have h2 : |(∫ ω, f_r ω ∂(quenchAtTime β p.1 p.2 : Measure (Spins d))) -
        regionExpectation β p.2 p.1 (box d N) f_r| < ε / 6 := by
      have hle := abs_integral_quenchAtTime_sub_regionExpectation_le (β := β) (J := p.2) (t := p.1)
        (box_mono (by omega : r ≤ N)) hf_r_dep (norm_nonneg f) hf_r_bound (R := R)
        (fun y hy z hz => box_l1Dist_gt_of_mem_sdiff (le_refl _) hy hz)
      have hmono : (2 * ‖f‖ * ((box d r).card : ℝ)) * (1 + (p.1 : ℝ)) * fspTail d (p.1 : ℝ) R ≤
          (2 * ‖f‖ * ((box d r).card : ℝ)) * (1 + T) * fspTail d T R := by
        have hfnn : 0 ≤ fspTail d (p.1 : ℝ) R := fspTail_nonneg d p.1.coe_nonneg R
        gcongr
        exact fspTail_mono_time d p.1.coe_nonneg hpT R
      exact (hle.trans hmono).trans_lt hR
    calc
      |(∫ ω, f ω ∂(quenchAtTime β p.1 p.2 : Measure (Spins d))) -
          regionExpectation β p.2 p.1 (box d N) f_r|
          ≤ |(∫ ω, f ω ∂(quenchAtTime β p.1 p.2 : Measure (Spins d))) -
              (∫ ω, f_r ω ∂(quenchAtTime β p.1 p.2 : Measure (Spins d)))| +
            |(∫ ω, f_r ω ∂(quenchAtTime β p.1 p.2 : Measure (Spins d))) -
              regionExpectation β p.2 p.1 (box d N) f_r| := abs_sub_le _ _ _
      _ < ε / 6 + ε / 6 := add_lt_add_of_le_of_lt h1 h2
      _ = ε / 3 := by ring
  filter_upwards [Filter.inter_mem hnhds1 hnhds2] with p ⟨hp1, hp2⟩
  rw [Real.dist_eq]
  have ha := happrox_p p hp1
  have hb := happrox_p p₀ (by simp [T])
  have htri : |(∫ ω, f ω ∂(quenchAtTime β p.1 p.2 : Measure (Spins d))) -
      (∫ ω, f ω ∂(quenchAtTime β p₀.1 p₀.2 : Measure (Spins d)))| ≤
      |(∫ ω, f ω ∂(quenchAtTime β p.1 p.2 : Measure (Spins d))) -
        regionExpectation β p.2 p.1 (box d N) f_r| +
      |regionExpectation β p.2 p.1 (box d N) f_r -
        regionExpectation β p₀.2 p₀.1 (box d N) f_r| +
      |regionExpectation β p₀.2 p₀.1 (box d N) f_r -
        (∫ ω, f ω ∂(quenchAtTime β p₀.1 p₀.2 : Measure (Spins d)))| := by
    linarith [abs_sub_le (∫ ω, f ω ∂(quenchAtTime β p.1 p.2 : Measure (Spins d)))
        (regionExpectation β p.2 p.1 (box d N) f_r)
        (∫ ω, f ω ∂(quenchAtTime β p₀.1 p₀.2 : Measure (Spins d))),
      abs_sub_le (regionExpectation β p.2 p.1 (box d N) f_r)
        (regionExpectation β p₀.2 p₀.1 (box d N) f_r)
        (∫ ω, f ω ∂(quenchAtTime β p₀.1 p₀.2 : Measure (Spins d)))]
  rw [abs_sub_comm (regionExpectation β p₀.2 p₀.1 (box d N) f_r)] at htri
  change |regionExpectation β p.2 p.1 (box d N) f_r -
      regionExpectation β p₀.2 p₀.1 (box d N) f_r| < ε / 3 at hp2
  linarith

private lemma continuous_quenchAtTime (β : ℝ) (t : ℝ≥0) :
    Continuous (quenchAtTime (d := d) β t) := by
  change Continuous ((fun p : ℝ≥0 × Couplings d => quenchAtTime (d := d) β p.1 p.2) ∘
    (fun J : Couplings d => (t, J)))
  exact (continuous_quenchAtTime_joint (d := d) β).comp (continuous_const.prodMk continuous_id)

private def canonicalQuench (β : ℝ) : Quench d β where
  atTime := quenchAtTime β
  measurable_atTime t := (continuous_quenchAtTime β t).measurable
  tendsto_cylinder t J region a := by
    have hlim := tendsto_regionExpectation_quenchAtTime β t J (continuous_cylinderIndicator region a)
    rwa [integral_cylinderIndicator] at hlim

private lemma integral_quenchAtTime_shift (β : ℝ) (t : ℝ≥0) (J : Couplings d) (z : Site d)
    {B : Finset (Site d)} {f : Spins d → ℝ} (hdep : DependsOn B f) :
    (∫ ω, f (shiftSpins z ω) ∂(quenchAtTime β t J : Measure (Spins d))) =
      ∫ ω, f ω ∂(quenchAtTime β t (shiftCouplings z J) : Measure (Spins d)) := by
  obtain ⟨r, hr⟩ := exists_box_superset B
  have hdep_r : DependsOn (box d r) f := dependsOn_mono hr hdep
  have hdep_shift : DependsOn (shiftRegion z (box d r)) (fun ω => f (shiftSpins z ω)) := by
    intro ω ω' h
    refine hdep_r _ _ fun x hx => ?_
    exact h (x + z) (by rw [mem_shiftRegion_iff]; simp [hx])
  let M : ℝ := (Finset.univ : Finset (Pattern (box d r))).sup' Finset.univ_nonempty
    (fun c => |f (replace (box d r) c (fun _ => true))|)
  have hM0 : 0 ≤ M := (abs_nonneg _).trans (Finset.le_sup'
    (fun c => |f (replace (box d r) c (fun _ => true))|) (Finset.mem_univ (fun _ => true)))
  have hM : ∀ ω : Spins d, |f ω| ≤ M := fun ω => by
    have heq : f ω = f (replace (box d r) (fun x => ω x.1) (fun _ => true)) :=
      hdep_r ω _ fun x hx => by simp [replace, hx]
    rw [heq]
    exact Finset.le_sup' (fun c => |f (replace (box d r) c (fun _ => true))|) (Finset.mem_univ _)
  have hlim1 : Tendsto (fun R : ℕ => regionExpectation β (shiftCouplings z J) t (box d (r + R + 1)) f)
      atTop (𝓝 (∫ ω, f ω ∂(quenchAtTime β t (shiftCouplings z J) : Measure (Spins d)))) :=
    (tendsto_regionExpectation_quenchAtTime β t (shiftCouplings z J)
      (continuous_of_dependsOn hdep_r)).comp
      (((tendsto_add_atTop_nat 1).comp (tendsto_add_atTop_nat r)).congr fun R => by dsimp; omega)
  have hlim2 : Tendsto (fun R : ℕ =>
      regionExpectation β J t (shiftRegion z (box d (r + R + 1))) (fun ω => f (shiftSpins z ω)))
      atTop (𝓝 (∫ ω, f (shiftSpins z ω) ∂(quenchAtTime β t J : Measure (Spins d)))) := by
    rw [Metric.tendsto_nhds]
    intro ε hε
    have htail : Tendsto (fun R : ℕ =>
        (2 * M * ((shiftRegion z (box d r)).card : ℝ)) * (1 + (t : ℝ)) * fspTail d (t : ℝ) R)
        atTop (𝓝 0) := by
      simpa using (tendsto_fspTail d (t : ℝ)).const_mul
        ((2 * M * ((shiftRegion z (box d r)).card : ℝ)) * (1 + (t : ℝ)))
    filter_upwards [(tendsto_order.mp htail).2 ε hε] with R hR
    rw [Real.dist_eq, abs_sub_comm]
    have hsub : shiftRegion z (box d r) ⊆ shiftRegion z (box d (r + R + 1)) := by
      intro x hx
      rw [mem_shiftRegion_iff] at hx ⊢
      exact box_mono (by omega : r ≤ r + R + 1) hx
    have hdist : ∀ y : Site d, y ∉ shiftRegion z (box d (r + R + 1)) →
        ∀ w ∈ shiftRegion z (box d r), R < l1Dist y w := by
      intro y hy w hw
      rw [mem_shiftRegion_iff] at hy hw
      have hEq : l1Dist y w = l1Dist (y - z) (w - z) := by
        simp [l1Dist]
      rw [hEq]
      exact box_l1Dist_gt_of_mem_sdiff (le_refl _) hy hw
    have hle := abs_integral_quenchAtTime_sub_regionExpectation_le (β := β) (J := J) (t := t)
      hsub hdep_shift hM0 (fun ω => hM (shiftSpins z ω)) hdist
    exact hle.trans_lt hR
  have hEqFun : (fun R : ℕ => regionExpectation β (shiftCouplings z J) t (box d (r + R + 1)) f) =
      (fun R : ℕ => regionExpectation β J t (shiftRegion z (box d (r + R + 1))) (fun ω => f (shiftSpins z ω))) :=
    funext fun R => regionExpectation_shift β J z t (box d (r + R + 1)) f
  rw [hEqFun] at hlim1
  exact tendsto_nhds_unique hlim2 hlim1

end FiniteSpeedAndQuench

/-! ### Section 4: Relative entropy dissipation and time-integrated single-site defect bound -/

section EntropyDissipation

private lemma bernoulli_slope {p : ℝ} (hp0 : 0 < p) (hp1 : p < 1) :
    4 ≤ 1 / (p * (1 - p)) := by
  rw [le_div_iff₀ (mul_pos hp0 (sub_pos.mpr hp1))]
  nlinarith [sq_nonneg (2 * p - 1)]

private lemma bernoulli_log_odds_ineq {p r : ℝ} (hp0 : 0 < p) (hp1 : p < 1)
    (hr0 : 0 < r) (hr1 : r < 1) :
    4 * (p - r) ^ 2 ≤ (p - r) * (Real.log (p / (1 - p)) - Real.log (r / (1 - r))) := by
  have hcase : ∀ u v : ℝ, 0 < u → u < v → v < 1 →
      4 * (v - u) ^ 2 ≤ (v - u) * (Real.log (v / (1 - v)) - Real.log (u / (1 - u))) := by
    intro u v hu0 huv hv1
    let g : ℝ → ℝ := fun x => Real.log x - Real.log (1 - x)
    have hg_eq : ∀ x : ℝ, 0 < x → x < 1 → Real.log (x / (1 - x)) = g x := fun x hx0 hx1 =>
      Real.log_div hx0.ne' (sub_pos.mpr hx1).ne'
    have hg_deriv : ∀ x ∈ Set.Ioo u v, HasDerivAt g (1 / (x * (1 - x))) x := by
      intro x hx
      have hx0 : 0 < x := hu0.trans hx.1
      have hx1 : x < 1 := hx.2.trans hv1
      have h1 : HasDerivAt Real.log (1 / x) x := by simpa [one_div] using Real.hasDerivAt_log hx0.ne'
      have h2 : HasDerivAt (fun y : ℝ => Real.log (1 - y)) (-(1 / (1 - x))) x := by
        have hsub : HasDerivAt (fun y : ℝ => 1 - y) (-1) x :=
          ((hasDerivAt_const x (1 : ℝ)).sub (hasDerivAt_id x)).congr_deriv (by norm_num)
        have hcomp := (Real.hasDerivAt_log (sub_pos.mpr hx1).ne').comp x hsub
        refine hcomp.congr_deriv ?_
        field_simp [(sub_pos.mpr hx1).ne']
      refine (h1.sub h2).congr_deriv ?_
      have hxne : x ≠ 0 := hx0.ne'
      have h1xne : 1 - x ≠ 0 := (sub_pos.mpr hx1).ne'
      field_simp [hxne, h1xne]
      ring
    have hg_cont : ContinuousOn g (Set.Icc u v) := by
      intro x hx
      have hx0 : 0 < x := hu0.trans_le hx.1
      have hx1 : x < 1 := hx.2.trans_lt hv1
      have h1 : ContinuousAt Real.log x := Real.continuousAt_log hx0.ne'
      have h2 : ContinuousAt (fun y : ℝ => Real.log (1 - y)) x :=
        (Real.continuousAt_log (sub_pos.mpr hx1).ne').comp (continuous_const.sub continuous_id).continuousAt
      exact (h1.sub h2).continuousWithinAt
    obtain ⟨c, hc, hslope⟩ := exists_hasDerivAt_eq_slope g (fun x => 1 / (x * (1 - x))) huv hg_cont hg_deriv
    have hc0 : 0 < c := hu0.trans hc.1
    have hc1 : c < 1 := hc.2.trans hv1
    have h4 : 4 ≤ (g v - g u) / (v - u) := by
      rw [← hslope]
      exact bernoulli_slope hc0 hc1
    have hvu : 0 < v - u := sub_pos.mpr huv
    have hmul : 4 * (v - u) ≤ g v - g u := (le_div_iff₀ hvu).mp h4
    rw [hg_eq v (hu0.trans huv) hv1, hg_eq u hu0 (huv.trans hv1)]
    nlinarith
  rcases lt_trichotomy r p with hrp | rfl | hpr
  · exact hcase r p hr0 hrp hp1
  · simp
  · have h := hcase p r hp0 hpr hr1
    nlinarith

private lemma blockProbability_flip_ratio (β : ℝ) (J : Couplings d) (Λ : Finset (Site d))
    (ω : Spins d) (a : Pattern Λ) (x : Λ) :
    blockProbability β J Λ ω a * siteProbability β J (replace Λ a ω) x.1 (!(a x)) =
      blockProbability β J Λ ω (Function.update a x (!(a x))) *
        siteProbability β J (replace Λ (Function.update a x (!(a x))) ω) x.1 (a x) := by
  let b : Pattern Λ := Function.update a x (!(a x))
  have hagree_nb : ∀ y ∈ neighborFinset x.1, replace Λ a ω y = replace Λ b ω y := by
    intro y hy
    have hnb : IsNeighbor x.1 y := mem_neighborFinset.mp hy
    have hyx : y ≠ x.1 := fun h => not_isNeighbor_self x.1 (h ▸ hnb)
    by_cases hyΛ : y ∈ Λ
    · have hne : (⟨y, hyΛ⟩ : Λ) ≠ x := fun h => hyx (congr_arg Subtype.val h)
      simp [b, replace, hyΛ, Function.update_of_ne hne]
    · simp [replace, hyΛ]
  have hden_site :
      (∑ c : Pattern ({x.1} : Finset (Site d)),
          boltzmannWeight β J {x.1} (replace {x.1} c (replace Λ a ω))) =
      ∑ c : Pattern ({x.1} : Finset (Site d)),
          boltzmannWeight β J {x.1} (replace {x.1} c (replace Λ b ω)) := by
    refine Finset.sum_congr rfl fun c _ => ?_
    unfold boltzmannWeight
    congr 2
    refine Finset.sum_congr rfl fun e he => ?_
    rw [mem_touchingBonds_iff] at he
    rcases he with h1 | h2
    · rw [Finset.mem_singleton] at h1
      have hnb : e.1 + step e.2 ∈ neighborFinset x.1 := by
        rw [mem_neighborFinset]; exact ⟨e.2, Or.inl (by rw [h1])⟩
      have hne : e.1 + step e.2 ∉ ({x.1} : Finset (Site d)) := by
        rw [Finset.mem_singleton]
        intro hc; rw [h1] at hc; exact step_ne_zero e.2 (by simpa using sub_eq_zero.mpr hc)
      rw [replace_of_mem (Finset.mem_singleton.mpr h1),
        replace_of_mem (Finset.mem_singleton.mpr h1),
        replace_of_notMem hne, replace_of_notMem hne, hagree_nb _ hnb]
    · rw [Finset.mem_singleton] at h2
      have hnb : e.1 ∈ neighborFinset x.1 := by
        rw [mem_neighborFinset]; exact ⟨e.2, Or.inr (eq_sub_of_add_eq h2)⟩
      have hne : e.1 ∉ ({x.1} : Finset (Site d)) := by
        rw [Finset.mem_singleton]
        intro hc; rw [hc] at h2; exact step_ne_zero e.2 (by simpa using sub_eq_zero.mpr h2)
      rw [replace_of_notMem hne, replace_of_notMem hne,
        replace_of_mem (Finset.mem_singleton.mpr h2),
        replace_of_mem (Finset.mem_singleton.mpr h2), hagree_nb _ hnb]
  have hrep1 : replace {x.1} (fun _ => !(a x)) (replace Λ a ω) = replace Λ b ω :=
    replace_update_singleton a x (!(a x)) ω
  have hrep2 : replace {x.1} (fun _ => a x) (replace Λ b ω) = replace Λ a ω := by
    rw [replace_update_singleton b x (a x) ω]
    congr 1
    funext y
    by_cases hy : y = x
    · subst hy; simp
    · simp [b, Function.update_of_ne hy]
  unfold siteProbability
  unfold blockProbability
  rw [← hden_site, div_mul_div_comm, div_mul_div_comm]
  congr 1
  rw [hrep1, hrep2]
  unfold boltzmannWeight
  rw [← Real.exp_add, ← Real.exp_add, ← mul_add, ← mul_add]
  congr 2
  have hsub : touchingBonds ({x.1} : Finset (Site d)) ⊆ touchingBonds Λ :=
    touchingBonds_mono (Finset.singleton_subset_iff.mpr x.2)
  have hsplit : ∀ ω' : Spins d,
      (∑ e ∈ touchingBonds Λ, J e * spin (ω' e.1) * spin (ω' (e.1 + step e.2))) =
      (∑ e ∈ touchingBonds {x.1}, J e * spin (ω' e.1) * spin (ω' (e.1 + step e.2))) +
      (∑ e ∈ touchingBonds Λ \ touchingBonds {x.1},
        J e * spin (ω' e.1) * spin (ω' (e.1 + step e.2))) := fun ω' =>
    (Finset.sum_sdiff hsub).symm.trans (add_comm _ _)
  rw [hsplit (replace Λ a ω), hsplit (replace Λ b ω)]
  have hrest :
      (∑ e ∈ touchingBonds Λ \ touchingBonds {x.1},
          J e * spin (replace Λ a ω e.1) * spin (replace Λ a ω (e.1 + step e.2))) =
      ∑ e ∈ touchingBonds Λ \ touchingBonds {x.1},
          J e * spin (replace Λ b ω e.1) * spin (replace Λ b ω (e.1 + step e.2)) := by
    refine Finset.sum_congr rfl fun e he => ?_
    rw [Finset.mem_sdiff] at he
    have hnot := he.2
    rw [mem_touchingBonds_iff] at hnot
    simp only [Finset.mem_singleton, not_or] at hnot
    have h1 : replace Λ a ω e.1 = replace Λ b ω e.1 := by
      by_cases hm : e.1 ∈ Λ
      · have hne : (⟨e.1, hm⟩ : Λ) ≠ x := fun hc => hnot.1 (congr_arg Subtype.val hc)
        simp [b, replace, hm, Function.update_of_ne hne]
      · simp [replace, hm]
    have h2 : replace Λ a ω (e.1 + step e.2) = replace Λ b ω (e.1 + step e.2) := by
      by_cases hm : e.1 + step e.2 ∈ Λ
      · have hne : (⟨e.1 + step e.2, hm⟩ : Λ) ≠ x := fun hc => hnot.2 (congr_arg Subtype.val hc)
        simp [b, replace, hm, Function.update_of_ne hne]
      · simp [replace, hm]
    rw [h1, h2]
  rw [hrest]
  ring

private lemma blockProbability_site_cond (β : ℝ) (J : Couplings d) (Λ : Finset (Site d))
    (ω : Spins d) (a : Pattern Λ) (x : Λ) (hax : a x = true) :
    blockProbability β J Λ ω a /
      (blockProbability β J Λ ω a + blockProbability β J Λ ω (Function.update a x false)) =
      siteProbability β J (replace Λ a ω) x.1 true := by
  let b : Pattern Λ := Function.update a x false
  have hb_eq : Function.update a x (!(a x)) = b := by simp [b, hax]
  have hbal := blockProbability_flip_ratio β J Λ ω a x
  rw [hb_eq, hax] at hbal
  simp only [Bool.not_true] at hbal
  have hsite_eq : siteProbability β J (replace Λ b ω) x.1 true =
      siteProbability β J (replace Λ a ω) x.1 true := by
    refine siteProbability_congr_neighbors β J (fun y hy => ?_) true
    have hnb : IsNeighbor x.1 y := mem_neighborFinset.mp hy
    have hyx : y ≠ x.1 := fun h => not_isNeighbor_self x.1 (h ▸ hnb)
    by_cases hyΛ : y ∈ Λ
    · have hne : (⟨y, hyΛ⟩ : Λ) ≠ x := fun h => hyx (congr_arg Subtype.val h)
      simp [b, replace, hyΛ, Function.update_of_ne hne]
    · simp [replace, hyΛ]
  rw [hsite_eq] at hbal
  have hsum1 := siteProbability_true_add_false β J (replace Λ a ω) x.1
  have hden_pos : 0 < blockProbability β J Λ ω a + blockProbability β J Λ ω b :=
    add_pos (blockProbability_pos _ _ _ _ _) (blockProbability_pos _ _ _ _ _)
  change blockProbability β J Λ ω a /
      (blockProbability β J Λ ω a + blockProbability β J Λ ω b) =
      siteProbability β J (replace Λ a ω) x.1 true
  rw [div_eq_iff hden_pos.ne']
  have hfalse : siteProbability β J (replace Λ a ω) x.1 false =
      1 - siteProbability β J (replace Λ a ω) x.1 true := by linarith [hsum1]
  rw [hfalse] at hbal
  dsimp only [b] at hbal ⊢
  linarith

private lemma boxGenerator_detailed_balance (β : ℝ) (J : Couplings d) (Λ : Finset (Site d))
    (a b : Pattern Λ) :
    blockProbability β J Λ (fun _ => true) a * boxGenerator β J Λ a b =
      blockProbability β J Λ (fun _ => true) b * boxGenerator β J Λ b a := by
  by_cases hab : a = b
  · subst hab; rfl
  · have hba : b ≠ a := Ne.symm hab
    unfold boxGenerator
    rw [ite_eq_right_iff.mpr (fun h => absurd h hab),
      ite_eq_right_iff.mpr (fun h => absurd h hba), sub_zero, sub_zero,
      Finset.mul_sum, Finset.mul_sum]
    refine Finset.sum_congr rfl fun x _ => ?_
    have hiff : Function.update a x (b x) = b ↔ Function.update b x (a x) = a := by
      constructor
      · intro hu; funext y
        by_cases hy : y = x
        · subst hy; simp
        · have := congr_fun hu y; rw [Function.update_of_ne hy] at this ⊢; exact this.symm
      · intro hu; funext y
        by_cases hy : y = x
        · subst hy; simp
        · have := congr_fun hu y; rw [Function.update_of_ne hy] at this ⊢; exact this.symm
    by_cases hu : Function.update a x (b x) = b
    · have hu' : Function.update b x (a x) = a := hiff.mp hu
      rw [ite_eq_left_iff.mpr (fun hn => absurd hu hn),
        ite_eq_left_iff.mpr (fun hn => absurd hu' hn)]
      have hne_x : b x ≠ a x := by
        intro heq
        apply hab
        rw [← hu, heq, Function.update_eq_self]
      have hbx : b x = !(a x) := by
        cases h1 : a x <;> cases h2 : b x <;> simp_all
      have hb_eq : b = Function.update a x (!(a x)) := by
        rw [← hu, hbx]
      rw [hbx, hb_eq]
      exact blockProbability_flip_ratio β J Λ (fun _ => true) a x
    · have hu' : ¬ Function.update b x (a x) = a := fun h => hu (hiff.mpr h)
      simp [hu, hu']

private def boxDensity (β : ℝ) (J : Couplings d) (Λ : Finset (Site d)) (t : ℝ) (a : Pattern Λ) : ℝ :=
  (∑ init : Pattern Λ, NormedSpace.exp (t • boxGenerator β J Λ) init a) /
    (Fintype.card (Pattern Λ) : ℝ)

private lemma boxDensity_eq_boxSpinWeight (β : ℝ) (J : Couplings d) (Λ : Finset (Site d))
    (t : ℝ≥0) (a : Pattern Λ) :
    boxDensity β J Λ (t : ℝ) a = boxSpinWeight β J t Λ a := rfl

private lemma boxDensity_pos (β : ℝ) (J : Couplings d) (Λ : Finset (Site d)) {t : ℝ}
    (ht : 0 ≤ t) (a : Pattern Λ) : 0 < boxDensity β J Λ t a := by
  unfold boxDensity
  refine div_pos ?_ (by positivity)
  have hle : NormedSpace.exp (t • boxGenerator β J Λ) a a ≤
      ∑ init : Pattern Λ, NormedSpace.exp (t • boxGenerator β J Λ) init a :=
    Finset.single_le_sum (f := fun init => NormedSpace.exp (t • boxGenerator β J Λ) init a)
      (fun init _ => exp_boxGenerator_nonneg β J Λ ht init a) (Finset.mem_univ a)
  have hdiag : Real.exp (-(t * (Λ.card : ℝ))) ≤ NormedSpace.exp (t • boxGenerator β J Λ) a a :=
    exp_subGenerator_diag_pos β J (Finset.Subset.refl Λ) ht a
  exact (Real.exp_pos _).trans_le (hdiag.trans hle)

private lemma sum_boxDensity (β : ℝ) (J : Couplings d) (Λ : Finset (Site d)) (t : ℝ) :
    ∑ a : Pattern Λ, boxDensity β J Λ t a = 1 := by
  unfold boxDensity
  rw [← Finset.sum_div, Finset.sum_comm]
  simp_rw [exp_boxGenerator_rowSum]
  simp

private lemma boxDensity_zero (β : ℝ) (J : Couplings d) (Λ : Finset (Site d)) (a : Pattern Λ) :
    boxDensity β J Λ 0 a = 1 / (Fintype.card (Pattern Λ) : ℝ) := by
  unfold boxDensity
  simp [Matrix.one_apply]

set_option backward.isDefEq.respectTransparency false in
private lemma hasDerivAt_boxDensity (β : ℝ) (J : Couplings d) (Λ : Finset (Site d)) (t : ℝ)
    (b : Pattern Λ) :
    HasDerivAt (fun s : ℝ => boxDensity β J Λ s b)
      (∑ a : Pattern Λ, boxDensity β J Λ t a * boxGenerator β J Λ a b) t := by
  open scoped Matrix.Norms.Operator in
  have hexp := matrix_hasDerivAt_exp_smul (boxGenerator β J Λ) t
  let φ : Matrix (Pattern Λ) (Pattern Λ) ℝ →L[ℝ] ℝ :=
    LinearMap.toContinuousLinearMap
      { toFun := fun M => (∑ init : Pattern Λ, M init b) / (Fintype.card (Pattern Λ) : ℝ)
        map_add' := fun M N => by simp [Finset.sum_add_distrib, add_div]
        map_smul' := fun c M => by simp [← Finset.mul_sum, mul_div_assoc] }
  have hcomp := φ.hasFDerivAt.comp_hasDerivAt t hexp
  refine hcomp.congr_deriv ?_
  change (∑ init : Pattern Λ, (NormedSpace.exp (t • boxGenerator β J Λ) * boxGenerator β J Λ) init b) /
      (Fintype.card (Pattern Λ) : ℝ) = _
  simp_rw [Matrix.mul_apply]
  rw [Finset.sum_comm, Finset.sum_div]
  refine Finset.sum_congr rfl fun a _ => ?_
  rw [← Finset.sum_mul, mul_div_right_comm]
  rfl

private lemma sum_deriv_boxDensity (β : ℝ) (J : Couplings d) (Λ : Finset (Site d)) (t : ℝ) :
    ∑ b : Pattern Λ, ∑ a : Pattern Λ, boxDensity β J Λ t a * boxGenerator β J Λ a b = 0 := by
  rw [Finset.sum_comm]
  refine Finset.sum_eq_zero fun a _ => ?_
  rw [← Finset.mul_sum, ← subGenerator_self, subGenerator_rowSum, mul_zero]

private def boxRelEnt (β : ℝ) (J : Couplings d) (Λ : Finset (Site d)) (t : ℝ) : ℝ :=
  ∑ a : Pattern Λ, boxDensity β J Λ t a *
    Real.log (boxDensity β J Λ t a / blockProbability β J Λ (fun _ => true) a)

private lemma boxRelEnt_nonneg (β : ℝ) (J : Couplings d) (Λ : Finset (Site d)) {t : ℝ}
    (ht : 0 ≤ t) : 0 ≤ boxRelEnt β J Λ t := by
  unfold boxRelEnt
  have hterm : ∀ a : Pattern Λ,
      boxDensity β J Λ t a - blockProbability β J Λ (fun _ => true) a ≤
        boxDensity β J Λ t a *
          Real.log (boxDensity β J Λ t a / blockProbability β J Λ (fun _ => true) a) := by
    intro a
    have hρ : 0 < boxDensity β J Λ t a := boxDensity_pos β J Λ ht a
    have hπ : 0 < blockProbability β J Λ (fun _ => true) a := blockProbability_pos _ _ _ _ _
    have hlog := Real.log_le_sub_one_of_pos (div_pos hπ hρ)
    have hneg : Real.log (blockProbability β J Λ (fun _ => true) a / boxDensity β J Λ t a) =
        -Real.log (boxDensity β J Λ t a / blockProbability β J Λ (fun _ => true) a) := by
      rw [← Real.log_inv, inv_div]
    rw [hneg] at hlog
    have hmul := mul_le_mul_of_nonneg_left (neg_le_neg hlog) hρ.le
    rw [neg_neg] at hmul
    calc
      boxDensity β J Λ t a - blockProbability β J Λ (fun _ => true) a
          = boxDensity β J Λ t a *
              -(blockProbability β J Λ (fun _ => true) a / boxDensity β J Λ t a - 1) := by
        field_simp [hρ.ne']
        ring
      _ ≤ boxDensity β J Λ t a *
            Real.log (boxDensity β J Λ t a / blockProbability β J Λ (fun _ => true) a) := hmul
  calc
    (0 : ℝ) = (∑ a : Pattern Λ, boxDensity β J Λ t a) -
        ∑ a : Pattern Λ, blockProbability β J Λ (fun _ => true) a := by
      rw [sum_boxDensity, sum_blockProbability, sub_self]
    _ = ∑ a : Pattern Λ, (boxDensity β J Λ t a - blockProbability β J Λ (fun _ => true) a) := by
      rw [Finset.sum_sub_distrib]
    _ ≤ boxRelEnt β J Λ t := Finset.sum_le_sum fun a _ => hterm a

private lemma sum_touchingBonds_energy_eq_zero (J : Couplings d) (Λ : Finset (Site d)) :
    ∑ a : Pattern Λ, ∑ e ∈ touchingBonds Λ,
      J e * spin (replace Λ a (fun _ => true) e.1) *
        spin (replace Λ a (fun _ => true) (e.1 + step e.2)) = 0 := by
  rw [Finset.sum_comm]
  refine Finset.sum_eq_zero fun e he => ?_
  rw [mem_touchingBonds_iff] at he
  have hne_end : e.1 ≠ e.1 + step e.2 := by
    intro hc; exact step_ne_zero e.2 (by simpa using sub_eq_zero.mpr hc.symm)
  have hflip_zero : ∀ x : Λ,
      (x.1 = e.1 ∧ x.1 ≠ e.1 + step e.2) ∨ (x.1 = e.1 + step e.2 ∧ x.1 ≠ e.1) →
      ∑ a : Pattern Λ,
        J e * spin (replace Λ a (fun _ => true) e.1) *
          spin (replace Λ a (fun _ => true) (e.1 + step e.2)) = 0 := by
    intro x hx
    let flip : Pattern Λ ≃ Pattern Λ :=
      { toFun := fun a => Function.update a x (!(a x))
        invFun := fun a => Function.update a x (!(a x))
        left_inv := fun a => by
          funext y; by_cases hy : y = x
          · subst hy; simp
          · simp [Function.update_of_ne hy]
        right_inv := fun a => by
          funext y; by_cases hy : y = x
          · subst hy; simp
          · simp [Function.update_of_ne hy] }
    have hneg : ∀ a : Pattern Λ,
        J e * spin (replace Λ (flip a) (fun _ => true) e.1) *
            spin (replace Λ (flip a) (fun _ => true) (e.1 + step e.2)) =
        -(J e * spin (replace Λ a (fun _ => true) e.1) *
            spin (replace Λ a (fun _ => true) (e.1 + step e.2))) := by
      intro a
      rcases hx with ⟨h1, h2⟩ | ⟨h1, h2⟩
      · have hs1 : replace Λ (flip a) (fun _ => true) e.1 = !(replace Λ a (fun _ => true) e.1) := by
          rw [← h1]; simp [flip, replace, x.2]
        have hs2 : replace Λ (flip a) (fun _ => true) (e.1 + step e.2) =
            replace Λ a (fun _ => true) (e.1 + step e.2) := by
          by_cases hm : e.1 + step e.2 ∈ Λ
          · have hne : (⟨e.1 + step e.2, hm⟩ : Λ) ≠ x := fun hc => h2 (congr_arg Subtype.val hc).symm
            simp [flip, replace, hm, Function.update_of_ne hne]
          · simp [replace, hm]
        rw [hs1, hs2, spin_not]; ring
      · have hs1 : replace Λ (flip a) (fun _ => true) e.1 = replace Λ a (fun _ => true) e.1 := by
          by_cases hm : e.1 ∈ Λ
          · have hne : (⟨e.1, hm⟩ : Λ) ≠ x := fun hc => h2 (congr_arg Subtype.val hc).symm
            simp [flip, replace, hm, Function.update_of_ne hne]
          · simp [replace, hm]
        have hs2 : replace Λ (flip a) (fun _ => true) (e.1 + step e.2) =
            !(replace Λ a (fun _ => true) (e.1 + step e.2)) := by
          rw [← h1]; simp [flip, replace, x.2]
        rw [hs1, hs2, spin_not]; ring
    have hsum_eq : (∑ a : Pattern Λ,
        J e * spin (replace Λ a (fun _ => true) e.1) *
          spin (replace Λ a (fun _ => true) (e.1 + step e.2))) =
        -(∑ a : Pattern Λ,
        J e * spin (replace Λ a (fun _ => true) e.1) *
          spin (replace Λ a (fun _ => true) (e.1 + step e.2))) := by
      conv_lhs => rw [← Equiv.sum_comp flip]
      simp_rw [hneg, Finset.sum_neg_distrib]
    linarith
  rcases he with h1 | h2
  · exact hflip_zero ⟨e.1, h1⟩ (Or.inl ⟨rfl, hne_end⟩)
  · exact hflip_zero ⟨e.1 + step e.2, h2⟩ (Or.inr ⟨rfl, hne_end.symm⟩)

private lemma boxRelEnt_zero (β : ℝ) (J : Couplings d) (Λ : Finset (Site d)) :
    boxRelEnt β J Λ 0 =
      Real.log ((∑ b : Pattern Λ, boltzmannWeight β J Λ (replace Λ b (fun _ => true))) /
        (Fintype.card (Pattern Λ) : ℝ)) := by
  unfold boxRelEnt
  let N : ℝ := Fintype.card (Pattern Λ)
  let Z : ℝ := ∑ b : Pattern Λ, boltzmannWeight β J Λ (replace Λ b (fun _ => true))
  have hNpos : 0 < N := by positivity
  have hZpos : 0 < Z := sum_boltzmannWeight_pos β J Λ (fun _ => true)
  have hterm : ∀ a : Pattern Λ,
      boxDensity β J Λ 0 a *
        Real.log (boxDensity β J Λ 0 a / blockProbability β J Λ (fun _ => true) a) =
      (1 / N) * (Real.log (Z / N) - β * ∑ e ∈ touchingBonds Λ,
        J e * spin (replace Λ a (fun _ => true) e.1) *
          spin (replace Λ a (fun _ => true) (e.1 + step e.2))) := by
    intro a
    rw [boxDensity_zero]
    congr 1
    unfold blockProbability
    have hbw_pos : 0 < boltzmannWeight β J Λ (replace Λ a (fun _ => true)) :=
      boltzmannWeight_pos _ _ _ _
    have hdiv : (1 / N) / (boltzmannWeight β J Λ (replace Λ a (fun _ => true)) / Z) =
        (Z / N) / boltzmannWeight β J Λ (replace Λ a (fun _ => true)) := by
      field_simp [hNpos.ne', hZpos.ne', hbw_pos.ne']
    rw [hdiv, Real.log_div (div_pos hZpos hNpos).ne' hbw_pos.ne']
    unfold boltzmannWeight
    rw [Real.log_exp]
  simp_rw [hterm, ← Finset.mul_sum, Finset.sum_sub_distrib, Finset.sum_const, Finset.card_univ,
    nsmul_eq_mul, ← Finset.mul_sum, sum_touchingBonds_energy_eq_zero, mul_zero, sub_zero]
  change (1 / N) * (N * Real.log (Z / N)) = Real.log (Z / N)
  field_simp [hNpos.ne']

private lemma hasDerivAt_boxRelEnt (β : ℝ) (J : Couplings d) (Λ : Finset (Site d)) {t : ℝ}
    (ht : 0 ≤ t) :
    HasDerivAt (boxRelEnt β J Λ)
      (-(1 / 2 : ℝ) * ∑ a : Pattern Λ, ∑ b : Pattern Λ,
        blockProbability β J Λ (fun _ => true) a * boxGenerator β J Λ a b *
          (boxDensity β J Λ t a / blockProbability β J Λ (fun _ => true) a -
           boxDensity β J Λ t b / blockProbability β J Λ (fun _ => true) b) *
          (Real.log (boxDensity β J Λ t a / blockProbability β J Λ (fun _ => true) a) -
           Real.log (boxDensity β J Λ t b / blockProbability β J Λ (fun _ => true) b))) t := by
  let π : Pattern Λ → ℝ := blockProbability β J Λ (fun _ => true)
  let ρ : ℝ → Pattern Λ → ℝ := fun s a => boxDensity β J Λ s a
  let ρ' : Pattern Λ → ℝ := fun b => ∑ a : Pattern Λ, ρ t a * boxGenerator β J Λ a b
  have hterm : ∀ b : Pattern Λ,
      HasDerivAt (fun s : ℝ => ρ s b * Real.log (ρ s b / π b))
        (ρ' b * Real.log (ρ t b / π b) + ρ' b) t := by
    intro b
    have hρb : HasDerivAt (fun s : ℝ => ρ s b) (ρ' b) t := hasDerivAt_boxDensity β J Λ t b
    have hpos : 0 < ρ t b := boxDensity_pos β J Λ ht b
    have hπpos : 0 < π b := blockProbability_pos _ _ _ _ _
    have hdiv : HasDerivAt (fun s : ℝ => ρ s b / π b) (ρ' b / π b) t := hρb.div_const (π b)
    have hlog : HasDerivAt (fun s : ℝ => Real.log (ρ s b / π b))
        ((ρ' b / π b) / (ρ t b / π b)) t := hdiv.log (div_pos hpos hπpos).ne'
    refine (hρb.mul hlog).congr_deriv ?_
    field_simp [hpos.ne', hπpos.ne']
  have hsum : HasDerivAt (boxRelEnt β J Λ)
      (∑ b : Pattern Λ, (ρ' b * Real.log (ρ t b / π b) + ρ' b)) t :=
    HasDerivAt.fun_sum fun b _ => hterm b
  refine hsum.congr_deriv ?_
  rw [Finset.sum_add_distrib, show ∑ b : Pattern Λ, ρ' b = 0 from sum_deriv_boxDensity β J Λ t,
    add_zero]
  let f : Pattern Λ → ℝ := fun a => ρ t a / π a
  have hρ_eq : ∀ a : Pattern Λ, ρ t a = π a * f a := fun a =>
    (mul_div_cancel₀ (ρ t a) (blockProbability_pos β J Λ (fun _ => true) a).ne').symm
  have hlhs : (∑ b : Pattern Λ, ρ' b * Real.log (f b)) =
      ∑ a : Pattern Λ, ∑ b : Pattern Λ, π a * boxGenerator β J Λ a b * f a * Real.log (f b) := by
    simp only [ρ', Finset.sum_mul]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun b _ => ?_
    rw [hρ_eq a]; ring
  have hzero1 : (∑ a : Pattern Λ, ∑ b : Pattern Λ,
      π a * boxGenerator β J Λ a b * f a * Real.log (f a)) = 0 := by
    refine Finset.sum_eq_zero fun a _ => ?_
    have : (∑ b : Pattern Λ, π a * boxGenerator β J Λ a b * f a * Real.log (f a)) =
        (π a * f a * Real.log (f a)) * ∑ b : Pattern Λ, boxGenerator β J Λ a b := by
      rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun b _ => by ring
    rw [this, ← subGenerator_self, subGenerator_rowSum, mul_zero]
  have hsym1 : (∑ a : Pattern Λ, ∑ b : Pattern Λ,
      π a * boxGenerator β J Λ a b * f b * Real.log (f b)) = 0 := by
    have : (∑ a : Pattern Λ, ∑ b : Pattern Λ, π a * boxGenerator β J Λ a b * f b * Real.log (f b)) =
        ∑ a : Pattern Λ, ∑ b : Pattern Λ, π b * boxGenerator β J Λ b a * f b * Real.log (f b) := by
      refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun b _ => ?_
      rw [boxGenerator_detailed_balance]
    rw [this, Finset.sum_comm]
    exact hzero1
  have hsym2 : (∑ a : Pattern Λ, ∑ b : Pattern Λ,
      π a * boxGenerator β J Λ a b * f b * Real.log (f a)) =
      ∑ a : Pattern Λ, ∑ b : Pattern Λ, π a * boxGenerator β J Λ a b * f a * Real.log (f b) := by
    have : (∑ a : Pattern Λ, ∑ b : Pattern Λ, π a * boxGenerator β J Λ a b * f b * Real.log (f a)) =
        ∑ a : Pattern Λ, ∑ b : Pattern Λ, π b * boxGenerator β J Λ b a * f b * Real.log (f a) := by
      refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun b _ => ?_
      rw [boxGenerator_detailed_balance]
    rw [this, Finset.sum_comm]
  have hexpand : (∑ a : Pattern Λ, ∑ b : Pattern Λ,
      π a * boxGenerator β J Λ a b * (f a - f b) * (Real.log (f a) - Real.log (f b))) =
      (∑ a : Pattern Λ, ∑ b : Pattern Λ, π a * boxGenerator β J Λ a b * f a * Real.log (f a)) -
      (∑ a : Pattern Λ, ∑ b : Pattern Λ, π a * boxGenerator β J Λ a b * f a * Real.log (f b)) -
      (∑ a : Pattern Λ, ∑ b : Pattern Λ, π a * boxGenerator β J Λ a b * f b * Real.log (f a)) +
      (∑ a : Pattern Λ, ∑ b : Pattern Λ, π a * boxGenerator β J Λ a b * f b * Real.log (f b)) := by
    simp only [← Finset.sum_sub_distrib, ← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun b _ => by ring
  change ∑ b : Pattern Λ, ρ' b * Real.log (f b) =
    -(1 / 2 : ℝ) * ∑ a : Pattern Λ, ∑ b : Pattern Λ,
      π a * boxGenerator β J Λ a b * (f a - f b) * (Real.log (f a) - Real.log (f b))
  rw [hlhs, hexpand, hzero1, hsym1, hsym2]
  ring

private def boxSiteDefect (β : ℝ) (J : Couplings d) (Λ : Finset (Site d)) (t : ℝ) (x : Λ) : ℝ :=
  ∑ a : Pattern Λ,
    if a x = true then
      |boxDensity β J Λ t a -
        (boxDensity β J Λ t a + boxDensity β J Λ t (Function.update a x false)) *
          siteProbability β J (replace Λ a (fun _ => true)) x.1 true|
    else 0

private lemma boxSiteDefect_nonneg (β : ℝ) (J : Couplings d) (Λ : Finset (Site d)) (t : ℝ)
    (x : Λ) : 0 ≤ boxSiteDefect β J Λ t x :=
  Finset.sum_nonneg fun a _ => by split_ifs <;> [exact abs_nonneg _; exact le_rfl]

private lemma sum_boxDensity_pair_eq_one (β : ℝ) (J : Couplings d) (Λ : Finset (Site d))
    (t : ℝ) (x : Λ) :
    (∑ a : Pattern Λ, if a x = true then
        boxDensity β J Λ t a + boxDensity β J Λ t (Function.update a x false) else 0) = 1 := by
  conv_rhs =>
    rw [← sum_boxDensity β J Λ t,
      ← Finset.sum_filter_add_sum_filter_not (s := Finset.univ) (p := fun a : Pattern Λ => a x = true)]
  conv_lhs =>
    rw [← Finset.sum_filter, Finset.sum_add_distrib]
  congr 1
  refine Finset.sum_bij (fun (a : Pattern Λ) _ => Function.update a x false)
    (fun (a : Pattern Λ) _ => Finset.mem_filter.mpr ⟨Finset.mem_univ _, by simp⟩) ?_ ?_ ?_
  · intro a1 ha1 a2 ha2 heq
    rw [Finset.mem_filter] at ha1 ha2
    funext y
    by_cases hy : y = x
    · subst hy; rw [ha1.2, ha2.2]
    · have := congr_fun heq y; simpa [Function.update_of_ne hy] using this
  · intro b hb
    rw [Finset.mem_filter] at hb
    refine ⟨Function.update b x true, Finset.mem_filter.mpr ⟨Finset.mem_univ _, by simp⟩, ?_⟩
    funext y
    by_cases hy : y = x
    · subst hy
      have hbf : b y = false := by cases h : b y <;> simp_all
      simp [hbf]
    · simp [Function.update_of_ne hy]
  · intro _ _; rfl

private lemma boxSiteDefect_le_one (β : ℝ) (J : Couplings d) (Λ : Finset (Site d)) {t : ℝ}
    (ht : 0 ≤ t) (x : Λ) : boxSiteDefect β J Λ t x ≤ 1 := by
  rw [← sum_boxDensity_pair_eq_one β J Λ t x]
  unfold boxSiteDefect
  refine Finset.sum_le_sum fun a _ => ?_
  by_cases ha : a x = true
  · simp only [ha, ↓reduceIte]
    have hρ1 : 0 ≤ boxDensity β J Λ t a := (boxDensity_pos β J Λ ht a).le
    have hρ2 : 0 ≤ boxDensity β J Λ t (Function.update a x false) :=
      (boxDensity_pos β J Λ ht _).le
    have hr0 : 0 ≤ siteProbability β J (replace Λ a (fun _ => true)) x.1 true :=
      siteProbability_nonneg _ _ _ _ _
    have hr1 : siteProbability β J (replace Λ a (fun _ => true)) x.1 true ≤ 1 :=
      siteProbability_le_one _ _ _ _ _
    rw [abs_le]
    constructor <;> nlinarith
  · simp [ha]

private lemma entropy_dissipation_ge_four_sum_sq (β : ℝ) (J : Couplings d) (Λ : Finset (Site d))
    {t : ℝ} (ht : 0 ≤ t) :
    4 * ∑ x : Λ, (boxSiteDefect β J Λ t x) ^ 2 ≤
      (1 / 2 : ℝ) * ∑ a : Pattern Λ, ∑ b : Pattern Λ,
        blockProbability β J Λ (fun _ => true) a * boxGenerator β J Λ a b *
          (boxDensity β J Λ t a / blockProbability β J Λ (fun _ => true) a -
           boxDensity β J Λ t b / blockProbability β J Λ (fun _ => true) b) *
          (Real.log (boxDensity β J Λ t a / blockProbability β J Λ (fun _ => true) a) -
           Real.log (boxDensity β J Λ t b / blockProbability β J Λ (fun _ => true) b)) := by
  let π : Pattern Λ → ℝ := blockProbability β J Λ (fun _ => true)
  let ρ : Pattern Λ → ℝ := boxDensity β J Λ t
  let f : Pattern Λ → ℝ := fun a => ρ a / π a
  let Ψ : Pattern Λ → Pattern Λ → ℝ := fun a b =>
    π a * (f a - f b) * (Real.log (f a) - Real.log (f b))
  have hrhs_eq : (1 / 2 : ℝ) * ∑ a : Pattern Λ, ∑ b : Pattern Λ,
        π a * boxGenerator β J Λ a b * (f a - f b) * (Real.log (f a) - Real.log (f b)) =
      ∑ x : Λ, ∑ a : Pattern Λ,
        if a x = true then
          π a * siteProbability β J (replace Λ a (fun _ => true)) x.1 false *
            (f a - f (Function.update a x false)) *
            (Real.log (f a) - Real.log (f (Function.update a x false)))
        else 0 := by
    have hdiag0 : ∀ a : Pattern Λ,
        π a * boxGenerator β J Λ a a * (f a - f a) * (Real.log (f a) - Real.log (f a)) = 0 :=
      fun a => by simp
    have hterm_ab : ∀ a b : Pattern Λ,
        π a * boxGenerator β J Λ a b * (f a - f b) * (Real.log (f a) - Real.log (f b)) =
        ∑ x : Λ,
          if b = Function.update a x (!(a x)) then
            π a * siteProbability β J (replace Λ a (fun _ => true)) x.1 (!(a x)) *
              (f a - f b) * (Real.log (f a) - Real.log (f b))
          else 0 := by
      intro a b
      by_cases hab : a = b
      · subst hab
        rw [hdiag0]
        symm
        refine Finset.sum_eq_zero fun x _ => ?_
        rw [ite_eq_right_iff]
        intro hc
        have hval := congr_fun hc x
        simp at hval
      · unfold boxGenerator
        rw [ite_eq_right_iff.mpr (fun h => absurd h hab), sub_zero]
        simp_rw [Finset.mul_sum, Finset.sum_mul]
        refine Finset.sum_congr rfl fun x _ => ?_
        have hiff : Function.update a x (b x) = b ↔ b = Function.update a x (!(a x)) := by
          constructor
          · intro hu
            have hne : b x ≠ a x := fun hc => hab (by rw [← hu, hc, Function.update_eq_self])
            have hbx : b x = !(a x) := by cases h1 : a x <;> cases h2 : b x <;> simp_all
            rw [← hu, hbx]
          · intro hb
            rw [hb]; simp
        by_cases hcond : b = Function.update a x (!(a x))
        · have hcond' : Function.update a x (b x) = b := hiff.mpr hcond
          have hbx : b x = !(a x) := by rw [hcond]; simp
          rw [ite_eq_left_iff.mpr (fun hn => absurd hcond' hn),
            ite_eq_left_iff.mpr (fun hn => absurd hcond hn), hbx]
        · have hcond' : ¬ Function.update a x (b x) = b := fun hc => hcond (hiff.mp hc)
          simp [hcond, hcond']
    simp_rw [hterm_ab]
    have hswap : (∑ a : Pattern Λ, ∑ b : Pattern Λ, ∑ x : Λ,
        if b = Function.update a x (!(a x)) then
          π a * siteProbability β J (replace Λ a (fun _ => true)) x.1 (!(a x)) *
            (f a - f b) * (Real.log (f a) - Real.log (f b))
        else 0) =
      ∑ x : Λ, ∑ a : Pattern Λ,
        π a * siteProbability β J (replace Λ a (fun _ => true)) x.1 (!(a x)) *
          (f a - f (Function.update a x (!(a x)))) *
          (Real.log (f a) - Real.log (f (Function.update a x (!(a x))))) := by
      calc
        _ = ∑ a : Pattern Λ, ∑ x : Λ, ∑ b : Pattern Λ,
              if b = Function.update a x (!(a x)) then
                π a * siteProbability β J (replace Λ a (fun _ => true)) x.1 (!(a x)) *
                  (f a - f b) * (Real.log (f a) - Real.log (f b))
              else 0 := by
          refine Finset.sum_congr rfl fun a _ => Finset.sum_comm
        _ = ∑ a : Pattern Λ, ∑ x : Λ,
              π a * siteProbability β J (replace Λ a (fun _ => true)) x.1 (!(a x)) *
                (f a - f (Function.update a x (!(a x)))) *
                (Real.log (f a) - Real.log (f (Function.update a x (!(a x))))) := by
          refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun x _ => by simp
        _ = _ := Finset.sum_comm
    rw [hswap, Finset.mul_sum]
    refine Finset.sum_congr rfl fun x _ => ?_
    rw [← Finset.sum_filter_add_sum_filter_not (s := Finset.univ)
      (p := fun a : Pattern Λ => a x = true)]
    have hfalse_eq : (∑ a ∈ Finset.univ.filter (fun a : Pattern Λ => ¬ a x = true),
        π a * siteProbability β J (replace Λ a (fun _ => true)) x.1 (!(a x)) *
          (f a - f (Function.update a x (!(a x)))) *
          (Real.log (f a) - Real.log (f (Function.update a x (!(a x)))))) =
      ∑ a ∈ Finset.univ.filter (fun a : Pattern Λ => a x = true),
        π a * siteProbability β J (replace Λ a (fun _ => true)) x.1 (!(a x)) *
          (f a - f (Function.update a x (!(a x)))) *
          (Real.log (f a) - Real.log (f (Function.update a x (!(a x))))) := by
      refine Finset.sum_bij (fun a _ => Function.update a x true)
        (fun a _ => Finset.mem_filter.mpr ⟨Finset.mem_univ _, by simp⟩) ?_ ?_ ?_
      · intro a1 ha1 a2 ha2 heq
        rw [Finset.mem_filter] at ha1 ha2
        funext y
        by_cases hy : y = x
        · subst hy; cases h1 : a1 y <;> cases h2 : a2 y <;> simp_all
        · have := congr_fun heq y; simpa [Function.update_of_ne hy] using this
      · intro b hb
        rw [Finset.mem_filter] at hb
        refine ⟨Function.update b x false, Finset.mem_filter.mpr ⟨Finset.mem_univ _, by simp⟩, ?_⟩
        funext y
        by_cases hy : y = x
        · subst hy; simp [hb.2]
        · simp [Function.update_of_ne hy]
      · intro a ha
        rw [Finset.mem_filter] at ha
        have hax : a x = false := by cases h : a x <;> simp_all
        let b : Pattern Λ := Function.update a x true
        have ha_eq : Function.update b x false = a := by
          funext y; by_cases hy : y = x
          · subst hy; simp [hax]
          · simp [b, Function.update_of_ne hy]
        have hbal := blockProbability_flip_ratio β J Λ (fun _ => true) b x
        have hbx : b x = true := by simp [b]
        rw [hbx] at hbal
        simp only [Bool.not_true, ha_eq] at hbal
        change π a * siteProbability β J (replace Λ a (fun _ => true)) x.1 (!(a x)) *
            (f a - f (Function.update a x (!(a x)))) *
            (Real.log (f a) - Real.log (f (Function.update a x (!(a x))))) =
          π b * siteProbability β J (replace Λ b (fun _ => true)) x.1 (!(b x)) *
            (f b - f (Function.update b x (!(b x)))) *
            (Real.log (f b) - Real.log (f (Function.update b x (!(b x)))))
        rw [hax, hbx]
        simp only [Bool.not_false, Bool.not_true]
        rw [show Function.update a x true = b from rfl, ha_eq, ← hbal]
        ring
    rw [hfalse_eq, ← two_mul, ← mul_assoc]
    norm_num
    rw [← Finset.sum_filter]
    refine Finset.sum_congr rfl fun a ha => ?_
    rw [Finset.mem_filter] at ha
    simp [ha.2]
  rw [hrhs_eq, Finset.mul_sum]
  refine Finset.sum_le_sum fun x _ => ?_
  have hpoint : ∀ a : Pattern Λ, a x = true →
      4 * (ρ a - (ρ a + ρ (Function.update a x false)) *
            siteProbability β J (replace Λ a (fun _ => true)) x.1 true) ^ 2 /
          (ρ a + ρ (Function.update a x false)) ≤
      π a * siteProbability β J (replace Λ a (fun _ => true)) x.1 false *
        (f a - f (Function.update a x false)) *
        (Real.log (f a) - Real.log (f (Function.update a x false))) := by
    intro a hax
    let a' : Pattern Λ := Function.update a x false
    let m : ℝ := ρ a + ρ a'
    let p : ℝ := ρ a / m
    let r : ℝ := siteProbability β J (replace Λ a (fun _ => true)) x.1 true
    have hρa : 0 < ρ a := boxDensity_pos β J Λ ht a
    have hρa' : 0 < ρ a' := boxDensity_pos β J Λ ht a'
    have hm : 0 < m := add_pos hρa hρa'
    have hp0 : 0 < p := div_pos hρa hm
    have hp1 : p < 1 := (div_lt_one hm).mpr (by linarith)
    have hr0 : 0 < r := siteProbability_pos _ _ _ _ _
    have hr1 : r < 1 := by
      have hadd := siteProbability_true_add_false β J (replace Λ a (fun _ => true)) x.1
      have hpos := siteProbability_pos β J (replace Λ a (fun _ => true)) x.1 false
      linarith
    have h1mr : 1 - r = siteProbability β J (replace Λ a (fun _ => true)) x.1 false := by
      have hadd := siteProbability_true_add_false β J (replace Λ a (fun _ => true)) x.1
      linarith
    have h1mp : 1 - p = ρ a' / m := by
      simp only [p, m]; field_simp [hm.ne']; ring
    have hπsum_pos : 0 < π a + π a' :=
      add_pos (blockProbability_pos _ _ _ _ _) (blockProbability_pos _ _ _ _ _)
    have hcond : π a / (π a + π a') = r :=
      blockProbability_site_cond β J Λ (fun _ => true) a x hax
    have hπa_eq : π a = (π a + π a') * r :=
      ((div_eq_iff hπsum_pos.ne').mp hcond).trans (mul_comm _ _)
    have hπa'_eq : π a' = (π a + π a') * (1 - r) := by linarith
    have hfa_pos : 0 < f a := div_pos hρa (blockProbability_pos _ _ _ _ _)
    have hfa'_pos : 0 < f a' := div_pos hρa' (blockProbability_pos _ _ _ _ _)
    have hcoeff : π a * siteProbability β J (replace Λ a (fun _ => true)) x.1 false * (f a - f a') =
        m * (p - r) := by
      rw [← h1mr]
      simp only [f, p]
      have hπa_ne : π a ≠ 0 := (blockProbability_pos _ _ _ _ _).ne'
      have hπa'_ne : π a' ≠ 0 := (blockProbability_pos _ _ _ _ _).ne'
      have hstep : π a * (1 - r) * (ρ a / π a - ρ a' / π a') =
          (1 - r) * ρ a - r * ρ a' := by
        have h1 : π a * (1 - r) * (ρ a / π a) = (1 - r) * ρ a := by
          field_simp [hπa_ne]
        have h2 : π a * (1 - r) * (ρ a' / π a') = r * ρ a' := by
          have hratio : π a * (1 - r) = r * π a' := by
            have h1' : π a * (1 - r) = (π a + π a') * r * (1 - r) :=
              congr_arg (· * (1 - r)) hπa_eq
            have h2' : r * π a' = r * ((π a + π a') * (1 - r)) :=
              congr_arg (r * ·) hπa'_eq
            rw [h1', h2']; ring
          rw [hratio]
          field_simp [hπa'_ne]
        rw [mul_sub, h1, h2]
      rw [hstep]
      have hpm : m * (ρ a / m - r) = ρ a - m * r := by field_simp [hm.ne']
      rw [hpm]
      simp only [m]; ring
    have hlog_eq : Real.log (f a) - Real.log (f a') =
        Real.log (p / (1 - p)) - Real.log (r / (1 - r)) := by
      rw [← Real.log_div hfa_pos.ne' hfa'_pos.ne',
        ← Real.log_div (div_pos hp0 (sub_pos.mpr hp1)).ne' (div_pos hr0 (sub_pos.mpr hr1)).ne']
      congr 1
      simp only [f, p]
      rw [h1mp]
      have hπa_ne : π a ≠ 0 := (blockProbability_pos _ _ _ _ _).ne'
      have hπa'_ne : π a' ≠ 0 := (blockProbability_pos _ _ _ _ _).ne'
      have hrne : r ≠ 0 := hr0.ne'
      have h1mrne : 1 - r ≠ 0 := (sub_pos.mpr hr1).ne'
      have hratio : π a' / π a = (1 - r) / r := by
        rw [div_eq_div_iff hπa_ne hrne]
        have h1' : π a' * r = (π a + π a') * (1 - r) * r :=
          congr_arg (· * r) hπa'_eq
        have h2' : (1 - r) * π a = (1 - r) * ((π a + π a') * r) :=
          congr_arg ((1 - r) * ·) hπa_eq
        rw [h1', h2']; ring
      calc
        (ρ a / π a) / (ρ a' / π a') = (ρ a / ρ a') * (π a' / π a) := by
          field_simp [hπa_ne, hπa'_ne, hρa'.ne']
        _ = (ρ a / ρ a') * ((1 - r) / r) := by rw [hratio]
        _ = (ρ a / m / (ρ a' / m)) / (r / (1 - r)) := by
          field_simp [hm.ne', hρa'.ne', hrne, h1mrne]
    have hineq := bernoulli_log_odds_ineq hp0 hp1 hr0 hr1
    have hmul := mul_le_mul_of_nonneg_left hineq hm.le
    rw [hcoeff, hlog_eq]
    have hsq : 4 * (ρ a - m * r) ^ 2 / m = m * (4 * (p - r) ^ 2) := by
      simp only [p]; field_simp [hm.ne']
    rw [hsq]
    linarith
  have hcs : (boxSiteDefect β J Λ t x) ^ 2 ≤
      ∑ a : Pattern Λ,
        if a x = true then
          (ρ a - (ρ a + ρ (Function.update a x false)) *
            siteProbability β J (replace Λ a (fun _ => true)) x.1 true) ^ 2 /
          (ρ a + ρ (Function.update a x false))
        else 0 := by
    let S : Finset (Pattern Λ) := Finset.univ.filter fun a : Pattern Λ => a x = true
    let u : Pattern Λ → ℝ := fun a => Real.sqrt (ρ a + ρ (Function.update a x false))
    let v : Pattern Λ → ℝ := fun a =>
      |ρ a - (ρ a + ρ (Function.update a x false)) *
          siteProbability β J (replace Λ a (fun _ => true)) x.1 true| /
        Real.sqrt (ρ a + ρ (Function.update a x false))
    have hdef : boxSiteDefect β J Λ t x = ∑ a ∈ S, u a * v a := by
      unfold boxSiteDefect
      rw [← Finset.sum_filter]
      refine Finset.sum_congr rfl fun a _ => ?_
      have hm : 0 < ρ a + ρ (Function.update a x false) :=
        add_pos (boxDensity_pos β J Λ ht a) (boxDensity_pos β J Λ ht _)
      have hsq_pos : 0 < Real.sqrt (ρ a + ρ (Function.update a x false)) := Real.sqrt_pos.mpr hm
      simp only [u, v]
      rw [mul_div_cancel₀ _ hsq_pos.ne']
    have hsum_u : ∑ a ∈ S, (u a) ^ 2 = 1 := by
      have h1 := sum_boxDensity_pair_eq_one β J Λ t x
      rw [← Finset.sum_filter] at h1
      rw [← h1]
      refine Finset.sum_congr rfl fun a _ => ?_
      have hm : 0 ≤ ρ a + ρ (Function.update a x false) :=
        (add_pos (boxDensity_pos β J Λ ht a) (boxDensity_pos β J Λ ht _)).le
      exact Real.sq_sqrt hm
    have hsum_v : ∑ a ∈ S, (v a) ^ 2 = ∑ a : Pattern Λ,
        if a x = true then
          (ρ a - (ρ a + ρ (Function.update a x false)) *
            siteProbability β J (replace Λ a (fun _ => true)) x.1 true) ^ 2 /
          (ρ a + ρ (Function.update a x false))
        else 0 := by
      rw [← Finset.sum_filter]
      refine Finset.sum_congr rfl fun a _ => ?_
      have hm : 0 ≤ ρ a + ρ (Function.update a x false) :=
        (add_pos (boxDensity_pos β J Λ ht a) (boxDensity_pos β J Λ ht _)).le
      simp only [v, div_pow, sq_abs, Real.sq_sqrt hm]
    rw [hdef, ← hsum_v]
    calc
      (∑ a ∈ S, u a * v a) ^ 2 ≤ (∑ a ∈ S, (u a) ^ 2) * (∑ a ∈ S, (v a) ^ 2) :=
        Finset.sum_mul_sq_le_sq_mul_sq S u v
      _ = ∑ a ∈ S, (v a) ^ 2 := by rw [hsum_u, one_mul]
  calc
    4 * (boxSiteDefect β J Λ t x) ^ 2
        ≤ 4 * ∑ a : Pattern Λ,
            if a x = true then
              (ρ a - (ρ a + ρ (Function.update a x false)) *
                siteProbability β J (replace Λ a (fun _ => true)) x.1 true) ^ 2 /
              (ρ a + ρ (Function.update a x false))
            else 0 := mul_le_mul_of_nonneg_left hcs (by norm_num)
    _ = ∑ a : Pattern Λ,
          if a x = true then
            4 * (ρ a - (ρ a + ρ (Function.update a x false)) *
              siteProbability β J (replace Λ a (fun _ => true)) x.1 true) ^ 2 /
            (ρ a + ρ (Function.update a x false))
          else 0 := by
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun a _ => by split_ifs <;> ring
    _ ≤ ∑ a : Pattern Λ,
          if a x = true then
            π a * siteProbability β J (replace Λ a (fun _ => true)) x.1 false *
              (f a - f (Function.update a x false)) *
              (Real.log (f a) - Real.log (f (Function.update a x false)))
          else 0 := by
      refine Finset.sum_le_sum fun a _ => ?_
      by_cases ha : a x = true
      · simp only [ha, ↓reduceIte]
        exact hpoint a ha
      · simp [ha]

set_option backward.isDefEq.respectTransparency false in
private lemma continuous_boxDensity_time (β : ℝ) (J : Couplings d) (Λ : Finset (Site d))
    (a : Pattern Λ) : Continuous (fun s : ℝ => boxDensity β J Λ s a) := by
  open scoped Matrix.Norms.Operator in
  unfold boxDensity
  have hexp : Continuous (fun s : ℝ => NormedSpace.exp (s • boxGenerator β J Λ)) :=
    NormedSpace.exp_continuous.comp (continuous_id.smul continuous_const)
  exact (continuous_finsetSum _ fun init _ =>
    ((continuous_apply a).comp (continuous_apply init)).comp hexp).div_const _

private lemma continuous_boxSiteDefect_time (β : ℝ) (J : Couplings d) (Λ : Finset (Site d))
    (x : Λ) : Continuous (fun s : ℝ => boxSiteDefect β J Λ s x) := by
  unfold boxSiteDefect
  refine continuous_finsetSum _ fun a _ => ?_
  by_cases ha : a x = true
  · simp only [ha, ↓reduceIte]
    exact ((continuous_boxDensity_time β J Λ a).sub
      (((continuous_boxDensity_time β J Λ a).add
        (continuous_boxDensity_time β J Λ _)).mul continuous_const)).abs
  · simp only [ha, ↓reduceIte]
    exact continuous_const

private lemma integral_sum_boxSiteDefect_sq_le (β : ℝ) (J : Couplings d) (Λ : Finset (Site d))
    {T : ℝ} (hT : 0 ≤ T) :
    4 * ∫ s in (0 : ℝ)..T, ∑ x : Λ, (boxSiteDefect β J Λ s x) ^ 2 ≤ boxRelEnt β J Λ 0 := by
  let π : Pattern Λ → ℝ := blockProbability β J Λ (fun _ => true)
  let D : ℝ → ℝ := fun s =>
    (1 / 2 : ℝ) * ∑ a : Pattern Λ, ∑ b : Pattern Λ,
      π a * boxGenerator β J Λ a b *
        (boxDensity β J Λ s a / π a - boxDensity β J Λ s b / π b) *
        (Real.log (boxDensity β J Λ s a / π a) - Real.log (boxDensity β J Λ s b / π b))
  have hD_cont : ContinuousOn D (Set.Icc 0 T) := by
    have hlog_cont : ∀ a : Pattern Λ,
        ContinuousOn (fun s : ℝ => Real.log (boxDensity β J Λ s a / π a)) (Set.Icc 0 T) := by
      intro a s hs
      have hpos : 0 < boxDensity β J Λ s a / π a :=
        div_pos (boxDensity_pos β J Λ hs.1 a) (blockProbability_pos _ _ _ _ _)
      have hca : ContinuousAt (fun x : ℝ => boxDensity β J Λ x a / π a) s :=
        ((continuous_boxDensity_time β J Λ a).div_const (π a)).continuousAt
      exact ((Real.continuousAt_log hpos.ne').comp (f := fun x : ℝ => boxDensity β J Λ x a / π a)
        hca).continuousWithinAt
    refine continuousOn_const.mul (continuousOn_finsetSum _ fun a _ =>
      continuousOn_finsetSum _ fun b _ => ?_)
    refine ((continuousOn_const.mul
      (((continuous_boxDensity_time β J Λ a).div_const _).continuousOn.sub
        ((continuous_boxDensity_time β J Λ b).div_const _).continuousOn)).mul
      ((hlog_cont a).sub (hlog_cont b)))
  have hftc : ∫ s in (0 : ℝ)..T, (-D s) = boxRelEnt β J Λ T - boxRelEnt β J Λ 0 := by
    refine intervalIntegral.integral_eq_sub_of_hasDerivAt (fun s hs => ?_) ?_
    · rw [Set.uIcc_of_le hT] at hs
      have hd := hasDerivAt_boxRelEnt β J Λ hs.1
      refine hd.congr_deriv ?_
      simp only [D]; ring
    · exact (hD_cont.neg).intervalIntegrable_of_Icc hT
  have hD_int : ∫ s in (0 : ℝ)..T, D s = boxRelEnt β J Λ 0 - boxRelEnt β J Λ T := by
    have hneg := intervalIntegral.integral_neg (μ := volume) (f := D) (a := (0 : ℝ)) (b := T)
    linarith
  have hlhs_cont : Continuous (fun s : ℝ => 4 * ∑ x : Λ, (boxSiteDefect β J Λ s x) ^ 2) :=
    continuous_const.mul (continuous_finsetSum _ fun x _ =>
      (continuous_boxSiteDefect_time β J Λ x).pow 2)
  have hmono : ∫ s in (0 : ℝ)..T, (4 * ∑ x : Λ, (boxSiteDefect β J Λ s x) ^ 2) ≤
      ∫ s in (0 : ℝ)..T, D s := by
    refine intervalIntegral.integral_mono_on hT (hlhs_cont.intervalIntegrable 0 T)
      (hD_cont.intervalIntegrable_of_Icc hT) fun s hs => ?_
    exact entropy_dissipation_ge_four_sum_sq β J Λ hs.1
  rw [intervalIntegral.integral_const_mul] at hmono
  linarith [boxRelEnt_nonneg β J Λ hT]

/-! Gaussian expectation bound for `boxRelEnt β J Λ 0` and translation invariance of `disorderLaw`. -/

private lemma integral_disorderLaw_shift (d : ℕ) (variance : ℝ≥0) (z : Site d)
    (F : Couplings d → ℝ) :
    (∫ J, F (shiftCouplings z J) ∂(disorderLaw d variance : Measure (Couplings d))) =
      ∫ J, F J ∂(disorderLaw d variance : Measure (Couplings d)) := by
  let ν : Measure (Couplings d) := disorderLaw d variance
  let e : Couplings d ≃ᵐ Couplings d :=
    MeasurableEquiv.piCongrLeft (fun _ : Bond d => ℝ) (shiftBond z).symm
  have he_eq : ∀ J : Couplings d, e J = shiftCouplings z J := by
    intro J; funext b
    simp [e, MeasurableEquiv.piCongrLeft, Equiv.piCongrLeft, shiftCouplings, shiftBond]
  have hmp : MeasurePreserving e ν ν := by
    refine ⟨e.measurable, ?_⟩
    change Measure.map (Equiv.piCongrLeft (fun _ : Bond d => ℝ) (shiftBond z).symm)
      (Measure.infinitePi (fun _ : Bond d => ProbabilityTheory.gaussianReal 0 variance)) =
      Measure.infinitePi (fun _ : Bond d => ProbabilityTheory.gaussianReal 0 variance)
    exact Measure.infinitePi_map_piCongrLeft (μ := fun _ : Bond d =>
      ProbabilityTheory.gaussianReal 0 variance) (shiftBond z).symm
  simpa [he_eq] using hmp.integral_comp' F

private lemma integral_exp_boltzmannWeight_disorder (β : ℝ) (variance : ℝ≥0) (Λ : Finset (Site d))
    (a : Pattern Λ) :
    Integrable (fun J : Couplings d => boltzmannWeight β J Λ (replace Λ a (fun _ => true)))
      (disorderLaw d variance : Measure (Couplings d)) ∧
    (∫ J, boltzmannWeight β J Λ (replace Λ a (fun _ => true))
      ∂(disorderLaw d variance : Measure (Couplings d))) =
      Real.exp ((1 / 2 : ℝ) * β ^ 2 * (variance : ℝ) * ((touchingBonds Λ).card : ℝ)) := by
  let E : Finset (Bond d) := touchingBonds Λ
  let ω : Spins d := replace Λ a (fun _ => true)
  let σ : Bond d → ℝ := fun e => β * (spin (ω e.1) * spin (ω (e.1 + step e.2)))
  let g : (E → ℝ) → ℝ := fun y => ∏ e : E, Real.exp (σ e.1 * y e)
  have hbw_eq : ∀ J : Couplings d, boltzmannWeight β J Λ ω = g (E.restrict J) := by
    intro J
    unfold boltzmannWeight
    rw [Finset.mul_sum, Real.exp_sum]
    simp only [g, Finset.restrict]
    rw [← Finset.prod_coe_sort E]
    refine Finset.prod_congr rfl fun e _ => ?_
    simp only [σ]
    ring_nf
  let μE : Measure (E → ℝ) := Measure.pi (fun _ : E => ProbabilityTheory.gaussianReal 0 variance)
  have hg_int_each : ∀ e : E,
      Integrable (fun x : ℝ => Real.exp (σ e.1 * x)) (ProbabilityTheory.gaussianReal 0 variance) :=
    fun e => ProbabilityTheory.integrable_exp_mul_gaussianReal (σ e.1)
  have hint_g : Integrable g μE := Integrable.fintype_prod hg_int_each
  have hmp : MeasurePreserving E.restrict (disorderLaw d variance : Measure (Couplings d)) μE :=
    ⟨Finset.measurable_restrict E,
      Measure.infinitePi_map_restrict (μ := fun _ : Bond d =>
        ProbabilityTheory.gaussianReal 0 variance)⟩
  have hmgf : ∀ e : E,
      (∫ x, Real.exp (σ e.1 * x) ∂ProbabilityTheory.gaussianReal 0 variance) =
        Real.exp ((variance : ℝ) * β ^ 2 / 2) := by
    intro e
    have h := congr_fun (ProbabilityTheory.mgf_id_gaussianReal (μ := 0) (v := variance)) (σ e.1)
    simp only [ProbabilityTheory.mgf, id_eq, zero_mul, zero_add] at h
    rw [h]
    congr 1
    have hσsq : (σ e.1) ^ 2 = β ^ 2 := by
      dsimp only [σ]
      rw [mul_pow, mul_pow, spin_sq, spin_sq]
      ring
    rw [hσsq]
  constructor
  · have hcomp : Integrable (fun J : Couplings d => g (E.restrict J))
        (disorderLaw d variance : Measure (Couplings d)) :=
      hmp.integrable_comp_of_integrable hint_g
    exact hcomp.congr (ae_of_all _ fun J => (hbw_eq J).symm)
  · change (∫ J, boltzmannWeight β J Λ ω ∂(disorderLaw d variance : Measure (Couplings d))) = _
    simp_rw [hbw_eq]
    have hpush : (∫ J, g (E.restrict J) ∂(disorderLaw d variance : Measure (Couplings d))) =
        ∫ y, g y ∂μE := by
      rw [← hmp.map_eq]
      exact (integral_map hmp.measurable.aemeasurable
        (by rw [hmp.map_eq]; exact hint_g.aestronglyMeasurable)).symm
    rw [hpush]
    rw [integral_fintype_prod_eq_prod (f := fun (e : E) (x : ℝ) => Real.exp (σ e.1 * x))]
    have hprod_eq : (∏ e : E, ∫ x, Real.exp (σ e.1 * x) ∂ProbabilityTheory.gaussianReal 0 variance) =
        ∏ _e : E, Real.exp ((variance : ℝ) * β ^ 2 / 2) :=
      Finset.prod_congr rfl fun e _ => hmgf e
    rw [hprod_eq, Finset.prod_const, Finset.card_univ, Fintype.card_coe, ← Real.exp_nat_mul]
    congr 1
    ring

private lemma integrable_and_integral_boxRelEnt_zero_le (β : ℝ) (variance : ℝ≥0)
    (Λ : Finset (Site d)) :
    Integrable (fun J : Couplings d => boxRelEnt β J Λ 0)
      (disorderLaw d variance : Measure (Couplings d)) ∧
    (∫ J, boxRelEnt β J Λ 0 ∂(disorderLaw d variance : Measure (Couplings d))) ≤
      (d : ℝ) * β ^ 2 * (variance : ℝ) * (Λ.card : ℝ) := by
  let ν : Measure (Couplings d) := disorderLaw d variance
  let Zavg : Couplings d → ℝ := fun J =>
    (∑ a : Pattern Λ, boltzmannWeight β J Λ (replace Λ a (fun _ => true))) /
      (Fintype.card (Pattern Λ) : ℝ)
  let c : ℝ := (1 / 2 : ℝ) * β ^ 2 * (variance : ℝ) * ((touchingBonds Λ).card : ℝ)
  let M : ℝ := Real.exp c
  have hMpos : 0 < M := Real.exp_pos c
  have hZavg_pos : ∀ J : Couplings d, 0 < Zavg J := fun J =>
    div_pos (sum_boltzmannWeight_pos β J Λ (fun _ => true)) (by positivity)
  have hZavg_int : Integrable Zavg ν :=
    (integrable_finset_sum _ fun a _ =>
      (integral_exp_boltzmannWeight_disorder β variance Λ a).1).div_const _
  have hZavg_mean : ∫ J, Zavg J ∂ν = M := by
    simp only [Zavg]
    rw [integral_div, integral_finset_sum _ fun a _ =>
      (integral_exp_boltzmannWeight_disorder β variance Λ a).1]
    have hsum : (∑ a : Pattern Λ, ∫ J, boltzmannWeight β J Λ (replace Λ a (fun _ => true)) ∂ν) =
        ∑ _a : Pattern Λ, M :=
      Finset.sum_congr rfl fun a _ => (integral_exp_boltzmannWeight_disorder β variance Λ a).2
    rw [hsum, Finset.sum_const, Finset.card_univ, nsmul_eq_mul,
      mul_div_cancel_left₀ _ (by positivity : (Fintype.card (Pattern Λ) : ℝ) ≠ 0)]
  have hpt : ∀ J : Couplings d, boxRelEnt β J Λ 0 ≤ c + (Zavg J / M - 1) := by
    intro J
    rw [boxRelEnt_zero]
    have hlog_div : Real.log (Zavg J) - c = Real.log (Zavg J / M) := by
      rw [Real.log_div (hZavg_pos J).ne' hMpos.ne', Real.log_exp]
    have hle := Real.log_le_sub_one_of_pos (div_pos (hZavg_pos J) hMpos)
    linarith
  have hcont_ent : Continuous (fun J : Couplings d => boxRelEnt β J Λ 0) := by
    have heq : (fun J : Couplings d => boxRelEnt β J Λ 0) = fun J => Real.log (Zavg J) :=
      funext fun J => boxRelEnt_zero β J Λ
    rw [heq]
    have hZcont : Continuous Zavg :=
      (continuous_finsetSum _ fun a _ => continuous_boltzmannWeight β Λ _).div_const _
    exact hZcont.log fun J => (hZavg_pos J).ne'
  have hsub_int : Integrable (fun J : Couplings d => Zavg J / M - 1) ν :=
    (hZavg_int.div_const M).sub (integrable_const 1)
  have hdom_int : Integrable (fun J : Couplings d => c + (Zavg J / M - 1)) ν :=
    (integrable_const c).add hsub_int
  have hent_int : Integrable (fun J : Couplings d => boxRelEnt β J Λ 0) ν := by
    refine Integrable.mono' hdom_int hcont_ent.aestronglyMeasurable (ae_of_all _ fun J => ?_)
    rw [Real.norm_eq_abs, abs_of_nonneg (boxRelEnt_nonneg β J Λ le_rfl)]
    exact hpt J
  refine ⟨hent_int, ?_⟩
  have hmean : (∫ J, boxRelEnt β J Λ 0 ∂ν) ≤ ∫ J, (c + (Zavg J / M - 1)) ∂ν :=
    integral_mono hent_int hdom_int hpt
  have hrhs : ∫ J, (c + (Zavg J / M - 1)) ∂ν = c := by
    rw [integral_add (integrable_const c) hsub_int,
      integral_sub (hZavg_int.div_const M) (integrable_const 1), integral_div, hZavg_mean]
    simp [div_self hMpos.ne']
  rw [hrhs] at hmean
  have hcard : ((touchingBonds Λ).card : ℝ) ≤ 2 * (d : ℝ) * (Λ.card : ℝ) := by
    exact_mod_cast card_touchingBonds_le Λ
  have hle2 : c ≤ (d : ℝ) * β ^ 2 * (variance : ℝ) * (Λ.card : ℝ) := by
    calc
      c = (1 / 2 : ℝ) * β ^ 2 * (variance : ℝ) * ((touchingBonds Λ).card : ℝ) := rfl
      _ ≤ (1 / 2 : ℝ) * β ^ 2 * (variance : ℝ) * (2 * (d : ℝ) * (Λ.card : ℝ)) := by
        gcongr
      _ = (d : ℝ) * β ^ 2 * (variance : ℝ) * (Λ.card : ℝ) := by ring
  exact hmean.trans hle2

/-! Single-site cylinder defects and passage from finite boxes to the infinite-volume quench. -/

private def siteCylDiffFn (β : ℝ) (J : Couplings d) (x : Site d) (obs : Finset (Site d))
    (a : Pattern obs) (ω : Spins d) : ℝ :=
  (∑ s : Bool, siteProbability β J ω x s *
    cylinderIndicator obs a (replace {x} (fun _ => s) ω)) -
    cylinderIndicator obs a ω

private def siteCylDefect (β : ℝ) (J : Couplings d) (x : Site d) (obs : Finset (Site d))
    (a : Pattern obs) (ρ : SpinMeasure d) : ℝ :=
  |∫ ω, siteCylDiffFn β J x obs a ω ∂(ρ : Measure (Spins d))|

private lemma siteCylDiffFn_dependsOn (β : ℝ) (J : Couplings d) (x : Site d)
    (obs : Finset (Site d)) (a : Pattern obs) :
    DependsOn ({x} ∪ neighborFinset x ∪ obs) (siteCylDiffFn β J x obs a) := by
  intro ω ω' h
  unfold siteCylDiffFn
  have hsite : ∀ s : Bool, siteProbability β J ω x s = siteProbability β J ω' x s := fun s =>
    siteProbability_congr_neighbors β J (fun y hy => h y (by simp [hy])) s
  have hcyl : cylinderIndicator obs a ω = cylinderIndicator obs a ω' :=
    dependsOn_cylinderIndicator obs a ω ω' fun y hy => h y (by simp [hy])
  have hcyl_upd : ∀ s : Bool,
      cylinderIndicator obs a (replace {x} (fun _ => s) ω) =
        cylinderIndicator obs a (replace {x} (fun _ => s) ω') := fun s =>
    dependsOn_cylinderIndicator obs a _ _ fun y hy => by
      by_cases hyx : y = x
      · subst hyx; simp [replace]
      · simp [replace, hyx, h y (by simp [hy])]
  simp [hsite, hcyl, hcyl_upd]

private lemma abs_siteCylDiffFn_le_one (β : ℝ) (J : Couplings d) (x : Site d)
    (obs : Finset (Site d)) (a : Pattern obs) (ω : Spins d) :
    |siteCylDiffFn β J x obs a ω| ≤ 1 := by
  unfold siteCylDiffFn
  have h1_nn : 0 ≤ ∑ s : Bool, siteProbability β J ω x s *
      cylinderIndicator obs a (replace {x} (fun _ => s) ω) :=
    Finset.sum_nonneg fun s _ =>
      mul_nonneg (siteProbability_nonneg _ _ _ _ _) (cylinderIndicator_nonneg _ _ _)
  have h1_le : ∑ s : Bool, siteProbability β J ω x s *
      cylinderIndicator obs a (replace {x} (fun _ => s) ω) ≤ 1 := by
    calc
      ∑ s : Bool, siteProbability β J ω x s *
          cylinderIndicator obs a (replace {x} (fun _ => s) ω)
          ≤ ∑ s : Bool, siteProbability β J ω x s * 1 :=
        Finset.sum_le_sum fun s _ =>
          mul_le_mul_of_nonneg_left (cylinderIndicator_le_one _ _ _)
            (siteProbability_nonneg _ _ _ _ _)
      _ = siteProbability β J ω x true + siteProbability β J ω x false := by
        simp [Fintype.sum_bool]
      _ = 1 := siteProbability_true_add_false β J ω x
  have h2_nn := cylinderIndicator_nonneg obs a ω
  have h2_le := cylinderIndicator_le_one obs a ω
  rw [abs_le]
  constructor <;> linarith

private lemma siteCylDefect_nonneg (β : ℝ) (J : Couplings d) (x : Site d)
    (obs : Finset (Site d)) (a : Pattern obs) (ρ : SpinMeasure d) :
    0 ≤ siteCylDefect β J x obs a ρ := abs_nonneg _

private lemma siteCylDefect_le_one (β : ℝ) (J : Couplings d) (x : Site d)
    (obs : Finset (Site d)) (a : Pattern obs) (ρ : SpinMeasure d) :
    siteCylDefect β J x obs a ρ ≤ 1 := by
  unfold siteCylDefect
  calc
    |∫ ω, siteCylDiffFn β J x obs a ω ∂(ρ : Measure (Spins d))|
        ≤ ∫ ω, |siteCylDiffFn β J x obs a ω| ∂(ρ : Measure (Spins d)) := by
      simpa [Real.norm_eq_abs] using
        norm_integral_le_integral_norm (μ := (ρ : Measure (Spins d)))
          (siteCylDiffFn β J x obs a)
    _ ≤ ∫ _ω, (1 : ℝ) ∂(ρ : Measure (Spins d)) :=
      integral_mono_of_nonneg (ae_of_all _ fun _ => abs_nonneg _)
        (integrable_const (μ := (ρ : Measure (Spins d))) 1)
        (ae_of_all _ (abs_siteCylDiffFn_le_one β J x obs a))
    _ = 1 := by simp

private lemma continuous_siteCylDefect_joint (β : ℝ) (x : Site d) (obs : Finset (Site d))
    (a : Pattern obs) :
    Continuous (fun p : Couplings d × SpinMeasure d => siteCylDefect β p.1 x obs a p.2) := by
  let S : Finset (Site d) := {x} ∪ neighborFinset x ∪ obs
  have hexpand : ∀ p : Couplings d × SpinMeasure d,
      (∫ ω, siteCylDiffFn β p.1 x obs a ω ∂(p.2 : Measure (Spins d))) =
        ∑ c : Pattern S, siteCylDiffFn β p.1 x obs a (replace S c (fun _ => true)) *
          (∫ ω, cylinderIndicator S c ω ∂(p.2 : Measure (Spins d))) := by
    intro p
    have hpt : siteCylDiffFn β p.1 x obs a = fun ω =>
        ∑ c : Pattern S, siteCylDiffFn β p.1 x obs a (replace S c (fun _ => true)) *
          cylinderIndicator S c ω :=
      funext (eq_sum_cylinderIndicator_of_dependsOn (siteCylDiffFn_dependsOn β p.1 x obs a))
    conv_lhs => rw [hpt]; dsimp only
    rw [integral_finsetSum _ fun c _ =>
      ((continuous_cylinderIndicator S c).integrable_of_hasCompactSupport
        (HasCompactSupport.of_compactSpace _)).const_mul _]
    refine Finset.sum_congr rfl fun c _ => integral_const_mul _ _
  have heq : (fun p : Couplings d × SpinMeasure d => siteCylDefect β p.1 x obs a p.2) =
      fun p => |∑ c : Pattern S, siteCylDiffFn β p.1 x obs a (replace S c (fun _ => true)) *
        (∫ ω, cylinderIndicator S c ω ∂(p.2 : Measure (Spins d)))| := by
    funext p
    unfold siteCylDefect
    rw [hexpand p]
  rw [heq]
  refine (continuous_finsetSum _ fun c _ => ?_).abs
  have hc1 : Continuous (fun J : Couplings d =>
      siteCylDiffFn β J x obs a (replace S c (fun _ => true))) := by
    unfold siteCylDiffFn
    exact (continuous_finsetSum _ fun s _ =>
      (continuous_siteProbability β _ x s).mul continuous_const).sub continuous_const
  have hc2 : Continuous (fun ρ : SpinMeasure d =>
      ∫ ω, cylinderIndicator S c ω ∂(ρ : Measure (Spins d))) :=
    ProbabilityMeasure.continuous_integral_continuousMap
      (⟨cylinderIndicator S c, continuous_cylinderIndicator S c⟩ : C(Spins d, ℝ))
  exact (hc1.comp continuous_fst).mul (hc2.comp continuous_snd)

private lemma siteCylDiffFn_shift (β : ℝ) (J : Couplings d) (z : Site d) (x : Site d)
    (obs : Finset (Site d)) (a : Pattern obs) (ω : Spins d) :
    siteCylDiffFn β (shiftCouplings z J) x obs a (shiftSpins z ω) =
      siteCylDiffFn β J (x + z) (shiftRegion z obs) (shiftPattern z a) ω := by
  unfold siteCylDiffFn
  rw [cylinderIndicator_shift]
  congr 1
  refine Finset.sum_congr rfl fun s _ => ?_
  rw [siteProbability_shift]
  congr 1
  have hrep : replace {x} (fun _ => s) (shiftSpins z ω) =
      shiftSpins z (replace {x + z} (fun _ => s) ω) := by
    funext y
    by_cases hy : y = x
    · subst hy; simp [replace, shiftSpins]
    · have hyz : y + z ≠ x + z := fun hc => hy (add_right_cancel hc)
      simp [replace, shiftSpins, hy, hyz]
  rw [hrep, cylinderIndicator_shift]

private lemma siteCylDefect_quench_shift (β : ℝ) (J : Couplings d) (z : Site d) (t : ℝ≥0)
    (obs : Finset (Site d)) (a : Pattern obs) :
    siteCylDefect β (shiftCouplings z J) 0 obs a (quenchAtTime β t (shiftCouplings z J)) =
      siteCylDefect β J z (shiftRegion z obs) (shiftPattern z a) (quenchAtTime β t J) := by
  unfold siteCylDefect
  rw [← integral_quenchAtTime_shift β t J z (siteCylDiffFn_dependsOn β (shiftCouplings z J) 0 obs a)]
  congr 1
  refine integral_congr_ae (ae_of_all _ fun ω => ?_)
  simpa using siteCylDiffFn_shift β J z 0 obs a ω

private lemma siteCylDefect_boxSpinMeasure_le (β : ℝ) (J : Couplings d) (t : ℝ≥0) (n : ℕ)
    (x : box d n) (obs : Finset (Site d)) (a : Pattern obs) :
    siteCylDefect β J x.1 obs a (boxSpinMeasure β J t n) ≤
      boxSiteDefect β J (box d n) (t : ℝ) x := by
  unfold siteCylDefect
  rw [integral_boxSpinMeasure β J t n
    (continuous_of_dependsOn (siteCylDiffFn_dependsOn β J x.1 obs a)).measurable]
  let Λ := box d n
  let ρ : Pattern Λ → ℝ := boxDensity β J Λ (t : ℝ)
  let h : Pattern Λ → ℝ := fun c => cylinderIndicator obs a (replace Λ c (fun _ => true))
  have hreg_eq : regionExpectation β J t Λ (siteCylDiffFn β J x.1 obs a) =
      ∑ c : Pattern Λ, ρ c * siteCylDiffFn β J x.1 obs a (replace Λ c (fun _ => true)) := by
    unfold regionExpectation
    simp only [ρ, boxDensity, div_mul_eq_mul_div, ← Finset.sum_div, Finset.sum_mul]
    rw [Finset.sum_comm]
  rw [hreg_eq, ← Finset.sum_filter_add_sum_filter_not (s := Finset.univ)
    (p := fun c : Pattern Λ => c x = true)]
  have hfalse_eq : (∑ c ∈ Finset.univ.filter (fun c : Pattern Λ => ¬ c x = true),
        ρ c * siteCylDiffFn β J x.1 obs a (replace Λ c (fun _ => true))) =
      ∑ c ∈ Finset.univ.filter (fun c : Pattern Λ => c x = true),
        ρ (Function.update c x false) *
          siteCylDiffFn β J x.1 obs a (replace Λ (Function.update c x false) (fun _ => true)) := by
    refine Finset.sum_bij (fun (c : Pattern Λ) _ => Function.update c x true)
      (fun (c : Pattern Λ) _ => Finset.mem_filter.mpr ⟨Finset.mem_univ _, by simp⟩) ?_ ?_ ?_
    · intro c1 hc1 c2 hc2 heq
      rw [Finset.mem_filter] at hc1 hc2
      funext y
      by_cases hy : y = x
      · subst hy; cases h1 : c1 y <;> cases h2 : c2 y <;> simp_all
      · have := congr_fun heq y; simpa [Function.update_of_ne hy] using this
    · intro b hb
      rw [Finset.mem_filter] at hb
      refine ⟨Function.update b x false, Finset.mem_filter.mpr ⟨Finset.mem_univ _, by simp⟩, ?_⟩
      funext y
      by_cases hy : y = x
      · subst hy; simp [hb.2]
      · simp [Function.update_of_ne hy]
    · intro c hc
      rw [Finset.mem_filter] at hc
      have hcf : c x = false := by cases hv : c x <;> simp_all
      have hupd : Function.update (Function.update c x true) x false = c := by
        funext y; by_cases hy : y = x
        · subst hy; simp [hcf]
        · simp [Function.update_of_ne hy]
      rw [hupd]
  rw [hfalse_eq, ← Finset.sum_add_distrib]
  have hpair : ∀ c ∈ Finset.univ.filter (fun c : Pattern Λ => c x = true),
      ρ c * siteCylDiffFn β J x.1 obs a (replace Λ c (fun _ => true)) +
      ρ (Function.update c x false) *
        siteCylDiffFn β J x.1 obs a (replace Λ (Function.update c x false) (fun _ => true)) =
      ((ρ c + ρ (Function.update c x false)) *
          siteProbability β J (replace Λ c (fun _ => true)) x.1 true - ρ c) *
        (h c - h (Function.update c x false)) := by
    intro c hc
    rw [Finset.mem_filter] at hc
    set c' : Pattern Λ := Function.update c x false
    let r : ℝ := siteProbability β J (replace Λ c (fun _ => true)) x.1 true
    have hr' : siteProbability β J (replace Λ c' (fun _ => true)) x.1 true = r := by
      refine siteProbability_congr_neighbors β J (fun y hy => ?_) true
      have hnb : IsNeighbor x.1 y := mem_neighborFinset.mp hy
      have hyx : y ≠ x.1 := fun heq => not_isNeighbor_self x.1 (heq ▸ hnb)
      by_cases hyΛ : y ∈ Λ
      · have hne : (⟨y, hyΛ⟩ : Λ) ≠ x := fun heq => hyx (congr_arg Subtype.val heq)
        simp [c', replace, hyΛ, Function.update_of_ne hne]
      · simp [replace, hyΛ]
    have h1mr : siteProbability β J (replace Λ c (fun _ => true)) x.1 false = 1 - r := by
      linarith [siteProbability_true_add_false β J (replace Λ c (fun _ => true)) x.1]
    have h1mr' : siteProbability β J (replace Λ c' (fun _ => true)) x.1 false = 1 - r := by
      have hadd := siteProbability_true_add_false β J (replace Λ c' (fun _ => true)) x.1
      rw [hr'] at hadd
      linarith
    have hrepT1 : replace {x.1} (fun _ => true) (replace Λ c (fun _ => true)) =
        replace Λ c (fun _ => true) := by
      rw [replace_update_singleton c x true, Function.update_eq_self_iff.mpr hc.2.symm]
    have hrepF1 : replace {x.1} (fun _ => false) (replace Λ c (fun _ => true)) =
        replace Λ c' (fun _ => true) :=
      replace_update_singleton c x false _
    have hrepT2 : replace {x.1} (fun _ => true) (replace Λ c' (fun _ => true)) =
        replace Λ c (fun _ => true) := by
      rw [replace_update_singleton c' x true]
      congr 1; funext y; by_cases hy : y = x
      · subst hy; simp [hc.2]
      · simp [c', Function.update_of_ne hy]
    have hrepF2 : replace {x.1} (fun _ => false) (replace Λ c' (fun _ => true)) =
        replace Λ c' (fun _ => true) := by
      rw [replace_update_singleton c' x false]
      congr 1; funext y; by_cases hy : y = x
      · subst hy; simp [c']
      · simp [c', Function.update_of_ne hy]
    unfold siteCylDiffFn
    simp only [Fintype.sum_bool, hrepT1, hrepF1, hrepT2, hrepF2, h1mr, h1mr', hr']
    dsimp only [r, h]
    ring
  rw [Finset.sum_congr rfl hpair]
  calc
    |∑ c ∈ Finset.univ.filter (fun c : Pattern Λ => c x = true),
        ((ρ c + ρ (Function.update c x false)) *
            siteProbability β J (replace Λ c (fun _ => true)) x.1 true - ρ c) *
          (h c - h (Function.update c x false))|
        ≤ ∑ c ∈ Finset.univ.filter (fun c : Pattern Λ => c x = true),
          |((ρ c + ρ (Function.update c x false)) *
              siteProbability β J (replace Λ c (fun _ => true)) x.1 true - ρ c) *
            (h c - h (Function.update c x false))| :=
      Finset.abs_sum_le_sum_abs _ _
    _ ≤ ∑ c ∈ Finset.univ.filter (fun c : Pattern Λ => c x = true),
          |ρ c - (ρ c + ρ (Function.update c x false)) *
              siteProbability β J (replace Λ c (fun _ => true)) x.1 true| := by
      refine Finset.sum_le_sum fun c _ => ?_
      rw [abs_mul, abs_sub_comm]
      have hh : |h c - h (Function.update c x false)| ≤ 1 := by
        rw [abs_le]
        have h1 := cylinderIndicator_nonneg obs a (replace Λ c (fun _ => true))
        have h2 := cylinderIndicator_le_one obs a (replace Λ c (fun _ => true))
        have h3 := cylinderIndicator_nonneg obs a (replace Λ (Function.update c x false) (fun _ => true))
        have h4 := cylinderIndicator_le_one obs a (replace Λ (Function.update c x false) (fun _ => true))
        constructor <;> linarith
      calc
        |ρ c - (ρ c + ρ (Function.update c x false)) *
              siteProbability β J (replace Λ c (fun _ => true)) x.1 true| *
            |h c - h (Function.update c x false)|
            ≤ |ρ c - (ρ c + ρ (Function.update c x false)) *
                siteProbability β J (replace Λ c (fun _ => true)) x.1 true| * 1 :=
          mul_le_mul_of_nonneg_left hh (abs_nonneg _)
        _ = _ := mul_one _
    _ = boxSiteDefect β J Λ (t : ℝ) x := by
      unfold boxSiteDefect
      rw [Finset.sum_filter]

private def finMaxDefect (β : ℝ) (r : ℕ) (t : ℝ≥0) (J : Couplings d) : ℝ :=
  (Finset.univ : Finset (Pattern (box d r))).sup' Finset.univ_nonempty
    (fun a => siteCylDefect β J 0 (box d r) a (quenchAtTime β t J))

private def monoMaxDefect (β : ℝ) (R : ℕ) (t : ℝ≥0) (J : Couplings d) : ℝ :=
  (Finset.range (R + 1)).sup' (by simp) (fun r => finMaxDefect β r t J)

private lemma monoMaxDefect_nonneg (β : ℝ) (R : ℕ) (t : ℝ≥0) (J : Couplings d) :
    0 ≤ monoMaxDefect β R t J := by
  have h0 : 0 ∈ Finset.range (R + 1) := by simp
  have h1 : siteCylDefect β J 0 (box d 0) (fun _ => true) (quenchAtTime β t J) ≤
      finMaxDefect β 0 t J :=
    Finset.le_sup' (fun a => siteCylDefect β J 0 (box d 0) a (quenchAtTime β t J)) (Finset.mem_univ _)
  exact (siteCylDefect_nonneg _ _ _ _ _ _).trans (h1.trans
    (Finset.le_sup' (fun r => finMaxDefect β r t J) h0))

private lemma monoMaxDefect_le_one (β : ℝ) (R : ℕ) (t : ℝ≥0) (J : Couplings d) :
    monoMaxDefect β R t J ≤ 1 := by
  unfold monoMaxDefect
  refine Finset.sup'_le _ _ fun r _ => ?_
  unfold finMaxDefect
  refine Finset.sup'_le _ _ fun a _ => siteCylDefect_le_one _ _ _ _ _ _

private lemma monoMaxDefect_mono (β : ℝ) {R₁ R₂ : ℕ} (h : R₁ ≤ R₂) (t : ℝ≥0) (J : Couplings d) :
    monoMaxDefect β R₁ t J ≤ monoMaxDefect β R₂ t J := by
  unfold monoMaxDefect
  refine Finset.sup'_le _ _ fun r hr => ?_
  have hr2 : r ∈ Finset.range (R₂ + 1) := by
    rw [Finset.mem_range] at hr ⊢; omega
  exact Finset.le_sup' (fun r => finMaxDefect β r t J) hr2

private lemma siteCylDefect_le_monoMaxDefect (β : ℝ) {r R : ℕ} (hr : r ≤ R) (t : ℝ≥0)
    (J : Couplings d) (a : Pattern (box d r)) :
    siteCylDefect β J 0 (box d r) a (quenchAtTime β t J) ≤ monoMaxDefect β R t J := by
  have h1 : siteCylDefect β J 0 (box d r) a (quenchAtTime β t J) ≤ finMaxDefect β r t J :=
    Finset.le_sup' (fun b => siteCylDefect β J 0 (box d r) b (quenchAtTime β t J)) (Finset.mem_univ a)
  exact h1.trans (Finset.le_sup' (fun k => finMaxDefect β k t J)
    (Finset.mem_range.mpr (by omega)))

private lemma continuous_monoMaxDefect (β : ℝ) (R : ℕ) :
    Continuous (fun p : ℝ≥0 × Couplings d => monoMaxDefect β R p.1 p.2) := by
  unfold monoMaxDefect
  refine continuous_finset_sup' (Finset.range (R + 1)) (by simp)
    (fun r (p : ℝ≥0 × Couplings d) => finMaxDefect β r p.1 p.2) fun r _ => ?_
  unfold finMaxDefect
  refine continuous_finset_sup' Finset.univ Finset.univ_nonempty
    (fun a (p : ℝ≥0 × Couplings d) => siteCylDefect β p.2 0 (box d r) a (quenchAtTime β p.1 p.2))
    fun a _ => ?_
  exact (continuous_siteCylDefect_joint β 0 (box d r) a).comp
    (continuous_snd.prodMk (continuous_quenchAtTime_joint β))

private lemma monoMaxDefect_shift_le_boxSiteDefect (β : ℝ) (J : Couplings d)
    {R L n : ℕ} (hn : R + L + 2 ≤ n) {s T : ℝ≥0} (hsT : s ≤ T)
    (x : Site d) (hx_in : x ∈ box d (n - (R + L + 2))) :
    monoMaxDefect β R s (shiftCouplings x J) ≤
      boxSiteDefect β J (box d n) (s : ℝ) ⟨x, box_mono (Nat.sub_le n _) hx_in⟩ +
        (2 * ((box d (R + 1)).card : ℝ)) * (1 + (T : ℝ)) * fspTail d (T : ℝ) L := by
  let hxΛ : x ∈ box d n := box_mono (Nat.sub_le n _) hx_in
  unfold monoMaxDefect
  refine Finset.sup'_le _ _ fun r hr => ?_
  rw [Finset.mem_range] at hr
  unfold finMaxDefect
  refine Finset.sup'_le _ _ fun a _ => ?_
  rw [siteCylDefect_quench_shift]
  let obs := shiftRegion x (box d r)
  let a' := shiftPattern x a
  let B := shiftRegion x (box d (R + 1))
  have hBsub_fn : {x} ∪ neighborFinset x ∪ obs ⊆ B := by
    intro y hy
    simp only [Finset.mem_union, Finset.mem_singleton, mem_neighborFinset, obs, B,
      mem_shiftRegion_iff, mem_box_iff] at hy ⊢
    rcases hy with (rfl | ⟨i, rfl | rfl⟩) | hy
    · intro j; simp; omega
    · intro j
      by_cases hij : i = j
      · subst hij; simp [step]; omega
      · simp [step, hij]; omega
    · intro j
      by_cases hij : i = j
      · subst hij; simp [step]; omega
      · simp [step, hij]; omega
    · intro j
      have hj := hy j
      omega
  have hBsub_n : B ⊆ box d n := by
    intro z hz
    simp only [B, mem_shiftRegion_iff, mem_box_iff] at hz ⊢
    rw [mem_box_iff] at hx_in
    intro i
    have h1 : -(((R + 1 : ℕ) : ℤ)) ≤ z i - x i ∧ z i - x i ≤ ((R + 1 : ℕ) : ℤ) := hz i
    have h2 := hx_in i
    have hcast : ((n - (R + L + 2) : ℕ) : ℤ) = (n : ℤ) - ((R + L + 2 : ℕ) : ℤ) := by omega
    rw [hcast] at h2
    constructor <;> omega
  have hdist : ∀ y : Site d, y ∉ box d n → ∀ z ∈ B, L < l1Dist y z := by
    intro y hy z hz
    simp only [B, mem_shiftRegion_iff, mem_box_iff] at hz
    rw [mem_box_iff] at hx_in hy
    have hex : ∃ i : Fin d, ¬ (-(n : ℤ) ≤ y i ∧ y i ≤ (n : ℤ)) := by
      by_contra hall
      apply hy
      intro i; by_contra hi; exact hall ⟨i, hi⟩
    rcases hex with ⟨i, hi⟩
    have hz_i : -(((R + 1 : ℕ) : ℤ)) ≤ z i - x i ∧ z i - x i ≤ ((R + 1 : ℕ) : ℤ) := hz i
    have hx_i := hx_in i
    have hcast : ((n - (R + L + 2) : ℕ) : ℤ) = (n : ℤ) - ((R + L + 2 : ℕ) : ℤ) := by omega
    rw [hcast] at hx_i
    have hzi_abs : |z i| ≤ (n : ℤ) - (L : ℤ) - 1 := by
      rw [abs_le]; constructor <;> omega
    have hyi_abs : (n : ℤ) < |y i| := by
      rw [lt_abs]
      by_cases hle : -(n : ℤ) ≤ y i
      · left; omega
      · right; omega
    have hdiff : (L + 1 : ℤ) ≤ |y i - z i| := by
      have := abs_sub_abs_le_abs_sub (y i) (z i)
      omega
    have hnat : L + 1 ≤ (y i - z i).natAbs := by
      have : (|y i - z i| : ℤ) = ((y i - z i).natAbs : ℤ) := Int.abs_eq_natAbs (y i - z i)
      omega
    exact lt_of_lt_of_le (Nat.lt_succ_self L) (hnat.trans (coord_diff_le_l1Dist y z i))
  have hdepB : DependsOn B (siteCylDiffFn β J x obs a') :=
    dependsOn_mono hBsub_fn (siteCylDiffFn_dependsOn β J x obs a')
  have hfsp := abs_integral_quenchAtTime_sub_regionExpectation_le (β := β) (J := J) (t := s)
    hBsub_n hdepB zero_le_one (abs_siteCylDiffFn_le_one β J x obs a') hdist
  have hcardB : (B.card : ℝ) = ((box d (R + 1)).card : ℝ) := by
    simp [B, shiftRegion]
  rw [hcardB, mul_one] at hfsp
  have hbox_eq : regionExpectation β J s (box d n) (siteCylDiffFn β J x obs a') =
      ∫ ω, siteCylDiffFn β J x obs a' ω ∂(boxSpinMeasure β J s n : Measure (Spins d)) :=
    (integral_boxSpinMeasure β J s n (continuous_of_dependsOn hdepB).measurable).symm
  have hdiff_abs : siteCylDefect β J x obs a' (quenchAtTime β s J) -
      siteCylDefect β J x obs a' (boxSpinMeasure β J s n) ≤
      (2 * ((box d (R + 1)).card : ℝ)) * (1 + (s : ℝ)) * fspTail d (s : ℝ) L := by
    unfold siteCylDefect
    rw [← hbox_eq]
    exact (abs_sub_abs_le_abs_sub _ _).trans hfsp
  have hbox_le := siteCylDefect_boxSpinMeasure_le β J s n ⟨x, hxΛ⟩ obs a'
  have hmono_t : (2 * ((box d (R + 1)).card : ℝ)) * (1 + (s : ℝ)) * fspTail d (s : ℝ) L ≤
      (2 * ((box d (R + 1)).card : ℝ)) * (1 + (T : ℝ)) * fspTail d (T : ℝ) L := by
    have hsT' : (s : ℝ) ≤ (T : ℝ) := hsT
    have hfnn : 0 ≤ fspTail d (s : ℝ) L := fspTail_nonneg d s.coe_nonneg L
    gcongr
    exact fspTail_mono_time d s.coe_nonneg hsT' L
  linarith

attribute [irreducible] monoMaxDefect

private lemma integral_monoMaxDefect_sq_le (β : ℝ) (variance : ℝ≥0) (R T : ℕ) :
    4 * ∫ s in (0 : ℝ)..(T : ℝ),
        (∫ J, (monoMaxDefect β R (Real.toNNReal s) J) ^ 2
          ∂(disorderLaw d variance : Measure (Couplings d))) ≤
      (d : ℝ) * β ^ 2 * (variance : ℝ) := by
  let ν : Measure (Couplings d) := disorderLaw d variance
  let I : ℝ := 4 * ∫ s in (0 : ℝ)..(T : ℝ),
      (∫ J, (monoMaxDefect β R (Real.toNNReal s) J) ^ 2 ∂ν)
  have hcont_f : Continuous (fun p : ℝ × Couplings d =>
      (monoMaxDefect β R (Real.toNNReal p.1) p.2) ^ 2) :=
    ((continuous_monoMaxDefect β R).comp
      ((continuous_real_toNNReal.comp continuous_fst).prodMk continuous_snd)).pow 2
  -- Show for every L, I ≤ d * β^2 * variance + 4 * T * (2 * ε_L + ε_L^2), then let L → ∞
  suffices hforL : ∀ L : ℕ,
      let ε := (2 * ((box d (R + 1)).card : ℝ)) * (1 + (T : ℝ)) * fspTail d (T : ℝ) L
      I ≤ (d : ℝ) * β ^ 2 * (variance : ℝ) + 4 * (T : ℝ) * (2 * ε + ε ^ 2) by
    have hlim : Tendsto (fun L : ℕ =>
        let ε := (2 * ((box d (R + 1)).card : ℝ)) * (1 + (T : ℝ)) * fspTail d (T : ℝ) L
        (d : ℝ) * β ^ 2 * (variance : ℝ) + 4 * (T : ℝ) * (2 * ε + ε ^ 2))
        atTop (𝓝 ((d : ℝ) * β ^ 2 * (variance : ℝ))) := by
      have hε : Tendsto (fun L : ℕ =>
          (2 * ((box d (R + 1)).card : ℝ)) * (1 + (T : ℝ)) * fspTail d (T : ℝ) L) atTop (𝓝 0) := by
        simpa using (tendsto_fspTail d (T : ℝ)).const_mul
          ((2 * ((box d (R + 1)).card : ℝ)) * (1 + (T : ℝ)))
      have h1 := ((hε.const_mul 2).add (hε.pow 2)).const_mul (4 * (T : ℝ))
      simpa using tendsto_const_nhds.add h1
    exact ge_of_tendsto hlim (Eventually.of_forall hforL)
  intro L
  let ε : ℝ := (2 * ((box d (R + 1)).card : ℝ)) * (1 + (T : ℝ)) * fspTail d (T : ℝ) L
  have hε0 : 0 ≤ ε := by
    dsimp only [ε]
    have := fspTail_nonneg d (Nat.cast_nonneg T) L
    positivity
  let m : ℕ := R + L + 2
  -- For every n ≥ m, prove ((box d (n - m)).card / (box d n).card) * I ≤ d * β^2 * v + 4 * T * (2*ε + ε^2)
  have hforN : ∀ n : ℕ, m ≤ n →
      (((box d (n - m)).card : ℝ) / ((box d n).card : ℝ)) * I ≤
        (d : ℝ) * β ^ 2 * (variance : ℝ) + 4 * (T : ℝ) * (2 * ε + ε ^ 2) := by
    intro n hn
    have hcard_n_pos : (0 : ℝ) < ((box d n).card : ℝ) := by
      rw [card_box]; positivity
    have hpt_int : ∀ J : Couplings d,
        4 * ∫ s in (0 : ℝ)..(T : ℝ),
          ∑ x ∈ box d (n - m), (monoMaxDefect β R (Real.toNNReal s) (shiftCouplings x J)) ^ 2 ≤
        boxRelEnt β J (box d n) 0 +
          4 * ((box d (n - m)).card : ℝ) * (T : ℝ) * (2 * ε + ε ^ 2) := by
      intro J
      have hcont_lhs : Continuous (fun s : ℝ =>
          ∑ x ∈ box d (n - m), (monoMaxDefect β R (Real.toNNReal s) (shiftCouplings x J)) ^ 2) :=
        continuous_finsetSum _ fun x _ => by
          change Continuous ((fun p : ℝ × Couplings d =>
            (monoMaxDefect β R (Real.toNNReal p.1) p.2) ^ 2) ∘ fun s : ℝ => (s, shiftCouplings x J))
          exact hcont_f.comp (continuous_id.prodMk continuous_const)
      have hcont_rhs : Continuous (fun s : ℝ =>
          (∑ x : box d n, (boxSiteDefect β J (box d n) s x) ^ 2) +
            ((box d (n - m)).card : ℝ) * (2 * ε + ε ^ 2)) :=
        (continuous_finsetSum _ fun x _ => (continuous_boxSiteDefect_time β J (box d n) x).pow 2).add
          continuous_const
      have hmono_s : ∫ s in (0 : ℝ)..(T : ℝ),
            (∑ x ∈ box d (n - m), (monoMaxDefect β R (Real.toNNReal s) (shiftCouplings x J)) ^ 2) ≤
          ∫ s in (0 : ℝ)..(T : ℝ),
            ((∑ x : box d n, (boxSiteDefect β J (box d n) s x) ^ 2) +
              ((box d (n - m)).card : ℝ) * (2 * ε + ε ^ 2)) := by
        refine intervalIntegral.integral_mono_on (Nat.cast_nonneg T)
          (hcont_lhs.intervalIntegrable 0 T) (hcont_rhs.intervalIntegrable 0 T) fun s hs => ?_
        have hs_nn : 0 ≤ s := hs.1
        have hsT_nn : Real.toNNReal s ≤ (T : ℝ≥0) := by
          rw [← NNReal.coe_le_coe, Real.coe_toNNReal s hs_nn]
          exact hs.2
        have hstep1' : ∑ x ∈ (box d (n - m)).attach,
              (monoMaxDefect β R (Real.toNNReal s) (shiftCouplings x.1 J)) ^ 2 ≤
            (∑ x ∈ (box d (n - m)).attach,
              (boxSiteDefect β J (box d n) s ⟨x.1, box_mono (Nat.sub_le n m) x.2⟩) ^ 2) +
              ((box d (n - m)).card : ℝ) * (2 * ε + ε ^ 2) := by
          have hconst_sum : ((box d (n - m)).card : ℝ) * (2 * ε + ε ^ 2) =
              ∑ _x ∈ (box d (n - m)).attach, (2 * ε + ε ^ 2) := by
            rw [Finset.sum_const, Finset.card_attach, nsmul_eq_mul]
          rw [hconst_sum, ← Finset.sum_add_distrib]
          refine Finset.sum_le_sum fun x _ => ?_
          have hle : monoMaxDefect β R (Real.toNNReal s) (shiftCouplings x.1 J) ≤
              boxSiteDefect β J (box d n) s ⟨x.1, box_mono (Nat.sub_le n m) x.2⟩ + ε := by
            have h0 := monoMaxDefect_shift_le_boxSiteDefect β J hn hsT_nn x.1 x.2
            rwa [Real.coe_toNNReal s hs_nn] at h0
          have hu0 := monoMaxDefect_nonneg β R (Real.toNNReal s) (shiftCouplings x.1 J)
          have hv0 := boxSiteDefect_nonneg β J (box d n) s ⟨x.1, box_mono (Nat.sub_le n m) x.2⟩
          have hv1 := boxSiteDefect_le_one β J (box d n) hs_nn ⟨x.1, box_mono (Nat.sub_le n m) x.2⟩
          nlinarith
        have hstep2 : (∑ x ∈ (box d (n - m)).attach,
              (boxSiteDefect β J (box d n) s ⟨x.1, box_mono (Nat.sub_le n m) x.2⟩) ^ 2) ≤
            ∑ x : box d n, (boxSiteDefect β J (box d n) s x) ^ 2 := by
          have hinj : (∑ x ∈ (box d (n - m)).attach,
                (boxSiteDefect β J (box d n) s ⟨x.1, box_mono (Nat.sub_le n m) x.2⟩) ^ 2) =
              ∑ x ∈ Finset.univ.filter (fun x : box d n => x.1 ∈ box d (n - m)),
                (boxSiteDefect β J (box d n) s x) ^ 2 := by
            refine Finset.sum_bij (fun x _ => (⟨x.1, box_mono (Nat.sub_le n m) x.2⟩ : box d n))
              (fun x _ => Finset.mem_filter.mpr ⟨Finset.mem_univ _, x.2⟩) ?_ ?_ ?_
            · intro x1 _ x2 _ heq; exact Subtype.ext (congr_arg (Subtype.val : box d n → Site d) heq)
            · intro y hy; rw [Finset.mem_filter] at hy
              exact ⟨⟨y.1, hy.2⟩, Finset.mem_attach _ _, rfl⟩
            · intro _ _; rfl
          rw [hinj]
          exact Finset.sum_le_univ_sum_of_nonneg fun x => sq_nonneg _
        have hattach : (∑ x ∈ box d (n - m),
              (monoMaxDefect β R (Real.toNNReal s) (shiftCouplings x J)) ^ 2) =
            ∑ x ∈ (box d (n - m)).attach,
              (monoMaxDefect β R (Real.toNNReal s) (shiftCouplings x.1 J)) ^ 2 :=
          (Finset.sum_attach (box d (n - m)) _).symm
        rw [hattach]
        linarith
      have hcont_sum_def : Continuous (fun s : ℝ =>
          ∑ x : box d n, (boxSiteDefect β J (box d n) s x) ^ 2) :=
        continuous_finsetSum _ fun x _ => (continuous_boxSiteDefect_time β J (box d n) x).pow 2
      rw [intervalIntegral.integral_add (hcont_sum_def.intervalIntegrable 0 T)
        (continuous_const.intervalIntegrable 0 T), intervalIntegral.integral_const, sub_zero,
        smul_eq_mul] at hmono_s
      have hent_le := integral_sum_boxSiteDefect_sq_le β J (box d n) (Nat.cast_nonneg T)
      linarith
    -- Integrate hpt_int over J ~ disorderLaw and swap integrals with Fubini!
    have hlhs_int_J : ∀ x : Site d,
        Integrable (fun J : Couplings d =>
          ∫ s in (0 : ℝ)..(T : ℝ), (monoMaxDefect β R (Real.toNNReal s) (shiftCouplings x J)) ^ 2) ν := by
      intro x
      have hmeas_p : StronglyMeasurable (fun p : ℝ × Couplings d =>
          (monoMaxDefect β R (Real.toNNReal p.1) (shiftCouplings x p.2)) ^ 2) := by
        have hsh : Continuous (shiftCouplings x) :=
          continuous_pi fun b => continuous_apply (shiftBond x b)
        exact (hcont_f.comp (continuous_fst.prodMk (hsh.comp continuous_snd))).stronglyMeasurable
      have hbound : ∀ J : Couplings d,
          ‖∫ s in (0 : ℝ)..(T : ℝ), (monoMaxDefect β R (Real.toNNReal s) (shiftCouplings x J)) ^ 2‖ ≤
            (T : ℝ) := by
        intro J
        have hle := intervalIntegral.norm_integral_le_of_norm_le_const
          (f := fun s : ℝ => (monoMaxDefect β R (Real.toNNReal s) (shiftCouplings x J)) ^ 2)
          (a := (0 : ℝ)) (b := (T : ℝ)) (C := 1) fun s _ => by
            rw [Real.norm_eq_abs, abs_of_nonneg (sq_nonneg _)]
            have h0 := monoMaxDefect_nonneg β R (Real.toNNReal s) (shiftCouplings x J)
            have h1 := monoMaxDefect_le_one β R (Real.toNNReal s) (shiftCouplings x J)
            nlinarith
        have hT0 : (0 : ℝ) ≤ (T : ℝ) := Nat.cast_nonneg T
        simpa [abs_of_nonneg hT0] using hle
      refine Integrable.of_bound ?_ (T : ℝ) (ae_of_all _ hbound)
      have hstr : StronglyMeasurable (fun J : Couplings d =>
          ∫ s in Set.Ioc (0 : ℝ) (T : ℝ),
            (monoMaxDefect β R (Real.toNNReal s) (shiftCouplings x J)) ^ 2) :=
        StronglyMeasurable.integral_prod_left hmeas_p
      have heq_int : (fun J : Couplings d =>
          ∫ s in (0 : ℝ)..(T : ℝ), (monoMaxDefect β R (Real.toNNReal s) (shiftCouplings x J)) ^ 2) =
          fun J => ∫ s in Set.Ioc (0 : ℝ) (T : ℝ),
            (monoMaxDefect β R (Real.toNNReal s) (shiftCouplings x J)) ^ 2 :=
        funext fun J => intervalIntegral.integral_of_le (Nat.cast_nonneg T)
      rw [heq_int]
      exact hstr.aestronglyMeasurable
    have hfubini : ∀ x : Site d,
        (∫ J, (∫ s in (0 : ℝ)..(T : ℝ),
            (monoMaxDefect β R (Real.toNNReal s) (shiftCouplings x J)) ^ 2) ∂ν) =
          ∫ s in (0 : ℝ)..(T : ℝ),
            (∫ J, (monoMaxDefect β R (Real.toNNReal s) J) ^ 2 ∂ν) := by
      intro x
      rw [intervalIntegral.integral_of_le (Nat.cast_nonneg T)]
      simp_rw [intervalIntegral.integral_of_le (Nat.cast_nonneg T)]
      let μT : Measure ℝ := volume.restrict (Set.Ioc (0 : ℝ) (T : ℝ))
      have hsh : Continuous (shiftCouplings x) :=
        continuous_pi fun b => continuous_apply (shiftBond x b)
      have hprod_int : Integrable (fun p : Couplings d × ℝ =>
          (monoMaxDefect β R (Real.toNNReal p.2) (shiftCouplings x p.1)) ^ 2) (ν.prod μT) := by
        have hcont_p : Continuous (fun p : Couplings d × ℝ =>
            (monoMaxDefect β R (Real.toNNReal p.2) (shiftCouplings x p.1)) ^ 2) :=
          hcont_f.comp (continuous_snd.prodMk (hsh.comp continuous_fst))
        refine Integrable.of_bound hcont_p.aestronglyMeasurable 1 (ae_of_all _ fun p => ?_)
        rw [Real.norm_eq_abs, abs_of_nonneg (sq_nonneg _)]
        have h0 := monoMaxDefect_nonneg β R (Real.toNNReal p.2) (shiftCouplings x p.1)
        have h1 := monoMaxDefect_le_one β R (Real.toNNReal p.2) (shiftCouplings x p.1)
        nlinarith
      rw [integral_integral_swap hprod_int]
      refine setIntegral_congr_fun measurableSet_Ioc fun s _ => ?_
      exact integral_disorderLaw_shift d variance x
        (fun J => (monoMaxDefect β R (Real.toNNReal s) J) ^ 2)
    have hlhs_eval : (∫ J, 4 * (∫ s in (0 : ℝ)..(T : ℝ),
          ∑ x ∈ box d (n - m), (monoMaxDefect β R (Real.toNNReal s) (shiftCouplings x J)) ^ 2) ∂ν) =
        ((box d (n - m)).card : ℝ) * I := by
      have hswap_sum : ∀ J : Couplings d,
          (∫ s in (0 : ℝ)..(T : ℝ),
            ∑ x ∈ box d (n - m), (monoMaxDefect β R (Real.toNNReal s) (shiftCouplings x J)) ^ 2) =
          ∑ x ∈ box d (n - m), ∫ s in (0 : ℝ)..(T : ℝ),
            (monoMaxDefect β R (Real.toNNReal s) (shiftCouplings x J)) ^ 2 := fun J =>
        intervalIntegral.integral_finset_sum fun x _ =>
          (hcont_f.comp (continuous_id.prodMk continuous_const)).intervalIntegrable 0 T
      simp_rw [hswap_sum]
      rw [integral_const_mul, integral_finset_sum _ fun x _ => hlhs_int_J x]
      simp_rw [hfubini, Finset.sum_const, nsmul_eq_mul]
      dsimp only [I]
      ring
    have hint_lhs : Integrable (fun J : Couplings d => 4 * ∫ s in (0 : ℝ)..(T : ℝ),
          ∑ x ∈ box d (n - m), (monoMaxDefect β R (Real.toNNReal s) (shiftCouplings x J)) ^ 2) ν := by
      have heq : (fun J : Couplings d => 4 * ∫ s in (0 : ℝ)..(T : ℝ),
            ∑ x ∈ box d (n - m), (monoMaxDefect β R (Real.toNNReal s) (shiftCouplings x J)) ^ 2) =
          fun J => 4 * ∑ x ∈ box d (n - m), ∫ s in (0 : ℝ)..(T : ℝ),
            (monoMaxDefect β R (Real.toNNReal s) (shiftCouplings x J)) ^ 2 :=
        funext fun J => by
          congr 1
          exact intervalIntegral.integral_finset_sum fun x _ =>
            (hcont_f.comp (continuous_id.prodMk continuous_const)).intervalIntegrable 0 T
      rw [heq]
      exact (integrable_finset_sum _ fun x _ => hlhs_int_J x).const_mul 4
    have hent_info := integrable_and_integral_boxRelEnt_zero_le β variance (box d n)
    have hint_rhs : Integrable (fun J : Couplings d =>
        boxRelEnt β J (box d n) 0 +
          4 * ((box d (n - m)).card : ℝ) * (T : ℝ) * (2 * ε + ε ^ 2)) ν :=
      hent_info.1.add (integrable_const _)
    have havg := integral_mono hint_lhs hint_rhs hpt_int
    rw [hlhs_eval, integral_add hent_info.1 (integrable_const _)] at havg
    simp only [integral_const, probReal_univ, one_smul] at havg
    have hcard_le : ((box d (n - m)).card : ℝ) ≤ ((box d n).card : ℝ) := by
      exact_mod_cast Finset.card_le_card (box_mono (Nat.sub_le n m))
    have hdiv : (((box d (n - m)).card : ℝ) * I) / ((box d n).card : ℝ) ≤
        ((d : ℝ) * β ^ 2 * (variance : ℝ) * ((box d n).card : ℝ) +
          4 * ((box d (n - m)).card : ℝ) * (T : ℝ) * (2 * ε + ε ^ 2)) / ((box d n).card : ℝ) := by
      refine div_le_div_of_nonneg_right ?_ hcard_n_pos.le
      linarith [hent_info.2]
    have h1 : (((box d (n - m)).card : ℝ) / ((box d n).card : ℝ)) * I =
        (((box d (n - m)).card : ℝ) * I) / ((box d n).card : ℝ) := by ring
    rw [h1]
    refine hdiv.trans ?_
    rw [add_div, mul_div_cancel_right₀ _ hcard_n_pos.ne']
    gcongr
    calc
      4 * ((box d (n - m)).card : ℝ) * (T : ℝ) * (2 * ε + ε ^ 2) / ((box d n).card : ℝ)
          ≤ 4 * ((box d n).card : ℝ) * (T : ℝ) * (2 * ε + ε ^ 2) / ((box d n).card : ℝ) := by
        gcongr
      _ = 4 * (T : ℝ) * (2 * ε + ε ^ 2) := by field_simp [hcard_n_pos.ne']
  -- Let n → ∞ so ((box d (n - m)).card / (box d n).card) → 1
  have hratio_lim : Tendsto (fun n : ℕ => ((box d (n - m)).card : ℝ) / ((box d n).card : ℝ))
      atTop (𝓝 1) := by
    have hbase : Tendsto (fun n : ℕ => (2 * ((n - m : ℕ) : ℝ) + 1) / (2 * (n : ℝ) + 1))
        atTop (𝓝 1) := by
      have hev : ∀ᶠ n : ℕ in atTop,
          (2 * ((n - m : ℕ) : ℝ) + 1) / (2 * (n : ℝ) + 1) =
            1 - (2 * (m : ℝ)) / (2 * (n : ℝ) + 1) := by
        filter_upwards [eventually_ge_atTop m] with n hn
        have hpos : (2 * (n : ℝ) + 1) ≠ 0 := by positivity
        rw [Nat.cast_sub hn]
        field_simp [hpos]
        ring
      have hzero : Tendsto (fun n : ℕ => (2 * (m : ℝ)) / (2 * (n : ℝ) + 1)) atTop (𝓝 0) :=
        tendsto_const_nhds.div_atTop
          (((tendsto_natCast_atTop_atTop.const_mul_atTop (by norm_num : (0 : ℝ) < 2)).atTop_add
            tendsto_const_nhds))
      have h1 : Tendsto (fun n : ℕ => 1 - (2 * (m : ℝ)) / (2 * (n : ℝ) + 1)) atTop (𝓝 1) := by
        simpa using tendsto_const_nhds.sub hzero
      exact h1.congr' (hev.mono fun _ h => h.symm)
    have hpow := hbase.pow d
    rw [one_pow] at hpow
    refine hpow.congr fun n => ?_
    simp only [card_box, Nat.cast_pow, Nat.cast_add, Nat.cast_mul, Nat.cast_ofNat, Nat.cast_one,
      div_pow]
  have hlim_lhs : Tendsto (fun n : ℕ => (((box d (n - m)).card : ℝ) / ((box d n).card : ℝ)) * I)
      atTop (𝓝 I) := by
    simpa using hratio_lim.mul_const I
  exact le_of_tendsto hlim_lhs (eventually_ge_atTop m |>.mono hforN)

/-! Monotone convergence to `ℝ≥0∞` integral on `[0, ∞)` and extraction of a good time sequence. -/

private def supDefectSq (d : ℕ) (β : ℝ) (s : ℝ) (J : Couplings d) : ENNReal :=
  ⨆ R : ℕ, ENNReal.ofReal ((monoMaxDefect β R (Real.toNNReal s) J) ^ 2)

private def meanSupDefectSq (d : ℕ) (β : ℝ) (variance : ℝ≥0) (s : ℝ) : ENNReal :=
  ∫⁻ J, supDefectSq d β s J ∂(disorderLaw d variance : Measure (Couplings d))

private lemma lintegral_meanSupDefectSq_Ici_le (β : ℝ) (variance : ℝ≥0) :
    ∫⁻ s in Set.Ici (0 : ℝ), meanSupDefectSq d β variance s ≤
      ENNReal.ofReal ((d : ℝ) * β ^ 2 * (variance : ℝ) / 4) := by
  let ν : Measure (Couplings d) := disorderLaw d variance
  have hmeas_R : ∀ R : ℕ, Measurable (fun p : ℝ × Couplings d =>
      ENNReal.ofReal ((monoMaxDefect β R (Real.toNNReal p.1) p.2) ^ 2)) := fun R =>
    ENNReal.continuous_ofReal.measurable.comp
      (((continuous_monoMaxDefect β R).comp
        ((continuous_real_toNNReal.comp continuous_fst).prodMk continuous_snd)).pow 2).measurable
  have hmono_R : Monotone (fun R : ℕ => fun (s : ℝ) (J : Couplings d) =>
      ENNReal.ofReal ((monoMaxDefect β R (Real.toNNReal s) J) ^ 2)) := by
    intro R₁ R₂ h s J
    refine ENNReal.ofReal_le_ofReal ?_
    have h0 := monoMaxDefect_nonneg β R₁ (Real.toNNReal s) J
    have hle := monoMaxDefect_mono β h (Real.toNNReal s) J
    nlinarith
  have hmean_eq : ∀ s : ℝ, meanSupDefectSq d β variance s =
      ⨆ R : ℕ, ∫⁻ J, ENNReal.ofReal ((monoMaxDefect β R (Real.toNNReal s) J) ^ 2) ∂ν := by
    intro s
    unfold meanSupDefectSq supDefectSq
    exact lintegral_iSup
      (fun R => (hmeas_R R).comp ((measurable_const : Measurable (fun _ : Couplings d => s)).prodMk measurable_id))
      (fun R₁ R₂ h J => hmono_R h s J)
  have hT_bound : ∀ T : ℕ, ∫⁻ s in Set.Ioc (0 : ℝ) (T : ℝ), meanSupDefectSq d β variance s ≤
      ENNReal.ofReal ((d : ℝ) * β ^ 2 * (variance : ℝ) / 4) := by
    intro T
    simp_rw [hmean_eq]
    rw [lintegral_iSup]
    · refine iSup_le fun R => ?_
      have hreal_bound := integral_monoMaxDefect_sq_le (d := d) β variance R T
      rw [intervalIntegral.integral_of_le (Nat.cast_nonneg T)] at hreal_bound
      have hinner_eq : ∀ s : ℝ,
          (∫⁻ J, ENNReal.ofReal ((monoMaxDefect β R (Real.toNNReal s) J) ^ 2) ∂ν) =
          ENNReal.ofReal (∫ J, (monoMaxDefect β R (Real.toNNReal s) J) ^ 2 ∂ν) := by
        intro s
        have hcont_J : Continuous (fun J : Couplings d =>
            (monoMaxDefect β R (Real.toNNReal s) J) ^ 2) :=
          ((continuous_monoMaxDefect β R).comp (continuous_const.prodMk continuous_id)).pow 2
        have hint_J : Integrable (fun J : Couplings d =>
            (monoMaxDefect β R (Real.toNNReal s) J) ^ 2) ν := by
          refine Integrable.of_bound hcont_J.aestronglyMeasurable 1 (ae_of_all _ fun J => ?_)
          rw [Real.norm_eq_abs, abs_of_nonneg (sq_nonneg _)]
          have h0 := monoMaxDefect_nonneg β R (Real.toNNReal s) J
          have h1 := monoMaxDefect_le_one β R (Real.toNNReal s) J
          nlinarith
        exact (ofReal_integral_eq_lintegral_ofReal hint_J (ae_of_all _ fun _ => sq_nonneg _)).symm
      simp_rw [hinner_eq]
      have houter_int : IntegrableOn (fun s : ℝ =>
          ∫ J, (monoMaxDefect β R (Real.toNNReal s) J) ^ 2 ∂ν) (Set.Ioc (0 : ℝ) (T : ℝ)) := by
        have hstr : StronglyMeasurable (fun s : ℝ =>
            ∫ J, (monoMaxDefect β R (Real.toNNReal s) J) ^ 2 ∂ν) :=
          StronglyMeasurable.integral_prod_right
            (((continuous_monoMaxDefect β R).comp
              ((continuous_real_toNNReal.comp continuous_fst).prodMk continuous_snd)).pow 2).stronglyMeasurable
        refine Integrable.of_bound hstr.aestronglyMeasurable 1 (ae_of_all _ fun s => ?_)
        rw [Real.norm_eq_abs, abs_of_nonneg (integral_nonneg fun _ => sq_nonneg _)]
        calc
          ∫ J, (monoMaxDefect β R (Real.toNNReal s) J) ^ 2 ∂ν
              ≤ ∫ _J, (1 : ℝ) ∂ν :=
            integral_mono_of_nonneg (ae_of_all _ fun _ => sq_nonneg _) (integrable_const 1)
              (ae_of_all _ fun J => by
                have h0 := monoMaxDefect_nonneg β R (Real.toNNReal s) J
                have h1 := monoMaxDefect_le_one β R (Real.toNNReal s) J
                nlinarith)
          _ = 1 := by simp [ν]
      rw [← ofReal_integral_eq_lintegral_ofReal houter_int
        (ae_of_all _ fun _ => integral_nonneg fun _ => sq_nonneg _)]
      refine ENNReal.ofReal_le_ofReal ?_
      linarith
    · intro R
      exact (hmeas_R R).lintegral_prod_right'
    · intro R₁ R₂ h s
      exact lintegral_mono fun J => hmono_R h s J
  have hIci_eq : ∫⁻ s in Set.Ici (0 : ℝ), meanSupDefectSq d β variance s =
      ∫⁻ s in Set.Ioi (0 : ℝ), meanSupDefectSq d β variance s :=
    setLIntegral_congr MeasureTheory.Ioi_ae_eq_Ici.symm
  have hIoi_ind : ∀ s : ℝ,
      (Set.Ioi (0 : ℝ)).indicator (meanSupDefectSq d β variance) s =
        ⨆ T : ℕ, (Set.Ioc (0 : ℝ) (T : ℝ)).indicator (meanSupDefectSq d β variance) s := by
    intro s
    by_cases hs : s ∈ Set.Ioi (0 : ℝ)
    · rw [Set.indicator_of_mem hs]
      refine le_antisymm ?_ ?_
      · obtain ⟨T, hT⟩ := exists_nat_ge s
        have hmem : s ∈ Set.Ioc (0 : ℝ) (T : ℝ) := ⟨hs, hT⟩
        calc
          meanSupDefectSq d β variance s
              = (Set.Ioc (0 : ℝ) (T : ℝ)).indicator (meanSupDefectSq d β variance) s :=
            (Set.indicator_of_mem hmem _).symm
          _ ≤ ⨆ T' : ℕ, (Set.Ioc (0 : ℝ) (T' : ℝ)).indicator (meanSupDefectSq d β variance) s :=
            le_iSup (fun T' : ℕ =>
              (Set.Ioc (0 : ℝ) (T' : ℝ)).indicator (meanSupDefectSq d β variance) s) T
      · refine iSup_le fun T => ?_
        by_cases hmem : s ∈ Set.Ioc (0 : ℝ) (T : ℝ)
        · rw [Set.indicator_of_mem hmem]
        · rw [Set.indicator_of_notMem hmem]; exact zero_le
    · rw [Set.indicator_of_notMem hs]
      symm
      refine le_antisymm (iSup_le fun T => ?_) zero_le
      have hnot : s ∉ Set.Ioc (0 : ℝ) (T : ℝ) := fun h => hs h.1
      rw [Set.indicator_of_notMem hnot]
  have hmeas_mean : Measurable (meanSupDefectSq d β variance) := by
    have hmean_eq' : meanSupDefectSq d β variance = fun s =>
        ⨆ R : ℕ, ∫⁻ J, ENNReal.ofReal ((monoMaxDefect β R (Real.toNNReal s) J) ^ 2) ∂ν :=
      funext hmean_eq
    rw [hmean_eq']
    exact Measurable.iSup fun R => (hmeas_R R).lintegral_prod_right'
  rw [hIci_eq, ← lintegral_indicator measurableSet_Ioi]
  simp_rw [hIoi_ind]
  rw [lintegral_iSup
    (fun T => hmeas_mean.indicator measurableSet_Ioc)
    (fun T₁ T₂ h s => by
      by_cases hm : s ∈ Set.Ioc (0 : ℝ) (T₁ : ℝ)
      · have hm2 : s ∈ Set.Ioc (0 : ℝ) (T₂ : ℝ) :=
          ⟨hm.1, hm.2.trans (Nat.cast_le.mpr h)⟩
        rw [Set.indicator_of_mem hm, Set.indicator_of_mem hm2]
      · rw [Set.indicator_of_notMem hm]; exact zero_le)]
  refine iSup_le fun T => ?_
  rw [lintegral_indicator measurableSet_Ioc]
  exact hT_bound T

private lemma exists_good_times (β : ℝ) (variance : ℝ≥0) :
    ∃ times : ℕ → ℝ≥0, Tendsto times atTop atTop ∧
      ∀ (x : Site d) (obs : Finset (Site d)) (a : Pattern obs),
        Tendsto (fun k => ∫ J, siteCylDefect β J x obs a (quenchAtTime β (times k) J)
          ∂(disorderLaw d variance : Measure (Couplings d))) atTop (𝓝 0) := by
  let ν : Measure (Couplings d) := disorderLaw d variance
  let A : ℝ → ENNReal := meanSupDefectSq d β variance
  have hA_meas : Measurable A := by
    unfold A meanSupDefectSq supDefectSq
    have hmeas_p : Measurable (fun p : ℝ × Couplings d =>
        ⨆ R : ℕ, ENNReal.ofReal ((monoMaxDefect β R (Real.toNNReal p.1) p.2) ^ 2)) :=
      Measurable.iSup fun R =>
        ENNReal.continuous_ofReal.measurable.comp
          (((continuous_monoMaxDefect β R).comp
            ((continuous_real_toNNReal.comp continuous_fst).prodMk continuous_snd)).pow 2).measurable
    exact hmeas_p.lintegral_prod_right'
  have htotal_lt : ∫⁻ s in Set.Ici (0 : ℝ), A s < ⊤ :=
    (lintegral_meanSupDefectSq_Ici_le β variance).trans_lt ENNReal.ofReal_lt_top
  have hsplit : (∑' k : ℕ, ∫⁻ s in Set.Ico (k : ℝ) ((k + 1 : ℕ) : ℝ), A s) =
      ∫⁻ s in Set.Ici (0 : ℝ), A s := by
    have hunion : Set.Ici (0 : ℝ) = ⋃ k : ℕ, Set.Ico (k : ℝ) ((k + 1 : ℕ) : ℝ) := by
      ext s
      simp only [Set.mem_Ici, Set.mem_iUnion, Set.mem_Ico]
      constructor
      · intro hs
        refine ⟨Nat.floor s, Nat.floor_le hs, ?_⟩
        exact_mod_cast Nat.lt_floor_add_one s
      · rintro ⟨k, hk, _⟩
        exact (Nat.cast_nonneg k).trans hk
    have hdisj : Pairwise (fun i j : ℕ =>
        Disjoint (Set.Ico (i : ℝ) ((i + 1 : ℕ) : ℝ)) (Set.Ico (j : ℝ) ((j + 1 : ℕ) : ℝ))) := by
      intro i j hij
      rw [Set.disjoint_left]
      intro s hsi hsj
      rcases lt_or_gt_of_ne hij with hlt | hgt
      · have : ((i + 1 : ℕ) : ℝ) ≤ (j : ℝ) := by exact_mod_cast hlt
        linarith [hsi.2, hsj.1]
      · have : ((j + 1 : ℕ) : ℝ) ≤ (i : ℝ) := by exact_mod_cast hgt
        linarith [hsj.2, hsi.1]
    rw [hunion, lintegral_iUnion (fun k => measurableSet_Ico) hdisj]
  have htsum_ne_top : (∑' k : ℕ, ∫⁻ s in Set.Ico (k : ℝ) ((k + 1 : ℕ) : ℝ), A s) ≠ ⊤ := by
    rw [hsplit]; exact htotal_lt.ne
  have hIco_tendsto : Tendsto (fun k : ℕ => ∫⁻ s in Set.Ico (k : ℝ) ((k + 1 : ℕ) : ℝ), A s)
      atTop (𝓝 0) :=
    ENNReal.tendsto_atTop_zero_of_tsum_ne_top htsum_ne_top
  have hex_s : ∀ k : ℕ, ∃ s ∈ Set.Ico (k : ℝ) ((k + 1 : ℕ) : ℝ),
      A s ≤ (∫⁻ u in Set.Ico (k : ℝ) ((k + 1 : ℕ) : ℝ), A u) +
        ENNReal.ofReal (1 / ((k : ℝ) + 1)) := by
    intro k
    let c := ∫⁻ u in Set.Ico (k : ℝ) ((k + 1 : ℕ) : ℝ), A u
    have hc_ne_top : c ≠ ⊤ := ne_top_of_le_ne_top htsum_ne_top
      (ENNReal.le_tsum (f := fun j : ℕ => ∫⁻ u in Set.Ico (j : ℝ) ((j + 1 : ℕ) : ℝ), A u) k)
    let δ : ENNReal := ENNReal.ofReal (1 / ((k : ℝ) + 1))
    have hδ_pos : 0 < δ := ENNReal.ofReal_pos.mpr (by positivity)
    by_contra hall
    push Not at hall
    have hge : c + δ ≤ c := by
      have hvol : volume (Set.Ico (k : ℝ) ((k + 1 : ℕ) : ℝ)) = 1 := by
        rw [Real.volume_Ico]
        have : ((k + 1 : ℕ) : ℝ) - (k : ℝ) = 1 := by push_cast; ring
        rw [this, ENNReal.ofReal_one]
      calc
        c + δ = (c + δ) * volume (Set.Ico (k : ℝ) ((k + 1 : ℕ) : ℝ)) := by rw [hvol, mul_one]
        _ = ∫⁻ _u in Set.Ico (k : ℝ) ((k + 1 : ℕ) : ℝ), (c + δ) := by
          rw [setLIntegral_const]
        _ ≤ ∫⁻ u in Set.Ico (k : ℝ) ((k + 1 : ℕ) : ℝ), A u :=
          setLIntegral_mono' measurableSet_Ico fun u hu => (hall u hu).le
    have hlt : c < c + δ := ENNReal.lt_add_right hc_ne_top hδ_pos.ne'
    exact not_lt_of_ge hge hlt
  choose s_seq hs_mem hs_le using hex_s
  let times : ℕ → ℝ≥0 := fun k => Real.toNNReal (s_seq k)
  have htimes_ge : ∀ k : ℕ, (k : ℝ≥0) ≤ times k := fun k => by
    rw [← NNReal.coe_le_coe, Real.coe_toNNReal _ ((Nat.cast_nonneg k).trans (hs_mem k).1)]
    exact (hs_mem k).1
  have htimes_top : Tendsto times atTop atTop :=
    tendsto_atTop_mono htimes_ge tendsto_natCast_atTop_atTop
  have hA_tendsto : Tendsto (fun k : ℕ => A (times k : ℝ)) atTop (𝓝 0) := by
    have hδ_lim : Tendsto (fun k : ℕ => ENNReal.ofReal (1 / ((k : ℝ) + 1))) atTop (𝓝 0) := by
      rw [← ENNReal.ofReal_zero]
      exact (ENNReal.continuous_ofReal.tendsto 0).comp
        (tendsto_const_nhds.div_atTop
          (tendsto_natCast_atTop_atTop.atTop_add tendsto_const_nhds))
    have hsum_lim : Tendsto (fun k : ℕ =>
        (∫⁻ u in Set.Ico (k : ℝ) ((k + 1 : ℕ) : ℝ), A u) +
          ENNReal.ofReal (1 / ((k : ℝ) + 1))) atTop (𝓝 0) := by
      simpa using hIco_tendsto.add hδ_lim
    refine tendsto_of_tendsto_of_tendsto_of_le_of_le tendsto_const_nhds hsum_lim (fun _ => bot_le)
      fun k => ?_
    have hcoe : (times k : ℝ) = s_seq k :=
      Real.coe_toNNReal _ ((Nat.cast_nonneg k).trans (hs_mem k).1)
    rw [hcoe]
    exact hs_le k
  refine ⟨times, htimes_top, fun x obs a => ?_⟩
  -- Reduce general (x, obs, a) to shifted (0, box d r, c) via finite sum decomposition
  let obs0 : Finset (Site d) := shiftRegion (-x) obs
  obtain ⟨r, hr⟩ := exists_box_superset obs0
  have hsub : obs ⊆ shiftRegion x (box d r) := by
    intro y hy
    rw [mem_shiftRegion_iff]
    have hy0 : y - x ∈ obs0 := by
      rw [mem_shiftRegion_iff]; simpa [sub_eq_add_neg] using hy
    exact hr hy0
  have hdecomp : ∀ (J : Couplings d) (ρ : SpinMeasure d),
      siteCylDefect β J x obs a ρ ≤
        ∑ c : Pattern (box d r),
          siteCylDefect β J x (shiftRegion x (box d r)) (shiftPattern x c) ρ := by
    intro J ρ
    let S := shiftRegion x (box d r)
    have hpt : ∀ ω : Spins d, siteCylDiffFn β J x obs a ω =
        ∑ c : Pattern S, (if ∀ y : obs, c ⟨y.1, hsub y.2⟩ = a y then (1 : ℝ) else 0) *
          siteCylDiffFn β J x S c ω := by
      intro ω
      unfold siteCylDiffFn
      rw [cylinderIndicator_eq_sum_superset hsub a ω]
      simp_rw [cylinderIndicator_eq_sum_superset hsub a (replace {x} _ ω), Finset.mul_sum]
      rw [Finset.sum_comm, ← Finset.sum_sub_distrib]
      refine Finset.sum_congr rfl fun c _ => ?_
      rw [mul_sub, Finset.mul_sum]
      congr 1
      refine Finset.sum_congr rfl fun s _ => by ring
    unfold siteCylDefect
    rw [show (∫ ω, siteCylDiffFn β J x obs a ω ∂(ρ : Measure (Spins d))) =
        ∑ c : Pattern S, (if ∀ y : obs, c ⟨y.1, hsub y.2⟩ = a y then (1 : ℝ) else 0) *
          (∫ ω, siteCylDiffFn β J x S c ω ∂(ρ : Measure (Spins d))) by
      simp_rw [hpt]
      rw [integral_finsetSum _ fun c _ =>
        ((continuous_of_dependsOn (siteCylDiffFn_dependsOn β J x S c)).integrable_of_hasCompactSupport
          (HasCompactSupport.of_compactSpace _)).const_mul _]
      refine Finset.sum_congr rfl fun c _ => integral_const_mul _ _]
    calc
      |∑ c : Pattern S, (if ∀ y : obs, c ⟨y.1, hsub y.2⟩ = a y then (1 : ℝ) else 0) *
            (∫ ω, siteCylDiffFn β J x S c ω ∂(ρ : Measure (Spins d)))|
          ≤ ∑ c : Pattern S, |(if ∀ y : obs, c ⟨y.1, hsub y.2⟩ = a y then (1 : ℝ) else 0) *
              (∫ ω, siteCylDiffFn β J x S c ω ∂(ρ : Measure (Spins d)))| :=
        Finset.abs_sum_le_sum_abs _ _
      _ ≤ ∑ c : Pattern S, |∫ ω, siteCylDiffFn β J x S c ω ∂(ρ : Measure (Spins d))| := by
        refine Finset.sum_le_sum fun c _ => ?_
        split_ifs <;> simp
      _ = ∑ c : Pattern (box d r),
            |∫ ω, siteCylDiffFn β J x S (shiftPattern x c) ω ∂(ρ : Measure (Spins d))| :=
        (Equiv.sum_comp (shiftPattern x) _).symm
  have hsingle_lim : ∀ c : Pattern (box d r),
      Tendsto (fun k => ∫ J, siteCylDefect β J x (shiftRegion x (box d r)) (shiftPattern x c)
        (quenchAtTime β (times k) J) ∂ν) atTop (𝓝 0) := by
    intro c
    have hshift_eq : ∀ k : ℕ,
        (∫ J, siteCylDefect β J x (shiftRegion x (box d r)) (shiftPattern x c)
            (quenchAtTime β (times k) J) ∂ν) =
          ∫ J, siteCylDefect β J 0 (box d r) c (quenchAtTime β (times k) J) ∂ν := by
      intro k
      rw [← integral_disorderLaw_shift d variance x
        (fun J => siteCylDefect β J 0 (box d r) c (quenchAtTime β (times k) J))]
      refine integral_congr_ae (ae_of_all _ fun J => ?_)
      exact (siteCylDefect_quench_shift β J x (times k) (box d r) c).symm
    simp_rw [hshift_eq]
    -- Bound (∫ f dν)^2 ≤ ∫ f^2 dν ≤ (A (times k)).toReal → 0
    have hbound : ∀ k : ℕ,
        (∫ J, siteCylDefect β J 0 (box d r) c (quenchAtTime β (times k) J) ∂ν) ≤
          Real.sqrt (A (times k : ℝ)).toReal := by
      intro k
      let f : Couplings d → ℝ := fun J =>
        siteCylDefect β J 0 (box d r) c (quenchAtTime β (times k) J)
      have hf_cont : Continuous f :=
        (continuous_siteCylDefect_joint β 0 (box d r) c).comp
          (continuous_id.prodMk (continuous_quenchAtTime β (times k)))
      have hf_int : Integrable f ν :=
        Integrable.of_bound hf_cont.aestronglyMeasurable 1 (ae_of_all _ fun J => by
          rw [Real.norm_eq_abs, abs_of_nonneg (siteCylDefect_nonneg _ _ _ _ _ _)]
          exact siteCylDefect_le_one _ _ _ _ _ _)
      have hf2_int : Integrable (fun J => (f J) ^ 2) ν :=
        Integrable.of_bound (hf_cont.pow 2).aestronglyMeasurable 1 (ae_of_all _ fun J => by
          rw [Real.norm_eq_abs, abs_of_nonneg (sq_nonneg _)]
          have h0 := siteCylDefect_nonneg β J 0 (box d r) c (quenchAtTime β (times k) J)
          have h1 := siteCylDefect_le_one β J 0 (box d r) c (quenchAtTime β (times k) J)
          nlinarith)
      have hsq_le : (∫ J, f J ∂ν) ^ 2 ≤ ∫ J, (f J) ^ 2 ∂ν := by
        have hnonneg : 0 ≤ ∫ J, (f J - ∫ J', f J' ∂ν) ^ 2 ∂ν :=
          integral_nonneg fun _ => sq_nonneg _
        let μf : ℝ := ∫ J', f J' ∂ν
        have hexp : (fun J : Couplings d => (f J - μf) ^ 2) =
            fun J => ((f J) ^ 2 - (2 * μf) * f J) + μf ^ 2 := by
          funext J; ring
        have hsub_int : Integrable (fun J : Couplings d => (f J) ^ 2 - (2 * μf) * f J) ν :=
          hf2_int.sub (hf_int.const_mul (2 * μf))
        rw [hexp, integral_add hsub_int (integrable_const (μf ^ 2)),
          integral_sub hf2_int (hf_int.const_mul (2 * μf)), integral_const_mul] at hnonneg
        simp only [integral_const, probReal_univ, one_smul] at hnonneg
        change 0 ≤ (∫ J, (f J) ^ 2 ∂ν) - 2 * μf * μf + μf ^ 2 at hnonneg
        linarith
      have hle_A : ENNReal.ofReal (∫ J, (f J) ^ 2 ∂ν) ≤ A (times k : ℝ) := by
        rw [ofReal_integral_eq_lintegral_ofReal hf2_int (ae_of_all _ fun _ => sq_nonneg _)]
        refine lintegral_mono fun J => ?_
        have hle_m : f J ≤ monoMaxDefect β r (times k) J :=
          siteCylDefect_le_monoMaxDefect β le_rfl (times k) J c
        have hsq_m : (f J) ^ 2 ≤ (monoMaxDefect β r (times k) J) ^ 2 := by
          have h0 := siteCylDefect_nonneg β J 0 (box d r) c (quenchAtTime β (times k) J)
          nlinarith
        have hsq_m' : (f J) ^ 2 ≤ (monoMaxDefect β r (Real.toNNReal (times k : ℝ)) J) ^ 2 := by
          rwa [Real.toNNReal_coe]
        unfold supDefectSq
        exact (ENNReal.ofReal_le_ofReal hsq_m').trans
          (le_iSup (fun R : ℕ =>
            ENNReal.ofReal ((monoMaxDefect β R (Real.toNNReal (times k : ℝ)) J) ^ 2)) r)
      have hA_ne_top : A (times k : ℝ) ≠ ⊤ := by
        have hcoe : (times k : ℝ) = s_seq k :=
          Real.coe_toNNReal _ ((Nat.cast_nonneg k).trans (hs_mem k).1)
        rw [hcoe]
        refine ne_top_of_le_ne_top ?_ (hs_le k)
        exact ENNReal.add_ne_top.mpr ⟨ne_top_of_le_ne_top htsum_ne_top
            (ENNReal.le_tsum (f := fun j : ℕ =>
              ∫⁻ s in Set.Ico (j : ℝ) ((j + 1 : ℕ) : ℝ), A s) k),
          ENNReal.ofReal_ne_top⟩
      have hreal_le : ∫ J, (f J) ^ 2 ∂ν ≤ (A (times k : ℝ)).toReal := by
        have := ENNReal.toReal_mono hA_ne_top hle_A
        rwa [ENNReal.toReal_ofReal (integral_nonneg fun _ => sq_nonneg _)] at this
      have hnn : 0 ≤ ∫ J, f J ∂ν := integral_nonneg fun J => siteCylDefect_nonneg _ _ _ _ _ _
      exact (Real.le_sqrt hnn ENNReal.toReal_nonneg).mpr (hsq_le.trans hreal_le)
    have hsqrt_lim : Tendsto (fun k : ℕ => Real.sqrt (A (times k : ℝ)).toReal) atTop (𝓝 0) := by
      have htoReal : Tendsto (fun k : ℕ => (A (times k : ℝ)).toReal) atTop (𝓝 0) := by
        have h := (ENNReal.tendsto_toReal ENNReal.zero_ne_top).comp hA_tendsto
        rw [ENNReal.toReal_zero] at h
        exact h
      have h := (Real.continuous_sqrt.tendsto 0).comp htoReal
      rw [Real.sqrt_zero] at h
      exact h
    exact tendsto_of_tendsto_of_tendsto_of_le_of_le tendsto_const_nhds hsqrt_lim
      (fun k => integral_nonneg fun J => siteCylDefect_nonneg _ _ _ _ _ _) hbound
  have hsum_lim : Tendsto (fun k => ∑ c : Pattern (box d r),
      ∫ J, siteCylDefect β J x (shiftRegion x (box d r)) (shiftPattern x c)
        (quenchAtTime β (times k) J) ∂ν) atTop (𝓝 0) := by
    simpa using tendsto_finset_sum Finset.univ fun c _ => hsingle_lim c
  refine tendsto_of_tendsto_of_tendsto_of_le_of_le tendsto_const_nhds hsum_lim
    (fun k => integral_nonneg fun J => siteCylDefect_nonneg _ _ _ _ _ _) fun k => ?_
  have hint_l : Integrable (fun J => siteCylDefect β J x obs a (quenchAtTime β (times k) J)) ν :=
    Integrable.of_bound ((continuous_siteCylDefect_joint β x obs a).comp
      (continuous_id.prodMk (continuous_quenchAtTime β (times k)))).aestronglyMeasurable 1
      (ae_of_all _ fun J => by
        rw [Real.norm_eq_abs, abs_of_nonneg (siteCylDefect_nonneg _ _ _ _ _ _)]
        exact siteCylDefect_le_one _ _ _ _ _ _)
  have hint_r : ∀ c : Pattern (box d r),
      Integrable (fun J => siteCylDefect β J x (shiftRegion x (box d r)) (shiftPattern x c)
        (quenchAtTime β (times k) J)) ν := fun c =>
    Integrable.of_bound ((continuous_siteCylDefect_joint β x (shiftRegion x (box d r))
      (shiftPattern x c)).comp
      (continuous_id.prodMk (continuous_quenchAtTime β (times k)))).aestronglyMeasurable 1
      (ae_of_all _ fun J => by
        rw [Real.norm_eq_abs, abs_of_nonneg (siteCylDefect_nonneg _ _ _ _ _ _)]
        exact siteCylDefect_le_one _ _ _ _ _ _)
  rw [← integral_finset_sum _ fun c _ => hint_r c]
  exact integral_mono hint_l (integrable_finset_sum _ fun c _ => hint_r c) fun J =>
    hdecomp J (quenchAtTime β (times k) J)

end EntropyDissipation

/-! ### Section 5: Single-site DLR implies full DLR, Prokhorov tightness, and Theorem 1 -/

section DLRAndCompactness

private def singleSiteOp (β : ℝ) (J : Couplings d) (x : Site d) (f : Spins d → ℝ) : Spins d → ℝ :=
  fun ω => ∑ s : Bool, siteProbability β J ω x s * f (replace {x} (fun _ => s) ω)

private lemma singleSiteOp_dependsOn (β : ℝ) (J : Couplings d) (x : Site d)
    {S : Finset (Site d)} {f : Spins d → ℝ} (hf : DependsOn S f)
    (hnb : neighborFinset x ⊆ S) :
    DependsOn S (singleSiteOp β J x f) := by
  intro ω ω' h
  unfold singleSiteOp
  refine Finset.sum_congr rfl fun s _ => ?_
  have h1 : siteProbability β J ω x s = siteProbability β J ω' x s :=
    siteProbability_congr_neighbors β J (fun y hy => h y (hnb hy)) s
  have h2 : f (replace {x} (fun _ => s) ω) = f (replace {x} (fun _ => s) ω') := by
    refine hf _ _ fun y hy => ?_
    by_cases hyx : y = x
    · subst hyx; simp [replace]
    · simp [replace, hyx, h y hy]
  rw [h1, h2]

private lemma integral_singleSiteOp_eq_of_zero_defect {β : ℝ} {J : Couplings d} {ρ : SpinMeasure d}
    (hzero : ∀ (x : Site d) (obs : Finset (Site d)) (a : Pattern obs),
      siteCylDefect β J x obs a ρ = 0)
    (x : Site d) {S : Finset (Site d)} {f : Spins d → ℝ} (hf : DependsOn S f) :
    (∫ ω, singleSiteOp β J x f ω ∂(ρ : Measure (Spins d))) =
      ∫ ω, f ω ∂(ρ : Measure (Spins d)) := by
  have hcyl : ∀ (obs : Finset (Site d)) (a : Pattern obs),
      (∫ ω, singleSiteOp β J x (cylinderIndicator obs a) ω ∂(ρ : Measure (Spins d))) =
        ∫ ω, cylinderIndicator obs a ω ∂(ρ : Measure (Spins d)) := by
    intro obs a
    have hz := hzero x obs a
    unfold siteCylDefect siteCylDiffFn at hz
    rw [abs_eq_zero] at hz
    have hsub : (∫ ω, singleSiteOp β J x (cylinderIndicator obs a) ω ∂(ρ : Measure (Spins d))) -
        (∫ ω, cylinderIndicator obs a ω ∂(ρ : Measure (Spins d))) = 0 := by
      rw [← integral_sub
        ((continuous_of_dependsOn (singleSiteOp_dependsOn β J x
          (dependsOn_mono Finset.subset_union_left (dependsOn_cylinderIndicator obs a))
          Finset.subset_union_right)).integrable_of_hasCompactSupport
            (HasCompactSupport.of_compactSpace _))
        ((continuous_cylinderIndicator obs a).integrable_of_hasCompactSupport
          (HasCompactSupport.of_compactSpace _))]
      exact hz
    linarith
  have hpt : f = fun ω => ∑ c : Pattern S, f (replace S c (fun _ => true)) * cylinderIndicator S c ω :=
    funext (eq_sum_cylinderIndicator_of_dependsOn hf)
  have hpt_op : singleSiteOp β J x f = fun ω =>
      ∑ c : Pattern S, f (replace S c (fun _ => true)) *
        singleSiteOp β J x (cylinderIndicator S c) ω := by
    funext ω
    unfold singleSiteOp
    conv_lhs => rw [hpt]
    simp_rw [Finset.mul_sum]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun c _ => ?_
    refine Finset.sum_congr rfl fun s _ => by ring
  conv_lhs => rw [hpt_op]; dsimp only
  conv_rhs => rw [hpt]; dsimp only
  rw [integral_finsetSum _ fun c _ =>
      ((continuous_of_dependsOn (singleSiteOp_dependsOn β J x
        (dependsOn_mono Finset.subset_union_left (dependsOn_cylinderIndicator S c))
        Finset.subset_union_right)).integrable_of_hasCompactSupport
          (HasCompactSupport.of_compactSpace _)).const_mul _,
    integral_finsetSum _ fun c _ =>
      ((continuous_cylinderIndicator S c).integrable_of_hasCompactSupport
        (HasCompactSupport.of_compactSpace _)).const_mul _]
  refine Finset.sum_congr rfl fun c _ => ?_
  rw [integral_const_mul, integral_const_mul, hcyl S c]

/-- Single-site sweep transition matrix on `Pattern region` with fixed exterior `ω`. -/
private def sweepMatrix (β : ℝ) (J : Couplings d) (region : Finset (Site d)) (ω : Spins d) :
    Matrix (Pattern region) (Pattern region) ℝ :=
  fun a b =>
    (∑ x : region,
      if Function.update a x (b x) = b then
        siteProbability β J (replace region a ω) x.1 (b x)
      else 0) / (region.card : ℝ)

private lemma sweepMatrix_nonneg (β : ℝ) (J : Couplings d) (region : Finset (Site d)) (ω : Spins d)
    (a b : Pattern region) : 0 ≤ sweepMatrix β J region ω a b := by
  unfold sweepMatrix
  refine div_nonneg (Finset.sum_nonneg fun x _ => ?_) (Nat.cast_nonneg _)
  split_ifs
  · exact siteProbability_nonneg _ _ _ _ _
  · exact le_rfl

private lemma sweepMatrix_rowSum (β : ℝ) (J : Couplings d) {region : Finset (Site d)}
    (hne : region.Nonempty) (ω : Spins d) (a : Pattern region) :
    ∑ b : Pattern region, sweepMatrix β J region ω a b = 1 := by
  unfold sweepMatrix
  rw [← Finset.sum_div, Finset.sum_comm]
  have hterm : ∀ x : region,
      (∑ b : Pattern region,
        if Function.update a x (b x) = b then
          siteProbability β J (replace region a ω) x.1 (b x)
        else 0) = 1 := by
    intro x
    let aT : Pattern region := Function.update a x true
    let aF : Pattern region := Function.update a x false
    have hne' : aT ≠ aF := fun h => by have := congr_fun h x; simp [aT, aF] at this
    rw [Finset.sum_eq_add aT aF hne']
    · have h1 : aT x = true := Function.update_self x true a
      have h2 : aF x = false := Function.update_self x false a
      have h1' : Function.update a x (aT x) = aT := by rw [h1]
      have h2' : Function.update a x (aF x) = aF := by rw [h2]
      rw [ite_eq_left_iff.mpr (fun hn => absurd h1' hn),
        ite_eq_left_iff.mpr (fun hn => absurd h2' hn), h1, h2]
      exact siteProbability_true_add_false β J _ x.1
    · intro b _ ⟨hb1, hb2⟩
      rw [ite_eq_right_iff]
      intro hupd
      cases hbx : b x with
      | true => exact absurd (by rw [← hupd, hbx]) hb1
      | false => exact absurd (by rw [← hupd, hbx]) hb2
    · intro hn; exact absurd (Finset.mem_univ _) hn
    · intro hn; exact absurd (Finset.mem_univ _) hn
  simp_rw [hterm]
  rw [Finset.sum_const, Finset.card_univ, Fintype.card_coe, nsmul_eq_mul, mul_one,
    div_self (Nat.cast_ne_zero.mpr hne.card_pos.ne')]

private lemma sweepMatrix_stationary (β : ℝ) (J : Couplings d) {region : Finset (Site d)}
    (hne : region.Nonempty) (ω : Spins d) (b : Pattern region) :
    ∑ a : Pattern region, blockProbability β J region ω a * sweepMatrix β J region ω a b =
      blockProbability β J region ω b := by
  have hbal : ∀ a : Pattern region,
      blockProbability β J region ω a * sweepMatrix β J region ω a b =
        blockProbability β J region ω b * sweepMatrix β J region ω b a := by
    intro a
    by_cases hab : a = b
    · subst hab; rfl
    · unfold sweepMatrix
      rw [← mul_div_assoc, ← mul_div_assoc]
      congr 1
      rw [Finset.mul_sum, Finset.mul_sum]
      refine Finset.sum_congr rfl fun x _ => ?_
      have hiff : Function.update a x (b x) = b ↔ Function.update b x (a x) = a := by
        constructor
        · intro hu; funext y; by_cases hy : y = x
          · subst hy; simp
          · have := congr_fun hu y; rw [Function.update_of_ne hy] at this ⊢; exact this.symm
        · intro hu; funext y; by_cases hy : y = x
          · subst hy; simp
          · have := congr_fun hu y; rw [Function.update_of_ne hy] at this ⊢; exact this.symm
      by_cases hu : Function.update a x (b x) = b
      · have hu' : Function.update b x (a x) = a := hiff.mp hu
        rw [ite_eq_left_iff.mpr (fun hn => absurd hu hn),
          ite_eq_left_iff.mpr (fun hn => absurd hu' hn)]
        have hne_x : b x ≠ a x := fun hc => hab (by rw [← hu, hc, Function.update_eq_self])
        have hbx : b x = !(a x) := by cases h1 : a x <;> cases h2 : b x <;> simp_all
        have hb_eq : b = Function.update a x (!(a x)) := by rw [← hu, hbx]
        rw [hbx, hb_eq]
        exact blockProbability_flip_ratio β J region ω a x
      · have hu' : ¬ Function.update b x (a x) = a := fun h => hu (hiff.mpr h)
        simp [hu, hu']
  simp_rw [hbal, ← Finset.mul_sum, sweepMatrix_rowSum β J hne ω b, mul_one]

private lemma sweepMatrix_pow_nonneg (β : ℝ) (J : Couplings d) (region : Finset (Site d))
    (ω : Spins d) (k : ℕ) (a b : Pattern region) :
    0 ≤ (sweepMatrix β J region ω ^ k) a b := by
  induction k generalizing a with
  | zero => by_cases h : a = b <;> simp [h]
  | succ k ih =>
    rw [pow_succ', Matrix.mul_apply]
    exact Finset.sum_nonneg fun c _ => mul_nonneg (sweepMatrix_nonneg β J region ω a c) (ih c)

private lemma sweepMatrix_pow_rowSum (β : ℝ) (J : Couplings d) {region : Finset (Site d)}
    (hne : region.Nonempty) (ω : Spins d) (k : ℕ) (a : Pattern region) :
    ∑ b : Pattern region, (sweepMatrix β J region ω ^ k) a b = 1 := by
  induction k generalizing a with
  | zero => simp [Matrix.one_apply]
  | succ k ih =>
    rw [pow_succ']
    simp_rw [Matrix.mul_apply]
    rw [Finset.sum_comm]
    have : (∑ c : Pattern region, ∑ b : Pattern region,
        sweepMatrix β J region ω a c * (sweepMatrix β J region ω ^ k) c b) =
      ∑ c : Pattern region, sweepMatrix β J region ω a c *
        ∑ b : Pattern region, (sweepMatrix β J region ω ^ k) c b :=
      Finset.sum_congr rfl fun c _ => (Finset.mul_sum _ _ _).symm
    rw [this]
    simp_rw [ih, mul_one]
    exact sweepMatrix_rowSum β J hne ω a

private lemma sweepMatrix_pow_stationary (β : ℝ) (J : Couplings d) {region : Finset (Site d)}
    (hne : region.Nonempty) (ω : Spins d) (k : ℕ) (b : Pattern region) :
    ∑ a : Pattern region, blockProbability β J region ω a * (sweepMatrix β J region ω ^ k) a b =
      blockProbability β J region ω b := by
  induction k generalizing b with
  | zero => simp [Matrix.one_apply]
  | succ k ih =>
    rw [pow_succ]
    simp_rw [Matrix.mul_apply, Finset.mul_sum]
    rw [Finset.sum_comm]
    have : (∑ c : Pattern region, ∑ a : Pattern region,
        blockProbability β J region ω a *
          ((sweepMatrix β J region ω ^ k) a c * sweepMatrix β J region ω c b)) =
      ∑ c : Pattern region,
        (∑ a : Pattern region, blockProbability β J region ω a * (sweepMatrix β J region ω ^ k) a c) *
          sweepMatrix β J region ω c b := by
      refine Finset.sum_congr rfl fun c _ => ?_
      rw [Finset.sum_mul]
      refine Finset.sum_congr rfl fun a _ => by ring
    rw [this]
    simp_rw [ih]
    exact sweepMatrix_stationary β J hne ω b

private lemma sweepMatrix_doeblin (β : ℝ) (J : Couplings d) {region : Finset (Site d)}
    (hne : region.Nonempty) :
    ∃ ε : ℝ, 0 < ε ∧ ε < 1 ∧
      ∀ (ω : Spins d) (a b : Pattern region),
        ε ≤ (sweepMatrix β J region ω ^ region.card) a b := by
  have hsite_lb : ∀ x : region, ∃ η : ℝ, 0 < η ∧
      ∀ (ω : Spins d) (s : Bool), η ≤ siteProbability β J ω x.1 s :=
    fun x => siteProbability_lower_bound β J x.1
  choose η hη_pos hη_le using hsite_lb
  have huniv_ne : (Finset.univ : Finset region).Nonempty := by
    rcases hne with ⟨x, hx⟩; exact ⟨⟨x, hx⟩, Finset.mem_univ _⟩
  let ηmin : ℝ := Finset.univ.inf' huniv_ne η
  have hηmin_pos : 0 < ηmin := by
    rw [Finset.lt_inf'_iff]; exact fun x _ => hη_pos x
  have hηmin_le : ∀ (x : region) (ω : Spins d) (s : Bool), ηmin ≤ siteProbability β J ω x.1 s :=
    fun x ω s => (Finset.inf'_le η (Finset.mem_univ x)).trans (hη_le x ω s)
  have hstep_lb : ∀ (ω : Spins d) (a : Pattern region) (x : region) (s : Bool),
      ηmin / (region.card : ℝ) ≤ sweepMatrix β J region ω a (Function.update a x s) := by
    intro ω a x s
    unfold sweepMatrix
    refine div_le_div_of_nonneg_right ?_ (Nat.cast_nonneg _)
    have hsingle : (if Function.update a x (Function.update a x s x) = Function.update a x s then
          siteProbability β J (replace region a ω) x.1 (Function.update a x s x) else 0) ≤
        ∑ y : region, if Function.update a y (Function.update a x s y) = Function.update a x s then
          siteProbability β J (replace region a ω) y.1 (Function.update a x s y) else 0 :=
      Finset.single_le_sum (f := fun y : region =>
        if Function.update a y (Function.update a x s y) = Function.update a x s then
          siteProbability β J (replace region a ω) y.1 (Function.update a x s y) else 0)
        (fun y _ => by split_ifs <;> [exact siteProbability_nonneg _ _ _ _ _; exact le_rfl])
        (Finset.mem_univ x)
    simp only [Function.update_self, ↓reduceIte] at hsingle
    exact (hηmin_le x _ s).trans hsingle
  let c : ℝ := ηmin / (region.card : ℝ)
  have hc_pos : 0 < c := div_pos hηmin_pos (Nat.cast_pos.mpr hne.card_pos)
  have hc_le_half : c ≤ 1 / 2 := by
    have hη_le_half : ηmin ≤ 1 / 2 := by
      rcases huniv_ne with ⟨x, _⟩
      have h1 := hηmin_le x (fun _ => true) true
      have h2 := hηmin_le x (fun _ => true) false
      linarith [siteProbability_true_add_false β J (fun _ => true) x.1]
    have hcard_ge : (1 : ℝ) ≤ (region.card : ℝ) := by exact_mod_cast hne.card_pos
    calc
      c = ηmin / (region.card : ℝ) := rfl
      _ ≤ (1 / 2) / 1 := div_le_div₀ (by norm_num) hη_le_half zero_lt_one hcard_ge
      _ = 1 / 2 := by norm_num
  have hε_lt1 : c ^ region.card < 1 := by
    calc
      c ^ region.card ≤ (1 / 2 : ℝ) ^ region.card := pow_le_pow_left₀ hc_pos.le hc_le_half _
      _ ≤ (1 / 2 : ℝ) ^ 1 := pow_le_pow_of_le_one (by norm_num) (by norm_num) hne.card_pos
      _ < 1 := by norm_num
  refine ⟨c ^ region.card, pow_pos hc_pos _, hε_lt1, fun ω a b => ?_⟩
  -- Enumerate `region` as a list `l` of length `region.card` and walk along it!
  let e : Fin region.card ≃ region := (Fintype.equivFinOfCardEq (Fintype.card_coe region)).symm
  let path : ℕ → Pattern region := fun k x =>
    if (e.symm x : ℕ) < k then b x else a x
  have hpath0 : path 0 = a := by funext x; simp [path]
  have hpathM : path region.card = b := by
    funext x
    simp [path, (e.symm x).isLt]
  have hpath_step : ∀ k : ℕ, (hk : k < region.card) →
      path (k + 1) = Function.update (path k) (e ⟨k, hk⟩) (b (e ⟨k, hk⟩)) := by
    intro k hk
    funext x
    by_cases hx : x = e ⟨k, hk⟩
    · subst hx
      simp [path]
    · have hne_k : (e.symm x : ℕ) ≠ k := by
        intro hc
        apply hx
        have : e.symm x = ⟨k, hk⟩ := Fin.ext hc
        rw [← this, Equiv.apply_symm_apply]
      rw [Function.update_of_ne hx]
      simp only [path]
      have hiff : (e.symm x : ℕ) < k + 1 ↔ (e.symm x : ℕ) < k := by omega
      simp [hiff]
  have hind : ∀ k : ℕ, k ≤ region.card → c ^ k ≤ (sweepMatrix β J region ω ^ k) a (path k) := by
    intro k
    induction k with
    | zero => intro _; rw [pow_zero, pow_zero, hpath0]; simp
    | succ k ih =>
      intro hk
      rw [pow_succ, pow_succ, Matrix.mul_apply]
      have hsingle : (sweepMatrix β J region ω ^ k) a (path k) *
            sweepMatrix β J region ω (path k) (path (k + 1)) ≤
          ∑ u : Pattern region, (sweepMatrix β J region ω ^ k) a u *
            sweepMatrix β J region ω u (path (k + 1)) :=
        Finset.single_le_sum (f := fun u => (sweepMatrix β J region ω ^ k) a u *
            sweepMatrix β J region ω u (path (k + 1)))
          (fun u _ => mul_nonneg (sweepMatrix_pow_nonneg β J region ω k a u)
            (sweepMatrix_nonneg β J region ω u _))
          (Finset.mem_univ (path k))
      have hstep : c ≤ sweepMatrix β J region ω (path k) (path (k + 1)) := by
        rw [hpath_step k (by omega)]
        exact hstep_lb ω (path k) (e ⟨k, by omega⟩) (b (e ⟨k, by omega⟩))
      exact (mul_le_mul (ih (by omega)) hstep hc_pos.le
        (sweepMatrix_pow_nonneg β J region ω k a (path k))).trans hsingle
  simpa [hpathM] using hind region.card le_rfl

private lemma single_site_dlr_implies_isDLR {β : ℝ} {J : Couplings d} {ρ : SpinMeasure d}
    (hzero : ∀ (x : Site d) (obs : Finset (Site d)) (a : Pattern obs),
      siteCylDefect β J x obs a ρ = 0) :
    IsDLR β J ρ := by
  intro region obs a
  by_cases hne : region.Nonempty
  · let S : Finset (Site d) := obs ∪ region ∪ region.biUnion neighborFinset
    let Q : (Spins d → ℝ) → (Spins d → ℝ) := fun f ω =>
      (∑ x : region, singleSiteOp β J x.1 f ω) / (region.card : ℝ)
    have hQ_dep : ∀ f : Spins d → ℝ, DependsOn S f → DependsOn S (Q f) := by
      intro f hf ω ω' h
      unfold Q
      congr 1
      refine Finset.sum_congr rfl fun x _ => ?_
      have hnb : neighborFinset x.1 ⊆ S := fun y hy => by
        simp only [S, Finset.mem_union, Finset.mem_biUnion]
        right; exact ⟨x.1, x.2, hy⟩
      exact singleSiteOp_dependsOn β J x.1 hf hnb ω ω' h
    have hQ_int : ∀ f : Spins d → ℝ, DependsOn S f →
        (∫ ω, Q f ω ∂(ρ : Measure (Spins d))) = ∫ ω, f ω ∂(ρ : Measure (Spins d)) := by
      intro f hf
      unfold Q
      rw [integral_div, integral_finsetSum _ fun x _ => by
        have hnb : neighborFinset x.1 ⊆ S := fun y hy => by
          simp only [S, Finset.mem_union, Finset.mem_biUnion]; right; exact ⟨x.1, x.2, hy⟩
        exact (continuous_of_dependsOn (singleSiteOp_dependsOn β J x.1 hf hnb)).integrable_of_hasCompactSupport
          (HasCompactSupport.of_compactSpace _)]
      have hsum : (∑ x : region, ∫ ω, singleSiteOp β J x.1 f ω ∂(ρ : Measure (Spins d))) =
          ∑ _x : region, ∫ ω, f ω ∂(ρ : Measure (Spins d)) :=
        Finset.sum_congr rfl fun x _ => integral_singleSiteOp_eq_of_zero_defect hzero x.1 hf
      rw [hsum, Finset.sum_const, Finset.card_univ, Fintype.card_coe, nsmul_eq_mul,
        mul_div_cancel_left₀ _ (Nat.cast_ne_zero.mpr hne.card_pos.ne')]
    let f₀ : Spins d → ℝ := cylinderIndicator obs a
    have hf₀_dep : DependsOn S f₀ :=
      dependsOn_mono (fun y hy => by simp [S, hy]) (dependsOn_cylinderIndicator obs a)
    have hQk_dep : ∀ k : ℕ, DependsOn S (Q^[k] f₀) := by
      intro k
      induction k with
      | zero => exact hf₀_dep
      | succ k ih => rw [Function.iterate_succ_apply']; exact hQ_dep _ ih
    have hQk_int : ∀ k : ℕ, (∫ ω, (Q^[k] f₀) ω ∂(ρ : Measure (Spins d))) =
        (ρ : Measure (Spins d)).real (cylinder obs a) := by
      intro k
      induction k with
      | zero => exact integral_cylinderIndicator ρ obs a
      | succ k ih => rw [Function.iterate_succ_apply', hQ_int _ (hQk_dep k), ih]
    -- Relate Q^[k] f₀ to sweepMatrix^k
    have hQ_matrix : ∀ (k : ℕ) (ω : Spins d) (c : Pattern region),
        (Q^[k] f₀) (replace region c ω) =
          ∑ c' : Pattern region, (sweepMatrix β J region ω ^ k) c c' * f₀ (replace region c' ω) := by
      intro k
      induction k with
      | zero =>
        intro ω c
        simp [Matrix.one_apply]
      | succ k ih =>
        intro ω c
        have hstep : (∑ x : region, ∑ s : Bool,
              siteProbability β J (replace region c ω) x.1 s *
                (Q^[k] f₀) (replace {x.1} (fun _ => s) (replace region c ω))) /
            (region.card : ℝ) =
          ∑ u : Pattern region, sweepMatrix β J region ω c u * (Q^[k] f₀) (replace region u ω) := by
          unfold sweepMatrix
          have hdiv_sum : (∑ u : Pattern region,
                ((∑ x : region, if Function.update c x (u x) = u then
                  siteProbability β J (replace region c ω) x.1 (u x) else 0) / (region.card : ℝ)) *
                (Q^[k] f₀) (replace region u ω)) =
              (∑ u : Pattern region, ∑ x : region,
                (if Function.update c x (u x) = u then
                  siteProbability β J (replace region c ω) x.1 (u x) else 0) *
                (Q^[k] f₀) (replace region u ω)) / (region.card : ℝ) := by
            rw [Finset.sum_div]
            refine Finset.sum_congr rfl fun u _ => ?_
            rw [div_mul_eq_mul_div, Finset.sum_mul]
          rw [hdiv_sum]
          congr 1
          conv_rhs => rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun x _ => ?_
          let cT : Pattern region := Function.update c x true
          let cF : Pattern region := Function.update c x false
          have hne' : cT ≠ cF := fun h => by have := congr_fun h x; simp [cT, cF] at this
          rw [Fintype.sum_bool, replace_update_singleton, replace_update_singleton]
          symm
          rw [Finset.sum_eq_add cT cF hne']
          · have h1 : cT x = true := Function.update_self x true c
            have h2 : cF x = false := Function.update_self x false c
            have h1' : Function.update c x (cT x) = cT := by rw [h1]
            have h2' : Function.update c x (cF x) = cF := by rw [h2]
            rw [ite_eq_left_iff.mpr (fun hn => absurd h1' hn),
              ite_eq_left_iff.mpr (fun hn => absurd h2' hn), h1, h2]
          · intro u _ ⟨hu1, hu2⟩
            have h0 : (if Function.update c x (u x) = u then
                siteProbability β J (replace region c ω) x.1 (u x) else 0) = 0 := by
              rw [ite_eq_right_iff]
              intro hupd
              cases hux : u x with
              | true => exact absurd (by rw [← hupd, hux]) hu1
              | false => exact absurd (by rw [← hupd, hux]) hu2
            rw [h0, zero_mul]
          · intro hn; exact absurd (Finset.mem_univ _) hn
          · intro hn; exact absurd (Finset.mem_univ _) hn
        have hiter_eq : (Q^[k + 1] f₀) (replace region c ω) =
            (∑ x : region, ∑ s : Bool,
              siteProbability β J (replace region c ω) x.1 s *
                (Q^[k] f₀) (replace {x.1} (fun _ => s) (replace region c ω))) /
            (region.card : ℝ) := by
          rw [Function.iterate_succ_apply']
          rfl
        rw [hiter_eq, hstep]
        simp_rw [ih, Finset.mul_sum]
        rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun c' _ => ?_
        rw [pow_succ', Matrix.mul_apply, Finset.sum_mul]
        refine Finset.sum_congr rfl fun u _ => by ring
    obtain ⟨ε, hε0, hε1, hdoeblin⟩ := sweepMatrix_doeblin β J hne
    -- Oscillation contraction for M = sweepMatrix^m
    have hosc_contract : ∀ (ω : Spins d) (v : Pattern region → ℝ),
        let M := sweepMatrix β J region ω ^ region.card
        let umax := Finset.univ.sup' Finset.univ_nonempty v
        let umin := Finset.univ.inf' Finset.univ_nonempty v
        ∀ c₁ c₂ : Pattern region,
          (M.mulVec v) c₁ - (M.mulVec v) c₂ ≤ (1 - ε) * (umax - umin) := by
      intro ω v M umax umin c₁ c₂
      obtain ⟨cmin, _, hcmin⟩ := Finset.exists_mem_eq_inf' Finset.univ_nonempty v
      have hM_nn : ∀ c c', 0 ≤ M c c' := sweepMatrix_pow_nonneg β J region ω region.card
      have hM_row : ∀ c, ∑ c', M c c' = 1 := sweepMatrix_pow_rowSum β J hne ω region.card
      have hupper : (M.mulVec v) c₁ ≤ umax - ε * (umax - umin) := by
        change ∑ c', M c₁ c' * v c' ≤ _
        rw [← Finset.add_sum_erase _ _ (Finset.mem_univ cmin)]
        have hrest : ∑ c' ∈ Finset.univ.erase cmin, M c₁ c' * v c' ≤
            (1 - M c₁ cmin) * umax := by
          calc
            ∑ c' ∈ Finset.univ.erase cmin, M c₁ c' * v c'
                ≤ ∑ c' ∈ Finset.univ.erase cmin, M c₁ c' * umax :=
              Finset.sum_le_sum fun c' _ =>
                mul_le_mul_of_nonneg_left (Finset.le_sup' v (Finset.mem_univ c')) (hM_nn c₁ c')
            _ = (∑ c' ∈ Finset.univ.erase cmin, M c₁ c') * umax := (Finset.sum_mul _ _ _).symm
            _ = (1 - M c₁ cmin) * umax := by
              congr 1
              have := Finset.add_sum_erase Finset.univ (fun c' => M c₁ c') (Finset.mem_univ cmin)
              linarith [hM_row c₁]
        have hdiff_nn : 0 ≤ umax - umin := by
          have : umin ≤ umax := (Finset.inf'_le v (Finset.mem_univ cmin)).trans
            (Finset.le_sup' v (Finset.mem_univ cmin))
          linarith
        have hle_eps : ε ≤ M c₁ cmin := hdoeblin ω c₁ cmin
        rw [← hcmin]
        nlinarith
      have hlower : umin ≤ (M.mulVec v) c₂ := by
        change umin ≤ ∑ c', M c₂ c' * v c'
        calc
          umin = (∑ c', M c₂ c') * umin := by rw [hM_row c₂, one_mul]
          _ = ∑ c', M c₂ c' * umin := Finset.sum_mul _ _ _
          _ ≤ ∑ c', M c₂ c' * v c' :=
            Finset.sum_le_sum fun c' _ =>
              mul_le_mul_of_nonneg_left (Finset.inf'_le v (Finset.mem_univ c')) (hM_nn c₂ c')
      linarith
    have hiter_bound : ∀ (k : ℕ) (ω : Spins d),
        |(Q^[k * region.card] f₀) ω -
          ∑ b : Pattern region, blockProbability β J region ω b *
            cylinderIndicator obs a (replace region b ω)| ≤ (1 - ε) ^ k := by
      intro k ω
      let M := sweepMatrix β J region ω ^ region.card
      let v₀ : Pattern region → ℝ := fun c => f₀ (replace region c ω)
      let v : ℕ → Pattern region → ℝ := fun j => (M ^ j).mulVec v₀
      have hosc_iter : ∀ j : ℕ, ∀ c₁ c₂ : Pattern region, v j c₁ - v j c₂ ≤ (1 - ε) ^ j := by
        intro j
        induction j with
        | zero =>
          intro c₁ c₂
          simp only [v, pow_zero, Matrix.one_mulVec, v₀, f₀]
          linarith [cylinderIndicator_nonneg obs a (replace region c₂ ω),
            cylinderIndicator_le_one obs a (replace region c₁ ω)]
        | succ j ih =>
          intro c₁ c₂
          have hv_succ : v (j + 1) = M.mulVec (v j) := by
            simp only [v, pow_succ', Matrix.mulVec_mulVec]
          rw [hv_succ]
          have hstep := hosc_contract ω (v j) c₁ c₂
          obtain ⟨cmax, _, hcmax⟩ := Finset.exists_mem_eq_sup' Finset.univ_nonempty (v j)
          obtain ⟨cmin, _, hcmin⟩ := Finset.exists_mem_eq_inf' Finset.univ_nonempty (v j)
          have hdiff : Finset.univ.sup' Finset.univ_nonempty (v j) -
              Finset.univ.inf' Finset.univ_nonempty (v j) ≤ (1 - ε) ^ j := by
            rw [hcmax, hcmin]; exact ih cmax cmin
          calc
            (M.mulVec (v j)) c₁ - (M.mulVec (v j)) c₂
                ≤ (1 - ε) * (Finset.univ.sup' Finset.univ_nonempty (v j) -
                  Finset.univ.inf' Finset.univ_nonempty (v j)) := hstep
            _ ≤ (1 - ε) * (1 - ε) ^ j :=
              mul_le_mul_of_nonneg_left hdiff (by linarith)
            _ = (1 - ε) ^ (j + 1) := by rw [pow_succ']
      have hmean : ∑ c : Pattern region, blockProbability β J region ω c * v k c =
          ∑ b : Pattern region, blockProbability β J region ω b * v₀ b := by
        simp only [v, Matrix.mulVec, dotProduct, Finset.mul_sum]
        rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun b _ => ?_
        have hMpow : M ^ k = sweepMatrix β J region ω ^ (k * region.card) := by
          dsimp only [M]; rw [← pow_mul, mul_comm]
        simp_rw [hMpow, ← mul_assoc, ← Finset.sum_mul]
        rw [sweepMatrix_pow_stationary β J hne ω (k * region.card) b]
      let c₀ : Pattern region := fun x => ω x.1
      have hrep_c₀ : replace region c₀ ω = ω := by
        funext x; by_cases hx : x ∈ region <;> simp [replace, hx, c₀]
      have hQ_eq : (Q^[k * region.card] f₀) ω = v k c₀ := by
        rw [← hrep_c₀, hQ_matrix (k * region.card) ω c₀]
        have hMpow : M ^ k = sweepMatrix β J region ω ^ (k * region.card) := by
          dsimp only [M]; rw [← pow_mul, mul_comm]
        simp only [v, Matrix.mulVec, dotProduct, hMpow, v₀]
      rw [hQ_eq, ← hmean]
      have hdiff_eq : v k c₀ - ∑ c : Pattern region, blockProbability β J region ω c * v k c =
          ∑ c : Pattern region, blockProbability β J region ω c * (v k c₀ - v k c) := by
        simp only [mul_sub, Finset.sum_sub_distrib, ← Finset.sum_mul, sum_blockProbability, one_mul]
      rw [hdiff_eq]
      calc
        |∑ c : Pattern region, blockProbability β J region ω c * (v k c₀ - v k c)|
            ≤ ∑ c : Pattern region, |blockProbability β J region ω c * (v k c₀ - v k c)| :=
          Finset.abs_sum_le_sum_abs _ _
        _ = ∑ c : Pattern region, blockProbability β J region ω c * |v k c₀ - v k c| := by
          refine Finset.sum_congr rfl fun c _ => ?_
          rw [abs_mul, abs_of_nonneg (blockProbability_nonneg _ _ _ _ _)]
        _ ≤ ∑ c : Pattern region, blockProbability β J region ω c * (1 - ε) ^ k := by
          refine Finset.sum_le_sum fun c _ => ?_
          refine mul_le_mul_of_nonneg_left ?_ (blockProbability_nonneg _ _ _ _ _)
          rw [abs_le]
          exact ⟨by linarith [hosc_iter k c c₀], hosc_iter k c₀ c⟩
        _ = (1 - ε) ^ k := by rw [← Finset.sum_mul, sum_blockProbability, one_mul]
    have hP_cont : Continuous (fun ω : Spins d =>
        ∑ b : Pattern region, blockProbability β J region ω b *
          cylinderIndicator obs a (replace region b ω)) := by
      refine continuous_of_dependsOn (S := S) fun ω ω' h => ?_
      refine Finset.sum_congr rfl fun b _ => ?_
      have hbw : ∀ c : Pattern region,
          boltzmannWeight β J region (replace region c ω) =
            boltzmannWeight β J region (replace region c ω') := by
        intro c
        unfold boltzmannWeight
        congr 2
        refine Finset.sum_congr rfl fun e he => ?_
        rw [mem_touchingBonds_iff] at he
        have hpt_e : ∀ y : Site d, y ∈ region ∨ y ∈ region.biUnion neighborFinset →
            replace region c ω y = replace region c ω' y := by
          intro y hy
          by_cases hyr : y ∈ region
          · simp [replace, hyr]
          · simp only [replace, hyr, ↓reduceDIte]
            exact h y (by simp only [S, Finset.mem_union]; rcases hy with h1 | h2 <;> [exact absurd h1 hyr; exact Or.inr h2])
        have h1 : e.1 ∈ region ∨ e.1 ∈ region.biUnion neighborFinset := by
          rcases he with h1 | h2
          · exact Or.inl h1
          · right
            rw [Finset.mem_biUnion]
            exact ⟨e.1 + step e.2, h2, mem_neighborFinset.mpr ⟨e.2, Or.inr (by abel)⟩⟩
        have h2 : e.1 + step e.2 ∈ region ∨ e.1 + step e.2 ∈ region.biUnion neighborFinset := by
          rcases he with h1 | h2
          · right
            rw [Finset.mem_biUnion]
            exact ⟨e.1, h1, mem_neighborFinset.mpr ⟨e.2, Or.inl rfl⟩⟩
          · exact Or.inl h2
        rw [hpt_e _ h1, hpt_e _ h2]
      have hbp : blockProbability β J region ω b = blockProbability β J region ω' b := by
        simp only [blockProbability, hbw]
      have hcyl : cylinderIndicator obs a (replace region b ω) =
          cylinderIndicator obs a (replace region b ω') := by
        refine dependsOn_cylinderIndicator obs a _ _ fun y hy => ?_
        by_cases hyr : y ∈ region
        · simp [replace, hyr]
        · simp [replace, hyr, h y (by simp [S, hy])]
      rw [hbp, hcyl]
    have hdiff_le : ∀ k : ℕ,
        |(∫ ω, ∑ b : Pattern region, blockProbability β J region ω b *
            cylinderIndicator obs a (replace region b ω) ∂(ρ : Measure (Spins d))) -
          (ρ : Measure (Spins d)).real (cylinder obs a)| ≤ (1 - ε) ^ k := by
      intro k
      rw [← hQk_int (k * region.card), abs_sub_comm,
        ← integral_sub
          ((continuous_of_dependsOn (hQk_dep (k * region.card))).integrable_of_hasCompactSupport
            (HasCompactSupport.of_compactSpace _))
          (hP_cont.integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _))]
      calc
        |∫ ω, ((Q^[k * region.card] f₀) ω -
            ∑ b : Pattern region, blockProbability β J region ω b *
              cylinderIndicator obs a (replace region b ω)) ∂(ρ : Measure (Spins d))|
            ≤ ∫ ω, |(Q^[k * region.card] f₀) ω -
                ∑ b : Pattern region, blockProbability β J region ω b *
                  cylinderIndicator obs a (replace region b ω)| ∂(ρ : Measure (Spins d)) := by
          simpa [Real.norm_eq_abs] using
            norm_integral_le_integral_norm (μ := (ρ : Measure (Spins d)))
              (fun ω => (Q^[k * region.card] f₀) ω -
                ∑ b : Pattern region, blockProbability β J region ω b *
                  cylinderIndicator obs a (replace region b ω))
        _ ≤ ∫ _ω, (1 - ε) ^ k ∂(ρ : Measure (Spins d)) :=
          integral_mono_of_nonneg (ae_of_all _ fun _ => abs_nonneg _)
            (integrable_const (μ := (ρ : Measure (Spins d))) _)
            (ae_of_all _ (hiter_bound k))
        _ = (1 - ε) ^ k := by simp
    have hlim0 : Tendsto (fun k : ℕ => (1 - ε) ^ k) atTop (𝓝 0) :=
      tendsto_pow_atTop_nhds_zero_of_lt_one (by linarith) (by linarith)
    have hle0 : |(∫ ω, ∑ b : Pattern region, blockProbability β J region ω b *
          cylinderIndicator obs a (replace region b ω) ∂(ρ : Measure (Spins d))) -
        (ρ : Measure (Spins d)).real (cylinder obs a)| ≤ 0 :=
      ge_of_tendsto hlim0 (Eventually.of_forall hdiff_le)
    exact sub_eq_zero.mp (abs_nonpos_iff.mp hle0)
  · rw [Finset.not_nonempty_iff_eq_empty] at hne
    subst hne
    have hsum : ∀ ω : Spins d,
        (∑ b : Pattern (∅ : Finset (Site d)),
          blockProbability β J ∅ ω b * cylinderIndicator obs a (replace ∅ b ω)) =
        cylinderIndicator obs a ω := by
      intro ω
      have hrep : ∀ b : Pattern (∅ : Finset (Site d)), replace ∅ b ω = ω := fun b => by
        funext x; simp [replace]
      simp_rw [hrep, ← Finset.sum_mul, sum_blockProbability, one_mul]
    simp_rw [hsum]
    exact integral_cylinderIndicator ρ obs a

private lemma exists_joint_subseq_limit (variance : ℝ≥0) {β : ℝ} (q : Quench d β)
    (times : ℕ → ℝ≥0) :
    ∃ (μ : JointLaw d) (φ : ℕ → ℕ), StrictMono φ ∧
      Tendsto (fun k => jointLaw variance q (times (φ k))) atTop (𝓝 μ) := by
  let S : Set (JointLaw d) := Set.range (fun k => jointLaw variance q (times k))
  let M : Set (Measure (Couplings d × SpinMeasure d)) :=
    {((μ : JointLaw d) : Measure (Couplings d × SpinMeasure d)) | μ ∈ S}
  have htight1 : IsTightMeasureSet (Measure.fst '' M) := by
    have hsub : Measure.fst '' M ⊆ {(disorderLaw d variance : Measure (Couplings d))} := by
      rintro _ ⟨_, ⟨μ, ⟨k, rfl⟩, rfl⟩, rfl⟩
      simp only [Set.mem_singleton_iff, Measure.fst, jointLaw, ProbabilityMeasure.toMeasure_map]
      have hf : Measurable (fun J : Couplings d => (J, q.atTime (times k) J)) :=
        measurable_id.prodMk (q.measurable_atTime (times k))
      rw [Measure.map_map measurable_fst hf]
      exact Measure.map_id
    exact (isTightMeasureSet_singleton (μ := (disorderLaw d variance : Measure (Couplings d)))).subset hsub
  have htight2 : IsTightMeasureSet (Measure.snd '' M) :=
    IsTightMeasureSet.of_compactSpace
  have htight : IsTightMeasureSet M := IsTightMeasureSet.prodMk htight1 htight2
  have hcomp : IsCompact (closure S) :=
    isCompact_closure_of_isTightMeasureSet htight
  -- JointLaw d is metrizable (hence first-countable), so IsCompact implies IsSeqCompact!
  have : TopologicalSpace.MetrizableSpace (SpinMeasure d) :=
    instMetrizableSpaceProbabilityMeasure (Spins d)
  have : TopologicalSpace.SeparableSpace (SpinMeasure d) := by
    let : MetricSpace (SpinMeasure d) := TopologicalSpace.metrizableSpaceMetric (SpinMeasure d)
    infer_instance
  have : TopologicalSpace.MetrizableSpace (JointLaw d) :=
    instMetrizableSpaceProbabilityMeasure (Couplings d × SpinMeasure d)
  obtain ⟨μ, _, φ, hφ_mono, hφ_lim⟩ :=
    hcomp.isSeqCompact (fun k => subset_closure ⟨k, rfl⟩)
  exact ⟨μ, φ, hφ_mono, hφ_lim⟩

end DLRAndCompactness

theorem exists_gibbs_time_limit {d : ℕ} (_hd : 0 < d) {β : ℝ} (_hβ : 0 < β)
    (variance : ℝ≥0) (_hv : 0 < variance) :
    ∃ (q : Quench d β) (μ : JointLaw d), IsTimeLimit variance q μ ∧
      (μ : Measure (Couplings d × SpinMeasure d)).support ⊆ {p | IsDLR β p.1 p.2} := by
  let q : Quench d β := canonicalQuench β
  obtain ⟨times, htimes_top, hdefect_lim⟩ := exists_good_times (d := d) β variance
  obtain ⟨μ, φ, hφ_mono, hμ_lim⟩ := exists_joint_subseq_limit variance q times
  refine ⟨q, μ, ⟨times ∘ φ, htimes_top.comp hφ_mono.tendsto_atTop, hμ_lim⟩, ?_⟩
  intro p hp_supp
  by_contra hnotDLR
  have hex : ∃ (x : Site d) (obs : Finset (Site d)) (a : Pattern obs),
      0 < siteCylDefect β p.1 x obs a p.2 := by
    by_contra hall
    apply hnotDLR
    refine single_site_dlr_implies_isDLR fun x obs a => ?_
    have hle : siteCylDefect β p.1 x obs a p.2 ≤ 0 := by
      by_contra hpos
      exact hall ⟨x, obs, a, lt_of_not_ge hpos⟩
    exact le_antisymm hle (siteCylDefect_nonneg _ _ _ _ _ _)
  rcases hex with ⟨x, obs, a, hpos⟩
  let F : BoundedContinuousFunction (Couplings d × SpinMeasure d) ℝ :=
    BoundedContinuousFunction.mkOfBound
      ⟨fun r => siteCylDefect β r.1 x obs a r.2, continuous_siteCylDefect_joint β x obs a⟩
      1 fun r y => by
        rw [Real.dist_eq, abs_le]
        simp only [ContinuousMap.coe_mk]
        have h1 := siteCylDefect_nonneg β r.1 x obs a r.2
        have h2 := siteCylDefect_le_one β r.1 x obs a r.2
        have h3 := siteCylDefect_nonneg β y.1 x obs a y.2
        have h4 := siteCylDefect_le_one β y.1 x obs a y.2
        constructor <;> linarith
  have hlim_F : Tendsto (fun k => ∫ r, F r ∂(jointLaw variance q (times (φ k)) :
      Measure (Couplings d × SpinMeasure d)))
      atTop (𝓝 (∫ r, F r ∂(μ : Measure (Couplings d × SpinMeasure d)))) :=
    (ProbabilityMeasure.tendsto_iff_forall_integral_tendsto.mp hμ_lim) F
  have hlim_zero : Tendsto (fun k => ∫ r, F r ∂(jointLaw variance q (times (φ k)) :
      Measure (Couplings d × SpinMeasure d))) atTop (𝓝 0) := by
    have heq : ∀ k : ℕ,
        (∫ r, F r ∂(jointLaw variance q (times (φ k)) : Measure (Couplings d × SpinMeasure d))) =
        ∫ J, siteCylDefect β J x obs a (quenchAtTime β (times (φ k)) J)
          ∂(disorderLaw d variance : Measure (Couplings d)) := by
      intro k
      have hf : Measurable (fun J : Couplings d => (J, q.atTime (times (φ k)) J)) :=
        measurable_id.prodMk (q.measurable_atTime (times (φ k)))
      change ∫ r, F r ∂((disorderLaw d variance : Measure (Couplings d)).map
          (fun J => (J, q.atTime (times (φ k)) J))) = _
      rw [integral_map hf.aemeasurable F.continuous.aestronglyMeasurable]
      rfl
    simp_rw [heq]
    exact (hdefect_lim x obs a).comp hφ_mono.tendsto_atTop
  have hint_zero : ∫ r, F r ∂(μ : Measure (Couplings d × SpinMeasure d)) = 0 :=
    tendsto_nhds_unique hlim_F hlim_zero
  have hae_zero : F =ᵐ[(μ : Measure (Couplings d × SpinMeasure d))] 0 :=
    (integral_eq_zero_iff_of_nonneg_ae (ae_of_all _ fun r => siteCylDefect_nonneg _ _ _ _ _ _)
      (F.integrable _)).mp hint_zero
  let U : Set (Couplings d × SpinMeasure d) := {r | 0 < F r}
  have hU_open : IsOpen U := isOpen_lt continuous_const F.continuous
  have hpU : p ∈ U := hpos
  have hμU : (μ : Measure (Couplings d × SpinMeasure d)) U = 0 := by
    refine measure_mono_null (fun r hr => ?_) hae_zero
    exact ne_of_gt hr
  have hnot_supp : p ∉ (μ : Measure (Couplings d × SpinMeasure d)).support :=
    Measure.notMem_support_iff_exists.mpr ⟨U, hU_open.mem_nhds hpU, hμU⟩
  exact hnot_supp hp_supp

theorem joint_time_limit_unique {d : ℕ} (_hd : 0 < d) {β : ℝ} (_hβ : 0 < β)
    (variance : ℝ≥0) (_hv : 0 < variance) (q : Quench d β) (μ ν : JointLaw d)
    (hμ : IsTimeLimit variance q μ) (hν : IsTimeLimit variance q ν) :
    μ = ν := by sorry

end

end EAQuench
