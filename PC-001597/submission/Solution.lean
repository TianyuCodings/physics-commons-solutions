module

public import Mathlib

@[expose] public section

open Set
open scoped Matrix

namespace PC001597

abbrev Plane := EuclideanSpace ℝ (Fin 2)
abbrev BoundaryCircle := AddCircle (1 : ℝ)

/-- Ordered distinct boundary parameters, with their subspace topology. -/
abbrev Phase := {p : BoundaryCircle × BoundaryCircle // p.1 ≠ p.2}

def Phase.first (p : Phase) : BoundaryCircle := p.val.1
def Phase.second (p : Phase) : BoundaryCircle := p.val.2

abbrev BoundaryParametrization (K : Set Plane) :=
  BoundaryCircle ≃ₜ ↥(frontier K)

def boundaryPoint {K : Set Plane} (γ : BoundaryParametrization K)
    (s : BoundaryCircle) : Plane :=
  (γ s).val

def boundaryLift {K : Set Plane} (γ : BoundaryParametrization K) (s : ℝ) : Plane :=
  boundaryPoint γ (s : BoundaryCircle)

def IsRegularC2 {K : Set Plane} (γ : BoundaryParametrization K) : Prop :=
  ContDiff ℝ 2 (boundaryLift γ) ∧ ∀ s : ℝ, deriv (boundaryLift γ) s ≠ 0

/-- The graph of the map is the stationarity relation for the two oriented chords. -/
def IsBilliardMap {K : Set Plane} (γ : BoundaryParametrization K)
    (T : Phase ≃ₜ Phase) : Prop :=
  ∀ p q : Phase, T p = q ↔
    q.first = p.second ∧
    ∃ s : ℝ, (s : BoundaryCircle) = p.second ∧
      HasDerivAt
        (fun u : ℝ => gauge K (boundaryLift γ u - boundaryPoint γ p.first) +
          gauge K (boundaryPoint γ q.second - boundaryLift γ u))
        0 s

/-- An embedded circle whose first coordinate has a degree-one lift. -/
def WindsOnce (C : Set Phase) : Prop :=
  ∃ e : BoundaryCircle → Phase, Topology.IsEmbedding e ∧ range e = C ∧
    ∃ a : ℝ → ℝ, Continuous a ∧
      (∀ t : ℝ, a (t + 1) = a t + 1) ∧
      (∀ t : ℝ, (a t : BoundaryCircle) = (e (t : BoundaryCircle)).first)

/-- The leaves partition the phase space, are invariant, and have local product charts. -/
def HasInvariantFoliation (T : Phase ≃ₜ Phase) : Prop :=
  ∃ leaf : Phase → Set Phase,
    (∀ p, p ∈ leaf p) ∧
    (∀ p q, q ∈ leaf p → leaf q = leaf p) ∧
    (∀ p, T '' (leaf p) = leaf p ∧ WindsOnce (leaf p)) ∧
    ∀ p, ∃ U : Set Phase, IsOpen U ∧ p ∈ U ∧
      ∃ chart : (ℝ × ℝ) ≃ₜ ↥U,
        ∀ x y t : ℝ, (chart (y, t)).val ∈ leaf (chart (x, t)).val

end PC001597

section PC001597Helpers

section BialyHopfSection
open Set Filter MeasureTheory
open scoped Topology

namespace PC001597.BialyHopf

abbrev StripSet : Set (ℝ × ℝ) := {p : ℝ × ℝ | p.1 < p.2 ∧ p.2 < p.1 + 1}

/-! ### Elementary helper lemmas on `ℝ`, measurability, and monotone functions -/

private lemma measurable_ite_of_continuousOn {α β : Type*} [TopologicalSpace α]
    [MeasurableSpace α] [OpensMeasurableSpace α] [TopologicalSpace β] [MeasurableSpace β]
    [BorelSpace β] [Zero β] {s : Set α} {f : α → β} [DecidablePred (· ∈ s)]
    (hs : MeasurableSet s) (hf : ContinuousOn f s) :
    Measurable (fun x => if x ∈ s then f x else 0) := by
  refine measurable_of_isOpen fun U hU => ?_
  have h1 : (fun x => if x ∈ s then f x else 0) ⁻¹' U =
      (s ∩ f ⁻¹' U) ∪ (sᶜ ∩ (fun _ : α => (0 : β)) ⁻¹' U) := by
    ext x; by_cases hx : x ∈ s <;> simp [hx]
  rw [h1]
  have hcont : Continuous (s.domRestrict f) := continuousOn_iff_continuous_domRestrict.mp hf
  have hopen_sub : IsOpen ((s.domRestrict f) ⁻¹' U) := hU.preimage hcont
  rw [isOpen_induced_iff] at hopen_sub
  obtain ⟨V, hV_open, hV_eq⟩ := hopen_sub
  have hinter : s ∩ f ⁻¹' U = s ∩ V := by
    ext x
    constructor
    · rintro ⟨hx, hfx⟩
      have hmem : (⟨x, hx⟩ : s) ∈ (Subtype.val : s → α) ⁻¹' V := by
        rw [hV_eq]; exact hfx
      exact ⟨hx, hmem⟩
    · rintro ⟨hx, hVx⟩
      have hmem : (⟨x, hx⟩ : s) ∈ (s.domRestrict f) ⁻¹' U := by
        rw [← hV_eq]; exact hVx
      exact ⟨hx, hmem⟩
  rw [hinter]
  exact (hs.inter hV_open.measurableSet).union (hs.compl.inter (measurable_const hU.measurableSet))

private lemma periodic_add_int {f : ℝ → ℝ} (hper : ∀ x, f (x + 1) = f x + 1) (n : ℤ) (x : ℝ) :
    f (x + n) = f x + n := by
  have hnat : ∀ k : ℕ, ∀ y : ℝ, f (y + k) = f y + k := by
    intro k
    induction k with
    | zero => intro y; simp
    | succ k ih =>
      intro y
      have h1 : y + ↑(k + 1) = (y + k) + 1 := by push_cast; ring
      rw [h1, hper, ih]; push_cast; ring
  cases n with
  | ofNat k => simpa using hnat k x
  | negSucc k =>
    have h1 := hnat (k + 1) (x + Int.negSucc k)
    have h2 : (x + (Int.negSucc k : ℤ)) + ((k + 1 : ℕ) : ℝ) = x := by
      rw [Int.cast_negSucc]; push_cast; ring
    rw [h2] at h1
    rw [Int.cast_negSucc] at h1 ⊢
    push_cast at h1 ⊢
    linarith

private lemma periodic_sub_id_fract {f : ℝ → ℝ} (hper : ∀ x, f (x + 1) = f x + 1) (x : ℝ) :
    f x - x = f (Int.fract x) - Int.fract x := by
  have h := periodic_add_int hper ⌊x⌋ (Int.fract x)
  rw [Int.fract_add_floor] at h
  have h2 : Int.fract x + (⌊x⌋ : ℝ) = x := Int.fract_add_floor x
  linarith

private lemma continuous_strictMono_surjective_of_periodic
    {f : ℝ → ℝ} (hcont : Continuous f) (hmono : StrictMono f)
    (hper : ∀ x, f (x + 1) = f x + 1) : Function.Surjective f := by
  intro y
  obtain ⟨n, hn⟩ := exists_int_gt (y - f 0)
  obtain ⟨m, hm⟩ := exists_int_lt (y - f 0)
  have hlo : f m ≤ y := by
    have := periodic_add_int hper m 0; simp at this; linarith
  have hhi : y ≤ f n := by
    have := periodic_add_int hper n 0; simp at this; linarith
  have hmn : (m : ℝ) ≤ (n : ℝ) := by
    by_contra hlt; push Not at hlt
    have := hmono hlt; linarith
  obtain ⟨x, _, hx⟩ := intermediate_value_Icc hmn hcont.continuousOn ⟨hlo, hhi⟩
  exact ⟨x, hx⟩

private lemma monotone_of_deriv_nonneg_Ioo
    {f f' : ℝ → ℝ} {a b : ℝ}
    (hcont : ContinuousOn f (Icc a b))
    (hderiv : ∀ x ∈ Ioo a b, HasDerivAt f (f' x) x)
    (hnonneg : ∀ x ∈ Ioo a b, 0 ≤ f' x) :
    ∀ x ∈ Icc a b, ∀ y ∈ Icc a b, x ≤ y → f x ≤ f y := by
  intro x hx y hy hxy
  rcases eq_or_lt_of_le hxy with rfl | hlt
  · exact le_rfl
  · have hsub : Icc x y ⊆ Icc a b := Icc_subset_Icc hx.1 hy.2
    have hsub' : Ioo x y ⊆ Ioo a b := Ioo_subset_Ioo hx.1 hy.2
    obtain ⟨c, hc, hfc⟩ := exists_hasDerivAt_eq_slope f f' hlt (hcont.mono hsub)
      (fun z hz => hderiv z (hsub' hz))
    have h0 : 0 ≤ f' c := hnonneg c (hsub' hc)
    rw [hfc] at h0
    have hpos : 0 < y - x := sub_pos.mpr hlt
    exact sub_nonneg.mp ((div_nonneg_iff.mp h0).elim (fun h => h.1) (fun h => by linarith))

private lemma abs_sub_le_of_deriv_bound
    {f f' : ℝ → ℝ} {a b C : ℝ} (hab : a ≤ b)
    (hcont : ContinuousOn f (Icc a b))
    (hderiv : ∀ x ∈ Ioo a b, HasDerivAt f (f' x) x)
    (hbound : ∀ x ∈ Ioo a b, |f' x| ≤ C) :
    |f b - f a| ≤ C * (b - a) := by
  rcases eq_or_lt_of_le hab with rfl | hlt
  · simp
  · obtain ⟨c, hc, hfc⟩ := exists_hasDerivAt_eq_slope f f' hlt hcont hderiv
    have hb : |f' c| ≤ C := hbound c hc
    rw [hfc, abs_div, abs_of_pos (sub_pos.mpr hlt)] at hb
    exact (div_le_iff₀ (sub_pos.mpr hlt)).mp hb

/-- Rational-grid `limsup` and `liminf` on `(0, ε)` for a continuous bounded function. -/
private abbrev PosRatBelow (r : ℝ) := {q : ℚ // 0 < (q : ℝ) ∧ (q : ℝ) < r}

private lemma nonempty_posRatBelow {r : ℝ} (hr : 0 < r) : Nonempty (PosRatBelow r) := by
  obtain ⟨q, hq1, hq2⟩ := exists_rat_btwn hr
  exact ⟨⟨q, hq1, hq2⟩⟩

private noncomputable def ratSupBelow (φ : ℝ → ℝ) (r : ℝ) : ℝ :=
  ⨆ q : PosRatBelow r, φ q.val

private noncomputable def ratInfBelow (φ : ℝ → ℝ) (r : ℝ) : ℝ :=
  ⨅ q : PosRatBelow r, φ q.val

private noncomputable def limsupPos (φ : ℝ → ℝ) (δ : ℝ) : ℝ :=
  ⨅ n : ℕ, ratSupBelow φ (min δ (1 / ((n : ℝ) + 1)))

private noncomputable def liminfPos (φ : ℝ → ℝ) (δ : ℝ) : ℝ :=
  ⨆ n : ℕ, ratInfBelow φ (min δ (1 / ((n : ℝ) + 1)))

private lemma ratSupBelow_le_of_bound {φ : ℝ → ℝ} {r M : ℝ} (hr : 0 < r)
    (hM : ∀ h ∈ Ioo 0 r, φ h ≤ M) : ratSupBelow φ r ≤ M := by
  have := nonempty_posRatBelow hr
  exact ciSup_le fun q => hM q.val ⟨q.prop.1, q.prop.2⟩

private lemma le_ratSupBelow_of_cont {φ : ℝ → ℝ} {r h : ℝ} {M : ℝ}
    (hcont : ContinuousOn φ (Ioo 0 r))
    (hbound : ∀ x ∈ Ioo 0 r, φ x ≤ M)
    (hh : h ∈ Ioo 0 r) : φ h ≤ ratSupBelow φ r := by
  by_contra hlt
  push Not at hlt
  set ε := φ h - ratSupBelow φ r
  have hε : 0 < ε := sub_pos.mpr hlt
  have hcontAt : ContinuousAt φ h := hcont.continuousAt (isOpen_Ioo.mem_nhds hh)
  rw [Metric.continuousAt_iff] at hcontAt
  obtain ⟨η, hη, hη_map⟩ := hcontAt (ε / 2) (half_pos hε)
  set lo := max 0 (h - η)
  set hi := min r (h + η)
  have hlohi : lo < hi := by
    simp only [lo, hi, lt_min_iff, max_lt_iff]
    exact ⟨⟨lt_trans hh.1 hh.2, by linarith [hh.2]⟩, ⟨by linarith [hh.1], by linarith⟩⟩
  obtain ⟨q, hq1, hq2⟩ := exists_rat_btwn hlohi
  have hq_mem : (q : ℝ) ∈ Ioo 0 r := ⟨lt_of_le_of_lt (le_max_left _ _) hq1,
    lt_of_lt_of_le hq2 (min_le_left _ _)⟩
  have hq_dist : dist (q : ℝ) h < η := by
    rw [Real.dist_eq, abs_lt]
    constructor
    · linarith [le_max_right (0 : ℝ) (h - η)]
    · linarith [min_le_right r (h + η)]
  have hφ_close := hη_map hq_dist
  rw [Real.dist_eq, abs_lt] at hφ_close
  have hbdd : BddAbove (range fun x : PosRatBelow r => φ x.val) :=
    ⟨M, by rintro _ ⟨x, rfl⟩; exact hbound x.val ⟨x.prop.1, x.prop.2⟩⟩
  have hle : φ q ≤ ratSupBelow φ r := le_ciSup hbdd ⟨q, hq_mem.1, hq_mem.2⟩
  linarith

private lemma le_ratInfBelow_of_bound {φ : ℝ → ℝ} {r m : ℝ} (hr : 0 < r)
    (hm : ∀ h ∈ Ioo 0 r, m ≤ φ h) : m ≤ ratInfBelow φ r := by
  have := nonempty_posRatBelow hr
  exact le_ciInf fun q => hm q.val ⟨q.prop.1, q.prop.2⟩

private lemma ratSupBelow_mono {φ : ℝ → ℝ} {r₁ r₂ M : ℝ} (hr₁ : 0 < r₁) (hle : r₁ ≤ r₂)
    (hbound : ∀ x ∈ Ioo 0 r₂, φ x ≤ M) : ratSupBelow φ r₁ ≤ ratSupBelow φ r₂ := by
  have := nonempty_posRatBelow hr₁
  have hbdd : BddAbove (range fun x : PosRatBelow r₂ => φ x.val) :=
    ⟨M, by rintro _ ⟨x, rfl⟩; exact hbound x.val ⟨x.prop.1, x.prop.2⟩⟩
  exact ciSup_le fun q => le_ciSup hbdd ⟨q.val, q.prop.1, lt_of_lt_of_le q.prop.2 hle⟩

private lemma ratInfBelow_anti {φ : ℝ → ℝ} {r₁ r₂ m : ℝ} (hr₁ : 0 < r₁) (hle : r₁ ≤ r₂)
    (hbound : ∀ x ∈ Ioo 0 r₂, m ≤ φ x) : ratInfBelow φ r₂ ≤ ratInfBelow φ r₁ := by
  have := nonempty_posRatBelow hr₁
  have hbdd : BddBelow (range fun x : PosRatBelow r₂ => φ x.val) :=
    ⟨m, by rintro _ ⟨x, rfl⟩; exact hbound x.val ⟨x.prop.1, x.prop.2⟩⟩
  exact le_ciInf fun q => ciInf_le hbdd ⟨q.val, q.prop.1, lt_of_lt_of_le q.prop.2 hle⟩

private lemma limsupPos_bounds {φ : ℝ → ℝ} {δ m M : ℝ} (hδ : 0 < δ)
    (hlo : ∀ h ∈ Ioo 0 δ, m ≤ φ h) (hhi : ∀ h ∈ Ioo 0 δ, φ h ≤ M) :
    m ≤ limsupPos φ δ ∧ limsupPos φ δ ≤ M := by
  have hrpos : ∀ n : ℕ, 0 < min δ (1 / ((n : ℝ) + 1)) := fun n => lt_min hδ (by positivity)
  have hle_M : ∀ n : ℕ, ratSupBelow φ (min δ (1 / ((n : ℝ) + 1))) ≤ M := fun n =>
    ratSupBelow_le_of_bound (hrpos n) (fun h hh => hhi h ⟨hh.1, lt_of_lt_of_le hh.2 (min_le_left _ _)⟩)
  have hge_m : ∀ n : ℕ, m ≤ ratSupBelow φ (min δ (1 / ((n : ℝ) + 1))) := fun n => by
    obtain ⟨q⟩ := nonempty_posRatBelow (hrpos n)
    have hbdd : BddAbove (range fun x : PosRatBelow (min δ (1 / ((n : ℝ) + 1))) => φ x.val) :=
      ⟨M, by rintro _ ⟨x, rfl⟩; exact hhi x.val ⟨x.prop.1, lt_of_lt_of_le x.prop.2 (min_le_left _ _)⟩⟩
    exact (hlo q.val ⟨q.prop.1, lt_of_lt_of_le q.prop.2 (min_le_left _ _)⟩).trans (le_ciSup hbdd q)
  constructor
  · exact le_ciInf hge_m
  · have hbdd : BddBelow (range fun n : ℕ => ratSupBelow φ (min δ (1 / ((n : ℝ) + 1)))) :=
      ⟨m, by rintro _ ⟨n, rfl⟩; exact hge_m n⟩
    exact (ciInf_le hbdd 0).trans (hle_M 0)

private lemma liminfPos_bounds {φ : ℝ → ℝ} {δ m M : ℝ} (hδ : 0 < δ)
    (hlo : ∀ h ∈ Ioo 0 δ, m ≤ φ h) (hhi : ∀ h ∈ Ioo 0 δ, φ h ≤ M) :
    m ≤ liminfPos φ δ ∧ liminfPos φ δ ≤ M := by
  have hrpos : ∀ n : ℕ, 0 < min δ (1 / ((n : ℝ) + 1)) := fun n => lt_min hδ (by positivity)
  have hge_m : ∀ n : ℕ, m ≤ ratInfBelow φ (min δ (1 / ((n : ℝ) + 1))) := fun n =>
    le_ratInfBelow_of_bound (hrpos n) (fun h hh => hlo h ⟨hh.1, lt_of_lt_of_le hh.2 (min_le_left _ _)⟩)
  have hle_M : ∀ n : ℕ, ratInfBelow φ (min δ (1 / ((n : ℝ) + 1))) ≤ M := fun n => by
    obtain ⟨q⟩ := nonempty_posRatBelow (hrpos n)
    have hbdd : BddBelow (range fun x : PosRatBelow (min δ (1 / ((n : ℝ) + 1))) => φ x.val) :=
      ⟨m, by rintro _ ⟨x, rfl⟩; exact hlo x.val ⟨x.prop.1, lt_of_lt_of_le x.prop.2 (min_le_left _ _)⟩⟩
    exact (ciInf_le hbdd q).trans (hhi q.val ⟨q.prop.1, lt_of_lt_of_le q.prop.2 (min_le_left _ _)⟩)
  constructor
  · have hbdd : BddAbove (range fun n : ℕ => ratInfBelow φ (min δ (1 / ((n : ℝ) + 1)))) :=
      ⟨M, by rintro _ ⟨n, rfl⟩; exact hle_M n⟩
    exact (hge_m 0).trans (le_ciSup hbdd 0)
  · exact ciSup_le hle_M

private lemma one_div_add_one_lt {η : ℝ} (hη : 0 < η) {N : ℕ} (hN : 1 / η < (N : ℝ)) :
    1 / ((N : ℝ) + 1) < η := by
  rw [div_lt_iff₀ (by positivity)]
  have h1 : 1 < (N : ℝ) * η := (div_lt_iff₀ hη).mp hN
  nlinarith

/-- If `a(h) + b(h) → c` as `h → 0⁺`, then `limsupPos a δ + liminfPos b δ = c`. -/
private lemma limsupPos_add_liminfPos_eq
    {a b : ℝ → ℝ} {δ c m M : ℝ} (hδ : 0 < δ)
    (ha_lo : ∀ h ∈ Ioo 0 δ, m ≤ a h) (ha_hi : ∀ h ∈ Ioo 0 δ, a h ≤ M)
    (hb_lo : ∀ h ∈ Ioo 0 δ, m ≤ b h) (hb_hi : ∀ h ∈ Ioo 0 δ, b h ≤ M)
    (hlim : Tendsto (fun h => a h + b h) (𝓝[>] 0) (𝓝 c)) :
    limsupPos a δ + liminfPos b δ = c := by
  have hrpos : ∀ n : ℕ, 0 < min δ (1 / ((n : ℝ) + 1)) := fun n => lt_min hδ (by positivity)
  have hr_anti : ∀ {n₁ n₂ : ℕ}, n₁ ≤ n₂ →
      min δ (1 / ((n₂ : ℝ) + 1)) ≤ min δ (1 / ((n₁ : ℝ) + 1)) := by
    intro n₁ n₂ hle
    apply min_le_min_left
    apply one_div_le_one_div_of_le (by positivity)
    have : (n₁ : ℝ) ≤ (n₂ : ℝ) := Nat.cast_le.mpr hle
    linarith
  have hge_a : ∀ n : ℕ, m ≤ ratSupBelow a (min δ (1 / ((n : ℝ) + 1))) := fun n => by
    obtain ⟨q⟩ := nonempty_posRatBelow (hrpos n)
    have hbdd : BddAbove (range fun x : PosRatBelow (min δ (1 / ((n : ℝ) + 1))) => a x.val) :=
      ⟨M, by rintro _ ⟨x, rfl⟩; exact ha_hi x.val ⟨x.prop.1, lt_of_lt_of_le x.prop.2 (min_le_left _ _)⟩⟩
    exact (ha_lo q.val ⟨q.prop.1, lt_of_lt_of_le q.prop.2 (min_le_left _ _)⟩).trans (le_ciSup hbdd q)
  have hle_b : ∀ n : ℕ, ratInfBelow b (min δ (1 / ((n : ℝ) + 1))) ≤ M := fun n => by
    obtain ⟨q⟩ := nonempty_posRatBelow (hrpos n)
    have hbdd : BddBelow (range fun x : PosRatBelow (min δ (1 / ((n : ℝ) + 1))) => b x.val) :=
      ⟨m, by rintro _ ⟨x, rfl⟩; exact hb_lo x.val ⟨x.prop.1, lt_of_lt_of_le x.prop.2 (min_le_left _ _)⟩⟩
    exact (ciInf_le hbdd q).trans (hb_hi q.val ⟨q.prop.1, lt_of_lt_of_le q.prop.2 (min_le_left _ _)⟩)
  have hbdd_a : BddBelow (range fun n : ℕ => ratSupBelow a (min δ (1 / ((n : ℝ) + 1)))) :=
    ⟨m, by rintro _ ⟨n, rfl⟩; exact hge_a n⟩
  have hbdd_b : BddAbove (range fun n : ℕ => ratInfBelow b (min δ (1 / ((n : ℝ) + 1)))) :=
    ⟨M, by rintro _ ⟨n, rfl⟩; exact hle_b n⟩
  apply le_antisymm
  · apply le_of_forall_pos_le_add
    intro ε hε
    rw [Metric.tendsto_nhdsWithin_nhds] at hlim
    obtain ⟨η, hη, hη_map⟩ := hlim ε hε
    obtain ⟨N, hN⟩ := exists_nat_gt (1 / η)
    have hrN : min δ (1 / ((N : ℝ) + 1)) < η :=
      lt_of_le_of_lt (min_le_right _ _) (one_div_add_one_lt hη hN)
    have hstep : ∀ k : ℕ, ratInfBelow b (min δ (1 / ((k : ℝ) + 1))) ≤ c + ε - limsupPos a δ := by
      intro k
      set n := max N k
      have hrn_lt_η : min δ (1 / ((n : ℝ) + 1)) < η :=
        lt_of_le_of_lt (hr_anti (le_max_left N k)) hrN
      have ha_le : limsupPos a δ ≤ ratSupBelow a (min δ (1 / ((n : ℝ) + 1))) := ciInf_le hbdd_a n
      have hb_le : ratInfBelow b (min δ (1 / ((k : ℝ) + 1))) ≤
          ratInfBelow b (min δ (1 / ((n : ℝ) + 1))) :=
        ratInfBelow_anti (hrpos n) (hr_anti (le_max_right N k))
          (fun x hx => hb_lo x ⟨hx.1, lt_of_lt_of_le hx.2 (min_le_left _ _)⟩)
      have hsum_le : ratSupBelow a (min δ (1 / ((n : ℝ) + 1))) +
          ratInfBelow b (min δ (1 / ((n : ℝ) + 1))) ≤ c + ε := by
        rw [← le_sub_iff_add_le]
        have := nonempty_posRatBelow (hrpos n)
        apply ciSup_le
        intro q
        have hclose : a q.val + b q.val < c + ε := by
          have hd : dist (q.val : ℝ) 0 < η := by
            rw [Real.dist_eq, sub_zero, abs_of_pos q.prop.1]
            exact lt_trans q.prop.2 hrn_lt_η
          have h1 := hη_map q.prop.1 hd
          rw [Real.dist_eq, abs_lt] at h1
          linarith
        have hbdd_bq : BddBelow (range fun x : PosRatBelow (min δ (1 / ((n : ℝ) + 1))) => b x.val) :=
          ⟨m, by rintro _ ⟨x, rfl⟩; exact hb_lo x.val ⟨x.prop.1, lt_of_lt_of_le x.prop.2 (min_le_left _ _)⟩⟩
        have hbq : ratInfBelow b (min δ (1 / ((n : ℝ) + 1))) ≤ b q.val := ciInf_le hbdd_bq q
        linarith
      linarith
    have hsup : liminfPos b δ ≤ c + ε - limsupPos a δ := ciSup_le hstep
    linarith
  · apply le_of_forall_pos_le_add
    intro ε hε
    rw [Metric.tendsto_nhdsWithin_nhds] at hlim
    obtain ⟨η, hη, hη_map⟩ := hlim ε hε
    obtain ⟨N, hN⟩ := exists_nat_gt (1 / η)
    have hrN : min δ (1 / ((N : ℝ) + 1)) < η :=
      lt_of_le_of_lt (min_le_right _ _) (one_div_add_one_lt hη hN)
    have hstep : ∀ k : ℕ, c - ε - liminfPos b δ ≤ ratSupBelow a (min δ (1 / ((k : ℝ) + 1))) := by
      intro k
      set n := max N k
      have hrn_lt_η : min δ (1 / ((n : ℝ) + 1)) < η :=
        lt_of_le_of_lt (hr_anti (le_max_left N k)) hrN
      have hb_ge : ratInfBelow b (min δ (1 / ((n : ℝ) + 1))) ≤ liminfPos b δ := le_ciSup hbdd_b n
      have ha_ge : ratSupBelow a (min δ (1 / ((n : ℝ) + 1))) ≤
          ratSupBelow a (min δ (1 / ((k : ℝ) + 1))) :=
        ratSupBelow_mono (hrpos n) (hr_anti (le_max_right N k))
          (fun x hx => ha_hi x ⟨hx.1, lt_of_lt_of_le hx.2 (min_le_left _ _)⟩)
      have hsum_ge : c - ε ≤ ratSupBelow a (min δ (1 / ((n : ℝ) + 1))) +
          ratInfBelow b (min δ (1 / ((n : ℝ) + 1))) := by
        rw [← sub_le_iff_le_add']
        have := nonempty_posRatBelow (hrpos n)
        apply le_ciInf
        intro q
        have hclose : c - ε < a q.val + b q.val := by
          have hd : dist (q.val : ℝ) 0 < η := by
            rw [Real.dist_eq, sub_zero, abs_of_pos q.prop.1]
            exact lt_trans q.prop.2 hrn_lt_η
          have h1 := hη_map q.prop.1 hd
          rw [Real.dist_eq, abs_lt] at h1
          linarith
        have hbdd_aq : BddAbove (range fun x : PosRatBelow (min δ (1 / ((n : ℝ) + 1))) => a x.val) :=
          ⟨M, by rintro _ ⟨x, rfl⟩; exact ha_hi x.val ⟨x.prop.1, lt_of_lt_of_le x.prop.2 (min_le_left _ _)⟩⟩
        have haq : a q.val ≤ ratSupBelow a (min δ (1 / ((n : ℝ) + 1))) := le_ciSup hbdd_aq q
        linarith
      linarith
    have hinf : c - ε - liminfPos b δ ≤ limsupPos a δ := le_ciInf hstep
    linarith

private lemma exists_seq_tendsto_liminfPos
    {b : ℝ → ℝ} {δ m M : ℝ} (hδ : 0 < δ)
    (hb_lo : ∀ h ∈ Ioo 0 δ, m ≤ b h) (hb_hi : ∀ h ∈ Ioo 0 δ, b h ≤ M) :
    ∃ k : ℕ → ℝ, (∀ n, k n ∈ Ioo 0 δ) ∧ Tendsto k atTop (𝓝 0) ∧
      Tendsto (fun n => b (k n)) atTop (𝓝 (liminfPos b δ)) := by
  have hrpos : ∀ n : ℕ, 0 < min δ (1 / ((n : ℝ) + 1)) := fun n => lt_min hδ (by positivity)
  have hle_M : ∀ n : ℕ, ratInfBelow b (min δ (1 / ((n : ℝ) + 1))) ≤ M := fun n => by
    obtain ⟨q⟩ := nonempty_posRatBelow (hrpos n)
    have hbdd : BddBelow (range fun x : PosRatBelow (min δ (1 / ((n : ℝ) + 1))) => b x.val) :=
      ⟨m, by rintro _ ⟨x, rfl⟩; exact hb_lo x.val ⟨x.prop.1, lt_of_lt_of_le x.prop.2 (min_le_left _ _)⟩⟩
    exact (ciInf_le hbdd q).trans (hb_hi q.val ⟨q.prop.1, lt_of_lt_of_le q.prop.2 (min_le_left _ _)⟩)
  have hbdd_b : BddAbove (range fun n : ℕ => ratInfBelow b (min δ (1 / ((n : ℝ) + 1)))) :=
    ⟨M, by rintro _ ⟨n, rfl⟩; exact hle_M n⟩
  have hex : ∀ n : ℕ, ∃ q : PosRatBelow (min δ (1 / ((n : ℝ) + 1))),
      b q.val < ratInfBelow b (min δ (1 / ((n : ℝ) + 1))) + 1 / ((n : ℝ) + 1) := by
    intro n
    have := nonempty_posRatBelow (hrpos n)
    have hlt : ratInfBelow b (min δ (1 / ((n : ℝ) + 1))) <
        ratInfBelow b (min δ (1 / ((n : ℝ) + 1))) + 1 / ((n : ℝ) + 1) := by
      linarith [show (0 : ℝ) < 1 / ((n : ℝ) + 1) by positivity]
    obtain ⟨q, hq⟩ := exists_lt_of_ciInf_lt hlt
    exact ⟨q, hq⟩
  choose q hq using hex
  refine ⟨fun n => (q n).val, fun n => ⟨(q n).prop.1, lt_of_lt_of_le (q n).prop.2 (min_le_left _ _)⟩, ?_, ?_⟩
  · apply squeeze_zero (fun n => (q n).prop.1.le)
      (fun n => (q n).prop.2.le.trans (min_le_right _ _))
    simpa using tendsto_one_div_add_atTop_nhds_zero_nat (𝕜 := ℝ)
  · rw [Metric.tendsto_atTop]
    intro ε hε
    have hlt_sup : liminfPos b δ - ε / 2 < liminfPos b δ := by linarith
    obtain ⟨N₁, hN₁⟩ := exists_lt_of_lt_ciSup hlt_sup
    obtain ⟨N₂, hN₂⟩ := exists_nat_gt (2 / ε)
    refine ⟨max N₁ N₂, fun n hn => ?_⟩
    have hmono_inf : ratInfBelow b (min δ (1 / ((N₁ : ℝ) + 1))) ≤
        ratInfBelow b (min δ (1 / ((n : ℝ) + 1))) := by
      apply ratInfBelow_anti (hrpos n)
      · apply min_le_min_left
        apply one_div_le_one_div_of_le (by positivity)
        have : (N₁ : ℝ) ≤ (n : ℝ) := Nat.cast_le.mpr (le_trans (le_max_left _ _) hn)
        linarith
      · exact fun x hx => hb_lo x ⟨hx.1, lt_of_lt_of_le hx.2 (min_le_left _ _)⟩
    have hbdd_q : BddBelow (range fun x : PosRatBelow (min δ (1 / ((n : ℝ) + 1))) => b x.val) :=
      ⟨m, by rintro _ ⟨x, rfl⟩; exact hb_lo x.val ⟨x.prop.1, lt_of_lt_of_le x.prop.2 (min_le_left _ _)⟩⟩
    have hlo_qn : ratInfBelow b (min δ (1 / ((n : ℝ) + 1))) ≤ b (q n).val := ciInf_le hbdd_q (q n)
    have hhi_inf : ratInfBelow b (min δ (1 / ((n : ℝ) + 1))) ≤ liminfPos b δ := le_ciSup hbdd_b n
    have hinv_small : 1 / ((n : ℝ) + 1) < ε / 2 := by
      rw [div_lt_iff₀ (by positivity)]
      have h1 : 2 < (N₂ : ℝ) * ε := (div_lt_iff₀ hε).mp hN₂
      have h2 : (N₂ : ℝ) ≤ (n : ℝ) := Nat.cast_le.mpr (le_trans (le_max_right _ _) hn)
      nlinarith
    rw [Real.dist_eq, abs_lt]
    constructor
    · linarith
    · linarith [hq n]

private lemma prod_le_limsupPos_mul_liminfPos
    {a b : ℝ → ℝ} {δ M L : ℝ} (hδ : 0 < δ)
    (ha_cont : ContinuousOn a (Ioo 0 δ))
    (_ha_lo : ∀ h ∈ Ioo 0 δ, 0 ≤ a h) (ha_hi : ∀ h ∈ Ioo 0 δ, a h ≤ M)
    (hb_lo : ∀ h ∈ Ioo 0 δ, 0 ≤ b h) (hb_hi : ∀ h ∈ Ioo 0 δ, b h ≤ M)
    (hseq : ∀ k : ℕ → ℝ, (∀ n, k n ∈ Ioo 0 δ) → Tendsto k atTop (𝓝 0) →
      ∃ h : ℕ → ℝ, (∀ n, h n ∈ Ioo 0 δ) ∧ Tendsto h atTop (𝓝 0) ∧
        Tendsto (fun n => a (h n) * b (k n)) atTop (𝓝 L)) :
    L ≤ limsupPos a δ * liminfPos b δ := by
  obtain ⟨k, hk_mem, hk_lim, hbk_lim⟩ := exists_seq_tendsto_liminfPos hδ hb_lo hb_hi
  obtain ⟨h, hh_mem, hh_lim, hprod_lim⟩ := hseq k hk_mem hk_lim
  have hlim_nonneg : 0 ≤ liminfPos b δ := (liminfPos_bounds hδ hb_lo hb_hi).1
  have hrpos : ∀ n : ℕ, 0 < min δ (1 / ((n : ℝ) + 1)) := fun n => lt_min hδ (by positivity)
  have hstep : ∀ m : ℕ, L ≤ ratSupBelow a (min δ (1 / ((m : ℝ) + 1))) * liminfPos b δ := by
    intro m
    set r := min δ (1 / ((m : ℝ) + 1))
    have hr : 0 < r := hrpos m
    have hev : ∀ᶠ n in atTop, a (h n) * b (k n) ≤ ratSupBelow a r * b (k n) := by
      have hsmall : ∀ᶠ n in atTop, h n < r := hh_lim.eventually (gt_mem_nhds hr)
      filter_upwards [hsmall] with n hn
      have ha_le : a (h n) ≤ ratSupBelow a r :=
        le_ratSupBelow_of_cont (ha_cont.mono (Ioo_subset_Ioo_right (min_le_left _ _)))
          (fun x hx => ha_hi x ⟨hx.1, lt_of_lt_of_le hx.2 (min_le_left _ _)⟩)
          ⟨(hh_mem n).1, hn⟩
      exact mul_le_mul_of_nonneg_right ha_le (hb_lo (k n) (hk_mem n))
    exact le_of_tendsto_of_tendsto hprod_lim (hbk_lim.const_mul (ratSupBelow a r)) hev
  rcases eq_or_lt_of_le hlim_nonneg with h0 | hpos
  · rw [← h0, mul_zero]
    have := hstep 0; rw [← h0, mul_zero] at this; exact this
  · have hdiv : L / liminfPos b δ ≤ limsupPos a δ := by
      apply le_ciInf
      intro m
      exact (div_le_iff₀ hpos).mpr (hstep m)
    exact (div_le_iff₀ hpos).mp hdiv

/-! ### Main Bialy-Hopf Theorem -/

set_option maxHeartbeats 800000 in
theorem bialy_hopf_integral_nonpos
    (L1 L2 L11 L22 L12 x2 x0 F : ℝ → ℝ → ℝ)
    (hL1_cont : ContinuousOn (Function.uncurry L1) StripSet)
    (hL2_cont : ContinuousOn (Function.uncurry L2) StripSet)
    (hL11_cont : ContinuousOn (Function.uncurry L11) StripSet)
    (hL22_cont : ContinuousOn (Function.uncurry L22) StripSet)
    (hL12_cont : ContinuousOn (Function.uncurry L12) StripSet)
    (hL1_per : ∀ s t, s < t → t < s + 1 → L1 (s + 1) (t + 1) = L1 s t)
    (hL2_per : ∀ s t, s < t → t < s + 1 → L2 (s + 1) (t + 1) = L2 s t)
    (hL11_per : ∀ s t, s < t → t < s + 1 → L11 (s + 1) (t + 1) = L11 s t)
    (hL22_per : ∀ s t, s < t → t < s + 1 → L22 (s + 1) (t + 1) = L22 s t)
    (hL12_per : ∀ s t, s < t → t < s + 1 → L12 (s + 1) (t + 1) = L12 s t)
    (hL1_d1 : ∀ s t, s < t → t < s + 1 → HasDerivAt (fun u => L1 u t) (L11 s t) s)
    (hL1_d2 : ∀ s t, s < t → t < s + 1 → HasDerivAt (fun v => L1 s v) (L12 s t) t)
    (hL2_d1 : ∀ s t, s < t → t < s + 1 → HasDerivAt (fun u => L2 u t) (L12 s t) s)
    (hL2_d2 : ∀ s t, s < t → t < s + 1 → HasDerivAt (fun v => L2 s v) (L22 s t) t)
    (hL12_nonneg : ∀ s t, s < t → t < s + 1 → 0 ≤ L12 s t)
    (hBound : ∃ C > 0, ∀ s t, s < t → t < s + 1 → |L11 s t| ≤ C ∧ |L22 s t| ≤ C ∧ |L12 s t| ≤ C)
    (hF_cont_x : ∀ α ∈ Ioo (0:ℝ) 1, Continuous (F α))
    (hF_mono_x : ∀ α ∈ Ioo (0:ℝ) 1, StrictMono (F α))
    (hF_per : ∀ α ∈ Ioo (0:ℝ) 1, ∀ x, F α (x + 1) = F α x + 1)
    (hF_strip : ∀ α ∈ Ioo (0:ℝ) 1, ∀ x, x < F α x ∧ F α x < x + 1)
    (_hF_zero : ∀ α ∈ Ioo (0:ℝ) 1, F α 0 = α)
    (hF_x2 : ∀ α ∈ Ioo (0:ℝ) 1, ∀ x, x2 x (F α x) = F α (F α x))
    (hF_x0 : ∀ α ∈ Ioo (0:ℝ) 1, ∀ x, x0 (F α x) (F α (F α x)) = x)
    (hF_mono_α : ∀ x, StrictMonoOn (fun α => F α x) (Ioo (0:ℝ) 1))
    (hF_bij : ∀ s t, s < t → t < s + 1 → ∃! α ∈ Ioo (0:ℝ) 1, F α s = t)
    (hF_cont : ContinuousOn (fun p : ℝ × ℝ => F p.1 p.2) (Ioo (0:ℝ) 1 ×ˢ univ))
    (hEL : ∀ α ∈ Ioo (0:ℝ) 1, ∀ x, L2 x (F α x) + L1 (F α x) (F α (F α x)) = 0)
    (hShiftInv : ∀ (a b : ℝ), 0 < a → a < b → b < 1 →
      ∀ (φ : ℝ → ℝ → ℝ),
        Measurable (Function.uncurry φ) →
        (∀ s t, s < t → t < s + 1 → φ (s + 1) (t + 1) = φ s t) →
        (∃ M, ∀ s t, F a s ≤ t → t ≤ F b s → |φ s t| ≤ M) →
        ∫ s in (0:ℝ)..1, ∫ t in (F a s)..(F b s), φ s t * L12 s t =
        ∫ s in (0:ℝ)..1, ∫ t in (F a s)..(F b s), φ t (x2 s t) * L12 s t) :
    ∫ s in (0:ℝ)..1, ∫ t in s..(s + 1),
      (L11 s t + L22 s t + 2 * L12 s t) * L12 s t ≤ 0 := by
  classical
  obtain ⟨C, hC_pos, hC⟩ := hBound
  have hStrip_open : IsOpen StripSet :=
    (isOpen_lt continuous_fst continuous_snd).inter
      (isOpen_lt continuous_snd (continuous_fst.add continuous_const))
  -- 1. Unique leaf index α(s, t) on StripSet and inverse graph Finv(α, y)
  let αOf : ℝ → ℝ → ℝ := fun s t =>
    if h : s < t ∧ t < s + 1 then Classical.choose (hF_bij s t h.1 h.2) else 1 / 2
  have hα_spec : ∀ s t, s < t → t < s + 1 → αOf s t ∈ Ioo (0:ℝ) 1 ∧ F (αOf s t) s = t := by
    intro s t h1 h2
    simp only [αOf, h1, h2, and_self, ↓reduceDIte]
    exact (Classical.choose_spec (hF_bij s t h1 h2)).1
  have hα_uniq : ∀ s t α, s < t → t < s + 1 → α ∈ Ioo (0:ℝ) 1 → F α s = t → αOf s t = α := by
    intro s t α h1 h2 hα hFα
    have hsp := hα_spec s t h1 h2
    by_contra hne
    rcases lt_or_gt_of_ne hne with hlt | hgt
    · have := hF_mono_α s hsp.1 hα hlt; linarith [hsp.2, hFα]
    · have := hF_mono_α s hα hsp.1 hgt; linarith [hsp.2, hFα]
  have hα_per : ∀ s t, s < t → t < s + 1 → αOf (s + 1) (t + 1) = αOf s t := by
    intro s t h1 h2
    have hsp := hα_spec s t h1 h2
    exact hα_uniq (s + 1) (t + 1) (αOf s t) (by linarith) (by linarith) hsp.1
      (by rw [hF_per _ hsp.1, hsp.2])
  -- Continuity of αOf on StripSet
  have hα_cont : ContinuousOn (Function.uncurry αOf) StripSet := by
    intro ⟨s, t⟩ hst
    have hsp := hα_spec s t hst.1 hst.2
    rw [Metric.continuousWithinAt_iff]
    intro ε hε
    set α₀ := αOf s t
    set α₁ := max (α₀ / 2) (α₀ - ε / 2)
    set α₂ := min ((α₀ + 1) / 2) (α₀ + ε / 2)
    have hα₁_mem : α₁ ∈ Ioo (0:ℝ) 1 := ⟨lt_max_of_lt_left (by linarith [hsp.1.1]),
      max_lt (by linarith [hsp.1.2]) (by linarith [hsp.1.2])⟩
    have hα₂_mem : α₂ ∈ Ioo (0:ℝ) 1 := ⟨lt_min (by linarith [hsp.1.1]) (by linarith [hsp.1.1]),
      min_lt_of_left_lt (by linarith [hsp.1.2])⟩
    have hα₁_lt : α₁ < α₀ := max_lt (by linarith [hsp.1.1]) (by linarith)
    have hα₀_lt : α₀ < α₂ := lt_min (by linarith [hsp.1.2]) (by linarith)
    have hF1_lt : F α₁ s < t := by rw [← hsp.2]; exact hF_mono_α s hα₁_mem hsp.1 hα₁_lt
    have ht_lt_F2 : t < F α₂ s := by rw [← hsp.2]; exact hF_mono_α s hsp.1 hα₂_mem hα₀_lt
    have hopen1 : IsOpen {p : ℝ × ℝ | F α₁ p.1 < p.2} :=
      isOpen_lt ((hF_cont_x α₁ hα₁_mem).comp continuous_fst) continuous_snd
    have hopen2 : IsOpen {p : ℝ × ℝ | p.2 < F α₂ p.1} :=
      isOpen_lt continuous_snd ((hF_cont_x α₂ hα₂_mem).comp continuous_fst)
    have hnhds : StripSet ∩ {p : ℝ × ℝ | F α₁ p.1 < p.2} ∩ {p : ℝ × ℝ | p.2 < F α₂ p.1} ∈
        𝓝 (s, t) :=
      ((hStrip_open.inter hopen1).inter hopen2).mem_nhds ⟨⟨hst, hF1_lt⟩, ht_lt_F2⟩
    rw [Metric.mem_nhds_iff] at hnhds
    obtain ⟨δ, hδ, hball⟩ := hnhds
    refine ⟨δ, hδ, fun ⟨s', t'⟩ hst' hdist => ?_⟩
    have hmem := hball hdist
    have hmem1 : F α₁ s' < t' := hmem.1.2
    have hmem2 : t' < F α₂ s' := hmem.2
    have hsp' := hα_spec s' t' hst'.1 hst'.2
    have hgt1 : α₁ < αOf s' t' := by
      by_contra hle; push Not at hle
      have hleF : F (αOf s' t') s' ≤ F α₁ s' := by
        rcases eq_or_lt_of_le hle with heq | hlt
        · rw [heq]
        · exact (hF_mono_α s' hsp'.1 hα₁_mem hlt).le
      linarith [hsp'.2]
    have hlt2 : αOf s' t' < α₂ := by
      by_contra hge; push Not at hge
      have hleF : F α₂ s' ≤ F (αOf s' t') s' := by
        rcases eq_or_lt_of_le hge with heq | hlt
        · rw [heq]
        · exact (hF_mono_α s' hα₂_mem hsp'.1 hlt).le
      linarith [hsp'.2]
    change |αOf s' t' - α₀| < ε
    rw [abs_lt]
    constructor
    · linarith [le_max_right (α₀ / 2) (α₀ - ε / 2)]
    · linarith [min_le_right ((α₀ + 1) / 2) (α₀ + ε / 2)]
  -- Inverse graph Finv α y
  let Finv : ℝ → ℝ → ℝ := fun α y =>
    if h : α ∈ Ioo (0:ℝ) 1 then
      Classical.choose (continuous_strictMono_surjective_of_periodic
        (hF_cont_x α h) (hF_mono_x α h) (hF_per α h) y)
    else y
  have hFinv_spec : ∀ α ∈ Ioo (0:ℝ) 1, ∀ y, F α (Finv α y) = y := by
    intro α hα y
    simp only [Finv, hα, ↓reduceDIte]
    exact Classical.choose_spec (continuous_strictMono_surjective_of_periodic
      (hF_cont_x α hα) (hF_mono_x α hα) (hF_per α hα) y)
  have hFinv_left : ∀ α ∈ Ioo (0:ℝ) 1, ∀ x, Finv α (F α x) = x := by
    intro α hα x
    exact (hF_mono_x α hα).injective (hFinv_spec α hα (F α x))
  have hFinv_mono : ∀ α ∈ Ioo (0:ℝ) 1, StrictMono (Finv α) := by
    intro α hα y₁ y₂ hy
    by_contra hge; push Not at hge
    have : F α (Finv α y₂) ≤ F α (Finv α y₁) := (hF_mono_x α hα).monotone hge
    rw [hFinv_spec α hα y₁, hFinv_spec α hα y₂] at this
    linarith
  have hFinv_strip : ∀ α ∈ Ioo (0:ℝ) 1, ∀ y, y - 1 < Finv α y ∧ Finv α y < y := by
    intro α hα y
    have hst := hF_strip α hα (Finv α y)
    rw [hFinv_spec α hα y] at hst
    exact ⟨by linarith [hst.2], hst.1⟩
  have hFinv_x0 : ∀ s t, s < t → t < s + 1 → Finv (αOf s t) s = x0 s t := by
    intro s t h1 h2
    have hsp := hα_spec s t h1 h2
    have hx := hF_x0 (αOf s t) hsp.1 (Finv (αOf s t) s)
    rw [hFinv_spec _ hsp.1 s, hsp.2] at hx
    exact hx.symm
  have hFinv_cont_y : ∀ α ∈ Ioo (0:ℝ) 1, Continuous (Finv α) := by
    intro α hα
    rw [continuous_iff_continuousAt]
    intro y
    rw [Metric.continuousAt_iff]
    intro ε hε
    set x₀ := Finv α y
    have hlt1 : F α (x₀ - ε / 2) < y := by
      rw [← hFinv_spec α hα y]; exact hF_mono_x α hα (by linarith)
    have hlt2 : y < F α (x₀ + ε / 2) := by
      rw [← hFinv_spec α hα y]; exact hF_mono_x α hα (by linarith)
    set η := min (y - F α (x₀ - ε / 2)) (F α (x₀ + ε / 2) - y)
    have hη : 0 < η := lt_min (by linarith) (by linarith)
    refine ⟨η, hη, fun y' hy' => ?_⟩
    rw [Real.dist_eq, abs_lt] at hy' ⊢
    have h1 : F α (x₀ - ε / 2) < y' := by linarith [min_le_left (y - F α (x₀ - ε / 2)) (F α (x₀ + ε / 2) - y)]
    have h2 : y' < F α (x₀ + ε / 2) := by linarith [min_le_right (y - F α (x₀ - ε / 2)) (F α (x₀ + ε / 2) - y)]
    have hx1 : x₀ - ε / 2 < Finv α y' := by
      rw [← hFinv_left α hα (x₀ - ε / 2)]; exact hFinv_mono α hα h1
    have hx2 : Finv α y' < x₀ + ε / 2 := by
      rw [← hFinv_left α hα (x₀ + ε / 2)]; exact hFinv_mono α hα h2
    constructor <;> linarith
  have hFinv_cont : ContinuousOn (fun p : ℝ × ℝ => Finv p.1 p.2) (Ioo (0:ℝ) 1 ×ˢ univ) := by
    intro ⟨α, y⟩ hαy
    have hα : α ∈ Ioo (0:ℝ) 1 := hαy.1
    rw [Metric.continuousWithinAt_iff]
    intro ε hε
    set x₀ := Finv α y
    have hlt1 : F α (x₀ - ε / 2) < y := by
      rw [← hFinv_spec α hα y]; exact hF_mono_x α hα (by linarith)
    have hlt2 : y < F α (x₀ + ε / 2) := by
      rw [← hFinv_spec α hα y]; exact hF_mono_x α hα (by linarith)
    have hc1 : ContinuousWithinAt (fun p : ℝ × ℝ => F p.1 (x₀ - ε / 2)) (Ioo (0:ℝ) 1 ×ˢ univ) (α, y) := by
      have hfst : ContinuousWithinAt (fun p : ℝ × ℝ => (p.1, x₀ - ε / 2)) (Ioo (0:ℝ) 1 ×ˢ univ) (α, y) :=
        continuous_fst.continuousWithinAt.prodMk continuousWithinAt_const
      exact ContinuousWithinAt.comp (g := fun q : ℝ × ℝ => F q.1 q.2)
        (f := fun p : ℝ × ℝ => (p.1, x₀ - ε / 2))
        (hF_cont (α, x₀ - ε / 2) ⟨hα, trivial⟩) hfst (fun p hp => ⟨hp.1, trivial⟩)
    have hc2 : ContinuousWithinAt (fun p : ℝ × ℝ => F p.1 (x₀ + ε / 2)) (Ioo (0:ℝ) 1 ×ˢ univ) (α, y) := by
      have hfst : ContinuousWithinAt (fun p : ℝ × ℝ => (p.1, x₀ + ε / 2)) (Ioo (0:ℝ) 1 ×ˢ univ) (α, y) :=
        continuous_fst.continuousWithinAt.prodMk continuousWithinAt_const
      exact ContinuousWithinAt.comp (g := fun q : ℝ × ℝ => F q.1 q.2)
        (f := fun p : ℝ × ℝ => (p.1, x₀ + ε / 2))
        (hF_cont (α, x₀ + ε / 2) ⟨hα, trivial⟩) hfst (fun p hp => ⟨hp.1, trivial⟩)
    rw [Metric.continuousWithinAt_iff] at hc1 hc2
    set gap := min (y - F α (x₀ - ε / 2)) (F α (x₀ + ε / 2) - y)
    have hgap : 0 < gap := lt_min (by linarith) (by linarith)
    obtain ⟨δ₁, hδ₁, h1⟩ := hc1 (gap / 2) (half_pos hgap)
    obtain ⟨δ₂, hδ₂, h2⟩ := hc2 (gap / 2) (half_pos hgap)
    refine ⟨min (min δ₁ δ₂) (gap / 2), lt_min (lt_min hδ₁ hδ₂) (half_pos hgap),
      fun ⟨α', y'⟩ hα'y' hdist => ?_⟩
    have hd1 : dist (α', y') (α, y) < δ₁ :=
      lt_of_lt_of_le hdist ((min_le_left _ _).trans (min_le_left _ _))
    have hd2 : dist (α', y') (α, y) < δ₂ :=
      lt_of_lt_of_le hdist ((min_le_left _ _).trans (min_le_right _ _))
    have hdy : |y' - y| < gap / 2 := by
      have := lt_of_lt_of_le hdist (min_le_right _ _)
      rw [Prod.dist_eq, max_lt_iff, Real.dist_eq] at this
      exact this.2
    have hF1 := h1 hα'y' hd1
    have hF2 := h2 hα'y' hd2
    rw [Real.dist_eq, abs_lt] at hF1 hF2
    rw [abs_lt] at hdy
    have hgap1 : gap ≤ y - F α (x₀ - ε / 2) := min_le_left _ _
    have hgap2 : gap ≤ F α (x₀ + ε / 2) - y := min_le_right _ _
    have h1' : F α' (x₀ - ε / 2) < y' := by linarith
    have h2' : y' < F α' (x₀ + ε / 2) := by linarith
    have hx1 : x₀ - ε / 2 < Finv α' y' := by
      rw [← hFinv_left α' hα'y'.1 (x₀ - ε / 2)]; exact hFinv_mono α' hα'y'.1 h1'
    have hx2 : Finv α' y' < x₀ + ε / 2 := by
      rw [← hFinv_left α' hα'y'.1 (x₀ + ε / 2)]; exact hFinv_mono α' hα'y'.1 h2'
    change |Finv α' y' - x₀| < ε
    rw [abs_lt]; constructor <;> linarith
  -- 2. Main band inequality for any 0 < a < b < 1
  have hBand_ineq : ∀ a b : ℝ, 0 < a → a < b → b < 1 →
      ∫ s in (0:ℝ)..1, ∫ t in (F a s)..(F b s),
        (L11 s t + L22 s t + 2 * L12 s t) * L12 s t ≤ 0 := by
    intro a b ha hab hb
    have ha_mem : a ∈ Ioo (0:ℝ) 1 := ⟨ha, lt_trans hab hb⟩
    have hb_mem : b ∈ Ioo (0:ℝ) 1 := ⟨lt_trans ha hab, hb⟩
    -- Find uniform margin δ > 0 on the band [F a s, F b s]
    have hcont_lo : Continuous (fun s => F a s - s) := (hF_cont_x a ha_mem).sub continuous_id
    have hcont_hi : Continuous (fun s => s + 1 - F b s) :=
      (continuous_id.add continuous_const).sub (hF_cont_x b hb_mem)
    obtain ⟨s₁, _, hs₁⟩ := isCompact_Icc.exists_isMinOn (nonempty_Icc.mpr (by norm_num : (0:ℝ) ≤ 1))
      hcont_lo.continuousOn
    obtain ⟨s₂, _, hs₂⟩ := isCompact_Icc.exists_isMinOn (nonempty_Icc.mpr (by norm_num : (0:ℝ) ≤ 1))
      hcont_hi.continuousOn
    set δ₀ := min (F a s₁ - s₁) (s₂ + 1 - F b s₂)
    have hδ₀_pos : 0 < δ₀ := lt_min (sub_pos.mpr (hF_strip a ha_mem s₁).1)
      (sub_pos.mpr (hF_strip b hb_mem s₂).2)
    have hlo_margin : ∀ s, s + δ₀ ≤ F a s := by
      intro s
      have hfr : Int.fract s ∈ Icc (0:ℝ) 1 := ⟨Int.fract_nonneg s, (Int.fract_lt_one s).le⟩
      have hmin : F a s₁ - s₁ ≤ F a (Int.fract s) - Int.fract s := hs₁ hfr
      have hper_eq := periodic_sub_id_fract (hF_per a ha_mem) s
      linarith [min_le_left (F a s₁ - s₁) (s₂ + 1 - F b s₂)]
    have hhi_margin : ∀ s, F b s ≤ s + 1 - δ₀ := by
      intro s
      have hfr : Int.fract s ∈ Icc (0:ℝ) 1 := ⟨Int.fract_nonneg s, (Int.fract_lt_one s).le⟩
      have hmin : s₂ + 1 - F b s₂ ≤ Int.fract s + 1 - F b (Int.fract s) := hs₂ hfr
      have hper_eq := periodic_sub_id_fract (hF_per b hb_mem) s
      linarith [min_le_right (F a s₁ - s₁) (s₂ + 1 - F b s₂)]
    set δ := δ₀ / 2
    have hδ_pos : 0 < δ := half_pos hδ₀_pos
    have hδ_eq : δ = δ₀ / 2 := rfl
    have hBand_strip : ∀ s t, F a s ≤ t → t ≤ F b s → s + δ₀ ≤ t ∧ t ≤ s + 1 - δ₀ :=
      fun s t h1 h2 => ⟨(hlo_margin s).trans h1, h2.trans (hhi_margin s)⟩
    have hBand_sub : ∀ s t, F a s ≤ t → t ≤ F b s → s < t ∧ t < s + 1 :=
      fun s t h1 h2 => ⟨by linarith [hlo_margin s], by linarith [hhi_margin s]⟩
    -- Note Band is closed and invariant under (s, t) ↦ (t, x2 s t) and (x0 s t, s)
    let Band : Set (ℝ × ℝ) := {p : ℝ × ℝ | F a p.1 ≤ p.2 ∧ p.2 ≤ F b p.1}
    have hBand_closed : IsClosed Band :=
      (isClosed_le ((hF_cont_x a ha_mem).comp continuous_fst) continuous_snd).inter
        (isClosed_le continuous_snd ((hF_cont_x b hb_mem).comp continuous_fst))
    have hBand_α : ∀ s t, (s, t) ∈ Band → αOf s t ∈ Icc a b := by
      intro s t hst
      have hsub := hBand_sub s t hst.1 hst.2
      have hsp := hα_spec s t hsub.1 hsub.2
      constructor
      · by_contra hlt; push Not at hlt
        have := hF_mono_α s hsp.1 ha_mem hlt; linarith [hsp.2, hst.1]
      · by_contra hgt; push Not at hgt
        have := hF_mono_α s hb_mem hsp.1 hgt; linarith [hsp.2, hst.2]
    have hBand_shift : ∀ s t, (s, t) ∈ Band → (t, x2 s t) ∈ Band := by
      intro s t hst
      have hsub := hBand_sub s t hst.1 hst.2
      have hsp := hα_spec s t hsub.1 hsub.2
      have hα_ab := hBand_α s t hst
      have hx2 : x2 s t = F (αOf s t) t := by rw [← hsp.2, hF_x2 _ hsp.1 s, hsp.2]
      refine ⟨?_, ?_⟩
      · change F a t ≤ x2 s t; rw [hx2]
        rcases eq_or_lt_of_le hα_ab.1 with heq | hlt
        · rw [heq]
        · exact (hF_mono_α t ha_mem hsp.1 hlt).le
      · change x2 s t ≤ F b t; rw [hx2]
        rcases eq_or_lt_of_le hα_ab.2 with heq | hlt
        · rw [heq]
        · exact (hF_mono_α t hsp.1 hb_mem hlt).le
    have hBand_inv : ∀ s t, (s, t) ∈ Band → (x0 s t, s) ∈ Band := by
      intro s t hst
      have hsub := hBand_sub s t hst.1 hst.2
      have hsp := hα_spec s t hsub.1 hsub.2
      have hα_ab := hBand_α s t hst
      have hFinv_eq : Finv (αOf s t) s = x0 s t := hFinv_x0 s t hsub.1 hsub.2
      have hFs : F (αOf s t) (x0 s t) = s := by rw [← hFinv_eq, hFinv_spec _ hsp.1 s]
      refine ⟨?_, ?_⟩
      · change F a (x0 s t) ≤ s; nth_rw 2 [← hFs]
        rcases eq_or_lt_of_le hα_ab.1 with heq | hlt
        · rw [heq]
        · exact (hF_mono_α (x0 s t) ha_mem hsp.1 hlt).le
      · change s ≤ F b (x0 s t); nth_rw 1 [← hFs]
        rcases eq_or_lt_of_le hα_ab.2 with heq | hlt
        · rw [heq]
        · exact (hF_mono_α (x0 s t) hsp.1 hb_mem hlt).le
    -- Define Dini quotients Qplus, Qminus (0 outside Band for global measurability)
    let Qplus : ℝ → ℝ → ℝ → ℝ := fun s t h =>
      if (s, t) ∈ Band then
        (L1 (s + h) (F (αOf s t) (s + h)) - L1 (s + h) t) / h
      else 0
    let Qminus : ℝ → ℝ → ℝ → ℝ := fun s t h =>
      if (s, t) ∈ Band then
        (L2 (Finv (αOf s t) (s + h)) (s + h) - L2 (x0 s t) (s + h)) / h
      else 0
    -- Strip membership for shifted arguments on Band with 0 < h < δ
    have hsh_mem : ∀ s t h, (s, t) ∈ Band → h ∈ Ioo 0 δ →
        (s + h < t ∧ t < (s + h) + 1) ∧
        (s + h < F (αOf s t) (s + h) ∧ F (αOf s t) (s + h) < (s + h) + 1) ∧
        (x0 s t < s + h ∧ s + h < x0 s t + 1) ∧
        (Finv (αOf s t) (s + h) < s + h ∧ s + h < Finv (αOf s t) (s + h) + 1) := by
      intro s t h hst hh
      have hsub := hBand_sub s t hst.1 hst.2
      have hm := hBand_strip s t hst.1 hst.2
      have hsp := hα_spec s t hsub.1 hsub.2
      have hinv := hBand_inv s t hst
      have hm_inv := hBand_strip (x0 s t) s hinv.1 hinv.2
      have hfs1 := hF_strip (αOf s t) hsp.1 (s + h)
      have hfs2 := hFinv_strip (αOf s t) hsp.1 (s + h)
      refine ⟨⟨by linarith [hh.2, hm.1, hδ_eq], by linarith [hh.1, hm.2, hδ_eq]⟩, hfs1,
        ⟨by linarith [hh.1, hm_inv.1, hδ_eq], by linarith [hh.2, hm_inv.2, hδ_eq]⟩,
        ⟨hfs2.2, by linarith [hfs2.1]⟩⟩
    -- Nonnegativity, sum identity, and uniform bound [0, 2C] for Qplus, Qminus
    have hQ_props : ∀ s t h, (s, t) ∈ Band → h ∈ Ioo 0 δ →
        0 ≤ Qplus s t h ∧ 0 ≤ Qminus s t h ∧
        Qplus s t h + Qminus s t h =
          -((L1 (s + h) t - L1 s t) / h) - ((L2 (x0 s t) (s + h) - L2 (x0 s t) s) / h) ∧
        Qplus s t h ≤ 2 * C ∧ Qminus s t h ≤ 2 * C := by
      intro s t h hst hh
      have hsub := hBand_sub s t hst.1 hst.2
      have hsp := hα_spec s t hsub.1 hsub.2
      have hm := hBand_strip s t hst.1 hst.2
      have hinv := hBand_inv s t hst
      have hm_inv := hBand_strip (x0 s t) s hinv.1 hinv.2
      have hsm := hsh_mem s t h hst hh
      have hQp_def : Qplus s t h = (L1 (s + h) (F (αOf s t) (s + h)) - L1 (s + h) t) / h :=
        if_pos hst
      have hQm_def : Qminus s t h =
          (L2 (Finv (αOf s t) (s + h)) (s + h) - L2 (x0 s t) (s + h)) / h := if_pos hst
      have ht_le_Fsh : t ≤ F (αOf s t) (s + h) := by
        nth_rw 1 [← hsp.2]; exact (hF_mono_x _ hsp.1 (by linarith [hh.1])).le
      have hQp_nn : 0 ≤ Qplus s t h := by
        rw [hQp_def]
        apply div_nonneg _ hh.1.le
        have hmono_v := monotone_of_deriv_nonneg_Ioo (f := fun v => L1 (s + h) v)
          (f' := fun v => L12 (s + h) v) (a := t) (b := F (αOf s t) (s + h))
          (hL1_cont.comp (continuousOn_const.prodMk continuousOn_id) (fun v hv =>
            ⟨lt_of_lt_of_le hsm.1.1 hv.1, lt_of_le_of_lt hv.2 hsm.2.1.2⟩))
          (fun v hv => hL1_d2 (s + h) v (lt_trans hsm.1.1 hv.1) (lt_trans hv.2 hsm.2.1.2))
          (fun v hv => hL12_nonneg (s + h) v (lt_trans hsm.1.1 hv.1) (lt_trans hv.2 hsm.2.1.2))
        exact sub_nonneg.mpr (hmono_v t (left_mem_Icc.mpr ht_le_Fsh)
          (F (αOf s t) (s + h)) (right_mem_Icc.mpr ht_le_Fsh) ht_le_Fsh)
      have hx0_le_Finv : x0 s t ≤ Finv (αOf s t) (s + h) := by
        rw [← hFinv_x0 s t hsub.1 hsub.2]
        exact (hFinv_mono _ hsp.1 (by linarith [hh.1])).le
      have hQm_nn : 0 ≤ Qminus s t h := by
        rw [hQm_def]
        apply div_nonneg _ hh.1.le
        have hmono_u := monotone_of_deriv_nonneg_Ioo (f := fun u => L2 u (s + h))
          (f' := fun u => L12 u (s + h)) (a := x0 s t) (b := Finv (αOf s t) (s + h))
          (hL2_cont.comp (continuousOn_id.prodMk continuousOn_const) (fun u hu => by
            dsimp only [id_eq, StripSet, mem_setOf_eq]
            exact ⟨lt_of_le_of_lt hu.2 hsm.2.2.2.1, by linarith [hu.1, hsm.2.2.1.2]⟩))
          (fun u hu => hL2_d1 u (s + h) (lt_trans hu.2 hsm.2.2.2.1) (by linarith [hu.1, hsm.2.2.1.2]))
          (fun u hu => hL12_nonneg u (s + h) (lt_trans hu.2 hsm.2.2.2.1) (by linarith [hu.1, hsm.2.2.1.2]))
        exact sub_nonneg.mpr (hmono_u (x0 s t) (left_mem_Icc.mpr hx0_le_Finv)
          (Finv (αOf s t) (s + h)) (right_mem_Icc.mpr hx0_le_Finv) hx0_le_Finv)
      have hEL1 : L2 (x0 s t) s + L1 s t = 0 := by
        have h1 := hEL (αOf s t) hsp.1 (x0 s t)
        have hF_x0_s : F (αOf s t) (x0 s t) = s := by
          rw [← hFinv_x0 s t hsub.1 hsub.2, hFinv_spec _ hsp.1 s]
        rw [hF_x0_s, hsp.2] at h1; exact h1
      have hEL2 : L2 (Finv (αOf s t) (s + h)) (s + h) + L1 (s + h) (F (αOf s t) (s + h)) = 0 := by
        have h2 := hEL (αOf s t) hsp.1 (Finv (αOf s t) (s + h))
        rw [hFinv_spec _ hsp.1 (s + h)] at h2; exact h2
      have hsum_eq : Qplus s t h + Qminus s t h =
          -((L1 (s + h) t - L1 s t) / h) - ((L2 (x0 s t) (s + h) - L2 (x0 s t) s) / h) := by
        rw [hQp_def, hQm_def]
        field_simp [hh.1.ne']
        linarith
      have hbd1 : |L1 (s + h) t - L1 s t| ≤ C * h := by
        have := abs_sub_le_of_deriv_bound (by linarith [hh.1] : s ≤ s + h)
          (hL1_cont.comp (continuousOn_id.prodMk continuousOn_const) (fun u hu => by
            dsimp only [id_eq, StripSet, mem_setOf_eq]
            exact ⟨by linarith [hu.2, hh.2, hm.1, hδ_eq], by linarith [hu.1, hm.2, hδ_eq]⟩))
          (fun u hu => hL1_d1 u t (by linarith [hu.2, hh.2, hm.1, hδ_eq]) (by linarith [hu.1, hm.2, hδ_eq]))
          (fun u hu => (hC u t (by linarith [hu.2, hh.2, hm.1, hδ_eq]) (by linarith [hu.1, hm.2, hδ_eq])).1)
        simpa [add_sub_cancel_left] using this
      have hbd2 : |L2 (x0 s t) (s + h) - L2 (x0 s t) s| ≤ C * h := by
        have := abs_sub_le_of_deriv_bound (by linarith [hh.1] : s ≤ s + h)
          (hL2_cont.comp (continuousOn_const.prodMk continuousOn_id) (fun v hv => by
            dsimp only [id_eq, StripSet, mem_setOf_eq]
            exact ⟨by linarith [hv.1, hm_inv.1, hδ_eq], by linarith [hv.2, hh.2, hm_inv.2, hδ_eq]⟩))
          (fun v hv => hL2_d2 (x0 s t) v (by linarith [hv.1, hm_inv.1, hδ_eq]) (by linarith [hv.2, hh.2, hm_inv.2, hδ_eq]))
          (fun v hv => (hC (x0 s t) v (by linarith [hv.1, hm_inv.1, hδ_eq]) (by linarith [hv.2, hh.2, hm_inv.2, hδ_eq])).2.1)
        simpa [add_sub_cancel_left] using this
      have hsum_le : Qplus s t h + Qminus s t h ≤ 2 * C := by
        rw [hsum_eq]
        have h1 : -((L1 (s + h) t - L1 s t) / h) ≤ C := by
          rw [← neg_div, div_le_iff₀ hh.1]; linarith [(abs_le.mp hbd1).1]
        have h2 : -((L2 (x0 s t) (s + h) - L2 (x0 s t) s) / h) ≤ C := by
          rw [← neg_div, div_le_iff₀ hh.1]; linarith [(abs_le.mp hbd2).1]
        linarith
      exact ⟨hQp_nn, hQm_nn, hsum_eq, by linarith, by linarith⟩
    -- Define rplus and rminus
    let rplus : ℝ → ℝ → ℝ := fun s t => limsupPos (Qplus s t) δ
    let rminus : ℝ → ℝ → ℝ := fun s t => liminfPos (Qminus s t) δ
    -- Continuity of Qplus s t h in h ∈ (0, δ) for (s, t) ∈ Band
    have hQp_cont_h : ∀ s t, (s, t) ∈ Band → ContinuousOn (Qplus s t) (Ioo 0 δ) := by
      intro s t hst
      have hsub := hBand_sub s t hst.1 hst.2
      have hsp := hα_spec s t hsub.1 hsub.2
      have heq : EqOn (Qplus s t)
          (fun h => (L1 (s + h) (F (αOf s t) (s + h)) - L1 (s + h) t) / h) (Ioo 0 δ) :=
        fun h _ => if_pos hst
      refine ContinuousOn.congr ?_ heq
      have h1 : ContinuousOn (fun h => L1 (s + h) (F (αOf s t) (s + h))) (Ioo 0 δ) :=
        hL1_cont.comp ((continuous_const.add continuous_id).prodMk
          ((hF_cont_x _ hsp.1).comp (continuous_const.add continuous_id))).continuousOn
          (fun h hh => (hsh_mem s t h hst hh).2.1)
      have h2 : ContinuousOn (fun h => L1 (s + h) t) (Ioo 0 δ) :=
        hL1_cont.comp ((continuous_const.add continuous_id).prodMk continuous_const).continuousOn
          (fun h hh => (hsh_mem s t h hst hh).1)
      exact (h1.sub h2).div continuousOn_id (fun h hh => hh.1.ne')
    -- Measurability of (s, t) ↦ Qplus s t h and Qminus s t h for fixed h ∈ (0, δ)
    have hQp_meas : ∀ h ∈ Ioo 0 δ, Measurable (fun p : ℝ × ℝ => Qplus p.1 p.2 h) := by
      intro h hh
      have hcont_on : ContinuousOn
          (fun p : ℝ × ℝ => (L1 (p.1 + h) (F (αOf p.1 p.2) (p.1 + h)) - L1 (p.1 + h) p.2) / h) Band := by
        have hF_comp : ContinuousOn (fun p : ℝ × ℝ => F (αOf p.1 p.2) (p.1 + h)) Band :=
          hF_cont.comp ((hα_cont.mono (fun p hp => hBand_sub p.1 p.2 hp.1 hp.2)).prodMk
            (continuous_fst.add continuous_const).continuousOn)
            (fun p hp => ⟨(hα_spec p.1 p.2 (hBand_sub p.1 p.2 hp.1 hp.2).1
              (hBand_sub p.1 p.2 hp.1 hp.2).2).1, trivial⟩)
        have h1 : ContinuousOn (fun p : ℝ × ℝ => L1 (p.1 + h) (F (αOf p.1 p.2) (p.1 + h))) Band :=
          hL1_cont.comp ((continuous_fst.add continuous_const).continuousOn.prodMk hF_comp)
            (fun p hp => (hsh_mem p.1 p.2 h hp hh).2.1)
        have h2 : ContinuousOn (fun p : ℝ × ℝ => L1 (p.1 + h) p.2) Band :=
          hL1_cont.comp ((continuous_fst.add continuous_const).continuousOn.prodMk continuousOn_snd)
            (fun p hp => (hsh_mem p.1 p.2 h hp hh).1)
        exact (h1.sub h2).div_const h
      exact measurable_ite_of_continuousOn hBand_closed.measurableSet hcont_on
    have hQm_meas : ∀ h ∈ Ioo 0 δ, Measurable (fun p : ℝ × ℝ => Qminus p.1 p.2 h) := by
      intro h hh
      have hx0_cont : ContinuousOn (fun p : ℝ × ℝ => x0 p.1 p.2) Band := by
        have heq : EqOn (fun p : ℝ × ℝ => x0 p.1 p.2) (fun p : ℝ × ℝ => Finv (αOf p.1 p.2) p.1) Band :=
          fun p hp => (hFinv_x0 p.1 p.2 (hBand_sub p.1 p.2 hp.1 hp.2).1 (hBand_sub p.1 p.2 hp.1 hp.2).2).symm
        exact ContinuousOn.congr (hFinv_cont.comp
          ((hα_cont.mono (fun p hp => hBand_sub p.1 p.2 hp.1 hp.2)).prodMk continuousOn_fst)
          (fun p hp => ⟨(hα_spec p.1 p.2 (hBand_sub p.1 p.2 hp.1 hp.2).1
            (hBand_sub p.1 p.2 hp.1 hp.2).2).1, trivial⟩)) heq
      have hcont_on : ContinuousOn
          (fun p : ℝ × ℝ => (L2 (Finv (αOf p.1 p.2) (p.1 + h)) (p.1 + h) - L2 (x0 p.1 p.2) (p.1 + h)) / h)
          Band := by
        have hFi_comp : ContinuousOn (fun p : ℝ × ℝ => Finv (αOf p.1 p.2) (p.1 + h)) Band :=
          hFinv_cont.comp ((hα_cont.mono (fun p hp => hBand_sub p.1 p.2 hp.1 hp.2)).prodMk
            (continuous_fst.add continuous_const).continuousOn)
            (fun p hp => ⟨(hα_spec p.1 p.2 (hBand_sub p.1 p.2 hp.1 hp.2).1
              (hBand_sub p.1 p.2 hp.1 hp.2).2).1, trivial⟩)
        have h1 : ContinuousOn (fun p : ℝ × ℝ => L2 (Finv (αOf p.1 p.2) (p.1 + h)) (p.1 + h)) Band :=
          hL2_cont.comp (hFi_comp.prodMk (continuous_fst.add continuous_const).continuousOn)
            (fun p hp => (hsh_mem p.1 p.2 h hp hh).2.2.2)
        have h2 : ContinuousOn (fun p : ℝ × ℝ => L2 (x0 p.1 p.2) (p.1 + h)) Band :=
          hL2_cont.comp (hx0_cont.prodMk (continuous_fst.add continuous_const).continuousOn)
            (fun p hp => (hsh_mem p.1 p.2 h hp hh).2.2.1)
        exact (h1.sub h2).div_const h
      exact measurable_ite_of_continuousOn hBand_closed.measurableSet hcont_on
    have hrplus_meas : Measurable (Function.uncurry rplus) := by
      refine Measurable.iInf fun n => Measurable.iSup fun q => ?_
      exact hQp_meas q.val ⟨q.prop.1, lt_of_lt_of_le q.prop.2 (min_le_left _ _)⟩
    have hrminus_meas : Measurable (Function.uncurry rminus) := by
      refine Measurable.iSup fun n => Measurable.iInf fun q => ?_
      exact hQm_meas q.val ⟨q.prop.1, lt_of_lt_of_le q.prop.2 (min_le_left _ _)⟩
    -- Periodicity of rminus
    have hBand_per : ∀ s t, (s + 1, t + 1) ∈ Band ↔ (s, t) ∈ Band := by
      intro s t
      simp only [Band, mem_setOf_eq, hF_per a ha_mem, hF_per b hb_mem]
      constructor <;> intro ⟨h1, h2⟩ <;> exact ⟨by linarith, by linarith⟩
    have hFinv_per : ∀ α ∈ Ioo (0:ℝ) 1, ∀ y, Finv α (y + 1) = Finv α y + 1 := by
      intro α hα y
      exact (hF_mono_x α hα).injective (by rw [hFinv_spec α hα, hF_per α hα, hFinv_spec α hα])
    have hx0_per : ∀ s t, s < t → t < s + 1 → x0 (s + 1) (t + 1) = x0 s t + 1 := by
      intro s t h1 h2
      rw [← hFinv_x0 (s + 1) (t + 1) (by linarith) (by linarith),
        ← hFinv_x0 s t h1 h2, hα_per s t h1 h2,
        hFinv_per _ (hα_spec s t h1 h2).1]
    have hrminus_per : ∀ s t, s < t → t < s + 1 → rminus (s + 1) (t + 1) = rminus s t := by
      intro s t h1 h2
      have hQm_eq : ∀ h ∈ Ioo 0 δ, Qminus (s + 1) (t + 1) h = Qminus s t h := by
        intro h hh
        by_cases hst : (s, t) ∈ Band
        · have hst1 : (s + 1, t + 1) ∈ Band := (hBand_per s t).mpr hst
          rw [show Qminus (s + 1) (t + 1) h = _ from if_pos hst1,
            show Qminus s t h = _ from if_pos hst]
          have hsm := hsh_mem s t h hst hh
          have hα1 := hα_per s t h1 h2
          have hsp := hα_spec s t h1 h2
          have ha1 : (s + 1) + h = (s + h) + 1 := by ring
          rw [hα1, ha1, hFinv_per _ hsp.1 (s + h), hx0_per s t h1 h2,
            hL2_per _ _ hsm.2.2.2.1 hsm.2.2.2.2,
            hL2_per _ _ hsm.2.2.1.1 hsm.2.2.1.2]
        · have hst1 : (s + 1, t + 1) ∉ Band := fun hc => hst ((hBand_per s t).mp hc)
          rw [show Qminus (s + 1) (t + 1) h = 0 from if_neg hst1,
            show Qminus s t h = 0 from if_neg hst]
      simp only [rminus, liminfPos, ratInfBelow]
      congr 1; funext n; congr 1; funext q
      exact hQm_eq q.val ⟨q.prop.1, lt_of_lt_of_le q.prop.2 (min_le_left _ _)⟩
    -- Bounds on rplus, rminus on Band
    have hr_bounds : ∀ s t, (s, t) ∈ Band →
        0 ≤ rplus s t ∧ rplus s t ≤ 2 * C ∧ 0 ≤ rminus s t ∧ rminus s t ≤ 2 * C := by
      intro s t hst
      have hp := limsupPos_bounds hδ_pos (fun h hh => (hQ_props s t h hst hh).1)
        (fun h hh => (hQ_props s t h hst hh).2.2.2.1)
      have hm := liminfPos_bounds hδ_pos (fun h hh => (hQ_props s t h hst hh).2.1)
        (fun h hh => (hQ_props s t h hst hh).2.2.2.2)
      exact ⟨hp.1, hp.2, hm.1, hm.2⟩
    -- Exact sum identity at EVERY (s, t) ∈ Band
    have hr_sum : ∀ s t, (s, t) ∈ Band →
        rplus s t + rminus s t = -L11 s t - L22 (x0 s t) s := by
      intro s t hst
      have hsub := hBand_sub s t hst.1 hst.2
      have hinv := hBand_inv s t hst
      have hsub_inv := hBand_sub (x0 s t) s hinv.1 hinv.2
      apply limsupPos_add_liminfPos_eq hδ_pos
        (fun h hh => (hQ_props s t h hst hh).1)
        (fun h hh => (hQ_props s t h hst hh).2.2.2.1)
        (fun h hh => (hQ_props s t h hst hh).2.1)
        (fun h hh => (hQ_props s t h hst hh).2.2.2.2)
      have hd1 : Tendsto (fun h => (L1 (s + h) t - L1 s t) / h) (𝓝[>] 0) (𝓝 (L11 s t)) := by
        have hd := (hL1_d1 s t hsub.1 hsub.2).tendsto_slope_zero_right
        simpa [smul_eq_mul, inv_mul_eq_div] using hd
      have hd2 : Tendsto (fun h => (L2 (x0 s t) (s + h) - L2 (x0 s t) s) / h) (𝓝[>] 0)
          (𝓝 (L22 (x0 s t) s)) := by
        have hd := (hL2_d2 (x0 s t) s hsub_inv.1 hsub_inv.2).tendsto_slope_zero_right
        simpa [smul_eq_mul, inv_mul_eq_div] using hd
      have hlim_rhs : Tendsto (fun h => -((L1 (s + h) t - L1 s t) / h) -
          ((L2 (x0 s t) (s + h) - L2 (x0 s t) s) / h)) (𝓝[>] 0) (𝓝 (-L11 s t - L22 (x0 s t) s)) :=
        hd1.neg.sub hd2
      refine hlim_rhs.congr' ?_
      have hev : Ioo 0 δ ∈ 𝓝[>] (0 : ℝ) := Ioo_mem_nhdsGT hδ_pos
      filter_upwards [hev] with h hh
      exact (hQ_props s t h hst hh).2.2.1.symm
    -- Product inequality at EVERY (s, t) ∈ Band: L12(s, t)^2 ≤ rplus(s, t) * rminus(t, x2 s t)
    have hr_prod : ∀ s t, (s, t) ∈ Band →
        (L12 s t) ^ 2 ≤ rplus s t * rminus t (x2 s t) := by
      intro s t hst
      have hsub := hBand_sub s t hst.1 hst.2
      have hsp := hα_spec s t hsub.1 hsub.2
      have hst' : (t, x2 s t) ∈ Band := hBand_shift s t hst
      have hsub' := hBand_sub t (x2 s t) hst'.1 hst'.2
      have hα' : αOf t (x2 s t) = αOf s t := by
        have hx2 : x2 s t = F (αOf s t) t := by rw [← hsp.2, hF_x2 _ hsp.1 s, hsp.2]
        exact hα_uniq t (x2 s t) (αOf s t) hsub'.1 hsub'.2 hsp.1 hx2.symm
      have hx0' : x0 t (x2 s t) = s := by
        have hx := hF_x0 (αOf s t) hsp.1 s
        rw [hsp.2] at hx
        have hx2 : F (αOf s t) t = x2 s t := by rw [← hsp.2, hF_x2 _ hsp.1 s, hsp.2]
        rw [hx2] at hx
        exact hx
      apply prod_le_limsupPos_mul_liminfPos hδ_pos
        (hQp_cont_h s t hst)
        (fun h hh => (hQ_props s t h hst hh).1)
        (fun h hh => (hQ_props s t h hst hh).2.2.2.1)
        (fun k hk => (hQ_props t (x2 s t) k hst' hk).2.1)
        (fun k hk => (hQ_props t (x2 s t) k hst' hk).2.2.2.2)
      intro k hk_mem hk_lim
      let h_raw : ℕ → ℝ := fun n => Finv (αOf s t) (t + k n) - s
      have hh_raw_pos : ∀ n, 0 < h_raw n := by
        intro n
        have h1 : Finv (αOf s t) t < Finv (αOf s t) (t + k n) :=
          hFinv_mono _ hsp.1 (by linarith [(hk_mem n).1])
        have h2 : Finv (αOf s t) t = s := by nth_rw 2 [← hsp.2]; exact hFinv_left _ hsp.1 s
        dsimp [h_raw]; linarith
      have hh_raw_lim : Tendsto h_raw atTop (𝓝 0) := by
        have hcont_at : ContinuousAt (Finv (αOf s t)) t := (hFinv_cont_y _ hsp.1).continuousAt
        have htk : Tendsto (fun n => t + k n) atTop (𝓝 t) := by
          simpa using tendsto_const_nhds.add hk_lim
        have hlim1 : Tendsto (fun n => Finv (αOf s t) (t + k n)) atTop (𝓝 (Finv (αOf s t) t)) :=
          hcont_at.tendsto.comp htk
        have h2 : Finv (αOf s t) t = s := by nth_rw 2 [← hsp.2]; exact hFinv_left _ hsp.1 s
        rw [h2] at hlim1
        have hsub0 : Tendsto (fun n => Finv (αOf s t) (t + k n) - s) atTop (𝓝 (s - s)) :=
          hlim1.sub tendsto_const_nhds
        simpa [h_raw] using hsub0
      let h : ℕ → ℝ := fun n => min (h_raw n) (δ / 2)
      have hh_mem : ∀ n, h n ∈ Ioo 0 δ := fun n =>
        ⟨lt_min (hh_raw_pos n) (half_pos hδ_pos), lt_of_le_of_lt (min_le_right _ _) (half_lt_self hδ_pos)⟩
      have hh_lim : Tendsto h atTop (𝓝 0) :=
        squeeze_zero (fun n => (hh_mem n).1.le) (fun n => min_le_left _ _) hh_raw_lim
      refine ⟨h, hh_mem, hh_lim, ?_⟩
      have hev_eq : ∀ᶠ n in atTop, h n = h_raw n ∧ h_raw n < δ / 2 := by
        filter_upwards [hh_raw_lim.eventually (gt_mem_nhds (half_pos hδ_pos))] with n hn
        exact ⟨min_eq_left hn.le, hn⟩
      have hprod_ev : ∀ᶠ n in atTop,
          ∃ ξ η : ℝ, ξ ∈ Ioo s (s + h n) ∧ η ∈ Ioo t (t + k n) ∧
            Qplus s t (h n) * Qminus t (x2 s t) (k n) =
              L12 (s + h n) η * L12 ξ (t + k n) := by
        have hm := hBand_strip s t hst.1 hst.2
        have hk_small : ∀ᶠ n in atTop, k n < δ / 2 :=
          hk_lim.eventually (gt_mem_nhds (half_pos hδ_pos))
        filter_upwards [hev_eq, hk_small] with n ⟨heq, hhn⟩ hkn
        have hF_sh : F (αOf s t) (s + h n) = t + k n := by
          rw [heq]; dsimp [h_raw]; rw [add_sub_cancel, hFinv_spec _ hsp.1]
        have hFinv_tk : Finv (αOf t (x2 s t)) (t + k n) = s + h n := by
          rw [hα', heq]; dsimp [h_raw]; ring
        have hQp_n : Qplus s t (h n) = (L1 (s + h n) (t + k n) - L1 (s + h n) t) / h n := by
          rw [show Qplus s t (h n) = _ from if_pos hst, hF_sh]
        have hQm_n : Qminus t (x2 s t) (k n) = (L2 (s + h n) (t + k n) - L2 s (t + k n)) / k n := by
          rw [show Qminus t (x2 s t) (k n) = _ from if_pos hst', hFinv_tk, hx0']
        have hhn' : h n < δ / 2 := by rw [heq]; exact hhn
        have hsh_lt_t : s + h n < t := by linarith [hm.1, hδ_eq]
        have htk_lt_s1 : t + k n < s + 1 := by linarith [hm.2, hδ_eq]
        have hhn_pos : 0 < h n := (hh_mem n).1
        have hkn_pos : 0 < k n := (hk_mem n).1
        obtain ⟨η, hη, hη_eq⟩ := exists_hasDerivAt_eq_slope
          (fun v => L1 (s + h n) v) (fun v => L12 (s + h n) v) (by linarith : t < t + k n)
          (hL1_cont.comp (continuousOn_const.prodMk continuousOn_id) (fun v hv => by
            dsimp only [id_eq, StripSet, mem_setOf_eq]
            exact ⟨by linarith [hv.1], by linarith [hv.2]⟩))
          (fun v hv => hL1_d2 (s + h n) v (by linarith [hv.1]) (by linarith [hv.2]))
        obtain ⟨ξ, hξ, hξ_eq⟩ := exists_hasDerivAt_eq_slope
          (fun u => L2 u (t + k n)) (fun u => L12 u (t + k n)) (by linarith : s < s + h n)
          (hL2_cont.comp (continuousOn_id.prodMk continuousOn_const) (fun u hu => by
            dsimp only [id_eq, StripSet, mem_setOf_eq]
            exact ⟨by linarith [hu.2], by linarith [hu.1]⟩))
          (fun u hu => hL2_d1 u (t + k n) (by linarith [hu.2]) (by linarith [hu.1]))
        refine ⟨ξ, η, hξ, hη, ?_⟩
        rw [hQp_n, hQm_n, hη_eq, hξ_eq]
        have hhk1 : (t + k n) - t = k n := by ring
        have hhk2 : (s + h n) - s = h n := by ring
        rw [hhk1, hhk2]
        have hne1 : h n ≠ 0 := hhn_pos.ne'
        have hne2 : k n ≠ 0 := hkn_pos.ne'
        field_simp [hne1, hne2]
      rw [Metric.tendsto_atTop]
      intro ε hε
      have hcont_at : ContinuousAt (Function.uncurry L12) (s, t) :=
        hL12_cont.continuousAt (hStrip_open.mem_nhds hsub)
      have hprod_cont : ContinuousAt
          (fun pq : (ℝ × ℝ) × (ℝ × ℝ) => Function.uncurry L12 pq.1 * Function.uncurry L12 pq.2)
          ((s, t), (s, t)) := by
        have hc1 : ContinuousAt (fun pq : (ℝ × ℝ) × (ℝ × ℝ) => Function.uncurry L12 pq.1) ((s, t), (s, t)) :=
          ContinuousAt.comp (g := Function.uncurry L12) (f := Prod.fst) hcont_at continuousAt_fst
        have hc2 : ContinuousAt (fun pq : (ℝ × ℝ) × (ℝ × ℝ) => Function.uncurry L12 pq.2) ((s, t), (s, t)) :=
          ContinuousAt.comp (g := Function.uncurry L12) (f := Prod.snd) hcont_at continuousAt_snd
        exact hc1.mul hc2
      rw [Metric.continuousAt_iff] at hprod_cont
      obtain ⟨ρ, hρ, hρ_map⟩ := hprod_cont ε hε
      have hev_small : ∀ᶠ n in atTop, h n < ρ ∧ k n < ρ :=
        (hh_lim.eventually (gt_mem_nhds hρ)).and (hk_lim.eventually (gt_mem_nhds hρ))
      rw [Filter.eventually_atTop] at hprod_ev hev_small
      obtain ⟨N₁, hN₁⟩ := hprod_ev
      obtain ⟨N₂, hN₂⟩ := hev_small
      refine ⟨max N₁ N₂, fun n hn => ?_⟩
      obtain ⟨ξ, η, hξ, hη, hpeq⟩ := hN₁ n (le_trans (le_max_left _ _) hn)
      obtain ⟨hhr, hkr⟩ := hN₂ n (le_trans (le_max_right _ _) hn)
      rw [hpeq, sq]
      have hd_pair : dist ((s + h n, η), (ξ, t + k n)) ((s, t), (s, t)) < ρ := by
        rw [Prod.dist_eq, max_lt_iff, Prod.dist_eq, Prod.dist_eq, max_lt_iff, max_lt_iff]
        refine ⟨⟨?_, ?_⟩, ⟨?_, ?_⟩⟩
        · rw [Real.dist_eq, add_sub_cancel_left, abs_of_pos (hh_mem n).1]; exact hhr
        · rw [Real.dist_eq, abs_lt]; constructor <;> linarith [hη.1, hη.2]
        · rw [Real.dist_eq, abs_lt]; constructor <;> linarith [hξ.1, hξ.2]
        · rw [Real.dist_eq, add_sub_cancel_left, abs_of_pos (hk_mem n).1]; exact hkr
      exact hρ_map hd_pair
    -- AM-GM: rplus(s, t) + rminus(t, x2 s t) ≥ 2 * L12(s, t) on Band
    have hr_amgm : ∀ s t, (s, t) ∈ Band →
        2 * L12 s t ≤ rplus s t + rminus t (x2 s t) := by
      intro s t hst
      have hsub := hBand_sub s t hst.1 hst.2
      have hL12_nn : 0 ≤ L12 s t := hL12_nonneg s t hsub.1 hsub.2
      have hp_nn : 0 ≤ rplus s t := (hr_bounds s t hst).1
      have hm_nn : 0 ≤ rminus t (x2 s t) := (hr_bounds t (x2 s t) (hBand_shift s t hst)).2.2.1
      have hpr := hr_prod s t hst
      nlinarith [sq_nonneg (rplus s t - rminus t (x2 s t)),
        sq_nonneg (rplus s t + rminus t (x2 s t) - 2 * L12 s t)]
    -- Helper: any measurable bounded function on Band times L12 is intervalIntegrable
    have hBand_int : ∀ (φ : ℝ → ℝ → ℝ),
        Measurable (Function.uncurry φ) →
        (∃ M, ∀ s t, (s, t) ∈ Band → |φ s t| ≤ M) →
        (∀ s, IntervalIntegrable (fun t => φ s t * L12 s t) volume (F a s) (F b s)) ∧
        IntervalIntegrable (fun s => ∫ t in (F a s)..(F b s), φ s t * L12 s t) volume 0 1 := by
      intro φ hφ_meas ⟨M, hM⟩
      have hM_nn : 0 ≤ M := by
        have h0 : (0, F a 0) ∈ Band := ⟨le_rfl, (hF_mono_α 0 ha_mem hb_mem hab).le⟩
        exact (abs_nonneg _).trans (hM 0 (F a 0) h0)
      have hL12_meas_Band : Measurable (fun p : ℝ × ℝ => if p ∈ Band then L12 p.1 p.2 else 0) :=
        measurable_ite_of_continuousOn hBand_closed.measurableSet
          (hL12_cont.mono (fun p hp => hBand_sub p.1 p.2 hp.1 hp.2))
      have hprod_meas : Measurable (fun p : ℝ × ℝ => if p ∈ Band then φ p.1 p.2 * L12 p.1 p.2 else 0) := by
        have heq : (fun p : ℝ × ℝ => if p ∈ Band then φ p.1 p.2 * L12 p.1 p.2 else 0) =
            fun p : ℝ × ℝ => if p ∈ Band then Function.uncurry φ p *
              (if p ∈ Band then L12 p.1 p.2 else 0) else 0 := by
          funext p; by_cases hp : p ∈ Band
          · simp [hp, Function.uncurry]
          · simp [hp]
        rw [heq]
        exact Measurable.ite hBand_closed.measurableSet (hφ_meas.mul hL12_meas_Band) measurable_const
      have hinner : ∀ s, IntervalIntegrable (fun t => φ s t * L12 s t) volume (F a s) (F b s) := by
        intro s
        have hle : F a s ≤ F b s := (hF_mono_α s ha_mem hb_mem hab).le
        rw [intervalIntegrable_iff_integrableOn_Icc_of_le hle]
        have hmeas_t : Measurable (fun t => if (s, t) ∈ Band then φ s t * L12 s t else 0) :=
          hprod_meas.comp (measurable_const.prodMk measurable_id)
        have hAE_eq : EqOn (fun t => φ s t * L12 s t)
            (fun t => if (s, t) ∈ Band then φ s t * L12 s t else 0) (Icc (F a s) (F b s)) :=
          fun t ht => (if_pos ht).symm
        refine IntegrableOn.congr_fun ?_ hAE_eq.symm measurableSet_Icc
        refine IntegrableOn.of_bound measure_Icc_lt_top hmeas_t.aestronglyMeasurable (M * C) ?_
        filter_upwards [ae_restrict_mem measurableSet_Icc] with t ht
        have hst : (s, t) ∈ Band := ht
        change ‖if (s, t) ∈ Band then φ s t * L12 s t else 0‖ ≤ M * C
        rw [if_pos hst, Real.norm_eq_abs, abs_mul]
        have hsub := hBand_sub s t hst.1 hst.2
        exact mul_le_mul (hM s t hst) (hC s t hsub.1 hsub.2).2.2 (abs_nonneg _) hM_nn
      refine ⟨hinner, ?_⟩
      rw [intervalIntegrable_iff_integrableOn_Icc_of_le (by norm_num : (0:ℝ) ≤ 1)]
      have hlo_min : ∀ s ∈ Icc (0:ℝ) 1, (0:ℝ) ≤ F a s := fun s hs =>
        le_trans hs.1 (hF_strip a ha_mem s).1.le
      have hhi_max : ∀ s ∈ Icc (0:ℝ) 1, F b s ≤ 2 := fun s hs => by
        have := (hF_strip b hb_mem s).2; linarith [hs.2]
      have hOuter_eq : ∀ s ∈ Icc (0:ℝ) 1,
          (∫ t in (F a s)..(F b s), φ s t * L12 s t) =
          ∫ t in Icc (0:ℝ) 2, (if (s, t) ∈ Band then φ s t * L12 s t else 0) := by
        intro s hs
        have hle : F a s ≤ F b s := (hF_mono_α s ha_mem hb_mem hab).le
        rw [intervalIntegral.integral_of_le hle, setIntegral_congr_set Ioc_ae_eq_Icc]
        have hsub_icc : Icc (F a s) (F b s) ⊆ Icc (0:ℝ) 2 := fun t ht =>
          ⟨le_trans (hlo_min s hs) ht.1, le_trans ht.2 (hhi_max s hs)⟩
        have h1 : ∫ t in Icc (F a s) (F b s), φ s t * L12 s t =
            ∫ t in Icc (0:ℝ) 2, (Icc (F a s) (F b s)).indicator (fun t => φ s t * L12 s t) t := by
          rw [setIntegral_indicator measurableSet_Icc, inter_eq_right.mpr hsub_icc]
        rw [h1]
        apply setIntegral_congr_fun measurableSet_Icc
        intro t _
        dsimp only
        by_cases ht : t ∈ Icc (F a s) (F b s)
        · have htB : (s, t) ∈ Band := ht
          rw [Set.indicator_of_mem ht, if_pos htB]
        · have htB : (s, t) ∉ Band := ht
          rw [Set.indicator_of_notMem ht, if_neg htB]
      have hint_2d : Integrable (fun p : ℝ × ℝ => if p ∈ Band then φ p.1 p.2 * L12 p.1 p.2 else 0)
          ((volume.restrict (Icc (0:ℝ) 1)).prod (volume.restrict (Icc (0:ℝ) 2))) := by
        rw [Measure.prod_restrict]
        refine IntegrableOn.of_bound ?_ hprod_meas.aestronglyMeasurable (M * C) ?_
        · rw [Measure.prod_prod]
          exact ENNReal.mul_lt_top measure_Icc_lt_top measure_Icc_lt_top
        · filter_upwards [ae_restrict_mem (measurableSet_Icc.prod measurableSet_Icc)] with p _
          by_cases hp : p ∈ Band
          · rw [if_pos hp, Real.norm_eq_abs, abs_mul]
            have hsub := hBand_sub p.1 p.2 hp.1 hp.2
            exact mul_le_mul (hM p.1 p.2 hp) (hC p.1 p.2 hsub.1 hsub.2).2.2 (abs_nonneg _) hM_nn
          · rw [if_neg hp, norm_zero]; exact mul_nonneg hM_nn hC_pos.le
      exact IntegrableOn.congr_fun hint_2d.integral_prod_left (fun s hs => (hOuter_eq s hs).symm) measurableSet_Icc
    -- Measurability of L11, L22, L12, L22_prev (defined as 0 outside Band for hShiftInv)
    let L11B : ℝ → ℝ → ℝ := fun s t => if (s, t) ∈ Band then L11 s t else 0
    let L22B : ℝ → ℝ → ℝ := fun s t => if (s, t) ∈ Band then L22 s t else 0
    let L12B : ℝ → ℝ → ℝ := fun s t => if (s, t) ∈ Band then L12 s t else 0
    let L22prevB : ℝ → ℝ → ℝ := fun s t => if (s, t) ∈ Band then L22 (x0 s t) s else 0
    have hL11B_meas : Measurable (Function.uncurry L11B) :=
      measurable_ite_of_continuousOn hBand_closed.measurableSet
        (hL11_cont.mono (fun p hp => hBand_sub p.1 p.2 hp.1 hp.2))
    have hL22B_meas : Measurable (Function.uncurry L22B) :=
      measurable_ite_of_continuousOn hBand_closed.measurableSet
        (hL22_cont.mono (fun p hp => hBand_sub p.1 p.2 hp.1 hp.2))
    have hL12B_meas : Measurable (Function.uncurry L12B) :=
      measurable_ite_of_continuousOn hBand_closed.measurableSet
        (hL12_cont.mono (fun p hp => hBand_sub p.1 p.2 hp.1 hp.2))
    have hL22prevB_meas : Measurable (Function.uncurry L22prevB) := by
      have hx0_cont : ContinuousOn (fun p : ℝ × ℝ => x0 p.1 p.2) Band := by
        have heq : EqOn (fun p : ℝ × ℝ => x0 p.1 p.2) (fun p : ℝ × ℝ => Finv (αOf p.1 p.2) p.1) Band :=
          fun p hp => (hFinv_x0 p.1 p.2 (hBand_sub p.1 p.2 hp.1 hp.2).1 (hBand_sub p.1 p.2 hp.1 hp.2).2).symm
        exact ContinuousOn.congr (hFinv_cont.comp
          ((hα_cont.mono (fun p hp => hBand_sub p.1 p.2 hp.1 hp.2)).prodMk continuousOn_fst)
          (fun p hp => ⟨(hα_spec p.1 p.2 (hBand_sub p.1 p.2 hp.1 hp.2).1
            (hBand_sub p.1 p.2 hp.1 hp.2).2).1, trivial⟩)) heq
      have hcomp : ContinuousOn (fun p : ℝ × ℝ => L22 (x0 p.1 p.2) p.1) Band :=
        hL22_cont.comp (hx0_cont.prodMk continuousOn_fst)
          (fun p hp => hBand_sub (x0 p.1 p.2) p.1 (hBand_inv p.1 p.2 hp).1 (hBand_inv p.1 p.2 hp).2)
      exact measurable_ite_of_continuousOn hBand_closed.measurableSet hcomp
    have hL22prevB_per : ∀ s t, s < t → t < s + 1 → L22prevB (s + 1) (t + 1) = L22prevB s t := by
      intro s t h1 h2
      by_cases hst : (s, t) ∈ Band
      · have hst1 : (s + 1, t + 1) ∈ Band := (hBand_per s t).mpr hst
        simp only [L22prevB, if_pos hst, if_pos hst1]
        have hinv := hBand_inv s t hst
        have hsub_inv := hBand_sub (x0 s t) s hinv.1 hinv.2
        rw [hx0_per s t h1 h2, hL22_per _ _ hsub_inv.1 hsub_inv.2]
      · have hst1 : (s + 1, t + 1) ∉ Band := fun hc => hst ((hBand_per s t).mp hc)
        simp only [L22prevB, if_neg hst, if_neg hst1]
    -- Apply hShiftInv to rminus and to L22prevB!
    have hShift_rminus :
        ∫ s in (0:ℝ)..1, ∫ t in (F a s)..(F b s), rminus s t * L12 s t =
        ∫ s in (0:ℝ)..1, ∫ t in (F a s)..(F b s), rminus t (x2 s t) * L12 s t :=
      hShiftInv a b ha hab hb rminus hrminus_meas hrminus_per
        ⟨2 * C, fun s t h1 h2 => by
          have hbnd := hr_bounds s t ⟨h1, h2⟩
          rw [abs_of_nonneg hbnd.2.2.1]; exact hbnd.2.2.2⟩
    have hShift_L22prev :
        ∫ s in (0:ℝ)..1, ∫ t in (F a s)..(F b s), L22prevB s t * L12 s t =
        ∫ s in (0:ℝ)..1, ∫ t in (F a s)..(F b s), L22prevB t (x2 s t) * L12 s t :=
      hShiftInv a b ha hab hb L22prevB hL22prevB_meas hL22prevB_per
        ⟨C, fun s t h1 h2 => by
          have hmem : (s, t) ∈ Band := ⟨h1, h2⟩
          rw [show L22prevB s t = L22 (x0 s t) s from if_pos hmem]
          have hinv := hBand_inv s t hmem
          have hsub_inv := hBand_sub (x0 s t) s hinv.1 hinv.2
          exact (hC _ _ hsub_inv.1 hsub_inv.2).2.1⟩
    -- Notice L22prevB t (x2 s t) = L22B s t on Band!
    have hL22prev_shift_eq :
        ∫ s in (0:ℝ)..1, ∫ t in (F a s)..(F b s), L22prevB t (x2 s t) * L12 s t =
        ∫ s in (0:ℝ)..1, ∫ t in (F a s)..(F b s), L22B s t * L12 s t := by
      apply intervalIntegral.integral_congr
      intro s _
      apply intervalIntegral.integral_congr
      intro t ht
      have hle : F a s ≤ F b s := (hF_mono_α s ha_mem hb_mem hab).le
      rw [uIcc_of_le hle] at ht
      have hst : (s, t) ∈ Band := ht
      have hst' : (t, x2 s t) ∈ Band := hBand_shift s t hst
      have hsub := hBand_sub s t hst.1 hst.2
      have hsp := hα_spec s t hsub.1 hsub.2
      have hx0' : x0 t (x2 s t) = s := by
        have hx := hF_x0 (αOf s t) hsp.1 s
        rw [hsp.2] at hx
        have hx2 : F (αOf s t) t = x2 s t := by rw [← hsp.2, hF_x2 _ hsp.1 s, hsp.2]
        rw [hx2] at hx
        exact hx
      have h1 : L22prevB t (x2 s t) = L22 s t := by
        dsimp only [L22prevB]; rw [if_pos hst', hx0']
      have h2 : L22B s t = L22 s t := by dsimp only [L22B]; rw [if_pos hst]
      dsimp only
      rw [h1, h2]
    -- Integrability of all pieces
    have hI_rp := hBand_int rplus hrplus_meas ⟨2 * C, fun s t hst => by
      rw [abs_of_nonneg (hr_bounds s t hst).1]; exact (hr_bounds s t hst).2.1⟩
    have hI_rm := hBand_int rminus hrminus_meas ⟨2 * C, fun s t hst => by
      rw [abs_of_nonneg (hr_bounds s t hst).2.2.1]; exact (hr_bounds s t hst).2.2.2⟩
    have hI_L11 := hBand_int L11B hL11B_meas ⟨C, fun s t hst => by
      rw [show L11B s t = L11 s t from if_pos hst]
      exact (hC _ _ (hBand_sub s t hst.1 hst.2).1 (hBand_sub s t hst.1 hst.2).2).1⟩
    have hI_L22 := hBand_int L22B hL22B_meas ⟨C, fun s t hst => by
      rw [show L22B s t = L22 s t from if_pos hst]
      exact (hC _ _ (hBand_sub s t hst.1 hst.2).1 (hBand_sub s t hst.1 hst.2).2).2.1⟩
    have hI_L12 := hBand_int L12B hL12B_meas ⟨C, fun s t hst => by
      rw [show L12B s t = L12 s t from if_pos hst]
      exact (hC _ _ (hBand_sub s t hst.1 hst.2).1 (hBand_sub s t hst.1 hst.2).2).2.2⟩
    have hI_L22p := hBand_int L22prevB hL22prevB_meas ⟨C, fun s t hst => by
      rw [show L22prevB s t = L22 (x0 s t) s from if_pos hst]
      have hinv := hBand_inv s t hst
      exact (hC _ _ (hBand_sub _ _ hinv.1 hinv.2).1 (hBand_sub _ _ hinv.1 hinv.2).2).2.1⟩
    -- Shifted rminus integrability
    let rminusS : ℝ → ℝ → ℝ := fun s t => if (s, t) ∈ Band then rminus t (x2 s t) else 0
    have hrmS_meas : Measurable (Function.uncurry rminusS) := by
      have hx2_cont : ContinuousOn (fun p : ℝ × ℝ => x2 p.1 p.2) Band := by
        have heq : EqOn (fun p : ℝ × ℝ => x2 p.1 p.2) (fun p : ℝ × ℝ => F (αOf p.1 p.2) p.2) Band :=
          fun p hp => by
            have hsub := hBand_sub p.1 p.2 hp.1 hp.2
            have hsp := hα_spec p.1 p.2 hsub.1 hsub.2
            have hx2 : x2 p.1 p.2 = F (αOf p.1 p.2) p.2 := by
              have h1 := hF_x2 (αOf p.1 p.2) hsp.1 p.1
              rw [hsp.2] at h1; exact h1
            exact hx2
        exact ContinuousOn.congr (hF_cont.comp
          ((hα_cont.mono (fun p hp => hBand_sub p.1 p.2 hp.1 hp.2)).prodMk continuousOn_snd)
          (fun p hp => ⟨(hα_spec p.1 p.2 (hBand_sub p.1 p.2 hp.1 hp.2).1
            (hBand_sub p.1 p.2 hp.1 hp.2).2).1, trivial⟩)) heq
      have hshift_meas : Measurable (fun p : ℝ × ℝ => if p ∈ Band then (p.2, x2 p.1 p.2) else (0, 0)) :=
        measurable_ite_of_continuousOn hBand_closed.measurableSet (continuousOn_snd.prodMk hx2_cont)
      have hcomp_meas : Measurable (fun p : ℝ × ℝ =>
          Function.uncurry rminus (if p ∈ Band then (p.2, x2 p.1 p.2) else (0, 0))) :=
        hrminus_meas.comp hshift_meas
      have heq : Function.uncurry rminusS = fun p : ℝ × ℝ =>
          if p ∈ Band then Function.uncurry rminus (if p ∈ Band then (p.2, x2 p.1 p.2) else (0, 0)) else 0 := by
        funext p; by_cases hp : p ∈ Band
        · simp [rminusS, hp, Function.uncurry]
        · simp [rminusS, hp, Function.uncurry]
      rw [heq]
      exact Measurable.ite hBand_closed.measurableSet hcomp_meas measurable_const
    have hI_rmS := hBand_int rminusS hrmS_meas ⟨2 * C, fun s t hst => by
      rw [show rminusS s t = rminus t (x2 s t) from if_pos hst]
      have hbnd := hr_bounds t (x2 s t) (hBand_shift s t hst)
      rw [abs_of_nonneg hbnd.2.2.1]; exact hbnd.2.2.2⟩
    -- Now combine the integrals!
    have hEq_sum :
        (∫ s in (0:ℝ)..1, ∫ t in (F a s)..(F b s), rplus s t * L12 s t) +
        (∫ s in (0:ℝ)..1, ∫ t in (F a s)..(F b s), rminus s t * L12 s t) =
        -(∫ s in (0:ℝ)..1, ∫ t in (F a s)..(F b s), L11B s t * L12 s t) -
        (∫ s in (0:ℝ)..1, ∫ t in (F a s)..(F b s), L22prevB s t * L12 s t) := by
      have hL11_neg : IntervalIntegrable (fun s => -(∫ t in (F a s)..(F b s), L11B s t * L12 s t)) volume 0 1 :=
        hI_L11.2.neg
      rw [← intervalIntegral.integral_add hI_rp.2 hI_rm.2,
        ← intervalIntegral.integral_neg, ← intervalIntegral.integral_sub hL11_neg hI_L22p.2]
      apply intervalIntegral.integral_congr
      intro s _
      dsimp only
      have hL11_neg_s : IntervalIntegrable (fun t => -(L11B s t * L12 s t)) volume (F a s) (F b s) :=
        (hI_L11.1 s).neg
      rw [← intervalIntegral.integral_add (hI_rp.1 s) (hI_rm.1 s),
        ← intervalIntegral.integral_neg, ← intervalIntegral.integral_sub hL11_neg_s (hI_L22p.1 s)]
      apply intervalIntegral.integral_congr
      intro t ht
      have hle : F a s ≤ F b s := (hF_mono_α s ha_mem hb_mem hab).le
      rw [uIcc_of_le hle] at ht
      have hst : (s, t) ∈ Band := ht
      dsimp only
      rw [show L11B s t = L11 s t from if_pos hst,
        show L22prevB s t = L22 (x0 s t) s from if_pos hst]
      have h1 := hr_sum s t hst
      calc rplus s t * L12 s t + rminus s t * L12 s t
          = (rplus s t + rminus s t) * L12 s t := by ring
        _ = (-L11 s t - L22 (x0 s t) s) * L12 s t := by rw [h1]
        _ = -(L11 s t * L12 s t) - L22 (x0 s t) s * L12 s t := by ring
    have hIneq_amgm :
        2 * (∫ s in (0:ℝ)..1, ∫ t in (F a s)..(F b s), L12B s t * L12 s t) ≤
        (∫ s in (0:ℝ)..1, ∫ t in (F a s)..(F b s), rplus s t * L12 s t) +
        (∫ s in (0:ℝ)..1, ∫ t in (F a s)..(F b s), rminusS s t * L12 s t) := by
      rw [← intervalIntegral.integral_const_mul, ← intervalIntegral.integral_add hI_rp.2 hI_rmS.2]
      apply intervalIntegral.integral_mono_on (by norm_num : (0:ℝ) ≤ 1)
        (hI_L12.2.const_mul 2) (hI_rp.2.add hI_rmS.2)
      intro s _
      rw [← intervalIntegral.integral_const_mul, ← intervalIntegral.integral_add (hI_rp.1 s) (hI_rmS.1 s)]
      have hle : F a s ≤ F b s := (hF_mono_α s ha_mem hb_mem hab).le
      apply intervalIntegral.integral_mono_on hle
        ((hI_L12.1 s).const_mul 2) ((hI_rp.1 s).add (hI_rmS.1 s))
      intro t ht
      have hst : (s, t) ∈ Band := ht
      rw [show L12B s t = L12 s t from if_pos hst,
        show rminusS s t = rminus t (x2 s t) from if_pos hst]
      have hsub := hBand_sub s t hst.1 hst.2
      have hnn := hL12_nonneg s t hsub.1 hsub.2
      have ham := hr_amgm s t hst
      nlinarith
    have hrmS_eq :
        (∫ s in (0:ℝ)..1, ∫ t in (F a s)..(F b s), rminusS s t * L12 s t) =
        (∫ s in (0:ℝ)..1, ∫ t in (F a s)..(F b s), rminus t (x2 s t) * L12 s t) := by
      apply intervalIntegral.integral_congr; intro s _
      apply intervalIntegral.integral_congr; intro t ht
      have hle : F a s ≤ F b s := (hF_mono_α s ha_mem hb_mem hab).le
      rw [uIcc_of_le hle] at ht
      have hst : (s, t) ∈ Band := ht
      dsimp only [rminusS]; rw [if_pos hst]
    have hComb :
        (∫ s in (0:ℝ)..1, ∫ t in (F a s)..(F b s), L11B s t * L12 s t) +
        (∫ s in (0:ℝ)..1, ∫ t in (F a s)..(F b s), L22B s t * L12 s t) +
        2 * (∫ s in (0:ℝ)..1, ∫ t in (F a s)..(F b s), L12B s t * L12 s t) ≤ 0 := by
      linarith [hEq_sum, hIneq_amgm, hrmS_eq, hShift_rminus, hShift_L22prev, hL22prev_shift_eq]
    have hMerge :
        (∫ s in (0:ℝ)..1, ∫ t in (F a s)..(F b s), L11B s t * L12 s t) +
        (∫ s in (0:ℝ)..1, ∫ t in (F a s)..(F b s), L22B s t * L12 s t) +
        2 * (∫ s in (0:ℝ)..1, ∫ t in (F a s)..(F b s), L12B s t * L12 s t) =
        ∫ s in (0:ℝ)..1, ∫ t in (F a s)..(F b s),
          (L11 s t + L22 s t + 2 * L12 s t) * L12 s t := by
      rw [← intervalIntegral.integral_const_mul,
        ← intervalIntegral.integral_add hI_L11.2 hI_L22.2,
        ← intervalIntegral.integral_add (hI_L11.2.add hI_L22.2) (hI_L12.2.const_mul 2)]
      apply intervalIntegral.integral_congr; intro s _
      dsimp only
      rw [← intervalIntegral.integral_const_mul,
        ← intervalIntegral.integral_add (hI_L11.1 s) (hI_L22.1 s),
        ← intervalIntegral.integral_add ((hI_L11.1 s).add (hI_L22.1 s)) ((hI_L12.1 s).const_mul 2)]
      apply intervalIntegral.integral_congr; intro t ht
      have hle : F a s ≤ F b s := (hF_mono_α s ha_mem hb_mem hab).le
      rw [uIcc_of_le hle] at ht
      have hst : (s, t) ∈ Band := ht
      dsimp only
      rw [show L11B s t = L11 s t from if_pos hst,
        show L22B s t = L22 s t from if_pos hst,
        show L12B s t = L12 s t from if_pos hst]
      ring
    linarith
  -- 3. Exhaustion as a → 0⁺ and b → 1⁻!
  let G : ℝ → ℝ → ℝ := fun s t => (L11 s t + L22 s t + 2 * L12 s t) * L12 s t
  have hG_bd : ∀ s t, s < t → t < s + 1 → |G s t| ≤ 4 * C ^ 2 := by
    intro s t h1 h2
    have hc := hC s t h1 h2
    dsimp [G]
    rw [abs_mul]
    have h1' : |L11 s t + L22 s t + 2 * L12 s t| ≤ 4 * C := by
      calc |L11 s t + L22 s t + 2 * L12 s t|
          ≤ |L11 s t + L22 s t| + |2 * L12 s t| := abs_add_le _ _
        _ ≤ |L11 s t| + |L22 s t| + 2 * |L12 s t| := by
            rw [abs_mul, abs_of_pos (by norm_num : (0:ℝ) < 2)]
            linarith [abs_add_le (L11 s t) (L22 s t)]
        _ ≤ C + C + 2 * C := by linarith [hc.1, hc.2.1, hc.2.2]
        _ = 4 * C := by ring
    nlinarith [hc.2.2, abs_nonneg (L12 s t)]
  have hG_cont : ContinuousOn (Function.uncurry G) StripSet :=
    ((hL11_cont.add hL22_cont).add (continuousOn_const.mul hL12_cont)).mul hL12_cont
  have hG_int_t : ∀ s : ℝ, IntervalIntegrable (fun t => G s t) volume s (s + 1) := by
    intro s
    rw [intervalIntegrable_iff_integrableOn_Ioo_of_le (by linarith : s ≤ s + 1)]
    have hc_t : ContinuousOn (fun t => G s t) (Ioo s (s + 1)) :=
      hG_cont.comp (continuousOn_const.prodMk continuousOn_id) (fun t ht => ht)
    refine IntegrableOn.of_bound measure_Ioo_lt_top
      (hc_t.aestronglyMeasurable measurableSet_Ioo) (4 * C ^ 2) ?_
    filter_upwards [ae_restrict_mem measurableSet_Ioo] with t ht
    rw [Real.norm_eq_abs]; exact hG_bd s t ht.1 ht.2
  apply le_of_forall_pos_le_add
  intro ε hε
  have hex_a : ∀ η > 0, ∃ a ∈ Ioo (0:ℝ) 1, ∀ s ∈ Icc (0:ℝ) 1, F a s - s < η := by
    intro η hη
    have hpt : ∀ s ∈ Icc (0:ℝ) 1, ∃ a ∈ Ioo (0:ℝ) 1, F a s - s < η := by
      intro s _
      set t₀ := s + min (η / 2) (1 / 2)
      have ht₀1 : s < t₀ := by linarith [lt_min (half_pos hη) (by norm_num : (0:ℝ) < 1 / 2)]
      have ht₀2 : t₀ < s + 1 := by linarith [min_le_right (η / 2) (1 / 2 : ℝ)]
      obtain ⟨a, ha, _⟩ := hF_bij s t₀ ht₀1 ht₀2
      refine ⟨a, ha.1, ?_⟩
      rw [ha.2]; linarith [min_le_left (η / 2) (1 / 2 : ℝ)]
    have hcov : Icc (0:ℝ) 1 ⊆ ⋃ a ∈ Ioo (0:ℝ) 1, {s : ℝ | F a s - s < η} := fun s hs => by
      obtain ⟨a, ha, hfa⟩ := hpt s hs
      exact mem_iUnion₂.mpr ⟨a, ha, hfa⟩
    obtain ⟨S, hS_sub, hS_fin, hS_cov⟩ := isCompact_Icc.elim_finite_subcover_image
      (fun a ha => isOpen_lt ((hF_cont_x a ha).sub continuous_id) continuous_const) hcov
    let Sf : Finset ℝ := hS_fin.toFinset
    have hSf_ne : Sf.Nonempty := by
      have h0 : (0 : ℝ) ∈ Icc (0:ℝ) 1 := ⟨le_rfl, by norm_num⟩
      obtain ⟨a', ha'S, _⟩ := mem_iUnion₂.mp (hS_cov h0)
      exact ⟨a', hS_fin.mem_toFinset.mpr ha'S⟩
    set a_min := Sf.min' hSf_ne
    have ha_mem : a_min ∈ Ioo (0:ℝ) 1 := hS_sub (hS_fin.mem_toFinset.mp (Finset.min'_mem Sf hSf_ne))
    refine ⟨a_min, ha_mem, fun s hs => ?_⟩
    obtain ⟨a', ha'S, hfa'⟩ := mem_iUnion₂.mp (hS_cov hs)
    have ha_le : a_min ≤ a' := Finset.min'_le Sf a' (hS_fin.mem_toFinset.mpr ha'S)
    have hF_le : F a_min s ≤ F a' s := by
      rcases eq_or_lt_of_le ha_le with heq | hlt
      · rw [heq]
      · exact (hF_mono_α s ha_mem (hS_sub ha'S) hlt).le
    have hfa'' : F a' s - s < η := hfa'
    linarith
  have hex_b : ∀ η > 0, ∃ b ∈ Ioo (0:ℝ) 1, ∀ s ∈ Icc (0:ℝ) 1, s + 1 - F b s < η := by
    intro η hη
    have hpt : ∀ s ∈ Icc (0:ℝ) 1, ∃ b ∈ Ioo (0:ℝ) 1, s + 1 - F b s < η := by
      intro s _
      set t₀ := s + 1 - min (η / 2) (1 / 2)
      have ht₀1 : s < t₀ := by linarith [min_le_right (η / 2) (1 / 2 : ℝ)]
      have ht₀2 : t₀ < s + 1 := by linarith [lt_min (half_pos hη) (by norm_num : (0:ℝ) < 1 / 2)]
      obtain ⟨b, hb, _⟩ := hF_bij s t₀ ht₀1 ht₀2
      refine ⟨b, hb.1, ?_⟩
      rw [hb.2]; linarith [min_le_left (η / 2) (1 / 2 : ℝ)]
    have hcov : Icc (0:ℝ) 1 ⊆ ⋃ b ∈ Ioo (0:ℝ) 1, {s : ℝ | s + 1 - F b s < η} := fun s hs => by
      obtain ⟨b, hb, hfb⟩ := hpt s hs
      exact mem_iUnion₂.mpr ⟨b, hb, hfb⟩
    obtain ⟨S, hS_sub, hS_fin, hS_cov⟩ := isCompact_Icc.elim_finite_subcover_image
      (fun b hb => isOpen_lt ((continuous_id.add continuous_const).sub (hF_cont_x b hb)) continuous_const) hcov
    let Sf : Finset ℝ := hS_fin.toFinset
    have hSf_ne : Sf.Nonempty := by
      have h0 : (0 : ℝ) ∈ Icc (0:ℝ) 1 := ⟨le_rfl, by norm_num⟩
      obtain ⟨b', hb'S, _⟩ := mem_iUnion₂.mp (hS_cov h0)
      exact ⟨b', hS_fin.mem_toFinset.mpr hb'S⟩
    set b_max := Sf.max' hSf_ne
    have hb_mem : b_max ∈ Ioo (0:ℝ) 1 := hS_sub (hS_fin.mem_toFinset.mp (Finset.max'_mem Sf hSf_ne))
    refine ⟨b_max, hb_mem, fun s hs => ?_⟩
    obtain ⟨b', hb'S, hfb'⟩ := mem_iUnion₂.mp (hS_cov hs)
    have hb_ge : b' ≤ b_max := Finset.le_max' Sf b' (hS_fin.mem_toFinset.mpr hb'S)
    have hF_ge : F b' s ≤ F b_max s := by
      rcases eq_or_lt_of_le hb_ge with heq | hlt
      · rw [heq]
      · exact (hF_mono_α s (hS_sub hb'S) hb_mem hlt).le
    have hfb'' : s + 1 - F b' s < η := hfb'
    linarith
  set η := min (ε / (8 * C ^ 2)) (1 / 4)
  have hη_pos : 0 < η := lt_min (by positivity) (by norm_num)
  obtain ⟨a₀, ha₀_mem, ha₀_small⟩ := hex_a η hη_pos
  obtain ⟨b₀, hb₀_mem, hb₀_small⟩ := hex_b η hη_pos
  set a := min a₀ (b₀ / 2)
  set b := b₀
  have ha_mem : a ∈ Ioo (0:ℝ) 1 := ⟨lt_min ha₀_mem.1 (half_pos hb₀_mem.1),
    lt_of_le_of_lt (min_le_left _ _) ha₀_mem.2⟩
  have hab : a < b := lt_of_le_of_lt (min_le_right _ _) (half_lt_self hb₀_mem.1)
  have ha_small : ∀ s ∈ Icc (0:ℝ) 1, F a s - s < η := fun s hs => by
    have hle : F a s ≤ F a₀ s := by
      have ha_le : a ≤ a₀ := min_le_left a₀ (b₀ / 2)
      rcases eq_or_lt_of_le ha_le with heq | hlt
      · rw [heq]
      · exact (hF_mono_α s ha_mem ha₀_mem hlt).le
    linarith [ha₀_small s hs]
  have hBand_le : ∫ s in (0:ℝ)..1, ∫ t in (F a s)..(F b s), G s t ≤ 0 :=
    hBand_ineq a b ha_mem.1 hab hb₀_mem.2
  have hOuter_full : IntervalIntegrable (fun s => ∫ t in s..(s + 1), G s t) volume 0 1 := by
    rw [intervalIntegrable_iff_integrableOn_Icc_of_le (by norm_num : (0:ℝ) ≤ 1)]
    have hmeas_2d : Measurable (fun p : ℝ × ℝ => if p ∈ StripSet then G p.1 p.2 else 0) :=
      measurable_ite_of_continuousOn hStrip_open.measurableSet hG_cont
    have hint_2d : Integrable (fun p : ℝ × ℝ => if p ∈ StripSet then G p.1 p.2 else 0)
        ((volume.restrict (Icc (0:ℝ) 1)).prod (volume.restrict (Icc (0:ℝ) 2))) := by
      rw [Measure.prod_restrict]
      refine IntegrableOn.of_bound ?_ hmeas_2d.aestronglyMeasurable (4 * C ^ 2) ?_
      · rw [Measure.prod_prod]
        exact ENNReal.mul_lt_top measure_Icc_lt_top measure_Icc_lt_top
      · filter_upwards [ae_restrict_mem (measurableSet_Icc.prod measurableSet_Icc)] with p _
        by_cases hp : p ∈ StripSet
        · change ‖if p ∈ StripSet then G p.1 p.2 else 0‖ ≤ 4 * C ^ 2
          rw [if_pos hp, Real.norm_eq_abs]; exact hG_bd p.1 p.2 hp.1 hp.2
        · change ‖if p ∈ StripSet then G p.1 p.2 else 0‖ ≤ 4 * C ^ 2
          rw [if_neg hp, norm_zero]; positivity
    refine IntegrableOn.congr_fun hint_2d.integral_prod_left ?_ measurableSet_Icc
    intro s hs
    dsimp only; symm
    rw [intervalIntegral.integral_of_le (by linarith : s ≤ s + 1),
      ← setIntegral_congr_set Ioo_ae_eq_Ioc]
    have hsub_ioo : Ioo s (s + 1) ⊆ Icc (0:ℝ) 2 := fun t ht =>
      ⟨le_trans hs.1 ht.1.le, by linarith [ht.2, hs.2]⟩
    have h1 : ∫ t in Ioo s (s + 1), G s t =
        ∫ t in Icc (0:ℝ) 2, (Ioo s (s + 1)).indicator (fun t => G s t) t := by
      rw [setIntegral_indicator measurableSet_Ioo, inter_eq_right.mpr hsub_ioo]
    rw [h1]
    apply setIntegral_congr_fun measurableSet_Icc
    intro t _
    dsimp only
    by_cases ht : t ∈ Ioo s (s + 1)
    · have htS : (s, t) ∈ StripSet := ht
      rw [Set.indicator_of_mem ht, if_pos htS]
    · have htS : (s, t) ∉ StripSet := ht
      rw [Set.indicator_of_notMem ht, if_neg htS]
  have hOuter_band : IntervalIntegrable (fun s => ∫ t in (F a s)..(F b s), G s t) volume 0 1 := by
    rw [intervalIntegrable_iff_integrableOn_Icc_of_le (by norm_num : (0:ℝ) ≤ 1)]
    let BandAB : Set (ℝ × ℝ) := {p : ℝ × ℝ | F a p.1 ≤ p.2 ∧ p.2 ≤ F b p.1}
    have hAB_closed : IsClosed BandAB :=
      (isClosed_le ((hF_cont_x a ha_mem).comp continuous_fst) continuous_snd).inter
        (isClosed_le continuous_snd ((hF_cont_x b hb₀_mem).comp continuous_fst))
    have hAB_sub : BandAB ⊆ StripSet := fun p hp =>
      ⟨lt_of_lt_of_le (hF_strip a ha_mem p.1).1 hp.1, lt_of_le_of_lt hp.2 (hF_strip b hb₀_mem p.1).2⟩
    have hmeas_2d : Measurable (fun p : ℝ × ℝ => if p ∈ BandAB then G p.1 p.2 else 0) :=
      measurable_ite_of_continuousOn hAB_closed.measurableSet (hG_cont.mono hAB_sub)
    have hint_2d : Integrable (fun p : ℝ × ℝ => if p ∈ BandAB then G p.1 p.2 else 0)
        ((volume.restrict (Icc (0:ℝ) 1)).prod (volume.restrict (Icc (0:ℝ) 2))) := by
      rw [Measure.prod_restrict]
      refine IntegrableOn.of_bound ?_ hmeas_2d.aestronglyMeasurable (4 * C ^ 2) ?_
      · rw [Measure.prod_prod]
        exact ENNReal.mul_lt_top measure_Icc_lt_top measure_Icc_lt_top
      · filter_upwards [ae_restrict_mem (measurableSet_Icc.prod measurableSet_Icc)] with p _
        by_cases hp : p ∈ BandAB
        · rw [if_pos hp, Real.norm_eq_abs]; exact hG_bd p.1 p.2 (hAB_sub hp).1 (hAB_sub hp).2
        · rw [if_neg hp, norm_zero]; positivity
    refine IntegrableOn.congr_fun hint_2d.integral_prod_left ?_ measurableSet_Icc
    intro s hs
    dsimp only; symm
    have hle : F a s ≤ F b s := (hF_mono_α s ha_mem hb₀_mem hab).le
    rw [intervalIntegral.integral_of_le hle, setIntegral_congr_set Ioc_ae_eq_Icc]
    have hsub_icc : Icc (F a s) (F b s) ⊆ Icc (0:ℝ) 2 := fun t ht =>
      ⟨le_trans (le_trans hs.1 (hF_strip a ha_mem s).1.le) ht.1,
        by linarith [ht.2, (hF_strip b hb₀_mem s).2, hs.2]⟩
    have h1 : ∫ t in Icc (F a s) (F b s), G s t =
        ∫ t in Icc (0:ℝ) 2, (Icc (F a s) (F b s)).indicator (fun t => G s t) t := by
      rw [setIntegral_indicator measurableSet_Icc, inter_eq_right.mpr hsub_icc]
    rw [h1]
    apply setIntegral_congr_fun measurableSet_Icc
    intro t _
    dsimp only
    by_cases ht : t ∈ Icc (F a s) (F b s)
    · have htB : (s, t) ∈ BandAB := ht
      rw [Set.indicator_of_mem ht, if_pos htB]
    · have htB : (s, t) ∉ BandAB := ht
      rw [Set.indicator_of_notMem ht, if_neg htB]
  have hDiff_pt : ∀ s ∈ Icc (0:ℝ) 1,
      (∫ t in s..(s + 1), G s t) - (∫ t in (F a s)..(F b s), G s t) ≤ ε := by
    intro s hs
    have hs1 : s ≤ F a s := (hF_strip a ha_mem s).1.le
    have hs2 : F a s ≤ F b s := (hF_mono_α s ha_mem hb₀_mem hab).le
    have hs3 : F b s ≤ s + 1 := (hF_strip b hb₀_mem s).2.le
    have hi1 : IntervalIntegrable (G s) volume s (F a s) :=
      (hG_int_t s).mono_set (uIcc_subset_uIcc left_mem_uIcc (mem_uIcc_of_le hs1 (hs2.trans hs3)))
    have hi2 : IntervalIntegrable (G s) volume (F a s) (F b s) :=
      (hG_int_t s).mono_set (uIcc_subset_uIcc (mem_uIcc_of_le hs1 (hs2.trans hs3))
        (mem_uIcc_of_le (hs1.trans hs2) hs3))
    have hi3 : IntervalIntegrable (G s) volume (F b s) (s + 1) :=
      (hG_int_t s).mono_set (uIcc_subset_uIcc (mem_uIcc_of_le (hs1.trans hs2) hs3) right_mem_uIcc)
    have hsplit : (∫ t in s..(s + 1), G s t) =
        (∫ t in s..(F a s), G s t) + (∫ t in (F a s)..(F b s), G s t) +
        (∫ t in (F b s)..(s + 1), G s t) := by
      rw [intervalIntegral.integral_add_adjacent_intervals hi1 hi2,
        intervalIntegral.integral_add_adjacent_intervals (hi1.trans hi2) hi3]
    rw [hsplit]
    have hbd_lo : ∫ t in s..(F a s), G s t ≤ 4 * C ^ 2 * (F a s - s) := by
      have h1 : ∫ t in s..(F a s), G s t ≤ ∫ _ in s..(F a s), (4 * C ^ 2 : ℝ) := by
        rw [intervalIntegral.integral_of_le hs1, intervalIntegral.integral_of_le hs1,
          ← setIntegral_congr_set Ioo_ae_eq_Ioc, ← setIntegral_congr_set Ioo_ae_eq_Ioc]
        apply setIntegral_mono_on
          ((intervalIntegrable_iff_integrableOn_Ioo_of_le hs1).mp hi1)
          (integrableOn_const (hs := measure_Ioo_lt_top.ne)) measurableSet_Ioo
        intro t ht
        exact (le_abs_self _).trans (hG_bd s t ht.1 (lt_of_lt_of_le ht.2 (hs2.trans hs3)))
      rw [intervalIntegral.integral_const, smul_eq_mul] at h1
      linarith
    have hbd_hi : ∫ t in (F b s)..(s + 1), G s t ≤ 4 * C ^ 2 * (s + 1 - F b s) := by
      have h1 : ∫ t in (F b s)..(s + 1), G s t ≤ ∫ _ in (F b s)..(s + 1), (4 * C ^ 2 : ℝ) := by
        rw [intervalIntegral.integral_of_le hs3, intervalIntegral.integral_of_le hs3,
          ← setIntegral_congr_set Ioo_ae_eq_Ioc, ← setIntegral_congr_set Ioo_ae_eq_Ioc]
        apply setIntegral_mono_on
          ((intervalIntegrable_iff_integrableOn_Ioo_of_le hs3).mp hi3)
          (integrableOn_const (hs := measure_Ioo_lt_top.ne)) measurableSet_Ioo
        intro t ht
        exact (le_abs_self _).trans (hG_bd s t (lt_of_le_of_lt (hs1.trans hs2) ht.1) ht.2)
      rw [intervalIntegral.integral_const, smul_eq_mul] at h1
      linarith
    have hη_le : η ≤ ε / (8 * C ^ 2) := min_le_left _ _
    have h8 : 4 * C ^ 2 * η ≤ ε / 2 := by
      have hpos : (0 : ℝ) < 8 * C ^ 2 := by positivity
      have h1 : 8 * C ^ 2 * η ≤ ε := (le_div_iff₀' hpos).mp hη_le
      linarith
    have h1 := ha_small s hs
    have h2 := hb₀_small s hs
    nlinarith [sq_nonneg C]
  have hInt_diff : (∫ s in (0:ℝ)..1, ∫ t in s..(s + 1), G s t) -
      (∫ s in (0:ℝ)..1, ∫ t in (F a s)..(F b s), G s t) ≤ ε := by
    rw [← intervalIntegral.integral_sub hOuter_full hOuter_band]
    calc ∫ s in (0:ℝ)..1, ((∫ t in s..(s + 1), G s t) - (∫ t in (F a s)..(F b s), G s t))
        ≤ ∫ _ in (0:ℝ)..1, ε :=
          intervalIntegral.integral_mono_on (by norm_num) (hOuter_full.sub hOuter_band)
            intervalIntegrable_const hDiff_pt
      _ = ε := by simp
  linarith

end PC001597.BialyHopf

end BialyHopfSection

section BirkhoffSection
open Set Filter Topology MeasureTheory
open scoped Real Classical

namespace PC001597.Birkhoff

def StripSet : Set (ℝ × ℝ) := {p : ℝ × ℝ | p.1 < p.2 ∧ p.2 < p.1 + 1}

lemma isOpen_stripSet : IsOpen StripSet :=
  (isOpen_lt continuous_fst continuous_snd).inter
    (isOpen_lt continuous_snd (continuous_fst.add continuous_const))

/-! ### Part 1: Elementary Winding Number in `ℂ` via Explicit Continuous Angle Lift -/

lemma norm_exp_ofReal_mul_I_eq (θ : ℝ) : ‖Complex.exp ((θ : ℂ) * Complex.I)‖ = 1 :=
  Complex.norm_exp_ofReal_mul_I θ

lemma complex_eq_norm_mul_exp_arg (z : ℂ) :
    z = (‖z‖ : ℂ) * Complex.exp ((z.arg : ℂ) * Complex.I) :=
  (Complex.norm_mul_exp_arg_mul_I z).symm

/-- Every continuous nonvanishing curve `γ : ℝ → ℂ` on `[0, 1]` admits a continuous angle lift
`θ : ℝ → ℝ` with `γ t = ‖γ t‖ * exp (i θ t)` for all `t ∈ [0, 1]`. -/
lemma exists_continuous_angle_lift {γ : ℝ → ℂ} (hcont : ContinuousOn γ (Icc (0:ℝ) 1))
    (hne : ∀ t ∈ Icc (0:ℝ) 1, γ t ≠ 0) :
    ∃ θ : ℝ → ℝ, Continuous θ ∧
      ∀ t ∈ Icc (0:ℝ) 1, γ t = (‖γ t‖ : ℂ) * Complex.exp ((θ t : ℂ) * Complex.I) := by
  have hnorm_cont : ContinuousOn (fun t => ‖γ t‖) (Icc (0:ℝ) 1) := hcont.norm
  obtain ⟨t0, ht0_mem, ht0_min⟩ := isCompact_Icc.exists_isMinOn
    (nonempty_Icc.mpr (by norm_num : (0:ℝ) ≤ 1)) hnorm_cont
  obtain ⟨m, hm_pos, hm_le⟩ : ∃ m : ℝ, 0 < m ∧ ∀ t ∈ Icc (0:ℝ) 1, m ≤ ‖γ t‖ :=
    ⟨‖γ t0‖, norm_pos_iff.mpr (hne t0 ht0_mem), fun t ht => ht0_min ht⟩
  have huc : UniformContinuousOn γ (Icc (0:ℝ) 1) := isCompact_Icc.uniformContinuousOn_of_continuous hcont
  rw [Metric.uniformContinuousOn_iff] at huc
  obtain ⟨δ, hδ_pos, hδ⟩ := huc (m / 2) (half_pos hm_pos)
  obtain ⟨N, hN_gt⟩ := exists_nat_gt (1 / δ)
  have hN_pos : 0 < N := by
    by_contra h0; push Not at h0
    have hN0 : N = 0 := Nat.eq_zero_of_le_zero h0
    rw [hN0] at hN_gt; simp at hN_gt
    have : 0 < 1 / δ := div_pos one_pos hδ_pos
    linarith
  have hN_real_pos : (0 : ℝ) < (N : ℝ) := Nat.cast_pos.mpr hN_pos
  have hstep_lt : (1 : ℝ) / (N : ℝ) < δ := by
    rw [div_lt_iff₀ hN_real_pos]
    have h1 : 1 / δ * δ < (N : ℝ) * δ := mul_lt_mul_of_pos_right hN_gt hδ_pos
    rw [div_mul_cancel₀ _ hδ_pos.ne'] at h1
    linarith
  let clamp : ℕ → ℝ → ℝ := fun k t => min (max t ((k : ℝ) / N)) (((k + 1 : ℕ) : ℝ) / N)
  have hclamp_mem : ∀ k ∈ Finset.range N, ∀ t : ℝ, clamp k t ∈ Icc ((k : ℝ) / N) (((k + 1 : ℕ) : ℝ) / N) := by
    intro k _ t
    have hk_le : (k : ℝ) / N ≤ ((k + 1 : ℕ) : ℝ) / N :=
      div_le_div_of_nonneg_right (by exact_mod_cast Nat.le_succ k) hN_real_pos.le
    exact ⟨le_min (le_max_right _ _) hk_le, min_le_right _ _⟩
  have hclamp_Icc : ∀ k ∈ Finset.range N, ∀ t : ℝ, clamp k t ∈ Icc (0:ℝ) 1 := by
    intro k hk t
    have hkN : k < N := Finset.mem_range.mp hk
    have hmem := hclamp_mem k hk t
    refine ⟨le_trans (div_nonneg (Nat.cast_nonneg k) hN_real_pos.le) hmem.1, hmem.2.trans ?_⟩
    rw [div_le_one hN_real_pos]; exact_mod_cast hkN
  have hkn_Icc : ∀ k ≤ N, ((k : ℝ) / N) ∈ Icc (0:ℝ) 1 := fun k hk =>
    ⟨div_nonneg (Nat.cast_nonneg k) hN_real_pos.le, (div_le_one hN_real_pos).mpr (by exact_mod_cast hk)⟩
  have hratio_re_pos : ∀ k ∈ Finset.range N, ∀ t : ℝ,
      0 < (γ (clamp k t) / γ ((k : ℝ) / N)).re := by
    intro k hk t
    have hkN : k < N := Finset.mem_range.mp hk
    have hcm := hclamp_mem k hk t
    have hdist : dist (clamp k t) ((k : ℝ) / N) < δ := by
      rw [Real.dist_eq, abs_of_nonneg (sub_nonneg.mpr hcm.1)]
      have hsub : ((k + 1 : ℕ) : ℝ) / N - (k : ℝ) / N = 1 / N := by push_cast; ring
      linarith [hcm.2, hstep_lt]
    have hγ_dist := hδ (clamp k t) (hclamp_Icc k hk t) ((k : ℝ) / N) (hkn_Icc k hkN.le) hdist
    rw [dist_eq_norm] at hγ_dist
    have hkn_ne : γ ((k : ℝ) / N) ≠ 0 := hne _ (hkn_Icc k hkN.le)
    have hnorm_sub : ‖γ (clamp k t) / γ ((k : ℝ) / N) - 1‖ < 1 / 2 := by
      rw [div_sub_one hkn_ne, norm_div]
      have hge := hm_le _ (hkn_Icc k hkN.le)
      calc ‖γ (clamp k t) - γ ((k : ℝ) / N)‖ / ‖γ ((k : ℝ) / N)‖
          < (m / 2) / ‖γ ((k : ℝ) / N)‖ := div_lt_div_of_pos_right hγ_dist (norm_pos_iff.mpr hkn_ne)
        _ ≤ (m / 2) / m := div_le_div_of_nonneg_left (half_pos hm_pos).le hm_pos hge
        _ = 1 / 2 := by field_simp [hm_pos.ne']
    have hre_lt : |(γ (clamp k t) / γ ((k : ℝ) / N) - 1).re| < 1 / 2 :=
      (Complex.abs_re_le_norm _).trans_lt hnorm_sub
    rw [Complex.sub_re, Complex.one_re, abs_lt] at hre_lt
    linarith
  let θ : ℝ → ℝ := fun t =>
    (γ 0).arg + ∑ k ∈ Finset.range N, (γ (clamp k t) / γ ((k : ℝ) / N)).arg
  have hθ_cont : Continuous θ := by
    refine continuous_const.add (continuous_finsetSum _ fun k hk => ?_)
    rw [continuous_iff_continuousAt]; intro t
    have hclamp_cont : Continuous (clamp k) := (continuous_id.max continuous_const).min continuous_const
    have hγc : ContinuousAt (fun x => γ (clamp k x) / γ ((k : ℝ) / N)) t := by
      have h1 : ContinuousAt (fun x => γ (clamp k x)) t := by
        have hcomp : ContinuousOn (fun x => γ (clamp k x)) univ :=
          hcont.comp hclamp_cont.continuousOn (fun x _ => hclamp_Icc k hk x)
        exact hcomp.continuousAt univ_mem
      exact h1.div_const _
    have hslit : γ (clamp k t) / γ ((k : ℝ) / N) ∈ Complex.slitPlane :=
      Complex.mem_slitPlane_iff.mpr (Or.inl (hratio_re_pos k hk t))
    exact ContinuousAt.comp (g := Complex.arg) (f := fun x => γ (clamp k x) / γ ((k : ℝ) / N))
      (Complex.continuousAt_arg hslit) hγc
  refine ⟨θ, hθ_cont, fun t ht => ?_⟩
  -- Check by induction on j ≤ N that for t ∈ [0, j/N], the partial sum matches!
  -- Even simpler: prove exp (i * (θ 0 + ∑_{k < m} arg(γ(clamp k t) / γ(k/N)))) = ...
  have hstep_eq : ∀ m ≤ N,
      (‖γ (min t ((m : ℝ) / N))‖ : ℂ) *
        Complex.exp ((((γ 0).arg + ∑ k ∈ Finset.range m, (γ (clamp k t) / γ ((k : ℝ) / N)).arg : ℝ) : ℂ) * Complex.I) =
      γ (min t ((m : ℝ) / N)) := by
    intro m hm
    induction m with
    | zero =>
      simp only [Nat.cast_zero, zero_div, Finset.range_zero, Finset.sum_empty, add_zero]
      rw [min_eq_right ht.1]
      exact (complex_eq_norm_mul_exp_arg (γ 0)).symm
    | succ m ih =>
      have hm_lt : m < N := hm
      have ihm := ih hm_lt.le
      rw [Finset.sum_range_succ, ← add_assoc, Complex.ofReal_add, add_mul, Complex.exp_add]
      have hcm_eq : clamp m t = min t (((m + 1 : ℕ) : ℝ) / N) ∨
          (t ≤ (m : ℝ) / N ∧ clamp m t = (m : ℝ) / N) := by
        by_cases htm : t ≤ (m : ℝ) / N
        · right; refine ⟨htm, ?_⟩
          dsimp only [clamp]
          rw [max_eq_right htm, min_eq_left (div_le_div_of_nonneg_right (by exact_mod_cast Nat.le_succ m) hN_real_pos.le)]
        · left; push Not at htm
          dsimp only [clamp]; rw [max_eq_left htm.le]
      rcases hcm_eq with h1 | ⟨htm, h2⟩
      · have htm_ge : (m : ℝ) / N ≤ t := by
          by_contra hlt; push Not at hlt
          dsimp only [clamp] at h1
          have hle1 : (m : ℝ) / N ≤ ((m + 1 : ℕ) : ℝ) / N :=
            div_le_div_of_nonneg_right (by exact_mod_cast Nat.le_succ m) hN_real_pos.le
          rw [max_eq_right hlt.le, min_eq_left hle1, min_eq_left (hlt.le.trans hle1)] at h1
          linarith
        rw [min_eq_right htm_ge] at ihm
        have hne_m : γ ((m : ℝ) / N) ≠ 0 := hne _ (hkn_Icc m hm_lt.le)
        have hnorm_m_ne : (‖γ ((m : ℝ) / N)‖ : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr (norm_pos_iff.mpr hne_m).ne'
        have hexp_prev : Complex.exp ((((γ 0).arg + ∑ k ∈ Finset.range m,
            (γ (clamp k t) / γ ((k : ℝ) / N)).arg : ℝ) : ℂ) * Complex.I) =
            γ ((m : ℝ) / N) / (‖γ ((m : ℝ) / N)‖ : ℂ) := by
          rw [eq_div_iff hnorm_m_ne, mul_comm]; exact ihm
        rw [hexp_prev, h1]
        set z1 := γ (min t (((m + 1 : ℕ) : ℝ) / N))
        set z0 := γ ((m : ℝ) / N)
        have hz1_mem : min t (((m + 1 : ℕ) : ℝ) / N) ∈ Icc (0:ℝ) 1 := by
          refine ⟨le_min ht.1 (div_nonneg (Nat.cast_nonneg _) hN_real_pos.le), min_le_left _ _ |>.trans ht.2⟩
        have hz1_ne : z1 ≠ 0 := hne _ hz1_mem
        have hratio_eq := complex_eq_norm_mul_exp_arg (z1 / z0)
        rw [norm_div, Complex.ofReal_div] at hratio_eq
        have hexp_rat : Complex.exp (((z1 / z0).arg : ℂ) * Complex.I) =
            (z1 / z0) / ((‖z1‖ : ℂ) / (‖z0‖ : ℂ)) := by
          have hdn : (‖z1‖ : ℂ) / (‖z0‖ : ℂ) ≠ 0 :=
            div_ne_zero (Complex.ofReal_ne_zero.mpr (norm_pos_iff.mpr hz1_ne).ne') hnorm_m_ne
          rw [eq_div_iff hdn, mul_comm]; exact hratio_eq.symm
        rw [hexp_rat]
        have hz1n : (‖z1‖ : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr (norm_pos_iff.mpr hz1_ne).ne'
        field_simp [hnorm_m_ne, hz1n, hne_m]
      · have hle1 : (m : ℝ) / N ≤ ((m + 1 : ℕ) : ℝ) / N :=
          div_le_div_of_nonneg_right (by exact_mod_cast Nat.le_succ m) hN_real_pos.le
        have hne_m : γ ((m : ℝ) / N) ≠ 0 := hne _ (hkn_Icc m hm_lt.le)
        rw [h2, div_self hne_m, Complex.arg_one, Complex.ofReal_zero, zero_mul, Complex.exp_zero, mul_one,
          min_eq_left (htm.trans hle1)]
        rw [min_eq_left htm] at ihm
        exact ihm
  have hfinal := hstep_eq N le_rfl
  rw [div_self hN_real_pos.ne', min_eq_left ht.2] at hfinal
  exact hfinal.symm

/-- Any two continuous angle lifts of the same nonvanishing curve on `[0, 1]` differ by a constant
multiple of `2π`. -/
lemma angle_lift_sub_const {γ : ℝ → ℂ} {θ₁ θ₂ : ℝ → ℝ}
    (h1c : ContinuousOn θ₁ (Icc (0:ℝ) 1)) (h2c : ContinuousOn θ₂ (Icc (0:ℝ) 1))
    (hne : ∀ t ∈ Icc (0:ℝ) 1, γ t ≠ 0)
    (h1 : ∀ t ∈ Icc (0:ℝ) 1, γ t = (‖γ t‖ : ℂ) * Complex.exp ((θ₁ t : ℂ) * Complex.I))
    (h2 : ∀ t ∈ Icc (0:ℝ) 1, γ t = (‖γ t‖ : ℂ) * Complex.exp ((θ₂ t : ℂ) * Complex.I)) :
    θ₁ 1 - θ₁ 0 = θ₂ 1 - θ₂ 0 := by
  have hint : ∀ t ∈ Icc (0:ℝ) 1, ∃ k : ℤ, (θ₁ t - θ₂ t) / (2 * π) = (k : ℝ) := fun t ht => by
    have heq : (‖γ t‖ : ℂ) * Complex.exp ((θ₁ t : ℂ) * Complex.I) =
        (‖γ t‖ : ℂ) * Complex.exp ((θ₂ t : ℂ) * Complex.I) := (h1 t ht).symm.trans (h2 t ht)
    have hnorm_ne : (‖γ t‖ : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr (norm_pos_iff.mpr (hne t ht)).ne'
    have hexp : Complex.exp ((θ₁ t : ℂ) * Complex.I) = Complex.exp ((θ₂ t : ℂ) * Complex.I) :=
      mul_left_cancel₀ hnorm_ne heq
    have h1eq : Complex.exp (((θ₁ t - θ₂ t : ℝ) : ℂ) * Complex.I) = 1 := by
      rw [Complex.ofReal_sub, sub_mul, Complex.exp_sub, hexp, div_self (Complex.exp_ne_zero _)]
    obtain ⟨k, hk⟩ := Complex.exp_eq_one_iff.mp h1eq
    refine ⟨k, ?_⟩
    have him := congrArg Complex.im hk
    simp at him
    field_simp [Real.pi_pos.ne']; linarith
  let f : ℝ → ℝ := fun t => (θ₁ t - θ₂ t) / (2 * π)
  have hf_cont : ContinuousOn f (Icc (0:ℝ) 1) := (h1c.sub h2c).div_const _
  obtain ⟨k0, hk0⟩ := hint 0 (by norm_num)
  have hconst : ∀ t ∈ Icc (0:ℝ) 1, f t = f 0 := by
    intro t ht
    by_contra hne_f
    obtain ⟨kt, hkt⟩ := hint t ht
    have hdiff_ge : (1 : ℝ) ≤ |f t - f 0| := by
      dsimp only [f]; rw [hkt, hk0]
      have hkne : kt ≠ k0 := fun h => hne_f (by dsimp only [f]; rw [hkt, hk0, h])
      have h1 : (1 : ℤ) ≤ |kt - k0| := Int.one_le_abs (sub_ne_zero.mpr hkne)
      exact_mod_cast h1
    have hmid_val : ∃ y, y ∈ Ioo (min (f 0) (f t)) (max (f 0) (f t)) ∧ ∀ k : ℤ, y ≠ (k : ℝ) := by
      refine ⟨min (f 0) (f t) + 1 / 2, ?_, ?_⟩
      · constructor
        · linarith
        · rcases le_total (f 0) (f t) with hle | hle
          · rw [min_eq_left hle, max_eq_right hle]
            rw [abs_of_nonneg (sub_nonneg.mpr hle)] at hdiff_ge; linarith
          · rw [min_eq_right hle, max_eq_left hle]
            rw [abs_of_nonpos (sub_nonpos.mpr hle)] at hdiff_ge; linarith
      · intro k hk
        have hmin_int : ∃ m : ℤ, min (f 0) (f t) = (m : ℝ) := by
          rcases le_total (f 0) (f t) with hle | hle
          · rw [min_eq_left hle]; exact ⟨k0, hk0⟩
          · rw [min_eq_right hle]; exact ⟨kt, hkt⟩
        obtain ⟨m, hm⟩ := hmin_int
        rw [hm] at hk
        have h2 : (2 * m + 1 : ℤ) = (2 * k : ℤ) := by
          have : ((2 * m + 1 : ℤ) : ℝ) = ((2 * k : ℤ) : ℝ) := by push_cast; linarith
          exact_mod_cast this
        omega
    obtain ⟨y, hy_mem, hy_not_int⟩ := hmid_val
    have hsub_t : Icc (0:ℝ) t ⊆ Icc (0:ℝ) 1 := Icc_subset_Icc_right ht.2
    have hreach : ∃ s ∈ Icc (0:ℝ) t, f s = y := by
      rcases le_total (f 0) (f t) with hle | hle
      · rw [min_eq_left hle, max_eq_right hle] at hy_mem
        exact intermediate_value_Icc ht.1 (hf_cont.mono hsub_t) ⟨hy_mem.1.le, hy_mem.2.le⟩
      · rw [min_eq_right hle, max_eq_left hle] at hy_mem
        exact intermediate_value_Icc' ht.1 (hf_cont.mono hsub_t) ⟨hy_mem.1.le, hy_mem.2.le⟩
    obtain ⟨s, hs, hfs⟩ := hreach
    obtain ⟨ks, hks⟩ := hint s (hsub_t hs)
    exact hy_not_int ks (hfs.symm.trans hks)
  have h10 := hconst 1 (by norm_num)
  dsimp only [f] at h10
  have hpi : 2 * π ≠ 0 := by positivity
  have h2 := (div_left_inj' hpi).mp h10
  linarith

/-- Elementary winding number of a closed curve `γ : ℝ → ℂ` (with `γ 1 = γ 0`) around `w ∉ γ '' [0, 1]`. -/
noncomputable def wind (γ : ℝ → ℂ) (w : ℂ) : ℝ :=
  if h : ContinuousOn γ (Icc (0:ℝ) 1) ∧ ∀ t ∈ Icc (0:ℝ) 1, γ t ≠ w then
    let θ := (exists_continuous_angle_lift (h.1.sub continuousOn_const)
      (fun t ht => sub_ne_zero.mpr (h.2 t ht))).choose
    (θ 1 - θ 0) / (2 * π)
  else 0

lemma wind_eq_of_lift {γ : ℝ → ℂ} {w : ℂ} {θ : ℝ → ℝ}
    (hγ : ContinuousOn γ (Icc (0:ℝ) 1)) (hne : ∀ t ∈ Icc (0:ℝ) 1, γ t ≠ w)
    (hθc : ContinuousOn θ (Icc (0:ℝ) 1))
    (hθ : ∀ t ∈ Icc (0:ℝ) 1, γ t - w = (‖γ t - w‖ : ℂ) * Complex.exp ((θ t : ℂ) * Complex.I)) :
    wind γ w = (θ 1 - θ 0) / (2 * π) := by
  have hcond : ContinuousOn γ (Icc (0:ℝ) 1) ∧ ∀ t ∈ Icc (0:ℝ) 1, γ t ≠ w := ⟨hγ, hne⟩
  dsimp only [wind]; rw [dite_eq_left_of_eq_true (eq_true hcond)]
  have hspec := (exists_continuous_angle_lift (hcond.1.sub continuousOn_const)
    (fun t ht => sub_ne_zero.mpr (hcond.2 t ht))).choose_spec
  congr 1
  exact angle_lift_sub_const hspec.1.continuousOn hθc (fun t ht => sub_ne_zero.mpr (hne t ht)) hspec.2 hθ

/-- `wind γ` is locally constant on `(γ '' Icc 0 1)ᶜ` whenever `γ 1 = γ 0`. -/
lemma wind_locally_const {γ : ℝ → ℂ} (hγ : ContinuousOn γ (Icc (0:ℝ) 1)) (hclosed : γ 1 = γ 0)
    {w0 : ℂ} (hw0 : ∀ t ∈ Icc (0:ℝ) 1, γ t ≠ w0) :
    ∃ r > 0, ∀ w : ℂ, ‖w - w0‖ < r → (∀ t ∈ Icc (0:ℝ) 1, γ t ≠ w) ∧ wind γ w = wind γ w0 := by
  obtain ⟨t0, ht0_mem, ht0_min⟩ := isCompact_Icc.exists_isMinOn
    (nonempty_Icc.mpr (by norm_num : (0:ℝ) ≤ 1)) (hγ.sub continuousOn_const).norm
  obtain ⟨m, hm_pos, hm_le⟩ : ∃ m : ℝ, 0 < m ∧ ∀ t ∈ Icc (0:ℝ) 1, m ≤ ‖γ t - w0‖ :=
    ⟨‖γ t0 - w0‖, norm_pos_iff.mpr (sub_ne_zero.mpr (hw0 t0 ht0_mem)), fun t ht => ht0_min ht⟩
  obtain ⟨θ0, hθ0c, hθ0⟩ := exists_continuous_angle_lift (hγ.sub continuousOn_const)
    (fun t ht => sub_ne_zero.mpr (hw0 t ht))
  refine ⟨m / 2, half_pos hm_pos, fun w hw => ?_⟩
  have hw_ne : ∀ t ∈ Icc (0:ℝ) 1, γ t ≠ w := fun t ht heq => by
    have h1 := hm_le t ht
    rw [heq] at h1
    have : ‖w - w0‖ < m := lt_trans hw (half_lt_self hm_pos)
    linarith
  refine ⟨hw_ne, ?_⟩
  have hrat_re : ∀ t ∈ Icc (0:ℝ) 1, 0 < ((γ t - w) / (γ t - w0)).re := fun t ht => by
    have hne0 : γ t - w0 ≠ 0 := sub_ne_zero.mpr (hw0 t ht)
    have hsub : (γ t - w) / (γ t - w0) - 1 = -(w - w0) / (γ t - w0) := by
      field_simp [hne0]; ring
    have hn : ‖(γ t - w) / (γ t - w0) - 1‖ < 1 / 2 := by
      rw [hsub, norm_div, norm_neg]
      calc ‖w - w0‖ / ‖γ t - w0‖ < (m / 2) / ‖γ t - w0‖ := div_lt_div_of_pos_right hw (norm_pos_iff.mpr hne0)
        _ ≤ (m / 2) / m := div_le_div_of_nonneg_left (half_pos hm_pos).le hm_pos (hm_le t ht)
        _ = 1 / 2 := by field_simp [hm_pos.ne']
    have hre_lt : |((γ t - w) / (γ t - w0) - 1).re| < 1 / 2 :=
      (Complex.abs_re_le_norm _).trans_lt hn
    rw [Complex.sub_re, Complex.one_re, abs_lt] at hre_lt
    linarith
  let θ : ℝ → ℝ := fun t => θ0 t + ((γ t - w) / (γ t - w0)).arg
  have hθc : ContinuousOn θ (Icc (0:ℝ) 1) := by
    refine hθ0c.continuousOn.add (fun t ht => ?_)
    have hslit : (γ t - w) / (γ t - w0) ∈ Complex.slitPlane :=
      Complex.mem_slitPlane_iff.mpr (Or.inl (hrat_re t ht))
    have hc : ContinuousWithinAt (fun x => (γ x - w) / (γ x - w0)) (Icc (0:ℝ) 1) t :=
      ((hγ t ht).sub continuousWithinAt_const).div ((hγ t ht).sub continuousWithinAt_const)
        (sub_ne_zero.mpr (hw0 t ht))
    exact ContinuousAt.comp_continuousWithinAt (g := Complex.arg)
      (f := fun x => (γ x - w) / (γ x - w0)) (Complex.continuousAt_arg hslit) hc
  have hθ_eq : ∀ t ∈ Icc (0:ℝ) 1, γ t - w = (‖γ t - w‖ : ℂ) * Complex.exp ((θ t : ℂ) * Complex.I) := fun t ht => by
    dsimp only [θ]
    rw [Complex.ofReal_add, add_mul, Complex.exp_add]
    have h1 : γ t - w0 = (‖γ t - w0‖ : ℂ) * Complex.exp ((θ0 t : ℂ) * Complex.I) := hθ0 t ht
    have h2 := complex_eq_norm_mul_exp_arg ((γ t - w) / (γ t - w0))
    rw [norm_div, Complex.ofReal_div] at h2
    have hne0 : γ t - w0 ≠ 0 := sub_ne_zero.mpr (hw0 t ht)
    have hnorm0 : (‖γ t - w0‖ : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr (norm_pos_iff.mpr hne0).ne'
    calc γ t - w = ((γ t - w) / (γ t - w0)) * (γ t - w0) := (div_mul_cancel₀ _ hne0).symm
      _ = (((‖γ t - w‖ : ℂ) / (‖γ t - w0‖ : ℂ)) * Complex.exp ((((γ t - w) / (γ t - w0)).arg : ℂ) * Complex.I)) *
          ((‖γ t - w0‖ : ℂ) * Complex.exp ((θ0 t : ℂ) * Complex.I)) := congrArg₂ (· * ·) h2 h1
      _ = (‖γ t - w‖ : ℂ) * (Complex.exp ((θ0 t : ℂ) * Complex.I) *
          Complex.exp ((((γ t - w) / (γ t - w0)).arg : ℂ) * Complex.I)) := by field_simp [hnorm0]
  rw [wind_eq_of_lift hγ hw_ne hθc hθ_eq, wind_eq_of_lift hγ hw0 hθ0c.continuousOn hθ0]
  congr 1; dsimp only [θ]; rw [hclosed]; ring

/-- On any connected subset `S ⊆ (γ '' Icc 0 1)ᶜ`, `wind γ` is constant. -/
lemma wind_const_on_connected {γ : ℝ → ℂ} (hγ : ContinuousOn γ (Icc (0:ℝ) 1)) (hclosed : γ 1 = γ 0)
    {S : Set ℂ} (hS : IsConnected S) (hdisj : ∀ w ∈ S, ∀ t ∈ Icc (0:ℝ) 1, γ t ≠ w)
    {w1 w2 : ℂ} (h1 : w1 ∈ S) (h2 : w2 ∈ S) : wind γ w1 = wind γ w2 := by
  let U : Set ℂ := {w : ℂ | (∀ t ∈ Icc (0:ℝ) 1, γ t ≠ w) ∧ wind γ w = wind γ w1}
  let V : Set ℂ := {w : ℂ | (∀ t ∈ Icc (0:ℝ) 1, γ t ≠ w) ∧ wind γ w ≠ wind γ w1}
  have hU_open : IsOpen U := by
    rw [Metric.isOpen_iff]; rintro w ⟨hw_ne, hw_eq⟩
    obtain ⟨r, hr, hball⟩ := wind_locally_const hγ hclosed hw_ne
    refine ⟨r, hr, fun z hz => ?_⟩
    rw [Metric.mem_ball, dist_eq_norm] at hz
    have h := hball z hz
    exact ⟨h.1, h.2.trans hw_eq⟩
  have hV_open : IsOpen V := by
    rw [Metric.isOpen_iff]; rintro w ⟨hw_ne, hw_neq⟩
    obtain ⟨r, hr, hball⟩ := wind_locally_const hγ hclosed hw_ne
    refine ⟨r, hr, fun z hz => ?_⟩
    rw [Metric.mem_ball, dist_eq_norm] at hz
    have h := hball z hz
    exact ⟨h.1, fun heq => hw_neq (h.2.symm.trans heq)⟩
  have hsub : S ⊆ U ∪ V := fun w hw => by
    by_cases heq : wind γ w = wind γ w1
    · exact Or.inl ⟨hdisj w hw, heq⟩
    · exact Or.inr ⟨hdisj w hw, heq⟩
  have hdisj_UV : S ∩ (U ∩ V) = ∅ := by
    ext w; simp only [mem_inter_iff, mem_empty_iff_false, iff_false]
    rintro ⟨_, hU, hV⟩; exact hV.2 hU.2
  have hSU : (S ∩ U).Nonempty := ⟨w1, h1, hdisj w1 h1, rfl⟩
  have hSV_empty : ¬(S ∩ V).Nonempty := fun hSV => by
    have := hS.isPreconnected U V hU_open hV_open hsub hSU hSV
    rw [hdisj_UV] at this; exact this.ne_empty rfl
  by_contra hne
  exact hSV_empty ⟨w2, h2, hdisj w2 h2, Ne.symm hne⟩

/-- If `(γ t - w).re < 0` on `[0, 1]` and `γ 1 = γ 0`, then `wind γ w = 0`. -/
lemma wind_eq_zero_of_re_neg {γ : ℝ → ℂ} {w : ℂ}
    (hγ : ContinuousOn γ (Icc (0:ℝ) 1)) (hclosed : γ 1 = γ 0)
    (hre : ∀ t ∈ Icc (0:ℝ) 1, (γ t - w).re < 0) : wind γ w = 0 := by
  have hne : ∀ t ∈ Icc (0:ℝ) 1, γ t ≠ w := fun t ht heq => by
    have := hre t ht; rw [heq, sub_self, Complex.zero_re] at this; linarith
  let θ : ℝ → ℝ := fun t => (-(γ t - w)).arg + π
  have hθc : ContinuousOn θ (Icc (0:ℝ) 1) := by
    have h1 : ContinuousOn (fun t => (-(γ t - w)).arg) (Icc (0:ℝ) 1) := fun t ht => by
      have hslit : -(γ t - w) ∈ Complex.slitPlane :=
        Complex.mem_slitPlane_iff.mpr (Or.inl (by rw [Complex.neg_re]; linarith [hre t ht]))
      exact ContinuousAt.comp_continuousWithinAt (g := Complex.arg)
        (f := fun x => -(γ x - w)) (Complex.continuousAt_arg hslit)
        ((hγ t ht).sub continuousWithinAt_const).neg
    exact h1.add continuousOn_const
  have hθ_eq : ∀ t ∈ Icc (0:ℝ) 1, γ t - w = (‖γ t - w‖ : ℂ) * Complex.exp ((θ t : ℂ) * Complex.I) := fun t ht => by
    dsimp only [θ]
    rw [Complex.ofReal_add, add_mul, Complex.exp_add, Complex.exp_pi_mul_I]
    have h1 := complex_eq_norm_mul_exp_arg (-(γ t - w))
    rw [norm_neg] at h1
    calc γ t - w = -(-(γ t - w)) := (neg_neg _).symm
      _ = -((‖γ t - w‖ : ℂ) * Complex.exp (((-(γ t - w)).arg : ℂ) * Complex.I)) := by rw [← h1]
      _ = (‖γ t - w‖ : ℂ) * (Complex.exp (((-(γ t - w)).arg : ℂ) * Complex.I) * (-1)) := by ring
  rw [wind_eq_of_lift hγ hne hθc hθ_eq]
  dsimp only [θ]; rw [hclosed]; simp

/-- **Slit-Plane Loop Lemma**: if a continuous path `γ₁ : [0, 1] → ℂ` starts at `A` (in Q2: `A.re < 0, A.im > 0`),
ends at `B` (in Q1: `B.re > 0, B.im > 0`), and avoids the closed upper imaginary axis `{w | w.re = 0 ∧ 0 ≤ w.im}`,
then closing `z₀ + γ₁` by the straight horizontal-ish segment back from `z₀ + B` to `z₀ + A` gives a closed loop
with `wind L z₀ = 1`! -/
lemma wind_slit_plane_loop_eq_one {γ₁ : ℝ → ℂ} {z₀ A B : ℂ}
    (hγ₁ : ContinuousOn γ₁ (Icc (0:ℝ) 1))
    (hA0 : γ₁ 0 = A) (hB1 : γ₁ 1 = B)
    (hA_re : A.re < 0) (hA_im : 0 < A.im)
    (hB_re : 0 < B.re) (hB_im : 0 < B.im)
    (havoid : ∀ t ∈ Icc (0:ℝ) 1, ¬((γ₁ t).re = 0 ∧ 0 ≤ (γ₁ t).im)) :
    let L : ℝ → ℂ := fun t =>
      if t ≤ 1 / 2 then z₀ + γ₁ (2 * t)
      else z₀ + ((2 - 2 * t : ℝ) : ℂ) * B + ((2 * t - 1 : ℝ) : ℂ) * A
    ContinuousOn L (Icc (0:ℝ) 1) ∧ L 1 = L 0 ∧
    (∀ t ∈ Icc (0:ℝ) 1, L t ≠ z₀) ∧ wind L z₀ = 1 := by
  intro L
  have hA_ne : A ≠ 0 := fun h => by rw [h, Complex.zero_im] at hA_im; linarith
  have hB_ne : B ≠ 0 := fun h => by rw [h, Complex.zero_im] at hB_im; linarith
  have hL_cont : ContinuousOn L (Icc (0:ℝ) 1) := by
    have h1 : ContinuousOn (fun t : ℝ => z₀ + γ₁ (2 * t)) (Icc (0:ℝ) (1 / 2)) :=
      continuousOn_const.add (hγ₁.comp (continuous_const.mul continuous_id).continuousOn
        (fun t ht => ⟨by linarith [ht.1], by linarith [ht.2]⟩))
    have h2 : ContinuousOn (fun t : ℝ => z₀ + ((2 - 2 * t : ℝ) : ℂ) * B + ((2 * t - 1 : ℝ) : ℂ) * A)
        (Icc (1 / 2 : ℝ) 1) :=
      (continuousOn_const.add ((Complex.continuous_ofReal.comp (continuous_const.sub (continuous_const.mul continuous_id))).continuousOn.mul continuousOn_const)).add
        ((Complex.continuous_ofReal.comp ((continuous_const.mul continuous_id).sub continuous_const)).continuousOn.mul continuousOn_const)
    have hpiece : ContinuousOn L (Icc (0:ℝ) (1 / 2)) ∧ ContinuousOn L (Icc (1 / 2 : ℝ) 1) := by
      refine ⟨h1.congr fun t ht => if_pos ht.2, h2.congr fun t ht => ?_⟩
      by_cases hle : t ≤ 1 / 2
      · have heq : t = 1 / 2 := le_antisymm hle ht.1
        subst heq; simp only [L, le_refl, ↓reduceIte]; norm_num [hB1]
      · exact if_neg hle
    have hunion : Icc (0:ℝ) 1 = Icc (0:ℝ) (1 / 2) ∪ Icc (1 / 2 : ℝ) 1 := by
      ext t; simp only [mem_Icc, mem_union]; constructor
      · intro ⟨h0, h1'⟩; by_cases h : t ≤ 1 / 2; exact Or.inl ⟨h0, h⟩; exact Or.inr ⟨by linarith, h1'⟩
      · rintro (⟨h0, h1'⟩ | ⟨h0, h1'⟩) <;> constructor <;> linarith
    rw [hunion]
    exact hpiece.1.union_of_isClosed hpiece.2 isClosed_Icc isClosed_Icc
  have hL_closed : L 1 = L 0 := by
    dsimp only [L]
    rw [if_neg (by norm_num : ¬((1:ℝ) ≤ 1 / 2)), if_pos (by norm_num : (0:ℝ) ≤ 1 / 2)]
    norm_num [hA0]
  have hL_sub_eq : ∀ t ∈ Icc (0:ℝ) 1, L t - z₀ =
      if t ≤ 1 / 2 then γ₁ (2 * t)
      else ((2 - 2 * t : ℝ) : ℂ) * B + ((2 * t - 1 : ℝ) : ℂ) * A := fun t _ => by
    dsimp only [L]; split_ifs <;> ring
  have hL_ne : ∀ t ∈ Icc (0:ℝ) 1, L t ≠ z₀ := fun t ht heq => by
    have h0 : L t - z₀ = 0 := sub_eq_zero.mpr heq
    rw [hL_sub_eq t ht] at h0
    split_ifs at h0 with hle
    · exact havoid (2 * t) ⟨by linarith [ht.1], by linarith [hle]⟩ ⟨by rw [h0]; rfl, by rw [h0]; simp⟩
    · have him := congrArg Complex.im h0
      simp only [Complex.add_im, Complex.mul_im, Complex.ofReal_re, Complex.ofReal_im, zero_mul, add_zero,
        Complex.zero_im] at him
      push Not at hle
      have hpos : 0 < (2 - 2 * t) * B.im + (2 * t - 1) * A.im := by
        have h1 : 0 ≤ (2 - 2 * t) * B.im := mul_nonneg (by linarith [ht.2]) hB_im.le
        have h2 : 0 < (2 * t - 1) * A.im := mul_pos (by linarith) hA_im
        linarith
      linarith
  -- Compute (I * B).arg = B.arg + π/2 and (I * A).arg = A.arg - 3π/2!
  have hI_exp : Complex.I = Complex.exp (((π / 2 : ℝ) : ℂ) * Complex.I) := by
    rw [Complex.exp_mul_I, ← Complex.ofReal_cos, ← Complex.ofReal_sin, Real.cos_pi_div_two, Real.sin_pi_div_two]
    simp
  have hB_arg_pos : 0 < B.arg := by
    have hnn : 0 ≤ B.arg := by
      by_contra hlt; push Not at hlt; linarith [Complex.arg_neg_iff.mp hlt]
    refine lt_of_le_of_ne hnn fun h0 => ?_
    have hsin := Complex.sin_arg B; rw [← h0, Real.sin_zero] at hsin
    have hpos : 0 < B.im / ‖B‖ := div_pos hB_im (norm_pos_iff.mpr hB_ne)
    linarith
  have hB_arg_lt : B.arg < π / 2 := by
    have hcos : 0 < Real.cos B.arg := by
      rw [Complex.cos_arg hB_ne]; exact div_pos hB_re (norm_pos_iff.mpr hB_ne)
    by_contra hge; push Not at hge
    have hle : B.arg ≤ π := Complex.arg_le_pi B
    have h1 : Real.cos B.arg ≤ 0 := by
      have := Real.sin_nonneg_of_nonneg_of_le_pi (x := B.arg - π / 2) (by linarith) (by linarith)
      rw [Real.sin_sub_pi_div_two] at this; linarith
    linarith
  have hIB_arg : (Complex.I * B).arg = B.arg + π / 2 := by
    have hform : Complex.I * B = (‖B‖ : ℂ) * (Complex.cos ↑(B.arg + π / 2) + Complex.sin ↑(B.arg + π / 2) * Complex.I) := by
      rw [← Complex.exp_mul_I, Complex.ofReal_add, add_mul, Complex.exp_add]
      calc Complex.I * B = Complex.I * ((‖B‖ : ℂ) * Complex.exp ((B.arg : ℂ) * Complex.I)) := by
              rw [← complex_eq_norm_mul_exp_arg B]
        _ = (‖B‖ : ℂ) * (Complex.exp ((B.arg : ℂ) * Complex.I) * Complex.I) := by ring
        _ = (‖B‖ : ℂ) * (Complex.exp ((B.arg : ℂ) * Complex.I) * Complex.exp (((π / 2 : ℝ) : ℂ) * Complex.I)) := by
              rw [← hI_exp]
    rw [hform]
    exact Complex.arg_mul_cos_add_sin_mul_I (norm_pos_iff.mpr hB_ne) ⟨by linarith [Real.pi_pos], by linarith⟩
  have hA_arg_gt : π / 2 < A.arg := by
    have hcos : Real.cos A.arg < 0 := by
      rw [Complex.cos_arg hA_ne]; exact div_neg_of_neg_of_pos hA_re (norm_pos_iff.mpr hA_ne)
    have hpos : 0 < A.arg := by
      have hnn : 0 ≤ A.arg := by
        by_contra hlt; push Not at hlt; linarith [Complex.arg_neg_iff.mp hlt]
      refine lt_of_le_of_ne hnn fun h0 => ?_
      have hsin := Complex.sin_arg A; rw [← h0, Real.sin_zero] at hsin
      have hpos' : 0 < A.im / ‖A‖ := div_pos hA_im (norm_pos_iff.mpr hA_ne)
      linarith
    by_contra hle; push Not at hle
    have h1 : 0 ≤ Real.cos A.arg := Real.cos_nonneg_of_mem_Icc ⟨by linarith [Real.pi_pos], hle⟩
    linarith
  have hA_arg_lt : A.arg < π := by
    have hle := Complex.arg_le_pi A
    rcases eq_or_lt_of_le hle with heq | hlt
    · exfalso; have h1 := Complex.sin_arg A; rw [heq, Real.sin_pi] at h1
      have hpos : 0 < A.im / ‖A‖ := div_pos hA_im (norm_pos_iff.mpr hA_ne)
      linarith
    · exact hlt
  have hIA_arg : (Complex.I * A).arg = A.arg - 3 * π / 2 := by
    have hform : Complex.I * A = (‖A‖ : ℂ) * (Complex.cos ↑(A.arg - 3 * π / 2) + Complex.sin ↑(A.arg - 3 * π / 2) * Complex.I) := by
      rw [← Complex.exp_mul_I]
      have hexp_shift : Complex.exp (((A.arg - 3 * π / 2 : ℝ) : ℂ) * Complex.I) =
          Complex.exp ((A.arg : ℂ) * Complex.I) * Complex.I := by
        have h1 : ((A.arg - 3 * π / 2 : ℝ) : ℂ) * Complex.I =
            (A.arg : ℂ) * Complex.I + ((π / 2 : ℝ) : ℂ) * Complex.I + ((-1 : ℤ) : ℂ) * (2 * ↑π * Complex.I) := by
          push_cast; ring
        rw [h1, Complex.exp_add, Complex.exp_add, Complex.exp_int_mul_two_pi_mul_I, mul_one, ← hI_exp]
      rw [hexp_shift]
      calc Complex.I * A = Complex.I * ((‖A‖ : ℂ) * Complex.exp ((A.arg : ℂ) * Complex.I)) := by
              rw [← complex_eq_norm_mul_exp_arg A]
        _ = (‖A‖ : ℂ) * (Complex.exp ((A.arg : ℂ) * Complex.I) * Complex.I) := by ring
    rw [hform]
    exact Complex.arg_mul_cos_add_sin_mul_I (norm_pos_iff.mpr hA_ne) ⟨by linarith, by linarith [Real.pi_pos]⟩
  -- Explicit continuous angle lift θ on [0, 1]
  let θ : ℝ → ℝ := fun t =>
    if t ≤ 1 / 2 then (Complex.I * γ₁ (2 * t)).arg - π / 2
    else (L t - z₀).arg
  have hθ_cont : ContinuousOn θ (Icc (0:ℝ) 1) := by
    have h1 : ContinuousOn (fun t : ℝ => (Complex.I * γ₁ (2 * t)).arg - π / 2) (Icc (0:ℝ) (1 / 2)) := by
      have h1a : ContinuousOn (fun t : ℝ => (Complex.I * γ₁ (2 * t)).arg) (Icc (0:ℝ) (1 / 2)) := fun t ht => by
        have h2t : 2 * t ∈ Icc (0:ℝ) 1 := ⟨by linarith [ht.1], by linarith [ht.2]⟩
        have hslit : Complex.I * γ₁ (2 * t) ∈ Complex.slitPlane := by
          rw [Complex.mem_slitPlane_iff]
          have hav := havoid (2 * t) h2t
          by_cases hre0 : (γ₁ (2 * t)).re = 0
          · left; simp only [Complex.mul_re, Complex.I_re, Complex.I_im, zero_mul, one_mul, zero_sub]
            have : (γ₁ (2 * t)).im < 0 := lt_of_not_ge fun hge => hav ⟨hre0, hge⟩
            linarith
          · right; simp only [Complex.mul_im, Complex.I_re, Complex.I_im, zero_mul, one_mul, zero_add]
            exact hre0
        have hc : ContinuousWithinAt (fun x : ℝ => Complex.I * γ₁ (2 * x)) (Icc (0:ℝ) (1 / 2)) t :=
          continuousWithinAt_const.mul ((hγ₁ (2 * t) h2t).comp
            (continuous_const.mul continuous_id).continuousWithinAt (fun x hx => ⟨by linarith [hx.1], by linarith [hx.2]⟩))
        exact ContinuousAt.comp_continuousWithinAt (g := Complex.arg)
          (f := fun x : ℝ => Complex.I * γ₁ (2 * x)) (Complex.continuousAt_arg hslit) hc
      exact h1a.sub continuousOn_const
    have h2 : ContinuousOn (fun t : ℝ => (L t - z₀).arg) (Icc (1 / 2 : ℝ) 1) := by
      intro t ht
      have hmem : t ∈ Icc (0:ℝ) 1 := ⟨by linarith [ht.1], ht.2⟩
      have him_pos : 0 < (L t - z₀).im := by
        rw [hL_sub_eq t hmem]
        by_cases hle : t ≤ 1 / 2
        · have heq : t = 1 / 2 := le_antisymm hle ht.1
          subst heq; simp only [le_refl, ↓reduceIte]; norm_num [hB1, hB_im]
        · simp only [hle, ↓reduceIte]; push Not at hle
          simp only [Complex.add_im, Complex.mul_im, Complex.ofReal_re, Complex.ofReal_im, zero_mul, add_zero]
          have h1' : 0 ≤ (2 - 2 * t) * B.im := mul_nonneg (by linarith [ht.2]) hB_im.le
          have h2' : 0 < (2 * t - 1) * A.im := mul_pos (by linarith) hA_im
          linarith
      have hslit : L t - z₀ ∈ Complex.slitPlane := Complex.mem_slitPlane_iff.mpr (Or.inr him_pos.ne')
      exact ContinuousAt.comp_continuousWithinAt (g := Complex.arg) (f := fun x => L x - z₀)
        (Complex.continuousAt_arg hslit)
        (((hL_cont t hmem).mono (Icc_subset_Icc_left (by norm_num))).sub continuousWithinAt_const)
    have hpiece : ContinuousOn θ (Icc (0:ℝ) (1 / 2)) ∧ ContinuousOn θ (Icc (1 / 2 : ℝ) 1) := by
      refine ⟨h1.congr fun t ht => by dsimp only [θ]; simp only [ht.2, ↓reduceIte], h2.congr fun t ht => ?_⟩
      by_cases hle : t ≤ 1 / 2
      · have heq : t = 1 / 2 := le_antisymm hle ht.1
        subst heq; dsimp only [θ, L]
        simp only [le_refl, ↓reduceIte]
        norm_num [hB1, hIB_arg]
      · dsimp only [θ]; simp only [hle, ↓reduceIte]
    have hunion : Icc (0:ℝ) 1 = Icc (0:ℝ) (1 / 2) ∪ Icc (1 / 2 : ℝ) 1 := by
      ext t; simp only [mem_Icc, mem_union]; constructor
      · intro ⟨h0, h1'⟩; by_cases h : t ≤ 1 / 2; exact Or.inl ⟨h0, h⟩; exact Or.inr ⟨by linarith, h1'⟩
      · rintro (⟨h0, h1'⟩ | ⟨h0, h1'⟩) <;> constructor <;> linarith
    rw [hunion]
    exact hpiece.1.union_of_isClosed hpiece.2 isClosed_Icc isClosed_Icc
  have hθ_eq : ∀ t ∈ Icc (0:ℝ) 1, L t - z₀ = (‖L t - z₀‖ : ℂ) * Complex.exp ((θ t : ℂ) * Complex.I) := fun t ht => by
    dsimp only [θ]
    by_cases hle : t ≤ 1 / 2
    · rw [if_pos hle, hL_sub_eq t ht, if_pos hle]
      rw [Complex.ofReal_sub, sub_mul, Complex.exp_sub]
      have h1 := complex_eq_norm_mul_exp_arg (Complex.I * γ₁ (2 * t))
      rw [norm_mul, Complex.norm_I, one_mul] at h1
      rw [← hI_exp]
      calc γ₁ (2 * t) = (Complex.I * γ₁ (2 * t)) / Complex.I := by
              rw [mul_div_cancel_left₀ _ Complex.I_ne_zero]
        _ = ((‖γ₁ (2 * t)‖ : ℂ) * Complex.exp (((Complex.I * γ₁ (2 * t)).arg : ℂ) * Complex.I)) / Complex.I := by
              rw [← h1]
        _ = (‖γ₁ (2 * t)‖ : ℂ) * (Complex.exp (((Complex.I * γ₁ (2 * t)).arg : ℂ) * Complex.I) / Complex.I) := by
              ring
    · rw [if_neg hle]; exact complex_eq_norm_mul_exp_arg (L t - z₀)
  refine ⟨hL_cont, hL_closed, hL_ne, ?_⟩
  rw [wind_eq_of_lift hL_cont hL_ne hθ_cont hθ_eq]
  have hθ0 : θ 0 = A.arg - 2 * π := by
    dsimp only [θ]; rw [if_pos (by norm_num : (0:ℝ) ≤ 1 / 2)]
    norm_num [hA0, hIA_arg]; ring
  have hθ1 : θ 1 = A.arg := by
    dsimp only [θ]; rw [if_neg (by norm_num : ¬((1:ℝ) ≤ 1 / 2)), hL_closed]
    dsimp only [L]; rw [if_pos (by norm_num : (0:ℝ) ≤ 1 / 2)]
    norm_num [hA0]
  rw [hθ0, hθ1]
  have hpi : 2 * π ≠ 0 := by positivity
  field_simp [hpi]; ring

/-! ### Part 2: Covering Map `qStrip : StripSet → Phase` and Annulus Model `Phase ≃ₜ 𝒜` -/

lemma coe_addCircle_eq_iff (x y : ℝ) :
    (x : BoundaryCircle) = (y : BoundaryCircle) ↔ ∃ k : ℤ, x - y = (k : ℝ) := by
  rw [QuotientAddGroup.eq_iff_sub_mem]
  simp only [AddSubgroup.mem_zmultiples_iff, zsmul_eq_mul, mul_one]
  constructor
  · rintro ⟨k, hk⟩; exact ⟨k, hk.symm⟩
  · rintro ⟨k, hk⟩; exact ⟨k, hk.symm⟩

lemma coe_addCircle_ne_of_strip {s t : ℝ} (h1 : s < t) (h2 : t < s + 1) :
    (s : BoundaryCircle) ≠ (t : BoundaryCircle) := by
  intro heq
  obtain ⟨k, hk⟩ := (coe_addCircle_eq_iff s t).mp heq
  have hlt1 : (-1 : ℝ) < (k : ℝ) := by linarith
  have hlt2 : (k : ℝ) < 0 := by linarith
  have hi1 : (-1 : ℤ) < k := by exact_mod_cast hlt1
  have hi2 : k < (0 : ℤ) := by exact_mod_cast hlt2
  omega

def qStrip (p : ℝ × ℝ) (hp : p ∈ StripSet) : Phase :=
  ⟨((p.1 : BoundaryCircle), (p.2 : BoundaryCircle)), coe_addCircle_ne_of_strip hp.1 hp.2⟩

/-- Uncurried version of `qStrip` on the subtype `StripSet`. -/
def qStripSub (p : StripSet) : Phase := qStrip p.1 p.2

lemma continuous_qStripSub : Continuous qStripSub := by
  refine Continuous.subtype_mk ?_ _
  exact (QuotientAddGroup.continuous_mk.comp (continuous_fst.comp continuous_subtype_val)).prodMk
    (QuotientAddGroup.continuous_mk.comp (continuous_snd.comp continuous_subtype_val))

lemma qStrip_add_one {s t : ℝ} (hp : (s, t) ∈ StripSet) :
    qStrip (s + 1, t + 1) ⟨by linarith [hp.1], by linarith [hp.2]⟩ = qStrip (s, t) hp := by
  ext : 1
  apply Prod.ext
  · exact (coe_addCircle_eq_iff (s + 1) s).mpr ⟨1, by ring⟩
  · exact (coe_addCircle_eq_iff (t + 1) t).mpr ⟨1, by ring⟩

lemma qStrip_eq_iff {p q : ℝ × ℝ} (hp : p ∈ StripSet) (hq : q ∈ StripSet) :
    qStrip p hp = qStrip q hq ↔ ∃ k : ℤ, q.1 = p.1 + k ∧ q.2 = p.2 + k := by
  constructor
  · intro heq
    have h1 : (p.1 : BoundaryCircle) = (q.1 : BoundaryCircle) := congrArg (fun x : Phase => x.1.1) heq
    have h2 : (p.2 : BoundaryCircle) = (q.2 : BoundaryCircle) := congrArg (fun x : Phase => x.1.2) heq
    obtain ⟨k1, hk1⟩ := (coe_addCircle_eq_iff q.1 p.1).mp h1.symm
    obtain ⟨k2, hk2⟩ := (coe_addCircle_eq_iff q.2 p.2).mp h2.symm
    have hdiff : ((k2 - k1 : ℤ) : ℝ) = (q.2 - q.1) - (p.2 - p.1) := by push_cast; linarith
    have hlt1 : (-1 : ℝ) < ((k2 - k1 : ℤ) : ℝ) := by linarith [hp.1, hp.2, hq.1, hq.2]
    have hlt2 : ((k2 - k1 : ℤ) : ℝ) < 1 := by linarith [hp.1, hp.2, hq.1, hq.2]
    have hi1 : (-1 : ℤ) < k2 - k1 := by exact_mod_cast hlt1
    have hi2 : k2 - k1 < (1 : ℤ) := by exact_mod_cast hlt2
    have hkeq : k2 = k1 := by omega
    exact ⟨k1, by linarith, by rw [← hkeq]; linarith⟩
  · rintro ⟨k, h1, h2⟩
    ext : 1; apply Prod.ext
    · exact (coe_addCircle_eq_iff p.1 q.1).mpr ⟨-k, by push_cast; linarith⟩
    · exact (coe_addCircle_eq_iff p.2 q.2).mpr ⟨-k, by push_cast; linarith⟩

lemma toCircle_coe_eq (x : ℝ) :
    (AddCircle.toCircle (x : BoundaryCircle) : ℂ) = Complex.exp (2 * ↑π * (x : ℂ) * Complex.I) := by
  change (Circle.exp (2 * π / 1 * x) : ℂ) = _
  rw [Circle.coe_exp]; congr 1; push_cast; ring

/-- The continuous gap `gap p ∈ (0, 1)` measuring the forward arc length from `p.first` to `p.second`. -/
noncomputable def phaseGap (p : Phase) : ℝ :=
  ((-((AddCircle.toCircle (p.second - p.first) : ℂ))).arg + π) / (2 * π)

lemma toCircle_sub_ne_one (p : Phase) :
    (AddCircle.toCircle (p.second - p.first) : ℂ) ≠ 1 := by
  intro h1
  have h1c : AddCircle.toCircle (p.second - p.first) = 1 := Subtype.ext h1
  have h0 : AddCircle.toCircle (0 : BoundaryCircle) = 1 := by
    apply Subtype.ext; change (AddCircle.toCircle ((0 : ℝ) : BoundaryCircle) : ℂ) = 1
    rw [toCircle_coe_eq]; simp
  have heq : p.second - p.first = 0 :=
    (AddCircle.homeomorphCircle one_ne_zero).injective (by
      rw [AddCircle.homeomorphCircle_apply, AddCircle.homeomorphCircle_apply, h1c, h0])
  exact p.2 (sub_eq_zero.mp heq).symm

lemma phaseGap_mem_Ioo (p : Phase) : phaseGap p ∈ Ioo (0:ℝ) 1 := by
  set w : ℂ := -((AddCircle.toCircle (p.second - p.first) : ℂ))
  have hw_norm : ‖w‖ = 1 := by simp [w]
  have hw_ne_neg_one : w ≠ -1 := fun h => toCircle_sub_ne_one p (by dsimp only [w] at h; linear_combination -h)
  have harg_gt : -π < w.arg := by
    have hge := Complex.neg_pi_lt_arg w
    exact hge
  have harg_lt : w.arg < π := by
    have hle := Complex.arg_le_pi w
    rcases eq_or_lt_of_le hle with heq | hlt
    · exfalso
      have h1 := complex_eq_norm_mul_exp_arg w
      rw [hw_norm, heq, Complex.ofReal_one, one_mul, Complex.exp_pi_mul_I] at h1
      exact hw_ne_neg_one h1
    · exact hlt
  dsimp only [phaseGap]
  constructor
  · exact div_pos (by linarith) (by positivity)
  · rw [div_lt_one (by positivity)]; linarith

lemma phaseGap_qStrip {s t : ℝ} (hp : (s, t) ∈ StripSet) :
    phaseGap (qStrip (s, t) hp) = t - s := by
  dsimp only [phaseGap, qStrip, Phase.first, Phase.second]
  have hsub : (t : BoundaryCircle) - (s : BoundaryCircle) = ((t - s : ℝ) : BoundaryCircle) :=
    (QuotientAddGroup.mk_sub _ t s).symm
  rw [hsub, toCircle_coe_eq]
  have hform : -Complex.exp (2 * ↑π * ((t - s : ℝ) : ℂ) * Complex.I) =
      ((1 : ℝ) : ℂ) * (Complex.cos ↑(2 * π * (t - s) - π) + Complex.sin ↑(2 * π * (t - s) - π) * Complex.I) := by
    rw [← Complex.exp_mul_I, Complex.ofReal_one, one_mul]
    have hexp : ((2 * π * (t - s) - π : ℝ) : ℂ) * Complex.I =
        2 * ↑π * ((t - s : ℝ) : ℂ) * Complex.I - ↑π * Complex.I := by push_cast; ring
    rw [hexp, Complex.exp_sub, Complex.exp_pi_mul_I, div_neg, div_one]
  rw [hform]
  have harg := Complex.arg_mul_cos_add_sin_mul_I zero_lt_one (θ := 2 * π * (t - s) - π)
    ⟨by nlinarith [hp.1, Real.pi_pos], by nlinarith [hp.2, Real.pi_pos]⟩
  rw [harg]
  have hpi : 2 * π ≠ 0 := by positivity
  field_simp [hpi]; ring

lemma continuous_phaseGap : Continuous phaseGap := by
  have harg_cont : Continuous (fun p : Phase => (-((AddCircle.toCircle (p.second - p.first) : ℂ))).arg) := by
    rw [continuous_iff_continuousAt]; intro p
    have hcont_w : Continuous (fun q : Phase => -((AddCircle.toCircle (q.second - q.first) : ℂ))) :=
      (continuous_subtype_val.comp (AddCircle.continuous_toCircle.comp
        ((continuous_snd.comp continuous_subtype_val).sub (continuous_fst.comp continuous_subtype_val)))).neg
    have hslit : -((AddCircle.toCircle (p.second - p.first) : ℂ)) ∈ Complex.slitPlane := by
      set w : ℂ := -((AddCircle.toCircle (p.second - p.first) : ℂ))
      have hw_norm : ‖w‖ = 1 := by simp [w]
      have hw_ne : w ≠ -1 := fun h => toCircle_sub_ne_one p (by dsimp only [w] at h; linear_combination -h)
      rw [Complex.mem_slitPlane_iff]
      by_cases him : w.im = 0
      · left
        have hre_sq : w.re ^ 2 = 1 := by
          have h1 : w.re ^ 2 + w.im ^ 2 = ‖w‖ ^ 2 := by rw [Complex.sq_norm, Complex.normSq_apply]; ring
          rw [him, hw_norm] at h1; linarith
        have hre_or : w.re = 1 ∨ w.re = -1 := by
          have : (w.re - 1) * (w.re + 1) = 0 := by linarith
          rcases mul_eq_zero.mp this with h | h <;> [left; right] <;> linarith
        rcases hre_or with h1 | h1
        · linarith
        · exfalso; exact hw_ne (Complex.ext h1 (by simpa using him))
      · right; exact him
    exact ContinuousAt.comp (g := Complex.arg)
      (f := fun q : Phase => -((AddCircle.toCircle (q.second - q.first) : ℂ)))
      (Complex.continuousAt_arg hslit) hcont_w.continuousAt
  exact (harg_cont.add continuous_const).div_const _

lemma qStripSub_surjective : Function.Surjective qStripSub := by
  intro p
  obtain ⟨s, hs⟩ := QuotientAddGroup.mk_surjective p.first
  have hg := phaseGap_mem_Ioo p
  refine ⟨⟨(s, s + phaseGap p), ⟨by linarith [hg.1], by linarith [hg.2]⟩⟩, ?_⟩
  ext : 1
  apply Prod.ext
  · exact hs
  · -- Show ((s + phaseGap p : ℝ) : BoundaryCircle) = p.second
    have hdiff_eq : (AddCircle.toCircle ((phaseGap p : ℝ) : BoundaryCircle) : ℂ) =
        (AddCircle.toCircle (p.second - p.first) : ℂ) := by
      rw [toCircle_coe_eq]
      dsimp only [phaseGap]
      set w : ℂ := -((AddCircle.toCircle (p.second - p.first) : ℂ))
      have hw_norm : ‖w‖ = 1 := by simp [w]
      have h1 : 2 * ↑π * (((w.arg + π) / (2 * π) : ℝ) : ℂ) * Complex.I =
          (w.arg : ℂ) * Complex.I + ↑π * Complex.I := by
        push_cast; have hpi : (π : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr Real.pi_pos.ne'
        field_simp [hpi]
      rw [h1, Complex.exp_add, Complex.exp_pi_mul_I]
      have h2 := complex_eq_norm_mul_exp_arg w
      rw [hw_norm, Complex.ofReal_one, one_mul] at h2
      rw [← h2]; dsimp only [w]; ring
    have heq_sub : ((phaseGap p : ℝ) : BoundaryCircle) = p.second - p.first :=
      (AddCircle.homeomorphCircle one_ne_zero).injective (by
        rw [AddCircle.homeomorphCircle_apply, AddCircle.homeomorphCircle_apply]
        exact Subtype.ext hdiff_eq)
    have hadd : ((s + phaseGap p : ℝ) : BoundaryCircle) = (s : BoundaryCircle) + ((phaseGap p : ℝ) : BoundaryCircle) :=
      QuotientAddGroup.mk_add _ s (phaseGap p)
    change ((s + phaseGap p : ℝ) : BoundaryCircle) = p.second
    rw [hadd, hs, heq_sub, add_sub_cancel]

/-- `qStripSub` is an open map from `StripSet` onto `Phase`. -/
lemma isOpenMap_qStripSub : IsOpenMap qStripSub := by
  intro U hU
  -- Write U = V ∩ StripSet with V open in ℝ × ℝ; show qStripSub '' U is open in Phase!
  rw [isOpen_induced_iff] at hU ⊢
  obtain ⟨V, hV_open, rfl⟩ := hU
  -- Use that QuotientAddGroup.mk × QuotientAddGroup.mk is an open map ℝ × ℝ → BoundaryCircle × BoundaryCircle!
  have hopen_prod : IsOpenMap (fun p : ℝ × ℝ => ((p.1 : BoundaryCircle), (p.2 : BoundaryCircle))) :=
    QuotientAddGroup.isOpenMap_coe.prodMap QuotientAddGroup.isOpenMap_coe
  refine ⟨(fun p : ℝ × ℝ => ((p.1 : BoundaryCircle), (p.2 : BoundaryCircle))) '' (V ∩ StripSet),
    hopen_prod _ (hV_open.inter isOpen_stripSet), ?_⟩
  ext ⟨⟨u, v⟩, huv⟩
  simp only [mem_preimage, mem_image, Subtype.exists, mem_inter_iff]
  constructor
  · rintro ⟨p, ⟨hpV, hpS⟩, heq⟩
    refine ⟨p, hpS, hpV, ?_⟩
    exact Subtype.ext heq
  · rintro ⟨p, hpS, hpV, heq⟩
    exact ⟨p, ⟨hpV, hpS⟩, congrArg Subtype.val heq⟩

/-- The open annulus `𝒜 = {z ∈ ℂ | 1 < ‖z‖ < 2}` homeomorphic to `Phase`. -/
def Annulus : Set ℂ := {z : ℂ | 1 < ‖z‖ ∧ ‖z‖ < 2}

lemma isOpen_annulus : IsOpen Annulus :=
  (isOpen_lt continuous_const continuous_norm).inter (isOpen_lt continuous_norm continuous_const)

/-- Explicit homeomorphism `Phase ≃ₜ Annulus`, sending `qStrip (s, t)` to `(1 + (t - s)) * exp(2π i s)`. -/
noncomputable def phaseEquivAnnulus : Phase ≃ₜ Annulus where
  toFun p := ⟨((1 + phaseGap p : ℝ) : ℂ) * (AddCircle.toCircle p.first : ℂ), by
    have hg := phaseGap_mem_Ioo p
    rw [Annulus, mem_ofPred_eq, norm_mul, Complex.norm_real, Real.norm_of_nonneg (by linarith [hg.1])]
    simp only [Circle.norm_coe, mul_one]
    exact ⟨by linarith [hg.1], by linarith [hg.2]⟩⟩
  invFun z :=
    let c : Circle := ⟨z.1 / (‖z.1‖ : ℂ), by
      have hz : ‖z.1‖ ≠ 0 := (lt_trans zero_lt_one z.2.1).ne'
      change z.1 / (‖z.1‖ : ℂ) ∈ Metric.sphere (0 : ℂ) 1
      rw [mem_sphere_zero_iff_norm, norm_div, Complex.norm_real, Real.norm_of_nonneg (norm_nonneg _), div_self hz]⟩
    let u : BoundaryCircle := (AddCircle.homeomorphCircle one_ne_zero).symm c
    let v : BoundaryCircle := u + ((‖z.1‖ - 1 : ℝ) : BoundaryCircle)
    ⟨(u, v), by
      intro heq
      have h0 : ((‖z.1‖ - 1 : ℝ) : BoundaryCircle) = 0 := by
        have := congrArg (fun x => x - u) heq.symm
        simpa [v] using this
      obtain ⟨k, hk⟩ := (coe_addCircle_eq_iff (‖z.1‖ - 1) 0).mp h0
      have hlt1 : (0 : ℝ) < (k : ℝ) := by linarith [z.2.1]
      have hlt2 : (k : ℝ) < 1 := by linarith [z.2.2]
      have hi1 : (0 : ℤ) < k := by exact_mod_cast hlt1
      have hi2 : k < (1 : ℤ) := by exact_mod_cast hlt2
      omega⟩
  left_inv p := by
    have hg := phaseGap_mem_Ioo p
    have hnorm : ‖((1 + phaseGap p : ℝ) : ℂ) * (AddCircle.toCircle p.first : ℂ)‖ = 1 + phaseGap p := by
      rw [norm_mul, Complex.norm_real, Real.norm_of_nonneg (by linarith [hg.1]), Circle.norm_coe, mul_one]
    have hdiv : ((1 + phaseGap p : ℝ) : ℂ) * (AddCircle.toCircle p.first : ℂ) / ((1 + phaseGap p : ℝ) : ℂ) =
        (AddCircle.toCircle p.first : ℂ) := by
      have hne : ((1 + phaseGap p : ℝ) : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr (by linarith [hg.1])
      exact mul_div_cancel_left₀ _ hne
    have hc_mem : ((1 + phaseGap p : ℝ) : ℂ) * (AddCircle.toCircle p.first : ℂ) /
        (‖((1 + phaseGap p : ℝ) : ℂ) * (AddCircle.toCircle p.first : ℂ)‖ : ℂ) ∈ Submonoid.unitSphere ℂ := by
      change _ ∈ Metric.sphere (0 : ℂ) 1
      rw [mem_sphere_zero_iff_norm, hnorm, hdiv]
      exact Circle.norm_coe _
    have hc : (⟨((1 + phaseGap p : ℝ) : ℂ) * (AddCircle.toCircle p.first : ℂ) /
        (‖((1 + phaseGap p : ℝ) : ℂ) * (AddCircle.toCircle p.first : ℂ)‖ : ℂ), hc_mem⟩ : Circle) =
        AddCircle.toCircle p.first := by
      apply Subtype.ext; dsimp only; rw [hnorm, hdiv]
    ext : 1; apply Prod.ext
    · dsimp only
      rw [hc, ← AddCircle.homeomorphCircle_apply one_ne_zero p.first]
      exact (AddCircle.homeomorphCircle one_ne_zero).symm_apply_apply p.first
    · dsimp only
      rw [hc, hnorm, ← AddCircle.homeomorphCircle_apply one_ne_zero p.first,
        (AddCircle.homeomorphCircle one_ne_zero).symm_apply_apply p.first, add_sub_cancel_left]
      obtain ⟨⟨⟨s, t⟩, hst⟩, hp_eq⟩ := qStripSub_surjective p
      rw [← hp_eq, qStripSub, phaseGap_qStrip hst]
      change (s : BoundaryCircle) + ((t - s : ℝ) : BoundaryCircle) = (t : BoundaryCircle)
      rw [← QuotientAddGroup.mk_add _ s (t - s), add_sub_cancel]
  right_inv z := by
    apply Subtype.ext; dsimp only
    let c : Circle := ⟨z.1 / (‖z.1‖ : ℂ), by
      have hz : ‖z.1‖ ≠ 0 := (lt_trans zero_lt_one z.2.1).ne'
      change z.1 / (‖z.1‖ : ℂ) ∈ Metric.sphere (0 : ℂ) 1
      rw [mem_sphere_zero_iff_norm, norm_div, Complex.norm_real, Real.norm_of_nonneg (norm_nonneg _), div_self hz]⟩
    let u : BoundaryCircle := (AddCircle.homeomorphCircle one_ne_zero).symm c
    have hu_c : AddCircle.toCircle u = c := by
      rw [← AddCircle.homeomorphCircle_apply one_ne_zero u]
      exact (AddCircle.homeomorphCircle one_ne_zero).apply_symm_apply c
    have hne_uv : (u, u + ((‖z.1‖ - 1 : ℝ) : BoundaryCircle)).1 ≠ (u, u + ((‖z.1‖ - 1 : ℝ) : BoundaryCircle)).2 := by
      intro heq
      have h0 : ((‖z.1‖ - 1 : ℝ) : BoundaryCircle) = 0 := by
        have := congrArg (fun x => x - u) heq.symm; simpa using this
      obtain ⟨k, hk⟩ := (coe_addCircle_eq_iff (‖z.1‖ - 1) 0).mp h0
      have hi1 : (0 : ℤ) < k := by exact_mod_cast (by linarith [z.2.1] : (0 : ℝ) < (k : ℝ))
      have hi2 : k < (1 : ℤ) := by exact_mod_cast (by linarith [z.2.2] : (k : ℝ) < 1)
      omega
    have hgap : phaseGap ⟨(u, u + ((‖z.1‖ - 1 : ℝ) : BoundaryCircle)), hne_uv⟩ = ‖z.1‖ - 1 := by
      obtain ⟨s, hs⟩ := QuotientAddGroup.mk_surjective u
      have hst : (s, s + (‖z.1‖ - 1)) ∈ StripSet := ⟨by linarith [z.2.1], by linarith [z.2.2]⟩
      have hq : qStrip (s, s + (‖z.1‖ - 1)) hst = ⟨(u, u + ((‖z.1‖ - 1 : ℝ) : BoundaryCircle)), hne_uv⟩ := by
        ext : 1; apply Prod.ext
        · exact hs
        · change ((s + (‖z.1‖ - 1) : ℝ) : BoundaryCircle) = u + ((‖z.1‖ - 1 : ℝ) : BoundaryCircle)
          rw [QuotientAddGroup.mk_add _ s (‖z.1‖ - 1), hs]
      rw [← hq, phaseGap_qStrip hst]; ring
    change ((1 + phaseGap ⟨(u, u + ((‖z.1‖ - 1 : ℝ) : BoundaryCircle)), hne_uv⟩ : ℝ) : ℂ) *
      (AddCircle.toCircle u : ℂ) = z.1
    rw [hgap, hu_c]
    have hnorm_ne : (‖z.1‖ : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr (lt_trans zero_lt_one z.2.1).ne'
    have h1 : (1 + (‖z.1‖ - 1) : ℝ) = ‖z.1‖ := by ring
    rw [h1]; exact mul_div_cancel₀ z.1 hnorm_ne
  continuous_toFun := by
    refine Continuous.subtype_mk ?_ _
    exact (Complex.continuous_ofReal.comp (continuous_const.add continuous_phaseGap)).mul
      (continuous_subtype_val.comp (AddCircle.continuous_toCircle.comp (continuous_fst.comp continuous_subtype_val)))
  continuous_invFun := by
    let cFun : Annulus → Circle := fun z => ⟨z.1 / (‖z.1‖ : ℂ), by
      have hz : ‖z.1‖ ≠ 0 := (lt_trans zero_lt_one z.2.1).ne'
      change z.1 / (‖z.1‖ : ℂ) ∈ Metric.sphere (0 : ℂ) 1
      rw [mem_sphere_zero_iff_norm, norm_div, Complex.norm_real, Real.norm_of_nonneg (norm_nonneg _), div_self hz]⟩
    have hc_cont : Continuous cFun :=
      Continuous.subtype_mk (continuous_subtype_val.div
        (Complex.continuous_ofReal.comp continuous_subtype_val.norm)
        (fun z => Complex.ofReal_ne_zero.mpr (lt_trans zero_lt_one z.2.1).ne')) _
    have hu_cont : Continuous (fun z : Annulus => (AddCircle.homeomorphCircle one_ne_zero).symm (cFun z)) :=
      (AddCircle.homeomorphCircle one_ne_zero).symm.continuous.comp hc_cont
    have hv_cont : Continuous (fun z : Annulus =>
        (AddCircle.homeomorphCircle one_ne_zero).symm (cFun z) + ((‖z.1‖ - 1 : ℝ) : BoundaryCircle)) :=
      hu_cont.add (QuotientAddGroup.continuous_mk.comp (continuous_subtype_val.norm.sub continuous_const))
    exact Continuous.subtype_mk (hu_cont.prodMk hv_cont) _

lemma phaseEquivAnnulus_apply (p : Phase) :
    (phaseEquivAnnulus p).1 = ((1 + phaseGap p : ℝ) : ℂ) * (AddCircle.toCircle p.first : ℂ) := rfl

lemma phaseEquivAnnulus_qStrip {s t : ℝ} (hp : (s, t) ∈ StripSet) :
    (phaseEquivAnnulus (qStrip (s, t) hp)).1 =
      ((1 + (t - s) : ℝ) : ℂ) * Complex.exp (2 * ↑π * (s : ℂ) * Complex.I) := by
  rw [phaseEquivAnnulus_apply, phaseGap_qStrip hp]
  exact congrArg (((1 + (t - s) : ℝ) : ℂ) * ·) (toCircle_coe_eq s)

/-! ### Part 3: Shrunk Flat Charts & Elementary Jordan Separation for Foliation Leaves -/

/-- At every point `p` of a leaf `C` of an invariant foliation, the local product chart can be shrunk
to an open box `Ioo (x0 - ε) (x0 + ε) ×ˢ Ioo (t0 - ε) (t0 + ε)` whose intersection with `C` is
EXACTLY the single horizontal line `{t = t0}`! -/
lemma exists_flat_chart {leaf : Phase → Set Phase}
    (hself : ∀ p, p ∈ leaf p) (heq : ∀ p q, q ∈ leaf p → leaf q = leaf p)
    (hwind : ∀ p, WindsOnce (leaf p))
    (hchart_all : ∀ p, ∃ U : Set Phase, IsOpen U ∧ p ∈ U ∧
      ∃ chart : (ℝ × ℝ) ≃ₜ ↥U, ∀ x y t : ℝ, (chart (y, t)).val ∈ leaf (chart (x, t)).val)
    {p : Phase} :
    ∃ (V : Set Phase) (ψ : (ℝ × ℝ) ≃ₜ ↥V),
      IsOpen V ∧ p ∈ V ∧ (ψ (0, 0)).val = p ∧
      ∀ x t : ℝ, (ψ (x, t)).val ∈ leaf p ↔ t = 0 := by
  obtain ⟨e, he_emb, he_range, _⟩ := hwind p
  obtain ⟨U, hU_open, hpU, chart, hchart⟩ := hchart_all p
  set x0 := (chart.symm ⟨p, hpU⟩).1
  set t0 := (chart.symm ⟨p, hpU⟩).2
  have h0_eq : (chart (x0, t0)).val = p := congrArg Subtype.val (chart.apply_symm_apply ⟨p, hpU⟩)
  -- Define g : ℝ → BoundaryCircle with e (g y) = (chart (y, t0)).val
  have hmem_e : ∀ y : ℝ, ∃ u : BoundaryCircle, e u = (chart (y, t0)).val := fun y => by
    have hm : (chart (y, t0)).val ∈ leaf p := by
      rw [← h0_eq]; exact hchart x0 y t0
    rw [← he_range] at hm; exact hm
  let g : ℝ → BoundaryCircle := fun y => (hmem_e y).choose
  have hg_eq : ∀ y : ℝ, e (g y) = (chart (y, t0)).val := fun y => (hmem_e y).choose_spec
  have hg_cont : Continuous g := by
    rw [he_emb.continuous_iff]
    have hfn : e ∘ g = fun y => (chart (y, t0)).val := funext hg_eq
    rw [hfn]
    exact continuous_subtype_val.comp (chart.continuous.comp (continuous_id.prodMk continuous_const))
  have hg_inj : Function.Injective g := fun y1 y2 h => by
    have h1 : (chart (y1, t0)).val = (chart (y2, t0)).val := by rw [← hg_eq, ← hg_eq, h]
    have h2 : (y1, t0) = (y2, t0) := chart.injective (Subtype.ext h1)
    exact congrArg Prod.fst h2
  -- Locally lift g y - g x0 into (-1/2, 1/2) via Complex.arg ((g y - g x0).toCircle) / (2π)
  have hdiff_cont : Continuous (fun y : ℝ => (AddCircle.toCircle (g y - g x0) : ℂ)) :=
    continuous_subtype_val.comp (AddCircle.continuous_toCircle.comp (hg_cont.sub continuous_const))
  have hdiff_at0 : (AddCircle.toCircle (g x0 - g x0) : ℂ) = 1 := by
    rw [sub_self]; exact toCircle_coe_eq 0 |>.trans (by simp)
  have hopen_re : IsOpen {y : ℝ | 0 < ((AddCircle.toCircle (g y - g x0) : ℂ)).re} :=
    isOpen_lt continuous_const (Complex.continuous_re.comp hdiff_cont)
  have hx0_re : x0 ∈ {y : ℝ | 0 < ((AddCircle.toCircle (g y - g x0) : ℂ)).re} := by
    simp [hdiff_at0]
  obtain ⟨δ, hδ_pos, hδ_ball⟩ := Metric.isOpen_iff.mp hopen_re x0 hx0_re
  let h : ℝ → ℝ := fun y => ((AddCircle.toCircle (g y - g x0) : ℂ)).arg / (2 * π)
  have hh_cont : ContinuousOn h (Icc (x0 - δ / 2) (x0 + δ / 2)) := by
    have h1 : ContinuousOn (fun y => ((AddCircle.toCircle (g y - g x0) : ℂ)).arg) (Icc (x0 - δ / 2) (x0 + δ / 2)) :=
      fun y hy => by
        have hmem : y ∈ Metric.ball x0 δ := by
          rw [Metric.mem_ball, Real.dist_eq, abs_lt]; constructor <;> linarith [hy.1, hy.2]
        have hslit : (AddCircle.toCircle (g y - g x0) : ℂ) ∈ Complex.slitPlane :=
          Complex.mem_slitPlane_iff.mpr (Or.inl (hδ_ball hmem))
        exact ContinuousAt.comp_continuousWithinAt (g := Complex.arg)
          (f := fun z => (AddCircle.toCircle (g z - g x0) : ℂ))
          (Complex.continuousAt_arg hslit) hdiff_cont.continuousWithinAt
    exact h1.div_const _
  have hh_coe : ∀ y, ((h y : ℝ) : BoundaryCircle) = g y - g x0 := fun y => by
    apply (AddCircle.homeomorphCircle one_ne_zero).injective
    rw [AddCircle.homeomorphCircle_apply, AddCircle.homeomorphCircle_apply]
    apply Subtype.ext
    rw [toCircle_coe_eq]
    set w : ℂ := (AddCircle.toCircle (g y - g x0) : ℂ)
    have h1 : 2 * ↑π * ((w.arg / (2 * π) : ℝ) : ℂ) * Complex.I = (w.arg : ℂ) * Complex.I := by
      push_cast; have hpi : (π : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr Real.pi_pos.ne'
      field_simp [hpi]
    rw [h1]
    have h2 := complex_eq_norm_mul_exp_arg w
    have hwn : ‖w‖ = 1 := Circle.norm_coe _
    rw [hwn, Complex.ofReal_one, one_mul] at h2
    exact h2.symm
  have hh_inj : Function.Injective h := fun y1 y2 heq_h => by
    have h1 : g y1 - g x0 = g y2 - g x0 := by rw [← hh_coe, ← hh_coe, heq_h]
    exact hg_inj (sub_left_inj.mp h1)
  have hh0 : h x0 = 0 := by simp [h, hdiff_at0]
  -- By IVT, h(x0 - δ/2) and h(x0 + δ/2) have opposite signs, so h '' Ioo (x0 - δ/2) (x0 + δ/2) contains Ioo (-η) η!
  have hne_lo : h (x0 - δ / 2) ≠ 0 := fun h0 => by
    have := hh_inj (h0.trans hh0.symm); linarith
  have hne_hi : h (x0 + δ / 2) ≠ 0 := fun h0 => by
    have := hh_inj (h0.trans hh0.symm); linarith
  have hopp : h (x0 - δ / 2) * h (x0 + δ / 2) < 0 := by
    by_contra hge; push Not at hge
    have hsame : (0 < h (x0 - δ / 2) ∧ 0 < h (x0 + δ / 2)) ∨ (h (x0 - δ / 2) < 0 ∧ h (x0 + δ / 2) < 0) := by
      rcases lt_or_gt_of_ne hne_lo with hlo | hlo <;> rcases lt_or_gt_of_ne hne_hi with hhi | hhi
      · exact Or.inr ⟨hlo, hhi⟩
      · exfalso; nlinarith
      · exfalso; nlinarith
      · exact Or.inl ⟨hlo, hhi⟩
    rcases hsame with ⟨hlo, hhi⟩ | ⟨hlo, hhi⟩
    · let m := min (h (x0 - δ / 2)) (h (x0 + δ / 2)) / 2
      have hm_pos : 0 < m := half_pos (lt_min hlo hhi)
      have hm_le1 : m ≤ h (x0 - δ / 2) := by
        dsimp only [m]; linarith [min_le_left (h (x0 - δ / 2)) (h (x0 + δ / 2))]
      have hm_le2 : m ≤ h (x0 + δ / 2) := by
        dsimp only [m]; linarith [min_le_right (h (x0 - δ / 2)) (h (x0 + δ / 2))]
      obtain ⟨y1, hy1, hfy1⟩ := intermediate_value_Icc' (by linarith : x0 - δ / 2 ≤ x0)
        (hh_cont.mono (Icc_subset_Icc_right (by linarith)))
        (show m ∈ Icc (h x0) (h (x0 - δ / 2)) from ⟨by linarith [hh0], hm_le1⟩)
      obtain ⟨y2, hy2, hfy2⟩ := intermediate_value_Icc (by linarith : x0 ≤ x0 + δ / 2)
        (hh_cont.mono (Icc_subset_Icc_left (by linarith)))
        (show m ∈ Icc (h x0) (h (x0 + δ / 2)) from ⟨by linarith [hh0], hm_le2⟩)
      have hy_eq : y1 = y2 := hh_inj (hfy1.trans hfy2.symm)
      have hy_x0 : y1 = x0 := le_antisymm hy1.2 (hy_eq ▸ hy2.1)
      rw [hy_x0, hh0] at hfy1; linarith
    · let m := max (h (x0 - δ / 2)) (h (x0 + δ / 2)) / 2
      have hm_neg : m < 0 := by dsimp only [m]; have := max_lt hlo hhi; linarith
      have hm_ge1 : h (x0 - δ / 2) ≤ m := by
        dsimp only [m]; linarith [le_max_left (h (x0 - δ / 2)) (h (x0 + δ / 2))]
      have hm_ge2 : h (x0 + δ / 2) ≤ m := by
        dsimp only [m]; linarith [le_max_right (h (x0 - δ / 2)) (h (x0 + δ / 2))]
      obtain ⟨y1, hy1, hfy1⟩ := intermediate_value_Icc (by linarith : x0 - δ / 2 ≤ x0)
        (hh_cont.mono (Icc_subset_Icc_right (by linarith)))
        (show m ∈ Icc (h (x0 - δ / 2)) (h x0) from ⟨hm_ge1, by linarith [hh0]⟩)
      obtain ⟨y2, hy2, hfy2⟩ := intermediate_value_Icc' (by linarith : x0 ≤ x0 + δ / 2)
        (hh_cont.mono (Icc_subset_Icc_left (by linarith)))
        (show m ∈ Icc (h (x0 + δ / 2)) (h x0) from ⟨hm_ge2, by linarith [hh0]⟩)
      have hy_eq : y1 = y2 := hh_inj (hfy1.trans hfy2.symm)
      have hy_x0 : y1 = x0 := le_antisymm hy1.2 (hy_eq ▸ hy2.1)
      rw [hy_x0, hh0] at hfy1; linarith
  set η := min |h (x0 - δ / 2)| |h (x0 + δ / 2)|
  have hη_pos : 0 < η := lt_min (abs_pos.mpr hne_lo) (abs_pos.mpr hne_hi)
  have hIoo_sub : Ioo (-η) η ⊆ h '' Ioo (x0 - δ / 2) (x0 + δ / 2) := by
    intro v hv
    have hbetween : v ∈ Icc (min (h (x0 - δ / 2)) (h (x0 + δ / 2))) (max (h (x0 - δ / 2)) (h (x0 + δ / 2))) := by
      have h1 : η ≤ |h (x0 - δ / 2)| := min_le_left _ _
      have h2 : η ≤ |h (x0 + δ / 2)| := min_le_right _ _
      rcases lt_or_gt_of_ne hne_lo with hlo | hlo
      · have hhi : 0 < h (x0 + δ / 2) := by nlinarith
        rw [abs_of_neg hlo] at h1; rw [abs_of_pos hhi] at h2
        rw [min_eq_left (by linarith), max_eq_right (by linarith)]
        exact ⟨by linarith [hv.1], by linarith [hv.2]⟩
      · have hhi : h (x0 + δ / 2) < 0 := by nlinarith
        rw [abs_of_pos hlo] at h1; rw [abs_of_neg hhi] at h2
        rw [min_eq_right (by linarith), max_eq_left (by linarith)]
        exact ⟨by linarith [hv.1], by linarith [hv.2]⟩
    have hreach : ∃ y ∈ Icc (x0 - δ / 2) (x0 + δ / 2), h y = v := by
      rcases le_total (h (x0 - δ / 2)) (h (x0 + δ / 2)) with hle | hle
      · rw [min_eq_left hle, max_eq_right hle] at hbetween
        exact intermediate_value_Icc (by linarith) hh_cont hbetween
      · rw [min_eq_right hle, max_eq_left hle] at hbetween
        exact intermediate_value_Icc' (by linarith) hh_cont hbetween
    obtain ⟨y, hy, hfy⟩ := hreach
    have hy_ioo : y ∈ Ioo (x0 - δ / 2) (x0 + δ / 2) := by
      refine ⟨lt_of_le_of_ne hy.1 fun hEq => ?_, lt_of_le_of_ne hy.2 fun hEq => ?_⟩
      · rw [← hEq] at hfy; have := abs_lt.mpr hv; rw [← hfy] at this
        linarith [min_le_left |h (x0 - δ / 2)| |h (x0 + δ / 2)|]
      · rw [hEq] at hfy; have := abs_lt.mpr hv; rw [← hfy] at this
        linarith [min_le_right |h (x0 - δ / 2)| |h (x0 + δ / 2)|]
    exact ⟨y, hy_ioo, hfy⟩
  -- Open neighborhood J of g x0 in BoundaryCircle contained in g '' Ioo (x0 - δ/2) (x0 + δ/2)
  let J : Set BoundaryCircle := (fun u : ℝ => g x0 + (u : BoundaryCircle)) '' Ioo (-η) η
  have hJ_open : IsOpen J := by
    have htr : IsOpenMap (fun z : BoundaryCircle => g x0 + z) := (Homeomorph.addLeft (g x0)).isOpenMap
    have heqJ : J = (fun z : BoundaryCircle => g x0 + z) '' (QuotientAddGroup.mk '' Ioo (-η) η) := by
      ext z; simp only [J, mem_image, exists_exists_and_eq_and]
    rw [heqJ]; exact htr _ (QuotientAddGroup.isOpenMap_coe _ isOpen_Ioo)
  have hg0_mem_J : g x0 ∈ J := ⟨0, ⟨by linarith, hη_pos⟩, by simp⟩
  have hJ_sub : J ⊆ g '' Ioo (x0 - δ / 2) (x0 + δ / 2) := by
    rintro _ ⟨v, hv, rfl⟩
    obtain ⟨y, hy, hfy⟩ := hIoo_sub hv
    refine ⟨y, hy, ?_⟩
    dsimp only; rw [← hfy, hh_coe, add_sub_cancel]
  -- K'' = e '' Jᶜ is compact hence closed in Phase, and p ∉ K''!
  have hK_closed : IsClosed (e '' Jᶜ) :=
    (hJ_open.isClosed_compl.isCompact.image he_emb.continuous).isClosed
  have hp_not_K : p ∉ e '' Jᶜ := by
    rintro ⟨u, hu, heu⟩
    have hgx0 : e (g x0) = p := (hg_eq x0).trans h0_eq
    exact hu (he_emb.injective (heu.trans hgx0.symm) ▸ hg0_mem_J)
  let W : Set Phase := U \ (e '' Jᶜ)
  have hW_open : IsOpen W := hU_open.sdiff hK_closed
  have hp_W : p ∈ W := ⟨hpU, hp_not_K⟩
  -- Pull back W to ℝ × ℝ via chart, find an ε-box around (x0, t0) mapped into W!
  have hpre_open : IsOpen ((fun q : ℝ × ℝ => (chart q).val) ⁻¹' W) :=
    hW_open.preimage (continuous_subtype_val.comp chart.continuous)
  have h0_pre : (x0, t0) ∈ (fun q : ℝ × ℝ => (chart q).val) ⁻¹' W := by
    change (chart (x0, t0)).val ∈ W; rwa [h0_eq]
  obtain ⟨r, hr_pos, hr_ball⟩ := Metric.isOpen_iff.mp hpre_open (x0, t0) h0_pre
  set ε := min (r / 2) (δ / 2)
  have hε_pos : 0 < ε := lt_min (half_pos hr_pos) (half_pos hδ_pos)
  -- Reparametrize ℝ × ℝ ≃ₜ Ioo (x0 - ε) (x0 + ε) ×ˢ Ioo (t0 - ε) (t0 + ε) via arctan!
  -- Wait: simpler: let φ : ℝ ≃ₜ Ioo (-1) 1 via x ↦ x / √(1 + x^2) or (2/π) * arctan x!
  let box : Set (ℝ × ℝ) := Ioo (x0 - ε) (x0 + ε) ×ˢ Ioo (t0 - ε) (t0 + ε)
  have hbox_sub : box ⊆ (fun q : ℝ × ℝ => (chart q).val) ⁻¹' W := fun q hq => by
    apply hr_ball
    rw [Metric.mem_ball, Prod.dist_eq, max_lt_iff, Real.dist_eq, Real.dist_eq, abs_lt, abs_lt]
    have hεr : ε ≤ r / 2 := min_le_left _ _
    exact ⟨⟨by linarith [hq.1.1], by linarith [hq.1.2]⟩, ⟨by linarith [hq.2.1], by linarith [hq.2.2]⟩⟩
  have hbox_open : IsOpen box := isOpen_Ioo.prod isOpen_Ioo
  have hbox_leaf : ∀ q ∈ box, (chart q).val ∈ leaf p ↔ q.2 = t0 := by
    intro ⟨x, t⟩ hq
    dsimp only
    constructor
    · intro hmem
      have hW : (chart (x, t)).val ∈ W := hbox_sub hq
      rw [← he_range] at hmem
      obtain ⟨u, hu⟩ := hmem
      have huJ : u ∈ J := by
        by_contra hnotJ; exact hW.2 ⟨u, hnotJ, hu⟩
      obtain ⟨y, _, hy_eq⟩ := hJ_sub huJ
      have hceq : (chart (x, t)).val = (chart (y, t0)).val := by rw [← hu, ← hy_eq, hg_eq]
      have hp_eq : (x, t) = (y, t0) := chart.injective (Subtype.ext hceq)
      exact congrArg Prod.snd hp_eq
    · intro ht
      rw [ht, ← h0_eq]; exact hchart x0 x t0
  -- Homeomorphism s : ℝ ≃ₜ Ioo (-1) 1 given by x ↦ x / (1 + |x|), inverse y ↦ y / (1 - |y|)
  let squash : ℝ ≃ₜ Ioo (-1 : ℝ) 1 :=
    { toFun := fun x => ⟨x / (1 + |x|), by
        have hpos : 0 < 1 + |x| := by linarith [abs_nonneg x]
        rw [mem_Ioo, lt_div_iff₀ hpos, div_lt_iff₀ hpos]
        exact ⟨by linarith [neg_abs_le x], by linarith [le_abs_self x]⟩⟩
      invFun := fun y => y.1 / (1 - |y.1|)
      left_inv := fun x => by
        dsimp only
        have hpos : 0 < 1 + |x| := by linarith [abs_nonneg x]
        have habs : |x / (1 + |x|)| = |x| / (1 + |x|) := by rw [abs_div, abs_of_pos hpos]
        rw [habs]
        have h1 : 1 - |x| / (1 + |x|) = 1 / (1 + |x|) := by field_simp [hpos.ne']; ring
        rw [h1]; field_simp [hpos.ne']
      right_inv := fun y => by
        apply Subtype.ext; dsimp only
        have hpos : 0 < 1 - |y.1| := by linarith [abs_lt.mpr y.2]
        have habs : |y.1 / (1 - |y.1|)| = |y.1| / (1 - |y.1|) := by rw [abs_div, abs_of_pos hpos]
        rw [habs]
        have h1 : 1 + |y.1| / (1 - |y.1|) = 1 / (1 - |y.1|) := by field_simp [hpos.ne']; ring
        rw [h1]; field_simp [hpos.ne']
      continuous_toFun := by
        refine Continuous.subtype_mk ?_ _
        exact (continuous_id (X := ℝ)).div (continuous_const.add continuous_abs)
          (fun x => (by linarith [abs_nonneg x] : 1 + |x| ≠ 0))
      continuous_invFun := continuous_subtype_val.div (continuous_const.sub continuous_subtype_val.abs)
        (fun y => (by linarith [abs_lt.mpr y.2] : 1 - |y.1| ≠ 0)) }
  let toBox : (ℝ × ℝ) → ℝ × ℝ := fun q => (x0 + ε * (squash q.1).1, t0 + ε * (squash q.2).1)
  have htoBox_mem : ∀ q, toBox q ∈ box := fun q => by
    have h1 := (squash q.1).2; have h2 := (squash q.2).2
    exact ⟨⟨by nlinarith [h1.1], by nlinarith [h1.2]⟩, ⟨by nlinarith [h2.1], by nlinarith [h2.2]⟩⟩
  let V : Set Phase := Subtype.val '' (chart '' box)
  have hV_open : IsOpen V := by
    have h1 : IsOpen (chart '' box) := chart.isOpenMap box hbox_open
    exact hU_open.isOpenMap_subtype_val _ h1
  have hp_V : p ∈ V := ⟨⟨p, hpU⟩, ⟨(x0, t0), ⟨⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩⟩,
    Subtype.ext h0_eq⟩, rfl⟩
  let ψ : (ℝ × ℝ) ≃ₜ ↥V :=
    { toFun := fun q => ⟨(chart (toBox q)).val, ⟨chart (toBox q), ⟨toBox q, htoBox_mem q, rfl⟩, rfl⟩⟩
      invFun := fun v =>
        let q := chart.symm ⟨v.1, by rcases v.2 with ⟨u, _, hu_eq⟩; exact hu_eq ▸ u.2⟩
        have hq : q ∈ box := by
          rcases v.2 with ⟨u, ⟨q0, hq0, rfl⟩, hvu⟩
          have h1 : (⟨v.1, by rcases v.2 with ⟨u', _, hu_eq⟩; exact hu_eq ▸ u'.2⟩ : ↥U) = chart q0 := Subtype.ext hvu.symm
          have hq_eq : q = q0 := by dsimp only [q]; rw [h1]; exact chart.symm_apply_apply q0
          exact hq_eq ▸ hq0
        (squash.symm ⟨(q.1 - x0) / ε, by
          rw [mem_Ioo, lt_div_iff₀ hε_pos, div_lt_iff₀ hε_pos]; exact ⟨by linarith [hq.1.1], by linarith [hq.1.2]⟩⟩,
         squash.symm ⟨(q.2 - t0) / ε, by
          rw [mem_Ioo, lt_div_iff₀ hε_pos, div_lt_iff₀ hε_pos]; exact ⟨by linarith [hq.2.1], by linarith [hq.2.2]⟩⟩)
      left_inv := fun ⟨x, t⟩ => by
        dsimp only
        have hq : chart.symm (chart (toBox (x, t))) = toBox (x, t) := chart.symm_apply_apply _
        apply Prod.ext
        · have h1 : (chart.symm (chart (toBox (x, t)))).1 = x0 + ε * (squash x).1 := congrArg Prod.fst hq
          have h2 : ((x0 + ε * (squash x).1) - x0) / ε = (squash x).1 := by field_simp [hε_pos.ne']; ring
          have hsub : (⟨((chart.symm (chart (toBox (x, t)))).1 - x0) / ε, by
              rw [h1, h2]; exact (squash x).2⟩ : Ioo (-1:ℝ) 1) = squash x :=
            Subtype.ext (by dsimp only; rw [h1, h2])
          rw [hsub]; exact squash.symm_apply_apply x
        · have h1 : (chart.symm (chart (toBox (x, t)))).2 = t0 + ε * (squash t).1 := congrArg Prod.snd hq
          have h2 : ((t0 + ε * (squash t).1) - t0) / ε = (squash t).1 := by field_simp [hε_pos.ne']; ring
          have hsub : (⟨((chart.symm (chart (toBox (x, t)))).2 - t0) / ε, by
              rw [h1, h2]; exact (squash t).2⟩ : Ioo (-1:ℝ) 1) = squash t :=
            Subtype.ext (by dsimp only; rw [h1, h2])
          rw [hsub]; exact squash.symm_apply_apply t
      right_inv := fun v => by
        apply Subtype.ext; dsimp only
        let u : ↥U := ⟨v.1, by rcases v.2 with ⟨u', _, hu_eq⟩; exact hu_eq ▸ u'.2⟩
        let q := chart.symm u
        have hq : q ∈ box := by
          rcases v.2 with ⟨u', ⟨q0, hq0, rfl⟩, hvu⟩
          have h1 : u = chart q0 := Subtype.ext hvu.symm
          simpa [q, h1] using hq0
        have h1 : toBox
            (squash.symm ⟨(q.1 - x0) / ε, by rw [mem_Ioo, lt_div_iff₀ hε_pos, div_lt_iff₀ hε_pos]; exact ⟨by linarith [hq.1.1], by linarith [hq.1.2]⟩⟩,
             squash.symm ⟨(q.2 - t0) / ε, by rw [mem_Ioo, lt_div_iff₀ hε_pos, div_lt_iff₀ hε_pos]; exact ⟨by linarith [hq.2.1], by linarith [hq.2.2]⟩⟩) = q := by
          dsimp only [toBox]
          rw [squash.apply_symm_apply, squash.apply_symm_apply]
          apply Prod.ext <;> (dsimp only; field_simp [hε_pos.ne']; ring)
        change (chart (toBox _)).val = v.1
        rw [h1]
        exact congrArg Subtype.val (chart.apply_symm_apply u)
      continuous_toFun := Continuous.subtype_mk
        (continuous_subtype_val.comp (chart.continuous.comp
          ((continuous_const.add (continuous_const.mul (continuous_subtype_val.comp (squash.continuous.comp continuous_fst)))).prodMk
           (continuous_const.add (continuous_const.mul (continuous_subtype_val.comp (squash.continuous.comp continuous_snd))))))) _
      continuous_invFun := by
        have hq_cont : Continuous (fun v : ↥V => chart.symm ⟨v.1, by rcases v.2 with ⟨u, _, hu_eq⟩; exact hu_eq ▸ u.2⟩) :=
          chart.symm.continuous.comp (Continuous.subtype_mk continuous_subtype_val _)
        refine (squash.symm.continuous.comp (Continuous.subtype_mk
          (((continuous_fst.comp hq_cont).sub continuous_const).div_const ε) _)).prodMk
          (squash.symm.continuous.comp (Continuous.subtype_mk
          (((continuous_snd.comp hq_cont).sub continuous_const).div_const ε) _)) }
  refine ⟨V, ψ, hV_open, hp_V, ?_, fun x t => ?_⟩
  · change (chart (toBox (0, 0))).val = p
    have hs0 : (squash 0).1 = 0 := by simp [squash]
    have htb0 : toBox (0, 0) = (x0, t0) := by simp [toBox, hs0]
    rw [htb0, h0_eq]
  · change (chart (toBox (x, t))).val ∈ leaf p ↔ t = 0
    rw [hbox_leaf _ (htoBox_mem (x, t))]
    dsimp only [toBox]
    constructor
    · intro h
      have hs0 : (squash t).1 = 0 := by nlinarith
      have h1 : squash t = squash 0 := Subtype.ext (by rw [hs0]; simp [squash])
      exact squash.injective h1
    · intro ht; rw [ht]; simp [squash]

/-- **Elementary Jordan Separation for Foliation Leaves (ZERO JCT!)**:
Every leaf `C = leaf p0` of an invariant foliation separates `Phase \ C` into two nonempty open
connected disjoint regions `U_minus` (containing a lower collar `{t - s < δ}`) and `U_plus`
(containing an upper collar `{t - s > 1 - δ}`), with `frontier U_minus = frontier U_plus = C`,
and `C` has empty interior! -/
lemma leaf_separation {leaf : Phase → Set Phase}
    (hself : ∀ p, p ∈ leaf p) (heq : ∀ p q, q ∈ leaf p → leaf q = leaf p)
    (hwind : ∀ p, WindsOnce (leaf p))
    (hchart_all : ∀ p, ∃ U : Set Phase, IsOpen U ∧ p ∈ U ∧
      ∃ chart : (ℝ × ℝ) ≃ₜ ↥U, ∀ x y t : ℝ, (chart (y, t)).val ∈ leaf (chart (x, t)).val)
    (p0 : Phase) :
    let C := leaf p0
    ∃ U_minus U_plus : Set Phase,
      IsOpen U_minus ∧ IsOpen U_plus ∧
      Disjoint U_minus U_plus ∧
      U_minus ∪ U_plus = Cᶜ ∧
      IsConnected U_minus ∧ IsConnected U_plus ∧
      (∃ δ > 0, ∀ p : Phase,
        (phaseGap p < δ → p ∈ U_minus) ∧ (1 - δ < phaseGap p → p ∈ U_plus)) ∧
      (∀ p ∈ C, p ∈ closure U_minus ∧ p ∈ closure U_plus) := by
  intro C
  obtain ⟨e, he_emb, he_range, a, ha_cont, ha_shift, ha_coe⟩ := hwind p0
  -- Image Γ = phaseEquivAnnulus '' C ⊆ Annulus ⊆ ℂ!
  let Φ : Phase → ℂ := fun p => (phaseEquivAnnulus p).1
  have hΦ_cont : Continuous Φ := continuous_subtype_val.comp phaseEquivAnnulus.continuous
  let Γ : Set ℂ := Φ '' C
  have hC_comp : IsCompact C := by dsimp only [C]; rw [← he_range]; exact isCompact_range he_emb.continuous
  have hC_conn : IsConnected C := by
    dsimp only [C]; rw [← he_range]
    exact isConnected_range he_emb.continuous
  have hΓ_comp : IsCompact Γ := hC_comp.image hΦ_cont
  have hΓ_closed : IsClosed Γ := hΓ_comp.isClosed
  have hΓ_conn : IsConnected Γ := hC_conn.image Φ hΦ_cont.continuousOn
  have hΓ_sub : Γ ⊆ Annulus := by rintro _ ⟨p, _, rfl⟩; exact (phaseEquivAnnulus p).2
  -- Compact Γ ⊆ {1 < ‖z‖ < 2} has a uniform collar δ > 0: ∀ z ∈ Γ, 1 + δ ≤ ‖z‖ ≤ 2 - δ!
  obtain ⟨z_min, hz_min_mem, hz_min⟩ := hΓ_comp.exists_isMinOn hΓ_conn.nonempty continuous_norm.continuousOn
  obtain ⟨z_max, hz_max_mem, hz_max⟩ := hΓ_comp.exists_isMaxOn hΓ_conn.nonempty continuous_norm.continuousOn
  obtain ⟨δ, hδ_pos, hδ_le⟩ : ∃ δ : ℝ, 0 < δ ∧ δ < 1 / 2 ∧ ∀ z ∈ Γ, 1 + δ ≤ ‖z‖ ∧ ‖z‖ ≤ 2 - δ := by
    have h1 := (hΓ_sub hz_min_mem).1; have h2 := (hΓ_sub hz_max_mem).2
    refine ⟨min (min (‖z_min‖ - 1) (2 - ‖z_max‖)) (1 / 4),
      lt_min (lt_min (by linarith) (by linarith)) (by norm_num),
      lt_of_le_of_lt (min_le_right _ _) (by norm_num), fun z hz => ?_⟩
    have hm1 : min (min (‖z_min‖ - 1) (2 - ‖z_max‖)) (1 / 4) ≤ ‖z_min‖ - 1 :=
      (min_le_left _ _).trans (min_le_left _ _)
    have hm2 : min (min (‖z_min‖ - 1) (2 - ‖z_max‖)) (1 / 4) ≤ 2 - ‖z_max‖ :=
      (min_le_left _ _).trans (min_le_right _ _)
    have hmin_z : ‖z_min‖ ≤ ‖z‖ := hz_min hz
    have hmax_z : ‖z‖ ≤ ‖z_max‖ := hz_max hz
    exact ⟨by linarith, by linarith⟩
  -- Define closed curve γ : ℝ → ℂ parametrizing Γ with wind γ 0 = 1 and wind γ 3 = 0!
  let γ : ℝ → ℂ := fun t => Φ (e (t : BoundaryCircle))
  have hγ_cont : Continuous γ := hΦ_cont.comp (he_emb.continuous.comp QuotientAddGroup.continuous_mk)
  have hγ_closed : γ 1 = γ 0 := by
    dsimp only [γ]; congr 2; exact (coe_addCircle_eq_iff 1 0).mpr ⟨1, by ring⟩
  have hγ_mem : ∀ t, γ t ∈ Γ := fun t => ⟨e (t : BoundaryCircle), by dsimp only [C]; rw [← he_range]; exact mem_range_self _, rfl⟩
  have hγ_wind0 : wind γ 0 = 1 := by
    have hne0 : ∀ t ∈ Icc (0:ℝ) 1, γ t ≠ 0 := fun t _ h0 => by
      have h1 := (hΓ_sub (hγ_mem t)).1; rw [h0, norm_zero] at h1; linarith
    have hlift : ∀ t ∈ Icc (0:ℝ) 1, γ t - 0 = (‖γ t - 0‖ : ℂ) * Complex.exp (((2 * π * a t : ℝ) : ℂ) * Complex.I) := by
      intro t _
      rw [sub_zero]
      have hp_eq : (AddCircle.toCircle (e (t : BoundaryCircle)).first : ℂ) =
          Complex.exp (((2 * π * a t : ℝ) : ℂ) * Complex.I) := by
        rw [← ha_coe t, toCircle_coe_eq]; congr 1; push_cast; ring
      have hg := phaseGap_mem_Ioo (e (t : BoundaryCircle))
      have hγ_def : γ t = ((1 + phaseGap (e (t : BoundaryCircle)) : ℝ) : ℂ) *
          (AddCircle.toCircle (e (t : BoundaryCircle)).first : ℂ) := phaseEquivAnnulus_apply _
      rw [hγ_def, hp_eq, norm_mul, Complex.norm_real, Real.norm_of_nonneg (by linarith [hg.1]),
        norm_exp_ofReal_mul_I_eq, mul_one]
    rw [wind_eq_of_lift hγ_cont.continuousOn hne0 (continuous_const.mul ha_cont).continuousOn hlift]
    have hsh := ha_shift 0; simp only [zero_add] at hsh
    dsimp only [Pi.mul_apply]; rw [hsh]
    have hpi : 2 * π ≠ 0 := by positivity
    field_simp [hpi]; ring
  have hγ_wind3 : wind γ 3 = 0 := by
    refine wind_eq_zero_of_re_neg hγ_cont.continuousOn hγ_closed fun t _ => ?_
    have hlt := (hΓ_sub (hγ_mem t)).2
    have hre := (Complex.abs_re_le_norm (γ t)).trans hlt.le
    rw [Complex.sub_re, show (3 : ℂ).re = 3 from rfl]
    linarith [(abs_le.mp hre).2]
  -- Connected components K_in and K_out of Γᶜ containing 0 and 3!
  have h0_mem : (0 : ℂ) ∈ Γᶜ := fun h => by have := (hΓ_sub h).1; norm_num at this
  have h3_mem : (3 : ℂ) ∈ Γᶜ := fun h => by have := (hΓ_sub h).2; norm_num at this
  let K_in : Set ℂ := connectedComponentIn Γᶜ 0
  let K_out : Set ℂ := connectedComponentIn Γᶜ 3
  have hKin_conn : IsConnected K_in := isConnected_connectedComponentIn_iff.mpr h0_mem
  have hKout_conn : IsConnected K_out := isConnected_connectedComponentIn_iff.mpr h3_mem
  have hKin_open : IsOpen K_in := hΓ_closed.isOpen_compl.connectedComponentIn
  have hKout_open : IsOpen K_out := hΓ_closed.isOpen_compl.connectedComponentIn
  have hDisj_K : Disjoint K_in K_out := by
    rw [Set.disjoint_left]; intro z hz1 hz2
    have hdisj_in : ∀ w ∈ K_in, ∀ t ∈ Icc (0:ℝ) 1, γ t ≠ w := fun w hw t _ hEq =>
      connectedComponentIn_subset Γᶜ 0 hw (hEq ▸ hγ_mem t)
    have hdisj_out : ∀ w ∈ K_out, ∀ t ∈ Icc (0:ℝ) 1, γ t ≠ w := fun w hw t _ hEq =>
      connectedComponentIn_subset Γᶜ 3 hw (hEq ▸ hγ_mem t)
    have h1 : wind γ 0 = wind γ z := wind_const_on_connected hγ_cont.continuousOn hγ_closed
      hKin_conn hdisj_in (mem_connectedComponentIn h0_mem) hz1
    have h2 : wind γ 3 = wind γ z := wind_const_on_connected hγ_cont.continuousOn hγ_closed
      hKout_conn hdisj_out (mem_connectedComponentIn h3_mem) hz2
    linarith [hγ_wind0, hγ_wind3]
  -- Inner ball {‖z‖ < 1 + δ} ⊆ K_in and outer complement {‖z‖ > 2 - δ} ⊆ K_out!
  have hball_in : {z : ℂ | ‖z‖ < 1 + δ} ⊆ K_in := by
    have heq_b : {z : ℂ | ‖z‖ < 1 + δ} = Metric.ball (0 : ℂ) (1 + δ) := by ext z; simp
    have hconn : IsConnected {z : ℂ | ‖z‖ < 1 + δ} :=
      ⟨⟨0, by simp; linarith⟩, heq_b ▸ (convex_ball (0 : ℂ) (1 + δ)).isPreconnected⟩
    have hsub : {z : ℂ | ‖z‖ < 1 + δ} ⊆ Γᶜ := fun z hz hΓz => by
      have := (hδ_le.2 z hΓz).1; change ‖z‖ < 1 + δ at hz; linarith
    exact hconn.isPreconnected.subset_connectedComponentIn (by simp; linarith) hsub
  have hball_out : {z : ℂ | 2 - δ < ‖z‖} ⊆ K_out := by
    have hsub : {z : ℂ | 2 - δ < ‖z‖} ⊆ Γᶜ := fun z hz hΓz => by
      have := (hδ_le.2 z hΓz).2; change 2 - δ < ‖z‖ at hz; linarith
    have hpc : IsPathConnected {z : ℂ | 2 - δ < ‖z‖} := by
      refine ⟨3, by norm_num; linarith, fun z hz => ?_⟩
      change 2 - δ < ‖z‖ at hz
      have hz_pos : 0 < ‖z‖ := by linarith [hδ_le.1]
      have hrad : JoinedIn {w : ℂ | 2 - δ < ‖w‖} z (((3 : ℝ) / ‖z‖ : ℝ) • z) := by
        refine ⟨⟨⟨fun t : Icc (0:ℝ) 1 => (((1 - t.1) + t.1 * (3 / ‖z‖)) : ℝ) • z,
          ((continuous_const.sub continuous_subtype_val).add (continuous_subtype_val.mul continuous_const)).smul continuous_const⟩,
          by simp, by simp⟩, fun t => ?_⟩
        change 2 - δ < ‖(((1 - t.1) + t.1 * (3 / ‖z‖)) : ℝ) • z‖
        have hc_pos : 0 < (1 - t.1) + t.1 * (3 / ‖z‖) := by
          rcases eq_or_lt_of_le t.2.1 with h0 | hpos
          · rw [← h0]; norm_num
          · have : 0 < t.1 * (3 / ‖z‖) := mul_pos hpos (div_pos (by norm_num) hz_pos); linarith [t.2.2]
        rw [norm_smul, Real.norm_of_nonneg hc_pos.le]
        have h3 : (1 - t.1) * ‖z‖ + t.1 * 3 = ((1 - t.1) + t.1 * (3 / ‖z‖)) * ‖z‖ := by
          field_simp [hz_pos.ne']
        rw [← h3]
        have hlt : 2 - δ < 3 := by linarith
        nlinarith [t.2.1, t.2.2]
      have hcirc : JoinedIn {w : ℂ | 2 - δ < ‖w‖} 3 (((3 : ℝ) / ‖z‖ : ℝ) • z) := by
        refine ⟨⟨⟨fun t : Icc (0:ℝ) 1 => (3 : ℂ) * Complex.exp (((t.1 * z.arg : ℝ) : ℂ) * Complex.I),
          continuous_const.mul (Complex.continuous_exp.comp
            ((Complex.continuous_ofReal.comp (continuous_subtype_val.mul continuous_const)).mul continuous_const))⟩,
          by simp, ?_⟩, fun t => ?_⟩
        · change (3 : ℂ) * Complex.exp ((((1 : ℝ) * z.arg : ℝ) : ℂ) * Complex.I) = ((3 : ℝ) / ‖z‖ : ℝ) • z
          rw [one_mul, Complex.real_smul, Complex.ofReal_div]
          have h1 := complex_eq_norm_mul_exp_arg z
          have hne : (‖z‖ : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr hz_pos.ne'
          calc (3 : ℂ) * Complex.exp ((z.arg : ℂ) * Complex.I)
              = ((3 : ℂ) / (‖z‖ : ℂ)) * ((‖z‖ : ℂ) * Complex.exp ((z.arg : ℂ) * Complex.I)) := by field_simp [hne]
            _ = ((3 : ℂ) / (‖z‖ : ℂ)) * z := by rw [← h1]
        · change 2 - δ < ‖(3 : ℂ) * Complex.exp (((t.1 * z.arg : ℝ) : ℂ) * Complex.I)‖
          rw [norm_mul, Complex.norm_ofNat, norm_exp_ofReal_mul_I_eq, mul_one]; linarith
      exact hcirc.trans hrad.symm
    exact hpc.isConnected.isPreconnected.subset_connectedComponentIn (by norm_num; linarith) hsub
  -- KEY STEP: For EVERY connected component K of Γᶜ, frontier K = Γ!
  have hfront_eq : ∀ z0 ∈ Γᶜ, frontier (connectedComponentIn Γᶜ z0) = Γ := by
    intro z0 hz0
    let K := connectedComponentIn Γᶜ z0
    have hK_open : IsOpen K := hΓ_closed.isOpen_compl.connectedComponentIn
    have hK_sub : K ⊆ Γᶜ := connectedComponentIn_subset Γᶜ z0
    have hfront_sub : frontier K ⊆ Γ := fun w hw => by
      by_contra hnotΓ
      have hw_compl : w ∈ Γᶜ := hnotΓ
      -- w ∈ closure K ∩ Γᶜ and K is a connected component of open Γᶜ, hence closed in Γᶜ!
      have hK_closed_in : closure K ∩ Γᶜ ⊆ K := by
        intro y ⟨hy_cl, hy_c⟩
        have hKy_open : IsOpen (connectedComponentIn Γᶜ y) := hΓ_closed.isOpen_compl.connectedComponentIn
        obtain ⟨u, hu_y, hu_K⟩ := mem_closure_iff.mp hy_cl _ hKy_open (mem_connectedComponentIn hy_c)
        have hEq : connectedComponentIn Γᶜ y = K :=
          (connectedComponentIn_eq hu_y).trans (connectedComponentIn_eq hu_K).symm
        exact hEq ▸ mem_connectedComponentIn hy_c
      exact hw.2 (hK_open.interior_eq.symm ▸ hK_closed_in ⟨hw.1, hw_compl⟩)
    have hfront_ne : (frontier K).Nonempty := by
      by_contra hemp
      rw [not_nonempty_iff_eq_empty] at hemp
      have hK_cl : IsClosed K := by
        rw [← closure_eq_iff_isClosed]
        have h1 : closure K \ interior K = ∅ := hemp
        rw [hK_open.interior_eq, diff_eq_empty] at h1
        exact subset_antisymm h1 subset_closure
      have hclopen : IsClopen K := ⟨hK_cl, hK_open⟩
      rcases isClopen_iff.mp hclopen with h0 | huniv
      · have : z0 ∈ (∅ : Set ℂ) := h0 ▸ mem_connectedComponentIn hz0
        exact this
      · have hpΓ : Φ p0 ∈ Γ := ⟨p0, hself p0, rfl⟩
        exact hK_sub (huniv ▸ mem_univ (Φ p0)) hpΓ
    -- Show frontier K is open in Γ using the shrunk flat chart at every p ∈ C!
    have hfront_open_in : ∃ O : Set ℂ, IsOpen O ∧ frontier K = Γ ∩ O := by
      -- For every w ∈ frontier K, find an open ball/neighborhood O_w ⊆ ℂ such that Γ ∩ O_w ⊆ frontier K!
      have hloc : ∀ w ∈ frontier K, ∃ O : Set ℂ, IsOpen O ∧ w ∈ O ∧ Γ ∩ O ⊆ frontier K := by
        intro w hw
        obtain ⟨p, hpC, rfl⟩ := hfront_sub hw
        have hleaf_eq : leaf p = C := heq p0 p hpC
        obtain ⟨V, ψ, hV_open, hpV, hψ0, hψ_leaf⟩ := exists_flat_chart hself heq hwind hchart_all (p := p)
        -- Map V into ℂ via phaseEquivAnnulus!
        let OV : Set ℂ := Φ '' V
        have hOV_open : IsOpen OV := by
          have h1 : IsOpen (phaseEquivAnnulus '' V) := phaseEquivAnnulus.isOpenMap V hV_open
          have h2 : OV = Subtype.val '' (phaseEquivAnnulus '' V) := by
            ext z; simp only [OV, Φ, mem_image, exists_exists_and_eq_and]
          rw [h2]; exact isOpen_annulus.isOpenMap_subtype_val _ h1
        have hp_OV : Φ p ∈ OV := ⟨p, hpV, rfl⟩
        -- Upper and lower halves of OV \ Γ are connected!
        let f : ℝ × ℝ → ℂ := fun q => Φ (ψ q).1
        have hf_cont : Continuous f := hΦ_cont.comp (continuous_subtype_val.comp ψ.continuous)
        have hf_mem_Γ : ∀ q : ℝ × ℝ, f q ∈ Γ ↔ q.2 = 0 := fun q => by
          constructor
          · rintro ⟨p', hp'C, heq'⟩
            have hp'_eq : p' = (ψ q).1 := phaseEquivAnnulus.injective (Subtype.ext heq')
            rw [hp'_eq] at hp'C
            exact (hψ_leaf q.1 q.2).mp (hleaf_eq.symm ▸ hp'C)
          · intro h0; exact ⟨(ψ q).1, hleaf_eq ▸ (hψ_leaf q.1 q.2).mpr h0, rfl⟩
        have hpos_conn : IsConnected (f '' (univ ×ˢ Ioi (0 : ℝ))) :=
          (isConnected_univ.prod isConnected_Ioi).image f hf_cont.continuousOn
        have hneg_conn : IsConnected (f '' (univ ×ˢ Iio (0 : ℝ))) :=
          (isConnected_univ.prod isConnected_Iio).image f hf_cont.continuousOn
        have hpos_sub : f '' (univ ×ˢ Ioi (0 : ℝ)) ⊆ Γᶜ := by
          rintro _ ⟨q, hq, rfl⟩ hΓq; have h2 : (0 : ℝ) < q.2 := hq.2; linarith [(hf_mem_Γ q).mp hΓq]
        have hneg_sub : f '' (univ ×ˢ Iio (0 : ℝ)) ⊆ Γᶜ := by
          rintro _ ⟨q, hq, rfl⟩ hΓq; have h2 : q.2 < (0 : ℝ) := hq.2; linarith [(hf_mem_Γ q).mp hΓq]
        -- Since Φ p ∈ frontier K ⊆ closure K and OV is open containing Φ p, OV meets K!
        obtain ⟨u, hu_OV, hu_K⟩ := mem_closure_iff.mp hw.1 OV hOV_open hp_OV
        obtain ⟨p', hp'V, rfl⟩ := hu_OV
        set q := ψ.symm ⟨p', hp'V⟩
        have hfq : f q = Φ p' := by simp [f, q]
        have hq2_ne : q.2 ≠ 0 := fun h0 => hK_sub hu_K (hfq ▸ (hf_mem_Γ q).mpr h0)
        -- Either upper half ⊆ K or lower half ⊆ K!
        have hhalf_sub : f '' (univ ×ˢ Ioi (0 : ℝ)) ⊆ K ∨ f '' (univ ×ˢ Iio (0 : ℝ)) ⊆ K := by
          have hEq : K = connectedComponentIn Γᶜ (Φ p') := connectedComponentIn_eq hu_K
          rcases lt_or_gt_of_ne hq2_ne with hlt | hgt
          · right
            have hmem : Φ p' ∈ f '' (univ ×ˢ Iio (0 : ℝ)) := ⟨q, ⟨trivial, hlt⟩, hfq⟩
            rw [hEq]; exact hneg_conn.isPreconnected.subset_connectedComponentIn hmem hneg_sub
          · left
            have hmem : Φ p' ∈ f '' (univ ×ˢ Ioi (0 : ℝ)) := ⟨q, ⟨trivial, hgt⟩, hfq⟩
            rw [hEq]; exact hpos_conn.isPreconnected.subset_connectedComponentIn hmem hpos_sub
        refine ⟨OV, hOV_open, hp_OV, fun z ⟨hzΓ, hzOV⟩ => ?_⟩
        obtain ⟨p1, hp1V, rfl⟩ := hzOV
        set q1 := ψ.symm ⟨p1, hp1V⟩
        have hfq1 : f q1 = Φ p1 := by simp [f, q1]
        have hq1_0 : q1.2 = 0 := (hf_mem_Γ q1).mp (hfq1.symm ▸ hzΓ)
        refine ⟨?_, fun hint => hK_sub (interior_subset hint) hzΓ⟩
        -- Φ p1 = f (q1.1, 0) is limit of f (q1.1, ± 1/(n+1)) ∈ K!
        rcases hhalf_sub with hsub | hsub
        · have hlim : Tendsto (fun n : ℕ => f (q1.1, 1 / ((n : ℝ) + 1))) atTop (𝓝 (f (q1.1, 0))) :=
            hf_cont.continuousAt.tendsto.comp (tendsto_const_nhds.prodMk_nhds tendsto_one_div_add_atTop_nhds_zero_nat)
          rw [show (q1.1, (0 : ℝ)) = q1 from Prod.ext rfl hq1_0.symm, hfq1] at hlim
          exact mem_closure_of_tendsto hlim (Eventually.of_forall fun n =>
            hsub ⟨(q1.1, 1 / ((n : ℝ) + 1)), ⟨trivial, div_pos one_pos (add_pos_of_nonneg_of_pos (Nat.cast_nonneg n) one_pos)⟩, rfl⟩)
        · have hlim : Tendsto (fun n : ℕ => f (q1.1, -(1 / ((n : ℝ) + 1)))) atTop (𝓝 (f (q1.1, 0))) := by
            have h0 : Tendsto (fun n : ℕ => -(1 / ((n : ℝ) + 1))) atTop (𝓝 (0 : ℝ)) := by
              simpa using (tendsto_one_div_add_atTop_nhds_zero_nat (𝕜 := ℝ)).neg
            exact hf_cont.continuousAt.tendsto.comp (tendsto_const_nhds.prodMk_nhds h0)
          rw [show (q1.1, (0 : ℝ)) = q1 from Prod.ext rfl hq1_0.symm, hfq1] at hlim
          exact mem_closure_of_tendsto hlim (Eventually.of_forall fun n =>
            hsub ⟨(q1.1, -(1 / ((n : ℝ) + 1))), ⟨trivial, neg_lt_zero.mpr (div_pos one_pos (add_pos_of_nonneg_of_pos (Nat.cast_nonneg n) one_pos))⟩, rfl⟩)
      let O : Set ℂ := ⋃ (w : ℂ) (hw : w ∈ frontier K), (hloc w hw).choose
      have hO_open : IsOpen O := isOpen_iUnion fun w => isOpen_iUnion fun hw => (hloc w hw).choose_spec.1
      refine ⟨O, hO_open, ?_⟩
      ext z; simp only [O, mem_inter_iff, mem_iUnion]
      constructor
      · intro hz; exact ⟨hfront_sub hz, z, hz, (hloc z hz).choose_spec.2.1⟩
      · rintro ⟨hzΓ, w, hw, hzO⟩; exact (hloc w hw).choose_spec.2.2 ⟨hzΓ, hzO⟩
    obtain ⟨O, hO_open, hO_eq⟩ := hfront_open_in
    -- frontier K is nonempty, closed, and relatively open in connected Γ ⇒ frontier K = Γ!
    refine subset_antisymm hfront_sub ?_
    by_contra hnot
    obtain ⟨w, hwΓ, hwnot⟩ := not_subset.mp hnot
    have hcov : Γ ⊆ O ∪ (frontier K)ᶜ := fun z hz => by
      by_cases h : z ∈ frontier K
      · exact Or.inl (hO_eq ▸ h |>.2)
      · exact Or.inr h
    have hdisj_int : Γ ∩ (O ∩ (frontier K)ᶜ) = ∅ := by
      ext z; simp only [mem_inter_iff, mem_compl_iff, mem_empty_iff_false, iff_false]
      rintro ⟨hzΓ, hzO, hnotf⟩; exact hnotf (hO_eq ▸ ⟨hzΓ, hzO⟩)
    obtain ⟨w1, hw1⟩ := hfront_ne
    have h1 : (Γ ∩ O).Nonempty := ⟨w1, hO_eq ▸ hw1⟩
    have h2 : (Γ ∩ (frontier K)ᶜ).Nonempty := ⟨w, hwΓ, hwnot⟩
    have h3 := hΓ_conn.isPreconnected O (frontier K)ᶜ hO_open isClosed_frontier.isOpen_compl hcov h1 h2
    rw [hdisj_int] at h3; exact h3.ne_empty rfl
  -- Now deduce Γᶜ = K_in ∪ K_out using a single flat chart at p0!
  have hcompl_eq : Γᶜ = K_in ∪ K_out := by
    refine subset_antisymm ?_ (union_subset (connectedComponentIn_subset Γᶜ 0) (connectedComponentIn_subset Γᶜ 3))
    obtain ⟨V, ψ, hV_open, hp0V, hψ0, hψ_leaf⟩ := exists_flat_chart hself heq hwind hchart_all (p := p0)
    let OV : Set ℂ := Φ '' V
    have hOV_open : IsOpen OV := by
      have h1 : IsOpen (phaseEquivAnnulus '' V) := phaseEquivAnnulus.isOpenMap V hV_open
      have h2 : OV = Subtype.val '' (phaseEquivAnnulus '' V) := by
        ext z; simp only [OV, Φ, mem_image, exists_exists_and_eq_and]
      rw [h2]; exact isOpen_annulus.isOpenMap_subtype_val _ h1
    have hp0_OV : Φ p0 ∈ OV := ⟨p0, hp0V, rfl⟩
    let f : ℝ × ℝ → ℂ := fun q => Φ (ψ q).1
    have hf_cont : Continuous f := hΦ_cont.comp (continuous_subtype_val.comp ψ.continuous)
    have hf_mem_Γ : ∀ q : ℝ × ℝ, f q ∈ Γ ↔ q.2 = 0 := fun q => by
      constructor
      · rintro ⟨p', hp'C, heq'⟩
        have hp'_eq : p' = (ψ q).1 := phaseEquivAnnulus.injective (Subtype.ext heq')
        exact (hψ_leaf q.1 q.2).mp (hp'_eq ▸ hp'C)
      · intro h0; exact ⟨(ψ q).1, (hψ_leaf q.1 q.2).mpr h0, rfl⟩
    let Spos : Set ℂ := f '' (univ ×ˢ Ioi (0 : ℝ))
    let Sneg : Set ℂ := f '' (univ ×ˢ Iio (0 : ℝ))
    have hpos_conn : IsConnected Spos := (isConnected_univ.prod isConnected_Ioi).image f hf_cont.continuousOn
    have hneg_conn : IsConnected Sneg := (isConnected_univ.prod isConnected_Iio).image f hf_cont.continuousOn
    have hpos_sub : Spos ⊆ Γᶜ := by
      rintro _ ⟨q, hq, rfl⟩ hΓq; have h2 : (0 : ℝ) < q.2 := hq.2; linarith [(hf_mem_Γ q).mp hΓq]
    have hneg_sub : Sneg ⊆ Γᶜ := by
      rintro _ ⟨q, hq, rfl⟩ hΓq; have h2 : q.2 < (0 : ℝ) := hq.2; linarith [(hf_mem_Γ q).mp hΓq]
    -- Helper: every component K of Γᶜ contains either Spos or Sneg!
    have hcomp_contains : ∀ z0 ∈ Γᶜ, Spos ⊆ connectedComponentIn Γᶜ z0 ∨ Sneg ⊆ connectedComponentIn Γᶜ z0 := by
      intro z0 hz0
      have hp0_fr : Φ p0 ∈ frontier (connectedComponentIn Γᶜ z0) := (hfront_eq z0 hz0).symm ▸ ⟨p0, hself p0, rfl⟩
      obtain ⟨u, hu_OV, hu_K⟩ := mem_closure_iff.mp hp0_fr.1 OV hOV_open hp0_OV
      obtain ⟨p', hp'V, rfl⟩ := hu_OV
      set q := ψ.symm ⟨p', hp'V⟩
      have hfq : f q = Φ p' := by simp [f, q]
      have hq2_ne : q.2 ≠ 0 := fun h0 => connectedComponentIn_subset Γᶜ z0 hu_K (hfq ▸ (hf_mem_Γ q).mpr h0)
      have hEq : connectedComponentIn Γᶜ z0 = connectedComponentIn Γᶜ (Φ p') := connectedComponentIn_eq hu_K
      rcases lt_or_gt_of_ne hq2_ne with hlt | hgt
      · right; rw [hEq]; exact hneg_conn.isPreconnected.subset_connectedComponentIn ⟨q, ⟨trivial, hlt⟩, hfq⟩ hneg_sub
      · left; rw [hEq]; exact hpos_conn.isPreconnected.subset_connectedComponentIn ⟨q, ⟨trivial, hgt⟩, hfq⟩ hpos_sub
    have hKin_half := hcomp_contains 0 h0_mem
    have hKout_half := hcomp_contains 3 h3_mem
    intro z hz
    have hz_half := hcomp_contains z hz
    rcases hz_half with hzp | hzn
    · rcases hKin_half with h1 | h1
      · left
        have hmem : f (0, 1) ∈ connectedComponentIn Γᶜ z := hzp ⟨(0, 1), ⟨trivial, zero_lt_one⟩, rfl⟩
        have hmem2 : f (0, 1) ∈ K_in := h1 ⟨(0, 1), ⟨trivial, zero_lt_one⟩, rfl⟩
        have hEq : connectedComponentIn Γᶜ z = K_in :=
          (connectedComponentIn_eq hmem).trans (connectedComponentIn_eq hmem2).symm
        exact hEq ▸ mem_connectedComponentIn hz
      · rcases hKout_half with h2 | h2
        · right
          have hmem : f (0, 1) ∈ connectedComponentIn Γᶜ z := hzp ⟨(0, 1), ⟨trivial, zero_lt_one⟩, rfl⟩
          have hmem2 : f (0, 1) ∈ K_out := h2 ⟨(0, 1), ⟨trivial, zero_lt_one⟩, rfl⟩
          have hEq : connectedComponentIn Γᶜ z = K_out :=
            (connectedComponentIn_eq hmem).trans (connectedComponentIn_eq hmem2).symm
          exact hEq ▸ mem_connectedComponentIn hz
        · exfalso
          exact Set.disjoint_left.mp hDisj_K (h1 ⟨(0, -1), ⟨trivial, by norm_num⟩, rfl⟩)
            (h2 ⟨(0, -1), ⟨trivial, by norm_num⟩, rfl⟩)
    · rcases hKin_half with h1 | h1
      · rcases hKout_half with h2 | h2
        · exfalso
          exact Set.disjoint_left.mp hDisj_K (h1 ⟨(0, 1), ⟨trivial, zero_lt_one⟩, rfl⟩)
            (h2 ⟨(0, 1), ⟨trivial, zero_lt_one⟩, rfl⟩)
        · right
          have hmem : f (0, -1) ∈ connectedComponentIn Γᶜ z := hzn ⟨(0, -1), ⟨trivial, by norm_num⟩, rfl⟩
          have hmem2 : f (0, -1) ∈ K_out := h2 ⟨(0, -1), ⟨trivial, by norm_num⟩, rfl⟩
          have hEq : connectedComponentIn Γᶜ z = K_out :=
            (connectedComponentIn_eq hmem).trans (connectedComponentIn_eq hmem2).symm
          exact hEq ▸ mem_connectedComponentIn hz
      · left
        have hmem : f (0, -1) ∈ connectedComponentIn Γᶜ z := hzn ⟨(0, -1), ⟨trivial, by norm_num⟩, rfl⟩
        have hmem2 : f (0, -1) ∈ K_in := h1 ⟨(0, -1), ⟨trivial, by norm_num⟩, rfl⟩
        have hEq : connectedComponentIn Γᶜ z = K_in :=
          (connectedComponentIn_eq hmem).trans (connectedComponentIn_eq hmem2).symm
        exact hEq ▸ mem_connectedComponentIn hz
  -- Pull back K_in ∩ Annulus and K_out ∩ Annulus to Phase!
  let U_minus : Set Phase := Φ ⁻¹' K_in
  let U_plus : Set Phase := Φ ⁻¹' K_out
  have hUm_open : IsOpen U_minus := hKin_open.preimage hΦ_cont
  have hUp_open : IsOpen U_plus := hKout_open.preimage hΦ_cont
  have hDisj_U : Disjoint U_minus U_plus := hDisj_K.preimage Φ
  have hUnion_U : U_minus ∪ U_plus = Cᶜ := by
    ext p; simp only [U_minus, U_plus, mem_union, mem_preimage, mem_compl_iff]
    constructor
    · rintro (h | h) hpC
      · exact connectedComponentIn_subset Γᶜ 0 h ⟨p, hpC, rfl⟩
      · exact connectedComponentIn_subset Γᶜ 3 h ⟨p, hpC, rfl⟩
    · intro hnotC
      have hnotΓ : Φ p ∈ Γᶜ := fun ⟨p', hp'C, hEq⟩ =>
        hnotC (phaseEquivAnnulus.injective (Subtype.ext hEq) ▸ hp'C)
      have hmem : Φ p ∈ K_in ∪ K_out := hcompl_eq ▸ hnotΓ
      exact hmem
  -- Show U_minus and U_plus are connected!
  have hnorm_in : ‖((1 + δ / 2 : ℝ) : ℂ)‖ = 1 + δ / 2 := by
    rw [Complex.norm_real, Real.norm_of_nonneg (by linarith)]
  have hnorm_out : ‖((2 - δ / 2 : ℝ) : ℂ)‖ = 2 - δ / 2 := by
    rw [Complex.norm_real, Real.norm_of_nonneg (by linarith [hδ_le.1])]
  have hUm_conn : IsConnected U_minus := by
    have hKA_conn : IsConnected (K_in ∩ Annulus) := by
      have hne_KA : (K_in ∩ Annulus).Nonempty :=
        ⟨((1 + δ / 2 : ℝ) : ℂ), hball_in (by change ‖((1 + δ / 2 : ℝ) : ℂ)‖ < 1 + δ; rw [hnorm_in]; linarith),
          by change 1 < ‖((1 + δ / 2 : ℝ) : ℂ)‖ ∧ ‖((1 + δ / 2 : ℝ) : ℂ)‖ < 2; rw [hnorm_in]; constructor <;> linarith [hδ_le.1]⟩
      refine ⟨hne_KA, ?_⟩
      intro O1 O2 hO1 hO2 hcov h1ne h2ne
      have hring_conn : IsConnected {z : ℂ | 1 < ‖z‖ ∧ ‖z‖ < 1 + δ} := by
        refine ⟨⟨((1 + δ / 2 : ℝ) : ℂ), by change 1 < ‖((1 + δ / 2 : ℝ) : ℂ)‖ ∧ ‖((1 + δ / 2 : ℝ) : ℂ)‖ < 1 + δ; rw [hnorm_in]; constructor <;> linarith⟩, ?_⟩
        have hpc : IsPathConnected {z : ℂ | 1 < ‖z‖ ∧ ‖z‖ < 1 + δ} := by
          refine ⟨((1 + δ / 2 : ℝ) : ℂ), by change 1 < ‖((1 + δ / 2 : ℝ) : ℂ)‖ ∧ ‖((1 + δ / 2 : ℝ) : ℂ)‖ < 1 + δ; rw [hnorm_in]; constructor <;> linarith, fun z hz => ?_⟩
          have hz_pos : 0 < ‖z‖ := by linarith [hz.1]
          have hrad : JoinedIn {w : ℂ | 1 < ‖w‖ ∧ ‖w‖ < 1 + δ} z ((((1 + δ / 2) / ‖z‖ : ℝ)) • z) := by
            refine ⟨⟨⟨fun t : Icc (0:ℝ) 1 => (((1 - t.1) + t.1 * ((1 + δ / 2) / ‖z‖)) : ℝ) • z,
              ((continuous_const.sub continuous_subtype_val).add (continuous_subtype_val.mul continuous_const)).smul continuous_const⟩,
              by simp, by simp⟩, fun t => ?_⟩
            change 1 < ‖(((1 - t.1) + t.1 * ((1 + δ / 2) / ‖z‖)) : ℝ) • z‖ ∧ ‖(((1 - t.1) + t.1 * ((1 + δ / 2) / ‖z‖)) : ℝ) • z‖ < 1 + δ
            have hc_pos : 0 < (1 - t.1) + t.1 * ((1 + δ / 2) / ‖z‖) := by
              rcases eq_or_lt_of_le t.2.1 with h0 | hpos
              · rw [← h0]; norm_num
              · have : 0 < t.1 * ((1 + δ / 2) / ‖z‖) := mul_pos hpos (div_pos (by linarith) hz_pos)
                linarith [t.2.2]
            rw [norm_smul, Real.norm_of_nonneg hc_pos.le]
            have h3 : (1 - t.1) * ‖z‖ + t.1 * (1 + δ / 2) = ((1 - t.1) + t.1 * ((1 + δ / 2) / ‖z‖)) * ‖z‖ := by
              field_simp [hz_pos.ne']
            rw [← h3]; constructor <;> nlinarith [t.2.1, t.2.2, hz.1, hz.2]
          have hcirc : JoinedIn {w : ℂ | 1 < ‖w‖ ∧ ‖w‖ < 1 + δ} ((1 + δ / 2 : ℝ) : ℂ) ((((1 + δ / 2) / ‖z‖ : ℝ)) • z) := by
            refine ⟨⟨⟨fun t : Icc (0:ℝ) 1 => ((1 + δ / 2 : ℝ) : ℂ) * Complex.exp (((t.1 * z.arg : ℝ) : ℂ) * Complex.I),
              continuous_const.mul (Complex.continuous_exp.comp
                ((Complex.continuous_ofReal.comp (continuous_subtype_val.mul continuous_const)).mul continuous_const))⟩,
              by simp, ?_⟩, fun t => ?_⟩
            · change ((1 + δ / 2 : ℝ) : ℂ) * Complex.exp ((((1 : ℝ) * z.arg : ℝ) : ℂ) * Complex.I) = (((1 + δ / 2) / ‖z‖ : ℝ)) • z
              rw [one_mul, Complex.real_smul, Complex.ofReal_div]
              have h1 := complex_eq_norm_mul_exp_arg z
              have hne : (‖z‖ : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr hz_pos.ne'
              calc ((1 + δ / 2 : ℝ) : ℂ) * Complex.exp ((z.arg : ℂ) * Complex.I)
                  = (((1 + δ / 2 : ℝ) : ℂ) / (‖z‖ : ℂ)) * ((‖z‖ : ℂ) * Complex.exp ((z.arg : ℂ) * Complex.I)) := by
                      field_simp [hne]
                _ = (((1 + δ / 2 : ℝ) : ℂ) / (‖z‖ : ℂ)) * z := by rw [← h1]
            · change 1 < ‖((1 + δ / 2 : ℝ) : ℂ) * Complex.exp (((t.1 * z.arg : ℝ) : ℂ) * Complex.I)‖ ∧
                ‖((1 + δ / 2 : ℝ) : ℂ) * Complex.exp (((t.1 * z.arg : ℝ) : ℂ) * Complex.I)‖ < 1 + δ
              rw [norm_mul, hnorm_in, norm_exp_ofReal_mul_I_eq, mul_one]
              exact ⟨by linarith, by linarith⟩
          exact hcirc.trans hrad.symm
        exact hpc.isConnected.isPreconnected
      have hring_sub : {z : ℂ | 1 < ‖z‖ ∧ ‖z‖ < 1 + δ} ⊆ K_in ∩ Annulus := fun z hz =>
        ⟨hball_in hz.2, ⟨hz.1, by linarith [hz.2, hδ_le.1]⟩⟩
      by_contra hdisj_O
      rw [not_nonempty_iff_eq_empty] at hdisj_O
      have hring_one : {z : ℂ | 1 < ‖z‖ ∧ ‖z‖ < 1 + δ} ⊆ O1 ∨ {z : ℂ | 1 < ‖z‖ ∧ ‖z‖ < 1 + δ} ⊆ O2 := by
        by_contra hneither; push Not at hneither
        obtain ⟨z1, hz1r, hz1n⟩ := not_subset.mp hneither.1
        obtain ⟨z2, hz2r, hz2n⟩ := not_subset.mp hneither.2
        have hz1_O2 : z1 ∈ O2 := (hcov (hring_sub hz1r)).resolve_left hz1n
        have hz2_O1 : z2 ∈ O1 := (hcov (hring_sub hz2r)).resolve_right hz2n
        have hmeet := hring_conn.isPreconnected O1 O2 hO1 hO2 (hring_sub.trans hcov) ⟨z2, hz2r, hz2_O1⟩ ⟨z1, hz1r, hz1_O2⟩
        obtain ⟨w, hwr, hwO⟩ := hmeet
        have : w ∈ (K_in ∩ Annulus) ∩ (O1 ∩ O2) := ⟨hring_sub hwr, hwO⟩
        rw [hdisj_O] at this; exact this
      have hKin_sub_lt2 : K_in ⊆ {z : ℂ | ‖z‖ < 2} := fun z hz => by
        change ‖z‖ < 2
        by_contra hge; push Not at hge
        have hz_out : z ∈ K_out := hball_out (by change 2 - δ < ‖z‖; linarith [hδ_le.1])
        exact Set.disjoint_left.mp hDisj_K hz hz_out
      rcases hring_one with hsub1 | hsub2
      · let O1' := O1 ∪ {z : ℂ | ‖z‖ < 1 + δ}
        let O2' := O2 ∩ {z : ℂ | 1 < ‖z‖}
        have hcov' : K_in ⊆ O1' ∪ O2' := fun z hz => by
          by_cases h1 : 1 < ‖z‖
          · rcases hcov ⟨hz, h1, hKin_sub_lt2 hz⟩ with ho1 | ho2
            · exact Or.inl (Or.inl ho1)
            · exact Or.inr ⟨ho2, h1⟩
          · exact Or.inl (Or.inr (by change ‖z‖ < 1 + δ; linarith))
        have hdisj' : K_in ∩ (O1' ∩ O2') = ∅ := by
          ext z; simp only [O1', O2', mem_inter_iff, mem_union, mem_ofPred_eq, mem_empty_iff_false, iff_false]
          rintro ⟨hzK, h1, ho2, hgt1⟩
          rcases h1 with ho1 | hlt
          · have : z ∈ (K_in ∩ Annulus) ∩ (O1 ∩ O2) := ⟨⟨hzK, hgt1, hKin_sub_lt2 hzK⟩, ho1, ho2⟩
            rw [hdisj_O] at this; exact this
          · have : z ∈ (K_in ∩ Annulus) ∩ (O1 ∩ O2) := ⟨⟨hzK, hgt1, hKin_sub_lt2 hzK⟩, hsub1 ⟨hgt1, hlt⟩, ho2⟩
            rw [hdisj_O] at this; exact this
        obtain ⟨w1, ⟨hw1K, _⟩, hw1O⟩ := h1ne
        obtain ⟨w2, ⟨hw2K, hw2A⟩, hw2O⟩ := h2ne
        have hmeet := hKin_conn.isPreconnected O1' O2'
          (hO1.union (isOpen_lt continuous_norm continuous_const))
          (hO2.inter (isOpen_lt continuous_const continuous_norm))
          hcov' ⟨w1, hw1K, Or.inl hw1O⟩ ⟨w2, hw2K, hw2O, hw2A.1⟩
        rw [hdisj'] at hmeet; exact hmeet.ne_empty rfl
      · let O1' := O1 ∩ {z : ℂ | 1 < ‖z‖}
        let O2' := O2 ∪ {z : ℂ | ‖z‖ < 1 + δ}
        have hcov' : K_in ⊆ O1' ∪ O2' := fun z hz => by
          by_cases h1 : 1 < ‖z‖
          · rcases hcov ⟨hz, h1, hKin_sub_lt2 hz⟩ with ho1 | ho2
            · exact Or.inl ⟨ho1, h1⟩
            · exact Or.inr (Or.inl ho2)
          · exact Or.inr (Or.inr (by change ‖z‖ < 1 + δ; linarith))
        have hdisj' : K_in ∩ (O1' ∩ O2') = ∅ := by
          ext z; simp only [O1', O2', mem_inter_iff, mem_union, mem_ofPred_eq, mem_empty_iff_false, iff_false]
          rintro ⟨hzK, ⟨ho1, hgt1⟩, h2⟩
          rcases h2 with ho2 | hlt
          · have : z ∈ (K_in ∩ Annulus) ∩ (O1 ∩ O2) := ⟨⟨hzK, hgt1, hKin_sub_lt2 hzK⟩, ho1, ho2⟩
            rw [hdisj_O] at this; exact this
          · have : z ∈ (K_in ∩ Annulus) ∩ (O1 ∩ O2) := ⟨⟨hzK, hgt1, hKin_sub_lt2 hzK⟩, ho1, hsub2 ⟨hgt1, hlt⟩⟩
            rw [hdisj_O] at this; exact this
        obtain ⟨w1, ⟨hw1K, hw1A⟩, hw1O⟩ := h1ne
        obtain ⟨w2, ⟨hw2K, _⟩, hw2O⟩ := h2ne
        have hmeet := hKin_conn.isPreconnected O1' O2'
          (hO1.inter (isOpen_lt continuous_const continuous_norm))
          (hO2.union (isOpen_lt continuous_norm continuous_const))
          hcov' ⟨w1, hw1K, hw1O, hw1A.1⟩ ⟨w2, hw2K, Or.inl hw2O⟩
        rw [hdisj'] at hmeet; exact hmeet.ne_empty rfl
    have heq_img : U_minus = phaseEquivAnnulus.symm '' (Subtype.val ⁻¹' (K_in ∩ Annulus)) := by
      ext p; simp only [U_minus, mem_preimage, mem_image, Subtype.exists]
      constructor
      · intro hp; exact ⟨Φ p, (phaseEquivAnnulus p).2, ⟨hp, (phaseEquivAnnulus p).2⟩, phaseEquivAnnulus.symm_apply_apply p⟩
      · rintro ⟨z, hzA, ⟨hzK, _⟩, rfl⟩
        change (phaseEquivAnnulus (phaseEquivAnnulus.symm ⟨z, hzA⟩)).1 ∈ K_in
        rwa [phaseEquivAnnulus.apply_symm_apply]
    have hsub_conn : IsConnected (Subtype.val ⁻¹' (K_in ∩ Annulus) : Set Annulus) := by
      refine ⟨⟨⟨((1 + δ / 2 : ℝ) : ℂ), by change 1 < ‖((1 + δ / 2 : ℝ) : ℂ)‖ ∧ ‖((1 + δ / 2 : ℝ) : ℂ)‖ < 2; rw [hnorm_in]; constructor <;> linarith [hδ_le.1]⟩,
        hball_in (by change ‖((1 + δ / 2 : ℝ) : ℂ)‖ < 1 + δ; rw [hnorm_in]; linarith),
        by change 1 < ‖((1 + δ / 2 : ℝ) : ℂ)‖ ∧ ‖((1 + δ / 2 : ℝ) : ℂ)‖ < 2; rw [hnorm_in]; constructor <;> linarith [hδ_le.1]⟩, ?_⟩
      intro O1 O2 hO1 hO2 hcov h1ne h2ne
      rw [isOpen_induced_iff] at hO1 hO2
      obtain ⟨V1, hV1, rfl⟩ := hO1
      obtain ⟨V2, hV2, rfl⟩ := hO2
      have hcov' : K_in ∩ Annulus ⊆ V1 ∪ V2 := fun z hz => hcov (a := ⟨z, hz.2⟩) hz
      obtain ⟨u1, hu1S, hu1V⟩ := h1ne
      obtain ⟨u2, hu2S, hu2V⟩ := h2ne
      obtain ⟨w, hwS, hw1, hw2⟩ := hKA_conn.isPreconnected V1 V2 hV1 hV2 hcov' ⟨u1.1, hu1S, hu1V⟩ ⟨u2.1, hu2S, hu2V⟩
      exact ⟨⟨w, hwS.2⟩, hwS, hw1, hw2⟩
    rw [heq_img]; exact hsub_conn.image phaseEquivAnnulus.symm phaseEquivAnnulus.symm.continuous.continuousOn
  have hUp_conn : IsConnected U_plus := by
    have hKout_sub_gt1 : K_out ⊆ {z : ℂ | 1 < ‖z‖} := fun z hz => by
      change 1 < ‖z‖
      by_contra hle; push Not at hle
      exact Set.disjoint_left.mp hDisj_K (hball_in (by change ‖z‖ < 1 + δ; linarith)) hz
    let ρ : ℂ → ℂ := fun z => (min ‖z‖ (2 - δ / 2) / ‖z‖) • z
    have hρ_cont : ContinuousOn ρ K_out := fun z hz => by
      have hz_ne : ‖z‖ ≠ 0 := (lt_trans zero_lt_one (hKout_sub_gt1 hz)).ne'
      have h1 : ContinuousAt (fun w : ℂ => min ‖w‖ (2 - δ / 2) / ‖w‖) z :=
        (continuous_norm.min continuous_const).continuousAt.div continuous_norm.continuousAt hz_ne
      exact h1.continuousWithinAt.smul continuousWithinAt_id
    have hρ_img : ρ '' K_out = K_out ∩ {z : ℂ | ‖z‖ ≤ 2 - δ / 2} := by
      ext w; simp only [mem_image, mem_inter_iff, mem_ofPred_eq]
      constructor
      · rintro ⟨z, hzK, rfl⟩
        have hz_pos : 0 < ‖z‖ := lt_trans zero_lt_one (hKout_sub_gt1 hzK)
        have hmin_pos : 0 < min ‖z‖ (2 - δ / 2) := lt_min hz_pos (by linarith [hδ_le.1])
        have hnorm_ρ : ‖ρ z‖ = min ‖z‖ (2 - δ / 2) := by
          dsimp only [ρ]
          rw [norm_smul, Real.norm_of_nonneg (div_nonneg hmin_pos.le hz_pos.le),
            div_mul_cancel₀ _ hz_pos.ne']
        refine ⟨?_, hnorm_ρ ▸ min_le_right _ _⟩
        by_cases hle : ‖z‖ ≤ 2 - δ / 2
        · have hρz : ρ z = z := by dsimp only [ρ]; rw [min_eq_left hle, div_self hz_pos.ne', one_smul]
          rwa [hρz]
        · exact hball_out (by change 2 - δ < ‖ρ z‖; rw [hnorm_ρ, min_eq_right (le_of_not_ge hle)]; linarith)
      · rintro ⟨hwK, hwle⟩
        have hw_pos : 0 < ‖w‖ := lt_trans zero_lt_one (hKout_sub_gt1 hwK)
        refine ⟨w, hwK, ?_⟩
        dsimp only [ρ]; rw [min_eq_left hwle, div_self hw_pos.ne', one_smul]
    have hAout_conn : IsConnected {z : ℂ | 2 - δ < ‖z‖ ∧ ‖z‖ < 2} := by
      have hpc : IsPathConnected {z : ℂ | 2 - δ < ‖z‖ ∧ ‖z‖ < 2} := by
        refine ⟨((2 - δ / 2 : ℝ) : ℂ), by change 2 - δ < ‖((2 - δ / 2 : ℝ) : ℂ)‖ ∧ ‖((2 - δ / 2 : ℝ) : ℂ)‖ < 2; rw [hnorm_out]; constructor <;> linarith [hδ_le.1], fun z hz => ?_⟩
        have hz_pos : 0 < ‖z‖ := by linarith [hz.1, hδ_le.1]
        have hrad : JoinedIn {w : ℂ | 2 - δ < ‖w‖ ∧ ‖w‖ < 2} z ((((2 - δ / 2) / ‖z‖ : ℝ)) • z) := by
          refine ⟨⟨⟨fun t : Icc (0:ℝ) 1 => (((1 - t.1) + t.1 * ((2 - δ / 2) / ‖z‖)) : ℝ) • z,
            ((continuous_const.sub continuous_subtype_val).add (continuous_subtype_val.mul continuous_const)).smul continuous_const⟩,
            by simp, by simp⟩, fun t => ?_⟩
          change 2 - δ < ‖(((1 - t.1) + t.1 * ((2 - δ / 2) / ‖z‖)) : ℝ) • z‖ ∧ ‖(((1 - t.1) + t.1 * ((2 - δ / 2) / ‖z‖)) : ℝ) • z‖ < 2
          have hc_pos : 0 < (1 - t.1) + t.1 * ((2 - δ / 2) / ‖z‖) := by
            rcases eq_or_lt_of_le t.2.1 with h0 | hpos
            · rw [← h0]; norm_num
            · have : 0 < t.1 * ((2 - δ / 2) / ‖z‖) := mul_pos hpos (div_pos (by linarith [hδ_le.1]) hz_pos)
              linarith [t.2.2]
          rw [norm_smul, Real.norm_of_nonneg hc_pos.le]
          have h3 : (1 - t.1) * ‖z‖ + t.1 * (2 - δ / 2) = ((1 - t.1) + t.1 * ((2 - δ / 2) / ‖z‖)) * ‖z‖ := by
            field_simp [hz_pos.ne']
          rw [← h3]; constructor <;> nlinarith [t.2.1, t.2.2, hz.1, hz.2]
        have hcirc : JoinedIn {w : ℂ | 2 - δ < ‖w‖ ∧ ‖w‖ < 2} ((2 - δ / 2 : ℝ) : ℂ) ((((2 - δ / 2) / ‖z‖ : ℝ)) • z) := by
          refine ⟨⟨⟨fun t : Icc (0:ℝ) 1 => ((2 - δ / 2 : ℝ) : ℂ) * Complex.exp (((t.1 * z.arg : ℝ) : ℂ) * Complex.I),
            continuous_const.mul (Complex.continuous_exp.comp
              ((Complex.continuous_ofReal.comp (continuous_subtype_val.mul continuous_const)).mul continuous_const))⟩,
            by simp, ?_⟩, fun t => ?_⟩
          · change ((2 - δ / 2 : ℝ) : ℂ) * Complex.exp ((((1 : ℝ) * z.arg : ℝ) : ℂ) * Complex.I) = (((2 - δ / 2) / ‖z‖ : ℝ)) • z
            rw [one_mul, Complex.real_smul, Complex.ofReal_div]
            have h1 := complex_eq_norm_mul_exp_arg z
            have hne : (‖z‖ : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr hz_pos.ne'
            calc ((2 - δ / 2 : ℝ) : ℂ) * Complex.exp ((z.arg : ℂ) * Complex.I)
                = (((2 - δ / 2 : ℝ) : ℂ) / (‖z‖ : ℂ)) * ((‖z‖ : ℂ) * Complex.exp ((z.arg : ℂ) * Complex.I)) := by
                    field_simp [hne]
              _ = (((2 - δ / 2 : ℝ) : ℂ) / (‖z‖ : ℂ)) * z := by rw [← h1]
          · change 2 - δ < ‖((2 - δ / 2 : ℝ) : ℂ) * Complex.exp (((t.1 * z.arg : ℝ) : ℂ) * Complex.I)‖ ∧
              ‖((2 - δ / 2 : ℝ) : ℂ) * Complex.exp (((t.1 * z.arg : ℝ) : ℂ) * Complex.I)‖ < 2
            rw [norm_mul, hnorm_out, norm_exp_ofReal_mul_I_eq, mul_one]
            exact ⟨by linarith, by linarith⟩
        exact hcirc.trans hrad.symm
      exact hpc.isConnected
    have hKA_eq : K_out ∩ Annulus = (ρ '' K_out) ∪ {z : ℂ | 2 - δ < ‖z‖ ∧ ‖z‖ < 2} := by
      rw [hρ_img]
      ext z; simp only [mem_inter_iff, mem_union, mem_ofPred_eq, Annulus]
      constructor
      · rintro ⟨hzK, h1, h2⟩
        by_cases hle : ‖z‖ ≤ 2 - δ / 2
        · exact Or.inl ⟨hzK, hle⟩
        · exact Or.inr ⟨by linarith, h2⟩
      · rintro (⟨hzK, hle⟩ | ⟨hgt, hlt⟩)
        · exact ⟨hzK, hKout_sub_gt1 hzK, by linarith⟩
        · exact ⟨hball_out hgt, by linarith [hδ_le.1], hlt⟩
    have hKA_conn : IsConnected (K_out ∩ Annulus) := by
      rw [hKA_eq]
      refine IsConnected.union ⟨((2 - δ / 2 : ℝ) : ℂ), ?_, ?_⟩ (hKout_conn.image ρ hρ_cont) hAout_conn
      · rw [hρ_img]
        exact ⟨hball_out (by change 2 - δ < ‖((2 - δ / 2 : ℝ) : ℂ)‖; rw [hnorm_out]; linarith),
          by change ‖((2 - δ / 2 : ℝ) : ℂ)‖ ≤ 2 - δ / 2; rw [hnorm_out]⟩
      · change 2 - δ < ‖((2 - δ / 2 : ℝ) : ℂ)‖ ∧ ‖((2 - δ / 2 : ℝ) : ℂ)‖ < 2
        rw [hnorm_out]; constructor <;> linarith [hδ_le.1]
    have heq_img : U_plus = phaseEquivAnnulus.symm '' (Subtype.val ⁻¹' (K_out ∩ Annulus)) := by
      ext p; simp only [U_plus, mem_preimage, mem_image, Subtype.exists]
      constructor
      · intro hp; exact ⟨Φ p, (phaseEquivAnnulus p).2, ⟨hp, (phaseEquivAnnulus p).2⟩, phaseEquivAnnulus.symm_apply_apply p⟩
      · rintro ⟨z, hzA, ⟨hzK, _⟩, rfl⟩
        change (phaseEquivAnnulus (phaseEquivAnnulus.symm ⟨z, hzA⟩)).1 ∈ K_out
        rwa [phaseEquivAnnulus.apply_symm_apply]
    have hsub_conn : IsConnected (Subtype.val ⁻¹' (K_out ∩ Annulus) : Set Annulus) := by
      refine ⟨⟨⟨((2 - δ / 2 : ℝ) : ℂ), by change 1 < ‖((2 - δ / 2 : ℝ) : ℂ)‖ ∧ ‖((2 - δ / 2 : ℝ) : ℂ)‖ < 2; rw [hnorm_out]; constructor <;> linarith [hδ_le.1]⟩,
        hball_out (by change 2 - δ < ‖((2 - δ / 2 : ℝ) : ℂ)‖; rw [hnorm_out]; linarith),
        by change 1 < ‖((2 - δ / 2 : ℝ) : ℂ)‖ ∧ ‖((2 - δ / 2 : ℝ) : ℂ)‖ < 2; rw [hnorm_out]; constructor <;> linarith [hδ_le.1]⟩, ?_⟩
      intro O1 O2 hO1 hO2 hcov h1ne h2ne
      rw [isOpen_induced_iff] at hO1 hO2
      obtain ⟨V1, hV1, rfl⟩ := hO1
      obtain ⟨V2, hV2, rfl⟩ := hO2
      have hcov' : K_out ∩ Annulus ⊆ V1 ∪ V2 := fun z hz => hcov (a := ⟨z, hz.2⟩) hz
      obtain ⟨u1, hu1S, hu1V⟩ := h1ne
      obtain ⟨u2, hu2S, hu2V⟩ := h2ne
      obtain ⟨w, hwS, hw1, hw2⟩ := hKA_conn.isPreconnected V1 V2 hV1 hV2 hcov' ⟨u1.1, hu1S, hu1V⟩ ⟨u2.1, hu2S, hu2V⟩
      exact ⟨⟨w, hwS.2⟩, hwS, hw1, hw2⟩
    rw [heq_img]; exact hsub_conn.image phaseEquivAnnulus.symm phaseEquivAnnulus.symm.continuous.continuousOn
  refine ⟨U_minus, U_plus, hUm_open, hUp_open, hDisj_U, hUnion_U, hUm_conn, hUp_conn, ?_, ?_⟩
  · refine ⟨δ, hδ_pos, fun p => ⟨fun hlo => ?_, fun hhi => ?_⟩⟩
    · apply hball_in
      change ‖(phaseEquivAnnulus p).1‖ < 1 + δ
      rw [phaseEquivAnnulus_apply, norm_mul, Complex.norm_real, Real.norm_of_nonneg (by linarith [(phaseGap_mem_Ioo p).1]),
        Circle.norm_coe, mul_one]
      linarith
    · apply hball_out
      change 2 - δ < ‖(phaseEquivAnnulus p).1‖
      rw [phaseEquivAnnulus_apply, norm_mul, Complex.norm_real, Real.norm_of_nonneg (by linarith [(phaseGap_mem_Ioo p).1]),
        Circle.norm_coe, mul_one]
      linarith
  · intro p hpC
    have hΦp_Γ : Φ p ∈ Γ := ⟨p, hpC, rfl⟩
    have h1 : Φ p ∈ closure K_in := (hfront_eq 0 h0_mem ▸ hΦp_Γ).1
    have h2 : Φ p ∈ closure K_out := (hfront_eq 3 h3_mem ▸ hΦp_Γ).1
    constructor
    · rw [mem_closure_iff]; intro O hO hpO
      let O' : Set ℂ := Φ '' O
      have hO'_open : IsOpen O' := by
        have h := phaseEquivAnnulus.isOpenMap O hO
        have heqO : O' = Subtype.val '' (phaseEquivAnnulus '' O) := by
          ext z; simp only [O', Φ, mem_image, exists_exists_and_eq_and]
        rw [heqO]; exact isOpen_annulus.isOpenMap_subtype_val _ h
      obtain ⟨z, ⟨q, hqO, rfl⟩, hzK⟩ := mem_closure_iff.mp h1 O' hO'_open ⟨p, hpO, rfl⟩
      exact ⟨q, hqO, hzK⟩
    · rw [mem_closure_iff]; intro O hO hpO
      let O' : Set ℂ := Φ '' O
      have hO'_open : IsOpen O' := by
        have h := phaseEquivAnnulus.isOpenMap O hO
        have heqO : O' = Subtype.val '' (phaseEquivAnnulus '' O) := by
          ext z; simp only [O', Φ, mem_image, exists_exists_and_eq_and]
        rw [heqO]; exact isOpen_annulus.isOpenMap_subtype_val _ h
      obtain ⟨z, ⟨q, hqO, rfl⟩, hzK⟩ := mem_closure_iff.mp h2 O' hO'_open ⟨p, hpO, rfl⟩
      exact ⟨q, hqO, hzK⟩

/-! ### Part 4: Twist Lift, Upper Hull `V_+`, Slit-Plane Trap, and Killing All Caves -/

/-- Lifted monotone twist homeomorphism on `StripSet` covering `T : Phase ≃ₜ Phase`. -/
structure TwistLift (T : Phase ≃ₜ Phase) where
  x2 : ℝ → ℝ → ℝ
  x0 : ℝ → ℝ → ℝ
  hx2_strip : ∀ s t, s < t → t < s + 1 → t < x2 s t ∧ x2 s t < t + 1
  hx0_strip : ∀ s t, s < t → t < s + 1 → x0 s t < s ∧ s < x0 s t + 1
  hx2_cont : ContinuousOn (Function.uncurry x2) StripSet
  hx0_cont : ContinuousOn (Function.uncurry x0) StripSet
  hx2_per : ∀ s t, s < t → t < s + 1 → x2 (s + 1) (t + 1) = x2 s t + 1
  hx0_per : ∀ s t, s < t → t < s + 1 → x0 (s + 1) (t + 1) = x0 s t + 1
  hx2_lift : ∀ p : StripSet, T (qStripSub p) = qStrip (p.1.2, x2 p.1.1 p.1.2) (hx2_strip _ _ p.2.1 p.2.2)
  hx0_lift : ∀ p : StripSet, T.symm (qStripSub p) = qStrip (x0 p.1.1 p.1.2, p.1.1) (hx0_strip _ _ p.2.1 p.2.2)
  hx0_x2 : ∀ s t, s < t → t < s + 1 → x0 t (x2 s t) = s
  hx2_x0 : ∀ s t, s < t → t < s + 1 → x2 (x0 s t) s = t
  hx2_anti : ∀ t, StrictAntiOn (fun s => x2 s t) (Ioo (t - 1) t)
  hx0_anti : ∀ s, StrictAntiOn (fun t => x0 s t) (Ioo s (s + 1))
  hx2_lim_top : ∀ t, Tendsto (fun s => x2 s t) (𝓝[>] (t - 1)) (𝓝 (t + 1))
  hx2_lim_bot : ∀ t, Tendsto (fun s => x2 s t) (𝓝[<] t) (𝓝 t)
  hx0_lim_bot : ∀ s, Tendsto (fun t => x0 s t) (𝓝[>] s) (𝓝 s)
  hx0_lim_top : ∀ s, Tendsto (fun t => x0 s t) (𝓝[<] (s + 1)) (𝓝 (s - 1))

def TwistLift.fwd {T : Phase ≃ₜ Phase} (TL : TwistLift T) (p : ℝ × ℝ) : ℝ × ℝ := (p.2, TL.x2 p.1 p.2)
def TwistLift.bwd {T : Phase ≃ₜ Phase} (TL : TwistLift T) (p : ℝ × ℝ) : ℝ × ℝ := (TL.x0 p.1 p.2, p.1)

lemma TwistLift.fwd_mem {T : Phase ≃ₜ Phase} (TL : TwistLift T) {p : ℝ × ℝ} (hp : p ∈ StripSet) :
    TL.fwd p ∈ StripSet := TL.hx2_strip p.1 p.2 hp.1 hp.2

lemma TwistLift.bwd_mem {T : Phase ≃ₜ Phase} (TL : TwistLift T) {p : ℝ × ℝ} (hp : p ∈ StripSet) :
    TL.bwd p ∈ StripSet := TL.hx0_strip p.1 p.2 hp.1 hp.2

lemma TwistLift.bwd_fwd {T : Phase ≃ₜ Phase} (TL : TwistLift T) {p : ℝ × ℝ} (hp : p ∈ StripSet) :
    TL.bwd (TL.fwd p) = p := Prod.ext (TL.hx0_x2 p.1 p.2 hp.1 hp.2) rfl

lemma TwistLift.fwd_bwd {T : Phase ≃ₜ Phase} (TL : TwistLift T) {p : ℝ × ℝ} (hp : p ∈ StripSet) :
    TL.fwd (TL.bwd p) = p := Prod.ext rfl (TL.hx2_x0 p.1 p.2 hp.1 hp.2)

lemma TwistLift.fwd_cont {T : Phase ≃ₜ Phase} (TL : TwistLift T) : ContinuousOn TL.fwd StripSet :=
  continuousOn_snd.prodMk TL.hx2_cont

lemma TwistLift.bwd_cont {T : Phase ≃ₜ Phase} (TL : TwistLift T) : ContinuousOn TL.bwd StripSet :=
  TL.hx0_cont.prodMk continuousOn_fst

lemma qStrip_congr {p q : ℝ × ℝ} {hp : p ∈ StripSet} {hq : q ∈ StripSet} (h : p = q) :
    qStrip p hp = qStrip q hq := by
  subst h; rfl

/-- Preimage of a subset of `Phase` in `StripSet ⊆ ℝ × ℝ`. -/
def liftSet (A : Set Phase) : Set (ℝ × ℝ) :=
  {p : ℝ × ℝ | ∃ hp : p ∈ StripSet, qStrip p hp ∈ A}

lemma liftSet_sub_strip (A : Set Phase) : liftSet A ⊆ StripSet := fun _ ⟨hp, _⟩ => hp

lemma liftSet_shift {A : Set Phase} {s t : ℝ} :
    (s + 1, t + 1) ∈ liftSet A ↔ (s, t) ∈ liftSet A := by
  constructor
  · rintro ⟨hp, hA⟩
    have hp0 : (s, t) ∈ StripSet := ⟨by linarith [hp.1], by linarith [hp.2]⟩
    exact ⟨hp0, by rwa [← qStrip_add_one hp0]⟩
  · rintro ⟨hp, hA⟩
    have hp1 : (s + 1, t + 1) ∈ StripSet := ⟨by linarith [hp.1], by linarith [hp.2]⟩
    exact ⟨hp1, by rwa [qStrip_add_one hp]⟩

lemma liftSet_shift_int {A : Set Phase} (k : ℤ) {p : ℝ × ℝ} :
    (p.1 + k, p.2 + k) ∈ liftSet A ↔ p ∈ liftSet A := by
  constructor
  · rintro ⟨hp, hA⟩
    have hp0 : p ∈ StripSet := ⟨by linarith [hp.1], by linarith [hp.2]⟩
    refine ⟨hp0, ?_⟩
    have hq : qStrip p hp0 = qStrip (p.1 + k, p.2 + k) hp := (qStrip_eq_iff hp0 hp).mpr ⟨k, rfl, rfl⟩
    rwa [hq]
  · rintro ⟨hp, hA⟩
    have hp1 : (p.1 + k, p.2 + k) ∈ StripSet := ⟨by linarith [hp.1], by linarith [hp.2]⟩
    refine ⟨hp1, ?_⟩
    have hq : qStrip p hp = qStrip (p.1 + k, p.2 + k) hp1 := (qStrip_eq_iff hp hp1).mpr ⟨k, rfl, rfl⟩
    rwa [← hq]

lemma isOpen_liftSet {A : Set Phase} (hA : IsOpen A) : IsOpen (liftSet A) := by
  have h1 : IsOpen (qStripSub ⁻¹' A) := hA.preimage continuous_qStripSub
  have heq : liftSet A = Subtype.val '' (qStripSub ⁻¹' A) := by
    ext p; simp only [liftSet, mem_ofPred_eq, mem_image, mem_preimage, Subtype.exists]
    constructor
    · rintro ⟨hp, h⟩; exact ⟨p, hp, h, rfl⟩
    · rintro ⟨_, hp, h, rfl⟩; exact ⟨hp, h⟩
  rw [heq]; exact isOpen_stripSet.isOpenMap_subtype_val _ h1

lemma isClosed_liftSet_in_strip {A : Set Phase} (hA : IsClosed A) :
    ∀ p ∈ StripSet, p ∈ closure (liftSet A) → p ∈ liftSet A := by
  intro p hp hcl
  by_contra hnot
  have hopen : IsOpen (liftSet Aᶜ) := isOpen_liftSet hA.isOpen_compl
  have hp_mem : p ∈ liftSet Aᶜ := ⟨hp, fun h => hnot ⟨hp, h⟩⟩
  obtain ⟨q, hq1, hq2⟩ := mem_closure_iff.mp hcl _ hopen hp_mem
  exact hq1.2 (by rcases hq2 with ⟨hpq, hA'⟩; exact hA')

/-- A `T`-invariant `WindsOnce` leaf together with its Jordan separation `Phase \ C = U_minus ⊔ U_plus`. -/
structure SeparatedLeaf (T : Phase ≃ₜ Phase) (C : Set Phase) where
  U_minus : Set Phase
  U_plus : Set Phase
  hUm_open : IsOpen U_minus
  hUp_open : IsOpen U_plus
  hDisj : Disjoint U_minus U_plus
  hUnion : U_minus ∪ U_plus = Cᶜ
  hUm_conn : IsConnected U_minus
  hUp_conn : IsConnected U_plus
  δ : ℝ
  hδ_pos : 0 < δ
  hcollar : ∀ p : Phase, (phaseGap p < δ → p ∈ U_minus) ∧ (1 - δ < phaseGap p → p ∈ U_plus)
  hfront : ∀ p ∈ C, p ∈ closure U_minus ∧ p ∈ closure U_plus
  hC_inv : T '' C = C
  hC_wind : WindsOnce C

namespace SeparatedLeaf

/-- Upper envelope `ψ_+(x) = sup {y | (x, y) ∈ liftSet C}`. -/
noncomputable def psiPlus {T : Phase ≃ₜ Phase} {C : Set Phase} (_SL : SeparatedLeaf T C) (x : ℝ) : ℝ :=
  sSup {y : ℝ | (x, y) ∈ liftSet C}

/-- Lower envelope `ψ_-(x) = inf {y | (x, y) ∈ liftSet C}`. -/
noncomputable def psiMinus {T : Phase ≃ₜ Phase} {C : Set Phase} (_SL : SeparatedLeaf T C) (x : ℝ) : ℝ :=
  sInf {y : ℝ | (x, y) ∈ liftSet C}

/-- Upper hull `V_+ = {(x, y) ∈ StripSet | y > ψ_+(x)}`. -/
def Vplus {T : Phase ≃ₜ Phase} {C : Set Phase} (SL : SeparatedLeaf T C) : Set (ℝ × ℝ) :=
  {p : ℝ × ℝ | p ∈ StripSet ∧ SL.psiPlus p.1 < p.2}

/-- Lower hull `V_- = {(x, y) ∈ StripSet | y < ψ_-(x)}`. -/
def Vminus {T : Phase ≃ₜ Phase} {C : Set Phase} (SL : SeparatedLeaf T C) : Set (ℝ × ℝ) :=
  {p : ℝ × ℝ | p ∈ StripSet ∧ p.2 < SL.psiMinus p.1}

variable {T : Phase ≃ₜ Phase} {C : Set Phase} (SL : SeparatedLeaf T C)
include SL

lemma hC_closed : IsClosed C := by
  obtain ⟨e, he_emb, he_range, _⟩ := SL.hC_wind
  rw [← he_range]; exact (isCompact_range he_emb.continuous).isClosed

lemma mem_U_plus_or_minus_of_not_C {p : Phase} (hp : p ∉ C) : p ∈ SL.U_minus ∨ p ∈ SL.U_plus := by
  have : p ∈ Cᶜ := hp
  rwa [← SL.hUnion] at this

lemma not_mem_C_of_U_plus {p : Phase} (hp : p ∈ SL.U_plus) : p ∉ C := by
  have : p ∈ SL.U_minus ∪ SL.U_plus := Or.inr hp
  rwa [SL.hUnion] at this

lemma not_mem_C_of_U_minus {p : Phase} (hp : p ∈ SL.U_minus) : p ∉ C := by
  have : p ∈ SL.U_minus ∪ SL.U_plus := Or.inl hp
  rwa [SL.hUnion] at this

/-- Both `U_plus` and `U_minus` are `T`-invariant under any `TwistLift T`! -/
lemma T_invariant_sides (TL : TwistLift T) :
    T '' SL.U_plus = SL.U_plus ∧ T '' SL.U_minus = SL.U_minus := by
  have hUp_sub : T '' SL.U_plus ⊆ SL.U_plus := by
    have hconn : IsConnected (T '' SL.U_plus) := SL.hUp_conn.image T T.continuous.continuousOn
    have hcov : T '' SL.U_plus ⊆ SL.U_minus ∪ SL.U_plus := by
      rw [SL.hUnion]; rintro _ ⟨p, hp, rfl⟩ hTpC
      rw [← SL.hC_inv] at hTpC
      rcases hTpC with ⟨p', hp'C, heq⟩
      exact SL.not_mem_C_of_U_plus hp (T.injective heq ▸ hp'C)
    -- Witness near top boundary at t = 0: as s → (-1)⁺, x2 s 0 → 1!
    have hlim : Tendsto (fun s => TL.x2 s 0) (𝓝[>] (-1 : ℝ)) (𝓝 (1 : ℝ)) := by
      simpa using TL.hx2_lim_top 0
    have hev1 : ∀ᶠ s in 𝓝[>] (-1 : ℝ), 1 - SL.δ < TL.x2 s 0 :=
      hlim.eventually (Ioi_mem_nhds (by linarith [SL.hδ_pos]))
    have hev2 : ∀ᶠ s in 𝓝[>] (-1 : ℝ), s ∈ Ioo (-1 : ℝ) (min 0 (-1 + SL.δ)) :=
      Ioo_mem_nhdsGT (lt_min (by norm_num) (by linarith [SL.hδ_pos]))
    obtain ⟨s, hs1, hs2⟩ := (hev1.and hev2).exists
    have hst : (s, (0 : ℝ)) ∈ StripSet := ⟨lt_of_lt_of_le hs2.2 (min_le_left _ _), by linarith [hs2.1]⟩
    have hp_up : qStrip (s, 0) hst ∈ SL.U_plus :=
      (SL.hcollar _).2 (by rw [phaseGap_qStrip hst]; linarith [lt_of_lt_of_le hs2.2 (min_le_right _ _)])
    have hTp_up : T (qStrip (s, 0) hst) ∈ SL.U_plus := by
      have h0 : ((0 : ℝ), TL.x2 s 0) ∈ StripSet := TL.hx2_strip s 0 hst.1 hst.2
      have hlift : T (qStrip (s, 0) hst) = qStrip (0, TL.x2 s 0) h0 := TL.hx2_lift ⟨(s, 0), hst⟩
      rw [hlift]
      exact (SL.hcollar _).2 (by rw [phaseGap_qStrip h0]; linarith)
    intro y hy
    by_contra hnot
    have hy_m : y ∈ SL.U_minus := (hcov hy).resolve_right hnot
    have hmeet := hconn.isPreconnected SL.U_minus SL.U_plus SL.hUm_open SL.hUp_open hcov
      ⟨y, hy, hy_m⟩ ⟨T (qStrip (s, 0) hst), ⟨_, hp_up, rfl⟩, hTp_up⟩
    obtain ⟨z, _, hz1, hz2⟩ := hmeet
    exact Set.disjoint_left.mp SL.hDisj hz1 hz2
  have hUm_sub : T '' SL.U_minus ⊆ SL.U_minus := by
    have hconn : IsConnected (T '' SL.U_minus) := SL.hUm_conn.image T T.continuous.continuousOn
    have hcov : T '' SL.U_minus ⊆ SL.U_minus ∪ SL.U_plus := by
      rw [SL.hUnion]; rintro _ ⟨p, hp, rfl⟩ hTpC
      rw [← SL.hC_inv] at hTpC
      rcases hTpC with ⟨p', hp'C, heq⟩
      exact SL.not_mem_C_of_U_minus hp (T.injective heq ▸ hp'C)
    have hlim := TL.hx2_lim_bot 0
    have hev1 : ∀ᶠ s in 𝓝[<] (0 : ℝ), TL.x2 s 0 < SL.δ :=
      hlim.eventually (Iio_mem_nhds SL.hδ_pos)
    have hev2 : ∀ᶠ s in 𝓝[<] (0 : ℝ), s ∈ Ioo (max (-1 : ℝ) (-SL.δ)) 0 :=
      Ioo_mem_nhdsLT (max_lt (by norm_num) (by linarith [SL.hδ_pos]))
    obtain ⟨s, hs1, hs2⟩ := (hev1.and hev2).exists
    have hst : (s, (0 : ℝ)) ∈ StripSet := ⟨hs2.2, by linarith [lt_of_le_of_lt (le_max_left _ _) hs2.1]⟩
    have hp_um : qStrip (s, 0) hst ∈ SL.U_minus :=
      (SL.hcollar _).1 (by rw [phaseGap_qStrip hst]; linarith [lt_of_le_of_lt (le_max_right _ _) hs2.1])
    have hTp_um : T (qStrip (s, 0) hst) ∈ SL.U_minus := by
      have h0 : ((0 : ℝ), TL.x2 s 0) ∈ StripSet := TL.hx2_strip s 0 hst.1 hst.2
      have hlift : T (qStrip (s, 0) hst) = qStrip (0, TL.x2 s 0) h0 := TL.hx2_lift ⟨(s, 0), hst⟩
      rw [hlift]
      exact (SL.hcollar _).1 (by rw [phaseGap_qStrip h0]; linarith)
    intro y hy
    by_contra hnot
    have hy_p : y ∈ SL.U_plus := (hcov hy).resolve_left hnot
    have hmeet := hconn.isPreconnected SL.U_minus SL.U_plus SL.hUm_open SL.hUp_open hcov
      ⟨T (qStrip (s, 0) hst), ⟨_, hp_um, rfl⟩, hTp_um⟩ ⟨y, hy, hy_p⟩
    obtain ⟨z, _, hz1, hz2⟩ := hmeet
    exact Set.disjoint_left.mp SL.hDisj hz1 hz2
  constructor
  · refine subset_antisymm hUp_sub fun y hy => ?_
    refine ⟨T.symm y, ?_, T.apply_symm_apply y⟩
    have hnotC : T.symm y ∉ C := fun hC =>
      SL.not_mem_C_of_U_plus hy (SL.hC_inv ▸ ⟨T.symm y, hC, T.apply_symm_apply y⟩)
    rcases SL.mem_U_plus_or_minus_of_not_C hnotC with hm | hp
    · exfalso; exact Set.disjoint_left.mp SL.hDisj (hUm_sub ⟨T.symm y, hm, T.apply_symm_apply y⟩) hy
    · exact hp
  · refine subset_antisymm hUm_sub fun y hy => ?_
    refine ⟨T.symm y, ?_, T.apply_symm_apply y⟩
    have hnotC : T.symm y ∉ C := fun hC =>
      SL.not_mem_C_of_U_minus hy (SL.hC_inv ▸ ⟨T.symm y, hC, T.apply_symm_apply y⟩)
    rcases SL.mem_U_plus_or_minus_of_not_C hnotC with hm | hp
    · exact hm
    · exfalso; exact Set.disjoint_left.mp SL.hDisj hy (hUp_sub ⟨T.symm y, hp, T.apply_symm_apply y⟩)

lemma fwd_mem_lift_U_plus_iff (TL : TwistLift T) {p : ℝ × ℝ} (hp : p ∈ StripSet) :
    TL.fwd p ∈ liftSet SL.U_plus ↔ p ∈ liftSet SL.U_plus := by
  have hinv := (SL.T_invariant_sides TL).1
  have hlift := TL.hx2_lift ⟨p, hp⟩
  change T (qStrip p hp) = qStrip (TL.fwd p) (TL.fwd_mem hp) at hlift
  constructor
  · rintro ⟨_, hTp⟩
    refine ⟨hp, ?_⟩
    rw [← hlift, ← hinv] at hTp
    rcases hTp with ⟨q, hq, heq⟩; exact T.injective heq ▸ hq
  · rintro ⟨_, hp'⟩
    exact ⟨TL.fwd_mem hp, hlift ▸ hinv ▸ ⟨qStrip p hp, hp', rfl⟩⟩

lemma bwd_mem_lift_U_plus_iff (TL : TwistLift T) {p : ℝ × ℝ} (hp : p ∈ StripSet) :
    TL.bwd p ∈ liftSet SL.U_plus ↔ p ∈ liftSet SL.U_plus := by
  have h := SL.fwd_mem_lift_U_plus_iff TL (TL.bwd_mem hp)
  rw [TL.fwd_bwd hp] at h; exact h.symm

/-- `liftSet C` is connected and unbounded in the first coordinate! -/
lemma liftC_connected_and_unbounded :
    IsConnected (liftSet C) ∧ ∀ M : ℝ, ∃ p ∈ liftSet C, M < p.1 := by
  obtain ⟨e, he_emb, he_range, a, ha_cont, ha_shift, ha_coe⟩ := SL.hC_wind
  let γLift : ℝ → ℝ × ℝ := fun τ => (a τ, a τ + phaseGap (e (τ : BoundaryCircle)))
  have hγLift_cont : Continuous γLift :=
    ha_cont.prodMk (ha_cont.add (continuous_phaseGap.comp (he_emb.continuous.comp QuotientAddGroup.continuous_mk)))
  have hγLift_strip : ∀ τ, γLift τ ∈ StripSet := fun τ => by
    have hg := phaseGap_mem_Ioo (e (τ : BoundaryCircle))
    exact ⟨by linarith [hg.1], by linarith [hg.2]⟩
  have hγLift_q : ∀ τ, qStrip (γLift τ) (hγLift_strip τ) = e (τ : BoundaryCircle) := fun τ => by
    ext : 1; apply Prod.ext
    · exact ha_coe τ
    · change ((a τ + phaseGap (e (τ : BoundaryCircle)) : ℝ) : BoundaryCircle) = (e (τ : BoundaryCircle)).second
      rw [QuotientAddGroup.mk_add _ (a τ), ha_coe τ]
      obtain ⟨⟨⟨s, t⟩, hst⟩, heq⟩ := qStripSub_surjective (e (τ : BoundaryCircle))
      rw [← heq, qStripSub, phaseGap_qStrip hst]
      change (s : BoundaryCircle) + ((t - s : ℝ) : BoundaryCircle) = (t : BoundaryCircle)
      rw [← QuotientAddGroup.mk_add _ s (t - s), add_sub_cancel]
  have hrange : range γLift = liftSet C := by
    ext ⟨s, t⟩; simp only [mem_range, liftSet, mem_ofPred_eq]
    constructor
    · rintro ⟨τ, hτ⟩
      rw [← hτ]
      exact ⟨hγLift_strip τ, hγLift_q τ ▸ he_range ▸ mem_range_self _⟩
    · rintro ⟨hst, hC⟩
      rw [← he_range] at hC
      obtain ⟨u, hu⟩ := hC
      obtain ⟨τ0, hτ0⟩ := QuotientAddGroup.mk_surjective u
      rw [← hτ0] at hu
      have h1 : (a τ0 : BoundaryCircle) = (s : BoundaryCircle) := (ha_coe τ0).trans (congrArg Phase.first hu)
      obtain ⟨k, hk⟩ := (coe_addCircle_eq_iff s (a τ0)).mp h1.symm
      have ha_int : ∀ m : ℤ, a (τ0 + m) = a τ0 + m := by
        intro m
        induction m using Int.induction_on with
        | zero => simp
        | succ n ih =>
          have h1' : τ0 + ((n + 1 : ℕ) : ℝ) = (τ0 + (n : ℝ)) + 1 := by push_cast; ring
          have h2' : a (τ0 + ((n + 1 : ℕ) : ℝ)) = a (τ0 + (n : ℝ)) + 1 := by rw [h1', ha_shift]
          push_cast at ih h2' ⊢; linarith
        | pred n ih =>
          have h1' : τ0 + ((-((n + 1 : ℕ) : ℤ) : ℝ)) + 1 = τ0 + ((-(n : ℤ) : ℝ)) := by push_cast; ring
          have h2' := ha_shift (τ0 + ((-((n + 1 : ℕ) : ℤ) : ℝ)))
          rw [h1'] at h2'
          push_cast at h2' ih ⊢
          have hneg : τ0 + -(n + 1 : ℝ) = τ0 + (-(n : ℝ) - 1) := by ring
          rw [hneg] at h2'
          linarith
      refine ⟨τ0 + k, ?_⟩
      have hcoe_eq : ((τ0 + (k : ℝ) : ℝ) : BoundaryCircle) = (τ0 : BoundaryCircle) :=
        (coe_addCircle_eq_iff (τ0 + k) τ0).mpr ⟨k, by ring⟩
      apply Prod.ext
      · change a (τ0 + k) = s; rw [ha_int k]; linarith
      · change a (τ0 + k) + phaseGap (e ((τ0 + k : ℝ) : BoundaryCircle)) = t
        rw [ha_int k, hcoe_eq, hu, phaseGap_qStrip hst]; linarith
  constructor
  · rw [← hrange]; exact isConnected_range hγLift_cont
  · intro M
    obtain ⟨n, hn⟩ := exists_nat_gt (M - a 0)
    have ha_nat : ∀ k : ℕ, a (k : ℝ) = a 0 + (k : ℝ) := fun k => by
      induction k with
      | zero => simp
      | succ k ih =>
        have h1 : ((k + 1 : ℕ) : ℝ) = (k : ℝ) + 1 := by push_cast; ring
        rw [h1, ha_shift, ih]; ring
    refine ⟨γLift n, hrange ▸ mem_range_self _, ?_⟩
    change M < a (n : ℝ); rw [ha_nat n]; linarith

/-- `liftSet SL.U_plus` is connected (8-line periodic-component argument, ZERO path lifting!). -/
lemma isConnected_lift_U_plus : IsConnected (liftSet SL.U_plus) := by
  have hopen : IsOpen (liftSet SL.U_plus) := isOpen_liftSet SL.hUp_open
  let δ0 := min SL.δ (1 / 2)
  have hδ0_pos : 0 < δ0 := lt_min SL.hδ_pos (by norm_num)
  have hδ0_le : δ0 ≤ SL.δ := min_le_left _ _
  have hδ0_lt1 : δ0 < 1 := lt_of_le_of_lt (min_le_right _ _) (by norm_num)
  let Collar : Set (ℝ × ℝ) := {p : ℝ × ℝ | p.1 + 1 - δ0 < p.2 ∧ p.2 < p.1 + 1}
  have hCollar_sub : Collar ⊆ liftSet SL.U_plus := fun p hp => by
    have hst : p ∈ StripSet := ⟨by linarith [hp.1, hδ0_lt1], hp.2⟩
    refine ⟨hst, (SL.hcollar _).2 ?_⟩
    rw [phaseGap_qStrip hst]; linarith [hp.1, hδ0_le]
  have hCollar_conv : Convex ℝ Collar := by
    intro p hp q hq a b ha hb hab
    simp only [Collar, mem_ofPred_eq, Prod.smul_fst, Prod.smul_snd, Prod.fst_add, Prod.snd_add, smul_eq_mul]
    rcases eq_or_lt_of_le ha with rfl | ha'
    · have hb1 : b = 1 := by linarith
      subst hb1; exact ⟨by linarith [hq.1], by linarith [hq.2]⟩
    · exact ⟨by nlinarith [hp.1, hq.1], by nlinarith [hp.2, hq.2]⟩
  have h0_col : ((0 : ℝ), 1 - δ0 / 2) ∈ Collar := ⟨by linarith, by linarith⟩
  let S : Set (ℝ × ℝ) := connectedComponentIn (liftSet SL.U_plus) (0, 1 - δ0 / 2)
  have hCollar_S : Collar ⊆ S :=
    hCollar_conv.isPreconnected.subset_connectedComponentIn h0_col hCollar_sub
  have hS_open : IsOpen S := hopen.connectedComponentIn
  have hS_sub : S ⊆ liftSet SL.U_plus := connectedComponentIn_subset _ _
  have hS_per : ∀ k : ℤ, ∀ p : ℝ × ℝ, (p.1 + k, p.2 + k) ∈ S ↔ p ∈ S := by
    have hshift : ∀ k : ℤ, (fun p : ℝ × ℝ => (p.1 + k, p.2 + k)) '' S ⊆ S := by
      intro k
      have hconn : IsConnected ((fun p : ℝ × ℝ => (p.1 + k, p.2 + k)) '' S) :=
        (isConnected_connectedComponentIn_iff.mpr (hCollar_sub h0_col)).image _
          ((continuous_fst.add continuous_const).prodMk (continuous_snd.add continuous_const)).continuousOn
      have hsub : (fun p : ℝ × ℝ => (p.1 + k, p.2 + k)) '' S ⊆ liftSet SL.U_plus := by
        rintro _ ⟨p, hp, rfl⟩; exact (liftSet_shift_int k).mpr (hS_sub hp)
      have hbase_mem : ((k : ℝ), 1 - δ0 / 2 + k) ∈ S :=
        hCollar_S ⟨by linarith, by linarith⟩
      have hEq : connectedComponentIn (liftSet SL.U_plus) ((k : ℝ), 1 - δ0 / 2 + k) = S :=
        (connectedComponentIn_eq hbase_mem).symm
      calc (fun p : ℝ × ℝ => (p.1 + k, p.2 + k)) '' S
          ⊆ connectedComponentIn (liftSet SL.U_plus) ((k : ℝ), 1 - δ0 / 2 + k) :=
            hconn.isPreconnected.subset_connectedComponentIn
              ⟨(0, 1 - δ0 / 2), mem_connectedComponentIn (hCollar_sub h0_col), Prod.ext (by simp) rfl⟩ hsub
        _ = S := hEq
    intro k p
    constructor
    · intro h
      have h1 := hshift (-k) ⟨(p.1 + k, p.2 + k), h, rfl⟩
      simpa using h1
    · intro h; exact hshift k ⟨p, h, rfl⟩
  -- Show S = liftSet SL.U_plus by projecting S and (liftSet SL.U_plus \ S) onto connected U_plus!
  have hS_eq : S = liftSet SL.U_plus := by
    refine subset_antisymm hS_sub ?_
    by_contra hnot
    obtain ⟨p0, hp0_U, hp0_nS⟩ := not_subset.mp hnot
    have hRest_open : IsOpen (liftSet SL.U_plus \ S) := by
      rw [isOpen_iff_forall_mem_open]
      intro p ⟨hpU, hpnS⟩
      refine ⟨connectedComponentIn (liftSet SL.U_plus) p, ?_, hopen.connectedComponentIn, mem_connectedComponentIn hpU⟩
      intro q hq
      refine ⟨connectedComponentIn_subset _ _ hq, fun hqS => hpnS ?_⟩
      have hEq : connectedComponentIn (liftSet SL.U_plus) p = S :=
        (connectedComponentIn_eq hq).trans (connectedComponentIn_eq hqS).symm
      exact hEq ▸ mem_connectedComponentIn hpU
    let O1 : Set Phase := qStripSub '' (Subtype.val ⁻¹' S)
    let O2 : Set Phase := qStripSub '' (Subtype.val ⁻¹' (liftSet SL.U_plus \ S))
    have hO1_open : IsOpen O1 := isOpenMap_qStripSub _ (hS_open.preimage continuous_subtype_val)
    have hO2_open : IsOpen O2 := isOpenMap_qStripSub _ (hRest_open.preimage continuous_subtype_val)
    have hcov : SL.U_plus ⊆ O1 ∪ O2 := fun u hu => by
      obtain ⟨p, rfl⟩ := qStripSub_surjective u
      by_cases hS : p.1 ∈ S
      · exact Or.inl ⟨p, hS, rfl⟩
      · exact Or.inr ⟨p, ⟨⟨p.2, hu⟩, hS⟩, rfl⟩
    have hdisj : SL.U_plus ∩ (O1 ∩ O2) = ∅ := by
      ext u; simp only [O1, O2, mem_inter_iff, mem_image, mem_preimage, mem_empty_iff_false, iff_false]
      rintro ⟨_, ⟨p1, hp1S, rfl⟩, ⟨p2, ⟨_, hp2nS⟩, heq⟩⟩
      obtain ⟨k, h1, h2⟩ := (qStrip_eq_iff p1.2 p2.2).mp heq.symm
      have hp2_eq : p2.1 = (p1.1.1 + k, p1.1.2 + k) := Prod.ext h1 h2
      exact hp2nS (hp2_eq ▸ (hS_per k p1.1).mpr hp1S)
    have h1ne : (SL.U_plus ∩ O1).Nonempty :=
      ⟨qStrip (0, 1 - δ0 / 2) (hCollar_sub h0_col).1, (hCollar_sub h0_col).2,
        ⟨⟨(0, 1 - δ0 / 2), (hCollar_sub h0_col).1⟩, mem_connectedComponentIn (hCollar_sub h0_col), rfl⟩⟩
    have h2ne : (SL.U_plus ∩ O2).Nonempty :=
      ⟨qStrip p0 hp0_U.1, hp0_U.2, ⟨⟨p0, hp0_U.1⟩, ⟨hp0_U, hp0_nS⟩, rfl⟩⟩
    have hmeet := SL.hUp_conn.isPreconnected O1 O2 hO1_open hO2_open hcov h1ne h2ne
    rw [hdisj] at hmeet; exact hmeet.ne_empty rfl
  rw [← hS_eq]
  exact isConnected_connectedComponentIn_iff.mpr (hCollar_sub h0_col)

/-- Every vertical fiber `{x} × (x, x + 1)` intersects `liftSet C` in a compact nonempty set. -/
lemma liftC_fiber_nonempty_compact (x : ℝ) :
    ({y : ℝ | (x, y) ∈ liftSet C}).Nonempty ∧ IsCompact {y : ℝ | (x, y) ∈ liftSet C} := by
  let δ0 := min SL.δ (1 / 2)
  have hδ0_pos : 0 < δ0 := lt_min SL.hδ_pos (by norm_num)
  have hδ0_le : δ0 ≤ SL.δ := min_le_left _ _
  have hδ0_lt1 : δ0 < 1 := lt_of_le_of_lt (min_le_right _ _) (by norm_num)
  have hsub_Icc : {y : ℝ | (x, y) ∈ liftSet C} ⊆ Icc (x + δ0 / 2) (x + 1 - δ0 / 2) := by
    intro y ⟨hst, hC⟩
    have hgap := phaseGap_qStrip hst
    have h1 : ¬(phaseGap (qStrip (x, y) hst) < SL.δ) := fun h => SL.not_mem_C_of_U_minus ((SL.hcollar _).1 h) hC
    have h2 : ¬(1 - SL.δ < phaseGap (qStrip (x, y) hst)) := fun h => SL.not_mem_C_of_U_plus ((SL.hcollar _).2 h) hC
    rw [hgap] at h1 h2; exact ⟨by linarith, by linarith⟩
  have hclosed : IsClosed {y : ℝ | (x, y) ∈ liftSet C} := by
    rw [← isOpen_compl_iff]
    rw [Metric.isOpen_iff]; intro y hy
    change (x, y) ∉ liftSet C at hy
    by_cases hst : (x, y) ∈ StripSet
    · have hnotC : qStrip (x, y) hst ∉ C := fun h => hy ⟨hst, h⟩
      have hopen_U : IsOpen (liftSet Cᶜ) := isOpen_liftSet SL.hC_closed.isOpen_compl
      obtain ⟨r, hr, hball⟩ := Metric.isOpen_iff.mp hopen_U (x, y) ⟨hst, hnotC⟩
      refine ⟨r, hr, fun y' hy' hmem => ?_⟩
      have hd : dist (x, y') (x, y) < r := by
        rw [Prod.dist_eq, dist_self, max_eq_right dist_nonneg]; exact hy'
      exact (hball hd).2 hmem.2
    · -- Outside StripSet, so y ≤ x or y ≥ x + 1, hence distance ≥ δ0 / 2 from Icc (x + δ0/2) (x + 1 - δ0/2)!
      refine ⟨δ0 / 4, by linarith, fun y' hy' hmem => ?_⟩
      have hb := hsub_Icc hmem
      rw [Metric.mem_ball, Real.dist_eq, abs_lt] at hy'
      have hor : y ≤ x ∨ x + 1 ≤ y := by
        by_contra h; push Not at h; exact hst h
      rcases hor with hle | hge <;> linarith [hb.1, hb.2]
  have hne : ({y : ℝ | (x, y) ∈ liftSet C}).Nonempty := by
    by_contra hemp; rw [not_nonempty_iff_eq_empty] at hemp
    let A : Set ℝ := {y : ℝ | (x, y) ∈ liftSet SL.U_minus}
    let B : Set ℝ := {y : ℝ | (x, y) ∈ liftSet SL.U_plus}
    have hA_open : IsOpen A := (isOpen_liftSet SL.hUm_open).preimage (continuous_const.prodMk continuous_id)
    have hB_open : IsOpen B := (isOpen_liftSet SL.hUp_open).preimage (continuous_const.prodMk continuous_id)
    have hcov : Ioo x (x + 1) ⊆ A ∪ B := fun y hy => by
      have hnotC : qStrip (x, y) hy ∉ C := fun hC => by
        have : y ∈ ({y : ℝ | (x, y) ∈ liftSet C}) := ⟨hy, hC⟩
        rw [hemp] at this; exact this
      rcases SL.mem_U_plus_or_minus_of_not_C hnotC with hm | hp
      · exact Or.inl ⟨hy, hm⟩
      · exact Or.inr ⟨hy, hp⟩
    have hdisj : Ioo x (x + 1) ∩ (A ∩ B) = ∅ := by
      ext y; simp only [A, B, mem_inter_iff, mem_ofPred_eq, mem_empty_iff_false, iff_false]
      rintro ⟨_, ⟨h1, hm⟩, ⟨_, hp⟩⟩
      exact Set.disjoint_left.mp SL.hDisj hm hp
    have h1ne : (Ioo x (x + 1) ∩ A).Nonempty := by
      have h1S : (x, x + δ0 / 2) ∈ StripSet := ⟨by linarith, by linarith⟩
      exact ⟨x + δ0 / 2, ⟨by linarith, by linarith⟩, ⟨h1S, (SL.hcollar _).1 (by rw [phaseGap_qStrip h1S]; linarith)⟩⟩
    have h2ne : (Ioo x (x + 1) ∩ B).Nonempty := by
      have h2S : (x, x + 1 - δ0 / 2) ∈ StripSet := ⟨by linarith, by linarith⟩
      exact ⟨x + 1 - δ0 / 2, ⟨by linarith, by linarith⟩, ⟨h2S, (SL.hcollar _).2 (by rw [phaseGap_qStrip h2S]; linarith)⟩⟩
    have hmeet := isPreconnected_Ioo A B hA_open hB_open hcov h1ne h2ne
    rw [hdisj] at hmeet; exact hmeet.ne_empty rfl
  exact ⟨hne, isCompact_Icc.of_isClosed_subset hclosed hsub_Icc⟩

lemma psiPlus_mem (x : ℝ) : (x, SL.psiPlus x) ∈ liftSet C := by
  have ⟨hne, hcomp⟩ := SL.liftC_fiber_nonempty_compact x
  exact hcomp.isClosed.csSup_mem hne hcomp.bddAbove

lemma psiMinus_mem (x : ℝ) : (x, SL.psiMinus x) ∈ liftSet C := by
  have ⟨hne, hcomp⟩ := SL.liftC_fiber_nonempty_compact x
  exact hcomp.isClosed.csInf_mem hne hcomp.bddBelow

lemma le_psiPlus_of_mem {x y : ℝ} (h : (x, y) ∈ liftSet C) : y ≤ SL.psiPlus x :=
  le_csSup (SL.liftC_fiber_nonempty_compact x).2.bddAbove h

lemma psiMinus_le_of_mem {x y : ℝ} (h : (x, y) ∈ liftSet C) : SL.psiMinus x ≤ y :=
  csInf_le (SL.liftC_fiber_nonempty_compact x).2.bddBelow h

lemma psiPlus_shift (x : ℝ) : SL.psiPlus (x + 1) = SL.psiPlus x + 1 := by
  apply le_antisymm
  · have h1 := SL.psiPlus_mem (x + 1)
    have h2 : (x, SL.psiPlus (x + 1) - 1) ∈ liftSet C := by
      have := liftSet_shift.mp (show (x + 1, (SL.psiPlus (x + 1) - 1) + 1) ∈ liftSet C by simpa using h1)
      exact this
    linarith [SL.le_psiPlus_of_mem h2]
  · exact SL.le_psiPlus_of_mem (liftSet_shift.mpr (SL.psiPlus_mem x))

lemma psiMinus_shift (x : ℝ) : SL.psiMinus (x + 1) = SL.psiMinus x + 1 := by
  apply le_antisymm
  · exact SL.psiMinus_le_of_mem (liftSet_shift.mpr (SL.psiMinus_mem x))
  · have h1 := SL.psiMinus_mem (x + 1)
    have h2 : (x, SL.psiMinus (x + 1) - 1) ∈ liftSet C :=
      liftSet_shift.mp (show (x + 1, (SL.psiMinus (x + 1) - 1) + 1) ∈ liftSet C by simpa using h1)
    linarith [SL.psiMinus_le_of_mem h2]

lemma Vplus_sub_lift_U_plus : SL.Vplus ⊆ liftSet SL.U_plus := by
  intro ⟨x, y⟩ ⟨hst, hgt⟩
  -- Connected vertical segment Ioo (psiPlus x) (x + 1) avoids liftSet C and meets the upper collar!
  have hdisj_C : ∀ t ∈ Ioo (SL.psiPlus x) (x + 1), (x, t) ∉ liftSet C := fun t ht hC => by
    linarith [SL.le_psiPlus_of_mem hC, ht.1]
  have h1 : SL.psiPlus x < x + 1 := (SL.psiPlus_mem x).1.2
  let A : Set ℝ := {t : ℝ | (x, t) ∈ liftSet SL.U_minus}
  let B : Set ℝ := {t : ℝ | (x, t) ∈ liftSet SL.U_plus}
  have hA_open : IsOpen A := (isOpen_liftSet SL.hUm_open).preimage (continuous_const.prodMk continuous_id)
  have hB_open : IsOpen B := (isOpen_liftSet SL.hUp_open).preimage (continuous_const.prodMk continuous_id)
  have hcov : Ioo (SL.psiPlus x) (x + 1) ⊆ A ∪ B := fun t ht => by
    have htS : (x, t) ∈ StripSet := ⟨lt_trans (SL.psiPlus_mem x).1.1 ht.1, ht.2⟩
    have hnotC : qStrip (x, t) htS ∉ C := fun hC => hdisj_C t ht ⟨htS, hC⟩
    rcases SL.mem_U_plus_or_minus_of_not_C hnotC with hm | hp
    · exact Or.inl ⟨htS, hm⟩
    · exact Or.inr ⟨htS, hp⟩
  have hdisj : Ioo (SL.psiPlus x) (x + 1) ∩ (A ∩ B) = ∅ := by
    ext t; simp only [A, B, mem_inter_iff, mem_ofPred_eq, mem_empty_iff_false, iff_false]
    rintro ⟨_, ⟨_, hm⟩, ⟨_, hp⟩⟩; exact Set.disjoint_left.mp SL.hDisj hm hp
  set t1 := max ((SL.psiPlus x + (x + 1)) / 2) (x + 1 - SL.δ / 2)
  have ht1_mem : t1 ∈ Ioo (SL.psiPlus x) (x + 1) :=
    ⟨lt_of_lt_of_le (by linarith) (le_max_left _ _), max_lt (by linarith) (by linarith [SL.hδ_pos])⟩
  have ht1_S : (x, t1) ∈ StripSet := ⟨lt_trans (SL.psiPlus_mem x).1.1 ht1_mem.1, ht1_mem.2⟩
  have ht1_B : t1 ∈ B := ⟨ht1_S, (SL.hcollar _).2 (by rw [phaseGap_qStrip ht1_S]; linarith [le_max_right ((SL.psiPlus x + (x + 1)) / 2) (x + 1 - SL.δ / 2), SL.hδ_pos])⟩
  by_contra hnotB
  have hy_A : y ∈ A := (hcov ⟨hgt, hst.2⟩).resolve_right hnotB
  have hmeet := isPreconnected_Ioo A B hA_open hB_open hcov ⟨y, ⟨hgt, hst.2⟩, hy_A⟩ ⟨t1, ht1_mem, ht1_B⟩
  rw [hdisj] at hmeet; exact hmeet.ne_empty rfl

lemma Vplus_iff_up_ray {p : ℝ × ℝ} (hp : p ∈ StripSet) :
    p ∈ SL.Vplus ↔ ∀ y ∈ Ico p.2 (p.1 + 1), (p.1, y) ∈ liftSet SL.U_plus := by
  constructor
  · intro hV y hy
    exact SL.Vplus_sub_lift_U_plus ⟨⟨lt_of_lt_of_le hp.1 hy.1, hy.2⟩, lt_of_lt_of_le hV.2 hy.1⟩
  · intro hray
    refine ⟨hp, ?_⟩
    by_contra hle; push Not at hle
    have hmem : SL.psiPlus p.1 ∈ Ico p.2 (p.1 + 1) := ⟨hle, (SL.psiPlus_mem p.1).1.2⟩
    have hU := hray _ hmem
    exact SL.not_mem_C_of_U_plus hU.2 (SL.psiPlus_mem p.1).2

lemma Vminus_sub_lift_U_minus : SL.Vminus ⊆ liftSet SL.U_minus := by
  intro ⟨x, y⟩ ⟨hst, hlt⟩
  have hdisj_C : ∀ t ∈ Ioo x (SL.psiMinus x), (x, t) ∉ liftSet C := fun t ht hC => by
    linarith [SL.psiMinus_le_of_mem hC, ht.2]
  have h1 : x < SL.psiMinus x := (SL.psiMinus_mem x).1.1
  let A : Set ℝ := {t : ℝ | (x, t) ∈ liftSet SL.U_minus}
  let B : Set ℝ := {t : ℝ | (x, t) ∈ liftSet SL.U_plus}
  have hA_open : IsOpen A := (isOpen_liftSet SL.hUm_open).preimage (continuous_const.prodMk continuous_id)
  have hB_open : IsOpen B := (isOpen_liftSet SL.hUp_open).preimage (continuous_const.prodMk continuous_id)
  have hcov : Ioo x (SL.psiMinus x) ⊆ A ∪ B := fun t ht => by
    have htS : (x, t) ∈ StripSet := ⟨ht.1, lt_trans ht.2 (SL.psiMinus_mem x).1.2⟩
    have hnotC : qStrip (x, t) htS ∉ C := fun hC => hdisj_C t ht ⟨htS, hC⟩
    rcases SL.mem_U_plus_or_minus_of_not_C hnotC with hm | hp
    · exact Or.inl ⟨htS, hm⟩
    · exact Or.inr ⟨htS, hp⟩
  have hdisj : Ioo x (SL.psiMinus x) ∩ (A ∩ B) = ∅ := by
    ext t; simp only [A, B, mem_inter_iff, mem_ofPred_eq, mem_empty_iff_false, iff_false]
    rintro ⟨_, ⟨_, hm⟩, ⟨_, hp⟩⟩; exact Set.disjoint_left.mp SL.hDisj hm hp
  set t1 := min ((x + SL.psiMinus x) / 2) (x + SL.δ / 2)
  have ht1_mem : t1 ∈ Ioo x (SL.psiMinus x) :=
    ⟨lt_min (by linarith) (by linarith [SL.hδ_pos]), lt_of_le_of_lt (min_le_left _ _) (by linarith)⟩
  have ht1_S : (x, t1) ∈ StripSet := ⟨ht1_mem.1, lt_trans ht1_mem.2 (SL.psiMinus_mem x).1.2⟩
  have ht1_A : t1 ∈ A := ⟨ht1_S, (SL.hcollar _).1 (by rw [phaseGap_qStrip ht1_S]; linarith [min_le_right ((x + SL.psiMinus x) / 2) (x + SL.δ / 2), SL.hδ_pos])⟩
  by_contra hnotA
  have hy_B : y ∈ B := (hcov ⟨hst.1, hlt⟩).resolve_left hnotA
  have hmeet := isPreconnected_Ioo A B hA_open hB_open hcov ⟨t1, ht1_mem, ht1_A⟩ ⟨y, ⟨hst.1, hlt⟩, hy_B⟩
  rw [hdisj] at hmeet; exact hmeet.ne_empty rfl

lemma Vminus_iff_down_ray {p : ℝ × ℝ} (hp : p ∈ StripSet) :
    p ∈ SL.Vminus ↔ ∀ y ∈ Ioc p.1 p.2, (p.1, y) ∈ liftSet SL.U_minus := by
  constructor
  · intro hV y hy
    exact SL.Vminus_sub_lift_U_minus ⟨⟨hy.1, lt_of_le_of_lt hy.2 hp.2⟩, lt_of_le_of_lt hy.2 hV.2⟩
  · intro hray
    refine ⟨hp, ?_⟩
    by_contra hge; push Not at hge
    have hmem : SL.psiMinus p.1 ∈ Ioc p.1 p.2 := ⟨(SL.psiMinus_mem p.1).1.1, hge⟩
    have hU := hray _ hmem
    exact SL.not_mem_C_of_U_minus hU.2 (SL.psiMinus_mem p.1).2

/-- `V_+` is OPEN in `ℝ × ℝ`! -/
lemma isOpen_Vplus : IsOpen SL.Vplus := by
  rw [Metric.isOpen_iff]; intro ⟨x, y⟩ hV
  have hup := (SL.Vplus_iff_up_ray hV.1).mp hV
  -- Compact vertical segment {x} × [y, x + 1 - δ/2] lies in open liftSet U_plus!
  set ytop := max y (x + 1 - SL.δ / 2)
  have hytop_lt : ytop < x + 1 := max_lt hV.1.2 (by linarith [SL.hδ_pos])
  have hseg_comp : IsCompact ({x} ×ˢ Icc y ytop) := isCompact_singleton.prod isCompact_Icc
  have hseg_sub : ({x} ×ˢ Icc y ytop) ⊆ liftSet SL.U_plus := by
    rintro ⟨x', y'⟩ ⟨hx', hy'⟩
    rw [mem_singleton_iff] at hx'; subst hx'
    exact hup y' ⟨hy'.1, lt_of_le_of_lt hy'.2 hytop_lt⟩
  have hopen_U := isOpen_liftSet SL.hUp_open
  -- By compactness, get uniform ε > 0 so the ε-thickening of {x} × [y, ytop] lies in liftSet U_plus!
  have hcov_ball : ∀ q ∈ ({x} ×ˢ Icc y ytop), ∃ r > 0, Metric.ball q r ⊆ liftSet SL.U_plus :=
    fun q hq => Metric.isOpen_iff.mp hopen_U q (hseg_sub hq)
  -- Easier: use `Metric.exists_isOpen_ball_subset` or finite subcover of `{x} × Icc y ytop` by half-radius balls!
  have hsub_fin : ∃ ε > 0, Ioo (x - ε) (x + ε) ×ˢ Ioo (y - ε) (ytop + ε) ⊆ liftSet SL.U_plus := by
    let rball : ℝ × ℝ → ℝ := fun q => if hq : q ∈ ({x} ×ˢ Icc y ytop) then (hcov_ball q hq).choose / 2 else 1
    have hrball_eq : ∀ q (hq : q ∈ ({x} ×ˢ Icc y ytop)), rball q = (hcov_ball q hq).choose / 2 :=
      fun q hq => by dsimp only [rball]; rw [dite_eq_left_of_eq_true (eq_true hq)]
    have hcov : ({x} ×ˢ Icc y ytop) ⊆ ⋃ q ∈ ({x} ×ˢ Icc y ytop), Metric.ball q (rball q) :=
      fun q hq => mem_iUnion₂.mpr ⟨q, hq, by rw [hrball_eq q hq]; exact Metric.mem_ball_self (half_pos (hcov_ball q hq).choose_spec.1)⟩
    obtain ⟨Fset, hF_sub, hF_fin, hF_cov⟩ := hseg_comp.elim_finite_subcover_image
      (fun q hq => Metric.isOpen_ball) hcov
    let F : Finset (ℝ × ℝ) := hF_fin.toFinset
    have hF_ne : F.Nonempty := by
      have h0 : (x, y) ∈ ({x} ×ˢ Icc y ytop) := ⟨rfl, le_rfl, le_max_left _ _⟩
      obtain ⟨q, hqF, _⟩ := mem_iUnion₂.mp (hF_cov h0)
      exact ⟨q, hF_fin.mem_toFinset.mpr hqF⟩
    -- Take ε = min over q ∈ F of r(q)/2!
    let ε := F.inf' hF_ne rball
    have hε_pos : 0 < ε := (Finset.lt_inf'_iff hF_ne).mpr fun q hqF => by
      have hqs := hF_sub (hF_fin.mem_toFinset.mp hqF); rw [hrball_eq q hqs]
      exact half_pos (hcov_ball q hqs).choose_spec.1
    refine ⟨ε, hε_pos, fun ⟨x', y'⟩ ⟨hx', hy'⟩ => ?_⟩
    set yc := min (max y' y) ytop
    have hyc_mem : (x, yc) ∈ ({x} ×ˢ Icc y ytop) :=
      ⟨rfl, le_min (le_max_right _ _) (le_max_left _ _), min_le_right _ _⟩
    obtain ⟨q, hqFset, hqball⟩ := mem_iUnion₂.mp (hF_cov hyc_mem)
    have hqF : q ∈ F := hF_fin.mem_toFinset.mpr hqFset
    have hqs := hF_sub hqFset
    rw [hrball_eq q hqs] at hqball
    have hε_le : ε ≤ (hcov_ball q hqs).choose / 2 := by
      have := Finset.inf'_le (f := rball) hqF
      rwa [hrball_eq q hqs] at this
    have hdist_c : dist (x', y') (x, yc) < ε := by
      rw [Prod.dist_eq, max_lt_iff, Real.dist_eq, Real.dist_eq, abs_lt, abs_lt]
      refine ⟨⟨by linarith [hx'.1], by linarith [hx'.2]⟩, ?_⟩
      by_cases h1 : y' < y
      · have hyc : yc = y := by dsimp only [yc]; rw [max_eq_right h1.le, min_eq_left (le_max_left _ _)]
        rw [hyc]; exact ⟨by linarith [hy'.1], by linarith⟩
      · push Not at h1
        by_cases h2 : y' ≤ ytop
        · have hyc : yc = y' := by dsimp only [yc]; rw [max_eq_left h1, min_eq_left h2]
          rw [hyc]; exact ⟨by linarith, by linarith⟩
        · push Not at h2
          have hyc : yc = ytop := by dsimp only [yc]; rw [max_eq_left h1, min_eq_right h2.le]
          rw [hyc]; exact ⟨by linarith, by linarith [hy'.2]⟩
    apply (hcov_ball q hqs).choose_spec.2
    rw [Metric.mem_ball]
    calc dist (x', y') q ≤ dist (x', y') (x, yc) + dist (x, yc) q := dist_triangle _ _ _
      _ < ε + (hcov_ball q hqs).choose / 2 := add_lt_add hdist_c (Metric.mem_ball.mp hqball)
      _ ≤ (hcov_ball q hqs).choose := by linarith
  obtain ⟨ε, hε_pos, hbox⟩ := hsub_fin
  obtain ⟨r0, hr0_pos, hr0_strip⟩ := Metric.isOpen_iff.mp isOpen_stripSet (x, y) hV.1
  set r := min (min ε r0) (min (SL.δ / 4) ((x + 1 - ytop) / 2))
  have hr_pos : 0 < r := lt_min (lt_min hε_pos hr0_pos) (lt_min (by linarith [SL.hδ_pos]) (by linarith))
  refine ⟨r, hr_pos, fun ⟨x', y'⟩ hball => ?_⟩
  have hr_le_ε : r ≤ ε := (min_le_left _ _).trans (min_le_left _ _)
  have hr_le_r0 : r ≤ r0 := (min_le_left _ _).trans (min_le_right _ _)
  have hr_le_δ : r ≤ SL.δ / 4 := (min_le_right _ _).trans (min_le_left _ _)
  have hd := Metric.mem_ball.mp hball
  have hst' : (x', y') ∈ StripSet := hr0_strip (lt_of_lt_of_le hd hr_le_r0)
  rw [Prod.dist_eq, max_lt_iff, Real.dist_eq, Real.dist_eq, abs_lt, abs_lt] at hd
  rw [SL.Vplus_iff_up_ray hst']
  intro t ht
  by_cases hle : t ≤ ytop
  · exact hbox ⟨⟨by linarith [hd.1.1], by linarith [hd.1.2]⟩, ⟨by linarith [hd.2.1, ht.1], by linarith⟩⟩
  · push Not at hle
    have htS : (x', t) ∈ StripSet := ⟨lt_of_lt_of_le hst'.1 ht.1, ht.2⟩
    refine ⟨htS, (SL.hcollar _).2 ?_⟩
    rw [phaseGap_qStrip htS]
    have hyt_ge : x + 1 - SL.δ / 2 ≤ ytop := le_max_right _ _
    linarith [hd.1.2, hyt_ge, hr_le_δ]

/-- **Master Slit-Plane Trap Contradiction Lemma**:
If `p₁, p₂ ∈ V_+` have `p₁.1 < x_* < p₂.1` and `α : [0, 1] → liftSet U_+` connects `p₁` to `p₂`
such that whenever `(α t).1 = x_*` we have `(α t).2 < ψ_+(x_*)`, then `False`! -/
lemma slit_plane_trap_contradiction
    {p₁ p₂ : ℝ × ℝ} (hp₁ : p₁ ∈ SL.Vplus) (hp₂ : p₂ ∈ SL.Vplus)
    {xStar : ℝ} (hx₁ : p₁.1 < xStar) (hx₂ : xStar < p₂.1)
    {α : ℝ → ℝ × ℝ} (hα_cont : ContinuousOn α (Icc (0:ℝ) 1))
    (hα0 : α 0 = p₁) (hα1 : α 1 = p₂)
    (hα_sub : ∀ t ∈ Icc (0:ℝ) 1, α t ∈ liftSet SL.U_plus)
    (hα_avoid : ∀ t ∈ Icc (0:ℝ) 1, (α t).1 = xStar → (α t).2 < SL.psiPlus xStar) : False := by
  have hcomp_α : IsCompact (α '' Icc (0:ℝ) 1) := isCompact_Icc.image_of_continuousOn hα_cont
  have hne_α : (α '' Icc (0:ℝ) 1).Nonempty := ⟨p₁, 0, by norm_num, hα0⟩
  obtain ⟨q_x, _, hq_x⟩ := hcomp_α.exists_isMaxOn hne_α continuous_fst.continuousOn
  obtain ⟨q_y, _, hq_y⟩ := hcomp_α.exists_isMaxOn hne_α continuous_snd.continuousOn
  obtain ⟨M, hM1, hM2, hM3, hM4⟩ : ∃ M : ℝ,
      p₁.1 + 1 < M ∧ p₂.1 + 1 < M ∧ SL.psiPlus xStar < M ∧ q_y.2 < M :=
    ⟨max (max (p₁.1 + 1) (p₂.1 + 1)) (max (SL.psiPlus xStar) q_y.2) + 2,
      by linarith [le_max_left (p₁.1 + 1) (p₂.1 + 1), le_max_left (max (p₁.1 + 1) (p₂.1 + 1)) (max (SL.psiPlus xStar) q_y.2)],
      by linarith [le_max_right (p₁.1 + 1) (p₂.1 + 1), le_max_left (max (p₁.1 + 1) (p₂.1 + 1)) (max (SL.psiPlus xStar) q_y.2)],
      by linarith [le_max_left (SL.psiPlus xStar) q_y.2, le_max_right (max (p₁.1 + 1) (p₂.1 + 1)) (max (SL.psiPlus xStar) q_y.2)],
      by linarith [le_max_right (SL.psiPlus xStar) q_y.2, le_max_right (max (p₁.1 + 1) (p₂.1 + 1)) (max (SL.psiPlus xStar) q_y.2)]⟩
  let toC : ℝ × ℝ → ℂ := fun p => ⟨p.1, p.2⟩
  have htoC_cont : Continuous toC :=
    ((Complex.continuous_ofReal.comp continuous_fst).add
      ((Complex.continuous_ofReal.comp continuous_snd).mul (continuous_const (y := Complex.I)))).congr fun p => by
      apply Complex.ext <;> simp [toC]
  let z₀ : ℂ := toC (xStar, SL.psiPlus xStar)
  let A : ℂ := toC (p₁.1, M) - z₀
  let B : ℂ := toC (p₂.1, M) - z₀
  -- 3-piece path γ₁ : [0, 1] → ℂ from A to B (down from (p₁.1, M) to p₁, along α to p₂, up to (p₂.1, M))
  let β : ℝ → ℝ × ℝ := fun t =>
    if t ≤ 1 / 3 then (p₁.1, (1 - 3 * t) * M + (3 * t) * p₁.2)
    else if t ≤ 2 / 3 then α (3 * t - 1)
    else (p₂.1, (3 - 3 * t) * p₂.2 + (3 * t - 2) * M)
  have hβ_cont : ContinuousOn β (Icc (0:ℝ) 1) := by
    have h1 : ContinuousOn (fun t : ℝ => (p₁.1, (1 - 3 * t) * M + (3 * t) * p₁.2)) (Icc (0:ℝ) (1 / 3)) :=
      continuousOn_const.prodMk (((continuous_const.sub (continuous_const.mul continuous_id)).mul continuous_const).add
        ((continuous_const.mul continuous_id).mul continuous_const)).continuousOn
    have h2 : ContinuousOn (fun t : ℝ => α (3 * t - 1)) (Icc (1 / 3 : ℝ) (2 / 3)) :=
      hα_cont.comp ((continuous_const.mul continuous_id).sub continuous_const).continuousOn
        (fun t ht => ⟨by linarith [ht.1], by linarith [ht.2]⟩)
    have h3 : ContinuousOn (fun t : ℝ => (p₂.1, (3 - 3 * t) * p₂.2 + (3 * t - 2) * M)) (Icc (2 / 3 : ℝ) 1) :=
      continuousOn_const.prodMk (((continuous_const.sub (continuous_const.mul continuous_id)).mul continuous_const).add
        (((continuous_const.mul continuous_id).sub continuous_const).mul continuous_const)).continuousOn
    have hp1 : ContinuousOn β (Icc (0:ℝ) (1 / 3)) := h1.congr fun t ht => by dsimp only [β]; simp only [ht.2, ↓reduceIte]
    have hp2 : ContinuousOn β (Icc (1 / 3 : ℝ) (2 / 3)) := h2.congr fun t ht => by
      dsimp only [β]; by_cases hle : t ≤ 1 / 3
      · have heq : t = 1 / 3 := le_antisymm hle ht.1
        subst heq; simp only [le_refl, ↓reduceIte]; norm_num [hα0]
      · simp only [hle, ht.2, ↓reduceIte]
    have hp3 : ContinuousOn β (Icc (2 / 3 : ℝ) 1) := h3.congr fun t ht => by
      dsimp only [β]
      have hnot1 : ¬(t ≤ 1 / 3) := by linarith [ht.1]
      by_cases hle : t ≤ 2 / 3
      · have heq : t = 2 / 3 := le_antisymm hle ht.1
        subst heq; simp only [hnot1, le_refl, ↓reduceIte]; norm_num [hα1]
      · simp only [hnot1, hle, ↓reduceIte]
    have hu12 : Icc (0:ℝ) (2 / 3) = Icc (0:ℝ) (1 / 3) ∪ Icc (1 / 3 : ℝ) (2 / 3) := by
      ext t; simp only [mem_Icc, mem_union]; constructor
      · intro ⟨a, b⟩; by_cases h : t ≤ 1 / 3; exact Or.inl ⟨a, h⟩; exact Or.inr ⟨by linarith, b⟩
      · rintro (⟨a, b⟩ | ⟨a, b⟩) <;> constructor <;> linarith
    have hu : Icc (0:ℝ) 1 = Icc (0:ℝ) (2 / 3) ∪ Icc (2 / 3 : ℝ) 1 := by
      ext t; simp only [mem_Icc, mem_union]; constructor
      · intro ⟨a, b⟩; by_cases h : t ≤ 2 / 3; exact Or.inl ⟨a, h⟩; exact Or.inr ⟨by linarith, b⟩
      · rintro (⟨a, b⟩ | ⟨a, b⟩) <;> constructor <;> linarith
    rw [hu]
    exact ((hu12 ▸ hp1.union_of_isClosed hp2 isClosed_Icc isClosed_Icc)).union_of_isClosed hp3 isClosed_Icc isClosed_Icc
  let γ₁ : ℝ → ℂ := fun t => toC (β t) - z₀
  have hγ₁_cont : ContinuousOn γ₁ (Icc (0:ℝ) 1) := (htoC_cont.comp_continuousOn hβ_cont).sub continuousOn_const
  have hγ₁_0 : γ₁ 0 = A := by dsimp only [γ₁, β, A]; simp only [show (0:ℝ) ≤ 1 / 3 by norm_num, ↓reduceIte]; norm_num
  have hγ₁_1 : γ₁ 1 = B := by
    dsimp only [γ₁, β, B]
    simp only [show ¬((1:ℝ) ≤ 1 / 3) by norm_num, show ¬((1:ℝ) ≤ 2 / 3) by norm_num, ↓reduceIte]; norm_num
  have hA_re : A.re < 0 := by simp only [A, z₀, toC, Complex.sub_re]; linarith
  have hA_im : 0 < A.im := by simp only [A, z₀, toC, Complex.sub_im]; linarith
  have hB_re : 0 < B.re := by simp only [B, z₀, toC, Complex.sub_re]; linarith
  have hB_im : 0 < B.im := by simp only [B, z₀, toC, Complex.sub_im]; linarith
  have havoid : ∀ t ∈ Icc (0:ℝ) 1, ¬((γ₁ t).re = 0 ∧ 0 ≤ (γ₁ t).im) := fun t ht ⟨hre, him⟩ => by
    dsimp only [γ₁, β, z₀, toC] at hre him
    simp only [Complex.sub_re, Complex.sub_im] at hre him
    split_ifs at hre him with h1 h2
    · linarith
    · have h3t : 3 * t - 1 ∈ Icc (0:ℝ) 1 := ⟨by linarith, by linarith⟩
      have hlt := hα_avoid (3 * t - 1) h3t (by linarith)
      linarith
    · linarith
  have hloop := wind_slit_plane_loop_eq_one (z₀ := z₀) hγ₁_cont hγ₁_0 hγ₁_1 hA_re hA_im hB_re hB_im havoid
  let L : ℝ → ℂ := fun t =>
    if t ≤ 1 / 2 then z₀ + γ₁ (2 * t)
    else z₀ + ((2 - 2 * t : ℝ) : ℂ) * B + ((2 * t - 1 : ℝ) : ℂ) * A
  have hL_cont : ContinuousOn L (Icc (0:ℝ) 1) := hloop.1
  have hL_closed : L 1 = L 0 := hloop.2.1
  have hL_wind1 : wind L z₀ = 1 := hloop.2.2.2
  -- Show L '' [0, 1] is disjoint from toC '' (liftSet C)!
  have hL_disj : ∀ w ∈ toC '' liftSet C, ∀ t ∈ Icc (0:ℝ) 1, L t ≠ w := by
    rintro _ ⟨q, hqC, rfl⟩ t ht heq
    have hre := congrArg Complex.re heq
    have him := congrArg Complex.im heq
    dsimp only [L] at hre him
    split_ifs at hre him with hhalf
    · have h2t : 2 * t ∈ Icc (0:ℝ) 1 := ⟨by linarith [ht.1], by linarith [hhalf]⟩
      dsimp only [γ₁, β, z₀, toC] at hre him
      simp only [Complex.add_re, Complex.sub_re, Complex.add_im, Complex.sub_im] at hre him
      split_ifs at hre him with h1 h2
      · have hq1 : q.1 = p₁.1 := by linarith
        have hq2_ge : p₁.2 ≤ q.2 := by nlinarith [hp₁.1.2, hM1, h2t.1, h1]
        have hq_mem : q ∈ SL.Vplus := ⟨hqC.1, lt_of_lt_of_le (hq1 ▸ hp₁.2) hq2_ge⟩
        exact SL.not_mem_C_of_U_plus (SL.Vplus_sub_lift_U_plus hq_mem).2 hqC.2
      · have h3t : 3 * (2 * t) - 1 ∈ Icc (0:ℝ) 1 := ⟨by linarith, by linarith⟩
        have hq_eq : q = α (3 * (2 * t) - 1) := Prod.ext (by linarith) (by linarith)
        exact SL.not_mem_C_of_U_plus (hq_eq ▸ hα_sub _ h3t).2 hqC.2
      · have hq1 : q.1 = p₂.1 := by linarith
        have hq2_ge : p₂.2 ≤ q.2 := by nlinarith [hp₂.1.2, hM2, h2t.2, h2]
        have hq_mem : q ∈ SL.Vplus := ⟨hqC.1, lt_of_lt_of_le (hq1 ▸ hp₂.2) hq2_ge⟩
        exact SL.not_mem_C_of_U_plus (SL.Vplus_sub_lift_U_plus hq_mem).2 hqC.2
    · -- Top horizontal segment: im = M and re ∈ [p₁.1, p₂.1], so q.2 = M > p₂.1 + 1 ≥ q.1 + 1, contradicting q ∈ StripSet!
      dsimp only [A, B, z₀, toC] at hre him
      simp only [Complex.add_re, Complex.mul_re, Complex.sub_re, Complex.ofReal_re, Complex.ofReal_im,
        Complex.add_im, Complex.mul_im, Complex.sub_im, zero_mul, sub_zero, add_zero] at hre him
      have hq2_eq : q.2 = M := by linarith
      have hq1_le : q.1 ≤ p₂.1 := by nlinarith [hx₁, hx₂, ht.2, hhalf]
      linarith [hqC.1.2, hM2]
  -- Pick z_far ∈ toC '' liftSet C with re strictly greater than max_{t ∈ [0,1]} (L t).re!
  obtain ⟨hC_conn, hC_unb⟩ := SL.liftC_connected_and_unbounded
  obtain ⟨q_far, hq_far_C, hq_far_gt⟩ := hC_unb (max p₂.1 q_x.1 + 2)
  have hwind0 : wind L (toC q_far) = 0 := by
    refine wind_eq_zero_of_re_neg hL_cont hL_closed fun t ht => ?_
    rw [Complex.sub_re]; dsimp only [L]
    split_ifs with hhalf
    · have h2t : 2 * t ∈ Icc (0:ℝ) 1 := ⟨by linarith [ht.1], by linarith [hhalf]⟩
      dsimp only [γ₁, β, z₀, toC]
      simp only [Complex.add_re, Complex.sub_re]
      split_ifs with h1 h2
      · linarith [le_max_left p₂.1 q_x.1]
      · have h3t : 3 * (2 * t) - 1 ∈ Icc (0:ℝ) 1 := ⟨by linarith, by linarith⟩
        have hle : (α (3 * (2 * t) - 1)).1 ≤ q_x.1 := hq_x ⟨_, h3t, rfl⟩
        linarith [le_max_right p₂.1 q_x.1]
      · linarith [le_max_left p₂.1 q_x.1]
    · dsimp only [A, B, z₀, toC]
      simp only [Complex.add_re, Complex.mul_re, Complex.sub_re, Complex.ofReal_re, Complex.ofReal_im, zero_mul, sub_zero]
      have hle : (2 - 2 * t) * p₂.1 + (2 * t - 1) * p₁.1 ≤ p₂.1 := by nlinarith [hx₁, hx₂, ht.2, hhalf]
      linarith [le_max_left p₂.1 q_x.1]
  have hC_C_conn : IsConnected (toC '' liftSet C) := hC_conn.image toC htoC_cont.continuousOn
  have heq_w : wind L z₀ = wind L (toC q_far) :=
    wind_const_on_connected hL_cont hL_closed hC_C_conn hL_disj
      ⟨(xStar, SL.psiPlus xStar), SL.psiPlus_mem xStar, rfl⟩ ⟨q_far, hq_far_C, rfl⟩
  linarith [hL_wind1, hwind0]

/-- **4-Line Ball Convexity Lemma**: inside ANY open ball `B ⊆ liftSet U_+`, if `p₁, p₂ ∈ B ∩ V_+`
with `p₁.1 < x < p₂.1`, then EVERY `(x, y) ∈ B` lies in `V_+`! -/
lemma ball_Vplus_convex_x {q0 : ℝ × ℝ} {r : ℝ} (hB : Metric.ball q0 r ⊆ liftSet SL.U_plus)
    {p₁ p₂ : ℝ × ℝ} (hp₁B : p₁ ∈ Metric.ball q0 r) (hp₁V : p₁ ∈ SL.Vplus)
    (hp₂B : p₂ ∈ Metric.ball q0 r) (hp₂V : p₂ ∈ SL.Vplus)
    {p : ℝ × ℝ} (hpB : p ∈ Metric.ball q0 r) (hx1 : p₁.1 < p.1) (hx2 : p.1 < p₂.1) :
    p ∈ SL.Vplus := by
  by_contra hnotV
  have hle_psi : p.2 ≤ SL.psiPlus p.1 := by
    by_contra hgt; push Not at hgt; exact hnotV ⟨(hB hpB).1, hgt⟩
  -- Every point (p.1, y) in Metric.ball q0 r has y < psiPlus p.1!
  have hball_below : ∀ y : ℝ, (p.1, y) ∈ Metric.ball q0 r → y < SL.psiPlus p.1 := by
    intro y hyB
    by_contra hge; push Not at hge
    have hseg_sub : ∀ s ∈ Icc p.2 y, (p.1, s) ∈ Metric.ball q0 r := fun s hs => by
      have hconv := convex_ball q0 r
      by_cases heq : p.2 = y
      · have hs_eq : s = y := le_antisymm hs.2 (heq ▸ hs.1); rwa [hs_eq]
      · have hlt : p.2 < y := lt_of_le_of_ne (hs.1.trans hs.2) heq
        let t := (s - p.2) / (y - p.2)
        have ht0 : 0 ≤ t := div_nonneg (sub_nonneg.mpr hs.1) (sub_pos.mpr hlt).le
        have ht1 : 0 ≤ 1 - t := by rw [sub_nonneg, div_le_one (sub_pos.mpr hlt)]; linarith [hs.2]
        have hcomb := hconv hpB hyB ht1 ht0 (by ring)
        have heq_p : (1 - t) • p + t • (p.1, y) = (p.1, s) := by
          apply Prod.ext
          · simp only [Prod.fst_add, Prod.smul_fst, smul_eq_mul]; ring
          · simp only [Prod.snd_add, Prod.smul_snd, smul_eq_mul]; dsimp only [t]
            field_simp [(sub_pos.mpr hlt).ne']; ring
        rwa [heq_p] at hcomb
    have hpsi_mem : (p.1, SL.psiPlus p.1) ∈ Metric.ball q0 r := hseg_sub _ ⟨hle_psi, hge⟩
    exact SL.not_mem_C_of_U_plus (hB hpsi_mem).2 (SL.psiPlus_mem p.1).2
  -- Straight segment α from p₁ to p₂ inside convex Metric.ball q0 r contradicts slit_plane_trap_contradiction!
  let α : ℝ → ℝ × ℝ := fun t => ((1 - t) * p₁.1 + t * p₂.1, (1 - t) * p₁.2 + t * p₂.2)
  have hα_cont : ContinuousOn α (Icc (0:ℝ) 1) :=
    ((((continuous_const.sub continuous_id).mul continuous_const).add (continuous_id.mul continuous_const)).prodMk
     (((continuous_const.sub continuous_id).mul continuous_const).add (continuous_id.mul continuous_const))).continuousOn
  have hα_ball : ∀ t ∈ Icc (0:ℝ) 1, α t ∈ Metric.ball q0 r := fun t ht => by
    have h := convex_ball q0 r hp₁B hp₂B (sub_nonneg.mpr ht.2) ht.1 (by ring)
    have heq : (1 - t) • p₁ + t • p₂ = α t := Prod.ext rfl rfl
    rwa [← heq]
  exact SL.slit_plane_trap_contradiction hp₁V hp₂V hx1 hx2 hα_cont
    (by simp [α]) (by simp [α]) (fun t ht => hB (hα_ball t ht))
    (fun t ht hxt => hball_below (α t).2 (by rw [← hxt]; exact hα_ball t ht))

/-- **Cave Structure Theorem**: Every connected component `K` of `liftSet U_+ \ closure V_+`
has nonempty mouth `M_K = frontier K ∩ liftSet U_+` lying on a SINGLE vertical line `{x = x_K}`,
and has a pure Left or Right orientation with exact half-ball splitting around every `q ∈ M_K`! -/
lemma cave_structure {K : Set (ℝ × ℝ)} {p0 : ℝ × ℝ}
    (hp0 : p0 ∈ liftSet SL.U_plus \ closure SL.Vplus)
    (hK_eq : K = connectedComponentIn (liftSet SL.U_plus \ closure SL.Vplus) p0) :
    let M := frontier K ∩ liftSet SL.U_plus
    M.Nonempty ∧
    ∃ x_K : ℝ, (∀ q ∈ M, q.1 = x_K) ∧
      ((∀ q ∈ M, ∃ r > 0, Metric.ball q r ⊆ liftSet SL.U_plus ∧
          (∀ z ∈ Metric.ball q r, z.1 < x_K → z ∈ SL.Vplus) ∧
          (∀ z ∈ Metric.ball q r, z.1 = x_K → z ∈ M) ∧
          (∀ z ∈ Metric.ball q r, x_K < z.1 → z ∈ K)) ∨
       (∀ q ∈ M, ∃ r > 0, Metric.ball q r ⊆ liftSet SL.U_plus ∧
          (∀ z ∈ Metric.ball q r, x_K < z.1 → z ∈ SL.Vplus) ∧
          (∀ z ∈ Metric.ball q r, z.1 = x_K → z ∈ M) ∧
          (∀ z ∈ Metric.ball q r, z.1 < x_K → z ∈ K))) := by
  intro M
  have hopen_U := isOpen_liftSet SL.hUp_open
  have hopen_diff : IsOpen (liftSet SL.U_plus \ closure SL.Vplus) := hopen_U.sdiff isClosed_closure
  have hK_open : IsOpen K := hK_eq ▸ hopen_diff.connectedComponentIn
  have hK_conn : IsConnected K := hK_eq ▸ isConnected_connectedComponentIn_iff.mpr hp0
  have hK_pc : IsPathConnected K := (hK_open.isConnected_iff_isPathConnected).mp hK_conn
  have hK_sub : K ⊆ liftSet SL.U_plus \ closure SL.Vplus := hK_eq ▸ connectedComponentIn_subset _ _
  have hK_cl_in_diff : closure K ∩ (liftSet SL.U_plus \ closure SL.Vplus) ⊆ K := by
    intro y ⟨hy_cl, hy_d⟩
    have hKy_open : IsOpen (connectedComponentIn (liftSet SL.U_plus \ closure SL.Vplus) y) :=
      hopen_diff.connectedComponentIn
    obtain ⟨u, hu_y, hu_K⟩ := mem_closure_iff.mp hy_cl _ hKy_open (mem_connectedComponentIn hy_d)
    rw [hK_eq] at hu_K ⊢
    exact ((connectedComponentIn_eq hu_y).trans (connectedComponentIn_eq hu_K).symm) ▸ mem_connectedComponentIn hy_d
  have hM_sub_frV : M ⊆ frontier SL.Vplus ∩ liftSet SL.U_plus := fun q ⟨hq_fr, hq_U⟩ => by
    have hq_clV : q ∈ closure SL.Vplus := by
      by_contra hnot
      exact hq_fr.2 (hK_open.interior_eq.symm ▸ hK_cl_in_diff ⟨hq_fr.1, hq_U, hnot⟩)
    have hq_nV : q ∉ SL.Vplus := fun hqV => by
      obtain ⟨u, huV, huK⟩ := mem_closure_iff.mp hq_fr.1 SL.Vplus SL.isOpen_Vplus hqV
      exact (hK_sub huK).2 (subset_closure huV)
    exact ⟨⟨hq_clV, SL.isOpen_Vplus.interior_eq.symm ▸ hq_nV⟩, hq_U⟩
  -- 1. M is nonempty (because liftSet U_plus is connected and contains both K and Vplus)!
  have hM_ne : M.Nonempty := by
    by_contra hemp; rw [not_nonempty_iff_eq_empty] at hemp
    have hK_cl_in_U : closure K ∩ liftSet SL.U_plus ⊆ K := fun q ⟨hqcl, hqU⟩ => by
      by_contra hnotK
      have hqM : q ∈ M := ⟨⟨hqcl, hK_open.interior_eq.symm ▸ hnotK⟩, hqU⟩
      rw [hemp] at hqM; exact hqM
    have hRest_open : IsOpen (liftSet SL.U_plus \ K) := by
      rw [show liftSet SL.U_plus \ K = liftSet SL.U_plus \ closure K from by
        ext q; simp only [Set.mem_sdiff]; exact ⟨fun ⟨hU, hnK⟩ => ⟨hU, fun hcl => hnK (hK_cl_in_U ⟨hcl, hU⟩)⟩,
          fun ⟨hU, hncl⟩ => ⟨hU, fun hK => hncl (subset_closure hK)⟩⟩]
      exact hopen_U.sdiff isClosed_closure
    have hV_ne : (liftSet SL.U_plus \ K).Nonempty := by
      let δ0 := min SL.δ (1 / 2)
      have hδ0_pos : 0 < δ0 := lt_min SL.hδ_pos (by norm_num)
      have h0 : ((0 : ℝ), 1 - δ0 / 2) ∈ StripSet := ⟨by linarith [min_le_right SL.δ (1 / 2)], by linarith⟩
      have h0V : ((0 : ℝ), 1 - δ0 / 2) ∈ SL.Vplus := by
        rw [SL.Vplus_iff_up_ray h0]; intro y hy
        have hyS : ((0 : ℝ), y) ∈ StripSet := ⟨lt_of_lt_of_le h0.1 hy.1, hy.2⟩
        exact ⟨hyS, (SL.hcollar _).2 (by rw [phaseGap_qStrip hyS]; linarith [hy.1, min_le_left SL.δ (1 / 2)])⟩
      exact ⟨(0, 1 - δ0 / 2), SL.Vplus_sub_lift_U_plus h0V, fun hK => (hK_sub hK).2 (subset_closure h0V)⟩
    have hmeet := SL.isConnected_lift_U_plus.isPreconnected K (liftSet SL.U_plus \ K) hK_open hRest_open
      (fun q hq => by by_cases h : q ∈ K; exact Or.inl h; exact Or.inr ⟨hq, h⟩)
      ⟨p0, hp0.1, hK_eq ▸ mem_connectedComponentIn hp0⟩
      ⟨hV_ne.choose, hV_ne.choose_spec.1, hV_ne.choose_spec⟩
    obtain ⟨w, _, hwK, _, hwnK⟩ := hmeet; exact hwnK hwK
  -- Helper: join p₁ ∈ B(q₁, ε) ∩ V_+ to p₂ ∈ B(q₂, ε) ∩ V_+ via K, staying in B(q₁, ε) ∪ K ∪ B(q₂, ε)!
  have hjoin_via_K : ∀ {q₁ q₂ : ℝ × ℝ} {ε₁ ε₂ : ℝ},
      q₁ ∈ M → q₂ ∈ M → 0 < ε₁ → 0 < ε₂ →
      Metric.ball q₁ ε₁ ⊆ liftSet SL.U_plus → Metric.ball q₂ ε₂ ⊆ liftSet SL.U_plus →
      ∀ {p₁ p₂ : ℝ × ℝ}, p₁ ∈ Metric.ball q₁ ε₁ → p₂ ∈ Metric.ball q₂ ε₂ →
      ∃ α : ℝ → ℝ × ℝ, ContinuousOn α (Icc (0:ℝ) 1) ∧ α 0 = p₁ ∧ α 1 = p₂ ∧
        ∀ t ∈ Icc (0:ℝ) 1, α t ∈ Metric.ball q₁ ε₁ ∪ K ∪ Metric.ball q₂ ε₂ := by
    intro q₁ q₂ ε₁ ε₂ hq₁ hq₂ hε₁ hε₂ hB₁ hB₂ p₁ p₂ hp₁ hp₂
    obtain ⟨r₁, hr₁B, hr₁K⟩ := mem_closure_iff.mp hq₁.1.1 _ Metric.isOpen_ball (Metric.mem_ball_self hε₁)
    obtain ⟨r₂, hr₂B, hr₂K⟩ := mem_closure_iff.mp hq₂.1.1 _ Metric.isOpen_ball (Metric.mem_ball_self hε₂)
    obtain ⟨γK, hγK⟩ := hK_pc.joinedIn r₁ hr₁K r₂ hr₂K
    -- Avoid dependent subtype inside `if` by clamping input of γK!
    let cl : ℝ → Icc (0:ℝ) 1 := fun s => ⟨min (max s 0) 1, le_min (le_max_right _ _) zero_le_one, min_le_right _ _⟩
    have hcl_cont : Continuous cl := Continuous.subtype_mk ((continuous_id.max continuous_const).min continuous_const) _
    let α' : ℝ → ℝ × ℝ := fun t =>
      if t ≤ 1 / 3 then (1 - 3 * t) • p₁ + (3 * t) • r₁
      else if t ≤ 2 / 3 then γK (cl (3 * t - 1))
      else (3 - 3 * t) • r₂ + (3 * t - 2) • p₂
    have hα'_cont : ContinuousOn α' (Icc (0:ℝ) 1) := by
      have h1 : ContinuousOn (fun t : ℝ => (1 - 3 * t) • p₁ + (3 * t) • r₁) (Icc (0:ℝ) (1 / 3)) :=
        (((continuous_const.sub (continuous_const.mul continuous_id)).smul continuous_const).add
          ((continuous_const.mul continuous_id).smul continuous_const)).continuousOn
      have h2 : ContinuousOn (fun t : ℝ => γK (cl (3 * t - 1))) (Icc (1 / 3 : ℝ) (2 / 3)) :=
        (γK.continuous.comp (hcl_cont.comp ((continuous_const.mul continuous_id).sub continuous_const))).continuousOn
      have h3 : ContinuousOn (fun t : ℝ => (3 - 3 * t) • r₂ + (3 * t - 2) • p₂) (Icc (2 / 3 : ℝ) 1) :=
        (((continuous_const.sub (continuous_const.mul continuous_id)).smul continuous_const).add
          (((continuous_const.mul continuous_id).sub continuous_const).smul continuous_const)).continuousOn
      have hp1 : ContinuousOn α' (Icc (0:ℝ) (1 / 3)) := h1.congr fun t ht => by dsimp only [α']; simp only [ht.2, ↓reduceIte]
      have hp2 : ContinuousOn α' (Icc (1 / 3 : ℝ) (2 / 3)) := h2.congr fun t ht => by
        dsimp only [α']; by_cases hle : t ≤ 1 / 3
        · have heq : t = 1 / 3 := le_antisymm hle ht.1
          subst heq; simp only [le_refl, ↓reduceIte]
          have hcl0 : cl (3 * (1 / 3) - 1) = 0 := Subtype.ext (by simp [cl])
          rw [hcl0, γK.source]; norm_num
        · simp only [hle, ht.2, ↓reduceIte]
      have hp3 : ContinuousOn α' (Icc (2 / 3 : ℝ) 1) := h3.congr fun t ht => by
        dsimp only [α']
        have hnot1 : ¬(t ≤ 1 / 3) := by linarith [ht.1]
        by_cases hle : t ≤ 2 / 3
        · have heq : t = 2 / 3 := le_antisymm hle ht.1
          subst heq; simp only [hnot1, le_refl, ↓reduceIte]
          have hcl1 : cl (3 * (2 / 3) - 1) = 1 := Subtype.ext (by dsimp only [cl]; norm_num)
          rw [hcl1, γK.target]; norm_num
        · simp only [hnot1, hle, ↓reduceIte]
      have hu12 : Icc (0:ℝ) (2 / 3) = Icc (0:ℝ) (1 / 3) ∪ Icc (1 / 3 : ℝ) (2 / 3) := by
        ext t; simp only [mem_Icc, mem_union]; constructor
        · intro ⟨a, b⟩; by_cases h : t ≤ 1 / 3; exact Or.inl ⟨a, h⟩; exact Or.inr ⟨by linarith, b⟩
        · rintro (⟨a, b⟩ | ⟨a, b⟩) <;> constructor <;> linarith
      have hu : Icc (0:ℝ) 1 = Icc (0:ℝ) (2 / 3) ∪ Icc (2 / 3 : ℝ) 1 := by
        ext t; simp only [mem_Icc, mem_union]; constructor
        · intro ⟨a, b⟩; by_cases h : t ≤ 2 / 3; exact Or.inl ⟨a, h⟩; exact Or.inr ⟨by linarith, b⟩
        · rintro (⟨a, b⟩ | ⟨a, b⟩) <;> constructor <;> linarith
      rw [hu]
      exact ((hu12 ▸ hp1.union_of_isClosed hp2 isClosed_Icc isClosed_Icc)).union_of_isClosed hp3 isClosed_Icc isClosed_Icc
    refine ⟨α', hα'_cont, ?_, ?_, fun t ht => ?_⟩
    · dsimp only [α']; simp only [show (0:ℝ) ≤ 1 / 3 by norm_num, ↓reduceIte]; norm_num
    · dsimp only [α']; simp only [show ¬((1:ℝ) ≤ 1 / 3) by norm_num, show ¬((1:ℝ) ≤ 2 / 3) by norm_num, ↓reduceIte]; norm_num
    · dsimp only [α']; split_ifs with h1 h2
      · exact Or.inl (Or.inl (convex_ball q₁ ε₁ hp₁ hr₁B (by linarith) (by linarith [ht.1]) (by ring)))
      · exact Or.inl (Or.inr (hγK _))
      · exact Or.inr (convex_ball q₂ ε₂ hr₂B hp₂ (by linarith [ht.2]) (by linarith) (by ring))
  -- 2. Single vertical line x_K: ∀ q₁, q₂ ∈ M, q₁.1 = q₂.1!
  have hsingle_x : ∀ q₁ ∈ M, ∀ q₂ ∈ M, q₁.1 = q₂.1 := by
    have hlt_false : ∀ q₁ ∈ M, ∀ q₂ ∈ M, q₁.1 < q₂.1 → False := by
      intro q₁ hq₁ q₂ hq₂ hlt
      obtain ⟨r₁, hr₁, hB₁⟩ := Metric.isOpen_iff.mp hopen_U q₁ hq₁.2
      obtain ⟨r₂, hr₂, hB₂⟩ := Metric.isOpen_iff.mp hopen_U q₂ hq₂.2
      set ε := min (min r₁ r₂) ((q₂.1 - q₁.1) / 3)
      have hε_pos : 0 < ε := lt_min (lt_min hr₁ hr₂) (by linarith)
      have hB₁' : Metric.ball q₁ ε ⊆ liftSet SL.U_plus :=
        (Metric.ball_subset_ball ((min_le_left _ _).trans (min_le_left _ _))).trans hB₁
      have hB₂' : Metric.ball q₂ ε ⊆ liftSet SL.U_plus :=
        (Metric.ball_subset_ball ((min_le_left _ _).trans (min_le_right _ _))).trans hB₂
      obtain ⟨p₁, hp₁B, hp₁V⟩ := mem_closure_iff.mp (hM_sub_frV hq₁).1.1 _ Metric.isOpen_ball (Metric.mem_ball_self hε_pos)
      obtain ⟨p₂, hp₂B, hp₂V⟩ := mem_closure_iff.mp (hM_sub_frV hq₂).1.1 _ Metric.isOpen_ball (Metric.mem_ball_self hε_pos)
      obtain ⟨α, hα_cont, hα0, hα1, hα_mem⟩ := hjoin_via_K hq₁ hq₂ hε_pos hε_pos hB₁' hB₂' hp₁B hp₂B
      set xStar := (q₁.1 + q₂.1) / 2
      have hε_le : ε ≤ (q₂.1 - q₁.1) / 3 := min_le_right _ _
      have hx1 : p₁.1 < xStar := by
        have hd := Metric.mem_ball.mp hp₁B; rw [Prod.dist_eq, max_lt_iff, Real.dist_eq, abs_lt] at hd
        dsimp only [xStar]; linarith [hd.1.2, hε_le]
      have hx2 : xStar < p₂.1 := by
        have hd := Metric.mem_ball.mp hp₂B; rw [Prod.dist_eq, max_lt_iff, Real.dist_eq, abs_lt] at hd
        dsimp only [xStar]; linarith [hd.1.1, hε_le]
      refine SL.slit_plane_trap_contradiction hp₁V hp₂V hx1 hx2 hα_cont hα0 hα1
        (fun t ht => ?_) (fun t ht hxt => ?_)
      · rcases hα_mem t ht with (h | h) | h
        · exact hB₁' h
        · exact (hK_sub h).1
        · exact hB₂' h
      · rcases hα_mem t ht with (h | h) | h
        · exfalso; have hd := Metric.mem_ball.mp h; rw [Prod.dist_eq, max_lt_iff, Real.dist_eq, abs_lt] at hd
          dsimp only [xStar] at hxt; linarith [hd.1.2, hε_le]
        · by_contra hge; push Not at hge
          rcases eq_or_lt_of_le hge with heq | hgt
          · have hq_eq : α t = (xStar, SL.psiPlus xStar) := Prod.ext hxt heq.symm
            exact SL.not_mem_C_of_U_plus (hK_sub h).1.2 (qStrip_congr hq_eq ▸ (SL.psiPlus_mem xStar).2)
          · exact (hK_sub h).2 (subset_closure ⟨(hK_sub h).1.1, by rwa [hxt]⟩)
        · exfalso; have hd := Metric.mem_ball.mp h; rw [Prod.dist_eq, max_lt_iff, Real.dist_eq, abs_lt] at hd
          dsimp only [xStar] at hxt; linarith [hd.1.1, hε_le]
    intro q₁ hq₁ q₂ hq₂
    by_contra hne
    rcases lt_or_gt_of_ne hne with h | h
    · exact hlt_false q₁ hq₁ q₂ hq₂ h
    · exact hlt_false q₂ hq₂ q₁ hq₁ h
  obtain ⟨q0, hq0⟩ := hM_ne
  set x_K := q0.1
  have hM_x : ∀ q ∈ M, q.1 = x_K := fun q hq => hsingle_x q hq q0 hq0
  -- 3. Every q ∈ M has q.2 < psiPlus x_K, and V_+ cannot lie on BOTH sides of x_K near M!
  have hM_below : ∀ q ∈ M, q.2 < SL.psiPlus x_K := fun q hq => by
    have hxq := hM_x q hq
    have hq_nV : q ∉ SL.Vplus := fun hV => (hM_sub_frV hq).1.2 (SL.isOpen_Vplus.interior_eq.symm ▸ hV)
    have hle : q.2 ≤ SL.psiPlus x_K := by
      by_contra hgt; push Not at hgt; exact hq_nV ⟨hq.2.1, hxq ▸ hgt⟩
    exact lt_of_le_of_ne hle fun heq => by
      have hq_eq : q = (x_K, SL.psiPlus x_K) := Prod.ext hxq heq
      exact SL.not_mem_C_of_U_plus hq.2.2 (qStrip_congr hq_eq ▸ (SL.psiPlus_mem x_K).2)
  have hno_both_sides : ¬((∃ q₁ ∈ M, ∀ ε > 0, ∃ p₁ ∈ Metric.ball q₁ ε ∩ SL.Vplus, p₁.1 < x_K) ∧
                          (∃ q₂ ∈ M, ∀ ε > 0, ∃ p₂ ∈ Metric.ball q₂ ε ∩ SL.Vplus, x_K < p₂.1)) := by
    rintro ⟨⟨q₁, hq₁, hL⟩, ⟨q₂, hq₂, hR⟩⟩
    obtain ⟨r₁, hr₁, hB₁⟩ := Metric.isOpen_iff.mp hopen_U q₁ hq₁.2
    obtain ⟨r₂, hr₂, hB₂⟩ := Metric.isOpen_iff.mp hopen_U q₂ hq₂.2
    set ε₁ := min r₁ ((SL.psiPlus x_K - q₁.2) / 2)
    set ε₂ := min r₂ ((SL.psiPlus x_K - q₂.2) / 2)
    have hε₁ : 0 < ε₁ := lt_min hr₁ (half_pos (sub_pos.mpr (hM_below q₁ hq₁)))
    have hε₂ : 0 < ε₂ := lt_min hr₂ (half_pos (sub_pos.mpr (hM_below q₂ hq₂)))
    have hB₁' : Metric.ball q₁ ε₁ ⊆ liftSet SL.U_plus := (Metric.ball_subset_ball (min_le_left _ _)).trans hB₁
    have hB₂' : Metric.ball q₂ ε₂ ⊆ liftSet SL.U_plus := (Metric.ball_subset_ball (min_le_left _ _)).trans hB₂
    obtain ⟨p₁, ⟨hp₁B, hp₁V⟩, hp₁_lt⟩ := hL ε₁ hε₁
    obtain ⟨p₂, ⟨hp₂B, hp₂V⟩, hp₂_gt⟩ := hR ε₂ hε₂
    obtain ⟨α, hα_cont, hα0, hα1, hα_mem⟩ := hjoin_via_K hq₁ hq₂ hε₁ hε₂ hB₁' hB₂' hp₁B hp₂B
    refine SL.slit_plane_trap_contradiction hp₁V hp₂V hp₁_lt hp₂_gt hα_cont hα0 hα1
      (fun t ht => ?_) (fun t ht hxt => ?_)
    · rcases hα_mem t ht with (h | h) | h
      · exact hB₁' h
      · exact (hK_sub h).1
      · exact hB₂' h
    · rcases hα_mem t ht with (h | h) | h
      · have hd := Metric.mem_ball.mp h; rw [Prod.dist_eq, max_lt_iff, Real.dist_eq, Real.dist_eq, abs_lt, abs_lt] at hd
        linarith [min_le_right r₁ ((SL.psiPlus x_K - q₁.2) / 2)]
      · by_contra hge; push Not at hge
        rcases eq_or_lt_of_le hge with heq | hgt
        · have hq_eq : α t = (x_K, SL.psiPlus x_K) := Prod.ext hxt heq.symm
          exact SL.not_mem_C_of_U_plus (hK_sub h).1.2 (qStrip_congr hq_eq ▸ (SL.psiPlus_mem x_K).2)
        · exact (hK_sub h).2 (subset_closure ⟨(hK_sub h).1.1, by rwa [hxt]⟩)
      · have hd := Metric.mem_ball.mp h; rw [Prod.dist_eq, max_lt_iff, Real.dist_eq, Real.dist_eq, abs_lt, abs_lt] at hd
        linarith [min_le_right r₂ ((SL.psiPlus x_K - q₂.2) / 2)]
  -- Also note: near any q ∈ M, V_+ meets EVERY ball B(q, ε), and cannot have p.1 = x_K (since y < psiPlus x_K)!
  have hsome_side : ∀ q ∈ M, (∀ ε > 0, ∃ p ∈ Metric.ball q ε ∩ SL.Vplus, p.1 < x_K) ∨
      (∀ ε > 0, ∃ p ∈ Metric.ball q ε ∩ SL.Vplus, x_K < p.1) := by
    intro q hq
    by_contra hneither; push Not at hneither
    obtain ⟨⟨ε₁, hε₁, hnoL⟩, ⟨ε₂, hε₂, hnoR⟩⟩ := hneither
    set ε := min (min ε₁ ε₂) ((SL.psiPlus x_K - q.2) / 2)
    have hε : 0 < ε := lt_min (lt_min hε₁ hε₂) (half_pos (sub_pos.mpr (hM_below q hq)))
    obtain ⟨p, hpB, hpV⟩ := mem_closure_iff.mp (hM_sub_frV hq).1.1 _ Metric.isOpen_ball (Metric.mem_ball_self hε)
    have hpB₁ : p ∈ Metric.ball q ε₁ := Metric.ball_subset_ball ((min_le_left _ _).trans (min_le_left _ _)) hpB
    have hpB₂ : p ∈ Metric.ball q ε₂ := Metric.ball_subset_ball ((min_le_left _ _).trans (min_le_right _ _)) hpB
    have hx_eq : p.1 = x_K := le_antisymm (hnoR p ⟨hpB₂, hpV⟩) (hnoL p ⟨hpB₁, hpV⟩)
    have hd := Metric.mem_ball.mp hpB; rw [Prod.dist_eq, max_lt_iff, Real.dist_eq, Real.dist_eq, abs_lt, abs_lt] at hd
    have hlt : p.2 < SL.psiPlus x_K := by linarith [min_le_right (min ε₁ ε₂) ((SL.psiPlus x_K - q.2) / 2)]
    linarith [hx_eq ▸ hpV.2]
  -- 4. Exact half-ball splitting for whichever side V_+ is on!
  refine ⟨⟨q0, hq0⟩, x_K, hM_x, ?_⟩
  rcases hsome_side q0 hq0 with hL0 | hR0
  · -- Right-cave: V_+ is on the LEFT (x < x_K), K is on the RIGHT (x > x_K)!
    left
    intro q hq
    have hnoR_q : ∃ ε_R > 0, ∀ p ∈ Metric.ball q ε_R ∩ SL.Vplus, p.1 ≤ x_K := by
      by_contra hall; push Not at hall
      exact hno_both_sides ⟨⟨q0, hq0, hL0⟩, ⟨q, hq, hall⟩⟩
    obtain ⟨ε_R, hεR, hnoR⟩ := hnoR_q
    obtain ⟨rU, hrU, hBU⟩ := Metric.isOpen_iff.mp hopen_U q hq.2
    set r0 := min (min rU ε_R) ((SL.psiPlus x_K - q.2) / 2)
    have hr0 : 0 < r0 := lt_min (lt_min hrU hεR) (half_pos (sub_pos.mpr (hM_below q hq)))
    have hB0_U : Metric.ball q r0 ⊆ liftSet SL.U_plus := (Metric.ball_subset_ball ((min_le_left _ _).trans (min_le_left _ _))).trans hBU
    have hB0_noR : ∀ p ∈ Metric.ball q r0 ∩ SL.Vplus, p.1 < x_K := fun p ⟨hpB, hpV⟩ => by
      have hle := hnoR p ⟨Metric.ball_subset_ball ((min_le_left _ _).trans (min_le_right _ _)) hpB, hpV⟩
      refine lt_of_le_of_ne hle fun hEq => ?_
      have hd := Metric.mem_ball.mp hpB; rw [Prod.dist_eq, max_lt_iff, Real.dist_eq, Real.dist_eq, abs_lt, abs_lt] at hd
      have hlt : p.2 < SL.psiPlus x_K := by linarith [min_le_right (min rU ε_R) ((SL.psiPlus x_K - q.2) / 2)]
      linarith [hEq ▸ hpV.2]
    -- Since q ∈ closure V_+, pick p_L ∈ B(q, r0) ∩ V_+ with p_L.1 < x_K!
    obtain ⟨pL, hpLB, hpLV⟩ := mem_closure_iff.mp (hM_sub_frV hq).1.1 _ Metric.isOpen_ball (Metric.mem_ball_self hr0)
    have hpL_lt : pL.1 < x_K := hB0_noR pL ⟨hpLB, hpLV⟩
    set r := min (r0 / 2) ((x_K - pL.1) / 2)
    have hr_pos : 0 < r := lt_min (half_pos hr0) (half_pos (sub_pos.mpr hpL_lt))
    have hBr_sub : Metric.ball q r ⊆ Metric.ball q r0 := Metric.ball_subset_ball ((min_le_left _ _).trans (half_le_self hr0.le))
    have hLeft_V : ∀ z ∈ Metric.ball q r, z.1 < x_K → z ∈ SL.Vplus := fun z hzB hz_lt => by
      -- Since q ∈ closure V_+, pick p₂ ∈ B(q, min r0 (x_K - z.1)) ∩ V_+; then pL.1 < z.1 < p₂.1 < x_K!
      have hδ2 : 0 < min r0 (x_K - z.1) := lt_min hr0 (sub_pos.mpr hz_lt)
      obtain ⟨p₂, hp₂B, hp₂V⟩ := mem_closure_iff.mp (hM_sub_frV hq).1.1 _ Metric.isOpen_ball (Metric.mem_ball_self hδ2)
      have hp₂B0 : p₂ ∈ Metric.ball q r0 := Metric.ball_subset_ball (min_le_left _ _) hp₂B
      have hz_gt_pL : pL.1 < z.1 := by
        have hd := Metric.mem_ball.mp hzB; rw [Prod.dist_eq, max_lt_iff, Real.dist_eq, abs_lt] at hd
        linarith [hM_x q hq, min_le_right (r0 / 2) ((x_K - pL.1) / 2)]
      have hz_lt_p2 : z.1 < p₂.1 := by
        have hd := Metric.mem_ball.mp hp₂B; rw [Prod.dist_eq, max_lt_iff, Real.dist_eq, abs_lt] at hd
        linarith [hM_x q hq, min_le_right r0 (x_K - z.1)]
      exact SL.ball_Vplus_convex_x hB0_U hpLB hpLV hp₂B0 hp₂V (hBr_sub hzB) hz_gt_pL hz_lt_p2
    have hRight_nclV : ∀ z ∈ Metric.ball q r, x_K < z.1 → z ∉ closure SL.Vplus := fun z hzB hz_gt hclV => by
      have hopen_R : IsOpen (Metric.ball q r ∩ {w : ℝ × ℝ | x_K < w.1}) :=
        Metric.isOpen_ball.inter (isOpen_lt continuous_const continuous_fst)
      obtain ⟨w, ⟨hwB, hw_gt⟩, hwV⟩ := mem_closure_iff.mp hclV _ hopen_R ⟨hzB, hz_gt⟩
      change x_K < w.1 at hw_gt
      linarith [hB0_noR w ⟨hBr_sub hwB, hwV⟩]
    have hRight_K : ∀ z ∈ Metric.ball q r, x_K < z.1 → z ∈ K := by
      -- Connected right half-ball B(q, r) ∩ {x_K < w.1} ⊆ U_+ \ closure V_+!
      have hRB_conv : Convex ℝ (Metric.ball q r ∩ {w : ℝ × ℝ | x_K < w.1}) :=
        (convex_ball q r).inter (convex_halfSpace_gt (LinearMap.fst ℝ ℝ ℝ).isLinear x_K)
      have hRB_sub : Metric.ball q r ∩ {w : ℝ × ℝ | x_K < w.1} ⊆ liftSet SL.U_plus \ closure SL.Vplus :=
        fun w ⟨hwB, hw_gt⟩ => ⟨hB0_U (hBr_sub hwB), hRight_nclV w hwB hw_gt⟩
      -- Must meet K because q ∈ closure K and every point of B(q, r) with w.1 ≤ x_K lies in closure V_+!
      have hclV_le : ∀ w ∈ Metric.ball q r, w.1 ≤ x_K → w ∈ closure SL.Vplus := fun w hwB hw_le => by
        rcases lt_or_eq_of_le hw_le with hlt | heq
        · exact subset_closure (hLeft_V w hwB hlt)
        · rw [mem_closure_iff]; intro O hO hwO
          obtain ⟨ρ, hρ, hρO⟩ := Metric.isOpen_iff.mp (hO.inter Metric.isOpen_ball) w ⟨hwO, hwB⟩
          have hw' : (w.1 - ρ / 2, w.2) ∈ O ∩ Metric.ball q r := hρO (by
            rw [Metric.mem_ball, Prod.dist_eq, max_lt_iff, Real.dist_eq, dist_self, abs_lt]
            exact ⟨⟨by linarith, by linarith⟩, by linarith⟩)
          exact ⟨(w.1 - ρ / 2, w.2), hw'.1, hLeft_V _ hw'.2 (by linarith)⟩
      obtain ⟨u, huB, huK⟩ := mem_closure_iff.mp hq.1.1 _ Metric.isOpen_ball (Metric.mem_ball_self hr_pos)
      have hu_gt : x_K < u.1 := by
        by_contra hle; push Not at hle; exact (hK_sub huK).2 (hclV_le u huB hle)
      have hEq : K = connectedComponentIn (liftSet SL.U_plus \ closure SL.Vplus) u := by
        rw [hK_eq] at huK ⊢; exact connectedComponentIn_eq huK
      intro z hzB hz_gt
      rw [hEq]
      exact hRB_conv.isPreconnected.subset_connectedComponentIn ⟨huB, hu_gt⟩ hRB_sub ⟨hzB, hz_gt⟩
    refine ⟨r, hr_pos, hBr_sub.trans hB0_U, hLeft_V, fun z hzB hz_eq => ?_, hRight_K⟩
    refine ⟨⟨?_, fun hint => ?_⟩, hB0_U (hBr_sub hzB)⟩
    · rw [mem_closure_iff]; intro O hO hzO
      obtain ⟨ρ, hρ, hρO⟩ := Metric.isOpen_iff.mp (hO.inter Metric.isOpen_ball) z ⟨hzO, hzB⟩
      have hz' : (z.1 + ρ / 2, z.2) ∈ O ∩ Metric.ball q r := hρO (by
        rw [Metric.mem_ball, Prod.dist_eq, max_lt_iff, Real.dist_eq, dist_self, abs_lt]
        exact ⟨⟨by linarith, by linarith⟩, by linarith⟩)
      exact ⟨(z.1 + ρ / 2, z.2), hz'.1, hRight_K _ hz'.2 (by linarith)⟩
    · have hzK : z ∈ K := interior_subset hint
      have hclV : z ∈ closure SL.Vplus := by
        rw [mem_closure_iff]; intro O hO hzO
        obtain ⟨ρ, hρ, hρO⟩ := Metric.isOpen_iff.mp (hO.inter Metric.isOpen_ball) z ⟨hzO, hzB⟩
        have hz' : (z.1 - ρ / 2, z.2) ∈ O ∩ Metric.ball q r := hρO (by
          rw [Metric.mem_ball, Prod.dist_eq, max_lt_iff, Real.dist_eq, dist_self, abs_lt]
          exact ⟨⟨by linarith, by linarith⟩, by linarith⟩)
        exact ⟨(z.1 - ρ / 2, z.2), hz'.1, hLeft_V _ hz'.2 (by linarith)⟩
      exact (hK_sub hzK).2 hclV
  · -- Left-cave: V_+ is on the RIGHT (x_K < x), K is on the LEFT (x < x_K)!
    right
    intro q hq
    have hnoL_q : ∃ ε_L > 0, ∀ p ∈ Metric.ball q ε_L ∩ SL.Vplus, x_K ≤ p.1 := by
      by_contra hall; push Not at hall
      exact hno_both_sides ⟨⟨q, hq, hall⟩, ⟨q0, hq0, hR0⟩⟩
    obtain ⟨ε_L, hεL, hnoL⟩ := hnoL_q
    obtain ⟨rU, hrU, hBU⟩ := Metric.isOpen_iff.mp hopen_U q hq.2
    set r0 := min (min rU ε_L) ((SL.psiPlus x_K - q.2) / 2)
    have hr0 : 0 < r0 := lt_min (lt_min hrU hεL) (half_pos (sub_pos.mpr (hM_below q hq)))
    have hB0_U : Metric.ball q r0 ⊆ liftSet SL.U_plus := (Metric.ball_subset_ball ((min_le_left _ _).trans (min_le_left _ _))).trans hBU
    have hB0_noL : ∀ p ∈ Metric.ball q r0 ∩ SL.Vplus, x_K < p.1 := fun p ⟨hpB, hpV⟩ => by
      have hge := hnoL p ⟨Metric.ball_subset_ball ((min_le_left _ _).trans (min_le_right _ _)) hpB, hpV⟩
      refine lt_of_le_of_ne hge fun hEq => ?_
      have hd := Metric.mem_ball.mp hpB; rw [Prod.dist_eq, max_lt_iff, Real.dist_eq, Real.dist_eq, abs_lt, abs_lt] at hd
      have hlt : p.2 < SL.psiPlus x_K := by linarith [min_le_right (min rU ε_L) ((SL.psiPlus x_K - q.2) / 2)]
      linarith [hEq.symm ▸ hpV.2]
    obtain ⟨pR, hpRB, hpRV⟩ := mem_closure_iff.mp (hM_sub_frV hq).1.1 _ Metric.isOpen_ball (Metric.mem_ball_self hr0)
    have hpR_gt : x_K < pR.1 := hB0_noL pR ⟨hpRB, hpRV⟩
    set r := min (r0 / 2) ((pR.1 - x_K) / 2)
    have hr_pos : 0 < r := lt_min (half_pos hr0) (half_pos (sub_pos.mpr hpR_gt))
    have hBr_sub : Metric.ball q r ⊆ Metric.ball q r0 := Metric.ball_subset_ball ((min_le_left _ _).trans (half_le_self hr0.le))
    have hRight_V : ∀ z ∈ Metric.ball q r, x_K < z.1 → z ∈ SL.Vplus := fun z hzB hz_gt => by
      have hδ1 : 0 < min r0 (z.1 - x_K) := lt_min hr0 (sub_pos.mpr hz_gt)
      obtain ⟨p₁, hp₁B, hp₁V⟩ := mem_closure_iff.mp (hM_sub_frV hq).1.1 _ Metric.isOpen_ball (Metric.mem_ball_self hδ1)
      have hp₁B0 : p₁ ∈ Metric.ball q r0 := Metric.ball_subset_ball (min_le_left _ _) hp₁B
      have hz_lt_pR : z.1 < pR.1 := by
        have hd := Metric.mem_ball.mp hzB; rw [Prod.dist_eq, max_lt_iff, Real.dist_eq, abs_lt] at hd
        linarith [hM_x q hq, min_le_right (r0 / 2) ((pR.1 - x_K) / 2)]
      have hz_gt_p1 : p₁.1 < z.1 := by
        have hd := Metric.mem_ball.mp hp₁B; rw [Prod.dist_eq, max_lt_iff, Real.dist_eq, abs_lt] at hd
        linarith [hM_x q hq, min_le_right r0 (z.1 - x_K)]
      exact SL.ball_Vplus_convex_x hB0_U hp₁B0 hp₁V hpRB hpRV (hBr_sub hzB) hz_gt_p1 hz_lt_pR
    have hLeft_nclV : ∀ z ∈ Metric.ball q r, z.1 < x_K → z ∉ closure SL.Vplus := fun z hzB hz_lt hclV => by
      have hopen_L : IsOpen (Metric.ball q r ∩ {w : ℝ × ℝ | w.1 < x_K}) :=
        Metric.isOpen_ball.inter (isOpen_lt continuous_fst continuous_const)
      obtain ⟨w, ⟨hwB, hw_lt⟩, hwV⟩ := mem_closure_iff.mp hclV _ hopen_L ⟨hzB, hz_lt⟩
      change w.1 < x_K at hw_lt
      linarith [hB0_noL w ⟨hBr_sub hwB, hwV⟩]
    have hLeft_K : ∀ z ∈ Metric.ball q r, z.1 < x_K → z ∈ K := by
      have hLB_conv : Convex ℝ (Metric.ball q r ∩ {w : ℝ × ℝ | w.1 < x_K}) :=
        (convex_ball q r).inter (convex_halfSpace_lt (LinearMap.fst ℝ ℝ ℝ).isLinear x_K)
      have hLB_sub : Metric.ball q r ∩ {w : ℝ × ℝ | w.1 < x_K} ⊆ liftSet SL.U_plus \ closure SL.Vplus :=
        fun w ⟨hwB, hw_lt⟩ => ⟨hB0_U (hBr_sub hwB), hLeft_nclV w hwB hw_lt⟩
      have hclV_ge : ∀ w ∈ Metric.ball q r, x_K ≤ w.1 → w ∈ closure SL.Vplus := fun w hwB hw_ge => by
        rcases lt_or_eq_of_le hw_ge with hlt | heq
        · exact subset_closure (hRight_V w hwB hlt)
        · rw [mem_closure_iff]; intro O hO hwO
          obtain ⟨ρ, hρ, hρO⟩ := Metric.isOpen_iff.mp (hO.inter Metric.isOpen_ball) w ⟨hwO, hwB⟩
          have hw' : (w.1 + ρ / 2, w.2) ∈ O ∩ Metric.ball q r := hρO (by
            rw [Metric.mem_ball, Prod.dist_eq, max_lt_iff, Real.dist_eq, dist_self, abs_lt]
            exact ⟨⟨by linarith, by linarith⟩, by linarith⟩)
          exact ⟨(w.1 + ρ / 2, w.2), hw'.1, hRight_V _ hw'.2 (by linarith)⟩
      obtain ⟨u, huB, huK⟩ := mem_closure_iff.mp hq.1.1 _ Metric.isOpen_ball (Metric.mem_ball_self hr_pos)
      have hu_lt : u.1 < x_K := by
        by_contra hge; push Not at hge; exact (hK_sub huK).2 (hclV_ge u huB hge)
      have hEq : K = connectedComponentIn (liftSet SL.U_plus \ closure SL.Vplus) u := by
        rw [hK_eq] at huK ⊢; exact connectedComponentIn_eq huK
      intro z hzB hz_lt
      rw [hEq]
      exact hLB_conv.isPreconnected.subset_connectedComponentIn ⟨huB, hu_lt⟩ hLB_sub ⟨hzB, hz_lt⟩
    refine ⟨r, hr_pos, hBr_sub.trans hB0_U, hRight_V, fun z hzB hz_eq => ?_, hLeft_K⟩
    refine ⟨⟨?_, fun hint => ?_⟩, hB0_U (hBr_sub hzB)⟩
    · rw [mem_closure_iff]; intro O hO hzO
      obtain ⟨ρ, hρ, hρO⟩ := Metric.isOpen_iff.mp (hO.inter Metric.isOpen_ball) z ⟨hzO, hzB⟩
      have hz' : (z.1 - ρ / 2, z.2) ∈ O ∩ Metric.ball q r := hρO (by
        rw [Metric.mem_ball, Prod.dist_eq, max_lt_iff, Real.dist_eq, dist_self, abs_lt]
        exact ⟨⟨by linarith, by linarith⟩, by linarith⟩)
      exact ⟨(z.1 - ρ / 2, z.2), hz'.1, hLeft_K _ hz'.2 (by linarith)⟩
    · have hzK : z ∈ K := interior_subset hint
      have hclV : z ∈ closure SL.Vplus := by
        rw [mem_closure_iff]; intro O hO hzO
        obtain ⟨ρ, hρ, hρO⟩ := Metric.isOpen_iff.mp (hO.inter Metric.isOpen_ball) z ⟨hzO, hzB⟩
        have hz' : (z.1 + ρ / 2, z.2) ∈ O ∩ Metric.ball q r := hρO (by
          rw [Metric.mem_ball, Prod.dist_eq, max_lt_iff, Real.dist_eq, dist_self, abs_lt]
          exact ⟨⟨by linarith, by linarith⟩, by linarith⟩)
        exact ⟨(z.1 + ρ / 2, z.2), hz'.1, hRight_V _ hz'.2 (by linarith)⟩
      exact (hK_sub hzK).2 hclV

/-- **Main Upper-Hull Theorem (Birkhoff's Theorem for `V_+`)**:
Under a twist lift `TL : TwistLift T` and a finite positive `T`-invariant Borel measure `μ`,
ALL caves vanish and `V_+ = liftSet U_+`! -/
lemma upper_hull_eq (TL : TwistLift T) (μ : Measure Phase) [IsFiniteMeasure μ]
    (hμ_mp : MeasurePreserving T μ μ)
    (hμ_pos : ∀ U : Set Phase, IsOpen U → U.Nonempty → 0 < μ U) :
    SL.Vplus = liftSet SL.U_plus := by
  have hopen_U := isOpen_liftSet SL.hUp_open
  have hopen_diff : IsOpen (liftSet SL.U_plus \ closure SL.Vplus) := hopen_U.sdiff isClosed_closure
  -- Define Right-cave and Left-cave predicates for points p ∈ Ũ_+ \ closure V_+!
  let IsRightCave : (ℝ × ℝ) → Prop := fun p =>
    ∃ hp : p ∈ liftSet SL.U_plus \ closure SL.Vplus,
      let K := connectedComponentIn (liftSet SL.U_plus \ closure SL.Vplus) p
      let M := frontier K ∩ liftSet SL.U_plus
      ∃ x_K : ℝ, (∀ q ∈ M, q.1 = x_K) ∧
        ∀ q ∈ M, ∃ r > 0, Metric.ball q r ⊆ liftSet SL.U_plus ∧
          (∀ z ∈ Metric.ball q r, z.1 < x_K → z ∈ SL.Vplus) ∧
          (∀ z ∈ Metric.ball q r, z.1 = x_K → z ∈ M) ∧
          (∀ z ∈ Metric.ball q r, x_K < z.1 → z ∈ K)
  let IsLeftCave : (ℝ × ℝ) → Prop := fun p =>
    ∃ hp : p ∈ liftSet SL.U_plus \ closure SL.Vplus,
      let K := connectedComponentIn (liftSet SL.U_plus \ closure SL.Vplus) p
      let M := frontier K ∩ liftSet SL.U_plus
      ∃ x_K : ℝ, (∀ q ∈ M, q.1 = x_K) ∧
        ∀ q ∈ M, ∃ r > 0, Metric.ball q r ⊆ liftSet SL.U_plus ∧
          (∀ z ∈ Metric.ball q r, x_K < z.1 → z ∈ SL.Vplus) ∧
          (∀ z ∈ Metric.ball q r, z.1 = x_K → z ∈ M) ∧
          (∀ z ∈ Metric.ball q r, z.1 < x_K → z ∈ K)
  let Rset : Set (ℝ × ℝ) := {p | IsRightCave p}
  let Lset : Set (ℝ × ℝ) := {p | IsLeftCave p}
  have hRL_disj : Disjoint Rset Lset := by
    rw [Set.disjoint_left]; intro p ⟨hp, x1, hx1, hR⟩ ⟨_, x2, hx2, hL⟩
    have hM_ne := (SL.cave_structure hp rfl).1
    obtain ⟨q, hq⟩ := hM_ne
    have hxeq : x1 = x2 := (hx1 q hq).symm.trans (hx2 q hq)
    subst hxeq
    obtain ⟨r1, hr1, _, hR1, _, hR3⟩ := hR q hq
    obtain ⟨r2, hr2, _, hL1, _, _⟩ := hL q hq
    set r := min r1 r2
    have hr : 0 < r := lt_min hr1 hr2
    have hz : (x1 + r / 2, q.2) ∈ Metric.ball q r1 ∩ Metric.ball q r2 := by
      have hxq := hx1 q hq
      refine ⟨?_, ?_⟩
      · rw [Metric.mem_ball, Prod.dist_eq, max_lt_iff, Real.dist_eq, dist_self, abs_lt]
        exact ⟨⟨by linarith [min_le_left r1 r2], by linarith [min_le_left r1 r2]⟩, by linarith⟩
      · rw [Metric.mem_ball, Prod.dist_eq, max_lt_iff, Real.dist_eq, dist_self, abs_lt]
        exact ⟨⟨by linarith [min_le_right r1 r2], by linarith [min_le_right r1 r2]⟩, by linarith⟩
    have hV : (x1 + r / 2, q.2) ∈ SL.Vplus := hL1 _ hz.2 (by linarith)
    have hK : (x1 + r / 2, q.2) ∈ connectedComponentIn (liftSet SL.U_plus \ closure SL.Vplus) p := hR3 _ hz.1 (by linarith)
    exact (connectedComponentIn_subset _ _ hK).2 (subset_closure hV)
  have hRL_union : Rset ∪ Lset = liftSet SL.U_plus \ closure SL.Vplus := by
    ext p; constructor
    · rintro (⟨hp, _⟩ | ⟨hp, _⟩) <;> exact hp
    · intro hp
      obtain ⟨_, x_K, hx_K, hR | hL⟩ := SL.cave_structure hp rfl
      · exact Or.inl ⟨hp, x_K, hx_K, hR⟩
      · exact Or.inr ⟨hp, x_K, hx_K, hL⟩
  have hComp_R : ∀ {p q}, p ∈ Rset → q ∈ connectedComponentIn (liftSet SL.U_plus \ closure SL.Vplus) p → q ∈ Rset := by
    rintro p q ⟨hp, xK, hxK, hR⟩ hq
    have hEq := connectedComponentIn_eq hq
    exact ⟨connectedComponentIn_subset _ _ hq, xK, hEq ▸ hxK, hEq ▸ hR⟩
  have hComp_L : ∀ {p q}, p ∈ Lset → q ∈ connectedComponentIn (liftSet SL.U_plus \ closure SL.Vplus) p → q ∈ Lset := by
    rintro p q ⟨hp, xK, hxK, hL⟩ hq
    have hEq := connectedComponentIn_eq hq
    exact ⟨connectedComponentIn_subset _ _ hq, xK, hEq ▸ hxK, hEq ▸ hL⟩
  have hR_open : IsOpen Rset := by
    rw [isOpen_iff_forall_mem_open]; intro p hp
    exact ⟨connectedComponentIn (liftSet SL.U_plus \ closure SL.Vplus) p,
      fun q hq => hComp_R hp hq, hopen_diff.connectedComponentIn, mem_connectedComponentIn hp.1⟩
  have hL_open : IsOpen Lset := by
    rw [isOpen_iff_forall_mem_open]; intro p hp
    exact ⟨connectedComponentIn (liftSet SL.U_plus \ closure SL.Vplus) p,
      fun q hq => hComp_L hp hq, hopen_diff.connectedComponentIn, mem_connectedComponentIn hp.1⟩
  -- Periodicity of Vplus, closure Vplus, Rset, Lset under integer diagonal shifts!
  have hV_shift : ∀ k : ℤ, ∀ p : ℝ × ℝ, (p.1 + (k : ℝ), p.2 + (k : ℝ)) ∈ SL.Vplus ↔ p ∈ SL.Vplus := by
    have hpsi_int : ∀ k : ℤ, ∀ x : ℝ, SL.psiPlus (x + (k : ℝ)) = SL.psiPlus x + (k : ℝ) := fun k x => by
      induction k using Int.induction_on with
      | zero => simp
      | succ n ih =>
        have h1 : x + (((n : ℤ) + 1 : ℤ) : ℝ) = (x + ((n : ℤ) : ℝ)) + 1 := by push_cast; ring
        rw [h1, SL.psiPlus_shift]; push_cast at ih ⊢; linarith
      | pred n ih =>
        have h1 : x + ((-(n : ℤ) - 1 : ℤ) : ℝ) + 1 = x + ((-(n : ℤ) : ℤ) : ℝ) := by push_cast; ring
        have h2 := SL.psiPlus_shift (x + ((-(n : ℤ) - 1 : ℤ) : ℝ))
        rw [h1] at h2; push_cast at h2 ih ⊢; linarith
    intro k ⟨s, t⟩
    simp only [Vplus, mem_ofPred_eq, StripSet]
    rw [hpsi_int k s]
    constructor <;> rintro ⟨⟨h1, h2⟩, h3⟩ <;> exact ⟨⟨by linarith, by linarith⟩, by linarith⟩
  let hShift_homeo : ℤ → (ℝ × ℝ) ≃ₜ (ℝ × ℝ) := fun k =>
    { toFun := fun p => (p.1 + (k : ℝ), p.2 + (k : ℝ))
      invFun := fun p => (p.1 - (k : ℝ), p.2 - (k : ℝ))
      left_inv := fun p => Prod.ext (by ring) (by ring)
      right_inv := fun p => Prod.ext (by ring) (by ring)
      continuous_toFun := (continuous_fst.add continuous_const).prodMk (continuous_snd.add continuous_const)
      continuous_invFun := (continuous_fst.sub continuous_const).prodMk (continuous_snd.sub continuous_const) }
  have hclV_shift : ∀ k : ℤ, ∀ p : ℝ × ℝ, (p.1 + (k : ℝ), p.2 + (k : ℝ)) ∈ closure SL.Vplus ↔ p ∈ closure SL.Vplus := by
    intro k p
    have hSh : ∀ w : ℝ × ℝ, hShift_homeo k w = (w.1 + (k : ℝ), w.2 + (k : ℝ)) := fun _ => rfl
    have himg : (hShift_homeo k) '' SL.Vplus = SL.Vplus := by
      ext q; simp only [mem_image]; constructor
      · rintro ⟨w, hw, rfl⟩; exact (hV_shift k w).mpr hw
      · intro hq; refine ⟨(q.1 - (k : ℝ), q.2 - (k : ℝ)), ?_, by rw [hSh]; exact Prod.ext (by ring) (by ring)⟩
        have := (hV_shift k (q.1 - (k : ℝ), q.2 - (k : ℝ))).mp (by simpa using hq); exact this
    have hcl := (hShift_homeo k).image_closure SL.Vplus
    rw [himg] at hcl
    constructor
    · intro h; rw [← hcl] at h; rcases h with ⟨w, hw, heq⟩
      have : w = p := (hShift_homeo k).injective heq; rwa [← this]
    · intro h; rw [← hcl]; exact ⟨p, h, rfl⟩
  have hL_shift : ∀ k : ℤ, ∀ p : ℝ × ℝ, (p.1 + (k : ℝ), p.2 + (k : ℝ)) ∈ Lset ↔ p ∈ Lset := by
    have hdir : ∀ k : ℤ, ∀ p : ℝ × ℝ, p ∈ Lset → (p.1 + (k : ℝ), p.2 + (k : ℝ)) ∈ Lset := by
      intro k p ⟨hp, xK, hxK, hL⟩
      have hSh : ∀ w : ℝ × ℝ, hShift_homeo k w = (w.1 + (k : ℝ), w.2 + (k : ℝ)) := fun _ => rfl
      have hdiff_img : (hShift_homeo k) '' (liftSet SL.U_plus \ closure SL.Vplus) = liftSet SL.U_plus \ closure SL.Vplus := by
        ext q; simp only [mem_image, Set.mem_sdiff]; constructor
        · rintro ⟨w, ⟨hwU, hwnV⟩, rfl⟩
          exact ⟨(liftSet_shift_int k).mpr hwU, fun h => hwnV ((hclV_shift k w).mp h)⟩
        · rintro ⟨hqU, hqnV⟩
          refine ⟨(q.1 - (k : ℝ), q.2 - (k : ℝ)), ⟨?_, ?_⟩, by rw [hSh]; exact Prod.ext (by ring) (by ring)⟩
          · exact (liftSet_shift_int k).mp (by simpa using hqU)
          · intro h; exact hqnV (by have := (hclV_shift k (q.1 - (k : ℝ), q.2 - (k : ℝ))).mpr h; simpa using this)
      have hp' : (p.1 + (k : ℝ), p.2 + (k : ℝ)) ∈ liftSet SL.U_plus \ closure SL.Vplus :=
        hdiff_img ▸ ⟨p, hp, rfl⟩
      have hK_img : (hShift_homeo k) '' connectedComponentIn (liftSet SL.U_plus \ closure SL.Vplus) p =
          connectedComponentIn (liftSet SL.U_plus \ closure SL.Vplus) (p.1 + (k : ℝ), p.2 + (k : ℝ)) := by
        have h1 := (hShift_homeo k).image_connectedComponentIn (s := liftSet SL.U_plus \ closure SL.Vplus) hp
        rwa [hdiff_img] at h1
      have hfr_img : (hShift_homeo k) '' frontier (connectedComponentIn (liftSet SL.U_plus \ closure SL.Vplus) p) =
          frontier (connectedComponentIn (liftSet SL.U_plus \ closure SL.Vplus) (p.1 + (k : ℝ), p.2 + (k : ℝ))) := by
        rw [← hK_img]; exact (hShift_homeo k).image_frontier _
      refine ⟨hp', xK + (k : ℝ), ?_, ?_⟩
      · intro q ⟨hqfr, hqU⟩
        rw [← hfr_img] at hqfr; rcases hqfr with ⟨q0, hq0fr, rfl⟩
        have hq0U : q0 ∈ liftSet SL.U_plus := (liftSet_shift_int k).mp hqU
        change q0.1 + (k : ℝ) = xK + (k : ℝ); rw [hxK q0 ⟨hq0fr, hq0U⟩]
      · intro q ⟨hqfr, hqU⟩
        rw [← hfr_img] at hqfr; rcases hqfr with ⟨q0, hq0fr, rfl⟩
        have hq0U : q0 ∈ liftSet SL.U_plus := (liftSet_shift_int k).mp hqU
        obtain ⟨r, hr, hBU, hRV, hM, hLK⟩ := hL q0 ⟨hq0fr, hq0U⟩
        have hball_back : ∀ z ∈ Metric.ball (hShift_homeo k q0) r, (z.1 - (k : ℝ), z.2 - (k : ℝ)) ∈ Metric.ball q0 r := fun z hz => by
          rw [hSh, Metric.mem_ball, Prod.dist_eq, max_lt_iff, Real.dist_eq, Real.dist_eq] at hz
          rw [Metric.mem_ball, Prod.dist_eq, max_lt_iff, Real.dist_eq, Real.dist_eq]
          have h1 : z.1 - (k : ℝ) - q0.1 = z.1 - (q0.1 + (k : ℝ)) := by ring
          have h2 : z.2 - (k : ℝ) - q0.2 = z.2 - (q0.2 + (k : ℝ)) := by ring
          rwa [h1, h2]
        refine ⟨r, hr, ?_, ?_, ?_, ?_⟩
        · intro z hz
          have h1 := (liftSet_shift_int k).mpr (hBU (hball_back z hz)); simpa using h1
        · intro z hz hgt
          have h1 := (hV_shift k (z.1 - (k : ℝ), z.2 - (k : ℝ))).mpr (hRV _ (hball_back z hz) (by linarith)); simpa using h1
        · intro z hz heq
          have h0 := hM _ (hball_back z hz) (by linarith)
          refine ⟨hfr_img ▸ ⟨(z.1 - (k : ℝ), z.2 - (k : ℝ)), h0.1, by rw [hSh]; exact Prod.ext (by ring) (by ring)⟩, ?_⟩
          have h1 := (liftSet_shift_int k).mpr h0.2; simpa using h1
        · intro z hz hlt
          have h0 := hLK _ (hball_back z hz) (by linarith)
          exact hK_img ▸ ⟨(z.1 - (k : ℝ), z.2 - (k : ℝ)), h0, by rw [hSh]; exact Prod.ext (by ring) (by ring)⟩
    intro k p
    exact ⟨fun h => by have := hdir (-k) _ h; simpa using this, hdir k p⟩
  have hR_shift : ∀ k : ℤ, ∀ p : ℝ × ℝ, (p.1 + (k : ℝ), p.2 + (k : ℝ)) ∈ Rset ↔ p ∈ Rset := by
    intro k p
    constructor
    · intro hR'
      have hp_d : p ∈ liftSet SL.U_plus \ closure SL.Vplus :=
        ⟨(liftSet_shift_int k).mp hR'.1.1, fun h => hR'.1.2 ((hclV_shift k p).mpr h)⟩
      rw [← hRL_union] at hp_d
      rcases hp_d with hR | hL
      · exact hR
      · exfalso; exact Set.disjoint_left.mp hRL_disj hR' ((hL_shift k p).mpr hL)
    · intro hR
      have hp'_d : (p.1 + k, p.2 + k) ∈ liftSet SL.U_plus \ closure SL.Vplus :=
        ⟨(liftSet_shift_int k).mpr hR.1.1, fun h => hR.1.2 ((hclV_shift k p).mp h)⟩
      rw [← hRL_union] at hp'_d
      rcases hp'_d with hR' | hL'
      · exact hR'
      · exfalso; exact Set.disjoint_left.mp hRL_disj hR ((hL_shift k p).mp hL')
  -- THEOREM A (6 lines): TL.bwd '' V_+ is DISJOINT from Lset!
  have hThmA : ∀ p ∈ Lset, TL.fwd p ∉ SL.Vplus := by
    intro p hpL hfwdV
    have hpS : p ∈ StripSet := hpL.1.1.1
    -- Since TL.fwd p = (p.2, x2 p.1 p.2) ∈ V_+, the entire left horizontal ray (p.2 - 1, p.1] × {p.2} lies in liftSet U_+!
    have hHray : ∀ s ∈ Ioc (p.2 - 1) p.1, (s, p.2) ∈ liftSet SL.U_plus := fun s hs => by
      have hsS : (s, p.2) ∈ StripSet := ⟨lt_of_le_of_lt hs.2 hpS.1, by linarith [hs.1]⟩
      rw [← SL.fwd_mem_lift_U_plus_iff TL hsS]
      have hx2_ge : TL.x2 p.1 p.2 ≤ TL.x2 s p.2 := by
        rcases eq_or_lt_of_le hs.2 with rfl | hlt
        · exact le_rfl
        · exact (TL.hx2_anti p.2 ⟨hs.1, lt_of_le_of_lt hs.2 hpS.1⟩ ⟨by linarith [hpS.2], hpS.1⟩ hlt).le
      have hup := (SL.Vplus_iff_up_ray (TL.fwd_mem hpS)).mp hfwdV
      exact hup (TL.x2 s p.2) ⟨hx2_ge, (TL.hx2_strip s p.2 hsS.1 hsS.2).2⟩
    -- Near s → (p.2 - 1)⁺, (s, p.2) lies in V_+! Let s_* = sup {s ∈ (p.2 - 1, p.1) | (s, p.2) ∈ closure V_+}.
    let S_cl : Set ℝ := {s : ℝ | p.2 - 1 < s ∧ s ≤ p.1 ∧ (s, p.2) ∈ closure SL.Vplus}
    have hS_ne : S_cl.Nonempty := by
      set s0 := max (p.2 - 1 + (p.1 - (p.2 - 1)) / 2) (p.2 - 1 + SL.δ / 2)
      -- Wait: better pick s0 = p.2 - 1 + min (SL.δ / 2) ((p.1 - (p.2 - 1)) / 2)!
      set s1 := p.2 - 1 + min (SL.δ / 2) ((p.1 - (p.2 - 1)) / 2)
      have hs1_gt : p.2 - 1 < s1 := by linarith [lt_min (half_pos SL.hδ_pos) (half_pos (sub_pos.mpr (by linarith [hpS.2] : p.2 - 1 < p.1)))]
      have hs1_lt : s1 < p.1 := by linarith [min_le_right (SL.δ / 2) ((p.1 - (p.2 - 1)) / 2), hpS.2]
      have hs1_S : (s1, p.2) ∈ StripSet := ⟨lt_trans hs1_lt hpS.1, by linarith⟩
      have hs1_V : (s1, p.2) ∈ SL.Vplus := by
        rw [SL.Vplus_iff_up_ray hs1_S]; intro y hy
        have hyS : (s1, y) ∈ StripSet := ⟨lt_of_lt_of_le hs1_S.1 hy.1, hy.2⟩
        exact ⟨hyS, (SL.hcollar _).2 (by rw [phaseGap_qStrip hyS]; linarith [hy.1, min_le_left (SL.δ / 2) ((p.1 - (p.2 - 1)) / 2), SL.hδ_pos])⟩
      exact ⟨s1, hs1_gt, hs1_lt.le, subset_closure hs1_V⟩
    have hS_bdd : BddAbove S_cl := ⟨p.1, fun _ hs => hs.2.1⟩
    set sStar := sSup S_cl
    have hs_gt : p.2 - 1 < sStar := lt_of_lt_of_le hS_ne.choose_spec.1 (le_csSup hS_bdd hS_ne.choose_spec)
    have hs_le : sStar ≤ p.1 := csSup_le hS_ne fun _ hs => hs.2.1
    have hs_clV : (sStar, p.2) ∈ closure SL.Vplus := by
      -- sStar is a limit of points in S_cl ⊆ closure V_+!
      rw [mem_closure_iff]; intro O hO hmemO
      obtain ⟨ε, hε, hballO⟩ := Metric.isOpen_iff.mp hO (sStar, p.2) hmemO
      obtain ⟨s', hs'S, hs'_gt⟩ := exists_lt_of_lt_csSup hS_ne (show sStar - ε < sStar by linarith)
      have hs'_le : s' ≤ sStar := le_csSup hS_bdd hs'S
      have hs'O : (s', p.2) ∈ O := hballO (by
        rw [Metric.mem_ball, Prod.dist_eq, max_lt_iff, Real.dist_eq, dist_self, abs_lt]
        exact ⟨⟨by linarith, by linarith⟩, hε⟩)
      exact mem_closure_iff.mp hs'S.2.2 O hO hs'O
    have hs_lt : sStar < p.1 := lt_of_le_of_ne hs_le fun heq => by
      have hp_eq : p = (sStar, p.2) := Prod.ext heq.symm rfl
      exact hpL.1.2 (hp_eq ▸ hs_clV)
    -- The entire segment (sStar, p.1] × {p.2} lies in liftSet U_+ \ closure V_+ and contains p, hence lies in K(p)!
    let K := connectedComponentIn (liftSet SL.U_plus \ closure SL.Vplus) p
    have hseg_K : ∀ s ∈ Ioc sStar p.1, (s, p.2) ∈ K := by
      have hconn : IsConnected ((fun s => (s, p.2)) '' Ioc sStar p.1) :=
        (isConnected_Ioc hs_lt).image _ (continuous_id.prodMk continuous_const).continuousOn
      have hsub : (fun s => (s, p.2)) '' Ioc sStar p.1 ⊆ liftSet SL.U_plus \ closure SL.Vplus := by
        rintro _ ⟨s, hs, rfl⟩
        exact ⟨hHray s ⟨lt_trans hs_gt hs.1, hs.2⟩, fun hcl => by
          linarith [le_csSup hS_bdd (show s ∈ S_cl from ⟨lt_trans hs_gt hs.1, hs.2, hcl⟩), hs.1]⟩
      intro s hs
      exact hconn.isPreconnected.subset_connectedComponentIn ⟨p.1, ⟨hs_lt, le_rfl⟩, rfl⟩ hsub ⟨s, hs, rfl⟩
    -- Therefore (sStar, p.2) ∈ frontier K ∩ liftSet U_+!
    have hq_M : (sStar, p.2) ∈ frontier K ∩ liftSet SL.U_plus := by
      refine ⟨⟨?_, fun hint => (connectedComponentIn_subset _ _ (interior_subset hint)).2 hs_clV⟩,
        hHray sStar ⟨hs_gt, hs_le⟩⟩
      rw [mem_closure_iff]; intro O hO hmemO
      obtain ⟨ε, hε, hballO⟩ := Metric.isOpen_iff.mp hO (sStar, p.2) hmemO
      set s' := min p.1 (sStar + ε / 2)
      have hs'_mem : s' ∈ Ioc sStar p.1 := ⟨lt_min hs_lt (by linarith), min_le_left _ _⟩
      exact ⟨(s', p.2), hballO (by
        rw [Metric.mem_ball, Prod.dist_eq, max_lt_iff, Real.dist_eq, dist_self, abs_lt]
        exact ⟨⟨by linarith [hs'_mem.1], by linarith [min_le_right p.1 (sStar + ε / 2)]⟩, hε⟩), hseg_K s' hs'_mem⟩
    -- Contradiction with Left-cave property at (sStar, p.2): for x > x_K = sStar, B((sStar, p.2), r) lies in V_+!
    obtain ⟨_, x_K, hx_K, hL⟩ := hpL
    have hs_eq : sStar = x_K := hx_K (sStar, p.2) hq_M
    obtain ⟨r, hr, _, hRV, _, _⟩ := hL (sStar, p.2) hq_M
    set s' := min p.1 (sStar + r / 2)
    have hs'_mem : s' ∈ Ioc sStar p.1 := ⟨lt_min hs_lt (by linarith), min_le_left _ _⟩
    have hs'_V : (s', p.2) ∈ SL.Vplus := hRV (s', p.2) (by
      rw [Metric.mem_ball, Prod.dist_eq, max_lt_iff, Real.dist_eq, dist_self, abs_lt]
      exact ⟨⟨by linarith [hs'_mem.1], by linarith [min_le_right p.1 (sStar + r / 2)]⟩, hr⟩) (by linarith [hs'_mem.1])
    exact (connectedComponentIn_subset _ _ (hseg_K s' hs'_mem)).2 (subset_closure hs'_V)
  -- THEOREM B (6 lines): TL.fwd '' V_+ is DISJOINT from Rset!
  have hThmB : ∀ p ∈ SL.Vplus, TL.fwd p ∉ Rset := by
    intro p hpV hfwdR
    have hpS : p ∈ StripSet := hpV.1
    -- Curve γ(t) = TL.fwd (p.1, t) = (t, x2 p.1 t) for t ∈ [p.2, p.1 + 1) lies in liftSet U_+ and goes RIGHT!
    have hγ_sub : ∀ t ∈ Ico p.2 (p.1 + 1), TL.fwd (p.1, t) ∈ liftSet SL.U_plus := fun t ht => by
      have htS : (p.1, t) ∈ StripSet := ⟨lt_of_lt_of_le hpS.1 ht.1, ht.2⟩
      exact (SL.fwd_mem_lift_U_plus_iff TL htS).mpr (SL.Vplus_sub_lift_U_plus ⟨htS, lt_of_lt_of_le hpV.2 ht.1⟩)
    -- As t → (p.1 + 1)⁻, x2 p.1 t → p.1 + 2 = t + 1 (since p.1 = t - 1)! Wait: prove using T_invariant_sides or hx2_lim_top?
    -- Actually easier: near t = p.1 + 1, does TL.fwd (p.1, t) enter V_+?
    -- CHECK: if not, does TL.x2 p.1 t - t → 1 as t → (p.1 + 1)⁻?
    -- Prove: fix t1 ∈ (p.2, p.1 + 1) close to p.1 + 1 using TL.hx2_lim_top (p.1 + 1)?
    -- Wait: TL.hx2_lim_top is for fixed t as s → (t - 1)⁺, NOT fixed s as t → (s + 1)⁻!
    -- Even better: USE TL.hx0_lim_top! Wait: TL.bwd (t, y) = (x0 t y, t)!
    -- Take ANY y ∈ (p.1 + 1 - δ, p.1 + 1)? No, use continuity of T⁻¹?
    -- CHECK: For t ∈ (p.1 + 1 - η, p.1 + 1), is x2 p.1 t > t + 1 - δ?!
    -- YES!! Because y = t + 1 - δ/2 has x0 t y → t - 1 (as y → (t + 1)⁻)? Wait: check directly!
    -- For ANY fixed t ∈ (p.2, p.1 + 1): x2 p.1 t ≤ t + 1 - δ ⇔ (t, x2 p.1 t) has gap ≤ 1 - δ!
    -- Wait: take a sequence t_n → (p.1 + 1)⁻; if ALL have TL.x2 p.1 t_n ≤ t_n + 1 - δ', then by compactness
    -- (t_n, TL.x2 p.1 t_n) has a subsequence converging to (p.1 + 1, y_*) ∈ StripSet!
    -- Applying continuous TL.bwd to (t_n, TL.x2 p.1 t_n) gives (p.1, t_n) → (p.1, p.1 + 1) ∉ StripSet,
    -- whereas TL.bwd (p.1 + 1, y_*) ∈ StripSet — CONTRADICTION!
    have hγ_top : ∃ t1 ∈ Ioo p.2 (p.1 + 1), TL.fwd (p.1, t1) ∈ SL.Vplus := by
      by_contra hno; push Not at hno
      -- For every n, let t_n = p.1 + 1 - (p.1 + 1 - p.2) / (n + 2) ∈ Ioo p.2 (p.1 + 1).
      -- Since TL.fwd (p.1, t_n) ∉ V_+, its second coord x2 p.1 t_n ≤ psiPlus t_n ≤ t_n + 1 - δ0!
      let δ0 := min SL.δ (1 / 2)
      have hδ0_pos : 0 < δ0 := lt_min SL.hδ_pos (by norm_num)
      have hδ0_le : δ0 ≤ SL.δ := min_le_left _ _
      have hpsi_bd : ∀ x : ℝ, x + δ0 / 2 ≤ SL.psiPlus x ∧ SL.psiPlus x ≤ x + 1 - δ0 / 2 := fun x => by
        have hC := SL.psiPlus_mem x
        have h1 : ¬(phaseGap (qStrip (x, SL.psiPlus x) hC.1) < SL.δ) := fun h => SL.not_mem_C_of_U_minus ((SL.hcollar _).1 h) hC.2
        have h2 : ¬(1 - SL.δ < phaseGap (qStrip (x, SL.psiPlus x) hC.1)) := fun h => SL.not_mem_C_of_U_plus ((SL.hcollar _).2 h) hC.2
        rw [phaseGap_qStrip hC.1] at h1 h2; exact ⟨by linarith, by linarith⟩
      -- Also for t_n, (p.1, t_n) ∈ U_+ ⇒ TL.fwd (p.1, t_n) ∈ U_+ ⇒ x2 p.1 t_n ≥ t_n + δ0 / 2!
      let tn : ℕ → ℝ := fun n => p.1 + 1 - (p.1 + 1 - p.2) / ((n : ℝ) + 2)
      have htn_mem : ∀ n, tn n ∈ Ioo p.2 (p.1 + 1) := fun n => by
        have hd : 0 < p.1 + 1 - p.2 := sub_pos.mpr hpS.2
        have hge2 : (2 : ℝ) ≤ (n : ℝ) + 2 := by linarith [Nat.cast_nonneg (α := ℝ) n]
        have hlt : (p.1 + 1 - p.2) / ((n : ℝ) + 2) < p.1 + 1 - p.2 :=
          div_lt_self hd (by linarith)
        exact ⟨by dsimp only [tn]; linarith, by dsimp only [tn]; linarith [div_pos hd (by linarith : (0:ℝ) < (n : ℝ) + 2)]⟩
      have htn_lim : Tendsto tn atTop (𝓝 (p.1 + 1)) := by
        have h0 : Tendsto (fun n : ℕ => (p.1 + 1 - p.2) / ((n : ℝ) + 2)) atTop (𝓝 0) := by
          have h1 : Tendsto (fun n : ℕ => (1 : ℝ) / (((n + 1 : ℕ) : ℝ) + 1)) atTop (𝓝 0) :=
            (tendsto_one_div_add_atTop_nhds_zero_nat (𝕜 := ℝ)).comp (tendsto_add_atTop_nat 1)
          have h2 := h1.const_mul (p.1 + 1 - p.2)
          rw [mul_zero] at h2
          exact h2.congr fun n => by push_cast; ring
        simpa using tendsto_const_nhds.sub h0
      have hyn_mem : ∀ n, TL.x2 p.1 (tn n) ∈ Icc (p.2 + δ0 / 2) (p.1 + 2 - δ0 / 2) := fun n => by
        have htm := htn_mem n
        have htS : (p.1, tn n) ∈ StripSet := ⟨lt_trans hpS.1 htm.1, htm.2⟩
        have hfwS : (tn n, TL.x2 p.1 (tn n)) ∈ StripSet := TL.fwd_mem htS
        have hfwU := hγ_sub (tn n) ⟨htm.1.le, htm.2⟩
        have hnotV := hno (tn n) htm
        have hle_psi : TL.x2 p.1 (tn n) ≤ SL.psiPlus (tn n) := by
          by_contra hgt; push Not at hgt; exact hnotV ⟨hfwS, hgt⟩
        have hge_lo : tn n + δ0 / 2 ≤ TL.x2 p.1 (tn n) := by
          by_contra hlt; push Not at hlt
          have hUm := (SL.hcollar (qStrip (tn n, TL.x2 p.1 (tn n)) hfwS)).1 (by rw [phaseGap_qStrip hfwS]; linarith)
          exact Set.disjoint_left.mp SL.hDisj hUm hfwU.2
        exact ⟨by linarith [htm.1], by linarith [(hpsi_bd (tn n)).2, htm.2]⟩
      obtain ⟨yStar, hy_mem, φ, hφ_mono, hφ_lim⟩ := isCompact_Icc.tendsto_subseq hyn_mem
      have hpair_lim : Tendsto (fun k => (tn (φ k), TL.x2 p.1 (tn (φ k)))) atTop (𝓝 (p.1 + 1, yStar)) :=
        (htn_lim.comp hφ_mono.tendsto_atTop).prodMk_nhds hφ_lim
      have hy_strip : (p.1 + 1, yStar) ∈ StripSet := by
        -- Show p.1 + 1 < yStar and yStar < p.1 + 2!
        have h1 : p.1 + 1 + δ0 / 2 ≤ yStar := by
          have hle_ev : ∀ k, tn (φ k) + δ0 / 2 ≤ TL.x2 p.1 (tn (φ k)) := fun k => by
            have htm := htn_mem (φ k); have htS : (p.1, tn (φ k)) ∈ StripSet := ⟨lt_trans hpS.1 htm.1, htm.2⟩
            have hfwS : (tn (φ k), TL.x2 p.1 (tn (φ k))) ∈ StripSet := TL.fwd_mem htS
            have hfwU := hγ_sub (tn (φ k)) ⟨htm.1.le, htm.2⟩
            by_contra hlt; push Not at hlt
            exact Set.disjoint_left.mp SL.hDisj ((SL.hcollar (qStrip (tn (φ k), TL.x2 p.1 (tn (φ k))) hfwS)).1 (by rw [phaseGap_qStrip hfwS]; linarith)) hfwU.2
          exact le_of_tendsto_of_tendsto ((htn_lim.comp hφ_mono.tendsto_atTop).add tendsto_const_nhds) hφ_lim
            (Eventually.of_forall hle_ev)
        exact ⟨by linarith, by linarith [hy_mem.2]⟩
      have hbwd_lim : Tendsto (fun k => TL.bwd (tn (φ k), TL.x2 p.1 (tn (φ k)))) atTop (𝓝 (TL.bwd (p.1 + 1, yStar))) :=
        (TL.bwd_cont.continuousAt (isOpen_stripSet.mem_nhds hy_strip)).tendsto.comp hpair_lim
      have hbwd_eq : ∀ k, TL.bwd (tn (φ k), TL.x2 p.1 (tn (φ k))) = (p.1, tn (φ k)) := fun k => by
        have htm := htn_mem (φ k)
        exact TL.bwd_fwd (show (p.1, tn (φ k)) ∈ StripSet from ⟨lt_trans hpS.1 htm.1, htm.2⟩)
      have hlim2 : Tendsto (fun k => (p.1, tn (φ k))) atTop (𝓝 (p.1, p.1 + 1)) :=
        tendsto_const_nhds.prodMk_nhds (htn_lim.comp hφ_mono.tendsto_atTop)
      have heq_lim : TL.bwd (p.1 + 1, yStar) = (p.1, p.1 + 1) :=
        tendsto_nhds_unique (hbwd_lim.congr hbwd_eq) hlim2
      have hmem_S := TL.bwd_mem hy_strip
      rw [heq_lim] at hmem_S
      linarith [hmem_S.2]
    obtain ⟨t1, ht1_mem, ht1_V⟩ := hγ_top
    -- Now let tStar = inf {t ∈ [p.2, t1] | TL.fwd (p.1, t) ∈ closure V_+}!
    let S_cl : Set ℝ := {t : ℝ | p.2 ≤ t ∧ t ≤ t1 ∧ TL.fwd (p.1, t) ∈ closure SL.Vplus}
    have hS_ne : S_cl.Nonempty := ⟨t1, ht1_mem.1.le, le_rfl, subset_closure ht1_V⟩
    have hS_bdd : BddBelow S_cl := ⟨p.2, fun _ ht => ht.1⟩
    set tStar := sInf S_cl
    have ht_ge : p.2 ≤ tStar := le_csInf hS_ne fun _ ht => ht.1
    have ht_le : tStar ≤ t1 := csInf_le hS_bdd ⟨ht1_mem.1.le, le_rfl, subset_closure ht1_V⟩
    have ht_S : (p.1, tStar) ∈ StripSet := ⟨lt_of_lt_of_le hpS.1 ht_ge, lt_of_le_of_lt ht_le ht1_mem.2⟩
    have ht_clV : TL.fwd (p.1, tStar) ∈ closure SL.Vplus := by
      have hcont_γ : ContinuousAt (fun t => TL.fwd (p.1, t)) tStar :=
        (TL.fwd_cont.continuousAt (isOpen_stripSet.mem_nhds ht_S)).comp (continuousAt_const.prodMk continuousAt_id)
      rw [mem_closure_iff]; intro O hO hmemO
      obtain ⟨ε, hε, hεO⟩ := Metric.mem_nhds_iff.mp (hcont_γ.preimage_mem_nhds (hO.mem_nhds hmemO))
      obtain ⟨t', ht'S, ht'_lt⟩ := exists_lt_of_csInf_lt hS_ne (show tStar < tStar + ε by linarith)
      have ht'_ge : tStar ≤ t' := csInf_le hS_bdd ht'S
      have ht'O : TL.fwd (p.1, t') ∈ O := hεO (by
        rw [Metric.mem_ball, Real.dist_eq, abs_lt]; exact ⟨by linarith, by linarith⟩)
      exact mem_closure_iff.mp ht'S.2.2 O hO ht'O
    have ht_gt : p.2 < tStar := lt_of_le_of_ne ht_ge fun heq => by
      have hp_eq : p = (p.1, tStar) := Prod.ext rfl heq
      exact hfwdR.1.2 (hp_eq ▸ ht_clV)
    let K' := connectedComponentIn (liftSet SL.U_plus \ closure SL.Vplus) (TL.fwd p)
    have hseg_K' : ∀ t ∈ Ico p.2 tStar, TL.fwd (p.1, t) ∈ K' := by
      have hcont_seg : ContinuousOn (fun t => TL.fwd (p.1, t)) (Ico p.2 tStar) :=
        TL.fwd_cont.comp (continuousOn_const.prodMk continuousOn_id)
          (fun t ht => ⟨lt_of_lt_of_le hpS.1 ht.1, lt_trans ht.2 (lt_of_le_of_lt ht_le ht1_mem.2)⟩)
      have hconn : IsConnected ((fun t => TL.fwd (p.1, t)) '' Ico p.2 tStar) :=
        (isConnected_Ico ht_gt).image _ hcont_seg
      have hsub : (fun t => TL.fwd (p.1, t)) '' Ico p.2 tStar ⊆ liftSet SL.U_plus \ closure SL.Vplus := by
        rintro _ ⟨t, ht, rfl⟩
        exact ⟨hγ_sub t ⟨ht.1, lt_trans ht.2 (lt_of_le_of_lt ht_le ht1_mem.2)⟩, fun hcl => by
          linarith [csInf_le hS_bdd (show t ∈ S_cl from ⟨ht.1, ht.2.le.trans ht_le, hcl⟩), ht.2]⟩
      intro t ht
      exact hconn.isPreconnected.subset_connectedComponentIn ⟨p.2, ⟨le_rfl, ht_gt⟩, rfl⟩ hsub ⟨t, ht, rfl⟩
    have hq_M' : TL.fwd (p.1, tStar) ∈ frontier K' ∩ liftSet SL.U_plus := by
      refine ⟨⟨?_, fun hint => (connectedComponentIn_subset _ _ (interior_subset hint)).2 ht_clV⟩,
        hγ_sub tStar ⟨ht_ge, lt_of_le_of_lt ht_le ht1_mem.2⟩⟩
      have hcont_γ : ContinuousAt (fun t => TL.fwd (p.1, t)) tStar :=
        (TL.fwd_cont.continuousAt (isOpen_stripSet.mem_nhds ht_S)).comp (continuousAt_const.prodMk continuousAt_id)
      rw [mem_closure_iff]; intro O hO hmemO
      obtain ⟨ε, hε, hεO⟩ := Metric.mem_nhds_iff.mp (hcont_γ.preimage_mem_nhds (hO.mem_nhds hmemO))
      set t' := max p.2 (tStar - ε / 2)
      have ht'_mem : t' ∈ Ico p.2 tStar := ⟨le_max_left _ _, max_lt ht_gt (by linarith)⟩
      exact ⟨TL.fwd (p.1, t'), hεO (by
        rw [Metric.mem_ball, Real.dist_eq, abs_lt]
        exact ⟨by linarith [le_max_right p.2 (tStar - ε / 2)], by linarith [ht'_mem.2]⟩), hseg_K' t' ht'_mem⟩
    obtain ⟨_, x_K', hx_K', hR'⟩ := hfwdR
    have hx_eq : tStar = x_K' := hx_K' (TL.fwd (p.1, tStar)) hq_M'
    obtain ⟨r, hr, _, hLV', _, _⟩ := hR' (TL.fwd (p.1, tStar)) hq_M'
    have hcont_γ : ContinuousAt (fun t => TL.fwd (p.1, t)) tStar :=
      (TL.fwd_cont.continuousAt (isOpen_stripSet.mem_nhds ht_S)).comp (continuousAt_const.prodMk continuousAt_id)
    obtain ⟨ε, hε, hεB⟩ := Metric.mem_nhds_iff.mp (hcont_γ.preimage_mem_nhds (Metric.ball_mem_nhds _ hr))
    set t' := max p.2 (tStar - ε / 2)
    have ht'_mem : t' ∈ Ico p.2 tStar := ⟨le_max_left _ _, max_lt ht_gt (by linarith)⟩
    have ht'_B : TL.fwd (p.1, t') ∈ Metric.ball (TL.fwd (p.1, tStar)) r := hεB (by
      rw [Metric.mem_ball, Real.dist_eq, abs_lt]
      exact ⟨by linarith [le_max_right p.2 (tStar - ε / 2)], by linarith [ht'_mem.2]⟩)
    have ht'_V : TL.fwd (p.1, t') ∈ SL.Vplus := hLV' _ ht'_B (by change t' < x_K'; linarith [ht'_mem.2])
    exact (connectedComponentIn_subset _ _ (hseg_K' t' ht'_mem)).2 (subset_closure ht'_V)
  -- STEP 1: Kill Lset using Theorem A + Theorem B + measure preservation!
  have hL_empty : Lset = ∅ := by
    by_contra hne
    change Lset ≠ ∅ at hne
    rw [← nonempty_iff_ne_empty] at hne
    -- Show TL.fwd maps Lset into Lset, AND every p ∈ Lset yields a nonempty open piece in TL.fwd '' V_+ ∩ Lset!
    have hL_step : ∀ p ∈ Lset, TL.fwd p ∈ Lset ∧
        ∃ w ∈ SL.Vplus, TL.fwd w ∈ Lset := by
      intro p hpL
      let K := connectedComponentIn (liftSet SL.U_plus \ closure SL.Vplus) p
      have hK_conn : IsConnected K := isConnected_connectedComponentIn_iff.mpr hpL.1
      have hK_open : IsOpen K := hopen_diff.connectedComponentIn
      have hK_sub : K ⊆ liftSet SL.U_plus \ closure SL.Vplus := connectedComponentIn_subset _ _
      have hfwd_K_open : IsOpen (TL.fwd '' K) := by
        rw [isOpen_iff_forall_mem_open]
        rintro _ ⟨u, huK, rfl⟩
        have hfuS := TL.fwd_mem (hK_sub huK).1.1
        have hbwd_cont : ContinuousAt TL.bwd (TL.fwd u) :=
          TL.bwd_cont.continuousAt (isOpen_stripSet.mem_nhds hfuS)
        have hopen_pre : IsOpen (StripSet ∩ TL.bwd ⁻¹' K) := by
          rw [isOpen_iff_forall_mem_open]; intro z ⟨hzS, hzK⟩
          have hc := TL.bwd_cont.continuousAt (isOpen_stripSet.mem_nhds hzS)
          obtain ⟨ε, hε, hεU⟩ := Metric.mem_nhds_iff.mp
            (Filter.inter_mem (isOpen_stripSet.mem_nhds hzS) (hc.preimage_mem_nhds (hK_open.mem_nhds hzK)))
          exact ⟨Metric.ball z ε, hεU, Metric.isOpen_ball, Metric.mem_ball_self hε⟩
        refine ⟨StripSet ∩ TL.bwd ⁻¹' K, fun z ⟨hzS, hzK⟩ => ⟨TL.bwd z, hzK, TL.fwd_bwd hzS⟩,
          hopen_pre, hfuS, by rw [mem_preimage, TL.bwd_fwd (hK_sub huK).1.1]; exact huK⟩
      have hfwd_K_sub : TL.fwd '' K ⊆ liftSet SL.U_plus \ closure SL.Vplus := by
        rintro _ ⟨u, huK, rfl⟩
        have huL : u ∈ Lset := hComp_L hpL huK
        have hfuU : TL.fwd u ∈ liftSet SL.U_plus := (SL.fwd_mem_lift_U_plus_iff TL (hK_sub huK).1.1).mpr (hK_sub huK).1
        refine ⟨hfuU, fun hclV => ?_⟩
        obtain ⟨z, hz_img, hzV⟩ := mem_closure_iff.mp hclV _ hfwd_K_open ⟨u, huK, rfl⟩
        rcases hz_img with ⟨u', hu'K, rfl⟩
        exact hThmA u' (hComp_L hpL hu'K) hzV
      have hfwd_K_conn : IsConnected (TL.fwd '' K) :=
        hK_conn.image TL.fwd (TL.fwd_cont.mono fun u hu => (hK_sub hu).1.1)
      let K' := connectedComponentIn (liftSet SL.U_plus \ closure SL.Vplus) (TL.fwd p)
      have hfwd_p_mem : TL.fwd p ∈ liftSet SL.U_plus \ closure SL.Vplus :=
        hfwd_K_sub ⟨p, mem_connectedComponentIn hpL.1, rfl⟩
      have hfwd_K_sub_K' : TL.fwd '' K ⊆ K' :=
        hfwd_K_conn.isPreconnected.subset_connectedComponentIn ⟨p, mem_connectedComponentIn hpL.1, rfl⟩ hfwd_K_sub
      -- Pick q ∈ M_K; its vertical segment {x_K} × (q.2 - r, q.2 + r) ⊆ M_K maps to a non-vertical arc in closure K' ∩ liftSet U_+!
      have hM_ne := (SL.cave_structure hpL.1 rfl).1
      obtain ⟨_, x_K, hx_K, hL_cave⟩ := hpL
      obtain ⟨q, hqM⟩ := hM_ne
      obtain ⟨r, hr, hBU, hRV, hM_seg, _⟩ := hL_cave q hqM
      set q1 : ℝ × ℝ := (x_K, q.2 - r / 2)
      set q2 : ℝ × ℝ := (x_K, q.2 + r / 2)
      have hq1B : q1 ∈ Metric.ball q r := by
        rw [Metric.mem_ball, Prod.dist_eq, max_lt_iff, Real.dist_eq, Real.dist_eq, abs_lt, abs_lt]
        dsimp only [q1]
        exact ⟨⟨by linarith [hx_K q hqM], by linarith [hx_K q hqM]⟩, ⟨by linarith, by linarith⟩⟩
      have hq2B : q2 ∈ Metric.ball q r := by
        rw [Metric.mem_ball, Prod.dist_eq, max_lt_iff, Real.dist_eq, Real.dist_eq, abs_lt, abs_lt]
        dsimp only [q2]
        exact ⟨⟨by linarith [hx_K q hqM], by linarith [hx_K q hqM]⟩, ⟨by linarith, by linarith⟩⟩
      have hq1 : q1 ∈ frontier K ∩ liftSet SL.U_plus := hM_seg q1 hq1B rfl
      have hq2 : q2 ∈ frontier K ∩ liftSet SL.U_plus := hM_seg q2 hq2B rfl
      have hfwd_cl : ∀ z ∈ frontier K ∩ liftSet SL.U_plus, TL.fwd z ∈ closure K' ∩ liftSet SL.U_plus := fun z hz => by
        refine ⟨?_, (SL.fwd_mem_lift_U_plus_iff TL hz.2.1).mpr hz.2⟩
        have hc := TL.fwd_cont.continuousAt (isOpen_stripSet.mem_nhds hz.2.1)
        rw [mem_closure_iff]; intro O hO hmemO
        obtain ⟨ε, hε, hεU⟩ := Metric.mem_nhds_iff.mp
          (Filter.inter_mem (isOpen_stripSet.mem_nhds hz.2.1) (hc.preimage_mem_nhds (hO.mem_nhds hmemO)))
        obtain ⟨u, huB, huK⟩ := mem_closure_iff.mp hz.1.1 _ Metric.isOpen_ball (Metric.mem_ball_self hε)
        exact ⟨TL.fwd u, (hεU huB).2, hfwd_K_sub_K' ⟨u, huK, rfl⟩⟩
      have hK'_x : ∃ x_K' : ℝ, ∀ w ∈ frontier K' ∩ liftSet SL.U_plus, w.1 = x_K' := by
        obtain ⟨_, x_K', hx_K', _⟩ := SL.cave_structure hfwd_p_mem rfl
        exact ⟨x_K', hx_K'⟩
      obtain ⟨x_K', hx_K'⟩ := hK'_x
      have hex_z : ∃ z ∈ frontier K ∩ liftSet SL.U_plus, z ∈ Metric.ball q r ∧ z.1 = x_K ∧ TL.fwd z ∈ K' := by
        have hK'_open : IsOpen K' := hopen_diff.connectedComponentIn
        have hmem_of_not_fr : ∀ z ∈ frontier K ∩ liftSet SL.U_plus,
            TL.fwd z ∉ frontier K' → TL.fwd z ∈ K' := fun z hz hnot => by
          have hcl := (hfwd_cl z hz).1
          by_contra hnK'
          exact hnot ⟨hcl, fun hint => hnK' (interior_subset hint)⟩
        by_cases h1 : TL.fwd q1 ∈ frontier K'
        · have h2 : TL.fwd q2 ∉ frontier K' := fun h2fr => by
            have heq1 := hx_K' (TL.fwd q1) ⟨h1, (hfwd_cl q1 hq1).2⟩
            have heq2 := hx_K' (TL.fwd q2) ⟨h2fr, (hfwd_cl q2 hq2).2⟩
            change q.2 - r / 2 = x_K' at heq1
            change q.2 + r / 2 = x_K' at heq2
            linarith
          exact ⟨q2, hq2, hq2B, rfl, hmem_of_not_fr q2 hq2 h2⟩
        · exact ⟨q1, hq1, hq1B, rfl, hmem_of_not_fr q1 hq1 h1⟩
      obtain ⟨z, hzM, hzB, hzx, hfzK'⟩ := hex_z
      have hK'_open : IsOpen K' := hopen_diff.connectedComponentIn
      have hc := TL.fwd_cont.continuousAt (isOpen_stripSet.mem_nhds hzM.2.1)
      obtain ⟨ε, hε, hεU⟩ := Metric.mem_nhds_iff.mp
        (Filter.inter_mem (Metric.isOpen_ball.mem_nhds hzB) (hc.preimage_mem_nhds (hK'_open.mem_nhds hfzK')))
      set w : ℝ × ℝ := (z.1 + ε / 2, z.2)
      have hwB_ε : w ∈ Metric.ball z ε := by
        rw [Metric.mem_ball, Prod.dist_eq, max_lt_iff, Real.dist_eq, dist_self, abs_lt]
        dsimp only [w]; exact ⟨⟨by linarith, by linarith⟩, hε⟩
      have hwV : w ∈ SL.Vplus := hRV w (hεU hwB_ε).1 (by change z.1 + ε / 2 > x_K; linarith)
      have hfwK' : TL.fwd w ∈ K' := (hεU hwB_ε).2
      have hfpL : TL.fwd p ∈ Lset := by
        have hmem_union : TL.fwd p ∈ Rset ∪ Lset := hRL_union.symm ▸ hfwd_p_mem
        rcases hmem_union with hR | hL
        · exfalso; exact hThmB w hwV (hComp_R hR hfwK')
        · exact hL
      exact ⟨hfpL, w, hwV, hComp_L hfpL hfwK'⟩
    -- Project Lset and (TL.fwd '' V_+ ∩ Lset) to Phase and contradict MeasurePreserving T μ μ!
    let A_L : Set Phase := qStripSub '' {u : StripSet | u.1 ∈ Lset}
    have hAL_open : IsOpen A_L := isOpenMap_qStripSub _ (hL_open.preimage continuous_subtype_val)
    have hAL_mem : ∀ p (hp : p ∈ StripSet), qStrip p hp ∈ A_L ↔ p ∈ Lset := fun p hp => by
      constructor
      · rintro ⟨⟨u, hu⟩, huL, heq⟩
        obtain ⟨k, h1, h2⟩ := (qStrip_eq_iff hu hp).mp heq
        have hp_eq : p = (u.1 + k, u.2 + k) := Prod.ext h1 h2
        rw [hp_eq]; exact (hL_shift k u).mpr huL
      · intro hpL; exact ⟨⟨p, hp⟩, hpL, rfl⟩
    have hTA_sub : T '' A_L ⊆ A_L := by
      rintro _ ⟨_, ⟨⟨u, hu⟩, huL, rfl⟩, rfl⟩
      have hlift := TL.hx2_lift ⟨u, hu⟩
      change T (qStrip u hu) = qStrip (TL.fwd u) (TL.fwd_mem hu) at hlift
      change T (qStrip u hu) ∈ A_L
      rw [hlift, hAL_mem _ (TL.fwd_mem hu)]
      exact (hL_step u huL).1
    have hfwdV_open : IsOpen (TL.fwd '' SL.Vplus) := by
      rw [isOpen_iff_forall_mem_open]
      rintro _ ⟨w, hwV, rfl⟩
      have hopen_pre : IsOpen (StripSet ∩ TL.bwd ⁻¹' SL.Vplus) := by
        rw [isOpen_iff_forall_mem_open]; intro z ⟨hzS, hzV⟩
        have hc := TL.bwd_cont.continuousAt (isOpen_stripSet.mem_nhds hzS)
        obtain ⟨ε, hε, hεU⟩ := Metric.mem_nhds_iff.mp
          (Filter.inter_mem (isOpen_stripSet.mem_nhds hzS) (hc.preimage_mem_nhds (SL.isOpen_Vplus.mem_nhds hzV)))
        exact ⟨Metric.ball z ε, hεU, Metric.isOpen_ball, Metric.mem_ball_self hε⟩
      refine ⟨StripSet ∩ TL.bwd ⁻¹' SL.Vplus, fun z ⟨hzS, hzV⟩ => ⟨TL.bwd z, hzV, TL.fwd_bwd hzS⟩,
        hopen_pre, TL.fwd_mem hwV.1, by rw [mem_preimage, TL.bwd_fwd hwV.1]; exact hwV⟩
    let W_L : Set Phase := qStripSub '' {u : StripSet | u.1 ∈ TL.fwd '' SL.Vplus ∩ Lset}
    have hWL_open : IsOpen W_L :=
      isOpenMap_qStripSub _ ((hfwdV_open.inter hL_open).preimage continuous_subtype_val)
    have hWL_ne : W_L.Nonempty := by
      obtain ⟨p0, hp0L⟩ := hne
      obtain ⟨_, w0, hw0V, hfw0L⟩ := hL_step p0 hp0L
      exact ⟨qStrip (TL.fwd w0) (TL.fwd_mem hw0V.1), ⟨⟨TL.fwd w0, TL.fwd_mem hw0V.1⟩, ⟨⟨w0, hw0V, rfl⟩, hfw0L⟩, rfl⟩⟩
    have hWL_sub : W_L ⊆ A_L := by
      rintro _ ⟨u, ⟨_, huL⟩, rfl⟩; exact ⟨u, huL, rfl⟩
    have hWL_disj : Disjoint (T '' A_L) W_L := by
      rw [Set.disjoint_left]
      rintro x ⟨_, ⟨⟨u, hu⟩, huL, rfl⟩, rfl⟩ ⟨⟨v, hv⟩, ⟨⟨w, hwV, hfw_eq⟩, _⟩, hx_eq⟩
      have hTw : T (qStrip w hwV.1) = qStrip v hv := by
        have hlift := TL.hx2_lift ⟨w, hwV.1⟩
        change T (qStrip w hwV.1) = qStrip (TL.fwd w) (TL.fwd_mem hwV.1) at hlift
        rw [hlift]; exact qStrip_congr hfw_eq
      have hq_eq : qStrip u hu = qStrip w hwV.1 := T.injective (by rw [hTw]; exact hx_eq.symm)
      obtain ⟨k, h1, h2⟩ := (qStrip_eq_iff hu hwV.1).mp hq_eq
      have hwL : w ∈ Lset := by
        have hw_eq : w = (u.1 + k, u.2 + k) := Prod.ext h1 h2
        rw [hw_eq]; exact (hL_shift k u).mpr huL
      exact hwL.1.2 (subset_closure hwV)
    have hTA_open : IsOpen (T '' A_L) := T.isOpenMap _ hAL_open
    have hμ_eq : μ (T '' A_L) = μ A_L := by
      have hpre : T ⁻¹' (T '' A_L) = A_L := Set.preimage_image_eq A_L T.injective
      have hmp := hμ_mp.measure_preimage hTA_open.measurableSet.nullMeasurableSet
      rw [hpre] at hmp; exact hmp.symm
    have hsum_le : μ (T '' A_L) + μ W_L ≤ μ A_L := by
      rw [← measure_union hWL_disj hWL_open.measurableSet]
      exact measure_mono (Set.union_subset hTA_sub hWL_sub)
    rw [hμ_eq] at hsum_le
    have hμW_zero : μ W_L = 0 := by
      have hle0 : μ W_L ≤ 0 := by
        have h1 : μ A_L + μ W_L ≤ μ A_L + 0 := by simpa using hsum_le
        exact (ENNReal.add_le_add_iff_left (measure_ne_top μ A_L)).mp h1
      exact le_antisymm hle0 bot_le
    exact (hμ_pos W_L hWL_open hWL_ne).ne' hμW_zero
  -- STEP 2: Kill Rset symmetrically using TL.bwd + Theorem B + Theorem A + measure preservation!
  have hR_empty : Rset = ∅ := by
    by_contra hne
    change Rset ≠ ∅ at hne
    rw [← nonempty_iff_ne_empty] at hne
    have hbwd_mem_lift_U_plus_iff : ∀ {p : ℝ × ℝ} (hp : p ∈ StripSet),
        TL.bwd p ∈ liftSet SL.U_plus ↔ p ∈ liftSet SL.U_plus := fun {p} hp => by
      have h1 := SL.fwd_mem_lift_U_plus_iff TL (TL.bwd_mem hp)
      rw [TL.fwd_bwd hp] at h1
      exact h1.symm
    have hR_step : ∀ p ∈ Rset, TL.bwd p ∈ Rset ∧
        ∃ w ∈ SL.Vplus, TL.bwd w ∈ Rset := by
      intro p hpR
      let K := connectedComponentIn (liftSet SL.U_plus \ closure SL.Vplus) p
      have hK_conn : IsConnected K := isConnected_connectedComponentIn_iff.mpr hpR.1
      have hK_open : IsOpen K := hopen_diff.connectedComponentIn
      have hK_sub : K ⊆ liftSet SL.U_plus \ closure SL.Vplus := connectedComponentIn_subset _ _
      have hbwd_K_open : IsOpen (TL.bwd '' K) := by
        rw [isOpen_iff_forall_mem_open]
        rintro _ ⟨u, huK, rfl⟩
        have hopen_pre : IsOpen (StripSet ∩ TL.fwd ⁻¹' K) := by
          rw [isOpen_iff_forall_mem_open]; intro z ⟨hzS, hzK⟩
          have hc := TL.fwd_cont.continuousAt (isOpen_stripSet.mem_nhds hzS)
          obtain ⟨ε, hε, hεU⟩ := Metric.mem_nhds_iff.mp
            (Filter.inter_mem (isOpen_stripSet.mem_nhds hzS) (hc.preimage_mem_nhds (hK_open.mem_nhds hzK)))
          exact ⟨Metric.ball z ε, hεU, Metric.isOpen_ball, Metric.mem_ball_self hε⟩
        refine ⟨StripSet ∩ TL.fwd ⁻¹' K, fun z ⟨hzS, hzK⟩ => ⟨TL.fwd z, hzK, TL.bwd_fwd hzS⟩,
          hopen_pre, TL.bwd_mem (hK_sub huK).1.1, by rw [mem_preimage, TL.fwd_bwd (hK_sub huK).1.1]; exact huK⟩
      have hbwd_K_sub : TL.bwd '' K ⊆ liftSet SL.U_plus \ closure SL.Vplus := by
        rintro _ ⟨u, huK, rfl⟩
        have hbuU : TL.bwd u ∈ liftSet SL.U_plus := (hbwd_mem_lift_U_plus_iff (hK_sub huK).1.1).mpr (hK_sub huK).1
        refine ⟨hbuU, fun hclV => ?_⟩
        obtain ⟨z, hz_img, hzV⟩ := mem_closure_iff.mp hclV _ hbwd_K_open ⟨u, huK, rfl⟩
        rcases hz_img with ⟨u', hu'K, rfl⟩
        have hfw : TL.fwd (TL.bwd u') = u' := TL.fwd_bwd (hK_sub hu'K).1.1
        exact hThmB (TL.bwd u') hzV (hfw.symm ▸ hComp_R hpR hu'K)
      have hbwd_K_conn : IsConnected (TL.bwd '' K) :=
        hK_conn.image TL.bwd (TL.bwd_cont.mono fun u hu => (hK_sub hu).1.1)
      let K' := connectedComponentIn (liftSet SL.U_plus \ closure SL.Vplus) (TL.bwd p)
      have hbwd_p_mem : TL.bwd p ∈ liftSet SL.U_plus \ closure SL.Vplus :=
        hbwd_K_sub ⟨p, mem_connectedComponentIn hpR.1, rfl⟩
      have hbwd_K_sub_K' : TL.bwd '' K ⊆ K' :=
        hbwd_K_conn.isPreconnected.subset_connectedComponentIn ⟨p, mem_connectedComponentIn hpR.1, rfl⟩ hbwd_K_sub
      have hM_ne := (SL.cave_structure hpR.1 rfl).1
      obtain ⟨_, x_K, hx_K, hR_cave⟩ := hpR
      obtain ⟨q, hqM⟩ := hM_ne
      obtain ⟨r, hr, hBU, hLV, hM_seg, _⟩ := hR_cave q hqM
      set q1 : ℝ × ℝ := (x_K, q.2 - r / 2)
      set q2 : ℝ × ℝ := (x_K, q.2 + r / 2)
      have hq1B : q1 ∈ Metric.ball q r := by
        rw [Metric.mem_ball, Prod.dist_eq, max_lt_iff, Real.dist_eq, Real.dist_eq, abs_lt, abs_lt]
        dsimp only [q1]
        exact ⟨⟨by linarith [hx_K q hqM], by linarith [hx_K q hqM]⟩, ⟨by linarith, by linarith⟩⟩
      have hq2B : q2 ∈ Metric.ball q r := by
        rw [Metric.mem_ball, Prod.dist_eq, max_lt_iff, Real.dist_eq, Real.dist_eq, abs_lt, abs_lt]
        dsimp only [q2]
        exact ⟨⟨by linarith [hx_K q hqM], by linarith [hx_K q hqM]⟩, ⟨by linarith, by linarith⟩⟩
      have hq1 : q1 ∈ frontier K ∩ liftSet SL.U_plus := hM_seg q1 hq1B rfl
      have hq2 : q2 ∈ frontier K ∩ liftSet SL.U_plus := hM_seg q2 hq2B rfl
      have hbwd_cl : ∀ z ∈ frontier K ∩ liftSet SL.U_plus, TL.bwd z ∈ closure K' ∩ liftSet SL.U_plus := fun z hz => by
        refine ⟨?_, (hbwd_mem_lift_U_plus_iff hz.2.1).mpr hz.2⟩
        have hc := TL.bwd_cont.continuousAt (isOpen_stripSet.mem_nhds hz.2.1)
        rw [mem_closure_iff]; intro O hO hmemO
        obtain ⟨ε, hε, hεU⟩ := Metric.mem_nhds_iff.mp
          (Filter.inter_mem (isOpen_stripSet.mem_nhds hz.2.1) (hc.preimage_mem_nhds (hO.mem_nhds hmemO)))
        obtain ⟨u, huB, huK⟩ := mem_closure_iff.mp hz.1.1 _ Metric.isOpen_ball (Metric.mem_ball_self hε)
        exact ⟨TL.bwd u, (hεU huB).2, hbwd_K_sub_K' ⟨u, huK, rfl⟩⟩
      obtain ⟨_, x_K', hx_K', _⟩ := SL.cave_structure hbwd_p_mem rfl
      have hex_z : ∃ z ∈ frontier K ∩ liftSet SL.U_plus, z ∈ Metric.ball q r ∧ z.1 = x_K ∧ TL.bwd z ∈ K' := by
        have hmem_of_not_fr : ∀ z ∈ frontier K ∩ liftSet SL.U_plus,
            TL.bwd z ∉ frontier K' → TL.bwd z ∈ K' := fun z hz hnot => by
          have hcl := (hbwd_cl z hz).1
          by_contra hnK'
          exact hnot ⟨hcl, fun hint => hnK' (interior_subset hint)⟩
        by_cases h1 : TL.bwd q1 ∈ frontier K'
        · have h2 : TL.bwd q2 ∉ frontier K' := fun h2fr => by
            have heq1 := hx_K' (TL.bwd q1) ⟨h1, (hbwd_cl q1 hq1).2⟩
            have heq2 := hx_K' (TL.bwd q2) ⟨h2fr, (hbwd_cl q2 hq2).2⟩
            have hanti := TL.hx0_anti x_K hq1.2.1 hq2.2.1 (by dsimp only [q1, q2]; linarith)
            change TL.x0 x_K (q.2 - r / 2) = x_K' at heq1
            change TL.x0 x_K (q.2 + r / 2) = x_K' at heq2
            linarith
          exact ⟨q2, hq2, hq2B, rfl, hmem_of_not_fr q2 hq2 h2⟩
        · exact ⟨q1, hq1, hq1B, rfl, hmem_of_not_fr q1 hq1 h1⟩
      obtain ⟨z, hzM, hzB, hzx, hbzK'⟩ := hex_z
      have hK'_open : IsOpen K' := hopen_diff.connectedComponentIn
      have hc := TL.bwd_cont.continuousAt (isOpen_stripSet.mem_nhds hzM.2.1)
      obtain ⟨ε, hε, hεU⟩ := Metric.mem_nhds_iff.mp
        (Filter.inter_mem (Metric.isOpen_ball.mem_nhds hzB) (hc.preimage_mem_nhds (hK'_open.mem_nhds hbzK')))
      set w : ℝ × ℝ := (z.1 - ε / 2, z.2)
      have hwB_ε : w ∈ Metric.ball z ε := by
        rw [Metric.mem_ball, Prod.dist_eq, max_lt_iff, Real.dist_eq, dist_self, abs_lt]
        dsimp only [w]; exact ⟨⟨by linarith, by linarith⟩, hε⟩
      have hwV : w ∈ SL.Vplus := hLV w (hεU hwB_ε).1 (by change z.1 - ε / 2 < x_K; linarith)
      have hbwK' : TL.bwd w ∈ K' := (hεU hwB_ε).2
      have hbpR : TL.bwd p ∈ Rset := by
        have hmem_union : TL.bwd p ∈ Rset ∪ Lset := hRL_union.symm ▸ hbwd_p_mem
        rcases hmem_union with hR | hL
        · exact hR
        · exfalso
          have hbwL : TL.bwd w ∈ Lset := hComp_L hL hbwK'
          exact hThmA (TL.bwd w) hbwL (by rw [TL.fwd_bwd hwV.1]; exact hwV)
      exact ⟨hbpR, w, hwV, hComp_R hbpR hbwK'⟩
    -- Project Rset and (TL.bwd '' V_+ ∩ Rset) to Phase and contradict MeasurePreserving T μ μ!
    let A_R : Set Phase := qStripSub '' {u : StripSet | u.1 ∈ Rset}
    have hAR_open : IsOpen A_R := isOpenMap_qStripSub _ (hR_open.preimage continuous_subtype_val)
    have hAR_mem : ∀ p (hp : p ∈ StripSet), qStrip p hp ∈ A_R ↔ p ∈ Rset := fun p hp => by
      constructor
      · rintro ⟨⟨u, hu⟩, huR, heq⟩
        obtain ⟨k, h1, h2⟩ := (qStrip_eq_iff hu hp).mp heq
        have hp_eq : p = (u.1 + k, u.2 + k) := Prod.ext h1 h2
        rw [hp_eq]; exact (hR_shift k u).mpr huR
      · intro hpR; exact ⟨⟨p, hp⟩, hpR, rfl⟩
    have hpreA_sub : T ⁻¹' A_R ⊆ A_R := by
      intro x hx
      obtain ⟨⟨u, hu⟩, huR, heq⟩ := hx
      have hlift := TL.hx0_lift ⟨u, hu⟩
      change T.symm (qStrip u hu) = qStrip (TL.bwd u) (TL.bwd_mem hu) at hlift
      have hx_eq : x = qStrip (TL.bwd u) (TL.bwd_mem hu) := by
        calc x = T.symm (T x) := (T.symm_apply_apply x).symm
          _ = T.symm (qStrip u hu) := congrArg T.symm heq.symm
          _ = qStrip (TL.bwd u) (TL.bwd_mem hu) := hlift
      rw [hx_eq, hAR_mem _ (TL.bwd_mem hu)]
      exact (hR_step u huR).1
    have hbwdV_open : IsOpen (TL.bwd '' SL.Vplus) := by
      rw [isOpen_iff_forall_mem_open]
      rintro _ ⟨w, hwV, rfl⟩
      have hopen_pre : IsOpen (StripSet ∩ TL.fwd ⁻¹' SL.Vplus) := by
        rw [isOpen_iff_forall_mem_open]; intro z ⟨hzS, hzV⟩
        have hc := TL.fwd_cont.continuousAt (isOpen_stripSet.mem_nhds hzS)
        obtain ⟨ε, hε, hεU⟩ := Metric.mem_nhds_iff.mp
          (Filter.inter_mem (isOpen_stripSet.mem_nhds hzS) (hc.preimage_mem_nhds (SL.isOpen_Vplus.mem_nhds hzV)))
        exact ⟨Metric.ball z ε, hεU, Metric.isOpen_ball, Metric.mem_ball_self hε⟩
      refine ⟨StripSet ∩ TL.fwd ⁻¹' SL.Vplus, fun z ⟨hzS, hzV⟩ => ⟨TL.fwd z, hzV, TL.bwd_fwd hzS⟩,
        hopen_pre, TL.bwd_mem hwV.1, by rw [mem_preimage, TL.fwd_bwd hwV.1]; exact hwV⟩
    let W_R : Set Phase := qStripSub '' {u : StripSet | u.1 ∈ TL.bwd '' SL.Vplus ∩ Rset}
    have hWR_open : IsOpen W_R :=
      isOpenMap_qStripSub _ ((hbwdV_open.inter hR_open).preimage continuous_subtype_val)
    have hWR_ne : W_R.Nonempty := by
      obtain ⟨p0, hp0R⟩ := hne
      obtain ⟨_, w0, hw0V, hbw0R⟩ := hR_step p0 hp0R
      exact ⟨qStrip (TL.bwd w0) (TL.bwd_mem hw0V.1), ⟨⟨TL.bwd w0, TL.bwd_mem hw0V.1⟩, ⟨⟨w0, hw0V, rfl⟩, hbw0R⟩, rfl⟩⟩
    have hWR_sub : W_R ⊆ A_R := by
      rintro _ ⟨u, ⟨_, huR⟩, rfl⟩; exact ⟨u, huR, rfl⟩
    have hWR_disj : Disjoint (T ⁻¹' A_R) W_R := by
      rw [Set.disjoint_left]
      rintro x hxpre ⟨⟨v, hv⟩, ⟨⟨w, hwV, hbw_eq⟩, _⟩, hx_eq⟩
      have hTw : T x = qStrip w hwV.1 := by
        have hlift := TL.hx0_lift ⟨w, hwV.1⟩
        change T.symm (qStrip w hwV.1) = qStrip (TL.bwd w) (TL.bwd_mem hwV.1) at hlift
        have hx_w : x = T.symm (qStrip w hwV.1) := by
          rw [hlift, ← hx_eq]; exact qStrip_congr hbw_eq.symm
        rw [hx_w, T.apply_symm_apply]
      have hwAR : qStrip w hwV.1 ∈ A_R := hTw ▸ hxpre
      have hwR : w ∈ Rset := (hAR_mem w hwV.1).mp hwAR
      exact hwR.1.2 (subset_closure hwV)
    have hμ_eq : μ (T ⁻¹' A_R) = μ A_R :=
      hμ_mp.measure_preimage hAR_open.measurableSet.nullMeasurableSet
    have hsum_le : μ (T ⁻¹' A_R) + μ W_R ≤ μ A_R := by
      rw [← measure_union hWR_disj hWR_open.measurableSet]
      exact measure_mono (Set.union_subset hpreA_sub hWR_sub)
    rw [hμ_eq] at hsum_le
    have hμW_zero : μ W_R = 0 := by
      have hle0 : μ W_R ≤ 0 := by
        have h1 : μ A_R + μ W_R ≤ μ A_R + 0 := by simpa using hsum_le
        exact (ENNReal.add_le_add_iff_left (measure_ne_top μ A_R)).mp h1
      exact le_antisymm hle0 bot_le
    exact (hμ_pos W_R hWR_open hWR_ne).ne' hμW_zero
  -- STEP 3: Both Rset and Lset are empty ⇒ Ũ_+ ⊆ closure V_+ ⇒ by ball_Vplus_convex_x, V_+ = Ũ_+!
  have hU_sub_clV : liftSet SL.U_plus ⊆ closure SL.Vplus := by
    intro p hpU
    by_contra hnot
    have hmem : p ∈ Rset ∪ Lset := hRL_union.symm ▸ ⟨hpU, hnot⟩
    rw [hR_empty, hL_empty, Set.union_empty] at hmem
    exact hmem
  refine subset_antisymm SL.Vplus_sub_lift_U_plus fun p hpU => ?_
  obtain ⟨r, hr, hBU⟩ := Metric.isOpen_iff.mp hopen_U p hpU
  have hBL_sub : Metric.ball (p.1 - r / 2, p.2) (r / 4) ⊆ Metric.ball p r := fun z hz => by
    rw [Metric.mem_ball, Prod.dist_eq, max_lt_iff, Real.dist_eq, Real.dist_eq, abs_lt, abs_lt] at hz ⊢
    exact ⟨⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩⟩
  have hBR_sub : Metric.ball (p.1 + r / 2, p.2) (r / 4) ⊆ Metric.ball p r := fun z hz => by
    rw [Metric.mem_ball, Prod.dist_eq, max_lt_iff, Real.dist_eq, Real.dist_eq, abs_lt, abs_lt] at hz ⊢
    exact ⟨⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩⟩
  have hpL_cl : (p.1 - r / 2, p.2) ∈ closure SL.Vplus :=
    hU_sub_clV (hBU (hBL_sub (Metric.mem_ball_self (show 0 < r / 4 by linarith))))
  have hpR_cl : (p.1 + r / 2, p.2) ∈ closure SL.Vplus :=
    hU_sub_clV (hBU (hBR_sub (Metric.mem_ball_self (show 0 < r / 4 by linarith))))
  obtain ⟨p1, hp1B, hp1V⟩ := mem_closure_iff.mp hpL_cl (Metric.ball (p.1 - r / 2, p.2) (r / 4))
    Metric.isOpen_ball (Metric.mem_ball_self (show 0 < r / 4 by linarith))
  obtain ⟨p2, hp2B, hp2V⟩ := mem_closure_iff.mp hpR_cl (Metric.ball (p.1 + r / 2, p.2) (r / 4))
    Metric.isOpen_ball (Metric.mem_ball_self (show 0 < r / 4 by linarith))
  have hp1_lt : p1.1 < p.1 := by
    rw [Metric.mem_ball, Prod.dist_eq, max_lt_iff, Real.dist_eq, abs_lt] at hp1B; linarith [hp1B.1.2]
  have hp2_gt : p.1 < p2.1 := by
    rw [Metric.mem_ball, Prod.dist_eq, max_lt_iff, Real.dist_eq, abs_lt] at hp2B; linarith [hp2B.1.1]
  exact SL.ball_Vplus_convex_x hBU (hBL_sub hp1B) hp1V (hBR_sub hp2B) hp2V (Metric.mem_ball_self hr) hp1_lt hp2_gt

end SeparatedLeaf

/-! ### Part 5: Coordinate-Swap Symmetry, Lower Hull, Vertical-Segment Elimination & Leaf Graph Theorem -/

/-- Coordinate swap involution `(u, v) ↦ (v, u)` on `Phase`. -/
def swapPhase : Phase ≃ₜ Phase where
  toFun p := ⟨(p.1.2, p.1.1), p.2.symm⟩
  invFun p := ⟨(p.1.2, p.1.1), p.2.symm⟩
  left_inv p := by ext : 1; rfl
  right_inv p := by ext : 1; rfl
  continuous_toFun := Continuous.subtype_mk
    ((continuous_snd.comp continuous_subtype_val).prodMk (continuous_fst.comp continuous_subtype_val)) _
  continuous_invFun := Continuous.subtype_mk
    ((continuous_snd.comp continuous_subtype_val).prodMk (continuous_fst.comp continuous_subtype_val)) _

lemma swapPhase_symm_eq : swapPhase.symm = swapPhase := rfl

lemma swapPhase_invol (p : Phase) : swapPhase (swapPhase p) = p := by
  ext : 1; rfl

lemma swapPhase_qStrip {p : ℝ × ℝ} (hp : p ∈ StripSet) :
    swapPhase (qStrip p hp) = qStrip (p.2, p.1 + 1) ⟨hp.2, by linarith [hp.1]⟩ := by
  ext : 1; apply Prod.ext
  · rfl
  · exact (coe_addCircle_eq_iff p.1 (p.1 + 1)).mpr ⟨-1, by ring⟩

lemma swapPhase_qStrip_sub {p : ℝ × ℝ} (hp : p ∈ StripSet) :
    swapPhase (qStrip p hp) = qStrip (p.2 - 1, p.1) ⟨by linarith [hp.2], by linarith [hp.1]⟩ := by
  ext : 1; apply Prod.ext
  · exact (coe_addCircle_eq_iff p.2 (p.2 - 1)).mpr ⟨1, by ring⟩
  · rfl

lemma phaseGap_swapPhase (p : Phase) : phaseGap (swapPhase p) = 1 - phaseGap p := by
  obtain ⟨⟨⟨s, t⟩, hst⟩, rfl⟩ := qStripSub_surjective p
  have hst' : (t, s + 1) ∈ StripSet := ⟨hst.2, by linarith [hst.1]⟩
  change phaseGap (swapPhase (qStrip (s, t) hst)) = 1 - phaseGap (qStrip (s, t) hst)
  rw [swapPhase_qStrip hst, phaseGap_qStrip hst', phaseGap_qStrip hst]; ring

lemma liftSet_swapPhase_iff (A : Set Phase) {s t : ℝ} (hst : (s, t) ∈ StripSet) :
    (s, t) ∈ liftSet A ↔ (t, s + 1) ∈ liftSet (swapPhase '' A) := by
  have hst' : (t, s + 1) ∈ StripSet := ⟨hst.2, by linarith [hst.1]⟩
  constructor
  · rintro ⟨_, hA⟩
    exact ⟨hst', ⟨qStrip (s, t) hst, hA, swapPhase_qStrip hst⟩⟩
  · rintro ⟨_, ⟨q, hqA, heq⟩⟩
    refine ⟨hst, ?_⟩
    have hq_eq : q = qStrip (s, t) hst := swapPhase.injective (heq.trans (swapPhase_qStrip hst).symm)
    rwa [← hq_eq]

/-- Swapped twist lift for `T_swap := swapPhase ∘ T⁻¹ ∘ swapPhase`. -/
def TwistLift.swap {T : Phase ≃ₜ Phase} (TL : TwistLift T) :
    TwistLift ((swapPhase.trans T.symm).trans swapPhase) where
  x2 u v := TL.x0 v (u + 1) + 1
  x0 u v := TL.x2 (v - 1) u - 1
  hx2_strip u v h1 h2 := by
    have h := TL.hx0_strip v (u + 1) h2 (by linarith)
    exact ⟨by linarith [h.2], by linarith [h.1]⟩
  hx0_strip u v h1 h2 := by
    have h := TL.hx2_strip (v - 1) u (by linarith) (by linarith)
    exact ⟨by linarith [h.2], by linarith [h.1]⟩
  hx2_cont :=
    (TL.hx0_cont.comp (continuousOn_snd.prodMk (continuousOn_fst.add continuousOn_const))
      (fun p hp => ⟨hp.2, by change p.1 + 1 < p.2 + 1; linarith [hp.1]⟩)).add continuousOn_const
  hx0_cont :=
    (TL.hx2_cont.comp ((continuousOn_snd.sub continuousOn_const).prodMk continuousOn_fst)
      (fun p hp => ⟨by change p.2 - 1 < p.1; linarith [hp.2], by change p.1 < p.2 - 1 + 1; linarith [hp.1]⟩)).sub continuousOn_const
  hx2_per u v h1 h2 := by
    have h := TL.hx0_per v (u + 1) h2 (by linarith)
    have heq : u + 1 + 1 = (u + 1) + 1 := rfl
    rw [heq, h]
  hx0_per u v h1 h2 := by
    have h := TL.hx2_per (v - 1) u (by linarith) (by linarith)
    have heq : v + 1 - 1 = (v - 1) + 1 := by ring
    rw [heq, h]; ring
  hx2_lift p := by
    rcases p with ⟨⟨u, v⟩, hp⟩
    have h1 : (v, u + 1) ∈ StripSet := ⟨hp.2, by linarith [hp.1]⟩
    have h2 : (TL.x0 v (u + 1), v) ∈ StripSet := TL.hx0_strip v (u + 1) h1.1 h1.2
    have h3 : (v, TL.x0 v (u + 1) + 1) ∈ StripSet := ⟨h2.2, by linarith [h2.1]⟩
    change swapPhase (T.symm (swapPhase (qStrip (u, v) hp))) = qStrip (v, TL.x0 v (u + 1) + 1) h3
    rw [swapPhase_qStrip hp]
    have hlift : T.symm (qStrip (v, u + 1) h1) = qStrip (TL.x0 v (u + 1), v) h2 := TL.hx0_lift ⟨(v, u + 1), h1⟩
    rw [hlift, swapPhase_qStrip h2]
  hx0_lift p := by
    rcases p with ⟨⟨u, v⟩, hp⟩
    have h1 : (v - 1, u) ∈ StripSet := ⟨by linarith [hp.2], by linarith [hp.1]⟩
    have h2 : (u, TL.x2 (v - 1) u) ∈ StripSet := TL.hx2_strip (v - 1) u h1.1 h1.2
    have h3 : (TL.x2 (v - 1) u - 1, u) ∈ StripSet := ⟨by linarith [h2.2], by linarith [h2.1]⟩
    change swapPhase (T (swapPhase (qStrip (u, v) hp))) = qStrip (TL.x2 (v - 1) u - 1, u) h3
    rw [swapPhase_qStrip_sub hp]
    have hlift : T (qStrip (v - 1, u) h1) = qStrip (u, TL.x2 (v - 1) u) h2 := TL.hx2_lift ⟨(v - 1, u), h1⟩
    rw [hlift, swapPhase_qStrip_sub h2]
  hx0_x2 u v h1 h2 := by
    have h := TL.hx2_x0 v (u + 1) h2 (by linarith)
    have heq : TL.x0 v (u + 1) + 1 - 1 = TL.x0 v (u + 1) := by ring
    rw [heq, h]; ring
  hx2_x0 u v h1 h2 := by
    have h := TL.hx0_x2 (v - 1) u (by linarith) (by linarith)
    have heq : TL.x2 (v - 1) u - 1 + 1 = TL.x2 (v - 1) u := by ring
    rw [heq, h]; ring
  hx2_anti v u1 hu1 u2 hu2 hlt := by
    have h := TL.hx0_anti v (show u1 + 1 ∈ Ioo v (v + 1) from ⟨by linarith [hu1.1], by linarith [hu1.2]⟩)
      (show u2 + 1 ∈ Ioo v (v + 1) from ⟨by linarith [hu2.1], by linarith [hu2.2]⟩) (by linarith)
    change TL.x0 v (u2 + 1) + 1 < TL.x0 v (u1 + 1) + 1; linarith
  hx0_anti u v1 hv1 v2 hv2 hlt := by
    have h := TL.hx2_anti u (show v1 - 1 ∈ Ioo (u - 1) u from ⟨by linarith [hv1.1], by linarith [hv1.2]⟩)
      (show v2 - 1 ∈ Ioo (u - 1) u from ⟨by linarith [hv2.1], by linarith [hv2.2]⟩) (by linarith)
    change TL.x2 (v2 - 1) u - 1 < TL.x2 (v1 - 1) u - 1; linarith
  hx2_lim_top v := by
    have h1 : Tendsto (fun u : ℝ => u + 1) (𝓝[>] (v - 1)) (𝓝[>] v) :=
      tendsto_nhdsWithin_of_tendsto_nhds_of_eventually_within _
        (by
          have h0 : Tendsto (fun u : ℝ => u + 1) (𝓝 (v - 1)) (𝓝 ((v - 1) + 1)) :=
            (continuous_id.add continuous_const).tendsto (v - 1)
          rw [sub_add_cancel] at h0
          exact h0.mono_left nhdsWithin_le_nhds)
        (eventually_nhdsWithin_of_forall fun u hu => by change v < u + 1; linarith [mem_Ioi.mp hu])
    exact ((TL.hx0_lim_bot v).comp h1).add tendsto_const_nhds
  hx2_lim_bot v := by
    have h1 : Tendsto (fun u : ℝ => u + 1) (𝓝[<] v) (𝓝[<] (v + 1)) :=
      tendsto_nhdsWithin_of_tendsto_nhds_of_eventually_within _
        (((continuous_id.add continuous_const).tendsto v).mono_left nhdsWithin_le_nhds)
        (eventually_nhdsWithin_of_forall fun u hu => by change u + 1 < v + 1; linarith [mem_Iio.mp hu])
    simpa using ((TL.hx0_lim_top v).comp h1).add (tendsto_const_nhds (x := (1 : ℝ)))
  hx0_lim_bot u := by
    have h1 : Tendsto (fun v : ℝ => v - 1) (𝓝[>] u) (𝓝[>] (u - 1)) :=
      tendsto_nhdsWithin_of_tendsto_nhds_of_eventually_within _
        (((continuous_id.sub continuous_const).tendsto u).mono_left nhdsWithin_le_nhds)
        (eventually_nhdsWithin_of_forall fun v hv => by change u - 1 < v - 1; linarith [mem_Ioi.mp hv])
    simpa using ((TL.hx2_lim_top u).comp h1).sub (tendsto_const_nhds (x := (1 : ℝ)))
  hx0_lim_top u := by
    have h1 : Tendsto (fun v : ℝ => v - 1) (𝓝[<] (u + 1)) (𝓝[<] u) :=
      tendsto_nhdsWithin_of_tendsto_nhds_of_eventually_within _
        (by
          have h0 : Tendsto (fun v : ℝ => v - 1) (𝓝 (u + 1)) (𝓝 ((u + 1) - 1)) :=
            (continuous_id.sub continuous_const).tendsto (u + 1)
          rw [add_sub_cancel_right] at h0
          exact h0.mono_left nhdsWithin_le_nhds)
        (eventually_nhdsWithin_of_forall fun v hv => by change v - 1 < u; linarith [mem_Iio.mp hv])
    exact ((TL.hx2_lim_bot u).comp h1).sub tendsto_const_nhds

/-- Swapped `SeparatedLeaf` under `swapPhase` (exchanging `U_minus` and `U_plus`). -/
def SeparatedLeaf.swap {T : Phase ≃ₜ Phase} {C : Set Phase} (SL : SeparatedLeaf T C) :
    SeparatedLeaf ((swapPhase.trans T.symm).trans swapPhase) (swapPhase '' C) where
  U_minus := swapPhase '' SL.U_plus
  U_plus := swapPhase '' SL.U_minus
  hUm_open := swapPhase.isOpenMap _ SL.hUp_open
  hUp_open := swapPhase.isOpenMap _ SL.hUm_open
  hDisj := by
    rw [Set.disjoint_left]
    rintro _ ⟨p, hp, rfl⟩ ⟨q, hq, heq⟩
    exact Set.disjoint_left.mp SL.hDisj hq (swapPhase.injective heq ▸ hp)
  hUnion := by
    rw [← Set.image_union, Set.union_comm, SL.hUnion]
    ext p; simp only [mem_image, mem_compl_iff]
    constructor
    · rintro ⟨q, hq, rfl⟩ ⟨r, hr, heq⟩; exact hq (swapPhase.injective heq ▸ hr)
    · intro h; refine ⟨swapPhase p, fun hC => h ⟨swapPhase p, hC, swapPhase_invol p⟩, swapPhase_invol p⟩
  hUm_conn := SL.hUp_conn.image swapPhase swapPhase.continuous.continuousOn
  hUp_conn := SL.hUm_conn.image swapPhase swapPhase.continuous.continuousOn
  δ := SL.δ
  hδ_pos := SL.hδ_pos
  hcollar p := by
    constructor
    · intro hlt
      have hhi : 1 - SL.δ < phaseGap (swapPhase p) := by rw [phaseGap_swapPhase]; linarith
      exact ⟨swapPhase p, (SL.hcollar (swapPhase p)).2 hhi, swapPhase_invol p⟩
    · intro hgt
      have hlo : phaseGap (swapPhase p) < SL.δ := by rw [phaseGap_swapPhase]; linarith
      exact ⟨swapPhase p, (SL.hcollar (swapPhase p)).1 hlo, swapPhase_invol p⟩
  hfront := by
    rintro _ ⟨p, hpC, rfl⟩
    have ⟨hm, hp⟩ := SL.hfront p hpC
    rw [← swapPhase.image_closure, ← swapPhase.image_closure]
    exact ⟨⟨p, hp, rfl⟩, ⟨p, hm, rfl⟩⟩
  hC_inv := by
    have hT_symm_C : T.symm '' C = C := by
      ext p; simp only [mem_image]; constructor
      · rintro ⟨q, hqC, rfl⟩
        rw [← SL.hC_inv] at hqC; rcases hqC with ⟨r, hrC, heq⟩
        rwa [← heq, T.symm_apply_apply]
      · intro hpC; exact ⟨T p, SL.hC_inv ▸ ⟨p, hpC, rfl⟩, T.symm_apply_apply p⟩
    ext p; simp only [mem_image, Homeomorph.trans_apply]
    constructor
    · rintro ⟨_, ⟨q, hqC, rfl⟩, rfl⟩
      rw [swapPhase_invol]
      exact ⟨T.symm q, hT_symm_C ▸ ⟨q, hqC, rfl⟩, rfl⟩
    · rintro ⟨q, hqC, rfl⟩
      refine ⟨swapPhase (T q), ⟨T q, SL.hC_inv ▸ ⟨q, hqC, rfl⟩, rfl⟩, ?_⟩
      rw [swapPhase_invol, T.symm_apply_apply]
  hC_wind := by
    obtain ⟨e, he_emb, he_range, a, ha_cont, ha_shift, ha_coe⟩ := SL.hC_wind
    refine ⟨swapPhase ∘ e, swapPhase.isEmbedding.comp he_emb, by rw [Set.range_comp, he_range],
      fun τ => a τ + phaseGap (e (τ : BoundaryCircle)),
      ha_cont.add (continuous_phaseGap.comp (he_emb.continuous.comp QuotientAddGroup.continuous_mk)),
      fun τ => ?_, fun τ => ?_⟩
    · have h1 : ((τ + 1 : ℝ) : BoundaryCircle) = (τ : BoundaryCircle) :=
        (coe_addCircle_eq_iff (τ + 1) τ).mpr ⟨1, by ring⟩
      dsimp only; rw [ha_shift, h1]; ring
    · change ((a τ + phaseGap (e (τ : BoundaryCircle)) : ℝ) : BoundaryCircle) = (e (τ : BoundaryCircle)).second
      rw [QuotientAddGroup.mk_add _ (a τ), ha_coe τ]
      obtain ⟨⟨⟨s, t⟩, hst⟩, heq⟩ := qStripSub_surjective (e (τ : BoundaryCircle))
      rw [← heq, qStripSub, phaseGap_qStrip hst]
      change (s : BoundaryCircle) + ((t - s : ℝ) : BoundaryCircle) = (t : BoundaryCircle)
      rw [← QuotientAddGroup.mk_add _ s (t - s), add_sub_cancel]

namespace SeparatedLeaf

variable {T : Phase ≃ₜ Phase} {C : Set Phase} (SL : SeparatedLeaf T C)
include SL

lemma fwd_mem_lift_U_minus_iff (TL : TwistLift T) {p : ℝ × ℝ} (hp : p ∈ StripSet) :
    TL.fwd p ∈ liftSet SL.U_minus ↔ p ∈ liftSet SL.U_minus := by
  have hinv := (SL.T_invariant_sides TL).2
  have hlift : T (qStrip p hp) = qStrip (TL.fwd p) (TL.fwd_mem hp) := TL.hx2_lift ⟨p, hp⟩
  constructor
  · rintro ⟨_, hTp⟩
    refine ⟨hp, ?_⟩
    rw [← hlift, ← hinv] at hTp
    rcases hTp with ⟨q, hq, heq⟩; exact T.injective heq ▸ hq
  · rintro ⟨_, hp'⟩
    exact ⟨TL.fwd_mem hp, hlift ▸ hinv ▸ ⟨qStrip p hp, hp', rfl⟩⟩

lemma fwd_mem_liftC_iff (TL : TwistLift T) {p : ℝ × ℝ} (hp : p ∈ StripSet) :
    TL.fwd p ∈ liftSet C ↔ p ∈ liftSet C := by
  have hlift : T (qStrip p hp) = qStrip (TL.fwd p) (TL.fwd_mem hp) := TL.hx2_lift ⟨p, hp⟩
  constructor
  · rintro ⟨_, hTp⟩
    refine ⟨hp, ?_⟩
    rw [← hlift, ← SL.hC_inv] at hTp
    rcases hTp with ⟨q, hq, heq⟩; exact T.injective heq ▸ hq
  · rintro ⟨_, hp'⟩
    exact ⟨TL.fwd_mem hp, hlift ▸ SL.hC_inv ▸ ⟨qStrip p hp, hp', rfl⟩⟩

/-- **Complete Birkhoff Graph Theorem for a Single Invariant Leaf**:
Under a twist lift `TL : TwistLift T` and a finite positive `T`-invariant Borel measure `μ`,
the lifted leaf `liftSet C` is the graph of a continuous strictly increasing 1-equivariant
function `f = SL.psiPlus : ℝ → ℝ` satisfying `x < f x < x + 1` and `TL.x2 x (f x) = f (f x)`! -/
lemma leaf_is_strictMono_graph (TL : TwistLift T) (μ : Measure Phase) [IsFiniteMeasure μ]
    (hμ_mp : MeasurePreserving T μ μ)
    (hμ_pos : ∀ U : Set Phase, IsOpen U → U.Nonempty → 0 < μ U) :
    SL.psiMinus = SL.psiPlus ∧
    Continuous SL.psiPlus ∧
    StrictMono SL.psiPlus ∧
    (∀ x y, (x, y) ∈ liftSet C ↔ y = SL.psiPlus x) ∧
    (∀ x, TL.x2 x (SL.psiPlus x) = SL.psiPlus (SL.psiPlus x)) ∧
    (∀ x, TL.x0 (SL.psiPlus x) (SL.psiPlus (SL.psiPlus x)) = x) := by
  -- 1. Upper hull: Vplus = liftSet U_plus!
  have hVp_eq : SL.Vplus = liftSet SL.U_plus := SL.upper_hull_eq TL μ hμ_mp hμ_pos
  -- 2. Horizontal left-ray closure of liftSet U_plus (via TL.hx2_anti + Vplus = U_plus)!
  have hH_plus : ∀ s' s t, s' < s → s < t → t < s' + 1 →
      (s, t) ∈ liftSet SL.U_plus → (s', t) ∈ liftSet SL.U_plus := by
    intro s' s t h1 h2 h3 hU
    have hsS : (s, t) ∈ StripSet := ⟨h2, by linarith⟩
    have hs'S : (s', t) ∈ StripSet := ⟨by linarith, h3⟩
    have hfwU : TL.fwd (s, t) ∈ SL.Vplus := hVp_eq.symm ▸ (SL.fwd_mem_lift_U_plus_iff TL hsS).mpr hU
    have hanti := TL.hx2_anti t ⟨by linarith, by linarith⟩ ⟨by linarith, h2⟩ h1
    have hfw'V : TL.fwd (s', t) ∈ SL.Vplus := ⟨TL.fwd_mem hs'S, lt_trans hfwU.2 hanti⟩
    exact (SL.fwd_mem_lift_U_plus_iff TL hs'S).mp (hVp_eq ▸ hfw'V)
  -- 3. Monotonicity of psiPlus (5 lines)!
  have hpsiP_mono : Monotone SL.psiPlus := by
    intro x1 x2 hle
    rcases eq_or_lt_of_le hle with rfl | hlt
    · exact le_rfl
    · by_cases hgap : SL.psiPlus x2 < x1 + 1
      · by_contra hgt; push Not at hgt
        set y := min (SL.psiPlus x1) ((SL.psiPlus x2 + (x1 + 1)) / 2)
        have hy_gt : SL.psiPlus x2 < y := lt_min hgt (by linarith)
        have hy_lt : y < x1 + 1 := lt_of_le_of_lt (min_le_right _ _) (by linarith)
        have h2S : (x2, y) ∈ StripSet := ⟨lt_trans (SL.psiPlus_mem x2).1.1 hy_gt, by linarith⟩
        have h2U : (x2, y) ∈ liftSet SL.U_plus := hVp_eq ▸ ⟨h2S, hy_gt⟩
        have h1U : (x1, y) ∈ liftSet SL.U_plus := hH_plus x1 x2 y hlt h2S.1 hy_lt h2U
        have h1V : (x1, y) ∈ SL.Vplus := hVp_eq.symm ▸ h1U
        linarith [h1V.2, min_le_left (SL.psiPlus x1) ((SL.psiPlus x2 + (x1 + 1)) / 2)]
      · push Not at hgap
        exact (SL.psiPlus_mem x1).1.2.le.trans hgap
  -- 4. Coordinate-swap symmetry gives H_minus, Vminus = liftSet U_minus, and Monotone psiMinus!
  let μ' : Measure Phase := μ.map swapPhase
  have : IsFiniteMeasure μ' := Measure.isFiniteMeasure_map μ swapPhase
  have hmp_symm : MeasurePreserving T.symm μ μ := by
    refine ⟨T.symm.continuous.measurable, ?_⟩
    ext s hs
    rw [Measure.map_apply T.symm.continuous.measurable hs]
    have hpre : T.symm ⁻¹' s = T '' s := by
      ext x; simp only [mem_preimage, mem_image]
      exact ⟨fun h => ⟨T.symm x, h, T.apply_symm_apply x⟩, fun ⟨y, hy, heq⟩ => by rw [← heq, T.symm_apply_apply]; exact hy⟩
    have hTpre : T ⁻¹' (T '' s) = s := Set.preimage_image_eq s T.injective
    have hTs_meas : MeasurableSet (T '' s) := by rw [← hpre]; exact T.symm.continuous.measurable hs
    have h1 := hμ_mp.measure_preimage hTs_meas.nullMeasurableSet
    rw [hTpre] at h1; rw [hpre]; exact h1.symm
  have hmp_swap : MeasurePreserving ((swapPhase.trans T.symm).trans swapPhase) μ' μ' := by
    refine ⟨((swapPhase.trans T.symm).trans swapPhase).continuous.measurable, ?_⟩
    dsimp only [μ']
    rw [Measure.map_map ((swapPhase.trans T.symm).trans swapPhase).continuous.measurable swapPhase.continuous.measurable]
    have hcomp : ((swapPhase.trans T.symm).trans swapPhase) ∘ swapPhase = swapPhase ∘ T.symm := by
      ext x : 1; simp [Homeomorph.trans_apply, swapPhase_invol]
    rw [hcomp, ← Measure.map_map swapPhase.continuous.measurable T.symm.continuous.measurable, hmp_symm.map_eq]
  have hμ'_pos : ∀ U : Set Phase, IsOpen U → U.Nonempty → 0 < μ' U := fun U hU hUne => by
    dsimp only [μ']
    rw [Measure.map_apply swapPhase.continuous.measurable hU.measurableSet]
    obtain ⟨u, hu⟩ := hUne
    exact hμ_pos (swapPhase ⁻¹' U) (hU.preimage swapPhase.continuous) ⟨swapPhase u, by rwa [mem_preimage, swapPhase_invol]⟩
  have hSwapVp : SL.swap.Vplus = liftSet SL.swap.U_plus :=
    SL.swap.upper_hull_eq TL.swap μ' hmp_swap hμ'_pos
  have hH_minus : ∀ s s' t, s < s' → s' < t → t < s + 1 →
      (s, t) ∈ liftSet SL.U_minus → (s', t) ∈ liftSet SL.U_minus := by
    intro s s' t h1 h2 h3 hU
    have hsS : (s, t) ∈ StripSet := ⟨by linarith, h3⟩
    have hs'S : (s', t) ∈ StripSet := ⟨h2, by linarith⟩
    have hswV : (t, s + 1) ∈ SL.swap.Vplus :=
      hSwapVp.symm ▸ (liftSet_swapPhase_iff SL.U_minus hsS).mp hU
    have hsw'V : (t, s' + 1) ∈ SL.swap.Vplus :=
      ⟨⟨hs'S.2, by linarith [hs'S.1]⟩, lt_trans hswV.2 (by linarith)⟩
    exact (liftSet_swapPhase_iff SL.U_minus hs'S).mpr (hSwapVp ▸ hsw'V)
  have hVm_eq : SL.Vminus = liftSet SL.U_minus := by
    refine subset_antisymm SL.Vminus_sub_lift_U_minus fun ⟨t, y⟩ hU => ?_
    have htyS : (t, y) ∈ StripSet := hU.1
    rw [SL.Vminus_iff_down_ray htyS]
    intro y' hy'
    rcases eq_or_lt_of_le hy'.2 with rfl | hlt
    · exact hU
    · set s := TL.x0 t y
      set s' := TL.x0 t y'
      have hsS : (s, t) ∈ StripSet := TL.hx0_strip t y htyS.1 htyS.2
      have hty'S : (t, y') ∈ StripSet := ⟨hy'.1, lt_trans hlt htyS.2⟩
      have hs'S : (s', t) ∈ StripSet := TL.hx0_strip t y' hty'S.1 hty'S.2
      have hs_lt_s' : s < s' := TL.hx0_anti t hty'S htyS hlt
      have hsU : (s, t) ∈ liftSet SL.U_minus := by
        rw [← SL.fwd_mem_lift_U_minus_iff TL hsS]
        have heq : TL.fwd (s, t) = (t, y) := TL.fwd_bwd htyS
        rwa [heq]
      have hs'U : (s', t) ∈ liftSet SL.U_minus := hH_minus s s' t hs_lt_s' hs'S.1 hsS.2 hsU
      have hfw : TL.fwd (s', t) ∈ liftSet SL.U_minus := (SL.fwd_mem_lift_U_minus_iff TL hs'S).mpr hs'U
      have heq : TL.fwd (s', t) = (t, y') := TL.fwd_bwd hty'S
      rwa [heq] at hfw
  have hpsiM_mono : Monotone SL.psiMinus := by
    intro x1 x2 hle
    rcases eq_or_lt_of_le hle with rfl | hlt
    · exact le_rfl
    · by_cases hgap : x2 < SL.psiMinus x1
      · by_contra hgt; push Not at hgt
        set y := max (SL.psiMinus x2) ((x2 + SL.psiMinus x1) / 2)
        have hy_gt : x2 < y := lt_of_lt_of_le (by linarith) (le_max_right _ _)
        have hy_lt : y < SL.psiMinus x1 := max_lt hgt (by linarith)
        have h1S : (x1, y) ∈ StripSet := ⟨by linarith, lt_trans hy_lt (SL.psiMinus_mem x1).1.2⟩
        have h1U : (x1, y) ∈ liftSet SL.U_minus := hVm_eq ▸ ⟨h1S, hy_lt⟩
        have h2U : (x2, y) ∈ liftSet SL.U_minus := hH_minus x1 x2 y hlt hy_gt h1S.2 h1U
        have h2V : (x2, y) ∈ SL.Vminus := hVm_eq.symm ▸ h2U
        linarith [h2V.2, le_max_left (SL.psiMinus x2) ((x2 + SL.psiMinus x1) / 2)]
      · push Not at hgap
        exact hgap.trans (SL.psiMinus_mem x2).1.1.le
  -- 5. Separation: ∀ x1 < x2, psiPlus x1 ≤ psiMinus x2 (otherwise open rectangle ⊆ liftSet C)!
  have hpsiP_le_psiM : ∀ x1 x2, x1 < x2 → SL.psiPlus x1 ≤ SL.psiMinus x2 := by
    intro x1 x2 hlt
    by_contra hgt; push Not at hgt
    let R : Set (ℝ × ℝ) := Ioo x1 x2 ×ˢ Ioo (SL.psiMinus x2) (SL.psiPlus x1)
    have hR_open : IsOpen R := isOpen_Ioo.prod isOpen_Ioo
    have hR_subC : R ⊆ liftSet C := fun ⟨x, y⟩ ⟨hx, hy⟩ => by
      have hxyS : (x, y) ∈ StripSet :=
        ⟨lt_trans hx.2 (lt_trans (SL.psiMinus_mem x2).1.1 hy.1),
         lt_trans hy.2 (lt_trans (SL.psiPlus_mem x1).1.2 (by linarith [hx.1]))⟩
      refine ⟨hxyS, ?_⟩
      by_contra hnotC
      rcases SL.mem_U_plus_or_minus_of_not_C hnotC with hm | hp
      · have hV : (x, y) ∈ SL.Vminus := hVm_eq.symm ▸ ⟨hxyS, hm⟩
        linarith [hpsiM_mono hx.2.le, hy.1, hV.2]
      · have hV : (x, y) ∈ SL.Vplus := hVp_eq.symm ▸ ⟨hxyS, hp⟩
        linarith [hpsiP_mono hx.1.le, hy.2, hV.2]
    set pm : ℝ × ℝ := ((x1 + x2) / 2, (SL.psiMinus x2 + SL.psiPlus x1) / 2)
    have hpm_R : pm ∈ R := by dsimp only [pm, R]; exact ⟨⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩⟩
    have hpm_C : pm ∈ liftSet C := hR_subC hpm_R
    have hO_open : IsOpen (qStripSub '' (Subtype.val ⁻¹' R)) :=
      isOpenMap_qStripSub _ (hR_open.preimage continuous_subtype_val)
    have hpm_O : qStrip pm hpm_C.1 ∈ qStripSub '' (Subtype.val ⁻¹' R) :=
      ⟨⟨pm, hpm_C.1⟩, hpm_R, rfl⟩
    obtain ⟨u, ⟨⟨z, hzS⟩, hzR, rfl⟩, huUp⟩ :=
      mem_closure_iff.mp (SL.hfront _ hpm_C.2).2 _ hO_open hpm_O
    exact SL.not_mem_C_of_U_plus huUp (hR_subC hzR).2
  -- 6. Vertical-segment killer: psiMinus x = psiPlus x for all x!
  have hpsi_eq : SL.psiMinus = SL.psiPlus := by
    funext x0
    apply le_antisymm (SL.psiMinus_le_of_mem (SL.psiPlus_mem x0))
    by_contra hlt; push Not at hlt
    set y1 := SL.psiMinus x0
    set y2 := SL.psiPlus x0
    have hy1S : (x0, y1) ∈ StripSet := (SL.psiMinus_mem x0).1
    have hy2S : (x0, y2) ∈ StripSet := (SL.psiPlus_mem x0).1
    set s1 := TL.x0 x0 y1
    set s2 := TL.x0 x0 y2
    have hs1S : (s1, x0) ∈ StripSet := TL.hx0_strip x0 y1 hy1S.1 hy1S.2
    have hs2S : (s2, x0) ∈ StripSet := TL.hx0_strip x0 y2 hy2S.1 hy2S.2
    have hs2_lt_s1 : s2 < s1 := TL.hx0_anti x0 hy1S hy2S hlt
    have hs1C : (s1, x0) ∈ liftSet C := by
      rw [← SL.fwd_mem_liftC_iff TL hs1S]
      have heq : TL.fwd (s1, x0) = (x0, y1) := TL.fwd_bwd hy1S
      rw [heq]; exact SL.psiMinus_mem x0
    set sm := (s2 + s1) / 2
    have hsm_gt : s2 < sm := by dsimp only [sm]; linarith
    have hsm_lt : sm < s1 := by dsimp only [sm]; linarith
    have hsmS : (sm, x0) ∈ StripSet := ⟨lt_trans hsm_lt hs1S.1, by linarith [hs2S.2]⟩
    have hpsiP_sm_le : SL.psiPlus sm ≤ x0 :=
      (hpsiP_le_psiM sm s1 hsm_lt).trans (SL.psiMinus_le_of_mem hs1C)
    have hxm_lt : TL.x2 sm x0 < y2 := by
      have hanti := TL.hx2_anti x0 ⟨by linarith [hs2S.2], hs2S.1⟩ ⟨by linarith [hsmS.2], hsmS.1⟩ hsm_gt
      have hx2_s2 : TL.x2 s2 x0 = y2 := TL.hx2_x0 x0 y2 hy2S.1 hy2S.2
      linarith
    -- By continuity of t ↦ TL.x2 sm t at t = x0, pick small ε > 0 with (sm, x0 + ε) ∈ StripSet and TL.x2 sm (x0 + ε) < y2!
    have hcont_t : ContinuousAt (fun t => TL.x2 sm t) x0 :=
      (TL.hx2_cont.continuousAt (isOpen_stripSet.mem_nhds hsmS)).comp (continuousAt_const.prodMk continuousAt_id)
    have hnhds : {t : ℝ | (sm, t) ∈ StripSet ∧ TL.x2 sm t < y2} ∈ 𝓝 x0 :=
      Filter.inter_mem
        ((isOpen_stripSet.preimage (continuous_const.prodMk continuous_id)).mem_nhds hsmS)
        (hcont_t.preimage_mem_nhds (Iio_mem_nhds hxm_lt))
    obtain ⟨ε, hε_pos, hε_sub⟩ := Metric.mem_nhds_iff.mp hnhds
    have hxε_mem : x0 + ε / 2 ∈ Metric.ball x0 ε := by
      rw [Metric.mem_ball, Real.dist_eq, abs_lt]; exact ⟨by linarith, by linarith⟩
    have ⟨hεS, hε_lt⟩ := hε_sub hxε_mem
    have hfwεS : (x0 + ε / 2, TL.x2 sm (x0 + ε / 2)) ∈ StripSet := TL.fwd_mem hεS
    have hsm_Vp : (sm, x0 + ε / 2) ∈ SL.Vplus := ⟨hεS, by linarith⟩
    have hfw_Up : TL.fwd (sm, x0 + ε / 2) ∈ liftSet SL.U_plus :=
      (SL.fwd_mem_lift_U_plus_iff TL hεS).mpr (hVp_eq ▸ hsm_Vp)
    have hfw_Vm : TL.fwd (sm, x0 + ε / 2) ∈ SL.Vminus := by
      refine ⟨hfwεS, ?_⟩
      have hle_m : y2 ≤ SL.psiMinus (x0 + ε / 2) := hpsiP_le_psiM x0 (x0 + ε / 2) (by linarith)
      change TL.x2 sm (x0 + ε / 2) < SL.psiMinus (x0 + ε / 2)
      linarith
    have hfw_Um : TL.fwd (sm, x0 + ε / 2) ∈ liftSet SL.U_minus := hVm_eq ▸ hfw_Vm
    exact Set.disjoint_left.mp SL.hDisj hfw_Um.2 hfw_Up.2
  -- 7. Graph characterization, Continuity, StrictMono, and orbit equivariance!
  have hgraph : ∀ x y, (x, y) ∈ liftSet C ↔ y = SL.psiPlus x := fun x y => by
    constructor
    · intro hC
      have h1 : SL.psiMinus x ≤ y := SL.psiMinus_le_of_mem hC
      have h2 : y ≤ SL.psiPlus x := SL.le_psiPlus_of_mem hC
      rw [hpsi_eq] at h1; linarith
    · intro rfl; exact SL.psiPlus_mem x
  have hcont : Continuous SL.psiPlus := by
    rw [Metric.continuous_iff]; intro x0 ε hε
    set η := min (ε / 2) (min ((SL.psiPlus x0 - x0) / 2) ((x0 + 1 - SL.psiPlus x0) / 2))
    have hη_pos : 0 < η := lt_min (half_pos hε)
      (lt_min (half_pos (sub_pos.mpr (SL.psiPlus_mem x0).1.1))
              (half_pos (sub_pos.mpr (SL.psiPlus_mem x0).1.2)))
    have hη_le1 : η ≤ ε / 2 := min_le_left _ _
    have hη_le2 : η ≤ (SL.psiPlus x0 - x0) / 2 := (min_le_right _ _).trans (min_le_left _ _)
    have hη_le3 : η ≤ (x0 + 1 - SL.psiPlus x0) / 2 := (min_le_right _ _).trans (min_le_right _ _)
    have hup_V : (x0, SL.psiPlus x0 + η) ∈ SL.Vplus :=
      ⟨⟨by linarith [(SL.psiPlus_mem x0).1.1], by linarith⟩, by linarith⟩
    have hdn_V : (x0, SL.psiPlus x0 - η) ∈ SL.Vminus :=
      ⟨⟨by linarith, by linarith [(SL.psiPlus_mem x0).1.2]⟩, by rw [hpsi_eq]; linarith⟩
    have hopen_Vp : IsOpen SL.Vplus := hVp_eq ▸ isOpen_liftSet SL.hUp_open
    have hopen_Vm : IsOpen SL.Vminus := hVm_eq ▸ isOpen_liftSet SL.hUm_open
    obtain ⟨δ1, hδ1, hB1⟩ := Metric.isOpen_iff.mp hopen_Vp _ hup_V
    obtain ⟨δ2, hδ2, hB2⟩ := Metric.isOpen_iff.mp hopen_Vm _ hdn_V
    refine ⟨min δ1 δ2, lt_min hδ1 hδ2, fun x hx => ?_⟩
    rw [Real.dist_eq] at hx ⊢
    have h1 : (x, SL.psiPlus x0 + η) ∈ SL.Vplus := hB1 (by
      rw [Metric.mem_ball, Prod.dist_eq, max_lt_iff, Real.dist_eq, dist_self]
      exact ⟨lt_of_lt_of_le hx (min_le_left _ _), hδ1⟩)
    have h2 : (x, SL.psiPlus x0 - η) ∈ SL.Vminus := hB2 (by
      rw [Metric.mem_ball, Prod.dist_eq, max_lt_iff, Real.dist_eq, dist_self]
      exact ⟨lt_of_lt_of_le hx (min_le_right _ _), hδ2⟩)
    have hlt1 : SL.psiPlus x < SL.psiPlus x0 + η := h1.2
    have hlt2 : SL.psiPlus x0 - η < SL.psiPlus x := by
      have h2' : SL.psiPlus x0 - η < SL.psiMinus x := h2.2
      rwa [hpsi_eq] at h2'
    rw [abs_lt]; exact ⟨by linarith, by linarith⟩
  have hstrict : StrictMono SL.psiPlus := by
    intro x1 x2 hlt
    refine lt_of_le_of_ne (hpsiP_mono hlt.le) fun heq => ?_
    set y0 := SL.psiPlus x1
    have h1C : (x1, y0) ∈ liftSet C := SL.psiPlus_mem x1
    have h2C : (x2, y0) ∈ liftSet C := heq ▸ SL.psiPlus_mem x2
    have hfw1 : (y0, TL.x2 x1 y0) ∈ liftSet C := (SL.fwd_mem_liftC_iff TL h1C.1).mpr h1C
    have hfw2 : (y0, TL.x2 x2 y0) ∈ liftSet C := (SL.fwd_mem_liftC_iff TL h2C.1).mpr h2C
    have heq2 : TL.x2 x1 y0 = TL.x2 x2 y0 := ((hgraph _ _).mp hfw1).trans ((hgraph _ _).mp hfw2).symm
    have hanti := TL.hx2_anti y0 ⟨by linarith [h1C.1.2], h1C.1.1⟩ ⟨by linarith [h2C.1.2], h2C.1.1⟩ hlt
    linarith
  have hx2_eq : ∀ x, TL.x2 x (SL.psiPlus x) = SL.psiPlus (SL.psiPlus x) := fun x => by
    have hC := SL.psiPlus_mem x
    have hfw : (SL.psiPlus x, TL.x2 x (SL.psiPlus x)) ∈ liftSet C := (SL.fwd_mem_liftC_iff TL hC.1).mpr hC
    exact (hgraph _ _).mp hfw
  have hx0_eq : ∀ x, TL.x0 (SL.psiPlus x) (SL.psiPlus (SL.psiPlus x)) = x := fun x => by
    rw [← hx2_eq x]
    exact TL.hx0_x2 x (SL.psiPlus x) (SL.psiPlus_mem x).1.1 (SL.psiPlus_mem x).1.2
  exact ⟨hpsi_eq, hcont, hstrict, hgraph, hx2_eq, hx0_eq⟩

end SeparatedLeaf

/-! ### Part 6: Global Birkhoff Foliation Theorem (`F : ℝ → ℝ → ℝ`) -/

/-- **Main Birkhoff Foliation Theorem**:
Given a homeomorphism `T : Phase ≃ₜ Phase` with a twist lift `TL : TwistLift T`, a finite
positive `T`-invariant Borel measure `μ`, and a continuous invariant essential foliation
`HasInvariantFoliation T`, there exists a family of circle-homeomorphism lifts `F : ℝ → ℝ → ℝ`
parametrized by `α ∈ (0, 1)` satisfying ALL 10 hypotheses of `BialyHopf.bialy_hopf_integral_nonpos`! -/
theorem birkhoff_foliation_graphs
    {T : Phase ≃ₜ Phase} (TL : TwistLift T)
    (μ : Measure Phase) [IsFiniteMeasure μ]
    (hμ_mp : MeasurePreserving T μ μ)
    (hμ_pos : ∀ U : Set Phase, IsOpen U → U.Nonempty → 0 < μ U)
    (hFoliated : HasInvariantFoliation T) :
    ∃ F : ℝ → ℝ → ℝ,
      (∀ α ∈ Ioo (0:ℝ) 1, Continuous (F α)) ∧
      (∀ α ∈ Ioo (0:ℝ) 1, StrictMono (F α)) ∧
      (∀ α ∈ Ioo (0:ℝ) 1, ∀ x, F α (x + 1) = F α x + 1) ∧
      (∀ α ∈ Ioo (0:ℝ) 1, ∀ x, x < F α x ∧ F α x < x + 1) ∧
      (∀ α ∈ Ioo (0:ℝ) 1, F α 0 = α) ∧
      (∀ α ∈ Ioo (0:ℝ) 1, ∀ x, TL.x2 x (F α x) = F α (F α x)) ∧
      (∀ α ∈ Ioo (0:ℝ) 1, ∀ x, TL.x0 (F α x) (F α (F α x)) = x) ∧
      (∀ x, StrictMonoOn (fun α => F α x) (Ioo (0:ℝ) 1)) ∧
      (∀ s t, s < t → t < s + 1 → ∃! α ∈ Ioo (0:ℝ) 1, F α s = t) ∧
      ContinuousOn (fun p : ℝ × ℝ => F p.1 p.2) (Ioo (0:ℝ) 1 ×ˢ univ) := by
  obtain ⟨leaf, hself, heq, hinv_wind, hchart_all⟩ := hFoliated
  -- Construct a SeparatedLeaf for every p0 ∈ Phase using Part 3 (`leaf_separation`)!
  have mkSL : ∀ p0 : Phase, SeparatedLeaf T (leaf p0) := fun p0 => by
    have hsep := leaf_separation hself heq (fun p => (hinv_wind p).2) hchart_all p0
    let U_m := hsep.choose
    let h1 := hsep.choose_spec
    let U_p := h1.choose
    let h2 := h1.choose_spec
    let hδ := h2.2.2.2.2.2.2.1
    exact
      { U_minus := U_m
        U_plus := U_p
        hUm_open := h2.1
        hUp_open := h2.2.1
        hDisj := h2.2.2.1
        hUnion := h2.2.2.2.1
        hUm_conn := h2.2.2.2.2.1
        hUp_conn := h2.2.2.2.2.2.1
        δ := hδ.choose
        hδ_pos := hδ.choose_spec.1
        hcollar := hδ.choose_spec.2
        hfront := h2.2.2.2.2.2.2.2
        hC_inv := (hinv_wind p0).1
        hC_wind := (hinv_wind p0).2 }
  -- Define F α x = (mkSL (qStrip (0, α))).psiPlus x for α ∈ (0, 1)!
  let pOf : ∀ α : ℝ, α ∈ Ioo (0:ℝ) 1 → Phase := fun α hα =>
    qStrip (0, α) ⟨hα.1, by linarith [hα.2]⟩
  let F : ℝ → ℝ → ℝ := fun α x =>
    if h : α ∈ Ioo (0:ℝ) 1 then (mkSL (pOf α h)).psiPlus x else x + 1 / 2
  have hF_def : ∀ α (hα : α ∈ Ioo (0:ℝ) 1), F α = (mkSL (pOf α hα)).psiPlus := fun α hα => by
    funext x; dsimp only [F]; rw [dite_eq_left_of_eq_true (eq_true hα)]
  have hgraph_SL : ∀ p0 : Phase,
      Continuous (mkSL p0).psiPlus ∧
      StrictMono (mkSL p0).psiPlus ∧
      (∀ x y, (x, y) ∈ liftSet (leaf p0) ↔ y = (mkSL p0).psiPlus x) ∧
      (∀ x, TL.x2 x ((mkSL p0).psiPlus x) = (mkSL p0).psiPlus ((mkSL p0).psiPlus x)) ∧
      (∀ x, TL.x0 ((mkSL p0).psiPlus x) ((mkSL p0).psiPlus ((mkSL p0).psiPlus x)) = x) := fun p0 => by
    have h := (mkSL p0).leaf_is_strictMono_graph TL μ hμ_mp hμ_pos
    exact ⟨h.2.1, h.2.2.1, h.2.2.2.1, h.2.2.2.2.1, h.2.2.2.2.2⟩
  have hF_cont_x : ∀ α ∈ Ioo (0:ℝ) 1, Continuous (F α) := fun α hα => by
    rw [hF_def α hα]; exact (hgraph_SL _).1
  have hF_mono_x : ∀ α ∈ Ioo (0:ℝ) 1, StrictMono (F α) := fun α hα => by
    rw [hF_def α hα]; exact (hgraph_SL _).2.1
  have hF_per : ∀ α ∈ Ioo (0:ℝ) 1, ∀ x, F α (x + 1) = F α x + 1 := fun α hα x => by
    rw [hF_def α hα]; exact (mkSL _).psiPlus_shift x
  have hF_strip : ∀ α ∈ Ioo (0:ℝ) 1, ∀ x, x < F α x ∧ F α x < x + 1 := fun α hα x => by
    rw [hF_def α hα]; exact ((mkSL _).psiPlus_mem x).1
  have hF_zero : ∀ α ∈ Ioo (0:ℝ) 1, F α 0 = α := fun α hα => by
    rw [hF_def α hα]
    have hmem : ((0 : ℝ), α) ∈ liftSet (leaf (pOf α hα)) := ⟨⟨hα.1, by linarith [hα.2]⟩, hself _⟩
    exact ((hgraph_SL _).2.2.1 0 α).mp hmem |>.symm
  have hF_x2 : ∀ α ∈ Ioo (0:ℝ) 1, ∀ x, TL.x2 x (F α x) = F α (F α x) := fun α hα x => by
    rw [hF_def α hα]; exact (hgraph_SL _).2.2.2.1 x
  have hF_x0 : ∀ α ∈ Ioo (0:ℝ) 1, ∀ x, TL.x0 (F α x) (F α (F α x)) = x := fun α hα x => by
    rw [hF_def α hα]; exact (hgraph_SL _).2.2.2.2 x
  have hF_mono_α : ∀ x, StrictMonoOn (fun α => F α x) (Ioo (0:ℝ) 1) := by
    intro x α1 hα1 α2 hα2 hlt
    -- Continuous function d(t) = F α2 t - F α1 t never vanishes (leaves are disjoint) and d(0) = α2 - α1 > 0!
    have hne : ∀ t : ℝ, F α1 t ≠ F α2 t := fun t heq_t => by
      have h1 : (t, F α1 t) ∈ liftSet (leaf (pOf α1 hα1)) := by
        rw [hF_def α1 hα1]; exact (mkSL _).psiPlus_mem t
      have h2 : (t, F α1 t) ∈ liftSet (leaf (pOf α2 hα2)) := by
        rw [heq_t, hF_def α2 hα2]; exact (mkSL _).psiPlus_mem t
      have hleaf_eq : leaf (pOf α1 hα1) = leaf (pOf α2 hα2) :=
        (heq _ _ h1.2).symm.trans (heq _ _ h2.2)
      have hmem2 : ((0 : ℝ), α2) ∈ liftSet (leaf (pOf α1 hα1)) :=
        ⟨⟨hα2.1, by linarith [hα2.2]⟩, hleaf_eq ▸ hself (pOf α2 hα2)⟩
      have hα2_eq : α2 = F α1 0 := by rw [hF_def α1 hα1]; exact ((hgraph_SL _).2.2.1 0 α2).mp hmem2
      rw [hF_zero α1 hα1] at hα2_eq
      linarith
    by_contra hge; push Not at hge
    have hlt_x : F α2 x < F α1 x := lt_of_le_of_ne hge (hne x).symm
    let d : ℝ → ℝ := fun t => F α2 t - F α1 t
    have hd_cont : Continuous d := (hF_cont_x α2 hα2).sub (hF_cont_x α1 hα1)
    have hd0 : 0 < d 0 := by dsimp only [d]; rw [hF_zero α1 hα1, hF_zero α2 hα2]; linarith
    have hdx : d x < 0 := by dsimp only [d]; linarith
    rcases le_total 0 x with h0x | hx0
    · obtain ⟨t0, _, ht0⟩ := intermediate_value_Icc' h0x hd_cont.continuousOn ⟨hdx.le, hd0.le⟩
      exact hne t0 (by dsimp only [d] at ht0; linarith)
    · obtain ⟨t0, _, ht0⟩ := intermediate_value_Icc hx0 hd_cont.continuousOn ⟨hdx.le, hd0.le⟩
      exact hne t0 (by dsimp only [d] at ht0; linarith)
  have hF_bij : ∀ s t, s < t → t < s + 1 → ∃! α ∈ Ioo (0:ℝ) 1, F α s = t := by
    intro s t h1 h2
    set p0 := qStrip (s, t) ⟨h1, h2⟩
    set α := (mkSL p0).psiPlus 0
    have hα_mem : α ∈ Ioo (0:ℝ) 1 := by
      have hst0 := ((mkSL p0).psiPlus_mem 0).1
      exact ⟨hst0.1, by linarith [hst0.2]⟩
    have hpα_in : pOf α hα_mem ∈ leaf p0 := ((mkSL p0).psiPlus_mem 0).2
    have hleaf_eq : leaf (pOf α hα_mem) = leaf p0 := heq p0 (pOf α hα_mem) hpα_in
    have hF_st : F α s = t := by
      rw [hF_def α hα_mem]
      have hmem : (s, t) ∈ liftSet (leaf (pOf α hα_mem)) := ⟨⟨h1, h2⟩, hleaf_eq ▸ hself p0⟩
      exact (((hgraph_SL _).2.2.1 s t).mp hmem).symm
    refine ⟨α, ⟨hα_mem, hF_st⟩, fun β ⟨hβ_mem, hFβ⟩ => ?_⟩
    by_contra hne
    rcases lt_or_gt_of_ne hne with hlt | hgt
    · linarith [hF_mono_α s hβ_mem hα_mem hlt]
    · linarith [hF_mono_α s hα_mem hβ_mem hgt]
  -- Joint continuity: for fixed x, α ↦ F α x is strictMono + surjective onto (x, x + 1) ⇒ continuous in α;
  -- squeezing between F α1 x < F α x < F α2 x gives joint continuity in (α, x)!
  have hF_cont : ContinuousOn (fun p : ℝ × ℝ => F p.1 p.2) (Ioo (0:ℝ) 1 ×ˢ univ) := by
    intro ⟨α0, x0⟩ ⟨hα0, _⟩
    rw [Metric.continuousWithinAt_iff]; intro ε hε
    set y0 := F α0 x0
    have hy0_strip := hF_strip α0 hα0 x0
    set y1 := max ((x0 + y0) / 2) (y0 - ε / 2)
    set y2 := min ((y0 + (x0 + 1)) / 2) (y0 + ε / 2)
    have hy1_gt : x0 < y1 := lt_of_lt_of_le (by linarith [hy0_strip.1]) (le_max_left _ _)
    have hy1_lt : y1 < y0 := max_lt (by linarith [hy0_strip.1]) (by linarith)
    have hy2_gt : y0 < y2 := lt_min (by linarith [hy0_strip.2]) (by linarith)
    have hy2_lt : y2 < x0 + 1 := lt_of_le_of_lt (min_le_left _ _) (by linarith [hy0_strip.2])
    obtain ⟨α1, ⟨hα1, hF1⟩, _⟩ := hF_bij x0 y1 hy1_gt (lt_trans hy1_lt hy0_strip.2)
    obtain ⟨α2, ⟨hα2, hF2⟩, _⟩ := hF_bij x0 y2 (lt_trans hy0_strip.1 hy2_gt) hy2_lt
    have hα1_lt : α1 < α0 := by
      by_contra hge; push Not at hge
      rcases eq_or_lt_of_le hge with rfl | hgt
      · linarith
      · linarith [hF_mono_α x0 hα0 hα1 hgt]
    have hα0_lt : α0 < α2 := by
      by_contra hge; push Not at hge
      rcases eq_or_lt_of_le hge with rfl | hgt
      · linarith
      · linarith [hF_mono_α x0 hα2 hα0 hgt]
    obtain ⟨δ1, hδ1, hC1⟩ := Metric.continuousAt_iff.mp (hF_cont_x α1 hα1).continuousAt (ε / 2) (half_pos hε)
    obtain ⟨δ2, hδ2, hC2⟩ := Metric.continuousAt_iff.mp (hF_cont_x α2 hα2).continuousAt (ε / 2) (half_pos hε)
    set δ := min (min (α0 - α1) (α2 - α0)) (min δ1 δ2)
    have hδ_pos : 0 < δ := lt_min (lt_min (by linarith) (by linarith)) (lt_min hδ1 hδ2)
    refine ⟨δ, hδ_pos, fun ⟨α, x⟩ ⟨hα, _⟩ hdist => ?_⟩
    rw [Prod.dist_eq, max_lt_iff, Real.dist_eq, Real.dist_eq, abs_lt, abs_lt] at hdist
    have hδ_1 : δ ≤ α0 - α1 := (min_le_left _ _).trans (min_le_left _ _)
    have hδ_2 : δ ≤ α2 - α0 := (min_le_left _ _).trans (min_le_right _ _)
    have hδ_3 : δ ≤ δ1 := (min_le_right _ _).trans (min_le_left _ _)
    have hδ_4 : δ ≤ δ2 := (min_le_right _ _).trans (min_le_right _ _)
    have hα1_lt_α : α1 < α := by linarith [hdist.1.1]
    have hα_lt_α2 : α < α2 := by linarith [hdist.1.2]
    have hF1_lt : F α1 x < F α x := hF_mono_α x hα1 hα hα1_lt_α
    have hF_lt2 : F α x < F α2 x := hF_mono_α x hα hα2 hα_lt_α2
    have h1 := hC1 (show dist x x0 < δ1 by rw [Real.dist_eq, abs_lt]; exact ⟨by linarith [hdist.2.1], by linarith [hdist.2.2]⟩)
    have h2 := hC2 (show dist x x0 < δ2 by rw [Real.dist_eq, abs_lt]; exact ⟨by linarith [hdist.2.1], by linarith [hdist.2.2]⟩)
    rw [Real.dist_eq, hF1, abs_lt] at h1
    rw [Real.dist_eq, hF2, abs_lt] at h2
    rw [Real.dist_eq, abs_lt]
    exact ⟨by linarith [le_max_right ((x0 + y0) / 2) (y0 - ε / 2)],
           by linarith [min_le_right ((y0 + (x0 + 1)) / 2) (y0 + ε / 2)]⟩
  exact ⟨F, hF_cont_x, hF_mono_x, hF_per, hF_strip, hF_zero, hF_x2, hF_x0, hF_mono_α, hF_bij, hF_cont⟩

end PC001597.Birkhoff


end BirkhoffSection

section GeoIneqSection
open Set Filter MeasureTheory
open scoped Real Topology

namespace PC001597.GeoIneq

def mkPlane (x y : ℝ) : Plane := (WithLp.equiv 2 (Fin 2 → ℝ)).symm ![x, y]
def omega0 (u v : Plane) : ℝ := u 0 * v 1 - u 1 * v 0
def Jrot (u : Plane) : Plane := mkPlane (-u 1) (u 0)

noncomputable def w0 (g : ℝ → Plane) (s : ℝ) : ℝ := omega0 (g s) (deriv g s)
noncomputable def k0 (g : ℝ → Plane) (s : ℝ) : ℝ := omega0 (deriv g s) (deriv (deriv g) s)
noncomputable def pvec (g : ℝ → Plane) (s : ℝ) : Plane := (-1 / w0 g s) • Jrot (deriv g s)
noncomputable def cCoeff (g : ℝ → Plane) (s : ℝ) : ℝ := k0 g s / (w0 g s) ^ 3

noncomputable def L12 (g : ℝ → Plane) (N σ : Plane → ℝ) (s t : ℝ) : ℝ :=
  -(cCoeff g (σ (g t - g s)) / N (g t - g s)) *
    omega0 (g (σ (g t - g s))) (deriv g s) *
    omega0 (g (σ (g t - g s))) (deriv g t)

noncomputable def L11 (g : ℝ → Plane) (N σ : Plane → ℝ) (s t : ℝ) : ℝ :=
  (cCoeff g (σ (g t - g s)) / N (g t - g s)) *
    (omega0 (g (σ (g t - g s))) (deriv g s)) ^ 2 -
    inner ℝ (pvec g (σ (g t - g s))) (deriv (deriv g) s)

noncomputable def L22 (g : ℝ → Plane) (N σ : Plane → ℝ) (s t : ℝ) : ℝ :=
  (cCoeff g (σ (g t - g s)) / N (g t - g s)) *
    (omega0 (g (σ (g t - g s))) (deriv g t)) ^ 2 +
    inner ℝ (pvec g (σ (g t - g s))) (deriv (deriv g) t)

/-! ### Part 1: Basic 2D Plane & Symplectic Algebra -/

@[simp] lemma mkPlane_zero (x y : ℝ) : mkPlane x y 0 = x := rfl
@[simp] lemma mkPlane_one (x y : ℝ) : mkPlane x y 1 = y := rfl
@[simp] lemma Jrot_zero (u : Plane) : Jrot u 0 = -u 1 := rfl
@[simp] lemma Jrot_one (u : Plane) : Jrot u 1 = u 0 := rfl

lemma plane_ext {u v : Plane} (h0 : u 0 = v 0) (h1 : u 1 = v 1) : u = v := by
  ext i; fin_cases i <;> assumption

lemma inner_plane (u v : Plane) : inner ℝ u v = u 0 * v 0 + u 1 * v 1 := by
  simp [EuclideanSpace.inner_eq_star_dotProduct, dotProduct, Fin.sum_univ_two]
  ring

lemma norm_sq_plane (u : Plane) : ‖u‖ ^ 2 = u 0 ^ 2 + u 1 ^ 2 := by
  rw [← real_inner_self_eq_norm_sq, inner_plane]; ring

lemma inner_Jrot (u v : Plane) : inner ℝ (Jrot u) v = omega0 u v := by
  rw [inner_plane, Jrot_zero, Jrot_one, omega0]; ring

lemma omega0_self (u : Plane) : omega0 u u = 0 := by
  simp [omega0]; ring

lemma omega0_antisymm (u v : Plane) : omega0 u v = -omega0 v u := by
  simp [omega0]; ring

lemma omega0_smul_left (c : ℝ) (u v : Plane) : omega0 (c • u) v = c * omega0 u v := by
  simp [omega0]; ring

lemma omega0_smul_right (c : ℝ) (u v : Plane) : omega0 u (c • v) = c * omega0 u v := by
  simp [omega0]; ring

lemma omega0_add_left (u₁ u₂ v : Plane) : omega0 (u₁ + u₂) v = omega0 u₁ v + omega0 u₂ v := by
  simp [omega0]; ring

lemma omega0_add_right (u v₁ v₂ : Plane) : omega0 u (v₁ + v₂) = omega0 u v₁ + omega0 u v₂ := by
  simp [omega0]; ring

lemma omega0_sub_right (u v₁ v₂ : Plane) : omega0 u (v₁ - v₂) = omega0 u v₁ - omega0 u v₂ := by
  simp [omega0]; ring

lemma norm_Jrot (u : Plane) : ‖Jrot u‖ = ‖u‖ := by
  have h : ‖Jrot u‖ ^ 2 = ‖u‖ ^ 2 := by rw [norm_sq_plane, norm_sq_plane]; simp; ring
  nlinarith [norm_nonneg (Jrot u), norm_nonneg u]

lemma Jrot_smul (c : ℝ) (u : Plane) : Jrot (c • u) = c • Jrot u := by
  apply plane_ext <;> simp [Jrot]

lemma Jrot_add (u v : Plane) : Jrot (u + v) = Jrot u + Jrot v := by
  apply plane_ext <;> simp [Jrot]; ring

lemma Jrot_sub (u v : Plane) : Jrot (u - v) = Jrot u - Jrot v := by
  apply plane_ext <;> simp [Jrot]; ring

lemma omega0_Jrot (u v : Plane) : omega0 (Jrot u) (Jrot v) = omega0 u v := by
  simp [omega0, Jrot]; ring

lemma cramer_2d (a b c : Plane) :
    omega0 a c • b - omega0 a b • c = omega0 b c • a := by
  apply plane_ext <;> simp [omega0] <;> ring

lemma inner_mul_sub_inner_mul (a b p q : Plane) :
    inner ℝ p a * inner ℝ q b - inner ℝ q a * inner ℝ p b = omega0 a b * omega0 p q := by
  simp only [inner_plane, omega0]; ring

lemma inner_pvec_self (g : ℝ → Plane) (s : ℝ) (hw : w0 g s ≠ 0) :
    inner ℝ (pvec g s) (g s) = 1 := by
  rw [pvec, real_inner_smul_left, inner_Jrot, omega0_antisymm]
  change (-1 / w0 g s) * -w0 g s = 1
  field_simp [hw]

lemma inner_pvec_deriv (g : ℝ → Plane) (s : ℝ) :
    inner ℝ (pvec g s) (deriv g s) = 0 := by
  rw [pvec, real_inner_smul_left, inner_Jrot, omega0_self, mul_zero]

lemma periodic_deriv {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
    {f : ℝ → E} {T : ℝ} (hPer : Function.Periodic f T) :
    Function.Periodic (deriv f) T := by
  intro x
  have heq : (fun t => f (t + T)) = f := funext hPer
  have h1 : deriv (fun t => f (t + T)) x = deriv f (x + T) := deriv_comp_add_const f T x
  rw [heq] at h1
  exact h1.symm

lemma continuous_periodic_lift {E : Type*} [TopologicalSpace E] {f : ℝ → E} {T : ℝ}
    (hPer : Function.Periodic f T) (hf : Continuous f) : Continuous hPer.lift :=
  continuous_coinduced_dom.mpr hf

/-! ### Coordinate derivatives for `ℝ → Plane` -/

lemma hasDerivAt_coord {f : ℝ → Plane} {f' : Plane} {s : ℝ}
    (hf : HasDerivAt f f' s) (i : Fin 2) :
    HasDerivAt (fun t => f t i) (f' i) s := by
  let proj : Plane →L[ℝ] ℝ := EuclideanSpace.proj i
  exact proj.hasFDerivAt.comp_hasDerivAt s hf

lemma hasDerivAt_omega0 {u v : ℝ → Plane} {u' v' : Plane} {s : ℝ}
    (hu : HasDerivAt u u' s) (hv : HasDerivAt v v' s) :
    HasDerivAt (fun t => omega0 (u t) (v t)) (omega0 u' (v s) + omega0 (u s) v') s := by
  have hu0 := hasDerivAt_coord hu 0
  have hu1 := hasDerivAt_coord hu 1
  have hv0 := hasDerivAt_coord hv 0
  have hv1 := hasDerivAt_coord hv 1
  have h := (hu0.mul hv1).sub (hu1.mul hv0)
  refine h.congr_deriv ?_
  simp only [omega0]; ring

lemma hasDerivAt_Jrot {u : ℝ → Plane} {u' : Plane} {s : ℝ} (hu : HasDerivAt u u' s) :
    HasDerivAt (fun t => Jrot (u t)) (Jrot u') s := by
  let JCLM : Plane →L[ℝ] Plane :=
    LinearMap.toContinuousLinearMap
      { toFun := Jrot
        map_add' := Jrot_add
        map_smul' := fun c x => by simp [Jrot_smul] }
  exact JCLM.hasFDerivAt.comp_hasDerivAt s hu

lemma contDiff_deriv_of_contDiff_two {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
    {f : ℝ → E} (hf : ContDiff ℝ 2 f) : ContDiff ℝ 1 (deriv f) :=
  ((contDiff_succ_iff_deriv (n := 1)).mp hf).2.2

lemma continuous_deriv_of_contDiff_one {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
    {f : ℝ → E} (hf : ContDiff ℝ 1 f) : Continuous (deriv f) :=
  ((contDiff_succ_iff_deriv (n := 0)).mp hf).2.2.continuous

lemma hasDerivAt_pvec {g : ℝ → Plane} (hC2 : ContDiff ℝ 2 g) (hW0 : ∀ s, 0 < w0 g s) (s : ℝ) :
    HasDerivAt (pvec g) ((k0 g s / (w0 g s) ^ 2) • Jrot (g s)) s := by
  have hg1 : Differentiable ℝ g := hC2.differentiable (by norm_num)
  have hg2 : Differentiable ℝ (deriv g) := (contDiff_deriv_of_contDiff_two hC2).differentiable one_ne_zero
  have hdg : HasDerivAt g (deriv g s) s := (hg1 s).hasDerivAt
  have hddg : HasDerivAt (deriv g) (deriv (deriv g) s) s := (hg2 s).hasDerivAt
  have hdw0 : HasDerivAt (w0 g) (omega0 (g s) (deriv (deriv g) s)) s := by
    have h := hasDerivAt_omega0 hdg hddg
    rw [omega0_self, zero_add] at h
    exact h
  have hwne : w0 g s ≠ 0 := (hW0 s).ne'
  have hd_inv : HasDerivAt (fun t => -1 / w0 g t)
      (omega0 (g s) (deriv (deriv g) s) / (w0 g s) ^ 2) s := by
    have h1 := (hasDerivAt_const s (-1 : ℝ)).div hdw0 hwne
    convert h1 using 1; ring
  have hd_J : HasDerivAt (fun t => Jrot (deriv g t)) (Jrot (deriv (deriv g) s)) s :=
    hasDerivAt_Jrot hddg
  have hsmul := hd_inv.smul hd_J
  have hEq : (-1 / w0 g s) • Jrot (deriv (deriv g) s) +
      (omega0 (g s) (deriv (deriv g) s) / (w0 g s) ^ 2) • Jrot (deriv g s) =
      (k0 g s / (w0 g s) ^ 2) • Jrot (g s) := by
    have hcr := cramer_2d (g s) (deriv g s) (deriv (deriv g) s)
    have hJcr : omega0 (g s) (deriv (deriv g) s) • Jrot (deriv g s) -
        w0 g s • Jrot (deriv (deriv g) s) = k0 g s • Jrot (g s) := by
      calc omega0 (g s) (deriv (deriv g) s) • Jrot (deriv g s) - w0 g s • Jrot (deriv (deriv g) s)
          = Jrot (omega0 (g s) (deriv (deriv g) s) • deriv g s -
              omega0 (g s) (deriv g s) • deriv (deriv g) s) := by
            rw [Jrot_sub, Jrot_smul, Jrot_smul]; rfl
        _ = Jrot (omega0 (deriv g s) (deriv (deriv g) s) • g s) := by rw [hcr]
        _ = k0 g s • Jrot (g s) := by rw [Jrot_smul]; rfl
    apply plane_ext
    · have h0 := congrArg (fun v : Plane => v 0) hJcr
      simp only [PiLp.add_apply, PiLp.sub_apply, PiLp.smul_apply, smul_eq_mul] at h0 ⊢
      field_simp [hwne]
      linarith
    · have h1 := congrArg (fun v : Plane => v 1) hJcr
      simp only [PiLp.add_apply, PiLp.sub_apply, PiLp.smul_apply, smul_eq_mul] at h1 ⊢
      field_simp [hwne]
      linarith
  rw [← hEq]
  exact hsmul

lemma norm_deriv_pvec {g : ℝ → Plane} (hC2 : ContDiff ℝ 2 g) (hW0 : ∀ s, 0 < w0 g s)
    (hK0 : ∀ s, 0 ≤ k0 g s) (s : ℝ) :
    ‖deriv (pvec g) s‖ = (k0 g s / (w0 g s) ^ 2) * ‖g s‖ := by
  rw [(hasDerivAt_pvec hC2 hW0 s).deriv, norm_smul, norm_Jrot,
    Real.norm_of_nonneg (div_nonneg (hK0 s) (sq_nonneg _))]

lemma omega0_pvec_deriv {g : ℝ → Plane} (hC2 : ContDiff ℝ 2 g) (hW0 : ∀ s, 0 < w0 g s) (s : ℝ) :
    omega0 (pvec g s) (deriv (pvec g) s) = k0 g s / (w0 g s) ^ 2 := by
  rw [(hasDerivAt_pvec hC2 hW0 s).deriv, pvec, omega0_smul_left, omega0_smul_right,
    omega0_Jrot, omega0_antisymm]
  have hwne : w0 g s ≠ 0 := (hW0 s).ne'
  change (-1 / w0 g s) * ((k0 g s / (w0 g s) ^ 2) * -w0 g s) = k0 g s / (w0 g s) ^ 2
  field_simp [hwne]

/-! ### Part 2: 1D Cauchy-Schwarz for `intervalIntegral` (with Equality Case!) -/

lemma intervalIntegral_mul_sq_le {f g : ℝ → ℝ} {a b : ℝ} (hab : a ≤ b)
    (hf : ContinuousOn f (Icc a b)) (hg : ContinuousOn g (Icc a b)) :
    (∫ x in a..b, f x * g x) ^ 2 ≤ (∫ x in a..b, f x ^ 2) * (∫ x in a..b, g x ^ 2) := by
  have hi_f2 : IntervalIntegrable (fun x => f x ^ 2) volume a b :=
    (hf.pow 2).intervalIntegrable_of_Icc hab
  have hi_g2 : IntervalIntegrable (fun x => g x ^ 2) volume a b :=
    (hg.pow 2).intervalIntegrable_of_Icc hab
  have hi_fg : IntervalIntegrable (fun x => f x * g x) volume a b :=
    (hf.mul hg).intervalIntegrable_of_Icc hab
  have hQ : ∀ t : ℝ, 0 ≤ (∫ x in a..b, f x ^ 2) - 2 * t * (∫ x in a..b, f x * g x) +
      t ^ 2 * (∫ x in a..b, g x ^ 2) := by
    intro t
    have hnn : 0 ≤ ∫ x in a..b, (f x - t * g x) ^ 2 :=
      intervalIntegral.integral_nonneg hab (fun x _ => sq_nonneg _)
    have hexp : ∫ x in a..b, (f x - t * g x) ^ 2 =
        (∫ x in a..b, f x ^ 2) - 2 * t * (∫ x in a..b, f x * g x) +
        t ^ 2 * (∫ x in a..b, g x ^ 2) := by
      have h1 : ∀ x, (f x - t * g x) ^ 2 = f x ^ 2 - (2 * t) * (f x * g x) + t ^ 2 * g x ^ 2 :=
        fun x => by ring
      simp_rw [h1]
      rw [intervalIntegral.integral_add (hi_f2.sub (hi_fg.const_mul (2 * t))) (hi_g2.const_mul (t ^ 2)),
        intervalIntegral.integral_sub hi_f2 (hi_fg.const_mul (2 * t)),
        intervalIntegral.integral_const_mul, intervalIntegral.integral_const_mul]
    linarith
  have hg2_nn : 0 ≤ ∫ x in a..b, g x ^ 2 :=
    intervalIntegral.integral_nonneg hab (fun x _ => sq_nonneg _)
  rcases eq_or_lt_of_le hg2_nn with h0 | hpos
  · have hfg0 : ∫ x in a..b, f x * g x = 0 := by
      by_contra hne
      set t := ((∫ x in a..b, f x ^ 2) + 1) / (2 * ∫ x in a..b, f x * g x)
      have h := hQ t
      rw [← h0, mul_zero, add_zero] at h
      have hmul : 2 * t * (∫ x in a..b, f x * g x) = (∫ x in a..b, f x ^ 2) + 1 := by
        dsimp [t]; field_simp [hne]
      linarith
    rw [hfg0, ← h0]; norm_num
  · have h := hQ ((∫ x in a..b, f x * g x) / (∫ x in a..b, g x ^ 2))
    have hne := hpos.ne'
    have hmul : (∫ x in a..b, g x ^ 2) *
        ((∫ x in a..b, f x ^ 2) - 2 * ((∫ x in a..b, f x * g x) / (∫ x in a..b, g x ^ 2)) *
          (∫ x in a..b, f x * g x) +
        ((∫ x in a..b, f x * g x) / (∫ x in a..b, g x ^ 2)) ^ 2 * (∫ x in a..b, g x ^ 2)) =
        (∫ x in a..b, f x ^ 2) * (∫ x in a..b, g x ^ 2) - (∫ x in a..b, f x * g x) ^ 2 := by
      field_simp [hne]; ring
    nlinarith

lemma eq_const_mul_of_intervalIntegral_cs_eq {f g : ℝ → ℝ} {a b : ℝ} (hab : a < b)
    (hf : ContinuousOn f (Icc a b)) (hg : ContinuousOn g (Icc a b))
    (hg_pos : 0 < ∫ x in a..b, g x ^ 2)
    (heq : (∫ x in a..b, f x * g x) ^ 2 = (∫ x in a..b, f x ^ 2) * (∫ x in a..b, g x ^ 2)) :
    ∃ c : ℝ, ∀ x ∈ Icc a b, f x = c * g x := by
  set c := (∫ x in a..b, f x * g x) / (∫ x in a..b, g x ^ 2)
  refine ⟨c, ?_⟩
  have hi_f2 : IntervalIntegrable (fun x => f x ^ 2) volume a b :=
    (hf.pow 2).intervalIntegrable_of_Icc hab.le
  have hi_g2 : IntervalIntegrable (fun x => g x ^ 2) volume a b :=
    (hg.pow 2).intervalIntegrable_of_Icc hab.le
  have hi_fg : IntervalIntegrable (fun x => f x * g x) volume a b :=
    (hf.mul hg).intervalIntegrable_of_Icc hab.le
  have hint_zero : ∫ x in a..b, (f x - c * g x) ^ 2 = 0 := by
    have h1 : ∀ x, (f x - c * g x) ^ 2 = f x ^ 2 - (2 * c) * (f x * g x) + c ^ 2 * g x ^ 2 :=
      fun x => by ring
    simp_rw [h1]
    rw [intervalIntegral.integral_add (hi_f2.sub (hi_fg.const_mul (2 * c))) (hi_g2.const_mul (c ^ 2)),
      intervalIntegral.integral_sub hi_f2 (hi_fg.const_mul (2 * c)),
      intervalIntegral.integral_const_mul, intervalIntegral.integral_const_mul]
    have hne := hg_pos.ne'
    dsimp [c]; field_simp [hne]; linarith
  have hcont_sq : ContinuousOn (fun x => (f x - c * g x) ^ 2) (Icc a b) :=
    (hf.sub (continuousOn_const.mul hg)).pow 2
  have hzero : ∀ x ∈ Icc a b, (f x - c * g x) ^ 2 = 0 := by
    intro x hx
    by_contra hne
    have hpos : 0 < (f x - c * g x) ^ 2 := lt_of_le_of_ne (sq_nonneg _) (Ne.symm hne)
    have hcontAt : ContinuousWithinAt (fun y => (f y - c * g y) ^ 2) (Icc a b) x := hcont_sq x hx
    rw [Metric.continuousWithinAt_iff] at hcontAt
    obtain ⟨δ, hδ, hδ_map⟩ := hcontAt ((f x - c * g x) ^ 2 / 2) (half_pos hpos)
    set lo := max a (x - δ / 2)
    set hi := min b (x + δ / 2)
    have hlohi : lo < hi := by
      simp only [lo, hi, lt_min_iff, max_lt_iff]
      refine ⟨⟨hab, by linarith [hx.2]⟩, ⟨by linarith [hx.1], by linarith⟩⟩
    have hsub : Icc lo hi ⊆ Icc a b := Icc_subset_Icc (le_max_left _ _) (min_le_left _ _)
    have hge_on : ∀ y ∈ Icc lo hi, (f x - c * g x) ^ 2 / 2 ≤ (f y - c * g y) ^ 2 := fun y hy => by
      have hd : dist y x < δ := by
        rw [Real.dist_eq, abs_lt]
        constructor
        · linarith [le_max_right a (x - δ / 2), hy.1]
        · linarith [min_le_right b (x + δ / 2), hy.2]
      have hc := hδ_map (hsub hy) hd
      rw [Real.dist_eq, abs_lt] at hc; linarith
    have hint_sub : (f x - c * g x) ^ 2 / 2 * (hi - lo) ≤ ∫ y in lo..hi, (f y - c * g y) ^ 2 := by
      have h1 := intervalIntegral.integral_mono_on hlohi.le
        (continuousOn_const.intervalIntegrable_of_Icc (μ := volume) hlohi.le)
        ((hcont_sq.mono hsub).intervalIntegrable_of_Icc hlohi.le) hge_on
      rw [intervalIntegral.integral_const, smul_eq_mul] at h1
      linarith
    have hint_le_all : ∫ y in lo..hi, (f y - c * g y) ^ 2 ≤ ∫ y in a..b, (f y - c * g y) ^ 2 := by
      rw [intervalIntegral.integral_of_le hlohi.le, intervalIntegral.integral_of_le hab.le]
      exact setIntegral_mono_set (hcont_sq.integrableOn_Icc.mono_set Ioc_subset_Icc_self)
        (Eventually.of_forall fun y => sq_nonneg _)
        (Eventually.of_forall (Ioc_subset_Ioc (le_max_left _ _) (min_le_left _ _)))
    have hpos_prod : 0 < (f x - c * g x) ^ 2 / 2 * (hi - lo) :=
      mul_pos (half_pos hpos) (sub_pos.mpr hlohi)
    linarith
  intro x hx
  have h := sq_eq_zero_iff.mp (hzero x hx)
  linarith

/-! ### Part 3: Angle Lifting and Total Winding = 2π for C¹ Unit Vector Curves -/

lemma unit_curve_angle_lift {u : ℝ → Plane} (hC1 : ContDiff ℝ 1 u)
    (hunit : ∀ s, ‖u s‖ = 1) :
    ∃ θ : ℝ → ℝ,
      (∀ s, HasDerivAt θ (omega0 (u s) (deriv u s)) s) ∧
      (∀ s, u s = mkPlane (Real.cos (θ s)) (Real.sin (θ s))) := by
  have hu_diff : Differentiable ℝ u := hC1.differentiable one_ne_zero
  have hu'_cont : Continuous (deriv u) := continuous_deriv_of_contDiff_one hC1
  have hω_cont : Continuous (fun t => omega0 (u t) (deriv u t)) := by
    have h0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp hu_diff.continuous
    have h1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp hu_diff.continuous
    have hd0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp hu'_cont
    have hd1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp hu'_cont
    exact (h0.mul hd1).sub (h1.mul hd0)
  set z0 : ℂ := ⟨u 0 0, u 0 1⟩
  have hz0_norm : ‖z0‖ = 1 := by
    have hsq : ‖z0‖ ^ 2 = 1 := by
      rw [Complex.sq_norm, Complex.normSq_apply]
      have h1 := norm_sq_plane (u 0)
      rw [hunit 0] at h1
      dsimp [z0]; linarith
    nlinarith [norm_nonneg z0]
  set θ₀ := Complex.arg z0
  have hu0_eq : u 0 = mkPlane (Real.cos θ₀) (Real.sin θ₀) := by
    have hc := Complex.cos_arg (show z0 ≠ 0 by intro h; rw [h, norm_zero] at hz0_norm; norm_num at hz0_norm)
    have hs := Complex.sin_arg z0
    rw [hz0_norm, div_one] at hc hs
    apply plane_ext <;> simp [mkPlane, θ₀, hc, hs, z0]
  let θ : ℝ → ℝ := fun s => θ₀ + ∫ t in (0:ℝ)..s, omega0 (u t) (deriv u t)
  have hθ_deriv : ∀ s, HasDerivAt θ (omega0 (u s) (deriv u s)) s := fun s => by
    have h1 := intervalIntegral.integral_hasDerivAt_right
      (hω_cont.intervalIntegrable 0 s)
      (hω_cont.stronglyMeasurableAtFilter volume (𝓝 s)) hω_cont.continuousAt
    have h2 := (hasDerivAt_const s θ₀).add h1
    rw [zero_add] at h2
    exact h2
  refine ⟨θ, hθ_deriv, ?_⟩
  let v : ℝ → Plane := fun s => mkPlane (Real.cos (θ s)) (Real.sin (θ s))
  have hv_deriv : ∀ s, HasDerivAt v (omega0 (u s) (deriv u s) • Jrot (v s)) s := by
    intro s
    have hcos : HasDerivAt (fun t => Real.cos (θ t)) (-Real.sin (θ s) * omega0 (u s) (deriv u s)) s :=
      (Real.hasDerivAt_cos (θ s)).comp s (hθ_deriv s)
    have hsin : HasDerivAt (fun t => Real.sin (θ t)) (Real.cos (θ s) * omega0 (u s) (deriv u s)) s :=
      (Real.hasDerivAt_sin (θ s)).comp s (hθ_deriv s)
    have hfn : v = fun t => Real.cos (θ t) • mkPlane 1 0 + Real.sin (θ t) • mkPlane 0 1 := by
      funext t; apply plane_ext <;> simp [v, mkPlane]
    rw [hfn]
    convert (hcos.smul_const (mkPlane 1 0)).add (hsin.smul_const (mkPlane 0 1)) using 1
    apply plane_ext <;> simp [Jrot, mkPlane] <;> ring
  have hu_deriv_eq : ∀ s, deriv u s = omega0 (u s) (deriv u s) • Jrot (u s) := by
    intro s
    have hnsq : ∀ t, u t 0 ^ 2 + u t 1 ^ 2 = 1 := fun t => by
      rw [← norm_sq_plane, hunit t]; norm_num
    have hd := (hasDerivAt_coord (hu_diff s).hasDerivAt 0).pow 2 |>.add
      ((hasDerivAt_coord (hu_diff s).hasDerivAt 1).pow 2)
    have hd0 : HasDerivAt (fun t => u t 0 ^ 2 + u t 1 ^ 2) 0 s := by
      simp_rw [hnsq]; exact hasDerivAt_const s (1 : ℝ)
    have horth : u s 0 * deriv u s 0 + u s 1 * deriv u s 1 = 0 := by
      have := hd.unique hd0; norm_num at this; linarith
    have hun := hnsq s
    apply plane_ext
    · simp only [PiLp.smul_apply, smul_eq_mul, Jrot_zero, omega0]
      have halg : (u s 0 * deriv u s 1 - u s 1 * deriv u s 0) * -(u s 1) =
          (u s 0 ^ 2 + u s 1 ^ 2) * deriv u s 0 - u s 0 * (u s 0 * deriv u s 0 + u s 1 * deriv u s 1) := by ring
      rw [halg, hun, horth]; ring
    · simp only [PiLp.smul_apply, smul_eq_mul, Jrot_one, omega0]
      have halg : (u s 0 * deriv u s 1 - u s 1 * deriv u s 0) * u s 0 =
          (u s 0 ^ 2 + u s 1 ^ 2) * deriv u s 1 - u s 1 * (u s 0 * deriv u s 0 + u s 1 * deriv u s 1) := by ring
      rw [halg, hun, horth]; ring
  have hdiff_zero : ∀ s, HasDerivAt (fun t => (u t 0 - v t 0) ^ 2 + (u t 1 - v t 1) ^ 2) 0 s := by
    intro s
    have hd_sub : HasDerivAt (fun t => u t - v t)
        (omega0 (u s) (deriv u s) • Jrot (u s - v s)) s := by
      have hEq : deriv u s - omega0 (u s) (deriv u s) • Jrot (v s) =
          omega0 (u s) (deriv u s) • Jrot (u s - v s) := by
        rw [Jrot_sub, smul_sub, ← hu_deriv_eq s]
      rw [← hEq]
      exact (hu_diff s).hasDerivAt.sub (hv_deriv s)
    have h0 := hasDerivAt_coord hd_sub 0
    have h1 := hasDerivAt_coord hd_sub 1
    have hsq := (h0.pow 2).add (h1.pow 2)
    have h0eq : (↑(2 : ℕ) * (u s - v s) 0 ^ (2 - 1) * (omega0 (u s) (deriv u s) • Jrot (u s - v s)) 0 +
        ↑(2 : ℕ) * (u s - v s) 1 ^ (2 - 1) * (omega0 (u s) (deriv u s) • Jrot (u s - v s)) 1) = 0 := by
      norm_num; ring
    rw [← h0eq]
    exact hsq
  intro s
  have hconst : (u s 0 - v s 0) ^ 2 + (u s 1 - v s 1) ^ 2 =
      (u 0 0 - v 0 0) ^ 2 + (u 0 1 - v 0 1) ^ 2 :=
    is_const_of_deriv_eq_zero (fun t => (hdiff_zero t).differentiableAt)
      (fun t => (hdiff_zero t).deriv) s 0
  have hv0 : v 0 = u 0 := by simp [v, θ, hu0_eq]
  rw [hv0] at hconst
  simp only [sub_self, ne_eq, OfNat.ofNat_ne_zero, not_false_eq_true, zero_pow, add_zero] at hconst
  have h0 : u s 0 = v s 0 := by nlinarith [sq_nonneg (u s 0 - v s 0), sq_nonneg (u s 1 - v s 1)]
  have h1 : u s 1 = v s 1 := by nlinarith [sq_nonneg (u s 0 - v s 0), sq_nonneg (u s 1 - v s 1)]
  exact plane_ext h0 h1

lemma polar_angle_integral_eq_two_pi {g : ℝ → Plane}
    (hPer : Function.Periodic g 1) (hC2 : ContDiff ℝ 2 g)
    (hW0 : ∀ s, 0 < w0 g s)
    (hStrict : ∀ s t, s < t → t < s + 1 → inner ℝ (pvec g s) (g t) < 1) :
    ∫ s in (0:ℝ)..1, w0 g s / ‖g s‖ ^ 2 = 2 * π := by
  have hg_ne : ∀ s, g s ≠ 0 := fun s h0 => by
    have := hW0 s; rw [w0, h0, omega0] at this; simp at this
  let u : ℝ → Plane := fun s => (1 / ‖g s‖) • g s
  have hC1_g : ContDiff ℝ 1 g := hC2.of_le (by norm_num)
  have hC1_u : ContDiff ℝ 1 u :=
    (contDiff_const.div (hC1_g.norm ℝ hg_ne) (fun s => norm_ne_zero_iff.mpr (hg_ne s))).smul hC1_g
  have hunit : ∀ s, ‖u s‖ = 1 := fun s => by
    simp [u, norm_smul, inv_mul_cancel₀ (norm_ne_zero_iff.mpr (hg_ne s))]
  have hω_eq : ∀ s, omega0 (u s) (deriv u s) = w0 g s / ‖g s‖ ^ 2 := by
    intro s
    have hdn : DifferentiableAt ℝ (fun t => 1 / ‖g t‖) s :=
      (differentiableAt_const (1 : ℝ)).div ((hC1_g.norm ℝ hg_ne).differentiable one_ne_zero s)
        (norm_ne_zero_iff.mpr (hg_ne s))
    have hdg : HasDerivAt g (deriv g s) s := (hC1_g.differentiable one_ne_zero s).hasDerivAt
    have hdu : HasDerivAt u ((1 / ‖g s‖) • deriv g s + deriv (fun t => 1 / ‖g t‖) s • g s) s :=
      hdn.hasDerivAt.smul hdg
    rw [hdu.deriv]
    simp only [u, omega0_smul_left, omega0_add_right, omega0_smul_right, omega0_self, mul_zero,
      add_zero, w0]
    ring
  obtain ⟨θ, hθ_deriv, hθ_eq⟩ := unit_curve_angle_lift hC1_u hunit
  have hθ_strict : StrictMono θ := by
    apply strictMono_of_deriv_pos
    intro s; rw [(hθ_deriv s).deriv, hω_eq s]
    exact div_pos (hW0 s) (sq_pos_of_pos (norm_pos_iff.mpr (hg_ne s)))
  have hθ_int : ∫ s in (0:ℝ)..1, w0 g s / ‖g s‖ ^ 2 = θ 1 - θ 0 := by
    have hcont : Continuous (fun s => w0 g s / ‖g s‖ ^ 2) := by
      have hg'c : Continuous (deriv g) := (contDiff_deriv_of_contDiff_two hC2).continuous
      have h0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp hC1_g.continuous
      have h1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp hC1_g.continuous
      have hd0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp hg'c
      have hd1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp hg'c
      exact ((h0.mul hd1).sub (h1.mul hd0)).div (hC1_g.continuous.norm.pow 2)
        (fun s => pow_ne_zero 2 (norm_ne_zero_iff.mpr (hg_ne s)))
    exact intervalIntegral.integral_eq_sub_of_hasDerivAt
      (fun s _ => by rw [← hω_eq s]; exact hθ_deriv s) (hcont.intervalIntegrable 0 1)
  have hu10 : u 1 = u 0 := by
    have h1 : g 1 = g 0 := by simpa using hPer 0
    simp [u, h1]
  have hcs : Real.cos (θ 1) = Real.cos (θ 0) ∧ Real.sin (θ 1) = Real.sin (θ 0) := by
    have h1 := hθ_eq 1; have h0 := hθ_eq 0; rw [hu10, h0] at h1
    exact ⟨congrArg (fun v : Plane => v 0) h1 |>.symm, congrArg (fun v : Plane => v 1) h1 |>.symm⟩
  have hcexp : Complex.exp ((θ 1 - θ 0 : ℝ) * Complex.I) = 1 := by
    rw [Complex.exp_mul_I, ← Complex.ofReal_cos, ← Complex.ofReal_sin]
    have hcos_sub : Real.cos (θ 1 - θ 0) = 1 := by
      rw [Real.cos_sub, hcs.1, hcs.2, ← sq, ← sq, Real.cos_sq_add_sin_sq]
    have hsin_sub : Real.sin (θ 1 - θ 0) = 0 := by
      rw [Real.sin_sub, hcs.1, hcs.2]; ring
    rw [hcos_sub, hsin_sub]; simp
  rw [Complex.exp_eq_one_iff] at hcexp
  obtain ⟨m, hm⟩ := hcexp
  have hm_real : θ 1 - θ 0 = (m : ℝ) * (2 * π) := by
    have := congrArg Complex.im hm
    simp at this; linarith
  have hm_pos : 1 ≤ m := by
    have hlt : θ 0 < θ 1 := hθ_strict (by norm_num : (0:ℝ) < 1)
    have : (0 : ℝ) < (m : ℝ) * (2 * π) := by linarith
    have hm0 : (0 : ℝ) < (m : ℝ) := by nlinarith [Real.pi_pos]
    exact Int.lt_iff_add_one_le.mp (Int.cast_pos.mp hm0)
  have hm_le : m ≤ 1 := by
    by_contra hgt; push Not at hgt
    have h2 : (2 : ℝ) ≤ (m : ℝ) := by exact_mod_cast hgt
    have hbtwn : θ 0 + 2 * π ∈ Icc (θ 0) (θ 1) := ⟨by linarith [Real.pi_pos], by nlinarith [Real.pi_pos]⟩
    have hθ_cont : Continuous θ := continuous_iff_continuousAt.mpr fun s => (hθ_deriv s).continuousAt
    obtain ⟨s, hs, hθs⟩ := intermediate_value_Icc (by norm_num : (0:ℝ) ≤ 1) hθ_cont.continuousOn hbtwn
    have hs0 : 0 < s := by
      rcases eq_or_lt_of_le hs.1 with rfl | hlt
      · linarith [Real.pi_pos]
      · exact hlt
    have hs1 : s < 1 := by
      rcases eq_or_lt_of_le hs.2 with rfl | hlt
      · nlinarith [Real.pi_pos]
      · exact hlt
    have hus : u s = u 0 := by
      rw [hθ_eq s, hθ_eq 0, hθs, Real.cos_add_two_pi, Real.sin_add_two_pi]
    have hgs_eq : g s = (‖g s‖ / ‖g 0‖) • g 0 := by
      have h1 : (1 / ‖g s‖) • g s = (1 / ‖g 0‖) • g 0 := hus
      have h2 := congrArg (‖g s‖ • ·) h1
      simp only [smul_smul, mul_one_div_cancel (norm_ne_zero_iff.mpr (hg_ne s)), one_smul] at h2
      refine h2.trans ?_; congr 1; ring
    have hlt1 := hStrict 0 s hs0 (by linarith)
    have hlt2 := hStrict s 1 hs1 (by linarith)
    have hg1 : g 1 = g 0 := by simpa using hPer 0
    rw [hg1] at hlt2
    rw [hgs_eq, real_inner_smul_right, inner_pvec_self g 0 (hW0 0).ne', mul_one] at hlt1
    have h1_eq : inner ℝ (pvec g s) (g s) = 1 := inner_pvec_self g s (hW0 s).ne'
    rw [hgs_eq, real_inner_smul_right] at h1_eq
    have hpos_r : 0 < ‖g s‖ / ‖g 0‖ := div_pos (norm_pos_iff.mpr (hg_ne s)) (norm_pos_iff.mpr (hg_ne 0))
    nlinarith
  have hm1 : m = 1 := le_antisymm hm_le hm_pos
  rw [hθ_int, hm_real, hm1]; simp

lemma turning_angle_integral_eq_two_pi {g : ℝ → Plane} {L : ℝ} (hL : 0 < L)
    (hPer : Function.Periodic g 1) (hC2 : ContDiff ℝ 2 g)
    (hSpeed : ∀ s, ‖deriv g s‖ = L)
    (hW0 : ∀ s, 0 < w0 g s) (hK0 : ∀ s, 0 ≤ k0 g s)
    (hStrict : ∀ s t, s < t → t < s + 1 → inner ℝ (pvec g s) (g t) < 1) :
    ∫ s in (0:ℝ)..1, k0 g s / L ^ 2 = 2 * π := by
  let u : ℝ → Plane := fun s => (1 / L) • deriv g s
  have hC1_g' : ContDiff ℝ 1 (deriv g) := contDiff_deriv_of_contDiff_two hC2
  have hC1_u : ContDiff ℝ 1 u := contDiff_const.smul (f := fun _ => (1 / L : ℝ)) hC1_g'
  have hunit : ∀ s, ‖u s‖ = 1 := fun s => by
    simp [u, norm_smul, abs_of_pos hL, hSpeed s, inv_mul_cancel₀ hL.ne']
  have hω_eq : ∀ s, omega0 (u s) (deriv u s) = k0 g s / L ^ 2 := by
    intro s
    have hdu : HasDerivAt u ((1 / L) • deriv (deriv g) s) s :=
      (hC1_g'.differentiable one_ne_zero s).hasDerivAt.const_smul (1 / L)
    rw [hdu.deriv]
    simp only [u, omega0_smul_left, omega0_smul_right, k0]; ring
  obtain ⟨θ, hθ_deriv, hθ_eq⟩ := unit_curve_angle_lift hC1_u hunit
  have hθ_mono : Monotone θ := by
    apply monotone_of_deriv_nonneg (fun s => (hθ_deriv s).differentiableAt)
    intro s; rw [(hθ_deriv s).deriv, hω_eq s]
    exact div_nonneg (hK0 s) (sq_nonneg L)
  have hθ_int : ∫ s in (0:ℝ)..1, k0 g s / L ^ 2 = θ 1 - θ 0 := by
    have hk_cont : Continuous (fun s => k0 g s / L ^ 2) := by
      have h0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp hC1_g'.continuous
      have h1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp hC1_g'.continuous
      have hd0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp (continuous_deriv_of_contDiff_one hC1_g')
      have hd1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp (continuous_deriv_of_contDiff_one hC1_g')
      exact ((h0.mul hd1).sub (h1.mul hd0)).div_const (L ^ 2)
    exact intervalIntegral.integral_eq_sub_of_hasDerivAt
      (fun s _ => by rw [← hω_eq s]; exact hθ_deriv s) (hk_cont.intervalIntegrable 0 1)
  have hper_g' : Function.Periodic (deriv g) 1 := periodic_deriv hPer
  have hu10 : u 1 = u 0 := by
    have h1 : deriv g 1 = deriv g 0 := by simpa using hper_g' 0
    simp [u, h1]
  have hcs : Real.cos (θ 1) = Real.cos (θ 0) ∧ Real.sin (θ 1) = Real.sin (θ 0) := by
    have h1 := hθ_eq 1; have h0 := hθ_eq 0; rw [hu10, h0] at h1
    exact ⟨congrArg (fun v : Plane => v 0) h1 |>.symm, congrArg (fun v : Plane => v 1) h1 |>.symm⟩
  have hcexp : Complex.exp ((θ 1 - θ 0 : ℝ) * Complex.I) = 1 := by
    rw [Complex.exp_mul_I, ← Complex.ofReal_cos, ← Complex.ofReal_sin]
    have hcos_sub : Real.cos (θ 1 - θ 0) = 1 := by
      rw [Real.cos_sub, hcs.1, hcs.2, ← sq, ← sq, Real.cos_sq_add_sin_sq]
    have hsin_sub : Real.sin (θ 1 - θ 0) = 0 := by
      rw [Real.sin_sub, hcs.1, hcs.2]; ring
    rw [hcos_sub, hsin_sub]; simp
  rw [Complex.exp_eq_one_iff] at hcexp
  obtain ⟨m, hm⟩ := hcexp
  have hm_real : θ 1 - θ 0 = (m : ℝ) * (2 * π) := by
    have := congrArg Complex.im hm
    simp at this; linarith
  have hm_pos : 1 ≤ m := by
    have hle01 : θ 0 ≤ θ 1 := hθ_mono (by norm_num : (0:ℝ) ≤ 1)
    have hm_nn : 0 ≤ m := by
      have : (0 : ℝ) ≤ (m : ℝ) * (2 * π) := by linarith
      have : (0 : ℝ) ≤ (m : ℝ) := by nlinarith [Real.pi_pos]
      exact_mod_cast this
    by_contra hlt; push Not at hlt
    have hm0 : m = 0 := by omega
    have hθ10 : θ 1 = θ 0 := by rw [hm0] at hm_real; simp at hm_real; linarith
    have hθ_const : ∀ s ∈ Icc (0:ℝ) 1, θ s = θ 0 := fun s hs =>
      le_antisymm (hθ10 ▸ hθ_mono hs.2) (hθ_mono hs.1)
    have hg'_const : ∀ s ∈ Icc (0:ℝ) 1, deriv g s = deriv g 0 := fun s hs => by
      have h1 := hθ_eq s; have h0 := hθ_eq 0; rw [hθ_const s hs] at h1
      have hu_eq : u s = u 0 := h1.trans h0.symm
      have h2 := congrArg (L • ·) hu_eq
      simpa [u, smul_smul, mul_inv_cancel₀ hL.ne'] using h2
    have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt
      (fun s _ => (hC2.differentiable (by norm_num) s).hasDerivAt)
      (hC1_g'.continuous.intervalIntegrable 0 1)
    have hg10 : g 1 - g 0 = 0 := by
      have h1 : g 1 = g 0 := by simpa using hPer 0
      rw [h1, sub_self]
    rw [hg10] at hftc
    have hint_const : ∫ s in (0:ℝ)..1, deriv g s = deriv g 0 := by
      have hcongr : ∫ s in (0:ℝ)..1, deriv g s = ∫ _ in (0:ℝ)..1, deriv g 0 :=
        intervalIntegral.integral_congr fun s hs => hg'_const s (by simpa using hs)
      rw [hcongr]; simp
    rw [hint_const] at hftc
    have := hSpeed 0; rw [hftc, norm_zero] at this; linarith
  have hm_le : m ≤ 1 := by
    by_contra hgt; push Not at hgt
    have h2 : (2 : ℝ) ≤ (m : ℝ) := by exact_mod_cast hgt
    have hbtwn : θ 0 + 2 * π ∈ Icc (θ 0) (θ 1) := ⟨by linarith [Real.pi_pos], by nlinarith [Real.pi_pos]⟩
    have hθ_cont : Continuous θ := continuous_iff_continuousAt.mpr fun s => (hθ_deriv s).continuousAt
    obtain ⟨s, hs, hθs⟩ := intermediate_value_Icc (by norm_num : (0:ℝ) ≤ 1) hθ_cont.continuousOn hbtwn
    have hs0 : 0 < s := by
      rcases eq_or_lt_of_le hs.1 with rfl | hlt
      · linarith [Real.pi_pos]
      · exact hlt
    have hs1 : s < 1 := by
      rcases eq_or_lt_of_le hs.2 with rfl | hlt
      · nlinarith [Real.pi_pos]
      · exact hlt
    have hus : u s = u 0 := by
      rw [hθ_eq s, hθ_eq 0, hθs, Real.cos_add_two_pi, Real.sin_add_two_pi]
    have hg'_eq : deriv g s = deriv g 0 := by
      have h2 := congrArg (L • ·) hus
      simpa [u, smul_smul, mul_inv_cancel₀ hL.ne'] using h2
    have hp_eq : pvec g s = (w0 g 0 / w0 g s) • pvec g 0 := by
      simp only [pvec, hg'_eq, smul_smul]
      congr 1; field_simp [(hW0 0).ne', (hW0 s).ne']
    have hlt1 := hStrict 0 s hs0 (by linarith)
    have hlt2 := hStrict s 1 hs1 (by linarith)
    have hg1 : g 1 = g 0 := by simpa using hPer 0
    rw [hg1, hp_eq, real_inner_smul_left, inner_pvec_self g 0 (hW0 0).ne', mul_one] at hlt2
    have h1_eq : inner ℝ (pvec g s) (g s) = 1 := inner_pvec_self g s (hW0 s).ne'
    rw [hp_eq, real_inner_smul_left] at h1_eq
    have hpos_r : 0 < w0 g 0 / w0 g s := div_pos (hW0 0) (hW0 s)
    nlinarith
  have hm1 : m = 1 := le_antisymm hm_le hm_pos
  rw [hθ_int, hm_real, hm1]; simp

/-! ### Part 4: 2D Isoperimetric Inequality via Mathlib's Fourier Series (`fourierBasis`) -/

private lemma fourierCoeff_deriv_periodic [Fact ((0 : ℝ) < 1)] {z : ℝ → ℂ}
    (hPer : Function.Periodic z 1) (hC1 : ContDiff ℝ 1 z) (n : ℤ) :
    fourierCoeff ((periodic_deriv hPer).lift) n = (2 * ↑π * Complex.I * n) * fourierCoeff (hPer.lift) n := by
  rw [fourierCoeff_eq_intervalIntegral _ n 0, fourierCoeff_eq_intervalIntegral _ n 0]
  simp only [one_div, inv_one, one_smul, zero_add]
  have hfn1 : ∀ x : ℝ, (fourier (-n)) (x : AddCircle (1 : ℝ)) • (periodic_deriv hPer).lift (x : AddCircle (1 : ℝ)) =
      Complex.exp (-(2 * ↑π * Complex.I * n) * x) * deriv z x := fun x => by
    rw [fourier_coe_apply, smul_eq_mul, Function.Periodic.lift_coe]
    congr 1; push_cast; ring
  have hfn2 : ∀ x : ℝ, (fourier (-n)) (x : AddCircle (1 : ℝ)) • hPer.lift (x : AddCircle (1 : ℝ)) =
      Complex.exp (-(2 * ↑π * Complex.I * n) * x) * z x := fun x => by
    rw [fourier_coe_apply, smul_eq_mul, Function.Periodic.lift_coe]
    congr 1; push_cast; ring
  simp_rw [hfn1, hfn2]
  have hu_deriv : ∀ x ∈ uIcc (0:ℝ) 1,
      HasDerivAt (fun t : ℝ => Complex.exp (-(2 * ↑π * Complex.I * n) * (t : ℂ)))
        (-(2 * ↑π * Complex.I * n) * Complex.exp (-(2 * ↑π * Complex.I * n) * (x : ℂ))) x := by
    intro x _
    have h1 : HasDerivAt (fun t : ℝ => -(2 * ↑π * Complex.I * (n : ℂ)) * (t : ℂ))
        (-(2 * ↑π * Complex.I * n)) x := by
      have := (Complex.ofRealCLM.hasDerivAt (x := x)).const_mul (-(2 * ↑π * Complex.I * (n : ℂ)))
      simpa using this
    have h2 := h1.cexp
    convert h2 using 1; ring
  have hz_deriv : ∀ x ∈ uIcc (0:ℝ) 1, HasDerivAt z (deriv z x) x :=
    fun x _ => (hC1.differentiable one_ne_zero x).hasDerivAt
  have hu'_int : IntervalIntegrable
      (fun x : ℝ => -(2 * ↑π * Complex.I * n) * Complex.exp (-(2 * ↑π * Complex.I * n) * (x : ℂ)))
      volume 0 1 :=
    Continuous.intervalIntegrable (by fun_prop) 0 1
  have hz'_int : IntervalIntegrable (deriv z) volume 0 1 :=
    (continuous_deriv_of_contDiff_one hC1).intervalIntegrable 0 1
  have hibp := intervalIntegral.integral_mul_deriv_eq_deriv_mul hu_deriv hz_deriv hu'_int hz'_int
  have hexp1 : Complex.exp (-(2 * ↑π * Complex.I * n) * (1 : ℝ)) = 1 := by
    have : -(2 * ↑π * Complex.I * (n : ℂ)) * ((1 : ℝ) : ℂ) = (-n : ℤ) * (2 * ↑π * Complex.I) := by
      push_cast; ring
    rw [this, Complex.exp_int_mul_two_pi_mul_I]
  have hz1 : z 1 = z 0 := by simpa using hPer 0
  rw [hibp, hexp1, hz1]
  simp only [Complex.ofReal_zero, mul_zero, Complex.exp_zero, one_mul, sub_self, zero_sub]
  have hpull : ∫ x in (0:ℝ)..1,
      -(2 * ↑π * Complex.I * n) * Complex.exp (-(2 * ↑π * Complex.I * n) * (x : ℂ)) * z x =
      -(2 * ↑π * Complex.I * n) *
        ∫ x in (0:ℝ)..1, Complex.exp (-(2 * ↑π * Complex.I * n) * (x : ℂ)) * z x := by
    simp_rw [mul_assoc]
    exact intervalIntegral.integral_const_mul _ _
  rw [hpull]; ring

private lemma haarAddCircle_eq_intervalIntegral_one [Fact ((0 : ℝ) < 1)]
    {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
    (f : AddCircle (1 : ℝ) → E) :
    ∫ t : AddCircle (1 : ℝ), f t ∂AddCircle.haarAddCircle = ∫ x in (0:ℝ)..1, f (x : AddCircle (1 : ℝ)) := by
  have hvol : (volume : Measure (AddCircle (1 : ℝ))) = AddCircle.haarAddCircle := by
    rw [AddCircle.volume_eq_smul_haarAddCircle]; simp
  rw [← hvol, ← AddCircle.integral_preimage 1 0 f, zero_add,
    intervalIntegral.integral_of_le (by norm_num : (0:ℝ) ≤ 1)]

lemma isoperimetric_C1_curve_and_eq {c : ℝ → Plane} (hPer : Function.Periodic c 1)
    (hC1 : ContDiff ℝ 1 c) :
    2 * π * ∫ s in (0:ℝ)..1, omega0 (c s) (deriv c s) ≤ ∫ s in (0:ℝ)..1, ‖deriv c s‖ ^ 2 ∧
    (2 * π * ∫ s in (0:ℝ)..1, omega0 (c s) (deriv c s) = ∫ s in (0:ℝ)..1, ‖deriv c s‖ ^ 2 →
      ∃ c₀ c₁ : ℂ, ∀ s : ℝ,
        (⟨c s 0, c s 1⟩ : ℂ) = c₀ + c₁ * Complex.exp (2 * ↑π * Complex.I * s)) := by
  have : Fact ((0 : ℝ) < 1) := ⟨by norm_num⟩
  let z : ℝ → ℂ := fun s => ⟨c s 0, c s 1⟩
  have hz_per : Function.Periodic z 1 := fun s => by simp [z, hPer s]
  have hz_C1 : ContDiff ℝ 1 z := by
    have h0 : ContDiff ℝ 1 (fun s => c s 0) :=
      (EuclideanSpace.proj (𝕜 := ℝ) (0 : Fin 2)).contDiff.comp hC1
    have h1 : ContDiff ℝ 1 (fun s => c s 1) :=
      (EuclideanSpace.proj (𝕜 := ℝ) (1 : Fin 2)).contDiff.comp hC1
    have heq : z = fun s => (c s 0 : ℂ) + (c s 1 : ℂ) * Complex.I := by
      funext s; apply Complex.ext <;> simp [z]
    rw [heq]
    exact (Complex.ofRealCLM.contDiff.comp h0).add
      ((Complex.ofRealCLM.contDiff.comp h1).mul contDiff_const)
  have hz_deriv : ∀ s, deriv z s = ⟨deriv c s 0, deriv c s 1⟩ := fun s => by
    have h0 := hasDerivAt_coord (hC1.differentiable one_ne_zero s).hasDerivAt 0
    have h1 := hasDerivAt_coord (hC1.differentiable one_ne_zero s).hasDerivAt 1
    have heq : z = fun t => (c t 0 : ℂ) + (c t 1 : ℂ) * Complex.I := by
      funext t; apply Complex.ext <;> simp [z]
    rw [heq]
    have hd : HasDerivAt (fun t => (c t 0 : ℂ) + (c t 1 : ℂ) * Complex.I)
        ((deriv c s 0 : ℂ) + (deriv c s 1 : ℂ) * Complex.I) s :=
      h0.ofReal_comp.add (h1.ofReal_comp.mul_const Complex.I)
    rw [hd.deriv]; apply Complex.ext <;> simp
  let fC : C(AddCircle (1 : ℝ), ℂ) := ⟨hz_per.lift, continuous_periodic_lift hz_per hz_C1.continuous⟩
  let gC : C(AddCircle (1 : ℝ), ℂ) := ⟨(periodic_deriv hz_per).lift,
    continuous_periodic_lift (periodic_deriv hz_per) (continuous_deriv_of_contDiff_one hz_C1)⟩
  let fL2 : Lp ℂ 2 (AddCircle.haarAddCircle (T := (1 : ℝ))) :=
    ContinuousMap.toLp 2 AddCircle.haarAddCircle ℂ fC
  let gL2 : Lp ℂ 2 (AddCircle.haarAddCircle (T := (1 : ℝ))) :=
    ContinuousMap.toLp 2 AddCircle.haarAddCircle ℂ gC
  have hf_ae : (fL2 : AddCircle (1 : ℝ) → ℂ) =ᵐ[AddCircle.haarAddCircle] fC :=
    ContinuousMap.coeFn_toLp (p := 2) AddCircle.haarAddCircle (𝕜 := ℂ) fC
  have hg_ae : (gL2 : AddCircle (1 : ℝ) → ℂ) =ᵐ[AddCircle.haarAddCircle] gC :=
    ContinuousMap.coeFn_toLp (p := 2) AddCircle.haarAddCircle (𝕜 := ℂ) gC
  have hfc_eq : ∀ n, fourierCoeff (fL2 : AddCircle (1 : ℝ) → ℂ) n = fourierCoeff hz_per.lift n :=
    fun n => congrFun (fourierCoeff_congr_ae hf_ae) n
  have hgc_eq : ∀ n, fourierCoeff (gL2 : AddCircle (1 : ℝ) → ℂ) n = fourierCoeff (periodic_deriv hz_per).lift n :=
    fun n => congrFun (fourierCoeff_congr_ae hg_ae) n
  have hPar_g := hasSum_sq_fourierCoeff gL2
  have hInt_g : ∫ t : AddCircle (1 : ℝ), ‖(gL2 : AddCircle (1 : ℝ) → ℂ) t‖ ^ 2 ∂AddCircle.haarAddCircle =
      ∫ s in (0:ℝ)..1, ‖deriv c s‖ ^ 2 := by
    have h1 : ∫ t : AddCircle (1 : ℝ), ‖(gL2 : AddCircle (1 : ℝ) → ℂ) t‖ ^ 2 ∂AddCircle.haarAddCircle =
        ∫ t : AddCircle (1 : ℝ), ‖gC t‖ ^ 2 ∂AddCircle.haarAddCircle :=
      integral_congr_ae (by filter_upwards [hg_ae] with t ht; rw [ht])
    rw [h1, haarAddCircle_eq_intervalIntegral_one]
    apply intervalIntegral.integral_congr
    intro s _
    change ‖(periodic_deriv hz_per).lift (s : AddCircle (1 : ℝ))‖ ^ 2 = ‖deriv c s‖ ^ 2
    rw [Function.Periodic.lift_coe, hz_deriv s, Complex.sq_norm, Complex.normSq_apply, norm_sq_plane]
    ring
  rw [hInt_g] at hPar_g
  have hPar_fg := fourierBasis.hasSum_inner_mul_inner fL2 gL2
  have hTerm_fg : ∀ n : ℤ,
      inner ℂ fL2 (fourierBasis n) * inner ℂ (fourierBasis n) gL2 =
      ((2 * π * (n : ℝ) * ‖fourierCoeff hz_per.lift n‖ ^ 2 : ℝ) : ℂ) * Complex.I := by
    intro n
    have h1 : inner ℂ (fourierBasis n) fL2 = fourierCoeff hz_per.lift n := by
      have hrep := fourierBasis_repr fL2 n
      rw [HilbertBasis.repr_apply_apply] at hrep
      rw [hrep, hfc_eq n]
    have h2 : inner ℂ (fourierBasis n) gL2 = fourierCoeff (periodic_deriv hz_per).lift n := by
      have hrep := fourierBasis_repr gL2 n
      rw [HilbertBasis.repr_apply_apply] at hrep
      rw [hrep, hgc_eq n]
    have h1' : inner ℂ fL2 (fourierBasis n) = starRingEnd ℂ (fourierCoeff hz_per.lift n) := by
      rw [← inner_conj_symm, h1]
    rw [h1', h2, fourierCoeff_deriv_periodic hz_per hz_C1 n]
    have hnorm : starRingEnd ℂ (fourierCoeff hz_per.lift n) * fourierCoeff hz_per.lift n =
        ((‖fourierCoeff hz_per.lift n‖ ^ 2 : ℝ) : ℂ) := by
      rw [mul_comm, Complex.mul_conj, Complex.normSq_eq_norm_sq]
    calc starRingEnd ℂ (fourierCoeff hz_per.lift n) *
          (2 * ↑π * Complex.I * ↑n * fourierCoeff hz_per.lift n)
        = (2 * ↑π * ↑n * (starRingEnd ℂ (fourierCoeff hz_per.lift n) * fourierCoeff hz_per.lift n)) *
            Complex.I := by ring
      _ = ((2 * π * (n : ℝ) * ‖fourierCoeff hz_per.lift n‖ ^ 2 : ℝ) : ℂ) * Complex.I := by
          rw [hnorm]; push_cast; ring
  have hInner_fg : inner ℂ fL2 gL2 =
      ∫ s in (0:ℝ)..1, starRingEnd ℂ (z s) * deriv z s := by
    rw [L2.inner_def]
    have h1 : ∫ t : AddCircle (1 : ℝ), inner ℂ ((fL2 : AddCircle (1 : ℝ) → ℂ) t)
        ((gL2 : AddCircle (1 : ℝ) → ℂ) t) ∂AddCircle.haarAddCircle =
        ∫ t : AddCircle (1 : ℝ), inner ℂ (fC t) (gC t) ∂AddCircle.haarAddCircle :=
      integral_congr_ae (by filter_upwards [hf_ae, hg_ae] with t hft hgt; rw [hft, hgt])
    rw [h1, haarAddCircle_eq_intervalIntegral_one]
    apply intervalIntegral.integral_congr
    intro s _
    change inner ℂ (hz_per.lift (s : AddCircle (1 : ℝ))) ((periodic_deriv hz_per).lift (s : AddCircle (1 : ℝ))) = _
    rw [Function.Periodic.lift_coe, Function.Periodic.lift_coe, RCLike.inner_apply]
    ring
  have hPar_im : HasSum (fun n : ℤ => 2 * π * (n : ℝ) * ‖fourierCoeff hz_per.lift n‖ ^ 2)
      (∫ s in (0:ℝ)..1, omega0 (c s) (deriv c s)) := by
    have him := (Complex.imCLM.hasSum hPar_fg)
    have hIm_rhs : (inner ℂ fL2 gL2).im = ∫ s in (0:ℝ)..1, omega0 (c s) (deriv c s) := by
      rw [hInner_fg]
      have hcomm := Complex.imCLM.intervalIntegral_comp_comm
        (f := fun s => starRingEnd ℂ (z s) * deriv z s) (a := 0) (b := 1)
        (Continuous.intervalIntegrable (μ := volume) (by
          have : Continuous (deriv z) := continuous_deriv_of_contDiff_one hz_C1
          exact (Complex.continuous_conj.comp hz_C1.continuous).mul this) 0 1)
      change Complex.imCLM (∫ s in (0:ℝ)..1, starRingEnd ℂ (z s) * deriv z s) = _
      rw [← hcomm]
      apply intervalIntegral.integral_congr
      intro s _
      change (starRingEnd ℂ (z s) * deriv z s).im = omega0 (c s) (deriv c s)
      rw [hz_deriv s]
      simp [z, omega0]; ring
    change HasSum _ (inner ℂ fL2 gL2).im at him
    rw [hIm_rhs] at him
    refine him.congr_fun fun n => ?_
    change _ = (inner ℂ fL2 (fourierBasis n) * inner ℂ (fourierBasis n) gL2).im
    rw [hTerm_fg n, Complex.mul_I_im, Complex.ofReal_re]
  have hPar_g' : HasSum (fun n : ℤ => 4 * π ^ 2 * (n : ℝ) ^ 2 * ‖fourierCoeff hz_per.lift n‖ ^ 2)
      (∫ s in (0:ℝ)..1, ‖deriv c s‖ ^ 2) := by
    refine hPar_g.congr_fun fun n => ?_
    rw [hgc_eq n, fourierCoeff_deriv_periodic hz_per hz_C1 n, norm_mul, mul_pow]
    have hnorm : ‖(2 : ℂ) * ↑π * Complex.I * ↑n‖ ^ 2 = 4 * π ^ 2 * (n : ℝ) ^ 2 := by
      rw [norm_mul, norm_mul, norm_mul, Complex.norm_I, mul_one, Complex.norm_ofNat,
        Complex.norm_real, Real.norm_of_nonneg Real.pi_pos.le, Complex.norm_intCast]
      ring_nf; rw [sq_abs]
    rw [hnorm]
  have hPar_area : HasSum (fun n : ℤ => 4 * π ^ 2 * (n : ℝ) * ‖fourierCoeff hz_per.lift n‖ ^ 2)
      (2 * π * ∫ s in (0:ℝ)..1, omega0 (c s) (deriv c s)) := by
    have h := hPar_im.mul_left (2 * π)
    refine h.congr_fun fun n => by ring
  have hdiff := hPar_g'.sub hPar_area
  have hterm_nn : ∀ n : ℤ,
      0 ≤ 4 * π ^ 2 * (n : ℝ) ^ 2 * ‖fourierCoeff hz_per.lift n‖ ^ 2 -
        4 * π ^ 2 * (n : ℝ) * ‖fourierCoeff hz_per.lift n‖ ^ 2 := by
    intro n
    have hnn : (0 : ℝ) ≤ (n : ℝ) ^ 2 - (n : ℝ) := by
      have : (0 : ℤ) ≤ n * (n - 1) := by
        rcases le_or_gt n 0 with hn | hn
        · exact mul_nonneg_of_nonpos_of_nonpos hn (by omega)
        · exact mul_nonneg (by omega) (by omega)
      have hreal : (0 : ℝ) ≤ ((n * (n - 1) : ℤ) : ℝ) := by exact_mod_cast this
      push_cast at hreal; linarith
    have hfac : 4 * π ^ 2 * (n : ℝ) ^ 2 * ‖fourierCoeff hz_per.lift n‖ ^ 2 -
        4 * π ^ 2 * (n : ℝ) * ‖fourierCoeff hz_per.lift n‖ ^ 2 =
        4 * π ^ 2 * ((n : ℝ) ^ 2 - (n : ℝ)) * ‖fourierCoeff hz_per.lift n‖ ^ 2 := by ring
    rw [hfac]
    exact mul_nonneg (mul_nonneg (by positivity) hnn) (sq_nonneg _)
  constructor
  · have hnonneg : 0 ≤ (∫ s in (0:ℝ)..1, ‖deriv c s‖ ^ 2) -
        2 * π * ∫ s in (0:ℝ)..1, omega0 (c s) (deriv c s) := by
      rw [← hdiff.tsum_eq]; exact tsum_nonneg hterm_nn
    linarith
  · intro heq
    have hsum0 : ∑' n : ℤ, (4 * π ^ 2 * (n : ℝ) ^ 2 * ‖fourierCoeff hz_per.lift n‖ ^ 2 -
        4 * π ^ 2 * (n : ℝ) * ‖fourierCoeff hz_per.lift n‖ ^ 2) = 0 := by
      rw [hdiff.tsum_eq]; linarith
    have hall0 : ∀ n : ℤ, n ≠ 0 → n ≠ 1 → fourierCoeff hz_per.lift n = 0 := by
      intro n hn0 hn1
      have h0 : 4 * π ^ 2 * (n : ℝ) ^ 2 * ‖fourierCoeff hz_per.lift n‖ ^ 2 -
          4 * π ^ 2 * (n : ℝ) * ‖fourierCoeff hz_per.lift n‖ ^ 2 = 0 := by
        have hle := hdiff.summable.le_tsum n (fun k _ => hterm_nn k)
        linarith [hterm_nn n]
      have hpos : (0 : ℝ) < (n : ℝ) ^ 2 - (n : ℝ) := by
        have : (0 : ℤ) < n * (n - 1) := by
          rcases lt_or_gt_of_ne hn0 with hn | hn
          · exact mul_pos_of_neg_of_neg hn (by omega)
          · exact mul_pos hn (by omega)
        have hreal : (0 : ℝ) < ((n * (n - 1) : ℤ) : ℝ) := Int.cast_pos.mpr this
        push_cast at hreal; linarith
      have hfac : 4 * π ^ 2 * ((n : ℝ) ^ 2 - (n : ℝ)) * ‖fourierCoeff hz_per.lift n‖ ^ 2 = 0 := by
        linarith
      have h4pi : (0 : ℝ) < 4 * π ^ 2 := by positivity
      have hpos_prod : 0 < 4 * π ^ 2 * ((n : ℝ) ^ 2 - (n : ℝ)) := mul_pos h4pi hpos
      have hnorm0 : ‖fourierCoeff hz_per.lift n‖ ^ 2 = 0 :=
        (mul_eq_zero.mp hfac).resolve_left hpos_prod.ne'
      exact norm_eq_zero.mp (sq_eq_zero_iff.mp hnorm0)
    -- Now reconstruct fL2 = c₀ • fourierLp 2 0 + c₁ • fourierLp 2 1 via hasSum_fourier_series_L2!
    set c₀ := fourierCoeff hz_per.lift 0
    set c₁ := fourierCoeff hz_per.lift 1
    refine ⟨c₀, c₁, ?_⟩
    have hser := hasSum_fourier_series_L2 fL2
    have hfin : HasSum (fun n : ℤ => fourierCoeff (fL2 : AddCircle (1 : ℝ) → ℂ) n • fourierLp (T := (1 : ℝ)) 2 n)
        (c₀ • fourierLp (T := (1 : ℝ)) 2 0 + c₁ • fourierLp (T := (1 : ℝ)) 2 1) := by
      have hsupp : ∀ n : ℤ, n ∉ ({0, 1} : Finset ℤ) →
          fourierCoeff (fL2 : AddCircle (1 : ℝ) → ℂ) n • fourierLp (T := (1 : ℝ)) 2 n = 0 := by
        intro n hn
        simp only [Finset.mem_insert, Finset.mem_singleton, not_or] at hn
        rw [hfc_eq n, hall0 n hn.1 hn.2, zero_smul]
      have h1 : HasSum (fun n : ℤ => fourierCoeff (fL2 : AddCircle (1 : ℝ) → ℂ) n • fourierLp (T := (1 : ℝ)) 2 n)
          (∑ n ∈ ({0, 1} : Finset ℤ), fourierCoeff (fL2 : AddCircle (1 : ℝ) → ℂ) n • fourierLp (T := (1 : ℝ)) 2 n) :=
        hasSum_sum_of_ne_finset_zero hsupp
      convert h1 using 1
      simp [c₀, c₁, hfc_eq]
    have hfL2_eq : fL2 = c₀ • fourierLp (T := (1 : ℝ)) 2 0 + c₁ • fourierLp (T := (1 : ℝ)) 2 1 :=
      hser.unique hfin
    -- Both fC and (t ↦ c₀ + c₁ * fourier 1 t) are continuous on AddCircle 1 and equal a.e., hence equal everywhere!
    let pC : C(AddCircle (1 : ℝ), ℂ) :=
      c₀ • fourier (T := (1 : ℝ)) 0 + c₁ • fourier (T := (1 : ℝ)) 1
    have hpL2 : ContinuousMap.toLp 2 AddCircle.haarAddCircle ℂ pC =
        c₀ • fourierLp (T := (1 : ℝ)) 2 0 + c₁ • fourierLp (T := (1 : ℝ)) 2 1 := by
      simp [pC, fourierLp]
    have hEq_C : fC = pC := by
      have htoLp_eq : ContinuousMap.toLp 2 AddCircle.haarAddCircle ℂ fC =
          ContinuousMap.toLp 2 AddCircle.haarAddCircle ℂ pC := hfL2_eq.trans hpL2.symm
      have hae : (fC : AddCircle (1 : ℝ) → ℂ) =ᵐ[AddCircle.haarAddCircle] pC := by
        have h1 := ContinuousMap.coeFn_toLp (p := 2) AddCircle.haarAddCircle (𝕜 := ℂ) fC
        have h2 := ContinuousMap.coeFn_toLp (p := 2) AddCircle.haarAddCircle (𝕜 := ℂ) pC
        rw [htoLp_eq] at h1
        exact h1.symm.trans h2
      have hopen : IsOpen {t : AddCircle (1 : ℝ) | fC t ≠ pC t} :=
        isOpen_ne_fun fC.continuous pC.continuous
      ext t
      by_contra hne
      have hne_set : ({t : AddCircle (1 : ℝ) | fC t ≠ pC t}).Nonempty := ⟨t, hne⟩
      have hpos : 0 < AddCircle.haarAddCircle {t : AddCircle (1 : ℝ) | fC t ≠ pC t} :=
        hopen.measure_pos AddCircle.haarAddCircle hne_set
      have hzero : AddCircle.haarAddCircle {t : AddCircle (1 : ℝ) | fC t ≠ pC t} = 0 :=
        ae_iff.mp hae
      exact hpos.ne' hzero
    intro s
    have hpt := congrArg (fun F : C(AddCircle (1 : ℝ), ℂ) => F (s : AddCircle (1 : ℝ))) hEq_C
    change hz_per.lift (s : AddCircle (1 : ℝ)) =
      c₀ * (fourier (T := (1 : ℝ)) 0) (s : AddCircle (1 : ℝ)) +
      c₁ * (fourier (T := (1 : ℝ)) 1) (s : AddCircle (1 : ℝ)) at hpt
    rw [Function.Periodic.lift_coe, fourier_coe_apply, fourier_coe_apply] at hpt
    simpa [z] using hpt

/-- General `C¹` 2D isoperimetric inequality `(∫ ‖c'‖)^2 ≥ 2π ∫ ω₀(c, c')`,
proved via ε-regularized arc-length reparametrization and `isoperimetric_C1_curve_and_eq`! -/
lemma isoperimetric_general_C1 {c : ℝ → Plane} (hPer : Function.Periodic c 1)
    (hC1 : ContDiff ℝ 1 c) :
    2 * π * ∫ s in (0:ℝ)..1, omega0 (c s) (deriv c s) ≤ (∫ s in (0:ℝ)..1, ‖deriv c s‖) ^ 2 := by
  have hc'_cont : Continuous (deriv c) := continuous_deriv_of_contDiff_one hC1
  have hc'_per : Function.Periodic (deriv c) 1 := periodic_deriv hPer
  -- For every ε > 0, reparametrize by S_ε(u) = (1 / L_ε) ∫_0^u √(‖c'(v)‖^2 + ε^2) dv
  have hstep : ∀ ε > 0,
      2 * π * ∫ s in (0:ℝ)..1, omega0 (c s) (deriv c s) ≤
      (∫ u in (0:ℝ)..1, Real.sqrt (‖deriv c u‖ ^ 2 + ε ^ 2)) ^ 2 := by
    intro ε hε
    let spd : ℝ → ℝ := fun u => Real.sqrt (‖deriv c u‖ ^ 2 + ε ^ 2)
    have hspd_pos : ∀ u, 0 < spd u := fun u => Real.sqrt_pos.mpr (by positivity)
    have hspd_cont : Continuous spd := by
      exact Real.continuous_sqrt.comp ((hc'_cont.norm.pow 2).add continuous_const)
    have hspd_per : Function.Periodic spd 1 := fun u => by simp [spd, hc'_per u]
    set Lε := ∫ u in (0:ℝ)..1, spd u
    have hLε_pos : 0 < Lε := by
      have h1 : ∫ _ in (0:ℝ)..1, ε ≤ ∫ u in (0:ℝ)..1, spd u :=
        intervalIntegral.integral_mono_on (by norm_num) intervalIntegrable_const
          (hspd_cont.intervalIntegrable 0 1) fun u _ => by
            calc ε = Real.sqrt (ε ^ 2) := (Real.sqrt_sq hε.le).symm
              _ ≤ Real.sqrt (‖deriv c u‖ ^ 2 + ε ^ 2) := Real.sqrt_le_sqrt (by linarith [sq_nonneg ‖deriv c u‖])
      simp at h1; linarith
    let S : ℝ → ℝ := fun u => (1 / Lε) * ∫ v in (0:ℝ)..u, spd v
    have hS_deriv : ∀ u, HasDerivAt S (spd u / Lε) u := fun u => by
      have h1 := intervalIntegral.integral_hasDerivAt_right
        (hspd_cont.intervalIntegrable 0 u)
        (hspd_cont.stronglyMeasurableAtFilter volume (𝓝 u)) hspd_cont.continuousAt
      convert h1.const_mul (1 / Lε) using 1; ring
    have hS_strict : StrictMono S := strictMono_of_deriv_pos fun u => by
      rw [(hS_deriv u).deriv]; exact div_pos (hspd_pos u) hLε_pos
    have hS_cont : Continuous S := continuous_iff_continuousAt.mpr fun u => (hS_deriv u).continuousAt
    have hS_per : ∀ u, S (u + 1) = S u + 1 := fun u => by
      dsimp only [S]
      have hsplit := intervalIntegral.integral_add_adjacent_intervals
        (hspd_cont.intervalIntegrable (μ := volume) 0 u) (hspd_cont.intervalIntegrable (μ := volume) u (u + 1))
      have hper_int : ∫ v in u..(u + 1), spd v = Lε := by
        simpa [Lε] using hspd_per.intervalIntegral_add_eq u 0
      rw [← hsplit, hper_int]
      field_simp [hLε_pos.ne']
    have hS_surj : Function.Surjective S := by
      -- Same proof as in BialyHopfHelper using IVT + S(u + n) = S u + n
      have hshift : ∀ n : ℤ, ∀ x, S (x + n) = S x + n := by
        have hnat : ∀ k : ℕ, ∀ y : ℝ, S (y + k) = S y + k := by
          intro k; induction k with
          | zero => intro y; simp
          | succ k ih =>
            intro y
            have : y + ↑(k + 1) = (y + k) + 1 := by push_cast; ring
            rw [this, hS_per, ih]; push_cast; ring
        intro n x
        cases n with
        | ofNat k => simpa using hnat k x
        | negSucc k =>
          have h1 := hnat (k + 1) (x + Int.negSucc k)
          have h2 : (x + (Int.negSucc k : ℤ)) + ((k + 1 : ℕ) : ℝ) = x := by
            rw [Int.cast_negSucc]; push_cast; ring
          rw [h2] at h1; rw [Int.cast_negSucc] at h1 ⊢; push_cast at h1 ⊢; linarith
      intro y
      obtain ⟨n, hn⟩ := exists_int_gt (y - S 0)
      obtain ⟨m, hm⟩ := exists_int_lt (y - S 0)
      have hlo : S m ≤ y := by have := hshift m 0; simp at this; linarith
      have hhi : y ≤ S n := by have := hshift n 0; simp at this; linarith
      have hmn : (m : ℝ) ≤ (n : ℝ) := by
        by_contra hlt; push Not at hlt; have := hS_strict hlt; linarith
      obtain ⟨x, _, hx⟩ := intermediate_value_Icc hmn hS_cont.continuousOn ⟨hlo, hhi⟩
      exact ⟨x, hx⟩
    -- Inverse U = S⁻¹
    let U : ℝ → ℝ := Function.surjInv hS_surj
    have hSU : ∀ s, S (U s) = s := Function.surjInv_eq hS_surj
    have hUS : ∀ u, U (S u) = u := fun u => hS_strict.injective (hSU (S u))
    have hU_cont : Continuous U := by
      rw [continuous_iff_continuousAt]
      intro s; rw [Metric.continuousAt_iff]; intro η hη
      set u₀ := U s
      have h1 : S (u₀ - η / 2) < s := by rw [← hSU s]; exact hS_strict (by linarith)
      have h2 : s < S (u₀ + η / 2) := by rw [← hSU s]; exact hS_strict (by linarith)
      set δ := min (s - S (u₀ - η / 2)) (S (u₀ + η / 2) - s)
      refine ⟨δ, lt_min (by linarith) (by linarith), fun s' hs' => ?_⟩
      rw [Real.dist_eq, abs_lt] at hs' ⊢
      have hl : S (u₀ - η / 2) < s' := by linarith [min_le_left (s - S (u₀ - η / 2)) (S (u₀ + η / 2) - s)]
      have hr : s' < S (u₀ + η / 2) := by linarith [min_le_right (s - S (u₀ - η / 2)) (S (u₀ + η / 2) - s)]
      have hU_mono : StrictMono U := fun a b hab => by
        by_contra hge; push Not at hge
        have := hS_strict.monotone hge; rw [hSU a, hSU b] at this; linarith
      have hu1 : u₀ - η / 2 < U s' := by rw [← hUS (u₀ - η / 2)]; exact hU_mono hl
      have hu2 : U s' < u₀ + η / 2 := by rw [← hUS (u₀ + η / 2)]; exact hU_mono hr
      constructor <;> linarith
    have hU_deriv : ∀ s, HasDerivAt U (Lε / spd (U s)) s := fun s => by
      have hd := (hS_deriv (U s)).of_local_left_inverse hU_cont.continuousAt
        (div_pos (hspd_pos (U s)) hLε_pos).ne' (Eventually.of_forall hSU)
      convert hd using 1; field_simp [(hspd_pos (U s)).ne', hLε_pos.ne']
    have hU_C1 : ContDiff ℝ 1 U := by
      rw [contDiff_one_iff_deriv]
      refine ⟨fun s => (hU_deriv s).differentiableAt, ?_⟩
      have heq : deriv U = fun s => Lε / spd (U s) := funext fun s => (hU_deriv s).deriv
      rw [heq]
      exact continuous_const.div (hspd_cont.comp hU_cont) (fun s => (hspd_pos (U s)).ne')
    have hU_per : ∀ s, U (s + 1) = U s + 1 := fun s =>
      hS_strict.injective (by rw [hSU, hS_per, hSU])
    let q : ℝ → Plane := c ∘ U
    have hq_per : Function.Periodic q 1 := fun s => by simp [q, hU_per s, hPer (U s)]
    have hq_C1 : ContDiff ℝ 1 q := hC1.comp hU_C1
    have hq_deriv : ∀ s, deriv q s = (Lε / spd (U s)) • deriv c (U s) := fun s => by
      have hd := ((hC1.differentiable one_ne_zero (U s)).hasDerivAt).scomp s (hU_deriv s)
      exact hd.deriv
    have hiso := (isoperimetric_C1_curve_and_eq hq_per hq_C1).1
    -- Speed bound: ‖deriv q s‖^2 ≤ Lε^2
    have hq_speed : ∫ s in (0:ℝ)..1, ‖deriv q s‖ ^ 2 ≤ Lε ^ 2 := by
      have hle : ∫ s in (0:ℝ)..1, ‖deriv q s‖ ^ 2 ≤ ∫ _ in (0:ℝ)..1, Lε ^ 2 := by
        apply intervalIntegral.integral_mono_on (by norm_num)
          ((continuous_deriv_of_contDiff_one hq_C1).norm.pow 2 |>.intervalIntegrable 0 1)
          intervalIntegrable_const
        intro s _
        dsimp only [Pi.pow_apply]
        rw [hq_deriv s, norm_smul, Real.norm_of_nonneg (div_nonneg hLε_pos.le (hspd_pos (U s)).le),
          mul_pow, div_pow]
        have hsq : spd (U s) ^ 2 = ‖deriv c (U s)‖ ^ 2 + ε ^ 2 :=
          Real.sq_sqrt (by positivity)
        have hle_num : ‖deriv c (U s)‖ ^ 2 ≤ spd (U s) ^ 2 := by linarith [sq_nonneg ε]
        have hpos_den : 0 < spd (U s) ^ 2 := sq_pos_of_pos (hspd_pos (U s))
        rw [div_mul_eq_mul_div, div_le_iff₀ hpos_den]
        nlinarith [sq_nonneg Lε]
      simpa using hle
    -- Area invariance by 1D substitution u = U(s): ∫_0^1 ω₀(q, q') = ∫_0^1 ω₀(c, c')!
    have hq_area : ∫ s in (0:ℝ)..1, omega0 (q s) (deriv q s) =
        ∫ u in (0:ℝ)..1, omega0 (c u) (deriv c u) := by
      have hrew : ∀ s, omega0 (q s) (deriv q s) =
          omega0 (c (U s)) (deriv c (U s)) * (Lε / spd (U s)) := fun s => by
        dsimp only [q, Function.comp_apply]
        rw [hq_deriv s, omega0_smul_right]; ring
      simp_rw [hrew]
      have hω_cont : Continuous (fun u => omega0 (c u) (deriv c u)) := by
        have h0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp hC1.continuous
        have h1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp hC1.continuous
        have hd0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp hc'_cont
        have hd1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp hc'_cont
        exact (h0.mul hd1).sub (h1.mul hd0)
      have hU'_cont : ContinuousOn (fun s => Lε / spd (U s)) (uIcc 0 1) :=
        (continuous_const.div (hspd_cont.comp hU_cont) (fun s => (hspd_pos (U s)).ne')).continuousOn
      have hsub := intervalIntegral.integral_comp_mul_deriv
        (f := U) (f' := fun s => Lε / spd (U s)) (g := fun u => omega0 (c u) (deriv c u))
        (fun s _ => hU_deriv s) hU'_cont hω_cont
      have hS0 : S 0 = 0 := by simp [S]
      have hU0 : U 0 = 0 := by calc U 0 = U (S 0) := by rw [hS0]
        _ = 0 := hUS 0
      have hS1 : S 1 = 1 := by simp only [S, Lε]; exact one_div_mul_cancel hLε_pos.ne'
      have hU1 : U 1 = 1 := by calc U 1 = U (S 1) := by rw [hS1]
        _ = 1 := hUS 1
      rw [hU0, hU1] at hsub
      exact hsub
    rw [hq_area] at hiso
    exact hiso.trans hq_speed
  -- Let ε → 0⁺: √(‖c'‖^2 + ε^2) ≤ ‖c'‖ + ε, so ∫ √(‖c'‖^2 + ε^2) ≤ ∫ ‖c'‖ + ε!
  have hle_eps : ∀ ε > 0,
      2 * π * ∫ s in (0:ℝ)..1, omega0 (c s) (deriv c s) ≤ ((∫ u in (0:ℝ)..1, ‖deriv c u‖) + ε) ^ 2 := by
    intro ε hε
    have h1 := hstep ε hε
    have h2 : ∫ u in (0:ℝ)..1, Real.sqrt (‖deriv c u‖ ^ 2 + ε ^ 2) ≤ (∫ u in (0:ℝ)..1, ‖deriv c u‖) + ε := by
      have hpt : ∫ u in (0:ℝ)..1, Real.sqrt (‖deriv c u‖ ^ 2 + ε ^ 2) ≤
          ∫ u in (0:ℝ)..1, (‖deriv c u‖ + ε) := by
        apply intervalIntegral.integral_mono_on (by norm_num)
          ((Real.continuous_sqrt.comp ((hc'_cont.norm.pow 2).add continuous_const)).intervalIntegrable 0 1)
          ((hc'_cont.norm.add continuous_const).intervalIntegrable 0 1)
        intro u _
        dsimp only [Function.comp_apply, Pi.add_apply, Pi.pow_apply]
        rw [Real.sqrt_le_left (by positivity)]
        nlinarith [norm_nonneg (deriv c u), hε]
      rw [intervalIntegral.integral_add (hc'_cont.norm.intervalIntegrable 0 1) intervalIntegrable_const] at hpt
      simpa using hpt
    have hnn : 0 ≤ ∫ u in (0:ℝ)..1, Real.sqrt (‖deriv c u‖ ^ 2 + ε ^ 2) :=
      intervalIntegral.integral_nonneg (by norm_num) (fun u _ => Real.sqrt_nonneg _)
    nlinarith
  -- Pass to ε → 0⁺
  have hlim : Tendsto (fun ε : ℝ => ((∫ u in (0:ℝ)..1, ‖deriv c u‖) + ε) ^ 2) (𝓝[>] 0)
      (𝓝 ((∫ u in (0:ℝ)..1, ‖deriv c u‖) ^ 2)) := by
    have hc : Continuous (fun ε : ℝ => ((∫ u in (0:ℝ)..1, ‖deriv c u‖) + ε) ^ 2) := by fun_prop
    simpa using (hc.continuousAt (x := 0)).tendsto.mono_left nhdsWithin_le_nhds
  exact ge_of_tendsto hlim (eventually_nhdsWithin_of_forall fun ε hε => hle_eps ε hε)

/-! ### Part 5: Chord-Direction Lift `u_lift`, Inverse Angle Maps, and Uniform Bounds -/

abbrev StripSet : Set (ℝ × ℝ) := {p : ℝ × ℝ | p.1 < p.2 ∧ p.2 < p.1 + 1}

lemma isOpen_stripSet : IsOpen StripSet :=
  (isOpen_lt continuous_fst continuous_snd).inter
    (isOpen_lt continuous_snd (continuous_fst.add continuous_const))

private lemma shift_add_int {f : ℝ → ℝ} {T : ℝ} (hshift : ∀ s, f (s + 1) = f s + T) :
    ∀ n : ℤ, ∀ s, f (s + n) = f s + n * T := by
  have hnat : ∀ k : ℕ, ∀ x, f (x + k) = f x + k * T := by
    intro k; induction k with
    | zero => intro x; simp
    | succ k ih =>
      intro x
      have : x + ↑(k + 1) = (x + k) + 1 := by push_cast; ring
      rw [this, hshift, ih]; push_cast; ring
  intro n s
  cases n with
  | ofNat k => simpa using hnat k s
  | negSucc k =>
    have h1 := hnat (k + 1) (s + Int.negSucc k)
    have h2 : (s + (Int.negSucc k : ℤ)) + ((k + 1 : ℕ) : ℝ) = s := by
      rw [Int.cast_negSucc]; push_cast; ring
    rw [h2] at h1
    rw [Int.cast_negSucc] at h1 ⊢
    push_cast at h1 ⊢
    linarith

private lemma periodic_add_int {E : Type*} {f : ℝ → E} (hPer : Function.Periodic f 1) :
    ∀ n : ℤ, ∀ s, f (s + n) = f s := by
  have hnat : ∀ k : ℕ, ∀ x, f (x + k) = f x := by
    intro k; induction k with
    | zero => intro x; simp
    | succ k ih =>
      intro x
      have : x + ↑(k + 1) = (x + k) + 1 := by push_cast; ring
      rw [this, hPer, ih]
  intro n s
  cases n with
  | ofNat k => simpa using hnat k s
  | negSucc k =>
    have h1 := hnat (k + 1) (s + Int.negSucc k)
    have h2 : (s + (Int.negSucc k : ℤ)) + ((k + 1 : ℕ) : ℝ) = s := by
      rw [Int.cast_negSucc]; push_cast; ring
    rw [h2] at h1
    exact h1.symm

/-- Inverse of any continuous strictly increasing `f : ℝ → ℝ` with `f (s + 1) = f s + T` (`T > 0`). -/
private lemma strictMono_shift_inv {f : ℝ → ℝ} {T : ℝ} (hT : 0 < T)
    (hf_cont : Continuous f) (hf_mono : StrictMono f)
    (hf_shift : ∀ s, f (s + 1) = f s + T) :
    ∃ finv : ℝ → ℝ,
      (∀ y, f (finv y) = y) ∧
      (∀ x, finv (f x) = x) ∧
      StrictMono finv ∧
      Continuous finv ∧
      (∀ y, finv (y + T) = finv y + 1) := by
  have hZ := shift_add_int hf_shift
  have hsurj : Function.Surjective f := by
    intro y
    obtain ⟨n, hn⟩ := exists_int_gt ((y - f 0) / T)
    obtain ⟨m, hm⟩ := exists_int_lt ((y - f 0) / T)
    have hlo : f m ≤ y := by
      have h1 := hZ m 0; simp only [zero_add] at h1
      have h2 : (m : ℝ) * T < y - f 0 := (lt_div_iff₀ hT).mp hm
      linarith
    have hhi : y ≤ f n := by
      have h1 := hZ n 0; simp only [zero_add] at h1
      have h2 : y - f 0 < (n : ℝ) * T := (div_lt_iff₀ hT).mp hn
      linarith
    have hmn : (m : ℝ) ≤ (n : ℝ) := by
      by_contra hlt; push Not at hlt; have := hf_mono hlt; linarith
    obtain ⟨x, _, hx⟩ := intermediate_value_Icc hmn hf_cont.continuousOn ⟨hlo, hhi⟩
    exact ⟨x, hx⟩
  let finv : ℝ → ℝ := Function.surjInv hsurj
  have hff : ∀ y, f (finv y) = y := Function.surjInv_eq hsurj
  have hff' : ∀ x, finv (f x) = x := fun x => hf_mono.injective (hff (f x))
  have hmono : StrictMono finv := fun a b hab => by
    by_contra hge; push Not at hge
    have := hf_mono.monotone hge; rw [hff a, hff b] at this; linarith
  have hcont : Continuous finv := by
    rw [continuous_iff_continuousAt]
    intro y; rw [Metric.continuousAt_iff]; intro η hη
    set x₀ := finv y
    have h1 : f (x₀ - η / 2) < y := by rw [← hff y]; exact hf_mono (by linarith)
    have h2 : y < f (x₀ + η / 2) := by rw [← hff y]; exact hf_mono (by linarith)
    set δ := min (y - f (x₀ - η / 2)) (f (x₀ + η / 2) - y)
    refine ⟨δ, lt_min (by linarith) (by linarith), fun y' hy' => ?_⟩
    rw [Real.dist_eq, abs_lt] at hy' ⊢
    have hl : f (x₀ - η / 2) < y' := by linarith [min_le_left (y - f (x₀ - η / 2)) (f (x₀ + η / 2) - y)]
    have hr : y' < f (x₀ + η / 2) := by linarith [min_le_right (y - f (x₀ - η / 2)) (f (x₀ + η / 2) - y)]
    have hx1 : x₀ - η / 2 < finv y' := by rw [← hff' (x₀ - η / 2)]; exact hmono hl
    have hx2 : finv y' < x₀ + η / 2 := by rw [← hff' (x₀ + η / 2)]; exact hmono hr
    constructor <;> linarith
  have hsh : ∀ y, finv (y + T) = finv y + 1 := fun y =>
    hf_mono.injective (by rw [hff, hf_shift, hff])
  exact ⟨finv, hff, hff', hmono, hcont, hsh⟩

/-- If a differentiable vector curve `w` has unit direction `(cos α, sin α)` near `x`,
then `α'(x) = ω₀(w x, w' x) / ‖w x‖²`. -/
private lemma hasDerivAt_angle_of_unit_eq {w : ℝ → Plane} {w' : Plane} {α : ℝ → ℝ} {α' x : ℝ}
    (hw : HasDerivAt w w' x) (hwne : w x ≠ 0)
    (hα : HasDerivAt α α' x)
    (heq : ∀ᶠ y in 𝓝 x, (1 / ‖w y‖) • w y = mkPlane (Real.cos (α y)) (Real.sin (α y))) :
    α' = omega0 (w x) w' / ‖w x‖ ^ 2 := by
  have hnorm_pos : 0 < ‖w x‖ := norm_pos_iff.mpr hwne
  have hnorm_diff : DifferentiableAt ℝ (fun y => ‖w y‖) x :=
    (hw.differentiableAt).norm ℝ hwne
  have hinv_diff : DifferentiableAt ℝ (fun y => 1 / ‖w y‖) x :=
    (differentiableAt_const (1 : ℝ)).div hnorm_diff hnorm_pos.ne'
  have hu_deriv1 : HasDerivAt (fun y => (1 / ‖w y‖) • w y)
      ((1 / ‖w x‖) • w' + deriv (fun y => 1 / ‖w y‖) x • w x) x :=
    hinv_diff.hasDerivAt.smul hw
  have hv_deriv : HasDerivAt (fun y => mkPlane (Real.cos (α y)) (Real.sin (α y)))
      (α' • Jrot (mkPlane (Real.cos (α x)) (Real.sin (α x)))) x := by
    have hcos : HasDerivAt (fun y => Real.cos (α y)) (-Real.sin (α x) * α') x :=
      (Real.hasDerivAt_cos (α x)).comp x hα
    have hsin : HasDerivAt (fun y => Real.sin (α y)) (Real.cos (α x) * α') x :=
      (Real.hasDerivAt_sin (α x)).comp x hα
    have hfn : (fun y => mkPlane (Real.cos (α y)) (Real.sin (α y))) =
        fun y => Real.cos (α y) • mkPlane 1 0 + Real.sin (α y) • mkPlane 0 1 := by
      funext y; apply plane_ext <;> simp [mkPlane]
    rw [hfn]
    convert (hcos.smul_const (mkPlane 1 0)).add (hsin.smul_const (mkPlane 0 1)) using 1
    apply plane_ext <;> simp [Jrot, mkPlane] <;> ring
  have hu_deriv2 : HasDerivAt (fun y => (1 / ‖w y‖) • w y)
      (α' • Jrot ((1 / ‖w x‖) • w x)) x := by
    have hx := heq.self_of_nhds
    rw [← hx] at hv_deriv
    exact hv_deriv.congr_of_eventuallyEq heq
  have hder_eq : α' • Jrot ((1 / ‖w x‖) • w x) =
      (1 / ‖w x‖) • w' + deriv (fun y => 1 / ‖w y‖) x • w x :=
    hu_deriv2.unique hu_deriv1
  have hω := congrArg (omega0 ((1 / ‖w x‖) • w x)) hder_eq
  have hlhs : omega0 ((1 / ‖w x‖) • w x) (α' • Jrot ((1 / ‖w x‖) • w x)) = α' := by
    rw [omega0_smul_right]
    have hunit : ‖(1 / ‖w x‖) • w x‖ ^ 2 = 1 := by
      rw [norm_smul, Real.norm_of_nonneg (by positivity), one_div_mul_cancel hnorm_pos.ne']; norm_num
    have hJ : ∀ v : Plane, omega0 v (Jrot v) = ‖v‖ ^ 2 := fun v => by
      rw [norm_sq_plane, omega0, Jrot_zero, Jrot_one]; ring
    rw [hJ, hunit, mul_one]
  have hrhs : omega0 ((1 / ‖w x‖) • w x) ((1 / ‖w x‖) • w' + deriv (fun y => 1 / ‖w y‖) x • w x) =
      omega0 (w x) w' / ‖w x‖ ^ 2 := by
    rw [omega0_add_right, omega0_smul_left, omega0_smul_right, omega0_smul_left, omega0_smul_right,
      omega0_self, mul_zero, mul_zero, add_zero]
    ring
  rw [hlhs, hrhs] at hω
  exact hω

/-- If `f : ℝ × ℝ → ℝ` is differentiable at `(s, t)` with partial derivatives `a, b`,
then `HasFDerivAt f (a • fst + b • snd) (s, t)`. -/
private lemma hasFDerivAt_prod_of_differentiableAt {f : ℝ × ℝ → ℝ} {s t a b : ℝ}
    (hf : DifferentiableAt ℝ f (s, t))
    (h1 : HasDerivAt (fun x => f (x, t)) a s)
    (h2 : HasDerivAt (fun y => f (s, y)) b t) :
    HasFDerivAt f (a • ContinuousLinearMap.fst ℝ ℝ ℝ + b • ContinuousLinearMap.snd ℝ ℝ ℝ) (s, t) := by
  have hfd := hf.hasFDerivAt
  set L := fderiv ℝ f (s, t)
  have hL1 : L (1, 0) = a := by
    have hinj : HasDerivAt (fun x : ℝ => (x, t)) (1, 0) s :=
      (hasDerivAt_id s).prodMk (hasDerivAt_const s t)
    exact (hfd.comp_hasDerivAt s hinj).unique h1
  have hL2 : L (0, 1) = b := by
    have hinj : HasDerivAt (fun y : ℝ => (s, y)) (0, 1) t :=
      (hasDerivAt_const t s).prodMk (hasDerivAt_id t)
    exact (hfd.comp_hasDerivAt t hinj).unique h2
  have hLeq : L = a • ContinuousLinearMap.fst ℝ ℝ ℝ + b • ContinuousLinearMap.snd ℝ ℝ ℝ := by
    apply ContinuousLinearMap.ext
    rintro ⟨dx, dy⟩
    have hsplit : (dx, dy) = dx • ((1 : ℝ), (0 : ℝ)) + dy • ((0 : ℝ), (1 : ℝ)) := by
      ext <;> simp
    rw [hsplit, map_add, map_smul, map_smul, hL1, hL2]
    simp; ring
  rw [← hLeq]; exact hfd

lemma omega0_deriv_chord_pos {g : ℝ → Plane} (hW0 : ∀ s, 0 < w0 g s)
    (hStrict : ∀ s t, s < t → t < s + 1 → inner ℝ (pvec g s) (g t) < 1)
    {s t : ℝ} (hst : s < t) (hts1 : t < s + 1) :
    0 < omega0 (deriv g s) (g t - g s) := by
  have hlt := hStrict s t hst hts1
  have hsub : inner ℝ (pvec g s) (g t - g s) < 0 := by
    rw [inner_sub_right, inner_pvec_self g s (hW0 s).ne']; linarith
  rw [pvec, real_inner_smul_left, inner_Jrot] at hsub
  have hmul : -(omega0 (deriv g s) (g t - g s) / w0 g s) < 0 := by
    convert hsub using 1; ring
  have hdiv_pos : 0 < omega0 (deriv g s) (g t - g s) / w0 g s := by linarith
  exact (div_pos_iff_of_pos_right (hW0 s)).mp hdiv_pos

set_option maxHeartbeats 600000 in
/-- Strict positivity of `ω₀(g'(s), g(t) - g(s))` and negativity of `ω₀(g'(t), g(t) - g(s))`
on `StripSet`, plus uniform bounds `|ω₀(g(t) - g(s), g'(s))| / ‖g(t) - g(s)‖² ≤ C`! -/
lemma strip_chord_signs_and_bounds {g : ℝ → Plane} {L : ℝ} (hL : 0 < L)
    (hPer : Function.Periodic g 1) (hC2 : ContDiff ℝ 2 g)
    (hSpeed : ∀ s, ‖deriv g s‖ = L)
    (hW0 : ∀ s, 0 < w0 g s)
    (hStrict : ∀ s t, s < t → t < s + 1 → inner ℝ (pvec g s) (g t) < 1) :
    (∀ s t, s < t → t < s + 1 → 0 < omega0 (deriv g s) (g t - g s)) ∧
    (∀ s t, s < t → t < s + 1 → omega0 (deriv g t) (g t - g s) < 0) ∧
    (∃ C : ℝ, 0 < C ∧ ∀ s t, s < t → t < s + 1 →
      |omega0 (g t - g s) (deriv g s)| / ‖g t - g s‖ ^ 2 ≤ C ∧
      |omega0 (g t - g s) (deriv g t)| / ‖g t - g s‖ ^ 2 ≤ C) := by
  have hpos_s : ∀ s t, s < t → t < s + 1 → 0 < omega0 (deriv g s) (g t - g s) :=
    fun s t hst hts1 => omega0_deriv_chord_pos hW0 hStrict hst hts1
  have hneg_t : ∀ s t, s < t → t < s + 1 → omega0 (deriv g t) (g t - g s) < 0 := by
    intro s t hst hts1
    have h := hpos_s t (s + 1) hts1 (by linarith)
    rw [hPer s] at h
    have hsub : g s - g t = -(g t - g s) := by abel
    rw [hsub] at h
    have hneg : omega0 (deriv g t) (-(g t - g s)) = -omega0 (deriv g t) (g t - g s) := by
      simp [omega0]; ring
    linarith
  refine ⟨hpos_s, hneg_t, ?_⟩
  -- Uniform bound on ‖g''‖ by compactness of [0, 1] and 1-periodicity
  have hg1 : ContDiff ℝ 1 (deriv g) := contDiff_deriv_of_contDiff_two hC2
  have hg''_cont : Continuous (deriv (deriv g)) := continuous_deriv_of_contDiff_one hg1
  have hg'_per : Function.Periodic (deriv g) 1 := periodic_deriv hPer
  have hg''_per : Function.Periodic (deriv (deriv g)) 1 := periodic_deriv hg'_per
  obtain ⟨M2, hM2_pos, hM2_bound⟩ : ∃ M2 : ℝ, 0 < M2 ∧ ∀ x, ‖deriv (deriv g) x‖ ≤ M2 := by
    obtain ⟨x_max, _, hx_max⟩ := isCompact_Icc.exists_isMaxOn (nonempty_Icc.mpr (by norm_num : (0:ℝ) ≤ 1))
      hg''_cont.norm.continuousOn
    refine ⟨max ‖deriv (deriv g) x_max‖ 1, lt_of_lt_of_le one_pos (le_max_right _ _), fun x => ?_⟩
    have hfrac : x - ↑⌊x⌋ ∈ Icc (0:ℝ) 1 := ⟨Int.fract_nonneg x, (Int.fract_lt_one x).le⟩
    have hper_eq : deriv (deriv g) (x - ↑⌊x⌋) = deriv (deriv g) x := by
      have := periodic_add_int hg''_per (-⌊x⌋) x
      simpa [sub_eq_add_neg] using this
    rw [← hper_eq]
    exact (hx_max hfrac).trans (le_max_left _ _)
  -- Taylor remainder bound: ‖g b - g a - (b - a) • g' a‖ ≤ (M2 / 2) * (b - a)^2
  have htaylor : ∀ a b : ℝ, ‖g b - g a - (b - a) • deriv g a‖ ≤ (M2 / 2) * (b - a) ^ 2 := by
    intro a b
    have hlip : ∀ x, ‖deriv g x - deriv g a‖ ≤ M2 * |x - a| := fun x => by
      have hdiff : ∀ y, HasDerivAt (deriv g) (deriv (deriv g) y) y :=
        fun y => (hg1.differentiable one_ne_zero y).hasDerivAt
      have hbd := Convex.norm_image_sub_le_of_norm_hasDerivWithin_le
        (f := deriv g) (f' := deriv (deriv g))
        (fun y _ => (hdiff y).hasDerivWithinAt) (fun y _ => hM2_bound y)
        convex_univ (mem_univ a) (mem_univ x)
      simpa [Real.norm_eq_abs] using hbd
    have hftc : g b - g a = ∫ x in a..b, deriv g x :=
      (intervalIntegral.integral_eq_sub_of_hasDerivAt
        (fun x _ => (hC2.differentiable (by norm_num) x).hasDerivAt)
        (hg1.continuous.intervalIntegrable a b)).symm
    have hrem : g b - g a - (b - a) • deriv g a = ∫ x in a..b, (deriv g x - deriv g a) := by
      rw [hftc, intervalIntegral.integral_sub (hg1.continuous.intervalIntegrable a b) intervalIntegrable_const,
        intervalIntegral.integral_const]
    rw [hrem]
    rcases le_total a b with hab | hba
    · calc ‖∫ x in a..b, (deriv g x - deriv g a)‖
          ≤ ∫ x in a..b, ‖deriv g x - deriv g a‖ :=
            intervalIntegral.norm_integral_le_integral_norm hab
        _ ≤ ∫ x in a..b, M2 * (x - a) := by
            apply intervalIntegral.integral_mono_on hab
              ((hg1.continuous.sub continuous_const).norm.intervalIntegrable a b)
              ((continuous_const.mul (continuous_id.sub continuous_const)).intervalIntegrable a b)
            intro x hx
            have h1 := hlip x
            rw [abs_of_nonneg (sub_nonneg.mpr hx.1)] at h1
            exact h1
        _ = (M2 / 2) * (b - a) ^ 2 := by
            have hd : ∀ x ∈ uIcc a b,
                HasDerivAt (fun y => (M2 / 2) * (y - a) ^ 2) (M2 * (x - a)) x := fun x _ => by
              have h1 := ((hasDerivAt_id x).sub_const a).pow 2
              convert h1.const_mul (M2 / 2) using 1; norm_num; dsimp only [id]; ring
            rw [intervalIntegral.integral_eq_sub_of_hasDerivAt hd
              ((continuous_const.mul (continuous_id.sub continuous_const)).intervalIntegrable a b)]
            ring
    · rw [intervalIntegral.integral_symm, norm_neg]
      calc ‖∫ x in b..a, (deriv g x - deriv g a)‖
          ≤ ∫ x in b..a, ‖deriv g x - deriv g a‖ :=
            intervalIntegral.norm_integral_le_integral_norm hba
        _ ≤ ∫ x in b..a, M2 * (a - x) := by
            apply intervalIntegral.integral_mono_on hba
              ((hg1.continuous.sub continuous_const).norm.intervalIntegrable b a)
              ((continuous_const.mul (continuous_const.sub continuous_id)).intervalIntegrable b a)
            intro x hx
            dsimp only [Pi.sub_apply, Pi.mul_apply, id]
            have h1 := hlip x
            rw [abs_of_nonpos (sub_nonpos.mpr hx.2)] at h1
            linarith
        _ = (M2 / 2) * (b - a) ^ 2 := by
            have hd : ∀ x ∈ uIcc b a,
                HasDerivAt (fun y => -(M2 / 2) * (a - y) ^ 2) (M2 * (a - x)) x := fun x _ => by
              have h1 := ((hasDerivAt_const x a).sub (hasDerivAt_id' x)).pow 2
              convert h1.const_mul (-(M2 / 2)) using 1; norm_num; ring
            rw [intervalIntegral.integral_eq_sub_of_hasDerivAt hd
              ((continuous_const.mul (continuous_const.sub continuous_id)).intervalIntegrable b a)]
            ring
  -- Chord norm lower bound: ‖g t - g s‖ ≥ c0 * min (t - s) (s + 1 - t)
  obtain ⟨δ, hδ_pos, hδ_le_LM, hδ_le_q⟩ : ∃ δ : ℝ, 0 < δ ∧ δ ≤ L / M2 ∧ δ ≤ 1 / 4 :=
    ⟨min (L / M2) (1 / 4), lt_min (div_pos hL hM2_pos) (by norm_num), min_le_left _ _, min_le_right _ _⟩
  -- Compact mid region: K_mid = {p : ℝ × ℝ | 0 ≤ p.1 ∧ p.1 ≤ 1 ∧ p.1 + δ ≤ p.2 ∧ p.2 ≤ p.1 + 1 - δ}
  let K_mid : Set (ℝ × ℝ) := {p | 0 ≤ p.1 ∧ p.1 ≤ 1 ∧ p.1 + δ ≤ p.2 ∧ p.2 ≤ p.1 + 1 - δ}
  have hK_mid_compact : IsCompact K_mid := by
    have hclosed : IsClosed K_mid :=
      (isClosed_le continuous_const continuous_fst).inter
        ((isClosed_le continuous_fst continuous_const).inter
          ((isClosed_le (continuous_fst.add continuous_const) continuous_snd).inter
            (isClosed_le continuous_snd ((continuous_fst.add continuous_const).sub continuous_const))))
    have hsub : K_mid ⊆ Icc (0:ℝ) 1 ×ˢ Icc (0:ℝ) 2 := fun p hp =>
      ⟨⟨hp.1, hp.2.1⟩, ⟨by linarith [hp.1, hp.2.2.1], by linarith [hp.2.1, hp.2.2.2]⟩⟩
    exact (isCompact_Icc.prod isCompact_Icc).of_isClosed_subset hclosed hsub
  have hK_mid_ne : K_mid.Nonempty := ⟨(0, 1 / 2), by norm_num, by norm_num, by linarith, by linarith⟩
  have hnorm_cont : Continuous (fun p : ℝ × ℝ => ‖g p.2 - g p.1‖) :=
    ((hC2.continuous.comp continuous_snd).sub (hC2.continuous.comp continuous_fst)).norm
  obtain ⟨m0, hm0_pos, hm0_le⟩ : ∃ m0 : ℝ, 0 < m0 ∧ ∀ p ∈ K_mid, m0 ≤ ‖g p.2 - g p.1‖ := by
    obtain ⟨p_min, hp_min_mem, hp_min⟩ := hK_mid_compact.exists_isMinOn hK_mid_ne hnorm_cont.continuousOn
    refine ⟨‖g p_min.2 - g p_min.1‖, ?_, fun p hp => hp_min hp⟩
    have hω := hpos_s p_min.1 p_min.2 (by linarith [hp_min_mem.2.2.1]) (by linarith [hp_min_mem.2.2.2])
    by_contra h0; push Not at h0
    have hnorm0 : ‖g p_min.2 - g p_min.1‖ = 0 := le_antisymm h0 (norm_nonneg _)
    rw [norm_eq_zero.mp hnorm0, omega0] at hω; simp at hω
  obtain ⟨c0, hc0_pos, hc0_le_L, hc0_le_m⟩ : ∃ c0 : ℝ, 0 < c0 ∧ c0 ≤ L / 2 ∧ c0 ≤ m0 :=
    ⟨min (L / 2) m0, lt_min (half_pos hL) hm0_pos, min_le_left _ _, min_le_right _ _⟩
  have hchord_lb : ∀ s t, s < t → t < s + 1 → c0 * min (t - s) (s + 1 - t) ≤ ‖g t - g s‖ := by
    intro s t hst hts1
    by_cases h1 : t - s ≤ δ
    · have htr := htaylor s t
      have htri : ‖(t - s) • deriv g s‖ - ‖g t - g s - (t - s) • deriv g s‖ ≤ ‖g t - g s‖ := by
        have h := norm_sub_norm_le ((t - s) • deriv g s) (-(g t - g s - (t - s) • deriv g s))
        rw [norm_neg] at h
        have heq : (t - s) • deriv g s - -(g t - g s - (t - s) • deriv g s) = g t - g s := by abel
        rw [heq] at h; exact h
      rw [norm_smul, Real.norm_of_nonneg (sub_nonneg.mpr hst.le), hSpeed s] at htri
      have hM2_le : (M2 / 2) * (t - s) ^ 2 ≤ (L / 2) * (t - s) := by
        have hdm : M2 * (t - s) ≤ L := by
          calc M2 * (t - s) ≤ M2 * (L / M2) := mul_le_mul_of_nonneg_left (h1.trans hδ_le_LM) hM2_pos.le
            _ = L := mul_div_cancel₀ L hM2_pos.ne'
        nlinarith [sub_pos.mpr hst]
      have hmin_le : min (t - s) (s + 1 - t) ≤ t - s := min_le_left _ _
      have hmin_nn : 0 ≤ min (t - s) (s + 1 - t) := le_min (sub_nonneg.mpr hst.le) (sub_nonneg.mpr hts1.le)
      calc c0 * min (t - s) (s + 1 - t)
          ≤ (L / 2) * (t - s) := mul_le_mul hc0_le_L hmin_le hmin_nn (by positivity)
        _ ≤ L * (t - s) - (M2 / 2) * (t - s) ^ 2 := by linarith
        _ ≤ ‖g t - g s‖ := by linarith
    · by_cases h2 : s + 1 - t ≤ δ
      · have htr := htaylor (s + 1) t
        have hg_eq : g t - g s = g t - g (s + 1) := by rw [hPer s]
        rw [hg_eq]
        have htri : ‖(t - (s + 1)) • deriv g (s + 1)‖ -
            ‖g t - g (s + 1) - (t - (s + 1)) • deriv g (s + 1)‖ ≤ ‖g t - g (s + 1)‖ := by
          have h := norm_sub_norm_le ((t - (s + 1)) • deriv g (s + 1))
            (-(g t - g (s + 1) - (t - (s + 1)) • deriv g (s + 1)))
          rw [norm_neg] at h
          have heq : (t - (s + 1)) • deriv g (s + 1) -
              -(g t - g (s + 1) - (t - (s + 1)) • deriv g (s + 1)) = g t - g (s + 1) := by abel
          rw [heq] at h; exact h
        rw [norm_smul, Real.norm_eq_abs, abs_of_nonpos (by linarith), hSpeed (s + 1)] at htri
        have hsq : (t - (s + 1)) ^ 2 = (s + 1 - t) ^ 2 := by ring
        rw [hsq] at htr
        have hM2_le : (M2 / 2) * (s + 1 - t) ^ 2 ≤ (L / 2) * (s + 1 - t) := by
          have hdm : M2 * (s + 1 - t) ≤ L := by
            calc M2 * (s + 1 - t) ≤ M2 * (L / M2) := mul_le_mul_of_nonneg_left (h2.trans hδ_le_LM) hM2_pos.le
              _ = L := mul_div_cancel₀ L hM2_pos.ne'
          nlinarith [sub_pos.mpr hts1]
        have hmin_le : min (t - s) (s + 1 - t) ≤ s + 1 - t := min_le_right _ _
        have hmin_nn : 0 ≤ min (t - s) (s + 1 - t) := le_min (sub_nonneg.mpr hst.le) (sub_nonneg.mpr hts1.le)
        calc c0 * min (t - s) (s + 1 - t)
            ≤ (L / 2) * (s + 1 - t) := mul_le_mul hc0_le_L hmin_le hmin_nn (by positivity)
          _ ≤ -(t - (s + 1)) * L - (M2 / 2) * (s + 1 - t) ^ 2 := by linarith
          _ ≤ ‖g t - g (s + 1)‖ := by linarith
      · push Not at h1 h2
        let s' := s - ↑⌊s⌋
        let t' := t - ↑⌊s⌋
        have hfr1 : 0 ≤ s - ↑⌊s⌋ := Int.fract_nonneg s
        have hfr2 : s - ↑⌊s⌋ ≤ 1 := (Int.fract_lt_one s).le
        have hfr3 : s' + δ ≤ t' := by dsimp only [s', t']; linarith
        have hfr4 : t' ≤ s' + 1 - δ := by dsimp only [s', t']; linarith
        have hp'_mem : (s', t') ∈ K_mid := ⟨hfr1, hfr2, hfr3, hfr4⟩
        have hper_eq : ‖g t' - g s'‖ = ‖g t - g s‖ := by
          have hs' : g s' = g s := by
            have := periodic_add_int hPer (-⌊s⌋) s; simpa [s', sub_eq_add_neg] using this
          have ht' : g t' = g t := by
            have := periodic_add_int hPer (-⌊s⌋) t; simpa [t', sub_eq_add_neg] using this
          rw [hs', ht']
        have hge : m0 ≤ ‖g t - g s‖ := by rw [← hper_eq]; exact hm0_le (s', t') hp'_mem
        have hmin_le1 : min (t - s) (s + 1 - t) ≤ 1 := (min_le_left _ _).trans (by linarith)
        have hmin_nn : 0 ≤ min (t - s) (s + 1 - t) := le_min (sub_nonneg.mpr hst.le) (sub_nonneg.mpr hts1.le)
        calc c0 * min (t - s) (s + 1 - t)
            ≤ m0 * 1 := mul_le_mul hc0_le_m hmin_le1 hmin_nn hm0_pos.le
          _ = m0 := mul_one _
          _ ≤ ‖g t - g s‖ := hge
  -- Also |ω₀(u, v)| ≤ ‖u‖ * ‖v‖
  have hω_le : ∀ u v : Plane, |omega0 u v| ≤ ‖u‖ * ‖v‖ := fun u v => by
    rw [← inner_Jrot]
    calc |inner ℝ (Jrot u) v| ≤ ‖Jrot u‖ * ‖v‖ := abs_real_inner_le_norm (Jrot u) v
      _ = ‖u‖ * ‖v‖ := by rw [norm_Jrot]
  refine ⟨(M2 * L / 2) / c0 ^ 2, by positivity, fun s t hst hts1 => ?_⟩
  have hmin_pos : 0 < min (t - s) (s + 1 - t) := lt_min (sub_pos.mpr hst) (sub_pos.mpr hts1)
  have hlb := hchord_lb s t hst hts1
  have hnorm_pos : 0 < ‖g t - g s‖ := lt_of_lt_of_le (mul_pos hc0_pos hmin_pos) hlb
  have hden_ge : c0 ^ 2 * (min (t - s) (s + 1 - t)) ^ 2 ≤ ‖g t - g s‖ ^ 2 := by
    have : (c0 * min (t - s) (s + 1 - t)) ^ 2 ≤ ‖g t - g s‖ ^ 2 :=
      pow_le_pow_left₀ (mul_pos hc0_pos hmin_pos).le hlb 2
    linarith [mul_pow c0 (min (t - s) (s + 1 - t)) 2]
  have hnum_s : |omega0 (g t - g s) (deriv g s)| ≤ (M2 * L / 2) * (min (t - s) (s + 1 - t)) ^ 2 := by
    have hsub_left : ∀ a b c : Plane, omega0 (a - b) c = omega0 a c - omega0 b c := fun a b c => by
      simp [omega0]; ring
    have hb1 : |omega0 (g t - g s) (deriv g s)| ≤ (M2 * L / 2) * (t - s) ^ 2 := by
      have heq : omega0 (g t - g s) (deriv g s) = omega0 (g t - g s - (t - s) • deriv g s) (deriv g s) := by
        conv_rhs => rw [hsub_left, omega0_smul_left, omega0_self, mul_zero, sub_zero]
      rw [heq]
      calc |omega0 (g t - g s - (t - s) • deriv g s) (deriv g s)|
          ≤ ‖g t - g s - (t - s) • deriv g s‖ * ‖deriv g s‖ := hω_le _ _
        _ ≤ (M2 / 2 * (t - s) ^ 2) * L := by
            rw [hSpeed s]; exact mul_le_mul_of_nonneg_right (htaylor s t) hL.le
        _ = (M2 * L / 2) * (t - s) ^ 2 := by ring
    have hb2 : |omega0 (g t - g s) (deriv g s)| ≤ (M2 * L / 2) * (s + 1 - t) ^ 2 := by
      have h1 : g t - g s = g t - g (s + 1) := by rw [hPer s]
      have h2 : deriv g s = deriv g (s + 1) := (hg'_per s).symm
      rw [h1, h2]
      have heq : omega0 (g t - g (s + 1)) (deriv g (s + 1)) =
          omega0 (g t - g (s + 1) - (t - (s + 1)) • deriv g (s + 1)) (deriv g (s + 1)) := by
        conv_rhs => rw [hsub_left, omega0_smul_left, omega0_self, mul_zero, sub_zero]
      rw [heq]
      calc |omega0 (g t - g (s + 1) - (t - (s + 1)) • deriv g (s + 1)) (deriv g (s + 1))|
          ≤ ‖g t - g (s + 1) - (t - (s + 1)) • deriv g (s + 1)‖ * ‖deriv g (s + 1)‖ := hω_le _ _
        _ ≤ (M2 / 2 * (t - (s + 1)) ^ 2) * L := by
            rw [hSpeed (s + 1)]; exact mul_le_mul_of_nonneg_right (htaylor (s + 1) t) hL.le
        _ = (M2 * L / 2) * (s + 1 - t) ^ 2 := by ring
    rcases le_total (t - s) (s + 1 - t) with hle | hle
    · rw [min_eq_left hle]; exact hb1
    · rw [min_eq_right hle]; exact hb2
  have hnum_t : |omega0 (g t - g s) (deriv g t)| ≤ (M2 * L / 2) * (min (t - s) (s + 1 - t)) ^ 2 := by
    have hsub_left : ∀ a b c : Plane, omega0 (a - b) c = omega0 a c - omega0 b c := fun a b c => by
      simp [omega0]; ring
    have hb1 : |omega0 (g t - g s) (deriv g t)| ≤ (M2 * L / 2) * (t - s) ^ 2 := by
      have heq : omega0 (g t - g s) (deriv g t) = -omega0 (g s - g t - (s - t) • deriv g t) (deriv g t) := by
        conv_rhs => rw [hsub_left, omega0_smul_left, omega0_self, mul_zero, sub_zero]
        simp [omega0]; ring
      rw [heq, abs_neg]
      calc |omega0 (g s - g t - (s - t) • deriv g t) (deriv g t)|
          ≤ ‖g s - g t - (s - t) • deriv g t‖ * ‖deriv g t‖ := hω_le _ _
        _ ≤ (M2 / 2 * (s - t) ^ 2) * L := by
            rw [hSpeed t]; exact mul_le_mul_of_nonneg_right (htaylor t s) hL.le
        _ = (M2 * L / 2) * (t - s) ^ 2 := by ring
    have hb2 : |omega0 (g t - g s) (deriv g t)| ≤ (M2 * L / 2) * (s + 1 - t) ^ 2 := by
      have h1 : g t - g s = -(g (s + 1) - g t) := by rw [hPer s]; abel
      have heq : omega0 (g t - g s) (deriv g t) = -omega0 (g (s + 1) - g t - (s + 1 - t) • deriv g t) (deriv g t) := by
        rw [h1]
        conv_rhs => rw [hsub_left, omega0_smul_left, omega0_self, mul_zero, sub_zero]
        simp [omega0]; ring
      rw [heq, abs_neg]
      calc |omega0 (g (s + 1) - g t - (s + 1 - t) • deriv g t) (deriv g t)|
          ≤ ‖g (s + 1) - g t - (s + 1 - t) • deriv g t‖ * ‖deriv g t‖ := hω_le _ _
        _ ≤ (M2 / 2 * (s + 1 - t) ^ 2) * L := by
            rw [hSpeed t]; exact mul_le_mul_of_nonneg_right (htaylor t (s + 1)) hL.le
        _ = (M2 * L / 2) * (s + 1 - t) ^ 2 := by ring
    rcases le_total (t - s) (s + 1 - t) with hle | hle
    · rw [min_eq_left hle]; exact hb1
    · rw [min_eq_right hle]; exact hb2
  have hdiv_bound : ∀ x : ℝ, 0 ≤ x → x ≤ (M2 * L / 2) * (min (t - s) (s + 1 - t)) ^ 2 →
      x / ‖g t - g s‖ ^ 2 ≤ (M2 * L / 2) / c0 ^ 2 := by
    intro x hx_nn hx_le
    rw [div_le_div_iff₀ (sq_pos_of_pos hnorm_pos) (sq_pos_of_pos hc0_pos)]
    have h1 : x * c0 ^ 2 ≤ (M2 * L / 2) * (c0 ^ 2 * (min (t - s) (s + 1 - t)) ^ 2) := by
      nlinarith [sq_nonneg c0]
    have h2 : (M2 * L / 2) * (c0 ^ 2 * (min (t - s) (s + 1 - t)) ^ 2) ≤ (M2 * L / 2) * ‖g t - g s‖ ^ 2 :=
      mul_le_mul_of_nonneg_left hden_ge (by positivity)
    linarith
  exact ⟨hdiv_bound _ (abs_nonneg _) hnum_s, hdiv_bound _ (abs_nonneg _) hnum_t⟩

/-- Packaged smooth polar & tangent angle maps and chord-direction lift `u_lift` on `StripSet`. -/
structure ChordData (g : ℝ → Plane) (L : ℝ) where
  θ_g : ℝ → ℝ
  θ_inv : ℝ → ℝ
  θ_tan : ℝ → ℝ
  θ_tan_inv : ℝ → ℝ
  hθ_g_deriv : ∀ s, HasDerivAt θ_g (w0 g s / ‖g s‖ ^ 2) s
  hθ_g_eq : ∀ s, g s = ‖g s‖ • mkPlane (Real.cos (θ_g s)) (Real.sin (θ_g s))
  hθ_g_mono : StrictMono θ_g
  hθ_g_shift : ∀ s, θ_g (s + 1) = θ_g s + 2 * π
  hθ_inv_right : ∀ α, θ_g (θ_inv α) = α
  hθ_inv_left : ∀ s, θ_inv (θ_g s) = s
  hθ_inv_mono : StrictMono θ_inv
  hθ_inv_cont : Continuous θ_inv
  hθ_inv_shift : ∀ α, θ_inv (α + 2 * π) = θ_inv α + 1
  hθ_inv_deriv : ∀ α, HasDerivAt θ_inv (‖g (θ_inv α)‖ ^ 2 / w0 g (θ_inv α)) α
  hθ_tan_deriv : ∀ s, HasDerivAt θ_tan (k0 g s / L ^ 2) s
  hθ_tan_eq : ∀ s, deriv g s = L • mkPlane (Real.cos (θ_tan s)) (Real.sin (θ_tan s))
  hθ_tan_mono : StrictMono θ_tan
  hθ_tan_shift : ∀ s, θ_tan (s + 1) = θ_tan s + 2 * π
  hθ_tan_inv_right : ∀ α, θ_tan (θ_tan_inv α) = α
  hθ_tan_inv_left : ∀ s, θ_tan_inv (θ_tan s) = s
  hθ_tan_inv_mono : StrictMono θ_tan_inv
  hθ_tan_inv_cont : Continuous θ_tan_inv
  hθ_tan_inv_shift : ∀ α, θ_tan_inv (α + 2 * π) = θ_tan_inv α + 1

noncomputable def ChordData.α_chord {g : ℝ → Plane} {L : ℝ} (D : ChordData g L) (s t : ℝ) : ℝ :=
  D.θ_tan s + (π / 2 - Real.arctan (inner ℝ (deriv g s) (g t - g s) / omega0 (deriv g s) (g t - g s)))

noncomputable def ChordData.u_lift {g : ℝ → Plane} {L : ℝ} (D : ChordData g L) (s t : ℝ) : ℝ :=
  D.θ_inv (D.α_chord s t)

noncomputable def ChordData.σ_plus {g : ℝ → Plane} {L : ℝ} (D : ChordData g L) (s : ℝ) : ℝ :=
  D.θ_inv (D.θ_tan s)

noncomputable def ChordData.σ_minus {g : ℝ → Plane} {L : ℝ} (D : ChordData g L) (s : ℝ) : ℝ :=
  D.θ_inv (D.θ_tan s + π)

noncomputable def ChordData.s_min {g : ℝ → Plane} {L : ℝ} (D : ChordData g L) (u : ℝ) : ℝ :=
  D.θ_tan_inv (D.θ_g u)

noncomputable def ChordData.s_max {g : ℝ → Plane} {L : ℝ} (D : ChordData g L) (u : ℝ) : ℝ :=
  D.θ_tan_inv (D.θ_g u + π)

noncomputable def ChordData.N_chord {g : ℝ → Plane} {L : ℝ} (D : ChordData g L) (s t : ℝ) : ℝ :=
  ‖g t - g s‖ / ‖g (D.u_lift s t)‖

lemma exists_chordData {g : ℝ → Plane} {L : ℝ} (hL : 0 < L)
    (hPer : Function.Periodic g 1) (hC2 : ContDiff ℝ 2 g)
    (hSpeed : ∀ s, ‖deriv g s‖ = L)
    (hW0 : ∀ s, 0 < w0 g s) (hK0 : ∀ s, 0 ≤ k0 g s)
    (hStrict : ∀ s t, s < t → t < s + 1 → inner ℝ (pvec g s) (g t) < 1) :
    Nonempty (ChordData g L) := by
  have hg_ne : ∀ s, g s ≠ 0 := fun s h0 => by
    have := hW0 s; rw [w0, h0, omega0] at this; simp at this
  have hC1_g : ContDiff ℝ 1 g := hC2.of_le (by norm_num)
  have hC1_g' : ContDiff ℝ 1 (deriv g) := contDiff_deriv_of_contDiff_two hC2
  -- 1. Polar angle θ_g
  let ug : ℝ → Plane := fun s => (1 / ‖g s‖) • g s
  have hC1_ug : ContDiff ℝ 1 ug :=
    (contDiff_const.div (hC1_g.norm ℝ hg_ne) (fun s => norm_ne_zero_iff.mpr (hg_ne s))).smul hC1_g
  have hunit_ug : ∀ s, ‖ug s‖ = 1 := fun s => by
    simp [ug, norm_smul, inv_mul_cancel₀ (norm_ne_zero_iff.mpr (hg_ne s))]
  have hω_ug : ∀ s, omega0 (ug s) (deriv ug s) = w0 g s / ‖g s‖ ^ 2 := fun s => by
    have hdn : DifferentiableAt ℝ (fun t => 1 / ‖g t‖) s :=
      (differentiableAt_const (1 : ℝ)).div ((hC1_g.norm ℝ hg_ne).differentiable one_ne_zero s)
        (norm_ne_zero_iff.mpr (hg_ne s))
    have hdg : HasDerivAt g (deriv g s) s := (hC1_g.differentiable one_ne_zero s).hasDerivAt
    have hdu : HasDerivAt ug ((1 / ‖g s‖) • deriv g s + deriv (fun t => 1 / ‖g t‖) s • g s) s :=
      hdn.hasDerivAt.smul hdg
    rw [hdu.deriv]
    simp only [ug, omega0_smul_left, omega0_add_right, omega0_smul_right, omega0_self, mul_zero,
      add_zero, w0]
    ring
  obtain ⟨θ_g, hθ_g_d, hθ_g_u⟩ := unit_curve_angle_lift hC1_ug hunit_ug
  have hθ_g_deriv : ∀ s, HasDerivAt θ_g (w0 g s / ‖g s‖ ^ 2) s := fun s => by
    rw [← hω_ug s]; exact hθ_g_d s
  have hθ_g_eq : ∀ s, g s = ‖g s‖ • mkPlane (Real.cos (θ_g s)) (Real.sin (θ_g s)) := fun s => by
    have h1 := congrArg (‖g s‖ • ·) (hθ_g_u s)
    simpa [ug, smul_smul, mul_inv_cancel₀ (norm_ne_zero_iff.mpr (hg_ne s))] using h1
  have hθ_g_mono : StrictMono θ_g := strictMono_of_deriv_pos fun s => by
    rw [(hθ_g_deriv s).deriv]
    exact div_pos (hW0 s) (sq_pos_of_pos (norm_pos_iff.mpr (hg_ne s)))
  have hθ_g_cont : Continuous θ_g := continuous_iff_continuousAt.mpr fun s => (hθ_g_deriv s).continuousAt
  have hωg_cont : Continuous (fun s => w0 g s / ‖g s‖ ^ 2) := by
    have h0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp hC1_g.continuous
    have h1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp hC1_g.continuous
    have hd0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp hC1_g'.continuous
    have hd1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp hC1_g'.continuous
    exact ((h0.mul hd1).sub (h1.mul hd0)).div (hC1_g.continuous.norm.pow 2)
      (fun s => pow_ne_zero 2 (norm_ne_zero_iff.mpr (hg_ne s)))
  have hωg_per : Function.Periodic (fun s => w0 g s / ‖g s‖ ^ 2) 1 := fun s => by
    simp only [w0, hPer s, periodic_deriv hPer s]
  have hθ_g_shift : ∀ s, θ_g (s + 1) = θ_g s + 2 * π := fun s => by
    have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt
      (fun x _ => hθ_g_deriv x) (hωg_cont.intervalIntegrable s (s + 1))
    have hper_int : ∫ x in s..(s + 1), w0 g x / ‖g x‖ ^ 2 = ∫ x in (0:ℝ)..1, w0 g x / ‖g x‖ ^ 2 := by
      simpa using hωg_per.intervalIntegral_add_eq s 0
    have h2pi := polar_angle_integral_eq_two_pi hPer hC2 hW0 hStrict
    linarith
  obtain ⟨θ_inv, hθ_inv_right, hθ_inv_left, hθ_inv_mono, hθ_inv_cont, hθ_inv_shift⟩ :=
    strictMono_shift_inv (by positivity : (0:ℝ) < 2 * π) hθ_g_cont hθ_g_mono hθ_g_shift
  have hθ_inv_deriv : ∀ α, HasDerivAt θ_inv (‖g (θ_inv α)‖ ^ 2 / w0 g (θ_inv α)) α := fun α => by
    have hne : w0 g (θ_inv α) / ‖g (θ_inv α)‖ ^ 2 ≠ 0 :=
      (div_pos (hW0 _) (sq_pos_of_pos (norm_pos_iff.mpr (hg_ne _)))).ne'
    have hd := (hθ_g_deriv (θ_inv α)).of_local_left_inverse hθ_inv_cont.continuousAt hne
      (Eventually.of_forall hθ_inv_right)
    convert hd using 1; field_simp [(hW0 _).ne', norm_ne_zero_iff.mpr (hg_ne _)]
  -- 2. Tangent angle θ_tan
  let ut : ℝ → Plane := fun s => (1 / L) • deriv g s
  have hC1_ut : ContDiff ℝ 1 ut := contDiff_const.smul (f := fun _ => (1 / L : ℝ)) hC1_g'
  have hunit_ut : ∀ s, ‖ut s‖ = 1 := fun s => by
    simp [ut, norm_smul, abs_of_pos hL, hSpeed s, inv_mul_cancel₀ hL.ne']
  have hω_ut : ∀ s, omega0 (ut s) (deriv ut s) = k0 g s / L ^ 2 := fun s => by
    have hdu : HasDerivAt ut ((1 / L) • deriv (deriv g) s) s :=
      (hC1_g'.differentiable one_ne_zero s).hasDerivAt.const_smul (1 / L)
    rw [hdu.deriv]; simp only [ut, omega0_smul_left, omega0_smul_right, k0]; ring
  obtain ⟨θ_tan, hθ_tan_d, hθ_tan_u⟩ := unit_curve_angle_lift hC1_ut hunit_ut
  have hθ_tan_deriv : ∀ s, HasDerivAt θ_tan (k0 g s / L ^ 2) s := fun s => by
    rw [← hω_ut s]; exact hθ_tan_d s
  have hθ_tan_eq : ∀ s, deriv g s = L • mkPlane (Real.cos (θ_tan s)) (Real.sin (θ_tan s)) := fun s => by
    have h1 := congrArg (L • ·) (hθ_tan_u s)
    simpa [ut, smul_smul, mul_inv_cancel₀ hL.ne'] using h1
  have hθ_tan_mono_weak : Monotone θ_tan := monotone_of_deriv_nonneg
    (fun s => (hθ_tan_deriv s).differentiableAt) fun s => by
      rw [(hθ_tan_deriv s).deriv]; exact div_nonneg (hK0 s) (sq_nonneg L)
  have hθ_tan_cont : Continuous θ_tan := continuous_iff_continuousAt.mpr fun s => (hθ_tan_deriv s).continuousAt
  have hωt_cont : Continuous (fun s => k0 g s / L ^ 2) := by
    have h0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp hC1_g'.continuous
    have h1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp hC1_g'.continuous
    have hd0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp (continuous_deriv_of_contDiff_one hC1_g')
    have hd1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp (continuous_deriv_of_contDiff_one hC1_g')
    exact ((h0.mul hd1).sub (h1.mul hd0)).div_const (L ^ 2)
  have hωt_per : Function.Periodic (fun s => k0 g s / L ^ 2) 1 := fun s => by
    simp only [k0, periodic_deriv hPer s, periodic_deriv (periodic_deriv hPer) s]
  have hθ_tan_shift : ∀ s, θ_tan (s + 1) = θ_tan s + 2 * π := fun s => by
    have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt
      (fun x _ => hθ_tan_deriv x) (hωt_cont.intervalIntegrable s (s + 1))
    have hper_int : ∫ x in s..(s + 1), k0 g x / L ^ 2 = ∫ x in (0:ℝ)..1, k0 g x / L ^ 2 := by
      simpa using hωt_per.intervalIntegral_add_eq s 0
    have h2pi := turning_angle_integral_eq_two_pi hL hPer hC2 hSpeed hW0 hK0 hStrict
    linarith
  -- Strict monotonicity of θ_tan from hStrict (no flat segments!)
  have hθ_tan_mono : StrictMono θ_tan := by
    intro a b hab
    rcases lt_or_eq_of_le (hθ_tan_mono_weak hab.le) with hlt | heq
    · exact hlt
    · exfalso
      -- Pick b' = min b (a + 1/2) so a < b' < a + 1 and θ_tan is constant on [a, b']
      set b' := min b (a + 1 / 2)
      have hab' : a < b' := lt_min hab (by linarith)
      have hb'a1 : b' < a + 1 := lt_of_le_of_lt (min_le_right _ _) (by linarith)
      have hθ_const : ∀ x ∈ Icc a b', θ_tan x = θ_tan a := fun x hx =>
        le_antisymm ((hθ_tan_mono_weak (hx.2.trans (min_le_left _ _))).trans heq.symm.le)
          (hθ_tan_mono_weak hx.1)
      have hg'_const : ∀ x ∈ Icc a b', deriv g x = deriv g a := fun x hx => by
        rw [hθ_tan_eq x, hθ_tan_eq a, hθ_const x hx]
      have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt
        (fun x _ => (hC2.differentiable (by norm_num) x).hasDerivAt)
        (hC1_g'.continuous.intervalIntegrable a b')
      have hint_eq : ∫ x in a..b', deriv g x = (b' - a) • deriv g a := by
        have hcongr : ∫ x in a..b', deriv g x = ∫ _ in a..b', deriv g a :=
          intervalIntegral.integral_congr fun x hx => by
            rw [Set.uIcc_of_le hab'.le] at hx; exact hg'_const x hx
        rw [hcongr, intervalIntegral.integral_const]
      have hg_diff : g b' - g a = (b' - a) • deriv g a := by rw [← hftc, hint_eq]
      have hinner := congrArg (inner ℝ (pvec g a)) hg_diff
      rw [inner_sub_right, inner_pvec_self g a (hW0 a).ne', real_inner_smul_right,
        inner_pvec_deriv, mul_zero] at hinner
      have hstrict := hStrict a b' hab' hb'a1
      linarith
  obtain ⟨θ_tan_inv, hθ_ti_right, hθ_ti_left, hθ_ti_mono, hθ_ti_cont, hθ_ti_shift⟩ :=
    strictMono_shift_inv (by positivity : (0:ℝ) < 2 * π) hθ_tan_cont hθ_tan_mono hθ_tan_shift
  exact ⟨{
    θ_g, θ_inv, θ_tan, θ_tan_inv,
    hθ_g_deriv, hθ_g_eq, hθ_g_mono, hθ_g_shift,
    hθ_inv_right, hθ_inv_left, hθ_inv_mono, hθ_inv_cont, hθ_inv_shift, hθ_inv_deriv,
    hθ_tan_deriv, hθ_tan_eq, hθ_tan_mono, hθ_tan_shift,
    hθ_tan_inv_right := hθ_ti_right, hθ_tan_inv_left := hθ_ti_left,
    hθ_tan_inv_mono := hθ_ti_mono, hθ_tan_inv_cont := hθ_ti_cont,
    hθ_tan_inv_shift := hθ_ti_shift
  }⟩

namespace ChordData

variable {g : ℝ → Plane} {L : ℝ} (D : ChordData g L)

lemma α_chord_bounds (hpos : 0 < omega0 (deriv g s) (g t - g s)) :
    D.θ_tan s < D.α_chord s t ∧ D.α_chord s t < D.θ_tan s + π := by
  have _ := hpos
  have h1 := Real.neg_pi_div_two_lt_arctan (inner ℝ (deriv g s) (g t - g s) / omega0 (deriv g s) (g t - g s))
  have h2 := Real.arctan_lt_pi_div_two (inner ℝ (deriv g s) (g t - g s) / omega0 (deriv g s) (g t - g s))
  dsimp only [α_chord]; constructor <;> linarith

lemma u_lift_bounds (hpos : 0 < omega0 (deriv g s) (g t - g s)) :
    D.σ_plus s < D.u_lift s t ∧ D.u_lift s t < D.σ_minus s := by
  have ⟨h1, h2⟩ := D.α_chord_bounds hpos
  exact ⟨D.hθ_inv_mono h1, D.hθ_inv_mono h2⟩

lemma α_chord_unit_eq (hL : 0 < L) (hpos : 0 < omega0 (deriv g s) (g t - g s)) :
    (1 / ‖g t - g s‖) • (g t - g s) = mkPlane (Real.cos (D.α_chord s t)) (Real.sin (D.α_chord s t)) := by
  set v := g t - g s
  set x1 := inner ℝ (deriv g s) v / L
  set x2 := omega0 (deriv g s) v / L
  have hx2_pos : 0 < x2 := div_pos hpos hL
  set r := inner ℝ (deriv g s) v / omega0 (deriv g s) v
  have hr_eq : r = x1 / x2 := by dsimp [r, x1, x2]; field_simp [hL.ne', hpos.ne']
  -- Orthonormal expansion of v in basis {u_tan, Jrot u_tan}
  have he1 : mkPlane (Real.cos (D.θ_tan s)) (Real.sin (D.θ_tan s)) = (1 / L) • deriv g s := by
    rw [D.hθ_tan_eq s, smul_smul, one_div_mul_cancel hL.ne', one_smul]
  have hx1_eq : x1 = Real.cos (D.θ_tan s) * v 0 + Real.sin (D.θ_tan s) * v 1 := by
    have h := congrArg (fun u => inner ℝ u v) he1
    rw [real_inner_smul_left, inner_plane] at h
    simp only [mkPlane_zero, mkPlane_one] at h
    dsimp [x1]; rw [← one_div_mul_eq_div]; linarith
  have hx2_eq : x2 = -Real.sin (D.θ_tan s) * v 0 + Real.cos (D.θ_tan s) * v 1 := by
    have h := congrArg (fun u => omega0 u v) he1
    rw [omega0_smul_left] at h
    simp only [omega0, mkPlane_zero, mkPlane_one] at h
    dsimp [x2]; rw [← one_div_mul_eq_div, omega0]; linarith
  have hnorm_sq : x1 ^ 2 + x2 ^ 2 = ‖v‖ ^ 2 := by
    rw [hx1_eq, hx2_eq, norm_sq_plane]
    have hcs := Real.cos_sq_add_sin_sq (D.θ_tan s)
    nlinarith [sq_nonneg (v 0), sq_nonneg (v 1)]
  have hv_pos : 0 < ‖v‖ := by
    have hsq_pos : 0 < ‖v‖ ^ 2 := by rw [← hnorm_sq]; positivity
    nlinarith [norm_nonneg v]
  have hsqrt_eq : Real.sqrt (1 + r ^ 2) = ‖v‖ / x2 := by
    have h1 : 1 + r ^ 2 = (‖v‖ / x2) ^ 2 := by
      have hne : x2 ≠ 0 := hx2_pos.ne'
      calc 1 + r ^ 2 = 1 + (x1 / x2) ^ 2 := by rw [hr_eq]
        _ = (x1 ^ 2 + x2 ^ 2) / x2 ^ 2 := by field_simp [hne]; ring
        _ = ‖v‖ ^ 2 / x2 ^ 2 := by rw [hnorm_sq]
        _ = (‖v‖ / x2) ^ 2 := (div_pow ‖v‖ x2 2).symm
    rw [h1, Real.sqrt_sq (div_pos hv_pos hx2_pos).le]
  have hcos_φ : Real.cos (π / 2 - Real.arctan r) = x1 / ‖v‖ := by
    rw [Real.cos_pi_div_two_sub, Real.sin_arctan, hsqrt_eq, hr_eq]
    field_simp [hx2_pos.ne', hv_pos.ne']
  have hsin_φ : Real.sin (π / 2 - Real.arctan r) = x2 / ‖v‖ := by
    rw [Real.sin_pi_div_two_sub, Real.cos_arctan, hsqrt_eq]
    field_simp [hx2_pos.ne', hv_pos.ne']
  have hα_eq : D.α_chord s t = D.θ_tan s + (π / 2 - Real.arctan r) := rfl
  have hcs := Real.cos_sq_add_sin_sq (D.θ_tan s)
  apply plane_ext
  · simp only [PiLp.smul_apply, smul_eq_mul, mkPlane_zero, hα_eq, Real.cos_add, hcos_φ, hsin_φ]
    rw [hx1_eq, hx2_eq]
    field_simp [hv_pos.ne']
    have halg : Real.cos (D.θ_tan s) * (Real.cos (D.θ_tan s) * v 0 + Real.sin (D.θ_tan s) * v 1) -
        Real.sin (D.θ_tan s) * (-Real.sin (D.θ_tan s) * v 0 + Real.cos (D.θ_tan s) * v 1) =
        (Real.cos (D.θ_tan s) ^ 2 + Real.sin (D.θ_tan s) ^ 2) * v 0 := by ring
    rw [hcs, one_mul] at halg
    linarith
  · simp only [PiLp.smul_apply, smul_eq_mul, mkPlane_one, hα_eq, Real.sin_add, hcos_φ, hsin_φ]
    rw [hx1_eq, hx2_eq]
    field_simp [hv_pos.ne']
    have halg : Real.sin (D.θ_tan s) * (Real.cos (D.θ_tan s) * v 0 + Real.sin (D.θ_tan s) * v 1) +
        Real.cos (D.θ_tan s) * (-Real.sin (D.θ_tan s) * v 0 + Real.cos (D.θ_tan s) * v 1) =
        (Real.cos (D.θ_tan s) ^ 2 + Real.sin (D.θ_tan s) ^ 2) * v 1 := by ring
    rw [hcs, one_mul] at halg
    linarith

lemma chord_eq_N_smul_g_u_lift (hL : 0 < L) (hW0 : ∀ x, 0 < w0 g x)
    (hpos : 0 < omega0 (deriv g s) (g t - g s)) :
    0 < D.N_chord s t ∧ g t - g s = D.N_chord s t • g (D.u_lift s t) := by
  have hg_ne : ∀ x, g x ≠ 0 := fun x h0 => by
    have := hW0 x; rw [w0, h0, omega0] at this; simp at this
  have hv_ne : g t - g s ≠ 0 := fun h0 => by rw [h0, omega0] at hpos; simp at hpos
  have hv_pos : 0 < ‖g t - g s‖ := norm_pos_iff.mpr hv_ne
  have hgu_pos : 0 < ‖g (D.u_lift s t)‖ := norm_pos_iff.mpr (hg_ne _)
  refine ⟨div_pos hv_pos hgu_pos, ?_⟩
  have hunit := D.α_chord_unit_eq hL hpos
  have hgu := D.hθ_g_eq (D.u_lift s t)
  rw [show D.θ_g (D.u_lift s t) = D.α_chord s t from D.hθ_inv_right _] at hgu
  rw [← hunit] at hgu
  have h1 := congrArg (D.N_chord s t • ·) hgu
  dsimp only [N_chord] at h1 ⊢
  rw [smul_smul, smul_smul] at h1
  have hfac : (‖g t - g s‖ / ‖g (D.u_lift s t)‖) * ‖g (D.u_lift s t)‖ * (1 / ‖g t - g s‖) = 1 := by
    field_simp [hv_pos.ne', hgu_pos.ne']
  rw [hfac, one_smul] at h1
  exact h1.symm

lemma u_lift_shift (hPer : Function.Periodic g 1) (s t : ℝ) :
    D.u_lift (s + 1) (t + 1) = D.u_lift s t + 1 := by
  have hg' : deriv g (s + 1) = deriv g s := periodic_deriv hPer s
  dsimp only [u_lift, α_chord]
  rw [D.hθ_tan_shift s, hg', hPer s, hPer t]
  have heq : D.θ_tan s + 2 * π +
      (π / 2 - Real.arctan (inner ℝ (deriv g s) (g t - g s) / omega0 (deriv g s) (g t - g s))) =
      (D.θ_tan s + (π / 2 - Real.arctan (inner ℝ (deriv g s) (g t - g s) / omega0 (deriv g s) (g t - g s)))) + 2 * π := by
    ring
  rw [heq, D.hθ_inv_shift]

lemma u_lift_compat (hL : 0 < L) (hPer : Function.Periodic g 1) (hW0 : ∀ x, 0 < w0 g x)
    {N σ : Plane → ℝ} (hNσ : ∀ v, v ≠ 0 → 0 < N v ∧ v = N v • g (σ v))
    {s t : ℝ} (hpos : 0 < omega0 (deriv g s) (g t - g s)) :
    ∃ m : ℤ, D.u_lift s t = σ (g t - g s) + m ∧
      g (σ (g t - g s)) = g (D.u_lift s t) ∧
      deriv g (σ (g t - g s)) = deriv g (D.u_lift s t) ∧
      pvec g (σ (g t - g s)) = pvec g (D.u_lift s t) ∧
      cCoeff g (σ (g t - g s)) = cCoeff g (D.u_lift s t) ∧
      N (g t - g s) = D.N_chord s t := by
  have hv_ne : g t - g s ≠ 0 := fun h0 => by rw [h0, omega0] at hpos; simp at hpos
  have ⟨hN_pos, hN_eq⟩ := hNσ (g t - g s) hv_ne
  have ⟨hNc_pos, hNc_eq⟩ := D.chord_eq_N_smul_g_u_lift hL hW0 hpos
  have hg_ne : ∀ x, g x ≠ 0 := fun x h0 => by
    have := hW0 x; rw [w0, h0, omega0] at this; simp at this
  -- Compare unit directions of g (u_lift s t) and g (σ (g t - g s))
  have hunit_eq : mkPlane (Real.cos (D.θ_g (D.u_lift s t))) (Real.sin (D.θ_g (D.u_lift s t))) =
      mkPlane (Real.cos (D.θ_g (σ (g t - g s)))) (Real.sin (D.θ_g (σ (g t - g s)))) := by
    have hnorm1 : ‖g t - g s‖ = D.N_chord s t * ‖g (D.u_lift s t)‖ := by
      conv_lhs => rw [hNc_eq]
      rw [norm_smul, Real.norm_of_nonneg hNc_pos.le]
    have hnorm2 : ‖g t - g s‖ = N (g t - g s) * ‖g (σ (g t - g s))‖ := by
      conv_lhs => rw [hN_eq]
      rw [norm_smul, Real.norm_of_nonneg hN_pos.le]
    have h1 := D.hθ_g_eq (D.u_lift s t)
    have h2 := D.hθ_g_eq (σ (g t - g s))
    rw [h1, smul_smul] at hNc_eq
    rw [h2, smul_smul] at hN_eq
    rw [← hnorm1] at hNc_eq
    rw [← hnorm2] at hN_eq
    have heq := hNc_eq.symm.trans hN_eq
    have hmul := congrArg ((1 / ‖g t - g s‖) • ·) heq
    simpa [smul_smul, inv_mul_cancel₀ (norm_ne_zero_iff.mpr hv_ne)] using hmul
  have hcos : Real.cos (D.θ_g (D.u_lift s t)) = Real.cos (D.θ_g (σ (g t - g s))) :=
    congrArg (fun v : Plane => v 0) hunit_eq
  have hsin : Real.sin (D.θ_g (D.u_lift s t)) = Real.sin (D.θ_g (σ (g t - g s))) :=
    congrArg (fun v : Plane => v 1) hunit_eq
  have hcexp : Complex.exp ((D.θ_g (D.u_lift s t) - D.θ_g (σ (g t - g s)) : ℝ) * Complex.I) = 1 := by
    rw [Complex.exp_mul_I, ← Complex.ofReal_cos, ← Complex.ofReal_sin]
    have hc : Real.cos (D.θ_g (D.u_lift s t) - D.θ_g (σ (g t - g s))) = 1 := by
      rw [Real.cos_sub, hcos, hsin, ← sq, ← sq, Real.cos_sq_add_sin_sq]
    have hs : Real.sin (D.θ_g (D.u_lift s t) - D.θ_g (σ (g t - g s))) = 0 := by
      rw [Real.sin_sub, hcos, hsin]; ring
    rw [hc, hs]; simp
  obtain ⟨m, hm⟩ := Complex.exp_eq_one_iff.mp hcexp
  have hm_real : D.θ_g (D.u_lift s t) = D.θ_g (σ (g t - g s)) + (m : ℝ) * (2 * π) := by
    have := congrArg Complex.im hm; simp at this; linarith
  have hu_eq : D.u_lift s t = σ (g t - g s) + m := by
    have hsh := shift_add_int D.hθ_g_shift m (σ (g t - g s))
    exact D.hθ_g_mono.injective (hm_real.trans hsh.symm)
  have hg_eq : g (σ (g t - g s)) = g (D.u_lift s t) := by
    rw [hu_eq, periodic_add_int hPer m]
  have hg'_eq : deriv g (σ (g t - g s)) = deriv g (D.u_lift s t) := by
    rw [hu_eq, periodic_add_int (periodic_deriv hPer) m]
  have hg''_eq : deriv (deriv g) (σ (g t - g s)) = deriv (deriv g) (D.u_lift s t) := by
    rw [hu_eq, periodic_add_int (periodic_deriv (periodic_deriv hPer)) m]
  have hw0_eq : w0 g (σ (g t - g s)) = w0 g (D.u_lift s t) := by simp only [w0, hg_eq, hg'_eq]
  have hk0_eq : k0 g (σ (g t - g s)) = k0 g (D.u_lift s t) := by simp only [k0, hg'_eq, hg''_eq]
  have hp_eq : pvec g (σ (g t - g s)) = pvec g (D.u_lift s t) := by simp only [pvec, hw0_eq, hg'_eq]
  have hc_eq : cCoeff g (σ (g t - g s)) = cCoeff g (D.u_lift s t) := by simp only [cCoeff, hk0_eq, hw0_eq]
  have hN_eq' : N (g t - g s) = D.N_chord s t := by
    have hnorm1 : ‖g t - g s‖ = D.N_chord s t * ‖g (D.u_lift s t)‖ := by
      conv_lhs => rw [hNc_eq]
      rw [norm_smul, Real.norm_of_nonneg hNc_pos.le]
    have hnorm2 : ‖g t - g s‖ = N (g t - g s) * ‖g (D.u_lift s t)‖ := by
      conv_lhs => rw [hN_eq]
      rw [hg_eq, norm_smul, Real.norm_of_nonneg hN_pos.le]
    have hgu_pos : 0 < ‖g (D.u_lift s t)‖ := norm_pos_iff.mpr (hg_ne _)
    nlinarith
  exact ⟨m, hu_eq, hg_eq, hg'_eq, hp_eq, hc_eq, hN_eq'⟩

lemma differentiableAt_u_lift (hC2 : ContDiff ℝ 2 g) {p : ℝ × ℝ}
    (hpos : 0 < omega0 (deriv g p.1) (g p.2 - g p.1)) :
    DifferentiableAt ℝ (fun q : ℝ × ℝ => D.u_lift q.1 q.2) p := by
  have hg_diff : Differentiable ℝ g := hC2.differentiable (by norm_num)
  have hg'_diff : Differentiable ℝ (deriv g) := (contDiff_deriv_of_contDiff_two hC2).differentiable one_ne_zero
  have hθt_diff : Differentiable ℝ D.θ_tan := fun x => (D.hθ_tan_deriv x).differentiableAt
  have hθi_diff : Differentiable ℝ D.θ_inv := fun x => (D.hθ_inv_deriv x).differentiableAt
  have hp1 : DifferentiableAt ℝ (fun q : ℝ × ℝ => q.1) p := differentiableAt_fst
  have hp2 : DifferentiableAt ℝ (fun q : ℝ × ℝ => q.2) p := differentiableAt_snd
  have hgs : DifferentiableAt ℝ (fun q : ℝ × ℝ => g q.1) p := (hg_diff p.1).comp p hp1
  have hgt : DifferentiableAt ℝ (fun q : ℝ × ℝ => g q.2) p := (hg_diff p.2).comp p hp2
  have hv : DifferentiableAt ℝ (fun q : ℝ × ℝ => g q.2 - g q.1) p := hgt.sub hgs
  have hg's : DifferentiableAt ℝ (fun q : ℝ × ℝ => deriv g q.1) p := (hg'_diff p.1).comp p hp1
  have hcoord : ∀ {f : ℝ × ℝ → Plane}, DifferentiableAt ℝ f p → ∀ i : Fin 2,
      DifferentiableAt ℝ (fun q => f q i) p := fun hf i =>
    ((EuclideanSpace.proj (𝕜 := ℝ) i).differentiableAt).comp p hf
  have hnum : DifferentiableAt ℝ (fun q : ℝ × ℝ => inner ℝ (deriv g q.1) (g q.2 - g q.1)) p := by
    have heq : (fun q : ℝ × ℝ => inner ℝ (deriv g q.1) (g q.2 - g q.1)) =
        fun q => deriv g q.1 0 * (g q.2 - g q.1) 0 + deriv g q.1 1 * (g q.2 - g q.1) 1 := by
      funext q; exact inner_plane _ _
    rw [heq]
    exact ((hcoord hg's 0).mul (hcoord hv 0)).add ((hcoord hg's 1).mul (hcoord hv 1))
  have hden : DifferentiableAt ℝ (fun q : ℝ × ℝ => omega0 (deriv g q.1) (g q.2 - g q.1)) p := by
    have heq : (fun q : ℝ × ℝ => omega0 (deriv g q.1) (g q.2 - g q.1)) =
        fun q => deriv g q.1 0 * (g q.2 - g q.1) 1 - deriv g q.1 1 * (g q.2 - g q.1) 0 := by
      funext q; rfl
    rw [heq]
    exact ((hcoord hg's 0).mul (hcoord hv 1)).sub ((hcoord hg's 1).mul (hcoord hv 0))
  have hquot : DifferentiableAt ℝ (fun q : ℝ × ℝ =>
      inner ℝ (deriv g q.1) (g q.2 - g q.1) / omega0 (deriv g q.1) (g q.2 - g q.1)) p := by
    have heq : (fun q : ℝ × ℝ => inner ℝ (deriv g q.1) (g q.2 - g q.1) / omega0 (deriv g q.1) (g q.2 - g q.1)) =
        fun q => inner ℝ (deriv g q.1) (g q.2 - g q.1) * (omega0 (deriv g q.1) (g q.2 - g q.1))⁻¹ := by
      funext q; exact div_eq_mul_inv _ _
    rw [heq]
    exact hnum.mul (hden.inv hpos.ne')
  have hatan : DifferentiableAt ℝ (fun q : ℝ × ℝ =>
      Real.arctan (inner ℝ (deriv g q.1) (g q.2 - g q.1) / omega0 (deriv g q.1) (g q.2 - g q.1))) p :=
    (Real.hasDerivAt_arctan _).differentiableAt.comp p hquot
  have hα : DifferentiableAt ℝ (fun q : ℝ × ℝ => D.α_chord q.1 q.2) p :=
    ((hθt_diff p.1).comp p hp1).add ((differentiableAt_const (π / 2)).sub hatan)
  exact (hθi_diff (D.α_chord p.1 p.2)).comp p hα

lemma hasDerivAt_u_lift_right (hL : 0 < L) (hC2 : ContDiff ℝ 2 g) (hW0 : ∀ x, 0 < w0 g x)
    (hStrict : ∀ s t, s < t → t < s + 1 → inner ℝ (pvec g s) (g t) < 1)
    {s t : ℝ} (hst : s < t) (hts1 : t < s + 1) :
    HasDerivAt (fun y => D.u_lift s y)
      (omega0 (g (D.u_lift s t)) (deriv g t) / (D.N_chord s t * w0 g (D.u_lift s t))) t := by
  have hpos_all : ∀ s' t', s' < t' → t' < s' + 1 → 0 < omega0 (deriv g s') (g t' - g s') :=
    fun s' t' h1 h2 => omega0_deriv_chord_pos hW0 hStrict h1 h2
  have hpos := hpos_all s t hst hts1
  have hv_ne : g t - g s ≠ 0 := fun h0 => by rw [h0, omega0] at hpos; simp at hpos
  have hdiff_α : DifferentiableAt ℝ (fun y => D.α_chord s y) t := by
    have hu := (D.differentiableAt_u_lift hC2 (p := (s, t)) hpos).comp t
      ((differentiableAt_const s).prodMk (differentiableAt_id (𝕜 := ℝ)))
    have hθg : DifferentiableAt ℝ (fun y => D.θ_g (D.u_lift s y)) t :=
      (D.hθ_g_deriv (D.u_lift s t)).differentiableAt.comp t hu
    have heq : (fun y => D.θ_g (D.u_lift s y)) = fun y => D.α_chord s y := by
      funext y; exact D.hθ_inv_right _
    rwa [heq] at hθg
  have hev : ∀ᶠ y in 𝓝 t, (1 / ‖g y - g s‖) • (g y - g s) =
      mkPlane (Real.cos (D.α_chord s y)) (Real.sin (D.α_chord s y)) := by
    have hmem : Ioo s (s + 1) ∈ 𝓝 t := Ioo_mem_nhds hst hts1
    filter_upwards [hmem] with y hy
    exact D.α_chord_unit_eq hL (hpos_all s y hy.1 hy.2)
  have hw_deriv : HasDerivAt (fun y => g y - g s) (deriv g t) t :=
    ((hC2.differentiable (by norm_num) t).hasDerivAt).sub_const (g s)
  have hα' := hasDerivAt_angle_of_unit_eq hw_deriv hv_ne hdiff_α.hasDerivAt hev
  have hα_deriv : HasDerivAt (fun y => D.α_chord s y) (omega0 (g t - g s) (deriv g t) / ‖g t - g s‖ ^ 2) t := by
    rw [← hα']; exact hdiff_α.hasDerivAt
  have hu_deriv := (D.hθ_inv_deriv (D.α_chord s t)).comp t hα_deriv
  have ⟨hNc_pos, hNc_eq⟩ := D.chord_eq_N_smul_g_u_lift hL hW0 hpos
  have hg_ne : g (D.u_lift s t) ≠ 0 := fun h0 => by
    have := hW0 (D.u_lift s t); rw [w0, h0, omega0] at this; simp at this
  refine hu_deriv.congr_deriv ?_
  have hnorm_sq : ‖g t - g s‖ ^ 2 = D.N_chord s t ^ 2 * ‖g (D.u_lift s t)‖ ^ 2 := by
    conv_lhs => rw [hNc_eq]
    rw [norm_smul, Real.norm_of_nonneg hNc_pos.le, mul_pow]
  rw [hnorm_sq, hNc_eq, omega0_smul_left]
  change ‖g (D.u_lift s t)‖ ^ 2 / w0 g (D.u_lift s t) *
      (D.N_chord s t * omega0 (g (D.u_lift s t)) (deriv g t) / (D.N_chord s t ^ 2 * ‖g (D.u_lift s t)‖ ^ 2)) =
    omega0 (g (D.u_lift s t)) (deriv g t) / (D.N_chord s t * w0 g (D.u_lift s t))
  have h1 : w0 g (D.u_lift s t) ≠ 0 := (hW0 _).ne'
  have h2 : ‖g (D.u_lift s t)‖ ≠ 0 := norm_ne_zero_iff.mpr hg_ne
  have h3 : D.N_chord s t ≠ 0 := hNc_pos.ne'
  field_simp [h1, h2, h3]

lemma hasDerivAt_u_lift_left (hL : 0 < L) (hC2 : ContDiff ℝ 2 g) (hW0 : ∀ x, 0 < w0 g x)
    (hStrict : ∀ s t, s < t → t < s + 1 → inner ℝ (pvec g s) (g t) < 1)
    {s t : ℝ} (hst : s < t) (hts1 : t < s + 1) :
    HasDerivAt (fun x => D.u_lift x t)
      (-omega0 (g (D.u_lift s t)) (deriv g s) / (D.N_chord s t * w0 g (D.u_lift s t))) s := by
  have hpos_all : ∀ s' t', s' < t' → t' < s' + 1 → 0 < omega0 (deriv g s') (g t' - g s') :=
    fun s' t' h1 h2 => omega0_deriv_chord_pos hW0 hStrict h1 h2
  have hpos := hpos_all s t hst hts1
  have hv_ne : g t - g s ≠ 0 := fun h0 => by rw [h0, omega0] at hpos; simp at hpos
  have hdiff_α : DifferentiableAt ℝ (fun x => D.α_chord x t) s := by
    have hu := (D.differentiableAt_u_lift hC2 (p := (s, t)) hpos).comp s
      ((differentiableAt_id (𝕜 := ℝ)).prodMk (differentiableAt_const t))
    have hθg : DifferentiableAt ℝ (fun x => D.θ_g (D.u_lift x t)) s :=
      (D.hθ_g_deriv (D.u_lift s t)).differentiableAt.comp s hu
    have heq : (fun x => D.θ_g (D.u_lift x t)) = fun x => D.α_chord x t := by
      funext x; exact D.hθ_inv_right _
    rwa [heq] at hθg
  have hev : ∀ᶠ x in 𝓝 s, (1 / ‖g t - g x‖) • (g t - g x) =
      mkPlane (Real.cos (D.α_chord x t)) (Real.sin (D.α_chord x t)) := by
    have hmem : Ioo (t - 1) t ∈ 𝓝 s := Ioo_mem_nhds (by linarith) hst
    filter_upwards [hmem] with x hx
    exact D.α_chord_unit_eq hL (hpos_all x t hx.2 (by linarith [hx.1]))
  have hw_deriv : HasDerivAt (fun x => g t - g x) (-deriv g s) s :=
    ((hC2.differentiable (by norm_num) s).hasDerivAt).const_sub (g t)
  have hα' := hasDerivAt_angle_of_unit_eq hw_deriv hv_ne hdiff_α.hasDerivAt hev
  have hα_deriv : HasDerivAt (fun x => D.α_chord x t) (omega0 (g t - g s) (-deriv g s) / ‖g t - g s‖ ^ 2) s := by
    rw [← hα']; exact hdiff_α.hasDerivAt
  have hu_deriv := (D.hθ_inv_deriv (D.α_chord s t)).comp s hα_deriv
  have ⟨hNc_pos, hNc_eq⟩ := D.chord_eq_N_smul_g_u_lift hL hW0 hpos
  have hg_ne : g (D.u_lift s t) ≠ 0 := fun h0 => by
    have := hW0 (D.u_lift s t); rw [w0, h0, omega0] at this; simp at this
  refine hu_deriv.congr_deriv ?_
  have hnorm_sq : ‖g t - g s‖ ^ 2 = D.N_chord s t ^ 2 * ‖g (D.u_lift s t)‖ ^ 2 := by
    conv_lhs => rw [hNc_eq]
    rw [norm_smul, Real.norm_of_nonneg hNc_pos.le, mul_pow]
  have hneg : omega0 (g t - g s) (-deriv g s) = -omega0 (g t - g s) (deriv g s) := by
    simp [omega0]; ring
  rw [hneg, hnorm_sq, hNc_eq, omega0_smul_left]
  change ‖g (D.u_lift s t)‖ ^ 2 / w0 g (D.u_lift s t) *
      (-(D.N_chord s t * omega0 (g (D.u_lift s t)) (deriv g s)) / (D.N_chord s t ^ 2 * ‖g (D.u_lift s t)‖ ^ 2)) =
    -omega0 (g (D.u_lift s t)) (deriv g s) / (D.N_chord s t * w0 g (D.u_lift s t))
  have h1 : w0 g (D.u_lift s t) ≠ 0 := (hW0 _).ne'
  have h2 : ‖g (D.u_lift s t)‖ ≠ 0 := norm_ne_zero_iff.mpr hg_ne
  have h3 : D.N_chord s t ≠ 0 := hNc_pos.ne'
  field_simp [h1, h2, h3]

lemma hasFDerivAt_u_lift (hL : 0 < L) (hC2 : ContDiff ℝ 2 g) (hW0 : ∀ x, 0 < w0 g x)
    (hStrict : ∀ s t, s < t → t < s + 1 → inner ℝ (pvec g s) (g t) < 1)
    {p : ℝ × ℝ} (hp : p ∈ StripSet) :
    HasFDerivAt (fun q : ℝ × ℝ => D.u_lift q.1 q.2)
      ((-omega0 (g (D.u_lift p.1 p.2)) (deriv g p.1) / (D.N_chord p.1 p.2 * w0 g (D.u_lift p.1 p.2))) •
          ContinuousLinearMap.fst ℝ ℝ ℝ +
       (omega0 (g (D.u_lift p.1 p.2)) (deriv g p.2) / (D.N_chord p.1 p.2 * w0 g (D.u_lift p.1 p.2))) •
          ContinuousLinearMap.snd ℝ ℝ ℝ) p := by
  have hpos := omega0_deriv_chord_pos hW0 hStrict hp.1 hp.2
  exact hasFDerivAt_prod_of_differentiableAt (D.differentiableAt_u_lift hC2 hpos)
    (D.hasDerivAt_u_lift_left hL hC2 hW0 hStrict hp.1 hp.2)
    (D.hasDerivAt_u_lift_right hL hC2 hW0 hStrict hp.1 hp.2)

/-! Boundary limits of `u_lift` along vertical and horizontal slices -/

lemma tendsto_u_lift_right_bot (hL : 0 < L) (hC2 : ContDiff ℝ 2 g)
    (hSpeed : ∀ s, ‖deriv g s‖ = L) (hW0 : ∀ s, 0 < w0 g s)
    (hStrict : ∀ s t, s < t → t < s + 1 → inner ℝ (pvec g s) (g t) < 1) (s : ℝ) :
    Tendsto (fun t => D.u_lift s t) (𝓝[>] s) (𝓝 (D.σ_plus s)) := by
  have hslope : Tendsto (fun t => (t - s)⁻¹ • (g t - g s)) (𝓝[>] s) (𝓝 (deriv g s)) :=
    ((hasDerivAt_iff_tendsto_slope.mp ((hC2.differentiable (by norm_num) s).hasDerivAt)).mono_left
      (nhdsWithin_mono s fun t ht => ne_of_gt ht))
  have hnum : Tendsto (fun t => inner ℝ (deriv g s) ((t - s)⁻¹ • (g t - g s))) (𝓝[>] s) (𝓝 (L ^ 2)) := by
    have h1 : Tendsto (fun t => inner ℝ (deriv g s) ((t - s)⁻¹ • (g t - g s))) (𝓝[>] s)
        (𝓝 (inner ℝ (deriv g s) (deriv g s))) :=
      (continuous_const.inner continuous_id).continuousAt.tendsto.comp hslope
    rwa [real_inner_self_eq_norm_sq, hSpeed s] at h1
  have hden_0 : Tendsto (fun t => omega0 (deriv g s) ((t - s)⁻¹ • (g t - g s))) (𝓝[>] s) (𝓝 0) := by
    have h1 : Tendsto (fun t => inner ℝ (Jrot (deriv g s)) ((t - s)⁻¹ • (g t - g s))) (𝓝[>] s)
        (𝓝 (inner ℝ (Jrot (deriv g s)) (deriv g s))) :=
      (continuous_const.inner continuous_id).continuousAt.tendsto.comp hslope
    simp_rw [inner_Jrot, omega0_self] at h1
    exact h1
  have hden_pos : ∀ᶠ t in 𝓝[>] s, 0 < omega0 (deriv g s) ((t - s)⁻¹ • (g t - g s)) := by
    filter_upwards [Ioo_mem_nhdsGT (by linarith : s < s + 1)] with t ht
    rw [omega0_smul_right]
    exact mul_pos (inv_pos.mpr (sub_pos.mpr ht.1)) (omega0_deriv_chord_pos hW0 hStrict ht.1 ht.2)
  have hden_nhds : Tendsto (fun t => omega0 (deriv g s) ((t - s)⁻¹ • (g t - g s))) (𝓝[>] s) (𝓝[>] 0) :=
    tendsto_nhdsWithin_iff.mpr ⟨hden_0, hden_pos⟩
  have hinv_top : Tendsto (fun t => (omega0 (deriv g s) ((t - s)⁻¹ • (g t - g s)))⁻¹) (𝓝[>] s) atTop :=
    tendsto_inv_nhdsGT_zero.comp hden_nhds
  have hquot_top : Tendsto (fun t => inner ℝ (deriv g s) (g t - g s) / omega0 (deriv g s) (g t - g s))
      (𝓝[>] s) atTop := by
    have hprod := Filter.Tendsto.pos_mul_atTop (sq_pos_of_pos hL) hnum hinv_top
    refine hprod.congr' ?_
    filter_upwards [self_mem_nhdsWithin] with t (ht : s < t)
    have hts : (t - s)⁻¹ ≠ 0 := inv_ne_zero (sub_pos.mpr ht).ne'
    rw [real_inner_smul_right, omega0_smul_right, ← div_eq_mul_inv, mul_div_mul_left _ _ hts]
  have hatan : Tendsto (fun t => Real.arctan (inner ℝ (deriv g s) (g t - g s) / omega0 (deriv g s) (g t - g s)))
      (𝓝[>] s) (𝓝 (π / 2)) :=
    (Real.tendsto_arctan_atTop.mono_right nhdsWithin_le_nhds).comp hquot_top
  have hα : Tendsto (fun t => D.α_chord s t) (𝓝[>] s) (𝓝 (D.θ_tan s)) := by
    have h1 : Tendsto (fun t => π / 2 - Real.arctan (inner ℝ (deriv g s) (g t - g s) / omega0 (deriv g s) (g t - g s)))
        (𝓝[>] s) (𝓝 (π / 2 - π / 2)) := tendsto_const_nhds.sub hatan
    have h2 : Tendsto (fun t => D.θ_tan s + (π / 2 - Real.arctan (inner ℝ (deriv g s) (g t - g s) / omega0 (deriv g s) (g t - g s))))
        (𝓝[>] s) (𝓝 (D.θ_tan s + (π / 2 - π / 2))) := tendsto_const_nhds.add h1
    simpa [α_chord] using h2
  exact (D.hθ_inv_cont.continuousAt.tendsto).comp hα

lemma tendsto_u_lift_right_top (hL : 0 < L) (hPer : Function.Periodic g 1) (hC2 : ContDiff ℝ 2 g)
    (hSpeed : ∀ s, ‖deriv g s‖ = L) (hW0 : ∀ s, 0 < w0 g s)
    (hStrict : ∀ s t, s < t → t < s + 1 → inner ℝ (pvec g s) (g t) < 1) (s : ℝ) :
    Tendsto (fun t => D.u_lift s t) (𝓝[<] (s + 1)) (𝓝 (D.σ_minus s)) := by
  have hg1 : g (s + 1) = g s := hPer s
  have hg'1 : deriv g (s + 1) = deriv g s := periodic_deriv hPer s
  have hslope : Tendsto (fun t => (t - (s + 1))⁻¹ • (g t - g (s + 1))) (𝓝[<] (s + 1)) (𝓝 (deriv g (s + 1))) :=
    ((hasDerivAt_iff_tendsto_slope.mp ((hC2.differentiable (by norm_num) (s + 1)).hasDerivAt)).mono_left
      (nhdsWithin_mono (s + 1) fun t ht => ne_of_lt ht))
  have hslope' : Tendsto (fun t => (s + 1 - t)⁻¹ • (g t - g s)) (𝓝[<] (s + 1)) (𝓝 (-deriv g s)) := by
    have hneg := hslope.neg
    rw [hg'1] at hneg
    refine hneg.congr' ?_
    filter_upwards [self_mem_nhdsWithin] with t (ht : t < s + 1)
    rw [hg1, ← neg_smul, show -(t - (s + 1))⁻¹ = (s + 1 - t)⁻¹ by
      field_simp [sub_ne_zero.mpr ht.ne, sub_ne_zero.mpr ht.ne']; ring]
  have hnum : Tendsto (fun t => inner ℝ (deriv g s) ((s + 1 - t)⁻¹ • (g t - g s))) (𝓝[<] (s + 1)) (𝓝 (-(L ^ 2))) := by
    have h1 := (Continuous.inner (𝕜 := ℝ) (continuous_const (y := deriv g s)) continuous_id').continuousAt.tendsto.comp hslope'
    have hval : inner ℝ (deriv g s) (-deriv g s) = -(L ^ 2) := by
      rw [inner_neg_right, real_inner_self_eq_norm_sq, hSpeed s]
    rw [hval] at h1
    exact h1
  have hden_0 : Tendsto (fun t => omega0 (deriv g s) ((s + 1 - t)⁻¹ • (g t - g s))) (𝓝[<] (s + 1)) (𝓝 0) := by
    have h1 := (Continuous.inner (𝕜 := ℝ) (continuous_const (y := Jrot (deriv g s))) continuous_id').continuousAt.tendsto.comp hslope'
    have h0 : inner ℝ (Jrot (deriv g s)) (-deriv g s) = 0 := by rw [inner_Jrot]; simp [omega0]; ring
    rw [h0] at h1
    exact h1.congr fun t => inner_Jrot (deriv g s) _
  have hden_pos : ∀ᶠ t in 𝓝[<] (s + 1), 0 < omega0 (deriv g s) ((s + 1 - t)⁻¹ • (g t - g s)) := by
    filter_upwards [Ioo_mem_nhdsLT (by linarith : s < s + 1)] with t ht
    rw [omega0_smul_right]
    exact mul_pos (inv_pos.mpr (sub_pos.mpr ht.2)) (omega0_deriv_chord_pos hW0 hStrict ht.1 ht.2)
  have hden_nhds : Tendsto (fun t => omega0 (deriv g s) ((s + 1 - t)⁻¹ • (g t - g s))) (𝓝[<] (s + 1)) (𝓝[>] 0) :=
    tendsto_nhdsWithin_iff.mpr ⟨hden_0, hden_pos⟩
  have hinv_top : Tendsto (fun t => (omega0 (deriv g s) ((s + 1 - t)⁻¹ • (g t - g s)))⁻¹) (𝓝[<] (s + 1)) atTop :=
    tendsto_inv_nhdsGT_zero.comp hden_nhds
  have hquot_bot : Tendsto (fun t => inner ℝ (deriv g s) (g t - g s) / omega0 (deriv g s) (g t - g s))
      (𝓝[<] (s + 1)) atBot := by
    have hprod := Filter.Tendsto.neg_mul_atTop (neg_lt_zero.mpr (sq_pos_of_pos hL)) hnum hinv_top
    refine hprod.congr' ?_
    filter_upwards [self_mem_nhdsWithin] with t (ht : t < s + 1)
    have hts : (s + 1 - t)⁻¹ ≠ 0 := inv_ne_zero (sub_pos.mpr ht).ne'
    rw [real_inner_smul_right, omega0_smul_right, ← div_eq_mul_inv, mul_div_mul_left _ _ hts]
  have hatan : Tendsto (fun t => Real.arctan (inner ℝ (deriv g s) (g t - g s) / omega0 (deriv g s) (g t - g s)))
      (𝓝[<] (s + 1)) (𝓝 (-(π / 2))) :=
    (Real.tendsto_arctan_atBot.mono_right nhdsWithin_le_nhds).comp hquot_bot
  have hα : Tendsto (fun t => D.α_chord s t) (𝓝[<] (s + 1)) (𝓝 (D.θ_tan s + π)) := by
    have h1 : Tendsto (fun t => π / 2 - Real.arctan (inner ℝ (deriv g s) (g t - g s) / omega0 (deriv g s) (g t - g s)))
        (𝓝[<] (s + 1)) (𝓝 (π / 2 - -(π / 2))) := tendsto_const_nhds.sub hatan
    have h := (tendsto_const_nhds (x := D.θ_tan s)).add h1
    have heq : D.θ_tan s + (π / 2 - -(π / 2)) = D.θ_tan s + π := by ring
    rw [heq] at h; exact h
  exact (D.hθ_inv_cont.continuousAt.tendsto).comp hα

lemma tendsto_u_lift_left_top (hL : 0 < L) (hC2 : ContDiff ℝ 2 g)
    (hSpeed : ∀ s, ‖deriv g s‖ = L) (hW0 : ∀ s, 0 < w0 g s)
    (hStrict : ∀ s t, s < t → t < s + 1 → inner ℝ (pvec g s) (g t) < 1) (t : ℝ) :
    Tendsto (fun s => D.u_lift s t) (𝓝[<] t) (𝓝 (D.σ_plus t)) := by
  -- Use g t - g s = (t - s) • ((g s - g t)/(s - t)) → deriv g t, while θ_tan s → θ_tan t!
  have hslope : Tendsto (fun s => (s - t)⁻¹ • (g s - g t)) (𝓝[<] t) (𝓝 (deriv g t)) :=
    ((hasDerivAt_iff_tendsto_slope.mp ((hC2.differentiable (by norm_num) t).hasDerivAt)).mono_left
      (nhdsWithin_mono t fun s hs => ne_of_lt hs))
  have hslope' : Tendsto (fun s => (t - s)⁻¹ • (g t - g s)) (𝓝[<] t) (𝓝 (deriv g t)) := by
    refine hslope.congr' ?_
    filter_upwards [self_mem_nhdsWithin] with s (hs : s < t)
    have h1 : (s - t)⁻¹ = -((t - s)⁻¹) := by field_simp [sub_ne_zero.mpr hs.ne, sub_ne_zero.mpr hs.ne']; ring
    rw [h1, neg_smul, ← smul_neg, neg_sub]
  have hg'_lim : Tendsto (fun s => deriv g s) (𝓝[<] t) (𝓝 (deriv g t)) :=
    ((contDiff_deriv_of_contDiff_two hC2).continuous.continuousAt.tendsto).mono_left nhdsWithin_le_nhds
  have hnum : Tendsto (fun s => inner ℝ (deriv g s) ((t - s)⁻¹ • (g t - g s))) (𝓝[<] t) (𝓝 (L ^ 2)) := by
    have h1 : Tendsto (fun s => inner ℝ (deriv g s) ((t - s)⁻¹ • (g t - g s))) (𝓝[<] t)
        (𝓝 (inner ℝ (deriv g t) (deriv g t))) :=
      (continuous_fst.inner continuous_snd).continuousAt.tendsto.comp (hg'_lim.prodMk_nhds hslope')
    rwa [real_inner_self_eq_norm_sq, hSpeed t] at h1
  have hden_0 : Tendsto (fun s => omega0 (deriv g s) ((t - s)⁻¹ • (g t - g s))) (𝓝[<] t) (𝓝 0) := by
    have hJ : Tendsto (fun s => Jrot (deriv g s)) (𝓝[<] t) (𝓝 (Jrot (deriv g t))) := by
      have hcontJ : Continuous Jrot := by
        let JCLM : Plane →L[ℝ] Plane :=
          LinearMap.toContinuousLinearMap ⟨⟨Jrot, Jrot_add⟩, fun c x => by simp [Jrot_smul]⟩
        exact JCLM.continuous
      exact hcontJ.continuousAt.tendsto.comp hg'_lim
    have h1 := (Continuous.inner (𝕜 := ℝ) continuous_fst continuous_snd).continuousAt.tendsto.comp (hJ.prodMk_nhds hslope')
    have h0 : inner ℝ (Jrot (deriv g t)) (deriv g t) = 0 := by rw [inner_Jrot, omega0_self]
    rw [h0] at h1
    exact h1.congr fun s => inner_Jrot (deriv g s) _
  have hden_pos : ∀ᶠ s in 𝓝[<] t, 0 < omega0 (deriv g s) ((t - s)⁻¹ • (g t - g s)) := by
    filter_upwards [Ioo_mem_nhdsLT (by linarith : t - 1 < t)] with s hs
    rw [omega0_smul_right]
    exact mul_pos (inv_pos.mpr (sub_pos.mpr hs.2)) (omega0_deriv_chord_pos hW0 hStrict hs.2 (by linarith [hs.1]))
  have hden_nhds : Tendsto (fun s => omega0 (deriv g s) ((t - s)⁻¹ • (g t - g s))) (𝓝[<] t) (𝓝[>] 0) :=
    tendsto_nhdsWithin_iff.mpr ⟨hden_0, hden_pos⟩
  have hinv_top : Tendsto (fun s => (omega0 (deriv g s) ((t - s)⁻¹ • (g t - g s)))⁻¹) (𝓝[<] t) atTop :=
    tendsto_inv_nhdsGT_zero.comp hden_nhds
  have hquot_top : Tendsto (fun s => inner ℝ (deriv g s) (g t - g s) / omega0 (deriv g s) (g t - g s))
      (𝓝[<] t) atTop := by
    have hprod := Filter.Tendsto.pos_mul_atTop (sq_pos_of_pos hL) hnum hinv_top
    refine hprod.congr' ?_
    filter_upwards [self_mem_nhdsWithin] with s (hs : s < t)
    have hts : (t - s)⁻¹ ≠ 0 := inv_ne_zero (sub_pos.mpr hs).ne'
    rw [real_inner_smul_right, omega0_smul_right, ← div_eq_mul_inv, mul_div_mul_left _ _ hts]
  have hatan : Tendsto (fun s => Real.arctan (inner ℝ (deriv g s) (g t - g s) / omega0 (deriv g s) (g t - g s)))
      (𝓝[<] t) (𝓝 (π / 2)) :=
    (Real.tendsto_arctan_atTop.mono_right nhdsWithin_le_nhds).comp hquot_top
  have hθt_lim : Tendsto D.θ_tan (𝓝[<] t) (𝓝 (D.θ_tan t)) :=
    ((D.hθ_tan_deriv t).continuousAt.tendsto).mono_left nhdsWithin_le_nhds
  have hα : Tendsto (fun s => D.α_chord s t) (𝓝[<] t) (𝓝 (D.θ_tan t)) := by
    have h1 : Tendsto (fun s => π / 2 - Real.arctan (inner ℝ (deriv g s) (g t - g s) / omega0 (deriv g s) (g t - g s)))
        (𝓝[<] t) (𝓝 (π / 2 - π / 2)) := tendsto_const_nhds.sub hatan
    have h := hθt_lim.add h1
    simpa [α_chord] using h
  exact (D.hθ_inv_cont.continuousAt.tendsto).comp hα

lemma tendsto_u_lift_left_bot (hL : 0 < L) (hPer : Function.Periodic g 1) (hC2 : ContDiff ℝ 2 g)
    (hSpeed : ∀ s, ‖deriv g s‖ = L) (hW0 : ∀ s, 0 < w0 g s)
    (hStrict : ∀ s t, s < t → t < s + 1 → inner ℝ (pvec g s) (g t) < 1) (t : ℝ) :
    Tendsto (fun s => D.u_lift s t) (𝓝[>] (t - 1)) (𝓝 (D.σ_minus t - 1)) := by
  have hg1 : g (t - 1) = g t := by have := (hPer (t - 1)).symm; simpa using this
  have hg'1 : deriv g (t - 1) = deriv g t := by have := (periodic_deriv hPer (t - 1)).symm; simpa using this
  have hslope : Tendsto (fun s => (s - (t - 1))⁻¹ • (g s - g (t - 1))) (𝓝[>] (t - 1)) (𝓝 (deriv g (t - 1))) :=
    ((hasDerivAt_iff_tendsto_slope.mp ((hC2.differentiable (by norm_num) (t - 1)).hasDerivAt)).mono_left
      (nhdsWithin_mono (t - 1) fun s hs => ne_of_gt hs))
  have hslope' : Tendsto (fun s => (s - (t - 1))⁻¹ • (g t - g s)) (𝓝[>] (t - 1)) (𝓝 (-deriv g t)) := by
    have hneg := hslope.neg
    rw [hg'1] at hneg
    refine hneg.congr' ?_
    filter_upwards [self_mem_nhdsWithin] with s _
    rw [hg1, ← smul_neg, neg_sub]
  have hg'_lim : Tendsto (fun s => deriv g s) (𝓝[>] (t - 1)) (𝓝 (deriv g t)) := by
    rw [← hg'1]
    exact ((contDiff_deriv_of_contDiff_two hC2).continuous.continuousAt.tendsto).mono_left nhdsWithin_le_nhds
  have hnum : Tendsto (fun s => inner ℝ (deriv g s) ((s - (t - 1))⁻¹ • (g t - g s)))
      (𝓝[>] (t - 1)) (𝓝 (-(L ^ 2))) := by
    have h1 := (Continuous.inner (𝕜 := ℝ) continuous_fst continuous_snd).continuousAt.tendsto.comp (hg'_lim.prodMk_nhds hslope')
    rwa [inner_neg_right, real_inner_self_eq_norm_sq, hSpeed t] at h1
  have hden_0 : Tendsto (fun s => omega0 (deriv g s) ((s - (t - 1))⁻¹ • (g t - g s))) (𝓝[>] (t - 1)) (𝓝 0) := by
    have hJ : Tendsto (fun s => Jrot (deriv g s)) (𝓝[>] (t - 1)) (𝓝 (Jrot (deriv g t))) := by
      have hcontJ : Continuous Jrot := by
        let JCLM : Plane →L[ℝ] Plane :=
          LinearMap.toContinuousLinearMap ⟨⟨Jrot, Jrot_add⟩, fun c x => by simp [Jrot_smul]⟩
        exact JCLM.continuous
      exact hcontJ.continuousAt.tendsto.comp hg'_lim
    have h1 := (Continuous.inner (𝕜 := ℝ) continuous_fst continuous_snd).continuousAt.tendsto.comp (hJ.prodMk_nhds hslope')
    have h0 : inner ℝ (Jrot (deriv g t)) (-deriv g t) = 0 := by rw [inner_Jrot]; simp [omega0]; ring
    rw [h0] at h1
    exact h1.congr fun s => inner_Jrot (deriv g s) _
  have hden_pos : ∀ᶠ s in 𝓝[>] (t - 1), 0 < omega0 (deriv g s) ((s - (t - 1))⁻¹ • (g t - g s)) := by
    filter_upwards [Ioo_mem_nhdsGT (by linarith : t - 1 < t)] with s hs
    rw [omega0_smul_right]
    exact mul_pos (inv_pos.mpr (sub_pos.mpr hs.1)) (omega0_deriv_chord_pos hW0 hStrict hs.2 (by linarith [hs.1]))
  have hden_nhds : Tendsto (fun s => omega0 (deriv g s) ((s - (t - 1))⁻¹ • (g t - g s)))
      (𝓝[>] (t - 1)) (𝓝[>] 0) :=
    tendsto_nhdsWithin_iff.mpr ⟨hden_0, hden_pos⟩
  have hinv_top : Tendsto (fun s => (omega0 (deriv g s) ((s - (t - 1))⁻¹ • (g t - g s)))⁻¹)
      (𝓝[>] (t - 1)) atTop :=
    tendsto_inv_nhdsGT_zero.comp hden_nhds
  have hquot_bot : Tendsto (fun s => inner ℝ (deriv g s) (g t - g s) / omega0 (deriv g s) (g t - g s))
      (𝓝[>] (t - 1)) atBot := by
    have hprod := Filter.Tendsto.neg_mul_atTop (neg_lt_zero.mpr (sq_pos_of_pos hL)) hnum hinv_top
    refine hprod.congr' ?_
    filter_upwards [self_mem_nhdsWithin] with s (hs : t - 1 < s)
    have hts : (s - (t - 1))⁻¹ ≠ 0 := inv_ne_zero (sub_pos.mpr hs).ne'
    rw [real_inner_smul_right, omega0_smul_right, ← div_eq_mul_inv, mul_div_mul_left _ _ hts]
  have hatan : Tendsto (fun s => Real.arctan (inner ℝ (deriv g s) (g t - g s) / omega0 (deriv g s) (g t - g s)))
      (𝓝[>] (t - 1)) (𝓝 (-(π / 2))) :=
    (Real.tendsto_arctan_atBot.mono_right nhdsWithin_le_nhds).comp hquot_bot
  have hθt_lim : Tendsto D.θ_tan (𝓝[>] (t - 1)) (𝓝 (D.θ_tan (t - 1))) :=
    ((D.hθ_tan_deriv (t - 1)).continuousAt.tendsto).mono_left nhdsWithin_le_nhds
  have hθt_shift : D.θ_tan (t - 1) = D.θ_tan t - 2 * π := by
    have := D.hθ_tan_shift (t - 1); simp at this; linarith
  have hα : Tendsto (fun s => D.α_chord s t) (𝓝[>] (t - 1)) (𝓝 (D.θ_tan t + π - 2 * π)) := by
    have h1 : Tendsto (fun s => π / 2 - Real.arctan (inner ℝ (deriv g s) (g t - g s) / omega0 (deriv g s) (g t - g s)))
        (𝓝[>] (t - 1)) (𝓝 (π / 2 - -(π / 2))) := tendsto_const_nhds.sub hatan
    have h := hθt_lim.add h1
    have heq : D.θ_tan (t - 1) + (π / 2 - -(π / 2)) = D.θ_tan t + π - 2 * π := by linarith
    rw [heq] at h; exact h
  have hinv_eq : D.θ_inv (D.θ_tan t + π - 2 * π) = D.σ_minus t - 1 := by
    have h1 := D.hθ_inv_shift (D.θ_tan t + π - 2 * π)
    simp only [sub_add_cancel] at h1
    dsimp only [σ_minus]; linarith
  rw [← hinv_eq]
  exact (D.hθ_inv_cont.continuousAt.tendsto).comp hα

end ChordData

/-! ### Part 6: Exact Evaluation of Part B = `-2π L² Area(K°)` -/

/-- 1D IBP identity for any 1-periodic `C¹` curve `p`:
`∫_0^1 ⟨p(u), b⟩ ⟨p'(u), a⟩ du = (1/2) ω₀(b, a) ∫_0^1 ω₀(p(u), p'(u)) du`. -/
lemma intervalIntegral_ibp_inner_omega0 {p : ℝ → Plane} (hPer : Function.Periodic p 1)
    (hC1 : ContDiff ℝ 1 p) (a b : Plane) :
    ∫ u in (0:ℝ)..1, inner ℝ (p u) b * inner ℝ (deriv p u) a =
      (1 / 2) * omega0 b a * ∫ u in (0:ℝ)..1, omega0 (p u) (deriv p u) := by
  have hp'_cont : Continuous (deriv p) := continuous_deriv_of_contDiff_one hC1
  have hA_cont : Continuous (fun u => inner ℝ (p u) b * inner ℝ (deriv p u) a) :=
    (hC1.continuous.inner continuous_const).mul (hp'_cont.inner continuous_const)
  have hB_cont : Continuous (fun u => inner ℝ (deriv p u) b * inner ℝ (p u) a) :=
    (hp'_cont.inner continuous_const).mul (hC1.continuous.inner continuous_const)
  have hd_prod : ∀ u ∈ uIcc (0:ℝ) 1,
      HasDerivAt (fun x => inner ℝ (p x) b * inner ℝ (p x) a)
        (inner ℝ (deriv p u) b * inner ℝ (p u) a + inner ℝ (p u) b * inner ℝ (deriv p u) a) u := by
    intro u _
    have hp := (hC1.differentiable one_ne_zero u).hasDerivAt
    have hdb : HasDerivAt (fun x => inner ℝ (p x) b) (inner ℝ (deriv p u) b) u := by
      have := hp.inner ℝ (hasDerivAt_const u b); simpa using this
    have hda : HasDerivAt (fun x => inner ℝ (p x) a) (inner ℝ (deriv p u) a) u := by
      have := hp.inner ℝ (hasDerivAt_const u a); simpa using this
    exact hdb.mul hda
  have hsum0 : ∫ u in (0:ℝ)..1,
      (inner ℝ (deriv p u) b * inner ℝ (p u) a + inner ℝ (p u) b * inner ℝ (deriv p u) a) = 0 := by
    rw [intervalIntegral.integral_eq_sub_of_hasDerivAt hd_prod
      ((hB_cont.add hA_cont).intervalIntegrable 0 1)]
    have hp1 : p 1 = p 0 := by simpa using hPer 0
    rw [hp1, sub_self]
  rw [intervalIntegral.integral_add (hB_cont.intervalIntegrable 0 1) (hA_cont.intervalIntegrable 0 1)] at hsum0
  have hdiff : ∫ u in (0:ℝ)..1,
      (inner ℝ (p u) b * inner ℝ (deriv p u) a - inner ℝ (deriv p u) b * inner ℝ (p u) a) =
      omega0 b a * ∫ u in (0:ℝ)..1, omega0 (p u) (deriv p u) := by
    have hpt : ∀ u, inner ℝ (p u) b * inner ℝ (deriv p u) a - inner ℝ (deriv p u) b * inner ℝ (p u) a =
        omega0 b a * omega0 (p u) (deriv p u) := fun u => by
      have h := inner_mul_sub_inner_mul b a (p u) (deriv p u)
      linarith
    simp_rw [hpt, intervalIntegral.integral_const_mul]
  rw [intervalIntegral.integral_sub (hA_cont.intervalIntegrable 0 1) (hB_cont.intervalIntegrable 0 1)] at hdiff
  linarith

/-- Fubini + diagonal periodicity on the fundamental strip:
`∫_0^1 ∫_s^{s+1} f(s, t) dt ds = ∫_0^1 ∫_{t-1}^t f(s, t) ds dt`
for any bounded continuous `f` on `StripSet` satisfying `f (s + 1, t + 1) = f (s, t)`. -/
lemma integral_strip_fubini_periodic {f : ℝ × ℝ → ℝ}
    (hf_cont : ContinuousOn f StripSet)
    (hf_bdd : ∃ C : ℝ, ∀ p ∈ StripSet, |f p| ≤ C)
    (hf_per : ∀ s t, s < t → t < s + 1 → f (s + 1, t + 1) = f (s, t)) :
    ∫ s in (0:ℝ)..1, (∫ t in s..(s + 1), f (s, t)) =
      ∫ t in (0:ℝ)..1, (∫ s in (t - 1)..t, f (s, t)) := by
  obtain ⟨C, hC⟩ := hf_bdd
  -- Measurable extension f0 = indicator StripSet f
  let f0 : ℝ × ℝ → ℝ := StripSet.indicator f
  have hf0_meas : AEStronglyMeasurable f0 volume :=
    (aestronglyMeasurable_indicator_iff isOpen_stripSet.measurableSet).mpr
      (hf_cont.aestronglyMeasurable isOpen_stripSet.measurableSet)
  have hf0_bdd : ∀ p, ‖f0 p‖ ≤ max C 0 := fun p => by
    by_cases hp : p ∈ StripSet
    · simp only [f0, indicator_of_mem hp, Real.norm_eq_abs]; exact (hC p hp).trans (le_max_left _ _)
    · simp only [f0, indicator_of_notMem hp, norm_zero]; exact le_max_right _ _
  have hint_box : ∀ a b c d : ℝ, IntegrableOn f0 (Ioc a b ×ˢ Ioc c d) volume := by
    intro a b c d
    have hfin : (volume : Measure (ℝ × ℝ)) (Ioc a b ×ˢ Ioc c d) ≠ ⊤ := by
      rw [Measure.volume_eq_prod, Measure.prod_prod]
      exact ENNReal.mul_ne_top measure_Ioc_lt_top.ne measure_Ioc_lt_top.ne
    exact Integrable.mono' (integrableOn_const (C := max C 0) (hs := hfin))
      hf0_meas.restrict (Eventually.of_forall hf0_bdd)
  have hlhs_split : ∫ s in (0:ℝ)..1, (∫ t in s..(s + 1), f (s, t)) =
      ∫ p in Ioc (0:ℝ) 1 ×ˢ Ioc (0:ℝ) 2, f0 p := by
    rw [Measure.volume_eq_prod, ← Measure.prod_restrict, integral_prod _ (by
      have h := hint_box 0 1 0 2
      rwa [IntegrableOn, Measure.volume_eq_prod, ← Measure.prod_restrict] at h)]
    rw [intervalIntegral.integral_of_le (by norm_num : (0:ℝ) ≤ 1)]
    refine setIntegral_congr_fun measurableSet_Ioc fun s hs => ?_
    rw [intervalIntegral.integral_of_le (by linarith : s ≤ s + 1)]
    have h1 : ∫ t in Ioc (0:ℝ) 2, f0 (s, t) = ∫ t in Ioo s (s + 1), f (s, t) := by
      have hsub : Ioo s (s + 1) ⊆ Ioc (0:ℝ) 2 := fun t ht =>
        ⟨by linarith [hs.1, ht.1], by linarith [hs.2, ht.2]⟩
      have heq : ∀ t ∈ Ioc (0:ℝ) 2, f0 (s, t) = (Ioo s (s + 1)).indicator (fun y => f (s, y)) t := by
        intro t _
        by_cases ht : t ∈ Ioo s (s + 1)
        · have hst : (s, t) ∈ StripSet := ht
          simp [f0, hst, ht, indicator_of_mem]
        · have hst : (s, t) ∉ StripSet := ht
          simp [f0, hst, ht, indicator_of_notMem]
      rw [setIntegral_congr_fun measurableSet_Ioc heq,
        setIntegral_indicator measurableSet_Ioo, inter_eq_right.mpr hsub]
    rw [h1, integral_Ioc_eq_integral_Ioo]
  have hsplit_2d : ∫ p in Ioc (0:ℝ) 1 ×ˢ Ioc (0:ℝ) 2, f0 p =
      (∫ p in Ioc (0:ℝ) 1 ×ˢ Ioc (0:ℝ) 1, f0 p) + (∫ p in Ioc (0:ℝ) 1 ×ˢ Ioc (1:ℝ) 2, f0 p) := by
    have hunion : Ioc (0:ℝ) 1 ×ˢ Ioc (0:ℝ) 2 =
        (Ioc (0:ℝ) 1 ×ˢ Ioc (0:ℝ) 1) ∪ (Ioc (0:ℝ) 1 ×ˢ Ioc (1:ℝ) 2) := by
      rw [← prod_union, Ioc_union_Ioc_eq_Ioc (by norm_num) (by norm_num)]
    have hdisj : Disjoint (Ioc (0:ℝ) 1 ×ˢ Ioc (0:ℝ) 1) (Ioc (0:ℝ) 1 ×ˢ Ioc (1:ℝ) 2) :=
      Disjoint.set_prod_right (Ioc_disjoint_Ioc_of_le le_rfl) (Ioc (0:ℝ) 1) (Ioc (0:ℝ) 1)
    rw [hunion, setIntegral_union hdisj (measurableSet_Ioc.prod measurableSet_Ioc)
      (hint_box 0 1 0 1) (hint_box 0 1 1 2)]
  have hshift_2d : ∫ p in Ioc (0:ℝ) 1 ×ˢ Ioc (1:ℝ) 2, f0 p =
      ∫ p in Ioc (-1:ℝ) 0 ×ˢ Ioc (0:ℝ) 1, f0 p := by
    have hper0 : ∀ p : ℝ × ℝ, f0 (p + (1, 1)) = f0 p := fun ⟨s, t⟩ => by
      change f0 (s + 1, t + 1) = f0 (s, t)
      by_cases hp : (s, t) ∈ StripSet
      · have hp1 : (s + 1, t + 1) ∈ StripSet := ⟨by linarith [hp.1], by linarith [hp.2]⟩
        simp only [f0, indicator_of_mem hp, indicator_of_mem hp1]
        exact hf_per s t hp.1 hp.2
      · have hp1 : (s + 1, t + 1) ∉ StripSet := fun h => hp ⟨by linarith [h.1], by linarith [h.2]⟩
        simp only [f0, indicator_of_notMem hp, indicator_of_notMem hp1]
    have himg : (fun p : ℝ × ℝ => p + (1, 1)) '' (Ioc (-1:ℝ) 0 ×ˢ Ioc (0:ℝ) 1) =
        Ioc (0:ℝ) 1 ×ˢ Ioc (1:ℝ) 2 := by
      ext ⟨x, y⟩; simp only [mem_image, mem_prod, mem_Ioc, Prod.exists, Prod.mk_add_mk, Prod.mk.injEq]
      constructor
      · rintro ⟨a, b, ⟨⟨ha1, ha2⟩, ⟨hb1, hb2⟩⟩, rfl, rfl⟩
        exact ⟨⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩⟩
      · rintro ⟨⟨hx1, hx2⟩, ⟨hy1, hy2⟩⟩
        exact ⟨x - 1, y - 1, ⟨⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩⟩, by ring, by ring⟩
    rw [← himg]
    have htr2 : ∫ p in (fun q : ℝ × ℝ => q + (1, 1)) '' (Ioc (-1:ℝ) 0 ×ˢ Ioc (0:ℝ) 1), f0 p =
        ∫ p in Ioc (-1:ℝ) 0 ×ˢ Ioc (0:ℝ) 1, f0 (p + (1, 1)) := by
      rw [← integral_indicator (by rw [himg]; exact measurableSet_Ioc.prod measurableSet_Ioc),
        ← integral_indicator (measurableSet_Ioc.prod measurableSet_Ioc)]
      have h1 := integral_add_right_eq_self (μ := volume)
        (fun p : ℝ × ℝ => ((fun q : ℝ × ℝ => q + (1, 1)) '' (Ioc (-1:ℝ) 0 ×ˢ Ioc (0:ℝ) 1)).indicator f0 p)
        ((1 : ℝ), (1 : ℝ))
      rw [← h1]
      congr 1; funext p
      by_cases hp : p ∈ Ioc (-1:ℝ) 0 ×ˢ Ioc (0:ℝ) 1
      · have hp1 : p + (1, 1) ∈ (fun q : ℝ × ℝ => q + (1, 1)) '' (Ioc (-1:ℝ) 0 ×ˢ Ioc (0:ℝ) 1) :=
          ⟨p, hp, rfl⟩
        simp only [indicator_of_mem hp, indicator_of_mem hp1]
      · have hp1 : p + (1, 1) ∉ (fun q : ℝ × ℝ => q + (1, 1)) '' (Ioc (-1:ℝ) 0 ×ˢ Ioc (0:ℝ) 1) := by
          rintro ⟨q, hq, heq⟩
          exact hp (add_right_cancel heq ▸ hq)
        simp only [indicator_of_notMem hp, indicator_of_notMem hp1]
    rw [htr2]; simp_rw [hper0]
  have hmerge_2d : (∫ p in Ioc (0:ℝ) 1 ×ˢ Ioc (0:ℝ) 1, f0 p) +
      (∫ p in Ioc (-1:ℝ) 0 ×ˢ Ioc (0:ℝ) 1, f0 p) =
      ∫ p in Ioc (-1:ℝ) 1 ×ˢ Ioc (0:ℝ) 1, f0 p := by
    have hunion : Ioc (-1:ℝ) 1 ×ˢ Ioc (0:ℝ) 1 =
        (Ioc (-1:ℝ) 0 ×ˢ Ioc (0:ℝ) 1) ∪ (Ioc (0:ℝ) 1 ×ˢ Ioc (0:ℝ) 1) := by
      rw [← union_prod, Ioc_union_Ioc_eq_Ioc (by norm_num) (by norm_num)]
    have hdisj : Disjoint (Ioc (-1:ℝ) 0 ×ˢ Ioc (0:ℝ) 1) (Ioc (0:ℝ) 1 ×ˢ Ioc (0:ℝ) 1) :=
      Disjoint.set_prod_left (Ioc_disjoint_Ioc_of_le le_rfl) (Ioc (0:ℝ) 1) (Ioc (0:ℝ) 1)
    rw [hunion, setIntegral_union hdisj (measurableSet_Ioc.prod measurableSet_Ioc)
      (hint_box (-1) 0 0 1) (hint_box 0 1 0 1), add_comm]
  have hrhs_eq : ∫ p in Ioc (-1:ℝ) 1 ×ˢ Ioc (0:ℝ) 1, f0 p =
      ∫ t in (0:ℝ)..1, (∫ s in (t - 1)..t, f (s, t)) := by
    rw [Measure.volume_eq_prod, ← Measure.prod_restrict, integral_prod_symm _ (by
      have h := hint_box (-1) 1 0 1
      rwa [IntegrableOn, Measure.volume_eq_prod, ← Measure.prod_restrict] at h)]
    rw [intervalIntegral.integral_of_le (by norm_num : (0:ℝ) ≤ 1)]
    refine setIntegral_congr_fun measurableSet_Ioc fun t ht => ?_
    rw [intervalIntegral.integral_of_le (by linarith : t - 1 ≤ t)]
    have h1 : ∫ s in Ioc (-1:ℝ) 1, f0 (s, t) = ∫ s in Ioo (t - 1) t, f (s, t) := by
      have hsub : Ioo (t - 1) t ⊆ Ioc (-1:ℝ) 1 := fun s hs =>
        ⟨by linarith [ht.1, hs.1], by linarith [ht.2, hs.2]⟩
      have heq : ∀ s ∈ Ioc (-1:ℝ) 1, f0 (s, t) = (Ioo (t - 1) t).indicator (fun x => f (x, t)) s := by
        intro s _
        by_cases hs : s ∈ Ioo (t - 1) t
        · have hst : (s, t) ∈ StripSet := ⟨hs.2, by linarith [hs.1]⟩
          simp [f0, hst, hs, indicator_of_mem]
        · have hst : (s, t) ∉ StripSet := fun h => hs ⟨by linarith [h.2], h.1⟩
          simp [f0, hst, hs, indicator_of_notMem]
      rw [setIntegral_congr_fun measurableSet_Ioc heq,
        setIntegral_indicator measurableSet_Ioo, inter_eq_right.mpr hsub]
    rw [h1, integral_Ioc_eq_integral_Ioo]
  rw [hlhs_split, hsplit_2d, hshift_2d, hmerge_2d, hrhs_eq]

private lemma tendsto_add_nhdsGT_zero (a : ℝ) : Tendsto (fun ε : ℝ => a + ε) (𝓝[>] 0) (𝓝[>] a) := by
  rw [tendsto_nhdsWithin_iff]
  refine ⟨?_, eventually_nhdsWithin_of_forall fun ε (hε : 0 < ε) => show a < a + ε by linarith⟩
  have h1 : Tendsto (fun ε : ℝ => a + ε) (𝓝 0) (𝓝 (a + 0)) :=
    (tendsto_const_nhds (x := a)).add tendsto_id
  rw [add_zero] at h1
  exact h1.mono_left nhdsWithin_le_nhds

private lemma tendsto_sub_nhdsGT_zero (b : ℝ) : Tendsto (fun ε : ℝ => b - ε) (𝓝[>] 0) (𝓝[<] b) := by
  rw [tendsto_nhdsWithin_iff]
  refine ⟨?_, eventually_nhdsWithin_of_forall fun ε (hε : 0 < ε) => show b - ε < b by linarith⟩
  have h1 : Tendsto (fun ε : ℝ => b - ε) (𝓝 0) (𝓝 (b - 0)) :=
    (tendsto_const_nhds (x := b)).sub tendsto_id
  rw [sub_zero] at h1
  exact h1.mono_left nhdsWithin_le_nhds

/-- Bounded continuous function on `(a, b)` is `IntervalIntegrable` on `a..b` and its integral
is the limit of `∫_{a+ε}^{b-ε}` as `ε → 0⁺`. -/
private lemma integral_Ioo_tendsto_shrink {φ : ℝ → ℝ} {a b M : ℝ} (hab : a < b)
    (hφc : ContinuousOn φ (Ioo a b)) (hφb : ∀ x ∈ Ioo a b, |φ x| ≤ M) :
    IntervalIntegrable φ volume a b ∧
    Tendsto (fun ε : ℝ => ∫ x in (a + ε)..(b - ε), φ x) (𝓝[>] 0) (𝓝 (∫ x in a..b, φ x)) := by
  have hint_Ioo : IntegrableOn φ (Ioo a b) volume := by
    refine Integrable.mono' (integrableOn_const (C := max M 0) (hs := measure_Ioo_lt_top.ne))
      (hφc.aestronglyMeasurable measurableSet_Ioo) ?_
    filter_upwards [ae_restrict_mem measurableSet_Ioo] with x hx
    rw [Real.norm_eq_abs]; exact (hφb x hx).trans (le_max_left _ _)
  have hint_Ioc : IntegrableOn φ (Ioc a b) volume := by
    rw [IntegrableOn, Measure.restrict_congr_set Ioo_ae_eq_Ioc.symm]; exact hint_Ioo
  have hi : IntervalIntegrable φ volume a b :=
    (intervalIntegrable_iff_integrableOn_Ioc_of_le hab.le).mpr hint_Ioc
  refine ⟨hi, ?_⟩
  let F : ℝ → ℝ := fun x => ∫ t in a..x, φ t
  have hF_cont : ContinuousOn F (Icc a b) := by
    have h := intervalIntegral.continuousOn_primitive_interval' hi left_mem_uIcc
    rwa [Set.uIcc_of_le hab.le] at h
  have h1 : Tendsto (fun ε : ℝ => F (b - ε)) (𝓝[>] 0) (𝓝 (F b)) := by
    have hmaps : Tendsto (fun ε : ℝ => b - ε) (𝓝[>] 0) (𝓝[Icc a b] b) := by
      rw [tendsto_nhdsWithin_iff]
      refine ⟨(tendsto_sub_nhdsGT_zero b).mono_right nhdsWithin_le_nhds, ?_⟩
      filter_upwards [Ioo_mem_nhdsGT (sub_pos.mpr hab)] with ε hε
      exact ⟨by linarith [hε.2], by linarith [hε.1]⟩
    exact (hF_cont b (right_mem_Icc.mpr hab.le)).tendsto.comp hmaps
  have h2 : Tendsto (fun ε : ℝ => F (a + ε)) (𝓝[>] 0) (𝓝 (F a)) := by
    have hmaps : Tendsto (fun ε : ℝ => a + ε) (𝓝[>] 0) (𝓝[Icc a b] a) := by
      rw [tendsto_nhdsWithin_iff]
      refine ⟨(tendsto_add_nhdsGT_zero a).mono_right nhdsWithin_le_nhds, ?_⟩
      filter_upwards [Ioo_mem_nhdsGT (sub_pos.mpr hab)] with ε hε
      exact ⟨by linarith [hε.1], by linarith [hε.2]⟩
    exact (hF_cont a (left_mem_Icc.mpr hab.le)).tendsto.comp hmaps
  have hsub := h1.sub h2
  have hFa : F a = 0 := intervalIntegral.integral_same
  rw [hFa, sub_zero] at hsub
  refine hsub.congr' ?_
  filter_upwards [Ioo_mem_nhdsGT (half_pos (sub_pos.mpr hab))] with ε hε
  dsimp only [F]
  have hi1 : IntervalIntegrable φ volume a (a + ε) :=
    hi.mono_set (uIcc_subset_uIcc left_mem_uIcc (by rw [Set.uIcc_of_le hab.le]; exact ⟨by linarith [hε.1], by linarith [hε.2]⟩))
  have hi2 : IntervalIntegrable φ volume (a + ε) (b - ε) :=
    hi.mono_set (uIcc_subset_uIcc
      (by rw [Set.uIcc_of_le hab.le]; exact ⟨by linarith [hε.1], by linarith [hε.2]⟩)
      (by rw [Set.uIcc_of_le hab.le]; exact ⟨by linarith [hε.2], by linarith [hε.1]⟩))
  have hadd := intervalIntegral.integral_add_adjacent_intervals hi1 hi2
  linarith

/-- Helper: continuity of `s ↦ ∫_{a(s)}^{b(s)} ⟨p(u), v2(s)⟩ ⟨p'(u), v1(s)⟩ du`. -/
private lemma continuous_inner_integral_moving {p v1 v2 : ℝ → Plane} {a b : ℝ → ℝ}
    (hp : Continuous p) (hp' : Continuous (deriv p))
    (hv1 : Continuous v1) (hv2 : Continuous v2)
    (ha : Continuous a) (hb : Continuous b) :
    Continuous (fun s => ∫ u in (a s)..(b s), inner ℝ (p u) (v2 s) * inner ℝ (deriv p u) (v1 s)) := by
  have hexp : ∀ s, ∫ u in (a s)..(b s), inner ℝ (p u) (v2 s) * inner ℝ (deriv p u) (v1 s) =
      v2 s 0 * v1 s 0 * (∫ u in (a s)..(b s), p u 0 * deriv p u 0) +
      v2 s 0 * v1 s 1 * (∫ u in (a s)..(b s), p u 0 * deriv p u 1) +
      v2 s 1 * v1 s 0 * (∫ u in (a s)..(b s), p u 1 * deriv p u 0) +
      v2 s 1 * v1 s 1 * (∫ u in (a s)..(b s), p u 1 * deriv p u 1) := by
    intro s
    have hpt : ∀ u, inner ℝ (p u) (v2 s) * inner ℝ (deriv p u) (v1 s) =
        v2 s 0 * v1 s 0 * (p u 0 * deriv p u 0) +
        v2 s 0 * v1 s 1 * (p u 0 * deriv p u 1) +
        v2 s 1 * v1 s 0 * (p u 1 * deriv p u 0) +
        v2 s 1 * v1 s 1 * (p u 1 * deriv p u 1) := fun u => by
      rw [inner_plane, inner_plane]; ring
    simp_rw [hpt]
    have hci : ∀ i j : Fin 2, IntervalIntegrable (fun u => p u i * deriv p u j) volume (a s) (b s) := fun i j =>
      (((EuclideanSpace.proj (𝕜 := ℝ) i).continuous.comp hp).mul
        ((EuclideanSpace.proj (𝕜 := ℝ) j).continuous.comp hp')).intervalIntegrable _ _
    rw [intervalIntegral.integral_add
          (((hci 0 0).const_mul _).add ((hci 0 1).const_mul _) |>.add ((hci 1 0).const_mul _))
          ((hci 1 1).const_mul _),
        intervalIntegral.integral_add
          (((hci 0 0).const_mul _).add ((hci 0 1).const_mul _))
          ((hci 1 0).const_mul _),
        intervalIntegral.integral_add ((hci 0 0).const_mul _) ((hci 0 1).const_mul _),
        intervalIntegral.integral_const_mul, intervalIntegral.integral_const_mul,
        intervalIntegral.integral_const_mul, intervalIntegral.integral_const_mul]
  simp_rw [hexp]
  have hint_c : ∀ i j : Fin 2, Continuous (fun s => ∫ u in (a s)..(b s), p u i * deriv p u j) := fun i j => by
    let φ : ℝ → ℝ := fun u => p u i * deriv p u j
    have hφc : Continuous φ :=
      ((EuclideanSpace.proj (𝕜 := ℝ) i).continuous.comp hp).mul
        ((EuclideanSpace.proj (𝕜 := ℝ) j).continuous.comp hp')
    let P : ℝ → ℝ := fun x => ∫ u in (0:ℝ)..x, φ u
    have hPc : Continuous P := continuous_iff_continuousAt.mpr fun x =>
      (intervalIntegral.integral_hasDerivAt_right (hφc.intervalIntegrable 0 x)
        (hφc.stronglyMeasurableAtFilter volume (𝓝 x)) hφc.continuousAt).continuousAt
    have heq : (fun s => ∫ u in (a s)..(b s), φ u) = fun s => P (b s) - P (a s) := by
      funext s; dsimp only [P]
      have h := intervalIntegral.integral_add_adjacent_intervals
        (hφc.intervalIntegrable (μ := volume) 0 (a s))
        (hφc.intervalIntegrable (μ := volume) (a s) (b s))
      linarith
    rw [heq]
    exact (hPc.comp hb).sub (hPc.comp ha)
  have hc2 : ∀ i : Fin 2, Continuous (fun s => v2 s i) := fun i =>
    (EuclideanSpace.proj (𝕜 := ℝ) i).continuous.comp hv2
  have hc1 : ∀ i : Fin 2, Continuous (fun s => v1 s i) := fun i =>
    (EuclideanSpace.proj (𝕜 := ℝ) i).continuous.comp hv1
  exact ((((hc2 0).mul (hc1 0)).mul (hint_c 0 0)).add (((hc2 0).mul (hc1 1)).mul (hint_c 0 1))).add
    (((hc2 1).mul (hc1 0)).mul (hint_c 1 0)) |>.add (((hc2 1).mul (hc1 1)).mul (hint_c 1 1))

private lemma partB_term2_inner {g : ℝ → Plane} {L : ℝ} (D : ChordData g L) (hL : 0 < L)
    (hPer : Function.Periodic g 1) (hC2 : ContDiff ℝ 2 g)
    (hSpeed : ∀ s, ‖deriv g s‖ = L) (hW0 : ∀ s, 0 < w0 g s)
    (hStrict : ∀ s t, s < t → t < s + 1 → inner ℝ (pvec g s) (g t) < 1)
    (hp_C1 : ContDiff ℝ 1 (pvec g))
    (hu_contOn : ContinuousOn (fun p : ℝ × ℝ => D.u_lift p.1 p.2) StripSet)
    (_hN_contOn : ContinuousOn (fun p : ℝ × ℝ => D.N_chord p.1 p.2) StripSet)
    {f2 : ℝ × ℝ → ℝ} (hf2_def : ∀ s t, f2 (s, t) =
      inner ℝ (pvec g (D.u_lift s t)) (deriv (deriv g) s) *
      (-(cCoeff g (D.u_lift s t) / D.N_chord s t) *
        omega0 (g (D.u_lift s t)) (deriv g s) * omega0 (g (D.u_lift s t)) (deriv g t)))
    (hf2_cont : ContinuousOn f2 StripSet)
    {M : ℝ} (hf2_bdd : ∀ p ∈ StripSet, |f2 p| ≤ M) (s : ℝ) :
    ∫ t in s..(s + 1), (-f2 (s, t)) =
      ∫ u in (D.σ_plus s)..(D.σ_minus s),
        inner ℝ (pvec g u) (deriv (deriv g) s) * inner ℝ (deriv (pvec g) u) (deriv g s) := by
  have hg1 : ContDiff ℝ 1 (deriv g) := contDiff_deriv_of_contDiff_two hC2
  have hp'_cont : Continuous (deriv (pvec g)) := continuous_deriv_of_contDiff_one hp_C1
  have hcont_t : ContinuousOn (fun t => -f2 (s, t)) (Ioo s (s + 1)) :=
    (hf2_cont.comp (continuous_const.prodMk continuous_id).continuousOn (fun t ht => ht)).neg
  have ⟨_, hlim⟩ := integral_Ioo_tendsto_shrink (by linarith : s < s + 1) hcont_t
    (fun t ht => by rw [abs_neg]; exact hf2_bdd (s, t) ht)
  have hsub_ε : ∀ᶠ ε : ℝ in 𝓝[>] 0,
      ∫ t in (s + ε)..(s + 1 - ε), (-f2 (s, t)) =
        ∫ u in (D.u_lift s (s + ε))..(D.u_lift s (s + 1 - ε)),
          inner ℝ (pvec g u) (deriv (deriv g) s) * inner ℝ (deriv (pvec g) u) (deriv g s) := by
    filter_upwards [Ioo_mem_nhdsGT (by norm_num : (0:ℝ) < 1 / 2)] with ε hε
    have hle_ε : s + ε ≤ s + 1 - ε := by linarith [hε.2]
    have hsub_mem : ∀ t ∈ uIcc (s + ε) (s + 1 - ε), s < t ∧ t < s + 1 := fun t ht => by
      rw [Set.uIcc_of_le hle_ε] at ht; exact ⟨by linarith [hε.1, ht.1], by linarith [hε.1, ht.2]⟩
    have hpt : ∀ t ∈ uIcc (s + ε) (s + 1 - ε),
        -f2 (s, t) =
          (inner ℝ (pvec g (D.u_lift s t)) (deriv (deriv g) s) *
            inner ℝ (deriv (pvec g) (D.u_lift s t)) (deriv g s)) *
          (omega0 (g (D.u_lift s t)) (deriv g t) / (D.N_chord s t * w0 g (D.u_lift s t))) := by
      intro t ht
      have ⟨h1, h2⟩ := hsub_mem t ht
      rw [hf2_def s t, (hasDerivAt_pvec hC2 hW0 (D.u_lift s t)).deriv, real_inner_smul_left, inner_Jrot]
      dsimp only [cCoeff]
      have hw : w0 g (D.u_lift s t) ≠ 0 := (hW0 _).ne'
      have hN : D.N_chord s t ≠ 0 :=
        (D.chord_eq_N_smul_g_u_lift hL hW0 (omega0_deriv_chord_pos hW0 hStrict h1 h2)).1.ne'
      field_simp [hw, hN]
    rw [intervalIntegral.integral_congr hpt]
    have hd : ∀ t ∈ uIcc (s + ε) (s + 1 - ε),
        HasDerivAt (fun y => D.u_lift s y)
          (omega0 (g (D.u_lift s t)) (deriv g t) / (D.N_chord s t * w0 g (D.u_lift s t))) t :=
      fun t ht => D.hasDerivAt_u_lift_right hL hC2 hW0 hStrict (hsub_mem t ht).1 (hsub_mem t ht).2
    have hu_c : ContinuousOn (fun t => D.u_lift s t) (uIcc (s + ε) (s + 1 - ε)) :=
      hu_contOn.comp (continuous_const.prodMk continuous_id).continuousOn hsub_mem
    have hN_c : ContinuousOn (fun t => D.N_chord s t) (uIcc (s + ε) (s + 1 - ε)) := by
      refine ((hC2.continuous.sub continuous_const).norm.continuousOn).div
        (hC2.continuous.norm.comp_continuousOn hu_c) fun t _ => norm_ne_zero_iff.mpr fun h0 => ?_
      have := hW0 (D.u_lift s t); rw [w0, h0, omega0] at this; simp at this
    have hw_c : Continuous (w0 g) := by
      have h0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp hC2.continuous
      have h1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp hC2.continuous
      have hd0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp hg1.continuous
      have hd1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp hg1.continuous
      exact (h0.mul hd1).sub (h1.mul hd0)
    have hgu_c : ContinuousOn (fun t => g (D.u_lift s t)) (uIcc (s + ε) (s + 1 - ε)) :=
      hC2.continuous.comp_continuousOn hu_c
    have hnum_c : ContinuousOn (fun t => omega0 (g (D.u_lift s t)) (deriv g t)) (uIcc (s + ε) (s + 1 - ε)) := by
      have h0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp_continuousOn hgu_c
      have h1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp_continuousOn hgu_c
      exact (h0.mul ((EuclideanSpace.proj (1 : Fin 2)).continuous.comp hg1.continuous).continuousOn).sub
        (h1.mul ((EuclideanSpace.proj (0 : Fin 2)).continuous.comp hg1.continuous).continuousOn)
    have hd_cont : ContinuousOn
        (fun t => omega0 (g (D.u_lift s t)) (deriv g t) / (D.N_chord s t * w0 g (D.u_lift s t)))
        (uIcc (s + ε) (s + 1 - ε)) :=
      hnum_c.div (hN_c.mul (hw_c.comp_continuousOn hu_c)) fun t ht =>
        mul_ne_zero (D.chord_eq_N_smul_g_u_lift hL hW0
          (omega0_deriv_chord_pos hW0 hStrict (hsub_mem t ht).1 (hsub_mem t ht).2)).1.ne' (hW0 _).ne'
    have hg_cont : Continuous (fun u =>
        inner ℝ (pvec g u) (deriv (deriv g) s) * inner ℝ (deriv (pvec g) u) (deriv g s)) :=
      (hp_C1.continuous.inner continuous_const).mul (hp'_cont.inner continuous_const)
    exact intervalIntegral.integral_comp_mul_deriv hd hd_cont hg_cont
  have hrhs_lim : Tendsto (fun ε : ℝ =>
      ∫ u in (D.u_lift s (s + ε))..(D.u_lift s (s + 1 - ε)),
        inner ℝ (pvec g u) (deriv (deriv g) s) * inner ℝ (deriv (pvec g) u) (deriv g s))
      (𝓝[>] 0)
      (𝓝 (∫ u in (D.σ_plus s)..(D.σ_minus s),
        inner ℝ (pvec g u) (deriv (deriv g) s) * inner ℝ (deriv (pvec g) u) (deriv g s))) := by
    let ψ : ℝ → ℝ := fun u => inner ℝ (pvec g u) (deriv (deriv g) s) * inner ℝ (deriv (pvec g) u) (deriv g s)
    have hψ_cont : Continuous ψ :=
      (hp_C1.continuous.inner continuous_const).mul (hp'_cont.inner continuous_const)
    let P : ℝ → ℝ := fun x => ∫ u in (0:ℝ)..x, ψ u
    have hP_cont : Continuous P := continuous_iff_continuousAt.mpr fun x =>
      (intervalIntegral.integral_hasDerivAt_right (hψ_cont.intervalIntegrable 0 x)
        (hψ_cont.stronglyMeasurableAtFilter volume (𝓝 x)) hψ_cont.continuousAt).continuousAt
    have hlim_lo : Tendsto (fun ε : ℝ => D.u_lift s (s + ε)) (𝓝[>] 0) (𝓝 (D.σ_plus s)) :=
      (D.tendsto_u_lift_right_bot hL hC2 hSpeed hW0 hStrict s).comp (tendsto_add_nhdsGT_zero s)
    have hlim_hi : Tendsto (fun ε : ℝ => D.u_lift s (s + 1 - ε)) (𝓝[>] 0) (𝓝 (D.σ_minus s)) :=
      (D.tendsto_u_lift_right_top hL hPer hC2 hSpeed hW0 hStrict s).comp (tendsto_sub_nhdsGT_zero (s + 1))
    have hdiff_lim := (hP_cont.continuousAt.tendsto.comp hlim_hi).sub (hP_cont.continuousAt.tendsto.comp hlim_lo)
    have hP_sub : ∀ a b : ℝ, P b - P a = ∫ u in a..b, ψ u := fun a b => by
      dsimp only [P]
      have h := intervalIntegral.integral_add_adjacent_intervals
        (hψ_cont.intervalIntegrable (μ := volume) 0 a) (hψ_cont.intervalIntegrable (μ := volume) a b)
      linarith
    rw [hP_sub] at hdiff_lim
    exact hdiff_lim.congr fun ε => hP_sub _ _
  exact tendsto_nhds_unique (hlim.congr' hsub_ε) hrhs_lim

private lemma partB_term1_inner {g : ℝ → Plane} {L : ℝ} (D : ChordData g L) (hL : 0 < L)
    (hPer : Function.Periodic g 1) (hC2 : ContDiff ℝ 2 g)
    (hSpeed : ∀ s, ‖deriv g s‖ = L) (hW0 : ∀ s, 0 < w0 g s)
    (hStrict : ∀ s t, s < t → t < s + 1 → inner ℝ (pvec g s) (g t) < 1)
    (hp_C1 : ContDiff ℝ 1 (pvec g)) (hp_per : Function.Periodic (pvec g) 1)
    (hu_contOn : ContinuousOn (fun p : ℝ × ℝ => D.u_lift p.1 p.2) StripSet)
    (_hN_contOn : ContinuousOn (fun p : ℝ × ℝ => D.N_chord p.1 p.2) StripSet)
    {f1 : ℝ × ℝ → ℝ} (hf1_def : ∀ s t, f1 (s, t) =
      inner ℝ (pvec g (D.u_lift s t)) (deriv (deriv g) t) *
      (-(cCoeff g (D.u_lift s t) / D.N_chord s t) *
        omega0 (g (D.u_lift s t)) (deriv g s) * omega0 (g (D.u_lift s t)) (deriv g t)))
    (hf1_cont : ContinuousOn f1 StripSet)
    {M : ℝ} (hf1_bdd : ∀ p ∈ StripSet, |f1 p| ≤ M) (t : ℝ) :
    ∫ s in (t - 1)..t, f1 (s, t) =
      ∫ u in (D.σ_minus t)..(D.σ_plus t + 1),
        inner ℝ (pvec g u) (deriv (deriv g) t) * inner ℝ (deriv (pvec g) u) (deriv g t) := by
  have hg1 : ContDiff ℝ 1 (deriv g) := contDiff_deriv_of_contDiff_two hC2
  have hp'_cont : Continuous (deriv (pvec g)) := continuous_deriv_of_contDiff_one hp_C1
  have hcont_s : ContinuousOn (fun s => f1 (s, t)) (Ioo (t - 1) t) :=
    hf1_cont.comp (continuous_id.prodMk continuous_const).continuousOn
      (fun s hs => ⟨hs.2, by linarith [hs.1]⟩)
  have ⟨_, hlim⟩ := integral_Ioo_tendsto_shrink (by linarith : t - 1 < t) hcont_s
    (fun s hs => hf1_bdd (s, t) ⟨hs.2, by linarith [hs.1]⟩)
  have hsub_ε : ∀ᶠ ε : ℝ in 𝓝[>] 0,
      ∫ s in (t - 1 + ε)..(t - ε), f1 (s, t) =
        ∫ u in (D.u_lift (t - 1 + ε) t)..(D.u_lift (t - ε) t),
          inner ℝ (pvec g u) (deriv (deriv g) t) * inner ℝ (deriv (pvec g) u) (deriv g t) := by
    filter_upwards [Ioo_mem_nhdsGT (by norm_num : (0:ℝ) < 1 / 2)] with ε hε
    have hle_ε : t - 1 + ε ≤ t - ε := by linarith [hε.2]
    have hsub_mem : ∀ s ∈ uIcc (t - 1 + ε) (t - ε), s < t ∧ t < s + 1 := fun s hs => by
      rw [Set.uIcc_of_le hle_ε] at hs; exact ⟨by linarith [hε.1, hs.2], by linarith [hε.1, hs.1]⟩
    have hpt : ∀ s ∈ uIcc (t - 1 + ε) (t - ε),
        f1 (s, t) =
          (inner ℝ (pvec g (D.u_lift s t)) (deriv (deriv g) t) *
            inner ℝ (deriv (pvec g) (D.u_lift s t)) (deriv g t)) *
          (-omega0 (g (D.u_lift s t)) (deriv g s) / (D.N_chord s t * w0 g (D.u_lift s t))) := by
      intro s hs
      have ⟨h1, h2⟩ := hsub_mem s hs
      rw [hf1_def s t, (hasDerivAt_pvec hC2 hW0 (D.u_lift s t)).deriv, real_inner_smul_left, inner_Jrot]
      dsimp only [cCoeff]
      have hw : w0 g (D.u_lift s t) ≠ 0 := (hW0 _).ne'
      have hN : D.N_chord s t ≠ 0 :=
        (D.chord_eq_N_smul_g_u_lift hL hW0 (omega0_deriv_chord_pos hW0 hStrict h1 h2)).1.ne'
      field_simp [hw, hN]
    rw [intervalIntegral.integral_congr hpt]
    have hd : ∀ s ∈ uIcc (t - 1 + ε) (t - ε),
        HasDerivAt (fun x => D.u_lift x t)
          (-omega0 (g (D.u_lift s t)) (deriv g s) / (D.N_chord s t * w0 g (D.u_lift s t))) s :=
      fun s hs => D.hasDerivAt_u_lift_left hL hC2 hW0 hStrict (hsub_mem s hs).1 (hsub_mem s hs).2
    have hu_c : ContinuousOn (fun s => D.u_lift s t) (uIcc (t - 1 + ε) (t - ε)) :=
      hu_contOn.comp (continuous_id.prodMk continuous_const).continuousOn hsub_mem
    have hN_c : ContinuousOn (fun s => D.N_chord s t) (uIcc (t - 1 + ε) (t - ε)) := by
      refine ((continuous_const.sub hC2.continuous).norm.continuousOn).div
        (hC2.continuous.norm.comp_continuousOn hu_c) fun s _ => norm_ne_zero_iff.mpr fun h0 => ?_
      have := hW0 (D.u_lift s t); rw [w0, h0, omega0] at this; simp at this
    have hw_c : Continuous (w0 g) := by
      have h0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp hC2.continuous
      have h1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp hC2.continuous
      have hd0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp hg1.continuous
      have hd1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp hg1.continuous
      exact (h0.mul hd1).sub (h1.mul hd0)
    have hgu_c : ContinuousOn (fun s => g (D.u_lift s t)) (uIcc (t - 1 + ε) (t - ε)) :=
      hC2.continuous.comp_continuousOn hu_c
    have hnum_c : ContinuousOn (fun s => -omega0 (g (D.u_lift s t)) (deriv g s)) (uIcc (t - 1 + ε) (t - ε)) := by
      have h0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp_continuousOn hgu_c
      have h1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp_continuousOn hgu_c
      exact ((h0.mul ((EuclideanSpace.proj (1 : Fin 2)).continuous.comp hg1.continuous).continuousOn).sub
        (h1.mul ((EuclideanSpace.proj (0 : Fin 2)).continuous.comp hg1.continuous).continuousOn)).neg
    have hd_cont : ContinuousOn
        (fun s => -omega0 (g (D.u_lift s t)) (deriv g s) / (D.N_chord s t * w0 g (D.u_lift s t)))
        (uIcc (t - 1 + ε) (t - ε)) :=
      hnum_c.div (hN_c.mul (hw_c.comp_continuousOn hu_c)) fun s hs =>
        mul_ne_zero (D.chord_eq_N_smul_g_u_lift hL hW0
          (omega0_deriv_chord_pos hW0 hStrict (hsub_mem s hs).1 (hsub_mem s hs).2)).1.ne' (hW0 _).ne'
    have hg_cont : Continuous (fun u =>
        inner ℝ (pvec g u) (deriv (deriv g) t) * inner ℝ (deriv (pvec g) u) (deriv g t)) :=
      (hp_C1.continuous.inner continuous_const).mul (hp'_cont.inner continuous_const)
    exact intervalIntegral.integral_comp_mul_deriv hd hd_cont hg_cont
  have hrhs_lim : Tendsto (fun ε : ℝ =>
      ∫ u in (D.u_lift (t - 1 + ε) t)..(D.u_lift (t - ε) t),
        inner ℝ (pvec g u) (deriv (deriv g) t) * inner ℝ (deriv (pvec g) u) (deriv g t))
      (𝓝[>] 0)
      (𝓝 (∫ u in (D.σ_minus t - 1)..(D.σ_plus t),
        inner ℝ (pvec g u) (deriv (deriv g) t) * inner ℝ (deriv (pvec g) u) (deriv g t))) := by
    let ψ : ℝ → ℝ := fun u => inner ℝ (pvec g u) (deriv (deriv g) t) * inner ℝ (deriv (pvec g) u) (deriv g t)
    have hψ_cont : Continuous ψ :=
      (hp_C1.continuous.inner continuous_const).mul (hp'_cont.inner continuous_const)
    let P : ℝ → ℝ := fun x => ∫ u in (0:ℝ)..x, ψ u
    have hP_cont : Continuous P := continuous_iff_continuousAt.mpr fun x =>
      (intervalIntegral.integral_hasDerivAt_right (hψ_cont.intervalIntegrable 0 x)
        (hψ_cont.stronglyMeasurableAtFilter volume (𝓝 x)) hψ_cont.continuousAt).continuousAt
    have hlim_lo : Tendsto (fun ε : ℝ => D.u_lift (t - 1 + ε) t) (𝓝[>] 0) (𝓝 (D.σ_minus t - 1)) :=
      (D.tendsto_u_lift_left_bot hL hPer hC2 hSpeed hW0 hStrict t).comp (tendsto_add_nhdsGT_zero (t - 1))
    have hlim_hi : Tendsto (fun ε : ℝ => D.u_lift (t - ε) t) (𝓝[>] 0) (𝓝 (D.σ_plus t)) :=
      (D.tendsto_u_lift_left_top hL hC2 hSpeed hW0 hStrict t).comp (tendsto_sub_nhdsGT_zero t)
    have hdiff_lim := (hP_cont.continuousAt.tendsto.comp hlim_hi).sub (hP_cont.continuousAt.tendsto.comp hlim_lo)
    have hP_sub : ∀ a b : ℝ, P b - P a = ∫ u in a..b, ψ u := fun a b => by
      dsimp only [P]
      have h := intervalIntegral.integral_add_adjacent_intervals
        (hψ_cont.intervalIntegrable (μ := volume) 0 a) (hψ_cont.intervalIntegrable (μ := volume) a b)
      linarith
    rw [hP_sub] at hdiff_lim
    exact hdiff_lim.congr fun ε => hP_sub _ _
  have heq1 := tendsto_nhds_unique (hlim.congr' hsub_ε) hrhs_lim
  have hshift : ∫ u in (D.σ_minus t - 1)..(D.σ_plus t),
      inner ℝ (pvec g u) (deriv (deriv g) t) * inner ℝ (deriv (pvec g) u) (deriv g t) =
      ∫ u in (D.σ_minus t)..(D.σ_plus t + 1),
        inner ℝ (pvec g u) (deriv (deriv g) t) * inner ℝ (deriv (pvec g) u) (deriv g t) := by
    have h := intervalIntegral.integral_comp_add_right
      (f := fun u => inner ℝ (pvec g u) (deriv (deriv g) t) * inner ℝ (deriv (pvec g) u) (deriv g t))
      (a := D.σ_minus t - 1) (b := D.σ_plus t) (1 : ℝ)
    simp only [sub_add_cancel] at h
    rw [← h]
    refine intervalIntegral.integral_congr fun u _ => ?_
    rw [hp_per u, periodic_deriv hp_per u]
  exact heq1.trans hshift

/-- Exact evaluation of Part B:
`∫_0^1 ∫_s^{s+1} (⟨p(u), g''(t)⟩ - ⟨p(u), g''(s)⟩) * L12(s, t) dt ds = -2π L² Area(K°)`. -/
lemma partB_eq {g : ℝ → Plane} {L : ℝ} (D : ChordData g L) (hL : 0 < L)
    (hPer : Function.Periodic g 1) (hC2 : ContDiff ℝ 2 g)
    (hSpeed : ∀ s, ‖deriv g s‖ = L) (hW0 : ∀ s, 0 < w0 g s) (hK0 : ∀ s, 0 ≤ k0 g s)
    (hStrict : ∀ s t, s < t → t < s + 1 → inner ℝ (pvec g s) (g t) < 1) :
    let L12u : ℝ → ℝ → ℝ := fun s t =>
      -(cCoeff g (D.u_lift s t) / D.N_chord s t) *
        omega0 (g (D.u_lift s t)) (deriv g s) * omega0 (g (D.u_lift s t)) (deriv g t)
    ∫ s in (0:ℝ)..1, (∫ t in s..(s + 1),
      (inner ℝ (pvec g (D.u_lift s t)) (deriv (deriv g) t) -
        inner ℝ (pvec g (D.u_lift s t)) (deriv (deriv g) s)) * L12u s t) =
      -(2 * π * L ^ 2) * ((1 / 2) * ∫ u in (0:ℝ)..1, omega0 (pvec g u) (deriv (pvec g) u)) := by
  intro L12u
  have hg1 : ContDiff ℝ 1 (deriv g) := contDiff_deriv_of_contDiff_two hC2
  have hg''_cont : Continuous (deriv (deriv g)) := continuous_deriv_of_contDiff_one hg1
  have hp_C1 : ContDiff ℝ 1 (pvec g) := by
    rw [contDiff_one_iff_deriv]
    refine ⟨fun x => (hasDerivAt_pvec hC2 hW0 x).differentiableAt, ?_⟩
    have heq : deriv (pvec g) = fun x => (k0 g x / w0 g x ^ 2) • Jrot (g x) :=
      funext fun x => (hasDerivAt_pvec hC2 hW0 x).deriv
    rw [heq]
    have hw_cont : Continuous (w0 g) := by
      have h0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp hC2.continuous
      have h1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp hC2.continuous
      have hd0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp hg1.continuous
      have hd1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp hg1.continuous
      exact (h0.mul hd1).sub (h1.mul hd0)
    have hk_cont : Continuous (k0 g) := by
      have h0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp hg1.continuous
      have h1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp hg1.continuous
      have hd0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp hg''_cont
      have hd1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp hg''_cont
      exact (h0.mul hd1).sub (h1.mul hd0)
    have hJ_cont : Continuous (fun x => Jrot (g x)) := by
      let JCLM : Plane →L[ℝ] Plane :=
        LinearMap.toContinuousLinearMap ⟨⟨Jrot, Jrot_add⟩, fun c x => by simp [Jrot_smul]⟩
      exact JCLM.continuous.comp hC2.continuous
    exact (hk_cont.div (hw_cont.pow 2) (fun x => pow_ne_zero 2 (hW0 x).ne')).smul hJ_cont
  have hp_per : Function.Periodic (pvec g) 1 := fun x => by
    simp only [pvec, w0, hPer x, periodic_deriv hPer x]
  have hp'_cont : Continuous (deriv (pvec g)) := continuous_deriv_of_contDiff_one hp_C1
  have ⟨hpos_s, _, Cbd, hCbd_pos, hbd⟩ := strip_chord_signs_and_bounds hL hPer hC2 hSpeed hW0 hStrict
  have hu_contOn : ContinuousOn (fun p : ℝ × ℝ => D.u_lift p.1 p.2) StripSet := fun p hp =>
    (D.differentiableAt_u_lift hC2 (hpos_s p.1 p.2 hp.1 hp.2)).continuousAt.continuousWithinAt
  have hN_contOn : ContinuousOn (fun p : ℝ × ℝ => D.N_chord p.1 p.2) StripSet := by
    have hnum : ContinuousOn (fun p : ℝ × ℝ => ‖g p.2 - g p.1‖) StripSet :=
      (((hC2.continuous.comp continuous_snd).sub (hC2.continuous.comp continuous_fst)).norm).continuousOn
    have hden : ContinuousOn (fun p : ℝ × ℝ => ‖g (D.u_lift p.1 p.2)‖) StripSet :=
      (hC2.continuous.norm).comp_continuousOn hu_contOn
    refine hnum.div hden fun p _ => norm_ne_zero_iff.mpr fun h0 => ?_
    have := hW0 (D.u_lift p.1 p.2); rw [w0, h0, omega0] at this; simp at this
  have hc_cont : Continuous (cCoeff g) := by
    have hw_cont : Continuous (w0 g) := by
      have h0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp hC2.continuous
      have h1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp hC2.continuous
      have hd0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp hg1.continuous
      have hd1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp hg1.continuous
      exact (h0.mul hd1).sub (h1.mul hd0)
    have hk_cont : Continuous (k0 g) := by
      have h0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp hg1.continuous
      have h1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp hg1.continuous
      have hd0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp hg''_cont
      have hd1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp hg''_cont
      exact (h0.mul hd1).sub (h1.mul hd0)
    exact hk_cont.div (hw_cont.pow 3) (fun x => pow_ne_zero 3 (hW0 x).ne')
  have hc_per : Function.Periodic (cCoeff g) 1 := fun x => by
    simp only [cCoeff, k0, w0, hPer x, periodic_deriv hPer x, periodic_deriv (periodic_deriv hPer) x]
  have hL12_contOn : ContinuousOn (fun p : ℝ × ℝ => L12u p.1 p.2) StripSet := by
    have hgu_cont : ContinuousOn (fun p : ℝ × ℝ => g (D.u_lift p.1 p.2)) StripSet :=
      hC2.continuous.comp_continuousOn hu_contOn
    have h1 : ContinuousOn (fun p : ℝ × ℝ => -(cCoeff g (D.u_lift p.1 p.2) / D.N_chord p.1 p.2)) StripSet :=
      ((hc_cont.comp_continuousOn hu_contOn).div hN_contOn
        (fun p hp => (D.chord_eq_N_smul_g_u_lift hL hW0 (hpos_s p.1 p.2 hp.1 hp.2)).1.ne')).neg
    have hω : ∀ {u v : ℝ × ℝ → Plane}, ContinuousOn u StripSet → ContinuousOn v StripSet →
        ContinuousOn (fun p => omega0 (u p) (v p)) StripSet := fun hu hv => by
      have h0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp_continuousOn hu
      have h1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp_continuousOn hu
      have k0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp_continuousOn hv
      have k1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp_continuousOn hv
      exact (h0.mul k1).sub (h1.mul k0)
    exact (h1.mul (hω hgu_cont (hg1.continuous.comp continuous_fst).continuousOn)).mul
      (hω hgu_cont (hg1.continuous.comp continuous_snd).continuousOn)
  have hper_bdd : ∀ {φ : ℝ → ℝ}, Continuous φ → Function.Periodic φ 1 → ∃ M : ℝ, 0 < M ∧ ∀ x, |φ x| ≤ M := by
    intro φ hφc hφp
    obtain ⟨xm, _, hxm⟩ := isCompact_Icc.exists_isMaxOn (nonempty_Icc.mpr (by norm_num : (0:ℝ) ≤ 1))
      hφc.abs.continuousOn
    refine ⟨max |φ xm| 1, lt_of_lt_of_le one_pos (le_max_right _ _), fun x => ?_⟩
    have hfrac : x - ↑⌊x⌋ ∈ Icc (0:ℝ) 1 := ⟨Int.fract_nonneg x, (Int.fract_lt_one x).le⟩
    have heq : φ (x - ↑⌊x⌋) = φ x := by
      simpa [sub_eq_add_neg] using periodic_add_int hφp (-⌊x⌋) x
    rw [← heq]; exact (hxm hfrac).trans (le_max_left _ _)
  obtain ⟨Mc, hMc, hMc_le⟩ := hper_bdd hc_cont hc_per
  obtain ⟨Mg, hMg, hMg_le⟩ := hper_bdd hC2.continuous.norm (fun x => by simp [hPer x])
  obtain ⟨Mp, hMp, hMp_le⟩ := hper_bdd hp_C1.continuous.norm (fun x => by simp [hp_per x])
  obtain ⟨Mg2, hMg2, hMg2_le⟩ := hper_bdd hg''_cont.norm (fun x => by simp [periodic_deriv (periodic_deriv hPer) x])
  obtain ⟨M12, hM12⟩ : ∃ M12 : ℝ, ∀ p ∈ StripSet, |L12u p.1 p.2| ≤ M12 := by
    refine ⟨Mc * Mg ^ 2 * Cbd * (Mg * L), fun ⟨s, t⟩ hp => ?_⟩
    have ⟨hNc_pos, hNc_eq⟩ := D.chord_eq_N_smul_g_u_lift hL hW0 (hpos_s s t hp.1 hp.2)
    have hωs_div : |omega0 (g (D.u_lift s t)) (deriv g s)| / D.N_chord s t ≤ Mg ^ 2 * Cbd := by
      have h1 : omega0 (g (D.u_lift s t)) (deriv g s) = omega0 (g t - g s) (deriv g s) / D.N_chord s t := by
        rw [hNc_eq, omega0_smul_left]; field_simp [hNc_pos.ne']
      rw [h1, abs_div, abs_of_pos hNc_pos, div_div, ← sq]
      have hNsq : D.N_chord s t ^ 2 = ‖g t - g s‖ ^ 2 / ‖g (D.u_lift s t)‖ ^ 2 := by
        dsimp only [ChordData.N_chord]; rw [div_pow]
      rw [hNsq, div_div_eq_mul_div, mul_comm, mul_div_assoc]
      have hb := (hbd s t hp.1 hp.2).1
      have hgn : ‖g (D.u_lift s t)‖ ≤ Mg := by simpa [abs_of_nonneg (norm_nonneg _)] using hMg_le (D.u_lift s t)
      exact mul_le_mul (pow_le_pow_left₀ (norm_nonneg _) hgn 2) hb (by positivity) (by positivity)
    have hωt_le : |omega0 (g (D.u_lift s t)) (deriv g t)| ≤ Mg * L := by
      rw [← inner_Jrot]
      have h1 : |inner ℝ (Jrot (g (D.u_lift s t))) (deriv g t)| ≤ ‖g (D.u_lift s t)‖ * L := by
        have h := abs_real_inner_le_norm (Jrot (g (D.u_lift s t))) (deriv g t)
        rwa [norm_Jrot, hSpeed t] at h
      exact h1.trans (mul_le_mul_of_nonneg_right
        (by simpa [abs_of_nonneg (norm_nonneg _)] using hMg_le (D.u_lift s t)) hL.le)
    have heq : -(cCoeff g (D.u_lift s t) / D.N_chord s t) *
        omega0 (g (D.u_lift s t)) (deriv g s) * omega0 (g (D.u_lift s t)) (deriv g t) =
        -(cCoeff g (D.u_lift s t) * (omega0 (g (D.u_lift s t)) (deriv g s) / D.N_chord s t) *
          omega0 (g (D.u_lift s t)) (deriv g t)) := by ring
    dsimp only [L12u]
    rw [heq, abs_neg, abs_mul, abs_mul, abs_div, abs_of_pos hNc_pos]
    calc |cCoeff g (D.u_lift s t)| * (|omega0 (g (D.u_lift s t)) (deriv g s)| / D.N_chord s t) *
          |omega0 (g (D.u_lift s t)) (deriv g t)|
        ≤ Mc * (Mg ^ 2 * Cbd) * (Mg * L) := by
          apply mul_le_mul (mul_le_mul (hMc_le _) hωs_div (by positivity) hMc.le) hωt_le (abs_nonneg _) (by positivity)
      _ = Mc * Mg ^ 2 * Cbd * (Mg * L) := by ring
  let f1 : ℝ × ℝ → ℝ := fun p => inner ℝ (pvec g (D.u_lift p.1 p.2)) (deriv (deriv g) p.2) * L12u p.1 p.2
  let f2 : ℝ × ℝ → ℝ := fun p => inner ℝ (pvec g (D.u_lift p.1 p.2)) (deriv (deriv g) p.1) * L12u p.1 p.2
  have hf1_cont : ContinuousOn f1 StripSet :=
    ((hp_C1.continuous.comp_continuousOn hu_contOn).inner
      (hg''_cont.comp continuous_snd).continuousOn).mul hL12_contOn
  have hf2_cont : ContinuousOn f2 StripSet :=
    ((hp_C1.continuous.comp_continuousOn hu_contOn).inner
      (hg''_cont.comp continuous_fst).continuousOn).mul hL12_contOn
  have hf1_bdd : ∀ p ∈ StripSet, |f1 p| ≤ (Mp * Mg2) * max M12 0 := fun p hp => by
    dsimp only [f1]; rw [abs_mul]
    have h1 : |inner ℝ (pvec g (D.u_lift p.1 p.2)) (deriv (deriv g) p.2)| ≤ Mp * Mg2 :=
      (abs_real_inner_le_norm _ _).trans
        (mul_le_mul (by simpa [abs_of_nonneg (norm_nonneg _)] using hMp_le _)
          (by simpa [abs_of_nonneg (norm_nonneg _)] using hMg2_le _) (norm_nonneg _) hMp.le)
    exact mul_le_mul h1 ((hM12 p hp).trans (le_max_left _ _)) (abs_nonneg _) (by positivity)
  have hf2_bdd : ∀ p ∈ StripSet, |f2 p| ≤ (Mp * Mg2) * max M12 0 := fun p hp => by
    dsimp only [f2]; rw [abs_mul]
    have h1 : |inner ℝ (pvec g (D.u_lift p.1 p.2)) (deriv (deriv g) p.1)| ≤ Mp * Mg2 :=
      (abs_real_inner_le_norm _ _).trans
        (mul_le_mul (by simpa [abs_of_nonneg (norm_nonneg _)] using hMp_le _)
          (by simpa [abs_of_nonneg (norm_nonneg _)] using hMg2_le _) (norm_nonneg _) hMp.le)
    exact mul_le_mul h1 ((hM12 p hp).trans (le_max_left _ _)) (abs_nonneg _) (by positivity)
  have hterm2_inner := fun s =>
    partB_term2_inner D hL hPer hC2 hSpeed hW0 hStrict hp_C1 hu_contOn hN_contOn
      (fun _ _ => rfl) hf2_cont hf2_bdd s
  have hterm1_inner := fun t =>
    partB_term1_inner D hL hPer hC2 hSpeed hW0 hStrict hp_C1 hp_per hu_contOn hN_contOn
      (fun _ _ => rfl) hf1_cont hf1_bdd t
  have hf1_per : ∀ s t, s < t → t < s + 1 → f1 (s + 1, t + 1) = f1 (s, t) := fun s t _ _ => by
    have hu := D.u_lift_shift hPer s t
    have hN : D.N_chord (s + 1) (t + 1) = D.N_chord s t := by
      dsimp only [ChordData.N_chord]; rw [hu, hPer s, hPer t, hPer (D.u_lift s t)]
    have hL12 : L12u (s + 1) (t + 1) = L12u s t := by
      dsimp only [L12u]; rw [hu, hN, hc_per, hPer, periodic_deriv hPer s, periodic_deriv hPer t]
    dsimp only [f1]; rw [hu, hp_per, periodic_deriv (periodic_deriv hPer) t, hL12]
  have hfub1 := integral_strip_fubini_periodic hf1_cont ⟨_, hf1_bdd⟩ hf1_per
  have hinner_split : ∀ s : ℝ,
      ∫ t in s..(s + 1),
        (inner ℝ (pvec g (D.u_lift s t)) (deriv (deriv g) t) -
          inner ℝ (pvec g (D.u_lift s t)) (deriv (deriv g) s)) * L12u s t =
      (∫ t in s..(s + 1), f1 (s, t)) + (∫ t in s..(s + 1), (-f2 (s, t))) := by
    intro s
    have hpt : ∀ t, (inner ℝ (pvec g (D.u_lift s t)) (deriv (deriv g) t) -
          inner ℝ (pvec g (D.u_lift s t)) (deriv (deriv g) s)) * L12u s t =
        f1 (s, t) + (-f2 (s, t)) := fun t => by dsimp only [f1, f2]; ring
    simp_rw [hpt]
    have hi1 := (integral_Ioo_tendsto_shrink (by linarith : s < s + 1)
      (hf1_cont.comp (continuous_const.prodMk continuous_id).continuousOn (fun t ht => ht))
      (fun t ht => hf1_bdd (s, t) ht)).1
    have hi2 := (integral_Ioo_tendsto_shrink (by linarith : s < s + 1)
      ((hf2_cont.comp (continuous_const.prodMk continuous_id).continuousOn (fun t ht => ht)).neg)
      (fun t ht => by
        dsimp only [Function.comp_apply, Pi.neg_apply, id]
        rw [abs_neg]; exact hf2_bdd (s, t) ht)).1
    exact intervalIntegral.integral_add hi1 hi2
  simp_rw [hinner_split]
  have hθt_c : Continuous D.θ_tan := continuous_iff_continuousAt.mpr fun x => (D.hθ_tan_deriv x).continuousAt
  have hσp_c : Continuous D.σ_plus := D.hθ_inv_cont.comp hθt_c
  have hσm_c : Continuous D.σ_minus := D.hθ_inv_cont.comp (hθt_c.add continuous_const)
  have houter2_cont' : Continuous (fun s => ∫ u in (D.σ_plus s)..(D.σ_minus s),
      inner ℝ (pvec g u) (deriv (deriv g) s) * inner ℝ (deriv (pvec g) u) (deriv g s)) :=
    continuous_inner_integral_moving hp_C1.continuous hp'_cont hg1.continuous hg''_cont hσp_c hσm_c
  have houter2_cont : Continuous (fun s => ∫ t in s..(s + 1), (-f2 (s, t))) := by
    simpa only [hterm2_inner] using houter2_cont'
  have houter1_cont : Continuous (fun t => ∫ u in (D.σ_minus t)..(D.σ_plus t + 1),
      inner ℝ (pvec g u) (deriv (deriv g) t) * inner ℝ (deriv (pvec g) u) (deriv g t)) :=
    continuous_inner_integral_moving hp_C1.continuous hp'_cont hg1.continuous hg''_cont hσm_c
      (hσp_c.add continuous_const)
  have houter1_int : IntervalIntegrable (fun s => ∫ t in s..(s + 1), f1 (s, t)) volume 0 1 := by
    let f1_0 : ℝ × ℝ → ℝ := StripSet.indicator f1
    have hf1_0_meas : AEStronglyMeasurable f1_0 volume :=
      (aestronglyMeasurable_indicator_iff isOpen_stripSet.measurableSet).mpr
        (hf1_cont.aestronglyMeasurable isOpen_stripSet.measurableSet)
    have hint_2d : Integrable f1_0 ((volume.restrict (Ioc (0:ℝ) 1)).prod (volume.restrict (Ioc (0:ℝ) 2))) := by
      rw [Measure.prod_restrict, ← Measure.volume_eq_prod]
      have hfin : (volume : Measure (ℝ × ℝ)) (Ioc (0:ℝ) 1 ×ˢ Ioc (0:ℝ) 2) ≠ ⊤ := by
        rw [Measure.volume_eq_prod, Measure.prod_prod]
        exact ENNReal.mul_ne_top measure_Ioc_lt_top.ne measure_Ioc_lt_top.ne
      refine Integrable.mono' (integrableOn_const (C := (Mp * Mg2) * max M12 0) (hs := hfin))
        hf1_0_meas.restrict (Eventually.of_forall fun p => ?_)
      by_cases hp : p ∈ StripSet
      · simp only [f1_0, indicator_of_mem hp, Real.norm_eq_abs]; exact hf1_bdd p hp
      · simp only [f1_0, indicator_of_notMem hp, norm_zero]; positivity
    have hint_left := hint_2d.integral_prod_left
    refine (intervalIntegrable_iff_integrableOn_Ioc_of_le (by norm_num)).mpr ?_
    refine hint_left.congr ?_
    filter_upwards [ae_restrict_mem measurableSet_Ioc] with s hs
    rw [intervalIntegral.integral_of_le (by linarith : s ≤ s + 1)]
    have hsub : Ioo s (s + 1) ⊆ Ioc (0:ℝ) 2 := fun t ht =>
      ⟨by linarith [hs.1, ht.1], by linarith [hs.2, ht.2]⟩
    have heq : ∀ t ∈ Ioc (0:ℝ) 2, f1_0 (s, t) = (Ioo s (s + 1)).indicator (fun y => f1 (s, y)) t := by
      intro t _
      by_cases ht : t ∈ Ioo s (s + 1)
      · have hst : (s, t) ∈ StripSet := ht; simp [f1_0, hst, ht, indicator_of_mem]
      · have hst : (s, t) ∉ StripSet := ht; simp [f1_0, hst, ht, indicator_of_notMem]
    rw [setIntegral_congr_fun measurableSet_Ioc heq,
      setIntegral_indicator measurableSet_Ioo, inter_eq_right.mpr hsub, integral_Ioc_eq_integral_Ioo]
  rw [intervalIntegral.integral_add houter1_int (houter2_cont.intervalIntegrable 0 1), hfub1]
  simp_rw [hterm1_inner, hterm2_inner]
  rw [← intervalIntegral.integral_add (houter1_cont.intervalIntegrable 0 1) (houter2_cont'.intervalIntegrable 0 1)]
  have hglue : ∀ s : ℝ,
      (∫ u in (D.σ_minus s)..(D.σ_plus s + 1),
        inner ℝ (pvec g u) (deriv (deriv g) s) * inner ℝ (deriv (pvec g) u) (deriv g s)) +
      (∫ u in (D.σ_plus s)..(D.σ_minus s),
        inner ℝ (pvec g u) (deriv (deriv g) s) * inner ℝ (deriv (pvec g) u) (deriv g s)) =
      -(k0 g s) * ((1 / 2) * ∫ u in (0:ℝ)..1, omega0 (pvec g u) (deriv (pvec g) u)) := by
    intro s
    let ψ : ℝ → ℝ := fun u => inner ℝ (pvec g u) (deriv (deriv g) s) * inner ℝ (deriv (pvec g) u) (deriv g s)
    have hψc : Continuous ψ :=
      (hp_C1.continuous.inner continuous_const).mul (hp'_cont.inner continuous_const)
    have hψp : Function.Periodic ψ 1 := fun u => by simp only [ψ, hp_per u, periodic_deriv hp_per u]
    rw [add_comm, intervalIntegral.integral_add_adjacent_intervals
      (hψc.intervalIntegrable (μ := volume) _ _) (hψc.intervalIntegrable (μ := volume) _ _)]
    have hper_int : ∫ u in (D.σ_plus s)..(D.σ_plus s + 1), ψ u = ∫ u in (0:ℝ)..1, ψ u := by
      simpa using hψp.intervalIntegral_add_eq (D.σ_plus s) 0
    rw [hper_int]
    have hibp := intervalIntegral_ibp_inner_omega0 hp_per hp_C1 (deriv g s) (deriv (deriv g) s)
    rw [omega0_antisymm] at hibp
    dsimp only [ψ, k0] at hibp ⊢
    linarith
  simp_rw [hglue, intervalIntegral.integral_mul_const]
  have hk_turn := turning_angle_integral_eq_two_pi hL hPer hC2 hSpeed hW0 hK0 hStrict
  have hk_int : ∫ s in (0:ℝ)..1, (-k0 g s) = -(2 * π * L ^ 2) := by
    rw [intervalIntegral.integral_neg]
    have hmul : ∫ s in (0:ℝ)..1, k0 g s = L ^ 2 * ∫ s in (0:ℝ)..1, k0 g s / L ^ 2 := by
      rw [← intervalIntegral.integral_const_mul]
      refine intervalIntegral.integral_congr fun s _ => ?_
      field_simp [hL.ne']
    rw [hmul, hk_turn]; ring
  rw [hk_int]

/-! ### Part 7: 2D Change of Variables `(s, t) ↦ (u, q)` and Lower Bound on Part A -/

private lemma prod_clm_det (a b c d : ℝ) :
    ((a • ContinuousLinearMap.fst ℝ ℝ ℝ + b • ContinuousLinearMap.snd ℝ ℝ ℝ).prod
      (c • ContinuousLinearMap.fst ℝ ℝ ℝ + d • ContinuousLinearMap.snd ℝ ℝ ℝ)).det =
      a * d - b * c := by
  let L : (ℝ × ℝ) →L[ℝ] (ℝ × ℝ) :=
    (a • ContinuousLinearMap.fst ℝ ℝ ℝ + b • ContinuousLinearMap.snd ℝ ℝ ℝ).prod
      (c • ContinuousLinearMap.fst ℝ ℝ ℝ + d • ContinuousLinearMap.snd ℝ ℝ ℝ)
  let e : (ℝ × ℝ) ≃ₗ[ℝ] (Fin 2 → ℝ) :=
    { toFun := fun p => ![p.1, p.2]
      invFun := fun f => (f 0, f 1)
      left_inv := fun ⟨x, y⟩ => by simp
      right_inv := fun f => by ext i; fin_cases i <;> simp
      map_add' := fun ⟨x1, y1⟩ ⟨x2, y2⟩ => by ext i; fin_cases i <;> simp
      map_smul' := fun r ⟨x, y⟩ => by ext i; fin_cases i <;> simp }
  let B : Module.Basis (Fin 2) ℝ (ℝ × ℝ) := Module.Basis.ofEquivFun e
  change LinearMap.det L.toLinearMap = a * d - b * c
  rw [← LinearMap.det_toMatrix B L.toLinearMap, Matrix.det_fin_two]
  have hB0 : B 0 = ((1 : ℝ), (0 : ℝ)) := by
    apply e.injective; ext i; fin_cases i <;> simp [B, e]
  have hB1 : B 1 = ((0 : ℝ), (1 : ℝ)) := by
    apply e.injective; ext i; fin_cases i <;> simp [B, e]
  have h00 : LinearMap.toMatrix B B L.toLinearMap 0 0 = a := by
    rw [LinearMap.toMatrix_apply, hB0]; simp [B, L, e]
  have h01 : LinearMap.toMatrix B B L.toLinearMap 0 1 = b := by
    rw [LinearMap.toMatrix_apply, hB1]; simp [B, L, e]
  have h10 : LinearMap.toMatrix B B L.toLinearMap 1 0 = c := by
    rw [LinearMap.toMatrix_apply, hB0]; simp [B, L, e]
  have h11 : LinearMap.toMatrix B B L.toLinearMap 1 1 = d := by
    rw [LinearMap.toMatrix_apply, hB1]; simp [B, L, e]
  rw [h00, h01, h10, h11]

namespace ChordData

variable {g : ℝ → Plane} {L : ℝ} (D : ChordData g L)

noncomputable def q_min (u : ℝ) : ℝ := omega0 (g u) (g (D.s_min u))
noncomputable def q_max (u : ℝ) : ℝ := omega0 (g u) (g (D.s_max u))
noncomputable def Phi (p : ℝ × ℝ) : ℝ × ℝ := (D.u_lift p.1 p.2, omega0 (g (D.u_lift p.1 p.2)) (g p.1))

def D_u : Set (ℝ × ℝ) := {p : ℝ × ℝ | p ∈ StripSet ∧ 0 < D.u_lift p.1 p.2 ∧ D.u_lift p.1 p.2 < 1}
def Omega_uq : Set (ℝ × ℝ) := {r : ℝ × ℝ | 0 < r.1 ∧ r.1 < 1 ∧ D.q_min r.1 < r.2 ∧ r.2 < D.q_max r.1}

lemma omega0_g_deriv_eq_sin (u x : ℝ) :
    omega0 (g u) (deriv g x) = L * ‖g u‖ * Real.sin (D.θ_tan x - D.θ_g u) := by
  conv_lhs => rw [D.hθ_g_eq u, D.hθ_tan_eq x]
  rw [omega0_smul_left, omega0_smul_right]
  simp only [omega0, mkPlane_zero, mkPlane_one, Real.sin_sub]
  ring

lemma s_min_lt_s_max (u : ℝ) : D.s_min u < D.s_max u :=
  D.hθ_tan_inv_mono (by linarith [Real.pi_pos])

lemma s_max_sub_one_lt_s_min (u : ℝ) : D.s_max u - 1 < D.s_min u := by
  have h1 : D.s_max u - 1 = D.θ_tan_inv (D.θ_g u - π) := by
    have hsh := D.hθ_tan_inv_shift (D.θ_g u - π)
    have heq : D.θ_g u - π + 2 * π = D.θ_g u + π := by ring
    rw [heq] at hsh; dsimp only [s_max]; linarith
  rw [h1]
  exact D.hθ_tan_inv_mono (by linarith [Real.pi_pos])

lemma hu_strictMono_and_strictAnti (hL : 0 < L) (hC2 : ContDiff ℝ 2 g) (hW0 : ∀ x, 0 < w0 g x) (u : ℝ) :
    StrictMonoOn (fun x => omega0 (g u) (g x)) (Icc (D.s_min u) (D.s_max u)) ∧
    StrictAntiOn (fun x => omega0 (g u) (g x)) (Icc (D.s_max u - 1) (D.s_min u)) ∧
    (∀ x ∈ Ioo (D.s_min u) (D.s_max u), 0 < omega0 (g u) (deriv g x)) ∧
    (∀ x ∈ Ioo (D.s_max u - 1) (D.s_min u), omega0 (g u) (deriv g x) < 0) := by
  have hgu_pos : 0 < ‖g u‖ := norm_pos_iff.mpr fun h0 => by
    have := hW0 u; rw [w0, h0, omega0] at this; simp at this
  have hderiv : ∀ x, HasDerivAt (fun y => omega0 (g u) (g y)) (omega0 (g u) (deriv g x)) x := fun x => by
    have h := hasDerivAt_omega0 (hasDerivAt_const x (g u)) ((hC2.differentiable (by norm_num) x).hasDerivAt)
    exact h.congr_deriv (by simp [omega0])
  have hcont : Continuous (fun y => omega0 (g u) (g y)) :=
    continuous_iff_continuousAt.mpr fun x => (hderiv x).continuousAt
  have hpos : ∀ x ∈ Ioo (D.s_min u) (D.s_max u), 0 < omega0 (g u) (deriv g x) := fun x hx => by
    rw [D.omega0_g_deriv_eq_sin]
    have h1 : D.θ_g u < D.θ_tan x := by rw [← D.hθ_tan_inv_right (D.θ_g u)]; exact D.hθ_tan_mono hx.1
    have h2 : D.θ_tan x < D.θ_g u + π := by rw [← D.hθ_tan_inv_right (D.θ_g u + π)]; exact D.hθ_tan_mono hx.2
    exact mul_pos (mul_pos hL hgu_pos) (Real.sin_pos_of_pos_of_lt_pi (by linarith) (by linarith))
  have hneg : ∀ x ∈ Ioo (D.s_max u - 1) (D.s_min u), omega0 (g u) (deriv g x) < 0 := fun x hx => by
    rw [D.omega0_g_deriv_eq_sin]
    have h1 : D.θ_g u - π < D.θ_tan x := by
      have hsh : D.θ_tan (D.s_max u - 1) = D.θ_g u - π := by
        have h := D.hθ_tan_shift (D.s_max u - 1); simp only [sub_add_cancel] at h
        have h2 : D.θ_tan (D.s_max u) = D.θ_g u + π := D.hθ_tan_inv_right _
        linarith
      rw [← hsh]; exact D.hθ_tan_mono hx.1
    have h2 : D.θ_tan x < D.θ_g u := by rw [← D.hθ_tan_inv_right (D.θ_g u)]; exact D.hθ_tan_mono hx.2
    have hsin_neg : Real.sin (D.θ_tan x - D.θ_g u) < 0 := by
      have h := Real.sin_pos_of_pos_of_lt_pi (x := -(D.θ_tan x - D.θ_g u)) (by linarith) (by linarith)
      rw [Real.sin_neg] at h; linarith
    exact mul_neg_of_pos_of_neg (mul_pos hL hgu_pos) hsin_neg
  have hmono : StrictMonoOn (fun x => omega0 (g u) (g x)) (Icc (D.s_min u) (D.s_max u)) := by
    apply strictMonoOn_of_deriv_pos (convex_Icc _ _) hcont.continuousOn
    intro x hx; rw [interior_Icc] at hx; rw [(hderiv x).deriv]; exact hpos x hx
  have hanti : StrictAntiOn (fun x => omega0 (g u) (g x)) (Icc (D.s_max u - 1) (D.s_min u)) := by
    apply strictAntiOn_of_deriv_neg (convex_Icc _ _) hcont.continuousOn
    intro x hx; rw [interior_Icc] at hx; rw [(hderiv x).deriv]; exact hneg x hx
  exact ⟨hmono, hanti, hpos, hneg⟩

lemma strip_mem_branches (hL : 0 < L) (hPer : Function.Periodic g 1) (hC2 : ContDiff ℝ 2 g)
    (hW0 : ∀ x, 0 < w0 g x)
    (hStrict : ∀ s t, s < t → t < s + 1 → inner ℝ (pvec g s) (g t) < 1)
    {s t : ℝ} (hst : s < t) (hts1 : t < s + 1) :
    let u := D.u_lift s t
    D.s_max u - 1 < s ∧ s < D.s_min u ∧ D.s_min u < t ∧ t < D.s_max u ∧
    D.q_min u < omega0 (g u) (g s) ∧ omega0 (g u) (g s) < D.q_max u ∧
    omega0 (g u) (g t) = omega0 (g u) (g s) := by
  intro u
  have hpos := omega0_deriv_chord_pos hW0 hStrict hst hts1
  have ⟨hNc_pos, hNc_eq⟩ := D.chord_eq_N_smul_g_u_lift hL hW0 hpos
  have hgu_pos : 0 < ‖g u‖ := norm_pos_iff.mpr fun h0 => by
    have := hW0 u; rw [w0, h0, omega0] at this; simp at this
  have ⟨hα1, hα2⟩ := D.α_chord_bounds hpos
  have hθgu : D.θ_g u = D.α_chord s t := D.hθ_inv_right _
  have hs_hi : s < D.s_min u := by
    rw [← D.hθ_tan_inv_left s]; exact D.hθ_tan_inv_mono (by linarith)
  have hs_lo : D.s_max u - 1 < s := by
    have hsh : D.s_max u - 1 = D.θ_tan_inv (D.θ_g u - π) := by
      have h := D.hθ_tan_inv_shift (D.θ_g u - π)
      have heq : D.θ_g u - π + 2 * π = D.θ_g u + π := by ring
      rw [heq] at h; dsimp only [s_max]; linarith
    rw [hsh, ← D.hθ_tan_inv_left s]
    exact D.hθ_tan_inv_mono (by linarith)
  -- For t: s_max u - 1 < s < t < s + 1 < s_min u + 1, and omega0 (g u) (deriv g t) > 0!
  have hωt_pos : 0 < omega0 (g u) (deriv g t) := by
    have hneg_t : omega0 (deriv g t) (g t - g s) < 0 := by
      have h := omega0_deriv_chord_pos hW0 hStrict hts1 (by linarith)
      rw [hPer s] at h
      have : omega0 (deriv g t) (g s - g t) = -omega0 (deriv g t) (g t - g s) := by simp [omega0]; ring
      linarith
    have h1 : omega0 (g t - g s) (deriv g t) = D.N_chord s t * omega0 (g u) (deriv g t) := by
      rw [hNc_eq, omega0_smul_left]
    rw [omega0_antisymm] at h1
    nlinarith
  have hsin_pos : 0 < Real.sin (D.θ_tan t - D.θ_g u) := by
    rw [D.omega0_g_deriv_eq_sin] at hωt_pos
    exact (mul_pos_iff_of_pos_left (mul_pos hL hgu_pos)).mp hωt_pos
  have ht_lo_θ : D.θ_g u - π < D.θ_tan t := by
    have h := D.hθ_tan_mono (hs_lo.trans hst)
    have hsh : D.θ_tan (D.s_max u - 1) = D.θ_g u - π := by
      have h1 := D.hθ_tan_shift (D.s_max u - 1); simp only [sub_add_cancel] at h1
      have h2 : D.θ_tan (D.s_max u) = D.θ_g u + π := D.hθ_tan_inv_right _
      linarith
    linarith
  have ht_hi_θ : D.θ_tan t < D.θ_g u + 2 * π := by
    have h := D.hθ_tan_mono (hts1.trans (by linarith : s + 1 < D.s_min u + 1))
    rw [D.hθ_tan_shift, s_min, D.hθ_tan_inv_right] at h; exact h
  have ht_gt : D.θ_g u < D.θ_tan t := by
    by_contra hle; push Not at hle
    have hsn : Real.sin (D.θ_tan t - D.θ_g u) ≤ 0 := by
      have h := Real.sin_nonneg_of_nonneg_of_le_pi (x := -(D.θ_tan t - D.θ_g u)) (by linarith) (by linarith)
      rw [Real.sin_neg] at h; linarith
    linarith
  have ht_lt : D.θ_tan t < D.θ_g u + π := by
    by_contra hge; push Not at hge
    have hsn : Real.sin (D.θ_tan t - D.θ_g u) ≤ 0 := by
      have h := Real.sin_nonneg_of_nonneg_of_le_pi (x := D.θ_tan t - D.θ_g u - π) (by linarith) (by linarith)
      rw [Real.sin_sub_pi] at h; linarith
    linarith
  have ht_lo : D.s_min u < t := by rw [← D.hθ_tan_inv_left t]; exact D.hθ_tan_inv_mono ht_gt
  have ht_hi : t < D.s_max u := by rw [← D.hθ_tan_inv_left t]; exact D.hθ_tan_inv_mono ht_lt
  have ⟨_, hanti, _, _⟩ := D.hu_strictMono_and_strictAnti hL hC2 hW0 u
  have hq_lo : D.q_min u < omega0 (g u) (g s) :=
    hanti ⟨hs_lo.le, hs_hi.le⟩ ⟨(D.s_max_sub_one_lt_s_min u).le, le_rfl⟩ hs_hi
  have hq_hi : omega0 (g u) (g s) < D.q_max u := by
    have hper_max : omega0 (g u) (g (D.s_max u - 1)) = D.q_max u := by
      have h1 : g (D.s_max u - 1) = g (D.s_max u) := by
        have := (hPer (D.s_max u - 1)).symm; simpa using this
      dsimp only [q_max]; rw [h1]
    rw [← hper_max]
    exact hanti ⟨le_rfl, (D.s_max_sub_one_lt_s_min u).le⟩ ⟨hs_lo.le, hs_hi.le⟩ hs_lo
  have hqt : omega0 (g u) (g t) = omega0 (g u) (g s) := by
    have hsub : omega0 (g u) (g t) - omega0 (g u) (g s) = omega0 (g u) (g t - g s) := (omega0_sub_right _ _ _).symm
    rw [hNc_eq, omega0_smul_right, omega0_self, mul_zero] at hsub
    linarith
  exact ⟨hs_lo, hs_hi, ht_lo, ht_hi, hq_lo, hq_hi, hqt⟩

lemma phi_injOn_strip (hL : 0 < L) (hPer : Function.Periodic g 1) (hC2 : ContDiff ℝ 2 g)
    (hW0 : ∀ x, 0 < w0 g x)
    (hStrict : ∀ s t, s < t → t < s + 1 → inner ℝ (pvec g s) (g t) < 1) :
    Set.InjOn D.Phi StripSet := by
  intro ⟨s1, t1⟩ hp1 ⟨s2, t2⟩ hp2 heq
  have hu : D.u_lift s1 t1 = D.u_lift s2 t2 := congrArg Prod.fst heq
  have hq : omega0 (g (D.u_lift s1 t1)) (g s1) = omega0 (g (D.u_lift s2 t2)) (g s2) := congrArg Prod.snd heq
  rw [← hu] at hq
  set u := D.u_lift s1 t1
  have b1 := D.strip_mem_branches hL hPer hC2 hW0 hStrict hp1.1 hp1.2
  have b2 := D.strip_mem_branches hL hPer hC2 hW0 hStrict hp2.1 hp2.2
  rw [← hu] at b2
  have ⟨hmono, hanti, _, _⟩ := D.hu_strictMono_and_strictAnti hL hC2 hW0 u
  have hs_eq : s1 = s2 := hanti.injOn ⟨b1.1.le, b1.2.1.le⟩ ⟨b2.1.le, b2.2.1.le⟩ hq
  have hqt : omega0 (g u) (g t1) = omega0 (g u) (g t2) := by rw [b1.2.2.2.2.2.2, b2.2.2.2.2.2.2, hq]
  have ht_eq : t1 = t2 := hmono.injOn ⟨b1.2.2.1.le, b1.2.2.2.1.le⟩ ⟨b2.2.2.1.le, b2.2.2.2.1.le⟩ hqt
  exact Prod.ext hs_eq ht_eq

lemma phi_image_Du (hL : 0 < L) (hPer : Function.Periodic g 1) (hC2 : ContDiff ℝ 2 g)
    (hW0 : ∀ x, 0 < w0 g x)
    (hStrict : ∀ s t, s < t → t < s + 1 → inner ℝ (pvec g s) (g t) < 1) :
    D.Phi '' D.D_u = D.Omega_uq := by
  ext ⟨u, q⟩
  constructor
  · rintro ⟨⟨s, t⟩, ⟨hst, hu0, hu1⟩, heq⟩
    have hu_eq : D.u_lift s t = u := congrArg Prod.fst heq
    have hq_eq : omega0 (g (D.u_lift s t)) (g s) = q := congrArg Prod.snd heq
    have br := D.strip_mem_branches hL hPer hC2 hW0 hStrict hst.1 hst.2
    rw [hu_eq] at br hu0 hu1 hq_eq
    exact ⟨hu0, hu1, hq_eq ▸ br.2.2.2.2.1, hq_eq ▸ br.2.2.2.2.2.1⟩
  · rintro ⟨hu0, hu1, hq_lo, hq_hi⟩
    have hcont_h : Continuous (fun x => omega0 (g u) (g x)) := by
      have h0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp hC2.continuous
      have h1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp hC2.continuous
      exact (continuous_const.mul h1).sub (continuous_const.mul h0)
    have ⟨hmono, hanti, _, hneg⟩ := D.hu_strictMono_and_strictAnti hL hC2 hW0 u
    -- Find t ∈ (s_min u, s_max u) with h_u t = q
    obtain ⟨t, ht_mem, ht_eq⟩ := intermediate_value_Icc (D.s_min_lt_s_max u).le hcont_h.continuousOn
      (show q ∈ Icc (D.q_min u) (D.q_max u) from ⟨hq_lo.le, hq_hi.le⟩)
    have ht_lo : D.s_min u < t := by
      rcases eq_or_lt_of_le ht_mem.1 with rfl | h; · exact absurd ht_eq hq_lo.ne
      · exact h
    have ht_hi : t < D.s_max u := by
      rcases eq_or_lt_of_le ht_mem.2 with rfl | h; · exact absurd ht_eq hq_hi.ne'
      · exact h
    -- Find s ∈ (s_max u - 1, s_min u) with h_u s = q
    have hper_max : omega0 (g u) (g (D.s_max u - 1)) = D.q_max u := by
      have h1 : g (D.s_max u - 1) = g (D.s_max u) := by
        have := (hPer (D.s_max u - 1)).symm; simpa using this
      dsimp only [q_max]; rw [h1]
    obtain ⟨s, hs_mem, hs_eq⟩ := intermediate_value_Icc' (D.s_max_sub_one_lt_s_min u).le hcont_h.continuousOn
      (show q ∈ Icc (D.q_min u) (omega0 (g u) (g (D.s_max u - 1))) from ⟨hq_lo.le, hper_max ▸ hq_hi.le⟩)
    have hs_lo : D.s_max u - 1 < s := by
      rcases eq_or_lt_of_le hs_mem.1 with rfl | h; · exact absurd (hper_max ▸ hs_eq) hq_hi.ne'
      · exact h
    have hs_hi : s < D.s_min u := by
      rcases eq_or_lt_of_le hs_mem.2 with rfl | h; · exact absurd hs_eq hq_lo.ne
      · exact h
    have hst : s < t := hs_hi.trans ht_lo
    have hts1 : t < s + 1 := by linarith [ht_hi, hs_lo]
    -- Show D.u_lift s t = u!
    have hpos_st := omega0_deriv_chord_pos hW0 hStrict hst hts1
    have hω_s_neg : omega0 (g u) (deriv g s) < 0 := hneg s ⟨hs_lo, hs_hi⟩
    dsimp only at ht_eq hs_eq
    have hω_ch : omega0 (g u) (g t - g s) = 0 := by rw [omega0_sub_right, ht_eq, hs_eq, sub_self]
    have hcr := cramer_2d (g u) (deriv g s) (g t - g s)
    rw [hω_ch, zero_smul, zero_sub] at hcr
    -- (-omega0 (g u) (deriv g s)) • (g t - g s) = omega0 (deriv g s) (g t - g s) • g u
    have hlam_pos : 0 < omega0 (deriv g s) (g t - g s) / (-omega0 (g u) (deriv g s)) :=
      div_pos hpos_st (by linarith)
    have hvec_eq : g t - g s = (omega0 (deriv g s) (g t - g s) / (-omega0 (g u) (deriv g s))) • g u := by
      have h1 : (-omega0 (g u) (deriv g s)) • (g t - g s) = omega0 (deriv g s) (g t - g s) • g u := by
        rw [neg_smul]; exact hcr
      have h2 := congrArg (((-omega0 (g u) (deriv g s))⁻¹) • ·) h1
      rw [smul_smul, smul_smul, inv_mul_cancel₀ (by linarith), one_smul] at h2
      refine h2.trans ?_; congr 1; ring
    -- Therefore (1/‖g t - g s‖) • (g t - g s) = (cos (θ_g u), sin (θ_g u)) = (cos (α_chord s t), sin (α_chord s t))
    have hgu_ne : g u ≠ 0 := fun h0 => by have := hW0 u; rw [w0, h0, omega0] at this; simp at this
    have hv_ne : g t - g s ≠ 0 := fun h0 => by rw [h0, omega0] at hpos_st; simp at hpos_st
    have hunit_eq : mkPlane (Real.cos (D.α_chord s t)) (Real.sin (D.α_chord s t)) =
        mkPlane (Real.cos (D.θ_g u)) (Real.sin (D.θ_g u)) := by
      rw [← D.α_chord_unit_eq hL hpos_st]
      let lam := omega0 (deriv g s) (g t - g s) / (-omega0 (g u) (deriv g s))
      have hlam_p : 0 < lam := hlam_pos
      have hveq : g t - g s = lam • g u := hvec_eq
      have hnorm_v : ‖g t - g s‖ = lam * ‖g u‖ := by
        rw [hveq, norm_smul, Real.norm_of_nonneg hlam_p.le]
      calc (1 / ‖g t - g s‖) • (g t - g s)
          = (1 / (lam * ‖g u‖)) • (lam • (‖g u‖ • mkPlane (Real.cos (D.θ_g u)) (Real.sin (D.θ_g u)))) := by
              rw [hnorm_v, hveq]; congr 2; exact D.hθ_g_eq u
        _ = ((1 / (lam * ‖g u‖)) * lam * ‖g u‖) • mkPlane (Real.cos (D.θ_g u)) (Real.sin (D.θ_g u)) := by
              rw [smul_smul, smul_smul, mul_assoc]
        _ = mkPlane (Real.cos (D.θ_g u)) (Real.sin (D.θ_g u)) := by
              have h1 : ‖g u‖ ≠ 0 := norm_ne_zero_iff.mpr hgu_ne
              have h2 : lam ≠ 0 := hlam_p.ne'
              have hfac : 1 / (lam * ‖g u‖) * lam * ‖g u‖ = 1 := by field_simp [h1, h2]
              rw [hfac, one_smul]
    have hcos : Real.cos (D.α_chord s t) = Real.cos (D.θ_g u) := congrArg (fun v : Plane => v 0) hunit_eq
    have hsin : Real.sin (D.α_chord s t) = Real.sin (D.θ_g u) := congrArg (fun v : Plane => v 1) hunit_eq
    have hcexp : Complex.exp ((D.α_chord s t - D.θ_g u : ℝ) * Complex.I) = 1 := by
      rw [Complex.exp_mul_I, ← Complex.ofReal_cos, ← Complex.ofReal_sin]
      have hc : Real.cos (D.α_chord s t - D.θ_g u) = 1 := by
        rw [Real.cos_sub, hcos, hsin, ← sq, ← sq, Real.cos_sq_add_sin_sq]
      have hs : Real.sin (D.α_chord s t - D.θ_g u) = 0 := by rw [Real.sin_sub, hcos, hsin]; ring
      rw [hc, hs]; simp
    obtain ⟨m, hm⟩ := Complex.exp_eq_one_iff.mp hcexp
    have hm_real : D.α_chord s t - D.θ_g u = (m : ℝ) * (2 * π) := by
      have := congrArg Complex.im hm; simp at this; linarith
    -- Both α_chord s t and θ_g u lie in (θ_tan s, θ_tan s + π), so |α_chord s t - θ_g u| < π ⇒ m = 0!
    have ⟨hα1, hα2⟩ := D.α_chord_bounds hpos_st
    have hθ1 : D.θ_tan s < D.θ_g u := by rw [← D.hθ_tan_inv_right (D.θ_g u)]; exact D.hθ_tan_mono hs_hi
    have hθ2 : D.θ_g u < D.θ_tan s + π := by
      have h := D.hθ_tan_mono hs_lo
      have hsh : D.θ_tan (D.s_max u - 1) = D.θ_g u - π := by
        have h1 := D.hθ_tan_shift (D.s_max u - 1); simp only [sub_add_cancel] at h1
        have h2 : D.θ_tan (D.s_max u) = D.θ_g u + π := D.hθ_tan_inv_right _
        linarith
      linarith
    have hm0 : m = 0 := by
      have hlt1 : (m : ℝ) < 1 := by nlinarith [Real.pi_pos]
      have hgt1 : (-1 : ℝ) < (m : ℝ) := by nlinarith [Real.pi_pos]
      have hm1 : m < 1 := by exact_mod_cast hlt1
      have hm2 : -1 < m := by exact_mod_cast hgt1
      omega
    have hα_eq_θ : D.α_chord s t = D.θ_g u := by rw [hm0] at hm_real; simp at hm_real; linarith
    have hu_eq : D.u_lift s t = u := by dsimp only [u_lift]; rw [hα_eq_θ, D.hθ_inv_left]
    refine ⟨(s, t), ⟨⟨hst, hts1⟩, hu_eq ▸ hu0, hu_eq ▸ hu1⟩, Prod.ext hu_eq ?_⟩
    dsimp only [Phi]; rw [hu_eq]; exact hs_eq

lemma hasFDerivAt_phi (hL : 0 < L) (hC2 : ContDiff ℝ 2 g) (hW0 : ∀ x, 0 < w0 g x)
    (hStrict : ∀ s t, s < t → t < s + 1 → inner ℝ (pvec g s) (g t) < 1)
    {p : ℝ × ℝ} (hp : p ∈ StripSet) :
    let u := D.u_lift p.1 p.2
    let us := -omega0 (g u) (deriv g p.1) / (D.N_chord p.1 p.2 * w0 g u)
    let ut := omega0 (g u) (deriv g p.2) / (D.N_chord p.1 p.2 * w0 g u)
    let Cug := omega0 (deriv g u) (g p.1)
    HasFDerivAt D.Phi
      ((us • ContinuousLinearMap.fst ℝ ℝ ℝ + ut • ContinuousLinearMap.snd ℝ ℝ ℝ).prod
        ((Cug * us + omega0 (g u) (deriv g p.1)) • ContinuousLinearMap.fst ℝ ℝ ℝ +
          (Cug * ut) • ContinuousLinearMap.snd ℝ ℝ ℝ)) p := by
  intro u us ut Cug
  have hfdu := D.hasFDerivAt_u_lift hL hC2 hW0 hStrict hp
  have hg_diff : Differentiable ℝ g := hC2.differentiable (by norm_num)
  have hgu_diff : DifferentiableAt ℝ (fun q : ℝ × ℝ => g (D.u_lift q.1 q.2)) p :=
    (hg_diff u).comp p hfdu.differentiableAt
  have hgs_diff : DifferentiableAt ℝ (fun q : ℝ × ℝ => g q.1) p :=
    (hg_diff p.1).comp p differentiableAt_fst
  have hcoord : ∀ {f : ℝ × ℝ → Plane}, DifferentiableAt ℝ f p → ∀ i : Fin 2,
      DifferentiableAt ℝ (fun q => f q i) p := fun hf i =>
    ((EuclideanSpace.proj (𝕜 := ℝ) i).differentiableAt).comp p hf
  have hq_diff : DifferentiableAt ℝ (fun q : ℝ × ℝ => omega0 (g (D.u_lift q.1 q.2)) (g q.1)) p := by
    have heq : (fun q : ℝ × ℝ => omega0 (g (D.u_lift q.1 q.2)) (g q.1)) =
        fun q => g (D.u_lift q.1 q.2) 0 * g q.1 1 - g (D.u_lift q.1 q.2) 1 * g q.1 0 := funext fun _ => rfl
    rw [heq]
    exact ((hcoord hgu_diff 0).mul (hcoord hgs_diff 1)).sub ((hcoord hgu_diff 1).mul (hcoord hgs_diff 0))
  have hq_d1 : HasDerivAt (fun x => omega0 (g (D.u_lift x p.2)) (g x))
      (Cug * us + omega0 (g u) (deriv g p.1)) p.1 := by
    have hgu_x : HasDerivAt (fun x => g (D.u_lift x p.2)) (us • deriv g u) p.1 :=
      ((hg_diff u).hasDerivAt).scomp p.1 (D.hasDerivAt_u_lift_left hL hC2 hW0 hStrict hp.1 hp.2)
    have h := hasDerivAt_omega0 hgu_x (hg_diff p.1).hasDerivAt
    refine h.congr_deriv ?_
    rw [omega0_smul_left]; dsimp only [Cug, u]; ring
  have hq_d2 : HasDerivAt (fun y => omega0 (g (D.u_lift p.1 y)) (g p.1)) (Cug * ut) p.2 := by
    have hgu_y : HasDerivAt (fun y => g (D.u_lift p.1 y)) (ut • deriv g u) p.2 :=
      ((hg_diff u).hasDerivAt).scomp p.2 (D.hasDerivAt_u_lift_right hL hC2 hW0 hStrict hp.1 hp.2)
    have h := hasDerivAt_omega0 hgu_y (hasDerivAt_const p.2 (g p.1))
    refine h.congr_deriv ?_
    rw [omega0_smul_left, show omega0 (g (D.u_lift p.1 p.2)) 0 = 0 by simp [omega0], add_zero]
    dsimp only [Cug, u]; ring
  have hfdq := hasFDerivAt_prod_of_differentiableAt hq_diff hq_d1 hq_d2
  exact hfdu.prodMk hfdq

end ChordData

/-- Fundamental-domain invariance for the diagonal `ℤ`-shift `(s, t) ↦ (s + 1, t + 1)` on `StripSet`:
`∫⁻_{F_s} H = ∫⁻_{D_u} H`. -/
private lemma lintegral_fundamental_domain_eq {g : ℝ → Plane} {L : ℝ} (D : ChordData g L)
    (hL : 0 < L) (hPer : Function.Periodic g 1) (hC2 : ContDiff ℝ 2 g)
    (hW0 : ∀ x, 0 < w0 g x)
    (hStrict : ∀ s t, s < t → t < s + 1 → inner ℝ (pvec g s) (g t) < 1)
    {H : ℝ × ℝ → ENNReal}
    (hH_per : ∀ s t, s < t → t < s + 1 → H (s + 1, t + 1) = H (s, t)) :
    ∫⁻ p in {p : ℝ × ℝ | p ∈ StripSet ∧ 0 ≤ p.1 ∧ p.1 < 1}, H p =
      ∫⁻ p in D.D_u, H p := by
  let Fs : Set (ℝ × ℝ) := {p : ℝ × ℝ | p ∈ StripSet ∧ 0 ≤ p.1 ∧ p.1 < 1}
  let Du' : Set (ℝ × ℝ) := {p : ℝ × ℝ | p ∈ StripSet ∧ 0 ≤ D.u_lift p.1 p.2 ∧ D.u_lift p.1 p.2 < 1}
  have hu_contOn : ContinuousOn (fun p : ℝ × ℝ => D.u_lift p.1 p.2) StripSet := fun p hp =>
    (D.differentiableAt_u_lift hC2 (omega0_deriv_chord_pos hW0 hStrict hp.1 hp.2)).continuousAt.continuousWithinAt
  have hFs_meas : MeasurableSet Fs :=
    isOpen_stripSet.measurableSet.inter
      ((measurableSet_le measurable_const measurable_fst).inter (measurableSet_lt measurable_fst measurable_const))
  have hDu_open : IsOpen D.D_u := by
    rw [Metric.isOpen_iff]
    intro p ⟨hp_s, hu0, hu1⟩
    have hcont := (D.differentiableAt_u_lift hC2 (omega0_deriv_chord_pos hW0 hStrict hp_s.1 hp_s.2)).continuousAt
    have h1 : StripSet ∈ 𝓝 p := isOpen_stripSet.mem_nhds hp_s
    have h2 : {q : ℝ × ℝ | 0 < D.u_lift q.1 q.2 ∧ D.u_lift q.1 q.2 < 1} ∈ 𝓝 p :=
      hcont.preimage_mem_nhds (Ioo_mem_nhds hu0 hu1)
    obtain ⟨ε, hε, hball⟩ := Metric.mem_nhds_iff.mp (Filter.inter_mem h1 h2)
    exact ⟨ε, hε, hball⟩
  have hDu'_meas : MeasurableSet Du' := by
    have h1 : IsClosed (StripSet \ {p : ℝ × ℝ | 0 < D.u_lift p.1 p.2}) → True := fun _ => trivial
    -- Easier: Du' = StripSet ∩ {u_lift ≥ 0} ∩ {u_lift < 1} is measurable because StripSet.indicator u_lift is measurable!
    have hopen_lt : IsOpen {p : ℝ × ℝ | p ∈ StripSet ∧ D.u_lift p.1 p.2 < 1} := by
      rw [Metric.isOpen_iff]; intro p ⟨hp_s, hu1⟩
      have hcont := (D.differentiableAt_u_lift hC2 (omega0_deriv_chord_pos hW0 hStrict hp_s.1 hp_s.2)).continuousAt
      obtain ⟨ε, hε, hball⟩ := Metric.mem_nhds_iff.mp
        (Filter.inter_mem (isOpen_stripSet.mem_nhds hp_s) (hcont.preimage_mem_nhds (Iio_mem_nhds hu1)))
      exact ⟨ε, hε, hball⟩
    have hopen_neg : IsOpen {p : ℝ × ℝ | p ∈ StripSet ∧ D.u_lift p.1 p.2 < 0} := by
      rw [Metric.isOpen_iff]; intro p ⟨hp_s, hu0⟩
      have hcont := (D.differentiableAt_u_lift hC2 (omega0_deriv_chord_pos hW0 hStrict hp_s.1 hp_s.2)).continuousAt
      obtain ⟨ε, hε, hball⟩ := Metric.mem_nhds_iff.mp
        (Filter.inter_mem (isOpen_stripSet.mem_nhds hp_s) (hcont.preimage_mem_nhds (Iio_mem_nhds hu0)))
      exact ⟨ε, hε, hball⟩
    have heq : Du' = {p : ℝ × ℝ | p ∈ StripSet ∧ D.u_lift p.1 p.2 < 1} \
        {p : ℝ × ℝ | p ∈ StripSet ∧ D.u_lift p.1 p.2 < 0} := by
      ext p; simp only [Du', Set.mem_ofPred_eq, Set.mem_sdiff, not_and, not_lt]
      constructor
      · rintro ⟨hs, h0, h1⟩; exact ⟨⟨hs, h1⟩, fun _ => h0⟩
      · rintro ⟨⟨hs, h1⟩, h0⟩; exact ⟨hs, h0 hs, h1⟩
    rw [heq]; exact hopen_lt.measurableSet.diff hopen_neg.measurableSet
  -- Integer shift periodicity
  have hu_Z : ∀ n : ℤ, ∀ s t, D.u_lift (s + n) (t + n) = D.u_lift s t + n := by
    intro n s t
    have h1 := shift_add_int (f := fun k => D.u_lift (s + k) (t + k)) (T := 1)
      (fun k => by
        have h := D.u_lift_shift hPer (s + k) (t + k)
        simpa [add_assoc] using h) n 0
    simpa using h1
  have hH_Z : ∀ n : ℤ, ∀ p ∈ StripSet, H (p + ((n : ℝ), (n : ℝ))) = H p := by
    intro n ⟨s, t⟩ hp
    have h1 := periodic_add_int (f := fun k => H (s + k, t + k))
      (fun k => by
        have h := hH_per (s + k) (t + k) (by linarith [hp.1]) (by linarith [hp.2])
        simpa [add_assoc] using h) n 0
    simpa using h1
  -- Bounded integer range for n
  obtain ⟨K, hK⟩ : ∃ K : ℕ, ∀ p ∈ Fs, |D.u_lift p.1 p.2| ≤ K := by
    obtain ⟨K, hK⟩ := exists_nat_gt (max |D.σ_plus 0| |D.σ_minus 1| + 1)
    refine ⟨K, fun ⟨s, t⟩ ⟨hp, hs0, hs1⟩ => ?_⟩
    have ⟨hlo, hhi⟩ := D.u_lift_bounds (omega0_deriv_chord_pos hW0 hStrict hp.1 hp.2)
    have hσp_mono : Monotone D.σ_plus := fun a b hab => D.hθ_inv_mono.monotone (D.hθ_tan_mono.monotone hab)
    have hσm_mono : Monotone D.σ_minus := fun a b hab => D.hθ_inv_mono.monotone (by linarith [D.hθ_tan_mono.monotone hab])
    have h1 : D.σ_plus 0 < D.u_lift s t := lt_of_le_of_lt (hσp_mono hs0) hlo
    have h2 : D.u_lift s t < D.σ_minus 1 := lt_of_lt_of_le hhi (hσm_mono hs1.le)
    rw [abs_le]
    have hm1 := le_max_left |D.σ_plus 0| |D.σ_minus 1|
    have hm2 := le_max_right |D.σ_plus 0| |D.σ_minus 1|
    constructor <;> linarith [neg_abs_le (D.σ_plus 0), le_abs_self (D.σ_minus 1)]
  obtain ⟨M, hM⟩ : ∃ M : ℕ, ∀ p ∈ Du', |p.1| ≤ M := by
    obtain ⟨M, hM⟩ := exists_nat_gt (max |D.s_max 0 - 1| |D.s_min 1| + 1)
    refine ⟨M, fun ⟨s, t⟩ ⟨hp, hu0, hu1⟩ => ?_⟩
    have br := D.strip_mem_branches hL hPer hC2 hW0 hStrict hp.1 hp.2
    have hsm_mono : Monotone D.s_min := fun a b hab => D.hθ_tan_inv_mono.monotone (D.hθ_g_mono.monotone hab)
    have hsM_mono : Monotone D.s_max := fun a b hab => D.hθ_tan_inv_mono.monotone (by linarith [D.hθ_g_mono.monotone hab])
    have h1 : D.s_max 0 - 1 < s := lt_of_le_of_lt (by linarith [hsM_mono hu0]) br.1
    have h2 : s < D.s_min 1 := lt_of_lt_of_le br.2.1 (hsm_mono hu1.le)
    rw [abs_le]
    have hm1 := le_max_left |D.s_max 0 - 1| |D.s_min 1|
    have hm2 := le_max_right |D.s_max 0 - 1| |D.s_min 1|
    constructor <;> linarith [neg_abs_le (D.s_max 0 - 1), le_abs_self (D.s_min 1)]
  let N : ℤ := (max K M : ℕ) + 2
  let S : Finset ℤ := Finset.Icc (-N) N
  let A : ℤ → Set (ℝ × ℝ) := fun n => Fs ∩ ((fun p : ℝ × ℝ => p + ((n : ℝ), (n : ℝ))) ⁻¹' Du')
  let B : ℤ → Set (ℝ × ℝ) := fun n => ((fun p : ℝ × ℝ => p + ((n : ℝ), (n : ℝ))) '' Fs) ∩ Du'
  have hFs_eq : Fs = ⋃ n ∈ S, A n := by
    ext p; simp only [mem_iUnion, A, mem_inter_iff, mem_preimage, exists_prop]
    constructor
    · intro hp
      set n : ℤ := -⌊D.u_lift p.1 p.2⌋
      have hfl1 : (⌊D.u_lift p.1 p.2⌋ : ℝ) ≤ D.u_lift p.1 p.2 := Int.floor_le _
      have hfl2 : D.u_lift p.1 p.2 < (⌊D.u_lift p.1 p.2⌋ : ℝ) + 1 := Int.lt_floor_add_one _
      have hbd := hK p hp
      rw [abs_le] at hbd
      have hn_mem : n ∈ S := by
        simp only [S, Finset.mem_Icc]
        have h1 : -(K : ℝ) - 1 < (⌊D.u_lift p.1 p.2⌋ : ℝ) := by linarith
        have h2 : (⌊D.u_lift p.1 p.2⌋ : ℝ) ≤ (K : ℝ) := by linarith
        have hi1 : -(K : ℤ) - 1 < ⌊D.u_lift p.1 p.2⌋ := by exact_mod_cast h1
        have hi2 : ⌊D.u_lift p.1 p.2⌋ ≤ (K : ℤ) := by exact_mod_cast h2
        dsimp only [n, N]; omega
      refine ⟨n, hn_mem, hp, ⟨⟨by change p.1 + n < p.2 + n; linarith [hp.1.1],
        by change p.2 + n < p.1 + n + 1; linarith [hp.1.2]⟩, ?_, ?_⟩⟩
      · have hsh := hu_Z n p.1 p.2
        change 0 ≤ D.u_lift (p.1 + n) (p.2 + n)
        rw [hsh]; dsimp only [n]; push_cast; linarith
      · have hsh := hu_Z n p.1 p.2
        change D.u_lift (p.1 + n) (p.2 + n) < 1
        rw [hsh]; dsimp only [n]; push_cast; linarith
    · rintro ⟨_, _, hp, _⟩; exact hp
  have hDu'_eq : Du' = ⋃ n ∈ S, B n := by
    ext q; simp only [mem_iUnion, B, mem_inter_iff, mem_image, exists_prop]
    constructor
    · intro hq
      set n : ℤ := ⌊q.1⌋
      have hfl1 : (⌊q.1⌋ : ℝ) ≤ q.1 := Int.floor_le _
      have hfl2 : q.1 < (⌊q.1⌋ : ℝ) + 1 := Int.lt_floor_add_one _
      have hbd := hM q hq
      rw [abs_le] at hbd
      have hn_mem : n ∈ S := by
        simp only [S, Finset.mem_Icc]
        have h1 : -(M : ℝ) - 1 < (⌊q.1⌋ : ℝ) := by linarith
        have h2 : (⌊q.1⌋ : ℝ) ≤ (M : ℝ) := by linarith
        have hi1 : -(M : ℤ) - 1 < ⌊q.1⌋ := by exact_mod_cast h1
        have hi2 : ⌊q.1⌋ ≤ (M : ℤ) := by exact_mod_cast h2
        dsimp only [n, N]; omega
      refine ⟨n, hn_mem, ⟨(q.1 - n, q.2 - n), ⟨⟨by linarith [hq.1.1], by linarith [hq.1.2]⟩, by linarith, by linarith⟩,
        Prod.ext (by dsimp; ring) (by dsimp; ring)⟩, hq⟩
    · rintro ⟨_, _, _, hq⟩; exact hq
  have hA_disj : (S : Set ℤ).PairwiseDisjoint A := by
    intro n1 _ n2 _ hne
    change Disjoint (A n1) (A n2)
    rw [Set.disjoint_left]; intro p hp1 hp2
    have h1 := hp1.2.2; have h2 := hp2.2.2
    have hs1 := hu_Z n1 p.1 p.2; have hs2 := hu_Z n2 p.1 p.2
    change 0 ≤ D.u_lift (p.1 + n1) (p.2 + n1) ∧ D.u_lift (p.1 + n1) (p.2 + n1) < 1 at h1
    change 0 ≤ D.u_lift (p.1 + n2) (p.2 + n2) ∧ D.u_lift (p.1 + n2) (p.2 + n2) < 1 at h2
    rw [hs1] at h1; rw [hs2] at h2
    have hlt1 : (n1 : ℝ) - (n2 : ℝ) < 1 := by linarith
    have hlt2 : (n2 : ℝ) - (n1 : ℝ) < 1 := by linarith
    have hi1 : n1 - n2 < 1 := by exact_mod_cast hlt1
    have hi2 : n2 - n1 < 1 := by exact_mod_cast hlt2
    exact hne (by omega)
  have hB_disj : (S : Set ℤ).PairwiseDisjoint B := by
    intro n1 _ n2 _ hne
    change Disjoint (B n1) (B n2)
    rw [Set.disjoint_left]; intro q hq1 hq2
    rcases hq1.1 with ⟨p1, hp1, heq1⟩
    rcases hq2.1 with ⟨p2, hp2, heq2⟩
    have h1 := congrArg Prod.fst heq1; have h2 := congrArg Prod.fst heq2
    change p1.1 + n1 = q.1 at h1; change p2.1 + n2 = q.1 at h2
    have hlt1 : (n1 : ℝ) - (n2 : ℝ) < 1 := by linarith [hp1.2.1, hp1.2.2, hp2.2.1, hp2.2.2]
    have hlt2 : (n2 : ℝ) - (n1 : ℝ) < 1 := by linarith [hp1.2.1, hp1.2.2, hp2.2.1, hp2.2.2]
    have hi1 : n1 - n2 < 1 := by exact_mod_cast hlt1
    have hi2 : n2 - n1 < 1 := by exact_mod_cast hlt2
    exact hne (by omega)
  have hA_meas : ∀ n ∈ S, MeasurableSet (A n) := fun n _ =>
    hFs_meas.inter (hDu'_meas.preimage (measurable_id.add measurable_const))
  have hB_meas : ∀ n ∈ S, MeasurableSet (B n) := fun n _ => by
    have himg : (fun p : ℝ × ℝ => p + ((n : ℝ), (n : ℝ))) '' Fs =
        (fun q : ℝ × ℝ => q + (-(n : ℝ), -(n : ℝ))) ⁻¹' Fs := by
      ext ⟨x, y⟩; simp only [mem_image, mem_preimage, Prod.exists, Prod.mk_add_mk, Prod.mk.injEq]
      constructor
      · rintro ⟨a, b, hab, rfl, rfl⟩; simpa using hab
      · intro h; exact ⟨x + -n, y + -n, h, by ring, by ring⟩
    dsimp only [B]; rw [himg]
    exact (hFs_meas.preimage (measurable_id.add measurable_const)).inter hDu'_meas
  have hpiece : ∀ n ∈ S, ∫⁻ p in A n, H p = ∫⁻ q in B n, H q := fun n _ => by
    have himg : (fun p : ℝ × ℝ => p + ((n : ℝ), (n : ℝ))) '' A n = B n := by
      ext q; simp only [A, B, mem_image, mem_inter_iff, mem_preimage]
      constructor
      · rintro ⟨p, ⟨hpF, hpD⟩, rfl⟩; exact ⟨⟨p, hpF, rfl⟩, hpD⟩
      · rintro ⟨⟨p, hpF, rfl⟩, hqD⟩; exact ⟨p, ⟨hpF, hqD⟩, rfl⟩
    rw [← lintegral_indicator (hA_meas n ‹_›), ← lintegral_indicator (hB_meas n ‹_›)]
    have htr := lintegral_add_right_eq_self (μ := volume) ((B n).indicator H) ((n : ℝ), (n : ℝ))
    rw [← htr]
    congr 1; funext p
    by_cases hp : p ∈ A n
    · have hpB : p + ((n : ℝ), (n : ℝ)) ∈ B n := by rw [← himg]; exact ⟨p, hp, rfl⟩
      simp only [indicator_of_mem hp, indicator_of_mem hpB]
      exact (hH_Z n p hp.1.1).symm
    · have hpB : p + ((n : ℝ), (n : ℝ)) ∉ B n := by
        rw [← himg]; rintro ⟨p', hp', heq⟩; exact hp (add_right_cancel heq ▸ hp')
      simp only [indicator_of_notMem hp, indicator_of_notMem hpB]
  have hFs_Du' : ∫⁻ p in Fs, H p = ∫⁻ p in Du', H p := by
    rw [hFs_eq, lintegral_biUnion_finset hA_disj hA_meas,
      hDu'_eq, lintegral_biUnion_finset hB_disj hB_meas]
    exact Finset.sum_congr rfl hpiece
  -- Finally Du' \ D.D_u = {p ∈ StripSet | D.u_lift p.1 p.2 = 0} has 2D Lebesgue measure 0!
  have hdiff_zero : (volume : Measure (ℝ × ℝ)) (Du' \ D.D_u) = 0 := by
    have hmeas_d : MeasurableSet (Du' \ D.D_u) := hDu'_meas.diff hDu_open.measurableSet
    rw [Measure.volume_eq_prod, Measure.prod_apply hmeas_d]
    refine lintegral_eq_zero_iff (measurable_measure_prodMk_left hmeas_d) |>.mpr ?_
    refine Eventually.of_forall fun s => ?_
    -- For fixed s, t ↦ D.u_lift s t is strictly increasing on Ioo s (s + 1), so at most one t has u_lift s t = 0!
    have hsub : (Prod.mk s ⁻¹' (Du' \ D.D_u)).Subsingleton := by
      intro t1 ht1 t2 ht2
      have hu1 : D.u_lift s t1 = 0 := by
        have h1 : 0 ≤ D.u_lift s t1 := ht1.1.2.1
        have h2 : ¬(0 < D.u_lift s t1) := fun h => ht1.2 ⟨ht1.1.1, h, ht1.1.2.2⟩
        linarith
      have hu2 : D.u_lift s t2 = 0 := by
        have h1 : 0 ≤ D.u_lift s t2 := ht2.1.2.1
        have h2 : ¬(0 < D.u_lift s t2) := fun h => ht2.2 ⟨ht2.1.1, h, ht2.1.2.2⟩
        linarith
      have hstrict_t : StrictMonoOn (fun y => D.u_lift s y) (Ioo s (s + 1)) := by
        apply strictMonoOn_of_deriv_pos (convex_Ioo s (s + 1))
        · intro y hy
          exact (D.hasDerivAt_u_lift_right hL hC2 hW0 hStrict hy.1 hy.2).continuousAt.continuousWithinAt
        · intro y hy; rw [interior_Ioo] at hy
          rw [(D.hasDerivAt_u_lift_right hL hC2 hW0 hStrict hy.1 hy.2).deriv]
          have hpos := omega0_deriv_chord_pos hW0 hStrict hy.1 hy.2
          have ⟨hNc_pos, hNc_eq⟩ := D.chord_eq_N_smul_g_u_lift hL hW0 hpos
          have hωt_pos : 0 < omega0 (g (D.u_lift s y)) (deriv g y) := by
            have h := omega0_deriv_chord_pos hW0 hStrict hy.2 (by linarith [hy.1])
            rw [hPer s] at h
            have h1 : omega0 (deriv g y) (g s - g y) = -omega0 (deriv g y) (g y - g s) := by simp [omega0]; ring
            have h2 : omega0 (g y - g s) (deriv g y) = D.N_chord s y * omega0 (g (D.u_lift s y)) (deriv g y) := by
              rw [hNc_eq, omega0_smul_left]
            rw [omega0_antisymm] at h2
            nlinarith
          exact div_pos hωt_pos (mul_pos hNc_pos (hW0 _))
      exact hstrict_t.injOn ht1.1.1 ht2.1.1 (hu1.trans hu2.symm)
    exact hsub.countable.measure_zero volume
  have hDu'_eq_Du : ∫⁻ p in Du', H p = ∫⁻ p in D.D_u, H p := by
    have hsub : D.D_u ⊆ Du' := fun p ⟨hp, h0, h1⟩ => ⟨hp, h0.le, h1⟩
    have hunion : Du' = D.D_u ∪ (Du' \ D.D_u) := (union_sdiff_cancel hsub).symm
    rw [hunion, lintegral_union (hDu'_meas.diff hDu_open.measurableSet) disjoint_sdiff_self_right,
      setLIntegral_measure_zero _ _ hdiff_zero, add_zero]
  exact hFs_Du'.trans hDu'_eq_Du

/-- Inner `q`-integral lower bound for fixed `u ∈ (0, 1)`:
`∫⁻ q in Ioo (q_min u) (q_max u), ENNReal.ofReal ((ω_t - ω_s)² / N) ≥ ENNReal.ofReal ((L⁴ / (4 Area(K))) ‖g u‖⁴)`. -/
private lemma inner_q_lower_bound {g : ℝ → Plane} {L : ℝ} (D : ChordData g L)
    (hL : 0 < L) (hPer : Function.Periodic g 1) (hC2 : ContDiff ℝ 2 g)
    (hW0 : ∀ x, 0 < w0 g x)
    (hStrict : ∀ s t, s < t → t < s + 1 → inner ℝ (pvec g s) (g t) < 1)
    (hPetty : ∀ y : Plane, ∫ s in (0:ℝ)..1, omega0 y (deriv g s) ^ 2 = (L ^ 2 / 2) * ‖y‖ ^ 2)
    {u : ℝ} (hu0 : 0 < u) (hu1 : u < 1)
    {A_uq : ℝ × ℝ → ℝ}
    (hAuq_eq : ∀ s t, (s, t) ∈ D.D_u →
      A_uq (D.Phi (s, t)) = (k0 g (D.u_lift s t) ^ 2 / w0 g (D.u_lift s t) ^ 5) *
        ((omega0 (g (D.u_lift s t)) (deriv g t) - omega0 (g (D.u_lift s t)) (deriv g s)) ^ 2 / D.N_chord s t)) :
    let AreaK := (1 / 2) * ∫ s in (0:ℝ)..1, w0 g s
    ENNReal.ofReal ((L ^ 4 / (4 * AreaK)) * (k0 g u ^ 2 / w0 g u ^ 5) * ‖g u‖ ^ 4) ≤
      ∫⁻ q in Ioo (D.q_min u) (D.q_max u), ENNReal.ofReal (A_uq (u, q)) := by
  intro AreaK
  have hgu_pos : 0 < ‖g u‖ := norm_pos_iff.mpr fun h0 => by
    have := hW0 u; rw [w0, h0, omega0] at this; simp at this
  have hAreaK_pos : 0 < AreaK := by
    have hw_cont : Continuous (w0 g) := by
      have hg1 : ContDiff ℝ 1 (deriv g) := contDiff_deriv_of_contDiff_two hC2
      have h0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp hC2.continuous
      have h1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp hC2.continuous
      have hd0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp hg1.continuous
      have hd1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp hg1.continuous
      exact (h0.mul hd1).sub (h1.mul hd0)
    have hint_pos : 0 < ∫ s in (0:ℝ)..1, w0 g s :=
      intervalIntegral.integral_pos (by norm_num) hw_cont.continuousOn (fun x _ => (hW0 x).le) ⟨0, by norm_num, hW0 0⟩
    dsimp only [AreaK]; linarith
  -- Construct inverse branches s_dec, t_inc on Ioo (q_min u) (q_max u) from Phi '' D_u = Omega_uq
  have himg := D.phi_image_Du hL hPer hC2 hW0 hStrict
  have hex : ∀ q ∈ Ioo (D.q_min u) (D.q_max u),
      ∃ p ∈ D.D_u, D.Phi p = (u, q) := fun q hq => by
    have hmem : (u, q) ∈ D.Phi '' D.D_u := himg.symm ▸ ⟨hu0, hu1, hq.1, hq.2⟩
    exact hmem
  let s_dec : ℝ → ℝ := fun q => if hq : q ∈ Ioo (D.q_min u) (D.q_max u) then (hex q hq).choose.1 else 0
  let t_inc : ℝ → ℝ := fun q => if hq : q ∈ Ioo (D.q_min u) (D.q_max u) then (hex q hq).choose.2 else 0
  have hbranch : ∀ q ∈ Ioo (D.q_min u) (D.q_max u),
      (s_dec q, t_inc q) ∈ D.D_u ∧ D.Phi (s_dec q, t_inc q) = (u, q) ∧
      D.u_lift (s_dec q) (t_inc q) = u ∧
      D.s_max u - 1 < s_dec q ∧ s_dec q < D.s_min u ∧
      D.s_min u < t_inc q ∧ t_inc q < D.s_max u ∧
      omega0 (g u) (g (s_dec q)) = q ∧ omega0 (g u) (g (t_inc q)) = q := by
    intro q hq
    have h1 := (hex q hq).choose_spec
    have hs_eq : s_dec q = (hex q hq).choose.1 := by dsimp only [s_dec]; rw [dite_eq_left_of_eq_true (eq_true hq)]
    have ht_eq : t_inc q = (hex q hq).choose.2 := by dsimp only [t_inc]; rw [dite_eq_left_of_eq_true (eq_true hq)]
    rw [hs_eq, ht_eq]
    have hu_eq : D.u_lift (hex q hq).choose.1 (hex q hq).choose.2 = u := congrArg Prod.fst h1.2
    have hq_eq : omega0 (g (D.u_lift (hex q hq).choose.1 (hex q hq).choose.2)) (g (hex q hq).choose.1) = q :=
      congrArg Prod.snd h1.2
    rw [hu_eq] at hq_eq
    have br := D.strip_mem_branches hL hPer hC2 hW0 hStrict h1.1.1.1 h1.1.1.2
    rw [hu_eq] at br
    exact ⟨h1.1, h1.2, hu_eq, br.1, br.2.1, br.2.2.1, br.2.2.2.1, hq_eq, br.2.2.2.2.2.2.trans hq_eq⟩
  have ⟨hmono_h, hanti_h, hpos_h, hneg_h⟩ := D.hu_strictMono_and_strictAnti hL hC2 hW0 u
  have hq_lt : D.q_min u < D.q_max u :=
    hmono_h ⟨le_rfl, (D.s_min_lt_s_max u).le⟩ ⟨(D.s_min_lt_s_max u).le, le_rfl⟩ (D.s_min_lt_s_max u)
  -- Strict monotonicity & continuity of t_inc and s_dec on Ioo (q_min u) (q_max u)
  have ht_mono : StrictMonoOn t_inc (Ioo (D.q_min u) (D.q_max u)) := by
    intro q1 hq1 q2 hq2 h12
    have b1 := hbranch q1 hq1; have b2 := hbranch q2 hq2
    by_contra hge; push Not at hge
    have hle := hmono_h.monotoneOn ⟨b2.2.2.2.2.2.1.le, b2.2.2.2.2.2.2.1.le⟩
      ⟨b1.2.2.2.2.2.1.le, b1.2.2.2.2.2.2.1.le⟩ hge
    rw [b1.2.2.2.2.2.2.2.2, b2.2.2.2.2.2.2.2.2] at hle; linarith
  have hs_anti : StrictAntiOn s_dec (Ioo (D.q_min u) (D.q_max u)) := by
    intro q1 hq1 q2 hq2 h12
    have b1 := hbranch q1 hq1; have b2 := hbranch q2 hq2
    by_contra hle; push Not at hle
    have hge := hanti_h.antitoneOn ⟨b1.2.2.2.1.le, b1.2.2.2.2.1.le⟩
      ⟨b2.2.2.2.1.le, b2.2.2.2.2.1.le⟩ hle
    rw [b1.2.2.2.2.2.2.2.1, b2.2.2.2.2.2.2.2.1] at hge; linarith
  have ht_cont : ContinuousOn t_inc (Ioo (D.q_min u) (D.q_max u)) := by
    intro q hq
    rw [Metric.continuousWithinAt_iff]; intro η hη
    have b := hbranch q hq
    set t0 := t_inc q
    set a := max (D.s_min u) (t0 - η / 2)
    set c := min (D.s_max u) (t0 + η / 2)
    have ha_lt : a < t0 := max_lt b.2.2.2.2.2.1 (by linarith)
    have ht_lt : t0 < c := lt_min b.2.2.2.2.2.2.1 (by linarith)
    have hqa : omega0 (g u) (g a) < q := by
      rw [← b.2.2.2.2.2.2.2.2]
      exact hmono_h ⟨le_max_left _ _, ha_lt.le.trans b.2.2.2.2.2.2.1.le⟩
        ⟨b.2.2.2.2.2.1.le, b.2.2.2.2.2.2.1.le⟩ ha_lt
    have hqc : q < omega0 (g u) (g c) := by
      rw [← b.2.2.2.2.2.2.2.2]
      exact hmono_h ⟨b.2.2.2.2.2.1.le, b.2.2.2.2.2.2.1.le⟩
        ⟨b.2.2.2.2.2.1.le.trans ht_lt.le, min_le_left _ _⟩ ht_lt
    refine ⟨min (q - omega0 (g u) (g a)) (omega0 (g u) (g c) - q), lt_min (by linarith) (by linarith),
      fun q' hq' hd => ?_⟩
    rw [Real.dist_eq, abs_lt] at hd ⊢
    have b' := hbranch q' hq'
    have hl : omega0 (g u) (g a) < omega0 (g u) (g (t_inc q')) := by
      rw [b'.2.2.2.2.2.2.2.2]; linarith [min_le_left (q - omega0 (g u) (g a)) (omega0 (g u) (g c) - q)]
    have hr : omega0 (g u) (g (t_inc q')) < omega0 (g u) (g c) := by
      rw [b'.2.2.2.2.2.2.2.2]; linarith [min_le_right (q - omega0 (g u) (g a)) (omega0 (g u) (g c) - q)]
    have ht1 : a < t_inc q' := by
      by_contra hle; push Not at hle
      have := hmono_h.monotoneOn ⟨b'.2.2.2.2.2.1.le, b'.2.2.2.2.2.2.1.le⟩
        ⟨le_max_left _ _, ha_lt.le.trans b.2.2.2.2.2.2.1.le⟩ hle; linarith
    have ht2 : t_inc q' < c := by
      by_contra hge; push Not at hge
      have := hmono_h.monotoneOn ⟨b.2.2.2.2.2.1.le.trans ht_lt.le, min_le_left _ _⟩
        ⟨b'.2.2.2.2.2.1.le, b'.2.2.2.2.2.2.1.le⟩ hge; linarith
    constructor <;> linarith [le_max_right (D.s_min u) (t0 - η / 2), min_le_right (D.s_max u) (t0 + η / 2)]
  have hs_cont : ContinuousOn s_dec (Ioo (D.q_min u) (D.q_max u)) := by
    intro q hq
    rw [Metric.continuousWithinAt_iff]; intro η hη
    have b := hbranch q hq
    set s0 := s_dec q
    set a := max (D.s_max u - 1) (s0 - η / 2)
    set c := min (D.s_min u) (s0 + η / 2)
    have ha_lt : a < s0 := max_lt b.2.2.2.1 (by linarith)
    have hs_lt : s0 < c := lt_min b.2.2.2.2.1 (by linarith)
    have hqa : q < omega0 (g u) (g a) := by
      rw [← b.2.2.2.2.2.2.2.1]
      exact hanti_h ⟨le_max_left _ _, ha_lt.le.trans b.2.2.2.2.1.le⟩
        ⟨b.2.2.2.1.le, b.2.2.2.2.1.le⟩ ha_lt
    have hqc : omega0 (g u) (g c) < q := by
      rw [← b.2.2.2.2.2.2.2.1]
      exact hanti_h ⟨b.2.2.2.1.le, b.2.2.2.2.1.le⟩
        ⟨b.2.2.2.1.le.trans hs_lt.le, min_le_left _ _⟩ hs_lt
    refine ⟨min (omega0 (g u) (g a) - q) (q - omega0 (g u) (g c)), lt_min (by linarith) (by linarith),
      fun q' hq' hd => ?_⟩
    rw [Real.dist_eq, abs_lt] at hd ⊢
    have b' := hbranch q' hq'
    have hl : omega0 (g u) (g (s_dec q')) < omega0 (g u) (g a) := by
      rw [b'.2.2.2.2.2.2.2.1]; linarith [min_le_left (omega0 (g u) (g a) - q) (q - omega0 (g u) (g c))]
    have hr : omega0 (g u) (g c) < omega0 (g u) (g (s_dec q')) := by
      rw [b'.2.2.2.2.2.2.2.1]; linarith [min_le_right (omega0 (g u) (g a) - q) (q - omega0 (g u) (g c))]
    have hs1 : a < s_dec q' := by
      by_contra hle; push Not at hle
      have := hanti_h.antitoneOn ⟨b'.2.2.2.1.le, b'.2.2.2.2.1.le⟩
        ⟨le_max_left _ _, ha_lt.le.trans b.2.2.2.2.1.le⟩ hle; linarith
    have hs2 : s_dec q' < c := by
      by_contra hge; push Not at hge
      have := hanti_h.antitoneOn ⟨b.2.2.2.1.le.trans hs_lt.le, min_le_left _ _⟩
        ⟨b'.2.2.2.1.le, b'.2.2.2.2.1.le⟩ hge; linarith
    constructor <;> linarith [le_max_right (D.s_max u - 1) (s0 - η / 2), min_le_right (D.s_min u) (s0 + η / 2)]
  -- Endpoint limits of t_inc and s_dec as δ → 0⁺!
  have ht_lim_lo : Tendsto (fun δ => t_inc (D.q_min u + δ)) (𝓝[>] 0) (𝓝 (D.s_min u)) := by
    rw [Metric.tendsto_nhds]; intro η hη
    set a := min (D.s_max u) (D.s_min u + η / 2)
    have ha_gt : D.s_min u < a := lt_min (D.s_min_lt_s_max u) (by linarith)
    have hδ0 : 0 < min (omega0 (g u) (g a) - D.q_min u) (D.q_max u - D.q_min u) :=
      lt_min (sub_pos.mpr (hmono_h ⟨le_rfl, (D.s_min_lt_s_max u).le⟩ ⟨ha_gt.le, min_le_left _ _⟩ ha_gt))
        (sub_pos.mpr hq_lt)
    filter_upwards [Ioo_mem_nhdsGT hδ0] with δ hδ
    have hq_mem : D.q_min u + δ ∈ Ioo (D.q_min u) (D.q_max u) :=
      ⟨by linarith [hδ.1], by linarith [hδ.2, min_le_right (omega0 (g u) (g a) - D.q_min u) (D.q_max u - D.q_min u)]⟩
    have b := hbranch _ hq_mem
    have hlt_a : t_inc (D.q_min u + δ) < a := by
      by_contra hge; push Not at hge
      have h1 := hmono_h.monotoneOn ⟨ha_gt.le, min_le_left _ _⟩ ⟨b.2.2.2.2.2.1.le, b.2.2.2.2.2.2.1.le⟩ hge
      rw [b.2.2.2.2.2.2.2.2] at h1
      linarith [hδ.2, min_le_left (omega0 (g u) (g a) - D.q_min u) (D.q_max u - D.q_min u)]
    rw [Real.dist_eq, abs_lt]
    constructor <;> linarith [b.2.2.2.2.2.1, min_le_right (D.s_max u) (D.s_min u + η / 2)]
  have ht_lim_hi : Tendsto (fun δ => t_inc (D.q_max u - δ)) (𝓝[>] 0) (𝓝 (D.s_max u)) := by
    rw [Metric.tendsto_nhds]; intro η hη
    set a := max (D.s_min u) (D.s_max u - η / 2)
    have ha_lt : a < D.s_max u := max_lt (D.s_min_lt_s_max u) (by linarith)
    have hδ0 : 0 < min (D.q_max u - omega0 (g u) (g a)) (D.q_max u - D.q_min u) :=
      lt_min (sub_pos.mpr (hmono_h ⟨le_max_left _ _, ha_lt.le⟩ ⟨(D.s_min_lt_s_max u).le, le_rfl⟩ ha_lt))
        (sub_pos.mpr hq_lt)
    filter_upwards [Ioo_mem_nhdsGT hδ0] with δ hδ
    have hq_mem : D.q_max u - δ ∈ Ioo (D.q_min u) (D.q_max u) :=
      ⟨by linarith [hδ.2, min_le_right (D.q_max u - omega0 (g u) (g a)) (D.q_max u - D.q_min u)], by linarith [hδ.1]⟩
    have b := hbranch _ hq_mem
    have hgt_a : a < t_inc (D.q_max u - δ) := by
      by_contra hle; push Not at hle
      have h1 := hmono_h.monotoneOn ⟨b.2.2.2.2.2.1.le, b.2.2.2.2.2.2.1.le⟩ ⟨le_max_left _ _, ha_lt.le⟩ hle
      rw [b.2.2.2.2.2.2.2.2] at h1
      linarith [hδ.2, min_le_left (D.q_max u - omega0 (g u) (g a)) (D.q_max u - D.q_min u)]
    rw [Real.dist_eq, abs_lt]
    constructor <;> linarith [b.2.2.2.2.2.2.1, le_max_right (D.s_min u) (D.s_max u - η / 2)]
  have hs_lim_lo : Tendsto (fun δ => s_dec (D.q_min u + δ)) (𝓝[>] 0) (𝓝 (D.s_min u)) := by
    rw [Metric.tendsto_nhds]; intro η hη
    set a := max (D.s_max u - 1) (D.s_min u - η / 2)
    have ha_lt : a < D.s_min u := max_lt (D.s_max_sub_one_lt_s_min u) (by linarith)
    have hδ0 : 0 < min (omega0 (g u) (g a) - D.q_min u) (D.q_max u - D.q_min u) :=
      lt_min (sub_pos.mpr (hanti_h ⟨le_max_left _ _, ha_lt.le⟩ ⟨(D.s_max_sub_one_lt_s_min u).le, le_rfl⟩ ha_lt))
        (sub_pos.mpr hq_lt)
    filter_upwards [Ioo_mem_nhdsGT hδ0] with δ hδ
    have hq_mem : D.q_min u + δ ∈ Ioo (D.q_min u) (D.q_max u) :=
      ⟨by linarith [hδ.1], by linarith [hδ.2, min_le_right (omega0 (g u) (g a) - D.q_min u) (D.q_max u - D.q_min u)]⟩
    have b := hbranch _ hq_mem
    have hgt_a : a < s_dec (D.q_min u + δ) := by
      by_contra hle; push Not at hle
      have h1 := hanti_h.antitoneOn ⟨b.2.2.2.1.le, b.2.2.2.2.1.le⟩ ⟨le_max_left _ _, ha_lt.le⟩ hle
      rw [b.2.2.2.2.2.2.2.1] at h1
      linarith [hδ.2, min_le_left (omega0 (g u) (g a) - D.q_min u) (D.q_max u - D.q_min u)]
    rw [Real.dist_eq, abs_lt]
    constructor <;> linarith [b.2.2.2.2.1, le_max_right (D.s_max u - 1) (D.s_min u - η / 2)]
  have hs_lim_hi : Tendsto (fun δ => s_dec (D.q_max u - δ)) (𝓝[>] 0) (𝓝 (D.s_max u - 1)) := by
    rw [Metric.tendsto_nhds]; intro η hη
    set a := min (D.s_min u) (D.s_max u - 1 + η / 2)
    have ha_gt : D.s_max u - 1 < a := lt_min (D.s_max_sub_one_lt_s_min u) (by linarith)
    have hper_max : omega0 (g u) (g (D.s_max u - 1)) = D.q_max u := by
      have h1 : g (D.s_max u - 1) = g (D.s_max u) := by
        have := (hPer (D.s_max u - 1)).symm; simpa using this
      dsimp only [ChordData.q_max]; rw [h1]
    have hδ0 : 0 < min (D.q_max u - omega0 (g u) (g a)) (D.q_max u - D.q_min u) :=
      lt_min (sub_pos.mpr (by rw [← hper_max]; exact hanti_h ⟨le_rfl, (D.s_max_sub_one_lt_s_min u).le⟩ ⟨ha_gt.le, min_le_left _ _⟩ ha_gt))
        (sub_pos.mpr hq_lt)
    filter_upwards [Ioo_mem_nhdsGT hδ0] with δ hδ
    have hq_mem : D.q_max u - δ ∈ Ioo (D.q_min u) (D.q_max u) :=
      ⟨by linarith [hδ.2, min_le_right (D.q_max u - omega0 (g u) (g a)) (D.q_max u - D.q_min u)], by linarith [hδ.1]⟩
    have b := hbranch _ hq_mem
    have hlt_a : s_dec (D.q_max u - δ) < a := by
      by_contra hge; push Not at hge
      have h1 := hanti_h.antitoneOn ⟨ha_gt.le, min_le_left _ _⟩ ⟨b.2.2.2.1.le, b.2.2.2.2.1.le⟩ hge
      rw [b.2.2.2.2.2.2.2.1] at h1
      linarith [hδ.2, min_le_left (D.q_max u - omega0 (g u) (g a)) (D.q_max u - D.q_min u)]
    rw [Real.dist_eq, abs_lt]
    constructor <;> linarith [b.2.2.2.1, min_le_right (D.s_min u) (D.s_max u - 1 + η / 2)]
  -- For small δ > 0, apply 1D Cauchy-Schwarz on [q_min u + δ, q_max u - δ]!
  have hg1 : ContDiff ℝ 1 (deriv g) := contDiff_deriv_of_contDiff_two hC2
  have hω_cont : Continuous (fun x => omega0 (g u) (deriv g x)) := by
    have h0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp hg1.continuous
    have h1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp hg1.continuous
    exact (continuous_const.mul h1).sub (continuous_const.mul h0)
  have hderiv_h : ∀ x, HasDerivAt (fun y => omega0 (g u) (g y)) (omega0 (g u) (deriv g x)) x := fun x => by
    have h := hasDerivAt_omega0 (hasDerivAt_const x (g u)) ((hC2.differentiable (by norm_num) x).hasDerivAt)
    exact h.congr_deriv (by simp [omega0])
  -- Handle k0 g u = 0 trivially; otherwise k0 g u > 0
  have hfac_nn : 0 ≤ k0 g u ^ 2 / w0 g u ^ 5 := div_nonneg (sq_nonneg _) (pow_nonneg (hW0 u).le 5)
  rcases eq_or_lt_of_le (sq_nonneg (k0 g u)) with hk0 | hkpos
  · have hzero : (L ^ 4 / (4 * AreaK)) * (k0 g u ^ 2 / w0 g u ^ 5) * ‖g u‖ ^ 4 = 0 := by
      rw [← hk0]; ring
    rw [hzero, ENNReal.ofReal_zero]; exact zero_le
  have hcs_δ : ∀ᶠ δ : ℝ in 𝓝[>] 0,
      let q1 := D.q_min u + δ
      let q2 := D.q_max u - δ
      let t1 := t_inc q1; let t2 := t_inc q2
      let s1 := s_dec q1; let s2 := s_dec q2
      let I_num := (∫ t in t1..t2, omega0 (g u) (deriv g t) ^ 2) +
                   (∫ s in s2..s1, omega0 (g u) (deriv g s) ^ 2)
      let I_N := (1 / ‖g u‖ ^ 2) *
        ((∫ t in t1..t2, inner ℝ (g u) (g t) * omega0 (g u) (deriv g t)) +
         (∫ s in s2..s1, inner ℝ (g u) (g s) * omega0 (g u) (deriv g s)))
      0 < I_N ∧
      ENNReal.ofReal ((k0 g u ^ 2 / w0 g u ^ 5) * (I_num ^ 2 / I_N)) ≤
        ∫⁻ q in Ioo (D.q_min u) (D.q_max u), ENNReal.ofReal (A_uq (u, q)) := by
    filter_upwards [Ioo_mem_nhdsGT (half_pos (sub_pos.mpr hq_lt))] with δ hδ
    set q1 := D.q_min u + δ
    set q2 := D.q_max u - δ
    have hq12 : q1 < q2 := by linarith [hδ.1, hδ.2]
    have hsub_q : Icc q1 q2 ⊆ Ioo (D.q_min u) (D.q_max u) := fun q hq =>
      ⟨by linarith [hδ.1, hq.1], by linarith [hδ.1, hq.2]⟩
    set t1 := t_inc q1; set t2 := t_inc q2
    set s1 := s_dec q1; set s2 := s_dec q2
    have hN_formula : ∀ q ∈ Icc q1 q2,
        0 < D.N_chord (s_dec q) (t_inc q) ∧
        D.N_chord (s_dec q) (t_inc q) =
          (1 / ‖g u‖ ^ 2) * (inner ℝ (g u) (g (t_inc q)) - inner ℝ (g u) (g (s_dec q))) := by
      intro q hq
      have b := hbranch q (hsub_q hq)
      have ⟨hNp, hNeq⟩ := D.chord_eq_N_smul_g_u_lift hL hW0
        (omega0_deriv_chord_pos hW0 hStrict b.1.1.1 b.1.1.2)
      rw [b.2.2.1] at hNeq
      refine ⟨hNp, ?_⟩
      have hin := congrArg (inner ℝ (g u)) hNeq
      rw [inner_sub_right, real_inner_smul_right, real_inner_self_eq_norm_sq] at hin
      have hgn : ‖g u‖ ^ 2 ≠ 0 := pow_ne_zero 2 hgu_pos.ne'
      field_simp [hgn]; linarith
    -- Continuity on Icc q1 q2
    have ht_c : ContinuousOn t_inc (Icc q1 q2) := ht_cont.mono hsub_q
    have hs_c : ContinuousOn s_dec (Icc q1 q2) := hs_cont.mono hsub_q
    have hN_c : ContinuousOn (fun q => D.N_chord (s_dec q) (t_inc q)) (Icc q1 q2) := by
      have hc : ContinuousOn (fun q => (1 / ‖g u‖ ^ 2) * (inner ℝ (g u) (g (t_inc q)) - inner ℝ (g u) (g (s_dec q)))) (Icc q1 q2) :=
        continuousOn_const.mul
          (((continuousOn_const.inner (hC2.continuous.comp_continuousOn ht_c)).sub
            (continuousOn_const.inner (hC2.continuous.comp_continuousOn hs_c))))
      exact hc.congr fun q hq => (hN_formula q hq).2
    have hdiff_c : ContinuousOn (fun q => omega0 (g u) (deriv g (t_inc q)) - omega0 (g u) (deriv g (s_dec q))) (Icc q1 q2) :=
      (hω_cont.comp_continuousOn ht_c).sub (hω_cont.comp_continuousOn hs_c)
    have hf_cs : ContinuousOn (fun q => (omega0 (g u) (deriv g (t_inc q)) - omega0 (g u) (deriv g (s_dec q))) /
        Real.sqrt (D.N_chord (s_dec q) (t_inc q))) (Icc q1 q2) :=
      hdiff_c.div (Real.continuous_sqrt.comp_continuousOn hN_c) fun q hq =>
        (Real.sqrt_pos.mpr (hN_formula q hq).1).ne'
    have hg_cs : ContinuousOn (fun q => Real.sqrt (D.N_chord (s_dec q) (t_inc q))) (Icc q1 q2) :=
      Real.continuous_sqrt.comp_continuousOn hN_c
    have hcs := intervalIntegral_mul_sq_le hq12.le hf_cs hg_cs
    have hprod_eq : ∫ q in q1..q2,
        ((omega0 (g u) (deriv g (t_inc q)) - omega0 (g u) (deriv g (s_dec q))) /
          Real.sqrt (D.N_chord (s_dec q) (t_inc q))) * Real.sqrt (D.N_chord (s_dec q) (t_inc q)) =
        ∫ q in q1..q2, (omega0 (g u) (deriv g (t_inc q)) - omega0 (g u) (deriv g (s_dec q))) := by
      refine intervalIntegral.integral_congr fun q hq => ?_
      rw [Set.uIcc_of_le hq12.le] at hq
      exact div_mul_cancel₀ _ (Real.sqrt_pos.mpr (hN_formula q hq).1).ne'
    have hf2_eq : ∫ q in q1..q2,
        ((omega0 (g u) (deriv g (t_inc q)) - omega0 (g u) (deriv g (s_dec q))) /
          Real.sqrt (D.N_chord (s_dec q) (t_inc q))) ^ 2 =
        ∫ q in q1..q2, (omega0 (g u) (deriv g (t_inc q)) - omega0 (g u) (deriv g (s_dec q))) ^ 2 /
          D.N_chord (s_dec q) (t_inc q) := by
      refine intervalIntegral.integral_congr fun q hq => ?_
      rw [Set.uIcc_of_le hq12.le] at hq
      rw [div_pow, Real.sq_sqrt (hN_formula q hq).1.le]
    have hg2_eq : ∫ q in q1..q2, Real.sqrt (D.N_chord (s_dec q) (t_inc q)) ^ 2 =
        ∫ q in q1..q2, D.N_chord (s_dec q) (t_inc q) := by
      refine intervalIntegral.integral_congr fun q hq => ?_
      rw [Set.uIcc_of_le hq12.le] at hq
      exact Real.sq_sqrt (hN_formula q hq).1.le
    rw [hprod_eq, hf2_eq, hg2_eq] at hcs
    -- 1D substitution q = h_u(t) on [t1, t2] and q = h_u(s) on [s2, s1]!
    have hsub_t : ∀ (F : ℝ → ℝ), Continuous F →
        ∫ q in q1..q2, F (t_inc q) = ∫ t in t1..t2, F t * omega0 (g u) (deriv g t) := by
      intro F hFc
      have ht12 : t1 ≤ t2 := (ht_mono (hsub_q ⟨le_rfl, hq12.le⟩) (hsub_q ⟨hq12.le, le_rfl⟩) hq12).le
      have himg_t : (fun y => omega0 (g u) (g y)) '' uIcc t1 t2 ⊆ Icc q1 q2 := by
        rintro _ ⟨x, hx, rfl⟩; rw [Set.uIcc_of_le ht12] at hx
        have b1 := hbranch q1 (hsub_q ⟨le_rfl, hq12.le⟩)
        have b2 := hbranch q2 (hsub_q ⟨hq12.le, le_rfl⟩)
        have hx_sub : x ∈ Icc (D.s_min u) (D.s_max u) :=
          ⟨b1.2.2.2.2.2.1.le.trans hx.1, hx.2.trans b2.2.2.2.2.2.2.1.le⟩
        exact ⟨b1.2.2.2.2.2.2.2.2 ▸ hmono_h.monotoneOn ⟨b1.2.2.2.2.2.1.le, b1.2.2.2.2.2.2.1.le⟩ hx_sub hx.1,
               b2.2.2.2.2.2.2.2.2 ▸ hmono_h.monotoneOn hx_sub ⟨b2.2.2.2.2.2.1.le, b2.2.2.2.2.2.2.1.le⟩ hx.2⟩
      have h1 := intervalIntegral.integral_comp_mul_deriv' (a := t1) (b := t2)
        (f := fun y => omega0 (g u) (g y)) (f' := fun y => omega0 (g u) (deriv g y))
        (g := fun q => F (t_inc q))
        (fun x _ => hderiv_h x) hω_cont.continuousOn ((hFc.comp_continuousOn ht_c).mono himg_t)
      have b1 := hbranch q1 (hsub_q ⟨le_rfl, hq12.le⟩)
      have b2 := hbranch q2 (hsub_q ⟨hq12.le, le_rfl⟩)
      rw [b1.2.2.2.2.2.2.2.2, b2.2.2.2.2.2.2.2.2] at h1
      rw [← h1]
      refine intervalIntegral.integral_congr fun x hx => ?_
      rw [Set.uIcc_of_le ht12] at hx
      have hq_x : omega0 (g u) (g x) ∈ Icc q1 q2 := himg_t ⟨x, by rw [Set.uIcc_of_le ht12]; exact hx, rfl⟩
      have bx := hbranch _ (hsub_q hq_x)
      have hx_eq : t_inc (omega0 (g u) (g x)) = x :=
        hmono_h.injOn ⟨bx.2.2.2.2.2.1.le, bx.2.2.2.2.2.2.1.le⟩
          ⟨b1.2.2.2.2.2.1.le.trans hx.1, hx.2.trans b2.2.2.2.2.2.2.1.le⟩ bx.2.2.2.2.2.2.2.2
      simp only [Function.comp_apply, hx_eq]
    have hsub_s : ∀ (F : ℝ → ℝ), Continuous F →
        ∫ q in q1..q2, (-F (s_dec q)) = ∫ s in s2..s1, F s * omega0 (g u) (deriv g s) := by
      intro F hFc
      have hs21 : s2 ≤ s1 := (hs_anti (hsub_q ⟨le_rfl, hq12.le⟩) (hsub_q ⟨hq12.le, le_rfl⟩) hq12).le
      have himg_s : (fun y => omega0 (g u) (g y)) '' uIcc s1 s2 ⊆ Icc q1 q2 := by
        rintro _ ⟨x, hx, rfl⟩; rw [Set.uIcc_of_ge hs21] at hx
        have b1 := hbranch q1 (hsub_q ⟨le_rfl, hq12.le⟩)
        have b2 := hbranch q2 (hsub_q ⟨hq12.le, le_rfl⟩)
        have hx_sub : x ∈ Icc (D.s_max u - 1) (D.s_min u) :=
          ⟨b2.2.2.2.1.le.trans hx.1, hx.2.trans b1.2.2.2.2.1.le⟩
        exact ⟨b1.2.2.2.2.2.2.2.1 ▸ hanti_h.antitoneOn hx_sub ⟨b1.2.2.2.1.le, b1.2.2.2.2.1.le⟩ hx.2,
               b2.2.2.2.2.2.2.2.1 ▸ hanti_h.antitoneOn ⟨b2.2.2.2.1.le, b2.2.2.2.2.1.le⟩ hx_sub hx.1⟩
      have h1 := intervalIntegral.integral_comp_mul_deriv' (a := s1) (b := s2)
        (f := fun y => omega0 (g u) (g y)) (f' := fun y => omega0 (g u) (deriv g y))
        (g := fun q => -F (s_dec q))
        (fun x _ => hderiv_h x) hω_cont.continuousOn ((hFc.comp_continuousOn hs_c).neg.mono himg_s)
      have b1 := hbranch q1 (hsub_q ⟨le_rfl, hq12.le⟩)
      have b2 := hbranch q2 (hsub_q ⟨hq12.le, le_rfl⟩)
      rw [b1.2.2.2.2.2.2.2.1, b2.2.2.2.2.2.2.2.1] at h1
      rw [← h1, intervalIntegral.integral_symm s1 s2, ← intervalIntegral.integral_neg]
      refine intervalIntegral.integral_congr fun x hx => ?_
      rw [Set.uIcc_of_ge hs21] at hx
      have hq_x : omega0 (g u) (g x) ∈ Icc q1 q2 := himg_s ⟨x, by rw [Set.uIcc_of_ge hs21]; exact hx, rfl⟩
      have bx := hbranch _ (hsub_q hq_x)
      have hx_eq : s_dec (omega0 (g u) (g x)) = x :=
        hanti_h.injOn ⟨bx.2.2.2.1.le, bx.2.2.2.2.1.le⟩
          ⟨b2.2.2.2.1.le.trans hx.1, hx.2.trans b1.2.2.2.2.1.le⟩ bx.2.2.2.2.2.2.2.1
      simp only [Function.comp_apply, hx_eq]; ring
    have hnum_eq : ∫ q in q1..q2, (omega0 (g u) (deriv g (t_inc q)) - omega0 (g u) (deriv g (s_dec q))) =
        (∫ t in t1..t2, omega0 (g u) (deriv g t) ^ 2) + (∫ s in s2..s1, omega0 (g u) (deriv g s) ^ 2) := by
      have hadd : ∫ q in q1..q2, (omega0 (g u) (deriv g (t_inc q)) - omega0 (g u) (deriv g (s_dec q))) =
          (∫ q in q1..q2, omega0 (g u) (deriv g (t_inc q))) +
          (∫ q in q1..q2, (-omega0 (g u) (deriv g (s_dec q)))) := by
        simp_rw [sub_eq_add_neg]
        exact intervalIntegral.integral_add
          ((hω_cont.comp_continuousOn ht_c).intervalIntegrable_of_Icc hq12.le)
          ((hω_cont.comp_continuousOn hs_c).neg.intervalIntegrable_of_Icc hq12.le)
      rw [hadd, hsub_t (fun x => omega0 (g u) (deriv g x)) hω_cont,
        hsub_s (fun x => omega0 (g u) (deriv g x)) hω_cont]
      simp_rw [sq]
    have hN_int_eq : ∫ q in q1..q2, D.N_chord (s_dec q) (t_inc q) =
        (1 / ‖g u‖ ^ 2) *
          ((∫ t in t1..t2, inner ℝ (g u) (g t) * omega0 (g u) (deriv g t)) +
           (∫ s in s2..s1, inner ℝ (g u) (g s) * omega0 (g u) (deriv g s))) := by
      have hrew : ∫ q in q1..q2, D.N_chord (s_dec q) (t_inc q) =
          ∫ q in q1..q2, (1 / ‖g u‖ ^ 2) * (inner ℝ (g u) (g (t_inc q)) + (-inner ℝ (g u) (g (s_dec q)))) := by
        refine intervalIntegral.integral_congr fun q hq => ?_
        rw [Set.uIcc_of_le hq12.le] at hq
        rw [(hN_formula q hq).2, sub_eq_add_neg]
      rw [hrew, intervalIntegral.integral_const_mul,
        intervalIntegral.integral_add
          ((continuousOn_const.inner (hC2.continuous.comp_continuousOn ht_c)).intervalIntegrable_of_Icc hq12.le)
          ((continuousOn_const.inner (hC2.continuous.comp_continuousOn hs_c)).neg.intervalIntegrable_of_Icc hq12.le),
        hsub_t (fun x => inner ℝ (g u) (g x)) (continuous_const.inner hC2.continuous),
        hsub_s (fun x => inner ℝ (g u) (g x)) (continuous_const.inner hC2.continuous)]
    have hN_int_pos : 0 < ∫ q in q1..q2, D.N_chord (s_dec q) (t_inc q) :=
      intervalIntegral.integral_pos hq12 hN_c (fun q hq => (hN_formula q (Ioc_subset_Icc_self hq)).1.le)
        ⟨q1, left_mem_Icc.mpr hq12.le, (hN_formula q1 (left_mem_Icc.mpr hq12.le)).1⟩
    rw [hN_int_eq] at hN_int_pos hcs
    rw [hnum_eq] at hcs
    refine ⟨hN_int_pos, ?_⟩
    -- Multiply CS inequality by k0^2 / w0^5 and lift to lintegral over Ioo (q_min u) (q_max u)!
    have hle_real : (k0 g u ^ 2 / w0 g u ^ 5) *
        (((∫ t in t1..t2, omega0 (g u) (deriv g t) ^ 2) + (∫ s in s2..s1, omega0 (g u) (deriv g s) ^ 2)) ^ 2 /
          ((1 / ‖g u‖ ^ 2) *
            ((∫ t in t1..t2, inner ℝ (g u) (g t) * omega0 (g u) (deriv g t)) +
             (∫ s in s2..s1, inner ℝ (g u) (g s) * omega0 (g u) (deriv g s))))) ≤
        ∫ q in q1..q2, A_uq (u, q) := by
      have hdiv : ((∫ t in t1..t2, omega0 (g u) (deriv g t) ^ 2) + (∫ s in s2..s1, omega0 (g u) (deriv g s) ^ 2)) ^ 2 /
          ((1 / ‖g u‖ ^ 2) *
            ((∫ t in t1..t2, inner ℝ (g u) (g t) * omega0 (g u) (deriv g t)) +
             (∫ s in s2..s1, inner ℝ (g u) (g s) * omega0 (g u) (deriv g s)))) ≤
          ∫ q in q1..q2, (omega0 (g u) (deriv g (t_inc q)) - omega0 (g u) (deriv g (s_dec q))) ^ 2 /
            D.N_chord (s_dec q) (t_inc q) := (div_le_iff₀ hN_int_pos).mpr hcs
      have hmul := mul_le_mul_of_nonneg_left hdiv hfac_nn
      rw [← intervalIntegral.integral_const_mul] at hmul
      refine hmul.trans_eq (intervalIntegral.integral_congr fun q hq => ?_)
      rw [Set.uIcc_of_le hq12.le] at hq
      have b := hbranch q (hsub_q hq)
      have hEq := hAuq_eq (s_dec q) (t_inc q) b.1
      rw [b.2.1, b.2.2.1] at hEq
      exact hEq.symm
    have hAuq_cont : ContinuousOn (fun q => A_uq (u, q)) (Icc q1 q2) := by
      have hc : ContinuousOn (fun q => (k0 g u ^ 2 / w0 g u ^ 5) *
          ((omega0 (g u) (deriv g (t_inc q)) - omega0 (g u) (deriv g (s_dec q))) ^ 2 /
            D.N_chord (s_dec q) (t_inc q))) (Icc q1 q2) :=
        continuousOn_const.mul ((hdiff_c.pow 2).div hN_c fun q hq => (hN_formula q hq).1.ne')
      refine hc.congr fun q hq => ?_
      have b := hbranch q (hsub_q hq)
      have hEq := hAuq_eq (s_dec q) (t_inc q) b.1
      rw [b.2.1, b.2.2.1] at hEq; exact hEq
    have hAuq_nn : ∀ q ∈ Icc q1 q2, 0 ≤ A_uq (u, q) := fun q hq => by
      have b := hbranch q (hsub_q hq)
      have hEq := hAuq_eq (s_dec q) (t_inc q) b.1
      rw [b.2.1, b.2.2.1] at hEq
      rw [hEq]; exact mul_nonneg hfac_nn (div_nonneg (sq_nonneg _) (hN_formula q hq).1.le)
    calc ENNReal.ofReal ((k0 g u ^ 2 / w0 g u ^ 5) * _)
        ≤ ENNReal.ofReal (∫ q in q1..q2, A_uq (u, q)) := ENNReal.ofReal_le_ofReal hle_real
      _ = ENNReal.ofReal (∫ q in Ioc q1 q2, A_uq (u, q)) := by rw [intervalIntegral.integral_of_le hq12.le]
      _ = ∫⁻ q in Ioc q1 q2, ENNReal.ofReal (A_uq (u, q)) :=
          ofReal_integral_eq_lintegral_ofReal (hAuq_cont.integrableOn_Icc.mono_set Ioc_subset_Icc_self)
            (by filter_upwards [ae_restrict_mem measurableSet_Ioc] with q hq; exact hAuq_nn q (Ioc_subset_Icc_self hq))
      _ ≤ ∫⁻ q in Ioo (D.q_min u) (D.q_max u), ENNReal.ofReal (A_uq (u, q)) :=
          lintegral_mono_set (Ioc_subset_Icc_self.trans hsub_q)
  -- Pass δ → 0⁺!
  have hlim_num : Tendsto (fun δ : ℝ =>
      (∫ t in (t_inc (D.q_min u + δ))..(t_inc (D.q_max u - δ)), omega0 (g u) (deriv g t) ^ 2) +
      (∫ s in (s_dec (D.q_max u - δ))..(s_dec (D.q_min u + δ)), omega0 (g u) (deriv g s) ^ 2))
      (𝓝[>] 0) (𝓝 ((L ^ 2 / 2) * ‖g u‖ ^ 2)) := by
    let φ : ℝ → ℝ := fun x => omega0 (g u) (deriv g x) ^ 2
    have hφc : Continuous φ := hω_cont.pow 2
    have hφp : Function.Periodic φ 1 := fun x => by simp only [φ, periodic_deriv hPer x]
    let P : ℝ → ℝ := fun x => ∫ y in (0:ℝ)..x, φ y
    have hPc : Continuous P := continuous_iff_continuousAt.mpr fun x =>
      (intervalIntegral.integral_hasDerivAt_right (hφc.intervalIntegrable 0 x)
        (hφc.stronglyMeasurableAtFilter volume (𝓝 x)) hφc.continuousAt).continuousAt
    have hPsub : ∀ a b : ℝ, P b - P a = ∫ y in a..b, φ y := fun a b => by
      dsimp only [P]
      have h := intervalIntegral.integral_add_adjacent_intervals
        (hφc.intervalIntegrable (μ := volume) 0 a) (hφc.intervalIntegrable (μ := volume) a b)
      linarith
    have h1 := ((hPc.continuousAt.tendsto.comp ht_lim_hi).sub (hPc.continuousAt.tendsto.comp ht_lim_lo)).add
      ((hPc.continuousAt.tendsto.comp hs_lim_lo).sub (hPc.continuousAt.tendsto.comp hs_lim_hi))
    have hlim_val : (P (D.s_max u) - P (D.s_min u)) + (P (D.s_min u) - P (D.s_max u - 1)) =
        (L ^ 2 / 2) * ‖g u‖ ^ 2 := by
      have heq : (P (D.s_max u) - P (D.s_min u)) + (P (D.s_min u) - P (D.s_max u - 1)) =
          P (D.s_max u) - P (D.s_max u - 1) := by ring
      rw [heq, hPsub]
      have hper_int : ∫ y in (D.s_max u - 1)..(D.s_max u), φ y = ∫ y in (0:ℝ)..1, φ y := by
        have h := hφp.intervalIntegral_add_eq (D.s_max u - 1) 0
        simpa using h
      rw [hper_int]; exact hPetty (g u)
    rw [hlim_val] at h1
    exact h1.congr fun δ => by simp only [Function.comp_apply, hPsub, φ]
  have hlim_N : Tendsto (fun δ : ℝ =>
      (1 / ‖g u‖ ^ 2) *
        ((∫ t in (t_inc (D.q_min u + δ))..(t_inc (D.q_max u - δ)), inner ℝ (g u) (g t) * omega0 (g u) (deriv g t)) +
         (∫ s in (s_dec (D.q_max u - δ))..(s_dec (D.q_min u + δ)), inner ℝ (g u) (g s) * omega0 (g u) (deriv g s))))
      (𝓝[>] 0) (𝓝 AreaK) := by
    let φ : ℝ → ℝ := fun x => inner ℝ (g u) (g x) * omega0 (g u) (deriv g x)
    have hφc : Continuous φ := (continuous_const.inner hC2.continuous).mul hω_cont
    have hφp : Function.Periodic φ 1 := fun x => by simp only [φ, hPer x, periodic_deriv hPer x]
    let P : ℝ → ℝ := fun x => ∫ y in (0:ℝ)..x, φ y
    have hPc : Continuous P := continuous_iff_continuousAt.mpr fun x =>
      (intervalIntegral.integral_hasDerivAt_right (hφc.intervalIntegrable 0 x)
        (hφc.stronglyMeasurableAtFilter volume (𝓝 x)) hφc.continuousAt).continuousAt
    have hPsub : ∀ a b : ℝ, P b - P a = ∫ y in a..b, φ y := fun a b => by
      dsimp only [P]
      have h := intervalIntegral.integral_add_adjacent_intervals
        (hφc.intervalIntegrable (μ := volume) 0 a) (hφc.intervalIntegrable (μ := volume) a b)
      linarith
    have h1 := ((hPc.continuousAt.tendsto.comp ht_lim_hi).sub (hPc.continuousAt.tendsto.comp ht_lim_lo)).add
      ((hPc.continuousAt.tendsto.comp hs_lim_lo).sub (hPc.continuousAt.tendsto.comp hs_lim_hi))
    have h2 := tendsto_const_nhds (x := 1 / ‖g u‖ ^ 2) |>.mul h1
    have hlim_val : (1 / ‖g u‖ ^ 2) * ((P (D.s_max u) - P (D.s_min u)) + (P (D.s_min u) - P (D.s_max u - 1))) = AreaK := by
      have heq : (P (D.s_max u) - P (D.s_min u)) + (P (D.s_min u) - P (D.s_max u - 1)) =
          P (D.s_max u) - P (D.s_max u - 1) := by ring
      rw [heq, hPsub]
      have hper_int : ∫ y in (D.s_max u - 1)..(D.s_max u), φ y = ∫ y in (0:ℝ)..1, φ y := by
        have h := hφp.intervalIntegral_add_eq (D.s_max u - 1) 0
        simpa using h
      rw [hper_int]
      have hibp := intervalIntegral_ibp_inner_omega0 hPer (hC2.of_le (by norm_num)) (Jrot (g u)) (g u)
      have hωJ : omega0 (g u) (Jrot (g u)) = ‖g u‖ ^ 2 := by rw [norm_sq_plane, omega0, Jrot_zero, Jrot_one]; ring
      have hibp' : ∫ y in (0:ℝ)..1, inner ℝ (g u) (g y) * omega0 (g u) (deriv g y) =
          (1 / 2) * omega0 (g u) (Jrot (g u)) * ∫ y in (0:ℝ)..1, omega0 (g y) (deriv g y) := by
        rw [← hibp]
        refine intervalIntegral.integral_congr fun y _ => ?_
        rw [real_inner_comm (g u) (g y), ← inner_Jrot, real_inner_comm (Jrot (g u)) (deriv g y)]
      rw [hωJ] at hibp'
      change (1 / ‖g u‖ ^ 2) * ∫ y in (0:ℝ)..1, inner ℝ (g u) (g y) * omega0 (g u) (deriv g y) = AreaK
      rw [hibp']; dsimp only [AreaK, w0]
      field_simp [hgu_pos.ne']
    rw [hlim_val] at h2
    exact h2.congr fun δ => by simp only [Function.comp_apply, hPsub, φ]
  have hlim_quot : Tendsto (fun δ : ℝ =>
      ENNReal.ofReal ((k0 g u ^ 2 / w0 g u ^ 5) *
        (((∫ t in (t_inc (D.q_min u + δ))..(t_inc (D.q_max u - δ)), omega0 (g u) (deriv g t) ^ 2) +
          (∫ s in (s_dec (D.q_max u - δ))..(s_dec (D.q_min u + δ)), omega0 (g u) (deriv g s) ^ 2)) ^ 2 /
         ((1 / ‖g u‖ ^ 2) *
           ((∫ t in (t_inc (D.q_min u + δ))..(t_inc (D.q_max u - δ)), inner ℝ (g u) (g t) * omega0 (g u) (deriv g t)) +
            (∫ s in (s_dec (D.q_max u - δ))..(s_dec (D.q_min u + δ)), inner ℝ (g u) (g s) * omega0 (g u) (deriv g s)))))))
      (𝓝[>] 0)
      (𝓝 (ENNReal.ofReal ((L ^ 4 / (4 * AreaK)) * (k0 g u ^ 2 / w0 g u ^ 5) * ‖g u‖ ^ 4))) := by
    have hr := (tendsto_const_nhds (x := k0 g u ^ 2 / w0 g u ^ 5)).mul ((hlim_num.pow 2).div hlim_N hAreaK_pos.ne')
    have hval : (k0 g u ^ 2 / w0 g u ^ 5) * (((L ^ 2 / 2) * ‖g u‖ ^ 2) ^ 2 / AreaK) =
        (L ^ 4 / (4 * AreaK)) * (k0 g u ^ 2 / w0 g u ^ 5) * ‖g u‖ ^ 4 := by ring
    rw [hval] at hr
    exact ENNReal.continuous_ofReal.continuousAt.tendsto.comp hr
  exact le_of_tendsto hlim_quot (hcs_δ.mono fun _ h => h.2)

/-- Lower bound on Part A:
`(L⁴ / (4 Area(K))) * J(K) ≤ ∫_0^1 ∫_s^{s+1} A_int(s, t) dt ds`. -/
lemma partA_ge {g : ℝ → Plane} {L : ℝ} (D : ChordData g L) (hL : 0 < L)
    (hPer : Function.Periodic g 1) (hC2 : ContDiff ℝ 2 g)
    (hSpeed : ∀ s, ‖deriv g s‖ = L) (hW0 : ∀ s, 0 < w0 g s) (hK0 : ∀ s, 0 ≤ k0 g s)
    (hStrict : ∀ s t, s < t → t < s + 1 → inner ℝ (pvec g s) (g t) < 1)
    (hPetty : ∀ y : Plane, ∫ s in (0:ℝ)..1, omega0 y (deriv g s) ^ 2 = (L ^ 2 / 2) * ‖y‖ ^ 2) :
    let AreaK := (1 / 2) * ∫ s in (0:ℝ)..1, w0 g s
    let JK := ∫ u in (0:ℝ)..1, (k0 g u ^ 2 / w0 g u ^ 5) * ‖g u‖ ^ 4
    let Aint : ℝ → ℝ → ℝ := fun s t =>
      (cCoeff g (D.u_lift s t) ^ 2 / D.N_chord s t ^ 2) *
        (-omega0 (g (D.u_lift s t)) (deriv g s)) * omega0 (g (D.u_lift s t)) (deriv g t) *
        (omega0 (g (D.u_lift s t)) (deriv g t) - omega0 (g (D.u_lift s t)) (deriv g s)) ^ 2
    (L ^ 4 / (4 * AreaK)) * JK ≤ ∫ s in (0:ℝ)..1, (∫ t in s..(s + 1), Aint s t) := by
  intro AreaK JK Aint
  have hg1 : ContDiff ℝ 1 (deriv g) := contDiff_deriv_of_contDiff_two hC2
  have hg''_cont : Continuous (deriv (deriv g)) := continuous_deriv_of_contDiff_one hg1
  have ⟨hpos_s, _, Cbd, hCbd_pos, hbd⟩ := strip_chord_signs_and_bounds hL hPer hC2 hSpeed hW0 hStrict
  have hu_contOn : ContinuousOn (fun p : ℝ × ℝ => D.u_lift p.1 p.2) StripSet := fun p hp =>
    (D.differentiableAt_u_lift hC2 (hpos_s p.1 p.2 hp.1 hp.2)).continuousAt.continuousWithinAt
  have hN_contOn : ContinuousOn (fun p : ℝ × ℝ => D.N_chord p.1 p.2) StripSet := by
    refine (((hC2.continuous.comp continuous_snd).sub (hC2.continuous.comp continuous_fst)).norm.continuousOn).div
      (hC2.continuous.norm.comp_continuousOn hu_contOn) fun p _ => norm_ne_zero_iff.mpr fun h0 => ?_
    have := hW0 (D.u_lift p.1 p.2); rw [w0, h0, omega0] at this; simp at this
  have hw_cont : Continuous (w0 g) := by
    have h0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp hC2.continuous
    have h1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp hC2.continuous
    have hd0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp hg1.continuous
    have hd1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp hg1.continuous
    exact (h0.mul hd1).sub (h1.mul hd0)
  have hk_cont : Continuous (k0 g) := by
    have h0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp hg1.continuous
    have h1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp hg1.continuous
    have hd0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp hg''_cont
    have hd1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp hg''_cont
    exact (h0.mul hd1).sub (h1.mul hd0)
  have hc_cont : Continuous (cCoeff g) := hk_cont.div (hw_cont.pow 3) (fun x => pow_ne_zero 3 (hW0 x).ne')
  have hAreaK_pos : 0 < AreaK := by
    have hint_pos : 0 < ∫ s in (0:ℝ)..1, w0 g s :=
      intervalIntegral.integral_pos (by norm_num) hw_cont.continuousOn (fun x _ => (hW0 x).le) ⟨0, by norm_num, hW0 0⟩
    dsimp only [AreaK]; linarith
  -- Nonnegativity, continuity, boundedness, periodicity of Aint on StripSet
  have hA_nn : ∀ p ∈ StripSet, 0 ≤ Aint p.1 p.2 := fun ⟨s, t⟩ hp => by
    have ⟨hNc_pos, hNc_eq⟩ := D.chord_eq_N_smul_g_u_lift hL hW0 (hpos_s s t hp.1 hp.2)
    have hωs_neg : omega0 (g (D.u_lift s t)) (deriv g s) < 0 := by
      have h1 : omega0 (g t - g s) (deriv g s) = D.N_chord s t * omega0 (g (D.u_lift s t)) (deriv g s) := by
        rw [hNc_eq, omega0_smul_left]
      have h2 := hpos_s s t hp.1 hp.2
      rw [omega0_antisymm] at h1; nlinarith
    have hωt_pos : 0 < omega0 (g (D.u_lift s t)) (deriv g t) := by
      have h1 : omega0 (g t - g s) (deriv g t) = D.N_chord s t * omega0 (g (D.u_lift s t)) (deriv g t) := by
        rw [hNc_eq, omega0_smul_left]
      have h2 := omega0_deriv_chord_pos hW0 hStrict hp.2 (by linarith [hp.1])
      rw [hPer s] at h2
      have h3 : omega0 (deriv g t) (g s - g t) = -omega0 (deriv g t) (g t - g s) := by simp [omega0]; ring
      rw [omega0_antisymm] at h1; nlinarith
    dsimp only [Aint]
    exact mul_nonneg (mul_nonneg (mul_nonneg (div_nonneg (sq_nonneg _) (sq_nonneg _)) (by linarith)) hωt_pos.le) (sq_nonneg _)
  have hA_cont : ContinuousOn (fun p : ℝ × ℝ => Aint p.1 p.2) StripSet := by
    have hgu_c : ContinuousOn (fun p : ℝ × ℝ => g (D.u_lift p.1 p.2)) StripSet :=
      hC2.continuous.comp_continuousOn hu_contOn
    have hω : ∀ {u v : ℝ × ℝ → Plane}, ContinuousOn u StripSet → ContinuousOn v StripSet →
        ContinuousOn (fun p => omega0 (u p) (v p)) StripSet := fun hu hv => by
      have h0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp_continuousOn hu
      have h1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp_continuousOn hu
      have k0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp_continuousOn hv
      have k1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp_continuousOn hv
      exact (h0.mul k1).sub (h1.mul k0)
    have hωs_c := hω hgu_c (hg1.continuous.comp continuous_fst).continuousOn
    have hωt_c := hω hgu_c (hg1.continuous.comp continuous_snd).continuousOn
    have h1 := ((hc_cont.comp_continuousOn hu_contOn).pow 2).div (hN_contOn.pow 2)
      fun p hp => pow_ne_zero 2 (D.chord_eq_N_smul_g_u_lift hL hW0 (hpos_s p.1 p.2 hp.1 hp.2)).1.ne'
    exact ((h1.mul hωs_c.neg).mul hωt_c).mul ((hωt_c.sub hωs_c).pow 2)
  have hper_bdd : ∀ {φ : ℝ → ℝ}, Continuous φ → Function.Periodic φ 1 → ∃ M : ℝ, 0 < M ∧ ∀ x, |φ x| ≤ M := by
    intro φ hφc hφp
    obtain ⟨xm, _, hxm⟩ := isCompact_Icc.exists_isMaxOn (nonempty_Icc.mpr (by norm_num : (0:ℝ) ≤ 1))
      hφc.abs.continuousOn
    refine ⟨max |φ xm| 1, lt_of_lt_of_le one_pos (le_max_right _ _), fun x => ?_⟩
    have hfrac : x - ↑⌊x⌋ ∈ Icc (0:ℝ) 1 := ⟨Int.fract_nonneg x, (Int.fract_lt_one x).le⟩
    have heq : φ (x - ↑⌊x⌋) = φ x := by simpa [sub_eq_add_neg] using periodic_add_int hφp (-⌊x⌋) x
    rw [← heq]; exact (hxm hfrac).trans (le_max_left _ _)
  have hc_per : Function.Periodic (cCoeff g) 1 := fun x => by
    simp only [cCoeff, k0, w0, hPer x, periodic_deriv hPer x, periodic_deriv (periodic_deriv hPer) x]
  obtain ⟨Mc, hMc, hMc_le⟩ := hper_bdd hc_cont hc_per
  obtain ⟨Mg, hMg, hMg_le⟩ := hper_bdd hC2.continuous.norm (fun x => by simp [hPer x])
  obtain ⟨MA, hMA_pos, hMA_le⟩ : ∃ MA : ℝ, 0 < MA ∧ ∀ p ∈ StripSet, Aint p.1 p.2 ≤ MA := by
    refine ⟨Mc ^ 2 * (Mg ^ 2 * Cbd) ^ 2 * (2 * Mg * L) ^ 2 + 1, by positivity, fun ⟨s, t⟩ hp => ?_⟩
    have ⟨hNc_pos, hNc_eq⟩ := D.chord_eq_N_smul_g_u_lift hL hW0 (hpos_s s t hp.1 hp.2)
    have hgn : ‖g (D.u_lift s t)‖ ≤ Mg := by simpa [abs_of_nonneg (norm_nonneg _)] using hMg_le (D.u_lift s t)
    have hω_div : ∀ r : ℝ, |omega0 (g t - g s) (deriv g r)| / ‖g t - g s‖ ^ 2 ≤ Cbd →
        |omega0 (g (D.u_lift s t)) (deriv g r)| / D.N_chord s t ≤ Mg ^ 2 * Cbd := fun r hr => by
      have h1 : omega0 (g (D.u_lift s t)) (deriv g r) = omega0 (g t - g s) (deriv g r) / D.N_chord s t := by
        rw [hNc_eq, omega0_smul_left]; field_simp [hNc_pos.ne']
      rw [h1, abs_div, abs_of_pos hNc_pos, div_div, ← sq]
      have hNsq : D.N_chord s t ^ 2 = ‖g t - g s‖ ^ 2 / ‖g (D.u_lift s t)‖ ^ 2 := by
        dsimp only [ChordData.N_chord]; rw [div_pow]
      rw [hNsq, div_div_eq_mul_div, mul_comm, mul_div_assoc]
      exact mul_le_mul (pow_le_pow_left₀ (norm_nonneg _) hgn 2) hr (by positivity) (by positivity)
    have hds := hω_div s (hbd s t hp.1 hp.2).1
    have hdt := hω_div t (hbd s t hp.1 hp.2).2
    have hω_le : ∀ r : ℝ, |omega0 (g (D.u_lift s t)) (deriv g r)| ≤ Mg * L := fun r => by
      rw [← inner_Jrot]
      have h := abs_real_inner_le_norm (Jrot (g (D.u_lift s t))) (deriv g r)
      rw [norm_Jrot, hSpeed r] at h
      exact h.trans (mul_le_mul_of_nonneg_right hgn hL.le)
    have hdiff_le : (omega0 (g (D.u_lift s t)) (deriv g t) - omega0 (g (D.u_lift s t)) (deriv g s)) ^ 2 ≤
        (2 * Mg * L) ^ 2 := by
      have habs : |omega0 (g (D.u_lift s t)) (deriv g t) - omega0 (g (D.u_lift s t)) (deriv g s)| ≤ 2 * Mg * L := by
        calc |omega0 (g (D.u_lift s t)) (deriv g t) - omega0 (g (D.u_lift s t)) (deriv g s)|
            ≤ |omega0 (g (D.u_lift s t)) (deriv g t)| + |omega0 (g (D.u_lift s t)) (deriv g s)| := abs_sub _ _
          _ ≤ Mg * L + Mg * L := add_le_add (hω_le t) (hω_le s)
          _ = 2 * Mg * L := by ring
      calc (omega0 (g (D.u_lift s t)) (deriv g t) - omega0 (g (D.u_lift s t)) (deriv g s)) ^ 2
          = |omega0 (g (D.u_lift s t)) (deriv g t) - omega0 (g (D.u_lift s t)) (deriv g s)| ^ 2 := (sq_abs _).symm
        _ ≤ (2 * Mg * L) ^ 2 := pow_le_pow_left₀ (abs_nonneg _) habs 2
    have hrew : Aint s t = |cCoeff g (D.u_lift s t)| ^ 2 *
        (|omega0 (g (D.u_lift s t)) (deriv g s)| / D.N_chord s t) *
        (|omega0 (g (D.u_lift s t)) (deriv g t)| / D.N_chord s t) *
        (omega0 (g (D.u_lift s t)) (deriv g t) - omega0 (g (D.u_lift s t)) (deriv g s)) ^ 2 := by
      have hωs_neg : omega0 (g (D.u_lift s t)) (deriv g s) < 0 := by
        have h1 : omega0 (g t - g s) (deriv g s) = D.N_chord s t * omega0 (g (D.u_lift s t)) (deriv g s) := by
          rw [hNc_eq, omega0_smul_left]
        have h2 := hpos_s s t hp.1 hp.2
        rw [omega0_antisymm] at h1; nlinarith
      have hωt_pos : 0 < omega0 (g (D.u_lift s t)) (deriv g t) := by
        have h1 : omega0 (g t - g s) (deriv g t) = D.N_chord s t * omega0 (g (D.u_lift s t)) (deriv g t) := by
          rw [hNc_eq, omega0_smul_left]
        have h2 := omega0_deriv_chord_pos hW0 hStrict hp.2 (by linarith [hp.1])
        rw [hPer s] at h2
        have h3 : omega0 (deriv g t) (g s - g t) = -omega0 (deriv g t) (g t - g s) := by simp [omega0]; ring
        rw [omega0_antisymm] at h1; nlinarith
      dsimp only [Aint]
      rw [sq_abs, abs_of_neg hωs_neg, abs_of_pos hωt_pos]
      field_simp [hNc_pos.ne']
    rw [hrew]
    have h1 : |cCoeff g (D.u_lift s t)| ^ 2 ≤ Mc ^ 2 := pow_le_pow_left₀ (abs_nonneg _) (hMc_le _) 2
    have h2 : |cCoeff g (D.u_lift s t)| ^ 2 * (|omega0 (g (D.u_lift s t)) (deriv g s)| / D.N_chord s t) *
        (|omega0 (g (D.u_lift s t)) (deriv g t)| / D.N_chord s t) ≤ Mc ^ 2 * (Mg ^ 2 * Cbd) ^ 2 := by
      have h2a := mul_le_mul h1 hds (by positivity) (by positivity)
      have h2b := mul_le_mul h2a hdt (by positivity) (by positivity)
      linarith [show Mc ^ 2 * (Mg ^ 2 * Cbd) * (Mg ^ 2 * Cbd) = Mc ^ 2 * (Mg ^ 2 * Cbd) ^ 2 by ring]
    have h3 := mul_le_mul h2 hdiff_le (sq_nonneg _) (by positivity)
    linarith
  -- Step 1: Identify ENNReal.ofReal (Part A) = ∫⁻ p in F_s, ENNReal.ofReal (Aint p.1 p.2)
  let Fs : Set (ℝ × ℝ) := {p : ℝ × ℝ | p ∈ StripSet ∧ 0 ≤ p.1 ∧ p.1 < 1}
  let A0 : ℝ × ℝ → ℝ := StripSet.indicator (fun p => Aint p.1 p.2)
  have hA0_meas : AEStronglyMeasurable A0 volume :=
    (aestronglyMeasurable_indicator_iff isOpen_stripSet.measurableSet).mpr
      (hA_cont.aestronglyMeasurable isOpen_stripSet.measurableSet)
  have hA0_int_box : IntegrableOn A0 (Ioc (0:ℝ) 1 ×ˢ Ioc (0:ℝ) 2) volume := by
    have hfin : (volume : Measure (ℝ × ℝ)) (Ioc (0:ℝ) 1 ×ˢ Ioc (0:ℝ) 2) ≠ ⊤ := by
      rw [Measure.volume_eq_prod, Measure.prod_prod]
      exact ENNReal.mul_ne_top measure_Ioc_lt_top.ne measure_Ioc_lt_top.ne
    refine Integrable.mono' (integrableOn_const (C := MA) (hs := hfin)) hA0_meas.restrict (Eventually.of_forall fun p => ?_)
    by_cases hp : p ∈ StripSet
    · simp only [A0, indicator_of_mem hp, Real.norm_eq_abs, abs_of_nonneg (hA_nn p hp)]; exact hMA_le p hp
    · simp only [A0, indicator_of_notMem hp, norm_zero]; exact hMA_pos.le
  have hpartA_eq_2d : ∫ s in (0:ℝ)..1, (∫ t in s..(s + 1), Aint s t) = ∫ p in Fs, Aint p.1 p.2 := by
    have h1 : ∫ s in (0:ℝ)..1, (∫ t in s..(s + 1), Aint s t) = ∫ p in Ioc (0:ℝ) 1 ×ˢ Ioc (0:ℝ) 2, A0 p := by
      rw [Measure.volume_eq_prod, ← Measure.prod_restrict, integral_prod _ (by
        have h := hA0_int_box; rwa [IntegrableOn, Measure.volume_eq_prod, ← Measure.prod_restrict] at h)]
      rw [intervalIntegral.integral_of_le (by norm_num : (0:ℝ) ≤ 1)]
      refine setIntegral_congr_fun measurableSet_Ioc fun s hs => ?_
      rw [intervalIntegral.integral_of_le (by linarith : s ≤ s + 1)]
      have hsub : Ioo s (s + 1) ⊆ Ioc (0:ℝ) 2 := fun t ht => ⟨by linarith [hs.1, ht.1], by linarith [hs.2, ht.2]⟩
      have heq : ∀ t ∈ Ioc (0:ℝ) 2, A0 (s, t) = (Ioo s (s + 1)).indicator (fun y => Aint s y) t := fun t _ => by
        by_cases ht : t ∈ Ioo s (s + 1)
        · have hst : (s, t) ∈ StripSet := ht; simp [A0, hst, ht, indicator_of_mem]
        · have hst : (s, t) ∉ StripSet := ht; simp [A0, hst, ht, indicator_of_notMem]
      rw [setIntegral_congr_fun measurableSet_Ioc heq,
        setIntegral_indicator measurableSet_Ioo, inter_eq_right.mpr hsub, integral_Ioc_eq_integral_Ioo]
    rw [h1]
    have hFs_ae : (Fs : Set (ℝ × ℝ)) =ᵐ[volume] (Ioc (0:ℝ) 1 ×ˢ Ioc (0:ℝ) 2) ∩ StripSet := by
      -- Symmetric difference lies in {p.1 = 0} ∪ {p.1 = 1}, measure 0!
      have hsub : symmDiff Fs ((Ioc (0:ℝ) 1 ×ˢ Ioc (0:ℝ) 2) ∩ StripSet) ⊆
          ({(0 : ℝ)} ×ˢ univ) ∪ ({(1 : ℝ)} ×ˢ univ) := by
        intro ⟨s, t⟩ h
        rcases h with ⟨h1, h2⟩ | ⟨h1, h2⟩
        · simp only [Fs, mem_ofPred_eq, mem_inter_iff, mem_prod, mem_Ioc] at h1 h2
          by_cases hs0 : s = 0
          · left; exact ⟨hs0, trivial⟩
          · exfalso
            have hsp : 0 < s := lt_of_le_of_ne h1.2.1 (Ne.symm hs0)
            exact h2 ⟨⟨⟨hsp, h1.2.2.le⟩, ⟨by linarith [h1.1.1], by linarith [h1.1.2, h1.2.2]⟩⟩, h1.1⟩
        · simp only [Fs, mem_ofPred_eq, mem_inter_iff, mem_prod, mem_Ioc] at h1 h2
          by_cases hs1 : s = 1
          · right; exact ⟨hs1, trivial⟩
          · exfalso
            have hsl : s < 1 := lt_of_le_of_ne h1.1.1.2 hs1
            exact h2 ⟨h1.2, h1.1.1.1.le, hsl⟩
      have hzero : (volume : Measure (ℝ × ℝ)) (({(0 : ℝ)} ×ˢ univ) ∪ ({(1 : ℝ)} ×ˢ univ)) = 0 := by
        refine measure_mono_null (subset_refl _) ?_
        rw [measure_union_null_iff]
        constructor <;> (rw [Measure.volume_eq_prod, Measure.prod_prod]; simp)
      exact Filter.eventuallyEq_iff_exists_mem.mpr ⟨(symmDiff Fs ((Ioc (0:ℝ) 1 ×ˢ Ioc (0:ℝ) 2) ∩ StripSet))ᶜ,
        mem_ae_iff.mpr (by rw [compl_compl]; exact measure_mono_null hsub hzero),
        fun p hp => by
          by_contra hne; exact hp (by simp only [mem_symmDiff]; tauto)⟩
    rw [setIntegral_congr_set hFs_ae, ← setIntegral_indicator isOpen_stripSet.measurableSet]
  have hFs_meas : MeasurableSet Fs :=
    isOpen_stripSet.measurableSet.inter
      ((measurableSet_le measurable_const measurable_fst).inter (measurableSet_lt measurable_fst measurable_const))
  have hA_int_Fs : IntegrableOn (fun p : ℝ × ℝ => Aint p.1 p.2) Fs volume := by
    have hsub : Fs ⊆ Icc (0:ℝ) 1 ×ˢ Icc (0:ℝ) 2 := fun p hp =>
      ⟨⟨hp.2.1, hp.2.2.le⟩, ⟨by linarith [hp.1.1, hp.2.1], by linarith [hp.1.2, hp.2.2]⟩⟩
    have hfin : (volume : Measure (ℝ × ℝ)) Fs ≠ ⊤ := ne_top_of_le_ne_top (by
      rw [Measure.volume_eq_prod, Measure.prod_prod]
      exact ENNReal.mul_ne_top measure_Icc_lt_top.ne measure_Icc_lt_top.ne) (measure_mono hsub)
    refine Integrable.mono' (integrableOn_const (C := MA) (hs := hfin))
      ((hA_cont.mono fun p hp => hp.1).aestronglyMeasurable hFs_meas) ?_
    filter_upwards [ae_restrict_mem hFs_meas] with p hp
    rw [Real.norm_eq_abs, abs_of_nonneg (hA_nn p hp.1)]; exact hMA_le p hp.1
  have hpartA_lint : ENNReal.ofReal (∫ s in (0:ℝ)..1, (∫ t in s..(s + 1), Aint s t)) =
      ∫⁻ p in Fs, ENNReal.ofReal (Aint p.1 p.2) := by
    rw [hpartA_eq_2d]
    exact ofReal_integral_eq_lintegral_ofReal hA_int_Fs
      (by filter_upwards [ae_restrict_mem hFs_meas] with p hp; exact hA_nn p hp.1)
  -- Step 2: Switch fundamental domain Fs → D_u
  have hA_per : ∀ s t, s < t → t < s + 1 → ENNReal.ofReal (Aint (s + 1) (t + 1)) = ENNReal.ofReal (Aint s t) :=
    fun s t _ _ => by
      congr 1; dsimp only [Aint]
      have hu := D.u_lift_shift hPer s t
      have hN : D.N_chord (s + 1) (t + 1) = D.N_chord s t := by
        dsimp only [ChordData.N_chord]; rw [hu, hPer s, hPer t, hPer (D.u_lift s t)]
      rw [hu, hN, hc_per, hPer, periodic_deriv hPer s, periodic_deriv hPer t]
  have hdom := lintegral_fundamental_domain_eq D hL hPer hC2 hW0 hStrict
    (H := fun p => ENNReal.ofReal (Aint p.1 p.2)) hA_per
  -- Step 3: 2D Change of Variables on D_u via Phi!
  classical
  let A_uq : ℝ × ℝ → ℝ := fun r =>
    if hr : r ∈ D.Phi '' D.D_u then
      let p := hr.choose
      (k0 g (D.u_lift p.1 p.2) ^ 2 / w0 g (D.u_lift p.1 p.2) ^ 5) *
        ((omega0 (g (D.u_lift p.1 p.2)) (deriv g p.2) - omega0 (g (D.u_lift p.1 p.2)) (deriv g p.1)) ^ 2 /
          D.N_chord p.1 p.2)
    else 0
  have hAuq_eq : ∀ s t, (s, t) ∈ D.D_u →
      A_uq (D.Phi (s, t)) = (k0 g (D.u_lift s t) ^ 2 / w0 g (D.u_lift s t) ^ 5) *
        ((omega0 (g (D.u_lift s t)) (deriv g t) - omega0 (g (D.u_lift s t)) (deriv g s)) ^ 2 / D.N_chord s t) := by
    intro s t hst
    have hmem : D.Phi (s, t) ∈ D.Phi '' D.D_u := ⟨(s, t), hst, rfl⟩
    have hA_val : A_uq (D.Phi (s, t)) =
        (k0 g (D.u_lift hmem.choose.1 hmem.choose.2) ^ 2 / w0 g (D.u_lift hmem.choose.1 hmem.choose.2) ^ 5) *
          ((omega0 (g (D.u_lift hmem.choose.1 hmem.choose.2)) (deriv g hmem.choose.2) -
            omega0 (g (D.u_lift hmem.choose.1 hmem.choose.2)) (deriv g hmem.choose.1)) ^ 2 /
            D.N_chord hmem.choose.1 hmem.choose.2) := by
      dsimp only [A_uq]; rw [dite_eq_left_of_eq_true (eq_true hmem)]
    rw [hA_val]
    have hp_eq : hmem.choose = (s, t) :=
      D.phi_injOn_strip hL hPer hC2 hW0 hStrict hmem.choose_spec.1.1 hst.1 hmem.choose_spec.2
    rw [hp_eq]
  have hDu_open : IsOpen D.D_u := by
    rw [Metric.isOpen_iff]; intro p ⟨hp_s, hu0, hu1⟩
    have hcont := (D.differentiableAt_u_lift hC2 (hpos_s p.1 p.2 hp_s.1 hp_s.2)).continuousAt
    obtain ⟨ε, hε, hball⟩ := Metric.mem_nhds_iff.mp
      (Filter.inter_mem (isOpen_stripSet.mem_nhds hp_s) (hcont.preimage_mem_nhds (Ioo_mem_nhds hu0 hu1)))
    exact ⟨ε, hε, hball⟩
  have hcov := MeasureTheory.lintegral_image_eq_lintegral_abs_det_fderiv_mul (μ := volume)
    (s := D.D_u) (f := D.Phi)
    (f' := fun p =>
      let u := D.u_lift p.1 p.2
      let us := -omega0 (g u) (deriv g p.1) / (D.N_chord p.1 p.2 * w0 g u)
      let ut := omega0 (g u) (deriv g p.2) / (D.N_chord p.1 p.2 * w0 g u)
      let Cug := omega0 (deriv g u) (g p.1)
      (us • ContinuousLinearMap.fst ℝ ℝ ℝ + ut • ContinuousLinearMap.snd ℝ ℝ ℝ).prod
        ((Cug * us + omega0 (g u) (deriv g p.1)) • ContinuousLinearMap.fst ℝ ℝ ℝ +
          (Cug * ut) • ContinuousLinearMap.snd ℝ ℝ ℝ))
    hDu_open.measurableSet
    (fun p hp => (D.hasFDerivAt_phi hL hC2 hW0 hStrict hp.1).hasFDerivWithinAt)
    ((D.phi_injOn_strip hL hPer hC2 hW0 hStrict).mono fun p hp => hp.1)
    (fun r => ENNReal.ofReal (A_uq r))
  have hcov_match : ∫⁻ p in D.D_u, ENNReal.ofReal (Aint p.1 p.2) =
      ∫⁻ r in D.Omega_uq, ENNReal.ofReal (A_uq r) := by
    rw [← D.phi_image_Du hL hPer hC2 hW0 hStrict, hcov]
    refine setLIntegral_congr_fun hDu_open.measurableSet fun ⟨s, t⟩ hp => ?_
    have hdet := prod_clm_det
      (-omega0 (g (D.u_lift s t)) (deriv g s) / (D.N_chord s t * w0 g (D.u_lift s t)))
      (omega0 (g (D.u_lift s t)) (deriv g t) / (D.N_chord s t * w0 g (D.u_lift s t)))
      (omega0 (deriv g (D.u_lift s t)) (g s) *
        (-omega0 (g (D.u_lift s t)) (deriv g s) / (D.N_chord s t * w0 g (D.u_lift s t))) +
        omega0 (g (D.u_lift s t)) (deriv g s))
      (omega0 (deriv g (D.u_lift s t)) (g s) *
        (omega0 (g (D.u_lift s t)) (deriv g t) / (D.N_chord s t * w0 g (D.u_lift s t))))
    have hdet_simp :
        (-omega0 (g (D.u_lift s t)) (deriv g s) / (D.N_chord s t * w0 g (D.u_lift s t))) *
          (omega0 (deriv g (D.u_lift s t)) (g s) *
            (omega0 (g (D.u_lift s t)) (deriv g t) / (D.N_chord s t * w0 g (D.u_lift s t)))) -
        (omega0 (g (D.u_lift s t)) (deriv g t) / (D.N_chord s t * w0 g (D.u_lift s t))) *
          (omega0 (deriv g (D.u_lift s t)) (g s) *
            (-omega0 (g (D.u_lift s t)) (deriv g s) / (D.N_chord s t * w0 g (D.u_lift s t))) +
            omega0 (g (D.u_lift s t)) (deriv g s)) =
        (-omega0 (g (D.u_lift s t)) (deriv g s)) * omega0 (g (D.u_lift s t)) (deriv g t) /
          (D.N_chord s t * w0 g (D.u_lift s t)) := by ring
    have ⟨hNc_pos, hNc_eq⟩ := D.chord_eq_N_smul_g_u_lift hL hW0 (hpos_s s t hp.1.1 hp.1.2)
    have hωs_neg : omega0 (g (D.u_lift s t)) (deriv g s) < 0 := by
      have h1 : omega0 (g t - g s) (deriv g s) = D.N_chord s t * omega0 (g (D.u_lift s t)) (deriv g s) := by
        rw [hNc_eq, omega0_smul_left]
      have h2 := hpos_s s t hp.1.1 hp.1.2; rw [omega0_antisymm] at h1; nlinarith
    have hωt_pos : 0 < omega0 (g (D.u_lift s t)) (deriv g t) := by
      have h1 : omega0 (g t - g s) (deriv g t) = D.N_chord s t * omega0 (g (D.u_lift s t)) (deriv g t) := by
        rw [hNc_eq, omega0_smul_left]
      have h2 := omega0_deriv_chord_pos hW0 hStrict hp.1.2 (by linarith [hp.1.1]); rw [hPer s] at h2
      have h3 : omega0 (deriv g t) (g s - g t) = -omega0 (deriv g t) (g t - g s) := by simp [omega0]; ring
      rw [omega0_antisymm] at h1; nlinarith
    have hdet_pos : 0 < (-omega0 (g (D.u_lift s t)) (deriv g s)) * omega0 (g (D.u_lift s t)) (deriv g t) /
        (D.N_chord s t * w0 g (D.u_lift s t)) :=
      div_pos (mul_pos (by linarith) hωt_pos) (mul_pos hNc_pos (hW0 _))
    rw [hAuq_eq s t hp, hdet, hdet_simp, abs_of_pos hdet_pos, ← ENNReal.ofReal_mul hdet_pos.le]
    congr 1; dsimp only [Aint, cCoeff]
    have hw : w0 g (D.u_lift s t) ≠ 0 := (hW0 _).ne'
    have hN : D.N_chord s t ≠ 0 := hNc_pos.ne'
    field_simp [hw, hN]
  -- Step 4: Tonelli on Omega_uq + inner_q_lower_bound!
  have hΩ_open : IsOpen D.Omega_uq := by
    have hθg_c : Continuous D.θ_g := continuous_iff_continuousAt.mpr fun x => (D.hθ_g_deriv x).continuousAt
    have hqm_c : Continuous D.q_min := by
      have hsm_c : Continuous D.s_min := D.hθ_tan_inv_cont.comp hθg_c
      have h0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp hC2.continuous
      have h1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp hC2.continuous
      have k0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp (hC2.continuous.comp hsm_c)
      have k1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp (hC2.continuous.comp hsm_c)
      exact (h0.mul k1).sub (h1.mul k0)
    have hqM_c : Continuous D.q_max := by
      have hsM_c : Continuous D.s_max := D.hθ_tan_inv_cont.comp (hθg_c.add continuous_const)
      have h0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp hC2.continuous
      have h1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp hC2.continuous
      have k0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp (hC2.continuous.comp hsM_c)
      have k1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp (hC2.continuous.comp hsM_c)
      exact (h0.mul k1).sub (h1.mul k0)
    exact (isOpen_lt continuous_const continuous_fst).inter
      ((isOpen_lt continuous_fst continuous_const).inter
        ((isOpen_lt (hqm_c.comp continuous_fst) continuous_snd).inter
          (isOpen_lt continuous_snd (hqM_c.comp continuous_fst))))
  have hAuq_meas : AEMeasurable (fun r => D.Omega_uq.indicator (fun r => ENNReal.ofReal (A_uq r)) r) volume := by
    -- A_uq on Omega_uq = (Aint / det DPhi) ∘ Phi⁻¹, which is continuous on open Omega_uq? Even easier:
    -- Show Measurable via Phi being a homeomorphism OR show ContinuousOn A_uq Omega_uq directly via s_dec/t_inc,
    -- OR use `lintegral_prod_le`? Wait: we only need `∫⁻ u in Ioo 0 1, ∫⁻ q in Ioo (q_min u) (q_max u), ... ≤ ∫⁻ r in Omega_uq, ...`!
    -- Actually `MeasureTheory.lintegral_prod_le` DOESN'T EVEN EXIST; let's check if A_uq is ContinuousOn Omega_uq!
    -- Even better: Phi is continuous & open (or we have A_uq(u, q) = ... with continuous s_dec, t_inc? Wait: s_dec, t_inc are continuous in q, what about jointly in (u, q)?).
    -- YES! A continuous bijection from open D_u to open Omega_uq with continuous inverse? We don't even need Invariance of Domain:
    -- `Phi` has `HasFDerivAt` with invertible derivative everywhere on open `D_u`, so by `HasStrictFDerivAt` / IFT?
    -- NO! Even simpler: `(fun r => ENNReal.ofReal (A_uq r))` is ALREADY measurable on `Omega_uq` via `IsOpenMap`? No, wait:
    -- `Phi` maps every open ball `B ⊆ D_u` to a measurable set? YES! `MeasurableSet.image_of_continuousOn_injOn` is in Mathlib (Lusin–Suslin)!!
    -- Even simpler: `Phi '' U` is `MeasurableSet` for every open `U ⊆ D_u` (by `IsOpen.isSigmaCompact` → `IsCompact.image` → countable union of compact sets = Borel measurable!!)!
    have hPre_meas : ∀ t : ℝ, MeasurableSet {r ∈ D.Omega_uq | t < A_uq r} := fun t => by
      have hopen_pre : IsOpen {p ∈ D.D_u | t < A_uq (D.Phi p)} := by
        have hcont_comp : ContinuousOn (fun p : ℝ × ℝ =>
            (k0 g (D.u_lift p.1 p.2) ^ 2 / w0 g (D.u_lift p.1 p.2) ^ 5) *
              ((omega0 (g (D.u_lift p.1 p.2)) (deriv g p.2) - omega0 (g (D.u_lift p.1 p.2)) (deriv g p.1)) ^ 2 /
                D.N_chord p.1 p.2)) D.D_u := by
          have hu_c : ContinuousOn (fun p : ℝ × ℝ => D.u_lift p.1 p.2) D.D_u := hu_contOn.mono fun p hp => hp.1
          have hN_c : ContinuousOn (fun p : ℝ × ℝ => D.N_chord p.1 p.2) D.D_u := hN_contOn.mono fun p hp => hp.1
          have hgu_c : ContinuousOn (fun p : ℝ × ℝ => g (D.u_lift p.1 p.2)) D.D_u := hC2.continuous.comp_continuousOn hu_c
          have hω : ∀ {u v : ℝ × ℝ → Plane}, ContinuousOn u D.D_u → ContinuousOn v D.D_u →
              ContinuousOn (fun p => omega0 (u p) (v p)) D.D_u := fun hu hv => by
            have h0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp_continuousOn hu
            have h1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp_continuousOn hu
            have k0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp_continuousOn hv
            have k1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp_continuousOn hv
            exact (h0.mul k1).sub (h1.mul k0)
          have hωs_c := hω hgu_c (hg1.continuous.comp continuous_fst).continuousOn
          have hωt_c := hω hgu_c (hg1.continuous.comp continuous_snd).continuousOn
          have h1 := ((hk_cont.comp_continuousOn hu_c).pow 2).div ((hw_cont.comp_continuousOn hu_c).pow 5)
            fun p _ => pow_ne_zero 5 (hW0 _).ne'
          exact h1.mul (((hωt_c.sub hωs_c).pow 2).div hN_c fun p hp =>
            (D.chord_eq_N_smul_g_u_lift hL hW0 (hpos_s p.1 p.2 hp.1.1 hp.1.2)).1.ne')
        have hcont_Auq : ContinuousOn (fun p => A_uq (D.Phi p)) D.D_u :=
          hcont_comp.congr fun p hp => hAuq_eq p.1 p.2 hp
        exact hcont_Auq.isOpen_inter_preimage hDu_open isOpen_Ioi
      have himg_eq : {r ∈ D.Omega_uq | t < A_uq r} = D.Phi '' {p ∈ D.D_u | t < A_uq (D.Phi p)} := by
        ext r; constructor
        · rintro ⟨hrΩ, hrt⟩
          have hr_img : r ∈ D.Phi '' D.D_u := (D.phi_image_Du hL hPer hC2 hW0 hStrict).symm ▸ hrΩ
          rcases hr_img with ⟨p, hp, rfl⟩
          exact ⟨p, ⟨hp, hrt⟩, rfl⟩
        · rintro ⟨p, ⟨hp, hpt⟩, rfl⟩
          exact ⟨(D.phi_image_Du hL hPer hC2 hW0 hStrict) ▸ ⟨p, hp, rfl⟩, hpt⟩
      rw [himg_eq]
      -- Open subset of ℝ × ℝ is σ-compact, and Phi is continuous on D_u, so image is countable union of compact sets → measurable!
      have hPhi_cont : ContinuousOn D.Phi D.D_u := by
        have hu_c : ContinuousOn (fun p : ℝ × ℝ => D.u_lift p.1 p.2) D.D_u := hu_contOn.mono fun p hp => hp.1
        have hgu_c := hC2.continuous.comp_continuousOn hu_c
        have hgs_c : ContinuousOn (fun p : ℝ × ℝ => g p.1) D.D_u := (hC2.continuous.comp continuous_fst).continuousOn
        have h0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp_continuousOn hgu_c
        have h1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp_continuousOn hgu_c
        have k0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp_continuousOn hgs_c
        have k1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp_continuousOn hgs_c
        exact hu_c.prodMk ((h0.mul k1).sub (h1.mul k0))
      -- Every open set U ⊆ ℝ × ℝ is a countable union of closed balls contained in U!
      let U : Set (ℝ × ℝ) := {p ∈ D.D_u | t < A_uq (D.Phi p)}
      have hU_sub : U ⊆ D.D_u := fun p hp => hp.1
      have hU_union : ∃ K : ℕ → Set (ℝ × ℝ), (∀ n, IsCompact (K n) ∧ K n ⊆ U) ∧ U = ⋃ n, K n := by
        -- Enumerate rational center + positive rational radius closed balls contained in U!
        have hopen_U : IsOpen U := hopen_pre
        let balls : Set (Set (ℝ × ℝ)) :=
          {B | ∃ (q1 q2 r : ℚ), 0 < r ∧ Metric.closedBall ((q1 : ℝ), (q2 : ℝ)) (r : ℝ) ⊆ U ∧
            B = Metric.closedBall ((q1 : ℝ), (q2 : ℝ)) (r : ℝ)}
        have hballs_cnt : balls.Countable := by
          let f : ℚ × ℚ × ℚ → Set (ℝ × ℝ) := fun x => Metric.closedBall ((x.1 : ℝ), (x.2.1 : ℝ)) (x.2.2 : ℝ)
          refine (Set.countable_range f).mono ?_
          rintro B ⟨q1, q2, r, _, _, rfl⟩; exact ⟨(q1, q2, r), rfl⟩
        have hU_eq_sUnion : U = ⋃₀ balls := by
          ext p; constructor
          · intro hp
            obtain ⟨ε, hε, hball⟩ := Metric.isOpen_iff.mp hopen_U p hp
            obtain ⟨q1, hq1⟩ := exists_rat_btwn (show p.1 - ε / 4 < p.1 + ε / 4 by linarith)
            obtain ⟨q2, hq2⟩ := exists_rat_btwn (show p.2 - ε / 4 < p.2 + ε / 4 by linarith)
            obtain ⟨r, hr1, hr2⟩ := exists_rat_btwn (show ε / 3 < ε / 2 by linarith)
            have hdist : dist p ((q1 : ℝ), (q2 : ℝ)) < ε / 3 := by
              rw [Prod.dist_eq, max_lt_iff, Real.dist_eq, Real.dist_eq, abs_lt, abs_lt]
              exact ⟨⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩⟩
            have hsub_b : Metric.closedBall ((q1 : ℝ), (q2 : ℝ)) (r : ℝ) ⊆ U := fun x hx => by
              apply hball; rw [Metric.mem_ball]
              calc dist x p ≤ dist x ((q1 : ℝ), (q2 : ℝ)) + dist ((q1 : ℝ), (q2 : ℝ)) p := dist_triangle _ _ _
                _ ≤ (r : ℝ) + dist p ((q1 : ℝ), (q2 : ℝ)) := by
                    have h1 : dist x ((q1 : ℝ), (q2 : ℝ)) ≤ (r : ℝ) := Metric.mem_closedBall.mp hx
                    rw [dist_comm ((q1 : ℝ), (q2 : ℝ)) p]; linarith
                _ < ε / 2 + ε / 3 := add_lt_add hr2 hdist
                _ < ε := by linarith
            refine ⟨Metric.closedBall ((q1 : ℝ), (q2 : ℝ)) (r : ℝ),
              ⟨q1, q2, r, by exact_mod_cast (by linarith : (0 : ℝ) < r), hsub_b, rfl⟩,
              le_of_lt (hdist.trans hr1)⟩
          · rintro ⟨B, ⟨_, _, _, _, hsub, rfl⟩, hpB⟩; exact hsub hpB
        rcases balls.eq_empty_or_nonempty with hemp | hne
        · refine ⟨fun _ => ∅, fun _ => ⟨isCompact_empty, empty_subset _⟩, ?_⟩
          rw [hU_eq_sUnion, hemp]; simp
        · obtain ⟨K, hK⟩ := hballs_cnt.exists_eq_range hne
          refine ⟨K, fun n => ?_, ?_⟩
          · have hmem : K n ∈ balls := hK ▸ mem_range_self n
            rcases hmem with ⟨q1, q2, r, _, hsub, hBeq⟩
            exact ⟨hBeq ▸ isCompact_closedBall _ _, hBeq ▸ hsub⟩
          · rw [hU_eq_sUnion, hK, sUnion_range]
      obtain ⟨K, hK_prop, hU_eq⟩ := hU_union
      change MeasurableSet (D.Phi '' U)
      rw [hU_eq, image_iUnion]
      exact MeasurableSet.iUnion fun n =>
        ((hK_prop n).1.image_of_continuousOn (hPhi_cont.mono ((hK_prop n).2.trans hU_sub))).measurableSet
    -- Measurability of Omega_uq.indicator A_uq follows from measurability of upper level sets {r ∈ Omega_uq | t < A_uq r}!
    have hmeas_ind : Measurable (D.Omega_uq.indicator A_uq) := by
      refine measurable_of_Ioi fun t => ?_
      by_cases ht : t < 0
      · have heq : D.Omega_uq.indicator A_uq ⁻¹' Ioi t = D.Omega_uqᶜ ∪ {r ∈ D.Omega_uq | t < A_uq r} := by
          ext r; by_cases hr : r ∈ D.Omega_uq <;> simp [indicator, hr, ht]
        rw [heq]; exact hΩ_open.measurableSet.compl.union (hPre_meas t)
      · push Not at ht
        have heq : D.Omega_uq.indicator A_uq ⁻¹' Ioi t = {r ∈ D.Omega_uq | t < A_uq r} := by
          ext r; by_cases hr : r ∈ D.Omega_uq
          · simp [hr]
          · simp [hr, not_lt.mpr ht]
        rw [heq]; exact hPre_meas t
    have heq_ind : (fun r => D.Omega_uq.indicator (fun r => ENNReal.ofReal (A_uq r)) r) =
        fun r => ENNReal.ofReal (D.Omega_uq.indicator A_uq r) := by
      funext r; by_cases hr : r ∈ D.Omega_uq <;> simp [hr]
    rw [heq_ind]
    exact (ENNReal.measurable_ofReal.comp hmeas_ind).aemeasurable
  have htonelli : ∫⁻ r in D.Omega_uq, ENNReal.ofReal (A_uq r) =
      ∫⁻ u in Ioo (0:ℝ) 1, ∫⁻ q in Ioo (D.q_min u) (D.q_max u), ENNReal.ofReal (A_uq (u, q)) := by
    rw [← lintegral_indicator hΩ_open.measurableSet, Measure.volume_eq_prod,
      lintegral_prod _ (by rwa [← Measure.volume_eq_prod])]
    rw [← lintegral_indicator measurableSet_Ioo]
    congr 1; funext u
    by_cases hu : u ∈ Ioo (0:ℝ) 1
    · rw [indicator_of_mem hu, ← lintegral_indicator measurableSet_Ioo]
      congr 1; funext q
      by_cases hq : q ∈ Ioo (D.q_min u) (D.q_max u)
      · have hmem : (u, q) ∈ D.Omega_uq := ⟨hu.1, hu.2, hq.1, hq.2⟩
        simp only [indicator_of_mem hmem, indicator_of_mem hq]
      · have hmem : (u, q) ∉ D.Omega_uq := fun h => hq ⟨h.2.2.1, h.2.2.2⟩
        simp only [indicator_of_notMem hmem, indicator_of_notMem hq]
    · rw [indicator_of_notMem hu]
      have h0 : ∀ q, D.Omega_uq.indicator (fun r => ENNReal.ofReal (A_uq r)) (u, q) = 0 := fun q =>
        indicator_of_notMem (fun h => hu ⟨h.1, h.2.1⟩) _
      simp_rw [h0]; simp
  -- Step 5: Apply inner_q_lower_bound pointwise for u ∈ Ioo 0 1 and integrate!
  have hJK_cont : Continuous (fun u => (L ^ 4 / (4 * AreaK)) * (k0 g u ^ 2 / w0 g u ^ 5) * ‖g u‖ ^ 4) :=
    (continuous_const.mul ((hk_cont.pow 2).div (hw_cont.pow 5) fun u => pow_ne_zero 5 (hW0 u).ne')).mul
      (hC2.continuous.norm.pow 4)
  have hJK_nn : ∀ u, 0 ≤ (L ^ 4 / (4 * AreaK)) * (k0 g u ^ 2 / w0 g u ^ 5) * ‖g u‖ ^ 4 := fun u =>
    mul_nonneg (mul_nonneg (div_nonneg (pow_nonneg hL.le 4) (by linarith))
      (div_nonneg (sq_nonneg _) (pow_nonneg (hW0 u).le 5))) (pow_nonneg (norm_nonneg _) 4)
  have hle_enn : ENNReal.ofReal ((L ^ 4 / (4 * AreaK)) * JK) ≤
      ENNReal.ofReal (∫ s in (0:ℝ)..1, (∫ t in s..(s + 1), Aint s t)) := by
    rw [hpartA_lint, hdom, hcov_match, htonelli]
    have h1 : ENNReal.ofReal ((L ^ 4 / (4 * AreaK)) * JK) =
        ∫⁻ u in Ioo (0:ℝ) 1, ENNReal.ofReal ((L ^ 4 / (4 * AreaK)) * (k0 g u ^ 2 / w0 g u ^ 5) * ‖g u‖ ^ 4) := by
      have hrew : (L ^ 4 / (4 * AreaK)) * JK =
          ∫ u in Ioo (0:ℝ) 1, (L ^ 4 / (4 * AreaK)) * (k0 g u ^ 2 / w0 g u ^ 5) * ‖g u‖ ^ 4 := by
        dsimp only [JK]
        rw [← intervalIntegral.integral_const_mul, intervalIntegral.integral_of_le (by norm_num : (0:ℝ) ≤ 1),
          integral_Ioc_eq_integral_Ioo]
        refine setIntegral_congr_fun measurableSet_Ioo fun u _ => by ring
      rw [hrew]
      exact ofReal_integral_eq_lintegral_ofReal
        (hJK_cont.continuousOn.integrableOn_Icc.mono_set Ioo_subset_Icc_self)
        (Eventually.of_forall hJK_nn)
    rw [h1]
    refine lintegral_mono_ae ?_
    filter_upwards [ae_restrict_mem measurableSet_Ioo] with u hu
    exact inner_q_lower_bound D hL hPer hC2 hW0 hStrict hPetty hu.1 hu.2 hAuq_eq
  have hpartA_nn : 0 ≤ ∫ s in (0:ℝ)..1, (∫ t in s..(s + 1), Aint s t) := by
    rw [hpartA_eq_2d]
    exact setIntegral_nonneg hFs_meas fun p hp => hA_nn p hp.1
  exact (ENNReal.ofReal_le_ofReal_iff hpartA_nn).mp hle_enn

/-! ### Part 8: Main Geometric Rigidity Theorem -/

/-- Auxiliary lemma: if a constant-speed `C²` circle `g(s) = c₀ + c₁ exp(2π i s)` satisfies equality
in the polar Cauchy–Schwarz inequality `f_cs(u) = C * h_cs(u)` on `[0, 1]`, then `c₀ = 0` and
`‖g s‖ = ‖c₁‖` everywhere. -/
private lemma circle_center_zero_of_polar_cs_eq {g : ℝ → Plane} {L : ℝ} (hL : 0 < L)
    (hC2 : ContDiff ℝ 2 g) (hSpeed : ∀ s, ‖deriv g s‖ = L) (hW0 : ∀ s, 0 < w0 g s)
    (c0 c1 : ℂ) (hc_eq : ∀ s : ℝ, (⟨g s 0, g s 1⟩ : ℂ) = c0 + c1 * Complex.exp (2 * ↑π * Complex.I * ↑s))
    (C : ℝ) (hC_eq : ∀ u ∈ Icc (0:ℝ) 1,
      (k0 g u / w0 g u ^ 2) * ‖g u‖ ^ 2 / Real.sqrt (w0 g u) = C * (Real.sqrt (w0 g u) / ‖g u‖)) :
    ∃ R : ℝ, 0 < R ∧ ∀ s, ‖g s‖ = R := by
  have hg1 : ContDiff ℝ 1 (deriv g) := contDiff_deriv_of_contDiff_two hC2
  have hg_ne : ∀ s, g s ≠ 0 := fun s h0 => by have := hW0 s; rw [w0, h0, omega0] at this; simp at this
  let z : ℝ → ℂ := fun s => ⟨g s 0, g s 1⟩
  have hz_eq : ∀ s : ℝ, z s = c0 + c1 * Complex.exp (2 * ↑π * Complex.I * (s : ℂ)) := hc_eq
  have hz_deriv : ∀ s : ℝ, HasDerivAt z (2 * ↑π * Complex.I * c1 * Complex.exp (2 * ↑π * Complex.I * (s : ℂ))) s := fun s => by
    have hfn : z = fun t : ℝ => c0 + c1 * Complex.exp (2 * ↑π * Complex.I * (t : ℂ)) := funext hz_eq
    rw [hfn]
    have h1 : HasDerivAt (fun t : ℝ => (2 * ↑π * Complex.I : ℂ) * (t : ℂ)) (2 * ↑π * Complex.I) s := by
      have := (Complex.ofRealCLM.hasDerivAt (x := s)).const_mul (2 * ↑π * Complex.I : ℂ)
      simpa using this
    have h2 := ((h1.cexp).const_mul c1).const_add c0
    convert h2 using 1; ring
  have hg'_z : ∀ s : ℝ, (⟨deriv g s 0, deriv g s 1⟩ : ℂ) =
      2 * ↑π * Complex.I * c1 * Complex.exp (2 * ↑π * Complex.I * (s : ℂ)) := fun s => by
    have h0 := hasDerivAt_coord (hC2.differentiable (by norm_num) s).hasDerivAt 0
    have h1 := hasDerivAt_coord (hC2.differentiable (by norm_num) s).hasDerivAt 1
    have hfn : z = fun t => (g t 0 : ℂ) + (g t 1 : ℂ) * Complex.I := by
      funext t; apply Complex.ext <;> simp [z]
    have hd : HasDerivAt z ((deriv g s 0 : ℂ) + (deriv g s 1 : ℂ) * Complex.I) s := by
      rw [hfn]; exact h0.ofReal_comp.add (h1.ofReal_comp.mul_const Complex.I)
    have hu := hd.unique (hz_deriv s)
    rw [← hu]; apply Complex.ext <;> simp
  have hg''_z : ∀ s : ℝ, (⟨deriv (deriv g) s 0, deriv (deriv g) s 1⟩ : ℂ) =
      -(4 * ↑π ^ 2) * c1 * Complex.exp (2 * ↑π * Complex.I * (s : ℂ)) := fun s => by
    have h0 := hasDerivAt_coord (hg1.differentiable one_ne_zero s).hasDerivAt 0
    have h1 := hasDerivAt_coord (hg1.differentiable one_ne_zero s).hasDerivAt 1
    let z' : ℝ → ℂ := fun t => ⟨deriv g t 0, deriv g t 1⟩
    have hd1 : HasDerivAt z' ((deriv (deriv g) s 0 : ℂ) + (deriv (deriv g) s 1 : ℂ) * Complex.I) s := by
      have hfn : z' = fun t => (deriv g t 0 : ℂ) + (deriv g t 1 : ℂ) * Complex.I := by
        funext t; apply Complex.ext <;> simp [z']
      rw [hfn]; exact h0.ofReal_comp.add (h1.ofReal_comp.mul_const Complex.I)
    have hd2 : HasDerivAt z' (-(4 * ↑π ^ 2) * c1 * Complex.exp (2 * ↑π * Complex.I * (s : ℂ))) s := by
      have hfn : z' = fun t : ℝ => 2 * ↑π * Complex.I * c1 * Complex.exp (2 * ↑π * Complex.I * (t : ℂ)) :=
        funext hg'_z
      rw [hfn]
      have h1' : HasDerivAt (fun t : ℝ => (2 * ↑π * Complex.I : ℂ) * (t : ℂ)) (2 * ↑π * Complex.I) s := by
        have := (Complex.ofRealCLM.hasDerivAt (x := s)).const_mul (2 * ↑π * Complex.I : ℂ)
        simpa using this
      have h2' := (h1'.cexp).const_mul (2 * ↑π * Complex.I * c1)
      convert h2' using 1
      have hI2 : Complex.I ^ 2 = -1 := Complex.I_sq
      calc -(4 * ↑π ^ 2) * c1 * Complex.exp (2 * ↑π * Complex.I * ↑s)
          = 4 * ↑π ^ 2 * Complex.I ^ 2 * c1 * Complex.exp (2 * ↑π * Complex.I * ↑s) := by rw [hI2]; ring
        _ = 2 * ↑π * Complex.I * c1 * (Complex.exp (2 * ↑π * Complex.I * ↑s) * (2 * ↑π * Complex.I)) := by ring
    have hu := hd1.unique hd2
    rw [← hu]; apply Complex.ext <;> simp
  set R := ‖c1‖
  have hR_pos : 0 < R := by
    have hnorm : ‖(⟨deriv g 0 0, deriv g 0 1⟩ : ℂ)‖ = L := by
      have hsq : ‖(⟨deriv g 0 0, deriv g 0 1⟩ : ℂ)‖ ^ 2 = L ^ 2 := by
        rw [Complex.sq_norm, Complex.normSq_apply, ← hSpeed 0, norm_sq_plane]; simp; ring
      nlinarith [norm_nonneg (⟨deriv g 0 0, deriv g 0 1⟩ : ℂ)]
    rw [hg'_z 0] at hnorm
    simp only [Complex.ofReal_zero, mul_zero, Complex.exp_zero, mul_one, norm_mul, Complex.norm_I,
      Complex.norm_ofNat, Complex.norm_real, Real.norm_of_nonneg Real.pi_pos.le] at hnorm
    have h2piR : 2 * π * R = L := by dsimp only [R]; linarith
    nlinarith [Real.pi_pos]
  have hk0_const : ∀ s : ℝ, k0 g s = 8 * π ^ 3 * R ^ 2 := fun s => by
    have h1 : k0 g s = (starRingEnd ℂ (⟨deriv g s 0, deriv g s 1⟩ : ℂ) *
        (⟨deriv (deriv g) s 0, deriv (deriv g) s 1⟩ : ℂ)).im := by
      simp [k0, omega0]; ring
    rw [h1, hg'_z s, hg''_z s]
    have hconj_exp : starRingEnd ℂ (Complex.exp (2 * ↑π * Complex.I * (s : ℂ))) *
        Complex.exp (2 * ↑π * Complex.I * (s : ℂ)) = 1 := by
      have hnorm_e : ‖Complex.exp (2 * ↑π * Complex.I * (s : ℂ))‖ = 1 := by
        rw [show (2 : ℂ) * ↑π * Complex.I * ↑s = ↑(2 * π * s) * Complex.I by push_cast; ring,
          Complex.norm_exp_ofReal_mul_I]
      rw [mul_comm, Complex.mul_conj, Complex.normSq_eq_norm_sq, hnorm_e]; simp
    have hconj_c1 : starRingEnd ℂ c1 * c1 = ((R ^ 2 : ℝ) : ℂ) := by
      rw [mul_comm, Complex.mul_conj, Complex.normSq_eq_norm_sq]
    have hcalc : starRingEnd ℂ (2 * ↑π * Complex.I * c1 * Complex.exp (2 * ↑π * Complex.I * ↑s)) *
        (-(4 * ↑π ^ 2) * c1 * Complex.exp (2 * ↑π * Complex.I * ↑s)) =
        ((8 * π ^ 3 * R ^ 2 : ℝ) : ℂ) * Complex.I := by
      simp only [map_mul, map_ofNat, Complex.conj_ofReal, Complex.conj_I]
      calc 2 * ↑π * -Complex.I * (starRingEnd ℂ) c1 * (starRingEnd ℂ) (Complex.exp (2 * ↑π * Complex.I * ↑s)) *
            (-(4 * ↑π ^ 2) * c1 * Complex.exp (2 * ↑π * Complex.I * ↑s))
          = (8 * ↑π ^ 3) * ((starRingEnd ℂ) c1 * c1) *
            ((starRingEnd ℂ) (Complex.exp (2 * ↑π * Complex.I * ↑s)) * Complex.exp (2 * ↑π * Complex.I * ↑s)) *
            Complex.I := by ring
        _ = ((8 * π ^ 3 * R ^ 2 : ℝ) : ℂ) * Complex.I := by
            rw [hconj_c1, hconj_exp]; push_cast; ring
    rw [hcalc, Complex.mul_I_im, Complex.ofReal_re]
  have hC_pos : 0 < C := by
    have h0 := hC_eq 0 (by norm_num)
    rw [hk0_const 0] at h0
    have hf0 : 0 < (8 * π ^ 3 * R ^ 2 / w0 g 0 ^ 2) * ‖g 0‖ ^ 2 / Real.sqrt (w0 g 0) :=
      div_pos (mul_pos (div_pos (by positivity) (sq_pos_of_pos (hW0 0)))
        (sq_pos_of_pos (norm_pos_iff.mpr (hg_ne 0)))) (Real.sqrt_pos.mpr (hW0 0))
    have hh0 : 0 < Real.sqrt (w0 g 0) / ‖g 0‖ := div_pos (Real.sqrt_pos.mpr (hW0 0)) (norm_pos_iff.mpr (hg_ne 0))
    nlinarith
  set lam := (C / (8 * π ^ 3 * R ^ 2)) ^ ((1 : ℝ) / 3)
  have hlam_pos : 0 < lam := Real.rpow_pos_of_pos (div_pos hC_pos (by positivity)) _
  have hnorm_prop : ∀ u ∈ Icc (0:ℝ) 1, ‖g u‖ ^ 2 = lam ^ 2 * w0 g u ^ 2 := by
    intro u hu
    have h1 := hC_eq u hu
    rw [hk0_const u] at h1
    have hcube : (‖g u‖ / w0 g u) ^ 3 = C / (8 * π ^ 3 * R ^ 2) := by
      have hw : w0 g u ≠ 0 := (hW0 u).ne'
      have hsqw : Real.sqrt (w0 g u) ≠ 0 := (Real.sqrt_pos.mpr (hW0 u)).ne'
      have hgu : ‖g u‖ ≠ 0 := norm_ne_zero_iff.mpr (hg_ne u)
      have hmul : (8 * π ^ 3 * R ^ 2 / w0 g u ^ 2 * ‖g u‖ ^ 2 / Real.sqrt (w0 g u)) *
          (Real.sqrt (w0 g u) * ‖g u‖) =
          (C * (Real.sqrt (w0 g u) / ‖g u‖)) * (Real.sqrt (w0 g u) * ‖g u‖) := by rw [h1]
      have hl : (8 * π ^ 3 * R ^ 2 / w0 g u ^ 2 * ‖g u‖ ^ 2 / Real.sqrt (w0 g u)) *
          (Real.sqrt (w0 g u) * ‖g u‖) = 8 * π ^ 3 * R ^ 2 * ‖g u‖ ^ 3 / w0 g u ^ 2 := by
        field_simp [hsqw, hw]
      have hr : (C * (Real.sqrt (w0 g u) / ‖g u‖)) * (Real.sqrt (w0 g u) * ‖g u‖) = C * w0 g u := by
        have h2 : Real.sqrt (w0 g u) * Real.sqrt (w0 g u) = w0 g u := Real.mul_self_sqrt (hW0 u).le
        field_simp [hgu]; linarith
      rw [hl, hr] at hmul
      have h8 : 8 * π ^ 3 * R ^ 2 ≠ 0 := by positivity
      field_simp [hw, h8] at hmul ⊢
      linarith
    have hrat : ‖g u‖ / w0 g u = lam := by
      have hnn : 0 ≤ ‖g u‖ / w0 g u := div_nonneg (norm_nonneg _) (hW0 u).le
      have hpow : (‖g u‖ / w0 g u) ^ 3 = lam ^ 3 := by
        rw [hcube]; dsimp only [lam]
        conv_rhs => rw [← Real.rpow_natCast, ← Real.rpow_mul (div_pos hC_pos (by positivity)).le]
        norm_num
      have hlt_imp : ∀ a b : ℝ, 0 ≤ a → 0 ≤ b → a ^ 3 = b ^ 3 → a = b := fun a b ha hb hab => by
        have hdiff : (a - b) * (a ^ 2 + a * b + b ^ 2) = 0 := by linarith
        rcases mul_eq_zero.mp hdiff with h0 | h0
        · linarith
        · nlinarith [sq_nonneg a, sq_nonneg b, mul_nonneg ha hb]
      exact hlt_imp _ _ hnn hlam_pos.le hpow
    have hgu_eq : ‖g u‖ = lam * w0 g u := (div_eq_iff (hW0 u).ne').mp hrat
    rw [hgu_eq, mul_pow]
  have hc0_zero : c0 = 0 := by
    by_contra hc0_ne
    have hmu_eq : ∀ u ∈ Icc (0:ℝ) 1,
        let e : ℂ := (c1 / R) * Complex.exp (2 * ↑π * Complex.I * (u : ℂ))
        let x : ℝ := (starRingEnd ℂ c0 * e).re
        ‖c0‖ ^ 2 + 2 * R * x + R ^ 2 = (lam ^ 2 * (2 * π * R) ^ 2) * (x + R) ^ 2 := by
      intro u hu e x
      have he_norm : ‖e‖ = 1 := by
        dsimp only [e]
        rw [norm_mul, norm_div, Complex.norm_real, Real.norm_of_nonneg hR_pos.le,
          div_self hR_pos.ne', one_mul,
          show (2 : ℂ) * ↑π * Complex.I * ↑u = ↑(2 * π * u) * Complex.I by push_cast; ring,
          Complex.norm_exp_ofReal_mul_I]
      have hz_form : z u = c0 + (R : ℂ) * e := by
        rw [hz_eq u]; dsimp only [e]
        have hRne : (R : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr hR_pos.ne'
        field_simp [hRne]
      have hgn_sq : ‖g u‖ ^ 2 = ‖c0‖ ^ 2 + 2 * R * x + R ^ 2 := by
        have h1 : ‖g u‖ ^ 2 = ‖z u‖ ^ 2 := by
          rw [Complex.sq_norm, Complex.normSq_apply, norm_sq_plane]; simp [z]; ring
        rw [h1, hz_form, Complex.sq_norm, Complex.normSq_add]
        have h2 : Complex.normSq ((R : ℂ) * e) = R ^ 2 := by
          rw [Complex.normSq_mul, Complex.normSq_ofReal, Complex.normSq_eq_norm_sq, he_norm]; ring
        have h3 : (c0 * starRingEnd ℂ ((R : ℂ) * e)).re = R * x := by
          simp only [map_mul, Complex.conj_ofReal]
          have hconj_re : ∀ a b : ℂ, (a * starRingEnd ℂ b).re = (starRingEnd ℂ a * b).re := fun a b => by
            rw [← Complex.conj_re (a * starRingEnd ℂ b)]; simp [mul_comm]
          rw [show c0 * ((R : ℂ) * (starRingEnd ℂ) e) = (R : ℂ) * (c0 * (starRingEnd ℂ) e) by ring,
            Complex.re_ofReal_mul, hconj_re c0 e]
        rw [h2, Complex.normSq_eq_norm_sq, h3]; ring
      have hw0_eq : w0 g u = 2 * π * R * (x + R) := by
        have h1 : w0 g u = (starRingEnd ℂ (z u) * (⟨deriv g u 0, deriv g u 1⟩ : ℂ)).im := by
          simp [w0, omega0, z]; ring
        rw [h1, hz_form, hg'_z u]
        have hdz_form : 2 * ↑π * Complex.I * c1 * Complex.exp (2 * ↑π * Complex.I * ↑u) =
            ((2 * π * R : ℝ) : ℂ) * Complex.I * e := by
          dsimp only [e]
          have hRne : (R : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr hR_pos.ne'
          push_cast; field_simp [hRne]
        rw [hdz_form]
        have he_sq : starRingEnd ℂ e * e = 1 := by
          rw [mul_comm, Complex.mul_conj, Complex.normSq_eq_norm_sq, he_norm]; simp
        have hcalc : starRingEnd ℂ (c0 + ↑R * e) * (↑(2 * π * R) * Complex.I * e) =
            ↑(2 * π * R) * (starRingEnd ℂ c0 * e + ↑R) * Complex.I := by
          simp only [map_add, map_mul, Complex.conj_ofReal]
          calc ((starRingEnd ℂ) c0 + ↑R * (starRingEnd ℂ) e) * (↑(2 * π * R) * Complex.I * e)
              = ↑(2 * π * R) * ((starRingEnd ℂ) c0 * e + ↑R * ((starRingEnd ℂ) e * e)) * Complex.I := by ring
            _ = ↑(2 * π * R) * ((starRingEnd ℂ) c0 * e + ↑R) * Complex.I := by rw [he_sq, mul_one]
        rw [hcalc, Complex.mul_I_im, Complex.re_ofReal_mul]
        simp [x]
      have hp := hnorm_prop u hu
      rw [hgn_sq, hw0_eq] at hp
      linarith [show lam ^ 2 * (2 * π * R * (x + R)) ^ 2 = lam ^ 2 * (2 * π * R) ^ 2 * (x + R) ^ 2 by ring]
    have hsurj_e : ∀ w : ℂ, ‖w‖ = 1 → ∃ u ∈ Icc (0:ℝ) 1, (c1 / R) * Complex.exp (2 * ↑π * Complex.I * (u : ℂ)) = w := by
      intro w hw
      have hc1_unit : ‖c1 / R‖ = 1 := by
        rw [norm_div, Complex.norm_real, Real.norm_of_nonneg hR_pos.le, div_self hR_pos.ne']
      set q := w * (c1 / R)⁻¹
      have hq_norm : ‖q‖ = 1 := by
        dsimp only [q]; rw [norm_mul, norm_inv, hw, hc1_unit]; norm_num
      set θ := Complex.arg q
      have hq_exp : Complex.exp (↑θ * Complex.I) = q := by
        have h := Complex.norm_mul_exp_arg_mul_I q
        rwa [hq_norm, Complex.ofReal_one, one_mul] at h
      set u0 := θ / (2 * π)
      set u := u0 - ↑⌊u0⌋
      have hu_mem : u ∈ Icc (0:ℝ) 1 := ⟨Int.fract_nonneg u0, (Int.fract_lt_one u0).le⟩
      refine ⟨u, hu_mem, ?_⟩
      have hexp_u : Complex.exp (2 * ↑π * Complex.I * (u : ℂ)) = q := by
        have h1 : 2 * ↑π * Complex.I * (u : ℂ) = ↑θ * Complex.I + ((-⌊u0⌋ : ℤ) : ℂ) * (2 * ↑π * Complex.I) := by
          dsimp only [u, u0]; push_cast
          have hpi : (π : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr Real.pi_pos.ne'
          field_simp [hpi]; ring
        rw [h1, Complex.exp_add, Complex.exp_int_mul_two_pi_mul_I, mul_one, hq_exp]
      rw [hexp_u]
      have hc1_ne : c1 / (R : ℂ) ≠ 0 := by intro h0; rw [h0, norm_zero] at hc1_unit; norm_num at hc1_unit
      dsimp only [q]; rw [mul_comm, inv_mul_cancel_right₀ hc1_ne]
    have hc0_pos : 0 < ‖c0‖ := norm_pos_iff.mpr hc0_ne
    obtain ⟨u1, hu1_mem, hu1_eq⟩ := hsurj_e (c0 / ‖c0‖) (by
      rw [norm_div, Complex.norm_real, Real.norm_of_nonneg hc0_pos.le, div_self hc0_pos.ne'])
    have hx1 : (starRingEnd ℂ c0 * ((c1 / R) * Complex.exp (2 * ↑π * Complex.I * (u1 : ℂ)))).re = ‖c0‖ := by
      rw [hu1_eq, mul_div_assoc', mul_comm (starRingEnd ℂ c0) c0, Complex.mul_conj, Complex.normSq_eq_norm_sq]
      rw [← Complex.ofReal_div, Complex.ofReal_re]
      field_simp [hc0_pos.ne']
    have heq1 := hmu_eq u1 hu1_mem
    dsimp only at heq1; rw [hx1] at heq1
    have hmu_one : lam ^ 2 * (2 * π * R) ^ 2 = 1 := by
      have hpos_sq : 0 < (‖c0‖ + R) ^ 2 := sq_pos_of_pos (by linarith)
      have hfac : (1 - lam ^ 2 * (2 * π * R) ^ 2) * (‖c0‖ + R) ^ 2 = 0 := by linarith
      have := (mul_eq_zero.mp hfac).resolve_right hpos_sq.ne'
      linarith
    obtain ⟨u2, hu2_mem, hu2_eq⟩ := hsurj_e (Complex.I * (c0 / ‖c0‖)) (by
      rw [norm_mul, Complex.norm_I, one_mul, norm_div, Complex.norm_real, Real.norm_of_nonneg hc0_pos.le,
        div_self hc0_pos.ne'])
    have hx2 : (starRingEnd ℂ c0 * ((c1 / R) * Complex.exp (2 * ↑π * Complex.I * (u2 : ℂ)))).re = 0 := by
      rw [hu2_eq]
      have h1 : starRingEnd ℂ c0 * (Complex.I * (c0 / ↑‖c0‖)) = ((‖c0‖ : ℝ) : ℂ) * Complex.I := by
        have hcc : starRingEnd ℂ c0 * c0 = ((‖c0‖ ^ 2 : ℝ) : ℂ) := by
          rw [mul_comm, Complex.mul_conj, Complex.normSq_eq_norm_sq]
        have hne : (‖c0‖ : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr hc0_pos.ne'
        calc starRingEnd ℂ c0 * (Complex.I * (c0 / ↑‖c0‖))
            = (starRingEnd ℂ c0 * c0) / ↑‖c0‖ * Complex.I := by ring
          _ = ↑(‖c0‖ ^ 2) / ↑‖c0‖ * Complex.I := by rw [hcc]
          _ = ↑‖c0‖ * Complex.I := by push_cast; field_simp [hne]
      rw [h1, Complex.mul_I_re, Complex.ofReal_im]; norm_num
    have heq2 := hmu_eq u2 hu2_mem
    dsimp only at heq2; rw [hx2, hmu_one] at heq2
    nlinarith [sq_pos_of_pos hc0_pos]
  refine ⟨R, hR_pos, fun s => ?_⟩
  have hsq : ‖g s‖ ^ 2 = R ^ 2 := by
    have h1 : ‖g s‖ ^ 2 = ‖z s‖ ^ 2 := by rw [Complex.sq_norm, Complex.normSq_apply, norm_sq_plane]; simp [z]; ring
    rw [h1, hz_eq s, hc0_zero, zero_add, norm_mul,
      show (2 : ℂ) * ↑π * Complex.I * ↑s = ↑(2 * π * s) * Complex.I by push_cast; ring,
      Complex.norm_exp_ofReal_mul_I, mul_one]
  nlinarith [norm_nonneg (g s), hR_pos]

/-- **Geometric Rigidity from Bialy–Hopf Integral Nonpositivity**:
If a 1-periodic `C²` strictly convex constant-speed curve `g` in Petty minimal-perimeter position
satisfies `∫_0^1 ∫_s^{s+1} (L11 + L22 + 2 L12) * L12 dt ds ≤ 0`, then `g` is a circle centered at
the origin: `∃ R > 0, ∀ s, ‖g s‖ = R`! -/
theorem geo_rigidity_of_bialy_nonpos {g : ℝ → Plane} {L : ℝ} (hL : 0 < L)
    (hPer : Function.Periodic g 1) (hC2 : ContDiff ℝ 2 g)
    (hSpeed : ∀ s, ‖deriv g s‖ = L)
    (hW0 : ∀ s, 0 < w0 g s) (hK0 : ∀ s, 0 ≤ k0 g s)
    (hStrict : ∀ s t, s < t → t < s + 1 → inner ℝ (pvec g s) (g t) < 1)
    (hPetty : ∀ y : Plane, ∫ s in (0:ℝ)..1, omega0 y (deriv g s) ^ 2 = (L ^ 2 / 2) * ‖y‖ ^ 2)
    {N σ : Plane → ℝ} (hNσ : ∀ v, v ≠ 0 → 0 < N v ∧ v = N v • g (σ v))
    (hBialy : ∫ s in (0:ℝ)..1, (∫ t in s..(s + 1),
      (L11 g N σ s t + L22 g N σ s t + 2 * L12 g N σ s t) * L12 g N σ s t) ≤ 0) :
    ∃ R : ℝ, 0 < R ∧ ∀ s, ‖g s‖ = R := by
  obtain ⟨D⟩ := exists_chordData hL hPer hC2 hSpeed hW0 hK0 hStrict
  have hg1 : ContDiff ℝ 1 (deriv g) := contDiff_deriv_of_contDiff_two hC2
  have hg''_cont : Continuous (deriv (deriv g)) := continuous_deriv_of_contDiff_one hg1
  have hg_ne : ∀ s, g s ≠ 0 := fun s h0 => by have := hW0 s; rw [w0, h0, omega0] at this; simp at this
  have hw_cont : Continuous (w0 g) := by
    have h0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp hC2.continuous
    have h1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp hC2.continuous
    have hd0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp hg1.continuous
    have hd1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp hg1.continuous
    exact (h0.mul hd1).sub (h1.mul hd0)
  have hk_cont : Continuous (k0 g) := by
    have h0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp hg1.continuous
    have h1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp hg1.continuous
    have hd0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp hg''_cont
    have hd1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp hg''_cont
    exact (h0.mul hd1).sub (h1.mul hd0)
  have hp_C1 : ContDiff ℝ 1 (pvec g) := by
    rw [contDiff_one_iff_deriv]
    refine ⟨fun x => (hasDerivAt_pvec hC2 hW0 x).differentiableAt, ?_⟩
    have heq : deriv (pvec g) = fun x => (k0 g x / w0 g x ^ 2) • Jrot (g x) :=
      funext fun x => (hasDerivAt_pvec hC2 hW0 x).deriv
    rw [heq]
    have hJ_cont : Continuous (fun x => Jrot (g x)) := by
      let JCLM : Plane →L[ℝ] Plane :=
        LinearMap.toContinuousLinearMap ⟨⟨Jrot, Jrot_add⟩, fun c x => by simp [Jrot_smul]⟩
      exact JCLM.continuous.comp hC2.continuous
    exact (hk_cont.div (hw_cont.pow 2) (fun x => pow_ne_zero 2 (hW0 x).ne')).smul hJ_cont
  have hp_per : Function.Periodic (pvec g) 1 := fun x => by
    simp only [pvec, w0, hPer x, periodic_deriv hPer x]
  -- Define Part A and Part B integrands using D.u_lift and D.N_chord
  let L12u : ℝ → ℝ → ℝ := fun s t =>
    -(cCoeff g (D.u_lift s t) / D.N_chord s t) *
      omega0 (g (D.u_lift s t)) (deriv g s) * omega0 (g (D.u_lift s t)) (deriv g t)
  let Aint : ℝ → ℝ → ℝ := fun s t =>
    (cCoeff g (D.u_lift s t) ^ 2 / D.N_chord s t ^ 2) *
      (-omega0 (g (D.u_lift s t)) (deriv g s)) * omega0 (g (D.u_lift s t)) (deriv g t) *
      (omega0 (g (D.u_lift s t)) (deriv g t) - omega0 (g (D.u_lift s t)) (deriv g s)) ^ 2
  let Bint : ℝ → ℝ → ℝ := fun s t =>
    (inner ℝ (pvec g (D.u_lift s t)) (deriv (deriv g) t) -
      inner ℝ (pvec g (D.u_lift s t)) (deriv (deriv g) s)) * L12u s t
  -- Pointwise equality on StripSet between (L11 + L22 + 2 L12) * L12 and Aint + Bint
  have hpt_eq : ∀ s t, s < t → t < s + 1 →
      (L11 g N σ s t + L22 g N σ s t + 2 * L12 g N σ s t) * L12 g N σ s t =
        Aint s t + Bint s t := by
    intro s t hst hts1
    have hpos := omega0_deriv_chord_pos hW0 hStrict hst hts1
    obtain ⟨_, _, hg_eq, _, hp_eq, hc_eq, hN_eq⟩ := D.u_lift_compat hL hPer hW0 hNσ hpos
    dsimp only [L11, L22, L12, Aint, Bint, L12u]
    rw [hg_eq, hp_eq, hc_eq, hN_eq]
    ring
  -- Split the Bialy integral into Part A + Part B
  have hPartA_ge := partA_ge D hL hPer hC2 hSpeed hW0 hK0 hStrict hPetty
  have hPartB_eq := partB_eq D hL hPer hC2 hSpeed hW0 hK0 hStrict
  -- Both inner integrals and outer integrals are integrable, so ∫(Aint + Bint) = PartA + PartB!
  have hsplit_AB : ∫ s in (0:ℝ)..1, (∫ t in s..(s + 1),
      (L11 g N σ s t + L22 g N σ s t + 2 * L12 g N σ s t) * L12 g N σ s t) =
      (∫ s in (0:ℝ)..1, (∫ t in s..(s + 1), Aint s t)) +
      (∫ s in (0:ℝ)..1, (∫ t in s..(s + 1), Bint s t)) := by
    -- Rewrite using Ioo congruence on each inner integral!
    have hinner_eq : ∀ s : ℝ, ∫ t in s..(s + 1),
        (L11 g N σ s t + L22 g N σ s t + 2 * L12 g N σ s t) * L12 g N σ s t =
        ∫ t in s..(s + 1), (Aint s t + Bint s t) := fun s => by
      rw [intervalIntegral.integral_of_le (by linarith), intervalIntegral.integral_of_le (by linarith),
        integral_Ioc_eq_integral_Ioo, integral_Ioc_eq_integral_Ioo]
      exact setIntegral_congr_fun measurableSet_Ioo fun t ht => hpt_eq s t ht.1 ht.2
    simp_rw [hinner_eq]
    -- Boundedness & continuity of Aint and Bint on StripSet (reusing strip_chord_signs_and_bounds)
    have ⟨hpos_s, _, Cbd, hCbd_pos, hbd⟩ := strip_chord_signs_and_bounds hL hPer hC2 hSpeed hW0 hStrict
    have hu_c : ContinuousOn (fun p : ℝ × ℝ => D.u_lift p.1 p.2) StripSet := fun p hp =>
      (D.differentiableAt_u_lift hC2 (hpos_s p.1 p.2 hp.1 hp.2)).continuousAt.continuousWithinAt
    have hN_c : ContinuousOn (fun p : ℝ × ℝ => D.N_chord p.1 p.2) StripSet := by
      refine (((hC2.continuous.comp continuous_snd).sub (hC2.continuous.comp continuous_fst)).norm.continuousOn).div
        (hC2.continuous.norm.comp_continuousOn hu_c) fun p _ => norm_ne_zero_iff.mpr (hg_ne _)
    have hc_c : Continuous (cCoeff g) := hk_cont.div (hw_cont.pow 3) (fun x => pow_ne_zero 3 (hW0 x).ne')
    have hgu_c : ContinuousOn (fun p : ℝ × ℝ => g (D.u_lift p.1 p.2)) StripSet :=
      hC2.continuous.comp_continuousOn hu_c
    have hω : ∀ {u v : ℝ × ℝ → Plane}, ContinuousOn u StripSet → ContinuousOn v StripSet →
        ContinuousOn (fun p => omega0 (u p) (v p)) StripSet := fun hu hv => by
      have h0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp_continuousOn hu
      have h1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp_continuousOn hu
      have k0 := (EuclideanSpace.proj (0 : Fin 2)).continuous.comp_continuousOn hv
      have k1 := (EuclideanSpace.proj (1 : Fin 2)).continuous.comp_continuousOn hv
      exact (h0.mul k1).sub (h1.mul k0)
    have hωs_c := hω hgu_c (hg1.continuous.comp continuous_fst).continuousOn
    have hωt_c := hω hgu_c (hg1.continuous.comp continuous_snd).continuousOn
    have hA_c : ContinuousOn (fun p : ℝ × ℝ => Aint p.1 p.2) StripSet :=
      (((((hc_c.comp_continuousOn hu_c).pow 2).div (hN_c.pow 2)
        fun p hp => pow_ne_zero 2 (D.chord_eq_N_smul_g_u_lift hL hW0 (hpos_s p.1 p.2 hp.1 hp.2)).1.ne').mul
        hωs_c.neg).mul hωt_c).mul ((hωt_c.sub hωs_c).pow 2)
    have hL12_c : ContinuousOn (fun p : ℝ × ℝ => L12u p.1 p.2) StripSet :=
      ((((hc_c.comp_continuousOn hu_c).div hN_c
        fun p hp => (D.chord_eq_N_smul_g_u_lift hL hW0 (hpos_s p.1 p.2 hp.1 hp.2)).1.ne').neg).mul hωs_c).mul hωt_c
    have hB_c : ContinuousOn (fun p : ℝ × ℝ => Bint p.1 p.2) StripSet :=
      (((hp_C1.continuous.comp_continuousOn hu_c).inner (hg''_cont.comp continuous_snd).continuousOn).sub
        ((hp_C1.continuous.comp_continuousOn hu_c).inner (hg''_cont.comp continuous_fst).continuousOn)).mul hL12_c
    have hper_bdd : ∀ {φ : ℝ → ℝ}, Continuous φ → Function.Periodic φ 1 → ∃ M : ℝ, 0 < M ∧ ∀ x, |φ x| ≤ M := by
      intro φ hφc hφp
      obtain ⟨xm, _, hxm⟩ := isCompact_Icc.exists_isMaxOn (nonempty_Icc.mpr (by norm_num : (0:ℝ) ≤ 1))
        hφc.abs.continuousOn
      refine ⟨max |φ xm| 1, lt_of_lt_of_le one_pos (le_max_right _ _), fun x => ?_⟩
      have hfrac : x - ↑⌊x⌋ ∈ Icc (0:ℝ) 1 := ⟨Int.fract_nonneg x, (Int.fract_lt_one x).le⟩
      have heq : φ (x - ↑⌊x⌋) = φ x := by simpa [sub_eq_add_neg] using periodic_add_int hφp (-⌊x⌋) x
      rw [← heq]; exact (hxm hfrac).trans (le_max_left _ _)
    have hc_per : Function.Periodic (cCoeff g) 1 := fun x => by
      simp only [cCoeff, k0, w0, hPer x, periodic_deriv hPer x, periodic_deriv (periodic_deriv hPer) x]
    obtain ⟨Mc, hMc, hMc_le⟩ := hper_bdd hc_c hc_per
    obtain ⟨Mg, hMg, hMg_le⟩ := hper_bdd hC2.continuous.norm (fun x => by simp [hPer x])
    obtain ⟨Mp, hMp, hMp_le⟩ := hper_bdd hp_C1.continuous.norm (fun x => by simp [hp_per x])
    obtain ⟨Mg2, hMg2, hMg2_le⟩ := hper_bdd hg''_cont.norm (fun x => by simp [periodic_deriv (periodic_deriv hPer) x])
    have hω_div_bd : ∀ s t, s < t → t < s + 1 →
        |omega0 (g (D.u_lift s t)) (deriv g s)| / D.N_chord s t ≤ Mg ^ 2 * Cbd ∧
        |omega0 (g (D.u_lift s t)) (deriv g t)| / D.N_chord s t ≤ Mg ^ 2 * Cbd ∧
        |omega0 (g (D.u_lift s t)) (deriv g s)| ≤ Mg * L ∧
        |omega0 (g (D.u_lift s t)) (deriv g t)| ≤ Mg * L := by
      intro s t hst hts1
      have ⟨hNc_pos, hNc_eq⟩ := D.chord_eq_N_smul_g_u_lift hL hW0 (hpos_s s t hst hts1)
      have hgn : ‖g (D.u_lift s t)‖ ≤ Mg := by simpa [abs_of_nonneg (norm_nonneg _)] using hMg_le (D.u_lift s t)
      have hdiv : ∀ r, |omega0 (g t - g s) (deriv g r)| / ‖g t - g s‖ ^ 2 ≤ Cbd →
          |omega0 (g (D.u_lift s t)) (deriv g r)| / D.N_chord s t ≤ Mg ^ 2 * Cbd := fun r hr => by
        have h1 : omega0 (g (D.u_lift s t)) (deriv g r) = omega0 (g t - g s) (deriv g r) / D.N_chord s t := by
          rw [hNc_eq, omega0_smul_left]; field_simp [hNc_pos.ne']
        rw [h1, abs_div, abs_of_pos hNc_pos, div_div, ← sq]
        have hNsq : D.N_chord s t ^ 2 = ‖g t - g s‖ ^ 2 / ‖g (D.u_lift s t)‖ ^ 2 := by
          dsimp only [ChordData.N_chord]; rw [div_pow]
        rw [hNsq, div_div_eq_mul_div, mul_comm, mul_div_assoc]
        exact mul_le_mul (pow_le_pow_left₀ (norm_nonneg _) hgn 2) hr (by positivity) (by positivity)
      have hle : ∀ r, |omega0 (g (D.u_lift s t)) (deriv g r)| ≤ Mg * L := fun r => by
        rw [← inner_Jrot]
        have h := abs_real_inner_le_norm (Jrot (g (D.u_lift s t))) (deriv g r)
        rw [norm_Jrot, hSpeed r] at h
        exact h.trans (mul_le_mul_of_nonneg_right hgn hL.le)
      exact ⟨hdiv s (hbd s t hst hts1).1, hdiv t (hbd s t hst hts1).2, hle s, hle t⟩
    obtain ⟨M_AB, hM_AB_pos, hA_bd, hB_bd⟩ :
        ∃ M : ℝ, 0 < M ∧ (∀ p ∈ StripSet, |Aint p.1 p.2| ≤ M) ∧ (∀ p ∈ StripSet, |Bint p.1 p.2| ≤ M) := by
      refine ⟨max (Mc ^ 2 * (Mg ^ 2 * Cbd) ^ 2 * (2 * Mg * L) ^ 2)
                  ((2 * Mp * Mg2) * (Mc * (Mg ^ 2 * Cbd) * (Mg * L))) + 1, by positivity, ?_, ?_⟩
      · intro ⟨s, t⟩ hp
        have ⟨hds, hdt, hls, hlt⟩ := hω_div_bd s t hp.1 hp.2
        have ⟨hNc_pos, _⟩ := D.chord_eq_N_smul_g_u_lift hL hW0 (hpos_s s t hp.1 hp.2)
        have hrew : |Aint s t| = |cCoeff g (D.u_lift s t)| ^ 2 *
            (|omega0 (g (D.u_lift s t)) (deriv g s)| / D.N_chord s t) *
            (|omega0 (g (D.u_lift s t)) (deriv g t)| / D.N_chord s t) *
            |omega0 (g (D.u_lift s t)) (deriv g t) - omega0 (g (D.u_lift s t)) (deriv g s)| ^ 2 := by
          dsimp only [Aint]
          rw [abs_mul, abs_mul, abs_mul, abs_neg, abs_div, abs_pow, abs_pow, abs_pow, abs_of_pos hNc_pos]
          field_simp [hNc_pos.ne']
        rw [hrew]
        have h1 : |cCoeff g (D.u_lift s t)| ^ 2 ≤ Mc ^ 2 := pow_le_pow_left₀ (abs_nonneg _) (hMc_le _) 2
        have h2 : |omega0 (g (D.u_lift s t)) (deriv g t) - omega0 (g (D.u_lift s t)) (deriv g s)| ^ 2 ≤
            (2 * Mg * L) ^ 2 :=
          pow_le_pow_left₀ (abs_nonneg _) ((abs_sub _ _).trans (by linarith)) 2
        have h3 := mul_le_mul (mul_le_mul (mul_le_mul h1 hds (by positivity) (by positivity)) hdt (by positivity) (by positivity))
          h2 (sq_nonneg _) (by positivity)
        have h4 : Mc ^ 2 * (Mg ^ 2 * Cbd) * (Mg ^ 2 * Cbd) * (2 * Mg * L) ^ 2 =
            Mc ^ 2 * (Mg ^ 2 * Cbd) ^ 2 * (2 * Mg * L) ^ 2 := by ring
        linarith [le_max_left (Mc ^ 2 * (Mg ^ 2 * Cbd) ^ 2 * (2 * Mg * L) ^ 2)
          ((2 * Mp * Mg2) * (Mc * (Mg ^ 2 * Cbd) * (Mg * L)))]
      · intro ⟨s, t⟩ hp
        have ⟨hds, _, _, hlt⟩ := hω_div_bd s t hp.1 hp.2
        have ⟨hNc_pos, _⟩ := D.chord_eq_N_smul_g_u_lift hL hW0 (hpos_s s t hp.1 hp.2)
        have hL12_le : |L12u s t| ≤ Mc * (Mg ^ 2 * Cbd) * (Mg * L) := by
          have hrew : |L12u s t| = |cCoeff g (D.u_lift s t)| *
              (|omega0 (g (D.u_lift s t)) (deriv g s)| / D.N_chord s t) *
              |omega0 (g (D.u_lift s t)) (deriv g t)| := by
            dsimp only [L12u]
            rw [abs_mul, abs_mul, abs_neg, abs_div, abs_of_pos hNc_pos]; ring
          rw [hrew]
          exact mul_le_mul (mul_le_mul (hMc_le _) hds (by positivity) hMc.le) hlt (abs_nonneg _) (by positivity)
        have hlin : |inner ℝ (pvec g (D.u_lift s t)) (deriv (deriv g) t) -
            inner ℝ (pvec g (D.u_lift s t)) (deriv (deriv g) s)| ≤ 2 * Mp * Mg2 := by
          have h1 : ∀ r, |inner ℝ (pvec g (D.u_lift s t)) (deriv (deriv g) r)| ≤ Mp * Mg2 := fun r =>
            (abs_real_inner_le_norm _ _).trans (mul_le_mul
              (by simpa [abs_of_nonneg (norm_nonneg _)] using hMp_le _)
              (by simpa [abs_of_nonneg (norm_nonneg _)] using hMg2_le r) (norm_nonneg _) hMp.le)
          exact (abs_sub _ _).trans (by linarith [h1 t, h1 s])
        dsimp only [Bint]; rw [abs_mul]
        have hprod := mul_le_mul hlin hL12_le (abs_nonneg _) (by positivity)
        linarith [le_max_right (Mc ^ 2 * (Mg ^ 2 * Cbd) ^ 2 * (2 * Mg * L) ^ 2)
          ((2 * Mp * Mg2) * (Mc * (Mg ^ 2 * Cbd) * (Mg * L)))]
    have hinner_add : ∀ s : ℝ, ∫ t in s..(s + 1), (Aint s t + Bint s t) =
        (∫ t in s..(s + 1), Aint s t) + (∫ t in s..(s + 1), Bint s t) := fun s => by
      have hiA := (integral_Ioo_tendsto_shrink (by linarith : s < s + 1)
        (hA_c.comp (continuous_const.prodMk continuous_id).continuousOn fun t ht => ht)
        (fun t ht => hA_bd (s, t) ht)).1
      have hiB := (integral_Ioo_tendsto_shrink (by linarith : s < s + 1)
        (hB_c.comp (continuous_const.prodMk continuous_id).continuousOn fun t ht => ht)
        (fun t ht => hB_bd (s, t) ht)).1
      exact intervalIntegral.integral_add hiA hiB
    simp_rw [hinner_add]
    -- Outer integrability of s ↦ ∫_s^{s+1} F (s, t) for bounded continuous F on StripSet
    have houter_int : ∀ {F : ℝ × ℝ → ℝ}, ContinuousOn F StripSet → (∀ p ∈ StripSet, |F p| ≤ M_AB) →
        IntervalIntegrable (fun s => ∫ t in s..(s + 1), F (s, t)) volume 0 1 := by
      intro F hFc hFb
      let F0 : ℝ × ℝ → ℝ := StripSet.indicator F
      have hF0_meas : AEStronglyMeasurable F0 volume :=
        (aestronglyMeasurable_indicator_iff isOpen_stripSet.measurableSet).mpr
          (hFc.aestronglyMeasurable isOpen_stripSet.measurableSet)
      have hint_2d : Integrable F0 ((volume.restrict (Ioc (0:ℝ) 1)).prod (volume.restrict (Ioc (0:ℝ) 2))) := by
        rw [Measure.prod_restrict, ← Measure.volume_eq_prod]
        have hfin : (volume : Measure (ℝ × ℝ)) (Ioc (0:ℝ) 1 ×ˢ Ioc (0:ℝ) 2) ≠ ⊤ := by
          rw [Measure.volume_eq_prod, Measure.prod_prod]
          exact ENNReal.mul_ne_top measure_Ioc_lt_top.ne measure_Ioc_lt_top.ne
        refine Integrable.mono' (integrableOn_const (C := M_AB) (hs := hfin))
          hF0_meas.restrict (Eventually.of_forall fun p => ?_)
        by_cases hp : p ∈ StripSet
        · simp only [F0, indicator_of_mem hp, Real.norm_eq_abs]; exact hFb p hp
        · simp only [F0, indicator_of_notMem hp, norm_zero]; exact hM_AB_pos.le
      refine (intervalIntegrable_iff_integrableOn_Ioc_of_le (by norm_num)).mpr ?_
      refine hint_2d.integral_prod_left.congr ?_
      filter_upwards [ae_restrict_mem measurableSet_Ioc] with s hs
      rw [intervalIntegral.integral_of_le (by linarith : s ≤ s + 1)]
      have hsub : Ioo s (s + 1) ⊆ Ioc (0:ℝ) 2 := fun t ht => ⟨by linarith [hs.1, ht.1], by linarith [hs.2, ht.2]⟩
      have heq : ∀ t ∈ Ioc (0:ℝ) 2, F0 (s, t) = (Ioo s (s + 1)).indicator (fun y => F (s, y)) t := fun t _ => by
        by_cases ht : t ∈ Ioo s (s + 1)
        · have hst : (s, t) ∈ StripSet := ht; simp [F0, hst, ht, indicator_of_mem]
        · have hst : (s, t) ∉ StripSet := ht; simp [F0, hst, ht, indicator_of_notMem]
      rw [setIntegral_congr_fun measurableSet_Ioc heq,
        setIntegral_indicator measurableSet_Ioo, inter_eq_right.mpr hsub, integral_Ioc_eq_integral_Ioo]
    exact intervalIntegral.integral_add (houter_int hA_c hA_bd) (houter_int hB_c hB_bd)
  -- Now chain the four inequalities!
  let AreaK := (1 / 2) * ∫ s in (0:ℝ)..1, w0 g s
  let AreaK' := (1 / 2) * ∫ u in (0:ℝ)..1, omega0 (pvec g u) (deriv (pvec g) u)
  let PerimK' := ∫ u in (0:ℝ)..1, ‖deriv (pvec g) u‖
  let JK := ∫ u in (0:ℝ)..1, (k0 g u ^ 2 / w0 g u ^ 5) * ‖g u‖ ^ 4
  have hAreaK_pos : 0 < AreaK := by
    have h : 0 < ∫ s in (0:ℝ)..1, w0 g s :=
      intervalIntegral.integral_pos (by norm_num) hw_cont.continuousOn (fun x _ => (hW0 x).le)
        ⟨0, left_mem_Icc.mpr (by norm_num), hW0 0⟩
    dsimp only [AreaK]; linarith
  have hAreaK'_pos : 0 < AreaK' := by
    obtain ⟨xm, _, hxm⟩ := isCompact_Icc.exists_isMaxOn (nonempty_Icc.mpr (by norm_num : (0:ℝ) ≤ 1))
      hw_cont.continuousOn
    have hMw_pos : 0 < w0 g xm := hW0 xm
    have hturn := turning_angle_integral_eq_two_pi hL hPer hC2 hSpeed hW0 hK0 hStrict
    have hk_int_pos : 0 < ∫ u in (0:ℝ)..1, k0 g u := by
      have hmul : ∫ u in (0:ℝ)..1, k0 g u = L ^ 2 * ∫ u in (0:ℝ)..1, k0 g u / L ^ 2 := by
        rw [← intervalIntegral.integral_const_mul]
        refine intervalIntegral.integral_congr fun u _ => by field_simp [hL.ne']
      rw [hmul, hturn]; positivity
    have hle : (1 / w0 g xm ^ 2) * ∫ u in (0:ℝ)..1, k0 g u ≤ ∫ u in (0:ℝ)..1, omega0 (pvec g u) (deriv (pvec g) u) := by
      rw [← intervalIntegral.integral_const_mul]
      apply intervalIntegral.integral_mono_on (by norm_num)
        ((continuous_const.mul hk_cont).intervalIntegrable 0 1)
        ((hk_cont.div (hw_cont.pow 2) fun x => pow_ne_zero 2 (hW0 x).ne').congr
          (fun x => (omega0_pvec_deriv hC2 hW0 x).symm) |>.intervalIntegrable 0 1)
      intro u hu
      rw [omega0_pvec_deriv hC2 hW0 u]
      have hw_le : w0 g u ^ 2 ≤ w0 g xm ^ 2 := pow_le_pow_left₀ (hW0 u).le (hxm hu) 2
      have h1 : 1 / w0 g xm ^ 2 ≤ 1 / w0 g u ^ 2 := one_div_le_one_div_of_le (sq_pos_of_pos (hW0 u)) hw_le
      calc 1 / w0 g xm ^ 2 * k0 g u ≤ 1 / w0 g u ^ 2 * k0 g u := mul_le_mul_of_nonneg_right h1 (hK0 u)
        _ = k0 g u / w0 g u ^ 2 := by ring
    have hpos_lhs : 0 < (1 / w0 g xm ^ 2) * ∫ u in (0:ℝ)..1, k0 g u := by positivity
    dsimp only [AreaK']; linarith
  -- Ineq 1: Polar Cauchy-Schwarz PerimK'^2 ≤ 2π * JK
  let f_cs : ℝ → ℝ := fun u => (k0 g u / w0 g u ^ 2) * ‖g u‖ ^ 2 / Real.sqrt (w0 g u)
  let h_cs : ℝ → ℝ := fun u => Real.sqrt (w0 g u) / ‖g u‖
  have hf_cs_cont : Continuous f_cs :=
    ((hk_cont.div (hw_cont.pow 2) fun x => pow_ne_zero 2 (hW0 x).ne').mul (hC2.continuous.norm.pow 2)).div
      (Real.continuous_sqrt.comp hw_cont) (fun x => (Real.sqrt_pos.mpr (hW0 x)).ne')
  have hh_cs_cont : Continuous h_cs :=
    (Real.continuous_sqrt.comp hw_cont).div hC2.continuous.norm (fun x => norm_ne_zero_iff.mpr (hg_ne x))
  have hcs_polar := intervalIntegral_mul_sq_le (by norm_num : (0:ℝ) ≤ 1) hf_cs_cont.continuousOn hh_cs_cont.continuousOn
  have hfh_eq : ∫ u in (0:ℝ)..1, f_cs u * h_cs u = PerimK' := by
    refine intervalIntegral.integral_congr fun u _ => ?_
    rw [norm_deriv_pvec hC2 hW0 hK0 u]
    dsimp only [f_cs, h_cs]
    have h1 : Real.sqrt (w0 g u) ≠ 0 := (Real.sqrt_pos.mpr (hW0 u)).ne'
    have h2 : ‖g u‖ ≠ 0 := norm_ne_zero_iff.mpr (hg_ne u)
    field_simp [h1, h2]
  have hf2_eq : ∫ u in (0:ℝ)..1, f_cs u ^ 2 = JK := by
    refine intervalIntegral.integral_congr fun u _ => ?_
    dsimp only [f_cs]
    rw [div_pow, mul_pow, div_pow, Real.sq_sqrt (hW0 u).le]
    have hw : w0 g u ≠ 0 := (hW0 u).ne'
    field_simp [hw]
  have hh2_eq : ∫ u in (0:ℝ)..1, h_cs u ^ 2 = 2 * π := by
    have h1 : ∫ u in (0:ℝ)..1, h_cs u ^ 2 = ∫ u in (0:ℝ)..1, w0 g u / ‖g u‖ ^ 2 := by
      refine intervalIntegral.integral_congr fun u _ => ?_
      dsimp only [h_cs]; rw [div_pow, Real.sq_sqrt (hW0 u).le]
    rw [h1]; exact polar_angle_integral_eq_two_pi hPer hC2 hW0 hStrict
  rw [hfh_eq, hf2_eq, hh2_eq] at hcs_polar
  -- Ineq 2: Isoperimetric for pvec g: 4π AreaK' ≤ PerimK'^2
  have hiso_p : 4 * π * AreaK' ≤ PerimK' ^ 2 := by
    have h := isoperimetric_general_C1 hp_per hp_C1
    dsimp only [AreaK', PerimK']; linarith
  -- Ineq 3: Isoperimetric for g: 4π AreaK ≤ L^2
  have hiso_g_full := isoperimetric_C1_curve_and_eq hPer (hC2.of_le (by norm_num))
  have hspeed_int : ∫ s in (0:ℝ)..1, ‖deriv g s‖ ^ 2 = L ^ 2 := by
    simp_rw [hSpeed]; simp
  have hiso_g : 4 * π * AreaK ≤ L ^ 2 := by
    have h := hiso_g_full.1; rw [hspeed_int] at h; dsimp only [AreaK, w0]; linarith
  -- Combine all four with hBialy: PartA + PartB ≤ 0 ⇒ ALL inequalities are EQUALITIES!
  have hAB_nonpos : (L ^ 4 / (4 * AreaK)) * JK ≤ 2 * π * L ^ 2 * AreaK' := by
    rw [hsplit_AB, hPartB_eq] at hBialy
    dsimp only [AreaK'] at hBialy ⊢
    linarith [hPartA_ge]
  have hchain1 : 2 * π * L ^ 2 * AreaK' ≤ (L ^ 4 / (4 * AreaK)) * (PerimK' ^ 2 / (2 * π)) := by
    have hstep1 : (L ^ 4 / (4 * AreaK)) * (4 * π * AreaK' / (2 * π)) ≤ (L ^ 4 / (4 * AreaK)) * (PerimK' ^ 2 / (2 * π)) :=
      mul_le_mul_of_nonneg_left (div_le_div_of_nonneg_right hiso_p (by positivity)) (by positivity)
    have hstep2 : 2 * π * L ^ 2 * AreaK' ≤ (L ^ 4 / (4 * AreaK)) * (4 * π * AreaK' / (2 * π)) := by
      have heq : (L ^ 4 / (4 * AreaK)) * (4 * π * AreaK' / (2 * π)) = (L ^ 2 / (4 * π * AreaK)) * (2 * π * L ^ 2 * AreaK') := by
        field_simp [Real.pi_pos.ne', hAreaK_pos.ne']; ring
      rw [heq]
      have hge1 : 1 ≤ L ^ 2 / (4 * π * AreaK) := (one_le_div (by positivity)).mpr hiso_g
      nlinarith [mul_pos (mul_pos Real.pi_pos (sq_pos_of_pos hL)) hAreaK'_pos]
    exact hstep2.trans hstep1
  have hchain2 : (L ^ 4 / (4 * AreaK)) * (PerimK' ^ 2 / (2 * π)) ≤ (L ^ 4 / (4 * AreaK)) * JK :=
    mul_le_mul_of_nonneg_left ((div_le_iff₀ (by positivity)).mpr (by linarith [hcs_polar])) (by positivity)
  -- Deduce BOTH equalities!
  have heq_iso_g : 4 * π * AreaK = L ^ 2 := by
    by_contra hne
    have hlt : 4 * π * AreaK < L ^ 2 := lt_of_le_of_ne hiso_g hne
    have hgt1 : 1 < L ^ 2 / (4 * π * AreaK) := (one_lt_div (by positivity)).mpr hlt
    have hstrict_step2 : 2 * π * L ^ 2 * AreaK' < (L ^ 4 / (4 * AreaK)) * (4 * π * AreaK' / (2 * π)) := by
      have heq : (L ^ 4 / (4 * AreaK)) * (4 * π * AreaK' / (2 * π)) = (L ^ 2 / (4 * π * AreaK)) * (2 * π * L ^ 2 * AreaK') := by
        field_simp [Real.pi_pos.ne', hAreaK_pos.ne']; ring
      rw [heq]; nlinarith [mul_pos (mul_pos Real.pi_pos (sq_pos_of_pos hL)) hAreaK'_pos]
    have hstep1 : (L ^ 4 / (4 * AreaK)) * (4 * π * AreaK' / (2 * π)) ≤ (L ^ 4 / (4 * AreaK)) * (PerimK' ^ 2 / (2 * π)) :=
      mul_le_mul_of_nonneg_left (div_le_div_of_nonneg_right hiso_p (by positivity)) (by positivity)
    linarith
  have heq_cs : PerimK' ^ 2 = JK * (2 * π) := by
    have h1 : (L ^ 4 / (4 * AreaK)) * (PerimK' ^ 2 / (2 * π)) = (L ^ 4 / (4 * AreaK)) * JK := by linarith
    have hpos_fac : (L ^ 4 / (4 * AreaK)) ≠ 0 := (div_pos (pow_pos hL 4) (by positivity)).ne'
    have h2 : PerimK' ^ 2 / (2 * π) = JK := mul_left_cancel₀ hpos_fac h1
    exact (div_eq_iff (by positivity)).mp h2
  -- From equality in isoperimetric_C1_curve_and_eq for g, g is a circle c₀ + c₁ exp(2π i s)!
  have hiso_g_eq : 2 * π * ∫ s in (0:ℝ)..1, omega0 (g s) (deriv g s) = ∫ s in (0:ℝ)..1, ‖deriv g s‖ ^ 2 := by
    rw [hspeed_int]; dsimp only [AreaK, w0] at heq_iso_g; linarith
  obtain ⟨c0, c1, hc_eq⟩ := hiso_g_full.2 hiso_g_eq
  obtain ⟨C, hC_eq⟩ := eq_const_mul_of_intervalIntegral_cs_eq (by norm_num : (0:ℝ) < 1) hf_cs_cont.continuousOn hh_cs_cont.continuousOn
    (by rw [hh2_eq]; positivity) (by rw [hfh_eq, hf2_eq, hh2_eq]; exact heq_cs)
  exact circle_center_zero_of_polar_cs_eq hL hC2 hSpeed hW0 c0 c1 hc_eq C hC_eq

end PC001597.GeoIneq

end GeoIneqSection

section ConvexGeomSection
open Set Filter MeasureTheory
open scoped Real Topology Matrix Pointwise

namespace PC001597.ConvexGeom

def mkPlane (x y : ℝ) : Plane := (WithLp.equiv 2 (Fin 2 → ℝ)).symm ![x, y]
def omega0 (u v : Plane) : ℝ := u 0 * v 1 - u 1 * v 0
def Jrot (u : Plane) : Plane := mkPlane (-u 1) (u 0)

noncomputable def w0 (g : ℝ → Plane) (s : ℝ) : ℝ := omega0 (g s) (deriv g s)
noncomputable def k0 (g : ℝ → Plane) (s : ℝ) : ℝ := omega0 (deriv g s) (deriv (deriv g) s)
noncomputable def pvec (g : ℝ → Plane) (s : ℝ) : Plane := (-1 / w0 g s) • Jrot (deriv g s)
noncomputable def cCoeff (g : ℝ → Plane) (s : ℝ) : ℝ := k0 g s / (w0 g s) ^ 3

def StripSet : Set (ℝ × ℝ) := {p : ℝ × ℝ | p.1 < p.2 ∧ p.2 < p.1 + 1}

/-! ### Part 0: Small Linear Algebra & Calculus Helpers -/

@[simp] lemma mkPlane_zero (x y : ℝ) : mkPlane x y 0 = x := rfl
@[simp] lemma mkPlane_one (x y : ℝ) : mkPlane x y 1 = y := rfl
@[simp] lemma Jrot_zero (u : Plane) : Jrot u 0 = -u 1 := rfl
@[simp] lemma Jrot_one (u : Plane) : Jrot u 1 = u 0 := rfl

lemma plane_ext {u v : Plane} (h0 : u 0 = v 0) (h1 : u 1 = v 1) : u = v := by
  ext i; fin_cases i <;> assumption

lemma inner_plane (u v : Plane) : inner ℝ u v = u 0 * v 0 + u 1 * v 1 := by
  simp [EuclideanSpace.inner_eq_star_dotProduct, dotProduct, Fin.sum_univ_two]; ring

lemma norm_sq_plane (u : Plane) : ‖u‖ ^ 2 = u 0 ^ 2 + u 1 ^ 2 := by
  rw [← real_inner_self_eq_norm_sq, inner_plane]; ring

lemma inner_Jrot (u v : Plane) : inner ℝ (Jrot u) v = omega0 u v := by
  rw [inner_plane, Jrot_zero, Jrot_one, omega0]; ring

lemma inner_pvec_self (g : ℝ → Plane) (s : ℝ) (hw : w0 g s ≠ 0) :
    inner ℝ (pvec g s) (g s) = 1 := by
  rw [w0, omega0] at hw
  rw [pvec, real_inner_smul_left, inner_Jrot, omega0, w0, omega0]
  field_simp [hw]; ring

lemma inner_pvec_deriv (g : ℝ → Plane) (s : ℝ) :
    inner ℝ (pvec g s) (deriv g s) = 0 := by
  rw [pvec, real_inner_smul_left, inner_Jrot, omega0]; ring

/-- Apply a 2×2 real matrix as a continuous linear map on `Plane`. -/
def applyMat (A : Matrix (Fin 2) (Fin 2) ℝ) (v : Plane) : Plane :=
  mkPlane (A 0 0 * v 0 + A 0 1 * v 1) (A 1 0 * v 0 + A 1 1 * v 1)

@[simp] lemma applyMat_zero (A : Matrix (Fin 2) (Fin 2) ℝ) (v : Plane) :
    applyMat A v 0 = A 0 0 * v 0 + A 0 1 * v 1 := rfl

@[simp] lemma applyMat_one (A : Matrix (Fin 2) (Fin 2) ℝ) (v : Plane) :
    applyMat A v 1 = A 1 0 * v 0 + A 1 1 * v 1 := rfl

noncomputable def applyMatCLM (A : Matrix (Fin 2) (Fin 2) ℝ) : Plane →L[ℝ] Plane :=
  LinearMap.toContinuousLinearMap
    { toFun := applyMat A
      map_add' := fun u v => plane_ext (by simp [applyMat]; ring) (by simp [applyMat]; ring)
      map_smul' := fun c v => plane_ext (by simp [applyMat]; ring) (by simp [applyMat]; ring) }

@[simp] lemma applyMatCLM_apply (A : Matrix (Fin 2) (Fin 2) ℝ) (v : Plane) :
    applyMatCLM A v = applyMat A v := rfl

lemma applyMat_mul (A B : Matrix (Fin 2) (Fin 2) ℝ) (v : Plane) :
    applyMat (A * B) v = applyMat A (applyMat B v) := by
  apply plane_ext <;> simp [applyMat, Matrix.mul_apply, Fin.sum_univ_two] <;> ring

lemma applyMat_one_mat (v : Plane) : applyMat (1 : Matrix (Fin 2) (Fin 2) ℝ) v = v := by
  apply plane_ext <;> simp [applyMat]

lemma applyMat_ofLp (A : Matrix (Fin 2) (Fin 2) ℝ) (v : Plane) :
    (applyMat A v).ofLp = A *ᵥ v.ofLp := by
  ext i; fin_cases i <;> simp [applyMat, Matrix.mulVec, dotProduct, Fin.sum_univ_two]

lemma omega0_applyMat (A : Matrix (Fin 2) (Fin 2) ℝ) (u v : Plane) :
    omega0 (applyMat A u) (applyMat A v) = A.det * omega0 u v := by
  simp only [omega0, applyMat_zero, applyMat_one, Matrix.det_fin_two]
  ring

/-- Continuous linear equivalence associated with an invertible 2×2 matrix (`A.det ≠ 0`). -/
noncomputable def applyMatCLE (A : Matrix (Fin 2) (Fin 2) ℝ) (hdet : A.det ≠ 0) :
    Plane ≃L[ℝ] Plane :=
  let Ainv : Matrix (Fin 2) (Fin 2) ℝ :=
    A.det⁻¹ • !![A 1 1, -A 0 1; -A 1 0, A 0 0]
  have hdet' : A 0 0 * A 1 1 - A 0 1 * A 1 0 ≠ 0 := by rwa [← Matrix.det_fin_two]
  have hdet'' : -(A 1 0 * A 0 1) + A 0 0 * A 1 1 ≠ 0 := fun h => hdet' (by linarith)
  have hdet''' : -(A 0 1 * A 1 0) + A 0 0 * A 1 1 ≠ 0 := fun h => hdet' (by linarith)
  have h1 : A * Ainv = 1 := by
    ext i j; fin_cases i <;> fin_cases j <;>
      simp [Ainv, Matrix.mul_apply, Fin.sum_univ_two] <;>
      field_simp [hdet] <;> rw [Matrix.det_fin_two] <;> ring
  have h2 : Ainv * A = 1 := by
    ext i j; fin_cases i <;> fin_cases j <;>
      simp [Ainv, Matrix.mul_apply, Fin.sum_univ_two] <;>
      field_simp [hdet] <;> rw [Matrix.det_fin_two] <;> ring
  { toLinearEquiv :=
      { toFun := applyMat A
        invFun := applyMat Ainv
        map_add' := (applyMatCLM A).map_add
        map_smul' := (applyMatCLM A).map_smul
        left_inv := fun v => by rw [← applyMat_mul, h2, applyMat_one_mat]
        right_inv := fun v => by rw [← applyMat_mul, h1, applyMat_one_mat] }
    continuous_toFun := (applyMatCLM A).continuous
    continuous_invFun := (applyMatCLM Ainv).continuous }

@[simp] lemma applyMatCLE_apply (A : Matrix (Fin 2) (Fin 2) ℝ) (hdet : A.det ≠ 0) (v : Plane) :
    applyMatCLE A hdet v = applyMat A v := rfl

lemma coe_addCircle_eq_iff (x y : ℝ) :
    (x : BoundaryCircle) = (y : BoundaryCircle) ↔ ∃ k : ℤ, x - y = k := by
  rw [QuotientAddGroup.eq]
  change -x + y ∈ AddSubgroup.zmultiples (1 : ℝ) ↔ ∃ k : ℤ, x - y = k
  rw [AddSubgroup.mem_zmultiples_iff]
  constructor
  · rintro ⟨k, hk⟩; refine ⟨-k, ?_⟩; simp only [zsmul_eq_mul, mul_one] at hk; push_cast; linarith
  · rintro ⟨k, hk⟩; refine ⟨-k, ?_⟩; simp only [zsmul_eq_mul, mul_one]; push_cast; linarith

lemma boundaryLift_periodic {K : Set Plane} (γ : BoundaryParametrization K) :
    Function.Periodic (boundaryLift γ) 1 := fun s => by
  simp only [boundaryLift]
  congr 1
  exact (coe_addCircle_eq_iff (s + 1) s).mpr ⟨1, by ring⟩

lemma boundaryLift_injOn_strip {K : Set Plane} (γ : BoundaryParametrization K)
    {s t : ℝ} (h1 : s < t) (h2 : t < s + 1) : boundaryLift γ s ≠ boundaryLift γ t := by
  intro heq
  have h1' : γ (s : BoundaryCircle) = γ (t : BoundaryCircle) := Subtype.ext heq
  have h2' : (s : BoundaryCircle) = (t : BoundaryCircle) := γ.injective h1'
  obtain ⟨k, hk⟩ := (coe_addCircle_eq_iff s t).mp h2'
  have hlt0 : (k : ℝ) < 0 := by linarith
  have hgt1 : (-1 : ℝ) < (k : ℝ) := by linarith
  have hk1 : k < 0 := by exact_mod_cast hlt0
  have hk2 : -1 < k := by exact_mod_cast hgt1
  omega

lemma periodic_deriv_cg {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
    {f : ℝ → E} {T : ℝ} (hPer : Function.Periodic f T) : Function.Periodic (deriv f) T := fun x => by
  have hcomp : (fun t => f (t + T)) = f := funext hPer
  have h1 : deriv (fun t => f (t + T)) x = deriv f (x + T) := deriv_comp_add_const f T x
  rw [← h1, hcomp]

lemma contDiff_deriv_two {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
    {f : ℝ → E} (h : ContDiff ℝ 2 f) : ContDiff ℝ 1 (deriv f) :=
  (contDiff_succ_iff_deriv (n := 1)).mp h |>.2.2

lemma continuous_deriv_one {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
    {f : ℝ → E} (h : ContDiff ℝ 1 f) : Continuous (deriv f) :=
  (contDiff_one_iff_deriv).mp h |>.2

/-! ### Part 1: Basic Convex Body & Gauge Properties -/

section ConvexBody

variable {K : Set Plane}

lemma gauge_body_props (hCompact : IsCompact K) (hConvex : Convex ℝ K)
    (hOrigin : (0 : Plane) ∈ interior K) :
    ∃ r_in R_out : ℝ, 0 < r_in ∧ 0 < R_out ∧
      Metric.ball (0 : Plane) r_in ⊆ K ∧
      K ⊆ Metric.closedBall (0 : Plane) R_out ∧
      Absorbent ℝ K ∧
      (∀ v : Plane, v ∈ K ↔ gauge K v ≤ 1) ∧
      (∀ v : Plane, v ∈ interior K ↔ gauge K v < 1) ∧
      (∀ v : Plane, v ∈ frontier K ↔ gauge K v = 1) ∧
      (∀ v : Plane, ‖v‖ / R_out ≤ gauge K v ∧ gauge K v ≤ ‖v‖ / r_in) ∧
      (∀ u v : Plane, |gauge K u - gauge K v| ≤ (1 / r_in) * ‖u - v‖) := by
  have hK_nhds : K ∈ 𝓝 (0 : Plane) := mem_interior_iff_mem_nhds.mp hOrigin
  obtain ⟨r_in, hr_in, hball⟩ := Metric.mem_nhds_iff.mp hK_nhds
  obtain ⟨R0, hR0⟩ := hCompact.isBounded.subset_closedBall (0 : Plane)
  set R_out := max R0 1
  have hR_out : 0 < R_out := lt_of_lt_of_le one_pos (le_max_right _ _)
  have hclosedBall : K ⊆ Metric.closedBall (0 : Plane) R_out :=
    hR0.trans (Metric.closedBall_subset_closedBall (le_max_left _ _))
  have hAbs : Absorbent ℝ K := absorbent_nhds_zero hK_nhds
  have h0K : (0 : Plane) ∈ K := interior_subset hOrigin
  have hle_norm : ∀ v : Plane, gauge K v ≤ ‖v‖ / r_in := by
    intro v
    apply le_of_forall_pos_le_add
    intro ε hε
    set a := ‖v‖ / r_in + ε
    have ha_pos : 0 < a := by positivity
    have hmem : v ∈ a • K := by
      refine ⟨a⁻¹ • v, hball ?_, smul_inv_smul₀ ha_pos.ne' v⟩
      rw [Metric.mem_ball, dist_zero_right, norm_smul, Real.norm_of_nonneg (inv_nonneg.mpr ha_pos.le)]
      have h1 : ‖v‖ < a * r_in := by dsimp only [a]; nlinarith [div_mul_cancel₀ ‖v‖ hr_in.ne']
      calc a⁻¹ * ‖v‖ < a⁻¹ * (a * r_in) := mul_lt_mul_of_pos_left h1 (inv_pos.mpr ha_pos)
        _ = r_in := by field_simp [ha_pos.ne']
    exact gauge_le_of_mem ha_pos.le hmem
  have hge_norm : ∀ v : Plane, ‖v‖ / R_out ≤ gauge K v := by
    intro v
    by_contra hlt; push Not at hlt
    obtain ⟨b, hb_pos, hb_lt, ⟨x, hxK, rfl⟩⟩ := exists_lt_of_gauge_lt hAbs hlt
    have hx_le : ‖x‖ ≤ R_out := by
      have := hclosedBall hxK; rwa [Metric.mem_closedBall, dist_zero_right] at this
    rw [norm_smul, Real.norm_of_nonneg hb_pos.le] at hb_lt
    have h1 : b * ‖x‖ < b * R_out := by
      have h2 := (lt_div_iff₀ hR_out).mp hb_lt
      nlinarith
    have h2 : b * ‖x‖ ≤ b * R_out := mul_le_mul_of_nonneg_left hx_le hb_pos.le
    have h3 : ‖b • x‖ / R_out ≤ b := by
      rw [norm_smul, Real.norm_of_nonneg hb_pos.le, div_le_iff₀ hR_out]; exact h2
    rw [norm_smul, Real.norm_of_nonneg hb_pos.le] at h3
    linarith
  have hmem_K : ∀ v : Plane, v ∈ K ↔ gauge K v ≤ 1 := by
    intro v; constructor
    · intro hv; exact gauge_le_of_mem zero_le_one (by simpa using hv)
    · intro hle
      have hseq : ∀ n : ℕ, ((1 + 1 / ((n : ℝ) + 1))⁻¹ : ℝ) • v ∈ K := fun n => by
        have hpos : (0 : ℝ) < 1 / ((n : ℝ) + 1) := div_pos one_pos (by positivity)
        have hlt : gauge K v < 1 + 1 / ((n : ℝ) + 1) := by linarith
        obtain ⟨b, hb_pos, hb_lt, x, hxK, rfl⟩ := exists_lt_of_gauge_lt hAbs hlt
        set t := b / (1 + 1 / ((n : ℝ) + 1))
        have ht0 : 0 ≤ t := div_nonneg hb_pos.le (by positivity)
        have ht1 : t ≤ 1 := (div_le_one (by positivity)).mpr hb_lt.le
        have heq : ((1 + 1 / ((n : ℝ) + 1))⁻¹ : ℝ) • (b • x) = (1 - t) • (0 : Plane) + t • x := by
          rw [smul_zero, zero_add, smul_smul]; congr 1; dsimp only [t]; ring
        rw [heq]
        exact hConvex h0K hxK (by linarith) ht0 (by ring)
      have hlim_c : Tendsto (fun n : ℕ => ((1 + 1 / ((n : ℝ) + 1))⁻¹ : ℝ)) atTop (𝓝 1) := by
        have h1 : Tendsto (fun n : ℕ => (1 : ℝ) + 1 / ((n : ℝ) + 1)) atTop (𝓝 (1 + 0)) :=
          tendsto_const_nhds.add tendsto_one_div_add_atTop_nhds_zero_nat
        rw [add_zero] at h1
        simpa using h1.inv₀ one_ne_zero
      have hlim : Tendsto (fun n : ℕ => ((1 + 1 / ((n : ℝ) + 1))⁻¹ : ℝ) • v) atTop (𝓝 ((1 : ℝ) • v)) :=
        hlim_c.smul tendsto_const_nhds
      rw [one_smul] at hlim
      exact hCompact.isClosed.mem_of_tendsto hlim (Eventually.of_forall hseq)
  have hmem_int : ∀ v : Plane, v ∈ interior K ↔ gauge K v < 1 := by
    intro v; constructor
    · intro hv
      have hopen : IsOpen (interior K) := isOpen_interior
      have hcont : ContinuousAt (fun t : ℝ => t • v) 1 := continuous_id.smul continuous_const |>.continuousAt
      have hnhds : (fun t : ℝ => t • v) ⁻¹' interior K ∈ 𝓝 (1 : ℝ) :=
        hcont.preimage_mem_nhds (hopen.mem_nhds (by simpa using hv))
      obtain ⟨ε, hε, hε_sub⟩ := Metric.mem_nhds_iff.mp hnhds
      have hmem : (1 + ε / 2) • v ∈ K := interior_subset (hε_sub (by
        rw [Metric.mem_ball, Real.dist_eq, abs_lt]; exact ⟨by linarith, by linarith⟩))
      have hle : gauge K ((1 + ε / 2) • v) ≤ 1 := (hmem_K _).mp hmem
      rw [gauge_smul_of_nonneg (by linarith), smul_eq_mul] at hle
      nlinarith [gauge_nonneg (s := K) v]
    · intro hlt
      obtain ⟨b, hb_pos, hb_lt, x, hxK, rfl⟩ := exists_lt_of_gauge_lt hAbs hlt
      have hsub : Metric.ball (b • x) ((1 - b) * r_in) ⊆ K := by
        intro y hy
        rw [Metric.mem_ball, dist_eq_norm] at hy
        set w := (1 - b)⁻¹ • (y - b • x)
        have hwK : w ∈ K := hball (by
          rw [Metric.mem_ball, dist_zero_right, norm_smul, Real.norm_of_nonneg (inv_nonneg.mpr (by linarith))]
          have h1mb : 0 < 1 - b := by linarith
          calc (1 - b)⁻¹ * ‖y - b • x‖ < (1 - b)⁻¹ * ((1 - b) * r_in) := mul_lt_mul_of_pos_left hy (inv_pos.mpr h1mb)
            _ = r_in := by field_simp [h1mb.ne'])
        have hy_eq : y = b • x + (1 - b) • w := by
          dsimp only [w]; rw [smul_inv_smul₀ (by linarith : (1 - b) ≠ 0), add_sub_cancel]
        rw [hy_eq]; exact hConvex hxK hwK hb_pos.le (by linarith) (by ring)
      exact mem_interior_iff_mem_nhds.mpr (Metric.mem_nhds_iff.mpr ⟨(1 - b) * r_in, mul_pos (by linarith) hr_in, hsub⟩)
  have hmem_fr : ∀ v : Plane, v ∈ frontier K ↔ gauge K v = 1 := fun v => by
    rw [frontier, hCompact.isClosed.closure_eq, Set.mem_sdiff, hmem_K, hmem_int]
    constructor
    · rintro ⟨h1, h2⟩; linarith
    · intro h; exact ⟨h.le, by linarith⟩
  have hLip : ∀ u v : Plane, |gauge K u - gauge K v| ≤ (1 / r_in) * ‖u - v‖ := fun u v => by
    have h1 : gauge K u - gauge K v ≤ (1 / r_in) * ‖u - v‖ := by
      have ha := gauge_add_le hConvex hAbs v (u - v)
      rw [add_sub_cancel] at ha
      have hb := hle_norm (u - v)
      linarith [show ‖u - v‖ / r_in = (1 / r_in) * ‖u - v‖ by ring]
    have h2 : gauge K v - gauge K u ≤ (1 / r_in) * ‖u - v‖ := by
      have ha := gauge_add_le hConvex hAbs u (v - u)
      rw [add_sub_cancel] at ha
      have hb := hle_norm (v - u)
      rw [norm_sub_rev] at hb
      linarith [show ‖u - v‖ / r_in = (1 / r_in) * ‖u - v‖ by ring]
    exact abs_le.mpr ⟨by linarith, h1⟩
  exact ⟨r_in, R_out, hr_in, hR_out, hball, hclosedBall, hAbs, hmem_K, hmem_int, hmem_fr,
    fun v => ⟨hge_norm v, hle_norm v⟩, hLip⟩

lemma gauge_image_applyMat (A : Matrix (Fin 2) (Fin 2) ℝ) (hdet : A.det ≠ 0)
    (K : Set Plane) (v : Plane) :
    gauge (applyMat A '' K) (applyMat A v) = gauge K v := by
  let e := applyMatCLE A hdet
  have hsmul : ∀ c : ℝ, ∀ x : Plane, applyMat A (c • x) = c • applyMat A x := (applyMatCLM A).map_smul
  have hset : {r : ℝ | 0 < r ∧ applyMat A v ∈ r • (applyMat A '' K)} = {r : ℝ | 0 < r ∧ v ∈ r • K} := by
    ext r; simp only [mem_ofPred_eq, Set.mem_smul_set, mem_image]
    constructor
    · rintro ⟨hr, _, ⟨x, hxK, rfl⟩, heq⟩
      refine ⟨hr, x, hxK, e.injective ?_⟩
      change applyMat A (r • x) = applyMat A v
      rw [hsmul]; exact heq
    · rintro ⟨hr, x, hxK, rfl⟩
      refine ⟨hr, applyMat A x, ⟨x, hxK, rfl⟩, (hsmul r x).symm⟩
  simp only [gauge, hset]

lemma w0_ne_zero_of_regular (hCompact : IsCompact K) (hConvex : Convex ℝ K)
    (hOrigin : (0 : Plane) ∈ interior K)
    (γ : BoundaryParametrization K) (hRegular : IsRegularC2 γ) (s : ℝ) :
    w0 (boundaryLift γ) s ≠ 0 := by
  obtain ⟨r_in, R_out, hr_in, hR_out, _, _, _, _, _, hmem_fr, hnorm_bd, hLip⟩ :=
    gauge_body_props hCompact hConvex hOrigin
  set g := boundaryLift γ
  have hg_fr : ∀ t, gauge K (g t) = 1 := fun t => (hmem_fr (g t)).mp (γ (t : BoundaryCircle)).2
  have hg_ne : g s ≠ 0 := fun h0 => by
    have h1 := (hnorm_bd (g s)).2; rw [hg_fr s, h0, norm_zero, zero_div] at h1; linarith
  intro hw0
  -- Since omega0 (g s) (deriv g s) = 0 and g s ≠ 0, deriv g s = c • g s for some c ≠ 0!
  set c := inner ℝ (deriv g s) (g s) / ‖g s‖ ^ 2
  have hcol : deriv g s = c • g s := by
    have hnsq : ‖g s‖ ^ 2 ≠ 0 := pow_ne_zero 2 (norm_ne_zero_iff.mpr hg_ne)
    have hnsq' : g s 0 ^ 2 + g s 1 ^ 2 ≠ 0 := by rwa [← norm_sq_plane]
    rw [w0, omega0] at hw0
    apply plane_ext
    · change deriv g s 0 = (inner ℝ (deriv g s) (g s) / ‖g s‖ ^ 2) * g s 0
      rw [inner_plane, norm_sq_plane]
      field_simp [hnsq']; linear_combination -g s 1 * hw0
    · change deriv g s 1 = (inner ℝ (deriv g s) (g s) / ‖g s‖ ^ 2) * g s 1
      rw [inner_plane, norm_sq_plane]
      field_simp [hnsq']; linear_combination g s 0 * hw0
  have hc_ne : c ≠ 0 := fun hc0 => hRegular.2 s (by rw [hcol, hc0, zero_smul])
  -- Contradict via HasDerivAt of g at s + Lipschitz property of gauge K!
  have hd : HasDerivAt g (c • g s) s := by
    rw [← hcol]; exact (hRegular.1.differentiable (by norm_num) s).hasDerivAt
  have hslope := hasDerivAt_iff_tendsto_slope.mp hd
  have hlim0 : Tendsto (fun t => ‖(t - s)⁻¹ • (g t - g s) - c • g s‖) (𝓝[≠] s) (𝓝 0) := by
    have := (hslope.sub (tendsto_const_nhds (x := c • g s))).norm
    simpa [slope_def_module, sub_self] using this
  have hpos_c : 0 < |c| * r_in / 2 := div_pos (mul_pos (abs_pos.mpr hc_ne) hr_in) two_pos
  have hev1 : ∀ᶠ t in 𝓝[≠] s, ‖(t - s)⁻¹ • (g t - g s) - c • g s‖ < |c| * r_in / 2 :=
    hlim0.eventually (Iio_mem_nhds hpos_c)
  have hev2 : ∀ᶠ t in 𝓝[≠] s, |t - s| < 1 / (2 * |c|) := by
    have hcont : ContinuousAt (fun t => |t - s|) s := (continuous_id.sub continuous_const).abs.continuousAt
    have hnh : Tendsto (fun t => |t - s|) (𝓝[≠] s) (𝓝 |s - s|) :=
      hcont.tendsto.mono_left nhdsWithin_le_nhds
    rw [sub_self, abs_zero] at hnh
    exact hnh.eventually (Iio_mem_nhds (div_pos one_pos (mul_pos two_pos (abs_pos.mpr hc_ne))))
  have hself : ∀ᶠ t in 𝓝[≠] s, t ≠ s := self_mem_nhdsWithin
  obtain ⟨t, ⟨ht_ne, ht1⟩, ht2⟩ := ((hself.and hev1).and hev2).exists
  have hts_ne : t - s ≠ 0 := sub_ne_zero.mpr ht_ne
  have h1c_pos : 0 < 1 + (t - s) * c := by
    have hle : |(t - s) * c| < 1 / 2 := by
      rw [abs_mul]
      calc |t - s| * |c| < (1 / (2 * |c|)) * |c| := mul_lt_mul_of_pos_right ht2 (abs_pos.mpr hc_ne)
        _ = 1 / 2 := by field_simp [(abs_pos.mpr hc_ne).ne']
    linarith [(abs_lt.mp hle).1]
  have hgauge_lin : gauge K ((1 + (t - s) * c) • g s) = 1 + (t - s) * c := by
    rw [gauge_smul_of_nonneg h1c_pos.le, smul_eq_mul, hg_fr s, mul_one]
  have hdiff_eq : g t - (1 + (t - s) * c) • g s = (t - s) • ((t - s)⁻¹ • (g t - g s) - c • g s) := by
    rw [smul_sub, smul_inv_smul₀ hts_ne, smul_smul, add_smul, one_smul]; abel
  have hL := hLip (g t) ((1 + (t - s) * c) • g s)
  rw [hg_fr t, hgauge_lin, hdiff_eq, norm_smul, Real.norm_eq_abs] at hL
  have hL' : |t - s| * |c| ≤ (1 / r_in) * (|t - s| * ‖(t - s)⁻¹ • (g t - g s) - c • g s‖) := by
    have heq : |1 - (1 + (t - s) * c)| = |t - s| * |c| := by
      rw [show 1 - (1 + (t - s) * c) = -((t - s) * c) by ring, abs_neg, abs_mul]
    linarith
  have hts_abs_pos : 0 < |t - s| := abs_pos.mpr hts_ne
  have hcancel : |c| ≤ (1 / r_in) * ‖(t - s)⁻¹ • (g t - g s) - c • g s‖ := by
    have : |t - s| * |c| ≤ |t - s| * ((1 / r_in) * ‖(t - s)⁻¹ • (g t - g s) - c • g s‖) := by linarith
    exact le_of_mul_le_mul_left this hts_abs_pos
  have hcontra : (1 / r_in) * ‖(t - s)⁻¹ • (g t - g s) - c • g s‖ < |c| / 2 := by
    calc (1 / r_in) * ‖(t - s)⁻¹ • (g t - g s) - c • g s‖
        < (1 / r_in) * (|c| * r_in / 2) := mul_lt_mul_of_pos_left ht1 (div_pos one_pos hr_in)
      _ = |c| / 2 := by field_simp [hr_in.ne']
  linarith [abs_pos.mpr hc_ne]

/-- Supporting hyperplane & strict convexity inequalities for `pvec g s` and `0 ≤ k0 g s`! -/
lemma strict_support_and_k0_nonneg (hCompact : IsCompact K) (hConvex : StrictConvex ℝ K)
    (hOrigin : (0 : Plane) ∈ interior K)
    (γ : BoundaryParametrization K) (hRegular : IsRegularC2 γ)
    (hW0 : ∀ s, 0 < w0 (boundaryLift γ) s) :
    let g := boundaryLift γ
    (∀ s, ∀ x ∈ K, inner ℝ (pvec g s) x ≤ 1) ∧
    (∀ s, ∀ x ∈ K, x ≠ g s → inner ℝ (pvec g s) x < 1) ∧
    (∀ s t, s < t → t < s + 1 → inner ℝ (pvec g s) (g t) < 1) ∧
    (∀ s, 0 ≤ k0 g s) := by
  intro g
  obtain ⟨r_in, _, hr_in, _, hball, _, _, hmem_K, hmem_int, hmem_fr, _, _⟩ :=
    gauge_body_props hCompact hConvex.convex hOrigin
  have hsup : ∀ s, (∀ x ∈ K, inner ℝ (pvec g s) x ≤ 1) ∧
      (∀ x ∈ K, x ≠ g s → inner ℝ (pvec g s) x < 1) := by
    intro s
    have hgs_fr : g s ∈ frontier K := (γ (s : BoundaryCircle)).2
    have hgs_K : g s ∈ K := hCompact.isClosed.frontier_subset hgs_fr
    have hgs_not_int : g s ∉ interior K := hgs_fr.2
    obtain ⟨f, hf⟩ := geometric_hahn_banach_open_point hConvex.convex.interior isOpen_interior hgs_not_int
    set v : Plane := mkPlane (f (mkPlane 1 0)) (f (mkPlane 0 1))
    have hf_eq : ∀ x : Plane, f x = inner ℝ v x := fun x => by
      have hx : x = x 0 • mkPlane 1 0 + x 1 • mkPlane 0 1 := by
        apply plane_ext <;> simp [mkPlane]
      conv_lhs => rw [hx]
      rw [map_add, map_smul, map_smul, smul_eq_mul, smul_eq_mul, inner_plane]
      simp [v]; ring
    have hf0 : 0 < inner ℝ v (g s) := by
      have h0 := hf 0 hOrigin
      rw [hf_eq 0, hf_eq (g s), inner_zero_right] at h0; exact h0
    set p : Plane := (1 / inner ℝ v (g s)) • v
    have hp_gs : inner ℝ p (g s) = 1 := by
      rw [real_inner_smul_left]; field_simp [hf0.ne']
    have hp_int : ∀ x ∈ interior K, inner ℝ p x < 1 := fun x hx => by
      have h1 := hf x hx
      rw [hf_eq x, hf_eq (g s)] at h1
      rw [real_inner_smul_left]
      calc (1 / inner ℝ v (g s)) * inner ℝ v x < (1 / inner ℝ v (g s)) * inner ℝ v (g s) :=
            mul_lt_mul_of_pos_left h1 (div_pos one_pos hf0)
        _ = 1 := by field_simp [hf0.ne']
    have hp_K : ∀ x ∈ K, inner ℝ p x ≤ 1 := fun x hx => by
      have hlt : ∀ t ∈ Ico (0 : ℝ) 1, t * inner ℝ p x < 1 := fun t ht => by
        have ht_int : t • x ∈ interior K := by
          rw [hmem_int, gauge_smul_of_nonneg ht.1, smul_eq_mul]
          have hgx : gauge K x ≤ 1 := (hmem_K x).mp hx
          have hgx0 : 0 ≤ gauge K x := gauge_nonneg x
          nlinarith [ht.1, ht.2]
        have := hp_int (t • x) ht_int
        rwa [real_inner_smul_right] at this
      by_contra hgt; push Not at hgt
      set t := max (1 / 2) ((1 + inner ℝ p x) / (2 * inner ℝ p x))
      have ht_mem : t ∈ Ico (0 : ℝ) 1 :=
        ⟨le_trans (by norm_num) (le_max_left _ _),
         max_lt (by norm_num) ((div_lt_one (by linarith)).mpr (by linarith))⟩
      have h1 := hlt t ht_mem
      have hge : (1 + inner ℝ p x) / (2 * inner ℝ p x) ≤ t := le_max_right _ _
      have h2 : (1 + inner ℝ p x) / 2 ≤ t * inner ℝ p x := by
        have hmul := mul_le_mul_of_nonneg_right hge (by linarith : 0 ≤ inner ℝ p x)
        have hsimpl : (1 + inner ℝ p x) / (2 * inner ℝ p x) * inner ℝ p x = (1 + inner ℝ p x) / 2 := by
          field_simp [(by linarith : inner ℝ p x ≠ 0)]
        linarith
      linarith
    -- Differentiate t ↦ inner p (g t) at its global max s ⇒ inner p (deriv g s) = 0!
    have hp_deriv : inner ℝ p (deriv g s) = 0 := by
      have hd : HasDerivAt (fun t => inner ℝ p (g t)) (inner ℝ p (deriv g s)) s :=
        ((hasDerivAt_const s p).inner ℝ ((hRegular.1.differentiable (by norm_num) s).hasDerivAt)).congr_deriv
          (by simp [g])
      have hmax : IsLocalMax (fun t => inner ℝ p (g t)) s :=
        Eventually.of_forall fun t => by
          have htK : g t ∈ K := hCompact.isClosed.frontier_subset (γ (t : BoundaryCircle)).2
          dsimp only; rw [hp_gs]; exact hp_K (g t) htK
      rw [← hd.deriv]
      exact hmax.deriv_eq_zero
    -- Uniquely identify p = pvec g s via the 2×2 nonsingular system!
    have hp_eq : p = pvec g s := by
      have hw : w0 g s ≠ 0 := (hW0 s).ne'
      have h1 : inner ℝ (p - pvec g s) (g s) = 0 := by
        rw [inner_sub_left, hp_gs, inner_pvec_self g s hw, sub_self]
      have h2 : inner ℝ (p - pvec g s) (deriv g s) = 0 := by
        rw [inner_sub_left, hp_deriv, inner_pvec_deriv g s, sub_self]
      rw [inner_plane] at h1 h2
      rw [w0, omega0] at hw
      apply sub_eq_zero.mp
      apply plane_ext
      · change (p - pvec g s) 0 = 0
        have : (p - pvec g s) 0 * (g s 0 * deriv g s 1 - g s 1 * deriv g s 0) = 0 := by
          linear_combination deriv g s 1 * h1 - g s 1 * h2
        exact (mul_eq_zero.mp this).resolve_right hw
      · change (p - pvec g s) 1 = 0
        have : (p - pvec g s) 1 * (g s 0 * deriv g s 1 - g s 1 * deriv g s 0) = 0 := by
          linear_combination g s 0 * h2 - deriv g s 0 * h1
        exact (mul_eq_zero.mp this).resolve_right hw
    rw [← hp_eq]
    refine ⟨hp_K, fun x hxK hne => ?_⟩
    have hmid : (1 / 2 : ℝ) • x + (1 / 2 : ℝ) • g s ∈ interior K :=
      hConvex hxK hgs_K hne (by norm_num) (by norm_num) (by norm_num)
    have hlt := hp_int _ hmid
    rw [inner_add_right, real_inner_smul_right, real_inner_smul_right, hp_gs] at hlt
    linarith
  have hStrict : ∀ s t, s < t → t < s + 1 → inner ℝ (pvec g s) (g t) < 1 := fun s t h1 h2 => by
    have htK : g t ∈ K := hCompact.isClosed.frontier_subset (γ (t : BoundaryCircle)).2
    exact (hsup s).2 (g t) htK (boundaryLift_injOn_strip γ h1 h2).symm
  have hK0 : ∀ s, 0 ≤ k0 g s := by
    intro s
    let φ : ℝ → ℝ := fun t => inner ℝ (pvec g s) (g t)
    have hφ_le : ∀ t, φ t ≤ 1 := fun t => by
      have htK : g t ∈ K := hCompact.isClosed.frontier_subset (γ (t : BoundaryCircle)).2
      exact (hsup s).1 (g t) htK
    have hφs : φ s = 1 := inner_pvec_self g s (hW0 s).ne'
    have hφ' : ∀ t, HasDerivAt φ (inner ℝ (pvec g s) (deriv g t)) t := fun t =>
      ((hasDerivAt_const t (pvec g s)).inner ℝ ((hRegular.1.differentiable (by norm_num) t).hasDerivAt)).congr_deriv
        (by simp [g])
    have hφ'' : HasDerivAt (fun t => inner ℝ (pvec g s) (deriv g t))
        (inner ℝ (pvec g s) (deriv (deriv g) s)) s :=
      ((hasDerivAt_const s (pvec g s)).inner ℝ (((contDiff_deriv_two hRegular.1).differentiable one_ne_zero s).hasDerivAt)).congr_deriv
        (by simp [g])
    have hval'' : inner ℝ (pvec g s) (deriv (deriv g) s) = -k0 g s / w0 g s := by
      rw [pvec, real_inner_smul_left, inner_Jrot, k0]; ring
    have hnonpos : inner ℝ (pvec g s) (deriv (deriv g) s) ≤ 0 := by
      by_contra hpos; push Not at hpos
      -- Since φ'(s) = 0 and φ''(s) > 0, φ'(t) > 0 on (s, s + δ), so φ(s + δ/2) > φ(s) = 1!
      have hslope := hasDerivAt_iff_tendsto_slope.mp hφ''
      have hev : ∀ᶠ t in 𝓝[>] s, 0 < (t - s)⁻¹ * (inner ℝ (pvec g s) (deriv g t) - inner ℝ (pvec g s) (deriv g s)) :=
        (hslope.mono_left (nhdsWithin_mono s fun t ht => ne_of_gt ht)).eventually (Ioi_mem_nhds hpos)
      rw [eventually_nhdsWithin_iff, Metric.eventually_nhds_iff] at hev
      obtain ⟨δ, hδ, hδ_prop⟩ := hev
      have hderiv_pos : ∀ t ∈ Ioo s (s + δ), 0 < inner ℝ (pvec g s) (deriv g t) := fun t ht => by
        have ht_ball : t ∈ Metric.ball s δ := by
          rw [Metric.mem_ball, Real.dist_eq, abs_lt]; exact ⟨by linarith [ht.1], by linarith [ht.2]⟩
        have h1 := hδ_prop ht_ball ht.1
        rw [inner_pvec_deriv g s, sub_zero] at h1
        exact (mul_pos_iff_of_pos_left (inv_pos.mpr (sub_pos.mpr ht.1))).mp h1
      have hmono : StrictMonoOn φ (Icc s (s + δ / 2)) :=
        strictMonoOn_of_deriv_pos (convex_Icc _ _)
          (fun t _ => (hφ' t).continuousAt.continuousWithinAt)
          (fun t ht => by
            rw [interior_Icc] at ht
            rw [(hφ' t).deriv]
            exact hderiv_pos t ⟨ht.1, by linarith [ht.2]⟩)
      have hgt : φ s < φ (s + δ / 2) :=
        hmono ⟨le_rfl, by linarith⟩ ⟨by linarith, le_rfl⟩ (by linarith)
      linarith [hφ_le (s + δ / 2), hφs]
    rw [hval''] at hnonpos
    have hmul := mul_nonpos_of_nonpos_of_nonneg hnonpos (hW0 s).le
    rw [div_mul_cancel₀ _ (hW0 s).ne'] at hmul
    linarith
  exact ⟨fun s => (hsup s).1, fun s => (hsup s).2, hStrict, hK0⟩

/-! ### Part 2: Orientation Normalization -/

def negCircle : BoundaryCircle ≃ₜ BoundaryCircle where
  toFun x := -x
  invFun x := -x
  left_inv x := neg_neg x
  right_inv x := neg_neg x
  continuous_toFun := continuous_neg
  continuous_invFun := continuous_neg

def negPhase : Phase ≃ₜ Phase where
  toFun p := ⟨(-p.1.1, -p.1.2), fun h => p.2 (neg_inj.mp h)⟩
  invFun p := ⟨(-p.1.1, -p.1.2), fun h => p.2 (neg_inj.mp h)⟩
  left_inv p := by ext : 1; exact Prod.ext (neg_neg _) (neg_neg _)
  right_inv p := by ext : 1; exact Prod.ext (neg_neg _) (neg_neg _)
  continuous_toFun := Continuous.subtype_mk
    ((continuous_fst.comp continuous_subtype_val).neg.prodMk
      (continuous_snd.comp continuous_subtype_val).neg) _
  continuous_invFun := Continuous.subtype_mk
    ((continuous_fst.comp continuous_subtype_val).neg.prodMk
      (continuous_snd.comp continuous_subtype_val).neg) _

lemma normalize_orientation (hCompact : IsCompact K) (hConvex : Convex ℝ K)
    (hOrigin : (0 : Plane) ∈ interior K)
    (γ : BoundaryParametrization K) (hRegular : IsRegularC2 γ)
    (T : Phase ≃ₜ Phase) (hBilliard : IsBilliardMap γ T)
    (hFoliated : HasInvariantFoliation T) :
    ∃ (γ' : BoundaryParametrization K) (T' : Phase ≃ₜ Phase),
      IsRegularC2 γ' ∧ IsBilliardMap γ' T' ∧ HasInvariantFoliation T' ∧
      ∀ s, 0 < w0 (boundaryLift γ') s := by
  have hw_ne : ∀ s, w0 (boundaryLift γ) s ≠ 0 := w0_ne_zero_of_regular hCompact hConvex hOrigin γ hRegular
  have hw_cont : Continuous (w0 (boundaryLift γ)) := by
    have h1 := contDiff_deriv_two hRegular.1
    exact (((EuclideanSpace.proj 0).continuous.comp hRegular.1.continuous).mul
      ((EuclideanSpace.proj 1).continuous.comp h1.continuous)).sub
      (((EuclideanSpace.proj 1).continuous.comp hRegular.1.continuous).mul
      ((EuclideanSpace.proj 0).continuous.comp h1.continuous))
  by_cases h0 : 0 < w0 (boundaryLift γ) 0
  · refine ⟨γ, T, hRegular, hBilliard, hFoliated, fun s => ?_⟩
    by_contra hle; push Not at hle
    have hlt : w0 (boundaryLift γ) s < 0 := lt_of_le_of_ne hle (hw_ne s)
    rcases le_total 0 s with h0s | hs0
    · obtain ⟨t, _, ht⟩ := intermediate_value_Icc' h0s hw_cont.continuousOn ⟨hlt.le, h0.le⟩
      exact hw_ne t ht
    · obtain ⟨t, _, ht⟩ := intermediate_value_Icc hs0 hw_cont.continuousOn ⟨hlt.le, h0.le⟩
      exact hw_ne t ht
  · push Not at h0
    have h0_neg : w0 (boundaryLift γ) 0 < 0 := lt_of_le_of_ne h0 (hw_ne 0)
    have hw_neg : ∀ s, w0 (boundaryLift γ) s < 0 := fun s => by
      by_contra hge; push Not at hge
      have hpos : 0 < w0 (boundaryLift γ) s := lt_of_le_of_ne hge (hw_ne s).symm
      rcases le_total 0 s with h0s | hs0
      · obtain ⟨t, _, ht⟩ := intermediate_value_Icc h0s hw_cont.continuousOn ⟨h0_neg.le, hpos.le⟩
        exact hw_ne t ht
      · obtain ⟨t, _, ht⟩ := intermediate_value_Icc' hs0 hw_cont.continuousOn ⟨h0_neg.le, hpos.le⟩
        exact hw_ne t ht
    let γ' : BoundaryParametrization K := negCircle.trans γ
    let T' : Phase ≃ₜ Phase := (negPhase.trans T).trans negPhase
    have hnegC : ∀ x : BoundaryCircle, negCircle x = -x := fun _ => rfl
    have hnegP1 : ∀ p : Phase, (negPhase p).first = -p.first := fun _ => rfl
    have hnegP2 : ∀ p : Phase, (negPhase p).second = -p.second := fun _ => rfl
    have hlift_eq : ∀ s : ℝ, boundaryLift γ' s = boundaryLift γ (-s) := fun s => by
      change (γ (negCircle (s : BoundaryCircle))).val = (γ ((-s : ℝ) : BoundaryCircle)).val
      rw [hnegC, QuotientAddGroup.mk_neg]
    have hReg' : IsRegularC2 γ' := by
      have hfn : boundaryLift γ' = fun s => boundaryLift γ (-s) := funext hlift_eq
      rw [IsRegularC2, hfn]
      refine ⟨hRegular.1.comp contDiff_neg, fun s => ?_⟩
      have hd : HasDerivAt (fun t => boundaryLift γ (-t)) (-deriv (boundaryLift γ) (-s)) s :=
        (((hRegular.1.differentiable (by norm_num) (-s)).hasDerivAt).scomp s (hasDerivAt_neg s)).congr_deriv (by simp)
      rw [hd.deriv]; exact neg_ne_zero.mpr (hRegular.2 (-s))
    have hW0' : ∀ s, 0 < w0 (boundaryLift γ') s := fun s => by
      have hfn : boundaryLift γ' = fun t => boundaryLift γ (-t) := funext hlift_eq
      have hd : HasDerivAt (boundaryLift γ') (-deriv (boundaryLift γ) (-s)) s := by
        rw [hfn]
        exact (((hRegular.1.differentiable (by norm_num) (-s)).hasDerivAt).scomp s (hasDerivAt_neg s)).congr_deriv (by simp)
      rw [w0, hlift_eq s, hd.deriv]
      have hneg : omega0 (boundaryLift γ (-s)) (-deriv (boundaryLift γ) (-s)) = -w0 (boundaryLift γ) (-s) := by
        simp [w0, omega0]; ring
      rw [hneg]; linarith [hw_neg (-s)]
    have hBill' : IsBilliardMap γ' T' := by
      intro p q
      have hT'_iff : T' p = q ↔ T (negPhase p) = negPhase q := by
        simp only [T', Homeomorph.trans_apply]
        constructor
        · intro h; have := congrArg negPhase h; simpa [negPhase] using this
        · intro h; rw [h]; ext : 1; exact Prod.ext (neg_neg _) (neg_neg _)
      rw [hT'_iff, hBilliard (negPhase p) (negPhase q)]
      have hfst : (negPhase q).first = (negPhase p).second ↔ q.first = p.second := by
        rw [hnegP1, hnegP2]; exact neg_inj
      rw [hfst]
      refine and_congr_right fun _ => ?_
      have hpt : ∀ x : BoundaryCircle, boundaryPoint γ' x = boundaryPoint γ (-x) := fun _ => rfl
      constructor
      · rintro ⟨s, hs, hderiv⟩
        refine ⟨-s, ?_, ?_⟩
        · rw [QuotientAddGroup.mk_neg, hs, hnegP2]; exact neg_neg _
        · have hfn : (fun u : ℝ => gauge K (boundaryLift γ' u - boundaryPoint γ' p.first) +
              gauge K (boundaryPoint γ' q.second - boundaryLift γ' u)) =
            (fun u : ℝ => (fun v : ℝ => gauge K (boundaryLift γ v - boundaryPoint γ (negPhase p).first) +
              gauge K (boundaryPoint γ (negPhase q).second - boundaryLift γ v)) (-u)) := by
            funext u; simp only [hlift_eq, hpt, hnegP1, hnegP2]
          rw [hfn]
          have hderiv' : HasDerivAt (fun v : ℝ => gauge K (boundaryLift γ v - boundaryPoint γ (negPhase p).first) +
              gauge K (boundaryPoint γ (negPhase q).second - boundaryLift γ v)) (0 : ℝ) (-(-s)) := by
            rw [neg_neg]; exact hderiv
          exact (hderiv'.comp (-s) (hasDerivAt_neg (-s))).congr_deriv (by ring)
      · rintro ⟨s, hs, hderiv⟩
        refine ⟨-s, ?_, ?_⟩
        · rw [QuotientAddGroup.mk_neg, hs, hnegP2]
        · have hfn : (fun v : ℝ => gauge K (boundaryLift γ v - boundaryPoint γ (negPhase p).first) +
              gauge K (boundaryPoint γ (negPhase q).second - boundaryLift γ v)) =
            (fun v : ℝ => (fun u : ℝ => gauge K (boundaryLift γ' u - boundaryPoint γ' p.first) +
              gauge K (boundaryPoint γ' q.second - boundaryLift γ' u)) (-v)) := by
            funext v; simp only [hlift_eq, neg_neg, hpt, hnegP1, hnegP2]
          rw [hfn]
          have hderiv' : HasDerivAt (fun u : ℝ => gauge K (boundaryLift γ' u - boundaryPoint γ' p.first) +
              gauge K (boundaryPoint γ' q.second - boundaryLift γ' u)) (0 : ℝ) (-(-s)) := by
            rw [neg_neg]; exact hderiv
          exact (hderiv'.comp (-s) (hasDerivAt_neg (-s))).congr_deriv (by ring)
    have hFol' : HasInvariantFoliation T' := by
      obtain ⟨leaf, hself, heq, hinv_wind, hchart_all⟩ := hFoliated
      refine ⟨fun p => negPhase '' leaf (negPhase p), ?_, ?_, ?_, ?_⟩
      · intro p; exact ⟨negPhase p, hself (negPhase p), by ext : 1; exact Prod.ext (neg_neg _) (neg_neg _)⟩
      · intro p q ⟨r, hr, hreq⟩
        have hnq : negPhase q = r := by rw [← hreq]; ext : 1; exact Prod.ext (neg_neg _) (neg_neg _)
        dsimp only; rw [hnq, heq (negPhase p) r hr]
      · intro p; constructor
        · ext x; simp only [mem_image, T', Homeomorph.trans_apply]
          constructor
          · rintro ⟨_, ⟨r, hr, rfl⟩, rfl⟩
            have hin : negPhase (negPhase r) = r := by ext : 1; exact Prod.ext (neg_neg _) (neg_neg _)
            rw [hin]
            exact ⟨T r, (hinv_wind (negPhase p)).1 ▸ ⟨r, hr, rfl⟩, rfl⟩
          · rintro ⟨y, hy, rfl⟩
            rw [← (hinv_wind (negPhase p)).1] at hy
            rcases hy with ⟨r, hr, rfl⟩
            refine ⟨negPhase r, ⟨r, hr, rfl⟩, ?_⟩
            have hin : negPhase (negPhase r) = r := by ext : 1; exact Prod.ext (neg_neg _) (neg_neg _)
            rw [hin]
        · obtain ⟨e, he_emb, he_range, a, ha_cont, ha_shift, ha_coe⟩ := (hinv_wind (negPhase p)).2
          refine ⟨fun u => negPhase (e (negCircle u)),
            (negPhase.isEmbedding.comp he_emb).comp negCircle.isEmbedding, ?_,
            fun t => -a (-t), (ha_cont.comp continuous_neg).neg, fun t => ?_, fun t => ?_⟩
          · ext x; simp only [mem_range, mem_image]; constructor
            · rintro ⟨u, rfl⟩; exact ⟨e (negCircle u), he_range ▸ mem_range_self _, rfl⟩
            · rintro ⟨y, hy, rfl⟩; rw [← he_range] at hy; rcases hy with ⟨u, rfl⟩
              exact ⟨-u, by simp [negCircle]⟩
          · have h1 : -(t + 1) + 1 = -t := by ring
            have h2 := ha_shift (-(t + 1))
            rw [h1] at h2; linarith
          · change ((-a (-t) : ℝ) : BoundaryCircle) = (negPhase (e (negCircle (t : BoundaryCircle)))).first
            rw [QuotientAddGroup.mk_neg, ha_coe (-t), hnegP1, hnegC, QuotientAddGroup.mk_neg]
      · intro p
        obtain ⟨U, hU_open, hpU, chart, hchart⟩ := hchart_all (negPhase p)
        refine ⟨negPhase '' U, negPhase.isOpenMap U hU_open, ⟨negPhase p, hpU, by ext : 1; exact Prod.ext (neg_neg _) (neg_neg _)⟩, ?_⟩
        let eU : ↥U ≃ₜ ↥(negPhase '' U) :=
          { toFun := fun x => ⟨negPhase x.1, ⟨x.1, x.2, rfl⟩⟩
            invFun := fun y => ⟨negPhase y.1, by rcases y.2 with ⟨x, hx, heq⟩; rw [← heq]; simpa [negPhase] using hx⟩
            left_inv := fun x => Subtype.ext (by ext : 1; exact Prod.ext (neg_neg _) (neg_neg _))
            right_inv := fun y => Subtype.ext (by ext : 1; exact Prod.ext (neg_neg _) (neg_neg _))
            continuous_toFun := Continuous.subtype_mk (negPhase.continuous.comp continuous_subtype_val) (fun x => ⟨x.1, x.2, rfl⟩)
            continuous_invFun := Continuous.subtype_mk (negPhase.continuous.comp continuous_subtype_val)
              (fun y => by rcases y.2 with ⟨x, hx, heq⟩; change negPhase y.1 ∈ U; rw [← heq]; simpa [negPhase] using hx) }
        refine ⟨chart.trans eU, fun x y t => ?_⟩
        change negPhase (chart (y, t)).1 ∈ negPhase '' leaf (negPhase (negPhase (chart (x, t)).1))
        have hin : negPhase (negPhase (chart (x, t)).1) = (chart (x, t)).1 := by ext : 1; exact Prod.ext (neg_neg _) (neg_neg _)
        rw [hin]
        exact ⟨(chart (y, t)).1, hchart x y t, rfl⟩
    exact ⟨γ', T', hReg', hBill', hFol', hW0'⟩

/-! ### Part 3: Petty Minimal-Perimeter `SL(2, ℝ)` Position + Constant-Speed Reparametrization -/

/-- Upper-triangular `SL(2, ℝ)` matrix `U(t, b) = !![e^t, b; 0, e^{-t}]`. -/
noncomputable def slMat (t b : ℝ) : Matrix (Fin 2) (Fin 2) ℝ :=
  !![Real.exp t, b; 0, Real.exp (-t)]

lemma slMat_det (t b : ℝ) : (slMat t b).det = 1 := by
  simp only [slMat, Matrix.det_fin_two, Matrix.of_apply, Matrix.cons_val', Matrix.cons_val_zero,
    Matrix.cons_val_one, mul_zero, sub_zero, ← Real.exp_add, add_neg_cancel, Real.exp_zero]

lemma slMat_apply_deriv (t b : ℝ) (v : Plane) :
    applyMat (slMat t b) v = mkPlane (Real.exp t * v 0 + b * v 1) (Real.exp (-t) * v 1) := by
  apply plane_ext <;> simp [applyMat, slMat]

/-- Coercive Petty minimization over `U(t, b) ∈ SL(2, ℝ)`: produces `A₀ ∈ SL(2, ℝ)` whose
transformed curve `g₁ = applyMat A₀ ∘ g` satisfies the two Petty equilibrium identities! -/
lemma exists_petty_sl2 (hCompact : IsCompact K) (hConvex : Convex ℝ K)
    (hOrigin : (0 : Plane) ∈ interior K)
    (γ : BoundaryParametrization K) (hRegular : IsRegularC2 γ) :
    ∃ A₀ : Matrix (Fin 2) (Fin 2) ℝ, A₀.det = 1 ∧
      let g₁ : ℝ → Plane := fun s => applyMat A₀ (boundaryLift γ s)
      (∫ s in (0:ℝ)..1, (deriv g₁ s 0 ^ 2 - deriv g₁ s 1 ^ 2) / ‖deriv g₁ s‖) = 0 ∧
      (∫ s in (0:ℝ)..1, (deriv g₁ s 0 * deriv g₁ s 1) / ‖deriv g₁ s‖) = 0 := by
  obtain ⟨r_in, _, hr_in, _, hball, _, _, _, _, hmem_fr, hnorm_bd, _⟩ :=
    gauge_body_props hCompact hConvex hOrigin
  set g := boundaryLift γ
  have hg1 : ContDiff ℝ 1 (deriv g) := contDiff_deriv_two hRegular.1
  have hg'_cont : Continuous (deriv g) := hg1.continuous
  have hg_per : Function.Periodic g 1 := boundaryLift_periodic γ
  -- Uniform lower bound on ‖deriv g s‖ over s ∈ [0, 1]
  have hnorm_g'_pos : ∀ s, 0 < ‖deriv g s‖ := fun s => norm_pos_iff.mpr (hRegular.2 s)
  -- Coercivity: for any w : Plane, 2 * r_in * ‖w‖ ≤ ∫_0^1 |inner w (deriv g s)| ds!
  have hcoerc : ∀ w : Plane, 2 * r_in * ‖w‖ ≤ ∫ s in (0:ℝ)..1, |inner ℝ w (deriv g s)| := by
    intro w
    by_cases hw : w = 0
    · rw [hw, norm_zero, mul_zero]
      exact intervalIntegral.integral_nonneg (by norm_num) fun _ _ => abs_nonneg _
    · have hw_pos : 0 < ‖w‖ := norm_pos_iff.mpr hw
      have hgp_pos : 0 < gauge K w := by
        by_contra hle; push Not at hle
        have hg0 : gauge K w = 0 := le_antisymm hle (gauge_nonneg w)
        obtain ⟨R_out, hR_out, hge⟩ : ∃ R > 0, ‖w‖ / R ≤ gauge K w := by
          obtain ⟨_, R, _, hR, _, _, _, _, _, _, hb, _⟩ := gauge_body_props hCompact hConvex hOrigin
          exact ⟨R, hR, (hb w).1⟩
        have hpos : 0 < ‖w‖ / R_out := div_pos hw_pos hR_out
        linarith
      have hgn_pos : 0 < gauge K (-w) := by
        by_contra hle; push Not at hle
        have hg0 : gauge K (-w) = 0 := le_antisymm hle (gauge_nonneg (-w))
        obtain ⟨_, R, _, hR, _, _, _, _, _, _, hb, _⟩ := gauge_body_props hCompact hConvex hOrigin
        have hpos : 0 < ‖-w‖ / R := div_pos (by rwa [norm_neg]) hR
        linarith [(hb (-w)).1]
      have hmem1 : (gauge K w)⁻¹ • w ∈ frontier K := by
        rw [hmem_fr, gauge_smul_of_nonneg (inv_nonneg.mpr hgp_pos.le), smul_eq_mul, inv_mul_cancel₀ hgp_pos.ne']
      have hmem2 : (gauge K (-w))⁻¹ • (-w) ∈ frontier K := by
        rw [hmem_fr, gauge_smul_of_nonneg (inv_nonneg.mpr hgn_pos.le), smul_eq_mul, inv_mul_cancel₀ hgn_pos.ne']
      have hfind : ∀ x ∈ frontier K, ∃ s ∈ Icc (0:ℝ) 1, g s = x := fun x hx => by
        obtain ⟨u, hu⟩ := γ.surjective ⟨x, hx⟩
        obtain ⟨s0, rfl⟩ := QuotientAddGroup.mk_surjective u
        refine ⟨Int.fract s0, ⟨Int.fract_nonneg s0, (Int.fract_lt_one s0).le⟩, ?_⟩
        have hcoe : ((Int.fract s0 : ℝ) : BoundaryCircle) = (s0 : BoundaryCircle) :=
          (coe_addCircle_eq_iff (Int.fract s0) s0).mpr ⟨-⌊s0⌋, by rw [Int.fract]; push_cast; ring⟩
        change (γ ((Int.fract s0 : ℝ) : BoundaryCircle)).1 = x
        rw [hcoe, hu]
      obtain ⟨s1, hs1, hgs1⟩ := hfind _ hmem1
      obtain ⟨s2, hs2, hgs2⟩ := hfind _ hmem2
      have hnorm_fr : ∀ x ∈ frontier K, r_in ≤ ‖x‖ := fun x hx => by
        have hgx := (hmem_fr x).mp hx
        have hle := (hnorm_bd x).2
        rw [hgx] at hle
        exact (one_le_div hr_in).mp hle
      have hi1 : r_in * ‖w‖ ≤ inner ℝ w (g s1) := by
        rw [hgs1, real_inner_smul_right, real_inner_self_eq_norm_sq]
        have hnr := hnorm_fr _ hmem1
        rw [norm_smul, Real.norm_of_nonneg (inv_nonneg.mpr hgp_pos.le)] at hnr
        calc r_in * ‖w‖ ≤ ((gauge K w)⁻¹ * ‖w‖) * ‖w‖ := mul_le_mul_of_nonneg_right hnr hw_pos.le
          _ = (gauge K w)⁻¹ * ‖w‖ ^ 2 := by ring
      have hi2 : inner ℝ w (g s2) ≤ -(r_in * ‖w‖) := by
        rw [hgs2, real_inner_smul_right, inner_neg_right, real_inner_self_eq_norm_sq]
        have hnr := hnorm_fr _ hmem2
        rw [norm_smul, norm_neg, Real.norm_of_nonneg (inv_nonneg.mpr hgn_pos.le)] at hnr
        have : r_in * ‖w‖ ≤ (gauge K (-w))⁻¹ * ‖w‖ ^ 2 := by
          calc r_in * ‖w‖ ≤ ((gauge K (-w))⁻¹ * ‖w‖) * ‖w‖ := mul_le_mul_of_nonneg_right hnr hw_pos.le
            _ = (gauge K (-w))⁻¹ * ‖w‖ ^ 2 := by ring
        linarith
      have hftc : ∫ s in s2..s1, inner ℝ w (deriv g s) = inner ℝ w (g s1) - inner ℝ w (g s2) :=
        intervalIntegral.integral_eq_sub_of_hasDerivAt
          (fun s _ => ((hasDerivAt_const s w).inner ℝ ((hRegular.1.differentiable (by norm_num) s).hasDerivAt)).congr_deriv (by simp [g]))
          ((continuous_const.inner hg'_cont).intervalIntegrable s2 s1)
      have hcont_abs : Continuous (fun s => |inner ℝ w (deriv g s)|) := (continuous_const.inner hg'_cont).abs
      have hsub_le : |∫ s in s2..s1, inner ℝ w (deriv g s)| ≤ ∫ s in (0:ℝ)..1, |inner ℝ w (deriv g s)| := by
        rcases le_total s2 s1 with h21 | h12
        · calc |∫ s in s2..s1, inner ℝ w (deriv g s)|
              ≤ ∫ s in s2..s1, |inner ℝ w (deriv g s)| :=
                intervalIntegral.abs_integral_le_integral_abs h21
            _ ≤ ∫ s in (0:ℝ)..1, |inner ℝ w (deriv g s)| := by
                rw [intervalIntegral.integral_of_le h21, intervalIntegral.integral_of_le (by norm_num)]
                exact setIntegral_mono_set (hcont_abs.integrableOn_Icc.mono_set Ioc_subset_Icc_self)
                  (Eventually.of_forall fun _ => abs_nonneg _)
                  (Eventually.of_forall fun x hx => ⟨lt_of_le_of_lt hs2.1 hx.1, hx.2.trans hs1.2⟩)
        · rw [intervalIntegral.integral_symm, abs_neg]
          calc |∫ s in s1..s2, inner ℝ w (deriv g s)|
              ≤ ∫ s in s1..s2, |inner ℝ w (deriv g s)| :=
                intervalIntegral.abs_integral_le_integral_abs h12
            _ ≤ ∫ s in (0:ℝ)..1, |inner ℝ w (deriv g s)| := by
                rw [intervalIntegral.integral_of_le h12, intervalIntegral.integral_of_le (by norm_num)]
                exact setIntegral_mono_set (hcont_abs.integrableOn_Icc.mono_set Ioc_subset_Icc_self)
                  (Eventually.of_forall fun _ => abs_nonneg _)
                  (Eventually.of_forall fun x hx => ⟨lt_of_le_of_lt hs1.1 hx.1, hx.2.trans hs2.2⟩)
      rw [hftc] at hsub_le
      have hdiff_ge : 2 * r_in * ‖w‖ ≤ inner ℝ w (g s1) - inner ℝ w (g s2) := by linarith
      exact hdiff_ge.trans ((le_abs_self _).trans hsub_le)
  -- Energy functional E(t, b) = ∫_0^1 ‖applyMat (slMat t b) (deriv g s)‖ ds
  let E : ℝ × ℝ → ℝ := fun q => ∫ s in (0:ℝ)..1, ‖applyMat (slMat q.1 q.2) (deriv g s)‖
  have hE_cont : Continuous E := by
    have hcont_f : Continuous (fun p : (ℝ × ℝ) × ℝ => ‖applyMat (slMat p.1.1 p.1.2) (deriv g p.2)‖) := by
      have h0 : Continuous (fun p : (ℝ × ℝ) × ℝ => Real.exp p.1.1 * deriv g p.2 0 + p.1.2 * deriv g p.2 1) :=
        ((Real.continuous_exp.comp (continuous_fst.comp continuous_fst)).mul
          ((EuclideanSpace.proj 0).continuous.comp (hg'_cont.comp continuous_snd))).add
        ((continuous_snd.comp continuous_fst).mul
          ((EuclideanSpace.proj 1).continuous.comp (hg'_cont.comp continuous_snd)))
      have h1 : Continuous (fun p : (ℝ × ℝ) × ℝ => Real.exp (-p.1.1) * deriv g p.2 1) :=
        (Real.continuous_exp.comp (continuous_fst.comp continuous_fst).neg).mul
          ((EuclideanSpace.proj 1).continuous.comp (hg'_cont.comp continuous_snd))
      have heq : (fun p : (ℝ × ℝ) × ℝ => ‖applyMat (slMat p.1.1 p.1.2) (deriv g p.2)‖) =
          fun p => Real.sqrt ((Real.exp p.1.1 * deriv g p.2 0 + p.1.2 * deriv g p.2 1) ^ 2 +
            (Real.exp (-p.1.1) * deriv g p.2 1) ^ 2) := by
        funext p
        rw [← Real.sqrt_sq (norm_nonneg _), norm_sq_plane, slMat_apply_deriv]; simp
      rw [heq]; exact Real.continuous_sqrt.comp ((h0.pow 2).add (h1.pow 2))
    rw [Metric.continuous_iff]; intro q0 ε hε
    -- Uniform continuity on compact closedBall q0 1 × [0, 1]
    have hcomp : IsCompact (Metric.closedBall q0 1 ×ˢ Icc (0:ℝ) 1) :=
      (isCompact_closedBall q0 1).prod isCompact_Icc
    have huc := hcomp.uniformContinuousOn_of_continuous hcont_f.continuousOn
    rw [Metric.uniformContinuousOn_iff] at huc
    obtain ⟨δ, hδ, hδ_uc⟩ := huc (ε / 2) (half_pos hε)
    refine ⟨min δ 1, lt_min hδ one_pos, fun q hq => ?_⟩
    have hq_cl : q ∈ Metric.closedBall q0 1 := Metric.ball_subset_closedBall (lt_of_lt_of_le hq (min_le_right _ _))
    have hq0_cl : q0 ∈ Metric.closedBall q0 1 := Metric.mem_closedBall_self zero_le_one
    have hint : ∀ r : ℝ × ℝ, IntervalIntegrable (fun s => ‖applyMat (slMat r.1 r.2) (deriv g s)‖) volume 0 1 :=
      fun r => ((applyMatCLM (slMat r.1 r.2)).continuous.comp hg'_cont).norm.intervalIntegrable 0 1
    rw [Real.dist_eq]
    dsimp only [E]
    rw [← intervalIntegral.integral_sub (hint q) (hint q0)]
    calc |∫ s in (0:ℝ)..1, (‖applyMat (slMat q.1 q.2) (deriv g s)‖ - ‖applyMat (slMat q0.1 q0.2) (deriv g s)‖)|
        ≤ ∫ s in (0:ℝ)..1, |‖applyMat (slMat q.1 q.2) (deriv g s)‖ - ‖applyMat (slMat q0.1 q0.2) (deriv g s)‖| :=
          intervalIntegral.abs_integral_le_integral_abs (by norm_num)
      _ ≤ ∫ _ in (0:ℝ)..1, (ε / 2) := by
          apply intervalIntegral.integral_mono_on (by norm_num)
            ((((applyMatCLM (slMat q.1 q.2)).continuous.comp hg'_cont).norm.sub
              ((applyMatCLM (slMat q0.1 q0.2)).continuous.comp hg'_cont).norm).abs.intervalIntegrable 0 1)
            (intervalIntegrable_const (μ := volume))
          intro s hs
          have hdist : dist (q, s) (q0, s) < δ := by
            rw [Prod.dist_eq, dist_self, max_eq_left dist_nonneg]; exact lt_of_lt_of_le hq (min_le_left _ _)
          exact (hδ_uc (q, s) ⟨hq_cl, hs⟩ (q0, s) ⟨hq0_cl, hs⟩ hdist).le
      _ < ε := by simp; linarith
  -- Coercive lower bounds on E(t, b)
  have hE_ge1 : ∀ t b : ℝ, 2 * r_in * Real.sqrt (Real.exp (2 * t) + b ^ 2) ≤ E (t, b) := fun t b => by
    set w := mkPlane (Real.exp t) b
    have hw_norm : ‖w‖ = Real.sqrt (Real.exp (2 * t) + b ^ 2) := by
      rw [← Real.sqrt_sq (norm_nonneg w), norm_sq_plane]
      simp [w, sq, ← Real.exp_add, ← two_mul]
    rw [← hw_norm]
    calc 2 * r_in * ‖w‖ ≤ ∫ s in (0:ℝ)..1, |inner ℝ w (deriv g s)| := hcoerc w
      _ ≤ E (t, b) := by
        apply intervalIntegral.integral_mono_on (by norm_num)
          ((continuous_const.inner hg'_cont).abs.intervalIntegrable 0 1)
          (((applyMatCLM (slMat t b)).continuous.comp hg'_cont).norm.intervalIntegrable 0 1)
        intro s _
        change |inner ℝ w (deriv g s)| ≤ ‖applyMat (slMat t b) (deriv g s)‖
        have h0 : inner ℝ w (deriv g s) = applyMat (slMat t b) (deriv g s) 0 := by
          rw [inner_plane, applyMat_zero]; simp [w, slMat]
        rw [h0]
        have hsq : (applyMat (slMat t b) (deriv g s) 0) ^ 2 ≤ ‖applyMat (slMat t b) (deriv g s)‖ ^ 2 := by
          rw [norm_sq_plane]; linarith [sq_nonneg (applyMat (slMat t b) (deriv g s) 1)]
        nlinarith [abs_nonneg (applyMat (slMat t b) (deriv g s) 0), norm_nonneg (applyMat (slMat t b) (deriv g s)),
          sq_abs (applyMat (slMat t b) (deriv g s) 0)]
  have hE_ge2 : ∀ t b : ℝ, 2 * r_in * Real.exp (-t) ≤ E (t, b) := fun t b => by
    set w := mkPlane 0 (Real.exp (-t))
    have hw_norm : ‖w‖ = Real.exp (-t) := by
      rw [← Real.sqrt_sq (norm_nonneg w), norm_sq_plane]
      simp [w, Real.sqrt_sq (Real.exp_pos _).le]
    rw [← hw_norm]
    calc 2 * r_in * ‖w‖ ≤ ∫ s in (0:ℝ)..1, |inner ℝ w (deriv g s)| := hcoerc w
      _ ≤ E (t, b) := by
        apply intervalIntegral.integral_mono_on (by norm_num)
          ((continuous_const.inner hg'_cont).abs.intervalIntegrable 0 1)
          (((applyMatCLM (slMat t b)).continuous.comp hg'_cont).norm.intervalIntegrable 0 1)
        intro s _
        change |inner ℝ w (deriv g s)| ≤ ‖applyMat (slMat t b) (deriv g s)‖
        have h1 : inner ℝ w (deriv g s) = applyMat (slMat t b) (deriv g s) 1 := by
          rw [inner_plane, applyMat_one]; simp [w, slMat]
        rw [h1]
        have hsq : (applyMat (slMat t b) (deriv g s) 1) ^ 2 ≤ ‖applyMat (slMat t b) (deriv g s)‖ ^ 2 := by
          rw [norm_sq_plane]; linarith [sq_nonneg (applyMat (slMat t b) (deriv g s) 0)]
        nlinarith [abs_nonneg (applyMat (slMat t b) (deriv g s) 1), norm_nonneg (applyMat (slMat t b) (deriv g s)),
          sq_abs (applyMat (slMat t b) (deriv g s) 1)]
  -- Global minimizer on compact box [-log M, log M] × [-M, M]
  set M := max (E (0, 0) / (2 * r_in)) 1 + 1
  have hM_gt1 : 1 < M := by linarith [le_max_right (E (0, 0) / (2 * r_in)) 1]
  have hM_pos : 0 < M := by linarith
  have hlogM_pos : 0 < Real.log M := Real.log_pos hM_gt1
  let Box : Set (ℝ × ℝ) := Icc (-Real.log M) (Real.log M) ×ˢ Icc (-M) M
  have hBox_comp : IsCompact Box := isCompact_Icc.prod isCompact_Icc
  have h0_Box : ((0 : ℝ), (0 : ℝ)) ∈ Box := ⟨⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩⟩
  obtain ⟨q0, hq0_Box, hq0_min⟩ := hBox_comp.exists_isMinOn ⟨(0, 0), h0_Box⟩ hE_cont.continuousOn
  have hq0_global : ∀ q : ℝ × ℝ, E q0 ≤ E q := fun q => by
    by_cases hq : q ∈ Box
    · exact hq0_min hq
    · have hle0 : E q0 ≤ E (0, 0) := hq0_min h0_Box
      by_contra hlt; push Not at hlt
      have hlt0 : E q < E (0, 0) := lt_of_lt_of_le hlt hle0
      have hbd1 : Real.sqrt (Real.exp (2 * q.1) + q.2 ^ 2) < M := by
        have h1 := hE_ge1 q.1 q.2
        have h2 : Real.sqrt (Real.exp (2 * q.1) + q.2 ^ 2) < E (0, 0) / (2 * r_in) :=
          (lt_div_iff₀' (by positivity : 0 < 2 * r_in)).mpr (by linarith)
        linarith [le_max_left (E (0, 0) / (2 * r_in)) 1]
      have hbd2 : Real.exp (-q.1) < M := by
        have h1 := hE_ge2 q.1 q.2
        have h2 : Real.exp (-q.1) < E (0, 0) / (2 * r_in) :=
          (lt_div_iff₀' (by positivity : 0 < 2 * r_in)).mpr (by linarith)
        linarith [le_max_left (E (0, 0) / (2 * r_in)) 1]
      have hexp_le : Real.exp q.1 < M := by
        have h1 : Real.exp q.1 ≤ Real.sqrt (Real.exp (2 * q.1) + q.2 ^ 2) := by
          rw [← Real.sqrt_sq (Real.exp_pos q.1).le]
          apply Real.sqrt_le_sqrt
          rw [sq, ← Real.exp_add, ← two_mul]; linarith [sq_nonneg q.2]
        linarith
      have hb_le : |q.2| < M := by
        have h1 : |q.2| ≤ Real.sqrt (Real.exp (2 * q.1) + q.2 ^ 2) := by
          rw [← Real.sqrt_sq_eq_abs]
          apply Real.sqrt_le_sqrt; linarith [Real.exp_pos (2 * q.1)]
        linarith
      have hq1_le : q.1 ≤ Real.log M := (Real.lt_log_iff_exp_lt hM_pos).mpr hexp_le |>.le
      have hq1_ge : -Real.log M ≤ q.1 := by
        have hneg : -q.1 < Real.log M := (Real.lt_log_iff_exp_lt hM_pos).mpr hbd2
        linarith
      exact hq ⟨⟨hq1_ge, hq1_le⟩, abs_le.mp hb_le.le⟩
  -- Set A₀ = slMat q0.1 q0.2 and g₁ = applyMat A₀ ∘ g; differentiate along the two SL(2) 1-parameter subgroups!
  set A₀ := slMat q0.1 q0.2
  have hA₀_det : A₀.det = 1 := slMat_det q0.1 q0.2
  let g₁ : ℝ → Plane := fun s => applyMat A₀ (g s)
  have hg₁_deriv : ∀ s, deriv g₁ s = applyMat A₀ (deriv g s) := fun s =>
    ((applyMatCLM A₀).hasFDerivAt.comp_hasDerivAt s ((hRegular.1.differentiable (by norm_num) s).hasDerivAt)).deriv
  have hg₁'_cont : Continuous (deriv g₁) := by
    have heq : deriv g₁ = fun s => applyMat A₀ (deriv g s) := funext hg₁_deriv
    rw [heq]; exact (applyMatCLM A₀).continuous.comp hg'_cont
  have hg₁'_ne : ∀ s, deriv g₁ s ≠ 0 := fun s h0 => by
    rw [hg₁_deriv s] at h0
    have hzero : applyMat A₀ 0 = 0 := (applyMatCLM A₀).map_zero
    exact hRegular.2 s ((applyMatCLE A₀ (by rw [hA₀_det]; exact one_ne_zero)).injective (h0.trans hzero.symm))
  -- Uniform positive lower bound c_min > 0 and upper bound c_max on ‖deriv g₁ s‖ for s ∈ [0, 1]
  obtain ⟨smin, _, hsmin⟩ := isCompact_Icc.exists_isMinOn (nonempty_Icc.mpr (by norm_num : (0:ℝ) ≤ 1))
    hg₁'_cont.norm.continuousOn
  obtain ⟨smax, _, hsmax⟩ := isCompact_Icc.exists_isMaxOn (nonempty_Icc.mpr (by norm_num : (0:ℝ) ≤ 1))
    hg₁'_cont.norm.continuousOn
  have hcmin_pos : 0 < ‖deriv g₁ smin‖ := norm_pos_iff.mpr (hg₁'_ne smin)
  -- Variation 1: ε ↦ E (q0.1 + ε, e^ε * q0.2) = ∫_0^1 √(e^{2ε} v0^2 + e^{-2ε} v1^2) ds
  have hvar1 : (∫ s in (0:ℝ)..1, (deriv g₁ s 0 ^ 2 - deriv g₁ s 1 ^ 2) / ‖deriv g₁ s‖) = 0 := by
    let F1 : ℝ → ℝ → ℝ := fun ε s => Real.sqrt (Real.exp (2 * ε) * deriv g₁ s 0 ^ 2 + Real.exp (-2 * ε) * deriv g₁ s 1 ^ 2)
    let F1' : ℝ → ℝ → ℝ := fun ε s =>
      (Real.exp (2 * ε) * deriv g₁ s 0 ^ 2 - Real.exp (-2 * ε) * deriv g₁ s 1 ^ 2) / F1 ε s
    have hF1_eq_E : ∀ ε, (∫ s in (0:ℝ)..1, F1 ε s) = E (q0.1 + ε, Real.exp ε * q0.2) := fun ε => by
      refine intervalIntegral.integral_congr fun s _ => ?_
      dsimp only [F1, A₀]
      rw [← Real.sqrt_sq (norm_nonneg _), norm_sq_plane, slMat_apply_deriv, hg₁_deriv s]
      dsimp only [A₀]
      simp only [mkPlane_zero, mkPlane_one, applyMat_zero, applyMat_one, slMat, Matrix.of_apply,
        Matrix.cons_val', Matrix.cons_val_zero, Matrix.cons_val_one, zero_mul, zero_add]
      congr 1
      have h1 : Real.exp (q0.1 + ε) * deriv g s 0 + Real.exp ε * q0.2 * deriv g s 1 =
          Real.exp ε * (Real.exp q0.1 * deriv g s 0 + q0.2 * deriv g s 1) := by
        rw [Real.exp_add]; ring
      have h2 : Real.exp (-(q0.1 + ε)) * deriv g s 1 = Real.exp (-ε) * (Real.exp (-q0.1) * deriv g s 1) := by
        rw [neg_add, Real.exp_add]; ring
      have hsq1 : Real.exp ε ^ 2 = Real.exp (2 * ε) := by rw [sq, ← Real.exp_add, two_mul]
      have hsq2 : Real.exp (-ε) ^ 2 = Real.exp (-2 * ε) := by
        rw [sq, ← Real.exp_add]; congr 1; ring
      rw [h1, h2]
      repeat rw [mul_pow]
      rw [hsq1, hsq2]
    have hF1_pos : ∀ ε ∈ Icc (-1 : ℝ) 1, ∀ s ∈ Icc (0:ℝ) 1,
        Real.exp (-1) * ‖deriv g₁ smin‖ ≤ F1 ε s := fun ε hε s hs => by
      have he1 : Real.exp (-2) ≤ Real.exp (2 * ε) := Real.exp_le_exp.mpr (by linarith [hε.1])
      have he2 : Real.exp (-2) ≤ Real.exp (-2 * ε) := Real.exp_le_exp.mpr (by linarith [hε.2])
      have hsq_ge : (Real.exp (-1) * ‖deriv g₁ smin‖) ^ 2 ≤
          Real.exp (2 * ε) * deriv g₁ s 0 ^ 2 + Real.exp (-2 * ε) * deriv g₁ s 1 ^ 2 := by
        have hns : ‖deriv g₁ smin‖ ^ 2 ≤ deriv g₁ s 0 ^ 2 + deriv g₁ s 1 ^ 2 := by
          rw [← norm_sq_plane]; exact pow_le_pow_left₀ hcmin_pos.le (hsmin hs) 2
        have hesq : Real.exp (-1) ^ 2 = Real.exp (-2) := by rw [sq, ← Real.exp_add]; norm_num
        rw [mul_pow, hesq]
        calc Real.exp (-2) * ‖deriv g₁ smin‖ ^ 2
            ≤ Real.exp (-2) * (deriv g₁ s 0 ^ 2 + deriv g₁ s 1 ^ 2) :=
              mul_le_mul_of_nonneg_left hns (Real.exp_pos _).le
          _ = Real.exp (-2) * deriv g₁ s 0 ^ 2 + Real.exp (-2) * deriv g₁ s 1 ^ 2 := by ring
          _ ≤ Real.exp (2 * ε) * deriv g₁ s 0 ^ 2 + Real.exp (-2 * ε) * deriv g₁ s 1 ^ 2 :=
              add_le_add (mul_le_mul_of_nonneg_right he1 (sq_nonneg _))
                (mul_le_mul_of_nonneg_right he2 (sq_nonneg _))
      calc Real.exp (-1) * ‖deriv g₁ smin‖ = Real.sqrt ((Real.exp (-1) * ‖deriv g₁ smin‖) ^ 2) :=
            (Real.sqrt_sq (mul_nonneg (Real.exp_pos _).le hcmin_pos.le)).symm
        _ ≤ F1 ε s := Real.sqrt_le_sqrt hsq_ge
    have hF1_deriv : ∀ s ∈ Icc (0:ℝ) 1, ∀ ε ∈ Icc (-1 : ℝ) 1, HasDerivAt (fun x => F1 x s) (F1' ε s) ε := by
      intro s hs ε hε
      have hpos : 0 < Real.exp (2 * ε) * deriv g₁ s 0 ^ 2 + Real.exp (-2 * ε) * deriv g₁ s 1 ^ 2 := by
        have hlb := hF1_pos ε hε s hs
        have hlb_pos : 0 < Real.exp (-1) * ‖deriv g₁ smin‖ := mul_pos (Real.exp_pos _) hcmin_pos
        by_contra hle; push Not at hle
        rw [show F1 ε s = 0 from Real.sqrt_eq_zero_of_nonpos hle] at hlb; linarith
      have hd1 : HasDerivAt (fun x => Real.exp (2 * x) * deriv g₁ s 0 ^ 2)
          (2 * Real.exp (2 * ε) * deriv g₁ s 0 ^ 2) ε :=
        (((hasDerivAt_id ε).const_mul (2 : ℝ)).exp.mul_const (deriv g₁ s 0 ^ 2)).congr_deriv (by dsimp only [id_eq]; ring)
      have hd2 : HasDerivAt (fun x => Real.exp (-2 * x) * deriv g₁ s 1 ^ 2)
          (-2 * Real.exp (-2 * ε) * deriv g₁ s 1 ^ 2) ε :=
        (((hasDerivAt_id ε).const_mul (-2 : ℝ)).exp.mul_const (deriv g₁ s 1 ^ 2)).congr_deriv (by dsimp only [id_eq]; ring)
      have hsq := (hd1.add hd2).sqrt hpos.ne'
      refine hsq.congr_deriv ?_
      dsimp only [F1', F1, Pi.add_apply]; ring
    have hF1'_bd : ∀ s ∈ Icc (0:ℝ) 1, ∀ ε ∈ Icc (-1 : ℝ) 1,
        ‖F1' ε s‖ ≤ (Real.exp 2 * ‖deriv g₁ smax‖ ^ 2) / (Real.exp (-1) * ‖deriv g₁ smin‖) := by
      intro s hs ε hε
      rw [Real.norm_eq_abs]; dsimp only [F1']
      have hden_ge := hF1_pos ε hε s hs
      have hden_pos : 0 < Real.exp (-1) * ‖deriv g₁ smin‖ := mul_pos (Real.exp_pos _) hcmin_pos
      have hnum_le : |Real.exp (2 * ε) * deriv g₁ s 0 ^ 2 - Real.exp (-2 * ε) * deriv g₁ s 1 ^ 2| ≤
          Real.exp 2 * ‖deriv g₁ smax‖ ^ 2 := by
        have he1 : Real.exp (2 * ε) ≤ Real.exp 2 := Real.exp_le_exp.mpr (by linarith [hε.2])
        have he2 : Real.exp (-2 * ε) ≤ Real.exp 2 := Real.exp_le_exp.mpr (by linarith [hε.1])
        have ha : Real.exp (2 * ε) * deriv g₁ s 0 ^ 2 ≥ 0 := by positivity
        have hb : Real.exp (-2 * ε) * deriv g₁ s 1 ^ 2 ≥ 0 := by positivity
        have hsum : Real.exp (2 * ε) * deriv g₁ s 0 ^ 2 + Real.exp (-2 * ε) * deriv g₁ s 1 ^ 2 ≤
            Real.exp 2 * ‖deriv g₁ smax‖ ^ 2 := by
          have hns : deriv g₁ s 0 ^ 2 + deriv g₁ s 1 ^ 2 ≤ ‖deriv g₁ smax‖ ^ 2 := by
            rw [← norm_sq_plane]; exact pow_le_pow_left₀ (norm_nonneg _) (hsmax hs) 2
          calc Real.exp (2 * ε) * deriv g₁ s 0 ^ 2 + Real.exp (-2 * ε) * deriv g₁ s 1 ^ 2
              ≤ Real.exp 2 * deriv g₁ s 0 ^ 2 + Real.exp 2 * deriv g₁ s 1 ^ 2 :=
                add_le_add (mul_le_mul_of_nonneg_right he1 (sq_nonneg _))
                  (mul_le_mul_of_nonneg_right he2 (sq_nonneg _))
            _ = Real.exp 2 * (deriv g₁ s 0 ^ 2 + deriv g₁ s 1 ^ 2) := by ring
            _ ≤ Real.exp 2 * ‖deriv g₁ smax‖ ^ 2 := mul_le_mul_of_nonneg_left hns (Real.exp_pos _).le
        rw [abs_le]; exact ⟨by linarith, by linarith⟩
      rw [abs_div, abs_of_pos (lt_of_lt_of_le hden_pos hden_ge)]
      exact div_le_div₀ (by positivity) hnum_le hden_pos hden_ge
    have hF1_cont_s : ∀ ε, Continuous (F1 ε) := fun ε =>
      Real.continuous_sqrt.comp ((continuous_const.mul (((EuclideanSpace.proj 0).continuous.comp hg₁'_cont).pow 2)).add
        (continuous_const.mul (((EuclideanSpace.proj 1).continuous.comp hg₁'_cont).pow 2)))
    have hF1'0_eq : ∀ s, F1' 0 s = (deriv g₁ s 0 ^ 2 - deriv g₁ s 1 ^ 2) / ‖deriv g₁ s‖ := fun s => by
      dsimp only [F1', F1]
      simp only [mul_zero, Real.exp_zero, one_mul, ← norm_sq_plane, Real.sqrt_sq (norm_nonneg _)]
    have hF1'0_cont : Continuous (F1' 0) := by
      have heq : F1' 0 = fun s => (deriv g₁ s 0 ^ 2 - deriv g₁ s 1 ^ 2) / ‖deriv g₁ s‖ := funext hF1'0_eq
      rw [heq]
      exact ((((EuclideanSpace.proj 0).continuous.comp hg₁'_cont).pow 2).sub
        (((EuclideanSpace.proj 1).continuous.comp hg₁'_cont).pow 2)).div
        hg₁'_cont.norm (fun s => (norm_pos_iff.mpr (hg₁'_ne s)).ne')
    have hLeib := (intervalIntegral.hasDerivAt_integral_of_dominated_loc_of_deriv_le
      (Icc_mem_nhds (by norm_num : (-1 : ℝ) < 0) (by norm_num : (0 : ℝ) < 1))
      (Eventually.of_forall fun ε => (hF1_cont_s ε).aestronglyMeasurable)
      ((hF1_cont_s 0).intervalIntegrable 0 1)
      hF1'0_cont.aestronglyMeasurable
      (Eventually.of_forall fun s hs ε hε => by
        rw [Set.uIoc_of_le (by norm_num : (0:ℝ) ≤ 1)] at hs
        exact hF1'_bd s (Ioc_subset_Icc_self hs) ε hε)
      (intervalIntegrable_const (μ := volume))
      (Eventually.of_forall fun s hs ε hε => by
        rw [Set.uIoc_of_le (by norm_num : (0:ℝ) ≤ 1)] at hs
        exact hF1_deriv s (Ioc_subset_Icc_self hs) ε hε)).2
    have hmin1 : IsLocalMin (fun ε => ∫ s in (0:ℝ)..1, F1 ε s) 0 :=
      Eventually.of_forall fun ε => by
        dsimp only
        rw [hF1_eq_E ε, hF1_eq_E 0]; simp only [add_zero, Real.exp_zero, one_mul]
        exact hq0_global (q0.1 + ε, Real.exp ε * q0.2)
    have h0' : (∫ s in (0:ℝ)..1, F1' 0 s) = 0 := by
      rw [← hLeib.deriv]; exact hmin1.deriv_eq_zero
    rwa [intervalIntegral.integral_congr fun s _ => hF1'0_eq s] at h0'
  -- Variation 2: η ↦ E (q0.1, q0.2 + η * e^{-q0.1}) = ∫_0^1 √((v0 + η v1)^2 + v1^2) ds
  have hvar2 : (∫ s in (0:ℝ)..1, (deriv g₁ s 0 * deriv g₁ s 1) / ‖deriv g₁ s‖) = 0 := by
    let F2 : ℝ → ℝ → ℝ := fun η s => Real.sqrt ((deriv g₁ s 0 + η * deriv g₁ s 1) ^ 2 + deriv g₁ s 1 ^ 2)
    let F2' : ℝ → ℝ → ℝ := fun η s =>
      ((deriv g₁ s 0 + η * deriv g₁ s 1) * deriv g₁ s 1) / F2 η s
    have hF2_eq_E : ∀ η, (∫ s in (0:ℝ)..1, F2 η s) = E (q0.1, q0.2 + η * Real.exp (-q0.1)) := fun η => by
      refine intervalIntegral.integral_congr fun s _ => ?_
      dsimp only [F2]
      rw [← Real.sqrt_sq (norm_nonneg _), norm_sq_plane, slMat_apply_deriv, hg₁_deriv s]
      dsimp only [A₀]
      simp only [mkPlane_zero, mkPlane_one, applyMat_zero, applyMat_one, slMat, Matrix.of_apply,
        Matrix.cons_val', Matrix.cons_val_zero, Matrix.cons_val_one, zero_mul, zero_add]
      congr 1; ring
    -- Elementary bound: for |η| ≤ 1/2, (a + η b)^2 + b^2 ≥ (1/2) (a^2 + b^2)!
    -- Proof: (a + η b)^2 + b^2 - (1/2)(a^2 + b^2) = (1/2)(a + 2η b)^2 + (1/2 - η^2) b^2 ≥ 0 since η^2 ≤ 1/4!
    have hF2_pos : ∀ η ∈ Icc (-1 / 2 : ℝ) (1 / 2), ∀ s ∈ Icc (0:ℝ) 1,
        (1 / 2 : ℝ) * ‖deriv g₁ smin‖ ≤ F2 η s := fun η hη s hs => by
      have hsq_ge : ((1 / 2 : ℝ) * ‖deriv g₁ smin‖) ^ 2 ≤
          (deriv g₁ s 0 + η * deriv g₁ s 1) ^ 2 + deriv g₁ s 1 ^ 2 := by
        have hns : ‖deriv g₁ smin‖ ^ 2 ≤ deriv g₁ s 0 ^ 2 + deriv g₁ s 1 ^ 2 := by
          rw [← norm_sq_plane]; exact pow_le_pow_left₀ hcmin_pos.le (hsmin hs) 2
        have hη2 : η ^ 2 ≤ 1 / 4 := by nlinarith [hη.1, hη.2]
        have hquad : (1 / 2 : ℝ) * (deriv g₁ s 0 ^ 2 + deriv g₁ s 1 ^ 2) ≤
            (deriv g₁ s 0 + η * deriv g₁ s 1) ^ 2 + deriv g₁ s 1 ^ 2 := by
          have hid : (deriv g₁ s 0 + η * deriv g₁ s 1) ^ 2 + deriv g₁ s 1 ^ 2 -
              (1 / 2 : ℝ) * (deriv g₁ s 0 ^ 2 + deriv g₁ s 1 ^ 2) =
              (1 / 2 : ℝ) * (deriv g₁ s 0 + 2 * η * deriv g₁ s 1) ^ 2 +
              (1 / 2 - η ^ 2) * deriv g₁ s 1 ^ 2 := by ring
          nlinarith [sq_nonneg (deriv g₁ s 0 + 2 * η * deriv g₁ s 1), sq_nonneg (deriv g₁ s 1)]
        nlinarith [sq_nonneg ‖deriv g₁ smin‖]
      calc (1 / 2 : ℝ) * ‖deriv g₁ smin‖ = Real.sqrt (((1 / 2 : ℝ) * ‖deriv g₁ smin‖) ^ 2) :=
            (Real.sqrt_sq (by positivity)).symm
        _ ≤ F2 η s := Real.sqrt_le_sqrt hsq_ge
    have hF2_deriv : ∀ s ∈ Icc (0:ℝ) 1, ∀ η ∈ Icc (-1 / 2 : ℝ) (1 / 2), HasDerivAt (fun x => F2 x s) (F2' η s) η := by
      intro s hs η hη
      have hpos : 0 < (deriv g₁ s 0 + η * deriv g₁ s 1) ^ 2 + deriv g₁ s 1 ^ 2 := by
        have hlb := hF2_pos η hη s hs
        by_contra hle; push Not at hle
        rw [show F2 η s = 0 from Real.sqrt_eq_zero_of_nonpos hle] at hlb; linarith
      have hd1 : HasDerivAt (fun x => (deriv g₁ s 0 + x * deriv g₁ s 1) ^ 2 + deriv g₁ s 1 ^ 2)
          (2 * (deriv g₁ s 0 + η * deriv g₁ s 1) * deriv g₁ s 1) η :=
        (((((hasDerivAt_id η).mul_const (deriv g₁ s 1)).const_add (deriv g₁ s 0)).pow 2).add_const
          (deriv g₁ s 1 ^ 2)).congr_deriv (by dsimp only [id_eq]; ring)
      have hsq := hd1.sqrt hpos.ne'
      refine hsq.congr_deriv ?_
      dsimp only [F2', F2]; ring
    have hF2'_bd : ∀ s ∈ Icc (0:ℝ) 1, ∀ η ∈ Icc (-1 / 2 : ℝ) (1 / 2),
        ‖F2' η s‖ ≤ (2 * ‖deriv g₁ smax‖ ^ 2) / ((1 / 2 : ℝ) * ‖deriv g₁ smin‖) := by
      intro s hs η hη
      rw [Real.norm_eq_abs]; dsimp only [F2']
      have hden_ge := hF2_pos η hη s hs
      have hden_pos : 0 < (1 / 2 : ℝ) * ‖deriv g₁ smin‖ := by positivity
      have hnum_le : |(deriv g₁ s 0 + η * deriv g₁ s 1) * deriv g₁ s 1| ≤ 2 * ‖deriv g₁ smax‖ ^ 2 := by
        have h0_le : |deriv g₁ s 0| ≤ ‖deriv g₁ smax‖ := by
          have h1 : deriv g₁ s 0 ^ 2 ≤ ‖deriv g₁ smax‖ ^ 2 := by
            have := pow_le_pow_left₀ (norm_nonneg _) (hsmax hs) 2
            rw [norm_sq_plane] at this; linarith [sq_nonneg (deriv g₁ s 1)]
          nlinarith [abs_nonneg (deriv g₁ s 0), norm_nonneg (deriv g₁ smax), sq_abs (deriv g₁ s 0)]
        have h1_le : |deriv g₁ s 1| ≤ ‖deriv g₁ smax‖ := by
          have h1 : deriv g₁ s 1 ^ 2 ≤ ‖deriv g₁ smax‖ ^ 2 := by
            have := pow_le_pow_left₀ (norm_nonneg _) (hsmax hs) 2
            rw [norm_sq_plane] at this; linarith [sq_nonneg (deriv g₁ s 0)]
          nlinarith [abs_nonneg (deriv g₁ s 1), norm_nonneg (deriv g₁ smax), sq_abs (deriv g₁ s 1)]
        have hη_le : |η| ≤ 1 := abs_le.mpr ⟨by linarith [hη.1], by linarith [hη.2]⟩
        rw [abs_mul]
        calc |deriv g₁ s 0 + η * deriv g₁ s 1| * |deriv g₁ s 1|
            ≤ (|deriv g₁ s 0| + |η| * |deriv g₁ s 1|) * |deriv g₁ s 1| :=
              mul_le_mul_of_nonneg_right ((abs_add_le _ _).trans (by rw [abs_mul])) (abs_nonneg _)
          _ ≤ (‖deriv g₁ smax‖ + 1 * ‖deriv g₁ smax‖) * ‖deriv g₁ smax‖ :=
              mul_le_mul (add_le_add h0_le (mul_le_mul hη_le h1_le (abs_nonneg _) zero_le_one))
                h1_le (abs_nonneg _) (by positivity)
          _ = 2 * ‖deriv g₁ smax‖ ^ 2 := by ring
      rw [abs_div, abs_of_pos (lt_of_lt_of_le hden_pos hden_ge)]
      exact div_le_div₀ (by positivity) hnum_le hden_pos hden_ge
    have hF2_cont_s : ∀ η, Continuous (F2 η) := fun η =>
      Real.continuous_sqrt.comp (((((EuclideanSpace.proj 0).continuous.comp hg₁'_cont).add
        (continuous_const.mul ((EuclideanSpace.proj 1).continuous.comp hg₁'_cont))).pow 2).add
        (((EuclideanSpace.proj 1).continuous.comp hg₁'_cont).pow 2))
    have hF2'0_eq : ∀ s, F2' 0 s = (deriv g₁ s 0 * deriv g₁ s 1) / ‖deriv g₁ s‖ := fun s => by
      dsimp only [F2', F2]
      simp only [zero_mul, add_zero, ← norm_sq_plane, Real.sqrt_sq (norm_nonneg _)]
    have hF2'0_cont : Continuous (F2' 0) := by
      have heq : F2' 0 = fun s => (deriv g₁ s 0 * deriv g₁ s 1) / ‖deriv g₁ s‖ := funext hF2'0_eq
      rw [heq]
      exact (((EuclideanSpace.proj 0).continuous.comp hg₁'_cont).mul
        ((EuclideanSpace.proj 1).continuous.comp hg₁'_cont)).div
        hg₁'_cont.norm (fun s => (norm_pos_iff.mpr (hg₁'_ne s)).ne')
    have hLeib := (intervalIntegral.hasDerivAt_integral_of_dominated_loc_of_deriv_le
      (Icc_mem_nhds (by norm_num : (-1 / 2 : ℝ) < 0) (by norm_num : (0 : ℝ) < 1 / 2))
      (Eventually.of_forall fun η => (hF2_cont_s η).aestronglyMeasurable)
      ((hF2_cont_s 0).intervalIntegrable 0 1)
      hF2'0_cont.aestronglyMeasurable
      (Eventually.of_forall fun s hs η hη => by
        rw [Set.uIoc_of_le (by norm_num : (0:ℝ) ≤ 1)] at hs
        exact hF2'_bd s (Ioc_subset_Icc_self hs) η hη)
      (intervalIntegrable_const (μ := volume))
      (Eventually.of_forall fun s hs η hη => by
        rw [Set.uIoc_of_le (by norm_num : (0:ℝ) ≤ 1)] at hs
        exact hF2_deriv s (Ioc_subset_Icc_self hs) η hη)).2
    have hmin2 : IsLocalMin (fun η => ∫ s in (0:ℝ)..1, F2 η s) 0 :=
      Eventually.of_forall fun η => by
        dsimp only
        rw [hF2_eq_E η, hF2_eq_E 0]; simp only [zero_mul, add_zero]
        exact hq0_global (q0.1, q0.2 + η * Real.exp (-q0.1))
    have h0' : (∫ s in (0:ℝ)..1, F2' 0 s) = 0 := by
      rw [← hLeib.deriv]; exact hmin2.deriv_eq_zero
    rwa [intervalIntegral.integral_congr fun s _ => hF2'0_eq s] at h0'
  exact ⟨A₀, hA₀_det, hvar1, hvar2⟩

/-- **Complete Petty + Orientation + Arc-Length Reduction**:
Given `(K, γ, T)` satisfying the hypotheses of `selfMinkowskiRigidity`, there exists `A₀ ∈ SL(2, ℝ)`
and a constant-speed positively-oriented boundary parametrization `γ_bar` of `K₁ = applyMat A₀ '' K`
with conjugated billiard map `T_bar` satisfying EVERY geometric hypothesis of `GeoIneq.geo_rigidity_of_bialy_nonpos`! -/
theorem petty_arclength_reduction
    (hCompact : IsCompact K) (hConvex : StrictConvex ℝ K)
    (hOrigin : (0 : Plane) ∈ interior K)
    (γ : BoundaryParametrization K) (hRegular : IsRegularC2 γ)
    (T : Phase ≃ₜ Phase) (hBilliard : IsBilliardMap γ T)
    (hFoliated : HasInvariantFoliation T) :
    ∃ (A₀ : Matrix (Fin 2) (Fin 2) ℝ) (K₁ : Set Plane)
      (γ_bar : BoundaryParametrization K₁) (T_bar : Phase ≃ₜ Phase) (L : ℝ),
      A₀.det = 1 ∧
      K₁ = applyMat A₀ '' K ∧
      (∀ v : Plane, gauge K₁ (applyMat A₀ v) = gauge K v) ∧
      IsCompact K₁ ∧ StrictConvex ℝ K₁ ∧ (0 : Plane) ∈ interior K₁ ∧
      IsRegularC2 γ_bar ∧ IsBilliardMap γ_bar T_bar ∧ HasInvariantFoliation T_bar ∧
      0 < L ∧
      Function.Periodic (boundaryLift γ_bar) 1 ∧
      ContDiff ℝ 2 (boundaryLift γ_bar) ∧
      (∀ s, ‖deriv (boundaryLift γ_bar) s‖ = L) ∧
      (∀ s, 0 < w0 (boundaryLift γ_bar) s) ∧
      (∀ s, 0 ≤ k0 (boundaryLift γ_bar) s) ∧
      (∀ s t, s < t → t < s + 1 → inner ℝ (pvec (boundaryLift γ_bar) s) (boundaryLift γ_bar t) < 1) ∧
      (∀ y : Plane, ∫ s in (0:ℝ)..1, omega0 y (deriv (boundaryLift γ_bar) s) ^ 2 = (L ^ 2 / 2) * ‖y‖ ^ 2) := by
  -- Step 1: Normalize orientation so w0 > 0
  obtain ⟨γ0, T0, hReg0, hBill0, hFol0, hW0_0⟩ :=
    normalize_orientation hCompact hConvex.convex hOrigin γ hRegular T hBilliard hFoliated
  -- Step 2: Apply Petty SL(2, ℝ) linear transformation A₀
  obtain ⟨A₀, hA₀_det, hPetty1, hPetty2⟩ :=
    exists_petty_sl2 hCompact hConvex.convex hOrigin γ0 hReg0
  have hdet_ne : A₀.det ≠ 0 := by rw [hA₀_det]; exact one_ne_zero
  let eA := applyMatCLE A₀ hdet_ne
  let K₁ : Set Plane := applyMat A₀ '' K
  have hK₁_eq : K₁ = eA '' K := rfl
  have hK₁_comp : IsCompact K₁ := hCompact.image eA.continuous
  have hK₁_strict : StrictConvex ℝ K₁ :=
    hConvex.linear_image (eA.toLinearEquiv.toLinearMap) eA.toHomeomorph.isOpenMap
  have hK₁_orig : (0 : Plane) ∈ interior K₁ := by
    have hmap : eA '' interior K = interior (eA '' K) := eA.toHomeomorph.image_interior K
    rw [hK₁_eq, ← hmap]; exact ⟨0, hOrigin, eA.map_zero⟩
  have hK₁_fr : eA '' frontier K = frontier K₁ := eA.toHomeomorph.image_frontier K
  let eFr : ↥(frontier K) ≃ₜ ↥(frontier K₁) :=
    { toFun := fun x => ⟨eA x.1, hK₁_fr ▸ ⟨x.1, x.2, rfl⟩⟩
      invFun := fun y => ⟨eA.symm y.1, by
        have hy : y.1 ∈ eA '' frontier K := by rw [hK₁_fr]; exact y.2
        rcases hy with ⟨x, hx, heq⟩
        rwa [← heq, eA.symm_apply_apply]⟩
      left_inv := fun x => Subtype.ext (eA.symm_apply_apply x.1)
      right_inv := fun y => Subtype.ext (eA.apply_symm_apply y.1)
      continuous_toFun := Continuous.subtype_mk (eA.continuous.comp continuous_subtype_val)
        (fun x => hK₁_fr ▸ ⟨x.1, x.2, rfl⟩)
      continuous_invFun := Continuous.subtype_mk (eA.symm.continuous.comp continuous_subtype_val)
        (fun y => by
          have hy : y.1 ∈ eA '' frontier K := by rw [hK₁_fr]; exact y.2
          rcases hy with ⟨x, hx, heq⟩
          change eA.symm y.1 ∈ frontier K
          rwa [← heq, eA.symm_apply_apply]) }
  let γ1 : BoundaryParametrization K₁ := γ0.trans eFr
  have hg1_eq : boundaryLift γ1 = fun s => applyMat A₀ (boundaryLift γ0 s) := rfl
  have hReg1 : IsRegularC2 γ1 := by
    rw [IsRegularC2, hg1_eq]
    refine ⟨(applyMatCLM A₀).contDiff.comp hReg0.1, fun s => ?_⟩
    have hd : HasDerivAt (fun t => applyMat A₀ (boundaryLift γ0 t)) (applyMat A₀ (deriv (boundaryLift γ0) s)) s :=
      (applyMatCLM A₀).hasFDerivAt.comp_hasDerivAt s ((hReg0.1.differentiable (by norm_num) s).hasDerivAt)
    rw [hd.deriv]
    intro h0
    have hzero : applyMat A₀ 0 = 0 := (applyMatCLM A₀).map_zero
    exact hReg0.2 s (eA.injective (h0.trans hzero.symm))
  have hBill1 : IsBilliardMap γ1 T0 := by
    intro p q
    rw [hBill0 p q]
    refine and_congr_right fun _ => exists_congr fun s => and_congr_right fun _ => ?_
    have hsubA : ∀ u v : Plane, applyMat A₀ u - applyMat A₀ v = applyMat A₀ (u - v) :=
      fun u v => ((applyMatCLM A₀).map_sub u v).symm
    have hfun : (fun u : ℝ => gauge K₁ (boundaryLift γ1 u - boundaryPoint γ1 p.first) +
        gauge K₁ (boundaryPoint γ1 q.second - boundaryLift γ1 u)) =
      (fun u : ℝ => gauge K (boundaryLift γ0 u - boundaryPoint γ0 p.first) +
        gauge K (boundaryPoint γ0 q.second - boundaryLift γ0 u)) := by
      funext u
      have h1 : boundaryLift γ1 u - boundaryPoint γ1 p.first = applyMat A₀ (boundaryLift γ0 u - boundaryPoint γ0 p.first) :=
        hsubA _ _
      have h2 : boundaryPoint γ1 q.second - boundaryLift γ1 u = applyMat A₀ (boundaryPoint γ0 q.second - boundaryLift γ0 u) :=
        hsubA _ _
      rw [h1, h2, gauge_image_applyMat A₀ hdet_ne, gauge_image_applyMat A₀ hdet_ne]
    rw [hfun]
  have hW0_1 : ∀ s, 0 < w0 (boundaryLift γ1) s := fun s => by
    have hd : deriv (boundaryLift γ1) s = applyMat A₀ (deriv (boundaryLift γ0) s) :=
      ((applyMatCLM A₀).hasFDerivAt.comp_hasDerivAt s ((hReg0.1.differentiable (by norm_num) s).hasDerivAt)).deriv
    rw [w0, hd, hg1_eq, omega0_applyMat, hA₀_det, one_mul]
    exact hW0_0 s
  -- Step 3: Arc-length reparametrization S(u) = (1/L) ∫_0^u ‖deriv g₁ v‖ dv!
  set g1 := boundaryLift γ1
  have hg1_per : Function.Periodic g1 1 := boundaryLift_periodic γ1
  have hg1'_C1 : ContDiff ℝ 1 (deriv g1) := contDiff_deriv_two hReg1.1
  have hspeed_C1 : ContDiff ℝ 1 (fun u => ‖deriv g1 u‖) := by
    have heq : (fun u => ‖deriv g1 u‖) = fun u => Real.sqrt (deriv g1 u 0 ^ 2 + deriv g1 u 1 ^ 2) := by
      funext u; rw [← norm_sq_plane, Real.sqrt_sq (norm_nonneg _)]
    rw [heq]
    have hsq : ContDiff ℝ 1 (fun u => deriv g1 u 0 ^ 2 + deriv g1 u 1 ^ 2) :=
      (((EuclideanSpace.proj 0).contDiff.comp hg1'_C1).pow 2).add
        (((EuclideanSpace.proj 1).contDiff.comp hg1'_C1).pow 2)
    exact hsq.sqrt fun u => by rw [← norm_sq_plane]; exact pow_ne_zero 2 (norm_ne_zero_iff.mpr (hReg1.2 u))
  have hspeed_pos : ∀ u, 0 < ‖deriv g1 u‖ := fun u => norm_pos_iff.mpr (hReg1.2 u)
  have hspeed_per : Function.Periodic (fun u => ‖deriv g1 u‖) 1 := fun u => by
    dsimp only; rw [periodic_deriv_cg hg1_per u]
  set L : ℝ := ∫ u in (0:ℝ)..1, ‖deriv g1 u‖
  have hL_pos : 0 < L := by
    obtain ⟨umin, _, humin⟩ := isCompact_Icc.exists_isMinOn (nonempty_Icc.mpr (by norm_num : (0:ℝ) ≤ 1))
      hspeed_C1.continuous.continuousOn
    have hge : ‖deriv g1 umin‖ ≤ L := by
      calc ‖deriv g1 umin‖ = ∫ _ in (0:ℝ)..1, ‖deriv g1 umin‖ := by simp
        _ ≤ L := intervalIntegral.integral_mono_on (by norm_num) intervalIntegrable_const
            (hspeed_C1.continuous.intervalIntegrable 0 1) (fun u hu => humin hu)
    linarith [hspeed_pos umin]
  let S : ℝ → ℝ := fun u => (1 / L) * ∫ v in (0:ℝ)..u, ‖deriv g1 v‖
  have hS_deriv : ∀ u, HasDerivAt S (‖deriv g1 u‖ / L) u := fun u => by
    have h1 := intervalIntegral.integral_hasDerivAt_right (hspeed_C1.continuous.intervalIntegrable 0 u)
      (hspeed_C1.continuous.stronglyMeasurableAtFilter volume (𝓝 u)) hspeed_C1.continuous.continuousAt
    exact (h1.const_mul (1 / L)).congr_deriv (by ring)
  have hS_0 : S 0 = 0 := by simp [S]
  have hS_1 : S 1 = 1 := by dsimp only [S]; rw [one_div, inv_mul_cancel₀ hL_pos.ne']
  have hS_shift : ∀ u, S (u + 1) = S u + 1 := fun u => by
    dsimp only [S]
    have hsplit : (∫ v in (0:ℝ)..(u + 1), ‖deriv g1 v‖) =
        (∫ v in (0:ℝ)..u, ‖deriv g1 v‖) + (∫ v in u..(u + 1), ‖deriv g1 v‖) :=
      (intervalIntegral.integral_add_adjacent_intervals (hspeed_C1.continuous.intervalIntegrable 0 u)
        (hspeed_C1.continuous.intervalIntegrable u (u + 1))).symm
    have hper_int : (∫ v in u..(u + 1), ‖deriv g1 v‖) = L :=
      hspeed_per.intervalIntegral_add_eq u 0 |>.trans (by simp [L])
    rw [hsplit, hper_int]; field_simp [hL_pos.ne']
  have hS_strict : StrictMono S := strictMono_of_deriv_pos fun u => by
    rw [(hS_deriv u).deriv]; exact div_pos (hspeed_pos u) hL_pos
  have hS_cont : Continuous S := continuous_iff_continuousAt.mpr fun u => (hS_deriv u).continuousAt
  have hS_surj : Function.Surjective S := fun y => by
    -- By hS_shift, S (k) = k for all k : ℤ!
    have hS_int : ∀ k : ℤ, S (k : ℝ) = (k : ℝ) := fun k => by
      induction k using Int.induction_on with
      | zero => simpa using hS_0
      | succ n ih =>
        have h1 : (((n : ℤ) + 1 : ℤ) : ℝ) = ((n : ℤ) : ℝ) + 1 := by push_cast; ring
        rw [h1, hS_shift, ih]
      | pred n ih =>
        have h1 : ((-(n : ℤ) - 1 : ℤ) : ℝ) + 1 = ((-(n : ℤ) : ℤ) : ℝ) := by push_cast; ring
        have h2 := hS_shift ((-(n : ℤ) - 1 : ℤ) : ℝ)
        rw [h1, ih] at h2; push_cast at h2 ⊢; linarith
    have hlo : S ((⌊y⌋ : ℤ) : ℝ) ≤ y := by rw [hS_int]; exact Int.floor_le y
    have hhi : y ≤ S (((⌊y⌋ + 1 : ℤ) : ℝ)) := by rw [hS_int]; push_cast; exact (Int.lt_floor_add_one y).le
    have hle : ((⌊y⌋ : ℤ) : ℝ) ≤ ((⌊y⌋ + 1 : ℤ) : ℝ) := by push_cast; linarith
    obtain ⟨u, _, hu⟩ := intermediate_value_Icc hle hS_cont.continuousOn ⟨hlo, hhi⟩
    exact ⟨u, hu⟩
  let eS : ℝ ≃ₜ ℝ := (StrictMono.orderIsoOfSurjective S hS_strict hS_surj).toHomeomorph
  let Sinv : ℝ → ℝ := eS.symm
  have hS_Sinv : ∀ s, S (Sinv s) = s := fun s => eS.apply_symm_apply s
  have hSinv_S : ∀ u, Sinv (S u) = u := fun u => eS.symm_apply_apply u
  have hSinv_shift : ∀ s, Sinv (s + 1) = Sinv s + 1 := fun s =>
    hS_strict.injective (by rw [hS_Sinv, hS_shift, hS_Sinv])
  have hSinv_deriv : ∀ s, HasDerivAt Sinv (L / ‖deriv g1 (Sinv s)‖) s := fun s => by
    have h1 := (hS_deriv (Sinv s)).of_local_left_inverse eS.symm.continuous.continuousAt
      (div_ne_zero (hspeed_pos (Sinv s)).ne' hL_pos.ne')
      (Eventually.of_forall fun t => hS_Sinv t)
    exact h1.congr_deriv (by rw [inv_div])
  have hSinv_C1 : ContDiff ℝ 1 Sinv := by
    rw [contDiff_one_iff_deriv]
    refine ⟨fun s => (hSinv_deriv s).differentiableAt, ?_⟩
    have heq : deriv Sinv = fun s => L / ‖deriv g1 (Sinv s)‖ := funext fun s => (hSinv_deriv s).deriv
    rw [heq]
    exact continuous_const.div (hspeed_C1.continuous.comp eS.symm.continuous) fun s => (hspeed_pos (Sinv s)).ne'
  have hSinv_C2 : ContDiff ℝ 2 Sinv := by
    have h2 : ContDiff ℝ ((1 : ℕ) + 1) Sinv := by
      rw [contDiff_succ_iff_deriv]
      refine ⟨fun s => (hSinv_deriv s).differentiableAt, by simp, ?_⟩
      have heq : deriv Sinv = fun s => L / ‖deriv g1 (Sinv s)‖ := funext fun s => (hSinv_deriv s).deriv
      rw [heq]
      exact contDiff_const.div (hspeed_C1.comp hSinv_C1) fun s => (hspeed_pos (Sinv s)).ne'
    exact h2
  -- Descend S and Sinv to a homeomorphism S_circ : BoundaryCircle ≃ₜ BoundaryCircle!
  have hS_int_add : ∀ k : ℤ, ∀ u : ℝ, S (u + (k : ℝ)) = S u + (k : ℝ) := fun k u => by
    induction k using Int.induction_on with
    | zero => simp
    | succ n ih =>
      have h1 : u + (((n : ℤ) + 1 : ℤ) : ℝ) = (u + ((n : ℤ) : ℝ)) + 1 := by push_cast; ring
      rw [h1, hS_shift, ih]; push_cast; ring
    | pred n ih =>
      have h1 : u + ((-(n : ℤ) - 1 : ℤ) : ℝ) + 1 = u + ((-(n : ℤ) : ℤ) : ℝ) := by push_cast; ring
      have h2 := hS_shift (u + ((-(n : ℤ) - 1 : ℤ) : ℝ))
      rw [h1, ih] at h2; push_cast at h2 ⊢; linarith
  have hSinv_int_add : ∀ k : ℤ, ∀ s : ℝ, Sinv (s + (k : ℝ)) = Sinv s + (k : ℝ) := fun k s =>
    hS_strict.injective (by rw [hS_Sinv, hS_int_add, hS_Sinv])
  let S_to : BoundaryCircle → BoundaryCircle :=
    Quotient.lift (fun x : ℝ => (S x : BoundaryCircle)) fun x y hxy => by
      have h1 : (x : BoundaryCircle) = (y : BoundaryCircle) := Quotient.sound hxy
      obtain ⟨k, hk⟩ := (coe_addCircle_eq_iff x y).mp h1
      have hxk : x = y + (k : ℝ) := by linarith
      rw [hxk, hS_int_add k y]
      exact (coe_addCircle_eq_iff (S y + k) (S y)).mpr ⟨k, by ring⟩
  let S_inv : BoundaryCircle → BoundaryCircle :=
    Quotient.lift (fun x : ℝ => (Sinv x : BoundaryCircle)) fun x y hxy => by
      have h1 : (x : BoundaryCircle) = (y : BoundaryCircle) := Quotient.sound hxy
      obtain ⟨k, hk⟩ := (coe_addCircle_eq_iff x y).mp h1
      have hxk : x = y + (k : ℝ) := by linarith
      rw [hxk, hSinv_int_add k y]
      exact (coe_addCircle_eq_iff (Sinv y + k) (Sinv y)).mpr ⟨k, by ring⟩
  let S_circ : BoundaryCircle ≃ₜ BoundaryCircle :=
    { toFun := S_to
      invFun := S_inv
      left_inv := fun u => by
        obtain ⟨x, rfl⟩ := QuotientAddGroup.mk_surjective u
        change (Sinv (S x) : BoundaryCircle) = (x : BoundaryCircle); rw [hSinv_S]
      right_inv := fun u => by
        obtain ⟨x, rfl⟩ := QuotientAddGroup.mk_surjective u
        change (S (Sinv x) : BoundaryCircle) = (x : BoundaryCircle); rw [hS_Sinv]
      continuous_toFun := continuous_quot_lift _ (QuotientAddGroup.continuous_mk.comp hS_cont)
      continuous_invFun := continuous_quot_lift _ (QuotientAddGroup.continuous_mk.comp eS.symm.continuous) }
  let prodS : Phase ≃ₜ Phase :=
    { toFun := fun p => ⟨(S_circ p.1.1, S_circ p.1.2), fun h => p.2 (S_circ.injective h)⟩
      invFun := fun p => ⟨(S_circ.symm p.1.1, S_circ.symm p.1.2), fun h => p.2 (S_circ.symm.injective h)⟩
      left_inv := fun p => by ext : 1; exact Prod.ext (S_circ.symm_apply_apply _) (S_circ.symm_apply_apply _)
      right_inv := fun p => by ext : 1; exact Prod.ext (S_circ.apply_symm_apply _) (S_circ.apply_symm_apply _)
      continuous_toFun := Continuous.subtype_mk
        ((S_circ.continuous.comp (continuous_fst.comp continuous_subtype_val)).prodMk
          (S_circ.continuous.comp (continuous_snd.comp continuous_subtype_val))) _
      continuous_invFun := Continuous.subtype_mk
        ((S_circ.symm.continuous.comp (continuous_fst.comp continuous_subtype_val)).prodMk
          (S_circ.symm.continuous.comp (continuous_snd.comp continuous_subtype_val))) _ }
  let γ_bar : BoundaryParametrization K₁ := S_circ.symm.trans γ1
  let T_bar : Phase ≃ₜ Phase := (prodS.symm.trans T0).trans prodS
  have hg_bar_eq : boundaryLift γ_bar = fun s => g1 (Sinv s) := by
    funext s; rfl
  have hg_bar_C2 : ContDiff ℝ 2 (boundaryLift γ_bar) := by
    rw [hg_bar_eq]; exact hReg1.1.comp hSinv_C2
  have hg_bar_deriv : ∀ s, deriv (boundaryLift γ_bar) s = (L / ‖deriv g1 (Sinv s)‖) • deriv g1 (Sinv s) := fun s => by
    rw [hg_bar_eq]
    have hd := ((hReg1.1.differentiable (by norm_num) (Sinv s)).hasDerivAt).scomp s (hSinv_deriv s)
    exact hd.deriv
  have hg_bar_speed : ∀ s, ‖deriv (boundaryLift γ_bar) s‖ = L := fun s => by
    rw [hg_bar_deriv s, norm_smul, Real.norm_of_nonneg (div_nonneg hL_pos.le (hspeed_pos _).le)]
    field_simp [(hspeed_pos (Sinv s)).ne']
  have hReg_bar : IsRegularC2 γ_bar :=
    ⟨hg_bar_C2, fun s h0 => by have := hg_bar_speed s; rw [h0, norm_zero] at this; linarith⟩
  have hW0_bar : ∀ s, 0 < w0 (boundaryLift γ_bar) s := fun s => by
    rw [w0, hg_bar_deriv s, hg_bar_eq]
    have hsm : omega0 (g1 (Sinv s)) ((L / ‖deriv g1 (Sinv s)‖) • deriv g1 (Sinv s)) =
        (L / ‖deriv g1 (Sinv s)‖) * w0 g1 (Sinv s) := by
      simp [w0, omega0]; ring
    rw [hsm]; exact mul_pos (div_pos hL_pos (hspeed_pos _)) (hW0_1 (Sinv s))
  -- Strict convexity & k0 ≥ 0 for γ_bar
  have ⟨_, _, hStrict_bar, hK0_bar⟩ :=
    strict_support_and_k0_nonneg hK₁_comp hK₁_strict hK₁_orig γ_bar hReg_bar hW0_bar
  -- Petty identity for γ_bar via change of variables s = S u!
  have hPetty_bar : ∀ y : Plane, ∫ s in (0:ℝ)..1, omega0 y (deriv (boundaryLift γ_bar) s) ^ 2 =
      (L ^ 2 / 2) * ‖y‖ ^ 2 := by
    have hbar'_cont : Continuous (deriv (boundaryLift γ_bar)) := (contDiff_deriv_two hg_bar_C2).continuous
    have hI00 : ∫ s in (0:ℝ)..1, deriv (boundaryLift γ_bar) s 0 ^ 2 =
        L * ∫ u in (0:ℝ)..1, deriv g1 u 0 ^ 2 / ‖deriv g1 u‖ := by
      have hcov := intervalIntegral.integral_comp_mul_deriv (a := (0 : ℝ)) (b := 1)
        (f := S) (f' := fun u => ‖deriv g1 u‖ / L)
        (g := fun s => deriv (boundaryLift γ_bar) s 0 ^ 2)
        (fun u _ => hS_deriv u)
        (hspeed_C1.continuous.div_const L).continuousOn
        (((EuclideanSpace.proj 0).continuous.comp hbar'_cont).pow 2)
      rw [hS_0, hS_1] at hcov
      rw [← hcov, ← intervalIntegral.integral_const_mul]
      refine intervalIntegral.integral_congr fun u _ => ?_
      dsimp only [Function.comp_apply]
      rw [hg_bar_deriv (S u), hSinv_S u]
      change ((L / ‖deriv g1 u‖) * deriv g1 u 0) ^ 2 * (‖deriv g1 u‖ / L) =
        L * (deriv g1 u 0 ^ 2 / ‖deriv g1 u‖)
      have h1 : ‖deriv g1 u‖ ≠ 0 := (hspeed_pos u).ne'
      field_simp [h1, hL_pos.ne']
    have hI11 : ∫ s in (0:ℝ)..1, deriv (boundaryLift γ_bar) s 1 ^ 2 =
        L * ∫ u in (0:ℝ)..1, deriv g1 u 1 ^ 2 / ‖deriv g1 u‖ := by
      have hcov := intervalIntegral.integral_comp_mul_deriv (a := (0 : ℝ)) (b := 1)
        (f := S) (f' := fun u => ‖deriv g1 u‖ / L)
        (g := fun s => deriv (boundaryLift γ_bar) s 1 ^ 2)
        (fun u _ => hS_deriv u)
        (hspeed_C1.continuous.div_const L).continuousOn
        (((EuclideanSpace.proj 1).continuous.comp hbar'_cont).pow 2)
      rw [hS_0, hS_1] at hcov
      rw [← hcov, ← intervalIntegral.integral_const_mul]
      refine intervalIntegral.integral_congr fun u _ => ?_
      dsimp only [Function.comp_apply]
      rw [hg_bar_deriv (S u), hSinv_S u]
      change ((L / ‖deriv g1 u‖) * deriv g1 u 1) ^ 2 * (‖deriv g1 u‖ / L) =
        L * (deriv g1 u 1 ^ 2 / ‖deriv g1 u‖)
      have h1 : ‖deriv g1 u‖ ≠ 0 := (hspeed_pos u).ne'
      field_simp [h1, hL_pos.ne']
    have hI01 : ∫ s in (0:ℝ)..1, deriv (boundaryLift γ_bar) s 0 * deriv (boundaryLift γ_bar) s 1 =
        L * ∫ u in (0:ℝ)..1, (deriv g1 u 0 * deriv g1 u 1) / ‖deriv g1 u‖ := by
      have hcov := intervalIntegral.integral_comp_mul_deriv (a := (0 : ℝ)) (b := 1)
        (f := S) (f' := fun u => ‖deriv g1 u‖ / L)
        (g := fun s => deriv (boundaryLift γ_bar) s 0 * deriv (boundaryLift γ_bar) s 1)
        (fun u _ => hS_deriv u)
        (hspeed_C1.continuous.div_const L).continuousOn
        (((EuclideanSpace.proj 0).continuous.comp hbar'_cont).mul
          ((EuclideanSpace.proj 1).continuous.comp hbar'_cont))
      rw [hS_0, hS_1] at hcov
      rw [← hcov, ← intervalIntegral.integral_const_mul]
      refine intervalIntegral.integral_congr fun u _ => ?_
      dsimp only [Function.comp_apply]
      rw [hg_bar_deriv (S u), hSinv_S u]
      change ((L / ‖deriv g1 u‖) * deriv g1 u 0) * ((L / ‖deriv g1 u‖) * deriv g1 u 1) * (‖deriv g1 u‖ / L) =
        L * (deriv g1 u 0 * deriv g1 u 1 / ‖deriv g1 u‖)
      have h1 : ‖deriv g1 u‖ ≠ 0 := (hspeed_pos u).ne'
      field_simp [h1, hL_pos.ne']
    have h0bar_int : IntervalIntegrable (fun s => deriv (boundaryLift γ_bar) s 0 ^ 2) volume 0 1 :=
      (((EuclideanSpace.proj 0).continuous.comp hbar'_cont).pow 2).intervalIntegrable 0 1
    have h1bar_int : IntervalIntegrable (fun s => deriv (boundaryLift γ_bar) s 1 ^ 2) volume 0 1 :=
      (((EuclideanSpace.proj 1).continuous.comp hbar'_cont).pow 2).intervalIntegrable 0 1
    have h0g1_int : IntervalIntegrable (fun u => deriv g1 u 0 ^ 2 / ‖deriv g1 u‖) volume 0 1 :=
      ((((EuclideanSpace.proj 0).continuous.comp hg1'_C1.continuous).pow 2).div hspeed_C1.continuous
        fun u => (hspeed_pos u).ne').intervalIntegrable 0 1
    have h1g1_int : IntervalIntegrable (fun u => deriv g1 u 1 ^ 2 / ‖deriv g1 u‖) volume 0 1 :=
      ((((EuclideanSpace.proj 1).continuous.comp hg1'_C1.continuous).pow 2).div hspeed_C1.continuous
        fun u => (hspeed_pos u).ne').intervalIntegrable 0 1
    have hInt00_val : ∫ s in (0:ℝ)..1, deriv (boundaryLift γ_bar) s 0 ^ 2 = L ^ 2 / 2 := by
      have hsum : (∫ s in (0:ℝ)..1, deriv (boundaryLift γ_bar) s 0 ^ 2) +
          (∫ s in (0:ℝ)..1, deriv (boundaryLift γ_bar) s 1 ^ 2) = L ^ 2 := by
        rw [← intervalIntegral.integral_add h0bar_int h1bar_int]
        have hcongr : ∀ s, deriv (boundaryLift γ_bar) s 0 ^ 2 + deriv (boundaryLift γ_bar) s 1 ^ 2 = L ^ 2 := fun s => by
          rw [← norm_sq_plane, hg_bar_speed s]
        simp_rw [hcongr]; simp
      have hdiff : (∫ s in (0:ℝ)..1, deriv (boundaryLift γ_bar) s 0 ^ 2) -
          (∫ s in (0:ℝ)..1, deriv (boundaryLift γ_bar) s 1 ^ 2) = 0 := by
        rw [hI00, hI11, ← mul_sub, ← intervalIntegral.integral_sub h0g1_int h1g1_int]
        have hcongr : (∫ u in (0:ℝ)..1, (deriv g1 u 0 ^ 2 / ‖deriv g1 u‖ - deriv g1 u 1 ^ 2 / ‖deriv g1 u‖)) =
            ∫ u in (0:ℝ)..1, (deriv g1 u 0 ^ 2 - deriv g1 u 1 ^ 2) / ‖deriv g1 u‖ :=
          intervalIntegral.integral_congr fun u _ => by rw [sub_div]
        rw [hcongr, show (∫ u in (0:ℝ)..1, (deriv g1 u 0 ^ 2 - deriv g1 u 1 ^ 2) / ‖deriv g1 u‖) = 0 from hPetty1,
          mul_zero]
      linarith
    have hInt11_val : ∫ s in (0:ℝ)..1, deriv (boundaryLift γ_bar) s 1 ^ 2 = L ^ 2 / 2 := by
      have hsum : (∫ s in (0:ℝ)..1, deriv (boundaryLift γ_bar) s 0 ^ 2) +
          (∫ s in (0:ℝ)..1, deriv (boundaryLift γ_bar) s 1 ^ 2) = L ^ 2 := by
        rw [← intervalIntegral.integral_add h0bar_int h1bar_int]
        have hcongr : ∀ s, deriv (boundaryLift γ_bar) s 0 ^ 2 + deriv (boundaryLift γ_bar) s 1 ^ 2 = L ^ 2 := fun s => by
          rw [← norm_sq_plane, hg_bar_speed s]
        simp_rw [hcongr]; simp
      linarith
    have hInt01_val : ∫ s in (0:ℝ)..1, deriv (boundaryLift γ_bar) s 0 * deriv (boundaryLift γ_bar) s 1 = 0 := by
      rw [hI01, show (∫ u in (0:ℝ)..1, (deriv g1 u 0 * deriv g1 u 1) / ‖deriv g1 u‖) = 0 from hPetty2, mul_zero]
    intro y
    have hexpand : ∀ s, omega0 y (deriv (boundaryLift γ_bar) s) ^ 2 =
        y 0 ^ 2 * deriv (boundaryLift γ_bar) s 1 ^ 2 -
        2 * y 0 * y 1 * (deriv (boundaryLift γ_bar) s 0 * deriv (boundaryLift γ_bar) s 1) +
        y 1 ^ 2 * deriv (boundaryLift γ_bar) s 0 ^ 2 := fun s => by simp [omega0]; ring
    simp_rw [hexpand]
    have hi1 : IntervalIntegrable (fun s => y 0 ^ 2 * deriv (boundaryLift γ_bar) s 1 ^ 2) volume 0 1 :=
      (continuous_const.mul (((EuclideanSpace.proj 1).continuous.comp hbar'_cont).pow 2)).intervalIntegrable 0 1
    have hi2 : IntervalIntegrable (fun s => 2 * y 0 * y 1 * (deriv (boundaryLift γ_bar) s 0 * deriv (boundaryLift γ_bar) s 1)) volume 0 1 :=
      (continuous_const.mul (((EuclideanSpace.proj 0).continuous.comp hbar'_cont).mul
        ((EuclideanSpace.proj 1).continuous.comp hbar'_cont))).intervalIntegrable 0 1
    have hi3 : IntervalIntegrable (fun s => y 1 ^ 2 * deriv (boundaryLift γ_bar) s 0 ^ 2) volume 0 1 :=
      (continuous_const.mul (((EuclideanSpace.proj 0).continuous.comp hbar'_cont).pow 2)).intervalIntegrable 0 1
    rw [intervalIntegral.integral_add (hi1.sub hi2) hi3, intervalIntegral.integral_sub hi1 hi2,
      intervalIntegral.integral_const_mul, intervalIntegral.integral_const_mul, intervalIntegral.integral_const_mul,
      hInt11_val, hInt01_val, hInt00_val, norm_sq_plane]
    ring
  -- Step 4: Verify IsBilliardMap γ_bar T_bar and HasInvariantFoliation T_bar!
  have hBill_bar : IsBilliardMap γ_bar T_bar := by
    intro p q
    have hT_iff : T_bar p = q ↔ T0 (prodS.symm p) = prodS.symm q := by
      simp only [T_bar, Homeomorph.trans_apply]
      constructor
      · intro h; rw [← h, prodS.symm_apply_apply]
      · intro h; rw [h, prodS.apply_symm_apply]
    rw [hT_iff, hBill1 (prodS.symm p) (prodS.symm q)]
    have hfst : (prodS.symm q).first = (prodS.symm p).second ↔ q.first = p.second := by
      change S_circ.symm q.1.1 = S_circ.symm p.1.2 ↔ q.1.1 = p.1.2
      exact S_circ.symm.injective.eq_iff
    rw [hfst]
    refine and_congr_right fun _ => ?_
    have hpt : ∀ x : BoundaryCircle, boundaryPoint γ_bar x = boundaryPoint γ1 (S_circ.symm x) := fun _ => rfl
    constructor
    · rintro ⟨u0, hu0, hderiv⟩
      refine ⟨S u0, ?_, ?_⟩
      · change S_circ (u0 : BoundaryCircle) = p.second
        rw [hu0]; exact S_circ.apply_symm_apply p.second
      · have hfn : (fun s : ℝ => gauge K₁ (boundaryLift γ_bar s - boundaryPoint γ_bar p.first) +
            gauge K₁ (boundaryPoint γ_bar q.second - boundaryLift γ_bar s)) =
          (fun s : ℝ => (fun u : ℝ => gauge K₁ (boundaryLift γ1 u - boundaryPoint γ1 (prodS.symm p).first) +
            gauge K₁ (boundaryPoint γ1 (prodS.symm q).second - boundaryLift γ1 u)) (Sinv s)) := by
          funext s; simp only [hg_bar_eq, hpt, prodS, Phase.first, Phase.second]; rfl
        rw [hfn]
        have hderiv' : HasDerivAt (fun u : ℝ => gauge K₁ (boundaryLift γ1 u - boundaryPoint γ1 (prodS.symm p).first) +
            gauge K₁ (boundaryPoint γ1 (prodS.symm q).second - boundaryLift γ1 u)) (0 : ℝ) (Sinv (S u0)) := by
          rw [hSinv_S u0]; exact hderiv
        exact (hderiv'.comp (S u0) (hSinv_deriv (S u0))).congr_deriv (by ring)
    · rintro ⟨s0, hs0, hderiv⟩
      refine ⟨Sinv s0, ?_, ?_⟩
      · change S_circ.symm (s0 : BoundaryCircle) = (prodS.symm p).second
        rw [hs0]; rfl
      · have hfn : (fun u : ℝ => gauge K₁ (boundaryLift γ1 u - boundaryPoint γ1 (prodS.symm p).first) +
            gauge K₁ (boundaryPoint γ1 (prodS.symm q).second - boundaryLift γ1 u)) =
          (fun u : ℝ => (fun s : ℝ => gauge K₁ (boundaryLift γ_bar s - boundaryPoint γ_bar p.first) +
            gauge K₁ (boundaryPoint γ_bar q.second - boundaryLift γ_bar s)) (S u)) := by
          funext u; simp only [hg_bar_eq, hSinv_S, hpt, prodS, Phase.first, Phase.second]; rfl
        rw [hfn]
        have hderiv' : HasDerivAt (fun s : ℝ => gauge K₁ (boundaryLift γ_bar s - boundaryPoint γ_bar p.first) +
            gauge K₁ (boundaryPoint γ_bar q.second - boundaryLift γ_bar s)) (0 : ℝ) (S (Sinv s0)) := by
          rw [hS_Sinv s0]; exact hderiv
        exact (hderiv'.comp (Sinv s0) (hS_deriv (Sinv s0))).congr_deriv (by ring)
  have hFol_bar : HasInvariantFoliation T_bar := by
    obtain ⟨leaf, hself, heq, hinv_wind, hchart_all⟩ := hFol0
    refine ⟨fun p => prodS '' leaf (prodS.symm p), ?_, ?_, ?_, ?_⟩
    · intro p; exact ⟨prodS.symm p, hself _, prodS.apply_symm_apply p⟩
    · intro p q ⟨r, hr, hreq⟩
      have hpr : prodS.symm q = r := by rw [← hreq, prodS.symm_apply_apply]
      dsimp only; rw [hpr, heq (prodS.symm p) r hr]
    · intro p; constructor
      · ext x; simp only [mem_image, T_bar, Homeomorph.trans_apply]
        constructor
        · rintro ⟨_, ⟨r, hr, rfl⟩, rfl⟩
          rw [prodS.symm_apply_apply]
          exact ⟨T0 r, (hinv_wind (prodS.symm p)).1 ▸ ⟨r, hr, rfl⟩, rfl⟩
        · rintro ⟨y, hy, rfl⟩
          rw [← (hinv_wind (prodS.symm p)).1] at hy
          rcases hy with ⟨r, hr, rfl⟩
          refine ⟨prodS r, ⟨r, hr, rfl⟩, ?_⟩
          rw [prodS.symm_apply_apply]
      · obtain ⟨e, he_emb, he_range, a, ha_cont, ha_shift, ha_coe⟩ := (hinv_wind (prodS.symm p)).2
        refine ⟨prodS ∘ e, prodS.isEmbedding.comp he_emb, by rw [Set.range_comp, he_range],
          fun t => S (a t), hS_cont.comp ha_cont, fun t => by dsimp only; rw [ha_shift, hS_shift], fun t => ?_⟩
        change S_circ (a t : BoundaryCircle) = S_circ (e (t : BoundaryCircle)).first
        rw [ha_coe t]
    · intro p
      obtain ⟨U, hU_open, hpU, chart, hchart⟩ := hchart_all (prodS.symm p)
      refine ⟨prodS '' U, prodS.isOpenMap U hU_open, ⟨prodS.symm p, hpU, prodS.apply_symm_apply p⟩, ?_⟩
      let eU : ↥U ≃ₜ ↥(prodS '' U) :=
        { toFun := fun x => ⟨prodS x.1, ⟨x.1, x.2, rfl⟩⟩
          invFun := fun y => ⟨prodS.symm y.1, by rcases y.2 with ⟨x, hx, heq⟩; rw [← heq, prodS.symm_apply_apply]; exact hx⟩
          left_inv := fun x => Subtype.ext (prodS.symm_apply_apply x.1)
          right_inv := fun y => Subtype.ext (prodS.apply_symm_apply y.1)
          continuous_toFun := Continuous.subtype_mk (prodS.continuous.comp continuous_subtype_val) (fun x => ⟨x.1, x.2, rfl⟩)
          continuous_invFun := Continuous.subtype_mk (prodS.symm.continuous.comp continuous_subtype_val)
            (fun y => by rcases y.2 with ⟨x, hx, heq⟩; change prodS.symm y.1 ∈ U; rw [← heq, prodS.symm_apply_apply]; exact hx) }
      refine ⟨chart.trans eU, fun x y t => ?_⟩
      change prodS (chart (y, t)).1 ∈ prodS '' leaf (prodS.symm (prodS (chart (x, t)).1))
      rw [prodS.symm_apply_apply]
      exact ⟨(chart (y, t)).1, hchart x y t, rfl⟩
  exact ⟨A₀, K₁, γ_bar, T_bar, L, hA₀_det, rfl, fun v => gauge_image_applyMat A₀ hdet_ne K v,
    hK₁_comp, hK₁_strict, hK₁_orig, hReg_bar, hBill_bar, hFol_bar, hL_pos,
    boundaryLift_periodic γ_bar, hg_bar_C2, hg_bar_speed, hW0_bar, hK0_bar, hStrict_bar, hPetty_bar⟩

end ConvexBody

/-! ### Part 4: `ChordBridge`, Generating Function Derivatives, and Uniform Bounds -/

section GeneratingFunction

open scoped Classical

lemma clm_prod_det (a b c d : ℝ) :
    ((a • ContinuousLinearMap.fst ℝ ℝ ℝ + b • ContinuousLinearMap.snd ℝ ℝ ℝ).prod
     (c • ContinuousLinearMap.fst ℝ ℝ ℝ + d • ContinuousLinearMap.snd ℝ ℝ ℝ)).det = a * d - b * c := by
  let B := (Pi.basisFun ℝ (Fin 2)).map (LinearEquiv.finTwoArrow ℝ ℝ)
  change LinearMap.det _ = _
  rw [← LinearMap.det_toMatrix B, Matrix.det_fin_two]
  simp [B, LinearMap.toMatrix_apply, LinearEquiv.finTwoArrow]

lemma hasFDerivAt_prod_of_diff {f : ℝ × ℝ → ℝ} {p : ℝ × ℝ} {d1 d2 : ℝ}
    (hdiff : DifferentiableAt ℝ f p)
    (hd1 : HasDerivAt (fun x => f (x, p.2)) d1 p.1)
    (hd2 : HasDerivAt (fun y => f (p.1, y)) d2 p.2) :
    HasFDerivAt f (d1 • ContinuousLinearMap.fst ℝ ℝ ℝ + d2 • ContinuousLinearMap.snd ℝ ℝ ℝ) p := by
  have hF := hdiff.hasFDerivAt
  have h1 : fderiv ℝ f p (1, 0) = d1 := by
    have hc := hF.comp_hasDerivAt p.1 ((hasDerivAt_id p.1).prodMk (hasDerivAt_const p.1 p.2))
    exact hc.unique hd1
  have h2 : fderiv ℝ f p (0, 1) = d2 := by
    have hc := hF.comp_hasDerivAt p.2 ((hasDerivAt_const p.2 p.1).prodMk (hasDerivAt_id p.2))
    exact hc.unique hd2
  have heq : fderiv ℝ f p =
      d1 • ContinuousLinearMap.fst ℝ ℝ ℝ + d2 • ContinuousLinearMap.snd ℝ ℝ ℝ := by
    apply ContinuousLinearMap.ext; rintro ⟨x, y⟩
    have hxy : (x, y) = x • ((1 : ℝ), (0 : ℝ)) + y • ((0 : ℝ), (1 : ℝ)) := by ext <;> simp
    conv_lhs => rw [hxy, map_add, map_smul, map_smul, h1, h2]
    simp [smul_eq_mul, mul_comm]
  rwa [heq] at hF

lemma measurable_dite_of_continuousOn_open {α β : Type*} [TopologicalSpace α] [MeasurableSpace α] [BorelSpace α]
    [TopologicalSpace β] [MeasurableSpace β] [BorelSpace β]
    {S : Set α} (hS : IsOpen S) {f : ↥S → β} (hf : Continuous f) (b0 : β) :
    Measurable (fun x : α => if hx : x ∈ S then f ⟨x, hx⟩ else b0) := by
  refine measurable_of_isOpen fun U hU => ?_
  have h1 : IsOpen {x : α | ∃ hx : x ∈ S, f ⟨x, hx⟩ ∈ U} := by
    have heq : {x : α | ∃ hx : x ∈ S, f ⟨x, hx⟩ ∈ U} = Subtype.val '' (f ⁻¹' U) := by
      ext x; simp
    rw [heq]; exact hS.isOpenMap_subtype_val _ (hU.preimage hf)
  by_cases hb : b0 ∈ U
  · have heq : (fun x : α => if hx : x ∈ S then f ⟨x, hx⟩ else b0) ⁻¹' U =
        {x : α | ∃ hx : x ∈ S, f ⟨x, hx⟩ ∈ U} ∪ Sᶜ := by
      ext x; by_cases hx : x ∈ S <;> simp [hx, hb]
    rw [heq]; exact h1.measurableSet.union hS.measurableSet.compl
  · have heq : (fun x : α => if hx : x ∈ S then f ⟨x, hx⟩ else b0) ⁻¹' U =
        {x : α | ∃ hx : x ∈ S, f ⟨x, hx⟩ ∈ U} := by
      ext x; by_cases hx : x ∈ S <;> simp [hx, hb]
    rw [heq]; exact h1.measurableSet

lemma isOpen_stripSet : IsOpen StripSet :=
  (isOpen_lt continuous_fst continuous_snd).inter
    (isOpen_lt continuous_snd (continuous_fst.add continuous_const))

lemma coe_addCircle_ne_of_strip {s t : ℝ} (h1 : s < t) (h2 : t < s + 1) :
    (s : BoundaryCircle) ≠ (t : BoundaryCircle) := by
  intro heq
  obtain ⟨k, hk⟩ := (coe_addCircle_eq_iff s t).mp heq
  have hi1 : (-1 : ℤ) < k := by exact_mod_cast (by linarith : (-1 : ℝ) < (k : ℝ))
  have hi2 : k < (0 : ℤ) := by exact_mod_cast (by linarith : (k : ℝ) < 0)
  omega

def qStrip (p : ℝ × ℝ) (hp : p ∈ StripSet) : Phase :=
  ⟨((p.1 : BoundaryCircle), (p.2 : BoundaryCircle)), coe_addCircle_ne_of_strip hp.1 hp.2⟩

def qStripSub (p : StripSet) : Phase := qStrip p.1 p.2

lemma continuous_qStripSub : Continuous qStripSub :=
  Continuous.subtype_mk
    ((QuotientAddGroup.continuous_mk.comp (continuous_fst.comp continuous_subtype_val)).prodMk
      (QuotientAddGroup.continuous_mk.comp (continuous_snd.comp continuous_subtype_val)))
    (fun (p : ↥StripSet) => coe_addCircle_ne_of_strip p.2.1 p.2.2)

lemma qStrip_add_one {s t : ℝ} (hp : (s, t) ∈ StripSet) :
    qStrip (s + 1, t + 1) ⟨by linarith [hp.1], by linarith [hp.2]⟩ = qStrip (s, t) hp := by
  ext : 1; apply Prod.ext
  · exact (coe_addCircle_eq_iff (s + 1) s).mpr ⟨1, by ring⟩
  · exact (coe_addCircle_eq_iff (t + 1) t).mpr ⟨1, by ring⟩

/-- Abstract interface capturing the smooth chord-direction lift `u_lift` and chord-gauge `N_chord`
already constructed in `GeoIneq.ChordData`. -/
structure ChordBridge (g : ℝ → Plane) (L : ℝ) where
  u_lift : ℝ → ℝ → ℝ
  N_chord : ℝ → ℝ → ℝ
  σ_plus : ℝ → ℝ
  σ_minus : ℝ → ℝ
  hN_pos_eq : ∀ s t, s < t → t < s + 1 → 0 < N_chord s t ∧ g t - g s = N_chord s t • g (u_lift s t)
  hu_shift : ∀ s t, u_lift (s + 1) (t + 1) = u_lift s t + 1
  hu_fderiv : ∀ p ∈ StripSet,
    HasFDerivAt (fun q : ℝ × ℝ => u_lift q.1 q.2)
      ((-omega0 (g (u_lift p.1 p.2)) (deriv g p.1) / (N_chord p.1 p.2 * w0 g (u_lift p.1 p.2))) •
          ContinuousLinearMap.fst ℝ ℝ ℝ +
       (omega0 (g (u_lift p.1 p.2)) (deriv g p.2) / (N_chord p.1 p.2 * w0 g (u_lift p.1 p.2))) •
          ContinuousLinearMap.snd ℝ ℝ ℝ) p
  hu_lim_right_bot : ∀ s, Tendsto (fun t => u_lift s t) (𝓝[>] s) (𝓝 (σ_plus s))
  hu_lim_right_top : ∀ s, Tendsto (fun t => u_lift s t) (𝓝[<] (s + 1)) (𝓝 (σ_minus s))
  hu_lim_left_top : ∀ t, Tendsto (fun s => u_lift s t) (𝓝[<] t) (𝓝 (σ_plus t))
  hu_lim_left_bot : ∀ t, Tendsto (fun s => u_lift s t) (𝓝[>] (t - 1)) (𝓝 (σ_minus t - 1))
  hCbd : ∃ Cbd > 0, ∀ s t, s < t → t < s + 1 →
    |omega0 (g t - g s) (deriv g s)| / ‖g t - g s‖ ^ 2 ≤ Cbd ∧
    |omega0 (g t - g s) (deriv g t)| / ‖g t - g s‖ ^ 2 ≤ Cbd

/-- First and second partial derivatives of the generating function `L(s, t) = N_K(g(t) - g(s))`
expressed via `ChordBridge`. -/
noncomputable def L1_cb (g : ℝ → Plane) (u_lift : ℝ → ℝ → ℝ) (s t : ℝ) : ℝ :=
  -inner ℝ (pvec g (u_lift s t)) (deriv g s)

noncomputable def L2_cb (g : ℝ → Plane) (u_lift : ℝ → ℝ → ℝ) (s t : ℝ) : ℝ :=
  inner ℝ (pvec g (u_lift s t)) (deriv g t)

noncomputable def L11_cb (g : ℝ → Plane) (u_lift N_chord : ℝ → ℝ → ℝ) (s t : ℝ) : ℝ :=
  (cCoeff g (u_lift s t) / N_chord s t) * (omega0 (g (u_lift s t)) (deriv g s)) ^ 2 -
    inner ℝ (pvec g (u_lift s t)) (deriv (deriv g) s)

noncomputable def L22_cb (g : ℝ → Plane) (u_lift N_chord : ℝ → ℝ → ℝ) (s t : ℝ) : ℝ :=
  (cCoeff g (u_lift s t) / N_chord s t) * (omega0 (g (u_lift s t)) (deriv g t)) ^ 2 +
    inner ℝ (pvec g (u_lift s t)) (deriv (deriv g) t)

noncomputable def L12_cb (g : ℝ → Plane) (u_lift N_chord : ℝ → ℝ → ℝ) (s t : ℝ) : ℝ :=
  -(cCoeff g (u_lift s t) / N_chord s t) *
    omega0 (g (u_lift s t)) (deriv g s) * omega0 (g (u_lift s t)) (deriv g t)

lemma hasDerivAt_pvec_cg {g : ℝ → Plane} (hC2 : ContDiff ℝ 2 g) (hW0 : ∀ s, 0 < w0 g s) (u : ℝ) :
    HasDerivAt (pvec g) ((k0 g u / w0 g u ^ 2) • Jrot (g u)) u := by
  have hC1 : ContDiff ℝ 1 (deriv g) := ((contDiff_succ_iff_deriv (n := 1)).mp hC2).2.2
  have hg := (hC2.differentiable (by norm_num) u).hasDerivAt
  have hg' := (hC1.differentiable one_ne_zero u).hasDerivAt
  let hJCLM : Plane →L[ℝ] Plane :=
    LinearMap.toContinuousLinearMap
      { toFun := Jrot
        map_add' := fun a b => plane_ext (by simp [Jrot]; ring) (by simp [Jrot])
        map_smul' := fun c a => plane_ext (by simp [Jrot]) (by simp [Jrot]) }
  have hJg' : HasDerivAt (fun x => Jrot (deriv g x)) (Jrot (deriv (deriv g) u)) u :=
    hJCLM.hasFDerivAt.comp_hasDerivAt u hg'
  let p0 : Plane →L[ℝ] ℝ := EuclideanSpace.proj (0 : Fin 2)
  let p1 : Plane →L[ℝ] ℝ := EuclideanSpace.proj (1 : Fin 2)
  have hw_deriv : HasDerivAt (w0 g) (omega0 (g u) (deriv (deriv g) u)) u := by
    have hg0 : HasDerivAt (fun x => g x 0) (deriv g u 0) u := p0.hasFDerivAt.comp_hasDerivAt u hg
    have hg1 : HasDerivAt (fun x => g x 1) (deriv g u 1) u := p1.hasFDerivAt.comp_hasDerivAt u hg
    have hd0 : HasDerivAt (fun x => deriv g x 0) (deriv (deriv g) u 0) u := p0.hasFDerivAt.comp_hasDerivAt u hg'
    have hd1 : HasDerivAt (fun x => deriv g x 1) (deriv (deriv g) u 1) u := p1.hasFDerivAt.comp_hasDerivAt u hg'
    exact ((hg0.mul hd1).sub (hg1.mul hd0)).congr_deriv (by simp only [omega0]; ring)
  have hcoef : HasDerivAt (fun x => (-1 : ℝ) / w0 g x)
      (omega0 (g u) (deriv (deriv g) u) / w0 g u ^ 2) u := by
    have h := (hasDerivAt_const u (-1 : ℝ)).div hw_deriv (hW0 u).ne'
    exact h.congr_deriv (by ring)
  have hp := hcoef.smul hJg'
  refine hp.congr_deriv ?_
  have hwne : w0 g u ≠ 0 := (hW0 u).ne'
  apply plane_ext
  · simp only [PiLp.add_apply, PiLp.smul_apply, smul_eq_mul, Jrot_zero, omega0, k0, w0]
    field_simp [hwne]; ring
  · simp only [PiLp.add_apply, PiLp.smul_apply, smul_eq_mul, Jrot_one, omega0, k0, w0]
    field_simp [hwne]; ring

lemma chord_signs_of_bridge {g : ℝ → Plane} {L : ℝ} (CB : ChordBridge g L)
    (hPer : Function.Periodic g 1) (hW0 : ∀ s, 0 < w0 g s)
    (hStrict : ∀ s t, s < t → t < s + 1 → inner ℝ (pvec g s) (g t) < 1)
    {s t : ℝ} (hst : s < t) (hts1 : t < s + 1) :
    omega0 (g (CB.u_lift s t)) (deriv g s) < 0 ∧ 0 < omega0 (g (CB.u_lift s t)) (deriv g t) := by
  obtain ⟨hN_pos, hN_eq⟩ := CB.hN_pos_eq s t hst hts1
  have hs_lt : inner ℝ (pvec g s) (g t - g s) < 0 := by
    rw [inner_sub_right, inner_pvec_self g s (hW0 s).ne']; linarith [hStrict s t hst hts1]
  have hs_eq : inner ℝ (pvec g s) (g t - g s) =
      (CB.N_chord s t / w0 g s) * omega0 (g (CB.u_lift s t)) (deriv g s) := by
    rw [hN_eq, real_inner_smul_right, pvec, real_inner_smul_left, inner_Jrot]
    have hanti : omega0 (deriv g s) (g (CB.u_lift s t)) = -omega0 (g (CB.u_lift s t)) (deriv g s) := by
      simp [omega0]; ring
    rw [hanti]; ring
  have h1 : omega0 (g (CB.u_lift s t)) (deriv g s) < 0 := by
    rw [hs_eq] at hs_lt
    have hfac : 0 < CB.N_chord s t / w0 g s := div_pos hN_pos (hW0 s)
    nlinarith
  have ht_lt : inner ℝ (pvec g t) (g s - g t) < 0 := by
    have hst' := hStrict t (s + 1) hts1 (by linarith)
    rw [hPer s] at hst'
    rw [inner_sub_right, inner_pvec_self g t (hW0 t).ne']; linarith
  have ht_eq : inner ℝ (pvec g t) (g s - g t) =
      -(CB.N_chord s t / w0 g t) * omega0 (g (CB.u_lift s t)) (deriv g t) := by
    have hneg : g s - g t = -(g t - g s) := by abel
    rw [hneg, inner_neg_right, hN_eq, real_inner_smul_right, pvec, real_inner_smul_left, inner_Jrot]
    have hanti : omega0 (deriv g t) (g (CB.u_lift s t)) = -omega0 (g (CB.u_lift s t)) (deriv g t) := by
      simp [omega0]; ring
    rw [hanti]; ring
  have h2 : 0 < omega0 (g (CB.u_lift s t)) (deriv g t) := by
    rw [ht_eq] at ht_lt
    have hfac : 0 < CB.N_chord s t / w0 g t := div_pos hN_pos (hW0 t)
    nlinarith
  exact ⟨h1, h2⟩

lemma exists_k0_pos_Ioo {g : ℝ → Plane} (hC2 : ContDiff ℝ 2 g) (hW0 : ∀ s, 0 < w0 g s)
    (hK0 : ∀ s, 0 ≤ k0 g s)
    (hStrict : ∀ s t, s < t → t < s + 1 → inner ℝ (pvec g s) (g t) < 1)
    {a b : ℝ} (hab : a < b) : ∃ u ∈ Ioo a b, 0 < k0 g u := by
  by_contra hnone; push Not at hnone
  set a₁ := (2 * a + b) / 3
  set b₁ := min ((a + 2 * b) / 3) (a₁ + 1 / 2)
  have ha_a₁ : a < a₁ := by dsimp [a₁]; linarith
  have ha₁_b₁ : a₁ < b₁ := lt_min (by dsimp [a₁]; linarith) (by linarith)
  have hb₁_b : b₁ < b := lt_of_le_of_lt (min_le_left _ _) (by linarith)
  have hb₁_a₁1 : b₁ < a₁ + 1 := lt_of_le_of_lt (min_le_right _ _) (by linarith)
  have hp_deriv0 : ∀ u ∈ uIcc a₁ b₁, HasDerivAt (pvec g) (0 : Plane) u := fun u hu => by
    rw [uIcc_of_le ha₁_b₁.le] at hu
    have hu_ioo : u ∈ Ioo a b := ⟨lt_of_lt_of_le ha_a₁ hu.1, lt_of_le_of_lt hu.2 hb₁_b⟩
    have hk0 : k0 g u = 0 := le_antisymm (hnone u hu_ioo) (hK0 u)
    simpa [hk0] using hasDerivAt_pvec_cg hC2 hW0 u
  have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt hp_deriv0
    (intervalIntegrable_const (μ := volume))
  rw [intervalIntegral.integral_zero] at hftc
  have hp_eq : pvec g b₁ = pvec g a₁ := sub_eq_zero.mp hftc.symm
  have h1 : inner ℝ (pvec g a₁) (g b₁) = 1 := by
    rw [← hp_eq]; exact inner_pvec_self g b₁ (hW0 b₁).ne'
  linarith [hStrict a₁ b₁ ha₁_b₁ hb₁_a₁1]

lemma cb_u_lift_d1 {g : ℝ → Plane} {L : ℝ} (CB : ChordBridge g L) {s t : ℝ} (hst : s < t) (hts1 : t < s + 1) :
    HasDerivAt (fun x => CB.u_lift x t)
      (-omega0 (g (CB.u_lift s t)) (deriv g s) / (CB.N_chord s t * w0 g (CB.u_lift s t))) s := by
  have h := (CB.hu_fderiv (s, t) ⟨hst, hts1⟩).comp_hasDerivAt s
    ((hasDerivAt_id s).prodMk (hasDerivAt_const s t))
  simpa [Function.comp_def] using h

lemma cb_u_lift_d2 {g : ℝ → Plane} {L : ℝ} (CB : ChordBridge g L) {s t : ℝ} (hst : s < t) (hts1 : t < s + 1) :
    HasDerivAt (fun y => CB.u_lift s y)
      (omega0 (g (CB.u_lift s t)) (deriv g t) / (CB.N_chord s t * w0 g (CB.u_lift s t))) t := by
  have h := (CB.hu_fderiv (s, t) ⟨hst, hts1⟩).comp_hasDerivAt t
    ((hasDerivAt_const t s).prodMk (hasDerivAt_id t))
  simpa [Function.comp_def] using h

lemma cb_N_chord_eq_gauge {K : Set Plane} (hCompact : IsCompact K) (hConvex : Convex ℝ K)
    (hOrigin : (0 : Plane) ∈ interior K) (γ : BoundaryParametrization K)
    {L : ℝ} (CB : ChordBridge (boundaryLift γ) L)
    {s t : ℝ} (hst : s < t) (hts1 : t < s + 1) :
    gauge K (boundaryLift γ t - boundaryLift γ s) = CB.N_chord s t := by
  obtain ⟨_, _, _, _, _, _, _, _, _, hmem_fr, _, _⟩ := gauge_body_props hCompact hConvex hOrigin
  obtain ⟨hN_pos, hN_eq⟩ := CB.hN_pos_eq s t hst hts1
  have hfr : boundaryLift γ (CB.u_lift s t) ∈ frontier K := (γ (CB.u_lift s t : BoundaryCircle)).2
  rw [hN_eq, gauge_smul_of_nonneg hN_pos.le, smul_eq_mul, (hmem_fr _).mp hfr, mul_one]

lemma cb_hasDerivAt_gauge_left {K : Set Plane} (hCompact : IsCompact K) (hConvex : Convex ℝ K)
    (hOrigin : (0 : Plane) ∈ interior K) (γ : BoundaryParametrization K)
    (hC2 : ContDiff ℝ 2 (boundaryLift γ)) (hW0 : ∀ s, 0 < w0 (boundaryLift γ) s)
    {L : ℝ} (CB : ChordBridge (boundaryLift γ) L)
    {s t : ℝ} (hst : s < t) (hts1 : t < s + 1) :
    HasDerivAt (fun x => gauge K (boundaryLift γ t - boundaryLift γ x))
      (L1_cb (boundaryLift γ) CB.u_lift s t) s := by
  have hev : (fun x => gauge K (boundaryLift γ t - boundaryLift γ x)) =ᶠ[𝓝 s]
      (fun x => inner ℝ (pvec (boundaryLift γ) (CB.u_lift x t)) (boundaryLift γ t - boundaryLift γ x)) := by
    filter_upwards [Ioo_mem_nhds (by linarith : t - 1 < s) hst] with x hx
    have hx1 : x < t := hx.2
    have hx2 : t < x + 1 := by linarith [hx.1]
    rw [cb_N_chord_eq_gauge hCompact hConvex hOrigin γ CB hx1 hx2]
    obtain ⟨_, hN_eq⟩ := CB.hN_pos_eq x t hx1 hx2
    rw [hN_eq, real_inner_smul_right, inner_pvec_self (boundaryLift γ) _ (hW0 _).ne', mul_one]
  have hd_u := cb_u_lift_d1 CB hst hts1
  have hd_p : HasDerivAt (fun x => pvec (boundaryLift γ) (CB.u_lift x t))
      ((-omega0 (boundaryLift γ (CB.u_lift s t)) (deriv (boundaryLift γ) s) /
          (CB.N_chord s t * w0 (boundaryLift γ) (CB.u_lift s t))) •
        ((k0 (boundaryLift γ) (CB.u_lift s t) / w0 (boundaryLift γ) (CB.u_lift s t) ^ 2) •
          Jrot (boundaryLift γ (CB.u_lift s t)))) s := by
    simpa [Function.comp_def] using (hasDerivAt_pvec_cg hC2 hW0 (CB.u_lift s t)).scomp s hd_u
  have hd_chord : HasDerivAt (fun x => boundaryLift γ t - boundaryLift γ x) (-deriv (boundaryLift γ) s) s :=
    (hasDerivAt_const s (boundaryLift γ t)).sub ((hC2.differentiable (by norm_num) s).hasDerivAt) |>.congr_deriv (by abel)
  have hd_in := hd_p.inner ℝ hd_chord
  refine (hd_in.congr_of_eventuallyEq hev).congr_deriv ?_
  obtain ⟨_, hN_eq⟩ := CB.hN_pos_eq s t hst hts1
  rw [hN_eq, inner_neg_right, real_inner_smul_left, real_inner_smul_left, real_inner_smul_right, inner_Jrot]
  have h0 : omega0 (boundaryLift γ (CB.u_lift s t)) (boundaryLift γ (CB.u_lift s t)) = 0 := by simp [omega0]; ring
  rw [h0, mul_zero, mul_zero, mul_zero, add_zero]; rfl

lemma cb_hasDerivAt_gauge_right {K : Set Plane} (hCompact : IsCompact K) (hConvex : Convex ℝ K)
    (hOrigin : (0 : Plane) ∈ interior K) (γ : BoundaryParametrization K)
    (hC2 : ContDiff ℝ 2 (boundaryLift γ)) (hW0 : ∀ s, 0 < w0 (boundaryLift γ) s)
    {L : ℝ} (CB : ChordBridge (boundaryLift γ) L)
    {s t : ℝ} (hst : s < t) (hts1 : t < s + 1) :
    HasDerivAt (fun y => gauge K (boundaryLift γ y - boundaryLift γ s))
      (L2_cb (boundaryLift γ) CB.u_lift s t) t := by
  have hev : (fun y => gauge K (boundaryLift γ y - boundaryLift γ s)) =ᶠ[𝓝 t]
      (fun y => inner ℝ (pvec (boundaryLift γ) (CB.u_lift s y)) (boundaryLift γ y - boundaryLift γ s)) := by
    filter_upwards [Ioo_mem_nhds hst hts1] with y hy
    rw [cb_N_chord_eq_gauge hCompact hConvex hOrigin γ CB hy.1 hy.2]
    obtain ⟨_, hN_eq⟩ := CB.hN_pos_eq s y hy.1 hy.2
    rw [hN_eq, real_inner_smul_right, inner_pvec_self (boundaryLift γ) _ (hW0 _).ne', mul_one]
  have hd_u := cb_u_lift_d2 CB hst hts1
  have hd_p : HasDerivAt (fun y => pvec (boundaryLift γ) (CB.u_lift s y))
      ((omega0 (boundaryLift γ (CB.u_lift s t)) (deriv (boundaryLift γ) t) /
          (CB.N_chord s t * w0 (boundaryLift γ) (CB.u_lift s t))) •
        ((k0 (boundaryLift γ) (CB.u_lift s t) / w0 (boundaryLift γ) (CB.u_lift s t) ^ 2) •
          Jrot (boundaryLift γ (CB.u_lift s t)))) t := by
    simpa [Function.comp_def] using (hasDerivAt_pvec_cg hC2 hW0 (CB.u_lift s t)).scomp t hd_u
  have hd_chord : HasDerivAt (fun y => boundaryLift γ y - boundaryLift γ s) (deriv (boundaryLift γ) t) t :=
    ((hC2.differentiable (by norm_num) t).hasDerivAt).sub (hasDerivAt_const t (boundaryLift γ s)) |>.congr_deriv (by abel)
  have hd_in := hd_p.inner ℝ hd_chord
  refine (hd_in.congr_of_eventuallyEq hev).congr_deriv ?_
  obtain ⟨_, hN_eq⟩ := CB.hN_pos_eq s t hst hts1
  rw [hN_eq, real_inner_smul_left, real_inner_smul_left, real_inner_smul_right, inner_Jrot]
  have h0 : omega0 (boundaryLift γ (CB.u_lift s t)) (boundaryLift γ (CB.u_lift s t)) = 0 := by simp [omega0]; ring
  rw [h0, mul_zero, mul_zero, mul_zero, add_zero]; rfl

lemma cb_second_derivs {g : ℝ → Plane} {L : ℝ} (CB : ChordBridge g L)
    (hC2 : ContDiff ℝ 2 g) (hW0 : ∀ s, 0 < w0 g s)
    {s t : ℝ} (hst : s < t) (hts1 : t < s + 1) :
    HasDerivAt (fun x => L1_cb g CB.u_lift x t) (L11_cb g CB.u_lift CB.N_chord s t) s ∧
    HasDerivAt (fun y => L1_cb g CB.u_lift s y) (L12_cb g CB.u_lift CB.N_chord s t) t ∧
    HasDerivAt (fun x => L2_cb g CB.u_lift x t) (L12_cb g CB.u_lift CB.N_chord s t) s ∧
    HasDerivAt (fun y => L2_cb g CB.u_lift s y) (L22_cb g CB.u_lift CB.N_chord s t) t := by
  have hC1 : ContDiff ℝ 1 (deriv g) := ((contDiff_succ_iff_deriv (n := 1)).mp hC2).2.2
  have hd_u1 := cb_u_lift_d1 CB hst hts1
  have hd_u2 := cb_u_lift_d2 CB hst hts1
  have hd_p1 := (hasDerivAt_pvec_cg hC2 hW0 (CB.u_lift s t)).scomp s hd_u1
  have hd_p2 := (hasDerivAt_pvec_cg hC2 hW0 (CB.u_lift s t)).scomp t hd_u2
  have hd_g's : HasDerivAt (deriv g) (deriv (deriv g) s) s := (hC1.differentiable one_ne_zero s).hasDerivAt
  have hd_g't : HasDerivAt (deriv g) (deriv (deriv g) t) t := (hC1.differentiable one_ne_zero t).hasDerivAt
  refine ⟨?_, ?_, ?_, ?_⟩
  · have h := (hd_p1.inner ℝ hd_g's).neg
    refine h.congr_deriv ?_
    simp only [L11_cb, cCoeff, Function.comp_def, real_inner_smul_left, inner_Jrot]; ring
  · have h := (hd_p2.inner ℝ (hasDerivAt_const t (deriv g s))).neg
    refine h.congr_deriv ?_
    simp only [L12_cb, cCoeff, Function.comp_def, inner_zero_right, zero_add, real_inner_smul_left, inner_Jrot]; ring
  · have h := hd_p1.inner ℝ (hasDerivAt_const s (deriv g t))
    refine h.congr_deriv ?_
    simp only [L12_cb, cCoeff, Function.comp_def, inner_zero_right, zero_add, real_inner_smul_left, inner_Jrot]; ring
  · have h := hd_p2.inner ℝ hd_g't
    refine h.congr_deriv ?_
    simp only [L22_cb, cCoeff, Function.comp_def, real_inner_smul_left, inner_Jrot]; ring

lemma cb_uniform_bounds {g : ℝ → Plane} {L : ℝ} (CB : ChordBridge g L)
    (hL : 0 < L) (hPer : Function.Periodic g 1) (hC2 : ContDiff ℝ 2 g)
    (hSpeed : ∀ s, ‖deriv g s‖ = L) (hW0 : ∀ s, 0 < w0 g s) (hK0 : ∀ s, 0 ≤ k0 g s) :
    ∃ C > 0, ∀ s t, s < t → t < s + 1 →
      |L11_cb g CB.u_lift CB.N_chord s t| ≤ C ∧
      |L22_cb g CB.u_lift CB.N_chord s t| ≤ C ∧
      |L12_cb g CB.u_lift CB.N_chord s t| ≤ C := by
  have hC1 : ContDiff ℝ 1 (deriv g) := ((contDiff_succ_iff_deriv (n := 1)).mp hC2).2.2
  have hg''_cont : Continuous (deriv (deriv g)) := ((contDiff_succ_iff_deriv (n := 0)).mp hC1).2.2.continuous
  have hw_cont : Continuous (w0 g) :=
    (((EuclideanSpace.proj 0).continuous.comp hC2.continuous).mul
      ((EuclideanSpace.proj 1).continuous.comp hC1.continuous)).sub
    (((EuclideanSpace.proj 1).continuous.comp hC2.continuous).mul
      ((EuclideanSpace.proj 0).continuous.comp hC1.continuous))
  have hk_cont : Continuous (k0 g) :=
    (((EuclideanSpace.proj 0).continuous.comp hC1.continuous).mul
      ((EuclideanSpace.proj 1).continuous.comp hg''_cont)).sub
    (((EuclideanSpace.proj 1).continuous.comp hC1.continuous).mul
      ((EuclideanSpace.proj 0).continuous.comp hg''_cont))
  have hp_cont : Continuous (pvec g) :=
    continuous_iff_continuousAt.mpr fun u => (hasDerivAt_pvec_cg hC2 hW0 u).continuousAt
  have hc_cont : Continuous (cCoeff g) := hk_cont.div (hw_cont.pow 3) (fun u => pow_ne_zero 3 (hW0 u).ne')
  have hper_bdd : ∀ {f : ℝ → ℝ}, Continuous f → Function.Periodic f 1 → ∃ M > 0, ∀ x, |f x| ≤ M := by
    intro f hf hfp
    obtain ⟨x0, _, hx0⟩ := isCompact_Icc.exists_isMaxOn (nonempty_Icc.mpr (by norm_num : (0:ℝ) ≤ 1))
      hf.abs.continuousOn
    refine ⟨|f x0| + 1, by positivity, fun x => ?_⟩
    have hf_fr : f (Int.fract x) = f x := by
      have : ∀ k : ℤ, ∀ y : ℝ, f (y + (k : ℝ)) = f y := fun k y => by
        simpa [zsmul_eq_mul, mul_one] using hfp.int_mul k y
      have := this (-⌊x⌋) x
      rw [Int.fract]; simpa [sub_eq_add_neg] using this
    rw [← hf_fr]
    exact (hx0 ⟨Int.fract_nonneg x, (Int.fract_lt_one x).le⟩).trans (by linarith)
  obtain ⟨Rmax, hRmax_pos, hRmax⟩ := hper_bdd hC2.continuous.norm (fun x => by simp [hPer x])
  obtain ⟨Mc, hMc_pos, hMc⟩ := hper_bdd hc_cont (fun x => by
    simp only [cCoeff, k0, w0, hPer x, periodic_deriv_cg hPer x, periodic_deriv_cg (periodic_deriv_cg hPer) x])
  obtain ⟨Mp, hMp_pos, hMp⟩ := hper_bdd hp_cont.norm (fun x => by
    simp only [pvec, w0, hPer x, periodic_deriv_cg hPer x])
  obtain ⟨M2, hM2_pos, hM2⟩ := hper_bdd hg''_cont.norm (fun x => by
    simp only [periodic_deriv_cg (periodic_deriv_cg hPer) x])
  obtain ⟨Cbd, hCbd_pos, hCbd⟩ := CB.hCbd
  have hω_le : ∀ u v : Plane, |omega0 u v| ≤ ‖u‖ * ‖v‖ := fun u v => by
    rw [← inner_Jrot]
    have hJnorm : ‖Jrot u‖ = ‖u‖ := by
      have hsq : ‖Jrot u‖ ^ 2 = ‖u‖ ^ 2 := by rw [norm_sq_plane, norm_sq_plane]; simp [Jrot]; ring
      nlinarith [norm_nonneg (Jrot u), norm_nonneg u]
    calc |inner ℝ (Jrot u) v| ≤ ‖Jrot u‖ * ‖v‖ := abs_real_inner_le_norm (Jrot u) v
      _ = ‖u‖ * ‖v‖ := by rw [hJnorm]
  refine ⟨Mc * (Cbd * Rmax ^ 2) * (Rmax * L) + Mp * M2 + 1, by positivity, fun s t hst hts1 => ?_⟩
  obtain ⟨hN_pos, hN_eq⟩ := CB.hN_pos_eq s t hst hts1
  set u := CB.u_lift s t
  set N := CB.N_chord s t
  have hgu_le : ‖g u‖ ≤ Rmax := by have := hRmax u; rwa [abs_of_nonneg (norm_nonneg _)] at this
  have hc_nn : 0 ≤ cCoeff g u := div_nonneg (hK0 u) (pow_nonneg (hW0 u).le 3)
  have hc_le : cCoeff g u ≤ Mc := by have := hMc u; rwa [abs_of_nonneg hc_nn] at this
  have hpu_le : ‖pvec g u‖ ≤ Mp := by have := hMp u; rwa [abs_of_nonneg (norm_nonneg _)] at this
  have hnorm_chord : ‖g t - g s‖ = N * ‖g u‖ := by
    rw [hN_eq, norm_smul, Real.norm_of_nonneg hN_pos.le]
  have hgu_pos : 0 < ‖g u‖ := by
    have hne : g u ≠ 0 := fun h0 => by have := hW0 u; rw [w0, h0, omega0] at this; simp at this
    exact norm_pos_iff.mpr hne
  have hdiv_le : ∀ r, (r = s ∨ r = t) → |omega0 (g u) (deriv g r)| / N ≤ Cbd * Rmax ^ 2 := by
    intro r hr
    have hbd_r : |omega0 (g t - g s) (deriv g r)| / ‖g t - g s‖ ^ 2 ≤ Cbd := by
      rcases hr with hr | hr
      · rw [hr]; exact (hCbd s t hst hts1).1
      · rw [hr]; exact (hCbd s t hst hts1).2
    have hω_ch : omega0 (g t - g s) (deriv g r) = N * omega0 (g u) (deriv g r) := by
      rw [hN_eq]; simp [omega0]; ring
    rw [hω_ch, abs_mul, abs_of_pos hN_pos, hnorm_chord, mul_pow] at hbd_r
    have heq : |omega0 (g u) (deriv g r)| / N =
        (N * |omega0 (g u) (deriv g r)| / (N ^ 2 * ‖g u‖ ^ 2)) * ‖g u‖ ^ 2 := by
      field_simp [hN_pos.ne', hgu_pos.ne']
    rw [heq]
    calc (N * |omega0 (g u) (deriv g r)| / (N ^ 2 * ‖g u‖ ^ 2)) * ‖g u‖ ^ 2
        ≤ Cbd * ‖g u‖ ^ 2 := mul_le_mul_of_nonneg_right hbd_r (sq_nonneg _)
      _ ≤ Cbd * Rmax ^ 2 := mul_le_mul_of_nonneg_left (pow_le_pow_left₀ (norm_nonneg _) hgu_le 2) hCbd_pos.le
  have hω_r_le : ∀ r, |omega0 (g u) (deriv g r)| ≤ Rmax * L := fun r =>
    (hω_le _ _).trans (by rw [hSpeed r]; exact mul_le_mul_of_nonneg_right hgu_le hL.le)
  have hprod_le : ∀ r1 r2, (r1 = s ∨ r1 = t) → (r2 = s ∨ r2 = t) →
      |(cCoeff g u / N) * omega0 (g u) (deriv g r1) * omega0 (g u) (deriv g r2)| ≤
        Mc * (Cbd * Rmax ^ 2) * (Rmax * L) := fun r1 r2 hr1 hr2 => by
    have heq : (cCoeff g u / N) * omega0 (g u) (deriv g r1) * omega0 (g u) (deriv g r2) =
        cCoeff g u * (omega0 (g u) (deriv g r1) / N) * omega0 (g u) (deriv g r2) := by ring
    rw [heq, abs_mul, abs_mul, abs_of_nonneg hc_nn, abs_div, abs_of_pos hN_pos]
    exact mul_le_mul (mul_le_mul hc_le (hdiv_le r1 hr1) (by positivity) hMc_pos.le)
      (hω_r_le r2) (abs_nonneg _) (by positivity)
  have hin_le : ∀ r, |inner ℝ (pvec g u) (deriv (deriv g) r)| ≤ Mp * M2 := fun r => by
    have hg''r : ‖deriv (deriv g) r‖ ≤ M2 := by have := hM2 r; rwa [abs_of_nonneg (norm_nonneg _)] at this
    exact (abs_real_inner_le_norm _ _).trans (mul_le_mul hpu_le hg''r (norm_nonneg _) hMp_pos.le)
  refine ⟨?_, ?_, ?_⟩
  · dsimp only [L11_cb]
    have h1 := hprod_le s s (Or.inl rfl) (Or.inl rfl)
    rw [sq, ← mul_assoc]
    calc |(cCoeff g u / N) * omega0 (g u) (deriv g s) * omega0 (g u) (deriv g s) -
            inner ℝ (pvec g u) (deriv (deriv g) s)|
        ≤ |(cCoeff g u / N) * omega0 (g u) (deriv g s) * omega0 (g u) (deriv g s)| +
            |inner ℝ (pvec g u) (deriv (deriv g) s)| := abs_sub _ _
      _ ≤ Mc * (Cbd * Rmax ^ 2) * (Rmax * L) + Mp * M2 := add_le_add h1 (hin_le s)
      _ ≤ _ := by linarith
  · dsimp only [L22_cb]
    have h1 := hprod_le t t (Or.inr rfl) (Or.inr rfl)
    rw [sq, ← mul_assoc]
    calc |(cCoeff g u / N) * omega0 (g u) (deriv g t) * omega0 (g u) (deriv g t) +
            inner ℝ (pvec g u) (deriv (deriv g) t)|
        ≤ |(cCoeff g u / N) * omega0 (g u) (deriv g t) * omega0 (g u) (deriv g t)| +
            |inner ℝ (pvec g u) (deriv (deriv g) t)| := abs_add_le _ _
      _ ≤ Mc * (Cbd * Rmax ^ 2) * (Rmax * L) + Mp * M2 := add_le_add h1 (hin_le t)
      _ ≤ _ := by linarith
  · dsimp only [L12_cb]
    have h1 := hprod_le s t (Or.inl rfl) (Or.inr rfl)
    have hneg : -(cCoeff g u / N) * omega0 (g u) (deriv g s) * omega0 (g u) (deriv g t) =
        -((cCoeff g u / N) * omega0 (g u) (deriv g s) * omega0 (g u) (deriv g t)) := by ring
    rw [hneg, abs_neg]
    nlinarith [hMp_pos, hM2_pos]

lemma cb_cont_and_per {g : ℝ → Plane} {L : ℝ} (CB : ChordBridge g L)
    (hPer : Function.Periodic g 1) (hC2 : ContDiff ℝ 2 g)
    (hW0 : ∀ s, 0 < w0 g s) (hK0 : ∀ s, 0 ≤ k0 g s)
    (hStrict : ∀ s t, s < t → t < s + 1 → inner ℝ (pvec g s) (g t) < 1) :
    ContinuousOn (Function.uncurry (L1_cb g CB.u_lift)) StripSet ∧
    ContinuousOn (Function.uncurry (L2_cb g CB.u_lift)) StripSet ∧
    ContinuousOn (Function.uncurry (L11_cb g CB.u_lift CB.N_chord)) StripSet ∧
    ContinuousOn (Function.uncurry (L22_cb g CB.u_lift CB.N_chord)) StripSet ∧
    ContinuousOn (Function.uncurry (L12_cb g CB.u_lift CB.N_chord)) StripSet ∧
    (∀ s t, s < t → t < s + 1 → L1_cb g CB.u_lift (s + 1) (t + 1) = L1_cb g CB.u_lift s t) ∧
    (∀ s t, s < t → t < s + 1 → L2_cb g CB.u_lift (s + 1) (t + 1) = L2_cb g CB.u_lift s t) ∧
    (∀ s t, s < t → t < s + 1 → L11_cb g CB.u_lift CB.N_chord (s + 1) (t + 1) = L11_cb g CB.u_lift CB.N_chord s t) ∧
    (∀ s t, s < t → t < s + 1 → L22_cb g CB.u_lift CB.N_chord (s + 1) (t + 1) = L22_cb g CB.u_lift CB.N_chord s t) ∧
    (∀ s t, s < t → t < s + 1 → L12_cb g CB.u_lift CB.N_chord (s + 1) (t + 1) = L12_cb g CB.u_lift CB.N_chord s t) ∧
    (∀ s t, s < t → t < s + 1 → 0 ≤ L12_cb g CB.u_lift CB.N_chord s t) ∧
    (∀ s t, s < t → t < s + 1 → 0 < k0 g (CB.u_lift s t) → 0 < L12_cb g CB.u_lift CB.N_chord s t) := by
  have hC1 : ContDiff ℝ 1 (deriv g) := ((contDiff_succ_iff_deriv (n := 1)).mp hC2).2.2
  have hg''_cont : Continuous (deriv (deriv g)) := ((contDiff_succ_iff_deriv (n := 0)).mp hC1).2.2.continuous
  have hg_ne : ∀ u, g u ≠ 0 := fun u h0 => by have := hW0 u; rw [w0, h0, omega0] at this; simp at this
  have hp_cont : Continuous (pvec g) :=
    continuous_iff_continuousAt.mpr fun u => (hasDerivAt_pvec_cg hC2 hW0 u).continuousAt
  have hp_per : Function.Periodic (pvec g) 1 := fun u => by
    simp only [pvec, w0, hPer u, periodic_deriv_cg hPer u]
  have hw_cont : Continuous (w0 g) :=
    (((EuclideanSpace.proj 0).continuous.comp hC2.continuous).mul
      ((EuclideanSpace.proj 1).continuous.comp hC1.continuous)).sub
    (((EuclideanSpace.proj 1).continuous.comp hC2.continuous).mul
      ((EuclideanSpace.proj 0).continuous.comp hC1.continuous))
  have hk_cont : Continuous (k0 g) :=
    (((EuclideanSpace.proj 0).continuous.comp hC1.continuous).mul
      ((EuclideanSpace.proj 1).continuous.comp hg''_cont)).sub
    (((EuclideanSpace.proj 1).continuous.comp hC1.continuous).mul
      ((EuclideanSpace.proj 0).continuous.comp hg''_cont))
  have hc_cont : Continuous (cCoeff g) := hk_cont.div (hw_cont.pow 3) (fun u => pow_ne_zero 3 (hW0 u).ne')
  have hc_per : Function.Periodic (cCoeff g) 1 := fun u => by
    simp only [cCoeff, k0, w0, hPer u, periodic_deriv_cg hPer u, periodic_deriv_cg (periodic_deriv_cg hPer) u]
  have hu_cont : ContinuousOn (fun p : ℝ × ℝ => CB.u_lift p.1 p.2) StripSet :=
    fun p hp => (CB.hu_fderiv p hp).continuousAt.continuousWithinAt
  have hN_cont : ContinuousOn (fun p : ℝ × ℝ => CB.N_chord p.1 p.2) StripSet := by
    have heq : EqOn (fun p : ℝ × ℝ => CB.N_chord p.1 p.2)
        (fun p : ℝ × ℝ => ‖g p.2 - g p.1‖ / ‖g (CB.u_lift p.1 p.2)‖) StripSet := by
      intro p hp
      obtain ⟨hN_pos, hN_eq⟩ := CB.hN_pos_eq p.1 p.2 hp.1 hp.2
      have hnorm : ‖g p.2 - g p.1‖ = CB.N_chord p.1 p.2 * ‖g (CB.u_lift p.1 p.2)‖ := by
        rw [hN_eq, norm_smul, Real.norm_of_nonneg hN_pos.le]
      dsimp only
      rw [hnorm, mul_div_cancel_right₀ _ (norm_ne_zero_iff.mpr (hg_ne _))]
    refine ContinuousOn.congr ?_ heq
    exact (((hC2.continuous.comp continuous_snd).sub (hC2.continuous.comp continuous_fst)).norm.continuousOn).div
      (hC2.continuous.norm.comp_continuousOn hu_cont) (fun p _ => norm_ne_zero_iff.mpr (hg_ne _))
  have hN_per : ∀ s t, s < t → t < s + 1 → CB.N_chord (s + 1) (t + 1) = CB.N_chord s t := by
    intro s t hst hts1
    obtain ⟨hN1, hEq1⟩ := CB.hN_pos_eq s t hst hts1
    obtain ⟨hN2, hEq2⟩ := CB.hN_pos_eq (s + 1) (t + 1) (by linarith) (by linarith)
    rw [hPer s, hPer t, CB.hu_shift s t, hPer] at hEq2
    have hnorm : ‖g t - g s‖ = CB.N_chord (s + 1) (t + 1) * ‖g (CB.u_lift s t)‖ := by
      rw [hEq2, norm_smul, Real.norm_of_nonneg hN2.le]
    have hnorm' : ‖g t - g s‖ = CB.N_chord s t * ‖g (CB.u_lift s t)‖ := by
      rw [hEq1, norm_smul, Real.norm_of_nonneg hN1.le]
    nlinarith [norm_pos_iff.mpr (hg_ne (CB.u_lift s t))]
  have hω_cont_on : ∀ {F1 F2 : ℝ × ℝ → Plane}, ContinuousOn F1 StripSet → ContinuousOn F2 StripSet →
      ContinuousOn (fun p => omega0 (F1 p) (F2 p)) StripSet := fun h1 h2 =>
    (((EuclideanSpace.proj 0).continuous.comp_continuousOn h1).mul
      ((EuclideanSpace.proj 1).continuous.comp_continuousOn h2)).sub
    (((EuclideanSpace.proj 1).continuous.comp_continuousOn h1).mul
      ((EuclideanSpace.proj 0).continuous.comp_continuousOn h2))
  have hcN_cont : ContinuousOn (fun p : ℝ × ℝ => cCoeff g (CB.u_lift p.1 p.2) / CB.N_chord p.1 p.2) StripSet :=
    (hc_cont.comp_continuousOn hu_cont).div hN_cont (fun p hp => (CB.hN_pos_eq p.1 p.2 hp.1 hp.2).1.ne')
  have hωs_cont : ContinuousOn (fun p : ℝ × ℝ => omega0 (g (CB.u_lift p.1 p.2)) (deriv g p.1)) StripSet :=
    hω_cont_on (hC2.continuous.comp_continuousOn hu_cont) (hC1.continuous.comp continuous_fst).continuousOn
  have hωt_cont : ContinuousOn (fun p : ℝ × ℝ => omega0 (g (CB.u_lift p.1 p.2)) (deriv g p.2)) StripSet :=
    hω_cont_on (hC2.continuous.comp_continuousOn hu_cont) (hC1.continuous.comp continuous_snd).continuousOn
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · exact ((hp_cont.comp_continuousOn hu_cont).inner (hC1.continuous.comp continuous_fst).continuousOn).neg
  · exact (hp_cont.comp_continuousOn hu_cont).inner (hC1.continuous.comp continuous_snd).continuousOn
  · exact (hcN_cont.mul (hωs_cont.pow 2)).sub
      ((hp_cont.comp_continuousOn hu_cont).inner (hg''_cont.comp continuous_fst).continuousOn)
  · exact (hcN_cont.mul (hωt_cont.pow 2)).add
      ((hp_cont.comp_continuousOn hu_cont).inner (hg''_cont.comp continuous_snd).continuousOn)
  · exact (hcN_cont.neg.mul hωs_cont).mul hωt_cont
  · intro s t _ _; dsimp only [L1_cb]; rw [CB.hu_shift, hp_per, periodic_deriv_cg hPer]
  · intro s t _ _; dsimp only [L2_cb]; rw [CB.hu_shift, hp_per, periodic_deriv_cg hPer]
  · intro s t h1 h2; dsimp only [L11_cb]
    rw [CB.hu_shift, hc_per, hN_per s t h1 h2, hPer, hp_per, periodic_deriv_cg hPer, periodic_deriv_cg (periodic_deriv_cg hPer)]
  · intro s t h1 h2; dsimp only [L22_cb]
    rw [CB.hu_shift, hc_per, hN_per s t h1 h2, hPer, hp_per, periodic_deriv_cg hPer, periodic_deriv_cg (periodic_deriv_cg hPer)]
  · intro s t h1 h2; dsimp only [L12_cb]
    rw [CB.hu_shift, hc_per, hN_per s t h1 h2, hPer, periodic_deriv_cg hPer, periodic_deriv_cg hPer]
  · intro s t h1 h2
    have ⟨hs_neg, ht_pos⟩ := chord_signs_of_bridge CB hPer hW0 hStrict h1 h2
    have hN_pos := (CB.hN_pos_eq s t h1 h2).1
    have hc_nn : 0 ≤ cCoeff g (CB.u_lift s t) := div_nonneg (hK0 _) (pow_nonneg (hW0 _).le 3)
    dsimp only [L12_cb]
    have hrew : -(cCoeff g (CB.u_lift s t) / CB.N_chord s t) *
        omega0 (g (CB.u_lift s t)) (deriv g s) * omega0 (g (CB.u_lift s t)) (deriv g t) =
      (cCoeff g (CB.u_lift s t) / CB.N_chord s t) *
        (-omega0 (g (CB.u_lift s t)) (deriv g s)) * omega0 (g (CB.u_lift s t)) (deriv g t) := by ring
    rw [hrew]; exact mul_nonneg (mul_nonneg (div_nonneg hc_nn hN_pos.le) (by linarith)) ht_pos.le
  · intro s t h1 h2 hkpos
    have ⟨hs_neg, ht_pos⟩ := chord_signs_of_bridge CB hPer hW0 hStrict h1 h2
    have hN_pos := (CB.hN_pos_eq s t h1 h2).1
    have hc_pos : 0 < cCoeff g (CB.u_lift s t) := div_pos hkpos (pow_pos (hW0 _) 3)
    dsimp only [L12_cb]
    have hrew : -(cCoeff g (CB.u_lift s t) / CB.N_chord s t) *
        omega0 (g (CB.u_lift s t)) (deriv g s) * omega0 (g (CB.u_lift s t)) (deriv g t) =
      (cCoeff g (CB.u_lift s t) / CB.N_chord s t) *
        (-omega0 (g (CB.u_lift s t)) (deriv g s)) * omega0 (g (CB.u_lift s t)) (deriv g t) := by ring
    rw [hrew]; exact mul_pos (mul_pos (div_pos hc_pos hN_pos) (by linarith)) ht_pos

lemma cb_strict_mono {g : ℝ → Plane} {L : ℝ} (CB : ChordBridge g L)
    (hPer : Function.Periodic g 1) (hC2 : ContDiff ℝ 2 g)
    (hW0 : ∀ s, 0 < w0 g s) (hK0 : ∀ s, 0 ≤ k0 g s)
    (hStrict : ∀ s t, s < t → t < s + 1 → inner ℝ (pvec g s) (g t) < 1) :
    (∀ t, StrictMonoOn (fun s => CB.u_lift s t) (Ioo (t - 1) t)) ∧
    (∀ s, StrictMonoOn (fun t => CB.u_lift s t) (Ioo s (s + 1))) ∧
    (∀ t, StrictMonoOn (fun s => L2_cb g CB.u_lift s t) (Ioo (t - 1) t)) ∧
    (∀ s, StrictMonoOn (fun t => L1_cb g CB.u_lift s t) (Ioo s (s + 1))) := by
  obtain ⟨_, _, _, _, hL12_cont, _, _, _, _, _, hL12_nonneg, hL12_pos_of_k0⟩ :=
    cb_cont_and_per CB hPer hC2 hW0 hK0 hStrict
  have hu_mono_left : ∀ t, StrictMonoOn (fun s => CB.u_lift s t) (Ioo (t - 1) t) := fun t => by
    refine strictMonoOn_of_deriv_pos (convex_Ioo (t - 1) t) ?_ ?_
    · exact fun s hs => (cb_u_lift_d1 CB hs.2 (by linarith [hs.1])).continuousAt.continuousWithinAt
    · intro s hs; rw [interior_Ioo] at hs
      rw [(cb_u_lift_d1 CB hs.2 (by linarith [hs.1])).deriv]
      have ⟨hs_neg, _⟩ := chord_signs_of_bridge CB hPer hW0 hStrict hs.2 (by linarith [hs.1])
      exact div_pos (by linarith) (mul_pos (CB.hN_pos_eq s t hs.2 (by linarith [hs.1])).1 (hW0 _))
  have hu_mono_right : ∀ s, StrictMonoOn (fun t => CB.u_lift s t) (Ioo s (s + 1)) := fun s => by
    refine strictMonoOn_of_deriv_pos (convex_Ioo s (s + 1)) ?_ ?_
    · exact fun t ht => (cb_u_lift_d2 CB ht.1 ht.2).continuousAt.continuousWithinAt
    · intro t ht; rw [interior_Ioo] at ht
      rw [(cb_u_lift_d2 CB ht.1 ht.2).deriv]
      have ⟨_, ht_pos⟩ := chord_signs_of_bridge CB hPer hW0 hStrict ht.1 ht.2
      exact div_pos ht_pos (mul_pos (CB.hN_pos_eq s t ht.1 ht.2).1 (hW0 _))
  have hL2_mono : ∀ t, StrictMonoOn (fun s => L2_cb g CB.u_lift s t) (Ioo (t - 1) t) := by
    intro t
    have hweak : MonotoneOn (fun s => L2_cb g CB.u_lift s t) (Ioo (t - 1) t) := by
      refine monotoneOn_of_deriv_nonneg (convex_Ioo (t - 1) t) ?_ ?_ ?_
      · exact fun s hs => (cb_second_derivs CB hC2 hW0 hs.2 (by linarith [hs.1])).2.2.1.continuousAt.continuousWithinAt
      · exact fun s hs => by
          rw [interior_Ioo] at hs
          exact (cb_second_derivs CB hC2 hW0 hs.2 (by linarith [hs.1])).2.2.1.differentiableAt.differentiableWithinAt
      · intro s hs; rw [interior_Ioo] at hs
        rw [(cb_second_derivs CB hC2 hW0 hs.2 (by linarith [hs.1])).2.2.1.deriv]
        exact hL12_nonneg s t hs.2 (by linarith [hs.1])
    intro s1 hs1 s2 hs2 hs12
    rcases lt_or_eq_of_le (hweak hs1 hs2 hs12.le) with hlt | heq
    · exact hlt
    · exfalso
      have hu12 : CB.u_lift s1 t < CB.u_lift s2 t := hu_mono_left t hs1 hs2 hs12
      obtain ⟨u0, hu0_mem, hk0_pos⟩ := exists_k0_pos_Ioo hC2 hW0 hK0 hStrict hu12
      have hu_cont_sub : ContinuousOn (fun s => CB.u_lift s t) (Icc s1 s2) :=
        fun s hs => (cb_u_lift_d1 CB (lt_of_le_of_lt hs.2 hs2.2)
          (by linarith [hs1.1, hs.1])).continuousAt.continuousWithinAt
      obtain ⟨x0, hx0_mem, hx0_eq⟩ := intermediate_value_Ioo hs12.le hu_cont_sub hu0_mem
      dsimp only at hx0_eq
      have hL12_c : ContinuousOn (fun s => L12_cb g CB.u_lift CB.N_chord s t) (Icc s1 s2) := by
        change ContinuousOn (Function.uncurry (L12_cb g CB.u_lift CB.N_chord) ∘ fun x : ℝ => (x, t)) (Icc s1 s2)
        exact hL12_cont.comp (continuous_id.prodMk continuous_const).continuousOn
          (fun x hx => ⟨lt_of_le_of_lt hx.2 hs2.2, by linarith [hs1.1, hx.1]⟩)
      have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt
        (fun s hs => by
          rw [uIcc_of_le hs12.le] at hs
          exact (cb_second_derivs CB hC2 hW0 (lt_of_le_of_lt hs.2 hs2.2) (by linarith [hs1.1, hs.1])).2.2.1)
        (hL12_c.intervalIntegrable_of_Icc hs12.le)
      have hpos : 0 < ∫ s in s1..s2, L12_cb g CB.u_lift CB.N_chord s t :=
        intervalIntegral.integral_pos hs12 hL12_c
          (fun s hs => hL12_nonneg s t (lt_of_le_of_lt hs.2 hs2.2) (by linarith [hs1.1, hs.1]))
          ⟨x0, Ioo_subset_Icc_self hx0_mem, hL12_pos_of_k0 x0 t (lt_trans hx0_mem.2 hs2.2)
            (by linarith [hs1.1, hx0_mem.1]) (by rwa [hx0_eq])⟩
      linarith
  have hL1_mono : ∀ s, StrictMonoOn (fun t => L1_cb g CB.u_lift s t) (Ioo s (s + 1)) := by
    intro s
    have hweak : MonotoneOn (fun t => L1_cb g CB.u_lift s t) (Ioo s (s + 1)) := by
      refine monotoneOn_of_deriv_nonneg (convex_Ioo s (s + 1)) ?_ ?_ ?_
      · exact fun t ht => (cb_second_derivs CB hC2 hW0 ht.1 ht.2).2.1.continuousAt.continuousWithinAt
      · exact fun t ht => by
          rw [interior_Ioo] at ht
          exact (cb_second_derivs CB hC2 hW0 ht.1 ht.2).2.1.differentiableAt.differentiableWithinAt
      · intro t ht; rw [interior_Ioo] at ht
        rw [(cb_second_derivs CB hC2 hW0 ht.1 ht.2).2.1.deriv]
        exact hL12_nonneg s t ht.1 ht.2
    intro t1 ht1 t2 ht2 ht12
    rcases lt_or_eq_of_le (hweak ht1 ht2 ht12.le) with hlt | heq
    · exact hlt
    · exfalso
      have hu12 : CB.u_lift s t1 < CB.u_lift s t2 := hu_mono_right s ht1 ht2 ht12
      obtain ⟨u0, hu0_mem, hk0_pos⟩ := exists_k0_pos_Ioo hC2 hW0 hK0 hStrict hu12
      have hu_cont_sub : ContinuousOn (fun t => CB.u_lift s t) (Icc t1 t2) :=
        fun t ht => (cb_u_lift_d2 CB (lt_of_lt_of_le ht1.1 ht.1)
          (lt_of_le_of_lt ht.2 ht2.2)).continuousAt.continuousWithinAt
      obtain ⟨y0, hy0_mem, hy0_eq⟩ := intermediate_value_Ioo ht12.le hu_cont_sub hu0_mem
      dsimp only at hy0_eq
      have hL12_c : ContinuousOn (fun t => L12_cb g CB.u_lift CB.N_chord s t) (Icc t1 t2) := by
        change ContinuousOn (Function.uncurry (L12_cb g CB.u_lift CB.N_chord) ∘ fun y : ℝ => (s, y)) (Icc t1 t2)
        exact hL12_cont.comp (continuous_const.prodMk continuous_id).continuousOn
          (fun y hy => ⟨lt_of_lt_of_le ht1.1 hy.1, lt_of_le_of_lt hy.2 ht2.2⟩)
      have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt
        (fun t ht => by
          rw [uIcc_of_le ht12.le] at ht
          exact (cb_second_derivs CB hC2 hW0 (lt_of_lt_of_le ht1.1 ht.1) (lt_of_le_of_lt ht.2 ht2.2)).2.1)
        (hL12_c.intervalIntegrable_of_Icc ht12.le)
      have hpos : 0 < ∫ t in t1..t2, L12_cb g CB.u_lift CB.N_chord s t :=
        intervalIntegral.integral_pos ht12 hL12_c
          (fun t ht => hL12_nonneg s t (lt_of_lt_of_le ht1.1 ht.1.le) (lt_of_le_of_lt ht.2 ht2.2))
          ⟨y0, Ioo_subset_Icc_self hy0_mem, hL12_pos_of_k0 s y0 (lt_trans ht1.1 hy0_mem.1)
            (lt_trans hy0_mem.2 ht2.2) (by rwa [hy0_eq])⟩
      linarith
  exact ⟨hu_mono_left, hu_mono_right, hL2_mono, hL1_mono⟩

/-! ### Part 5: Twist Lift Construction from `IsBilliardMap` + `ChordBridge` -/

/-- Exact mirror of `Birkhoff.TwistLift`, constructed from the generating function `L`. -/
structure TwistData (T : Phase ≃ₜ Phase) where
  x2 : ℝ → ℝ → ℝ
  x0 : ℝ → ℝ → ℝ
  hx2_strip : ∀ s t, s < t → t < s + 1 → t < x2 s t ∧ x2 s t < t + 1
  hx0_strip : ∀ s t, s < t → t < s + 1 → x0 s t < s ∧ s < x0 s t + 1
  hx2_cont : ContinuousOn (Function.uncurry x2) StripSet
  hx0_cont : ContinuousOn (Function.uncurry x0) StripSet
  hx2_per : ∀ s t, s < t → t < s + 1 → x2 (s + 1) (t + 1) = x2 s t + 1
  hx0_per : ∀ s t, s < t → t < s + 1 → x0 (s + 1) (t + 1) = x0 s t + 1
  hx2_lift : ∀ p : StripSet, T (qStripSub p) = qStrip (p.1.2, x2 p.1.1 p.1.2) (hx2_strip _ _ p.2.1 p.2.2)
  hx0_lift : ∀ p : StripSet, T.symm (qStripSub p) = qStrip (x0 p.1.1 p.1.2, p.1.1) (hx0_strip _ _ p.2.1 p.2.2)
  hx0_x2 : ∀ s t, s < t → t < s + 1 → x0 t (x2 s t) = s
  hx2_x0 : ∀ s t, s < t → t < s + 1 → x2 (x0 s t) s = t
  hx2_anti : ∀ t, StrictAntiOn (fun s => x2 s t) (Ioo (t - 1) t)
  hx0_anti : ∀ s, StrictAntiOn (fun t => x0 s t) (Ioo s (s + 1))
  hx2_lim_top : ∀ t, Tendsto (fun s => x2 s t) (𝓝[>] (t - 1)) (𝓝 (t + 1))
  hx2_lim_bot : ∀ t, Tendsto (fun s => x2 s t) (𝓝[<] t) (𝓝 t)
  hx0_lim_bot : ∀ s, Tendsto (fun t => x0 s t) (𝓝[>] s) (𝓝 s)
  hx0_lim_top : ∀ s, Tendsto (fun t => x0 s t) (𝓝[<] (s + 1)) (𝓝 (s - 1))

def TwistData.fwd {T : Phase ≃ₜ Phase} (TD : TwistData T) (p : ℝ × ℝ) : ℝ × ℝ := (p.2, TD.x2 p.1 p.2)
def TwistData.bwd {T : Phase ≃ₜ Phase} (TD : TwistData T) (p : ℝ × ℝ) : ℝ × ℝ := (TD.x0 p.1 p.2, p.1)

set_option maxHeartbeats 400000 in
/-- Build `TwistData T` and Euler–Lagrange relation from `IsBilliardMap γ T` and `ChordBridge`. -/
theorem build_twist_data
    {K : Set Plane} (hCompact : IsCompact K) (hConvex : StrictConvex ℝ K)
    (hOrigin : (0 : Plane) ∈ interior K)
    {γ : BoundaryParametrization K} {T : Phase ≃ₜ Phase}
    (hBilliard : IsBilliardMap γ T)
    {L : ℝ}
    (hPer : Function.Periodic (boundaryLift γ) 1)
    (hC2 : ContDiff ℝ 2 (boundaryLift γ))
    (hW0 : ∀ s, 0 < w0 (boundaryLift γ) s)
    (hK0 : ∀ s, 0 ≤ k0 (boundaryLift γ) s)
    (hStrict : ∀ s t, s < t → t < s + 1 → inner ℝ (pvec (boundaryLift γ) s) (boundaryLift γ t) < 1)
    (CB : ChordBridge (boundaryLift γ) L) :
    ∃ TD : TwistData T,
      ∀ s t, s < t → t < s + 1 →
        L2_cb (boundaryLift γ) CB.u_lift s t + L1_cb (boundaryLift γ) CB.u_lift t (TD.x2 s t) = 0 := by
  obtain ⟨hL1_cont, hL2_cont, _, _, _, hL1_per, hL2_per, _, _, _, _, _⟩ :=
    cb_cont_and_per CB hPer hC2 hW0 hK0 hStrict
  obtain ⟨_, _, hL2_mono, hL1_mono⟩ := cb_strict_mono CB hPer hC2 hW0 hK0 hStrict
  have hp_cont : Continuous (pvec (boundaryLift γ)) :=
    continuous_iff_continuousAt.mpr fun u => (hasDerivAt_pvec_cg hC2 hW0 u).continuousAt
  have hp_per : Function.Periodic (pvec (boundaryLift γ)) 1 := fun u => by
    simp only [pvec, w0, hPer u, periodic_deriv_cg hPer u]
  let mLim : ℝ → ℝ := fun t => inner ℝ (pvec (boundaryLift γ) (CB.σ_minus t)) (deriv (boundaryLift γ) t)
  let MLim : ℝ → ℝ := fun t => inner ℝ (pvec (boundaryLift γ) (CB.σ_plus t)) (deriv (boundaryLift γ) t)
  have hL2_lim_top : ∀ t, Tendsto (fun s => L2_cb (boundaryLift γ) CB.u_lift s t) (𝓝[<] t) (𝓝 (MLim t)) := fun t => by
    have hc : Continuous (fun u => inner ℝ (pvec (boundaryLift γ) u) (deriv (boundaryLift γ) t)) :=
      Continuous.inner (𝕜 := ℝ) hp_cont continuous_const
    exact (hc.continuousAt (x := CB.σ_plus t)).tendsto.comp (CB.hu_lim_left_top t)
  have hL2_lim_bot : ∀ t, Tendsto (fun s => L2_cb (boundaryLift γ) CB.u_lift s t) (𝓝[>] (t - 1)) (𝓝 (mLim t)) := fun t => by
    have hp1 : pvec (boundaryLift γ) (CB.σ_minus t - 1) = pvec (boundaryLift γ) (CB.σ_minus t) := by
      have := (hp_per (CB.σ_minus t - 1)).symm; simpa using this
    have hc : Continuous (fun u => inner ℝ (pvec (boundaryLift γ) u) (deriv (boundaryLift γ) t)) :=
      Continuous.inner (𝕜 := ℝ) hp_cont continuous_const
    have h := (hc.continuousAt (x := CB.σ_minus t - 1)).tendsto.comp (CB.hu_lim_left_bot t)
    simpa [L2_cb, mLim, hp1, Function.comp_def] using h
  have hnegL1_lim_bot : ∀ t, Tendsto (fun w => -L1_cb (boundaryLift γ) CB.u_lift t w) (𝓝[>] t) (𝓝 (MLim t)) := fun t => by
    have hc : Continuous (fun u => inner ℝ (pvec (boundaryLift γ) u) (deriv (boundaryLift γ) t)) :=
      Continuous.inner (𝕜 := ℝ) hp_cont continuous_const
    have h := (hc.continuousAt (x := CB.σ_plus t)).tendsto.comp (CB.hu_lim_right_bot t)
    simpa [L1_cb, MLim, Function.comp_def] using h
  have hnegL1_lim_top : ∀ t, Tendsto (fun w => -L1_cb (boundaryLift γ) CB.u_lift t w) (𝓝[<] (t + 1)) (𝓝 (mLim t)) := fun t => by
    have hc : Continuous (fun u => inner ℝ (pvec (boundaryLift γ) u) (deriv (boundaryLift γ) t)) :=
      Continuous.inner (𝕜 := ℝ) hp_cont continuous_const
    have h := (hc.continuousAt (x := CB.σ_minus t)).tendsto.comp (CB.hu_lim_right_top t)
    simpa [L1_cb, mLim, Function.comp_def] using h
  have hL2_range : ∀ s t, s < t → t < s + 1 →
      mLim t < L2_cb (boundaryLift γ) CB.u_lift s t ∧ L2_cb (boundaryLift γ) CB.u_lift s t < MLim t := by
    intro s t hst hts1
    have h1 : mLim t < L2_cb (boundaryLift γ) CB.u_lift s t := by
      have hmid : (t - 1 + s) / 2 ∈ Ioo (t - 1) t := ⟨by linarith, by linarith⟩
      have hge2 : mLim t ≤ L2_cb (boundaryLift γ) CB.u_lift ((t - 1 + s) / 2) t := le_of_tendsto (hL2_lim_bot t) (by
        filter_upwards [Ioo_mem_nhdsGT (by linarith : t - 1 < (t - 1 + s) / 2)] with r hr
        exact (hL2_mono t ⟨hr.1, lt_trans hr.2 hmid.2⟩ hmid hr.2).le)
      exact lt_of_le_of_lt hge2 (hL2_mono t hmid ⟨by linarith, hst⟩ (by linarith))
    have h2 : L2_cb (boundaryLift γ) CB.u_lift s t < MLim t := by
      have hmid : (s + t) / 2 ∈ Ioo (t - 1) t := ⟨by linarith, by linarith⟩
      have hle2 : L2_cb (boundaryLift γ) CB.u_lift ((s + t) / 2) t ≤ MLim t := ge_of_tendsto (hL2_lim_top t) (by
        filter_upwards [Ioo_mem_nhdsLT (by linarith : (s + t) / 2 < t)] with r hr
        exact (hL2_mono t hmid ⟨by linarith [hmid.1, hr.1], hr.2⟩ hr.1).le)
      exact lt_of_lt_of_le (hL2_mono t ⟨by linarith, hst⟩ hmid (by linarith)) hle2
    exact ⟨h1, h2⟩
  have hnegL1_range : ∀ s t, s < t → t < s + 1 →
      mLim s < -L1_cb (boundaryLift γ) CB.u_lift s t ∧ -L1_cb (boundaryLift γ) CB.u_lift s t < MLim s := by
    intro s t hst hts1
    have h1 : mLim s < -L1_cb (boundaryLift γ) CB.u_lift s t := by
      have hmid : (t + (s + 1)) / 2 ∈ Ioo s (s + 1) := ⟨by linarith, by linarith⟩
      have hle2 : mLim s ≤ -L1_cb (boundaryLift γ) CB.u_lift s ((t + (s + 1)) / 2) := le_of_tendsto (hnegL1_lim_top s) (by
        filter_upwards [Ioo_mem_nhdsLT (by linarith : (t + (s + 1)) / 2 < s + 1)] with r hr
        have := hL1_mono s hmid ⟨lt_trans hmid.1 hr.1, hr.2⟩ hr.1; linarith)
      have := hL1_mono s ⟨hst, hts1⟩ hmid (by linarith)
      linarith
    have h2 : -L1_cb (boundaryLift γ) CB.u_lift s t < MLim s := by
      have hmid : (s + t) / 2 ∈ Ioo s (s + 1) := ⟨by linarith, by linarith⟩
      have hge2 : -L1_cb (boundaryLift γ) CB.u_lift s ((s + t) / 2) ≤ MLim s := ge_of_tendsto (hnegL1_lim_bot s) (by
        filter_upwards [Ioo_mem_nhdsGT (by linarith : s < (s + t) / 2)] with r hr
        have := hL1_mono s ⟨hr.1, lt_trans hr.2 hmid.2⟩ hmid hr.2; linarith)
      have := hL1_mono s hmid ⟨hst, hts1⟩ (by linarith)
      linarith
    exact ⟨h1, h2⟩
  have hex_x2 : ∀ s t, s < t → t < s + 1 →
      ∃! w ∈ Ioo t (t + 1), L2_cb (boundaryLift γ) CB.u_lift s t + L1_cb (boundaryLift γ) CB.u_lift t w = 0 := by
    intro s t hst hts1
    have ⟨hlo, hhi⟩ := hL2_range s t hst hts1
    have hev1 : ∀ᶠ w in 𝓝[>] t, L2_cb (boundaryLift γ) CB.u_lift s t < -L1_cb (boundaryLift γ) CB.u_lift t w :=
      (hnegL1_lim_bot t).eventually (Ioi_mem_nhds hhi)
    have hev2 : ∀ᶠ w in 𝓝[<] (t + 1), -L1_cb (boundaryLift γ) CB.u_lift t w < L2_cb (boundaryLift γ) CB.u_lift s t :=
      (hnegL1_lim_top t).eventually (Iio_mem_nhds hlo)
    have hmem1 : ∀ᶠ w in 𝓝[>] t, w ∈ Ioo t (t + 1 / 2) := Ioo_mem_nhdsGT (by linarith : t < t + 1 / 2)
    have hmem2 : ∀ᶠ w in 𝓝[<] (t + 1), w ∈ Ioo (t + 1 / 2) (t + 1) := Ioo_mem_nhdsLT (by linarith : t + 1 / 2 < t + 1)
    obtain ⟨w1, hw1_mem, hw1_gt⟩ := (hmem1.and hev1).exists
    obtain ⟨w2, hw2_mem, hw2_lt⟩ := (hmem2.and hev2).exists
    have hw12 : w1 < w2 := by linarith [hw1_mem.2, hw2_mem.1]
    have hcont_w : ContinuousOn (fun w => -L1_cb (boundaryLift γ) CB.u_lift t w) (Icc w1 w2) :=
      fun w hw => (cb_second_derivs CB hC2 hW0 (lt_of_lt_of_le hw1_mem.1 hw.1)
        (lt_of_le_of_lt hw.2 hw2_mem.2)).2.1.continuousAt.neg.continuousWithinAt
    obtain ⟨w0, hw0_mem, hw0_eq⟩ := intermediate_value_Icc' hw12.le hcont_w ⟨hw2_lt.le, hw1_gt.le⟩
    dsimp only at hw0_eq
    refine ⟨w0, ⟨⟨lt_of_lt_of_le hw1_mem.1 hw0_mem.1, lt_of_le_of_lt hw0_mem.2 hw2_mem.2⟩, by linarith⟩, ?_⟩
    rintro w ⟨hw_mem, hw_eq⟩
    by_contra hne
    rcases lt_or_gt_of_ne hne with hlt | hgt
    · have := hL1_mono t hw_mem ⟨lt_of_lt_of_le hw1_mem.1 hw0_mem.1, lt_of_le_of_lt hw0_mem.2 hw2_mem.2⟩ hlt; linarith
    · have := hL1_mono t ⟨lt_of_lt_of_le hw1_mem.1 hw0_mem.1, lt_of_le_of_lt hw0_mem.2 hw2_mem.2⟩ hw_mem hgt; linarith
  have hex_x0 : ∀ s t, s < t → t < s + 1 →
      ∃! r ∈ Ioo (s - 1) s, L2_cb (boundaryLift γ) CB.u_lift r s + L1_cb (boundaryLift γ) CB.u_lift s t = 0 := by
    intro s t hst hts1
    have ⟨hlo, hhi⟩ := hnegL1_range s t hst hts1
    have hev1 : ∀ᶠ r in 𝓝[>] (s - 1), L2_cb (boundaryLift γ) CB.u_lift r s < -L1_cb (boundaryLift γ) CB.u_lift s t :=
      (hL2_lim_bot s).eventually (Iio_mem_nhds hlo)
    have hev2 : ∀ᶠ r in 𝓝[<] s, -L1_cb (boundaryLift γ) CB.u_lift s t < L2_cb (boundaryLift γ) CB.u_lift r s :=
      (hL2_lim_top s).eventually (Ioi_mem_nhds hhi)
    have hmem1 : ∀ᶠ r in 𝓝[>] (s - 1), r ∈ Ioo (s - 1) (s - 1 / 2) := Ioo_mem_nhdsGT (by linarith : s - 1 < s - 1 / 2)
    have hmem2 : ∀ᶠ r in 𝓝[<] s, r ∈ Ioo (s - 1 / 2) s := Ioo_mem_nhdsLT (by linarith : s - 1 / 2 < s)
    obtain ⟨r1, hr1_mem, hr1_lt⟩ := (hmem1.and hev1).exists
    obtain ⟨r2, hr2_mem, hr2_gt⟩ := (hmem2.and hev2).exists
    have hr12 : r1 < r2 := by linarith [hr1_mem.2, hr2_mem.1]
    have hcont_r : ContinuousOn (fun r => L2_cb (boundaryLift γ) CB.u_lift r s) (Icc r1 r2) :=
      fun r hr => (cb_second_derivs CB hC2 hW0 (lt_of_le_of_lt hr.2 hr2_mem.2)
        (by linarith [hr1_mem.1, hr.1])).2.2.1.continuousAt.continuousWithinAt
    obtain ⟨r0, hr0_mem, hr0_eq⟩ := intermediate_value_Icc hr12.le hcont_r ⟨hr1_lt.le, hr2_gt.le⟩
    dsimp only at hr0_eq
    refine ⟨r0, ⟨⟨lt_of_lt_of_le hr1_mem.1 hr0_mem.1, lt_of_le_of_lt hr0_mem.2 hr2_mem.2⟩, by linarith⟩, ?_⟩
    rintro r ⟨hr_mem, hr_eq⟩
    by_contra hne
    rcases lt_or_gt_of_ne hne with hlt | hgt
    · have := hL2_mono s hr_mem ⟨lt_of_lt_of_le hr1_mem.1 hr0_mem.1, lt_of_le_of_lt hr0_mem.2 hr2_mem.2⟩ hlt; linarith
    · have := hL2_mono s ⟨lt_of_lt_of_le hr1_mem.1 hr0_mem.1, lt_of_le_of_lt hr0_mem.2 hr2_mem.2⟩ hr_mem hgt; linarith
  let x2 : ℝ → ℝ → ℝ := fun s t => if h : s < t ∧ t < s + 1 then (hex_x2 s t h.1 h.2).choose else t + 1 / 2
  let x0 : ℝ → ℝ → ℝ := fun s t => if h : s < t ∧ t < s + 1 then (hex_x0 s t h.1 h.2).choose else s - 1 / 2
  have hx2_spec : ∀ s t, s < t → t < s + 1 →
      x2 s t ∈ Ioo t (t + 1) ∧ L2_cb (boundaryLift γ) CB.u_lift s t + L1_cb (boundaryLift γ) CB.u_lift t (x2 s t) = 0 :=
    fun s t h1 h2 => by
      have h : x2 s t = (hex_x2 s t h1 h2).choose := dite_eq_left_of_eq_true (eq_true ⟨h1, h2⟩)
      rw [h]; exact (hex_x2 s t h1 h2).choose_spec.1
  have hx2_uniq : ∀ s t w, s < t → t < s + 1 → w ∈ Ioo t (t + 1) →
      L2_cb (boundaryLift γ) CB.u_lift s t + L1_cb (boundaryLift γ) CB.u_lift t w = 0 → w = x2 s t :=
    fun s t w h1 h2 hw heq => by
      have h : x2 s t = (hex_x2 s t h1 h2).choose := dite_eq_left_of_eq_true (eq_true ⟨h1, h2⟩)
      rw [h]; exact (hex_x2 s t h1 h2).choose_spec.2 w ⟨hw, heq⟩
  have hx0_spec : ∀ s t, s < t → t < s + 1 →
      x0 s t ∈ Ioo (s - 1) s ∧ L2_cb (boundaryLift γ) CB.u_lift (x0 s t) s + L1_cb (boundaryLift γ) CB.u_lift s t = 0 :=
    fun s t h1 h2 => by
      have h : x0 s t = (hex_x0 s t h1 h2).choose := dite_eq_left_of_eq_true (eq_true ⟨h1, h2⟩)
      rw [h]; exact (hex_x0 s t h1 h2).choose_spec.1
  have hx0_uniq : ∀ s t r, s < t → t < s + 1 → r ∈ Ioo (s - 1) s →
      L2_cb (boundaryLift γ) CB.u_lift r s + L1_cb (boundaryLift γ) CB.u_lift s t = 0 → r = x0 s t :=
    fun s t r h1 h2 hr heq => by
      have h : x0 s t = (hex_x0 s t h1 h2).choose := dite_eq_left_of_eq_true (eq_true ⟨h1, h2⟩)
      rw [h]; exact (hex_x0 s t h1 h2).choose_spec.2 r ⟨hr, heq⟩
  have hx2_strip : ∀ s t, s < t → t < s + 1 → t < x2 s t ∧ x2 s t < t + 1 :=
    fun s t h1 h2 => (hx2_spec s t h1 h2).1
  have hx0_strip : ∀ s t, s < t → t < s + 1 → x0 s t < s ∧ s < x0 s t + 1 :=
    fun s t h1 h2 => ⟨(hx0_spec s t h1 h2).1.2, by linarith [(hx0_spec s t h1 h2).1.1]⟩
  have hx2_per : ∀ s t, s < t → t < s + 1 → x2 (s + 1) (t + 1) = x2 s t + 1 := fun s t h1 h2 => by
    have ⟨hw, hEL⟩ := hx2_spec s t h1 h2
    refine (hx2_uniq (s + 1) (t + 1) (x2 s t + 1) (by linarith) (by linarith)
      ⟨by linarith [hw.1], by linarith [hw.2]⟩ ?_).symm
    rw [hL2_per s t h1 h2, hL1_per t (x2 s t) hw.1 hw.2]; exact hEL
  have hx0_per : ∀ s t, s < t → t < s + 1 → x0 (s + 1) (t + 1) = x0 s t + 1 := fun s t h1 h2 => by
    have ⟨hr, hEL⟩ := hx0_spec s t h1 h2
    refine (hx0_uniq (s + 1) (t + 1) (x0 s t + 1) (by linarith) (by linarith)
      ⟨by linarith [hr.1], by linarith [hr.2]⟩ ?_).symm
    rw [hL2_per (x0 s t) s hr.2 (by linarith [hr.1]), hL1_per s t h1 h2]; exact hEL
  have hx0_x2 : ∀ s t, s < t → t < s + 1 → x0 t (x2 s t) = s := fun s t h1 h2 => by
    have ⟨hw, hEL⟩ := hx2_spec s t h1 h2
    exact (hx0_uniq t (x2 s t) s hw.1 hw.2 ⟨by linarith, h1⟩ hEL).symm
  have hx2_x0 : ∀ s t, s < t → t < s + 1 → x2 (x0 s t) s = t := fun s t h1 h2 => by
    have ⟨hr, hEL⟩ := hx0_spec s t h1 h2
    exact (hx2_uniq (x0 s t) s t hr.2 (by linarith [hr.1]) ⟨h1, h2⟩ hEL).symm
  have hx2_anti : ∀ t, StrictAntiOn (fun s => x2 s t) (Ioo (t - 1) t) := fun t s1 hs1 s2 hs2 hs12 => by
    have ⟨hw1, hEL1⟩ := hx2_spec s1 t hs1.2 (by linarith [hs1.1])
    have ⟨hw2, hEL2⟩ := hx2_spec s2 t hs2.2 (by linarith [hs2.1])
    have hL2_lt := hL2_mono t hs1 hs2 hs12
    have hL1_lt : L1_cb (boundaryLift γ) CB.u_lift t (x2 s2 t) < L1_cb (boundaryLift γ) CB.u_lift t (x2 s1 t) := by
      linarith
    by_contra hge; push Not at hge
    rcases eq_or_lt_of_le hge with heq | hlt
    · rw [heq] at hL1_lt; exact lt_irrefl _ hL1_lt
    · linarith [hL1_mono t hw1 hw2 hlt]
  have hx0_anti : ∀ s, StrictAntiOn (fun t => x0 s t) (Ioo s (s + 1)) := fun s t1 ht1 t2 ht2 ht12 => by
    have ⟨hr1, hEL1⟩ := hx0_spec s t1 ht1.1 ht1.2
    have ⟨hr2, hEL2⟩ := hx0_spec s t2 ht2.1 ht2.2
    have hL1_lt := hL1_mono s ht1 ht2 ht12
    have hL2_lt : L2_cb (boundaryLift γ) CB.u_lift (x0 s t2) s < L2_cb (boundaryLift γ) CB.u_lift (x0 s t1) s := by
      linarith
    by_contra hge; push Not at hge
    rcases eq_or_lt_of_le hge with heq | hlt
    · rw [heq] at hL2_lt; exact lt_irrefl _ hL2_lt
    · linarith [hL2_mono s hr1 hr2 hlt]
  have hx2_cont : ContinuousOn (Function.uncurry x2) StripSet := by
    intro ⟨s0, t0⟩ hp0
    rw [Metric.continuousWithinAt_iff]; intro ε hε
    set w0 := x2 s0 t0
    have ⟨hw0_mem, hEL0⟩ := hx2_spec s0 t0 hp0.1 hp0.2
    set w1 := max ((t0 + w0) / 2) (w0 - ε / 2)
    set w2 := min ((w0 + (t0 + 1)) / 2) (w0 + ε / 2)
    have hw1_gt : t0 < w1 := lt_of_lt_of_le (by linarith [hw0_mem.1]) (le_max_left _ _)
    have hw1_lt : w1 < w0 := max_lt (by linarith [hw0_mem.1]) (by linarith)
    have hw2_gt : w0 < w2 := lt_min (by linarith [hw0_mem.2]) (by linarith)
    have hw2_lt : w2 < t0 + 1 := lt_of_le_of_lt (min_le_left _ _) (by linarith [hw0_mem.2])
    have hneg1 : L2_cb (boundaryLift γ) CB.u_lift s0 t0 + L1_cb (boundaryLift γ) CB.u_lift t0 w1 < 0 := by
      have := hL1_mono t0 ⟨hw1_gt, lt_trans hw1_lt hw0_mem.2⟩ hw0_mem hw1_lt; linarith
    have hpos2 : 0 < L2_cb (boundaryLift γ) CB.u_lift s0 t0 + L1_cb (boundaryLift γ) CB.u_lift t0 w2 := by
      have := hL1_mono t0 hw0_mem ⟨lt_trans hw0_mem.1 hw2_gt, hw2_lt⟩ hw2_gt; linarith
    have hF1_cont : ContinuousAt (fun p : ℝ × ℝ =>
        L2_cb (boundaryLift γ) CB.u_lift p.1 p.2 + L1_cb (boundaryLift γ) CB.u_lift p.2 w1) (s0, t0) := by
      have hA : ContinuousAt (Function.uncurry (L2_cb (boundaryLift γ) CB.u_lift)) (s0, t0) :=
        hL2_cont.continuousAt (isOpen_stripSet.mem_nhds hp0)
      have hB : ContinuousAt (Function.uncurry (L1_cb (boundaryLift γ) CB.u_lift) ∘ fun p : ℝ × ℝ => (p.2, w1)) (s0, t0) :=
        (hL1_cont.continuousAt (isOpen_stripSet.mem_nhds ⟨hw1_gt, lt_trans hw1_lt hw0_mem.2⟩)).comp
          (continuousAt_snd.prodMk continuousAt_const)
      exact hA.add hB
    have hF2_cont : ContinuousAt (fun p : ℝ × ℝ =>
        L2_cb (boundaryLift γ) CB.u_lift p.1 p.2 + L1_cb (boundaryLift γ) CB.u_lift p.2 w2) (s0, t0) := by
      have hA : ContinuousAt (Function.uncurry (L2_cb (boundaryLift γ) CB.u_lift)) (s0, t0) :=
        hL2_cont.continuousAt (isOpen_stripSet.mem_nhds hp0)
      have hB : ContinuousAt (Function.uncurry (L1_cb (boundaryLift γ) CB.u_lift) ∘ fun p : ℝ × ℝ => (p.2, w2)) (s0, t0) :=
        (hL1_cont.continuousAt (isOpen_stripSet.mem_nhds ⟨lt_trans hw0_mem.1 hw2_gt, hw2_lt⟩)).comp
          (continuousAt_snd.prodMk continuousAt_const)
      exact hA.add hB
    have hnh : ∀ᶠ p : ℝ × ℝ in 𝓝 (s0, t0),
        p.2 < w1 ∧ w2 < p.2 + 1 ∧
        L2_cb (boundaryLift γ) CB.u_lift p.1 p.2 + L1_cb (boundaryLift γ) CB.u_lift p.2 w1 < 0 ∧
        0 < L2_cb (boundaryLift γ) CB.u_lift p.1 p.2 + L1_cb (boundaryLift γ) CB.u_lift p.2 w2 :=
      (((continuousAt_snd.tendsto.eventually (Iio_mem_nhds hw1_gt)).and
        ((continuousAt_snd.add continuousAt_const).tendsto.eventually (Ioi_mem_nhds hw2_lt))).and
        ((hF1_cont.tendsto.eventually (Iio_mem_nhds hneg1)).and
         (hF2_cont.tendsto.eventually (Ioi_mem_nhds hpos2)))).mono fun p ⟨⟨h1, h2⟩, ⟨h3, h4⟩⟩ => ⟨h1, h2, h3, h4⟩
    obtain ⟨δ, hδ_pos, hδ⟩ := Metric.eventually_nhds_iff.mp hnh
    refine ⟨δ, hδ_pos, fun ⟨s, t⟩ hp hdist => ?_⟩
    obtain ⟨htw1, hw2t1, hneg, hpos⟩ := hδ hdist
    have ⟨hw_mem, hEL⟩ := hx2_spec s t hp.1 hp.2
    have hw1_lt_w : w1 < x2 s t := by
      by_contra hge; push Not at hge
      rcases eq_or_lt_of_le hge with heq | hlt
      · rw [heq] at hEL; linarith
      · linarith [hL1_mono t hw_mem ⟨htw1, by linarith⟩ hlt]
    have hw_lt_w2 : x2 s t < w2 := by
      by_contra hge; push Not at hge
      rcases eq_or_lt_of_le hge with heq | hlt
      · rw [← heq] at hEL; linarith
      · linarith [hL1_mono t ⟨by linarith, hw2t1⟩ hw_mem hlt]
    rw [Real.dist_eq, abs_lt]
    dsimp only [Function.uncurry]
    exact ⟨by linarith [le_max_right ((t0 + w0) / 2) (w0 - ε / 2)],
           by linarith [min_le_right ((w0 + (t0 + 1)) / 2) (w0 + ε / 2)]⟩
  have hx0_cont : ContinuousOn (Function.uncurry x0) StripSet := by
    intro ⟨s0, t0⟩ hp0
    rw [Metric.continuousWithinAt_iff]; intro ε hε
    set r0 := x0 s0 t0
    have ⟨hr0_mem, hEL0⟩ := hx0_spec s0 t0 hp0.1 hp0.2
    set r1 := max ((s0 - 1 + r0) / 2) (r0 - ε / 2)
    set r2 := min ((r0 + s0) / 2) (r0 + ε / 2)
    have hr1_gt : s0 - 1 < r1 := lt_of_lt_of_le (by linarith [hr0_mem.1]) (le_max_left _ _)
    have hr1_lt : r1 < r0 := max_lt (by linarith [hr0_mem.1]) (by linarith)
    have hr2_gt : r0 < r2 := lt_min (by linarith [hr0_mem.2]) (by linarith)
    have hr2_lt : r2 < s0 := lt_of_le_of_lt (min_le_left _ _) (by linarith [hr0_mem.2])
    have hneg1 : L2_cb (boundaryLift γ) CB.u_lift r1 s0 + L1_cb (boundaryLift γ) CB.u_lift s0 t0 < 0 := by
      have := hL2_mono s0 ⟨hr1_gt, lt_trans hr1_lt hr0_mem.2⟩ hr0_mem hr1_lt; linarith
    have hpos2 : 0 < L2_cb (boundaryLift γ) CB.u_lift r2 s0 + L1_cb (boundaryLift γ) CB.u_lift s0 t0 := by
      have := hL2_mono s0 hr0_mem ⟨lt_trans hr0_mem.1 hr2_gt, hr2_lt⟩ hr2_gt; linarith
    have hF1_cont : ContinuousAt (fun p : ℝ × ℝ =>
        L2_cb (boundaryLift γ) CB.u_lift r1 p.1 + L1_cb (boundaryLift γ) CB.u_lift p.1 p.2) (s0, t0) := by
      have hA : ContinuousAt (Function.uncurry (L2_cb (boundaryLift γ) CB.u_lift) ∘ fun p : ℝ × ℝ => (r1, p.1)) (s0, t0) :=
        (hL2_cont.continuousAt (isOpen_stripSet.mem_nhds ⟨lt_trans hr1_lt hr0_mem.2, by linarith⟩)).comp
          (continuousAt_const.prodMk continuousAt_fst)
      have hB : ContinuousAt (Function.uncurry (L1_cb (boundaryLift γ) CB.u_lift)) (s0, t0) :=
        hL1_cont.continuousAt (isOpen_stripSet.mem_nhds hp0)
      exact hA.add hB
    have hF2_cont : ContinuousAt (fun p : ℝ × ℝ =>
        L2_cb (boundaryLift γ) CB.u_lift r2 p.1 + L1_cb (boundaryLift γ) CB.u_lift p.1 p.2) (s0, t0) := by
      have hA : ContinuousAt (Function.uncurry (L2_cb (boundaryLift γ) CB.u_lift) ∘ fun p : ℝ × ℝ => (r2, p.1)) (s0, t0) :=
        (hL2_cont.continuousAt (isOpen_stripSet.mem_nhds ⟨hr2_lt, by linarith [hr0_mem.1, hr2_gt]⟩)).comp
          (continuousAt_const.prodMk continuousAt_fst)
      have hB : ContinuousAt (Function.uncurry (L1_cb (boundaryLift γ) CB.u_lift)) (s0, t0) :=
        hL1_cont.continuousAt (isOpen_stripSet.mem_nhds hp0)
      exact hA.add hB
    have hnh : ∀ᶠ p : ℝ × ℝ in 𝓝 (s0, t0),
        p.1 - 1 < r1 ∧ r2 < p.1 ∧
        L2_cb (boundaryLift γ) CB.u_lift r1 p.1 + L1_cb (boundaryLift γ) CB.u_lift p.1 p.2 < 0 ∧
        0 < L2_cb (boundaryLift γ) CB.u_lift r2 p.1 + L1_cb (boundaryLift γ) CB.u_lift p.1 p.2 :=
      ((((continuousAt_fst.sub continuousAt_const).tendsto.eventually (Iio_mem_nhds hr1_gt)).and
        (continuousAt_fst.tendsto.eventually (Ioi_mem_nhds hr2_lt))).and
        ((hF1_cont.tendsto.eventually (Iio_mem_nhds hneg1)).and
         (hF2_cont.tendsto.eventually (Ioi_mem_nhds hpos2)))).mono fun p ⟨⟨h1, h2⟩, ⟨h3, h4⟩⟩ => ⟨h1, h2, h3, h4⟩
    obtain ⟨δ, hδ_pos, hδ⟩ := Metric.eventually_nhds_iff.mp hnh
    refine ⟨δ, hδ_pos, fun ⟨s, t⟩ hp hdist => ?_⟩
    obtain ⟨hsr1, hr2s, hneg, hpos⟩ := hδ hdist
    have ⟨hr_mem, hEL⟩ := hx0_spec s t hp.1 hp.2
    have hr1_lt_r : r1 < x0 s t := by
      by_contra hge; push Not at hge
      rcases eq_or_lt_of_le hge with heq | hlt
      · rw [heq] at hEL; linarith
      · linarith [hL2_mono s hr_mem ⟨hsr1, by linarith⟩ hlt]
    have hr_lt_r2 : x0 s t < r2 := by
      by_contra hge; push Not at hge
      rcases eq_or_lt_of_le hge with heq | hlt
      · rw [← heq] at hEL; linarith
      · linarith [hL2_mono s ⟨by linarith, hr2s⟩ hr_mem hlt]
    rw [Real.dist_eq, abs_lt]
    dsimp only [Function.uncurry]
    exact ⟨by linarith [le_max_right ((s0 - 1 + r0) / 2) (r0 - ε / 2)],
           by linarith [min_le_right ((r0 + s0) / 2) (r0 + ε / 2)]⟩
  have hx2_lim_top : ∀ t, Tendsto (fun s => x2 s t) (𝓝[>] (t - 1)) (𝓝 (t + 1)) := by
    intro t; rw [Metric.tendsto_nhds]; intro ε hε
    set w1 := max (t + 1 / 2) (t + 1 - ε / 2)
    have hw1_mem : w1 ∈ Ioo t (t + 1) := ⟨lt_of_lt_of_le (by linarith) (le_max_left _ _), max_lt (by linarith) (by linarith)⟩
    have hgt : mLim t < -L1_cb (boundaryLift γ) CB.u_lift t w1 := (hnegL1_range t w1 hw1_mem.1 hw1_mem.2).1
    filter_upwards [(Ioo_mem_nhdsGT (by linarith : t - 1 < t)),
      (hL2_lim_bot t).eventually (Iio_mem_nhds hgt)] with s hs hL2_lt
    have ⟨hw_mem, hEL⟩ := hx2_spec s t hs.2 (by linarith [hs.1])
    have hw1_lt : w1 < x2 s t := by
      by_contra hge; push Not at hge
      rcases eq_or_lt_of_le hge with heq | hlt
      · rw [heq] at hEL; linarith
      · linarith [hL1_mono t hw_mem hw1_mem hlt]
    rw [Real.dist_eq, abs_lt]
    exact ⟨by linarith [le_max_right (t + 1 / 2) (t + 1 - ε / 2)], by linarith [hw_mem.2]⟩
  have hx2_lim_bot : ∀ t, Tendsto (fun s => x2 s t) (𝓝[<] t) (𝓝 t) := by
    intro t; rw [Metric.tendsto_nhds]; intro ε hε
    set w1 := min (t + 1 / 2) (t + ε / 2)
    have hw1_mem : w1 ∈ Ioo t (t + 1) := ⟨lt_min (by linarith) (by linarith), lt_of_le_of_lt (min_le_left _ _) (by linarith)⟩
    have hlt : -L1_cb (boundaryLift γ) CB.u_lift t w1 < MLim t := (hnegL1_range t w1 hw1_mem.1 hw1_mem.2).2
    filter_upwards [(Ioo_mem_nhdsLT (by linarith : t - 1 < t)),
      (hL2_lim_top t).eventually (Ioi_mem_nhds hlt)] with s hs hL2_gt
    have ⟨hw_mem, hEL⟩ := hx2_spec s t hs.2 (by linarith [hs.1])
    have hw_lt : x2 s t < w1 := by
      by_contra hge; push Not at hge
      rcases eq_or_lt_of_le hge with heq | hlt'
      · rw [← heq] at hEL; linarith
      · linarith [hL1_mono t hw1_mem hw_mem hlt']
    rw [Real.dist_eq, abs_lt]
    exact ⟨by linarith [hw_mem.1], by linarith [min_le_right (t + 1 / 2) (t + ε / 2)]⟩
  have hx0_lim_bot : ∀ s, Tendsto (fun t => x0 s t) (𝓝[>] s) (𝓝 s) := by
    intro s; rw [Metric.tendsto_nhds]; intro ε hε
    set r1 := max (s - 1 / 2) (s - ε / 2)
    have hr1_mem : r1 ∈ Ioo (s - 1) s := ⟨lt_of_lt_of_le (by linarith) (le_max_left _ _), max_lt (by linarith) (by linarith)⟩
    have hlt : L2_cb (boundaryLift γ) CB.u_lift r1 s < MLim s := (hL2_range r1 s hr1_mem.2 (by linarith [hr1_mem.1])).2
    filter_upwards [(Ioo_mem_nhdsGT (by linarith : s < s + 1)),
      (hnegL1_lim_bot s).eventually (Ioi_mem_nhds hlt)] with t ht hnegL1_gt
    have ⟨hr_mem, hEL⟩ := hx0_spec s t ht.1 ht.2
    have hr1_lt : r1 < x0 s t := by
      by_contra hge; push Not at hge
      rcases eq_or_lt_of_le hge with heq | hlt'
      · rw [heq] at hEL; linarith
      · linarith [hL2_mono s hr_mem hr1_mem hlt']
    rw [Real.dist_eq, abs_lt]
    exact ⟨by linarith [le_max_right (s - 1 / 2) (s - ε / 2)], by linarith [hr_mem.2]⟩
  have hx0_lim_top : ∀ s, Tendsto (fun t => x0 s t) (𝓝[<] (s + 1)) (𝓝 (s - 1)) := by
    intro s; rw [Metric.tendsto_nhds]; intro ε hε
    set r1 := min (s - 1 / 2) (s - 1 + ε / 2)
    have hr1_mem : r1 ∈ Ioo (s - 1) s := ⟨lt_min (by linarith) (by linarith), lt_of_le_of_lt (min_le_left _ _) (by linarith)⟩
    have hgt : mLim s < L2_cb (boundaryLift γ) CB.u_lift r1 s := (hL2_range r1 s hr1_mem.2 (by linarith [hr1_mem.1])).1
    filter_upwards [(Ioo_mem_nhdsLT (by linarith : s < s + 1)),
      (hnegL1_lim_top s).eventually (Iio_mem_nhds hgt)] with t ht hnegL1_lt
    have ⟨hr_mem, hEL⟩ := hx0_spec s t ht.1 ht.2
    have hr_lt : x0 s t < r1 := by
      by_contra hge; push Not at hge
      rcases eq_or_lt_of_le hge with heq | hlt'
      · rw [← heq] at hEL; linarith
      · linarith [hL2_mono s hr1_mem hr_mem hlt']
    rw [Real.dist_eq, abs_lt]
    exact ⟨by linarith [hr_mem.1], by linarith [min_le_right (s - 1 / 2) (s - 1 + ε / 2)]⟩
  have hx2_lift : ∀ p : StripSet, T (qStripSub p) = qStrip (p.1.2, x2 p.1.1 p.1.2) (hx2_strip _ _ p.2.1 p.2.2) := by
    intro ⟨⟨s, t⟩, ⟨h1, h2⟩⟩
    have ⟨hw, hEL⟩ := hx2_spec s t h1 h2
    rw [hBilliard]
    refine ⟨rfl, t, rfl, ?_⟩
    have hd1 := cb_hasDerivAt_gauge_right hCompact hConvex.convex hOrigin γ hC2 hW0 CB h1 h2
    have hd2 := cb_hasDerivAt_gauge_left hCompact hConvex.convex hOrigin γ hC2 hW0 CB hw.1 hw.2
    exact (hd1.add hd2).congr_deriv (by rw [hEL])
  have hx0_lift : ∀ p : StripSet, T.symm (qStripSub p) = qStrip (x0 p.1.1 p.1.2, p.1.1) (hx0_strip _ _ p.2.1 p.2.2) := by
    intro ⟨⟨s, t⟩, ⟨h1, h2⟩⟩
    have hr := hx0_strip s t h1 h2
    have hT := hx2_lift ⟨(x0 s t, s), hr⟩
    have hsub : qStrip (s, x2 (x0 s t) s) (hx2_strip _ _ hr.1 hr.2) = qStrip (s, t) ⟨h1, h2⟩ := by
      congr 1; exact Prod.ext rfl (hx2_x0 s t h1 h2)
    rw [hsub] at hT
    change T.symm (qStrip (s, t) ⟨h1, h2⟩) = qStrip (x0 s t, s) hr
    rw [← hT]; exact T.symm_apply_apply _
  exact ⟨{ x2, x0, hx2_strip, hx0_strip, hx2_cont, hx0_cont, hx2_per, hx0_per,
           hx2_lift, hx0_lift, hx0_x2, hx2_x0, hx2_anti, hx0_anti,
           hx2_lim_top, hx2_lim_bot, hx0_lim_bot, hx0_lim_top },
         fun s t h1 h2 => (hx2_spec s t h1 h2).2⟩

/-! ### Part 6: Symplectic Measure `μ`, `MeasurePreserving T μ μ`, `hμ_pos`, and `hShiftInv` -/

/-- Fundamental domain `Fdom = {(s, t) ∈ StripSet | 0 ≤ s < 1}` for the quotient `StripSet → Phase`. -/
def Fdom : Set (ℝ × ℝ) := {p : ℝ × ℝ | p ∈ StripSet ∧ 0 ≤ p.1 ∧ p.1 < 1}

lemma measurableSet_Fdom : MeasurableSet Fdom :=
  isOpen_stripSet.measurableSet.inter
    ((measurableSet_le measurable_const measurable_fst).inter
     (measurableSet_lt measurable_fst measurable_const))

set_option maxHeartbeats 400000 in
/-- Construct the symplectic measure `μ` on `Phase`, prove `IsFiniteMeasure μ`,
`MeasurePreserving T μ μ`, `hμ_pos`, and the fundamental-domain shift-invariance identity `hFdom_fwd`! -/
theorem symplectic_measure_and_fdom_fwd
    {g : ℝ → Plane} {L : ℝ} (hL : 0 < L)
    (hPer : Function.Periodic g 1) (hC2 : ContDiff ℝ 2 g)
    (hSpeed : ∀ s, ‖deriv g s‖ = L) (hW0 : ∀ s, 0 < w0 g s) (hK0 : ∀ s, 0 ≤ k0 g s)
    (hStrict : ∀ s t, s < t → t < s + 1 → inner ℝ (pvec g s) (g t) < 1)
    (CB : ChordBridge g L)
    {T : Phase ≃ₜ Phase} (TD : TwistData T)
    (hEL : ∀ s t, s < t → t < s + 1 → L2_cb g CB.u_lift s t + L1_cb g CB.u_lift t (TD.x2 s t) = 0) :
    ∃ μ : Measure Phase,
      IsFiniteMeasure μ ∧
      MeasurePreserving T μ μ ∧
      (∀ U : Set Phase, IsOpen U → U.Nonempty → 0 < μ U) ∧
      (∀ h : ℝ × ℝ → ENNReal,
        (∀ p ∈ StripSet, h (p.1 + 1, p.2 + 1) = h p) →
        ∫⁻ p in Fdom, ENNReal.ofReal (L12_cb g CB.u_lift CB.N_chord p.1 p.2) * h (TD.fwd p) ∂volume =
        ∫⁻ q in Fdom, ENNReal.ofReal (L12_cb g CB.u_lift CB.N_chord q.1 q.2) * h q ∂volume) := by
  have hC1 : ContDiff ℝ 1 (deriv g) := ((contDiff_succ_iff_deriv (n := 1)).mp hC2).2.2
  obtain ⟨_, _, _, _, hL12_cont, _, _, _, _, hL12_per, hL12_nonneg, hL12_pos_of_k0⟩ :=
    cb_cont_and_per CB hPer hC2 hW0 hK0 hStrict
  obtain ⟨_, hu_mono_right, hL2_mono, hL1_mono⟩ := cb_strict_mono CB hPer hC2 hW0 hK0 hStrict
  obtain ⟨C, hC_pos, hC⟩ := cb_uniform_bounds CB hL hPer hC2 hSpeed hW0 hK0
  let Φ : ℝ × ℝ → ℝ × ℝ := fun p => (p.1, L1_cb g CB.u_lift p.1 p.2)
  let Ψ : ℝ × ℝ → ℝ × ℝ := fun p => (p.2, -L2_cb g CB.u_lift p.1 p.2)
  have hL1_fderiv : ∀ p ∈ StripSet,
      HasFDerivAt (fun q : ℝ × ℝ => L1_cb g CB.u_lift q.1 q.2)
        (L11_cb g CB.u_lift CB.N_chord p.1 p.2 • ContinuousLinearMap.fst ℝ ℝ ℝ +
         L12_cb g CB.u_lift CB.N_chord p.1 p.2 • ContinuousLinearMap.snd ℝ ℝ ℝ) p := by
    intro p hp
    have hdiff_p : DifferentiableAt ℝ (fun q : ℝ × ℝ => pvec g (CB.u_lift q.1 q.2)) p := by
      simpa [Function.comp_def] using
        ((hasDerivAt_pvec_cg hC2 hW0 (CB.u_lift p.1 p.2)).hasFDerivAt.comp p (CB.hu_fderiv p hp)).differentiableAt
    have hdiff_g' : DifferentiableAt ℝ (fun q : ℝ × ℝ => deriv g q.1) p := by
      simpa [Function.comp_def] using
        (((hC1.differentiable one_ne_zero p.1).hasDerivAt).hasFDerivAt.comp p hasFDerivAt_fst).differentiableAt
    have hdiff : DifferentiableAt ℝ (fun q : ℝ × ℝ => L1_cb g CB.u_lift q.1 q.2) p := (hdiff_p.inner ℝ hdiff_g').neg
    exact hasFDerivAt_prod_of_diff hdiff
      (cb_second_derivs CB hC2 hW0 hp.1 hp.2).1 (cb_second_derivs CB hC2 hW0 hp.1 hp.2).2.1
  have hL2_fderiv : ∀ p ∈ StripSet,
      HasFDerivAt (fun q : ℝ × ℝ => L2_cb g CB.u_lift q.1 q.2)
        (L12_cb g CB.u_lift CB.N_chord p.1 p.2 • ContinuousLinearMap.fst ℝ ℝ ℝ +
         L22_cb g CB.u_lift CB.N_chord p.1 p.2 • ContinuousLinearMap.snd ℝ ℝ ℝ) p := by
    intro p hp
    have hdiff_p : DifferentiableAt ℝ (fun q : ℝ × ℝ => pvec g (CB.u_lift q.1 q.2)) p := by
      simpa [Function.comp_def] using
        ((hasDerivAt_pvec_cg hC2 hW0 (CB.u_lift p.1 p.2)).hasFDerivAt.comp p (CB.hu_fderiv p hp)).differentiableAt
    have hdiff_g' : DifferentiableAt ℝ (fun q : ℝ × ℝ => deriv g q.2) p := by
      simpa [Function.comp_def] using
        (((hC1.differentiable one_ne_zero p.2).hasDerivAt).hasFDerivAt.comp p hasFDerivAt_snd).differentiableAt
    have hdiff : DifferentiableAt ℝ (fun q : ℝ × ℝ => L2_cb g CB.u_lift q.1 q.2) p := hdiff_p.inner ℝ hdiff_g'
    exact hasFDerivAt_prod_of_diff hdiff
      (cb_second_derivs CB hC2 hW0 hp.1 hp.2).2.2.1 (cb_second_derivs CB hC2 hW0 hp.1 hp.2).2.2.2
  let DΦ : ℝ × ℝ → (ℝ × ℝ) →L[ℝ] (ℝ × ℝ) := fun p =>
    ((1 : ℝ) • ContinuousLinearMap.fst ℝ ℝ ℝ + (0 : ℝ) • ContinuousLinearMap.snd ℝ ℝ ℝ).prod
    (L11_cb g CB.u_lift CB.N_chord p.1 p.2 • ContinuousLinearMap.fst ℝ ℝ ℝ +
     L12_cb g CB.u_lift CB.N_chord p.1 p.2 • ContinuousLinearMap.snd ℝ ℝ ℝ)
  let DΨ : ℝ × ℝ → (ℝ × ℝ) →L[ℝ] (ℝ × ℝ) := fun p =>
    ((0 : ℝ) • ContinuousLinearMap.fst ℝ ℝ ℝ + (1 : ℝ) • ContinuousLinearMap.snd ℝ ℝ ℝ).prod
    ((-L12_cb g CB.u_lift CB.N_chord p.1 p.2) • ContinuousLinearMap.fst ℝ ℝ ℝ +
     (-L22_cb g CB.u_lift CB.N_chord p.1 p.2) • ContinuousLinearMap.snd ℝ ℝ ℝ)
  have hΦ_fderiv : ∀ p ∈ StripSet, HasFDerivAt Φ (DΦ p) p := fun p hp => by
    have h1 : HasFDerivAt (fun q : ℝ × ℝ => q.1)
        ((1 : ℝ) • ContinuousLinearMap.fst ℝ ℝ ℝ + (0 : ℝ) • ContinuousLinearMap.snd ℝ ℝ ℝ) p := by
      simpa using (hasFDerivAt_fst (𝕜 := ℝ) (E := ℝ) (F := ℝ) (p := p))
    exact h1.prodMk (hL1_fderiv p hp)
  have hΨ_fderiv : ∀ p ∈ StripSet, HasFDerivAt Ψ (DΨ p) p := fun p hp => by
    have h1 : HasFDerivAt (fun q : ℝ × ℝ => q.2)
        ((0 : ℝ) • ContinuousLinearMap.fst ℝ ℝ ℝ + (1 : ℝ) • ContinuousLinearMap.snd ℝ ℝ ℝ) p := by
      simpa using (hasFDerivAt_snd (𝕜 := ℝ) (E := ℝ) (F := ℝ) (p := p))
    have h2 : HasFDerivAt (fun q : ℝ × ℝ => -L2_cb g CB.u_lift q.1 q.2)
        ((-L12_cb g CB.u_lift CB.N_chord p.1 p.2) • ContinuousLinearMap.fst ℝ ℝ ℝ +
         (-L22_cb g CB.u_lift CB.N_chord p.1 p.2) • ContinuousLinearMap.snd ℝ ℝ ℝ) p := by
      have hn := (hL2_fderiv p hp).neg
      convert hn using 1; apply ContinuousLinearMap.ext; rintro ⟨a, b⟩; simp; ring
    exact h1.prodMk h2
  have hDΦ_det : ∀ p ∈ StripSet, |(DΦ p).det| = L12_cb g CB.u_lift CB.N_chord p.1 p.2 := fun p hp => by
    dsimp only [DΦ]; rw [clm_prod_det]; simp [abs_of_nonneg (hL12_nonneg p.1 p.2 hp.1 hp.2)]
  have hDΨ_det : ∀ p ∈ StripSet, |(DΨ p).det| = L12_cb g CB.u_lift CB.N_chord p.1 p.2 := fun p hp => by
    dsimp only [DΨ]; rw [clm_prod_det]; simp [abs_of_nonneg (hL12_nonneg p.1 p.2 hp.1 hp.2)]
  have hΦ_inj : InjOn Φ StripSet := by
    rintro ⟨s1, t1⟩ hp1 ⟨s2, t2⟩ hp2 heq
    dsimp only [Φ] at heq
    have hfst : s1 = s2 := congrArg Prod.fst heq
    have hsnd : L1_cb g CB.u_lift s1 t1 = L1_cb g CB.u_lift s2 t2 := congrArg Prod.snd heq
    subst hfst
    have ht : t1 = t2 := by
      by_contra hne
      rcases lt_or_gt_of_ne hne with hlt | hgt
      · exact ne_of_lt (hL1_mono s1 hp1 hp2 hlt) hsnd
      · exact ne_of_gt (hL1_mono s1 hp2 hp1 hgt) hsnd
    exact Prod.ext rfl ht
  have hΨ_inj : InjOn Ψ StripSet := by
    rintro ⟨s1, t1⟩ hp1 ⟨s2, t2⟩ hp2 heq
    dsimp only [Ψ] at heq
    have hfst : t1 = t2 := congrArg Prod.fst heq
    have hsnd : L2_cb g CB.u_lift s1 t1 = L2_cb g CB.u_lift s2 t2 := neg_inj.mp (congrArg Prod.snd heq)
    subst hfst
    have hs : s1 = s2 := by
      by_contra hne
      rcases lt_or_gt_of_ne hne with hlt | hgt
      · exact ne_of_lt (hL2_mono t1 ⟨by linarith [hp1.2], hp1.1⟩ ⟨by linarith [hp2.2], hp2.1⟩ hlt) hsnd
      · exact ne_of_gt (hL2_mono t1 ⟨by linarith [hp2.2], hp2.1⟩ ⟨by linarith [hp1.2], hp1.1⟩ hgt) hsnd
    exact Prod.ext hs rfl
  have hΦΨ_comm : ∀ p ∈ StripSet, Φ (TD.fwd p) = Ψ p := fun p hp => by
    dsimp only [Φ, Ψ, TwistData.fwd]
    exact Prod.ext rfl (by linarith [hEL p.1 p.2 hp.1 hp.2])
  have hbwd_tot_meas : Measurable (fun p : ℝ × ℝ => if _ : p ∈ StripSet then TD.bwd p else (0, 0)) := by
    have hcont_sub : Continuous (fun p : ↥StripSet => TD.bwd p.1) :=
      continuousOn_iff_continuous_domRestrict.mp (TD.hx0_cont.prodMk continuousOn_fst)
    exact measurable_dite_of_continuousOn_open isOpen_stripSet hcont_sub (0, 0)
  have hfwd_image_meas : ∀ E : Set (ℝ × ℝ), E ⊆ StripSet → MeasurableSet E → MeasurableSet (TD.fwd '' E) := by
    intro E hE_sub hE_meas
    have heq : TD.fwd '' E = StripSet ∩ (fun p : ℝ × ℝ => if _ : p ∈ StripSet then TD.bwd p else (0, 0)) ⁻¹' E := by
      ext q; constructor
      · rintro ⟨p, hpE, rfl⟩
        have hp := hE_sub hpE
        have hq : TD.fwd p ∈ StripSet := TD.hx2_strip p.1 p.2 hp.1 hp.2
        refine ⟨hq, ?_⟩
        simp only [mem_preimage, dite_eq_left_of_eq_true (eq_true hq)]
        have : TD.bwd (TD.fwd p) = p := Prod.ext (TD.hx0_x2 p.1 p.2 hp.1 hp.2) rfl
        rwa [this]
      · rintro ⟨hq, hmem⟩
        simp only [mem_preimage, dite_eq_left_of_eq_true (eq_true hq)] at hmem
        refine ⟨TD.bwd q, hmem, Prod.ext rfl (TD.hx2_x0 q.1 q.2 hq.1 hq.2)⟩
    rw [heq]; exact isOpen_stripSet.measurableSet.inter (hbwd_tot_meas hE_meas)
  have hlintegral_fwd_eq : ∀ (E : Set (ℝ × ℝ)), E ⊆ StripSet → MeasurableSet E →
      ∀ (h : ℝ × ℝ → ENNReal),
        ∫⁻ p in E, ENNReal.ofReal (L12_cb g CB.u_lift CB.N_chord p.1 p.2) * h (TD.fwd p) ∂volume =
        ∫⁻ q in TD.fwd '' E, ENNReal.ofReal (L12_cb g CB.u_lift CB.N_chord q.1 q.2) * h q ∂volume := by
    intro E hE_sub hE_meas h
    let g_im : ℝ × ℝ → ENNReal := fun y =>
      if hy : ∃ q ∈ StripSet, Φ q = y then h hy.choose else 0
    have hg_Φ : ∀ q ∈ StripSet, g_im (Φ q) = h q := fun q hq => by
      dsimp only [g_im]
      have hex : ∃ r ∈ StripSet, Φ r = Φ q := ⟨q, hq, rfl⟩
      rw [dite_eq_left_of_eq_true (eq_true hex)]
      rw [hΦ_inj hex.choose_spec.1 hq hex.choose_spec.2]
    have hg_Ψ : ∀ p ∈ StripSet, g_im (Ψ p) = h (TD.fwd p) := fun p hp => by
      rw [← hΦΨ_comm p hp]; exact hg_Φ (TD.fwd p) (TD.hx2_strip p.1 p.2 hp.1 hp.2)
    have him_eq : Ψ '' E = Φ '' (TD.fwd '' E) := by
      ext y; constructor
      · rintro ⟨p, hpE, rfl⟩; exact ⟨TD.fwd p, ⟨p, hpE, rfl⟩, hΦΨ_comm p (hE_sub hpE)⟩
      · rintro ⟨_, ⟨p, hpE, rfl⟩, rfl⟩; exact ⟨p, hpE, (hΦΨ_comm p (hE_sub hpE)).symm⟩
    have h1 := MeasureTheory.lintegral_image_eq_lintegral_abs_det_fderiv_mul volume hE_meas
      (fun p hp => (hΨ_fderiv p (hE_sub hp)).hasFDerivWithinAt) (hΨ_inj.mono hE_sub) g_im
    have hE'_sub : TD.fwd '' E ⊆ StripSet := by
      rintro _ ⟨p, hpE, rfl⟩; exact TD.hx2_strip p.1 p.2 (hE_sub hpE).1 (hE_sub hpE).2
    have h2 := MeasureTheory.lintegral_image_eq_lintegral_abs_det_fderiv_mul volume
      (hfwd_image_meas E hE_sub hE_meas)
      (fun q hq => (hΦ_fderiv q (hE'_sub hq)).hasFDerivWithinAt) (hΦ_inj.mono hE'_sub) g_im
    rw [him_eq] at h1
    have h3 : ∫⁻ p in E, ENNReal.ofReal |(DΨ p).det| * g_im (Ψ p) ∂volume =
        ∫⁻ q in TD.fwd '' E, ENNReal.ofReal |(DΦ q).det| * g_im (Φ q) ∂volume :=
      h1.symm.trans h2
    calc ∫⁻ p in E, ENNReal.ofReal (L12_cb g CB.u_lift CB.N_chord p.1 p.2) * h (TD.fwd p) ∂volume
        = ∫⁻ p in E, ENNReal.ofReal |(DΨ p).det| * g_im (Ψ p) ∂volume :=
          setLIntegral_congr_fun hE_meas fun p hp => by rw [hDΨ_det p (hE_sub hp), hg_Ψ p (hE_sub hp)]
      _ = ∫⁻ q in TD.fwd '' E, ENNReal.ofReal |(DΦ q).det| * g_im (Φ q) ∂volume := h3
      _ = ∫⁻ q in TD.fwd '' E, ENNReal.ofReal (L12_cb g CB.u_lift CB.N_chord q.1 q.2) * h q ∂volume :=
          setLIntegral_congr_fun (hfwd_image_meas E hE_sub hE_meas) fun q hq => by
            rw [hDΦ_det q (hE'_sub hq), hg_Φ q (hE'_sub hq)]
  have hFdom_sub : Fdom ⊆ StripSet := fun _ hp => hp.1
  have hFdom_fwd : ∀ h : ℝ × ℝ → ENNReal,
      (∀ p ∈ StripSet, h (p.1 + 1, p.2 + 1) = h p) →
      ∫⁻ p in Fdom, ENNReal.ofReal (L12_cb g CB.u_lift CB.N_chord p.1 p.2) * h (TD.fwd p) ∂volume =
      ∫⁻ q in Fdom, ENNReal.ofReal (L12_cb g CB.u_lift CB.N_chord q.1 q.2) * h q ∂volume := by
    intro h hh_per
    let E0 : Set (ℝ × ℝ) := (TD.fwd '' Fdom) ∩ {q : ℝ × ℝ | q.1 < 1}
    let E1 : Set (ℝ × ℝ) := (TD.fwd '' Fdom) ∩ {q : ℝ × ℝ | 1 ≤ q.1}
    let E1s : Set (ℝ × ℝ) := {r : ℝ × ℝ | (r.1 + 1, r.2 + 1) ∈ E1}
    have hF_im_meas : MeasurableSet (TD.fwd '' Fdom) := hfwd_image_meas Fdom hFdom_sub measurableSet_Fdom
    have hE0_meas : MeasurableSet E0 := hF_im_meas.inter (measurableSet_lt measurable_fst measurable_const)
    have hE1_meas : MeasurableSet E1 := hF_im_meas.inter (measurableSet_le measurable_const measurable_fst)
    have hE1s_meas : MeasurableSet E1s :=
      ((measurable_fst.add measurable_const).prodMk (measurable_snd.add measurable_const)) hE1_meas
    have hunion1 : TD.fwd '' Fdom = E0 ∪ E1 := by
      ext q; simp only [E0, E1, mem_union, mem_inter_iff, mem_ofPred_eq]
      constructor
      · intro hq; rcases lt_or_ge q.1 1 with hlt | hge; exact Or.inl ⟨hq, hlt⟩; exact Or.inr ⟨hq, hge⟩
      · rintro (⟨hq, _⟩ | ⟨hq, _⟩) <;> exact hq
    have hdisj1 : Disjoint E0 E1 := Set.disjoint_left.mpr fun q h0 h1 => by
      have hlt : q.1 < 1 := h0.2
      have hge : 1 ≤ q.1 := h1.2
      linarith
    have hdisj2 : Disjoint E0 E1s := Set.disjoint_left.mpr fun r h0 h1 => by
      rcases h0.1 with ⟨p0, hp0, hp0_eq⟩
      rcases h1.1 with ⟨p1, hp1, hp1_eq⟩
      have hb0 : TD.bwd r = p0 := by rw [← hp0_eq]; exact Prod.ext (TD.hx0_x2 p0.1 p0.2 hp0.1.1 hp0.1.2) rfl
      have hr_strip : r ∈ StripSet := by rw [← hp0_eq]; exact TD.hx2_strip p0.1 p0.2 hp0.1.1 hp0.1.2
      have hb1 : TD.bwd (r.1 + 1, r.2 + 1) = p1 := by
        rw [← hp1_eq]; exact Prod.ext (TD.hx0_x2 p1.1 p1.2 hp1.1.1 hp1.1.2) rfl
      have hper_bwd : (TD.bwd (r.1 + 1, r.2 + 1)).1 = (TD.bwd r).1 + 1 := TD.hx0_per r.1 r.2 hr_strip.1 hr_strip.2
      have hp0_ge : 0 ≤ p0.1 := hp0.2.1
      have hp1_lt : p1.1 < 1 := hp1.2.2
      rw [hb0, hb1] at hper_bwd
      linarith
    have hunion2 : Fdom = E0 ∪ E1s := by
      ext r; constructor
      · intro hr
        set s := TD.x0 r.1 r.2
        have hs_strip := TD.hx0_strip r.1 r.2 hr.1.1 hr.1.2
        have hfwd_sr : TD.fwd (s, r.1) = r := Prod.ext rfl (TD.hx2_x0 r.1 r.2 hr.1.1 hr.1.2)
        by_cases hs0 : 0 ≤ s
        · refine Or.inl ⟨⟨(s, r.1), ⟨hs_strip, hs0, lt_trans hs_strip.1 hr.2.2⟩, hfwd_sr⟩, hr.2.2⟩
        · push Not at hs0
          have hs1_strip : (s + 1, r.1 + 1) ∈ StripSet := ⟨by linarith [hs_strip.1], by linarith [hs_strip.2]⟩
          have hfwd_sr1 : TD.fwd (s + 1, r.1 + 1) = (r.1 + 1, r.2 + 1) := by
            dsimp only [TwistData.fwd]; refine Prod.ext rfl ?_
            rw [TD.hx2_per s r.1 hs_strip.1 hs_strip.2, TD.hx2_x0 r.1 r.2 hr.1.1 hr.1.2]
          refine Or.inr ⟨⟨(s + 1, r.1 + 1), ⟨hs1_strip, by linarith [hs_strip.2, hr.2.1], by linarith⟩, hfwd_sr1⟩,
            by change 1 ≤ r.1 + 1; linarith [hr.2.1]⟩
      · rintro (⟨⟨p, hp, rfl⟩, hlt1⟩ | ⟨⟨p, hp, hp_eq⟩, hge1⟩)
        · have h1 : p.1 < p.2 := hp.1.1
          have h2 : 0 ≤ p.1 := hp.2.1
          have h3 : (TD.fwd p).1 < 1 := hlt1
          exact ⟨TD.hx2_strip p.1 p.2 hp.1.1 hp.1.2, by dsimp [TwistData.fwd]; linarith, h3⟩
        · have hp_strip := TD.hx2_strip p.1 p.2 hp.1.1 hp.1.2
          have hr1 : r.1 + 1 = p.2 := congrArg Prod.fst hp_eq |>.symm
          have hr2 : r.2 + 1 = TD.x2 p.1 p.2 := congrArg Prod.snd hp_eq |>.symm
          have hge1' : 1 ≤ r.1 + 1 := hge1
          have hps1 : p.2 < p.1 + 1 := hp.1.2
          have hp11 : p.1 < 1 := hp.2.2
          exact ⟨⟨by linarith [hp_strip.1], by linarith [hp_strip.2]⟩, by linarith, by linarith⟩
    have hshift_E1 : ∫⁻ q in E1, ENNReal.ofReal (L12_cb g CB.u_lift CB.N_chord q.1 q.2) * h q ∂volume =
        ∫⁻ r in E1s, ENNReal.ofReal (L12_cb g CB.u_lift CB.N_chord r.1 r.2) * h r ∂volume := by
      rw [← lintegral_indicator hE1_meas, ← lintegral_indicator hE1s_meas,
        ← lintegral_add_right_eq_self
          (fun r : ℝ × ℝ => E1.indicator (fun q => ENNReal.ofReal (L12_cb g CB.u_lift CB.N_chord q.1 q.2) * h q) r)
          ((1 : ℝ), (1 : ℝ))]
      refine lintegral_congr fun r => ?_
      by_cases hr : r ∈ E1s
      · have hr1 : r + ((1 : ℝ), (1 : ℝ)) ∈ E1 := hr
        have hr_F : r ∈ Fdom := hunion2 ▸ Or.inr hr
        rw [Set.indicator_of_mem hr1, Set.indicator_of_mem hr]
        change ENNReal.ofReal (L12_cb g CB.u_lift CB.N_chord (r.1 + 1) (r.2 + 1)) * h (r.1 + 1, r.2 + 1) =
          ENNReal.ofReal (L12_cb g CB.u_lift CB.N_chord r.1 r.2) * h r
        rw [hL12_per r.1 r.2 hr_F.1.1 hr_F.1.2, hh_per r hr_F.1]
      · have hr1 : r + ((1 : ℝ), (1 : ℝ)) ∉ E1 := hr
        rw [Set.indicator_of_notMem hr1, Set.indicator_of_notMem hr]
    rw [hlintegral_fwd_eq Fdom hFdom_sub measurableSet_Fdom h, hunion1, lintegral_union hE1_meas hdisj1,
      hshift_E1, ← lintegral_union hE1s_meas hdisj2, ← hunion2]
  let p_dummy : Phase := qStrip (0, 1 / 2) (by norm_num : (0 : ℝ) < 1 / 2 ∧ (1 / 2 : ℝ) < 0 + 1)
  let qFdom : ℝ × ℝ → Phase := fun p => if hp : p ∈ StripSet then qStrip p hp else p_dummy
  have hqFdom_meas : Measurable qFdom :=
    measurable_dite_of_continuousOn_open isOpen_stripSet continuous_qStripSub p_dummy
  let ν : Measure (ℝ × ℝ) :=
    (volume.restrict Fdom).withDensity (fun p => ENNReal.ofReal (L12_cb g CB.u_lift CB.N_chord p.1 p.2))
  let μ : Measure Phase := Measure.map qFdom ν
  have hμ_apply : ∀ A : Set Phase, MeasurableSet A →
      μ A = ∫⁻ p in Fdom, ENNReal.ofReal (L12_cb g CB.u_lift CB.N_chord p.1 p.2) *
        (qFdom ⁻¹' A).indicator 1 p ∂volume := by
    intro A hA
    rw [Measure.map_apply hqFdom_meas hA, withDensity_apply _ (hqFdom_meas hA),
      Measure.restrict_restrict (hqFdom_meas hA),
      ← setLIntegral_indicator (hqFdom_meas hA)]
    refine setLIntegral_congr_fun measurableSet_Fdom fun p _ => ?_
    by_cases hpA : p ∈ qFdom ⁻¹' A <;> simp [hpA]
  have hμ_fin : IsFiniteMeasure μ := by
    constructor
    rw [hμ_apply univ MeasurableSet.univ]
    have hF_sub_box : Fdom ⊆ Icc (0 : ℝ) 1 ×ˢ Icc (0 : ℝ) 2 := fun p hp =>
      ⟨⟨hp.2.1, hp.2.2.le⟩, ⟨by linarith [hp.1.1, hp.2.1], by linarith [hp.1.2, hp.2.2]⟩⟩
    calc ∫⁻ p in Fdom, ENNReal.ofReal (L12_cb g CB.u_lift CB.N_chord p.1 p.2) *
            (qFdom ⁻¹' univ).indicator 1 p ∂volume
        ≤ ∫⁻ _ in Fdom, ENNReal.ofReal C ∂volume := by
          refine setLIntegral_mono' measurableSet_Fdom fun p hp => ?_
          simp only [preimage_univ, indicator_univ, Pi.one_apply, mul_one]
          exact ENNReal.ofReal_le_ofReal ((le_abs_self _).trans (hC p.1 p.2 hp.1.1 hp.1.2).2.2)
      _ ≤ ∫⁻ _ in Icc (0 : ℝ) 1 ×ˢ Icc (0 : ℝ) 2, ENNReal.ofReal C ∂volume :=
          lintegral_mono_set hF_sub_box
      _ = ENNReal.ofReal C * volume (Icc (0 : ℝ) 1 ×ˢ Icc (0 : ℝ) 2) := setLIntegral_const _ _
      _ < ⊤ := by
          have hv : volume (Icc (0 : ℝ) 1 ×ˢ Icc (0 : ℝ) 2) = ENNReal.ofReal 2 := by
            change (volume.prod volume) (Icc (0 : ℝ) 1 ×ˢ Icc (0 : ℝ) 2) = _
            rw [Measure.prod_prod, Real.volume_Icc, Real.volume_Icc]; norm_num
          rw [hv]; exact ENNReal.mul_lt_top ENNReal.ofReal_lt_top ENNReal.ofReal_lt_top
  have hμ_mp : MeasurePreserving T μ μ := by
    refine ⟨T.continuous.measurable, ?_⟩
    ext A hA
    rw [Measure.map_apply T.continuous.measurable hA, hμ_apply (T ⁻¹' A) (T.continuous.measurable hA),
      hμ_apply A hA]
    have hper_ind : ∀ p ∈ StripSet,
        (qFdom ⁻¹' A).indicator (1 : ℝ × ℝ → ENNReal) (p.1 + 1, p.2 + 1) =
        (qFdom ⁻¹' A).indicator 1 p := fun p hp => by
      have hp1 : (p.1 + 1, p.2 + 1) ∈ StripSet := ⟨by linarith [hp.1], by linarith [hp.2]⟩
      have hqeq : qFdom (p.1 + 1, p.2 + 1) = qFdom p := by
        dsimp only [qFdom]
        rw [dite_eq_left_of_eq_true (eq_true hp1), dite_eq_left_of_eq_true (eq_true hp)]
        exact qStrip_add_one hp
      by_cases hmem : p ∈ qFdom ⁻¹' A
      · rw [Set.indicator_of_mem (show (p.1 + 1, p.2 + 1) ∈ qFdom ⁻¹' A by rw [mem_preimage, hqeq]; exact hmem),
            Set.indicator_of_mem hmem]; rfl
      · rw [Set.indicator_of_notMem (show (p.1 + 1, p.2 + 1) ∉ qFdom ⁻¹' A by rw [mem_preimage, hqeq]; exact hmem),
            Set.indicator_of_notMem hmem]
    have hcongr : ∫⁻ p in Fdom, ENNReal.ofReal (L12_cb g CB.u_lift CB.N_chord p.1 p.2) *
            (qFdom ⁻¹' (T ⁻¹' A)).indicator 1 p ∂volume =
        ∫⁻ p in Fdom, ENNReal.ofReal (L12_cb g CB.u_lift CB.N_chord p.1 p.2) *
            (qFdom ⁻¹' A).indicator 1 (TD.fwd p) ∂volume := by
      refine setLIntegral_congr_fun measurableSet_Fdom fun p hp => ?_
      have hfq : TD.fwd p ∈ StripSet := TD.hx2_strip p.1 p.2 hp.1.1 hp.1.2
      have hTeq : T (qFdom p) = qFdom (TD.fwd p) := by
        dsimp only [qFdom]
        rw [dite_eq_left_of_eq_true (eq_true hp.1), dite_eq_left_of_eq_true (eq_true hfq)]
        exact TD.hx2_lift ⟨p, hp.1⟩
      congr 1
      by_cases hmem : TD.fwd p ∈ qFdom ⁻¹' A
      · rw [Set.indicator_of_mem (show p ∈ qFdom ⁻¹' (T ⁻¹' A) by rw [mem_preimage, mem_preimage, hTeq]; exact hmem),
            Set.indicator_of_mem hmem]; rfl
      · rw [Set.indicator_of_notMem (show p ∉ qFdom ⁻¹' (T ⁻¹' A) by rw [mem_preimage, mem_preimage, hTeq]; exact hmem),
            Set.indicator_of_notMem hmem]
    rw [hcongr, hFdom_fwd _ hper_ind]
  have hμ_pos : ∀ U : Set Phase, IsOpen U → U.Nonempty → 0 < μ U := by
    intro U hU ⟨p0, hp0U⟩
    obtain ⟨r1, hr1⟩ := QuotientAddGroup.mk_surjective p0.val.1
    obtain ⟨r2, hr2⟩ := QuotientAddGroup.mk_surjective p0.val.2
    set s0 := Int.fract r1
    set gap := Int.fract (r2 - s0)
    set t0 := s0 + gap
    have hs0_ge : 0 ≤ s0 := Int.fract_nonneg r1
    have hs0_lt : s0 < 1 := Int.fract_lt_one r1
    have hs0_coe : (s0 : BoundaryCircle) = p0.val.1 := by
      rw [← hr1]; exact (coe_addCircle_eq_iff s0 r1).mpr ⟨-⌊r1⌋, by dsimp [s0]; rw [Int.fract]; push_cast; ring⟩
    have ht0_coe : (t0 : BoundaryCircle) = p0.val.2 := by
      rw [← hr2]
      exact (coe_addCircle_eq_iff t0 r2).mpr ⟨-⌊r2 - s0⌋, by dsimp [t0, gap]; rw [Int.fract]; push_cast; ring⟩
    have hgap_pos : 0 < gap := by
      rcases lt_or_eq_of_le (Int.fract_nonneg (r2 - s0)) with hpos | h0
      · exact hpos
      · exfalso
        have hts : t0 = s0 := by dsimp only [t0]; linarith
        rw [hts] at ht0_coe
        exact p0.2 (hs0_coe.symm.trans ht0_coe)
    have hgap_lt : gap < 1 := Int.fract_lt_one _
    have hp0_strip : (s0, t0) ∈ StripSet := ⟨by linarith, by linarith⟩
    have hq_eq : qStrip (s0, t0) hp0_strip = p0 := Subtype.ext (Prod.ext hs0_coe ht0_coe)
    have hopen_pre : IsOpen {p : ℝ × ℝ | ∃ hp : p ∈ StripSet, qStrip p hp ∈ U} := by
      have heq : {p : ℝ × ℝ | ∃ hp : p ∈ StripSet, qStrip p hp ∈ U} = Subtype.val '' (qStripSub ⁻¹' U) := by
        ext p; simp [qStripSub]
      rw [heq]; exact isOpen_stripSet.isOpenMap_subtype_val _ (hU.preimage continuous_qStripSub)
    obtain ⟨δ, hδ_pos, hδ_ball⟩ := Metric.isOpen_iff.mp hopen_pre (s0, t0) ⟨hp0_strip, hq_eq ▸ hp0U⟩
    set δ' := min (δ / 2) (min ((1 - s0) / 2) (min (gap / 2) ((1 - gap) / 2)))
    have hδ'_pos : 0 < δ' := lt_min (by linarith) (lt_min (by linarith) (lt_min (by linarith) (by linarith)))
    have hδ'_le1 : δ' ≤ δ / 2 := min_le_left _ _
    have hδ'_le2 : δ' ≤ (1 - s0) / 2 := (min_le_right _ _).trans (min_le_left _ _)
    have hδ'_le3 : δ' ≤ gap / 2 := ((min_le_right _ _).trans (min_le_right _ _)).trans (min_le_left _ _)
    have hδ'_le4 : δ' ≤ (1 - gap) / 2 := ((min_le_right _ _).trans (min_le_right _ _)).trans (min_le_right _ _)
    set a1 := s0; set b1 := s0 + δ'
    set a2 := t0 - δ' / 2; set b2 := t0 + δ' / 2
    have hB_sub : Ioo a1 b1 ×ˢ Ioo a2 b2 ⊆ Fdom ∩ qFdom ⁻¹' U := by
      rintro ⟨s, t⟩ ⟨⟨hs1, hs2⟩, ⟨ht1, ht2⟩⟩
      dsimp only [a1, b1, a2, b2] at hs1 hs2 ht1 ht2
      have hdist : dist (s, t) (s0, t0) < δ := by
        rw [Prod.dist_eq, Real.dist_eq, Real.dist_eq]
        exact max_lt (abs_lt.mpr ⟨by linarith, by linarith⟩) (abs_lt.mpr ⟨by linarith, by linarith⟩)
      obtain ⟨hp_s, hpU⟩ := hδ_ball hdist
      refine ⟨⟨hp_s, by linarith, by linarith⟩, ?_⟩
      change (if hp : (s, t) ∈ StripSet then qStrip (s, t) hp else p_dummy) ∈ U
      rw [dite_eq_left_of_eq_true (eq_true hp_s)]; exact hpU
    set s1 := (a1 + b1) / 2
    have hs1_mem : s1 ∈ Ioo a1 b1 := ⟨by dsimp [s1, a1, b1]; linarith, by dsimp [s1, a1, b1]; linarith⟩
    have ha2_in : a2 ∈ Ioo s1 (s1 + 1) := ⟨by dsimp [s1, a1, b1, a2, t0]; linarith, by dsimp [s1, a1, b1, a2, t0]; linarith⟩
    have hb2_in : b2 ∈ Ioo s1 (s1 + 1) := ⟨by dsimp [s1, a1, b1, b2, t0]; linarith, by dsimp [s1, a1, b1, b2, t0]; linarith⟩
    have ha2b2 : a2 < b2 := by dsimp [a2, b2]; linarith
    have hu_ab : CB.u_lift s1 a2 < CB.u_lift s1 b2 := hu_mono_right s1 ha2_in hb2_in ha2b2
    obtain ⟨u0, hu0_mem, hk0_pos⟩ := exists_k0_pos_Ioo hC2 hW0 hK0 hStrict hu_ab
    have hu_cont_ab : ContinuousOn (fun t => CB.u_lift s1 t) (Icc a2 b2) :=
      fun t ht => (cb_u_lift_d2 CB (lt_of_lt_of_le ha2_in.1 ht.1) (lt_of_le_of_lt ht.2 hb2_in.2)).continuousAt.continuousWithinAt
    obtain ⟨t1, ht1_mem, ht1_eq⟩ := intermediate_value_Ioo ha2b2.le hu_cont_ab hu0_mem
    dsimp only at ht1_eq
    have hp1_B : (s1, t1) ∈ Ioo a1 b1 ×ˢ Ioo a2 b2 := ⟨hs1_mem, ht1_mem⟩
    have hp1_strip : (s1, t1) ∈ StripSet := (hB_sub hp1_B).1.1
    have hL12_p1 : 0 < L12_cb g CB.u_lift CB.N_chord s1 t1 :=
      hL12_pos_of_k0 s1 t1 hp1_strip.1 hp1_strip.2 (by rwa [ht1_eq])
    have hL12_nh : ∀ᶠ p : ℝ × ℝ in 𝓝 (s1, t1),
        L12_cb g CB.u_lift CB.N_chord s1 t1 / 2 < L12_cb g CB.u_lift CB.N_chord p.1 p.2 :=
      (hL12_cont.continuousAt (isOpen_stripSet.mem_nhds hp1_strip)).tendsto.eventually
        (Ioi_mem_nhds (half_lt_self hL12_p1))
    have hB_nh : ∀ᶠ p : ℝ × ℝ in 𝓝 (s1, t1), p ∈ Ioo a1 b1 ×ˢ Ioo a2 b2 :=
      (isOpen_Ioo.prod isOpen_Ioo).mem_nhds hp1_B
    obtain ⟨ρ, hρ_pos, hρ⟩ := Metric.eventually_nhds_iff.mp (hB_nh.and hL12_nh)
    set r0 := ρ / 2
    have hr0_pos : 0 < r0 := half_pos hρ_pos
    let R : Set (ℝ × ℝ) := Ioo (s1 - r0) (s1 + r0) ×ˢ Ioo (t1 - r0) (t1 + r0)
    have hR_sub : R ⊆ Fdom ∩ qFdom ⁻¹' U := by
      rintro ⟨s, t⟩ ⟨⟨hs1, hs2⟩, ⟨ht1, ht2⟩⟩
      dsimp only [r0] at hs1 hs2 ht1 ht2
      have hdist : dist (s, t) (s1, t1) < ρ := by
        rw [Prod.dist_eq, Real.dist_eq, Real.dist_eq]
        dsimp only
        exact max_lt (abs_lt.mpr ⟨by linarith, by linarith⟩) (abs_lt.mpr ⟨by linarith, by linarith⟩)
      exact hB_sub (hρ hdist).1
    have hR_ge : ∀ p ∈ R,
        ENNReal.ofReal (L12_cb g CB.u_lift CB.N_chord s1 t1 / 2) ≤
        ENNReal.ofReal (L12_cb g CB.u_lift CB.N_chord p.1 p.2) := by
      rintro ⟨s, t⟩ ⟨⟨hs1, hs2⟩, ⟨ht1, ht2⟩⟩
      dsimp only [r0] at hs1 hs2 ht1 ht2
      have hdist : dist (s, t) (s1, t1) < ρ := by
        rw [Prod.dist_eq, Real.dist_eq, Real.dist_eq]
        dsimp only
        exact max_lt (abs_lt.mpr ⟨by linarith, by linarith⟩) (abs_lt.mpr ⟨by linarith, by linarith⟩)
      exact ENNReal.ofReal_le_ofReal (hρ hdist).2.le
    rw [hμ_apply U hU.measurableSet]
    have hpos_R : 0 < ENNReal.ofReal (L12_cb g CB.u_lift CB.N_chord s1 t1 / 2) * volume R := by
      have hvol : volume R = ENNReal.ofReal (2 * r0) * ENNReal.ofReal (2 * r0) := by
        change (volume.prod volume) (Ioo (s1 - r0) (s1 + r0) ×ˢ Ioo (t1 - r0) (t1 + r0)) = _
        rw [Measure.prod_prod, Real.volume_Ioo, Real.volume_Ioo]
        congr 1 <;> congr 1 <;> ring
      rw [hvol]
      exact ENNReal.mul_pos (ENNReal.ofReal_pos.mpr (half_pos hL12_p1)).ne'
        (ENNReal.mul_pos (ENNReal.ofReal_pos.mpr (by linarith)).ne' (ENNReal.ofReal_pos.mpr (by linarith)).ne').ne'
    calc (0 : ENNReal) < ENNReal.ofReal (L12_cb g CB.u_lift CB.N_chord s1 t1 / 2) * volume R := hpos_R
      _ = ∫⁻ _ in R, ENNReal.ofReal (L12_cb g CB.u_lift CB.N_chord s1 t1 / 2) ∂volume := (setLIntegral_const R _).symm
      _ ≤ ∫⁻ p in R, ENNReal.ofReal (L12_cb g CB.u_lift CB.N_chord p.1 p.2) * (qFdom ⁻¹' U).indicator 1 p ∂volume := by
          refine setLIntegral_mono' (isOpen_Ioo.prod isOpen_Ioo).measurableSet fun p hp => ?_
          rw [Set.indicator_of_mem (hR_sub hp).2, Pi.one_apply, mul_one]
          exact hR_ge p hp
      _ ≤ ∫⁻ p in Fdom, ENNReal.ofReal (L12_cb g CB.u_lift CB.N_chord p.1 p.2) * (qFdom ⁻¹' U).indicator 1 p ∂volume :=
          lintegral_mono_set (fun p hp => (hR_sub hp).1)
  exact ⟨μ, hμ_fin, hμ_mp, hμ_pos, hFdom_fwd⟩

lemma integral_fdom_band_eq_iterated {a b : ℝ} (F : ℝ → ℝ → ℝ)
    (hFa_cont : Continuous (F a)) (hFb_cont : Continuous (F b))
    (hFa_strip : ∀ x, x < F a x ∧ F a x < x + 1)
    (hFb_strip : ∀ x, x < F b x ∧ F b x < x + 1)
    (hFab : ∀ x, F a x ≤ F b x)
    {G : ℝ × ℝ → ℝ} (hG_meas : Measurable G)
    (hG_bdd : ∃ M : ℝ, ∀ p ∈ Fdom, F a p.1 ≤ p.2 → p.2 ≤ F b p.1 → |G p| ≤ M) :
    ∫ p in {p : ℝ × ℝ | p ∈ Fdom ∧ F a p.1 ≤ p.2 ∧ p.2 ≤ F b p.1}, G p ∂volume =
    ∫ s in (0:ℝ)..1, ∫ t in (F a s)..(F b s), G (s, t) := by
  let S : Set (ℝ × ℝ) := {p : ℝ × ℝ | p ∈ Fdom ∧ F a p.1 ≤ p.2 ∧ p.2 ≤ F b p.1}
  have hS_meas : MeasurableSet S :=
    measurableSet_Fdom.inter
      ((measurableSet_le (hFa_cont.measurable.comp measurable_fst) measurable_snd).inter
       (measurableSet_le measurable_snd (hFb_cont.measurable.comp measurable_fst)))
  obtain ⟨M, hM⟩ := hG_bdd
  have hS_sub_box : S ⊆ Icc (0:ℝ) 1 ×ˢ Icc (0:ℝ) 2 := fun p hp =>
    ⟨⟨hp.1.2.1, hp.1.2.2.le⟩, ⟨by linarith [hp.1.1.1, hp.1.2.1], by linarith [hp.1.1.2, hp.1.2.2]⟩⟩
  have hvol_box : (volume : Measure (ℝ × ℝ)) (Icc (0:ℝ) 1 ×ˢ Icc (0:ℝ) 2) < ⊤ := by
    change (volume.prod volume) (Icc (0:ℝ) 1 ×ˢ Icc (0:ℝ) 2) < ⊤
    rw [Measure.prod_prod, Real.volume_Icc, Real.volume_Icc]
    exact ENNReal.mul_lt_top ENNReal.ofReal_lt_top ENNReal.ofReal_lt_top
  have hInt_S : Integrable (S.indicator G) (volume.prod volume) := by
    have hfin_box : IsFiniteMeasure ((volume.prod volume).restrict (Icc (0:ℝ) 1 ×ˢ Icc (0:ℝ) 2)) :=
      ⟨by rw [Measure.restrict_apply_univ]; exact hvol_box⟩
    have h_on : IntegrableOn (S.indicator G) (Icc (0:ℝ) 1 ×ˢ Icc (0:ℝ) 2) (volume.prod volume) := by
      refine Integrable.of_bound (hG_meas.indicator hS_meas).aestronglyMeasurable (max M 0) ?_
      filter_upwards with p
      by_cases hp : p ∈ S
      · rw [Set.indicator_of_mem hp, Real.norm_eq_abs]; exact (hM p hp.1 hp.2.1 hp.2.2).trans (le_max_left _ _)
      · rw [Set.indicator_of_notMem hp, norm_zero]; exact le_max_right _ _
    have heq : (Icc (0:ℝ) 1 ×ˢ Icc (0:ℝ) 2).indicator (S.indicator G) = S.indicator G := by
      ext p; by_cases hp : p ∈ S
      · rw [Set.indicator_of_mem (hS_sub_box hp), Set.indicator_of_mem hp]
      · rw [Set.indicator_of_notMem hp]
        by_cases hb : p ∈ Icc (0:ℝ) 1 ×ˢ Icc (0:ℝ) 2
        · rw [Set.indicator_of_mem hb, Set.indicator_of_notMem hp]
        · rw [Set.indicator_of_notMem hb]
    rw [← heq]
    exact (integrable_indicator_iff (isClosed_Icc.prod isClosed_Icc).measurableSet).mpr h_on
  rw [← integral_indicator hS_meas]
  change ∫ p, S.indicator G p ∂(volume.prod volume) = _
  rw [integral_prod _ hInt_S]
  have hinner : ∀ s : ℝ, ∫ t, S.indicator G (s, t) =
      (Ico (0:ℝ) 1).indicator (fun s => ∫ t in (F a s)..(F b s), G (s, t)) s := by
    intro s
    by_cases hs : s ∈ Ico (0:ℝ) 1
    · rw [Set.indicator_of_mem hs, intervalIntegral.integral_of_le (hFab s),
        ← integral_Icc_eq_integral_Ioc, ← integral_indicator measurableSet_Icc]
      congr 1; ext t
      by_cases ht : t ∈ Icc (F a s) (F b s)
      · have hp : (s, t) ∈ S :=
          ⟨⟨⟨lt_of_lt_of_le (hFa_strip s).1 ht.1, lt_of_le_of_lt ht.2 (hFb_strip s).2⟩, hs.1, hs.2⟩, ht.1, ht.2⟩
        rw [Set.indicator_of_mem hp, Set.indicator_of_mem ht]
      · have hp : (s, t) ∉ S := fun (h : (s, t) ∈ S) => ht ⟨h.2.1, h.2.2⟩
        rw [Set.indicator_of_notMem hp, Set.indicator_of_notMem ht]
    · rw [Set.indicator_of_notMem hs]
      have h0 : (fun t => S.indicator G (s, t)) = fun _ => (0 : ℝ) := by
        ext t; exact Set.indicator_of_notMem (f := G) (fun (h : (s, t) ∈ S) => hs ⟨h.1.2.1, h.1.2.2⟩)
      rw [h0, integral_zero]
  simp_rw [hinner]
  rw [integral_indicator measurableSet_Ico, integral_Ico_eq_integral_Ioc,
    ← intervalIntegral.integral_of_le (by norm_num : (0:ℝ) ≤ 1)]

theorem shift_invariance_of_foliation
    {T : Phase ≃ₜ Phase} (TD : TwistData T)
    (L12 F : ℝ → ℝ → ℝ)
    (hL12_cont : ContinuousOn (Function.uncurry L12) StripSet)
    (hL12_nonneg : ∀ s t, s < t → t < s + 1 → 0 ≤ L12 s t)
    (hL12_bdd : ∃ C > 0, ∀ s t, s < t → t < s + 1 → |L12 s t| ≤ C)
    (hF_cont_x : ∀ α ∈ Ioo (0:ℝ) 1, Continuous (F α))
    (hF_per : ∀ α ∈ Ioo (0:ℝ) 1, ∀ x, F α (x + 1) = F α x + 1)
    (hF_strip : ∀ α ∈ Ioo (0:ℝ) 1, ∀ x, x < F α x ∧ F α x < x + 1)
    (hF_x2 : ∀ α ∈ Ioo (0:ℝ) 1, ∀ x, TD.x2 x (F α x) = F α (F α x))
    (hF_mono_α : ∀ x, StrictMonoOn (fun α => F α x) (Ioo (0:ℝ) 1))
    (hF_bij : ∀ s t, s < t → t < s + 1 → ∃! α ∈ Ioo (0:ℝ) 1, F α s = t)
    (hFdom_fwd : ∀ h : ℝ × ℝ → ENNReal,
      (∀ p ∈ StripSet, h (p.1 + 1, p.2 + 1) = h p) →
      ∫⁻ p in Fdom, ENNReal.ofReal (L12 p.1 p.2) * h (TD.fwd p) ∂volume =
      ∫⁻ q in Fdom, ENNReal.ofReal (L12 q.1 q.2) * h q ∂volume)
    (a b : ℝ) (ha : 0 < a) (hab : a < b) (hb : b < 1)
    (φ : ℝ → ℝ → ℝ) (hφ_meas : Measurable (Function.uncurry φ))
    (hφ_per : ∀ s t, s < t → t < s + 1 → φ (s + 1) (t + 1) = φ s t)
    (hφ_bdd : ∃ M, ∀ s t, F a s ≤ t → t ≤ F b s → |φ s t| ≤ M) :
    ∫ s in (0:ℝ)..1, ∫ t in (F a s)..(F b s), φ s t * L12 s t =
    ∫ s in (0:ℝ)..1, ∫ t in (F a s)..(F b s), φ t (TD.x2 s t) * L12 s t := by
  have ha_mem : a ∈ Ioo (0:ℝ) 1 := ⟨ha, lt_trans hab hb⟩
  have hb_mem : b ∈ Ioo (0:ℝ) 1 := ⟨lt_trans ha hab, hb⟩
  have hFab : ∀ x, F a x ≤ F b x := fun x => (hF_mono_α x ha_mem hb_mem hab).le
  let Band : Set (ℝ × ℝ) := {p : ℝ × ℝ | p ∈ StripSet ∧ F a p.1 ≤ p.2 ∧ p.2 ≤ F b p.1}
  have hBand_meas : MeasurableSet Band :=
    isOpen_stripSet.measurableSet.inter
      ((measurableSet_le ((hF_cont_x a ha_mem).measurable.comp measurable_fst) measurable_snd).inter
       (measurableSet_le measurable_snd ((hF_cont_x b hb_mem).measurable.comp measurable_fst)))
  have hBand_per : ∀ p ∈ StripSet, (p.1 + 1, p.2 + 1) ∈ Band ↔ p ∈ Band := fun p hp => by
    have hp1 : (p.1 + 1, p.2 + 1) ∈ StripSet := ⟨by linarith [hp.1], by linarith [hp.2]⟩
    simp only [Band, mem_ofPred_eq, hp, hp1, true_and, hF_per a ha_mem p.1, hF_per b hb_mem p.1]
    constructor <;> rintro ⟨h1, h2⟩ <;> exact ⟨by linarith, by linarith⟩
  have hBand_fwd : ∀ p ∈ StripSet, TD.fwd p ∈ Band ↔ p ∈ Band := fun p hp => by
    obtain ⟨α, ⟨hα_mem, hFα⟩, _⟩ := hF_bij p.1 p.2 hp.1 hp.2
    have hfq : TD.fwd p ∈ StripSet := TD.hx2_strip p.1 p.2 hp.1 hp.2
    have hfwd_val : (TD.fwd p).2 = F α p.2 := by
      dsimp only [TwistData.fwd]; rw [← hFα, hF_x2 α hα_mem p.1]
    have h1 : F a p.1 ≤ F α p.1 ↔ a ≤ α := by
      constructor
      · intro hle; by_contra hgt; push Not at hgt; linarith [hF_mono_α p.1 hα_mem ha_mem hgt]
      · intro hle; rcases eq_or_lt_of_le hle with rfl | hlt; exact le_rfl; exact (hF_mono_α p.1 ha_mem hα_mem hlt).le
    have h2 : F α p.1 ≤ F b p.1 ↔ α ≤ b := by
      constructor
      · intro hle; by_contra hgt; push Not at hgt; linarith [hF_mono_α p.1 hb_mem hα_mem hgt]
      · intro hle; rcases eq_or_lt_of_le hle with rfl | hlt; exact le_rfl; exact (hF_mono_α p.1 hα_mem hb_mem hlt).le
    have h3 : F a p.2 ≤ F α p.2 ↔ a ≤ α := by
      constructor
      · intro hle; by_contra hgt; push Not at hgt; linarith [hF_mono_α p.2 hα_mem ha_mem hgt]
      · intro hle; rcases eq_or_lt_of_le hle with rfl | hlt; exact le_rfl; exact (hF_mono_α p.2 ha_mem hα_mem hlt).le
    have h4 : F α p.2 ≤ F b p.2 ↔ α ≤ b := by
      constructor
      · intro hle; by_contra hgt; push Not at hgt; linarith [hF_mono_α p.2 hb_mem hα_mem hgt]
      · intro hle; rcases eq_or_lt_of_le hle with rfl | hlt; exact le_rfl; exact (hF_mono_α p.2 hα_mem hb_mem hlt).le
    simp only [Band, mem_ofPred_eq, hp, hfq, true_and, hfwd_val]
    change (F a p.2 ≤ F α p.2 ∧ F α p.2 ≤ F b p.2) ↔ (F a p.1 ≤ p.2 ∧ p.2 ≤ F b p.1)
    rw [h3, h4, ← hFα, h1, h2]
  obtain ⟨M, hM⟩ := hφ_bdd
  obtain ⟨C, hC_pos, hC⟩ := hL12_bdd
  set M0 := max M 0
  have hM0_nn : 0 ≤ M0 := le_max_right M 0
  have hφ_ge : ∀ p ∈ Band, 0 ≤ φ p.1 p.2 + M0 := fun p hp => by
    have := (abs_le.mp (hM p.1 p.2 hp.2.1 hp.2.2)).1; linarith [le_max_left M 0]
  let hfn : ℝ × ℝ → ENNReal := Band.indicator (fun q => ENNReal.ofReal (φ q.1 q.2 + M0))
  have hh_per : ∀ p ∈ StripSet, hfn (p.1 + 1, p.2 + 1) = hfn p := fun p hp => by
    dsimp only [hfn]
    by_cases hB : p ∈ Band
    · rw [Set.indicator_of_mem ((hBand_per p hp).mpr hB), Set.indicator_of_mem hB, hφ_per p.1 p.2 hp.1 hp.2]
    · rw [Set.indicator_of_notMem (mt (hBand_per p hp).mp hB), Set.indicator_of_notMem hB]
  have hlin_eq := hFdom_fwd hfn hh_per
  let S : Set (ℝ × ℝ) := {p : ℝ × ℝ | p ∈ Fdom ∧ F a p.1 ≤ p.2 ∧ p.2 ≤ F b p.1}
  have hS_eq : S = Band ∩ Fdom := by
    ext p; simp only [S, Band, mem_ofPred_eq, mem_inter_iff]
    constructor
    · rintro ⟨hpF, h1, h2⟩; exact ⟨⟨hpF.1, h1, h2⟩, hpF⟩
    · rintro ⟨⟨_, h1, h2⟩, hpF⟩; exact ⟨hpF, h1, h2⟩
  have hS_meas : MeasurableSet S := hS_eq ▸ hBand_meas.inter measurableSet_Fdom
  have hlin_S : ∫⁻ p in S, ENNReal.ofReal ((φ p.2 (TD.x2 p.1 p.2) + M0) * L12 p.1 p.2) ∂volume =
      ∫⁻ p in S, ENNReal.ofReal ((φ p.1 p.2 + M0) * L12 p.1 p.2) ∂volume := by
    have hL : ∫⁻ p in Fdom, ENNReal.ofReal (L12 p.1 p.2) * hfn (TD.fwd p) ∂volume =
        ∫⁻ p in S, ENNReal.ofReal ((φ p.2 (TD.x2 p.1 p.2) + M0) * L12 p.1 p.2) ∂volume := by
      rw [hS_eq, ← setLIntegral_indicator hBand_meas]
      refine setLIntegral_congr_fun measurableSet_Fdom fun p hpF => ?_
      dsimp only [hfn]
      by_cases hpB : p ∈ Band
      · rw [Set.indicator_of_mem ((hBand_fwd p hpF.1).mpr hpB), Set.indicator_of_mem hpB,
          ← ENNReal.ofReal_mul (hL12_nonneg p.1 p.2 hpF.1.1 hpF.1.2), mul_comm]
        rfl
      · rw [Set.indicator_of_notMem (mt (hBand_fwd p hpF.1).mp hpB), mul_zero, Set.indicator_of_notMem hpB]
    have hR : ∫⁻ q in Fdom, ENNReal.ofReal (L12 q.1 q.2) * hfn q ∂volume =
        ∫⁻ p in S, ENNReal.ofReal ((φ p.1 p.2 + M0) * L12 p.1 p.2) ∂volume := by
      rw [hS_eq, ← setLIntegral_indicator hBand_meas]
      refine setLIntegral_congr_fun measurableSet_Fdom fun q hqF => ?_
      dsimp only [hfn]
      by_cases hqB : q ∈ Band
      · rw [Set.indicator_of_mem hqB, Set.indicator_of_mem hqB,
          ← ENNReal.ofReal_mul (hL12_nonneg q.1 q.2 hqF.1.1 hqF.1.2), mul_comm]
      · rw [Set.indicator_of_notMem hqB, mul_zero, Set.indicator_of_notMem hqB]
    rw [← hL, ← hR, hlin_eq]
  let L12t : ℝ × ℝ → ℝ := fun p => if _ : p ∈ StripSet then L12 p.1 p.2 else 0
  let fwdt : ℝ × ℝ → ℝ × ℝ := fun p => if _ : p ∈ StripSet then TD.fwd p else (0, 0)
  have hL12t_eq : ∀ p ∈ StripSet, L12t p = L12 p.1 p.2 := fun p hp =>
    dite_eq_left_of_eq_true (eq_true hp)
  have hfwdt_eq : ∀ p ∈ StripSet, fwdt p = TD.fwd p := fun p hp =>
    dite_eq_left_of_eq_true (eq_true hp)
  have hL12t_meas : Measurable L12t :=
    measurable_dite_of_continuousOn_open isOpen_stripSet (continuousOn_iff_continuous_domRestrict.mp hL12_cont) 0
  have hfwdt_meas : Measurable fwdt :=
    measurable_dite_of_continuousOn_open isOpen_stripSet
      (continuousOn_iff_continuous_domRestrict.mp (continuousOn_snd.prodMk TD.hx2_cont)) (0, 0)
  have hG1_meas : Measurable (fun p : ℝ × ℝ => Function.uncurry φ p * L12t p) := hφ_meas.mul hL12t_meas
  have hG2_meas : Measurable (fun p : ℝ × ℝ => Function.uncurry φ (fwdt p) * L12t p) :=
    (hφ_meas.comp hfwdt_meas).mul hL12t_meas
  have hS_fin : IsFiniteMeasure (volume.restrict S) := by
    constructor; rw [Measure.restrict_apply_univ]
    have hsub : S ⊆ Icc (0:ℝ) 1 ×ˢ Icc (0:ℝ) 2 := fun p hp =>
      ⟨⟨hp.1.2.1, hp.1.2.2.le⟩, ⟨by linarith [hp.1.1.1, hp.1.2.1], by linarith [hp.1.1.2, hp.1.2.2]⟩⟩
    calc volume S ≤ volume (Icc (0:ℝ) 1 ×ˢ Icc (0:ℝ) 2) := measure_mono hsub
      _ < ⊤ := by
        change (volume.prod volume) (Icc (0:ℝ) 1 ×ˢ Icc (0:ℝ) 2) < ⊤
        rw [Measure.prod_prod, Real.volume_Icc, Real.volume_Icc]
        exact ENNReal.mul_lt_top ENNReal.ofReal_lt_top ENNReal.ofReal_lt_top
  have hInt_G1 : Integrable (fun p : ℝ × ℝ => Function.uncurry φ p * L12t p) (volume.restrict S) := by
    refine Integrable.of_bound hG1_meas.aestronglyMeasurable (M0 * C) ?_
    filter_upwards [ae_restrict_mem hS_meas] with p hp
    have hpS := hp.1.1
    rw [Real.norm_eq_abs, abs_mul, hL12t_eq p hpS]
    exact mul_le_mul ((hM p.1 p.2 hp.2.1 hp.2.2).trans (le_max_left _ _)) (hC p.1 p.2 hpS.1 hpS.2) (abs_nonneg _) hM0_nn
  have hInt_G2 : Integrable (fun p : ℝ × ℝ => Function.uncurry φ (fwdt p) * L12t p) (volume.restrict S) := by
    refine Integrable.of_bound hG2_meas.aestronglyMeasurable (M0 * C) ?_
    filter_upwards [ae_restrict_mem hS_meas] with p hp
    have hpS := hp.1.1
    have hfpB : TD.fwd p ∈ Band := (hBand_fwd p hpS).mpr ⟨hpS, hp.2.1, hp.2.2⟩
    rw [Real.norm_eq_abs, abs_mul, hL12t_eq p hpS, hfwdt_eq p hpS]
    exact mul_le_mul ((hM _ _ hfpB.2.1 hfpB.2.2).trans (le_max_left _ _)) (hC p.1 p.2 hpS.1 hpS.2) (abs_nonneg _) hM0_nn
  have hInt_M0 : Integrable (fun p : ℝ × ℝ => M0 * L12t p) (volume.restrict S) := by
    refine Integrable.of_bound (measurable_const.mul hL12t_meas).aestronglyMeasurable (M0 * C) ?_
    filter_upwards [ae_restrict_mem hS_meas] with p hp
    have hpS := hp.1.1
    rw [Real.norm_eq_abs, abs_mul, abs_of_nonneg hM0_nn, hL12t_eq p hpS]
    exact mul_le_mul_of_nonneg_left (hC p.1 p.2 hpS.1 hpS.2) hM0_nn
  have hBoch1 : ∫ p in S, (Function.uncurry φ (fwdt p) + M0) * L12t p ∂volume =
      (∫⁻ p in S, ENNReal.ofReal ((φ p.2 (TD.x2 p.1 p.2) + M0) * L12 p.1 p.2) ∂volume).toReal := by
    rw [integral_eq_lintegral_of_nonneg_ae]
    · congr 1; refine setLIntegral_congr_fun hS_meas fun p hp => ?_
      rw [hL12t_eq p hp.1.1, hfwdt_eq p hp.1.1]; rfl
    · filter_upwards [ae_restrict_mem hS_meas] with p hp
      have hpS := hp.1.1
      have hfpB : TD.fwd p ∈ Band := (hBand_fwd p hpS).mpr ⟨hpS, hp.2.1, hp.2.2⟩
      rw [hL12t_eq p hpS, hfwdt_eq p hpS]
      exact mul_nonneg (hφ_ge _ hfpB) (hL12_nonneg p.1 p.2 hpS.1 hpS.2)
    · exact ((hφ_meas.comp hfwdt_meas).add measurable_const).mul hL12t_meas |>.aestronglyMeasurable
  have hBoch2 : ∫ p in S, (Function.uncurry φ p + M0) * L12t p ∂volume =
      (∫⁻ p in S, ENNReal.ofReal ((φ p.1 p.2 + M0) * L12 p.1 p.2) ∂volume).toReal := by
    rw [integral_eq_lintegral_of_nonneg_ae]
    · congr 1; refine setLIntegral_congr_fun hS_meas fun p hp => ?_
      rw [hL12t_eq p hp.1.1]; rfl
    · filter_upwards [ae_restrict_mem hS_meas] with p hp
      have hpS := hp.1.1
      rw [hL12t_eq p hpS]
      exact mul_nonneg (hφ_ge p ⟨hpS, hp.2.1, hp.2.2⟩) (hL12_nonneg p.1 p.2 hpS.1 hpS.2)
    · exact (hφ_meas.add measurable_const).mul hL12t_meas |>.aestronglyMeasurable
  have hBoch_eq : ∫ p in S, Function.uncurry φ p * L12t p ∂volume =
      ∫ p in S, Function.uncurry φ (fwdt p) * L12t p ∂volume := by
    have hadd : ∫ p in S, (Function.uncurry φ (fwdt p) + M0) * L12t p ∂volume =
        ∫ p in S, (Function.uncurry φ p + M0) * L12t p ∂volume := by
      rw [hBoch1, hBoch2, hlin_S]
    have hL : ∫ p in S, (Function.uncurry φ (fwdt p) + M0) * L12t p ∂volume =
        (∫ p in S, Function.uncurry φ (fwdt p) * L12t p ∂volume) +
        (∫ p in S, M0 * L12t p ∂volume) := by
      simp_rw [add_mul]; exact integral_add hInt_G2 hInt_M0
    have hR : ∫ p in S, (Function.uncurry φ p + M0) * L12t p ∂volume =
        (∫ p in S, Function.uncurry φ p * L12t p ∂volume) +
        (∫ p in S, M0 * L12t p ∂volume) := by
      simp_rw [add_mul]; exact integral_add hInt_G1 hInt_M0
    linarith
  have hIt1 := integral_fdom_band_eq_iterated F (hF_cont_x a ha_mem) (hF_cont_x b hb_mem)
    (hF_strip a ha_mem) (hF_strip b hb_mem) hFab hG1_meas ⟨M0 * C, fun p hp h1 h2 => by
      have hpS := hp.1; rw [abs_mul, hL12t_eq p hpS]
      exact mul_le_mul ((hM p.1 p.2 h1 h2).trans (le_max_left _ _)) (hC p.1 p.2 hpS.1 hpS.2) (abs_nonneg _) hM0_nn⟩
  have hIt2 := integral_fdom_band_eq_iterated F (hF_cont_x a ha_mem) (hF_cont_x b hb_mem)
    (hF_strip a ha_mem) (hF_strip b hb_mem) hFab hG2_meas ⟨M0 * C, fun p hp h1 h2 => by
      have hpS := hp.1; have hfpB := (hBand_fwd p hpS).mpr ⟨hpS, h1, h2⟩
      rw [abs_mul, hL12t_eq p hpS, hfwdt_eq p hpS]
      exact mul_le_mul ((hM _ _ hfpB.2.1 hfpB.2.2).trans (le_max_left _ _)) (hC p.1 p.2 hpS.1 hpS.2) (abs_nonneg _) hM0_nn⟩
  have hIt_eq : ∫ s in (0:ℝ)..1, ∫ t in (F a s)..(F b s), Function.uncurry φ (s, t) * L12t (s, t) =
      ∫ s in (0:ℝ)..1, ∫ t in (F a s)..(F b s), Function.uncurry φ (fwdt (s, t)) * L12t (s, t) := by
    rw [← hIt1, ← hIt2, hBoch_eq]
  have hL_congr : ∫ s in (0:ℝ)..1, ∫ t in (F a s)..(F b s), Function.uncurry φ (s, t) * L12t (s, t) =
      ∫ s in (0:ℝ)..1, ∫ t in (F a s)..(F b s), φ s t * L12 s t := by
    refine intervalIntegral.integral_congr fun s _ => intervalIntegral.integral_congr fun t ht => ?_
    rw [uIcc_of_le (hFab s)] at ht
    have hst : (s, t) ∈ StripSet := ⟨lt_of_lt_of_le (hF_strip a ha_mem s).1 ht.1,
      lt_of_le_of_lt ht.2 (hF_strip b hb_mem s).2⟩
    rw [hL12t_eq (s, t) hst]; rfl
  have hR_congr : ∫ s in (0:ℝ)..1, ∫ t in (F a s)..(F b s), Function.uncurry φ (fwdt (s, t)) * L12t (s, t) =
      ∫ s in (0:ℝ)..1, ∫ t in (F a s)..(F b s), φ t (TD.x2 s t) * L12 s t := by
    refine intervalIntegral.integral_congr fun s _ => intervalIntegral.integral_congr fun t ht => ?_
    rw [uIcc_of_le (hFab s)] at ht
    have hst : (s, t) ∈ StripSet := ⟨lt_of_lt_of_le (hF_strip a ha_mem s).1 ht.1,
      lt_of_le_of_lt ht.2 (hF_strip b hb_mem s).2⟩
    rw [hfwdt_eq (s, t) hst, hL12t_eq (s, t) hst]; rfl
  rw [← hL_congr, ← hR_congr, hIt_eq]

/-! ### Part 7: Ray Parametrization and Final Positive-Definite Quadratic Form `Q` -/

theorem exists_ray_param {K₁ : Set Plane} (hCompact : IsCompact K₁) (hConvex : Convex ℝ K₁)
    (hOrigin : (0 : Plane) ∈ interior K₁) (γ_bar : BoundaryParametrization K₁) :
    ∃ σ : Plane → ℝ, ∀ v : Plane, v ≠ 0 →
      0 < gauge K₁ v ∧ v = gauge K₁ v • boundaryLift γ_bar (σ v) := by
  obtain ⟨_, R_out, _, hR_out, _, _, _, _, _, hmem_fr, hnorm_bd, _⟩ :=
    gauge_body_props hCompact hConvex hOrigin
  have hex : ∀ v : Plane, v ≠ 0 → ∃ u : ℝ, 0 < gauge K₁ v ∧ v = gauge K₁ v • boundaryLift γ_bar u := by
    intro v hv
    have hg_pos : 0 < gauge K₁ v :=
      lt_of_lt_of_le (div_pos (norm_pos_iff.mpr hv) hR_out) (hnorm_bd v).1
    have hu_fr : (gauge K₁ v)⁻¹ • v ∈ frontier K₁ := by
      rw [hmem_fr, gauge_smul_of_nonneg (inv_nonneg.mpr hg_pos.le), smul_eq_mul, inv_mul_cancel₀ hg_pos.ne']
    obtain ⟨u, hu⟩ := QuotientAddGroup.mk_surjective (γ_bar.symm ⟨(gauge K₁ v)⁻¹ • v, hu_fr⟩)
    refine ⟨u, hg_pos, ?_⟩
    have hpt : boundaryLift γ_bar u = (gauge K₁ v)⁻¹ • v := by
      dsimp only [boundaryLift, boundaryPoint]
      rw [hu, γ_bar.apply_symm_apply]
    rw [hpt, smul_smul, mul_inv_cancel₀ hg_pos.ne', one_smul]
  refine ⟨fun v => if hv : v ≠ 0 then (hex v hv).choose else 0, fun v hv => ?_⟩
  dsimp only
  rw [dite_eq_left_of_eq_true (eq_true hv)]; exact (hex v hv).choose_spec

theorem exists_posDef_of_const_norm
    {K K₁ : Set Plane} {A₀ : Matrix (Fin 2) (Fin 2) ℝ} (hA₀_det : A₀.det = 1)
    (hgauge_eq : ∀ v : Plane, gauge K₁ (applyMat A₀ v) = gauge K v)
    (hK₁_comp : IsCompact K₁) (hK₁_conv : Convex ℝ K₁) (hK₁_orig : (0 : Plane) ∈ interior K₁)
    (γ_bar : BoundaryParametrization K₁)
    {R : ℝ} (hR_pos : 0 < R) (hR_eq : ∀ s : ℝ, ‖boundaryLift γ_bar s‖ = R) :
    ∃ Q : Matrix (Fin 2) (Fin 2) ℝ, Q.PosDef ∧
      ∀ v : Plane, gauge K v = Real.sqrt (dotProduct v.ofLp (Q *ᵥ v.ofLp)) := by
  obtain ⟨σ, hσ⟩ := exists_ray_param hK₁_comp hK₁_conv hK₁_orig γ_bar
  have hgauge_norm : ∀ w : Plane, gauge K₁ w = ‖w‖ / R := fun w => by
    by_cases hw : w = 0
    · rw [hw, gauge_zero, norm_zero, zero_div]
    · obtain ⟨hg_pos, hweq⟩ := hσ w hw
      have hnorm : ‖w‖ = gauge K₁ w * R := by
        conv_lhs => rw [hweq]
        rw [norm_smul, Real.norm_of_nonneg hg_pos.le, hR_eq]
      field_simp [hR_pos.ne']; linarith
  let Q : Matrix (Fin 2) (Fin 2) ℝ := (1 / R ^ 2) • (A₀ᵀ * A₀)
  have hQ_quad : ∀ v : Plane, dotProduct v.ofLp (Q *ᵥ v.ofLp) = (‖applyMat A₀ v‖ / R) ^ 2 := fun v => by
    have h1 : Q *ᵥ v.ofLp = (1 / R ^ 2) • (A₀ᵀ *ᵥ (A₀ *ᵥ v.ofLp)) := by
      dsimp only [Q]; rw [Matrix.smul_mulVec, Matrix.mulVec_mulVec]
    rw [h1, dotProduct_smul, smul_eq_mul, Matrix.dotProduct_mulVec, Matrix.vecMul_transpose,
      ← applyMat_ofLp]
    have hnorm : dotProduct (applyMat A₀ v).ofLp (applyMat A₀ v).ofLp = ‖applyMat A₀ v‖ ^ 2 := by
      rw [norm_sq_plane, dotProduct, Fin.sum_univ_two]; ring
    rw [hnorm]; field_simp [hR_pos.ne']
  have hQ_herm : Q.IsHermitian := by
    rw [Matrix.IsHermitian]
    dsimp only [Q]
    ext i j
    simp [Matrix.conjTranspose, Matrix.mul_apply, Matrix.transpose_apply, Fin.sum_univ_two]
  have hQ_posDef : Q.PosDef := by
    rw [Matrix.posDef_iff_dotProduct_mulVec]
    refine ⟨hQ_herm, fun x hx => ?_⟩
    let v : Plane := (WithLp.equiv 2 (Fin 2 → ℝ)).symm x
    have hv_ofLp : v.ofLp = x := rfl
    have hv_ne : v ≠ 0 := fun h0 => hx (by rw [← hv_ofLp, h0]; rfl)
    have hAv_ne : applyMat A₀ v ≠ 0 := by
      have hdet_ne : A₀.det ≠ 0 := by rw [hA₀_det]; norm_num
      let eA := applyMatCLE A₀ hdet_ne
      intro h0
      have heq : eA v = eA 0 := by
        rw [applyMatCLE_apply, applyMatCLE_apply, h0]
        exact (applyMatCLM A₀).map_zero.symm
      have := congrArg eA.symm heq
      rw [eA.symm_apply_apply, eA.symm_apply_apply] at this
      exact hv_ne this
    change 0 < dotProduct x (Q *ᵥ x)
    rw [← hv_ofLp, hQ_quad v]
    exact sq_pos_of_pos (div_pos (norm_pos_iff.mpr hAv_ne) hR_pos)
  refine ⟨Q, hQ_posDef, fun v => ?_⟩
  rw [← hgauge_eq v, hgauge_norm (applyMat A₀ v), hQ_quad v,
    Real.sqrt_sq (div_nonneg (norm_nonneg _) hR_pos.le)]

end GeneratingFunction

end PC001597.ConvexGeom

end ConvexGeomSection

end PC001597Helpers

open PC001597 in
theorem selfMinkowskiRigidity
    (K : Set Plane) (hCompact : IsCompact K) (hConvex : StrictConvex ℝ K)
    (hOrigin : (0 : Plane) ∈ interior K)
    (γ : BoundaryParametrization K) (hRegular : IsRegularC2 γ)
    (T : Phase ≃ₜ Phase) (hBilliard : IsBilliardMap γ T)
    (hFoliated : HasInvariantFoliation T) :
    ∃ Q : Matrix (Fin 2) (Fin 2) ℝ, Q.PosDef ∧
      ∀ v : Plane, gauge K v = Real.sqrt (dotProduct v.ofLp (Q *ᵥ v.ofLp)) := by
  -- Step 1: Orientation normalization, Petty SL(2, ℝ) minimal-perimeter position, and constant-speed reparametrization.
  obtain ⟨A₀, K₁, γ_bar, T_bar, L, hA₀_det, _, hgauge_eq,
    hK₁_comp, hK₁_strict, hK₁_orig, _, hBill_bar, hFol_bar, hL_pos,
    hPer, hC2, hSpeed, hW0, hK0, hStrict, hPetty⟩ :=
    ConvexGeom.petty_arclength_reduction hCompact hConvex hOrigin γ hRegular T hBilliard hFoliated
  set g := boundaryLift γ_bar
  -- Step 2: Smooth chord-direction lift `D : GeoIneq.ChordData g L` bridged into `ConvexGeom.ChordBridge g L`.
  obtain ⟨D⟩ := GeoIneq.exists_chordData hL_pos hPer hC2 hSpeed hW0 hK0 hStrict
  let CB : ConvexGeom.ChordBridge g L :=
    { u_lift := D.u_lift
      N_chord := D.N_chord
      σ_plus := D.σ_plus
      σ_minus := D.σ_minus
      hN_pos_eq := fun s t h1 h2 =>
        D.chord_eq_N_smul_g_u_lift hL_pos hW0 (GeoIneq.omega0_deriv_chord_pos hW0 hStrict h1 h2)
      hu_shift := D.u_lift_shift hPer
      hu_fderiv := fun p hp => D.hasFDerivAt_u_lift hL_pos hC2 hW0 hStrict hp
      hu_lim_right_bot := D.tendsto_u_lift_right_bot hL_pos hC2 hSpeed hW0 hStrict
      hu_lim_right_top := D.tendsto_u_lift_right_top hL_pos hPer hC2 hSpeed hW0 hStrict
      hu_lim_left_top := D.tendsto_u_lift_left_top hL_pos hC2 hSpeed hW0 hStrict
      hu_lim_left_bot := D.tendsto_u_lift_left_bot hL_pos hPer hC2 hSpeed hW0 hStrict
      hCbd := (GeoIneq.strip_chord_signs_and_bounds hL_pos hPer hC2 hSpeed hW0 hStrict).2.2 }
  -- Step 3: Generating function calculus, monotone twist lift `TD`, and symplectic invariant measure `μ`.
  obtain ⟨hL1_cont, hL2_cont, hL11_cont, hL22_cont, hL12_cont,
    hL1_per, hL2_per, hL11_per, hL22_per, hL12_per, hL12_nonneg, _⟩ :=
    ConvexGeom.cb_cont_and_per CB hPer hC2 hW0 hK0 hStrict
  have hBound := ConvexGeom.cb_uniform_bounds CB hL_pos hPer hC2 hSpeed hW0 hK0
  obtain ⟨TD, hEL_td⟩ := ConvexGeom.build_twist_data hK₁_comp hK₁_strict hK₁_orig hBill_bar hPer hC2 hW0 hK0 hStrict CB
  obtain ⟨μ, hμ_fin, hμ_mp, hμ_pos, hFdom_fwd⟩ :=
    ConvexGeom.symplectic_measure_and_fdom_fwd hL_pos hPer hC2 hSpeed hW0 hK0 hStrict CB TD hEL_td
  haveI : MeasureTheory.IsFiniteMeasure μ := hμ_fin
  -- Step 4: Birkhoff graph theorem for the invariant foliation.
  let TL : Birkhoff.TwistLift T_bar :=
    { x2 := TD.x2, x0 := TD.x0, hx2_strip := TD.hx2_strip, hx0_strip := TD.hx0_strip,
      hx2_cont := TD.hx2_cont, hx0_cont := TD.hx0_cont, hx2_per := TD.hx2_per, hx0_per := TD.hx0_per,
      hx2_lift := TD.hx2_lift, hx0_lift := TD.hx0_lift, hx0_x2 := TD.hx0_x2, hx2_x0 := TD.hx2_x0,
      hx2_anti := TD.hx2_anti, hx0_anti := TD.hx0_anti,
      hx2_lim_top := TD.hx2_lim_top, hx2_lim_bot := TD.hx2_lim_bot,
      hx0_lim_bot := TD.hx0_lim_bot, hx0_lim_top := TD.hx0_lim_top }
  obtain ⟨F, hF_cont_x, hF_mono_x, hF_per, hF_strip, hF_zero, hF_x2, hF_x0, hF_mono_α, hF_bij, hF_cont⟩ :=
    Birkhoff.birkhoff_foliation_graphs TL μ hμ_mp hμ_pos hFol_bar
  -- Step 5: Bialy–Hopf integral nonpositivity along the foliation.
  have hL12_bdd : ∃ C > 0, ∀ s t, s < t → t < s + 1 → |ConvexGeom.L12_cb g CB.u_lift CB.N_chord s t| ≤ C := by
    obtain ⟨C, hC_pos, hC⟩ := hBound
    exact ⟨C, hC_pos, fun s t h1 h2 => (hC s t h1 h2).2.2⟩
  have hBialy_cb : ∫ s in (0:ℝ)..1, ∫ t in s..(s + 1),
      (ConvexGeom.L11_cb g CB.u_lift CB.N_chord s t +
       ConvexGeom.L22_cb g CB.u_lift CB.N_chord s t +
       2 * ConvexGeom.L12_cb g CB.u_lift CB.N_chord s t) *
       ConvexGeom.L12_cb g CB.u_lift CB.N_chord s t ≤ 0 :=
    BialyHopf.bialy_hopf_integral_nonpos
      (ConvexGeom.L1_cb g CB.u_lift) (ConvexGeom.L2_cb g CB.u_lift)
      (ConvexGeom.L11_cb g CB.u_lift CB.N_chord) (ConvexGeom.L22_cb g CB.u_lift CB.N_chord)
      (ConvexGeom.L12_cb g CB.u_lift CB.N_chord) TD.x2 TD.x0 F
      hL1_cont hL2_cont hL11_cont hL22_cont hL12_cont
      hL1_per hL2_per hL11_per hL22_per hL12_per
      (fun s t h1 h2 => (ConvexGeom.cb_second_derivs CB hC2 hW0 h1 h2).1)
      (fun s t h1 h2 => (ConvexGeom.cb_second_derivs CB hC2 hW0 h1 h2).2.1)
      (fun s t h1 h2 => (ConvexGeom.cb_second_derivs CB hC2 hW0 h1 h2).2.2.1)
      (fun s t h1 h2 => (ConvexGeom.cb_second_derivs CB hC2 hW0 h1 h2).2.2.2)
      hL12_nonneg hBound
      hF_cont_x hF_mono_x hF_per hF_strip hF_zero hF_x2 hF_x0 hF_mono_α hF_bij hF_cont
      (fun α hα x => by
        have hst := hF_strip α hα x
        have h := hEL_td x (F α x) hst.1 hst.2
        have hx2_eq : TD.x2 x (F α x) = F α (F α x) := hF_x2 α hα x
        rwa [hx2_eq] at h)
      (fun a b ha hab hb φ hφ_meas hφ_per hφ_bdd =>
        ConvexGeom.shift_invariance_of_foliation TD (ConvexGeom.L12_cb g CB.u_lift CB.N_chord) F
          hL12_cont hL12_nonneg hL12_bdd hF_cont_x hF_per hF_strip hF_x2 hF_mono_α hF_bij hFdom_fwd
          a b ha hab hb φ hφ_meas hφ_per hφ_bdd)
  -- Step 6: Geometric rigidity (Petty + Blaschke–Santaló + Fourier/Cauchy–Schwarz) ⇒ `g` is a centered circle.
  obtain ⟨σ, hNσ⟩ := ConvexGeom.exists_ray_param hK₁_comp hK₁_strict.convex hK₁_orig γ_bar
  have hBialy_geo : ∫ s in (0:ℝ)..1, ∫ t in s..(s + 1),
      (GeoIneq.L11 g (gauge K₁) σ s t + GeoIneq.L22 g (gauge K₁) σ s t +
        2 * GeoIneq.L12 g (gauge K₁) σ s t) * GeoIneq.L12 g (gauge K₁) σ s t ≤ 0 := by
    have heq : ∫ s in (0:ℝ)..1, ∫ t in s..(s + 1),
        (GeoIneq.L11 g (gauge K₁) σ s t + GeoIneq.L22 g (gauge K₁) σ s t +
          2 * GeoIneq.L12 g (gauge K₁) σ s t) * GeoIneq.L12 g (gauge K₁) σ s t =
      ∫ s in (0:ℝ)..1, ∫ t in s..(s + 1),
        (ConvexGeom.L11_cb g CB.u_lift CB.N_chord s t +
         ConvexGeom.L22_cb g CB.u_lift CB.N_chord s t +
         2 * ConvexGeom.L12_cb g CB.u_lift CB.N_chord s t) *
         ConvexGeom.L12_cb g CB.u_lift CB.N_chord s t := by
      refine intervalIntegral.integral_congr fun s _ => ?_
      rw [intervalIntegral.integral_of_le (by linarith : s ≤ s + 1),
          intervalIntegral.integral_of_le (by linarith : s ≤ s + 1),
          MeasureTheory.integral_Ioc_eq_integral_Ioo,
          MeasureTheory.integral_Ioc_eq_integral_Ioo]
      refine MeasureTheory.setIntegral_congr_fun measurableSet_Ioo fun t ht => ?_
      have hpos := GeoIneq.omega0_deriv_chord_pos hW0 hStrict ht.1 ht.2
      obtain ⟨_, _, hg_eq, _, hp_eq, hc_eq, hN_eq⟩ := D.u_lift_compat hL_pos hPer hW0 hNσ hpos
      dsimp only [GeoIneq.L11, GeoIneq.L22, GeoIneq.L12, ConvexGeom.L11_cb, ConvexGeom.L22_cb, ConvexGeom.L12_cb, CB]
      rw [hg_eq, hp_eq, hc_eq, hN_eq]
      rfl
    rw [heq]; exact hBialy_cb
  obtain ⟨R, hR_pos, hR_eq⟩ :=
    GeoIneq.geo_rigidity_of_bialy_nonpos hL_pos hPer hC2 hSpeed hW0 hK0 hStrict hPetty hNσ hBialy_geo
  -- Step 7: Pull back the Euclidean disk norm through `A₀ ∈ SL(2, ℝ)` to get `Q.PosDef`.
  exact ConvexGeom.exists_posDef_of_const_norm hA₀_det hgauge_eq hK₁_comp hK₁_strict.convex hK₁_orig γ_bar hR_pos hR_eq
