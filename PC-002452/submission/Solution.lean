import Mathlib

open MeasureTheory

set_option autoImplicit false

namespace VlasovDisk

abbrev Plane := EuclideanSpace ℝ (Fin 2)

noncomputable def diskMass : ℝ := 3 / 10

noncomputable def cutoffEnergy : ℝ := -(1 / 10)

def angularMomentum (x v : Plane) : ℝ := x 0 * v 1 - x 1 * v 0

/-- Andréasson and Rein's Figure 1 profile, before adjusting its amplitude. -/
noncomputable def profile (E L : ℝ) : ℝ :=
  if E < cutoffEnergy then max 0 (1 - 2 * |L|) else 0

noncomputable def kernelIntegrand (ρ : Plane → ℝ) (x y : Plane) : ℝ := ρ y / ‖x - y‖

noncomputable def potential (ρ : Plane → ℝ) (x : Plane) : ℝ :=
  -(∫ y : Plane, kernelIntegrand ρ x y)

noncomputable def phaseDensity (ρ : Plane → ℝ) (x v : Plane) : ℝ :=
  profile (‖v‖ ^ 2 / 2 + potential ρ x) (angularMomentum x v)

noncomputable def unnormalizedDensity (ρ : Plane → ℝ) (x : Plane) : ℝ :=
  ∫ v : Plane, phaseDensity ρ x v

noncomputable def unnormalizedMass (ρ : Plane → ℝ) : ℝ :=
  ∫ x : Plane, unnormalizedDensity ρ x

noncomputable def massUpdate (ρ : Plane → ℝ) (x : Plane) : ℝ :=
  (diskMass / unnormalizedMass ρ) * unnormalizedDensity ρ x

/-- The domain of the normalized update on continuous compactly supported radial densities. -/
structure AdmissibleDensity (ρ : Plane → ℝ) : Prop where
  continuous : Continuous ρ
  compactSupport : HasCompactSupport ρ
  nonnegative : ∀ x, 0 ≤ ρ x
  radial : ∀ x y, ‖x‖ = ‖y‖ → ρ x = ρ y
  integrable : Integrable ρ
  mass : (∫ x : Plane, ρ x) = diskMass
  kernelIntegrable : ∀ x, Integrable (kernelIntegrand ρ x)
  phaseIntegrable : ∀ x, Integrable (phaseDensity ρ x)
  unnormalizedIntegrable : Integrable (unnormalizedDensity ρ)
  unnormalizedMassPositive : 0 < unnormalizedMass ρ


end VlasovDisk

namespace SchauderFP

open scoped BigOperators

/-! ### Part 1: Parity lemma for fixed-point-free involutions -/

lemma even_card_of_invol {α : Type*} [DecidableEq α] (s : Finset α)
    (f : α → α)
    (hmem : ∀ x ∈ s, f x ∈ s)
    (hinvol : ∀ x ∈ s, f (f x) = x)
    (hne : ∀ x ∈ s, f x ≠ x) : Even s.card := by
  induction hn : s.card using Nat.strong_induction_on generalizing s with
  | h n ih =>
    rcases s.eq_empty_or_nonempty with rfl | ⟨x, hx⟩
    · exact ⟨0, by simp at hn; omega⟩
    · have hfx : f x ∈ s := hmem x hx
      have hne_x : f x ≠ x := hne x hx
      let s' := (s.erase x).erase (f x)
      have hfx' : f x ∈ s.erase x := Finset.mem_erase.mpr ⟨hne_x, hfx⟩
      have hcard' : s'.card + 2 = s.card := by
        have h1 : s'.card + 1 = (s.erase x).card := Finset.card_erase_add_one hfx'
        have h2 : (s.erase x).card + 1 = s.card := Finset.card_erase_add_one hx
        omega
      have hmem' : ∀ y ∈ s', f y ∈ s' := by
        intro y hy
        have hy1 : y ≠ f x := (Finset.mem_erase.mp hy).1
        have hy2 : y ∈ s.erase x := (Finset.mem_erase.mp hy).2
        have hy3 : y ≠ x := (Finset.mem_erase.mp hy2).1
        have hys : y ∈ s := (Finset.mem_erase.mp hy2).2
        refine Finset.mem_erase.mpr ⟨?_, Finset.mem_erase.mpr ⟨?_, hmem y hys⟩⟩
        · intro h
          have : f (f y) = f (f x) := congrArg f h
          rw [hinvol y hys, hinvol x hx] at this
          exact hy3 this
        · intro h
          have : f (f y) = f x := congrArg f h
          rw [hinvol y hys] at this
          exact hy1 this
      have hinvol' : ∀ y ∈ s', f (f y) = y := fun y hy =>
        hinvol y (Finset.mem_of_mem_erase (Finset.mem_of_mem_erase hy))
      have hne' : ∀ y ∈ s', f y ≠ y := fun y hy =>
        hne y (Finset.mem_of_mem_erase (Finset.mem_of_mem_erase hy))
      have hev : Even s'.card := ih s'.card (by omega) s' hmem' hinvol' hne' rfl
      rw [← hn, ← hcard']
      exact hev.add even_two

lemma odd_card_iff_odd_of_partition {α : Type*} [DecidableEq α] (P B : Finset α)
    (hB : B ⊆ P) (hI : Even (P \ B).card) : Odd P.card ↔ Odd B.card := by
  have hsum : (P \ B).card + B.card = P.card := Finset.card_sdiff_add_card_eq_card hB
  rw [← hsum]
  rcases hI with ⟨k, hk⟩
  constructor <;> rintro ⟨m, hm⟩
  · refine ⟨m - k, ?_⟩; omega
  · refine ⟨k + m, ?_⟩; omega

lemma odd_sum_iff_odd_filter {α : Type*} (s : Finset α) (f : α → ℕ)
    [DecidablePred fun a => Odd (f a)] :
    Odd (∑ a ∈ s, f a) ↔ Odd (s.filter (fun a => Odd (f a))).card := by
  classical
  induction s using Finset.induction_on with
  | empty => simp
  | @insert a s ha ih =>
    rw [Finset.sum_insert ha, Finset.filter_insert]
    by_cases hfa : Odd (f a)
    · simp only [hfa, ↓reduceIte]
      rw [Finset.card_insert_of_notMem (by simp [ha]), Nat.odd_add, Nat.odd_add]
      simp only [hfa, odd_one, ← Nat.not_odd_iff_even]
      tauto
    · simp only [hfa, ↓reduceIte, Nat.odd_add, false_iff, ← Nat.not_odd_iff_even, not_not] at *
      exact ih

/-! ### Part 2: Kuhn triangulation of the ordered simplex and Sperner's Lemma -/

structure KuhnSimplex (n N : ℕ) where
  v : Fin n → ℕ
  π : Equiv.Perm (Fin n)
  mono : Monotone v
  lt_N : ∀ i, v i < N
  valid : ∀ i : Fin n, ∀ h : i.val + 1 < n,
    v i = v ⟨i.val + 1, h⟩ → (π.symm ⟨i.val + 1, h⟩).val < (π.symm i).val

attribute [ext] KuhnSimplex

instance (n N : ℕ) : DecidableEq (KuhnSimplex n N) := fun a b =>
  decidable_of_iff (a.v = b.v ∧ a.π = b.π)
    ⟨fun ⟨h1, h2⟩ => KuhnSimplex.ext h1 h2, fun h => by subst h; exact ⟨rfl, rfl⟩⟩

noncomputable instance (n N : ℕ) : Fintype (KuhnSimplex n N) := by
  classical
  let f : KuhnSimplex n N → (Fin n → Fin N) × Equiv.Perm (Fin n) :=
    fun s => (fun i => ⟨s.v i, s.lt_N i⟩, s.π)
  have hf : Function.Injective f := by
    intro a b h
    have h1 : (fun i => (⟨a.v i, a.lt_N i⟩ : Fin N)) = (fun i => ⟨b.v i, b.lt_N i⟩) :=
      congrArg Prod.fst h
    have h2 : a.π = b.π := congrArg Prod.snd h
    exact KuhnSimplex.ext (funext fun i => congrArg Fin.val (congrFun h1 i)) h2
  exact Fintype.ofInjective f hf

namespace KuhnSimplex

attribute [local instance] Classical.propDecidable

def vertex {n N : ℕ} (s : KuhnSimplex n N) (k : Fin (n + 1)) : Fin n → ℕ :=
  fun i => s.v i + if (s.π.symm i).val < k.val then 1 else 0

lemma valid_chain {n N : ℕ} (s : KuhnSimplex n N) :
    ∀ {i j : Fin n}, i < j → s.v i = s.v j → (s.π.symm j).val < (s.π.symm i).val := by
  intro i j hij heq
  obtain ⟨d, hd⟩ : ∃ d, j.val = i.val + d + 1 := ⟨j.val - i.val - 1, by omega⟩
  induction d generalizing i j with
  | zero =>
    have hj : j = ⟨i.val + 1, by omega⟩ := Fin.ext (by omega)
    rw [hj] at heq ⊢
    exact s.valid i (by omega) heq
  | succ d ih =>
    let mid : Fin n := ⟨i.val + 1, by omega⟩
    have hmid_val : mid.val = i.val + 1 := rfl
    have hle1 : s.v i ≤ s.v mid := s.mono (show i ≤ mid by exact Nat.le_succ i.val)
    have hle2 : s.v mid ≤ s.v j := s.mono (show mid ≤ j by show i.val + 1 ≤ j.val; omega)
    have hmid1 : s.v i = s.v mid := by omega
    have hmid2 : s.v mid = s.v j := by omega
    have h1 : (s.π.symm mid).val < (s.π.symm i).val := s.valid i (by omega) hmid1
    have h2 : (s.π.symm j).val < (s.π.symm mid).val :=
      ih (show mid < j by show i.val + 1 < j.val; omega) hmid2 (by omega)
    omega

lemma vertex_mono {n N : ℕ} (s : KuhnSimplex n N) (k : Fin (n + 1)) :
    Monotone (s.vertex k) := by
  intro i j hij
  dsimp [vertex]
  rcases eq_or_lt_of_le hij with rfl | hlt
  · exact le_rfl
  · have hv : s.v i ≤ s.v j := s.mono hij
    rcases eq_or_lt_of_le hv with heq | hvlt
    · have hpi := s.valid_chain hlt heq
      rw [heq]
      split_ifs <;> omega
    · split_ifs <;> omega

lemma vertex_le_N {n N : ℕ} (s : KuhnSimplex n N) (k : Fin (n + 1)) (i : Fin n) :
    s.vertex k i ≤ N := by
  dsimp [vertex]
  have := s.lt_N i
  split_ifs <;> omega

def IsSperner {n N : ℕ} (c : (Fin n → ℕ) → Fin (n + 1)) : Prop :=
  ∀ x : Fin n → ℕ, Monotone x → (∀ i, x i ≤ N) →
    (∀ h : 0 < n, x ⟨0, h⟩ = 0 → c x ≠ ⟨0, by omega⟩) ∧
    (∀ (i : Fin n) (h : i.val + 1 < n),
      x i = x ⟨i.val + 1, h⟩ → c x ≠ ⟨i.val + 1, by omega⟩) ∧
    (∀ h : 0 < n, x ⟨n - 1, by omega⟩ = N → c x ≠ Fin.last n)

def IsRainbow {n N : ℕ} (c : (Fin n → ℕ) → Fin (n + 1)) (s : KuhnSimplex n N) : Prop :=
  Finset.univ.image (fun k => c (s.vertex k)) = Finset.univ

def IsDoor {n N : ℕ} (c : (Fin n → ℕ) → Fin (n + 1))
    (p : KuhnSimplex n N × Fin (n + 1)) : Prop :=
  (Finset.univ.erase p.2).image (fun k => c (p.1.vertex k)) = Finset.univ.erase (Fin.last n)

def shiftLeft (m : ℕ) : Equiv.Perm (Fin (m + 1)) where
  toFun j := if h : j.val + 1 < m + 1 then ⟨j.val + 1, h⟩ else 0
  invFun j := if h : j.val = 0 then Fin.last m else ⟨j.val - 1, by omega⟩
  left_inv j := by
    by_cases h : j.val + 1 < m + 1
    · have hne : j.val + 1 ≠ 0 := by omega
      ext; simp [h, hne]
    · ext; simp [h, Fin.last]; omega
  right_inv j := by
    by_cases h : j.val = 0
    · have hnot : ¬ (Fin.last m).val + 1 < m + 1 := by simp [Fin.last]
      ext; simp [h, hnot]
    · have hlt : j.val - 1 + 1 < m + 1 := by omega
      ext; simp [h, hlt]; omega

lemma shiftLeft_val {m : ℕ} (j : Fin (m + 1)) :
    (shiftLeft m j).val = if j.val + 1 < m + 1 then j.val + 1 else 0 := by
  dsimp [shiftLeft]
  split_ifs <;> simp

lemma shiftLeft_symm_val {m : ℕ} (j : Fin (m + 1)) :
    ((shiftLeft m).symm j).val = if j.val = 0 then m else j.val - 1 := by
  dsimp [shiftLeft]
  by_cases h : j.val = 0
  · simp [h, Fin.last]
  · simp [h]

lemma shiftLeft_last (m : ℕ) : shiftLeft m (Fin.last m) = 0 := by
  ext; rw [shiftLeft_val]; simp [Fin.last]

lemma shiftLeft_symm_zero (m : ℕ) : (shiftLeft m).symm 0 = Fin.last m := by
  ext; rw [shiftLeft_symm_val]; simp [Fin.last]

lemma card_doors_simplex_mod_two {n N : ℕ} (c : (Fin n → ℕ) → Fin (n + 1))
    (s : KuhnSimplex n N) :
    Odd (Finset.univ.filter (fun k : Fin (n + 1) => IsDoor c (s, k))).card ↔ IsRainbow c s := by
  let f : Fin (n + 1) → Fin (n + 1) := fun k => c (s.vertex k)
  let T : Finset (Fin (n + 1)) := Finset.univ.erase (Fin.last n)
  let D := Finset.univ.filter (fun k : Fin (n + 1) => (Finset.univ.erase k).image f = T)
  have hDeq : Finset.univ.filter (fun k : Fin (n + 1) => IsDoor c (s, k)) = D := by
    ext k
    simp only [D, Finset.mem_filter, Finset.mem_univ, true_and]
    rfl
  rw [hDeq]
  change Odd D.card ↔ Finset.univ.image f = Finset.univ
  by_cases hrain : Finset.univ.image f = Finset.univ
  · simp only [hrain, iff_true]
    have hsurj : Function.Surjective f := fun y => by
      have : y ∈ Finset.univ.image f := by rw [hrain]; exact Finset.mem_univ y
      simpa using this
    have hinj : Function.Injective f := Finite.injective_iff_surjective.mpr hsurj
    obtain ⟨k0, hk0⟩ := hsurj (Fin.last n)
    have hD : D = {k0} := by
      ext k
      simp only [D, Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_singleton]
      constructor
      · intro h
        by_contra hne
        have : f k0 ∈ (Finset.univ.erase k).image f :=
          Finset.mem_image.mpr ⟨k0, Finset.mem_erase.mpr ⟨Ne.symm hne, Finset.mem_univ _⟩, rfl⟩
        rw [h, hk0] at this
        exact (Finset.notMem_erase _ _) this
      · rintro rfl
        ext y
        simp only [Finset.mem_image, Finset.mem_erase, Finset.mem_univ, and_true, T]
        constructor
        · rintro ⟨j, hj, rfl⟩
          exact fun heq => hj (hinj (heq.trans hk0.symm))
        · intro hy
          obtain ⟨j, rfl⟩ := hsurj y
          exact ⟨j, fun hjk => hy (by rw [hjk, hk0]), rfl⟩
    rw [hD, Finset.card_singleton]
    exact odd_one
  · simp only [hrain, iff_false]
    by_cases hDe : D = ∅
    · rw [hDe, Finset.card_empty]
      exact Nat.not_odd_zero
    · obtain ⟨k1, hk1⟩ := Finset.nonempty_iff_ne_empty.mpr hDe
      have hk1_eq : (Finset.univ.erase k1).image f = T := (Finset.mem_filter.mp hk1).2
      have hfk1_ne : f k1 ≠ Fin.last n := by
        intro heq
        apply hrain
        ext y
        simp only [Finset.mem_univ, iff_true]
        by_cases hy : y = Fin.last n
        · exact Finset.mem_image.mpr ⟨k1, Finset.mem_univ _, hy ▸ heq⟩
        · have : y ∈ T := Finset.mem_erase.mpr ⟨hy, Finset.mem_univ _⟩
          rw [← hk1_eq] at this
          obtain ⟨j, _, rfl⟩ := Finset.mem_image.mp this
          exact Finset.mem_image.mpr ⟨j, Finset.mem_univ _, rfl⟩
      have hfk1_mem : f k1 ∈ (Finset.univ.erase k1).image f := by
        rw [hk1_eq]
        exact Finset.mem_erase.mpr ⟨hfk1_ne, Finset.mem_univ _⟩
      obtain ⟨k2, hk2_mem, hk2_eq⟩ := Finset.mem_image.mp hfk1_mem
      have hk2_ne : k2 ≠ k1 := (Finset.mem_erase.mp hk2_mem).1
      have hcard_er : (Finset.univ.erase k1).card = T.card := by simp [T]
      have hinj_er : Set.InjOn f ↑(Finset.univ.erase k1) := by
        apply Finset.injOn_of_card_image_eq
        rw [hk1_eq, hcard_er]
      have hD : D = {k1, k2} := by
        ext k
        simp only [D, Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_insert,
          Finset.mem_singleton]
        constructor
        · intro hk
          by_contra hnot
          push Not at hnot
          have hk_er : k ∈ Finset.univ.erase k1 := Finset.mem_erase.mpr ⟨hnot.1, Finset.mem_univ _⟩
          have hfk_mem : f k ∈ T := by
            rw [← hk1_eq]
            exact Finset.mem_image.mpr ⟨k, hk_er, rfl⟩
          rw [← hk] at hfk_mem
          obtain ⟨j, hj_er, hfj⟩ := Finset.mem_image.mp hfk_mem
          have hjk : j ≠ k := (Finset.mem_erase.mp hj_er).1
          by_cases hj1 : j = k1
          · subst hj1
            have : f k = f k2 := by rw [← hfj, hk2_eq]
            have : k = k2 := hinj_er hk_er hk2_mem this
            exact hnot.2 this
          · have hj_er1 : j ∈ Finset.univ.erase k1 := Finset.mem_erase.mpr ⟨hj1, Finset.mem_univ _⟩
            exact hjk (hinj_er hj_er1 hk_er hfj)
        · rintro (rfl | hk)
          · exact hk1_eq
          · rw [hk]
            ext y
            rw [← hk1_eq]
            simp only [Finset.mem_image, Finset.mem_erase, Finset.mem_univ, and_true]
            constructor
            · rintro ⟨j, hj, rfl⟩
              by_cases hj1 : j = k1
              · exact ⟨k2, hk2_ne, by rw [hj1, hk2_eq]⟩
              · exact ⟨j, hj1, rfl⟩
            · rintro ⟨j, hj, rfl⟩
              by_cases hj2 : j = k2
              · exact ⟨k1, Ne.symm hk2_ne, by rw [hj2, hk2_eq]⟩
              · exact ⟨j, hj2, rfl⟩
      rw [hD, Finset.card_pair (Ne.symm hk2_ne)]
      decide

def isBdryDoor {m N : ℕ} (p : KuhnSimplex (m + 1) N × Fin (m + 2)) : Prop :=
  p.2 = 0 ∧ p.1.π 0 = Fin.last m ∧ p.1.v (Fin.last m) + 1 = N

/-- Total flip function on `KuhnSimplex (m + 1) N × Fin (m + 2)`. -/
noncomputable def flip {m N : ℕ} (p : KuhnSimplex (m + 1) N × Fin (m + 2)) :
    KuhnSimplex (m + 1) N × Fin (m + 2) :=
  let s := p.1
  let k := p.2
  if hk0 : k = 0 then
    let idx := s.π 0
    let v' : Fin (m + 1) → ℕ := fun i => s.v i + if i = idx then 1 else 0
    let π' : Equiv.Perm (Fin (m + 1)) := (shiftLeft m).trans s.π
    if h : Monotone v' ∧ (∀ i, v' i < N) ∧
        (∀ i : Fin (m + 1), ∀ hi : i.val + 1 < m + 1,
          v' i = v' ⟨i.val + 1, hi⟩ → (π'.symm ⟨i.val + 1, hi⟩).val < (π'.symm i).val) then
      (⟨v', π', h.1, h.2.1, h.2.2⟩, Fin.last (m + 1))
    else p
  else if hkl : k = Fin.last (m + 1) then
    let idx := s.π (Fin.last m)
    let v' : Fin (m + 1) → ℕ := fun i => s.v i - if i = idx then 1 else 0
    let π' : Equiv.Perm (Fin (m + 1)) := (shiftLeft m).symm.trans s.π
    if h : 0 < s.v idx ∧ Monotone v' ∧ (∀ i, v' i < N) ∧
        (∀ i : Fin (m + 1), ∀ hi : i.val + 1 < m + 1,
          v' i = v' ⟨i.val + 1, hi⟩ → (π'.symm ⟨i.val + 1, hi⟩).val < (π'.symm i).val) then
      (⟨v', π', h.2.1, h.2.2.1, h.2.2.2⟩, 0)
    else p
  else
    let k1 : Fin (m + 1) := ⟨k.val - 1, by
      have : k.val ≠ m + 1 := fun h1 => hkl (Fin.ext h1); omega⟩
    let k2 : Fin (m + 1) := ⟨k.val, by
      have : k.val ≠ m + 1 := fun h1 => hkl (Fin.ext h1); omega⟩
    let π' : Equiv.Perm (Fin (m + 1)) := (Equiv.swap k1 k2).trans s.π
    if h : ∀ i : Fin (m + 1), ∀ hi : i.val + 1 < m + 1,
        s.v i = s.v ⟨i.val + 1, hi⟩ → (π'.symm ⟨i.val + 1, hi⟩).val < (π'.symm i).val then
      (⟨s.v, π', s.mono, s.lt_N, h⟩, k)
    else p

/-- Case 1 validity helper: `k = 0` and not boundary door. -/
lemma flip_case0_valid {m N : ℕ} (s : KuhnSimplex (m + 1) N)
    (hnb : ¬ (s.π 0 = Fin.last m ∧ s.v (Fin.last m) + 1 = N)) :
    let idx := s.π 0
    let v' : Fin (m + 1) → ℕ := fun i => s.v i + if i = idx then 1 else 0
    let π' : Equiv.Perm (Fin (m + 1)) := (shiftLeft m).trans s.π
    Monotone v' ∧ (∀ i, v' i < N) ∧
      (∀ i : Fin (m + 1), ∀ hi : i.val + 1 < m + 1,
        v' i = v' ⟨i.val + 1, hi⟩ → (π'.symm ⟨i.val + 1, hi⟩).val < (π'.symm i).val) := by
  intro idx v' π'
  have hidx_symm : s.π.symm idx = 0 := s.π.symm_apply_apply _
  have hlt_succ : ∀ h : idx.val + 1 < m + 1, s.v idx < s.v ⟨idx.val + 1, h⟩ := by
    intro h
    have hle : s.v idx ≤ s.v ⟨idx.val + 1, h⟩ := s.mono (show idx ≤ ⟨idx.val + 1, h⟩ from Nat.le_succ _)
    rcases eq_or_lt_of_le hle with heq | hlt
    · have hvalid := s.valid idx h heq
      rw [hidx_symm] at hvalid
      simp at hvalid
    · exact hlt
  have hmono : Monotone v' := by
    intro i j hij
    rcases eq_or_lt_of_le hij with rfl | hlt
    · exact le_rfl
    · dsimp [v']
      by_cases hi : i = idx
      · subst hi
        have h1 : idx.val + 1 < m + 1 := by
          have : idx.val < j.val := hlt
          omega
        have h2 : s.v idx < s.v ⟨idx.val + 1, h1⟩ := hlt_succ h1
        have h3 : s.v ⟨idx.val + 1, h1⟩ ≤ s.v j := s.mono (show (⟨idx.val + 1, h1⟩ : Fin _) ≤ j by
          change idx.val + 1 ≤ j.val; exact hlt)
        split_ifs <;> omega
      · have hle : s.v i ≤ s.v j := s.mono hij
        simp only [hi, ↓reduceIte, add_zero]
        split_ifs <;> omega
  have hltN : ∀ i, v' i < N := by
    intro i
    dsimp [v']
    by_cases hi : i = idx
    · subst hi
      simp only [↓reduceIte]
      by_cases hlast : idx = Fin.last m
      · have hne : s.v (Fin.last m) + 1 ≠ N := fun h => hnb ⟨hlast, h⟩
        rw [hlast]
        have := s.lt_N (Fin.last m)
        omega
      · have h1 : idx.val + 1 < m + 1 := by
          have : idx.val ≠ m := fun h => hlast (Fin.ext h)
          omega
        have h2 : s.v idx < s.v ⟨idx.val + 1, h1⟩ := hlt_succ h1
        have h3 : s.v ⟨idx.val + 1, h1⟩ < N := s.lt_N _
        omega
    · simp only [hi, ↓reduceIte, add_zero]
      exact s.lt_N i
  have hvalid' : ∀ i : Fin (m + 1), ∀ hi : i.val + 1 < m + 1,
      v' i = v' ⟨i.val + 1, hi⟩ → (π'.symm ⟨i.val + 1, hi⟩).val < (π'.symm i).val := by
    intro i hi heq
    set i1 : Fin (m + 1) := ⟨i.val + 1, hi⟩
    have hi1_val : i1.val = i.val + 1 := rfl
    have hπsymm : ∀ x, π'.symm x = (shiftLeft m).symm (s.π.symm x) := fun _ => rfl
    rw [hπsymm, hπsymm, shiftLeft_symm_val, shiftLeft_symm_val]
    by_cases h1 : i = idx
    · subst h1
      rw [hidx_symm]
      have hne : s.π.symm i1 ≠ 0 := by
        intro h0
        have : i1 = idx := by rw [← s.π.apply_symm_apply i1, h0]
        have := congrArg Fin.val this
        omega
      have hne_val : (s.π.symm i1).val ≠ 0 := fun h0 => hne (Fin.ext h0)
      have hltm : (s.π.symm i1).val < m + 1 := (s.π.symm i1).isLt
      simp only [Fin.val_zero, ↓reduceIte, hne_val]
      omega
    · by_cases h2 : i1 = idx
      · dsimp [v'] at heq
        simp only [h1, h2, ↓reduceIte, add_zero] at heq
        have : s.v i ≤ s.v i1 := s.mono (show i ≤ i1 by change i.val ≤ i.val + 1; omega)
        have : s.v i1 = s.v idx := congrArg s.v h2
        omega
      · dsimp [v'] at heq
        simp only [h1, h2, ↓reduceIte, add_zero] at heq
        have hval : (s.π.symm i1).val < (s.π.symm i).val := s.valid i hi heq
        have hne1 : (s.π.symm i).val ≠ 0 := fun h0 => h1 (by
          rw [← s.π.apply_symm_apply i]; exact congrArg s.π (Fin.ext h0))
        have hne2 : (s.π.symm i1).val ≠ 0 := fun h0 => h2 (by
          rw [← s.π.apply_symm_apply i1]; exact congrArg s.π (Fin.ext h0))
        simp only [hne1, hne2, ↓reduceIte]
        omega
  exact ⟨hmono, hltN, hvalid'⟩

/-- Case 2 validity helper: `k = last (m + 1)` and door. -/
lemma flip_caselast_valid {m N : ℕ} {c : (Fin (m + 1) → ℕ) → Fin (m + 2)}
    (hc : IsSperner (N := N) c) (s : KuhnSimplex (m + 1) N)
    (hdoor : IsDoor c (s, Fin.last (m + 1))) :
    let idx := s.π (Fin.last m)
    let v' : Fin (m + 1) → ℕ := fun i => s.v i - if i = idx then 1 else 0
    let π' : Equiv.Perm (Fin (m + 1)) := (shiftLeft m).symm.trans s.π
    0 < s.v idx ∧ Monotone v' ∧ (∀ i, v' i < N) ∧
      (∀ i : Fin (m + 1), ∀ hi : i.val + 1 < m + 1,
        v' i = v' ⟨i.val + 1, hi⟩ → (π'.symm ⟨i.val + 1, hi⟩).val < (π'.symm i).val) := by
  intro idx v' π'
  have hidx_symm : s.π.symm idx = Fin.last m := s.π.symm_apply_apply _
  have hgt_pred : ∀ h : 0 < idx.val, s.v ⟨idx.val - 1, by omega⟩ < s.v idx := by
    intro h
    let prev : Fin (m + 1) := ⟨idx.val - 1, by omega⟩
    have hprev_succ : (⟨prev.val + 1, by dsimp [prev]; omega⟩ : Fin (m + 1)) = idx := by
      ext; dsimp [prev]; omega
    have hle : s.v prev ≤ s.v idx := s.mono (show prev ≤ idx by change idx.val - 1 ≤ idx.val; omega)
    rcases eq_or_lt_of_le hle with heq | hlt
    · have hvalid := s.valid prev (by dsimp [prev]; omega) (by rw [hprev_succ]; exact heq)
      rw [hprev_succ, hidx_symm] at hvalid
      have hltm : (s.π.symm prev).val < m + 1 := (s.π.symm prev).isLt
      simp [Fin.last] at hvalid
      omega
    · exact hlt
  have hvpos : 0 < s.v idx := by
    by_cases h0 : idx.val = 0
    · have hidx0 : idx = 0 := Fin.ext h0
      by_contra hnot
      have hv0 : s.v 0 = 0 := by rw [← hidx0]; omega
      have h0mem : (0 : Fin (m + 2)) ∈ Finset.univ.erase (Fin.last (m + 1)) :=
        Finset.mem_erase.mpr ⟨by intro h; have := congrArg Fin.val h; simp [Fin.last] at this,
          Finset.mem_univ _⟩
      rw [← hdoor] at h0mem
      obtain ⟨j, hj_er, hcj⟩ := Finset.mem_image.mp h0mem
      have hj_ne : j ≠ Fin.last (m + 1) := (Finset.mem_erase.mp hj_er).1
      have hj_lt : j.val < m + 1 := by
        have : j.val ≠ m + 1 := fun h => hj_ne (Fin.ext h)
        omega
      have hx0 : s.vertex j ⟨0, Nat.succ_pos m⟩ = 0 := by
        change s.v 0 + (if (s.π.symm 0).val < j.val then 1 else 0) = 0
        rw [← hidx0, hidx_symm, hidx0, hv0]
        simp only [Fin.val_last, zero_add]
        split_ifs <;> omega
      have hsp := (hc (s.vertex j) (s.vertex_mono j) (s.vertex_le_N j)).1 (Nat.succ_pos m) hx0
      exact hsp hcj
    · have := hgt_pred (by omega)
      omega
  have hmono : Monotone v' := by
    intro i j hij
    rcases eq_or_lt_of_le hij with rfl | hlt
    · exact le_rfl
    · dsimp [v']
      by_cases hj : j = idx
      · subst hj
        have hpos : 0 < idx.val := by have : i.val < idx.val := hlt; omega
        have h1 : s.v ⟨idx.val - 1, by omega⟩ < s.v idx := hgt_pred hpos
        have h2 : s.v i ≤ s.v ⟨idx.val - 1, by omega⟩ :=
          s.mono (show i ≤ ⟨idx.val - 1, by omega⟩ by
            change i.val ≤ idx.val - 1; have : i.val < idx.val := hlt; omega)
        split_ifs <;> omega
      · have hle : s.v i ≤ s.v j := s.mono hij
        simp only [hj, ↓reduceIte, Nat.sub_zero]
        split_ifs <;> omega
  have hltN : ∀ i, v' i < N := fun i => by
    dsimp [v']; have := s.lt_N i; split_ifs <;> omega
  have hvalid' : ∀ i : Fin (m + 1), ∀ hi : i.val + 1 < m + 1,
      v' i = v' ⟨i.val + 1, hi⟩ → (π'.symm ⟨i.val + 1, hi⟩).val < (π'.symm i).val := by
    intro i hi heq
    set i1 : Fin (m + 1) := ⟨i.val + 1, hi⟩
    have hi1_val : i1.val = i.val + 1 := rfl
    have hπsymm : ∀ x, π'.symm x = shiftLeft m (s.π.symm x) := fun _ => rfl
    rw [hπsymm, hπsymm, shiftLeft_val, shiftLeft_val]
    by_cases h2 : i1 = idx
    · rw [h2, hidx_symm]
      have hne : s.π.symm i ≠ Fin.last m := by
        intro hlast
        have : i = idx := by rw [← s.π.apply_symm_apply i, hlast]
        have := congrArg Fin.val (h2.trans this.symm)
        omega
      have hlt_i : (s.π.symm i).val + 1 < m + 1 := by
        have : (s.π.symm i).val ≠ m := fun h => hne (Fin.ext h)
        omega
      simp only [Fin.val_last, lt_self_iff_false, ↓reduceIte, hlt_i]
      omega
    · by_cases h1 : i = idx
      · dsimp [v'] at heq
        simp only [h1, h2, ↓reduceIte, Nat.sub_zero] at heq
        have : s.v idx ≤ s.v i1 := s.mono (show idx ≤ i1 by rw [← h1]; change i.val ≤ i.val + 1; omega)
        have : s.v i = s.v idx := congrArg s.v h1
        omega
      · dsimp [v'] at heq
        simp only [h1, h2, ↓reduceIte, Nat.sub_zero] at heq
        have hval : (s.π.symm i1).val < (s.π.symm i).val := s.valid i hi heq
        have hlt1 : (s.π.symm i).val + 1 < m + 1 := by
          have : s.π.symm i ≠ Fin.last m := fun hlast => h1 (by rw [← s.π.apply_symm_apply i, hlast])
          have : (s.π.symm i).val ≠ m := fun h => this (Fin.ext h)
          omega
        have hlt2 : (s.π.symm i1).val + 1 < m + 1 := by omega
        simp only [hlt1, hlt2, ↓reduceIte]
        omega
  exact ⟨hvpos, hmono, hltN, hvalid'⟩

/-- Case 3 validity helper: `0 < k < m + 1` and door. -/
lemma flip_casemid_valid {m N : ℕ} {c : (Fin (m + 1) → ℕ) → Fin (m + 2)}
    (hc : IsSperner (N := N) c) (s : KuhnSimplex (m + 1) N) (k : Fin (m + 2))
    (hk0 : k ≠ 0) (hkl : k ≠ Fin.last (m + 1))
    (hdoor : IsDoor c (s, k)) :
    let k1 : Fin (m + 1) := ⟨k.val - 1, by
      have : k.val ≠ m + 1 := fun h1 => hkl (Fin.ext h1); omega⟩
    let k2 : Fin (m + 1) := ⟨k.val, by
      have : k.val ≠ m + 1 := fun h1 => hkl (Fin.ext h1); omega⟩
    let π' : Equiv.Perm (Fin (m + 1)) := (Equiv.swap k1 k2).trans s.π
    ∀ i : Fin (m + 1), ∀ hi : i.val + 1 < m + 1,
      s.v i = s.v ⟨i.val + 1, hi⟩ → (π'.symm ⟨i.val + 1, hi⟩).val < (π'.symm i).val := by
  have hk_pos : 0 < k.val := by have : k.val ≠ 0 := fun h => hk0 (Fin.ext h); omega
  have hk_lt : k.val < m + 1 := by have : k.val ≠ m + 1 := fun h => hkl (Fin.ext h); omega
  intro k1 k2 π' i hi heq
  set i1 : Fin (m + 1) := ⟨i.val + 1, hi⟩
  have hval : (s.π.symm i1).val < (s.π.symm i).val := s.valid i hi heq
  have hk1v : k1.val = k.val - 1 := rfl
  have hk2v : k2.val = k.val := rfl
  have hπsymm : ∀ x, π'.symm x = Equiv.swap k1 k2 (s.π.symm x) := fun _ => rfl
  rw [hπsymm, hπsymm]
  by_contra hnot
  have hpair : s.π.symm i1 = k1 ∧ s.π.symm i = k2 := by
    by_cases ha1 : s.π.symm i1 = k1
    · by_cases hb2 : s.π.symm i = k2
      · exact ⟨ha1, hb2⟩
      · exfalso
        have hb1 : s.π.symm i ≠ k1 := fun h => by rw [ha1, h] at hval; omega
        rw [ha1, Equiv.swap_apply_left, Equiv.swap_apply_of_ne_of_ne hb1 hb2] at hnot
        have hgt : k1.val < (s.π.symm i).val := by rw [← ha1]; exact hval
        have hne_val : (s.π.symm i).val ≠ k2.val := fun h => hb2 (Fin.ext h)
        omega
    · exfalso
      by_cases ha2 : s.π.symm i1 = k2
      · have hb1 : s.π.symm i ≠ k1 := fun h => by rw [ha2, h] at hval; omega
        have hb2 : s.π.symm i ≠ k2 := fun h => by rw [ha2, h] at hval; omega
        rw [ha2, Equiv.swap_apply_right, Equiv.swap_apply_of_ne_of_ne hb1 hb2] at hnot
        have hgt : k2.val < (s.π.symm i).val := by rw [← ha2]; exact hval
        omega
      · rw [Equiv.swap_apply_of_ne_of_ne ha1 ha2] at hnot
        by_cases hb1 : s.π.symm i = k1
        · rw [hb1, Equiv.swap_apply_left] at hnot
          have hlt : (s.π.symm i1).val < k1.val := by rw [← hb1]; exact hval
          omega
        · by_cases hb2 : s.π.symm i = k2
          · rw [hb2, Equiv.swap_apply_right] at hnot
            have hne1 : (s.π.symm i1).val ≠ k1.val := fun h => ha1 (Fin.ext h)
            have hlt : (s.π.symm i1).val < k2.val := by rw [← hb2]; exact hval
            omega
          · rw [Equiv.swap_apply_of_ne_of_ne hb1 hb2] at hnot
            exact hnot hval
  have hcol_mem : (⟨i.val + 1, by omega⟩ : Fin (m + 2)) ∈ Finset.univ.erase (Fin.last (m + 1)) :=
    Finset.mem_erase.mpr ⟨by intro h; have := congrArg Fin.val h; simp [Fin.last] at this; omega,
      Finset.mem_univ _⟩
  rw [← hdoor] at hcol_mem
  obtain ⟨j, hj_er, hcj⟩ := Finset.mem_image.mp hcol_mem
  have hjk : j ≠ k := (Finset.mem_erase.mp hj_er).1
  have hjk_val : j.val ≠ k.val := fun h => hjk (Fin.ext h)
  have hveq : s.vertex j i = s.vertex j i1 := by
    dsimp [vertex]
    rw [heq, hpair.1, hpair.2, hk1v, hk2v]
    split_ifs <;> omega
  have hsp := (hc (s.vertex j) (s.vertex_mono j) (s.vertex_le_N j)).2.1 i hi hveq
  exact hsp hcj

lemma flip_mem_and_invol {m N : ℕ} {c : (Fin (m + 1) → ℕ) → Fin (m + 2)}
    (hc : IsSperner (N := N) c) (p : KuhnSimplex (m + 1) N × Fin (m + 2))
    (hdoor : IsDoor c p) (hnb : ¬ isBdryDoor p) :
    IsDoor c (flip p) ∧ ¬ isBdryDoor (flip p) ∧ flip (flip p) = p ∧ flip p ≠ p := by
  rcases p with ⟨s, k⟩
  by_cases hk0 : k = 0
  · subst hk0
    have hnb' : ¬ (s.π 0 = Fin.last m ∧ s.v (Fin.last m) + 1 = N) :=
      fun h => hnb ⟨rfl, h.1, h.2⟩
    have hv := flip_case0_valid s hnb'
    let idx := s.π 0
    let v' : Fin (m + 1) → ℕ := fun i => s.v i + if i = idx then 1 else 0
    let π' : Equiv.Perm (Fin (m + 1)) := (shiftLeft m).trans s.π
    let s' : KuhnSimplex (m + 1) N := ⟨v', π', hv.1, hv.2.1, hv.2.2⟩
    have hflip : flip (s, 0) = (s', Fin.last (m + 1)) := by
      unfold flip
      dsimp only
      rw [dite_eq_left_of_eq_true (eq_true rfl), dite_eq_left_of_eq_true (eq_true hv)]
    rw [hflip]
    have hverts : ∀ j : Fin (m + 2), (hj : j ≠ Fin.last (m + 1)) →
        s'.vertex j = s.vertex ⟨j.val + 1, by
          have : j.val ≠ m + 1 := fun h => hj (Fin.ext h); omega⟩ := by
      intro j hj
      have hjlt : j.val < m + 1 := by have : j.val ≠ m + 1 := fun h => hj (Fin.ext h); omega
      ext i
      dsimp [vertex, s', v', π']
      have hsh : ((shiftLeft m).trans s.π).symm i = (shiftLeft m).symm (s.π.symm i) := rfl
      simp only [hsh, shiftLeft_symm_val]
      by_cases hi : i = idx
      · subst hi
        have hsym : (s.π.symm idx).val = 0 := congrArg Fin.val (s.π.symm_apply_apply _)
        simp only [↓reduceIte, hsym]
        split_ifs <;> omega
      · have hne0 : (s.π.symm i).val ≠ 0 := fun h0 => hi (by
          rw [← s.π.apply_symm_apply i]; exact congrArg s.π (Fin.ext h0))
        simp only [hi, hne0, ↓reduceIte, add_zero]
        split_ifs <;> omega
    have hdoor' : IsDoor c (s', Fin.last (m + 1)) := by
      unfold IsDoor at hdoor ⊢
      refine Eq.trans ?_ hdoor
      ext y
      simp only [Finset.mem_image, Finset.mem_erase, Finset.mem_univ, and_true]
      constructor
      · rintro ⟨j, ⟨hj, rfl⟩⟩
        have hjlt : j.val < m + 1 := by have : j.val ≠ m + 1 := fun h => hj (Fin.ext h); omega
        exact ⟨⟨j.val + 1, by omega⟩, by intro h; have := congrArg Fin.val h; dsimp at this; omega,
          (congrArg c (hverts j hj)).symm⟩
      · rintro ⟨j, ⟨hj, rfl⟩⟩
        have hjpos : 0 < j.val := by have : j.val ≠ 0 := fun h => hj (Fin.ext h); omega
        let j' : Fin (m + 2) := ⟨j.val - 1, by omega⟩
        have hj'ne : j' ≠ Fin.last (m + 1) := by
          intro h; have := congrArg Fin.val h; simp [j', Fin.last] at this; omega
        refine ⟨j', hj'ne, ?_⟩
        rw [hverts j' hj'ne]
        congr 2; ext; dsimp [j']; omega
    have hnb'' : ¬ isBdryDoor (s', Fin.last (m + 1)) := by
      intro h
      have := congrArg Fin.val h.1
      simp [Fin.last] at this
    have hne : (s', Fin.last (m + 1)) ≠ (s, 0) := by
      intro h
      have := congrArg (fun x => x.2.val) h
      simp [Fin.last] at this
    have hinvol : flip (s', Fin.last (m + 1)) = (s, 0) := by
      have hv2 := flip_caselast_valid hc s' hdoor'
      have h0ne : (Fin.last (m + 1) : Fin (m + 2)) ≠ 0 := by
        intro h; have := congrArg Fin.val h; simp [Fin.last] at this
      have hflip2 : flip (s', Fin.last (m + 1)) =
          (⟨fun i => s'.v i - if i = s'.π (Fin.last m) then 1 else 0,
            (shiftLeft m).symm.trans s'.π, hv2.2.1, hv2.2.2.1, hv2.2.2.2⟩, 0) := by
        unfold flip
        dsimp only
        rw [dite_eq_right_of_eq_false (eq_false h0ne),
          dite_eq_left_of_eq_true (eq_true rfl),
          dite_eq_left_of_eq_true (eq_true hv2)]
      rw [hflip2]
      have hidx' : s'.π (Fin.last m) = idx := by
        dsimp [s', π']
        rw [shiftLeft_last]
      congr 1
      apply KuhnSimplex.ext
      · funext i
        dsimp [s', v']
        rw [hidx']
        split_ifs <;> omega
      · dsimp [s', π']
        ext i; simp
    exact ⟨hdoor', hnb'', hinvol, hne⟩
  · by_cases hkl : k = Fin.last (m + 1)
    · subst hkl
      have hv := flip_caselast_valid hc s hdoor
      let idx := s.π (Fin.last m)
      let v' : Fin (m + 1) → ℕ := fun i => s.v i - if i = idx then 1 else 0
      let π' : Equiv.Perm (Fin (m + 1)) := (shiftLeft m).symm.trans s.π
      let s' : KuhnSimplex (m + 1) N := ⟨v', π', hv.2.1, hv.2.2.1, hv.2.2.2⟩
      have hflip : flip (s, Fin.last (m + 1)) = (s', 0) := by
        unfold flip
        dsimp only
        rw [dite_eq_right_of_eq_false (eq_false hk0),
          dite_eq_left_of_eq_true (eq_true rfl),
          dite_eq_left_of_eq_true (eq_true hv)]
      rw [hflip]
      have hverts : ∀ j : Fin (m + 2), j ≠ 0 →
          s'.vertex j = s.vertex ⟨j.val - 1, by omega⟩ := by
        intro j hj
        have hjpos : 0 < j.val := by have : j.val ≠ 0 := fun h => hj (Fin.ext h); omega
        ext i
        change (s.v i - if i = idx then 1 else 0) +
            (if (shiftLeft m (s.π.symm i)).val < j.val then 1 else 0) =
            s.v i + (if (s.π.symm i).val < j.val - 1 then 1 else 0)
        simp only [shiftLeft_val]
        by_cases hi : i = idx
        · subst hi
          have hsym : (s.π.symm idx).val = m := congrArg Fin.val (s.π.symm_apply_apply _)
          have hvpos : 0 < s.v idx := hv.1
          simp only [↓reduceIte, hsym, lt_self_iff_false]
          split_ifs <;> omega
        · have hne_last : (s.π.symm i).val + 1 < m + 1 := by
            have : s.π.symm i ≠ Fin.last m := fun h => hi (by rw [← s.π.apply_symm_apply i, h])
            have : (s.π.symm i).val ≠ m := fun h => this (Fin.ext h)
            omega
          simp only [hi, hne_last, ↓reduceIte, Nat.sub_zero]
          split_ifs <;> omega
      have hdoor' : IsDoor c (s', 0) := by
        unfold IsDoor at hdoor ⊢
        refine Eq.trans ?_ hdoor
        ext y
        simp only [Finset.mem_image, Finset.mem_erase, Finset.mem_univ, and_true]
        constructor
        · rintro ⟨j, ⟨hj, rfl⟩⟩
          have hjpos : 0 < j.val := by have : j.val ≠ 0 := fun h => hj (Fin.ext h); omega
          exact ⟨⟨j.val - 1, by omega⟩,
            by intro h; have := congrArg Fin.val h; simp [Fin.last] at this; omega,
            (congrArg c (hverts j hj)).symm⟩
        · rintro ⟨j, ⟨hj, rfl⟩⟩
          have hjlt : j.val < m + 1 := by have : j.val ≠ m + 1 := fun h => hj (Fin.ext h); omega
          let j' : Fin (m + 2) := ⟨j.val + 1, by omega⟩
          have hj'ne : j' ≠ 0 := by
            intro h; have := congrArg Fin.val h; dsimp [j'] at this; omega
          refine ⟨j', hj'ne, ?_⟩
          rw [hverts j' hj'ne]
          congr 2
      have hidx' : s'.π 0 = idx := by
        dsimp [s', π']
        rw [shiftLeft_symm_zero]
      have hnb'' : ¬ isBdryDoor (s', 0) := by
        intro h
        have hlast : idx = Fin.last m := hidx'.symm.trans h.2.1
        have hN := h.2.2
        dsimp [s', v'] at hN
        simp only [hlast, ↓reduceIte] at hN
        have hlt := s.lt_N (Fin.last m)
        have hvpos : 0 < s.v (Fin.last m) := hlast ▸ hv.1
        omega
      have hne : (s', 0) ≠ (s, Fin.last (m + 1)) := by
        intro h
        have := congrArg (fun x => x.2.val) h
        simp [Fin.last] at this
      have hinvol : flip (s', 0) = (s, Fin.last (m + 1)) := by
        have hv2 := flip_case0_valid s' (fun h => hnb'' ⟨rfl, h.1, h.2⟩)
        have hflip2 : flip (s', 0) =
            (⟨fun i => s'.v i + if i = s'.π 0 then 1 else 0,
              (shiftLeft m).trans s'.π, hv2.1, hv2.2.1, hv2.2.2⟩, Fin.last (m + 1)) := by
          unfold flip
          dsimp only
          rw [dite_eq_left_of_eq_true (eq_true rfl),
            dite_eq_left_of_eq_true (eq_true hv2)]
        rw [hflip2]
        congr 1
        apply KuhnSimplex.ext
        · funext i
          dsimp [s', v']
          rw [hidx']
          have hvpos : 0 < s.v idx := hv.1
          by_cases hi : i = idx
          · subst hi; simp only [↓reduceIte]; omega
          · simp only [hi, ↓reduceIte, Nat.sub_zero, add_zero]
        · dsimp [s', π']
          ext i; simp
      exact ⟨hdoor', hnb'', hinvol, hne⟩
    · -- Mid case: 0 < k < m + 1
      have hk_pos : 0 < k.val := by have : k.val ≠ 0 := fun h => hk0 (Fin.ext h); omega
      have hk_lt : k.val < m + 1 := by have : k.val ≠ m + 1 := fun h => hkl (Fin.ext h); omega
      have hv := flip_casemid_valid hc s k hk0 hkl hdoor
      let k1 : Fin (m + 1) := ⟨k.val - 1, by omega⟩
      let k2 : Fin (m + 1) := ⟨k.val, by omega⟩
      let π' : Equiv.Perm (Fin (m + 1)) := (Equiv.swap k1 k2).trans s.π
      let s' : KuhnSimplex (m + 1) N := ⟨s.v, π', s.mono, s.lt_N, hv⟩
      have hflip : flip (s, k) = (s', k) := by
        unfold flip
        dsimp only
        rw [dite_eq_right_of_eq_false (eq_false hk0),
          dite_eq_right_of_eq_false (eq_false hkl),
          dite_eq_left_of_eq_true (eq_true hv)]
      rw [hflip]
      have hverts : ∀ j : Fin (m + 2), j ≠ k → s'.vertex j = s.vertex j := by
        intro j hj
        have hjk : j.val ≠ k.val := fun h => hj (Fin.ext h)
        ext i
        change s.v i + (if (Equiv.swap k1 k2 (s.π.symm i)).val < j.val then 1 else 0) =
          s.v i + (if (s.π.symm i).val < j.val then 1 else 0)
        by_cases h1 : s.π.symm i = k1
        · have h1v : (s.π.symm i).val = k.val - 1 := congrArg Fin.val h1
          have h2v : (Equiv.swap k1 k2 (s.π.symm i)).val = k.val := by
            rw [h1, Equiv.swap_apply_left]
          simp only [h1v, h2v]
          split_ifs <;> omega
        · by_cases h2 : s.π.symm i = k2
          · have h2v : (s.π.symm i).val = k.val := congrArg Fin.val h2
            have h1v : (Equiv.swap k1 k2 (s.π.symm i)).val = k.val - 1 := by
              rw [h2, Equiv.swap_apply_right]
            simp only [h1v, h2v]
            split_ifs <;> omega
          · rw [Equiv.swap_apply_of_ne_of_ne h1 h2]
      have hdoor' : IsDoor c (s', k) := by
        unfold IsDoor at hdoor ⊢
        refine Eq.trans ?_ hdoor
        ext y
        simp only [Finset.mem_image, Finset.mem_erase, Finset.mem_univ, and_true]
        constructor <;> rintro ⟨j, ⟨hj, rfl⟩⟩
        · exact ⟨j, hj, (congrArg c (hverts j hj)).symm⟩
        · exact ⟨j, hj, congrArg c (hverts j hj)⟩
      have hnb'' : ¬ isBdryDoor (s', k) := fun h => hk0 h.1
      have hne : (s', k) ≠ (s, k) := by
        intro h
        have hπ : π' = s.π := congrArg (fun x => x.1.π) h
        have hk12 : k1 ≠ k2 := by intro heq; have := congrArg Fin.val heq; dsimp [k1, k2] at this; omega
        have : π' k1 = s.π k1 := congrArg (fun e => e k1) hπ
        dsimp [π'] at this
        rw [Equiv.swap_apply_left] at this
        exact hk12 (s.π.injective this).symm
      have hinvol : flip (s', k) = (s, k) := by
        have hv2 := flip_casemid_valid hc s' k hk0 hkl hdoor'
        have hflip2 : flip (s', k) =
            (⟨s'.v, (Equiv.swap k1 k2).trans s'.π, s'.mono, s'.lt_N, hv2⟩, k) := by
          unfold flip
          dsimp only
          rw [dite_eq_right_of_eq_false (eq_false hk0),
            dite_eq_right_of_eq_false (eq_false hkl),
            dite_eq_left_of_eq_true (eq_true hv2)]
        rw [hflip2]
        congr 1
        apply KuhnSimplex.ext
        · rfl
        · dsimp [s', π']
          ext i; simp
      exact ⟨hdoor', hnb'', hinvol, hne⟩

/-- Non-dependent `snoc` helper for `Fin m → ℕ`. -/
def snocNat {m : ℕ} (y : Fin m → ℕ) (a : ℕ) : Fin (m + 1) → ℕ :=
  fun i => if h : i.val < m then y ⟨i.val, h⟩ else a

lemma snocNat_castSucc {m : ℕ} (y : Fin m → ℕ) (a : ℕ) (i : Fin m) :
    snocNat y a i.castSucc = y i := by
  simp [snocNat, i.isLt]

lemma snocNat_last {m : ℕ} (y : Fin m → ℕ) (a : ℕ) :
    snocNat y a (Fin.last m) = a := by
  simp [snocNat, Fin.last]

lemma snocNat_mono {m N : ℕ} (y : Fin m → ℕ) (hmono : Monotone y) (hle : ∀ i, y i ≤ N) :
    Monotone (snocNat y N) := by
  intro i j hij
  by_cases hi : i.val < m <;> by_cases hj : j.val < m
  · simp only [snocNat, hi, hj, ↓reduceDIte]
    exact hmono (show (⟨i.val, hi⟩ : Fin m) ≤ ⟨j.val, hj⟩ from hij)
  · simp only [snocNat, hi, hj, ↓reduceDIte]
    exact hle ⟨i.val, hi⟩
  · have : i.val ≤ j.val := hij
    omega
  · simp only [snocNat, hi, hj, ↓reduceDIte, le_rfl]

lemma snocNat_le {m N : ℕ} (y : Fin m → ℕ) (hle : ∀ i, y i ≤ N) (i : Fin (m + 1)) :
    snocNat y N i ≤ N := by
  dsimp [snocNat]
  split_ifs with h
  · exact hle ⟨i.val, h⟩
  · exact le_rfl

/-- Restricted coloring on the `x (last m) = N` boundary face. -/
def restrictColor {m : ℕ} (c : (Fin (m + 1) → ℕ) → Fin (m + 2)) (N : ℕ) :
    (Fin m → ℕ) → Fin (m + 1) :=
  fun y =>
    if h : c (snocNat y N) = Fin.last (m + 1) then 0
    else (c (snocNat y N)).castPred h

lemma restrictColor_castSucc {m N : ℕ} {c : (Fin (m + 1) → ℕ) → Fin (m + 2)}
    (hc : IsSperner (N := N) c) (y : Fin m → ℕ) (hmono : Monotone y) (hle : ∀ i, y i ≤ N) :
    (restrictColor c N y).castSucc = c (snocNat y N) := by
  have hne : c (snocNat y N) ≠ Fin.last (m + 1) :=
    (hc _ (snocNat_mono y hmono hle) (snocNat_le y hle)).2.2 (Nat.succ_pos m) (by
      have : (⟨m + 1 - 1, by omega⟩ : Fin (m + 1)) = Fin.last m := rfl
      rw [this, snocNat_last])
  simp [restrictColor, hne]

lemma restrictColor_isSperner {m N : ℕ} {c : (Fin (m + 1) → ℕ) → Fin (m + 2)}
    (hc : IsSperner (N := N) c) : IsSperner (N := N) (restrictColor c N) := by
  intro y hmono hle
  have hcs := restrictColor_castSucc hc y hmono hle
  have hsp := hc (snocNat y N) (snocNat_mono y hmono hle) (snocNat_le y hle)
  refine ⟨?_, ?_, ?_⟩
  · intro hm h0 heq
    have h0' : snocNat y N ⟨0, Nat.succ_pos m⟩ = 0 := by
      have : (⟨0, Nat.succ_pos m⟩ : Fin (m + 1)) = (⟨0, hm⟩ : Fin m).castSucc := rfl
      rw [this, snocNat_castSucc]; exact h0
    have heq' : c (snocNat y N) = ⟨0, Nat.succ_pos _⟩ := by
      rw [← hcs, heq]; rfl
    exact hsp.1 (Nat.succ_pos m) h0' heq'
  · intro i hi heq hcol
    have h1 : snocNat y N i.castSucc = snocNat y N ⟨i.val + 1, by omega⟩ := by
      have hcast : (⟨i.val + 1, by omega⟩ : Fin (m + 1)) = (⟨i.val + 1, hi⟩ : Fin m).castSucc := rfl
      rw [hcast, snocNat_castSucc, snocNat_castSucc]; exact heq
    have hcol' : c (snocNat y N) = ⟨i.castSucc.val + 1, by omega⟩ := by
      rw [← hcs, hcol]; rfl
    exact hsp.2.1 i.castSucc (by dsimp; omega) h1 hcol'
  · intro hm hlast hcol
    let im : Fin (m + 1) := (⟨m - 1, by omega⟩ : Fin m).castSucc
    have h1 : snocNat y N im = snocNat y N ⟨im.val + 1, by dsimp [im]; omega⟩ := by
      have h2 : (⟨im.val + 1, by dsimp [im]; omega⟩ : Fin (m + 1)) = Fin.last m := by
        ext; dsimp [im, Fin.last]; omega
      rw [h2, snocNat_castSucc, snocNat_last]; exact hlast
    have hcol' : c (snocNat y N) = ⟨im.val + 1, by dsimp [im]; omega⟩ := by
      rw [← hcs, hcol]; ext; dsimp [im, Fin.last]; omega
    exact hsp.2.1 im (by dsimp [im]; omega) h1 hcol'

/-- Lift a permutation of `Fin m` to a permutation of `Fin (m + 1)` sending `0 ↦ last m`. -/
def liftPerm {m : ℕ} (π : Equiv.Perm (Fin m)) : Equiv.Perm (Fin (m + 1)) where
  toFun j := Fin.cases (Fin.last m) (fun j' => (π j').castSucc) j
  invFun i := Fin.lastCases 0 (fun i' => (π.symm i').succ) i
  left_inv j := by
    refine Fin.cases ?_ (fun j' => ?_) j
    · simp
    · simp
  right_inv i := by
    refine Fin.lastCases ?_ (fun i' => ?_) i
    · simp
    · simp

def liftSimplex {m N : ℕ} (hN : 0 < N) (t : KuhnSimplex m N) : KuhnSimplex (m + 1) N where
  v := snocNat t.v (N - 1)
  π := liftPerm t.π
  mono := snocNat_mono t.v t.mono (fun i => by have := t.lt_N i; omega)
  lt_N := fun i => by
    dsimp [snocNat]
    split_ifs with h
    · exact t.lt_N ⟨i.val, h⟩
    · omega
  valid := by
    intro i hi heq
    have hi_lt : i.val < m := by omega
    let i' : Fin m := ⟨i.val, hi_lt⟩
    have hi_eq : i = i'.castSucc := rfl
    by_cases hlast : i.val + 1 = m
    · have hnext : (⟨i.val + 1, hi⟩ : Fin (m + 1)) = Fin.last m := by
        ext; dsimp [Fin.last]; omega
      rw [hnext, hi_eq]
      simp [liftPerm]
    · have hltm : i'.val + 1 < m := by dsimp [i']; omega
      have hnext : (⟨i.val + 1, hi⟩ : Fin (m + 1)) = (⟨i'.val + 1, hltm⟩ : Fin m).castSucc := rfl
      rw [hnext, hi_eq] at heq ⊢
      rw [snocNat_castSucc, snocNat_castSucc] at heq
      simp only [liftPerm, Equiv.coe_fn_symm_mk, Fin.lastCases_castSucc, Fin.val_succ]
      have := t.valid i' hltm heq
      omega

lemma liftSimplex_vertex_succ {m N : ℕ} (hN : 0 < N) (t : KuhnSimplex m N) (j : Fin (m + 1)) :
    (liftSimplex hN t).vertex j.succ = snocNat (t.vertex j) N := by
  ext i
  by_cases hi : i.val < m
  · let i' : Fin m := ⟨i.val, hi⟩
    have hieq : i = i'.castSucc := rfl
    rw [hieq]
    dsimp [vertex, liftSimplex]
    rw [snocNat_castSucc, snocNat_castSucc]
    have hps : ((liftPerm t.π).symm i'.castSucc).val = (t.π.symm i').val + 1 := by
      simp [liftPerm]
    rw [hps]
    simp only [Nat.add_lt_add_iff_right]
    rfl
  · have hieq : i = Fin.last m := Fin.ext (by simp [Fin.last]; omega)
    rw [hieq]
    dsimp [vertex, liftSimplex]
    rw [snocNat_last, snocNat_last]
    have hps : ((liftPerm t.π).symm (Fin.last m)).val = 0 := by
      simp [liftPerm]
    rw [hps]
    simp only [Fin.val_succ, Nat.zero_lt_succ, ↓reduceIte]
    omega

/-- Bijection between rainbow `m`-simplices and boundary doors in dimension `m + 1`. -/
lemma card_bdryDoors_eq_card_rainbow {m N : ℕ} (hN : 0 < N)
    (c : (Fin (m + 1) → ℕ) → Fin (m + 2)) (hc : IsSperner (N := N) c) :
    (Finset.univ.filter (fun p : KuhnSimplex (m + 1) N × Fin (m + 2) =>
      IsDoor c p ∧ isBdryDoor p)).card =
    (Finset.univ.filter (IsRainbow (restrictColor c N) : KuhnSimplex m N → Prop)).card := by
  symm
  refine Finset.card_bij (fun t _ => (liftSimplex hN t, (0 : Fin (m + 2)))) ?_ ?_ ?_
  · intro t ht
    have hrain : IsRainbow (restrictColor c N) t := (Finset.mem_filter.mp ht).2
    refine Finset.mem_filter.mpr ⟨Finset.mem_univ _, ?_, ?_⟩
    · unfold IsDoor
      ext y
      simp only [Finset.mem_image, Finset.mem_erase, Finset.mem_univ, and_true]
      constructor
      · rintro ⟨j, ⟨hj, rfl⟩⟩
        have hjpos : 0 < j.val := by have : j.val ≠ 0 := fun h => hj (Fin.ext h); omega
        let j' : Fin (m + 1) := ⟨j.val - 1, by omega⟩
        have hj_eq : j = j'.succ := by ext; dsimp [j']; omega
        rw [hj_eq, liftSimplex_vertex_succ hN t j',
          ← restrictColor_castSucc hc _ (t.vertex_mono j') (t.vertex_le_N j')]
        exact Fin.castSucc_ne_last _
      · intro hy
        let y' : Fin (m + 1) := y.castPred hy
        have hy' : y' ∈ Finset.univ.image (fun k => restrictColor c N (t.vertex k)) := by
          rw [hrain]; exact Finset.mem_univ _
        obtain ⟨k, _, hk⟩ := Finset.mem_image.mp hy'
        refine ⟨k.succ, Fin.succ_ne_zero k, ?_⟩
        rw [liftSimplex_vertex_succ hN t k,
          ← restrictColor_castSucc hc _ (t.vertex_mono k) (t.vertex_le_N k), hk]
        exact Fin.castSucc_castPred y hy
    · refine ⟨rfl, ?_, ?_⟩
      · dsimp [liftSimplex, liftPerm]
      · dsimp [liftSimplex]; rw [snocNat_last]; omega
  · intro t1 _ t2 _ h
    have hs : liftSimplex hN t1 = liftSimplex hN t2 := congrArg Prod.fst h
    apply KuhnSimplex.ext
    · funext i
      have hv := congrArg (fun s => s.v i.castSucc) hs
      dsimp [liftSimplex] at hv
      rw [snocNat_castSucc, snocNat_castSucc] at hv
      exact hv
    · ext i
      have hπ := congrArg (fun s => s.π i.succ) hs
      dsimp [liftSimplex, liftPerm] at hπ
      exact congrArg Fin.val (Fin.castSucc_injective m hπ)
  · rintro ⟨s, k⟩ hmem
    obtain ⟨_, hdoor, hk0, hπ0, hvN⟩ := Finset.mem_filter.mp hmem
    dsimp only at hk0 hπ0 hvN
    subst hk0
    have hπ_succ_ne : ∀ j : Fin m, s.π j.succ ≠ Fin.last m := fun j h =>
      Fin.succ_ne_zero j (s.π.injective (h.trans hπ0.symm))
    have hπ_symm_cast_ne : ∀ i : Fin m, s.π.symm i.castSucc ≠ 0 := fun i h =>
      Fin.castSucc_ne_last i (by
        have := congrArg s.π h
        simpa [hπ0] using this)
    let πt : Equiv.Perm (Fin m) :=
      { toFun := fun j => (s.π j.succ).castPred (hπ_succ_ne j)
        invFun := fun i => (s.π.symm i.castSucc).pred (hπ_symm_cast_ne i)
        left_inv := fun j => by
          ext; dsimp
          have : ((s.π j.succ).castPred (hπ_succ_ne j)).castSucc = s.π j.succ :=
            Fin.castSucc_castPred _ _
          rw [this, s.π.symm_apply_apply]; rfl
        right_inv := fun i => by
          ext; dsimp
          have : ((s.π.symm i.castSucc).pred (hπ_symm_cast_ne i)).succ = s.π.symm i.castSucc :=
            Fin.succ_pred _ _
          rw [this, s.π.apply_symm_apply]; rfl }
    let t : KuhnSimplex m N :=
      { v := fun i => s.v i.castSucc
        π := πt
        mono := fun i j hij => s.mono (Fin.castSucc_le_castSucc_iff.mpr hij)
        lt_N := fun i => s.lt_N i.castSucc
        valid := fun i hi heq => by
          have h := s.valid i.castSucc (by dsimp; omega) heq
          have hcast_eq : (⟨i.castSucc.val + 1, by dsimp; omega⟩ : Fin (m + 1)) =
              (⟨i.val + 1, hi⟩ : Fin m).castSucc := rfl
          rw [hcast_eq] at h
          have h1pos : 0 < (s.π.symm i.castSucc).val :=
            Nat.pos_of_ne_zero fun h0 => hπ_symm_cast_ne i (Fin.ext h0)
          have h2pos : 0 < (s.π.symm (⟨i.val + 1, hi⟩ : Fin m).castSucc).val :=
            Nat.pos_of_ne_zero fun h0 => hπ_symm_cast_ne ⟨i.val + 1, hi⟩ (Fin.ext h0)
          have h1 : (πt.symm i).val = (s.π.symm i.castSucc).val - 1 := rfl
          have h2 : (πt.symm ⟨i.val + 1, hi⟩).val =
              (s.π.symm (⟨i.val + 1, hi⟩ : Fin m).castSucc).val - 1 := rfl
          omega }
    have hlift : liftSimplex hN t = s := by
      apply KuhnSimplex.ext
      · funext i
        by_cases hi : i.val < m
        · let i' : Fin m := ⟨i.val, hi⟩
          have hieq : i = i'.castSucc := rfl
          rw [hieq]; dsimp [liftSimplex, t]; rw [snocNat_castSucc]
        · have hieq : i = Fin.last m := Fin.ext (by simp [Fin.last]; omega)
          rw [hieq]; dsimp [liftSimplex]; rw [snocNat_last]; omega
      · ext j
        refine Fin.cases ?_ (fun j' => ?_) j
        · dsimp [liftSimplex, liftPerm]; exact congrArg Fin.val hπ0.symm
        · dsimp [liftSimplex, liftPerm, t, πt]
    have hrain : IsRainbow (restrictColor c N) t := by
      unfold IsRainbow
      ext y
      simp only [Finset.mem_image, Finset.mem_univ, true_and, iff_true]
      have hy : y.castSucc ∈ (Finset.univ.erase (0 : Fin (m + 2))).image (fun k => c (s.vertex k)) := by
        rw [hdoor]
        exact Finset.mem_erase.mpr ⟨Fin.castSucc_ne_last y, Finset.mem_univ _⟩
      obtain ⟨j, hj, hcj⟩ := Finset.mem_image.mp hy
      have hjne : j ≠ 0 := (Finset.mem_erase.mp hj).1
      have hjpos : 0 < j.val := by have : j.val ≠ 0 := fun h => hjne (Fin.ext h); omega
      let j' : Fin (m + 1) := ⟨j.val - 1, by omega⟩
      have hj_eq : j = j'.succ := by ext; dsimp [j']; omega
      refine ⟨j', ?_⟩
      apply Fin.castSucc_injective
      rw [restrictColor_castSucc hc _ (t.vertex_mono j') (t.vertex_le_N j'),
        ← liftSimplex_vertex_succ hN t j', hlift, ← hj_eq, hcj]
    exact ⟨t, Finset.mem_filter.mpr ⟨Finset.mem_univ _, hrain⟩, Prod.ext hlift rfl⟩

/-- **Sperner's Lemma** on the Kuhn triangulation of the ordered simplex. -/
theorem sperner_odd_rainbow : ∀ (n N : ℕ) (_hN : 0 < N)
    (c : (Fin n → ℕ) → Fin (n + 1)), IsSperner (N := N) c →
    Odd (Finset.univ.filter (IsRainbow c : KuhnSimplex n N → Prop)).card
  | 0, N, hN, c, _ => by
    let s0 : KuhnSimplex 0 N :=
      { v := Fin.elim0
        π := Equiv.refl _
        mono := fun i => Fin.elim0 i
        lt_N := fun i => Fin.elim0 i
        valid := fun i => Fin.elim0 i }
    have huniv : Finset.univ.filter (IsRainbow c : KuhnSimplex 0 N → Prop) = {s0} := by
      ext s
      simp only [Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_singleton]
      constructor
      · intro _
        apply KuhnSimplex.ext
        · funext i; exact Fin.elim0 i
        · ext i; exact Fin.elim0 i
      · rintro rfl
        ext y
        have hy : y = 0 := Fin.eq_zero y
        have h0 : c (s0.vertex 0) = 0 := Fin.eq_zero _
        simp [hy, h0]
    rw [huniv, Finset.card_singleton]
    exact odd_one
  | m + 1, N, hN, c, hc => by
    let P := Finset.univ.filter (fun p : KuhnSimplex (m + 1) N × Fin (m + 2) => IsDoor c p)
    let B := Finset.univ.filter (fun p : KuhnSimplex (m + 1) N × Fin (m + 2) =>
      IsDoor c p ∧ isBdryDoor p)
    have hBsub : B ⊆ P := fun p hp =>
      Finset.mem_filter.mpr ⟨Finset.mem_univ _, (Finset.mem_filter.mp hp).2.1⟩
    have hIeven : Even (P \ B).card := by
      refine even_card_of_invol (P \ B) flip ?_ ?_ ?_
      · intro p hp
        have hpP : IsDoor c p := (Finset.mem_filter.mp (Finset.mem_sdiff.mp hp).1).2
        have hnb : ¬ isBdryDoor p := fun hb =>
          (Finset.mem_sdiff.mp hp).2 (Finset.mem_filter.mpr ⟨Finset.mem_univ _, hpP, hb⟩)
        have h := flip_mem_and_invol hc p hpP hnb
        exact Finset.mem_sdiff.mpr
          ⟨Finset.mem_filter.mpr ⟨Finset.mem_univ _, h.1⟩,
           fun hb => h.2.1 (Finset.mem_filter.mp hb).2.2⟩
      · intro p hp
        have hpP : IsDoor c p := (Finset.mem_filter.mp (Finset.mem_sdiff.mp hp).1).2
        have hnb : ¬ isBdryDoor p := fun hb =>
          (Finset.mem_sdiff.mp hp).2 (Finset.mem_filter.mpr ⟨Finset.mem_univ _, hpP, hb⟩)
        exact (flip_mem_and_invol hc p hpP hnb).2.2.1
      · intro p hp
        have hpP : IsDoor c p := (Finset.mem_filter.mp (Finset.mem_sdiff.mp hp).1).2
        have hnb : ¬ isBdryDoor p := fun hb =>
          (Finset.mem_sdiff.mp hp).2 (Finset.mem_filter.mpr ⟨Finset.mem_univ _, hpP, hb⟩)
        exact (flip_mem_and_invol hc p hpP hnb).2.2.2
    have hPcard : P.card =
        ∑ s : KuhnSimplex (m + 1) N, (Finset.univ.filter (fun k => IsDoor c (s, k))).card := by
      have h1 : P = (Finset.univ : Finset (KuhnSimplex (m + 1) N)).biUnion
          (fun s => (Finset.univ.filter (fun k => IsDoor c (s, k))).map
            ⟨fun k => (s, k), fun _ _ h => congrArg Prod.snd h⟩) := by
        ext ⟨s, k⟩
        simp only [P, Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_biUnion,
          Finset.mem_map, Function.Embedding.coeFn_mk]
        constructor
        · intro h; exact ⟨s, k, h, rfl⟩
        · rintro ⟨a, b, h, hab⟩
          cases hab
          exact h
      rw [h1, Finset.card_biUnion]
      · simp only [Finset.card_map]
      · intro s1 _ s2 _ hne
        change Disjoint _ _
        rw [Finset.disjoint_left]
        intro p hp1 hp2
        simp only [Finset.mem_map, Finset.mem_filter, Function.Embedding.coeFn_mk] at hp1 hp2
        rcases hp1 with ⟨k1, _, rfl⟩
        rcases hp2 with ⟨k2, _, heq⟩
        exact hne (congrArg Prod.fst heq).symm
    have hodd_P : Odd P.card ↔
        Odd (Finset.univ.filter (IsRainbow c : KuhnSimplex (m + 1) N → Prop)).card := by
      rw [hPcard, odd_sum_iff_odd_filter]
      have hfilt : Finset.univ.filter (fun s : KuhnSimplex (m + 1) N =>
          Odd (Finset.univ.filter (fun k => IsDoor c (s, k))).card) =
          Finset.univ.filter (IsRainbow c : KuhnSimplex (m + 1) N → Prop) := by
        ext s
        simp [card_doors_simplex_mod_two]
      rw [hfilt]
    rw [← hodd_P, odd_card_iff_odd_of_partition P B hBsub hIeven,
      card_bdryDoors_eq_card_rainbow hN c hc]
    exact sperner_odd_rainbow m N hN (restrictColor c N) (restrictColor_isSperner hc)

theorem sperner_exists_rainbow {n N : ℕ} (hN : 0 < N)
    (c : (Fin n → ℕ) → Fin (n + 1)) (hc : IsSperner (N := N) c) :
    ∃ s : KuhnSimplex n N, IsRainbow c s := by
  have hodd := sperner_odd_rainbow n N hN c hc
  have hne : (Finset.univ.filter (IsRainbow c : KuhnSimplex n N → Prop)).Nonempty :=
    Finset.card_pos.mp (Nat.pos_of_ne_zero (by rintro h; rw [h] at hodd; exact Nat.not_odd_zero hodd))
  obtain ⟨s, hs⟩ := hne
  exact ⟨s, (Finset.mem_filter.mp hs).2⟩

end KuhnSimplex

/-! ### Part 3: Brouwer's Fixed-Point Theorem on the standard simplex -/

def stdSimplex (n : ℕ) : Set (Fin (n + 1) → ℝ) :=
  {t | (∀ i, 0 ≤ t i) ∧ ∑ i, t i = 1}

lemma isCompact_stdSimplex (n : ℕ) : IsCompact (stdSimplex n) := by
  have hsub : stdSimplex n ⊆ Set.pi Set.univ (fun _ : Fin (n + 1) => Set.Icc (0 : ℝ) 1) := by
    intro t ⟨h0, hsum⟩ i _
    refine ⟨h0 i, ?_⟩
    rw [← hsum]
    exact Finset.single_le_sum (fun j _ => h0 j) (Finset.mem_univ i)
  have hclosed : IsClosed (stdSimplex n) := by
    have h1 : IsClosed {t : Fin (n + 1) → ℝ | ∀ i, 0 ≤ t i} := by
      have : {t : Fin (n + 1) → ℝ | ∀ i, 0 ≤ t i} = ⋂ i, {t | 0 ≤ t i} := by ext; simp
      rw [this]
      exact isClosed_iInter fun i => isClosed_le continuous_const (continuous_apply i)
    have h2 : IsClosed {t : Fin (n + 1) → ℝ | ∑ i, t i = 1} :=
      isClosed_eq (continuous_finsetSum _ fun i _ => continuous_apply i) continuous_const
    exact h1.inter h2
  exact (isCompact_univ_pi fun _ => isCompact_Icc).of_isClosed_subset hclosed hsub

/-- Map a monotone grid vertex `x : Fin n → ℕ` (`x i ≤ N`) to barycentric coords in `Δ^n`. -/
noncomputable def gridToSimplex {n : ℕ} (N : ℕ) (x : Fin n → ℕ) : Fin (n + 1) → ℝ :=
  fun i =>
    if h0 : i.val = 0 then
      if hn : 0 < n then (x ⟨0, hn⟩ : ℝ) / N else 1
    else if hlast : i.val = n then
      (N - x ⟨n - 1, by omega⟩ : ℝ) / N
    else
      ((x ⟨i.val, by omega⟩ : ℝ) - (x ⟨i.val - 1, by omega⟩ : ℝ)) / N

lemma gridToSimplex_mem {n N : ℕ} (hN : 0 < N) (x : Fin n → ℕ)
    (hmono : Monotone x) (hle : ∀ i, x i ≤ N) :
    gridToSimplex N x ∈ stdSimplex n := by
  have hNpos : (0 : ℝ) < N := Nat.cast_pos.mpr hN
  refine ⟨?_, ?_⟩
  · intro i
    dsimp [gridToSimplex]
    split_ifs with h0 hn hlast
    · positivity
    · norm_num
    · have : (x ⟨n - 1, by omega⟩ : ℝ) ≤ N := Nat.cast_le.mpr (hle _)
      exact div_nonneg (by linarith) hNpos.le
    · have : (x ⟨i.val - 1, by omega⟩ : ℝ) ≤ (x ⟨i.val, by omega⟩ : ℝ) :=
        Nat.cast_le.mpr (hmono (show (⟨i.val - 1, by omega⟩ : Fin n) ≤ ⟨i.val, by omega⟩ by
          change i.val - 1 ≤ i.val; omega))
      exact div_nonneg (by linarith) hNpos.le
  · cases n with
    | zero => simp [gridToSimplex]
    | succ m =>
      have hNne : (N : ℝ) ≠ 0 := hNpos.ne'
      have hsum : ∀ k : ℕ, (hk : k ≤ m + 1) →
          ∑ i : Fin (m + 2) with i.val < k, gridToSimplex N x i =
          if h0 : k = 0 then 0
          else (x ⟨k - 1, by omega⟩ : ℝ) / N := by
        intro k hk
        induction k with
        | zero => simp
        | succ k ih =>
          have hfilt : Finset.univ.filter (fun i : Fin (m + 2) => i.val < k + 1) =
              insert ⟨k, by omega⟩ (Finset.univ.filter (fun i : Fin (m + 2) => i.val < k)) := by
            ext i; simp only [Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_insert]
            constructor
            · intro h; rcases eq_or_lt_of_le (Nat.lt_succ_iff.mp h) with heq | hlt
              · left; exact Fin.ext heq
              · right; exact hlt
            · rintro (rfl | hlt)
              · simp
              · omega
          rw [hfilt, Finset.sum_insert (by simp)]
          rw [ih (by omega)]
          cases k with
          | zero =>
            simp [gridToSimplex]
          | succ k' =>
            have hk1 : k' + 1 ≠ 0 := by omega
            have hk2 : k' + 2 ≠ 0 := by omega
            have hne_last : k' + 1 ≠ m + 1 := by omega
            simp only [hk1, hk2, hne_last, ↓reduceDIte, gridToSimplex, Nat.add_sub_cancel]
            ring
      have hall : Finset.univ = insert (Fin.last (m + 1))
          (Finset.univ.filter (fun i : Fin (m + 2) => i.val < m + 1)) := by
        ext i; simp only [Finset.mem_univ, Finset.mem_insert, Finset.mem_filter, true_and, true_iff]
        by_cases h : i.val = m + 1
        · left; exact Fin.ext h
        · right; omega
      rw [hall, Finset.sum_insert (by simp), hsum (m + 1) le_rfl]
      have hne0 : m + 1 ≠ 0 := by omega
      simp only [hne0, ↓reduceDIte, gridToSimplex, Fin.val_last, Nat.add_sub_cancel]
      field_simp [hNne]
      ring

lemma gridToSimplex_dist_le {n N : ℕ} (hN : 0 < N) (s : KuhnSimplex n N)
    (k1 k2 : Fin (n + 1)) (i : Fin (n + 1)) :
    |gridToSimplex N (s.vertex k1) i - gridToSimplex N (s.vertex k2) i| ≤ 1 / (N : ℝ) := by
  have hNpos : (0 : ℝ) < N := Nat.cast_pos.mpr hN
  have hstep : ∀ (j : Fin n), |(s.vertex k1 j : ℝ) - (s.vertex k2 j : ℝ)| ≤ 1 := by
    intro j
    dsimp [KuhnSimplex.vertex]
    push_cast
    split_ifs <;> norm_num
  have hdiff_mono : ∀ (a b : Fin n),
      |((s.vertex k1 b : ℝ) - (s.vertex k1 a : ℝ)) -
       ((s.vertex k2 b : ℝ) - (s.vertex k2 a : ℝ))| ≤ 1 := by
    intro a b
    dsimp [KuhnSimplex.vertex]
    push_cast
    rcases le_total k1.val k2.val with hle | hle <;> split_ifs <;>
      first | omega | (ring_nf; norm_num)
  dsimp [gridToSimplex]
  split_ifs with h0 hn hlast
  · rw [← sub_div, abs_div, abs_of_pos hNpos]
    exact div_le_div_of_nonneg_right (hstep _) hNpos.le
  · simp
  · rw [← sub_div, abs_div, abs_of_pos hNpos]
    have : ((N : ℝ) - (s.vertex k1 ⟨n - 1, by omega⟩ : ℝ)) -
        ((N : ℝ) - (s.vertex k2 ⟨n - 1, by omega⟩ : ℝ)) =
        -((s.vertex k1 ⟨n - 1, by omega⟩ : ℝ) - (s.vertex k2 ⟨n - 1, by omega⟩ : ℝ)) := by ring
    rw [this, abs_neg]
    exact div_le_div_of_nonneg_right (hstep _) hNpos.le
  · rw [← sub_div, abs_div, abs_of_pos hNpos]
    exact div_le_div_of_nonneg_right (hdiff_mono ⟨i.val - 1, by omega⟩ ⟨i.val, by omega⟩) hNpos.le

/-- **Brouwer's Fixed-Point Theorem** on the standard simplex `Δ^n`. -/
theorem brouwer_simplex (n : ℕ) (F : (Fin (n + 1) → ℝ) → (Fin (n + 1) → ℝ))
    (hcont : ContinuousOn F (stdSimplex n))
    (hmaps : Set.MapsTo F (stdSimplex n) (stdSimplex n)) :
    ∃ t ∈ stdSimplex n, F t = t := by
  classical
  have hex_seq : ∀ m : ℕ, ∃ v : Fin (n + 1) → (Fin (n + 1) → ℝ),
      (∀ i, v i ∈ stdSimplex n) ∧
      (∀ i, F (v i) i ≤ v i i) ∧
      (∀ i j r, |v i r - v j r| ≤ 1 / ((m + 1 : ℕ) : ℝ)) := by
    intro m
    let N := m + 1
    have hN : 0 < N := Nat.succ_pos m
    have hgood : ∀ x : Fin n → ℕ, Monotone x → (∀ i, x i ≤ N) →
        ∃ i : Fin (n + 1), 0 < gridToSimplex N x i ∧
          F (gridToSimplex N x) i ≤ gridToSimplex N x i := by
      intro x hm hl
      let t := gridToSimplex N x
      have ht : t ∈ stdSimplex n := gridToSimplex_mem hN x hm hl
      have hFt : F t ∈ stdSimplex n := hmaps ht
      by_contra hnone
      push Not at hnone
      have hle_all : ∀ i, t i ≤ F t i := fun i => by
        rcases eq_or_lt_of_le (ht.1 i) with h0 | hpos
        · rw [← h0]; exact hFt.1 i
        · exact (hnone i hpos).le
      have hex_pos : ∃ i, 0 < t i := by
        by_contra hall
        push Not at hall
        have : ∑ i, t i = 0 := Finset.sum_eq_zero fun i _ => le_antisymm (hall i) (ht.1 i)
        linarith [ht.2]
      obtain ⟨i0, hi0⟩ := hex_pos
      have hlt_sum : ∑ i, t i < ∑ i, F t i :=
        Finset.sum_lt_sum (fun i _ => hle_all i) ⟨i0, Finset.mem_univ _, hnone i0 hi0⟩
      linarith [ht.2, hFt.2]
    let c : (Fin n → ℕ) → Fin (n + 1) := fun x =>
      if h : Monotone x ∧ ∀ i, x i ≤ N then
        (hgood x h.1 h.2).choose
      else 0
    have hc_spec : ∀ x, Monotone x → (∀ i, x i ≤ N) →
        0 < gridToSimplex N x (c x) ∧ F (gridToSimplex N x) (c x) ≤ gridToSimplex N x (c x) := by
      intro x hm hl
      dsimp [c]
      rw [dite_eq_left_of_eq_true (eq_true ⟨hm, hl⟩)]
      exact (hgood x hm hl).choose_spec
    have hc_sp : KuhnSimplex.IsSperner (N := N) c := by
      intro x hm hl
      have hpos := (hc_spec x hm hl).1
      refine ⟨?_, ?_, ?_⟩
      · intro hn hx0 heq
        rw [heq] at hpos
        dsimp [gridToSimplex] at hpos
        simp [hn, hx0] at hpos
      · intro i hi hxeq heq
        rw [heq] at hpos
        dsimp [gridToSimplex] at hpos
        have hne0 : i.val + 1 ≠ 0 := by omega
        have hnen : i.val + 1 ≠ n := by omega
        simp only [hne0, hnen, ↓reduceDIte, Nat.add_sub_cancel] at hpos
        have : x ⟨i.val + 1, hi⟩ = x i := hxeq.symm
        simp [this] at hpos
      · intro hn hxN heq
        rw [heq] at hpos
        dsimp [gridToSimplex] at hpos
        have hne0 : n ≠ 0 := by omega
        simp only [Fin.val_last, hne0, ↓reduceDIte, hxN, sub_self, zero_div,
          lt_self_iff_false] at hpos
    obtain ⟨s, hrain⟩ := KuhnSimplex.sperner_exists_rainbow hN c hc_sp
    have hchoose : ∀ i : Fin (n + 1), ∃ k : Fin (n + 1), c (s.vertex k) = i := fun i => by
      have : i ∈ Finset.univ.image (fun k => c (s.vertex k)) := by
        rw [hrain]; exact Finset.mem_univ i
      simpa using this
    let idx : Fin (n + 1) → Fin (n + 1) := fun i => (hchoose i).choose
    refine ⟨fun i => gridToSimplex N (s.vertex (idx i)), ?_, ?_, ?_⟩
    · intro i
      exact gridToSimplex_mem hN _ (s.vertex_mono _) (s.vertex_le_N _)
    · intro i
      have hci : c (s.vertex (idx i)) = i := (hchoose i).choose_spec
      have hspec := (hc_spec _ (s.vertex_mono (idx i)) (s.vertex_le_N (idx i))).2
      rwa [hci] at hspec
    · intro i j r
      exact gridToSimplex_dist_le hN s (idx i) (idx j) r
  choose v hv_mem hv_le hv_dist using hex_seq
  obtain ⟨tstar, htstar, φ, hφ_mono, hφ_lim⟩ :=
    (isCompact_stdSimplex n).tendsto_subseq (fun m => hv_mem m 0)
  have hlim_i : ∀ i : Fin (n + 1),
      Filter.Tendsto (fun k => v (φ k) i) Filter.atTop (nhds tstar) := by
    intro i
    rw [tendsto_pi_nhds] at hφ_lim ⊢
    intro r
    have h0 := hφ_lim r
    have hdiff : Filter.Tendsto (fun k => v (φ k) i r - v (φ k) 0 r)
        Filter.atTop (nhds 0) := by
      refine squeeze_zero_norm (a := fun k => (1 : ℝ) / ((φ k + 1 : ℕ) : ℝ))
        (fun k => hv_dist (φ k) i 0 r) ?_
      have hinv : Filter.Tendsto (fun k : ℕ => (1 : ℝ) / ((k + 1 : ℕ) : ℝ))
          Filter.atTop (nhds 0) := by
        simpa [one_div] using tendsto_one_div_add_atTop_nhds_zero_nat (𝕜 := ℝ)
      exact hinv.comp hφ_mono.tendsto_atTop
    have hadd := h0.add hdiff
    simpa using hadd
  have hFle : ∀ i : Fin (n + 1), F tstar i ≤ tstar i := by
    intro i
    have hFlim : Filter.Tendsto (fun k => F (v (φ k) i)) Filter.atTop (nhds (F tstar)) :=
      Filter.Tendsto.comp (hcont tstar htstar)
        (tendsto_nhdsWithin_of_tendsto_nhds_of_eventually_within _
          (hlim_i i) (Filter.Eventually.of_forall fun k => hv_mem (φ k) i))
    have hFi : Filter.Tendsto (fun k => F (v (φ k) i) i) Filter.atTop (nhds (F tstar i)) :=
      (tendsto_pi_nhds.mp hFlim) i
    have hti : Filter.Tendsto (fun k => v (φ k) i i) Filter.atTop (nhds (tstar i)) :=
      (tendsto_pi_nhds.mp (hlim_i i)) i
    exact le_of_tendsto_of_tendsto hFi hti (Filter.Eventually.of_forall fun k => hv_le (φ k) i)
  have hFtstar : F tstar ∈ stdSimplex n := hmaps htstar
  refine ⟨tstar, htstar, ?_⟩
  ext i
  by_contra hne
  have hlt : F tstar i < tstar i := lt_of_le_of_ne (hFle i) hne
  have hsum_lt : ∑ j, F tstar j < ∑ j, tstar j :=
    Finset.sum_lt_sum (fun j _ => hFle j) ⟨i, Finset.mem_univ _, hlt⟩
  linarith [htstar.2, hFtstar.2]

/-! ### Part 4: Schauder's Fixed-Point Theorem -/

/-- **Schauder's Fixed-Point Theorem** for a continuous self-map of a nonempty compact convex
subset of a real normed space. -/
theorem schauder_fixed_point
    {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
    {K : Set E} (hK_compact : IsCompact K) (hK_convex : Convex ℝ K) (hK_nonempty : K.Nonempty)
    {T : E → E} (hT_cont : ContinuousOn T K) (hT_maps : Set.MapsTo T K K) :
    ∃ x ∈ K, T x = x := by
  classical
  have happrox : ∀ ε : ℝ, 0 < ε → ∃ y ∈ K, ‖y - T y‖ ≤ ε := by
    intro ε hε
    obtain ⟨s, hsK, hsfin, hcov⟩ := hK_compact.elim_finite_subcover_image
      (c := fun x => Metric.ball x ε) (fun x _ => Metric.isOpen_ball)
      (fun x hx => Set.mem_biUnion hx (Metric.mem_ball_self hε))
    let sf : Finset E := hsfin.toFinset
    have hsfK : ∀ a ∈ sf, a ∈ K := fun a ha => hsK (hsfin.mem_toFinset.mp ha)
    have hsf_cov : K ⊆ ⋃ x ∈ sf, Metric.ball x ε := by
      intro y hy
      obtain ⟨a, ha, hya⟩ := Set.mem_iUnion₂.mp (hcov hy)
      exact Set.mem_iUnion₂.mpr ⟨a, hsfin.mem_toFinset.mpr ha, hya⟩
    have hsne : sf.Nonempty := by
      obtain ⟨x0, hx0⟩ := hK_nonempty
      obtain ⟨a, ha, _⟩ := Set.mem_iUnion₂.mp (hsf_cov hx0)
      exact ⟨a, ha⟩
    have hcard_pos : 0 < sf.card := Finset.card_pos.mpr hsne
    let n := sf.card - 1
    have hcard_eq : sf.card = n + 1 := by omega
    let e : Fin (n + 1) ≃ sf := (Fintype.equivFinOfCardEq (by rw [Fintype.card_coe, hcard_eq])).symm
    let pts : Fin (n + 1) → E := fun i => (e i).val
    have hpts_K : ∀ i, pts i ∈ K := fun i => hsfK _ (e i).property
    have hpts_cov : ∀ y ∈ K, ∃ i : Fin (n + 1), ‖y - pts i‖ < ε := by
      intro y hy
      obtain ⟨a, ha, hya⟩ := Set.mem_iUnion₂.mp (hsf_cov hy)
      refine ⟨e.symm ⟨a, ha⟩, ?_⟩
      have hdist : dist y a < ε := Metric.mem_ball.mp hya
      rw [dist_eq_norm] at hdist
      simpa [pts] using hdist
    let Φ : (Fin (n + 1) → ℝ) → E := fun t => ∑ i, t i • pts i
    have hΦ_maps : Set.MapsTo Φ (stdSimplex n) K := fun t ht =>
      hK_convex.sum_mem (fun i _ => ht.1 i) ht.2 (fun i _ => hpts_K i)
    have hΦ_cont : Continuous Φ :=
      continuous_finsetSum _ fun i _ => (continuous_apply i).smul continuous_const
    let w : Fin (n + 1) → E → ℝ := fun i y => max 0 (ε - ‖y - pts i‖)
    let W : E → ℝ := fun y => ∑ j, w j y
    have hw_nonneg : ∀ i y, 0 ≤ w i y := fun i y => le_max_left _ _
    have hW_pos : ∀ y ∈ K, 0 < W y := by
      intro y hy
      obtain ⟨i0, hi0⟩ := hpts_cov y hy
      have hwi0 : 0 < w i0 y := lt_max_of_lt_right (by linarith)
      exact lt_of_lt_of_le hwi0 (Finset.single_le_sum (fun j _ => hw_nonneg j y) (Finset.mem_univ i0))
    have hw_cont : ∀ i, Continuous (w i) := fun i =>
      continuous_const.max (continuous_const.sub (continuous_id.sub continuous_const).norm)
    have hW_cont : Continuous W := continuous_finsetSum _ fun i _ => hw_cont i
    let F : (Fin (n + 1) → ℝ) → (Fin (n + 1) → ℝ) :=
      fun t i => w i (T (Φ t)) / W (T (Φ t))
    have hF_maps : Set.MapsTo F (stdSimplex n) (stdSimplex n) := by
      intro t ht
      have hTy : T (Φ t) ∈ K := hT_maps (hΦ_maps ht)
      have hWp : 0 < W (T (Φ t)) := hW_pos _ hTy
      refine ⟨fun i => div_nonneg (hw_nonneg i _) hWp.le, ?_⟩
      rw [← Finset.sum_div]
      exact div_self hWp.ne'
    have hF_cont : ContinuousOn F (stdSimplex n) := by
      rw [continuousOn_pi]
      intro i
      have hTΦ : ContinuousOn (fun t => T (Φ t)) (stdSimplex n) :=
        hT_cont.comp hΦ_cont.continuousOn hΦ_maps
      exact ((hw_cont i).comp_continuousOn hTΦ).div
        (hW_cont.comp_continuousOn hTΦ)
        (fun t ht => (hW_pos _ (hT_maps (hΦ_maps ht))).ne')
    obtain ⟨tstar, htstar, hfix⟩ := brouwer_simplex n F hF_cont hF_maps
    let y := Φ tstar
    have hyK : y ∈ K := hΦ_maps htstar
    have hTyK : T y ∈ K := hT_maps hyK
    have hWp : 0 < W (T y) := hW_pos _ hTyK
    have hts : ∀ i, tstar i = w i (T y) / W (T y) := fun i => (congrFun hfix i).symm
    have hdiff : y - T y = ∑ i, (w i (T y) / W (T y)) • (pts i - T y) := by
      have h1 : T y = ∑ i, (w i (T y) / W (T y)) • T y := by
        rw [← Finset.sum_smul, ← Finset.sum_div, div_self hWp.ne', one_smul]
      calc y - T y = (∑ i, (w i (T y) / W (T y)) • pts i) - ∑ i, (w i (T y) / W (T y)) • T y := by
              rw [← h1]; congr 1; exact Finset.sum_congr rfl fun i _ => by rw [hts i]
        _ = ∑ i, ((w i (T y) / W (T y)) • pts i - (w i (T y) / W (T y)) • T y) := by
              rw [Finset.sum_sub_distrib]
        _ = ∑ i, (w i (T y) / W (T y)) • (pts i - T y) := by
              refine Finset.sum_congr rfl fun i _ => (smul_sub _ _ _).symm
    have hnorm : ‖y - T y‖ ≤ ε := by
      rw [hdiff]
      calc ‖∑ i, (w i (T y) / W (T y)) • (pts i - T y)‖
          ≤ ∑ i, ‖(w i (T y) / W (T y)) • (pts i - T y)‖ := norm_sum_le _ _
        _ = ∑ i, (w i (T y) / W (T y)) * ‖pts i - T y‖ := by
            refine Finset.sum_congr rfl fun i _ => ?_
            rw [norm_smul, Real.norm_of_nonneg (div_nonneg (hw_nonneg i _) hWp.le)]
        _ ≤ ∑ i, (w i (T y) / W (T y)) * ε := by
            refine Finset.sum_le_sum fun i _ => ?_
            by_cases hwi : w i (T y) = 0
            · simp [hwi]
            · have hpos : 0 < w i (T y) := lt_of_le_of_ne (hw_nonneg i _) (Ne.symm hwi)
              have hlt : 0 < ε - ‖T y - pts i‖ := by
                dsimp [w] at hpos
                rcases max_choice 0 (ε - ‖T y - pts i‖) with h | h <;> linarith
              have hle : ‖pts i - T y‖ ≤ ε := by rw [norm_sub_rev]; linarith
              exact mul_le_mul_of_nonneg_left hle (div_nonneg (hw_nonneg i _) hWp.le)
        _ = ε := by
            rw [← Finset.sum_mul, ← Finset.sum_div, div_self hWp.ne', one_mul]
    exact ⟨y, hyK, hnorm⟩
  have hseq : ∀ m : ℕ, ∃ y ∈ K, ‖y - T y‖ ≤ 1 / ((m + 1 : ℕ) : ℝ) :=
    fun m => happrox _ (by positivity)
  choose y hyK hynorm using hseq
  obtain ⟨x, hxK, φ, hφ_mono, hφ_lim⟩ := hK_compact.tendsto_subseq hyK
  have hT_lim : Filter.Tendsto (fun k => T (y (φ k))) Filter.atTop (nhds (T x)) :=
    Filter.Tendsto.comp (hT_cont x hxK)
      (tendsto_nhdsWithin_of_tendsto_nhds_of_eventually_within _
        hφ_lim (Filter.Eventually.of_forall fun k => hyK (φ k)))
  have hsub_lim : Filter.Tendsto (fun k => y (φ k) - T (y (φ k))) Filter.atTop (nhds (x - T x)) :=
    hφ_lim.sub hT_lim
  have hnorm_lim : Filter.Tendsto (fun k => ‖y (φ k) - T (y (φ k))‖) Filter.atTop (nhds 0) := by
    refine squeeze_zero (fun k => norm_nonneg _) (fun k => hynorm (φ k)) ?_
    have hinv : Filter.Tendsto (fun k : ℕ => (1 : ℝ) / ((k + 1 : ℕ) : ℝ))
        Filter.atTop (nhds 0) := by
      simpa [one_div] using tendsto_one_div_add_atTop_nhds_zero_nat (𝕜 := ℝ)
    exact hinv.comp hφ_mono.tendsto_atTop
  have hnorm_eq : ‖x - T x‖ = 0 := tendsto_nhds_unique hsub_lim.norm hnorm_lim
  exact ⟨x, hxK, (sub_eq_zero.mp (norm_eq_zero.mp hnorm_eq)).symm⟩

end SchauderFP

namespace VlasovDisk

/-! ### Section 1: 2D Plane & Polar Coordinate Utilities -/

noncomputable def planeMeasEquiv : Plane ≃ᵐ (ℝ × ℝ) :=
  (MeasurableEquiv.toLp 2 (Fin 2 → ℝ)).symm.trans (MeasurableEquiv.finTwoArrow)

lemma volume_preserving_planeMeasEquiv : MeasurePreserving planeMeasEquiv volume volume :=
  (volume_preserving_finTwoArrow ℝ).comp
    (EuclideanSpace.volume_preserving_symm_measurableEquiv_toLp (Fin 2))

lemma volume_preserving_planeMeasEquiv_symm : MeasurePreserving planeMeasEquiv.symm volume volume :=
  volume_preserving_planeMeasEquiv.symm

lemma planeMeasEquiv_apply (x : Plane) : planeMeasEquiv x = (x 0, x 1) := rfl

lemma planeMeasEquiv_symm_apply_zero (p : ℝ × ℝ) : (planeMeasEquiv.symm p) 0 = p.1 := rfl

lemma planeMeasEquiv_symm_apply_one (p : ℝ × ℝ) : (planeMeasEquiv.symm p) 1 = p.2 := rfl

lemma norm_sq_plane (x : Plane) : ‖x‖ ^ 2 = x 0 ^ 2 + x 1 ^ 2 := by
  rw [EuclideanSpace.norm_eq]
  have hnn : 0 ≤ ∑ i : Fin 2, ‖x i‖ ^ 2 := Finset.sum_nonneg fun _ _ => sq_nonneg _
  rw [Real.sq_sqrt hnn, Fin.sum_univ_two]
  simp [Real.norm_eq_abs, sq_abs]

lemma norm_plane_eq_sqrt (x : Plane) : ‖x‖ = Real.sqrt (x 0 ^ 2 + x 1 ^ 2) := by
  rw [← norm_sq_plane, Real.sqrt_sq (norm_nonneg x)]

lemma norm_planeMeasEquiv_symm (a b : ℝ) :
    ‖planeMeasEquiv.symm (a, b)‖ = Real.sqrt (a ^ 2 + b ^ 2) := by
  rw [norm_plane_eq_sqrt]; rfl

noncomputable def polarPlane (r θ : ℝ) : Plane :=
  planeMeasEquiv.symm (r * Real.cos θ, r * Real.sin θ)

lemma polarPlane_zero (r θ : ℝ) : polarPlane r θ 0 = r * Real.cos θ := rfl

lemma polarPlane_one (r θ : ℝ) : polarPlane r θ 1 = r * Real.sin θ := rfl

lemma measurable_polarPlane : Measurable (fun p : ℝ × ℝ => polarPlane p.1 p.2) :=
  planeMeasEquiv.symm.measurable.comp
    ((measurable_fst.mul (Real.continuous_cos.measurable.comp measurable_snd)).prodMk
      (measurable_fst.mul (Real.continuous_sin.measurable.comp measurable_snd)))

lemma norm_polarPlane {r : ℝ} (hr : 0 ≤ r) (θ : ℝ) : ‖polarPlane r θ‖ = r := by
  rw [norm_plane_eq_sqrt, polarPlane_zero, polarPlane_one]
  have : (r * Real.cos θ) ^ 2 + (r * Real.sin θ) ^ 2 = r ^ 2 := by
    calc (r * Real.cos θ) ^ 2 + (r * Real.sin θ) ^ 2
        = r ^ 2 * (Real.cos θ ^ 2 + Real.sin θ ^ 2) := by ring
      _ = r ^ 2 * 1 := by rw [Real.cos_sq_add_sin_sq]
      _ = r ^ 2 := mul_one _
  rw [this, Real.sqrt_sq hr]

lemma polarPlane_apply_zero (r : ℝ) : polarPlane r 0 = planeMeasEquiv.symm (r, 0) := by
  ext i; fin_cases i <;>
    simp [polarPlane, planeMeasEquiv_symm_apply_zero, planeMeasEquiv_symm_apply_one]

lemma norm_sub_polarPlane_zero {r s : ℝ} (θ : ℝ) :
    ‖polarPlane r 0 - polarPlane s θ‖ =
      Real.sqrt (r ^ 2 + s ^ 2 - 2 * r * s * Real.cos θ) := by
  rw [norm_plane_eq_sqrt]
  congr 1
  simp only [PiLp.sub_apply, polarPlane_zero, polarPlane_one, Real.cos_zero, Real.sin_zero,
    mul_one, mul_zero, zero_sub, neg_sq]
  calc (r - s * Real.cos θ) ^ 2 + (s * Real.sin θ) ^ 2
      = r ^ 2 - 2 * r * s * Real.cos θ + s ^ 2 * (Real.cos θ ^ 2 + Real.sin θ ^ 2) := by ring
    _ = r ^ 2 - 2 * r * s * Real.cos θ + s ^ 2 * 1 := by rw [Real.cos_sq_add_sin_sq]
    _ = r ^ 2 + s ^ 2 - 2 * r * s * Real.cos θ := by ring

lemma integral_plane_polar (f : Plane → ℝ) :
    ∫ x : Plane, f x =
      ∫ p in Set.Ioi (0 : ℝ) ×ˢ Set.Ioo (-Real.pi) Real.pi, p.1 * f (polarPlane p.1 p.2) := by
  rw [← volume_preserving_planeMeasEquiv_symm.integral_comp planeMeasEquiv.symm.measurableEmbedding]
  rw [← integral_comp_polarCoord_symm]
  rfl

lemma lintegral_plane_polar (f : Plane → ENNReal) :
    ∫⁻ x : Plane, f x =
      ∫⁻ p in Set.Ioi (0 : ℝ) ×ˢ Set.Ioo (-Real.pi) Real.pi,
        ENNReal.ofReal p.1 * f (polarPlane p.1 p.2) := by
  rw [← volume_preserving_planeMeasEquiv_symm.lintegral_comp_emb
    planeMeasEquiv.symm.measurableEmbedding]
  rw [← lintegral_comp_polarCoord_symm]
  rfl

lemma integrable_plane_iff_polar {f : Plane → ℝ} (hf : Measurable f) :
    Integrable f volume ↔
      IntegrableOn (fun p : ℝ × ℝ => p.1 * f (polarPlane p.1 p.2))
        (Set.Ioi (0 : ℝ) ×ˢ Set.Ioo (-Real.pi) Real.pi) volume := by
  have hmeas_pol : Measurable (fun p : ℝ × ℝ => p.1 * f (polarPlane p.1 p.2)) :=
    measurable_fst.mul (hf.comp measurable_polarPlane)
  have hfin : (∫⁻ x : Plane, ‖f x‖ₑ) =
      ∫⁻ p in Set.Ioi (0 : ℝ) ×ˢ Set.Ioo (-Real.pi) Real.pi,
        ‖p.1 * f (polarPlane p.1 p.2)‖ₑ := by
    rw [lintegral_plane_polar]
    refine setLIntegral_congr_fun (measurableSet_Ioi.prod measurableSet_Ioo) ?_
    rintro ⟨r, θ⟩ ⟨hr, _⟩
    dsimp only
    rw [enorm_mul, Real.enorm_eq_ofReal (le_of_lt hr)]
  constructor
  · intro h
    refine ⟨hmeas_pol.aestronglyMeasurable, ?_⟩
    change (∫⁻ p in Set.Ioi (0 : ℝ) ×ˢ Set.Ioo (-Real.pi) Real.pi,
        ‖p.1 * f (polarPlane p.1 p.2)‖ₑ) < ⊤
    rw [← hfin]
    exact h.hasFiniteIntegral
  · intro h
    refine ⟨hf.aestronglyMeasurable, ?_⟩
    change (∫⁻ x : Plane, ‖f x‖ₑ) < ⊤
    rw [hfin]
    exact h.hasFiniteIntegral

lemma volume_restrict_prod (s t : Set ℝ) :
    (volume : Measure (ℝ × ℝ)).restrict (s ×ˢ t) =
      (volume.restrict s).prod (volume.restrict t) := by
  rw [Measure.volume_eq_prod, ← Measure.prod_restrict]

lemma lintegral_plane_polar_radial (g : ℝ → ENNReal) (hg : Measurable g) :
    ∫⁻ x : Plane, g ‖x‖ =
      ENNReal.ofReal (2 * Real.pi) * ∫⁻ r in Set.Ioi (0 : ℝ), ENNReal.ofReal r * g r := by
  rw [lintegral_plane_polar]
  have hcongr : ∀ p ∈ Set.Ioi (0 : ℝ) ×ˢ Set.Ioo (-Real.pi) Real.pi,
      ENNReal.ofReal p.1 * g ‖polarPlane p.1 p.2‖ = ENNReal.ofReal p.1 * g p.1 := by
    rintro ⟨r, θ⟩ ⟨hr, _⟩
    rw [norm_polarPlane (le_of_lt hr)]
  rw [setLIntegral_congr_fun (measurableSet_Ioi.prod measurableSet_Ioo) hcongr]
  rw [volume_restrict_prod, lintegral_prod]
  · simp_rw [lintegral_const, Measure.restrict_apply_univ, Real.volume_Ioo]
    have h2pi : Real.pi - -Real.pi = 2 * Real.pi := by ring
    rw [h2pi, lintegral_mul_const _ (by fun_prop), mul_comm]
  · exact ((ENNReal.measurable_ofReal.comp measurable_fst).mul
      (hg.comp measurable_fst)).aemeasurable

lemma integrableOn_inv_norm_closedBall (R : ℝ) (hR : 0 ≤ R) :
    IntegrableOn (fun z : Plane => 1 / ‖z‖) (Metric.closedBall (0 : Plane) R) volume := by
  rw [← integrable_indicator_iff measurableSet_closedBall]
  have hmeas : Measurable ((Metric.closedBall (0 : Plane) R).indicator (fun z => 1 / ‖z‖)) :=
    (measurable_const.div continuous_norm.measurable).indicator measurableSet_closedBall
  refine ⟨hmeas.aestronglyMeasurable, ?_⟩
  change (∫⁻ z : Plane, ‖(Metric.closedBall (0 : Plane) R).indicator (fun z => 1 / ‖z‖) z‖ₑ) < ⊤
  let g : ℝ → ENNReal := fun r => if r ≤ R then ENNReal.ofReal (1 / r) else 0
  have hrad : (fun z : Plane =>
      ‖(Metric.closedBall (0 : Plane) R).indicator (fun z => 1 / ‖z‖) z‖ₑ) =
      fun z => g ‖z‖ := by
    funext z
    dsimp [g]
    by_cases hz : z ∈ Metric.closedBall (0 : Plane) R
    · have hle : ‖z‖ ≤ R := by simpa [Metric.mem_closedBall, dist_zero_right] using hz
      rw [Set.indicator_of_mem hz, if_pos hle, Real.enorm_eq_ofReal (by positivity)]
    · have hgt : ¬ ‖z‖ ≤ R := by simpa [Metric.mem_closedBall, dist_zero_right] using hz
      rw [Set.indicator_of_notMem hz, if_neg hgt, enorm_zero]
  rw [hrad, lintegral_plane_polar_radial g]
  · have hcongr : ∀ r ∈ Set.Ioi (0 : ℝ),
        ENNReal.ofReal r * g r =
          (Set.Ioc (0 : ℝ) R).indicator (fun _ => (1 : ENNReal)) r := by
      intro r hr
      have hrp : 0 < r := hr
      dsimp [g]
      by_cases hle : r ≤ R
      · rw [if_pos hle, Set.indicator_of_mem (show r ∈ Set.Ioc 0 R from ⟨hrp, hle⟩),
          ← ENNReal.ofReal_mul hrp.le, mul_one_div_cancel hrp.ne', ENNReal.ofReal_one]
      · rw [if_neg hle, mul_zero, Set.indicator_of_notMem (fun h => hle h.2)]
    rw [setLIntegral_congr_fun measurableSet_Ioi hcongr,
      lintegral_indicator measurableSet_Ioc, Measure.restrict_restrict measurableSet_Ioc,
      Set.inter_eq_left.mpr Set.Ioc_subset_Ioi_self, setLIntegral_const, one_mul, Real.volume_Ioc]
    exact ENNReal.mul_lt_top ENNReal.ofReal_lt_top ENNReal.ofReal_lt_top
  · exact Measurable.ite measurableSet_Iic
      (ENNReal.measurable_ofReal.comp (measurable_const.div measurable_id)) measurable_const

lemma integral_inv_norm_closedBall (R : ℝ) (hR : 0 ≤ R) :
    ∫ z in Metric.closedBall (0 : Plane) R, 1 / ‖z‖ = 2 * Real.pi * R := by
  rw [← integral_indicator measurableSet_closedBall, integral_plane_polar]
  have hcongr : ∀ p ∈ Set.Ioi (0 : ℝ) ×ˢ Set.Ioo (-Real.pi) Real.pi,
      p.1 * (Metric.closedBall (0 : Plane) R).indicator (fun z => 1 / ‖z‖) (polarPlane p.1 p.2) =
        (Set.Ioc (0 : ℝ) R).indicator (fun _ => (1 : ℝ)) p.1 := by
    rintro ⟨r, θ⟩ ⟨hr, _⟩
    have hrp : 0 < r := hr
    by_cases hle : r ≤ R
    · have hmem : polarPlane r θ ∈ Metric.closedBall (0 : Plane) R := by
        simp [Metric.mem_closedBall, dist_zero_right, norm_polarPlane hrp.le, hle]
      rw [Set.indicator_of_mem hmem, Set.indicator_of_mem (show r ∈ Set.Ioc 0 R from ⟨hrp, hle⟩),
        norm_polarPlane hrp.le, mul_one_div_cancel hrp.ne']
    · have hnot : polarPlane r θ ∉ Metric.closedBall (0 : Plane) R := by
        simp [Metric.mem_closedBall, dist_zero_right, norm_polarPlane hrp.le, hle]
      rw [Set.indicator_of_notMem hnot, Set.indicator_of_notMem (fun h => hle h.2), mul_zero]
  rw [setIntegral_congr_fun (measurableSet_Ioi.prod measurableSet_Ioo) hcongr]
  have hprod : ∫ p in Set.Ioi (0 : ℝ) ×ˢ Set.Ioo (-Real.pi) Real.pi,
      (Set.Ioc (0 : ℝ) R).indicator (fun _ => (1 : ℝ)) p.1 * (1 : ℝ) =
      (∫ r in Set.Ioi (0 : ℝ), (Set.Ioc (0 : ℝ) R).indicator (fun _ => (1 : ℝ)) r) *
        (∫ _ in Set.Ioo (-Real.pi) Real.pi, (1 : ℝ)) := by
    rw [volume_restrict_prod]
    exact integral_prod_mul (f := (Set.Ioc (0 : ℝ) R).indicator (fun _ => (1 : ℝ)))
      (g := fun _ => (1 : ℝ))
  simp only [mul_one] at hprod
  rw [hprod]
  rw [integral_indicator measurableSet_Ioc, Measure.restrict_restrict measurableSet_Ioc,
    Set.inter_eq_left.mpr Set.Ioc_subset_Ioi_self]
  simp only [setIntegral_const, smul_eq_mul, mul_one, Measure.real_def, Real.volume_Ioc,
    Real.volume_Ioo, sub_zero, ENNReal.toReal_ofReal hR,
    ENNReal.toReal_ofReal (by linarith [Real.pi_pos] : 0 ≤ Real.pi - -Real.pi)]
  ring

lemma integrableOn_inv_norm_rpow_closedBall (R : ℝ) (hR : 0 ≤ R) :
    IntegrableOn (fun z : Plane => 1 / ‖z‖ ^ (3 / 2 : ℝ)) (Metric.closedBall (0 : Plane) R) volume := by
  rw [← integrable_indicator_iff measurableSet_closedBall]
  have hmeas : Measurable ((Metric.closedBall (0 : Plane) R).indicator
      (fun z => 1 / ‖z‖ ^ (3 / 2 : ℝ))) :=
    (measurable_const.div (continuous_norm.measurable.pow_const _)).indicator measurableSet_closedBall
  refine ⟨hmeas.aestronglyMeasurable, ?_⟩
  change (∫⁻ z : Plane, ‖(Metric.closedBall (0 : Plane) R).indicator
      (fun z => 1 / ‖z‖ ^ (3 / 2 : ℝ)) z‖ₑ) < ⊤
  let g : ℝ → ENNReal := fun r => if r ≤ R then ENNReal.ofReal (1 / r ^ (3 / 2 : ℝ)) else 0
  have hrad : (fun z : Plane =>
      ‖(Metric.closedBall (0 : Plane) R).indicator (fun z => 1 / ‖z‖ ^ (3 / 2 : ℝ)) z‖ₑ) =
      fun z => g ‖z‖ := by
    funext z
    dsimp [g]
    by_cases hz : z ∈ Metric.closedBall (0 : Plane) R
    · have hle : ‖z‖ ≤ R := by simpa [Metric.mem_closedBall, dist_zero_right] using hz
      rw [Set.indicator_of_mem hz, if_pos hle, Real.enorm_eq_ofReal (by positivity)]
    · have hgt : ¬ ‖z‖ ≤ R := by simpa [Metric.mem_closedBall, dist_zero_right] using hz
      rw [Set.indicator_of_notMem hz, if_neg hgt, enorm_zero]
  rw [hrad, lintegral_plane_polar_radial g]
  · have hcongr : ∀ r ∈ Set.Ioi (0 : ℝ),
        ENNReal.ofReal r * g r =
          (Set.Ioc (0 : ℝ) R).indicator (fun r => ENNReal.ofReal (r ^ (-(1 / 2 : ℝ)))) r := by
      intro r hr
      have hrp : 0 < r := hr
      dsimp [g]
      by_cases hle : r ≤ R
      · rw [if_pos hle, Set.indicator_of_mem (show r ∈ Set.Ioc 0 R from ⟨hrp, hle⟩),
          ← ENNReal.ofReal_mul hrp.le]
        congr 1
        calc r * (1 / r ^ (3 / 2 : ℝ))
            = r ^ (1 : ℝ) / r ^ (3 / 2 : ℝ) := by rw [Real.rpow_one, mul_one_div]
          _ = r ^ ((1 : ℝ) - 3 / 2) := (Real.rpow_sub hrp _ _).symm
          _ = r ^ (-(1 / 2 : ℝ)) := by norm_num
      · rw [if_neg hle, mul_zero, Set.indicator_of_notMem (fun h => hle h.2)]
    rw [setLIntegral_congr_fun measurableSet_Ioi hcongr,
      lintegral_indicator measurableSet_Ioc, Measure.restrict_restrict measurableSet_Ioc,
      Set.inter_eq_left.mpr Set.Ioc_subset_Ioi_self]
    have hint : IntegrableOn (fun r : ℝ => r ^ (-(1 / 2 : ℝ))) (Set.Ioc 0 R) volume :=
      (intervalIntegral.intervalIntegrable_rpow' (a := 0) (b := R) (r := -(1 / 2 : ℝ)) (by norm_num)).1
    have hfin : (∫⁻ r in Set.Ioc (0 : ℝ) R, ENNReal.ofReal (r ^ (-(1 / 2 : ℝ)))) < ⊤ := by
      have hcongr2 : ∀ r ∈ Set.Ioc (0 : ℝ) R,
          ENNReal.ofReal (r ^ (-(1 / 2 : ℝ))) = ‖r ^ (-(1 / 2 : ℝ))‖ₑ := by
        intro r hr
        rw [Real.enorm_eq_ofReal (Real.rpow_nonneg hr.1.le _)]
      rw [setLIntegral_congr_fun measurableSet_Ioc hcongr2]
      exact hint.hasFiniteIntegral
    exact ENNReal.mul_lt_top ENNReal.ofReal_lt_top hfin
  · exact Measurable.ite measurableSet_Iic
      (ENNReal.measurable_ofReal.comp (measurable_const.div (measurable_id.pow_const _)))
      measurable_const

lemma integral_inv_norm_rpow_closedBall (R : ℝ) (hR : 0 ≤ R) :
    ∫ z in Metric.closedBall (0 : Plane) R, 1 / ‖z‖ ^ (3 / 2 : ℝ) =
      4 * Real.pi * Real.sqrt R := by
  rw [← integral_indicator measurableSet_closedBall, integral_plane_polar]
  have hcongr : ∀ p ∈ Set.Ioi (0 : ℝ) ×ˢ Set.Ioo (-Real.pi) Real.pi,
      p.1 * (Metric.closedBall (0 : Plane) R).indicator
          (fun z => 1 / ‖z‖ ^ (3 / 2 : ℝ)) (polarPlane p.1 p.2) =
        (Set.Ioc (0 : ℝ) R).indicator (fun r => r ^ (-(1 / 2 : ℝ))) p.1 := by
    rintro ⟨r, θ⟩ ⟨hr, _⟩
    have hrp : 0 < r := hr
    by_cases hle : r ≤ R
    · have hmem : polarPlane r θ ∈ Metric.closedBall (0 : Plane) R := by
        simp [Metric.mem_closedBall, dist_zero_right, norm_polarPlane hrp.le, hle]
      rw [Set.indicator_of_mem hmem, Set.indicator_of_mem (show r ∈ Set.Ioc 0 R from ⟨hrp, hle⟩),
        norm_polarPlane hrp.le]
      calc r * (1 / r ^ (3 / 2 : ℝ))
          = r ^ (1 : ℝ) / r ^ (3 / 2 : ℝ) := by rw [Real.rpow_one, mul_one_div]
        _ = r ^ ((1 : ℝ) - 3 / 2) := (Real.rpow_sub hrp _ _).symm
        _ = r ^ (-(1 / 2 : ℝ)) := by norm_num
    · have hnot : polarPlane r θ ∉ Metric.closedBall (0 : Plane) R := by
        simp [Metric.mem_closedBall, dist_zero_right, norm_polarPlane hrp.le, hle]
      rw [Set.indicator_of_notMem hnot, Set.indicator_of_notMem (fun h => hle h.2), mul_zero]
  rw [setIntegral_congr_fun (measurableSet_Ioi.prod measurableSet_Ioo) hcongr]
  have hprod : ∫ p in Set.Ioi (0 : ℝ) ×ˢ Set.Ioo (-Real.pi) Real.pi,
      (Set.Ioc (0 : ℝ) R).indicator (fun r => r ^ (-(1 / 2 : ℝ))) p.1 * (1 : ℝ) =
      (∫ r in Set.Ioi (0 : ℝ), (Set.Ioc (0 : ℝ) R).indicator (fun r => r ^ (-(1 / 2 : ℝ))) r) *
        (∫ _ in Set.Ioo (-Real.pi) Real.pi, (1 : ℝ)) := by
    rw [volume_restrict_prod]
    exact integral_prod_mul (f := (Set.Ioc (0 : ℝ) R).indicator (fun r => r ^ (-(1 / 2 : ℝ))))
      (g := fun _ => (1 : ℝ))
  simp only [mul_one] at hprod
  rw [hprod, integral_indicator measurableSet_Ioc, Measure.restrict_restrict measurableSet_Ioc,
    Set.inter_eq_left.mpr Set.Ioc_subset_Ioi_self, ← intervalIntegral.integral_of_le hR]
  rw [integral_rpow (Or.inl (by norm_num : (-1 : ℝ) < -(1 / 2 : ℝ)))]
  have hpow : -(1 / 2 : ℝ) + 1 = 1 / 2 := by norm_num
  rw [hpow, Real.zero_rpow (by norm_num : (1 / 2 : ℝ) ≠ 0), sub_zero, ← Real.sqrt_eq_rpow]
  simp only [setIntegral_const, smul_eq_mul, mul_one, Measure.real_def, Real.volume_Ioo,
    ENNReal.toReal_ofReal (by linarith [Real.pi_pos] : 0 ≤ Real.pi - -Real.pi)]
  ring

lemma integral_plane_radial_of_supp (g : ℝ → ℝ) (R : ℝ) (hR : 0 ≤ R)
    (hsupp : ∀ r, R < r → g r = 0) :
    ∫ x : Plane, g ‖x‖ = 2 * Real.pi * ∫ r in (0 : ℝ)..R, r * g r := by
  rw [integral_plane_polar]
  have hcongr : ∀ p ∈ Set.Ioi (0 : ℝ) ×ˢ Set.Ioo (-Real.pi) Real.pi,
      p.1 * g ‖polarPlane p.1 p.2‖ =
        (Set.Ioc (0 : ℝ) R).indicator (fun r => r * g r) p.1 * (1 : ℝ) := by
    rintro ⟨r, θ⟩ ⟨hr, _⟩
    rw [norm_polarPlane (le_of_lt hr), mul_one]
    by_cases hle : r ≤ R
    · rw [Set.indicator_of_mem (show r ∈ Set.Ioc 0 R from ⟨hr, hle⟩)]
    · rw [Set.indicator_of_notMem (fun h => hle h.2), hsupp r (not_le.mp hle), mul_zero]
  rw [setIntegral_congr_fun (measurableSet_Ioi.prod measurableSet_Ioo) hcongr]
  rw [volume_restrict_prod,
    integral_prod_mul (f := (Set.Ioc (0 : ℝ) R).indicator (fun r => r * g r)) (g := fun _ => (1 : ℝ))]
  rw [integral_indicator measurableSet_Ioc, Measure.restrict_restrict measurableSet_Ioc,
    Set.inter_eq_left.mpr Set.Ioc_subset_Ioi_self, ← intervalIntegral.integral_of_le hR]
  simp only [setIntegral_const, smul_eq_mul, mul_one, Measure.real_def, Real.volume_Ioo,
    ENNReal.toReal_ofReal (by linarith [Real.pi_pos] : 0 ≤ Real.pi - -Real.pi)]
  ring

lemma integral_inv_norm_sub_boundary_closedBall {R : ℝ} (hR : 0 < R) :
    ∫ y in Metric.closedBall (0 : Plane) R, 1 / ‖polarPlane R 0 - y‖ = 4 * R := by
  let x0 := polarPlane R 0
  rw [← integral_indicator measurableSet_closedBall]
  -- Translate y ↦ x0 - z
  have htrans : ∫ y : Plane, (Metric.closedBall (0 : Plane) R).indicator
        (fun y => 1 / ‖x0 - y‖) y =
      ∫ z : Plane, (Metric.closedBall (0 : Plane) R).indicator
        (fun y => 1 / ‖x0 - y‖) (x0 - z) := by
    exact (integral_sub_left_eq_self _ volume x0).symm
  rw [htrans]
  have hsimp : (fun z : Plane => (Metric.closedBall (0 : Plane) R).indicator
        (fun y => 1 / ‖x0 - y‖) (x0 - z)) =
      fun z => if ‖x0 - z‖ ≤ R then 1 / ‖z‖ else 0 := by
    funext z
    by_cases hz : ‖x0 - z‖ ≤ R
    · have hmem : x0 - z ∈ Metric.closedBall (0 : Plane) R := by
        simpa [Metric.mem_closedBall, dist_zero_right] using hz
      rw [Set.indicator_of_mem hmem, if_pos hz, sub_sub_cancel]
    · have hnot : x0 - z ∉ Metric.closedBall (0 : Plane) R := by
        simpa [Metric.mem_closedBall, dist_zero_right] using hz
      rw [Set.indicator_of_notMem hnot, if_neg hz]
  rw [hsimp, integral_plane_polar]
  have hcongr : ∀ p ∈ Set.Ioi (0 : ℝ) ×ˢ Set.Ioo (-Real.pi) Real.pi,
      p.1 * (if ‖x0 - polarPlane p.1 p.2‖ ≤ R then 1 / ‖polarPlane p.1 p.2‖ else 0) =
        if p.1 ≤ 2 * R * Real.cos p.2 then 1 else 0 := by
    rintro ⟨r, θ⟩ ⟨hr, _⟩
    have hrp : 0 < r := hr
    have hcond : ‖x0 - polarPlane r θ‖ ≤ R ↔ r ≤ 2 * R * Real.cos θ := by
      dsimp [x0]
      rw [norm_sub_polarPlane_zero]
      have hnn : 0 ≤ R ^ 2 + r ^ 2 - 2 * R * r * Real.cos θ := by
        have h1 : 2 * R * r * Real.cos θ ≤ 2 * R * r := by
          have := mul_le_mul_of_nonneg_left (Real.cos_le_one θ) (by positivity : 0 ≤ 2 * R * r)
          linarith
        nlinarith [sq_nonneg (r - R)]
      have hsq : Real.sqrt (R ^ 2 + r ^ 2 - 2 * R * r * Real.cos θ) ≤ R ↔
          R ^ 2 + r ^ 2 - 2 * R * r * Real.cos θ ≤ R ^ 2 := by
        constructor
        · intro h
          have := Real.sq_sqrt hnn
          nlinarith [Real.sqrt_nonneg (R ^ 2 + r ^ 2 - 2 * R * r * Real.cos θ)]
        · intro h
          calc Real.sqrt (R ^ 2 + r ^ 2 - 2 * R * r * Real.cos θ)
              ≤ Real.sqrt (R ^ 2) := Real.sqrt_le_sqrt h
            _ = R := Real.sqrt_sq hR.le
      rw [hsq]
      constructor <;> intro h <;> nlinarith
    rw [norm_polarPlane hrp.le]
    by_cases h : r ≤ 2 * R * Real.cos θ
    · rw [if_pos (hcond.mpr h), if_pos h, mul_one_div_cancel hrp.ne']
    · rw [if_neg (fun h' => h (hcond.mp h')), if_neg h, mul_zero]
  rw [setIntegral_congr_fun (measurableSet_Ioi.prod measurableSet_Ioo) hcongr]
  -- Swap to outer θ ∈ (-π, π), inner r ∈ (0, ∞) via `integral_prod_symm`
  have hint_prod : Integrable (fun p : ℝ × ℝ => if p.1 ≤ 2 * R * Real.cos p.2 then (1 : ℝ) else 0)
      (volume.restrict (Set.Ioi (0 : ℝ) ×ˢ Set.Ioo (-Real.pi) Real.pi)) := by
    have hmeas : Measurable (fun p : ℝ × ℝ => if p.1 ≤ 2 * R * Real.cos p.2 then (1 : ℝ) else 0) :=
      Measurable.ite (measurableSet_le measurable_fst
        (measurable_const.mul (Real.continuous_cos.measurable.comp measurable_snd)))
        measurable_const measurable_const
    have hdom : Integrable ((Set.Ioc (0 : ℝ) (2 * R) ×ˢ Set.Ioo (-Real.pi) Real.pi).indicator
        (fun _ : ℝ × ℝ => (1 : ℝ)))
        (volume.restrict (Set.Ioi (0 : ℝ) ×ˢ Set.Ioo (-Real.pi) Real.pi)) := by
      have hfin : volume (Set.Ioc (0 : ℝ) (2 * R) ×ˢ Set.Ioo (-Real.pi) Real.pi) < ⊤ := by
        rw [Measure.volume_eq_prod, Measure.prod_prod, Real.volume_Ioc, Real.volume_Ioo]
        exact ENNReal.mul_lt_top ENNReal.ofReal_lt_top ENNReal.ofReal_lt_top
      exact (integrableOn_const (hs := hfin.ne)).integrable_indicator
        (measurableSet_Ioc.prod measurableSet_Ioo) |>.restrict
    refine hdom.mono' hmeas.aestronglyMeasurable ?_
    filter_upwards [ae_restrict_mem (measurableSet_Ioi.prod measurableSet_Ioo)] with ⟨r, θ⟩ ⟨hr, hθ⟩
    by_cases h : r ≤ 2 * R * Real.cos θ
    · have hle2R : r ≤ 2 * R := by nlinarith [Real.cos_le_one θ]
      rw [if_pos h, Set.indicator_of_mem (show (r, θ) ∈ Set.Ioc 0 (2 * R) ×ˢ Set.Ioo (-Real.pi) Real.pi
        from ⟨⟨hr, hle2R⟩, hθ⟩)]
      norm_num
    · rw [if_neg h, norm_zero]
      exact Set.indicator_nonneg (fun _ _ => zero_le_one) _
  rw [volume_restrict_prod] at hint_prod ⊢
  rw [integral_prod_symm _ hint_prod]
  -- Evaluate inner integral over r ∈ Ioi 0
  have hinner : ∀ θ ∈ Set.Ioo (-Real.pi) Real.pi,
      (∫ r in Set.Ioi (0 : ℝ), if r ≤ 2 * R * Real.cos θ then (1 : ℝ) else 0) =
        max 0 (2 * R * Real.cos θ) := by
    intro θ _
    by_cases hc : 0 ≤ 2 * R * Real.cos θ
    · have heq : ∀ r ∈ Set.Ioi (0 : ℝ),
          (if r ≤ 2 * R * Real.cos θ then (1 : ℝ) else 0) =
            (Set.Ioc (0 : ℝ) (2 * R * Real.cos θ)).indicator (fun _ => (1 : ℝ)) r := by
        intro r hr
        by_cases h : r ≤ 2 * R * Real.cos θ
        · rw [if_pos h, Set.indicator_of_mem (show r ∈ Set.Ioc 0 (2 * R * Real.cos θ) from ⟨hr, h⟩)]
        · rw [if_neg h, Set.indicator_of_notMem (fun hm => h hm.2)]
      rw [setIntegral_congr_fun measurableSet_Ioi heq, integral_indicator measurableSet_Ioc,
        Measure.restrict_restrict measurableSet_Ioc, Set.inter_eq_left.mpr Set.Ioc_subset_Ioi_self]
      simp only [setIntegral_const, smul_eq_mul, mul_one, Measure.real_def, Real.volume_Ioc,
        sub_zero, ENNReal.toReal_ofReal hc, max_eq_right hc]
    · have hneg : 2 * R * Real.cos θ < 0 := not_le.mp hc
      have heq : ∀ r ∈ Set.Ioi (0 : ℝ),
          (if r ≤ 2 * R * Real.cos θ then (1 : ℝ) else 0) = 0 := by
        intro r hr
        rw [if_neg (by linarith [Set.mem_Ioi.mp hr])]
      rw [setIntegral_congr_fun measurableSet_Ioi heq, integral_zero, max_eq_left hneg.le]
  rw [setIntegral_congr_fun measurableSet_Ioo hinner]
  rw [← integral_Ioc_eq_integral_Ioo, ← intervalIntegral.integral_of_le (by linarith [Real.pi_pos])]
  -- Split [-π, π] at -π/2 and π/2
  have hpi : 0 < Real.pi := Real.pi_pos
  have hcont : Continuous (fun θ => max 0 (2 * R * Real.cos θ)) :=
    continuous_const.max (continuous_const.mul Real.continuous_cos)
  rw [← intervalIntegral.integral_add_adjacent_intervals
      (b := -(Real.pi / 2)) (hcont.intervalIntegrable _ _) (hcont.intervalIntegrable _ _)]
  rw [← intervalIntegral.integral_add_adjacent_intervals
      (a := -(Real.pi / 2)) (b := Real.pi / 2) (c := Real.pi)
      (hcont.intervalIntegrable _ _) (hcont.intervalIntegrable _ _)]
  have hleft : ∫ θ in (-Real.pi)..(-(Real.pi / 2)), max 0 (2 * R * Real.cos θ) = 0 := by
    have h0 : Set.EqOn (fun θ => max 0 (2 * R * Real.cos θ)) (fun _ => (0 : ℝ))
        (Set.uIcc (-Real.pi) (-(Real.pi / 2))) := by
      intro θ hθ
      rw [Set.uIcc_of_le (by linarith)] at hθ
      have hcos : Real.cos θ ≤ 0 := by
        rw [← Real.cos_neg]
        exact Real.cos_nonpos_of_pi_div_two_le_of_le (by linarith [hθ.2]) (by linarith [hθ.1])
      exact max_eq_left (by nlinarith)
    rw [intervalIntegral.integral_congr h0, intervalIntegral.integral_zero]
  have hright : ∫ θ in (Real.pi / 2)..Real.pi, max 0 (2 * R * Real.cos θ) = 0 := by
    have h0 : Set.EqOn (fun θ => max 0 (2 * R * Real.cos θ)) (fun _ => (0 : ℝ))
        (Set.uIcc (Real.pi / 2) Real.pi) := by
      intro θ hθ
      rw [Set.uIcc_of_le (by linarith)] at hθ
      have hcos : Real.cos θ ≤ 0 :=
        Real.cos_nonpos_of_pi_div_two_le_of_le hθ.1 (by linarith [hθ.2, Real.pi_pos])
      exact max_eq_left (by nlinarith)
    rw [intervalIntegral.integral_congr h0, intervalIntegral.integral_zero]
  have hmid : ∫ θ in (-(Real.pi / 2))..(Real.pi / 2), max 0 (2 * R * Real.cos θ) = 4 * R := by
    have heq : Set.EqOn (fun θ => max 0 (2 * R * Real.cos θ)) (fun θ => 2 * R * Real.cos θ)
        (Set.uIcc (-(Real.pi / 2)) (Real.pi / 2)) := by
      intro θ hθ
      rw [Set.uIcc_of_le (by linarith)] at hθ
      have hcos : 0 ≤ Real.cos θ := Real.cos_nonneg_of_mem_Icc hθ
      exact max_eq_right (by nlinarith)
    rw [intervalIntegral.integral_congr heq, intervalIntegral.integral_const_mul, integral_cos,
      Real.sin_pi_div_two, Real.sin_neg, Real.sin_pi_div_two]
    ring
  rw [hleft, hright, hmid]
  ring

lemma integral_inv_max_closedBall {r R : ℝ} (hr : 0 ≤ r) (hrR : r ≤ R) :
    ∫ y in Metric.closedBall (0 : Plane) R, 1 / max r ‖y‖ = Real.pi * (2 * R - r) := by
  rw [← integral_indicator measurableSet_closedBall]
  let g : ℝ → ℝ := fun s => if s ≤ R then 1 / max r s else 0
  have hrad : (Metric.closedBall (0 : Plane) R).indicator (fun y => 1 / max r ‖y‖) =
      fun y => g ‖y‖ := by
    funext y
    dsimp [g]
    by_cases hy : y ∈ Metric.closedBall (0 : Plane) R
    · have hle : ‖y‖ ≤ R := by simpa [Metric.mem_closedBall, dist_zero_right] using hy
      rw [Set.indicator_of_mem hy, if_pos hle]
    · have hgt : ¬ ‖y‖ ≤ R := by simpa [Metric.mem_closedBall, dist_zero_right] using hy
      rw [Set.indicator_of_notMem hy, if_neg hgt]
  rw [hrad, integral_plane_radial_of_supp g R (le_trans hr hrR) (fun s hs => if_neg (not_le.mpr hs))]
  have heq : Set.EqOn (fun s => s * g s) (fun s => s / max r s) (Set.uIcc 0 R) := by
    intro s hs
    rw [Set.uIcc_of_le (le_trans hr hrR)] at hs
    dsimp [g]
    rw [if_pos hs.2, mul_one_div]
  rw [intervalIntegral.integral_congr heq]
  have h1 : IntervalIntegrable (fun s => s / max r s) volume 0 r := by
    by_cases hr0 : r = 0
    · subst hr0; simp
    · have hrp : 0 < r := lt_of_le_of_ne hr (Ne.symm hr0)
      refine (ContinuousOn.intervalIntegrable ?_)
      rw [Set.uIcc_of_le hr]
      exact continuousOn_id.div (continuous_const.max continuous_id).continuousOn
        (fun s _ => (lt_of_lt_of_le hrp (le_max_left r s)).ne')
  have h2 : IntervalIntegrable (fun s => s / max r s) volume r R := by
    refine (intervalIntegrable_const (c := (1 : ℝ))).congr_ae ?_
    filter_upwards [ae_restrict_mem measurableSet_uIoc] with s hs
    rw [Set.uIoc_of_le hrR] at hs
    have hsp : 0 < s := lt_of_le_of_lt hr hs.1
    rw [max_eq_right hs.1.le, div_self hsp.ne']
  rw [← intervalIntegral.integral_add_adjacent_intervals h1 h2]
  have hint1 : ∫ s in (0 : ℝ)..r, s / max r s = r / 2 := by
    by_cases hr0 : r = 0
    · subst hr0; simp
    · have hrp : 0 < r := lt_of_le_of_ne hr (Ne.symm hr0)
      have heq1 : Set.EqOn (fun s => s / max r s) (fun s => s / r) (Set.uIcc 0 r) := by
        intro s hs
        rw [Set.uIcc_of_le hr] at hs
        dsimp only
        rw [max_eq_left hs.2]
      rw [intervalIntegral.integral_congr heq1, intervalIntegral.integral_div, integral_id]
      field_simp [hrp.ne']
      ring
  have hint2 : ∫ s in r..R, s / max r s = R - r := by
    have heq2 : ∫ s in r..R, s / max r s = ∫ _ in r..R, (1 : ℝ) := by
      refine intervalIntegral.integral_congr_ae ?_
      filter_upwards with s hs
      rw [Set.uIoc_of_le hrR] at hs
      have hsp : 0 < s := lt_of_le_of_lt hr hs.1
      rw [max_eq_right hs.1.le, div_self hsp.ne']
    rw [heq2, intervalIntegral.integral_const, smul_eq_mul, mul_one]
  rw [hint1, hint2]
  ring

/-! ### Section 2: Rotation & Reflection Isometries of `Plane` -/

noncomputable def rotUnit (c s : ℝ) (hcs : c ^ 2 + s ^ 2 = 1) : Plane ≃ₗᵢ[ℝ] Plane :=
  let toFun : Plane →ₗ[ℝ] Plane :=
    { toFun := fun x => planeMeasEquiv.symm (c * x 0 - s * x 1, s * x 0 + c * x 1)
      map_add' := fun x y => by
        ext i; fin_cases i <;> simp [planeMeasEquiv_symm_apply_zero, planeMeasEquiv_symm_apply_one] <;> ring
      map_smul' := fun a x => by
        ext i; fin_cases i <;> simp [planeMeasEquiv_symm_apply_zero, planeMeasEquiv_symm_apply_one] <;> ring }
  let invFun : Plane →ₗ[ℝ] Plane :=
    { toFun := fun x => planeMeasEquiv.symm (c * x 0 + s * x 1, -s * x 0 + c * x 1)
      map_add' := fun x y => by
        ext i; fin_cases i <;> simp [planeMeasEquiv_symm_apply_zero, planeMeasEquiv_symm_apply_one] <;> ring
      map_smul' := fun a x => by
        ext i; fin_cases i <;> simp [planeMeasEquiv_symm_apply_zero, planeMeasEquiv_symm_apply_one] <;> ring }
  { toLinearEquiv :=
      { toFun := toFun
        invFun := invFun
        map_add' := toFun.map_add'
        map_smul' := toFun.map_smul'
        left_inv := fun x => by
          ext i; fin_cases i <;>
            simp only [toFun, invFun, LinearMap.coe_mk, AddHom.coe_mk,
              planeMeasEquiv_symm_apply_zero, planeMeasEquiv_symm_apply_one]
          · calc c * (c * x 0 - s * x 1) + s * (s * x 0 + c * x 1)
                = (c ^ 2 + s ^ 2) * x 0 := by ring
              _ = x 0 := by rw [hcs, one_mul]
          · calc -s * (c * x 0 - s * x 1) + c * (s * x 0 + c * x 1)
                = (c ^ 2 + s ^ 2) * x 1 := by ring
              _ = x 1 := by rw [hcs, one_mul]
        right_inv := fun x => by
          ext i; fin_cases i <;>
            simp only [toFun, invFun, LinearMap.coe_mk, AddHom.coe_mk,
              planeMeasEquiv_symm_apply_zero, planeMeasEquiv_symm_apply_one]
          · calc c * (c * x 0 + s * x 1) - s * (-s * x 0 + c * x 1)
                = (c ^ 2 + s ^ 2) * x 0 := by ring
              _ = x 0 := by rw [hcs, one_mul]
          · calc s * (c * x 0 + s * x 1) + c * (-s * x 0 + c * x 1)
                = (c ^ 2 + s ^ 2) * x 1 := by ring
              _ = x 1 := by rw [hcs, one_mul] }
    norm_map' := fun x => by
      rw [norm_plane_eq_sqrt, norm_plane_eq_sqrt]
      congr 1
      change (c * x 0 - s * x 1) ^ 2 + (s * x 0 + c * x 1) ^ 2 = x 0 ^ 2 + x 1 ^ 2
      calc (c * x 0 - s * x 1) ^ 2 + (s * x 0 + c * x 1) ^ 2
          = (c ^ 2 + s ^ 2) * (x 0 ^ 2 + x 1 ^ 2) := by ring
        _ = x 0 ^ 2 + x 1 ^ 2 := by rw [hcs, one_mul] }

lemma rotUnit_angularMomentum (c s : ℝ) (hcs : c ^ 2 + s ^ 2 = 1) (x v : Plane) :
    angularMomentum (rotUnit c s hcs x) (rotUnit c s hcs v) = angularMomentum x v := by
  change (c * x 0 - s * x 1) * (s * v 0 + c * v 1) -
      (s * x 0 + c * x 1) * (c * v 0 - s * v 1) = x 0 * v 1 - x 1 * v 0
  calc (c * x 0 - s * x 1) * (s * v 0 + c * v 1) - (s * x 0 + c * x 1) * (c * v 0 - s * v 1)
      = (c ^ 2 + s ^ 2) * (x 0 * v 1 - x 1 * v 0) := by ring
    _ = x 0 * v 1 - x 1 * v 0 := by rw [hcs, one_mul]

lemma exists_rotUnit_polar (x : Plane) :
    ∃ (c s : ℝ) (hcs : c ^ 2 + s ^ 2 = 1), rotUnit c s hcs (polarPlane ‖x‖ 0) = x := by
  by_cases hx : x = 0
  · subst hx
    refine ⟨1, 0, by norm_num, ?_⟩
    ext i; fin_cases i <;> simp [rotUnit, polarPlane, planeMeasEquiv_symm_apply_zero,
      planeMeasEquiv_symm_apply_one]
  · have hnp : 0 < ‖x‖ := norm_pos_iff.mpr hx
    have hcs : (x 0 / ‖x‖) ^ 2 + (x 1 / ‖x‖) ^ 2 = 1 := by
      have hsq := norm_sq_plane x
      field_simp [hnp.ne']
      linarith
    refine ⟨x 0 / ‖x‖, x 1 / ‖x‖, hcs, ?_⟩
    ext i; fin_cases i
    · change (x 0 / ‖x‖) * (‖x‖ * Real.cos 0) - (x 1 / ‖x‖) * (‖x‖ * Real.sin 0) = x 0
      simp [Real.cos_zero, Real.sin_zero, div_mul_cancel₀ _ hnp.ne']
    · change (x 1 / ‖x‖) * (‖x‖ * Real.cos 0) + (x 0 / ‖x‖) * (‖x‖ * Real.sin 0) = x 1
      simp [Real.cos_zero, Real.sin_zero, div_mul_cancel₀ _ hnp.ne']

lemma potential_radial_of_radial {ρ : Plane → ℝ} (hrad : ∀ x y, ‖x‖ = ‖y‖ → ρ x = ρ y) :
    ∀ x y, ‖x‖ = ‖y‖ → potential ρ x = potential ρ y := by
  suffices h : ∀ x : Plane, potential ρ x = potential ρ (polarPlane ‖x‖ 0) by
    intro x y hxy
    rw [h x, h y, hxy]
  intro x
  obtain ⟨c, s, hcs, hx⟩ := exists_rotUnit_polar x
  let R := rotUnit c s hcs
  have hmp : MeasurePreserving R volume volume := R.measurePreserving
  unfold potential kernelIntegrand
  congr 1
  rw [← hmp.integral_comp R.toHomeomorph.toMeasurableEquiv.measurableEmbedding]
  refine integral_congr_ae (Filter.Eventually.of_forall fun y => ?_)
  dsimp only
  have h1 : ρ (R y) = ρ y := hrad (R y) y (R.norm_map y)
  have h2 : ‖x - R y‖ = ‖polarPlane ‖x‖ 0 - y‖ := by
    conv_lhs => rw [← hx]
    rw [← R.map_sub, R.norm_map]
  rw [h1, h2]

lemma unnormalizedDensity_radial_of_radial {ρ : Plane → ℝ}
    (hrad : ∀ x y, ‖x‖ = ‖y‖ → ρ x = ρ y) :
    ∀ x y, ‖x‖ = ‖y‖ → unnormalizedDensity ρ x = unnormalizedDensity ρ y := by
  suffices h : ∀ x : Plane, unnormalizedDensity ρ x = unnormalizedDensity ρ (polarPlane ‖x‖ 0) by
    intro x y hxy
    rw [h x, h y, hxy]
  intro x
  obtain ⟨c, s, hcs, hx⟩ := exists_rotUnit_polar x
  let R := rotUnit c s hcs
  have hmp : MeasurePreserving R volume volume := R.measurePreserving
  have hpot : potential ρ x = potential ρ (polarPlane ‖x‖ 0) :=
    potential_radial_of_radial hrad x (polarPlane ‖x‖ 0) (by rw [norm_polarPlane (norm_nonneg x)])
  unfold unnormalizedDensity phaseDensity
  rw [← hmp.integral_comp R.toHomeomorph.toMeasurableEquiv.measurableEmbedding]
  refine integral_congr_ae (Filter.Eventually.of_forall fun v => ?_)
  dsimp only
  rw [R.norm_map, hpot]
  have hang : angularMomentum x (R v) = angularMomentum (polarPlane ‖x‖ 0) v := by
    conv_lhs => rw [← hx]
    exact rotUnit_angularMomentum c s hcs _ v
  rw [hang]

lemma massUpdate_radial_of_radial {ρ : Plane → ℝ}
    (hrad : ∀ x y, ‖x‖ = ‖y‖ → ρ x = ρ y) :
    ∀ x y, ‖x‖ = ‖y‖ → massUpdate ρ x = massUpdate ρ y := by
  intro x y hxy
  unfold massUpdate
  rw [unnormalizedDensity_radial_of_radial hrad x y hxy]

/-- Reflection across the vertical line `y 0 = m`. -/
noncomputable def reflX (m : ℝ) : Plane ≃ᵐ Plane :=
  let f : Plane → Plane := fun y => planeMeasEquiv.symm (2 * m - y 0, y 1)
  have hf_invol : Function.Involutive f := fun y => by
    ext i; fin_cases i <;>
      simp [f, planeMeasEquiv_symm_apply_zero, planeMeasEquiv_symm_apply_one]
  have hf_meas : Measurable f :=
    planeMeasEquiv.symm.measurable.comp
      ((measurable_const.sub (EuclideanSpace.proj 0).continuous.measurable).prodMk
        (EuclideanSpace.proj 1).continuous.measurable)
  { toFun := f
    invFun := f
    left_inv := hf_invol
    right_inv := hf_invol
    measurable_toFun := hf_meas
    measurable_invFun := hf_meas }

lemma reflX_apply_zero (m : ℝ) (y : Plane) : reflX m y 0 = 2 * m - y 0 := rfl

lemma reflX_apply_one (m : ℝ) (y : Plane) : reflX m y 1 = y 1 := rfl

lemma measurePreserving_reflX (m : ℝ) : MeasurePreserving (reflX m) volume volume := by
  let flip : Plane ≃ₗᵢ[ℝ] Plane :=
    let toFun : Plane →ₗ[ℝ] Plane :=
      { toFun := fun y => planeMeasEquiv.symm (-y 0, y 1)
        map_add' := fun x y => by
          ext i; fin_cases i <;> simp [planeMeasEquiv_symm_apply_zero, planeMeasEquiv_symm_apply_one] <;> ring
        map_smul' := fun a x => by
          ext i; fin_cases i <;> simp [planeMeasEquiv_symm_apply_zero, planeMeasEquiv_symm_apply_one] <;> ring }
    { toLinearEquiv :=
        { toFun := toFun
          invFun := toFun
          map_add' := toFun.map_add'
          map_smul' := toFun.map_smul'
          left_inv := fun y => by
            ext i; fin_cases i <;>
              simp [toFun, planeMeasEquiv_symm_apply_zero, planeMeasEquiv_symm_apply_one]
          right_inv := fun y => by
            ext i; fin_cases i <;>
              simp [toFun, planeMeasEquiv_symm_apply_zero, planeMeasEquiv_symm_apply_one] }
      norm_map' := fun y => by
        rw [norm_plane_eq_sqrt, norm_plane_eq_sqrt]
        congr 1
        change (-y 0) ^ 2 + y 1 ^ 2 = y 0 ^ 2 + y 1 ^ 2
        ring }
  let shift : Plane := planeMeasEquiv.symm (2 * m, 0)
  have hcomp : (reflX m : Plane → Plane) = (fun y => shift + flip y) := by
    funext y
    ext i; fin_cases i
    · change 2 * m - y 0 = 2 * m + -y 0; ring
    · change y 1 = 0 + y 1; ring
  rw [hcomp]
  exact (measurePreserving_add_left volume shift).comp flip.measurePreserving

lemma potential_antitone_of_radial_antitone {ρ : Plane → ℝ}
    (hanti : ∀ x y : Plane, ‖x‖ ≤ ‖y‖ → ρ y ≤ ρ x)
    (hint : ∀ x : Plane, Integrable (kernelIntegrand ρ x))
    {r₁ r₂ : ℝ} (hr₁ : 0 ≤ r₁) (h12 : r₁ ≤ r₂) :
    -potential ρ (polarPlane r₂ 0) ≤ -potential ρ (polarPlane r₁ 0) := by
  rcases eq_or_lt_of_le h12 with rfl | hlt
  · exact le_rfl
  let x₁ := polarPlane r₁ 0
  let x₂ := polarPlane r₂ 0
  let m := (r₁ + r₂) / 2
  have hm : 0 < m := by dsimp [m]; linarith
  have hdiff_int : Integrable (fun y => kernelIntegrand ρ x₁ y - kernelIntegrand ρ x₂ y) volume :=
    (hint x₁).sub (hint x₂)
  unfold potential
  simp only [neg_neg]
  rw [← sub_nonneg, ← integral_sub (hint x₁) (hint x₂)]
  -- Split into H = {y | y 0 < m} and H' = {y | m < y 0} (the line y 0 = m has measure 0!)
  let H : Set Plane := {y | y 0 < m}
  let H' : Set Plane := {y | m < y 0}
  let L : Set Plane := {y | y 0 = m}
  have hH_meas : MeasurableSet H := measurableSet_lt (EuclideanSpace.proj 0).continuous.measurable measurable_const
  have hH'_meas : MeasurableSet H' := measurableSet_lt measurable_const (EuclideanSpace.proj 0).continuous.measurable
  have hL_null : volume L = 0 := by
    have hpre : L = planeMeasEquiv ⁻¹' ({m} ×ˢ Set.univ) := by
      ext y; simp [L, planeMeasEquiv_apply]
    rw [hpre, volume_preserving_planeMeasEquiv.measure_preimage
      ((measurableSet_singleton m).prod MeasurableSet.univ).nullMeasurableSet]
    rw [Measure.volume_eq_prod, Measure.prod_prod]
    simp
  have hunion_ae : (H ∪ H' : Set Plane) =ᵐ[volume] Set.univ := by
    rw [ae_eq_univ]
    refine measure_mono_null (fun y hy => ?_) hL_null
    simp only [Set.mem_compl_iff, Set.mem_union, not_or, Set.mem_setOf_eq, H, H', not_lt] at hy
    exact le_antisymm hy.2 hy.1
  have hdisj : Disjoint H H' := Set.disjoint_left.mpr fun y h1 h2 =>
    not_lt.mpr (le_of_lt (show y 0 < m from h1)) (show m < y 0 from h2)
  rw [← setIntegral_univ, ← setIntegral_congr_set hunion_ae,
    setIntegral_union hdisj hH'_meas hdiff_int.integrableOn hdiff_int.integrableOn]
  -- Change variable on H' via reflection reflX m (which maps H ↔ H')
  have hmap : reflX m '' H = H' := by
    ext y
    constructor
    · rintro ⟨z, hz, rfl⟩
      change m < 2 * m - z 0
      linarith [show z 0 < m from hz]
    · intro hy
      refine ⟨reflX m y, ?_, (reflX m).apply_symm_apply y⟩
      change 2 * m - y 0 < m
      linarith [show m < y 0 from hy]
  have hmp : MeasurePreserving (reflX m) volume volume := measurePreserving_reflX m
  have hrefl_int : ∫ y in H', (kernelIntegrand ρ x₁ y - kernelIntegrand ρ x₂ y) =
      ∫ y in H, (kernelIntegrand ρ x₁ (reflX m y) - kernelIntegrand ρ x₂ (reflX m y)) := by
    rw [← hmap, hmp.setIntegral_image_emb (reflX m).measurableEmbedding]
  rw [hrefl_int]
  have h_int_refl : IntegrableOn
      (fun y => kernelIntegrand ρ x₁ (reflX m y) - kernelIntegrand ρ x₂ (reflX m y)) H volume := by
    have hH' : IntegrableOn (fun y => kernelIntegrand ρ x₁ y - kernelIntegrand ρ x₂ y) H' volume :=
      hdiff_int.integrableOn
    rw [← hmap] at hH'
    exact (hmp.integrableOn_image (reflX m).measurableEmbedding).mp hH'
  rw [← integral_add hdiff_int.integrableOn h_int_refl]
  -- Now prove integrand is ≥ 0 a.e. on H (for all y ∈ H with y ≠ x₁)!
  have hne_ae : ∀ᵐ y ∂(volume.restrict H), y ≠ x₁ := by
    rw [ae_restrict_iff' hH_meas]
    have hsing : volume ({x₁} : Set Plane) = 0 := measure_singleton x₁
    rw [ae_iff]
    refine measure_mono_null (fun y hy => ?_) hsing
    simp only [Set.mem_setOf_eq, not_imp, not_ne_iff] at hy
    exact hy.2
  refine integral_nonneg_of_ae ?_
  filter_upwards [ae_restrict_mem hH_meas, hne_ae] with y hy hyne
  have hy_lt : y 0 < m := hy
  have hdist1 : ‖x₁ - reflX m y‖ = ‖x₂ - y‖ := by
    rw [norm_plane_eq_sqrt, norm_plane_eq_sqrt]
    congr 1
    simp only [PiLp.sub_apply, x₁, x₂, polarPlane_zero, polarPlane_one, Real.cos_zero,
      Real.sin_zero, mul_one, mul_zero, reflX_apply_zero, reflX_apply_one]
    dsimp [m]; ring
  have hdist2 : ‖x₂ - reflX m y‖ = ‖x₁ - y‖ := by
    rw [norm_plane_eq_sqrt, norm_plane_eq_sqrt]
    congr 1
    simp only [PiLp.sub_apply, x₁, x₂, polarPlane_zero, polarPlane_one, Real.cos_zero,
      Real.sin_zero, mul_one, mul_zero, reflX_apply_zero, reflX_apply_one]
    dsimp [m]; ring
  have hnorm_le : ‖y‖ ≤ ‖reflX m y‖ := by
    rw [norm_plane_eq_sqrt, norm_plane_eq_sqrt]
    apply Real.sqrt_le_sqrt
    rw [reflX_apply_zero, reflX_apply_one]
    nlinarith
  have hρ_ge : ρ (reflX m y) ≤ ρ y := hanti y (reflX m y) hnorm_le
  have hdist_le : ‖x₁ - y‖ ≤ ‖x₂ - y‖ := by
    rw [norm_plane_eq_sqrt, norm_plane_eq_sqrt]
    apply Real.sqrt_le_sqrt
    simp only [PiLp.sub_apply, x₁, x₂, polarPlane_zero, polarPlane_one, Real.cos_zero,
      Real.sin_zero, mul_one, mul_zero]
    dsimp [m] at hy_lt
    nlinarith
  have hfact : (kernelIntegrand ρ x₁ y - kernelIntegrand ρ x₂ y) +
      (kernelIntegrand ρ x₁ (reflX m y) - kernelIntegrand ρ x₂ (reflX m y)) =
      (ρ y - ρ (reflX m y)) * (1 / ‖x₁ - y‖ - 1 / ‖x₂ - y‖) := by
    unfold kernelIntegrand
    rw [hdist1, hdist2]
    ring
  rw [hfact]
  have hpos1 : 0 < ‖x₁ - y‖ := norm_pos_iff.mpr (sub_ne_zero.mpr (Ne.symm hyne))
  exact mul_nonneg (by linarith) (sub_nonneg.mpr (one_div_le_one_div_of_le hpos1 hdist_le))

lemma unnormalizedDensity_antitone_of_radial_antitone {ρ : Plane → ℝ}
    (hanti : ∀ x y : Plane, ‖x‖ ≤ ‖y‖ → ρ y ≤ ρ x)
    (hint : ∀ x : Plane, Integrable (kernelIntegrand ρ x))
    (hphase : ∀ x : Plane, Integrable (phaseDensity ρ x))
    {r₁ r₂ : ℝ} (hr₁ : 0 ≤ r₁) (h12 : r₁ ≤ r₂) :
    unnormalizedDensity ρ (polarPlane r₂ 0) ≤ unnormalizedDensity ρ (polarPlane r₁ 0) := by
  have hpot : potential ρ (polarPlane r₁ 0) ≤ potential ρ (polarPlane r₂ 0) := by
    have := potential_antitone_of_radial_antitone hanti hint hr₁ h12
    linarith
  refine integral_mono (hphase _) (hphase _) fun v => ?_
  unfold phaseDensity profile angularMomentum
  simp only [polarPlane_zero, polarPlane_one, Real.cos_zero, Real.sin_zero, mul_one, mul_zero,
    zero_mul, sub_zero]
  by_cases h2 : ‖v‖ ^ 2 / 2 + potential ρ (polarPlane r₂ 0) < cutoffEnergy
  · have h1 : ‖v‖ ^ 2 / 2 + potential ρ (polarPlane r₁ 0) < cutoffEnergy := by linarith
    rw [if_pos h2, if_pos h1]
    apply max_le_max_left
    have habs : |r₁ * v 1| ≤ |r₂ * v 1| := by
      rw [abs_mul, abs_mul, abs_of_nonneg hr₁, abs_of_nonneg (le_trans hr₁ h12)]
      exact mul_le_mul_of_nonneg_right h12 (abs_nonneg _)
    linarith
  · rw [if_neg h2]
    split_ifs
    · exact le_max_left _ _
    · exact le_rfl

/-! ### Section 3: Landen Substitution & 1D Weighted Chebyshev Inequality -/

lemma landen_integral {a : ℝ} (ha0 : 0 ≤ a) (ha1 : a < 1) :
    ∫ θ in (0 : ℝ)..Real.pi, 1 / Real.sqrt (1 + a ^ 2 - 2 * a * Real.cos θ) =
      ∫ φ in (0 : ℝ)..Real.pi, 1 / Real.sqrt (1 - a ^ 2 * Real.sin φ ^ 2) := by
  let f : ℝ → ℝ := fun φ => φ - Real.arcsin (a * Real.sin φ)
  let f' : ℝ → ℝ := fun φ => 1 - a * Real.cos φ / Real.sqrt (1 - a ^ 2 * Real.sin φ ^ 2)
  let g : ℝ → ℝ := fun θ => 1 / Real.sqrt (1 + a ^ 2 - 2 * a * Real.cos θ)
  have hrad_pos : ∀ φ : ℝ, 0 < 1 - a ^ 2 * Real.sin φ ^ 2 := fun φ => by
    have h1 : Real.sin φ ^ 2 ≤ 1 := Real.sin_sq_le_one φ
    have h2 : a ^ 2 < 1 := by nlinarith
    nlinarith [sq_nonneg a, sq_nonneg (Real.sin φ)]
  have hasin_lt : ∀ φ : ℝ, |a * Real.sin φ| < 1 := fun φ => by
    rw [abs_mul, abs_of_nonneg ha0]
    exact lt_of_le_of_lt (mul_le_of_le_one_right ha0 (Real.abs_sin_le_one φ)) ha1
  have hderiv : ∀ φ ∈ Set.uIcc (0 : ℝ) Real.pi, HasDerivAt f (f' φ) φ := by
    intro φ _
    have hne1 : a * Real.sin φ ≠ -1 := by linarith [(abs_lt.mp (hasin_lt φ)).1]
    have hne2 : a * Real.sin φ ≠ 1 := by linarith [(abs_lt.mp (hasin_lt φ)).2]
    have h1 : HasDerivAt (fun t => a * Real.sin t) (a * Real.cos φ) φ :=
      (Real.hasDerivAt_sin φ).const_mul a
    have h2 : HasDerivAt (fun t => Real.arcsin (a * Real.sin t))
        (1 / Real.sqrt (1 - (a * Real.sin φ) ^ 2) * (a * Real.cos φ)) φ :=
      HasDerivAt.comp φ (Real.hasDerivAt_arcsin hne1 hne2) h1
    have hsub : HasDerivAt f (1 - 1 / Real.sqrt (1 - (a * Real.sin φ) ^ 2) * (a * Real.cos φ)) φ :=
      (hasDerivAt_id φ).sub h2
    convert hsub using 1
    dsimp [f']
    rw [mul_pow, one_div_mul_eq_div]
  have hf'_cont : ContinuousOn f' (Set.uIcc 0 Real.pi) := by
    refine (continuous_const.sub ((continuous_const.mul Real.continuous_cos).div
      (Real.continuous_sqrt.comp (continuous_const.sub
        (continuous_const.mul (Real.continuous_sin.pow 2))))
      (fun φ => (Real.sqrt_pos.mpr (hrad_pos φ)).ne'))).continuousOn
  have hg_cont : Continuous g := by
    refine continuous_const.div (Real.continuous_sqrt.comp
      (continuous_const.sub (continuous_const.mul Real.continuous_cos))) ?_
    intro θ
    apply (Real.sqrt_pos.mpr ?_).ne'
    have hcos : Real.cos θ ≤ 1 := Real.cos_le_one θ
    nlinarith [sq_nonneg (1 - a)]
  have hsub := intervalIntegral.integral_comp_mul_deriv hderiv hf'_cont hg_cont
  have hf0 : f 0 = 0 := by simp [f]
  have hfpi : f Real.pi = Real.pi := by simp [f]
  rw [hf0, hfpi] at hsub
  rw [← hsub]
  refine intervalIntegral.integral_congr fun φ _ => ?_
  -- Algebraic identity: √(1 + a^2 - 2 a cos(φ - arcsin(a sin φ))) = √(1 - a^2 sin^2 φ) - a cos φ
  set S := Real.sqrt (1 - a ^ 2 * Real.sin φ ^ 2)
  have hS_pos : 0 < S := Real.sqrt_pos.mpr (hrad_pos φ)
  have hS_sq : S ^ 2 = 1 - a ^ 2 * Real.sin φ ^ 2 := Real.sq_sqrt (hrad_pos φ).le
  have hcos_f : Real.cos (f φ) = Real.cos φ * S + a * Real.sin φ ^ 2 := by
    dsimp [f]
    rw [Real.cos_sub, Real.cos_arcsin, Real.sin_arcsin]
    · simp only [mul_pow, S]; ring
    · exact (abs_lt.mp (hasin_lt φ)).1.le
    · exact (abs_lt.mp (hasin_lt φ)).2.le
  have hdiff_pos : 0 < S - a * Real.cos φ := by
    have hlt : a * Real.cos φ < S := by
      by_cases hneg : a * Real.cos φ ≤ 0
      · linarith
      · have hpos : 0 < a * Real.cos φ := not_le.mp hneg
        have hsq : (a * Real.cos φ) ^ 2 < S ^ 2 := by
          rw [hS_sq]
          have hsc := Real.sin_sq_add_cos_sq φ
          have ha2 : a ^ 2 < 1 := by nlinarith
          nlinarith
        nlinarith
    linarith
  have hrad_eq : 1 + a ^ 2 - 2 * a * Real.cos (f φ) = (S - a * Real.cos φ) ^ 2 := by
    rw [hcos_f]
    have hsc := Real.sin_sq_add_cos_sq φ
    nlinarith [hS_sq]
  change (1 / Real.sqrt (1 + a ^ 2 - 2 * a * Real.cos (f φ))) *
      (1 - a * Real.cos φ / S) = 1 / S
  rw [hrad_eq, Real.sqrt_sq hdiff_pos.le]
  field_simp [hS_pos.ne', hdiff_pos.ne']

/-- Average of `1 / ‖(r,0) - (s cos θ, s sin θ)‖` over the circle `θ ∈ [-π, π]`. -/
noncomputable def Kring (r s : ℝ) : ℝ :=
  (1 / (2 * Real.pi)) *
    ∫ θ in (-Real.pi)..Real.pi, 1 / Real.sqrt (r ^ 2 + s ^ 2 - 2 * r * s * Real.cos θ)

lemma Kring_symm (r s : ℝ) : Kring r s = Kring s r := by
  unfold Kring
  congr 1
  refine intervalIntegral.integral_congr fun θ _ => ?_
  congr 2; ring

lemma Kring_eq_landen {R s : ℝ} (hR : 0 < R) (hs0 : 0 ≤ s) (hsR : s < R) :
    Kring R s =
      (1 / (Real.pi * R)) *
        ∫ φ in (0 : ℝ)..Real.pi, 1 / Real.sqrt (1 - (s / R) ^ 2 * Real.sin φ ^ 2) := by
  let a := s / R
  have ha0 : 0 ≤ a := div_nonneg hs0 hR.le
  have ha1 : a < 1 := (div_lt_one hR).mpr hsR
  unfold Kring
  -- Evenness: ∫_{-π}^{π} = 2 * ∫_0^π
  have heven : ∫ θ in (-Real.pi)..Real.pi, 1 / Real.sqrt (R ^ 2 + s ^ 2 - 2 * R * s * Real.cos θ) =
      2 * ∫ θ in (0 : ℝ)..Real.pi, 1 / Real.sqrt (R ^ 2 + s ^ 2 - 2 * R * s * Real.cos θ) := by
    have hcont : Continuous (fun θ => 1 / Real.sqrt (R ^ 2 + s ^ 2 - 2 * R * s * Real.cos θ)) := by
      refine continuous_const.div (Real.continuous_sqrt.comp
        (continuous_const.sub (continuous_const.mul Real.continuous_cos))) ?_
      intro θ
      apply (Real.sqrt_pos.mpr ?_).ne'
      have h1 : 2 * R * s * Real.cos θ ≤ 2 * R * s := by
        have := mul_le_mul_of_nonneg_left (Real.cos_le_one θ) (by positivity : 0 ≤ 2 * R * s)
        linarith
      nlinarith [sq_nonneg (R - s)]
    rw [← intervalIntegral.integral_add_adjacent_intervals (b := 0)
      (hcont.intervalIntegrable _ _) (hcont.intervalIntegrable _ _)]
    have hneg : ∫ θ in (-Real.pi)..(0 : ℝ),
        1 / Real.sqrt (R ^ 2 + s ^ 2 - 2 * R * s * Real.cos θ) =
        ∫ θ in (0 : ℝ)..Real.pi, 1 / Real.sqrt (R ^ 2 + s ^ 2 - 2 * R * s * Real.cos θ) := by
      have := intervalIntegral.integral_comp_neg
        (f := fun θ => 1 / Real.sqrt (R ^ 2 + s ^ 2 - 2 * R * s * Real.cos θ))
        (a := -Real.pi) (b := 0)
      simpa [Real.cos_neg] using this
    rw [hneg]; ring
  rw [heven]
  have hscale : ∫ θ in (0 : ℝ)..Real.pi, 1 / Real.sqrt (R ^ 2 + s ^ 2 - 2 * R * s * Real.cos θ) =
      (1 / R) * ∫ θ in (0 : ℝ)..Real.pi, 1 / Real.sqrt (1 + a ^ 2 - 2 * a * Real.cos θ) := by
    rw [← intervalIntegral.integral_const_mul]
    refine intervalIntegral.integral_congr fun θ _ => ?_
    have hfac : R ^ 2 + s ^ 2 - 2 * R * s * Real.cos θ =
        R ^ 2 * (1 + a ^ 2 - 2 * a * Real.cos θ) := by
      dsimp [a]; field_simp [hR.ne']
    rw [hfac, Real.sqrt_mul (sq_nonneg R), Real.sqrt_sq hR.le]
    ring
  rw [hscale, landen_integral ha0 ha1]
  have hpi : Real.pi ≠ 0 := Real.pi_pos.ne'
  dsimp [a]
  ring

lemma Kring_monotoneOn {R : ℝ} (hR : 0 < R) : MonotoneOn (Kring R) (Set.Ico 0 R) := by
  intro s₁ hs₁ s₂ hs₂ h12
  rw [Kring_eq_landen hR hs₁.1 hs₁.2, Kring_eq_landen hR hs₂.1 hs₂.2]
  refine mul_le_mul_of_nonneg_left ?_ (by positivity)
  have hcont : ∀ s ∈ Set.Ico 0 R,
      Continuous (fun φ => 1 / Real.sqrt (1 - (s / R) ^ 2 * Real.sin φ ^ 2)) := by
    intro s hs
    refine continuous_const.div (Real.continuous_sqrt.comp
      (continuous_const.sub (continuous_const.mul (Real.continuous_sin.pow 2)))) ?_
    intro φ
    apply (Real.sqrt_pos.mpr ?_).ne'
    have ha1 : s / R < 1 := (div_lt_one hR).mpr hs.2
    have ha0 : 0 ≤ s / R := div_nonneg hs.1 hR.le
    have h1 : Real.sin φ ^ 2 ≤ 1 := Real.sin_sq_le_one φ
    nlinarith [sq_nonneg (s / R), sq_nonneg (Real.sin φ)]
  refine intervalIntegral.integral_mono_on Real.pi_pos.le
    ((hcont s₁ hs₁).intervalIntegrable _ _) ((hcont s₂ hs₂).intervalIntegrable _ _) fun φ _ => ?_
  have ha1 : s₁ / R ≤ s₂ / R := div_le_div_of_nonneg_right h12 hR.le
  have ha0 : 0 ≤ s₁ / R := div_nonneg hs₁.1 hR.le
  have ha2 : s₂ / R < 1 := (div_lt_one hR).mpr hs₂.2
  have hpos2 : 0 < 1 - (s₂ / R) ^ 2 * Real.sin φ ^ 2 := by
    have h1 : Real.sin φ ^ 2 ≤ 1 := Real.sin_sq_le_one φ
    nlinarith [sq_nonneg (s₂ / R), sq_nonneg (Real.sin φ)]
  have hle : 1 - (s₂ / R) ^ 2 * Real.sin φ ^ 2 ≤ 1 - (s₁ / R) ^ 2 * Real.sin φ ^ 2 := by
    have hsq : (s₁ / R) ^ 2 ≤ (s₂ / R) ^ 2 := by nlinarith
    nlinarith [sq_nonneg (Real.sin φ)]
  exact one_div_le_one_div_of_le (Real.sqrt_pos.mpr hpos2) (Real.sqrt_le_sqrt hle)

lemma Kring_ge_inv_of_lt {R s : ℝ} (hR : 0 < R) (hs0 : 0 ≤ s) (hsR : s < R) :
    1 / R ≤ Kring R s := by
  rw [Kring_eq_landen hR hs0 hsR]
  have hcont : Continuous (fun φ => 1 / Real.sqrt (1 - (s / R) ^ 2 * Real.sin φ ^ 2)) := by
    refine continuous_const.div (Real.continuous_sqrt.comp
      (continuous_const.sub (continuous_const.mul (Real.continuous_sin.pow 2)))) ?_
    intro φ
    apply (Real.sqrt_pos.mpr ?_).ne'
    have ha1 : s / R < 1 := (div_lt_one hR).mpr hsR
    have ha0 : 0 ≤ s / R := div_nonneg hs0 hR.le
    have h1 : Real.sin φ ^ 2 ≤ 1 := Real.sin_sq_le_one φ
    nlinarith [sq_nonneg (s / R), sq_nonneg (Real.sin φ)]
  have hint : Real.pi ≤ ∫ φ in (0 : ℝ)..Real.pi, 1 / Real.sqrt (1 - (s / R) ^ 2 * Real.sin φ ^ 2) := by
    calc Real.pi = ∫ _ in (0 : ℝ)..Real.pi, (1 : ℝ) := by simp
      _ ≤ ∫ φ in (0 : ℝ)..Real.pi, 1 / Real.sqrt (1 - (s / R) ^ 2 * Real.sin φ ^ 2) := by
          refine intervalIntegral.integral_mono_on Real.pi_pos.le
            intervalIntegrable_const (hcont.intervalIntegrable _ _) fun φ _ => ?_
          have ha1 : s / R < 1 := (div_lt_one hR).mpr hsR
          have ha0 : 0 ≤ s / R := div_nonneg hs0 hR.le
          have hpos : 0 < 1 - (s / R) ^ 2 * Real.sin φ ^ 2 := by
            have h1 : Real.sin φ ^ 2 ≤ 1 := Real.sin_sq_le_one φ
            nlinarith [sq_nonneg (s / R), sq_nonneg (Real.sin φ)]
          have hle1 : Real.sqrt (1 - (s / R) ^ 2 * Real.sin φ ^ 2) ≤ 1 := by
            calc Real.sqrt (1 - (s / R) ^ 2 * Real.sin φ ^ 2) ≤ Real.sqrt 1 :=
                  Real.sqrt_le_sqrt (by nlinarith [sq_nonneg (s / R), sq_nonneg (Real.sin φ)])
              _ = 1 := Real.sqrt_one
          exact (one_le_div (Real.sqrt_pos.mpr hpos)).mpr hle1
  have hpi : 0 < Real.pi := Real.pi_pos
  calc 1 / R = (1 / (Real.pi * R)) * Real.pi := by field_simp [hpi.ne', hR.ne']
    _ ≤ (1 / (Real.pi * R)) *
        ∫ φ in (0 : ℝ)..Real.pi, 1 / Real.sqrt (1 - (s / R) ^ 2 * Real.sin φ ^ 2) :=
      mul_le_mul_of_nonneg_left hint (by positivity)

lemma Kring_ge_inv_max {r s : ℝ} (hr : 0 ≤ r) (hs : 0 < s) (hne : r ≠ s) :
    1 / max r s ≤ Kring r s := by
  rcases lt_or_gt_of_ne hne with hlt | hgt
  · rw [max_eq_right hlt.le, Kring_symm]
    exact Kring_ge_inv_of_lt hs hr hlt
  · rw [max_eq_left hgt.le]
    exact Kring_ge_inv_of_lt (lt_of_lt_of_le hs hgt.le) hs.le hgt

/-- 1D Weighted Chebyshev integral inequality on `Set.Ioo a b`:
antitone `f` and monotone `g` are negatively correlated. -/
lemma chebyshev_antitone_monotone_Ioo {a b : ℝ}
    {w f g : ℝ → ℝ}
    (hw : ∀ x ∈ Set.Ioo a b, 0 ≤ w x)
    (hf_anti : AntitoneOn f (Set.Ioo a b))
    (hg_mono : MonotoneOn g (Set.Ioo a b))
    (hw_int : IntegrableOn w (Set.Ioo a b) volume)
    (hwf_int : IntegrableOn (fun x => w x * f x) (Set.Ioo a b) volume)
    (hwg_int : IntegrableOn (fun x => w x * g x) (Set.Ioo a b) volume)
    (hwfg_int : IntegrableOn (fun x => w x * f x * g x) (Set.Ioo a b) volume) :
    (∫ x in Set.Ioo a b, w x) * (∫ x in Set.Ioo a b, w x * f x * g x) ≤
      (∫ x in Set.Ioo a b, w x * f x) * (∫ x in Set.Ioo a b, w x * g x) := by
  let Iw := ∫ x in Set.Ioo a b, w x
  let Iwf := ∫ x in Set.Ioo a b, w x * f x
  let Iwg := ∫ x in Set.Ioo a b, w x * g x
  let Iwfg := ∫ x in Set.Ioo a b, w x * f x * g x
  have hinner : ∀ y ∈ Set.Ioo a b,
      Iwfg - g y * Iwf - f y * Iwg + f y * g y * Iw ≤ 0 := by
    intro y hy
    have hpt : ∀ x ∈ Set.Ioo a b, w x * (f x - f y) * (g x - g y) ≤ 0 := by
      intro x hx
      have hprod : (f x - f y) * (g x - g y) ≤ 0 := by
        rcases le_total x y with hxy | hyx
        · have h1 : f y ≤ f x := hf_anti hx hy hxy
          have h2 : g x ≤ g y := hg_mono hx hy hxy
          exact mul_nonpos_of_nonneg_of_nonpos (by linarith) (by linarith)
        · have h1 : f x ≤ f y := hf_anti hy hx hyx
          have h2 : g y ≤ g x := hg_mono hy hx hyx
          exact mul_nonpos_of_nonpos_of_nonneg (by linarith) (by linarith)
      rw [mul_assoc]
      exact mul_nonpos_of_nonneg_of_nonpos (hw x hx) hprod
    have hnonpos : ∫ x in Set.Ioo a b, w x * (f x - f y) * (g x - g y) ≤ 0 :=
      setIntegral_nonpos measurableSet_Ioo hpt
    have hexp : (fun x => w x * (f x - f y) * (g x - g y)) =
        fun x => (w x * f x * g x - g y * (w x * f x)) -
          (f y * (w x * g x) - f y * g y * w x) := by
      funext x; ring
    rw [hexp] at hnonpos
    have h1 : IntegrableOn (fun x => w x * f x * g x - g y * (w x * f x)) (Set.Ioo a b) volume :=
      hwfg_int.sub (hwf_int.const_mul _)
    have h2 : IntegrableOn (fun x => f y * (w x * g x) - f y * g y * w x) (Set.Ioo a b) volume :=
      (hwg_int.const_mul _).sub (hw_int.const_mul _)
    rw [integral_sub h1 h2, integral_sub hwfg_int (hwf_int.const_mul _),
      integral_sub (hwg_int.const_mul _) (hw_int.const_mul _),
      integral_const_mul, integral_const_mul, integral_const_mul] at hnonpos
    linarith
  have houter : ∫ y in Set.Ioo a b,
      w y * (Iwfg - g y * Iwf - f y * Iwg + f y * g y * Iw) ≤ 0 :=
    setIntegral_nonpos measurableSet_Ioo fun y hy =>
      mul_nonpos_of_nonneg_of_nonpos (hw y hy) (hinner y hy)
  have hexp2 : (fun y => w y * (Iwfg - g y * Iwf - f y * Iwg + f y * g y * Iw)) =
      fun y => (Iwfg * w y - Iwf * (w y * g y)) -
        (Iwg * (w y * f y) - Iw * (w y * f y * g y)) := by
    funext y; ring
  rw [hexp2] at houter
  have h1 : IntegrableOn (fun y => Iwfg * w y - Iwf * (w y * g y)) (Set.Ioo a b) volume :=
    (hw_int.const_mul _).sub (hwg_int.const_mul _)
  have h2 : IntegrableOn (fun y => Iwg * (w y * f y) - Iw * (w y * f y * g y)) (Set.Ioo a b) volume :=
    (hwf_int.const_mul _).sub (hwfg_int.const_mul _)
  rw [integral_sub h1 h2, integral_sub (hw_int.const_mul _) (hwg_int.const_mul _),
    integral_sub (hwf_int.const_mul _) (hwfg_int.const_mul _),
    integral_const_mul, integral_const_mul, integral_const_mul, integral_const_mul] at houter
  linarith

lemma chebyshev_antitone_antitone_Ioo {a b : ℝ}
    {w f g : ℝ → ℝ}
    (hw : ∀ x ∈ Set.Ioo a b, 0 ≤ w x)
    (hf_anti : AntitoneOn f (Set.Ioo a b))
    (hg_anti : AntitoneOn g (Set.Ioo a b))
    (hw_int : IntegrableOn w (Set.Ioo a b) volume)
    (hwf_int : IntegrableOn (fun x => w x * f x) (Set.Ioo a b) volume)
    (hwg_int : IntegrableOn (fun x => w x * g x) (Set.Ioo a b) volume)
    (hwfg_int : IntegrableOn (fun x => w x * f x * g x) (Set.Ioo a b) volume) :
    (∫ x in Set.Ioo a b, w x * f x) * (∫ x in Set.Ioo a b, w x * g x) ≤
      (∫ x in Set.Ioo a b, w x) * (∫ x in Set.Ioo a b, w x * f x * g x) := by
  have hg_mono : MonotoneOn (fun x => -g x) (Set.Ioo a b) := fun x hx y hy hxy =>
    neg_le_neg (hg_anti hx hy hxy)
  have h1 : IntegrableOn (fun x => w x * -g x) (Set.Ioo a b) volume := by
    simpa [mul_neg] using hwg_int.neg
  have h2 : IntegrableOn (fun x => w x * f x * -g x) (Set.Ioo a b) volume := by
    simpa [mul_neg] using hwfg_int.neg
  have h := chebyshev_antitone_monotone_Ioo hw hf_anti hg_mono hw_int hwf_int h1 h2
  simp only [mul_neg, integral_neg] at h
  linarith

/-! ### Section 4: Radial Function Space `RadSpace`, Compact Convex Set `K`, and Potential Bounds -/

abbrev I4 : Type := Set.Icc (0 : ℝ) 4

abbrev RadSpace := BoundedContinuousFunction I4 ℝ

noncomputable def C0 : ℝ := 22500

noncomputable def L0 : ℝ := 50000000

noncomputable def radVal (f : RadSpace) (r : ℝ) : ℝ :=
  if h : r ∈ Set.Icc (0 : ℝ) 4 then f ⟨r, h⟩ else 0

lemma radVal_of_mem (f : RadSpace) {r : ℝ} (hr : r ∈ Set.Icc (0 : ℝ) 4) :
    radVal f r = f ⟨r, hr⟩ := by
  unfold radVal
  rw [dite_eq_left_of_eq_true (eq_true hr)]

noncomputable def extend (f : RadSpace) (x : Plane) : ℝ := radVal f ‖x‖

lemma extend_apply_le {f : RadSpace} {x : Plane} (hx : ‖x‖ ≤ 4) :
    extend f x = f ⟨‖x‖, norm_nonneg x, hx⟩ :=
  radVal_of_mem f ⟨norm_nonneg x, hx⟩

lemma extend_apply_gt {f : RadSpace} {x : Plane} (hx : 4 < ‖x‖) :
    extend f x = 0 := by
  unfold extend radVal
  rw [dite_eq_right_of_eq_false (eq_false fun h => not_le.mpr hx h.2)]

lemma mp_sub_left (x : Plane) : MeasurePreserving (fun z : Plane => x - z) volume volume := by
  have heq : (fun z : Plane => x - z) = (fun z => x + z) ∘ (fun z => -z) :=
    funext fun z => sub_eq_add_neg x z
  rw [heq]
  exact (measurePreserving_add_left volume x).comp (Measure.measurePreserving_neg volume)

lemma extend_radial (f : RadSpace) : ∀ x y : Plane, ‖x‖ = ‖y‖ → extend f x = extend f y := by
  intro x y hxy
  unfold extend
  rw [hxy]

lemma extend_continuous {f : RadSpace} (hf4 : f ⟨4, by norm_num⟩ = 0) :
    Continuous (extend f) := by
  let clamp4 : Plane → I4 :=
    fun x => ⟨min ‖x‖ 4, le_min (norm_nonneg x) (by norm_num), min_le_right _ _⟩
  have hclamp : Continuous clamp4 :=
    Continuous.subtype_mk (continuous_norm.min continuous_const) _
  have heq : extend f = fun x => f (clamp4 x) := by
    funext x
    by_cases hx : ‖x‖ ≤ 4
    · rw [extend_apply_le hx]
      congr 1; ext; exact (min_eq_left hx).symm
    · have hgt : 4 < ‖x‖ := not_le.mp hx
      rw [extend_apply_gt hgt]
      have hmin : clamp4 x = ⟨4, by norm_num⟩ := by ext; exact min_eq_right hgt.le
      rw [hmin, hf4]
  rw [heq]
  exact f.continuous.comp hclamp

lemma extend_hasCompactSupport (f : RadSpace) : HasCompactSupport (extend f) := by
  refine HasCompactSupport.of_support_subset_isCompact (isCompact_closedBall (0 : Plane) 4) ?_
  intro x hx
  simp only [Metric.mem_closedBall, dist_zero_right]
  by_contra hgt
  exact hx (extend_apply_gt (not_le.mp hgt))

lemma extend_integrable {f : RadSpace} (hf4 : f ⟨4, by norm_num⟩ = 0) :
    Integrable (extend f) volume :=
  (extend_continuous hf4).integrable_of_hasCompactSupport (extend_hasCompactSupport f)

lemma extend_abs_le (f : RadSpace) (x : Plane) : |extend f x| ≤ ‖f‖ := by
  by_cases hx : ‖x‖ ≤ 4
  · rw [extend_apply_le hx]
    exact f.norm_coe_le_norm ⟨‖x‖, norm_nonneg x, hx⟩
  · rw [extend_apply_gt (not_le.mp hx), abs_zero]
    exact norm_nonneg f

lemma extend_sub (f g : RadSpace) (x : Plane) :
    extend f x - extend g x = extend (f - g) x := by
  by_cases hx : ‖x‖ ≤ 4
  · rw [extend_apply_le hx, extend_apply_le hx, extend_apply_le hx]
    rfl
  · have hgt : 4 < ‖x‖ := not_le.mp hx
    rw [extend_apply_gt hgt, extend_apply_gt hgt, extend_apply_gt hgt, sub_self]

lemma extend_add (f g : RadSpace) (x : Plane) :
    extend (f + g) x = extend f x + extend g x := by
  by_cases hx : ‖x‖ ≤ 4
  · rw [extend_apply_le hx, extend_apply_le hx, extend_apply_le hx]; rfl
  · have hgt : 4 < ‖x‖ := not_le.mp hx
    rw [extend_apply_gt hgt, extend_apply_gt hgt, extend_apply_gt hgt, add_zero]

lemma extend_smul (a : ℝ) (f : RadSpace) (x : Plane) :
    extend (a • f) x = a * extend f x := by
  by_cases hx : ‖x‖ ≤ 4
  · rw [extend_apply_le hx, extend_apply_le hx]; rfl
  · have hgt : 4 < ‖x‖ := not_le.mp hx
    rw [extend_apply_gt hgt, extend_apply_gt hgt, mul_zero]

lemma extend_mass_eq_Ioo (f : RadSpace) :
    ∫ x : Plane, extend f x = 2 * Real.pi * ∫ s in Set.Ioo (0 : ℝ) 4, s * radVal f s := by
  have hsupp : ∀ r : ℝ, 4 < r → radVal f r = 0 := fun r hr => by
    unfold radVal
    rw [dite_eq_right_of_eq_false (eq_false fun h => not_le.mpr hr h.2)]
  change ∫ x : Plane, radVal f ‖x‖ = _
  rw [integral_plane_radial_of_supp (radVal f) 4 (by norm_num) hsupp,
    intervalIntegral.integral_of_le (by norm_num : (0 : ℝ) ≤ 4),
    integral_Ioc_eq_integral_Ioo]

/-- The compact convex set `K ⊂ C([0, 4], ℝ)` of radial density profiles. -/
def K : Set RadSpace :=
  {f | (∀ r : I4, 0 ≤ f r) ∧
       (∀ r : I4, f r ≤ C0) ∧
       f ⟨4, by norm_num⟩ = 0 ∧
       Antitone f ∧
       (∫ x : Plane, extend f x) = diskMass ∧
       (∀ r₁ r₂ : I4, |f r₁ - f r₂| ≤ L0 * Real.sqrt |r₁.val - r₂.val|)}

lemma K_nonneg {f : RadSpace} (hf : f ∈ K) (x : Plane) : 0 ≤ extend f x := by
  by_cases hx : ‖x‖ ≤ 4
  · rw [extend_apply_le hx]; exact hf.1 _
  · rw [extend_apply_gt (not_le.mp hx)]

lemma K_le_C0 {f : RadSpace} (hf : f ∈ K) (x : Plane) : extend f x ≤ C0 := by
  by_cases hx : ‖x‖ ≤ 4
  · rw [extend_apply_le hx]; exact hf.2.1 _
  · rw [extend_apply_gt (not_le.mp hx)]; norm_num [C0]

lemma K_antitone_plane {f : RadSpace} (hf : f ∈ K) :
    ∀ x y : Plane, ‖x‖ ≤ ‖y‖ → extend f y ≤ extend f x := by
  intro x y hxy
  by_cases hy : ‖y‖ ≤ 4
  · have hx : ‖x‖ ≤ 4 := le_trans hxy hy
    rw [extend_apply_le hx, extend_apply_le hy]
    exact hf.2.2.2.1 hxy
  · rw [extend_apply_gt (not_le.mp hy)]
    exact K_nonneg hf x

lemma extend_kernelIntegrable {f : RadSpace} (hf4 : f ⟨4, by norm_num⟩ = 0) (x : Plane) :
    Integrable (kernelIntegrand (extend f) x) volume := by
  have hmeas : Measurable (kernelIntegrand (extend f) x) :=
    (extend_continuous hf4).measurable.div (continuous_const.sub continuous_id).norm.measurable
  let R : ℝ := ‖x‖ + 4
  have hR : 0 ≤ R := by positivity
  have hint_ball : Integrable ((Metric.closedBall x R).indicator (fun y => 1 / ‖x - y‖)) volume := by
    rw [integrable_indicator_iff measurableSet_closedBall]
    have htrans : IntegrableOn (fun z : Plane => 1 / ‖z‖) (Metric.closedBall (0 : Plane) R) volume :=
      integrableOn_inv_norm_closedBall R hR
    have hmap : (fun z : Plane => x - z) '' Metric.closedBall (0 : Plane) R =
        Metric.closedBall x R := by
      ext y
      simp only [Set.mem_image, Metric.mem_closedBall, dist_eq_norm, sub_zero]
      constructor
      · rintro ⟨z, hz, rfl⟩; simpa [norm_sub_rev] using hz
      · intro hy; refine ⟨x - y, ?_, sub_sub_cancel x y⟩; simpa [norm_sub_rev] using hy
    have hmp : MeasurePreserving (fun z : Plane => x - z) volume volume := mp_sub_left x
    have hemb : MeasurableEmbedding (fun z : Plane => x - z) :=
      (Homeomorph.subLeft x).toMeasurableEquiv.measurableEmbedding
    rw [← hmap, hmp.integrableOn_image hemb]
    exact htrans.congr_fun (fun z _ => by simp [sub_sub_cancel]) measurableSet_closedBall
  refine (hint_ball.const_mul ‖f‖).mono' hmeas.aestronglyMeasurable ?_
  filter_upwards with y
  unfold kernelIntegrand
  rw [Real.norm_eq_abs, abs_div, abs_of_nonneg (norm_nonneg _)]
  by_cases hy : ‖y‖ ≤ 4
  · have hmem : y ∈ Metric.closedBall x R := by
      simp only [Metric.mem_closedBall, dist_eq_norm, R]
      calc ‖y - x‖ ≤ ‖y‖ + ‖x‖ := norm_sub_le y x
        _ ≤ ‖x‖ + 4 := by linarith
    rw [Set.indicator_of_mem hmem, mul_one_div]
    exact div_le_div_of_nonneg_right (extend_abs_le f y) (norm_nonneg _)
  · rw [extend_apply_gt (not_le.mp hy), abs_zero, zero_div]
    exact mul_nonneg (norm_nonneg f) (Set.indicator_nonneg (fun _ _ => by positivity) _)

lemma neg_potential_eq_kring_integral {f : RadSpace} (hf4 : f ⟨4, by norm_num⟩ = 0)
    {r : ℝ} (hr : 0 ≤ r) :
    -potential (extend f) (polarPlane r 0) =
      2 * Real.pi * ∫ s in Set.Ioo (0 : ℝ) 4, s * radVal f s * Kring r s := by
  unfold potential
  simp only [neg_neg]
  have hint_ker : Integrable (kernelIntegrand (extend f) (polarPlane r 0)) volume :=
    extend_kernelIntegrable hf4 (polarPlane r 0)
  have hmeas_ker : Measurable (kernelIntegrand (extend f) (polarPlane r 0)) :=
    (extend_continuous hf4).measurable.div (continuous_const.sub continuous_id).norm.measurable
  have hpol_int : IntegrableOn
      (fun p : ℝ × ℝ => p.1 * kernelIntegrand (extend f) (polarPlane r 0) (polarPlane p.1 p.2))
      (Set.Ioi (0 : ℝ) ×ˢ Set.Ioo (-Real.pi) Real.pi) volume :=
    (integrable_plane_iff_polar hmeas_ker).mp hint_ker
  rw [integral_plane_polar]
  -- Restrict from Ioi 0 ×ˢ Ioo (-π) π to Ioo 0 4 ×ˢ Ioo (-π) π (since extend f vanishes for r > 4 and {4} is null)
  have hsub_eq : ∫ p in Set.Ioi (0 : ℝ) ×ˢ Set.Ioo (-Real.pi) Real.pi,
      p.1 * kernelIntegrand (extend f) (polarPlane r 0) (polarPlane p.1 p.2) =
      ∫ p in Set.Ioo (0 : ℝ) 4 ×ˢ Set.Ioo (-Real.pi) Real.pi,
        p.1 * kernelIntegrand (extend f) (polarPlane r 0) (polarPlane p.1 p.2) := by
    rw [← integral_indicator (measurableSet_Ioo.prod measurableSet_Ioo),
      ← integral_indicator (measurableSet_Ioi.prod measurableSet_Ioo)]
    refine integral_congr_ae ?_
    have h4null : volume (({(4 : ℝ)} : Set ℝ) ×ˢ (Set.univ : Set ℝ)) = 0 := by
      rw [Measure.volume_eq_prod, Measure.prod_prod]; simp
    have hae : ∀ᵐ p : ℝ × ℝ, p.1 ≠ 4 := by
      rw [ae_iff]
      refine measure_mono_null (fun p hp => ?_) h4null
      simp only [Set.mem_ofPred_eq, not_not] at hp
      exact ⟨hp, trivial⟩
    filter_upwards [hae] with ⟨s, θ⟩ hs4
    by_cases hθ : θ ∈ Set.Ioo (-Real.pi) Real.pi
    · by_cases hs0 : 0 < s
      · by_cases hsle : s < 4
        · rw [Set.indicator_of_mem (show (s, θ) ∈ Set.Ioi 0 ×ˢ Set.Ioo (-Real.pi) Real.pi from ⟨hs0, hθ⟩),
            Set.indicator_of_mem (show (s, θ) ∈ Set.Ioo 0 4 ×ˢ Set.Ioo (-Real.pi) Real.pi from ⟨⟨hs0, hsle⟩, hθ⟩)]
        · have hsgt : 4 < s := lt_of_le_of_ne (not_lt.mp hsle) (Ne.symm hs4)
          rw [Set.indicator_of_mem (show (s, θ) ∈ Set.Ioi 0 ×ˢ Set.Ioo (-Real.pi) Real.pi from ⟨hs0, hθ⟩),
            Set.indicator_of_notMem (fun h => hsle h.1.2)]
          unfold kernelIntegrand
          rw [extend_apply_gt (by rw [norm_polarPlane hs0.le]; exact hsgt), zero_div, mul_zero]
      · rw [Set.indicator_of_notMem (fun h => hs0 h.1),
          Set.indicator_of_notMem (fun h => hs0 h.1.1)]
    · rw [Set.indicator_of_notMem (fun h => hθ h.2),
        Set.indicator_of_notMem (fun h => hθ h.2)]
  rw [hsub_eq]
  have hpol_int' : Integrable
      (fun p : ℝ × ℝ => p.1 * kernelIntegrand (extend f) (polarPlane r 0) (polarPlane p.1 p.2))
      ((volume.restrict (Set.Ioo (0 : ℝ) 4)).prod (volume.restrict (Set.Ioo (-Real.pi) Real.pi))) := by
    rw [← volume_restrict_prod]
    exact hpol_int.mono_set (Set.prod_mono Set.Ioo_subset_Ioi_self subset_rfl)
  rw [volume_restrict_prod, integral_prod _ hpol_int']
  rw [← integral_const_mul]
  refine setIntegral_congr_fun measurableSet_Ioo fun s hs => ?_
  have hs0 : 0 < s := hs.1
  have hinner : ∫ θ in Set.Ioo (-Real.pi) Real.pi,
      s * kernelIntegrand (extend f) (polarPlane r 0) (polarPlane s θ) =
      s * radVal f s * ∫ θ in Set.Ioo (-Real.pi) Real.pi,
        1 / Real.sqrt (r ^ 2 + s ^ 2 - 2 * r * s * Real.cos θ) := by
    rw [← integral_const_mul]
    refine setIntegral_congr_fun measurableSet_Ioo fun θ _ => ?_
    unfold kernelIntegrand extend
    rw [norm_polarPlane hs0.le, norm_sub_polarPlane_zero]
    ring
  rw [hinner, ← integral_Ioc_eq_integral_Ioo,
    ← intervalIntegral.integral_of_le (by linarith [Real.pi_pos])]
  unfold Kring
  have hpi : Real.pi ≠ 0 := Real.pi_pos.ne'
  field_simp [hpi]

/-- Fubini evaluation of `2π ∫_0^4 s Kring 4 s ds = 16` and integrability of `s * Kring 4 s`. -/
lemma integrableOn_and_integral_Kring_boundary :
    IntegrableOn (fun s => s * Kring 4 s) (Set.Ioo (0 : ℝ) 4) volume ∧
      2 * Real.pi * ∫ s in Set.Ioo (0 : ℝ) 4, s * Kring 4 s = 16 := by
  let g : Plane → ℝ := (Metric.closedBall (0 : Plane) 4).indicator (fun y => 1 / ‖polarPlane 4 0 - y‖)
  have hg_meas : Measurable g :=
    (measurable_const.div (continuous_const.sub continuous_id).norm.measurable).indicator
      measurableSet_closedBall
  have hg_int : Integrable g volume := by
    rw [integrable_indicator_iff measurableSet_closedBall]
    have hsub : Metric.closedBall (0 : Plane) 4 ⊆ Metric.closedBall (polarPlane 4 0) 8 := by
      intro y hy
      simp only [Metric.mem_closedBall, dist_eq_norm, sub_zero] at hy ⊢
      calc ‖y - polarPlane 4 0‖ ≤ ‖y‖ + ‖polarPlane 4 0‖ := norm_sub_le _ _
        _ ≤ 4 + 4 := by rw [norm_polarPlane (by norm_num)]; linarith
        _ = 8 := by norm_num
    have htrans : IntegrableOn (fun y : Plane => 1 / ‖polarPlane 4 0 - y‖)
        (Metric.closedBall (polarPlane 4 0) 8) volume := by
      have hmap : (fun z : Plane => polarPlane 4 0 - z) '' Metric.closedBall (0 : Plane) 8 =
          Metric.closedBall (polarPlane 4 0) 8 := by
        ext y; simp only [Set.mem_image, Metric.mem_closedBall, dist_eq_norm, sub_zero]
        constructor
        · rintro ⟨z, hz, rfl⟩; simpa [norm_sub_rev] using hz
        · intro hy; refine ⟨polarPlane 4 0 - y, ?_, sub_sub_cancel _ _⟩; simpa [norm_sub_rev] using hy
      rw [← hmap, (mp_sub_left (polarPlane 4 0)).integrableOn_image
        (Homeomorph.subLeft (polarPlane 4 0)).toMeasurableEquiv.measurableEmbedding]
      exact (integrableOn_inv_norm_closedBall 8 (by norm_num)).congr_fun
        (fun z _ => by simp [sub_sub_cancel]) measurableSet_closedBall
    exact htrans.mono_set hsub
  have hpol_int : IntegrableOn (fun p : ℝ × ℝ => p.1 * g (polarPlane p.1 p.2))
      (Set.Ioo (0 : ℝ) 4 ×ˢ Set.Ioo (-Real.pi) Real.pi) volume :=
    ((integrable_plane_iff_polar hg_meas).mp hg_int).mono_set
      (Set.prod_mono Set.Ioo_subset_Ioi_self subset_rfl)
  change Integrable _ _ at hpol_int
  rw [volume_restrict_prod] at hpol_int
  have hint_inner := hpol_int.integral_prod_left
  have hinner_eq : ∀ s ∈ Set.Ioo (0 : ℝ) 4,
      (∫ θ in Set.Ioo (-Real.pi) Real.pi, s * g (polarPlane s θ)) = 2 * Real.pi * (s * Kring 4 s) := by
    intro s hs
    have heq : ∀ θ ∈ Set.Ioo (-Real.pi) Real.pi,
        s * g (polarPlane s θ) =
          s * (1 / Real.sqrt (4 ^ 2 + s ^ 2 - 2 * 4 * s * Real.cos θ)) := by
      intro θ _
      have hmem : polarPlane s θ ∈ Metric.closedBall (0 : Plane) 4 := by
        simp [Metric.mem_closedBall, dist_zero_right, norm_polarPlane hs.1.le, hs.2.le]
      dsimp [g]
      rw [Set.indicator_of_mem hmem, norm_sub_polarPlane_zero]
    rw [setIntegral_congr_fun measurableSet_Ioo heq, integral_const_mul,
      ← integral_Ioc_eq_integral_Ioo,
      ← intervalIntegral.integral_of_le (by linarith [Real.pi_pos])]
    unfold Kring
    have hpi : Real.pi ≠ 0 := Real.pi_pos.ne'
    field_simp [hpi]
  have hint_s : IntegrableOn (fun s => 2 * Real.pi * (s * Kring 4 s)) (Set.Ioo (0 : ℝ) 4) volume :=
    IntegrableOn.congr_fun hint_inner (fun s hs => hinner_eq s hs) measurableSet_Ioo
  have hint_s' : IntegrableOn (fun s => s * Kring 4 s) (Set.Ioo (0 : ℝ) 4) volume := by
    have h2pi : (2 * Real.pi) ≠ 0 := by positivity
    exact IntegrableOn.congr_fun (hint_s.const_mul (2 * Real.pi)⁻¹)
      (fun s _ => inv_mul_cancel_left₀ h2pi _) measurableSet_Ioo
  refine ⟨hint_s', ?_⟩
  have h16 : ∫ y : Plane, g y = 16 := by
    dsimp [g]
    rw [integral_indicator measurableSet_closedBall,
      integral_inv_norm_sub_boundary_closedBall (by norm_num : (0 : ℝ) < 4)]
    norm_num
  rw [← h16, integral_plane_polar]
  have hsub_eq : ∫ p in Set.Ioi (0 : ℝ) ×ˢ Set.Ioo (-Real.pi) Real.pi, p.1 * g (polarPlane p.1 p.2) =
      ∫ p in Set.Ioo (0 : ℝ) 4 ×ˢ Set.Ioo (-Real.pi) Real.pi, p.1 * g (polarPlane p.1 p.2) := by
    symm
    rw [← integral_indicator (measurableSet_Ioo.prod measurableSet_Ioo),
      ← integral_indicator (measurableSet_Ioi.prod measurableSet_Ioo)]
    refine integral_congr_ae ?_
    have h4null : volume (({(4 : ℝ)} : Set ℝ) ×ˢ (Set.univ : Set ℝ)) = 0 := by
      rw [Measure.volume_eq_prod, Measure.prod_prod]; simp
    have hae : ∀ᵐ p : ℝ × ℝ, p.1 ≠ 4 := by
      rw [ae_iff]
      refine measure_mono_null (fun p hp => ?_) h4null
      simp only [Set.mem_ofPred_eq, not_not] at hp
      exact ⟨hp, trivial⟩
    filter_upwards [hae] with ⟨s, θ⟩ hs4
    by_cases hθ : θ ∈ Set.Ioo (-Real.pi) Real.pi
    · by_cases hs0 : 0 < s
      · by_cases hsle : s < 4
        · rw [Set.indicator_of_mem (show (s, θ) ∈ Set.Ioo 0 4 ×ˢ Set.Ioo (-Real.pi) Real.pi from ⟨⟨hs0, hsle⟩, hθ⟩),
            Set.indicator_of_mem (show (s, θ) ∈ Set.Ioi 0 ×ˢ Set.Ioo (-Real.pi) Real.pi from ⟨hs0, hθ⟩)]
        · have hsgt : 4 < s := lt_of_le_of_ne (not_lt.mp hsle) (Ne.symm hs4)
          rw [Set.indicator_of_notMem (fun h => hsle h.1.2),
            Set.indicator_of_mem (show (s, θ) ∈ Set.Ioi 0 ×ˢ Set.Ioo (-Real.pi) Real.pi from ⟨hs0, hθ⟩)]
          have hnot : polarPlane s θ ∉ Metric.closedBall (0 : Plane) 4 := by
            simp [Metric.mem_closedBall, dist_zero_right, norm_polarPlane hs0.le, not_le.mpr hsgt]
          dsimp [g]; rw [Set.indicator_of_notMem hnot, mul_zero]
      · rw [Set.indicator_of_notMem (fun h => hs0 h.1.1),
          Set.indicator_of_notMem (fun h => hs0 h.1)]
    · rw [Set.indicator_of_notMem (fun h => hθ h.2),
        Set.indicator_of_notMem (fun h => hθ h.2)]
  rw [hsub_eq, volume_restrict_prod, integral_prod _ hpol_int]
  rw [setIntegral_congr_fun measurableSet_Ioo hinner_eq, integral_const_mul]

lemma continuous_polarPlane_zero : Continuous (fun r : ℝ => polarPlane r 0) := by
  have heq : (fun r : ℝ => polarPlane r 0) = fun r : ℝ => r • polarPlane 1 0 := by
    funext r
    ext i; fin_cases i <;>
      simp [polarPlane, planeMeasEquiv_symm_apply_zero, planeMeasEquiv_symm_apply_one]
  rw [heq]
  exact continuous_id.smul continuous_const

lemma radVal_continuousOn (f : RadSpace) : ContinuousOn (radVal f) (Set.Icc 0 4) := by
  let clamp : ℝ → I4 :=
    fun r => ⟨min (max r 0) 4, le_min (le_max_right _ _) (by norm_num), min_le_right _ _⟩
  have hclamp : Continuous clamp :=
    Continuous.subtype_mk ((continuous_id.max continuous_const).min continuous_const) _
  have heq : Set.EqOn (radVal f) (fun r => f (clamp r)) (Set.Icc 0 4) := by
    intro r hr
    rw [radVal_of_mem f hr]
    congr 1; ext; dsimp [clamp]
    rw [max_eq_left hr.1, min_eq_left hr.2]
  exact (f.continuous.comp hclamp).continuousOn.congr heq

/-- Boundary potential upper bound for `f ∈ K`: `-potential (extend f) x < 1 / 10` for `‖x‖ ≥ 4`. -/
lemma neg_potential_boundary_lt {f : RadSpace} (hf : f ∈ K) :
    -potential (extend f) (polarPlane 4 0) < 1 / 10 := by
  have hpi3 : (3 : ℝ) < Real.pi := Real.pi_gt_three
  have hpi0 : 0 < Real.pi := Real.pi_pos
  have hf4 : f ⟨4, by norm_num⟩ = 0 := hf.2.2.1
  have hK4 := integrableOn_and_integral_Kring_boundary
  let w : ℝ → ℝ := fun s => 2 * Real.pi * s
  have hw_nn : ∀ s ∈ Set.Ioo (0 : ℝ) 4, 0 ≤ w s := fun s hs => by
    have hs0 : 0 < s := hs.1
    dsimp [w]; positivity
  have hf_anti : AntitoneOn (radVal f) (Set.Ioo (0 : ℝ) 4) := by
    intro s₁ hs₁ s₂ hs₂ h12
    rw [radVal_of_mem f ⟨hs₁.1.le, hs₁.2.le⟩, radVal_of_mem f ⟨hs₂.1.le, hs₂.2.le⟩]
    exact hf.2.2.2.1 h12
  have hg_mono : MonotoneOn (Kring 4) (Set.Ioo (0 : ℝ) 4) :=
    (Kring_monotoneOn (by norm_num : (0 : ℝ) < 4)).mono Set.Ioo_subset_Ico_self
  have hw_int : IntegrableOn w (Set.Ioo (0 : ℝ) 4) volume :=
    (continuous_const.mul continuous_id).integrableOn_Icc.mono_set Set.Ioo_subset_Icc_self
  have hwf_int : IntegrableOn (fun s => w s * radVal f s) (Set.Ioo (0 : ℝ) 4) volume :=
    (((continuous_const.mul continuous_id).continuousOn.mul (radVal_continuousOn f)).integrableOn_Icc).mono_set
      Set.Ioo_subset_Icc_self
  have hwg_int : IntegrableOn (fun s => w s * Kring 4 s) (Set.Ioo (0 : ℝ) 4) volume :=
    IntegrableOn.congr_fun (hK4.1.const_mul (2 * Real.pi)) (fun s _ => by dsimp [w]; ring) measurableSet_Ioo
  have hwfg_int : IntegrableOn (fun s => w s * radVal f s * Kring 4 s) (Set.Ioo (0 : ℝ) 4) volume := by
    have hmeas_f : AEStronglyMeasurable (radVal f) (volume.restrict (Set.Ioo (0 : ℝ) 4)) :=
      ((radVal_continuousOn f).mono Set.Ioo_subset_Icc_self).aestronglyMeasurable measurableSet_Ioo
    have hmeas : AEStronglyMeasurable (fun s => w s * radVal f s * Kring 4 s)
        (volume.restrict (Set.Ioo (0 : ℝ) 4)) := by
      have heq : (fun s => w s * radVal f s * Kring 4 s) = fun s => radVal f s * (w s * Kring 4 s) := by
        funext s; ring
      rw [heq]
      exact hmeas_f.mul hwg_int.aestronglyMeasurable
    refine (hwg_int.const_mul C0).mono' hmeas ?_
    filter_upwards [ae_restrict_mem measurableSet_Ioo] with s hs
    have hKnn : 0 ≤ Kring 4 s := le_trans (by norm_num) (Kring_ge_inv_of_lt (by norm_num) hs.1.le hs.2)
    have hfnn : 0 ≤ radVal f s := by
      rw [radVal_of_mem f ⟨hs.1.le, hs.2.le⟩]; exact hf.1 _
    have hfle : radVal f s ≤ C0 := by
      rw [radVal_of_mem f ⟨hs.1.le, hs.2.le⟩]; exact hf.2.1 _
    rw [Real.norm_eq_abs, abs_of_nonneg (mul_nonneg (mul_nonneg (hw_nn s hs) hfnn) hKnn)]
    have hwnn : 0 ≤ w s * Kring 4 s := mul_nonneg (hw_nn s hs) hKnn
    calc w s * radVal f s * Kring 4 s = radVal f s * (w s * Kring 4 s) := by ring
      _ ≤ C0 * (w s * Kring 4 s) := mul_le_mul_of_nonneg_right hfle hwnn
  have hcheb := chebyshev_antitone_monotone_Ioo hw_nn hf_anti hg_mono hw_int hwf_int hwg_int hwfg_int
  have hIw : ∫ s in Set.Ioo (0 : ℝ) 4, w s = 16 * Real.pi := by
    rw [← integral_Ioc_eq_integral_Ioo, ← intervalIntegral.integral_of_le (by norm_num : (0 : ℝ) ≤ 4)]
    dsimp [w]
    rw [intervalIntegral.integral_const_mul, integral_id]
    ring
  have hIwf : ∫ s in Set.Ioo (0 : ℝ) 4, w s * radVal f s = diskMass := by
    have h1 : (fun s => w s * radVal f s) = fun s => 2 * Real.pi * (s * radVal f s) := by
      funext s; dsimp [w]; ring
    rw [h1, integral_const_mul, ← extend_mass_eq_Ioo, hf.2.2.2.2.1]
  have hIwg : ∫ s in Set.Ioo (0 : ℝ) 4, w s * Kring 4 s = 16 := by
    have h1 : (fun s => w s * Kring 4 s) = fun s => 2 * Real.pi * (s * Kring 4 s) := by
      funext s; dsimp [w]; ring
    rw [h1, integral_const_mul, hK4.2]
  have hIwfg : ∫ s in Set.Ioo (0 : ℝ) 4, w s * radVal f s * Kring 4 s =
      -potential (extend f) (polarPlane 4 0) := by
    have h1 : (fun s => w s * radVal f s * Kring 4 s) =
        fun s => 2 * Real.pi * (s * radVal f s * Kring 4 s) := by
      funext s; dsimp [w]; ring
    rw [h1, integral_const_mul, ← neg_potential_eq_kring_integral hf4 (by norm_num)]
  rw [hIw, hIwf, hIwg, hIwfg] at hcheb
  unfold diskMass at hcheb
  nlinarith

lemma neg_potential_outer_lt {f : RadSpace} (hf : f ∈ K) {x : Plane} (hx : 4 ≤ ‖x‖) :
    -potential (extend f) x < 1 / 10 := by
  have hrad := potential_radial_of_radial (extend_radial f) x (polarPlane ‖x‖ 0)
    (by rw [norm_polarPlane (norm_nonneg x)])
  have hanti := potential_antitone_of_radial_antitone (K_antitone_plane hf)
    (extend_kernelIntegrable hf.2.2.1) (by norm_num : (0 : ℝ) ≤ 4) hx
  rw [hrad]
  exact lt_of_le_of_lt hanti (neg_potential_boundary_lt hf)

/-- Core potential lower bound for `f ∈ K`: `-potential (extend f) (polarPlane r 0) ≥ diskMass * (8 - r) / 16`. -/
lemma neg_potential_core_ge {f : RadSpace} (hf : f ∈ K) {r : ℝ} (hr0 : 0 ≤ r) (hr4 : r ≤ 4) :
    diskMass * (8 - r) / 16 ≤ -potential (extend f) (polarPlane r 0) := by
  have hf4 : f ⟨4, by norm_num⟩ = 0 := hf.2.2.1
  let w : ℝ → ℝ := fun s => 2 * Real.pi * s
  let g : ℝ → ℝ := fun s => 1 / max r s
  have hw_nn : ∀ s ∈ Set.Ioo (0 : ℝ) 4, 0 ≤ w s := fun s hs => by
    have hs0 : 0 < s := hs.1; dsimp [w]; positivity
  have hf_anti : AntitoneOn (radVal f) (Set.Ioo (0 : ℝ) 4) := by
    intro s₁ hs₁ s₂ hs₂ h12
    rw [radVal_of_mem f ⟨hs₁.1.le, hs₁.2.le⟩, radVal_of_mem f ⟨hs₂.1.le, hs₂.2.le⟩]
    exact hf.2.2.2.1 h12
  have hg_anti : AntitoneOn g (Set.Ioo (0 : ℝ) 4) := by
    intro s₁ hs₁ s₂ hs₂ h12
    dsimp [g]
    have hp1 : 0 < max r s₁ := lt_of_lt_of_le hs₁.1 (le_max_right _ _)
    exact one_div_le_one_div_of_le hp1 (max_le_max_left r h12)
  have hw_int : IntegrableOn w (Set.Ioo (0 : ℝ) 4) volume :=
    (continuous_const.mul continuous_id).integrableOn_Icc.mono_set Set.Ioo_subset_Icc_self
  have hwf_int : IntegrableOn (fun s => w s * radVal f s) (Set.Ioo (0 : ℝ) 4) volume :=
    (((continuous_const.mul continuous_id).continuousOn.mul (radVal_continuousOn f)).integrableOn_Icc).mono_set
      Set.Ioo_subset_Icc_self
  have hwg_int : IntegrableOn (fun s => w s * g s) (Set.Ioo (0 : ℝ) 4) volume := by
    have hmeas : Measurable (fun s => w s * g s) :=
      (measurable_const.mul measurable_id).mul (measurable_const.div (measurable_const.max measurable_id))
    refine (integrableOn_const (C := 2 * Real.pi) (hs := measure_Ioo_lt_top.ne)).mono'
      hmeas.aestronglyMeasurable ?_
    filter_upwards [ae_restrict_mem measurableSet_Ioo] with s hs
    have hs0 : 0 < s := hs.1
    have hmax : s ≤ max r s := le_max_right r s
    have hpos : 0 < max r s := lt_of_lt_of_le hs0 hmax
    dsimp [w, g]
    rw [abs_of_nonneg (by positivity)]
    calc 2 * Real.pi * s * (1 / max r s) = 2 * Real.pi * (s / max r s) := by ring
      _ ≤ 2 * Real.pi * 1 := mul_le_mul_of_nonneg_left ((div_le_one hpos).mpr hmax) (by positivity)
      _ = 2 * Real.pi := mul_one _
  have hwfg_int : IntegrableOn (fun s => w s * radVal f s * g s) (Set.Ioo (0 : ℝ) 4) volume := by
    have hmeas_f : AEStronglyMeasurable (radVal f) (volume.restrict (Set.Ioo (0 : ℝ) 4)) :=
      ((radVal_continuousOn f).mono Set.Ioo_subset_Icc_self).aestronglyMeasurable measurableSet_Ioo
    have hmeas : AEStronglyMeasurable (fun s => w s * radVal f s * g s)
        (volume.restrict (Set.Ioo (0 : ℝ) 4)) := by
      have heq : (fun s => w s * radVal f s * g s) = fun s => radVal f s * (w s * g s) := by
        funext s; ring
      rw [heq]
      exact hmeas_f.mul hwg_int.aestronglyMeasurable
    refine (hwg_int.const_mul C0).mono' hmeas ?_
    filter_upwards [ae_restrict_mem measurableSet_Ioo] with s hs
    have hfnn : 0 ≤ radVal f s := by
      rw [radVal_of_mem f ⟨hs.1.le, hs.2.le⟩]; exact hf.1 _
    have hfle : radVal f s ≤ C0 := by
      rw [radVal_of_mem f ⟨hs.1.le, hs.2.le⟩]; exact hf.2.1 _
    have hgnn : 0 ≤ g s := by dsimp [g]; positivity
    rw [Real.norm_eq_abs, abs_of_nonneg (mul_nonneg (mul_nonneg (hw_nn s hs) hfnn) hgnn)]
    calc w s * radVal f s * g s = radVal f s * (w s * g s) := by ring
      _ ≤ C0 * (w s * g s) := mul_le_mul_of_nonneg_right hfle (mul_nonneg (hw_nn s hs) hgnn)
  have hcheb := chebyshev_antitone_antitone_Ioo hw_nn hf_anti hg_anti hw_int hwf_int hwg_int hwfg_int
  have hIw : ∫ s in Set.Ioo (0 : ℝ) 4, w s = 16 * Real.pi := by
    rw [← integral_Ioc_eq_integral_Ioo, ← intervalIntegral.integral_of_le (by norm_num : (0 : ℝ) ≤ 4)]
    dsimp [w]; rw [intervalIntegral.integral_const_mul, integral_id]; ring
  have hIwf : ∫ s in Set.Ioo (0 : ℝ) 4, w s * radVal f s = diskMass := by
    have h1 : (fun s => w s * radVal f s) = fun s => 2 * Real.pi * (s * radVal f s) := by
      funext s; dsimp [w]; ring
    rw [h1, integral_const_mul, ← extend_mass_eq_Ioo, hf.2.2.2.2.1]
  have hIwg : ∫ s in Set.Ioo (0 : ℝ) 4, w s * g s = Real.pi * (8 - r) := by
    have hdisk := integral_inv_max_closedBall hr0 hr4
    rw [← integral_indicator measurableSet_closedBall] at hdisk
    let g4 : ℝ → ℝ := fun s => if s ≤ 4 then 1 / max r s else 0
    have hrad : (Metric.closedBall (0 : Plane) 4).indicator (fun y => 1 / max r ‖y‖) =
        fun y => g4 ‖y‖ := by
      funext y; dsimp [g4]
      by_cases hy : y ∈ Metric.closedBall (0 : Plane) 4
      · have hle : ‖y‖ ≤ 4 := by simpa [Metric.mem_closedBall, dist_zero_right] using hy
        rw [Set.indicator_of_mem hy, if_pos hle]
      · have hgt : ¬ ‖y‖ ≤ 4 := by simpa [Metric.mem_closedBall, dist_zero_right] using hy
        rw [Set.indicator_of_notMem hy, if_neg hgt]
    rw [hrad, integral_plane_radial_of_supp g4 4 (by norm_num) (fun s hs => if_neg (not_le.mpr hs)),
      intervalIntegral.integral_of_le (by norm_num : (0 : ℝ) ≤ 4),
      integral_Ioc_eq_integral_Ioo, ← integral_const_mul] at hdisk
    have hcongr : ∀ s ∈ Set.Ioo (0 : ℝ) 4, 2 * Real.pi * (s * g4 s) = w s * g s := by
      intro s hs; dsimp [w, g, g4]; rw [if_pos hs.2.le]; ring
    rw [setIntegral_congr_fun measurableSet_Ioo hcongr] at hdisk
    linarith
  have hK_int : IntegrableOn (fun s => w s * radVal f s * Kring r s) (Set.Ioo (0 : ℝ) 4) volume := by
    have hint_ker : Integrable (kernelIntegrand (extend f) (polarPlane r 0)) volume :=
      extend_kernelIntegrable hf4 (polarPlane r 0)
    have hmeas_ker : Measurable (kernelIntegrand (extend f) (polarPlane r 0)) :=
      (extend_continuous hf4).measurable.div (continuous_const.sub continuous_id).norm.measurable
    have hpol : IntegrableOn
        (fun p : ℝ × ℝ => p.1 * kernelIntegrand (extend f) (polarPlane r 0) (polarPlane p.1 p.2))
        (Set.Ioo (0 : ℝ) 4 ×ˢ Set.Ioo (-Real.pi) Real.pi) volume :=
      ((integrable_plane_iff_polar hmeas_ker).mp hint_ker).mono_set
        (Set.prod_mono Set.Ioo_subset_Ioi_self subset_rfl)
    change Integrable _ _ at hpol
    rw [volume_restrict_prod] at hpol
    have hinner := hpol.integral_prod_left
    refine IntegrableOn.congr_fun hinner (fun s hs => ?_) measurableSet_Ioo
    have heq : ∫ θ in Set.Ioo (-Real.pi) Real.pi,
        s * kernelIntegrand (extend f) (polarPlane r 0) (polarPlane s θ) =
        w s * radVal f s * Kring r s := by
      have h1 : ∀ θ ∈ Set.Ioo (-Real.pi) Real.pi,
          s * kernelIntegrand (extend f) (polarPlane r 0) (polarPlane s θ) =
            (s * radVal f s) * (1 / Real.sqrt (r ^ 2 + s ^ 2 - 2 * r * s * Real.cos θ)) := by
        intro θ _
        unfold kernelIntegrand extend
        rw [norm_polarPlane hs.1.le, norm_sub_polarPlane_zero]
        ring
      rw [setIntegral_congr_fun measurableSet_Ioo h1, integral_const_mul,
        ← integral_Ioc_eq_integral_Ioo,
        ← intervalIntegral.integral_of_le (by linarith [Real.pi_pos])]
      unfold Kring; dsimp [w]
      have hpi : Real.pi ≠ 0 := Real.pi_pos.ne'
      field_simp [hpi]
    exact heq
  have hcmp : ∫ s in Set.Ioo (0 : ℝ) 4, w s * radVal f s * g s ≤
      -potential (extend f) (polarPlane r 0) := by
    rw [neg_potential_eq_kring_integral hf4 hr0, ← integral_const_mul]
    have h1 : (fun s => 2 * Real.pi * (s * radVal f s * Kring r s)) =
        fun s => w s * radVal f s * Kring r s := by funext s; dsimp [w]; ring
    rw [h1]
    refine integral_mono_ae hwfg_int hK_int ?_
    have hsing : volume ({r} : Set ℝ) = 0 := Real.volume_singleton
    have hae_ne : ∀ᵐ s ∂(volume.restrict (Set.Ioo (0 : ℝ) 4)), s ≠ r := by
      rw [ae_restrict_iff' measurableSet_Ioo, ae_iff]
      refine measure_mono_null (fun s hs => ?_) hsing
      simp only [Set.mem_ofPred_eq, not_imp, not_ne_iff] at hs
      exact hs.2
    filter_upwards [ae_restrict_mem measurableSet_Ioo, hae_ne] with s hs hne
    have hfnn : 0 ≤ radVal f s := by
      rw [radVal_of_mem f ⟨hs.1.le, hs.2.le⟩]; exact hf.1 _
    exact mul_le_mul_of_nonneg_left (Kring_ge_inv_max hr0 hs.1 (Ne.symm hne))
      (mul_nonneg (hw_nn s hs) hfnn)
  rw [hIw, hIwf, hIwg] at hcheb
  have hpi : 0 < Real.pi := Real.pi_pos
  nlinarith

lemma neg_potential_core_ge_const {f : RadSpace} (hf : f ∈ K) {x : Plane} (hx : ‖x‖ ≤ 1 / 2) :
    (9 : ℝ) / 64 ≤ -potential (extend f) x := by
  have hrad := potential_radial_of_radial (extend_radial f) x (polarPlane ‖x‖ 0)
    (by rw [norm_polarPlane (norm_nonneg x)])
  rw [hrad]
  have h := neg_potential_core_ge hf (norm_nonneg x) (by linarith)
  unfold diskMass at h
  linarith

/-- Uniform `L^∞` upper bound on `-potential (extend f) x` for `f ∈ K`. -/
lemma neg_potential_le_1050 {f : RadSpace} (hf : f ∈ K) (x : Plane) :
    -potential (extend f) x ≤ 1050 := by
  let δ : ℝ := 1 / 150
  have hδ : 0 < δ := by norm_num [δ]
  let B : Set Plane := Metric.closedBall x δ
  have hB_meas : MeasurableSet B := measurableSet_closedBall
  have hint_ker : Integrable (kernelIntegrand (extend f) x) volume :=
    extend_kernelIntegrable hf.2.2.1 x
  unfold potential
  simp only [neg_neg]
  rw [← integral_add_compl hB_meas hint_ker]
  have hpart1 : ∫ y in B, kernelIntegrand (extend f) x y ≤ C0 * (2 * Real.pi * δ) := by
    have hmap : (fun z : Plane => x - z) '' Metric.closedBall (0 : Plane) δ = B := by
      ext y; simp only [Set.mem_image, Metric.mem_closedBall, dist_eq_norm, sub_zero, B]
      constructor
      · rintro ⟨z, hz, rfl⟩; simpa [norm_sub_rev] using hz
      · intro hy; refine ⟨x - y, ?_, sub_sub_cancel _ _⟩; simpa [norm_sub_rev] using hy
    have hmp := mp_sub_left x
    have hemb := (Homeomorph.subLeft x).toMeasurableEquiv.measurableEmbedding
    have hint_inv : IntegrableOn (fun y : Plane => C0 * (1 / ‖x - y‖)) B volume := by
      rw [← hmap, hmp.integrableOn_image hemb]
      exact IntegrableOn.congr_fun ((integrableOn_inv_norm_closedBall δ hδ.le).const_mul C0)
        (fun z _ => by simp [sub_sub_cancel]) measurableSet_closedBall
    have hle : ∫ y in B, kernelIntegrand (extend f) x y ≤ ∫ y in B, C0 * (1 / ‖x - y‖) := by
      refine setIntegral_mono_on hint_ker.integrableOn hint_inv hB_meas fun y _ => ?_
      unfold kernelIntegrand
      rw [mul_one_div]
      exact div_le_div_of_nonneg_right (K_le_C0 hf y) (norm_nonneg _)
    have heval : ∫ y in B, C0 * (1 / ‖x - y‖) = C0 * (2 * Real.pi * δ) := by
      rw [integral_const_mul, ← hmap, hmp.setIntegral_image_emb hemb]
      have h0 : ∫ z in Metric.closedBall (0 : Plane) δ, 1 / ‖x - (x - z)‖ = 2 * Real.pi * δ := by
        simp only [sub_sub_cancel]
        exact integral_inv_norm_closedBall δ hδ.le
      rw [h0]
    exact le_trans hle heval.le
  have hpart2 : ∫ y in Bᶜ, kernelIntegrand (extend f) x y ≤ diskMass / δ := by
    have hint_ext : Integrable (extend f) volume := extend_integrable hf.2.2.1
    have hle : ∫ y in Bᶜ, kernelIntegrand (extend f) x y ≤ ∫ y in Bᶜ, extend f y / δ := by
      refine setIntegral_mono_on hint_ker.integrableOn (hint_ext.div_const δ).integrableOn
        hB_meas.compl fun y hy => ?_
      have hgt : δ < ‖x - y‖ := by
        simp only [Set.mem_compl_iff, B, Metric.mem_closedBall, dist_eq_norm, not_le] at hy
        rwa [norm_sub_rev] at hy
      exact div_le_div_of_nonneg_left (K_nonneg hf y) hδ hgt.le
    have hsub : ∫ y in Bᶜ, extend f y / δ ≤ ∫ y : Plane, extend f y / δ :=
      setIntegral_le_integral (hint_ext.div_const δ)
        (Filter.Eventually.of_forall fun y => div_nonneg (K_nonneg hf y) hδ.le)
    have htot : ∫ y : Plane, extend f y / δ = diskMass / δ := by
      rw [integral_div, hf.2.2.2.2.1]
    linarith
  have hpi_lt : Real.pi < 3.15 := Real.pi_lt_d2
  unfold C0 at hpart1
  unfold diskMass at hpart2
  dsimp [δ] at hpart1 hpart2
  linarith

/-- Elementary 1/2-Hölder kernel inequality:
`|1/a - 1/b| ≤ √|a - b| * (1 / a^(3/2) + 1 / b^(3/2))` for all `a, b > 0`. -/
lemma abs_inv_sub_inv_le_sqrt {a b : ℝ} (ha : 0 < a) (hb : 0 < b) :
    |1 / a - 1 / b| ≤ Real.sqrt |a - b| * (1 / a ^ (3 / 2 : ℝ) + 1 / b ^ (3 / 2 : ℝ)) := by
  have hmain : ∀ {u v : ℝ}, 0 < u → u ≤ v →
      1 / u - 1 / v ≤ Real.sqrt (v - u) * (1 / u ^ (3 / 2 : ℝ)) := by
    intro u v hu huv
    have hv : 0 < v := lt_of_lt_of_le hu huv
    have h1 : 1 / u - 1 / v = (v - u) / (u * v) := by field_simp [hu.ne', hv.ne']
    have h2 : v - u = Real.sqrt (v - u) * Real.sqrt (v - u) :=
      (Real.mul_self_sqrt (sub_nonneg.mpr huv)).symm
    have h3 : Real.sqrt (v - u) ≤ Real.sqrt v := Real.sqrt_le_sqrt (by linarith)
    have h4 : u ^ (3 / 2 : ℝ) = u * Real.sqrt u := by
      have : (3 / 2 : ℝ) = 1 + 1 / 2 := by norm_num
      rw [this, Real.rpow_add hu, Real.rpow_one, ← Real.sqrt_eq_rpow]
    have h5 : Real.sqrt u ≤ Real.sqrt v := Real.sqrt_le_sqrt huv
    rw [h1, h4]
    calc (v - u) / (u * v)
        = (Real.sqrt (v - u) * Real.sqrt (v - u)) / (u * v) := by rw [← h2]
      _ = Real.sqrt (v - u) * (Real.sqrt (v - u) / (u * v)) := by ring
      _ ≤ Real.sqrt (v - u) * (Real.sqrt v / (u * v)) := by
          gcongr
      _ = Real.sqrt (v - u) * (1 / (u * Real.sqrt v)) := by
          congr 1
          have hsq : Real.sqrt v * Real.sqrt v = v := Real.mul_self_sqrt hv.le
          have hsvp : 0 < Real.sqrt v := Real.sqrt_pos.mpr hv
          field_simp [hu.ne', hv.ne', hsvp.ne']
          linarith
      _ ≤ Real.sqrt (v - u) * (1 / (u * Real.sqrt u)) := by
          gcongr
  rcases le_total a b with hab | hba
  · have hpos : 0 ≤ 1 / a - 1 / b := sub_nonneg.mpr (one_div_le_one_div_of_le ha hab)
    rw [abs_of_nonneg hpos, abs_sub_comm, abs_of_nonneg (sub_nonneg.mpr hab)]
    calc 1 / a - 1 / b ≤ Real.sqrt (b - a) * (1 / a ^ (3 / 2 : ℝ)) := hmain ha hab
      _ ≤ Real.sqrt (b - a) * (1 / a ^ (3 / 2 : ℝ) + 1 / b ^ (3 / 2 : ℝ)) := by
          gcongr; linarith [show (0 : ℝ) ≤ 1 / b ^ (3 / 2 : ℝ) by positivity]
  · have hpos : 0 ≤ 1 / b - 1 / a := sub_nonneg.mpr (one_div_le_one_div_of_le hb hba)
    rw [abs_sub_comm, abs_of_nonneg hpos, abs_of_nonneg (sub_nonneg.mpr hba)]
    calc 1 / b - 1 / a ≤ Real.sqrt (a - b) * (1 / b ^ (3 / 2 : ℝ)) := hmain hb hba
      _ ≤ Real.sqrt (a - b) * (1 / a ^ (3 / 2 : ℝ) + 1 / b ^ (3 / 2 : ℝ)) := by
          gcongr; linarith [show (0 : ℝ) ≤ 1 / a ^ (3 / 2 : ℝ) by positivity]

/-- 1/2-Hölder continuity of the potential on `closedBall 0 4` for `f ∈ K`. -/
lemma neg_potential_holder {f : RadSpace} (hf : f ∈ K)
    {x₁ x₂ : Plane} (hx₁ : ‖x₁‖ ≤ 4) (hx₂ : ‖x₂‖ ≤ 4) :
    |(-potential (extend f) x₁) - (-potential (extend f) x₂)| ≤
      80 * C0 * Real.sqrt ‖x₁ - x₂‖ := by
  have hint1 := extend_kernelIntegrable hf.2.2.1 x₁
  have hint2 := extend_kernelIntegrable hf.2.2.1 x₂
  unfold potential
  simp only [neg_neg]
  rw [← integral_sub hint1 hint2]
  let g1 : Plane → ℝ := (Metric.closedBall x₁ 8).indicator (fun y => 1 / ‖x₁ - y‖ ^ (3 / 2 : ℝ))
  let g2 : Plane → ℝ := (Metric.closedBall x₂ 8).indicator (fun y => 1 / ‖x₂ - y‖ ^ (3 / 2 : ℝ))
  have hg_int_eval : ∀ x : Plane,
      Integrable ((Metric.closedBall x 8).indicator (fun y => 1 / ‖x - y‖ ^ (3 / 2 : ℝ))) volume ∧
      (∫ y : Plane, (Metric.closedBall x 8).indicator (fun y => 1 / ‖x - y‖ ^ (3 / 2 : ℝ)) y) =
        4 * Real.pi * Real.sqrt 8 := by
    intro x
    have hmap : (fun z : Plane => x - z) '' Metric.closedBall (0 : Plane) 8 =
        Metric.closedBall x 8 := by
      ext y; simp only [Set.mem_image, Metric.mem_closedBall, dist_eq_norm, sub_zero]
      constructor
      · rintro ⟨z, hz, rfl⟩; simpa [norm_sub_rev] using hz
      · intro hy; refine ⟨x - y, ?_, sub_sub_cancel _ _⟩; simpa [norm_sub_rev] using hy
    have hmp := mp_sub_left x
    have hemb := (Homeomorph.subLeft x).toMeasurableEquiv.measurableEmbedding
    constructor
    · rw [integrable_indicator_iff measurableSet_closedBall, ← hmap, hmp.integrableOn_image hemb]
      exact (integrableOn_inv_norm_rpow_closedBall 8 (by norm_num)).congr_fun
        (fun z _ => by simp [sub_sub_cancel]) measurableSet_closedBall
    · rw [integral_indicator measurableSet_closedBall, ← hmap, hmp.setIntegral_image_emb hemb]
      simpa [sub_sub_cancel] using integral_inv_norm_rpow_closedBall 8 (by norm_num)
  have h1 := hg_int_eval x₁
  have h2 := hg_int_eval x₂
  have hdom_int : Integrable (fun y => C0 * Real.sqrt ‖x₁ - x₂‖ * (g1 y + g2 y)) volume :=
    (h1.1.add h2.1).const_mul _
  have hae_ne : ∀ᵐ y : Plane, y ≠ x₁ ∧ y ≠ x₂ := by
    have hnull : volume ({x₁, x₂} : Set Plane) = 0 := by
      rw [← Set.singleton_union, measure_union_null_iff]
      exact ⟨measure_singleton x₁, measure_singleton x₂⟩
    rw [ae_iff]
    refine measure_mono_null (fun y hy => ?_) hnull
    simp only [Set.mem_ofPred_eq, not_and_or, not_ne_iff] at hy
    simpa [Set.mem_insert_iff, Set.mem_singleton_iff] using hy
  have hle_int : ∫ y : Plane, ‖kernelIntegrand (extend f) x₁ y - kernelIntegrand (extend f) x₂ y‖ ≤
      ∫ y : Plane, C0 * Real.sqrt ‖x₁ - x₂‖ * (g1 y + g2 y) := by
    refine integral_mono_ae (hint1.sub hint2).norm hdom_int ?_
    filter_upwards [hae_ne] with y ⟨hy1, hy2⟩
    rw [Real.norm_eq_abs]
    by_cases hy : ‖y‖ ≤ 4
    · have hm1 : y ∈ Metric.closedBall x₁ 8 := by
        simp only [Metric.mem_closedBall, dist_eq_norm]
        calc ‖y - x₁‖ ≤ ‖y‖ + ‖x₁‖ := norm_sub_le _ _
          _ ≤ 4 + 4 := by linarith
          _ = 8 := by norm_num
      have hm2 : y ∈ Metric.closedBall x₂ 8 := by
        simp only [Metric.mem_closedBall, dist_eq_norm]
        calc ‖y - x₂‖ ≤ ‖y‖ + ‖x₂‖ := norm_sub_le _ _
          _ ≤ 4 + 4 := by linarith
          _ = 8 := by norm_num
      have hp1 : 0 < ‖x₁ - y‖ := norm_pos_iff.mpr (sub_ne_zero.mpr (Ne.symm hy1))
      have hp2 : 0 < ‖x₂ - y‖ := norm_pos_iff.mpr (sub_ne_zero.mpr (Ne.symm hy2))
      have htri : |‖x₁ - y‖ - ‖x₂ - y‖| ≤ ‖x₁ - x₂‖ := by
        simpa [sub_sub_sub_cancel_right] using abs_norm_sub_norm_le (x₁ - y) (x₂ - y)
      unfold kernelIntegrand
      have hfac : extend f y / ‖x₁ - y‖ - extend f y / ‖x₂ - y‖ =
          extend f y * (1 / ‖x₁ - y‖ - 1 / ‖x₂ - y‖) := by ring
      rw [hfac, abs_mul, abs_of_nonneg (K_nonneg hf y)]
      dsimp [g1, g2]
      rw [Set.indicator_of_mem hm1, Set.indicator_of_mem hm2]
      have hC0 : 0 ≤ C0 := by norm_num [C0]
      calc extend f y * |1 / ‖x₁ - y‖ - 1 / ‖x₂ - y‖|
          ≤ C0 * (Real.sqrt |‖x₁ - y‖ - ‖x₂ - y‖| *
              (1 / ‖x₁ - y‖ ^ (3 / 2 : ℝ) + 1 / ‖x₂ - y‖ ^ (3 / 2 : ℝ))) :=
            mul_le_mul (K_le_C0 hf y) (abs_inv_sub_inv_le_sqrt hp1 hp2) (abs_nonneg _) hC0
        _ ≤ C0 * (Real.sqrt ‖x₁ - x₂‖ *
              (1 / ‖x₁ - y‖ ^ (3 / 2 : ℝ) + 1 / ‖x₂ - y‖ ^ (3 / 2 : ℝ))) :=
            mul_le_mul_of_nonneg_left
              (mul_le_mul_of_nonneg_right (Real.sqrt_le_sqrt htri) (by positivity)) hC0
        _ = C0 * Real.sqrt ‖x₁ - x₂‖ *
              (1 / ‖x₁ - y‖ ^ (3 / 2 : ℝ) + 1 / ‖x₂ - y‖ ^ (3 / 2 : ℝ)) := by ring
    · unfold kernelIntegrand
      rw [extend_apply_gt (not_le.mp hy), zero_div, zero_div, sub_self, abs_zero]
      have hgnn1 : 0 ≤ g1 y := Set.indicator_nonneg (fun _ _ => by positivity) _
      have hgnn2 : 0 ≤ g2 y := Set.indicator_nonneg (fun _ _ => by positivity) _
      exact mul_nonneg (mul_nonneg (by norm_num [C0]) (Real.sqrt_nonneg _)) (add_nonneg hgnn1 hgnn2)
  have hnorm_le : |∫ y : Plane, (kernelIntegrand (extend f) x₁ y - kernelIntegrand (extend f) x₂ y)| ≤
      ∫ y : Plane, ‖kernelIntegrand (extend f) x₁ y - kernelIntegrand (extend f) x₂ y‖ := by
    simpa [Real.norm_eq_abs] using norm_integral_le_integral_norm
      (fun y => kernelIntegrand (extend f) x₁ y - kernelIntegrand (extend f) x₂ y)
  have heval : ∫ y : Plane, C0 * Real.sqrt ‖x₁ - x₂‖ * (g1 y + g2 y) =
      C0 * Real.sqrt ‖x₁ - x₂‖ * (8 * Real.pi * Real.sqrt 8) := by
    rw [integral_const_mul, integral_add h1.1 h2.1, h1.2, h2.2]
    ring
  have hconst : 8 * Real.pi * Real.sqrt 8 ≤ 80 := by
    have hpi : Real.pi < 3.15 := Real.pi_lt_d2
    have hsq8 : Real.sqrt 8 ≤ 3 := by
      calc Real.sqrt 8 ≤ Real.sqrt (3 ^ 2) := Real.sqrt_le_sqrt (by norm_num)
        _ = 3 := Real.sqrt_sq (by norm_num)
    nlinarith [Real.pi_pos, Real.sqrt_nonneg 8]
  calc |∫ y : Plane, (kernelIntegrand (extend f) x₁ y - kernelIntegrand (extend f) x₂ y)|
      ≤ C0 * Real.sqrt ‖x₁ - x₂‖ * (8 * Real.pi * Real.sqrt 8) := by linarith
    _ ≤ C0 * Real.sqrt ‖x₁ - x₂‖ * 80 :=
        mul_le_mul_of_nonneg_left hconst (mul_nonneg (by norm_num [C0]) (Real.sqrt_nonneg _))
    _ = 80 * C0 * Real.sqrt ‖x₁ - x₂‖ := by ring

/-- Lipschitz dependence of potential on `f ∈ K` in uniform norm. -/
lemma neg_potential_lip_f {f₁ f₂ : RadSpace} (hf₁ : f₁ ∈ K) (hf₂ : f₂ ∈ K)
    {x : Plane} (hx : ‖x‖ ≤ 4) :
    |(-potential (extend f₁) x) - (-potential (extend f₂) x)| ≤ 16 * Real.pi * ‖f₁ - f₂‖ := by
  have hint1 := extend_kernelIntegrable hf₁.2.2.1 x
  have hint2 := extend_kernelIntegrable hf₂.2.2.1 x
  unfold potential
  simp only [neg_neg]
  rw [← integral_sub hint1 hint2]
  let g : Plane → ℝ := (Metric.closedBall x 8).indicator (fun y => 1 / ‖x - y‖)
  have hmap : (fun z : Plane => x - z) '' Metric.closedBall (0 : Plane) 8 = Metric.closedBall x 8 := by
    ext y; simp only [Set.mem_image, Metric.mem_closedBall, dist_eq_norm, sub_zero]
    constructor
    · rintro ⟨z, hz, rfl⟩; simpa [norm_sub_rev] using hz
    · intro hy; refine ⟨x - y, ?_, sub_sub_cancel _ _⟩; simpa [norm_sub_rev] using hy
  have hmp := mp_sub_left x
  have hemb := (Homeomorph.subLeft x).toMeasurableEquiv.measurableEmbedding
  have hg_int : Integrable g volume := by
    rw [integrable_indicator_iff measurableSet_closedBall, ← hmap, hmp.integrableOn_image hemb]
    exact (integrableOn_inv_norm_closedBall 8 (by norm_num)).congr_fun
      (fun z _ => by simp [sub_sub_cancel]) measurableSet_closedBall
  have hg_eval : ∫ y : Plane, g y = 16 * Real.pi := by
    dsimp [g]
    rw [integral_indicator measurableSet_closedBall, ← hmap, hmp.setIntegral_image_emb hemb]
    have h0 : ∫ z in Metric.closedBall (0 : Plane) 8, 1 / ‖x - (x - z)‖ = 2 * Real.pi * 8 := by
      simp only [sub_sub_cancel]
      exact integral_inv_norm_closedBall 8 (by norm_num)
    linarith
  have hle : ∫ y : Plane, ‖kernelIntegrand (extend f₁) x y - kernelIntegrand (extend f₂) x y‖ ≤
      ∫ y : Plane, ‖f₁ - f₂‖ * g y := by
    refine integral_mono (hint1.sub hint2).norm (hg_int.const_mul _) fun y => ?_
    rw [Real.norm_eq_abs]
    unfold kernelIntegrand
    rw [← sub_div, extend_sub, abs_div, abs_of_nonneg (norm_nonneg _)]
    by_cases hy : ‖y‖ ≤ 4
    · have hmem : y ∈ Metric.closedBall x 8 := by
        simp only [Metric.mem_closedBall, dist_eq_norm]
        calc ‖y - x‖ ≤ ‖y‖ + ‖x‖ := norm_sub_le _ _
          _ ≤ 4 + 4 := by linarith
          _ = 8 := by norm_num
      dsimp [g]; rw [Set.indicator_of_mem hmem, mul_one_div]
      exact div_le_div_of_nonneg_right (extend_abs_le (f₁ - f₂) y) (norm_nonneg _)
    · rw [extend_apply_gt (not_le.mp hy), abs_zero, zero_div]
      exact mul_nonneg (norm_nonneg _) (Set.indicator_nonneg (fun _ _ => by positivity) _)
  have hnorm_le : |∫ y : Plane, (kernelIntegrand (extend f₁) x y - kernelIntegrand (extend f₂) x y)| ≤
      ∫ y : Plane, ‖kernelIntegrand (extend f₁) x y - kernelIntegrand (extend f₂) x y‖ := by
    simpa [Real.norm_eq_abs] using norm_integral_le_integral_norm
      (fun y => kernelIntegrand (extend f₁) x y - kernelIntegrand (extend f₂) x y)
  rw [integral_const_mul, hg_eval] at hle
  linarith

/-! ### Section 5: Velocity Integral Bounds (`unnormalizedDensity`, `unnormalizedMass`, `massUpdate`) -/

lemma profile_nonneg (E L : ℝ) : 0 ≤ profile E L := by
  unfold profile; split_ifs
  · exact le_max_left _ _
  · exact le_rfl

lemma profile_le_one (E L : ℝ) : profile E L ≤ 1 := by
  unfold profile; split_ifs
  · exact max_le zero_le_one (by linarith [abs_nonneg L])
  · exact zero_le_one

lemma phaseDensity_measurable (ρ : Plane → ℝ) (x : Plane) : Measurable (phaseDensity ρ x) := by
  unfold phaseDensity profile angularMomentum
  refine Measurable.ite ?_ ?_ measurable_const
  · exact measurableSet_lt ((continuous_norm.pow 2).div_const 2 |>.add continuous_const).measurable
      measurable_const
  · exact measurable_const.max (measurable_const.sub (measurable_const.mul
      (((measurable_const.mul (EuclideanSpace.proj 1).continuous.measurable).sub
        (measurable_const.mul (EuclideanSpace.proj 0).continuous.measurable)).abs)))

lemma phaseDensity_integrable (ρ : Plane → ℝ) (x : Plane) :
    Integrable (phaseDensity ρ x) volume := by
  let w : ℝ := Real.sqrt (max 0 (2 * (-potential ρ x - 1 / 10)))
  have hw : 0 ≤ w := Real.sqrt_nonneg _
  have hvol_lt : volume (Metric.ball (0 : Plane) w) < ⊤ := by
    rw [EuclideanSpace.volume_ball_fin_two]
    exact ENNReal.mul_lt_top (ENNReal.pow_lt_top ENNReal.ofReal_lt_top) ENNReal.ofReal_lt_top
  have hdom : Integrable ((Metric.ball (0 : Plane) w).indicator (fun _ : Plane => (1 : ℝ))) volume :=
    (integrableOn_const (hs := hvol_lt.ne)).integrable_indicator measurableSet_ball
  refine hdom.mono' (phaseDensity_measurable ρ x).aestronglyMeasurable ?_
  filter_upwards with v
  unfold phaseDensity
  rw [Real.norm_eq_abs, abs_of_nonneg (profile_nonneg _ _)]
  by_cases hv : v ∈ Metric.ball (0 : Plane) w
  · rw [Set.indicator_of_mem hv]; exact profile_le_one _ _
  · rw [Set.indicator_of_notMem hv]
    have hge : w ≤ ‖v‖ := by simpa [Metric.mem_ball, dist_zero_right, not_lt] using hv
    have hsq : max 0 (2 * (-potential ρ x - 1 / 10)) ≤ ‖v‖ ^ 2 := by
      have := Real.sq_sqrt (le_max_left (0 : ℝ) (2 * (-potential ρ x - 1 / 10)))
      nlinarith
    have hnot : ¬ (‖v‖ ^ 2 / 2 + potential ρ x < cutoffEnergy) := by
      unfold cutoffEnergy
      linarith [le_max_right (0 : ℝ) (2 * (-potential ρ x - 1 / 10))]
    unfold profile
    rw [if_neg hnot]

lemma unnormalizedDensity_nonneg (ρ : Plane → ℝ) (x : Plane) :
    0 ≤ unnormalizedDensity ρ x :=
  integral_nonneg fun v => profile_nonneg _ _

lemma unnormalizedDensity_zero_of_potential {ρ : Plane → ℝ} {x : Plane}
    (hV : -potential ρ x ≤ 1 / 10) : unnormalizedDensity ρ x = 0 := by
  unfold unnormalizedDensity
  have h0 : phaseDensity ρ x = fun _ => 0 := by
    funext v
    unfold phaseDensity profile cutoffEnergy
    have hnot : ¬ (‖v‖ ^ 2 / 2 + potential ρ x < -(1 / 10)) := by
      nlinarith [sq_nonneg ‖v‖]
    rw [if_neg hnot]
  rw [h0, integral_zero]

lemma unnormalizedDensity_le (ρ : Plane → ℝ) (x : Plane) :
    unnormalizedDensity ρ x ≤ 2 * Real.pi * max 0 (-potential ρ x - 1 / 10) := by
  let w : ℝ := Real.sqrt (max 0 (2 * (-potential ρ x - 1 / 10)))
  have hw : 0 ≤ w := Real.sqrt_nonneg _
  have hvol_lt : volume (Metric.ball (0 : Plane) w) < ⊤ := by
    rw [EuclideanSpace.volume_ball_fin_two]
    exact ENNReal.mul_lt_top (ENNReal.pow_lt_top ENNReal.ofReal_lt_top) ENNReal.ofReal_lt_top
  have hdom : Integrable ((Metric.ball (0 : Plane) w).indicator (fun _ : Plane => (1 : ℝ))) volume :=
    (integrableOn_const (hs := hvol_lt.ne)).integrable_indicator measurableSet_ball
  have hle : unnormalizedDensity ρ x ≤
      ∫ v : Plane, (Metric.ball (0 : Plane) w).indicator (fun _ : Plane => (1 : ℝ)) v := by
    refine integral_mono (phaseDensity_integrable ρ x) hdom fun v => ?_
    by_cases hv : v ∈ Metric.ball (0 : Plane) w
    · rw [Set.indicator_of_mem hv]; exact profile_le_one _ _
    · rw [Set.indicator_of_notMem hv]
      have hge : w ≤ ‖v‖ := by simpa [Metric.mem_ball, dist_zero_right, not_lt] using hv
      have hsq : max 0 (2 * (-potential ρ x - 1 / 10)) ≤ ‖v‖ ^ 2 := by
        have := Real.sq_sqrt (le_max_left (0 : ℝ) (2 * (-potential ρ x - 1 / 10)))
        nlinarith
      have hnot : ¬ (‖v‖ ^ 2 / 2 + potential ρ x < cutoffEnergy) := by
        unfold cutoffEnergy
        linarith [le_max_right (0 : ℝ) (2 * (-potential ρ x - 1 / 10))]
      unfold phaseDensity profile
      rw [if_neg hnot]
  have heval : ∫ v : Plane, (Metric.ball (0 : Plane) w).indicator (fun _ : Plane => (1 : ℝ)) v =
      2 * Real.pi * max 0 (-potential ρ x - 1 / 10) := by
    rw [integral_indicator measurableSet_ball, setIntegral_const, smul_eq_mul, mul_one,
      Measure.real_def, EuclideanSpace.volume_ball_fin_two, ENNReal.toReal_mul,
      ENNReal.toReal_pow, ENNReal.toReal_ofReal hw, ENNReal.toReal_ofReal Real.pi_pos.le,
      Real.sq_sqrt (le_max_left _ _)]
    rcases max_choice (0 : ℝ) (-potential ρ x - 1 / 10) with h | h
    · have h2 : max (0 : ℝ) (2 * (-potential ρ x - 1 / 10)) = 0 :=
        max_eq_left (by linarith [le_max_right (0 : ℝ) (-potential ρ x - 1 / 10), h])
      rw [h, h2]; ring
    · have h2 : max (0 : ℝ) (2 * (-potential ρ x - 1 / 10)) = 2 * (-potential ρ x - 1 / 10) :=
        max_eq_right (by linarith [le_max_left (0 : ℝ) (-potential ρ x - 1 / 10), h])
      rw [h, h2]; ring
  linarith

/-- Explicit velocity integral as a function of radius `r` and potential depth `V`. -/
noncomputable def velProfile (r V : ℝ) : ℝ :=
  ∫ v : Plane, profile (‖v‖ ^ 2 / 2 - V) (r * v 1)

lemma unnormalizedDensity_polar_eq_velProfile (ρ : Plane → ℝ) (r : ℝ) :
    unnormalizedDensity ρ (polarPlane r 0) = velProfile r (-potential ρ (polarPlane r 0)) := by
  unfold unnormalizedDensity velProfile phaseDensity angularMomentum
  simp only [polarPlane_zero, polarPlane_one, Real.cos_zero, Real.sin_zero, mul_one, mul_zero,
    zero_mul, sub_zero, sub_neg_eq_add]

lemma velProfile_integrand_integrable (r V : ℝ) :
    Integrable (fun v : Plane => profile (‖v‖ ^ 2 / 2 - V) (r * v 1)) volume := by
  let w : ℝ := Real.sqrt (max 0 (2 * (V - 1 / 10)))
  have hw : 0 ≤ w := Real.sqrt_nonneg _
  have hmeas : Measurable (fun v : Plane => profile (‖v‖ ^ 2 / 2 - V) (r * v 1)) := by
    unfold profile
    refine Measurable.ite ?_ ?_ measurable_const
    · exact measurableSet_lt (((continuous_norm.pow 2).div_const 2).sub continuous_const).measurable
        measurable_const
    · exact measurable_const.max (measurable_const.sub (measurable_const.mul
        ((measurable_const.mul (EuclideanSpace.proj 1).continuous.measurable).abs)))
  have hvol_lt : volume (Metric.ball (0 : Plane) w) < ⊤ := by
    rw [EuclideanSpace.volume_ball_fin_two]
    exact ENNReal.mul_lt_top (ENNReal.pow_lt_top ENNReal.ofReal_lt_top) ENNReal.ofReal_lt_top
  have hdom : Integrable ((Metric.ball (0 : Plane) w).indicator (fun _ : Plane => (1 : ℝ))) volume :=
    (integrableOn_const (hs := hvol_lt.ne)).integrable_indicator measurableSet_ball
  refine hdom.mono' hmeas.aestronglyMeasurable ?_
  filter_upwards with v
  rw [Real.norm_eq_abs, abs_of_nonneg (profile_nonneg _ _)]
  by_cases hv : v ∈ Metric.ball (0 : Plane) w
  · rw [Set.indicator_of_mem hv]; exact profile_le_one _ _
  · rw [Set.indicator_of_notMem hv]
    have hge : w ≤ ‖v‖ := by simpa [Metric.mem_ball, dist_zero_right, not_lt] using hv
    have hsq : max 0 (2 * (V - 1 / 10)) ≤ ‖v‖ ^ 2 := by
      have := Real.sq_sqrt (le_max_left (0 : ℝ) (2 * (V - 1 / 10)))
      nlinarith
    have hnot : ¬ (‖v‖ ^ 2 / 2 - V < cutoffEnergy) := by
      unfold cutoffEnergy; linarith [le_max_right (0 : ℝ) (2 * (V - 1 / 10))]
    unfold profile; rw [if_neg hnot]

/-- `velProfile` is `2π`-Lipschitz in `V`. -/
lemma velProfile_sub_V_le (r V₁ V₂ : ℝ) :
    |velProfile r V₁ - velProfile r V₂| ≤ 2 * Real.pi * |V₁ - V₂| := by
  have hle_case : ∀ {a b : ℝ}, a ≤ b →
      0 ≤ velProfile r b - velProfile r a ∧ velProfile r b - velProfile r a ≤ 2 * Real.pi * (b - a) := by
    intro a b hab
    let wa := Real.sqrt (max 0 (2 * (a - 1 / 10)))
    let wb := Real.sqrt (max 0 (2 * (b - 1 / 10)))
    have hwa : 0 ≤ wa := Real.sqrt_nonneg _
    have hwb : 0 ≤ wb := Real.sqrt_nonneg _
    have hwab : wa ≤ wb := Real.sqrt_le_sqrt (max_le_max_left 0 (by linarith))
    have hint_a := velProfile_integrand_integrable r a
    have hint_b := velProfile_integrand_integrable r b
    have hvol_a : volume (Metric.ball (0 : Plane) wa) < ⊤ := by
      rw [EuclideanSpace.volume_ball_fin_two]
      exact ENNReal.mul_lt_top (ENNReal.pow_lt_top ENNReal.ofReal_lt_top) ENNReal.ofReal_lt_top
    have hvol_b : volume (Metric.ball (0 : Plane) wb) < ⊤ := by
      rw [EuclideanSpace.volume_ball_fin_two]
      exact ENNReal.mul_lt_top (ENNReal.pow_lt_top ENNReal.ofReal_lt_top) ENNReal.ofReal_lt_top
    let indA : Plane → ℝ := (Metric.ball (0 : Plane) wa).indicator (fun _ => 1)
    let indB : Plane → ℝ := (Metric.ball (0 : Plane) wb).indicator (fun _ => 1)
    have hindA : Integrable indA volume :=
      (integrableOn_const (hs := hvol_a.ne)).integrable_indicator measurableSet_ball
    have hindB : Integrable indB volume :=
      (integrableOn_const (hs := hvol_b.ne)).integrable_indicator measurableSet_ball
    have hpt_nn : ∀ v : Plane, 0 ≤ profile (‖v‖ ^ 2 / 2 - b) (r * v 1) -
        profile (‖v‖ ^ 2 / 2 - a) (r * v 1) := by
      intro v; unfold profile
      by_cases ha' : ‖v‖ ^ 2 / 2 - a < cutoffEnergy
      · have hb' : ‖v‖ ^ 2 / 2 - b < cutoffEnergy := by linarith
        rw [if_pos ha', if_pos hb', sub_self]
      · rw [if_neg ha', sub_zero]
        split_ifs
        · exact le_max_left _ _
        · exact le_rfl
    have hpt_le : ∀ v : Plane, profile (‖v‖ ^ 2 / 2 - b) (r * v 1) -
        profile (‖v‖ ^ 2 / 2 - a) (r * v 1) ≤ indB v - indA v := by
      intro v
      have hiff : ∀ (V : ℝ), ‖v‖ ^ 2 / 2 - V < cutoffEnergy ↔
          v ∈ Metric.ball (0 : Plane) (Real.sqrt (max 0 (2 * (V - 1 / 10)))) := by
        intro V
        simp only [Metric.mem_ball, dist_zero_right, cutoffEnergy]
        constructor
        · intro h
          have hpos : 0 < 2 * (V - 1 / 10) := by nlinarith [sq_nonneg ‖v‖]
          rw [max_eq_right hpos.le, Real.lt_sqrt (norm_nonneg v)]
          linarith
        · intro h
          have hsq : ‖v‖ ^ 2 < max 0 (2 * (V - 1 / 10)) := (Real.lt_sqrt (norm_nonneg v)).mp h
          have hpos : 0 < max 0 (2 * (V - 1 / 10)) := lt_of_le_of_lt (sq_nonneg _) hsq
          have heq : max 0 (2 * (V - 1 / 10)) = 2 * (V - 1 / 10) := by
            rcases max_choice (0 : ℝ) (2 * (V - 1 / 10)) with hm | hm
            · linarith
            · exact hm
          rw [heq] at hsq; linarith
      unfold profile
      by_cases hva : v ∈ Metric.ball (0 : Plane) wa
      · have hvb : v ∈ Metric.ball (0 : Plane) wb := Metric.ball_subset_ball hwab hva
        rw [if_pos ((hiff a).mpr hva), if_pos ((hiff b).mpr hvb), sub_self]
        dsimp [indA, indB]; rw [Set.indicator_of_mem hvb, Set.indicator_of_mem hva, sub_self]
      · dsimp [indA, indB]; rw [Set.indicator_of_notMem hva, sub_zero,
          if_neg (fun h => hva ((hiff a).mp h)), sub_zero]
        by_cases hvb : v ∈ Metric.ball (0 : Plane) wb
        · rw [Set.indicator_of_mem hvb, if_pos ((hiff b).mpr hvb)]
          exact max_le zero_le_one (by linarith [abs_nonneg (r * v 1)])
        · rw [Set.indicator_of_notMem hvb, if_neg (fun h => hvb ((hiff b).mp h))]
    unfold velProfile
    rw [← integral_sub hint_b hint_a]
    refine ⟨integral_nonneg hpt_nn, ?_⟩
    have hmono := integral_mono (hint_b.sub hint_a) (hindB.sub hindA) hpt_le
    have heval : ∫ v : Plane, (indB v - indA v) =
        Real.pi * (max 0 (2 * (b - 1 / 10)) - max 0 (2 * (a - 1 / 10))) := by
      rw [integral_sub hindB hindA]
      have hball : ∀ {w : ℝ}, 0 ≤ w →
          ∫ v : Plane, (Metric.ball (0 : Plane) w).indicator (fun _ => (1 : ℝ)) v = Real.pi * w ^ 2 := by
        intro w hw
        rw [integral_indicator measurableSet_ball, setIntegral_const, smul_eq_mul, mul_one,
          Measure.real_def, EuclideanSpace.volume_ball_fin_two, ENNReal.toReal_mul,
          ENNReal.toReal_pow, ENNReal.toReal_ofReal hw, ENNReal.toReal_ofReal Real.pi_pos.le]
        ring
      dsimp [indA, indB]
      rw [hball hwb, hball hwa, Real.sq_sqrt (le_max_left _ _), Real.sq_sqrt (le_max_left _ _)]
      ring
    have hmax_le : max (0 : ℝ) (2 * (b - 1 / 10)) - max 0 (2 * (a - 1 / 10)) ≤ 2 * (b - a) := by
      rcases max_choice (0 : ℝ) (2 * (b - 1 / 10)) with hb | hb <;>
        rcases max_choice (0 : ℝ) (2 * (a - 1 / 10)) with ha | ha <;>
        linarith [le_max_left (0 : ℝ) (2 * (a - 1 / 10)), le_max_right (0 : ℝ) (2 * (a - 1 / 10)),
          le_max_left (0 : ℝ) (2 * (b - 1 / 10)), le_max_right (0 : ℝ) (2 * (b - 1 / 10))]
    change ∫ v : Plane, (profile (‖v‖ ^ 2 / 2 - b) (r * v 1) - profile (‖v‖ ^ 2 / 2 - a) (r * v 1)) ≤
        ∫ v : Plane, (indB v - indA v) at hmono
    rw [heval] at hmono
    calc ∫ v : Plane, (profile (‖v‖ ^ 2 / 2 - b) (r * v 1) - profile (‖v‖ ^ 2 / 2 - a) (r * v 1))
        ≤ Real.pi * (max 0 (2 * (b - 1 / 10)) - max 0 (2 * (a - 1 / 10))) := hmono
      _ ≤ Real.pi * (2 * (b - a)) := mul_le_mul_of_nonneg_left hmax_le Real.pi_pos.le
      _ = 2 * Real.pi * (b - a) := by ring
  rcases le_total V₁ V₂ with h | h
  · have hres := hle_case h
    rw [abs_sub_comm, abs_of_nonneg hres.1, abs_sub_comm, abs_of_nonneg (sub_nonneg.mpr h)]
    exact hres.2
  · have hres := hle_case h
    rw [abs_of_nonneg hres.1, abs_of_nonneg (sub_nonneg.mpr h)]
    exact hres.2

/-- `velProfile` is Lipschitz in `r` for `V ≤ 1050`. -/
lemma velProfile_sub_r_le {r₁ r₂ V : ℝ} (hV : V ≤ 1050) :
    |velProfile r₁ V - velProfile r₂ V| ≤ 2 * Real.pi * 50 ^ 3 * |r₁ - r₂| := by
  have hint1 := velProfile_integrand_integrable r₁ V
  have hint2 := velProfile_integrand_integrable r₂ V
  unfold velProfile
  rw [← integral_sub hint1 hint2]
  have hvol50 : volume (Metric.ball (0 : Plane) 50) < ⊤ := by
    rw [EuclideanSpace.volume_ball_fin_two]
    exact ENNReal.mul_lt_top (ENNReal.pow_lt_top ENNReal.ofReal_lt_top) ENNReal.ofReal_lt_top
  let dom : Plane → ℝ := (Metric.ball (0 : Plane) 50).indicator (fun _ => 2 * 50 * |r₁ - r₂|)
  have hdom_int : Integrable dom volume :=
    (integrableOn_const (hs := hvol50.ne)).integrable_indicator measurableSet_ball
  have hpt : ∀ v : Plane, ‖profile (‖v‖ ^ 2 / 2 - V) (r₁ * v 1) -
      profile (‖v‖ ^ 2 / 2 - V) (r₂ * v 1)‖ ≤ dom v := by
    intro v
    rw [Real.norm_eq_abs]
    unfold profile
    by_cases hE : ‖v‖ ^ 2 / 2 - V < cutoffEnergy
    · have hlt50 : ‖v‖ < 50 := by
        unfold cutoffEnergy at hE
        have hsq : ‖v‖ ^ 2 < 50 ^ 2 := by linarith
        nlinarith [norm_nonneg v]
      have hmem : v ∈ Metric.ball (0 : Plane) 50 := by
        simpa [Metric.mem_ball, dist_zero_right] using hlt50
      dsimp [dom]
      simp only [hE, ↓reduceIte, Set.indicator_of_mem hmem]
      have hv1 : |v 1| ≤ 50 := by
        have h1 : |v 1| ≤ ‖v‖ := by
          have hsq := norm_sq_plane v
          have : v 1 ^ 2 ≤ ‖v‖ ^ 2 := by nlinarith [sq_nonneg (v 0)]
          nlinarith [sq_abs (v 1), abs_nonneg (v 1), norm_nonneg v]
        linarith
      calc |max 0 (1 - 2 * |r₁ * v 1|) - max 0 (1 - 2 * |r₂ * v 1|)|
          ≤ |(1 - 2 * |r₁ * v 1|) - (1 - 2 * |r₂ * v 1|)| := by
            simpa [max_comm] using
              abs_max_sub_max_le_abs (1 - 2 * |r₁ * v 1|) (1 - 2 * |r₂ * v 1|) 0
        _ = 2 * abs (|r₁ * v 1| - |r₂ * v 1|) := by
            have : (1 - 2 * |r₁ * v 1|) - (1 - 2 * |r₂ * v 1|) =
                -(2 * (|r₁ * v 1| - |r₂ * v 1|)) := by ring
            rw [this, abs_neg, abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 2)]
        _ ≤ 2 * |r₁ * v 1 - r₂ * v 1| :=
            mul_le_mul_of_nonneg_left (abs_abs_sub_abs_le _ _) (by norm_num)
        _ = 2 * (|r₁ - r₂| * |v 1|) := by rw [← sub_mul, abs_mul]
        _ ≤ 2 * (|r₁ - r₂| * 50) :=
            mul_le_mul_of_nonneg_left (mul_le_mul_of_nonneg_left hv1 (abs_nonneg _)) (by norm_num)
        _ = 2 * 50 * |r₁ - r₂| := by ring
    · simp only [hE, ↓reduceIte, sub_self, abs_zero]
      exact Set.indicator_nonneg (fun _ _ => by positivity) _
  have hnorm_step : |∫ v : Plane, (profile (‖v‖ ^ 2 / 2 - V) (r₁ * v 1) -
      profile (‖v‖ ^ 2 / 2 - V) (r₂ * v 1))| ≤
      ∫ v : Plane, ‖profile (‖v‖ ^ 2 / 2 - V) (r₁ * v 1) -
        profile (‖v‖ ^ 2 / 2 - V) (r₂ * v 1)‖ := by
    simpa [Real.norm_eq_abs] using norm_integral_le_integral_norm
      (fun v : Plane => profile (‖v‖ ^ 2 / 2 - V) (r₁ * v 1) - profile (‖v‖ ^ 2 / 2 - V) (r₂ * v 1))
  have hnorm_le : |∫ v : Plane, (profile (‖v‖ ^ 2 / 2 - V) (r₁ * v 1) -
      profile (‖v‖ ^ 2 / 2 - V) (r₂ * v 1))| ≤ ∫ v : Plane, dom v :=
    le_trans hnorm_step (integral_mono (hint1.sub hint2).norm hdom_int hpt)
  have heval : ∫ v : Plane, dom v = 2 * Real.pi * 50 ^ 3 * |r₁ - r₂| := by
    dsimp [dom]
    rw [integral_indicator measurableSet_ball, setIntegral_const, smul_eq_mul,
      Measure.real_def, EuclideanSpace.volume_ball_fin_two, ENNReal.toReal_mul,
      ENNReal.toReal_pow, ENNReal.toReal_ofReal (by norm_num : (0 : ℝ) ≤ 50),
      ENNReal.toReal_ofReal Real.pi_pos.le]
    ring
  linarith

/-- 1/2-Hölder bound for `unnormalizedDensity (extend f)` on `[0, 4]` for `f ∈ K`. -/
lemma unnormalizedDensity_holder_of_K {f : RadSpace} (hf : f ∈ K)
    {r₁ r₂ : ℝ} (hr₁ : r₁ ∈ Set.Icc (0 : ℝ) 4) (hr₂ : r₂ ∈ Set.Icc (0 : ℝ) 4) :
    |unnormalizedDensity (extend f) (polarPlane r₁ 0) -
     unnormalizedDensity (extend f) (polarPlane r₂ 0)| ≤
      14000000 * Real.sqrt |r₁ - r₂| := by
  rw [unnormalizedDensity_polar_eq_velProfile, unnormalizedDensity_polar_eq_velProfile]
  set V₁ := -potential (extend f) (polarPlane r₁ 0)
  set V₂ := -potential (extend f) (polarPlane r₂ 0)
  have hV₂ : V₂ ≤ 1050 := neg_potential_le_1050 hf (polarPlane r₂ 0)
  have hnorm_sub : ‖polarPlane r₁ 0 - polarPlane r₂ 0‖ = |r₁ - r₂| := by
    rw [norm_plane_eq_sqrt]
    simp only [PiLp.sub_apply, polarPlane_zero, polarPlane_one, Real.cos_zero, Real.sin_zero,
      mul_one, mul_zero, sub_self, zero_pow (by norm_num : 2 ≠ 0), add_zero, Real.sqrt_sq_eq_abs]
  have hV_diff : |V₁ - V₂| ≤ 80 * C0 * Real.sqrt |r₁ - r₂| := by
    have h := neg_potential_holder hf (x₁ := polarPlane r₁ 0) (x₂ := polarPlane r₂ 0)
      (by rw [norm_polarPlane hr₁.1]; exact hr₁.2)
      (by rw [norm_polarPlane hr₂.1]; exact hr₂.2)
    rwa [hnorm_sub] at h
  have hr_sqrt : |r₁ - r₂| ≤ 2 * Real.sqrt |r₁ - r₂| := by
    have hle4 : |r₁ - r₂| ≤ 4 := abs_le.mpr ⟨by linarith [hr₁.1, hr₂.2], by linarith [hr₁.2, hr₂.1]⟩
    have hsq : Real.sqrt |r₁ - r₂| ≤ 2 := by
      calc Real.sqrt |r₁ - r₂| ≤ Real.sqrt (2 ^ 2) := Real.sqrt_le_sqrt (by linarith)
        _ = 2 := Real.sqrt_sq (by norm_num)
    have hmul := Real.mul_self_sqrt (abs_nonneg (r₁ - r₂))
    nlinarith [Real.sqrt_nonneg |r₁ - r₂|]
  have h1 : |velProfile r₁ V₁ - velProfile r₁ V₂| ≤ 2 * Real.pi * (80 * C0 * Real.sqrt |r₁ - r₂|) :=
    le_trans (velProfile_sub_V_le r₁ V₁ V₂) (mul_le_mul_of_nonneg_left hV_diff (by positivity))
  have h2 : |velProfile r₁ V₂ - velProfile r₂ V₂| ≤ 2 * Real.pi * 50 ^ 3 * (2 * Real.sqrt |r₁ - r₂|) :=
    le_trans (velProfile_sub_r_le hV₂) (mul_le_mul_of_nonneg_left hr_sqrt (by positivity))
  have htri : |velProfile r₁ V₁ - velProfile r₂ V₂| ≤
      |velProfile r₁ V₁ - velProfile r₁ V₂| + |velProfile r₁ V₂ - velProfile r₂ V₂| :=
    abs_sub_le _ _ _
  have hpi : Real.pi < 3.15 := Real.pi_lt_d2
  unfold C0 at h1
  nlinarith [Real.sqrt_nonneg |r₁ - r₂|]

lemma unnormalizedDensity_zero_outer_of_K {f : RadSpace} (hf : f ∈ K)
    {x : Plane} (hx : 4 ≤ ‖x‖) : unnormalizedDensity (extend f) x = 0 :=
  unnormalizedDensity_zero_of_potential (le_of_lt (neg_potential_outer_lt hf hx))

lemma unnormalizedDensity_continuous_of_K {f : RadSpace} (hf : f ∈ K) :
    Continuous (unnormalizedDensity (extend f)) := by
  let g : I4 → ℝ := fun r => unnormalizedDensity (extend f) (polarPlane r.val 0)
  have hg_cont : Continuous g := by
    rw [Metric.continuous_iff]
    intro r₁ ε hε
    refine ⟨(ε / 14000001) ^ 2, by positivity, fun r₂ hr₂ => ?_⟩
    rw [Real.dist_eq]
    have hle := unnormalizedDensity_holder_of_K hf r₁.2 r₂.2
    have hdist : |r₂.val - r₁.val| < (ε / 14000001) ^ 2 := by
      simpa [Subtype.dist_eq, Real.dist_eq] using hr₂
    have hsqrt : Real.sqrt |r₂.val - r₁.val| < ε / 14000001 := by
      calc Real.sqrt |r₂.val - r₁.val| < Real.sqrt ((ε / 14000001) ^ 2) :=
            Real.sqrt_lt_sqrt (abs_nonneg _) hdist
        _ = ε / 14000001 := Real.sqrt_sq (by positivity)
    rw [abs_sub_comm] at hsqrt
    have hmul : 14000000 * Real.sqrt |r₁.val - r₂.val| < 14000000 * (ε / 14000001) :=
      mul_lt_mul_of_pos_left hsqrt (by norm_num)
    have : 14000000 * (ε / 14000001) < ε := by linarith
    dsimp [g]; rw [abs_sub_comm]; linarith
  let clamp4 : Plane → I4 :=
    fun x => ⟨min ‖x‖ 4, le_min (norm_nonneg x) (by norm_num), min_le_right _ _⟩
  have hclamp : Continuous clamp4 :=
    Continuous.subtype_mk (continuous_norm.min continuous_const) _
  have heq : unnormalizedDensity (extend f) = fun x => g (clamp4 x) := by
    funext x
    by_cases hx : ‖x‖ ≤ 4
    · have hmin : (clamp4 x).val = ‖x‖ := min_eq_left hx
      dsimp [g]; rw [hmin]
      exact unnormalizedDensity_radial_of_radial (extend_radial f) x (polarPlane ‖x‖ 0)
        (by rw [norm_polarPlane (norm_nonneg x)])
    · have hge : 4 ≤ ‖x‖ := le_of_lt (not_le.mp hx)
      have hmin : (clamp4 x).val = 4 := min_eq_right hge
      dsimp [g]; rw [hmin, unnormalizedDensity_zero_outer_of_K hf hge,
        unnormalizedDensity_zero_outer_of_K hf (by rw [norm_polarPlane (by norm_num)])]
  rw [heq]
  exact hg_cont.comp hclamp

lemma unnormalizedDensity_hasCompactSupport_of_K {f : RadSpace} (hf : f ∈ K) :
    HasCompactSupport (unnormalizedDensity (extend f)) := by
  refine HasCompactSupport.of_support_subset_isCompact (isCompact_closedBall (0 : Plane) 4) ?_
  intro x hx
  simp only [Metric.mem_closedBall, dist_zero_right]
  by_contra hgt
  exact hx (unnormalizedDensity_zero_outer_of_K hf (le_of_lt (not_le.mp hgt)))

lemma unnormalizedDensity_integrable_of_K {f : RadSpace} (hf : f ∈ K) :
    Integrable (unnormalizedDensity (extend f)) volume :=
  (unnormalizedDensity_continuous_of_K hf).integrable_of_hasCompactSupport
    (unnormalizedDensity_hasCompactSupport_of_K hf)

/-- Positive lower bound on `unnormalizedMass (extend f)` for all `f ∈ K`. -/
lemma unnormalizedMass_ge_of_K {f : RadSpace} (hf : f ∈ K) :
    (1 : ℝ) / 10 ≤ unnormalizedMass (extend f) := by
  have hint_u := unnormalizedDensity_integrable_of_K hf
  have hpoint : ∀ x ∈ Metric.closedBall (0 : Plane) (1 / 2),
      3 * Real.pi / 64 ≤ unnormalizedDensity (extend f) x := by
    intro x hx
    have hxn : ‖x‖ ≤ 1 / 2 := by simpa [Metric.mem_closedBall, dist_zero_right] using hx
    have hpot : (9 : ℝ) / 64 ≤ -potential (extend f) x := neg_potential_core_ge_const hf hxn
    have hvol : volume (Metric.ball (0 : Plane) (1 / 4)) < ⊤ := by
      rw [EuclideanSpace.volume_ball_fin_two]
      exact ENNReal.mul_lt_top (ENNReal.pow_lt_top ENNReal.ofReal_lt_top) ENNReal.ofReal_lt_top
    let lb : Plane → ℝ := (Metric.ball (0 : Plane) (1 / 4)).indicator (fun _ => (3 : ℝ) / 4)
    have hlb_int : Integrable lb volume :=
      (integrableOn_const (hs := hvol.ne)).integrable_indicator measurableSet_ball
    have hle : ∫ v : Plane, lb v ≤ unnormalizedDensity (extend f) x := by
      refine integral_mono hlb_int (phaseDensity_integrable (extend f) x) fun v => ?_
      by_cases hv : v ∈ Metric.ball (0 : Plane) (1 / 4)
      · have hvn : ‖v‖ < 1 / 4 := by simpa [Metric.mem_ball, dist_zero_right] using hv
        dsimp [lb]; rw [Set.indicator_of_mem hv]
        have hE : ‖v‖ ^ 2 / 2 + potential (extend f) x < cutoffEnergy := by
          unfold cutoffEnergy
          have hsq : ‖v‖ ^ 2 < (1 / 4 : ℝ) ^ 2 := by nlinarith [norm_nonneg v]
          linarith
        have hL : |angularMomentum x v| ≤ 1 / 8 := by
          have hcs : |angularMomentum x v| ≤ ‖x‖ * ‖v‖ := by
            have hsq : angularMomentum x v ^ 2 ≤ ‖x‖ ^ 2 * ‖v‖ ^ 2 := by
              rw [norm_sq_plane x, norm_sq_plane v]
              unfold angularMomentum
              nlinarith [sq_nonneg (x 0 * v 0 + x 1 * v 1)]
            nlinarith [sq_abs (angularMomentum x v), abs_nonneg (angularMomentum x v),
              mul_nonneg (norm_nonneg x) (norm_nonneg v)]
          nlinarith [norm_nonneg x, norm_nonneg v]
        unfold phaseDensity profile
        rw [if_pos hE]
        exact le_trans (by linarith) (le_max_right _ _)
      · dsimp [lb]; rw [Set.indicator_of_notMem hv]
        exact profile_nonneg _ _
    have heval : ∫ v : Plane, lb v = 3 * Real.pi / 64 := by
      dsimp [lb]
      rw [integral_indicator measurableSet_ball, setIntegral_const, smul_eq_mul,
        Measure.real_def, EuclideanSpace.volume_ball_fin_two, ENNReal.toReal_mul,
        ENNReal.toReal_pow, ENNReal.toReal_ofReal (by norm_num : (0 : ℝ) ≤ 1 / 4),
        ENNReal.toReal_ofReal Real.pi_pos.le]
      ring
    linarith
  have hvol12 : volume (Metric.closedBall (0 : Plane) (1 / 2)) < ⊤ := by
    rw [EuclideanSpace.volume_closedBall_fin_two]
    exact ENNReal.mul_lt_top (ENNReal.pow_lt_top ENNReal.ofReal_lt_top) ENNReal.ofReal_lt_top
  let lb2 : Plane → ℝ :=
    (Metric.closedBall (0 : Plane) (1 / 2)).indicator (fun _ => 3 * Real.pi / 64)
  have hlb2_int : Integrable lb2 volume :=
    (integrableOn_const (hs := hvol12.ne)).integrable_indicator measurableSet_closedBall
  have hle2 : ∫ x : Plane, lb2 x ≤ unnormalizedMass (extend f) := by
    refine integral_mono hlb2_int hint_u fun x => ?_
    by_cases hx : x ∈ Metric.closedBall (0 : Plane) (1 / 2)
    · dsimp [lb2]; rw [Set.indicator_of_mem hx]; exact hpoint x hx
    · dsimp [lb2]; rw [Set.indicator_of_notMem hx]; exact unnormalizedDensity_nonneg _ _
  have heval2 : ∫ x : Plane, lb2 x = 3 * Real.pi ^ 2 / 256 := by
    dsimp [lb2]
    rw [integral_indicator measurableSet_closedBall, setIntegral_const, smul_eq_mul,
      Measure.real_def, EuclideanSpace.volume_closedBall_fin_two, ENNReal.toReal_mul,
      ENNReal.toReal_pow, ENNReal.toReal_ofReal (by norm_num : (0 : ℝ) ≤ 1 / 2),
      ENNReal.toReal_ofReal Real.pi_pos.le]
    ring
  have hpi3 : (3 : ℝ) < Real.pi := Real.pi_gt_three
  nlinarith

lemma amplitude_le_three {f : RadSpace} (hf : f ∈ K) :
    diskMass / unnormalizedMass (extend f) ≤ 3 := by
  have hge := unnormalizedMass_ge_of_K hf
  unfold diskMass
  rw [div_le_iff₀ (by linarith)]
  linarith

lemma massUpdate_le_C0_of_K {f : RadSpace} (hf : f ∈ K) (x : Plane) :
    massUpdate (extend f) x ≤ C0 := by
  unfold massUpdate
  have hA : diskMass / unnormalizedMass (extend f) ≤ 3 := amplitude_le_three hf
  have hAnn : 0 ≤ diskMass / unnormalizedMass (extend f) := by
    unfold diskMass; have := unnormalizedMass_ge_of_K hf; positivity
  have hu : unnormalizedDensity (extend f) x ≤ 2 * Real.pi * 1050 := by
    have h1 := unnormalizedDensity_le (extend f) x
    have h2 := neg_potential_le_1050 hf x
    have h3 : max (0 : ℝ) (-potential (extend f) x - 1 / 10) ≤ 1050 := max_le (by norm_num) (by linarith)
    exact le_trans h1 (mul_le_mul_of_nonneg_left h3 (by positivity))
  have hpi : Real.pi < 3.15 := Real.pi_lt_d2
  unfold C0
  have hunn := unnormalizedDensity_nonneg (extend f) x
  nlinarith

lemma massUpdate_holder_of_K {f : RadSpace} (hf : f ∈ K)
    {r₁ r₂ : ℝ} (hr₁ : r₁ ∈ Set.Icc (0 : ℝ) 4) (hr₂ : r₂ ∈ Set.Icc (0 : ℝ) 4) :
    |massUpdate (extend f) (polarPlane r₁ 0) - massUpdate (extend f) (polarPlane r₂ 0)| ≤
      L0 * Real.sqrt |r₁ - r₂| := by
  unfold massUpdate
  rw [← mul_sub, abs_mul]
  have hAnn : 0 ≤ diskMass / unnormalizedMass (extend f) := by
    unfold diskMass; have := unnormalizedMass_ge_of_K hf; positivity
  rw [abs_of_nonneg hAnn]
  have hA := amplitude_le_three hf
  have hu := unnormalizedDensity_holder_of_K hf hr₁ hr₂
  unfold L0
  nlinarith [Real.sqrt_nonneg |r₁ - r₂|]

/-! ### Section 6: Compactness, Convexity, Nonemptiness of `K`, and Continuity of `T_rad` -/

lemma K_convex : Convex ℝ K := by
  intro f hf g hg a b ha hb hab
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩
  · intro r
    change 0 ≤ a * f r + b * g r
    exact add_nonneg (mul_nonneg ha (hf.1 r)) (mul_nonneg hb (hg.1 r))
  · intro r
    change a * f r + b * g r ≤ C0
    calc a * f r + b * g r ≤ a * C0 + b * C0 :=
          add_le_add (mul_le_mul_of_nonneg_left (hf.2.1 r) ha)
            (mul_le_mul_of_nonneg_left (hg.2.1 r) hb)
      _ = (a + b) * C0 := by ring
      _ = C0 := by rw [hab, one_mul]
  · change a * f ⟨4, by norm_num⟩ + b * g ⟨4, by norm_num⟩ = 0
    rw [hf.2.2.1, hg.2.2.1]; ring
  · intro r₁ r₂ h12
    change a * f r₂ + b * g r₂ ≤ a * f r₁ + b * g r₁
    exact add_le_add (mul_le_mul_of_nonneg_left (hf.2.2.2.1 h12) ha)
      (mul_le_mul_of_nonneg_left (hg.2.2.2.1 h12) hb)
  · have hext : extend (a • f + b • g) = fun x => a * extend f x + b * extend g x := by
      funext x; rw [extend_add, extend_smul, extend_smul]
    rw [hext, integral_add ((extend_integrable hf.2.2.1).const_mul a)
      ((extend_integrable hg.2.2.1).const_mul b),
      integral_const_mul, integral_const_mul, hf.2.2.2.2.1, hg.2.2.2.2.1]
    calc a * diskMass + b * diskMass = (a + b) * diskMass := by ring
      _ = diskMass := by rw [hab, one_mul]
  · intro r₁ r₂
    change |(a * f r₁ + b * g r₁) - (a * f r₂ + b * g r₂)| ≤ L0 * Real.sqrt |r₁.val - r₂.val|
    have hsplit : (a * f r₁ + b * g r₁) - (a * f r₂ + b * g r₂) =
        a * (f r₁ - f r₂) + b * (g r₁ - g r₂) := by ring
    rw [hsplit]
    calc |a * (f r₁ - f r₂) + b * (g r₁ - g r₂)|
        ≤ |a * (f r₁ - f r₂)| + |b * (g r₁ - g r₂)| := abs_add_le _ _
      _ = a * |f r₁ - f r₂| + b * |g r₁ - g r₂| := by
          rw [abs_mul, abs_mul, abs_of_nonneg ha, abs_of_nonneg hb]
      _ ≤ a * (L0 * Real.sqrt |r₁.val - r₂.val|) + b * (L0 * Real.sqrt |r₁.val - r₂.val|) :=
          add_le_add (mul_le_mul_of_nonneg_left (hf.2.2.2.2.2 r₁ r₂) ha)
            (mul_le_mul_of_nonneg_left (hg.2.2.2.2.2 r₁ r₂) hb)
      _ = (a + b) * (L0 * Real.sqrt |r₁.val - r₂.val|) := by ring
      _ = L0 * Real.sqrt |r₁.val - r₂.val| := by rw [hab, one_mul]

lemma extend_mass_continuous : Continuous (fun f : RadSpace => ∫ x : Plane, extend f x) := by
  rw [Metric.continuous_iff]
  intro f ε hε
  refine ⟨ε / (16 * Real.pi + 1), by positivity, fun g hg => ?_⟩
  rw [Real.dist_eq]
  have hmass_eq : (∫ x : Plane, extend g x) - (∫ x : Plane, extend f x) =
      2 * Real.pi * ∫ s in Set.Ioo (0 : ℝ) 4, s * (radVal g s - radVal f s) := by
    rw [extend_mass_eq_Ioo g, extend_mass_eq_Ioo f, ← mul_sub]
    congr 1
    have hint : ∀ h : RadSpace, IntegrableOn (fun s => s * radVal h s) (Set.Ioo (0 : ℝ) 4) volume :=
      fun h => ((continuousOn_id.mul (radVal_continuousOn h)).integrableOn_Icc).mono_set
        Set.Ioo_subset_Icc_self
    rw [← integral_sub (hint g) (hint f)]
    refine setIntegral_congr_fun measurableSet_Ioo fun s _ => by ring
  rw [hmass_eq, abs_mul, abs_of_pos (by positivity : (0 : ℝ) < 2 * Real.pi)]
  have hdist : ‖g - f‖ < ε / (16 * Real.pi + 1) := by simpa [dist_eq_norm] using hg
  have hle : |∫ s in Set.Ioo (0 : ℝ) 4, s * (radVal g s - radVal f s)| ≤ 8 * ‖g - f‖ := by
    have hnorm := norm_integral_le_integral_norm
      (f := fun s => s * (radVal g s - radVal f s)) (μ := volume.restrict (Set.Ioo (0 : ℝ) 4))
    have hint1 : IntegrableOn (fun s => ‖s * (radVal g s - radVal f s)‖) (Set.Ioo (0 : ℝ) 4) volume :=
      (((continuousOn_id.mul ((radVal_continuousOn g).sub (radVal_continuousOn f))).integrableOn_Icc).mono_set
        Set.Ioo_subset_Icc_self).norm
    have hint2 : IntegrableOn (fun s => s * ‖g - f‖) (Set.Ioo (0 : ℝ) 4) volume :=
      ((continuous_id.mul continuous_const).integrableOn_Icc).mono_set Set.Ioo_subset_Icc_self
    have hmono : ∫ s in Set.Ioo (0 : ℝ) 4, ‖s * (radVal g s - radVal f s)‖ ≤
        ∫ s in Set.Ioo (0 : ℝ) 4, s * ‖g - f‖ := by
      refine setIntegral_mono_on hint1 hint2 measurableSet_Ioo fun s hs => ?_
      rw [Real.norm_eq_abs, abs_mul, abs_of_pos hs.1]
      have hdiff : |radVal g s - radVal f s| ≤ ‖g - f‖ := by
        rw [radVal_of_mem g ⟨hs.1.le, hs.2.le⟩, radVal_of_mem f ⟨hs.1.le, hs.2.le⟩]
        exact (g - f).norm_coe_le_norm ⟨s, hs.1.le, hs.2.le⟩
      exact mul_le_mul_of_nonneg_left hdiff hs.1.le
    have heval : ∫ s in Set.Ioo (0 : ℝ) 4, s * ‖g - f‖ = 8 * ‖g - f‖ := by
      rw [← integral_Ioc_eq_integral_Ioo, ← intervalIntegral.integral_of_le (by norm_num : (0 : ℝ) ≤ 4),
        intervalIntegral.integral_mul_const, integral_id]
      ring
    simpa [Real.norm_eq_abs] using le_trans hnorm (le_trans hmono heval.le)
  have hpi : 0 < Real.pi := Real.pi_pos
  have : 2 * Real.pi * |∫ s in Set.Ioo (0 : ℝ) 4, s * (radVal g s - radVal f s)| ≤
      16 * Real.pi * ‖g - f‖ := by nlinarith
  have h1 : 16 * Real.pi * ‖g - f‖ < 16 * Real.pi * (ε / (16 * Real.pi + 1)) :=
    mul_lt_mul_of_pos_left hdist (by positivity)
  have h2 : 16 * Real.pi * (ε / (16 * Real.pi + 1)) < ε := by
    have hpos : 0 < 16 * Real.pi + 1 := by positivity
    rw [mul_div_assoc', div_lt_iff₀ hpos]
    nlinarith
  linarith

lemma K_closed : IsClosed K := by
  have heval_cont : ∀ r : I4, Continuous (fun f : RadSpace => f r) :=
    fun r => continuous_eval_const r
  have h1 : IsClosed {f : RadSpace | ∀ r : I4, 0 ≤ f r} := by
    rw [show {f : RadSpace | ∀ r : I4, 0 ≤ f r} = ⋂ r : I4, {f | 0 ≤ f r} by ext; simp]
    exact isClosed_iInter fun r => isClosed_le continuous_const (heval_cont r)
  have h2 : IsClosed {f : RadSpace | ∀ r : I4, f r ≤ C0} := by
    rw [show {f : RadSpace | ∀ r : I4, f r ≤ C0} = ⋂ r : I4, {f | f r ≤ C0} by ext; simp]
    exact isClosed_iInter fun r => isClosed_le (heval_cont r) continuous_const
  have h3 : IsClosed {f : RadSpace | f ⟨4, by norm_num⟩ = 0} :=
    isClosed_eq (heval_cont _) continuous_const
  have h4 : IsClosed {f : RadSpace | Antitone f} := by
    have heq : {f : RadSpace | Antitone f} =
        ⋂ (r₁ : I4) (r₂ : I4) (_ : r₁ ≤ r₂), {f | f r₂ ≤ f r₁} := by
      ext f; simp only [Set.mem_ofPred_eq, Set.mem_iInter]
      exact ⟨fun h r₁ r₂ h12 => h h12, fun h r₁ r₂ h12 => h r₁ r₂ h12⟩
    rw [heq]
    exact isClosed_iInter fun r₁ => isClosed_iInter fun r₂ => isClosed_iInter fun _ =>
      isClosed_le (heval_cont r₂) (heval_cont r₁)
  have h5 : IsClosed {f : RadSpace | (∫ x : Plane, extend f x) = diskMass} :=
    isClosed_eq extend_mass_continuous continuous_const
  have h6 : IsClosed {f : RadSpace | ∀ r₁ r₂ : I4, |f r₁ - f r₂| ≤ L0 * Real.sqrt |r₁.val - r₂.val|} := by
    have heq : {f : RadSpace | ∀ r₁ r₂ : I4, |f r₁ - f r₂| ≤ L0 * Real.sqrt |r₁.val - r₂.val|} =
        ⋂ (r₁ : I4) (r₂ : I4), {f | |f r₁ - f r₂| ≤ L0 * Real.sqrt |r₁.val - r₂.val|} := by
      ext f; simp only [Set.mem_ofPred_eq, Set.mem_iInter]
    rw [heq]
    exact isClosed_iInter fun r₁ => isClosed_iInter fun r₂ =>
      isClosed_le (((heval_cont r₁).sub (heval_cont r₂)).abs) continuous_const
  exact h1.inter (h2.inter (h3.inter (h4.inter (h5.inter h6))))

lemma K_compact : IsCompact K := by
  refine BoundedContinuousFunction.arzela_ascoli₂ (Set.Icc (0 : ℝ) C0) isCompact_Icc K K_closed
    (fun f r hf => ⟨hf.1 r, hf.2.1 r⟩) ?_
  intro r₁
  rw [Metric.equicontinuousAt_iff]
  intro ε hε
  have hL0 : 0 < L0 := by norm_num [L0]
  refine ⟨(ε / (L0 + 1)) ^ 2, by positivity, fun r₂ hr₂ ⟨f, hf⟩ => ?_⟩
  rw [Real.dist_eq, abs_sub_comm]
  have hdist : |r₂.val - r₁.val| < (ε / (L0 + 1)) ^ 2 := by
    simpa [Subtype.dist_eq, Real.dist_eq] using hr₂
  have hsqrt : Real.sqrt |r₂.val - r₁.val| < ε / (L0 + 1) := by
    calc Real.sqrt |r₂.val - r₁.val| < Real.sqrt ((ε / (L0 + 1)) ^ 2) :=
          Real.sqrt_lt_sqrt (abs_nonneg _) hdist
      _ = ε / (L0 + 1) := Real.sqrt_sq (by positivity)
  have hle := hf.2.2.2.2.2 r₂ r₁
  have hmul : L0 * Real.sqrt |r₂.val - r₁.val| < L0 * (ε / (L0 + 1)) :=
    mul_lt_mul_of_pos_left hsqrt hL0
  have hlt : L0 * (ε / (L0 + 1)) < ε := by
    rw [mul_div_assoc', div_lt_iff₀ (by linarith)]
    nlinarith
  linarith

lemma K_nonempty : K.Nonempty := by
  let c : ℝ := 9 / (640 * Real.pi)
  have hc : 0 < c := by dsimp [c]; positivity
  let f0 : RadSpace := BoundedContinuousFunction.mkOfCompact
    ⟨fun r : I4 => c * (4 - r.val), continuous_const.mul (continuous_const.sub continuous_subtype_val)⟩
  refine ⟨f0, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · intro r; change 0 ≤ c * (4 - r.val); exact mul_nonneg hc.le (by linarith [r.2.2])
  · intro r; change c * (4 - r.val) ≤ C0
    have hpi3 : (3 : ℝ) < Real.pi := Real.pi_gt_three
    have hc1 : c ≤ 1 := by dsimp [c]; rw [div_le_one (by positivity)]; linarith
    unfold C0; nlinarith [r.2.1, r.2.2]
  · change c * (4 - 4) = 0; ring
  · intro r₁ r₂ h12
    change c * (4 - r₂.val) ≤ c * (4 - r₁.val)
    have h : r₁.val ≤ r₂.val := h12
    nlinarith
  · rw [extend_mass_eq_Ioo, ← integral_Ioc_eq_integral_Ioo,
      ← intervalIntegral.integral_of_le (by norm_num : (0 : ℝ) ≤ 4)]
    have heq : Set.EqOn (fun s => s * radVal f0 s) (fun s => c * (4 * s - s ^ 2)) (Set.uIcc 0 4) := by
      intro s hs
      rw [Set.uIcc_of_le (by norm_num : (0 : ℝ) ≤ 4)] at hs
      dsimp only
      rw [radVal_of_mem f0 hs]
      change s * (c * (4 - s)) = c * (4 * s - s ^ 2)
      ring
    rw [intervalIntegral.integral_congr heq, intervalIntegral.integral_const_mul,
      intervalIntegral.integral_sub (f := fun s : ℝ => 4 * s) (g := fun s : ℝ => s ^ 2)
        ((continuous_const.mul continuous_id).intervalIntegrable _ _)
        ((continuous_id.pow 2).intervalIntegrable _ _),
      intervalIntegral.integral_const_mul, integral_id, integral_pow]
    dsimp [c]; unfold diskMass
    have hpi : Real.pi ≠ 0 := Real.pi_pos.ne'
    field_simp [hpi]
    ring
  · intro r₁ r₂
    change |c * (4 - r₁.val) - c * (4 - r₂.val)| ≤ L0 * Real.sqrt |r₁.val - r₂.val|
    have heq : c * (4 - r₁.val) - c * (4 - r₂.val) = -(c * (r₁.val - r₂.val)) := by ring
    rw [heq, abs_neg, abs_mul, abs_of_pos hc]
    have hle4 : |r₁.val - r₂.val| ≤ 4 :=
      abs_le.mpr ⟨by linarith [r₁.2.1, r₂.2.2], by linarith [r₁.2.2, r₂.2.1]⟩
    have hsq : Real.sqrt |r₁.val - r₂.val| ≤ 2 := by
      calc Real.sqrt |r₁.val - r₂.val| ≤ Real.sqrt (2 ^ 2) := Real.sqrt_le_sqrt (by linarith)
        _ = 2 := Real.sqrt_sq (by norm_num)
    have hmul := Real.mul_self_sqrt (abs_nonneg (r₁.val - r₂.val))
    have hpi3 : (3 : ℝ) < Real.pi := Real.pi_gt_three
    have hc1 : c ≤ 1 := by dsimp [c]; rw [div_le_one (by positivity)]; linarith
    unfold L0
    nlinarith [Real.sqrt_nonneg |r₁.val - r₂.val|]

open Classical in
/-- The radial mass-update operator `T_rad : RadSpace → RadSpace`. -/
noncomputable def T_rad (f : RadSpace) : RadSpace :=
  if hf : f ∈ K then
    BoundedContinuousFunction.mkOfCompact
      ⟨fun r : I4 => massUpdate (extend f) (polarPlane r.val 0),
        (unnormalizedDensity_continuous_of_K hf).comp
          (continuous_polarPlane_zero.comp continuous_subtype_val) |>.const_mul _⟩
  else 0

lemma T_rad_apply_of_mem {f : RadSpace} (hf : f ∈ K) (r : I4) :
    T_rad f r = massUpdate (extend f) (polarPlane r.val 0) := by
  unfold T_rad
  rw [dite_eq_left_of_eq_true (eq_true hf)]
  rfl

lemma extend_T_rad_eq_massUpdate {f : RadSpace} (hf : f ∈ K) (x : Plane) :
    extend (T_rad f) x = massUpdate (extend f) x := by
  by_cases hx : ‖x‖ ≤ 4
  · rw [extend_apply_le hx, T_rad_apply_of_mem hf]
    exact (massUpdate_radial_of_radial (extend_radial f) x (polarPlane ‖x‖ 0)
      (by rw [norm_polarPlane (norm_nonneg x)])).symm
  · have hge : 4 ≤ ‖x‖ := le_of_lt (not_le.mp hx)
    rw [extend_apply_gt (not_le.mp hx)]
    unfold massUpdate
    rw [unnormalizedDensity_zero_outer_of_K hf hge, mul_zero]

lemma T_rad_maps : Set.MapsTo T_rad K K := by
  intro f hf
  have hAnn : 0 ≤ diskMass / unnormalizedMass (extend f) := by
    unfold diskMass; have := unnormalizedMass_ge_of_K hf; positivity
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩
  · intro r
    rw [T_rad_apply_of_mem hf r]
    unfold massUpdate
    exact mul_nonneg hAnn (unnormalizedDensity_nonneg _ _)
  · intro r
    rw [T_rad_apply_of_mem hf r]
    exact massUpdate_le_C0_of_K hf _
  · rw [T_rad_apply_of_mem hf]
    unfold massUpdate
    rw [unnormalizedDensity_zero_outer_of_K hf (by rw [norm_polarPlane (by norm_num)]), mul_zero]
  · intro r₁ r₂ h12
    rw [T_rad_apply_of_mem hf r₁, T_rad_apply_of_mem hf r₂]
    unfold massUpdate
    exact mul_le_mul_of_nonneg_left
      (unnormalizedDensity_antitone_of_radial_antitone (K_antitone_plane hf)
        (extend_kernelIntegrable hf.2.2.1) (phaseDensity_integrable (extend f)) r₁.2.1 h12)
      hAnn
  · have hext : extend (T_rad f) = massUpdate (extend f) := funext (extend_T_rad_eq_massUpdate hf)
    rw [hext]
    unfold massUpdate
    rw [integral_const_mul]
    have hpos : 0 < unnormalizedMass (extend f) := lt_of_lt_of_le (by norm_num) (unnormalizedMass_ge_of_K hf)
    change (diskMass / unnormalizedMass (extend f)) * unnormalizedMass (extend f) = diskMass
    exact div_mul_cancel₀ _ hpos.ne'
  · intro r₁ r₂
    rw [T_rad_apply_of_mem hf r₁, T_rad_apply_of_mem hf r₂]
    exact massUpdate_holder_of_K hf r₁.2 r₂.2

/-- Continuity of `T_rad` on `K` (in fact Lipschitz in uniform norm). -/
lemma T_rad_continuousOn : ContinuousOn T_rad K := by
  rw [Metric.continuousOn_iff]
  intro f₁ hf₁ ε hε
  let C_lip : ℝ := 3 * (32 * Real.pi ^ 2) + 30 * (512 * Real.pi ^ 3) * (2 * Real.pi * 1050) + 1
  have hClip : 0 < C_lip := by dsimp [C_lip]; positivity
  refine ⟨ε / C_lip, div_pos hε hClip, fun f₂ hf₂ hdist => ?_⟩
  have hnorm_lt : ‖f₁ - f₂‖ < ε / C_lip := by
    simpa [dist_eq_norm, norm_sub_rev] using hdist
  have hu_diff : ∀ x : Plane, ‖x‖ ≤ 4 →
      |unnormalizedDensity (extend f₁) x - unnormalizedDensity (extend f₂) x| ≤
        32 * Real.pi ^ 2 * ‖f₁ - f₂‖ := by
    intro x hx
    have hrad1 := unnormalizedDensity_radial_of_radial (extend_radial f₁) x (polarPlane ‖x‖ 0)
      (by rw [norm_polarPlane (norm_nonneg x)])
    have hrad2 := unnormalizedDensity_radial_of_radial (extend_radial f₂) x (polarPlane ‖x‖ 0)
      (by rw [norm_polarPlane (norm_nonneg x)])
    rw [hrad1, hrad2, unnormalizedDensity_polar_eq_velProfile, unnormalizedDensity_polar_eq_velProfile]
    have hV := neg_potential_lip_f hf₁ hf₂ (x := polarPlane ‖x‖ 0)
      (by rw [norm_polarPlane (norm_nonneg x)]; exact hx)
    calc |velProfile ‖x‖ (-potential (extend f₁) (polarPlane ‖x‖ 0)) -
          velProfile ‖x‖ (-potential (extend f₂) (polarPlane ‖x‖ 0))|
        ≤ 2 * Real.pi * |-potential (extend f₁) (polarPlane ‖x‖ 0) -
            (-potential (extend f₂) (polarPlane ‖x‖ 0))| := velProfile_sub_V_le _ _ _
      _ ≤ 2 * Real.pi * (16 * Real.pi * ‖f₁ - f₂‖) :=
          mul_le_mul_of_nonneg_left hV (by positivity)
      _ = 32 * Real.pi ^ 2 * ‖f₁ - f₂‖ := by ring
  have hM_diff : |unnormalizedMass (extend f₁) - unnormalizedMass (extend f₂)| ≤
      512 * Real.pi ^ 3 * ‖f₁ - f₂‖ := by
    unfold unnormalizedMass
    rw [← integral_sub (unnormalizedDensity_integrable_of_K hf₁) (unnormalizedDensity_integrable_of_K hf₂)]
    have hvol4 : volume (Metric.closedBall (0 : Plane) 4) < ⊤ := by
      rw [EuclideanSpace.volume_closedBall_fin_two]
      exact ENNReal.mul_lt_top (ENNReal.pow_lt_top ENNReal.ofReal_lt_top) ENNReal.ofReal_lt_top
    let dom : Plane → ℝ :=
      (Metric.closedBall (0 : Plane) 4).indicator (fun _ => 32 * Real.pi ^ 2 * ‖f₁ - f₂‖)
    have hdom_int : Integrable dom volume :=
      (integrableOn_const (hs := hvol4.ne)).integrable_indicator measurableSet_closedBall
    have hpt : ∀ x : Plane,
        ‖unnormalizedDensity (extend f₁) x - unnormalizedDensity (extend f₂) x‖ ≤ dom x := by
      intro x
      rw [Real.norm_eq_abs]
      by_cases hx : ‖x‖ ≤ 4
      · have hmem : x ∈ Metric.closedBall (0 : Plane) 4 := by
          simpa [Metric.mem_closedBall, dist_zero_right] using hx
        dsimp [dom]; rw [Set.indicator_of_mem hmem]
        exact hu_diff x hx
      · have hge : 4 ≤ ‖x‖ := le_of_lt (not_le.mp hx)
        rw [unnormalizedDensity_zero_outer_of_K hf₁ hge,
          unnormalizedDensity_zero_outer_of_K hf₂ hge, sub_self, abs_zero]
        exact Set.indicator_nonneg (fun _ _ => by positivity) _
    have hnorm_le : |∫ x : Plane, (unnormalizedDensity (extend f₁) x - unnormalizedDensity (extend f₂) x)| ≤
        ∫ x : Plane, ‖unnormalizedDensity (extend f₁) x - unnormalizedDensity (extend f₂) x‖ := by
      simpa [Real.norm_eq_abs] using norm_integral_le_integral_norm
        (fun x : Plane => unnormalizedDensity (extend f₁) x - unnormalizedDensity (extend f₂) x)
    have hle := le_trans hnorm_le
      (integral_mono ((unnormalizedDensity_integrable_of_K hf₁).sub
        (unnormalizedDensity_integrable_of_K hf₂)).norm hdom_int hpt)
    have heval : ∫ x : Plane, dom x = 512 * Real.pi ^ 3 * ‖f₁ - f₂‖ := by
      dsimp [dom]
      rw [integral_indicator measurableSet_closedBall, setIntegral_const, smul_eq_mul,
        Measure.real_def, EuclideanSpace.volume_closedBall_fin_two, ENNReal.toReal_mul,
        ENNReal.toReal_pow, ENNReal.toReal_ofReal (by norm_num : (0 : ℝ) ≤ 4),
        ENNReal.toReal_ofReal Real.pi_pos.le]
      ring
    linarith
  have hM1 : (1 : ℝ) / 10 ≤ unnormalizedMass (extend f₁) := unnormalizedMass_ge_of_K hf₁
  have hM2 : (1 : ℝ) / 10 ≤ unnormalizedMass (extend f₂) := unnormalizedMass_ge_of_K hf₂
  have hdist_le : dist (T_rad f₂) (T_rad f₁) ≤ C_lip * ‖f₁ - f₂‖ := by
    rw [BoundedContinuousFunction.dist_le (mul_nonneg hClip.le (norm_nonneg _))]
    intro r
    rw [Real.dist_eq, abs_sub_comm, T_rad_apply_of_mem hf₁ r, T_rad_apply_of_mem hf₂ r]
    set x := polarPlane r.val 0
    have hxn : ‖x‖ ≤ 4 := by rw [norm_polarPlane r.2.1]; exact r.2.2
    set M1 := unnormalizedMass (extend f₁)
    set M2 := unnormalizedMass (extend f₂)
    set u1 := unnormalizedDensity (extend f₁) x
    set u2 := unnormalizedDensity (extend f₂) x
    have hu2_le : |u2| ≤ 2 * Real.pi * 1050 := by
      rw [abs_of_nonneg (unnormalizedDensity_nonneg _ _)]
      have h1 := unnormalizedDensity_le (extend f₂) x
      have h2 := neg_potential_le_1050 hf₂ x
      have h3 : max (0 : ℝ) (-potential (extend f₂) x - 1 / 10) ≤ 1050 :=
        max_le (by norm_num) (by linarith)
      exact le_trans h1 (mul_le_mul_of_nonneg_left h3 (by positivity))
    have hsplit : massUpdate (extend f₁) x - massUpdate (extend f₂) x =
        (diskMass / M1) * (u1 - u2) + diskMass * ((M2 - M1) / (M1 * M2)) * u2 := by
      unfold massUpdate
      change (diskMass / M1) * u1 - (diskMass / M2) * u2 = _
      have hM1ne : M1 ≠ 0 := by linarith
      have hM2ne : M2 ≠ 0 := by linarith
      field_simp [hM1ne, hM2ne]
      ring
    rw [hsplit]
    have hA1 : diskMass / M1 ≤ 3 := amplitude_le_three hf₁
    have hA1nn : 0 ≤ diskMass / M1 := by unfold diskMass; positivity
    have hterm1 : |(diskMass / M1) * (u1 - u2)| ≤ 3 * (32 * Real.pi ^ 2 * ‖f₁ - f₂‖) := by
      rw [abs_mul, abs_of_nonneg hA1nn]
      exact mul_le_mul hA1 (hu_diff x hxn) (abs_nonneg _) (by norm_num)
    have hterm2 : |diskMass * ((M2 - M1) / (M1 * M2)) * u2| ≤
        30 * (512 * Real.pi ^ 3 * ‖f₁ - f₂‖) * (2 * Real.pi * 1050) := by
      rw [abs_mul, abs_mul, abs_div, abs_of_pos (by unfold diskMass; norm_num : (0 : ℝ) < diskMass),
        abs_of_pos (by positivity : 0 < M1 * M2), abs_sub_comm]
      have hinv : diskMass / (M1 * M2) ≤ 30 := by
        unfold diskMass
        rw [div_le_iff₀ (by positivity)]
        nlinarith
      have hfrac : diskMass * (|M1 - M2| / (M1 * M2)) ≤ 30 * (512 * Real.pi ^ 3 * ‖f₁ - f₂‖) := by
        calc diskMass * (|M1 - M2| / (M1 * M2))
            = (diskMass / (M1 * M2)) * |M1 - M2| := by ring
          _ ≤ 30 * (512 * Real.pi ^ 3 * ‖f₁ - f₂‖) :=
              mul_le_mul hinv hM_diff (abs_nonneg _) (by norm_num)
      exact mul_le_mul hfrac hu2_le (abs_nonneg _) (by positivity)
    calc |(diskMass / M1) * (u1 - u2) + diskMass * ((M2 - M1) / (M1 * M2)) * u2|
        ≤ |(diskMass / M1) * (u1 - u2)| + |diskMass * ((M2 - M1) / (M1 * M2)) * u2| :=
          abs_add_le _ _
      _ ≤ 3 * (32 * Real.pi ^ 2 * ‖f₁ - f₂‖) +
          30 * (512 * Real.pi ^ 3 * ‖f₁ - f₂‖) * (2 * Real.pi * 1050) :=
          add_le_add hterm1 hterm2
      _ ≤ C_lip * ‖f₁ - f₂‖ := by
          dsimp [C_lip]
          nlinarith [norm_nonneg (f₁ - f₂)]
  have hlt : C_lip * ‖f₁ - f₂‖ < ε := by
    have := mul_lt_mul_of_pos_left hnorm_lt hClip
    rwa [mul_div_cancel₀ _ hClip.ne'] at this
  exact lt_of_le_of_lt hdist_le hlt

/-! ### Section 7: Final Fixed-Point Assembly -/

lemma admissible_of_mem_K {f : RadSpace} (hf : f ∈ K) : AdmissibleDensity (extend f) where
  continuous := extend_continuous hf.2.2.1
  compactSupport := extend_hasCompactSupport f
  nonnegative := K_nonneg hf
  radial := extend_radial f
  integrable := extend_integrable hf.2.2.1
  mass := hf.2.2.2.2.1
  kernelIntegrable := extend_kernelIntegrable hf.2.2.1
  phaseIntegrable := phaseDensity_integrable (extend f)
  unnormalizedIntegrable := unnormalizedDensity_integrable_of_K hf
  unnormalizedMassPositive := lt_of_lt_of_le (by norm_num) (unnormalizedMass_ge_of_K hf)

theorem figure_one_fixed_point_of_schauder
    (hschauder : ∀ {E : Type} [NormedAddCommGroup E] [NormedSpace ℝ E]
      {S : Set E}, IsCompact S → Convex ℝ S → S.Nonempty →
      ∀ {T : E → E}, ContinuousOn T S → Set.MapsTo T S S → ∃ x ∈ S, T x = x) :
    ∃ ρ : Plane → ℝ, AdmissibleDensity ρ ∧ massUpdate ρ = ρ := by
  obtain ⟨f, hfK, hfix⟩ := hschauder K_compact K_convex K_nonempty T_rad_continuousOn T_rad_maps
  refine ⟨extend f, admissible_of_mem_K hfK, ?_⟩
  funext x
  rw [← extend_T_rad_eq_massUpdate hfK x, hfix]


theorem figure_one_fixed_point :
    ∃ ρ : Plane → ℝ, AdmissibleDensity ρ ∧ massUpdate ρ = ρ := by
  obtain ⟨f, hfK, hfix⟩ :=
    SchauderFP.schauder_fixed_point K_compact K_convex K_nonempty T_rad_continuousOn T_rad_maps
  refine ⟨extend f, admissible_of_mem_K hfK, ?_⟩
  funext x
  rw [← extend_T_rad_eq_massUpdate hfK x, hfix]

end VlasovDisk
