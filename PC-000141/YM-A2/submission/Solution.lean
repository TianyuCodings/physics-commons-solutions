import Mathlib

/-!
# YM-A2 · Wilson observables and tree gauge

Physics Commons, Yang–Mills roadmap, node YM-A2
(https://openrsi.foundation/openrsi-physics/#yang-mills).

Informal statement (roadmap). Prove that the Wilson loop `W_ρ(γ) = (dim ρ)⁻¹ tr_ρ(U_{e₁} ⋯ U_{e_k})`
of a closed path is gauge invariant. On a connected finite graph with a rooted spanning tree, show
that all tree edges can be gauged to `1`, uniquely once the root gauge is fixed, and that under
product Haar measure the remaining edge variables again have product Haar law.

Formal model used here.
* A finite graph: finite vertex type `V`, finite oriented-edge type `E`, endpoints `src tgt`.
  Paths are lists of steps `(e, true)` / `(e, false)` (along / against `e`).
* A rooted spanning tree is a finite set of edges `T` that joins every vertex to the root `r` and
  has `|V| - 1` edges (`IsSpanningTree`); the graph is then connected.
* `G` is a second-countable compact topological group (every compact Lie group is one) with
  Borel σ-algebra and Haar probability measure `μ` (left and right invariant); `ρ` is a continuous unitary representation of dimension `n`.

Targets: `wilsonLoop_gauge_invariant`, `tree_gauge_existsUnique`, `tree_gauge_haar`.
-/

open MeasureTheory

namespace YMA2


variable {V E G : Type*}

/-- Start vertex of a step. -/
def stepStart (src tgt : E → V) (s : E × Bool) : V := if s.2 then src s.1 else tgt s.1

/-- End vertex of a step. -/
def stepEnd (src tgt : E → V) (s : E × Bool) : V := if s.2 then tgt s.1 else src s.1

/-- `IsPath src tgt l a b`: the step list `l` is an edge path from `a` to `b`. -/
def IsPath (src tgt : E → V) : List (E × Bool) → V → V → Prop
  | [], a, b => a = b
  | s :: l, a, b => stepStart src tgt s = a ∧ IsPath src tgt l (stepEnd src tgt s) b

/-- A closed path (loop). -/
def IsLoop (src tgt : E → V) (l : List (E × Bool)) : Prop := ∃ a, IsPath src tgt l a a

variable [Group G]

/-- Parallel transport along a path: the ordered product of `U e` (along) or `(U e)⁻¹` (against),
first step on the left. -/
def holonomy (U : E → G) : List (E × Bool) → G
  | [] => 1
  | s :: l => (if s.2 then U s.1 else (U s.1)⁻¹) * holonomy U l

/-- The gauge transformation `U_{xy} ↦ h_x U_{xy} h_y⁻¹` by `h : V → G`. -/
def gauge (src tgt : E → V) (h : V → G) (U : E → G) : E → G :=
  fun e => h (src e) * U e * (h (tgt e))⁻¹


variable {n : ℕ}

/-- The Wilson loop `W_ρ(γ) = (dim ρ)⁻¹ tr_ρ(U_{e₁} ⋯ U_{e_k})` of the path `γ`. -/
noncomputable def wilsonLoop (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ) (γ : List (E × Bool))
    (U : E → G) : ℂ :=
  (n : ℂ)⁻¹ * Matrix.trace ((ρ (holonomy U γ) : Matrix (Fin n) (Fin n) ℂ))

private lemma holonomy_gauge (src tgt : E → V) (h : V → G) (U : E → G)
    (l : List (E × Bool)) (a b : V) (hl : IsPath src tgt l a b) :
    holonomy (gauge src tgt h U) l = h a * holonomy U l * (h b)⁻¹ := by
  induction l generalizing a with
  | nil =>
    simp only [IsPath] at hl
    subst hl
    simp [holonomy]
  | cons s l ih =>
    rcases hl with ⟨hs, hl'⟩
    have ih' := ih (stepEnd src tgt s) hl'
    rcases s with ⟨e, dir⟩
    cases dir
    · simp only [stepStart, stepEnd, Bool.false_eq_true, ↓reduceIte] at hs ih'
      subst hs
      simp only [holonomy, Bool.false_eq_true, ↓reduceIte, gauge, ih']
      group
    · simp only [stepStart, stepEnd, ↓reduceIte] at hs ih'
      subst hs
      simp only [holonomy, ↓reduceIte, gauge, ih']
      group

/-- **YM-A2, part 1.** The Wilson loop of a closed path is gauge invariant. -/
theorem wilsonLoop_gauge_invariant (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ) (src tgt : E → V)
    (γ : List (E × Bool)) (hγ : IsLoop src tgt γ) (h : V → G) (U : E → G) :
    wilsonLoop ρ γ (gauge src tgt h U) = wilsonLoop ρ γ U := by
  rcases hγ with ⟨a, hγa⟩
  simp only [wilsonLoop, holonomy_gauge src tgt h U γ a a hγa]
  congr 1
  simp only [map_mul, Submonoid.coe_mul]
  rw [Matrix.trace_mul_cycle]
  rw [← Submonoid.coe_mul, ← map_mul, inv_mul_cancel, map_one, Submonoid.coe_one, one_mul]

/-- `T` is a spanning tree rooted at `r`: every vertex is joined to `r` by a path using only edges
of `T`, and `T` has `|V| - 1` edges. -/
def IsSpanningTree [Fintype V] (src tgt : E → V) (T : Finset E) (r : V) : Prop :=
  (∀ v, ∃ l : List (E × Bool), IsPath src tgt l r v ∧ ∀ s ∈ l, s.1 ∈ T) ∧
    T.card + 1 = Fintype.card V

section TreeGaugeHelpers

private lemma isPath_append {V E : Type*} (src tgt : E → V) {l₁ l₂ : List (E × Bool)} {a b c : V}
    (h₁ : IsPath src tgt l₁ a b) (h₂ : IsPath src tgt l₂ b c) :
    IsPath src tgt (l₁ ++ l₂) a c := by
  induction l₁ generalizing a with
  | nil =>
    simp only [IsPath] at h₁
    subst h₁
    exact h₂
  | cons s l ih =>
    rcases h₁ with ⟨hs, hl⟩
    exact ⟨hs, ih hl⟩

private def revPath {E : Type*} : List (E × Bool) → List (E × Bool)
  | [] => []
  | s :: l => revPath l ++ [(s.1, !s.2)]

private lemma isPath_revPath {V E : Type*} (src tgt : E → V) {l : List (E × Bool)} {a b : V}
    (h : IsPath src tgt l a b) : IsPath src tgt (revPath l) b a := by
  induction l generalizing a with
  | nil =>
    simp only [IsPath] at h
    subst h
    rfl
  | cons s l ih =>
    rcases h with ⟨hs, hl⟩
    have hstep : IsPath src tgt [(s.1, !s.2)] (stepEnd src tgt s) a := by
      rcases s with ⟨e, dir⟩
      cases dir <;> simp only [stepStart, stepEnd, ↓reduceIte, Bool.false_eq_true] at hs ⊢
      · exact ⟨rfl, hs⟩
      · exact ⟨rfl, hs⟩
    exact isPath_append src tgt (ih hl) hstep

private lemma mem_revPath_fst {E : Type*} {l : List (E × Bool)} {F : Finset E}
    (h : ∀ s ∈ l, s.1 ∈ F) : ∀ s ∈ revPath l, s.1 ∈ F := by
  induction l with
  | nil =>
    intro s hs
    simp [revPath] at hs
  | cons t l ih =>
    intro s hs
    simp only [revPath, List.mem_append, List.mem_singleton] at hs
    rcases hs with hs | rfl
    · exact ih (fun x hx => h x (List.mem_cons_of_mem t hx)) s hs
    · exact h t (List.mem_cons_self ..)

private def Reach {V E : Type*} (src tgt : E → V) (F : Finset E) (a b : V) : Prop :=
  ∃ l : List (E × Bool), IsPath src tgt l a b ∧ ∀ s ∈ l, s.1 ∈ F

private lemma Reach.refl {V E : Type*} (src tgt : E → V) (F : Finset E) (a : V) :
    Reach src tgt F a a :=
  ⟨[], rfl, by simp⟩

private lemma Reach.symm {V E : Type*} {src tgt : E → V} {F : Finset E} {a b : V}
    (h : Reach src tgt F a b) : Reach src tgt F b a := by
  rcases h with ⟨l, hl, hmem⟩
  exact ⟨revPath l, isPath_revPath src tgt hl, mem_revPath_fst hmem⟩

private lemma Reach.trans {V E : Type*} {src tgt : E → V} {F : Finset E} {a b c : V}
    (h₁ : Reach src tgt F a b) (h₂ : Reach src tgt F b c) : Reach src tgt F a c := by
  rcases h₁ with ⟨l₁, hl₁, hm₁⟩
  rcases h₂ with ⟨l₂, hl₂, hm₂⟩
  refine ⟨l₁ ++ l₂, isPath_append src tgt hl₁ hl₂, ?_⟩
  intro s hs
  rcases List.mem_append.mp hs with h | h
  · exact hm₁ s h
  · exact hm₂ s h

private lemma Reach.edge {V E : Type*} (src tgt : E → V) {F : Finset E} {e : E} (he : e ∈ F) :
    Reach src tgt F (src e) (tgt e) :=
  ⟨[(e, true)], ⟨by simp [stepStart], by simp [stepEnd, IsPath]⟩, by simpa⟩

private lemma Reach.mono {V E : Type*} {src tgt : E → V} {F₁ F₂ : Finset E} (hsub : F₁ ⊆ F₂)
    {a b : V} (h : Reach src tgt F₁ a b) : Reach src tgt F₂ a b := by
  rcases h with ⟨l, hl, hmem⟩
  exact ⟨l, hl, fun s hs => hsub (hmem s hs)⟩

private lemma reach_empty_iff {V E : Type*} (src tgt : E → V) (a b : V) :
    Reach src tgt (∅ : Finset E) a b ↔ a = b := by
  constructor
  · rintro ⟨l, hl, hmem⟩
    cases l with
    | nil => exact hl
    | cons s l =>
      exfalso
      exact Finset.notMem_empty s.1 (hmem s (List.mem_cons_self ..))
  · rintro rfl
    exact Reach.refl src tgt ∅ a

private lemma reach_insert_iff {V E : Type*} [DecidableEq E] (src tgt : E → V)
    (F : Finset E) (e : E) (u v : V) :
    Reach src tgt (insert e F) u v ↔
      Reach src tgt F u v ∨
        ((Reach src tgt F u (src e) ∨ Reach src tgt F u (tgt e)) ∧
          (Reach src tgt F v (src e) ∨ Reach src tgt F v (tgt e))) := by
  constructor
  · rintro ⟨l, hl, hmem⟩
    induction l generalizing u with
    | nil =>
      simp only [IsPath] at hl
      subst hl
      exact Or.inl (Reach.refl src tgt F u)
    | cons s l ih =>
      rcases hl with ⟨hs, hl'⟩
      have hih := ih (stepEnd src tgt s) hl' (fun x hx => hmem x (List.mem_cons_of_mem s hx))
      have hs_mem : s.1 = e ∨ s.1 ∈ F :=
        Finset.mem_insert.mp (hmem s (List.mem_cons_self ..))
      rcases hs_mem with hse | hsF
      · have hu : u = src e ∨ u = tgt e := by
          rcases s with ⟨e', dir⟩
          dsimp at hse
          subst hse
          cases dir
          · simp only [stepStart, Bool.false_eq_true, ↓reduceIte] at hs
            exact Or.inr hs.symm
          · simp only [stepStart, ↓reduceIte] at hs
            exact Or.inl hs.symm
        have hw : stepEnd src tgt s = src e ∨ stepEnd src tgt s = tgt e := by
          rcases s with ⟨e', dir⟩
          dsimp at hse
          subst hse
          cases dir <;> simp [stepEnd]
        have hu_reach : Reach src tgt F u (src e) ∨ Reach src tgt F u (tgt e) := by
          rcases hu with rfl | rfl
          · exact Or.inl (Reach.refl src tgt F _)
          · exact Or.inr (Reach.refl src tgt F _)
        rcases hih with hwf | ⟨_, hv_reach⟩
        · refine Or.inr ⟨hu_reach, ?_⟩
          rcases hw with hw | hw
          · rw [hw] at hwf
            exact Or.inl hwf.symm
          · rw [hw] at hwf
            exact Or.inr hwf.symm
        · exact Or.inr ⟨hu_reach, hv_reach⟩
      · have huw : Reach src tgt F u (stepEnd src tgt s) :=
          ⟨[s], ⟨hs, rfl⟩, by simpa using hsF⟩
        rcases hih with hwf | ⟨hw_reach, hv_reach⟩
        · exact Or.inl (huw.trans hwf)
        · refine Or.inr ⟨?_, hv_reach⟩
          rcases hw_reach with h1 | h2
          · exact Or.inl (huw.trans h1)
          · exact Or.inr (huw.trans h2)
  · rintro (h | ⟨hu, hv⟩)
    · exact Reach.mono (Finset.subset_insert e F) h
    · have he : Reach src tgt (insert e F) (src e) (tgt e) :=
        Reach.edge src tgt (Finset.mem_insert_self e F)
      have hu' : Reach src tgt (insert e F) u (src e) := by
        rcases hu with h1 | h2
        · exact Reach.mono (Finset.subset_insert e F) h1
        · exact (Reach.mono (Finset.subset_insert e F) h2).trans he.symm
      have hv' : Reach src tgt (insert e F) v (src e) := by
        rcases hv with h1 | h2
        · exact Reach.mono (Finset.subset_insert e F) h1
        · exact (Reach.mono (Finset.subset_insert e F) h2).trans he.symm
      exact hu'.trans hv'.symm

private def reachSetoid {V E : Type*} (src tgt : E → V) (F : Finset E) : Setoid V where
  r := Reach src tgt F
  iseqv := ⟨Reach.refl src tgt F, fun h => h.symm, fun h₁ h₂ => h₁.trans h₂⟩

private noncomputable def numComp {V E : Type*} (src tgt : E → V) (F : Finset E) : ℕ :=
  Nat.card (Quotient (reachSetoid src tgt F))

private lemma finite_quotient_reach {V E : Type*} [Finite V] (src tgt : E → V) (F : Finset E) :
    Finite (Quotient (reachSetoid src tgt F)) :=
  Finite.of_surjective (Quotient.mk (reachSetoid src tgt F)) Quotient.mk_surjective

private lemma numComp_empty {V E : Type*} [Fintype V] (src tgt : E → V) :
    numComp src tgt (∅ : Finset E) = Fintype.card V := by
  unfold numComp
  have e : Quotient (reachSetoid src tgt (∅ : Finset E)) ≃ V :=
    { toFun := Quotient.lift id (fun a b h => (reach_empty_iff src tgt a b).mp h)
      invFun := Quotient.mk (reachSetoid src tgt (∅ : Finset E))
      left_inv := fun q => Quotient.inductionOn q (fun _ => rfl)
      right_inv := fun _ => rfl }
  rw [Nat.card_congr e, Nat.card_eq_fintype_card]

private lemma numComp_insert_of_reach {V E : Type*} [DecidableEq E] (src tgt : E → V)
    (F : Finset E) (e : E) (h : Reach src tgt F (src e) (tgt e)) :
    numComp src tgt (insert e F) = numComp src tgt F := by
  unfold numComp
  have hiff : ∀ u v, Reach src tgt (insert e F) u v ↔ Reach src tgt F u v := by
    intro u v
    rw [reach_insert_iff]
    constructor
    · rintro (huv | ⟨hu, hv⟩)
      · exact huv
      · have hu' : Reach src tgt F u (src e) := by
          rcases hu with h1 | h2
          · exact h1
          · exact h2.trans h.symm
        have hv' : Reach src tgt F v (src e) := by
          rcases hv with h1 | h2
          · exact h1
          · exact h2.trans h.symm
        exact hu'.trans hv'.symm
    · exact Or.inl
  have eqv : Quotient (reachSetoid src tgt (insert e F)) ≃ Quotient (reachSetoid src tgt F) :=
    { toFun := Quotient.map' id (fun u v huv => (hiff u v).mp huv)
      invFun := Quotient.map' id (fun u v huv => (hiff u v).mpr huv)
      left_inv := fun q => Quotient.inductionOn q (fun _ => rfl)
      right_inv := fun q => Quotient.inductionOn q (fun _ => rfl) }
  exact Nat.card_congr eqv

private lemma numComp_insert_of_not_reach {V E : Type*} [Finite V] [DecidableEq E]
    (src tgt : E → V) (F : Finset E) (e : E) (h : ¬ Reach src tgt F (src e) (tgt e)) :
    numComp src tgt (insert e F) + 1 = numComp src tgt F := by
  classical
  unfold numComp
  let s₁ := reachSetoid src tgt F
  let s₂ := reachSetoid src tgt (insert e F)
  let Q₁ := Quotient s₁
  let Q₂ := Quotient s₂
  have : Finite Q₁ := finite_quotient_reach src tgt F
  have : Finite Q₂ := finite_quotient_reach src tgt (insert e F)
  let a₀ : Q₁ := Quotient.mk s₁ (src e)
  let b₀ : Q₁ := Quotient.mk s₁ (tgt e)
  have hab : a₀ ≠ b₀ := by
    intro heq
    exact h (Quotient.exact heq)
  let φ : Q₁ → Q₂ := Quotient.map' id (fun _ _ huv => Reach.mono (Finset.subset_insert e F) huv)
  have hφ_eq : ∀ x y : Q₁, φ x = φ y ↔ x = y ∨ ((x = a₀ ∨ x = b₀) ∧ (y = a₀ ∨ y = b₀)) := by
    intro x y
    refine Quotient.inductionOn₂ x y fun u v => ?_
    change Quotient.mk s₂ u = Quotient.mk s₂ v ↔
      Quotient.mk s₁ u = Quotient.mk s₁ v ∨
        ((Quotient.mk s₁ u = Quotient.mk s₁ (src e) ∨ Quotient.mk s₁ u = Quotient.mk s₁ (tgt e)) ∧
          (Quotient.mk s₁ v = Quotient.mk s₁ (src e) ∨ Quotient.mk s₁ v = Quotient.mk s₁ (tgt e)))
    simp only [Quotient.eq, s₁, s₂, reachSetoid]
    exact reach_insert_iff src tgt F e u v
  let ψ : {x : Q₁ // x ≠ b₀} → Q₂ := fun x => φ x.1
  have hψ_inj : Function.Injective ψ := by
    rintro ⟨x, hx⟩ ⟨y, hy⟩ hxy
    ext
    rcases (hφ_eq x y).mp hxy with rfl | ⟨hxab, hyab⟩
    · rfl
    · rcases hxab with rfl | rfl
      · rcases hyab with rfl | rfl
        · rfl
        · exact (hy rfl).elim
      · exact (hx rfl).elim
  have hψ_surj : Function.Surjective ψ := by
    intro z
    refine Quotient.inductionOn z fun v => ?_
    by_cases hv : Quotient.mk s₁ v = b₀
    · refine ⟨⟨a₀, hab⟩, ?_⟩
      change φ a₀ = Quotient.mk s₂ v
      have : φ a₀ = φ b₀ := (hφ_eq a₀ b₀).mpr (Or.inr ⟨Or.inl rfl, Or.inr rfl⟩)
      rw [this, ← hv]
      rfl
    · exact ⟨⟨Quotient.mk s₁ v, hv⟩, rfl⟩
  let eqv₁ : {x : Q₁ // x ≠ b₀} ≃ Q₂ := Equiv.ofBijective ψ ⟨hψ_inj, hψ_surj⟩
  let eqv₂ : {x : Q₁ // x ≠ b₀} ⊕ Unit ≃ Q₁ :=
    { toFun := Sum.elim Subtype.val (fun _ => b₀)
      invFun := fun x => if hx : x = b₀ then Sum.inr () else Sum.inl ⟨x, hx⟩
      left_inv := by
        rintro (⟨x, hx⟩ | ⟨⟩)
        · simp [hx]
        · simp
      right_inv := by
        intro x
        by_cases hx : x = b₀ <;> simp [hx] }
  have hcard1 : Nat.card {x : Q₁ // x ≠ b₀} = Nat.card Q₂ := Nat.card_congr eqv₁
  have hcard2 : Nat.card ({x : Q₁ // x ≠ b₀} ⊕ Unit) = Nat.card Q₁ := Nat.card_congr eqv₂
  have hcard_unit : Nat.card Unit = 1 := Nat.card_unique
  change Nat.card Q₂ + 1 = Nat.card Q₁
  rw [← hcard2, Nat.card_sum, hcard1, hcard_unit]

private lemma card_le_numComp_add_card {V E : Type*} [Fintype V] [DecidableEq E]
    (src tgt : E → V) (F : Finset E) :
    Fintype.card V ≤ numComp src tgt F + F.card := by
  induction F using Finset.induction with
  | empty =>
    rw [numComp_empty, Finset.card_empty, add_zero]
  | @insert e F he ih =>
    rw [Finset.card_insert_of_notMem he]
    by_cases hr : Reach src tgt F (src e) (tgt e)
    · rw [numComp_insert_of_reach src tgt F e hr]
      omega
    · have hstep := numComp_insert_of_not_reach src tgt F e hr
      omega

private lemma numComp_eq_one_of_connected {V E : Type*} (src tgt : E → V) (T : Finset E) (r : V)
    (hconn : ∀ v, Reach src tgt T r v) : numComp src tgt T = 1 := by
  unfold numComp
  have : Unique (Quotient (reachSetoid src tgt T)) :=
    { default := Quotient.mk (reachSetoid src tgt T) r
      uniq := fun q => Quotient.inductionOn q fun v => (Quotient.sound (hconn v)).symm }
  exact Nat.card_unique

private lemma forest_gauge_exists {V E G : Type*} [Fintype V] [DecidableEq E] [Group G]
    (src tgt : E → V) (U : E → G) :
    ∀ k (F : Finset E), F.card = k → numComp src tgt F + F.card = Fintype.card V →
      ∃ h : V → G, ∀ e ∈ F, gauge src tgt h U e = 1 := by
  intro k
  induction k with
  | zero =>
    intro F hcard _
    rw [Finset.card_eq_zero] at hcard
    subst hcard
    exact ⟨fun _ => 1, by simp⟩
  | succ k ih =>
    intro F hcard hforest
    have hne : F.Nonempty := Finset.card_pos.mp (by omega)
    rcases hne with ⟨e, heF⟩
    let F' := F.erase e
    have heF' : e ∉ F' := Finset.notMem_erase e F
    have hF_eq : insert e F' = F := Finset.insert_erase heF
    have hcard' : F'.card = k := by
      have : F'.card = F.card - 1 := Finset.card_erase_of_mem heF
      omega
    have hge : Fintype.card V ≤ numComp src tgt F' + F'.card :=
      card_le_numComp_add_card src tgt F'
    have hnot : ¬ Reach src tgt F' (src e) (tgt e) := by
      intro hr
      have heq : numComp src tgt F = numComp src tgt F' := by
        rw [← hF_eq]
        exact numComp_insert_of_reach src tgt F' e hr
      omega
    have hstep : numComp src tgt F + 1 = numComp src tgt F' := by
      rw [← hF_eq]
      exact numComp_insert_of_not_reach src tgt F' e hnot
    have hforest' : numComp src tgt F' + F'.card = Fintype.card V := by omega
    rcases ih F' hcard' hforest' with ⟨h', hh'⟩
    classical
    let c : G := h' (src e) * U e * (h' (tgt e))⁻¹
    let h : V → G := fun v => if Reach src tgt F' (tgt e) v then c * h' v else h' v
    refine ⟨h, ?_⟩
    intro e₁ he₁
    rw [← hF_eq, Finset.mem_insert] at he₁
    rcases he₁ with rfl | he₁'
    · have hsrc : ¬ Reach src tgt F' (tgt e₁) (src e₁) := fun hr => hnot hr.symm
      have htgt : Reach src tgt F' (tgt e₁) (tgt e₁) := Reach.refl src tgt F' (tgt e₁)
      simp only [gauge, h, hsrc, htgt, ↓reduceIte, c]
      group
    · have hiff : Reach src tgt F' (tgt e) (src e₁) ↔ Reach src tgt F' (tgt e) (tgt e₁) :=
        ⟨fun hr => hr.trans (Reach.edge src tgt he₁'),
         fun hr => hr.trans (Reach.edge src tgt he₁').symm⟩
      have h1 : h' (src e₁) * U e₁ * (h' (tgt e₁))⁻¹ = 1 := hh' e₁ he₁'
      by_cases hr : Reach src tgt F' (tgt e) (src e₁)
      · have hr' : Reach src tgt F' (tgt e) (tgt e₁) := hiff.mp hr
        simp only [gauge, h, hr, hr', ↓reduceIte]
        calc
          c * h' (src e₁) * U e₁ * (c * h' (tgt e₁))⁻¹
              = c * (h' (src e₁) * U e₁ * (h' (tgt e₁))⁻¹) * c⁻¹ := by group
          _ = c * 1 * c⁻¹ := by rw [h1]
          _ = 1 := by group
      · have hr' : ¬ Reach src tgt F' (tgt e) (tgt e₁) := mt hiff.mpr hr
        simp only [gauge, h, hr, hr', ↓reduceIte]
        exact h1

private lemma holonomy_eq_one_of_mem {E G : Type*} [Group G] (U : E → G) (T : Finset E)
    (hU : ∀ e ∈ T, U e = 1) (l : List (E × Bool)) (hl : ∀ s ∈ l, s.1 ∈ T) :
    holonomy U l = 1 := by
  induction l with
  | nil => rfl
  | cons s l ih =>
    have hs : U s.1 = 1 := hU s.1 (hl s (List.mem_cons_self ..))
    have ih' : holonomy U l = 1 := ih (fun x hx => hl x (List.mem_cons_of_mem s hx))
    rcases s with ⟨e, dir⟩
    cases dir <;> simp [holonomy, hs, ih']

private lemma gauge_eq_holonomy {V E G : Type*} [Group G] (src tgt : E → V) (T : Finset E)
    (r : V) (U : E → G) (g₀ : G) (h : V → G) (hr : h r = g₀)
    (hT : ∀ e ∈ T, gauge src tgt h U e = 1)
    {v : V} {l : List (E × Bool)} (hl : IsPath src tgt l r v) (hmem : ∀ s ∈ l, s.1 ∈ T) :
    h v = g₀ * holonomy U l := by
  have h1 : holonomy (gauge src tgt h U) l = 1 :=
    holonomy_eq_one_of_mem (gauge src tgt h U) T hT l hmem
  have h2 : holonomy (gauge src tgt h U) l = h r * holonomy U l * (h v)⁻¹ :=
    holonomy_gauge src tgt h U l r v hl
  rw [hr] at h2
  have h3 : g₀ * holonomy U l * (h v)⁻¹ = 1 := h2.symm.trans h1
  exact (mul_inv_eq_one.mp h3).symm

end TreeGaugeHelpers

/-- **YM-A2, part 2.** Tree gauge: all tree edges can be gauged to `1`, uniquely once the gauge
`g₀` at the root is fixed. -/
theorem tree_gauge_existsUnique [Fintype V] (src tgt : E → V) (T : Finset E) (r : V)
    (hT : IsSpanningTree src tgt T r) (U : E → G) (g₀ : G) :
    ∃! h : V → G, h r = g₀ ∧ ∀ e ∈ T, gauge src tgt h U e = 1 := by
  classical
  have hconn : ∀ v, Reach src tgt T r v := hT.1
  have hnum : numComp src tgt T = 1 := numComp_eq_one_of_connected src tgt T r hconn
  have hforest : numComp src tgt T + T.card = Fintype.card V := by
    rw [hnum, add_comm]
    exact hT.2
  rcases forest_gauge_exists src tgt U T.card T rfl hforest with ⟨h₁, hh₁⟩
  let c : G := g₀ * (h₁ r)⁻¹
  let h : V → G := fun v => c * h₁ v
  refine ⟨h, ⟨?_, ?_⟩, ?_⟩
  · simp [h, c]
  · intro e he
    have h1 : h₁ (src e) * U e * (h₁ (tgt e))⁻¹ = 1 := hh₁ e he
    calc
      gauge src tgt h U e
          = c * (h₁ (src e) * U e * (h₁ (tgt e))⁻¹) * c⁻¹ := by simp only [gauge, h]; group
      _ = c * 1 * c⁻¹ := by rw [h1]
      _ = 1 := by group
  · rintro h' ⟨hr', hT'⟩
    funext v
    rcases hT.1 v with ⟨l, hl, hmem⟩
    have h'v : h' v = g₀ * holonomy U l := gauge_eq_holonomy src tgt T r U g₀ h' hr' hT' hl hmem
    have hr : h r = g₀ := by simp [h, c]
    have hT_h : ∀ e ∈ T, gauge src tgt h U e = 1 := by
      intro e he
      have h1 : h₁ (src e) * U e * (h₁ (tgt e))⁻¹ = 1 := hh₁ e he
      calc
        gauge src tgt h U e
            = c * (h₁ (src e) * U e * (h₁ (tgt e))⁻¹) * c⁻¹ := by simp only [gauge, h]; group
        _ = c * 1 * c⁻¹ := by rw [h1]
        _ = 1 := by group
    have hv : h v = g₀ * holonomy U l := gauge_eq_holonomy src tgt T r U g₀ h hr hT_h hl hmem
    rw [h'v, hv]

section TreeGaugeHaarHelpers

private lemma holonomy_congr {E G : Type*} [Group G] {U₁ U₂ : E → G}
    (l : List (E × Bool)) (h : ∀ s ∈ l, U₁ s.1 = U₂ s.1) :
    holonomy U₁ l = holonomy U₂ l := by
  induction l with
  | nil => rfl
  | cons s l ih =>
    have hs : U₁ s.1 = U₂ s.1 := h s (List.mem_cons_self ..)
    have ih' : holonomy U₁ l = holonomy U₂ l :=
      ih (fun x hx => h x (List.mem_cons_of_mem s hx))
    rcases s with ⟨e, dir⟩
    cases dir <;> simp [holonomy, hs, ih']

private lemma measurable_holonomy {E G : Type*} [Group G] [MeasurableSpace G]
    [MeasurableMul₂ G] [MeasurableInv G] (l : List (E × Bool)) :
    Measurable (fun U : E → G => holonomy U l) := by
  induction l with
  | nil =>
    simp [holonomy]
  | cons s l ih =>
    rcases s with ⟨e, dir⟩
    cases dir
    · simp only [holonomy, Bool.false_eq_true, ↓reduceIte]
      exact (measurable_pi_apply e).inv.mul ih
    · simp only [holonomy, ↓reduceIte]
      exact (measurable_pi_apply e).mul ih

end TreeGaugeHaarHelpers

/-- **YM-A2, part 3.** Under product Haar measure, the edge variables off the tree, after the tree
gauge with root gauge `1`, again have product Haar law. -/
theorem tree_gauge_haar [Fintype V] [Fintype E] [DecidableEq E]
    [MeasurableSpace G] [TopologicalSpace G] [IsTopologicalGroup G] [CompactSpace G]
    [SecondCountableTopology G] [BorelSpace G] (μ : Measure G) [IsProbabilityMeasure μ]
    [μ.IsMulLeftInvariant] [μ.IsMulRightInvariant] (src tgt : E → V) (T : Finset E) (r : V)
    (hT : IsSpanningTree src tgt T r) :
    ∃ Φ : (E → G) → ({e // e ∉ T} → G),
      (∀ U, ∃ h : V → G, h r = 1 ∧ (∀ e ∈ T, gauge src tgt h U e = 1) ∧
          ∀ e : {e // e ∉ T}, Φ U e = gauge src tgt h U e) ∧
        Measurable Φ ∧
        Measure.map Φ (Measure.pi fun _ : E => μ) = Measure.pi fun _ : {e // e ∉ T} => μ := by
  let γ : V → List (E × Bool) := fun v => Classical.choose (hT.1 v)
  have hγ_path : ∀ v, IsPath src tgt (γ v) r v := fun v => (Classical.choose_spec (hT.1 v)).1
  have hγ_mem : ∀ v, ∀ s ∈ γ v, s.1 ∈ T := fun v => (Classical.choose_spec (hT.1 v)).2
  let extend : ({e // e ∈ T} → G) → (E → G) :=
    fun u e => if he : e ∈ T then u ⟨e, he⟩ else 1
  let H : ({e // e ∈ T} → G) → V → G := fun u v => holonomy (extend u) (γ v)
  let Ψ : ({e // e ∈ T} → G) × ({e // e ∉ T} → G) → ({e // e ∉ T} → G) :=
    fun p e => H p.1 (src e.1) * p.2 e * (H p.1 (tgt e.1))⁻¹
  let split : (E → G) ≃ᵐ ({e // e ∈ T} → G) × ({e // e ∉ T} → G) :=
    MeasurableEquiv.piEquivPiSubtypeProd (fun _ : E => G) (· ∈ T)
  let Φ : (E → G) → ({e // e ∉ T} → G) := Ψ ∘ split
  have hExt_meas : Measurable extend := by
    refine measurable_pi_iff.mpr fun e => ?_
    by_cases he : e ∈ T
    · simpa [extend, he] using measurable_pi_apply (⟨e, he⟩ : {e // e ∈ T})
    · simp [extend, he]
  have hH_meas : ∀ v, Measurable (fun u => H u v) :=
    fun v => (measurable_holonomy (γ v)).comp hExt_meas
  have hΨ_meas : Measurable Ψ := by
    refine measurable_pi_iff.mpr fun e => ?_
    exact (((hH_meas (src e.1)).comp measurable_fst).mul
      ((measurable_pi_apply e).comp measurable_snd)).mul
      (((hH_meas (tgt e.1)).comp measurable_fst).inv)
  have hΦ_meas : Measurable Φ := hΨ_meas.comp split.measurable
  refine ⟨Φ, ?_, hΦ_meas, ?_⟩
  · intro U
    rcases (tree_gauge_existsUnique src tgt T r hT U 1).exists with ⟨h, hr, hTe⟩
    refine ⟨h, hr, hTe, fun e => ?_⟩
    have h_eq : ∀ v, H (split U).1 v = h v := by
      intro v
      have h1 : H (split U).1 v = holonomy U (γ v) := by
        apply holonomy_congr
        intro s hs
        have hmem : s.1 ∈ T := hγ_mem v s hs
        simp [extend, split, hmem]
      have h2 : h v = 1 * holonomy U (γ v) :=
        gauge_eq_holonomy src tgt T r U 1 h hr hTe (hγ_path v) (hγ_mem v)
      rw [h1, h2, one_mul]
    show H (split U).1 (src e.1) * (split U).2 e * (H (split U).1 (tgt e.1))⁻¹ =
      h (src e.1) * U e.1 * (h (tgt e.1))⁻¹
    rw [h_eq (src e.1), h_eq (tgt e.1)]
    rfl
  · let μ_E : Measure (E → G) := Measure.pi (fun _ : E => μ)
    let μ_T : Measure ({e // e ∈ T} → G) := Measure.pi (fun _ : {e // e ∈ T} => μ)
    let μ_Tc : Measure ({e // e ∉ T} → G) := Measure.pi (fun _ : {e // e ∉ T} => μ)
    change Measure.map Φ μ_E = μ_Tc
    have hsplit : Measure.map split μ_E = μ_T.prod μ_Tc := by
      convert (measurePreserving_piEquivPiSubtypeProd (fun _ : E => μ) (· ∈ T)).map_eq
    rw [show Φ = Ψ ∘ split from rfl, ← Measure.map_map hΨ_meas split.measurable, hsplit]
    ext s hs
    rw [Measure.map_apply hΨ_meas hs, Measure.prod_apply (hΨ_meas hs)]
    have hslice : ∀ u : {e // e ∈ T} → G,
        μ_Tc (Prod.mk u ⁻¹' (Ψ ⁻¹' s)) = μ_Tc s := by
      intro u
      let f : (e : {e // e ∉ T}) → G → G :=
        fun e g => H u (src e.1) * g * (H u (tgt e.1))⁻¹
      have hmp : ∀ e, MeasurePreserving (f e) μ μ := fun e =>
        (measurePreserving_mul_right μ (H u (tgt e.1))⁻¹).comp
          (measurePreserving_mul_left μ (H u (src e.1)))
      have hmap_e : ∀ e, Measure.map (f e) μ = μ := fun e => (hmp e).map_eq
      have : ∀ e, SigmaFinite (Measure.map (f e) μ) := fun e => by
        rw [hmap_e e]
        infer_instance
      have hmap_pi : Measure.map (fun v => Ψ (u, v)) μ_Tc = μ_Tc := by
        have hfun : (fun v => Ψ (u, v)) = (fun v e => f e (v e)) := rfl
        rw [hfun, Measure.pi_map_pi (fun e => (hmp e).measurable.aemeasurable)]
        simp_rw [hmap_e]
        rfl
      have hmeas_slice : Measurable (fun v => Ψ (u, v)) :=
        hΨ_meas.comp (measurable_const.prodMk measurable_id)
      calc
        μ_Tc (Prod.mk u ⁻¹' (Ψ ⁻¹' s))
            = μ_Tc ((fun v => Ψ (u, v)) ⁻¹' s) := rfl
        _ = (Measure.map (fun v => Ψ (u, v)) μ_Tc) s := (Measure.map_apply hmeas_slice hs).symm
        _ = μ_Tc s := by rw [hmap_pi]
    simp_rw [hslice]
    rw [lintegral_const, measure_univ, mul_one]

end YMA2
